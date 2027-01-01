"""Public-only blinded observation variants for Round 3 C7.

Pure functions only: this module never opens files and never receives private
truth, provenance, split factors, or outcome labels.  Every function takes a
public deterministic transition-table world (or public summary fields) and
returns measured values.  The observation variants deliberately include
alternative exact procedures, alternative feature definitions, and
impoverished/partial observers.

Stdlib only.  No physical, quantum, gravitational, agency or selection claim.
"""
from __future__ import annotations

import sys
from collections import deque
from fractions import Fraction
from typing import Any, Dict, Iterable, List, Sequence, Tuple

SCORED_FIELDS: Tuple[str, ...] = (
    "reachable_state_count",
    "terminal_scc_count",
    "max_terminal_state_count",
    "terminal_total_states",
    "max_terminal_core_size",
    "max_terminal_union_support",
    "min_terminal_active",
    "max_terminal_active",
    "persistent_org",
    "generative",
    "recurrent_activity",
    "organization_class",
    "organization_signature",
)
PRIMARY_FIELDS: Tuple[str, ...] = SCORED_FIELDS + ("initial_active",)
EXACT_PROCEDURES: Tuple[str, ...] = ("tarjan", "kosaraju", "closure", "reach_char")


# ---------------------------------------------------------------------------
# Exact strongly-connected-component procedures
# ---------------------------------------------------------------------------

def _adjacency(state_count: int, edges: Sequence[Sequence[int]]) -> List[List[int]]:
    return [sorted({int(v) for v in row}) for row in edges]


def tarjan_sccs(state_count: int, edges: Sequence[Sequence[int]]) -> List[List[int]]:
    """Recursive Tarjan strongly connected components (Tarjan 1972)."""
    adj = _adjacency(state_count, edges)
    sys.setrecursionlimit(max(10000, state_count * 4 + 100))
    index = 0
    indices = [-1] * state_count
    low = [0] * state_count
    stack: List[int] = []
    on_stack = [False] * state_count
    comps: List[List[int]] = []

    def strongconnect(v: int) -> None:
        nonlocal index
        indices[v] = index
        low[v] = index
        index += 1
        stack.append(v)
        on_stack[v] = True
        for w in adj[v]:
            if indices[w] == -1:
                strongconnect(w)
                if low[w] < low[v]:
                    low[v] = low[w]
            elif on_stack[w] and indices[w] < low[v]:
                low[v] = indices[w]
        if low[v] == indices[v]:
            comp: List[int] = []
            while True:
                w = stack.pop()
                on_stack[w] = False
                comp.append(w)
                if w == v:
                    break
            comps.append(sorted(comp))

    for v in range(state_count):
        if indices[v] == -1:
            strongconnect(v)
    comps.sort(key=lambda c: (min(c), len(c)))
    return comps


def kosaraju_sccs(state_count: int, edges: Sequence[Sequence[int]]) -> List[List[int]]:
    """Iterative Kosaraju-Sharir strongly connected components."""
    adj = _adjacency(state_count, edges)
    radj: List[List[int]] = [[] for _ in range(state_count)]
    for v, row in enumerate(adj):
        for w in row:
            radj[w].append(v)
    visited = [False] * state_count
    order: List[int] = []
    for start in range(state_count):
        if visited[start]:
            continue
        visited[start] = True
        stack: List[Tuple[int, int]] = [(start, 0)]
        while stack:
            v, idx = stack[-1]
            if idx < len(adj[v]):
                w = adj[v][idx]
                stack[-1] = (v, idx + 1)
                if not visited[w]:
                    visited[w] = True
                    stack.append((w, 0))
            else:
                order.append(v)
                stack.pop()
    comps: List[List[int]] = []
    seen = [False] * state_count
    for start in reversed(order):
        if seen[start]:
            continue
        seen[start] = True
        comp: List[int] = []
        stack2 = [start]
        while stack2:
            v = stack2.pop()
            comp.append(v)
            for w in radj[v]:
                if not seen[w]:
                    seen[w] = True
                    stack2.append(w)
        comps.append(sorted(comp))
    comps.sort(key=lambda c: (min(c), len(c)))
    return comps


