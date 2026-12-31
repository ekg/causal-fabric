"""Autonomous persistent-structure formation and cumulative organization study.

Exact finite synchronous/asynchronous local-event worlds with no supplied or
operator-installed structures.  Uniform local rules nucleate scaffold from raw
monomers, grow scaffold, differentiate/propagate roles, and permit local
disruption.  Compares intact, prevented and removed structures under matched
rules and budgets across topologies/rules/representations/scale.
"""
from __future__ import annotations
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from autonomy_core import (
    AutonomyEvent, AutonomyWorld, apply_event, reachable_within,
    shortest_to_goal, state_structure_counts,
)

VACANT, RAW, SCAFFOLD, ROLE = 0, 1, 2, 3
MASK_ALL = {VACANT, RAW, SCAFFOLD, ROLE}


def topology_graph(name: str, n: int = 6) -> Tuple[int, List[Tuple[int, int]]]:
    if name == "path":
        return n, [(i, i + 1) for i in range(n - 1)]
    if name == "cycle":
        return n, [(i, (i + 1) % n) for i in range(n)]
    if name == "star":
        return n, [(0, i) for i in range(1, n)]
    if name == "grid2x3":
        if n != 6:
            raise ValueError("grid2x3 requires n=6")
        return 6, [(0, 1), (1, 2), (3, 4), (4, 5), (0, 3), (1, 4), (2, 5)]
    raise ValueError(name)


def _neighbors(n: int, edges: List[Tuple[int, int]]) -> Tuple[Tuple[int, ...], ...]:
    adj = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v); adj[v].add(u)
    return tuple(tuple(sorted(a)) for a in adj)


def build_world(
    topology: str,
    initial: Tuple[int, ...],
    nucleate_threshold: int = 2,
    allow_grow: bool = True,
    role_rule: str = "scaffold_or_role",
    allow_disrupt: bool = True,
    description: str = "",
) -> AutonomyWorld:
    n, edges = topology_graph(topology, len(initial))
    neighbors = _neighbors(n, edges)
    events: Dict[str, AutonomyEvent] = {}
    for i in range(n):
        nb = neighbors[i]
        # Autonomous nucleation: local interaction of at least threshold raw
        # neighbors on a vacant site creates a persistent scaffold.
        events[f"nucleate_{i}"] = AutonomyEvent(
            f"nucleate_{i}", nb, i,
            lambda reads, old, k=nucleate_threshold: SCAFFOLD if (old == VACANT and sum(1 for v in reads if v == RAW) >= k) else None,
            "local raw-neighbor nucleation of scaffold",
        )
        if allow_grow:
            events[f"grow_{i}"] = AutonomyEvent(
                f"grow_{i}", nb, i,
                lambda reads, old: SCAFFOLD if (old in (VACANT, RAW) and any(v == SCAFFOLD for v in reads)) else None,
                "scaffold growth/repair from adjacent scaffold",
            )
        if role_rule == "scaffold_or_role":
            events[f"role_{i}"] = AutonomyEvent(
                f"role_{i}", nb, i,
                lambda reads, old: ROLE if (old in (VACANT, RAW) and any(v in (SCAFFOLD, ROLE) for v in reads)) else None,
                "role differentiation from scaffold or role neighbor and propagation",
            )
        elif role_rule == "scaffold_only":
            events[f"role_{i}"] = AutonomyEvent(
                f"role_{i}", nb, i,
                lambda reads, old: ROLE if (old == VACANT and any(v == SCAFFOLD for v in reads)) else None,
                "role differentiation strictly from adjacent scaffold, no role propagation",
            )
        elif role_rule == "direct_raw":
            events[f"role_{i}"] = AutonomyEvent(
                f"role_{i}", nb, i,
                lambda reads, old: ROLE if (old in (VACANT, RAW) and any(v in (RAW, SCAFFOLD, ROLE) for v in reads)) else None,
                "role differentiation from raw as well as scaffold/role",
            )
        else:
            raise ValueError(role_rule)
        if allow_disrupt:
            events[f"disrupt_{i}"] = AutonomyEvent(
                f"disrupt_{i}", (), i, lambda reads, old: VACANT,
                "local disruption/removal event",
            )
    return AutonomyWorld(n=n, initial=initial, events=events, neighbors=neighbors,
                         description=description or f"{topology} intact={initial}")


