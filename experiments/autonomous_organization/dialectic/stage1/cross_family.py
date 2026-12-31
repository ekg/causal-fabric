"""Stage-1 cross-family synthesis and adversarial comparison.

Families:
- A: role-catalyzed generational scaffold/role organization (distinct mechanism).
- B: resource condensation, explicitly classified as
  ``cost_model_boundary_delayed_projection`` rather than an independent
  organizational mechanism: projecting DOUBLE->vacant and catalyst/role ->
  scaffold/role exposes it as a delayed projection of the non-catalyze
  generational rule core (with one extra event per organized count profile).
- C: adaptive topology-register autonomous network (distinct mechanism from the
  specific A/B baseline rule families): node activity sites plus edge-register
  sites for the all-pairs complete supplied potential interaction index; active
  links/topology are emergent. A site-local richer node-colour encoding packing
  activity plus incoming edge bits reproduces all 22,528 state/action pairs with
  0 discrepancies and at most 1 node colour changed, so separate edge-register
  sites are NOT intrinsically necessary.

Also carries the all-reachable goal-damage recovery boundary (including the
family C 38-goal/296-case adaptive boundary with 38 irrecoverable node-0
disruptions and 60 cost-3 cases), corrected star6 role-scaffold
adjacency/path-obstruction result, grid2x3 no-catalyze control, condensation
organize rule (old states 0/1/2 accepted, raw 1 permitted), and equal-cost
retained/removed/no-op intervention controls for all families.
"""
from __future__ import annotations

import sys
from collections import defaultdict, deque
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import generational_organization as gen  # noqa: E402
import resource_condensation as con  # noqa: E402
import adaptive_topology_organization as ada  # noqa: E402
from autonomy_core import apply_event  # noqa: E402

GRAPHS = ("path", "cycle", "star", "grid2x3")
PROJECTION_MAP = {0: 0, 1: 1, 2: 0, 3: 2, 4: 3}
COST_MODEL_CLASSIFICATION = "cost_model_boundary_delayed_projection"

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


def _equal_cost_summary(ec: Dict[str, Any]) -> Dict[str, Any]:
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
        "retained_goal_success_at_matched_budget": ec["goal_success_at_matched_budget"]["retained"],
        "removed_goal_success_at_matched_budget": ec["goal_success_at_matched_budget"]["removed"],
        "noop_post_equals_initial": ec["noop_initial_control"]["post_equals_initial"],
        "noop_total_min": ec["noop_total_min"],
        "noop_equals_removed_total": ec["noop_equals_removed_total"],
        "lesson": ec["lesson"],
    }


def _ec_key(summary: Dict[str, Any]) -> tuple:
    return tuple(summary[k] for k in _EC_OUTCOME_FIELDS)


def _recovery_compact(recovery: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "definition": recovery["definition"],
        "reachable_states_from_initial": recovery["reachable_states_from_initial"],
        "reachable_goal_states": recovery["reachable_goal_states"],
        "full_state_space_goal_states": recovery["full_state_space_goal_states"],
        "active_structure_values": recovery["active_structure_values"],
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
        "example_gt1_witnesses": recovery["example_gt1_witnesses"],
        "verification_method": recovery.get("verification_method"),
        "lesson": recovery["lesson"],
    }


_ADAPTIVE_RECOVERY_DIRECT_FIELDS = (
    "definition",
    "reachable_states_from_initial",
    "full_state_space_size",
    "reachable_goal_states",
    "full_state_space_goal_states",
    "total_cases",
    "cost0_cases",
    "cost1_cases",
    "cost2_cases",
    "cost3_cases",
    "cost_histogram",
    "recoverable_cases",
    "more_than_1_cases",
    "unrecoverable_cases",
    "irrecoverable_node_0_disruptions",
    "irrecoverable_by_site",
    "all_unrecoverable_are_node_0_disruptions",
    "max_repair_cost",
    "all_recover_in_1",
    "cost_counts_by_site",
    "goal_edge_count_distribution",
    "combinatorial_cross_check",
    "node0_irrecoverability_exhaustive_check_passed",
    "forward_bfs_independent_check",
    "example_gt1_witnesses",
    "lesson",
)

_SEVEN_SITE_DIRECT_FIELDS = (
    "definition",
    "ordering",
    "comparison_criterion",
    "selected_witness_goal_state",
    "selected_witness_active_edges",
    "selected_witness_sorted_profile",
    "total_seven_site_goals",
    "expected_seven_site_goals",
    "matches_expected_seven_site_goals",
    "strictly_worse_than_selected",
    "equal_to_selected",
    "strictly_better_than_selected",
    "incomparable_to_selected",
    "comparison_counts",
    "strictly_worse_expected_auditor_count",
    "strictly_worse_count_matches_auditor",
    "worst_sorted_profile",
    "worst_profile_goal_count",
    "worst_profile_example_goal_state",
    "worst_profile_example_active_edges",
    "example_worse_state",
    "sorted_profile_histogram",
    "all_reachable_scope_distinction",
    "lesson",
    "prior_interpretation_refuted",
)


def _compact_seven_site_profiles(
    section: Optional[Dict[str, Any]],
) -> Optional[Dict[str, Any]]:
    if not section:
        return None
    compact = {field: section.get(field) for field in _SEVEN_SITE_DIRECT_FIELDS}
    compact["profiles"] = [
        {
            "goal_state": row.get("goal_state"),
            "active_edges": row.get("active_edge_labels"),
            "sorted_recovery_profile": row.get("sorted_recovery_profile"),
            "comparison_to_selected_witness": row.get(
                "comparison_to_selected_witness"
            ),
        }
        for row in section.get("profiles", [])
    ]
    return compact


def _adaptive_recovery_compact(recovery: Dict[str, Any]) -> Dict[str, Any]:
    compact = {
        field: recovery[field] for field in _ADAPTIVE_RECOVERY_DIRECT_FIELDS
    }
    compact["verification_method"] = recovery.get("verification_method")
    compact["irrecoverable_examples"] = recovery["irrecoverable_examples"][:1]
    compact["all_reachable_seven_site_goal_profiles"] = (
        _compact_seven_site_profiles(
            recovery.get("all_reachable_seven_site_goal_profiles")
        )
    )
    compact["prior_interpretation_refuted"] = recovery.get(
        "prior_interpretation_refuted"
    )
    return compact


_SCHEDULING_SUMMARY_FIELDS = (
    "study",
    "definition",
    "path6_initial_state",
    "path6_enabled_disruption_free_length5_total",
    "path6_goal_words_count",
    "path6_auditor_counts_match",
    "path6_goal_words_all",
    "path6_goal_endpoints_all",
    "path6_enabled_disruption_free_length6_total",
    "path6_length6_terminal_without_disruption_count",
    "path6_length6_nonterminal_without_disruption_count",
    "path6_length6_all_terminal_without_disruption",
    "path6_length6_goal_words_count",
    "path6_length6_goal_failing_count",
    "path6_length6_all_scaffold_dead_end_count",
    "path6_length6_distinct_endpoint_count",
    "path6_length6_distinct_goal_endpoint_count",
    "path6_length6_endpoint_breakdown",
    "path6_length6_structure_histogram",
    "path6_length6_goal_words_all",
    "path6_length6_goal_endpoints_all",
    "path6_length6_expected_auditor_counts_match",
    "path6_length6_dead_end_subset_qualification",
    "schedule_dependence_examples",
    "all_scaffold_dead_end_witness",
    "existence_vs_schedule_independence",
    "carried_question_disposition",
    "lesson",
)

_SCHEDULING_TOPOLOGY_ROW_FIELDS = (
    "graph",
    "initial_state",
    "total_enabled_disruption_free_words",
    "goal_word_count",
    "distinct_goal_endpoint_count",
    "goal_word_fraction",
    "distinct_goal_endpoints",
    "goal_word_examples",
    "failing_word_example",
)


def _scheduling_dependence_summary(sched: Dict[str, Any]) -> Dict[str, Any]:
    compact = {field: sched[field] for field in _SCHEDULING_SUMMARY_FIELDS}
    compact["per_topology"] = {
        graph: {
            field: row[field] for field in _SCHEDULING_TOPOLOGY_ROW_FIELDS
        }
        for graph, row in sched["per_topology"].items()
    }
    return compact


def _selected_witness_profile_summary(recovery_list: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    sites = [item["site"] for item in recovery_list]
    costs = [item["min_repair_events"] for item in recovery_list]
    return {
        "active_structure_sites": len(recovery_list),
        "active_structure_site_indices": sites,
        "all_single_site_recoverable": bool(recovery_list)
        and all(item["recoverable"] for item in recovery_list),
        "max_repair_cost": max(
            (c for c in costs if c is not None), default=None
        ),
        "cost1_count": sum(1 for c in costs if c == 1),
        "site_recovery": list(recovery_list),
    }


def _reachable_distances(world) -> Dict[Tuple[int, ...], int]:
    acts = world.actions()
    dist: Dict[Tuple[int, ...], int] = {world.initial: 0}
    q = deque([world.initial])
    while q:
        st = q.popleft()
        d = dist[st]
        for act in acts:
            nxt = apply_event(world, st, act)
            if nxt is None or nxt in dist:
                continue
            dist[nxt] = d + 1
            q.append(nxt)
    return dist


def _project_state(state: Sequence[int]) -> Tuple[int, ...]:
    return tuple(PROJECTION_MAP[int(v)] for v in state)


def _transition_edges(
    world, dist: Dict[Tuple[int, ...], int], project: bool = False
) -> Tuple[set, int]:
    edges = set()
    hidden_unchanged = 0
    acts = world.actions()
    for st in dist:
        src = _project_state(st) if project else st
        for act in acts:
            nxt = apply_event(world, st, act)
            if nxt is None:
                continue
            dst = _project_state(nxt) if project else nxt
            if dst == src:
                hidden_unchanged += 1
            elif nxt != st:
                edges.add((src, dst))
    return edges, hidden_unchanged


def _condensation_projection_evidence() -> Dict[str, Any]:
    """Exhaustive cost-model-boundary projection evidence on all four fabrics.

    Projects condensation states via DOUBLE->vacant, catalyst->scaffold,
    role->role.  Compares projected reachable states and the projected
    transition relation (after hiding projected-unchanged transitions) to the
    generational rule family with and without the catalyze rule, and compares
    the minimum event count for every attainable organization count profile.
    """
    per_graph: Dict[str, Any] = {}
    for graph in GRAPHS:
        g_init = gen.initial_states(graph)["intact"]
        c_init = con.initial_states(graph)["intact"]
        gw = gen.build_world(graph, g_init)
        gwnc = gen.build_world(graph, g_init, allow_catalyze=False)
        cw = con.build_world(graph, c_init)
        gd = _reachable_distances(gw)
        gdnc = _reachable_distances(gwnc)
        cd = _reachable_distances(cw)
        projected_states = {_project_state(s) for s in cd}
        gen_edges, gen_hidden = _transition_edges(gw, gd, project=False)
        genc_edges, genc_hidden = _transition_edges(gwnc, gdnc, project=False)
        conproj_edges, con_hidden = _transition_edges(cw, cd, project=True)

        g_profiles: Dict[Tuple[int, int], int] = {}
        for st, d in gd.items():
            key = (st.count(gen.SCAF), st.count(gen.ROLE))
            g_profiles[key] = min(g_profiles.get(key, 10 ** 9), d)
        c_profiles: Dict[Tuple[int, int], int] = {}
        for st, d in cd.items():
            key = (st.count(con.CAT), st.count(con.ROLE))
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
            (d for st, d in gd.items() if st.count(gen.SCAF) >= 3 and st.count(gen.ROLE) >= 2),
            default=None,
        )
        con_goal_min = min(
            (d for st, d in cd.items() if con.goal(st)),
            default=None,
        )
        per_graph[graph] = {
            "generational_reachable_states": len(gd),
            "generational_no_catalyze_reachable_states": len(gdnc),
            "condensation_reachable_states": len(cd),
            "projected_condensation_reachable_states": len(projected_states),
            "projected_states_equal_generational": projected_states == set(gd),
            "projected_states_equal_generational_no_catalyze": projected_states == set(gdnc),
            "generational_transition_edges": len(gen_edges),
            "generational_no_catalyze_transition_edges": len(genc_edges),
            "projected_condensation_transition_edges": len(conproj_edges),
            "projected_transition_relation_equals_generational_no_catalyze": conproj_edges == genc_edges,
            "projected_transition_relation_equals_generational_full": conproj_edges == gen_edges,
            "generational_full_extra_catalyze_transitions": len(gen_edges - genc_edges),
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
        v["all_nonempty_profiles_extra_one_event"] and v["goal_extra_cost_events"] == 1
        for v in per_graph.values()
    )
    return {
        "classification": COST_MODEL_CLASSIFICATION,
        "independent_organizational_mechanism": False,
        "claim": (
            "Condensation is a relabeled/delayed projection of the non-catalyze "
            "generational rule core, not independent evidence of a broadly "
            "different organizational mechanism: DOUBLE projects to vacant, "
            "catalyst to scaffold and role to role; after hiding projected-"
            "unchanged transitions the projected condensation transition relation "
            "equals the generational relation with catalyze disabled on all four "
            "graphs; every non-empty organization count profile costs exactly one "
            "additional event (and the goal costs 6 vs 5)."
        ),
        "projection_map": {
            "VAC": {"condensation_value": 0, "generational_value": 0, "label": "vacant"},
            "RAW": {"condensation_value": 1, "generational_value": 1, "label": "raw"},
            "DOUBLE": {"condensation_value": 2, "generational_value": 0, "label": "projected_to_vacant"},
            "CAT": {"condensation_value": 3, "generational_value": 2, "label": "projected_to_scaffold"},
            "ROLE": {"condensation_value": 4, "generational_value": 3, "label": "projected_to_role"},
            "numeric_mapping": {str(k): v for k, v in PROJECTION_MAP.items()},
        },
        "per_graph": per_graph,
        "all_graphs_projected_transition_relation_equals_generational_no_catalyze": all_match_nocat,
        "all_graphs_nonempty_profiles_extra_one_event": all_extra_one,
        "extra_cost_per_organized_projection": 1,
        "goal_cost_comparison": {
            "generational_count_only_goal_min_events": 5,
            "condensation_goal_min_events": 6,
            "extra_events": 1,
            "note": (
                "Condensation's goal predicate projects to the count-only "
                "generational predicate scaffold>=3, role>=2 (not the stronger "
                "alternating-chain goal of family A)."
            ),
        },
        "evidence_note": (
            "The full generational family additionally has catalyze transitions "
            "(extra transition counts 623/756/709/733 on path/cycle/star/grid2x3) "
            "that condensation cannot reproduce; condensation's projected relation "
            "matches the non-catalyze generational core exactly. This supports the "
            "cost-model boundary classification rather than independent-mechanism "
            "evidence."
        ),
    }

