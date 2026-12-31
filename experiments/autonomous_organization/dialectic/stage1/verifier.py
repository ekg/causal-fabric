"""Independent stdlib-only verifier for Autonomous Organization Dialectic Stage 1.

This module imports NO project modules.  It re-implements the finite
local-event rule families from their operational definitions and recomputes
exact BFS values (generation/condensation/adaptive topology, equal-cost
retained/removed/no-op intervention controls, all-reachable goal-damage
recovery boundaries, condensation delayed-projection evidence, rule variants,
representation relabelling, scale schedules, star role-scaffold adjacency path
obstruction, grid2x3 no-catalyze control, condensation organize-on-raw
legality, and cross-family invariants) before comparing them against
``data/raw.json`` and ``data/results.json``.  It also applies >=300 tamper
probes across >=9 categories (including auditor_rework and auditor_rework2)
and rejects every one.
"""
from __future__ import annotations

from collections import deque
import copy
import functools
import hashlib
import itertools
import json
import re
import sys
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
LEAN_FILE = HERE / "AutonomousDialecticStage1.lean"

RAW_SCHEMA = "autonomous_dialectic_stage1_v1"
RESULTS_SCHEMA = "autonomous_dialectic_stage1_results_v1"
GRAPHS = ("path", "cycle", "star", "grid2x3")
LEAN_THEOREMS = [
    "first_writer_necessity",
    "autonomous_accumulation_lower_bound",
    "combined_structure_growth_lower_bound",
    "condensation_priming_lower_bound",
    "adaptive_topology_spanning_lower_bound",
]
LEAN_STATEMENT_TOKENS = {
    "first_writer_necessity": "∃ e ∈ word, e.write = i",
    "autonomous_accumulation_lower_bound": "(activeSites active y \\ activeSites active x).card ≤ word.length",
    "combined_structure_growth_lower_bound": "((structureSites p q y) \\ (structureSites p q x)).card ≤ word.length",
    "condensation_priming_lower_bound": "k + 1 ≤ word.length",
    "adaptive_topology_spanning_lower_bound": "2 * (Nnodes.card - 1) ≤ word.length",
}
LEAN_FORBIDDEN_TOKENS = ("sorry", "admit", "native_decide", "unsafe", "axiom")
EXPECTED_RAW_SHA256 = "7302ed6d4ab9917b3e4487f82c234c8229a854c849abeb0cfef31659e83f818f"

# Exact operational rule summaries asserted against raw.rule_summary.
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
STAR_WITNESS_WORD = ["nucleate_0", "grow_1", "disrupt_0", "role_0", "catalyze_3"]
GRID_NO_CATALYZE_WITNESS = ["nucleate_1", "grow_0", "grow_3", "role_2", "role_4"]
ORGANIZE_ALLOWED_OLD_STATES = [0, 1, 2]
ORGANIZE_RAW_WITNESS_WORD = ["gather_1", "condense_1", "organize_0"]
ORGANIZE_RAW_WITNESS_FINAL_STATE = [4, 3, 1, 0, 0, 0]
ORGANIZE_RAW_SCALE_ROWS = 141

