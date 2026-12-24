"""Tests for the Round-19 lane `round19_ca_recovery`.

Exact arithmetic assertions only; no float certificates.  Checks schema,
manifest, determinism, no-sibling/no-random/no-clock imports, declared
models, recovered Round-18 theorems, new attainability/communication
results, obstruction register and provenance.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round19_ca_recovery import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round19_ca_recovery"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = ROOT / "tests" / "test_round19_ca_recovery.py"

ALLOWED_STATUS = {
    "proved", "independently reproduced", "numerically supported",
    "conjectural", "refuted", "attested",
}
CLAIM_COLUMNS = ["id", "claim", "status", "evidence", "source", "assumptions",
                 "strongest_objection", "owner", "round"]
CLAIM_IDS = [f"R19CA-{i:02d}" for i in range(1, 14)]


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


@pytest.fixture(scope="module")
def results():
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Structural / provenance / schema
# ---------------------------------------------------------------------------


def test_ast_imports_only_stdlib_and_lane():
    allowed_lane = "experiments.round19_ca_recovery"
    forbidden = {
        "random", "time", "datetime", "numpy", "scipy", "secrets",
        "itertools",
    }
    # itertools import is local inside a function; allow it explicitly
    allowed_local = {"itertools"}
    for path in (LANE_DIR / "core.py", LANE_DIR / "sections.py", LANE_DIR / "run_all.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    name = alias.name
                    if name not in allowed_local:
                        assert name not in forbidden, f"forbidden import {name} in {path.name}"
                    assert not name.startswith("experiments.") or name.startswith(allowed_lane), (
                        f"sibling import {name} in {path.name}")
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                assert mod not in forbidden or mod in allowed_local, (
                    f"forbidden from-import {mod} in {path.name}")
                assert not mod.startswith("experiments.") or mod.startswith(allowed_lane), (
                    f"sibling from-import {mod} in {path.name}")
                for alias in node.names:
                    assert alias.name not in forbidden or alias.name in allowed_local


def test_results_json_has_no_float_literals():
    def walk(node, path=""):
        assert not isinstance(node, float), f"float value at {path}"
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, f"{path}.{k}")
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]")
    walk(json.loads(RESULTS_PATH.read_text(encoding="utf-8")))


def test_manifest_hashes_match_committed_files():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round19_ca_recovery"
    assert manifest["owner"] == "round19-ca-recovery"
    assert manifest["round"] == 19
    assert manifest["prefix"] == "R19CA-"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round19_ca_recovery.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round19_ca_recovery.py"
    assert manifest["all_checks_passed"] is True
    assert manifest["check_count"] == 10
    assert manifest["checks_passed"] == 10
    assert manifest["claim_count"] == 13
    rp = LANE_DIR / manifest["results_file"]
    assert _sha256(rp) == manifest["results_sha256"]
    assert rp.stat().st_size == manifest["results_bytes"]
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), f"missing source {rel}"
        assert _sha256(p) == want, f"hash mismatch {rel}"
    for required in (
        "tests/test_round19_ca_recovery.py",
        "experiments/round19_ca_recovery/core.py",
        "experiments/round19_ca_recovery/sections.py",
        "experiments/round19_ca_recovery/run_all.py",
        "experiments/round19_ca_recovery/notes.md",
        "experiments/round19_ca_recovery/claims.tsv",
        "experiments/round19_ca_recovery/__init__.py",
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
        assert r["status"] in ALLOWED_STATUS
        assert r["owner"] == "round19-ca-recovery"
        assert r["round"] == "19"
        assert r["claim"].strip() and r["evidence"].strip()
        assert r["strongest_objection"].strip()


def test_determinism_committed_results_equal_rebuild(results):
    rebuilt = run_all.rebuild_blob(run_all.build_results()).decode("utf-8")
    assert rebuilt == RESULTS_PATH.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# Core exact arithmetic sanity
# ---------------------------------------------------------------------------


def test_core_gf2_rule150_and_radii():
    p5 = core.rule150_p(5)
    q5 = core.rule150_q_closed(5)
    assert p5 == 0b10011
    assert q5 == 0b01101
    assert core.poly_mul_gf2(p5, q5, 5) == 1
    assert core.signed_radius(p5, 5) == 1
    assert core.signed_radius(q5, 5) == 2
    p7 = core.rule150_p(7)
    q7 = core.rule150_q_closed(7)
    assert core.support_list(q7, 7) == [0, 1, 3, 4, 6]
    assert core.poly_mul_gf2(p7, q7, 7) == 1
    assert core.signed_radius(q7, 7) == 3
    for n in (5, 7, 8, 10, 11, 13, 16, 25, 32):
        assert core.rule150_q_closed(n) == core.predicted_inverse_support_mask(n)
        assert core.signed_radius(core.rule150_q_closed(n), n) == (n - 1) // 2
    assert core.rule150_p(4) == core.rule150_q_closed(4)


def test_core_intrinsic_and_order_values():
    # R_circ/R_tw separations
    for n, expected in ((5, 1), (7, 2), (8, 2), (10, 3), (11, 3), (13, 4), (16, 5)):
        q = core.rule150_q_closed(n)
        assert core.R_circ(q, n) == expected
        assert core.R_tw(q, n) == expected
        assert core.R_circ(core.rule150_p(n), n) == 1
    # Order values at small n (exact repeated multiplication)
    assert core.order_rule150(5, cap=1000) == 3
    assert core.order_rule150(7, cap=1000) == 7
    assert core.order_rule150(11, cap=5000) == 31
    assert core.order_rule150(13, cap=5000) == 21
    assert core.order_rule150(8, cap=1000) == 4
    assert core.order_rule150(16, cap=1000) == 8


def test_core_suffix_profile_and_mealy():
    assert core.profile_classes(0, 1, 8) == 2  # AND on {0,1}
    assert core.mealy_q(0, 1, 8, 1) == 2
    and_past_tt = core.rule_truth_table(-2, -1, lambda z: z[0] & z[1])
    assert core.profile_classes(-2, -1, and_past_tt) == 3
    assert core.mealy_q(-2, -1, and_past_tt, 0) == 3
    for r in (1, 127, 128, 254):
        assert core.profile_classes(-1, 1, core.eca_tt(r)) == 3
    for r in (45, 150):
        assert core.profile_classes(-1, 1, core.eca_tt(r)) == 4
    # Threshold W=3 theta=2: C(3,0)+C(3,1)+C(3,2)=1+3+3=7
    tt = core.canonical_rule_tt(3, core.threshold_F(3, 2))
    assert core.profile_classes(0, 3, tt) == 7
    # Class-A AND-shift W=2
    tt = core.class_a_single_point_tt(2, [1, 1])
    assert core.profile_classes(0, 2, tt) == 3


def test_core_box_dp_and_product_weights():
    assert core.dp_layered_min_cost(2, (1, 1)) == 6
    assert core.dp_layered_min_cost(3, (1, 1, 1)) == 9
    assert core.dp_layered_min_cost(3, (2, 0, 1)) == 2 * 3 + 2
    for d in (2, 3, 4, 5):
        assert core.dp_min_cost_by_depth(d, 1) == 3 ** d
        assert core.dp_min_cost_by_depth(d, d) == 3 * d
    p4 = core.rule150_p(4)
    p7 = core.rule150_p(7)
    assert core.product_mask_weights([p4, p7], [4, 7]) == 9
    q4 = core.rule150_q_closed(4)
    q7 = core.rule150_q_closed(7)
    assert core.product_mask_weights([q4, q7], [4, 7]) == 15


# ---------------------------------------------------------------------------
# Recovered theorem and new-result assertions
# ---------------------------------------------------------------------------


def test_recovered_rule150_and_intrinsic(results):
    assert results["rule150"]["failures"] == 0
    assert results["rule150"]["count"] == 38
    assert results["spectra"]["total_lambda_mismatches"] == 0
    assert results["spectra"]["total_cuts"] == 1022 + 16382
    assert results["spectra"]["total_gram_spot_failures"] == 0
    assert results["intrinsic"]["failures"] == 0
    assert results["intrinsic"]["count"] == 38
    row11 = [r for r in results["intrinsic"]["rows"] if r["n"] == 11][0]
    assert row11["R_circ_q"] == 3 and row11["R_tw_q"] == 3
    assert row11["Lambda_q"] == 3


def test_embedding_and_causal_certificates(results):
    ce = results["causal_embedding"]
    assert ce["embedding_instance_p5"]["local_compatibility_ok"] is True
    assert ce["embedding_instance_p5"]["edge_count"] == 15
    assert ce["embedding_instance_q5"]["local_compatibility_ok"] is True
    assert ce["embedding_instance_q5"]["edge_count"] == 25
    assert ce["box_dp"]["failures"] == 0
    assert ce["depth_dp"]["failures"] == 0
    assert all(r["ok"] for r in ce["product_tori"])


def test_new_attainability_theorem_values(results):
    at = results["attainability"]
    assert at["failures"] == 0
    assert at["even_equality"] == [4, 8, 16, 32]
    assert at["odd_equality"] == [5]
    assert at["max_ratio"]["n"] == 37
    assert at["max_ratio"]["ratio_str"] == "14563/9"
    row11 = [r for r in at["rows"] if r["n"] == 11][0]
    assert row11["D1_Q"] == 30 and row11["rho_Q"] == 5
    assert row11["ratio_str"] == "6/1"
    row7 = [r for r in at["rows"] if r["n"] == 7][0]
    assert row7["D1_Q"] == 6 and row7["rho_Q"] == 3
    assert row7["causal_bound_attained_Q"] is False
    row32 = [r for r in at["rows"] if r["n"] == 32][0]
    assert row32["causal_bound_attained_Q"] is True


def test_streaming_and_partitioned_certificates(results):
    st = results["streaming"]
    pvm = st["profile_vs_mealy"]
    assert pvm["exhaustive_rules"] == 276
    assert pvm["exhaustive_mismatches"] == 0
    assert pvm["past_width1_rules"] == 16
    assert pvm["past_mismatches"] == 0
    assert pvm["W3_sample_mismatches"] == 0
    assert st["class_a"]["failures"] == 0
    assert st["threshold"]["failures"] == 0
    assert st["rule150_ring_pairs"]["failures"] == 0
    assert st["layout_witness_n7"]["ok"] is True
    assert st["layout_witness_n7"]["q_min_layout"] == 16
    assert st["and_on_minus2_minus1"] == 3
    assert st["shift_minus1_to_0"] == 2
    part = results["partitioned"]
    assert part["affine_2bit"] == {"total": 24, "affine": 24}
    assert part["failures"] == 0
    by_n = {r["n"]: r for r in part["closure_rows"]}
    assert by_n[4]["closure_size"] == 48 and by_n[4]["P_n_in_closure"] is True
    assert by_n[6]["closure_size"] == 360
    assert by_n[8]["closure_size"] == 3072
    assert by_n[8]["P_n_in_closure"] is False
    assert by_n[8]["Q_n_in_closure"] is False


def test_checks_provenance_and_open_register(results):
    assert results["summary"]["check_count"] == 10
    assert results["summary"]["checks_passed"] == 10
    assert results["summary"]["all_checks_passed"] is True
    conv = results["conventions"]
    assert conv["web_search_startup_response_ids"] == ["my1iyk3lb7m3sz"]
    assert conv["source_fetch_response_ids"] == [
        "my1j1dv69c82dd", "my1j1d2g273gnc"
    ]
    assert set(results["theorems"]) == set(CLAIM_IDS)
    reg = results["obstruction_register"]
    assert reg["odd_n_order_classification"] == "open"
    assert reg["static_to_causal_bridge"] == "not claimed"
    assert reg["physical_quantum_claims"] == "not claimed"
    # provenance includes DOI and exact URL components
    src = {s["id"]: s for s in conv["sources"]}
    assert src["HSMR2019"]["doi"] == "10.1016/j.amc.2019.03.060"
    assert any("S0096300319302681" in u for u in src["HSMR2019"]["urls"])
    assert any("rapaport/communications.pdf" in u for u in src["GMRT2009"]["urls"])
