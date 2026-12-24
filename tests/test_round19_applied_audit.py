"""Tests for the Round-19 applied adversarial audit lane (R19AAUD-).

Reads only this lane's modules and committed target files as text/JSON/TSV.
No floats, RNG, clock, third-party or sibling imports.
"""

from __future__ import annotations

import ast
import hashlib
import json
from math import gcd
from pathlib import Path

import pytest

from experiments.round19_applied_audit import core as C
from experiments.round19_applied_audit import run_all as R
from experiments.round19_applied_audit import sections as S

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round19_applied_audit"


@pytest.fixture(scope="module")
def results():
    return S.build_results()


@pytest.fixture(scope="module")
def committed_text():
    return (LANE / "data" / "results.json").read_text(encoding="utf-8")


def test_manifest_hashes_and_schema():
    manifest = json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))
    res_bytes = (LANE / "data" / "results.json").read_bytes()
    assert manifest["results_sha256"] == hashlib.sha256(res_bytes).hexdigest()
    assert manifest["results_bytes"] == len(res_bytes)
    assert manifest["lane"] == "round19_applied_audit"
    assert manifest["owner"] == "round19-applied-audit"
    assert manifest["prefix"] == "R19AAUD-"
    assert manifest["round"] == 19
    assert manifest["failed_checks"] == []
    src = manifest["source_sha256"]
    for rel, want in src.items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, rel
    claims_text = (LANE / "claims.tsv").read_text(encoding="utf-8").splitlines()
    rows = [ln.split("\t") for ln in claims_text[1:] if ln.strip()]
    assert manifest["claim_count"] == len(rows)
    assert len(rows) == 12
    for row in rows:
        assert row[0].startswith("R19AAUD-")


def test_runner_determinism_matches_committed(results, committed_text):
    again = S.build_results()
    assert json.dumps(again, sort_keys=True, indent=2) + "\n" == committed_text
    assert json.dumps(results, sort_keys=True, indent=2) + "\n" == committed_text


def test_all_checks_pass(results):
    assert results["failed_checks"] == []
    assert results["status"] == "all_checks_passed"
    assert results["check_count"] == 12
    assert len(results["verdict_ledger"]) == 50
    assert len(results["discrepancy_register"]) == 11


def test_no_floats_in_results(results):
    def walk(obj):
        if isinstance(obj, float):
            return 1
        if isinstance(obj, dict):
            return sum(walk(v) for v in obj.values())
        if isinstance(obj, list):
            return sum(walk(v) for v in obj)
        return 0

    assert walk(results) == 0


def test_own_ast_discipline():
    mods = ["__init__.py", "core.py", "sections.py", "run_all.py"]
    files = [LANE / m for m in mods] + [Path(__file__)]
    for p in files:
        text = p.read_text(encoding="utf-8")
        scan = C.ast_scan_text(text)
        assert scan["float_literals"] == 0, p
        assert scan["forbidden_imports"] == [], p
        assert scan["sibling_imports"] == [], p


def test_resource_q6_tradeoff_exact():
    r6 = C.resource_tradeoff_row(6, 6)
    r3 = C.resource_tradeoff_row(6, 3)
    r2 = C.resource_tradeoff_row(6, 2)
    assert (r6["k_min_active_edges"], r6["min_comm_product"]) == (1, 6)
    assert (r3["k_min_active_edges"], r3["min_comm_product"],
            r3["min_sum_classes"]) == (2, 6, 5)
    assert (r2["k_min_active_edges"], r2["min_comm_product"],
            r2["min_sum_classes"]) == (3, 8, 6)
    assert r2["penalty_ratio"] == "4/3"
    assert C.ceil_log2(6) == C.ceil_log2(8) == 3
    assert C.ceil_root(6, 2) == 3
    assert C.ceil_log_M(6, 2) == 3


def test_resource_star_and_chain():
    star = C.resource_star_bounds(4)
    for q, row in star.items():
        assert row["cut_bound_all_ok"]
        assert row["product_match"]
    chain = C.resource_chain_non_refinement(4)
    assert chain["chain2_min_product"] == 16
    assert chain["chain3_min_product"] == 64
    assert chain["chain2_vector_count"] == 1