# Generational family values.
VAC, RAW, SCAF, ROLE = 0, 1, 2, 3
GEN_GOAL = "scaffold>=3, role>=2, simple alternating SCAFFOLD-ROLE-SCAFFOLD-ROLE chain length4"
GEN_COUNTEREXAMPLES = [
    "star_topology_blocks_alternating_chain",
    "no_catalyze_costs_extra_disrupt",
    "no_grow_substitutable_by_catalyze",
    "role_scaffold_only_still_reaches_goal",
    "L6_n8_refutes_L_plus_1",
    "L8_n9_refutes_L_plus_1_and_capacity",
    "L4_n5_refutes_n_ge_L_plus_2_capacity",
]
GEN_SCALE_STUDY = "generational_organization_scale_schedules"
GEN_SCALE_MIN_FORMULA = "max(L,5)"
GEN_SCALE_CAPACITY_FORMULA = "n >= max(L,5)"
GEN_SCALE_KEYS = {
    "study",
    "principle",
    "min_events_formula",
    "capacity_formula",
    "rows",
    "checks_total",
    "all_schedules_optimal",
    "exact_n6_L4_check",
    "exact_n6_L6_check",
    "counterexamples",
}
GEN_SCALE_ROW_KEYS = {
    "graph",
    "n",
    "chain_length",
    "events",
    "event_count",
    "expected_min_events",
    "capacity_n_ge_max_L_5",
    "achieved",
    "achieved_counts",
    "chain",
    "final_state",
    "schedule_optimal",
}
GEN_EXACT_CHECK_KEYS = {
    "graph",
    "n",
    "chain_length",
    "reachable",
    "min_events",
    "witness",
    "expected_min_events",
    "matches",
}
GEN_SCALE_CE_KEYS = {
    "name",
    "graphs",
    "n",
    "chain_length",
    "events",
    "event_count",
    "expected_min_events",
    "old_formula_min_events",
    "old_capacity_n_ge_L_plus_2",
    "achieved_by_graph",
    "achieved",
    "lesson",
}
GEN_SCALE_CE_GRAPH_KEYS = {"achieved", "achieved_counts", "chain", "final_state"}
GEN_RAW_KEYS = {
    "study",
    "goal",
    "rule_summary",
    "by_graph",
    "rule_variants_path6",
    "representation_variant",
    "scale",
    "counterexamples",
    "scope",
    "star_role_scaffold_adjacency_witness",
    "intact_no_catalyze_grid",
}
CON_SCALE_KEYS = {
    "principle",
    "rows",
    "checks_total",
    "all_schedules_optimal",
    "exact_n6_bfs_checks",
    "exact_n6_all_match",
}
CON_RAW_KEYS = {
    "study",
    "rule_summary",
    "by_graph",
    "rule_variants_path6",
    "scale",
    "counterexamples",
    "scope",
    "organize_allowed_old_states",
}
RAW_KEYS = {
    "schema",
    "generational_organization",
    "resource_condensation",
    "adaptive_topology_organization",
    "cross_family",
}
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
RESULTS_KEYS = {"schema", "summary", "data_files"}
SUMMARY_KEYS = {
    "study",
    "generational_organization",
    "resource_condensation",
    "adaptive_topology_organization",
    "cross_family",
    "lean_theorems",
    "scope",
}
GEN_SUMMARY_SCALE_KEYS = {
    "principle",
    "min_events_formula",
    "capacity_formula",
    "checks_total",
    "all_schedules_optimal",
    "exact_n6_L4_min_events",
    "exact_n6_L4_matches",
    "exact_n6_L6_min_events",
    "exact_n6_L6_matches",
}
CON_SUMMARY_SCALE_KEYS = {
    "checks_total",
    "all_schedules_optimal",
    "exact_n6_all_match",
}
STEP_KEYS = {"step", "event", "state"}
BFS_RESULT_KEYS = {"reachable", "min_events", "witness", "states_explored"}
STAR_WITNESS_KEYS = {
    "all_events_enabled",
    "alternating_chain_length3",
    "alternating_chain_length4",
    "alternating_goal_reached",
    "final_counts",
    "final_state",
    "graph",
    "lesson",
    "newly_catalyzed_scaffold_sites",
    "role_adjacent_newly_catalyzed_scaffold",
    "role_scaffold_adjacency",
    "role_scaffold_adjacent",
    "role_sites",
    "scaffold_sites",
    "star_has_4_vertex_simple_path",
    "star_max_simple_path_vertices",
    "steps",
    "study",
    "valid_word",
    "word",
}
GRID_NO_CATALYZE_KEYS = {
    "allow_catalyze",
    "catalyze_events_in_witness",
    "events_all_enabled",
    "final_adjacency_without_catalysis",
    "final_alternating_chain",
    "final_counts",
    "final_goal",
    "final_state",
    "goal_reachable",
    "graph",
    "lesson",
    "min_events",
    "study",
    "witness",
}
ECC_GOAL_SUCCESS_KEYS = {"retained", "removed"}
ECC_RETAINED_KEYS = {
    "all_events_enabled",
    "formed_state_after_forming_prefix",
    "goal_success_at_matched_budget",
    "idle_disrupt_noop",
    "post_prefix_goal",
    "post_prefix_goal_min",
    "post_state",
    "prefix",
    "prefix_cost",
    "steps",
    "total_min_from_start",
}
ECC_REMOVED_KEYS = {
    "all_events_enabled",
    "goal_success_at_matched_budget",
    "post_equals_initial",
    "post_prefix_goal",
    "post_prefix_goal_min",
    "post_state",
    "prefix",
    "prefix_cost",
    "steps",
    "total_min_from_start",
}
ECC_NOOP_KEYS = {
    "all_events_enabled",
    "matches_removed_total",
    "post_equals_initial",
    "post_prefix_goal",
    "post_prefix_goal_min",
    "post_state",
    "prefix",
    "prefix_cost",
    "steps",
    "total_min_from_start",
}
ECC_KEYS = {
    "equal_prefix_cost",
    "goal_success_at_matched_budget",
    "idle_site",
    "idle_site_initial_vacant",
    "lesson",
    "matched_equal_prefix_budget",
    "noop_equals_removed_total",
    "noop_initial_control",
    "noop_total_min",
    "removed",
    "removed_post_goal_min",
    "removed_total_min",
    "retained",
    "retained_post_goal_min",
    "retained_total_min",
}
ECC_COMPACT_KEYS = {
    "matched_equal_prefix_budget",
    "noop_equals_removed_total",
    "noop_prefix",
    "noop_total_min",
    "prefix_cost",
    "removed_goal_success_at_matched_budget",
    "removed_post_goal_min",
    "removed_prefix",
    "removed_total_min",
    "retained_goal_success_at_matched_budget",
    "retained_post_goal_min",
    "retained_prefix",
    "retained_total_min",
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
CON_BY_GRAPH_KEYS = {
    "all_reachable_goal_damage_recovery",
    "budget",
    "causal_enablement",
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
CROSS_ECC_KEYS = {
    "family_A_role_catalyzed_generations",
    "family_B_resource_condensation",
    "family_C_adaptive_topology_network",
    "idle_site",
    "lesson",
}
CROSS_ECC_A_KEYS = {
    "lesson",
    "matched_equal_prefix_budget",
    "noop_equals_removed_total",
    "noop_prefix",
    "noop_total_min",
    "path_cycle_grid_consistent",
    "per_graph",
    "prefix_cost",
    "removed_goal_success_at_matched_budget",
    "removed_post_goal_min",
    "removed_prefix",
    "removed_total_min",
    "retained_goal_success_at_matched_budget",
    "retained_post_goal_min",
    "retained_prefix",
    "retained_total_min",
    "star_matched_equal_prefix_budget",
    "star_note",
}
CROSS_ECC_B_KEYS = {
    "all_four_graphs_consistent",
    "lesson",
    "matched_equal_prefix_budget",
    "noop_equals_removed_total",
    "noop_prefix",
    "noop_total_min",
    "per_graph",
    "prefix_cost",
    "removed_goal_success_at_matched_budget",
    "removed_post_goal_min",
    "removed_prefix",
    "removed_total_min",
    "retained_goal_success_at_matched_budget",
    "retained_post_goal_min",
    "retained_prefix",
    "retained_total_min",
}
CROSS_ECC_C_KEYS = {
    "lesson",
    "matched_equal_prefix_budget",
    "noop_equals_removed_total",
    "noop_prefix",
    "noop_total_min",
    "note",
    "per_graph",
    "prefix_cost",
    "removed_goal_success_at_matched_budget",
    "removed_post_goal_min",
    "removed_prefix",
    "removed_total_min",
    "retained_goal_success_at_matched_budget",
    "retained_post_goal_min",
    "retained_prefix",
    "retained_total_min",
}
CROSS_ECC_PER_GRAPH_KEYS = {
    "equal_prefix_cost",
    "idle_site",
    "lesson",
    "matched_equal_prefix_budget",
    "noop_equals_removed_total",
    "noop_post_equals_initial",
    "noop_prefix",
    "noop_total_min",
    "prefix_cost",
    "removed_goal_success_at_matched_budget",
    "removed_post_equals_initial",
    "removed_post_goal_min",
    "removed_post_state",
    "removed_prefix",
    "removed_total_min",
    "retained_goal_success_at_matched_budget",
    "retained_idle_disrupt_noop",
    "retained_post_goal_min",
    "retained_post_state",
    "retained_prefix",
    "retained_total_min",
}

# Resource-condensation family values.
CVAC, CRAW, CDOUBLE, CCAT, CROLE = 0, 1, 2, 3, 4
CON_GOAL = "catalyst>=3 and role>=2"
CON_COUNTEREXAMPLES = [
    "threshold_exceeds_local_degree",
    "single_raw_seeds_under_threshold1",
    "no_catalyst_growth_stops_goal",
    "no_role_rule_blocks_product",
]
CON_MECHANISM_CLASSIFICATION = "cost_model_boundary_delayed_projection"

# Adaptive topology-register family constants.
ADA_INACTIVE, ADA_ACTIVE = 0, 1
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
ADA_STUDY = "adaptive_topology_register_autonomous_network"
ADA_SCALE_STUDY = "adaptive_topology_scale_path_chains"
ADA_PATH_WITNESS = [
    "bond_01", "activate_01", "bond_12", "activate_12",
    "bond_23", "activate_23",
]
ADA_PREFIX_REMOVED = ["bond_01", "disrupt_edge_01"]
ADA_PREFIX_RETAINED = ["bond_01", "disrupt_edge_23"]
ADA_PREFIX_NOOP = ["disrupt_edge_23", "disrupt_edge_23"]
ADA_COUNTEREXAMPLES = [
    "bond_disabled_unreachable",
    "activate_disabled_unreachable",
    "disruption_erases_formed_edge_and_costs_more",
    "edge_count_without_connectivity_not_goal",
    "oriented_bond_rule_highest_initial_active_unreachable",
]
ADA_INITIAL_KEYS = {
    "state", "active_nodes", "active_edges", "active_edge_count",
    "connected", "goal",
}
ADA_GROWTH_TRACE_KEYS = {
    "steps", "organized_site_counts", "strictly_cumulative", "final_goal",
}
ADA_GROWTH_STEP_KEYS = {
    "step", "event", "state", "active_nodes", "active_edges",
    "active_edge_count", "connected", "goal",
}
ADA_INTACT_KEYS = {
    "optimal", "path_witness", "path_witness_cost",
    "path_witness_all_events_enabled", "path_witness_steps",
    "path_witness_final", "growth_trace",
}
ADA_PREVENTED_KEYS = {
    "initial", "initial_no_active_node", "optimal", "lesson",
}
ADA_REMOVED_KEYS = {
    "prefix", "prefix_cost", "steps", "all_events_enabled", "post_state",
    "post_equals_initial", "remaining_goal", "total_min",
}
ADA_ECC_KEYS = {
    "equal_prefix_cost", "goal_success_at_matched_budget", "idle_edge",
    "idle_site", "idle_site_initial_off", "lesson",
    "matched_equal_prefix_budget", "noop_equals_removed_total",
    "noop_initial_control", "noop_post_active_edges", "noop_total_min",
    "removed", "removed_post_active_edges", "removed_post_active_nodes",
    "removed_post_goal_min", "removed_total_min", "retained",
    "retained_post_active_edges", "retained_post_active_nodes",
    "retained_post_goal_min", "retained_total_min",
}
ADA_ECC_RETAINED_KEYS = {
    "all_events_enabled", "formed_state_after_forming_prefix",
    "goal_success_at_matched_budget", "idle_disrupt_noop",
    "post_prefix_goal", "post_prefix_goal_min", "post_state", "prefix",
    "prefix_cost", "steps", "total_min_from_start",
}
ADA_ECC_REMOVED_KEYS = {
    "all_events_enabled", "goal_success_at_matched_budget",
    "post_equals_initial", "post_prefix_goal", "post_prefix_goal_min",
    "post_state", "prefix", "prefix_cost", "steps", "total_min_from_start",
}
ADA_ECC_NOOP_KEYS = {
    "all_events_enabled", "matches_removed_total", "post_equals_initial",
    "post_prefix_goal", "post_prefix_goal_min", "post_state", "prefix",
    "prefix_cost", "steps", "total_min_from_start",
}
ADA_CAUSAL_KEYS = {
    "each_new_persistent_edge_enables_activation", "edge_formation_steps",
    "initial_active_edges", "initial_active_nodes",
    "initial_enabled_activate_events", "initial_enabled_bond_events",
    "lesson", "max_active_nodes_without_any_bond_event",
    "no_activation_before_edge_formation",
    "no_bond_states_enabled_activate_events",
    "reachable_states_from_initial", "states_reachable_without_any_bond_event",
    "zero_active_edge_reachable_states",
    "zero_edge_states_enabled_activate_events",
}
ADA_EDGE_STEP_KEYS = {
    "activate_enabled_after_bond", "activate_enabled_before_bond",
    "activation_writes_new_node_active", "bond_event", "edge",
    "edge_off_before", "edge_on_after", "edge_persists_to_final_goal_state",
    "source_active_before", "source_node", "target_inactive_before",
    "target_node",
}
ADA_RULE_VARIANT_BOOL_KEYS = {
    "allow_activate", "allow_bond", "goal_reachable", "min_events",
    "states_explored", "witness",
}
ADA_RULE_VARIANT_DISRUPT_KEYS = {
    "all_events_enabled", "post_equals_initial", "prefix", "prefix_cost",
    "remaining_goal", "total_min",
}
ADA_RULE_VARIANT_ORIENT_KEYS = {
    "goal_reachable", "initial_active_node", "min_events",
    "states_explored", "witness",
}
ADA_RULE_VARIANTS_KEYS = {
    "activate_disabled", "bond_disabled", "disrupt_edge_returns_to_initial",
    "initial_only_highest_index_active",
}
ADA_SCALE_KEYS = {
    "study", "principle", "min_events_formula", "lower_bound_argument",
    "rows", "checks_total", "all_schedules_optimal",
    "exact_bfs_confirmations", "exact_n4_bfs_check", "exact_n5_bfs_check",
}
ADA_SCALE_ROW_KEYS = {
    "n", "schedule", "schedule_kind", "event_count", "expected_min_events",
    "lower_bound_new_node_sites", "lower_bound_new_edge_sites",
    "lower_bound_events", "new_active_node_sites_in_final",
    "new_active_edge_sites_in_final", "all_events_enabled",
    "achieved_active_nodes", "achieved_active_edges",
    "achieved_active_edge_count", "achieved_connected", "achieved_goal",
    "schedule_optimal", "exact_bfs_checked", "exact_bfs_min_events",
    "exact_bfs_witness", "exact_bfs_states_explored",
    "exact_bfs_matches_lower_bound",
}
ADA_EXACT_N4_KEYS = {
    "n", "reachable", "min_events", "witness", "states_explored",
    "state_space_bits", "state_space_size", "expected_min_events", "matches",
}
ADA_EXACT_N5_KEYS = {
    "n", "reachable", "min_events", "witness", "states_explored",
    "expected_min_events", "matches",
}
ADA_SITE_LAYOUT_KEYS = {
    "node_sites", "edge_register_sites", "total_sites", "state_space_bits",
    "state_space_size",
}
ADA_RAW_KEYS = {
    "study", "rule_summary", "goal", "n", "site_layout", "initial", "intact",
    "prevented", "removed", "equal_cost_control", "causal_accessibility",
    "rule_variants", "scale", "counterexamples", "scope",
}

# Recovery-boundary key sets.
RECOVERY_FULL_KEYS = {
    "definition", "alphabet_size", "active_structure_values",
    "reachable_states_from_initial", "reachable_goal_states",
    "full_state_space_goal_states", "total_cases", "cost1_cases",
    "more_than_1_cases", "unrecoverable_cases", "max_repair_cost",
    "all_recover_in_1", "example_gt1_witnesses", "example_limit", "lesson",
}
RECOVERY_COMPACT_KEYS = {
    "reachable_states_from_initial", "reachable_goal_states", "total_cases",
    "cost1_cases", "more_than_1_cases", "unrecoverable_cases",
    "max_repair_cost", "all_recover_in_1",
}
RECOVERY_CROSS_KEYS = RECOVERY_FULL_KEYS - {"alphabet_size", "example_limit"}
RECOVERY_EXAMPLE_KEYS = {
    "goal_state", "disrupted_site", "damaged_state", "min_repair_events",
    "repair_witness", "repair_witness_reaches_goal",
}
WITNESS_RECOVERY_ITEM_KEYS = {
    "site", "value", "recoverable", "min_repair_events", "repair_witness",
}
SELECTED_WITNESS_KEYS = {
    "witness_all_single_site_recoverable", "witness_max_repair_cost",
    "qualified_note",
}

# Condensation cost-model boundary / projection key sets.
PROJ_TOP_KEYS = {
    "classification", "independent_organizational_mechanism", "claim",
    "projection_map", "per_graph",
    "all_graphs_projected_transition_relation_equals_generational_no_catalyze",
    "all_graphs_nonempty_profiles_extra_one_event",
    "extra_cost_per_organized_projection", "goal_cost_comparison",
    "evidence_note",
}
PROJ_PER_GRAPH_KEYS = {
    "generational_reachable_states",
    "generational_no_catalyze_reachable_states",
    "condensation_reachable_states",
    "projected_condensation_reachable_states",
    "projected_states_equal_generational",
    "projected_states_equal_generational_no_catalyze",
    "generational_transition_edges",
    "generational_no_catalyze_transition_edges",
    "projected_condensation_transition_edges",
    "projected_transition_relation_equals_generational_no_catalyze",
    "projected_transition_relation_equals_generational_full",
    "generational_full_extra_catalyze_transitions",
    "hidden_projected_unchanged_condensation_transitions",
    "hidden_unchanged_generational_transitions",
    "hidden_unchanged_generational_no_catalyze_transitions",
    "organization_profiles_total",
    "organization_profiles_nonempty",
    "organization_profile_extra_cost_values",
    "all_nonempty_profiles_extra_one_event",
    "min_generational_count_only_goal_events",
    "min_condensation_goal_events",
    "goal_extra_cost_events",
    "organization_profile_rows",
}
PROJ_ROW_KEYS = {
    "scaffold_or_catalyst_count", "role_count",
    "generational_min_events", "condensation_min_events", "extra_events",
}
PROJ_GOAL_KEYS = {
    "generational_count_only_goal_min_events",
    "condensation_goal_min_events", "extra_events", "note",
}
PROJ_MAP_KEYS = {"VAC", "RAW", "DOUBLE", "CAT", "ROLE", "numeric_mapping"}
PROJ_PER_GRAPH_MAP_KEYS = {"condensation_value", "generational_value", "label"}

CROSS_STUDY = "cross_family_synthesis_autonomous_cumulative_organization"
CROSS_COUNTEREXAMPLES = [
    "condensation_delayed_projection_not_independent_mechanism",
    "recovery_selected_witness_does_not_generalize",
    "adaptive_topology_bond_disabled_unreachable",
    "adaptive_topology_activate_disabled_unreachable",
    "adaptive_topology_edge_count_not_connectivity",
    "adaptive_topology_oriented_bond_rule_boundary",
]
CROSS_FA_MECHANISM = "independent_role_catalyzed_generational_scaffold_mechanism"
CROSS_FC_MECHANISM = "distinct_autonomous_topology_register_mechanism"
TENSIONS_KEYS = [
    "autonomous_vs_supplied",
    "cumulative_not_isolated",
    "intact_prevented_removed",
    "physical_lifts",
    "rules_topology_representation_scale",
    "universal_necessity",
]
SHARED_PRINCIPLES_COUNT = 10
SUMMARY_BY_GRAPH_KEYS = {
    "intact_reachable", "intact_min_events", "intact_witness",
    "prevented_reachable", "removed_post_equals_initial", "removed_total_min",
    "first_scaffold_intact", "first_role_intact",
    "first_role_prevented_reachable", "first_role_removed_total",
    "matched_budget_goal_reached", "equal_cost_control",
    "witness_all_single_site_recoverable", "witness_max_repair_cost",
    "witness_final_state_recovery", "all_reachable_goal_damage_recovery",
}
SUMMARY_CON_BY_GRAPH_KEYS = (
    SUMMARY_BY_GRAPH_KEYS - {"first_scaffold_intact"}
) | {"first_catalyst_intact"}
SUMMARY_ADA_KEYS = {
    "rule_summary", "goal", "n", "site_layout", "intact_min_events",
    "intact_witness", "path_witness", "path_witness_cost",
    "path_witness_all_events_enabled", "prevented_reachable",
    "removed_prefix", "removed_post_equals_initial", "removed_total_min",
    "equal_cost_control", "causal_accessibility", "rule_variants", "scale",
    "counterexample_names",
}
SUMMARY_CROSS_KEYS = {
    "study", "family_A_invariants", "family_B_invariants",
    "family_C_invariants", "condensation_cost_model_boundary",
    "recovery_boundary", "equal_cost_control", "shared_principles_count",
    "counterexample_names", "tensions_keys",
}
SUMMARY_ADA_ECC_KEYS = {
    "retained_prefix", "removed_prefix", "noop_prefix", "prefix_cost",
    "retained_post_goal_min", "retained_post_active_edges",
    "retained_post_active_nodes", "removed_post_goal_min",
    "removed_post_active_edges", "retained_total_min", "removed_total_min",
    "matched_equal_prefix_budget", "retained_goal_success_at_matched_budget",
    "removed_goal_success_at_matched_budget", "noop_total_min",
    "noop_equals_removed_total",
}
SUMMARY_ADA_CAUSAL_KEYS = {
    "initial_enabled_activate_events", "initial_enabled_bond_events",
    "states_reachable_without_any_bond_event",
    "max_active_nodes_without_any_bond_event",
    "no_activation_before_edge_formation",
    "each_new_persistent_edge_enables_activation",
}
SUMMARY_ADA_SCALE_KEYS = {
    "principle", "min_events_formula", "checks_total",
    "all_schedules_optimal", "n_values", "exact_n4_bfs_min_events",
    "exact_n4_bfs_matches", "exact_n4_bfs_states_explored",
    "exact_n5_bfs_min_events", "exact_n5_bfs_matches",
}
SUMMARY_ADA_RULE_VARIANT_KEYS = {
    "goal_reachable", "min_events", "states_explored",
    "post_equals_initial", "total_min",
}



# ---------------------------------------------------------------------------
# Independent local-event models
# ---------------------------------------------------------------------------

def adjacency(graph: str, n: int = 6) -> Tuple[Tuple[int, ...], ...]:
    if graph == "path":
        edges = [(i, i + 1) for i in range(n - 1)]
    elif graph == "cycle":
        edges = [(i, (i + 1) % n) for i in range(n)]
    elif graph == "star":
        edges = [(0, i) for i in range(1, n)]
    elif graph == "grid2x3":
        edges = [(0, 1), (1, 2), (3, 4), (4, 5), (0, 3), (1, 4), (2, 5)]
    else:
        raise ValueError(graph)
    adj = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    return tuple(tuple(sorted(a)) for a in adj)


def gen_actions(n: int, allow_catalyze: bool = True, allow_grow: bool = True) -> Tuple[str, ...]:
    acts: List[str] = []
    for i in range(n):
        acts.append(f"nucleate_{i}")
        if allow_grow:
            acts.append(f"grow_{i}")
        acts.append(f"role_{i}")
        if allow_catalyze:
            acts.append(f"catalyze_{i}")
        acts.append(f"disrupt_{i}")
    return tuple(sorted(acts))


def gen_step(
    state: Tuple[int, ...],
    act: str,
    graph: str = "path",
    n: int = 6,
    allow_catalyze: bool = True,
    allow_grow: bool = True,
    role_rule: str = "scaffold_or_role",
) -> Optional[Tuple[int, ...]]:
    adj = adjacency(graph, n)
    kind, i_s = act.split("_")
    i = int(i_s)
    reads = [state[j] for j in adj[i]]
    old = state[i]
    if kind == "nucleate":
        if old == VAC and sum(1 for v in reads if v == RAW) >= 2:
            new = SCAF
        else:
            return None
    elif kind == "grow":
        if not allow_grow:
            return None
        if old in (VAC, RAW) and any(v == SCAF for v in reads):
            new = SCAF
        else:
            return None
    elif kind == "role":
        if role_rule == "scaffold_or_role":
            ok = old in (VAC, RAW) and any(v in (SCAF, ROLE) for v in reads)
        elif role_rule == "scaffold_only":
            ok = old == VAC and any(v == SCAF for v in reads)
        else:
            raise ValueError(role_rule)
        if not ok:
            return None
        new = ROLE
    elif kind == "catalyze":
        if not allow_catalyze:
            return None
        if old == VAC and any(v == ROLE for v in reads):
            new = SCAF
        else:
            return None
    elif kind == "disrupt":
        new = VAC
    else:
        return None
    out = list(state)
    out[i] = new
    return tuple(out)


def gen_counts(state: Tuple[int, ...]) -> Dict[str, int]:
    return {
        "raw": state.count(RAW),
        "scaffold": state.count(SCAF),
        "role": state.count(ROLE),
        "vacant": state.count(VAC),
    }


def alternating_chain(
    state: Tuple[int, ...], nbs: Tuple[Tuple[int, ...], ...], length: int = 4
) -> Optional[List[int]]:
    def dfs(path: List[int]) -> Optional[List[int]]:
        if len(path) == length:
            return path[:]
        last = path[-1]
        want = ROLE if state[last] == SCAF else (SCAF if state[last] == ROLE else None)
        if want is None:
            return None
        for v in nbs[last]:
            if v in path or state[v] != want:
                continue
            r = dfs(path + [v])
            if r is not None:
                return r
        return None

    for start in range(len(state)):
        if state[start] in (SCAF, ROLE):
            r = dfs([start])
            if r is not None:
                return r
    return None


def longest_simple_path_vertices(nbs: Tuple[Tuple[int, ...], ...]) -> int:
    """Exhaustive longest simple path length in vertices (small finite graphs)."""
    best = 0

    def dfs(v: int, visited: set, length: int) -> None:
        nonlocal best
        if length > best:
            best = length
        for w in nbs[v]:
            if w not in visited:
                visited.add(w)
                dfs(w, visited, length + 1)
                visited.remove(w)

    for start in range(len(nbs)):
        dfs(start, {start}, 1)
    return best


def gen_goal(state: Tuple[int, ...], graph: str = "path", n: int = 6, chain_len: int = 4) -> bool:
    c = gen_counts(state)
    if not (c["scaffold"] >= 3 and c["role"] >= 2):
        return False
    return alternating_chain(state, adjacency(graph, n), chain_len) is not None


def gen_count_goal(state: Tuple[int, ...]) -> bool:
    c = gen_counts(state)
    return c["scaffold"] >= 3 and c["role"] >= 2


def gen_initial(graph: str) -> Tuple[Tuple[int, ...], Tuple[int, ...], int]:
    n = 6
    if graph == "star":
        ini = [0] * n
        ini[1] = RAW
        ini[2] = RAW
        prev = [0] * n
        prev[2] = RAW
        seed = 0
    else:
        ini = [0] * n
        ini[0] = RAW
        ini[2] = RAW
        prev = [0] * n
        prev[2] = RAW
        seed = 1
    return tuple(ini), tuple(prev), seed


def con_actions(n: int, allow_grow: bool = True, allow_organize: bool = True) -> Tuple[str, ...]:
    acts: List[str] = []
    for i in range(n):
        acts.append(f"gather_{i}")
        acts.append(f"condense_{i}")
        if allow_grow:
            acts.append(f"grow_catalyst_{i}")
        if allow_organize:
            acts.append(f"organize_{i}")
        acts.append(f"disrupt_{i}")
    return tuple(sorted(acts))


def con_step(
    state: Tuple[int, ...],
    act: str,
    graph: str = "path",
    n: int = 6,
    gather_threshold: int = 2,
    condense_threshold: int = 2,
    allow_grow: bool = True,
    allow_organize: bool = True,
) -> Optional[Tuple[int, ...]]:
    adj = adjacency(graph, n)
    kind, i_s = act.rsplit("_", 1)
    i = int(i_s)
    reads = [state[j] for j in adj[i]]
    old = state[i]
    if kind == "gather":
        if old == CVAC and sum(1 for v in reads if v == CRAW) >= gather_threshold:
            new = CDOUBLE
        else:
            return None
    elif kind == "condense":
        if old == CDOUBLE and sum(1 for v in reads if v == CRAW) >= condense_threshold:
            new = CCAT
        else:
            return None
    elif kind == "grow_catalyst":
        if not allow_grow:
            return None
        if old in (CVAC, CRAW, CDOUBLE) and any(v == CCAT for v in reads):
            new = CCAT
        else:
            return None
    elif kind == "organize":
        if not allow_organize:
            return None
        if old in (CVAC, CRAW, CDOUBLE) and any(v in (CCAT, CROLE) for v in reads):
            new = CROLE
        else:
            return None
    elif kind == "disrupt":
        new = CVAC
    else:
        return None
    out = list(state)
    out[i] = new
    return tuple(out)


def con_counts(state: Tuple[int, ...]) -> Dict[str, int]:
    return {
        "raw": state.count(CRAW),
        "double": state.count(CDOUBLE),
        "catalyst": state.count(CCAT),
        "role": state.count(CROLE),
        "vacant": state.count(CVAC),
    }


def con_goal(state: Tuple[int, ...]) -> bool:
    c = con_counts(state)
    return c["catalyst"] >= 3 and c["role"] >= 2


def con_initial(graph: str) -> Tuple[Tuple[int, ...], Tuple[int, ...], int]:
    n = 6
    if graph == "star":
        ini = [0] * n
        ini[1] = CRAW
        ini[2] = CRAW
        prev = [0] * n
        prev[2] = CRAW
        seed = 0
    else:
        ini = [0] * n
        ini[0] = CRAW
        ini[2] = CRAW
        prev = [0] * n
        prev[2] = CRAW
        seed = 1
    return tuple(ini), tuple(prev), seed


# ---------------------------------------------------------------------------
# Independent adaptive topology-register model (no supplied edges)
# ---------------------------------------------------------------------------

def ada_pairs(n: int) -> Tuple[Tuple[int, int], ...]:
    return tuple((i, j) for i in range(n) for j in range(i + 1, n))


def ada_label(i: int, j: int) -> str:
    return f"{i}{j}"


def ada_edge_register_map(n: int) -> Dict[str, int]:
    return {ada_label(i, j): n + k for k, (i, j) in enumerate(ada_pairs(n))}


def ada_actions(
    n: int, allow_bond: bool = True, allow_activate: bool = True
) -> Tuple[str, ...]:
    acts: List[str] = []
    for i, j in ada_pairs(n):
        label = ada_label(i, j)
        if allow_bond:
            acts.append(f"bond_{label}")
        if allow_activate:
            acts.append(f"activate_{label}")
        acts.append(f"disrupt_edge_{label}")
    for i in range(n):
        acts.append(f"disrupt_node_{i}")
    return tuple(sorted(acts))


def ada_step(
    n: int,
    state: Tuple[int, ...],
    act: str,
    allow_bond: bool = True,
    allow_activate: bool = True,
) -> Optional[Tuple[int, ...]]:
    pair_map = {ada_label(i, j): n + k for k, (i, j) in enumerate(ada_pairs(n))}
    if act.startswith("bond_"):
        if not allow_bond:
            return None
        label = act[len("bond_"):]
        i, j = int(label[0]), int(label[1])
        e = pair_map[label]
        if state[i] == ADA_ACTIVE and state[j] == ADA_INACTIVE and state[e] == 0:
            out = list(state)
            out[e] = 1
            return tuple(out)
        return None
    if act.startswith("activate_"):
        if not allow_activate:
            return None
        label = act[len("activate_"):]
        i, j = int(label[0]), int(label[1])
        e = pair_map[label]
        if state[i] == ADA_ACTIVE and state[e] == 1:
            out = list(state)
            out[j] = ADA_ACTIVE
            return tuple(out)
        return None
    if act.startswith("disrupt_edge_"):
        label = act[len("disrupt_edge_"):]
        e = pair_map[label]
        out = list(state)
        out[e] = 0
        return tuple(out)
    if act.startswith("disrupt_node_"):
        i = int(act[len("disrupt_node_"):])
        out = list(state)
        out[i] = ADA_INACTIVE
        return tuple(out)
    return None


def ada_active_edge_pairs(
    state: Tuple[int, ...], n: int
) -> List[Tuple[int, int]]:
    return [
        (i, j)
        for k, (i, j) in enumerate(ada_pairs(n))
        if state[n + k] == 1
    ]


def ada_active_edges(state: Tuple[int, ...], n: int) -> List[str]:
    return [ada_label(i, j) for i, j in ada_active_edge_pairs(state, n)]


def ada_active_nodes(state: Tuple[int, ...], n: int) -> List[int]:
    return [i for i in range(n) if state[i] == ADA_ACTIVE]


def ada_connected_spanning(state: Tuple[int, ...], n: int) -> bool:
    adj: Dict[int, set] = {i: set() for i in range(n)}
    for i, j in ada_active_edge_pairs(state, n):
        adj[i].add(j)
        adj[j].add(i)
    seen = {0}
    stack = [0]
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return len(seen) == n


def ada_goal(state: Tuple[int, ...], n: int = 4) -> bool:
    if any(state[i] != ADA_ACTIVE for i in range(n)):
        return False
    if len(ada_active_edge_pairs(state, n)) < n - 1:
        return False
    return ada_connected_spanning(state, n)


def ada_summary(state: Tuple[int, ...], n: int) -> Dict[str, Any]:
    return {
        "state": list(state),
        "active_nodes": ada_active_nodes(state, n),
        "active_edges": ada_active_edges(state, n),
        "active_edge_count": len(ada_active_edge_pairs(state, n)),
        "connected": ada_connected_spanning(state, n),
        "goal": ada_goal(state, n),
    }


def ada_initial(
    n: int = 4,
    allow_bond: bool = True,
    allow_activate: bool = True,
    initial_active_node: int = 0,
) -> Tuple[Tuple[int, ...], Tuple[str, ...]]:
    init = [ADA_INACTIVE] * (n + len(ada_pairs(n)))
    init[initial_active_node] = ADA_ACTIVE
    return tuple(init), ada_actions(n, allow_bond, allow_activate)


def ada_path_ordered_actions(n: int, actions: Sequence[str]) -> List[str]:
    path_actions: List[str] = []
    for i in range(n - 1):
        path_actions.extend([f"bond_{i}{i+1}", f"activate_{i}{i+1}"])
    return path_actions + [a for a in actions if a not in path_actions]


def ada_enabled_actions(
    n: int, state: Tuple[int, ...], actions: Sequence[str]
) -> List[str]:
    return [a for a in actions if ada_step(n, state, a) is not None]


def _ada_connectivity_counterexample() -> Dict[str, Any]:
    """Independent recomputation of the disconnected edge-count witness."""
    n = 4
    init, actions = ada_initial(n)
    step = lambda st, a: ada_step(n, st, a)
    word = [
        "bond_01", "activate_01", "bond_12", "bond_02",
        "activate_02", "bond_03", "activate_03", "disrupt_edge_03",
    ]
    state = init
    all_enabled = True
    for act in word:
        nxt = step(state, act)
        if nxt is None:
            all_enabled = False
            break
        state = nxt
    summary = ada_summary(state, n)
    return {
        "word": word,
        "all_events_enabled": all_enabled,
        "active_nodes": summary["active_nodes"],
        "active_edges": summary["active_edges"],
        "active_edge_count": summary["active_edge_count"],
        "connected": summary["connected"],
        "goal": summary["goal"],
    }


# ---------------------------------------------------------------------------
# Exact BFS / reachability helpers (same semantics as finite local-event search)
# ---------------------------------------------------------------------------

def _bfs(
    step: Callable[[Tuple[int, ...], str], Optional[Tuple[int, ...]]],
    actions: Sequence[str],
    init: Tuple[int, ...],
    goal: Callable[[Tuple[int, ...]], bool],
    max_budget: Optional[int] = None,
) -> Dict[str, Any]:
    if goal(init):
        return {"reachable": True, "min_events": 0, "witness": [], "states_explored": 1}
    q = deque([init])
    parent: Dict[Tuple[int, ...], Tuple[Optional[Tuple[int, ...]], Optional[str]]] = {init: (None, None)}
    dist = {init: 0}
    while q:
        st = q.popleft()
        d = dist[st]
        if max_budget is not None and d >= max_budget:
            continue
        for a in actions:
            nxt = step(st, a)
            if nxt is None or nxt in parent:
                continue
            parent[nxt] = (st, a)
            dist[nxt] = d + 1
            if goal(nxt):
                word: List[str] = []
                cur = nxt
                while parent[cur][0] is not None:
                    prev, act = parent[cur]
                    word.append(act)  # type: ignore[arg-type]
                    cur = prev  # type: ignore[assignment]
                return {
                    "reachable": True,
                    "min_events": d + 1,
                    "witness": list(reversed(word)),
                    "states_explored": len(parent),
                }
            q.append(nxt)
    return {
        "reachable": False,
        "min_events": None,
        "witness": None,
        "states_explored": len(parent),
    }


def _reachable_states(
    step: Callable[[Tuple[int, ...], str], Optional[Tuple[int, ...]]],
    actions: Sequence[str],
    init: Tuple[int, ...],
    budget: int,
) -> set:
    seen = {init}
    q = deque([(init, 0)])
    while q:
        st, d = q.popleft()
        if d >= budget:
            continue
        for a in actions:
            nxt = step(st, a)
            if nxt is not None and nxt not in seen:
                seen.add(nxt)
                q.append((nxt, d + 1))
    return seen


def _run_prefix(
    step: Callable[[Tuple[int, ...], str], Optional[Tuple[int, ...]]],
    initial: Tuple[int, ...],
    prefix: Sequence[str],
) -> Tuple[Optional[Tuple[int, ...]], bool, List[Dict[str, Any]]]:
    """Execute a prefix; return (final_state, all_enabled, steps)."""
    cur: Optional[Tuple[int, ...]] = initial
    steps: List[Dict[str, Any]] = [{"step": 0, "event": None, "state": list(cur)}]
    all_enabled = True
    for k, act in enumerate(prefix, 1):
        nxt = step(cur, act) if cur is not None else None
        if nxt is None:
            all_enabled = False
            cur = None
            break
        cur = nxt
        steps.append({"step": k, "event": act, "state": list(cur)})
    return cur, all_enabled, steps


def _goal_within(
    step: Callable[[Tuple[int, ...], str], Optional[Tuple[int, ...]]],
    actions: Sequence[str],
    state: Optional[Tuple[int, ...]],
    budget: Optional[int],
    goal: Callable[[Tuple[int, ...]], bool],
) -> bool:
    if state is None or budget is None or budget < 0:
        return False
    return any(goal(x) for x in _reachable_states(step, actions, state, budget))


def _equal_cost_control(
    step: Callable[[Tuple[int, ...], str], Optional[Tuple[int, ...]]],
    actions: Sequence[str],
    initial: Tuple[int, ...],
    goal: Callable[[Tuple[int, ...]], bool],
    retained_prefix: Sequence[str],
    formed_prefix: Sequence[str],
    removed_prefix: Sequence[str],
    noop_prefix: Sequence[str],
    idle_site: int = 5,
) -> Dict[str, Any]:
    """Independently recompute the equal-cost retained/removed/no-op control."""
    empty = {
        "reachable": False,
        "min_events": None,
        "witness": None,
        "states_explored": 0,
    }

    def _total(prefix_cost: int, res: Dict[str, Any]) -> Optional[int]:
        return None if res["min_events"] is None else prefix_cost + res["min_events"]

    retained_state, retained_enabled, retained_steps = _run_prefix(
        step, initial, retained_prefix
    )
    formed_state, formed_enabled, _ = _run_prefix(step, initial, formed_prefix)
    removed_state, removed_enabled, removed_steps = _run_prefix(
        step, initial, removed_prefix
    )
    noop_state, noop_enabled, noop_steps = _run_prefix(step, initial, noop_prefix)

    retained_goal = (
        _bfs(step, actions, retained_state, goal)
        if retained_state is not None
        else dict(empty)
    )
    removed_goal = (
        _bfs(step, actions, removed_state, goal)
        if removed_state is not None
        else dict(empty)
    )
    noop_goal = (
        _bfs(step, actions, noop_state, goal)
        if noop_state is not None
        else dict(empty)
    )
    retained_total = _total(len(retained_prefix), retained_goal)
    removed_total = _total(len(removed_prefix), removed_goal)
    noop_total = _total(len(noop_prefix), noop_goal)
    matched_budget = retained_total if retained_goal["reachable"] else None
    if matched_budget is not None:
        retained_success = _goal_within(
            step, actions, retained_state, matched_budget - len(retained_prefix), goal
        )
        removed_success = _goal_within(
            step, actions, removed_state, matched_budget - len(removed_prefix), goal
        )
    else:
        retained_success = False
        removed_success = False
    idle_noop = bool(
        retained_enabled and formed_enabled and retained_state == formed_state
    )
    noop_matches_removed = noop_total == removed_total
    removed_post_eq_initial = removed_state == tuple(initial)
    noop_post_eq_initial = noop_state == tuple(initial)
    return {
        "idle_site": idle_site,
        "idle_site_initial_vacant": initial[idle_site] == VAC if idle_site < len(initial) else None,
        "retained": {
            "prefix": list(retained_prefix),
            "prefix_cost": len(retained_prefix),
            "steps": retained_steps,
            "all_events_enabled": retained_enabled,
            "idle_disrupt_noop": idle_noop,
            "formed_state_after_forming_prefix": (
                list(formed_state) if formed_state is not None else None
            ),
            "post_state": list(retained_state) if retained_state is not None else None,
            "post_prefix_goal": dict(retained_goal),
            "post_prefix_goal_min": retained_goal["min_events"],
            "total_min_from_start": retained_total,
            "goal_success_at_matched_budget": retained_success,
        },
        "removed": {
            "prefix": list(removed_prefix),
            "prefix_cost": len(removed_prefix),
            "steps": removed_steps,
            "all_events_enabled": removed_enabled,
            "post_state": list(removed_state) if removed_state is not None else None,
            "post_equals_initial": removed_post_eq_initial,
            "post_prefix_goal": dict(removed_goal),
            "post_prefix_goal_min": removed_goal["min_events"],
            "total_min_from_start": removed_total,
            "goal_success_at_matched_budget": removed_success,
        },
        "equal_prefix_cost": len(retained_prefix) == len(removed_prefix),
        "matched_equal_prefix_budget": matched_budget,
        "retained_post_goal_min": retained_goal["min_events"],
        "removed_post_goal_min": removed_goal["min_events"],
        "retained_total_min": retained_total,
        "removed_total_min": removed_total,
        "goal_success_at_matched_budget": {
            "retained": retained_success,
            "removed": removed_success,
        },
        "noop_initial_control": {
            "prefix": list(noop_prefix),
            "prefix_cost": len(noop_prefix),
            "steps": noop_steps,
            "all_events_enabled": noop_enabled,
            "post_state": list(noop_state) if noop_state is not None else None,
            "post_equals_initial": noop_post_eq_initial,
            "post_prefix_goal": dict(noop_goal),
            "post_prefix_goal_min": noop_goal["min_events"],
            "total_min_from_start": noop_total,
            "matches_removed_total": noop_matches_removed,
        },
        "noop_total_min": noop_total,
        "noop_equals_removed_total": noop_matches_removed,
    }


def _recovery(
    step: Callable[[Tuple[int, ...], str], Optional[Tuple[int, ...]]],
    actions: Sequence[str],
    init: Tuple[int, ...],
    witness: Optional[List[str]],
    goal: Callable[[Tuple[int, ...]], bool],
    n: int,
    structure_values: Iterable[int],
) -> List[Dict[str, Any]]:
    if witness is None:
        return []
    final = init
    for a in witness:
        nxt = step(final, a)
        if nxt is None:
            raise RuntimeError(f"disabled witness action {a}")
        final = nxt
    rec: List[Dict[str, Any]] = []
    allowed = set(structure_values)
    for i in range(n):
        if final[i] in allowed:
            dmg = step(final, f"disrupt_{i}")
            rep = _bfs(step, actions, dmg, goal)
            rec.append(
                {
                    "site": i,
                    "value": final[i],
                    "recoverable": rep["reachable"],
                    "min_repair_events": rep["min_events"],
                    "repair_witness": rep["witness"],
                }
            )
    return rec


def _gen_trace(
    step: Callable[[Tuple[int, ...], str], Optional[Tuple[int, ...]]],
    init: Tuple[int, ...],
    witness: List[str],
    goal: Callable[[Tuple[int, ...]], bool],
    nbs: Tuple[Tuple[int, ...], ...],
) -> Dict[str, Any]:
    st = init
    steps = [
        {
            "step": 0,
            "event": None,
            "state": list(st),
            **gen_counts(st),
            "chain": alternating_chain(st, nbs),
        }
    ]
    organized = [gen_counts(st)["scaffold"] + gen_counts(st)["role"]]
    for k, a in enumerate(witness, 1):
        nxt = step(st, a)
        if nxt is None:
            raise RuntimeError(f"disabled witness action {a}")
        st = nxt
        c = gen_counts(st)
        organized.append(c["scaffold"] + c["role"])
        steps.append(
            {
                "step": k,
                "event": a,
                "state": list(st),
                **c,
                "chain": alternating_chain(st, nbs),
            }
        )
    return {
        "steps": steps,
        "organized_counts": organized,
        "strictly_cumulative": all(
            organized[i + 1] == organized[i] + 1 for i in range(len(organized) - 1)
        ),
        "final_goal": goal(st),
    }


def _con_trace(
    step: Callable[[Tuple[int, ...], str], Optional[Tuple[int, ...]]],
    init: Tuple[int, ...],
    witness: List[str],
    goal: Callable[[Tuple[int, ...]], bool],
) -> Dict[str, Any]:
    st = init
    steps = [{"step": 0, "event": None, "state": list(st), **con_counts(st)}]
    for k, a in enumerate(witness, 1):
        nxt = step(st, a)
        if nxt is None:
            raise RuntimeError(f"disabled witness action {a}")
        st = nxt
        steps.append({"step": k, "event": a, "state": list(st), **con_counts(st)})
    return {"steps": steps, "final_goal": goal(st)}


# ---------------------------------------------------------------------------
# Independent all-reachable recovery and delayed-projection computations
# ---------------------------------------------------------------------------

def _reachable_distances_full(
    step: Callable[[Tuple[int, ...], str], Optional[Tuple[int, ...]]],
    actions: Sequence[str],
    init: Tuple[int, ...],
) -> Dict[Tuple[int, ...], int]:
    dist: Dict[Tuple[int, ...], int] = {init: 0}
    q = deque([init])
    while q:
        st = q.popleft()
        d = dist[st]
        for a in actions:
            nxt = step(st, a)
            if nxt is None or nxt in dist:
                continue
            dist[nxt] = d + 1
            q.append(nxt)
    return dist


def _all_reachable_goal_damage_recovery(
    step: Callable[[Tuple[int, ...], str], Optional[Tuple[int, ...]]],
    actions: Sequence[str],
    init: Tuple[int, ...],
    goal: Callable[[Tuple[int, ...]], bool],
    n: int,
    alphabet_size: int,
    active_values: Sequence[int],
    example_limit: int = 5,
    highlight: Sequence[Tuple[Tuple[int, ...], int]] = (),
) -> Dict[str, Any]:
    """Independent all-reachable goal-site damage recovery boundary."""
    reach_dist = _reachable_distances_full(step, actions, init)
    reachable_states = sorted(reach_dist)
    goal_states = [st for st in reachable_states if goal(st)]
    all_states = list(itertools.product(range(alphabet_size), repeat=n))
    all_goal_states = [st for st in all_states if goal(st)]
    if all_goal_states:
        rev: Dict[Tuple[int, ...], set] = {}
        for st in all_states:
            for act in actions:
                nxt = step(st, act)
                if nxt is not None and nxt != st:
                    rev.setdefault(nxt, set()).add(st)
        dist: Dict[Tuple[int, ...], int] = {g: 0 for g in all_goal_states}
        q: deque = deque(all_goal_states)
        while q:
            st = q.popleft()
            d = dist[st] + 1
            for prev in rev.get(st, ()):
                if prev not in dist:
                    dist[prev] = d
                    q.append(prev)
    else:
        dist = {}

    active_set = set(active_values)
    total_cases = 0
    cost1_cases = 0
    gt1_cases = 0
    unrecoverable_cases = 0
    max_cost: Optional[int] = None
    raw_examples: List[Tuple[List[int], int, int]] = []
    for g in goal_states:
        for site, value in enumerate(g):
            if value not in active_set:
                continue
            total_cases += 1
            damaged = step(g, f"disrupt_{site}")
            if damaged is None or damaged not in dist:
                unrecoverable_cases += 1
                continue
            d = dist[damaged]
            max_cost = d if max_cost is None else max(max_cost, d)
            if d == 1:
                cost1_cases += 1
            elif d > 1:
                gt1_cases += 1
                raw_examples.append((list(g), site, d))

    raw_examples.sort()
    selected: List[Tuple[List[int], int, int]] = []
    for goal_state, site in highlight:
        match = next(
            (
                item
                for item in raw_examples
                if item[0] == list(goal_state) and item[1] == site
            ),
            None,
        )
        if match is not None and match not in selected:
            selected.append(match)
    for item in raw_examples:
        if len(selected) >= example_limit:
            break
        if item not in selected:
            selected.append(item)

    examples: List[Dict[str, Any]] = []
    for goal_state, site, d in selected[:example_limit]:
        damaged = step(tuple(goal_state), f"disrupt_{site}")
        repair = (
            _bfs(step, actions, damaged, goal)
            if damaged is not None
            else {"reachable": False, "min_events": None, "witness": None}
        )
        examples.append(
            {
                "goal_state": list(goal_state),
                "disrupted_site": site,
                "damaged_state": list(damaged) if damaged is not None else None,
                "min_repair_events": d,
                "repair_witness": repair["witness"],
                "repair_witness_reaches_goal": bool(repair["reachable"]),
            }
        )

    if total_cases == 0:
        all_recover_in_1: Optional[bool] = None
    else:
        all_recover_in_1 = bool(gt1_cases == 0 and unrecoverable_cases == 0)
    return {
        "alphabet_size": alphabet_size,
        "active_structure_values": list(active_values),
        "reachable_states_from_initial": len(reachable_states),
        "reachable_goal_states": len(goal_states),
        "full_state_space_goal_states": len(all_goal_states),
        "total_cases": total_cases,
        "cost1_cases": cost1_cases,
        "more_than_1_cases": gt1_cases,
        "unrecoverable_cases": unrecoverable_cases,
        "max_repair_cost": max_cost,
        "all_recover_in_1": all_recover_in_1,
        "example_gt1_witnesses": examples,
        "example_limit": example_limit,
    }


def _projection_expected() -> Dict[str, Any]:
    """Independently recompute the condensation delayed-projection evidence."""
    projection_map = {0: 0, 1: 1, 2: 0, 3: 2, 4: 3}

    def project(state: Sequence[int]) -> Tuple[int, ...]:
        return tuple(projection_map[int(v)] for v in state)

    def transition_edges(
        step: Callable[[Tuple[int, ...], str], Optional[Tuple[int, ...]]],
        actions: Sequence[str],
        dist: Dict[Tuple[int, ...], int],
        project_states: bool,
    ) -> Tuple[set, int]:
        edges: set = set()
        hidden = 0
        for st in dist:
            src = project(st) if project_states else st
            for act in actions:
                nxt = step(st, act)
                if nxt is None:
                    continue
                dst = project(nxt) if project_states else nxt
                if dst == src:
                    hidden += 1
                elif nxt != st:
                    edges.add((src, dst))
        return edges, hidden

    per_graph: Dict[str, Any] = {}
    for graph in GRAPHS:
        g_init, _, _ = gen_initial(graph)
        c_init, _, _ = con_initial(graph)
        g_acts = gen_actions(6)
        gn_acts = gen_actions(6, allow_catalyze=False)
        c_acts = con_actions(6)
        g_step = lambda st, a, g=graph: gen_step(st, a, g, 6)
        gn_step = lambda st, a, g=graph: gen_step(
            st, a, g, 6, allow_catalyze=False
        )
        c_step = lambda st, a, g=graph: con_step(st, a, g, 6)
        gd = _reachable_distances_full(g_step, g_acts, g_init)
        gnd = _reachable_distances_full(gn_step, gn_acts, g_init)
        cd = _reachable_distances_full(c_step, c_acts, c_init)
        projected_states = {project(st) for st in cd}
        gen_edges, gen_hidden = transition_edges(g_step, g_acts, gd, False)
        genc_edges, genc_hidden = transition_edges(gn_step, gn_acts, gnd, False)
        con_edges, con_hidden = transition_edges(c_step, c_acts, cd, True)

        g_profiles: Dict[Tuple[int, int], int] = {}
        for st, d in gd.items():
            key = (st.count(SCAF), st.count(ROLE))
            g_profiles[key] = min(g_profiles.get(key, 10 ** 9), d)
        c_profiles: Dict[Tuple[int, int], int] = {}
        for st, d in cd.items():
            key = (st.count(CCAT), st.count(CROLE))
            c_profiles[key] = min(c_profiles.get(key, 10 ** 9), d)
        keys = sorted(set(g_profiles) | set(c_profiles))
        profile_rows: List[Dict[str, Any]] = []
        nonempty = 0
        extra_values = set()
        all_nonempty_extra_one = True
        for key in keys:
            g_min = g_profiles.get(key)
            c_min = c_profiles.get(key)
            extra = (
                c_min - g_min
                if g_min is not None and c_min is not None
                else None
            )
            profile_rows.append(
                {
                    "scaffold_or_catalyst_count": key[0],
                    "role_count": key[1],
                    "generational_min_events": g_min,
                    "condensation_min_events": c_min,
                    "extra_events": extra,
                }
            )
            if key != (0, 0):
                nonempty += 1
                if extra is not None:
                    extra_values.add(extra)
                if extra != 1:
                    all_nonempty_extra_one = False
        gen_count_goal_min = min(
            (
                d
                for st, d in gd.items()
                if st.count(SCAF) >= 3 and st.count(ROLE) >= 2
            ),
            default=None,
        )
        con_goal_min = min(
            (d for st, d in cd.items() if con_goal(st)), default=None
        )
        per_graph[graph] = {
            "generational_reachable_states": len(gd),
            "generational_no_catalyze_reachable_states": len(gnd),
            "condensation_reachable_states": len(cd),
            "projected_condensation_reachable_states": len(projected_states),
            "projected_states_equal_generational": projected_states == set(gd),
            "projected_states_equal_generational_no_catalyze": projected_states
            == set(gnd),
            "generational_transition_edges": len(gen_edges),
            "generational_no_catalyze_transition_edges": len(genc_edges),
            "projected_condensation_transition_edges": len(con_edges),
            "projected_transition_relation_equals_generational_no_catalyze": con_edges
            == genc_edges,
            "projected_transition_relation_equals_generational_full": con_edges
            == gen_edges,
            "generational_full_extra_catalyze_transitions": len(
                gen_edges - genc_edges
            ),
            "hidden_projected_unchanged_condensation_transitions": con_hidden,
            "hidden_unchanged_generational_transitions": gen_hidden,
            "hidden_unchanged_generational_no_catalyze_transitions": genc_hidden,
            "organization_profiles_total": len(profile_rows),
            "organization_profiles_nonempty": nonempty,
            "organization_profile_extra_cost_values": sorted(extra_values),
            "all_nonempty_profiles_extra_one_event": all_nonempty_extra_one,
            "min_generational_count_only_goal_events": gen_count_goal_min,
            "min_condensation_goal_events": con_goal_min,
            "goal_extra_cost_events": (
                con_goal_min - gen_count_goal_min
                if con_goal_min is not None and gen_count_goal_min is not None
                else None
            ),
            "organization_profile_rows": profile_rows,
        }
    all_match_nocat = all(
        v["projected_transition_relation_equals_generational_no_catalyze"]
        for v in per_graph.values()
    )
    all_extra_one = all(
        v["all_nonempty_profiles_extra_one_event"]
        and v["goal_extra_cost_events"] == 1
        for v in per_graph.values()
    )
    return {
        "classification": CON_MECHANISM_CLASSIFICATION,
        "independent_organizational_mechanism": False,
        "projection_map": {
            "VAC": {
                "condensation_value": 0,
                "generational_value": 0,
                "label": "vacant",
            },
            "RAW": {
                "condensation_value": 1,
                "generational_value": 1,
                "label": "raw",
            },
            "DOUBLE": {
                "condensation_value": 2,
                "generational_value": 0,
                "label": "projected_to_vacant",
            },
            "CAT": {
                "condensation_value": 3,
                "generational_value": 2,
                "label": "projected_to_scaffold",
            },
            "ROLE": {
                "condensation_value": 4,
                "generational_value": 3,
                "label": "projected_to_role",
            },
            "numeric_mapping": {str(k): v for k, v in projection_map.items()},
        },
        "per_graph": per_graph,
        "all_graphs_projected_transition_relation_equals_generational_no_catalyze": all_match_nocat,
        "all_graphs_nonempty_profiles_extra_one_event": all_extra_one,
        "extra_cost_per_organized_projection": 1,
        "goal_cost_comparison": {
            "generational_count_only_goal_min_events": 5,
            "condensation_goal_min_events": 6,
            "extra_events": 1,
        },
    }


def _ada_equal_cost_control(
    n: int,
    init: Tuple[int, ...],
    actions: Sequence[str],
    step: Callable[[Tuple[int, ...], str], Optional[Tuple[int, ...]]],
    goal_fn: Callable[[Tuple[int, ...]], bool],
    retained_prefix: Sequence[str] = ADA_PREFIX_RETAINED,
    formed_prefix: Sequence[str] = ("bond_01",),
    removed_prefix: Sequence[str] = ADA_PREFIX_REMOVED,
    noop_prefix: Sequence[str] = ADA_PREFIX_NOOP,
    idle_edge: str = "23",
) -> Dict[str, Any]:
    idle_site = ada_edge_register_map(n)[idle_edge]

    def total(prefix_cost: int, res: Dict[str, Any]) -> Optional[int]:
        return None if res["min_events"] is None else prefix_cost + res["min_events"]

    retained_state, retained_enabled, retained_steps = _run_prefix(
        step, init, retained_prefix
    )
    formed_state, formed_enabled, _ = _run_prefix(step, init, formed_prefix)
    removed_state, removed_enabled, removed_steps = _run_prefix(
        step, init, removed_prefix
    )
    noop_state, noop_enabled, noop_steps = _run_prefix(step, init, noop_prefix)
    empty = {"reachable": False, "min_events": None, "witness": None, "states_explored": 0}
    retained_goal = (
        _bfs(step, actions, retained_state, goal_fn)
        if retained_state is not None
        else dict(empty)
    )
    removed_goal = (
        _bfs(step, actions, removed_state, goal_fn)
        if removed_state is not None
        else dict(empty)
    )
    noop_goal = (
        _bfs(step, actions, noop_state, goal_fn)
        if noop_state is not None
        else dict(empty)
    )
    retained_total = total(len(retained_prefix), retained_goal)
    removed_total = total(len(removed_prefix), removed_goal)
    noop_total = total(len(noop_prefix), noop_goal)
    matched_budget = retained_total if retained_goal["reachable"] else None
    if matched_budget is not None:
        retained_success = _goal_within(
            step, actions, retained_state, matched_budget - len(retained_prefix), goal_fn
        )
        removed_success = _goal_within(
            step, actions, removed_state, matched_budget - len(removed_prefix), goal_fn
        )
    else:
        retained_success = False
        removed_success = False
    idle_noop = bool(
        retained_enabled and formed_enabled and retained_state == formed_state
    )
    noop_matches_removed = noop_total == removed_total

    def edge_labels(state: Optional[Tuple[int, ...]]) -> Optional[List[str]]:
        return ada_active_edges(state, n) if state is not None else None

    def node_labels(state: Optional[Tuple[int, ...]]) -> Optional[List[int]]:
        return ada_active_nodes(state, n) if state is not None else None

    return {
        "idle_site": idle_site,
        "idle_edge": idle_edge,
        "idle_site_initial_off": init[idle_site] == 0,
        "retained_post_active_edges": edge_labels(retained_state),
        "retained_post_active_nodes": node_labels(retained_state),
        "removed_post_active_edges": edge_labels(removed_state),
        "removed_post_active_nodes": node_labels(removed_state),
        "noop_post_active_edges": edge_labels(noop_state),
        "retained": {
            "prefix": list(retained_prefix),
            "prefix_cost": len(retained_prefix),
            "steps": retained_steps,
            "all_events_enabled": retained_enabled,
            "idle_disrupt_noop": idle_noop,
            "formed_state_after_forming_prefix": (
                list(formed_state) if formed_state is not None else None
            ),
            "post_state": list(retained_state) if retained_state is not None else None,
            "post_prefix_goal": dict(retained_goal),
            "post_prefix_goal_min": retained_goal["min_events"],
            "total_min_from_start": retained_total,
            "goal_success_at_matched_budget": retained_success,
        },
        "removed": {
            "prefix": list(removed_prefix),
            "prefix_cost": len(removed_prefix),
            "steps": removed_steps,
            "all_events_enabled": removed_enabled,
            "post_state": list(removed_state) if removed_state is not None else None,
            "post_equals_initial": removed_state == tuple(init),
            "post_prefix_goal": dict(removed_goal),
            "post_prefix_goal_min": removed_goal["min_events"],
            "total_min_from_start": removed_total,
            "goal_success_at_matched_budget": removed_success,
        },
        "noop_initial_control": {
            "prefix": list(noop_prefix),
            "prefix_cost": len(noop_prefix),
            "steps": noop_steps,
            "all_events_enabled": noop_enabled,
            "post_state": list(noop_state) if noop_state is not None else None,
            "post_equals_initial": noop_state == tuple(init),
            "post_prefix_goal": dict(noop_goal),
            "post_prefix_goal_min": noop_goal["min_events"],
            "total_min_from_start": noop_total,
            "matches_removed_total": noop_matches_removed,
        },
        "equal_prefix_cost": len(retained_prefix) == len(removed_prefix),
        "matched_equal_prefix_budget": matched_budget,
        "retained_post_goal_min": retained_goal["min_events"],
        "removed_post_goal_min": removed_goal["min_events"],
        "retained_total_min": retained_total,
        "removed_total_min": removed_total,
        "goal_success_at_matched_budget": {
            "retained": retained_success,
            "removed": removed_success,
        },
        "noop_total_min": noop_total,
        "noop_equals_removed_total": noop_matches_removed,
    }


def _ada_trace(
    step: Callable[[Tuple[int, ...], str], Optional[Tuple[int, ...]]],
    init: Tuple[int, ...],
    witness: Sequence[str],
    n: int,
) -> Dict[str, Any]:
    state = init
    steps = [{"step": 0, "event": None, **ada_summary(state, n)}]
    organized = [len(ada_active_nodes(state, n)) + len(ada_active_edge_pairs(state, n))]
    for k, act in enumerate(witness, 1):
        nxt = step(state, act)
        if nxt is None:
            raise RuntimeError(f"disabled adaptive witness action {act}")
        state = nxt
        summary = ada_summary(state, n)
        steps.append({"step": k, "event": act, **summary})
        organized.append(len(summary["active_nodes"]) + summary["active_edge_count"])
    return {
        "steps": steps,
        "organized_site_counts": organized,
        "strictly_cumulative": all(
            organized[i + 1] == organized[i] + 1 for i in range(len(organized) - 1)
        ),
        "final_goal": ada_goal(state, n),
    }


def _expected_adaptive() -> Dict[str, Any]:
    n = 4
    init, actions = ada_initial(n)
    step = lambda st, a: ada_step(n, st, a)
    goal_fn = lambda st: ada_goal(st, n)
    path_actions = ada_path_ordered_actions(n, actions)
    optimal = _bfs(step, path_actions, init, goal_fn)
    path_state, path_enabled, path_steps = _run_prefix(step, init, ADA_PATH_WITNESS)
    path_final = ada_summary(path_state, n) if path_state is not None else None
    trace = _ada_trace(step, init, ADA_PATH_WITNESS, n)

    zero_init = tuple(0 for _ in range(len(init)))
    prevented_optimal = _bfs(step, actions, zero_init, goal_fn)

    removed_state, removed_enabled, removed_steps = _run_prefix(
        step, init, ADA_PREFIX_REMOVED
    )
    removed_remaining = (
        _bfs(step, path_actions, removed_state, goal_fn)
        if removed_state is not None
        else {"reachable": False, "min_events": None, "witness": None, "states_explored": 0}
    )
    removed_total = (
        None
        if removed_remaining["min_events"] is None
        else len(ADA_PREFIX_REMOVED) + removed_remaining["min_events"]
    )
    ecc = _ada_equal_cost_control(n, init, actions, step, goal_fn)

    # Causal accessibility analysis.
    initial_enabled = ada_enabled_actions(n, init, actions)
    initial_activate = [a for a in initial_enabled if a.startswith("activate_")]
    initial_bond = [a for a in initial_enabled if a.startswith("bond_")]
    no_bond_actions = [a for a in actions if not a.startswith("bond_")]
    no_bond_dist: Dict[Tuple[int, ...], int] = {init: 0}
    q: deque = deque([init])
    while q:
        st = q.popleft()
        for act in no_bond_actions:
            nxt = step(st, act)
            if nxt is not None and nxt not in no_bond_dist:
                no_bond_dist[nxt] = no_bond_dist[st] + 1
                q.append(nxt)
    no_bond_states = sorted(no_bond_dist)
    no_bond_max_nodes = max(
        (len(ada_active_nodes(st, n)) for st in no_bond_states), default=0
    )
    no_bond_enabled_activate: List[str] = []
    for st in no_bond_states:
        no_bond_enabled_activate.extend(
            a for a in ada_enabled_actions(n, st, actions) if a.startswith("activate_")
        )
    full_dist = _reachable_distances_full(step, actions, init)
    zero_edge_states = [st for st in full_dist if not ada_active_edge_pairs(st, n)]
    zero_edge_enabled_activate = [
        a
        for st in zero_edge_states
        for a in ada_enabled_actions(n, st, actions)
        if a.startswith("activate_")
    ]
    trace_states = [init]
    cur = init
    for act in ADA_PATH_WITNESS:
        nxt = step(cur, act)
        if nxt is None:
            raise RuntimeError(f"adaptive witness disabled at {act}")
        cur = nxt
        trace_states.append(cur)
    edge_steps: List[Dict[str, Any]] = []
    edge_map = ada_edge_register_map(n)
    for idx, act in enumerate(ADA_PATH_WITNESS):
        if not act.startswith("bond_"):
            continue
        pre = trace_states[idx]
        post = trace_states[idx + 1]
        label = act[len("bond_"):]
        i, j = int(label[0]), int(label[1])
        activate_name = f"activate_{label}"
        activation_state = step(post, activate_name)
        e_site = edge_map[label]
        edge_persists = bool(
            post[e_site] == 1
            and all(trace_states[k][e_site] == 1 for k in range(idx + 1, len(trace_states)))
        )
        edge_steps.append(
            {
                "bond_event": act,
                "edge": label,
                "source_node": i,
                "target_node": j,
                "source_active_before": pre[i] == 1,
                "target_inactive_before": pre[j] == 0,
                "edge_off_before": pre[e_site] == 0,
                "edge_on_after": post[e_site] == 1,
                "activate_enabled_before_bond": step(pre, activate_name) is not None,
                "activate_enabled_after_bond": activation_state is not None,
                "activation_writes_new_node_active": bool(
                    activation_state is not None
                    and post[j] == 0
                    and activation_state[j] == 1
                ),
                "edge_persists_to_final_goal_state": edge_persists,
            }
        )
    causal = {
        "initial_active_nodes": ada_active_nodes(init, n),
        "initial_active_edges": ada_active_edges(init, n),
        "initial_enabled_activate_events": initial_activate,
        "initial_enabled_bond_events": initial_bond,
        "reachable_states_from_initial": len(full_dist),
        "states_reachable_without_any_bond_event": len(no_bond_states),
        "max_active_nodes_without_any_bond_event": no_bond_max_nodes,
        "no_bond_states_enabled_activate_events": no_bond_enabled_activate,
        "zero_active_edge_reachable_states": len(zero_edge_states),
        "zero_edge_states_enabled_activate_events": zero_edge_enabled_activate,
        "no_activation_before_edge_formation": bool(
            not initial_activate
            and not no_bond_enabled_activate
            and no_bond_max_nodes <= 1
        ),
        "each_new_persistent_edge_enables_activation": bool(
            edge_steps
            and all(
                e["activate_enabled_after_bond"]
                and not e["activate_enabled_before_bond"]
                and e["activation_writes_new_node_active"]
                and e["edge_persists_to_final_goal_state"]
                for e in edge_steps
            )
        ),
        "edge_formation_steps": edge_steps,
    }

    # Rule variants.
    rule_variants: Dict[str, Any] = {}
    for label, kwargs in (
        ("bond_disabled", {"allow_bond": False}),
        ("activate_disabled", {"allow_activate": False}),
    ):
        var_init, var_actions = ada_initial(
            n,
            allow_bond=kwargs.get("allow_bond", True),
            allow_activate=kwargs.get("allow_activate", True),
        )
        var_step = lambda st, a, kw=kwargs: ada_step(n, st, a, **kw)
        res = _bfs(var_step, var_actions, var_init, goal_fn)
        rule_variants[label] = {
            "allow_bond": kwargs.get("allow_bond", True),
            "allow_activate": kwargs.get("allow_activate", True),
            "goal_reachable": res["reachable"],
            "min_events": res["min_events"],
            "witness": res["witness"],
            "states_explored": res["states_explored"],
        }
    post_variant, enabled_variant, _ = _run_prefix(step, init, ADA_PREFIX_REMOVED)
    remaining_variant = (
        _bfs(step, actions, post_variant, goal_fn)
        if post_variant is not None
        else {"reachable": False, "min_events": None, "witness": None, "states_explored": 0}
    )
    rule_variants["disrupt_edge_returns_to_initial"] = {
        "prefix": list(ADA_PREFIX_REMOVED),
        "prefix_cost": len(ADA_PREFIX_REMOVED),
        "all_events_enabled": enabled_variant,
        "post_equals_initial": post_variant == tuple(init),
        "remaining_goal": dict(remaining_variant),
        "total_min": (
            None
            if remaining_variant["min_events"] is None
            else len(ADA_PREFIX_REMOVED) + remaining_variant["min_events"]
        ),
    }
    orient_init, orient_actions = ada_initial(n, initial_active_node=n - 1)
    orient_res = _bfs(step, orient_actions, orient_init, goal_fn)
    rule_variants["initial_only_highest_index_active"] = {
        "initial_active_node": n - 1,
        "goal_reachable": orient_res["reachable"],
        "min_events": orient_res["min_events"],
        "witness": orient_res["witness"],
        "states_explored": orient_res["states_explored"],
    }

    # Scale study n=4..7.
    rows: List[Dict[str, Any]] = []
    for nv in (4, 5, 6, 7):
        v_init, v_actions = ada_initial(nv)
        v_step = lambda st, a, nvv=nv: ada_step(nvv, st, a)
        v_goal = lambda st, nvv=nv: ada_goal(st, nvv)
        v_path = ada_path_ordered_actions(nv, v_actions)
        schedule: List[str] = []
        for i in range(nv - 1):
            schedule.extend([f"bond_{i}{i+1}", f"activate_{i}{i+1}"])
        final, all_enabled, _ = _run_prefix(v_step, v_init, schedule)
        expected = 2 * (nv - 1)
        summary = ada_summary(final, nv) if final is not None else None
        new_nodes = (
            sum(1 for i in range(nv) if v_init[i] == 0 and final[i] == 1)
            if final is not None
            else 0
        )
        new_edges = (
            sum(
                1
                for k in range(len(ada_pairs(nv)))
                if v_init[nv + k] == 0 and final[nv + k] == 1
            )
            if final is not None
            else 0
        )
        row: Dict[str, Any] = {
            "n": nv,
            "schedule": schedule,
            "schedule_kind": "path_chain",
            "event_count": len(schedule),
            "expected_min_events": expected,
            "lower_bound_new_node_sites": nv - 1,
            "lower_bound_new_edge_sites": nv - 1,
            "lower_bound_events": expected,
            "new_active_node_sites_in_final": new_nodes,
            "new_active_edge_sites_in_final": new_edges,
            "all_events_enabled": all_enabled,
            "achieved_active_nodes": summary["active_nodes"] if summary else None,
            "achieved_active_edges": summary["active_edges"] if summary else None,
            "achieved_active_edge_count": summary["active_edge_count"] if summary else None,
            "achieved_connected": summary["connected"] if summary else None,
            "achieved_goal": summary["goal"] if summary else None,
            "schedule_optimal": bool(
                all_enabled
                and len(schedule) == expected
                and summary is not None
                and summary["goal"]
            ),
        }
        if nv in (4, 5):
            bfs = _bfs(v_step, v_path, v_init, v_goal)
            row["exact_bfs_checked"] = True
            row["exact_bfs_min_events"] = bfs["min_events"]
            row["exact_bfs_witness"] = bfs["witness"]
            row["exact_bfs_states_explored"] = bfs["states_explored"]
            row["exact_bfs_matches_lower_bound"] = bool(
                bfs["reachable"] and bfs["min_events"] == expected
            )
        else:
            row["exact_bfs_checked"] = False
            row["exact_bfs_min_events"] = None
            row["exact_bfs_witness"] = None
            row["exact_bfs_states_explored"] = None
            row["exact_bfs_matches_lower_bound"] = None
        rows.append(row)
    exact_n4 = next(r for r in rows if r["n"] == 4)
    exact_n5 = next(r for r in rows if r["n"] == 5)
    scale = {
        "study": ADA_SCALE_STUDY,
        "min_events_formula": "2*(n-1)",
        "rows": rows,
        "checks_total": len(rows),
        "all_schedules_optimal": all(r["schedule_optimal"] for r in rows),
        "exact_bfs_confirmations": [exact_n4, exact_n5],
        "exact_n4_bfs_check": {
            "n": 4,
            "reachable": exact_n4["exact_bfs_min_events"] is not None,
            "min_events": exact_n4["exact_bfs_min_events"],
            "witness": exact_n4["exact_bfs_witness"],
            "states_explored": exact_n4["exact_bfs_states_explored"],
            "state_space_bits": 10,
            "state_space_size": 1024,
            "expected_min_events": 6,
            "matches": bool(exact_n4["exact_bfs_matches_lower_bound"]),
        },
        "exact_n5_bfs_check": {
            "n": 5,
            "reachable": exact_n5["exact_bfs_min_events"] is not None,
            "min_events": exact_n5["exact_bfs_min_events"],
            "witness": exact_n5["exact_bfs_witness"],
            "states_explored": exact_n5["exact_bfs_states_explored"],
            "expected_min_events": 8,
            "matches": bool(exact_n5["exact_bfs_matches_lower_bound"]),
        },
    }
    return {
        "study": ADA_STUDY,
        "rule_summary": ADA_RULE_SUMMARY,
        "goal": ADA_GOAL,
        "n": n,
        "site_layout": {
            "node_sites": list(range(n)),
            "edge_register_sites": ada_edge_register_map(n),
            "total_sites": len(init),
            "state_space_bits": len(init),
            "state_space_size": 2 ** len(init),
        },
        "initial": {"state": list(init), **{k: v for k, v in ada_summary(init, n).items() if k != "state"}},
        "intact": {
            "optimal": optimal,
            "path_witness": list(ADA_PATH_WITNESS),
            "path_witness_cost": len(ADA_PATH_WITNESS),
            "path_witness_all_events_enabled": path_enabled,
            "path_witness_steps": path_steps,
            "path_witness_final": path_final,
            "growth_trace": trace,
        },
        "prevented": {
            "initial": list(zero_init),
            "initial_no_active_node": all(v == 0 for v in zero_init),
            "optimal": prevented_optimal,
        },
        "removed": {
            "prefix": list(ADA_PREFIX_REMOVED),
            "prefix_cost": len(ADA_PREFIX_REMOVED),
            "steps": removed_steps,
            "all_events_enabled": removed_enabled,
            "post_state": list(removed_state) if removed_state is not None else None,
            "post_equals_initial": removed_state == tuple(init),
            "remaining_goal": removed_remaining,
            "total_min": removed_total,
        },
        "equal_cost_control": ecc,
        "causal_accessibility": causal,
        "rule_variants": rule_variants,
        "scale": scale,
    }


# ---------------------------------------------------------------------------
# Independent expected structures
# ---------------------------------------------------------------------------

def _gen_schedule(L: int) -> List[str]:
    """Explicit local schedule for even alternating chain length L >= 4."""
    if L == 4:
        return ["nucleate_1", "role_2", "catalyze_3", "role_4", "grow_0"]
    if L < 6 or L % 2 != 0:
        raise ValueError("scale study supports even chain lengths L>=4")
    return ["nucleate_1", "role_0", "role_2"] + [
        ("catalyze_" if site % 2 == 1 else "role_") + str(site)
        for site in range(3, L)
    ]


def _gen_eval_schedule(graph: str, n: int, L: int, word: Sequence[str]) -> Dict[str, Any]:
    state: Optional[Tuple[int, ...]] = tuple(
        RAW if i in (0, 2) else VAC for i in range(n)
    )
    ok = True
    for act in word:
        nxt = gen_step(state, act, graph, n)
        if nxt is None:
            ok = False
            break
        state = nxt
    c = gen_counts(state)
    chain = alternating_chain(state, adjacency(graph, n), L)
    return {
        "achieved": bool(
            ok and chain is not None and c["scaffold"] >= 3 and c["role"] >= 2
        ),
        "achieved_counts": {"scaffold": c["scaffold"], "role": c["role"]},
        "chain": chain,
        "final_state": list(state),
    }


def _gen_scale_counterexample(
    name: str, n: int, L: int, old_formula_min: int
) -> Dict[str, Any]:
    word = _gen_schedule(L)
    by_graph = {
        g: _gen_eval_schedule(g, n, L, word) for g in ("path", "cycle")
    }
    return {
        "name": name,
        "graphs": ["path", "cycle"],
        "n": n,
        "chain_length": L,
        "events": word,
        "event_count": len(word),
        "expected_min_events": max(L, 5),
        "old_formula_min_events": old_formula_min,
        "old_capacity_n_ge_L_plus_2": n >= L + 2,
        "achieved_by_graph": by_graph,
        "achieved": all(v["achieved"] for v in by_graph.values()),
    }


def _star_witness_expected() -> Dict[str, Any]:
    """Independently simulate the star6 role-scaffold adjacency witness."""
    ini, _, _ = gen_initial("star")
    nbs = adjacency("star", 6)
    step = lambda st, a: gen_step(st, a, "star", 6)
    final, enabled, steps = _run_prefix(step, ini, STAR_WITNESS_WORD)
    roles = [i for i, v in enumerate(final) if v == ROLE] if final is not None else []
    scaffolds = [i for i, v in enumerate(final) if v == SCAF] if final is not None else []
    adjacency_map = (
        {str(r): [s for s in nbs[r] if final[s] == SCAF] for r in roles}
        if final is not None
        else {}
    )
    catalyzed_sites = [
        int(a.rsplit("_", 1)[1]) for a in STAR_WITNESS_WORD if a.startswith("catalyze_")
    ]
    catalyzed_in_final = [
        s for s in catalyzed_sites if final is not None and final[s] == SCAF
    ]
    role_adj_new = bool(
        final is not None
        and any(
            s in adjacency_map.get(str(r), [])
            for r in roles
            for s in catalyzed_in_final
        )
    )
    chain3 = alternating_chain(final, nbs, 3) if final is not None else None
    chain4 = alternating_chain(final, nbs, 4) if final is not None else None
    max_path = longest_simple_path_vertices(nbs)
    return {
        "study": "star_role_scaffold_adjacency_witness",
        "graph": "star6",
        "word": list(STAR_WITNESS_WORD),
        "valid_word": bool(enabled),
        "all_events_enabled": bool(enabled),
        "steps": steps,
        "final_state": list(final) if final is not None else None,
        "final_counts": gen_counts(final) if final is not None else None,
        "role_sites": roles,
        "scaffold_sites": scaffolds,
        "role_scaffold_adjacency": adjacency_map,
        "role_scaffold_adjacent": bool(adjacency_map),
        "newly_catalyzed_scaffold_sites": catalyzed_in_final,
        "role_adjacent_newly_catalyzed_scaffold": role_adj_new,
        "alternating_chain_length3": chain3,
        "alternating_chain_length4": chain4,
        "star_max_simple_path_vertices": max_path,
        "star_has_4_vertex_simple_path": max_path >= 4,
        "alternating_goal_reached": bool(
            final is not None and gen_goal(final, "star", 6, 4)
        ),
    }


def _grid_no_catalyze_expected() -> Dict[str, Any]:
    """Independently recompute the grid2x3 alternating-chain reachability with
    the catalyze rule disabled."""
    ini, _, _ = gen_initial("grid2x3")
    acts = gen_actions(6, allow_catalyze=False)
    step = lambda st, a: gen_step(st, a, "grid2x3", 6, allow_catalyze=False)
    goal = lambda st: gen_goal(st, "grid2x3", 6, 4)
    res = _bfs(step, acts, ini, goal)
    witness = res["witness"] or []
    final: Optional[Tuple[int, ...]] = ini
    for a in witness:
        nxt = step(final, a) if final is not None else None
        if nxt is None:
            final = None
            break
        final = nxt
    chain = (
        alternating_chain(final, adjacency("grid2x3", 6), 4)
        if final is not None
        else None
    )
    catalyze_events = sum(1 for a in witness if a.startswith("catalyze_"))
    return {
        "study": "grid2x3_no_catalyze_control",
        "graph": "grid2x3",
        "allow_catalyze": False,
        "goal_reachable": res["reachable"],
        "min_events": res["min_events"],
        "witness": res["witness"],
        "events_all_enabled": final is not None,
        "catalyze_events_in_witness": catalyze_events,
        "final_state": list(final) if final is not None else None,
        "final_counts": gen_counts(final) if final is not None else None,
        "final_alternating_chain": chain,
        "final_goal": bool(final is not None and goal(final)),
        "final_adjacency_without_catalysis": bool(
            chain is not None and catalyze_events == 0
        ),
    }


_EC_OUTCOME_FIELDS = (
    "prefix_cost",
    "retained_post_goal_min",
    "removed_post_goal_min",
    "retained_total_min",
    "removed_total_min",
    "matched_equal_prefix_budget",
    "retained_goal_success_at_matched_budget",
    "removed_goal_success_at_matched_budget",
    "noop_total_min",
    "noop_equals_removed_total",
)
_EC_FIELDS = (
    "retained_prefix",
    "removed_prefix",
    "noop_prefix",
    "prefix_cost",
    "retained_post_goal_min",
    "removed_post_goal_min",
    "retained_total_min",
    "removed_total_min",
    "matched_equal_prefix_budget",
    "retained_goal_success_at_matched_budget",
    "removed_goal_success_at_matched_budget",
    "noop_total_min",
    "noop_equals_removed_total",
)


def _ec_summary(ec: Dict[str, Any]) -> Dict[str, Any]:
    """Cross-family per-graph equal-cost summary (lesson prose excluded)."""
    return {
        "idle_site": ec["idle_site"],
        "retained_prefix": ec["retained"]["prefix"],
        "removed_prefix": ec["removed"]["prefix"],
        "noop_prefix": ec["noop_initial_control"]["prefix"],
        "prefix_cost": ec["retained"]["prefix_cost"],
        "equal_prefix_cost": ec["equal_prefix_cost"],
        "retained_post_state": ec["retained"]["post_state"],
        "removed_post_state": ec["removed"]["post_state"],
        "retained_idle_disrupt_noop": ec["retained"]["idle_disrupt_noop"],
        "removed_post_equals_initial": ec["removed"]["post_equals_initial"],
        "retained_post_goal_min": ec["retained_post_goal_min"],
        "removed_post_goal_min": ec["removed_post_goal_min"],
        "retained_total_min": ec["retained_total_min"],
        "removed_total_min": ec["removed_total_min"],
        "matched_equal_prefix_budget": ec["matched_equal_prefix_budget"],
        "retained_goal_success_at_matched_budget": ec[
            "goal_success_at_matched_budget"
        ]["retained"],
        "removed_goal_success_at_matched_budget": ec[
            "goal_success_at_matched_budget"
        ]["removed"],
        "noop_post_equals_initial": ec["noop_initial_control"]["post_equals_initial"],
        "noop_total_min": ec["noop_total_min"],
        "noop_equals_removed_total": ec["noop_equals_removed_total"],
    }


def _ec_key(summary: Dict[str, Any]) -> tuple:
    return tuple(summary[k] for k in _EC_OUTCOME_FIELDS)


def _ec_compact(ec: Dict[str, Any]) -> Dict[str, Any]:
    """Results-summary compact equal-cost control (run_all._ec_compact)."""
    return {
        "retained_prefix": ec["retained"]["prefix"],
        "removed_prefix": ec["removed"]["prefix"],
        "noop_prefix": ec["noop_initial_control"]["prefix"],
        "prefix_cost": ec["retained"]["prefix_cost"],
        "retained_post_goal_min": ec["retained_post_goal_min"],
        "removed_post_goal_min": ec["removed_post_goal_min"],
        "retained_total_min": ec["retained_total_min"],
        "removed_total_min": ec["removed_total_min"],
        "matched_equal_prefix_budget": ec["matched_equal_prefix_budget"],
        "retained_goal_success_at_matched_budget": ec[
            "goal_success_at_matched_budget"
        ]["retained"],
        "removed_goal_success_at_matched_budget": ec[
            "goal_success_at_matched_budget"
        ]["removed"],
        "noop_total_min": ec["noop_total_min"],
        "noop_equals_removed_total": ec["noop_equals_removed_total"],
    }


@functools.lru_cache(maxsize=1)
def _con_scale_rows() -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], int]:
    """Independently recompute condensation scale rows, exact BFS checks, and
    the count of schedules whose organize event acts on a raw (old state 1) site."""
    scale_rows: List[Dict[str, Any]] = []
    organize_on_raw_rows = 0
    for graph in ("path", "cycle", "star"):
        for n in (6, 8, 10, 12):
            if graph == "star":
                ini_n = [0] * n
                ini_n[1] = CRAW
                ini_n[2] = CRAW
            else:
                ini_n = [0] * n
                ini_n[0] = CRAW
                ini_n[2] = CRAW
            for k in range(1, min(4, n - 1) + 1):
                for r in range(0, min(3, n - k) + 1):
                    if graph == "star":
                        cat_leaves = ([1] + list(range(3, n)))[: k - 1]
                        role_candidates = [
                            i for i in range(1, n) if i not in cat_leaves
                        ]
                        word = (
                            ["gather_0", "condense_0"]
                            + [f"grow_catalyst_{i}" for i in cat_leaves]
                            + [f"organize_{i}" for i in role_candidates[:r]]
                        )
                    else:
                        word = ["gather_1", "condense_1"] + [
                            f"grow_catalyst_{i}" for i in range(2, k + 1)
                        ]
                        candidates = [0] + list(range(k + 1, n))
                        word += [f"organize_{i}" for i in candidates[:r]]
                    st = tuple(ini_n)
                    ok = True
                    used_raw_organize = False
                    for act in word:
                        if act.startswith("organize_"):
                            i = int(act.rsplit("_", 1)[1])
                            if st[i] == CRAW:
                                used_raw_organize = True
                        nxt = con_step(st, act, graph, n)
                        if nxt is None:
                            ok = False
                            break
                        st = nxt
                    cc = con_counts(st)
                    expected = k + r + 1
                    if ok and used_raw_organize:
                        organize_on_raw_rows += 1
                    scale_rows.append(
                        {
                            "graph": graph,
                            "n": n,
                            "target_catalyst": k,
                            "target_role": r,
                            "events": word,
                            "event_count": len(word),
                            "expected_lower_bound_k_plus_r_plus_1": expected,
                            "achieved_counts": {
                                "catalyst": cc["catalyst"],
                                "role": cc["role"],
                            },
                            "schedule_optimal": ok
                            and cc["catalyst"] == k
                            and cc["role"] == r
                            and len(word) == expected,
                            "capacity_k_plus_r_le_n": k + r <= n,
                        }
                    )
    ini6, _, _ = con_initial("path")
    acts6 = con_actions(6)
    step6 = lambda st, a: con_step(st, a, "path", 6)
    exact: List[Dict[str, Any]] = []
    for k, r in ((1, 0), (2, 0), (2, 1), (3, 1), (3, 2)):
        go = lambda s, kk=k, rr=r: (
            con_counts(s)["catalyst"] >= kk and con_counts(s)["role"] >= rr
        )
        res = _bfs(step6, acts6, ini6, go)
        exact.append(
            {
                "k": k,
                "r": r,
                "min_events": res["min_events"],
                "expected_k_plus_r_plus_1": k + r + 1,
                "matches": res["min_events"] == k + r + 1,
                "witness": res["witness"],
            }
        )
    return scale_rows, exact, organize_on_raw_rows


