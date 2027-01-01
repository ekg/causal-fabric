#!/usr/bin/env python3
"""Build exact finite-budget topology and quenched-disorder study (Round 3 F7).

All load-bearing quantities are exact integers or ``fractions.Fraction`` values.
No sampling, floating point, global clock, metric, physical dimension or
external-lift assumption is used.
"""
from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

from disorder_core import (
    Pair,
    SelfMaintenanceWorld,
    pairs_for,
    serializable,
    state_summary,
    witness_ok,
)

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results.json"
SCHEMA = "spontaneous_organization_round3_f7_topology_disorder_robustness_v1"


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def formation_entry(
    n: int,
    kind: str,
    L: int,
    seed: int,
    goal_name: str,
    action_kind: str = "constructive",
    pairs: Sequence[Pair] | None = None,
) -> Dict[str, object]:
    base = pairs_for(n, kind) if pairs is None else tuple(pairs)
    world = SelfMaintenanceWorld(n, base, L=L)
    start = world.seed_state(seed)
    goal = getattr(world, goal_name)
    res = world.bfs_min_events(start, goal, action_kind=action_kind)
    if res["goal_reachable"]:
        assert witness_ok(world, start, goal, res["witness"])
    else:
        assert res["search_exhausted"] is True
        assert res["states_explored"] >= 1
    return {
        "n": n,
        "topology": kind,
        "pair_count": world.m,
        "L": L,
        "seed": seed,
        "goal": goal_name,
        "action_kind": action_kind,
        "goal_reachable": res["goal_reachable"],
        "min_events": res["min_events"],
        "witness": res["witness"],
        "states_explored": res["states_explored"],
        "search_exhausted": res["search_exhausted"],
    }


def finite_entry(
    n: int,
    kind: str,
    L: int,
    seed: int,
    goal_name: str,
    horizons: Sequence[int],
    action_kind: str = "all",
) -> Dict[str, object]:
    world = SelfMaintenanceWorld(n, pairs_for(n, kind), L=L)
    start = world.seed_state(seed)
    goal = getattr(world, goal_name)
    rows = world.finite_horizon_laws(start, goal, horizons, action_kind=action_kind)
    min_res = world.bfs_min_events(start, goal, action_kind=action_kind)
    min_budget = min_res["min_events"]
    for row in rows:
        h = int(row["horizon"])
        hit = row["p_hit_goal_by_h"]
        ext = row["p_extinct_by_h"]
        ingoal = row["p_in_goal_at_h"]
        assert Fraction(0) <= hit <= 1
        assert Fraction(0) <= ext <= 1
        assert Fraction(0) <= ingoal <= hit
        if min_budget is None:
            assert hit == 0
        elif h < min_budget:
            assert hit == 0
        elif h >= min_budget:
            assert hit > 0
    return {
        "n": n,
        "topology": kind,
        "pair_count": world.m,
        "L": L,
        "seed": seed,
        "goal": goal_name,
        "action_kind": action_kind,
        "min_events_to_goal": min_budget,
        "horizons": list(horizons),
        "rows": rows,
    }


def _row_lookup(entry: Dict[str, object], horizon: int) -> Dict[str, object]:
    for row in entry["rows"]:  # type: ignore[union-attr]
        if int(row["horizon"]) == horizon:
            return row
    raise KeyError(horizon)


# ---------------------------------------------------------------------------
# 1. Model record
# ---------------------------------------------------------------------------

def build_model_record() -> Dict[str, object]:
    return {
        "name": "finite_budget_symmetric_self_maintenance_fabric",
        "state_layout": (
            "n node activity sites a_i in {0,1}; one lifetime register "
            "ell_p in {0,...,L} for each supplied potential pair p"
        ),
        "events": [
            "decay_node_i: a_i=1 -> 0",
            "decay_edge_p: ell_p>0 -> ell_p-1",
            "grow_p: ell_p=0 and exactly one endpoint active -> ell_p=1",
            "conduct_i_to_j: a_i=1, a_j=0, ell_ij>0 -> a_j=1",
            "renew_p: both endpoints active and 0<ell_p<L -> ell_p=L",
        ],
        "locality": "every event reads declared sites and writes exactly one site",
        "budget": "number of applied local events (integer cost; no clock or metric)",
        "stochastic_measure": (
            "uniform enabled-event selection: at every nonterminal state each "
            "enabled event has exact probability 1/#enabled; the all-zero state "
            "has no enabled event and is absorbing"
        ),
        "predicates": {
            "collective": ">=2 active nodes connected by positive interior edges",
            "closed_collective": "collective with no positive boundary or orphan edges",
            "cycle_core": "closed collective; every active node has interior degree >=2",
            "saturated_closed_collective": "closed collective; every positive edge register == L",
            "saturated_cycle_core": "cycle core; every positive edge register == L",
        },
        "quench_conventions": {
            "quenched_topology_disorder": (
                "fix a potential subgraph once before the run: each base pair is "
                "retained independently with probability p and then held fixed"
            ),
            "quenched_edge_damage": (
                "permanently remove one or more pairs from the potential graph, "
                "then restrict the organized state to remaining sites"
            ),
            "quenched_node_damage": (
                "permanently remove a node and all incident pairs, then restrict "
                "the organized state to remaining nodes/edges"
            ),
            "transient_damage": (
                "apply one local decay event to an active site; all rules remain "
                "available, so the same site can be renewed/regrown"
            ),
        },
        "scope": (
            "exact small finite worlds only; no infinite-horizon theorem, no "
            "asymptotic critical exponent, no physical/quantum/gravity/agency claim"
        ),
    }


# ---------------------------------------------------------------------------
# 2. Topology formation budgets
# ---------------------------------------------------------------------------

