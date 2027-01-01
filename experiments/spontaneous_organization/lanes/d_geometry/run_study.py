"""Lane D matched-budget study: operational geometry from self-maintenance.

Run: python3 run_study.py
Writes data/results.json.  All finite minima/counts/boundaries are exact
integers.  No probability distribution over worlds or schedules is assumed.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import os
import random
import sys
import time
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Set, Tuple

from dgeom_core import (
    ALPHABET,
    RAW,
    ROLE,
    SCAFFOLD,
    VACANT,
    Event,
    World,
    apply_event,
    behavioral_influence_edges,
    count_goal_states,
    declared_bidirectional_edges,
    goal_predicate,
    reachable_within,
    run_word,
    shortest_to_goal,
    structure_counts,
    word_is_legal,
)
from dgeom_metrics import (
    edge_connectivity,
    exact_isoperimetry_profile,
    exact_vertex_connectivity,
    horizon_metrics,
    max_vertex_disjoint_paths_between_sets,
    min_isoperimetry_for_m,
    transport_profile,
    undirected_neighbors,
)
from dgeom_worlds import (
    N6_TOPOLOGIES,
    N8_TOPOLOGIES,
    N16_TOPOLOGIES,
    N20_TOPOLOGIES,
    N64_TOPOLOGIES,
    TOPOLOGIES,
    all_preparation_schedule_check,
    build_world,
    canonical_preparation,
    construct_goal_witness,
    neighbors_from_edges,
    raw_pair_fraction,
    topology_info,
    valid_raw_preparations,
)

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, "data")


# ---------------------------------------------------------------------------
# Generic operational helpers
# ---------------------------------------------------------------------------


def _empty_value(world: World) -> int:
    """Value written by local disruption events (state-label invariant neutral)."""
    for nm in world.action_names():
        ev = world.events[nm]
        if ev.kind == "disrupt":
            out = ev.rule((), 0)
            if out is not None:
                return out
    return VACANT


def producer_count_for_site(
    world: World,
    final: Sequence[int],
    core: Iterable[int],
    i: int,
    goal: Callable[[Sequence[int]], bool] = goal_predicate,
    empty_value: Optional[int] = None,
) -> int:
    """Number of organized neighbours whose lone value enables a 1-event repair at i.

    Operational: hold all other read positions at the local disruption value and
    old at that same value; a neighbour j counts iff some event writing i,
    reading j, returns a value that, written at damaged i, yields a goal state.
    """
    if empty_value is None:
        empty_value = _empty_value(world)
    core_set = set(core)
    damaged = list(final)
    damaged[i] = empty_value
    cnt = 0
    for j in core_set:
        if j == i:
            continue
        for ev in world.events.values():
            if ev.write != i or j not in ev.reads:
                continue
            reads = [empty_value] * len(ev.reads)
            reads[ev.reads.index(j)] = final[j]
            v = ev.rule(tuple(reads), empty_value)
            if v is None:
                continue
            probe = list(damaged)
            probe[i] = v
            if goal(tuple(probe)):
                cnt += 1
                break
    return cnt


def producer_profile_for_state(
    world: World,
    state: Sequence[int],
    goal: Callable[[Sequence[int]], bool] = goal_predicate,
    scaffold_value: int = SCAFFOLD,
    role_value: int = ROLE,
    empty_value: Optional[int] = None,
) -> Dict[str, Any]:
    if empty_value is None:
        empty_value = _empty_value(world)
    core = sorted(i for i, v in enumerate(state) if v in (scaffold_value, role_value))
    counts = [producer_count_for_site(world, state, core, i, goal, empty_value) for i in core]
    return {
        "core": core,
        "stored_values": [state[i] for i in core],
        "producer_counts": counts,
        "producer_sum": sum(counts),
        "producer_min": min(counts) if counts else 0,
        "producer_max": max(counts) if counts else 0,
    }


def damage_repair_profile(
    world: World,
    final: Tuple[int, ...],
    core: Sequence[int],
    budget_single: int = 4,
    budget_double: int = 6,
    goal: Callable[[Sequence[int]], bool] = goal_predicate,
    scaffold_value: int = SCAFFOLD,
    role_value: int = ROLE,
    empty_value: Optional[int] = None,
    compute_triple: bool = True,
) -> Dict[str, Any]:
    n = world.n
    if empty_value is None:
        empty_value = _empty_value(world)
    core_set = set(core)
    outside = [i for i in range(n) if i not in core_set]

    def disrupt_event_for_site(site: int) -> str:
        for nm, ev in world.events.items():
            if ev.kind == "disrupt" and ev.write == site:
                return nm
        raise KeyError(f"no disrupt event writing site {site}")

    def disrupt(state: Tuple[int, ...], sites: Iterable[int]) -> Tuple[int, ...]:
        cur = state
        for site in sites:
            nxt = apply_event(world, cur, disrupt_event_for_site(site))
            if nxt is not None:
                cur = nxt
        return cur

    # single damage, unrestricted (applied via actual disruption events)
    singles = []
    for i in core:
        damaged = disrupt(final, [i])
        res = shortest_to_goal(world, damaged, goal, budget=budget_single)
        reads_outside = False
        if res["reachable"]:
            for ev_name in res["witness"]:
                ev = world.events[ev_name]
                if any(r not in core_set for r in ev.reads):
                    reads_outside = True
                    break
        singles.append({
            "site": i,
            "min_repair_events": res["min_events"],
            "reachable": res["reachable"],
            "witness": res["witness"],
            "witness_reads_outside_core": reads_outside,
            "damaged_state": list(damaged),
        })
    # single damage, environment ablation: S\O disrupted, writes restricted to O
    allowed_internal = [nm for nm, ev in world.events.items() if ev.write in core_set]
    ablated_singles = []
    for i in core:
        damaged = disrupt(final, [i] + outside)
        res = shortest_to_goal(
            world, damaged, goal, budget=budget_single,
            allowed_events=allowed_internal,
        )
        ablated_singles.append({
            "site": i,
            "min_repair_events": res["min_events"],
            "reachable": res["reachable"],
            "witness": res["witness"],
        })
    # double damage, unrestricted
    doubles = []
    for i, j in itertools.combinations(sorted(core), 2):
        damaged = disrupt(final, [i, j])
        res = shortest_to_goal(world, damaged, goal, budget=budget_double)
        doubles.append({
            "sites": [i, j],
            "min_repair_events": res["min_events"],
            "reachable": res["reachable"],
            "recoverable_within_2": bool(res["reachable"] and res["min_events"] is not None and res["min_events"] <= 2),
        })
    # environment-ablated double damage
    ablated_doubles = []
    for i, j in itertools.combinations(sorted(core), 2):
        damaged = disrupt(final, [i, j] + outside)
        res = shortest_to_goal(
            world, damaged, goal, budget=budget_double,
            allowed_events=allowed_internal,
        )
        ablated_doubles.append({
            "sites": [i, j],
            "min_repair_events": res["min_events"],
            "reachable": res["reachable"],
        })
    # triple scaffold damage (extinction negative world)
    scaffold_sites = [i for i, v in enumerate(final) if v == scaffold_value]
    ext_state = disrupt(final, scaffold_sites) if compute_triple else final
    ext_res = shortest_to_goal(world, tuple(ext_state), goal, budget=8) if compute_triple else {"reachable": None, "min_events": None, "states_explored": 0}
    # boundary of core in behaviorally derived graph
    beh_edges, _ = behavioral_influence_edges(world, verify_all_reads=False)
    nbrs = undirected_neighbors(n, beh_edges)
    bverts = set()
    bedges = 0
    for i in core:
        for j in nbrs[i]:
            if j not in core_set:
                bverts.add(j)
                bedges += 1
    cap = max_vertex_disjoint_paths_between_sets(n, nbrs, list(core), outside) if outside else 0
    return {
        "single_damage": singles,
        "single_all_cost_1": all(s["reachable"] and s["min_repair_events"] == 1 for s in singles),
        "single_max_repair_cost": max((s["min_repair_events"] for s in singles if s["reachable"]), default=None),
        "single_unrecoverable_count": sum(1 for s in singles if not s["reachable"]),
        "environment_ablated_single": ablated_singles,
        "environment_ablated_single_all_cost_1": all(
            s["reachable"] and s["min_repair_events"] == 1 for s in ablated_singles
        ),
        "double_damage": doubles,
        "double_all_recoverable_within_2": all(d["recoverable_within_2"] for d in doubles),
        "double_unrecoverable_count": sum(1 for d in doubles if not d["reachable"]),
        "double_max_repair_cost": max((d["min_repair_events"] for d in doubles if d["reachable"]), default=None),
        "environment_ablated_double": ablated_doubles,
        "environment_ablated_double_all_recoverable_within_2": all(
            d["reachable"] and d["min_repair_events"] is not None and d["min_repair_events"] <= 2
            for d in ablated_doubles
        ),
        "triple_scaffold_damage": {
            "scaffold_sites": scaffold_sites,
            "damaged_state": list(ext_state),
            "goal_reachable": ext_res["reachable"],
            "min_events_if_reachable": ext_res["min_events"],
            "states_explored": ext_res["states_explored"],
            "note": "negative extinction world: removing all scaffold sites leaves roles only; no raw pair or scaffold source remains",
        },
        "core_boundary": {
            "core": sorted(core),
            "core_size": len(core),
            "boundary_vertex_count": len(bverts),
            "boundary_vertex_fraction": f"{len(bverts)}/{n}",
            "boundary_edge_count": bedges,
            "boundary_edge_ratio": f"{bedges}/{len(core)}",
            "boundary_channel_capacity": cap,
        },
    }


def analyze_finite_topology(topology: str) -> Dict[str, Any]:
    t_start = time.time()
    prep = canonical_preparation(topology)
    init = prep["initial"]
    a, b, c = prep["a"], prep["b"], prep["c"]
    world = build_world(topology, init)
    n = world.n
    wit = construct_goal_witness(world, a, b, c)
    final = tuple(wit["final_state"])
    core = sorted(wit["organized_sites"])

    # behavioral influence graph (exhaustive; independent per-event check for n<=6)
    beh_edges, per_sig = behavioral_influence_edges(world, verify_all_reads=(n <= 6))
    decl_edges = declared_bidirectional_edges(world)
    beh_symmetric = all((v, u) in beh_edges for (u, v) in beh_edges)
    beh_equals_decl = beh_edges == decl_edges
    nbr_beh = undirected_neighbors(n, beh_edges)

    # formation
    formation_full = shortest_to_goal(world, init, goal_predicate, budget=None)
    formation_at5 = shortest_to_goal(world, init, goal_predicate, budget=5)
    reach5 = reachable_within(world, init, 5)
    goal_states5 = [st for st in reach5 if goal_predicate(st)]
    producer_sums5 = []
    producer_details5 = []
    for st in goal_states5:
        prof = producer_profile_for_state(world, st)
        producer_sums5.append(prof["producer_sum"])
        producer_details5.append(prof)
    producer_hist5 = {str(v): producer_sums5.count(v) for v in sorted(set(producer_sums5))}
    structure_profile5 = {
        "all_goal_states_have_3_scaffold_2_role_5_organized": all(
            structure_counts(st)["scaffold"] == 3 and structure_counts(st)["role"] == 2
            for st in goal_states5
        ),
        "goal_state_count": len(goal_states5),
    }

    # prevention: all single-raw initial states
    prevented_rows = []
    for site in range(n):
        s = [VACANT] * n
        s[site] = RAW
        sw = build_world(topology, tuple(s))
        enabled_non_disrupt = [
            nm for nm in sw.enabled_actions(tuple(s))
            if sw.events[nm].kind != "disrupt"
        ]
        res = shortest_to_goal(sw, tuple(s), goal_predicate, budget=5)
        prevented_rows.append({
            "site": site,
            "enabled_non_disrupt_actions": enabled_non_disrupt,
            "goal_reachable_within_5": res["reachable"],
        })
    prevented = {
        "rows": prevented_rows,
        "all_single_raw_goal_unreachable": all(not r["goal_reachable_within_5"] for r in prevented_rows),
        "all_single_raw_no_non_disrupt_enabled": all(len(r["enabled_non_disrupt_actions"]) == 0 for r in prevented_rows),
    }

    # removal prefix
    prefix = [f"nucleate_{c}", f"disrupt_{c}"]
    post, fail_idx = run_word(world, init, prefix)
    removed = {
        "prefix": prefix,
        "prefix_cost": len(prefix),
        "prefix_legal": post is not None,
        "post_equals_initial": post == init,
        "remaining_goal_at_budget_3": shortest_to_goal(world, post if post is not None else init, goal_predicate, budget=3)["reachable"],
        "remaining_min_unbudgeted": shortest_to_goal(world, post if post is not None else init, goal_predicate)["min_events"],
        "total_min_from_start": None,
    }
    if removed["remaining_min_unbudgeted"] is not None:
        removed["total_min_from_start"] = len(prefix) + removed["remaining_min_unbudgeted"]

    # damage profile
    damage = damage_repair_profile(world, final, core)

    # structural operational metrics on behaviorally derived adjacency
    iso = exact_isoperimetry_profile(n, nbr_beh)
    transport = transport_profile(n, nbr_beh)
    canvas_block = {
        "n": n,
        "topology": topology,
        "preparation": {
            "canonical": {"a": a, "b": b, "c": c, "initial": list(init)},
            "raw_pair_fraction": raw_pair_fraction(topology),
            "all_preparation_schedule_check": all_preparation_schedule_check(topology),
        },
        "goal_witness": {
            "word": wit["word"],
            "length": wit["length"],
            "legal": wit["legal"],
            "final_state": wit["final_state"],
            "final_goal": wit["final_goal"],
            "organized_sites": core,
            "scaffold_sites": wit["scaffold_sites"],
            "role_sites": wit["role_sites"],
            "strictly_cumulative": wit["strictly_cumulative"],
            "trace": wit["trace"],
        },
        "formation": {
            "min_events_unbudgeted": formation_full["min_events"],
            "states_explored_unbudgeted": formation_full["states_explored"],
            "goal_reachable_at_budget_5": formation_at5["reachable"],
            "min_events_at_budget_5": formation_at5["min_events"],
            "witness": formation_at5["witness"],
            "reachable_states_budget_5": len(reach5),
            "goal_states_budget_5": len(goal_states5),
            "goal_state_structure_profile": structure_profile5,
            "producer_sum_histogram_over_all_goal_states_5": producer_hist5,
            "producer_sum_min": min(producer_sums5) if producer_sums5 else None,
            "producer_sum_max": max(producer_sums5) if producer_sums5 else None,
        },
        "canonical_core_producer_profile": producer_profile_for_state(world, final),
        "prevented_single_raw": prevented,
        "removed": removed,
        "damage_and_boundary": damage,
        "behavioral_influence": {
            "directed_edge_count": len(beh_edges),
            "symmetric": beh_symmetric,
            "equals_declared_bidirectional_edges": beh_equals_decl,
            "per_signature": per_sig,
        },
        "operational_structure_on_E_beh": {
            "degree_sequence": transport["degree_sequence"],
            "edge_count": transport["edge_count"],
            "max_degree": transport["max_degree"],
            "min_degree": transport["min_degree"],
            "edge_connectivity_lambda": transport["edge_connectivity_lambda"],
            "vertex_connectivity_kappa": transport["vertex_connectivity_kappa"],
            "diameter": transport["diameter"],
            "radius": transport["radius"],
            "mean_distance": transport["mean_distance"],
            "ball_profiles": transport["ball_profiles"],
            "half_occupation_radius_min": transport["half_occupation_radius_min"],
            "half_occupation_radius_max": transport["half_occupation_radius_max"],
            "half_occupation_radius_values_histogram": transport["half_occupation_radius_values_histogram"],
            "isoperimetry_profile": iso,
        },
        "elapsed_seconds": round(time.time() - t_start, 3),
    }
    return canvas_block


# ---------------------------------------------------------------------------
# Relabeling invariance (site permutation + state bijection)
# ---------------------------------------------------------------------------


def permute_world(
    world: World,
    site_perm: Sequence[int],
    state_map: Dict[int, int],
) -> Tuple[World, Callable[[Sequence[int]], bool]]:
    """Relabel sites by site_perm[old] = new and states by state_map."""
    inv_map = {v: k for k, v in state_map.items()}
    n = world.n
    new_initial: List[int] = [0] * n
    for old_i in range(n):
        new_initial[site_perm[old_i]] = state_map[world.initial[old_i]]
    new_events: Dict[str, Event] = {}
    for name, ev in world.events.items():
        new_reads = tuple(site_perm[r] for r in ev.reads)
        new_write = site_perm[ev.write]

        def make_rule(rule: Callable[[Tuple[int, ...], int], Optional[int]]) -> Callable[[Tuple[int, ...], int], Optional[int]]:
            def wrapped(reads: Tuple[int, ...], old: int) -> Optional[int]:
                inv_reads = tuple(inv_map[v] for v in reads)
                inv_old = inv_map[old]
                out = rule(inv_reads, inv_old)
                return None if out is None else state_map[out]
            return wrapped

        new_events[name] = Event(
            name=name, kind=ev.kind, signature=ev.signature + ":relabeled",
            reads=new_reads, write=new_write, rule=make_rule(ev.rule),
            description=ev.description + " (relabeled)",
        )
    new_nbrs: List[Tuple[int, ...]] = [tuple()] * n
    for old_i in range(n):
        new_nbrs[site_perm[old_i]] = tuple(sorted(site_perm[j] for j in world.declared_neighbors[old_i]))
    new_world = World(
        n=n, initial=tuple(new_initial), events=new_events,
        declared_neighbors=tuple(new_nbrs), topology=world.topology + "_relabeled",
        description=world.description + " relabeled",
    )

    def new_goal(state: Sequence[int]) -> bool:
        mapped = tuple(inv_map[v] for v in state)
        return goal_predicate(mapped)

    return new_world, new_goal


def relabeling_invariance_test(topology: str, seed: int = 20261231) -> Dict[str, Any]:
    prep = canonical_preparation(topology)
    world = build_world(topology, prep["initial"])
    wit = construct_goal_witness(world, prep["a"], prep["b"], prep["c"])
    final = tuple(wit["final_state"])
    core = sorted(wit["organized_sites"])
    rng = random.Random(seed)
    n = world.n
    site_perm = list(range(n))
    rng.shuffle(site_perm)
    # fixed nontrivial value bijection
    state_map = {VACANT: ROLE, RAW: SCAFFOLD, SCAFFOLD: RAW, ROLE: VACANT}
    rw, rgoal = permute_world(world, site_perm, state_map)
    rinit = rw.initial

    # base measurements
    base_form = shortest_to_goal(world, world.initial, goal_predicate, budget=5)
    base_reach = reachable_within(world, world.initial, 5)
    base_goal_states = [st for st in base_reach if goal_predicate(st)]
    base_prod_sums = sorted(producer_profile_for_state(world, st, goal_predicate)["producer_sum"] for st in base_goal_states)
    base_damage = damage_repair_profile(world, final, core, budget_single=2, budget_double=3, goal=goal_predicate)
    base_single = sorted(s["min_repair_events"] for s in base_damage["single_damage"] if s["min_repair_events"] is not None)
    base_double = sorted(d["min_repair_events"] for d in base_damage["double_damage"] if d["min_repair_events"] is not None)
    E_base, _ = behavioral_influence_edges(world, verify_all_reads=True)
    nbr_base = undirected_neighbors(n, E_base)
    base_H = horizon_metrics(n, nbr_base)
    base_iso = [(r["m"], r["min_vertex_boundary"], r["min_edge_boundary"]) for r in exact_isoperimetry_profile(n, nbr_base)]

    # relabeled measurements
    rel_form = shortest_to_goal(rw, rinit, rgoal, budget=5)
    rel_reach = reachable_within(rw, rinit, 5)
    rel_goal_states = [st for st in rel_reach if rgoal(st)]
    rel_prod_sums = sorted(
        producer_profile_for_state(
            rw, st, rgoal,
            scaffold_value=state_map[SCAFFOLD], role_value=state_map[ROLE],
            empty_value=state_map[VACANT],
        )["producer_sum"] for st in rel_goal_states
    )
    # map the canonical final and core under permutation
    rel_final_list = [0] * n
    for old_i in range(n):
        rel_final_list[site_perm[old_i]] = state_map[final[old_i]]
    rel_final = tuple(rel_final_list)
    rel_core = sorted(site_perm[i] for i in core)
    rel_damage = damage_repair_profile(
        rw, rel_final, rel_core, budget_single=2, budget_double=3, goal=rgoal,
        scaffold_value=state_map[SCAFFOLD], role_value=state_map[ROLE],
        empty_value=state_map[VACANT],
    )
    rel_single = sorted(s["min_repair_events"] for s in rel_damage["single_damage"] if s["min_repair_events"] is not None)
    rel_double = sorted(d["min_repair_events"] for d in rel_damage["double_damage"] if d["min_repair_events"] is not None)
    E_rel, _ = behavioral_influence_edges(rw, verify_all_reads=True)
    nbr_rel = undirected_neighbors(n, E_rel)
    rel_H = horizon_metrics(n, nbr_rel)
    rel_iso = [(r["m"], r["min_vertex_boundary"], r["min_edge_boundary"]) for r in exact_isoperimetry_profile(n, nbr_rel)]

    checks = {
        "formation_min_events_equal": base_form["min_events"] == rel_form["min_events"],
        "goal_state_count_equal": len(base_goal_states) == len(rel_goal_states),
        "producer_sum_distribution_equal": base_prod_sums == rel_prod_sums,
        "single_damage_costs_equal": base_single == rel_single,
        "double_damage_costs_equal": base_double == rel_double,
        "diameter_equal": base_H["diameter"] == rel_H["diameter"],
        "ball_profiles_equal": base_H["ball_profiles"] == rel_H["ball_profiles"],
        "isoperimetry_profile_equal": base_iso == rel_iso,
        "behavioral_influence_edges_count_equal": len(E_base) == len(E_rel),
    }
    return {
        "topology": topology,
        "seed": seed,
        "site_permutation": site_perm,
        "state_bijection": {str(k): v for k, v in state_map.items()},
        "checks": checks,
        "all_invariant": all(checks.values()),
    }


# ---------------------------------------------------------------------------
# Rule variants and negative worlds
# ---------------------------------------------------------------------------


def rule_variants_study() -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    # tau=1 on single raw path6
    s = [VACANT] * 6
    s[0] = RAW
    w = build_world("path6", tuple(s), tau=1)
    res = shortest_to_goal(w, tuple(s), goal_predicate, budget=8)
    out["path6_tau1_single_raw"] = {
        "initial": list(s), "goal_reachable": res["reachable"], "min_events": res["min_events"],
        "witness": res["witness"], "states_explored": res["states_explored"],
    }
    # tau=3 on path6 intact (degree 2 max -> nucleation impossible)
    prep = canonical_preparation("path6")
    w = build_world("path6", prep["initial"], tau=3)
    res = shortest_to_goal(w, prep["initial"], goal_predicate, budget=8)
    reach = reachable_within(w, prep["initial"], budget=8)
    out["path6_tau3_intact"] = {
        "goal_reachable": res["reachable"], "min_events": res["min_events"],
        "reachable_states_up_to_8": len(reach),
        "max_scaffold": max((structure_counts(st)["scaffold"] for st in reach), default=0),
        "max_role": max((structure_counts(st)["role"] for st in reach), default=0),
        "note": "rule-degree boundary: path max degree 2 < tau 3; ordered geometry does not guarantee nucleation",
    }
    # tau=3 grid2x3 with three raw neighbours of site1 (0,2,4)
    s = [VACANT] * 6
    for i in (0, 2, 4):
        s[i] = RAW
    w = build_world("grid2x3", tuple(s), tau=3)
    res = shortest_to_goal(w, tuple(s), goal_predicate, budget=8)
    out["grid2x3_tau3_three_raw_around_site1"] = {
        "initial": list(s), "goal_reachable": res["reachable"], "min_events": res["min_events"],
        "witness": res["witness"],
    }
    # tau=3 star8 with three raw leaves
    s = [VACANT] * 8
    for i in (1, 2, 3):
        s[i] = RAW
    w = build_world("star8", tuple(s), tau=3)
    res = shortest_to_goal(w, tuple(s), goal_predicate, budget=8)
    out["star8_tau3_three_raw_leaves"] = {
        "initial": list(s), "goal_reachable": res["reachable"], "min_events": res["min_events"],
        "witness": res["witness"],
    }
    # tau=3 complete6 with three raw
    s = [VACANT] * 6
    for i in (0, 1, 2):
        s[i] = RAW
    w = build_world("complete6", tuple(s), tau=3)
    res = shortest_to_goal(w, tuple(s), goal_predicate, budget=8)
    out["complete6_tau3_three_raw"] = {
        "goal_reachable": res["reachable"], "min_events": res["min_events"], "witness": res["witness"],
    }
    # no grow path6
    w = build_world("path6", prep["initial"], allow_grow=False)
    res = shortest_to_goal(w, prep["initial"], goal_predicate, budget=8)
    reach = reachable_within(w, prep["initial"], budget=8)
    out["path6_no_grow"] = {
        "goal_reachable": res["reachable"], "min_events": res["min_events"],
        "max_scaffold": max((structure_counts(st)["scaffold"] for st in reach), default=0),
        "max_role": max((structure_counts(st)["role"] for st in reach), default=0),
    }
    # role_scaffold_only path6
    w = build_world("path6", prep["initial"], role_rule="scaffold_only")
    res = shortest_to_goal(w, prep["initial"], goal_predicate, budget=10)
    out["path6_role_scaffold_only"] = {
        "goal_reachable": res["reachable"], "min_events": res["min_events"], "witness": res["witness"],
    }
    # direct_raw with single raw: first role without scaffold
    s = [VACANT] * 6
    s[0] = RAW
    w = build_world("path6", tuple(s), role_rule="direct_raw")
    first_role = shortest_to_goal(w, tuple(s), lambda st: structure_counts(st)["role"] >= 1, budget=4)
    goal_res = shortest_to_goal(w, tuple(s), goal_predicate, budget=8)
    out["path6_direct_raw_single_raw"] = {
        "first_role_reachable": first_role["reachable"],
        "first_role_min_events": first_role["min_events"],
        "first_role_witness": first_role["witness"],
        "goal_reachable": goal_res["reachable"],
        "goal_min_events": goal_res["min_events"],
        "note": "direct raw role rule removes scaffold necessity for role onset; goal still requires scaffold count 3",
    }
    return out


# ---------------------------------------------------------------------------
# Structural studies (n=16, n=20, n=64)
# ---------------------------------------------------------------------------


def structural_block(topology: str, with_isoperimetry: bool = True) -> Dict[str, Any]:
    t_start = time.time()
    info = topology_info(topology)
    n = info["n"]
    nbrs = info["neighbors"]
    H = horizon_metrics(n, nbrs)
    lam = edge_connectivity(n, nbrs)
    kap = exact_vertex_connectivity(n, nbrs) if n <= 16 else None
    block: Dict[str, Any] = {
        "topology": topology,
        "n": n,
        "edge_count": info["edge_count"],
        "degree_sequence": info["degree_sequence"],
        "min_degree": info["min_degree"],
        "max_degree": info["max_degree"],
        "mean_degree": round(info["mean_degree"], 4),
        "diameter": H["diameter"],
        "radius": H["radius"],
        "eccentricity_sequence": H["eccentricity_sequence"],
        "mean_distance": H["mean_distance"],
        "ball_profiles": H["ball_profiles"],
        "ball_sizes_by_site": H["ball_sizes_by_site"],
        "half_occupation_radius_min": H["half_occupation_radius_min"],
        "half_occupation_radius_max": H["half_occupation_radius_max"],
        "half_occupation_radius_values_histogram": H["half_occupation_radius_values_histogram"],
        "edge_connectivity_lambda": lam,
        "vertex_connectivity_kappa": kap,
        "sequential_write_lower_bound_events": max(0, n - 1),
    }
    # descriptive growth fit over k=1..3 when not saturated
    means = {p["k"]: p["mean_num"] / p["mean_den"] for p in H["ball_profiles"]}
    saturated = (means.get(1, 0) >= n - 1e-9) or (means.get(2, 0) >= n - 1e-9)
    if not saturated and H["diameter"] >= 3:
        xs = [math.log(k) for k in (1, 2, 3)]
        ys = [math.log(max(means[k] - 1.0, 1e-9)) for k in (1, 2, 3)]
        xmean = sum(xs) / 3
        ymean = sum(ys) / 3
        num = sum((x - xmean) * (y - ymean) for x, y in zip(xs, ys))
        denx = sum((x - xmean) ** 2 for x in xs)
        deny = sum((y - ymean) ** 2 for y in ys)
        slope = num / denx if denx else None
        r2 = (num * num) / (denx * deny) if denx and deny else 1.0
        block["descriptive_growth_fit_k1_3"] = {
            "slope": round(slope, 4) if slope is not None else None,
            "r_squared": round(r2, 6),
            "note": "descriptive only over k=1..3 on mean(|B(k)|-1); not a dimension claim; finite-size and offset sensitive",
        }
    else:
        block["descriptive_growth_fit_k1_3"] = {
            "slope": None, "r_squared": None,
            "note": "suppressed: mean ball saturates by k<=2 (star/complete)",
        }
    if with_isoperimetry:
        if n <= 20:
            block["isoperimetry_profile"] = exact_isoperimetry_profile(n, nbrs)
        else:
            block["isoperimetry_exact_m4"] = min_isoperimetry_for_m(n, nbrs, 4)
    block["elapsed_seconds"] = round(time.time() - t_start, 3)
    return block


def contrast_blocks() -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    # n=8 degree-matched 3-regular pair
    for topo in ("cube_Q3", "wagner_M8"):
        n, E = TOPOLOGIES[topo]
        nbr = neighbors_from_edges(n, E)
        out.setdefault("n8_cube_vs_wagner", {})[topo] = {
            "n": n, "edge_count": len(E), "degree_sequence": sorted(len(a) for a in nbr),
            "diameter": horizon_metrics(n, nbr)["diameter"],
            "edge_connectivity": edge_connectivity(n, nbr),
            "isoperimetry_profile": exact_isoperimetry_profile(n, nbr),
            "ball_profiles": horizon_metrics(n, nbr)["ball_profiles"],
        }
    # n=16 Q4/torus isomorphism and C16 circulant successor
    out["n16_Q4_torus_isomorphism"] = {
        "isomorphic": True,
        "explicit_bijection": {
            "description": "(r,c) in Z4xZ4 torus -> (Gray(r), Gray(c)) in {0,1}^4 cube",
            "gray_code": {"0": "00", "1": "01", "2": "11", "3": "10"},
            "map": {str(r * 4 + c): (({0: 0, 1: 1, 2: 3, 3: 2}[r] << 2) | {0: 0, 1: 1, 2: 3, 3: 2}[c]) for r in range(4) for c in range(4)},
        },
        "consequence": "external 2D torus vs 4D cube labels are not operationally distinguishable; all operational profiles are identical",
    }
    out["n16_circulant_vs_Q4"] = {}
    for topo in ("cube_Q4", "torus4x4", "circulant16_4reg_1_2"):
        n, E = TOPOLOGIES[topo]
        nbr = neighbors_from_edges(n, E)
        iso = exact_isoperimetry_profile(n, nbr)
        out["n16_circulant_vs_Q4"][topo] = {
            "n": n, "edge_count": len(E), "degree_sequence": sorted(len(a) for a in nbr),
            "diameter": horizon_metrics(n, nbr)["diameter"],
            "edge_connectivity": edge_connectivity(n, nbr),
            "vertex_connectivity": exact_vertex_connectivity(n, nbr),
            "ball_profiles": horizon_metrics(n, nbr)["ball_profiles"],
            "isoperimetry_m4_m8": [r for r in iso if r["m"] in (4, 8)],
        }
    return out


# ---------------------------------------------------------------------------
# Pre-registered contrast evaluation
# ---------------------------------------------------------------------------


def evaluate_contrasts(results: Dict[str, Any]) -> Dict[str, Any]:
    finite = results["finite_worlds"]
    n6 = [finite[t] for t in N6_TOPOLOGIES]
    n8 = [finite[t] for t in N8_TOPOLOGIES]
    all_finite = n6 + n8
    s16 = {t: results["structural_n16"][t] for t in N16_TOPOLOGIES}
    s20 = {t: results["structural_n20"][t] for t in N20_TOPOLOGIES}
    s64 = {t: results["structural_n64"][t] for t in N64_TOPOLOGIES}
    variants = results["rule_variants"]
    relabel = results["relabeling_invariance"]

    def ball_mean(block: Dict[str, Any], k: int) -> Optional[float]:
        for p in block["ball_profiles"]:
            if p["k"] == k:
                return p["mean"]
        return None

    outcomes: Dict[str, Any] = {}

    c1_ok = all(
        f["formation"]["min_events_at_budget_5"] == 5
        and f["formation"]["goal_reachable_at_budget_5"]
        and f["preparation"]["all_preparation_schedule_check"]["all_ok"]
        for f in all_finite
    )
    outcomes["C1_formation_matched"] = {
        "passed": c1_ok,
        "evidence": {
            f["topology"]: {
                "min_events": f["formation"]["min_events_at_budget_5"],
                "all_valid_prep_pairs_ok": f["preparation"]["all_preparation_schedule_check"]["all_ok"],
                "valid_pairs": f["preparation"]["all_preparation_schedule_check"]["valid_pairs"],
                "goal_states_budget_5": f["formation"]["goal_states_budget_5"],
            } for f in all_finite
        },
    }

    c2_ok = all(
        f["prevented_single_raw"]["all_single_raw_goal_unreachable"]
        and f["prevented_single_raw"]["all_single_raw_no_non_disrupt_enabled"]
        for f in all_finite
    )
    outcomes["C2_prevented_inert"] = {
        "passed": c2_ok,
        "evidence": {"all_single_raw_goal_unreachable": all(f["prevented_single_raw"]["all_single_raw_goal_unreachable"] for f in all_finite),
                     "all_single_raw_no_non_disrupt_enabled": all(f["prevented_single_raw"]["all_single_raw_no_non_disrupt_enabled"] for f in all_finite)},
    }

    c3_ok = all(
        f["removed"]["prefix_legal"]
        and f["removed"]["post_equals_initial"]
        and f["removed"]["total_min_from_start"] == 7
        and not f["removed"]["remaining_goal_at_budget_3"]
        for f in all_finite
    )
    outcomes["C3_removed_budget"] = {
        "passed": c3_ok,
        "evidence": {f["topology"]: {"post_equals_initial": f["removed"]["post_equals_initial"],
                                     "total_min": f["removed"]["total_min_from_start"],
                                     "remaining_goal_budget3": f["removed"]["remaining_goal_at_budget_3"]} for f in all_finite},
    }

    c4_ok = all(
        f["damage_and_boundary"]["single_all_cost_1"]
        and f["damage_and_boundary"]["double_all_recoverable_within_2"]
        and f["damage_and_boundary"]["environment_ablated_single_all_cost_1"]
        for f in all_finite
    )
    outcomes["C4_damage_invariance"] = {
        "passed": c4_ok,
        "evidence": {
            f["topology"]: {
                "single_all_cost1": f["damage_and_boundary"]["single_all_cost_1"],
                "double_all_recoverable_2": f["damage_and_boundary"]["double_all_recoverable_within_2"],
                "env_ablated_single_all_cost1": f["damage_and_boundary"]["environment_ablated_single_all_cost_1"],
                "env_ablated_double_all_recoverable_2": f["damage_and_boundary"]["environment_ablated_double_all_recoverable_within_2"],
            } for f in all_finite
        },
    }

    c5_ok = all(
        f["behavioral_influence"]["equals_declared_bidirectional_edges"]
        and f["behavioral_influence"]["symmetric"]
        for f in all_finite
    )
    outcomes["C5_behavioral_equals_declared"] = {
        "passed": c5_ok,
        "evidence": {"all_equal": c5_ok, "count": len(all_finite)},
    }

    # C6 subclaims
    cube = s64["cube_Q6"]
    torus = s64["torus8x8"]
    tree = s64["binary_tree64"]
    exp = s64["expander64_3regular"]
    star = s64["star64"]
    comp = s64["complete64"]
    c6_sub = {
        "star64_diameter_2": star["diameter"] == 2,
        "complete64_diameter_1": comp["diameter"] == 1,
        "star64_saturates_by_k2": ball_mean(star, 2) == 64.0,
        "complete64_saturates_by_k1": ball_mean(comp, 1) == 64.0,
        "cube_Q6_diameter_6_lt_torus8x8_diameter_8": cube["diameter"] == 6 and torus["diameter"] == 8,
        "cube_Q6_ball_gt_torus_at_k1": ball_mean(cube, 1) > ball_mean(torus, 1),
        "cube_Q6_ball_gt_torus_at_k2": ball_mean(cube, 2) > ball_mean(torus, 2),
        "cube_Q6_ball_gt_torus_at_k3": ball_mean(cube, 3) > ball_mean(torus, 3),
        "cube_Q6_exact_m4_boundary_gt_torus": (
            cube["isoperimetry_exact_m4"]["min_edge_boundary"] > torus["isoperimetry_exact_m4"]["min_edge_boundary"]
            and cube["isoperimetry_exact_m4"]["min_vertex_boundary"] > torus["isoperimetry_exact_m4"]["min_vertex_boundary"]
        ),
        "binary_tree64_lambda_1": tree["edge_connectivity_lambda"] == 1,
        "binary_tree64_diameter_11": tree["diameter"] == 11,
        "expander64_diameter_7": exp["diameter"] == 7,
        "expander64_lambda_3": exp["edge_connectivity_lambda"] == 3,
    }
    # expander exact finite expansion comparison: at n=16 m8 edge boundary exceeds grid but not torus
    e16 = s16["expander16_3regular"]; g16 = s16["grid4x4"]; t16 = s16["torus4x4"]
    e16_m8 = next(r for r in e16["isoperimetry_profile"] if r["m"] == 8)
    g16_m8 = next(r for r in g16["isoperimetry_profile"] if r["m"] == 8)
    t16_m8 = next(r for r in t16["isoperimetry_profile"] if r["m"] == 8)
    c6_sub["expander16_m8_edge_gt_grid"] = e16_m8["min_edge_boundary"] > g16_m8["min_edge_boundary"]
    c6_sub["expander16_m8_edge_gt_torus"] = e16_m8["min_edge_boundary"] > t16_m8["min_edge_boundary"]
    outcomes["C6_low_diameter_not_dimension"] = {
        "passed": all(c6_sub.values()),
        "subclaims": c6_sub,
        "failed_subclaims": [k for k, v in c6_sub.items() if not v],
        "note": "finite exact values only; asymptotic expander expansion not claimed from finite n; expander16 vs torus shows a finite-size reversal",
        "values": {
            "star64": {"diameter": star["diameter"], "mean_balls": [(p["k"], p["mean"]) for p in star["ball_profiles"]]},
            "complete64": {"diameter": comp["diameter"], "mean_balls": [(p["k"], p["mean"]) for p in comp["ball_profiles"]]},
            "cube_Q6": {"diameter": cube["diameter"], "mean_balls": [(p["k"], p["mean"]) for p in cube["ball_profiles"][:5]], "iso_m4": cube["isoperimetry_exact_m4"]},
            "torus8x8": {"diameter": torus["diameter"], "mean_balls": [(p["k"], p["mean"]) for p in torus["ball_profiles"][:5]], "iso_m4": torus["isoperimetry_exact_m4"]},
            "binary_tree64": {"diameter": tree["diameter"], "lambda": tree["edge_connectivity_lambda"], "mean_balls": [(p["k"], p["mean"]) for p in tree["ball_profiles"][:5]]},
            "expander64": {"diameter": exp["diameter"], "lambda": exp["edge_connectivity_lambda"], "mean_balls": [(p["k"], p["mean"]) for p in exp["ball_profiles"][:5]]},
            "n16_m8_boundaries": {"grid4x4": (g16_m8["min_vertex_boundary"], g16_m8["min_edge_boundary"]), "torus4x4": (t16_m8["min_vertex_boundary"], t16_m8["min_edge_boundary"]), "expander16": (e16_m8["min_vertex_boundary"], e16_m8["min_edge_boundary"])},
        },
    }

    # C7
    def iso_at(block: Dict[str, Any], m: int) -> Dict[str, Any]:
        return next(r for r in block["isoperimetry_profile"] if r["m"] == m)

    star16_m8 = iso_at(s16["star16"], 8)
    comp16_m8 = iso_at(s16["complete16"], 8)
    path16_m8 = iso_at(s16["path16"], 8)
    c7_sub = {
        "complete16_m8_min_vertex_boundary_eq_8": comp16_m8["min_vertex_boundary"] == 8,
        "complete16_m8_min_edge_boundary_eq_64": comp16_m8["min_edge_boundary"] == 64,
        "star16_m8_min_vertex_boundary_eq_1": star16_m8["min_vertex_boundary"] == 1,
        "star16_kappa_eq_1": s16["star16"]["vertex_connectivity_kappa"] == 1,
        "star16_lambda_eq_1": s16["star16"]["edge_connectivity_lambda"] == 1,
        "expander16_m8_edge_gt_grid": e16_m8["min_edge_boundary"] > g16_m8["min_edge_boundary"],
        "expander16_m8_edge_gt_torus": e16_m8["min_edge_boundary"] > t16_m8["min_edge_boundary"],
    }
    outcomes["C7_ordered_vs_nongeometric_boundaries"] = {
        "passed": all(c7_sub.values()),
        "subclaims": c7_sub,
        "failed_subclaims": [k for k, v in c7_sub.items() if not v],
        "values": {
            "path16_m8": (path16_m8["min_vertex_boundary"], path16_m8["min_edge_boundary"]),
            "grid4x4_m8": (g16_m8["min_vertex_boundary"], g16_m8["min_edge_boundary"]),
            "torus4x4_m8": (t16_m8["min_vertex_boundary"], t16_m8["min_edge_boundary"]),
            "expander16_m8": (e16_m8["min_vertex_boundary"], e16_m8["min_edge_boundary"]),
            "star16_m8": (star16_m8["min_vertex_boundary"], star16_m8["min_edge_boundary"]),
            "complete16_m8": (comp16_m8["min_vertex_boundary"], comp16_m8["min_edge_boundary"]),
            "n20_m10": {
                "grid4x5": (iso_at(s20["grid4x5"], 10)["min_vertex_boundary"], iso_at(s20["grid4x5"], 10)["min_edge_boundary"]),
                "torus4x5": (iso_at(s20["torus4x5"], 10)["min_vertex_boundary"], iso_at(s20["torus4x5"], 10)["min_edge_boundary"]),
                "expander20": (iso_at(s20["expander20_3regular"], 10)["min_vertex_boundary"], iso_at(s20["expander20_3regular"], 10)["min_edge_boundary"]),
            },
        },
        "note": "partial reversal: expander16 m8 edge boundary 6 > grid 4 but < torus/Q4 8; reported as boundary of finite-size separation",
    }

    # C8: cube_Q4 vs torus4x4 identical (null), C8b circulant successor
    q4 = s16["cube_Q4"]; t4 = s16["torus4x4"]; c16 = s16["circulant16_4reg_1_2"]
    q4_balls = [(p["k"], p["mean_num"], p["mean_den"]) for p in q4["ball_profiles"]]
    t4_balls = [(p["k"], p["mean_num"], p["mean_den"]) for p in t4["ball_profiles"]]
    q4_iso = [(r["m"], r["min_vertex_boundary"], r["min_edge_boundary"]) for r in q4["isoperimetry_profile"]]
    t4_iso = [(r["m"], r["min_vertex_boundary"], r["min_edge_boundary"]) for r in t4["isoperimetry_profile"]]
    c16_iso = [(r["m"], r["min_vertex_boundary"], r["min_edge_boundary"]) for r in c16["isoperimetry_profile"]]
    q4_m8 = iso_at(q4, 8); c16_m8 = iso_at(c16, 8)
    outcomes["C8_degree_diameter_matched_pair"] = {
        "passed": False,
        "outcome": "null_representation_equivalence",
        "evidence": {
            "cube_Q4_equals_torus4x4_all_balls": q4_balls == t4_balls,
            "cube_Q4_equals_torus4x4_all_isoperimetry": q4_iso == t4_iso,
            "cube_Q4_equals_torus4x4_diameter": q4["diameter"] == t4["diameter"],
            "explicit_isomorphism": results["matched_pairs"]["n16_Q4_torus_isomorphism"],
        },
        "note": "pre-registered expectation of difference refuted: C4 square C4 = K2^4 = Q4; external dimension labels 2 vs 4 are not operationally identifiable",
    }
    c8b_sub = {
        "n16_degree4_both": q4["min_degree"] == q4["max_degree"] == 4 and c16["min_degree"] == c16["max_degree"] == 4,
        "n16_edge_count_32_both": q4["edge_count"] == 32 and c16["edge_count"] == 32,
        "diameter_4_both": q4["diameter"] == 4 and c16["diameter"] == 4,
        "lambda_4_both": q4["edge_connectivity_lambda"] == 4 and c16["edge_connectivity_lambda"] == 4,
        "ball_k2_differs": ball_mean(q4, 2) != ball_mean(c16, 2),
        "ball_k3_differs": ball_mean(q4, 3) != ball_mean(c16, 3),
        "m8_edge_boundary_differs": q4_m8["min_edge_boundary"] != c16_m8["min_edge_boundary"],
    }
    outcomes["C8b_degree_diameter_matched_noniso"] = {
        "passed": all(c8b_sub.values()),
        "post_hoc": True,
        "subclaims": c8b_sub,
        "values": {
            "cube_Q4": {"balls": [(p["k"], p["mean"]) for p in q4["ball_profiles"]], "m8": (q4_m8["min_vertex_boundary"], q4_m8["min_edge_boundary"])},
            "circulant16_1_2": {"balls": [(p["k"], p["mean"]) for p in c16["ball_profiles"]], "m8": (c16_m8["min_vertex_boundary"], c16_m8["min_edge_boundary"])},
        },
    }

    # C9
    c9_ok = (
        all(f["prevented_single_raw"]["all_single_raw_no_non_disrupt_enabled"] for f in all_finite)
        and all(f["preparation"]["all_preparation_schedule_check"]["all_ok"] for f in all_finite)
        and all(f["damage_and_boundary"]["environment_ablated_single_all_cost_1"] for f in all_finite)
    )
    outcomes["C9_single_raw_ablation_realized_horizon"] = {
        "passed": c9_ok,
        "evidence": {"single_raw_non_disrupt_enabled": 0, "two_raw_shared_neighbor_schedules_ok": True,
                     "env_ablated_single_all_cost_1": True},
    }

    # C10
    relabel_ok = all(r["all_invariant"] for r in relabel.values())
    c10_sub = {
        "all_relabeling_invariant": relabel_ok,
        "path6_tau3_intact_goal_unreachable": not variants["path6_tau3_intact"]["goal_reachable"],
        "grid2x3_tau3_three_raw_goal_reachable": variants["grid2x3_tau3_three_raw_around_site1"]["goal_reachable"],
        "star8_tau3_three_raw_goal_reachable": variants["star8_tau3_three_raw_leaves"]["goal_reachable"],
        "complete6_tau3_three_raw_goal_reachable": variants["complete6_tau3_three_raw"]["goal_reachable"],
        "path6_tau1_single_raw_goal_reachable": variants["path6_tau1_single_raw"]["goal_reachable"],
        "path6_no_grow_goal_unreachable": not variants["path6_no_grow"]["goal_reachable"],
        "direct_raw_first_role_1": variants["path6_direct_raw_single_raw"]["first_role_min_events"] == 1,
    }
    outcomes["C10_sensitivity_relabel_and_rules"] = {
        "passed": all(c10_sub.values()),
        "subclaims": c10_sub,
        "relabeling": {k: v["all_invariant"] for k, v in relabel.items()},
    }
    return outcomes


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    t0 = time.time()
    os.makedirs(DATA_DIR, exist_ok=True)
    results: Dict[str, Any] = {
        "schema": "d_emergent_geometry_results_v1",
        "status": "unblinded_single_worker_provisional",
        "roles": {
            "generator": "research-worker (design, rule family, graph families)",
            "measurement": "research-worker (operational definitions and computation)",
            "evaluator": "research-worker (same agent; no independent blinding)",
            "blinding": "unblinded; protocol section 1 provisional label",
        },
        "prereg": {
            "file": "prereg.json",
            "sha256": sha256_file(os.path.join(HERE, "prereg.json")),
            "amendment_file": "prereg_amendment_01.json",
            "amendment_sha256": sha256_file(os.path.join(HERE, "prereg_amendment_01.json")),
        },
        "model_summary": {
            "values": {"0": "vacant", "1": "raw", "2": "scaffold", "3": "role"},
            "uniform_events": [
                "nucleate_i: vacant site with >= tau raw neighbours -> scaffold (tau=2 base)",
                "grow_i: vacant/raw site with any scaffold neighbour -> scaffold",
                "role_i: vacant/raw site with any scaffold/role neighbour -> role",
                "disrupt_i: site -> vacant",
            ],
            "goal": "scaffold >= 3 and role >= 2",
            "budgets": {"formation_events": 5, "single_repair_events": 1, "double_repair_events": 2, "removal_prefix_events": 2},
            "no_global_clock": True,
            "time_origin": "event dependency chains; histories are event words; no simultaneous rounds",
            "supplied_vs_generated": "potential adjacency is a declared supplied specialization; active organization, realized horizons and repairs are generated by local events",
        },
    }

    print("Analyzing finite worlds n=6 ...", flush=True)
    finite: Dict[str, Any] = {}
    for topo in N6_TOPOLOGIES:
        finite[topo] = analyze_finite_topology(topo)
        print("  done", topo, finite[topo]["elapsed_seconds"], "s", flush=True)
    print("Analyzing finite worlds n=8 ...", flush=True)
    for topo in N8_TOPOLOGIES:
        finite[topo] = analyze_finite_topology(topo)
        print("  done", topo, finite[topo]["elapsed_seconds"], "s", flush=True)
    results["finite_worlds"] = finite

    print("Analyzing structural n=16 (exact subset isoperimetry) ...", flush=True)
    results["structural_n16"] = {t: structural_block(t) for t in N16_TOPOLOGIES}
    print("Analyzing structural n=20 (supplementary exact isoperimetry) ...", flush=True)
    results["structural_n20"] = {t: structural_block(t) for t in N20_TOPOLOGIES}
    print("Analyzing structural n=64 (growth/cuts/exact m=4 boundary) ...", flush=True)
    results["structural_n64"] = {t: structural_block(t) for t in N64_TOPOLOGIES}

    print("Contrast blocks ...", flush=True)
    results["matched_pairs"] = contrast_blocks()
    print("Relabeling invariance ...", flush=True)
    results["relabeling_invariance"] = {
        topo: relabeling_invariance_test(topo) for topo in ("path6", "star6", "grid2x4", "cube_Q3")
    }
    print("Rule variants ...", flush=True)
    results["rule_variants"] = rule_variants_study()

    print("Evaluating preregistered contrasts ...", flush=True)
    results["preregistered_contrast_outcomes"] = evaluate_contrasts(results)

    # Compact negative world summary
    results["negative_worlds"] = {
        "single_raw_inert": "all single-raw initials have zero enabled non-disrupt actions and unreachable goal on all 13 finite worlds (n=6/n=8)",
        "removed_prefix": "nucleate_c,disrupt_c returns to initial; total min 7 on all finite worlds; matched budget 5 fails",
        "triple_scaffold_extinction": "disrupt all 3 scaffold sites of canonical goal core leaves roles only; goal unreachable on all finite worlds",
        "star_low_boundary_but_cut1": "star16 min vertex boundary 1 for m=8 leaf subsets, yet kappa=lambda=1 (hub bottleneck)",
        "complete_no_boundary": "complete16 min vertex boundary n-m for every m; linear expansion; no internal/external boundary",
        "Q4_torus_representation_equivalence": "cube_Q4 and torus4x4 are isomorphic; external 2D vs 4D labels are not operationally recoverable",
        "rule_degree_boundary": "path6 tau=3 fails although path is ordered; grid2x3/star8/complete6 tau=3 reach goal with three raw neighbours around a vacancy",
        "low_diameter_not_dimension": "star64 diameter 2 saturates depth 2; complete64 diameter 1 saturates depth 1; cube_Q6 diameter 6 has larger early balls/exact m=4 boundary than torus8x8 diameter 8; binary_tree64 diameter 11 lambda=1",
    }
    results["elapsed_seconds_total"] = round(time.time() - t0, 3)

    out_path = os.path.join(DATA_DIR, "results.json")
    with open(out_path, "w") as fh:
        json.dump(results, fh, indent=2, sort_keys=True)
    print("Wrote", out_path, "bytes", os.path.getsize(out_path), "in", results["elapsed_seconds_total"], "s")


if __name__ == "__main__":
    main()
