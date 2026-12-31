"""Stage-1 dialogue study B: local resource condensation and cumulative catalysts.

Distinct rule family from scaffold/role: sites carry token stages 0 empty,
1 raw resource, 2 condensed double resource, 3 persistent catalyst condensate,
4 organized role. Uniform local one-site-write rules:
- gather: 0 -> 2 if at least gather_threshold raw (1) neighbors
- condense: 2 -> 3 if at least condense_threshold raw (1) neighbors
- grow_catalyst: 0/1/2 -> 3 if adjacent catalyst 3
- organize: 0/1/2 -> 4 if adjacent catalyst 3 or role 4 (raw 1 permitted)
- disrupt: -> 0
No structures are supplied or installed; raw sites are not copied/spread.
"""
from __future__ import annotations
import itertools
import sys
from collections import deque
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT=Path(__file__).resolve().parents[3]; BASE=Path(__file__).resolve().parents[2]
for p in (str(ROOT),str(BASE)):
    if p not in sys.path: sys.path.append(p)
from autonomy_core import AutonomyEvent, AutonomyWorld, apply_event, reachable_within, shortest_to_goal  # noqa: E402

VAC, RAW, DOUBLE, CAT, ROLE = 0,1,2,3,4


def topology(graph: str, n: int=6):
    if graph=="path": edges=[(i,i+1) for i in range(n-1)]
    elif graph=="cycle": edges=[(i,(i+1)%n) for i in range(n)]
    elif graph=="star": edges=[(0,i) for i in range(1,n)]
    elif graph=="grid2x3": edges=[(0,1),(1,2),(3,4),(4,5),(0,3),(1,4),(2,5)]
    else: raise ValueError(graph)
    adj=[set() for _ in range(n)]
    for u,v in edges: adj[u].add(v); adj[v].add(u)
    return n,edges,tuple(tuple(sorted(a)) for a in adj)


def counts(st: Tuple[int,...]) -> Dict[str,int]:
    return {"raw":st.count(RAW),"double":st.count(DOUBLE),"catalyst":st.count(CAT),"role":st.count(ROLE),"vacant":st.count(VAC)}


def build_world(graph: str, init: Tuple[int,...], gather_threshold: int=2, condense_threshold: int=2, allow_grow: bool=True, allow_organize: bool=True) -> AutonomyWorld:
    n,_e,neigh=topology(graph,len(init)); events={}
    for i in range(n):
        nb=neigh[i]
        events[f"gather_{i}"]=AutonomyEvent(f"gather_{i}",nb,i,
            lambda reads,old,k=gather_threshold: DOUBLE if (old==VAC and sum(1 for v in reads if v==RAW)>=k) else None)
        events[f"condense_{i}"]=AutonomyEvent(f"condense_{i}",nb,i,
            lambda reads,old,k=condense_threshold: CAT if (old==DOUBLE and sum(1 for v in reads if v==RAW)>=k) else None)
        if allow_grow:
            events[f"grow_catalyst_{i}"]=AutonomyEvent(f"grow_catalyst_{i}",nb,i,
                lambda reads,old: CAT if (old in (VAC,RAW,DOUBLE) and any(v==CAT for v in reads)) else None)
        if allow_organize:
            events[f"organize_{i}"]=AutonomyEvent(f"organize_{i}",nb,i,
                lambda reads,old: ROLE if (old in (VAC,RAW,DOUBLE) and any(v in (CAT,ROLE) for v in reads)) else None)
        events[f"disrupt_{i}"]=AutonomyEvent(f"disrupt_{i}",(),i,lambda reads,old: VAC)
    return AutonomyWorld(n=n,initial=init,events=events,neighbors=neigh,description=f"{graph} condensation")


def goal(st): return counts(st)["catalyst"]>=3 and counts(st)["role"]>=2


def _run_prefix(world: AutonomyWorld, state: Tuple[int, ...], prefix) -> Tuple[Optional[Tuple[int, ...]], bool, List[Dict[str, Any]]]:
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
    retained_prefix,
    formed_prefix,
    removed_prefix,
    noop_prefix,
    idle_site: int = 5,
) -> Dict[str, Any]:
    """Equal-cost retained/removed/no-op prefix intervention control."""
    def _total(prefix_cost: int, res: Dict[str, Any]) -> Optional[int]:
        return None if res["min_events"] is None else prefix_cost + res["min_events"]

    def _goal_within(state, budget) -> bool:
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