def build_topology_formation() -> Dict[str, object]:
    goals = [
        "collective",
        "closed_collective",
        "cycle_core",
        "saturated_closed_collective",
        "saturated_cycle_core",
    ]
    n4_kinds = ["complete", "ring", "path", "star", "two_pairs"]
    n4_main: Dict[str, Dict[str, object]] = {}
    for kind in n4_kinds:
        n4_main[kind] = {}
        for goal in goals:
            entry = formation_entry(4, kind, 2, 0, goal, "constructive")
            n4_main[kind][goal] = entry
            if goal in ("collective", "closed_collective"):
                assert entry["min_events"] == 2
            if goal == "saturated_closed_collective":
                assert entry["min_events"] == 3
            if goal == "cycle_core":
                expected = {"complete": 5, "ring": 7}.get(kind)
                assert entry["min_events"] == expected
            if goal == "saturated_cycle_core":
                expected = {"complete": 8, "ring": 11}.get(kind)
                assert entry["min_events"] == expected
    # Confirm constructive and all-action search agree on the main table.
    all_action_check = {}
    for kind in n4_kinds:
        all_action_check[kind] = {
            goal: formation_entry(4, kind, 2, 0, goal, "all")["min_events"]
            for goal in goals
        }
    seed_profiles: Dict[str, Dict[str, object]] = {}
    for kind in n4_kinds:
        seed_profiles[kind] = {}
        for seed in range(4):
            seed_profiles[kind][str(seed)] = {
                "closed_collective": formation_entry(
                    4, kind, 2, seed, "closed_collective", "constructive"
                )["min_events"],
                "cycle_core": formation_entry(
                    4, kind, 2, seed, "cycle_core", "constructive"
                )["min_events"],
            }
    n5_main: Dict[str, Dict[str, object]] = {}
    for kind in ["ring", "path", "star"]:
        n5_main[kind] = {}
        for goal in ["closed_collective", "cycle_core", "saturated_cycle_core"]:
            n5_main[kind][goal] = formation_entry(5, kind, 2, 0, goal, "constructive")
        assert n5_main[kind]["closed_collective"]["min_events"] == 2
        assert n5_main[kind]["cycle_core"]["min_events"] == (
            9 if kind == "ring" else None
        )
    return {
        "main_n4_L2_seed0_constructive": n4_main,
        "n4_all_action_cross_check": all_action_check,
        "n4_seed_profiles": seed_profiles,
        "n5_L2_seed0_constructive": n5_main,
        "interpretation": (
            "closed-collective formation is budget-2 on every tested topology "
            "with a pair incident to the seed; cycle-core existence/budget is "
            "topology-dependent (K4 5, C4 7, C5 9, trees/disconnected none)"
        ),
    }


# ---------------------------------------------------------------------------
# 3. Exact finite-horizon persistence/extinction across topologies
# ---------------------------------------------------------------------------

def build_finite_horizon() -> Dict[str, object]:
    horizons = [1, 2, 3, 4, 5, 6, 7, 9]
    configs = [
        ("complete", 0),
        ("ring", 0),
        ("path", 0),
        ("path", 1),
        ("star", 0),
        ("star", 1),
        ("two_pairs", 0),
    ]
    entries: Dict[str, Dict[str, object]] = {}
    for kind, seed in configs:
        key = f"{kind}_seed{seed}"
        entries[key] = finite_entry(
            4, kind, 2, seed, "closed_collective", horizons, "all"
        )
    cycle_entries = {
        "complete_seed0": finite_entry(
            4, "complete", 2, 0, "cycle_core", [5, 6, 7, 8], "all"
        ),
        "ring_seed0": finite_entry(
            4, "ring", 2, 0, "cycle_core", [7, 8, 9], "all"
        ),
    }
    # n=5 finite-horizon size comparison for ring/path/star.
    n5_horizons = [1, 2, 3, 4, 5, 6, 7]
    n5_entries = {}
    for kind, seed in [("ring", 0), ("path", 0), ("star", 0), ("star", 1)]:
        n5_entries[f"{kind}_seed{seed}"] = finite_entry(
            5, kind, 2, seed, "closed_collective", n5_horizons, "all"
        )

    # Exact locality/size checks: which finite horizons agree across n=4 and n=5?
    locality = {}
    for kind in ["ring", "path"]:
        e4 = entries[f"{kind}_seed0"]
        e5 = n5_entries[f"{kind}_seed0"]
        per_h = []
        first_difference = {}
        for field in ("p_hit_goal_by_h", "p_in_goal_at_h", "p_extinct_by_h"):
            first_difference[field] = None
        for h in [1, 2, 3, 4, 5, 6, 7]:
            r4 = _row_lookup(e4, h)
            r5 = _row_lookup(e5, h)
            flags = {
                field: (r4[field] == r5[field])
                for field in ("p_hit_goal_by_h", "p_in_goal_at_h", "p_extinct_by_h")
            }
            per_h.append({"horizon": h, **flags})
            for field, same in flags.items():
                if not same and first_difference[field] is None:
                    first_difference[field] = h
        locality[kind] = {
            "n4_vs_n5_identical_by_horizon": per_h,
            "first_difference_horizon_by_observable": first_difference,
        }
    assert locality["ring"]["first_difference_horizon_by_observable"]["p_hit_goal_by_h"] == 7
    assert locality["ring"]["first_difference_horizon_by_observable"]["p_extinct_by_h"] is None
    assert locality["path"]["first_difference_horizon_by_observable"]["p_hit_goal_by_h"] is None
    assert locality["path"]["first_difference_horizon_by_observable"]["p_extinct_by_h"] is None
    assert locality["path"]["first_difference_horizon_by_observable"]["p_in_goal_at_h"] == 7

    # Seed dependence exact contrasts at n=4.
    path0 = entries["path_seed0"]
    path1 = entries["path_seed1"]
    star0 = entries["star_seed0"]
    star1 = entries["star_seed1"]
    seed_contrast = {
        "path_endpoint_vs_interior": {
            "h1_extinct_endpoint": _row_lookup(path0, 1)["p_extinct_by_h"],
            "h1_extinct_interior": _row_lookup(path1, 1)["p_extinct_by_h"],
            "h6_hit_endpoint": _row_lookup(path0, 6)["p_hit_goal_by_h"],
            "h6_hit_interior": _row_lookup(path1, 6)["p_hit_goal_by_h"],
        },
        "star_hub_vs_leaf": {
            "h1_extinct_hub": _row_lookup(star0, 1)["p_extinct_by_h"],
            "h1_extinct_leaf": _row_lookup(star1, 1)["p_extinct_by_h"],
            "h6_hit_hub": _row_lookup(star0, 6)["p_hit_goal_by_h"],
            "h6_hit_leaf": _row_lookup(star1, 6)["p_hit_goal_by_h"],
        },
    }
    assert seed_contrast["path_endpoint_vs_interior"]["h1_extinct_endpoint"] == Fraction(1, 2)
    assert seed_contrast["path_endpoint_vs_interior"]["h1_extinct_interior"] == Fraction(1, 3)
    assert seed_contrast["star_hub_vs_leaf"]["h1_extinct_hub"] == Fraction(1, 4)
    assert seed_contrast["star_hub_vs_leaf"]["h1_extinct_leaf"] == Fraction(1, 2)

    # Ranking counterexample: complete K4 vs star hub at fixed budget.
    k4 = entries["complete_seed0"]
    ranking = {}
    for h in [4, 5, 6, 9]:
        ranking[str(h)] = {
            "complete_hit": _row_lookup(k4, h)["p_hit_goal_by_h"],
            "star_hub_hit": _row_lookup(star0, h)["p_hit_goal_by_h"],
            "complete_extinct": _row_lookup(k4, h)["p_extinct_by_h"],
            "star_hub_extinct": _row_lookup(star0, h)["p_extinct_by_h"],
            "star_hit_higher": _row_lookup(star0, h)["p_hit_goal_by_h"]
            > _row_lookup(k4, h)["p_hit_goal_by_h"],
            "star_extinct_higher": _row_lookup(star0, h)["p_extinct_by_h"]
            > _row_lookup(k4, h)["p_extinct_by_h"],
        }
    assert ranking["6"]["star_hit_higher"] is True
    assert ranking["6"]["star_extinct_higher"] is True
    assert ranking["9"]["star_hit_higher"] is True
    assert ranking["9"]["star_extinct_higher"] is True

    hit_vs_ingoal = {}
    for key in ["complete_seed0", "star_seed0", "ring_seed0"]:
        e = entries[key]
        hit_vs_ingoal[key] = {
            "h6_hit_by": _row_lookup(e, 6)["p_hit_goal_by_h"],
            "h6_in_goal_at": _row_lookup(e, 6)["p_in_goal_at_h"],
            "h9_hit_by": _row_lookup(e, 9)["p_hit_goal_by_h"],
            "h9_in_goal_at": _row_lookup(e, 9)["p_in_goal_at_h"],
        }

    return {
        "n4_L2_closed_collective_horizons": horizons,
        "n4_L2_entries": entries,
        "n4_L2_cycle_core_entries": cycle_entries,
        "n5_L2_entries": n5_entries,
        "size_locality_checks": locality,
        "seed_dependence": seed_contrast,
        "complete_vs_star_hub_ranking": ranking,
        "hit_by_vs_in_goal_at": hit_vs_ingoal,
        "interpretation": (
            "exact finite-budget survival/organization rankings depend on seed, "
            "topology, observable (ever-hit vs in-goal-at-horizon) and budget; "
            "C4/C5 closed-collective laws agree through h=6 and separate at h=7, "
            "whereas P4/P5 endpoint laws still agree through h=7"
        ),
    }


