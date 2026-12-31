"""Stage-1 cross-family synthesis and adversarial comparison.

Includes equal-cost retained/removed/no-op intervention controls for both
families, the corrected star6 role-scaffold adjacency/path-obstruction result,
the grid2x3 no-catalyze control, and the explicit condensation organize rule
(old states 0/1/2 accepted, raw 1 permitted).
"""
from __future__ import annotations
from pathlib import Path
from typing import Any, Dict
import generational_organization as gen
import resource_condensation as con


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


def build_study() -> Dict[str, Any]:
    g = gen.build_study()
    c = con.build_study()
    gpath = g["by_graph"]["path"]; gstar = g["by_graph"]["star"]
    cpath = c["by_graph"]["path"]
    graphs = ("path", "cycle", "star", "grid2x3")
    g_ec = {graph: _equal_cost_summary(g["by_graph"][graph]["equal_cost_control"]) for graph in graphs}
    c_ec = {graph: _equal_cost_summary(c["by_graph"][graph]["equal_cost_control"]) for graph in graphs}
    g_path = g_ec["path"]
    c_path = c_ec["path"]
    g_consistent = all(
        _ec_key(g_ec[graph]) == _ec_key(g_path) for graph in ("path", "cycle", "grid2x3")
    )
    c_consistent = all(_ec_key(c_ec[graph]) == _ec_key(c_path) for graph in graphs)
    return {
        "study": "cross_family_synthesis_autonomous_cumulative_organization",
        "family_A_role_catalyzed_generations": {
            "rule_family": g["rule_summary"],
            "goal": g["goal"],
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
        },
        "family_B_resource_condensation": {
            "rule_family": c["rule_summary"],
            "path_intact_min_events": cpath["intact"]["optimal"]["min_events"],
            "path_removed_total_min": cpath["removed"]["total_min"],
            "path_prevented_reachable": cpath["prevented"]["optimal"]["reachable"],
            "first_catalyst_intact": cpath["causal_enablement"]["first_catalyst_intact"]["min_events"],
            "first_role_intact": cpath["causal_enablement"]["first_role_intact"]["min_events"],
            "first_role_removed_total": cpath["causal_enablement"]["first_role_removed_total"],
            "all_topologies_intact_cost6": all(c["by_graph"][k]["intact"]["optimal"]["min_events"] == 6 for k in ("path","cycle","star","grid2x3")),
            "all_topologies_prevented_unreachable": all(c["by_graph"][k]["prevented"]["optimal"]["reachable"] is False for k in ("path","cycle","star","grid2x3")),
            "all_topologies_removed_total9": all(c["by_graph"][k]["removed"]["total_min"] == 9 for k in ("path","cycle","star","grid2x3")),
            "scale_formula": c["scale"]["principle"],
            "scale_checks": c["scale"]["checks_total"],
            "scale_all_optimal": c["scale"]["all_schedules_optimal"],
        },
        "equal_cost_control": {
            "idle_site": 5,
            "family_A_role_catalyzed_generations": {
                **{k: g_path[k] for k in _EC_FIELDS},
                "path_cycle_grid_consistent": g_consistent,
                "star_matched_equal_prefix_budget": g_ec["star"]["matched_equal_prefix_budget"],
                "star_note": (
                    "star6 alternating length4 goal is unreachable because star6 has "
                    "no 4-vertex simple path (max simple path 3 vertices), so its "
                    "equal-cost remaining/total/matched values are null; the star "
                    "role-scaffold adjacency witness shows roles can still neighbor "
                    "newly catalyzed scaffolds."
                ),
                "per_graph": g_ec,
                "lesson": g_path["lesson"],
            },
            "family_B_resource_condensation": {
                **{k: c_path[k] for k in _EC_FIELDS},
                "all_four_graphs_consistent": c_consistent,
                "per_graph": c_ec,
                "lesson": c_path["lesson"],
            },
            "lesson": (
                "Equal-cost intervention controls hold prefix cost fixed and "
                "compare retaining the formed structure (idle disrupt on vacant "
                "site 5) with removing it (disrupt the seed) and with a no-op "
                "initial control. Generational path/cycle/grid: retained post "
                f"remaining {g_path['retained_post_goal_min']} vs removed "
                f"{g_path['removed_post_goal_min']}; retained total "
                f"{g_path['retained_total_min']} vs removed "
                f"{g_path['removed_total_min']}; at matched equal-prefix budget "
                f"{g_path['matched_equal_prefix_budget']} retained success="
                f"{g_path['retained_goal_success_at_matched_budget']} and removed "
                f"success={g_path['removed_goal_success_at_matched_budget']}; "
                f"no-op total {g_path['noop_total_min']} equals removed total. "
                "Condensation all four graphs: retained post remaining "
                f"{c_path['retained_post_goal_min']} vs removed "
                f"{c_path['removed_post_goal_min']}; retained total "
                f"{c_path['retained_total_min']} vs removed "
                f"{c_path['removed_total_min']}; at matched equal-prefix budget "
                f"{c_path['matched_equal_prefix_budget']} retained success="
                f"{c_path['retained_goal_success_at_matched_budget']} and removed "
                f"success={c_path['removed_goal_success_at_matched_budget']}; "
                f"no-op total {c_path['noop_total_min']} equals removed total. "
                "The difference is attributable to the causal intervention on the "
                "formed structure, not to prefix cost or event type."
            ),
        },
        "shared_principles": [
            "Autonomous onset: no scaffold/catalyst/role is supplied or installed; local raw interactions alone nucleate persistent structure.",
            "Cumulative organization: intact histories write increasingly many distinct persistent structure sites (generational alternating chain / condensation catalysts+roles), not a static or noisy scalar.",
            (
                "Matched intact/prevented/removed on path/cycle/grid2x3 in both families (and on star in condensation): intact reaches goal at minimum budget, prevented single-raw world is unreachable at any budget, removed world returns to initial after local disruption and requires extra total budget; matched-budget removal fails. "
                "Equal-cost intervention control (idle vacant site 5, equal prefix cost): generational retained post remaining 4 vs removed 5 (retained total 6 vs removed 7; matched budget 6 retained succeeds, removed fails) and condensation retained post remaining 4 vs removed 6 (retained total 7 vs removed 9; matched budget 7 retained succeeds, removed fails); no-op initial control prefixes leave initial and have total 7 (generational) and 9 (condensation), equal to the removed totals, so the difference is attributable to the causal intervention on the formed structure rather than prefix cost/event type. "
                "Star exception in the generational family: the alternating length4 goal is unreachable because star6 has no 4-vertex simple path (star max simple path 3 vertices), not because roles cannot neighbor scaffolds; star_role_scaffold_adjacency_witness shows role0 adjacent to newly catalyzed scaffold3 with alternating chain length3 [1,0,3] and chain length4 None. Condensation pattern holds on all four fabrics including star."
            ),
            "Structure enables further organization: first role cost is lower intact than total after removal on all tested fabrics; prevented role unreachable in both families.",
            "Single-site recovery: every goal scaffold/catalyst/role site recovers in 1 event via local neighbor rule on path/cycle/grid2x3 in generational and on all four fabrics including star in condensation; generational star has empty recovery because its alternating-chain goal is unreachable (no 4-vertex simple path).",
            "Cross-topology boundary: condensation counts invariant across path/cycle/star/grid; generational alternating-chain goal blocked on star due to absence of a 4-vertex simple path (star max simple path 3 vertices) while count-only goal reachable in 5 events and a role still neighbors newly catalyzed scaffolds (chain length3 witness), showing topology path structure matters for length4 cumulative adjacency. Grid2x3 reaches the alternating goal in 5 events with catalyze disabled (intact_no_catalyze_grid, witness nucleate_1,grow_0,grow_3,role_2,role_4), so final adjacency does not establish causal generation by catalysis.",
            "Scale/lower-bound: one-site-write local first-writer bound k structure sites >=k events; verified explicit schedules are tight for generational minimum events max(L,5) (24 path/cycle checks over even L in {4,6,8} and n>=max(L,5), with exact n=6 BFS checks matching 5 for L=4 and 6 for L=6) and for condensation k+r+1 (189 checks, exact n=6 BFS matches).",
            "Representation relabeling invariance verified in generational family.",
            "Rule boundaries/counterexamples: thresholds, missing growth/organization, and disruption change costs/necessity in these stage-1 families; no unconditional scaffold necessity claimed. Path6 no_catalyze min is 7 vs base 5, while grid2x3 no_catalyze reaches the goal in 5 (final adjacency != causal generation). Condensation organize explicitly accepts old states 0/1/2 (vacant/raw/double; raw permitted; organize_allowed_old_states=[0,1,2]). The direct raw-role boundary is preserved from the parent autonomous-organization counterexample (notes/autonomous_organization/claims.tsv AA-06: direct_raw role rule gives first role in 1 event without scaffold), not retested in stage 1.",
        ],
        "tensions_resolved_scoped": {
            "autonomous_vs_supplied": "resolved: all structures arise from uniform local rules and initial raw monomers; disruption is a local uniform event, not supply/install.",
            "intact_prevented_removed": (
                "resolved on path/cycle/grid2x3 in both families and on star in condensation; star generational alternating-chain exception recorded (no 4-vertex simple path, not lack of role-scaffold adjacency). "
                "Equal-cost intervention controls (idle site5): generational retained remaining4/total6/success at budget6 vs removed5/7/fail; condensation retained4/7/success at budget7 vs removed6/9/fail; no-op totals 7 and 9 equal removed totals, isolating the causal effect of disrupting the formed structure from prefix cost."
            ),
            "cumulative_not_isolated": "resolved on path/cycle/grid2x3: 5-event generational alternating chain and 6-event condensation catalyst+role growth; not isolated repair/shortcut; star generational alternating-chain goal is a recorded boundary due to absence of a 4-vertex simple path; grid2x3 reaches the alternating goal without catalysis so final adjacency is not itself evidence of causal generation.",
            "rules_topology_representation_scale": "partially resolved/scoped: explicit cross-topology, rule variant, representation and scale results with boundary counterexamples; star obstruction is a graph simple-path limit (max 3 vertices); condensation organize rule accepts old states 0/1/2 (raw 1 permitted); grid2x3 no-catalyze reaches the goal in 5 events.",
            "universal_necessity": "scoped: no universal scaffold/catalysis necessity; rules and topology matter; final adjacency != causal generation (grid2x3 no-catalyze); general all-rule/infinite/stochastic theory remains open.",
            "physical_lifts": "unclaimed: no relativity/quantum/gravity/agency/selection claims; finite deterministic local-event theory only.",
        },
        "scope": "Finite deterministic exact local-event systems; no physical/quantum/gravity claim; broad stochastic/infinite/general shared-fabric laws remain future work.",
    }