def _organize_raw_expected() -> Dict[str, Any]:
    """Independently verify condensation organize accepts old state RAW=1."""
    ini, _, _ = con_initial("path")
    step = lambda st, a: con_step(st, a, "path", 6)
    st: Optional[Tuple[int, ...]] = ini
    old_at_organize: List[int] = []
    enabled = True
    for a in ORGANIZE_RAW_WITNESS_WORD:
        if st is None:
            enabled = False
            break
        if a.startswith("organize_"):
            i = int(a.rsplit("_", 1)[1])
            old_at_organize.append(st[i])
        nxt = step(st, a)
        if nxt is None:
            enabled = False
            st = None
            break
        st = nxt

    def strict_step(
        state: Tuple[int, ...], act: str
    ) -> Optional[Tuple[int, ...]]:
        if act.startswith("organize_"):
            i = int(act.rsplit("_", 1)[1])
            if state[i] == CRAW:
                return None
        return step(state, act)

    st_strict: Optional[Tuple[int, ...]] = ini
    strict_enabled = True
    for a in ORGANIZE_RAW_WITNESS_WORD:
        if st_strict is None:
            strict_enabled = False
            break
        nxt_s = strict_step(st_strict, a)
        if nxt_s is None:
            strict_enabled = False
            break
        st_strict = nxt_s
    rows, _exact, organize_on_raw_rows = _con_scale_rows()
    return {
        "allowed_old_states": list(ORGANIZE_ALLOWED_OLD_STATES),
        "witness_word": list(ORGANIZE_RAW_WITNESS_WORD),
        "witness_old_states_at_organize": old_at_organize,
        "witness_enabled": enabled,
        "witness_final_state": list(st) if st is not None else None,
        "witness_expected_final_state": list(ORGANIZE_RAW_WITNESS_FINAL_STATE),
        "witness_enabled_if_raw_forbidden": strict_enabled,
        "scale_rows_total": len(rows),
        "scale_rows_using_organize_on_raw": organize_on_raw_rows,
        "expected_scale_rows_using_organize_on_raw": ORGANIZE_RAW_SCALE_ROWS,
    }


def _expected_gen() -> Dict[str, Any]:
    by_graph: Dict[str, Any] = {}
    budget = 5
    for graph in GRAPHS:
        n = 6
        nbs = adjacency(graph, n)
        acts = gen_actions(n)
        ini, prev, seed = gen_initial(graph)
        step = lambda st, a, g=graph: gen_step(st, a, g, n)
        goal = lambda st, g=graph: gen_goal(st, g, n, 4)
        res = _bfs(step, acts, ini, goal)
        trace = _gen_trace(step, ini, res["witness"], goal, nbs) if res["reachable"] else None
        prev_res = _bfs(step, acts, prev, goal)
        prefix = [f"nucleate_{seed}", f"disrupt_{seed}"]
        mid = step(ini, prefix[0])
        post = step(mid, prefix[1]) if mid is not None else None
        rem_res = _bfs(step, acts, post, goal)
        rw = _reachable_states(step, acts, post, max(0, budget - len(prefix)))
        at_budget = {
            "goal_reached": any(goal(st) for st in rw),
            "max_scaffold": max((gen_counts(st)["scaffold"] for st in rw), default=0),
            "max_role": max((gen_counts(st)["role"] for st in rw), default=0),
            "states": len(rw),
        }
        count_res = _bfs(step, acts, ini, gen_count_goal)
        first_sc = _bfs(step, acts, ini, lambda st: gen_counts(st)["scaffold"] >= 1)
        first_role = _bfs(step, acts, ini, lambda st: gen_counts(st)["role"] >= 1)
        first_prev_role = _bfs(step, acts, prev, lambda st: gen_counts(st)["role"] >= 1)
        first_post_role = _bfs(step, acts, post, lambda st: gen_counts(st)["role"] >= 1)
        ce = {
            "first_scaffold_intact": dict(first_sc),
            "first_role_intact": dict(first_role),
            "first_role_prevented": dict(first_prev_role),
            "first_role_removed_post": dict(first_post_role),
            "first_role_removed_total": (
                None
                if first_post_role["min_events"] is None
                else len(prefix) + first_post_role["min_events"]
            ),
        }
        recovery = _recovery(step, acts, ini, res["witness"], goal, n, (SCAF, ROLE))
        all_reachable = _all_reachable_goal_damage_recovery(
            step,
            acts,
            ini,
            goal,
            n,
            alphabet_size=4,
            active_values=(SCAF, ROLE),
            example_limit=5,
            highlight=(((3, 4, 3, 3, 4, 0), 0),),
        )
        by_graph[graph] = {
            "graph": graph,
            "initial": list(ini),
            "seed": seed,
            "goal": GEN_GOAL,
            "budget": budget,
            "intact": {"optimal": dict(res), "growth_trace": trace},
            "prevented": {"optimal": dict(prev_res)},
            "removed": {
                "prefix": prefix,
                "prefix_cost": len(prefix),
                "post_equals_initial": post == ini,
                "remaining_goal": dict(rem_res),
                "total_min": (
                    None if rem_res["min_events"] is None else len(prefix) + rem_res["min_events"]
                ),
                "at_matched_budget": at_budget,
            },
            "count_only_goal": {"optimal": dict(count_res)},
            "equal_cost_control": _equal_cost_control(
                step,
                acts,
                ini,
                goal,
                retained_prefix=[f"nucleate_{seed}", "disrupt_5"],
                formed_prefix=[f"nucleate_{seed}"],
                removed_prefix=prefix,
                noop_prefix=["disrupt_5", "disrupt_5"],
                idle_site=5,
            ),
            "causal_enablement": ce,
            "witness_final_state_recovery": recovery,
            "witness_all_single_site_recoverable": bool(recovery)
            and all(r["recoverable"] for r in recovery),
            "witness_max_repair_cost": max(
                (
                    r["min_repair_events"]
                    for r in recovery
                    if r["min_repair_events"] is not None
                ),
                default=None,
            ),
            "all_reachable_goal_damage_recovery": all_reachable,
        }

    # Rule variants on path6.
    ini, _, _ = gen_initial("path")
    rule_variants: Dict[str, Any] = {}
    for label, kw in (
        ("intact_no_catalyze", {"allow_catalyze": False}),
        ("intact_no_grow", {"allow_grow": False}),
        ("intact_role_scaffold_only", {"role_rule": "scaffold_only"}),
    ):
        acts = gen_actions(
            6,
            allow_catalyze=kw.get("allow_catalyze", True),
            allow_grow=kw.get("allow_grow", True),
        )
        step = lambda st, a, params=kw: gen_step(st, a, "path", 6, **params)
        r = _bfs(step, acts, ini, lambda st: gen_goal(st, "path", 6, 4))
        rule_variants[label] = {
            "goal_reachable": r["reachable"],
            "min_events": r["min_events"],
            "witness": r["witness"],
        }
    acts = gen_actions(6, allow_catalyze=False)
    step_nc = lambda st, a: gen_step(st, a, "path", 6, allow_catalyze=False)
    rc = _bfs(step_nc, acts, ini, gen_count_goal)
    rule_variants["intact_no_catalyze_count_only"] = {
        "goal_reachable": rc["reachable"],
        "min_events": rc["min_events"],
        "witness": rc["witness"],
    }

    # Representation relabelling.
    fwd = {VAC: "vacant", RAW: "raw", SCAF: "scaffold", ROLE: "role"}
    inv = {v: k for k, v in fwd.items()}

    def sym_step(st: Tuple[str, ...], a: str) -> Optional[Tuple[str, ...]]:
        ns = gen_step(tuple(inv[x] for x in st), a, "path", 6)
        if ns is None:
            return None
        return tuple(fwd[x] for x in ns)

    def sym_goal(st: Tuple[str, ...]) -> bool:
        return gen_goal(tuple(inv[x] for x in st), "path", 6, 4)

    canonical = _bfs(
        lambda st, a: gen_step(st, a, "path", 6),
        gen_actions(6),
        ini,
        lambda st: gen_goal(st, "path", 6, 4),
    )
    init_sym = tuple(fwd[v] for v in ini)
    symbolic = _bfs(sym_step, gen_actions(6), init_sym, sym_goal)
    representation_variant = {
        "canonical_min_events": canonical["min_events"],
        "symbolic_min_events": symbolic["min_events"],
        "witnesses_equal": canonical["witness"] == symbolic["witness"],
        "representation_invariant": (
            canonical["min_events"] == symbolic["min_events"]
            and canonical["witness"] == symbolic["witness"]
        ),
        "witness": canonical["witness"],
    }

    # Scale rows and corrected max(L,5) event / n>=max(L,5) capacity checks.
    scale_rows: List[Dict[str, Any]] = []
    for graph in ("path", "cycle"):
        for n in (5, 6, 8, 10, 12):
            for L in (4, 6, 8):
                expected = max(L, 5)
                if n < expected:
                    continue
                word = _gen_schedule(L)
                res = _gen_eval_schedule(graph, n, L, word)
                scale_rows.append(
                    {
                        "graph": graph,
                        "n": n,
                        "chain_length": L,
                        "events": word,
                        "event_count": len(word),
                        "expected_min_events": expected,
                        "capacity_n_ge_max_L_5": n >= expected,
                        "achieved": res["achieved"],
                        "achieved_counts": res["achieved_counts"],
                        "chain": res["chain"],
                        "final_state": res["final_state"],
                        "schedule_optimal": bool(
                            res["achieved"] and len(word) == expected
                        ),
                    }
                )

    init6 = tuple(by_graph["path"]["initial"])
    acts6 = gen_actions(6)
    step6 = lambda st, a: gen_step(st, a, "path", 6)
    exact_checks: Dict[int, Dict[str, Any]] = {}
    for L in (4, 6):
        bfs = _bfs(
            step6, acts6, init6, lambda st, L=L: gen_goal(st, "path", 6, L)
        )
        expected = max(L, 5)
        exact_checks[L] = {
            "graph": "path",
            "n": 6,
            "chain_length": L,
            "reachable": bfs["reachable"],
            "min_events": bfs["min_events"],
            "witness": bfs["witness"],
            "expected_min_events": expected,
            "matches": bool(bfs["reachable"] and bfs["min_events"] == expected),
        }

    scale_counterexamples = [
        _gen_scale_counterexample("L6_n8_refutes_L_plus_1", 8, 6, 7),
        _gen_scale_counterexample(
            "L8_n9_refutes_L_plus_1_and_capacity", 9, 8, 9
        ),
        _gen_scale_counterexample(
            "L4_n5_refutes_n_ge_L_plus_2_capacity", 5, 4, 5
        ),
    ]
    scale = {
        "study": GEN_SCALE_STUDY,
        "min_events_formula": GEN_SCALE_MIN_FORMULA,
        "capacity_formula": GEN_SCALE_CAPACITY_FORMULA,
        "rows": scale_rows,
        "checks_total": len(scale_rows),
        "all_schedules_optimal": all(r["schedule_optimal"] for r in scale_rows),
        "exact_n6_L4_check": exact_checks[4],
        "exact_n6_L6_check": exact_checks[6],
        "counterexamples": scale_counterexamples,
    }
    return {
        "study": "role_catalyzed_generational_cumulative_organization",
        "goal": GEN_GOAL,
        "rule_summary": GEN_RULE_SUMMARY,
        "by_graph": by_graph,
        "rule_variants_path6": rule_variants,
        "star_role_scaffold_adjacency_witness": _star_witness_expected(),
        "intact_no_catalyze_grid": _grid_no_catalyze_expected(),
        "representation_variant": representation_variant,
        "scale": scale,
    }


