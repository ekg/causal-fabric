"""Stage-1 cross-family synthesis and adversarial comparison."""
from __future__ import annotations
from pathlib import Path
from typing import Any, Dict
import generational_organization as gen
import resource_condensation as con


def build_study() -> Dict[str, Any]:
    g = gen.build_study()
    c = con.build_study()
    gpath = g["by_graph"]["path"]; gstar = g["by_graph"]["star"]
    cpath = c["by_graph"]["path"]
    # gen scale exact check stored; compute g formula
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
        "shared_principles": [
            "Autonomous onset: no scaffold/catalyst/role is supplied or installed; local raw interactions alone nucleate persistent structure.",
            "Cumulative organization: intact histories write increasingly many distinct persistent structure sites (generational alternating chain / condensation catalysts+roles), not a static or noisy scalar.",
            "Matched intact/prevented/removed on path/cycle/grid2x3 in both families (and on star in condensation): intact reaches goal at minimum budget, prevented single-raw world is unreachable at any budget, removed world returns to initial after local disruption and requires extra total budget; matched-budget removal fails. Star exception in the generational family: alternating-chain goal unreachable while count-only goal is reachable in 5 events (condensation pattern holds on all four fabrics including star).",
            "Structure enables further organization: first role cost is lower intact than total after removal on all tested fabrics; prevented role unreachable in both families.",
            "Single-site recovery: every goal scaffold/catalyst/role site recovers in 1 event via local neighbor rule on path/cycle/grid2x3 in generational and on all four fabrics including star in condensation; generational star has empty recovery because its alternating-chain goal is unreachable.",
            "Cross-topology boundary: condensation counts invariant across path/cycle/star/grid; generational alternating-chain goal blocked on star while count-only goal reachable in 5 events, showing topology matters for cumulative adjacency.",
            "Scale/lower-bound: one-site-write local first-writer bound k structure sites >=k events; verified explicit schedules are tight for generational minimum events max(L,5) (24 path/cycle checks over even L in {4,6,8} and n>=max(L,5), with exact n=6 BFS checks matching 5 for L=4 and 6 for L=6) and for condensation k+r+1 (189 checks, exact n=6 BFS matches).",
            "Representation relabeling invariance verified in generational family.",
            "Rule boundaries/counterexamples: thresholds, missing growth/organization, and disruption change costs/necessity in these stage-1 families; no unconditional scaffold necessity claimed. The direct raw-role boundary is preserved from the parent autonomous-organization counterexample (notes/autonomous_organization/claims.tsv AA-06: direct_raw role rule gives first role in 1 event without scaffold), not retested in stage 1.",
        ],
        "tensions_resolved_scoped": {
            "autonomous_vs_supplied": "resolved: all structures arise from uniform local rules and initial raw monomers; disruption is a local uniform event, not supply/install.",
            "intact_prevented_removed": "resolved on path/cycle/grid2x3 in both families and on star in condensation; star generational alternating-chain exception recorded.",
            "cumulative_not_isolated": "resolved on path/cycle/grid2x3: 5-event generational alternating chain and 6-event condensation catalyst+role growth; not isolated repair/shortcut; star generational alternating-chain goal is a recorded boundary.",
            "rules_topology_representation_scale": "partially resolved/scoped: explicit cross-topology, rule variant, representation and scale results with boundary counterexamples.",
            "universal_necessity": "scoped: no universal scaffold necessity; rules and topology matter; general all-rule/infinite/stochastic theory remains open.",
            "physical_lifts": "unclaimed: no relativity/quantum/gravity/agency/selection claims; finite deterministic local-event theory only.",
        },
        "scope": "Finite deterministic exact local-event systems; no physical/quantum/gravity claim; broad stochastic/infinite/general shared-fabric laws remain future work.",
    }