def initial_states(graph):
    if graph=="star":
        ini=[0]*6; ini[1]=RAW; ini[2]=RAW; prev=[0]*6; prev[2]=RAW; seed=0
    else:
        ini=[0]*6; ini[0]=RAW; ini[2]=RAW; prev=[0]*6; prev[2]=RAW; seed=1
    return {"intact":tuple(ini),"prevented":tuple(prev),"seed":seed}


def growth_trace(world, witness, goal_fn):
    st=world.initial; trace=[{"step":0,"event":None,"state":list(st),**counts(st)}]
    for k,a in enumerate(witness,1):
        st=apply_event(world,st,a)
        if st is None: raise RuntimeError(a)
        trace.append({"step":k,"event":a,"state":list(st),**counts(st)})
    return {"steps":trace,"final_goal":goal_fn(st)}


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
    active_vals: Tuple[int, ...] = (CAT, ROLE),
    alphabet_size: int = 5,
    example_limit: int = 5,
    highlight_examples: Tuple[Tuple[Tuple[int, ...], int], ...] = (),
) -> Dict[str, Any]:
    """Exact all-reachable goal-state single-site damage recovery boundary.

    Enumerates every state reachable from the initial state, identifies every
    reachable goal state, and for every active structure site (catalyst/role) in
    each goal state applies ``disrupt_i`` and computes the exact minimum number
    of local events to reach any goal-predicate state via multi-source reverse
    BFS over the full finite product state space from all goal-predicate states.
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


def analyze_graph(graph, budget=7):
    info=initial_states(graph); ini=info["intact"]; prev=info["prevented"]; seed=info["seed"]
    w=build_world(graph,ini)
    res=shortest_to_goal(w,ini,goal)
    tr=growth_trace(w,res["witness"],goal) if res["reachable"] else None
    wp=build_world(graph,prev); resp=shortest_to_goal(wp,prev,goal)
    prefix=[f"gather_{seed}",f"condense_{seed}",f"disrupt_{seed}"]
    st=ini
    for a in prefix: st=apply_event(w,st,a)
    remres=shortest_to_goal(w,st,goal)
    rw=reachable_within(w,st,max(0,budget-len(prefix)))
    rem_goal=any(goal(x) for x in rw); maxcats=max((counts(x)["catalyst"] for x in rw),default=0); maxroles=max((counts(x)["role"] for x in rw),default=0)
    first_cat=shortest_to_goal(w,ini,lambda s: counts(s)["catalyst"]>=1)
    first_role=shortest_to_goal(w,ini,lambda s: counts(s)["role"]>=1)
    first_role_prev=shortest_to_goal(wp,prev,lambda s: counts(s)["role"]>=1)
    first_role_post=shortest_to_goal(w,st,lambda s: counts(s)["role"]>=1)
    recovery=[]
    if tr:
        final=tuple(tr["steps"][-1]["state"])
        for i in range(6):
            if final[i] in (CAT,ROLE):
                dmg=apply_event(w,final,f"disrupt_{i}")
                rep=shortest_to_goal(w,dmg,goal)
                recovery.append({"site":i,"value":final[i],"recoverable":rep["reachable"],"min_repair_events":rep["min_events"],"repair_witness":rep["witness"]})
    return {"graph":graph,"initial":list(ini),"seed":seed,"budget":budget,"goal":"catalyst>=3 and role>=2",
            "intact":{"optimal":res,"growth_trace":tr},"prevented":{"optimal":resp},
            "removed":{"prefix":prefix,"prefix_cost":len(prefix),"post_equals_initial":st==ini,"remaining_goal":remres,"total_min":None if remres["min_events"] is None else len(prefix)+remres["min_events"],"at_matched_budget":{"goal_reached":rem_goal,"max_catalyst":maxcats,"max_role":maxroles,"states":len(rw)}},
            "equal_cost_control":_equal_cost_control(
                w, ini, goal,
                retained_prefix=[f"gather_{seed}", f"condense_{seed}", "disrupt_5"],
                formed_prefix=[f"gather_{seed}", f"condense_{seed}"],
                removed_prefix=prefix,
                noop_prefix=["disrupt_5", "disrupt_5", "disrupt_5"],
                idle_site=5,
            ),
            "causal_enablement":{"first_catalyst_intact":first_cat,"first_role_intact":first_role,"first_role_prevented":first_role_prev,"first_role_removed_post":first_role_post,"first_role_removed_total":None if first_role_post["min_events"] is None else len(prefix)+first_role_post["min_events"]},
            "witness_final_state_recovery":recovery,"witness_all_single_site_recoverable":bool(recovery) and all(r["recoverable"] for r in recovery),"witness_max_repair_cost":max((r["min_repair_events"] for r in recovery if r["min_repair_events"] is not None),default=None),
            "all_reachable_goal_damage_recovery":all_reachable_goal_damage_recovery(
                w, goal, active_vals=(CAT, ROLE), alphabet_size=5,
                highlight_examples=(((3, 4, 3, 3, 4, 0), 0),),
            )}


def rule_variants():
    info=initial_states("path"); ini=info["intact"]; prev=info["prevented"]; out={}
    # threshold1 single raw can condense
    w1=build_world("path",prev,gather_threshold=1,condense_threshold=1); r=shortest_to_goal(w1,prev,goal)
    out["path_threshold1_prevented"]={"goal_reachable":r["reachable"],"min_events":r["min_events"],"witness":r["witness"]}
    # threshold3 path degree2 impossible
    w3=build_world("path",ini,condense_threshold=3); r3=shortest_to_goal(w3,ini,goal)
    out["path_threshold3_intact"]={"goal_reachable":r3["reachable"],"min_events":r3["min_events"],"witness":r3["witness"]}
    # no catalyst growth
    wng=build_world("path",ini,allow_grow=False); rng=shortest_to_goal(wng,ini,goal)
    out["path_no_grow_intact"]={"goal_reachable":rng["reachable"],"min_events":rng["min_events"],"witness":rng["witness"]}
    # no organize roles -> goal unreachable
    wno=build_world("path",ini,allow_organize=False); rno=shortest_to_goal(wno,ini,goal)
    out["path_no_organize_intact"]={"goal_reachable":rno["reachable"],"min_events":rno["min_events"],"witness":rno["witness"]}
    return out


def scale_study():
    rows=[]
    for graph in ("path","cycle","star"):
        for n in (6,8,10,12):
            if graph=="star":
                ini=[0]*n; ini[1]=RAW; ini[2]=RAW
                edges=[(0,i) for i in range(1,n)]
            else:
                ini=[0]*n; ini[0]=RAW; ini[2]=RAW
                edges=[(i,(i+1)%n) for i in range(n)] if graph=="cycle" else [(i,i+1) for i in range(n-1)]
            adj=[set() for _ in range(n)]
            for u,v in edges: adj[u].add(v); adj[v].add(u)
            nbs=tuple(tuple(sorted(x)) for x in adj)
            def step_local(st,kind,i):
                arr=list(st); old=st[i]; reads=[st[j] for j in nbs[i]]
                if kind=="gather":
                    if old==VAC and sum(1 for v in reads if v==RAW)>=2: arr[i]=DOUBLE; return tuple(arr)
                elif kind=="condense":
                    if old==DOUBLE and sum(1 for v in reads if v==RAW)>=2: arr[i]=CAT; return tuple(arr)
                elif kind=="grow":
                    if old in (VAC,RAW,DOUBLE) and any(v==CAT for v in reads): arr[i]=CAT; return tuple(arr)
                elif kind=="role":
                    if old in (VAC,RAW,DOUBLE) and any(v in (CAT,ROLE) for v in reads): arr[i]=ROLE; return tuple(arr)
                return None
            for k in range(1, min(4,n-1)+1):
                for r in range(0, min(3,n-k)+1):
                    if graph=="star":
                        seed=0
                        # catalysts: center + leaves (prefer leaf1 raw, then vacant leaves)
                        cat_leaves=([1]+list(range(3,n)))[:k-1]
                        role_candidates=[i for i in range(1,n) if i not in cat_leaves]
                        word=["gather_0","condense_0"]+[f"grow_catalyst_{i}" for i in cat_leaves]+[f"organize_{i}" for i in role_candidates[:r]]
                    else:
                        seed=1
                        word=["gather_1","condense_1"]+[f"grow_catalyst_{i}" for i in range(2,k+1)]
                        candidates=[0]+list(range(k+1,n))
                        word += [f"organize_{i}" for i in candidates[:r]]
                    st=tuple(ini); ok=True
                    for act in word:
                        if act.startswith("grow_catalyst_"):
                            kind = "grow"; i = int(act.rsplit("_", 1)[1])
                        elif act.startswith("organize_"):
                            kind = "role"; i = int(act.rsplit("_", 1)[1])
                        else:
                            kind, i_s = act.rsplit("_", 1); i = int(i_s)
                        ns=step_local(st,kind,i)
                        if ns is None: ok=False; break
                        st=ns
                    c=counts(st)
                    expected=k+r+1
                    rows.append({"graph":graph,"n":n,"target_catalyst":k,"target_role":r,"events":word,"event_count":len(word),"expected_lower_bound_k_plus_r_plus_1":expected,"achieved_counts":{"catalyst":c["catalyst"],"role":c["role"]},"schedule_optimal":ok and c["catalyst"]==k and c["role"]==r and len(word)==expected,"capacity_k_plus_r_le_n":k+r<=n})
    # exact BFS checks n6 path for goal thresholds k,r
    ini=initial_states("path")["intact"]; w=build_world("path",ini)
    exact=[]
    for k,r in ((1,0),(2,0),(2,1),(3,1),(3,2)):
        go=lambda s,kk=k,rr=r: counts(s)["catalyst"]>=kk and counts(s)["role"]>=rr
        res=shortest_to_goal(w,ini,go)
        exact.append({"k":k,"r":r,"min_events":res["min_events"],"expected_k_plus_r_plus_1":k+r+1,"matches":res["min_events"]==k+r+1,"witness":res["witness"]})
    return {"principle":"For condensation rule family, reaching k catalyst sites and r role sites from initial raw pair requires at least k+r+1 events (first catalyst needs gather write plus condense write =2 on one site; each other final catalyst/role site at least one write), and explicit local schedules achieve k+r+1 when k>=1 and capacity holds.","rows":rows,"checks_total":len(rows),"all_schedules_optimal":all(x["schedule_optimal"] for x in rows),"exact_n6_bfs_checks":exact,"exact_n6_all_match":all(x["matches"] for x in exact)}


def build_study():
    by_graph={g:analyze_graph(g) for g in ("path","cycle","star","grid2x3")}
    return {"study":"local_resource_condensation_cumulative_catalysts","rule_summary":"gather 0 -> 2 if >=2 raw neighbors; condense 2 -> 3 if >=2 raw neighbors; grow_catalyst 0/1/2 -> 3 if adjacent catalyst; organize 0/1/2 -> 4 if adjacent catalyst or role (raw 1 permitted); disrupt -> 0; one-site local writes only.","organize_allowed_old_states":[0,1,2],"by_graph":by_graph,"rule_variants_path6":rule_variants(),"scale":scale_study(),"counterexamples":[
        {"name":"threshold_exceeds_local_degree","evidence":"path_threshold3_intact goal unreachable","lesson":"condensation threshold must fit local raw-neighbor capacity."},
        {"name":"single_raw_seeds_under_threshold1","evidence":"path_threshold1_prevented goal reachable","lesson":"threshold1 removes threshold/prevention boundary."},
        {"name":"no_catalyst_growth_stops_goal","evidence":"path_no_grow_intact goal unreachable","lesson":"catalyst propagation/repair is required for multi-catalyst accumulation."},
        {"name":"no_role_rule_blocks_product","evidence":"path_no_organize_intact goal unreachable","lesson":"role organization rule required for cumulative catalyst+role goal."},
    ],"scope":"Finite exact local-event worlds with integer token/catalyst/role states; deterministic; no physical/quantum/gravity claim."}
