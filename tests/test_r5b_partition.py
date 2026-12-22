"""Deterministic tests for Round 5B lane 2 (port-partition optimization)."""

from __future__ import annotations

import json
import math
from pathlib import Path

from experiments.r5b_partition import ca_partition, examples, optimize
from experiments.r5b_partition.gf2_tensors import (
    exact_rank_table,
    local_gl2_matrices,
)
from experiments.r5b_partition.graph_tensors import (
    dihedral_output_frames_90_to_102,
    port_permutation_90_to_102,
)
ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "experiments" / "r5b_partition" / "data" / "results.json"


def test_local_gl_invariance_and_port_permutation_covariance():
    # local checks are in run_checks; recompute key pieces directly here
    from experiments.r5b_partition.run_checks import local_gl_and_port_relabeling_checks

    out = local_gl_and_port_relabeling_checks()
    assert out["all_ok"] is True
    assert out["local_gl2_3qubit"]["transformations_checked"] == 256 * 3 * 6
    assert out["local_gl2_3qubit"]["mismatches"] == 0
    assert out["local_gl2_4qubit_sample"]["mismatches"] == 0
    assert out["port_relabeling_4qubit_all_24_perms"]["mismatches"] == 0
    assert out["port_relabeling_4qubit_all_24_perms"]["sorted_signature_mismatches"] == 0
    assert len(local_gl2_matrices()) == 6


def test_exhaustive_3qubit_gf2_cut_rank_gap():
    out = optimize.exhaustive_3qubit_gf2()
    assert out["num_tensors"] == 256
    assert out["rank_distribution"] == {0: 1, 1: 27, 2: 162, 3: 66}
    assert out["num_sorted_cut_signatures"] == 4
    assert out["num_labeled_cut_vectors"] == 6
    assert out["multi_rank_sorted_signatures"]["[2, 2, 2]"] == {2: 108, 3: 66}
    mw = out["minimal_witness"]
    assert mw["cut_vectors_equal"] is True
    assert mw["w_exact_cp_rank_gf2"] == 3
    assert mw["ghz_exact_cp_rank_gf2"] == 2

    cert = examples.ghz_vs_w_certificate(3)
    assert cert["cut_profiles_equal_q"] is True
    assert set(cert["ghz_cut_profile_q"].values()) == {2}
    assert set(cert["w_cut_profile_q"].values()) == {2}
    assert cert["w_exact_cp_rank"] == 3
    assert cert["ghz_exact_cp_rank"] == 2
    assert cert["w3_slice_lower_bound"]["det_formula"] == "-a^2"


def test_exhaustive_4qubit_gf2_optimization():
    out = optimize.exhaustive_4qubit_gf2()
    assert out["num_tensors"] == 1 << 16
    assert out["rank4_distribution"] == {
        0: 1, 1: 81, 2: 2268, 3: 21744, 4: 37530, 5: 3888, 6: 24,
    }
    assert out["rank3_min_distribution"] == {0: 1, 1: 405, 2: 13860, 3: 51270}
    assert out["rank2_min_distribution"] == {0: 1, 1: 2601, 2: 62934}
    assert out["num_sorted_cut_signatures"] == 10
    assert out["num_labeled_cut_vectors"] == 26
    assert out["unique_(signature,R4,R3,R2)_classes"] == 17
    multi = out["sorted_signatures_with_multiple_rank_triples"]
    assert multi["[2, 2, 2, 2, 2, 2, 2]"] == [[2, 2, 2], [4, 3, 2], [6, 3, 2]]
    named = out["named"]
    assert named["ghz4"]["cut_vector"] == [2, 2, 2, 2, 2, 2, 2]
    assert named["w4"]["cut_vector"] == [2, 2, 2, 2, 2, 2, 2]
    assert named["ghz4"]["R4"] == 2 and named["ghz4"]["R3_min"] == 2
    assert named["w4"]["R4"] == 4 and named["w4"]["R3_min"] == 3
    assert named["w4"]["support_states"] == [1, 2, 4, 8]
    assert named["rank6_all_cut_2"]["R4"] == 6
    assert named["rank6_all_cut_2"]["cut_vector"] == [2, 2, 2, 2, 2, 2, 2]
    heur = out["heuristics"]
    assert heur["min_pair_cut_lex_tie_mismatches"] == 4122
    assert heur["min_pair_cut_optimistic_tie_mismatches"] == 0
    ex = heur["min_pair_cut_lex_example"]
    assert ex["mask"] == 20
    assert ex["exact_R3_min"] == 1 and ex["lex_rank"] == 2


