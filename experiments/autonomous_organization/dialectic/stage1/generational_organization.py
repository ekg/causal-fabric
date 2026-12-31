"""Stage-1 dialogue study: role-catalyzed cumulative generations of scaffold.

Local rules (one-site writes, no supplied structure/install action):
- nucleate: vacant site with >=2 raw neighbors -> scaffold (raw interaction)
- grow: vacant/raw site with adjacent scaffold -> scaffold
- role: vacant/raw site with adjacent scaffold or role -> role
- catalyze: vacant site with adjacent role -> scaffold (role reproduces next scaffold generation)
- disrupt: site -> vacant

Goal requires both structure counts and an actual alternating simple chain
SCAFFOLD-ROLE-SCAFFOLD-ROLE (length 4), so counts alone cannot substitute for
cumulative organization topology.

Star6 note: a length-4 simple alternating chain is impossible because star6
has no 4-vertex simple path (its longest simple path has 3 vertices:
leaf-hub-leaf).  This is a graph-path obstruction, not an inability of roles
to neighbor scaffolds; ``star_role_scaffold_adjacency_witness`` exhibits a
legal history where a hub role neighbors a newly catalyzed scaffold and an
alternating chain of length 3 exists.  Grid2x3 note: ``intact_no_catalyze_grid``
reaches the alternating-chain goal in 5 events with catalyze disabled, so final
adjacency alone does not establish causal generation by catalysis.
"""
from __future__ import annotations
import itertools
import sys
from collections import deque
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[3]
BASE = Path(__file__).resolve().parents[2]
for p in (str(ROOT), str(BASE)):
    if p not in sys.path: sys.path.append(p)
from autonomy_core import AutonomyEvent, AutonomyWorld, apply_event, reachable_within, run_word, shortest_to_goal, state_structure_counts  # noqa: E402

VAC, RAW, SCAF, ROLE = 0, 1, 2, 3


def topology(graph: str, n: int = 6) -> Tuple[int, List[Tuple[int, int]], Tuple[Tuple[int, ...], ...]]:
    if graph == "path": edges = [(i, i+1) for i in range(n-1)]
    elif graph == "cycle": edges = [(i, (i+1) % n) for i in range(n)]
    elif graph == "star": edges = [(0, i) for i in range(1, n)]
    elif graph == "grid2x3": edges = [(0,1),(1,2),(3,4),(4,5),(0,3),(1,4),(2,5)]
    else: raise ValueError(graph)
    adj = [set() for _ in range(n)]
    for u,v in edges: adj[u].add(v); adj[v].add(u)
    return n, edges, tuple(tuple(sorted(a)) for a in adj)


def build_world(graph: str, init: Tuple[int,...], allow_catalyze: bool = True, allow_grow: bool = True, role_rule: str = "scaffold_or_role") -> AutonomyWorld:
    n, _edges, neigh = topology(graph, len(init))
    events: Dict[str, AutonomyEvent] = {}
    for i in range(n):
        nb = neigh[i]
        events[f"nucleate_{i}"] = AutonomyEvent(f"nucleate_{i}", nb, i,
            lambda reads, old: SCAF if (old == VAC and sum(1 for v in reads if v == RAW) >= 2) else None)
        if allow_grow:
            events[f"grow_{i}"] = AutonomyEvent(f"grow_{i}", nb, i,
                lambda reads, old: SCAF if (old in (VAC, RAW) and any(v == SCAF for v in reads)) else None)
        if role_rule == "scaffold_or_role":
            events[f"role_{i}"] = AutonomyEvent(f"role_{i}", nb, i,
                lambda reads, old: ROLE if (old in (VAC, RAW) and any(v in (SCAF, ROLE) for v in reads)) else None)
        elif role_rule == "scaffold_only":
            events[f"role_{i}"] = AutonomyEvent(f"role_{i}", nb, i,
                lambda reads, old: ROLE if (old == VAC and any(v == SCAF for v in reads)) else None)
        else: raise ValueError(role_rule)
        if allow_catalyze:
            events[f"catalyze_{i}"] = AutonomyEvent(f"catalyze_{i}", nb, i,
                lambda reads, old: SCAF if (old == VAC and any(v == ROLE for v in reads)) else None)
        events[f"disrupt_{i}"] = AutonomyEvent(f"disrupt_{i}", (), i, lambda reads, old: VAC)
    return AutonomyWorld(n=n, initial=init, events=events, neighbors=neigh, description=f"{graph} generational intact")


def alternating_chain(state: Tuple[int,...], neighbors: Tuple[Tuple[int,...],...], length: int = 4) -> Optional[List[int]]:
    """Find simple path of distinct vertices with states alternating SCAF, ROLE, ... (either start)."""
    n = len(state)
    def dfs(path: List[int]) -> Optional[List[int]]:
        if len(path) == length:
            return path[:]
        last = path[-1]
        want = ROLE if state[last] == SCAF else SCAF if state[last] == ROLE else None
        if want is None:
            return None
        for v in neighbors[last]:
            if v in path or state[v] != want:
                continue
            r = dfs(path + [v])
            if r is not None:
                return r
        return None
    for start in range(n):
        if state[start] in (SCAF, ROLE):
            r = dfs([start])
            if r is not None:
                return r
    return None


def generational_goal(state: Tuple[int,...], neighbors: Tuple[Tuple[int,...],...], chain_len: int = 4) -> bool:
    c = state_structure_counts(state)
    return c["scaffold"] >= 3 and c["role"] >= 2 and alternating_chain(state, neighbors, chain_len) is not None


def longest_simple_path_vertices(neighbors: Tuple[Tuple[int, ...], ...]) -> int:
    """Exhaustive longest simple path length in vertices (small finite graphs)."""
    n = len(neighbors)
    best = 0

    def dfs(v: int, visited: set, length: int) -> None:
        nonlocal best
        if length > best:
            best = length
        for w in neighbors[v]:
            if w not in visited:
                visited.add(w)
                dfs(w, visited, length + 1)
                visited.remove(w)

    for start in range(n):
        dfs(start, {start}, 1)
    return best


def _run_prefix(world: AutonomyWorld, state: Tuple[int, ...], prefix: Sequence[str]) -> Tuple[Optional[Tuple[int, ...]], bool, List[Dict[str, Any]]]:
    """Execute a prefix with apply_event; return (final_state, all_enabled, steps)."""
    cur = state
    steps: List[Dict[str, Any]] = [{"step": 0, "event": None, "state": list(cur)}]
    all_enabled = True
    for k, act in enumerate(prefix, 1):
        nxt = apply_event(world, cur, act)
        if nxt is None:
            all_enabled = False
            cur = None
            break
        cur = nxt
        steps.append({"step": k, "event": act, "state": list(cur)})
    return cur, all_enabled, steps