def reachability_rows(state_count: int, edges: Sequence[Sequence[int]]) -> List[int]:
    """Boolean transitive closure as bitsets (Warshall 1962)."""
    reach: List[int] = []
    for i, row in enumerate(edges):
        mask = 1 << i
        for w in row:
            mask |= 1 << int(w)
        reach.append(mask)
    for k in range(state_count):
        bit = 1 << k
        rk = reach[k]
        for i in range(state_count):
            if reach[i] & bit:
                reach[i] |= rk
    return reach


def closure_sccs(state_count: int, edges: Sequence[Sequence[int]]) -> List[List[int]]:
    """Mutual-reachability components computed from Boolean closure."""
    reach = reachability_rows(state_count, edges)
    seen = [False] * state_count
    comps: List[List[int]] = []
    for i in range(state_count):
        if seen[i]:
            continue
        comp = [j for j in range(state_count)
                if ((reach[i] >> j) & 1) and ((reach[j] >> i) & 1)]
        for j in comp:
            seen[j] = True
        comps.append(sorted(comp))
    comps.sort(key=lambda c: (min(c), len(c)))
    return comps


def reach_char_terminal_components(
    state_count: int, edges: Sequence[Sequence[int]]
) -> List[List[int]]:
    """Terminal SCCs via reachability characterization, without generic SCC code.

    v is in a terminal recurrent class iff every state reachable from v can
    reach v back.  Components are mutual-reachability classes within that set.
    """
    reach = reachability_rows(state_count, edges)
    terminal: List[int] = []
    for v in range(state_count):
        ok = True
        rv = reach[v]
        for w in range(state_count):
            if (rv >> w) & 1:
                if not ((reach[w] >> v) & 1):
                    ok = False
                    break
        if ok:
            terminal.append(v)
    seen = [False] * state_count
    comps: List[List[int]] = []
    term_set = set(terminal)
    for v in terminal:
        if seen[v]:
            continue
        comp = [w for w in terminal
                if w in term_set and ((reach[v] >> w) & 1) and ((reach[w] >> v) & 1)]
        for w in comp:
            seen[w] = True
        comps.append(sorted(comp))
    comps.sort(key=lambda c: (min(c), len(c)))
    return comps


def _closed_terminal_filter(
    state_count: int, edges: Sequence[Sequence[int]], comps: Sequence[Sequence[int]]
) -> List[List[int]]:
    adj = _adjacency(state_count, edges)
    comp_of = [-1] * state_count
    for ci, comp in enumerate(comps):
        for v in comp:
            comp_of[v] = ci
    terminal: List[List[int]] = []
    for ci, comp in enumerate(comps):
        closed = True
        for v in comp:
            for w in adj[v]:
                if comp_of[w] != ci:
                    closed = False
                    break
            if not closed:
                break
        if closed:
            terminal.append(sorted(comp))
    terminal.sort(key=lambda c: (min(c), len(c)))
    return terminal


def terminal_components(
    state_count: int, edges: Sequence[Sequence[int]], procedure: str = "tarjan"
) -> List[List[int]]:
    if procedure == "tarjan":
        comps = tarjan_sccs(state_count, edges)
    elif procedure == "kosaraju":
        comps = kosaraju_sccs(state_count, edges)
    elif procedure == "closure":
        comps = closure_sccs(state_count, edges)
    elif procedure == "reach_char":
        comps = reach_char_terminal_components(state_count, edges)
    else:
        raise ValueError(f"unknown procedure: {procedure}")
    return _closed_terminal_filter(state_count, edges, comps)


# ---------------------------------------------------------------------------
# Primary C2 measurement definitions
# ---------------------------------------------------------------------------

def terminal_records(
    states: Sequence[Sequence[int]], comps: Sequence[Sequence[int]]
) -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    n_sites = len(states[0]) if states else 0
    for comp in comps:
        comp_states = [states[i] for i in comp]
        core_sites = [j for j in range(n_sites) if all(s[j] == 1 for s in comp_states)]
        union_sites = [j for j in range(n_sites) if any(s[j] == 1 for s in comp_states)]
        active_counts = [sum(s) for s in comp_states]
        records.append(
            {
                "size": len(comp),
                "core_size": len(core_sites),
                "union_size": len(union_sites),
                "min_active": min(active_counts),
                "max_active": max(active_counts),
            }
        )
    return records