def _compact_list(values: Sequence[Any]) -> str:
    return "[" + ",".join(str(item) for item in values) + "]"


def _compact_set(values: Sequence[Any]) -> str:
    return "{" + ",".join(str(item) for item in values) + "}"


def _bool_word(value: Any) -> str:
    return "true" if value else "false"


_FAMILY_C_ALLOPT_FIELDS = (
    "optimal_word_length",
    "total_optimal_words",
    "total_optimal_endpoints",
    "distinct_optimal_endpoint_states",
    "endpoint_profiles_same",
    "profile_counts_identical_across_endpoints",
    "profile_deviations",
    "distinct_profile_signatures",
    "profile_histogram",
    "all_endpoints_have_3_cost1_3_cost3_1_irrecoverable",
    "all_endpoints_share_identical_repair_actions",
    "repair_actions_depend_on_active_edge_topology",
    "distinct_repair_action_mapping_count",
    "selected_witness_endpoint_in_optimal_endpoints",
    "selected_witness_endpoint_index",
    "node2_repair_action_dependence_evidence",
)

_FAMILY_C_ENDPOINT_FIELDS = (
    "endpoint_index",
    "endpoint_state",
    "active_edge_labels",
    "active_edge_set",
    "optimal_word_count",
    "profile_signature",
    "sorted_recovery_profile",
    "cost_histogram",
    "cost1_cases",
    "cost3_cases",
    "unrecoverable_cases",
    "node_0_irrecoverable",
    "repair_actions_by_damage_event",
    "explicit_repair_actions",
    "node2_disruption_repair_evidence",
)


def _family_c_recovery_boundary(
    adaptive_study: Mapping[str, Any],
    recovery: Mapping[str, Any],
    recovery_compact: Mapping[str, Any],
    seven: Mapping[str, Any],
    selection: Mapping[str, Any],
    optimal: Mapping[str, Any],
    node2: Mapping[str, Any],
    verification: Any,
) -> Dict[str, Any]:
    n_nodes = adaptive_study["n"]
    cost1_events = "/".join(
        event.split("disrupt_node_")[1]
        for event in selection["cost1_damage_events"]
    )
    cost1_repairs = "/".join(
        row["repair_witness"][0].split("activate_")[1]
        for row in selection["cost1_repairs"]
    )
    cost3_events = "/".join(
        event.split("disrupt_edge_")[1]
        for event in selection["cost3_damage_events"]
    )
    selected_edges = ",".join(selection["edge_labels"])
    selected_profile = _compact_list(seven["selected_witness_sorted_profile"])
    worst_profile = _compact_list(seven["worst_sorted_profile"])
    worst_edges = _compact_set(seven["worst_profile_example_active_edges"])
    example_pair = node2["endpoint_edges_01_02_03"]
    selected_pair = node2["selected_path_edges_01_12_23"]
    example_edges = ",".join(example_pair["active_edges"])
    example_repair = ",".join(example_pair["repair_witness"])
    selected_repair = ",".join(selected_pair["repair_witness"])
    scope = seven["all_reachable_scope_distinction"]
    principle = (
        f"Selected optimal-witness endpoint has {selection['active_structure_sites']} active structure sites "
        f"(nodes 0-{n_nodes - 1}; edges {selected_edges}): {selection['cost1_cases']} cost-1 repairs "
        f"(disrupt_node_{cost1_events} -> activate_{cost1_repairs}), "
        f"{selection['cost3_cases']} cost-3 repairs "
        f"(disrupt_edge_{cost3_events} -> disrupt_node_i,bond_0i,activate_0i "
        f"for the selected path endpoint), and {selection['unrecoverable_cases']} "
        f"irrecoverable node-0 disruption. All {optimal['total_optimal_endpoints']} distinct "
        f"length-{optimal['optimal_word_length']} optimal endpoints "
        f"(from {optimal['total_optimal_words']} optimal words) have the exact same "
        f"{selection['cost1_cases']}/{selection['cost3_cases']}/{selection['unrecoverable_cases']} count profile "
        f"(profile_deviations={optimal['profile_deviations']}), but NOT identical repair actions: "
        f"there are {optimal['distinct_repair_action_mapping_count']} distinct repair-action mappings "
        f"depending on active-edge endpoint topology. Example: endpoint active edges "
        f"{{{example_edges}}} repairs {example_pair['damage_event']} with {example_repair} while {selected_repair} is "
        f"disabled (e12 off), whereas selected path edges {{{selected_edges}}} "
        f"repair {selected_pair['damage_event']} with {selected_repair}; do not generalize "
        f"selected-witness actions. Exhaustive per-goal comparison of all "
        f"{seven['total_seven_site_goals']} reachable seven-site goals ({n_nodes} nodes + {n_nodes - 1} active tree edges): "
        f"{seven['strictly_worse_than_selected']} are strictly worse componentwise (sorted finite costs "
        f"ascending, unrecoverable last) than selected witness {selected_profile}, "
        f"{seven['equal_to_selected']} equal and {seven['strictly_better_than_selected']} better; worst "
        f"{worst_profile} at edges {worst_edges}. The broader {recovery['reachable_goal_states']} reachable "
        f"goals include {scope['extra_edge_goal_states']} extra-edge goals and "
        f"{recovery['cost0_cases']} cost-0 cases: {recovery['total_cases']} damage cases "
        f"{{cost0:{recovery['cost0_cases']}, cost1:{recovery['cost1_cases']}, "
        f"cost2:{recovery['cost2_cases']}, cost3:{recovery['cost3_cases']}, "
        f"unrecoverable:{recovery['unrecoverable_cases']} all node-0 disruptions}}; "
        f"max recoverable repair cost {recovery['max_repair_cost']}; "
        f"all_recover_in_1={_bool_word(recovery['all_recover_in_1'])}. "
        f"Selected adaptive recovery is NOT one-step, and the prior claim that "
        f"exhaustive recovery is not harsher at the per-goal level is refuted. "
        f"Verification: reverse BFS exact all {recovery['total_cases']} cases plus "
        f"exhaustive forward-BFS confirmation all {recovery['total_cases']} cases "
        f"({recovery['recoverable_cases']} recoverable + {recovery['unrecoverable_cases']} unrecoverable; "
        f"forward_bfs_independent_check.passed="
        f"{_bool_word(recovery['forward_bfs_independent_check']['passed'])})."
    )
    all_optimal_summary = {
        field: optimal[field] for field in _FAMILY_C_ALLOPT_FIELDS
    }
    all_optimal_summary["endpoints"] = [
        {field: endpoint[field] for field in _FAMILY_C_ENDPOINT_FIELDS}
        for endpoint in optimal["endpoints"]
    ]
    return {
        "principle": principle,
        "summary": recovery_compact,
        "all_reachable_seven_site_goal_profiles": recovery_compact[
            "all_reachable_seven_site_goal_profiles"
        ],
        "all_reachable_scope_distinction": seven[
            "all_reachable_scope_distinction"
        ],
        "node2_repair_action_dependence_evidence": node2,
        "cost_histogram": {
            "0": recovery["cost0_cases"],
            "1": recovery["cost1_cases"],
            "2": recovery["cost2_cases"],
            "3": recovery["cost3_cases"],
            "unrecoverable": recovery["unrecoverable_cases"],
        },
        "selected_witness_damage_recovery": selection,
        "all_optimal_goal_endpoints_summary": all_optimal_summary,
        "verification_method": verification,
        "refuted_prior_interpretations": adaptive_study[
            "refuted_prior_interpretations"
        ],
    }


def _verification_method_block(
    gen_recovery: Mapping[str, Any],
    con_recovery: Mapping[str, Any],
    adaptive_recovery: Mapping[str, Any],
) -> Dict[str, Any]:
    adaptive_total = adaptive_recovery["total_cases"]
    return {
        "family_A_and_B_all_reachable": (
            "Reverse BFS exact for all cases; forward BFS confirmation only on "
            f"selected examples (A: example_gt1_witnesses empty because "
            f"{gen_recovery['more_than_1_cases']} >1 cases; B: selected "
            f"example_gt1_witnesses up to example_limit={con_recovery.get('example_limit')}) "
            "and separately on selected-witness final-state active sites. No "
            "exhaustive independent forward-BFS across all A/B cases is claimed."
        ),
        "family_C_all_reachable": (
            f"Reverse BFS exact for all {adaptive_total} cases plus exhaustive forward-BFS "
            f"confirmation all {adaptive_total} cases "
            f"({adaptive_recovery['recoverable_cases']} recoverable + "
            f"{adaptive_recovery['unrecoverable_cases']} unrecoverable); "
            f"forward_bfs_independent_check.passed="
            f"{_bool_word(adaptive_recovery['forward_bfs_independent_check']['passed'])}."
        ),
        "cross_family_statement": (
            "A/B all-reachable recovery: reverse BFS exact all cases plus forward "
            "BFS selected examples only; C: reverse BFS all cases plus exhaustive "
            "forward-BFS all cases. No exhaustive independent forward-BFS across "
            "all families is claimed."
        ),
        "family_A": gen_recovery.get("verification_method"),
        "family_B": con_recovery.get("verification_method"),
        "family_C": adaptive_recovery.get("verification_method"),
    }