def _empty_bfs() -> Dict[str, Any]:
    return {"reachable": False, "min_events": None, "witness": None, "states_explored": 0}


def _equal_cost_control(
    world: AutonomyWorld,
    initial: Tuple[int, ...],
    goal_fn,
    retained_prefix: Sequence[str],
    formed_prefix: Sequence[str],
    removed_prefix: Sequence[str],
    noop_prefix: Sequence[str],
    idle_site: int = 5,
) -> Dict[str, Any]:
    """Equal-cost retained/removed/no-op prefix intervention control."""
    def _total(prefix_cost: int, res: Dict[str, Any]) -> Optional[int]:
        return None if res["min_events"] is None else prefix_cost + res["min_events"]

    def _goal_within(state: Optional[Tuple[int, ...]], budget: Optional[int]) -> bool:
        if state is None or budget is None or budget < 0:
            return False
        return any(goal_fn(x) for x in reachable_within(world, state, budget))

    retained_state, retained_enabled, retained_steps = _run_prefix(world, initial, retained_prefix)
    formed_state, formed_enabled, _ = _run_prefix(world, initial, formed_prefix)
    removed_state, removed_enabled, removed_steps = _run_prefix(world, initial, removed_prefix)
    noop_state, noop_enabled, noop_steps = _run_prefix(world, initial, noop_prefix)

    retained_goal = shortest_to_goal(world, retained_state, goal_fn) if retained_state is not None else _empty_bfs()
    removed_goal = shortest_to_goal(world, removed_state, goal_fn) if removed_state is not None else _empty_bfs()
    noop_goal = shortest_to_goal(world, noop_state, goal_fn) if noop_state is not None else _empty_bfs()

    retained_total = _total(len(retained_prefix), retained_goal)
    removed_total = _total(len(removed_prefix), removed_goal)
    noop_total = _total(len(noop_prefix), noop_goal)
    matched_budget = retained_total if retained_goal["reachable"] else None
    if matched_budget is not None:
        retained_success = _goal_within(retained_state, matched_budget - len(retained_prefix))
        removed_success = _goal_within(removed_state, matched_budget - len(removed_prefix))
    else:
        retained_success = False
        removed_success = False
    idle_noop = bool(retained_enabled and formed_enabled and retained_state == formed_state)
    noop_matches_removed = noop_total == removed_total
    removed_post_eq_initial = removed_state == tuple(initial)
    noop_post_eq_initial = noop_state == tuple(initial)
    lesson = (
        f"Equal-cost intervention control (idle vacant site {idle_site}): retained prefix "
        f"{list(retained_prefix)} (cost {len(retained_prefix)}) leaves the formed structure "
        f"(idle_disrupt_noop={idle_noop}) with post-prefix remaining goal min "
        f"{retained_goal['min_events']} and total min {retained_total}; removed prefix "
        f"{list(removed_prefix)} (cost {len(removed_prefix)}) returns to the initial state "
        f"(post_equals_initial={removed_post_eq_initial}) with post-prefix remaining goal min "
        f"{removed_goal['min_events']} and total min {removed_total}. At matched equal-prefix "
        f"budget {matched_budget}, retained goal success={retained_success} and removed goal "
        f"success={removed_success}. No-op initial control prefix {list(noop_prefix)} "
        f"(cost {len(noop_prefix)}) leaves initial (post_equals_initial={noop_post_eq_initial}) "
        f"and has total min {noop_total} (equals removed total={noop_matches_removed}). "
        "The removed-vs-retained difference is thus attributable to the causal intervention "
        "on the formed structure, not to prefix cost or event type."
    )
    if matched_budget is None:
        lesson += " For this graph the goal is unreachable, so matched immediate values are null."
    return {
        "idle_site": idle_site,
        "idle_site_initial_vacant": initial[idle_site] == VAC,
        "retained": {
            "prefix": list(retained_prefix),
            "prefix_cost": len(retained_prefix),
            "steps": retained_steps,
            "all_events_enabled": retained_enabled,
            "idle_disrupt_noop": idle_noop,
            "formed_state_after_forming_prefix": list(formed_state) if formed_state is not None else None,
            "post_state": list(retained_state) if retained_state is not None else None,
            "post_prefix_goal": retained_goal,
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
            "post_prefix_goal": removed_goal,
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
            "post_prefix_goal": noop_goal,
            "post_prefix_goal_min": noop_goal["min_events"],
            "total_min_from_start": noop_total,
            "matches_removed_total": noop_matches_removed,
        },
        "noop_total_min": noop_total,
        "noop_equals_removed_total": noop_matches_removed,
        "lesson": lesson,
    }


def initial_states(graph: str) -> Dict[str, Any]:
    if graph == "star":
        ini = [0]*6; ini[1]=RAW; ini[2]=RAW; prev=[0]*6; prev[2]=RAW; seed=0
    else:
        ini = [0]*6; ini[0]=RAW; ini[2]=RAW; prev=[0]*6; prev[2]=RAW; seed=1
    return {"intact": tuple(ini), "prevented": tuple(prev), "seed": seed}


def growth_trace(world: AutonomyWorld, witness: Sequence[str], goal_fn) -> Dict[str, Any]:
    st = world.initial; trace=[{"step":0,"event":None,"state":list(st),**state_structure_counts(st),"chain":alternating_chain(st,world.neighbors)}]
    org_counts=[trace[0]["scaffold"]+trace[0]["role"]]
    for k,a in enumerate(witness,1):
        st = apply_event(world, st, a)
        if st is None: raise RuntimeError(f"disabled {a}")
        c=state_structure_counts(st); oc=c["scaffold"]+c["role"]; org_counts.append(oc)
        trace.append({"step":k,"event":a,"state":list(st),**c,"chain":alternating_chain(st,world.neighbors)})
    return {"steps":trace,"organized_counts":org_counts,"strictly_cumulative":all(org_counts[i+1]==org_counts[i]+1 for i in range(len(org_counts)-1)),"final_goal":goal_fn(st)}


def _reachable_distances(world: AutonomyWorld, initial: Tuple[int, ...]) -> Dict[Tuple[int, ...], int]:
    """Exact BFS over all states reachable from ``initial`` with unit event cost."""
    acts = world.actions()
    dist: Dict[Tuple[int, ...], int] = {initial: 0}
    q = deque([initial])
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


