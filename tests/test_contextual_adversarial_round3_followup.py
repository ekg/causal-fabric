"""Tests for lane-7 Round-3 follow-up adversarial verification."""

from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.contextual_adversarial import round3_followup as rf


def test_lane2_context_tables_independently_reproduced():
    data_dir = rf.find_lane2_data_dir()
    if data_dir is None:
        pytest.skip("lane-2 collision data directory not available")
    open_ctx = rf.build_context_tables()
    ring_ctx = rf.build_ring_context_tables()
    assert len(open_ctx) == 51
    assert len(ring_ctx) == 8
    cmp = rf.compare_lane2_context_tables(data_dir, open_ctx, ring_ctx)
    assert cmp["checked_rule_context_entries"] == 15104
    assert cmp["mismatches"] == 0


def test_rules_90_vs_150_cut_affine_g_mpo_and_baseline_collapse():
    res = rf.verify_rules_90_vs_150()
    assert res["both_affine"] is True
    assert res["affine_forms"] == {"90": [1, 0, 1, 0], "150": [1, 1, 1, 0]}
    assert res["spectra_equal"] is True
    assert res["g_90"]["g"] == 2
    assert res["g_150"]["g"] == 2
    assert res["mpo_profile_90"] == {
        "max": 16,
        "ranks": [2, 4, 8, 16, 8, 4, 2],
    }
    assert res["mpo_equal"] is True
    assert res["time_cut_equal"] is True
    assert res["contexts"]["90"]["zero_final_only"] == (2, 4, (4, 4))
    assert res["contexts"]["150"]["zero_final_only"] == (1, 2, (2, 2))
    b90 = res["baselines"]["90"]["zero_boundary_full_state_output"]
    b150 = res["baselines"]["150"]["zero_boundary_full_state_output"]
    assert b90["image_size"] == 4 and b150["image_size"] == 2
    assert b90["gf2_affine_rank"] == 2 and b150["gf2_affine_rank"] == 1
    assert b90["entropy_bits_decimal"] == 2.0
    assert b150["entropy_bits_decimal"] == 1.0
    assert b90["bijective"] is True and b150["bijective"] is False
    assert b90["histogram"] == (1, 1, 1, 1)
    assert b150["histogram"] == (2, 0, 0, 2)
    assert b90["cycles"] == (1, 1, 2) and b150["cycles"] == (1,)
    assert all(res["conventional_baseline_separates"].values())
    assert res["explained_by_conventional_baseline"] is True


def test_rules_102_vs_170_ring_spectra_g_and_baseline_collapse():
    res = rf.verify_rules_102_vs_170()
    assert res["party_spectra_equal"] is True
    assert res["g_102"]["g"] == 0
    assert res["g_170"]["g"] == 0
    assert res["contexts"]["102"]["final_full"] == (2, 4, (4, 4))
    assert res["contexts"]["170"]["final_full"] == (3, 8, (8, 8))
    assert res["contexts"]["102"]["parity"] == (1, 2, (2, 1))
    assert res["contexts"]["170"]["parity"] == (1, 2, (2, 2))
    d102 = res["ring_descriptor_102"]
    d170 = res["ring_descriptor_170"]
    assert d102["image_size"] == 4 and d170["image_size"] == 8
    assert d102["gf2_affine_rank"] == 2 and d170["gf2_affine_rank"] == 3
    assert d102["entropy_bits_decimal"] == 2.0
    assert d170["entropy_bits_decimal"] == 3.0
    assert d102["bijective"] is False and d170["bijective"] is True
    assert d102["preimage_multiset"] == (2, 2, 2, 2)
    assert d170["preimage_multiset"] == (1,) * 8
    assert d102["cycles"] == (1, 3) and d170["cycles"] == (1, 1, 3, 3)
    assert all(res["conventional_baseline_separates"].values())
    assert res["explained_by_conventional_baseline"] is True


