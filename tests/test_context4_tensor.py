"""Deterministic tests for Round-4 lane 5 constrained contextual tensor rank."""

from __future__ import annotations

import json
from pathlib import Path

from experiments.context4_tensor import core, witnesses
from experiments.contextual_tensor.exact_linalg import rank_fraction

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "experiments" / "context4_tensor" / "data"


def test_unrestricted_formula_and_lower_bound_exhaustive_2x2():
    out = witnesses.unrestricted_formula_exhaustive_check_gf2()
    assert out["cases"] == 16 * 16 * 5
    assert out["all_ok"] is True
    assert out["mismatch_count"] == 0

    # Sanity limits of the unrestricted formula.
    T = [1, 2]
    U = [1, 2]
    assert core.unrestricted_min_rank_gf2(T, U, [])["unrestricted_min_rank"] == 0
    assert core.unrestricted_min_rank_gf2(T, [], [1, 2])["unrestricted_min_rank"] == 0
    assert core.unrestricted_min_rank_gf2(T, U, [1, 2])["unrestricted_min_rank"] == core.constraint_rows_gf2(
        T, U, [1, 2]
    )["target_rank"]
    # A non-coordinate context on T=I2: rank(W T|_full) = 1.
    info = core.unrestricted_min_rank_gf2([1, 2], [1, 2], [3])
    assert info["target_rows"] == [3]
    assert info["target_rank"] == 1


def test_diagonal_sparse_minimal_witness_gf2_and_q():
    gf2 = witnesses.diagonal_sparse_witness_gf2()
    assert gf2["target_rank"] == 1
    assert gf2["unrestricted_min_rank"] == 1
    assert gf2["unrestricted_example_rank"] == 1
    assert gf2["unrestricted_example_verifies"] is True
    assert gf2["constrained_feasible"] is True
    assert gf2["constrained_min_rank"] == 2
    assert gf2["constrained_nullity"] == 0
    assert gf2["constrained_rank_histogram"] == {"2": 1}
    assert gf2["strict_gap"] is True
    assert core.verify_constraint_gf2(
        gf2["constrained_witness_rows"],
        gf2["T_rows"],
        gf2["U_basis"],
        gf2["W_rows"],
    )

    q = witnesses.diagonal_sparse_witness_q()
    assert q["target_rank"] == 1
    assert q["unrestricted_example_rank"] == 1
    assert q["unrestricted_WS"] == [1, 1]
    assert q["diag_forced_entries"] == [1, 1]
    assert q["constrained_min_rank"] == 2
    assert rank_fraction([[1, 0], [0, 1]]) == 2
    assert q["strict_gap"] is True


def test_support_free_entry_3x3_and_2x2_exhaustive_scan():
    cert = witnesses.support_free_entry_witness_gf2()
    assert cert["target_rank"] == 1
    assert cert["unrestricted_min_rank"] == 1
    assert cert["unrestricted_example_rows"] == [3, 0, 0]
    assert cert["unrestricted_example_rank"] == 1
    assert cert["unrestricted_example_verifies"] is True
    assert cert["constrained_feasible"] is True
    assert cert["constrained_nullity"] == 1
    assert cert["constrained_feasible_count"] == 2
    assert cert["constrained_min_rank"] == 2
    assert cert["constrained_rank_histogram"] == {"2": 2}
    assert cert["constrained_witness_verifies"] is True
    assert cert["strict_gap"] is True

    scan = witnesses.support_gap_scan_2x2_gf2()
    assert scan["contexts"] == 16 * 16 * 5
    assert scan["support_patterns"] == 16
    assert scan["cases"] == 16 * 16 * 5 * 16
    assert scan["strict_gap_cases"] == 72
    assert scan["gap_nullity_histogram"] == {"0": 72}
    assert scan["free_entry_gap_count"] == 0
    assert scan["all_gap_nullities_zero"] is True
    # 2x2 has strict support gaps but none with free entries; 3x3 witness does.
    assert cert["constrained_nullity"] > 0


