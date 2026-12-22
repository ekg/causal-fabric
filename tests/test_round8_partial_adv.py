"""Tests for Round 8 lane C4 independent adversarial audit (target C)."""

from __future__ import annotations

import json
from pathlib import Path

from experiments.round8_partial_adv import checks, clock, feedback, partial, run_all

ROOT = Path(__file__).resolve().parents[1] / "experiments" / "round8_partial_adv"


def test_bus_trace_formula_and_projection_commutation():
    res = checks.bus_trace_formula_check()
    assert res["processes"] == 85
    assert res["layouts"] == 3
    assert res["trace_formula_checks"] == 3 * 85 * 85
    assert res["trace_formula_mismatches"] == 0
    assert res["observed_commutation_checks"] == 3 * 85 * 85 * 4
    assert res["observed_commutation_mismatches"] == 0


def test_observation_congruence_counterexamples_and_horizon_conventions():
    res = checks.observation_congruence_boundaries()
    w = res["witness"]
    assert w["local_observed_equal"] is True
    assert w["product_observed_differs"] is True
    scan = res["global_horizon_restricted_partner_scan"]
    assert scan["partners"] == 85
    assert scan["mismatches"] > 0
    mw = scan["minimal_witness"]
    assert mw["component_observed_equal"] is True
    assert mw["component_observed_language"] == [(), ("V",)]
    assert mw["product_observed_differs"] is True
    assert ["P", "V"] in [list(x) for x in mw["product_language_P2"]]
    assert ["P", "V"] not in [list(x) for x in mw["product_language_P1"]]
    assert mw["observed_horizon_differs_for_raw_horizon_pair"] is True
    hc = res["horizon_convention"]
    assert hc["raw_horizon_1_languages_equal"] is True
    assert hc["observed_horizon_1_language_P"] == [(), ("O",)]
    assert hc["observed_horizon_1_language_empty"] == [()]
    assert hc["observed_horizon_differs"] is True


def test_hidden_observation_quotient_not_right_congruent():
    res = checks.hidden_observation_quotient_witness()
    langs = res["observed_languages_by_state"]
    assert langs["1"] == langs["2"] == [(), ("O",)]
    assert langs["0"] == [()]
    assert res["hidden_transition_targets"] == {"from1": 2, "from2": 0}
    assert res["hidden_transition_well_defined_on_merged_class"] is False
    assert res["one_state_replacements_tested"] == 4
    assert res["one_state_replacements_matching"] == 0
    assert res["two_state_matches"] is True


def test_partial_cover_S3_and_exhaustive_scans():
    res = checks.partial_cover_scan()
    s3 = res["S3"]
    comp = s3["compatibility"]
    assert comp["0~1"] and comp["0~2"] and not comp["1~2"]
    assert s3["min_closed_cover"]["blocks"] == 2
    assert s3["min_closed_cover"]["bits"] == 1
    assert s3["min_partition_congruence"]["blocks"] == 3
    assert s3["min_partition_congruence"]["bits"] == 2
    assert s3["brute_force"]["min_states"] == 2
    assert s3["brute_force"]["bits"] == 1
    assert res["n2_total_transition_scan"]["total_specs"] == 36
    assert res["n2_total_transition_scan"]["gaps"] == 0
    assert res["n2_free_transition_scan"]["total_specs"] == 81
    assert res["n2_free_transition_scan"]["gaps"] == 0
    assert res["n3_total_transition_scan"]["total_specs"] == 729
    assert res["n3_total_transition_scan"]["gaps"] == 6
    assert res["n3_free_transition_scan"]["total_specs"] == 1728
    assert res["n3_free_transition_scan"]["gaps"] == 6
    assert res["n3_total_gap_isomorphism_classes"] == 1
    assert res["n3_total_gaps_all_S3"] is True


