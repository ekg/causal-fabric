"""Contract tests for Autonomous Organization Dialectic Stage 1."""
from __future__ import annotations

import ast
import hashlib
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / ".git").exists())
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import adaptive_topology_organization  # noqa: E402
import check_stage1  # noqa: E402
import cross_family  # noqa: E402
import generational_organization  # noqa: E402
import resource_condensation  # noqa: E402
import run_all  # noqa: E402
import verifier  # noqa: E402
import visualize  # noqa: E402

DATA = HERE / "data"
VIZ = ROOT / "notes" / "autonomous_organization" / "dialectic" / "stage1" / "visualizations"
EXPECTED_RAW_SHA256 = (
    "152adab04e99498e97f19dfd1a7aee4724a51744de3ca5ecbc89aa6f8af1d018"
)
GEN_RULE_SUMMARY = (
    "nucleate raw-pair-2 -> scaffold; grow scaffold neighbor -> scaffold; "
    "role scaffold/role neighbor -> role; catalyze role neighbor -> scaffold "
    "(new generation); disrupt -> vacant; one-site local writes only, no "
    "supplied structure."
)
CON_RULE_SUMMARY = (
    "gather 0 -> 2 if >=2 raw neighbors; condense 2 -> 3 if >=2 raw neighbors; "
    "grow_catalyst 0/1/2 -> 3 if adjacent catalyst; organize 0/1/2 -> 4 if "
    "adjacent catalyst or role (raw 1 permitted); disrupt -> 0; one-site local "
    "writes only."
)
ADA_RULE_SUMMARY = (
    "Binary node-activity sites 0..n-1 and binary edge-register sites for "
    "every unordered pair i<j (all-pairs complete supplied potential "
    "interaction index; initial all edge registers off; active links/topology "
    "emergent). bond_{ij} reads node i,node j,edge e_ij: if node i active, "
    "node j inactive and e_ij off -> e_ij=on; activate_{ij} reads node i,edge "
    "e_ij: if node i active and e_ij on -> node j active (enabled even if j "
    "already active: no-op); disrupt_edge_{ij} -> 0; disrupt_node_i -> 0. "
    "Uniform one-site local writes only."
)
ADA_GOAL = (
    "all n nodes active and active edge graph (undirected connectivity over "
    "active edge registers) has >= n-1 active edges and is connected spanning "
    "all n nodes"
)
CROSS_KEYS = {
    "study",
    "prior_interpretation_refuted",
    "family_A_role_catalyzed_generations",
    "family_B_resource_condensation",
    "family_C_adaptive_topology_network",
    "condensation_cost_model_boundary",
    "equal_cost_control",
    "recovery_boundary_comparison",
    "shared_principles",
    "counterexamples",
    "tensions_resolved_scoped",
    "scheduling_dependence",
    "scheduling_dependence_summary",
    "carried_question_dispositions",
    "recovery_verification_method",
    "refuted_prior_interpretations",
    "scope",
}
GEN_COUNTEREXAMPLES = [
    "star_topology_blocks_alternating_chain",
    "no_catalyze_costs_extra_disrupt",
    "no_grow_substitutable_by_catalyze",
    "role_scaffold_only_still_reaches_goal",
    "L6_n8_refutes_L_plus_1",
    "L8_n9_refutes_L_plus_1_and_capacity",
    "L4_n5_refutes_n_ge_L_plus_2_capacity",
    "schedule_dependence_path6_only_10_of_80_words_reach_goal",
    "schedule_dead_end_all_scaffold_no_non_disruption_action",
]
CON_COUNTEREXAMPLES = [
    "threshold_exceeds_local_degree",
    "single_raw_seeds_under_threshold1",
    "no_catalyst_growth_stops_goal",
    "no_role_rule_blocks_product",
]
ADA_COUNTEREXAMPLES = [
    "bond_disabled_unreachable",
    "activate_disabled_unreachable",
    "disruption_erases_formed_edge_and_costs_more",
    "edge_count_without_connectivity_not_goal",
    "oriented_bond_rule_highest_initial_active_unreachable",
    "separate_edge_register_sites_not_intrinsically_necessary",
    "adaptive_node_0_disruption_irrecoverable",
    "adaptive_bridge_edge_disruption_requires_three_events",
]
CROSS_COUNTEREXAMPLES = [
    "condensation_delayed_projection_not_independent_mechanism",
    "recovery_selected_witness_does_not_generalize",
    "adaptive_topology_bond_disabled_unreachable",
    "adaptive_topology_activate_disabled_unreachable",
    "adaptive_topology_edge_count_not_connectivity",
    "adaptive_topology_oriented_bond_rule_boundary",
    "separate_edge_register_sites_not_intrinsically_necessary",
    "adaptive_node_0_disruption_irrecoverable",
    "adaptive_bridge_edge_disruption_requires_three_events",
    "schedule_dependence_path6_only_10_of_80_words_reach_goal",
    "schedule_dead_end_all_scaffold_no_non_disruption_action",
]
CROSS_FA_KEYS = {
    "rule_family",
    "goal",
    "mechanism_classification",
    "path_intact_min_events",
    "path_removed_total_min",
    "path_prevented_reachable",
    "first_role_intact",
    "first_role_removed_total",
    "star_alternating_goal_reachable",
    "star_count_only_min",
    "scale_formula",
    "scale_checks",
    "scale_all_optimal",
    "representation_invariant",
    "selected_witness_final_state_recovery",
    "all_reachable_goal_damage_recovery_by_graph",
}
CROSS_FB_KEYS = {
    "rule_family",
    "mechanism_classification",
    "independent_organizational_mechanism",
    "path_intact_min_events",
    "path_removed_total_min",
    "path_prevented_reachable",
    "first_catalyst_intact",
    "first_role_intact",
    "first_role_removed_total",
    "all_topologies_intact_cost6",
    "all_topologies_prevented_unreachable",
    "all_topologies_removed_total9",
    "scale_formula",
    "scale_checks",
    "scale_all_optimal",
    "selected_witness_final_state_recovery",
    "all_reachable_goal_damage_recovery_by_graph",
}
CROSS_FC_KEYS = {
    "rule_family",
    "goal",
    "mechanism_classification",
    "independent_organizational_mechanism",
    "isomorphic_to_site_color_baselines",
    "isomorphic_to_site_color_baselines_note",
    "separate_edge_register_sites_intrinsically_necessary",
    "site_local_richer_node_colour_encoding_equivalent",
    "potential_interaction_structure",
    "potential_interaction_structure_lesson",
    "emergent_active_links",
    "representation_claim",
    "representation_refuted_claim",
    "site_local_node_colour_encoding",
    "all_reachable_goal_damage_recovery",
    "all_reachable_seven_site_goal_profiles",
    "selected_witness_damage_recovery",
    "all_optimal_goal_endpoints_recovery",
    "node2_repair_action_dependence_evidence",
    "recovery_verification_method",
    "refuted_prior_interpretations",
    "distinctness_evidence",
    "n",
    "site_layout",
    "n4_intact_min_events",
    "n4_intact_witness",
    "n4_path_witness",
    "n4_path_witness_cost",
    "n4_prevented_reachable",
    "n4_removed_total_min",
    "n4_removed_post_equals_initial",
    "n4_equal_cost_retained_post_goal_min",
    "n4_equal_cost_retained_post_active_edges",
    "n4_equal_cost_retained_post_active_nodes",
    "n4_equal_cost_removed_post_equals_initial",
    "n4_equal_cost_removed_post_goal_min",
    "n4_equal_cost_retained_total_min",
    "n4_equal_cost_removed_total_min",
    "n4_equal_cost_matched_budget",
    "n4_matched_budget_retained_success",
    "n4_matched_budget_removed_success",
    "n4_noop_total_min",
    "n4_noop_equals_removed_total",
    "no_activation_before_edge_formation",
    "each_new_persistent_edge_enables_activation",
    "bond_disabled_goal_reachable",
    "activate_disabled_goal_reachable",
    "scale_formula",
    "scale_principle",
    "scale_checks",
    "scale_all_optimal",
    "scale_n_values",
    "exact_n4_bfs_min_events",
    "exact_n4_bfs_matches",
    "state_space_size_n4",
}
GEN_BY_GRAPH_KEYS = {
    "all_reachable_goal_damage_recovery",
    "budget",
    "causal_enablement",
    "count_only_goal",
    "equal_cost_control",
    "goal",
    "graph",
    "initial",
    "intact",
    "prevented",
    "removed",
    "seed",
    "witness_all_single_site_recoverable",
    "witness_final_state_recovery",
    "witness_max_repair_cost",
}
CON_BY_GRAPH_KEYS = GEN_BY_GRAPH_KEYS - {"count_only_goal"}
RECOVERY_FULL_KEYS = {
    "definition",
    "alphabet_size",
    "active_structure_values",
    "reachable_states_from_initial",
    "reachable_goal_states",
    "full_state_space_goal_states",
    "total_cases",
    "cost0_cases",
    "cost1_cases",
    "more_than_1_cases",
    "unrecoverable_cases",
    "max_repair_cost",
    "all_recover_in_1",
    "example_gt1_witnesses",
    "example_limit",
    "verification_method",
    "lesson",
}
RECOVERY_CROSS_KEYS = RECOVERY_FULL_KEYS - {"alphabet_size", "example_limit"}


def _raw():
    return json.loads((DATA / "raw.json").read_text())


def _results():
    return json.loads((DATA / "results.json").read_text())


def test_module_exactness_and_schemas():
    raw = _raw()
    results = _results()
    assert raw["schema"] == "autonomous_dialectic_stage1_v1"
    assert results["schema"] == "autonomous_dialectic_stage1_results_v1"
    assert set(raw) == {
        "schema",
        "generational_organization",
        "resource_condensation",
        "adaptive_topology_organization",
        "cross_family",
    }
    assert set(results) == {"schema", "summary", "data_files"}
    assert set(results["summary"]) == {
        "study",
        "generational_organization",
        "resource_condensation",
        "adaptive_topology_organization",
        "cross_family",
        "lean_theorems",
        "scope",
    }

    # Direct build_study() calls (no aliases or monkeypatching) and exact
    # aggregation.
    gen_direct = generational_organization.build_study()
    con_direct = resource_condensation.build_study()
    ada_direct = adaptive_topology_organization.build_study()
    cross_direct = cross_family.build_study()
    assert raw["generational_organization"] == gen_direct
    assert raw["resource_condensation"] == con_direct
    assert raw["adaptive_topology_organization"] == ada_direct
    assert raw["cross_family"] == cross_direct

    fresh = run_all.build_raw()
    assert fresh == raw
    assert fresh["generational_organization"] == gen_direct
    assert fresh["resource_condensation"] == con_direct
    assert fresh["adaptive_topology_organization"] == ada_direct
    assert fresh["cross_family"] == cross_direct

    gen = raw["generational_organization"]
    con = raw["resource_condensation"]
    ada = raw["adaptive_topology_organization"]
    cross = raw["cross_family"]
    for graph in ("path", "cycle", "grid2x3"):
        assert gen["by_graph"][graph]["intact"]["optimal"]["min_events"] == 5
        assert gen["by_graph"][graph]["prevented"]["optimal"]["reachable"] is False
        assert gen["by_graph"][graph]["removed"]["total_min"] == 7
        assert gen["by_graph"][graph]["removed"]["post_equals_initial"] is True
        assert gen["by_graph"][graph]["causal_enablement"]["first_role_intact"]["min_events"] == 2
        assert gen["by_graph"][graph]["causal_enablement"]["first_role_removed_total"] == 4
    assert gen["by_graph"]["star"]["intact"]["optimal"]["reachable"] is False
    assert gen["by_graph"]["star"]["count_only_goal"]["optimal"]["min_events"] == 5
    assert gen["scale"]["checks_total"] == 24
    assert gen["scale"]["all_schedules_optimal"] is True
    assert gen["representation_variant"]["representation_invariant"] is True

    for graph in ("path", "cycle", "star", "grid2x3"):
        assert con["by_graph"][graph]["intact"]["optimal"]["min_events"] == 6
        assert con["by_graph"][graph]["prevented"]["optimal"]["reachable"] is False
        assert con["by_graph"][graph]["removed"]["total_min"] == 9
        assert con["by_graph"][graph]["causal_enablement"]["first_role_intact"]["min_events"] == 3
        assert con["by_graph"][graph]["witness_all_single_site_recoverable"] is True
        assert con["by_graph"][graph]["witness_max_repair_cost"] == 1
        assert con["by_graph"][graph]["all_reachable_goal_damage_recovery"]["total_cases"] in (560, 610, 660)
    assert con["scale"]["checks_total"] == 189
    assert con["scale"]["all_schedules_optimal"] is True
    assert con["scale"]["exact_n6_all_match"] is True
    assert con["scale"]["principle"]

    assert ada["n"] == 4
    assert ada["rule_summary"] == ADA_RULE_SUMMARY
    assert ada["goal"] == ADA_GOAL
    assert ada["intact"]["optimal"]["min_events"] == 6
    assert ada["scale"]["checks_total"] == 4
    assert ada["scale"]["all_schedules_optimal"] is True
    assert ada["potential_interaction_structure"] == "all_pairs_complete_supplied"
    assert ada["site_local_node_colour_encoding"][
        "separate_edge_register_sites_intrinsically_necessary"
    ] is False
    assert ada["site_local_node_colour_encoding"][
        "site_local_richer_node_colour_encoding_equivalent"
    ] is True
    assert ada["all_reachable_goal_damage_recovery"]["total_cases"] == 296

    fa = cross["family_A_role_catalyzed_generations"]
    fb = cross["family_B_resource_condensation"]
    assert fa["path_intact_min_events"] == 5
    assert fa["path_removed_total_min"] == 7
    assert fa["path_prevented_reachable"] is False
    assert fa["first_role_intact"] == 2
    assert fa["first_role_removed_total"] == 4
    assert fa["star_alternating_goal_reachable"] is False
    assert fa["star_count_only_min"] == 5
    assert fb["all_topologies_intact_cost6"] is True
    assert fb["all_topologies_prevented_unreachable"] is True
    assert fb["all_topologies_removed_total9"] is True
    assert fa["scale_checks"] == 24 and fb["scale_checks"] == 189
    assert len(cross["shared_principles"]) == 12
    assert set(cross["recovery_boundary_comparison"]) == {
        "family_A_role_catalyzed_generations",
        "family_B_resource_condensation",
        "family_C_adaptive_topology_n4",
        "shared_principle_qualification",
        "verification_method",
        "refuted_prior_interpretations",
    }
    assert any(
        "potential_interaction_structure=all_pairs_complete_supplied" in p
        for p in cross["shared_principles"]
    )
    assert any(
        "site-local richer node-colour encoding" in p
        and "22,528 state/action pairs" in p
        and "NOT intrinsically necessary" in p
        for p in cross["shared_principles"]
    )

    # Results summary and raw hash consistency.
    summary = results["summary"]
    assert summary["study"] == "autonomous_organization_dialectic_stage1"
    assert summary["generational_organization"]["by_graph"]["path"]["intact_min_events"] == 5
    assert summary["resource_condensation"]["by_graph"]["path"]["intact_min_events"] == 6
    assert summary["adaptive_topology_organization"]["intact_min_events"] == 6
    assert summary["adaptive_topology_organization"]["site_local_node_colour_encoding"] == ada[
        "site_local_node_colour_encoding"
    ]
    assert summary["adaptive_topology_organization"]["potential_interaction_structure"] == (
        "all_pairs_complete_supplied"
    )
    assert summary["adaptive_topology_organization"]["all_reachable_goal_damage_recovery"][
        "total_cases"
    ] == 296
    assert summary["lean_theorems"] == run_all.LEAN_THEOREMS
    assert summary["lean_theorems"] == list(check_stage1.LEAN_THEOREMS)
    assert set(summary["lean_theorems"]) <= set(check_stage1.LEAN_THEOREMS)
    assert summary["scope"] == cross["scope"]
    assert results["data_files"]["raw.json"] == EXPECTED_RAW_SHA256
    assert hashlib.sha256((DATA / "raw.json").read_bytes()).hexdigest() == EXPECTED_RAW_SHA256