def initial_states(topology: str) -> Dict[str, Tuple[int, ...]]:
    n = 6
    if topology == "star":
        intact_arr = [0] * n; intact_arr[1] = RAW; intact_arr[2] = RAW
        prevented_arr = [0] * n; prevented_arr[2] = RAW
        raw_sites = [1, 2]; seed = 0
    elif topology == "grid2x3":
        intact_arr = [0] * n; intact_arr[0] = RAW; intact_arr[2] = RAW
        prevented_arr = [0] * n; prevented_arr[2] = RAW
        raw_sites = [0, 2]; seed = 1
    else:  # path/cycle
        intact_arr = [0] * n; intact_arr[0] = RAW; intact_arr[2] = RAW
        prevented_arr = [0] * n; prevented_arr[2] = RAW
        raw_sites = [0, 2]; seed = 1
    return {"intact": tuple(intact_arr), "prevented": tuple(prevented_arr),
            "raw_sites": tuple(raw_sites), "seed": (seed,)}


def goal_profile(state: Tuple[int, ...], scaffold_goal: int = 3, role_goal: int = 2) -> bool:
    c = state_structure_counts(state)
    return c["scaffold"] >= scaffold_goal and c["role"] >= role_goal


def _profile_summary(world: AutonomyWorld, state: Tuple[int, ...], budget: int, goal) -> Dict[str, Any]:
    reach = reachable_within(world, state, budget)
    best_scaffold = 0; best_role = 0; best_total = 0; goal_states = []
    for st, (d, word) in reach.items():
        c = state_structure_counts(st)
        if c["scaffold"] > best_scaffold: best_scaffold = c["scaffold"]
        if c["role"] > best_role: best_role = c["role"]
        if c["scaffold"] + c["role"] > best_total: best_total = c["scaffold"] + c["role"]
        if goal(st): goal_states.append(st)
    return {
        "budget": budget,
        "reachable_states": len(reach),
        "goal_reached": bool(goal_states),
        "max_scaffold_count": best_scaffold,
        "max_role_count": best_role,
        "max_organized_sites": best_total,
    }


def _growth_trace(world: AutonomyWorld, witness: Sequence[str]) -> Dict[str, Any]:
    state = world.initial
    trace = [{
        "step": 0, "event": None, "state": list(state),
        **state_structure_counts(state),
    }]
    organized = trace[0]["scaffold"] + trace[0]["role"]
    strict = True
    for step, ev in enumerate(witness, 1):
        nxt = apply_event(world, state, ev)
        if nxt is None:
            raise RuntimeError(f"witness event disabled: {ev}")
        state = nxt
        counts = state_structure_counts(state)
        trace.append({"step": step, "event": ev, "state": list(state), **counts})
        new_org = counts["scaffold"] + counts["role"]
        if new_org <= organized:
            strict = False
        organized = new_org
    return {"steps": trace, "strictly_cumulative": strict,
            "final_goal": goal_profile(state), "final_state": list(state)}


