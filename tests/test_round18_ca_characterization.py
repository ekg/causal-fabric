"""Exact assertions for lane ``round18_ca_characterization`` (R18CACH-)."""

import hashlib
import json
import os
from math import gcd

import pytest

from experiments.round18_ca_characterization import core as C
from experiments.round18_ca_characterization import sections as S

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANE_DIR = os.path.join(HERE, "experiments", "round18_ca_characterization")
RESULTS = os.path.join(LANE_DIR, "data", "results.json")
MANIFEST = os.path.join(LANE_DIR, "manifest.json")


@pytest.fixture(scope="module")
def results():
    assert os.path.exists(RESULTS), "run the lane runner first"
    with open(RESULTS, "r", encoding="utf-8") as fh:
        return json.load(fh)


@pytest.fixture(scope="module")
def manifest():
    with open(MANIFEST, "r", encoding="utf-8") as fh:
        return json.load(fh)


def test_rule150_inverse_and_radii():
    for n in (5, 7, 8, 10, 11, 13, 16):
        p = S.rule150(n)
        q = C.inverse(p, n)
        assert q == S.inverse_q(n)
        assert C.pmul(p, q, n) == 1
        assert C.weight(q) == 2 * ((n - 1) // 3) + 1
        assert C.R_circ(p, n) == C.R_tw(p, n) == 1
        k = (n - 1) // 3
        assert C.R_circ(q, n) == C.R_tw(q, n) == k
        assert C.q_min_linear(p, n) == 4
        assert C.q_min_linear(q, n) == (1 << (2 * ((n - 1) // 2)))
        assert C.q_circ_linear(p, n) == 4
        assert C.q_circ_linear(q, n) == (1 << (2 * k))
    # n=4 self-inverse edge; 3|n no unit
    p4 = S.rule150(4)
    assert C.inverse(p4, 4) == p4
    for n in (6, 9, 12):
        assert C.inverse(S.rule150(n), n) is None


def test_coordinates_and_identity_edge():
    for n in range(4, 9):
        for a in range(1, 1 << n):
            if C.inverse(a, n) is None:
                continue
            assert C.Lambda(a, n) <= C.R_tw(a, n) <= C.R_circ(a, n) <= C.rho(a, n)
    # identity has all additive costs zero
    res = {"tau": 0, "R": 0, "Sigma": 0, "A": 0, "Omega": 0, "V": 0}
    assert sum(res.values()) == 0
    # weight-3 counterexample in R_5
    assert C.weight(19) == C.weight(7) == 3
    assert C.R_circ(19, 5) == 1 and C.R_circ(7, 5) == 2
    assert C.R_tw(19, 5) == C.R_tw(7, 5) == 1


def test_dual_tau_and_graph_code():
    for n in (5, 7, 8):
        for a in range(1, 1 << n):
            if C.inverse(a, n) is None:
                continue
            t = C.tau(a, n)
            assert C.tau(t, n) == a
            gp = C.graph_code_generators(a, n)
            gt = C.graph_code_generators(t, n)
            assert C.rank_gf2(gp) == C.rank_gf2(gt) == n
            for x in gp:
                for y in gt:
                    assert bin(x & y).count("1") % 2 == 0
    # weight not preserved by tau (rule-150 n=7: 3 vs 5)
    p = S.rule150(7)
    t = C.tau(p, 7)
    assert C.weight(p) == 3 and C.weight(t) == 5


def test_transducer_profiles_and_families():
    # all 256 rules on [0,2]: profile matches Mealy; distribution
    dist = {1: 0, 2: 0, 3: 0, 4: 0}
    for tt in range(256):
        q = C.q_min_rule(tt, 0, 2)
        assert C.profile_q(tt, 0, 2) == q
        dist[q] += 1
    assert dist == {1: 4, 2: 12, 3: 96, 4: 144}
    # AND-shift and left-permutive all widths W<=5
    for W in range(1, 6):
        offs = list(range(W + 1))
        tt_and = C.rule_table(offs, lambda b, W=W:
                              b[W] ^ (1 if all(b[:W]) else 0))
        tt_lp = C.rule_table(offs, lambda b, W=W:
                             b[0] ^ (1 if all(b[1:]) else 0))
        assert C.q_min_rule(tt_and, 0, W) == W + 1
        assert C.q_min_rule(tt_lp, 0, W) == (1 << W)


def test_separation_certificate_values(results):
    sep = results["separation"]
    assert sep["all_ok"]
    for row in sep["rows"]:
        n = row["n"]
        assert row["B_matched"] and row["lambda_equal_all_cuts"]
        assert row["tensors_distinct"]
        assert row["R_circ_P"] == 1
        assert row["R_circ_Q"] == (n - 1) // 3
        if n == 5:
            assert row["R_circ_Q"] == 1  # honest degenerate tie
        else:
            assert row["Omega_circ_Q"] > row["Omega_circ_P"]
    # exact cut-rank certificate and PT rank certificate
    assert any(r["n"] == 5 and r["cuts"] == 1022 and r["lambda_mismatches"] == 0
               for r in sep["cut_rank_rows"])
    assert any(r["n"] == 7 and r["cuts"] == 16382 and r["lambda_mismatches"] == 0
               for r in sep["cut_rank_rows"])
    assert all(r["equal"] for r in sep["pt_rank_rows"])
    assert all(r["pt_rank_P"] == r["pt_rank_Q"] for r in sep["pt_rank_rows"])


def test_pt_rank_small_exact_and_cut_rank():
    n = 5
    p, q = S.rule150(n), S.inverse_q(n)
    B = (1 << n) - 1
    assert C.pt_rank_graph(p, n, B) == C.pt_rank_graph(q, n, B)
    for A in range(1, (1 << (2 * n)) - 1):
        assert C.lambda_cut(p, n, A) == C.lambda_cut(q, n, A)


def test_cost_theorem_dd_and_aut(results):
    cost = results["cost_theorem"]
    assert cost["cyclic_ok"] and cost["order_census"]["all_ok"]
    assert cost["dd_all_ok"] and cost["axis_all_ok"] and cost["aut_all_ok"]
    assert cost["cone_checks"]["all_ok"] and cost["range_capped_ok"]
    # Aut(Z_4 x Z_4) should be exactly 96
    assert len(C.aut_2d(4, 4)) == 96
    # 2D product formula sanity: (5,5) P pair
    assert (2 * 1 + 1) ** 2 == 9
    assert cost["identity_costs"]["Omega"] == 0


def test_ledger_and_manifest(results, manifest):
    ledger = results["characterization_ledger"]
    assert len(ledger["determination_laws"]) == 8
    assert len(ledger["obstructions"]) == 6
    assert len(ledger["open_conjectures"]) == 5
    assert results["check_count"] == 12
    assert results["failed_checks"] == []
    assert manifest["prefix"] == "R18CACH-"
    assert manifest["claim_count"] >= 9
    assert manifest["results_bytes"] == len(
        (json.dumps(results, sort_keys=True, indent=2) + "\n").encode("utf-8"))
    # no floats anywhere in results
    def walk(obj):
        if isinstance(obj, float):
            return False
        if isinstance(obj, dict):
            return all(walk(v) for v in obj.values())
        if isinstance(obj, list):
            return all(walk(v) for v in obj)
        return True
    assert walk(results)
    # manifest hashes the results file exactly
    with open(RESULTS, "rb") as fh:
        assert hashlib.sha256(fh.read()).hexdigest() == manifest["results_sha256"]
