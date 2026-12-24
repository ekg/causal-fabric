"""Exact assertions for the Round-18 CA bridge audit lane."""

from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round18_ca_bridge_audit import core, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round18_ca_bridge_audit"
RESULTS = json.loads((LANE_DIR / "data" / "results.json").read_text(encoding="utf-8"))
MANIFEST = json.loads((LANE_DIR / "manifest.json").read_text(encoding="utf-8"))


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_manifest_hashes_and_counts():
    assert MANIFEST["results_sha256"] == _sha(LANE_DIR / "data" / "results.json")
    assert MANIFEST["results_bytes"] == (LANE_DIR / "data" / "results.json").stat().st_size
    assert MANIFEST["claim_count"] == 11
    for rel, h in MANIFEST["source_sha256"].items():
        assert _sha(ROOT / rel) == h
    assert RESULTS["check_count"] == MANIFEST["check_count"]
    assert RESULTS["failed_checks"] == []
    assert RESULTS["check_count"] >= 30


def test_target_artifacts_hash_consistent():
    for lane in ("round18_ca_spacetime", "round18_ca_bridge"):
        m = json.loads((ROOT / "experiments" / lane / "manifest.json").read_text(encoding="utf-8"))
        p = ROOT / "experiments" / lane / "data" / "results.json"
        assert _sha(p) == m["results_sha256"]
        assert p.stat().st_size == m["results_bytes"]
        assert m["claim_count"] == (11 if lane == "round18_ca_spacetime" else 12)
    assert RESULTS["target_artifacts"]["lanes"]["round18_ca_spacetime"]["summary_check_count"] == 10
    assert RESULTS["target_artifacts"]["lanes"]["round18_ca_bridge"]["summary_all_checks_pass"] is True