def analyze_topology(topology: str, budget: int = 5) -> Dict[str, Any]:
    info = initial_states(topology)
    intact_init = info["intact"]; prevented_init = info["prevented"]
    seed = info["seed"][0]
    intact = build_world(topology, intact_init, description=f"{topology} intact")
    prevented = build_world(topology, prevented_init, description=f"{topology} prevented (single monomer)")
    goal = goal_profile
    # Intact optimal goal
    intact_res = shortest_to_goal(intact, intact_init, goal)
    intact_within = _profile_summary(intact, intact_init, budget, goal)
    growth = _growth_trace(intact, intact_res["witness"]) if intact_res["reachable"] else None
    # Prevented
    prevented_res = shortest_to_goal(prevented, prevented_init, goal)
    prevented_within = _profile_summary(prevented, prevented_init, budget, goal)
    # Removed: form first scaffold then locally disrupt it, under shared prefix
    prefix = (f"nucleate_{seed}", f"disrupt_{seed}")
    mid = apply_event(intact, intact_init, prefix[0])
    post = apply_event(intact, mid, prefix[1]) if mid is not None else None
    removed_goal_from_post = shortest_to_goal(intact, post, goal) if post is not None else {"reachable": False}
    removed = build_world(topology, post if post is not None else intact_init, description=f"{topology} removed")
    removed_within_remaining = _profile_summary(intact, post, max(0, budget - len(prefix)), goal) if post is not None else {}
    # Causal enablement costs: first scaffold and first role
    first_scaffold = shortest_to_goal(intact, intact_init, lambda s: state_structure_counts(s)["scaffold"] >= 1)
    first_role_intact = shortest_to_goal(intact, intact_init, lambda s: state_structure_counts(s)["role"] >= 1)
    first_role_prevented = shortest_to_goal(prevented, prevented_init, lambda s: state_structure_counts(s)["role"] >= 1)
    first_role_removed_post = shortest_to_goal(intact, post, lambda s: state_structure_counts(s)["role"] >= 1) if post is not None else {"reachable": False}
    # Single-site recovery from goal state
    recovery = []
    final_state = tuple(growth["final_state"]) if growth else None
    if final_state is not None:
        for i in range(6):
            if final_state[i] in (SCAFFOLD, ROLE):
                dmg_event = f"disrupt_{i}"
                damaged = apply_event(intact, final_state, dmg_event)
                rep = shortest_to_goal(intact, damaged, goal)
                recovery.append({"site": i, "value": final_state[i], "damage_event": dmg_event,
                                 "recoverable": rep["reachable"], "min_repair_events": rep["min_events"],
                                 "repair_witness": rep["witness"]})
    removed_total_min = None if (post is None or removed_goal_from_post.get("min_events") is None) else len(prefix) + removed_goal_from_post["min_events"]
    return {
        "topology": topology,
        "intact_initial": list(intact_init),
        "prevented_initial": list(prevented_init),
        "seed_site": seed,
        "goal": "scaffold_count>=3 and role_count>=2",
        "budget": budget,
        "intact": {
            "optimal": intact_res,
            "at_budget": intact_within,
            "growth_trace": growth,
            "single_site_recovery": recovery,
            "all_single_site_goal_damages_recoverable": bool(recovery) and all(r["recoverable"] for r in recovery),
            "max_repair_cost": max((r["min_repair_events"] for r in recovery if r["min_repair_events"] is not None), default=None),
        },
        "prevented": {
            "optimal": prevented_res,
            "at_budget": prevented_within,
        },
        "removed": {
            "prefix_events": list(prefix),
            "prefix_cost": len(prefix),
            "post_state": list(post) if post is not None else None,
            "post_equals_intact_initial": post == intact_init,
            "remaining_goal": removed_goal_from_post,
            "total_min_events_from_start": removed_total_min,
            "at_matched_budget_remaining": removed_within_remaining,
        },
        "causal_enablement": {
            "first_scaffold_intact": first_scaffold,
            "first_role_intact": first_role_intact,
            "first_role_prevented": first_role_prevented,
            "first_role_removed_post": first_role_removed_post,
            "first_role_removed_total_min": None if first_role_removed_post.get("min_events") is None else len(prefix) + first_role_removed_post["min_events"],
        },
    }


def _max_reachable_profile(world: AutonomyWorld, initial: Tuple[int, ...]) -> Dict[str, Any]:
    res = shortest_to_goal(world, initial, goal_profile)
    # compute max structures over all reachable states (for unreachable goal diagnostics)
    reach = reachable_within(world, initial, budget=12)
    max_sc = max((state_structure_counts(s)["scaffold"] for s in reach), default=0)
    max_role = max((state_structure_counts(s)["role"] for s in reach), default=0)
    return {"goal_reachable": res["reachable"], "goal_min_events": res["min_events"],
            "max_scaffold": max_sc, "max_role": max_role, "reachable_states_up_to_12": len(reach)}


