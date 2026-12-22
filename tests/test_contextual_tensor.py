"""Deterministic tests for lane 3 contextual tensor/linear rank."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from experiments.contextual_tensor import ca_blocks, certificates, linear_context, search
from experiments.contextual_tensor.exact_linalg import rank_fraction

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "experiments" / "contextual_tensor" / "data"


def test_linear_theorem_exhaustive_gf2():
    out = linear_context.exhaustive_gf2_theorem_check()
    assert out["all_ok"] is True
    assert out["mismatches"] == []
    assert out["cases"] == 16 * 16 * 5


def test_linear_lift_construction_and_sanity_limits():
    T = [[1, 2, 3], [0, 1, 1]]
    U = [[1, 0, 0], [0, 1, 1]]
    W = [[1, 0, 0], [0, 1, 1]]
    out = linear_context.minimal_replacement_q(T, U, W)
    assert out["verification"] == {"S_B_equals_L": True, "W_S_B_equals_A": True}
    assert out["rank_S"] == out["rank"] == linear_context.contextual_rank_q(T, U, W)

    # Empty environment/inputs give zero; full observation recovers T|_U.
    T2 = [[1, 2], [0, 1], [1, 0]]
    I2 = [[1, 0], [0, 1]]
    U2 = [[1, 0], [0, 1]]
    zero_W = [[0, 0, 0]]
    ident_W = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    assert linear_context.contextual_rank_q(T2, U2, zero_W) == 0
    assert linear_context.contextual_rank_q(T2, [], ident_W) == 0
    # W=I observes all outputs: rank(T2|U2) = rank(T2) = 2.
    assert linear_context.contextual_rank_q(T2, U2, ident_W) == rank_fraction(T2) == 2
    # Rank-1 restricted map.
    assert linear_context.contextual_rank_q(T2, [[1, 0]], ident_W) == 1


def test_linear_monotonicity_and_block_sparse_failures():
    mono = linear_context.monotonicity_check_q()
    assert mono["all_ok"] is True

    sparse = linear_context.sparse_diagonal_counterexample()
    assert sparse["strict_separation"] is True
    assert sparse["formula_rank"] == 1
    assert sparse["diagonal_min_rank"] == 2
    assert sparse["lift_rank"] == 1

    # Block-aligned diagonal context: formula holds; off-diagonal A infeasible.
    aligned = linear_context.block_aligned_rank_q(
        [[1, 0], [0, 2]],
        [[[1]], [[1]]],
        [[[1]], [[1]]],
    )
    assert aligned["feasible"] is True
    assert aligned["rank"] == aligned["rank_A"] == 2
    offdiag = linear_context.block_aligned_rank_q(
        [[1, 3], [0, 2]],
        [[[1]], [[1]]],
        [[[1]], [[1]]],
    )
    assert offdiag["feasible"] is False


def test_linear_maps_identical_cut_spectra_different_contextual_rank():
    ex = linear_context.linear_cut_rank_example()
    assert ex["cut_spectra_equal"] is True
    assert ex["strict"] is True
    assert ex["contextual_rank_gf2"] == {"M1": 0, "M2": 1}
    assert ex["contextual_rank_q"] == {"M1": 0, "M2": 1}
    ranks = [c["rank"] for c in ex["cut_spectra"]["M1"].values()]
    assert ranks == [2, 2, 2, 2, 4, 2, 4]
    # Explicit minimal lifts: zero for M1, rank 1 for M2.
    assert ex["lifts"]["M1"]["rank"] == 0
    assert ex["lifts"]["M2"]["rank"] == 1


def test_tensor_preimage_and_nonlinear_context_failures():
    w = linear_context.w_state_certificate()
    assert w["flattening_ranks"] == {"0": 2, "1": 2, "2": 2}
    assert w["det_is_minus_alpha2"] is True
    assert w["tensor_rank_exact"] == 3
    assert w["max_flattening_rank"] == 2
    assert w["full_observation_context_tensor_rank"] == 3 > w["max_flattening_rank"]

    arb = linear_context.arbitrary_tensor_preimage_example()
    assert arb["E_of_e000_equals_w"] is True
    assert arb["min_preimage_tensor_rank"] == 1
    assert arb["tensor_rank_of_image"] == 3
    assert arb["image_rank_exceeds_preimage_rank"] is True
    assert arb["E_is_local_boundary_contraction"] is False

    nl = linear_context.nonlinear_observation_gf2_check()
    assert nl["linear_observation_rank"] == 1
    assert nl["nonlinear_observation_min_rank"] == 2
    assert nl["strictly_larger_than_linear"] is True
    assert nl["nonlinear_feasible_ranks"] == [2, 2]
    assert nl["nonlinear_T_full_observation_linear_matches"] == 0
    assert nl["nonlinear_T_min_rank"] is None


def test_ca_blocks_match_repo_definitions_and_gluing():
    from experiments.transducer.rectangle import build_block, rank_profile as trans_profile

    for rule, w, h in [(1, 1, 1), (5, 1, 2), (22, 1, 2), (90, 2, 1), (7, 2, 1)]:
        ours = ca_blocks.relation_for_rules([rule] * w, w, h)
        theirs = {inp: out for inp, out in build_block(rule, w, h).relation.items()}
        assert ours == theirs
        p_ours = ca_blocks.rank_profile(rule, w, h)
        p_theirs = {
            k: v["rational_rank"]
            for k, v in trans_profile(build_block(rule, w, h), check_fraction=False).items()
            if k in ca_blocks.FOUR_PARTY_CUTS
        }
        assert p_ours == p_theirs

    # Explicit horizontal gluing equals direct heterogeneous simulation.
    assert ca_blocks.verify_gluing_exact([22], [26], 2) is True
    assert ca_blocks.verify_gluing_exact([7, 7], [90], 1) is True
    # Heterogeneous neighbor entries have width 2 for a width-1 block plus neighbor.
    assert len(ca_blocks.port_list(2, 2)) == 12
    assert ca_blocks.neighbor_rank_profile(22, 0, 1, 2)["left_wall"] == 8


def test_linear_ca_context_pair_90_150():
    cert = certificates.linear_ca_context_certificate()
    assert cert["spectra_equal"] is True
    assert cert["cut_ranks"]["90"] == [4, 4, 4, 4, 16, 8, 8]
    assert cert["cut_ranks"]["150"] == [4, 4, 4, 4, 16, 8, 8]
    assert cert["contextual_rank"] == {"90": 2, "150": 1}
    assert cert["full_transfer_rank"] == {"90": 4, "150": 4}
    assert cert["local_frame_map"]["maps_a_to_b"] is True
    assert cert["context_matrices"]["90_A_rows"] == [2, 1]
    assert cert["context_matrices"]["150_A_rows"] == [3, 3]
    # Smaller shape (1,1) also separates contextually, 0 vs 1, via the frame map.
    c90 = ca_blocks.contextual_rank_ca_interior_observe_F(90, 1, 1)
    c150 = ca_blocks.contextual_rank_ca_interior_observe_F(150, 1, 1)
    assert c90["linear"] and c150["linear"]
    assert c90["contextual_rank"] == 0 and c150["contextual_rank"] == 1


def test_minimal_shape_1_2_frame_witness():
    cert = certificates.minimal_shape_certificate()
    assert cert["shape"] == [1, 1]
    assert cert["spectra_equal"] is True
    assert cert["all_port_cut_vector_length"] == 31
    assert cert["all_port_cut_vectors_equal"] is True
    assert cert["closure_comparison"]["zero"]["profile_equal"] is False
    assert cert["closure_comparison"]["zero"]["behavior_equal"] is False
    assert cert["local_frame_map"]["maps_a_to_b"] is True
    assert cert["coordinate_frame_equiv"] is True


def test_profile_separating_witness_5_6():
    cert = certificates.profile_separating_witness_5_6()
    assert cert["spectra_equal"] is True
    assert cert["cut_ranks"]["5"] == cert["cut_ranks"]["6"]
    assert cert["all_port_vectors_equal"] is False
    assert cert["all_port_rank_diff_count"] == 122 > 0
    zero = cert["closure_comparison"]["zero"]
    assert zero["profile_equal"] is False
    assert zero["profile_5"]["left"] == 4 and zero["profile_6"]["left"] == 3
    assert zero["behavior_equal"] is False
    assert cert["neighbor_comparison"]["0"]["profile_diffs"] == [
        "left_wall",
        "left_wall+right_wall",
    ]
    assert cert["neighbor_comparison"]["0"]["behavior_diff_count"] == 36
    assert cert["local_frame_map"]["maps_a_to_b"] is True
    assert cert["coordinate_frame_equiv"] is False
    conv = cert["conventional_invariants"]
    assert conv["weight"] == [2, 2]
    assert conv["image_size"] == [8, 8]
    assert conv["affine"] == [False, False]
    assert conv["agl_representative"][0] == conv["agl_representative"][1]
    # Causal memory task separates while static cut spectra do not.
    assert (
        cert["causal_quotient"]["rule5_finalF"]["persistent_bits"]
        != cert["causal_quotient"]["rule6_finalF"]["persistent_bits"]
    )


def test_robust_behavior_witness_22_26():
    cert = certificates.robust_behavior_witness_22_26()
    assert cert["spectra_equal"] is True
    assert cert["cut_ranks"]["22"] == cert["cut_ranks"]["26"]
    assert cert["all_port_cut_vector_length"] == 511
    assert cert["all_port_vectors_equal"] is True
    assert cert["all_port_rank_diff_count"] == 0
    for fn, data in cert["closure_comparison"].items():
        assert data["profile_equal"] is True
        assert data["behavior_equal"] is False  # behavior differs, profile does not
    for N, data in cert["neighbor_comparison"].items():
        assert data["profile_equal"] is True
        assert data["profile_diffs"] == []
        assert data["behavior_diff_count"] == 24
    assert cert["local_frame_map"]["maps_a_to_b"] is True
    assert cert["coordinate_frame_equiv"] is False
    conv = cert["conventional_invariants"]
    assert conv["weight"] == [3, 3]
    assert conv["image_size"] == [8, 8]
    assert conv["affine"] == [False, False]
    assert conv["agl_representative"][0] == conv["agl_representative"][1]
    assert conv["slice_rank_multisets_equal"] is True
    # Same causal quotient bits for both rules on tested tasks.
    assert (
        cert["causal_quotient"]["rule22_finalF"]["persistent_bits"]
        == cert["causal_quotient"]["rule26_finalF"]["persistent_bits"]
    )
    assert (
        cert["causal_quotient"]["rule22_finalT"]["persistent_bits"]
        == cert["causal_quotient"]["rule26_finalT"]["persistent_bits"]
    )


def test_rank_profile_nonperm_witness_7_11():
    cert = certificates.rank_profile_nonperm_witness_7_11()
    assert cert["cut_ranks_equal"] is True
    assert cert["exact_spectra_equal"] is False
    assert cert["spectra_differing_cuts"] == ["left_wall+bottom"]
    for fn, data in cert["closure_comparison"].items():
        assert data["profile_equal"] is False
        assert data["behavior_equal"] is False
    assert cert["neighbor_comparison"]["90"]["profile_diffs"] == [
        "left_wall+bottom"
    ]
    assert cert["neighbor_comparison"]["90"]["behavior_diff_count"] == 16
    assert cert["party_basis_permutation_equiv"] is False
    assert cert["coordinate_frame_equiv"] is False
    conv = cert["conventional_invariants"]
    assert conv["weight"] == [3, 3]
    assert conv["image_size"] == [9, 9]
    assert conv["affine"] == [False, False]
    assert conv["agl_representative"][0] == conv["agl_representative"][1]
    assert conv["slice_rank_multisets_equal"] is False
    assert (
        cert["causal_quotient"]["rule7_finalF"]["persistent_bits"]
        == cert["causal_quotient"]["rule11_finalF"]["persistent_bits"]
    )


def test_abstract_non_ca_reference():
    ref = certificates.composition_nonca_reference()
    assert ref["summary_equal"] is True
    assert ref["slocc_classes"] == ["W", "GHZ"]
    assert ref["tangle_normalized"] == ["0", "1/2"]
    assert ref["composite_AD_rank"] == [3, 4]
    assert ref["is_ca_rectangle"] is False


def test_data_certificate_files_consistent():
    results_path = DATA / "results.json"
    assert results_path.exists()
    data = json.loads(results_path.read_text())
    assert data["metadata"]["schema"] == "contextual-tensor-lane3-v1"
    assert data["cross_validation"]["all_ok"] is True
    res = data["certificates"]
    assert res["linear_theorem"]["gf2_exhaustive"]["all_ok"] is True
    assert res["linear_ca_context"]["contextual_rank"] == {"90": 2, "150": 1}
    assert res["profile_separating_5_6"]["all_port_rank_diff_count"] == 122
    assert res["robust_behavior_22_26"]["all_port_vectors_equal"] is True
    assert res["rank_profile_nonperm_7_11"]["party_basis_permutation_equiv"] is False
    assert res["non_ca_reference"]["slocc_classes"] == ["W", "GHZ"]

    summary_path = DATA / "search_summary.json"
    if summary_path.exists():
        summary = json.loads(summary_path.read_text())
        # Fast recomputation of rank-profile class counts confirms the stored file.
        for shape_str, shape in [("1x1", (1, 1)), ("2x1", (2, 1))]:
            classes = search.rank_profile_classes(shape)
            assert summary["shapes"][shape_str]["rank_profile_class_count"] == len(classes)
