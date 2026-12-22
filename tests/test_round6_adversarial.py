"""Tests for Round-6 lane-10 independent adversarial audit."""

from __future__ import annotations

import json
from pathlib import Path

from experiments.round6_adversarial import (
    approx_cascade_audit,
    causal_generator_audit,
    feedback_partial_audit,
    library_audit,
    linear_grammar_audit,
    partition_audit,
    predictor_audit,
    query_bounds_audit,
    run_all,
    time_invariant_audit,
)

ROOT = Path(__file__).resolve().parents[1] / "experiments" / "round6_adversarial"


def test_time_invariant_exhaustive_depth2_minimal_gaps():
    ex = time_invariant_audit.exhaustive_depth2_audit()
    assert ex["trees"] == 64
    assert sum(ex["combos"].values()) == 64
    assert ex["inequalities_maxq_le_ti_le_sumq"] is True
    assert ex["brute_machine_mismatches"] == []
    assert ex["depth1_gap"] == 0
    # Minimal 0->1 bit gap: 12 trees with layered states 1, time-invariant 2.
    assert ex["combos"]["layered_1_ti_2"] == 12
    # Minimal state gap 2->3 (1->2 bits): 24 trees.
    assert ex["combos"]["layered_2_ti_3"] == 24
    t2 = time_invariant_audit.t2_separation_table()
    assert t2["constant_phase_01"]["layered_bits"] == 0
    assert t2["constant_phase_01"]["ti_min_bits"] == 1
    assert t2["repeat_first_input"]["layered_states"] == 2
    assert t2["repeat_first_input"]["ti_min_states"] == 3
    occ = t2["occurrence_split_leaves"]
    assert occ["distinct_residual_keys"] == 4
    assert occ["ti_min_states"] == 2
    assert occ["layered_states"] == 2


def test_phase_chain_unbounded_separation_and_obdd_relation():
    pc = time_invariant_audit.phase_chain_audit(3)
    assert [r["T"] for r in pc["rows"]] == [2, 3]
    assert all(r["layered_bits"] == 0 for r in pc["rows"])
    assert all(r["candidate_valid"] and r["no_smaller_machine_checked"] for r in pc["rows"])
    assert pc["T6_formula_check"]["candidate_valid"] is True
    assert pc["T6_formula_check"]["layered_bits"] == 0
    ob = time_invariant_audit.obdd_streaming_relation_audit()
    assert ob["obdd_total_nodes"] == 4
    assert ob["ti_min_states"] == 3
    assert ob["obdd_total_nodes_not_equal_ti"] is True
    assert ob["obdd_width_not_equal_ti"] is True


def test_partial_observation_minimal_separations():
    audit = feedback_partial_audit.partial_observation_audit()
    h2 = audit["two_state_hidden_output"]
    assert h2["replacement_1state_check"]["ok"] is True
    assert h2["min_closed_cover"]["states"] == 1
    assert h2["full_interface_quotient_states"] == 2
    assert h2["compatibility"]["0-1"] is True
    s3 = audit["three_state_nonpartition"]
    assert s3["replacement_2state_check"]["ok"] is True
    assert s3["min_closed_cover"]["states"] == 2
    assert s3["min_closed_cover"]["cover"] == [[0, 1], [0, 2]]
    assert s3["min_partition_congruence"]["states"] == 3
    assert s3["compatibility"]["1-2"] is False
    assert s3["strict_cover_beats_partition"] is True


def test_feedback_trace_restriction_and_hidden_steering():
    fb = feedback_partial_audit.feedback_trace_witness()
    assert fb["one_state_replacement"]["validity"]["ok"] is True
    assert fb["per_time_alphabet_full_cartesian"] is True
    assert fb["realized_language_non_cartesian"] is True
    assert fb["realized"]["q0=0"]["external_outputs"] == [0, 0, 0, 0, 0]
    assert fb["realized"]["q0=1"]["external_outputs"] == [1, 1, 1, 1, 1]
    assert fb["unrestricted_full_interface_quotient_states"] == 2
    assert fb["cartesian_per_time_bound_1state_valid_T2"] == []
    assert fb["cartesian_per_time_bound_1state_valid_T1"]
    assert fb["trace_restricted_language_1state_valid"] is True

    hs = feedback_partial_audit.hidden_steering_feedback_witness()
    counts = hs["candidate_counts"]
    assert counts["k0=1,k1=1"]["prescribed_valid"] == 4
    assert counts["k0=1,k1=1"]["coupled_valid"] == 0
    assert counts["k0=2,k1=1"]["coupled_valid"] == 16
    assert counts["k0=2,k1=2"]["coupled_valid"] == 1536
    assert hs["prescribed_persistent_bits"] == 0
    assert hs["coupled_persistent_bits"] == 1
    assert hs["open_loop_persistent_bits"] == 1