def test_time_indexed_dc_vs_static_event_observation():
    res = checks.time_indexed_vs_static_observation()
    assert res["source_raw_trace_input_aa"] == [0, 1]
    assert res["time_indexed_one_state_valid_outputs"] == [1]
    assert res["time_indexed_min_states"] == 1
    assert res["time_validity_pattern"] == {
        "const0": False,
        "const1": True,
        "const2": False,
        "seq_2_1": True,
    }
    assert res["static_maps_considered"] == 15
    assert res["static_maps_matching_time_validity_pattern"] == 0
    assert res["static_identity_map"]["min_states"] == 2
    assert res["static_identity_map"]["one_state_valid"] == {
        "0": False,
        "1": False,
        "2": False,
    }
    assert res["static_identity_source_2_state_valid"] is True


def test_finite_horizon_cycle_reuse():
    res = checks.finite_horizon_cycle_reuse_check()
    assert res["naive_state_residual_count"] == 3
    assert res["one_state_loop_matches_horizon2"] is True
    assert res["one_state_loop_cost"]["states"] == 1
    assert res["one_state_loop_cost"]["bits"] == 0
    assert res["one_state_loop_fails_horizon3"] is True
    assert ["O", "O", "O"] in [list(x) for x in res["loop_horizon3"]]


def test_initial_sets_union_vs_per_initial():
    res = checks.initial_sets_union_vs_per_initial()
    assert res["source_union_language"] == [(), ("O0",), ("O1",)]
    assert res["M1_union_matches"] is True
    assert res["M1_per_initial_fails_both"] is True
    assert res["M2_per_initial_matches"] is True
    assert res["M1_cost"]["states"] == 1 and res["M1_cost"]["bits"] == 0
    assert res["M2_cost"]["states"] == 2 and res["M2_cost"]["bits"] == 1
    assert res["one_state_per_initial_hits"] == 0


def test_exact_vs_distributional():
    res = checks.exact_vs_distributional()
    u = res["uniform_two_mode"]
    assert u["per_step_marginals_equal"] is True
    assert u["trace_distributions_equal"] is False
    assert u["equality_stat_differs"] is True
    assert u["A_trace_distribution"] == {"('0', '0')": "1/2", "('1', '1')": "1/2"}
    assert u["B_trace_distribution"] == {"('0', '1')": "1/2", "('1', '0')": "1/2"}
    z = res["zero_weight_mode"]
    assert z["source_weighted_distribution_at_1"] == {"('0',)": "1"}
    assert z["M0_matches_zero_weight_distribution"] is True
    assert z["M0_cost"]["states"] == 1 and z["M0_cost"]["bits"] == 0
    assert z["one_state_per_initial_hits"] == 0
    assert z["exact_per_initial_min_states"] == 2
    assert z["distributional_min_states"] == 1


def test_feedback_well_definedness_and_nonuniqueness():
    res = checks.feedback_well_definedness()
    table = res["pair_feedback_table"]
    assert table["count_histogram"] == {"0": 2, "1": 12, "2": 2}
    assert {(r["f"], r["g"]) for r in table["nonunique"]} == {
        ("id", "id"),
        ("not", "not"),
    }
    assert {(r["f"], r["g"]) for r in table["unsatisfiable"]} == {
        ("id", "not"),
        ("not", "id"),
    }
    cyc = res["pairwise_vs_global"]
    assert cyc["global_solutions"] == []
    assert cyc["pairwise_all_satisfiable"] is True
    assert all(v == 2 for v in cyc["pairwise_solution_counts"].values())
    obs = res["observation_well_definedness"]
    assert obs["state_nonunique"] is True
    assert obs["coarse_current_observation_unique"] is True
    assert obs["future_time_indexed_observation_nonunique"] is True
    delayed = res["delayed_feedback"]
    assert delayed["unique_per_token"] is True
    assert delayed["token_distinguishable"] is True
    assert delayed["trajectories_by_initial_token"]["0"][0] == [0, 0]
    assert delayed["trajectories_by_initial_token"]["1"][0] == [1, 1]
    bus = res["event_bus_vs_fixpoint"]
    assert bus["event_bus_word_count"] == 15
    assert bus["least_fixpoint_word_count"] == 4
    assert bus["greatest_fixpoint_word_count"] == 4
    assert bus["bus_equals_least"] is False
    assert bus["bus_equals_greatest"] is False
    assert bus["bus_contains_both"] is True
    det = res["event_bus_determinism"]
    assert det["products_checked"] == 85
    assert det["mismatches"] == 0