def _expected_con() -> Dict[str, Any]:
    by_graph: Dict[str, Any] = {}
    budget = 7
    for graph in GRAPHS:
        n = 6
        acts = con_actions(n)
        ini, prev, seed = con_initial(graph)
        step = lambda st, a, g=graph: con_step(st, a, g, n)
        goal = con_goal
        res = _bfs(step, acts, ini, goal)
        trace = _con_trace(step, ini, res["witness"], goal)
        prev_res = _bfs(step, acts, prev, goal)
        prefix = [f"gather_{seed}", f"condense_{seed}", f"disrupt_{seed}"]
        st = ini
        for a in prefix:
            nxt = step(st, a)
            if nxt is None:
                raise RuntimeError(f"disabled removed prefix action {a}")
            st = nxt
        post = st
        rem_res = _bfs(step, acts, post, goal)
        rw = _reachable_states(step, acts, post, max(0, budget - len(prefix)))
        at_budget = {
            "goal_reached": any(goal(s) for s in rw),
            "max_catalyst": max((con_counts(s)["catalyst"] for s in rw), default=0),
            "max_role": max((con_counts(s)["role"] for s in rw), default=0),
            "states": len(rw),
        }
        first_cat = _bfs(step, acts, ini, lambda s: con_counts(s)["catalyst"] >= 1)
        first_role = _bfs(step, acts, ini, lambda s: con_counts(s)["role"] >= 1)
        first_prev_role = _bfs(step, acts, prev, lambda s: con_counts(s)["role"] >= 1)
        first_post_role = _bfs(step, acts, post, lambda s: con_counts(s)["role"] >= 1)
        ce = {
            "first_catalyst_intact": dict(first_cat),
            "first_role_intact": dict(first_role),
            "first_role_prevented": dict(first_prev_role),
            "first_role_removed_post": dict(first_post_role),
            "first_role_removed_total": (
                None
                if first_post_role["min_events"] is None
                else len(prefix) + first_post_role["min_events"]
            ),
        }
        recovery = _recovery(step, acts, ini, res["witness"], goal, n, (CCAT, CROLE))
        all_reachable = _all_reachable_goal_damage_recovery(
            step,
            acts,
            ini,
            goal,
            n,
            alphabet_size=5,
            active_values=(CCAT, CROLE),
            example_limit=5,
            highlight=(((3, 4, 3, 3, 4, 0), 0),),
        )
        by_graph[graph] = {
            "graph": graph,
            "initial": list(ini),
            "seed": seed,
            "budget": budget,
            "goal": CON_GOAL,
            "intact": {"optimal": dict(res), "growth_trace": trace},
            "prevented": {"optimal": dict(prev_res)},
            "removed": {
                "prefix": prefix,
                "prefix_cost": len(prefix),
                "post_equals_initial": post == ini,
                "remaining_goal": dict(rem_res),
                "total_min": (
                    None if rem_res["min_events"] is None else len(prefix) + rem_res["min_events"]
                ),
                "at_matched_budget": at_budget,
            },
            "causal_enablement": ce,
            "equal_cost_control": _equal_cost_control(
                step,
                acts,
                ini,
                goal,
                retained_prefix=[f"gather_{seed}", f"condense_{seed}", "disrupt_5"],
                formed_prefix=[f"gather_{seed}", f"condense_{seed}"],
                removed_prefix=prefix,
                noop_prefix=["disrupt_5", "disrupt_5", "disrupt_5"],
                idle_site=5,
            ),
            "witness_final_state_recovery": recovery,
            "witness_all_single_site_recoverable": bool(recovery)
            and all(r["recoverable"] for r in recovery),
            "witness_max_repair_cost": max(
                (
                    r["min_repair_events"]
                    for r in recovery
                    if r["min_repair_events"] is not None
                ),
                default=None,
            ),
            "all_reachable_goal_damage_recovery": all_reachable,
        }

    # Rule variants on path6.
    ini, prev, _ = con_initial("path")
    rule_variants: Dict[str, Any] = {}
    specs = (
        (
            "path_threshold1_prevented",
            prev,
            {"gather_threshold": 1, "condense_threshold": 1},
        ),
        ("path_threshold3_intact", ini, {"condense_threshold": 3}),
        ("path_no_grow_intact", ini, {"allow_grow": False}),
        ("path_no_organize_intact", ini, {"allow_organize": False}),
    )
    for label, init0, kw in specs:
        acts = con_actions(
            6,
            allow_grow=kw.get("allow_grow", True),
            allow_organize=kw.get("allow_organize", True),
        )
        step = lambda st, a, params=kw: con_step(st, a, "path", 6, **params)
        r = _bfs(step, acts, init0, con_goal)
        rule_variants[label] = {
            "goal_reachable": r["reachable"],
            "min_events": r["min_events"],
            "witness": r["witness"],
        }

    # Scale rows.
    scale_rows: List[Dict[str, Any]] = []
    for graph in ("path", "cycle", "star"):
        for n in (6, 8, 10, 12):
            if graph == "star":
                ini_n = [0] * n
                ini_n[1] = CRAW
                ini_n[2] = CRAW
            else:
                ini_n = [0] * n
                ini_n[0] = CRAW
                ini_n[2] = CRAW
            for k in range(1, min(4, n - 1) + 1):
                for r in range(0, min(3, n - k) + 1):
                    if graph == "star":
                        cat_leaves = ([1] + list(range(3, n)))[: k - 1]
                        role_candidates = [i for i in range(1, n) if i not in cat_leaves]
                        word = (
                            ["gather_0", "condense_0"]
                            + [f"grow_catalyst_{i}" for i in cat_leaves]
                            + [f"organize_{i}" for i in role_candidates[:r]]
                        )
                    else:
                        word = ["gather_1", "condense_1"] + [
                            f"grow_catalyst_{i}" for i in range(2, k + 1)
                        ]
                        candidates = [0] + list(range(k + 1, n))
                        word += [f"organize_{i}" for i in candidates[:r]]
                    st = tuple(ini_n)
                    ok = True
                    for a in word:
                        nxt = con_step(st, a, graph, n)
                        if nxt is None:
                            ok = False
                            break
                        st = nxt
                    cc = con_counts(st)
                    expected = k + r + 1
                    scale_rows.append(
                        {
                            "graph": graph,
                            "n": n,
                            "target_catalyst": k,
                            "target_role": r,
                            "events": word,
                            "event_count": len(word),
                            "expected_lower_bound_k_plus_r_plus_1": expected,
                            "achieved_counts": {
                                "catalyst": cc["catalyst"],
                                "role": cc["role"],
                            },
                            "schedule_optimal": ok
                            and cc["catalyst"] == k
                            and cc["role"] == r
                            and len(word) == expected,
                            "capacity_k_plus_r_le_n": k + r <= n,
                        }
                    )

    # Exact n6 BFS checks for selected (k, r).
    ini6, _, _ = con_initial("path")
    acts6 = con_actions(6)
    step6 = lambda st, a: con_step(st, a, "path", 6)
    exact: List[Dict[str, Any]] = []
    for k, r in ((1, 0), (2, 0), (2, 1), (3, 1), (3, 2)):
        go = lambda s, kk=k, rr=r: (
            con_counts(s)["catalyst"] >= kk and con_counts(s)["role"] >= rr
        )
        res = _bfs(step6, acts6, ini6, go)
        exact.append(
            {
                "k": k,
                "r": r,
                "min_events": res["min_events"],
                "expected_k_plus_r_plus_1": k + r + 1,
                "matches": res["min_events"] == k + r + 1,
                "witness": res["witness"],
            }
        )
    scale = {
        "rows": scale_rows,
        "checks_total": len(scale_rows),
        "all_schedules_optimal": all(x["schedule_optimal"] for x in scale_rows),
        "exact_n6_bfs_checks": exact,
        "exact_n6_all_match": all(x["matches"] for x in exact),
    }
    return {
        "study": "local_resource_condensation_cumulative_catalysts",
        "rule_summary": CON_RULE_SUMMARY,
        "organize_allowed_old_states": list(ORGANIZE_ALLOWED_OLD_STATES),
        "by_graph": by_graph,
        "rule_variants_path6": rule_variants,
        "scale": scale,
    }


def _recovery_compact_expected(full: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "reachable_states_from_initial": full["reachable_states_from_initial"],
        "reachable_goal_states": full["reachable_goal_states"],
        "total_cases": full["total_cases"],
        "cost1_cases": full["cost1_cases"],
        "more_than_1_cases": full["more_than_1_cases"],
        "unrecoverable_cases": full["unrecoverable_cases"],
        "max_repair_cost": full["max_repair_cost"],
        "all_recover_in_1": full["all_recover_in_1"],
    }


def _cross_recovery_expected(full: Dict[str, Any]) -> Dict[str, Any]:
    out = dict(full)
    out.pop("alphabet_size", None)
    out.pop("example_limit", None)
    return out


def _expected_cross(
    gen_exp: Dict[str, Any],
    con_exp: Dict[str, Any],
    ada_exp: Dict[str, Any],
) -> Dict[str, Any]:
    gb = gen_exp["by_graph"]
    cb = con_exp["by_graph"]
    g_path = gb["path"]
    c_path = cb["path"]
    ada_ec = _ada_equal_cost_control(
        4,
        ada_initial(4)[0],
        ada_initial(4)[1],
        lambda st, a: ada_step(4, st, a),
        lambda st: ada_goal(st, 4),
    )
    fa = {
        "rule_family": GEN_RULE_SUMMARY,
        "goal": GEN_GOAL,
        "mechanism_classification": CROSS_FA_MECHANISM,
        "path_intact_min_events": g_path["intact"]["optimal"]["min_events"],
        "path_removed_total_min": g_path["removed"]["total_min"],
        "path_prevented_reachable": g_path["prevented"]["optimal"]["reachable"],
        "first_role_intact": g_path["causal_enablement"]["first_role_intact"]["min_events"],
        "first_role_removed_total": g_path["causal_enablement"]["first_role_removed_total"],
        "star_alternating_goal_reachable": gb["star"]["intact"]["optimal"]["reachable"],
        "star_count_only_min": gb["star"]["count_only_goal"]["optimal"]["min_events"],
        "scale_checks": gen_exp["scale"]["checks_total"],
        "scale_all_optimal": gen_exp["scale"]["all_schedules_optimal"],
        "representation_invariant": gen_exp["representation_variant"]["representation_invariant"],
        "selected_witness_final_state_recovery": {
            "witness_all_single_site_recoverable": g_path[
                "witness_all_single_site_recoverable"
            ],
            "witness_max_repair_cost": g_path["witness_max_repair_cost"],
        },
        "all_reachable_goal_damage_recovery_by_graph": {
            g: _cross_recovery_expected(gb[g]["all_reachable_goal_damage_recovery"])
            for g in GRAPHS
        },
    }
    fb = {
        "rule_family": CON_RULE_SUMMARY,
        "mechanism_classification": CON_MECHANISM_CLASSIFICATION,
        "independent_organizational_mechanism": False,
        "path_intact_min_events": c_path["intact"]["optimal"]["min_events"],
        "path_removed_total_min": c_path["removed"]["total_min"],
        "path_prevented_reachable": c_path["prevented"]["optimal"]["reachable"],
        "first_catalyst_intact": c_path["causal_enablement"]["first_catalyst_intact"]["min_events"],
        "first_role_intact": c_path["causal_enablement"]["first_role_intact"]["min_events"],
        "first_role_removed_total": c_path["causal_enablement"]["first_role_removed_total"],
        "all_topologies_intact_cost6": all(
            cb[g]["intact"]["optimal"]["min_events"] == 6 for g in GRAPHS
        ),
        "all_topologies_prevented_unreachable": all(
            cb[g]["prevented"]["optimal"]["reachable"] is False for g in GRAPHS
        ),
        "all_topologies_removed_total9": all(
            cb[g]["removed"]["total_min"] == 9 for g in GRAPHS
        ),
        "scale_checks": con_exp["scale"]["checks_total"],
        "scale_all_optimal": con_exp["scale"]["all_schedules_optimal"],
        "selected_witness_final_state_recovery": {
            "witness_all_single_site_recoverable": c_path[
                "witness_all_single_site_recoverable"
            ],
            "witness_max_repair_cost": c_path["witness_max_repair_cost"],
        },
        "all_reachable_goal_damage_recovery_by_graph": {
            g: _cross_recovery_expected(cb[g]["all_reachable_goal_damage_recovery"])
            for g in GRAPHS
        },
    }
    a_opt = ada_exp["intact"]["optimal"]
    a_ec_raw = ada_exp["equal_cost_control"]
    fc = {
        "rule_family": ada_exp["rule_summary"],
        "goal": ada_exp["goal"],
        "mechanism_classification": CROSS_FC_MECHANISM,
        "independent_organizational_mechanism": True,
        "isomorphic_to_site_color_baselines": False,
        "n": ada_exp["n"],
        "site_layout": ada_exp["site_layout"],
        "n4_intact_min_events": a_opt["min_events"],
        "n4_intact_witness": a_opt["witness"],
        "n4_path_witness": ada_exp["intact"]["path_witness"],
        "n4_path_witness_cost": ada_exp["intact"]["path_witness_cost"],
        "n4_prevented_reachable": ada_exp["prevented"]["optimal"]["reachable"],
        "n4_removed_total_min": ada_exp["removed"]["total_min"],
        "n4_removed_post_equals_initial": ada_exp["removed"]["post_equals_initial"],
        "n4_equal_cost_retained_post_goal_min": a_ec_raw["retained_post_goal_min"],
        "n4_equal_cost_retained_post_active_edges": a_ec_raw[
            "retained_post_active_edges"
        ],
        "n4_equal_cost_retained_post_active_nodes": a_ec_raw[
            "retained_post_active_nodes"
        ],
        "n4_equal_cost_removed_post_equals_initial": a_ec_raw["removed"][
            "post_equals_initial"
        ],
        "n4_equal_cost_removed_post_goal_min": a_ec_raw["removed_post_goal_min"],
        "n4_equal_cost_retained_total_min": a_ec_raw["retained_total_min"],
        "n4_equal_cost_removed_total_min": a_ec_raw["removed_total_min"],
        "n4_equal_cost_matched_budget": a_ec_raw["matched_equal_prefix_budget"],
        "n4_matched_budget_retained_success": a_ec_raw[
            "goal_success_at_matched_budget"
        ]["retained"],
        "n4_matched_budget_removed_success": a_ec_raw[
            "goal_success_at_matched_budget"
        ]["removed"],
        "n4_noop_total_min": a_ec_raw["noop_total_min"],
        "n4_noop_equals_removed_total": a_ec_raw["noop_equals_removed_total"],
        "no_activation_before_edge_formation": ada_exp["causal_accessibility"][
            "no_activation_before_edge_formation"
        ],
        "each_new_persistent_edge_enables_activation": ada_exp["causal_accessibility"][
            "each_new_persistent_edge_enables_activation"
        ],
        "bond_disabled_goal_reachable": ada_exp["rule_variants"]["bond_disabled"][
            "goal_reachable"
        ],
        "activate_disabled_goal_reachable": ada_exp["rule_variants"][
            "activate_disabled"
        ]["goal_reachable"],
        "scale_formula": ada_exp["scale"]["min_events_formula"],
        "scale_checks": ada_exp["scale"]["checks_total"],
        "scale_all_optimal": ada_exp["scale"]["all_schedules_optimal"],
        "scale_n_values": [row["n"] for row in ada_exp["scale"]["rows"]],
        "exact_n4_bfs_min_events": ada_exp["scale"]["exact_n4_bfs_check"][
            "min_events"
        ],
        "exact_n4_bfs_matches": ada_exp["scale"]["exact_n4_bfs_check"]["matches"],
        "state_space_size_n4": ada_exp["site_layout"]["state_space_size"],
    }

    g_ec = {
        graph: _ec_summary(gen_exp["by_graph"][graph]["equal_cost_control"])
        for graph in GRAPHS
    }
    c_ec = {
        graph: _ec_summary(con_exp["by_graph"][graph]["equal_cost_control"])
        for graph in GRAPHS
    }
    a_ec = _ec_summary(ada_ec)
    g_path_ec = g_ec["path"]
    c_path_ec = c_ec["path"]
    g_consistent = all(
        _ec_key(g_ec[graph]) == _ec_key(g_path_ec)
        for graph in ("path", "cycle", "grid2x3")
    )
    c_consistent = all(_ec_key(c_ec[graph]) == _ec_key(c_path_ec) for graph in GRAPHS)
    equal_cost_control = {
        "idle_site": 5,
        "family_A_role_catalyzed_generations": {
            **{k: g_path_ec[k] for k in _EC_FIELDS},
            "path_cycle_grid_consistent": g_consistent,
            "star_matched_equal_prefix_budget": g_ec["star"][
                "matched_equal_prefix_budget"
            ],
            "per_graph": g_ec,
        },
        "family_B_resource_condensation": {
            **{k: c_path_ec[k] for k in _EC_FIELDS},
            "all_four_graphs_consistent": c_consistent,
            "per_graph": c_ec,
        },
        "family_C_adaptive_topology_network": {
            **{k: a_ec[k] for k in _EC_FIELDS},
            "per_graph": {"n4": a_ec},
        },
    }
    return {
        "study": CROSS_STUDY,
        "family_A_role_catalyzed_generations": fa,
        "family_B_resource_condensation": fb,
        "family_C_adaptive_topology_network": fc,
        "condensation_cost_model_boundary": _projection_expected(),
        "equal_cost_control": equal_cost_control,
    }


def _expected_summary(
    gen_exp: Dict[str, Any],
    con_exp: Dict[str, Any],
    ada_exp: Dict[str, Any],
    cross_exp: Dict[str, Any],
) -> Dict[str, Any]:
    gen_by: Dict[str, Any] = {}
    for g in GRAPHS:
        row = gen_exp["by_graph"][g]
        opt = row["intact"]["optimal"]
        ce = row["causal_enablement"]
        gen_by[g] = {
            "intact_reachable": opt["reachable"],
            "intact_min_events": opt["min_events"],
            "intact_witness": opt["witness"],
            "prevented_reachable": row["prevented"]["optimal"]["reachable"],
            "removed_post_equals_initial": row["removed"]["post_equals_initial"],
            "removed_total_min": row["removed"]["total_min"],
            "first_scaffold_intact": ce["first_scaffold_intact"]["min_events"],
            "first_role_intact": ce["first_role_intact"]["min_events"],
            "first_role_prevented_reachable": ce["first_role_prevented"]["reachable"],
            "first_role_removed_total": ce["first_role_removed_total"],
            "witness_all_single_site_recoverable": row[
                "witness_all_single_site_recoverable"
            ],
            "witness_max_repair_cost": row["witness_max_repair_cost"],
            "witness_final_state_recovery": row["witness_final_state_recovery"],
            "all_reachable_goal_damage_recovery": _recovery_compact_expected(
                row["all_reachable_goal_damage_recovery"]
            ),
            "matched_budget_goal_reached": row["removed"]["at_matched_budget"][
                "goal_reached"
            ],
            "equal_cost_control": _ec_compact(row["equal_cost_control"]),
        }
    gen_rv = {
        label: {"goal_reachable": v["goal_reachable"], "min_events": v["min_events"]}
        for label, v in gen_exp["rule_variants_path6"].items()
    }
    rep = gen_exp["representation_variant"]
    gen_summary = {
        "goal": GEN_GOAL,
        "by_graph": gen_by,
        "star_role_scaffold_adjacency_witness": gen_exp[
            "star_role_scaffold_adjacency_witness"
        ],
        "intact_no_catalyze_grid": gen_exp["intact_no_catalyze_grid"],
        "rule_variants": gen_rv,
        "representation_invariant": rep["representation_invariant"],
        "representation_canonical_min_events": rep["canonical_min_events"],
        "representation_symbolic_min_events": rep["symbolic_min_events"],
        "representation_witnesses_equal": rep["witnesses_equal"],
        "scale": {
            "min_events_formula": GEN_SCALE_MIN_FORMULA,
            "capacity_formula": GEN_SCALE_CAPACITY_FORMULA,
            "checks_total": gen_exp["scale"]["checks_total"],
            "all_schedules_optimal": gen_exp["scale"]["all_schedules_optimal"],
            "exact_n6_L4_min_events": gen_exp["scale"]["exact_n6_L4_check"]["min_events"],
            "exact_n6_L4_matches": gen_exp["scale"]["exact_n6_L4_check"]["matches"],
            "exact_n6_L6_min_events": gen_exp["scale"]["exact_n6_L6_check"]["min_events"],
            "exact_n6_L6_matches": gen_exp["scale"]["exact_n6_L6_check"]["matches"],
        },
        "counterexample_names": list(GEN_COUNTEREXAMPLES),
    }
    con_by: Dict[str, Any] = {}
    for g in GRAPHS:
        row = con_exp["by_graph"][g]
        opt = row["intact"]["optimal"]
        ce = row["causal_enablement"]
        con_by[g] = {
            "intact_reachable": opt["reachable"],
            "intact_min_events": opt["min_events"],
            "intact_witness": opt["witness"],
            "prevented_reachable": row["prevented"]["optimal"]["reachable"],
            "removed_post_equals_initial": row["removed"]["post_equals_initial"],
            "removed_total_min": row["removed"]["total_min"],
            "first_catalyst_intact": ce["first_catalyst_intact"]["min_events"],
            "first_role_intact": ce["first_role_intact"]["min_events"],
            "first_role_prevented_reachable": ce["first_role_prevented"]["reachable"],
            "first_role_removed_total": ce["first_role_removed_total"],
            "witness_all_single_site_recoverable": row[
                "witness_all_single_site_recoverable"
            ],
            "witness_max_repair_cost": row["witness_max_repair_cost"],
            "witness_final_state_recovery": row["witness_final_state_recovery"],
            "all_reachable_goal_damage_recovery": _recovery_compact_expected(
                row["all_reachable_goal_damage_recovery"]
            ),
            "matched_budget_goal_reached": row["removed"]["at_matched_budget"][
                "goal_reached"
            ],
            "equal_cost_control": _ec_compact(row["equal_cost_control"]),
        }
    con_rv = {
        label: {"goal_reachable": v["goal_reachable"], "min_events": v["min_events"]}
        for label, v in con_exp["rule_variants_path6"].items()
    }
    con_summary = {
        "rule_summary": CON_RULE_SUMMARY,
        "organize_allowed_old_states": list(ORGANIZE_ALLOWED_OLD_STATES),
        "mechanism_classification": CON_MECHANISM_CLASSIFICATION,
        "independent_organizational_mechanism": False,
        "by_graph": con_by,
        "rule_variants": con_rv,
        "scale": {
            "checks_total": con_exp["scale"]["checks_total"],
            "all_schedules_optimal": con_exp["scale"]["all_schedules_optimal"],
            "exact_n6_all_match": con_exp["scale"]["exact_n6_all_match"],
        },
        "counterexample_names": list(CON_COUNTEREXAMPLES),
    }
    ada_ec = ada_exp["equal_cost_control"]
    ada_summary = {
        "rule_summary": ada_exp["rule_summary"],
        "goal": ada_exp["goal"],
        "n": ada_exp["n"],
        "site_layout": ada_exp["site_layout"],
        "intact_min_events": ada_exp["intact"]["optimal"]["min_events"],
        "intact_witness": ada_exp["intact"]["optimal"]["witness"],
        "path_witness": ada_exp["intact"]["path_witness"],
        "path_witness_cost": ada_exp["intact"]["path_witness_cost"],
        "path_witness_all_events_enabled": ada_exp["intact"][
            "path_witness_all_events_enabled"
        ],
        "prevented_reachable": ada_exp["prevented"]["optimal"]["reachable"],
        "removed_prefix": ada_exp["removed"]["prefix"],
        "removed_post_equals_initial": ada_exp["removed"]["post_equals_initial"],
        "removed_total_min": ada_exp["removed"]["total_min"],
        "equal_cost_control": {
            "retained_prefix": ada_ec["retained"]["prefix"],
            "removed_prefix": ada_ec["removed"]["prefix"],
            "noop_prefix": ada_ec["noop_initial_control"]["prefix"],
            "prefix_cost": ada_ec["retained"]["prefix_cost"],
            "retained_post_goal_min": ada_ec["retained_post_goal_min"],
            "retained_post_active_edges": ada_ec["retained_post_active_edges"],
            "retained_post_active_nodes": ada_ec["retained_post_active_nodes"],
            "removed_post_goal_min": ada_ec["removed_post_goal_min"],
            "removed_post_active_edges": ada_ec["removed_post_active_edges"],
            "retained_total_min": ada_ec["retained_total_min"],
            "removed_total_min": ada_ec["removed_total_min"],
            "matched_equal_prefix_budget": ada_ec["matched_equal_prefix_budget"],
            "retained_goal_success_at_matched_budget": ada_ec[
                "goal_success_at_matched_budget"
            ]["retained"],
            "removed_goal_success_at_matched_budget": ada_ec[
                "goal_success_at_matched_budget"
            ]["removed"],
            "noop_total_min": ada_ec["noop_total_min"],
            "noop_equals_removed_total": ada_ec["noop_equals_removed_total"],
        },
        "causal_accessibility": {
            "initial_enabled_activate_events": ada_exp["causal_accessibility"][
                "initial_enabled_activate_events"
            ],
            "initial_enabled_bond_events": ada_exp["causal_accessibility"][
                "initial_enabled_bond_events"
            ],
            "states_reachable_without_any_bond_event": ada_exp["causal_accessibility"][
                "states_reachable_without_any_bond_event"
            ],
            "max_active_nodes_without_any_bond_event": ada_exp[
                "causal_accessibility"
            ]["max_active_nodes_without_any_bond_event"],
            "no_activation_before_edge_formation": ada_exp["causal_accessibility"][
                "no_activation_before_edge_formation"
            ],
            "each_new_persistent_edge_enables_activation": ada_exp[
                "causal_accessibility"
            ]["each_new_persistent_edge_enables_activation"],
        },
        "rule_variants": {
            label: {
                "goal_reachable": v.get("goal_reachable"),
                "min_events": v.get("min_events"),
                "states_explored": v.get("states_explored"),
                "post_equals_initial": v.get("post_equals_initial"),
                "total_min": v.get("total_min"),
            }
            for label, v in ada_exp["rule_variants"].items()
        },
        "scale": {
            "min_events_formula": ada_exp["scale"]["min_events_formula"],
            "checks_total": ada_exp["scale"]["checks_total"],
            "all_schedules_optimal": ada_exp["scale"]["all_schedules_optimal"],
            "n_values": [row["n"] for row in ada_exp["scale"]["rows"]],
            "exact_n4_bfs_min_events": ada_exp["scale"]["exact_n4_bfs_check"][
                "min_events"
            ],
            "exact_n4_bfs_matches": ada_exp["scale"]["exact_n4_bfs_check"]["matches"],
            "exact_n4_bfs_states_explored": ada_exp["scale"]["exact_n4_bfs_check"][
                "states_explored"
            ],
            "exact_n5_bfs_min_events": ada_exp["scale"]["exact_n5_bfs_check"][
                "min_events"
            ],
            "exact_n5_bfs_matches": ada_exp["scale"]["exact_n5_bfs_check"]["matches"],
        },
        "counterexample_names": list(ADA_COUNTEREXAMPLES),
    }
    fa = cross_exp["family_A_role_catalyzed_generations"]
    fb = cross_exp["family_B_resource_condensation"]
    fc = cross_exp["family_C_adaptive_topology_network"]
    proj = cross_exp["condensation_cost_model_boundary"]
    fa_keys = (
        "mechanism_classification",
        "path_intact_min_events",
        "path_removed_total_min",
        "path_prevented_reachable",
        "first_role_intact",
        "first_role_removed_total",
        "star_alternating_goal_reachable",
        "star_count_only_min",
        "scale_checks",
        "scale_all_optimal",
        "representation_invariant",
    )
    fb_keys = (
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
        "scale_checks",
        "scale_all_optimal",
    )
    fc_keys = (
        "mechanism_classification",
        "independent_organizational_mechanism",
        "isomorphic_to_site_color_baselines",
        "n4_intact_min_events",
        "n4_removed_total_min",
        "n4_prevented_reachable",
        "n4_path_witness",
        "n4_path_witness_cost",
        "n4_equal_cost_retained_post_goal_min",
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
        "scale_checks",
        "scale_all_optimal",
        "scale_n_values",
        "exact_n4_bfs_min_events",
        "exact_n4_bfs_matches",
        "state_space_size_n4",
    )
    recovery_boundary = {
        "family_A_path6": fa["all_reachable_goal_damage_recovery_by_graph"]["path"],
        "family_B_path6": fb["all_reachable_goal_damage_recovery_by_graph"]["path"],
        "family_A_all_graphs": {
            g: {
                k: fa["all_reachable_goal_damage_recovery_by_graph"][g][k]
                for k in (
                    "reachable_goal_states",
                    "total_cases",
                    "cost1_cases",
                    "more_than_1_cases",
                    "max_repair_cost",
                    "all_recover_in_1",
                )
            }
            for g in GRAPHS
        },
        "family_B_all_graphs": {
            g: {
                k: fb["all_reachable_goal_damage_recovery_by_graph"][g][k]
                for k in (
                    "reachable_goal_states",
                    "total_cases",
                    "cost1_cases",
                    "more_than_1_cases",
                    "max_repair_cost",
                    "all_recover_in_1",
                )
            }
            for g in GRAPHS
        },
    }
    cross_summary = {
        "study": CROSS_STUDY,
        "family_A_invariants": {k: fa[k] for k in fa_keys},
        "family_B_invariants": {k: fb[k] for k in fb_keys},
        "family_C_invariants": {k: fc[k] for k in fc_keys},
        "condensation_cost_model_boundary": {
            "classification": proj["classification"],
            "independent_organizational_mechanism": proj[
                "independent_organizational_mechanism"
            ],
            "all_graphs_projected_transition_relation_equals_generational_no_catalyze": proj[
                "all_graphs_projected_transition_relation_equals_generational_no_catalyze"
            ],
            "all_graphs_nonempty_profiles_extra_one_event": proj[
                "all_graphs_nonempty_profiles_extra_one_event"
            ],
            "extra_cost_per_organized_projection": proj[
                "extra_cost_per_organized_projection"
            ],
        },
        "recovery_boundary": recovery_boundary,
        "equal_cost_control": cross_exp["equal_cost_control"],
        "shared_principles_count": SHARED_PRINCIPLES_COUNT,
        "counterexample_names": list(CROSS_COUNTEREXAMPLES),
        "tensions_keys": list(TENSIONS_KEYS),
    }
    return {
        "study": "autonomous_organization_dialectic_stage1",
        "generational_organization": gen_summary,
        "resource_condensation": con_summary,
        "adaptive_topology_organization": ada_summary,
        "cross_family": cross_summary,
    }


@functools.lru_cache(maxsize=1)
def _expected() -> Dict[str, Any]:
    gen_exp = _expected_gen()
    con_exp = _expected_con()
    ada_exp = _expected_adaptive()
    cross_exp = _expected_cross(gen_exp, con_exp, ada_exp)
    return {
        "gen": gen_exp,
        "con": con_exp,
        "ada": ada_exp,
        "cross": cross_exp,
        "summary": _expected_summary(gen_exp, con_exp, ada_exp, cross_exp),
        "organize_raw": _organize_raw_expected(),
    }


def organize_raw_facts() -> Dict[str, Any]:
    """Public independent recomputation of condensation organize-on-raw facts."""
    return copy.deepcopy(_expected()["organize_raw"])


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------

def _subset(expected: Any, actual: Any, path: str, err: List[str]) -> None:
    if isinstance(expected, dict):
        if not isinstance(actual, dict):
            err.append(f"{path}: expected dict got {type(actual).__name__}")
            return
        for k, v in expected.items():
            if k not in actual:
                err.append(f"{path}.{k}: missing")
                continue
            _subset(v, actual[k], f"{path}.{k}", err)
    elif isinstance(expected, list):
        if not isinstance(actual, list):
            err.append(f"{path}: expected list got {type(actual).__name__}")
            return
        if len(actual) != len(expected):
            err.append(f"{path}: expected list length {len(expected)} got {len(actual)}")
            return
        for i, (e, a) in enumerate(zip(expected, actual)):
            _subset(e, a, f"{path}[{i}]", err)
    else:
        if type(expected) is not type(actual) or expected != actual:
            err.append(f"{path}: expected {expected!r} got {actual!r}")


