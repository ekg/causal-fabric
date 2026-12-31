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
    "7302ed6d4ab9917b3e4487f82c234c8229a854c849abeb0cfef31659e83f818f"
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
    "pairs i<j (initial all off; no supplied active topology). bond_{ij} "
    "reads node i,node j,edge e_ij: if node i active, node j inactive and "
    "e_ij off -> e_ij=on; activate_{ij} reads node i,edge e_ij: if node i "
    "active and e_ij on -> node j active; disrupt_edge_{ij} -> 0; "
    "disrupt_node_i -> 0. Uniform one-site local writes only."
)
ADA_GOAL = (
    "all n nodes active and active edge graph (undirected connectivity over "
    "active edge registers) has >= n-1 active edges and is connected spanning "
    "all n nodes"
)
CROSS_KEYS = {
    "study",
    "family_A_role_catalyzed_generations",
    "family_B_resource_condensation",
    "family_C_adaptive_topology_network",
    "condensation_cost_model_boundary",
    "equal_cost_control",
    "shared_principles",
    "counterexamples",
    "tensions_resolved_scoped",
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
]
CROSS_COUNTEREXAMPLES = [
    "condensation_delayed_projection_not_independent_mechanism",
    "recovery_selected_witness_does_not_generalize",
    "adaptive_topology_bond_disabled_unreachable",
    "adaptive_topology_activate_disabled_unreachable",
    "adaptive_topology_edge_count_not_connectivity",
    "adaptive_topology_oriented_bond_rule_boundary",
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
    "cost1_cases",
    "more_than_1_cases",
    "unrecoverable_cases",
    "max_repair_cost",
    "all_recover_in_1",
    "example_gt1_witnesses",
    "example_limit",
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
    assert len(cross["shared_principles"]) == 10

    # Results summary and raw hash consistency.
    summary = results["summary"]
    assert summary["study"] == "autonomous_organization_dialectic_stage1"
    assert summary["generational_organization"]["by_graph"]["path"]["intact_min_events"] == 5
    assert summary["resource_condensation"]["by_graph"]["path"]["intact_min_events"] == 6
    assert summary["adaptive_topology_organization"]["intact_min_events"] == 6
    assert summary["lean_theorems"] == run_all.LEAN_THEOREMS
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
    assert fa["selected_witness_final_state_recovery"] == {
        "qualified_note": (
            "This refers ONLY to the selected optimal-witness final goal state; "
            "it is not an all-goal-state claim."
        ),
        "witness_all_single_site_recoverable": True,
        "witness_max_repair_cost": 1,
    }
    assert fb["selected_witness_final_state_recovery"] == {
        "qualified_note": (
            "This refers ONLY to the selected optimal-witness final goal state; "
            "all-reachable goal damage recovery has >1-event cases."
        ),
        "witness_all_single_site_recoverable": True,
        "witness_max_repair_cost": 1,
    }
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
    assert len(sp) == 10
    assert any(
        "cost_model_boundary_delayed_projection" in p
        and "NOT an independent organizational mechanism" in p
        for p in sp
    )
    assert any(
        "selected optimal-witness" in p
        and "all-reachable" in p
        and "must NOT be generalized" in p
        for p in sp
    )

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


def test_verifier_and_tamper_contract():
    raw = _raw()
    results = _results()
    assert verifier.validate(raw, results, DATA) == []
    probes, categories, failures = verifier.tamper_test(raw, results, DATA)
    assert probes >= 300
    assert len(categories) >= 9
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
    assert len(facts["declared"]) == 5
    assert facts["forbidden"] == []
    assert facts["missing_declared"] == []
    assert facts["missing_statement_tokens"] == []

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
        p.replace("must NOT be generalized", "may be generalized")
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
    assert check_stage1.MIN_TAMPER_PROBES == 300
    assert check_stage1.MIN_TAMPER_CATEGORIES == 9
    facts = verifier.lean_source_facts()
    assert facts["declared"] == list(check_stage1.LEAN_THEOREMS)
    assert facts["forbidden"] == []
    assert facts["missing_statement_tokens"] == []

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