def test_clock_phase_partial_observation_and_conventions():
    res = checks.clock_phase_checks()
    table = res["phase_clock_cost_table"]
    assert table["bit_difference_T"] == [1, 2, 4, 8]
    rows = {row["T"]: row for row in table["rows"]}
    assert rows[1]["acyclic_states"] == 2 and rows[1]["acyclic_bits"] == 1
    assert rows[1]["cyclic_states"] == 1 and rows[1]["cyclic_bits"] == 0
    assert res["min_acyclic_source_T1"]["min_states"] == 2
    assert res["min_acyclic_source_T2"]["min_states"] == 3
    assert res["min_acyclic_source_T3_bounded"]["min_states"] is None
    assert res["min_acyclic_source_T3_bounded"]["construction_states"] == 4
    w = res["phase_partial_observation_witness"]
    assert w["q_full_layers"] == [1, 2, 1]
    assert w["q_partial_layers"] == [1, 1, 1]
    assert w["q_full_observation"] == 2
    assert w["q_partial_observation"] == 1
    assert w["full_region_exact"] is True
    assert w["full_region_one_state_candidates"] == 0
    assert w["partial_region_states"] == 1
    assert w["partial_observed_language"] == [(), ("O",), ("O", "O")]


def test_hidden_tick_and_bare_tick_bounds():
    res = checks.clock_phase_checks()
    tick = res["hidden_tick_bounded_search"]
    assert tick["matches_by_states"]["1"]["examined"] == 8
    assert tick["matches_by_states"]["1"]["matches"] == 0
    assert tick["matches_by_states"]["2"]["examined"] == 729
    assert tick["matches_by_states"]["2"]["matches"] == 0
    assert tick["explicit_source_matches"] is True
    bt = res["bare_tick_relabeling"]
    assert bt["trace_bijection"] is True
    assert bt["profiles_equal"] is True
    assert bt["base_profile"] == bt["relabeled_profile"]


def test_all_summary_checks_and_manifest_shape():
    res = run_all.build_results()
    assert res["all_checks_passed"] is True
    assert all(res["summary"].values())
    assert res["lane"] == "round8-lane-C4-partial-adv"
    assert len(res["summary"]) >= 19
    # Deterministic JSON round-trip for the cleaned results.
    cleaned = run_all._jsonable(res)
    text = json.dumps(cleaned, indent=2, sort_keys=True)
    assert len(text) > 1000
    assert (ROOT / "__init__.py").exists()


# ---------------------------------------------------------------------------
# Round-8 follow-up: independent audit of lane C1
# ---------------------------------------------------------------------------

from experiments.round8_partial_adv import c1_audit