def all_reachable_goal_damage_recovery(
    world: AutonomyWorld,
    goal_fn,
    active_vals: Tuple[int, ...] = (SCAF, ROLE),
    alphabet_size: int = 4,
    example_limit: int = 5,
    highlight_examples: Sequence[Tuple[Tuple[int, ...], int]] = (),
) -> Dict[str, Any]:
    """Exact all-reachable goal-state single-site damage recovery boundary.

    Enumerates every state reachable from the initial state, identifies every
    reachable goal state, and for every active structure site in each goal state
    applies ``disrupt_i`` and computes the exact minimum number of local events
    to reach any goal-predicate state.  Distances are computed by multi-source
    reverse BFS over the full finite product state space from all states
    satisfying the goal predicate, so repair paths are not restricted to states
    reachable from the initial state.
    """
    acts = world.actions()
    reach_dist = _reachable_distances(world, world.initial)
    reachable_states = sorted(reach_dist)
    goal_states = [s for s in reachable_states if goal_fn(s)]
    all_states = list(itertools.product(range(alphabet_size), repeat=world.n))
    all_goal_states = [s for s in all_states if goal_fn(s)]

    if all_goal_states:
        rev: Dict[Tuple[int, ...], set] = {}
        for st in all_states:
            for act in acts:
                nxt = apply_event(world, st, act)
                if nxt is not None and nxt != st:
                    rev.setdefault(nxt, set()).add(st)
        dist: Dict[Tuple[int, ...], int] = {g: 0 for g in all_goal_states}
        q = deque(all_goal_states)
        while q:
            st = q.popleft()
            d = dist[st] + 1
            for prev in rev.get(st, ()):
                if prev not in dist:
                    dist[prev] = d
                    q.append(prev)
    else:
        dist = {}

    total_cases = 0
    cost1_cases = 0
    gt1_cases = 0
    unrecoverable_cases = 0
    max_cost: Optional[int] = None
    raw_examples: List[Tuple[List[int], int, int]] = []
    for g in goal_states:
        for site, value in enumerate(g):
            if value not in active_vals:
                continue
            total_cases += 1
            damaged = apply_event(world, g, f"disrupt_{site}")
            if damaged is None:
                unrecoverable_cases += 1
                continue
            d = dist.get(damaged)
            if d is None:
                unrecoverable_cases += 1
                continue
            max_cost = d if max_cost is None else max(max_cost, d)
            if d == 1:
                cost1_cases += 1
            elif d > 1:
                gt1_cases += 1
                raw_examples.append((list(g), site, d))

    raw_examples.sort()
    selected: List[Tuple[List[int], int, int]] = []
    for goal_state, site in highlight_examples:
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
        damaged = apply_event(world, tuple(goal_state), f"disrupt_{site}")
        repair = shortest_to_goal(world, damaged, goal_fn)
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

    all_recover_in_1: Optional[bool]
    if total_cases == 0:
        all_recover_in_1 = None
    else:
        all_recover_in_1 = bool(gt1_cases == 0 and unrecoverable_cases == 0)
    if total_cases == 0:
        lesson = (
            "No reachable goal states exist for this graph/predicate, so no "
            "all-reachable goal-site damage cases apply; the boundary is vacuous "
            "and must not be reported as evidence that every goal state recovers in 1."
        )
    elif gt1_cases:
        lesson = (
            f"All-reachable boundary: {total_cases} goal-site damage cases across "
            f"{len(goal_states)} reachable goal states; {cost1_cases} recover in 1 "
            f"event, {gt1_cases} require more than 1 event, max repair cost "
            f"{max_cost}. Selected-witness recovery in 1 event does NOT generalize "
            "to all reachable goal states."
        )
    else:
        lesson = (
            f"All-reachable boundary: {total_cases} goal-site damage cases across "
            f"{len(goal_states)} reachable goal states all recover in 1 event "
            f"(max repair cost {max_cost}); this is an exact exhaustive statement "
            "for this finite graph and goal predicate, not a selected-witness extrapolation."
        )
    return {
        "definition": (
            "Enumerate all states reachable from initial; identify all reachable "
            "goal states; for every active structure site in each reachable goal "
            "state apply disrupt_i and compute exact minimum local events to any "
            "goal-predicate state via multi-source reverse BFS over the full "
            "finite product state space from all goal-predicate states."
        ),
        "alphabet_size": alphabet_size,
        "active_structure_values": list(active_vals),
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
        "lesson": lesson,
    }


def analyze_graph(graph: str, budget: int = 5) -> Dict[str, Any]:
    info=initial_states(graph); ini=info["intact"]; prev=info["prevented"]; seed=info["seed"]
    world=build_world(graph,ini); nbs=world.neighbors
    goal=lambda st: generational_goal(st,nbs,4)
    res=shortest_to_goal(world,ini,goal)
    wit=res["witness"] or []
    trace=growth_trace(world,wit,goal) if res["reachable"] else None
    # prevented
    wp=build_world(graph,prev); resp=shortest_to_goal(wp,prev,lambda st: generational_goal(st,wp.neighbors,4))
    # removed
    prefix=[f"nucleate_{seed}",f"disrupt_{seed}"]
    mid=apply_event(world,ini,prefix[0]); post=apply_event(world,mid,prefix[1]) if mid is not None else None
    remres=shortest_to_goal(world,post,goal)
    rem_within=reachable_within(world,post,max(0,budget-len(prefix)))
    rem_goal=False; max_sc=0; max_role=0
    for st in rem_within:
        c=state_structure_counts(st); max_sc=max(max_sc,c["scaffold"]); max_role=max(max_role,c["role"])
        if goal(st): rem_goal=True
    # count-only goal for star comparison
    count_goal=lambda st: state_structure_counts(st)["scaffold"]>=3 and state_structure_counts(st)["role"]>=2
    count_res=shortest_to_goal(world,ini,count_goal)
    # causal enablement
    first_sc=shortest_to_goal(world,ini,lambda st: state_structure_counts(st)["scaffold"]>=1)
    first_role=shortest_to_goal(world,ini,lambda st: state_structure_counts(st)["role"]>=1)
    first_prev_role=shortest_to_goal(wp,prev,lambda st: state_structure_counts(st)["role"]>=1)
    first_post_role=shortest_to_goal(world,post,lambda st: state_structure_counts(st)["role"]>=1)
    # recovery from final goal state
    recovery=[]
    if trace:
        final=tuple(trace["steps"][-1]["state"])
        for i in range(6):
            if final[i] in (SCAF,ROLE):
                dmg=apply_event(world,final,f"disrupt_{i}")
                rep=shortest_to_goal(world,dmg,goal)
                recovery.append({"site":i,"value":final[i],"recoverable":rep["reachable"],"min_repair_events":rep["min_events"],"repair_witness":rep["witness"]})
    return {
        "graph":graph,"initial":list(ini),"seed":seed,"goal":"scaffold>=3, role>=2, simple alternating SCAFFOLD-ROLE-SCAFFOLD-ROLE chain length4","budget":budget,
        "intact":{"optimal":res,"growth_trace":trace},
        "prevented":{"optimal":resp},
        "removed":{"prefix":prefix,"prefix_cost":len(prefix),"post_equals_initial":post==ini,"remaining_goal":remres,"total_min":None if remres["min_events"] is None else len(prefix)+remres["min_events"],"at_matched_budget":{"goal_reached":rem_goal,"max_scaffold":max_sc,"max_role":max_role,"states":len(rem_within)}},
        "equal_cost_control":_equal_cost_control(
            world, ini, goal,
            retained_prefix=[f"nucleate_{seed}", "disrupt_5"],
            formed_prefix=[f"nucleate_{seed}"],
            removed_prefix=prefix,
            noop_prefix=["disrupt_5", "disrupt_5"],
            idle_site=5,
        ),
        "count_only_goal":{"optimal":count_res},
        "causal_enablement":{"first_scaffold_intact":first_sc,"first_role_intact":first_role,"first_role_prevented":first_prev_role,"first_role_removed_post":first_post_role,"first_role_removed_total":None if first_post_role["min_events"] is None else len(prefix)+first_post_role["min_events"]},
        "witness_final_state_recovery": recovery,
        "witness_all_single_site_recoverable": bool(recovery) and all(r["recoverable"] for r in recovery),
        "witness_max_repair_cost": max((r["min_repair_events"] for r in recovery if r["min_repair_events"] is not None), default=None),
        "all_reachable_goal_damage_recovery": all_reachable_goal_damage_recovery(
            world, goal, active_vals=(SCAF, ROLE), alphabet_size=4,
            highlight_examples=[((3, 4, 3, 3, 4, 0), 0)],
        ),
    }