def test_predictor_delay_no_go_and_same_syntax_pair():
    audit = predictor_audit.delay_and_syntax_audit(5)
    rows = {r["k"]: r for r in audit["rows"]}
    all_zero_prefix = [
        (0,) * length for length in range(0, 6)
    ]
    for k in (6, 7, 8):
        assert rows[k]["D_initial_prefix_traces"] == all_zero_prefix
        assert rows[k]["Z_initial_prefix_traces"] == all_zero_prefix
        assert rows[k]["same_initial_prefix_traces"] is True
        assert rows[k]["same_syntax_states"] is True
        assert rows[k]["same_reachable_count"] is True
    assert rows[8]["D_c_arb_bits"] > 0
    assert rows[8]["Z_c_arb_bits"] == 0
    strong = audit["stronger_same_state_behavior_pair"]
    assert strong["same_state_count"] is True
    assert strong["same_reachable_count"] is True
    assert strong["all_seven_states_same_depth5_tree"] is True
    assert strong["D7_reachable_classes"] == 7
    assert strong["T7_reachable_classes"] == 6
    assert strong["C_arb_differs"] is True


def test_finite_prefix_stabilization_and_linear_predictor():
    stab = predictor_audit.finite_prefix_stabilization_audit()
    assert stab["machines_checked"] == 256
    assert stab["violations"] == 0
    assert stab["delay_refinement_counts"][-1]["min"] == 7
    lin = predictor_audit.linear_predictor_audit()
    assert lin["exhaustive_n2_systems_checked"] == 3072
    assert lin["formula_mismatches"] == 0
    assert lin["strict_ordinary_observability_examples"] > 0
    rows = {r["T"]: r for r in lin["rule170_ring3_rows"]}
    assert rows[1]["persistent_bits"] == 1 and rows[1]["rho_obs"] == 3
    assert rows[2]["persistent_bits"] == 2 and rows[2]["strict"] is True
    assert rows[3]["persistent_bits"] == 3 and rows[3]["strict"] is False
    assert lin["raw_vs_observed_witness"]["observed_persistent_bits"] == 1
    assert lin["raw_vs_observed_witness"]["raw_observability_rank"] == 2


def test_tensor_cut_cp_degeneracy_bell_graph_and_rule_collapse():
    t3 = partition_audit.exact_cp_rank_3qubit_table()
    assert t3["same_complete_cut_profile"] is True
    assert t3["different_cp_rank"] is True
    assert t3["ghz3"]["cp_rank"] == 2
    assert t3["w3"]["cp_rank"] == 3
    assert t3["ghz3"]["cut_ranks"] == [2, 2, 2]
    assert t3["w3"]["cut_ranks"] == [2, 2, 2]
    assert t3["rank_distribution"] == {"0": 1, "1": 27, "2": 162, "3": 66}
    g4 = partition_audit.ghz4_w4_audit()
    assert g4["same_labeled_cut_vector"] is True
    assert g4["ghz4"]["cp_rank"] == 2
    assert g4["w4"]["cp_rank"] == 4
    bg = partition_audit.bell_graph_audit()
    assert bg["all_rank_equals_2_to_cut_edges"] is True
    assert bg["min_bisection_objective"]["balanced_2_2_cut_edges"] == 4
    rc = partition_audit.rule90_102_collapse_audit(5)
    for row in rc["rows"]:
        assert row["P_is_permutation"] and row["Q_is_permutation"]
        assert row["matrix_identity_F90_eq_Q_F102_P"] is True
        assert row["support_map_verified_all_words"] is True
    assert rc["rows"][1]["t"] == 3
    assert rc["rows"][1]["dihedral_output_frames"] == []
    assert rc["rows"][1]["non_dihedral_input_permutation"] is True
    assert rc["rows"][2]["codewords_verified"] == 1 << 15