def profile_from_components(
    states: Sequence[Sequence[int]],
    comps: Sequence[Sequence[int]],
    initial_active: int,
) -> Dict[str, Any]:
    records = terminal_records(states, comps)
    n_sites = len(states[0]) if states else 0
    max_core = max((r["core_size"] for r in records), default=0)
    max_union = max((r["union_size"] for r in records), default=0)
    max_active = max((r["max_active"] for r in records), default=0)
    min_active = min((r["min_active"] for r in records), default=0)
    persistent = any(r["core_size"] > 0 for r in records)
    generative = any(
        r["core_size"] > 0 and r["max_active"] > initial_active for r in records
    )
    recurrent_activity = any(r["max_active"] > 0 for r in records)
    if not recurrent_activity:
        org_class = "extinct"
    elif not persistent:
        org_class = "active_noncore"
    elif not generative:
        org_class = "persistent_static"
    else:
        org_class = "persistent_generative"
    signature = sorted(
        [r["size"], r["core_size"], r["union_size"], r["min_active"], r["max_active"]]
        for r in records
    )
    return {
        "reachable_state_count": len(states),
        "terminal_scc_count": len(records),
        "max_terminal_state_count": max((r["size"] for r in records), default=0),
        "terminal_total_states": sum(r["size"] for r in records),
        "max_terminal_core_size": max_core,
        "max_terminal_union_support": max_union,
        "min_terminal_active": min_active,
        "max_terminal_active": max_active,
        "persistent_org": bool(persistent),
        "generative": bool(generative),
        "recurrent_activity": bool(recurrent_activity),
        "organization_class": org_class,
        "organization_signature": signature,
        "initial_active": int(initial_active),
        "n_sites": int(n_sites),
    }


def analyze_world(
    world: Dict[str, Any],
    procedure: str = "tarjan",
    initial_active_override: int | None = None,
) -> Tuple[Dict[str, Any], List[Dict[str, Any]], List[List[int]]]:
    states = [tuple(int(v) for v in s) for s in world["states"]]
    edges = [[int(v) for v in row] for row in world["transitions"]]
    initial_index = int(world["initial_index"])
    initial_active = (
        sum(states[initial_index])
        if initial_active_override is None
        else int(initial_active_override)
    )
    comps = terminal_components(len(states), edges, procedure=procedure)
    profile = profile_from_components(states, comps, initial_active)
    records = terminal_records(states, comps)
    return profile, records, comps


def observe_primary(world: Dict[str, Any], procedure: str = "tarjan") -> Dict[str, Any]:
    profile, _, _ = analyze_world(world, procedure=procedure)
    return profile


# ---------------------------------------------------------------------------
# Alternative measurement definitions / features
# ---------------------------------------------------------------------------

def _has_self_loop(edges: Sequence[Sequence[int]], v: int) -> bool:
    return any(int(w) == v for w in edges[v])


