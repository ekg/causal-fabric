"""Tests for Round-3 lane 7 adversarial replication."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.contextual_adversarial import coarse_grain as cg
from experiments.contextual_adversarial import finite_state as fs
from experiments.contextual_adversarial import gluing as gl
from experiments.contextual_adversarial import linear_context as lc


def test_finite_state_contextual_quotient_differs_from_ordinary():
    w = fs.minimal_context_vs_ordinary_mealy()
    assert w["full_ordinary_classes"] == 2
    assert w["full_ordinary_bits"] == 1
    assert w["full_context_partition_classes"] == 2
    assert w["reachable_under_restricted_alphabet"] == (0, 1)
    assert w["restricted_context_classes"] == 1
    assert w["restricted_context_bits"] == 0
    assert w["replacement_matches_all_words_len_le_4"] is True

    o = fs.observation_filter_witness()
    assert o["full_ordinary_classes"] == 3
    assert o["filtered_classes"] == 2
    assert o["filtered_bits"] == 1
    assert o["reachable"] == (0, 1, 2)

    lim = fs.empty_and_full_context_limits()
    assert lim["full_context_classes"] == lim["full_ordinary_classes"] == 3
    assert lim["empty_observation_classes"] == 1
    assert lim["empty_observation_bits"] == 0
    assert lim["empty_state_count_interval"] == (1, 1)


def test_finite_state_exhaustive_limits_and_monotonicity():
    counts = fs.verify_limits_and_monotonicity_exhaustive()
    assert counts["moore_machines"] == 64
    assert counts["moore_full_limit_checks"] == 192
    assert counts["moore_empty_limit_checks"] == 576
    assert counts["moore_context_le_ordinary_checks"] == 2304
    assert counts["moore_monotonicity_pairs_checked"] == 16800
    assert counts["moore_monotonicity_failures"] == 0
    assert counts["mealy_machines"] == 256
    assert counts["mealy_full_limit_checks"] == 768
    assert counts["mealy_empty_limit_checks"] == 768
    assert counts["mealy_context_le_ordinary_checks"] == 4608

    init_cex = fs.monotonicity_initial_set_counterexample()
    assert init_cex["E1"]["classes"] == 2
    assert init_cex["E2"]["classes"] == 1
    assert init_cex["initial_sets_nested"] is False

    fb = fs.feedback_monotonicity_counterexample()
    assert fb["E1_product_classes"] == 4
    assert fb["E2_product_classes"] == 3
    assert fb["E1_product_bits"] == 2
    assert fb["E2_product_bits"] == 2


def test_linear_context_rank_theorem_and_rank_comparisons():
    thm = lc.verify_unrestricted_rank_theorem_gf2()
    assert thm["matrices_T"] == 16
    assert thm["subspaces_U"] == 4
    assert thm["observations_W"] == 4
    assert thm["cases_checked"] == 256
    assert thm["mismatches"] == 0
    assert thm["theorem_holds"] is True

    structured = lc.structured_diagonal_failure_gf2()
    assert structured["unrestricted_contextual_rank"] == 1
    assert structured["unrestricted_rank_1_replacement"] == [[0, 0], [1, 1]]
    assert len(structured["diagonal_matching_replacements"]) == 1
    assert structured["diagonal_matching_replacements"][0]["matrix"] == [
        [1, 0],
        [0, 1],
    ]
    assert structured["min_rank_over_diagonal_allowed_blocks"] == 2

    sweep = lc.integrator_context_sweep()
    assert sweep["transfer_rank_values"] == {
        "full_input_full_output": 3,
        "full_input_observe_y0": 1,
        "input_u0_full_output": 1,
        "zero_input": 0,
    }
    assert sweep["observability_rank"] == 1
    assert sweep["reachability_rank"] == 1
    assert sweep["hankel_rank"] == 1
    assert sweep["kalman_dim"] == 1

    ex = lc.linear_system_examples()
    integ_g = ex["integrator_1d"]["gf2"]
    integ_q = ex["integrator_1d"]["q"]
    assert integ_g["transfer_rank"] == 3 and integ_g["hankel_rank"] == 1
    assert integ_g["observability_rank"] == 1 and integ_g["reachability_rank"] == 1
    assert integ_g["kalman_reachable_observable_dim"] == 1
    assert integ_q["transfer_rank"] == 3 and integ_q["hankel_rank"] == 1

    delayed_g = ex["delayed_diag"]["gf2"]
    delayed_q = ex["delayed_diag"]["q"]
    assert delayed_g["transfer_rank"] == 1
    assert delayed_g["hankel_rank"] == 2
    assert delayed_g["observability_rank"] == 2
    assert delayed_g["reachability_rank"] == 2
    assert delayed_g["kalman_reachable_observable_dim"] == 2
    assert delayed_q["transfer_rank"] == 2

    auto = ex["autonomous_observable"]["gf2"]
    assert auto["transfer_rank"] == 0 and auto["hankel_rank"] == 0
    assert auto["observability_rank"] == 1 and auto["reachability_rank"] == 0
    assert auto["kalman_reachable_observable_dim"] == 0

    unobs = ex["driven_unobservable"]["gf2"]
    assert unobs["transfer_rank"] == 0 and unobs["observability_rank"] == 0
    assert unobs["reachability_rank"] == 1


def test_rule90_closed_ring_quotients_cost_and_attacks():
    parity = cg.ring_quotient_counts(90, 1, "parity")
    assert parity["counts_by_classes"] == {
        "2": 1,
        "3": 7,
        "4": 13,
        "5": 19,
        "6": 13,
        "7": 6,
    }
    assert parity["total_proper_quotients"] == 59
    site0 = cg.ring_quotient_counts(90, 1, "site0")
    assert site0["counts_by_classes"] == {"4": 1, "5": 2, "6": 3, "7": 2}
    assert site0["total_proper_quotients"] == 8

    w = cg.ring_parity_witness()
    assert w["parity_partition"] == [0, 1, 1, 0, 1, 0, 0, 1]
    assert w["G_on_classes"] == [0, 0]
    assert w["h_on_classes"] == [0, 1]
    assert w["exact_pointwise_checks"] is True
    c2 = w["cost_classes_2"]
    assert c2["full_table_bits"] == 32
    assert c2["quotient_total_bits"] == 12
    assert c2["savings_total_bits"] == 20
    cost_by_c = {row["classes"]: row for row in w["cost_table"]}
    assert cost_by_c[5]["cheaper_total_bits"] is False
    assert cost_by_c[7]["cheaper_total_bits"] is False

    attacks = cg.ring_initial_set_and_window_attacks()
    cases = attacks["initial_set_cases"]
    assert cases["all_states"]["classes"] == 2
    assert cases["even_parity_initial"]["classes"] == 1
    assert cases["even_parity_initial"]["bits"] == 0
    assert cases["single_state_0"]["classes"] == 1
    for name in ("parity_after_1_steps", "parity_after_2_steps"):
        assert attacks["time_window_cases"][name]["classes"] == 1
        assert attacks["time_window_cases"][name]["bits"] == 0


def test_rule90_open_block_obstruction_minimal_replacement_and_interfaces():
    fw = cg.open_failure_witness()
    assert fw["states"]["x_a"]["bits"] == [0, 0, 0]
    assert fw["states"]["x_b"]["bits"] == [0, 1, 1]
    assert fw["states"]["x_a"]["integer"] == 0
    assert fw["states"]["x_b"]["integer"] == 6
    assert fw["same_parity"] is True
    assert fw["full_outputs_differ"] is True
    assert fw["trace_outputs_differ"] is True
    assert fw["final_outputs_differ"] is True

    full = cg.open_quotient_counts(90, "full", (0, 1, 2, 3))
    traces = cg.open_quotient_counts(90, "traces", (0, 1, 2, 3))
    final = cg.open_quotient_counts(90, "final", (0, 1, 2, 3))
    assert full["total_proper_quotients"] == 0
    assert traces["total_proper_quotients"] == 0
    assert final["total_proper_quotients"] == 15
    assert final["min_classes"] == 4
    assert final["counts_by_classes"] == {"4": 1, "5": 4, "6": 6, "7": 4}

    rep = cg.open_minimal_replacement()
    assert rep["full_output_minimal_classes"] == 8
    assert rep["full_output_minimal_bits"] == 3
    assert rep["traces_minimal_classes"] == 8
    assert rep["traces_minimal_bits"] == 3
    assert rep["final_minimal_classes"] == 4
    assert rep["final_minimal_bits"] == 2
    assert rep["full_output_single_step_injective_for_u0"] is True
    assert rep["final_class_signature"] == "(x1, x0 xor x2)"
    assert rep["final_classes_as_sets"] == [
        [0, 5],
        [1, 4],
        [2, 7],
        [3, 6],
    ]

    attacks = cg.open_initial_and_interface_attacks()
    assert all(
        row["size"] == 8
        for row in attacks["reachability_single_initial_all_boundaries"].values()
    )
    assert attacks["reachability_by_boundary_alphabet"]["[0, 3]"][
        "from_singleton_0"
    ] == [0, 5]
    assert attacks["periodic_closure_equals_ring_step"] is True
    vc = attacks["interface_variant_counts"]
    assert vc["full"]["total_proper_quotients"] == 0
    assert vc["traces"]["total_proper_quotients"] == 0
    assert vc["final_parity"]["min_classes"] == 2
    assert vc["final_parity"]["c2_partitions"] == [[0, 1, 0, 1, 1, 0, 1, 0]]
    assert vc["final"]["min_classes"] == 4


def test_gluing_witness_port_dependence_and_boundary_control():
    w = gl.main_witness()
    assert w["summaries_equal"] is True
    for sig in w["summary_T1"]:
        assert sig == {"rank": 2, "norm2": "8", "gram_charpoly": ["1", "-8", "8"]}
    assert w["summary_T2"] == w["summary_T1"]
    assert w["tangle_raw_T1"] == 0
    assert w["tangle_raw_T2"] == 32
    assert w["tangle_normalized_T1"] == "0"
    assert w["tangle_normalized_T2"] == "1/2"
    assert w["slocc_T1"] == "W"
    assert w["slocc_T2"] == "GHZ"
    assert w["conventional_invariant_separates_before_gluing"] is True

    comps = gl.gluing_comparisons()
    ports = comps["parity_neighbor_by_block_port"]
    port2 = ports["block_port_2"]
    assert port2["all_seven_cut_signatures_equal"] is False
    assert [d["cut"] for d in port2["differing_cuts"]] == ["pair_02", "pair_03"]
    t1_ad = port2["T1_profile"]["pair_02"]
    t2_ad = port2["T2_profile"]["pair_02"]
    assert t1_ad == {
        "rank": 3,
        "norm2": "16",
        "gram_charpoly": ["1", "-16", "64", "-64", "0"],
    }
    assert t2_ad == {
        "rank": 4,
        "norm2": "16",
        "gram_charpoly": ["1", "-16", "56", "-64", "16"],
    }
    # Port rebundling attack: gluing original port A or B hides the cut difference.
    for p in ("block_port_0", "block_port_1"):
        assert ports[p]["all_seven_cut_signatures_equal"] is True
        assert ports[p]["differing_cuts"] == []
        assert ports[p]["full_composites_equal"] is False
    assert comps["copy_neighbor_port_2_all_equal"] is True
    perm_by_port = {
        row["glued_original_port"]: row["differing_cuts"]
        for row in comps["party_permutation_glue_port_2"]
    }
    assert perm_by_port[2] == ["pair_02", "pair_03"]
    assert perm_by_port[0] == []
    assert perm_by_port[1] == []


def test_support4_frame_witness_and_interface_correction():
    fw = gl.support4_frame_witness()
    assert fw["summaries_equal"] is True
    for sig in fw["summary_F1"]:
        assert sig == {"rank": 2, "norm2": "4", "gram_charpoly": ["1", "-4", "3"]}
    assert fw["summary_F2"] == fw["summary_F1"]
    assert fw["local_map_F1_equals_2F2"] is True
    assert fw["interface_corrected_composite_equals_A0_image"] is True
    assert fw["corrected_C_matrix"] == [["1/2", "1/2"], ["-1/2", "1/2"]]


def test_minimal_slocc_collision_search():
    search = gl.minimal_slocc_collision_search()
    assert search["nonzero_tensors"] == 6560
    assert search["summary_classes"] == 745
    assert search["collision_classes"] == 744
    assert search["collision_classes_by_min_support"] == {
        "1": 2,
        "2": 15,
        "3": 50,
        "4": 128,
        "5": 172,
        "6": 221,
        "7": 114,
        "8": 42,
    }
    assert search["minimum_total_support"] == 10
    assert search["minimum_total_L1"] == 12
    assert search["minimum_max_amplitude"] == 2
    assert search["pair_matches_T1_T2"] is True
    assert {search["pair"]["first_slocc"], search["pair"]["second_slocc"]} == {
        "W",
        "GHZ",
    }
