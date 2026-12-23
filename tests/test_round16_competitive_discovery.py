"""Tests for Round-16 Stage-B lane B5 competitive-discovery."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round16_competitive_discovery import core

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round16_competitive_discovery"


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def test_pointwise_mobius_and_gap_identity():
    sec = core.pointwise_identity_section()
    assert sec["all_pass"] is True
    assert sec["total_vectors_checked"] == 343
    # independent spot checks of both pointwise identities
    for vals in (
        [Fraction(3), Fraction(-1), Fraction(2), Fraction(0), Fraction(-2)],
        [Fraction(2), Fraction(2), Fraction(0), Fraction(-1), Fraction(3), Fraction(3)],
    ):
        n = len(vals)
        assert core.pointwise_max_mobius_check(vals, n)
        assert core.pointwise_gap_check(vals, n)


def test_reflection_identity_and_cut_decomposition():
    cfgs = core.configurations()
    assert len(cfgs) == 7
    for name, n, W, _meta in cfgs:
        refl_ok, failures = core.reflection_identity_holds(W, n)
        assert refl_ok, (name, failures)
        cut_ok, lam, cut_failures = core.cut_decomposition_check(W, n)
        assert cut_ok, (name, cut_failures)
        assert core.lambda_symmetry_holds(W, n), name
        assert all(v >= 0 for v in lam.values()), name
    # exact rectangle geometry: diagonal cut AC|BD has lambda 0, all others positive
    W_rect = core.rectangle_34_W()
    lam = core.lambda_values(W_rect, 4)
    assert lam[5] == 0  # cut mask {A,C}|{B,D}
    assert sum(1 for v in lam.values() if v > 0) == 6
    assert lam[1] == 1 and lam[3] == 2 and lam[7] == 1
    # right triangle exact: lambda are pairwise Gromov products (1,2,3)
    lam_tri = core.lambda_values(core.right_triangle_345_W(), 3)
    assert sorted(lam_tri.values()) == [Fraction(1), Fraction(2), Fraction(3)]


def test_structural_ranks_and_n5_kernel():
    sec = core.structural_rank_section(n_max=7)
    assert sec["all_ok"] is True
    assert sec["by_n"]["n=3"]["cut_map_rank_exact_Q"] == 3
    assert sec["by_n"]["n=5"]["cut_map_rank_exact_Q"] == 15
    assert sec["by_n"]["n=5"]["cut_kernel_dim"] == 11
    assert sec["by_n"]["n=6"]["cut_kernel_dim"] == 26
    assert sec["by_n"]["n=7"]["cut_map_rank_exact_Q"] == 63

    ka = core.kernel_annihilation_section(core.configurations())
    assert ka["zero_cut_function"] is True
    assert ka["all_vanishing"] is True
    assert all(r["vanishes"] for r in ka["price_pairing"])


def test_tensor_price_cut_identity_and_matched_cut_no_separation():
    cfgs = core.configurations()
    tp = core.tensor_price_section(cfgs)
    for cfg_name in ("right_triangle_3_4_5", "equilateral_side_2", "rectangle_3x4"):
        for row in tp["explicit_tensors"][cfg_name].values():
            assert row["equal"] is True, cfg_name
            assert row["h_raw"] == row["h_cut"]
    # calibration pair on symmetric equilateral side 2: both prices 6
    eq = tp["explicit_tensors"]["equilateral_side_2"]
    assert eq["rule90_t1_GHZ2"]["h_raw"] == "6"
    assert eq["rule102_t1_EPR_triangle"]["h_raw"] == "6"
    assert eq["rule90_frame_0_4"]["h_raw"] == "12"
    # all matched-cut kernel tests preserve cut profile and price
    for cfg_name, row in tp["matched_cut_no_separation"].items():
        assert row["all_same_cut_and_price"] is True, cfg_name
        assert len(row["tests"]) >= 1
        for t in row["tests"]:
            assert t["same_cut_profile"] is True
            assert t["same_price"] is True


def test_local_entropies_insufficient_but_full_cuts_determine():
    tp = core.tensor_price_section(core.configurations())
    rect = tp["explicit_tensors"]["rectangle_3x4"]
    assert rect["Delta_ABCD_2"]["h_raw"] == "7"
    assert rect["EPR_AB_x_EPR_CD"]["h_raw"] == "6"
    assert rect["EPR_AC_x_EPR_BD"]["h_raw"] == "10"
    info = tp["local_entropies_insufficient"]["rectangle_3x4"]
    assert info["all_local_entropies_equal"] is True
    assert info["cut_profiles_differ"] is True


def test_tripod_noncut_and_stabilizer_gap():
    tr = core.tripod_section()
    euc = tr["euclidean_triple_side2"]
    assert euc["reflection_identity"] is True
    assert euc["cut_decomposition"] is True
    trip = tr["tripod_contact_values_conditional"]
    assert trip["defect_2delta_minus_sum_pairs"] == "-2/3"
    assert trip["reflection_residual_lhs_minus_rhs"] == "-2/3"
    assert trip["cut_prediction_from_pairs"] == "3"
    assert trip["cut_gap_prediction_minus_actual"] == "1/3"
    assert trip["cut_span_member"] is False
    gap = tr["stabilizer_price_gap"]
    assert gap["grid_count"] == 256
    assert gap["difference_equals_minus_g_over_3"] is True


def test_ca_lab_profiles():
    ca = core.ca_lab_section()
    assert ca["t1_profiles_equal"] is True
    assert ca["t1_prices_equal"] is True
    expected = {
        (90, 1): ({0: 2, 1: 2, 2: 2}, 6),
        (90, 2): ({0: 4, 1: 4, 2: 4}, 12),
        (90, 3): ({0: 6, 1: 6, 2: 6}, 18),
        (102, 1): ({0: 2, 1: 2, 2: 2}, 6),
        (102, 2): ({0: 4, 1: 4, 2: 4}, 12),
        (102, 3): ({0: 6, 1: 6, 2: 6}, 18),
    }
    for row in ca["rows"]:
        prof, price = expected[(row["rule"], row["t"])]
        assert row["party_log2_cut_ranks"] == prof
        assert row["euclidean_symmetric_price"] == price


def test_manifest_and_results_integrity():
    results_path = LANE_DIR / "data" / "results.json"
    manifest_path = LANE_DIR / "manifest.json"
    assert results_path.exists()
    assert manifest_path.exists()
    results = json.loads(results_path.read_text(encoding="utf-8"))
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round16_competitive_discovery"
    assert manifest["owner"] == "round16-competitive-discovery"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == _sha256(results_path)
    assert manifest["results_bytes"] == len(results_path.read_text(encoding="utf-8").encode("utf-8"))
    for rel, want in manifest["source_sha256"].items():
        assert _sha256(ROOT / rel) == want, rel
    assert results["pointwise_identities"]["all_pass"] is True
    assert results["structural_ranks"]["all_ok"] is True
    assert results["configurations"]["all_ok"] is True
    assert results["kernel_n5"]["all_vanishing"] is True
    assert results["tripod_noncut"]["stabilizer_price_gap"]["difference_equals_minus_g_over_3"] is True
    assert all(
        v["all_same_cut_and_price"]
        for v in results["tensor_prices"]["matched_cut_no_separation"].values()
    )