def _shared_recovery_qualification(
    g_recovery: Mapping[str, Any],
    c_recovery: Mapping[str, Any],
    c_example: Mapping[str, Any],
    adaptive_recovery: Mapping[str, Any],
    seven: Mapping[str, Any],
    selection: Mapping[str, Any],
    optimal: Mapping[str, Any],
    g_sites: int,
    c_sites: int,
    example_limit: Any,
) -> str:
    ga_path = g_recovery["path"]
    ga_cycle = g_recovery["cycle"]
    ga_grid = g_recovery["grid2x3"]
    ga_star = g_recovery["star"]
    cb_path = c_recovery["path"]
    cb_cycle = c_recovery["cycle"]
    cb_star = c_recovery["star"]
    cb_grid = c_recovery["grid2x3"]
    selected_profile = _compact_list(seven["selected_witness_sorted_profile"])
    worst_profile = _compact_list(seven["worst_sorted_profile"])
    worst_edges = _compact_set(seven["worst_profile_example_active_edges"])
    scope = seven["all_reachable_scope_distinction"]
    return (
        "A vs B vs C recovery boundaries are explicitly distinct. "
        f"Family A: selected optimal-witness final state ({g_sites} active structure "
        "sites) recovers every active site in 1 event; all reachable goal "
        "damage cases recover in <=1 event on path/cycle/grid2x3 "
        f"(path {ga_path['reachable_goal_states']} goals/{ga_path['total_cases']} cases "
        f"{{cost0:{ga_path['cost0_cases']}, cost1:{ga_path['cost1_cases']}, "
        f">1:{ga_path['more_than_1_cases']}, unrecoverable:{ga_path['unrecoverable_cases']}}}; "
        f"cycle {ga_cycle['reachable_goal_states']}/{ga_cycle['total_cases']}; "
        f"grid2x3 {ga_grid['reachable_goal_states']}/{ga_grid['total_cases']}; "
        f"max {ga_path['max_repair_cost']}; star vacuous "
        f"{ga_star['reachable_goal_states']} goals/{ga_star['total_cases']} cases). "
        f"Family B: selected optimal-witness final state ({c_sites} active sites) "
        "recovers every active site in 1 event (max 1); all-reachable path6 "
        f"has {cb_path['reachable_goal_states']} goals/{cb_path['total_cases']} cases "
        f"{{cost0:{cb_path['cost0_cases']}, cost1:{cb_path['cost1_cases']}, "
        f">1:{cb_path['more_than_1_cases']}, max {cb_path['max_repair_cost']}, "
        f"unrecoverable:{cb_path['unrecoverable_cases']}}} "
        f"(example goal {_compact_list(c_example['goal_state'])} "
        f"disrupt_{c_example['disrupted_site']} needs "
        f"{','.join(c_example['repair_witness'])}), and cycle/star/grid2x3 also "
        f"have >1 cases ({cb_cycle['more_than_1_cases']}/"
        f"{cb_star['more_than_1_cases']}/{cb_grid['more_than_1_cases']}). "
        f"Family C: selected optimal-witness endpoint and all "
        f"{optimal['total_optimal_endpoints']} optimal endpoints "
        f"({optimal['total_optimal_words']} words) each have "
        f"{selection['cost1_cases']} cost-1 repairs, {selection['cost3_cases']} cost-3 repairs "
        f"and {selection['unrecoverable_cases']} irrecoverable node-0 disruption "
        f"(deviations={optimal['profile_deviations']}), but identical counts/profile "
        "signatures do not imply identical repair actions: the "
        f"{optimal['total_optimal_endpoints']} optimal endpoints have "
        f"{optimal['distinct_repair_action_mapping_count']} distinct explicit repair-action mappings "
        "depending on active-edge topology (edges {01,02,03} node-2 repair "
        "uses activate_02 while activate_12 is disabled; selected path edges "
        "{01,12,23} use activate_12); do not generalize selected-witness "
        "repair actions. Exhaustive per-goal comparison over all "
        f"{seven['total_seven_site_goals']} reachable seven-site goals: "
        f"{seven['strictly_worse_than_selected']} have strictly worse sorted recovery profiles than the "
        f"selected witness {selected_profile}, {seven['equal_to_selected']} equal and "
        f"{seven['strictly_better_than_selected']} better, worst {worst_profile} at edges {worst_edges} "
        "(sorting finite costs ascending, unrecoverable last); the broader "
        f"{adaptive_recovery['reachable_goal_states']} reachable goals include "
        f"{scope['extra_edge_goal_states']} extra-edge goals and "
        f"{adaptive_recovery['cost0_cases']} cost-0 damage cases: "
        f"{adaptive_recovery['total_cases']} cases "
        f"{{0:{adaptive_recovery['cost0_cases']}, 1:{adaptive_recovery['cost1_cases']}, "
        f"2:{adaptive_recovery['cost2_cases']}, 3:{adaptive_recovery['cost3_cases']}, "
        f"unrecoverable:{adaptive_recovery['unrecoverable_cases']}}} with max recoverable "
        f"{adaptive_recovery['max_repair_cost']} and "
        f"all_recover_in_1={_bool_word(adaptive_recovery['all_recover_in_1'])}. "
        "Verification method: A/B all-reachable recovery is reverse-BFS exact "
        "all cases plus forward-BFS on selected examples only "
        f"(A: {ga_path['more_than_1_cases']} >1 examples; B: up to {example_limit} selected >1 examples) "
        "and selected-witness active sites; C is reverse-BFS exact all cases "
        f"plus exhaustive forward-BFS confirmation all {adaptive_recovery['total_cases']} cases "
        f"({adaptive_recovery['recoverable_cases']} recoverable + "
        f"{adaptive_recovery['unrecoverable_cases']} unrecoverable). No exhaustive independent "
        "forward-BFS across all families is claimed. The prior claim that "
        "selected adaptive recovery is one-step is refuted (3/3/1), and the "
        "prior claim that exhaustive recovery is not harsher than the "
        "selected witness at the per-goal level is refuted by the "
        f"{seven['strictly_worse_than_selected']}/{seven['total_seven_site_goals']} strictly worse seven-site goal profiles."
    )


def _recovery_principle(
    g_recovery: Mapping[str, Any],
    c_recovery: Mapping[str, Any],
    c_example: Mapping[str, Any],
    adaptive_recovery: Mapping[str, Any],
    seven: Mapping[str, Any],
    selection: Mapping[str, Any],
    optimal: Mapping[str, Any],
    c_example_limit: Any,
) -> str:
    ga_path = g_recovery["path"]
    ga_cycle = g_recovery["cycle"]
    ga_grid = g_recovery["grid2x3"]
    ga_star = g_recovery["star"]
    cb_path = c_recovery["path"]
    cb_cycle = c_recovery["cycle"]
    cb_star = c_recovery["star"]
    cb_grid = c_recovery["grid2x3"]
    selected_profile = _compact_list(seven["selected_witness_sorted_profile"])
    worst_profile = _compact_list(seven["worst_sorted_profile"])
    worst_edges = _compact_set(seven["worst_profile_example_active_edges"])
    scope = seven["all_reachable_scope_distinction"]
    return (
        "Recovery boundary (qualified; A/B/C distinct): Family A selected "
        "optimal-witness final state (5 active structure sites) recovers every "
        "active site in 1 event, and all reachable goal-state damage cases "
        "recover in <=1 event on path/cycle/grid2x3 "
        f"(path {ga_path['reachable_goal_states']} goals/{ga_path['total_cases']} cases "
        f"{{cost0:{ga_path['cost0_cases']}, cost1:{ga_path['cost1_cases']}, "
        f">1:{ga_path['more_than_1_cases']}, unrecoverable:{ga_path['unrecoverable_cases']}}}; "
        f"cycle {ga_cycle['reachable_goal_states']}/{ga_cycle['total_cases']}; "
        f"grid2x3 {ga_grid['reachable_goal_states']}/{ga_grid['total_cases']}; "
        f"max {ga_path['max_repair_cost']}; star vacuous "
        f"{ga_star['reachable_goal_states']} goals/{ga_star['total_cases']} cases). "
        "Family B selected optimal-witness final state (5 active sites) "
        "recovers every active site in 1 event (max repair cost 1), but "
        f"all-reachable path6 has {cb_path['reachable_goal_states']} reachable goal states "
        f"and {cb_path['total_cases']} cases {{cost0:{cb_path['cost0_cases']}, "
        f"cost1:{cb_path['cost1_cases']}, >1:{cb_path['more_than_1_cases']}, "
        f"max repair cost {cb_path['max_repair_cost']}, unrecoverable:{cb_path['unrecoverable_cases']}}} "
        f"(example goal {_compact_list(c_example['goal_state'])} "
        f"disrupt_{c_example['disrupted_site']} needs "
        f"{','.join(c_example['repair_witness'])}); cycle {cb_cycle['total_cases']}/"
        f"{cb_cycle['more_than_1_cases']} >1, star {cb_star['total_cases']}/"
        f"{cb_star['more_than_1_cases']}, grid2x3 {cb_grid['total_cases']}/"
        f"{cb_grid['more_than_1_cases']}. Family C adaptive topology n=4: the "
        "selected optimal-witness endpoint and all "
        f"{optimal['total_optimal_endpoints']} optimal endpoints ({optimal['total_optimal_words']} optimal words) "
        f"each have {selection['active_structure_sites']} active structure sites and the same "
        f"{selection['cost1_cases']} cost-1/{selection['cost3_cases']} cost-3/"
        f"{selection['unrecoverable_cases']} irrecoverable node-0 count profile "
        f"(profile_deviations={optimal['profile_deviations']}), but NOT identical repair actions: "
        f"{optimal['distinct_repair_action_mapping_count']} distinct repair-action mappings depending on active-edge "
        "endpoint topology (edges {01,02,03} node-2 repair activate_02 while "
        "activate_12 is disabled; selected path edges {01,12,23} use "
        "activate_12); do not generalize selected-witness repair actions. "
        f"Exhaustive per-goal comparison over all {seven['total_seven_site_goals']} reachable seven-site "
        f"goals: {seven['strictly_worse_than_selected']} strictly worse componentwise sorted profiles than selected witness "
        f"{selected_profile}, {seven['equal_to_selected']} equal and "
        f"{seven['strictly_better_than_selected']} better, worst {worst_profile} at edges {worst_edges}; "
        f"the broader {adaptive_recovery['reachable_goal_states']} reachable goals include "
        f"{scope['extra_edge_goal_states']} extra-edge goals and "
        f"{adaptive_recovery['cost0_cases']} cost-0 damages ({adaptive_recovery['total_cases']} cases "
        f"{{0:{adaptive_recovery['cost0_cases']}, 1:{adaptive_recovery['cost1_cases']}, "
        f"2:{adaptive_recovery['cost2_cases']}, 3:{adaptive_recovery['cost3_cases']}, "
        f"unrecoverable:{adaptive_recovery['unrecoverable_cases']}}}; "
        f"{adaptive_recovery['unrecoverable_cases']} irrecoverable node-0 disruptions; max recoverable "
        f"{adaptive_recovery['max_repair_cost']}; "
        f"all_recover_in_1={_bool_word(adaptive_recovery['all_recover_in_1'])}). "
        "Verification method: A/B all-reachable recovery is exact reverse BFS "
        "for all cases plus forward BFS on selected examples only "
        f"(A: {ga_path['more_than_1_cases']} >1 examples; B: up to {c_example_limit} selected >1 examples) "
        "and selected-witness active sites; C is exact reverse BFS for all "
        f"{adaptive_recovery['total_cases']} cases plus exhaustive forward-BFS confirmation all "
        f"{adaptive_recovery['total_cases']} cases ({adaptive_recovery['recoverable_cases']} recoverable + "
        f"{adaptive_recovery['unrecoverable_cases']} unrecoverable). No exhaustive independent "
        "forward-BFS across all families is claimed. Selected-witness adaptive "
        "recovery is NOT one-step; the prior claim that exhaustive recovery "
        "is not harsher at the per-goal level is refuted by the "
        f"{seven['strictly_worse_than_selected']}/{seven['total_seven_site_goals']} strictly worse seven-site goal profiles."
    )