def test_c1_feedback_w2_w3_reconciliation():
    fb = c1_audit.audit_feedback_and_initial_states()
    assert fb["zero_delay_histogram"] == {"0": 2, "1": 12, "2": 2}
    assert fb["zero_cases"] == [["id", "not"], ["not", "id"]]
    assert fb["nonunique_cases"] == [["id", "id"], ["not", "not"]]
    assert fb["delayed_unique_count"] == 4
    assert fb["R_unreachable_bad"]["sol_state0"] == [[0, 0]]
    assert fb["R_unreachable_bad"]["sol_state1"] == []
    variants = fb["R_unreachable_bad"]["initial_variants"]
    assert variants["(0,)"]["well_defined_on_reachable"] is True
    assert variants["(1,)"]["well_defined_on_reachable"] is False
    assert variants["(0, 1)"]["well_defined_on_reachable"] is False
    w2 = c1_audit.audit_w2_raw_feedback()
    assert w2["open_profiles_equal_stationary"] is True
    assert w2["open_profiles_equal_h2"] is True
    assert w2["raw_profiles_equal_h2"] is False
    assert w2["obs_profiles_equal_h2"] is True
    assert w2["raw_controller_obs_respecting"] is False
    assert w2["obs_controller_obs_respecting"] is True
    assert w2["both_strictly_causal"] is True
    assert w2["raw_feedback_separates"] is True
    assert w2["obs_feedback_equal"] is True
    w3 = c1_audit.audit_w3_quotient_gap()
    assert w3["one_state_candidates"] == 9
    assert w3["full_quotient_classes"] == 3
    assert w3["all_source_states_reachable_feedback"] is True
    assert w3["feedback_controller_observation_respecting"] is True
    for label in ("open_partial", "feedback_obs_respecting"):
        row = w3["contexts"][label]
        assert row["m2_profile_equal_stationary"] is True
        assert row["m2_profile_equal_h2"] is True
        assert row["direct_trace_equal_len4"] is True
        assert row["one_state_matches"] == 0
        assert row["C_arb_states"] == 2 and row["C_arb_bits"] == 1
        assert row["C_quot_states"] == 3 and row["C_quot_bits"] == 2
        assert row["strict_gap"] is True


def test_c1_interface_testing_finite_horizon_refutation():
    res = c1_audit.audit_interface_testing_horizon_refutation()
    assert res["observation_injective"] is True
    assert res["all_inputs_offered"] is True
    h1 = res["h1_two_state"]
    assert h1["horizon"] == 1
    assert h1["profile_equal_constant0"] is True
    assert h1["direct_trace_equal"] is True
    assert h1["C_arb_states"] == 1 and h1["C_arb_bits"] == 0
    assert h1["quotient_classes"] == 2
    assert h1["C_quot_states"] == 2 and h1["C_quot_bits"] == 1
    assert h1["strict_gap"] is True
    h2 = res["h2_three_state"]
    assert h2["horizon"] == 2
    assert h2["profile_equal_constant0"] is True
    assert h2["direct_trace_equal"] is True
    assert h2["C_arb_states"] == 1 and h2["C_arb_bits"] == 0
    assert h2["quotient_classes"] == 3
    assert h2["C_quot_states"] == 3 and h2["C_quot_bits"] == 2
    assert h2["strict_gap"] is True
    assert h2["profile_differs_constant0_at_h3"] is True
    assert res["interface_testing_equality_refuted"] is True


def test_c1_scan_2601_reproduced_with_caps():
    scan = c1_audit.audit_scan_reproduction()
    assert scan["catalogue_size"] == 2601
    assert scan["scan_caps"] == {
        "max_states": 2,
        "initial_sets": "singleton only",
        "contexts": [
            "open_full",
            "open_coarse",
            "fb_obs_coarse",
            "fb_raw_coarse",
            "fb_raw_full",
        ],
        "scopes": ["stationary", "horizon_2"],
    }
    assert scan["all_cost_violations_zero"] is True
    assert scan["all_hierarchy_violations_zero"] is True
    assert scan["interface_testing_violations_zero"] is True
    assert scan["all_direct_samples_equal"] is True
    summaries = {(r["context"], r["mode"]): r for r in scan["summaries"]}
    assert summaries[("open_full", "stationary")]["profile_groups"] == 873
    assert summaries[("open_full", "stationary")]["response_equal_pairs"] == 42768
    assert summaries[("open_full", "horizon_2")]["profile_groups"] == 225
    assert summaries[("open_full", "horizon_2")]["response_equal_pairs"] == 47952
    assert summaries[("open_coarse", "stationary")]["strict_arb_lt_quot_cases"] == 384
    assert summaries[("open_coarse", "horizon_2")]["response_equal_pairs"] == 322712
    assert summaries[("open_coarse", "horizon_2")]["strict_arb_lt_quot_cases"] == 384
    assert summaries[("fb_raw_coarse", "stationary")]["profile_groups"] == 542
    assert summaries[("fb_raw_coarse", "horizon_2")]["profile_groups"] == 46
    assert summaries[("fb_raw_coarse", "horizon_2")]["strict_arb_lt_quot_cases"] == 448
    cong = {r["context"]: r for r in scan["congruence_rows"]}
    assert cong["fb_obs_coarse"]["closed_violation_pairs"] == 0
    assert cong["fb_raw_full"]["closed_violation_pairs"] == 0
    assert cong["fb_raw_coarse"]["closed_violation_groups"] == 132
    assert cong["fb_raw_coarse"]["closed_violation_pairs"] == 45570