def test_exact_rank_tables_and_w4_field_consistency():
    r4 = exact_rank_table(4)
    assert len(r4) == 1 << 16
    assert r4[384] == 2  # GHZ4
    assert r4[278] == 4  # W4
    assert r4[27606] == 6
    cert = examples.ghz_vs_w_certificate(4)
    assert cert["cut_profiles_equal_q"] is True
    assert cert["w_exact_cp_rank"] == 4
    assert cert["w_gf2_exact_cp_rank"] == 4
    assert cert["ghz_gf2_exact_cp_rank"] == 2
    assert set(cert["w4_merged_pair_gf2_ranks"].values()) == {3}
    assert cert["w4_min_3party_rank_q"] == 3
    assert cert["ghz4_min_3party_rank_q"] == 2


def test_product_of_bell_pairs_declared_vs_optimized_rank():
    cert = examples.product_of_bell_pairs_certificate()
    assert cert["cuts"][3] == 1  # canonical cut {0,1}|{2,3}
    assert cert["cuts"][5] == 4  # canonical cut {0,2}|{1,3}
    assert cert["cuts"][9] == 4  # canonical cut {0,3}|{1,2}
    assert cert["declared_rank_pair01"] == 2
    assert cert["declared_rank_cross02"] == 4
    assert cert["min_over_3block_partitions"] == 2
    assert cert["merged_pair_ranks"]["01"]["exact_3party_rank"] == 2
    assert cert["merged_pair_ranks"]["02"]["exact_3party_rank"] == 4


def test_bell_product_graph_tensor_exact_cut_rank_formula():
    from experiments.r5b_partition.run_checks import bell_product_checks

    out = bell_product_checks()
    assert out["all_ok"] is True
    for name in ("path_P4", "star_K13", "cycle_C4", "path_P6"):
        assert out[name]["all_ok"] is True
        assert out[name]["num_support_entries"] == out[name]["expected_support_entries"]
    # Check one explicit cut: P4, S={0,1} has cut size 1 -> rank 2.
    checks = out["path_P4"]["checks"]
    subset = str((1 << 0) | (1 << 1))
    assert checks[subset]["cut_size"] == 1
    assert checks[subset]["exact_flattening_rank_q"] == 2
    assert checks[subset]["predicted_2_pow_cut_size"] == 2


def test_graph_partition_heuristic_panel_and_treewidth_counterexamples():
    panel = optimize.graph_partition_panel(6, include_treewidth=False)
    assert panel["num_graphs"] == 32768
    assert panel["exact_optimum_distribution"] == {
        0: 76, 1: 600, 2: 4322, 3: 8190, 4: 11801,
        5: 5550, 6: 2048, 7: 165, 8: 16,
    }
    assert panel["greedy_min_cut_pairing_failures"] == 16146
    assert panel["recursive_balanced_min_cut_failures"] == 6361
    assert panel["min_degree_elimination_order_failures"] == 23527
    assert set(panel["failure_examples"]) == {
        "greedy_failure", "recursive_min_cut_failure", "elimination_order_failure",
    }
    # Exact treewidth does not determine the partition optimum (nor conversely).
    n = 6
    # mask 1 = single edge (0,1); mask 31 = star K1,5: both treewidth 1.
    g_single = optimize.edges_from_mask(n, 1)
    g_star = optimize.edges_from_mask(n, 31)
    assert optimize.exact_treewidth(n, g_single) == 1
    assert optimize.exact_treewidth(n, g_star) == 1
    assert optimize.exact_best_equal_three_partition(n, g_single)[0] == 0
    assert optimize.exact_best_equal_three_partition(n, g_star)[0] == 4
    # mask 7 = star K1,3 + 2 isolated (tw 1, opt 2); mask 35 = triangle + isolates (tw 2, opt 2).
    g7 = optimize.edges_from_mask(n, 7)
    g35 = optimize.edges_from_mask(n, 35)
    assert optimize.exact_treewidth(n, g7) == 1
    assert optimize.exact_treewidth(n, g35) == 2
    assert optimize.exact_best_equal_three_partition(n, g7)[0] == 2
    assert optimize.exact_best_equal_three_partition(n, g35)[0] == 2