def rule_variants() -> Dict[str, Any]:
    path_intact = initial_states("path")["intact"]
    path_prev = initial_states("path")["prevented"]
    out = {}
    # threshold1 path
    w = build_world("path", path_prev, nucleate_threshold=1)
    out["path_threshold1_prevented"] = _max_reachable_profile(w, path_prev)
    w2 = build_world("path", path_intact, nucleate_threshold=1)
    out["path_threshold1_intact"] = _max_reachable_profile(w2, path_intact)
    # threshold3 path (degree2 -> impossible)
    w3 = build_world("path", path_intact, nucleate_threshold=3)
    out["path_threshold3_intact"] = _max_reachable_profile(w3, path_intact)
    # threshold3 grid with 3 raw neighbors of site1 (0,2,4)
    grid_three = [0] * 6; grid_three[0] = RAW; grid_three[2] = RAW; grid_three[4] = RAW
    w4 = build_world("grid2x3", tuple(grid_three), nucleate_threshold=3)
    out["grid_threshold3_intact_three_raw"] = _max_reachable_profile(w4, tuple(grid_three))
    grid_single = [0] * 6; grid_single[2] = RAW
    w5 = build_world("grid2x3", tuple(grid_single), nucleate_threshold=3)
    out["grid_threshold3_prevented"] = _max_reachable_profile(w5, tuple(grid_single))
    # no_grow path
    w6 = build_world("path", path_intact, allow_grow=False)
    out["path_no_grow_intact"] = _max_reachable_profile(w6, path_intact)
    # role scaffold_only path
    w7 = build_world("path", path_intact, role_rule="scaffold_only")
    out["path_role_scaffold_only_intact"] = _max_reachable_profile(w7, path_intact)
    # direct_raw role path: role can appear from raw without scaffold
    w8 = build_world("path", path_prev, role_rule="direct_raw")
    first_role_prev = shortest_to_goal(w8, path_prev, lambda s: state_structure_counts(s)["role"] >= 1)
    first_role_intact = shortest_to_goal(build_world("path", path_intact, role_rule="direct_raw"), path_intact,
                                         lambda s: state_structure_counts(s)["role"] >= 1)
    out["path_role_direct_raw_prevented"] = {"first_role": first_role_prev,
                                             "max_profile": _max_reachable_profile(w8, path_prev)}
    out["path_role_direct_raw_intact"] = {"first_role": first_role_intact}
    return out


def representation_variant() -> Dict[str, Any]:
    """Relabel canonical site states by a bijection; verify BFS/min-cost invariance."""
    path_intact = initial_states("path")["intact"]
    canonical = build_world("path", path_intact)
    fwd = {VACANT: "vacant", RAW: "raw", SCAFFOLD: "scaffold", ROLE: "role"}
    inv = {v: k for k, v in fwd.items()}
    init_sym = tuple(fwd[v] for v in path_intact)
    events = {}
    for name, ev in canonical.events.items():
        canon_rule = ev.rule
        def make_rule(rule):
            def sym_rule(reads, old):
                res = rule(tuple(inv[v] for v in reads), inv[old])
                return None if res is None else fwd[res]
            return sym_rule
        events[name] = AutonomyEvent(name, ev.reads, ev.write, make_rule(canon_rule), ev.description)
    sym_world = AutonomyWorld(n=canonical.n, initial=init_sym, events=events,
                              neighbors=canonical.neighbors, description="symbolic-relabeled path intact")
    def goal_sym(st):
        vals = [inv[v] for v in st]
        return goal_profile(tuple(vals))
    res_can = shortest_to_goal(canonical, path_intact, goal_profile)
    res_sym = shortest_to_goal(sym_world, init_sym, goal_sym)
    mapped_witness_state = None
    if res_sym["reachable"]:
        cur = init_sym
        for a in res_sym["witness"]:
            cur = apply_event(sym_world, cur, a)
        mapped_witness_state = [inv[v] for v in cur]
    return {
        "bijection": {str(k): v for k, v in fwd.items()},
        "canonical_min_events": res_can["min_events"],
        "symbolic_min_events": res_sym["min_events"],
        "witnesses_equal": res_can["witness"] == res_sym["witness"],
        "mapped_final_state": mapped_witness_state,
        "representation_invariant_min_cost": res_can["min_events"] == res_sym["min_events"] and res_can["witness"] == res_sym["witness"],
    }