# ---------------------------------------------------------------------------
# 4. Quenched topology disorder / quenched edge-loss census
# ---------------------------------------------------------------------------

def build_quenched_disorder() -> Dict[str, object]:
    scans_spec = [
        ("complete", 4, 2, 0, "closed_collective"),
        ("complete", 4, 2, 0, "cycle_core"),
        ("complete", 4, 2, 0, "saturated_cycle_core"),
        ("ring", 4, 2, 0, "closed_collective"),
        ("ring", 4, 2, 0, "cycle_core"),
        ("path", 4, 2, 0, "closed_collective"),
        ("path", 4, 2, 0, "cycle_core"),
        ("star", 4, 2, 0, "closed_collective"),
        ("star", 4, 2, 0, "cycle_core"),
        ("star", 4, 2, 1, "closed_collective"),
        ("star", 4, 2, 1, "cycle_core"),
        ("two_pairs", 4, 2, 0, "closed_collective"),
        ("two_pairs", 4, 2, 0, "cycle_core"),
    ]
    summary = {}
    for kind, n, L, seed, goal_name in scans_spec:
        scan = quenched_subgraph_scan_wrapper(kind, n, L, seed, goal_name)
        key = f"{kind}_seed{seed}_{goal_name}"
        summary[key] = {
            "n": n,
            "topology": kind,
            "seed": seed,
            "goal": goal_name,
            "L": L,
            "total_realizations": scan["total_realizations"],
            "success_count": scan["success_count"],
            "success_probability": scan["success_probability"],
            "failure_count": scan["failure_count"],
            "failure_probability": scan["failure_probability"],
            "budget_histogram": scan["budget_histogram"],
            "budget_probabilities": scan["budget_probabilities"],
            "conditional_mean_successful_budget": scan[
                "conditional_mean_successful_budget"
            ],
            "by_missing_edge_count": scan["by_missing_edge_count"],
            "examples": scan["examples"],
        }
    # Assert the load-bearing census identities.
    assert summary["complete_seed0_closed_collective"]["success_count"] == 56
    assert summary["complete_seed0_closed_collective"]["budget_histogram"] == {
        "2": 56,
        "unreachable": 8,
    }
    assert summary["complete_seed0_cycle_core"]["success_count"] == 25
    assert summary["complete_seed0_cycle_core"]["budget_histogram"] == {
        "5": 19,
        "7": 3,
        "9": 3,
        "unreachable": 39,
    }
    assert summary["complete_seed0_cycle_core"][
        "conditional_mean_successful_budget"
    ] == Fraction(143, 25)
    assert summary["ring_seed0_closed_collective"]["success_count"] == 12
    assert summary["ring_seed0_cycle_core"]["success_count"] == 1
    assert summary["ring_seed0_cycle_core"]["budget_histogram"] == {
        "7": 1,
        "unreachable": 15,
    }
    assert summary["star_seed0_closed_collective"]["success_count"] == 7
    assert summary["star_seed1_closed_collective"]["success_count"] == 4
    assert summary["path_seed0_closed_collective"]["success_count"] == 4
    assert summary["two_pairs_seed0_closed_collective"]["success_count"] == 2
    # Full-graph vs quenched contrast summary.
    contrast = {
        "K4_cycle_core": {
            "full_graph_budget": 5,
            "quenched_success": summary["complete_seed0_cycle_core"]["success_probability"],
            "quenched_success_count": summary["complete_seed0_cycle_core"]["success_count"],
            "realizations_matching_full_budget_5": summary["complete_seed0_cycle_core"][
                "budget_histogram"
            ].get("5", 0),
            "quenched_failure_probability": summary["complete_seed0_cycle_core"][
                "failure_probability"
            ],
            "conditional_mean_successful_budget": summary["complete_seed0_cycle_core"][
                "conditional_mean_successful_budget"
            ],
        },
        "C4_cycle_core": {
            "full_graph_budget": 7,
            "quenched_success": summary["ring_seed0_cycle_core"]["success_probability"],
            "quenched_success_count": summary["ring_seed0_cycle_core"]["success_count"],
            "realizations_matching_full_budget_7": summary["ring_seed0_cycle_core"][
                "budget_histogram"
            ].get("7", 0),
        },
        "closed_collective_quenched_success": {
            "complete_seed0": summary["complete_seed0_closed_collective"][
                "success_probability"
            ],
            "ring_seed0": summary["ring_seed0_closed_collective"]["success_probability"],
            "star_hub_seed0": summary["star_seed0_closed_collective"][
                "success_probability"
            ],
            "star_leaf_seed1": summary["star_seed1_closed_collective"][
                "success_probability"
            ],
            "path_seed0": summary["path_seed0_closed_collective"]["success_probability"],
            "two_pairs_seed0": summary["two_pairs_seed0_closed_collective"][
                "success_probability"
            ],
        },
    }
    return {
        "keep_probability": Fraction(1, 2),
        "scans": summary,
        "full_graph_vs_quenched": contrast,
        "interpretation": (
            "quenched subgraph census separates robust closed-collective "
            "reachability (7/8 K4; 3/4 C4; 7/8 star hub; 1/2 path endpoint) "
            "from fragile cycle-core reachability (25/64 K4; 1/16 C4; 0 trees), "
            "and neither full-graph K4 budget 5 nor full-graph C4 budget 7 "
            "describes a typical quenched realization"
        ),
    }


