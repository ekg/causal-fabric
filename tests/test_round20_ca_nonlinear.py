"""Tests for the Round-20 lane ``round20_ca_nonlinear``.

Exact integer/GF(2) assertions only; no float certificates.  Checks schema,
manifest hashes, determinism, import discipline, core arithmetic spots and the
central finite certificates/open-status declarations.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round20_ca_nonlinear import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round20_ca_nonlinear"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"

ALLOWED_STATUS = {
    "proved", "independently reproduced", "numerically supported",
    "conjectural", "refuted", "attested", "proved (finite caps)",
    "proved + certified rows", "proved reduction + certified rows; open infinity",
    "proved + finite caps", "attested/proved",
}
CLAIM_COLUMNS = ["id", "claim", "status", "evidence", "source", "assumptions",
                 "strongest_objection", "owner", "round"]
CLAIM_IDS = [f"R20CAN-{i:02d}" for i in range(1, 14)]


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


@pytest.fixture(scope="module")
def results():
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


def test_ast_imports_only_stdlib_and_lane():
    allowed_lane = "experiments.round20_ca_nonlinear"
    forbidden = {
        "random", "time", "datetime", "numpy", "scipy", "secrets",
    }
    for name in ("core.py", "sections.py", "run_all.py"):
        path = LANE_DIR / name
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    nm = alias.name
                    assert nm not in forbidden, f"forbidden import {nm} in {path.name}"
                    assert not nm.startswith("experiments.") or nm.startswith(allowed_lane), (
                        f"sibling import {nm} in {path.name}")
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                assert mod not in forbidden, f"forbidden from-import {mod} in {path.name}"
                assert not mod.startswith("experiments.") or mod.startswith(allowed_lane), (
                    f"sibling from-import {mod} in {path.name}")


def test_results_json_has_no_float_literals(results):
    def walk(node, path=""):
        assert not isinstance(node, float), f"float value at {path}"
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, f"{path}.{k}")
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]")
    walk(results)


def test_manifest_hashes_match_committed_files():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round20_ca_nonlinear"
    assert manifest["owner"] == "round20-ca-nonlinear"
    assert manifest["round"] == 20
    assert manifest["prefix"] == "R20CAN-"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round20_ca_nonlinear.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round20_ca_nonlinear.py"
    assert manifest["all_checks_passed"] is True
    assert manifest["checks_passed"] == manifest["check_count"]
    assert manifest["claim_count"] == 13
    rp = LANE_DIR / manifest["results_file"]
    assert _sha256(rp) == manifest["results_sha256"]
    assert rp.stat().st_size == manifest["results_bytes"]
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), f"missing source {rel}"
        assert _sha256(p) == want, f"hash mismatch {rel}"
    for required in (
        "tests/test_round20_ca_nonlinear.py",
        "experiments/round20_ca_nonlinear/core.py",
        "experiments/round20_ca_nonlinear/sections.py",
        "experiments/round20_ca_nonlinear/run_all.py",
        "experiments/round20_ca_nonlinear/notes.md",
        "experiments/round20_ca_nonlinear/claims.tsv",
        "experiments/round20_ca_nonlinear/__init__.py",
    ):
        assert required in manifest["source_sha256"]


def test_claims_ledger_schema():
    with CLAIMS_PATH.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        assert reader.fieldnames == CLAIM_COLUMNS
        rows = list(reader)
    assert len(rows) == 13
    assert [r["id"] for r in rows] == CLAIM_IDS
    for r in rows:
        assert r["status"] in ALLOWED_STATUS, r["status"]
        assert r["owner"] == "round20-ca-nonlinear"
        assert r["round"] == "20"
        assert r["claim"].strip() and r["evidence"].strip()
        assert r["strongest_objection"].strip()


def test_theorem_ids_and_checks_present(results):
    assert list(results["theorems"].keys()) == [f"R20CAN-{i:02d}" for i in range(1, 14)]
    assert results["summary"]["all_checks_passed"] is True
    assert results["summary"]["check_count"] == results["summary"]["checks_passed"]
    assert results["summary"]["check_count"] >= 12
    assert all(c["ok"] for c in results["checks"])
    assert len(results["obstruction_register"]) >= 10
    kinds = {o["kind"] for o in results["obstruction_register"]}
    assert "open" in kinds and "scope" in kinds
    for cert in results["certificates"].values():
        assert cert["all_checks_pass"] is True


def test_core_rule150_inverse_order_and_duality():
    assert core.rule150_p(5) == 0b10011
    assert core.rule150_q_closed(5) == 0b01101
    assert core.rule150_p(4) == core.rule150_q_closed(4) == 11
    for n in (4, 5, 7, 8, 10, 11, 13, 16, 25, 37, 46):
        if n % 3 == 0:
            continue
        P = core.rule150_p(n)
        Q = core.rule150_q_closed(n)
        assert core.poly_mul(P, Q, n) == 1
        assert core.signed_radius(P, n) == 1
        assert core.signed_radius(Q, n) == (n - 1) // 2
        assert (P == Q) == (n == 4)
    assert core.support_list(core.rule150_q_closed(7), 7) == [0, 1, 3, 4, 6]
    assert core.weight(core.rule150_q_closed(10)) == 7
    assert core.order_poly(core.rule150_p(5), 5, 1000) == 3
    assert core.order_poly(core.rule150_p(7), 7, 1000) == 7
    assert core.order_poly(core.rule150_p(11), 11, 5000) == 31
    assert core.order_poly(core.rule150_p(37), 37, 100000) == 29127
    # tau(P) = Q and duality gap formula
    for n in (5, 7, 8, 10, 11):
        P = core.rule150_p(n)
        Q = core.rule150_q_closed(n)
        assert core.tau_poly(P, n) == Q
        d = core.order_poly(P, n, 100000)
        assert core.canonical_d1(n, 0, d - 1) - core.canonical_d1(n, 0, 1) == d - 2


def test_core_eca_bijections_qmin_and_depth_certs():
    assert [r for r, _ in core.bijective_eca_rules(4)] == sorted(core.AFFINE_ECA_RULES)
    assert len(core.bijective_eca_rules(5)) == 16
    assert len(core.bijective_eca_rules(8)) == 8
    assert len(core.bijective_eca_rules(10)) == 8
    assert len(core.bijective_eca_rules(11)) == 16
    assert core.mealy_q_min_eca(1) == 3
    assert core.mealy_q_min_eca(128) == 3
    assert core.mealy_q_min_eca(45) == 4
    assert core.mealy_q_min_eca(150) == 4
    assert core.mealy_q_min_eca(89) == 3
    assert core.mealy_q_min_eca(170) == 1
    assert core.mealy_q_min_eca(240) == 2
    assert dict(core.eca_q_min_distribution()) == {1: 6, 2: 22, 3: 88, 4: 140}
    assert core.mealy_q_min_linear(core.rule150_p(5), 5) == 4
    assert core.mealy_q_min_linear(core.rule150_q_closed(5), 5) == 16
    assert core.mealy_q_min_linear(core.rule150_q_closed(7), 7) == 64
    assert core.mealy_q_min_linear(core.rule150_q_closed(8), 8) == 64
    assert core.mealy_q_min_linear(core.rule150_q_closed(10), 10) == 256
    # four-site shift/inverse facts
    n = 4
    assert core.eca_rule_map(170, n) == core.linear_map_from_mask(core.mask((1,), n), n)
    assert core.eca_rule_map(240, n) == core.linear_map_from_mask(core.mask((-1,), n), n)
    assert core.eca_rule_map(150, n) == core.linear_map_from_mask(core.rule150_p(n), n)
    two, _ = core.word_depths(n, (core.mask((1,), n), core.mask((-1,), n),
                                   core.rule150_p(n)))
    plus, _ = core.word_depths(n, (core.mask((1,), n), core.rule150_p(n)))
    assert two[core.mask((-1,), n)] == 1
    assert plus[core.mask((-1,), n)] == 3
    assert two[core.rule150_p(n)] == 1
    # Q_4 nonlinear depth exact 1, Q_5 exact 2, Q_7 exact 6
    q4 = core.linear_map_from_mask(core.rule150_q_closed(4), 4)
    assert core.affine_group_bfs(4, q4)["target_depth"] == 1
    for n in (5, 7):
        qmap = core.linear_map_from_mask(core.rule150_q_closed(n), n)
        info = core.mitm_nonlinear_radius1_depth(n, 2 if n == 5 else 6, qmap)
        assert info["found_depth"] == (2 if n == 5 else 6)
        maps = dict(core.bijective_eca_rules(n))
        assert core.compose_sequence(info["witness_rules_chronological"], maps) == qmap


def test_core_layout_L2_witness_n8_and_ten_cell_spots():
    n = 8
    p = core.rule150_p(8)
    q = core.mask((5,), 8)
    rp, lp, _ = core.R_circ_with_layouts(p, n)
    rq, lq, _ = core.R_circ_with_layouts(q, n)
    rpq, _, _ = core.R_circ_with_layouts(core.poly_mul(p, q, n), n)
    us = core.units_mod(n)
    shared = min(core.radius_in_layout(p, n, m) + core.radius_in_layout(q, n, m)
                 for m in us)
    assert (rp, lp) == (1, [1, 7])
    assert (rq, lq) == (1, [3, 5])
    assert rpq == 4
    assert shared == 4
    assert rp + rq + 1 == 3
    # ten-cell direct checks
    assert core.bijective_eca_rules(10) and len(core.bijective_eca_rules(10)) == 8
    assert core.local_degree(150) == 1
    assert core.local_degree(45) == 2
    assert core.dependency_offsets_local(150) == (-1, 0, 1)
    assert core.dependency_offsets_local(204) == (0,)


def test_committed_results_values_match_core_spot_checks(results):
    c2 = results["certificates"]["rule150_inverse_duality"]
    assert c2["inverse_row_count"] == 38
    assert c2["failures"] == 0
    c7 = results["certificates"]["order_ratio_reduction"]
    assert c7["row_count"] == 29
    assert c7["max_ratio_row"]["n"] == 37
    assert c7["max_ratio_row"]["ratio"] == [14563, 9]
    assert c7["equality_ns"] == [4, 5, 8, 16, 32]
    assert c7["open_status"]["status"] == "open"
    assert c7["open_status"]["certified_lower_bound"] == [29127, 37]
    l1 = {r["n"]: r for r in results["certificates"]["charged_layout_L1"]["rows"]}
    assert l1[10]["charged_unit_price_min_total"] == 4
    assert l1[10]["best_fixed_layout_depth"] == 5
    assert l1[11]["charged_unit_price_min_total"] == 7
    assert l1[11]["best_fixed_layout_depth"] == 15
    assert l1[13]["charged_unit_price_min_total"] == 3
    assert l1[13]["best_fixed_layout_depth"] == 5
    ten = results["certificates"]["ten_cell_enumeration"]
    assert ten["bijective_count"] == 8
    assert ten["nonlinear_radius1_depth_Q10"] == 5
    assert ten["ring_dependency_equals_local_for_all_256"] is True
    four = results["certificates"]["four_site_shift_inverse"]
    assert four["depth_Sinv_two_sided"] == 1
    assert four["depth_Sinv_one_sided"] == 3
    assert four["P4_equals_Q4"] is True
    hd = results["certificates"]["higher_dimensional"]
    assert [r["dims"] for r in hd["rows"]] == [[4, 5], [4, 7], [5, 7], [5, 8]]
    assert all(r["lambda_mismatches"] == 0 for r in hd["rows"])
    assert all(r["Vol_aut_p"] == 9 for r in hd["rows"])
    sm = results["certificates"]["streaming_memory"]
    assert sm["q_min_distribution_all_256"] == {"1": 6, "2": 22, "3": 88, "4": 140}
    assert sm["nonlinear_bijective_q_min"]["89"] == 3
    assert sm["nonlinear_bijective_q_min"]["45"] == 4


def test_determinism_committed_results_equal_rebuild(results):
    rebuilt = run_all.rebuild_blob(run_all.build_results()).decode("utf-8")
    assert rebuilt == RESULTS_PATH.read_text(encoding="utf-8")