def _nonempty_str(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _normalized_text(src: str) -> str:
    return re.sub(r"\s+", " ", src)


@functools.lru_cache(maxsize=1)
def lean_source_facts() -> Dict[str, Any]:
    """Read the Lean source and return declared theorem / forbidden-token facts."""
    if not LEAN_FILE.exists():
        return {
            "exists": False,
            "declared": [],
            "missing_declared": list(LEAN_THEOREMS),
            "missing_statement_tokens": list(LEAN_THEOREMS),
            "forbidden": [],
            "namespace": False,
        }
    src = LEAN_FILE.read_text()
    cleaned = re.sub(r"/-.*?-/", "", src, flags=re.S)
    cleaned = re.sub(r"--[^\n]*", "", cleaned)
    normalized_src = _normalized_text(src)
    declared = [
        name
        for name in LEAN_THEOREMS
        if re.search(r"\btheorem\s+" + re.escape(name) + r"\b", src)
    ]
    missing_statements = [
        name
        for name in LEAN_THEOREMS
        if LEAN_STATEMENT_TOKENS[name] not in normalized_src
    ]
    forbidden = [
        tok
        for tok in LEAN_FORBIDDEN_TOKENS
        if re.search(r"\b" + tok + r"\b", cleaned)
    ]
    return {
        "exists": True,
        "declared": declared,
        "missing_declared": [n for n in LEAN_THEOREMS if n not in declared],
        "missing_statement_tokens": missing_statements,
        "forbidden": forbidden,
        "namespace": "namespace AutonomousOrganization.DialecticStage1" in src,
    }


def _check_lean_source(err: List[str]) -> None:
    facts = lean_source_facts()
    if not facts["exists"]:
        err.append("lean_file_missing")
        return
    if not facts["namespace"]:
        err.append("lean_namespace_missing")
    for name in facts["missing_declared"]:
        err.append(f"lean_theorem_missing:{name}")
    for name in facts["missing_statement_tokens"]:
        err.append(f"lean_statement_token_missing:{name}")
    for tok in facts["forbidden"]:
        err.append(f"lean_forbidden:{tok}")


def _check_counterexamples(actual: Any, expected_names: List[str], path: str, err: List[str]) -> None:
    if not isinstance(actual, list):
        err.append(f"{path}: expected list")
        return
    names: List[Any] = []
    for idx, item in enumerate(actual):
        if not isinstance(item, dict):
            err.append(f"{path}[{idx}]: expected dict")
            names.append(None)
            continue
        _check_key_set(item, {"name", "evidence", "lesson"}, f"{path}[{idx}]", err)
        names.append(item.get("name"))
        for field in ("name", "evidence", "lesson"):
            if not _nonempty_str(item.get(field)):
                err.append(f"{path}[{idx}].{field}: expected non-empty string")
    if names != expected_names:
        err.append(f"{path}: expected names {expected_names} got {names}")


def _check_key_set(obj: Any, expected: set, path: str, err: List[str]) -> None:
    if not isinstance(obj, dict):
        err.append(f"{path}: expected dict")
        return
    actual = set(obj.keys())
    if actual != expected:
        err.append(
            f"{path} keys mismatch: missing {sorted(expected - actual)} "
            f"extra {sorted(actual - expected)}"
        )


def _check_step_list(steps: Any, path: str, err: List[str]) -> None:
    if not isinstance(steps, list):
        err.append(f"{path}: expected list")
        return
    for idx, step in enumerate(steps):
        _check_key_set(step, STEP_KEYS, f"{path}[{idx}]", err)


def _check_bfs_result(actual: Any, path: str, err: List[str]) -> None:
    _check_key_set(actual, BFS_RESULT_KEYS, path, err)


def _check_equal_cost_control(actual: Any, path: str, err: List[str]) -> None:
    _check_key_set(actual, ECC_KEYS, path, err)
    if not isinstance(actual, dict):
        return
    if not _nonempty_str(actual.get("lesson")):
        err.append(f"{path}.lesson: expected non-empty string")
    _check_key_set(
        actual.get("goal_success_at_matched_budget"),
        ECC_GOAL_SUCCESS_KEYS,
        f"{path}.goal_success_at_matched_budget",
        err,
    )
    for name, keys in (
        ("retained", ECC_RETAINED_KEYS),
        ("removed", ECC_REMOVED_KEYS),
        ("noop_initial_control", ECC_NOOP_KEYS),
    ):
        sub = actual.get(name)
        _check_key_set(sub, keys, f"{path}.{name}", err)
        if isinstance(sub, dict):
            _check_step_list(sub.get("steps"), f"{path}.{name}.steps", err)
            _check_bfs_result(
                sub.get("post_prefix_goal"), f"{path}.{name}.post_prefix_goal", err
            )


def _check_gen_scale_rows(actual: Any, path: str, err: List[str]) -> None:
    if not isinstance(actual, list):
        err.append(f"{path}: expected list")
        return
    for idx, row in enumerate(actual):
        _check_key_set(row, GEN_SCALE_ROW_KEYS, f"{path}[{idx}]", err)


def _check_scale_counterexamples(actual: Any, path: str, err: List[str]) -> None:
    if not isinstance(actual, list):
        err.append(f"{path}: expected list")
        return
    for idx, item in enumerate(actual):
        if not isinstance(item, dict):
            err.append(f"{path}[{idx}]: expected dict")
            continue
        _check_key_set(item, GEN_SCALE_CE_KEYS, f"{path}[{idx}]", err)
        if not _nonempty_str(item.get("lesson")):
            err.append(f"{path}[{idx}].lesson: expected non-empty string")
        abg = item.get("achieved_by_graph")
        if not isinstance(abg, dict):
            err.append(f"{path}[{idx}].achieved_by_graph: expected dict")
        else:
            if set(abg.keys()) != {"path", "cycle"}:
                err.append(f"{path}[{idx}].achieved_by_graph keys mismatch: {sorted(abg.keys())}")
            for g, val in abg.items():
                _check_key_set(val, GEN_SCALE_CE_GRAPH_KEYS, f"{path}[{idx}].achieved_by_graph.{g}", err)


def _check_star_witness(actual: Any, path: str, err: List[str]) -> None:
    _check_key_set(actual, STAR_WITNESS_KEYS, path, err)
    if not isinstance(actual, dict):
        return
    lesson = actual.get("lesson")
    if not _nonempty_str(lesson):
        err.append(f"{path}.lesson: expected non-empty string")
    else:
        for needle in ("4-vertex simple path", "not because roles cannot neighbor scaffolds"):
            if needle not in lesson:
                err.append(f"{path}.lesson: missing {needle!r}")
    _check_step_list(actual.get("steps"), f"{path}.steps", err)


def _check_grid_no_catalyze(actual: Any, path: str, err: List[str]) -> None:
    _check_key_set(actual, GRID_NO_CATALYZE_KEYS, path, err)
    if not isinstance(actual, dict):
        return
    lesson = actual.get("lesson")
    if not _nonempty_str(lesson):
        err.append(f"{path}.lesson: expected non-empty string")
    else:
        for needle in ("catalyze", "5 events"):
            if needle not in lesson:
                err.append(f"{path}.lesson: missing {needle!r}")


def _check_ada_equal_cost_control(actual: Any, path: str, err: List[str]) -> None:
    _check_key_set(actual, ADA_ECC_KEYS, path, err)
    if not isinstance(actual, dict):
        return
    lesson = actual.get("lesson")
    if not _nonempty_str(lesson):
        err.append(f"{path}.lesson: expected non-empty string")
    else:
        for needle in ("retained prefix", "removed prefix", "No-op initial control"):
            if needle not in lesson:
                err.append(f"{path}.lesson: missing {needle!r}")
    _check_key_set(
        actual.get("goal_success_at_matched_budget"),
        ECC_GOAL_SUCCESS_KEYS,
        f"{path}.goal_success_at_matched_budget",
        err,
    )
    for name, keys in (
        ("retained", ADA_ECC_RETAINED_KEYS),
        ("removed", ADA_ECC_REMOVED_KEYS),
        ("noop_initial_control", ADA_ECC_NOOP_KEYS),
    ):
        sub = actual.get(name)
        _check_key_set(sub, keys, f"{path}.{name}", err)
        if isinstance(sub, dict):
            _check_step_list(sub.get("steps"), f"{path}.{name}.steps", err)
            _check_bfs_result(
                sub.get("post_prefix_goal"), f"{path}.{name}.post_prefix_goal", err
            )


def _check_ada_causal(actual: Any, path: str, err: List[str]) -> None:
    _check_key_set(actual, ADA_CAUSAL_KEYS, path, err)
    if not isinstance(actual, dict):
        return
    lesson = actual.get("lesson")
    if not _nonempty_str(lesson):
        err.append(f"{path}.lesson: expected non-empty string")
    else:
        if "no activate event is enabled" not in lesson:
            err.append(f"{path}.lesson: missing 'no activate event is enabled'")
    steps = actual.get("edge_formation_steps")
    if not isinstance(steps, list):
        err.append(f"{path}.edge_formation_steps: expected list")
    else:
        for idx, step in enumerate(steps):
            _check_key_set(
                step, ADA_EDGE_STEP_KEYS, f"{path}.edge_formation_steps[{idx}]", err
            )


def _check_ada_scale(actual: Any, path: str, err: List[str]) -> None:
    _check_key_set(actual, ADA_SCALE_KEYS, path, err)
    if not isinstance(actual, dict):
        return
    for field in ("principle", "lower_bound_argument"):
        if not _nonempty_str(actual.get(field)):
            err.append(f"{path}.{field}: expected non-empty string")
    if actual.get("study") != ADA_SCALE_STUDY:
        err.append(f"{path}.study: expected {ADA_SCALE_STUDY!r} got {actual.get('study')!r}")
    if actual.get("min_events_formula") != "2*(n-1)":
        err.append(f"{path}.min_events_formula: expected '2*(n-1)'")
    rows = actual.get("rows")
    if not isinstance(rows, list):
        err.append(f"{path}.rows: expected list")
    else:
        for idx, row in enumerate(rows):
            _check_key_set(row, ADA_SCALE_ROW_KEYS, f"{path}.rows[{idx}]", err)
    conf = actual.get("exact_bfs_confirmations")
    if not isinstance(conf, list) or len(conf) != 2:
        err.append(f"{path}.exact_bfs_confirmations: expected list of length 2")
    else:
        for idx, row in enumerate(conf):
            _check_key_set(row, ADA_SCALE_ROW_KEYS, f"{path}.exact_bfs_confirmations[{idx}]", err)
    _check_key_set(
        actual.get("exact_n4_bfs_check"),
        ADA_EXACT_N4_KEYS,
        f"{path}.exact_n4_bfs_check",
        err,
    )
    _check_key_set(
        actual.get("exact_n5_bfs_check"),
        ADA_EXACT_N5_KEYS,
        f"{path}.exact_n5_bfs_check",
        err,
    )


def _check_ada_rule_variants(actual: Any, path: str, err: List[str]) -> None:
    _check_key_set(actual, ADA_RULE_VARIANTS_KEYS, path, err)
    if not isinstance(actual, dict):
        return
    for label in ("bond_disabled", "activate_disabled"):
        _check_key_set(actual.get(label), ADA_RULE_VARIANT_BOOL_KEYS, f"{path}.{label}", err)
    _check_key_set(
        actual.get("disrupt_edge_returns_to_initial"),
        ADA_RULE_VARIANT_DISRUPT_KEYS,
        f"{path}.disrupt_edge_returns_to_initial",
        err,
    )
    sub = actual.get("disrupt_edge_returns_to_initial")
    if isinstance(sub, dict):
        _check_bfs_result(
            sub.get("remaining_goal"),
            f"{path}.disrupt_edge_returns_to_initial.remaining_goal",
            err,
        )
    _check_key_set(
        actual.get("initial_only_highest_index_active"),
        ADA_RULE_VARIANT_ORIENT_KEYS,
        f"{path}.initial_only_highest_index_active",
        err,
    )


def _check_recovery_full(
    actual: Any,
    path: str,
    expected: Dict[str, Any],
    err: List[str],
    compact_cross: bool = False,
) -> None:
    _check_key_set(actual, RECOVERY_CROSS_KEYS if compact_cross else RECOVERY_FULL_KEYS, path, err)
    if not isinstance(actual, dict):
        return
    definition = actual.get("definition")
    if not _nonempty_str(definition) or "multi-source reverse BFS" not in definition:
        err.append(f"{path}.definition: expected definition naming multi-source reverse BFS")
    lesson = actual.get("lesson")
    if not _nonempty_str(lesson):
        err.append(f"{path}.lesson: expected non-empty string")
    else:
        if expected["total_cases"] == 0:
            if "No reachable goal states exist" not in lesson or "vacuous" not in lesson:
                err.append(f"{path}.lesson: expected vacuous-goal qualification")
        elif expected["more_than_1_cases"] > 0:
            if "Selected-witness recovery in 1 event does NOT generalize" not in lesson:
                err.append(f"{path}.lesson: missing selected-witness non-generalization warning")
            if f"max repair cost {expected['max_repair_cost']}" not in lesson:
                err.append(f"{path}.lesson: missing max-repair-cost qualification")
        else:
            if "all recover in 1 event" not in lesson or "exact exhaustive" not in lesson:
                err.append(f"{path}.lesson: expected exhaustive all-recover-in-1 qualification")
    examples = actual.get("example_gt1_witnesses")
    if not isinstance(examples, list):
        err.append(f"{path}.example_gt1_witnesses: expected list")
    else:
        for idx, ex in enumerate(examples):
            _check_key_set(ex, RECOVERY_EXAMPLE_KEYS, f"{path}.example_gt1_witnesses[{idx}]", err)


def _check_selected_witness_recovery(
    actual: Any, path: str, note_kind: str, err: List[str]
) -> None:
    _check_key_set(actual, SELECTED_WITNESS_KEYS, path, err)
    if not isinstance(actual, dict):
        return
    note = actual.get("qualified_note")
    if not _nonempty_str(note):
        err.append(f"{path}.qualified_note: expected non-empty string")
    else:
        if "ONLY to the selected optimal-witness final goal state" not in note:
            err.append(f"{path}.qualified_note: missing selected-witness qualification")
        if note_kind == "A" and "not an all-goal-state claim" not in note:
            err.append(f"{path}.qualified_note: missing not-an-all-goal-state clause")
        if note_kind == "B" and ">1-event cases" not in note:
            err.append(f"{path}.qualified_note: missing all-reachable >1-event boundary")


def _check_projection(actual: Any, expected: Dict[str, Any], path: str, err: List[str]) -> None:
    _check_key_set(actual, PROJ_TOP_KEYS, path, err)
    if not isinstance(actual, dict):
        return
    if actual.get("classification") != CON_MECHANISM_CLASSIFICATION:
        err.append(f"{path}.classification: expected {CON_MECHANISM_CLASSIFICATION!r}")
    if actual.get("independent_organizational_mechanism") is not False:
        err.append(f"{path}.independent_organizational_mechanism: expected False")
    claim = actual.get("claim")
    if not _nonempty_str(claim):
        err.append(f"{path}.claim: expected non-empty string")
    else:
        for needle in ("not independent evidence", "DOUBLE projects to vacant", "one additional event"):
            if needle not in claim:
                err.append(f"{path}.claim: missing {needle!r}")
    evidence = actual.get("evidence_note")
    if not _nonempty_str(evidence):
        err.append(f"{path}.evidence_note: expected non-empty string")
    else:
        for needle in ("catalyze transitions", "cost-model boundary classification"):
            if needle not in evidence:
                err.append(f"{path}.evidence_note: missing {needle!r}")
    goal_cost = actual.get("goal_cost_comparison")
    _check_key_set(goal_cost, PROJ_GOAL_KEYS, f"{path}.goal_cost_comparison", err)
    if isinstance(goal_cost, dict):
        note = goal_cost.get("note")
        if not _nonempty_str(note) or "count-only generational predicate" not in note:
            err.append(f"{path}.goal_cost_comparison.note: missing count-only qualification")
        if isinstance(note, str) and "not the stronger alternating-chain goal" not in note:
            err.append(f"{path}.goal_cost_comparison.note: missing alternating-chain clause")
    pmap = actual.get("projection_map")
    _check_key_set(pmap, PROJ_MAP_KEYS, f"{path}.projection_map", err)
    if isinstance(pmap, dict):
        for key in ("VAC", "RAW", "DOUBLE", "CAT", "ROLE"):
            _check_key_set(
                pmap.get(key), PROJ_PER_GRAPH_MAP_KEYS, f"{path}.projection_map.{key}", err
            )
    per = actual.get("per_graph")
    if not isinstance(per, dict):
        err.append(f"{path}.per_graph: expected dict")
    else:
        if set(per.keys()) != set(GRAPHS):
            err.append(f"{path}.per_graph keys mismatch: {sorted(per.keys())}")
        for graph, row in per.items():
            rpath = f"{path}.per_graph.{graph}"
            _check_key_set(row, PROJ_PER_GRAPH_KEYS, rpath, err)
            if isinstance(row, dict):
                rows = row.get("organization_profile_rows")
                if not isinstance(rows, list):
                    err.append(f"{rpath}.organization_profile_rows: expected list")
                else:
                    for idx, prow in enumerate(rows):
                        _check_key_set(
                            prow, PROJ_ROW_KEYS, f"{rpath}.organization_profile_rows[{idx}]", err
                        )
                    if len(rows) != 28:
                        err.append(f"{rpath}.organization_profile_rows: expected 28 rows got {len(rows)}")
                if row.get("organization_profiles_total") != 28:
                    err.append(f"{rpath}.organization_profiles_total: expected 28")
                if row.get("organization_profiles_nonempty") != 27:
                    err.append(f"{rpath}.organization_profiles_nonempty: expected 27")


def _check_shared_principles(principles: Any, path: str, err: List[str]) -> None:
    if not isinstance(principles, list) or len(principles) != SHARED_PRINCIPLES_COUNT:
        err.append(f"{path}: expected list of length {SHARED_PRINCIPLES_COUNT}")
        return
    if not all(_nonempty_str(x) for x in principles):
        err.append(f"{path}: expected non-empty strings")
        return
    if not any(
        "cost_model_boundary_delayed_projection" in p
        and ("NOT an independent organizational mechanism" in p or "not independent" in p.lower())
        for p in principles
    ):
        err.append(f"{path}: missing delayed-projection / non-independent-mechanism qualification")
    if not any(
        "selected optimal-witness" in p
        and "all-reachable" in p
        and "must NOT be generalized" in p
        for p in principles
    ):
        err.append(f"{path}: missing selected-witness vs all-reachable qualification")


def _check_cross_equal_cost_control(actual: Any, path: str, err: List[str]) -> None:
    _check_key_set(actual, CROSS_ECC_KEYS, path, err)
    if not isinstance(actual, dict):
        return
    if not _nonempty_str(actual.get("lesson")):
        err.append(f"{path}.lesson: expected non-empty string")
    for fam, keys in (
        ("family_A_role_catalyzed_generations", CROSS_ECC_A_KEYS),
        ("family_B_resource_condensation", CROSS_ECC_B_KEYS),
        ("family_C_adaptive_topology_network", CROSS_ECC_C_KEYS),
    ):
        sub = actual.get(fam)
        fpath = f"{path}.{fam}"
        _check_key_set(sub, keys, fpath, err)
        if not isinstance(sub, dict):
            continue
        if not _nonempty_str(sub.get("lesson")):
            err.append(f"{fpath}.lesson: expected non-empty string")
        if fam == "family_A_role_catalyzed_generations" and not _nonempty_str(
            sub.get("star_note")
        ):
            err.append(f"{fpath}.star_note: expected non-empty string")
        if fam == "family_C_adaptive_topology_network" and not _nonempty_str(
            sub.get("note")
        ):
            err.append(f"{fpath}.note: expected non-empty string")
        per = sub.get("per_graph")
        if not isinstance(per, dict):
            err.append(f"{fpath}.per_graph: expected dict")
            continue
        expected_keys = {"n4"} if fam == "family_C_adaptive_topology_network" else set(GRAPHS)
        if set(per.keys()) != expected_keys:
            err.append(f"{fpath}.per_graph keys mismatch: {sorted(per.keys())}")
        for graph, row in per.items():
            rpath = f"{fpath}.per_graph.{graph}"
            _check_key_set(row, CROSS_ECC_PER_GRAPH_KEYS, rpath, err)
            if isinstance(row, dict) and not _nonempty_str(row.get("lesson")):
                err.append(f"{rpath}.lesson: expected non-empty string")


def _check_lean_recorded_list(actual: Any, path: str, err: List[str]) -> None:
    if not isinstance(actual, list) or not actual:
        err.append(f"{path}: expected non-empty list")
        return
    if not all(isinstance(x, str) and x for x in actual):
        err.append(f"{path}: expected non-empty strings")
        return
    if len(set(actual)) != len(actual):
        err.append(f"{path}: duplicate theorem names")
        return
    if actual != LEAN_THEOREMS[: len(actual)]:
        err.append(
            f"{path}: expected an ordered prefix of {LEAN_THEOREMS!r} got {actual!r}"
        )


def validate(
    raw: Dict[str, Any],
    results: Dict[str, Any],
    data_dir: Path = DATA,
    hash_check: bool = True,
) -> List[str]:
    """Return a list of semantic/consistency errors (empty means valid)."""
    err: List[str] = []
    if not isinstance(raw, dict):
        return ["raw is not a JSON object"]
    if not isinstance(results, dict):
        return ["results is not a JSON object"]
    if raw.get("schema") != RAW_SCHEMA:
        err.append("raw schema mismatch")
    if results.get("schema") != RESULTS_SCHEMA:
        err.append("results schema mismatch")
    for key in (
        "generational_organization",
        "resource_condensation",
        "adaptive_topology_organization",
        "cross_family",
    ):
        if not isinstance(raw.get(key), dict):
            err.append(f"raw missing section: {key}")
    if err:
        return err
    _check_key_set(raw, RAW_KEYS, "raw", err)
    _check_key_set(results, RESULTS_KEYS, "results", err)

    exp = _expected()
    gen_raw = raw["generational_organization"]
    con_raw = raw["resource_condensation"]
    ada_raw = raw["adaptive_topology_organization"]
    cross_raw = raw["cross_family"]
    _check_key_set(gen_raw, GEN_RAW_KEYS, "raw.generational_organization", err)
    _check_key_set(con_raw, CON_RAW_KEYS, "raw.resource_condensation", err)
    _check_key_set(ada_raw, ADA_RAW_KEYS, "raw.adaptive_topology_organization", err)
    _check_key_set(cross_raw, CROSS_KEYS, "raw.cross_family", err)

    _subset(exp["gen"], gen_raw, "raw.generational_organization", err)
    _subset(exp["con"], con_raw, "raw.resource_condensation", err)
    _subset(exp["ada"], ada_raw, "raw.adaptive_topology_organization", err)
    _subset(exp["cross"], cross_raw, "raw.cross_family", err)

    # --- adaptive topology structure and new semantics ---
    _check_key_set(ada_raw.get("initial"), ADA_INITIAL_KEYS, "raw.ada.initial", err)
    _check_key_set(ada_raw.get("intact"), ADA_INTACT_KEYS, "raw.ada.intact", err)
    intact = ada_raw.get("intact")
    if isinstance(intact, dict):
        _check_bfs_result(intact.get("optimal"), "raw.ada.intact.optimal", err)
        _check_step_list(intact.get("path_witness_steps"), "raw.ada.intact.path_witness_steps", err)
        _check_key_set(intact.get("path_witness_final"), ADA_INITIAL_KEYS, "raw.ada.intact.path_witness_final", err)
        gt = intact.get("growth_trace")
        _check_key_set(gt, ADA_GROWTH_TRACE_KEYS, "raw.ada.intact.growth_trace", err)
        if isinstance(gt, dict):
            steps = gt.get("steps")
            if not isinstance(steps, list):
                err.append("raw.ada.intact.growth_trace.steps: expected list")
            else:
                for idx, step in enumerate(steps):
                    _check_key_set(step, ADA_GROWTH_STEP_KEYS, f"raw.ada.intact.growth_trace.steps[{idx}]", err)
    _check_key_set(ada_raw.get("prevented"), ADA_PREVENTED_KEYS, "raw.ada.prevented", err)
    prevented = ada_raw.get("prevented")
    if isinstance(prevented, dict):
        if not _nonempty_str(prevented.get("lesson")):
            err.append("raw.ada.prevented.lesson: expected non-empty string")
        _check_bfs_result(prevented.get("optimal"), "raw.ada.prevented.optimal", err)
    _check_key_set(ada_raw.get("removed"), ADA_REMOVED_KEYS, "raw.ada.removed", err)
    removed = ada_raw.get("removed")
    if isinstance(removed, dict):
        _check_step_list(removed.get("steps"), "raw.ada.removed.steps", err)
        _check_bfs_result(removed.get("remaining_goal"), "raw.ada.removed.remaining_goal", err)
    _check_ada_equal_cost_control(ada_raw.get("equal_cost_control"), "raw.ada.equal_cost_control", err)
    _check_ada_causal(ada_raw.get("causal_accessibility"), "raw.ada.causal_accessibility", err)
    _check_ada_rule_variants(ada_raw.get("rule_variants"), "raw.ada.rule_variants", err)
    _check_ada_scale(ada_raw.get("scale"), "raw.ada.scale", err)
    _check_key_set(ada_raw.get("site_layout"), ADA_SITE_LAYOUT_KEYS, "raw.ada.site_layout", err)
    if ada_raw.get("rule_summary") != ADA_RULE_SUMMARY:
        err.append("raw.ada.rule_summary: does not match operational rule")
    if ada_raw.get("goal") != ADA_GOAL:
        err.append("raw.ada.goal: does not match operational goal")
    if ada_raw.get("study") != ADA_STUDY:
        err.append("raw.ada.study: unexpected study id")
    if not _nonempty_str(ada_raw.get("scope")):
        err.append("raw.ada.scope: expected non-empty string")
    _check_counterexamples(ada_raw.get("counterexamples"), ADA_COUNTEREXAMPLES, "raw.ada.counterexamples", err)
    cw = _ada_connectivity_counterexample()
    if not (
        cw["all_events_enabled"]
        and cw["active_nodes"] == [0, 1, 2, 3]
        and cw["active_edges"] == ["01", "02", "12"]
        and cw["active_edge_count"] == 3
        and cw["connected"] is False
        and cw["goal"] is False
    ):
        err.append("adaptive connectivity counterexample independent recomputation failed")
    ada_ce = ada_raw.get("counterexamples")
    if isinstance(ada_ce, list):
        disc_ce = next(
            (c for c in ada_ce if isinstance(c, dict) and c.get("name") == "edge_count_without_connectivity_not_goal"),
            None,
        )
        if not isinstance(disc_ce, dict):
            err.append("raw.ada.counterexamples missing edge_count_without_connectivity_not_goal")
        else:
            ev = disc_ce.get("evidence")
            if not _nonempty_str(ev):
                err.append("raw.ada counterexample edge_count evidence empty")
            else:
                for needle in ("connected=False", "goal=False", "count=3"):
                    if needle not in ev:
                        err.append(f"raw.ada counterexample edge_count evidence missing {needle!r}")

    # --- generational and condensation topology, equal-cost and recovery ---
    gen_by_raw = gen_raw.get("by_graph")
    con_by_raw = con_raw.get("by_graph")
    for graph in GRAPHS:
        if isinstance(gen_by_raw, dict) and isinstance(gen_by_raw.get(graph), dict):
            grow = gen_by_raw[graph]
            _check_key_set(grow, GEN_BY_GRAPH_KEYS, f"raw.gen.by_graph.{graph}", err)
            _check_equal_cost_control(grow.get("equal_cost_control"), f"raw.gen.by_graph.{graph}.equal_cost_control", err)
            for item in grow.get("witness_final_state_recovery", []):
                _check_key_set(item, WITNESS_RECOVERY_ITEM_KEYS, f"raw.gen.by_graph.{graph}.witness_final_state_recovery", err)
            _check_recovery_full(
                grow.get("all_reachable_goal_damage_recovery"),
                f"raw.gen.by_graph.{graph}.all_reachable_goal_damage_recovery",
                exp["gen"]["by_graph"][graph]["all_reachable_goal_damage_recovery"],
                err,
            )
        if isinstance(con_by_raw, dict) and isinstance(con_by_raw.get(graph), dict):
            crow = con_by_raw[graph]
            _check_key_set(crow, CON_BY_GRAPH_KEYS, f"raw.con.by_graph.{graph}", err)
            _check_equal_cost_control(crow.get("equal_cost_control"), f"raw.con.by_graph.{graph}.equal_cost_control", err)
            for item in crow.get("witness_final_state_recovery", []):
                _check_key_set(item, WITNESS_RECOVERY_ITEM_KEYS, f"raw.con.by_graph.{graph}.witness_final_state_recovery", err)
            _check_recovery_full(
                crow.get("all_reachable_goal_damage_recovery"),
                f"raw.con.by_graph.{graph}.all_reachable_goal_damage_recovery",
                exp["con"]["by_graph"][graph]["all_reachable_goal_damage_recovery"],
                err,
            )
    # Star witness and grid no-catalyze control.
    _check_star_witness(gen_raw.get("star_role_scaffold_adjacency_witness"), "raw.gen.star_witness", err)
    _check_grid_no_catalyze(gen_raw.get("intact_no_catalyze_grid"), "raw.gen.grid_nocat", err)
    # Generational scale schema/values/counterexamples.
    gen_scale_raw = gen_raw.get("scale")
    if isinstance(gen_scale_raw, dict):
        _check_key_set(gen_scale_raw, GEN_SCALE_KEYS, "raw.gen.scale", err)
        if not _nonempty_str(gen_scale_raw.get("principle")):
            err.append("raw.gen.scale.principle: expected non-empty string")
        _check_gen_scale_rows(gen_scale_raw.get("rows"), "raw.gen.scale.rows", err)
        for name in ("exact_n6_L4_check", "exact_n6_L6_check"):
            _check_key_set(gen_scale_raw.get(name), GEN_EXACT_CHECK_KEYS, f"raw.gen.scale.{name}", err)
        _check_scale_counterexamples(gen_scale_raw.get("counterexamples"), "raw.gen.scale.counterexamples", err)
    else:
        err.append("raw.gen.scale: expected dict")
    con_scale_raw = con_raw.get("scale")
    if isinstance(con_scale_raw, dict):
        _check_key_set(con_scale_raw, CON_SCALE_KEYS, "raw.con.scale", err)
        if not _nonempty_str(con_scale_raw.get("principle")):
            err.append("raw.con.scale.principle: expected non-empty string")
    else:
        err.append("raw.con.scale: expected dict")
    _check_counterexamples(gen_raw.get("counterexamples"), GEN_COUNTEREXAMPLES, "raw.gen.counterexamples", err)
    _check_counterexamples(con_raw.get("counterexamples"), CON_COUNTEREXAMPLES, "raw.con.counterexamples", err)
    for label, section in (("gen", gen_raw), ("con", con_raw), ("ada", ada_raw)):
        if not _nonempty_str(section.get("rule_summary")):
            err.append(f"raw.{label}.rule_summary: expected non-empty string")
        if not _nonempty_str(section.get("scope")):
            err.append(f"raw.{label}.scope: expected non-empty string")
    if gen_raw.get("rule_summary") != GEN_RULE_SUMMARY:
        err.append("raw.gen.rule_summary: does not match operational rule")
    if con_raw.get("rule_summary") != CON_RULE_SUMMARY:
        err.append("raw.con.rule_summary: does not match operational rule")
    allowed_old = con_raw.get("organize_allowed_old_states")
    if allowed_old != list(ORGANIZE_ALLOWED_OLD_STATES):
        err.append(
            "raw.con.organize_allowed_old_states: expected "
            f"{ORGANIZE_ALLOWED_OLD_STATES} got {allowed_old}"
        )
    org = exp["organize_raw"]
    if org["witness_old_states_at_organize"] != [CRAW]:
        err.append(f"organize_raw witness does not act on old raw state: {org['witness_old_states_at_organize']}")
    if not org["witness_enabled"]:
        err.append("organize_raw witness disabled")
    if org["witness_final_state"] != list(ORGANIZE_RAW_WITNESS_FINAL_STATE):
        err.append(f"organize_raw witness final state mismatch: {org['witness_final_state']}")
    if org["witness_enabled_if_raw_forbidden"]:
        err.append("organize_raw witness does not actually depend on raw acceptance")
    if org["scale_rows_using_organize_on_raw"] != ORGANIZE_RAW_SCALE_ROWS:
        err.append(
            "condensation scale rows using organize-on-raw mismatch: "
            f"{org['scale_rows_using_organize_on_raw']} != {ORGANIZE_RAW_SCALE_ROWS}"
        )
    if org["scale_rows_total"] != 189:
        err.append(f"condensation scale rows total: {org['scale_rows_total']} != 189")

    # --- cross-family synthesis and delayed-projection classification ---
    fa = cross_raw.get("family_A_role_catalyzed_generations", {})
    fb = cross_raw.get("family_B_resource_condensation", {})
    fc = cross_raw.get("family_C_adaptive_topology_network", {})
    for name, obj, keys in (
        ("family_A", fa, CROSS_FA_KEYS),
        ("family_B", fb, CROSS_FB_KEYS),
        ("family_C", fc, CROSS_FC_KEYS),
    ):
        _check_key_set(obj, keys, f"raw.cross.{name}", err)
    if isinstance(fa, dict):
        for field in ("rule_family", "goal"):
            if not _nonempty_str(fa.get(field)):
                err.append(f"raw.cross.family_A.{field}: expected non-empty string")
        if fa.get("rule_family") != gen_raw.get("rule_summary"):
            err.append("raw.cross.family_A.rule_family != raw.gen.rule_summary")
        if fa.get("goal") != gen_raw.get("goal"):
            err.append("raw.cross.family_A.goal != raw.gen.goal")
        if isinstance(gen_scale_raw, dict) and fa.get("scale_formula") != gen_scale_raw.get("principle"):
            err.append("raw.cross.family_A.scale_formula != raw.gen.scale.principle")
        if fa.get("mechanism_classification") != CROSS_FA_MECHANISM:
            err.append("raw.cross.family_A.mechanism_classification mismatch")
        _check_selected_witness_recovery(
            fa.get("selected_witness_final_state_recovery"),
            "raw.cross.family_A.selected_witness_final_state_recovery",
            "A",
            err,
        )
        fa_rec = fa.get("all_reachable_goal_damage_recovery_by_graph")
        if isinstance(fa_rec, dict):
            if set(fa_rec.keys()) != set(GRAPHS):
                err.append("raw.cross.family_A recovery graph keys mismatch")
            for g in GRAPHS:
                _check_recovery_full(
                    fa_rec.get(g),
                    f"raw.cross.family_A.all_reachable_goal_damage_recovery_by_graph.{g}",
                    exp["gen"]["by_graph"][g]["all_reachable_goal_damage_recovery"],
                    err,
                    compact_cross=True,
                )
    if isinstance(fb, dict):
        if not _nonempty_str(fb.get("rule_family")):
            err.append("raw.cross.family_B.rule_family: expected non-empty string")
        if fb.get("rule_family") != con_raw.get("rule_summary"):
            err.append("raw.cross.family_B.rule_family != raw.con.rule_summary")
        if isinstance(con_scale_raw, dict) and fb.get("scale_formula") != con_scale_raw.get("principle"):
            err.append("raw.cross.family_B.scale_formula != raw.con.scale.principle")
        if fb.get("mechanism_classification") != CON_MECHANISM_CLASSIFICATION:
            err.append("raw.cross.family_B.mechanism_classification mismatch")
        if fb.get("independent_organizational_mechanism") is not False:
            err.append("raw.cross.family_B.independent_organizational_mechanism: expected False")
        _check_selected_witness_recovery(
            fb.get("selected_witness_final_state_recovery"),
            "raw.cross.family_B.selected_witness_final_state_recovery",
            "B",
            err,
        )
        fb_rec = fb.get("all_reachable_goal_damage_recovery_by_graph")
        if isinstance(fb_rec, dict):
            if set(fb_rec.keys()) != set(GRAPHS):
                err.append("raw.cross.family_B recovery graph keys mismatch")
            for g in GRAPHS:
                _check_recovery_full(
                    fb_rec.get(g),
                    f"raw.cross.family_B.all_reachable_goal_damage_recovery_by_graph.{g}",
                    exp["con"]["by_graph"][g]["all_reachable_goal_damage_recovery"],
                    err,
                    compact_cross=True,
                )
    if isinstance(fc, dict):
        for field in ("rule_family", "goal", "distinctness_evidence"):
            if not _nonempty_str(fc.get(field)):
                err.append(f"raw.cross.family_C.{field}: expected non-empty string")
        if fc.get("rule_family") != ada_raw.get("rule_summary"):
            err.append("raw.cross.family_C.rule_family != raw.ada.rule_summary")
        if fc.get("goal") != ada_raw.get("goal"):
            err.append("raw.cross.family_C.goal != raw.ada.goal")
        if fc.get("mechanism_classification") != CROSS_FC_MECHANISM:
            err.append("raw.cross.family_C.mechanism_classification mismatch")
        if fc.get("independent_organizational_mechanism") is not True:
            err.append("raw.cross.family_C.independent_organizational_mechanism: expected True")
        if fc.get("isomorphic_to_site_color_baselines") is not False:
            err.append("raw.cross.family_C.isomorphic_to_site_color_baselines: expected False")
        if isinstance(ada_raw.get("scale"), dict) and fc.get("scale_principle") != ada_raw["scale"].get("principle"):
            err.append("raw.cross.family_C.scale_principle != raw.ada.scale.principle")
    proj_raw = cross_raw.get("condensation_cost_model_boundary")
    _check_projection(
        proj_raw,
        exp["cross"]["condensation_cost_model_boundary"],
        "raw.cross.condensation_cost_model_boundary",
        err,
    )
    _check_shared_principles(cross_raw.get("shared_principles"), "raw.cross.shared_principles", err)
    _check_counterexamples(cross_raw.get("counterexamples"), CROSS_COUNTEREXAMPLES, "raw.cross.counterexamples", err)
    tr = cross_raw.get("tensions_resolved_scoped")
    if not isinstance(tr, dict):
        err.append("raw.cross.tensions_resolved_scoped: expected dict")
    else:
        if sorted(tr.keys()) != TENSIONS_KEYS:
            err.append(f"raw.cross.tensions_resolved_scoped keys: expected {TENSIONS_KEYS} got {sorted(tr.keys())}")
        for k, v in tr.items():
            if not _nonempty_str(v):
                err.append(f"raw.cross.tensions_resolved_scoped.{k}: expected non-empty string")
    if not _nonempty_str(cross_raw.get("scope")):
        err.append("raw.cross.scope: expected non-empty string")
    _check_cross_equal_cost_control(cross_raw.get("equal_cost_control"), "raw.cross.equal_cost_control", err)

    # --- Lean source declarations/statements/no forbidden tokens ---
    _check_lean_source(err)

    # --- results summary and consistency ---
    summary = results.get("summary")
    if not isinstance(summary, dict):
        err.append("results.summary: expected dict")
    else:
        _check_key_set(summary, SUMMARY_KEYS, "results.summary", err)
        _subset(exp["summary"], summary, "results.summary", err)
        gen_summary = summary.get("generational_organization")
        if isinstance(gen_summary, dict):
            gen_summary_scale = gen_summary.get("scale")
            _check_key_set(gen_summary_scale, GEN_SUMMARY_SCALE_KEYS, "results.summary.gen.scale", err)
            if isinstance(gen_summary_scale, dict):
                if not _nonempty_str(gen_summary_scale.get("principle")):
                    err.append("results.summary.gen.scale.principle: expected non-empty string")
                elif isinstance(gen_scale_raw, dict) and gen_summary_scale.get("principle") != gen_scale_raw.get("principle"):
                    err.append("results.summary.gen.scale.principle != raw.gen.scale.principle")
            if gen_summary.get("star_role_scaffold_adjacency_witness") != gen_raw.get("star_role_scaffold_adjacency_witness"):
                err.append("results.summary.gen.star_witness != raw.gen.star_witness")
            if gen_summary.get("intact_no_catalyze_grid") != gen_raw.get("intact_no_catalyze_grid"):
                err.append("results.summary.gen.grid_nocat != raw.gen.grid_nocat")
            gs_by = gen_summary.get("by_graph")
            if isinstance(gs_by, dict):
                for g in GRAPHS:
                    _check_key_set(gs_by.get(g), SUMMARY_BY_GRAPH_KEYS, f"results.summary.gen.by_graph.{g}", err)
        else:
            err.append("results.summary.generational_organization: expected dict")
        con_summary = summary.get("resource_condensation")
        if isinstance(con_summary, dict):
            _check_key_set(con_summary.get("scale"), CON_SUMMARY_SCALE_KEYS, "results.summary.con.scale", err)
            if con_summary.get("rule_summary") != con_raw.get("rule_summary"):
                err.append("results.summary.con.rule_summary != raw.con.rule_summary")
            if con_summary.get("organize_allowed_old_states") != con_raw.get("organize_allowed_old_states"):
                err.append("results.summary.con.organize_allowed_old_states != raw.con")
            cs_by = con_summary.get("by_graph")
            if isinstance(cs_by, dict):
                for g in GRAPHS:
                    _check_key_set(cs_by.get(g), SUMMARY_CON_BY_GRAPH_KEYS, f"results.summary.con.by_graph.{g}", err)
        else:
            err.append("results.summary.resource_condensation: expected dict")
        ada_summary = summary.get("adaptive_topology_organization")
        if isinstance(ada_summary, dict):
            _check_key_set(ada_summary, SUMMARY_ADA_KEYS, "results.summary.ada", err)
            _check_key_set(ada_summary.get("equal_cost_control"), SUMMARY_ADA_ECC_KEYS, "results.summary.ada.equal_cost_control", err)
            _check_key_set(ada_summary.get("causal_accessibility"), SUMMARY_ADA_CAUSAL_KEYS, "results.summary.ada.causal_accessibility", err)
            _check_key_set(ada_summary.get("scale"), SUMMARY_ADA_SCALE_KEYS, "results.summary.ada.scale", err)
            if isinstance(ada_summary.get("scale"), dict):
                if not _nonempty_str(ada_summary["scale"].get("principle")):
                    err.append("results.summary.ada.scale.principle: expected non-empty string")
                elif isinstance(ada_raw.get("scale"), dict) and ada_summary["scale"].get("principle") != ada_raw["scale"].get("principle"):
                    err.append("results.summary.ada.scale.principle != raw.ada.scale.principle")
            rv = ada_summary.get("rule_variants")
            if isinstance(rv, dict):
                if set(rv.keys()) != ADA_RULE_VARIANTS_KEYS:
                    err.append("results.summary.ada.rule_variants keys mismatch")
                for label, val in rv.items():
                    _check_key_set(val, SUMMARY_ADA_RULE_VARIANT_KEYS, f"results.summary.ada.rule_variants.{label}", err)
            if ada_summary.get("counterexample_names") != list(ADA_COUNTEREXAMPLES):
                err.append("results.summary.ada.counterexample_names mismatch")
        else:
            err.append("results.summary.adaptive_topology_organization: expected dict")
        cross_summary = summary.get("cross_family")
        if isinstance(cross_summary, dict):
            _check_key_set(cross_summary, SUMMARY_CROSS_KEYS, "results.summary.cross", err)
            if cross_summary.get("equal_cost_control") != cross_raw.get("equal_cost_control"):
                err.append("results.summary.cross.equal_cost_control != raw.cross.equal_cost_control")
            rb = cross_summary.get("recovery_boundary")
            if isinstance(rb, dict):
                _check_key_set(rb, {"family_A_path6", "family_B_path6", "family_A_all_graphs", "family_B_all_graphs"}, "results.summary.cross.recovery_boundary", err)
                if isinstance(fa, dict) and rb.get("family_A_path6") != fa.get("all_reachable_goal_damage_recovery_by_graph", {}).get("path"):
                    err.append("results.summary.cross.recovery_boundary.family_A_path6 != raw.cross.family_A path")
                if isinstance(fb, dict) and rb.get("family_B_path6") != fb.get("all_reachable_goal_damage_recovery_by_graph", {}).get("path"):
                    err.append("results.summary.cross.recovery_boundary.family_B_path6 != raw.cross.family_B path")
                for fam_key, rec in (("family_A_all_graphs", exp["gen"]["by_graph"]), ("family_B_all_graphs", exp["con"]["by_graph"])):
                    block = rb.get(fam_key)
                    if not isinstance(block, dict) or set(block.keys()) != set(GRAPHS):
                        err.append(f"results.summary.cross.recovery_boundary.{fam_key}: wrong graph keys")
                    else:
                        for g in GRAPHS:
                            full_rec = rec[g]["all_reachable_goal_damage_recovery"]
                            expected_block = {
                                k: full_rec[k]
                                for k in (
                                    "reachable_goal_states",
                                    "total_cases",
                                    "cost1_cases",
                                    "more_than_1_cases",
                                    "max_repair_cost",
                                    "all_recover_in_1",
                                )
                            }
                            _check_key_set(
                                block[g],
                                set(expected_block.keys()),
                                f"results.summary.cross.recovery_boundary.{fam_key}.{g}",
                                err,
                            )
                            _subset(expected_block, block[g], f"results.summary.cross.recovery_boundary.{fam_key}.{g}", err)
        else:
            err.append("results.summary.cross_family: expected dict")
        if not _nonempty_str(summary.get("scope")):
            err.append("results.summary.scope: expected non-empty string")
        elif summary.get("scope") != cross_raw.get("scope"):
            err.append("results.summary.scope != raw.cross_family.scope")
        _check_lean_recorded_list(summary.get("lean_theorems"), "results.summary.lean_theorems", err)

    # Raw file hash check (skipped only for semantic tamper probes).
    if hash_check:
        raw_path = Path(data_dir) / "raw.json"
        if not raw_path.exists():
            err.append("raw.json missing for hash check")
        else:
            actual_hash = hashlib.sha256(raw_path.read_bytes()).hexdigest()
            data_files = results.get("data_files")
            if not isinstance(data_files, dict):
                err.append("results.data_files: expected dict")
            else:
                if data_files.get("raw.json") != actual_hash:
                    err.append("results raw hash mismatch")
                if data_files.get("raw.json") != EXPECTED_RAW_SHA256:
                    err.append("results raw hash != expected new raw sha256")
            if actual_hash != EXPECTED_RAW_SHA256:
                err.append("raw.json file hash != expected new raw sha256")
    return err


# ---------------------------------------------------------------------------
# Tamper probes
# ---------------------------------------------------------------------------

def _set_path(path: Sequence[Any], value: Any) -> Callable[[Dict[str, Any], Dict[str, Any]], None]:
    def fn(raw: Dict[str, Any], res: Dict[str, Any]) -> None:
        cur: Any = raw
        for p in path[:-1]:
            cur = cur[p]
        cur[path[-1]] = value

    return fn


def _set_results(path: Sequence[Any], value: Any) -> Callable[[Dict[str, Any], Dict[str, Any]], None]:
    def fn(raw: Dict[str, Any], res: Dict[str, Any]) -> None:
        cur: Any = res
        for p in path[:-1]:
            cur = cur[p]
        cur[path[-1]] = value

    return fn


def _del_results(path: Sequence[Any]) -> Callable[[Dict[str, Any], Dict[str, Any]], None]:
    def fn(raw: Dict[str, Any], res: Dict[str, Any]) -> None:
        cur: Any = res
        for p in path[:-1]:
            cur = cur[p]
        cur.pop(path[-1], None)

    return fn


def _del_path(path: Sequence[Any]) -> Callable[[Dict[str, Any], Dict[str, Any]], None]:
    def fn(raw: Dict[str, Any], res: Dict[str, Any]) -> None:
        cur: Any = raw
        for p in path[:-1]:
            cur = cur[p]
        cur.pop(path[-1], None)

    return fn


def _mutate_shared_principles(old: str, new: str) -> Callable[[Dict[str, Any], Dict[str, Any]], None]:
    def fn(raw: Dict[str, Any], res: Dict[str, Any]) -> None:
        raw["cross_family"]["shared_principles"] = [
            p.replace(old, new) for p in raw["cross_family"]["shared_principles"]
        ]

    return fn


def _mutations() -> List[Tuple[str, str, Callable[[Dict[str, Any], Dict[str, Any]], None], bool]]:
    muts: List[Tuple[str, str, Callable[[Dict[str, Any], Dict[str, Any]], None], bool]] = []

    def add(cat: str, desc: str, fn: Callable[[Dict[str, Any], Dict[str, Any]], None], use_hash: bool = False) -> None:
        muts.append((cat, desc, fn, use_hash))

    gp = ["generational_organization", "by_graph"]
    cp = ["resource_condensation", "by_graph"]
    # --- generational topology / BFS ---
    add("generational_topology", "path intact min", _set_path(gp + ["path", "intact", "optimal", "min_events"], 4))
    add("generational_topology", "path intact witness", _set_path(gp + ["path", "intact", "optimal", "witness"], ["nucleate_1"]))
    add("generational_topology", "path intact reachable", _set_path(gp + ["path", "intact", "optimal", "reachable"], False))
    add("generational_topology", "path prevented reachable", _set_path(gp + ["path", "prevented", "optimal", "reachable"], True))
    add("generational_topology", "path removed total", _set_path(gp + ["path", "removed", "total_min"], 6))
    add("generational_topology", "path post equals initial", _set_path(gp + ["path", "removed", "post_equals_initial"], False))
    add("generational_topology", "path remaining goal min", _set_path(gp + ["path", "removed", "remaining_goal", "min_events"], 4))
    add("generational_topology", "path matched budget goal", _set_path(gp + ["path", "removed", "at_matched_budget", "goal_reached"], True))
    add("generational_topology", "path matched budget max scaffold", _set_path(gp + ["path", "removed", "at_matched_budget", "max_scaffold"], 2))
    add("generational_topology", "path matched budget states", _set_path(gp + ["path", "removed", "at_matched_budget", "states"], 27))
    add("generational_topology", "path first scaffold", _set_path(gp + ["path", "causal_enablement", "first_scaffold_intact", "min_events"], 2))
    add("generational_topology", "path first role intact", _set_path(gp + ["path", "causal_enablement", "first_role_intact", "min_events"], 3))
    add("generational_topology", "path first role prevented", _set_path(gp + ["path", "causal_enablement", "first_role_prevented", "reachable"], True))
    add("generational_topology", "path first role removed total", _set_path(gp + ["path", "causal_enablement", "first_role_removed_total"], 5))
    add("generational_topology", "path witness recovery cost", _set_path(gp + ["path", "witness_final_state_recovery", 0, "min_repair_events"], 2))
    add("generational_topology", "path witness all recoverable", _set_path(gp + ["path", "witness_all_single_site_recoverable"], False))
    add("generational_topology", "path witness max repair cost", _set_path(gp + ["path", "witness_max_repair_cost"], 2))
    add("generational_topology", "path growth strict", _set_path(gp + ["path", "intact", "growth_trace", "strictly_cumulative"], False))
    add("generational_topology", "path growth trace scaffold", _set_path(gp + ["path", "intact", "growth_trace", "steps", 2, "scaffold"], 9))
    add("generational_topology", "cycle removed total", _set_path(gp + ["cycle", "removed", "total_min"], 8))
    add("generational_topology", "grid intact min", _set_path(gp + ["grid2x3", "intact", "optimal", "min_events"], 6))
    add("generational_topology", "star intact reachable", _set_path(gp + ["star", "intact", "optimal", "reachable"], True))
    add("generational_topology", "star count only min", _set_path(gp + ["star", "count_only_goal", "optimal", "min_events"], 4))
    add("generational_topology", "star witness all recoverable", _set_path(gp + ["star", "witness_all_single_site_recoverable"], True))
    add("generational_topology", "cycle first role intact", _set_path(gp + ["cycle", "causal_enablement", "first_role_intact", "min_events"], 3))
    add("generational_topology", "grid first role removed total", _set_path(gp + ["grid2x3", "causal_enablement", "first_role_removed_total"], 5))

    # --- generational rule / representation / scale ---
    gr = ["generational_organization", "rule_variants_path6"]
    add("generational_rule_scale", "no_catalyze reachable", _set_path(gr + ["intact_no_catalyze", "goal_reachable"], False))
    add("generational_rule_scale", "no_catalyze min", _set_path(gr + ["intact_no_catalyze", "min_events"], 5))
    add("generational_rule_scale", "no_catalyze witness", _set_path(gr + ["intact_no_catalyze", "witness"], ["nucleate_1"]))
    add("generational_rule_scale", "no_grow reachable", _set_path(gr + ["intact_no_grow", "goal_reachable"], False))
    add("generational_rule_scale", "no_grow min", _set_path(gr + ["intact_no_grow", "min_events"], 4))
    add("generational_rule_scale", "role scaffold only min", _set_path(gr + ["intact_role_scaffold_only", "min_events"], 6))
    add("generational_rule_scale", "no_catalyze count only min", _set_path(gr + ["intact_no_catalyze_count_only", "min_events"], 4))
    grp = ["generational_organization", "representation_variant"]
    add("generational_rule_scale", "representation canonical", _set_path(grp + ["canonical_min_events"], 6))
    add("generational_rule_scale", "representation symbolic", _set_path(grp + ["symbolic_min_events"], 6))
    add("generational_rule_scale", "representation witnesses equal", _set_path(grp + ["witnesses_equal"], False))
    add("generational_rule_scale", "representation invariant", _set_path(grp + ["representation_invariant"], False))
    gs = ["generational_organization", "scale"]
    add("generational_rule_scale", "gen scale total", _set_path(gs + ["checks_total"], 23))
    add("generational_rule_scale", "gen scale total 18", _set_path(gs + ["checks_total"], 18))
    add("generational_rule_scale", "gen scale all optimal", _set_path(gs + ["all_schedules_optimal"], False))
    add("generational_rule_scale", "gen scale min formula", _set_path(gs + ["min_events_formula"], "L+1"))
    add("generational_rule_scale", "gen scale capacity formula", _set_path(gs + ["capacity_formula"], "n >= L+2"))
    add("generational_rule_scale", "gen scale study", _set_path(gs + ["study"], "wrong_scale_study"))
    add("generational_rule_scale", "gen scale principle empty", _set_path(gs + ["principle"], ""))
    add("generational_rule_scale", "gen exact L4 min", _set_path(gs + ["exact_n6_L4_check", "min_events"], 4))
    add("generational_rule_scale", "gen exact L4 matches", _set_path(gs + ["exact_n6_L4_check", "matches"], False))
    add("generational_rule_scale", "gen exact L4 expected", _set_path(gs + ["exact_n6_L4_check", "expected_min_events"], 6))
    add("generational_rule_scale", "gen exact L4 witness", _set_path(gs + ["exact_n6_L4_check", "witness"], []))
    add("generational_rule_scale", "gen exact L6 min", _set_path(gs + ["exact_n6_L6_check", "min_events"], 7))
    add("generational_rule_scale", "gen exact L6 matches", _set_path(gs + ["exact_n6_L6_check", "matches"], False))
    add("generational_rule_scale", "gen exact L6 expected", _set_path(gs + ["exact_n6_L6_check", "expected_min_events"], 7))
    add("generational_rule_scale", "gen scale row achieved", _set_path(gs + ["rows", 0, "achieved"], False))
    add("generational_rule_scale", "gen scale row optimal", _set_path(gs + ["rows", 0, "schedule_optimal"], False))
    add("generational_rule_scale", "gen scale row event count", _set_path(gs + ["rows", 1, "event_count"], 99))
    add("generational_rule_scale", "gen scale row chain length", _set_path(gs + ["rows", 2, "chain_length"], 8))
    add("generational_rule_scale", "gen scale row expected", _set_path(gs + ["rows", 3, "expected_min_events"], 99))
    add("generational_rule_scale", "gen scale row capacity", _set_path(gs + ["rows", 3, "capacity_n_ge_max_L_5"], False))
    add("generational_rule_scale", "gen scale row counts", _set_path(gs + ["rows", 0, "achieved_counts", "scaffold"], 2))
    add("generational_rule_scale", "gen scale row chain", _set_path(gs + ["rows", 0, "chain"], []))
    add("generational_rule_scale", "gen scale row events", _set_path(gs + ["rows", 4, "events"], []))
    add("generational_rule_scale", "gen scale ce n", _set_path(gs + ["counterexamples", 0, "n"], 7))
    add("generational_rule_scale", "gen scale ce old cap", _set_path(gs + ["counterexamples", 1, "old_capacity_n_ge_L_plus_2"], True))
    add("generational_rule_scale", "gen scale ce event count", _set_path(gs + ["counterexamples", 2, "event_count"], 6))
    add("generational_rule_scale", "gen scale ce achieved", _set_path(gs + ["counterexamples", 0, "achieved"], False))
    add("generational_rule_scale", "gen scale ce path achieved", _set_path(gs + ["counterexamples", 0, "achieved_by_graph", "path", "achieved"], False))
    add("generational_rule_scale", "gen scale ce cycle chain", _set_path(gs + ["counterexamples", 0, "achieved_by_graph", "cycle", "chain"], []))
    add("generational_rule_scale", "gen scale ce lesson empty", _set_path(gs + ["counterexamples", 0, "lesson"], ""))
    add("generational_rule_scale", "gen scale ce name", _set_path(gs + ["counterexamples", 0, "name"], "wrong_name"))
    gce = ["generational_organization", "counterexamples"]
    add("generational_rule_scale", "gen counterexamples empty", _set_path(gce, []))
    add("generational_rule_scale", "gen counterexample evidence empty", _set_path(gce + [0, "evidence"], ""))
    add("generational_rule_scale", "gen scale counterexample name", _set_path(gce + [4, "name"], "wrong_name"))

    # --- condensation topology / BFS ---
    for graph in GRAPHS:
        add("condensation_topology", f"{graph} intact min", _set_path(cp + [graph, "intact", "optimal", "min_events"], 5))
        add("condensation_topology", f"{graph} prevented reachable", _set_path(cp + [graph, "prevented", "optimal", "reachable"], True))
        add("condensation_topology", f"{graph} removed total", _set_path(cp + [graph, "removed", "total_min"], 8))
    add("condensation_topology", "path intact witness", _set_path(cp + ["path", "intact", "optimal", "witness"], []))
    add("condensation_topology", "path post equals initial", _set_path(cp + ["path", "removed", "post_equals_initial"], False))
    add("condensation_topology", "star post equals initial", _set_path(cp + ["star", "removed", "post_equals_initial"], False))
    add("condensation_topology", "path matched budget goal", _set_path(cp + ["path", "removed", "at_matched_budget", "goal_reached"], True))
    add("condensation_topology", "path matched budget max catalyst", _set_path(cp + ["path", "removed", "at_matched_budget", "max_catalyst"], 2))
    add("condensation_topology", "path first catalyst", _set_path(cp + ["path", "causal_enablement", "first_catalyst_intact", "min_events"], 3))
    add("condensation_topology", "path first role", _set_path(cp + ["path", "causal_enablement", "first_role_intact", "min_events"], 2))
    add("condensation_topology", "cycle first role prevented", _set_path(cp + ["cycle", "causal_enablement", "first_role_prevented", "reachable"], True))
    add("condensation_topology", "star first role removed total", _set_path(cp + ["star", "causal_enablement", "first_role_removed_total"], 5))
    add("condensation_topology", "grid witness max repair cost", _set_path(cp + ["grid2x3", "witness_max_repair_cost"], 2))
    add("condensation_topology", "path witness recovery cost", _set_path(cp + ["path", "witness_final_state_recovery", 1, "min_repair_events"], 2))
    add("condensation_topology", "star witness all recoverable", _set_path(cp + ["star", "witness_all_single_site_recoverable"], False))
    add("condensation_topology", "grid trace final goal", _set_path(cp + ["grid2x3", "intact", "growth_trace", "final_goal"], False))
    add("condensation_topology", "cycle trace catalyst", _set_path(cp + ["cycle", "intact", "growth_trace", "steps", 2, "catalyst"], 2))

    # --- condensation rules / scale ---
    cr = ["resource_condensation", "rule_variants_path6"]
    add("condensation_rule_scale", "threshold1 reachable", _set_path(cr + ["path_threshold1_prevented", "goal_reachable"], False))
    add("condensation_rule_scale", "threshold1 min", _set_path(cr + ["path_threshold1_prevented", "min_events"], 5))
    add("condensation_rule_scale", "threshold1 witness", _set_path(cr + ["path_threshold1_prevented", "witness"], []))
    add("condensation_rule_scale", "threshold3 reachable", _set_path(cr + ["path_threshold3_intact", "goal_reachable"], True))
    add("condensation_rule_scale", "no grow reachable", _set_path(cr + ["path_no_grow_intact", "goal_reachable"], True))
    add("condensation_rule_scale", "no organize reachable", _set_path(cr + ["path_no_organize_intact", "goal_reachable"], True))
    cs = ["resource_condensation", "scale"]
    add("condensation_rule_scale", "con scale total", _set_path(cs + ["checks_total"], 188))
    add("condensation_rule_scale", "con scale all optimal", _set_path(cs + ["all_schedules_optimal"], False))
    add("condensation_rule_scale", "con exact matches", _set_path(cs + ["exact_n6_all_match"], False))
    add("condensation_rule_scale", "con exact row min", _set_path(cs + ["exact_n6_bfs_checks", 0, "min_events"], 3))
    add("condensation_rule_scale", "con exact row matches", _set_path(cs + ["exact_n6_bfs_checks", 2, "matches"], False))
    add("condensation_rule_scale", "con scale row optimal", _set_path(cs + ["rows", 0, "schedule_optimal"], False))
    add("condensation_rule_scale", "con scale row events", _set_path(cs + ["rows", 5, "event_count"], 99))
    add("condensation_rule_scale", "con scale row counts", _set_path(cs + ["rows", 10, "achieved_counts", "catalyst"], 99))
    add("condensation_rule_scale", "con scale row expected", _set_path(cs + ["rows", -1, "expected_lower_bound_k_plus_r_plus_1"], 99))
    add("condensation_rule_scale", "con scale row events list", _set_path(cs + ["rows", 3, "events"], []))
    add("condensation_rule_scale", "con scale principle empty", _set_path(cs + ["principle"], ""))

    # --- cross-family synthesis ---
    fa = ["cross_family", "family_A_role_catalyzed_generations"]
    add("cross_family", "A path intact", _set_path(fa + ["path_intact_min_events"], 4))
    add("cross_family", "A path removed", _set_path(fa + ["path_removed_total_min"], 6))
    add("cross_family", "A path prevented", _set_path(fa + ["path_prevented_reachable"], True))
    add("cross_family", "A first role intact", _set_path(fa + ["first_role_intact"], 3))
    add("cross_family", "A first role removed", _set_path(fa + ["first_role_removed_total"], 5))
    add("cross_family", "A star alternating", _set_path(fa + ["star_alternating_goal_reachable"], True))
    add("cross_family", "A star count only", _set_path(fa + ["star_count_only_min"], 4))
    add("cross_family", "A scale checks", _set_path(fa + ["scale_checks"], 17))
    add("cross_family", "A scale checks 18", _set_path(fa + ["scale_checks"], 18))
    add("cross_family", "A scale optimal", _set_path(fa + ["scale_all_optimal"], False))
    add("cross_family", "A representation invariant", _set_path(fa + ["representation_invariant"], False))
    add("cross_family", "A rule family empty", _set_path(fa + ["rule_family"], ""))
    add("cross_family", "A goal empty", _set_path(fa + ["goal"], ""))
    add("cross_family", "A scale formula empty", _set_path(fa + ["scale_formula"], ""))
    fb = ["cross_family", "family_B_resource_condensation"]
    add("cross_family", "B path intact", _set_path(fb + ["path_intact_min_events"], 5))
    add("cross_family", "B path removed", _set_path(fb + ["path_removed_total_min"], 8))
    add("cross_family", "B path prevented", _set_path(fb + ["path_prevented_reachable"], True))
    add("cross_family", "B first catalyst", _set_path(fb + ["first_catalyst_intact"], 3))
    add("cross_family", "B first role intact", _set_path(fb + ["first_role_intact"], 4))
    add("cross_family", "B first role removed", _set_path(fb + ["first_role_removed_total"], 5))
    add("cross_family", "B all intact", _set_path(fb + ["all_topologies_intact_cost6"], False))
    add("cross_family", "B all prevented", _set_path(fb + ["all_topologies_prevented_unreachable"], False))
    add("cross_family", "B all removed", _set_path(fb + ["all_topologies_removed_total9"], False))
    add("cross_family", "B scale checks", _set_path(fb + ["scale_checks"], 188))
    add("cross_family", "B scale optimal", _set_path(fb + ["scale_all_optimal"], False))
    add("cross_family", "B rule family empty", _set_path(fb + ["rule_family"], ""))
    add("cross_family", "B scale formula empty", _set_path(fb + ["scale_formula"], ""))
    add("cross_family", "shared principles empty", _set_path(["cross_family", "shared_principles"], []))
    add("cross_family", "tensions empty", _set_path(["cross_family", "tensions_resolved_scoped"], {}))
    add("cross_family", "tension value empty", _set_path(["cross_family", "tensions_resolved_scoped", "autonomous_vs_supplied"], ""))
    add("cross_family", "cross scope empty", _set_path(["cross_family", "scope"], ""))
    add("cross_family", "cross study wrong", _set_path(["cross_family", "study"], "wrong_cross_study"))

    # --- results summary consistency ---
    sm = ["summary"]
    add("results", "schema", lambda r, res: res.__setitem__("schema", "wrong_schema"))
    add("results", "study", _set_results(sm + ["study"], "wrong_study"))
    add("results", "gen path intact", _set_results(sm + ["generational_organization", "by_graph", "path", "intact_min_events"], 4))
    add("results", "gen path witness", _set_results(sm + ["generational_organization", "by_graph", "path", "intact_witness"], []))
    add("results", "gen rule no_catalyze", _set_results(sm + ["generational_organization", "rule_variants", "intact_no_catalyze", "min_events"], 5))
    add("results", "gen representation", _set_results(sm + ["generational_organization", "representation_invariant"], False))
    add("results", "gen scale total", _set_results(sm + ["generational_organization", "scale", "checks_total"], 23))
    add("results", "gen scale total 18", _set_results(sm + ["generational_organization", "scale", "checks_total"], 18))
    add("results", "gen scale min formula", _set_results(sm + ["generational_organization", "scale", "min_events_formula"], "L+1"))
    add("results", "gen scale capacity formula", _set_results(sm + ["generational_organization", "scale", "capacity_formula"], "n >= L+2"))
    add("results", "gen scale L4 min", _set_results(sm + ["generational_organization", "scale", "exact_n6_L4_min_events"], 4))
    add("results", "gen scale L6 min", _set_results(sm + ["generational_organization", "scale", "exact_n6_L6_min_events"], 7))
    add("results", "gen scale principle", _set_results(sm + ["generational_organization", "scale", "principle"], ""))
    add("results", "gen counterexamples", _set_results(sm + ["generational_organization", "counterexample_names"], []))
    add("results", "con path intact", _set_results(sm + ["resource_condensation", "by_graph", "path", "intact_min_events"], 5))
    add("results", "con rule threshold3", _set_results(sm + ["resource_condensation", "rule_variants", "path_threshold3_intact", "goal_reachable"], True))
    add("results", "con scale total", _set_results(sm + ["resource_condensation", "scale", "checks_total"], 188))
    add("results", "cross A invariant", _set_results(sm + ["cross_family", "family_A_invariants", "path_intact_min_events"], 4))
    add("results", "cross A first role removed", _set_results(sm + ["cross_family", "family_A_invariants", "first_role_removed_total"], 5))
    add("results", "cross A scale checks", _set_results(sm + ["cross_family", "family_A_invariants", "scale_checks"], 18))
    add("results", "cross B first role removed", _set_results(sm + ["cross_family", "family_B_invariants", "first_role_removed_total"], 5))
    add("results", "cross B invariant", _set_results(sm + ["cross_family", "family_B_invariants", "all_topologies_removed_total9"], False))
    add("results", "lean theorems", _set_results(sm + ["lean_theorems"], []))
    add("results", "summary scope", _set_results(sm + ["scope"], ""))
    add("results", "data files missing", _del_results(["data_files"]))

    # --- raw hash integrity ---
    add("results_hash", "raw hash zero", _set_results(["data_files", "raw.json"], "0" * 64), use_hash=True)
    add("results_hash", "raw hash missing", _del_results(["data_files", "raw.json"]), use_hash=True)
    add(
        "results_hash",
        "stale raw hash",
        _set_results(
            ["data_files", "raw.json"],
            "de53f795b1c01f88bf3aba7ab66b490008f8555d5e0888caf4a72079058c8fc2",
        ),
        use_hash=True,
    )

    # --- auditor-rework fields: star witness, grid no-catalyze, equal-cost
    # controls, condensation organize-on-raw, and cross-family equal-cost ---
    gsw = ["generational_organization", "star_role_scaffold_adjacency_witness"]
    add("auditor_rework", "star witness valid_word", _set_path(gsw + ["valid_word"], False))
    add("auditor_rework", "star witness all enabled", _set_path(gsw + ["all_events_enabled"], False))
    add("auditor_rework", "star witness word", _set_path(gsw + ["word"], ["nucleate_0"]))
    add("auditor_rework", "star witness final state", _set_path(gsw + ["final_state"], [0, 0, 0, 0, 0, 0]))
    add("auditor_rework", "star witness role sites", _set_path(gsw + ["role_sites"], []))
    add("auditor_rework", "star witness scaffold sites", _set_path(gsw + ["scaffold_sites"], [1]))
    add("auditor_rework", "star witness adjacency map", _set_path(gsw + ["role_scaffold_adjacency"], {}))
    add("auditor_rework", "star witness adjacent", _set_path(gsw + ["role_scaffold_adjacent"], False))
    add("auditor_rework", "star witness catalyzed sites", _set_path(gsw + ["newly_catalyzed_scaffold_sites"], []))
    add("auditor_rework", "star witness role adjacent new", _set_path(gsw + ["role_adjacent_newly_catalyzed_scaffold"], False))
    add("auditor_rework", "star witness chain3", _set_path(gsw + ["alternating_chain_length3"], []))
    add("auditor_rework", "star witness chain4", _set_path(gsw + ["alternating_chain_length4"], [1, 0, 3, 2]))
    add("auditor_rework", "star witness max path", _set_path(gsw + ["star_max_simple_path_vertices"], 4))
    add("auditor_rework", "star witness has 4 path", _set_path(gsw + ["star_has_4_vertex_simple_path"], True))
    add("auditor_rework", "star witness goal reached", _set_path(gsw + ["alternating_goal_reached"], True))
    add("auditor_rework", "star witness steps", _set_path(gsw + ["steps"], []))
    add("auditor_rework", "star witness lesson empty", _set_path(gsw + ["lesson"], ""))
    add("auditor_rework", "star witness lesson missing claim", _set_path(gsw + ["lesson"], "no 4-vertex simple path"))
    gg = ["generational_organization", "intact_no_catalyze_grid"]
    add("auditor_rework", "grid nocat reachable", _set_path(gg + ["goal_reachable"], False))
    add("auditor_rework", "grid nocat min", _set_path(gg + ["min_events"], 6))
    add("auditor_rework", "grid nocat witness", _set_path(gg + ["witness"], []))
    add("auditor_rework", "grid nocat allow catalyze", _set_path(gg + ["allow_catalyze"], True))
    add("auditor_rework", "grid nocat events enabled", _set_path(gg + ["events_all_enabled"], False))
    add("auditor_rework", "grid nocat catalyze count", _set_path(gg + ["catalyze_events_in_witness"], 1))
    add("auditor_rework", "grid nocat final state", _set_path(gg + ["final_state"], [1, 0, 1, 0, 0, 0]))
    add("auditor_rework", "grid nocat final chain", _set_path(gg + ["final_alternating_chain"], []))
    add("auditor_rework", "grid nocat final goal", _set_path(gg + ["final_goal"], False))
    add("auditor_rework", "grid nocat adjacency without catalysis", _set_path(gg + ["final_adjacency_without_catalysis"], False))
    add("auditor_rework", "grid nocat lesson empty", _set_path(gg + ["lesson"], ""))
    add("auditor_rework", "grid nocat lesson missing claim", _set_path(gg + ["lesson"], "catalyze only"))
    gep = gp + ["path", "equal_cost_control"]
    add("auditor_rework", "gen path ecc retained post", _set_path(gep + ["retained_post_goal_min"], 3))
    add("auditor_rework", "gen path ecc removed post", _set_path(gep + ["removed_post_goal_min"], 4))
    add("auditor_rework", "gen path ecc retained total", _set_path(gep + ["retained_total_min"], 5))
    add("auditor_rework", "gen path ecc removed total", _set_path(gep + ["removed_total_min"], 6))
    add("auditor_rework", "gen path ecc matched budget", _set_path(gep + ["matched_equal_prefix_budget"], 5))
    add("auditor_rework", "gen path ecc noop total", _set_path(gep + ["noop_total_min"], 8))
    add("auditor_rework", "gen path ecc noop equals removed", _set_path(gep + ["noop_equals_removed_total"], False))
    add("auditor_rework", "gen path ecc retained success", _set_path(gep + ["goal_success_at_matched_budget", "retained"], False))
    add("auditor_rework", "gen path ecc removed success", _set_path(gep + ["goal_success_at_matched_budget", "removed"], True))
    add("auditor_rework", "gen path ecc retained prefix", _set_path(gep + ["retained", "prefix"], ["nucleate_1"]))
    add("auditor_rework", "gen path ecc removed prefix", _set_path(gep + ["removed", "prefix"], ["nucleate_1"]))
    add("auditor_rework", "gen path ecc idle noop", _set_path(gep + ["retained", "idle_disrupt_noop"], False))
    add("auditor_rework", "gen path ecc post equals initial", _set_path(gep + ["removed", "post_equals_initial"], False))
    add("auditor_rework", "gen path ecc lesson empty", _set_path(gep + ["lesson"], ""))
    add("auditor_rework", "gen path ecc retained steps", _set_path(gep + ["retained", "steps"], []))
    add("auditor_rework", "gen path ecc post goal", _set_path(gep + ["retained", "post_prefix_goal", "min_events"], 3))
    add("auditor_rework", "gen path ecc post state", _set_path(gep + ["retained", "post_state"], [1, 0, 1, 0, 0, 0]))
    ges = gp + ["star", "equal_cost_control"]
    add("auditor_rework", "gen star ecc retained post", _set_path(ges + ["retained_post_goal_min"], 3))
    add("auditor_rework", "gen star ecc matched budget", _set_path(ges + ["matched_equal_prefix_budget"], 6))
    add("auditor_rework", "gen star ecc noop total", _set_path(ges + ["noop_total_min"], 0))
    add("auditor_rework", "gen star ecc noop equals removed", _set_path(ges + ["noop_equals_removed_total"], False))
    add("auditor_rework", "gen star ecc retained success", _set_path(ges + ["goal_success_at_matched_budget", "retained"], True))
    add("auditor_rework", "gen grid ecc retained total", _set_path(gp + ["grid2x3", "equal_cost_control", "retained_total_min"], 7))
    add("auditor_rework", "gen cycle ecc removed post", _set_path(gp + ["cycle", "equal_cost_control", "removed_post_goal_min"], 4))
    add("auditor_rework", "gen rule summary wrong", _set_path(["generational_organization", "rule_summary"], "wrong rule summary"))
    cep = cp + ["path", "equal_cost_control"]
    add("auditor_rework", "con path ecc retained post", _set_path(cep + ["retained_post_goal_min"], 3))
    add("auditor_rework", "con path ecc removed post", _set_path(cep + ["removed_post_goal_min"], 5))
    add("auditor_rework", "con path ecc retained total", _set_path(cep + ["retained_total_min"], 6))
    add("auditor_rework", "con path ecc removed total", _set_path(cep + ["removed_total_min"], 8))
    add("auditor_rework", "con path ecc matched budget", _set_path(cep + ["matched_equal_prefix_budget"], 6))
    add("auditor_rework", "con path ecc noop total", _set_path(cep + ["noop_total_min"], 8))
    add("auditor_rework", "con path ecc noop equals removed", _set_path(cep + ["noop_equals_removed_total"], False))
    add("auditor_rework", "con path ecc retained success", _set_path(cep + ["goal_success_at_matched_budget", "retained"], False))
    add("auditor_rework", "con path ecc removed success", _set_path(cep + ["goal_success_at_matched_budget", "removed"], True))
    add("auditor_rework", "con path ecc retained prefix", _set_path(cep + ["retained", "prefix"], ["gather_1"]))
    add("auditor_rework", "con path ecc lesson empty", _set_path(cep + ["lesson"], ""))
    add("auditor_rework", "con star ecc removed total", _set_path(cp + ["star", "equal_cost_control", "removed_total_min"], 8))
    add("auditor_rework", "con grid ecc matched budget", _set_path(cp + ["grid2x3", "equal_cost_control", "matched_equal_prefix_budget"], 6))
    add("auditor_rework", "con rule summary wrong", _set_path(["resource_condensation", "rule_summary"], "wrong rule summary"))
    add("auditor_rework", "con rule summary no raw", _set_path(["resource_condensation", "rule_summary"], CON_RULE_SUMMARY.replace("(raw 1 permitted)", "(raw forbidden)")))
    add("auditor_rework", "con organize allowed old states", _set_path(["resource_condensation", "organize_allowed_old_states"], [0, 2]))
    add("auditor_rework", "con organize allowed missing double", _set_path(["resource_condensation", "organize_allowed_old_states"], [0, 1]))
    add("auditor_rework", "con organize allowed empty", _set_path(["resource_condensation", "organize_allowed_old_states"], []))
    ce = ["cross_family", "equal_cost_control"]
    cea = ce + ["family_A_role_catalyzed_generations"]
    add("auditor_rework", "cross ecc A idle site", _set_path(["cross_family", "equal_cost_control", "idle_site"], 4))
    add("auditor_rework", "cross ecc A retained post", _set_path(cea + ["retained_post_goal_min"], 3))
    add("auditor_rework", "cross ecc A removed post", _set_path(cea + ["removed_post_goal_min"], 4))
    add("auditor_rework", "cross ecc A retained total", _set_path(cea + ["retained_total_min"], 5))
    add("auditor_rework", "cross ecc A removed total", _set_path(cea + ["removed_total_min"], 6))
    add("auditor_rework", "cross ecc A matched budget", _set_path(cea + ["matched_equal_prefix_budget"], 5))
    add("auditor_rework", "cross ecc A noop total", _set_path(cea + ["noop_total_min"], 8))
    add("auditor_rework", "cross ecc A noop equals removed", _set_path(cea + ["noop_equals_removed_total"], False))
    add("auditor_rework", "cross ecc A retained success", _set_path(cea + ["retained_goal_success_at_matched_budget"], False))
    add("auditor_rework", "cross ecc A removed success", _set_path(cea + ["removed_goal_success_at_matched_budget"], True))
    add("auditor_rework", "cross ecc A consistency", _set_path(cea + ["path_cycle_grid_consistent"], False))
    add("auditor_rework", "cross ecc A star matched", _set_path(cea + ["star_matched_equal_prefix_budget"], 6))
    add("auditor_rework", "cross ecc A per path retained", _set_path(cea + ["per_graph", "path", "retained_total_min"], 7))
    add("auditor_rework", "cross ecc A per grid removed", _set_path(cea + ["per_graph", "grid2x3", "removed_total_min"], 8))
    add("auditor_rework", "cross ecc A lesson empty", _set_path(cea + ["lesson"], ""))
    add("auditor_rework", "cross ecc A star note empty", _set_path(cea + ["star_note"], ""))
    add("auditor_rework", "cross ecc A per path lesson", _set_path(cea + ["per_graph", "path", "lesson"], ""))
    ceb = ce + ["family_B_resource_condensation"]
    add("auditor_rework", "cross ecc B retained post", _set_path(ceb + ["retained_post_goal_min"], 3))
    add("auditor_rework", "cross ecc B removed post", _set_path(ceb + ["removed_post_goal_min"], 5))
    add("auditor_rework", "cross ecc B retained total", _set_path(ceb + ["retained_total_min"], 6))
    add("auditor_rework", "cross ecc B removed total", _set_path(ceb + ["removed_total_min"], 8))
    add("auditor_rework", "cross ecc B matched budget", _set_path(ceb + ["matched_equal_prefix_budget"], 6))
    add("auditor_rework", "cross ecc B noop total", _set_path(ceb + ["noop_total_min"], 8))
    add("auditor_rework", "cross ecc B noop equals removed", _set_path(ceb + ["noop_equals_removed_total"], False))
    add("auditor_rework", "cross ecc B retained success", _set_path(ceb + ["retained_goal_success_at_matched_budget"], False))
    add("auditor_rework", "cross ecc B removed success", _set_path(ceb + ["removed_goal_success_at_matched_budget"], True))
    add("auditor_rework", "cross ecc B consistency", _set_path(ceb + ["all_four_graphs_consistent"], False))
    add("auditor_rework", "cross ecc B per star retained", _set_path(ceb + ["per_graph", "star", "retained_total_min"], 8))
    add("auditor_rework", "cross ecc B per path removed", _set_path(ceb + ["per_graph", "path", "removed_total_min"], 8))
    add("auditor_rework", "cross ecc B lesson empty", _set_path(ceb + ["lesson"], ""))
    add("auditor_rework", "cross ecc top lesson empty", _set_path(ce + ["lesson"], ""))
    add("auditor_rework", "cross A rule family mismatch", _set_path(fa + ["rule_family"], "wrong rule family"))
    add("auditor_rework", "cross A goal mismatch", _set_path(fa + ["goal"], "wrong goal"))
    sg = ["summary", "generational_organization"]
    add("auditor_rework", "summary gen star witness valid", _set_results(sg + ["star_role_scaffold_adjacency_witness", "valid_word"], False))
    add("auditor_rework", "summary gen star max path", _set_results(sg + ["star_role_scaffold_adjacency_witness", "star_max_simple_path_vertices"], 4))
    add("auditor_rework", "summary gen grid nocat min", _set_results(sg + ["intact_no_catalyze_grid", "min_events"], 6))
    add("auditor_rework", "summary gen grid nocat witness", _set_results(sg + ["intact_no_catalyze_grid", "witness"], []))
    add("auditor_rework", "summary gen path ecc retained", _set_results(sg + ["by_graph", "path", "equal_cost_control", "retained_total_min"], 7))
    add("auditor_rework", "summary gen path ecc removed", _set_results(sg + ["by_graph", "path", "equal_cost_control", "removed_total_min"], 8))
    add("auditor_rework", "summary gen star ecc matched", _set_results(sg + ["by_graph", "star", "equal_cost_control", "matched_equal_prefix_budget"], 6))
    add("auditor_rework", "summary gen star witness lesson", _set_results(sg + ["star_role_scaffold_adjacency_witness", "lesson"], ""))
    add("auditor_rework", "summary gen grid nocat lesson", _set_results(sg + ["intact_no_catalyze_grid", "lesson"], ""))
    sc = ["summary", "resource_condensation"]
    add("auditor_rework", "summary con rule summary", _set_results(sc + ["rule_summary"], "wrong rule summary"))
    add("auditor_rework", "summary con organize allowed", _set_results(sc + ["organize_allowed_old_states"], [0, 2]))
    add("auditor_rework", "summary con path ecc retained", _set_results(sc + ["by_graph", "path", "equal_cost_control", "retained_total_min"], 8))
    add("auditor_rework", "summary con path ecc removed", _set_results(sc + ["by_graph", "path", "equal_cost_control", "removed_total_min"], 8))
    add("auditor_rework", "summary con star ecc retained", _set_results(sc + ["by_graph", "star", "equal_cost_control", "retained_total_min"], 8))
    sx = ["summary", "cross_family"]
    add("auditor_rework", "summary cross ecc A retained", _set_results(sx + ["equal_cost_control", "family_A_role_catalyzed_generations", "retained_total_min"], 7))
    add("auditor_rework", "summary cross ecc B removed", _set_results(sx + ["equal_cost_control", "family_B_resource_condensation", "removed_total_min"], 8))
    add("auditor_rework", "summary cross ecc A star matched", _set_results(sx + ["equal_cost_control", "family_A_role_catalyzed_generations", "star_matched_equal_prefix_budget"], 6))
    add("auditor_rework", "summary cross ecc B consistency", _set_results(sx + ["equal_cost_control", "family_B_resource_condensation", "all_four_graphs_consistent"], False))
    # =====================================================================
    # Auditor-rework 2 probes: adaptive topology, recovery boundary,
    # delayed projection, shared-principle qualifications, Lean list,
    # and new raw keys.
    # =====================================================================
    ap = ["adaptive_topology_organization"]
    add("adaptive_topology", "n4 intact min", _set_path(ap + ["intact", "optimal", "min_events"], 5))
    add("adaptive_topology", "n4 intact witness", _set_path(ap + ["intact", "optimal", "witness"], []))
    add("adaptive_topology", "n4 intact reachable", _set_path(ap + ["intact", "optimal", "reachable"], False))
    add("adaptive_topology", "n4 intact states explored", _set_path(ap + ["intact", "optimal", "states_explored"], 154))
    add("adaptive_topology", "n4 path witness cost", _set_path(ap + ["intact", "path_witness_cost"], 5))
    add("adaptive_topology", "n4 path witness enabled", _set_path(ap + ["intact", "path_witness_all_events_enabled"], False))
    add("adaptive_topology", "n4 path final goal", _set_path(ap + ["intact", "path_witness_final", "goal"], False))
    add("adaptive_topology", "n4 path final edges", _set_path(ap + ["intact", "path_witness_final", "active_edge_count"], 2))
    add("adaptive_topology", "n4 path steps", _set_path(ap + ["intact", "path_witness_steps"], []))
    add("adaptive_topology", "n4 growth strict", _set_path(ap + ["intact", "growth_trace", "strictly_cumulative"], False))
    add("adaptive_topology", "n4 growth counts", _set_path(ap + ["intact", "growth_trace", "organized_site_counts", 0], 0))
    add("adaptive_topology", "n4 growth final goal", _set_path(ap + ["intact", "growth_trace", "final_goal"], False))
    add("adaptive_topology", "n4 growth step edge", _set_path(ap + ["intact", "growth_trace", "steps", 1, "active_edge_count"], 0))
    add("adaptive_topology", "n4 prevented initial", _set_path(ap + ["prevented", "initial"], [1, 0, 0, 0, 0, 0, 0, 0, 0, 0]))
    add("adaptive_topology", "n4 prevented no active", _set_path(ap + ["prevented", "initial_no_active_node"], False))
    add("adaptive_topology", "n4 prevented reachable", _set_path(ap + ["prevented", "optimal", "reachable"], True))
    add("adaptive_topology", "n4 prevented states", _set_path(ap + ["prevented", "optimal", "states_explored"], 2))
    add("adaptive_topology", "n4 prevented lesson", _set_path(ap + ["prevented", "lesson"], ""))
    add("adaptive_topology", "n4 removed total", _set_path(ap + ["removed", "total_min"], 7))
    add("adaptive_topology", "n4 removed prefix cost", _set_path(ap + ["removed", "prefix_cost"], 1))
    add("adaptive_topology", "n4 removed post initial", _set_path(ap + ["removed", "post_equals_initial"], False))
    add("adaptive_topology", "n4 removed remaining min", _set_path(ap + ["removed", "remaining_goal", "min_events"], 5))
    add("adaptive_topology", "n4 removed remaining reachable", _set_path(ap + ["removed", "remaining_goal", "reachable"], False))
    add("adaptive_topology", "n4 removed steps", _set_path(ap + ["removed", "steps"], []))
    aec = ap + ["equal_cost_control"]
    add("adaptive_topology", "n4 ecc retained post", _set_path(aec + ["retained_post_goal_min"], 4))
    add("adaptive_topology", "n4 ecc removed post", _set_path(aec + ["removed_post_goal_min"], 5))
    add("adaptive_topology", "n4 ecc retained total", _set_path(aec + ["retained_total_min"], 6))
    add("adaptive_topology", "n4 ecc removed total", _set_path(aec + ["removed_total_min"], 7))
    add("adaptive_topology", "n4 ecc matched budget", _set_path(aec + ["matched_equal_prefix_budget"], 6))
    add("adaptive_topology", "n4 ecc noop total", _set_path(aec + ["noop_total_min"], 7))
    add("adaptive_topology", "n4 ecc retained success", _set_path(aec + ["goal_success_at_matched_budget", "retained"], False))
    add("adaptive_topology", "n4 ecc removed success", _set_path(aec + ["goal_success_at_matched_budget", "removed"], True))
    add("adaptive_topology", "n4 ecc prefix equal", _set_path(aec + ["equal_prefix_cost"], False))
    add("adaptive_topology", "n4 ecc idle site", _set_path(aec + ["idle_site"], 8))
    add("adaptive_topology", "n4 ecc idle edge", _set_path(aec + ["idle_edge"], "01"))
    add("adaptive_topology", "n4 ecc idle initial off", _set_path(aec + ["idle_site_initial_off"], False))
    add("adaptive_topology", "n4 ecc retained active edges", _set_path(aec + ["retained_post_active_edges"], []))
    add("adaptive_topology", "n4 ecc retained active nodes", _set_path(aec + ["retained_post_active_nodes"], []))
    add("adaptive_topology", "n4 ecc removed active nodes", _set_path(aec + ["removed_post_active_nodes"], [1]))
    add("adaptive_topology", "n4 ecc noop active edges", _set_path(aec + ["noop_post_active_edges"], ["01"]))
    add("adaptive_topology", "n4 ecc noop equals", _set_path(aec + ["noop_equals_removed_total"], False))
    add("adaptive_topology", "n4 ecc lesson", _set_path(aec + ["lesson"], ""))
    add("adaptive_topology", "n4 ecc retained goal min", _set_path(aec + ["retained", "post_prefix_goal", "min_events"], 4))
    add("adaptive_topology", "n4 ecc retained idle noop", _set_path(aec + ["retained", "idle_disrupt_noop"], False))
    add("adaptive_topology", "n4 ecc retained steps", _set_path(aec + ["retained", "steps"], []))
    add("adaptive_topology", "n4 ecc removed post initial", _set_path(aec + ["removed", "post_equals_initial"], False))
    add("adaptive_topology", "n4 ecc removed post state", _set_path(aec + ["removed", "post_state"], [1, 1, 1, 1, 1, 1, 1, 1, 1, 1]))
    add("adaptive_topology", "n4 ecc noop post initial", _set_path(aec + ["noop_initial_control", "post_equals_initial"], False))
    add("adaptive_topology", "n4 ecc noop matches", _set_path(aec + ["noop_initial_control", "matches_removed_total"], False))
    ac = ap + ["causal_accessibility"]
    add("adaptive_topology", "causal init activate", _set_path(ac + ["initial_enabled_activate_events"], ["activate_01"]))
    add("adaptive_topology", "causal init bond", _set_path(ac + ["initial_enabled_bond_events"], []))
    add("adaptive_topology", "causal init nodes", _set_path(ac + ["initial_active_nodes"], [0, 1]))
    add("adaptive_topology", "causal init edges", _set_path(ac + ["initial_active_edges"], ["01"]))
    add("adaptive_topology", "causal reachable count", _set_path(ac + ["reachable_states_from_initial"], 1023))
    add("adaptive_topology", "causal nobond count", _set_path(ac + ["states_reachable_without_any_bond_event"], 1))
    add("adaptive_topology", "causal nobond max nodes", _set_path(ac + ["max_active_nodes_without_any_bond_event"], 2))
    add("adaptive_topology", "causal nobond enables activate", _set_path(ac + ["no_bond_states_enabled_activate_events"], ["activate_01"]))
    add("adaptive_topology", "causal zero edge count", _set_path(ac + ["zero_active_edge_reachable_states"], 15))
    add("adaptive_topology", "causal zero edge activates", _set_path(ac + ["zero_edge_states_enabled_activate_events"], ["activate_01"]))
    add("adaptive_topology", "causal no activation true", _set_path(ac + ["no_activation_before_edge_formation"], False))
    add("adaptive_topology", "causal each edge enables", _set_path(ac + ["each_new_persistent_edge_enables_activation"], False))
    add("adaptive_topology", "causal edge steps", _set_path(ac + ["edge_formation_steps"], []))
    add("adaptive_topology", "causal edge step0 after bond", _set_path(ac + ["edge_formation_steps", 0, "activate_enabled_after_bond"], False))
    add("adaptive_topology", "causal edge step0 before bond", _set_path(ac + ["edge_formation_steps", 0, "activate_enabled_before_bond"], True))
    add("adaptive_topology", "causal edge step0 new node", _set_path(ac + ["edge_formation_steps", 0, "activation_writes_new_node_active"], False))
    add("adaptive_topology", "causal edge step0 persists", _set_path(ac + ["edge_formation_steps", 0, "edge_persists_to_final_goal_state"], False))
    add("adaptive_topology", "causal lesson", _set_path(ac + ["lesson"], ""))
    arv = ap + ["rule_variants"]
    add("adaptive_topology", "bond disabled reachable", _set_path(arv + ["bond_disabled", "goal_reachable"], True))
    add("adaptive_topology", "bond disabled states", _set_path(arv + ["bond_disabled", "states_explored"], 1))
    add("adaptive_topology", "bond disabled allow", _set_path(arv + ["bond_disabled", "allow_bond"], True))
    add("adaptive_topology", "activate disabled reachable", _set_path(arv + ["activate_disabled", "goal_reachable"], True))
    add("adaptive_topology", "activate disabled states", _set_path(arv + ["activate_disabled", "states_explored"], 15))
    add("adaptive_topology", "activate disabled allow", _set_path(arv + ["activate_disabled", "allow_activate"], True))
    add("adaptive_topology", "disrupt variant post initial", _set_path(arv + ["disrupt_edge_returns_to_initial", "post_equals_initial"], False))
    add("adaptive_topology", "disrupt variant remaining min", _set_path(arv + ["disrupt_edge_returns_to_initial", "remaining_goal", "min_events"], 5))
    add("adaptive_topology", "disrupt variant total", _set_path(arv + ["disrupt_edge_returns_to_initial", "total_min"], 7))
    add("adaptive_topology", "oriented reachable", _set_path(arv + ["initial_only_highest_index_active", "goal_reachable"], True))
    add("adaptive_topology", "oriented states", _set_path(arv + ["initial_only_highest_index_active", "states_explored"], 1))
    add("adaptive_topology", "oriented node", _set_path(arv + ["initial_only_highest_index_active", "initial_active_node"], 0))
    asc = ap + ["scale"]
    add("adaptive_topology", "scale checks", _set_path(asc + ["checks_total"], 3))
    add("adaptive_topology", "scale all optimal", _set_path(asc + ["all_schedules_optimal"], False))
    add("adaptive_topology", "scale formula", _set_path(asc + ["min_events_formula"], "2*n"))
    add("adaptive_topology", "scale study", _set_path(asc + ["study"], "wrong"))
    add("adaptive_topology", "scale principle", _set_path(asc + ["principle"], ""))
    add("adaptive_topology", "scale lower argument", _set_path(asc + ["lower_bound_argument"], ""))
    add("adaptive_topology", "scale row0 events", _set_path(asc + ["rows", 0, "event_count"], 7))
    add("adaptive_topology", "scale row1 expected", _set_path(asc + ["rows", 1, "expected_min_events"], 7))
    add("adaptive_topology", "scale row2 events", _set_path(asc + ["rows", 2, "event_count"], 9))
    add("adaptive_topology", "scale row3 expected", _set_path(asc + ["rows", 3, "expected_min_events"], 11))
    add("adaptive_topology", "scale row0 optimal", _set_path(asc + ["rows", 0, "schedule_optimal"], False))
    add("adaptive_topology", "scale row0 goal", _set_path(asc + ["rows", 0, "achieved_goal"], False))
    add("adaptive_topology", "scale row0 connected", _set_path(asc + ["rows", 0, "achieved_connected"], False))
    add("adaptive_topology", "scale row0 edges", _set_path(asc + ["rows", 0, "achieved_active_edges"], []))
    add("adaptive_topology", "scale row0 lower bound", _set_path(asc + ["rows", 0, "lower_bound_events"], 5))
    add("adaptive_topology", "scale row0 exact min", _set_path(asc + ["rows", 0, "exact_bfs_min_events"], 7))
    add("adaptive_topology", "scale row0 exact states", _set_path(asc + ["rows", 0, "exact_bfs_states_explored"], 154))
    add("adaptive_topology", "scale row1 exact min", _set_path(asc + ["rows", 1, "exact_bfs_min_events"], 7))
    add("adaptive_topology", "scale row1 exact states", _set_path(asc + ["rows", 1, "exact_bfs_states_explored"], 2047))
    add("adaptive_topology", "scale row2 exact checked", _set_path(asc + ["rows", 2, "exact_bfs_checked"], True))
    add("adaptive_topology", "scale row2 exact matches", _set_path(asc + ["rows", 2, "exact_bfs_matches_lower_bound"], True))
    add("adaptive_topology", "scale exact n4 min", _set_path(asc + ["exact_n4_bfs_check", "min_events"], 7))
    add("adaptive_topology", "scale exact n4 size", _set_path(asc + ["exact_n4_bfs_check", "state_space_size"], 512))
    add("adaptive_topology", "scale exact n4 bits", _set_path(asc + ["exact_n4_bfs_check", "state_space_bits"], 9))
    add("adaptive_topology", "scale exact n4 matches", _set_path(asc + ["exact_n4_bfs_check", "matches"], False))
    add("adaptive_topology", "scale exact n5 min", _set_path(asc + ["exact_n5_bfs_check", "min_events"], 7))
    add("adaptive_topology", "scale exact n5 matches", _set_path(asc + ["exact_n5_bfs_check", "matches"], False))
    add("adaptive_topology", "scale confirmations", _set_path(asc + ["exact_bfs_confirmations"], []))
    add("adaptive_topology", "site layout size", _set_path(ap + ["site_layout", "state_space_size"], 512))
    add("adaptive_topology", "site layout bits", _set_path(ap + ["site_layout", "state_space_bits"], 9))
    add("adaptive_topology", "site layout total", _set_path(ap + ["site_layout", "total_sites"], 9))
    add("adaptive_topology", "site layout nodes", _set_path(ap + ["site_layout", "node_sites"], []))
    add("adaptive_topology", "site layout edge 23", _set_path(ap + ["site_layout", "edge_register_sites", "23"], 8))
    add("adaptive_topology", "initial state", _set_path(ap + ["initial", "state"], [0] * 10))
    add("adaptive_topology", "initial nodes", _set_path(ap + ["initial", "active_nodes"], []))
    add("adaptive_topology", "initial goal", _set_path(ap + ["initial", "goal"], True))
    add("adaptive_topology", "initial connected", _set_path(ap + ["initial", "connected"], True))
    add("adaptive_topology", "top n", _set_path(ap + ["n"], 5))
    add("adaptive_topology", "top rule summary", _set_path(ap + ["rule_summary"], "wrong"))
    add("adaptive_topology", "top goal", _set_path(ap + ["goal"], "wrong"))
    add("adaptive_topology", "top study", _set_path(ap + ["study"], "wrong"))
    add("adaptive_topology", "top scope", _set_path(ap + ["scope"], ""))
    add("adaptive_topology", "counterexamples empty", _set_path(ap + ["counterexamples"], []))
    add("adaptive_topology", "counterexample name", _set_path(ap + ["counterexamples", 0, "name"], "wrong"))
    add("adaptive_topology", "counterexample evidence", _set_path(ap + ["counterexamples", 0, "evidence"], ""))
    add("adaptive_topology", "connectivity counterexample evidence", _set_path(ap + ["counterexamples", 3, "evidence"], "all nodes active and connected"))
    add("adaptive_topology", "delete intact optimal key", _del_path(ap + ["intact", "optimal"]))
    add("adaptive_topology", "delete site layout key", _del_path(ap + ["site_layout", "state_space_size"]))

    # Adaptive cross-family and summary invariants.
    cfc = ["cross_family", "family_C_adaptive_topology_network"]
    add("adaptive_topology", "cross C rule family", _set_path(cfc + ["rule_family"], "wrong"))
    add("adaptive_topology", "cross C goal", _set_path(cfc + ["goal"], "wrong"))
    add("adaptive_topology", "cross C classification", _set_path(cfc + ["mechanism_classification"], "wrong"))
    add("adaptive_topology", "cross C independent", _set_path(cfc + ["independent_organizational_mechanism"], False))
    add("adaptive_topology", "cross C isomorphic", _set_path(cfc + ["isomorphic_to_site_color_baselines"], True))
    add("adaptive_topology", "cross C distinctness", _set_path(cfc + ["distinctness_evidence"], ""))
    add("adaptive_topology", "cross C n4 min", _set_path(cfc + ["n4_intact_min_events"], 5))
    add("adaptive_topology", "cross C n4 witness", _set_path(cfc + ["n4_intact_witness"], []))
    add("adaptive_topology", "cross C path witness", _set_path(cfc + ["n4_path_witness"], []))
    add("adaptive_topology", "cross C path cost", _set_path(cfc + ["n4_path_witness_cost"], 5))
    add("adaptive_topology", "cross C prevented", _set_path(cfc + ["n4_prevented_reachable"], True))
    add("adaptive_topology", "cross C removed total", _set_path(cfc + ["n4_removed_total_min"], 7))
    add("adaptive_topology", "cross C removed post initial", _set_path(cfc + ["n4_removed_post_equals_initial"], False))
    add("adaptive_topology", "cross C retained post", _set_path(cfc + ["n4_equal_cost_retained_post_goal_min"], 4))
    add("adaptive_topology", "cross C retained edges", _set_path(cfc + ["n4_equal_cost_retained_post_active_edges"], []))
    add("adaptive_topology", "cross C retained nodes", _set_path(cfc + ["n4_equal_cost_retained_post_active_nodes"], []))
    add("adaptive_topology", "cross C removed post goal", _set_path(cfc + ["n4_equal_cost_removed_post_goal_min"], 5))
    add("adaptive_topology", "cross C retained total", _set_path(cfc + ["n4_equal_cost_retained_total_min"], 6))
    add("adaptive_topology", "cross C removed total2", _set_path(cfc + ["n4_equal_cost_removed_total_min"], 7))
    add("adaptive_topology", "cross C matched", _set_path(cfc + ["n4_equal_cost_matched_budget"], 6))
    add("adaptive_topology", "cross C retained success", _set_path(cfc + ["n4_matched_budget_retained_success"], False))
    add("adaptive_topology", "cross C removed success", _set_path(cfc + ["n4_matched_budget_removed_success"], True))
    add("adaptive_topology", "cross C noop total", _set_path(cfc + ["n4_noop_total_min"], 7))
    add("adaptive_topology", "cross C noop equals", _set_path(cfc + ["n4_noop_equals_removed_total"], False))
    add("adaptive_topology", "cross C no activation", _set_path(cfc + ["no_activation_before_edge_formation"], False))
    add("adaptive_topology", "cross C each edge", _set_path(cfc + ["each_new_persistent_edge_enables_activation"], False))
    add("adaptive_topology", "cross C bond disabled", _set_path(cfc + ["bond_disabled_goal_reachable"], True))
    add("adaptive_topology", "cross C activate disabled", _set_path(cfc + ["activate_disabled_goal_reachable"], True))
    add("adaptive_topology", "cross C scale formula", _set_path(cfc + ["scale_formula"], "n"))
    add("adaptive_topology", "cross C scale principle", _set_path(cfc + ["scale_principle"], "wrong"))
    add("adaptive_topology", "cross C scale checks", _set_path(cfc + ["scale_checks"], 3))
    add("adaptive_topology", "cross C scale optimal", _set_path(cfc + ["scale_all_optimal"], False))
    add("adaptive_topology", "cross C scale nvalues", _set_path(cfc + ["scale_n_values"], [4, 5, 6]))
    add("adaptive_topology", "cross C exact n4 min", _set_path(cfc + ["exact_n4_bfs_min_events"], 7))
    add("adaptive_topology", "cross C exact n4 matches", _set_path(cfc + ["exact_n4_bfs_matches"], False))
    add("adaptive_topology", "cross C state size", _set_path(cfc + ["state_space_size_n4"], 512))
    add("adaptive_topology", "cross C site layout", _set_path(cfc + ["site_layout", "total_sites"], 9))
    sa = ["summary", "adaptive_topology_organization"]
    add("adaptive_topology", "summary ada min", _set_results(sa + ["intact_min_events"], 5))
    add("adaptive_topology", "summary ada witness", _set_results(sa + ["intact_witness"], []))
    add("adaptive_topology", "summary ada path cost", _set_results(sa + ["path_witness_cost"], 5))
    add("adaptive_topology", "summary ada prevented", _set_results(sa + ["prevented_reachable"], True))
    add("adaptive_topology", "summary ada removed total", _set_results(sa + ["removed_total_min"], 7))
    add("adaptive_topology", "summary ada ecc retained post", _set_results(sa + ["equal_cost_control", "retained_post_goal_min"], 4))
    add("adaptive_topology", "summary ada ecc removed post", _set_results(sa + ["equal_cost_control", "removed_post_goal_min"], 5))
    add("adaptive_topology", "summary ada ecc matched", _set_results(sa + ["equal_cost_control", "matched_equal_prefix_budget"], 6))
    add("adaptive_topology", "summary ada ecc retained success", _set_results(sa + ["equal_cost_control", "retained_goal_success_at_matched_budget"], False))
    add("adaptive_topology", "summary ada ecc removed success", _set_results(sa + ["equal_cost_control", "removed_goal_success_at_matched_budget"], True))
    add("adaptive_topology", "summary ada ecc noop", _set_results(sa + ["equal_cost_control", "noop_total_min"], 7))
    add("adaptive_topology", "summary ada causal nobond", _set_results(sa + ["causal_accessibility", "states_reachable_without_any_bond_event"], 1))
    add("adaptive_topology", "summary ada causal no activation", _set_results(sa + ["causal_accessibility", "no_activation_before_edge_formation"], False))
    add("adaptive_topology", "summary ada scale checks", _set_results(sa + ["scale", "checks_total"], 3))
    add("adaptive_topology", "summary ada scale nvalues", _set_results(sa + ["scale", "n_values"], [4, 5, 6]))
    add("adaptive_topology", "summary ada scale exact n5", _set_results(sa + ["scale", "exact_n5_bfs_min_events"], 7))
    add("adaptive_topology", "summary ada scale principle", _set_results(sa + ["scale", "principle"], ""))
    add("adaptive_topology", "summary ada rule variant", _set_results(sa + ["rule_variants", "bond_disabled", "states_explored"], 1))
    add("adaptive_topology", "summary ada counterexamples", _set_results(sa + ["counterexample_names"], []))
    add("adaptive_topology", "summary ada delete key", _del_results(sa + ["path_witness"]))
    add("adaptive_topology", "summary cross fc invariant", _set_results(["summary", "cross_family", "family_C_invariants", "n4_intact_min_events"], 5))
    add("adaptive_topology", "summary cross fc scale", _set_results(["summary", "cross_family", "family_C_invariants", "scale_checks"], 3))
    add("adaptive_topology", "summary cross fc formula", _set_results(["summary", "cross_family", "family_C_invariants", "scale_formula"], "n"))
    add("adaptive_topology", "summary cross fc state size", _set_results(["summary", "cross_family", "family_C_invariants", "state_space_size_n4"], 512))
    add("adaptive_topology", "summary cross fc no activation", _set_results(["summary", "cross_family", "family_C_invariants", "no_activation_before_edge_formation"], False))

    # --- Recovery boundary probes ---
    def add_rec(cat, desc, path, value):
        add(cat, desc, _set_path(path, value))

    grec = gp + ["path", "all_reachable_goal_damage_recovery"]
    add_rec("recovery_boundary", "gen path total", grec + ["total_cases"], 136)
    add_rec("recovery_boundary", "gen path cost1", grec + ["cost1_cases"], 116)
    add_rec("recovery_boundary", "gen path gt1", grec + ["more_than_1_cases"], 1)
    add_rec("recovery_boundary", "gen path max", grec + ["max_repair_cost"], 2)
    add_rec("recovery_boundary", "gen path reachable goals", grec + ["reachable_goal_states"], 24)
    add_rec("recovery_boundary", "gen path full goals", grec + ["full_state_space_goal_states"], 31)
    add_rec("recovery_boundary", "gen path reachable states", grec + ["reachable_states_from_initial"], 982)
    add_rec("recovery_boundary", "gen path unrecoverable", grec + ["unrecoverable_cases"], 1)
    add_rec("recovery_boundary", "gen path all1", grec + ["all_recover_in_1"], False)
    add_rec("recovery_boundary", "gen path alphabet", grec + ["alphabet_size"], 3)
    add_rec("recovery_boundary", "gen path active vals", grec + ["active_structure_values"], [2])
    add_rec("recovery_boundary", "gen path example limit", grec + ["example_limit"], 4)
    add_rec("recovery_boundary", "gen path examples", grec + ["example_gt1_witnesses"], [{}])
    add_rec("recovery_boundary", "gen path definition", grec + ["definition"], "")
    add_rec("recovery_boundary", "gen path lesson", grec + ["lesson"], "")
    add_rec("recovery_boundary", "gen star total", gp + ["star", "all_reachable_goal_damage_recovery", "total_cases"], 1)
    add_rec("recovery_boundary", "gen star all1", gp + ["star", "all_reachable_goal_damage_recovery", "all_recover_in_1"], True)
    add_rec("recovery_boundary", "gen star lesson", gp + ["star", "all_reachable_goal_damage_recovery", "lesson"], "")
    add_rec("recovery_boundary", "gen cycle total", gp + ["cycle", "all_reachable_goal_damage_recovery", "total_cases"], 239)
    add_rec("recovery_boundary", "gen grid total", gp + ["grid2x3", "all_reachable_goal_damage_recovery", "total_cases"], 293)
    add_rec("recovery_boundary", "gen witness cost", gp + ["path", "witness_final_state_recovery", 0, "min_repair_events"], 2)
    add_rec("recovery_boundary", "gen witness list", gp + ["path", "witness_final_state_recovery"], [])
    add_rec("recovery_boundary", "gen witness all flag", gp + ["path", "witness_all_single_site_recoverable"], False)
    add_rec("recovery_boundary", "gen witness max", gp + ["path", "witness_max_repair_cost"], 2)
    add_rec("recovery_boundary", "gen old recovery alias", gp + ["path", "recovery"], [])
    add_rec("recovery_boundary", "gen old all alias", gp + ["path", "all_single_site_recoverable"], False)
    add_rec("recovery_boundary", "gen old max alias", gp + ["path", "max_repair_cost"], 2)
    add("recovery_boundary", "gen delete witness field", _del_path(gp + ["path", "witness_final_state_recovery"]))
    crec = cp + ["path", "all_reachable_goal_damage_recovery"]
    add_rec("recovery_boundary", "con path total", crec + ["total_cases"], 559)
    add_rec("recovery_boundary", "con path cost1", crec + ["cost1_cases"], 386)
    add_rec("recovery_boundary", "con path gt1", crec + ["more_than_1_cases"], 52)
    add_rec("recovery_boundary", "con path max", crec + ["max_repair_cost"], 2)
    add_rec("recovery_boundary", "con path reachable goals", crec + ["reachable_goal_states"], 104)
    add_rec("recovery_boundary", "con path full goals", crec + ["full_state_space_goal_states"], 214)
    add_rec("recovery_boundary", "con path reachable states", crec + ["reachable_states_from_initial"], 986)
    add_rec("recovery_boundary", "con path unrecoverable", crec + ["unrecoverable_cases"], 1)
    add_rec("recovery_boundary", "con path all1", crec + ["all_recover_in_1"], True)
    add_rec("recovery_boundary", "con path alphabet", crec + ["alphabet_size"], 4)
    add_rec("recovery_boundary", "con path active vals", crec + ["active_structure_values"], [3])
    add_rec("recovery_boundary", "con path example limit", crec + ["example_limit"], 4)
    add_rec("recovery_boundary", "con path examples empty", crec + ["example_gt1_witnesses"], [])
    add_rec("recovery_boundary", "con path example goal", crec + ["example_gt1_witnesses", 0, "goal_state"], [0, 0, 0, 0, 0, 0])
    add_rec("recovery_boundary", "con path example damaged", crec + ["example_gt1_witnesses", 0, "damaged_state"], [3, 4, 3, 3, 4, 0])
    add_rec("recovery_boundary", "con path example min", crec + ["example_gt1_witnesses", 0, "min_repair_events"], 2)
    add_rec("recovery_boundary", "con path example witness", crec + ["example_gt1_witnesses", 0, "repair_witness"], [])
    add_rec("recovery_boundary", "con path example witness reaches", crec + ["example_gt1_witnesses", 0, "repair_witness_reaches_goal"], False)
    add_rec("recovery_boundary", "con path definition", crec + ["definition"], "")
    add_rec("recovery_boundary", "con path lesson", crec + ["lesson"], "")
    add_rec("recovery_boundary", "con cycle total", cp + ["cycle", "all_reachable_goal_damage_recovery", "total_cases"], 609)
    add_rec("recovery_boundary", "con cycle gt1", cp + ["cycle", "all_reachable_goal_damage_recovery", "more_than_1_cases"], 33)
    add_rec("recovery_boundary", "con star total", cp + ["star", "all_reachable_goal_damage_recovery", "total_cases"], 609)
    add_rec("recovery_boundary", "con star gt1", cp + ["star", "all_reachable_goal_damage_recovery", "more_than_1_cases"], 113)
    add_rec("recovery_boundary", "con grid total", cp + ["grid2x3", "all_reachable_goal_damage_recovery", "total_cases"], 659)
    add_rec("recovery_boundary", "con grid gt1", cp + ["grid2x3", "all_reachable_goal_damage_recovery", "more_than_1_cases"], 19)
    add_rec("recovery_boundary", "con witness cost", cp + ["path", "witness_final_state_recovery", 1, "min_repair_events"], 2)
    add_rec("recovery_boundary", "con witness list", cp + ["path", "witness_final_state_recovery"], [])
    add_rec("recovery_boundary", "con witness all flag", cp + ["path", "witness_all_single_site_recoverable"], False)
    add_rec("recovery_boundary", "con witness max", cp + ["path", "witness_max_repair_cost"], 2)
    add_rec("recovery_boundary", "con old recovery alias", cp + ["path", "recovery"], [])
    add_rec("recovery_boundary", "con old all alias", cp + ["path", "all_single_site_recoverable"], False)
    add("recovery_boundary", "con delete witness field", _del_path(cp + ["path", "witness_final_state_recovery"]))
    add_rec("recovery_boundary", "cross A selected note", ["cross_family", "family_A_role_catalyzed_generations", "selected_witness_final_state_recovery", "qualified_note"], "")
    add_rec("recovery_boundary", "cross A selected note unqualified", ["cross_family", "family_A_role_catalyzed_generations", "selected_witness_final_state_recovery", "qualified_note"], "all goal states recover in 1")
    add_rec("recovery_boundary", "cross A selected all", ["cross_family", "family_A_role_catalyzed_generations", "selected_witness_final_state_recovery", "witness_all_single_site_recoverable"], False)
    add_rec("recovery_boundary", "cross A selected max", ["cross_family", "family_A_role_catalyzed_generations", "selected_witness_final_state_recovery", "witness_max_repair_cost"], 2)
    add_rec("recovery_boundary", "cross B selected note", ["cross_family", "family_B_resource_condensation", "selected_witness_final_state_recovery", "qualified_note"], "")
    add_rec("recovery_boundary", "cross B selected note unqualified", ["cross_family", "family_B_resource_condensation", "selected_witness_final_state_recovery", "qualified_note"], "all goal states recover in 1")
    add_rec("recovery_boundary", "cross B selected all", ["cross_family", "family_B_resource_condensation", "selected_witness_final_state_recovery", "witness_all_single_site_recoverable"], False)
    add_rec("recovery_boundary", "cross B selected max", ["cross_family", "family_B_resource_condensation", "selected_witness_final_state_recovery", "witness_max_repair_cost"], 2)
    add_rec("recovery_boundary", "cross A recovery total", ["cross_family", "family_A_role_catalyzed_generations", "all_reachable_goal_damage_recovery_by_graph", "path", "total_cases"], 136)
    add_rec("recovery_boundary", "cross A recovery cost1", ["cross_family", "family_A_role_catalyzed_generations", "all_reachable_goal_damage_recovery_by_graph", "path", "cost1_cases"], 116)
    add_rec("recovery_boundary", "cross A recovery lesson", ["cross_family", "family_A_role_catalyzed_generations", "all_reachable_goal_damage_recovery_by_graph", "path", "lesson"], "")
    add_rec("recovery_boundary", "cross B recovery total", ["cross_family", "family_B_resource_condensation", "all_reachable_goal_damage_recovery_by_graph", "path", "total_cases"], 559)
    add_rec("recovery_boundary", "cross B recovery gt1", ["cross_family", "family_B_resource_condensation", "all_reachable_goal_damage_recovery_by_graph", "path", "more_than_1_cases"], 52)
    add_rec("recovery_boundary", "cross B recovery example min", ["cross_family", "family_B_resource_condensation", "all_reachable_goal_damage_recovery_by_graph", "path", "example_gt1_witnesses", 0, "min_repair_events"], 2)
    add_rec("recovery_boundary", "cross B recovery example witness", ["cross_family", "family_B_resource_condensation", "all_reachable_goal_damage_recovery_by_graph", "path", "example_gt1_witnesses", 0, "repair_witness"], [])
    add_rec("recovery_boundary", "cross B recovery lesson", ["cross_family", "family_B_resource_condensation", "all_reachable_goal_damage_recovery_by_graph", "path", "lesson"], "")
    add("recovery_boundary", "cross delete recovery key", _del_path(["cross_family", "family_B_resource_condensation", "all_reachable_goal_damage_recovery_by_graph", "star", "total_cases"]))
    sr = ["summary", "generational_organization", "by_graph", "path", "all_reachable_goal_damage_recovery"]
    add("recovery_boundary", "summary gen path total", _set_results(sr + ["total_cases"], 136))
    add("recovery_boundary", "summary gen path cost1", _set_results(sr + ["cost1_cases"], 116))
    add("recovery_boundary", "summary gen path gt1", _set_results(sr + ["more_than_1_cases"], 1))
    add("recovery_boundary", "summary gen path max", _set_results(sr + ["max_repair_cost"], 2))
    add("recovery_boundary", "summary gen path all1", _set_results(sr + ["all_recover_in_1"], False))
    add("recovery_boundary", "summary gen witness all", _set_results(["summary", "generational_organization", "by_graph", "path", "witness_all_single_site_recoverable"], False))
    add("recovery_boundary", "summary gen witness max", _set_results(["summary", "generational_organization", "by_graph", "path", "witness_max_repair_cost"], 2))
    add("recovery_boundary", "summary gen witness list", _set_results(["summary", "generational_organization", "by_graph", "path", "witness_final_state_recovery"], []))
    scr = ["summary", "resource_condensation", "by_graph", "path", "all_reachable_goal_damage_recovery"]
    add("recovery_boundary", "summary con path total", _set_results(scr + ["total_cases"], 559))
    add("recovery_boundary", "summary con path cost1", _set_results(scr + ["cost1_cases"], 386))
    add("recovery_boundary", "summary con path gt1", _set_results(scr + ["more_than_1_cases"], 52))
    add("recovery_boundary", "summary con path max", _set_results(scr + ["max_repair_cost"], 2))
    add("recovery_boundary", "summary con path all1", _set_results(scr + ["all_recover_in_1"], True))
    add("recovery_boundary", "summary con witness all", _set_results(["summary", "resource_condensation", "by_graph", "path", "witness_all_single_site_recoverable"], False))
    add("recovery_boundary", "summary con witness max", _set_results(["summary", "resource_condensation", "by_graph", "path", "witness_max_repair_cost"], 2))
    srb = ["summary", "cross_family", "recovery_boundary"]
    add("recovery_boundary", "summary rb A path total", _set_results(srb + ["family_A_path6", "total_cases"], 136))
    add("recovery_boundary", "summary rb B path total", _set_results(srb + ["family_B_path6", "total_cases"], 559))
    add("recovery_boundary", "summary rb B path lesson", _set_results(srb + ["family_B_path6", "lesson"], ""))
    add("recovery_boundary", "summary rb A all path total", _set_results(srb + ["family_A_all_graphs", "path", "total_cases"], 136))
    add("recovery_boundary", "summary rb B all path gt1", _set_results(srb + ["family_B_all_graphs", "path", "more_than_1_cases"], 52))
    add("recovery_boundary", "summary rb B all star total", _set_results(srb + ["family_B_all_graphs", "star", "total_cases"], 609))
    add("recovery_boundary", "summary rb delete key", _del_results(srb + ["family_A_all_graphs", "path"]))

    # --- Condensation delayed-projection probes ---
    pr = ["cross_family", "condensation_cost_model_boundary"]
    add("condensation_projection", "classification", _set_path(pr + ["classification"], "independent_mechanism"))
    add("condensation_projection", "independent flag", _set_path(pr + ["independent_organizational_mechanism"], True))
    add("condensation_projection", "claim empty", _set_path(pr + ["claim"], ""))
    add("condensation_projection", "claim missing non-independent", _set_path(pr + ["claim"], "projection shares profiles"))
    add("condensation_projection", "claim missing double", _set_path(pr + ["claim"], "not independent evidence; one additional event"))
    add("condensation_projection", "evidence empty", _set_path(pr + ["evidence_note"], ""))
    add("condensation_projection", "evidence missing catalyze", _set_path(pr + ["evidence_note"], "cost-model boundary classification"))
    add("condensation_projection", "goal cost gen", _set_path(pr + ["goal_cost_comparison", "generational_count_only_goal_min_events"], 6))
    add("condensation_projection", "goal cost con", _set_path(pr + ["goal_cost_comparison", "condensation_goal_min_events"], 5))
    add("condensation_projection", "goal extra", _set_path(pr + ["goal_cost_comparison", "extra_events"], 2))
    add("condensation_projection", "goal note empty", _set_path(pr + ["goal_cost_comparison", "note"], ""))
    add("condensation_projection", "goal note missing count", _set_path(pr + ["goal_cost_comparison", "note"], "not the stronger alternating-chain goal"))
    add("condensation_projection", "goal note missing chain", _set_path(pr + ["goal_cost_comparison", "note"], "count-only generational predicate"))
    add("condensation_projection", "extra cost", _set_path(pr + ["extra_cost_per_organized_projection"], 2))
    add("condensation_projection", "all projected equality", _set_path(pr + ["all_graphs_projected_transition_relation_equals_generational_no_catalyze"], False))
    add("condensation_projection", "all nonempty extra", _set_path(pr + ["all_graphs_nonempty_profiles_extra_one_event"], False))
    add("condensation_projection", "map VAC label", _set_path(pr + ["projection_map", "VAC", "label"], "vacuum"))
    add("condensation_projection", "map RAW label", _set_path(pr + ["projection_map", "RAW", "label"], "rawx"))
    add("condensation_projection", "map DOUBLE gen", _set_path(pr + ["projection_map", "DOUBLE", "generational_value"], 1))
    add("condensation_projection", "map CAT cond", _set_path(pr + ["projection_map", "CAT", "condensation_value"], 4))
    add("condensation_projection", "map ROLE gen", _set_path(pr + ["projection_map", "ROLE", "generational_value"], 4))
    add("condensation_projection", "numeric map 2", _set_path(pr + ["projection_map", "numeric_mapping", "2"], 2))
    add("condensation_projection", "numeric map 3", _set_path(pr + ["projection_map", "numeric_mapping", "3"], 3))
    add("condensation_projection", "delete map key", _del_path(pr + ["projection_map", "DOUBLE"]))
    for graph in GRAPHS:
        base = pr + ["per_graph", graph]
        add("condensation_projection", f"{graph} gen reachable", _set_path(base + ["generational_reachable_states"], 1))
        add("condensation_projection", f"{graph} gen nocat reachable", _set_path(base + ["generational_no_catalyze_reachable_states"], 1))
        add("condensation_projection", f"{graph} con reachable", _set_path(base + ["condensation_reachable_states"], 1))
        add("condensation_projection", f"{graph} projected reachable", _set_path(base + ["projected_condensation_reachable_states"], 1))
        add("condensation_projection", f"{graph} states equal", _set_path(base + ["projected_states_equal_generational"], False))
        add("condensation_projection", f"{graph} states equal nocat", _set_path(base + ["projected_states_equal_generational_no_catalyze"], False))
        add("condensation_projection", f"{graph} gen edges", _set_path(base + ["generational_transition_edges"], 1))
        add("condensation_projection", f"{graph} genc edges", _set_path(base + ["generational_no_catalyze_transition_edges"], 1))
        add("condensation_projection", f"{graph} con edges", _set_path(base + ["projected_condensation_transition_edges"], 1))
        add("condensation_projection", f"{graph} proj eq nocat", _set_path(base + ["projected_transition_relation_equals_generational_no_catalyze"], False))
        add("condensation_projection", f"{graph} proj eq full", _set_path(base + ["projected_transition_relation_equals_generational_full"], True))
        add("condensation_projection", f"{graph} extra catalyze", _set_path(base + ["generational_full_extra_catalyze_transitions"], 1))
        add("condensation_projection", f"{graph} hidden con", _set_path(base + ["hidden_projected_unchanged_condensation_transitions"], 1))
        add("condensation_projection", f"{graph} hidden gen", _set_path(base + ["hidden_unchanged_generational_transitions"], 1))
        add("condensation_projection", f"{graph} hidden genc", _set_path(base + ["hidden_unchanged_generational_no_catalyze_transitions"], 1))
        add("condensation_projection", f"{graph} profiles total", _set_path(base + ["organization_profiles_total"], 27))
        add("condensation_projection", f"{graph} profiles nonempty", _set_path(base + ["organization_profiles_nonempty"], 26))
        add("condensation_projection", f"{graph} extra values", _set_path(base + ["organization_profile_extra_cost_values"], [2]))
        add("condensation_projection", f"{graph} all extra one", _set_path(base + ["all_nonempty_profiles_extra_one_event"], False))
        add("condensation_projection", f"{graph} min gen goal", _set_path(base + ["min_generational_count_only_goal_min_events"], 6))
        add("condensation_projection", f"{graph} min con goal", _set_path(base + ["min_condensation_goal_min_events"], 5))
        add("condensation_projection", f"{graph} goal extra", _set_path(base + ["goal_extra_cost_events"], 2))
        add("condensation_projection", f"{graph} rows empty", _set_path(base + ["organization_profile_rows"], []))
        add("condensation_projection", f"{graph} row extra", _set_path(base + ["organization_profile_rows", 1, "extra_events"], 2))
        add("condensation_projection", f"{graph} row gen min", _set_path(base + ["organization_profile_rows", 1, "generational_min_events"], 99))
        add("condensation_projection", f"{graph} row con min", _set_path(base + ["organization_profile_rows", 1, "condensation_min_events"], 99))
        add("condensation_projection", f"{graph} row role", _set_path(base + ["organization_profile_rows", 1, "role_count"], 99))
        add("condensation_projection", f"{graph} row scaffold", _set_path(base + ["organization_profile_rows", 1, "scaffold_or_catalyst_count"], 99))
    add("condensation_projection", "delete per_graph key", _del_path(pr + ["per_graph", "path", "goal_extra_cost_events"]))
    add("condensation_projection", "summary classification", _set_results(["summary", "cross_family", "condensation_cost_model_boundary", "classification"], "independent"))
    add("condensation_projection", "summary independent", _set_results(["summary", "cross_family", "condensation_cost_model_boundary", "independent_organizational_mechanism"], True))
    add("condensation_projection", "summary projected eq", _set_results(["summary", "cross_family", "condensation_cost_model_boundary", "all_graphs_projected_transition_relation_equals_generational_no_catalyze"], False))
    add("condensation_projection", "summary nonempty extra", _set_results(["summary", "cross_family", "condensation_cost_model_boundary", "all_graphs_nonempty_profiles_extra_one_event"], False))
    add("condensation_projection", "summary extra cost", _set_results(["summary", "cross_family", "condensation_cost_model_boundary", "extra_cost_per_organized_projection"], 2))
    add("condensation_projection", "shared principles missing non-independent", _mutate_shared_principles("NOT an independent organizational mechanism", "an independent organizational mechanism"))
    add("condensation_projection", "shared principles missing selected qualification", _mutate_shared_principles("must NOT be generalized", "may be generalized"))
    add("condensation_projection", "shared principles missing all-reachable", _mutate_shared_principles("all-reachable", "some"))
    add("condensation_projection", "shared principles empty", _set_path(["cross_family", "shared_principles"], []))
    add("condensation_projection", "shared principles short", _set_path(["cross_family", "shared_principles"], ["one"]))
    add("condensation_projection", "cross counterexample name", _set_path(["cross_family", "counterexamples", 0, "name"], "wrong"))
    add("condensation_projection", "cross counterexample evidence", _set_path(["cross_family", "counterexamples", 0, "evidence"], ""))
    add("condensation_projection", "cross counterexamples empty", _set_path(["cross_family", "counterexamples"], []))
    add("condensation_projection", "cross tension empty", _set_path(["cross_family", "tensions_resolved_scoped", "universal_necessity"], ""))
    add("condensation_projection", "cross scope empty", _set_path(["cross_family", "scope"], ""))

    # --- Lean theorem list and source contract probes ---
    add("lean_theorems", "lean list empty", _set_results(["summary", "lean_theorems"], []))
    add("lean_theorems", "lean list unknown", _set_results(["summary", "lean_theorems"], ["bogus_theorem"]))
    add("lean_theorems", "lean list reversed", _set_results(["summary", "lean_theorems"], list(reversed(LEAN_THEOREMS))))
    add("lean_theorems", "lean list duplicate", _set_results(["summary", "lean_theorems"], ["first_writer_necessity", "first_writer_necessity"]))
    add("lean_theorems", "lean list wrong fourth", _set_results(["summary", "lean_theorems"], ["first_writer_necessity", "autonomous_accumulation_lower_bound", "combined_structure_growth_lower_bound", "adaptive_topology_spanning_lower_bound"]))
    add("lean_theorems", "lean list extra unknown", _set_results(["summary", "lean_theorems"], LEAN_THEOREMS + ["bogus_theorem"]))
    add("lean_theorems", "lean list missing middle", _set_results(["summary", "lean_theorems"], ["first_writer_necessity", "combined_structure_growth_lower_bound"]))
    add("lean_theorems", "lean list nonstring", _set_results(["summary", "lean_theorems"], [1, 2, 3]))
    add("lean_theorems", "delete lean list", _del_results(["summary", "lean_theorems"]))

    # --- Auditor rework 2: new raw keys / old aliases ---
    add("auditor_rework2", "adaptive old recovery alias", _set_path(ap + ["intact", "recovery"], []))
    add("auditor_rework2", "adaptive missing n key", _del_path(ap + ["n"]))
    add("auditor_rework2", "adaptive missing scale key", _del_path(ap + ["scale", "checks_total"]))
    add("auditor_rework2", "adaptive missing equal cost key", _del_path(ap + ["equal_cost_control", "retained_total_min"]))
    add("auditor_rework2", "cross missing FC key", _del_path(["cross_family", "family_C_adaptive_topology_network", "n4_intact_min_events"]))
    add("auditor_rework2", "cross missing projection key", _del_path(["cross_family", "condensation_cost_model_boundary", "classification"]))
    add("auditor_rework2", "cross missing counterexamples", _del_path(["cross_family", "counterexamples"]))
    add("auditor_rework2", "gen missing witness key", _del_path(gp + ["path", "witness_all_single_site_recoverable"]))
    add("auditor_rework2", "gen missing all-reachable key", _del_path(gp + ["path", "all_reachable_goal_damage_recovery", "total_cases"]))
    add("auditor_rework2", "con missing all-reachable key", _del_path(cp + ["path", "all_reachable_goal_damage_recovery", "total_cases"]))
    add("auditor_rework2", "summary missing ada key", _del_results(["summary", "adaptive_topology_organization", "n"]))
    add("auditor_rework2", "summary missing recovery key", _del_results(["summary", "cross_family", "recovery_boundary", "family_B_all_graphs"]))
    add("auditor_rework2", "summary missing projection key", _del_results(["summary", "cross_family", "condensation_cost_model_boundary", "classification"]))
    add("auditor_rework2", "raw schema", lambda r, res: r.__setitem__("schema", "wrong_schema"))
    add("auditor_rework2", "raw adaptive schema key", _set_path(ap + ["schema"], "x"))
    add("auditor_rework2", "cross A recovery old alias", _set_path(["cross_family", "family_A_role_catalyzed_generations", "all_reachable_goal_damage_recovery_by_graph", "path", "alphabet_size"], 4))
    add("auditor_rework2", "cross B recovery old alias", _set_path(["cross_family", "family_B_resource_condensation", "all_reachable_goal_damage_recovery_by_graph", "path", "alphabet_size"], 5))
    add("auditor_rework2", "old by_graph recovery alias", _set_path(gp + ["path", "all_single_site_recoverable"], False))
    add("auditor_rework2", "summary ada wrong min", _set_results(["summary", "adaptive_topology_organization", "intact_min_events"], 5))
    add("auditor_rework2", "summary cross wrong min", _set_results(["summary", "cross_family", "family_C_invariants", "n4_intact_min_events"], 5))
    return muts


def tamper_test(
    raw: Dict[str, Any], results: Dict[str, Any], data_dir: Path = DATA
) -> Tuple[int, List[str], List[str]]:
    probes = 0
    cats: set = set()
    failures: List[str] = []
    for cat, desc, fn, use_hash in _mutations():
        r = copy.deepcopy(raw)
        res = copy.deepcopy(results)
        fn(r, res)
        probes += 1
        cats.add(cat)
        # Raw/summary mutations must be caught semantically (not by hash alone).
        if not validate(r, res, data_dir, hash_check=use_hash):
            failures.append(f"{cat}: {desc}")
    return probes, sorted(cats), failures


def lean_recorded_discrepancies(results: Dict[str, Any]) -> List[str]:
    """Report (without failing validation) Lean theorems missing from results metadata."""
    summary = results.get("summary")
    if not isinstance(summary, dict):
        return ["results.summary missing"]
    recorded = summary.get("lean_theorems")
    if not isinstance(recorded, list):
        return ["results.summary.lean_theorems missing or not a list"]
    missing = [t for t in LEAN_THEOREMS if t not in recorded]
    extra = [t for t in recorded if t not in LEAN_THEOREMS]
    out: List[str] = []
    if missing:
        out.append("results.summary.lean_theorems omits declared theorems: " + ", ".join(missing))
    if extra:
        out.append("results.summary.lean_theorems has undeclared entries: " + ", ".join(map(str, extra)))
    return out


def main() -> int:
    raw_path = DATA / "raw.json"
    res_path = DATA / "results.json"
    if not raw_path.exists() or not res_path.exists():
        print(
            json.dumps(
                {
                    "status": "FAIL",
                    "errors": ["missing data files"],
                    "tamper_probes": 0,
                    "tamper_categories": [],
                },
                indent=2,
                sort_keys=True,
            )
        )
        return 1
    raw = json.loads(raw_path.read_text())
    results = json.loads(res_path.read_text())
    errors = validate(raw, results, DATA, hash_check=True)
    probes, cats, failures = tamper_test(raw, results, DATA)
    lean_facts = lean_source_facts()
    report = {
        "status": "PASS" if (not errors and not failures) else "FAIL",
        "checks": [
            "raw_schema",
            "generational_independent_bfs_topology_repair",
            "generational_rule_representation_scale",
            "star_role_scaffold_adjacency_witness_recomputed",
            "grid_no_catalyze_control_recomputed",
            "equal_cost_controls_recomputed",
            "all_reachable_recovery_boundaries_recomputed",
            "condensation_independent_bfs_topology_repair",
            "condensation_rule_scale",
            "condensation_organize_raw_recomputed",
            "condensation_delayed_projection_recomputed",
            "adaptive_topology_bfs_controls_recomputed",
            "adaptive_rule_variants_and_scale_recomputed",
            "adaptive_cross_family_invariants_recomputed",
            "shared_principle_qualifications_checked",
            "cross_family_direct_keys_and_equal_cost",
            "results_summary_consistency",
            "lean_source_five_theorems_checked",
            "raw_hash_exact_new_raw",
        ],
        "errors": errors,
        "lean_source_declared_theorems": lean_facts["declared"],
        "lean_source_forbidden_tokens": lean_facts["forbidden"],
        "lean_recorded_theorems": results.get("summary", {}).get("lean_theorems"),
        "lean_recorded_discrepancies": lean_recorded_discrepancies(results),
        "tamper_probes": probes,
        "tamper_categories": cats,
        "tamper_failures": failures,
        "tamper_coverage_minima": {"total": 300, "categories": 9},
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