def star_role_scaffold_adjacency_witness() -> Dict[str, Any]:
    """Legal star6 history showing role-scaffold adjacency and the path obstruction."""
    info = initial_states("star")
    world = build_world("star", info["intact"])
    word = ["nucleate_0", "grow_1", "disrupt_0", "role_0", "catalyze_3"]
    final, all_enabled, steps = _run_prefix(world, world.initial, word)
    roles = [i for i, v in enumerate(final) if v == ROLE] if final is not None else []
    scaffolds = [i for i, v in enumerate(final) if v == SCAF] if final is not None else []
    adjacency = {
        str(r): [s for s in world.neighbors[r] if final[s] == SCAF]
        for r in roles
    } if final is not None else {}
    catalyzed_sites = [int(a.rsplit("_", 1)[1]) for a in word if a.startswith("catalyze_")]
    catalyzed_in_final = [s for s in catalyzed_sites if final is not None and final[s] == SCAF]
    role_adj_new = bool(
        final is not None
        and any(s in adjacency.get(str(r), []) for r in roles for s in catalyzed_in_final)
    )
    chain3 = alternating_chain(final, world.neighbors, 3) if final is not None else None
    chain4 = alternating_chain(final, world.neighbors, 4) if final is not None else None
    max_path = longest_simple_path_vertices(world.neighbors)
    lesson = (
        "Star6 has no 4-vertex simple path (longest simple path has 3 vertices: "
        "leaf-hub-leaf), so the alternating length4 goal is impossible regardless "
        "of states. This is not because roles cannot neighbor scaffolds: in this "
        f"valid word role site(s) {roles} neighbor scaffold site(s) "
        f"{sorted({s for ns in adjacency.values() for s in ns})}, including newly "
        f"catalyzed scaffold(s) {catalyzed_in_final}, with alternating chain length3 "
        f"{chain3} and chain length4 {chain4}."
    )
    return {
        "study": "star_role_scaffold_adjacency_witness",
        "graph": "star6",
        "word": word,
        "valid_word": bool(all_enabled),
        "all_events_enabled": bool(all_enabled),
        "steps": steps,
        "final_state": list(final) if final is not None else None,
        "final_counts": state_structure_counts(final) if final is not None else None,
        "role_sites": roles,
        "scaffold_sites": scaffolds,
        "role_scaffold_adjacency": adjacency,
        "role_scaffold_adjacent": bool(adjacency),
        "newly_catalyzed_scaffold_sites": catalyzed_in_final,
        "role_adjacent_newly_catalyzed_scaffold": role_adj_new,
        "alternating_chain_length3": chain3,
        "alternating_chain_length4": chain4,
        "star_max_simple_path_vertices": max_path,
        "star_has_4_vertex_simple_path": max_path >= 4,
        "alternating_goal_reached": False,
        "lesson": lesson,
    }


def grid_no_catalyze_control() -> Dict[str, Any]:
    """Explicit grid2x3 alternating-goal reachability with catalyze disabled."""
    info = initial_states("grid2x3")
    ini = info["intact"]
    world = build_world("grid2x3", ini, allow_catalyze=False)
    goal = lambda st: generational_goal(st, world.neighbors, 4)
    res = shortest_to_goal(world, ini, goal)
    witness = res["witness"] or []
    final_state = run_word(world, ini, witness) if res["reachable"] else None
    final_chain = alternating_chain(final_state, world.neighbors, 4) if final_state is not None else None
    catalyze_events = sum(1 for a in witness if a.startswith("catalyze_"))
    lesson = (
        "Final adjacency != causal generation: grid2x3 reaches the alternating-chain "
        "goal in 5 events with the catalyze rule disabled (witness "
        "nucleate_1,grow_0,grow_3,role_2,role_4; "
        f"final chain {final_chain}). Catalysis is a cost-saving route on path6 "
        "(7 events without it), not a necessary condition for final adjacency."
    )
    return {
        "study": "grid2x3_no_catalyze_control",
        "graph": "grid2x3",
        "allow_catalyze": False,
        "goal_reachable": res["reachable"],
        "min_events": res["min_events"],
        "witness": res["witness"],
        "events_all_enabled": final_state is not None,
        "catalyze_events_in_witness": catalyze_events,
        "final_state": list(final_state) if final_state is not None else None,
        "final_counts": state_structure_counts(final_state) if final_state is not None else None,
        "final_alternating_chain": final_chain,
        "final_goal": goal(final_state) if final_state is not None else False,
        "final_adjacency_without_catalysis": bool(final_chain is not None and catalyze_events == 0),
        "lesson": lesson,
    }


def rule_variants() -> Dict[str, Any]:
    info=initial_states("path"); ini=info["intact"]; prev=info["prevented"]; w=build_world("path",ini)
    out={}
    for label, kw in (("no_catalyze",{"allow_catalyze":False}),("no_grow",{"allow_grow":False}),("role_scaffold_only",{"role_rule":"scaffold_only"})):
        wv=build_world("path",ini,**kw); nbs=wv.neighbors
        r=shortest_to_goal(wv,ini,lambda st: generational_goal(st,nbs,4))
        out[f"intact_{label}"]={"goal_reachable":r["reachable"],"min_events":r["min_events"],"witness":r["witness"]}
    # no_catalyze count-only goal on path
    wn=build_world("path",ini,allow_catalyze=False)
    rc=shortest_to_goal(wn,ini,lambda st: state_structure_counts(st)["scaffold"]>=3 and state_structure_counts(st)["role"]>=2)
    out["intact_no_catalyze_count_only"]={"goal_reachable":rc["reachable"],"min_events":rc["min_events"],"witness":rc["witness"]}
    return out