def test_no_floats_or_forbidden_imports():
    assert RESULTS["results_value_scan"]["float_or_complex_count"] == 0
    assert all(v["ok"] for v in RESULTS["no_substitution"]["owned_modules"].values())
    assert RESULTS["no_substitution"]["test_module"]["ok"]
    forbidden = {"numpy", "scipy", "random", "time", "datetime", "sympy"}
    for rel in (
        "experiments/round18_ca_bridge_audit/__init__.py",
        "experiments/round18_ca_bridge_audit/core.py",
        "experiments/round18_ca_bridge_audit/sections.py",
        "experiments/round18_ca_bridge_audit/run_all.py",
        "tests/test_round18_ca_bridge_audit.py",
    ):
        tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
        imports = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    imports.add(a.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports.add(node.module.split(".")[0])
            elif isinstance(node, ast.Constant) and isinstance(node.value, (float, complex)):
                raise AssertionError(f"float literal in {rel}")
        assert not (imports & forbidden), (rel, imports & forbidden)


def test_verdict_ledger_complete_and_counts():
    vl = RESULTS["verdict_ledger"]
    assert vl["target_claim_total"] == 23
    assert vl["covered_claim_count"] == 23
    assert vl["missing_ids"] == [] and vl["extra_ids"] == []
    assert vl["verdict_counts"] == {"confirmed": 14, "qualified": 8, "refuted": 1}
    by_id = {e["id"]: e["verdict"] for e in vl["entries"]}
    assert by_id["R18CAB-08"] == "refuted"
    assert by_id["R18CA-04"] == "qualified"
    assert by_id["R18CA-05"] == "qualified"
    for cid in ("R18CAB-01", "R18CAB-03", "R18CAB-04", "R18CAB-07", "R18CAB-09", "R18CAB-12"):
        assert by_id[cid] == "qualified"
    for cid in ("R18CA-02", "R18CA-03", "R18CAB-02", "R18CAB-05", "R18CAB-10", "R18CAB-11"):
        assert by_id[cid] == "confirmed"


def test_target_comparison_zero_mismatches():
    tc = RESULTS["target_comparison"]
    assert tc["mismatch_count"] == 0
    assert tc["all_compared_fields_match"] is True


def test_spacetime_rho_and_spectrum_spots():
    # closed-form inverse and radii for representative and extended n
    r = core.spacetime_rho_formula_report()
    assert r["failures"] == 0
    assert r["n_checked_target_cap"] == 38
    assert r["n_checked_extended"] == 132
    for n in (5, 7, 8, 10, 11, 13, 16, 32, 64):
        k = n // 3
        P = 1 | (1 << 1) | (1 << (n - 1))
        Q = 0
        for i in range(-k, k + 1):
            Q ^= 1 << ((3 * i) % n)
        assert core.poly_mul(P, Q, n) == 1
        assert core.rho(P, n) == 1
        assert core.rho(Q, n) == (n - 1) // 2
    # direct code-projection lambda equality on all 1022 cuts at n=5
    n = 5
    P = 1 | (1 << 1) | (1 << (n - 1))
    Q = core.inverse_poly(P, n)
    for A in core.all_labeled_cuts(n):
        assert core.lambda_direct(P, n, A) == core.lambda_direct(Q, n, A)
    # one exact Gram flat spot
    A = 3
    lam = core.lambda_direct(P, n, A)
    G = core.gram_from_map(core.linear_map(P, n), n, A)
    chk = core.flat_check(G, lam, n)
    assert chk["rank_ok"] and chk["flat_identity"] and chk["charpoly_ok"]


def test_spacetime_bfs_and_identity_edge():
    r = core.spacetime_bfs_report()
    assert r["failures"] == 0
    by_n = {x["n"]: x for x in r["rows"]}
    assert by_n[5]["depth_Q"] == 2
    assert by_n[7]["depth_Q"] == 6
    assert by_n[64]["depth_Q"] == 31
    assert r["pinned_n"] == [5, 8, 16, 32, 64]
    edge = core.spacetime_resource_table_report()["edge_cases"]
    assert edge["identity_omega_empty"] == 0
    assert edge["r18ca_04_v_rhs_identity"] == 1
    assert edge["r18ca_04_v_fails_for_identity"] is True
    assert edge["n4_P_equals_Q"] is True
    assert edge["n4_rho_P"] == 1


def test_bridge_dependence_and_unit_semigroup_spots():
    assert core.bridge_formula_validation_report()["all_checks_pass"]
    dep = core.bridge_dependence_report()
    assert dep["failures"] == 0
    assert dep["scans"]["3"]["unique_maps"] == 256
    assert dep["scans"]["4"]["unique_maps"] == 457
    assert dep["scans"]["4"]["min_depth_histogram"] == {"1": 256, "2": 201}
    sem = core.bridge_unit_semigroup_report()
    assert sem["failures"] == 0
    assert sem["rows"]["2"]["semigroup_size"] == 4
    assert sem["rows"]["5"]["semigroup_size"] == 30
    assert sem["rows"]["6"]["unreachable_units"] == 18
    assert sem["rows"]["13"]["semigroup_size"] == 1092


def test_bridge_fiber_and_reversible_counterexample():
    # N=5 pair {11,28}: equal profiles, rho 2,2, D1 4 vs 3 on all canonical cuts
    n = 5
    cuts = core.canonical_ij(n)
    full = core._full(n)
    p11 = tuple(core.lam_rows(core.circulant_rows(11, n), n, I, J, full) for (I, J) in cuts)
    p28 = tuple(core.lam_rows(core.circulant_rows(28, n), n, I, J, full) for (I, J) in cuts)
    assert p11 == p28
    assert core.dual_partner(11, n) == 28
    assert core.rho(11, n) == 2 and core.rho(28, n) == 2
    sem = core.semigroup_bfs(n)
    assert sem[11] == 4 and sem[28] == 3
    # reversible-linear refutation N=8
    rc = core.bridge_reversible_linear_counterexample_report()["8"]
    assert rc["P_mask"] == 131 and rc["Q_mask"] == 109
    assert rc["P_invertible"] and rc["Q_invertible"]
    assert rc["P_is_permutation_matrix"] is False
    assert rc["tensors_distinct"] and rc["matched_spectra"]
    assert rc["D_1_P"] == 1 and rc["D_1_Q"] == 3
    assert rc["W_R_min_P"] == 32 and rc["W_R_min_Q"] == 64
    assert rc["gap_nonzero"] is True


def test_bridge_window_counterexamples_and_p_discrepancy():
    wc = core.bridge_window_counterexamples_report()
    assert wc["example_a"]["X_A_exact"] == 2
    assert wc["example_a"]["formula_2R_R_plus_1"] == 4
    assert wc["example_a"]["V_times_X_A"] == 16
    assert wc["example_a"]["claimed_bound_2N_rho_rho_plus_1"] == 32
    assert wc["example_b"]["X_A_exact"] == 20
    assert wc["example_b"]["formula_2R_R_plus_1"] == 24
    assert wc["example_b"]["V_times_X_A"] == 160
    assert wc["example_b"]["claimed_bound_2N_rho_rho_plus_1"] == 192
    assert wc["example_b"]["sparse_poly_equals_Q"] is True
    part = core.bridge_partitioned_report()
    assert part["frobenius_failures"] == 0
    for row in part["presentations"]:
        assert row["p_composite_map_functional"] == row["q"]
        assert row["p_observed_results_json"]["P3"] == row["q"]
        assert row["p_claimed_notes_claims_tsv"]["P3"] == 1


def test_bridge_frame_and_transducer_and_composition_spots():
    fr = core.bridge_frame_depth_report()
    assert fr["failures"] == 0
    assert fr["weaker_hypothesis_counterexample"]["condition_2_to_k_plus_1_le_N"] is True
    assert fr["weaker_hypothesis_counterexample"]["depth_factor_is_two"] is False
    assert fr["rule_name_check"]["rule_102_is_c_xor_h"] is True
    tr = core.bridge_transducer_report()
    assert tr["all_checks_pass"] is True
    assert tr["prefix_rank_certificates"]["cuts_checked"] == 15
    assert tr["shift_N7"]["M_stream"] == 2
    assert tr["shift_N7"]["max_cell_cut_lambda"] == 6
    comp = core.bridge_composition_report()
    assert comp["all_checks_pass"] is True
    assert comp["closure_checks_algebra"] == 249
    assert comp["closure_failures_algebra"] == 0
    assert comp["closure_profile_pair_checks_N5"] == 225
    assert comp["closure_profile_failures_N5"] == 0


def test_discrepancy_and_risk_registers_present():
    ids = {d["id"] for d in RESULTS["discrepancy_register"]}
    assert {"D1", "D2", "D3", "D4", "D7", "D9"}.issubset(ids)
    assert len(RESULTS["qualification_register"]) >= 5
    assert len(RESULTS["open_risk_register"]) >= 5
    assert any("G. Sierra" in s["caveat"] for s in RESULTS["sources"] if s["key"] == "PIROLI_CIRAC_2020")
    assert RESULTS["discrepancy_register"]