def definition_variant_map(
    world: Dict[str, Any],
    profile: Dict[str, Any],
    records: Sequence[Dict[str, Any]],
    comps: Sequence[Sequence[int]],
) -> Dict[str, bool]:
    states = [tuple(int(v) for v in s) for s in world["states"]]
    edges = [[int(v) for v in row] for row in world["transitions"]]
    initial_active = int(profile["initial_active"])
    n_sites = len(states[0])
    core_sizes = [r["core_size"] for r in records]
    union_sizes = [r["union_size"] for r in records]
    sizes = [r["size"] for r in records]
    max_actives = [r["max_active"] for r in records]

    comp_state_lists = [[states[i] for i in comp] for comp in comps]
    majority_core_any = False
    for cs in comp_state_lists:
        m = len(cs)
        if any(2 * sum(1 for s in cs if s[j] == 1) > m for j in range(n_sites)):
            majority_core_any = True
            break
    all_terminal_states = [s for cs in comp_state_lists for s in cs]
    intersection_all_terminal = bool(all_terminal_states) and any(
        all(s[j] == 1 for s in all_terminal_states) for j in range(n_sites)
    )
    reachable_max_active = max((sum(s) for s in states), default=0)
    sccs_all = tarjan_sccs(len(states), edges)
    cyclic_states = set()
    for comp in sccs_all:
        if len(comp) > 1 or any(_has_self_loop(edges, v) for v in comp):
            cyclic_states.update(comp)
    reachable_cycle_active_any = any(sum(states[i]) > 0 for i in cyclic_states)
    terminal_core_classes = sum(1 for c in core_sizes if c > 0)
    return {
        # persistence / recurrence variants
        "persistent_core_any": bool(profile["persistent_org"]),
        "persistent_core_at_least_2": any(c >= 2 for c in core_sizes),
        "persistent_core_at_least_half": any(2 * c >= n_sites for c in core_sizes),
        "persistent_union_support_any": any(u >= 1 for u in union_sizes),
        "persistent_recurrent_activity_any": bool(profile["recurrent_activity"]),
        "persistent_singleton_terminal_active": any(
            sz == 1 and ma > 0 for sz, ma in zip(sizes, max_actives)
        ),
        "persistent_multistate_terminal_active": any(
            sz > 1 and ma > 0 for sz, ma in zip(sizes, max_actives)
        ),
        "persistent_core_singleton_terminal": any(
            sz == 1 and c > 0 for sz, c in zip(sizes, core_sizes)
        ),
        "persistent_core_multistate_terminal": any(
            sz > 1 and c > 0 for sz, c in zip(sizes, core_sizes)
        ),
        "persistent_majority_core_any": majority_core_any,
        "persistent_intersection_all_terminal_core": intersection_all_terminal,
        "persistent_two_core_terminal_classes": terminal_core_classes >= 2,
        "persistent_reachable_cycle_active_any": reachable_cycle_active_any,
        # generativity variants
        "generative_primary": bool(profile["generative"]),
        "generative_union_plus_extension_gt_initial": any(
            u > 0 and ma > initial_active for u, ma in zip(union_sizes, max_actives)
        ),
        "generative_activity_gt_initial": any(ma > initial_active for ma in max_actives),
        "generative_core_gt_initial": any(c > initial_active for c in core_sizes),
        "generative_core_plus_extension_ge_initial_2": any(
            c > 0 and ma >= initial_active + 2 for c, ma in zip(core_sizes, max_actives)
        ),
        "generative_activity_ge_initial_2": any(
            ma >= initial_active + 2 for ma in max_actives
        ),
        "generative_union_plus_extension_ge_initial_2": any(
            u > 0 and ma >= initial_active + 2
            for u, ma in zip(union_sizes, max_actives)
        ),
        "generative_union_support_gt_initial": any(
            u > initial_active for u in union_sizes
        ),
        "generative_reachable_max_gt_initial": reachable_max_active > initial_active,
        "generative_reachable_max_ge_initial_2": reachable_max_active
        >= initial_active + 2,
    }


# ---------------------------------------------------------------------------
# Impoverished observers
# ---------------------------------------------------------------------------

def state_depths(world: Dict[str, Any]) -> Dict[int, int]:
    edges = [[int(v) for v in row] for row in world["transitions"]]
    init = int(world["initial_index"])
    depth = {init: 0}
    q = deque([init])
    while q:
        i = q.popleft()
        d = depth[i]
        for j in edges[i]:
            if j not in depth:
                depth[j] = d + 1
                q.append(j)
    return depth


def truncated_world(world: Dict[str, Any], horizon: int) -> Dict[str, Any]:
    depths = state_depths(world)
    kept = sorted(i for i, d in depths.items() if d <= horizon)
    local = {old: new for new, old in enumerate(kept)}
    states = [list(world["states"][old]) for old in kept]
    transitions: List[List[int]] = []
    for old in kept:
        row = [local[int(dest)] for dest in world["transitions"][old] if int(dest) in local]
        transitions.append(row)
    return {
        "id": world.get("id", ""),
        "site_count": world["site_count"],
        "action_count": world["action_count"],
        "initial_index": local[int(world["initial_index"])],
        "states": states,
        "transitions": transitions,
        "_states_retained": len(kept),
    }