def test_ca_rule150_and_attainment():
    for n in (4, 5, 7, 8, 11, 13, 16, 37, 43):
        P = C.p_mask(n)
        Q = C.q_mask_closed(n)
        assert C.mul_mod(P, Q, n) == 1
        assert C.weight(Q) == 2 * (n // 3) + 1
        assert C.circ_radius(P, n) == 1
        assert C.circ_radius(Q, n) == (n - 1) // 2
    assert C.order_P(5) == 3
    assert C.order_P(8) == 4
    assert C.order_P(16) == 8
    assert C.order_P(32) == 16
    assert C.order_P(7) == 7
    assert C.order_P(37) == 29127
    from fractions import Fraction
    assert Fraction(C.order_P(37) - 1, (37 - 1) // 2) == Fraction(14563, 9)
    att = C.order_P(37) - 1
    assert att != (37 - 1) // 2


def test_ca_intrinsic_and_cone():
    for n in (5, 7, 8, 11):
        P = C.p_mask(n)
        Q = C.q_mask_closed(n)
        units = [m for m in range(1, n) if gcd(m, n) == 1]
        r_circ_q = min(C.circ_radius(C.decimate(Q, m, n), n) for m in units)
        r_tw_q = min(C.cyclic_span(C.decimate(Q, m, n), n) // 2 for m in units)
        assert r_circ_q == r_tw_q == (n - 1) // 3
        for m in units:
            rp = C.circ_radius(C.decimate(P, m, n), n)
            rq = C.circ_radius(C.decimate(Q, m, n), n)
            assert rp + rq >= (n + 1) // 2
    cone = C.ca_causal_cone(7, [(0, 1, 6), (0, 1, 6)], [1, 1])
    assert cone["cone_partition_ok"] and cone["cone_size"] == 5
    lc = C.ca_local_compatibility(5, C.p_mask(5), 1)
    assert lc["deterministic_from_window"] and lc["edge_count"] == 15


def test_ca_box_and_depth_ratio():
    assert C.box_axis_cost([1, 1]) == 6
    assert C.box_axis_cost([2, 0, 1]) == 8
    assert C.box_axis_cost([1, 0, 1]) == 6
    for d in (2, 3, 4, 5):
        assert C.min_depth_under_budget(d, 3 * d) == d
        assert 3 ** d > 3 * d


def test_cyb_helly_ashby_and_examples():
    phi = [0, 0, 2, 2, 0, 0, 0, 2, 0]
    R = C.demand_lists(phi, 3, 3, [0])
    assert all(len(R[i] & R[j]) > 0 for i in range(3) for j in range(i + 1, 3))
    assert C.hitting_number(R, 3) == 2
    phi_t = [0, 3, 1, 2, 2, 0, 3, 1]
    assert C.column_injective(phi_t, 4, 2)
    Rt = C.demand_lists(phi_t, 4, 2, [0, 1])
    good = [h for h in C.itertools.product(range(2), repeat=4)
            if all(h[d] in Rt[d] for d in range(4))]
    assert len(good) == 1
    h = good[0]
    V_R = len(set(h))
    V_O = len({phi_t[d * 2 + h[d]] for d in range(4)})
    assert V_O * V_R == 4
    ex = C.cyb_examples_recompute()
    assert ex["probe"]["open_loop_winning_sequences"] == []
    assert ex["probe"]["memoryless_winning_policies"] == [[0, 1]]
    assert ex["probe"]["history_strategy_total"] == 8
    assert ex["probe"]["history_winning_strategies"] == [[0, [0, 1]]]
    assert ex["memory"]["m1_controller_total"] == 4
    assert ex["memory"]["m1_winning_count"] == 0
    assert ex["memory"]["m2_controller_total"] == 256
    assert ex["memory"]["m2_winning_count"] == 24
    assert ex["memory"]["history_winning_count"] == 16
    assert ex["adaptation"]["common_time_aware_trees"] == [[0, [1, 2]]]
    assert ex["adaptation"]["joint_m2_total"] == 1296
    assert ex["adaptation"]["joint_m2_winning_count"] == 24


def test_prior_art_ledger_hashes():
    r = json.loads(
        (ROOT / "experiments" / "round19_prior_art" / "data" /
         "results.json").read_text(encoding="utf-8"))
    assert len(r["sources"]) == 27
    assert len(r["startup_searches"]) == 9
    assert len(r["fetch_records"]) == 31
    for rec in r["sources"]:
        payload = {k: v for k, v in rec.items() if k != "record_sha256"}
        assert C.sha256_text(C.canonical_json(payload)) == rec["record_sha256"]
        for q in rec["quotes"]:
            assert C.sha256_text(q["text"]) == q["sha256"]


def test_discrepancy_register_complete():
    res = S.build_results()
    ids = [d["id"] for d in res["discrepancy_register"]]
    assert ids == ["R19AAUD-D%d" % i for i in range(1, 12)]
    for d in res["discrepancy_register"]:
        assert d["finding"]
        assert d["remediation"]
        assert d["severity"]