def test_linear_grammar_frobenius_and_query_costs():
    eq = linear_grammar_audit.frobenius_equality_audit()
    assert eq["additive_rules"] == [0, 60, 90, 102, 150, 170, 204, 240]
    assert eq["mismatch_count"] == 0
    assert eq["all_input_checks"] > 10000
    acc = linear_grammar_audit.accounting_audit()
    rows = {(r["rule"], r["w"], r["t"]): r for r in acc["accounting_rows"]}
    # Ring width 8: Rule90^8 = 0 (taps +-8 coincide and cancel).
    assert rows[(90, 8, 8)]["factor_taps"] == [0]
    assert rows[(90, 8, 8)]["factor_xor_gates"] == 0
    # Ring width 8: Rule150^8 has one active tap (the three coincident taps
    # cancel to one), hence the identity map; factor_taps stores tap counts.
    assert rows[(150, 8, 8)]["factor_taps"] == [1]
    # Rule90^2 on ring16 one factor, unrolled 2x.
    assert rows[(90, 16, 2)]["unrolled_over_factor"] == 2.0
    # Power-of-two family gives exponential-in-log-t savings vs unrolled.
    assert rows[(90, 16, 16)]["factor_xor_gates"] == 0
    qrows = {(r["w"], r["t"]): r for r in acc["rule90_query_rows"]}
    assert qrows[(8, 8)]["row_weights"] == [0] * 8
    assert qrows[(5, 3)]["max_row_weight"] == 4
    assert qrows[(7, 7)]["max_row_weight"] == 6


def test_query_bounds_tradeoff_and_slp_artifact():
    raw = query_bounds_audit.raw_query_cost(5, 3)
    assert raw["row_weights"] == [4, 4, 4, 4, 4]
    assert raw["worst_single_output_query_bits"] == 4
    tr = query_bounds_audit.linear_preprocessing_tradeoff(5, 3)
    assert tr["row_weights"] == [4, 4, 4, 4, 4]
    bydim = {r["dimension"]: r["worst_query_reads"] for r in tr["best_by_dimension"]}
    # s=0 reads 4; s=1 reduces to 1 (only possible if target rows all close to
    # precomputed 4-weight vector); s=4 stores full row space and reads 0.
    assert bydim[0] == 4
    assert bydim[1] == 1
    assert bydim[4] == 0
    sub4 = query_bounds_audit.enumerate_subspaces(4)
    sub5 = query_bounds_audit.enumerate_subspaces(5)
    assert len(sub4) == 67
    assert len(sub5) == 374
    slp = query_bounds_audit.slp_naive_vs_balanced_audit()
    assert slp["exceeds_expanded_length"] is True
    assert slp["N_access_queries_cost"] > slp["expanded_length"]


def test_library_threshold_knapsack_cache_and_partial_witness():
    th = library_audit.threshold_audit()
    assert th["mismatches"] == 0
    assert len(th["rows"]) == 24
    kn = library_audit.knapsack_audit()
    assert kn["crosscheck_matches"] is True
    g = kn["minimal_greedy_failure"]
    assert g["ratios_distinct"] is True
    assert g["weights"] == [1, 2] and g["values"] == [2, 3]
    assert g["capacity"] == 2 and g["gap"] == 1
    sc = library_audit.set_cover_audit()
    assert sc["exact_optimum"]["cost"] == 3
    assert sc["greedy"]["cost"] == 4
    assert sc["greedy_suboptimal"] is True
    wc = library_audit.weighted_cache_counterexample_audit()
    assert wc["uniform_size_mismatches"] == 0
    assert wc["uniform_size_checks"] > 0
    ce = wc["variable_size_belady_counterexample"]
    assert ce is not None and ce["belady_cost"] > ce["optimal_cost"]
    pw = library_audit.partial_library_witness()
    assert pw["partial_strictly_best"] is True
    assert pw["cost_partial_A"] < pw["cost_no_share"]
    assert pw["cost_partial_A"] < pw["cost_full_library"]