def quenched_subgraph_scan_wrapper(kind: str, n: int, L: int, seed: int, goal_name: str):
    from disorder_core import quenched_subgraph_scan

    return quenched_subgraph_scan(
        n,
        pairs_for(n, kind),
        L,
        seed,
        goal_name,
        action_kind="all",
        keep_probability=Fraction(1, 2),
    )


# ---------------------------------------------------------------------------
# 5. Transient decay vs quenched permanent damage from formed organizations
# ---------------------------------------------------------------------------

def _state_check(world: SelfMaintenanceWorld, state, expected_true=(), expected_false=()):
    summary = state_summary(world, state)
    for name in expected_true:
        assert summary[name] is True, (name, summary)
    for name in expected_false:
        assert summary[name] is False, (name, summary)
    return summary


def build_quench_damage() -> Dict[str, object]:
    scenarios: Dict[str, object] = {}

    # ---- K4 triangle saturated cycle core --------------------------------
    k4 = SelfMaintenanceWorld(4, pairs_for(4, "complete"), L=2)
    k4_seed = k4.seed_state(0)
    k4_form = k4.bfs_min_events(k4_seed, k4.saturated_cycle_core, action_kind="constructive")
    assert k4_form["min_events"] == 8
    k4_org = k4.state_from([0, 1, 2], {(0, 1): 2, (0, 2): 2, (1, 2): 2})
    assert k4.replay(k4_seed, k4_form["witness"]) == k4_org
    assert witness_ok(k4, k4_seed, k4.saturated_cycle_core, k4_form["witness"])
    _state_check(
        k4,
        k4_org,
        expected_true=("closed_collective", "cycle_core", "saturated_cycle_core"),
    )
    # transient decay of edge 01 from lifetime 2 to 1
    decay_action = k4.action_by_name("decay_edge_01")
    k4_trans_damaged = k4.step(k4_org, decay_action)
    assert k4_trans_damaged is not None
    trans_summary = _state_check(
        k4,
        k4_trans_damaged,
        expected_true=("closed_collective", "cycle_core"),
        expected_false=("saturated_cycle_core",),
    )
    k4_trans_cycle = k4.bfs_min_events(k4_trans_damaged, k4.cycle_core, action_kind="all")
    k4_trans_sat = k4.bfs_min_events(
        k4_trans_damaged, k4.saturated_cycle_core, action_kind="all"
    )
    assert k4_trans_cycle["min_events"] == 0
    assert k4_trans_sat["min_events"] == 1
    assert witness_ok(k4, k4_trans_damaged, k4.saturated_cycle_core, k4_trans_sat["witness"])

    # quenched edge 01 removal
    k4_eq = SelfMaintenanceWorld(4, pairs_for(4, "complete"), L=2, disabled_pairs=[(0, 1)])
    k4_eq_damaged = k4_eq.state_from([0, 1, 2], {(0, 2): 2, (1, 2): 2})
    eq_summary = _state_check(
        k4_eq,
        k4_eq_damaged,
        expected_true=("closed_collective", "saturated_closed_collective"),
        expected_false=("cycle_core", "saturated_cycle_core"),
    )
    k4_eq_cycle = k4_eq.bfs_min_events(k4_eq_damaged, k4_eq.cycle_core, action_kind="all")
    k4_eq_sat = k4_eq.bfs_min_events(
        k4_eq_damaged, k4_eq.saturated_cycle_core, action_kind="all"
    )
    assert k4_eq_cycle["min_events"] == 3
    assert k4_eq_sat["min_events"] == 5
    assert witness_ok(k4_eq, k4_eq_damaged, k4_eq.cycle_core, k4_eq_cycle["witness"])
    assert witness_ok(
        k4_eq, k4_eq_damaged, k4_eq.saturated_cycle_core, k4_eq_sat["witness"]
    )

    # quenched node 0 removal (remaining K3 on {1,2,3})
    k4_nq = SelfMaintenanceWorld(
        4, pairs_for(4, "complete"), L=2, removed_nodes=[0]
    )
    k4_nq_damaged = k4_nq.state_from([1, 2], {(1, 2): 2})
    nq_summary = _state_check(
        k4_nq,
        k4_nq_damaged,
        expected_true=("closed_collective", "saturated_closed_collective"),
        expected_false=("cycle_core", "saturated_cycle_core"),
    )
    k4_nq_cycle = k4_nq.bfs_min_events(k4_nq_damaged, k4_nq.cycle_core, action_kind="all")
    k4_nq_sat = k4_nq.bfs_min_events(
        k4_nq_damaged, k4_nq.saturated_cycle_core, action_kind="all"
    )
    assert k4_nq_cycle["min_events"] == 3
    assert k4_nq_sat["min_events"] == 5
    assert witness_ok(k4_nq, k4_nq_damaged, k4_nq.cycle_core, k4_nq_cycle["witness"])

    scenarios["K4_triangle_saturated_cycle"] = {
        "organization": state_summary(k4, k4_org),
        "formation": k4_form,
        "transient_edge_decay_01": {
            "damaged_summary": trans_summary,
            "min_to_cycle_core": k4_trans_cycle["min_events"],
            "min_to_cycle_core_witness": k4_trans_cycle["witness"],
            "min_to_saturated_cycle_core": k4_trans_sat["min_events"],
            "min_to_saturated_cycle_core_witness": k4_trans_sat["witness"],
        },
        "quenched_edge_01_removal": {
            "damaged_summary": eq_summary,
            "min_to_closed_collective": k4_eq.bfs_min_events(
                k4_eq_damaged, k4_eq.closed_collective, action_kind="all"
            )["min_events"],
            "min_to_cycle_core": k4_eq_cycle["min_events"],
            "min_to_cycle_core_witness": k4_eq_cycle["witness"],
            "min_to_saturated_cycle_core": k4_eq_sat["min_events"],
            "min_to_saturated_cycle_core_witness": k4_eq_sat["witness"],
        },
        "quenched_node_0_removal": {
            "damaged_summary": nq_summary,
            "min_to_closed_collective": k4_nq.bfs_min_events(
                k4_nq_damaged, k4_nq.closed_collective, action_kind="all"
            )["min_events"],
            "min_to_cycle_core": k4_nq_cycle["min_events"],
            "min_to_cycle_core_witness": k4_nq_cycle["witness"],
            "min_to_saturated_cycle_core": k4_nq_sat["min_events"],
            "min_to_saturated_cycle_core_witness": k4_nq_sat["witness"],
        },
    }

    # ---- C4 full saturated cycle core -----------------------------------
    c4 = SelfMaintenanceWorld(4, pairs_for(4, "ring"), L=2)
    c4_seed = c4.seed_state(0)
    c4_form = c4.bfs_min_events(c4_seed, c4.saturated_cycle_core, action_kind="constructive")
    assert c4_form["min_events"] == 11
    c4_org = c4.state_from(
        [0, 1, 2, 3],
        {(0, 1): 2, (0, 3): 2, (1, 2): 2, (2, 3): 2},
    )
    assert c4.replay(c4_seed, c4_form["witness"]) == c4_org
    _state_check(
        c4,
        c4_org,
        expected_true=("closed_collective", "cycle_core", "saturated_cycle_core"),
    )
    c4_trans_damaged = c4.step(c4_org, c4.action_by_name("decay_edge_01"))
    assert c4_trans_damaged is not None
    c4_trans_summary = _state_check(
        c4,
        c4_trans_damaged,
        expected_true=("closed_collective", "cycle_core"),
        expected_false=("saturated_cycle_core",),
    )
    c4_trans_cycle = c4.bfs_min_events(c4_trans_damaged, c4.cycle_core, action_kind="all")
    c4_trans_sat = c4.bfs_min_events(
        c4_trans_damaged, c4.saturated_cycle_core, action_kind="all"
    )
    assert c4_trans_cycle["min_events"] == 0
    assert c4_trans_sat["min_events"] == 1

    c4_eq = SelfMaintenanceWorld(4, pairs_for(4, "ring"), L=2, disabled_pairs=[(0, 1)])
    c4_eq_damaged = c4_eq.state_from(
        [0, 1, 2, 3], {(0, 3): 2, (1, 2): 2, (2, 3): 2}
    )
    c4_eq_summary = _state_check(
        c4_eq,
        c4_eq_damaged,
        expected_true=("closed_collective", "saturated_closed_collective"),
        expected_false=("cycle_core", "saturated_cycle_core"),
    )
    c4_eq_cycle = c4_eq.bfs_min_events(c4_eq_damaged, c4_eq.cycle_core, action_kind="all")
    c4_eq_sat = c4_eq.bfs_min_events(
        c4_eq_damaged, c4_eq.saturated_cycle_core, action_kind="all"
    )
    assert c4_eq_cycle["min_events"] is None
    assert c4_eq_cycle["search_exhausted"] is True
    assert c4_eq_sat["min_events"] is None

    c4_nq = SelfMaintenanceWorld(4, pairs_for(4, "ring"), L=2, removed_nodes=[0])
    c4_nq_damaged = c4_nq.state_from([1, 2, 3], {(1, 2): 2, (2, 3): 2})
    c4_nq_summary = _state_check(
        c4_nq,
        c4_nq_damaged,
        expected_true=("closed_collective", "saturated_closed_collective"),
        expected_false=("cycle_core", "saturated_cycle_core"),
    )
    c4_nq_cycle = c4_nq.bfs_min_events(c4_nq_damaged, c4_nq.cycle_core, action_kind="all")
    assert c4_nq_cycle["min_events"] is None
    assert c4_nq_cycle["search_exhausted"] is True

    scenarios["C4_full_saturated_cycle"] = {
        "organization": state_summary(c4, c4_org),
        "formation": c4_form,
        "transient_edge_decay_01": {
            "damaged_summary": c4_trans_summary,
            "min_to_cycle_core": c4_trans_cycle["min_events"],
            "min_to_saturated_cycle_core": c4_trans_sat["min_events"],
            "min_to_saturated_cycle_core_witness": c4_trans_sat["witness"],
        },
        "quenched_edge_01_removal": {
            "damaged_summary": c4_eq_summary,
            "min_to_closed_collective": c4_eq.bfs_min_events(
                c4_eq_damaged, c4_eq.closed_collective, action_kind="all"
            )["min_events"],
            "min_to_saturated_closed_collective": c4_eq.bfs_min_events(
                c4_eq_damaged, c4_eq.saturated_closed_collective, action_kind="all"
            )["min_events"],
            "min_to_cycle_core": c4_eq_cycle["min_events"],
            "min_to_cycle_core_states_explored": c4_eq_cycle["states_explored"],
            "min_to_cycle_core_search_exhausted": c4_eq_cycle["search_exhausted"],
        },
        "quenched_node_0_removal": {
            "damaged_summary": c4_nq_summary,
            "min_to_closed_collective": c4_nq.bfs_min_events(
                c4_nq_damaged, c4_nq.closed_collective, action_kind="all"
            )["min_events"],
            "min_to_cycle_core": c4_nq_cycle["min_events"],
            "min_to_cycle_core_states_explored": c4_nq_cycle["states_explored"],
            "min_to_cycle_core_search_exhausted": c4_nq_cycle["search_exhausted"],
        },
    }

    # ---- star hub organization ------------------------------------------
    star = SelfMaintenanceWorld(4, pairs_for(4, "star"), L=2)
    star_seed = star.seed_state(0)
    star_form = star.bfs_min_events(
        star_seed, star.saturated_closed_collective, action_kind="constructive"
    )
    assert star_form["min_events"] == 3
    star_org = star.state_from([0, 1], {(0, 1): 2})
    assert star.replay(star_seed, star_form["witness"]) == star_org
    _state_check(
        star,
        star_org,
        expected_true=("closed_collective", "saturated_closed_collective"),
        expected_false=("cycle_core",),
    )
    star_trans_damaged = star.step(star_org, star.action_by_name("decay_edge_01"))
    assert star_trans_damaged is not None
    star_trans_sat = star.bfs_min_events(
        star_trans_damaged, star.saturated_closed_collective, action_kind="all"
    )
    assert star_trans_sat["min_events"] == 1

    star_hub_q = SelfMaintenanceWorld(
        4, pairs_for(4, "star"), L=2, removed_nodes=[0]
    )
    star_hub_damaged = star_hub_q.state_from([1], {})
    hub_summary = _state_check(
        star_hub_q,
        star_hub_damaged,
        expected_false=("collective", "closed_collective", "cycle_core"),
    )
    star_hub_closed = star_hub_q.bfs_min_events(
        star_hub_damaged, star_hub_q.closed_collective, action_kind="all"
    )
    assert star_hub_closed["min_events"] is None
    assert star_hub_closed["search_exhausted"] is True

    star_leaf_q = SelfMaintenanceWorld(
        4, pairs_for(4, "star"), L=2, removed_nodes=[1]
    )
    star_leaf_damaged = star_leaf_q.state_from([0], {})
    leaf_summary = _state_check(
        star_leaf_q,
        star_leaf_damaged,
        expected_false=("collective", "closed_collective"),
    )
    star_leaf_closed = star_leaf_q.bfs_min_events(
        star_leaf_damaged, star_leaf_q.closed_collective, action_kind="all"
    )
    star_leaf_sat = star_leaf_q.bfs_min_events(
        star_leaf_damaged, star_leaf_q.saturated_closed_collective, action_kind="all"
    )
    assert star_leaf_closed["min_events"] == 2
    assert star_leaf_sat["min_events"] == 3
    assert witness_ok(
        star_leaf_q, star_leaf_damaged, star_leaf_q.closed_collective, star_leaf_closed["witness"]
    )

    scenarios["Star_pair_organization"] = {
        "organization": state_summary(star, star_org),
        "formation": star_form,
        "transient_edge_decay_01": {
            "damaged_summary": state_summary(star, star_trans_damaged),
            "min_to_saturated_closed_collective": star_trans_sat["min_events"],
            "min_to_saturated_closed_collective_witness": star_trans_sat["witness"],
        },
        "quenched_hub_node_0_removal": {
            "damaged_summary": hub_summary,
            "min_to_closed_collective": star_hub_closed["min_events"],
            "states_explored": star_hub_closed["states_explored"],
            "search_exhausted": star_hub_closed["search_exhausted"],
        },
        "quenched_leaf_node_1_removal": {
            "damaged_summary": leaf_summary,
            "min_to_closed_collective": star_leaf_closed["min_events"],
            "min_to_closed_collective_witness": star_leaf_closed["witness"],
            "min_to_saturated_closed_collective": star_leaf_sat["min_events"],
            "min_to_saturated_closed_collective_witness": star_leaf_sat["witness"],
        },
    }

    # Exact finite-horizon repair probabilities from damaged states under the
    # same uniform enabled-event measure.
    def _fh(world, start, goal_name, horizons):
        rows = world.finite_horizon_laws(start, getattr(world, goal_name), horizons, "all")
        return [
            {
                "horizon": r["horizon"],
                "p_hit_goal_by_h": r["p_hit_goal_by_h"],
                "p_in_goal_at_h": r["p_in_goal_at_h"],
                "p_extinct_by_h": r["p_extinct_by_h"],
                "support_size": r["support_size"],
            }
            for r in rows
        ]

    k4_tr_cycle = _fh(k4, k4_trans_damaged, "cycle_core", [1, 2, 3])
    k4_tr_sat = _fh(k4, k4_trans_damaged, "saturated_cycle_core", [1, 2, 3])
    k4_q_cycle = _fh(k4_eq, k4_eq_damaged, "cycle_core", [2, 3, 4, 5])
    k4_q_sat = _fh(k4_eq, k4_eq_damaged, "saturated_cycle_core", [4, 5, 6])
    c4_tr_sat = _fh(c4, c4_trans_damaged, "saturated_cycle_core", [1, 2, 3])
    c4_q_cycle = _fh(c4_eq, c4_eq_damaged, "cycle_core", [1, 2, 3])
    star_leaf_fh = _fh(star_leaf_q, star_leaf_damaged, "closed_collective", [1, 2, 3])
    star_hub_fh = _fh(star_hub_q, star_hub_damaged, "closed_collective", [1, 2])
    assert k4_tr_cycle[0]["p_hit_goal_by_h"] == 1
    assert k4_tr_sat[0]["p_hit_goal_by_h"] == Fraction(1, 10)
    assert k4_q_cycle[0]["horizon"] == 2 and k4_q_cycle[0]["p_hit_goal_by_h"] == 0
    assert k4_q_cycle[1]["p_hit_goal_by_h"] == Fraction(1, 180)
    assert k4_q_sat[0]["p_hit_goal_by_h"] == 0
    assert k4_q_sat[1]["p_hit_goal_by_h"] == Fraction(1, 8100)
    assert c4_tr_sat[0]["p_hit_goal_by_h"] == Fraction(1, 9)
    assert all(r["p_hit_goal_by_h"] == 0 for r in c4_q_cycle)
    assert star_leaf_fh[0]["p_hit_goal_by_h"] == 0
    assert star_leaf_fh[1]["p_hit_goal_by_h"] == Fraction(1, 6)
    assert all(r["p_hit_goal_by_h"] == 0 for r in star_hub_fh)

    damage_horizon = {
        "K4_triangle_transient_edge_decay_01": {
            "cycle_core": k4_tr_cycle,
            "saturated_cycle_core": k4_tr_sat,
        },
        "K4_triangle_quenched_edge_01": {
            "cycle_core": k4_q_cycle,
            "saturated_cycle_core": k4_q_sat,
        },
        "C4_full_transient_edge_decay_01": {
            "saturated_cycle_core": c4_tr_sat,
        },
        "C4_full_quenched_edge_01": {
            "cycle_core": c4_q_cycle,
        },
        "star_leaf_quenched_node_1": {
            "closed_collective": star_leaf_fh,
        },
        "star_hub_quenched_node_0": {
            "closed_collective": star_hub_fh,
        },
    }

    return {
        "scenarios": scenarios,
        "damage_finite_horizon": damage_horizon,
        "summary": {
            "transient_saturated_cycle_repair": {
                "K4_triangle": 1,
                "C4_full": 1,
            },
            "quenched_edge_removal_cycle_core": {
                "K4_triangle_recover": 3,
                "K4_triangle_recover_saturated": 5,
                "C4_full_unreachable": True,
            },
            "quenched_node_removal_closed_collective": {
                "K4_triangle_cycle_core_recover": 3,
                "C4_full_cycle_core_lost_closed_collective_kept": True,
                "star_hub_unreachable": True,
                "star_leaf_recover": 2,
            },
        },
        "interpretation": (
            "one-event transient saturated repair on both K4 and C4 does not "
            "imply quenched robustness: permanent same-edge removal leaves C4 "
            "cycle-core unreachable at any budget while K4 reroutes with exact "
            "budget 3 (cycle core) / 5 (saturated); star hub loss destroys even "
            "closed-collective reachability while leaf loss recovers in 2 events"
        ),
    }