def scale_study() -> Dict[str, Any]:
    """Symbolic schedule + first-writer lower bound across scale/topology."""
    rows = []
    for topology in ("path", "cycle", "star"):
        for n in (6, 8, 10, 12):
            if topology == "star":
                init_arr = [0] * n; init_arr[1] = RAW; init_arr[2] = RAW; init = tuple(init_arr)
            else:
                init_arr = [0] * n; init_arr[0] = RAW; init_arr[2] = RAW; init = tuple(init_arr)
            # Build via generic topology first to get events (grid not used).
            world = build_world(topology, init)
            for k in range(1, min(4, n - 1) + 1):
                for r in range(0, min(3, n - k) + 1):
                    if k + r < 1:
                        continue
                    if topology == "star":
                        scaffold_leaves = [1] + list(range(3, n))[: k - 1] if k > 1 else []
                        scaffold_leaves = scaffold_leaves[: k - 1]
                        # choose leaves including raw leaf1 if k>=2, then ascending vacant
                        if k == 1:
                            scaffold_leaves = []
                        else:
                            cand = [1] + [i for i in range(3, n)]
                            scaffold_leaves = cand[: k - 1]
                        role_candidates = [i for i in range(1, n) if i not in scaffold_leaves]
                        word = ["nucleate_0"] + [f"grow_{i}" for i in scaffold_leaves] + [f"role_{i}" for i in role_candidates[:r]]
                    else:
                        scaffold_sites = list(range(1, k + 1))  # 1..k
                        word = ["nucleate_1"] + [f"grow_{i}" for i in range(2, k + 1)]
                        role_candidates = list(range(k + 1, n)) + [0]
                        word += [f"role_{i}" for i in role_candidates[:r]]
                    cur = init
                    ok = True
                    for ev in word:
                        nxt = apply_event(world, cur, ev)
                        if nxt is None:
                            ok = False; break
                        cur = nxt
                    counts = state_structure_counts(cur) if ok else {"scaffold": -1, "role": -1}
                    achieved = ok and counts["scaffold"] == k and counts["role"] == r
                    expected_min = k + r
                    rows.append({
                        "topology": topology, "n": n, "target_scaffolds": k, "target_roles": r,
                        "schedule_events": word, "schedule_length": len(word),
                        "expected_lower_bound_k_plus_r": expected_min,
                        "achieved_counts": {"scaffold": counts.get("scaffold"), "role": counts.get("role")},
                        "schedule_optimal": achieved and len(word) == expected_min,
                        "capacity_condition_k_plus_r_le_n": (k + r <= n),
                    })
    # Exact BFS checks for n=6 path selected (k,r) goals
    path_init = initial_states("path")["intact"]
    w = build_world("path", path_init)
    exact_checks = []
    for k, r in ((1, 0), (2, 0), (2, 1), (3, 1), (3, 2)):
        goal = lambda s, kk=k, rr=r: state_structure_counts(s)["scaffold"] >= kk and state_structure_counts(s)["role"] >= rr
        res = shortest_to_goal(w, path_init, goal)
        exact_checks.append({"k": k, "r": r, "min_events": res["min_events"],
                             "expected_k_plus_r": k + r, "matches": res["min_events"] == k + r,
                             "witness": res["witness"]})
    return {
        "principle": "Under one-site local writes, reaching k persistent scaffold sites and r role sites from initial states with neither requires at least k+r events (each of the k+r distinct final sites must be written at least once); explicit local schedules achieve k+r whenever k>=1 and k+r<=n across path/cycle/star (with raw seed pair).",
        "rows": rows,
        "checks_total": len(rows),
        "all_schedules_optimal": all(r["schedule_optimal"] for r in rows),
        "max_n_checked": 12,
        "exact_n6_bfs_checks": exact_checks,
        "exact_n6_all_match": all(c["matches"] for c in exact_checks),
        "grid_n6_fixed_schedule": {
            "events": ["nucleate_1", "grow_4", "grow_3", "role_5", "role_2"],
            "length": 5, "target": {"scaffold": 3, "role": 2},
            "note": "grid2x3 reaches same goal in same 5 events with its geometric adjacency; capacity/topology invariant for this target.",
        },
    }


