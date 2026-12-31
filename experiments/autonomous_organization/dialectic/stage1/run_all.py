"""Run the Autonomous Organization Dialectic Stage-1 studies and write data.

Aggregates ``build_study()`` from the four Stage-1 modules into one raw
artifact with schema ``autonomous_dialectic_stage1_v1`` and writes a concise
results artifact with schema ``autonomous_dialectic_stage1_results_v1`` plus the
SHA-256 of the raw file.

All four module studies are called directly with no monkeypatching or
compatibility aliases: generational_organization, resource_condensation,
adaptive_topology_organization and cross_family.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any, Dict

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]            # experiments/autonomous_organization
ROOT = HERE.parents[3]            # repository root
for _p in (str(HERE), str(BASE), str(ROOT)):
    if _p not in sys.path:
        sys.path.append(_p)

import generational_organization  # noqa: E402
import resource_condensation  # noqa: E402
import adaptive_topology_organization  # noqa: E402
import cross_family  # noqa: E402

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


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _ec_compact(row: Dict[str, Any]) -> Dict[str, Any]:
    ec = row["equal_cost_control"]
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
        "retained_goal_success_at_matched_budget": ec["goal_success_at_matched_budget"]["retained"],
        "removed_goal_success_at_matched_budget": ec["goal_success_at_matched_budget"]["removed"],
        "noop_total_min": ec["noop_total_min"],
        "noop_equals_removed_total": ec["noop_equals_removed_total"],
    }


def _recovery_compact(recovery: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "reachable_states_from_initial": recovery["reachable_states_from_initial"],
        "reachable_goal_states": recovery["reachable_goal_states"],
        "total_cases": recovery["total_cases"],
        "cost0_cases": recovery.get(
            "cost0_cases",
            recovery["total_cases"]
            - recovery["cost1_cases"]
            - recovery["more_than_1_cases"]
            - recovery["unrecoverable_cases"],
        ),
        "cost1_cases": recovery["cost1_cases"],
        "more_than_1_cases": recovery["more_than_1_cases"],
        "unrecoverable_cases": recovery["unrecoverable_cases"],
        "max_repair_cost": recovery["max_repair_cost"],
        "all_recover_in_1": recovery["all_recover_in_1"],
        "verification_method": recovery.get("verification_method"),
    }


def _adaptive_recovery_compact(recovery: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "definition": recovery["definition"],
        "reachable_states_from_initial": recovery["reachable_states_from_initial"],
        "full_state_space_size": recovery["full_state_space_size"],
        "reachable_goal_states": recovery["reachable_goal_states"],
        "full_state_space_goal_states": recovery["full_state_space_goal_states"],
        "total_cases": recovery["total_cases"],
        "cost0_cases": recovery["cost0_cases"],
        "cost1_cases": recovery["cost1_cases"],
        "cost2_cases": recovery["cost2_cases"],
        "cost3_cases": recovery["cost3_cases"],
        "cost_histogram": recovery["cost_histogram"],
        "recoverable_cases": recovery["recoverable_cases"],
        "more_than_1_cases": recovery["more_than_1_cases"],
        "unrecoverable_cases": recovery["unrecoverable_cases"],
        "irrecoverable_node_0_disruptions": recovery[
            "irrecoverable_node_0_disruptions"
        ],
        "irrecoverable_by_site": recovery["irrecoverable_by_site"],
        "all_unrecoverable_are_node_0_disruptions": recovery[
            "all_unrecoverable_are_node_0_disruptions"
        ],
        "max_repair_cost": recovery["max_repair_cost"],
        "all_recover_in_1": recovery["all_recover_in_1"],
        "cost_counts_by_site": recovery["cost_counts_by_site"],
        "goal_edge_count_distribution": recovery["goal_edge_count_distribution"],
        "combinatorial_cross_check": recovery["combinatorial_cross_check"],
        "node0_irrecoverability_exhaustive_check_passed": recovery[
            "node0_irrecoverability_exhaustive_check_passed"
        ],
        "forward_bfs_independent_check": recovery["forward_bfs_independent_check"],
        "verification_method": recovery.get("verification_method"),
        "example_gt1_witnesses": recovery["example_gt1_witnesses"],
        "irrecoverable_examples": recovery["irrecoverable_examples"][:1],
        "all_reachable_seven_site_goal_profiles": recovery.get(
            "all_reachable_seven_site_goal_profiles"
        ),
        "prior_interpretation_refuted": recovery.get(
            "prior_interpretation_refuted"
        ),
        "lesson": recovery["lesson"],
    }


def _sched_summary(sched: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "study": sched["study"],
        "path6_initial_state": sched["path6_initial_state"],
        "path6_enabled_disruption_free_length5_total": sched[
            "path6_enabled_disruption_free_length5_total"
        ],
        "path6_goal_words_count": sched["path6_goal_words_count"],
        "path6_auditor_counts_match": sched["path6_auditor_counts_match"],
        "path6_goal_words_all": sched["path6_goal_words_all"],
        "path6_goal_endpoints_all": sched["path6_goal_endpoints_all"],
        "path6_enabled_disruption_free_length6_total": sched[
            "path6_enabled_disruption_free_length6_total"
        ],
        "path6_length6_terminal_without_disruption_count": sched[
            "path6_length6_terminal_without_disruption_count"
        ],
        "path6_length6_all_terminal_without_disruption": sched[
            "path6_length6_all_terminal_without_disruption"
        ],
        "path6_length6_goal_words_count": sched[
            "path6_length6_goal_words_count"
        ],
        "path6_length6_goal_failing_count": sched[
            "path6_length6_goal_failing_count"
        ],
        "path6_length6_all_scaffold_dead_end_count": sched[
            "path6_length6_all_scaffold_dead_end_count"
        ],
        "path6_length6_distinct_endpoint_count": sched[
            "path6_length6_distinct_endpoint_count"
        ],
        "path6_length6_distinct_goal_endpoint_count": sched[
            "path6_length6_distinct_goal_endpoint_count"
        ],
        "path6_length6_endpoint_breakdown": sched[
            "path6_length6_endpoint_breakdown"
        ],
        "path6_length6_structure_histogram": sched[
            "path6_length6_structure_histogram"
        ],
        "path6_length6_goal_words_all": sched["path6_length6_goal_words_all"],
        "path6_length6_goal_endpoints_all": sched[
            "path6_length6_goal_endpoints_all"
        ],
        "path6_length6_expected_auditor_counts_match": sched[
            "path6_length6_expected_auditor_counts_match"
        ],
        "path6_length6_dead_end_subset_qualification": sched[
            "path6_length6_dead_end_subset_qualification"
        ],
        "per_topology_counts": {
            graph: {
                "total_enabled_disruption_free_words": row[
                    "total_enabled_disruption_free_words"
                ],
                "goal_word_count": row["goal_word_count"],
                "distinct_goal_endpoint_count": row["distinct_goal_endpoint_count"],
                "goal_word_fraction": row["goal_word_fraction"],
            }
            for graph, row in sched["per_topology"].items()
        },
        "schedule_dependence_examples": sched["schedule_dependence_examples"],
        "all_scaffold_dead_end_witness": sched["all_scaffold_dead_end_witness"],
        "existence_vs_schedule_independence": sched[
            "existence_vs_schedule_independence"
        ],
        "carried_question_disposition": sched["carried_question_disposition"],
        "lesson": sched["lesson"],
    }


def _all_optimal_summary(all_optimal: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "optimal_word_length": all_optimal["optimal_word_length"],
        "total_optimal_words": all_optimal["total_optimal_words"],
        "total_optimal_endpoints": all_optimal["total_optimal_endpoints"],
        "distinct_optimal_endpoint_states": all_optimal[
            "distinct_optimal_endpoint_states"
        ],
        "endpoint_profiles_same": all_optimal["endpoint_profiles_same"],
        "profile_counts_identical_across_endpoints": all_optimal[
            "profile_counts_identical_across_endpoints"
        ],
        "profile_deviations": all_optimal["profile_deviations"],
        "distinct_profile_signatures": all_optimal["distinct_profile_signatures"],
        "profile_histogram": all_optimal["profile_histogram"],
        "all_endpoints_have_3_cost1_3_cost3_1_irrecoverable": all_optimal[
            "all_endpoints_have_3_cost1_3_cost3_1_irrecoverable"
        ],
        "all_endpoints_share_identical_repair_actions": all_optimal[
            "all_endpoints_share_identical_repair_actions"
        ],
        "repair_actions_depend_on_active_edge_topology": all_optimal[
            "repair_actions_depend_on_active_edge_topology"
        ],
        "distinct_repair_action_mapping_count": all_optimal[
            "distinct_repair_action_mapping_count"
        ],
        "active_edge_sets_across_endpoints": all_optimal[
            "active_edge_sets_across_endpoints"
        ],
        "node2_repair_action_dependence_evidence": all_optimal[
            "node2_repair_action_dependence_evidence"
        ],
        "all_reachable_seven_site_goal_profiles_summary": all_optimal[
            "all_reachable_seven_site_goal_profiles_summary"
        ],
        "selected_witness_endpoint_in_optimal_endpoints": all_optimal[
            "selected_witness_endpoint_in_optimal_endpoints"
        ],
        "selected_witness_endpoint_index": all_optimal[
            "selected_witness_endpoint_index"
        ],
        "endpoints": [
            {
                "endpoint_index": ep["endpoint_index"],
                "endpoint_state": ep["endpoint_state"],
                "active_edge_labels": ep["active_edge_labels"],
                "active_edge_set": ep["active_edge_set"],
                "active_structure_site_count": ep["active_structure_site_count"],
                "optimal_word_count": ep["optimal_word_count"],
                "profile_signature": ep["profile_signature"],
                "sorted_recovery_profile": ep["sorted_recovery_profile"],
                "cost_histogram": ep["cost_histogram"],
                "cost1_cases": ep["cost1_cases"],
                "cost3_cases": ep["cost3_cases"],
                "unrecoverable_cases": ep["unrecoverable_cases"],
                "cost1_site_labels": ep["cost1_site_labels"],
                "cost3_site_labels": ep["cost3_site_labels"],
                "irrecoverable_site_labels": ep["irrecoverable_site_labels"],
                "node_0_irrecoverable": ep["node_0_irrecoverable"],
                "max_repair_cost": ep["max_repair_cost"],
                "repair_actions_by_damage_event": ep[
                    "repair_actions_by_damage_event"
                ],
                "explicit_repair_actions": ep["explicit_repair_actions"],
                "node2_disruption_repair_evidence": ep[
                    "node2_disruption_repair_evidence"
                ],
            }
            for ep in all_optimal["endpoints"]
        ],
        "refuted_prior_interpretations": all_optimal[
            "refuted_prior_interpretations"
        ],
        "lesson": all_optimal["lesson"],
    }


def _gen_summary(study: Dict[str, Any]) -> Dict[str, Any]:
    by_graph: Dict[str, Any] = {}
    for graph in GRAPHS:
        row = study["by_graph"][graph]
        opt = row["intact"]["optimal"]
        ce = row["causal_enablement"]
        by_graph[graph] = {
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
            "all_reachable_goal_damage_recovery": _recovery_compact(
                row["all_reachable_goal_damage_recovery"]
            ),
            "matched_budget_goal_reached": row["removed"]["at_matched_budget"]["goal_reached"],
            "equal_cost_control": _ec_compact(row),
        }
    rule_variants = {
        label: {"goal_reachable": v["goal_reachable"], "min_events": v["min_events"]}
        for label, v in study["rule_variants_path6"].items()
    }
    rep = study["representation_variant"]
    scale = study["scale"]
    return {
        "goal": study["goal"],
        "by_graph": by_graph,
        "star_role_scaffold_adjacency_witness": study["star_role_scaffold_adjacency_witness"],
        "intact_no_catalyze_grid": study["intact_no_catalyze_grid"],
        "rule_variants": rule_variants,
        "representation_invariant": rep["representation_invariant"],
        "representation_canonical_min_events": rep["canonical_min_events"],
        "representation_symbolic_min_events": rep["symbolic_min_events"],
        "representation_witnesses_equal": rep["witnesses_equal"],
        "scale": {
            "principle": scale["principle"],
            "min_events_formula": scale["min_events_formula"],
            "capacity_formula": scale["capacity_formula"],
            "checks_total": scale["checks_total"],
            "all_schedules_optimal": scale["all_schedules_optimal"],
            "exact_n6_L4_min_events": scale["exact_n6_L4_check"]["min_events"],
            "exact_n6_L4_matches": scale["exact_n6_L4_check"]["matches"],
            "exact_n6_L6_min_events": scale["exact_n6_L6_check"]["min_events"],
            "exact_n6_L6_matches": scale["exact_n6_L6_check"]["matches"],
        },
        "scheduling_dependence": _sched_summary(study["scheduling_dependence"]),
        "counterexample_names": [c["name"] for c in study["counterexamples"]],
    }


def _con_summary(study: Dict[str, Any]) -> Dict[str, Any]:
    by_graph: Dict[str, Any] = {}
    for graph in GRAPHS:
        row = study["by_graph"][graph]
        opt = row["intact"]["optimal"]
        ce = row["causal_enablement"]
        by_graph[graph] = {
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
            "all_reachable_goal_damage_recovery": _recovery_compact(
                row["all_reachable_goal_damage_recovery"]
            ),
            "matched_budget_goal_reached": row["removed"]["at_matched_budget"]["goal_reached"],
            "equal_cost_control": _ec_compact(row),
        }
    rule_variants = {
        label: {"goal_reachable": v["goal_reachable"], "min_events": v["min_events"]}
        for label, v in study["rule_variants_path6"].items()
    }
    scale = study["scale"]
    return {
        "rule_summary": study["rule_summary"],
        "organize_allowed_old_states": study["organize_allowed_old_states"],
        "mechanism_classification": "cost_model_boundary_delayed_projection",
        "independent_organizational_mechanism": False,
        "by_graph": by_graph,
        "rule_variants": rule_variants,
        "scale": {
            "checks_total": scale["checks_total"],
            "all_schedules_optimal": scale["all_schedules_optimal"],
            "exact_n6_all_match": scale["exact_n6_all_match"],
        },
        "counterexample_names": [c["name"] for c in study["counterexamples"]],
    }


def _ada_summary(study: Dict[str, Any]) -> Dict[str, Any]:
    ec = study["equal_cost_control"]
    ca = study["causal_accessibility"]
    scale = study["scale"]
    encoding = study["site_local_node_colour_encoding"]
    return {
        "rule_summary": study["rule_summary"],
        "goal": study["goal"],
        "n": study["n"],
        "site_layout": study["site_layout"],
        "intact_min_events": study["intact"]["optimal"]["min_events"],
        "intact_witness": study["intact"]["optimal"]["witness"],
        "path_witness": study["intact"]["path_witness"],
        "path_witness_cost": study["intact"]["path_witness_cost"],
        "path_witness_all_events_enabled": study["intact"][
            "path_witness_all_events_enabled"
        ],
        "prevented_reachable": study["prevented"]["optimal"]["reachable"],
        "removed_prefix": study["removed"]["prefix"],
        "removed_post_equals_initial": study["removed"]["post_equals_initial"],
        "removed_total_min": study["removed"]["total_min"],
        "potential_interaction_structure": study["potential_interaction_structure"],
        "potential_interaction_structure_lesson": study[
            "potential_interaction_structure_lesson"
        ],
        "emergent_active_links": study["emergent_active_links"],
        "site_local_node_colour_encoding": encoding,
        "all_reachable_goal_damage_recovery": _adaptive_recovery_compact(
            study["all_reachable_goal_damage_recovery"]
        ),
        "all_reachable_seven_site_goal_profiles": study.get(
            "all_reachable_seven_site_goal_profiles"
        ),
        "selected_witness_damage_recovery": study[
            "selected_witness_damage_recovery"
        ],
        "all_optimal_goal_endpoints_recovery": _all_optimal_summary(
            study["all_optimal_goal_endpoints_recovery"]
        ),
        "node2_repair_action_dependence_evidence": study.get(
            "node2_repair_action_dependence_evidence"
        ),
        "refuted_prior_interpretations": study["refuted_prior_interpretations"],
        "prior_interpretation_refuted": study.get(
            "prior_interpretation_refuted", study["refuted_prior_interpretations"]
        ),
        "equal_cost_control": {
            "retained_prefix": ec["retained"]["prefix"],
            "removed_prefix": ec["removed"]["prefix"],
            "noop_prefix": ec["noop_initial_control"]["prefix"],
            "prefix_cost": ec["retained"]["prefix_cost"],
            "retained_post_goal_min": ec["retained_post_goal_min"],
            "retained_post_active_edges": ec["retained_post_active_edges"],
            "retained_post_active_nodes": ec["retained_post_active_nodes"],
            "removed_post_goal_min": ec["removed_post_goal_min"],
            "removed_post_active_edges": ec["removed_post_active_edges"],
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
        },
        "causal_accessibility": {
            "initial_enabled_activate_events": ca[
                "initial_enabled_activate_events"
            ],
            "initial_enabled_bond_events": ca["initial_enabled_bond_events"],
            "states_reachable_without_any_bond_event": ca[
                "states_reachable_without_any_bond_event"
            ],
            "max_active_nodes_without_any_bond_event": ca[
                "max_active_nodes_without_any_bond_event"
            ],
            "no_activation_before_edge_formation": ca[
                "no_activation_before_edge_formation"
            ],
            "each_new_persistent_edge_enables_activation": ca[
                "each_new_persistent_edge_enables_activation"
            ],
        },
        "rule_variants": {
            label: {
                "goal_reachable": v.get("goal_reachable"),
                "min_events": v.get("min_events"),
                "states_explored": v.get("states_explored"),
                "post_equals_initial": v.get("post_equals_initial"),
                "total_min": v.get("total_min"),
            }
            for label, v in study["rule_variants"].items()
        },
        "scale": {
            "principle": scale["principle"],
            "min_events_formula": scale["min_events_formula"],
            "checks_total": scale["checks_total"],
            "all_schedules_optimal": scale["all_schedules_optimal"],
            "n_values": [row["n"] for row in scale["rows"]],
            "exact_n4_bfs_min_events": scale["exact_n4_bfs_check"]["min_events"],
            "exact_n4_bfs_matches": scale["exact_n4_bfs_check"]["matches"],
            "exact_n4_bfs_states_explored": scale["exact_n4_bfs_check"][
                "states_explored"
            ],
            "exact_n5_bfs_min_events": scale["exact_n5_bfs_check"]["min_events"],
            "exact_n5_bfs_matches": scale["exact_n5_bfs_check"]["matches"],
        },
        "counterexample_names": [c["name"] for c in study["counterexamples"]],
    }


def _cross_summary(study: Dict[str, Any]) -> Dict[str, Any]:
    fa = study["family_A_role_catalyzed_generations"]
    fb = study["family_B_resource_condensation"]
    fc = study["family_C_adaptive_topology_network"]
    proj = study["condensation_cost_model_boundary"]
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
        "selected_witness_final_state_recovery",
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
        "selected_witness_final_state_recovery",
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
        "node2_repair_action_dependence_evidence",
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
        "selected_witness_damage_recovery",
        "all_optimal_goal_endpoints_recovery",
        "recovery_verification_method",
        "refuted_prior_interpretations",
    )
    recovery_boundary = {
        "family_A_path6": fa["all_reachable_goal_damage_recovery_by_graph"]["path"],
        "family_B_path6": fb["all_reachable_goal_damage_recovery_by_graph"]["path"],
        "family_C_adaptive_topology_n4": fc["all_reachable_goal_damage_recovery"],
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
        "recovery_boundary_comparison": study["recovery_boundary_comparison"],
    }
    return {
        "study": study["study"],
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
        "scheduling_dependence": _sched_summary(study["scheduling_dependence"]),
        "carried_question_dispositions": study["carried_question_dispositions"],
        "recovery_verification_method": study["recovery_verification_method"],
        "refuted_prior_interpretations": study["refuted_prior_interpretations"],
        "prior_interpretation_refuted": study.get(
            "prior_interpretation_refuted", study["refuted_prior_interpretations"]
        ),
        "equal_cost_control": study["equal_cost_control"],
        "shared_principles_count": len(study["shared_principles"]),
        "counterexample_names": [c["name"] for c in study["counterexamples"]],
        "tensions_keys": sorted(study["tensions_resolved_scoped"].keys()),
    }


def build_summary(
    gen_study: Dict[str, Any],
    con_study: Dict[str, Any],
    ada_study: Dict[str, Any],
    cross_study: Dict[str, Any],
) -> Dict[str, Any]:
    return {
        "study": "autonomous_organization_dialectic_stage1",
        "generational_organization": _gen_summary(gen_study),
        "resource_condensation": _con_summary(con_study),
        "adaptive_topology_organization": _ada_summary(ada_study),
        "cross_family": _cross_summary(cross_study),
        "lean_theorems": list(LEAN_THEOREMS),
        "scope": cross_study["scope"],
    }


def build_raw() -> Dict[str, Any]:
    gen_study = generational_organization.build_study()
    con_study = resource_condensation.build_study()
    ada_study = adaptive_topology_organization.build_study()
    cross_study = cross_family.build_study()
    return {
        "schema": RAW_SCHEMA,
        "generational_organization": gen_study,
        "resource_condensation": con_study,
        "adaptive_topology_organization": ada_study,
        "cross_family": cross_study,
    }


def main() -> None:
    data_dir = HERE / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    raw = build_raw()
    raw_path = data_dir / "raw.json"
    raw_bytes = (json.dumps(raw, indent=2, sort_keys=True) + "\n").encode()
    raw_path.write_bytes(raw_bytes)
    summary = build_summary(
        raw["generational_organization"],
        raw["resource_condensation"],
        raw["adaptive_topology_organization"],
        raw["cross_family"],
    )
    results = {
        "schema": RESULTS_SCHEMA,
        "summary": summary,
        "data_files": {"raw.json": sha256_bytes(raw_bytes)},
    }
    (data_dir / "results.json").write_text(
        json.dumps(results, indent=2, sort_keys=True) + "\n"
    )
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