def observe_horizon(world: Dict[str, Any], horizon: int) -> Dict[str, Any]:
    sub = truncated_world(world, horizon)
    profile, _, _ = analyze_world(sub, procedure="tarjan")
    profile["states_retained"] = int(sub["_states_retained"])
    return profile


def action_restricted_world(world: Dict[str, Any], actions: Sequence[int]) -> Dict[str, Any]:
    transitions = [[int(row[a]) for a in actions] for row in world["transitions"]]
    return {
        "id": world.get("id", ""),
        "site_count": world["site_count"],
        "action_count": len(actions),
        "initial_index": int(world["initial_index"]),
        "states": [list(s) for s in world["states"]],
        "transitions": transitions,
    }


def action_union_world(world: Dict[str, Any]) -> Dict[str, Any]:
    transitions = []
    for row in world["transitions"]:
        # retain each destination once; order irrelevant to terminal SCCs
        transitions.append(sorted({int(v) for v in row}))
    return {
        "id": world.get("id", ""),
        "site_count": world["site_count"],
        "action_count": 1,
        "initial_index": int(world["initial_index"]),
        "states": [list(s) for s in world["states"]],
        "transitions": transitions,
    }


def observe_action_union(world: Dict[str, Any]) -> Dict[str, Any]:
    return observe_primary(action_union_world(world), procedure="tarjan")


def observe_single_action(world: Dict[str, Any], action: int) -> Dict[str, Any]:
    return observe_primary(action_restricted_world(world, [action]), procedure="tarjan")


def observe_action_prefix(world: Dict[str, Any], k: int) -> Dict[str, Any]:
    m = int(world["action_count"])
    return observe_primary(
        action_restricted_world(world, list(range(min(k, m)))), procedure="tarjan"
    )


def projected_world(
    world: Dict[str, Any], sites: Sequence[int]
) -> Tuple[Dict[str, Any], bool, int]:
    sites = sorted(int(j) for j in sites)
    states = [tuple(int(v) for v in s) for s in world["states"]]
    transitions = [[int(v) for v in row] for row in world["transitions"]]
    action_count = int(world["action_count"])
    proj_list = sorted({tuple(s[j] for j in sites) for s in states})
    pindex = {p: i for i, p in enumerate(proj_list)}
    state_to_p = [pindex[tuple(s[j] for j in sites)] for s in states]
    edges_sets = [set() for _ in proj_list]
    action_dest = [[set() for _ in range(action_count)] for _ in proj_list]
    for i, row in enumerate(transitions):
        p = state_to_p[i]
        for a, dest in enumerate(row):
            q = state_to_p[dest]
            edges_sets[p].add(q)
            action_dest[p][a].add(q)
    lumpable = all(
        len(action_dest[p][a]) == 1
        for p in range(len(proj_list))
        for a in range(action_count)
    )
    fake = {
        "id": world.get("id", ""),
        "site_count": len(sites),
        "action_count": action_count,
        "initial_index": state_to_p[int(world["initial_index"])],
        "states": [list(p) for p in proj_list],
        "transitions": [sorted(s) for s in edges_sets],
    }
    return fake, bool(lumpable), len(proj_list)


def observe_site_projection(
    world: Dict[str, Any], sites: Sequence[int]
) -> Tuple[Dict[str, Any], bool, int]:
    fake, lumpable, proj_state_count = projected_world(world, sites)
    profile, _, _ = analyze_world(fake, procedure="tarjan")
    profile["projected_state_count"] = proj_state_count
    return profile, lumpable, proj_state_count