def build_study() -> Dict[str, Any]:
    topology_names = ("path", "cycle", "star", "grid2x3")
    topo = {name: analyze_topology(name, budget=5) for name in topology_names}
    invariant = {
        "all_intact_optimal_cost_5": all(topo[n]["intact"]["optimal"]["min_events"] == 5 for n in topology_names),
        "all_prevented_goal_unreachable": all(topo[n]["prevented"]["optimal"]["reachable"] is False for n in topology_names),
        "all_removed_post_equals_initial": all(topo[n]["removed"]["post_equals_intact_initial"] is True for n in topology_names),
        "all_removed_total_min_7": all(topo[n]["removed"]["total_min_events_from_start"] == 7 for n in topology_names),
        "all_at_budget5_intact_goal_true": all(topo[n]["intact"]["at_budget"]["goal_reached"] is True for n in topology_names),
        "all_at_budget5_prevented_goal_false": all(topo[n]["prevented"]["at_budget"]["goal_reached"] is False for n in topology_names),
        "all_at_budget5_removed_goal_false": all(topo[n]["removed"]["at_matched_budget_remaining"]["goal_reached"] is False for n in topology_names),
        "all_first_role_intact_equal": len({topo[n]["causal_enablement"]["first_role_intact"]["min_events"] for n in topology_names}) == 1,
        "first_role_intact_value": sorted({topo[n]["causal_enablement"]["first_role_intact"]["min_events"] for n in topology_names})[0],
        "all_prevented_role_unreachable": all(topo[n]["causal_enablement"]["first_role_prevented"]["reachable"] is False for n in topology_names),
        "all_removed_first_role_total_equal": len({topo[n]["causal_enablement"]["first_role_removed_total_min"] for n in topology_names}) == 1,
        "removed_first_role_total_value": sorted({topo[n]["causal_enablement"]["first_role_removed_total_min"] for n in topology_names})[0],
        "all_single_site_goal_damages_recoverable_cost_1": all(topo[n]["intact"]["all_single_site_goal_damages_recoverable"] and topo[n]["intact"]["max_repair_cost"] == 1 for n in topology_names),
    }
    variants = rule_variants()
    rep = representation_variant()
    scale = scale_study()
    return {
        "study": "autonomous_scaffold_cumulative_organization",
        "model_summary": "Uniform local events read neighbor/self states and write one site: nucleate (raw-neighbor threshold -> scaffold), grow (adjacent scaffold -> scaffold), role (adjacent scaffold/role -> role), disrupt (site -> vacant). No supplied structures or installation events; initial raw monomers only.",
        "topology_comparison": {
            "budget": 5,
            "goal": "scaffold>=3 and role>=2",
            "by_topology": topo,
            "invariance_summary": invariant,
        },
        "rule_variants_path6_and_grid": variants,
        "representation_variant": rep,
        "scale_study": scale,
        "counterexamples": [
            {"name": "threshold_exceeds_local_degree", "evidence": "path_threshold3_intact max scaffold0", "lesson": "nucleation threshold must be achievable by local neighbor count; topology degree is a boundary condition."},
            {"name": "role_direct_from_raw_destroys_scaffold_necessity", "evidence": "path_role_direct_raw_prevented first_role reachable without scaffold", "lesson": "scaffold necessity for role onset depends on role rule requiring scaffold/role predecessor."},
            {"name": "no_scaffold_growth_stops_cumulative_goal", "evidence": "path_no_grow_intact goal_reachable false", "lesson": "persistent scaffold growth/repair rule is needed for cumulative scaffold organization."},
            {"name": "scaffold_only_roles_increase_cost", "evidence": "path_role_scaffold_only_intact goal_min_events 6 vs base 5 (witness uses disrupt to free a raw site)", "lesson": "removing role propagation leaves cumulative goal reachable but raises minimum cost by 1; rule variants alter resource requirements, not merely feasibility."},
            {"name": "low_diameter_does_not_force_geometric_order", "evidence": "star/grid topologies show same 5-event autonomous cumulative goal but distinct adjacency; low diameter not equated with dimension."},
        ],
        "principles": [
            "Autonomous seed necessity under base rule: no scaffold/role initial; scaffold appears only via local raw-neighbor nucleation; prevention by removing raw pair makes scaffold/role goals unreachable.",
            "Cumulative organization: intact history increases scaffold+role count by one per event from 0 to 5; each new scaffold/role site is written by a uniform local rule and enables next structure (roles require scaffold/role predecessor).",
            "Structure enables further organization: first role reachable in 2 events in intact, unreachable prevented, 4 events total after removal; goal 5 intact vs 7 removed vs unreachable prevented; matched budget5 intact succeeds while prevented/removed fail.",
            "Single-site damage repair: all scaffold/role goal sites recoverable in 1 local event via adjacent scaffold/role neighbor.",
            "Topology invariance for path/cycle/star/grid at n=6 on intact/prevented/removed/matched budget profiles; rule conditions and scale capacity k+r<=n delimit generality.",
            "Scale/first-writer lower bound: reaching k scaffold and r role sites requires at least k+r one-site-write events; explicit schedules achieve k+r for k>=1,k+r<=n on path/cycle/star, exact BFS confirms n=6 selected targets.",
            "Representation relabeling invariance: symbolic state names yield identical event witness and minimum cost.",
        ],
        "scope": "Finite exact local-event worlds n=6 topologies + symbolic schedules n<=12; deterministic local rules; no stochastic/continuous extension here; no physical/quantum/gravity/agency/selection claim.",
    }