def test_approx_cascade_error_regimes():
    notf = approx_cascade_audit.not_identity_fixture()
    rows = {r["T"]: r for r in notf["rows"]}
    assert rows[1]["joint_trace_tv"] == "0"
    assert rows[2]["joint_trace_tv"] == "1"
    assert rows[2]["final_marginal_tv"] == "0"
    assert rows[3]["worst_trace_hamming"] == 2
    assert rows[4]["worst_trace_hamming"] == 2
    assert all(float(r["final_marginal_tv"]) == 0 for r in rows.values())

    modf = approx_cascade_audit.mod_m_fixture(5)
    mrows = {r["T"]: r for r in modf["rows"]}
    assert mrows[4]["worst_trace_hamming"] == 4
    assert mrows[4]["expected_hamming"] == "4"
    assert mrows[4]["marginal_tvs"] == ["0", "0", "0", "0"]

    latch = approx_cascade_audit.feedback_latch_fixture()
    lrows = {r["T"]: r for r in latch["rows"]}
    assert lrows[4]["trace_hamming"] == 3
    assert lrows[1]["trace_hamming"] == 0
    assert latch["component_table_edit_distance"]["wrong_transition_entries"] == 1

    rev = approx_cascade_audit.ordering_reversal_fixture()
    assert rev["NOT_approx"]["TV"] == "0"
    assert rev["zero_const_approx"]["TV"] == "1/2"
    assert rev["NOT_approx"]["expected_hamming"] == "1"
    assert rev["zero_const_approx"]["expected_hamming"] == "1/2"
    dom = approx_cascade_audit.domain_reuse_fixture()
    assert dom["standalone_errors_on_domain"]["worst"] == 0
    assert dom["rows"][-1]["trace_hamming"] == 3


def test_causal_generator_separations_and_caveats():
    rh = causal_generator_audit.reset_hmm_audit()
    assert rh["word_law_mismatches"] == 0
    assert rh["recurrent_causal_states"] == 3
    assert rh["empty_history_causal_state_distinct"] is True
    assert rh["C_mu_strictly_less_than_hidden_entropy_exact_rational"] is True
    assert rh["C_mu_float_display"] < rh["hidden_entropy_float_display"]
    assert rh["min_generator_states"] == 2

    fam = causal_generator_audit.general_family_audit()
    for row in fam["rows"]:
        assert row["hidden_states"] == 2
        assert row["recurrent_causal_states"] == row["M"]
        assert row["min_generator_states"] == 2
        assert row["word_law_mismatches"] == 0
        assert row["all_pi_positive"] is True
        assert row["Q_rows_distinct"] is True
        assert row["hidden_alpha_stationary"] is True
    assert [r["causal_count_including_empty_history"] for r in fam["rows"]] == [
        4, 5, 6, 7
    ]
    inf = causal_generator_audit.persistent_mode_infinite_causal_audit()
    assert inf["all_posteriors_distinct_across_m"] is True
    assert inf["distinct_posteriors_by_m"] == 9


def test_run_all_builds_and_validates_certificates():
    results = run_all.build_results()
    run_all.validate(results)
    assert results["time_invariant_vs_layered"]["exhaustive_depth2"]["trees"] == 64
    out = ROOT / "results.json"
    if out.exists():
        data = json.loads(out.read_text())
        assert data["lane"] == "round6_adversarial"


def test_external_spot_checks_schema_and_hashes():
    path = ROOT / "external_spot_checks.json"
    data = json.loads(path.read_text())
    assert data["audit_lane"] == "round6_adversarial"
    hashes = data["sibling_hashes_and_status"]
    assert len(hashes) == 9
    for name, record in hashes.items():
        assert record["worktree"].startswith("pi-worktree-")
        assert record["files"], name
        assert all(len(h) == 64 for h in record["files"].values())
    assert data["spot_check_results"]["lane1"]["all_cases_ok"] is True
    assert data["spot_check_results"]["lane2"]["P_W2"]["arbitrary"] == [2, 3, 1]
    assert data["spot_check_results"]["lane4"]["w4_R4"] == 4
    assert data["spot_check_results"]["lane5"]["row65535_program"] == 1096
    assert data["spot_check_results"]["lane7"]["cache_mismatches"] == 0