# ---------------------------------------------------------------------------
# 6. Robust vs fragile and counterexamples
# ---------------------------------------------------------------------------

def build_synthesis(formation, horizon, quenched, damage) -> Dict[str, object]:
    _e = horizon["n4_L2_entries"]
    _k4 = _e["complete_seed0"]
    _ring = _e["ring_seed0"]
    _star = _e["star_seed0"]

    def _row(entry, h):
        return _row_lookup(entry, h)

    robust = [
        {
            "id": "R1",
            "property": "closed-collective formation budget 2 (saturated 3) on every tested topology with an incident pair",
            "evidence": "n4 main table K4/C4/P4/S4/2K2 and n5 C5/P5/S5 all min_events=2; saturated=3",
        },
        {
            "id": "R2",
            "property": "all-zero extinction is the unique absorbing state and exact finite-budget extinction probabilities rise with budget",
            "evidence": (
                f"complete h1 {_row(_k4, 1)['p_extinct_by_h']} -> h9 {_row(_k4, 9)['p_extinct_by_h']}; "
                f"ring h1 {_row(_ring, 1)['p_extinct_by_h']} -> h9 {_row(_ring, 9)['p_extinct_by_h']}; "
                "all rows satisfy 0<=p<=1 with decay rank R decreasing by 1 under each decay event"
            ),
        },
        {
            "id": "R3",
            "property": "conditional on the single seed having at least one remaining incident pair, closed_collective is quenched-reachable at budget 2",
            "evidence": (
                f"quenched scans: K4 {quenched['scans']['complete_seed0_closed_collective']['success_count']}/64 all budget 2; "
                f"C4 {quenched['scans']['ring_seed0_closed_collective']['success_count']}/16 all budget 2; "
                f"star hub {quenched['scans']['star_seed0_closed_collective']['success_count']}/8 all budget 2"
            ),
        },
    ]
    fragile = [
        {
            "id": "F1",
            "property": "cycle-core existence and formation budget are topology-dependent",
            "evidence": "K4 5 (saturated 8); C4 7 (saturated 11); C5 9; P4/P5/S4/S5/2K2 unreachable (exhaustive BFS)",
        },
        {
            "id": "F2",
            "property": "quenched topology disorder breaks full-graph budget conclusions",
            "evidence": (
                f"K4 cycle-core full budget 5 but quenched {quenched['scans']['complete_seed0_cycle_core']['success_count']}/64 success, "
                f"{quenched['scans']['complete_seed0_cycle_core']['budget_histogram'].get('5', 0)}/64 at budget 5, "
                f"{quenched['scans']['complete_seed0_cycle_core']['failure_count']}/64 fail; "
                f"C4 cycle-core full 7 but quenched {quenched['scans']['ring_seed0_cycle_core']['success_count']}/16"
            ),
        },
        {
            "id": "F3",
            "property": "transient repair robustness does not imply quenched damage robustness",
            "evidence": (
                "C4 saturated cycle: transient saturated repair 1 event, quenched edge removal cycle-core unreachable; "
                "K4 same-edge quench cycle 3 / saturated 5; star hub quench closed reachable None vs star leaf 2"
            ),
        },
        {
            "id": "F4",
            "property": "seed positions and graph size matter at finite budgets",
            "evidence": (
                f"path endpoint ext h1 {_row(_e['path_seed0'], 1)['p_extinct_by_h']} vs interior {_row(_e['path_seed1'], 1)['p_extinct_by_h']}; "
                f"star hub {_row(_star, 1)['p_extinct_by_h']} vs leaf {_row(_e['star_seed1'], 1)['p_extinct_by_h']}; "
                "C4 vs C5 closed laws equal through h6, differ at h7; P4 vs P5 equal through h7"
            ),
        },
        {
            "id": "F5",
            "property": "no single scalar persistence/connectivity ranking across topologies or observables",
            "evidence": (
                f"h6 star hub hit {_row(_star, 6)['p_hit_goal_by_h']} > K4 {_row(_k4, 6)['p_hit_goal_by_h']} "
                f"and star ext {_row(_star, 6)['p_extinct_by_h']} > K4 {_row(_k4, 6)['p_extinct_by_h']}; "
                f"K4 h6 hit vs in-goal-at differ ({_row(_k4, 6)['p_hit_goal_by_h']} vs {_row(_k4, 6)['p_in_goal_at_h']})"
            ),
        },
    ]
    counterexamples = [
        {
            "claim": "cycle-core formation budget is a property of the local rules",
            "counterexample": "K4 budget 5 vs C4 7 vs tree/disconnected unreachable",
        },
        {
            "claim": "one-event transient repair of a saturated cycle implies resistance to quenched single-edge damage",
            "counterexample": "C4 saturated cycle transient repair 1; quenched edge 01 leaves cycle_core unreachable at any budget; K4 recovers in 3/5",
        },
        {
            "claim": "adding potential pairs always improves finite-budget persistence",
            "counterexample": "star hub seed (3 pairs) has higher closed-collective hit than complete K4 (6 pairs) at h6 and h9, yet also higher extinction probability at h6; hit and survival rank differently",
        },
        {
            "claim": "a single seed represents all seeds",
            "counterexample": "path endpoint vs interior (h1 ext 1/2 vs 1/3); star hub vs leaf (h1 ext 1/4 vs 1/2); K4/C4 seed-invariance is symmetry, not rule-invariance",
        },
        {
            "claim": "full-graph or annealed budget describes quenched disorder",
            "counterexample": "K4 cycle-core full budget 5 vs quenched 25/64 success (only 19/64 at budget 5, 39/64 fail); C4 full 7 vs quenched 1/16",
        },
        {
            "claim": "finite-budget laws identify the potential graph",
            "counterexample": "C4 and C5 closed-collective laws coincide through h6 (first difference h7); P4/P5 coincide through h7",
        },
    ]
    return {
        "robust_properties": robust,
        "fragile_properties": fragile,
        "counterexamples_to_single_topology_claims": counterexamples,
        "scope_warning": (
            "robust/fragile statements apply only to the declared finite model, "
            "L=2, n=4/5, uniform enabled-event measure and listed budgets; they "
            "are not asymptotic threshold, physical topology or universal law claims"
        ),
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    model = build_model_record()
    formation = build_topology_formation()
    horizon = build_finite_horizon()
    quenched = build_quenched_disorder()
    damage = build_quench_damage()
    synthesis = build_synthesis(formation, horizon, quenched, damage)
    results = {
        "schema": SCHEMA,
        "program": "Round 3 F7 topology and quenched-disorder robustness (f_asymptotic/disorder)",
        "orientation": {
            "governing_direction": "DIRECTION.md",
            "question": (
                "Which self-maintenance persistence/extinction properties survive "
                "changes of potential topology and fixed (quenched) topology damage "
                "under exact small finite event budgets, and which are fragile?"
            ),
            "alternatives": (
                "results may depend on seed, full-graph vs quenched realization, "
                "transient vs permanent damage, observable (ever-hit vs occupancy) "
                "and finite horizon; all are separated explicitly"
            ),
            "advance_boundary": (
                "exact finite-budget catalog with robust/fragile classifications and "
                "explicit counterexamples; no asymptotic threshold or physical lift"
            ),
            "anti_checklist": (
                "state/check counts are scaffolding; the load-bearing content is "
                "exact reachability/budget and exact finite-horizon probabilities"
            ),
        },
        "model": model,
        "topology_formation": formation,
        "finite_horizon": horizon,
        "quenched_disorder": quenched,
        "quench_damage": damage,
        "synthesis": synthesis,
    }
    payload = serializable(results)
    RESULTS.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    print(f"wrote {RESULTS} ({RESULTS.stat().st_size} bytes)")
    print("topologies:", sorted(formation["main_n4_L2_seed0_constructive"]))
    print("quenched K4 cycle:", quenched["scans"]["complete_seed0_cycle_core"]["budget_histogram"])


if __name__ == "__main__":
    main()