def weight_projection(world: Dict[str, Any]) -> Dict[str, Any]:
    states = [tuple(int(v) for v in s) for s in world["states"]]
    transitions = [[int(v) for v in row] for row in world["transitions"]]
    weights = [sum(s) for s in states]
    initial_weight = weights[int(world["initial_index"])]
    wvals = sorted(set(weights))
    widx = {w: i for i, w in enumerate(wvals)}
    edges_sets = [set() for _ in wvals]
    for i, row in enumerate(transitions):
        a = widx[weights[i]]
        for dest in row:
            edges_sets[a].add(widx[weights[dest]])
    edges = [sorted(s) for s in edges_sets]
    comps = terminal_components(len(wvals), edges, procedure="tarjan")
    terminal_weight_components = [
        sorted(wvals[v] for v in comp) for comp in comps
    ]
    terminal_weights = sorted({w for comp in terminal_weight_components for w in comp})
    return {
        "weight_values": wvals,
        "terminal_weight_components": terminal_weight_components,
        "terminal_weights": terminal_weights,
        "initial_weight": initial_weight,
        "weight_recurrent_activity": any(w > 0 for w in terminal_weights),
        "weight_persistent_has_positive": any(w > 0 for w in terminal_weights),
        "weight_persistent_core_all_positive": any(
            comp and all(w > 0 for w in comp) for comp in terminal_weight_components
        ),
        "weight_generative_max_gt_initial": any(
            w > initial_weight for w in terminal_weights
        ),
        "lumped_absorbing_zero": any(w == 0 for w in terminal_weights),
    }


def observe_initial_oblivious(world: Dict[str, Any]) -> Dict[str, Any]:
    """Full table/states but no initial_index; declared default initial_active=0."""
    profile, _, _ = analyze_world(world, procedure="tarjan", initial_active_override=0)
    return profile


def observe_graph_only(world: Dict[str, Any]) -> Dict[str, Any]:
    """Only transition graph structure; no state bits and no initial state."""
    state_count = len(world["states"])
    edges = [[int(v) for v in row] for row in world["transitions"]]
    comps = terminal_components(state_count, edges, procedure="tarjan")
    sizes = [len(c) for c in comps]
    return {
        "reachable_state_count": state_count,
        "terminal_scc_count": len(comps),
        "max_terminal_state_count": max(sizes, default=0),
        "terminal_total_states": sum(sizes),
    }


# ---------------------------------------------------------------------------
# Public surface features (for impoverished descriptor/feature observers)
# ---------------------------------------------------------------------------

def public_features(world: Dict[str, Any]) -> Dict[str, Any]:
    states = [tuple(int(v) for v in s) for s in world["states"]]
    transitions = [[int(v) for v in row] for row in world["transitions"]]
    n = len(states[0])
    m = int(world["action_count"])
    init_idx = int(world["initial_index"])
    init_active = sum(states[init_idx])
    actives = [sum(s) for s in states]
    state_count = len(states)
    changing = 0
    for a in range(m):
        if any(transitions[i][a] != i for i in range(state_count)):
            changing += 1
    total_pairs = state_count * m
    self_loop = sum(
        1 for i in range(state_count) for a in range(m) if transitions[i][a] == i
    )
    all_self_states = sum(
        1 for i in range(state_count)
        if all(transitions[i][a] == i for a in range(m))
    )
    distinct_successors = [len(set(row)) for row in transitions]
    constant_sites = sum(
        1 for j in range(n) if len({s[j] for s in states}) == 1
    )
    return {
        "n_sites": n,
        "action_count": m,
        "initial_active": init_active,
        "reachable_state_count": state_count,
        "max_reachable_active": max(actives) if actives else 0,
        "min_reachable_active": min(actives) if actives else 0,
        "reachable_fraction": Fraction(state_count, 2 ** n),
        "initial_active_fraction": Fraction(init_active, n),
        "max_active_fraction": Fraction(max(actives) if actives else 0, n),
        "n_state_changing_actions": changing,
        "total_distinct_successor_counts": sum(distinct_successors),
        "mean_distinct_successors": Fraction(sum(distinct_successors), state_count),
        "n_self_loop_transitions": self_loop,
        "fraction_self_loop": Fraction(self_loop, total_pairs) if total_pairs else Fraction(0),
        "n_states_all_actions_self_loop": all_self_states,
        "n_distinct_active_counts": len(set(actives)),
        "n_constant_sites": constant_sites,
        "constant_site_fraction": Fraction(constant_sites, n),
    }


def descriptor_key(world: Dict[str, Any]) -> Tuple[int, ...]:
    """C2 public descriptor key (five generic fields)."""
    states = [tuple(int(v) for v in s) for s in world["states"]]
    transitions = [[int(v) for v in row] for row in world["transitions"]]
    m = len(states)
    active = [sum(s) for s in states]
    changing = sum(
        1 for a in range(int(world["action_count"]))
        if any(transitions[i][a] != i for i in range(m))
    )
    return (
        len(states[0]),
        sum(states[int(world["initial_index"])]),
        m,
        max(active) if active else 0,
        changing,
    )