def test_direct_cross_family_and_corrected_scale_values():
    gen = generational_organization.build_study()
    con = resource_condensation.build_study()
    ada = adaptive_topology_organization.build_study()
    cross = cross_family.build_study()

    fa = cross["family_A_role_catalyzed_generations"]
    fb = cross["family_B_resource_condensation"]
    fc = cross["family_C_adaptive_topology_network"]
    assert set(fa) == CROSS_FA_KEYS
    assert set(fb) == CROSS_FB_KEYS
    assert set(fc) == CROSS_FC_KEYS
    assert set(cross) == CROSS_KEYS
    assert "cross_family_module_note" not in cross
    assert "cross_family_module_note" not in _raw()
    assert fa["mechanism_classification"] == "independent_role_catalyzed_generational_scaffold_mechanism"
    assert fb["mechanism_classification"] == "cost_model_boundary_delayed_projection"
    assert fb["independent_organizational_mechanism"] is False
    assert fc["mechanism_classification"] == "distinct_autonomous_topology_register_mechanism"
    assert fc["independent_organizational_mechanism"] is True
    assert fc["isomorphic_to_site_color_baselines"] is False
    assert fc["rule_family"] == ada["rule_summary"]
    assert fc["goal"] == ada["goal"]
    assert fc["n4_intact_min_events"] == 6
    assert fc["n4_path_witness"] == ada["intact"]["path_witness"]
    assert fc["n4_removed_total_min"] == 8
    assert fc["n4_equal_cost_retained_post_goal_min"] == 5
    assert fc["n4_equal_cost_removed_post_goal_min"] == 6
    assert fc["n4_equal_cost_retained_total_min"] == 7
    assert fc["n4_equal_cost_removed_total_min"] == 8
    assert fc["n4_equal_cost_matched_budget"] == 7
    assert fc["n4_matched_budget_retained_success"] is True
    assert fc["n4_matched_budget_removed_success"] is False
    assert fc["n4_noop_total_min"] == 8
    assert fc["n4_noop_equals_removed_total"] is True
    assert fc["bond_disabled_goal_reachable"] is False
    assert fc["activate_disabled_goal_reachable"] is False
    assert fc["scale_n_values"] == [4, 5, 6, 7]
    assert fc["exact_n4_bfs_min_events"] == 6
    assert fc["exact_n4_bfs_matches"] is True
    assert fc["state_space_size_n4"] == 1024
    assert fc["isomorphic_to_site_color_baselines_note"].strip()
    assert fc["separate_edge_register_sites_intrinsically_necessary"] is False
    assert fc["site_local_richer_node_colour_encoding_equivalent"] is True
    assert fc["potential_interaction_structure"] == "all_pairs_complete_supplied"
    assert fc["emergent_active_links"] == ada["emergent_active_links"]
    assert fc["site_local_node_colour_encoding"] == ada["site_local_node_colour_encoding"]
    assert fc["all_reachable_goal_damage_recovery"]["total_cases"] == 296
    assert fc["representation_claim"] == ada["site_local_node_colour_encoding"]["claim"]
    assert fc["representation_refuted_claim"] == ada["site_local_node_colour_encoding"]["refuted_claim"]
    rbc = cross["recovery_boundary_comparison"]
    assert rbc["family_A_role_catalyzed_generations"]["all_recover_in_1"] is True
    assert rbc["family_A_role_catalyzed_generations"]["by_graph"]["path"]["total_cases"] == 137
    assert rbc["family_A_role_catalyzed_generations"]["by_graph"]["star"]["total_cases"] == 0
    assert rbc["family_B_resource_condensation"]["path6_total_cases"] == 560
    assert rbc["family_B_resource_condensation"]["path6_cost1_cases"] == 387
    assert rbc["family_B_resource_condensation"]["path6_more_than_1_cases"] == 53
    assert rbc["family_B_resource_condensation"]["path6_max_repair_cost"] == 3
    assert rbc["family_C_adaptive_topology_n4"]["summary"]["total_cases"] == 296
    assert rbc["family_C_adaptive_topology_n4"]["summary"]["unrecoverable_cases"] == 38
    assert rbc["family_C_adaptive_topology_n4"]["summary"]["cost3_cases"] == 60
    assert rbc["shared_principle_qualification"].strip()
    assert len(cross["shared_principles"]) == 12
    assert any(
        "16 reachable seven-site goals" in p
        and "10 strictly worse" in p
        and "296 cases {0:84, 1:96, 2:18, 3:60, unrecoverable:38}" in p
        and "38 irrecoverable node-0 disruptions" in p
        for p in cross["shared_principles"]
    )

    assert fa["first_role_removed_total"] == (
        gen["by_graph"]["path"]["causal_enablement"]["first_role_removed_total"]
    ) == 4
    assert fb["first_role_removed_total"] == (
        con["by_graph"]["path"]["causal_enablement"]["first_role_removed_total"]
    ) == 6
    assert fa["first_role_intact"] == 2
    assert fb["first_catalyst_intact"] == 2
    assert fb["first_role_intact"] == 3
    assert fa["scale_checks"] == gen["scale"]["checks_total"] == 24
    assert fb["scale_checks"] == con["scale"]["checks_total"] == 189
    assert fa["scale_all_optimal"] is True and fb["scale_all_optimal"] is True
    assert fa["representation_invariant"] is True
    assert [c["name"] for c in cross["counterexamples"]] == CROSS_COUNTEREXAMPLES
    assert sorted(cross["tensions_resolved_scoped"]) == [
        "autonomous_vs_supplied",
        "cumulative_not_isolated",
        "intact_prevented_removed",
        "physical_lifts",
        "rules_topology_representation_scale",
        "scheduling_dependence_boundary",
        "universal_necessity",
    ]

    scale = gen["scale"]
    assert scale["study"] == "generational_organization_scale_schedules"
    assert scale["min_events_formula"] == "max(L,5)"
    assert scale["capacity_formula"] == "n >= max(L,5)"
    assert scale["checks_total"] == 24
    assert len(scale["rows"]) == 24
    assert scale["all_schedules_optimal"] is True
    row_index = {(r["graph"], r["n"], r["chain_length"]): r for r in scale["rows"]}
    expected_keys = {
        (graph, n, L)
        for graph in ("path", "cycle")
        for n in (5, 6, 8, 10, 12)
        for L in (4, 6, 8)
        if n >= max(L, 5)
    }
    assert len(expected_keys) == 24
    assert set(row_index) == expected_keys
    for row in scale["rows"]:
        expected = max(row["chain_length"], 5)
        assert row["expected_min_events"] == expected
        assert row["event_count"] == expected
        assert row["capacity_n_ge_max_L_5"] is True
        assert row["achieved"] is True
        assert row["schedule_optimal"] is True
        assert row["achieved_counts"]["scaffold"] >= 3
        assert row["achieved_counts"]["role"] >= 2
        assert row["chain"] is not None and len(row["chain"]) == row["chain_length"]
        assert len(row["final_state"]) == row["n"]
    assert row_index[("path", 5, 4)]["events"] == [
        "nucleate_1", "role_2", "catalyze_3", "role_4", "grow_0"
    ]
    assert row_index[("path", 5, 4)]["final_state"] == [2, 2, 3, 2, 3]
    assert row_index[("path", 5, 4)]["chain"] == [1, 2, 3, 4]
    assert row_index[("path", 6, 6)]["events"] == [
        "nucleate_1", "role_0", "role_2", "catalyze_3", "role_4", "catalyze_5"
    ]
    assert row_index[("path", 6, 6)]["achieved_counts"] == {"scaffold": 3, "role": 3}
    assert row_index[("path", 8, 8)]["achieved_counts"] == {"scaffold": 4, "role": 4}
    assert row_index[("path", 8, 8)]["chain"] == list(range(8))
    assert scale["exact_n6_L4_check"]["min_events"] == 5
    assert scale["exact_n6_L4_check"]["witness"] == [
        "nucleate_1", "grow_0", "role_2", "catalyze_3", "role_4"
    ]
    assert scale["exact_n6_L6_check"]["min_events"] == 6
    assert scale["exact_n6_L6_check"]["witness"] == [
        "nucleate_1", "role_0", "role_2", "catalyze_3", "role_4", "catalyze_5"
    ]
    assert [c["name"] for c in scale["counterexamples"]] == [
        "L6_n8_refutes_L_plus_1",
        "L8_n9_refutes_L_plus_1_and_capacity",
        "L4_n5_refutes_n_ge_L_plus_2_capacity",
    ]
    assert [c["name"] for c in gen["counterexamples"]] == GEN_COUNTEREXAMPLES
    assert [c["name"] for c in con["counterexamples"]] == CON_COUNTEREXAMPLES

    summary = _results()["summary"]
    assert summary["generational_organization"]["scale"]["checks_total"] == 24
    assert summary["cross_family"]["family_A_invariants"]["first_role_removed_total"] == 4
    assert summary["cross_family"]["family_B_invariants"]["first_role_removed_total"] == 6
    assert summary["cross_family"]["family_A_invariants"]["scale_checks"] == 24
    assert summary["cross_family"]["family_B_invariants"]["scale_checks"] == 189
    assert summary["cross_family"]["family_C_invariants"]["n4_intact_min_events"] == 6
    assert summary["cross_family"]["family_C_invariants"]["state_space_size_n4"] == 1024


