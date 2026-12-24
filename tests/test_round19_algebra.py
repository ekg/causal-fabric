"""Tests for Round-19 lane ``round19_algebra`` (prefix R19ALG-)."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

import pytest

from experiments.round19_algebra import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round19_algebra"


def _load_results():
    return json.loads((LANE_DIR / "data" / "results.json").read_text(encoding="utf-8"))


def _load_manifest():
    return json.loads((LANE_DIR / "manifest.json").read_text(encoding="utf-8"))


def _assert_json_exact(obj, path="root"):
    if isinstance(obj, float):
        raise AssertionError(f"float found at {path}")
    if isinstance(obj, Fraction):
        raise AssertionError(f"Fraction found at {path}")
    if isinstance(obj, dict):
        for k, v in obj.items():
            _assert_json_exact(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            _assert_json_exact(v, f"{path}[{i}]")


def test_results_schema_and_no_floats():
    results = _load_results()
    assert results["lane"] == "round19_algebra"
    assert results["prefix"] == "R19ALG-"
    assert results["summary"]["check_count"] == 8
    assert results["summary"]["check_failures"] == 0
    assert results["summary"]["failed_checks"] == []
    _assert_json_exact(results)
    for name in results["summary"]["check_names"]:
        assert results["checks"][name]["check_ok"] is True


def test_manifest_hashes_and_source_coverage():
    manifest = _load_manifest()
    results_path = LANE_DIR / "data" / "results.json"
    blob = results_path.read_bytes()
    assert manifest["results_sha256"] == hashlib.sha256(blob).hexdigest()
    assert manifest["results_bytes"] == len(blob)
    src = manifest["source_sha256"]
    expected = [
        "experiments/round19_algebra/__init__.py",
        "experiments/round19_algebra/core.py",
        "experiments/round19_algebra/sections.py",
        "experiments/round19_algebra/run_all.py",
        "experiments/round19_algebra/notes.md",
        "experiments/round19_algebra/claims.tsv",
        "tests/test_round19_algebra.py",
    ]
    for rel in expected:
        assert rel in src, rel
        assert src[rel] == hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
    assert manifest["check_count"] == 8
    assert manifest["claim_count"] == 9


def test_claims_tsv_shape():
    text = (LANE_DIR / "claims.tsv").read_text(encoding="utf-8").splitlines()
    assert text[0].split("\t") == [
        "id", "claim", "status", "evidence", "source",
        "assumptions", "strongest_objection", "owner", "round",
    ]
    rows = [ln for ln in text[1:] if ln.strip()]
    assert len(rows) == 9
    allowed = {"proved", "independently reproduced", "conjectural", "refuted", "open"}
    ids = []
    for ln in rows:
        cols = ln.split("\t")
        assert len(cols) == 9, (len(cols), ln[:80])
        assert cols[0].startswith("R19ALG-")
        assert cols[2] in allowed
        assert cols[7] == "round19-algebra"
        assert cols[8] == "19"
        ids.append(cols[0])
    assert ids[0] == "R19ALG-01"
    assert len(set(ids)) == len(ids)


def test_deterministic_results_rebuild():
    results = _load_results()
    rebuilt = run_all.build_results()
    blob_new = (json.dumps(rebuilt, sort_keys=True, indent=2) + "\n").encode("utf-8")
    blob_old = (LANE_DIR / "data" / "results.json").read_bytes()
    assert blob_new == blob_old


def test_sources_startup_recorded():
    s = _load_results()["checks"]["sources_and_status"]
    assert s["startup_web_search"]["performed_before_any_lane_edit"] is True
    assert "my1iydfbpzfqk8" in s["startup_web_search"]["search_response_ids"]
    assert "my1izba2a8wpzl" in s["startup_web_search"]["fetch_response_ids"]
    ids = {x["id"] for x in s["sources"]}
    assert {"KINSER09", "INGLETON71", "YEHL18", "ZY98"}.issubset(ids)


def test_no_forbidden_imports_in_evidence_modules():
    banned = ("numpy", "scipy", "random", "time", "datetime", "sympy")
    for name in ["core.py", "sections.py"]:
        text = (LANE_DIR / name).read_text(encoding="utf-8")
        for line in text.splitlines():
            stripped = line.strip()
            if stripped.startswith("import ") or stripped.startswith("from "):
                low = stripped.lower()
                for bad in banned:
                    assert bad not in low, (name, stripped)
                assert "round17" not in low and "round18" not in low


def test_linear_factorization_recompute():
    res = _load_results()["checks"]["linear_factorization_theorem"]
    assert res["exhaustive_F2"]["pairs_checked"] == 320
    assert res["exhaustive_F2"]["mismatch_count"] == 0
    # direct exact recomputation
    M = [[1, 0, 1], [0, 1, 1]]
    L_ok = [[1, 1, 2]]
    L_bad = [[1, 0, 0]]
    assert core.is_rowspace_contained(L_ok, M, "F3") is True
    assert core.is_rowspace_contained(L_bad, M, "F3") is False
    A = core.factor_matrix(L_ok, M, "F3")
    assert A == [[1, 1]]
    assert core.mat_mul(A, M, "F3") == L_ok
    assert core.factor_matrix(L_bad, M, "F3") is None


def test_organization_gap_and_nonlinear_separation():
    res = _load_results()["checks"]["linear_network_and_organization_gap"]
    assert res["networks"]["valid_F2"]["result"]["ok"] is True
    assert res["networks"]["bad_vertex_containment_F2"]["result"]["ok"] is False
    assert res["scalar_rank_relaxation_gap"]["gap_witness"] is True
    beh = res["nonlinear_vs_linear_behavior_F2_2"]
    assert beh["AND_classes"] == 2 and beh["AND_fiber_sizes"] == [1, 3]
    assert beh["AND_min_linear_boundary_rank"] == 2
    assert beh["XOR_min_linear_boundary_rank"] == 1
    F_AND = [0, 0, 0, 1]
    assert core.period_subspace_dim(F_AND, "F2", 2) == 0


def test_partition_dictionary_and_losses():
    res = _load_results()["checks"]["partition_rank_dictionary_and_loss"]
    raw = res["raw_class_count_vs_entropy"]
    assert raw["raw_additive_submodularity_fails"] is True
    assert raw["two_partition_class_count_cost_violations"] == 0
    assert res["witness_class_count_cost_submodularity_violations"] == 2
    assert res["partition_lattice_nonmodularity"]["modular_equality_in_entropy_units"] is False
    assert res["subspace_lattice_modularity"]["modularity_holds"] is True


def test_ingleton_witness_and_u24():
    res = _load_results()["checks"]["ingleton_and_representability"]
    w = res["entropic_ingleton_witness"]
    assert w["ingleton_lhs_product"] == 2592
    assert w["ingleton_rhs_product"] == 2500
    assert w["entropic_ingleton_violated"] is True
    assert w["class_count_cost_submodular"] is False
    u = res["U_2_4_field_dependence"]
    assert u["representable_over_F2"] is False
    assert u["representable_over_F3"] is True
    assert u["representable_over_Q"] is True
    assert res["F2_subspace_quadruples"]["checked"] == 625
    assert res["F2_subspace_quadruples"]["violation_count"] == 0


def test_ca_transfer_ring_and_cut_rank():
    res = _load_results()["checks"]["ca_transfer_ring_and_cut_rank_recovery"]
    assert res["transfer_ring"]["rule_census"][0]["rank_formula_mismatches"] == 0
    rows = {r["n"]: r for r in res["transfer_ring"]["rule150_rows"]}
    assert rows[4]["rank"] == 4 and rows[4]["expected_invertible"] is True
    assert rows[6]["expected_invertible"] is False and rows[6]["rank"] < 6
    assert res["cut_rank_recovery"]["checks"] == 76
    assert res["cut_rank_recovery"]["mismatch_count"] == 0
    # direct recomputation: Rule 90 on n=4
    p = 0b11
    M = core.transfer_matrix(p, 4)
    assert core.rank(M, "F2") == 4 - core.poly_deg(core.poly_gcd(p, (1 << 4) | 1))


def test_tensor_restriction_and_flattening_submodularity():
    res = _load_results()["checks"]["tensor_restriction_and_flattening_spectra"]
    w4 = res["W4_restriction"]
    assert w4["monotone_all_cuts"] is True
    assert w4["invertible_leg0_preserves_all_cuts"] is True
    assert w4["strict_drop_masks"] == [1, 14]
    sub = res["flattening_profile_submodularity"]["T_flatten_submod"]
    assert sub["raw_failure_count"] > 0
    assert sub["normalized_failure_count"] > 0
    # direct exact recomputation of the interior normalized failure masks (7,11)
    t = [0, 1, 0, 0, 1, 0, 0, 1, 1, 0, 1, 1, 1, 0, 1, 0]
    dims = [2, 2, 2, 2]
    rho = {m: core.rank(core.flatten(t, dims, [i for i in range(4) if (m >> i) & 1], "Q"), "Q")
           for m in range(16)}
    assert rho[7] + rho[11] < rho[15] + rho[3]


def test_machine_ledger_and_open():
    res = _load_results()["checks"]["machine_ledger_and_open"]
    counts = res["category_counts"]
    assert counts["proved"] >= 5
    assert counts["recovered"] >= 3
    assert counts["open"] >= 3
    assert len(res["honest_negatives"]) >= 4
    assert res["caps"]["note"].startswith("all bounded checks")
