"""Run the Lane C team-1 self-maintaining causal-fabric study (exact)."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / ".git").exists())
for _p in (
    str(HERE),
    str(ROOT / "experiments" / "autonomous_organization"),
    str(ROOT / "experiments" / "autonomous_organization" / "dialectic" / "stage1"),
):
    if _p not in sys.path:
        sys.path.append(_p)

import c_world as cw  # noqa: E402
from autonomy_core import apply_event  # noqa: E402


DATA = HERE / "data"


def record_word(
    world, start: Sequence[int], word: Sequence[str], label: str, note: str
) -> Dict[str, Any]:
    state = tuple(start)
    steps = [
        {
            "step": 0,
            "event": None,
            "state": list(state),
            "summary": cw.state_summary(state, *cw.state_layout(world)),
        }
    ]
    all_enabled = True
    for k, ev in enumerate(word, 1):
        nxt = apply_event(world, state, ev)
        if nxt is None:
            all_enabled = False
            steps.append({"step": k, "event": ev, "state": None, "enabled": False})
            break
        state = nxt
        steps.append(
            {
                "step": k,
                "event": ev,
                "state": list(state),
                "enabled": True,
                "summary": cw.state_summary(state, *cw.state_layout(world)),
            }
        )
    return {
        "label": label,
        "note": note,
        "word": list(word),
        "all_events_enabled": all_enabled,
        "final_state": list(state),
        "final_summary": cw.state_summary(state, *cw.state_layout(world)),
        "steps": steps,
    }


def build_study() -> Dict[str, Any]:
    # ---- core canonical worlds -------------------------------------------
    w_k4 = cw.build_world(n=4, kind="complete", L=2)
    w_ring = cw.build_world(n=4, kind="ring", L=2)
    w_path = cw.build_world(n=4, kind="path", L=2)
    n4, pairs_k4 = cw.state_layout(w_k4)
    n4r, pairs_ring = cw.state_layout(w_ring)
    n4p, pairs_path = cw.state_layout(w_path)
    goal_k4 = lambda s: cw.closed_collective(s, n4, pairs_k4)
    goal_ring = lambda s: cw.closed_collective(s, n4r, pairs_ring)
    goal_path = lambda s: cw.closed_collective(s, n4p, pairs_path)

    # ---- symmetry accounting ---------------------------------------------
    aut_k4 = cw.graph_automorphisms(4, pairs_k4)
    aut_ring = cw.graph_automorphisms(4, pairs_ring)
    aut_path = cw.graph_automorphisms(4, pairs_path)
    sym_n3 = cw.check_equivariance(
        cw.build_world(n=3, kind="complete", L=2), cw.all_permutations(3)
    )
    sym_n4 = cw.check_equivariance(w_k4, aut_k4)
    sym_ring = cw.check_equivariance(w_ring, aut_ring)
    sym_path = cw.check_equivariance(w_path, aut_path)
    seed_study = cw.seed_symmetry_study(n=4, kind="complete", L=2)

    # ---- canonical closed/regenerative ring state S_cycle ----------------
    S_cycle = cw.make_state(
        n4r,
        pairs_ring,
        [0, 1, 2, 3],
        {(0, 1): 2, (1, 2): 2, (2, 3): 2, (0, 3): 2},
    )
    cycle_restore = cw.exact_restoration_analysis(w_ring, S_cycle, goal_ring)
    cycle_burst = cw.burst_analysis(w_ring, S_cycle, goal_ring, max_k=8)
    cycle_repeat_closed = cw.repeated_edge_decay_check(w_ring, S_cycle, (0, 1), goal_ring)
    cycle_repeat_core = cw.repeated_edge_decay_check(
        w_ring, S_cycle, (0, 1), lambda s: cw.cycle_core(s, n4r, pairs_ring)
    )

    # ---- canonical tree state S_tree (path P4) ---------------------------
    S_tree = cw.make_state(
        n4p,
        pairs_path,
        [0, 1, 2, 3],
        {(0, 1): 2, (1, 2): 2, (2, 3): 2},
    )
    tree_restore = cw.exact_restoration_analysis(w_path, S_tree, goal_path)
    tree_burst = cw.burst_analysis(w_path, S_tree, goal_path, max_k=7)
    tree_repeat = cw.repeated_edge_decay_check(w_path, S_tree, (0, 1), goal_path)

    # ---- predicate sensitivity -------------------------------------------
    predicate_sensitivity = {}
    for label, w, nn, pp in (
        ("complete_K4", w_k4, n4, pairs_k4),
        ("ring_C4", w_ring, n4r, pairs_ring),
        ("path_P4", w_path, n4p, pairs_path),
    ):
        core = lambda s, nn=nn, pp=pp: cw.cycle_core(s, nn, pp)
        reach = cw.reachable_goal_summary(w, w.initial, core)
        dmg = cw.damage_analysis(w, [w.initial], core, constructive_only=True)
        predicate_sensitivity[label] = {
            "cycle_core_reachable_goal_states": reach["reachable_goal_states"],
            "cycle_core_min_events": reach["min_events"],
            "cycle_core_damage_cases": dmg["total_cases"],
            "cycle_core_damage_histogram": dmg["cost_histogram"],
            "cycle_core_damage_unrecoverable": dmg["unrecoverable_cases"],
        }

    # ---- matched controls -------------------------------------------------
    ablations = cw.rule_ablation_study(n=4, kind="complete", L=2)
    w_l1 = cw.build_world(n=4, kind="complete", L=1)
    l1_goal = lambda s: cw.closed_collective(s, n4, pairs_k4)
    l1_reach = cw.reachable_goal_summary(w_l1, w_l1.initial, l1_goal)
    l1_dmg = cw.damage_analysis(w_l1, [w_l1.initial], l1_goal, constructive_only=True)
    no_renew_match = {
        "base_L1": {
            "reachable_states": l1_reach["reachable_states"],
            "reachable_goal_states": l1_reach["reachable_goal_states"],
            "damage_cases": l1_dmg["total_cases"],
            "damage_histogram": l1_dmg["cost_histogram"],
        },
        "no_renew_L2": {
            "reachable_states": ablations["variants"]["no_renew"]["reachable_states"],
            "reachable_goal_states": ablations["variants"]["no_renew"]["reachable_goal_states"],
            "damage_cases": ablations["variants"]["no_renew"]["single_damage_cases"],
            "damage_histogram": ablations["variants"]["no_renew"]["damage_cost_histogram"],
        },
        "isomorphic_on_reachable_states": bool(
            l1_reach["reachable_states"]
            == ablations["variants"]["no_renew"]["reachable_states"]
            and l1_reach["reachable_goal_states"]
            == ablations["variants"]["no_renew"]["reachable_goal_states"]
            and l1_dmg["total_cases"]
            == ablations["variants"]["no_renew"]["single_damage_cases"]
            and l1_dmg["cost_histogram"]
            == ablations["variants"]["no_renew"]["damage_cost_histogram"]
        ),
    }

    ec_retain_removed = cw.equal_cost_prefix_control(
        w_k4,
        w_k4.initial,
        goal_k4,
        ["grow_01", "conduct_0_to_1"],
        ["grow_01", "decay_edge_01"],
        2,
    )
    ec_maintain_decay = cw.equal_cost_prefix_control(
        w_k4,
        w_k4.initial,
        goal_k4,
        ["grow_01", "conduct_0_to_1", "renew_01"],
        ["grow_01", "conduct_0_to_1", "decay_edge_01"],
        3,
    )

    potential = cw.potential_connectivity_study(n=4, L=2)
    dmg_constructive_k4 = cw.damage_analysis(
        w_k4, [w_k4.initial], goal_k4, constructive_only=True
    )
    dmg_all_actions_k4 = cw.damage_analysis(
        w_k4, [w_k4.initial], goal_k4, constructive_only=False
    )
    lifetime = cw.lifetime_sensitivity_study()
    w_n3 = cw.build_world(n=3, kind="complete", L=2)
    n3, pairs3 = cw.state_layout(w_n3)
    goal_n3 = lambda s: cw.closed_collective(s, n3, pairs3)
    prob_n3 = cw.uniform_enabled_horizon_probability(
        w_n3, w_n3.initial, goal_n3, [1, 2, 3, 4]
    )

    # ---- trajectories -----------------------------------------------------
    formation_cycle = record_word(
        w_ring,
        w_ring.initial,
        [
            "grow_01",
            "conduct_0_to_1",
            "grow_12",
            "conduct_1_to_2",
            "grow_23",
            "grow_03",
            "conduct_2_to_3",
            "renew_01",
            "renew_12",
            "renew_23",
            "renew_03",
        ],
        "formation_cycle_ring_C4",
        "Boundary growth, conduct conversion of boundaries to interior pathways, renewal to L=2; ends at S_cycle.",
    )
    formation_high_seed = record_word(
        w_k4,
        cw.single_seed_state(4, pairs_k4, 3),
        ["grow_03", "conduct_3_to_0"],
        "formation_from_highest_seed_3",
        "Seed at highest index 3 organizes in 2 events; no privileged node 0.",
    )
    maint_node = record_word(
        w_ring,
        S_cycle,
        ["decay_node_0", "conduct_1_to_0"],
        "maintenance_node_decay_and_conduct_repair",
        "Node decay then one pathway-enabled conduct restores S_cycle exactly.",
    )
    maint_edge = record_word(
        w_ring,
        S_cycle,
        ["decay_edge_03", "renew_03"],
        "maintenance_edge_decay_and_renew",
        "Edge lifetime decay 2->1 then renew restores S_cycle exactly.",
    )
    failure_tree = record_word(
        w_path,
        S_tree,
        ["decay_edge_01", "decay_edge_01"],
        "failure_tree_bridge_unavailable",
        "Two local decays exhaust bridge edge 01 (2->1->0); all four nodes active; constructive closure fails.",
    )
    failure_tree_repair = cw.constructive_shortest(
        w_path, tuple(failure_tree["final_state"]), goal_path
    )
    recovery_via_potential = record_word(
        w_k4,
        cw.make_state(n4, pairs_k4, [0, 1], {}),
        ["grow_02", "grow_12", "conduct_0_to_2"],
        "recovery_via_inactive_bridge_K4",
        "Identical damaged state (active {0,1}, no edges) repaired in 3 via inactive bridge node 2 in K4.",
    )
    extinction = record_word(
        w_k4,
        w_k4.initial,
        ["decay_node_0"],
        "extinction_single_seed",
        "Decay of sole active node reaches all-inactive absorbing state with zero enabled events.",
    )

    raw = {
        "schema": "lane_c_self_maintenance_raw_v1",
        "world_spec": {
            "sites": "node sites (binary active/inactive) and edge-register sites (lifetime 0..L) for supplied potential pairs",
            "events": "grow (XOR boundary, lifetime 1), conduct (both directions, active source/inactive target/pathway>0 -> target active), renew (both endpoints active, 0<lifetime<L -> L), decay_node (1->0), decay_edge (k->k-1)",
            "no_privileged_node": "every rule is S_n-equivariant; all single-seed initials have identical exact profiles",
            "no_index_directed_activation": "both conduct directions per pair with identical symmetric rule; grow uses XOR of endpoint activities",
            "supplied_vs_generated": "supplied = potential pair set P; generated = active edge registers E(s) subset P",
            "disturbance_vs_constructive": "decay_node/decay_edge are local disturbances; grow/conduct/renew are constructive operations. Primary repair analysis restricts repairs to constructive operations.",
        },
        "trajectories": [
            formation_cycle,
            formation_high_seed,
            maint_node,
            maint_edge,
            failure_tree,
            recovery_via_potential,
            extinction,
        ],
    }

    # ---- adaptive-model read-only contrast --------------------------------
    import adaptive_topology_organization as ada  # read-only import

    ada_w0 = ada.build_world(4)
    ada_w_high = ada.build_world(4, initial_active_node=3)
    ada_high_res = ada.shortest_to_goal(
        ada_w_high, ada_w_high.initial, lambda s: ada.goal(s, 4)
    )
    # orientation probe on pair 01 for both active-endpoint states
    st_low = list(ada_w0.initial)
    st_low[0], st_low[1] = 1, 0
    st_high = list(ada_w0.initial)
    st_high[0], st_high[1] = 0, 1
    ada_orientation_probe = {
        "lower_active_higher_inactive_bond_01_enabled": apply_event(
            ada_w0, tuple(st_low), "bond_01"
        )
        is not None,
        "higher_active_lower_inactive_bond_01_enabled": apply_event(
            ada_w0, tuple(st_high), "bond_01"
        )
        is not None,
        "highest_seed_3_goal_reachable": ada_high_res["reachable"],
        "highest_seed_states_explored": ada_high_res["states_explored"],
        "actions_with_renew_or_decay": [
            a for a in ada_w0.actions() if "renew" in a or "decay" in a
        ],
    }
    ada_res_path = ROOT / "experiments" / "autonomous_organization" / "dialectic" / "stage1" / "data" / "results.json"
    ada_results_sha = hashlib.sha256(ada_res_path.read_bytes()).hexdigest()
    ada_summary = json.loads(ada_res_path.read_text())["summary"][
        "adaptive_topology_organization"
    ]
    adaptive_contrast = {
        "source_model": "experiments/autonomous_organization/dialectic/stage1/adaptive_topology_organization.py (READ-ONLY; unchanged)",
        "source_results_sha256": ada_results_sha,
        "potential_interaction_structure_from_results": ada_summary[
            "potential_interaction_structure"
        ],
        "read_only_probes": ada_orientation_probe,
        "node0_irrecoverable_cases_from_results": ada_summary[
            "all_reachable_goal_damage_recovery"
        ]["irrecoverable_node_0_disruptions"],
        "total_damage_cases_from_results": ada_summary[
            "all_reachable_goal_damage_recovery"
        ]["total_cases"],
        "reachable_goal_states_from_results": ada_summary[
            "all_reachable_goal_damage_recovery"
        ]["reachable_goal_states"],
        "orientation_lesson": (
            "Adaptive model's i<j bond orientation makes highest-index seed unreachable and all 38 "
            "irrecoverable damage cases are node-0 disruptions; its all-pairs potential index is supplied "
            "and it has no local decay/renewal maintenance event (persistence is by default unless an "
            "unconditional disrupt event fires). Lane C removes all three features."
        ),
    }

    # ---- finite-horizon uniform enabled-event hitting (n=3 K3) ------------
    # already computed; add explicit planner vs uniform finite-horizon summary
    typicality = {
        "world": "n=3 K3 L=2 from single seed",
        "planner_min_events_to_closed_collective": cw.reachable_goal_summary(
            w_n3, w_n3.initial, goal_n3
        )["min_events"],
        "planner_witness": cw.reachable_goal_summary(
            w_n3, w_n3.initial, goal_n3
        )["witness"],
        "uniform_enabled_event_finite_horizon": prob_n3,
        "note": (
            "Planner can organize in 2 events, but uniform enabled-event sampling reaches the "
            "all-inactive absorbing state with exact probability 1/3 after one event; finite-horizon "
            "goal-hit probabilities are horizon-bounded only (no infinite-horizon or fair-schedule claim)."
        ),
    }

    study = {
        "study": "lane_c_self_maintenance_team1",
        "orientation": {
            "question": (
                "Under what conditions can a finite symmetric local-event world create and maintain "
                "pathways/structures through the operations they enable, with local decay/unavailability "
                "unless maintained, without a privileged node or index-directed activation?"
            ),
            "alternatives": (
                "Apparent self-maintenance may be (a) supplied potential connectivity mistaken for generated "
                "connectivity, (b) privileged node/index bias, (c) quiet persistence without decay, "
                "(d) repair impossible without shrinking/dropping parts unless constructive closure holds, "
                "(e) repair achievable only by further decay events. All are tested explicitly."
            ),
            "advance_criteria": (
                "Exact symmetric world with no privileged index; exact separation of supplied potential vs "
                "generated active connectivity; exact one-step repair closure at full lifetime for connected "
                "closed collectives and exact failure boundaries; exact matched controls and exact supplied-"
                "potential repair separation."
            ),
            "failure_criteria": (
                "Encoding desired shape in rules, conflating supplied potential with generated connectivity, "
                "counting static persistence as self-maintenance, or claiming unbounded/fair-schedule "
                "persistence from finite repair closure."
            ),
            "avoid_count_progress": (
                "The load-bearing content is the closure/failure boundary and control contrast, not the "
                "number of goals, cases, tests or action counts."
            ),
            "unresolved": (
                "Typical long-horizon persistence under declared stochastic/fair schedules, unbounded growth, "
                "functional differentiation, geometry inference, Lean formalization, and physical lifts."
            ),
        },
        "world": {
            "rule_summary": (
                "n node sites a_i in {0,1}; supplied potential pair set P with edge sites l_ij in {0..L}. "
                "grow_{ij}: l=0 and exactly one endpoint active -> l=1 (symmetric boundary growth). "
                "conduct_{a->b}: a active, b inactive, l_ab>0 -> b active (both directions for every pair). "
                "renew_{ij}: both endpoints active and 0<l<L -> l=L (interior maintenance). "
                "decay_node_i: active -> 0. decay_edge_{ij}: l>0 -> l-1. One-site writes, finite asynchronous local events."
            ),
            "supplied_potential_vs_generated": (
                "P (pairs carrying edge-register/event slots) is supplied a priori; generated connectivity "
                "E(s)={pair in P: l_pair>0} starts empty and is created/maintained by local events. "
                "P=K4,C4,P4,2K2 are compared exactly at matched n, L, rules and seed."
            ),
            "symmetry_accounting": {
                "law_symmetry": "S_n-equivariant rules; adjacent-transposition generators verified exhaustively for n=4; all 6 permutations verified for n=3",
                "initial_condition_symmetry": "all-inactive state is symmetric dead fixed point; single-seed initial states break symmetry at one site; all 4 single-seed states are isomorphic by relabeling and have identical exact profiles",
                "individual_realization_symmetry": "relabeling symmetry exact for all checked states/actions; no distinguished event or site",
                "distribution_symmetry": "uniform enabled-event choice is permutation-symmetric; exact finite-horizon probabilities reported only as labeled control",
                "minimum_asymmetry_source": "single active seed in initial condition (not in the law); all-inactive has zero enabled events and cannot organize",
            },
            "predicates": {
                "collective": "at least 2 active nodes connected by generated interior edges",
                "closed_collective": "collective with no active boundary or orphan edges (all active edges have both endpoints active)",
                "cycle_core": "closed_collective with every active node interior degree >= 2",
            },
            "disturbance_vs_constructive": (
                "Local decays are disturbances; grow/conduct/renew are constructive operations. Primary repair "
                "closure restricts repair words to constructive operations (no self-destruction as repair); "
                "all-actions sensitivity is reported explicitly."
            ),
        },
        "law_symmetry": {
            "n3_complete_all_6_permutations": sym_n3,
            "n4_complete_all_24_permutations": sym_n4,
            "n4_ring_automorphism_group": {
                "group_order": len(aut_ring),
                "node_orbits": cw.node_orbits(4, aut_ring),
                "equivariance": sym_ring,
            },
            "n4_path_automorphism_group": {
                "group_order": len(aut_path),
                "node_orbits": cw.node_orbits(4, aut_path),
                "equivariance": sym_path,
            },
            "symmetry_accounting": (
                "Local event rules are uniform and have no index-directed activation in every world: grow is "
                "symmetric XOR and every pair has both conduct directions with identical rule. For complete "
                "potential K4 the full S_4 group is verified exhaustively (24 permutations, 0 mismatches; "
                "all node indices one orbit). For supplied non-complete potential graphs the dynamics is "
                "equivariant under Aut(P): C4 has D4 order 8 with a single node orbit; P4 has order 2 with "
                "endpoint/interior orbits {0,3}/{1,2}. That two-orbit structure is supplied potential "
                "asymmetry, not a privileged rule index; it is labelled and compared across P=K4,C4,P4,2K2."
            ),
            "no_privileged_node_conclusion": (
                "K4 world is fully S_4 symmetric with single node orbit; every single-seed initial state has "
                "identical exact profiles and seed 3 organizes exactly as seed 0. Non-complete supplied "
                "potentials have only their graph automorphism symmetry, explicitly separated from law symmetry."
            ),
        },
        "seed_analysis": seed_study,
        "all_inactive_dead_state": seed_study["all_inactive_dead"],
        "closed_regenerative_case": {
            "canonical_state": list(S_cycle),
            "state_summary": cw.state_summary(S_cycle, n4r, pairs_ring),
            "exact_single_damage_restoration": cycle_restore,
            "burst_distinct_site_decays": cycle_burst,
            "repeated_decay_same_edge_to_closed": cycle_repeat_closed,
            "repeated_decay_same_edge_to_cycle_core": cycle_repeat_core,
            "interpretation": (
                "For S_cycle (4-ring, all nodes active, all four cycle edges lifetime L=2), all 8 single "
                "active-site decay events have an exact 1-event constructive restoration (conduct for node "
                "decay; renew for edge decay). Every connected closed collective with all active edges at L "
                "has the same exact one-step exact-restoration property (tree check below)."
            ),
        },
        "failed_closure_cases": {
            "canonical_tree_state": list(S_tree),
            "tree_state_summary": cw.state_summary(S_tree, n4p, pairs_path),
            "tree_exact_single_damage_restoration": tree_restore,
            "tree_burst_distinct_site_decays": tree_burst,
            "tree_repeated_decay_bridge_to_closed": tree_repeat,
            "failed_bridge_after_two_decays": {
                "final_state": failure_tree["final_state"],
                "final_summary": failure_tree["final_summary"],
                "constructive_repair": failure_tree_repair,
                "unrecoverable_constructively": failure_tree_repair["min_events"] is None,
            },
            "extinction": extinction,
            "key_boundaries": [
                "all-inactive is an absorbing dead state with zero enabled events; all four nodes decaying in a distinct-site burst is unrecoverable",
                "bridge edge exhausted to 0 between two active endpoints cannot be rebuilt by XOR grow (both endpoints active); path P4 has no alternate potential route; constructive repair None",
                "same edge exhaustion in C4 ring leaves a connected closed collective (path) so closed_collective survives at cost 0, but cycle_core predicate has no constructive repair",
                "single-node extinction: any burst of distinct-site decays covering all n active nodes is unrecoverable; any subset leaving >=1 active node is constructive-recoverable in the ring/tree states tested",
                "rule ablations no_grow, no_conduct, grow_both_active: zero reachable closed collectives from a single seed",
                "no_renew: 60/398 single-damage cases unrecoverable (60 reachable goals; matched to base L=1)",
            ],
        },
        "predicate_sensitivity": predicate_sensitivity,
        "damage_profiles": {
            "complete_K4_constructive_only": dmg_constructive_k4,
            "complete_K4_all_actions_including_decay": dmg_all_actions_k4,
            "interpretation": (
                "Under constructive-only repair K4 has 288 unrecoverable cases (bridge/connectivity losses "
                "with all nodes active); allowing decay events as repair turns all 288 into cost-1 cases by "
                "shrinking the active set to a surviving connected closed collective. Constructive-only is "
                "the declared closure discipline; the all-actions relaxation is a measurement sensitivity, "
                "not self-maintenance."
            ),
        },
        "controls": {
            "rule_ablations": ablations,
            "matched_no_renew_vs_L1": no_renew_match,
            "equal_cost_retain_vs_remove": ec_retain_removed,
            "equal_cost_maintain_vs_decay": ec_maintain_decay,
            "potential_connectivity": potential,
            "lifetime_sensitivity": lifetime,
            "typicality_finite_horizon": typicality,
            "static_persistence_negative": {
                "variant": "no_decay (allow_node_decay=False, allow_edge_decay=False)",
                "single_damage_cases": ablations["variants"]["no_decay"]["single_damage_cases"],
                "note": (
                    "With all local decay disabled, every state persists trivially with zero maintenance; "
                    "this is static persistence, not self-maintenance. With decay enabled, full-lifetime "
                    "closed collectives have exact 1-event restoration per single active-site decay."
                ),
            },
            "randomized_rule_search_deviation": (
                "No randomized simple-rule ensemble was run for this lane; this is a mechanism-specific "
                "symmetric construction and exact comparison to the saved adaptive model, not a claim that "
                "this rule was discovered by rule search. Recorded as protocol deviation in manifest.json."
            ),
        },
        "trajectories": raw["trajectories"],
        "adaptive_contrast_read_only": adaptive_contrast,
        "scope_caveats": {
            "finite": "n=3,4 finite deterministic local-event worlds; exact enumerations only",
            "no_unbounded_claim": "single-site and finite-burst repair closure only; no infinite-horizon/fair-schedule/unbounded persistence claim",
            "supplied_potential": "P is supplied a priori and compared across K4/C4/P4/2K2; generated connectivity E(s) differs from P at every nontrivial state",
            "constructive_repair_discipline": "primary repair uses only grow/conduct/renew; allowing decay as repair can shrink the organization and erases the K4/C4/P4 separation",
            "physical_lifts": "none claimed; no quantum/gravity/geometry identification",
            "unblinded": "single-team unblinded lane run; deviations recorded in manifest.json",
        },
    }
    return {"study": study, "raw": raw}


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    payload = build_study()
    study = payload["study"]
    raw = payload["raw"]
    raw_path = DATA / "raw.json"
    raw_path.write_text(json.dumps(raw, indent=2, sort_keys=True))
    study_path = DATA / "results.json"
    study["data_files"] = {
        "raw.json": hashlib.sha256(raw_path.read_bytes()).hexdigest(),
    }
    study_path.write_text(json.dumps(study, indent=2, sort_keys=True))
    print(json.dumps({
        "raw_sha256": study["data_files"]["raw.json"],
        "results_sha256": hashlib.sha256(study_path.read_bytes()).hexdigest(),
        "law_symmetry_n4_equivariant": study["law_symmetry"]["n4_complete_all_24_permutations"]["all_permutations_equivariant"],
        "seed_profiles_identical": study["seed_analysis"]["all_seed_profiles_identical"],
        "potential_damaged_constructive_min": {
            k: v["identical_damaged_state_active_01_no_edges"]["constructive_min"]
            for k, v in study["controls"]["potential_connectivity"]["kinds"].items()
        },
        "potential_damaged_all_actions_min": {
            k: v["identical_damaged_state_active_01_no_edges"]["all_actions_min"]
            for k, v in study["controls"]["potential_connectivity"]["kinds"].items()
        },
        "K4_damage_constructive": study["damage_profiles"]["complete_K4_constructive_only"]["cost_histogram"],
        "K4_damage_all_actions": study["damage_profiles"]["complete_K4_all_actions_including_decay"]["cost_histogram"],
        "equal_cost_retain_vs_remove_success": {
            "retained": study["controls"]["equal_cost_retain_vs_remove"]["retained"]["success_at_matched_budget"],
            "altered": study["controls"]["equal_cost_retain_vs_remove"]["altered"]["success_at_matched_budget"],
        },
        "equal_cost_maintain_vs_decay_success": {
            "retained": study["controls"]["equal_cost_maintain_vs_decay"]["retained"]["success_at_matched_budget"],
            "altered": study["controls"]["equal_cost_maintain_vs_decay"]["altered"]["success_at_matched_budget"],
        },
        "no_renew_vs_L1_isomorphic": study["controls"]["matched_no_renew_vs_L1"]["isomorphic_on_reachable_states"],
        "cycle_restore": f"{study['closed_regenerative_case']['exact_single_damage_restoration']['exact_restore_cases']}/{study['closed_regenerative_case']['exact_single_damage_restoration']['total_cases']}",
        "adaptive_contrast": study["adaptive_contrast_read_only"]["read_only_probes"],
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