def test_adaptive_topology_organization_and_connectivity_boundary():
    raw = _raw()
    results = _results()
    ada = raw["adaptive_topology_organization"]
    assert set(ada) == {
        "study", "rule_summary", "goal", "n", "site_layout", "initial",
        "intact", "prevented", "removed", "equal_cost_control",
        "causal_accessibility", "rule_variants", "scale", "counterexamples",
        "potential_interaction_structure", "potential_interaction_structure_lesson",
        "emergent_active_links", "site_local_node_colour_encoding",
        "all_reachable_goal_damage_recovery",
        "all_reachable_seven_site_goal_profiles",
        "prior_interpretation_refuted",
        "selected_witness_damage_recovery",
        "all_optimal_goal_endpoints_recovery",
        "node2_repair_action_dependence_evidence",
        "refuted_prior_interpretations",
        "scope",
    }
    assert ada["n"] == 4
    assert ada["site_layout"] == {
        "node_sites": [0, 1, 2, 3],
        "edge_register_sites": {
            "01": 4, "02": 5, "03": 6, "12": 7, "13": 8, "23": 9
        },
        "total_sites": 10,
        "state_space_bits": 10,
        "state_space_size": 1024,
    }
    assert ada["initial"]["state"] == [1, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    assert ada["initial"]["active_nodes"] == [0]
    assert ada["initial"]["active_edges"] == []
    assert ada["initial"]["goal"] is False
    witness = ["bond_01", "activate_01", "bond_12", "activate_12", "bond_23", "activate_23"]
    assert ada["intact"]["path_witness"] == witness
    assert ada["intact"]["path_witness_cost"] == 6
    assert ada["intact"]["path_witness_all_events_enabled"] is True
    assert ada["intact"]["optimal"]["min_events"] == 6
    assert ada["intact"]["optimal"]["witness"] == witness
    assert ada["intact"]["optimal"]["states_explored"] == 155
    assert ada["intact"]["path_witness_final"]["state"] == [1, 1, 1, 1, 1, 0, 0, 1, 0, 1]
    assert ada["intact"]["path_witness_final"]["active_edges"] == ["01", "12", "23"]
    assert ada["intact"]["path_witness_final"]["goal"] is True
    assert ada["intact"]["growth_trace"]["organized_site_counts"] == [1, 2, 3, 4, 5, 6, 7]
    assert ada["intact"]["growth_trace"]["strictly_cumulative"] is True
    assert ada["intact"]["growth_trace"]["final_goal"] is True

    assert ada["prevented"]["initial"] == [0] * 10
    assert ada["prevented"]["initial_no_active_node"] is True
    assert ada["prevented"]["optimal"]["reachable"] is False
    assert ada["prevented"]["optimal"]["min_events"] is None
    assert ada["prevented"]["optimal"]["states_explored"] == 1

    assert ada["removed"]["prefix"] == ["bond_01", "disrupt_edge_01"]
    assert ada["removed"]["post_equals_initial"] is True
    assert ada["removed"]["remaining_goal"]["min_events"] == 6
    assert ada["removed"]["total_min"] == 8

    ec = ada["equal_cost_control"]
    assert ec["idle_edge"] == "23" and ec["idle_site"] == 9
    assert ec["idle_site_initial_off"] is True
    assert ec["equal_prefix_cost"] is True
    assert ec["retained_post_goal_min"] == 5
    assert ec["removed_post_goal_min"] == 6
    assert ec["retained_total_min"] == 7
    assert ec["removed_total_min"] == 8
    assert ec["matched_equal_prefix_budget"] == 7
    assert ec["goal_success_at_matched_budget"] == {"retained": True, "removed": False}
    assert ec["retained_post_active_edges"] == ["01"]
    assert ec["retained_post_active_nodes"] == [0]
    assert ec["removed_post_active_edges"] == []
    assert ec["removed_post_active_nodes"] == [0]
    assert ec["noop_total_min"] == 8
    assert ec["noop_equals_removed_total"] is True
    assert ec["retained"]["prefix"] == ["bond_01", "disrupt_edge_23"]
    assert ec["removed"]["prefix"] == ["bond_01", "disrupt_edge_01"]
    assert ec["noop_initial_control"]["prefix"] == ["disrupt_edge_23", "disrupt_edge_23"]
    assert ec["retained"]["idle_disrupt_noop"] is True
    assert ec["removed"]["post_equals_initial"] is True
    assert ec["noop_initial_control"]["post_equals_initial"] is True
    assert ec["retained"]["all_events_enabled"] is True
    assert ec["removed"]["all_events_enabled"] is True
    assert ec["noop_initial_control"]["all_events_enabled"] is True

    ca = ada["causal_accessibility"]
    assert ca["initial_active_nodes"] == [0]
    assert ca["initial_active_edges"] == []
    assert ca["initial_enabled_activate_events"] == []
    assert ca["initial_enabled_bond_events"] == ["bond_01", "bond_02", "bond_03"]
    assert ca["reachable_states_from_initial"] == 1024
    assert ca["states_reachable_without_any_bond_event"] == 2
    assert ca["max_active_nodes_without_any_bond_event"] == 1
    assert ca["no_bond_states_enabled_activate_events"] == []
    assert ca["zero_active_edge_reachable_states"] == 16
    assert ca["zero_edge_states_enabled_activate_events"] == []
    assert ca["no_activation_before_edge_formation"] is True
    assert ca["each_new_persistent_edge_enables_activation"] is True
    assert ca["potential_interaction_structure"] == "all_pairs_complete_supplied"
    assert "all-pairs complete potential interaction index" in ca["emergent_active_links_lesson"]
    assert "supplied specialization" in ca["emergent_active_links_lesson"]
    assert ada["potential_interaction_structure"] == "all_pairs_complete_supplied"
    assert "all-pairs complete potential interaction index" in ada[
        "potential_interaction_structure_lesson"
    ]
    assert ada["emergent_active_links"]["emergent"] is True
    assert ada["emergent_active_links"]["initial_active_links"] == []
    assert "do not claim fixed graph topology is absent without this qualification" in ada[
        "emergent_active_links"
    ]["lesson"]
    enc = ada["site_local_node_colour_encoding"]
    assert enc["sites"] == 4
    assert enc["site_layout"]["site_alphabet_sizes"] == {
        "0": 2, "1": 4, "2": 8, "3": 16
    }
    assert enc["site_layout"]["encoded_state_space_size"] == 1024
    assert enc["site_layout"]["state_space_bits"] == 10
    assert enc["actions"]["count"] == 22
    assert enc["actions"]["counts_by_kind"] == {
        "bond": 6, "activate": 6, "disrupt_edge": 6, "disrupt_node": 4
    }
    assert enc["actions"]["writes_per_event"] == 1
    assert enc["actions"]["site_local"] is True
    sav = enc["state_action_verification"]
    assert sav["states_checked"] == 1024
    assert sav["actions_checked"] == 22
    assert sav["total_state_action_pairs"] == 22528
    assert sav["enabled_pairs"] == 12544
    assert sav["disabled_pairs"] == 9984
    assert sav["discrepancies"] == 0
    assert sav["changed_node_colours_histogram"] == {"0": 5888, "1": 6656}
    assert sav["max_changed_node_colours"] == 1
    assert sav["bijection_verified"] is True
    assert sav["goal_predicate_discrepancies"] == 0
    assert enc["goal_equivalence"]["encoded_intact_min_events"] == 6
    assert enc["goal_equivalence"]["encoded_intact_witness"] == witness
    assert enc["separate_edge_register_sites_intrinsically_necessary"] is False
    assert enc["site_local_richer_node_colour_encoding_equivalent"] is True
    assert "refuted" in enc["refuted_claim"]
    rec = ada["all_reachable_goal_damage_recovery"]
    assert rec["reachable_states_from_initial"] == 1024
    assert rec["full_state_space_size"] == 1024
    assert rec["reachable_goal_states"] == 38
    assert rec["full_state_space_goal_states"] == 38
    assert rec["total_cases"] == 296
    assert rec["cost_histogram"] == {
        "0": 84, "1": 96, "2": 18, "3": 60, "unrecoverable": 38
    }
    assert rec["cost0_cases"] == 84
    assert rec["cost1_cases"] == 96
    assert rec["cost2_cases"] == 18
    assert rec["cost3_cases"] == 60
    assert rec["recoverable_cases"] == 258
    assert rec["more_than_1_cases"] == 78
    assert rec["unrecoverable_cases"] == 38
    assert rec["irrecoverable_node_0_disruptions"] == 38
    assert rec["irrecoverable_by_site"] == {"node_0": 38}
    assert rec["all_unrecoverable_are_node_0_disruptions"] is True
    assert rec["max_repair_cost"] == 3
    assert rec["all_recover_in_1"] is False
    assert rec["combinatorial_cross_check"]["connected_spanning_edge_subsets_of_K4_by_edge_count"] == {
        "3": 16, "4": 15, "5": 6, "6": 1
    }
    assert rec["forward_bfs_independent_check"]["passed"] is True
    assert rec["forward_bfs_independent_check"]["distance_discrepancies"] == 0
    assert rec["forward_bfs_independent_check"]["reachability_discrepancies"] == 0
    ex0 = rec["example_gt1_witnesses"][0]
    assert ex0 == {
        "goal_state": [1, 1, 1, 1, 0, 0, 1, 0, 1, 1],
        "disrupted_site": 6,
        "disrupted_site_label": "edge_03",
        "damage_event": "disrupt_edge_03",
        "damaged_state": [1, 1, 1, 1, 0, 0, 0, 0, 1, 1],
        "min_repair_events": 3,
        "repair_witness": ["disrupt_node_1", "bond_01", "activate_01"],
        "repair_witness_reaches_goal": True,
    }
    steps = ca["edge_formation_steps"]
    assert [s["bond_event"] for s in steps] == ["bond_01", "bond_12", "bond_23"]
    for step in steps:
        assert step["activate_enabled_before_bond"] is False
        assert step["activate_enabled_after_bond"] is True
        assert step["activation_writes_new_node_active"] is True
        assert step["edge_persists_to_final_goal_state"] is True

    rv = ada["rule_variants"]
    assert rv["bond_disabled"]["goal_reachable"] is False
    assert rv["bond_disabled"]["states_explored"] == 2
    assert rv["activate_disabled"]["goal_reachable"] is False
    assert rv["activate_disabled"]["states_explored"] == 16
    assert rv["disrupt_edge_returns_to_initial"]["post_equals_initial"] is True
    assert rv["disrupt_edge_returns_to_initial"]["total_min"] == 8
    assert rv["initial_only_highest_index_active"]["goal_reachable"] is False
    assert rv["initial_only_highest_index_active"]["states_explored"] == 2

    scale = ada["scale"]
    assert scale["checks_total"] == 4
    assert scale["all_schedules_optimal"] is True
    assert scale["min_events_formula"] == "2*(n-1)"
    assert [(r["n"], r["event_count"]) for r in scale["rows"]] == [
        (4, 6), (5, 8), (6, 10), (7, 12)
    ]
    assert scale["exact_n4_bfs_check"]["min_events"] == 6
    assert scale["exact_n4_bfs_check"]["states_explored"] == 155
    assert scale["exact_n4_bfs_check"]["state_space_bits"] == 10
    assert scale["exact_n4_bfs_check"]["state_space_size"] == 1024
    assert scale["exact_n4_bfs_check"]["matches"] is True
    assert scale["exact_n5_bfs_check"]["min_events"] == 8
    assert scale["exact_n5_bfs_check"]["states_explored"] == 2048
    assert scale["exact_n5_bfs_check"]["matches"] is True
    assert [c["name"] for c in ada["counterexamples"]] == ADA_COUNTEREXAMPLES

    # Connectivity counterexample: all nodes active and >=n-1 edges but isolated node.
    word = [
        "bond_01", "activate_01", "bond_12", "bond_02",
        "activate_02", "bond_03", "activate_03", "disrupt_edge_03",
    ]
    world = adaptive_topology_organization.build_world(4)
    state = world.initial
    for act in word:
        nxt = adaptive_topology_organization.apply_event(world, state, act)
        assert nxt is not None
        state = nxt
    assert adaptive_topology_organization.active_nodes(state, 4) == [0, 1, 2, 3]
    assert adaptive_topology_organization.active_edge_labels(state, 4) == ["01", "02", "12"]
    assert adaptive_topology_organization.active_edge_pairs(state, 4) == [(0, 1), (0, 2), (1, 2)]
    assert adaptive_topology_organization.connected_spanning(state, 4) is False
    assert adaptive_topology_organization.goal(state, 4) is False

    # Summary and cross-family adaptive invariants.
    summary = results["summary"]
    sa = summary["adaptive_topology_organization"]
    assert sa["n"] == 4
    assert sa["intact_min_events"] == 6
    assert sa["path_witness"] == witness
    assert sa["removed_total_min"] == 8
    assert sa["equal_cost_control"]["retained_total_min"] == 7
    assert sa["equal_cost_control"]["removed_total_min"] == 8
    assert sa["equal_cost_control"]["matched_equal_prefix_budget"] == 7
    assert sa["equal_cost_control"]["noop_total_min"] == 8
    assert sa["causal_accessibility"]["states_reachable_without_any_bond_event"] == 2
    assert sa["scale"]["exact_n5_bfs_min_events"] == 8
    assert sa["counterexample_names"] == ADA_COUNTEREXAMPLES


def test_recovery_boundary_and_cost_model_classification():
    raw = _raw()
    results = _results()
    gen = raw["generational_organization"]
    con = raw["resource_condensation"]
    cross = raw["cross_family"]
    fa = cross["family_A_role_catalyzed_generations"]
    fb = cross["family_B_resource_condensation"]
    proj = cross["condensation_cost_model_boundary"]

    # Renamed witness fields and absence of old aliases.
    expected_gen_totals = {"path": (137, 25), "cycle": (240, 44), "star": (0, 0), "grid2x3": (294, 54)}
    expected_con_totals = {
        "path": (560, 105, 387, 53, 3),
        "cycle": (610, 115, 456, 34, 3),
        "star": (610, 115, 376, 114, 3),
        "grid2x3": (660, 125, 520, 20, 3),
    }
    for graph in ("path", "cycle", "star", "grid2x3"):
        grow = gen["by_graph"][graph]
        crow = con["by_graph"][graph]
        assert set(grow) == GEN_BY_GRAPH_KEYS
        assert set(crow) == CON_BY_GRAPH_KEYS
        for old in ("recovery", "all_single_site_recoverable", "max_repair_cost"):
            assert old not in grow and old not in crow
        assert set(grow["all_reachable_goal_damage_recovery"]) == RECOVERY_FULL_KEYS
        assert set(crow["all_reachable_goal_damage_recovery"]) == RECOVERY_FULL_KEYS
        garg = grow["all_reachable_goal_damage_recovery"]
        carg = crow["all_reachable_goal_damage_recovery"]
        assert (garg["total_cases"], garg["reachable_goal_states"]) == expected_gen_totals[graph]
        assert garg["alphabet_size"] == 4
        assert garg["active_structure_values"] == [2, 3]
        assert carg["alphabet_size"] == 5
        assert carg["active_structure_values"] == [3, 4]
        assert (
            carg["total_cases"], carg["reachable_goal_states"],
            carg["cost1_cases"], carg["more_than_1_cases"], carg["max_repair_cost"],
        ) == expected_con_totals[graph]
        assert carg["unrecoverable_cases"] == 0
        assert carg["all_recover_in_1"] is False
        assert len(carg["example_gt1_witnesses"]) == 5

    for graph in ("path", "cycle", "grid2x3"):
        garg = gen["by_graph"][graph]["all_reachable_goal_damage_recovery"]
        assert garg["all_recover_in_1"] is True
        assert garg["unrecoverable_cases"] == 0
        assert garg["cost1_cases"] <= garg["total_cases"]
        assert garg["more_than_1_cases"] == 0
        assert garg["max_repair_cost"] == 1
        assert gen["by_graph"][graph]["witness_all_single_site_recoverable"] is True
        assert gen["by_graph"][graph]["witness_max_repair_cost"] == 1
    star_arg = gen["by_graph"]["star"]["all_reachable_goal_damage_recovery"]
    assert star_arg["all_recover_in_1"] is None
    assert star_arg["total_cases"] == 0
    assert star_arg["reachable_goal_states"] == 0
    assert star_arg["max_repair_cost"] is None
    assert "vacuous" in star_arg["lesson"]
    assert gen["by_graph"]["star"]["witness_final_state_recovery"] == []
    assert gen["by_graph"]["star"]["witness_all_single_site_recoverable"] is False
    assert gen["by_graph"]["star"]["witness_max_repair_cost"] is None

    path_rec = con["by_graph"]["path"]["all_reachable_goal_damage_recovery"]
    ex = next(
        e
        for e in path_rec["example_gt1_witnesses"]
        if e["goal_state"] == [3, 4, 3, 3, 4, 0] and e["disrupted_site"] == 0
    )
    assert ex["damaged_state"] == [0, 4, 3, 3, 4, 0]
    assert ex["min_repair_events"] == 3
    assert ex["repair_witness"] == [
        "disrupt_1", "grow_catalyst_1", "organize_0"
    ]
    assert ex["repair_witness_reaches_goal"] is True
    path_world = resource_condensation.build_world(
        "path", tuple(con["by_graph"]["path"]["initial"])
    )
    repair_state = tuple(ex["damaged_state"])
    for act in ex["repair_witness"]:
        repair_state = resource_condensation.apply_event(path_world, repair_state, act)
        assert repair_state is not None
    assert resource_condensation.goal(repair_state) is True
    assert "Selected-witness recovery in 1 event does NOT generalize" in path_rec["lesson"]

    # Selected-witness qualification vs all-reachable boundary.
    fa_sw = fa["selected_witness_final_state_recovery"]
    assert set(fa_sw) == verifier.SELECTED_WITNESS_KEYS
    assert fa_sw["qualified_note"] == (
        "This refers ONLY to the selected optimal-witness final goal state; "
        "it is not an all-goal-state claim."
    )
    assert fa_sw["witness_all_single_site_recoverable"] is True
    assert fa_sw["witness_max_repair_cost"] == 1
    assert fa_sw["selected_witness_damage_recovery"]["active_structure_sites"] == 5
    assert fa_sw["selected_witness_damage_recovery"]["cost1_count"] == 5
    assert "exact forward BFS (shortest_to_goal)" in fa_sw["verification_method"]
    fb_sw = fb["selected_witness_final_state_recovery"]
    assert set(fb_sw) == verifier.SELECTED_WITNESS_KEYS
    assert fb_sw["qualified_note"] == (
        "This refers ONLY to the selected optimal-witness final goal state; "
        "all-reachable goal damage recovery has >1-event cases."
    )
    assert fb_sw["witness_all_single_site_recoverable"] is True
    assert set(fa["all_reachable_goal_damage_recovery_by_graph"]["path"]) == RECOVERY_CROSS_KEYS
    assert fa["all_reachable_goal_damage_recovery_by_graph"]["path"]["total_cases"] == 137
    assert fb["all_reachable_goal_damage_recovery_by_graph"]["path"]["total_cases"] == 560
    assert fb["all_reachable_goal_damage_recovery_by_graph"]["path"]["cost1_cases"] == 387
    assert fb["all_reachable_goal_damage_recovery_by_graph"]["path"]["more_than_1_cases"] == 53

    # Delayed-projection cost-model boundary.
    assert proj["classification"] == "cost_model_boundary_delayed_projection"
    assert proj["independent_organizational_mechanism"] is False
    assert proj["extra_cost_per_organized_projection"] == 1
    assert proj["all_graphs_projected_transition_relation_equals_generational_no_catalyze"] is True
    assert proj["all_graphs_nonempty_profiles_extra_one_event"] is True
    assert proj["goal_cost_comparison"]["generational_count_only_goal_min_events"] == 5
    assert proj["goal_cost_comparison"]["condensation_goal_min_events"] == 6
    assert proj["goal_cost_comparison"]["extra_events"] == 1
    assert proj["projection_map"]["numeric_mapping"] == {
        "0": 0, "1": 1, "2": 0, "3": 2, "4": 3
    }
    expected_extra = {"path": 623, "cycle": 756, "star": 709, "grid2x3": 733}
    for graph in ("path", "cycle", "star", "grid2x3"):
        row = proj["per_graph"][graph]
        assert row["organization_profiles_total"] == 28
        assert row["organization_profiles_nonempty"] == 27
        assert row["organization_profile_extra_cost_values"] == [1]
        assert row["all_nonempty_profiles_extra_one_event"] is True
        assert row["projected_states_equal_generational"] is True
        assert row["projected_states_equal_generational_no_catalyze"] is True
        assert row["projected_transition_relation_equals_generational_no_catalyze"] is True
        assert row["projected_transition_relation_equals_generational_full"] is False
        assert row["generational_full_extra_catalyze_transitions"] == expected_extra[graph]
        assert row["min_generational_count_only_goal_events"] == 5
        assert row["min_condensation_goal_events"] == 6
        assert row["goal_extra_cost_events"] == 1
        assert len(row["organization_profile_rows"]) == 28
        assert row["organization_profile_rows"][0]["extra_events"] == 0
        assert all(r["extra_events"] == 1 for r in row["organization_profile_rows"][1:])
    sp = cross["shared_principles"]
    assert len(sp) == 12
    assert any(
        "cost_model_boundary_delayed_projection" in p
        and "NOT an independent organizational mechanism" in p
        for p in sp
    )
    assert any(
        "selected optimal-witness" in p
        and "all-reachable" in p
        and "NOT one-step" in p
        and "No exhaustive independent forward-BFS across all families is claimed" in p
        and "prior claim that exhaustive recovery is not harsher at the per-goal level is refuted by the 10/16 strictly worse seven-site goal profiles" in p
        and "6 distinct repair-action mappings" in p
        for p in sp
    )
    assert any(
        "potential_interaction_structure=all_pairs_complete_supplied" in p
        and "emergent_active_links" in p
        and "supplied specialization" in p
        for p in sp
    )
    assert any(
        "site-local richer node-colour encoding" in p
        and "22,528 state/action pairs" in p
        and "0 discrepancies" in p
        and "NOT intrinsically necessary" in p
        for p in sp
    )
    assert any(
        "16 reachable seven-site goals" in p
        and "10 strictly worse" in p
        and "6 distinct repair-action mappings" in p
        and "296 cases {0:84, 1:96, 2:18, 3:60, unrecoverable:38}" in p
        and "38 irrecoverable node-0 disruptions" in p
        and "3:60" in p
        for p in sp
    )

    fc = cross["family_C_adaptive_topology_network"]
    crec = fc["all_reachable_goal_damage_recovery"]
    assert crec["reachable_goal_states"] == 38
    assert crec["total_cases"] == 296
    assert crec["cost_histogram"] == {
        "0": 84, "1": 96, "2": 18, "3": 60, "unrecoverable": 38
    }
    assert crec["irrecoverable_node_0_disruptions"] == 38
    assert crec["all_unrecoverable_are_node_0_disruptions"] is True
    assert crec["max_repair_cost"] == 3
    assert crec["all_recover_in_1"] is False
    assert crec["combinatorial_cross_check"]["matches_total_cases"] is True
    rbc = cross["recovery_boundary_comparison"]
    assert rbc["family_A_role_catalyzed_generations"]["by_graph"]["star"]["total_cases"] == 0
    assert rbc["family_B_resource_condensation"]["by_graph"]["path"]["total_cases"] == 560
    assert rbc["family_C_adaptive_topology_n4"]["summary"]["cost_histogram"] == {
        "0": 84, "1": 96, "2": 18, "3": 60, "unrecoverable": 38
    }
    assert "296 cases {0:84, 1:96, 2:18, 3:60, unrecoverable:38}" in rbc[
        "shared_principle_qualification"
    ]
    assert "10 have strictly worse sorted recovery profiles" in rbc[
        "shared_principle_qualification"
    ]
    assert "prior claim that exhaustive recovery is not harsher than the selected witness at the per-goal level is refuted" in rbc[
        "shared_principle_qualification"
    ]

    summary = results["summary"]
    assert summary["cross_family"]["condensation_cost_model_boundary"] == {
        "classification": "cost_model_boundary_delayed_projection",
        "independent_organizational_mechanism": False,
        "all_graphs_projected_transition_relation_equals_generational_no_catalyze": True,
        "all_graphs_nonempty_profiles_extra_one_event": True,
        "extra_cost_per_organized_projection": 1,
    }
    rb = summary["cross_family"]["recovery_boundary"]
    assert rb["family_A_path6"]["total_cases"] == 137
    assert rb["family_B_path6"]["total_cases"] == 560
    assert rb["family_B_path6"]["more_than_1_cases"] == 53
    assert rb["family_B_path6"]["max_repair_cost"] == 3
    assert rb["family_A_all_graphs"]["path"]["total_cases"] == 137
    assert rb["family_A_all_graphs"]["star"]["all_recover_in_1"] is None
    assert rb["family_B_all_graphs"]["star"]["more_than_1_cases"] == 114
    assert rb["family_C_adaptive_topology_n4"]["total_cases"] == 296
    assert rb["family_C_adaptive_topology_n4"]["unrecoverable_cases"] == 38
    assert rb["family_C_adaptive_topology_n4"]["cost3_cases"] == 60
    assert rb["recovery_boundary_comparison"] == cross["recovery_boundary_comparison"]


def test_verifier_and_tamper_contract():
    raw = _raw()
    results = _results()
    assert verifier.validate(raw, results, DATA) == []
    probes, categories, failures = verifier.tamper_test(raw, results, DATA)
    assert probes == 1252
    assert len(categories) == 16
    assert probes >= verifier.MIN_TAMPER_PROBES
    assert len(categories) >= verifier.MIN_TAMPER_CATEGORIES
    assert failures == []
    assert {
        "generational_topology",
        "generational_rule_scale",
        "condensation_topology",
        "condensation_rule_scale",
        "cross_family",
        "results",
        "results_hash",
        "auditor_rework",
        "adaptive_topology",
        "recovery_boundary",
        "condensation_projection",
        "lean_theorems",
        "auditor_rework2",
        "auditor_rework3",
        "auditor_rework4",
        "auditor_rework5",
    } <= set(categories)

    # verifier.py must be stdlib-only and import no project modules.
    tree = ast.parse((HERE / "verifier.py").read_text())
    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.extend(nm.name.split(".")[0] for nm in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.append(node.module.split(".")[0])
    allowed_stdlib = {
        "__future__",
        "collections",
        "copy",
        "functools",
        "hashlib",
        "itertools",
        "json",
        "re",
        "sys",
        "pathlib",
        "typing",
    }
    assert set(imports) <= allowed_stdlib, set(imports) - allowed_stdlib
    project_modules = {
        "generational_organization",
        "resource_condensation",
        "adaptive_topology_organization",
        "cross_family",
        "run_all",
        "visualize",
        "autonomy_core",
        "autonomy_worlds",
    }
    assert not (set(imports) & project_modules)

    # Lean source contract (verifier's independent source audit).
    facts = verifier.lean_source_facts()
    assert facts["exists"] is True
    assert facts["declared"] == list(verifier.LEAN_THEOREMS)
    assert facts["declared_order"] == list(verifier.LEAN_THEOREMS)
    assert len(facts["declared"]) == 5
    assert facts["order_ok"] is True
    assert facts["forbidden"] == []
    assert facts["missing_declared"] == []
    assert facts["missing_statement_tokens"] == []
    assert facts["witness_declared"] == list(verifier.LEAN_WITNESS_THEOREMS)
    assert facts["missing_witnesses"] == []
    assert facts["missing_witness_tokens"] == []
    assert facts["missing_definitions"] == []
    assert facts["theorem_forbidden"] == []
    assert verifier.LEAN_STATEMENT_TOKENS == check_stage1.LEAN_STATEMENT_TOKENS
    assert verifier.LEAN_WITNESS_TOKENS == check_stage1.LEAN_WITNESS_TOKENS
    assert verifier.LEAN_WITNESS_THEOREMS == check_stage1.LEAN_WITNESS_THEOREMS
    assert verifier.LEAN_THEOREMS == list(check_stage1.LEAN_THEOREMS)

    # Raw/summary mutations are rejected semantically (hash_check=False).
    raw_copy = json.loads(json.dumps(raw))
    raw_copy["cross_family"]["family_A_role_catalyzed_generations"]["path_intact_min_events"] = 4
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    raw_copy["generational_organization"]["scale"]["exact_n6_L6_check"]["min_events"] = 7
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    raw_copy["adaptive_topology_organization"]["intact"]["optimal"]["min_events"] = 5
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    raw_copy["adaptive_topology_organization"]["equal_cost_control"]["retained_total_min"] = 6
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    raw_copy["resource_condensation"]["by_graph"]["path"]["all_reachable_goal_damage_recovery"]["total_cases"] = 559
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    raw_copy["resource_condensation"]["by_graph"]["path"]["all_reachable_goal_damage_recovery"]["example_gt1_witnesses"][0]["min_repair_events"] = 2
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    raw_copy["generational_organization"]["by_graph"]["path"]["recovery"] = []
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    raw_copy["cross_family"]["condensation_cost_model_boundary"]["classification"] = "independent_mechanism"
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    raw_copy["cross_family"]["condensation_cost_model_boundary"]["per_graph"]["path"]["organization_profile_rows"][1]["extra_events"] = 2
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    raw_copy["cross_family"]["shared_principles"] = [
        p.replace("Selected-witness adaptive recovery is NOT one-step", "selected-witness adaptive recovery recovers in one step")
        for p in raw_copy["cross_family"]["shared_principles"]
    ]
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    del raw_copy["adaptive_topology_organization"]["scale"]["checks_total"]
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    raw_copy["generational_organization"]["star_role_scaffold_adjacency_witness"][
        "role_adjacent_newly_catalyzed_scaffold"
    ] = False
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    raw_copy["generational_organization"]["star_role_scaffold_adjacency_witness"][
        "star_max_simple_path_vertices"
    ] = 4
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    raw_copy["generational_organization"]["intact_no_catalyze_grid"]["min_events"] = 6
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    raw_copy["resource_condensation"]["organize_allowed_old_states"] = [0, 2]
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    raw_copy["adaptive_topology_organization"]["site_local_node_colour_encoding"][
        "state_action_verification"
    ]["discrepancies"] = 1
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    raw_copy["adaptive_topology_organization"]["all_reachable_goal_damage_recovery"][
        "cost3_cases"
    ] = 59
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    raw_copy["adaptive_topology_organization"]["potential_interaction_structure"] = (
        "emergent_links"
    )
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    raw_copy = json.loads(json.dumps(raw))
    raw_copy["cross_family"]["recovery_boundary_comparison"][
        "family_C_adaptive_topology_n4"
    ]["summary"]["unrecoverable_cases"] = 37
    assert verifier.validate(raw_copy, results, DATA, hash_check=False) != []

    bad_results = json.loads(json.dumps(results))
    bad_results["summary"]["generational_organization"]["scale"]["checks_total"] = 18
    assert verifier.validate(raw, bad_results, DATA, hash_check=False) != []

    bad_results = json.loads(json.dumps(results))
    bad_results["summary"]["adaptive_topology_organization"]["intact_min_events"] = 5
    assert verifier.validate(raw, bad_results, DATA, hash_check=False) != []

    bad_results = json.loads(json.dumps(results))
    bad_results["summary"]["cross_family"]["recovery_boundary"]["family_B_path6"]["total_cases"] = 559
    assert verifier.validate(raw, bad_results, DATA, hash_check=False) != []

    bad_results = json.loads(json.dumps(results))
    bad_results["summary"]["cross_family"]["condensation_cost_model_boundary"]["classification"] = "independent"
    assert verifier.validate(raw, bad_results, DATA, hash_check=False) != []

    bad_results = json.loads(json.dumps(results))
    bad_results["summary"]["lean_theorems"] = ["bogus_theorem"]
    assert verifier.validate(raw, bad_results, DATA, hash_check=False) != []

    bad_results = json.loads(json.dumps(results))
    bad_results["summary"]["adaptive_topology_organization"][
        "all_reachable_goal_damage_recovery"
    ]["total_cases"] = 295
    assert verifier.validate(raw, bad_results, DATA, hash_check=False) != []

    bad_results = json.loads(json.dumps(results))
    bad_results["summary"]["cross_family"]["family_C_invariants"][
        "site_local_richer_node_colour_encoding_equivalent"
    ] = False
    assert verifier.validate(raw, bad_results, DATA, hash_check=False) != []

    # Raw/file hash mismatch is rejected by the hash check.
    bad_results = json.loads(json.dumps(results))
    bad_results["data_files"]["raw.json"] = "0" * 64
    assert verifier.validate(raw, bad_results, DATA, hash_check=True) != []
    assert results["data_files"]["raw.json"] == EXPECTED_RAW_SHA256


def test_visualization_accessibility_and_semantics():
    raw = _raw()
    check = visualize.check(DATA / "raw.json", VIZ)
    assert check["ok"] is True
    assert check["errors"] == []
    assert check["checked_svg_count"] == 3
    meta = json.loads((VIZ / "metadata.json").read_text())
    assert meta["schema"] == "autonomous_dialectic_stage1_visual_metadata_v1"
    assert meta["svg_count"] == 3
    assert meta["raw_sha256"] == EXPECTED_RAW_SHA256
    assert meta["checksums"]["raw.json"] == EXPECTED_RAW_SHA256
    sections = meta["semantic_values"]
    assert sections["generational_organization"] == raw["generational_organization"]
    assert sections["resource_condensation"] == raw["resource_condensation"]
    assert sections["adaptive_topology_organization"] == raw["adaptive_topology_organization"]
    assert sections["cross_family"] == raw["cross_family"]
    gen_kv = meta["key_values"]["generational_organization"]
    con_kv = meta["key_values"]["resource_condensation"]
    ada_kv = meta["key_values"]["adaptive_topology_organization"]
    cross_kv = meta["key_values"]["cross_family"]
    gen = raw["generational_organization"]
    con = raw["resource_condensation"]
    ada = raw["adaptive_topology_organization"]
    cross = raw["cross_family"]
    assert gen_kv["path_intact_min_events"] == 5
    assert con_kv["path_intact_min_events"] == 6
    assert ada_kv["n"] == 4
    assert ada_kv["intact_min_events"] == 6
    assert ada_kv["removed_total_min"] == 8
    assert ada_kv["scale_checks"] == 4
    assert ada_kv["scale_min_events_formula"] == "2*(n-1)"
    assert ada_kv["potential_interaction_structure"] == "all_pairs_complete_supplied"
    assert ada_kv["site_local_node_colour_encoding"] == ada["site_local_node_colour_encoding"]
    assert ada_kv["all_reachable_goal_damage_recovery"] == ada[
        "all_reachable_goal_damage_recovery"
    ]
    assert ada_kv["emergent_active_links"] == ada["emergent_active_links"]
    assert cross_kv["family_C_all_reachable_goal_damage_recovery"] == cross[
        "family_C_adaptive_topology_network"
    ]["all_reachable_goal_damage_recovery"]
    assert cross_kv["family_C_potential_interaction_structure"] == (
        "all_pairs_complete_supplied"
    )
    assert cross_kv["family_C_emergent_active_links"] == cross[
        "family_C_adaptive_topology_network"
    ]["emergent_active_links"]
    assert cross_kv["family_C_separate_edge_register_sites_intrinsically_necessary"] is False
    assert cross_kv["family_C_site_local_richer_node_colour_encoding_equivalent"] is True
    assert cross_kv["recovery_boundary_comparison"] == cross["recovery_boundary_comparison"]
    assert gen_kv["star_role_scaffold_adjacency_witness"] == gen["star_role_scaffold_adjacency_witness"]
    assert gen_kv["star_max_simple_path_vertices"] == 3
    assert gen_kv["star_alternating_chain_length3"] == [1, 0, 3]
    assert gen_kv["star_alternating_chain_length4"] is None
    assert gen_kv["intact_no_catalyze_grid"] == gen["intact_no_catalyze_grid"]
    assert gen_kv["grid_no_catalyze_min_events"] == 5
    assert gen_kv["path_equal_cost_control"] == gen["by_graph"]["path"]["equal_cost_control"]
    assert con_kv["organize_allowed_old_states"] == [0, 1, 2]
    assert con_kv["rule_summary"] == con["rule_summary"]
    assert con_kv["path_equal_cost_control"] == con["by_graph"]["path"]["equal_cost_control"]
    assert cross_kv["equal_cost_control"] == cross["equal_cost_control"]
    assert cross_kv["condensation_projection_classification"] == "cost_model_boundary_delayed_projection"
    assert cross_kv["condensation_projection_extra_cost"] == 1
    assert cross_kv["condensation_projection_all_graphs_match_no_catalyze"] is True
    assert cross_kv["condensation_projection_all_nonempty_extra_one"] is True
    assert cross_kv["family_B_path_all_reachable_recovery"] == {
        k: v for k, v in con["by_graph"]["path"]["all_reachable_goal_damage_recovery"].items()
        if k not in ("alphabet_size", "example_limit")
    }
    assert cross_kv["family_A_path_all_reachable_recovery"] == {
        k: v for k, v in gen["by_graph"]["path"]["all_reachable_goal_damage_recovery"].items()
        if k not in ("alphabet_size", "example_limit")
    }
    assert meta["raw_sha256"] == hashlib.sha256((DATA / "raw.json").read_bytes()).hexdigest()

    expected_svgs = {
        "generational_growth.svg",
        "family_comparison.svg",
        "rule_scale_boundaries.svg",
    }
    assert {p.name for p in VIZ.glob("*.svg")} == expected_svgs
    for name in sorted(expected_svgs):
        text = (VIZ / name).read_text()
        assert 'role="img"' in text
        assert "<title>" in text and "<desc>" in text
        assert "aria-label=" in text
        root = ET.fromstring(text.encode("utf-8"))
        assert root.tag.rsplit("}", 1)[-1] == "svg"
        assert root.attrib.get("role") == "img"
        assert root.attrib.get("aria-label", "").strip()
        titles = [el for el in root if el.tag.rsplit("}", 1)[-1] == "title"]
        descs = [el for el in root if el.tag.rsplit("}", 1)[-1] == "desc"]
        assert titles and "".join(titles[0].itertext()).strip()
        assert descs and "".join(descs[0].itertext()).strip()


def test_auditor_rework_new_fields():
    raw = _raw()
    results = _results()
    gen = raw["generational_organization"]
    con = raw["resource_condensation"]
    cross = raw["cross_family"]

    # Direct build_study() calls (no alias/monkeypatch) and exact aggregation.
    assert raw["generational_organization"] == generational_organization.build_study()
    assert raw["resource_condensation"] == resource_condensation.build_study()
    assert raw["adaptive_topology_organization"] == adaptive_topology_organization.build_study()
    assert raw["cross_family"] == cross_family.build_study()

    # --- star6 role-scaffold adjacency witness and 4-vertex path obstruction ---
    sw = gen["star_role_scaffold_adjacency_witness"]
    assert sw == generational_organization.star_role_scaffold_adjacency_witness()
    assert sw["word"] == ["nucleate_0", "grow_1", "disrupt_0", "role_0", "catalyze_3"]
    assert sw["valid_word"] is True
    assert sw["all_events_enabled"] is True
    assert sw["final_state"] == [3, 2, 1, 2, 0, 0]
    assert sw["final_counts"] == {"raw": 1, "scaffold": 2, "role": 1, "vacant": 2}
    assert sw["role_sites"] == [0]
    assert sw["scaffold_sites"] == [1, 3]
    assert sw["newly_catalyzed_scaffold_sites"] == [3]
    assert sw["role_scaffold_adjacency"] == {"0": [1, 3]}
    assert sw["role_scaffold_adjacent"] is True
    assert sw["role_adjacent_newly_catalyzed_scaffold"] is True
    assert sw["alternating_chain_length3"] == [1, 0, 3]
    assert sw["alternating_chain_length4"] is None
    assert sw["alternating_goal_reached"] is False
    assert sw["star_max_simple_path_vertices"] == 3
    assert sw["star_has_4_vertex_simple_path"] is False
    assert [step["event"] for step in sw["steps"]] == [None, *sw["word"]]
    assert sw["steps"][-1]["state"] == [3, 2, 1, 2, 0, 0]
    assert sw["lesson"].strip()
    star_world = generational_organization.build_world(
        "star", tuple(gen["by_graph"]["star"]["initial"])
    )
    star_state = star_world.initial
    for act in sw["word"]:
        star_state = generational_organization.apply_event(star_world, star_state, act)
        assert star_state is not None
    assert list(star_state) == sw["final_state"]

    # --- grid2x3 no-catalyze control ---
    gg = gen["intact_no_catalyze_grid"]
    assert gg == generational_organization.grid_no_catalyze_control()
    assert gg["allow_catalyze"] is False
    assert gg["goal_reachable"] is True
    assert gg["min_events"] == 5
    assert gg["witness"] == ["nucleate_1", "grow_0", "grow_3", "role_2", "role_4"]
    assert gg["catalyze_events_in_witness"] == 0
    assert gg["events_all_enabled"] is True
    assert gg["final_state"] == [2, 2, 3, 2, 3, 0]
    assert gg["final_counts"] == {"raw": 0, "scaffold": 3, "role": 2, "vacant": 1}
    assert gg["final_alternating_chain"] == [2, 1, 4, 3]
    assert gg["final_goal"] is True
    assert gg["final_adjacency_without_catalysis"] is True
    assert gg["lesson"].strip()
    assert gen["rule_summary"] == GEN_RULE_SUMMARY

    # --- generational equal-cost controls ---
    for graph in ("path", "cycle", "grid2x3"):
        ec = gen["by_graph"][graph]["equal_cost_control"]
        assert ec["equal_prefix_cost"] is True
        assert ec["idle_site"] == 5 and ec["idle_site_initial_vacant"] is True
        assert ec["retained_post_goal_min"] == 4
        assert ec["removed_post_goal_min"] == 5
        assert ec["retained_total_min"] == 6
        assert ec["removed_total_min"] == 7
        assert ec["matched_equal_prefix_budget"] == 6
        assert ec["goal_success_at_matched_budget"] == {"retained": True, "removed": False}
        assert ec["noop_total_min"] == 7
        assert ec["noop_equals_removed_total"] is True
        assert ec["retained"]["idle_disrupt_noop"] is True
        assert ec["retained"]["all_events_enabled"] is True
        assert ec["removed"]["post_equals_initial"] is True
        assert ec["removed"]["all_events_enabled"] is True
        assert ec["noop_initial_control"]["post_equals_initial"] is True
        assert ec["noop_initial_control"]["all_events_enabled"] is True
        assert ec["lesson"].strip()
    gen_path_ec = gen["by_graph"]["path"]["equal_cost_control"]
    assert gen_path_ec["retained"]["prefix"] == ["nucleate_1", "disrupt_5"]
    assert gen_path_ec["removed"]["prefix"] == ["nucleate_1", "disrupt_1"]
    assert gen_path_ec["noop_initial_control"]["prefix"] == ["disrupt_5", "disrupt_5"]
    assert gen_path_ec["retained"]["post_state"] == [1, 2, 1, 0, 0, 0]
    assert gen_path_ec["removed"]["post_state"] == [1, 0, 1, 0, 0, 0]
    star_ec = gen["by_graph"]["star"]["equal_cost_control"]
    assert star_ec["retained_post_goal_min"] is None
    assert star_ec["removed_post_goal_min"] is None
    assert star_ec["retained_total_min"] is None
    assert star_ec["removed_total_min"] is None
    assert star_ec["matched_equal_prefix_budget"] is None
    assert star_ec["noop_total_min"] is None
    assert star_ec["noop_equals_removed_total"] is True
    assert star_ec["goal_success_at_matched_budget"] == {"retained": False, "removed": False}
    assert star_ec["retained"]["idle_disrupt_noop"] is True
    assert star_ec["removed"]["post_equals_initial"] is True
    assert star_ec["lesson"].strip()

    # --- condensation organize-on-raw list, rule word and witness ---
    assert con["organize_allowed_old_states"] == [0, 1, 2]
    assert con["rule_summary"] == CON_RULE_SUMMARY
    path_world = resource_condensation.build_world(
        "path", tuple(con["by_graph"]["path"]["initial"])
    )
    cstate = path_world.initial
    organize_old_states = []
    for act in ("gather_1", "condense_1", "organize_0"):
        if act.startswith("organize_"):
            organize_old_states.append(cstate[int(act.rsplit("_", 1)[1])])
        cstate = resource_condensation.apply_event(path_world, cstate, act)
        assert cstate is not None
    assert organize_old_states == [1]
    assert list(cstate) == [4, 3, 1, 0, 0, 0]
    org = verifier.organize_raw_facts()
    assert org["allowed_old_states"] == [0, 1, 2]
    assert org["witness_word"] == ["gather_1", "condense_1", "organize_0"]
    assert org["witness_old_states_at_organize"] == [1]
    assert org["witness_enabled"] is True
    assert org["witness_final_state"] == [4, 3, 1, 0, 0, 0]
    assert org["witness_enabled_if_raw_forbidden"] is False
    assert org["scale_rows_total"] == 189
    assert org["scale_rows_using_organize_on_raw"] == 141

    # --- condensation equal-cost controls (all four graphs) ---
    for graph in ("path", "cycle", "star", "grid2x3"):
        ec = con["by_graph"][graph]["equal_cost_control"]
        assert ec["equal_prefix_cost"] is True
        assert ec["idle_site"] == 5 and ec["idle_site_initial_vacant"] is True
        assert ec["retained_post_goal_min"] == 4
        assert ec["removed_post_goal_min"] == 6
        assert ec["retained_total_min"] == 7
        assert ec["removed_total_min"] == 9
        assert ec["matched_equal_prefix_budget"] == 7
        assert ec["goal_success_at_matched_budget"] == {"retained": True, "removed": False}
        assert ec["noop_total_min"] == 9
        assert ec["noop_equals_removed_total"] is True
        assert ec["retained"]["idle_disrupt_noop"] is True
        assert ec["retained"]["all_events_enabled"] is True
        assert ec["removed"]["post_equals_initial"] is True
        assert ec["noop_initial_control"]["post_equals_initial"] is True
        assert ec["lesson"].strip()
    con_path_ec = con["by_graph"]["path"]["equal_cost_control"]
    assert con_path_ec["retained"]["prefix"] == ["gather_1", "condense_1", "disrupt_5"]
    assert con_path_ec["removed"]["prefix"] == ["gather_1", "condense_1", "disrupt_1"]
    assert con_path_ec["noop_initial_control"]["prefix"] == [
        "disrupt_5", "disrupt_5", "disrupt_5"
    ]

    # --- cross-family equal-cost synthesis (A, B, C) ---
    cec = cross["equal_cost_control"]
    assert cec["idle_site"] == 5
    assert cec["lesson"].strip()
    ca = cec["family_A_role_catalyzed_generations"]
    assert ca["prefix_cost"] == 2
    assert ca["retained_prefix"] == ["nucleate_1", "disrupt_5"]
    assert ca["removed_prefix"] == ["nucleate_1", "disrupt_1"]
    assert ca["retained_post_goal_min"] == 4
    assert ca["removed_post_goal_min"] == 5
    assert ca["retained_total_min"] == 6
    assert ca["removed_total_min"] == 7
    assert ca["matched_equal_prefix_budget"] == 6
    assert ca["retained_goal_success_at_matched_budget"] is True
    assert ca["removed_goal_success_at_matched_budget"] is False
    assert ca["noop_total_min"] == 7
    assert ca["noop_equals_removed_total"] is True
    assert ca["path_cycle_grid_consistent"] is True
    assert ca["star_matched_equal_prefix_budget"] is None
    assert ca["star_note"].strip()
    assert set(ca["per_graph"]) == {"path", "cycle", "star", "grid2x3"}
    assert ca["per_graph"]["path"]["retained_total_min"] == 6
    assert ca["per_graph"]["star"]["matched_equal_prefix_budget"] is None
    cb = cec["family_B_resource_condensation"]
    assert cb["prefix_cost"] == 3
    assert cb["retained_prefix"] == ["gather_1", "condense_1", "disrupt_5"]
    assert cb["removed_prefix"] == ["gather_1", "condense_1", "disrupt_1"]
    assert cb["retained_post_goal_min"] == 4
    assert cb["removed_post_goal_min"] == 6
    assert cb["retained_total_min"] == 7
    assert cb["removed_total_min"] == 9
    assert cb["matched_equal_prefix_budget"] == 7
    assert cb["retained_goal_success_at_matched_budget"] is True
    assert cb["removed_goal_success_at_matched_budget"] is False
    assert cb["noop_total_min"] == 9
    assert cb["noop_equals_removed_total"] is True
    assert cb["all_four_graphs_consistent"] is True
    assert set(cb["per_graph"]) == {"path", "cycle", "star", "grid2x3"}
    cc = cec["family_C_adaptive_topology_network"]
    assert cc["prefix_cost"] == 2
    assert cc["retained_prefix"] == ["bond_01", "disrupt_edge_23"]
    assert cc["removed_prefix"] == ["bond_01", "disrupt_edge_01"]
    assert cc["noop_prefix"] == ["disrupt_edge_23", "disrupt_edge_23"]
    assert cc["retained_post_goal_min"] == 5
    assert cc["removed_post_goal_min"] == 6
    assert cc["retained_total_min"] == 7
    assert cc["removed_total_min"] == 8
    assert cc["matched_equal_prefix_budget"] == 7
    assert cc["retained_goal_success_at_matched_budget"] is True
    assert cc["removed_goal_success_at_matched_budget"] is False
    assert cc["noop_total_min"] == 8
    assert cc["noop_equals_removed_total"] is True
    assert set(cc["per_graph"]) == {"n4"}
    assert cc["per_graph"]["n4"]["retained_total_min"] == 7
    assert cc["note"].strip()

    # --- exact new raw hash and results summary new fields ---
    assert hashlib.sha256((DATA / "raw.json").read_bytes()).hexdigest() == EXPECTED_RAW_SHA256
    assert results["data_files"]["raw.json"] == EXPECTED_RAW_SHA256
    summary = results["summary"]
    assert summary["generational_organization"]["star_role_scaffold_adjacency_witness"] == sw
    assert summary["generational_organization"]["intact_no_catalyze_grid"] == gg
    assert summary["resource_condensation"]["rule_summary"] == con["rule_summary"]
    assert summary["resource_condensation"]["organize_allowed_old_states"] == [0, 1, 2]
    assert summary["cross_family"]["equal_cost_control"] == cec
    assert summary["adaptive_topology_organization"]["equal_cost_control"]["retained_total_min"] == 7
    assert summary["cross_family"]["recovery_boundary"]["family_B_path6"]["total_cases"] == 560


def test_auditor_rework3_representation_recovery_and_lean_contract():
    raw = _raw()
    results = _results()
    ada = raw["adaptive_topology_organization"]
    cross = raw["cross_family"]
    fc = cross["family_C_adaptive_topology_network"]

    # Direct build calls (no aliases or monkeypatching).
    assert ada == adaptive_topology_organization.build_study()
    assert cross == cross_family.build_study()
    assert adaptive_topology_organization.site_local_node_colour_encoding(4) == ada[
        "site_local_node_colour_encoding"
    ]
    assert adaptive_topology_organization.all_reachable_goal_damage_recovery(4) == ada[
        "all_reachable_goal_damage_recovery"
    ]

    # Representation: site-local richer node colours, exact exhaustive semantics.
    enc = ada["site_local_node_colour_encoding"]
    assert enc["site_layout"]["site_alphabet_sizes"] == {
        "0": 2, "1": 4, "2": 8, "3": 16
    }
    assert enc["site_layout"]["encoded_state_space_size"] == 1024
    assert enc["site_layout"]["state_space_bits"] == 10
    assert enc["actions"]["count"] == 22
    assert enc["actions"]["counts_by_kind"] == {
        "bond": 6, "activate": 6, "disrupt_edge": 6, "disrupt_node": 4
    }
    assert enc["actions"]["names"] == sorted(enc["actions"]["names"])
    assert enc["actions"]["action_names_match_original"] is True
    sav = enc["state_action_verification"]
    assert sav["states_checked"] == 1024
    assert sav["actions_checked"] == 22
    assert sav["total_state_action_pairs"] == 1024 * 22 == 22528
    assert sav["enabled_pairs"] == 12544
    assert sav["disabled_pairs"] == 9984
    assert sav["enabled_discrepancies"] == 0
    assert sav["disabled_discrepancies"] == 0
    assert sav["transition_discrepancies"] == 0
    assert sav["discrepancies"] == 0
    assert sav["changed_node_colours_histogram"] == {"0": 5888, "1": 6656}
    assert sav["max_changed_node_colours"] == 1
    assert sav["max_changed_node_colours_le_1"] is True
    assert sav["bijection_verified"] is True
    assert sav["goal_predicate_discrepancies"] == 0
    assert sav["enabled_semantics_preserved"] is True
    assert sav["transition_semantics_preserved"] is True
    assert sav["enabled_pairs_per_action"]["bond_01"] == 128
    assert sav["enabled_pairs_per_action"]["activate_01"] == 256
    assert sav["enabled_pairs_per_action"]["disrupt_node_0"] == 1024
    assert enc["goal_equivalence"]["original_intact_min_events"] == 6
    assert enc["goal_equivalence"]["encoded_intact_min_events"] == 6
    assert enc["goal_equivalence"]["encoded_intact_witness_matches_original"] is True
    assert enc["goal_equivalence"]["encoded_intact_witness"] == [
        "bond_01", "activate_01", "bond_12", "activate_12", "bond_23", "activate_23"
    ]
    assert enc["separate_edge_register_sites_intrinsically_necessary"] is False
    assert enc["site_local_richer_node_colour_encoding_equivalent"] is True
    assert "refuted" in enc["refuted_claim"]
    assert "no colour update on nodes alone reproduces activation enablement" in enc[
        "refuted_claim"
    ]
    assert "NOT intrinsically necessary" in enc["claim"]
    assert fc["site_local_node_colour_encoding"] == enc
    assert fc["representation_claim"] == enc["claim"]
    assert fc["representation_refuted_claim"] == enc["refuted_claim"]
    assert fc["separate_edge_register_sites_intrinsically_necessary"] is False
    assert fc["site_local_richer_node_colour_encoding_equivalent"] is True

    # Supplied all-pairs potential interaction index vs emergent active links.
    assert ada["potential_interaction_structure"] == "all_pairs_complete_supplied"
    assert fc["potential_interaction_structure"] == "all_pairs_complete_supplied"
    assert ada["emergent_active_links"]["emergent"] is True
    assert ada["emergent_active_links"]["initial_active_links"] == []
    assert fc["emergent_active_links"] == ada["emergent_active_links"]
    assert "all-pairs complete potential interaction index" in ada[
        "potential_interaction_structure_lesson"
    ]
    assert "supplied specialization, not emergent" in ada[
        "potential_interaction_structure_lesson"
    ]
    assert "active links/topology are emergent" in ada[
        "potential_interaction_structure_lesson"
    ]
    assert "no activate event is enabled" in ada["causal_accessibility"]["lesson"]
    assert verifier._text_claim_errors(raw, "raw") == []
    assert verifier._text_claim_errors(results, "results") == []
    assert not any(
        "no supplied active topology" in s
        for _, s in verifier._iter_text_fields(raw, "raw")
    )

    # Adaptive all-reachable goal damage recovery boundary.
    rec = ada["all_reachable_goal_damage_recovery"]
    assert rec["alphabet_size"] == 2
    assert rec["active_structure_values"] == [1]
    assert rec["reachable_states_from_initial"] == 1024
    assert rec["full_state_space_size"] == 1024
    assert rec["reachable_goal_states"] == 38
    assert rec["full_state_space_goal_states"] == 38
    assert rec["total_cases"] == 296
    assert rec["cost_histogram"] == {
        "0": 84, "1": 96, "2": 18, "3": 60, "unrecoverable": 38
    }
    assert rec["cost0_cases"] == 84
    assert rec["cost1_cases"] == 96
    assert rec["cost2_cases"] == 18
    assert rec["cost3_cases"] == 60
    assert rec["recoverable_cases"] == 258
    assert rec["more_than_1_cases"] == 78
    assert rec["unrecoverable_cases"] == 38
    assert rec["irrecoverable_node_0_disruptions"] == 38
    assert rec["irrecoverable_by_site"] == {"node_0": 38}
    assert rec["all_unrecoverable_are_node_0_disruptions"] is True
    assert rec["max_repair_cost"] == 3
    assert rec["all_recover_in_1"] is False
    assert rec["events_writing_node_0"] == ["disrupt_node_0"]
    assert rec["activate_events_writing_node_0"] == []
    assert rec["node0_activation_exhaustive_witnesses"] == []
    assert rec["node0_irrecoverability_exhaustive_check_passed"] is True
    assert rec["cost_counts_by_site"] == {
        "node_0": {"unrecoverable": 38},
        "node_1": {"1": 24, "2": 14},
        "node_2": {"1": 34, "2": 4},
        "node_3": {"1": 38},
        "edge_01": {"0": 14, "3": 10},
        "edge_02": {"0": 14, "3": 10},
        "edge_03": {"0": 14, "3": 10},
        "edge_12": {"0": 14, "3": 10},
        "edge_13": {"0": 14, "3": 10},
        "edge_23": {"0": 14, "3": 10},
    }
    assert rec["goal_edge_count_distribution"] == {
        "3": 16, "4": 15, "5": 6, "6": 1
    }
    combo = rec["combinatorial_cross_check"]
    assert combo["connected_spanning_edge_subsets_of_K4_by_edge_count"] == {
        "3": 16, "4": 15, "5": 6, "6": 1
    }
    assert combo["expected_goal_states"] == 16 + 15 + 6 + 1 == 38
    assert combo["expected_total_cases"] == 296
    assert combo["matches_reachable_goal_states"] is True
    assert combo["matches_total_cases"] is True
    fwd = rec["forward_bfs_independent_check"]
    assert fwd["recoverable_cases_checked"] == 258
    assert fwd["unrecoverable_cases_checked"] == 38
    assert fwd["distance_discrepancies"] == 0
    assert fwd["reachability_discrepancies"] == 0
    assert fwd["mismatch_examples"] == []
    assert fwd["passed"] is True
    assert rec["example_gt1_witnesses"][0] == {
        "goal_state": [1, 1, 1, 1, 0, 0, 1, 0, 1, 1],
        "disrupted_site": 6,
        "disrupted_site_label": "edge_03",
        "damage_event": "disrupt_edge_03",
        "damaged_state": [1, 1, 1, 1, 0, 0, 0, 0, 1, 1],
        "min_repair_events": 3,
        "repair_witness": ["disrupt_node_1", "bond_01", "activate_01"],
        "repair_witness_reaches_goal": True,
    }
    assert all(
        ex["repair_witness_reaches_goal"] is True
        and ex["min_repair_events"] > 1
        for ex in rec["example_gt1_witnesses"]
    )
    assert all(
        ex["disrupted_site_label"] == "node_0"
        and ex["min_repair_events"] is None
        and ex["repair_witness"] is None
        and ex["reverse_bfs_reachable"] is False
        and ex["forward_bfs_reachable"] is False
        for ex in rec["irrecoverable_examples"]
    )
    assert fc["all_reachable_goal_damage_recovery"] == (
        verifier._adaptive_recovery_compact_from_raw(rec, compact_seven=True)
    )
    assert fc["all_reachable_goal_damage_recovery"]["all_reachable_seven_site_goal_profiles"] == verifier._compact_seven_section(
        ada["all_reachable_seven_site_goal_profiles"]
    )

    # Cross-family A/B/C recovery boundary comparison and shared qualification.
    rbc = cross["recovery_boundary_comparison"]
    assert set(rbc) == {
        "family_A_role_catalyzed_generations",
        "family_B_resource_condensation",
        "family_C_adaptive_topology_n4",
        "shared_principle_qualification",
        "verification_method",
        "refuted_prior_interpretations",
    }
    ra = rbc["family_A_role_catalyzed_generations"]
    assert ra["all_recover_in_1"] is True
    assert {g: ra["by_graph"][g]["total_cases"] for g in ("path", "cycle", "grid2x3", "star")} == {
        "path": 137, "cycle": 240, "grid2x3": 294, "star": 0
    }
    assert ra["by_graph"]["path"]["max_repair_cost"] == 1
    assert ra["by_graph"]["star"]["all_recover_in_1"] is None
    rb = rbc["family_B_resource_condensation"]
    assert rb["path6_total_cases"] == 560
    assert rb["path6_cost1_cases"] == 387
    assert rb["path6_more_than_1_cases"] == 53
    assert rb["path6_max_repair_cost"] == 3
    assert rb["by_graph"]["star"]["total_cases"] == 610
    assert rb["by_graph"]["star"]["more_than_1_cases"] == 114
    rc = rbc["family_C_adaptive_topology_n4"]["summary"]
    assert rc == fc["all_reachable_goal_damage_recovery"]
    assert rc["total_cases"] == 296 and rc["unrecoverable_cases"] == 38
    assert "296 cases {0:84, 1:96, 2:18, 3:60, unrecoverable:38}" in rbc[
        "shared_principle_qualification"
    ]
    assert "No exhaustive independent forward-BFS across all families is claimed" in rbc[
        "shared_principle_qualification"
    ]
    assert "prior claim that selected adaptive recovery is one-step is refuted" in rbc[
        "shared_principle_qualification"
    ]
    assert "10 have strictly worse sorted recovery profiles" in rbc[
        "shared_principle_qualification"
    ]
    assert "prior claim that exhaustive recovery is not harsher than the selected witness at the per-goal level is refuted" in rbc[
        "shared_principle_qualification"
    ]

    # Results summary independently recomputed fields equal validated raw values.
    summary = results["summary"]
    sa = summary["adaptive_topology_organization"]
    assert sa["site_local_node_colour_encoding"] == enc
    assert sa["all_reachable_goal_damage_recovery"] == (
        verifier._adaptive_recovery_compact_from_raw(rec, compact_seven=False)
    )
    assert sa["all_reachable_goal_damage_recovery"]["all_reachable_seven_site_goal_profiles"] == ada[
        "all_reachable_seven_site_goal_profiles"
    ]
    assert sa["potential_interaction_structure"] == ada[
        "potential_interaction_structure"
    ]
    assert sa["potential_interaction_structure_lesson"] == ada[
        "potential_interaction_structure_lesson"
    ]
    assert sa["emergent_active_links"] == ada["emergent_active_links"]
    cfc_summary = summary["cross_family"]["family_C_invariants"]
    assert set(cfc_summary) == set(verifier.CROSS_FC_SUMMARY_KEYS)
    for k in verifier.CROSS_FC_SUMMARY_KEYS:
        assert cfc_summary[k] == fc[k]
    srb = summary["cross_family"]["recovery_boundary"]
    assert srb["family_C_adaptive_topology_n4"] == fc[
        "all_reachable_goal_damage_recovery"
    ]
    assert srb["recovery_boundary_comparison"] == rbc

    # Lean record, admissible-theorem tokens, and nonvacuity witnesses.
    assert summary["lean_theorems"] == list(verifier.LEAN_THEOREMS)
    assert summary["lean_theorems"] == list(check_stage1.LEAN_THEOREMS)
    source = (HERE / "AutonomousDialecticStage1.lean").read_text()
    cond_stmt = verifier._lean_theorem_statement_slice(
        source, "condensation_priming_lower_bound"
    )
    assert "CondAdmissible e" in cond_stmt
    assert "∀ e ∈ word, CondAdmissible e" in cond_stmt
    assert "hstep" not in cond_stmt
    assert "primed : Q → Bool" not in cond_stmt
    ada_stmt = verifier._lean_theorem_statement_slice(
        source, "adaptive_topology_spanning_lower_bound"
    )
    assert "nodeActive edgeActive : Fin nsites → Q → Bool" in ada_stmt
    assert "activeSitesIdx nodeActive x" in ada_stmt
    assert "hpredDisj" not in ada_stmt
    assert "nodeActive edgeActive : Q → Bool" not in ada_stmt
    for token in (
        "constantCatEvent_not_admissible",
        "cond_run_witness",
        "cond_admissible_witness",
        "condensation_witness_lower_bound",
        "ada_run_witness",
        "ada_hfinalEdges",
        "adaptive_witness_lower_bound",
    ):
        assert token in source
    facts = verifier.lean_source_facts()
    assert facts["missing_witnesses"] == []
    assert facts["missing_witness_tokens"] == []
    assert facts["missing_definitions"] == []
    assert facts["theorem_forbidden"] == []
    assert facts["forbidden"] == []
    assert facts["order_ok"] is True
    assert verifier.validate(raw, results, DATA, hash_check=True) == []


def test_auditor_rework4_scheduling_and_adaptive_witness_recovery():
    raw = _raw()
    results = _results()
    ada = raw["adaptive_topology_organization"]
    cross = raw["cross_family"]
    gen = raw["generational_organization"]

    # Independent-builder copies equal stored raw.
    assert ada == adaptive_topology_organization.build_study()
    assert gen == generational_organization.build_study()
    assert cross == cross_family.build_study()

    # Adaptive selected optimal-witness damage recovery: 7 active sites,
    # cost1=3, cost3=3, unrecoverable=1 (node 0), explicit repairs.
    sw = ada["selected_witness_damage_recovery"]
    assert set(sw) == verifier.ADAPTIVE_SELECTED_RECOVERY_KEYS
    assert sw["active_structure_site_count"] == 7
    assert sw["active_structure_sites"] == 7
    assert sw["node_sites"] == [0, 1, 2, 3]
    assert sw["edge_labels"] == ["01", "12", "23"]
    assert sw["edge_site_indices"] == [4, 7, 9]
    assert sw["cost0_cases"] == 0 and sw["cost1_cases"] == 3
    assert sw["cost2_cases"] == 0 and sw["cost3_cases"] == 3
    assert sw["unrecoverable_cases"] == 1
    assert sw["cost_histogram"] == {"1": 3, "3": 3, "unrecoverable": 1}
    assert sw["profile_signature"] == "cost1=3,cost3=3,unrecoverable=1"
    assert sw["node_0_irrecoverable"] is True
    assert sw["explicit_node_0_irrecoverable"] is True
    assert sw["irrecoverable_site_labels"] == ["node_0"]
    assert sw["irrecoverable_damage_events"] == ["disrupt_node_0"]
    assert sw["all_active_structure_sites_recover"] is False
    assert sw["all_active_structure_sites_recover_in_1"] is False
    assert sw["max_repair_cost"] == 3
    assert [r["site_label"] for r in sw["cost1_repairs"]] == [
        "node_1", "node_2", "node_3"
    ]
    assert [r["repair_witness"] for r in sw["cost1_repairs"]] == [
        ["activate_01"], ["activate_12"], ["activate_23"]
    ]
    assert [r["site_label"] for r in sw["cost3_repairs"]] == [
        "edge_01", "edge_12", "edge_23"
    ]
    assert [r["repair_witness"] for r in sw["cost3_repairs"]] == [
        ["disrupt_node_1", "bond_01", "activate_01"],
        ["disrupt_node_2", "bond_02", "activate_02"],
        ["disrupt_node_3", "bond_03", "activate_03"],
    ]
    assert sw["prior_interpretation_refuted"][
        "selected_witness_adaptive_recovery_is_one_step"
    ] is False
    assert sw["prior_interpretation_refuted"][
        "exhaustive_recovery_harsher_than_selected_witness"
    ] is True
    assert sw["prior_interpretation_refuted"][
        "exhaustive_recovery_not_harsher_claim_refuted"
    ] is True
    assert sw["prior_interpretation_refuted"][
        "exhaustive_per_goal_profiles_can_be_strictly_worse_than_selected_witness"
    ] is True
    world = adaptive_topology_organization.build_world(4)
    for case in sw["damage_cases"]:
        state = tuple(case["damaged_state"])
        if case["recoverable"]:
            for act in case["repair_witness"]:
                state = adaptive_topology_organization.apply_event(world, state, act)
                assert state is not None
            assert adaptive_topology_organization.goal(state, 4) is True
    assert sw["verification_method"]["cases_checked"] == 7
    assert sw["verification_method"][
        "exhaustive_forward_bfs_for_selected_profile"
    ] is True

    # Adaptive all-optimal-endpoint recovery: 6 states, 142 words, 3/3/1 each,
    # 0 deviations, selected endpoint index 0.
    ao = ada["all_optimal_goal_endpoints_recovery"]
    assert set(ao) == verifier.ADAPTIVE_ALL_OPTIMAL_KEYS
    assert ao["optimal_word_length"] == 6
    assert ao["total_optimal_endpoints"] == 6
    assert ao["distinct_optimal_endpoint_states"] == 6
    assert len(ao["endpoints"]) == 6
    assert ao["total_optimal_words"] == 142
    assert sum(ep["optimal_word_count"] for ep in ao["endpoints"]) == 142
    assert ao["endpoint_profiles_same"] is True
    assert ao["zero_profile_deviations"] is True
    assert ao["profile_deviations"] == 0
    assert ao["distinct_profile_signatures"] == ["cost1=3,cost3=3,unrecoverable=1"]
    assert ao["profile_histogram"] == {"cost1=3,cost3=3,unrecoverable=1": 6}
    assert ao["all_endpoints_have_3_cost1_3_cost3_1_irrecoverable"] is True
    assert ao["selected_witness_endpoint_in_optimal_endpoints"] is True
    assert ao["selected_witness_endpoint_index"] == 0
    for idx, ep in enumerate(ao["endpoints"]):
        assert set(ep) == verifier.ADAPTIVE_ALL_OPTIMAL_ENDPOINT_KEYS
        assert ep["endpoint_index"] == idx
        assert ep["active_structure_site_count"] == 7
        assert ep["profile_signature"] == "cost1=3,cost3=3,unrecoverable=1"
        assert (ep["cost1_cases"], ep["cost3_cases"], ep["unrecoverable_cases"]) == (3, 3, 1)
        assert ep["node_0_irrecoverable"] is True
        assert len(ep["site_profiles"]) == 7
    assert ao["verification_method"]["endpoints_checked"] == 6
    assert ao["verification_method"]["site_cases_checked"] == 42
    assert ao["verification_method"][
        "exhaustive_forward_bfs_for_optimal_endpoints"
    ] is True

    # Exhaustive adaptive all-reachable recovery histogram unchanged (296 cases).
    rec = ada["all_reachable_goal_damage_recovery"]
    assert rec["total_cases"] == 296
    assert rec["cost_histogram"] == {
        "0": 84, "1": 96, "2": 18, "3": 60, "unrecoverable": 38
    }
    assert rec["verification_method"]["exhaustive_forward_bfs_all_cases"] is True
    assert rec["verification_method"]["recoverable_cases_forward_bfs_checked"] == 258
    assert rec["verification_method"]["unrecoverable_cases_forward_bfs_checked"] == 38

    # Generational scheduling dependence: path 10/80, cycle 26/256,
    # star 0/1920, grid2x3 172/1040; 5 same-length all-scaffold dead ends.
    sched = gen["scheduling_dependence"]
    assert set(sched) == verifier.SCHEDULING_KEYS
    per = sched["per_topology"]
    assert per["path"]["total_enabled_disruption_free_words"] == 80
    assert per["path"]["goal_word_count"] == 10
    assert per["path"]["total_enabled_disruption_free_words"] - per["path"]["goal_word_count"] == 70
    assert per["cycle"]["total_enabled_disruption_free_words"] == 256
    assert per["cycle"]["goal_word_count"] == 26
    assert per["star"]["total_enabled_disruption_free_words"] == 1920
    assert per["star"]["goal_word_count"] == 0
    assert per["grid2x3"]["total_enabled_disruption_free_words"] == 1040
    assert per["grid2x3"]["goal_word_count"] == 172
    assert sched["path6_enabled_disruption_free_length5_total"] == 80
    assert sched["path6_goal_words_count"] == 10
    assert sched["path6_auditor_counts_match"] is True
    assert len(sched["path6_goal_words_all"]) == 10
    assert len(sched["path6_goal_endpoints_all"]) == 4
    dead = sched["all_scaffold_dead_end_witness"]
    assert dead["word"] == [
        "nucleate_1", "grow_0", "grow_2", "grow_3", "grow_4", "grow_5"
    ]
    assert dead["final_state"] == [2, 2, 2, 2, 2, 2]
    assert dead["final_all_scaffolds"] is True
    assert dead["enabled_non_disruption_actions"] == []
    assert dead["enabled_all_actions"] == [f"disrupt_{i}" for i in range(6)]
    assert dead["dead_end_history_count_same_length"] == 5
    assert len(dead["dead_end_words_same_length"]) == 5
    assert dead["no_further_non_disruption_action_enabled"] is True
    assert len(sched["schedule_dependence_examples"]) == 2
    ex0, ex1 = sched["schedule_dependence_examples"]
    assert ex0["kind"] == "same_budget_goal_vs_failing_word"
    assert ex0["goal_reached"] is True and ex0["failing_goal_reached"] is False
    assert ex0["failing_final_state"] == [2, 2, 2, 2, 2, 0]
    assert ex1["kind"] == "legal_growth_history_dead_end"
    assert ex1["enabled_non_disruption_actions"] == []
    assert ex1["final_state"] == [2, 2, 2, 2, 2, 2]
    assert sched["existence_vs_schedule_independence"] == {
        "existential_local_formation": True,
        "schedule_independent_organization": False,
        "schedule_independence_claim_refuted": True,
        "statement": sched["existence_vs_schedule_independence"]["statement"],
    }
    assert sched["carried_question_disposition"]["source"] == (
        "notes/autonomous_organization/discoveries.md:34-36"
    )
    assert sched["carried_question_disposition"]["status"] == (
        "dispositioned_boundary_schedule_dependence"
    )

    # Cross-family scheduling fields, carried-question disposition, counts.
    assert cross["scheduling_dependence"] == sched
    assert cross["scheduling_dependence_summary"]["per_topology"]["path"][
        "total_enabled_disruption_free_words"
    ] == 80
    assert list(cross["carried_question_dispositions"]) == [
        "notes/autonomous_organization/discoveries.md:34-36"
    ]
    assert cross["carried_question_dispositions"][
        "notes/autonomous_organization/discoveries.md:34-36"
    ] == sched["carried_question_disposition"]
    assert cross["scheduling_dependence"]["existence_vs_schedule_independence"][
        "existential_local_formation"
    ] is True
    assert cross["scheduling_dependence"]["existence_vs_schedule_independence"][
        "schedule_independent_organization"
    ] is False
    assert len(cross["shared_principles"]) == 12
    assert len(cross["counterexamples"]) == 11
    assert sorted(cross["tensions_resolved_scoped"]) == [
        "autonomous_vs_supplied",
        "cumulative_not_isolated",
        "intact_prevented_removed",
        "physical_lifts",
        "rules_topology_representation_scale",
        "scheduling_dependence_boundary",
        "universal_necessity",
    ]

    # Verification-method honesty: A/B reverse-BFS all cases + selected forward
    # BFS only (exhaustive_forward_bfs_all_cases=false); C reverse-BFS all cases
    # + exhaustive forward BFS all 296; cross-family recovery method matches.
    for fam_key in ("generational_organization", "resource_condensation"):
        for graph in ("path", "cycle", "star", "grid2x3"):
            vm = raw[fam_key]["by_graph"][graph]["all_reachable_goal_damage_recovery"][
                "verification_method"
            ]
            assert set(vm) == verifier.AB_VERIFICATION_METHOD_KEYS
            assert vm["exhaustive_forward_bfs_all_cases"] is False
            assert vm["selected_witness_final_state_recovery_forward_bfs"] is True
            assert vm["all_reachable_case_count"] == raw[fam_key]["by_graph"][graph][
                "all_reachable_goal_damage_recovery"
            ]["total_cases"]
            assert vm["selected_example_forward_bfs_count"] == len(
                raw[fam_key]["by_graph"][graph][
                    "all_reachable_goal_damage_recovery"
                ]["example_gt1_witnesses"]
            )
    assert rec["verification_method"] == cross["recovery_verification_method"][
        "family_C"
    ]
    assert cross["recovery_verification_method"] == cross[
        "recovery_boundary_comparison"
    ]["verification_method"]
    rvm = cross["recovery_verification_method"]
    assert rvm["family_A"]["exhaustive_forward_bfs_all_cases"] is False
    assert rvm["family_B"]["exhaustive_forward_bfs_all_cases"] is False
    assert rvm["family_C"]["exhaustive_forward_bfs_all_cases"] is True
    assert "No exhaustive independent forward-BFS across all families is claimed" in rvm[
        "cross_family_statement"
    ]
    assert "No exhaustive independent forward-BFS across all A/B cases is claimed" in rvm[
        "family_A_and_B_all_reachable"
    ]
    assert "exhaustive forward-BFS confirmation all 296 cases" in rvm[
        "family_C_all_reachable"
    ]

    # Verifier/tamper and checker floor updates.
    assert verifier.MIN_TAMPER_PROBES == 1252
    assert verifier.MIN_TAMPER_CATEGORIES == 16
    assert check_stage1.MIN_TAMPER_PROBES == 1252
    assert check_stage1.MIN_TAMPER_CATEGORIES == 16
    assert "No exhaustive independent forward-BFS across all families is claimed" in (
        HERE / "verifier.py"
    ).read_text()
    assert verifier.validate(raw, results, DATA, hash_check=True) == []


def test_auditor_rework5_seven_site_goal_profiles_endpoint_actions_and_length6_scheduling():
    """Fifth-auditor rework: independently check all three corrected scopes."""
    raw = _raw()
    results = _results()
    ada = raw["adaptive_topology_organization"]
    cross = raw["cross_family"]
    gen = raw["generational_organization"]
    fc = cross["family_C_adaptive_topology_network"]

    # Independent builders equal stored raw (no aliases/monkeypatching).
    assert ada == adaptive_topology_organization.build_study()
    assert gen == generational_organization.build_study()
    assert cross == cross_family.build_study()
    assert verifier.validate(raw, results, DATA, hash_check=True) == []

    # --- 1. Per-goal adaptive recovery: all 16 reachable seven-site goals ---
    seven = ada["all_reachable_seven_site_goal_profiles"]
    assert set(seven) == verifier.SEVEN_SITE_KEYS
    assert seven == ada["all_reachable_goal_damage_recovery"][
        "all_reachable_seven_site_goal_profiles"
    ]
    assert seven == verifier._ada_recovery_expected()[
        "all_reachable_seven_site_goal_profiles"
    ]
    assert seven["total_seven_site_goals"] == 16
    assert seven["matches_expected_seven_site_goals"] is True
    assert seven["strictly_worse_than_selected"] == 10
    assert seven["equal_to_selected"] == 6
    assert seven["strictly_better_than_selected"] == 0
    assert seven["incomparable_to_selected"] == 0
    assert seven["comparison_counts"] == {
        "strictly_worse": 10, "equal": 6, "strictly_better": 0, "incomparable": 0
    }
    assert seven["strictly_worse_expected_auditor_count"] == 10
    assert seven["strictly_worse_count_matches_auditor"] is True
    assert seven["selected_witness_sorted_profile"] == [
        1, 1, 1, 3, 3, 3, "unrecoverable"
    ]
    assert seven["selected_witness_active_edges"] == ["01", "12", "23"]
    assert seven["worst_sorted_profile"] == [
        1, 2, 2, 3, 3, 3, "unrecoverable"
    ]
    assert seven["worst_profile_goal_count"] == 1
    assert seven["worst_profile_example_active_edges"] == ["03", "13", "23"]
    assert seven["worst_profile_example_goal_state"] == [
        1, 1, 1, 1, 0, 0, 1, 0, 1, 1
    ]
    assert seven["example_worse_state"] == {
        "goal_state": [1, 1, 1, 1, 0, 0, 1, 0, 1, 1],
        "active_edges": ["03", "13", "23"],
        "active_structure_sites": 7,
        "sorted_recovery_profile": [1, 2, 2, 3, 3, 3, "unrecoverable"],
        "comparison_to_selected_witness": "strictly_worse",
    }
    assert len(seven["profiles"]) == 16
    assert seven["sorted_profile_histogram"] == {
        "1,1,1,3,3,3,unrecoverable": 6,
        "1,1,2,3,3,3,unrecoverable": 9,
        "1,2,2,3,3,3,unrecoverable": 1,
    }
    # Independent recomputation: enumerate all 16 seven-site goal profiles.
    world_ada = adaptive_topology_organization.build_world(4)
    init_ada = world_ada.initial
    # all 16 tree goals are reachable; verify the raw profile table against
    # independently built damage profiles and the documented sorted ordering.
    for row in seven["profiles"]:
        assert set(row) == verifier.SEVEN_SITE_PROFILE_KEYS
        assert row["active_structure_sites"] == 7
        assert len(row["per_site_damage_cases"]) == 7
        finite = sorted(
            c["min_repair_events"]
            for c in row["per_site_damage_cases"]
            if c["recoverable"]
        )
        unrec = sum(1 for c in row["per_site_damage_cases"] if not c["recoverable"])
        assert row["sorted_recovery_profile"] == finite + ["unrecoverable"] * unrec
        assert row["cost_histogram"] == verifier._cost_hist_from_cases(
            row["per_site_damage_cases"]
        )
    # 38-goal distinction: 16 tree goals vs 22 extra-edge goals, 84 cost0.
    scope = seven["all_reachable_scope_distinction"]
    assert set(scope) == verifier.SEVEN_SITE_SCOPE_KEYS
    assert scope["all_reachable_goal_states"] == 38
    assert scope["all_reachable_goal_damage_cases"] == 296
    assert scope["seven_site_goal_states"] == 16
    assert scope["seven_site_goal_damage_cases"] == 112
    assert scope["extra_edge_goal_states"] == 22
    assert scope["extra_edge_goal_damage_cases"] == 184
    assert scope["zero_cost_cases_total"] == 84
    assert scope["zero_cost_cases_in_seven_site_goals"] == 0
    assert scope["zero_cost_cases_in_extra_edge_goals"] == 84
    assert scope["all_reachable_cost_histogram"] == {
        "0": 84, "1": 96, "2": 18, "3": 60, "unrecoverable": 38
    }
    assert scope["seven_site_cost_histogram"] == {
        "1": 37, "2": 11, "3": 48, "unrecoverable": 16
    }
    assert scope["extra_edge_cost_histogram"] == {
        "0": 84, "1": 59, "2": 7, "3": 12, "unrecoverable": 22
    }
    assert "strict subset" in scope["statement"]
    assert "22 reachable goal states" in scope["statement"]
    assert "84 cost-0" in scope["statement"]
    assert "zero cost-0" in scope["statement"]
    # Selected 7-site 3/3/1 profile and exhaustive 296 histogram preserved.
    assert ada["selected_witness_damage_recovery"]["cost_histogram"] == {
        "1": 3, "3": 3, "unrecoverable": 1
    }
    assert ada["all_reachable_goal_damage_recovery"]["total_cases"] == 296
    assert ada["all_reachable_goal_damage_recovery"]["cost_histogram"] == {
        "0": 84, "1": 96, "2": 18, "3": 60, "unrecoverable": 38
    }
    # Corrected prior interpretation: exhaustive per-goal can be harsher.
    for record in (
        ada["refuted_prior_interpretations"],
        ada["selected_witness_damage_recovery"]["prior_interpretation_refuted"],
        ada["all_optimal_goal_endpoints_recovery"]["refuted_prior_interpretations"],
        cross["refuted_prior_interpretations"],
        cross["prior_interpretation_refuted"],
    ):
        assert record["exhaustive_recovery_harsher_than_selected_witness"] is True
        assert record["exhaustive_recovery_not_harsher_claim_refuted"] is True
        assert record["exhaustive_per_goal_profiles_can_be_strictly_worse_than_selected_witness"] is True
    assert seven["prior_interpretation_refuted"][
        "strictly_worse_seven_site_goals"
    ] == 10
    assert "10 are strictly worse" in ada["all_reachable_goal_damage_recovery"]["lesson"]
    assert "not harsher" in ada["all_reachable_goal_damage_recovery"]["lesson"]
    assert "refuted" in ada["all_reachable_goal_damage_recovery"]["lesson"]

    # --- 2. Endpoint-specific repair actions across six optimal endpoints ---
    ao = ada["all_optimal_goal_endpoints_recovery"]
    assert set(ao) == verifier.ADAPTIVE_ALL_OPTIMAL_KEYS
    assert ao == verifier._ada_all_optimal_recovery_expected(seven)
    assert ao["total_optimal_words"] == 142
    assert ao["total_optimal_endpoints"] == 6
    assert ao["distinct_repair_action_mapping_count"] == 6
    assert len(ao["distinct_repair_action_mappings"]) == 6
    assert ao["all_endpoints_share_identical_repair_actions"] is False
    assert ao["repair_actions_depend_on_active_edge_topology"] is True
    assert ao["active_edge_sets_across_endpoints"] == [
        ["01", "12", "23"],
        ["01", "12", "13"],
        ["01", "03", "12"],
        ["01", "02", "23"],
        ["01", "02", "13"],
        ["01", "02", "03"],
    ]
    endpoint_by_edges = {tuple(ep["active_edge_set"]): ep for ep in ao["endpoints"]}
    ep_010203 = endpoint_by_edges[("01", "02", "03")]
    ep_selected = endpoint_by_edges[("01", "12", "23")]
    n2_selected = ep_selected["node2_disruption_repair_evidence"]
    n2_alt = ep_010203["node2_disruption_repair_evidence"]
    assert n2_selected["repair_witness"] == ["activate_12"]
    assert n2_selected["activate_12_enabled_after_disruption"] is True
    assert n2_selected["activate_02_enabled_after_disruption"] is False
    assert n2_alt["repair_witness"] == ["activate_02"]
    assert n2_alt["activate_02_enabled_after_disruption"] is True
    assert n2_alt["activate_12_enabled_after_disruption"] is False
    assert n2_alt["activate_12_disabled_reason"]
    assert n2_alt["enabled_activate_events_after_disruption"] == [
        "activate_01", "activate_02", "activate_03"
    ]
    assert n2_alt["min_repair_events"] == 1
    assert n2_alt["repair_witness_reaches_goal"] is True
    assert ao["node2_repair_action_dependence_evidence"][
        "selected_path_uses_activate_12"
    ] is True
    assert ao["node2_repair_action_dependence_evidence"][
        "edges_01_02_03_uses_activate_02"
    ] is True
    assert ao["node2_repair_action_dependence_evidence"][
        "edges_01_02_03_activate_12_disabled"
    ] is True
    assert ada["node2_repair_action_dependence_evidence"] == ao[
        "node2_repair_action_dependence_evidence"
    ]
    assert fc["node2_repair_action_dependence_evidence"] == (
        ao["node2_repair_action_dependence_evidence"]
    )
    # Every endpoint has 7 active sites, 3/3/1 count profile, explicit actions.
    maps = set()
    for ep in ao["endpoints"]:
        assert set(ep) == verifier.ADAPTIVE_ALL_OPTIMAL_ENDPOINT_KEYS
        assert ep["active_structure_site_count"] == 7
        assert ep["sorted_recovery_profile"] == [
            1, 1, 1, 3, 3, 3, "unrecoverable"
        ]
        assert ep["repair_actions_by_damage_event"]["disrupt_node_2"] in (
            ["activate_02"], ["activate_12"], ["activate_23"]
        )
        assert len(ep["explicit_repair_actions"]) == 7
        assert ep["full_damage_profile"]["per_site_damage_profile"] == ep[
            "explicit_repair_actions"
        ]
        # Independent witness execution: every recoverable repair reaches goal.
        for action in ep["explicit_repair_actions"]:
            if action["recoverable"]:
                state = adaptive_topology_organization.apply_event(
                    world_ada, tuple(ep["endpoint_state"]), action["damage_event"]
                )
                assert state is not None
                for act in action["repair_witness"]:
                    state = adaptive_topology_organization.apply_event(
                        world_ada, state, act
                    )
                    assert state is not None
                assert adaptive_topology_organization.goal(state, 4) is True
        maps.add(
            tuple(
                (k, tuple(v) if v else None)
                for k, v in sorted(
                    ep["repair_actions_by_damage_event"].items()
                )
            )
        )
    assert len(maps) == 6
    # Selected path endpoint uses activate_12 for node-2; selected old action
    # must not be generalized to endpoints with edge set {01,02,03}.
    assert ep_selected["repair_actions_by_damage_event"][
        "disrupt_node_2"
    ] == ["activate_12"]
    assert ep_010203["repair_actions_by_damage_event"][
        "disrupt_node_2"
    ] == ["activate_02"]
    assert "do not generalize" in ao["lesson"].lower() or "Do not generalize" in ao["lesson"]
    assert "identical repair actions" in ao["lesson"]
    assert "do NOT imply identical repair actions" in ao["lesson"]

    # --- 3. Six-event path6 scheduling: all-terminal vs all-scaffold subset ---
    sched = gen["scheduling_dependence"]
    assert set(sched) == verifier.SCHEDULING_KEYS
    assert sched == verifier._gen_scheduling_expected()
    assert sched["path6_enabled_disruption_free_length5_total"] == 80
    assert sched["path6_goal_words_count"] == 10
    assert sched["path6_enabled_disruption_free_length6_total"] == 160
    assert sched["path6_length6_terminal_without_disruption_count"] == 160
    assert sched["path6_length6_nonterminal_without_disruption_count"] == 0
    assert sched["path6_length6_all_terminal_without_disruption"] is True
    assert sched["path6_length6_goal_words_count"] == 35
    assert sched["path6_length6_goal_reaching_count"] == 35
    assert sched["path6_length6_goal_failing_count"] == 125
    assert sched["path6_length6_all_scaffold_dead_end_count"] == 5
    assert sched["path6_length6_distinct_endpoint_count"] == 32
    assert sched["path6_length6_distinct_goal_endpoint_count"] == 7
    assert sched["path6_length6_expected_auditor_counts_match"] is True
    assert len(sched["path6_length6_goal_words_all"]) == 35
    assert len(sched["path6_length6_goal_endpoints_all"]) == 7
    breakdown = sched["path6_length6_endpoint_breakdown"]
    assert len(breakdown) == 32
    assert all(row["word_count"] == 5 for row in breakdown)
    assert sum(row["word_count"] for row in breakdown) == 160
    assert sum(1 for row in breakdown if row["goal_reached"]) == 7
    assert sum(1 for row in breakdown if row["all_scaffolds"]) == 1
    assert all(row["terminal_without_disruption"] is True for row in breakdown)
    assert all(row["enabled_non_disruption_actions"] == [] for row in breakdown)
    assert sched["path6_length6_structure_histogram"][
        "scaffold=6,role=0,raw=0,vacant=0"
    ] == 5
    assert sum(sched["path6_length6_structure_histogram"].values()) == 160
    dead = sched["all_scaffold_dead_end_witness"]
    assert dead["dead_end_history_count_same_length"] == 5
    assert dead["length6_total_enabled_disruption_free_words"] == 160
    assert dead["length6_terminal_without_disruption_count"] == 160
    assert dead["length6_goal_reaching_count"] == 35
    assert dead["length6_goal_failing_count"] == 125
    assert dead["length6_all_scaffold_dead_end_count"] == 5
    assert "only a subset" in dead["dead_end_subset_qualification"]
    assert "only a subset" in sched["path6_length6_dead_end_subset_qualification"]
    # Independent enumeration from the raw path6 initial state.
    init6 = tuple(sched["path6_initial_state"])
    path_world = generational_organization.build_world("path", init6)
    non_disrupt = [a for a in path_world.actions() if not a.startswith("disrupt_")]
    sixth: list[tuple[tuple[str, ...], tuple[int, ...]]] = []

    def _dfs(st, word):
        if len(word) == 6:
            sixth.append((tuple(word), tuple(st)))
            return
        for a in non_disrupt:
            nxt = generational_organization.apply_event(path_world, st, a)
            if nxt is not None:
                _dfs(nxt, word + [a])

    _dfs(init6, [])
    assert len(sixth) == 160
    terminal = 0
    all_scaffold = 0
    failing = 0
    reaching = 0
    for word, st in sixth:
        enabled_non = [
            a for a in non_disrupt
            if generational_organization.apply_event(path_world, st, a) is not None
        ]
        if not enabled_non:
            terminal += 1
        if all(v == 2 for v in st):
            all_scaffold += 1
        if generational_organization.generational_goal(st, path_world.neighbors, 4):
            reaching += 1
        else:
            failing += 1
    assert (terminal, all_scaffold, reaching, failing) == (160, 5, 35, 125)
    # Length-5 per-topology counts preserved, and subset fields distinguished.
    per = sched["per_topology"]
    assert (per["path"]["total_enabled_disruption_free_words"], per["path"]["goal_word_count"]) == (80, 10)
    assert (per["cycle"]["total_enabled_disruption_free_words"], per["cycle"]["goal_word_count"]) == (256, 26)
    assert (per["star"]["total_enabled_disruption_free_words"], per["star"]["goal_word_count"]) == (1920, 0)
    assert (per["grid2x3"]["total_enabled_disruption_free_words"], per["grid2x3"]["goal_word_count"]) == (1040, 172)
    assert sched["path6_length6_all_scaffold_dead_end_count"] != sched["path6_length6_terminal_without_disruption_count"]
    assert sched["path6_length6_all_terminal_without_disruption"] is True
    assert "all 160 are terminal without disruption" in sched[
        "existence_vs_schedule_independence"
    ]["statement"]
    assert "5 all-scaffold dead-end words as a subset" in sched[
        "existence_vs_schedule_independence"
    ]["statement"]
    assert cross["scheduling_dependence"] == sched
    assert cross["scheduling_dependence_summary"]["path6_length6_terminal_without_disruption_count"] == 160
    summary_sched = results["summary"]["generational_organization"]["scheduling_dependence"]
    assert summary_sched["path6_length6_terminal_without_disruption_count"] == 160
    assert summary_sched["path6_length6_goal_failing_count"] == 125
    assert summary_sched["path6_length6_all_scaffold_dead_end_count"] == 5


def test_checker_preservation_allowlist_and_cwd_independence():
    disc = check_stage1.DISCOVERY_REL
    assert disc == (
        ".pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md"
    )
    assert check_stage1._path_allowed(disc) is True
    assert check_stage1._path_allowed(
        "notes/autonomous_organization/dialectic/stage1/report.md"
    )
    assert check_stage1._path_allowed(
        "experiments/autonomous_organization/dialectic/stage1/adaptive_topology_organization.py"
    )
    assert check_stage1._path_allowed(".pi/dialectic/state.json") is False
    assert check_stage1._path_allowed(
        ".pi/dialectic/runs/other/discoveries/stage-1.md"
    ) is False
    assert check_stage1._path_allowed(
        "experiments/autonomous_organization/autonomy_core.py"
    ) is False

    # Pure preservation-allowlist check (no monkeypatching of checker globals).
    allowed_diff = (
        disc + "\nnotes/autonomous_organization/dialectic/stage1/report.md\n"
    )
    allowed_status = (
        f" M {disc}\n?? notes/autonomous_organization/dialectic/stage1/report.md\n"
    )
    assert check_stage1._preservation_errors(allowed_diff, allowed_status) == []
    bad_errors = check_stage1._preservation_errors(
        ".pi/dialectic/state.json\n", " M .pi/dialectic/state.json\n"
    )
    assert "prior_tracked_changed:.pi/dialectic/state.json" in bad_errors
    assert "unexpected_new_or_changed:.pi/dialectic/state.json" in bad_errors
    bad_errors = check_stage1._preservation_errors(
        "experiments/autonomous_organization/autonomy_core.py\n", " M AGENTS.md\n"
    )
    assert (
        "prior_tracked_changed:experiments/autonomous_organization/autonomy_core.py"
        in bad_errors
    )
    assert "unexpected_new_or_changed:AGENTS.md" in bad_errors
    bad_errors = check_stage1._preservation_errors(
        ".pi/dialectic/runs/other/discoveries/stage-1.md\n",
        "?? .pi/dialectic/runs/other/discoveries/stage-1.md\n",
    )
    assert bad_errors

    # Checker/Lean contract constants.
    required_code = set(check_stage1.REQUIRED_CODE)
    assert (
        "experiments/autonomous_organization/dialectic/stage1/adaptive_topology_organization.py"
        in required_code
    )
    assert len(check_stage1.LEAN_THEOREMS) == 5
    assert set(check_stage1.LEAN_THEOREMS) == {
        "first_writer_necessity",
        "autonomous_accumulation_lower_bound",
        "combined_structure_growth_lower_bound",
        "condensation_priming_lower_bound",
        "adaptive_topology_spanning_lower_bound",
    }
    assert check_stage1.MIN_TAMPER_PROBES == 1252
    assert check_stage1.MIN_TAMPER_CATEGORIES == 16
    facts = verifier.lean_source_facts()
    assert facts["declared"] == list(check_stage1.LEAN_THEOREMS)
    assert facts["declared_order"] == list(check_stage1.LEAN_THEOREMS)
    assert facts["forbidden"] == []
    assert facts["missing_statement_tokens"] == []
    assert facts["witness_declared"] == list(check_stage1.LEAN_WITNESS_THEOREMS)
    assert facts["missing_witnesses"] == []
    assert facts["missing_witness_tokens"] == []
    assert facts["missing_definitions"] == []
    assert facts["theorem_forbidden"] == []
    assert len(check_stage1.LEAN_WITNESS_THEOREMS) >= 16
    assert "constantCatEvent_not_admissible" in check_stage1.LEAN_WITNESS_THEOREMS
    assert "cond_run_witness" in check_stage1.LEAN_WITNESS_THEOREMS
    assert "cond_admissible_witness" in check_stage1.LEAN_WITNESS_THEOREMS
    assert "condensation_witness_lower_bound" in check_stage1.LEAN_WITNESS_THEOREMS
    assert "ada_run_witness" in check_stage1.LEAN_WITNESS_THEOREMS
    assert "ada_hfinalEdges" in check_stage1.LEAN_WITNESS_THEOREMS
    assert "adaptive_witness_lower_bound" in check_stage1.LEAN_WITNESS_THEOREMS

    # Cwd-independent import and path resolution.
    code = (
        "import sys; sys.path.insert(0, %r); import check_stage1; "
        "print(check_stage1.ROOT); print(check_stage1.S1)"
    ) % str(HERE)
    proc = subprocess.run(
        [sys.executable, "-c", code],
        cwd="/tmp",
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr
    lines = proc.stdout.strip().splitlines()
    assert lines[0] == str(ROOT)
    assert lines[1] == str(HERE)