def _schedule_boundary_text(sched: Mapping[str, Any]) -> str:
    witness = sched["all_scaffold_dead_end_witness"]
    per = sched["per_topology"]
    per_text = ", ".join(
        f"{name} {per[name]['goal_word_count']}/{per[name]['total_enabled_disruption_free_words']}"
        for name in ("path", "cycle", "star", "grid2x3")
    )
    return (
        "Schedule dependence boundary (carried scheduling question "
        "dispositioned): on path6 intact initial state only "
        f"{sched['path6_goal_words_count']} of "
        f"{sched['path6_enabled_disruption_free_length5_total']} fully enabled disruption-free "
        "length-5 words reach the alternating goal "
        f"({sched['path6_enabled_disruption_free_length5_total'] - sched['path6_goal_words_count']} fail); "
        f"per-topology counts are {per_text}. Exact length-6 path6 enumeration: "
        f"{sched['path6_enabled_disruption_free_length6_total']} enabled disruption-free "
        f"six-event words, ALL {sched['path6_length6_terminal_without_disruption_count']} terminal "
        "without disruption (no enabled non-disruption action remains), "
        f"{sched['path6_length6_goal_failing_count']} fail the organization goal and "
        f"{sched['path6_length6_goal_words_count']} reach it, with only "
        f"{sched['path6_length6_all_scaffold_dead_end_count']} all-scaffold dead-end words as a subset "
        f"(e.g. {','.join(witness['word'])} -> {_compact_list(witness['final_state'])}, "
        "enabled non-disruption actions "
        f"{_compact_list(witness['enabled_non_disruption_actions'])}). The results establish "
        "existential local formation under some legal schedules, NOT "
        "schedule-independent organization; schedule-independent organization "
        "is refuted. This explicitly dispositions the carried question at "
        "notes/autonomous_organization/discoveries.md:34-36 as a boundary; "
        "adaptive graph topologies and resource-constrained distributed systems "
        "remain planned next work."
    )


def _recovery_counterexample(
    g_recovery: Mapping[str, Any],
    c_recovery: Mapping[str, Any],
    c_example: Mapping[str, Any],
    adaptive_recovery: Mapping[str, Any],
    seven: Mapping[str, Any],
    selection: Mapping[str, Any],
    optimal: Mapping[str, Any],
) -> Dict[str, str]:
    ga_path = g_recovery["path"]
    cb_path = c_recovery["path"]
    selected_profile = _compact_list(seven["selected_witness_sorted_profile"])
    worst_profile = _compact_list(seven["worst_sorted_profile"])
    worst_edges = _compact_set(seven["worst_profile_example_active_edges"])
    scope = seven["all_reachable_scope_distinction"]
    evidence = (
        "A: selected optimal-witness final state recovers all 5 active sites in "
        "1 event, and all-reachable path/cycle/grid2x3 cases recover in <=1 "
        f"(path {ga_path['reachable_goal_states']} goals/{ga_path['total_cases']} cases: "
        f"{ga_path['cost1_cases']} cost1, {ga_path['cost0_cases']} cost0, "
        f"{ga_path['more_than_1_cases']} >1; star vacuous). B: selected optimal-witness "
        "final state recovers all 5 active sites in 1 event, but path6 "
        f"all-reachable has {cb_path['reachable_goal_states']} goals/{cb_path['total_cases']} cases "
        f"{{cost0:{cb_path['cost0_cases']}, cost1:{cb_path['cost1_cases']}, "
        f">1:{cb_path['more_than_1_cases']}, max {cb_path['max_repair_cost']}, "
        f"unrecoverable:{cb_path['unrecoverable_cases']}}} "
        f"(example goal {_compact_list(c_example['goal_state'])} "
        f"disrupt_{c_example['disrupted_site']} needs "
        f"{','.join(c_example['repair_witness'])}). C: selected adaptive "
        f"optimal-witness endpoint has {selection['cost1_cases']} cost-1, "
        f"{selection['cost3_cases']} cost-3 and {selection['unrecoverable_cases']} irrecoverable node-0 "
        f"disruption; all {optimal['total_optimal_endpoints']} optimal endpoints share this "
        f"{selection['cost1_cases']}/{selection['cost3_cases']}/{selection['unrecoverable_cases']} count profile "
        f"({optimal['profile_deviations']} deviations), but have "
        f"{optimal['distinct_repair_action_mapping_count']} distinct repair-action mappings (edges "
        "{01,02,03} node-2 repair activate_02 while activate_12 disabled; "
        "selected path edges {01,12,23} use activate_12); exhaustive "
        f"{adaptive_recovery['reachable_goal_states']} goals/{adaptive_recovery['total_cases']} cases "
        f"{{0:{adaptive_recovery['cost0_cases']},1:{adaptive_recovery['cost1_cases']},"
        f"2:{adaptive_recovery['cost2_cases']},3:{adaptive_recovery['cost3_cases']},"
        f"unrecoverable:{adaptive_recovery['unrecoverable_cases']}}}; exact per-goal comparison of "
        f"{seven['total_seven_site_goals']} reachable seven-site goals: "
        f"{seven['strictly_worse_than_selected']} strictly worse sorted profiles than selected "
        f"{selected_profile}, {seven['equal_to_selected']} equal, "
        f"{seven['strictly_better_than_selected']} better, worst {worst_profile} at edges {worst_edges}."
    )
    lesson = (
        "Selected-witness recovery in 1 event is qualified to the selected "
        "witness final state in A/B; B all-reachable recovery has >1-event "
        "cases. In C the selected witness itself is not one-step "
        f"({selection['cost1_cases']}/{selection['cost3_cases']}/{selection['unrecoverable_cases']}), and exhaustive "
        "per-goal profiles CAN be strictly worse than the selected witness "
        f"({seven['strictly_worse_than_selected']}/{seven['total_seven_site_goals']} seven-site goals strictly worse, "
        f"{seven['equal_to_selected']} equal, {seven['strictly_better_than_selected']} better). Identical "
        f"{selection['cost1_cases']}/{selection['cost3_cases']}/{selection['unrecoverable_cases']} counts across the "
        f"{optimal['total_optimal_endpoints']} optimal endpoints do not imply identical repair actions "
        f"({optimal['distinct_repair_action_mapping_count']} distinct action mappings; edges {{01,02,03}} "
        "node-2 repair activate_02, activate_12 disabled, vs selected "
        "activate_12); never generalize selected-witness repair actions."
    )
    return {"evidence": evidence, "lesson": lesson}


def _bridge_counterexample(
    adaptive_recovery: Mapping[str, Any],
    seven: Mapping[str, Any],
    selection: Mapping[str, Any],
    optimal: Mapping[str, Any],
) -> Dict[str, str]:
    example = adaptive_recovery["example_gt1_witnesses"][0]
    selected_profile = _compact_list(seven["selected_witness_sorted_profile"])
    worst_profile = _compact_list(seven["worst_sorted_profile"])
    worst_edges = _compact_set(seven["worst_profile_example_active_edges"])
    evidence = (
        f"All-reachable adaptive damage recovery: {adaptive_recovery['total_cases']} cases across "
        f"{adaptive_recovery['reachable_goal_states']} reachable goal states "
        f"({adaptive_recovery['cost0_cases']} cost 0, {adaptive_recovery['cost1_cases']} cost 1, "
        f"{adaptive_recovery['cost2_cases']} cost 2, {adaptive_recovery['cost3_cases']} cost 3, "
        f"{adaptive_recovery['unrecoverable_cases']} irrecoverable); example goal "
        f"{_compact_list(example['goal_state'])} {example['damage_event']} -> "
        f"{_compact_list(example['damaged_state'])} requires "
        f"{example['min_repair_events']} events {','.join(example['repair_witness'])}; "
        f"max recoverable cost {adaptive_recovery['max_repair_cost']}. Selected "
        f"optimal-witness endpoint has {selection['cost1_cases']} cost-1, "
        f"{selection['cost3_cases']} cost-3 and 1 irrecoverable node-0 disruption; "
        f"all {optimal['total_optimal_endpoints']} optimal endpoints share the same "
        f"{selection['cost1_cases']}/{selection['cost3_cases']}/{selection['unrecoverable_cases']} count profile "
        f"(deviations={optimal['profile_deviations']}) but have "
        f"{optimal['distinct_repair_action_mapping_count']} distinct repair-action mappings (edges "
        "{01,02,03} node-2 repair activate_02 while activate_12 is "
        "disabled; selected {01,12,23} uses activate_12). Per-goal "
        f"seven-site comparison: {seven['strictly_worse_than_selected']} of "
        f"{seven['total_seven_site_goals']} reachable seven-site goals have strictly worse sorted "
        f"recovery profiles than selected {selected_profile}, "
        f"{seven['equal_to_selected']} equal, {seven['strictly_better_than_selected']} better; "
        f"worst {worst_profile} at edges {worst_edges}."
    )
    lesson = (
        "Uniform one-step recovery is false for family C: bridge-edge "
        f"disruption needs {example['min_repair_events']} events because bond_{{ij}} requires the target "
        "node inactive (disrupt target, bond, reactivate). Selected-witness "
        "adaptive recovery is not one-step; identical counts/profile "
        "signatures across optimal endpoints do not imply identical repair "
        "actions; and exhaustive seven-site per-goal profiles CAN be "
        f"strictly worse than the selected witness ({seven['strictly_worse_than_selected']}/"
        f"{seven['total_seven_site_goals']} strictly worse, {seven['equal_to_selected']} equal, "
        f"{seven['strictly_better_than_selected']} better; worst {worst_profile} at edges "
        f"{worst_edges}). The earlier claim that exhaustive recovery is not "
        "harsher at the per-goal level is refuted."
    )
    return {"evidence": evidence, "lesson": lesson}


def _schedule_dead_end_counterexample(sched: Mapping[str, Any]) -> Dict[str, str]:
    witness = sched["all_scaffold_dead_end_witness"]
    total = sched["path6_length6_terminal_without_disruption_count"]
    endpoints = sched["path6_length6_distinct_endpoint_count"]
    evidence = (
        f"Legal six-event disruption-free growth history {','.join(witness['word'])} "
        f"ends in {_compact_list(witness['final_state'])} "
        f"({witness['final_structure_counts']['scaffold']} scaffolds, "
        f"{witness['final_structure_counts']['role']} roles); enabled non-disruption actions="
        f"{_compact_list(witness['enabled_non_disruption_actions'])}, enabled all actions="
        f"{_compact_list(witness['enabled_all_actions'])}. Exact enumeration of all enabled "
        f"disruption-free six-event path6 words: {total} total, ALL {total} terminal "
        "without disruption (no enabled non-disruption action), "
        f"{sched['path6_length6_goal_failing_count']} fail the organization goal and "
        f"{sched['path6_length6_goal_words_count']} reach it; the "
        f"{sched['path6_length6_all_scaffold_dead_end_count']} all-scaffold dead-end words are only a subset "
        f"of the {sched['path6_length6_goal_failing_count']} failing words (endpoint breakdown: "
        f"{endpoints} endpoints with {total // endpoints} words each, "
        f"{sched['path6_length6_distinct_goal_endpoint_count']} goal endpoints)."
    )
    lesson = (
        "A legal longer growth history can fill every site with scaffold and "
        "eliminate all further non-disruption actions, leaving only disrupt "
        "moves; schedule dependence can dead-end organization. Qualification: "
        "the five all-scaffold dead ends are only a subset; all "
        f"{total} enabled disruption-free six-event path6 histories are "
        f"terminal without disruption, and {sched['path6_length6_goal_failing_count']} fail the "
        f"organization goal ({sched['path6_length6_goal_words_count']} reach it)."
    )
    return {"evidence": evidence, "lesson": lesson}