def test_ca_port_permutation_relation_rules_90_102():
    for t in (1, 3, 5):
        cert = port_permutation_90_to_102(t)
        assert cert is not None
        assert cert["Q_is_permutation"] is True
        assert cert["matrix_equality_F90_equals_Q_F102_P"] is True
        assert cert["support_map_verified_all_codewords"] is True
        assert cert["codewords_verified"] == cert["total_codewords"] == (1 << (3 * t))
    assert dihedral_output_frames_90_to_102(3) == []
    assert dihedral_output_frames_90_to_102(2) == [{"r": 0, "s": 4}]
    assert dihedral_output_frames_90_to_102(1) == [{"r": 0, "s": 2}]


def test_ca_t1_partition_profile_multiset_collapse():
    out = ca_partition.ca_t1_partition_scan()
    assert out["comparisons"]["rules_90_102_profile_multisets_equal"] is True
    assert out["comparisons"]["rules_90_170_profile_multisets_equal"] is False
    assert out["90"]["num_partitions"] == 90
    d90 = out["90"]["declared_cell_grouping"]
    d102 = out["102"]["declared_cell_grouping"]
    assert d90["s_sorted"] == [2, 2, 2] and d90["g"] == 2 and d90["e_sorted"] == [0, 0, 0]
    assert d90["rank_interval"]["exact_log2"] == 2.0
    assert d102["s_sorted"] == [2, 2, 2] and d102["g"] == 0 and d102["e_sorted"] == [1, 1, 1]
    assert abs(d102["rank_interval"]["upper_log2"] - math.log2(7)) < 1e-12
    # A pulled-back port partition of Rule 102 has exactly Rule 90's rank-2 profile.
    pulled = out["pulled_back_rule90_declared_partition_on_102"]
    assert pulled["s_sorted"] == [2, 2, 2]
    assert pulled["g"] == 2 and pulled["e_sorted"] == [0, 0, 0]
    assert pulled["rank_interval"]["exact_log2"] == 2.0
    match = out["102"]["matching_rule90_declared_profile_partition"]
    assert match is not None
    assert (match["g"], match["e_sorted"], match["s_sorted"]) == (2, [0, 0, 0], [2, 2, 2])


def test_ca_t3_cell_port_partition_scan():
    out = ca_partition.ca_t3_cell_partition_scan()
    for rule in ("90", "102"):
        r = out[rule]
        assert r["num_partitions"] == 3025  # S(9,3)
        assert r["equal_3_3_3_num_partitions"] == 280
        assert r["min_max_s"] == 4
        assert r["min_max_s_count"] == 36
        assert r["min_g"] == 0
        assert r["equal_3_3_3_min_max_s"] == 6
    assert out["90"]["num_distinct_profile_types"] == 12
    assert out["102"]["num_distinct_profile_types"] == 33
    c90 = out["90"]["named_groupings"]["contiguous"]
    assert c90["s_sorted"] == [6, 6, 6] and c90["g"] == 6
    assert c90["rank_interval"]["exact_log2"] == 6.0
    c102 = out["102"]["named_groupings"]["contiguous"]
    assert c102["s_sorted"] == [6, 6, 6] and c102["g"] == 0
    assert abs(c102["rank_interval"]["upper_log2"] - (3 * math.log2(7))) < 1e-12
    # residue-orbit and nonaligned rebundlings both give identical profiles g=2,e=(2,2,2)
    for name in ("residue_orbits", "nonaligned"):
        a = out["90"]["named_groupings"][name]
        b = out["102"]["named_groupings"][name]
        assert a["s_sorted"] == [6, 6, 6] == b["s_sorted"]
        assert a["g"] == 2 == b["g"]
        assert a["e_sorted"] == [2, 2, 2] == b["e_sorted"]