def test_reversal_80_vs_95_is_output_image_size_reversal():
    res = rf.reversal_80_vs_95()
    assert res["reversal_reproduced"] is True
    assert res["contexts"]["80"]["alpha_0_default_trace_final"] == (
        3,
        8,
        (8, 4),
    )
    assert res["contexts"]["95"]["alpha_0_default_trace_final"] == (
        2,
        4,
        (4, 2),
    )
    assert res["contexts"]["80"]["alpha_1_default_trace_final"] == (
        2,
        4,
        (4, 2),
    )
    assert res["contexts"]["95"]["alpha_1_default_trace_final"] == (
        3,
        8,
        (8, 4),
    )
    assert res["image_sizes_b0"] == [4, 2]
    assert res["image_sizes_b1"] == [2, 4]
    assert res["image_size_reverses"] is True
    b80 = res["baselines_b0_b1"]["80"]
    b95 = res["baselines_b0_b1"]["95"]
    assert b80["b0_full"]["entropy_bits_decimal"] > b95["b0_full"]["entropy_bits_decimal"]
    assert b80["b1_full"]["entropy_bits_decimal"] < b95["b1_full"]["entropy_bits_decimal"]
    assert res["affine_80"] is None and res["affine_95"] is None


def test_reversal_90_vs_170_is_observation_baseline_reversal():
    res = rf.reversal_90_vs_170()
    assert res["reversal_reproduced"] is True
    assert res["contexts"]["90"]["zero_final_only"] == (2, 4, (4, 4))
    assert res["contexts"]["170"]["zero_final_only"] == (1, 2, (2, 2))
    assert res["contexts"]["90"]["zero_parity_trace_parity_final"] == (
        1,
        2,
        (2, 2),
    )
    assert res["contexts"]["170"]["zero_parity_trace_parity_final"] == (
        2,
        4,
        (4, 2),
    )
    assert res["final_only_image_sizes"] == [4, 2]
    assert res["parity_observed_support_sizes"] == [2, 4]


def test_lane4_reversal_1_vs_127_is_duality_and_endpoint_image_swap():
    res = rf.reversal_lane4_1_vs_127()
    assert res["reversal_reproduced"] is True
    assert res["party_spectra_equal"] is True
    c = res["contexts"]
    assert c["1"]["fixed0"] == {
        "persistent_bits": 2,
        "max_class_count": 4,
        "class_counts": [4, 4, 1],
    }
    assert c["127"]["fixed0"]["persistent_bits"] == 0
    assert c["1"]["fixed3"]["persistent_bits"] == 0
    assert c["127"]["fixed3"]["persistent_bits"] == 2
    assert c["1"]["free"]["persistent_bits"] == 2
    assert c["127"]["free"]["persistent_bits"] == 2
    assert res["endpoint_image_sizes_fixed0"] == [4, 1]
    assert res["endpoint_image_sizes_fixed3"] == [1, 4]
    assert res["duality"]["dual_1"] == 127
    assert res["duality"]["dual_127"] == 1
    assert res["duality"]["conjugacy_holds"] is True
    assert res["duality"]["reflection_1"] == 1
    assert res["duality"]["reflection_127"] == 127
    assert res["cut_profiles"]["1"]["affine_form"] is None
    assert res["cut_profiles"]["127"]["affine_form"] is None
    assert res["cut_profiles"]["1"]["ring_map"]["image_size"] == 2
    assert res["cut_profiles"]["127"]["ring_map"]["image_size"] == 2