def _path_cycle_neighbors(graph: str, n: int) -> Tuple[Tuple[int, ...], ...]:
    if graph == "path":
        edges = [(i, i + 1) for i in range(n - 1)]
    elif graph == "cycle":
        edges = [(i, (i + 1) % n) for i in range(n)]
    else:
        raise ValueError(graph)
    adj = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    return tuple(tuple(sorted(a)) for a in adj)


def _apply_local_rule(state: Tuple[int, ...], nbs, kind: str, i: int) -> Optional[Tuple[int, ...]]:
    arr = list(state)
    old = state[i]
    reads = [state[j] for j in nbs[i]]
    if kind == "nucleate":
        if old == VAC and sum(1 for v in reads if v == RAW) >= 2:
            arr[i] = SCAF
            return tuple(arr)
    elif kind == "grow":
        if old in (VAC, RAW) and any(v == SCAF for v in reads):
            arr[i] = SCAF
            return tuple(arr)
    elif kind == "role":
        if old in (VAC, RAW) and any(v in (SCAF, ROLE) for v in reads):
            arr[i] = ROLE
            return tuple(arr)
    elif kind == "catalyze":
        if old == VAC and any(v == ROLE for v in reads):
            arr[i] = SCAF
            return tuple(arr)
    return None


def _schedule_for_chain_length(L: int) -> List[str]:
    """Return an explicit optimal schedule for even chain length L>=4.

    L=4: the alternating chain itself has only 2 scaffolds, so a third scaffold
    site is added by growing site 0 from the scaffold at site 1 (5 events,
    requires n>=5).
    Even L>=6: the chain 0..L-1 itself supplies L/2>=3 scaffolds and L/2>=2
    roles, so L events on n>=L suffice (nucleate_1, role_0, role_2, then
    alternating catalyze/role writes through site L-1).
    """
    if L == 4:
        return ["nucleate_1", "role_2", "catalyze_3", "role_4", "grow_0"]
    if L < 6 or L % 2 != 0:
        raise ValueError("scale study supports even chain lengths L>=4")
    return ["nucleate_1", "role_0", "role_2"] + [
        ("catalyze_" if site % 2 == 1 else "role_") + str(site)
        for site in range(3, L)
    ]


def _eval_schedule(graph: str, n: int, L: int, word: Sequence[str]) -> Dict[str, Any]:
    nbs = _path_cycle_neighbors(graph, n)
    ini = [VAC] * n
    ini[0] = RAW
    ini[2] = RAW
    st = tuple(ini)
    ok = True
    for act in word:
        kind, i_s = act.rsplit("_", 1)
        ns = _apply_local_rule(st, nbs, kind, int(i_s))
        if ns is None:
            ok = False
            break
        st = ns
    c = state_structure_counts(st)
    chain = alternating_chain(st, nbs, L)
    achieved = bool(
        ok and chain is not None and c["scaffold"] >= 3 and c["role"] >= 2
    )
    return {
        "achieved": achieved,
        "achieved_counts": {"scaffold": c["scaffold"], "role": c["role"]},
        "chain": chain,
        "final_state": list(st),
    }