def test_block_diagonal_direct_sum_exact_case():
    cert = witnesses.block_diagonal_certificate()
    feas = cert["aligned_feasible"]
    assert feas["formula"]["decomposition_valid"] is True
    assert feas["formula"]["feasible"] is True
    assert feas["formula"]["block_ranks"] == [2, 1]
    assert feas["formula"]["target_rank"] == 3
    assert feas["formula"]["min_rank"] == 3
    assert feas["matches_support_solver"] is True

    inf = cert["aligned_infeasible"]
    assert inf["formula"]["decomposition_valid"] is True
    assert inf["formula"]["feasible"] is False
    assert inf["formula"]["target_rank"] == 2
    assert inf["formula"]["offblock_nonzero_count"] == 1
    assert inf["formula"]["min_rank"] is None
    assert inf["support_solver"]["feasible"] is False
    assert inf["matches_support_solver"] is True

    assert cert["non_aligned_W"]["strict_gap_when_not_aligned"] is True
    assert cert["non_aligned_W"]["decomposition_invalid_example_rank"] == 1
    assert cert["non_aligned_W"]["decomposition_invalid_example_constrained"] == 2

    check = witnesses.block_diagonal_exhaustive_check_gf2()
    assert check["all_ok"] is True
    assert check["mismatch_count"] == 0
    assert check["mixing_U_flagged_invalid"] is True


def test_projection_mask_tractable_exact_case():
    cert = witnesses.projection_mask_certificates()
    for key in [
        "output_only_feasible",
        "output_only_infeasible",
        "input_only_feasible",
        "input_only_infeasible",
        "combined_feasible",
    ]:
        assert cert[key]["matches"] is True
    assert cert["output_only_feasible"]["formula"]["min_rank"] == 1
    assert cert["output_only_infeasible"]["formula"]["output_image_ok"] is False
    assert cert["output_only_infeasible"]["formula"]["min_rank"] is None
    assert cert["input_only_feasible"]["formula"]["min_rank"] == 1
    assert cert["input_only_infeasible"]["formula"]["input_factor_ok"] is False
    assert cert["input_only_infeasible"]["formula"]["min_rank"] is None
    assert cert["combined_feasible"]["formula"]["min_rank"] == 1

    check = witnesses.projection_mask_exhaustive_check_gf2()
    assert check["cases"] == 16 * 16 * 5 * 4 * 4
    assert check["all_ok"] is True
    assert check["mismatch_count"] == 0
    assert check["feasible_cases"] + check["infeasible_cases"] == check["cases"]


def test_bell_local_product_operator_class():
    cert = witnesses.bell_local_operator_certificate()
    assert cert["target_rank"] == 1
    assert cert["unrestricted_min_rank"] == 1
    assert cert["unrestricted_example_rank"] == 1
    assert cert["unrestricted_example_verifies"] is True
    assert cert["local_candidates_checked"] == 256
    assert cert["exact_local_replacements"] == 6
    assert cert["local_rank_histogram"] == {"4": 6}
    assert cert["local_min_rank"] == 4
    assert cert["all_exact_satisfy_theorem_condition"] is True
    assert cert["strict_gap"] is True
    assert cert["local_min_rank"] > cert["unrestricted_min_rank"]


def test_w_state_cp_rank_over_gf2_and_q():
    cert = witnesses.w_state_cp_certificate()
    assert cert["flattening_max_rank"] == 2
    for party in ["0", "1", "2"]:
        assert cert["flattening"][party]["gf2_rank"] == 2
        assert cert["flattening"][party]["q_rank"] == 2
    assert cert["rank1_count_gf2"] == 27
    assert cert["all_rank1_distinct"] is True
    assert cert["rank1_matches_w"] is False
    assert cert["sums_of_at_most_2_rank1_checked"] == 378
    assert cert["representable_with_le_2_terms_gf2"] is False
    assert cert["three_term_decomposition_matches_gf2"] is True
    assert cert["cp_rank_gf2"] == 3
    assert cert["cp_rank_q_or_c"] == 3
    assert cert["contextual_flattening_rank_full_observation"] == 2
    assert cert["constrained_min_cp_rank"] == 3
    assert cert["strict_gap_over_gf2"] is True
    assert cert["strict_gap_over_q_or_c"] is True
    assert cert["slice_determinant_grid_ok"] is True
    assert "det = -alpha^2" in cert["slice_span_formula"]