# ---------------------------------------------------------------------------
# Bundle of all pure public-only observer variants for one world
# ---------------------------------------------------------------------------

def observe_world_variants(world: Dict[str, Any]) -> Dict[str, Any]:
    primary, records, comps = analyze_world(world, procedure="tarjan")
    out: Dict[str, Any] = {
        "id": world.get("id", ""),
        "primary": primary,
        "procedures": {
            p: observe_primary(world, procedure=p) for p in EXACT_PROCEDURES
        },
        "definitions": definition_variant_map(world, primary, records, comps),
    }
    # horizon observer set: all depths 0..max_depth (at most 10 observed)
    max_depth = max(state_depths(world).values()) if world["states"] else 0
    horizons = sorted(set(list(range(0, 7)) + [max_depth]))
    out["horizons"] = {
        str(h): observe_horizon(world, h) for h in horizons
    }
    # action observers
    m = int(world["action_count"])
    out["action_union"] = observe_action_union(world)
    out["action_prefix"] = {
        str(k): observe_action_prefix(world, k) for k in range(1, min(3, m) + 1)
    }
    # single-action summary only (keeps output compact)
    single_matches = {"persistent_org": 0, "generative": 0, "organization_class": 0}
    single_profiles: List[Dict[str, Any]] = []
    for a in range(m):
        prof = observe_single_action(world, a)
        single_profiles.append(prof)
        for field in single_matches:
            if prof[field] == primary[field]:
                single_matches[field] += 1
    out["single_action_summary"] = {
        "action_count": m,
        "matching_counts": single_matches,
        "any_matching": {
            field: single_matches[field] > 0 for field in single_matches
        },
        "class_values": [p["organization_class"] for p in single_profiles],
    }
    # site projection observers
    n = int(world["site_count"])
    site_keys = sorted(set([1, 2, 4, n]))
    site_out: Dict[str, Any] = {}
    for k in site_keys:
        if k > n:
            continue
        prof, lumpable, pcount = observe_site_projection(world, list(range(k)))
        site_out[str(k)] = {
            "profile": prof,
            "strongly_lumpable_actionwise": lumpable,
            "projected_state_count": pcount,
        }
    # all size-2 site subsets: range of match outcomes
    import itertools
    subset_rows = []
    for sites in itertools.combinations(range(n), 2):
        prof, lumpable, _ = observe_site_projection(world, list(sites))
        subset_rows.append(
            {
                "sites": list(sites),
                "persistent_match": prof["persistent_org"] == primary["persistent_org"],
                "generative_match": prof["generative"] == primary["generative"],
                "class_match": prof["organization_class"] == primary["organization_class"],
                "lumpable": lumpable,
            }
        )
    out["site_projection_all_pairs"] = {
        "subset_count": len(subset_rows),
        "any_persistent_match": any(r["persistent_match"] for r in subset_rows),
        "any_generative_match": any(r["generative_match"] for r in subset_rows),
        "any_class_match": any(r["class_match"] for r in subset_rows),
        "any_lumpable": any(r["lumpable"] for r in subset_rows),
        "all_class_match": all(r["class_match"] for r in subset_rows),
    }
    out["site_prefix"] = site_out
    out["weight"] = weight_projection(world)
    out["initial_oblivious"] = observe_initial_oblivious(world)
    out["graph_only"] = observe_graph_only(world)
    out["features"] = {k: str(v) if isinstance(v, Fraction) else v
                        for k, v in public_features(world).items()}
    out["descriptor_key"] = list(descriptor_key(world))
    return out


def pure_observer_bundle(worlds: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """All pure public-only observer predictions for a list of public worlds."""
    return {
        "world_count": len(worlds),
        "worlds": [observe_world_variants(w) for w in worlds],
    }


def hash_predictions(predictions: Dict[str, Any]) -> str:
    import hashlib
    import json
    payload = json.dumps(predictions, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()