def test_c1_initial_scope_clock_reconciliation():
    init = c1_audit.audit_initial_sets_accounting()
    r2 = init["R_two_consts"]
    assert r2["S0_single_profile_size"] == 1 and r2["S0_both_profile_size"] == 2
    assert r2["S0_single_cost"] == 1 and r2["S0_both_cost"] == 2
    assert r2["one_state_matches_single"] == 1
    assert r2["one_state_matches_both"] == 0
    nuance = init["profile_equality_vs_coverage"]
    assert nuance["candidate_extra_profile_equal_single"] is False
    assert nuance["candidate_extra_covers_single"] is True
    scope = c1_audit.audit_scope_separations()
    hs = scope["horizon_stationary"]
    assert hs["profiles_equal_h2"] is True
    assert hs["profiles_equal_h3"] is False
    assert hs["const0_stationary_cost"] == 0
    assert hs["delay3_stationary_cost"] == 2
    assert hs["delay3_states"] == 3
    dist = scope["distributional"]
    assert dist["all_output_marginals_equal"] is True
    assert dist["joints_differ_every_length"] is True
    assert dist["pointwise_word_00_not_a"] == [1, 1]
    assert dist["pointwise_word_00_parity"] == [0, 0]
    assert dist["one_state_candidates"] == 4
    assert dist["one_state_matches_parity"] == 0
    assert dist["not_a_stationary_cost_bits"] == 0
    assert dist["parity_stationary_cost_bits"] == 1
    clock = c1_audit.audit_clock_table()
    assert clock["all_relations_hold"] is True
    rows = {r["T"]: r for r in clock["rows"]}
    assert rows[1]["modular"] == {"states": 3, "bits": 1, "entries": 2}
    assert rows[1]["joint"] == {"states": 2, "bits": 1, "entries": 1}
    assert rows[2]["modular"] == {"states": 4, "bits": 2, "entries": 4}
    assert rows[2]["joint"] == {"states": 3, "bits": 2, "entries": 2}
    assert rows[4]["modular"] == {"states": 6, "bits": 3, "entries": 8}
    assert rows[4]["joint"] == {"states": 5, "bits": 3, "entries": 4}
    assert rows[1]["acyclic_source"] == {"states": 2, "bits": 1, "entries": 1}
    assert rows[2]["cyclic_source"] == {"states": 2, "bits": 1}


def test_c1_audit_aggregate_verdict_and_reconciliation():
    res = c1_audit.run_c1_audit()
    assert res["all_audit_checks_passed"] is True
    assert all(res["checks"].values())
    assert res["verdict"]["overall"] == "REFUTE_NARROW_C1_7__PASS_CORE_C1_2_3_4_5_6_8_9_10_11"
    assert "definitional" in res["verdict"]["c1_4_proof_status"]
    expected_keys = {
        "c4_observed_hidden_event_horizon",
        "c4_time_indexed_dc_vs_static",
        "c4_hidden_observation_quotient",
        "c4_horizon_cycle_reuse",
        "c4_initial_set_union",
        "c4_exact_vs_distributional",
        "c4_feedback_ambiguity",
        "c4_clock_phase",
    }
    assert expected_keys <= set(res["reconciliation"])
    # Existing runner integrates the C1 audit result.
    full = run_all.build_results()
    assert full["all_checks_passed"] is True
    assert full["c1_audit_verdict"] == res["verdict"]["overall"]
    assert full["summary"]["c1_scan_2601_reproduced"] is True