def test_w_state_mps_topology_contrast():
    cert = witnesses.w_state_mps_certificate()
    assert cert["contraction_matches_w_state"] is True
    assert cert["contraction"] == witnesses.w_state_entries()
    assert cert["bond_dimensions"] == [2, 2]
    assert cert["max_bond_dimension"] == 2
    assert cert["cut_flattening_ranks"] == {
        "cut_A_BC_rank": 2,
        "cut_AB_C_rank": 2,
        "min_max_bond_dim": 2,
    }
    assert cert["min_max_bond_dim_theorem_check"] is True
    assert cert["cp_rank"] == 3
    assert cert["same_tensor_two_network_costs"] == {
        "chain_mps_max_bond": 2,
        "cp_rank": 3,
    }


def test_hankel_partial_realization_witness():
    cert = witnesses.hankel_partial_realization_certificate()
    assert cert["target_rank"] == 1
    assert cert["unrestricted_min_rank"] == 1
    assert cert["T_rank"] == 1
    assert cert["hankel_feasible_h"] == [[0, 1, 0], [0, 1, 1]]
    assert cert["hankel_rank_histogram"] == {"2": 2}
    assert cert["hankel_min_rank"] == 2
    assert cert["q_example_ranks"] == [2, 2]
    assert cert["strict_gap"] is True
    assert rank_fraction([[0, 1], [1, 0]]) == 2


def test_nonlinear_observation_scope():
    cert = witnesses.nonlinear_observation_certificate()
    assert cert["linear_observation"]["min_rank"] == 1
    assert cert["nonlinear_min_rank"] == 2
    assert cert["strictly_larger_than_linear"] is True
    assert cert["feasible_count"] == 6
    assert cert["feasible_ranks"] == [2, 2, 2, 2, 2, 2]
    assert cert["linear_candidates_checked"] == 16
    for S_rows in cert["feasible_examples"]:
        for x in range(4):
            sx = core.apply_rows_gf2(S_rows, x)
            assert (sx != 0) == (x != 0)


def test_stored_certificate_file_consistent():
    path = DATA / "results.json"
    assert path.exists()
    data = json.loads(path.read_text())
    assert data["metadata"]["schema"] == "context4-tensor-lane5-v1"
    cert = data["certificates"]
    summary = cert["summary"]
    assert summary["unrestricted_exhaustive_ok"] is True
    assert summary["block_exhaustive_ok"] is True
    assert summary["projection_exhaustive_ok"] is True
    assert summary["all_strict_gaps_verified"] is True
    assert summary["wire_topology_contrast_verified"] is True
    assert summary["scope_contrasts"]["w_state_same_tensor"] == {
        "flattening_rank": 2,
        "cp_rank": 3,
        "chain_mps_max_bond": 2,
    }
    assert cert["diagonal_gf2"]["strict_gap"] is True
    assert cert["support_free_entry"]["constrained_min_rank"] == 2
    assert cert["bell_local"]["local_min_rank"] == 4
    assert cert["w_state_cp"]["cp_rank_gf2"] == 3
    assert cert["w_state_mps"]["max_bond_dimension"] == 2
    assert cert["hankel_partial_realization"]["hankel_min_rank"] == 2
    assert cert["nonlinear_observation"]["nonlinear_min_rank"] == 2
    assert cert["support_gap_scan_2x2"]["all_gap_nullities_zero"] is True
    assert cert["projection_mask_exhaustive"]["mismatch_count"] == 0
    assert cert["unrestricted_formula_exhaustive"]["cases"] == 1280
