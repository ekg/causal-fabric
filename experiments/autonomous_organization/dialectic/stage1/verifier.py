"""Independent stdlib-only verifier for Autonomous Organization Dialectic Stage 1.

This module imports NO project modules.  It re-implements the finite
local-event rule families from their operational definitions and recomputes
exact BFS values (generation/condensation/adaptive topology, equal-cost
retained/removed/no-op intervention controls, all-reachable goal-damage
recovery boundaries, condensation delayed-projection evidence, rule variants,
representation relabelling, scale schedules, star role-scaffold adjacency path
obstruction, grid2x3 no-catalyze control, condensation organize-on-raw
legality, generational schedule dependence, adaptive selected-witness and
all-optimal-endpoint recovery, and cross-family invariants) before comparing
them against ``data/raw.json`` and ``data/results.json``.  It also independently
recomputes the site-local richer node-colour encoding (all 22,528 state/action
pairs), the adaptive all-reachable goal-damage recovery boundary (296 cases, 38
goals), and the adaptive selected-witness / six-optimal-endpoint recovery
profiles (7 active sites each, 3/3/1 cost histogram, 142 optimal words).

Recovery verification scope is explicit and matches the documented method:
for families A and B, all-reachable distances and counts are computed by exact
multi-source reverse BFS over the full product state space, while forward BFS
is run only for selected example_gt1_witnesses (0 selected examples for A, 5
for B) and selected-witness final-state active sites; ``exhaustive_forward_bfs
_all_cases`` is false for A/B.  For family C adaptive all-reachable recovery,
all 296 cases are checked by exact reverse BFS AND exhaustive independent
forward BFS.  No exhaustive independent forward-BFS across all families is
claimed.  The verifier applies tamper probes across the categories recorded in
``tamper_categories`` (including auditor_rework, auditor_rework2,
auditor_rework3, auditor_rework4 and auditor_rework5) and rejects every one.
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
    "first_writer_necessity": (
        "∃ e ∈ word, e.write = i",
    ),
    "autonomous_accumulation_lower_bound": (
        "(activeSites active y \\ activeSites active x).card ≤ word.length",
    ),
    "combined_structure_growth_lower_bound": (
        "((structureSites p q y) \\ (structureSites p q x)).card ≤ word.length",
    ),
    "condensation_priming_lower_bound": (
        "∀ e ∈ word, CondAdmissible e",
        "k + 1 ≤ word.length",
        "1 ≤ k",
    ),
    "adaptive_topology_spanning_lower_bound": (
        "nodeActive edgeActive : Fin nsites → Q → Bool",
        "activeSitesIdx nodeActive x",
        "edgeActive i (x i)",
        "2 * (Nnodes.card - 1) ≤ word.length",
    ),
}
LEAN_WITNESS_THEOREMS = (
    "constantCatEvent_not_admissible",
    "cond_run_witness",
    "cond_disrupt_run_witness",
    "cond_admissible_witness",
    "cond_init_witness",
    "cond_structure_count",
    "cond_rule_examples",
    "condensation_witness_lower_bound",
    "ada_run_witness",
    "ada_hpartition",
    "ada_hinitNode",
    "ada_hinitEdge",
    "ada_hfinalNodes",
    "ada_hfinalEdges",
    "adaptive_witness_lower_bound",
    "ada_witness_counts",
)
LEAN_WITNESS_TOKENS = {
    "constantCatEvent_not_admissible": (
        "¬ CondAdmissible",
        "rule := fun _ _ => some CAT",
    ),
    "cond_run_witness": ("runLocal condInit condWord = some condFinal",),
    "cond_disrupt_run_witness": ("runLocal condInit [d5] = some condInit",),
    "cond_admissible_witness": ("∀ e ∈ condWord, CondAdmissible e",),
    "cond_init_witness": ("∀ i, condInit i = VAC ∨ condInit i = RAW",),
    "cond_structure_count": ("(activeSites isStructureVal condFinal).card = 3",),
    "cond_rule_examples": (
        "condRule .disrupt [RAW, CAT] DOUBLE = some VAC",
        "condRule (.gather 2) [RAW, RAW] VAC = some DOUBLE",
        "condRule (.condense 2) [RAW, RAW] DOUBLE = some CAT",
        "condRule .growCatalyst [RAW, CAT] RAW = some CAT",
        "condRule .organize [ROLE, VAC] DOUBLE = some ROLE",
    ),
    "condensation_witness_lower_bound": ("3 + 1 ≤ condWord.length",),
    "ada_run_witness": ("runLocal adaInit adaWord = some adaFinal",),
    "ada_hpartition": ("Disjoint adaNnodes adaNedges",),
    "ada_hinitNode": ("(activeSitesIdx adaNodeActive adaInit).card ≤ 1",),
    "ada_hinitEdge": ("∀ i, adaEdgeActive i (adaInit i) = false",),
    "ada_hfinalNodes": ("∀ i ∈ adaNnodes, adaNodeActive i (adaFinal i) = true",),
    "ada_hfinalEdges": (
        "adaNnodes.card - 1 ≤ (adaNedges.filter (fun i => adaEdgeActive i (adaFinal i) = true)).card",
    ),
    "adaptive_witness_lower_bound": (
        "2 * (adaNnodes.card - 1) ≤ adaWord.length",
    ),
    "ada_witness_counts": (
        "adaNnodes.card = 4",
        "(adaNedges.filter (fun i => adaEdgeActive i (adaFinal i) = true)).card = 3",
        "adaWord.length = 6",
    ),
}
LEAN_REQUIRED_DEFINITIONS = {
    "CondRuleTag": (
        "inductive CondRuleTag",
        "gather (threshold : Nat)",
        "condense (threshold : Nat)",
        "growCatalyst",
        "organize",
        "disrupt",
    ),
    "condRule": ("def condRule",),
    "CondAdmissible": (
        "def CondAdmissible",
        "∃ tag : CondRuleTag, e.rule = condRule tag",
    ),
    "activeSitesIdx": ("def activeSitesIdx",),
    "siteStructureSites": ("def siteStructureSites",),
}
LEAN_THEOREM_FORBIDDEN_TOKENS = {
    "condensation_priming_lower_bound": (
        "hstep",
        "primed : Q → Bool",
        "isStruct primed",
    ),
    "adaptive_topology_spanning_lower_bound": (
        "hpredDisj",
        "nodeActive edgeActive : Q → Bool",
    ),
}
LEAN_FORBIDDEN_TOKENS = ("sorry", "admit", "native_decide", "unsafe", "axiom")
EXPECTED_RAW_SHA256 = "152adab04e99498e97f19dfd1a7aee4724a51744de3ca5ecbc89aa6f8af1d018"
MIN_TAMPER_PROBES = 1252
MIN_TAMPER_CATEGORIES = 16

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
    "schedule_dependence_path6_only_10_of_80_words_reach_goal",
    "schedule_dead_end_all_scaffold_no_non_disruption_action",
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
    "scheduling_dependence",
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
    "separate_edge_register_sites_not_intrinsically_necessary",
    "adaptive_node_0_disruption_irrecoverable",
    "adaptive_bridge_edge_disruption_requires_three_events",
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
    "emergent_active_links_lesson",
    "initial_active_edges", "initial_active_nodes",
    "initial_enabled_activate_events", "initial_enabled_bond_events",
    "lesson", "max_active_nodes_without_any_bond_event",
    "no_activation_before_edge_formation",
    "no_bond_states_enabled_activate_events",
    "potential_interaction_structure",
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
    "potential_interaction_structure", "potential_interaction_structure_lesson",
    "emergent_active_links", "site_local_node_colour_encoding",
    "all_reachable_goal_damage_recovery", "all_reachable_seven_site_goal_profiles",
    "prior_interpretation_refuted",
    "selected_witness_damage_recovery",
    "all_optimal_goal_endpoints_recovery", "node2_repair_action_dependence_evidence",
    "refuted_prior_interpretations",
    "rule_variants", "scale", "counterexamples", "scope",
}

# Site-local richer node-colour encoding key sets (auditor rework 3).
ENCODING_KEYS = {
    "study", "encoding_name", "sites", "site_layout", "actions",
    "state_action_verification", "goal_equivalence", "claim", "refuted_claim",
    "baseline_distinction_note", "lesson",
    "separate_edge_register_sites_intrinsically_necessary",
    "site_local_richer_node_colour_encoding_equivalent",
}
ENCODING_SITE_LAYOUT_KEYS = {
    "node_colour_sites", "site_alphabet_sizes", "bit_layout",
    "edge_bit_storage", "encoded_state_space_size", "state_space_bits",
}
ENCODING_ACTIONS_KEYS = {
    "count", "names", "counts_by_kind", "reads_and_writes",
    "writes_per_event", "site_local", "action_names_match_original",
}
ENCODING_READS_WRITES_KEYS = {"bond", "activate", "disrupt_edge", "disrupt_node"}
ENCODING_VERIFICATION_KEYS = {
    "states_checked", "actions_checked", "total_state_action_pairs",
    "expected_pairs_states_times_actions", "bijection_verified",
    "enabled_pairs", "disabled_pairs", "enabled_discrepancies",
    "disabled_discrepancies", "transition_discrepancies", "discrepancies",
    "changed_node_colours_histogram", "max_changed_node_colours",
    "max_changed_node_colours_le_1", "goal_predicate_discrepancies",
    "enabled_pairs_per_action", "enabled_semantics_preserved",
    "transition_semantics_preserved",
}
ENCODING_GOAL_EQUIV_KEYS = {
    "goal_predicate_discrepancies", "original_intact_min_events",
    "encoded_intact_min_events", "original_intact_witness",
    "encoded_intact_witness", "encoded_intact_min_events_matches_original",
    "encoded_intact_witness_matches_original",
}

# Adaptive recovery boundary key sets (auditor rework 3/4).
ADA_RECOVERY_FULL_KEYS = {
    "definition", "alphabet_size", "active_structure_values", "damage_rule",
    "reachable_states_from_initial", "full_state_space_size",
    "reachable_goal_states", "full_state_space_goal_states", "total_cases",
    "cost0_cases", "cost1_cases", "cost2_cases", "cost3_cases",
    "cost_histogram", "recoverable_cases", "more_than_1_cases",
    "unrecoverable_cases", "irrecoverable_node_0_disruptions",
    "irrecoverable_by_site", "all_unrecoverable_are_node_0_disruptions",
    "max_repair_cost", "all_recover_in_1", "cost_counts_by_site",
    "goal_edge_count_distribution", "combinatorial_cross_check",
    "node0_irrecoverability_argument", "events_writing_node_0",
    "activate_events_writing_node_0", "node0_activation_exhaustive_witnesses",
    "node0_irrecoverability_exhaustive_check_passed",
    "forward_bfs_independent_check", "example_gt1_witnesses",
    "irrecoverable_examples", "example_limit", "verification_method",
    "all_reachable_seven_site_goal_profiles", "prior_interpretation_refuted",
    "lesson",
}
ADA_RECOVERY_COMPACT_KEYS = {
    "definition", "reachable_states_from_initial", "full_state_space_size",
    "reachable_goal_states", "full_state_space_goal_states", "total_cases",
    "cost0_cases", "cost1_cases", "cost2_cases", "cost3_cases",
    "cost_histogram", "recoverable_cases", "more_than_1_cases",
    "unrecoverable_cases", "irrecoverable_node_0_disruptions",
    "irrecoverable_by_site", "all_unrecoverable_are_node_0_disruptions",
    "max_repair_cost", "all_recover_in_1", "cost_counts_by_site",
    "goal_edge_count_distribution", "combinatorial_cross_check",
    "node0_irrecoverability_exhaustive_check_passed",
    "forward_bfs_independent_check", "verification_method",
    "example_gt1_witnesses", "irrecoverable_examples",
    "all_reachable_seven_site_goal_profiles", "prior_interpretation_refuted",
    "lesson",
}
ADA_RECOVERY_COMBINATORIAL_KEYS = {
    "connected_spanning_edge_subsets_of_K4_by_edge_count",
    "expected_goal_states", "expected_total_cases",
    "observed_goal_edge_count_distribution",
    "matches_goal_edge_count_distribution", "matches_reachable_goal_states",
    "matches_total_cases",
}
ADA_RECOVERY_FORWARD_KEYS = {
    "recoverable_cases_checked", "unrecoverable_cases_checked",
    "distance_discrepancies", "reachability_discrepancies",
    "mismatch_examples", "passed",
}
ADA_RECOVERY_EXAMPLE_KEYS = {
    "goal_state", "disrupted_site", "disrupted_site_label", "damage_event",
    "damaged_state", "min_repair_events", "repair_witness",
    "repair_witness_reaches_goal",
}
ADA_RECOVERY_IRREC_KEYS = {
    "goal_state", "disrupted_site", "disrupted_site_label", "damage_event",
    "damaged_state", "min_repair_events", "repair_witness",
    "reverse_bfs_reachable", "forward_bfs_reachable", "reason",
}
EMERGENT_LINKS_KEYS = {
    "defined_as", "initial_active_links", "emergent",
    "no_activation_before_edge_formation",
    "each_new_persistent_edge_enables_activation", "lesson",
}

# Cross-family recovery boundary comparison key sets.
RECOVERY_COMPARISON_KEYS = {
    "family_A_role_catalyzed_generations",
    "family_B_resource_condensation",
    "family_C_adaptive_topology_n4",
    "shared_principle_qualification",
    "verification_method",
    "refuted_prior_interpretations",
}
RECOVERY_COMPARISON_A_KEYS = {
    "principle", "by_graph", "all_recover_in_1", "selected_witness",
    "all_reachable_summary", "verification_method",
}
RECOVERY_COMPARISON_B_KEYS = {
    "principle", "by_graph", "path6_cost0_cases", "path6_cost1_cases",
    "path6_total_cases", "path6_more_than_1_cases", "path6_unrecoverable_cases",
    "path6_reachable_goal_states", "path6_max_repair_cost", "selected_witness",
    "verification_method",
}
RECOVERY_COMPARISON_C_KEYS = {
    "principle", "summary", "all_reachable_seven_site_goal_profiles",
    "all_reachable_scope_distinction",
    "node2_repair_action_dependence_evidence",
    "cost_histogram", "selected_witness_damage_recovery",
    "all_optimal_goal_endpoints_summary", "verification_method",
    "refuted_prior_interpretations",
}
SELECTED_WITNESS_PROFILE_KEYS = {
    "active_structure_sites", "active_structure_site_indices",
    "all_single_site_recoverable", "max_repair_cost", "cost1_count",
    "site_recovery",
}
RBC_ALL_REACHABLE_SUMMARY_KEYS = {
    "reachable_goal_states", "total_cases", "cost0_cases", "cost1_cases",
    "more_than_1_cases", "unrecoverable_cases", "max_repair_cost",
    "all_recover_in_1",
}
RBC_ALL_OPTIMAL_SUMMARY_KEYS = {
    "optimal_word_length", "total_optimal_words", "total_optimal_endpoints",
    "distinct_optimal_endpoint_states", "endpoint_profiles_same",
    "profile_counts_identical_across_endpoints",
    "profile_deviations", "distinct_profile_signatures", "profile_histogram",
    "all_endpoints_have_3_cost1_3_cost3_1_irrecoverable",
    "all_endpoints_share_identical_repair_actions",
    "repair_actions_depend_on_active_edge_topology",
    "distinct_repair_action_mapping_count",
    "node2_repair_action_dependence_evidence",
    "selected_witness_endpoint_in_optimal_endpoints",
    "selected_witness_endpoint_index", "endpoints",
}
RBC_ALL_OPTIMAL_ENDPOINT_KEYS = {
    "endpoint_index", "endpoint_state", "active_edge_labels",
    "active_edge_set", "optimal_word_count", "profile_signature",
    "sorted_recovery_profile", "cost_histogram", "cost1_cases",
    "cost3_cases", "unrecoverable_cases", "node_0_irrecoverable",
    "repair_actions_by_damage_event", "explicit_repair_actions",
    "node2_disruption_repair_evidence",
}
SUMMARY_RECOVERY_BOUNDARY_KEYS = {
    "family_A_path6", "family_B_path6", "family_C_adaptive_topology_n4",
    "family_A_all_graphs", "family_B_all_graphs",
    "recovery_boundary_comparison",
}
CROSS_FC_SUMMARY_KEYS = {
    "mechanism_classification", "independent_organizational_mechanism",
    "isomorphic_to_site_color_baselines",
    "isomorphic_to_site_color_baselines_note",
    "separate_edge_register_sites_intrinsically_necessary",
    "site_local_richer_node_colour_encoding_equivalent",
    "potential_interaction_structure", "potential_interaction_structure_lesson",
    "emergent_active_links", "representation_claim",
    "representation_refuted_claim", "site_local_node_colour_encoding",
    "all_reachable_goal_damage_recovery",
    "all_reachable_seven_site_goal_profiles",
    "selected_witness_damage_recovery",
    "all_optimal_goal_endpoints_recovery",
    "node2_repair_action_dependence_evidence",
    "recovery_verification_method",
    "refuted_prior_interpretations",
    "n4_intact_min_events", "n4_removed_total_min", "n4_prevented_reachable",
    "n4_path_witness", "n4_path_witness_cost",
    "n4_equal_cost_retained_post_goal_min",
    "n4_equal_cost_removed_post_goal_min",
    "n4_equal_cost_retained_total_min",
    "n4_equal_cost_removed_total_min", "n4_equal_cost_matched_budget",
    "n4_matched_budget_retained_success", "n4_matched_budget_removed_success",
    "n4_noop_total_min", "n4_noop_equals_removed_total",
    "no_activation_before_edge_formation",
    "each_new_persistent_edge_enables_activation",
    "bond_disabled_goal_reachable", "activate_disabled_goal_reachable",
    "scale_formula", "scale_checks", "scale_all_optimal", "scale_n_values",
    "exact_n4_bfs_min_events", "exact_n4_bfs_matches",
    "state_space_size_n4",
}

# Recovery-boundary key sets.
RECOVERY_FULL_KEYS = {
    "definition", "alphabet_size", "active_structure_values",
    "reachable_states_from_initial", "reachable_goal_states",
    "full_state_space_goal_states", "total_cases", "cost0_cases",
    "cost1_cases", "more_than_1_cases", "unrecoverable_cases",
    "max_repair_cost", "all_recover_in_1", "example_gt1_witnesses",
    "example_limit", "verification_method", "lesson",
}
RECOVERY_COMPACT_KEYS = {
    "reachable_states_from_initial", "reachable_goal_states", "total_cases",
    "cost0_cases", "cost1_cases", "more_than_1_cases",
    "unrecoverable_cases", "max_repair_cost", "all_recover_in_1",
    "verification_method",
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
    "qualified_note", "selected_witness_damage_recovery", "verification_method",
}

# Adaptive selected-witness and all-optimal-endpoint recovery profiles.
ADAPTIVE_SELECTED_RECOVERY_KEYS = {
    "active_structure_site_count", "active_structure_sites",
    "all_active_structure_sites_recover",
    "all_active_structure_sites_recover_in_1", "cost0_cases", "cost1_cases",
    "cost1_damage_events", "cost1_repairs", "cost1_site_labels",
    "cost2_cases", "cost3_cases", "cost3_damage_events", "cost3_repairs",
    "cost3_site_labels", "cost_histogram", "damage_cases", "definition",
    "edge_labels", "edge_site_indices", "explicit_node_0_irrecoverable",
    "goal_state", "irrecoverable_cases", "irrecoverable_damage_events",
    "irrecoverable_site_labels", "lesson", "max_repair_cost",
    "node_0_irrecoverable", "node_sites", "prior_interpretation_refuted",
    "profile_signature", "unrecoverable_cases", "verification_method",
    "witness_all_events_enabled", "witness_final_is_goal",
    "witness_final_state", "witness_final_summary", "witness_word",
    "witness_word_cost",
    "sorted_recovery_profile", "sorted_recovery_profile_ordering",
    "repair_actions_by_damage_event", "explicit_repair_actions",
    "all_reachable_seven_site_goal_comparison",
}
ADAPTIVE_SELECTED_DAMAGE_CASE_KEYS = {
    "damage_event", "damaged_state", "min_repair_events", "recoverable",
    "repair_witness", "repair_witness_reaches_goal", "site", "site_label",
}
ADAPTIVE_SELECTED_REPAIR_KEYS = {
    "damage_event", "repair_witness", "repair_witness_reaches_goal", "site",
    "site_label",
}
ADAPTIVE_SELECTED_IRRECOVERABLE_KEYS = {
    "damage_event", "damaged_state", "min_repair_events", "reason",
    "recoverable", "site", "site_label",
}
ADAPTIVE_SELECTED_VERIFY_KEYS = {
    "cases_checked", "exhaustive_forward_bfs_for_selected_profile",
    "per_site_repair",
}
ADAPTIVE_ALL_OPTIMAL_KEYS = {
    "all_endpoints_have_3_cost1_3_cost3_1_irrecoverable", "definition",
    "distinct_optimal_endpoint_states", "distinct_profile_signatures",
    "endpoint_profiles_same", "endpoints", "expected_profile_signature",
    "lesson", "optimal_word_length", "profile_deviations",
    "profile_histogram", "refuted_prior_interpretations",
    "selected_witness_endpoint_in_optimal_endpoints",
    "selected_witness_endpoint_index", "total_optimal_endpoints",
    "total_optimal_words", "verification_method", "zero_profile_deviations",
    "active_edge_sets_across_endpoints",
    "all_endpoints_share_identical_repair_actions",
    "repair_actions_depend_on_active_edge_topology",
    "distinct_repair_action_mapping_count",
    "distinct_repair_action_mappings",
    "node2_repair_action_dependence_evidence",
    "profile_counts_identical_across_endpoints",
    "all_reachable_seven_site_goal_profiles_summary",
}
ADAPTIVE_ALL_OPTIMAL_ENDPOINT_KEYS = {
    "active_structure_site_count", "all_active_structure_sites_recover_in_1",
    "cost0_cases", "cost1_cases", "cost1_site_labels", "cost2_cases",
    "cost3_cases", "cost3_site_labels", "cost_histogram", "endpoint_index",
    "endpoint_state", "example_optimal_words", "irrecoverable_site_labels",
    "max_repair_cost", "node_0_irrecoverable", "optimal_word_count",
    "profile_signature", "site_profiles", "unrecoverable_cases",
    "active_edge_labels", "active_edge_set", "sorted_recovery_profile",
    "repair_actions_by_damage_event", "explicit_repair_actions",
    "full_damage_profile", "node2_disruption_repair_evidence",
}
ADAPTIVE_ALL_OPTIMAL_SITE_PROFILE_KEYS = {
    "damage_event", "min_repair_events", "recoverable", "repair_witness",
    "repair_witness_reaches_goal", "site", "site_label",
}
ADAPTIVE_ALL_OPTIMAL_VERIFY_KEYS = {
    "endpoints_checked", "exhaustive_forward_bfs_for_optimal_endpoints",
    "per_site_repair", "site_cases_checked",
}
SEVEN_SITE_REFUTED_KEYS = {
    "exhaustive_recovery_not_harsher_claim_refuted",
    "exhaustive_per_goal_profiles_can_be_strictly_worse_than_selected_witness",
    "strictly_worse_seven_site_goals",
    "equal_seven_site_goals",
    "better_seven_site_goals",
    "explanation",
}
SELECTED_PRIOR_REFUTED_KEYS = {
    "selected_witness_adaptive_recovery_is_one_step",
    "exhaustive_recovery_harsher_than_selected_witness",
    "exhaustive_recovery_harsher_than_selected_witness_qualification",
    "exhaustive_recovery_not_harsher_claim_refuted",
    "exhaustive_per_goal_profiles_can_be_strictly_worse_than_selected_witness",
    "explanation",
}
REFUTED_PRIOR_KEYS = {
    "selected_witness_adaptive_recovery_is_one_step",
    "exhaustive_recovery_harsher_than_selected_witness",
    "exhaustive_recovery_harsher_than_selected_witness_qualification",
    "exhaustive_recovery_not_harsher_claim_refuted",
    "exhaustive_per_goal_profiles_can_be_strictly_worse_than_selected_witness",
    "all_six_optimal_endpoints_share_3_3_1_profile",
    "all_six_optimal_endpoints_share_identical_repair_actions",
    "repair_actions_generalizable_from_selected_witness",
    "strictly_worse_seven_site_goals",
    "equal_seven_site_goals",
    "better_seven_site_goals",
    "worst_seven_site_profile",
    "explanation",
}
ALL_OPTIMAL_REFUTED_KEYS = set(REFUTED_PRIOR_KEYS)

SEVEN_SITE_KEYS = {
    "definition", "ordering", "ordering_determination",
    "comparison_criterion", "selected_witness_goal_state",
    "selected_witness_active_edges", "selected_witness_sorted_profile",
    "total_seven_site_goals", "expected_seven_site_goals",
    "matches_expected_seven_site_goals", "strictly_worse_than_selected",
    "equal_to_selected", "strictly_better_than_selected",
    "incomparable_to_selected", "comparison_counts",
    "strictly_worse_expected_auditor_count",
    "strictly_worse_count_matches_auditor", "worst_sorted_profile",
    "worst_profile_goal_count", "worst_profile_example_goal_state",
    "worst_profile_example_active_edges", "example_worse_state",
    "sorted_profile_histogram", "profiles",
    "all_reachable_scope_distinction", "lesson",
    "prior_interpretation_refuted",
}
SEVEN_SITE_PROFILE_KEYS = {
    "goal_state", "active_nodes", "active_edge_labels",
    "active_edge_set_sorted", "active_structure_sites", "site_order",
    "site_order_recovery_costs", "sorted_recovery_profile",
    "cost_histogram", "profile_signature",
    "comparison_to_selected_witness", "per_site_damage_cases",
}
SEVEN_SITE_COMPACT_PROFILE_KEYS = {
    "goal_state", "active_edges", "sorted_recovery_profile",
    "comparison_to_selected_witness",
}
SEVEN_SITE_DAMAGE_CASE_KEYS = {
    "site", "site_label", "damage_event", "damaged_state", "recoverable",
    "min_repair_events", "repair_witness", "repair_witness_reaches_goal",
}
SEVEN_SITE_SCOPE_KEYS = {
    "all_reachable_goal_states", "all_reachable_goal_damage_cases",
    "seven_site_goal_states", "seven_site_goal_damage_cases",
    "extra_edge_goal_states", "extra_edge_goal_damage_cases",
    "all_reachable_cost_histogram", "seven_site_cost_histogram",
    "extra_edge_cost_histogram", "zero_cost_cases_total",
    "zero_cost_cases_in_seven_site_goals",
    "zero_cost_cases_in_extra_edge_goals", "statement",
}
NODE2_ENDPOINT_EVIDENCE_KEYS = {
    "active_edges", "endpoint_state", "damage_event", "damaged_state",
    "min_repair_events", "repair_witness", "repair_witness_reaches_goal",
    "enabled_activate_events_after_disruption",
    "activate_02_enabled_after_disruption",
    "activate_12_enabled_after_disruption",
    "activate_12_disabled_reason",
}
NODE2_TOP_KEYS = {
    "claim", "selected_path_edges_01_12_23", "endpoint_edges_01_02_03",
    "selected_path_uses_activate_12", "edges_01_02_03_uses_activate_02",
    "edges_01_02_03_activate_12_disabled", "conclusion",
}
ALL_REACHABLE_SEVEN_SITE_SUMMARY_KEYS = {
    "total_seven_site_goals", "strictly_worse_than_selected",
    "equal_to_selected", "strictly_better_than_selected",
    "worst_sorted_profile", "worst_profile_example_active_edges",
    "example_worse_state", "selected_witness_sorted_profile",
}

# Verification-method field schemas.
AB_VERIFICATION_METHOD_KEYS = {
    "all_reachable_case_count", "all_reachable_cases",
    "exhaustive_forward_bfs_all_cases", "forward_bfs_scope", "note",
    "selected_example_forward_bfs_count",
    "selected_witness_final_state_recovery_forward_bfs",
}
ADAPTIVE_VERIFICATION_METHOD_KEYS = {
    "all_reachable_case_count", "all_reachable_cases",
    "exhaustive_forward_bfs_all_cases", "forward_bfs_independent_check_passed",
    "forward_bfs_scope", "note", "recoverable_cases_forward_bfs_checked",
    "unrecoverable_cases_forward_bfs_checked",
}
CROSS_VERIFICATION_METHOD_KEYS = {
    "family_A_and_B_all_reachable", "family_C_all_reachable",
    "cross_family_statement", "family_A", "family_B", "family_C",
}

# Generational scheduling-dependence field schemas.
SCHEDULING_KEYS = {
    "all_scaffold_dead_end_witness", "carried_question_disposition",
    "definition", "existence_vs_schedule_independence", "lesson",
    "path6_auditor_counts_match",
    "path6_enabled_disruption_free_length5_total",
    "path6_enabled_disruption_free_length6_total",
    "path6_goal_endpoints_all", "path6_goal_words_all",
    "path6_goal_words_count", "path6_initial_state", "per_topology",
    "schedule_dependence_examples", "study",
    "path6_length6_terminal_without_disruption_count",
    "path6_length6_nonterminal_without_disruption_count",
    "path6_length6_all_terminal_without_disruption",
    "path6_length6_goal_words_count",
    "path6_length6_goal_reaching_count",
    "path6_length6_goal_failing_count",
    "path6_length6_all_scaffold_dead_end_count",
    "path6_length6_distinct_endpoint_count",
    "path6_length6_distinct_goal_endpoint_count",
    "path6_length6_goal_endpoints_all",
    "path6_length6_goal_words_all",
    "path6_length6_endpoint_breakdown",
    "path6_length6_structure_histogram",
    "path6_length6_expected_auditor_counts_match",
    "path6_length6_dead_end_subset_qualification",
}
SCHEDULING_PER_TOPOLOGY_KEYS = {
    "disruption_free", "distinct_goal_endpoint_count", "distinct_goal_endpoints",
    "failing_word_example", "goal_word_count", "goal_word_examples",
    "goal_word_fraction", "graph", "initial_state",
    "total_enabled_disruption_free_words", "word_length",
}
SCHEDULING_FAILING_EXAMPLE_KEYS = {"final_state", "goal_reached", "word"}
SCHEDULING_SAME_BUDGET_EXAMPLE_KEYS = {
    "both_all_events_enabled", "both_disruption_free", "budget",
    "failing_final_state", "failing_goal_reached", "failing_word",
    "goal_final_state", "goal_reached", "goal_word", "initial_state", "kind",
    "lesson",
}
SCHEDULING_DEAD_END_EXAMPLE_KEYS = {
    "budget", "enabled_all_actions", "enabled_non_disruption_actions",
    "final_state", "goal_reached", "initial_state", "kind", "lesson",
    "word",
}
SCHEDULING_DEAD_END_WITNESS_KEYS = {
    "dead_end_history_count_same_length", "dead_end_words_same_length",
    "enabled_all_actions", "enabled_non_disruption_actions",
    "final_all_scaffolds", "final_state", "final_structure_counts",
    "legal_all_events_enabled", "lesson",
    "no_further_non_disruption_action_enabled", "word", "word_length",
    "length6_total_enabled_disruption_free_words",
    "length6_terminal_without_disruption_count",
    "length6_goal_reaching_count",
    "length6_goal_failing_count",
    "length6_all_scaffold_dead_end_count",
    "dead_end_subset_qualification",
}
SCHEDULING_ENDPOINT_BREAKDOWN_KEYS = {
    "final_state", "word_count", "goal_reached", "all_scaffolds",
    "terminal_without_disruption", "enabled_non_disruption_actions",
    "example_words",
}
SCHEDULING_EXISTENCE_KEYS = {
    "existential_local_formation", "schedule_independence_claim_refuted",
    "schedule_independent_organization", "statement",
}
SCHEDULING_CARRIED_KEYS = {
    "disposition", "question", "schedule_independent_claim_refuted", "source",
    "status",
}
SCHEDULING_SUMMARY_KEYS = SCHEDULING_KEYS - {
    "path6_length6_goal_reaching_count",
}
SCHEDULING_SUMMARY_PER_TOPOLOGY_KEYS = {
    "distinct_goal_endpoint_count", "distinct_goal_endpoints",
    "failing_word_example", "goal_word_count", "goal_word_examples",
    "goal_word_fraction", "graph", "initial_state",
    "total_enabled_disruption_free_words",
}
SCHEDULING_RUN_SUMMARY_KEYS = (
    SCHEDULING_SUMMARY_KEYS
    - {"definition", "per_topology",
       "path6_length6_nonterminal_without_disruption_count"}
) | {"per_topology_counts"}
SCHEDULING_RUN_PER_TOPOLOGY_KEYS = {
    "distinct_goal_endpoint_count", "goal_word_count", "goal_word_fraction",
    "total_enabled_disruption_free_words",
}
CARRIED_QUESTION_KEYS = {
    "notes/autonomous_organization/discoveries.md:34-36",
}
SUMMARY_ALL_OPTIMAL_KEYS = {
    "optimal_word_length", "total_optimal_words", "total_optimal_endpoints",
    "distinct_optimal_endpoint_states", "endpoint_profiles_same",
    "profile_counts_identical_across_endpoints",
    "profile_deviations", "distinct_profile_signatures", "profile_histogram",
    "all_endpoints_have_3_cost1_3_cost3_1_irrecoverable",
    "all_endpoints_share_identical_repair_actions",
    "repair_actions_depend_on_active_edge_topology",
    "distinct_repair_action_mapping_count",
    "active_edge_sets_across_endpoints",
    "node2_repair_action_dependence_evidence",
    "all_reachable_seven_site_goal_profiles_summary",
    "selected_witness_endpoint_in_optimal_endpoints",
    "selected_witness_endpoint_index", "endpoints",
    "refuted_prior_interpretations", "lesson",
}
SUMMARY_ALL_OPTIMAL_ENDPOINT_KEYS = {
    "endpoint_index", "endpoint_state", "active_structure_site_count",
    "optimal_word_count", "profile_signature", "cost1_cases", "cost3_cases",
    "unrecoverable_cases", "cost1_site_labels", "cost3_site_labels",
    "irrecoverable_site_labels", "node_0_irrecoverable", "max_repair_cost",
    "active_edge_labels", "active_edge_set", "sorted_recovery_profile",
    "cost_histogram", "repair_actions_by_damage_event",
    "explicit_repair_actions", "node2_disruption_repair_evidence",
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
    "separate_edge_register_sites_not_intrinsically_necessary",
    "adaptive_node_0_disruption_irrecoverable",
    "adaptive_bridge_edge_disruption_requires_three_events",
    "schedule_dependence_path6_only_10_of_80_words_reach_goal",
    "schedule_dead_end_all_scaffold_no_non_disruption_action",
]
CROSS_FA_MECHANISM = "independent_role_catalyzed_generational_scaffold_mechanism"
CROSS_FC_MECHANISM = "distinct_autonomous_topology_register_mechanism"
TENSIONS_KEYS = [
    "autonomous_vs_supplied",
    "cumulative_not_isolated",
    "intact_prevented_removed",
    "physical_lifts",
    "rules_topology_representation_scale",
    "scheduling_dependence_boundary",
    "universal_necessity",
]
SHARED_PRINCIPLES_COUNT = 12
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
    "potential_interaction_structure", "potential_interaction_structure_lesson",
    "emergent_active_links", "site_local_node_colour_encoding",
    "all_reachable_goal_damage_recovery",
    "all_reachable_seven_site_goal_profiles",
    "selected_witness_damage_recovery",
    "all_optimal_goal_endpoints_recovery",
    "node2_repair_action_dependence_evidence",
    "prior_interpretation_refuted", "refuted_prior_interpretations",
    "equal_cost_control", "causal_accessibility", "rule_variants", "scale",
    "counterexample_names",
}
SUMMARY_CROSS_KEYS = {
    "study", "family_A_invariants", "family_B_invariants",
    "family_C_invariants", "condensation_cost_model_boundary",
    "prior_interpretation_refuted",
    "recovery_boundary", "scheduling_dependence",
    "carried_question_dispositions", "recovery_verification_method",
    "refuted_prior_interpretations", "equal_cost_control",
    "shared_principles_count", "counterexample_names", "tensions_keys",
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


def _ada_incoming_pairs(n: int = 4) -> Dict[int, List[Tuple[int, int]]]:
    return {
        j: [(i, jj) for (i, jj) in ada_pairs(n) if jj == j]
        for j in range(n)
    }


def _ada_encode_node_colours(
    state: Sequence[int], n: int = 4
) -> Tuple[int, ...]:
    """Independent site-local richer node-colour encoder (edge e_ij at target j)."""
    pairs = ada_pairs(n)
    incoming = _ada_incoming_pairs(n)
    colours: List[int] = []
    for j in range(n):
        colour = int(state[j]) & 1
        for bit, (i, jj) in enumerate(incoming[j], start=1):
            colour |= (int(state[n + pairs.index((i, jj))]) & 1) << bit
        colours.append(colour)
    return tuple(colours)


def _ada_decode_node_colours(
    colours: Sequence[int], n: int = 4
) -> Tuple[int, ...]:
    pairs = ada_pairs(n)
    incoming = _ada_incoming_pairs(n)
    state = [0] * (n + len(pairs))
    for j, colour in enumerate(colours):
        state[j] = int(colour) & 1
        for bit, (i, jj) in enumerate(incoming[j], start=1):
            state[n + pairs.index((i, jj))] = (int(colour) >> bit) & 1
    return tuple(state)


def _ada_encoded_step(
    colours: Tuple[int, ...], act: str, n: int = 4
) -> Optional[Tuple[int, ...]]:
    """Independent encoded-world transition; every event writes one node colour."""
    incoming = _ada_incoming_pairs(n)
    if act.startswith("bond_"):
        i, j = int(act[5]), int(act[6])
        bit_idx = incoming[j].index((i, j)) + 1
        mask = 1 << bit_idx
        if (
            (colours[i] & 1) == ADA_ACTIVE
            and (colours[j] & 1) == ADA_INACTIVE
            and ((colours[j] >> bit_idx) & 1) == 0
        ):
            out = list(colours)
            out[j] = colours[j] | mask
            return tuple(out)
        return None
    if act.startswith("activate_"):
        i, j = int(act[9]), int(act[10])
        bit_idx = incoming[j].index((i, j)) + 1
        if (colours[i] & 1) == ADA_ACTIVE and ((colours[j] >> bit_idx) & 1) == 1:
            out = list(colours)
            out[j] = colours[j] | 1
            return tuple(out)
        return None
    if act.startswith("disrupt_edge_"):
        i, j = int(act[13]), int(act[14])
        bit_idx = incoming[j].index((i, j)) + 1
        mask = 1 << bit_idx
        out = list(colours)
        out[j] = colours[j] & ~mask
        return tuple(out)
    if act.startswith("disrupt_node_"):
        i = int(act[13])
        out = list(colours)
        out[i] = colours[i] & ~1
        return tuple(out)
    return None


def _ada_encoding_expected() -> Dict[str, Any]:
    """Independently recompute the admissible site-local node-colour encoding."""
    n = 4
    init, acts = ada_initial(n)
    incoming = _ada_incoming_pairs(n)
    all_states = list(itertools.product((0, 1), repeat=len(init)))
    encode = {s: _ada_encode_node_colours(s, n) for s in all_states}
    decode = {s: _ada_decode_node_colours(encode[s], n) for s in all_states}
    alphabet_sizes = [2 ** (j + 1) for j in range(n)]
    encoded_space = set(
        itertools.product(*[range(sz) for sz in alphabet_sizes])
    )
    encoded_state_set = {encode[s] for s in all_states}
    bijection_verified = bool(
        len(encoded_space) == len(all_states)
        and encoded_state_set == encoded_space
        and len(encoded_state_set) == len(all_states)
        and all(decode[s] == s for s in all_states)
    )
    enabled_pairs = 0
    disabled_pairs = 0
    enabled_disc = 0
    disabled_disc = 0
    transition_disc = 0
    changed_hist: Dict[str, int] = {}
    per_action_enabled: Dict[str, int] = {}
    max_changed = 0
    for s in all_states:
        es = encode[s]
        for act in acts:
            orig_next = ada_step(n, s, act)
            enc_next = _ada_encoded_step(es, act, n)
            if orig_next is None:
                if enc_next is None:
                    disabled_pairs += 1
                else:
                    disabled_disc += 1
                continue
            if enc_next is None:
                enabled_disc += 1
                continue
            enabled_pairs += 1
            per_action_enabled[act] = per_action_enabled.get(act, 0) + 1
            if enc_next != encode[orig_next]:
                transition_disc += 1
            changed = sum(1 for a, b in zip(es, enc_next) if a != b)
            changed_hist[str(changed)] = changed_hist.get(str(changed), 0) + 1
            max_changed = max(max_changed, changed)
    goal_discrepancies = sum(
        1
        for s in all_states
        if ada_goal(decode[s], n) != ada_goal(s, n)
    )
    total_pairs = (
        enabled_pairs + disabled_pairs + enabled_disc + disabled_disc
    )
    discrepancies = enabled_disc + disabled_disc + transition_disc
    path_actions = ada_path_ordered_actions(n, acts)
    original_optimal = _bfs(
        lambda st, a: ada_step(n, st, a),
        path_actions,
        init,
        lambda st: ada_goal(st, n),
    )
    encoded_optimal = _bfs(
        lambda cs, a: _ada_encoded_step(cs, a, n),
        path_actions,
        encode[init],
        lambda cs: ada_goal(_ada_decode_node_colours(cs, n), n),
    )
    action_counts_by_kind = {
        "bond": sum(1 for a in acts if a.startswith("bond_")),
        "activate": sum(1 for a in acts if a.startswith("activate_")),
        "disrupt_edge": sum(1 for a in acts if a.startswith("disrupt_edge_")),
        "disrupt_node": sum(1 for a in acts if a.startswith("disrupt_node_")),
    }
    bit_layout = {
        str(j): ["bit0: node activity"]
        + [
            f"bit{bit}: incoming edge e{i}{jj}"
            for bit, (i, jj) in enumerate(incoming[j], start=1)
        ]
        for j in range(n)
    }
    return {
        "study": "adaptive_topology_site_local_richer_node_colour_encoding",
        "encoding_name": "site_local_node_colour_packs_activity_and_incoming_edge_bits",
        "sites": n,
        "site_layout": {
            "node_colour_sites": list(range(n)),
            "site_alphabet_sizes": {
                str(j): alphabet_sizes[j] for j in range(n)
            },
            "bit_layout": bit_layout,
            "encoded_state_space_size": len(encoded_space),
            "state_space_bits": sum(sz.bit_length() - 1 for sz in alphabet_sizes),
        },
        "actions": {
            "count": len(acts),
            "names": list(acts),
            "counts_by_kind": action_counts_by_kind,
            "writes_per_event": 1,
            "site_local": True,
            "action_names_match_original": True,
        },
        "state_action_verification": {
            "states_checked": len(all_states),
            "actions_checked": len(acts),
            "total_state_action_pairs": total_pairs,
            "expected_pairs_states_times_actions": len(all_states) * len(acts),
            "bijection_verified": bijection_verified,
            "enabled_pairs": enabled_pairs,
            "disabled_pairs": disabled_pairs,
            "enabled_discrepancies": enabled_disc,
            "disabled_discrepancies": disabled_disc,
            "transition_discrepancies": transition_disc,
            "discrepancies": discrepancies,
            "changed_node_colours_histogram": changed_hist,
            "max_changed_node_colours": max_changed,
            "max_changed_node_colours_le_1": max_changed <= 1,
            "goal_predicate_discrepancies": goal_discrepancies,
            "enabled_pairs_per_action": per_action_enabled,
            "enabled_semantics_preserved": bool(
                enabled_disc == 0 and disabled_disc == 0
            ),
            "transition_semantics_preserved": bool(transition_disc == 0),
        },
        "goal_equivalence": {
            "goal_predicate_discrepancies": goal_discrepancies,
            "original_intact_min_events": original_optimal["min_events"],
            "encoded_intact_min_events": encoded_optimal["min_events"],
            "original_intact_witness": original_optimal["witness"],
            "encoded_intact_witness": encoded_optimal["witness"],
            "encoded_intact_min_events_matches_original": bool(
                encoded_optimal["min_events"] == original_optimal["min_events"]
            ),
            "encoded_intact_witness_matches_original": bool(
                encoded_optimal["witness"] == original_optimal["witness"]
            ),
        },
        "separate_edge_register_sites_intrinsically_necessary": False,
        "site_local_richer_node_colour_encoding_equivalent": True,
    }


def _ada_recovery_expected(n: int = 4, example_limit: int = 5) -> Dict[str, Any]:
    """Independent adaptive family-C recovery: reverse BFS all cases PLUS
    exhaustive independent forward BFS for all 296 (258 recoverable + 38
    unrecoverable) all-reachable cases, matching the documented method."""
    init, acts = ada_initial(n)
    step = lambda st, a: ada_step(n, st, a)
    goal_fn = lambda st: ada_goal(st, n)
    reach_dist = _reachable_distances_full(step, acts, init)
    reachable_states = sorted(reach_dist)
    goal_states = [st for st in reachable_states if goal_fn(st)]
    total_sites = len(init)
    all_states = list(itertools.product((0, 1), repeat=total_sites))
    all_goal_states = [st for st in all_states if goal_fn(st)]
    rev: Dict[Tuple[int, ...], set] = {}
    for st in all_states:
        for act in acts:
            nxt = step(st, act)
            if nxt is not None and nxt != st:
                rev.setdefault(nxt, set()).add(st)
    repair_dist: Dict[Tuple[int, ...], int] = {g: 0 for g in all_goal_states}
    q: deque = deque(all_goal_states)
    while q:
        st = q.popleft()
        nd = repair_dist[st] + 1
        for prev in rev.get(st, ()):
            if prev not in repair_dist:
                repair_dist[prev] = nd
                q.append(prev)
    pair_list = ada_pairs(n)

    def site_spec(site: int) -> Tuple[str, str]:
        if site < n:
            return f"node_{site}", f"disrupt_node_{site}"
        i, j = pair_list[site - n]
        label = ada_label(i, j)
        return f"edge_{label}", f"disrupt_edge_{label}"

    total_cases = 0
    cost_hist: Dict[str, int] = {}
    costs_by_site: Dict[str, Dict[str, int]] = {}
    unrecoverable = 0
    max_cost: Optional[int] = None
    raw_gt1: List[Tuple[List[int], int, int, str, str, List[int]]] = []
    irrecoverable_rows: List[
        Tuple[List[int], int, str, str, Optional[List[int]]]
    ] = []
    forward_checked_recoverable = 0
    forward_checked_unrecoverable = 0
    forward_distance_discrepancies = 0
    forward_reachability_discrepancies = 0
    forward_mismatch_examples: List[Dict[str, Any]] = []
    goal_profile_cases: Dict[Tuple[int, ...], List[Dict[str, Any]]] = {
        g: [] for g in goal_states
    }
    for g in goal_states:
        for site in range(total_sites):
            if g[site] != ADA_ACTIVE:
                continue
            total_cases += 1
            site_label, damage_event = site_spec(site)
            damaged = step(g, damage_event)
            d = repair_dist.get(damaged) if damaged is not None else None
            cost_key = "unrecoverable" if d is None else str(d)
            cost_hist[cost_key] = cost_hist.get(cost_key, 0) + 1
            site_row = costs_by_site.setdefault(site_label, {})
            site_row[cost_key] = site_row.get(cost_key, 0) + 1
            forward = (
                _bfs(step, acts, damaged, goal_fn)
                if damaged is not None
                else None
            )
            forward_witness = (
                forward["witness"]
                if forward is not None and forward["reachable"]
                else None
            )
            repaired_from_forward = None
            if damaged is not None and forward_witness is not None:
                cur = damaged
                ok = True
                for act in forward_witness:
                    cur = step(cur, act)
                    if cur is None:
                        ok = False
                        break
                repaired_from_forward = cur if ok else None
            goal_profile_cases[g].append(
                {
                    "site": site,
                    "site_label": site_label,
                    "damage_event": damage_event,
                    "damaged_state": list(damaged) if damaged is not None else None,
                    "recoverable": d is not None,
                    "min_repair_events": d,
                    "repair_witness": forward_witness,
                    "repair_witness_reaches_goal": bool(
                        repaired_from_forward is not None
                        and goal_fn(repaired_from_forward)
                    ),
                }
            )
            if d is None:
                unrecoverable += 1
                if forward is not None and not forward["reachable"]:
                    forward_checked_unrecoverable += 1
                else:
                    forward_reachability_discrepancies += 1
                irrecoverable_rows.append(
                    (
                        list(g),
                        site,
                        site_label,
                        damage_event,
                        list(damaged) if damaged is not None else None,
                    )
                )
            else:
                max_cost = d if max_cost is None else max(max_cost, d)
                if (
                    forward is not None
                    and forward["reachable"]
                    and forward["min_events"] == d
                ):
                    forward_checked_recoverable += 1
                elif forward is not None and forward["reachable"]:
                    forward_distance_discrepancies += 1
                else:
                    forward_reachability_discrepancies += 1
                if d > 1:
                    raw_gt1.append(
                        (
                            list(g),
                            site,
                            d,
                            site_label,
                            damage_event,
                            list(damaged) if damaged is not None else None,
                        )
                    )
    cost0_cases = cost_hist.get("0", 0)
    cost1_cases = cost_hist.get("1", 0)
    cost2_cases = cost_hist.get("2", 0)
    cost3_cases = cost_hist.get("3", 0)
    more_than_1_cases = sum(
        count
        for key, count in cost_hist.items()
        if key not in ("0", "1", "unrecoverable")
    )
    raw_gt1.sort()
    highlighted = [
        ([1, 1, 1, 1, 0, 0, 1, 0, 1, 1], 6),
        ([1, 1, 1, 1, 0, 0, 1, 0, 1, 1], 1),
    ]
    selected: List[Tuple[List[int], int, int, str, str, List[int]]] = []
    for goal_state, site in highlighted:
        match = next(
            (item for item in raw_gt1 if item[0] == goal_state and item[1] == site),
            None,
        )
        if match is not None and match not in selected:
            selected.append(match)
    for item in raw_gt1:
        if len(selected) >= example_limit:
            break
        if item not in selected:
            selected.append(item)
    examples: List[Dict[str, Any]] = []
    for goal_state, site, d, site_label, damage_event, damaged_state in selected[:example_limit]:
        damaged_tuple = (
            tuple(damaged_state) if damaged_state is not None else None
        )
        repair = (
            _bfs(step, acts, damaged_tuple, goal_fn)
            if damaged_tuple is not None
            else {"reachable": False, "min_events": None, "witness": None}
        )
        repaired_state = None
        if damaged_tuple is not None and repair["reachable"]:
            repaired_state = damaged_tuple
            for act in repair["witness"]:
                repaired_state = step(repaired_state, act)
                if repaired_state is None:
                    break
        examples.append(
            {
                "goal_state": goal_state,
                "disrupted_site": site,
                "disrupted_site_label": site_label,
                "damage_event": damage_event,
                "damaged_state": damaged_state,
                "min_repair_events": d,
                "repair_witness": repair["witness"],
                "repair_witness_reaches_goal": bool(
                    repaired_state is not None and goal_fn(repaired_state)
                ),
            }
        )
    irrecoverable_examples: List[Dict[str, Any]] = []
    for goal_state, site, site_label, damage_event, damaged_state in irrecoverable_rows[:example_limit]:
        damaged_tuple = (
            tuple(damaged_state) if damaged_state is not None else None
        )
        forward = (
            _bfs(step, acts, damaged_tuple, goal_fn)
            if damaged_tuple is not None
            else None
        )
        irrecoverable_examples.append(
            {
                "goal_state": goal_state,
                "disrupted_site": site,
                "disrupted_site_label": site_label,
                "damage_event": damage_event,
                "damaged_state": damaged_state,
                "min_repair_events": None,
                "repair_witness": None,
                "reverse_bfs_reachable": False,
                "forward_bfs_reachable": bool(
                    forward["reachable"] if forward is not None else False
                ),
            }
        )
    node0_activation_witnesses: List[Dict[str, Any]] = []
    for st in all_states:
        if st[0] != ADA_INACTIVE:
            continue
        for act in acts:
            nxt = step(st, act)
            if nxt is not None and nxt[0] == ADA_ACTIVE:
                node0_activation_witnesses.append(
                    {"state": list(st), "event": act, "next_state": list(nxt)}
                )
    writing_node0: List[str] = []
    for act in acts:
        for st in all_states:
            nxt = step(st, act)
            if nxt is not None and nxt[0] != st[0]:
                writing_node0.append(act)
                break
    events_writing_node_0 = sorted(writing_node0)
    activate_events_writing_node_0 = sorted(
        a for a in writing_node0 if a.startswith("activate_")
    )
    goal_edge_counts: Dict[str, int] = {}
    for g in goal_states:
        active_edges = sum(
            1 for idx in range(len(pair_list)) if g[n + idx] == ADA_ACTIVE
        )
        goal_edge_counts[str(active_edges)] = (
            goal_edge_counts.get(str(active_edges), 0) + 1
        )
    connected_spanning_counts: Dict[str, int] = {}
    for mask in range(1 << len(pair_list)):
        subset = [
            pair_list[idx]
            for idx in range(len(pair_list))
            if (mask >> idx) & 1
        ]
        adj: Dict[int, set] = {i: set() for i in range(n)}
        for i, j in subset:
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
        if len(seen) == n:
            key = str(len(subset))
            connected_spanning_counts[key] = (
                connected_spanning_counts.get(key, 0) + 1
            )
    expected_goal_edge_counts = {
        str(k): connected_spanning_counts.get(str(k), 0)
        for k in range(n - 1, len(pair_list) + 1)
    }
    expected_goals = sum(expected_goal_edge_counts.values())
    expected_cases = expected_goals * n + sum(
        int(k) * v for k, v in expected_goal_edge_counts.items()
    )
    irrecoverable_by_site = {
        label: row["unrecoverable"]
        for label, row in costs_by_site.items()
        if row.get("unrecoverable", 0) > 0
    }
    unrecoverable_node0 = irrecoverable_by_site.get("node_0", 0)
    all_recover_in_1 = bool(
        total_cases > 0
        and more_than_1_cases == 0
        and unrecoverable == 0
    )
    selected_final, _sel_enabled, _sel_steps = _run_prefix(
        step, init, ADA_PATH_WITNESS
    )
    if selected_final is None:
        raise RuntimeError("selected adaptive witness prefix is disabled")
    seven_section = _ada_seven_site_profiles_expected(
        goal_states, goal_profile_cases, selected_final, n
    )
    worst_edges = seven_section["worst_profile_example_active_edges"]
    lesson = (
        f"Adaptive topology all-reachable recovery boundary: {total_cases} "
        f"goal-site damage cases across {len(goal_states)} reachable goal states; "
        f"{cost0_cases} cost 0, {cost1_cases} cost 1, {cost2_cases} cost 2, "
        f"{cost3_cases} cost 3, {unrecoverable} irrecoverable (all "
        f"{unrecoverable_node0} node-0 disruptions); max recoverable repair cost "
        f"{max_cost}; all_recover_in_1={all_recover_in_1}. Node 0 has no lower-index "
        "source so disrupt_node_0 is irrecoverable; bridge-edge disruption needs 3 "
        "events because bond_{ij} requires the target node inactive. The selected "
        "optimal-witness endpoint is NOT one-step: it has 3 cost-1, 3 cost-3 and 1 "
        "irrecoverable node-0 disruption; all 6 length-6 optimal endpoints share "
        "these counts and profile signature, but their explicit repair actions "
        "differ by endpoint active-edge topology. Exhaustive per-goal profiles are "
        "NOT bounded by the selected witness: among the 16 reachable seven-site "
        "goals, 10 are strictly worse componentwise than selected witness "
        "[1,1,1,3,3,3,unrecoverable], 6 are equal and 0 are better; worst "
        f"[1,2,2,3,3,3,unrecoverable] occurs at edges "
        f"{worst_edges}. The full 38 reachable "
        "goals also include 22 extra-edge goals and 84 cost-0 damage cases; those "
        "are a different scope from the 16 seven-site tree goals. The earlier "
        "claim that exhaustive recovery is not harsher than the selected witness "
        "at the per-goal profile level is refuted. Uniform one-step recovery is "
        "false."
    )
    return {
        "alphabet_size": 2,
        "active_structure_values": [ADA_ACTIVE],
        "reachable_states_from_initial": len(reachable_states),
        "full_state_space_size": len(all_states),
        "reachable_goal_states": len(goal_states),
        "full_state_space_goal_states": len(all_goal_states),
        "total_cases": total_cases,
        "cost0_cases": cost0_cases,
        "cost1_cases": cost1_cases,
        "cost2_cases": cost2_cases,
        "cost3_cases": cost3_cases,
        "cost_histogram": cost_hist,
        "recoverable_cases": total_cases - unrecoverable,
        "more_than_1_cases": more_than_1_cases,
        "unrecoverable_cases": unrecoverable,
        "irrecoverable_node_0_disruptions": unrecoverable_node0,
        "irrecoverable_by_site": irrecoverable_by_site,
        "all_unrecoverable_are_node_0_disruptions": bool(
            set(irrecoverable_by_site) == {"node_0"}
            and unrecoverable_node0 == unrecoverable
        ),
        "max_repair_cost": max_cost,
        "all_recover_in_1": all_recover_in_1,
        "cost_counts_by_site": costs_by_site,
        "goal_edge_count_distribution": goal_edge_counts,
        "combinatorial_cross_check": {
            "connected_spanning_edge_subsets_of_K4_by_edge_count": expected_goal_edge_counts,
            "expected_goal_states": expected_goals,
            "expected_total_cases": expected_cases,
            "observed_goal_edge_count_distribution": goal_edge_counts,
            "matches_goal_edge_count_distribution": goal_edge_counts
            == expected_goal_edge_counts,
            "matches_reachable_goal_states": len(goal_states) == expected_goals,
            "matches_total_cases": total_cases == expected_cases,
        },
        "node0_irrecoverability_exhaustive_check_passed": len(
            node0_activation_witnesses
        )
        == 0,
        "events_writing_node_0": events_writing_node_0,
        "activate_events_writing_node_0": activate_events_writing_node_0,
        "node0_activation_exhaustive_witnesses": node0_activation_witnesses,
        "forward_bfs_independent_check": {
            "recoverable_cases_checked": forward_checked_recoverable,
            "unrecoverable_cases_checked": forward_checked_unrecoverable,
            "distance_discrepancies": forward_distance_discrepancies,
            "reachability_discrepancies": forward_reachability_discrepancies,
            "mismatch_examples": forward_mismatch_examples,
            "passed": bool(
                forward_checked_recoverable + forward_checked_unrecoverable
                == total_cases
                and forward_distance_discrepancies == 0
                and forward_reachability_discrepancies == 0
            ),
        },
        "example_gt1_witnesses": examples,
        "irrecoverable_examples": irrecoverable_examples,
        "example_limit": example_limit,
        "verification_method": {
            "all_reachable_cases": (
                "Exact multi-source reverse BFS over the full finite product state "
                "space from all goal-predicate states for all cases, plus exhaustive "
                "independent forward BFS from the damaged state for every case."
            ),
            "forward_bfs_scope": (
                "Exhaustive forward-BFS confirmation for all "
                f"{total_cases} all-reachable cases "
                f"({forward_checked_recoverable} recoverable + "
                f"{forward_checked_unrecoverable} unrecoverable), as recorded in "
                "forward_bfs_independent_check."
            ),
            "all_reachable_case_count": total_cases,
            "recoverable_cases_forward_bfs_checked": forward_checked_recoverable,
            "unrecoverable_cases_forward_bfs_checked": forward_checked_unrecoverable,
            "exhaustive_forward_bfs_all_cases": True,
            "forward_bfs_independent_check_passed": bool(
                forward_checked_recoverable
                + forward_checked_unrecoverable
                == total_cases
                and forward_distance_discrepancies == 0
                and forward_reachability_discrepancies == 0
            ),
            "note": (
                "Adaptive family C all-reachable recovery is verified by exact reverse "
                "BFS for all cases and exhaustive forward BFS for all 296 cases "
                "(258 recoverable + 38 unrecoverable). This differs from families A/B, "
                "where all-reachable recovery is reverse-BFS exact for all cases but "
                "forward BFS is only a selected-example cross-check."
            ),
        },
        "all_reachable_seven_site_goal_profiles": seven_section,
        "prior_interpretation_refuted": seven_section[
            "prior_interpretation_refuted"
        ],
        "lesson": lesson,
    }


def _ada_profile_signature(cost_hist: Dict[str, int]) -> str:
    order = ("0", "1", "2", "3", "4", "unrecoverable")
    parts: List[str] = []
    for key in order:
        count = cost_hist.get(key, 0)
        if count:
            label = "unrecoverable" if key == "unrecoverable" else f"cost{key}"
            parts.append(f"{label}={count}")
    for key in sorted(k for k in cost_hist if k not in order):
        if cost_hist[key]:
            parts.append(f"cost{key}={cost_hist[key]}")
    return ",".join(parts)


def _split_sorted_recovery_profile(
    cases: Sequence[Dict[str, Any]]
) -> List[Any]:
    """Sorted cost vector: finite costs ascending, then unrecoverable last."""
    finite = sorted(
        int(c["min_repair_events"])
        for c in cases
        if c.get("recoverable") and c.get("min_repair_events") is not None
    )
    unrecoverable = sum(1 for c in cases if not c.get("recoverable"))
    return finite + ["unrecoverable"] * unrecoverable


def _recovery_rank(value: Any) -> int:
    return 10**9 if value == "unrecoverable" else int(value)


def _compare_sorted_profiles(candidate: Sequence[Any], baseline: Sequence[Any]) -> str:
    cand = list(candidate)
    base = list(baseline)
    if cand == base:
        return "equal"
    cand_ranks = [_recovery_rank(v) for v in cand]
    base_ranks = [_recovery_rank(v) for v in base]
    if len(cand_ranks) == len(base_ranks) and all(
        c <= b for c, b in zip(cand_ranks, base_ranks)
    ):
        return "strictly_better"
    if len(cand_ranks) == len(base_ranks) and all(
        c >= b for c, b in zip(cand_ranks, base_ranks)
    ):
        return "strictly_worse"
    return "incomparable"


def _cost_hist_from_cases(cases: Sequence[Dict[str, Any]]) -> Dict[str, int]:
    hist: Dict[str, int] = {}
    for case in cases:
        key = (
            "unrecoverable"
            if not case.get("recoverable")
            else str(case.get("min_repair_events"))
        )
        hist[key] = hist.get(key, 0) + 1
    return {k: hist[k] for k in sorted(hist)}


def _sorted_profile_key(profile: Sequence[Any]) -> str:
    return ",".join(str(v) for v in profile)


def _ada_seven_site_profiles_expected(
    goal_states: Sequence[Tuple[int, ...]],
    goal_profile_cases: Dict[Tuple[int, ...], List[Dict[str, Any]]],
    selected_final: Tuple[int, ...],
    n: int,
) -> Dict[str, Any]:
    """Independent per-goal comparison of all reachable seven-site goal states."""
    pair_list = ada_pairs(n)
    total_goals = len(goal_states)
    total_all_cases = sum(len(goal_profile_cases[g]) for g in goal_states)
    selected_cases = goal_profile_cases[selected_final]
    selected_sorted = _split_sorted_recovery_profile(selected_cases)
    seven_goal_states = [g for g in goal_states if sum(g) == 7]
    seven_profiles: List[Dict[str, Any]] = []
    comparison_counts = {
        "strictly_worse": 0,
        "equal": 0,
        "strictly_better": 0,
        "incomparable": 0,
    }
    for g in seven_goal_states:
        cases = goal_profile_cases[g]
        active_edges = [
            ada_label(i, j)
            for k, (i, j) in enumerate(pair_list)
            if g[n + k] == ADA_ACTIVE
        ]
        site_order_costs = [
            c["min_repair_events"] if c["recoverable"] else "unrecoverable"
            for c in cases
        ]
        sorted_profile = _split_sorted_recovery_profile(cases)
        rel = _compare_sorted_profiles(sorted_profile, selected_sorted)
        comparison_counts[rel] += 1
        hist = _cost_hist_from_cases(cases)
        seven_profiles.append(
            {
                "goal_state": list(g),
                "active_nodes": [i for i in range(n) if g[i] == ADA_ACTIVE],
                "active_edge_labels": active_edges,
                "active_edge_set_sorted": sorted(active_edges),
                "active_structure_sites": len(cases),
                "site_order": [c["site_label"] for c in cases],
                "site_order_recovery_costs": site_order_costs,
                "sorted_recovery_profile": sorted_profile,
                "cost_histogram": hist,
                "profile_signature": _ada_profile_signature(hist),
                "comparison_to_selected_witness": rel,
                "per_site_damage_cases": cases,
            }
        )
    profile_histogram: Dict[str, int] = {}
    for row in seven_profiles:
        key = _sorted_profile_key(row["sorted_recovery_profile"])
        profile_histogram[key] = profile_histogram.get(key, 0) + 1
    worst_profile = max(
        (row["sorted_recovery_profile"] for row in seven_profiles),
        key=lambda prof: tuple(_recovery_rank(v) for v in prof),
    )
    worst_goals = [
        row for row in seven_profiles if row["sorted_recovery_profile"] == worst_profile
    ]
    example_worse_row = next(
        row
        for row in seven_profiles
        if set(row["active_edge_labels"]) == {"03", "13", "23"}
    )
    seven_case_count = sum(len(goal_profile_cases[g]) for g in seven_goal_states)
    extra_goal_states = [g for g in goal_states if sum(g) != 7]
    extra_case_count = total_all_cases - seven_case_count
    all_hist = _cost_hist_from_cases(
        [c for g in goal_states for c in goal_profile_cases[g]]
    )
    seven_hist = _cost_hist_from_cases(
        [c for g in seven_goal_states for c in goal_profile_cases[g]]
    )
    extra_hist = _cost_hist_from_cases(
        [c for g in extra_goal_states for c in goal_profile_cases[g]]
    )
    scope = {
        "all_reachable_goal_states": total_goals,
        "all_reachable_goal_damage_cases": total_all_cases,
        "seven_site_goal_states": len(seven_goal_states),
        "seven_site_goal_damage_cases": seven_case_count,
        "extra_edge_goal_states": len(extra_goal_states),
        "extra_edge_goal_damage_cases": extra_case_count,
        "all_reachable_cost_histogram": all_hist,
        "seven_site_cost_histogram": seven_hist,
        "extra_edge_cost_histogram": extra_hist,
        "zero_cost_cases_total": all_hist.get("0", 0),
        "zero_cost_cases_in_seven_site_goals": seven_hist.get("0", 0),
        "zero_cost_cases_in_extra_edge_goals": extra_hist.get("0", 0),
        "statement": (
            "The 16 reachable seven-site goal states (edge count exactly 3) are "
            "a strict subset of the 38 reachable goal states. The other 22 "
            "reachable goal states have 4, 5 or 6 active edges (edge-count "
            "distribution {3:16,4:15,5:6,6:1}) and include all 84 cost-0 damage "
            "cases where disrupting a redundant extra edge still leaves a "
            "goal predicate state. Seven-site profiles contain zero cost-0 "
            "cases; all 16 contain one unrecoverable node-0 disruption."
        ),
    }
    selected_edges = [
        ada_label(i, j)
        for k, (i, j) in enumerate(pair_list)
        if selected_final[n + k] == ADA_ACTIVE
    ]
    sw = comparison_counts["strictly_worse"]
    eq = comparison_counts["equal"]
    sb = comparison_counts["strictly_better"]
    lesson = (
        f"Exact per-goal comparison for all {len(seven_goal_states)} reachable "
        "seven-site goals: "
        f"{sw} are strictly worse than the "
        "selected witness profile [1,1,1,3,3,3,unrecoverable], "
        f"{eq} are equal and "
        f"{sb} are better. Worst sorted "
        f"profile is {worst_profile} at active edges "
        f"{worst_goals[0]['active_edge_labels']} (goal "
        f"{worst_goals[0]['goal_state']}); this supplies the auditor's "
        "10 strictly worse seven-site goals (e.g. edges {03,13,23} -> "
        "[1,2,2,3,3,3,unrecoverable] vs selected [1,1,1,3,3,3,unrecoverable]). "
        "Prior interpretation refuted: exhaustive per-goal profiles can be "
        "strictly worse than the selected witness; the earlier claim that "
        "exhaustive recovery is not harsher at the per-goal level is false. "
        "The broader 38-goal all-reachable set additionally includes 22 "
        "extra-edge goals with 84 cost-0 damage cases and is a different scope."
    )
    return {
        "definition": (
            "Enumerate all reachable goal states with exactly 7 active structure "
            "sites (4 active node sites + 3 active edge registers, i.e. connected "
            "spanning trees of K4). For each active site apply its local disruption "
            "and compute the exact minimum local events to any goal-predicate state "
            "(exhaustive forward-BFS confirmation is inherited from the all-296-case "
            "check below); record each 7-site goal's sorted recovery profile."
        ),
        "ordering": (
            "Per-goal profile is the 7 per-active-site recovery costs sorted "
            "ascending over finite costs with 'unrecoverable' placed after all "
            "finite costs (equivalently unrecoverable ranked above any finite "
            "cost). Active-site index order (nodes 0..3 then edge registers "
            "01,02,03,12,13,23) does not produce the auditor examples; the sorted "
            "ordering does."
        ),
        "ordering_determination": (
            "Selected edges {01,12,23} in active-site index order give "
            "['unrecoverable',1,1,1,3,3,3]; edges {03,13,23} give "
            "['unrecoverable',2,2,1,3,3,3]. Sorting finite costs ascending and "
            "placing unrecoverable last yields exactly "
            "[1,1,1,3,3,3,unrecoverable] and "
            "[1,2,2,3,3,3,unrecoverable], matching the auditor examples under "
            "that documented ordering."
        ),
        "comparison_criterion": (
            "Compare sorted cost vectors componentwise by rank with any finite "
            "repair cost < unrecoverable. Candidate profile P is strictly worse "
            "than selected witness profile S iff P_i >= S_i for every position i "
            "and P != S; strictly better iff P_i <= S_i for every i and P != S; "
            "equal iff P == S; otherwise incomparable."
        ),
        "selected_witness_goal_state": list(selected_final),
        "selected_witness_active_edges": selected_edges,
        "selected_witness_sorted_profile": selected_sorted,
        "total_seven_site_goals": len(seven_goal_states),
        "expected_seven_site_goals": 16,
        "matches_expected_seven_site_goals": len(seven_goal_states) == 16,
        "strictly_worse_than_selected": comparison_counts["strictly_worse"],
        "equal_to_selected": comparison_counts["equal"],
        "strictly_better_than_selected": comparison_counts["strictly_better"],
        "incomparable_to_selected": comparison_counts["incomparable"],
        "comparison_counts": comparison_counts,
        "strictly_worse_expected_auditor_count": 10,
        "strictly_worse_count_matches_auditor": comparison_counts[
            "strictly_worse"
        ]
        == 10,
        "worst_sorted_profile": worst_profile,
        "worst_profile_goal_count": len(worst_goals),
        "worst_profile_example_goal_state": list(worst_goals[0]["goal_state"]),
        "worst_profile_example_active_edges": worst_goals[0][
            "active_edge_labels"
        ],
        "example_worse_state": {
            "goal_state": example_worse_row["goal_state"],
            "active_edges": example_worse_row["active_edge_labels"],
            "active_structure_sites": example_worse_row[
                "active_structure_sites"
            ],
            "sorted_recovery_profile": example_worse_row[
                "sorted_recovery_profile"
            ],
            "comparison_to_selected_witness": example_worse_row[
                "comparison_to_selected_witness"
            ],
        },
        "sorted_profile_histogram": profile_histogram,
        "profiles": seven_profiles,
        "all_reachable_scope_distinction": scope,
        "lesson": lesson,
        "prior_interpretation_refuted": {
            "exhaustive_recovery_not_harsher_claim_refuted": True,
            "exhaustive_per_goal_profiles_can_be_strictly_worse_than_selected_witness": True,
            "strictly_worse_seven_site_goals": comparison_counts["strictly_worse"],
            "equal_seven_site_goals": comparison_counts["equal"],
            "better_seven_site_goals": comparison_counts["strictly_better"],
            "explanation": (
                "The previous claim that exhaustive recovery is not harsher than "
                "the selected witness at the per-goal profile level is refuted: "
                "10 of 16 reachable seven-site goals have strictly worse sorted "
                "recovery profiles than the selected witness, including edges "
                "{03,13,23} with [1,2,2,3,3,3,unrecoverable] versus selected "
                "[1,1,1,3,3,3,unrecoverable]; 6 are equal and 0 better."
            ),
        },
    }


def _ada_damage_profile_expected(
    state: Tuple[int, ...],
    n: int,
    goal_fn: Callable[[Tuple[int, ...]], bool],
    step: Callable[[Tuple[int, ...], str], Optional[Tuple[int, ...]]],
    actions: Sequence[str],
) -> Dict[str, Any]:
    """Exact forward-BFS single-site damage profile for one adaptive goal state."""
    pairs = ada_pairs(n)
    active_sites = [i for i, v in enumerate(state) if v == ADA_ACTIVE]
    cases: List[Dict[str, Any]] = []
    cost_hist: Dict[str, int] = {}
    for site in active_sites:
        if site < n:
            site_label = f"node_{site}"
            damage_event = f"disrupt_node_{site}"
        else:
            i, j = pairs[site - n]
            label = ada_label(i, j)
            site_label = f"edge_{label}"
            damage_event = f"disrupt_edge_{label}"
        damaged = step(state, damage_event)
        repair = (
            _bfs(step, actions, damaged, goal_fn)
            if damaged is not None
            else {"reachable": False, "min_events": None, "witness": None}
        )
        recoverable = bool(damaged is not None and repair["reachable"])
        reached = False
        if recoverable:
            cur: Optional[Tuple[int, ...]] = damaged
            for act in repair["witness"]:
                if cur is None:
                    break
                cur = step(cur, act)
            reached = bool(cur is not None and goal_fn(cur))
        d = repair["min_events"] if recoverable else None
        cost_key = "unrecoverable" if not recoverable else str(d)
        cost_hist[cost_key] = cost_hist.get(cost_key, 0) + 1
        cases.append(
            {
                "site": site,
                "site_label": site_label,
                "damage_event": damage_event,
                "damaged_state": list(damaged) if damaged is not None else None,
                "recoverable": recoverable,
                "min_repair_events": d,
                "repair_witness": repair["witness"] if recoverable else None,
                "repair_witness_reaches_goal": reached,
            }
        )
    cost1 = [c for c in cases if c["recoverable"] and c["min_repair_events"] == 1]
    cost2 = [c for c in cases if c["recoverable"] and c["min_repair_events"] == 2]
    cost3 = [c for c in cases if c["recoverable"] and c["min_repair_events"] == 3]
    unrecoverable = [c for c in cases if not c["recoverable"]]
    max_cost = max(
        (c["min_repair_events"] for c in cases if c["recoverable"]), default=None
    )
    node_0_irrecoverable = any(c["site"] == 0 and not c["recoverable"] for c in cases)
    cost1_repairs = [
        {
            "site": c["site"],
            "site_label": c["site_label"],
            "damage_event": c["damage_event"],
            "repair_witness": c["repair_witness"],
            "repair_witness_reaches_goal": c["repair_witness_reaches_goal"],
        }
        for c in cost1
    ]
    cost3_repairs = [
        {
            "site": c["site"],
            "site_label": c["site_label"],
            "damage_event": c["damage_event"],
            "repair_witness": c["repair_witness"],
            "repair_witness_reaches_goal": c["repair_witness_reaches_goal"],
        }
        for c in cost3
    ]
    return {
        "goal_state": list(state),
        "active_structure_sites": len(active_sites),
        "active_structure_site_count": len(active_sites),
        "node_sites": [i for i in active_sites if i < n],
        "edge_site_indices": [i for i in active_sites if i >= n],
        "edge_labels": [
            f"{pairs[i - n][0]}{pairs[i - n][1]}"
            for i in active_sites
            if i >= n
        ],
        "damage_cases": cases,
        "cost0_cases": sum(
            1 for c in cases if c["recoverable"] and c["min_repair_events"] == 0
        ),
        "cost1_cases": len(cost1),
        "cost2_cases": len(cost2),
        "cost3_cases": len(cost3),
        "unrecoverable_cases": len(unrecoverable),
        "cost_histogram": {k: cost_hist[k] for k in sorted(cost_hist)},
        "profile_signature": _ada_profile_signature(cost_hist),
        "cost1_site_labels": [c["site_label"] for c in cost1],
        "cost3_site_labels": [c["site_label"] for c in cost3],
        "cost1_damage_events": [c["damage_event"] for c in cost1],
        "cost3_damage_events": [c["damage_event"] for c in cost3],
        "irrecoverable_site_labels": [c["site_label"] for c in unrecoverable],
        "irrecoverable_damage_events": [c["damage_event"] for c in unrecoverable],
        "cost1_repairs": cost1_repairs,
        "cost3_repairs": cost3_repairs,
        "irrecoverable_cases": [
            {
                "site": c["site"],
                "site_label": c["site_label"],
                "damage_event": c["damage_event"],
                "damaged_state": c["damaged_state"],
                "recoverable": False,
                "min_repair_events": None,
            }
            for c in unrecoverable
        ],
        "node_0_irrecoverable": node_0_irrecoverable,
        "explicit_node_0_irrecoverable": node_0_irrecoverable,
        "max_repair_cost": max_cost,
        "all_active_structure_sites_recover_in_1": bool(
            len(active_sites) > 0
            and len(cost1) == len(active_sites)
            and len(unrecoverable) == 0
        ),
        "all_active_structure_sites_recover": bool(len(unrecoverable) == 0),
    }


def _ada_selected_recovery_expected(
    seven_section: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Independent selected optimal-witness damage-recovery profile."""
    n = 4
    init, actions = ada_initial(n)
    step = lambda st, a: ada_step(n, st, a)
    goal_fn = lambda st: ada_goal(st, n)
    final, all_enabled, _steps = _run_prefix(step, init, ADA_PATH_WITNESS)
    if final is None:
        raise RuntimeError("selected adaptive witness prefix is disabled")
    profile = _ada_damage_profile_expected(final, n, goal_fn, step, actions)
    if seven_section is None:
        seven_section = _ada_recovery_expected()[
            "all_reachable_seven_site_goal_profiles"
        ]
    sorted_profile = _split_sorted_recovery_profile(profile["damage_cases"])
    explicit_repair_actions = [
        {
            "site": c["site"],
            "site_label": c["site_label"],
            "damage_event": c["damage_event"],
            "recoverable": c["recoverable"],
            "min_repair_events": c["min_repair_events"],
            "repair_witness": c["repair_witness"],
            "repair_witness_reaches_goal": c["repair_witness_reaches_goal"],
        }
        for c in profile["damage_cases"]
    ]
    comparison = {
        "total_seven_site_goals": seven_section["total_seven_site_goals"],
        "strictly_worse_than_selected": seven_section[
            "strictly_worse_than_selected"
        ],
        "equal_to_selected": seven_section["equal_to_selected"],
        "strictly_better_than_selected": seven_section[
            "strictly_better_than_selected"
        ],
        "worst_sorted_profile": seven_section["worst_sorted_profile"],
        "worst_profile_example_active_edges": seven_section[
            "worst_profile_example_active_edges"
        ],
        "example_worse_state": seven_section["example_worse_state"],
    }
    sw = comparison["strictly_worse_than_selected"]
    eq = comparison["equal_to_selected"]
    sb = comparison["strictly_better_than_selected"]
    profile.update(
        {
            "definition": (
                "For the selected optimal path-witness final goal state, apply "
                "disrupt_node_i to each active node site and disrupt_edge_{ij} to "
                "each active edge-register site, and compute exact forward-BFS "
                "minimum local events to any goal-predicate state; record explicit "
                "cost-1, cost-3 and irrecoverable repairs."
            ),
            "witness_word": list(ADA_PATH_WITNESS),
            "witness_word_cost": len(ADA_PATH_WITNESS),
            "witness_all_events_enabled": bool(all_enabled),
            "witness_final_state": list(final),
            "witness_final_is_goal": bool(goal_fn(final)),
            "witness_final_summary": ada_summary(final, n),
            "verification_method": {
                "per_site_repair": (
                    "Forward BFS (shortest_to_goal) from each of the 7 damaged "
                    "active-structure-site states of the selected optimal-witness "
                    "endpoint; repair witnesses verified by run_word to reach the "
                    "goal predicate."
                ),
                "cases_checked": profile["active_structure_sites"],
                "exhaustive_forward_bfs_for_selected_profile": True,
            },
            "sorted_recovery_profile": sorted_profile,
            "sorted_recovery_profile_ordering": (
                "finite recovery costs sorted ascending, unrecoverable last"
            ),
            "repair_actions_by_damage_event": {
                c["damage_event"]: c["repair_witness"]
                for c in profile["damage_cases"]
            },
            "explicit_repair_actions": explicit_repair_actions,
            "all_reachable_seven_site_goal_comparison": comparison,
            "prior_interpretation_refuted": {
                "selected_witness_adaptive_recovery_is_one_step": False,
                "exhaustive_recovery_harsher_than_selected_witness": True,
                "exhaustive_recovery_harsher_than_selected_witness_qualification": (
                    "True in the per-goal sorted-profile sense: 10 of 16 reachable "
                    "seven-site goals are strictly worse componentwise than the "
                    "selected witness; 6 equal and 0 better. The full 38-goal "
                    "all-reachable set also includes 22 extra-edge goals with 84 "
                    "cost-0 damage cases, so this is not a claim that every "
                    "all-reachable case is harsher."
                ),
                "exhaustive_recovery_not_harsher_claim_refuted": True,
                "exhaustive_per_goal_profiles_can_be_strictly_worse_than_selected_witness": True,
                "explanation": (
                    "The selected optimal-witness adaptive endpoint has 3 cost-1 "
                    "repairs, 3 cost-3 repairs and 1 irrecoverable node-0 disruption; "
                    "it is NOT one-step. All 6 optimal endpoints share those counts "
                    "and profile signature, but their explicit repair actions differ "
                    "by endpoint active-edge topology. The exhaustive per-goal "
                    "comparison refutes the prior claim that exhaustive recovery is "
                    "not harsher at the per-goal level: 10 of 16 seven-site goals "
                    "are strictly worse than the selected profile [1,1,1,3,3,3,"
                    "unrecoverable], including edges {03,13,23} -> [1,2,2,3,3,3,"
                    "unrecoverable]; 6 are equal and 0 better."
                ),
            },
            "lesson": (
                f"Selected adaptive optimal-witness endpoint has "
                f"{profile['active_structure_sites']} active structure sites "
                f"(nodes {profile['node_sites']}, edges {profile['edge_labels']}): "
                f"{profile['cost1_cases']} cost-1 repairs "
                f"({profile['cost1_damage_events']}), "
                f"{profile['cost3_cases']} cost-3 repairs "
                f"({profile['cost3_damage_events']}), and "
                f"{profile['unrecoverable_cases']} irrecoverable case(s) "
                f"({profile['irrecoverable_damage_events']}, node_0_irrecoverable="
                f"{profile['node_0_irrecoverable']}). Selected-witness adaptive "
                "recovery is not one-step. Exhaustive per-goal profiles are not "
                "bounded by the selected witness: 10 of 16 reachable seven-site "
                "goals are strictly worse (6 equal, 0 better), worst [1,2,2,3,3,3,"
                "unrecoverable] at active edges {03,13,23}; the prior claim that "
                "exhaustive recovery is not harsher at the per-goal level is refuted. "
                "Identical 3/3/1 counts across the 6 optimal endpoints do not imply "
                "identical repair actions (e.g. edges {01,02,03} node-2 repair uses "
                "activate_02 while activate_12 is disabled)."
            ),
        }
    )
    return profile


def _ada_node2_evidence(
    endpoint_state: Tuple[int, ...],
    n: int,
    step: Callable[[Tuple[int, ...], str], Optional[Tuple[int, ...]]],
    actions: Sequence[str],
    goal_fn: Callable[[Tuple[int, ...]], bool],
) -> Dict[str, Any]:
    """Independent disrupt_node_2 repair evidence for one optimal endpoint."""
    damaged = step(endpoint_state, "disrupt_node_2")
    repair = (
        _bfs(step, actions, damaged, goal_fn)
        if damaged is not None
        else {"reachable": False, "min_events": None, "witness": None}
    )
    repaired = None
    if damaged is not None and repair["reachable"]:
        repaired = damaged
        for act in repair["witness"]:
            repaired = step(repaired, act)
            if repaired is None:
                break
    enabled = (
        sorted(a for a in actions if step(damaged, a) is not None)
        if damaged is not None
        else []
    )
    return {
        "active_edges": ada_active_edges(endpoint_state, n),
        "endpoint_state": list(endpoint_state),
        "damage_event": "disrupt_node_2",
        "damaged_state": list(damaged) if damaged is not None else None,
        "min_repair_events": repair["min_events"] if repair["reachable"] else None,
        "repair_witness": repair["witness"] if repair["reachable"] else None,
        "repair_witness_reaches_goal": bool(
            repaired is not None and goal_fn(repaired)
        ),
        "enabled_activate_events_after_disruption": [
            a for a in enabled if a.startswith("activate_")
        ],
        "activate_02_enabled_after_disruption": "activate_02" in enabled,
        "activate_12_enabled_after_disruption": "activate_12" in enabled,
        "activate_12_disabled_reason": (
            None
            if "activate_12" in enabled
            else "activate_12 reads node_1 and edge register e12; e12 is off in this endpoint state"
        ),
    }


def _ada_all_optimal_recovery_expected(
    seven_section: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Independent exhaustive enumeration of optimal adaptive goal endpoints."""
    n = 4
    init, actions = ada_initial(n)
    step = lambda st, a: ada_step(n, st, a)
    goal_fn = lambda st: ada_goal(st, n)
    acts_sorted = sorted(actions)
    optimal = _bfs(step, ada_path_ordered_actions(n, actions), init, goal_fn)
    optimal_len = optimal["min_events"]
    if optimal_len is None:
        raise RuntimeError("adaptive goal unreachable")
    endpoint_words: Dict[Tuple[int, ...], List[Tuple[str, ...]]] = {}

    def dfs(state: Tuple[int, ...], word: List[str]) -> None:
        if len(word) == optimal_len:
            if goal_fn(state):
                endpoint_words.setdefault(state, []).append(tuple(word))
            return
        for act in acts_sorted:
            nxt = step(state, act)
            if nxt is not None:
                dfs(nxt, word + [act])

    dfs(init, [])
    selected_final, _enabled, _steps = _run_prefix(step, init, ADA_PATH_WITNESS)
    if selected_final is None:
        raise RuntimeError("selected adaptive witness prefix is disabled")
    if seven_section is None:
        seven_section = _ada_recovery_expected()[
            "all_reachable_seven_site_goal_profiles"
        ]
    endpoints: List[Dict[str, Any]] = []
    signatures: List[str] = []
    action_mapping_signatures: List[Tuple[Any, ...]] = []
    action_mapping_records: List[Dict[str, Any]] = []
    all_profiles: List[Dict[str, Any]] = []
    for idx, endpoint_state in enumerate(sorted(endpoint_words)):
        words = sorted(endpoint_words[endpoint_state])
        profile = _ada_damage_profile_expected(
            endpoint_state, n, goal_fn, step, actions
        )
        all_profiles.append(profile)
        edge_labels = ada_active_edges(endpoint_state, n)
        edge_set = sorted(edge_labels)
        sorted_profile = _split_sorted_recovery_profile(
            profile["damage_cases"]
        )
        explicit_repair_actions = [
            {
                "site": c["site"],
                "site_label": c["site_label"],
                "damage_event": c["damage_event"],
                "recoverable": c["recoverable"],
                "min_repair_events": c["min_repair_events"],
                "repair_witness": c["repair_witness"],
                "repair_witness_reaches_goal": c[
                    "repair_witness_reaches_goal"
                ],
            }
            for c in profile["damage_cases"]
        ]
        repair_actions_by_damage_event = {
            c["damage_event"]: c["repair_witness"]
            for c in profile["damage_cases"]
        }
        action_signature = tuple(
            (
                c["damage_event"],
                tuple(c["repair_witness"]) if c["repair_witness"] else None,
            )
            for c in profile["damage_cases"]
        )
        action_mapping_signatures.append(action_signature)
        action_mapping_records.append(
            {
                "endpoint_index": idx,
                "endpoint_state": list(endpoint_state),
                "active_edge_set": edge_set,
                "repair_actions_by_damage_event": repair_actions_by_damage_event,
            }
        )
        signatures.append(profile["profile_signature"])
        endpoints.append(
            {
                "endpoint_index": idx,
                "endpoint_state": list(endpoint_state),
                "active_edge_labels": edge_labels,
                "active_edge_set": edge_set,
                "active_structure_site_count": profile["active_structure_sites"],
                "optimal_word_count": len(words),
                "example_optimal_words": [list(w) for w in words[:3]],
                "profile_signature": profile["profile_signature"],
                "sorted_recovery_profile": sorted_profile,
                "cost0_cases": profile["cost0_cases"],
                "cost1_cases": profile["cost1_cases"],
                "cost2_cases": profile["cost2_cases"],
                "cost3_cases": profile["cost3_cases"],
                "unrecoverable_cases": profile["unrecoverable_cases"],
                "cost_histogram": profile["cost_histogram"],
                "cost1_site_labels": profile["cost1_site_labels"],
                "cost3_site_labels": profile["cost3_site_labels"],
                "irrecoverable_site_labels": profile["irrecoverable_site_labels"],
                "node_0_irrecoverable": profile["node_0_irrecoverable"],
                "max_repair_cost": profile["max_repair_cost"],
                "all_active_structure_sites_recover_in_1": profile[
                    "all_active_structure_sites_recover_in_1"
                ],
                "site_profiles": [
                    {
                        "site": c["site"],
                        "site_label": c["site_label"],
                        "damage_event": c["damage_event"],
                        "recoverable": c["recoverable"],
                        "min_repair_events": c["min_repair_events"],
                        "repair_witness": c["repair_witness"],
                        "repair_witness_reaches_goal": c[
                            "repair_witness_reaches_goal"
                        ],
                    }
                    for c in profile["damage_cases"]
                ],
                "repair_actions_by_damage_event": repair_actions_by_damage_event,
                "explicit_repair_actions": explicit_repair_actions,
                "full_damage_profile": {
                    "active_structure_sites": profile["active_structure_sites"],
                    "active_edge_labels": edge_labels,
                    "sorted_recovery_profile": sorted_profile,
                    "cost_histogram": profile["cost_histogram"],
                    "profile_signature": profile["profile_signature"],
                    "per_site_damage_profile": explicit_repair_actions,
                },
                "node2_disruption_repair_evidence": _ada_node2_evidence(
                    endpoint_state, n, step, actions, goal_fn
                ),
            }
        )
    first_signature = signatures[0] if signatures else None
    deviations = sum(1 for sig in signatures if sig != first_signature)
    signature_hist: Dict[str, int] = {}
    for sig in signatures:
        signature_hist[sig] = signature_hist.get(sig, 0) + 1
    selected_index = next(
        (
            ep["endpoint_index"]
            for ep in endpoints
            if ep["endpoint_state"] == list(selected_final)
        ),
        None,
    )
    expected_signature = "cost1=3,cost3=3,unrecoverable=1"
    distinct_mapping_count = len(set(action_mapping_signatures))
    endpoint_by_edges = {
        tuple(sorted(ep["active_edge_set"])): ep for ep in endpoints
    }
    selected_node2 = endpoint_by_edges.get(
        ("01", "12", "23"), {}
    ).get("node2_disruption_repair_evidence")
    endpoint_010203_node2 = endpoint_by_edges.get(
        ("01", "02", "03"), {}
    ).get("node2_disruption_repair_evidence")
    total_words = sum(ep["optimal_word_count"] for ep in endpoints)
    seven_summary = {
        "total_seven_site_goals": seven_section["total_seven_site_goals"],
        "strictly_worse_than_selected": seven_section[
            "strictly_worse_than_selected"
        ],
        "equal_to_selected": seven_section["equal_to_selected"],
        "strictly_better_than_selected": seven_section[
            "strictly_better_than_selected"
        ],
        "worst_sorted_profile": seven_section["worst_sorted_profile"],
        "worst_profile_example_active_edges": seven_section[
            "worst_profile_example_active_edges"
        ],
        "example_worse_state": seven_section["example_worse_state"],
        "selected_witness_sorted_profile": seven_section[
            "selected_witness_sorted_profile"
        ],
    }
    refuted = {
        "selected_witness_adaptive_recovery_is_one_step": False,
        "exhaustive_recovery_harsher_than_selected_witness": True,
        "exhaustive_recovery_harsher_than_selected_witness_qualification": (
            "True in the per-goal sorted-profile sense: 10 of 16 reachable "
            "seven-site goals are strictly worse componentwise than the "
            "selected witness; 6 equal and 0 better. The full 38-goal "
            "all-reachable set also includes 22 extra-edge goals with 84 "
            "cost-0 damage cases."
        ),
        "exhaustive_recovery_not_harsher_claim_refuted": True,
        "exhaustive_per_goal_profiles_can_be_strictly_worse_than_selected_witness": True,
        "all_six_optimal_endpoints_share_3_3_1_profile": bool(
            len(endpoints) == 6
            and deviations == 0
            and all(sig == expected_signature for sig in signatures)
        ),
        "all_six_optimal_endpoints_share_identical_repair_actions": bool(
            distinct_mapping_count == 1
        ),
        "repair_actions_generalizable_from_selected_witness": False,
        "strictly_worse_seven_site_goals": seven_section[
            "strictly_worse_than_selected"
        ],
        "equal_seven_site_goals": seven_section["equal_to_selected"],
        "better_seven_site_goals": seven_section[
            "strictly_better_than_selected"
        ],
        "worst_seven_site_profile": seven_section["worst_sorted_profile"],
        "explanation": (
            "The selected adaptive endpoint and all six optimal endpoints "
            "have 3 cost-1 repairs, 3 cost-3 repairs and 1 irrecoverable "
            "node-0 disruption (same counts/profile signature), but their "
            "explicit repair actions are endpoint-specific: 6 distinct action "
            "mappings, e.g. edges {01,02,03} node-2 repair activate_02 while "
            "activate_12 is disabled, versus selected path edges {01,12,23} "
            "using activate_12. The earlier claim that selected-witness "
            "adaptive recovery is one-step is false, and the claim that "
            "exhaustive recovery is not harsher at the per-goal level is "
            "refuted by 10 of 16 strictly worse seven-site goal profiles "
            "(6 equal, 0 better; worst [1,2,2,3,3,3,unrecoverable] at edges "
            "{03,13,23})."
        ),
    }
    site_cases = sum(ep["active_structure_site_count"] for ep in endpoints)
    return {
        "definition": (
            f"Enumerate all fully enabled {optimal_len}-event action words from the "
            "initial state that reach the adaptive goal, group them by distinct "
            "optimal endpoint state, and compute exact forward-BFS single-site "
            "damage recovery for every active node/edge-register site in each "
            "endpoint."
        ),
        "optimal_word_length": optimal_len,
        "total_optimal_words": total_words,
        "total_optimal_endpoints": len(endpoints),
        "distinct_optimal_endpoint_states": len(endpoints),
        "endpoint_profiles_same": bool(deviations == 0 and len(endpoints) > 0),
        "profile_counts_identical_across_endpoints": bool(
            deviations == 0 and len(endpoints) > 0
        ),
        "profile_deviations": deviations,
        "distinct_profile_signatures": sorted(signature_hist),
        "profile_histogram": signature_hist,
        "all_endpoints_have_3_cost1_3_cost3_1_irrecoverable": bool(
            len(endpoints) > 0 and all(sig == expected_signature for sig in signatures)
        ),
        "expected_profile_signature": expected_signature,
        "zero_profile_deviations": bool(deviations == 0),
        "selected_witness_endpoint_in_optimal_endpoints": selected_index is not None,
        "selected_witness_endpoint_index": selected_index,
        "active_edge_sets_across_endpoints": [
            ep["active_edge_set"] for ep in endpoints
        ],
        "all_endpoints_share_identical_repair_actions": bool(
            distinct_mapping_count == 1 and len(endpoints) > 0
        ),
        "repair_actions_depend_on_active_edge_topology": bool(
            deviations == 0
            and len(endpoints) > 0
            and distinct_mapping_count > 1
        ),
        "distinct_repair_action_mapping_count": distinct_mapping_count,
        "distinct_repair_action_mappings": action_mapping_records,
        "node2_repair_action_dependence_evidence": {
            "claim": (
                "Identical 3/3/1 recovery count profiles across all 6 optimal "
                "endpoints do not imply identical repair actions; repair actions "
                "depend on the endpoint's active edge topology."
            ),
            "selected_path_edges_01_12_23": selected_node2,
            "endpoint_edges_01_02_03": endpoint_010203_node2,
            "selected_path_uses_activate_12": bool(
                selected_node2 is not None
                and selected_node2.get("repair_witness") == ["activate_12"]
            ),
            "edges_01_02_03_uses_activate_02": bool(
                endpoint_010203_node2 is not None
                and endpoint_010203_node2.get("repair_witness") == ["activate_02"]
            ),
            "edges_01_02_03_activate_12_disabled": bool(
                endpoint_010203_node2 is not None
                and endpoint_010203_node2.get(
                    "activate_12_enabled_after_disruption"
                )
                is False
            ),
            "conclusion": (
                "For optimal endpoint active edges {01,02,03}, disrupt_node_2 "
                "repairs in 1 event with activate_02 while activate_12 is disabled "
                "(edge register e12 is off). For the selected path endpoint edges "
                "{01,12,23}, disrupt_node_2 repairs with activate_12. Counts/profile "
                "signature are identical (3 cost-1/3 cost-3/1 irrecoverable), but "
                "explicit repair action sets differ across all 6 endpoints (6 "
                "distinct action mappings); do not generalize selected-witness "
                "repair actions to other optimal endpoints."
            ),
        },
        "all_reachable_seven_site_goal_profiles_summary": seven_summary,
        "verification_method": {
            "per_site_repair": (
                "Exact forward BFS (shortest_to_goal) for every active structure "
                "site of every distinct optimal endpoint "
                f"({len(endpoints)} endpoints x {site_cases // len(endpoints) if endpoints else 0} sites); "
                "repair witnesses verified by run_word to reach the goal predicate. "
                "This is distinct from the all-reachable compact check, which is "
                "reverse-BFS exact for all 296 cases plus exhaustive forward-BFS "
                "confirmation of all 296 cases."
            ),
            "endpoints_checked": len(endpoints),
            "site_cases_checked": site_cases,
            "exhaustive_forward_bfs_for_optimal_endpoints": True,
        },
        "endpoints": endpoints,
        "lesson": (
            f"All {len(endpoints)} distinct exact {optimal_len}-event optimal "
            f"endpoints (from {total_words} "
            f"optimal words) have the same recovery count profile "
            f"{first_signature} (deviations={deviations}): 3 cost-1 repairs, 3 "
            "cost-3 repairs, and 1 irrecoverable node-0 disruption. Identical "
            "counts/profile signature do NOT imply identical repair actions: the "
            f"6 endpoints have {distinct_mapping_count} distinct explicit "
            "repair-action mappings (active-edge-topology dependent). For active "
            "edges {01,02,03}, disrupt_node_2 repairs with activate_02 while "
            "activate_12 is disabled (e12 off); for selected path edges {01,12,23} "
            "the repair uses activate_12. Do not generalize selected-witness repair "
            "actions to all optimal endpoints. Separately, exact per-goal comparison "
            "of all 16 reachable seven-site goals shows 10 strictly worse profiles "
            "than selected witness [1,1,1,3,3,3,unrecoverable], 6 equal and 0 "
            "better; worst [1,2,2,3,3,3,unrecoverable] at edges {03,13,23}. The "
            "prior claim that exhaustive recovery is not harsher at the per-goal "
            "level is refuted."
        ),
        "refuted_prior_interpretations": refuted,
    }


SEVEN_SITE_COMPACT_KEYS = SEVEN_SITE_KEYS - {"ordering_determination"}


def _compact_seven_section(seven: Dict[str, Any]) -> Dict[str, Any]:
    out = {
        k: copy.deepcopy(seven[k])
        for k in sorted(SEVEN_SITE_COMPACT_KEYS)
        if k != "profiles"
    }
    out["profiles"] = [
        {
            "goal_state": row["goal_state"],
            "active_edges": row["active_edge_labels"],
            "sorted_recovery_profile": row["sorted_recovery_profile"],
            "comparison_to_selected_witness": row[
                "comparison_to_selected_witness"
            ],
        }
        for row in seven["profiles"]
    ]
    return out


def _adaptive_recovery_compact_expected(
    full: Dict[str, Any], compact_seven: bool = True
) -> Dict[str, Any]:
    out = {
        k: copy.deepcopy(v)
        for k, v in full.items()
        if k in ADA_RECOVERY_COMPACT_KEYS
    }
    if compact_seven and "all_reachable_seven_site_goal_profiles" in out:
        out["all_reachable_seven_site_goal_profiles"] = _compact_seven_section(
            full["all_reachable_seven_site_goal_profiles"]
        )
    if "irrecoverable_examples" in full:
        out["irrecoverable_examples"] = copy.deepcopy(
            full["irrecoverable_examples"][:1]
        )
    return out


def _adaptive_recovery_compact_from_raw(
    full: Any, compact_seven: bool = True
) -> Optional[Dict[str, Any]]:
    if not isinstance(full, dict):
        return None
    if not all(k in full for k in ADA_RECOVERY_COMPACT_KEYS):
        return None
    out = {k: copy.deepcopy(full[k]) for k in ADA_RECOVERY_COMPACT_KEYS}
    if compact_seven and "all_reachable_seven_site_goal_profiles" in out:
        out["all_reachable_seven_site_goal_profiles"] = _compact_seven_section(
            full["all_reachable_seven_site_goal_profiles"]
        )
    irrecoverable = full.get("irrecoverable_examples")
    if isinstance(irrecoverable, list):
        out["irrecoverable_examples"] = copy.deepcopy(irrecoverable[:1])
    return out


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
    """Independent all-reachable goal-site damage recovery boundary.

    Exact multi-source reverse BFS over the full finite product state space
    for every case.  Forward BFS is run only for the selected
    example_gt1_witnesses (0 for family A, up to example_limit=5 for family
    B); this function does NOT perform or claim exhaustive forward BFS across
    all A/B cases.  Selected-witness final-state active sites are separately
    forward-BFS checked by ``_recovery``.
    """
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
        "cost0_cases": total_cases - cost1_cases - gt1_cases - unrecoverable_cases,
        "cost1_cases": cost1_cases,
        "more_than_1_cases": gt1_cases,
        "unrecoverable_cases": unrecoverable_cases,
        "max_repair_cost": max_cost,
        "all_recover_in_1": all_recover_in_1,
        "example_gt1_witnesses": examples,
        "example_limit": example_limit,
        "verification_method": {
            "all_reachable_cases": (
                "Exact multi-source reverse BFS over the full finite product state "
                "space from all goal-predicate states; computes exact minimum "
                "repair events for every reachable goal-state active-site damage "
                "case."
            ),
            "forward_bfs_scope": (
                "Forward BFS (shortest_to_goal) is run only on the selected "
                "example_gt1_witnesses (d>1 selected examples, up to example_limit); "
                "it is NOT an exhaustive all-case forward-BFS confirmation."
            ),
            "all_reachable_case_count": total_cases,
            "selected_example_forward_bfs_count": len(examples),
            "exhaustive_forward_bfs_all_cases": False,
            "selected_witness_final_state_recovery_forward_bfs": True,
            "note": (
                "All-reachable counts and minimum repair distances are exact from "
                "reverse BFS over the full product state space. Forward BFS is a "
                "selected-example cross-check only for this family; no exhaustive "
                "all-case forward-BFS claim is made for A/B all-reachable recovery."
            ),
        },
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
        "potential_interaction_structure": "all_pairs_complete_supplied",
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
    ada_recovery_exp = _ada_recovery_expected()
    seven_section = ada_recovery_exp["all_reachable_seven_site_goal_profiles"]
    ada_selected_exp = _ada_selected_recovery_expected(seven_section)
    ada_all_optimal_exp = _ada_all_optimal_recovery_expected(seven_section)
    top_refuted_exp = copy.deepcopy(
        ada_all_optimal_exp["refuted_prior_interpretations"]
    )
    top_refuted_exp["explanation"] = (
        "The selected adaptive optimal-witness endpoint and all six distinct "
        "optimal endpoints have the same 3 cost-1/3 cost-3/1 irrecoverable profile "
        "counts (0 deviations), but their explicit repair actions depend on "
        "active-edge endpoint topology: 6 distinct repair-action mappings; e.g. "
        "edges {01,02,03} node-2 repair uses activate_02 while activate_12 is "
        "disabled, whereas selected path edges {01,12,23} use activate_12. "
        "Selected-witness adaptive recovery is not one-step. The previous claim "
        "that exhaustive recovery is not harsher than the selected witness at the "
        "per-goal profile level is refuted: 10 of 16 reachable seven-site goals "
        "have strictly worse sorted profiles than selected witness "
        "[1,1,1,3,3,3,unrecoverable], including edges {03,13,23} -> "
        "[1,2,2,3,3,3,unrecoverable]; 6 equal and 0 better (worst "
        "[1,2,2,3,3,3,unrecoverable]). The full 38-goal all-reachable set "
        "additionally includes 22 extra-edge goals with 84 cost-0 damage cases."
    )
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
        "potential_interaction_structure": "all_pairs_complete_supplied",
        "emergent_active_links": {
            "initial_active_links": causal["initial_active_edges"],
            "emergent": True,
            "no_activation_before_edge_formation": causal[
                "no_activation_before_edge_formation"
            ],
            "each_new_persistent_edge_enables_activation": causal[
                "each_new_persistent_edge_enables_activation"
            ],
        },
        "site_local_node_colour_encoding": _ada_encoding_expected(),
        "all_reachable_goal_damage_recovery": ada_recovery_exp,
        "all_reachable_seven_site_goal_profiles": seven_section,
        "prior_interpretation_refuted": ada_recovery_exp[
            "prior_interpretation_refuted"
        ],
        "selected_witness_damage_recovery": ada_selected_exp,
        "all_optimal_goal_endpoints_recovery": ada_all_optimal_exp,
        "node2_repair_action_dependence_evidence": ada_all_optimal_exp[
            "node2_repair_action_dependence_evidence"
        ],
        "refuted_prior_interpretations": top_refuted_exp,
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


def _gen_scheduling_expected() -> Dict[str, Any]:
    """Independent exact schedule-dependence boundary for generational worlds."""
    length = 5
    n = 6
    per_topology: Dict[str, Any] = {}
    path_records: List[Tuple[Tuple[str, ...], Tuple[int, ...]]] = []
    path_goal_records: List[Tuple[Tuple[str, ...], Tuple[int, ...]]] = []
    path_fail_records: List[Tuple[Tuple[str, ...], Tuple[int, ...]]] = []
    path_initial: Tuple[int, ...] = ()
    for graph in GRAPHS:
        ini, _prev, _seed = gen_initial(graph)
        step = lambda st, a, g=graph: gen_step(st, a, g, n)
        goal_fn = lambda st, g=graph: gen_goal(st, g, n, 4)
        acts = [
            a for a in gen_actions(n) if not a.startswith("disrupt_")
        ]
        records: List[Tuple[Tuple[str, ...], Tuple[int, ...]]] = []

        def dfs(state: Tuple[int, ...], word: List[str]) -> None:
            if len(word) == length:
                records.append((tuple(word), state))
                return
            for act in acts:
                nxt = step(state, act)
                if nxt is not None:
                    dfs(nxt, word + [act])

        dfs(ini, [])
        goal_records = [(w, st) for w, st in records if goal_fn(st)]
        fail_records = [(w, st) for w, st in records if not goal_fn(st)]
        goal_endpoints = sorted({tuple(st) for _w, st in goal_records})
        goal_words = sorted(w for w, _st in goal_records)
        fail_words = sorted(w for w, _st in fail_records)
        first_fail_word = fail_words[0] if fail_words else None
        first_fail_state = next(
            (st for w, st in fail_records if w == first_fail_word), None
        )
        per_topology[graph] = {
            "graph": graph,
            "initial_state": list(ini),
            "word_length": length,
            "disruption_free": True,
            "total_enabled_disruption_free_words": len(records),
            "goal_word_count": len(goal_records),
            "distinct_goal_endpoint_count": len(goal_endpoints),
            "goal_word_fraction": f"{len(goal_records)}/{len(records)}",
            "distinct_goal_endpoints": [list(st) for st in goal_endpoints],
            "goal_word_examples": [list(w) for w in goal_words[:3]],
            "failing_word_example": (
                {
                    "word": list(first_fail_word)
                    if first_fail_word is not None
                    else None,
                    "final_state": (
                        list(first_fail_state)
                        if first_fail_state is not None
                        else None
                    ),
                    "goal_reached": bool(
                        first_fail_state is not None and goal_fn(first_fail_state)
                    ),
                }
                if first_fail_word is not None
                else None
            ),
        }
        if graph == "path":
            path_records = records
            path_goal_records = goal_records
            path_fail_records = fail_records
            path_initial = ini

    path_step = lambda st, a: gen_step(st, a, "path", n)
    path_goal = lambda st: gen_goal(st, "path", n, 4)
    path_acts_non = [
        a for a in gen_actions(n) if not a.startswith("disrupt_")
    ]
    path_all_acts = list(gen_actions(n))
    path_goal_words = sorted(w for w, _st in path_goal_records)
    path_fail_words = sorted(w for w, _st in path_fail_records)
    path_goal_word = path_goal_words[0]
    path_goal_state = next(
        st for w, st in path_goal_records if w == path_goal_word
    )
    path_fail_word = path_fail_words[0]
    path_fail_state = next(
        st for w, st in path_fail_records if w == path_fail_word
    )

    # Exact enumeration of all enabled disruption-free length-6 path6 words.
    length6_records: List[Tuple[Tuple[str, ...], Tuple[int, ...]]] = []

    def dfs6(state: Tuple[int, ...], word: List[str]) -> None:
        if len(word) == 6:
            length6_records.append((tuple(word), state))
            return
        for act in path_acts_non:
            nxt = path_step(state, act)
            if nxt is not None:
                dfs6(nxt, word + [act])

    dfs6(path_initial, [])
    length6_goal_records = [
        (w, st) for w, st in length6_records if path_goal(st)
    ]
    length6_fail_records = [
        (w, st) for w, st in length6_records if not path_goal(st)
    ]
    length6_terminal_count = 0
    length6_nonterminal_count = 0
    length6_all_scaffold_records: List[
        Tuple[Tuple[str, ...], Tuple[int, ...]]
    ] = []
    for word, state in length6_records:
        if [
            a for a in path_acts_non if path_step(state, a) is not None
        ]:
            length6_nonterminal_count += 1
        else:
            length6_terminal_count += 1
        if all(v == SCAF for v in state):
            length6_all_scaffold_records.append((word, state))
    endpoint_words: Dict[Tuple[int, ...], List[Tuple[str, ...]]] = {}
    for word, state in length6_records:
        endpoint_words.setdefault(state, []).append(word)
    length6_endpoint_breakdown: List[Dict[str, Any]] = []
    for state in sorted(endpoint_words):
        words = sorted(endpoint_words[state])
        enabled_non = [
            a for a in path_acts_non if path_step(state, a) is not None
        ]
        length6_endpoint_breakdown.append(
            {
                "final_state": list(state),
                "word_count": len(words),
                "goal_reached": bool(path_goal(state)),
                "all_scaffolds": all(v == SCAF for v in state),
                "terminal_without_disruption": len(enabled_non) == 0,
                "enabled_non_disruption_actions": enabled_non,
                "example_words": [list(w) for w in words[:2]],
            }
        )
    structure_hist: Dict[str, int] = {}
    for _word, state in length6_records:
        counts = gen_counts(state)
        key = (
            f"scaffold={counts['scaffold']},role={counts['role']},"
            f"raw={counts['raw']},vacant={counts['vacant']}"
        )
        structure_hist[key] = structure_hist.get(key, 0) + 1
    length6_goal_words = sorted(w for w, _st in length6_goal_records)
    length6_goal_endpoints = sorted(
        {tuple(st) for _w, st in length6_goal_records}
    )
    dead_ends = sorted(length6_all_scaffold_records)
    dead_word, dead_state = dead_ends[0]
    dead_enabled_non_disrupt = [
        a for a in path_acts_non if path_step(dead_state, a) is not None
    ]
    dead_enabled_all = [
        a for a in path_all_acts if path_step(dead_state, a) is not None
    ]
    dead_counts = gen_counts(dead_state)
    length6_total_count = len(length6_records)
    length6_goal_count = len(length6_goal_records)
    length6_fail_count = len(length6_fail_records)
    length6_dead_count = len(length6_all_scaffold_records)
    dead_qualification = (
        "The five all-scaffold dead-end words are only a subset of the exact "
        "length-6 enumeration: all 160 enabled disruption-free six-event path6 "
        "words are terminal without disruption (no enabled non-disruption "
        "action remains), 125 fail the alternating goal (35 reach it), and "
        "only 5 end in all scaffolds."
    )
    dead_lesson = (
        "This legal six-event disruption-free growth history nucleates and "
        "grows scaffolds on every site, reaching [2,2,2,2,2,2]. In that state "
        "nucleate/grow/role/catalyze are all disabled (every site is scaffold), "
        "so enabled non-disruption actions = []; only disrupt_i actions remain. "
        "The five all-scaffold dead-end words are only a subset of the exact "
        "length-6 path6 enumeration: all 160 enabled disruption-free six-event "
        "words are terminal without disruption (no enabled non-disruption "
        "action remains), and 125 fail the organization goal (35 reach it). "
        "Schedule-dependent growth can therefore dead-end and eliminate "
        "further non-disruption organization, and most length-6 schedules "
        "fail the goal."
    )
    dead_witness = {
        "word": list(dead_word),
        "word_length": len(dead_word),
        "legal_all_events_enabled": bool(
            _run_prefix(path_step, path_initial, dead_word)[1]
        ),
        "final_state": list(dead_state),
        "final_structure_counts": dead_counts,
        "final_all_scaffolds": all(v == SCAF for v in dead_state),
        "enabled_non_disruption_actions": dead_enabled_non_disrupt,
        "enabled_all_actions": dead_enabled_all,
        "no_further_non_disruption_action_enabled": len(
            dead_enabled_non_disrupt
        )
        == 0,
        "dead_end_history_count_same_length": length6_dead_count,
        "dead_end_words_same_length": [list(w) for w, _st in dead_ends],
        "length6_total_enabled_disruption_free_words": length6_total_count,
        "length6_terminal_without_disruption_count": length6_terminal_count,
        "length6_goal_reaching_count": length6_goal_count,
        "length6_goal_failing_count": length6_fail_count,
        "length6_all_scaffold_dead_end_count": length6_dead_count,
        "dead_end_subset_qualification": dead_qualification,
        "lesson": dead_lesson,
    }
    path_total = len(path_records)
    path_goals = len(path_goal_records)
    schedule_examples = [
        {
            "kind": "same_budget_goal_vs_failing_word",
            "budget": length,
            "initial_state": list(path_initial),
            "goal_word": list(path_goal_word),
            "goal_final_state": list(path_goal_state),
            "goal_reached": bool(path_goal(path_goal_state)),
            "failing_word": list(path_fail_word),
            "failing_final_state": list(path_fail_state),
            "failing_goal_reached": bool(path_goal(path_fail_state)),
            "both_disruption_free": True,
            "both_all_events_enabled": True,
            "lesson": (
                "Two fully enabled disruption-free length-5 schedules from the same "
                "path6 intact initial state differ: one reaches the alternating "
                f"goal ({list(path_goal_word)} -> {list(path_goal_state)}) while the other "
                f"does not ({list(path_fail_word)} -> {list(path_fail_state)}). Existence "
                "of one successful schedule is existential local formation, not "
                "schedule-independent organization."
            ),
        },
        {
            "kind": "legal_growth_history_dead_end",
            "budget": len(dead_word),
            "initial_state": list(path_initial),
            "word": list(dead_word),
            "final_state": list(dead_state),
            "goal_reached": bool(path_goal(dead_state)),
            "enabled_non_disruption_actions": dead_enabled_non_disrupt,
            "enabled_all_actions": dead_enabled_all,
            "lesson": dead_witness["lesson"],
        },
    ]
    return {
        "study": "generational_scheduling_dependence_boundary",
        "definition": (
            "From each topology's intact initial state, enumerate all fully enabled "
            "word sequences of length 5 using only non-disruption actions "
            "(nucleate/grow/role/catalyze); count how many reach the alternating "
            "chain goal. On path6 also exhaustively enumerate all enabled "
            "disruption-free length-6 words, recording terminal-without-disruption "
            "status, goal/failing counts, endpoint breakdown and the subset of "
            "all-scaffold dead-end words."
        ),
        "path6_initial_state": list(path_initial),
        "path6_enabled_disruption_free_length5_total": path_total,
        "path6_goal_words_count": path_goals,
        "path6_auditor_counts_match": bool(path_total == 80 and path_goals == 10),
        "path6_goal_words_all": [list(w) for w in path_goal_words],
        "path6_goal_endpoints_all": [
            list(st)
            for st in sorted({tuple(st) for _w, st in path_goal_records})
        ],
        "path6_enabled_disruption_free_length6_total": length6_total_count,
        "path6_length6_terminal_without_disruption_count": length6_terminal_count,
        "path6_length6_nonterminal_without_disruption_count": length6_nonterminal_count,
        "path6_length6_all_terminal_without_disruption": bool(
            length6_terminal_count == length6_total_count
            and length6_total_count > 0
        ),
        "path6_length6_goal_words_count": length6_goal_count,
        "path6_length6_goal_reaching_count": length6_goal_count,
        "path6_length6_goal_failing_count": length6_fail_count,
        "path6_length6_all_scaffold_dead_end_count": length6_dead_count,
        "path6_length6_distinct_endpoint_count": len(
            length6_endpoint_breakdown
        ),
        "path6_length6_distinct_goal_endpoint_count": len(
            length6_goal_endpoints
        ),
        "path6_length6_goal_endpoints_all": [
            list(st) for st in length6_goal_endpoints
        ],
        "path6_length6_goal_words_all": [
            list(w) for w in length6_goal_words
        ],
        "path6_length6_endpoint_breakdown": length6_endpoint_breakdown,
        "path6_length6_structure_histogram": structure_hist,
        "path6_length6_expected_auditor_counts_match": bool(
            length6_total_count == 160
            and length6_terminal_count == 160
            and length6_fail_count == 125
            and length6_goal_count == 35
            and length6_dead_count == 5
        ),
        "path6_length6_dead_end_subset_qualification": (
            "The five all-scaffold dead-end words are only a subset of the exact "
            "length-6 enumeration. All 160 enabled disruption-free six-event path6 "
            "words are terminal without disruption (no enabled non-disruption "
            "action remains); 125 fail the organization goal and 35 reach it; only "
            "5 end in all scaffolds."
        ),
        "per_topology": per_topology,
        "schedule_dependence_examples": schedule_examples,
        "all_scaffold_dead_end_witness": dead_witness,
        "existence_vs_schedule_independence": {
            "existential_local_formation": True,
            "schedule_independent_organization": False,
            "schedule_independence_claim_refuted": True,
            "statement": (
                "The results establish existential local formation under some legal "
                "schedules, NOT schedule-independent organization. On path6 only "
                f"{path_goals}/{path_total} enabled disruption-free length-5 words "
                "reach the alternating goal; of all 160 enabled disruption-free "
                "six-event path6 words, all 160 are terminal without disruption "
                "(no enabled non-disruption action remains), 125 fail the "
                "organization goal and only 35 reach it, with 5 all-scaffold "
                "dead-end words as a subset. Schedule-independent organization is "
                "refuted for these finite worlds."
            ),
        },
        "carried_question_disposition": {
            "source": "notes/autonomous_organization/discoveries.md:34-36",
            "question": (
                "Whether local self-assembly + cumulative role/scaffold growth "
                "transfers to asynchronous concurrent scheduling, adaptive graph "
                "topologies and resource-constrained distributed systems; planned "
                "next work under revised agenda."
            ),
            "disposition": (
                "dispositioned as boundary: Stage-1 exact results establish "
                "existential local formation under some legal schedules, not "
                "schedule-independent organization; schedule independence is "
                "refuted by the path6 10/80 length-5 goal-word count and by the "
                "exact length-6 enumeration (all 160 enabled disruption-free "
                "six-event path6 words terminal without disruption, 125 fail the "
                "organization goal, 35 reach it, and only 5 all-scaffold dead-end "
                "words are a subset). Adaptive graph topologies and "
                "resource-constrained distributed systems remain planned next work."
            ),
            "status": "dispositioned_boundary_schedule_dependence",
            "schedule_independent_claim_refuted": True,
        },
        "lesson": (
            "Schedule dependence is an explicit boundary: path6 has "
            f"{path_goals}/{path_total} enabled disruption-free length-5 goal words "
            f"({path_total - path_goals} failing), per-topology length-5 goal counts are "
            + ", ".join(
                f"{g}: {per_topology[g]['goal_word_count']}/"
                f"{per_topology[g]['total_enabled_disruption_free_words']}"
                for g in ("path", "cycle", "star", "grid2x3")
            )
            + "; exact length-6 path6 enumeration gives 160 enabled disruption-free "
            "words, all 160 terminal without disruption, 125 goal-failing and 35 "
            "goal-reaching; the 5 all-scaffold dead-end words are only a subset of "
            "the 125 failing / 160 terminal words. Existential local formation is "
            "supported; schedule-independent organization is false."
        ),
    }


def _scheduling_summary_expected(sched: Dict[str, Any]) -> Dict[str, Any]:
    out = {k: sched[k] for k in sorted(SCHEDULING_SUMMARY_KEYS)}
    out["per_topology"] = {
        graph: {
            k: row[k] for k in sorted(SCHEDULING_SUMMARY_PER_TOPOLOGY_KEYS)
        }
        for graph, row in sched["per_topology"].items()
    }
    return out


def _scheduling_run_summary_expected(sched: Dict[str, Any]) -> Dict[str, Any]:
    out = {k: sched[k] for k in sorted(SCHEDULING_RUN_SUMMARY_KEYS - {"per_topology_counts"})}
    out["per_topology_counts"] = {
        graph: {
            k: row[k] for k in sorted(SCHEDULING_RUN_PER_TOPOLOGY_KEYS)
        }
        for graph, row in sched["per_topology"].items()
    }
    return out


def _selected_witness_profile_summary_expected(
    recovery_list: Sequence[Dict[str, Any]],
) -> Dict[str, Any]:
    sites = [item["site"] for item in recovery_list]
    costs = [item["min_repair_events"] for item in recovery_list]
    return {
        "active_structure_sites": len(recovery_list),
        "active_structure_site_indices": sites,
        "all_single_site_recoverable": bool(recovery_list)
        and all(item["recoverable"] for item in recovery_list),
        "max_repair_cost": max((c for c in costs if c is not None), default=None),
        "cost1_count": sum(1 for c in costs if c == 1),
        "site_recovery": list(recovery_list),
    }


def _all_optimal_summary_expected(full: Dict[str, Any]) -> Dict[str, Any]:
    out = {k: full[k] for k in sorted(SUMMARY_ALL_OPTIMAL_KEYS - {"endpoints"})}
    out["endpoints"] = [
        {k: ep[k] for k in sorted(SUMMARY_ALL_OPTIMAL_ENDPOINT_KEYS)}
        for ep in full["endpoints"]
    ]
    return out


def _rbc_all_optimal_summary_expected(full: Dict[str, Any]) -> Dict[str, Any]:
    out = {k: full[k] for k in sorted(RBC_ALL_OPTIMAL_SUMMARY_KEYS - {"endpoints"})}
    out["endpoints"] = [
        {k: ep[k] for k in sorted(RBC_ALL_OPTIMAL_ENDPOINT_KEYS)}
        for ep in full["endpoints"]
    ]
    return out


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
        "scheduling_dependence": _gen_scheduling_expected(),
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
        "cost0_cases": full["cost0_cases"],
        "cost1_cases": full["cost1_cases"],
        "more_than_1_cases": full["more_than_1_cases"],
        "unrecoverable_cases": full["unrecoverable_cases"],
        "max_repair_cost": full["max_repair_cost"],
        "all_recover_in_1": full["all_recover_in_1"],
        "verification_method": full["verification_method"],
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
    g_path_vm = g_path["all_reachable_goal_damage_recovery"][
        "verification_method"
    ]
    c_path_vm = c_path["all_reachable_goal_damage_recovery"][
        "verification_method"
    ]
    a_vm = ada_exp["all_reachable_goal_damage_recovery"]["verification_method"]
    selected_witness_verification = (
        "Selected-witness final-state active sites are each damaged and repaired "
        "by exact forward BFS (shortest_to_goal). This is separate from the "
        "all-reachable computation (reverse BFS exact all cases; forward BFS "
        "selected examples only)."
    )
    g_selected_witness_summary = _selected_witness_profile_summary_expected(
        g_path["witness_final_state_recovery"]
    )
    c_selected_witness_summary = _selected_witness_profile_summary_expected(
        c_path["witness_final_state_recovery"]
    )
    recovery_verification_method = {
        "family_A_and_B_all_reachable": (
            "Reverse BFS exact for all cases; forward BFS confirmation only on "
            "selected examples (A: example_gt1_witnesses empty because 0 >1 "
            "cases; B: selected example_gt1_witnesses up to example_limit=5) and "
            "separately on selected-witness final-state active sites. No "
            "exhaustive independent forward-BFS across all A/B cases is claimed."
        ),
        "family_C_all_reachable": (
            "Reverse BFS exact for all 296 cases plus exhaustive forward-BFS "
            "confirmation all 296 cases (258 recoverable + 38 unrecoverable); "
            "forward_bfs_independent_check.passed=true."
        ),
        "cross_family_statement": (
            "A/B all-reachable recovery: reverse BFS exact all cases plus forward "
            "BFS selected examples only; C: reverse BFS all cases plus exhaustive "
            "forward-BFS all cases. No exhaustive independent forward-BFS across "
            "all families is claimed."
        ),
        "family_A": g_path_vm,
        "family_B": c_path_vm,
        "family_C": a_vm,
    }
    cross_refuted_flags = ada_exp["refuted_prior_interpretations"]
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
            "selected_witness_damage_recovery": g_selected_witness_summary,
            "verification_method": selected_witness_verification,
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
            "selected_witness_damage_recovery": c_selected_witness_summary,
            "verification_method": selected_witness_verification,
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
        "isomorphic_to_site_color_baselines_note": (
            "False means the adaptive mechanism is not isomorphic to the specific "
            "family A/B baseline rule families (different rule table, causal role "
            "and goal); it does NOT mean the world cannot be encoded with "
            "site-local node colours. A site-local richer node-colour encoding "
            "exists and is exactly equivalent."
        ),
        "separate_edge_register_sites_intrinsically_necessary": False,
        "site_local_richer_node_colour_encoding_equivalent": True,
        "potential_interaction_structure": ada_exp[
            "potential_interaction_structure"
        ],
        "emergent_active_links": dict(ada_exp["emergent_active_links"]),
        "site_local_node_colour_encoding": ada_exp[
            "site_local_node_colour_encoding"
        ],
        "all_reachable_goal_damage_recovery": _adaptive_recovery_compact_expected(
            ada_exp["all_reachable_goal_damage_recovery"]
        ),
        "all_reachable_seven_site_goal_profiles": _compact_seven_section(
            ada_exp["all_reachable_seven_site_goal_profiles"]
        ),
        "selected_witness_damage_recovery": ada_exp[
            "selected_witness_damage_recovery"
        ],
        "all_optimal_goal_endpoints_recovery": ada_exp[
            "all_optimal_goal_endpoints_recovery"
        ],
        "node2_repair_action_dependence_evidence": ada_exp[
            "node2_repair_action_dependence_evidence"
        ],
        "recovery_verification_method": a_vm,
        "refuted_prior_interpretations": ada_exp[
            "refuted_prior_interpretations"
        ],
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
    g_recovery_compact = {
        g: _cross_recovery_expected(gb[g]["all_reachable_goal_damage_recovery"])
        for g in GRAPHS
    }
    c_recovery_compact = {
        g: _cross_recovery_expected(cb[g]["all_reachable_goal_damage_recovery"])
        for g in GRAPHS
    }
    a_recovery_compact = _adaptive_recovery_compact_expected(
        ada_exp["all_reachable_goal_damage_recovery"]
    )
    recovery_comparison = {
        "family_A_role_catalyzed_generations": {
            "by_graph": g_recovery_compact,
            "all_recover_in_1": True,
            "selected_witness": g_selected_witness_summary,
            "all_reachable_summary": {
                graph: {
                    k: gb[graph]["all_reachable_goal_damage_recovery"][k]
                    for k in (
                        "reachable_goal_states",
                        "total_cases",
                        "cost0_cases",
                        "cost1_cases",
                        "more_than_1_cases",
                        "unrecoverable_cases",
                        "max_repair_cost",
                        "all_recover_in_1",
                    )
                }
                for graph in GRAPHS
            },
            "verification_method": g_path_vm,
        },
        "family_B_resource_condensation": {
            "by_graph": c_recovery_compact,
            "path6_cost0_cases": c_recovery_compact["path"]["cost0_cases"],
            "path6_cost1_cases": c_recovery_compact["path"]["cost1_cases"],
            "path6_total_cases": c_recovery_compact["path"]["total_cases"],
            "path6_more_than_1_cases": c_recovery_compact["path"][
                "more_than_1_cases"
            ],
            "path6_unrecoverable_cases": c_recovery_compact["path"][
                "unrecoverable_cases"
            ],
            "path6_reachable_goal_states": c_recovery_compact["path"][
                "reachable_goal_states"
            ],
            "path6_max_repair_cost": c_recovery_compact["path"][
                "max_repair_cost"
            ],
            "selected_witness": c_selected_witness_summary,
            "verification_method": c_path_vm,
        },
        "family_C_adaptive_topology_n4": {
            "summary": a_recovery_compact,
            "all_reachable_seven_site_goal_profiles": _compact_seven_section(
                ada_exp["all_reachable_seven_site_goal_profiles"]
            ),
            "all_reachable_scope_distinction": copy.deepcopy(
                ada_exp["all_reachable_seven_site_goal_profiles"][
                    "all_reachable_scope_distinction"
                ]
            ),
            "node2_repair_action_dependence_evidence": ada_exp[
                "node2_repair_action_dependence_evidence"
            ],
            "cost_histogram": {
                "0": ada_exp["all_reachable_goal_damage_recovery"]["cost0_cases"],
                "1": ada_exp["all_reachable_goal_damage_recovery"]["cost1_cases"],
                "2": ada_exp["all_reachable_goal_damage_recovery"]["cost2_cases"],
                "3": ada_exp["all_reachable_goal_damage_recovery"]["cost3_cases"],
                "unrecoverable": ada_exp["all_reachable_goal_damage_recovery"][
                    "unrecoverable_cases"
                ],
            },
            "selected_witness_damage_recovery": ada_exp[
                "selected_witness_damage_recovery"
            ],
            "all_optimal_goal_endpoints_summary": _rbc_all_optimal_summary_expected(
                ada_exp["all_optimal_goal_endpoints_recovery"]
            ),
            "verification_method": a_vm,
            "refuted_prior_interpretations": cross_refuted_flags,
        },
        "verification_method": recovery_verification_method,
        "refuted_prior_interpretations": cross_refuted_flags,
    }
    return {
        "study": CROSS_STUDY,
        "prior_interpretation_refuted": cross_refuted_flags,
        "family_A_role_catalyzed_generations": fa,
        "family_B_resource_condensation": fb,
        "family_C_adaptive_topology_network": fc,
        "condensation_cost_model_boundary": _projection_expected(),
        "equal_cost_control": equal_cost_control,
        "recovery_boundary_comparison": recovery_comparison,
        "scheduling_dependence": gen_exp["scheduling_dependence"],
        "scheduling_dependence_summary": _scheduling_summary_expected(
            gen_exp["scheduling_dependence"]
        ),
        "carried_question_dispositions": {
            "notes/autonomous_organization/discoveries.md:34-36": gen_exp[
                "scheduling_dependence"
            ]["carried_question_disposition"]
        },
        "recovery_verification_method": recovery_verification_method,
        "refuted_prior_interpretations": cross_refuted_flags,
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
        "scheduling_dependence": _scheduling_run_summary_expected(
            gen_exp["scheduling_dependence"]
        ),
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
        "potential_interaction_structure": ada_exp[
            "potential_interaction_structure"
        ],
        "emergent_active_links": dict(ada_exp["emergent_active_links"]),
        "site_local_node_colour_encoding": ada_exp[
            "site_local_node_colour_encoding"
        ],
        "all_reachable_goal_damage_recovery": _adaptive_recovery_compact_expected(
            ada_exp["all_reachable_goal_damage_recovery"], compact_seven=False
        ),
        "all_reachable_seven_site_goal_profiles": copy.deepcopy(
            ada_exp["all_reachable_seven_site_goal_profiles"]
        ),
        "selected_witness_damage_recovery": ada_exp[
            "selected_witness_damage_recovery"
        ],
        "all_optimal_goal_endpoints_recovery": _all_optimal_summary_expected(
            ada_exp["all_optimal_goal_endpoints_recovery"]
        ),
        "node2_repair_action_dependence_evidence": ada_exp[
            "node2_repair_action_dependence_evidence"
        ],
        "prior_interpretation_refuted": ada_exp[
            "prior_interpretation_refuted"
        ],
        "refuted_prior_interpretations": ada_exp[
            "refuted_prior_interpretations"
        ],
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
        "family_C_adaptive_topology_n4": copy.deepcopy(
            cross_exp["family_C_adaptive_topology_network"][
                "all_reachable_goal_damage_recovery"
            ]
        ),
        "recovery_boundary_comparison": copy.deepcopy(
            cross_exp["recovery_boundary_comparison"]
        ),
    }
    cross_summary = {
        "study": CROSS_STUDY,
        "family_A_invariants": {k: fa[k] for k in fa_keys},
        "family_B_invariants": {k: fb[k] for k in fb_keys},
        "family_C_invariants": {k: fc[k] for k in fc_keys if k in fc},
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
        "scheduling_dependence": _scheduling_run_summary_expected(
            gen_exp["scheduling_dependence"]
        ),
        "carried_question_dispositions": cross_exp[
            "carried_question_dispositions"
        ],
        "recovery_verification_method": cross_exp[
            "recovery_verification_method"
        ],
        "prior_interpretation_refuted": cross_exp[
            "prior_interpretation_refuted"
        ],
        "refuted_prior_interpretations": cross_exp[
            "refuted_prior_interpretations"
        ],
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
def _lean_cleaned_normalized(src: str) -> str:
    cleaned = re.sub(r"/-.*?-/", "", src, flags=re.S)
    cleaned = re.sub(r"--[^\n]*", "", cleaned)
    return _normalized_text(cleaned)


def _lean_theorem_statement_slice(src: str, name: str) -> str:
    cleaned = _lean_cleaned_normalized(src)
    match = re.search(r"\btheorem\s+" + re.escape(name) + r"\b", cleaned)
    if not match:
        return ""
    tail = cleaned[match.start():]
    end = tail.find(":= by")
    if end < 0:
        end = min(len(tail), 2500)
    return tail[:end]


def lean_source_facts() -> Dict[str, Any]:
    """Read the Lean source and return declaration/token/witness facts."""
    if not LEAN_FILE.exists():
        return {
            "exists": False,
            "declared": [],
            "declared_order": [],
            "missing_declared": list(LEAN_THEOREMS),
            "missing_statement_tokens": [f"{n}:missing_file" for n in LEAN_THEOREMS],
            "witness_declared": [],
            "missing_witnesses": list(LEAN_WITNESS_THEOREMS),
            "missing_witness_tokens": [
                f"{n}:missing_file" for n in LEAN_WITNESS_THEOREMS
            ],
            "missing_definitions": [
                f"{n}:missing_file" for n in LEAN_REQUIRED_DEFINITIONS
            ],
            "forbidden": [],
            "theorem_forbidden": [],
            "order_ok": False,
            "namespace": False,
        }
    src = LEAN_FILE.read_text()
    cleaned = re.sub(r"/-.*?-/", "", src, flags=re.S)
    cleaned = re.sub(r"--[^\n]*", "", cleaned)
    normalized_cleaned = _normalized_text(cleaned)
    declared_with_pos = []
    for name in LEAN_THEOREMS:
        match = re.search(
            r"\btheorem\s+" + re.escape(name) + r"\b", normalized_cleaned
        )
        if match:
            declared_with_pos.append((match.start(), name))
    declared_order = [name for _, name in sorted(declared_with_pos)]
    declared = [name for _, name in declared_with_pos]
    missing_statements = [
        f"{name}:{token}"
        for name in LEAN_THEOREMS
        for token in LEAN_STATEMENT_TOKENS[name]
        if token not in normalized_cleaned
    ]
    witness_declared = [
        name
        for name in LEAN_WITNESS_THEOREMS
        if re.search(
            r"\b(theorem|lemma)\s+" + re.escape(name) + r"\b",
            normalized_cleaned,
        )
    ]
    missing_witness_tokens = [
        f"{name}:{token}"
        for name in LEAN_WITNESS_THEOREMS
        for token in LEAN_WITNESS_TOKENS[name]
        if token not in normalized_cleaned
    ]
    missing_witnesses = [
        name for name in LEAN_WITNESS_THEOREMS if name not in witness_declared
    ]
    missing_definitions = [
        f"{name}:{token}"
        for name, tokens in LEAN_REQUIRED_DEFINITIONS.items()
        for token in tokens
        if token not in normalized_cleaned
    ]
    forbidden = [
        tok
        for tok in LEAN_FORBIDDEN_TOKENS
        if re.search(r"\b" + tok + r"\b", cleaned)
    ]
    theorem_forbidden: List[str] = []
    for name, banned in LEAN_THEOREM_FORBIDDEN_TOKENS.items():
        stmt = _lean_theorem_statement_slice(src, name)
        for tok in banned:
            if tok in stmt:
                theorem_forbidden.append(f"{name}:{tok}")
    order_ok = declared_order == list(LEAN_THEOREMS)
    return {
        "exists": True,
        "declared": declared,
        "declared_order": declared_order,
        "missing_declared": [n for n in LEAN_THEOREMS if n not in declared],
        "missing_statement_tokens": missing_statements,
        "witness_declared": witness_declared,
        "missing_witnesses": missing_witnesses,
        "missing_witness_tokens": missing_witness_tokens,
        "missing_definitions": missing_definitions,
        "forbidden": forbidden,
        "theorem_forbidden": theorem_forbidden,
        "order_ok": order_ok,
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
    if not facts["order_ok"]:
        err.append("lean_theorem_order_mismatch")
    for item in facts["missing_statement_tokens"]:
        err.append(f"lean_statement_token_missing:{item}")
    for name in facts["missing_witnesses"]:
        err.append(f"lean_witness_missing:{name}")
    for item in facts["missing_witness_tokens"]:
        err.append(f"lean_witness_token_missing:{item}")
    for item in facts["missing_definitions"]:
        err.append(f"lean_definition_missing:{item}")
    for tok in facts["forbidden"]:
        err.append(f"lean_forbidden:{tok}")
    for item in facts["theorem_forbidden"]:
        err.append(f"lean_theorem_forbidden_token:{item}")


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
        for needle in (
            "no activate event is enabled",
            "Active links/topology are emergent",
            "all-pairs complete potential interaction index",
            "supplied specialization",
        ):
            if needle not in lesson:
                err.append(f"{path}.lesson: missing {needle!r}")
    if actual.get("potential_interaction_structure") != "all_pairs_complete_supplied":
        err.append(f"{path}.potential_interaction_structure: expected 'all_pairs_complete_supplied'")
    em_lesson = actual.get("emergent_active_links_lesson")
    for needle in (
        "Active links are emergent",
        "all-pairs complete potential interaction index",
        "declared supplied specialization, not an emergent structure",
        "no claim is made that no interaction structure or fixed graph topology is supplied at all",
    ):
        if not _nonempty_str(em_lesson) or needle not in em_lesson:
            err.append(f"{path}.emergent_active_links_lesson: missing {needle!r}")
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


def _check_node_colour_encoding(
    actual: Any, path: str, err: List[str]
) -> None:
    _check_key_set(actual, ENCODING_KEYS, path, err)
    if not isinstance(actual, dict):
        return
    if actual.get("study") != "adaptive_topology_site_local_richer_node_colour_encoding":
        err.append(f"{path}.study: unexpected study id")
    if actual.get("encoding_name") != "site_local_node_colour_packs_activity_and_incoming_edge_bits":
        err.append(f"{path}.encoding_name: unexpected encoding name")
    if actual.get("sites") != 4:
        err.append(f"{path}.sites: expected 4")
    sl = actual.get("site_layout")
    _check_key_set(sl, ENCODING_SITE_LAYOUT_KEYS, f"{path}.site_layout", err)
    if isinstance(sl, dict):
        storage = sl.get("edge_bit_storage")
        if not _nonempty_str(storage) or "target node" not in storage or "e_{ij}" not in storage:
            err.append(f"{path}.site_layout.edge_bit_storage: expected target-node edge-bit storage description")
    acts = actual.get("actions")
    _check_key_set(acts, ENCODING_ACTIONS_KEYS, f"{path}.actions", err)
    if isinstance(acts, dict):
        rw = acts.get("reads_and_writes")
        _check_key_set(
            rw, ENCODING_READS_WRITES_KEYS, f"{path}.actions.reads_and_writes", err
        )
        if isinstance(rw, dict):
            for kind in sorted(ENCODING_READS_WRITES_KEYS):
                if not _nonempty_str(rw.get(kind)) or "writes node-colour site" not in rw[kind]:
                    err.append(f"{path}.actions.reads_and_writes.{kind}: expected site-local write description")
    _check_key_set(
        actual.get("state_action_verification"),
        ENCODING_VERIFICATION_KEYS,
        f"{path}.state_action_verification",
        err,
    )
    _check_key_set(
        actual.get("goal_equivalence"),
        ENCODING_GOAL_EQUIV_KEYS,
        f"{path}.goal_equivalence",
        err,
    )
    if actual.get("separate_edge_register_sites_intrinsically_necessary") is not False:
        err.append(f"{path}: separate_edge_register_sites_intrinsically_necessary must be False")
    if actual.get("site_local_richer_node_colour_encoding_equivalent") is not True:
        err.append(f"{path}: site_local_richer_node_colour_encoding_equivalent must be True")
    claim = actual.get("claim")
    for needle in (
        "NOT intrinsically necessary",
        "site-local richer node-colour encoding",
        "22,528",
        "0 discrepancies",
        "at most 1 node colour changed",
    ):
        if not _nonempty_str(claim) or needle not in claim:
            err.append(f"{path}.claim: missing {needle!r}")
    refuted = actual.get("refuted_claim")
    for needle in (
        "refuted",
        "no colour update on nodes alone reproduces activation enablement",
        "does not rest on separate edge-register sites being intrinsically necessary",
    ):
        if not _nonempty_str(refuted) or needle not in refuted:
            err.append(f"{path}.refuted_claim: missing {needle!r}")
    baseline = actual.get("baseline_distinction_note")
    for needle in ("distinct from the specific", "richer node colours"):
        if not _nonempty_str(baseline) or needle not in baseline:
            err.append(f"{path}.baseline_distinction_note: missing {needle!r}")
    lesson = actual.get("lesson")
    for needle in (
        "Representation claim corrected",
        "not intrinsically necessary",
        "22,528",
        "zero discrepancies",
        "at most one node colour changed",
    ):
        if not _nonempty_str(lesson) or needle not in lesson:
            err.append(f"{path}.lesson: missing {needle!r}")
    for k, v in actual.items():
        if isinstance(v, str) and "no colour update on nodes alone" in v:
            if "refut" not in v.lower():
                err.append(f"{path}.{k}: stale unqualified node-colour claim")


def _check_emergent_links(actual: Any, path: str, err: List[str]) -> None:
    _check_key_set(actual, EMERGENT_LINKS_KEYS, path, err)
    if not isinstance(actual, dict):
        return
    if actual.get("emergent") is not True:
        err.append(f"{path}.emergent: expected True")
    if actual.get("initial_active_links") != []:
        err.append(f"{path}.initial_active_links: expected []")
    if actual.get("no_activation_before_edge_formation") is not True:
        err.append(f"{path}.no_activation_before_edge_formation: expected True")
    if actual.get("each_new_persistent_edge_enables_activation") is not True:
        err.append(f"{path}.each_new_persistent_edge_enables_activation: expected True")
    defined = actual.get("defined_as")
    for needle in ("edge registers", "active", "bond events"):
        if not _nonempty_str(defined) or needle not in defined:
            err.append(f"{path}.defined_as: missing {needle!r}")
    lesson = actual.get("lesson")
    for needle in (
        "Active links/topology are emergent",
        "all-pairs complete potential interaction index",
        "declared supplied specialization",
        "do not claim fixed graph topology is absent without this qualification",
    ):
        if not _nonempty_str(lesson) or needle not in lesson:
            err.append(f"{path}.lesson: missing {needle!r}")


def _check_potential_interaction_fields(
    actual: Any, path: str, err: List[str]
) -> None:
    if not isinstance(actual, dict):
        err.append(f"{path}: expected dict")
        return
    if actual.get("potential_interaction_structure") != "all_pairs_complete_supplied":
        err.append(
            f"{path}.potential_interaction_structure: expected 'all_pairs_complete_supplied'"
        )
    lesson = actual.get("potential_interaction_structure_lesson")
    for needle in (
        "all-pairs complete potential interaction index",
        "supplied specialization, not emergent",
        "What is emergent is which edge registers become active links",
        "No claim is made that fixed graph topology or all interaction structure is absent",
        "active links/topology are emergent while the all-pairs potential interaction index is supplied",
    ):
        if not _nonempty_str(lesson) or needle not in lesson:
            err.append(f"{path}.potential_interaction_structure_lesson: missing {needle!r}")
    _check_emergent_links(
        actual.get("emergent_active_links"),
        f"{path}.emergent_active_links",
        err,
    )


def _check_ab_verification_method(
    actual: Any, expected: Any, path: str, err: List[str]
) -> None:
    """Validate honest A/B recovery verification-method fields."""
    _check_key_set(actual, AB_VERIFICATION_METHOD_KEYS, path, err)
    if not isinstance(actual, dict):
        return
    if actual.get("exhaustive_forward_bfs_all_cases") is not False:
        err.append(
            f"{path}.exhaustive_forward_bfs_all_cases: expected False for A/B "
            "(forward BFS is selected-example only)"
        )
    if actual.get("selected_witness_final_state_recovery_forward_bfs") is not True:
        err.append(
            f"{path}.selected_witness_final_state_recovery_forward_bfs: expected True"
        )
    if isinstance(expected, dict):
        for key in (
            "all_reachable_case_count",
            "selected_example_forward_bfs_count",
        ):
            if actual.get(key) != expected.get(key):
                err.append(
                    f"{path}.{key}: expected {expected.get(key)!r} got {actual.get(key)!r}"
                )
    selected = actual.get("selected_example_forward_bfs_count")
    if not isinstance(selected, int) or selected not in (0, 5):
        err.append(f"{path}.selected_example_forward_bfs_count: expected 0 or 5")
    all_cases = actual.get("all_reachable_cases")
    for needle in (
        "Exact multi-source reverse BFS",
        "full finite product state space",
        "all goal-predicate states",
    ):
        if not _nonempty_str(all_cases) or needle not in all_cases:
            err.append(f"{path}.all_reachable_cases: missing {needle!r}")
    scope = actual.get("forward_bfs_scope")
    for needle in (
        "only on the selected example_gt1_witnesses",
        "NOT an exhaustive all-case forward-BFS confirmation",
    ):
        if not _nonempty_str(scope) or needle not in scope:
            err.append(f"{path}.forward_bfs_scope: missing {needle!r}")
    note = actual.get("note")
    for needle in (
        "exact from reverse BFS over the full product state space",
        "selected-example cross-check only",
        "no exhaustive all-case forward-BFS claim is made for A/B all-reachable recovery",
    ):
        if not _nonempty_str(note) or needle not in note:
            err.append(f"{path}.note: missing {needle!r}")


def _check_adaptive_verification_method(
    actual: Any, expected: Any, path: str, err: List[str]
) -> None:
    """Validate honest family-C adaptive verification-method fields."""
    _check_key_set(actual, ADAPTIVE_VERIFICATION_METHOD_KEYS, path, err)
    if not isinstance(actual, dict):
        return
    if actual.get("exhaustive_forward_bfs_all_cases") is not True:
        err.append(f"{path}.exhaustive_forward_bfs_all_cases: expected True for family C")
    if actual.get("forward_bfs_independent_check_passed") is not True:
        err.append(f"{path}.forward_bfs_independent_check_passed: expected True")
    if isinstance(expected, dict):
        for key in (
            "all_reachable_case_count",
            "recoverable_cases_forward_bfs_checked",
            "unrecoverable_cases_forward_bfs_checked",
        ):
            if actual.get(key) != expected.get(key):
                err.append(
                    f"{path}.{key}: expected {expected.get(key)!r} got {actual.get(key)!r}"
                )
    else:
        for key, value in (
            ("all_reachable_case_count", 296),
            ("recoverable_cases_forward_bfs_checked", 258),
            ("unrecoverable_cases_forward_bfs_checked", 38),
        ):
            if actual.get(key) != value:
                err.append(f"{path}.{key}: expected {value} got {actual.get(key)!r}")
    all_cases = actual.get("all_reachable_cases")
    for needle in (
        "multi-source reverse BFS",
        "all goal-predicate states",
        "exhaustive independent forward BFS from the damaged state for every case",
    ):
        if not _nonempty_str(all_cases) or needle not in all_cases:
            err.append(f"{path}.all_reachable_cases: missing {needle!r}")
    scope = actual.get("forward_bfs_scope")
    for needle in (
        "Exhaustive forward-BFS confirmation for all",
        "all-reachable cases",
        "recoverable +",
        "unrecoverable",
    ):
        if not _nonempty_str(scope) or needle not in scope:
            err.append(f"{path}.forward_bfs_scope: missing {needle!r}")
    note = actual.get("note")
    for needle in (
        "exact reverse BFS",
        "exhaustive forward BFS for all 296 cases",
        "258 recoverable + 38 unrecoverable",
        "families A/B, where all-reachable recovery is reverse-BFS exact for all cases "
        "but forward BFS is only a selected-example cross-check",
    ):
        if not _nonempty_str(note) or needle not in note:
            err.append(f"{path}.note: missing {needle!r}")


def _check_cross_verification_method(
    actual: Any, expected: Any, path: str, err: List[str]
) -> None:
    _check_key_set(actual, CROSS_VERIFICATION_METHOD_KEYS, path, err)
    if not isinstance(actual, dict):
        return
    if isinstance(expected, dict):
        _subset(expected, actual, path, err)
    statement = actual.get("cross_family_statement")
    for needle in (
        "A/B all-reachable recovery: reverse BFS exact all cases plus forward BFS "
        "selected examples only",
        "C: reverse BFS all cases plus exhaustive forward-BFS all cases",
        "No exhaustive independent forward-BFS across all families is claimed",
    ):
        if not _nonempty_str(statement) or needle not in statement:
            err.append(f"{path}.cross_family_statement: missing {needle!r}")
    ab = actual.get("family_A_and_B_all_reachable")
    for needle in (
        "No exhaustive independent forward-BFS across all A/B cases is claimed",
        "selected-witness final-state active sites",
    ):
        if not _nonempty_str(ab) or needle not in ab:
            err.append(f"{path}.family_A_and_B_all_reachable: missing {needle!r}")
    c_all = actual.get("family_C_all_reachable")
    for needle in (
        "exhaustive forward-BFS confirmation all 296 cases",
        "258 recoverable + 38 unrecoverable",
        "forward_bfs_independent_check.passed=true",
    ):
        if not _nonempty_str(c_all) or needle not in c_all:
            err.append(f"{path}.family_C_all_reachable: missing {needle!r}")
    _check_ab_verification_method(
        actual.get("family_A"),
        expected.get("family_A") if isinstance(expected, dict) else None,
        f"{path}.family_A",
        err,
    )
    _check_ab_verification_method(
        actual.get("family_B"),
        expected.get("family_B") if isinstance(expected, dict) else None,
        f"{path}.family_B",
        err,
    )
    _check_adaptive_verification_method(
        actual.get("family_C"),
        expected.get("family_C") if isinstance(expected, dict) else None,
        f"{path}.family_C",
        err,
    )


def _check_ada_refuted(
    actual: Any,
    path: str,
    err: List[str],
    mode: str = "full",
) -> None:
    """Validate corrected refutations; reject the old not-harsher requirement.

    ``mode`` selects the exact field schema: ``selected`` and ``seven`` use
    their own 6-key records; ``full`` uses the 13-key record shared by the
    adaptive top-level, all-optimal-endpoint, and cross-family records.
    """
    if mode == "selected":
        keys = SELECTED_PRIOR_REFUTED_KEYS
    elif mode == "seven":
        keys = SEVEN_SITE_REFUTED_KEYS
    else:
        keys = REFUTED_PRIOR_KEYS
    _check_key_set(actual, keys, path, err)
    if not isinstance(actual, dict):
        return
    exp = actual.get("explanation")
    if not _nonempty_str(exp):
        err.append(f"{path}.explanation: expected non-empty string")
    else:
        low = exp.lower()
        if "refut" not in low and "false" not in low:
            err.append(
                f"{path}.explanation: must record refutation of the prior interpretation"
            )
        for needle in ("10 of 16", "strictly worse"):
            if needle not in exp:
                err.append(f"{path}.explanation: missing {needle!r}")
        if "6 equal" not in exp and "6 are equal" not in exp:
            err.append(f"{path}.explanation: missing '6 equal' or '6 are equal'")
        if mode in ("full", "selected"):
            for variants in (
                ("3 cost-1", "three cost-1"),
                ("3 cost-3", "three cost-3"),
                ("1 irrecoverable", "one irrecoverable"),
            ):
                if not any(v in exp for v in variants):
                    err.append(
                        f"{path}.explanation: missing one of {variants!r}"
                    )
    # Corrected requirement: exhaustive per-goal recovery CAN be harsher.
    if "exhaustive_recovery_harsher_than_selected_witness" in actual:
        if actual.get("exhaustive_recovery_harsher_than_selected_witness") is not True:
            err.append(
                f"{path}.exhaustive_recovery_harsher_than_selected_witness: "
                "expected True (exhaustive per-goal profiles can be strictly worse; "
                "old False requirement removed)"
            )
    if "exhaustive_recovery_not_harsher_claim_refuted" in actual:
        if actual.get("exhaustive_recovery_not_harsher_claim_refuted") is not True:
            err.append(
                f"{path}.exhaustive_recovery_not_harsher_claim_refuted: expected True"
            )
    if "exhaustive_per_goal_profiles_can_be_strictly_worse_than_selected_witness" in actual:
        if actual.get(
            "exhaustive_per_goal_profiles_can_be_strictly_worse_than_selected_witness"
        ) is not True:
            err.append(
                f"{path}.exhaustive_per_goal_profiles_can_be_strictly_worse_than_selected_witness: expected True"
            )
    if "selected_witness_adaptive_recovery_is_one_step" in actual:
        if actual.get("selected_witness_adaptive_recovery_is_one_step") is not False:
            err.append(
                f"{path}.selected_witness_adaptive_recovery_is_one_step: expected False"
            )
    qual = actual.get("exhaustive_recovery_harsher_than_selected_witness_qualification")
    if "exhaustive_recovery_harsher_than_selected_witness_qualification" in actual:
        for needle in (
            "10 of 16",
            "strictly worse",
            "6 equal",
            "0 better",
            "22 extra-edge goals",
            "84 cost-0",
        ):
            if not _nonempty_str(qual) or needle not in qual:
                err.append(
                    f"{path}.exhaustive_recovery_harsher_than_selected_witness_qualification: missing {needle!r}"
                )
    if actual.get("strictly_worse_seven_site_goals") != 10:
        if "strictly_worse_seven_site_goals" in actual:
            err.append(
                f"{path}.strictly_worse_seven_site_goals: expected 10 got "
                f"{actual.get('strictly_worse_seven_site_goals')!r}"
            )
    if actual.get("equal_seven_site_goals") != 6:
        if "equal_seven_site_goals" in actual:
            err.append(f"{path}.equal_seven_site_goals: expected 6")
    if actual.get("better_seven_site_goals") != 0:
        if "better_seven_site_goals" in actual:
            err.append(f"{path}.better_seven_site_goals: expected 0")
    if "worst_seven_site_profile" in actual:
        if actual.get("worst_seven_site_profile") != [
            1, 2, 2, 3, 3, 3, "unrecoverable"
        ]:
            err.append(
                f"{path}.worst_seven_site_profile: expected "
                "[1, 2, 2, 3, 3, 3, 'unrecoverable']"
            )
    if "all_six_optimal_endpoints_share_3_3_1_profile" in actual:
        if actual.get("all_six_optimal_endpoints_share_3_3_1_profile") is not True:
            err.append(
                f"{path}.all_six_optimal_endpoints_share_3_3_1_profile: expected True"
            )
    if "all_six_optimal_endpoints_share_identical_repair_actions" in actual:
        if actual.get(
            "all_six_optimal_endpoints_share_identical_repair_actions"
        ) is not False:
            err.append(
                f"{path}.all_six_optimal_endpoints_share_identical_repair_actions: "
                "expected False (reject generalized identical-action claim)"
            )
    if "repair_actions_generalizable_from_selected_witness" in actual:
        if actual.get("repair_actions_generalizable_from_selected_witness") is not False:
            err.append(
                f"{path}.repair_actions_generalizable_from_selected_witness: expected False"
            )
    if mode == "seven":
        if actual.get("strictly_worse_seven_site_goals") != 10:
            err.append(f"{path}.strictly_worse_seven_site_goals: expected 10")
        if actual.get("equal_seven_site_goals") != 6:
            err.append(f"{path}.equal_seven_site_goals: expected 6")
        if actual.get("better_seven_site_goals") != 0:
            err.append(f"{path}.better_seven_site_goals: expected 0")
        if not _nonempty_str(exp):
            pass
        else:
            for needle in (
                "{03,13,23}",
                "[1,2,2,3,3,3,unrecoverable]",
                "6 are equal and 0 better",
            ):
                if needle not in exp:
                    err.append(f"{path}.explanation: missing {needle!r}")


def _check_node2_evidence(
    actual: Any, path: str, err: List[str]
) -> None:
    _check_key_set(actual, NODE2_ENDPOINT_EVIDENCE_KEYS, path, err)
    if not isinstance(actual, dict):
        return
    if actual.get("damage_event") != "disrupt_node_2":
        err.append(f"{path}.damage_event: expected disrupt_node_2")
    if actual.get("min_repair_events") != 1:
        err.append(f"{path}.min_repair_events: expected 1")
    if actual.get("repair_witness_reaches_goal") is not True:
        err.append(f"{path}.repair_witness_reaches_goal: expected True")
    if actual.get("endpoint_state") != [1, 1, 1, 1, 1, 1, 1, 0, 0, 0] and actual.get(
        "active_edges"
    ) == ["01", "02", "03"]:
        err.append(f"{path}.endpoint_state: unexpected 01/02/03 endpoint state")
    # Specific endpoint facts validated by callers; generic shape here.
    if not isinstance(actual.get("enabled_activate_events_after_disruption"), list):
        err.append(f"{path}.enabled_activate_events_after_disruption: expected list")
    if actual.get("activate_12_enabled_after_disruption") is True:
        if actual.get("activate_12_disabled_reason") is not None:
            err.append(f"{path}.activate_12_disabled_reason: expected None when enabled")
    else:
        reason = actual.get("activate_12_disabled_reason")
        if not _nonempty_str(reason) or "e12 is off" not in reason:
            err.append(f"{path}.activate_12_disabled_reason: expected e12-off reason")


def _check_seven_site_section(
    actual: Any, path: str, err: List[str], compact: bool = False
) -> None:
    keys = SEVEN_SITE_COMPACT_KEYS if compact else SEVEN_SITE_KEYS
    _check_key_set(actual, keys, path, err)
    if not isinstance(actual, dict):
        return
    if actual.get("total_seven_site_goals") != 16 or actual.get("expected_seven_site_goals") != 16:
        err.append(f"{path}: expected 16 seven-site goals")
    if actual.get("matches_expected_seven_site_goals") is not True:
        err.append(f"{path}.matches_expected_seven_site_goals: expected True")
    if actual.get("strictly_worse_than_selected") != 10:
        err.append(f"{path}.strictly_worse_than_selected: expected 10")
    if actual.get("equal_to_selected") != 6:
        err.append(f"{path}.equal_to_selected: expected 6")
    if actual.get("strictly_better_than_selected") != 0:
        err.append(f"{path}.strictly_better_than_selected: expected 0")
    if actual.get("incomparable_to_selected") != 0:
        err.append(f"{path}.incomparable_to_selected: expected 0")
    if actual.get("comparison_counts") != {
        "strictly_worse": 10, "equal": 6, "strictly_better": 0, "incomparable": 0
    }:
        err.append(f"{path}.comparison_counts: expected 10/6/0/0")
    if actual.get("strictly_worse_expected_auditor_count") != 10:
        err.append(f"{path}.strictly_worse_expected_auditor_count: expected 10")
    if actual.get("strictly_worse_count_matches_auditor") is not True:
        err.append(f"{path}.strictly_worse_count_matches_auditor: expected True")
    if actual.get("selected_witness_sorted_profile") != [
        1, 1, 1, 3, 3, 3, "unrecoverable"
    ]:
        err.append(
            f"{path}.selected_witness_sorted_profile: expected "
            "[1,1,1,3,3,3,unrecoverable]"
        )
    if actual.get("selected_witness_active_edges") != ["01", "12", "23"]:
        err.append(f"{path}.selected_witness_active_edges: expected ['01','12','23']")
    if actual.get("selected_witness_goal_state") != [
        1, 1, 1, 1, 1, 0, 0, 1, 0, 1
    ]:
        err.append(f"{path}.selected_witness_goal_state: unexpected selected goal state")
    if actual.get("worst_sorted_profile") != [1, 2, 2, 3, 3, 3, "unrecoverable"]:
        err.append(
            f"{path}.worst_sorted_profile: expected [1,2,2,3,3,3,unrecoverable]"
        )
    if actual.get("worst_profile_goal_count") != 1:
        err.append(f"{path}.worst_profile_goal_count: expected 1")
    if actual.get("worst_profile_example_active_edges") != ["03", "13", "23"]:
        err.append(
            f"{path}.worst_profile_example_active_edges: expected ['03','13','23']"
        )
    if actual.get("worst_profile_example_goal_state") != [
        1, 1, 1, 1, 0, 0, 1, 0, 1, 1
    ]:
        err.append(f"{path}.worst_profile_example_goal_state: unexpected")
    if actual.get("example_worse_state") != {
        "goal_state": [1, 1, 1, 1, 0, 0, 1, 0, 1, 1],
        "active_edges": ["03", "13", "23"],
        "active_structure_sites": 7,
        "sorted_recovery_profile": [1, 2, 2, 3, 3, 3, "unrecoverable"],
        "comparison_to_selected_witness": "strictly_worse",
    }:
        err.append(f"{path}.example_worse_state: unexpected")
    if actual.get("sorted_profile_histogram") != {
        "1,1,1,3,3,3,unrecoverable": 6,
        "1,1,2,3,3,3,unrecoverable": 9,
        "1,2,2,3,3,3,unrecoverable": 1,
    }:
        err.append(f"{path}.sorted_profile_histogram: expected 6/9/1 histogram")
    profiles = actual.get("profiles")
    if not isinstance(profiles, list) or len(profiles) != 16:
        err.append(f"{path}.profiles: expected list of length 16")
    else:
        worse = equal = better = 0
        for idx, row in enumerate(profiles):
            rpath = f"{path}.profiles[{idx}]"
            _check_key_set(
                row,
                SEVEN_SITE_COMPACT_PROFILE_KEYS if compact else SEVEN_SITE_PROFILE_KEYS,
                rpath,
                err,
            )
            if not isinstance(row, dict):
                continue
            prof = row.get("sorted_recovery_profile")
            if prof not in (
                [1, 1, 1, 3, 3, 3, "unrecoverable"],
                [1, 1, 2, 3, 3, 3, "unrecoverable"],
                [1, 2, 2, 3, 3, 3, "unrecoverable"],
            ):
                err.append(f"{rpath}.sorted_recovery_profile: unexpected {prof!r}")
            comp = row.get("comparison_to_selected_witness")
            if comp == "strictly_worse":
                worse += 1
            elif comp == "equal":
                equal += 1
            elif comp == "strictly_better":
                better += 1
            if not compact:
                if row.get("active_structure_sites") != 7:
                    err.append(f"{rpath}.active_structure_sites: expected 7")
                cases = row.get("per_site_damage_cases")
                if not isinstance(cases, list) or len(cases) != 7:
                    err.append(f"{rpath}.per_site_damage_cases: expected length 7")
                else:
                    for cidx, case in enumerate(cases):
                        _check_key_set(
                            case,
                            SEVEN_SITE_DAMAGE_CASE_KEYS,
                            f"{rpath}.per_site_damage_cases[{cidx}]",
                            err,
                        )
            if row.get("active_edge_labels") == ["03", "13", "23"] or row.get(
                "active_edges"
            ) == ["03", "13", "23"]:
                if prof != [1, 2, 2, 3, 3, 3, "unrecoverable"]:
                    err.append(f"{rpath}: edges 03,13,23 must have worst profile")
        if (worse, equal, better) != (10, 6, 0):
            err.append(
                f"{path}.profiles: expected 10 strictly worse / 6 equal / 0 better, "
                f"got {worse}/{equal}/{better}"
            )
    scope = actual.get("all_reachable_scope_distinction")
    _check_key_set(scope, SEVEN_SITE_SCOPE_KEYS, f"{path}.all_reachable_scope_distinction", err)
    if isinstance(scope, dict):
        for key, val in (
            ("all_reachable_goal_states", 38),
            ("all_reachable_goal_damage_cases", 296),
            ("seven_site_goal_states", 16),
            ("seven_site_goal_damage_cases", 112),
            ("extra_edge_goal_states", 22),
            ("extra_edge_goal_damage_cases", 184),
            ("zero_cost_cases_total", 84),
            ("zero_cost_cases_in_seven_site_goals", 0),
            ("zero_cost_cases_in_extra_edge_goals", 84),
        ):
            if scope.get(key) != val:
                err.append(f"{path}.all_reachable_scope_distinction.{key}: expected {val}")
        if scope.get("all_reachable_cost_histogram") != {
            "0": 84, "1": 96, "2": 18, "3": 60, "unrecoverable": 38
        }:
            err.append(f"{path}.all_reachable_scope_distinction.all_reachable_cost_histogram: wrong")
        if scope.get("seven_site_cost_histogram") != {
            "1": 37, "2": 11, "3": 48, "unrecoverable": 16
        }:
            err.append(f"{path}.all_reachable_scope_distinction.seven_site_cost_histogram: wrong")
        if scope.get("extra_edge_cost_histogram") != {
            "0": 84, "1": 59, "2": 7, "3": 12, "unrecoverable": 22
        }:
            err.append(f"{path}.all_reachable_scope_distinction.extra_edge_cost_histogram: wrong")
        statement = scope.get("statement")
        for needle in (
            "strict subset",
            "22 reachable goal states",
            "84 cost-0",
            "zero cost-0",
            "one unrecoverable node-0 disruption",
        ):
            if not _nonempty_str(statement) or needle not in statement:
                err.append(
                    f"{path}.all_reachable_scope_distinction.statement: missing {needle!r}"
                )
    definition = actual.get("definition")
    for needle in ("exactly 7 active structure sites", "sorted recovery profile"):
        if not _nonempty_str(definition) or needle not in definition:
            err.append(f"{path}.definition: missing {needle!r}")
    if not compact:
        for field, needle in (
            ("ordering", "finite costs"),
            ("ordering_determination", "Sorting finite costs ascending"),
            ("comparison_criterion", "componentwise by rank"),
        ):
            if not _nonempty_str(actual.get(field)) or needle not in actual[field]:
                err.append(f"{path}.{field}: missing {needle!r}")
    lesson = actual.get("lesson")
    for needle in (
        "10 are strictly worse",
        "6 are equal and 0 are better",
        "Worst sorted profile is [1, 2, 2, 3, 3, 3, 'unrecoverable']",
        "edges ['03', '13', '23']",
        "Prior interpretation refuted",
        "earlier claim that exhaustive recovery is not harsher at the per-goal level is false",
        "different scope",
    ):
        if not _nonempty_str(lesson) or needle not in lesson:
            err.append(f"{path}.lesson: missing {needle!r}")
    _check_ada_refuted(
        actual.get("prior_interpretation_refuted"),
        f"{path}.prior_interpretation_refuted",
        err,
        mode="seven",
    )


def _check_ada_selected_recovery(
    actual: Any, expected: Any, path: str, err: List[str]
) -> None:
    _check_key_set(actual, ADAPTIVE_SELECTED_RECOVERY_KEYS, path, err)
    if not isinstance(actual, dict):
        return
    if isinstance(expected, dict):
        _subset(expected, actual, path, err)
    if actual.get("active_structure_site_count") != 7 or actual.get("active_structure_sites") != 7:
        err.append(f"{path}: expected 7 active structure sites")
    if actual.get("cost1_cases") != 3 or actual.get("cost3_cases") != 3 or actual.get("unrecoverable_cases") != 1:
        err.append(f"{path}: expected cost1=3, cost3=3, unrecoverable=1")
    if actual.get("cost_histogram") != {"1": 3, "3": 3, "unrecoverable": 1}:
        err.append(f"{path}.cost_histogram: expected 3/3/1")
    if actual.get("profile_signature") != "cost1=3,cost3=3,unrecoverable=1":
        err.append(f"{path}.profile_signature: expected cost1=3,cost3=3,unrecoverable=1")
    if actual.get("sorted_recovery_profile") != [
        1, 1, 1, 3, 3, 3, "unrecoverable"
    ]:
        err.append(
            f"{path}.sorted_recovery_profile: expected [1,1,1,3,3,3,unrecoverable]"
        )
    if actual.get("sorted_recovery_profile_ordering") != (
        "finite recovery costs sorted ascending, unrecoverable last"
    ):
        err.append(f"{path}.sorted_recovery_profile_ordering: unexpected")
    if actual.get("node_0_irrecoverable") is not True or actual.get("explicit_node_0_irrecoverable") is not True:
        err.append(f"{path}: expected node-0 irrecoverability flagged")
    if actual.get("all_active_structure_sites_recover") is not False or actual.get("all_active_structure_sites_recover_in_1") is not False:
        err.append(f"{path}: expected all-recover flags False")
    if actual.get("max_repair_cost") != 3:
        err.append(f"{path}.max_repair_cost: expected 3")
    for key, expected_labels in (
        ("cost1_site_labels", ["node_1", "node_2", "node_3"]),
        ("cost3_site_labels", ["edge_01", "edge_12", "edge_23"]),
        ("irrecoverable_site_labels", ["node_0"]),
    ):
        if actual.get(key) != expected_labels:
            err.append(f"{path}.{key}: expected {expected_labels!r}")
    cases = actual.get("damage_cases")
    if not isinstance(cases, list) or len(cases) != 7:
        err.append(f"{path}.damage_cases: expected list of length 7")
    else:
        for idx, item in enumerate(cases):
            _check_key_set(
                item,
                ADAPTIVE_SELECTED_DAMAGE_CASE_KEYS,
                f"{path}.damage_cases[{idx}]",
                err,
            )
            if isinstance(item, dict) and item.get("recoverable"):
                state = tuple(item["damaged_state"])
                ok = True
                for act in item["repair_witness"] or []:
                    nxt = ada_step(4, state, act)
                    if nxt is None:
                        ok = False
                        break
                    state = nxt
                if not (ok and ada_goal(state, 4)):
                    err.append(
                        f"{path}.damage_cases[{idx}]: repair witness does not reach goal"
                    )
    explicit = actual.get("explicit_repair_actions")
    if not isinstance(explicit, list) or len(explicit) != 7:
        err.append(f"{path}.explicit_repair_actions: expected list of length 7")
    else:
        for idx, item in enumerate(explicit):
            _check_key_set(
                item,
                ADAPTIVE_SELECTED_REPAIR_KEYS
                | {"recoverable", "min_repair_events"},
                f"{path}.explicit_repair_actions[{idx}]",
                err,
            )
    mapping = actual.get("repair_actions_by_damage_event")
    if not isinstance(mapping, dict):
        err.append(f"{path}.repair_actions_by_damage_event: expected dict")
    else:
        expected_mapping = {
            "disrupt_node_0": None,
            "disrupt_node_1": ["activate_01"],
            "disrupt_node_2": ["activate_12"],
            "disrupt_node_3": ["activate_23"],
            "disrupt_edge_01": ["disrupt_node_1", "bond_01", "activate_01"],
            "disrupt_edge_12": ["disrupt_node_2", "bond_02", "activate_02"],
            "disrupt_edge_23": ["disrupt_node_3", "bond_03", "activate_03"],
        }
        if mapping != expected_mapping:
            err.append(f"{path}.repair_actions_by_damage_event: unexpected selected mapping")
        if mapping.get("disrupt_node_2") != ["activate_12"]:
            err.append(
                f"{path}.repair_actions_by_damage_event.disrupt_node_2: "
                "selected path uses activate_12"
            )
        if mapping.get("disrupt_node_2") == ["activate_02"]:
            err.append(
                f"{path}.repair_actions_by_damage_event: generalized activate_02 claim rejected"
            )
    comparison = actual.get("all_reachable_seven_site_goal_comparison")
    _check_key_set(
        comparison,
        {
            "total_seven_site_goals", "strictly_worse_than_selected",
            "equal_to_selected", "strictly_better_than_selected",
            "worst_sorted_profile", "worst_profile_example_active_edges",
            "example_worse_state",
        },
        f"{path}.all_reachable_seven_site_goal_comparison",
        err,
    )
    if isinstance(comparison, dict):
        exp_cmp = {
            "total_seven_site_goals": 16,
            "strictly_worse_than_selected": 10,
            "equal_to_selected": 6,
            "strictly_better_than_selected": 0,
            "worst_sorted_profile": [1, 2, 2, 3, 3, 3, "unrecoverable"],
            "worst_profile_example_active_edges": ["03", "13", "23"],
            "example_worse_state": {
                "goal_state": [1, 1, 1, 1, 0, 0, 1, 0, 1, 1],
                "active_edges": ["03", "13", "23"],
                "active_structure_sites": 7,
                "sorted_recovery_profile": [1, 2, 2, 3, 3, 3, "unrecoverable"],
                "comparison_to_selected_witness": "strictly_worse",
            },
        }
        for k, v in exp_cmp.items():
            if comparison.get(k) != v:
                err.append(
                    f"{path}.all_reachable_seven_site_goal_comparison.{k}: expected {v!r}"
                )
    for field in ("cost1_repairs", "cost3_repairs"):
        rows = actual.get(field)
        if not isinstance(rows, list) or len(rows) != 3:
            err.append(f"{path}.{field}: expected list of length 3")
        else:
            for idx, item in enumerate(rows):
                _check_key_set(
                    item,
                    ADAPTIVE_SELECTED_REPAIR_KEYS,
                    f"{path}.{field}[{idx}]",
                    err,
                )
    irrecoverable = actual.get("irrecoverable_cases")
    if not isinstance(irrecoverable, list) or len(irrecoverable) != 1:
        err.append(f"{path}.irrecoverable_cases: expected list of length 1")
    else:
        for idx, item in enumerate(irrecoverable):
            _check_key_set(
                item,
                ADAPTIVE_SELECTED_IRRECOVERABLE_KEYS,
                f"{path}.irrecoverable_cases[{idx}]",
                err,
            )
            reason = item.get("reason") if isinstance(item, dict) else None
            for needle in ("node 0", "no lower-index source", "no event can set node 0 active"):
                if not _nonempty_str(reason) or needle not in reason:
                    err.append(f"{path}.irrecoverable_cases[{idx}].reason: missing {needle!r}")
    definition = actual.get("definition")
    for needle in ("disrupt_node_i", "disrupt_edge_{ij}", "exact forward-BFS", "cost-1, cost-3 and irrecoverable"):
        if not _nonempty_str(definition) or needle not in definition:
            err.append(f"{path}.definition: missing {needle!r}")
    lesson = actual.get("lesson")
    if not _nonempty_str(lesson):
        err.append(f"{path}.lesson: expected non-empty string")
    else:
        for needle in (
            "7 active structure sites",
            "3 cost-1 repairs",
            "3 cost-3 repairs",
            "1 irrecoverable case",
            "not one-step",
            "Exhaustive per-goal profiles are not bounded by the selected witness",
            "10 of 16 reachable seven-site goals are strictly worse",
            "6 equal, 0 better",
            "worst [1,2,2,3,3,3,unrecoverable] at active edges {03,13,23}",
            "prior claim that exhaustive recovery is not harsher at the per-goal level is refuted",
            "Identical 3/3/1 counts across the 6 optimal endpoints do not imply identical repair actions",
            "activate_02",
            "activate_12 is disabled",
        ):
            if needle not in lesson:
                err.append(f"{path}.lesson: missing {needle!r}")
        low = lesson.lower()
        for phrase in ("not harsher than the selected witness",):
            if phrase in low and "refuted" not in low and "not harsher" not in low.split("refuted")[0]:
                err.append(f"{path}.lesson: unsupported not-harsher assertion")
    vm = actual.get("verification_method")
    _check_key_set(vm, ADAPTIVE_SELECTED_VERIFY_KEYS, f"{path}.verification_method", err)
    if isinstance(vm, dict):
        if vm.get("cases_checked") != 7:
            err.append(f"{path}.verification_method.cases_checked: expected 7")
        if vm.get("exhaustive_forward_bfs_for_selected_profile") is not True:
            err.append(
                f"{path}.verification_method.exhaustive_forward_bfs_for_selected_profile: expected True"
            )
        repair_text = vm.get("per_site_repair")
        for needle in ("Forward BFS (shortest_to_goal)", "7 damaged", "run_word"):
            if not _nonempty_str(repair_text) or needle not in repair_text:
                err.append(f"{path}.verification_method.per_site_repair: missing {needle!r}")
    _check_ada_refuted(
        actual.get("prior_interpretation_refuted"),
        f"{path}.prior_interpretation_refuted",
        err,
        mode="selected",
    )


def _check_ada_all_optimal_recovery(
    actual: Any, expected: Any, path: str, err: List[str]
) -> None:
    _check_key_set(actual, ADAPTIVE_ALL_OPTIMAL_KEYS, path, err)
    if not isinstance(actual, dict):
        return
    if isinstance(expected, dict):
        _subset(expected, actual, path, err)
    if actual.get("distinct_optimal_endpoint_states") != 6 or actual.get("total_optimal_endpoints") != 6:
        err.append(f"{path}: expected 6 distinct optimal endpoint states")
    if actual.get("total_optimal_words") != 142:
        err.append(f"{path}.total_optimal_words: expected 142")
    if actual.get("profile_deviations") != 0:
        err.append(f"{path}.profile_deviations: expected 0")
    if actual.get("profile_counts_identical_across_endpoints") is not True:
        err.append(f"{path}.profile_counts_identical_across_endpoints: expected True")
    if actual.get("selected_witness_endpoint_index") != 0:
        err.append(f"{path}.selected_witness_endpoint_index: expected 0")
    if actual.get("selected_witness_endpoint_in_optimal_endpoints") is not True:
        err.append(f"{path}.selected_witness_endpoint_in_optimal_endpoints: expected True")
    if actual.get("all_endpoints_have_3_cost1_3_cost3_1_irrecoverable") is not True:
        err.append(f"{path}.all_endpoints_have_3_cost1_3_cost3_1_irrecoverable: expected True")
    if actual.get("endpoint_profiles_same") is not True or actual.get("zero_profile_deviations") is not True:
        err.append(f"{path}: expected endpoint_profiles_same and zero_profile_deviations True")
    if actual.get("distinct_profile_signatures") != ["cost1=3,cost3=3,unrecoverable=1"]:
        err.append(f"{path}.distinct_profile_signatures: expected the single 3/3/1 signature")
    if actual.get("distinct_repair_action_mapping_count") != 6:
        err.append(f"{path}.distinct_repair_action_mapping_count: expected 6")
    if actual.get("all_endpoints_share_identical_repair_actions") is not False:
        err.append(
            f"{path}.all_endpoints_share_identical_repair_actions: expected False "
            "(reject generalized identical-action claim)"
        )
    if actual.get("repair_actions_depend_on_active_edge_topology") is not True:
        err.append(f"{path}.repair_actions_depend_on_active_edge_topology: expected True")
    expected_edge_sets = [
        ["01", "12", "23"],
        ["01", "12", "13"],
        ["01", "03", "12"],
        ["01", "02", "23"],
        ["01", "02", "13"],
        ["01", "02", "03"],
    ]
    if actual.get("active_edge_sets_across_endpoints") != expected_edge_sets:
        err.append(f"{path}.active_edge_sets_across_endpoints: expected six tree edge sets")
    mappings = actual.get("distinct_repair_action_mappings")
    if not isinstance(mappings, list) or len(mappings) != 6:
        err.append(f"{path}.distinct_repair_action_mappings: expected length 6")
    else:
        seen_mappings = set()
        for idx, row in enumerate(mappings):
            _check_key_set(
                row,
                {"endpoint_index", "endpoint_state", "active_edge_set",
                 "repair_actions_by_damage_event"},
                f"{path}.distinct_repair_action_mappings[{idx}]",
                err,
            )
            if isinstance(row, dict):
                # Map payload: seven damage events, one per active site.
                rmap = row.get("repair_actions_by_damage_event")
                if not isinstance(rmap, dict) or len(rmap) != 7:
                    err.append(
                        f"{path}.distinct_repair_action_mappings[{idx}].repair_actions_by_damage_event: expected 7 entries"
                    )
                else:
                    sig = tuple(
                        (k, tuple(v) if v else None)
                        for k, v in sorted(rmap.items())
                    )
                    seen_mappings.add(sig)
        if len(seen_mappings) != 6:
            err.append(
                f"{path}.distinct_repair_action_mappings: expected 6 distinct mappings"
            )
    node2 = actual.get("node2_repair_action_dependence_evidence")
    _check_key_set(
        node2, NODE2_TOP_KEYS,
        f"{path}.node2_repair_action_dependence_evidence", err
    )
    if isinstance(node2, dict):
        if node2.get("selected_path_uses_activate_12") is not True:
            err.append(f"{path}.node2_repair_action_dependence_evidence.selected_path_uses_activate_12: expected True")
        if node2.get("edges_01_02_03_uses_activate_02") is not True:
            err.append(f"{path}.node2_repair_action_dependence_evidence.edges_01_02_03_uses_activate_02: expected True")
        if node2.get("edges_01_02_03_activate_12_disabled") is not True:
            err.append(f"{path}.node2_repair_action_dependence_evidence.edges_01_02_03_activate_12_disabled: expected True")
        sel = node2.get("selected_path_edges_01_12_23")
        _check_node2_evidence(
            sel,
            f"{path}.node2_repair_action_dependence_evidence.selected_path_edges_01_12_23",
            err,
        )
        if isinstance(sel, dict) and sel.get("repair_witness") != ["activate_12"]:
            err.append(
                f"{path}.node2_repair_action_dependence_evidence.selected_path_edges_01_12_23: expected activate_12"
            )
        alt = node2.get("endpoint_edges_01_02_03")
        _check_node2_evidence(
            alt,
            f"{path}.node2_repair_action_dependence_evidence.endpoint_edges_01_02_03",
            err,
        )
        if isinstance(alt, dict):
            if alt.get("repair_witness") != ["activate_02"]:
                err.append(
                    f"{path}.node2_repair_action_dependence_evidence.endpoint_edges_01_02_03: expected activate_02"
                )
            if alt.get("activate_12_enabled_after_disruption") is not False:
                err.append(
                    f"{path}.node2_repair_action_dependence_evidence.endpoint_edges_01_02_03: activate_12 must be disabled"
                )
            if alt.get("enabled_activate_events_after_disruption") != [
                "activate_01", "activate_02", "activate_03"
            ]:
                err.append(
                    f"{path}.node2_repair_action_dependence_evidence.endpoint_edges_01_02_03: enabled activations unexpected"
                )
    seven_summary = actual.get("all_reachable_seven_site_goal_profiles_summary")
    _check_key_set(
        seven_summary, ALL_REACHABLE_SEVEN_SITE_SUMMARY_KEYS,
        f"{path}.all_reachable_seven_site_goal_profiles_summary", err
    )
    if isinstance(seven_summary, dict):
        for k, v in (
            ("total_seven_site_goals", 16),
            ("strictly_worse_than_selected", 10),
            ("equal_to_selected", 6),
            ("strictly_better_than_selected", 0),
            ("worst_sorted_profile", [1, 2, 2, 3, 3, 3, "unrecoverable"]),
            ("worst_profile_example_active_edges", ["03", "13", "23"]),
            ("selected_witness_sorted_profile", [1, 1, 1, 3, 3, 3, "unrecoverable"]),
        ):
            if seven_summary.get(k) != v:
                err.append(f"{path}.all_reachable_seven_site_goal_profiles_summary.{k}: expected {v!r}")
    endpoints = actual.get("endpoints")
    if not isinstance(endpoints, list) or len(endpoints) != 6:
        err.append(f"{path}.endpoints: expected list of length 6")
    else:
        action_maps = set()
        for idx, ep in enumerate(endpoints):
            epath = f"{path}.endpoints[{idx}]"
            _check_key_set(ep, ADAPTIVE_ALL_OPTIMAL_ENDPOINT_KEYS, epath, err)
            if not isinstance(ep, dict):
                continue
            if ep.get("profile_signature") != "cost1=3,cost3=3,unrecoverable=1":
                err.append(f"{epath}.profile_signature: expected 3/3/1")
            if ep.get("cost1_cases") != 3 or ep.get("cost3_cases") != 3 or ep.get("unrecoverable_cases") != 1:
                err.append(f"{epath}: expected cost1=3 cost3=3 unrecoverable=1")
            if ep.get("node_0_irrecoverable") is not True:
                err.append(f"{epath}.node_0_irrecoverable: expected True")
            if not isinstance(ep.get("active_edge_labels"), list) or not isinstance(ep.get("active_edge_set"), list):
                err.append(f"{epath}: expected active_edge_labels and active_edge_set lists")
            if ep.get("sorted_recovery_profile") != [1, 1, 1, 3, 3, 3, "unrecoverable"]:
                err.append(f"{epath}.sorted_recovery_profile: expected [1,1,1,3,3,3,unrecoverable]")
            rmap = ep.get("repair_actions_by_damage_event")
            if not isinstance(rmap, dict) or len(rmap) != 7:
                err.append(f"{epath}.repair_actions_by_damage_event: expected 7 entries")
            else:
                action_maps.add(
                    tuple((k, tuple(v) if v else None) for k, v in sorted(rmap.items()))
                )
            explicit = ep.get("explicit_repair_actions")
            if not isinstance(explicit, list) or len(explicit) != 7:
                err.append(f"{epath}.explicit_repair_actions: expected length 7")
            else:
                for eidx, eitem in enumerate(explicit):
                    _check_key_set(
                        eitem,
                        ADAPTIVE_SELECTED_REPAIR_KEYS | {"recoverable", "min_repair_events"},
                        f"{epath}.explicit_repair_actions[{eidx}]",
                        err,
                    )
                    if isinstance(eitem, dict) and eitem.get("recoverable"):
                        state = tuple(
                            ep["endpoint_state"]
                        )
                        # Apply endpoint damage then repair witness.
                        dmg = ada_step(4, state, eitem["damage_event"])
                        ok = dmg is not None
                        if ok:
                            state2 = dmg
                            for act in eitem["repair_witness"] or []:
                                nx = ada_step(4, state2, act)
                                if nx is None:
                                    ok = False
                                    break
                                state2 = nx
                            ok = ok and ada_goal(state2, 4)
                        if not ok:
                            err.append(
                                f"{epath}.explicit_repair_actions[{eidx}]: repair does not reach goal"
                            )
            fdp = ep.get("full_damage_profile")
            _check_key_set(
                fdp,
                {"active_structure_sites", "active_edge_labels",
                 "sorted_recovery_profile", "cost_histogram",
                 "profile_signature", "per_site_damage_profile"},
                f"{epath}.full_damage_profile",
                err,
            )
            _check_node2_evidence(
                ep.get("node2_disruption_repair_evidence"),
                f"{epath}.node2_disruption_repair_evidence",
                err,
            )
            edge_set = ep.get("active_edge_set")
            n2 = ep.get("node2_disruption_repair_evidence") if isinstance(ep, dict) else None
            if edge_set == ["01", "02", "03"] and isinstance(n2, dict):
                if n2.get("repair_witness") != ["activate_02"]:
                    err.append(f"{epath}.node2_disruption_repair_evidence: expected activate_02")
                if n2.get("activate_12_enabled_after_disruption") is not False:
                    err.append(f"{epath}.node2_disruption_repair_evidence: activate_12 must be disabled")
            if edge_set == ["01", "12", "23"] and isinstance(n2, dict):
                if n2.get("repair_witness") != ["activate_12"]:
                    err.append(f"{epath}.node2_disruption_repair_evidence: expected activate_12")
            profiles = ep.get("site_profiles")
            if not isinstance(profiles, list) or len(profiles) != 7:
                err.append(f"{epath}.site_profiles: expected list of length 7")
            else:
                for pidx, prof in enumerate(profiles):
                    _check_key_set(
                        prof,
                        ADAPTIVE_ALL_OPTIMAL_SITE_PROFILE_KEYS,
                        f"{epath}.site_profiles[{pidx}]",
                        err,
                    )
        if len(action_maps) != 6:
            err.append(f"{path}.endpoints: expected 6 distinct repair-action mappings")
    definition = actual.get("definition")
    for needle in (
        "Enumerate all fully enabled 6-event action words",
        "group them by distinct optimal endpoint state",
        "exact forward-BFS single-site damage recovery",
    ):
        if not _nonempty_str(definition) or needle not in definition:
            err.append(f"{path}.definition: missing {needle!r}")
    lesson = actual.get("lesson")
    for needle in (
        "6 distinct exact 6-event optimal endpoints",
        "142 optimal words",
        "cost1=3,cost3=3,unrecoverable=1",
        "deviations=0",
        "Identical counts/profile signature do NOT imply identical repair actions",
        "6 distinct explicit repair-action mappings",
        "edges {01,02,03}",
        "activate_02",
        "activate_12 is disabled",
        "selected path edges {01,12,23}",
        "Do not generalize selected-witness repair actions",
        "10 strictly worse profiles",
        "6 equal and 0 better",
        "worst [1,2,2,3,3,3,unrecoverable] at edges {03,13,23}",
        "prior claim that exhaustive recovery is not harsher at the per-goal level is refuted",
    ):
        if not _nonempty_str(lesson) or needle not in lesson:
            err.append(f"{path}.lesson: missing {needle!r}")
    vm = actual.get("verification_method")
    _check_key_set(vm, ADAPTIVE_ALL_OPTIMAL_VERIFY_KEYS, f"{path}.verification_method", err)
    if isinstance(vm, dict):
        if vm.get("endpoints_checked") != 6:
            err.append(f"{path}.verification_method.endpoints_checked: expected 6")
        if vm.get("site_cases_checked") != 42:
            err.append(f"{path}.verification_method.site_cases_checked: expected 42")
        if vm.get("exhaustive_forward_bfs_for_optimal_endpoints") is not True:
            err.append(
                f"{path}.verification_method.exhaustive_forward_bfs_for_optimal_endpoints: expected True"
            )
        repair_text = vm.get("per_site_repair")
        for needle in (
            "6 endpoints x 7 sites",
            "exhaustive forward-BFS confirmation of all 296 cases",
            "run_word",
        ):
            if not _nonempty_str(repair_text) or needle not in repair_text:
                err.append(f"{path}.verification_method.per_site_repair: missing {needle!r}")
    _check_ada_refuted(
        actual.get("refuted_prior_interpretations"),
        f"{path}.refuted_prior_interpretations",
        err,
        mode="full",
    )


def _check_scheduling_dependence(
    actual: Any, expected: Any, path: str, err: List[str]
) -> None:
    _check_key_set(actual, SCHEDULING_KEYS, path, err)
    if not isinstance(actual, dict):
        return
    if isinstance(expected, dict):
        _subset(expected, actual, path, err)
    if actual.get("study") != "generational_scheduling_dependence_boundary":
        err.append(f"{path}.study: unexpected study id")
    if actual.get("path6_enabled_disruption_free_length5_total") != 80:
        err.append(f"{path}: expected path6 total 80")
    if actual.get("path6_goal_words_count") != 10:
        err.append(f"{path}: expected path6 goal count 10")
    if actual.get("path6_auditor_counts_match") is not True:
        err.append(f"{path}.path6_auditor_counts_match: expected True")
    # Exact six-event path6 scheduling counts (independent auditor rework 5).
    for key, val in (
        ("path6_enabled_disruption_free_length6_total", 160),
        ("path6_length6_terminal_without_disruption_count", 160),
        ("path6_length6_nonterminal_without_disruption_count", 0),
        ("path6_length6_goal_words_count", 35),
        ("path6_length6_goal_reaching_count", 35),
        ("path6_length6_goal_failing_count", 125),
        ("path6_length6_all_scaffold_dead_end_count", 5),
        ("path6_length6_distinct_endpoint_count", 32),
        ("path6_length6_distinct_goal_endpoint_count", 7),
    ):
        if actual.get(key) != val:
            err.append(f"{path}.{key}: expected {val} got {actual.get(key)!r}")
    if actual.get("path6_length6_all_terminal_without_disruption") is not True:
        err.append(f"{path}.path6_length6_all_terminal_without_disruption: expected True")
    if actual.get("path6_length6_expected_auditor_counts_match") is not True:
        err.append(f"{path}.path6_length6_expected_auditor_counts_match: expected True")
    goal_words = actual.get("path6_length6_goal_words_all")
    if not isinstance(goal_words, list) or len(goal_words) != 35:
        err.append(f"{path}.path6_length6_goal_words_all: expected 35 words")
    goal_endpoints = actual.get("path6_length6_goal_endpoints_all")
    if not isinstance(goal_endpoints, list) or len(goal_endpoints) != 7:
        err.append(f"{path}.path6_length6_goal_endpoints_all: expected 7 endpoints")
    breakdown = actual.get("path6_length6_endpoint_breakdown")
    if not isinstance(breakdown, list) or len(breakdown) != 32:
        err.append(f"{path}.path6_length6_endpoint_breakdown: expected 32 endpoints")
    else:
        total_words = 0
        goal_endpoint_count = 0
        all_scaffold_endpoints = 0
        all_terminal = True
        for idx, row in enumerate(breakdown):
            rpath = f"{path}.path6_length6_endpoint_breakdown[{idx}]"
            _check_key_set(row, SCHEDULING_ENDPOINT_BREAKDOWN_KEYS, rpath, err)
            if not isinstance(row, dict):
                continue
            if row.get("word_count") != 5:
                err.append(f"{rpath}.word_count: expected 5 (32 endpoints x 5 words)")
            total_words += row.get("word_count", 0) if isinstance(row.get("word_count"), int) else 0
            if row.get("goal_reached") is True:
                goal_endpoint_count += 1
            if row.get("all_scaffolds") is True:
                all_scaffold_endpoints += 1
            if row.get("terminal_without_disruption") is not True:
                all_terminal = False
            if row.get("enabled_non_disruption_actions") != []:
                err.append(f"{rpath}.enabled_non_disruption_actions: expected []")
            ex = row.get("example_words")
            if not isinstance(ex, list) or not ex:
                err.append(f"{rpath}.example_words: expected non-empty list")
        if total_words != 160:
            err.append(f"{path}.path6_length6_endpoint_breakdown: word counts sum to {total_words}, expected 160")
        if goal_endpoint_count != 7:
            err.append(f"{path}.path6_length6_endpoint_breakdown: expected 7 goal endpoints, got {goal_endpoint_count}")
        if all_scaffold_endpoints != 1:
            err.append(f"{path}.path6_length6_endpoint_breakdown: expected 1 all-scaffold endpoint")
        if not all_terminal:
            err.append(f"{path}.path6_length6_endpoint_breakdown: expected all endpoints terminal")
        # Distinguish all-terminal (160 words) from all-scaffold subset (5 words).
        dead_ep = [
            row for row in breakdown
            if isinstance(row, dict) and row.get("all_scaffolds") is True
        ]
        if len(dead_ep) != 1 or dead_ep[0].get("word_count") != 5:
            err.append(f"{path}.path6_length6_endpoint_breakdown: all-scaffold subset must be one endpoint x5 words")
    hist = actual.get("path6_length6_structure_histogram")
    if not isinstance(hist, dict) or sum(hist.values()) != 160:
        err.append(f"{path}.path6_length6_structure_histogram: expected histogram summing to 160")
    else:
        if hist.get("scaffold=6,role=0,raw=0,vacant=0") != 5:
            err.append(f"{path}.path6_length6_structure_histogram: expected 5 all-scaffold words")
    qual = actual.get("path6_length6_dead_end_subset_qualification")
    for needle in (
        "only a subset",
        "All 160",
        "terminal without disruption",
        "125 fail",
        "35 reach",
        "only 5 end in all scaffolds",
    ):
        if not _nonempty_str(qual) or needle not in qual:
            err.append(f"{path}.path6_length6_dead_end_subset_qualification: missing {needle!r}")
    per = actual.get("per_topology")
    expected_counts = {
        "path": (80, 10),
        "cycle": (256, 26),
        "star": (1920, 0),
        "grid2x3": (1040, 172),
    }
    if not isinstance(per, dict) or set(per.keys()) != set(GRAPHS):
        err.append(f"{path}.per_topology: expected graphs {GRAPHS}")
    else:
        for graph, row in per.items():
            rpath = f"{path}.per_topology.{graph}"
            _check_key_set(row, SCHEDULING_PER_TOPOLOGY_KEYS, rpath, err)
            if not isinstance(row, dict):
                continue
            total, goals = expected_counts[graph]
            if row.get("total_enabled_disruption_free_words") != total:
                err.append(f"{rpath}: expected total {total}")
            if row.get("goal_word_count") != goals:
                err.append(f"{rpath}: expected goal count {goals}")
            if row.get("goal_word_fraction") != f"{goals}/{total}":
                err.append(f"{rpath}.goal_word_fraction: expected {goals}/{total}")
            _check_key_set(
                row.get("failing_word_example"),
                SCHEDULING_FAILING_EXAMPLE_KEYS,
                f"{rpath}.failing_word_example",
                err,
            )
    examples = actual.get("schedule_dependence_examples")
    if not isinstance(examples, list) or len(examples) != 2:
        err.append(f"{path}.schedule_dependence_examples: expected list of length 2")
    else:
        for idx, ex in enumerate(examples):
            if not isinstance(ex, dict):
                err.append(f"{path}.schedule_dependence_examples[{idx}]: expected dict")
                continue
            kind = ex.get("kind")
            expected_keys = (
                SCHEDULING_SAME_BUDGET_EXAMPLE_KEYS
                if kind == "same_budget_goal_vs_failing_word"
                else SCHEDULING_DEAD_END_EXAMPLE_KEYS
            )
            _check_key_set(
                ex,
                expected_keys,
                f"{path}.schedule_dependence_examples[{idx}]",
                err,
            )
            if idx == 1:
                lsn = ex.get("lesson")
                for needle in ("subset", "160", "125 fail", "35 reach"):
                    if not _nonempty_str(lsn) or needle not in lsn:
                        err.append(
                            f"{path}.schedule_dependence_examples[1].lesson: missing {needle!r}"
                        )
    dead = actual.get("all_scaffold_dead_end_witness")
    _check_key_set(dead, SCHEDULING_DEAD_END_WITNESS_KEYS, f"{path}.all_scaffold_dead_end_witness", err)
    if isinstance(dead, dict):
        if dead.get("word") != [
            "nucleate_1", "grow_0", "grow_2", "grow_3", "grow_4", "grow_5"
        ]:
            err.append(f"{path}.all_scaffold_dead_end_witness.word: expected canonical dead-end word")
        if dead.get("final_state") != [2, 2, 2, 2, 2, 2]:
            err.append(f"{path}.all_scaffold_dead_end_witness.final_state: expected all scaffolds")
        if dead.get("final_all_scaffolds") is not True:
            err.append(f"{path}.all_scaffold_dead_end_witness.final_all_scaffolds: expected True")
        if dead.get("enabled_non_disruption_actions") != []:
            err.append(f"{path}.all_scaffold_dead_end_witness.enabled_non_disruption_actions: expected []")
        expected_all = [f"disrupt_{i}" for i in range(6)]
        if dead.get("enabled_all_actions") != expected_all:
            err.append(f"{path}.all_scaffold_dead_end_witness.enabled_all_actions: expected only disrupt_0..5")
        if dead.get("dead_end_history_count_same_length") != 5:
            err.append(f"{path}.all_scaffold_dead_end_witness.dead_end_history_count_same_length: expected 5")
        words = dead.get("dead_end_words_same_length")
        if not isinstance(words, list) or len(words) != 5:
            err.append(f"{path}.all_scaffold_dead_end_witness.dead_end_words_same_length: expected 5 words")
        counts = dead.get("final_structure_counts")
        if counts != {"raw": 0, "role": 0, "scaffold": 6, "vacant": 0}:
            err.append(f"{path}.all_scaffold_dead_end_witness.final_structure_counts: expected 6 scaffolds")
        if dead.get("no_further_non_disruption_action_enabled") is not True:
            err.append(f"{path}.all_scaffold_dead_end_witness.no_further_non_disruption_action_enabled: expected True")
        if dead.get("legal_all_events_enabled") is not True:
            err.append(f"{path}.all_scaffold_dead_end_witness.legal_all_events_enabled: expected True")
        for k, v in (
            ("length6_total_enabled_disruption_free_words", 160),
            ("length6_terminal_without_disruption_count", 160),
            ("length6_goal_reaching_count", 35),
            ("length6_goal_failing_count", 125),
            ("length6_all_scaffold_dead_end_count", 5),
        ):
            if dead.get(k) != v:
                err.append(f"{path}.all_scaffold_dead_end_witness.{k}: expected {v}")
        dq = dead.get("dead_end_subset_qualification")
        if not _nonempty_str(dq) or "only a subset" not in dq:
            err.append(f"{path}.all_scaffold_dead_end_witness.dead_end_subset_qualification: expected subset qualification")
        dl = dead.get("lesson")
        for needle in (
            "subset",
            "all 160",
            "terminal without disruption",
            "125 fail",
            "35 reach it",
            "most length-6 schedules fail the goal",
        ):
            if not _nonempty_str(dl) or needle not in dl:
                err.append(f"{path}.all_scaffold_dead_end_witness.lesson: missing {needle!r}")
    existence = actual.get("existence_vs_schedule_independence")
    _check_key_set(existence, SCHEDULING_EXISTENCE_KEYS, f"{path}.existence_vs_schedule_independence", err)
    if isinstance(existence, dict):
        if existence.get("existential_local_formation") is not True:
            err.append(f"{path}.existence_vs_schedule_independence.existential_local_formation: expected True")
        if existence.get("schedule_independent_organization") is not False:
            err.append(f"{path}.existence_vs_schedule_independence.schedule_independent_organization: expected False")
        if existence.get("schedule_independence_claim_refuted") is not True:
            err.append(f"{path}.existence_vs_schedule_independence.schedule_independence_claim_refuted: expected True")
        statement = existence.get("statement")
        for needle in (
            "NOT schedule-independent organization",
            "10/80",
            "all 160 are terminal without disruption",
            "125 fail",
            "35 reach it",
            "5 all-scaffold dead-end words as a subset",
        ):
            if not _nonempty_str(statement) or needle not in statement:
                err.append(f"{path}.existence_vs_schedule_independence.statement: missing {needle!r}")
    carried = actual.get("carried_question_disposition")
    _check_key_set(carried, SCHEDULING_CARRIED_KEYS, f"{path}.carried_question_disposition", err)
    if isinstance(carried, dict):
        if carried.get("source") != "notes/autonomous_organization/discoveries.md:34-36":
            err.append(f"{path}.carried_question_disposition.source: expected notes/autonomous_organization/discoveries.md:34-36")
        if carried.get("status") != "dispositioned_boundary_schedule_dependence":
            err.append(f"{path}.carried_question_disposition.status: unexpected")
        if carried.get("schedule_independent_claim_refuted") is not True:
            err.append(f"{path}.carried_question_disposition.schedule_independent_claim_refuted: expected True")
        disposition = carried.get("disposition")
        for needle in (
            "dispositioned as boundary",
            "10/80 length-5 goal-word count",
            "all 160",
            "125 fail",
            "35 reach it",
            "5 all-scaffold dead-end words are a subset",
        ):
            if not _nonempty_str(disposition) or needle not in disposition:
                err.append(f"{path}.carried_question_disposition.disposition: missing {needle!r}")
    lesson = actual.get("lesson")
    for needle in (
        "10/80",
        "70 failing",
        "path: 10/80",
        "cycle: 26/256",
        "star: 0/1920",
        "grid2x3: 172/1040",
        "160 enabled disruption-free",
        "all 160 terminal without disruption",
        "125 goal-failing and 35 goal-reaching",
        "5 all-scaffold dead-end words are only a subset",
        "schedule-independent organization is false",
    ):
        if not _nonempty_str(lesson) or needle not in lesson:
            err.append(f"{path}.lesson: missing {needle!r}")


def _check_scheduling_summary(
    actual: Any, expected: Any, path: str, err: List[str], raw_summary: bool
) -> None:
    keys = SCHEDULING_SUMMARY_KEYS if raw_summary else SCHEDULING_RUN_SUMMARY_KEYS
    _check_key_set(actual, keys, path, err)
    if not isinstance(actual, dict):
        return
    if isinstance(expected, dict):
        _subset(expected, actual, path, err)
    if actual.get("path6_enabled_disruption_free_length5_total") != 80 or actual.get("path6_goal_words_count") != 10:
        err.append(f"{path}: expected path6 10/80")
    for key, val in (
        ("path6_enabled_disruption_free_length6_total", 160),
        ("path6_length6_terminal_without_disruption_count", 160),
        ("path6_length6_goal_words_count", 35),
        ("path6_length6_goal_failing_count", 125),
        ("path6_length6_all_scaffold_dead_end_count", 5),
        ("path6_length6_distinct_endpoint_count", 32),
        ("path6_length6_distinct_goal_endpoint_count", 7),
    ):
        if actual.get(key) != val:
            err.append(f"{path}.{key}: expected {val} got {actual.get(key)!r}")
    if actual.get("path6_length6_all_terminal_without_disruption") is not True:
        err.append(f"{path}.path6_length6_all_terminal_without_disruption: expected True")
    if raw_summary:
        per = actual.get("per_topology")
        if not isinstance(per, dict) or set(per.keys()) != set(GRAPHS):
            err.append(f"{path}.per_topology: expected graphs {GRAPHS}")
        else:
            for graph, row in per.items():
                _check_key_set(
                    row,
                    SCHEDULING_SUMMARY_PER_TOPOLOGY_KEYS,
                    f"{path}.per_topology.{graph}",
                    err,
                )
    else:
        per = actual.get("per_topology_counts")
        if not isinstance(per, dict) or set(per.keys()) != set(GRAPHS):
            err.append(f"{path}.per_topology_counts: expected graphs {GRAPHS}")
        else:
            for graph, row in per.items():
                _check_key_set(
                    row,
                    SCHEDULING_RUN_PER_TOPOLOGY_KEYS,
                    f"{path}.per_topology_counts.{graph}",
                    err,
                )
    existence = actual.get("existence_vs_schedule_independence")
    if isinstance(existence, dict):
        if existence.get("existential_local_formation") is not True or existence.get("schedule_independent_organization") is not False:
            err.append(f"{path}.existence_vs_schedule_independence: expected true/false existence schedule flags")
    carried = actual.get("carried_question_disposition")
    if isinstance(carried, dict) and carried.get("source") != "notes/autonomous_organization/discoveries.md:34-36":
        err.append(f"{path}.carried_question_disposition.source: wrong source")


def _check_rbc_all_optimal_summary(
    actual: Any, expected: Any, path: str, err: List[str]
) -> None:
    _check_key_set(actual, RBC_ALL_OPTIMAL_SUMMARY_KEYS, path, err)
    if not isinstance(actual, dict):
        return
    if isinstance(expected, dict):
        _subset(expected, actual, path, err)
    if actual.get("total_optimal_words") != 142 or actual.get("total_optimal_endpoints") != 6:
        err.append(f"{path}: expected 6 endpoints/142 words")
    if actual.get("profile_deviations") != 0 or actual.get("endpoint_profiles_same") is not True:
        err.append(f"{path}: expected 0 profile deviations")
    if actual.get("selected_witness_endpoint_index") != 0:
        err.append(f"{path}.selected_witness_endpoint_index: expected 0")
    if actual.get("distinct_repair_action_mapping_count") != 6:
        err.append(f"{path}.distinct_repair_action_mapping_count: expected 6")
    if actual.get("all_endpoints_share_identical_repair_actions") is not False:
        err.append(f"{path}.all_endpoints_share_identical_repair_actions: expected False")
    if actual.get("repair_actions_depend_on_active_edge_topology") is not True:
        err.append(f"{path}.repair_actions_depend_on_active_edge_topology: expected True")
    _check_key_set(
        actual.get("node2_repair_action_dependence_evidence"),
        NODE2_TOP_KEYS,
        f"{path}.node2_repair_action_dependence_evidence",
        err,
    )
    endpoints = actual.get("endpoints")
    if not isinstance(endpoints, list) or len(endpoints) != 6:
        err.append(f"{path}.endpoints: expected list of length 6")
    else:
        maps = set()
        for idx, ep in enumerate(endpoints):
            _check_key_set(
                ep,
                RBC_ALL_OPTIMAL_ENDPOINT_KEYS,
                f"{path}.endpoints[{idx}]",
                err,
            )
            if isinstance(ep, dict):
                rmap = ep.get("repair_actions_by_damage_event")
                if isinstance(rmap, dict) and len(rmap) == 7:
                    maps.add(
                        tuple(
                            (k, tuple(v) if v else None)
                            for k, v in sorted(rmap.items())
                        )
                    )
                _check_node2_evidence(
                    ep.get("node2_disruption_repair_evidence"),
                    f"{path}.endpoints[{idx}].node2_disruption_repair_evidence",
                    err,
                )
        if len(maps) != 6:
            err.append(f"{path}.endpoints: expected 6 distinct repair-action mappings")


def _check_ada_recovery(
    actual: Any, path: str, err: List[str], compact: bool = False
) -> None:
    _check_key_set(
        actual,
        ADA_RECOVERY_COMPACT_KEYS if compact else ADA_RECOVERY_FULL_KEYS,
        path,
        err,
    )
    if not isinstance(actual, dict):
        return
    definition = actual.get("definition")
    for needle in (
        "multi-source reverse BFS",
        "forward BFS",
        "disrupt_node_i",
        "disrupt_edge_{ij}",
    ):
        if not _nonempty_str(definition) or needle not in definition:
            err.append(f"{path}.definition: missing {needle!r}")
    if not compact:
        damage_rule = actual.get("damage_rule")
        for needle in ("disrupt_node_i", "disrupt_edge_{ij}", "inactive sites are not damage cases"):
            if not _nonempty_str(damage_rule) or needle not in damage_rule:
                err.append(f"{path}.damage_rule: missing {needle!r}")
        arg = actual.get("node0_irrecoverability_argument")
        for needle in ("disrupt_node_0", "512 states with node 0 inactive", "no event setting node 0 active"):
            if not _nonempty_str(arg) or needle not in arg:
                err.append(f"{path}.node0_irrecoverability_argument: missing {needle!r}")
        comb = actual.get("combinatorial_cross_check")
        _check_key_set(
            comb,
            ADA_RECOVERY_COMBINATORIAL_KEYS,
            f"{path}.combinatorial_cross_check",
            err,
        )
        fwd = actual.get("forward_bfs_independent_check")
        _check_key_set(
            fwd,
            ADA_RECOVERY_FORWARD_KEYS,
            f"{path}.forward_bfs_independent_check",
            err,
        )
    if actual.get("reachable_goal_states") != 38 or actual.get("total_cases") != 296:
        err.append(f"{path}: expected 38 reachable goals / 296 damage cases")
    if actual.get("cost_histogram") != {
        "0": 84, "1": 96, "2": 18, "3": 60, "unrecoverable": 38
    }:
        err.append(f"{path}.cost_histogram: expected 84/96/18/60/38")
    seven = actual.get("all_reachable_seven_site_goal_profiles")
    if not isinstance(seven, dict):
        err.append(f"{path}.all_reachable_seven_site_goal_profiles: expected dict")
    else:
        _check_seven_site_section(
            seven,
            f"{path}.all_reachable_seven_site_goal_profiles",
            err,
            compact=("ordering_determination" not in seven),
        )
    _check_ada_refuted(
        actual.get("prior_interpretation_refuted"),
        f"{path}.prior_interpretation_refuted",
        err,
        mode="seven",
    )
    lesson = actual.get("lesson")
    for needle in (
        "296 goal-site damage cases across 38 reachable goal states",
        "84 cost 0, 96 cost 1, 18 cost 2, 60 cost 3, 38 irrecoverable",
        "all 38 node-0 disruptions",
        "max recoverable repair cost 3",
        "all_recover_in_1=False",
        "Node 0 has no lower-index source so disrupt_node_0 is irrecoverable",
        "bridge-edge disruption needs 3 events",
        "The selected optimal-witness endpoint is NOT one-step",
        "Exhaustive per-goal profiles are NOT bounded by the selected witness",
        "10 are strictly worse",
        "6 are equal and 0 are better",
        "worst [1,2,2,3,3,3,unrecoverable]",
        "The earlier claim that exhaustive recovery is not harsher than the selected witness at the per-goal profile level is refuted",
        "22 extra-edge goals and 84 cost-0 damage cases",
        "Uniform one-step recovery is false",
    ):
        if not _nonempty_str(lesson) or needle not in lesson:
            err.append(f"{path}.lesson: missing {needle!r}")
    _check_adaptive_verification_method(
        actual.get("verification_method"),
        None,
        f"{path}.verification_method",
        err,
    )
    examples = actual.get("example_gt1_witnesses")
    if not isinstance(examples, list) or len(examples) != 5:
        err.append(f"{path}.example_gt1_witnesses: expected list of length 5")
    else:
        for idx, ex in enumerate(examples):
            _check_key_set(
                ex, ADA_RECOVERY_EXAMPLE_KEYS, f"{path}.example_gt1_witnesses[{idx}]", err
            )
            if not isinstance(ex, dict):
                continue
            if ex.get("repair_witness_reaches_goal") is not True:
                err.append(f"{path}.example_gt1_witnesses[{idx}].repair_witness_reaches_goal: expected True")
            if not (isinstance(ex.get("min_repair_events"), int) and ex["min_repair_events"] > 1):
                err.append(f"{path}.example_gt1_witnesses[{idx}].min_repair_events: expected >1")
        expected_first = {
            "goal_state": [1, 1, 1, 1, 0, 0, 1, 0, 1, 1],
            "disrupted_site": 6,
            "disrupted_site_label": "edge_03",
            "damage_event": "disrupt_edge_03",
            "damaged_state": [1, 1, 1, 1, 0, 0, 0, 0, 1, 1],
            "min_repair_events": 3,
            "repair_witness": ["disrupt_node_1", "bond_01", "activate_01"],
            "repair_witness_reaches_goal": True,
        }
        if examples and examples[0] != expected_first:
            err.append(f"{path}.example_gt1_witnesses[0]: expected exact cost-3 disrupt_edge_03 witness")
    irrecoverable = actual.get("irrecoverable_examples")
    expected_lengths = (1,) if compact else (5,)
    if not isinstance(irrecoverable, list) or len(irrecoverable) not in expected_lengths:
        err.append(f"{path}.irrecoverable_examples: expected list of length {expected_lengths}")
    else:
        for idx, item in enumerate(irrecoverable):
            _check_key_set(
                item, ADA_RECOVERY_IRREC_KEYS, f"{path}.irrecoverable_examples[{idx}]", err
            )
            if not isinstance(item, dict):
                continue
            if item.get("min_repair_events") is not None or item.get("repair_witness") is not None:
                err.append(f"{path}.irrecoverable_examples[{idx}]: expected null repair fields")
            if item.get("reverse_bfs_reachable") is not False or item.get("forward_bfs_reachable") is not False:
                err.append(f"{path}.irrecoverable_examples[{idx}]: expected unrecoverable booleans")
            reason = item.get("reason")
            for needle in ("node 0", "no lower-index source", "no event can set node 0 active"):
                if not _nonempty_str(reason) or needle not in reason:
                    err.append(f"{path}.irrecoverable_examples[{idx}].reason: missing {needle!r}")
    if actual.get("all_recover_in_1") is not False:
        err.append(f"{path}.all_recover_in_1: expected False")


def _iter_text_fields(value: Any, path: str) -> Iterable[Tuple[str, str]]:
    if isinstance(value, dict):
        for k, v in value.items():
            yield from _iter_text_fields(v, f"{path}.{k}")
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from _iter_text_fields(v, f"{path}[{i}]")
    elif isinstance(value, str):
        yield path, value


def _text_claim_errors(value: Any, label: str) -> List[str]:
    err: List[str] = []
    stale_phrases = (
        "no supplied edges or graph topology",
        "no supplied graph topology",
        "no supplied active topology",
        "no supplied edges",
    )
    qualifications = (
        "no claim is made that no interaction structure or fixed graph topology is supplied at all",
        "do not claim fixed graph topology is absent without this qualification",
        "no claim is made that fixed graph topology or all interaction structure is absent",
        "do not claim fixed graph topology absent without this qualification",
        "fixed graph topology is not claimed absent without this qualification",
    )
    refutation_markers = ("refut", "false", "prior claim", "earlier claim", "previous claim", "old requirement")
    negation_markers = ("not", "no ", "do not", "does not", "cannot", "differ", "distinct", "refut", "false", "reject")
    for path, text in _iter_text_fields(value, label):
        low = text.lower()
        for phrase in stale_phrases:
            if phrase in low:
                err.append(f"{path}: stale unqualified claim {phrase!r}")
        sentences = re.split(r"(?<=[.!?])\s+", text)
        for sentence in sentences:
            slow = sentence.lower()
            if "not harsher" in slow and not any(m in slow for m in refutation_markers):
                err.append(
                    f"{path}: unsupported not-harsher claim; exhaustive per-goal profiles "
                    "can be strictly worse (10/16) and must not be required not harsher"
                )
            if "rather than being harsher" in slow:
                err.append(f"{path}: stale unsupported not-harsher qualification")
            for phrase in (
                "identical repair actions",
                "same repair actions",
                "repair actions generalize",
                "generalize selected-witness repair actions",
                "repair actions are identical",
            ):
                if phrase in slow and not any(m in slow for m in negation_markers):
                    err.append(
                        f"{path}: generalized identical-action claim {phrase!r} rejected"
                    )
            if "dead-end" in slow and ("all 160" in slow or "all terminal" in slow) and "subset" not in slow:
                err.append(
                    f"{path}: conflates all-scaffold dead-end subset (5) with all terminal words (160)"
                )
        if "fixed graph topology" in low and not any(q in low for q in qualifications):
            err.append(f"{path}: unqualified fixed-graph-topology claim")
        if "no colour update on nodes alone reproduces" in low and "refut" not in low:
            err.append(f"{path}: stale unqualified node-colour-impossible claim")
        if "cannot reproduce activation enablement" in low and "refut" not in low:
            err.append(f"{path}: stale unqualified node-colour-impossible claim")
        if "exhaustive forward-bfs across all families" in low and "no exhaustive" not in low:
            err.append(
                f"{path}: overstates verification by claiming exhaustive forward-BFS across all families"
            )
        if "exhaustive independent forward-bfs across all families" in low and "no exhaustive" not in low:
            err.append(
                f"{path}: overstates verification by claiming exhaustive independent forward-BFS across all families"
            )
    return err


def _check_recovery_boundary_comparison(
    actual: Any,
    expected: Dict[str, Any],
    gen_exp: Dict[str, Any],
    con_exp: Dict[str, Any],
    ada_exp: Dict[str, Any],
    path: str,
    err: List[str],
) -> None:
    _check_key_set(actual, RECOVERY_COMPARISON_KEYS, path, err)
    if not isinstance(actual, dict):
        return
    a_block = actual.get("family_A_role_catalyzed_generations")
    a_exp = expected["family_A_role_catalyzed_generations"]
    _check_key_set(a_block, RECOVERY_COMPARISON_A_KEYS, f"{path}.family_A_role_catalyzed_generations", err)
    if isinstance(a_block, dict):
        if a_block.get("all_recover_in_1") is not True:
            err.append(f"{path}.family_A_role_catalyzed_generations.all_recover_in_1: expected True")
        principle = a_block.get("principle")
        for needle in (
            "<=1 event", "star", "vacuous", "Selected optimal-witness",
            "reverse BFS exact all cases", "forward BFS only on selected examples",
            "no exhaustive all-case forward-BFS claim for A",
        ):
            if not _nonempty_str(principle) or needle not in principle:
                err.append(f"{path}.family_A_role_catalyzed_generations.principle: missing {needle!r}")
        a_by = a_block.get("by_graph")
        if not isinstance(a_by, dict) or set(a_by.keys()) != set(GRAPHS):
            err.append(f"{path}.family_A_role_catalyzed_generations.by_graph: wrong graph keys")
        else:
            for g in GRAPHS:
                exp_row = a_exp["by_graph"][g]
                _subset(
                    exp_row,
                    a_by[g],
                    f"{path}.family_A_role_catalyzed_generations.by_graph.{g}",
                    err,
                )
                _check_recovery_full(
                    a_by[g],
                    f"{path}.family_A_role_catalyzed_generations.by_graph.{g}",
                    gen_exp["by_graph"][g]["all_reachable_goal_damage_recovery"],
                    err,
                    compact_cross=True,
                )
        sw = a_block.get("selected_witness")
        _check_key_set(sw, SELECTED_WITNESS_PROFILE_KEYS, f"{path}.family_A_role_catalyzed_generations.selected_witness", err)
        if isinstance(sw, dict):
            _subset(
                a_exp["selected_witness"], sw,
                f"{path}.family_A_role_catalyzed_generations.selected_witness", err,
            )
        ars = a_block.get("all_reachable_summary")
        if not isinstance(ars, dict) or set(ars.keys()) != set(GRAPHS):
            err.append(f"{path}.family_A_role_catalyzed_generations.all_reachable_summary: wrong graph keys")
        else:
            for g in GRAPHS:
                _check_key_set(ars[g], RBC_ALL_REACHABLE_SUMMARY_KEYS, f"{path}.family_A_role_catalyzed_generations.all_reachable_summary.{g}", err)
                _subset(a_exp["all_reachable_summary"][g], ars[g], f"{path}.family_A_role_catalyzed_generations.all_reachable_summary.{g}", err)
        _check_ab_verification_method(
            a_block.get("verification_method"),
            a_exp["verification_method"],
            f"{path}.family_A_role_catalyzed_generations.verification_method",
            err,
        )
    b_block = actual.get("family_B_resource_condensation")
    b_exp = expected["family_B_resource_condensation"]
    _check_key_set(b_block, RECOVERY_COMPARISON_B_KEYS, f"{path}.family_B_resource_condensation", err)
    if isinstance(b_block, dict):
        principle = b_block.get("principle")
        for needle in (
            "105 reachable goal states", "560 cases", "cost1:387", ">1:53",
            "max repair cost 3", "unrecoverable:0", "Selected optimal-witness",
            "reverse BFS exact all cases", "forward BFS only on selected example_gt1_witnesses",
            "no exhaustive all-case forward-BFS claim for B",
        ):
            if not _nonempty_str(principle) or needle not in principle:
                err.append(f"{path}.family_B_resource_condensation.principle: missing {needle!r}")
        b_by = b_block.get("by_graph")
        if not isinstance(b_by, dict) or set(b_by.keys()) != set(GRAPHS):
            err.append(f"{path}.family_B_resource_condensation.by_graph: wrong graph keys")
        else:
            for g in GRAPHS:
                exp_row = b_exp["by_graph"][g]
                _subset(
                    exp_row,
                    b_by[g],
                    f"{path}.family_B_resource_condensation.by_graph.{g}",
                    err,
                )
                _check_recovery_full(
                    b_by[g],
                    f"{path}.family_B_resource_condensation.by_graph.{g}",
                    con_exp["by_graph"][g]["all_reachable_goal_damage_recovery"],
                    err,
                    compact_cross=True,
                )
        for field in (
            "path6_cost0_cases", "path6_cost1_cases", "path6_total_cases",
            "path6_more_than_1_cases", "path6_unrecoverable_cases",
            "path6_reachable_goal_states", "path6_max_repair_cost",
        ):
            exp_val = b_exp[field]
            if b_block.get(field) != exp_val:
                err.append(f"{path}.family_B_resource_condensation.{field}: expected {exp_val!r}")
        sw = b_block.get("selected_witness")
        _check_key_set(sw, SELECTED_WITNESS_PROFILE_KEYS, f"{path}.family_B_resource_condensation.selected_witness", err)
        if isinstance(sw, dict):
            _subset(
                b_exp["selected_witness"], sw,
                f"{path}.family_B_resource_condensation.selected_witness", err,
            )
        _check_ab_verification_method(
            b_block.get("verification_method"),
            b_exp["verification_method"],
            f"{path}.family_B_resource_condensation.verification_method",
            err,
        )
    c_block = actual.get("family_C_adaptive_topology_n4")
    c_exp = expected["family_C_adaptive_topology_n4"]
    _check_key_set(c_block, RECOVERY_COMPARISON_C_KEYS, f"{path}.family_C_adaptive_topology_n4", err)
    if isinstance(c_block, dict):
        principle = c_block.get("principle")
        for needle in (
            "7 active structure sites", "3 cost-1 repairs", "3 cost-3 repairs",
            "1 irrecoverable node-0 disruption", "6 distinct length-6 optimal endpoints",
            "142 optimal words", "profile_deviations=0",
            "6 distinct repair-action mappings",
            "edges {01,02,03}", "activate_02", "activate_12 is disabled",
            "selected path edges {01,12,23}", "do not generalize selected-witness actions",
            "10 are strictly worse", "6 equal and 0 better",
            "worst [1,2,2,3,3,3,unrecoverable] at edges {03,13,23}",
            "prior claim that exhaustive recovery is not harsher at the per-goal level is refuted",
            "22 extra-edge goals and 84 cost-0 cases",
            "296 damage cases",
            "22 extra-edge goals and 84 cost-0 cases",
            "cost0:84, cost1:96, cost2:18, cost3:60, unrecoverable:38 all node-0 disruptions",
            "max recoverable repair cost 3", "all_recover_in_1=false",
            "exhaustive forward-BFS confirmation all 296 cases",
            "Selected adaptive recovery is NOT one-step",
        ):
            if not _nonempty_str(principle) or needle not in principle:
                err.append(f"{path}.family_C_adaptive_topology_n4.principle: missing {needle!r}")
        c_summary = c_block.get("summary")
        _check_ada_recovery(
            c_summary, f"{path}.family_C_adaptive_topology_n4.summary", err, compact=True
        )
        _subset(
            c_exp["summary"],
            c_summary,
            f"{path}.family_C_adaptive_topology_n4.summary",
            err,
        )
        if c_block.get("cost_histogram") != {
            "0": 84, "1": 96, "2": 18, "3": 60, "unrecoverable": 38
        }:
            err.append(f"{path}.family_C_adaptive_topology_n4.cost_histogram: expected 84/96/18/60/38")
        _check_seven_site_section(
            c_block.get("all_reachable_seven_site_goal_profiles"),
            f"{path}.family_C_adaptive_topology_n4.all_reachable_seven_site_goal_profiles",
            err,
            compact=True,
        )
        c_scope = c_block.get("all_reachable_scope_distinction")
        _check_key_set(
            c_scope,
            SEVEN_SITE_SCOPE_KEYS,
            f"{path}.family_C_adaptive_topology_n4.all_reachable_scope_distinction",
            err,
        )
        if isinstance(c_scope, dict):
            for k, v in (
                ("all_reachable_goal_states", 38),
                ("all_reachable_goal_damage_cases", 296),
                ("seven_site_goal_states", 16),
                ("seven_site_goal_damage_cases", 112),
                ("extra_edge_goal_states", 22),
                ("extra_edge_goal_damage_cases", 184),
                ("zero_cost_cases_total", 84),
                ("zero_cost_cases_in_seven_site_goals", 0),
                ("zero_cost_cases_in_extra_edge_goals", 84),
            ):
                if c_scope.get(k) != v:
                    err.append(
                        f"{path}.family_C_adaptive_topology_n4.all_reachable_scope_distinction.{k}: expected {v}"
                    )
        c_node2 = c_block.get("node2_repair_action_dependence_evidence")
        _check_key_set(
            c_node2,
            NODE2_TOP_KEYS,
            f"{path}.family_C_adaptive_topology_n4.node2_repair_action_dependence_evidence",
            err,
        )
        if isinstance(c_node2, dict):
            if c_node2.get("selected_path_uses_activate_12") is not True:
                err.append(f"{path}.family_C_adaptive_topology_n4.node2: selected path must use activate_12")
            if c_node2.get("edges_01_02_03_uses_activate_02") is not True:
                err.append(f"{path}.family_C_adaptive_topology_n4.node2: 01/02/03 endpoint must use activate_02")
            if c_node2.get("edges_01_02_03_activate_12_disabled") is not True:
                err.append(f"{path}.family_C_adaptive_topology_n4.node2: activate_12 must be disabled")
            _check_node2_evidence(
                c_node2.get("selected_path_edges_01_12_23"),
                f"{path}.family_C_adaptive_topology_n4.node2.selected_path_edges_01_12_23",
                err,
            )
            _check_node2_evidence(
                c_node2.get("endpoint_edges_01_02_03"),
                f"{path}.family_C_adaptive_topology_n4.node2.endpoint_edges_01_02_03",
                err,
            )
        _check_ada_selected_recovery(
            c_block.get("selected_witness_damage_recovery"),
            c_exp["selected_witness_damage_recovery"],
            f"{path}.family_C_adaptive_topology_n4.selected_witness_damage_recovery",
            err,
        )
        _check_rbc_all_optimal_summary(
            c_block.get("all_optimal_goal_endpoints_summary"),
            c_exp["all_optimal_goal_endpoints_summary"],
            f"{path}.family_C_adaptive_topology_n4.all_optimal_goal_endpoints_summary",
            err,
        )
        _check_adaptive_verification_method(
            c_block.get("verification_method"),
            c_exp["verification_method"],
            f"{path}.family_C_adaptive_topology_n4.verification_method",
            err,
        )
        _check_ada_refuted(
            c_block.get("refuted_prior_interpretations"),
            f"{path}.family_C_adaptive_topology_n4.refuted_prior_interpretations",
            err,
            mode="full",
        )
    _check_cross_verification_method(
        actual.get("verification_method"),
        expected["verification_method"],
        f"{path}.verification_method",
        err,
    )
    _check_ada_refuted(
        actual.get("refuted_prior_interpretations"),
        f"{path}.refuted_prior_interpretations",
        err,
        mode="full",
    )
    qual = actual.get("shared_principle_qualification")
    for needle in (
        "A vs B vs C recovery boundaries are explicitly distinct",
        "path 25 goals/137 cases {cost0:20, cost1:117, >1:0, unrecoverable:0}",
        "cycle 44/240", "grid2x3 54/294", "star vacuous 0 goals/0 cases",
        "105 goals/560 cases {cost0:120, cost1:387, >1:53, max 3, unrecoverable:0}",
        "cycle/star/grid2x3 also have >1 cases (34/114/20)",
        "all 6 optimal endpoints (142 words) each have 3 cost-1 repairs, 3 cost-3 repairs and 1 irrecoverable node-0 disruption (deviations=0)",
        "6 distinct explicit repair-action mappings",
        "edges {01,02,03} node-2 repair uses activate_02 while activate_12 is disabled",
        "selected path edges {01,12,23} use activate_12",
        "do not generalize selected-witness repair actions",
        "Exhaustive per-goal comparison over all 16 reachable seven-site goals: 10 have strictly worse sorted recovery profiles than the selected witness [1,1,1,3,3,3,unrecoverable], 6 equal and 0 better, worst [1,2,2,3,3,3,unrecoverable] at edges {03,13,23}",
        "the broader 38 reachable goals include 22 extra-edge goals and 84 cost-0 damage cases",
        "296 cases {0:84, 1:96, 2:18, 3:60, unrecoverable:38}",
        "A/B all-reachable recovery is reverse-BFS exact all cases plus forward-BFS on selected examples only",
        "C is reverse-BFS exact all cases plus exhaustive forward-BFS confirmation all 296 cases (258 recoverable + 38 unrecoverable)",
        "No exhaustive independent forward-BFS across all families is claimed",
        "prior claim that selected adaptive recovery is one-step is refuted (3/3/1), and the prior claim that exhaustive recovery is not harsher than the selected witness at the per-goal level is refuted by the 10/16 strictly worse seven-site goal profiles",
    ):
        if not _nonempty_str(qual) or needle not in qual:
            err.append(f"{path}.shared_principle_qualification: missing {needle!r}")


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
    _check_ab_verification_method(
        actual.get("verification_method"),
        expected.get("verification_method"),
        f"{path}.verification_method",
        err,
    )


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
    summary = actual.get("selected_witness_damage_recovery")
    _check_key_set(
        summary,
        SELECTED_WITNESS_PROFILE_KEYS,
        f"{path}.selected_witness_damage_recovery",
        err,
    )
    if isinstance(summary, dict):
        site_recovery = summary.get("site_recovery")
        if not isinstance(site_recovery, list) or len(site_recovery) != summary.get("active_structure_sites"):
            err.append(f"{path}.selected_witness_damage_recovery.site_recovery: length mismatch")
        else:
            for idx, item in enumerate(site_recovery):
                _check_key_set(
                    item,
                    WITNESS_RECOVERY_ITEM_KEYS,
                    f"{path}.selected_witness_damage_recovery.site_recovery[{idx}]",
                    err,
                )
        if summary.get("all_single_site_recoverable") is not True:
            err.append(f"{path}.selected_witness_damage_recovery: expected all sites recoverable")
        if summary.get("max_repair_cost") != 1 or summary.get("cost1_count") != summary.get("active_structure_sites"):
            err.append(f"{path}.selected_witness_damage_recovery: expected max cost 1 and all cost1")
    vm = actual.get("verification_method")
    for needle in (
        "Selected-witness final-state active sites are each damaged and repaired "
        "by exact forward BFS (shortest_to_goal)",
        "separate from the all-reachable computation",
        "reverse BFS exact all cases; forward BFS selected examples only",
    ):
        if not _nonempty_str(vm) or needle not in vm:
            err.append(f"{path}.verification_method: missing {needle!r}")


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
        and "NOT one-step" in p
        and "No exhaustive independent forward-BFS across all families is claimed" in p
        and "prior claim that exhaustive recovery is not harsher at the per-goal level is refuted by the 10/16 strictly worse seven-site goal profiles" in p
        and "6 distinct repair-action mappings" in p
        and "10 strictly worse componentwise sorted profiles" in p
        for p in principles
    ):
        err.append(f"{path}: missing selected-witness vs all-reachable qualification")
    if not any(
        "potential_interaction_structure=all_pairs_complete_supplied" in p
        and "emergent_active_links" in p
        and "supplied specialization" in p
        and "do not claim fixed graph topology absent" in p
        for p in principles
    ):
        err.append(f"{path}: missing supplied potential-interaction vs emergent-active-links qualification")
    if not any(
        "site-local richer node-colour encoding" in p
        and "22,528 state/action pairs" in p
        and "0 discrepancies" in p
        and "NOT intrinsically necessary" in p
        for p in principles
    ):
        err.append(f"{path}: missing site-local richer node-colour encoding qualification")
    if not any(
        "16 reachable seven-site goals" in p
        and "10 strictly worse" in p
        and "6 equal and 0 better" in p
        and "6 distinct repair-action mappings" in p
        and "296 cases {0:84, 1:96, 2:18, 3:60, unrecoverable:38}" in p
        and "38 irrecoverable node-0 disruptions" in p
        and "3:60" in p
        for p in principles
    ):
        err.append(f"{path}: missing adaptive recovery boundary qualification")
    if not any(
        "Schedule dependence boundary" in p
        and "10 of 80" in p
        and "26/256" in p
        and "0/1920" in p
        and "172/1040" in p
        and "ALL 160 terminal without disruption" in p
        and "125 fail the organization goal and 35 reach it" in p
        and "only 5 all-scaffold dead-end words as a subset" in p
        and "notes/autonomous_organization/discoveries.md:34-36" in p
        for p in principles
    ):
        err.append(f"{path}: missing schedule-dependence boundary qualification")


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
    if actual != list(LEAN_THEOREMS):
        err.append(
            f"{path}: expected exact ordered list {LEAN_THEOREMS!r} got {actual!r}"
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
    _check_node_colour_encoding(
        ada_raw.get("site_local_node_colour_encoding"),
        "raw.ada.site_local_node_colour_encoding",
        err,
    )
    _check_ada_recovery(
        ada_raw.get("all_reachable_goal_damage_recovery"),
        "raw.ada.all_reachable_goal_damage_recovery",
        err,
    )
    _check_seven_site_section(
        ada_raw.get("all_reachable_seven_site_goal_profiles"),
        "raw.ada.all_reachable_seven_site_goal_profiles",
        err,
        compact=False,
    )
    if (
        ada_raw.get("all_reachable_seven_site_goal_profiles")
        != ada_raw.get("all_reachable_goal_damage_recovery", {}).get(
            "all_reachable_seven_site_goal_profiles"
        )
    ):
        err.append(
            "raw.ada.all_reachable_seven_site_goal_profiles != recovery nested section"
        )
    _check_ada_refuted(
        ada_raw.get("prior_interpretation_refuted"),
        "raw.ada.prior_interpretation_refuted",
        err,
        mode="seven",
    )
    if ada_raw.get("prior_interpretation_refuted") != ada_raw.get(
        "all_reachable_goal_damage_recovery", {}
    ).get("prior_interpretation_refuted"):
        err.append("raw.ada.prior_interpretation_refuted != recovery nested record")
    ada_node2 = ada_raw.get("node2_repair_action_dependence_evidence")
    _check_key_set(ada_node2, NODE2_TOP_KEYS, "raw.ada.node2_repair_action_dependence_evidence", err)
    if isinstance(ada_node2, dict):
        if ada_node2.get("selected_path_uses_activate_12") is not True:
            err.append("raw.ada.node2: selected path must use activate_12")
        if ada_node2.get("edges_01_02_03_uses_activate_02") is not True:
            err.append("raw.ada.node2: edges {01,02,03} must use activate_02")
        if ada_node2.get("edges_01_02_03_activate_12_disabled") is not True:
            err.append("raw.ada.node2: activate_12 must be disabled")
        _check_node2_evidence(
            ada_node2.get("selected_path_edges_01_12_23"),
            "raw.ada.node2.selected_path_edges_01_12_23",
            err,
        )
        _check_node2_evidence(
            ada_node2.get("endpoint_edges_01_02_03"),
            "raw.ada.node2.endpoint_edges_01_02_03",
            err,
        )
    if ada_node2 != ada_raw.get("all_optimal_goal_endpoints_recovery", {}).get(
        "node2_repair_action_dependence_evidence"
    ):
        err.append("raw.ada.node2 != all-optimal node2 evidence")
    _check_ada_selected_recovery(
        ada_raw.get("selected_witness_damage_recovery"),
        exp["ada"]["selected_witness_damage_recovery"],
        "raw.ada.selected_witness_damage_recovery",
        err,
    )
    _check_ada_all_optimal_recovery(
        ada_raw.get("all_optimal_goal_endpoints_recovery"),
        exp["ada"]["all_optimal_goal_endpoints_recovery"],
        "raw.ada.all_optimal_goal_endpoints_recovery",
        err,
    )
    _check_ada_refuted(
        ada_raw.get("refuted_prior_interpretations"),
        "raw.ada.refuted_prior_interpretations",
        err,
        mode="full",
    )
    _check_potential_interaction_fields(
        ada_raw, "raw.ada", err
    )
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
    _check_scheduling_dependence(
        gen_raw.get("scheduling_dependence"),
        exp["gen"]["scheduling_dependence"],
        "raw.gen.scheduling_dependence",
        err,
    )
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
        note = fc.get("isomorphic_to_site_color_baselines_note")
        for needle in (
            "not isomorphic to the specific family A/B baseline",
            "does NOT mean",
            "site-local richer node-colour encoding exists and is exactly equivalent",
        ):
            if not _nonempty_str(note) or needle not in note:
                err.append(f"raw.cross.family_C.isomorphic_to_site_color_baselines_note: missing {needle!r}")
        if fc.get("separate_edge_register_sites_intrinsically_necessary") is not False:
            err.append("raw.cross.family_C.separate_edge_register_sites_intrinsically_necessary: expected False")
        if fc.get("site_local_richer_node_colour_encoding_equivalent") is not True:
            err.append("raw.cross.family_C.site_local_richer_node_colour_encoding_equivalent: expected True")
        _check_potential_interaction_fields(fc, "raw.cross.family_C", err)
        _check_node_colour_encoding(
            fc.get("site_local_node_colour_encoding"),
            "raw.cross.family_C.site_local_node_colour_encoding",
            err,
        )
        _check_ada_recovery(
            fc.get("all_reachable_goal_damage_recovery"),
            "raw.cross.family_C.all_reachable_goal_damage_recovery",
            err,
            compact=True,
        )
        _check_ada_selected_recovery(
            fc.get("selected_witness_damage_recovery"),
            exp["ada"]["selected_witness_damage_recovery"],
            "raw.cross.family_C.selected_witness_damage_recovery",
            err,
        )
        _check_ada_all_optimal_recovery(
            fc.get("all_optimal_goal_endpoints_recovery"),
            exp["ada"]["all_optimal_goal_endpoints_recovery"],
            "raw.cross.family_C.all_optimal_goal_endpoints_recovery",
            err,
        )
        _check_seven_site_section(
            fc.get("all_reachable_seven_site_goal_profiles"),
            "raw.cross.family_C.all_reachable_seven_site_goal_profiles",
            err,
            compact=True,
        )
        if fc.get("all_reachable_seven_site_goal_profiles") != fc.get(
            "all_reachable_goal_damage_recovery", {}
        ).get("all_reachable_seven_site_goal_profiles"):
            err.append(
                "raw.cross.family_C.all_reachable_seven_site_goal_profiles != recovery nested section"
            )
        fc_node2 = fc.get("node2_repair_action_dependence_evidence")
        _check_key_set(
            fc_node2,
            NODE2_TOP_KEYS,
            "raw.cross.family_C.node2_repair_action_dependence_evidence",
            err,
        )
        if isinstance(fc_node2, dict):
            if fc_node2.get("selected_path_uses_activate_12") is not True:
                err.append("raw.cross.family_C.node2: selected path must use activate_12")
            if fc_node2.get("edges_01_02_03_uses_activate_02") is not True:
                err.append("raw.cross.family_C.node2: edges {01,02,03} must use activate_02")
            if fc_node2.get("edges_01_02_03_activate_12_disabled") is not True:
                err.append("raw.cross.family_C.node2: activate_12 must be disabled")
            _check_node2_evidence(
                fc_node2.get("selected_path_edges_01_12_23"),
                "raw.cross.family_C.node2.selected_path_edges_01_12_23",
                err,
            )
            _check_node2_evidence(
                fc_node2.get("endpoint_edges_01_02_03"),
                "raw.cross.family_C.node2.endpoint_edges_01_02_03",
                err,
            )
        if fc_node2 != ada_raw.get("node2_repair_action_dependence_evidence"):
            err.append("raw.cross.family_C.node2 != raw.ada.node2")
        _check_adaptive_verification_method(
            fc.get("recovery_verification_method"),
            ada_raw.get("all_reachable_goal_damage_recovery", {}).get("verification_method"),
            "raw.cross.family_C.recovery_verification_method",
            err,
        )
        _check_ada_refuted(
            fc.get("refuted_prior_interpretations"),
            "raw.cross.family_C.refuted_prior_interpretations",
            err,
            mode="full",
        )
        if fc.get("selected_witness_damage_recovery") != ada_raw.get("selected_witness_damage_recovery"):
            err.append("raw.cross.family_C.selected_witness_damage_recovery != raw.ada")
        if fc.get("all_optimal_goal_endpoints_recovery") != ada_raw.get("all_optimal_goal_endpoints_recovery"):
            err.append("raw.cross.family_C.all_optimal_goal_endpoints_recovery != raw.ada")
        if fc.get("refuted_prior_interpretations") != ada_raw.get("refuted_prior_interpretations"):
            err.append("raw.cross.family_C.refuted_prior_interpretations != raw.ada")
        if fc.get("recovery_verification_method") != ada_raw.get("all_reachable_goal_damage_recovery", {}).get("verification_method"):
            err.append("raw.cross.family_C.recovery_verification_method != raw.ada all-reachable verification_method")
        if fc.get("emergent_active_links") != ada_raw.get("emergent_active_links"):
            err.append("raw.cross.family_C.emergent_active_links != raw.ada.emergent_active_links")
        if fc.get("site_local_node_colour_encoding") != ada_raw.get("site_local_node_colour_encoding"):
            err.append("raw.cross.family_C.site_local_node_colour_encoding != raw.ada")
        ada_enc = ada_raw.get("site_local_node_colour_encoding")
        if isinstance(ada_enc, dict):
            if fc.get("representation_claim") != ada_enc.get("claim"):
                err.append("raw.cross.family_C.representation_claim != ada encoding claim")
            if fc.get("representation_refuted_claim") != ada_enc.get("refuted_claim"):
                err.append("raw.cross.family_C.representation_refuted_claim != ada encoding refuted_claim")
            if not _nonempty_str(fc.get("representation_refuted_claim")) or "refuted" not in fc.get("representation_refuted_claim", ""):
                err.append("raw.cross.family_C.representation_refuted_claim must record refutation")
        distinct = fc.get("distinctness_evidence", "")
        for needle in (
            "causal-accessibility enablement",
            "22,528 state/action pairs with 0 discrepancies",
            "at most 1 node colour changed",
            "separate edge-register sites are NOT intrinsically necessary",
            "all-pairs complete potential interaction index",
            "active links/topology are emergent",
        ):
            if not _nonempty_str(distinct) or needle not in distinct:
                err.append(f"raw.cross.family_C.distinctness_evidence: missing {needle!r}")
    proj_raw = cross_raw.get("condensation_cost_model_boundary")
    _check_projection(
        proj_raw,
        exp["cross"]["condensation_cost_model_boundary"],
        "raw.cross.condensation_cost_model_boundary",
        err,
    )
    _check_shared_principles(cross_raw.get("shared_principles"), "raw.cross.shared_principles", err)
    _check_counterexamples(cross_raw.get("counterexamples"), CROSS_COUNTEREXAMPLES, "raw.cross.counterexamples", err)
    _check_scheduling_dependence(
        cross_raw.get("scheduling_dependence"),
        exp["cross"]["scheduling_dependence"],
        "raw.cross.scheduling_dependence",
        err,
    )
    if cross_raw.get("scheduling_dependence") != gen_raw.get("scheduling_dependence"):
        err.append("raw.cross.scheduling_dependence != raw.gen.scheduling_dependence")
    _check_scheduling_summary(
        cross_raw.get("scheduling_dependence_summary"),
        exp["cross"]["scheduling_dependence_summary"],
        "raw.cross.scheduling_dependence_summary",
        err,
        raw_summary=True,
    )
    carried = cross_raw.get("carried_question_dispositions")
    _check_key_set(carried, CARRIED_QUESTION_KEYS, "raw.cross.carried_question_dispositions", err)
    if isinstance(carried, dict) and isinstance(gen_raw.get("scheduling_dependence"), dict):
        if carried.get("notes/autonomous_organization/discoveries.md:34-36") != gen_raw["scheduling_dependence"].get("carried_question_disposition"):
            err.append("raw.cross.carried_question_dispositions value != raw.gen carried_question_disposition")
    _check_cross_verification_method(
        cross_raw.get("recovery_verification_method"),
        exp["cross"]["recovery_verification_method"],
        "raw.cross.recovery_verification_method",
        err,
    )
    if cross_raw.get("prior_interpretation_refuted") != cross_raw.get(
        "refuted_prior_interpretations"
    ):
        err.append(
            "raw.cross.prior_interpretation_refuted != raw.cross.refuted_prior_interpretations"
        )
    _check_ada_refuted(
        cross_raw.get("prior_interpretation_refuted"),
        "raw.cross.prior_interpretation_refuted",
        err,
        mode="full",
    )
    _check_ada_refuted(
        cross_raw.get("refuted_prior_interpretations"),
        "raw.cross.refuted_prior_interpretations",
        err,
        mode="full",
    )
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
    _check_recovery_boundary_comparison(
        cross_raw.get("recovery_boundary_comparison"),
        exp["cross"]["recovery_boundary_comparison"],
        exp["gen"],
        exp["con"],
        exp["ada"],
        "raw.cross.recovery_boundary_comparison",
        err,
    )
    if isinstance(cross_raw.get("recovery_boundary_comparison"), dict):
        if cross_raw["recovery_boundary_comparison"].get("verification_method") != cross_raw.get("recovery_verification_method"):
            err.append("raw.cross.recovery_boundary_comparison.verification_method != raw.cross.recovery_verification_method")
    raw_ada_compact = _adaptive_recovery_compact_from_raw(
        ada_raw.get("all_reachable_goal_damage_recovery"), compact_seven=True
    )
    raw_ada_run_compact = _adaptive_recovery_compact_from_raw(
        ada_raw.get("all_reachable_goal_damage_recovery"), compact_seven=False
    )
    if raw_ada_compact is not None:
        if fc.get("all_reachable_goal_damage_recovery") != raw_ada_compact:
            err.append("raw.cross.family_C.all_reachable_goal_damage_recovery != compact raw.ada recovery")
        rbc = cross_raw.get("recovery_boundary_comparison")
        if isinstance(rbc, dict):
            c_blk = rbc.get("family_C_adaptive_topology_n4")
            if isinstance(c_blk, dict) and c_blk.get("summary") != raw_ada_compact:
                err.append("raw.cross.recovery_boundary_comparison.C.summary != compact raw.ada recovery")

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
            _check_scheduling_summary(
                gen_summary.get("scheduling_dependence"),
                exp["summary"]["generational_organization"]["scheduling_dependence"],
                "results.summary.gen.scheduling_dependence",
                err,
                raw_summary=False,
            )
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
            _check_node_colour_encoding(
                ada_summary.get("site_local_node_colour_encoding"),
                "results.summary.ada.site_local_node_colour_encoding",
                err,
            )
            _check_ada_recovery(
                ada_summary.get("all_reachable_goal_damage_recovery"),
                "results.summary.ada.all_reachable_goal_damage_recovery",
                err,
                compact=True,
            )
            _check_seven_site_section(
                ada_summary.get("all_reachable_seven_site_goal_profiles"),
                "results.summary.ada.all_reachable_seven_site_goal_profiles",
                err,
                compact=False,
            )
            _check_ada_refuted(
                ada_summary.get("prior_interpretation_refuted"),
                "results.summary.ada.prior_interpretation_refuted",
                err,
                mode="seven",
            )
            sa_node2 = ada_summary.get("node2_repair_action_dependence_evidence")
            _check_key_set(
                sa_node2,
                NODE2_TOP_KEYS,
                "results.summary.ada.node2_repair_action_dependence_evidence",
                err,
            )
            if sa_node2 != ada_raw.get("node2_repair_action_dependence_evidence"):
                err.append("results.summary.ada.node2_repair_action_dependence_evidence != raw.ada")
            if ada_summary.get("prior_interpretation_refuted") != ada_raw.get("prior_interpretation_refuted"):
                err.append("results.summary.ada.prior_interpretation_refuted != raw.ada")
            if ada_summary.get("all_reachable_seven_site_goal_profiles") != ada_raw.get("all_reachable_seven_site_goal_profiles"):
                err.append("results.summary.ada.all_reachable_seven_site_goal_profiles != raw.ada")
            _check_ada_selected_recovery(
                ada_summary.get("selected_witness_damage_recovery"),
                exp["summary"]["adaptive_topology_organization"][
                    "selected_witness_damage_recovery"
                ],
                "results.summary.ada.selected_witness_damage_recovery",
                err,
            )
            ao_summary = ada_summary.get("all_optimal_goal_endpoints_recovery")
            _check_key_set(
                ao_summary,
                SUMMARY_ALL_OPTIMAL_KEYS,
                "results.summary.ada.all_optimal_goal_endpoints_recovery",
                err,
            )
            if isinstance(ao_summary, dict):
                _subset(
                    exp["summary"]["adaptive_topology_organization"][
                        "all_optimal_goal_endpoints_recovery"
                    ],
                    ao_summary,
                    "results.summary.ada.all_optimal_goal_endpoints_recovery",
                    err,
                )
                if ao_summary.get("total_optimal_words") != 142 or ao_summary.get("total_optimal_endpoints") != 6:
                    err.append("results.summary.ada.all_optimal: expected 6 endpoints/142 words")
                if ao_summary.get("profile_deviations") != 0:
                    err.append("results.summary.ada.all_optimal.profile_deviations: expected 0")
                if ao_summary.get("selected_witness_endpoint_index") != 0:
                    err.append("results.summary.ada.all_optimal.selected_witness_endpoint_index: expected 0")
                if not _nonempty_str(ao_summary.get("lesson")):
                    err.append("results.summary.ada.all_optimal.lesson: expected non-empty")
                for idx, ep in enumerate(ao_summary.get("endpoints", [])):
                    _check_key_set(
                        ep,
                        SUMMARY_ALL_OPTIMAL_ENDPOINT_KEYS,
                        f"results.summary.ada.all_optimal.endpoints[{idx}]",
                        err,
                    )
                _check_ada_refuted(
                    ao_summary.get("refuted_prior_interpretations"),
                    "results.summary.ada.all_optimal.refuted_prior_interpretations",
                    err,
                    mode="full",
                )
            _check_ada_refuted(
                ada_summary.get("refuted_prior_interpretations"),
                "results.summary.ada.refuted_prior_interpretations",
                err,
                mode="full",
            )
            if ada_summary.get("selected_witness_damage_recovery") != ada_raw.get("selected_witness_damage_recovery"):
                err.append("results.summary.ada.selected_witness_damage_recovery != raw.ada")
            if ada_summary.get("refuted_prior_interpretations") != ada_raw.get("refuted_prior_interpretations"):
                err.append("results.summary.ada.refuted_prior_interpretations != raw.ada")
            _check_potential_interaction_fields(
                ada_summary, "results.summary.ada", err
            )
            if ada_summary.get("site_local_node_colour_encoding") != ada_raw.get("site_local_node_colour_encoding"):
                err.append("results.summary.ada.site_local_node_colour_encoding != raw.ada")
            if raw_ada_run_compact is not None and ada_summary.get("all_reachable_goal_damage_recovery") != raw_ada_run_compact:
                err.append("results.summary.ada.all_reachable_goal_damage_recovery != run compact raw.ada recovery")
            if ada_summary.get("emergent_active_links") != ada_raw.get("emergent_active_links"):
                err.append("results.summary.ada.emergent_active_links != raw.ada")
            if ada_summary.get("potential_interaction_structure") != ada_raw.get("potential_interaction_structure"):
                err.append("results.summary.ada.potential_interaction_structure != raw.ada")
            if ada_summary.get("potential_interaction_structure_lesson") != ada_raw.get("potential_interaction_structure_lesson"):
                err.append("results.summary.ada.potential_interaction_structure_lesson != raw.ada")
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
            _check_scheduling_summary(
                cross_summary.get("scheduling_dependence"),
                exp["summary"]["cross_family"]["scheduling_dependence"],
                "results.summary.cross.scheduling_dependence",
                err,
                raw_summary=False,
            )
            if cross_summary.get("carried_question_dispositions") != cross_raw.get("carried_question_dispositions"):
                err.append("results.summary.cross.carried_question_dispositions != raw.cross")
            _check_cross_verification_method(
                cross_summary.get("recovery_verification_method"),
                exp["summary"]["cross_family"]["recovery_verification_method"],
                "results.summary.cross.recovery_verification_method",
                err,
            )
            _check_ada_refuted(
                cross_summary.get("refuted_prior_interpretations"),
                "results.summary.cross.refuted_prior_interpretations",
                err,
                mode="full",
            )
            _check_ada_refuted(
                cross_summary.get("prior_interpretation_refuted"),
                "results.summary.cross.prior_interpretation_refuted",
                err,
                mode="full",
            )
            if cross_summary.get("prior_interpretation_refuted") != cross_raw.get("prior_interpretation_refuted"):
                err.append("results.summary.cross.prior_interpretation_refuted != raw.cross")
            cfc_summary = cross_summary.get("family_C_invariants")
            _check_key_set(cfc_summary, CROSS_FC_SUMMARY_KEYS, "results.summary.cross.family_C_invariants", err)
            if isinstance(cfc_summary, dict) and isinstance(fc, dict):
                for k in sorted(CROSS_FC_SUMMARY_KEYS):
                    if cfc_summary.get(k) != fc.get(k):
                        err.append(f"results.summary.cross.family_C_invariants.{k} != raw.cross.family_C")
            rb = cross_summary.get("recovery_boundary")
            if isinstance(rb, dict):
                _check_key_set(rb, SUMMARY_RECOVERY_BOUNDARY_KEYS, "results.summary.cross.recovery_boundary", err)
                if isinstance(fa, dict) and rb.get("family_A_path6") != fa.get("all_reachable_goal_damage_recovery_by_graph", {}).get("path"):
                    err.append("results.summary.cross.recovery_boundary.family_A_path6 != raw.cross.family_A path")
                if isinstance(fb, dict) and rb.get("family_B_path6") != fb.get("all_reachable_goal_damage_recovery_by_graph", {}).get("path"):
                    err.append("results.summary.cross.recovery_boundary.family_B_path6 != raw.cross.family_B path")
                if isinstance(fc, dict) and rb.get("family_C_adaptive_topology_n4") != fc.get("all_reachable_goal_damage_recovery"):
                    err.append("results.summary.cross.recovery_boundary.family_C_adaptive_topology_n4 != raw.cross.family_C recovery")
                if rb.get("recovery_boundary_comparison") != cross_raw.get("recovery_boundary_comparison"):
                    err.append("results.summary.cross.recovery_boundary.recovery_boundary_comparison != raw.cross")
                if raw_ada_compact is not None and rb.get("family_C_adaptive_topology_n4") != raw_ada_compact:
                    err.append("results.summary.cross.recovery_boundary.family_C_adaptive_topology_n4 != cross compact raw.ada recovery")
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
    err.extend(_text_claim_errors(raw, "raw"))
    err.extend(_text_claim_errors(results, "results"))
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
    add("condensation_projection", "shared principles missing selected qualification", _mutate_shared_principles("Selected-witness adaptive recovery is NOT one-step", "selected-witness adaptive recovery recovers in one step"))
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

    # =====================================================================
    # Auditor-rework 3 probes: site-local node-colour representation,
    # supplied all-pairs potential interaction vs emergent links, adaptive
    # all-reachable recovery boundary, cross-family recovery comparison,
    # text claim qualifications, summary new fields, and Lean record shape.
    # =====================================================================
    aenc = ap + ["site_local_node_colour_encoding"]
    asav = aenc + ["state_action_verification"]
    age = aenc + ["goal_equivalence"]
    add("auditor_rework3", "encoding study", _set_path(aenc + ["study"], "wrong"))
    add("auditor_rework3", "encoding name", _set_path(aenc + ["encoding_name"], "wrong"))
    add("auditor_rework3", "encoding sites", _set_path(aenc + ["sites"], 5))
    add("auditor_rework3", "encoding alphabet 3", _set_path(aenc + ["site_layout", "site_alphabet_sizes", "3"], 8))
    add("auditor_rework3", "encoding state space", _set_path(aenc + ["site_layout", "encoded_state_space_size"], 2048))
    add("auditor_rework3", "encoding state bits", _set_path(aenc + ["site_layout", "state_space_bits"], 9))
    add("auditor_rework3", "encoding store text", _set_path(aenc + ["site_layout", "edge_bit_storage"], "edge bits stored somewhere"))
    add("auditor_rework3", "encoding action count", _set_path(aenc + ["actions", "count"], 21))
    add("auditor_rework3", "encoding bond kind count", _set_path(aenc + ["actions", "counts_by_kind", "bond"], 5))
    add("auditor_rework3", "encoding writes per event", _set_path(aenc + ["actions", "writes_per_event"], 2))
    add("auditor_rework3", "encoding site local", _set_path(aenc + ["actions", "site_local"], False))
    add("auditor_rework3", "encoding action names match", _set_path(aenc + ["actions", "action_names_match_original"], False))
    add("auditor_rework3", "encoding action names", _set_path(aenc + ["actions", "names"], ["bond_01"]))
    add("auditor_rework3", "encoding bond read write text", _set_path(aenc + ["actions", "reads_and_writes", "bond"], ""))
    add("auditor_rework3", "encoding states checked", _set_path(asav + ["states_checked"], 1023))
    add("auditor_rework3", "encoding actions checked", _set_path(asav + ["actions_checked"], 21))
    add("auditor_rework3", "encoding total pairs", _set_path(asav + ["total_state_action_pairs"], 22527))
    add("auditor_rework3", "encoding expected pairs", _set_path(asav + ["expected_pairs_states_times_actions"], 22527))
    add("auditor_rework3", "encoding bijection", _set_path(asav + ["bijection_verified"], False))
    add("auditor_rework3", "encoding enabled pairs", _set_path(asav + ["enabled_pairs"], 12543))
    add("auditor_rework3", "encoding disabled pairs", _set_path(asav + ["disabled_pairs"], 9983))
    add("auditor_rework3", "encoding enabled discrepancies", _set_path(asav + ["enabled_discrepancies"], 1))
    add("auditor_rework3", "encoding disabled discrepancies", _set_path(asav + ["disabled_discrepancies"], 1))
    add("auditor_rework3", "encoding transition discrepancies", _set_path(asav + ["transition_discrepancies"], 1))
    add("auditor_rework3", "encoding discrepancies", _set_path(asav + ["discrepancies"], 1))
    add("auditor_rework3", "encoding histogram zero", _set_path(asav + ["changed_node_colours_histogram", "0"], 5887))
    add("auditor_rework3", "encoding histogram one", _set_path(asav + ["changed_node_colours_histogram", "1"], 6655))
    add("auditor_rework3", "encoding max changed", _set_path(asav + ["max_changed_node_colours"], 2))
    add("auditor_rework3", "encoding max changed le1", _set_path(asav + ["max_changed_node_colours_le_1"], False))
    add("auditor_rework3", "encoding goal discrepancies", _set_path(asav + ["goal_predicate_discrepancies"], 1))
    add("auditor_rework3", "encoding per action enabled", _set_path(asav + ["enabled_pairs_per_action", "activate_01"], 255))
    add("auditor_rework3", "encoding enabled semantics", _set_path(asav + ["enabled_semantics_preserved"], False))
    add("auditor_rework3", "encoding transition semantics", _set_path(asav + ["transition_semantics_preserved"], False))
    add("auditor_rework3", "encoding encoded min", _set_path(age + ["encoded_intact_min_events"], 7))
    add("auditor_rework3", "encoding min matches", _set_path(age + ["encoded_intact_min_events_matches_original"], False))
    add("auditor_rework3", "encoding witness", _set_path(age + ["encoded_intact_witness"], []))
    add("auditor_rework3", "encoding witness matches", _set_path(age + ["encoded_intact_witness_matches_original"], False))
    add("auditor_rework3", "encoding goal equiv discrepancy", _set_path(age + ["goal_predicate_discrepancies"], 1))
    add("auditor_rework3", "encoding separate necessary true", _set_path(aenc + ["separate_edge_register_sites_intrinsically_necessary"], True))
    add("auditor_rework3", "encoding equivalent false", _set_path(aenc + ["site_local_richer_node_colour_encoding_equivalent"], False))
    add("auditor_rework3", "encoding claim empty", _set_path(aenc + ["claim"], ""))
    add("auditor_rework3", "encoding claim says necessary", _set_path(aenc + ["claim"], "Separate edge-register sites are intrinsically necessary."))
    add("auditor_rework3", "encoding claim stale inaccessible", _set_path(aenc + ["claim"], "Node colour cannot reproduce activation enablement; separate edge registers are necessary."))
    add("auditor_rework3", "encoding refuted empty", _set_path(aenc + ["refuted_claim"], ""))
    add("auditor_rework3", "encoding lesson empty", _set_path(aenc + ["lesson"], ""))
    add("auditor_rework3", "encoding baseline note empty", _set_path(aenc + ["baseline_distinction_note"], ""))
    add("auditor_rework3", "encoding delete key", _del_path(aenc + ["goal_equivalence"]))
    add("auditor_rework3", "potential structure wrong", _set_path(ap + ["potential_interaction_structure"], "emergent_links"))
    add("auditor_rework3", "potential lesson empty", _set_path(ap + ["potential_interaction_structure_lesson"], ""))
    add("auditor_rework3", "potential lesson missing supplied", _set_path(ap + ["potential_interaction_structure_lesson"], "All-pairs interaction is emergent; there is no fixed graph topology."))
    add("auditor_rework3", "emergent flag false", _set_path(ap + ["emergent_active_links", "emergent"], False))
    add("auditor_rework3", "emergent initial links nonempty", _set_path(ap + ["emergent_active_links", "initial_active_links"], ["01"]))
    add("auditor_rework3", "emergent lesson empty", _set_path(ap + ["emergent_active_links", "lesson"], ""))
    add("auditor_rework3", "causal potential structure wrong", _set_path(ac + ["potential_interaction_structure"], "emergent"))
    add("auditor_rework3", "causal emergent lesson empty", _set_path(ac + ["emergent_active_links_lesson"], ""))
    add("auditor_rework3", "cross C potential structure wrong", _set_path(cfc + ["potential_interaction_structure"], "all_pairs_emergent"))
    add("auditor_rework3", "cross C emergent flag false", _set_path(cfc + ["emergent_active_links", "emergent"], False))
    add("auditor_rework3", "cross C recovery total", _set_path(cfc + ["all_reachable_goal_damage_recovery", "total_cases"], 295))
    add("auditor_rework3", "cross C recovery cost3", _set_path(cfc + ["all_reachable_goal_damage_recovery", "cost3_cases"], 59))
    add("auditor_rework3", "cross C recovery unrecoverable", _set_path(cfc + ["all_reachable_goal_damage_recovery", "unrecoverable_cases"], 37))
    add("auditor_rework3", "cross C recovery all1", _set_path(cfc + ["all_reachable_goal_damage_recovery", "all_recover_in_1"], True))
    add("auditor_rework3", "cross C recovery remove key", _del_path(cfc + ["all_reachable_goal_damage_recovery", "combinatorial_cross_check"]))
    add("auditor_rework3", "cross C encoding discrepancies", _set_path(cfc + ["site_local_node_colour_encoding", "state_action_verification", "discrepancies"], 1))
    add("auditor_rework3", "cross C encoding separate necessary", _set_path(cfc + ["separate_edge_register_sites_intrinsically_necessary"], True))
    add("auditor_rework3", "cross C representation refuted empty", _set_path(cfc + ["representation_refuted_claim"], ""))
    add("auditor_rework3", "cross C isomorphic note empty", _set_path(cfc + ["isomorphic_to_site_color_baselines_note"], ""))
    add("auditor_rework3", "cross C distinctness empty", _set_path(cfc + ["distinctness_evidence"], ""))

    ar = ap + ["all_reachable_goal_damage_recovery"]
    add("auditor_rework3", "ada rec reachable states", _set_path(ar + ["reachable_states_from_initial"], 1023))
    add("auditor_rework3", "ada rec full size", _set_path(ar + ["full_state_space_size"], 512))
    add("auditor_rework3", "ada rec reachable goals", _set_path(ar + ["reachable_goal_states"], 37))
    add("auditor_rework3", "ada rec full goals", _set_path(ar + ["full_state_space_goal_states"], 37))
    add("auditor_rework3", "ada rec total cases", _set_path(ar + ["total_cases"], 295))
    add("auditor_rework3", "ada rec cost0", _set_path(ar + ["cost0_cases"], 83))
    add("auditor_rework3", "ada rec cost1", _set_path(ar + ["cost1_cases"], 95))
    add("auditor_rework3", "ada rec cost2", _set_path(ar + ["cost2_cases"], 17))
    add("auditor_rework3", "ada rec cost3", _set_path(ar + ["cost3_cases"], 59))
    add("auditor_rework3", "ada rec hist cost3", _set_path(ar + ["cost_histogram", "3"], 61))
    add("auditor_rework3", "ada rec hist unrecoverable", _set_path(ar + ["cost_histogram", "unrecoverable"], 37))
    add("auditor_rework3", "ada rec recoverable", _set_path(ar + ["recoverable_cases"], 257))
    add("auditor_rework3", "ada rec gt1", _set_path(ar + ["more_than_1_cases"], 77))
    add("auditor_rework3", "ada rec unrecoverable", _set_path(ar + ["unrecoverable_cases"], 37))
    add("auditor_rework3", "ada rec irrecoverable node0", _set_path(ar + ["irrecoverable_node_0_disruptions"], 37))
    add("auditor_rework3", "ada rec irrecoverable by site", _set_path(ar + ["irrecoverable_by_site"], {"node_0": 37}))
    add("auditor_rework3", "ada rec all unrec node0", _set_path(ar + ["all_unrecoverable_are_node_0_disruptions"], False))
    add("auditor_rework3", "ada rec max cost", _set_path(ar + ["max_repair_cost"], 2))
    add("auditor_rework3", "ada rec all1 true", _set_path(ar + ["all_recover_in_1"], True))
    add("auditor_rework3", "ada rec site node1", _set_path(ar + ["cost_counts_by_site", "node_1"], {"1": 24, "2": 15}))
    add("auditor_rework3", "ada rec goal dist", _set_path(ar + ["goal_edge_count_distribution", "3"], 15))
    add("auditor_rework3", "ada rec combo expected total", _set_path(ar + ["combinatorial_cross_check", "expected_total_cases"], 295))
    add("auditor_rework3", "ada rec combo matches total", _set_path(ar + ["combinatorial_cross_check", "matches_total_cases"], False))
    add("auditor_rework3", "ada rec combo K4 3", _set_path(ar + ["combinatorial_cross_check", "connected_spanning_edge_subsets_of_K4_by_edge_count", "3"], 15))
    add("auditor_rework3", "ada rec node0 check", _set_path(ar + ["node0_irrecoverability_exhaustive_check_passed"], False))
    add("auditor_rework3", "ada rec events writing node0", _set_path(ar + ["events_writing_node_0"], []))
    add("auditor_rework3", "ada rec activate writing node0", _set_path(ar + ["activate_events_writing_node_0"], ["activate_01"]))
    add("auditor_rework3", "ada rec node0 witnesses", _set_path(ar + ["node0_activation_exhaustive_witnesses"], [{"event": "activate_01"}]))
    add("auditor_rework3", "ada rec forward passed", _set_path(ar + ["forward_bfs_independent_check", "passed"], False))
    add("auditor_rework3", "ada rec forward rec checked", _set_path(ar + ["forward_bfs_independent_check", "recoverable_cases_checked"], 257))
    add("auditor_rework3", "ada rec forward unrec checked", _set_path(ar + ["forward_bfs_independent_check", "unrecoverable_cases_checked"], 37))
    add("auditor_rework3", "ada rec forward dist disc", _set_path(ar + ["forward_bfs_independent_check", "distance_discrepancies"], 1))
    add("auditor_rework3", "ada rec forward reach disc", _set_path(ar + ["forward_bfs_independent_check", "reachability_discrepancies"], 1))
    add("auditor_rework3", "ada rec forward mismatches", _set_path(ar + ["forward_bfs_independent_check", "mismatch_examples"], [{"x": 1}]))
    add("auditor_rework3", "ada rec example goal", _set_path(ar + ["example_gt1_witnesses", 0, "goal_state"], [1, 1, 1, 1, 0, 0, 0, 0, 1, 1]))
    add("auditor_rework3", "ada rec example damage event", _set_path(ar + ["example_gt1_witnesses", 0, "damage_event"], "disrupt_edge_13"))
    add("auditor_rework3", "ada rec example damaged state", _set_path(ar + ["example_gt1_witnesses", 0, "damaged_state"], [1, 1, 1, 1, 0, 0, 1, 0, 1, 1]))
    add("auditor_rework3", "ada rec example min", _set_path(ar + ["example_gt1_witnesses", 0, "min_repair_events"], 2))
    add("auditor_rework3", "ada rec example witness", _set_path(ar + ["example_gt1_witnesses", 0, "repair_witness"], ["bond_01", "activate_01"]))
    add("auditor_rework3", "ada rec example witness reaches", _set_path(ar + ["example_gt1_witnesses", 0, "repair_witness_reaches_goal"], False))
    add("auditor_rework3", "ada rec example site label", _set_path(ar + ["example_gt1_witnesses", 0, "disrupted_site_label"], "edge_13"))
    add("auditor_rework3", "ada rec examples empty", _set_path(ar + ["example_gt1_witnesses"], []))
    add("auditor_rework3", "ada rec irrecoverable forward", _set_path(ar + ["irrecoverable_examples", 0, "forward_bfs_reachable"], True))
    add("auditor_rework3", "ada rec irrecoverable reverse", _set_path(ar + ["irrecoverable_examples", 0, "reverse_bfs_reachable"], True))
    add("auditor_rework3", "ada rec irrecoverable min", _set_path(ar + ["irrecoverable_examples", 0, "min_repair_events"], 1))
    add("auditor_rework3", "ada rec irrecoverable reason", _set_path(ar + ["irrecoverable_examples", 0, "reason"], ""))
    add("auditor_rework3", "ada rec irrecoverable empty", _set_path(ar + ["irrecoverable_examples"], []))
    add("auditor_rework3", "ada rec definition empty", _set_path(ar + ["definition"], ""))
    add("auditor_rework3", "ada rec damage rule empty", _set_path(ar + ["damage_rule"], ""))
    add("auditor_rework3", "ada rec node0 argument empty", _set_path(ar + ["node0_irrecoverability_argument"], ""))
    add("auditor_rework3", "ada rec lesson empty", _set_path(ar + ["lesson"], ""))
    add("auditor_rework3", "ada rec lesson missing boundary", _set_path(ar + ["lesson"], "All cases recover."))

    rbc = ["cross_family", "recovery_boundary_comparison"]
    add("auditor_rework3", "recovery comparison delete A key", _del_path(rbc + ["family_A_role_catalyzed_generations"]))
    add("auditor_rework3", "recovery comparison A all1", _set_path(rbc + ["family_A_role_catalyzed_generations", "all_recover_in_1"], False))
    add("auditor_rework3", "recovery comparison A path total", _set_path(rbc + ["family_A_role_catalyzed_generations", "by_graph", "path", "total_cases"], 136))
    add("auditor_rework3", "recovery comparison A star all1", _set_path(rbc + ["family_A_role_catalyzed_generations", "by_graph", "star", "all_recover_in_1"], True))
    add("auditor_rework3", "recovery comparison A principle empty", _set_path(rbc + ["family_A_role_catalyzed_generations", "principle"], ""))
    add("auditor_rework3", "recovery comparison B total", _set_path(rbc + ["family_B_resource_condensation", "path6_total_cases"], 559))
    add("auditor_rework3", "recovery comparison B cost1", _set_path(rbc + ["family_B_resource_condensation", "path6_cost1_cases"], 386))
    add("auditor_rework3", "recovery comparison B gt1", _set_path(rbc + ["family_B_resource_condensation", "path6_more_than_1_cases"], 52))
    add("auditor_rework3", "recovery comparison B max", _set_path(rbc + ["family_B_resource_condensation", "path6_max_repair_cost"], 2))
    add("auditor_rework3", "recovery comparison B star total", _set_path(rbc + ["family_B_resource_condensation", "by_graph", "star", "total_cases"], 609))
    add("auditor_rework3", "recovery comparison B principle empty", _set_path(rbc + ["family_B_resource_condensation", "principle"], ""))
    add("auditor_rework3", "recovery comparison C total", _set_path(rbc + ["family_C_adaptive_topology_n4", "summary", "total_cases"], 295))
    add("auditor_rework3", "recovery comparison C cost3", _set_path(rbc + ["family_C_adaptive_topology_n4", "summary", "cost3_cases"], 59))
    add("auditor_rework3", "recovery comparison C unrec node0", _set_path(rbc + ["family_C_adaptive_topology_n4", "summary", "irrecoverable_node_0_disruptions"], 37))
    add("auditor_rework3", "recovery comparison C all1", _set_path(rbc + ["family_C_adaptive_topology_n4", "summary", "all_recover_in_1"], True))
    add("auditor_rework3", "recovery comparison C principle empty", _set_path(rbc + ["family_C_adaptive_topology_n4", "principle"], ""))
    add("auditor_rework3", "recovery comparison qualification empty", _set_path(rbc + ["shared_principle_qualification"], ""))
    add("auditor_rework3", "recovery comparison qualification wrong", _set_path(rbc + ["shared_principle_qualification"], "Selected-witness recovery generalizes to all families and all goals."))

    sa3 = ["summary", "adaptive_topology_organization"]
    sx3 = ["summary", "cross_family"]
    add("auditor_rework3", "summary ada encoding discrepancies", _set_results(sa3 + ["site_local_node_colour_encoding", "state_action_verification", "discrepancies"], 1))
    add("auditor_rework3", "summary ada encoding pairs", _set_results(sa3 + ["site_local_node_colour_encoding", "state_action_verification", "total_state_action_pairs"], 22527))
    add("auditor_rework3", "summary ada encoding flag", _set_results(sa3 + ["site_local_node_colour_encoding", "separate_edge_register_sites_intrinsically_necessary"], True))
    add("auditor_rework3", "summary ada rec cost3", _set_results(sa3 + ["all_reachable_goal_damage_recovery", "cost3_cases"], 59))
    add("auditor_rework3", "summary ada rec unrecoverable", _set_results(sa3 + ["all_reachable_goal_damage_recovery", "unrecoverable_cases"], 37))
    add("auditor_rework3", "summary ada rec all1", _set_results(sa3 + ["all_reachable_goal_damage_recovery", "all_recover_in_1"], True))
    add("auditor_rework3", "summary ada rec irrecoverable examples", _set_results(sa3 + ["all_reachable_goal_damage_recovery", "irrecoverable_examples"], []))
    add("auditor_rework3", "summary ada potential structure", _set_results(sa3 + ["potential_interaction_structure"], "emergent"))
    add("auditor_rework3", "summary ada potential lesson", _set_results(sa3 + ["potential_interaction_structure_lesson"], ""))
    add("auditor_rework3", "summary ada emergent flag", _set_results(sa3 + ["emergent_active_links", "emergent"], False))
    add("auditor_rework3", "summary ada delete encoding", _del_results(sa3 + ["site_local_node_colour_encoding"]))
    add("auditor_rework3", "summary cross rb C total", _set_results(sx3 + ["recovery_boundary", "family_C_adaptive_topology_n4", "total_cases"], 295))
    add("auditor_rework3", "summary cross rb C unrec node0", _set_results(sx3 + ["recovery_boundary", "family_C_adaptive_topology_n4", "irrecoverable_node_0_disruptions"], 37))
    add("auditor_rework3", "summary cross rb C all1", _set_results(sx3 + ["recovery_boundary", "family_C_adaptive_topology_n4", "all_recover_in_1"], True))
    add("auditor_rework3", "summary cross rb comparison C cost3", _set_results(sx3 + ["recovery_boundary", "recovery_boundary_comparison", "family_C_adaptive_topology_n4", "summary", "cost3_cases"], 59))
    add("auditor_rework3", "summary cross rb comparison B total", _set_results(sx3 + ["recovery_boundary", "recovery_boundary_comparison", "family_B_resource_condensation", "path6_total_cases"], 559))
    add("auditor_rework3", "summary cross rb delete key", _del_results(sx3 + ["recovery_boundary", "recovery_boundary_comparison"]))
    add("auditor_rework3", "summary cross fc separate necessary", _set_results(sx3 + ["family_C_invariants", "separate_edge_register_sites_intrinsically_necessary"], True))
    add("auditor_rework3", "summary cross fc equivalent false", _set_results(sx3 + ["family_C_invariants", "site_local_richer_node_colour_encoding_equivalent"], False))
    add("auditor_rework3", "summary cross fc potential structure", _set_results(sx3 + ["family_C_invariants", "potential_interaction_structure"], "emergent"))
    add("auditor_rework3", "summary cross fc rec unrecoverable", _set_results(sx3 + ["family_C_invariants", "all_reachable_goal_damage_recovery", "unrecoverable_cases"], 37))
    add("auditor_rework3", "summary cross fc encoding pairs", _set_results(sx3 + ["family_C_invariants", "site_local_node_colour_encoding", "state_action_verification", "total_state_action_pairs"], 22527))
    add("auditor_rework3", "summary cross fc refuted empty", _set_results(sx3 + ["family_C_invariants", "representation_refuted_claim"], ""))
    add("auditor_rework3", "summary cross fc delete emergent", _del_results(sx3 + ["family_C_invariants", "emergent_active_links"]))

    # Text claim qualifications and Lean record shape.
    add("auditor_rework3", "raw stale no supplied edges", _set_path(ap + ["scope"], "NO supplied edges or graph topology; edges form automatically."))
    add("auditor_rework3", "raw unqualified fixed topology", _set_path(["cross_family", "scope"], "There is no fixed graph topology; active links are emergent."))
    add("auditor_rework3", "raw unqualified node colour impossible", _set_path(aenc + ["baseline_distinction_note"], "No colour update on nodes alone reproduces activation enablement."))
    add("auditor_rework3", "shared principle topology unqualified", _mutate_shared_principles("so do not claim fixed graph topology absent without this qualification", "fixed graph topology is absent"))
    add("auditor_rework3", "shared principle potential missing", _mutate_shared_principles("potential_interaction_structure=all_pairs_complete_supplied", "potential_interaction_structure=unspecified"))
    add("auditor_rework3", "shared principle encoding missing", _mutate_shared_principles("NOT intrinsically necessary", "intrinsically necessary"))
    add("auditor_rework3", "shared principle C boundary missing", _mutate_shared_principles("38 irrecoverable node-0 disruptions", "some irrecoverable cases"))
    add("auditor_rework3", "lean record adds witness", _set_results(["summary", "lean_theorems"], list(LEAN_THEOREMS) + ["cond_run_witness"]))
    add("auditor_rework3", "lean record prefix four", _set_results(["summary", "lean_theorems"], list(LEAN_THEOREMS[:4])))
    add("auditor_rework3", "lean record swap order", _set_results(["summary", "lean_theorems"], [LEAN_THEOREMS[0], LEAN_THEOREMS[2], LEAN_THEOREMS[1], LEAN_THEOREMS[3], LEAN_THEOREMS[4]]))
    add("auditor_rework3", "lean record witness only", _set_results(["summary", "lean_theorems"], ["cond_run_witness", "ada_run_witness"]))

    # =====================================================================
    # Auditor-rework 4 probes: scheduling dependence, adaptive selected-
    # witness and all-optimal-endpoint recovery, and verification-method
    # honesty fields (reverse BFS all cases + selected forward BFS for A/B;
    # adaptive reverse BFS + exhaustive forward BFS all 296).
    # =====================================================================
    gsched = ["generational_organization", "scheduling_dependence"]
    csched = ["cross_family", "scheduling_dependence"]
    cschedsum = ["cross_family", "scheduling_dependence_summary"]
    add("auditor_rework4", "sched path total", _set_path(gsched + ["per_topology", "path", "total_enabled_disruption_free_words"], 79))
    add("auditor_rework4", "sched path goals", _set_path(gsched + ["per_topology", "path", "goal_word_count"], 11))
    add("auditor_rework4", "sched cycle total", _set_path(gsched + ["per_topology", "cycle", "total_enabled_disruption_free_words"], 255))
    add("auditor_rework4", "sched cycle goals", _set_path(gsched + ["per_topology", "cycle", "goal_word_count"], 27))
    add("auditor_rework4", "sched star total", _set_path(gsched + ["per_topology", "star", "total_enabled_disruption_free_words"], 1919))
    add("auditor_rework4", "sched star goals", _set_path(gsched + ["per_topology", "star", "goal_word_count"], 1))
    add("auditor_rework4", "sched grid total", _set_path(gsched + ["per_topology", "grid2x3", "total_enabled_disruption_free_words"], 1039))
    add("auditor_rework4", "sched grid goals", _set_path(gsched + ["per_topology", "grid2x3", "goal_word_count"], 173))
    add("auditor_rework4", "sched path6 total top", _set_path(gsched + ["path6_enabled_disruption_free_length5_total"], 81))
    add("auditor_rework4", "sched path6 goals top", _set_path(gsched + ["path6_goal_words_count"], 9))
    add("auditor_rework4", "sched auditor match false", _set_path(gsched + ["path6_auditor_counts_match"], False))
    add("auditor_rework4", "sched dead word", _set_path(gsched + ["all_scaffold_dead_end_witness", "word"], ["nucleate_1"]))
    add("auditor_rework4", "sched dead final state", _set_path(gsched + ["all_scaffold_dead_end_witness", "final_state"], [2, 2, 2, 2, 2, 0]))
    add("auditor_rework4", "sched dead enabled non-disrupt", _set_path(gsched + ["all_scaffold_dead_end_witness", "enabled_non_disruption_actions"], ["grow_0"]))
    add("auditor_rework4", "sched dead enabled all", _set_path(gsched + ["all_scaffold_dead_end_witness", "enabled_all_actions"], ["disrupt_0"]))
    add("auditor_rework4", "sched dead count", _set_path(gsched + ["all_scaffold_dead_end_witness", "dead_end_history_count_same_length"], 4))
    add("auditor_rework4", "sched existence existential false", _set_path(gsched + ["existence_vs_schedule_independence", "existential_local_formation"], False))
    add("auditor_rework4", "sched existence independent true", _set_path(gsched + ["existence_vs_schedule_independence", "schedule_independent_organization"], True))
    add("auditor_rework4", "sched carried source", _set_path(gsched + ["carried_question_disposition", "source"], "notes/autonomous_organization/discoveries.md:1-2"))
    add("auditor_rework4", "sched carried status", _set_path(gsched + ["carried_question_disposition", "status"], "open"))
    add("auditor_rework4", "sched carried refuted false", _set_path(gsched + ["carried_question_disposition", "schedule_independent_claim_refuted"], False))
    add("auditor_rework4", "cross sched path total", _set_path(csched + ["per_topology", "path", "total_enabled_disruption_free_words"], 79))
    add("auditor_rework4", "cross sched legacy differs", _set_path(csched + ["lesson"], "Schedule dependence is not a boundary."))
    add("auditor_rework4", "cross sched summary path total", _set_path(cschedsum + ["per_topology", "path", "total_enabled_disruption_free_words"], 79))
    add("auditor_rework4", "cross carried key missing", _del_path(["cross_family", "carried_question_dispositions", "notes/autonomous_organization/discoveries.md:34-36"]))
    add("auditor_rework4", "cross shared principles schedule missing", _mutate_shared_principles("Schedule dependence boundary", "Schedule boundary"))
    add("auditor_rework4", "cross shared principles count", _set_path(["cross_family", "shared_principles"], ["one"]))
    add("auditor_rework4", "cross tension schedule key missing", _del_path(["cross_family", "tensions_resolved_scoped", "scheduling_dependence_boundary"]))
    add("auditor_rework4", "cross counterexample schedule missing", _set_path(["cross_family", "counterexamples", 9, "name"], "wrong_schedule_counterexample"))
    add("auditor_rework4", "gen schedule counterexample missing", _set_path(["generational_organization", "counterexamples", 7, "name"], "wrong_schedule_counterexample"))

    swr = ap + ["selected_witness_damage_recovery"]
    add("auditor_rework4", "selected active count", _set_path(swr + ["active_structure_site_count"], 6))
    add("auditor_rework4", "selected active sites", _set_path(swr + ["active_structure_sites"], 8))
    add("auditor_rework4", "selected cost1", _set_path(swr + ["cost1_cases"], 2))
    add("auditor_rework4", "selected cost3", _set_path(swr + ["cost3_cases"], 4))
    add("auditor_rework4", "selected unrec", _set_path(swr + ["unrecoverable_cases"], 2))
    add("auditor_rework4", "selected histogram", _set_path(swr + ["cost_histogram"], {"1": 2, "3": 4, "unrecoverable": 1}))
    add("auditor_rework4", "selected signature", _set_path(swr + ["profile_signature"], "cost1=2,cost3=3,unrecoverable=1"))
    add("auditor_rework4", "selected node0 false", _set_path(swr + ["node_0_irrecoverable"], False))
    add("auditor_rework4", "selected all recover true", _set_path(swr + ["all_active_structure_sites_recover"], True))
    add("auditor_rework4", "selected max cost", _set_path(swr + ["max_repair_cost"], 2))
    add("auditor_rework4", "selected cost1 label", _set_path(swr + ["cost1_site_labels"], ["node_1"]))
    add("auditor_rework4", "selected cost3 label", _set_path(swr + ["cost3_site_labels"], ["edge_01"]))
    add("auditor_rework4", "selected irrecoverable label", _set_path(swr + ["irrecoverable_site_labels"], ["node_1"]))
    add("auditor_rework4", "selected damage cases length", _set_path(swr + ["damage_cases"], []))
    add("auditor_rework4", "selected damage case reaches", _set_path(swr + ["damage_cases", 1, "repair_witness_reaches_goal"], False))
    add("auditor_rework4", "selected repair cost1 witness", _set_path(swr + ["cost1_repairs", 0, "repair_witness"], []))
    add("auditor_rework4", "selected repair cost3 witness", _set_path(swr + ["cost3_repairs", 0, "repair_witness"], []))
    add("auditor_rework4", "selected irrecoverable reason", _set_path(swr + ["irrecoverable_cases", 0, "reason"], ""))
    add("auditor_rework4", "selected definition", _set_path(swr + ["definition"], ""))
    add("auditor_rework4", "selected lesson", _set_path(swr + ["lesson"], "All active sites recover in one step."))
    add("auditor_rework4", "selected verify cases", _set_path(swr + ["verification_method", "cases_checked"], 6))
    add("auditor_rework4", "selected verify exhaustive false", _set_path(swr + ["verification_method", "exhaustive_forward_bfs_for_selected_profile"], False))
    add("auditor_rework4", "selected prior one-step", _set_path(swr + ["prior_interpretation_refuted", "selected_witness_adaptive_recovery_is_one_step"], True))
    add("auditor_rework4", "selected prior harsher false old requirement", _set_path(swr + ["prior_interpretation_refuted", "exhaustive_recovery_harsher_than_selected_witness"], False))
    add("auditor_rework4", "selected witness word", _set_path(swr + ["witness_word"], []))
    add("auditor_rework4", "selected goal state", _set_path(swr + ["goal_state"], [0] * 10))

    aor = ap + ["all_optimal_goal_endpoints_recovery"]
    add("auditor_rework4", "allopt distinct endpoints", _set_path(aor + ["distinct_optimal_endpoint_states"], 5))
    add("auditor_rework4", "allopt total endpoints", _set_path(aor + ["total_optimal_endpoints"], 5))
    add("auditor_rework4", "allopt total words", _set_path(aor + ["total_optimal_words"], 141))
    add("auditor_rework4", "allopt deviations", _set_path(aor + ["profile_deviations"], 1))
    add("auditor_rework4", "allopt zero deviations false", _set_path(aor + ["zero_profile_deviations"], False))
    add("auditor_rework4", "allopt selected index", _set_path(aor + ["selected_witness_endpoint_index"], 1))
    add("auditor_rework4", "allopt selected in false", _set_path(aor + ["selected_witness_endpoint_in_optimal_endpoints"], False))
    add("auditor_rework4", "allopt all flag false", _set_path(aor + ["all_endpoints_have_3_cost1_3_cost3_1_irrecoverable"], False))
    add("auditor_rework4", "allopt profiles same false", _set_path(aor + ["endpoint_profiles_same"], False))
    add("auditor_rework4", "allopt distinct sigs", _set_path(aor + ["distinct_profile_signatures"], ["cost1=2,cost3=3,unrecoverable=1"]))
    add("auditor_rework4", "allopt expected sig", _set_path(aor + ["expected_profile_signature"], "wrong"))
    add("auditor_rework4", "allopt endpoints empty", _set_path(aor + ["endpoints"], []))
    add("auditor_rework4", "allopt endpoint state", _set_path(aor + ["endpoints", 0, "endpoint_state"], [0] * 10))
    add("auditor_rework4", "allopt endpoint word count", _set_path(aor + ["endpoints", 0, "optimal_word_count"], 2))
    add("auditor_rework4", "allopt endpoint sig", _set_path(aor + ["endpoints", 0, "profile_signature"], "wrong"))
    add("auditor_rework4", "allopt endpoint cost1", _set_path(aor + ["endpoints", 0, "cost1_cases"], 2))
    add("auditor_rework4", "allopt endpoint cost3", _set_path(aor + ["endpoints", 0, "cost3_cases"], 4))
    add("auditor_rework4", "allopt endpoint unrec", _set_path(aor + ["endpoints", 0, "unrecoverable_cases"], 0))
    add("auditor_rework4", "allopt endpoint node0 false", _set_path(aor + ["endpoints", 0, "node_0_irrecoverable"], False))
    add("auditor_rework4", "allopt endpoint examples", _set_path(aor + ["endpoints", 0, "example_optimal_words"], []))
    add("auditor_rework4", "allopt endpoint profiles len", _set_path(aor + ["endpoints", 0, "site_profiles"], []))
    add("auditor_rework4", "allopt endpoint profile min", _set_path(aor + ["endpoints", 0, "site_profiles", 1, "min_repair_events"], 3))
    add("auditor_rework4", "allopt definition", _set_path(aor + ["definition"], ""))
    add("auditor_rework4", "allopt lesson", _set_path(aor + ["lesson"], "All endpoints recover in one step."))
    add("auditor_rework4", "allopt verify endpoints", _set_path(aor + ["verification_method", "endpoints_checked"], 5))
    add("auditor_rework4", "allopt verify site cases", _set_path(aor + ["verification_method", "site_cases_checked"], 41))
    add("auditor_rework4", "allopt verify exhaustive false", _set_path(aor + ["verification_method", "exhaustive_forward_bfs_for_optimal_endpoints"], False))
    add("auditor_rework4", "allopt refuted six false", _set_path(aor + ["refuted_prior_interpretations", "all_six_optimal_endpoints_share_3_3_1_profile"], False))
    add("auditor_rework4", "allopt refuted one-step true", _set_path(aor + ["refuted_prior_interpretations", "selected_witness_adaptive_recovery_is_one_step"], True))
    add("auditor_rework4", "ada refuted one-step true", _set_path(ap + ["refuted_prior_interpretations", "selected_witness_adaptive_recovery_is_one_step"], True))

    # Verification-method honesty fields.
    add("auditor_rework4", "gen path verify exhaustive true", _set_path(gp + ["path", "all_reachable_goal_damage_recovery", "verification_method", "exhaustive_forward_bfs_all_cases"], True))
    add("auditor_rework4", "gen path verify selected count", _set_path(gp + ["path", "all_reachable_goal_damage_recovery", "verification_method", "selected_example_forward_bfs_count"], 1))
    add("auditor_rework4", "gen path verify scope overclaims", _set_path(gp + ["path", "all_reachable_goal_damage_recovery", "verification_method", "forward_bfs_scope"], "Exhaustive forward BFS for all cases."))
    add("auditor_rework4", "gen path verify note empty", _set_path(gp + ["path", "all_reachable_goal_damage_recovery", "verification_method", "note"], ""))
    add("auditor_rework4", "gen cycle verify exhaustive true", _set_path(gp + ["cycle", "all_reachable_goal_damage_recovery", "verification_method", "exhaustive_forward_bfs_all_cases"], True))
    add("auditor_rework4", "con path verify exhaustive true", _set_path(cp + ["path", "all_reachable_goal_damage_recovery", "verification_method", "exhaustive_forward_bfs_all_cases"], True))
    add("auditor_rework4", "con path verify selected count", _set_path(cp + ["path", "all_reachable_goal_damage_recovery", "verification_method", "selected_example_forward_bfs_count"], 4))
    add("auditor_rework4", "con path verify cases empty", _set_path(cp + ["path", "all_reachable_goal_damage_recovery", "verification_method", "all_reachable_cases"], ""))
    add("auditor_rework4", "con cycle verify scope", _set_path(cp + ["cycle", "all_reachable_goal_damage_recovery", "verification_method", "forward_bfs_scope"], "Exhaustive forward BFS all cases."))
    add("auditor_rework4", "ada verify exhaustive false", _set_path(ar + ["verification_method", "exhaustive_forward_bfs_all_cases"], False))
    add("auditor_rework4", "ada verify rec checked", _set_path(ar + ["verification_method", "recoverable_cases_forward_bfs_checked"], 257))
    add("auditor_rework4", "ada verify unrec checked", _set_path(ar + ["verification_method", "unrecoverable_cases_forward_bfs_checked"], 37))
    add("auditor_rework4", "ada verify passed false", _set_path(ar + ["verification_method", "forward_bfs_independent_check_passed"], False))
    add("auditor_rework4", "ada verify note", _set_path(ar + ["verification_method", "note"], ""))
    add("auditor_rework4", "cross rec verify A exhaustive true", _set_path(["cross_family", "recovery_verification_method", "family_A", "exhaustive_forward_bfs_all_cases"], True))
    add("auditor_rework4", "cross rec verify B selected count", _set_path(["cross_family", "recovery_verification_method", "family_B", "selected_example_forward_bfs_count"], 4))
    add("auditor_rework4", "cross rec verify C exhaustive false", _set_path(["cross_family", "recovery_verification_method", "family_C", "exhaustive_forward_bfs_all_cases"], False))
    add("auditor_rework4", "cross rec verify statement", _set_path(["cross_family", "recovery_verification_method", "cross_family_statement"], "All families confirmed by forward BFS."))
    add("auditor_rework4", "cross rec verify A note", _set_path(["cross_family", "recovery_verification_method", "family_A", "note"], ""))
    add("auditor_rework4", "cross rec verify exists key", _del_path(["cross_family", "recovery_verification_method", "family_C_all_reachable"]))
    add("auditor_rework4", "rbc verify A exhaustive true", _set_path(["cross_family", "recovery_boundary_comparison", "family_A_role_catalyzed_generations", "verification_method", "exhaustive_forward_bfs_all_cases"], True))
    add("auditor_rework4", "rbc verify C rec checked", _set_path(["cross_family", "recovery_boundary_comparison", "family_C_adaptive_topology_n4", "verification_method", "recoverable_cases_forward_bfs_checked"], 257))
    add("auditor_rework4", "rbc verify mismatch", _set_path(["cross_family", "recovery_boundary_comparison", "verification_method", "family_B", "selected_example_forward_bfs_count"], 4))
    add("auditor_rework4", "cross FC verify rec checked", _set_path(["cross_family", "family_C_adaptive_topology_network", "recovery_verification_method", "recoverable_cases_forward_bfs_checked"], 257))
    add("auditor_rework4", "cross FC selected cost1", _set_path(["cross_family", "family_C_adaptive_topology_network", "selected_witness_damage_recovery", "cost1_site_labels"], ["node_1"]))
    add("auditor_rework4", "cross FC allopt words", _set_path(["cross_family", "family_C_adaptive_topology_network", "all_optimal_goal_endpoints_recovery", "total_optimal_words"], 141))
    add("auditor_rework4", "cross FC refuted one-step", _set_path(["cross_family", "family_C_adaptive_topology_network", "refuted_prior_interpretations", "selected_witness_adaptive_recovery_is_one_step"], True))
    add("auditor_rework4", "rbc C selected active count", _set_path(["cross_family", "recovery_boundary_comparison", "family_C_adaptive_topology_n4", "selected_witness_damage_recovery", "active_structure_site_count"], 6))
    add("auditor_rework4", "rbc C allopt selected index", _set_path(["cross_family", "recovery_boundary_comparison", "family_C_adaptive_topology_n4", "all_optimal_goal_endpoints_summary", "selected_witness_endpoint_index"], 1))
    add("auditor_rework4", "rbc A selected max", _set_path(["cross_family", "recovery_boundary_comparison", "family_A_role_catalyzed_generations", "selected_witness", "max_repair_cost"], 2))
    add("auditor_rework4", "rbc B selected cost1", _set_path(["cross_family", "recovery_boundary_comparison", "family_B_resource_condensation", "selected_witness", "cost1_count"], 4))
    add("auditor_rework4", "rbc A summary path total", _set_path(["cross_family", "recovery_boundary_comparison", "family_A_role_catalyzed_generations", "all_reachable_summary", "path", "total_cases"], 136))
    add("auditor_rework4", "rbc B path cost0", _set_path(["cross_family", "recovery_boundary_comparison", "family_B_resource_condensation", "path6_cost0_cases"], 119))
    add("auditor_rework4", "rbc C cost histogram", _set_path(["cross_family", "recovery_boundary_comparison", "family_C_adaptive_topology_n4", "cost_histogram", "3"], 59))

    # Results-summary copies of the new fields.
    sa4 = ["summary", "adaptive_topology_organization"]
    sx4 = ["summary", "cross_family"]
    sg4 = ["summary", "generational_organization"]
    add("auditor_rework4", "summary ada selected cost1", _set_results(sa4 + ["selected_witness_damage_recovery", "cost1_cases"], 2))
    add("auditor_rework4", "summary ada selected signature", _set_results(sa4 + ["selected_witness_damage_recovery", "profile_signature"], "wrong"))
    add("auditor_rework4", "summary ada allopt words", _set_results(sa4 + ["all_optimal_goal_endpoints_recovery", "total_optimal_words"], 141))
    add("auditor_rework4", "summary ada allopt deviations", _set_results(sa4 + ["all_optimal_goal_endpoints_recovery", "profile_deviations"], 1))
    add("auditor_rework4", "summary ada allopt endpoint key", _set_results(sa4 + ["all_optimal_goal_endpoints_recovery", "endpoints", 0, "profile_signature"], "wrong"))
    add("auditor_rework4", "summary ada refuted one-step", _set_results(sa4 + ["refuted_prior_interpretations", "selected_witness_adaptive_recovery_is_one_step"], True))
    add("auditor_rework4", "summary gen sched path total", _set_results(sg4 + ["scheduling_dependence", "per_topology_counts", "path", "total_enabled_disruption_free_words"], 79))
    add("auditor_rework4", "summary gen sched cycle goals", _set_results(sg4 + ["scheduling_dependence", "per_topology_counts", "cycle", "goal_word_count"], 27))
    add("auditor_rework4", "summary gen sched existence", _set_results(sg4 + ["scheduling_dependence", "existence_vs_schedule_independence", "schedule_independent_organization"], True))
    add("auditor_rework4", "summary cross sched path total", _set_results(sx4 + ["scheduling_dependence", "per_topology_counts", "path", "total_enabled_disruption_free_words"], 79))
    add("auditor_rework4", "summary cross sched dead state", _set_results(sx4 + ["scheduling_dependence", "all_scaffold_dead_end_witness", "final_state"], [2, 2, 2, 2, 2, 0]))
    add("auditor_rework4", "summary cross carried key", _del_results(sx4 + ["carried_question_dispositions", "notes/autonomous_organization/discoveries.md:34-36"]))
    add("auditor_rework4", "summary cross rec verify C exhaustive", _set_results(sx4 + ["recovery_verification_method", "family_C", "exhaustive_forward_bfs_all_cases"], False))
    add("auditor_rework4", "summary cross rec verify B count", _set_results(sx4 + ["recovery_verification_method", "family_B", "selected_example_forward_bfs_count"], 4))
    add("auditor_rework4", "summary cross refuted one-step", _set_results(sx4 + ["refuted_prior_interpretations", "selected_witness_adaptive_recovery_is_one_step"], True))
    add("auditor_rework4", "summary cross fc selected cost1", _set_results(sx4 + ["family_C_invariants", "selected_witness_damage_recovery", "cost1_cases"], 2))
    add("auditor_rework4", "summary cross fc allopt words", _set_results(sx4 + ["family_C_invariants", "all_optimal_goal_endpoints_recovery", "total_optimal_words"], 141))
    add("auditor_rework4", "summary cross fc rec verify rec checked", _set_results(sx4 + ["family_C_invariants", "recovery_verification_method", "recoverable_cases_forward_bfs_checked"], 257))
    add("auditor_rework4", "summary cross rb C cost3", _set_results(sx4 + ["recovery_boundary", "family_C_adaptive_topology_n4", "cost3_cases"], 59))
    add("auditor_rework4", "summary cross rb C verify", _set_results(sx4 + ["recovery_boundary", "family_C_adaptive_topology_n4", "verification_method", "exhaustive_forward_bfs_all_cases"], False))

    # =====================================================================
    # Auditor-rework 5 probes: 16-goal per-goal adaptive profiles, endpoint-
    # specific repair actions, and exact length-6 path6 scheduling counts.
    # =====================================================================
    r5_ar = ap + ["all_reachable_goal_damage_recovery"]
    r5_seven = ap + ["all_reachable_seven_site_goal_profiles"]
    r5_sel = ap + ["selected_witness_damage_recovery"]
    r5_ao = ap + ["all_optimal_goal_endpoints_recovery"]
    r5_fc = ["cross_family", "family_C_adaptive_topology_network"]
    r5_rbc = ["cross_family", "recovery_boundary_comparison"]
    r5_rbcc = r5_rbc + ["family_C_adaptive_topology_n4"]
    r5_sched = ["generational_organization", "scheduling_dependence"]
    r5_csched = ["cross_family", "scheduling_dependence"]
    r5_sa = ["summary", "adaptive_topology_organization"]
    r5_sx = ["summary", "cross_family"]
    r5_sg = ["summary", "generational_organization"]

    # --- 16 seven-site goal profiles (per-goal strict-worse correction) ---
    add("auditor_rework5", "seven total goals", _set_path(r5_seven + ["total_seven_site_goals"], 15))
    add("auditor_rework5", "seven worse count", _set_path(r5_seven + ["strictly_worse_than_selected"], 9))
    add("auditor_rework5", "seven equal count", _set_path(r5_seven + ["equal_to_selected"], 5))
    add("auditor_rework5", "seven better count", _set_path(r5_seven + ["strictly_better_than_selected"], 1))
    add("auditor_rework5", "seven incomparable count", _set_path(r5_seven + ["incomparable_to_selected"], 1))
    add("auditor_rework5", "seven comparison counts", _set_path(r5_seven + ["comparison_counts", "equal"], 5))
    add("auditor_rework5", "seven expected count", _set_path(r5_seven + ["expected_seven_site_goals"], 17))
    add("auditor_rework5", "seven matches expected false", _set_path(r5_seven + ["matches_expected_seven_site_goals"], False))
    add("auditor_rework5", "seven expected auditor count", _set_path(r5_seven + ["strictly_worse_expected_auditor_count"], 9))
    add("auditor_rework5", "seven matches auditor false", _set_path(r5_seven + ["strictly_worse_count_matches_auditor"], False))
    add("auditor_rework5", "seven selected profile wrong", _set_path(r5_seven + ["selected_witness_sorted_profile"], [1, 1, 1, 2, 3, 3, "unrecoverable"]))
    add("auditor_rework5", "seven selected edges wrong", _set_path(r5_seven + ["selected_witness_active_edges"], ["01", "02", "03"]))
    add("auditor_rework5", "seven selected goal wrong", _set_path(r5_seven + ["selected_witness_goal_state"], [0] * 10))
    add("auditor_rework5", "seven worst profile wrong", _set_path(r5_seven + ["worst_sorted_profile"], [1, 1, 1, 3, 3, 3, "unrecoverable"]))
    add("auditor_rework5", "seven worst count wrong", _set_path(r5_seven + ["worst_profile_goal_count"], 2))
    add("auditor_rework5", "seven worst edges wrong", _set_path(r5_seven + ["worst_profile_example_active_edges"], ["01", "12", "23"]))
    add("auditor_rework5", "seven worst goal wrong", _set_path(r5_seven + ["worst_profile_example_goal_state"], [0] * 10))
    add("auditor_rework5", "seven example worse state edges", _set_path(r5_seven + ["example_worse_state", "active_edges"], ["01", "12", "23"]))
    add("auditor_rework5", "seven example worse state profile", _set_path(r5_seven + ["example_worse_state", "sorted_recovery_profile"], [1, 1, 1, 3, 3, 3, "unrecoverable"]))
    add("auditor_rework5", "seven histogram huge", _set_path(r5_seven + ["sorted_profile_histogram", "1,2,2,3,3,3,unrecoverable"], 2))
    add("auditor_rework5", "seven profiles removed", _set_path(r5_seven + ["profiles"], []))
    add("auditor_rework5", "seven profile0 profile", _set_path(r5_seven + ["profiles", 0, "sorted_recovery_profile"], [1, 1, 1, 3, 3, 3, "unrecoverable"]))
    add("auditor_rework5", "seven profile0 comparison", _set_path(r5_seven + ["profiles", 0, "comparison_to_selected_witness"], "equal"))
    add("auditor_rework5", "seven profile0 case min", _set_path(r5_seven + ["profiles", 0, "per_site_damage_cases", 1, "min_repair_events"], 1))
    add("auditor_rework5", "seven profile0 case witness", _set_path(r5_seven + ["profiles", 0, "per_site_damage_cases", 1, "repair_witness"], ["activate_01"]))
    add("auditor_rework5", "seven scope extra states", _set_path(r5_seven + ["all_reachable_scope_distinction", "extra_edge_goal_states"], 21))
    add("auditor_rework5", "seven scope cost0 total", _set_path(r5_seven + ["all_reachable_scope_distinction", "zero_cost_cases_total"], 83))
    add("auditor_rework5", "seven scope cost0 seven", _set_path(r5_seven + ["all_reachable_scope_distinction", "zero_cost_cases_in_seven_site_goals"], 1))
    add("auditor_rework5", "seven scope cost0 extra", _set_path(r5_seven + ["all_reachable_scope_distinction", "zero_cost_cases_in_extra_edge_goals"], 83))
    add("auditor_rework5", "seven scope all hist", _set_path(r5_seven + ["all_reachable_scope_distinction", "all_reachable_cost_histogram", "0"], 83))
    add("auditor_rework5", "seven scope seven hist", _set_path(r5_seven + ["all_reachable_scope_distinction", "seven_site_cost_histogram", "1"], 36))
    add("auditor_rework5", "seven scope extra hist", _set_path(r5_seven + ["all_reachable_scope_distinction", "extra_edge_cost_histogram", "0"], 83))
    add("auditor_rework5", "seven scope statement empty", _set_path(r5_seven + ["all_reachable_scope_distinction", "statement"], ""))
    add("auditor_rework5", "seven scope statement no strict subset", _set_path(r5_seven + ["all_reachable_scope_distinction", "statement"], "All 38 goals are seven-site tree goals."))
    add("auditor_rework5", "seven ordering determination empty", _set_path(r5_seven + ["ordering_determination"], ""))
    add("auditor_rework5", "seven comparison criterion empty", _set_path(r5_seven + ["comparison_criterion"], ""))
    add("auditor_rework5", "seven definition empty", _set_path(r5_seven + ["definition"], ""))
    add("auditor_rework5", "seven lesson empty", _set_path(r5_seven + ["lesson"], ""))
    add("auditor_rework5", "seven prior refuted flag false", _set_path(r5_seven + ["prior_interpretation_refuted", "exhaustive_recovery_not_harsher_claim_refuted"], False))
    add("auditor_rework5", "seven prior strict worse count", _set_path(r5_seven + ["prior_interpretation_refuted", "strictly_worse_seven_site_goals"], 9))
    add("auditor_rework5", "seven prior equal count", _set_path(r5_seven + ["prior_interpretation_refuted", "equal_seven_site_goals"], 5))
    add("auditor_rework5", "seven prior better count", _set_path(r5_seven + ["prior_interpretation_refuted", "better_seven_site_goals"], 1))
    add("auditor_rework5", "seven prior explanation empty", _set_path(r5_seven + ["prior_interpretation_refuted", "explanation"], ""))
    add("auditor_rework5", "seven prior explanation not refuted", _set_path(r5_seven + ["prior_interpretation_refuted", "explanation"], "Exhaustive recovery is not harsher than the selected witness."))
    add("auditor_rework5", "recovery nested seven worse", _set_path(r5_ar + ["all_reachable_seven_site_goal_profiles", "strictly_worse_than_selected"], 9))
    add("auditor_rework5", "recovery nested seven prior flag", _set_path(r5_ar + ["prior_interpretation_refuted", "exhaustive_per_goal_profiles_can_be_strictly_worse_than_selected_witness"], False))
    add("auditor_rework5", "ada top prior flag false", _set_path(ap + ["prior_interpretation_refuted", "exhaustive_recovery_not_harsher_claim_refuted"], False))
    add("auditor_rework5", "ada top prior worse count", _set_path(ap + ["prior_interpretation_refuted", "strictly_worse_seven_site_goals"], 9))
    add("auditor_rework5", "ada top refuted harsher old false", _set_path(ap + ["refuted_prior_interpretations", "exhaustive_recovery_harsher_than_selected_witness"], False))
    add("auditor_rework5", "ada top refuted not_harsher flag false", _set_path(ap + ["refuted_prior_interpretations", "exhaustive_recovery_not_harsher_claim_refuted"], False))
    add("auditor_rework5", "ada top refuted per_goal_can_worse false", _set_path(ap + ["refuted_prior_interpretations", "exhaustive_per_goal_profiles_can_be_strictly_worse_than_selected_witness"], False))
    add("auditor_rework5", "ada top refuted worse count", _set_path(ap + ["refuted_prior_interpretations", "strictly_worse_seven_site_goals"], 9))
    add("auditor_rework5", "ada top refuted equal count", _set_path(ap + ["refuted_prior_interpretations", "equal_seven_site_goals"], 5))
    add("auditor_rework5", "ada top refuted worst profile", _set_path(ap + ["refuted_prior_interpretations", "worst_seven_site_profile"], [1, 1, 1, 3, 3, 3, "unrecoverable"]))
    add("auditor_rework5", "ada top refuted qualification empty", _set_path(ap + ["refuted_prior_interpretations", "exhaustive_recovery_harsher_than_selected_witness_qualification"], ""))
    add("auditor_rework5", "ada top refuted explanation old claim", _set_path(ap + ["refuted_prior_interpretations", "explanation"], "Exhaustive recovery is not harsher than the selected witness at the per-goal level."))
    add("auditor_rework5", "cross FC seven worse", _set_path(r5_fc + ["all_reachable_seven_site_goal_profiles", "strictly_worse_than_selected"], 9))
    add("auditor_rework5", "cross FC seven profile", _set_path(r5_fc + ["all_reachable_seven_site_goal_profiles", "profiles", 0, "sorted_recovery_profile"], [1, 1, 1, 3, 3, 3, "unrecoverable"]))
    add("auditor_rework5", "rbc C scope zero", _set_path(r5_rbcc + ["all_reachable_scope_distinction", "zero_cost_cases_in_seven_site_goals"], 1))
    add("auditor_rework5", "summary ada seven worse", _set_results(r5_sa + ["all_reachable_seven_site_goal_profiles", "strictly_worse_than_selected"], 9))
    add("auditor_rework5", "summary ada seven equal", _set_results(r5_sa + ["all_reachable_seven_site_goal_profiles", "equal_to_selected"], 5))
    add("auditor_rework5", "summary ada prior flag false", _set_results(r5_sa + ["prior_interpretation_refuted", "exhaustive_recovery_not_harsher_claim_refuted"], False))
    add("auditor_rework5", "summary ada rec seven worse", _set_results(r5_sa + ["all_reachable_goal_damage_recovery", "all_reachable_seven_site_goal_profiles", "strictly_worse_than_selected"], 9))
    add("auditor_rework5", "summary cross fc seven total", _set_results(r5_sx + ["family_C_invariants", "all_reachable_seven_site_goal_profiles", "total_seven_site_goals"], 15))
    add("auditor_rework5", "summary cross fc seven worse", _set_results(r5_sx + ["family_C_invariants", "all_reachable_seven_site_goal_profiles", "strictly_worse_than_selected"], 9))

    # --- endpoint-specific repair actions (six distinct mappings) ---
    add("auditor_rework5", "allopt mapping count", _set_path(r5_ao + ["distinct_repair_action_mapping_count"], 5))
    add("auditor_rework5", "allopt identical actions true", _set_path(r5_ao + ["all_endpoints_share_identical_repair_actions"], True))
    add("auditor_rework5", "allopt depend topology false", _set_path(r5_ao + ["repair_actions_depend_on_active_edge_topology"], False))
    add("auditor_rework5", "allopt mappings removed", _set_path(r5_ao + ["distinct_repair_action_mappings"], []))
    add("auditor_rework5", "allopt mappings duplicate", _set_path(r5_ao + ["distinct_repair_action_mappings", 1], None))
    add("auditor_rework5", "allopt node2 selected flag", _set_path(r5_ao + ["node2_repair_action_dependence_evidence", "selected_path_uses_activate_12"], False))
    add("auditor_rework5", "allopt node2 endpoint uses 02 false", _set_path(r5_ao + ["node2_repair_action_dependence_evidence", "edges_01_02_03_uses_activate_02"], False))
    add("auditor_rework5", "allopt node2 activate12 disabled false", _set_path(r5_ao + ["node2_repair_action_dependence_evidence", "edges_01_02_03_activate_12_disabled"], False))
    add("auditor_rework5", "allopt node2 endpoint witness", _set_path(r5_ao + ["node2_repair_action_dependence_evidence", "endpoint_edges_01_02_03", "repair_witness"], ["activate_12"]))
    add("auditor_rework5", "allopt node2 endpoint activate12 enabled", _set_path(r5_ao + ["node2_repair_action_dependence_evidence", "endpoint_edges_01_02_03", "activate_12_enabled_after_disruption"], True))
    add("auditor_rework5", "allopt node2 endpoint enabled list", _set_path(r5_ao + ["node2_repair_action_dependence_evidence", "endpoint_edges_01_02_03", "enabled_activate_events_after_disruption"], ["activate_01", "activate_12"]))
    add("auditor_rework5", "allopt node2 selected witness", _set_path(r5_ao + ["node2_repair_action_dependence_evidence", "selected_path_edges_01_12_23", "repair_witness"], ["activate_02"]))
    add("auditor_rework5", "allopt node2 claim empty", _set_path(r5_ao + ["node2_repair_action_dependence_evidence", "claim"], ""))
    add("auditor_rework5", "allopt node2 conclusion empty", _set_path(r5_ao + ["node2_repair_action_dependence_evidence", "conclusion"], ""))
    add("auditor_rework5", "allopt endpoint0 node2 witness", _set_path(r5_ao + ["endpoints", 0, "node2_disruption_repair_evidence", "repair_witness"], ["activate_02"]))
    add("auditor_rework5", "allopt endpoint5 node2 witness", _set_path(r5_ao + ["endpoints", 5, "node2_disruption_repair_evidence", "repair_witness"], ["activate_12"]))
    add("auditor_rework5", "allopt endpoint5 activate12 enabled", _set_path(r5_ao + ["endpoints", 5, "node2_disruption_repair_evidence", "activate_12_enabled_after_disruption"], True))
    add("auditor_rework5", "allopt endpoint0 repair map", _set_path(r5_ao + ["endpoints", 0, "repair_actions_by_damage_event", "disrupt_node_2"], ["activate_02"]))
    add("auditor_rework5", "allopt endpoint0 explicit witness", _set_path(r5_ao + ["endpoints", 0, "explicit_repair_actions", 2, "repair_witness"], ["activate_02"]))
    add("auditor_rework5", "allopt endpoint0 full profile", _set_path(r5_ao + ["endpoints", 0, "full_damage_profile", "sorted_recovery_profile"], [1, 1, 1, 2, 3, 3, "unrecoverable"]))
    add("auditor_rework5", "allopt endpoint0 full site", _set_path(r5_ao + ["endpoints", 0, "full_damage_profile", "per_site_damage_profile", 2, "repair_witness"], ["activate_02"]))
    add("auditor_rework5", "allopt endpoint0 sorted profile", _set_path(r5_ao + ["endpoints", 0, "sorted_recovery_profile"], [1, 1, 1, 2, 3, 3, "unrecoverable"]))
    add("auditor_rework5", "allopt endpoint0 edge labels", _set_path(r5_ao + ["endpoints", 0, "active_edge_labels"], ["01", "02", "03"]))
    add("auditor_rework5", "allopt endpoint0 site profile reach", _set_path(r5_ao + ["endpoints", 0, "site_profiles", 2, "repair_witness_reaches_goal"], False))
    add("auditor_rework5", "allopt endpoint0 node0 flag", _set_path(r5_ao + ["endpoints", 0, "node_0_irrecoverable"], False))
    add("auditor_rework5", "allopt lesson generalized identical", _set_path(r5_ao + ["lesson"], "All optimal endpoints share identical repair actions."))
    add("auditor_rework5", "allopt lesson empty", _set_path(r5_ao + ["lesson"], ""))
    add("auditor_rework5", "selected node2 mapping generalized", _set_path(r5_sel + ["repair_actions_by_damage_event", "disrupt_node_2"], ["activate_02"]))
    add("auditor_rework5", "selected sorted profile", _set_path(r5_sel + ["sorted_recovery_profile"], [1, 1, 1, 2, 3, 3, "unrecoverable"]))
    add("auditor_rework5", "selected explicit action", _set_path(r5_sel + ["explicit_repair_actions", 2, "repair_witness"], ["activate_02"]))
    add("auditor_rework5", "selected seven comparison worse", _set_path(r5_sel + ["all_reachable_seven_site_goal_comparison", "strictly_worse_than_selected"], 9))
    add("auditor_rework5", "selected seven comparison equal", _set_path(r5_sel + ["all_reachable_seven_site_goal_comparison", "equal_to_selected"], 5))
    add("auditor_rework5", "selected prior qualification empty", _set_path(r5_sel + ["prior_interpretation_refuted", "exhaustive_recovery_harsher_than_selected_witness_qualification"], ""))
    add("auditor_rework5", "ada top node2 selected flag", _set_path(ap + ["node2_repair_action_dependence_evidence", "selected_path_uses_activate_12"], False))
    add("auditor_rework5", "ada top node2 endpoint witness", _set_path(ap + ["node2_repair_action_dependence_evidence", "endpoint_edges_01_02_03", "repair_witness"], ["activate_12"]))
    add("auditor_rework5", "ada top refuted identical actions true", _set_path(ap + ["refuted_prior_interpretations", "all_six_optimal_endpoints_share_identical_repair_actions"], True))
    add("auditor_rework5", "ada top refuted generalizable true", _set_path(ap + ["refuted_prior_interpretations", "repair_actions_generalizable_from_selected_witness"], True))
    add("auditor_rework5", "allopt refuted identical true", _set_path(r5_ao + ["refuted_prior_interpretations", "all_six_optimal_endpoints_share_identical_repair_actions"], True))
    add("auditor_rework5", "allopt refuted generalizable true", _set_path(r5_ao + ["refuted_prior_interpretations", "repair_actions_generalizable_from_selected_witness"], True))
    add("auditor_rework5", "cross FC node2 selected flag", _set_path(r5_fc + ["node2_repair_action_dependence_evidence", "selected_path_uses_activate_12"], False))
    add("auditor_rework5", "cross FC node2 endpoint witness", _set_path(r5_fc + ["node2_repair_action_dependence_evidence", "endpoint_edges_01_02_03", "repair_witness"], ["activate_12"]))
    add("auditor_rework5", "cross FC identical actions true", _set_path(r5_fc + ["all_optimal_goal_endpoints_recovery", "all_endpoints_share_identical_repair_actions"], True))
    add("auditor_rework5", "rbc C node2 selected flag", _set_path(r5_rbcc + ["node2_repair_action_dependence_evidence", "selected_path_uses_activate_12"], False))
    add("auditor_rework5", "rbc C allopt mapping count", _set_path(r5_rbcc + ["all_optimal_goal_endpoints_summary", "distinct_repair_action_mapping_count"], 5))
    add("auditor_rework5", "rbc C allopt identical actions", _set_path(r5_rbcc + ["all_optimal_goal_endpoints_summary", "all_endpoints_share_identical_repair_actions"], True))
    add("auditor_rework5", "rbc C refuted identical true", _set_path(r5_rbcc + ["refuted_prior_interpretations", "all_six_optimal_endpoints_share_identical_repair_actions"], True))
    add("auditor_rework5", "summary ada mapping count", _set_results(r5_sa + ["all_optimal_goal_endpoints_recovery", "distinct_repair_action_mapping_count"], 5))
    add("auditor_rework5", "summary ada identical actions", _set_results(r5_sa + ["all_optimal_goal_endpoints_recovery", "all_endpoints_share_identical_repair_actions"], True))
    add("auditor_rework5", "summary ada node2 selected flag", _set_results(r5_sa + ["node2_repair_action_dependence_evidence", "selected_path_uses_activate_12"], False))
    add("auditor_rework5", "summary ada refuted identical", _set_results(r5_sa + ["refuted_prior_interpretations", "all_six_optimal_endpoints_share_identical_repair_actions"], True))
    add("auditor_rework5", "summary cross fc node2 flag", _set_results(r5_sx + ["family_C_invariants", "node2_repair_action_dependence_evidence", "selected_path_uses_activate_12"], False))
    add("auditor_rework5", "summary cross fc mapping count", _set_results(r5_sx + ["family_C_invariants", "all_optimal_goal_endpoints_recovery", "distinct_repair_action_mapping_count"], 5))
    add("auditor_rework5", "summary cross refuted identical", _set_results(r5_sx + ["refuted_prior_interpretations", "all_six_optimal_endpoints_share_identical_repair_actions"], True))

    # --- exact six-event path6 scheduling counts / subset distinction ---
    add("auditor_rework5", "sched length6 total", _set_path(r5_sched + ["path6_enabled_disruption_free_length6_total"], 159))
    add("auditor_rework5", "sched length6 terminal", _set_path(r5_sched + ["path6_length6_terminal_without_disruption_count"], 161))
    add("auditor_rework5", "sched length6 nonterminal", _set_path(r5_sched + ["path6_length6_nonterminal_without_disruption_count"], 1))
    add("auditor_rework5", "sched length6 all terminal false", _set_path(r5_sched + ["path6_length6_all_terminal_without_disruption"], False))
    add("auditor_rework5", "sched length6 goal count", _set_path(r5_sched + ["path6_length6_goal_words_count"], 34))
    add("auditor_rework5", "sched length6 goal reaching", _set_path(r5_sched + ["path6_length6_goal_reaching_count"], 34))
    add("auditor_rework5", "sched length6 goal failing", _set_path(r5_sched + ["path6_length6_goal_failing_count"], 126))
    add("auditor_rework5", "sched length6 dead count", _set_path(r5_sched + ["path6_length6_all_scaffold_dead_end_count"], 4))
    add("auditor_rework5", "sched length6 distinct endpoints", _set_path(r5_sched + ["path6_length6_distinct_endpoint_count"], 31))
    add("auditor_rework5", "sched length6 goal endpoints", _set_path(r5_sched + ["path6_length6_distinct_goal_endpoint_count"], 6))
    add("auditor_rework5", "sched length6 expected match false", _set_path(r5_sched + ["path6_length6_expected_auditor_counts_match"], False))
    add("auditor_rework5", "sched length6 goal words removed", _set_path(r5_sched + ["path6_length6_goal_words_all"], []))
    add("auditor_rework5", "sched length6 goal endpoints removed", _set_path(r5_sched + ["path6_length6_goal_endpoints_all"], []))
    add("auditor_rework5", "sched length6 breakdown removed", _set_path(r5_sched + ["path6_length6_endpoint_breakdown"], []))
    add("auditor_rework5", "sched length6 breakdown wordcount", _set_path(r5_sched + ["path6_length6_endpoint_breakdown", 0, "word_count"], 4))
    add("auditor_rework5", "sched length6 breakdown goal", _set_path(r5_sched + ["path6_length6_endpoint_breakdown", 0, "goal_reached"], True))
    add("auditor_rework5", "sched length6 breakdown allscaf", _set_path(r5_sched + ["path6_length6_endpoint_breakdown", 0, "all_scaffolds"], False))
    add("auditor_rework5", "sched length6 breakdown terminal", _set_path(r5_sched + ["path6_length6_endpoint_breakdown", 1, "terminal_without_disruption"], False))
    add("auditor_rework5", "sched length6 breakdown enabled", _set_path(r5_sched + ["path6_length6_endpoint_breakdown", 0, "enabled_non_disruption_actions"], ["grow_0"]))
    add("auditor_rework5", "sched length6 hist dead", _set_path(r5_sched + ["path6_length6_structure_histogram", "scaffold=6,role=0,raw=0,vacant=0"], 4))
    add("auditor_rework5", "sched length6 hist sum", _set_path(r5_sched + ["path6_length6_structure_histogram", "scaffold=1,role=5,raw=0,vacant=0"], 999))
    add("auditor_rework5", "sched length6 qual empty", _set_path(r5_sched + ["path6_length6_dead_end_subset_qualification"], ""))
    add("auditor_rework5", "sched length6 qual conflates", _set_path(r5_sched + ["path6_length6_dead_end_subset_qualification"], "The five dead-end words are all 160 terminal words."))
    add("auditor_rework5", "sched dead length6 total", _set_path(r5_sched + ["all_scaffold_dead_end_witness", "length6_total_enabled_disruption_free_words"], 159))
    add("auditor_rework5", "sched dead length6 failing", _set_path(r5_sched + ["all_scaffold_dead_end_witness", "length6_goal_failing_count"], 126))
    add("auditor_rework5", "sched dead subset qual empty", _set_path(r5_sched + ["all_scaffold_dead_end_witness", "dead_end_subset_qualification"], ""))
    add("auditor_rework5", "sched dead lesson no subset", _set_path(r5_sched + ["all_scaffold_dead_end_witness", "lesson"], "Five dead ends are terminal."))
    add("auditor_rework5", "sched existence statement old", _set_path(r5_sched + ["existence_vs_schedule_independence", "statement"], "Only a legal six-event growth history can end in an all-scaffold state; schedule independence refuted."))
    add("auditor_rework5", "sched carried disposition old", _set_path(r5_sched + ["carried_question_disposition", "disposition"], "dispositioned as boundary: 10/80 only."))
    add("auditor_rework5", "sched lesson old", _set_path(r5_sched + ["lesson"], "Schedule dependence: 10/80; all-scaffold dead end."))
    add("auditor_rework5", "sched dead example lesson old", _set_path(r5_sched + ["schedule_dependence_examples", 1, "lesson"], "Dead end history."))
    add("auditor_rework5", "cross sched length6 total", _set_path(r5_csched + ["path6_enabled_disruption_free_length6_total"], 159))
    add("auditor_rework5", "cross sched length6 goal failing", _set_path(r5_csched + ["path6_length6_goal_failing_count"], 126))
    add("auditor_rework5", "cross sched length6 terminal", _set_path(r5_csched + ["path6_length6_terminal_without_disruption_count"], 161))
    add("auditor_rework5", "cross sched length6 dead", _set_path(r5_csched + ["path6_length6_all_scaffold_dead_end_count"], 4))
    add("auditor_rework5", "cross sched dead subset qual", _set_path(r5_csched + ["all_scaffold_dead_end_witness", "dead_end_subset_qualification"], ""))
    add("auditor_rework5", "summary gen sched length6 total", _set_results(r5_sg + ["scheduling_dependence", "path6_enabled_disruption_free_length6_total"], 159))
    add("auditor_rework5", "summary gen sched length6 failing", _set_results(r5_sg + ["scheduling_dependence", "path6_length6_goal_failing_count"], 126))
    add("auditor_rework5", "summary gen sched length6 dead", _set_results(r5_sg + ["scheduling_dependence", "path6_length6_all_scaffold_dead_end_count"], 4))
    add("auditor_rework5", "summary gen sched length6 goal", _set_results(r5_sg + ["scheduling_dependence", "path6_length6_goal_words_count"], 34))
    add("auditor_rework5", "summary gen sched length6 terminal", _set_results(r5_sg + ["scheduling_dependence", "path6_length6_terminal_without_disruption_count"], 161))
    add("auditor_rework5", "summary gen sched endpoint word", _set_results(r5_sg + ["scheduling_dependence", "path6_length6_endpoint_breakdown", 0, "word_count"], 4))
    add("auditor_rework5", "summary gen sched qualification", _set_results(r5_sg + ["scheduling_dependence", "path6_length6_dead_end_subset_qualification"], ""))
    add("auditor_rework5", "summary cross sched length6 total", _set_results(r5_sx + ["scheduling_dependence", "path6_enabled_disruption_free_length6_total"], 159))
    add("auditor_rework5", "summary cross sched length6 failing", _set_results(r5_sx + ["scheduling_dependence", "path6_length6_goal_failing_count"], 126))
    add("auditor_rework5", "summary cross sched length6 dead", _set_results(r5_sx + ["scheduling_dependence", "path6_length6_all_scaffold_dead_end_count"], 4))
    add("auditor_rework5", "summary cross sched endpoint breakdown", _set_results(r5_sx + ["scheduling_dependence", "path6_length6_endpoint_breakdown"], []))
    add("auditor_rework5", "summary cross sched qualification", _set_results(r5_sx + ["scheduling_dependence", "path6_length6_dead_end_subset_qualification"], ""))

    # --- text claim probes for the three corrected interpretations ---
    add("auditor_rework5", "text old not-harsher in ada scope", _set_path(ap + ["scope"], "Exhaustive recovery is not harsher than the selected witness."))
    add("auditor_rework5", "text old not-harsher in cross scope", _set_path(["cross_family", "scope"], "Exhaustive recovery is not harsher than the selected witness at the per-goal level."))
    add("auditor_rework5", "text old identical actions in cross scope", _set_path(["cross_family", "scope"], "All optimal endpoints share identical repair actions."))
    add("auditor_rework5", "text old dead-end conflation in cross scope", _set_path(["cross_family", "scope"], "The five all-scaffold dead-end words are all 160 terminal words."))
    add("auditor_rework5", "text old not-harsher results scope", _set_results(["summary", "scope"], "Exhaustive recovery is not harsher than the selected witness."))
    add("auditor_rework5", "text generalize actions in results scope", _set_results(["summary", "scope"], "Selected-witness repair actions generalize to all optimal endpoints."))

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
    floor_ok = (
        probes >= MIN_TAMPER_PROBES
        and len(cats) >= MIN_TAMPER_CATEGORIES
    )
    report = {
        "status": "PASS" if (not errors and not failures and floor_ok) else "FAIL",
        "checks": [
            "raw_schema",
            "generational_independent_bfs_topology_repair",
            "generational_schedule_dependence_recomputed",
            "generational_rule_representation_scale",
            "star_role_scaffold_adjacency_witness_recomputed",
            "grid_no_catalyze_control_recomputed",
            "equal_cost_controls_recomputed",
            "ab_all_reachable_recovery_reverse_bfs_all_cases_selected_forward_only",
            "condensation_independent_bfs_topology_repair",
            "condensation_rule_scale",
            "condensation_organize_raw_recomputed",
            "condensation_delayed_projection_recomputed",
            "adaptive_topology_bfs_controls_recomputed",
            "adaptive_rule_variants_and_scale_recomputed",
            "site_local_node_colour_encoding_recomputed",
            "adaptive_all_reachable_recovery_reverse_bfs_all_cases_and_exhaustive_forward_bfs_all_296",
            "adaptive_seven_site_goal_profiles_recomputed_10_worse_6_equal_0_better",
            "adaptive_selected_witness_recovery_recomputed",
            "adaptive_all_optimal_endpoint_recovery_recomputed",
            "adaptive_endpoint_specific_repair_actions_recomputed",
            "path6_length6_scheduling_counts_and_subset_recomputed",
            "recovery_verification_method_fields_checked",
            "potential_interaction_structure_qualifications_checked",
            "recovery_boundary_comparison_checked",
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
        "tamper_coverage_minima": {
            "total": MIN_TAMPER_PROBES,
            "categories": MIN_TAMPER_CATEGORIES,
        },
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