def _tension_rules_scale(
    adaptive_study: Mapping[str, Any],
    sched: Mapping[str, Any],
    seven: Mapping[str, Any],
    selection: Mapping[str, Any],
) -> str:
    encoding = adaptive_study["site_local_node_colour_encoding"]
    verification = encoding["state_action_verification"]
    return (
        "partially resolved/scoped: explicit cross-topology, rule variant, "
        "representation and scale results with boundary counterexamples; star "
        "obstruction is a graph simple-path limit (max 3 vertices); adaptive "
        "topology has bond/activate necessity boundaries, oriented-bond "
        "boundary, connectivity counterexample, site-local richer node-colour "
        "encoding equivalence "
        f"({verification['total_state_action_pairs']:,} pairs, "
        f"{verification['discrepancies']} discrepancies, max "
        f"{verification['max_changed_node_colours']} node colour changed; "
        "separate registers not intrinsically necessary), all-pairs "
        "potential interaction index vs emergent active links qualification, "
        "and 2(n-1) scale tightness for n=4..7 (exact BFS n=4 and n=5); "
        "condensation organize rule accepts old states 0/1/2 (raw permitted) "
        "and is a cost-model projection boundary; schedule dependence boundary "
        f"is explicit (path6 {sched['path6_goal_words_count']}/"
        f"{sched['path6_enabled_disruption_free_length5_total']} length-5 goal words; "
        f"exact length-6 enumeration "
        f"{sched['path6_length6_terminal_without_disruption_count']}/"
        f"{sched['path6_length6_terminal_without_disruption_count']} terminal without disruption, "
        f"{sched['path6_length6_goal_failing_count']} goal-failing, "
        f"{sched['path6_length6_goal_words_count']} goal-reaching, "
        f"{sched['path6_length6_all_scaffold_dead_end_count']} all-scaffold dead ends as subset); "
        f"adaptive per-goal seven-site profiles: {seven['strictly_worse_than_selected']}/"
        f"{seven['total_seven_site_goals']} strictly worse than selected witness, repair "
        f"actions endpoint-dependent despite identical "
        f"{selection['cost1_cases']}/{selection['cost3_cases']}/"
        f"{selection['unrecoverable_cases']} counts."
    )


def _tension_schedule(sched: Mapping[str, Any]) -> str:
    witness = sched["all_scaffold_dead_end_witness"]
    per = sched["per_topology"]
    return (
        "dispositioned as boundary: results establish existential local "
        "formation under some legal schedules, NOT schedule-independent "
        f"organization. On path6 only {sched['path6_goal_words_count']}/"
        f"{sched['path6_enabled_disruption_free_length5_total']} fully enabled disruption-free "
        f"length-5 words reach the alternating goal; cycle "
        f"{per['cycle']['goal_word_count']}/{per['cycle']['total_enabled_disruption_free_words']}, "
        f"star {per['star']['goal_word_count']}/{per['star']['total_enabled_disruption_free_words']}, "
        f"grid2x3 {per['grid2x3']['goal_word_count']}/"
        f"{per['grid2x3']['total_enabled_disruption_free_words']}. Exact length-6 path6 enumeration: "
        f"{sched['path6_enabled_disruption_free_length6_total']} enabled disruption-free "
        f"six-event words, ALL {sched['path6_length6_terminal_without_disruption_count']} terminal "
        f"without disruption (no enabled non-disruption action remains), "
        f"{sched['path6_length6_goal_failing_count']} fail the organization goal and "
        f"{sched['path6_length6_goal_words_count']} reach it; the "
        f"{sched['path6_length6_all_scaffold_dead_end_count']} all-scaffold dead-end words are only a subset "
        f"(e.g. {','.join(witness['word'])} -> {_compact_list(witness['final_state'])}, "
        "enabled non-disruption actions "
        f"{_compact_list(witness['enabled_non_disruption_actions'])}). Schedule independence is refuted. "
        "Carried question at notes/autonomous_organization/discoveries.md:34-36 "
        "is thus explicitly dispositioned; adaptive graph topologies and "
        "resource-constrained distributed systems remain planned next work."
    )


def _tension_universal(
    adaptive_recovery: Mapping[str, Any],
    sched: Mapping[str, Any],
    seven: Mapping[str, Any],
    selection: Mapping[str, Any],
    optimal: Mapping[str, Any],
    c_recovery: Mapping[str, Any],
) -> str:
    cb_path = c_recovery["path"]
    worst_profile = _compact_list(seven["worst_sorted_profile"])
    worst_edges = _compact_set(seven["worst_profile_example_active_edges"])
    return (
        "scoped: no universal scaffold/catalysis/topology necessity; rules and "
        "topology matter; final adjacency != causal generation (grid2x3 "
        "no-catalyze); condensation not independent mechanism; separate "
        "edge-register sites not intrinsically necessary (richer node-colour "
        "encoding reproduces activation enablement); schedule-independent "
        f"organization false (path6 {sched['path6_goal_words_count']}/"
        f"{sched['path6_enabled_disruption_free_length5_total']} length-5 goal words; "
        f"exact length-6 enumeration "
        f"{sched['path6_length6_terminal_without_disruption_count']}/"
        f"{sched['path6_length6_terminal_without_disruption_count']} terminal without disruption, "
        f"{sched['path6_length6_goal_failing_count']} fail goal, "
        f"{sched['path6_length6_all_scaffold_dead_end_count']} all-scaffold dead-end subset); "
        "selected-witness recovery does not generalize to all reachable goal "
        f"states (A/B selected witness 1 but B path6 {cb_path['more_than_1_cases']} >1 cases; "
        f"C selected witness and all {optimal['total_optimal_endpoints']} optimal endpoints "
        f"{selection['cost1_cases']}/{selection['cost3_cases']}/{selection['unrecoverable_cases']} counts but "
        f"{optimal['distinct_repair_action_mapping_count']} distinct repair-action mappings; C exhaustive "
        f"{adaptive_recovery['reachable_goal_states']} goals/{adaptive_recovery['total_cases']} cases with "
        f"{adaptive_recovery['unrecoverable_cases']} irrecoverable node-0 disruptions and "
        f"{adaptive_recovery['cost3_cases']} cost-3 cases; per-goal seven-site comparison "
        f"{seven['strictly_worse_than_selected']}/{seven['total_seven_site_goals']} strictly worse than "
        f"selected witness, {seven['equal_to_selected']} equal, "
        f"{seven['strictly_better_than_selected']} better, worst {worst_profile} at edges {worst_edges}); "
        "general all-rule/infinite/stochastic theory remains open."
    )


def _scope_statement(
    adaptive_recovery: Mapping[str, Any],
    sched: Mapping[str, Any],
    seven: Mapping[str, Any],
    selection: Mapping[str, Any],
    optimal: Mapping[str, Any],
) -> str:
    selected_profile = _compact_list(seven["selected_witness_sorted_profile"])
    worst_profile = _compact_list(seven["worst_sorted_profile"])
    worst_edges = _compact_set(seven["worst_profile_example_active_edges"])
    scope = seven["all_reachable_scope_distinction"]
    return (
        "Finite deterministic exact local-event systems; no physical/quantum/gravity "
        "claim; family B condensation is a cost-model delayed projection boundary, "
        "not independent mechanism evidence; family C all-pairs complete potential "
        "interaction index is a declared supplied specialization while active "
        "links/topology are emergent; separate edge-register sites are not "
        "intrinsically necessary (site-local richer node-colour encoding "
        "equivalent); schedule dependence boundary explicit (results establish "
        "existential local formation, not schedule-independent organization; "
        f"path6 {sched['path6_goal_words_count']}/"
        f"{sched['path6_enabled_disruption_free_length5_total']} enabled disruption-free "
        "length-5 goal words; exact length-6 path6 enumeration: "
        f"{sched['path6_enabled_disruption_free_length6_total']} enabled disruption-free "
        f"six-event words, ALL {sched['path6_length6_terminal_without_disruption_count']} terminal "
        f"without disruption, {sched['path6_length6_goal_failing_count']} fail the organization goal "
        f"and {sched['path6_length6_goal_words_count']} reach it, with only "
        f"{sched['path6_length6_all_scaffold_dead_end_count']} all-scaffold dead-end words as a subset); "
        "recovery verification method honest: A/B all-reachable reverse BFS exact "
        "all cases plus forward BFS selected examples only, C reverse BFS all "
        f"cases plus exhaustive forward-BFS all {adaptive_recovery['total_cases']} cases "
        f"({adaptive_recovery['recoverable_cases']} recoverable + "
        f"{adaptive_recovery['unrecoverable_cases']} unrecoverable); selected adaptive "
        f"optimal-witness endpoint and all {optimal['total_optimal_endpoints']} optimal endpoints share "
        f"{selection['cost1_cases']} cost-1/{selection['cost3_cases']} cost-3/"
        f"{selection['unrecoverable_cases']} irrecoverable node-0 count profile "
        f"({optimal['profile_deviations']} deviations) but NOT identical repair actions "
        f"({optimal['distinct_repair_action_mapping_count']} distinct action mappings; edges "
        "{01,02,03} node-2 repair activate_02 while activate_12 disabled; "
        "selected {01,12,23} uses activate_12); exhaustive per-goal seven-site "
        f"comparison: {seven['total_seven_site_goals']} reachable seven-site goals, "
        f"{seven['strictly_worse_than_selected']} strictly worse sorted profiles than selected "
        f"{selected_profile}, {seven['equal_to_selected']} equal, "
        f"{seven['strictly_better_than_selected']} better, worst {worst_profile} at edges {worst_edges}; "
        f"the broader {adaptive_recovery['reachable_goal_states']} reachable goals include "
        f"{scope['extra_edge_goal_states']} extra-edge goals and {adaptive_recovery['cost0_cases']} cost-0 cases "
        f"({adaptive_recovery['total_cases']} cases {{0:{adaptive_recovery['cost0_cases']},"
        f"1:{adaptive_recovery['cost1_cases']},2:{adaptive_recovery['cost2_cases']},"
        f"3:{adaptive_recovery['cost3_cases']},unrecoverable:{adaptive_recovery['unrecoverable_cases']}}}, "
        f"{adaptive_recovery['unrecoverable_cases']} irrecoverable node-0 disruptions and "
        f"{adaptive_recovery['cost3_cases']} cost-3 cases); broad stochastic/infinite/general "
        "shared-fabric laws remain future work."
    )