def scale_study() -> Dict[str, Any]:
    """Exact verified scale law for even alternating chain length L>=4.

    Under goal scaffold>=3, role>=2 on path/cycle, minimum events =
    max(L,5) and capacity is n >= max(L,5).  Earlier L+1 / n>=L+2 formula was
    false: for even L>=6 the chain itself has L/2>=3 scaffolds, so L events
    on n=L suffice; for L=4 the chain has only 2 scaffolds, requiring a third
    scaffold site and 5 events on n>=5.
    """
    rows: List[Dict[str, Any]] = []
    for graph in ("path", "cycle"):
        for n in (5, 6, 8, 10, 12):
            for L in (4, 6, 8):
                if n < max(L, 5):
                    continue
                word = _schedule_for_chain_length(L)
                res = _eval_schedule(graph, n, L, word)
                expected = max(L, 5)
                rows.append(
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

    def _counterexample(
        name: str, n: int, L: int, old_formula_min: int, lesson: str
    ) -> Dict[str, Any]:
        word = _schedule_for_chain_length(L)
        by_graph = {
            g: _eval_schedule(g, n, L, word) for g in ("path", "cycle")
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
            "lesson": lesson,
        }

    counterexamples = [
        _counterexample(
            "L6_n8_refutes_L_plus_1",
            8,
            6,
            7,
            "Old formula L+1 predicted 7 events for L=6; explicit 6-event word "
            "achieves scaffold>=3, role>=2 alternating chain length 6 on path/cycle "
            "n=8 (and n=6), so minimum events is max(L,5)=6.",
        ),
        _counterexample(
            "L8_n9_refutes_L_plus_1_and_capacity",
            9,
            8,
            9,
            "Old formula predicted L+1=9 events and capacity n>=L+2=10; explicit "
            "8-event word on path/cycle n=9 achieves alternating chain length 8, so "
            "minimum events is max(L,5)=8 and capacity is n>=max(L,5)=8.",
        ),
        _counterexample(
            "L4_n5_refutes_n_ge_L_plus_2_capacity",
            5,
            4,
            5,
            "Old capacity n>=L+2=6 rejected n=5; explicit 5-event word "
            "nucleate_1,role_2,catalyze_3,role_4,grow_0 achieves scaffold>=3, "
            "role>=2 alternating chain length 4 on path/cycle n=5, so capacity "
            "is n>=max(L,5)=5.",
        ),
    ]

    # Exact BFS checks on n=6 path for L=4 and L=6 (feasible state spaces).
    info = initial_states("path")
    world = build_world("path", info["intact"])
    nbs = world.neighbors
    exact_checks: Dict[int, Dict[str, Any]] = {}
    for L in (4, 6):
        bfs = shortest_to_goal(
            world,
            info["intact"],
            lambda st, L=L: generational_goal(st, nbs, L),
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

    return {
        "study": "generational_organization_scale_schedules",
        "principle": (
            "Role-catalyzed alternating generations of even length L>=4 under goal "
            "scaffold>=3, role>=2 require minimum local events max(L,5) and capacity "
            "n>=max(L,5) on path/cycle: each of the L chain sites must be written at "
            "least once (>=L events), and the goal counts require >=3 scaffold + >=2 "
            "role = 5 distinct structure sites (>=5 events), so >=max(L,5). Explicit "
            "local schedules achieve max(L,5): for L=4 the chain has only 2 scaffolds "
            "so a third scaffold site is added (5 events, n>=5, witness "
            "nucleate_1,role_2,catalyze_3,role_4,grow_0); for even L>=6 the chain "
            "itself supplies L/2>=3 scaffolds and L/2>=2 roles, so L events on n=L "
            "(L=6 n=6: nucleate_1,role_0,role_2,catalyze_3,role_4,catalyze_5; "
            "L=8 n=8: nucleate_1,role_0,role_2,catalyze_3,role_4,catalyze_5,"
            "role_6,catalyze_7)."
        ),
        "min_events_formula": "max(L,5)",
        "capacity_formula": "n >= max(L,5)",
        "rows": rows,
        "checks_total": len(rows),
        "all_schedules_optimal": all(r["schedule_optimal"] for r in rows),
        "exact_n6_L4_check": exact_checks[4],
        "exact_n6_L6_check": exact_checks[6],
        "counterexamples": counterexamples,
    }


def representation_variant() -> Dict[str, Any]:
    info=initial_states("path"); ini=info["intact"]; can=build_world("path",ini)
    fwd={VAC:"vacant",RAW:"raw",SCAF:"scaffold",ROLE:"role"}; inv={v:k for k,v in fwd.items()}
    init_s=tuple(fwd[v] for v in ini); events={}
    for name,ev in can.events.items():
        def make_rule(rule):
            return lambda reads,old: None if (r:=rule(tuple(inv[x] for x in reads),inv[old])) is None else fwd[r]
        events[name]=AutonomyEvent(name,ev.reads,ev.write,make_rule(ev.rule))
    sym=AutonomyWorld(n=can.n,initial=init_s,events=events,neighbors=can.neighbors)
    def goal_sym(st):
        vals=tuple(inv[v] for v in st); return generational_goal(vals,can.neighbors,4)
    rc=shortest_to_goal(can,ini,lambda st:generational_goal(st,can.neighbors,4))
    rs=shortest_to_goal(sym,init_s,goal_sym)
    return {"canonical_min_events":rc["min_events"],"symbolic_min_events":rs["min_events"],"witnesses_equal":rc["witness"]==rs["witness"],"representation_invariant":rc["min_events"]==rs["min_events"] and rc["witness"]==rs["witness"],"witness":rc["witness"]}


def _enabled_actions_at(world: AutonomyWorld, state: Tuple[int, ...], non_disrupt_only: bool = False) -> List[str]:
    """Return enabled actions at ``state`` (optionally excluding disrupt_*)."""
    acts = [a for a in world.actions() if not (non_disrupt_only and a.startswith("disrupt_"))]
    return [a for a in acts if apply_event(world, state, a) is not None]


def _enumerate_enabled_words(
    world: AutonomyWorld,
    initial: Tuple[int, ...],
    length: int,
    non_disrupt_only: bool = True,
) -> List[Tuple[Tuple[str, ...], Tuple[int, ...]]]:
    """Enumerate all fully enabled words of given length from ``initial``."""
    acts = sorted(
        a for a in world.actions() if not (non_disrupt_only and a.startswith("disrupt_"))
    )
    out: List[Tuple[Tuple[str, ...], Tuple[int, ...]]] = []

    def dfs(state: Tuple[int, ...], word: List[str]) -> None:
        if len(word) == length:
            out.append((tuple(word), state))
            return
        for act in acts:
            nxt = apply_event(world, state, act)
            if nxt is not None:
                dfs(nxt, word + [act])

    dfs(initial, [])
    return out


def scheduling_dependence_study() -> Dict[str, Any]:
    """Exact schedule-dependence boundary for disruption-free growth words.

    Enumerates all fully enabled disruption-free length-5 words from each
    topology's intact initial state (path6 state/init matching the generational
    intact path6 world), counts how many reach the alternating-chain goal, and
    records an explicit legal six-event disruption-free growth history ending
    in all scaffolds with no further non-disruption action enabled.
    """
    length = 5
    per_topology: Dict[str, Any] = {}
    path_records: List[Tuple[Tuple[str, ...], Tuple[int, ...]]] = []
    path_goal_records: List[Tuple[Tuple[str, ...], Tuple[int, ...]]] = []
    path_fail_records: List[Tuple[Tuple[str, ...], Tuple[int, ...]]] = []
    path_world = None
    path_initial = None
    path_goal_fn = None

    for graph in ("path", "cycle", "star", "grid2x3"):
        info = initial_states(graph)
        ini = info["intact"]
        world = build_world(graph, ini)
        goal_fn = lambda st, w=world: generational_goal(st, w.neighbors, 4)
        records = _enumerate_enabled_words(world, ini, length, non_disrupt_only=True)
        goal_records = [(w, st) for w, st in records if goal_fn(st)]
        goal_endpoints = sorted({tuple(st) for _w, st in goal_records})
        goal_words_sorted = sorted(w for w, _st in goal_records)
        fail_records = [(w, st) for w, st in records if not goal_fn(st)]
        fail_words_sorted = sorted(w for w, _st in fail_records)
        first_fail_word = fail_words_sorted[0] if fail_words_sorted else None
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
            "goal_word_examples": [list(w) for w in goal_words_sorted[:3]],
            "failing_word_example": {
                "word": list(first_fail_word) if first_fail_word is not None else None,
                "final_state": list(first_fail_state) if first_fail_state is not None else None,
                "goal_reached": bool(first_fail_state is not None and goal_fn(first_fail_state)),
            } if first_fail_word is not None else None,
        }
        if graph == "path":
            path_records = records
            path_goal_records = goal_records
            path_fail_records = fail_records
            path_world = world
            path_initial = ini
            path_goal_fn = goal_fn

    assert path_world is not None and path_initial is not None and path_goal_fn is not None
    path_goal_words_sorted = sorted(w for w, _st in path_goal_records)
    path_fail_words_sorted = sorted(w for w, _st in path_fail_records)
    path_goal_word = path_goal_words_sorted[0]
    path_goal_state = next(st for w, st in path_goal_records if w == path_goal_word)
    path_fail_word = path_fail_words_sorted[0]
    path_fail_state = next(st for w, st in path_fail_records if w == path_fail_word)

    # Exact enumeration of all enabled disruption-free length-6 path6 words,
    # including terminal-without-disruption status and all-scaffold dead ends.
    length6_records = _enumerate_enabled_words(
        path_world, path_initial, 6, non_disrupt_only=True
    )
    length6_goal_records = [
        (w, st) for w, st in length6_records if path_goal_fn(st)
    ]
    length6_fail_records = [
        (w, st) for w, st in length6_records if not path_goal_fn(st)
    ]
    length6_terminal_records: List[Tuple[Tuple[str, ...], Tuple[int, ...]]] = []
    length6_nonterminal_records: List[Tuple[Tuple[str, ...], Tuple[int, ...]]] = []
    length6_all_scaffold_records: List[Tuple[Tuple[str, ...], Tuple[int, ...]]] = []
    for word, state in length6_records:
        enabled_non_disrupt = _enabled_actions_at(
            path_world, state, non_disrupt_only=True
        )
        if enabled_non_disrupt:
            length6_nonterminal_records.append((word, state))
        else:
            length6_terminal_records.append((word, state))
        if all(v == SCAF for v in state):
            length6_all_scaffold_records.append((word, state))

    length6_endpoint_words: Dict[Tuple[int, ...], List[Tuple[str, ...]]] = {}
    for word, state in length6_records:
        length6_endpoint_words.setdefault(state, []).append(word)
    length6_endpoint_breakdown: List[Dict[str, Any]] = []
    for state in sorted(length6_endpoint_words):
        words = sorted(length6_endpoint_words[state])
        enabled_non_disrupt = _enabled_actions_at(
            path_world, state, non_disrupt_only=True
        )
        length6_endpoint_breakdown.append(
            {
                "final_state": list(state),
                "word_count": len(words),
                "goal_reached": bool(path_goal_fn(state)),
                "all_scaffolds": all(v == SCAF for v in state),
                "terminal_without_disruption": len(enabled_non_disrupt) == 0,
                "enabled_non_disruption_actions": enabled_non_disrupt,
                "example_words": [list(w) for w in words[:2]],
            }
        )
    length6_structure_histogram: Dict[str, int] = {}
    for _word, state in length6_records:
        counts = state_structure_counts(state)
        key = (
            f"scaffold={counts['scaffold']},role={counts['role']},"
            f"raw={counts['raw']},vacant={counts['vacant']}"
        )
        length6_structure_histogram[key] = length6_structure_histogram.get(key, 0) + 1
    length6_goal_words_sorted = sorted(w for w, _st in length6_goal_records)
    length6_goal_endpoints = sorted({tuple(st) for _w, st in length6_goal_records})
    length6_goal_count = len(length6_goal_records)
    length6_fail_count = len(length6_fail_records)
    length6_terminal_count = len(length6_terminal_records)
    length6_total_count = len(length6_records)
    length6_dead_end_count = len(length6_all_scaffold_records)

    dead_ends = sorted(length6_all_scaffold_records)
    dead_word, dead_state = dead_ends[0]
    dead_enabled_non_disrupt = _enabled_actions_at(
        path_world, dead_state, non_disrupt_only=True
    )
    dead_enabled_all = _enabled_actions_at(path_world, dead_state, non_disrupt_only=False)
    dead_counts = state_structure_counts(dead_state)
    dead_witness = {
        "word": list(dead_word),
        "word_length": len(dead_word),
        "legal_all_events_enabled": bool(
            _run_prefix(path_world, path_initial, dead_word)[1]
        ),
        "final_state": list(dead_state),
        "final_structure_counts": dead_counts,
        "final_all_scaffolds": all(v == SCAF for v in dead_state),
        "enabled_non_disruption_actions": dead_enabled_non_disrupt,
        "enabled_all_actions": dead_enabled_all,
        "no_further_non_disruption_action_enabled": len(dead_enabled_non_disrupt) == 0,
        "dead_end_history_count_same_length": length6_dead_end_count,
        "dead_end_words_same_length": [list(w) for w, _st in dead_ends],
        "length6_total_enabled_disruption_free_words": length6_total_count,
        "length6_terminal_without_disruption_count": length6_terminal_count,
        "length6_goal_reaching_count": length6_goal_count,
        "length6_goal_failing_count": length6_fail_count,
        "length6_all_scaffold_dead_end_count": length6_dead_end_count,
        "dead_end_subset_qualification": (
            "The five all-scaffold dead-end words are only a subset of the exact "
            "length-6 enumeration: all 160 enabled disruption-free six-event path6 "
            "words are terminal without disruption (no enabled non-disruption "
            "action remains), 125 fail the alternating goal (35 reach it), and "
            "only 5 end in all scaffolds."
        ),
        "lesson": (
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
        ),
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
            "goal_reached": bool(path_goal_fn(path_goal_state)),
            "failing_word": list(path_fail_word),
            "failing_final_state": list(path_fail_state),
            "failing_goal_reached": bool(path_goal_fn(path_fail_state)),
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
            "goal_reached": bool(path_goal_fn(dead_state)),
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
        "path6_goal_words_all": [list(w) for w in path_goal_words_sorted],
        "path6_goal_endpoints_all": [
            list(st) for st in sorted({tuple(st) for _w, st in path_goal_records})
        ],
        "path6_enabled_disruption_free_length6_total": length6_total_count,
        "path6_length6_terminal_without_disruption_count": length6_terminal_count,
        "path6_length6_nonterminal_without_disruption_count": len(
            length6_nonterminal_records
        ),
        "path6_length6_all_terminal_without_disruption": bool(
            length6_terminal_count == length6_total_count and length6_total_count > 0
        ),
        "path6_length6_goal_words_count": length6_goal_count,
        "path6_length6_goal_reaching_count": length6_goal_count,
        "path6_length6_goal_failing_count": length6_fail_count,
        "path6_length6_all_scaffold_dead_end_count": length6_dead_end_count,
        "path6_length6_distinct_endpoint_count": len(length6_endpoint_breakdown),
        "path6_length6_distinct_goal_endpoint_count": len(length6_goal_endpoints),
        "path6_length6_goal_endpoints_all": [
            list(st) for st in length6_goal_endpoints
        ],
        "path6_length6_goal_words_all": [
            list(w) for w in length6_goal_words_sorted
        ],
        "path6_length6_endpoint_breakdown": length6_endpoint_breakdown,
        "path6_length6_structure_histogram": length6_structure_histogram,
        "path6_length6_expected_auditor_counts_match": bool(
            length6_total_count == 160
            and length6_terminal_count == 160
            and length6_fail_count == 125
            and length6_goal_count == 35
            and length6_dead_end_count == 5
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
            "(70 failing), per-topology length-5 goal counts are "
            + ", ".join(
                f"{g}: {per_topology[g]['goal_word_count']}/{per_topology[g]['total_enabled_disruption_free_words']}"
                for g in ("path", "cycle", "star", "grid2x3")
            )
            + "; exact length-6 path6 enumeration gives 160 enabled disruption-free "
            "words, all 160 terminal without disruption, 125 goal-failing and 35 "
            "goal-reaching; the 5 all-scaffold dead-end words are only a subset of "
            "the 125 failing / 160 terminal words. Existential local formation is "
            "supported; schedule-independent organization is false."
        ),
    }


def build_study() -> Dict[str, Any]:
    """Build generational study with star adjacency witness and grid no-catalyze control."""
    by_graph={g:analyze_graph(g) for g in ("path","cycle","star","grid2x3")}
    # exact BFS star count-only comparison and exact scale checks are inside scale_study()
    scale=scale_study()
    variants=rule_variants()
    star_witness=star_role_scaffold_adjacency_witness()
    grid_nocat=grid_no_catalyze_control()
    sched=scheduling_dependence_study()
    counterexamples=[
            {"name":"star_topology_blocks_alternating_chain","evidence":f"star6 count-only goal reachable in {by_graph['star']['count_only_goal']['optimal']['min_events']} events but alternating-chain goal unreachable (1296 states explored); star6 max simple path is {star_witness['star_max_simple_path_vertices']} vertices so no 4-vertex simple path exists; witness nucleate_0,grow_1,disrupt_0,role_0,catalyze_3 has role site {star_witness['role_sites']} adjacent to newly catalyzed scaffold site {star_witness['newly_catalyzed_scaffold_sites']} (role_scaffold_adjacency={star_witness['role_scaffold_adjacency']}) and alternating chain length3 {star_witness['alternating_chain_length3']}, chain length4 {star_witness['alternating_chain_length4']}","lesson":"structure counts alone miss cumulative adjacency/generation; the star obstruction is absence of a 4-vertex simple path (star max simple path 3 vertices), not inability of a role to neighbor a scaffold."},
            {"name":"no_catalyze_costs_extra_disrupt","evidence":f"path no_catalyze min_events={variants['intact_no_catalyze']['min_events']} vs base5; witness uses disrupt to free a site","lesson":"On path6, role-to-scaffold catalysis lowers cumulative generation cost by2 and avoids disruption, but is not strictly necessary when disrupt can free a site; contrast grid2x3 reaching the alternating goal in 5 events with catalysis disabled, so final adjacency does not establish causal generation by catalysis."},
            {"name":"no_grow_substitutable_by_catalyze","evidence":f"path no_grow min_events={variants['intact_no_grow']['min_events']}","lesson":"scaffold growth is not necessary when role-catalyzed scaffold creation can produce alternating generations."},
            {"name":"role_scaffold_only_still_reaches_goal","evidence":f"path role_scaffold_only min_events={variants['intact_role_scaffold_only']['min_events']}","lesson":"role propagation rule is not a boundary for this alternating-chain goal because catalyzed scaffolds provide adjacency."},
        ]
    # Explicit counterexamples to the refuted L+1 / n>=L+2 scale formula.
    for ce in scale["counterexamples"]:
        counts = ce["achieved_by_graph"]["path"]["achieved_counts"]
        if ce["old_capacity_n_ge_L_plus_2"]:
            capacity_note = f"old n>=L+2 capacity held at n={ce['n']}"
        else:
            capacity_note = (
                f"old n>=L+2 capacity failed at n={ce['n']} "
                f"(needs {ce['chain_length'] + 2})"
            )
        counterexamples.append({
            "name": ce["name"],
            "evidence": (
                f"path/cycle n={ce['n']} L={ce['chain_length']}: "
                f"{ce['event_count']}-event word achieves alternating chain with "
                f"scaffold={counts['scaffold']}, role={counts['role']}; "
                f"{capacity_note}; old L+1 formula predicted "
                f"{ce['old_formula_min_events']} events; correct "
                f"expected_min_events=max(L,5)={ce['expected_min_events']}"
            ),
            "lesson": ce["lesson"],
        })
    counterexamples.append({
        "name": "schedule_dependence_path6_only_10_of_80_words_reach_goal",
        "evidence": (
            f"From path6 intact initial state {sched['path6_initial_state']}, "
            f"{sched['path6_enabled_disruption_free_length5_total']} fully enabled "
            "disruption-free length-5 words exist; only "
            f"{sched['path6_goal_words_count']} reach the alternating goal. "
            f"Goal example {sched['schedule_dependence_examples'][0]['goal_word']} -> "
            f"{sched['schedule_dependence_examples'][0]['goal_final_state']}; "
            f"failing example {sched['schedule_dependence_examples'][0]['failing_word']} -> "
            f"{sched['schedule_dependence_examples'][0]['failing_final_state']}."
        ),
        "lesson": (
            "Existential local formation under one legal schedule does not imply "
            "schedule-independent organization: most enabled disruption-free "
            "length-5 words fail to reach the alternating goal, so schedule "
            "independence is false for this finite world."
        ),
    })
    counterexamples.append({
        "name": "schedule_dead_end_all_scaffold_no_non_disruption_action",
        "evidence": (
            f"Legal six-event disruption-free growth history "
            f"{sched['all_scaffold_dead_end_witness']['word']} ends in "
            f"{sched['all_scaffold_dead_end_witness']['final_state']} (all scaffolds); "
            "enabled non-disruption actions="
            f"{sched['all_scaffold_dead_end_witness']['enabled_non_disruption_actions']}, "
            "enabled all actions="
            f"{sched['all_scaffold_dead_end_witness']['enabled_all_actions']}. "
            "Five all-scaffold dead-end words are only a subset of the exact "
            f"six-event enumeration: {sched['path6_enabled_disruption_free_length6_total']} "
            f"enabled disruption-free length-6 words, all "
            f"{sched['path6_length6_terminal_without_disruption_count']} terminal "
            "without disruption, "
            f"{sched['path6_length6_goal_failing_count']} goal-failing and "
            f"{sched['path6_length6_goal_words_count']} goal-reaching."
        ),
        "lesson": (
            "A legal longer growth history can fill every site with scaffold and "
            "eliminate all further non-disruption actions, leaving only disrupt "
            "moves; schedule choice can dead-end organization. Qualification: the "
            "five all-scaffold dead-end words are only a subset; all 160 enabled "
            "disruption-free six-event path6 histories are terminal without "
            "disruption (no enabled non-disruption action remains) and 125 fail "
            "the organization goal (35 reach it)."
        ),
    })
    return {
        "study": "role_catalyzed_generational_cumulative_organization",
        "rule_summary": "nucleate raw-pair-2 -> scaffold; grow scaffold neighbor -> scaffold; role scaffold/role neighbor -> role; catalyze role neighbor -> scaffold (new generation); disrupt -> vacant; one-site local writes only, no supplied structure.",
        "goal": "scaffold>=3, role>=2, simple alternating SCAFFOLD-ROLE-SCAFFOLD-ROLE chain length4",
        "by_graph": by_graph,
        "rule_variants_path6": variants,
        "star_role_scaffold_adjacency_witness": star_witness,
        "intact_no_catalyze_grid": grid_nocat,
        "representation_variant": representation_variant(),
        "scale": scale,
        "scheduling_dependence": sched,
        "counterexamples": counterexamples,
        "scope": (
            "Finite exact local-event graph worlds; deterministic; no physical/"
            "quantum/gravity claim; schedule dependence explicitly bounded: results "
            "establish existential local formation under some legal schedules, not "
            "schedule-independent organization (path6 10/80 length-5 goal words; "
            "exact length-6 path6 enumeration: all 160 enabled disruption-free "
            "six-event words terminal without disruption, 125 goal-failing, 35 "
            "goal-reaching, with only 5 all-scaffold dead-end words as a subset)."
        ),
    }