def test_collision_group_scan_collapse_and_smallest_survivors():
    data_dir = rf.find_lane2_data_dir()
    if data_dir is None:
        pytest.skip("lane-2 collision data directory not available")
    scan = rf.scan_collision_groups(data_dir)
    assert scan["lane2_context_table_comparison"]["mismatches"] == 0
    assert scan["lane2_context_table_comparison"]["checked_rule_context_entries"] == 15104
    assert scan["open_collision_groups"] == {"num_groups": 53, "num_pairs": 596}
    assert scan["ring_collision_groups"] == {"num_groups": 15, "num_pairs": 3328}
    counts = scan["open_scan"]["counts"]
    assert counts["pairs_with_any_cost_diff_lane2_50ctx"] == 468
    assert counts["pairs_with_pb_diff_lane2_50ctx"] == 240
    assert counts["pairs_with_same_zero_summary_and_cost_diff"] == 30
    assert counts["pairs_same_zero_free_summary_symmetric_diff"] == 4
    assert counts["pairs_same_zero_free_summary_symmetric_pb_diff"] == 0
    assert counts["pairs_same_zero_summary_symmetric_pb_diff"] == 8

    # No pair survives when the full initial-state-indexed response distribution
    # is matched (for these h=1 contexts this is structural).
    assert scan["open_scan"]["joint_output_equal_but_cost_diff"] == []
    assert scan["open_scan"]["joint_output_equal_symmetric_but_cost_diff"] == []
    assert scan["open_scan"]["zero_labeled_map_survivors"] == []
    assert scan["ring_scan"]["joint_output_equal_but_cost_diff"] == []
    assert scan["ring_scan"]["same_ring_summary_pb_survivors"] == []

    sym = scan["open_scan"]["smallest_zero_and_free_symmetric"]
    assert [s["rules"] for s in sym] == [
        [30, 135],
        [86, 149],
        [106, 169],
        [120, 225],
    ]
    first = sym[0]
    assert first["first_diffs"] == [
        {
            "context": "obs[zero:parity_trace+final]",
            "r1": [2, 3, [3, 3]],
            "r2": [2, 4, [4, 3]],
        }
    ]
    assert first["zero_image_rank_entropy_bij"]["r1"] == [3, 1, 1.5, False]
    assert first["zero_image_rank_entropy_bij"]["r2"] == [3, 1, 1.5, False]

    pb_sym = scan["open_scan"]["smallest_zero_symmetric_pb"]
    assert pb_sym[0]["rules"] == [57, 108]
    assert pb_sym[0]["first_diffs"][0] == {
        "context": "obs[zero:parity_trace+parity_final]",
        "r1": [2, 4, [4, 2]],
        "r2": [1, 2, [2, 2]],
    }

    details = scan["published_pair_details"]
    d30, d135 = details["30_vs_135"]["r1"], details["30_vs_135"]["r2"]
    assert d30["zero_full_map"]["histogram"] == d135["zero_full_map"]["histogram"]
    assert d30["free_output"]["histogram"] == d135["free_output"]["histogram"] == [4, 4, 4, 4]
    assert [d30["fixed_boundary_maps_full"][str(b)]["histogram"] for b in range(4)] == [
        d135["fixed_boundary_maps_full"][str(b)]["histogram"] for b in range(4)
    ]
    assert d30["response_zero_parity_trace_final"]["response_support_size"] == 3
    assert d135["response_zero_parity_trace_final"]["response_support_size"] == 4

    d57, d108 = details["57_vs_108"]["r1"], details["57_vs_108"]["r2"]
    assert d57["zero_full_map"]["image_size"] == 4
    assert d108["zero_full_map"]["image_size"] == 4
    assert d57["zero_full_map"]["bijective"] is True
    assert d108["zero_full_map"]["bijective"] is True
    assert d57["free_output"]["histogram"] == [3, 5, 5, 3]
    assert d108["free_output"]["histogram"] == [5, 3, 3, 5]
    assert d57["response_zero_parity_trace_parity_final"]["response_support_size"] == 4
    assert d108["response_zero_parity_trace_parity_final"]["response_support_size"] == 2

    ring_first = scan["ring_scan"]["smallest_same_ring_summary"][0]
    assert ring_first["rules"] == [13, 37]
    assert ring_first["diffs"] == [
        ["ends+final_full", [3, 7, [7, 5]], [3, 8, [8, 5]]]
    ]

    assert all(v["spectra_equal"] for v in scan["exact_spectra_verified"].values())