def build_study() -> Dict[str, Any]:
    g = gen.build_study()
    c = con.build_study()
    a = ada.build_study()
    gpath = g["by_graph"]["path"]
    gstar = g["by_graph"]["star"]
    cpath = c["by_graph"]["path"]

    g_ec = {
        graph: _equal_cost_summary(g["by_graph"][graph]["equal_cost_control"])
        for graph in GRAPHS
    }
    c_ec = {
        graph: _equal_cost_summary(c["by_graph"][graph]["equal_cost_control"])
        for graph in GRAPHS
    }
    a_ec = _equal_cost_summary(a["equal_cost_control"])
    g_path_ec = g_ec["path"]
    c_path_ec = c_ec["path"]

    g_consistent = all(
        _ec_key(g_ec[graph]) == _ec_key(g_path_ec)
        for graph in ("path", "cycle", "grid2x3")
    )
    c_consistent = all(_ec_key(c_ec[graph]) == _ec_key(c_path_ec) for graph in GRAPHS)

    g_recovery = {
        graph: _recovery_compact(g["by_graph"][graph]["all_reachable_goal_damage_recovery"])
        for graph in GRAPHS
    }
    c_recovery = {
        graph: _recovery_compact(c["by_graph"][graph]["all_reachable_goal_damage_recovery"])
        for graph in GRAPHS
    }
    adaptive_recovery_raw = a["all_reachable_goal_damage_recovery"]
    adaptive_seven_raw = adaptive_recovery_raw[
        "all_reachable_seven_site_goal_profiles"
    ]
    adaptive_recovery_view = _adaptive_recovery_compact(adaptive_recovery_raw)
    adaptive_selection = a["selected_witness_damage_recovery"]
    adaptive_optimal = a["all_optimal_goal_endpoints_recovery"]
    adaptive_node2_evidence = adaptive_optimal[
        "node2_repair_action_dependence_evidence"
    ]
    encoding = a["site_local_node_colour_encoding"]
    projection_evidence = _condensation_projection_evidence()
    scheduling = g["scheduling_dependence"]
    scheduling_summary = _scheduling_dependence_summary(scheduling)
    g_path_verif = gpath["all_reachable_goal_damage_recovery"].get("verification_method")
    c_path_verif = cpath["all_reachable_goal_damage_recovery"].get("verification_method")
    adaptive_verification = adaptive_recovery_raw.get("verification_method")
    adaptive_refuted = a["refuted_prior_interpretations"]
    c_path_recovery = cpath["all_reachable_goal_damage_recovery"]
    c_path_example = c_path_recovery["example_gt1_witnesses"][0]
    c_example_limit = c_path_recovery.get("example_limit")
    g_witness_sites = len(gpath["witness_final_state_recovery"])
    c_witness_sites = len(cpath["witness_final_state_recovery"])
    verification_block = _verification_method_block(
        gpath["all_reachable_goal_damage_recovery"],
        c_path_recovery,
        adaptive_recovery_raw,
    )
    recovery_boundary_qualification = _shared_recovery_qualification(
        g_recovery,
        c_recovery,
        c_path_example,
        adaptive_recovery_raw,
        adaptive_seven_raw,
        adaptive_selection,
        adaptive_optimal,
        g_witness_sites,
        c_witness_sites,
        c_example_limit,
    )
    shared_recovery_principle = _recovery_principle(
        g_recovery,
        c_recovery,
        c_path_example,
        adaptive_recovery_raw,
        adaptive_seven_raw,
        adaptive_selection,
        adaptive_optimal,
        c_example_limit,
    )
    schedule_boundary_principle = _schedule_boundary_text(scheduling)
    recovery_counterexample = _recovery_counterexample(
        g_recovery,
        c_recovery,
        c_path_example,
        adaptive_recovery_raw,
        adaptive_seven_raw,
        adaptive_selection,
        adaptive_optimal,
    )
    bridge_counterexample = _bridge_counterexample(
        adaptive_recovery_raw,
        adaptive_seven_raw,
        adaptive_selection,
        adaptive_optimal,
    )
    dead_end_counterexample = _schedule_dead_end_counterexample(scheduling)
    tension_rules = _tension_rules_scale(
        a, scheduling, adaptive_seven_raw, adaptive_selection
    )
    tension_schedule = _tension_schedule(scheduling)
    tension_global = _tension_universal(
        adaptive_recovery_raw,
        scheduling,
        adaptive_seven_raw,
        adaptive_selection,
        adaptive_optimal,
        c_recovery,
    )
    scope_text = _scope_statement(
        adaptive_recovery_raw,
        scheduling,
        adaptive_seven_raw,
        adaptive_selection,
        adaptive_optimal,
    )

    return {
        "study": "cross_family_synthesis_autonomous_cumulative_organization",
        "family_A_role_catalyzed_generations": {
            "rule_family": g["rule_summary"],
            "goal": g["goal"],
            "mechanism_classification": "independent_role_catalyzed_generational_scaffold_mechanism",
            "path_intact_min_events": gpath["intact"]["optimal"]["min_events"],
            "path_removed_total_min": gpath["removed"]["total_min"],
            "path_prevented_reachable": gpath["prevented"]["optimal"]["reachable"],
            "first_role_intact": gpath["causal_enablement"]["first_role_intact"]["min_events"],
            "first_role_removed_total": gpath["causal_enablement"]["first_role_removed_total"],
            "star_alternating_goal_reachable": gstar["intact"]["optimal"]["reachable"],
            "star_count_only_min": gstar["count_only_goal"]["optimal"]["min_events"],
            "scale_formula": g["scale"]["principle"],
            "scale_checks": g["scale"]["checks_total"],
            "scale_all_optimal": g["scale"]["all_schedules_optimal"],
            "representation_invariant": g["representation_variant"]["representation_invariant"],
            "selected_witness_final_state_recovery": {
                "witness_all_single_site_recoverable": gpath[
                    "witness_all_single_site_recoverable"
                ],
                "witness_max_repair_cost": gpath["witness_max_repair_cost"],
                "selected_witness_damage_recovery": _selected_witness_profile_summary(
                    gpath["witness_final_state_recovery"]
                ),
                "verification_method": (
                    "Selected-witness final-state active sites are each damaged and "
                    "repaired by exact forward BFS (shortest_to_goal). This is "
                    "separate from the all-reachable computation (reverse BFS exact "
                    "all cases; forward BFS selected examples only)."
                ),
                "qualified_note": (
                    "This refers ONLY to the selected optimal-witness final goal "
                    "state; it is not an all-goal-state claim."
                ),
            },
            "all_reachable_goal_damage_recovery_by_graph": g_recovery,
        },
        "family_B_resource_condensation": {
            "rule_family": c["rule_summary"],
            "mechanism_classification": COST_MODEL_CLASSIFICATION,
            "independent_organizational_mechanism": False,
            "path_intact_min_events": cpath["intact"]["optimal"]["min_events"],
            "path_removed_total_min": cpath["removed"]["total_min"],
            "path_prevented_reachable": cpath["prevented"]["optimal"]["reachable"],
            "first_catalyst_intact": cpath["causal_enablement"]["first_catalyst_intact"]["min_events"],
            "first_role_intact": cpath["causal_enablement"]["first_role_intact"]["min_events"],
            "first_role_removed_total": cpath["causal_enablement"]["first_role_removed_total"],
            "all_topologies_intact_cost6": all(
                c["by_graph"][k]["intact"]["optimal"]["min_events"] == 6 for k in GRAPHS
            ),
            "all_topologies_prevented_unreachable": all(
                c["by_graph"][k]["prevented"]["optimal"]["reachable"] is False for k in GRAPHS
            ),
            "all_topologies_removed_total9": all(
                c["by_graph"][k]["removed"]["total_min"] == 9 for k in GRAPHS
            ),
            "scale_formula": c["scale"]["principle"],
            "scale_checks": c["scale"]["checks_total"],
            "scale_all_optimal": c["scale"]["all_schedules_optimal"],
            "selected_witness_final_state_recovery": {
                "witness_all_single_site_recoverable": cpath[
                    "witness_all_single_site_recoverable"
                ],
                "witness_max_repair_cost": cpath["witness_max_repair_cost"],
                "selected_witness_damage_recovery": _selected_witness_profile_summary(
                    cpath["witness_final_state_recovery"]
                ),
                "verification_method": (
                    "Selected-witness final-state active sites are each damaged and "
                    "repaired by exact forward BFS (shortest_to_goal). This is "
                    "separate from the all-reachable computation (reverse BFS exact "
                    "all cases; forward BFS selected examples only)."
                ),
                "qualified_note": (
                    "This refers ONLY to the selected optimal-witness final goal "
                    "state; all-reachable goal damage recovery has >1-event cases."
                ),
            },
            "all_reachable_goal_damage_recovery_by_graph": c_recovery,
        },
        "family_C_adaptive_topology_network": {
            "rule_family": a["rule_summary"],
            "goal": a["goal"],
            "mechanism_classification": "distinct_autonomous_topology_register_mechanism",
            "independent_organizational_mechanism": True,
            "isomorphic_to_site_color_baselines": False,
            "isomorphic_to_site_color_baselines_note": (
                "False means the adaptive mechanism is not isomorphic to the "
                "specific family A/B baseline rule families (different rule table, "
                "causal role and goal); it does NOT mean the world cannot be "
                "encoded with site-local node colours. A site-local richer "
                "node-colour encoding exists and is exactly equivalent."
            ),
            "separate_edge_register_sites_intrinsically_necessary": False,
            "site_local_richer_node_colour_encoding_equivalent": True,
            "potential_interaction_structure": a["potential_interaction_structure"],
            "potential_interaction_structure_lesson": a[
                "potential_interaction_structure_lesson"
            ],
            "emergent_active_links": a["emergent_active_links"],
            "representation_claim": encoding["claim"],
            "representation_refuted_claim": encoding["refuted_claim"],
            "site_local_node_colour_encoding": encoding,
            "distinctness_evidence": (
                "The substantive distinction from the specific family A/B baseline "
                "rule families is causal-accessibility enablement by autonomously "
                "formed links, not the existence of separate edge-register sites. "
                "In the baseline representation bond_{ij} writes edge register "
                "e_{ij}; activate_{ij} reads node i and e_{ij} and writes node j. "
                "An explicit site-local richer node-colour encoding (each node "
                "colour packs own activity plus incident/incoming edge bits; edge "
                "e_{ij} stored at target node j) reproduces all 22,528 state/action "
                "pairs with 0 discrepancies, at most 1 node colour changed, and "
                "preserved enabled/transition/goal semantics; separate edge-register "
                "sites are NOT intrinsically necessary. Before any bond event no "
                "activate event is enabled and at most node 0 is active; each "
                "persistent bond enables activation of a previously inactive node; "
                "disabling bond or activate makes the goal unreachable. The "
                "all-pairs complete potential interaction index is a declared "
                "supplied specialization; active links/topology are emergent. This "
                "remains distinct from the specific scaffold/catalyst/role baseline "
                "rule families."
            ),
            "n": a["n"],
            "site_layout": a["site_layout"],
            "n4_intact_min_events": a["intact"]["optimal"]["min_events"],
            "n4_intact_witness": a["intact"]["optimal"]["witness"],
            "n4_path_witness": a["intact"]["path_witness"],
            "n4_path_witness_cost": a["intact"]["path_witness_cost"],
            "n4_prevented_reachable": a["prevented"]["optimal"]["reachable"],
            "n4_removed_total_min": a["removed"]["total_min"],
            "n4_removed_post_equals_initial": a["removed"]["post_equals_initial"],
            "n4_equal_cost_retained_post_goal_min": a["equal_cost_control"][
                "retained_post_goal_min"
            ],
            "n4_equal_cost_retained_post_active_edges": a["equal_cost_control"][
                "retained_post_active_edges"
            ],
            "n4_equal_cost_retained_post_active_nodes": a["equal_cost_control"][
                "retained_post_active_nodes"
            ],
            "n4_equal_cost_removed_post_equals_initial": a["equal_cost_control"][
                "removed"
            ]["post_equals_initial"],
            "n4_equal_cost_removed_post_goal_min": a["equal_cost_control"][
                "removed_post_goal_min"
            ],
            "n4_equal_cost_retained_total_min": a["equal_cost_control"][
                "retained_total_min"
            ],
            "n4_equal_cost_removed_total_min": a["equal_cost_control"][
                "removed_total_min"
            ],
            "n4_equal_cost_matched_budget": a["equal_cost_control"][
                "matched_equal_prefix_budget"
            ],
            "n4_matched_budget_retained_success": a["equal_cost_control"][
                "goal_success_at_matched_budget"
            ]["retained"],
            "n4_matched_budget_removed_success": a["equal_cost_control"][
                "goal_success_at_matched_budget"
            ]["removed"],
            "n4_noop_total_min": a["equal_cost_control"]["noop_total_min"],
            "n4_noop_equals_removed_total": a["equal_cost_control"][
                "noop_equals_removed_total"
            ],
            "no_activation_before_edge_formation": a["causal_accessibility"][
                "no_activation_before_edge_formation"
            ],
            "each_new_persistent_edge_enables_activation": a["causal_accessibility"][
                "each_new_persistent_edge_enables_activation"
            ],
            "bond_disabled_goal_reachable": a["rule_variants"]["bond_disabled"][
                "goal_reachable"
            ],
            "activate_disabled_goal_reachable": a["rule_variants"][
                "activate_disabled"
            ]["goal_reachable"],
            "scale_formula": a["scale"]["min_events_formula"],
            "scale_principle": a["scale"]["principle"],
            "scale_checks": a["scale"]["checks_total"],
            "scale_all_optimal": a["scale"]["all_schedules_optimal"],
            "scale_n_values": [row["n"] for row in a["scale"]["rows"]],
            "exact_n4_bfs_min_events": a["scale"]["exact_n4_bfs_check"]["min_events"],
            "exact_n4_bfs_matches": a["scale"]["exact_n4_bfs_check"]["matches"],
            "state_space_size_n4": a["site_layout"]["state_space_size"],
            "all_reachable_goal_damage_recovery": adaptive_recovery_view,
            "all_reachable_seven_site_goal_profiles": adaptive_recovery_view[
                "all_reachable_seven_site_goal_profiles"
            ],
            "selected_witness_damage_recovery": adaptive_selection,
            "all_optimal_goal_endpoints_recovery": adaptive_optimal,
            "node2_repair_action_dependence_evidence": adaptive_node2_evidence,
            "recovery_verification_method": adaptive_verification,
            "refuted_prior_interpretations": a["refuted_prior_interpretations"],
        },
        "recovery_boundary_comparison": {
            "family_A_role_catalyzed_generations": {
                "principle": (
                    "Selected optimal-witness final state (5 active structure sites) "
                    "recovers every active site in 1 event (forward BFS). All "
                    "reachable goal-state damage cases recover within <=1 event on "
                    "path/cycle/grid2x3: path 25 goals/137 cases {cost0:20, cost1:117, "
                    ">1:0, unrecoverable:0}; cycle 44 goals/240 cases; grid2x3 54 "
                    "goals/294 cases; max repair cost 1; 0 unrecoverable; star family "
                    "A alternating goal is vacuous (0 goals/0 cases). Verification: "
                    "reverse BFS exact all cases; forward BFS only on selected "
                    "examples (A has 0 >1 examples) plus selected-witness active "
                    "sites; no exhaustive all-case forward-BFS claim for A."
                ),
                "by_graph": g_recovery,
                "all_recover_in_1": True,
                "selected_witness": _selected_witness_profile_summary(
                    gpath["witness_final_state_recovery"]
                ),
                "all_reachable_summary": {
                    graph: {
                        "reachable_goal_states": g_recovery[graph]["reachable_goal_states"],
                        "total_cases": g_recovery[graph]["total_cases"],
                        "cost0_cases": g_recovery[graph]["cost0_cases"],
                        "cost1_cases": g_recovery[graph]["cost1_cases"],
                        "more_than_1_cases": g_recovery[graph]["more_than_1_cases"],
                        "unrecoverable_cases": g_recovery[graph]["unrecoverable_cases"],
                        "max_repair_cost": g_recovery[graph]["max_repair_cost"],
                        "all_recover_in_1": g_recovery[graph]["all_recover_in_1"],
                    }
                    for graph in GRAPHS
                },
                "verification_method": g_path_verif,
            },
            "family_B_resource_condensation": {
                "principle": (
                    "Selected optimal-witness final state (5 active structure sites) "
                    "recovers every active site in 1 event (forward BFS, max repair "
                    "cost 1). All-reachable path6: 105 reachable goal states, 560 "
                    "cases {cost0:120, cost1:387, >1:53, max repair cost 3, "
                    "unrecoverable:0}; cycle 610 cases/34 >1, star 610/114, grid2x3 "
                    "660/20; all four graphs have >1-event cases with max repair cost "
                    "3. Verification: reverse BFS exact all cases; forward BFS only on "
                    "selected example_gt1_witnesses (up to example_limit=5 selected >1 "
                    "examples) plus selected-witness active sites; no exhaustive "
                    "all-case forward-BFS claim for B."
                ),
                "by_graph": c_recovery,
                "path6_cost0_cases": c_recovery["path"]["cost0_cases"],
                "path6_cost1_cases": c_recovery["path"]["cost1_cases"],
                "path6_total_cases": c_recovery["path"]["total_cases"],
                "path6_more_than_1_cases": c_recovery["path"]["more_than_1_cases"],
                "path6_unrecoverable_cases": c_recovery["path"]["unrecoverable_cases"],
                "path6_reachable_goal_states": c_recovery["path"]["reachable_goal_states"],
                "path6_max_repair_cost": c_recovery["path"]["max_repair_cost"],
                "selected_witness": _selected_witness_profile_summary(
                    cpath["witness_final_state_recovery"]
                ),
                "verification_method": c_path_verif,
            },
            "family_C_adaptive_topology_n4": _family_c_recovery_boundary(
                a,
                adaptive_recovery_raw,
                adaptive_recovery_view,
                adaptive_seven_raw,
                adaptive_selection,
                adaptive_optimal,
                adaptive_node2_evidence,
                adaptive_verification,
            ),
            "verification_method": verification_block,
            "refuted_prior_interpretations": adaptive_refuted,
            "shared_principle_qualification": recovery_boundary_qualification,
        },
        "scheduling_dependence": scheduling,
        "scheduling_dependence_summary": scheduling_summary,
        "carried_question_dispositions": {
            "notes/autonomous_organization/discoveries.md:34-36": scheduling[
                "carried_question_disposition"
            ],
        },
        "recovery_verification_method": verification_block,
        "refuted_prior_interpretations": adaptive_refuted,
        "prior_interpretation_refuted": adaptive_refuted,
        "condensation_cost_model_boundary": projection_evidence,
        "equal_cost_control": {
            "idle_site": 5,
            "family_A_role_catalyzed_generations": {
                **{k: g_path_ec[k] for k in _EC_FIELDS},
                "path_cycle_grid_consistent": g_consistent,
                "star_matched_equal_prefix_budget": g_ec["star"][
                    "matched_equal_prefix_budget"
                ],
                "star_note": (
                    "star6 alternating length4 goal is unreachable because star6 has "
                    "no 4-vertex simple path (max simple path 3 vertices), so its "
                    "equal-cost remaining/total/matched values are null; the star "
                    "role-scaffold adjacency witness shows roles can still neighbor "
                    "newly catalyzed scaffolds."
                ),
                "per_graph": g_ec,
                "lesson": g_path_ec["lesson"],
            },
            "family_B_resource_condensation": {
                **{k: c_path_ec[k] for k in _EC_FIELDS},
                "all_four_graphs_consistent": c_consistent,
                "per_graph": c_ec,
                "lesson": c_path_ec["lesson"],
            },
            "family_C_adaptive_topology_network": {
                **{k: a_ec[k] for k in _EC_FIELDS},
                "per_graph": {"n4": a_ec},
                "note": (
                    "Single n=4 adaptive topology-register world with idle off edge "
                    "register 23 at site 9: retained prefix [bond_01, disrupt_edge_23] "
                    "leaves active edge e01 (active_edges="
                    f"{a['equal_cost_control']['retained_post_active_edges']}, "
                    "active_nodes="
                    f"{a['equal_cost_control']['retained_post_active_nodes']}); removed prefix "
                    "[bond_01, disrupt_edge_01] returns to initial; matched budget 7 "
                    "separates them; no-op initial control has total 8 equal to removed total."
                ),
                "lesson": a_ec["lesson"],
            },
            "lesson": (
                "Equal-cost intervention controls hold prefix cost fixed and compare "
                "retaining the formed structure (idle disrupt on a vacant/off site) "
                "with removing it and with a no-op initial control. Generational "
                "path/cycle/grid: retained post remaining "
                f"{g_path_ec['retained_post_goal_min']} vs removed "
                f"{g_path_ec['removed_post_goal_min']}; retained total "
                f"{g_path_ec['retained_total_min']} vs removed "
                f"{g_path_ec['removed_total_min']}; matched budget "
                f"{g_path_ec['matched_equal_prefix_budget']} retained success="
                f"{g_path_ec['retained_goal_success_at_matched_budget']} removed "
                f"success={g_path_ec['removed_goal_success_at_matched_budget']}; "
                f"no-op total {g_path_ec['noop_total_min']} equals removed total. "
                "Condensation all four graphs: retained post remaining "
                f"{c_path_ec['retained_post_goal_min']} vs removed "
                f"{c_path_ec['removed_post_goal_min']}; retained total "
                f"{c_path_ec['retained_total_min']} vs removed "
                f"{c_path_ec['removed_total_min']}; matched budget "
                f"{c_path_ec['matched_equal_prefix_budget']} retained success="
                f"{c_path_ec['retained_goal_success_at_matched_budget']} removed "
                f"success={c_path_ec['removed_goal_success_at_matched_budget']}; "
                f"no-op total {c_path_ec['noop_total_min']} equals removed total. "
                "Adaptive topology n=4: retained post remaining "
                f"{a_ec['retained_post_goal_min']} vs removed "
                f"{a_ec['removed_post_goal_min']}; retained total "
                f"{a_ec['retained_total_min']} vs removed "
                f"{a_ec['removed_total_min']}; matched budget "
                f"{a_ec['matched_equal_prefix_budget']} retained success="
                f"{a_ec['retained_goal_success_at_matched_budget']} removed "
                f"success={a_ec['removed_goal_success_at_matched_budget']}; "
                f"no-op total {a_ec['noop_total_min']} equals removed total. "
                "Each difference is attributable to the causal intervention on the "
                "formed structure, not to prefix cost or event type."
            ),
        },
        "shared_principles": [
            (
                "Distinct tested mechanisms: family A (role-catalyzed generational "
                "scaffold/role organization) and family C (adaptive topology-register "
                "autonomous edge formation) are treated as distinct mechanisms from "
                "the specific baseline rule families; family C's substantive "
                "structure is causal-accessibility enablement by autonomously formed "
                "links. A site-local richer node-colour encoding reproduces all "
                "22,528 state/action pairs with 0 discrepancies and max 1 node colour "
                "changed, so separate edge-register sites are NOT intrinsically "
                "necessary. Family B (resource condensation) is explicitly classified "
                "as cost_model_boundary_delayed_projection, NOT an independent "
                "organizational mechanism: projecting DOUBLE->vacant and catalyst/role "
                "-> scaffold/role reproduces the non-catalyze generational reachable "
                "transition relation on all four graphs, and every non-empty "
                "organization count profile costs exactly one additional event."
            ),
            (
                "Autonomous onset: no scaffold/catalyst/role or active edge/topology "
                "is supplied or installed; family A/B nucleate persistent structure "
                "from local raw interactions and family C forms active links "
                "autonomously from node activity via uniform local bond events. "
                "Qualification: family C's all-pairs complete potential interaction "
                "index (edge registers and bond/activate/disrupt_edge events indexed "
                "over every node pair i<j, with supplied read-index/action structure) "
                "is a declared supplied specialization; active links/topology are "
                "emergent."
            ),
            (
                "Potential interaction index vs emergent active links: for family C "
                "record potential_interaction_structure=all_pairs_complete_supplied "
                "separately from emergent_active_links (which edge registers become "
                "active during a run and alter causal accessibility); active "
                "links/topology are emergent while the all-pairs potential "
                "interaction index is a declared supplied specialization, so do not "
                "claim fixed graph topology absent without this qualification."
            ),
            (
                "Cumulative organization: intact family A histories write increasingly "
                "many distinct persistent structure sites (alternating chain), family C "
                "histories write increasingly many active node and edge-register sites "
                "(n=4: 1->2->...->7 active sites along the 6-event path witness), and "
                "family B retains its exact catalyst+role growth data as a delayed "
                "projection boundary rather than separate mechanism evidence. This is "
                "existential local formation under chosen legal schedules, NOT "
                "schedule-independent organization: schedule dependence is an explicit "
                "boundary below."
            ),
            (
                "Matched intact/prevented/removed: family A path/cycle/grid2x3 intact 5, "
                "prevented unreachable, removed total 7; family B path/cycle/star/grid2x3 "
                "intact 6, prevented unreachable, removed total 9 (kept as delayed-"
                "projection data); family C n=4 intact 6, prevented (no active node) "
                "unreachable, removed prefix [bond_01,disrupt_edge_01] returns to "
                "initial and total min 8. Equal-cost intervention controls (equal "
                "prefix cost): generational retained remaining 4/total 6 vs removed "
                "5/total 7 (matched budget 6); condensation retained 4/total 7 vs "
                "removed 6/total 9 (matched budget 7); adaptive topology retained "
                "remaining 5/total 7 vs removed 6/total 8 (matched budget 7, retained "
                "succeeds, removed fails); no-op initial control totals equal the "
                "removed totals (7, 9, 8). Star exception in family A: alternating "
                "length4 goal unreachable (star6 has no 4-vertex simple path, max "
                "simple path 3 vertices), not because roles cannot neighbor scaffolds "
                "(star_role_scaffold_adjacency_witness: role0 neighbors newly "
                "catalyzed scaffold3, chain length3 [1,0,3], chain length4 None); "
                "condensation pattern holds on all four fabrics including star."
            ),
            (
                "Structure enables further organization: family A first role cost is "
                "lower intact than total after removal on all tested fabrics and "
                "prevented role is unreachable; family B same data as delayed "
                "projection; family C causal accessibility is exact: no activate event "
                "is enabled and at most node 0 is active in any state reachable "
                "without a bond event, while each persistent bond event enables "
                "activation of a previously inactive node (bond_01->node1, "
                "bond_12->node2, bond_23->node3)."
            ),
            shared_recovery_principle,
            schedule_boundary_principle,
            (
                "Cross-topology boundary: condensation counts invariant across "
                "path/cycle/star/grid as delayed projection data; generational "
                "alternating-chain goal blocked on star due to absence of a 4-vertex "
                "simple path (max 3 vertices) while count-only goal reachable in 5 "
                "events; grid2x3 reaches the alternating goal in 5 events with catalyze "
                "disabled (intact_no_catalyze_grid witness nucleate_1,grow_0,grow_3,"
                "role_2,role_4), so final adjacency does not establish causal "
                "generation by catalysis. Adaptive topology connectivity clause is "
                "load-bearing: a reachable state with all 4 nodes active and 3 active "
                "edges is not a goal when node 3 is isolated (triangle on 0,1,2 after "
                "disrupt_edge_03)."
            ),
            (
                "Scale/lower-bound: one-site-write local first-writer bound k new "
                "structure sites >= k events; verified explicit schedules are tight for "
                "generational minimum events max(L,5) (24 path/cycle checks over even "
                "L in {4,6,8} and n>=max(L,5), exact n=6 BFS 5 for L=4 and 6 for L=6), "
                "condensation k+r+1 (189 checks, exact n=6 BFS matches; exact data "
                "kept), and adaptive topology 2(n-1) for n=4,5,6,7 (4/4 schedules "
                "optimal, exact n=4 BFS over 1024 states min 6 and n=5 BFS min 8)."
            ),
            (
                "Representation equivalence: generational symbolic relabeling is "
                "invariant (min 5, witness preserved); family C has an explicit "
                "site-local richer node-colour encoding (4 node-colour sites, "
                "alphabets 2/4/8/16, edge bits packed at target endpoints, 22 actions) "
                "that reproduces all 22,528 state/action pairs with 0 discrepancies, "
                "enabled/transition/goal semantics preserved, and max 1 node colour "
                "changed per transition; separate edge-register sites are therefore "
                "NOT intrinsically necessary, while the adaptive rule family remains "
                "distinct from the specific family A/B baselines."
            ),
            (
                "Rule boundaries/counterexamples: thresholds, missing growth/"
                "organization, and disruption change costs/necessity; family C bond "
                "disabled and activate disabled both make the goal unreachable "
                "(states explored 2 and 16), and the declared i<j orientation makes "
                "only-highest-index initial activity unreachable. Condensation organize "
                "explicitly accepts old states 0/1/2 (vacant/raw/double; raw "
                "permitted; organize_allowed_old_states=[0,1,2]). Direct raw-role "
                "boundary preserved from parent notes/autonomous_organization/claims.tsv "
                "AA-06 (not retested here). Condensation is a cost-model delayed "
                "projection boundary, not a separate mechanism."
            ),
        ],
        "counterexamples": [
            {
                "name": "condensation_delayed_projection_not_independent_mechanism",
                "evidence": (
                    "DOUBLE->vacant, catalyst->scaffold, role->role projection makes "
                    "projected reachable states equal on all four graphs and projected "
                    "transition edges equal the generational no-catalyze relation "
                    "(6661/8866/8788/9828 edges path/cycle/star/grid2x3); full "
                    "generational has extra catalyze transitions (623/756/709/733); "
                    "all 27 non-empty organization count profiles cost exactly +1 "
                    "condensation event and goal min is 6 vs 5."
                ),
                "lesson": (
                    "Condensation is a cost-model boundary/delayed projection of the "
                    "non-catalyze generational rule core, not independent evidence of "
                    "a distinct organizational mechanism."
                ),
            },
            {
                "name": "recovery_selected_witness_does_not_generalize",
                **recovery_counterexample,
            },
            {
                "name": "adaptive_topology_bond_disabled_unreachable",
                "evidence": (
                    "n=4 allow_bond=False: goal unreachable, min_events None, states "
                    "explored 2; no edge register can turn on."
                ),
                "lesson": (
                    "Autonomous edge formation is necessary for connectivity and node "
                    "activation under this rule family."
                ),
            },
            {
                "name": "adaptive_topology_activate_disabled_unreachable",
                "evidence": (
                    "n=4 allow_activate=False: goal unreachable, min_events None, states "
                    "explored 16; node 0 bonds edges but no other node becomes active."
                ),
                "lesson": (
                    "Edge formation alone is insufficient; propagation along formed "
                    "edges is required."
                ),
            },
            {
                "name": "adaptive_topology_edge_count_not_connectivity",
                "evidence": (
                    "Reachable word bond_01,activate_01,bond_12,bond_02,activate_02,"
                    "bond_03,activate_03,disrupt_edge_03 gives all nodes active and "
                    "3 active edges (>=n-1) but triangle {01,02,12} isolates node 3: "
                    "connected=False, goal=False."
                ),
                "lesson": (
                    "The goal's spanning connectivity clause is load-bearing; edge "
                    "count alone is insufficient."
                ),
            },
            {
                "name": "adaptive_topology_oriented_bond_rule_boundary",
                "evidence": (
                    "n=4 initial only node 3 active: i<j bond rule has no enabled bond "
                    "event (no higher-index inactive target), goal unreachable, states "
                    "explored 2."
                ),
                "lesson": (
                    "The declared lower-index-to-higher-index bond orientation is a scope "
                    "boundary of this rule family; initial node 0 is required for the "
                    "scale schedules."
                ),
            },
            {
                "name": "separate_edge_register_sites_not_intrinsically_necessary",
                "evidence": (
                    "A site-local richer node-colour encoding (node colours pack own "
                    "activity plus incoming edge bits; edge e_{ij} stored at target "
                    "node j; 4 sites with alphabets 2/4/8/16; 22 actions) reproduces "
                    "all 22,528 state/action pairs with 0 discrepancies, max 1 node "
                    "colour changed, and preserved enabled/transition/goal semantics; "
                    "the earlier claim that no colour update on nodes alone reproduces "
                    "activation enablement is refuted."
                ),
                "lesson": (
                    "Separate edge-register sites are not intrinsically necessary; the "
                    "distinction from the specific family A/B baselines rests on the "
                    "rule structure and causal-accessibility enablement by autonomously "
                    "formed active links, not on separate registers."
                ),
            },
            {
                "name": "adaptive_node_0_disruption_irrecoverable",
                "evidence": (
                    "All 38 reachable adaptive goal states: disrupt_node_0 is "
                    "irrecoverable in 38/296 damage cases (one per goal state); "
                    "the selected optimal-witness endpoint and all 6 optimal endpoints "
                    "also have node-0 disruption irrecoverable (1 of 7 active sites "
                    "each); node 0 has no lower-index source and no event sets node 0 "
                    "active once inactive; exhaustive check over states with node 0 "
                    "inactive finds no activating event."
                ),
                "lesson": (
                    "The declared i<j orientation makes node-0 activity a one-way "
                    "recovery boundary: the adaptive goal is unreachable after node-0 "
                    "disruption under these rules, including for the selected optimal "
                    "witness endpoint."
                ),
            },
            {
                "name": "adaptive_bridge_edge_disruption_requires_three_events",
                **bridge_counterexample,
            },
            {
                "name": "schedule_dependence_path6_only_10_of_80_words_reach_goal",
                "evidence": (
                    "Path6 intact initial state [1,0,1,0,0,0]: 80 fully enabled "
                    "disruption-free length-5 words, only 10 reach the alternating "
                    "goal (70 fail); per topology path 10/80, cycle 26/256, star "
                    "0/1920, grid2x3 172/1040. Goal example "
                    "nucleate_1,grow_0,role_2,catalyze_3,role_4 -> [2,2,3,2,3,0]; "
                    "failing example nucleate_1,grow_0,grow_2,grow_3,grow_4 -> "
                    "[2,2,2,2,2,0]."
                ),
                "lesson": (
                    "Existential local formation under one legal schedule does not "
                    "imply schedule-independent organization; the carried scheduling "
                    "question (notes/autonomous_organization/discoveries.md:34-36) "
                    "is dispositioned as a boundary and schedule independence is "
                    "refuted."
                ),
            },
            {
                "name": "schedule_dead_end_all_scaffold_no_non_disruption_action",
                **dead_end_counterexample,
            },
        ],
        "tensions_resolved_scoped": {
            "autonomous_vs_supplied": (
                "resolved with qualification: family A/B structures arise from uniform "
                "local rules and initial raw monomers; family C forms active links "
                "from node activity with all edge registers initially off (no active "
                "topology is supplied). Family C's all-pairs complete potential "
                "interaction index (edge registers and events for every unordered pair "
                "i<j plus read-index/action structure) is a declared supplied "
                "specialization; active links/topology are emergent. Disruption/"
                "disrupt_edge are uniform local events, not supply/install. Fixed "
                "graph topology is not claimed absent without this qualification."
            ),
            "intact_prevented_removed": (
                "resolved on path/cycle/grid2x3 in family A and all four fabrics in "
                "family B (kept as delayed-projection data), and for n=4 in family C "
                "(intact 6, prevented unreachable, removed total 8). Equal-cost "
                "intervention controls hold prefix cost fixed: generational retained "
                "remaining4/total6/success at budget6 vs removed5/7/fail; condensation "
                "retained4/7/success at budget7 vs removed6/9/fail; adaptive retained "
                "5/7/success at budget7 vs removed6/8/fail; no-op totals 7, 9, 8 equal "
                "the removed totals. Star generational alternating-chain exception "
                "recorded (no 4-vertex simple path, not lack of role-scaffold adjacency)."
            ),
            "cumulative_not_isolated": (
                "resolved for the distinct mechanisms: family A 5-event alternating "
                "chain on path/cycle/grid and 6-event adaptive topology path witness "
                "activating 4 nodes and 3 persistent edges (7 active sites); family B's "
                "6-event catalyst+role growth is exact data but classified as a delayed "
                "projection of the non-catalyze generational core, not independent "
                "mechanism evidence. Star family A alternating goal is a recorded "
                "boundary; grid2x3 no-catalyze reaches the alternating goal in 5 events."
            ),
            "rules_topology_representation_scale": tension_rules,
            "scheduling_dependence_boundary": tension_schedule,
            "universal_necessity": tension_global,
            "physical_lifts": (
                "unclaimed: no relativity/quantum/gravity/agency/selection claims; finite "
                "deterministic local-event theory only."
            ),
        },
        "scope": scope_text,
    }