def test_ca_t3_equal_qubit_rebundling_collapse():
    out = ca_partition.ca_t3_equal_qubit_partition_scan()
    assert out["comparisons"]["rules_90_102_full_profile_distributions_equal"] is True
    assert out["comparisons"]["rules_90_102_min_max_lambda_equal"] is True
    assert out["comparisons"]["rules_90_102_optimal_normal_forms_equal"] is True
    for rule in ("90", "102"):
        r = out[rule]
        assert r["num_partitions"] == 2858856
        assert r["min_max_lambda"] == 4
        assert r["min_sum_lambda"] == 12
        assert r["num_min_max_partitions"] == 6
        assert r["profile_distribution"]["(4, 4, 4)"] == 6
        assert r["profile_distribution"]["(6, 6, 6)"] == 2106354
        for row in r["min_max_partitions"]:
            assert row["s_sorted"] == [4, 4, 4]
            assert row["g"] == 2 and row["e_sorted"] == [1, 1, 1]
            assert row["rank_interval"]["lower_log2"] == 4
            assert abs(row["rank_interval"]["upper_log2"] - math.log2(28)) < 1e-12
    pulled = out["102"]["pulled_back_rule90_contiguous_declared_partition"]
    assert pulled["s_sorted"] == [6, 6, 6]
    assert pulled["g"] == 6 and pulled["e_sorted"] == [0, 0, 0]
    assert pulled["rank_interval"]["exact_log2"] == 6.0


def test_ca_t3_unrestricted_qubit_three_block_collapse():
    out = ca_partition.ca_t3_unrestricted_qubit_collapse()
    for rule in ("90", "102"):
        r = out[rule]
        assert r["singleton_peel_lambda_values"] == [1, 1, 2]
        assert r["singleton_peel_max_lambda"] == 2
        assert r["exact_unrestricted_min_max_lambda"] == 2
        assert r["low_proper_non_singleton_subsets_count"] == 0
        low = r["lambda_1_subsets_by_(size,val)"]
        assert low == {"[0, 0]": 1, "[1, 1]": 18, "[17, 1]": 18, "[18, 0]": 1}


def test_results_json_present_and_consistent():
    assert RESULTS.exists()
    data = json.loads(RESULTS.read_text())["results"]
    meta = json.loads(RESULTS.read_text())["metadata"]
    assert meta["schema"] == "r5b-partition-lane2-v1"
    assert data["collapse_bounds_summary"] == {
        "4qubit_gf2_max_R2_min": 2,
        "4qubit_gf2_max_R3_min": 3,
        "4qubit_gf2_max_R4": 6,
        "N9_t3_unrestricted_qubit_3block_min_max_lambda": {"90": 2, "102": 2},
        "N9_t3_equal_6_6_6_qubit_min_max_lambda": {"90": 4, "102": 4},
        "N9_t3_cell_3block_min_max_s": {"90": 4, "102": 4},
        "N9_t3_cell_equal_3_3_3_min_max_s": {"90": 6, "102": 6},
    }
    assert data["graph_partition_panel_n6"]["treewidth_to_possible_optima"]["1"] == [
        0, 1, 2, 3, 4
    ]
    assert data["graph_partition_panel_n6"]["optimum_to_possible_treewidths"]["2"] == [1, 2]
