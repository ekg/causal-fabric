"""Exact finite core for Round-2 Program G4: causal realization complexity.

All objects are finite and exact.  No floating point, randomness, wall clock,
global clock, supplied metric/topology or physical lift is used as a primitive.
The local-event model is the inherited Stage-1 model (read-only import):
one-site-write deterministic events, finite action words as interventions,
observation traces as behavior, and exact finite product bisimulation.

G4 objects:
  * behavior B(W,s0) at a declared interface (read_sites, actions);
  * residual index n_B (number of behaviorally distinguishable reachable states);
  * realization cost of an interface action = number of primitive one-site-write
    events in its protocol expansion;
  * causal realization complexity of a behavior relative to a declared
    realization class C = (one-site-write, read/fan-in bound, rule vocabulary,
    optional interaction graph): vector of minimal action realization costs;
  * structural lower bounds (state residual, one-site-write activation,
    dependency fan-in, locality radius) and exact tight witnesses;
  * code/erasure capability witnesses and scalar-proxy refutations.

No novelty is claimed for classical minimal-automaton, causal-state, coding or
local-distributed-computing facts; G4 provides exact finite operational
comparisons and class-relative lower bounds.
"""
from __future__ import annotations

import sys
from collections import deque
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
from typing import Any, Dict, FrozenSet, Iterable, List, Optional, Sequence, Tuple

_REPO = Path(__file__).resolve().parents[4]
if str(_REPO) not in sys.path:
    sys.path.insert(0, str(_REPO))

from experiments.necessary_fabric.stage1.core import (  # read-only reuse
    Event,
    World,
    apply_action,
    interface_bisimulation,
    observation_projection,
    realization_cost,
    run_actions,
)


# ---------------------------------------------------------------------------
# small rule constructors
# ---------------------------------------------------------------------------

def _const(v: Any):
    return lambda reads, old: v


def _copy(reads: Tuple[Any, ...], old: Any) -> Any:
    return reads[0]


def _toggle(reads: Tuple[Any, ...], old: Any) -> Any:
    return 1 - old


def _xor_reads(reads: Tuple[Any, ...], old: Any) -> Any:
    v = 0
    for x in reads:
        v ^= x
    return v


def _xor_reads_old(reads: Tuple[Any, ...], old: Any) -> Any:
    v = old
    for x in reads:
        v ^= x
    return v


# ---------------------------------------------------------------------------
# exact finite behavior: reachable states, residual index, mapped bisimulation
# ---------------------------------------------------------------------------

def reachable_state_list(
    world: World,
    read_sites: Sequence[int],
    actions: Sequence[str],
    start: Optional[Tuple[Any, ...]] = None,
) -> List[Tuple[Any, ...]]:
    """All states reachable from start by interface actions (finite BFS)."""
    s0 = world.initial if start is None else start
    seen = {s0}
    q = deque([s0])
    av = world.actions()
    while q:
        s = q.popleft()
        for a in actions:
            nxt = apply_action(world, s, a) if a in av else None
            if nxt is not None and nxt not in seen:
                seen.add(nxt)
                q.append(nxt)
    return sorted(seen)


def residual_index(
    world: World,
    read_sites: Sequence[int],
    actions: Sequence[str],
    start: Optional[Tuple[Any, ...]] = None,
) -> Dict[str, Any]:
    """Exact Myhill-Nerode/causal-state residual index of a finite interface.

    Two reachable states are equivalent iff every finite action word yields the
    same observation trace (including enabledness).  Computed by finite Moore
    partition refinement; exact and independent of any probability.
    """
    states = reachable_state_list(world, read_sites, actions, start)
    av = world.actions()
    obs = {s: observation_projection(s, read_sites) for s in states}
    # initial partition by immediate observation
    groups: Dict[Tuple[Any, ...], List[Tuple[Any, ...]]] = {}
    for s in states:
        groups.setdefault(obs[s], []).append(s)
    blocks = [sorted(v) for v in groups.values()]
    block_of = {s: i for i, b in enumerate(blocks) for s in b}
    while True:
        sigs: Dict[Tuple[Any, ...], List[Tuple[Any, ...]]] = {}
        for s in states:
            succ = []
            for a in actions:
                nxt = apply_action(world, s, a) if a in av else None
                succ.append(None if nxt is None else block_of[nxt])
            sig = (obs[s], tuple(succ))
            sigs.setdefault(sig, []).append(s)
        new_blocks = [sorted(v) for v in sigs.values()]
        if len(new_blocks) == len(blocks):
            blocks = new_blocks
            break
        blocks = new_blocks
        block_of = {s: i for i, b in enumerate(blocks) for s in b}
    block_of = {s: i for i, b in enumerate(blocks) for s in b}
    return {
        "n_reachable": len(states),
        "residual_index": len(blocks),
        "block_sizes": sorted(len(b) for b in blocks),
        "block_of": {str(s): block_of[s] for s in states},
    }


def mapped_interface_bisimulation(
    w1: World,
    s1: Tuple[Any, ...],
    read_sites_1: Sequence[int],
    w2: World,
    s2: Tuple[Any, ...],
    read_sites_2: Sequence[int],
    actions: Sequence[str],
) -> Dict[str, Any]:
    """Exact product BFS equivalence with possibly different read-site indices.

    Returns equivalent flag, reachable relation size and a shortest separating
    word when not equivalent.  This is the same all-finite-words semantics as
    Stage-1 interface_bisimulation, generalized for relabeled interfaces.
    """
    acts = tuple(sorted(set(actions)))
    a1 = w1.actions()
    a2 = w2.actions()
    q = deque([(s1, s2, ())])
    seen = {(s1, s2)}
    witness = None
    while q and witness is None:
        x1, x2, word = q.popleft()
        if observation_projection(x1, read_sites_1) != observation_projection(x2, read_sites_2):
            witness = word
            break
        for a in acts:
            n1 = apply_action(w1, x1, a) if a in a1 else None
            n2 = apply_action(w2, x2, a) if a in a2 else None
            if (n1 is None) != (n2 is None):
                witness = word + (a,)
                break
            if n1 is not None and n2 is not None and (n1, n2) not in seen:
                seen.add((n1, n2))
                q.append((n1, n2, word + (a,)))
    return {
        "equivalent": witness is None,
        "relation_size": len(seen),
        "witness_word": None if witness is None else list(witness),
    }


def export_transition_system(
    world: World,
    read_sites: Sequence[int],
    actions: Sequence[str],
) -> Dict[str, Any]:
    """Serialize the exact reachable interface transition system (for verifier)."""
    states = reachable_state_list(world, read_sites, actions)
    idx = {s: i for i, s in enumerate(states)}
    av = world.actions()
    trans = []
    for s in states:
        row = {}
        for a in actions:
            nxt = apply_action(world, s, a) if a in av else None
            row[a] = None if nxt is None else idx[nxt]
        trans.append(row)
    return {
        "states": [list(s) for s in states],
        "initial_index": idx[world.initial],
        "observations": [list(observation_projection(s, read_sites)) for s in states],
        "actions": list(actions),
        "transitions": trans,
    }


def residual_index_from_table(table: Dict[str, Any]) -> int:
    """Independent residual-index computation from a serialized transition table."""
    states = table["states"]
    trans = table["transitions"]
    actions = table["actions"]
    obs = [tuple(o) for o in table["observations"]]
    n = len(states)
    block = {}
    groups: Dict[Tuple[Any, ...], List[int]] = {}
    for i in range(n):
        groups.setdefault(obs[i], []).append(i)
    blocks = [sorted(v) for v in groups.values()]
    for i, b in enumerate(blocks):
        for s in b:
            block[s] = i
    while True:
        sigs: Dict[Tuple[Any, ...], List[int]] = {}
        for i in range(n):
            succ = tuple(
                None if trans[i][a] is None else block[trans[i][a]] for a in actions
            )
            sigs.setdefault((obs[i], succ), []).append(i)
        new_blocks = [sorted(v) for v in sigs.values()]
        if len(new_blocks) == len(blocks):
            return len(new_blocks)
        blocks = new_blocks
        block = {s: j for j, b in enumerate(blocks) for s in b}


def table_bisimulation(table1: Dict[str, Any], table2: Dict[str, Any]) -> Dict[str, Any]:
    """Exact product bisimulation on two serialized deterministic transition tables."""
    states1, states2 = table1["states"], table2["states"]
    obs1 = [tuple(o) for o in table1["observations"]]
    obs2 = [tuple(o) for o in table2["observations"]]
    actions = sorted(set(table1["actions"]) | set(table2["actions"]))
    a1 = set(table1["actions"])
    a2 = set(table2["actions"])
    t1, t2 = table1["transitions"], table2["transitions"]
    i1, i2 = table1["initial_index"], table2["initial_index"]
    q = deque([(i1, i2, ())])
    seen = {(i1, i2)}
    witness = None
    while q and witness is None:
        x1, x2, word = q.popleft()
        if obs1[x1] != obs2[x2]:
            witness = word
            break
        for a in actions:
            y1 = t1[x1].get(a) if a in a1 else None
            y2 = t2[x2].get(a) if a in a2 else None
            if (y1 is None) != (y2 is None):
                witness = word + (a,)
                break
            if y1 is not None and y2 is not None and (y1, y2) not in seen:
                seen.add((y1, y2))
                q.append((y1, y2, word + (a,)))
    return {"equivalent": witness is None, "relation_size": len(seen),
            "witness_word": None if witness is None else list(witness)}


# ---------------------------------------------------------------------------
# relay/direct realization family (same behavior, different event depth)
# ---------------------------------------------------------------------------

def direct_world(k: int) -> World:
    """Observable source=0, output=1, k inert hidden sites 2..k+1."""
    n = k + 2
    initial = tuple([1, 0] + [0] * k)
    events = {
        "copy_out": Event("copy_out", (0,), 1, _copy),
        "reset_out": Event("reset_out", (), 1, _const(0)),
        "toggle_src": Event("toggle_src", (), 0, _toggle),
    }
    protocols = {
        "pulse": ("copy_out",),
        "reset": ("reset_out",),
        "toggle": ("toggle_src",),
    }
    return World(n=n, initial=initial, events=events, protocols=protocols,
                 description=f"direct realization with {k} inert hidden sites")


def relay_world(k: int) -> World:
    """Observable source=0, output=1, k relay sites 2..k+1; pulse length k+1."""
    if k == 0:
        return direct_world(0)
    n = k + 2
    initial = tuple([1, 0] + [0] * k)
    events: Dict[str, Event] = {}
    chain: List[str] = []
    # 0 -> 2 -> 3 -> ... -> k+1 -> 1
    nxt = 2
    events["copy_0_2"] = Event("copy_0_2", (0,), nxt, _copy)
    chain.append("copy_0_2")
    prev = nxt
    for site in range(3, k + 2):
        name = f"copy_{prev}_{site}"
        events[name] = Event(name, (prev,), site, _copy)
        chain.append(name)
        prev = site
    events["copy_relay_out"] = Event("copy_relay_out", (prev,), 1, _copy)
    chain.append("copy_relay_out")
    events["reset_out"] = Event("reset_out", (), 1, _const(0))
    events["toggle_src"] = Event("toggle_src", (), 0, _toggle)
    protocols = {
        "pulse": tuple(chain),
        "reset": ("reset_out",),
        "toggle": ("toggle_src",),
    }
    return World(n=n, initial=initial, events=events, protocols=protocols,
                 description=f"{k}-relay realization; pulse is {len(chain)} local events")


RELAY_ACTIONS = ("pulse", "reset", "toggle")
RELAY_READ_SITES = (0, 1)


def relay_family_record(k: int) -> Dict[str, Any]:
    d = direct_world(k)
    r = relay_world(k)
    bis = interface_bisimulation(d, d.initial, r, r.initial,
                                 read_sites=RELAY_READ_SITES, actions=RELAY_ACTIONS)
    rd = residual_index(d, RELAY_READ_SITES, RELAY_ACTIONS)
    rr = residual_index(r, RELAY_READ_SITES, RELAY_ACTIONS)
    costs_d = {a: int(realization_cost(d, (a,))) for a in RELAY_ACTIONS}
    costs_r = {a: int(realization_cost(r, (a,))) for a in RELAY_ACTIONS}
    one_step_d = [costs_d[a] for a in RELAY_ACTIONS if apply_action(d, d.initial, a) is not None]
    one_step_r = [costs_r[a] for a in RELAY_ACTIONS if apply_action(r, r.initial, a) is not None]
    return {
        "k": k,
        "n_sites": k + 2,
        "direct_pulse_cost": costs_d["pulse"],
        "relay_pulse_cost": costs_r["pulse"],
        "direct_action_costs": costs_d,
        "relay_action_costs": costs_r,
        "min_enabled_one_step_cost_direct": min(one_step_d) if one_step_d else None,
        "min_enabled_one_step_cost_relay": min(one_step_r) if one_step_r else None,
        "equivalent_all_words": bis.equivalent,
        "relation_size": bis.relation_size,
        "direct_n_reachable": rd["n_reachable"],
        "relay_n_reachable": rr["n_reachable"],
        "direct_residual_index": rd["residual_index"],
        "relay_residual_index": rr["residual_index"],
        "direct_transition_system": export_transition_system(d, RELAY_READ_SITES, RELAY_ACTIONS),
        "relay_transition_system": export_transition_system(r, RELAY_READ_SITES, RELAY_ACTIONS),
    }


# ---------------------------------------------------------------------------
# hidden-state padding and site-relabeling witnesses
# ---------------------------------------------------------------------------

def padding_world(active_hidden: bool) -> World:
    n = 3
    initial = (1, 0, 0)
    flip_rule = _toggle if active_hidden else _const(0)
    events = {
        "copy_out": Event("copy_out", (0,), 2, _copy),
        "reset_out": Event("reset_out", (), 2, _const(0)),
        "toggle_src": Event("toggle_src", (), 0, _toggle),
        "flip_hidden": Event("flip_hidden", (), 1, flip_rule),
    }
    protocols = {
        "pulse": ("copy_out",),
        "reset": ("reset_out",),
        "toggle": ("toggle_src",),
        "flip_h": ("flip_hidden",),
    }
    return World(n=n, initial=initial, events=events, protocols=protocols,
                 description=("hidden bit toggled (unobserved)" if active_hidden else
                              "hidden bit inert (no-op flip)"))


PADDING_ACTIONS = ("pulse", "reset", "toggle", "flip_h")
PADDING_READ_SITES = (0, 2)


def padding_record() -> Dict[str, Any]:
    w0 = padding_world(False)
    w1 = padding_world(True)
    bis = interface_bisimulation(w0, w0.initial, w1, w1.initial,
                                 read_sites=PADDING_READ_SITES, actions=PADDING_ACTIONS)
    r0 = residual_index(w0, PADDING_READ_SITES, PADDING_ACTIONS)
    r1 = residual_index(w1, PADDING_READ_SITES, PADDING_ACTIONS)
    return {
        "equivalent_all_words": bis.equivalent,
        "relation_size": bis.relation_size,
        "inert_reachable_states": r0["n_reachable"],
        "toggled_reachable_states": r1["n_reachable"],
        "inert_residual_index": r0["residual_index"],
        "toggled_residual_index": r1["residual_index"],
        "pulse_cost_inert": int(realization_cost(w0, ("pulse",))),
        "pulse_cost_toggled": int(realization_cost(w1, ("pulse",))),
        "inert_transition_system": export_transition_system(w0, PADDING_READ_SITES, PADDING_ACTIONS),
        "toggled_transition_system": export_transition_system(w1, PADDING_READ_SITES, PADDING_ACTIONS),
    }


def relabel_world(world: World, old_to_new: Sequence[int]) -> World:
    """Bijective site relabeling: old site i becomes new site old_to_new[i]."""
    n = len(old_to_new)
    assert sorted(old_to_new) == list(range(n))
    new_initial = [None] * n
    for i, v in enumerate(world.initial):
        new_initial[old_to_new[i]] = v
    new_events = {}
    for name, ev in world.events.items():
        new_events[name] = Event(
            name,
            tuple(old_to_new[r] for r in ev.reads),
            old_to_new[ev.write],
            ev.rule,
            cost=ev.cost,
            description=ev.description,
        )
    return World(n=n, initial=tuple(new_initial), events=new_events,
                 protocols=dict(world.protocols), description=world.description + " [relabeled]")


def relabel_record() -> Dict[str, Any]:
    w = direct_world(0)
    p = [1, 0]  # swap source and output site indices
    wr = relabel_world(w, p)
    mapped_read = tuple(p[i] for i in (0, 1))
    bis = mapped_interface_bisimulation(
        w, w.initial, (0, 1), wr, wr.initial, mapped_read, RELAY_ACTIONS
    )
    r0 = residual_index(w, (0, 1), RELAY_ACTIONS)
    r1 = residual_index(wr, mapped_read, RELAY_ACTIONS)
    return {
        "permutation_old_to_new": p,
        "mapped_read_sites": list(mapped_read),
        "equivalent_all_words": bis["equivalent"],
        "relation_size": bis["relation_size"],
        "original_residual_index": r0["residual_index"],
        "relabeled_residual_index": r1["residual_index"],
        "original_pulse_cost": int(realization_cost(w, ("pulse",))),
        "relabeled_pulse_cost": int(realization_cost(wr, ("pulse",))),
    }


# ---------------------------------------------------------------------------
# structural lower-bound witnesses
# ---------------------------------------------------------------------------

def activation_world(k: int) -> World:
    n = k
    initial = tuple(0 for _ in range(k))
    events = {f"set_{i}": Event(f"set_{i}", (), i, _const(1)) for i in range(k)}
    protocols = {"activate": tuple(f"set_{i}" for i in range(k))}
    return World(n=n, initial=initial, events=events, protocols=protocols,
                 description=f"activate all {k} observable sites from 0 to 1")


def activation_records(k_values: Sequence[int] = (2, 3, 4)) -> List[Dict[str, Any]]:
    out = []
    for k in k_values:
        w = activation_world(k)
        read = tuple(range(k))
        cost = len(w.protocols["activate"])
        out.append({
            "k": k,
            "constructed_events": cost,
            "lower_bound": k,
            "tight": cost == k,
            "protocol": list(w.protocols["activate"]),
            "final_observation": list(apply_action(w, w.initial, "activate")),
            "initial_observation": list(observation_projection(w.initial, read)),
        })
    return out


def dependency_lower_bound(d: int, r: int) -> int:
    """ceil((d-1)/(r-1)) for d>=2, r>=2."""
    assert d >= 2 and r >= 2
    return (d - 1 + (r - 2)) // (r - 1)


def xor_parity_world(d: int, r: int) -> World:
    """Explicit parity realization with event dependency fan-in at most r."""
    assert d >= 2 and r >= 2
    n = d + 1
    out_site = d
    events: Dict[str, Event] = {}
    steps: List[str] = []
    if d <= r:
        chunks = [list(range(d))]
    else:
        chunks = [list(range(r))]
        rest = list(range(r, d))
        for i in range(0, len(rest), r - 1):
            chunks.append(rest[i:i + r - 1])
    for idx, chunk in enumerate(chunks):
        name = f"xor_step_{idx}"
        if idx == 0:
            events[name] = Event(name, tuple(chunk), out_site, _xor_reads)
        else:
            events[name] = Event(name, tuple(chunk), out_site, _xor_reads_old)
        steps.append(name)
    initial = tuple([0] * d + [0])
    return World(n=n, initial=initial, events=events,
                 protocols={"compute": tuple(steps)},
                 description=f"parity of d={d} inputs with dependency fan-in <= {r}")


def xor_records(d_values: Sequence[int] = (2, 3, 4, 5, 6),
                r_values: Sequence[int] = (2, 3)) -> List[Dict[str, Any]]:
    out = []
    for r in r_values:
        for d in d_values:
            w = xor_parity_world(d, r)
            steps = w.protocols["compute"]
            ok = True
            for x in product((0, 1), repeat=d):
                st = tuple(list(x) + [0])
                fin = run_actions(w, st, ["compute"])
                if fin is None or fin[d] != (sum(x) % 2) or tuple(fin[:d]) != x:
                    ok = False
                    break
            fan_in = [
                len(w.events[s].reads) + (0 if i == 0 else 1)
                for i, s in enumerate(steps)
            ]
            assert all(v <= r for v in fan_in)
            out.append({
                "d": d,
                "r": r,
                "constructed_events": len(steps),
                "lower_bound": dependency_lower_bound(d, r),
                "tight": len(steps) == dependency_lower_bound(d, r),
                "all_inputs_verified": ok,
                "n_inputs_checked": 2 ** d,
                "event_rules_fan_in": fan_in,
                "protocol": list(steps),
            })
    return out


def graph_bfs_distances(n: int, edges: Sequence[Tuple[int, int]], source: int) -> List[int]:
    adj: Dict[int, List[int]] = {i: [] for i in range(n)}
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    dist = [-1] * n
    dist[source] = 0
    q = deque([source])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if dist[v] == -1:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def graph_diameter_and_degree(n: int, edges: Sequence[Tuple[int, int]]) -> Dict[str, Any]:
    deg = [0] * n
    for u, v in edges:
        deg[u] += 1
        deg[v] += 1
    diam = 0
    for s in range(n):
        ds = graph_bfs_distances(n, edges, s)
        diam = max(diam, max(ds))
    return {"diameter": diam, "max_degree": max(deg), "degree_sequence": sorted(deg, reverse=True)}


def copy_graph_world(n: int, edges: Sequence[Tuple[int, int]], source: int,
                     target: int, q_hop: int = 1) -> World:
    """Copy source bit to target with events reading only sites within q_hop."""
    dist = graph_bfs_distances(n, edges, source)
    assert dist[target] >= 0
    # simple shortest path by BFS parent
    adj: Dict[int, List[int]] = {i: [] for i in range(n)}
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    parent = {source: None}
    dq = deque([source])
    while dq:
        u = dq.popleft()
        if u == target:
            break
        for v in adj[u]:
            if v not in parent:
                parent[v] = u
                dq.append(v)
    path = []
    cur: Optional[int] = target
    while cur is not None:
        path.append(cur)
        cur = parent[cur]
    path.reverse()
    events: Dict[str, Event] = {}
    chain: List[str] = []
    i = 0
    L = len(path) - 1
    while i < L:
        j = min(i + q_hop, L)
        name = f"hop_{path[i]}_{path[j]}"
        events[name] = Event(name, (path[i],), path[j], _copy)
        chain.append(name)
        i = j
    events["reset_target"] = Event("reset_target", (), target, _const(0))
    events["toggle_source"] = Event("toggle_source", (), source, _toggle)
    initial = tuple(1 if s == source else 0 for s in range(n))
    protocols = {
        "send": tuple(chain),
        "reset": ("reset_target",),
        "toggle": ("toggle_source",),
    }
    return World(n=n, initial=initial, events=events, protocols=protocols,
                 description=f"copy on graph n={n}, source={source}, target={target}, q={q_hop}")


COPY_ACTIONS = ("send", "reset", "toggle")
COPY_READ_SITES = (0, 3)


def locality_records() -> List[Dict[str, Any]]:
    n = 4
    cases = [
        ("path4", [(0, 1), (1, 2), (2, 3)], 3, 1),
        ("star_leaf_leaf", [(2, 0), (2, 1), (2, 3)], 3, 1),
        ("star_hub_leaf", [(0, 1), (0, 2), (0, 3)], 3, 1),
        ("complete4", [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)], 3, 1),
        ("path4_q2", [(0, 1), (1, 2), (2, 3)], 3, 2),
        ("star_leaf_leaf_q2", [(2, 0), (2, 1), (2, 3)], 3, 2),
    ]
    records = []
    worlds = []
    for name, edges, target, q_hop in cases:
        w = copy_graph_world(n, edges, 0, target, q_hop)
        dist = graph_bfs_distances(n, edges, 0)[target]
        lower = (dist + q_hop - 1) // q_hop
        tb = export_transition_system(w, COPY_READ_SITES, COPY_ACTIONS)
        records.append({
            "name": name,
            "edges": [list(e) for e in edges],
            "source": 0,
            "target": target,
            "distance": dist,
            "q_hop": q_hop,
            "lower_bound": lower,
            "constructed_send_cost": len(w.protocols["send"]),
            "tight": len(w.protocols["send"]) == lower,
            "topology": graph_diameter_and_degree(n, edges),
            "transition_system": tb,
        })
        worlds.append((name, tb))
    # cross-realization behavior equivalence on the common interface
    eq = {}
    first = worlds[0]
    for name, tb in worlds[1:]:
        bis = table_bisimulation(first[1], tb)
        eq[f"{first[0]}__vs__{name}"] = {
            "equivalent": bis["equivalent"],
            "relation_size": bis["relation_size"],
            "witness_word": bis["witness_word"],
        }
    return records, eq


# ---------------------------------------------------------------------------
# code / erasure capability witnesses
# ---------------------------------------------------------------------------

def hamming_distance(x: Sequence[int], y: Sequence[int]) -> int:
    return sum(1 for a, b in zip(x, y) if a != b)


def min_distance(C: Iterable[Tuple[int, ...]]) -> int:
    C = sorted(set(C))
    if len(C) < 2:
        return 0
    return min(hamming_distance(x, y) for x, y in combinations(C, 2))


def code_distance(C: Iterable[Tuple[int, ...]]) -> int:
    return min_distance(C)


def difference_supports(C: Iterable[Tuple[int, ...]]) -> FrozenSet[int]:
    C = sorted(set(C))
    out = set()
    for x, y in combinations(C, 2):
        mask = 0
        for i, (a, b) in enumerate(zip(x, y)):
            if a != b:
                mask |= 1 << i
        out.add(mask)
    return frozenset(out)


def decodable_erasure_subsets(C: Iterable[Tuple[int, ...]], n: int) -> List[int]:
    """Erasure masks E whose complement projection is injective on C."""
    deltas = difference_supports(C)
    return [E for E in range(1 << n) if all((D & E) != D for D in deltas)]


def survival_probability(C: Iterable[Tuple[int, ...]], n: int, p: Fraction) -> Fraction:
    p = Fraction(p)
    q = 1 - p
    total = Fraction(0)
    for E in decodable_erasure_subsets(C, n):
        k = bin(E).count("1")
        total += (p ** k) * (q ** (n - k))
    return total


def erasure_tolerance(C: Iterable[Tuple[int, ...]], n: int) -> int:
    bad = difference_supports(C)
    if not bad:
        return n
    return min(bin(D).count("1") for D in bad) - 1


def damage_components(C: Iterable[Tuple[int, ...]], k: int) -> int:
    verts = sorted(set(C))
    m = len(verts)
    parent = list(range(m))

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for i in range(m):
        for j in range(i + 1, m):
            d = hamming_distance(verts[i], verts[j])
            if 1 <= d <= k:
                union(i, j)
    return len({find(i) for i in range(m)})


def known_single_site_capacity(C: Iterable[Tuple[int, ...]]) -> int:
    return damage_components(C, 1)


def unknown_single_site_overwrite_capacity(C: Iterable[Tuple[int, ...]]) -> int:
    return damage_components(C, 2)


def box_size(C: Iterable[Tuple[int, ...]]) -> int:
    C = list(C)
    if not C:
        return 0
    n = len(C[0])
    total = 1
    for i in range(n):
        total *= len({t[i] for t in C})
    return total


def projection_loss(C: Iterable[Tuple[int, ...]]) -> int:
    C = frozenset(C)
    return box_size(C) - len(C)


def rank_q(matrix: Sequence[Sequence[object]]) -> int:
    if not matrix or not matrix[0]:
        return 0
    A = [[Fraction(x) for x in row] for row in matrix]
    m, n = len(A), len(A[0])
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, m):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = A[r][c]
        A[r] = [x / inv for x in A[r]]
        for i in range(m):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [a - f * b for a, b in zip(A[i], A[r])]
        r += 1
        if r == m:
            break
    return r


def flatten_rank(C: Iterable[Tuple[int, ...]], n: int, S: Sequence[int]) -> int:
    C = frozenset(C)
    S = tuple(sorted(S))
    Sc = tuple(i for i in range(n) if i not in S)
    rows = sorted({tuple(c[i] for i in S) for c in C})
    cols = sorted({tuple(c[i] for i in Sc) for c in C})
    ri = {a: i for i, a in enumerate(rows)}
    ci = {b: j for j, b in enumerate(cols)}
    M = [[0] * len(cols) for _ in rows]
    for c in C:
        M[ri[tuple(c[i] for i in S)]][ci[tuple(c[i] for i in Sc)]] = 1
    return rank_q(M)


def all_cut_ranks(C: Iterable[Tuple[int, ...]], n: int) -> Dict[str, int]:
    C = frozenset(C)
    out = {}
    for r in range(1, n):
        for S in combinations(range(n), r):
            Sc = tuple(i for i in range(n) if i not in S)
            if S < Sc:
                key = "".join(map(str, S)) + "|" + "".join(map(str, Sc))
                out[key] = flatten_rank(C, n, S)
    return out


def mps_bond_profile(C: Iterable[Tuple[int, ...]], n: int) -> List[int]:
    C = frozenset(C)
    return [flatten_rank(C, n, tuple(range(m))) for m in range(1, n)]


# --- exact repair-event BFS: general Boolean fan-in <=2 and GF(2)-linear ---

def _truth_masks(C: Iterable[Tuple[int, ...]], n: int) -> Tuple[List[int], int]:
    C = sorted(set(C))
    masks = []
    for j in range(n):
        mask = 0
        for idx, c in enumerate(C):
            if c[j]:
                mask |= 1 << idx
        masks.append(mask)
    return masks, (1 << len(C)) - 1


def _binary_function_masks(u: int, v: int, full: int, m: int) -> set:
    """All 16 Boolean functions of (u,v) applied to m codeword truth tables."""
    out = set()
    for f in range(16):
        res = 0
        for idx in range(m):
            a = (u >> idx) & 1
            b = (v >> idx) & 1
            if (f >> (a | (b << 1))) & 1:
                res |= 1 << idx
        out.add(res)
    return out


def _new_masks_from_sources(vals: Sequence[int], full: int, m: int) -> set:
    """All Boolean functions of at most 2 sources (constants included)."""
    out = {0, full}
    for v in vals:
        out.update({v, full ^ v})
    for i in range(len(vals)):
        for j in range(i + 1, len(vals)):
            out.update(_binary_function_masks(vals[i], vals[j], full, m))
    return out


def repair_events_general_r2(C: Iterable[Tuple[int, ...]], n: int, erased: int,
                             max_events: int = 4) -> Optional[int]:
    """Exact minimum events to compute x_erased from survivors.

    Declared event class: one-site-write deterministic events whose new value
    may depend on at most 2 currently defined site values (any Boolean rule,
    constants allowed).  Sites start holding their coordinate truth tables
    across C except the erased site, which is undefined.  BFS over tuples of
    truth-table masks (exact for finite C).
    """
    C = sorted(set(C))
    masks, full = _truth_masks(C, n)
    m = len(C)
    target = masks[erased]
    init = tuple(-1 if j == erased else masks[j] for j in range(n))
    if init[erased] == target:
        return 0
    dq = deque([(init, 0)])
    seen = {init}
    while dq:
        state, depth = dq.popleft()
        if depth >= max_events:
            continue
        defined = [j for j, v in enumerate(state) if v != -1]
        # all source subsets of size 0,1,2 (source values)
        source_options = []
        source_options.append(())  # constants
        for j in defined:
            source_options.append((state[j],))
        for i in range(len(defined)):
            for j in range(i + 1, len(defined)):
                source_options.append((state[defined[i]], state[defined[j]]))
        possible = set()
        for vals in source_options:
            possible.update(_new_masks_from_sources(vals, full, m))
        for w in range(n):
            for mask in possible:
                if state[w] == mask:
                    continue
                ns = list(state)
                ns[w] = mask
                nst = tuple(ns)
                if nst[erased] == target:
                    return depth + 1
                if nst not in seen:
                    seen.add(nst)
                    dq.append((nst, depth + 1))
    return None


def repair_events_linear_r2(C: Iterable[Tuple[int, ...]], n: int, erased: int,
                            max_events: int = 4) -> Optional[int]:
    """Exact minimum events in the declared GF(2)-linear pair-read class.

    Sites j != erased start holding basis forms (one bit per survivor); the
    erased site starts undefined.  Each event writes one site with the copy or
    XOR of at most two currently defined sites (no constant generator unless a
    site already holds it).  Goal: erased site holds a linear form equal to x_i
    on every codeword in C.
    """
    C = sorted(set(C))
    survivors = [j for j in range(n) if j != erased]
    pos = {j: k for k, j in enumerate(survivors)}
    target_forms = set()
    for form in range(1 << len(survivors)):
        ok = True
        for c in C:
            val = 0
            for j in survivors:
                if (form >> pos[j]) & 1:
                    val ^= c[j]
            if val != c[erased]:
                ok = False
                break
        if ok:
            target_forms.add(form)
    init = tuple(-1 if j == erased else (1 << pos[j]) for j in range(n))
    if init[erased] in target_forms:
        return 0
    dq = deque([(init, 0)])
    seen = {init}
    while dq:
        state, depth = dq.popleft()
        if depth >= max_events:
            continue
        defined = [j for j, v in enumerate(state) if v != -1]
        candidates = set()
        for a in defined:
            candidates.add(state[a])
        # Pair-read GF(2)-linear class as in G3: XOR of at most two reads,
        # allowing a site to be read twice (a^a = 0), hence constant 0 is
        # available but constant 1 is not unless some defined site holds it.
        for i in range(len(defined)):
            for j in range(i, len(defined)):
                candidates.add(state[defined[i]] ^ state[defined[j]])
        for w in range(n):
            for val in candidates:
                if state[w] == val:
                    continue
                ns = list(state)
                ns[w] = val
                nst = tuple(ns)
                if nst[erased] in target_forms:
                    return depth + 1
                if nst not in seen:
                    seen.add(nst)
                    dq.append((nst, depth + 1))
    return None


def parity_code(n: int) -> FrozenSet[Tuple[int, ...]]:
    return frozenset(t for t in product((0, 1), repeat=n) if sum(t) % 2 == 0)


def repetition_code(n: int) -> FrozenSet[Tuple[int, ...]]:
    return frozenset({tuple([0] * n), tuple([1] * n)})


CODE_WITNESSES: Dict[str, FrozenSet[Tuple[int, ...]]] = {
    "R4_repetition": repetition_code(4),
    "P4_even_parity": parity_code(4),
    "A2": frozenset({(0, 0, 0, 0), (0, 0, 1, 1)}),
    "B4": frozenset({(0, 0, 0, 0), (0, 0, 1, 1), (0, 1, 0, 1), (0, 1, 1, 0)}),
    "C3": frozenset({(0, 0, 1, 1), (0, 1, 0, 1), (1, 0, 0, 1)}),
}


def code_record(name: str, C: FrozenSet[Tuple[int, ...]], n: int = 4) -> Dict[str, Any]:
    return {
        "name": name,
        "n": n,
        "alphabet_sum": 2 * n,
        "tuples": [list(t) for t in sorted(C)],
        "size": len(C),
        "min_distance": min_distance(C),
        "erasure_tolerance": erasure_tolerance(C, n),
        "survival_p_half": {
            "numerator": survival_probability(C, n, Fraction(1, 2)).numerator,
            "denominator": survival_probability(C, n, Fraction(1, 2)).denominator,
        },
        "known_single_site_capacity": known_single_site_capacity(C),
        "unknown_single_site_overwrite_capacity": unknown_single_site_overwrite_capacity(C),
        "projection_loss": projection_loss(C),
        "all_cut_ranks": all_cut_ranks(C, n),
        "mps_bond_profile": mps_bond_profile(C, n),
        "repair_events_general_r2": [repair_events_general_r2(C, n, i) for i in range(n)],
        "repair_events_linear_r2": [repair_events_linear_r2(C, n, i) for i in range(n)],
    }


# ---------------------------------------------------------------------------
# small self-check
# ---------------------------------------------------------------------------

def _self_check() -> None:
    for k in range(0, 4):
        rec = relay_family_record(k)
        assert rec["equivalent_all_words"]
        assert rec["relay_pulse_cost"] == k + 1
        assert rec["direct_pulse_cost"] == 1
        assert rec["direct_residual_index"] == 4
        assert rec["relay_residual_index"] == 4
        if k >= 1:
            assert rec["relay_n_reachable"] == 6
    pad = padding_record()
    assert pad["equivalent_all_words"]
    assert pad["inert_reachable_states"] == 4 and pad["toggled_reachable_states"] == 8
    assert pad["pulse_cost_inert"] == pad["pulse_cost_toggled"] == 1
    for d, r in ((2, 2), (3, 2), (5, 2), (4, 3), (6, 3)):
        w = xor_parity_world(d, r)
        assert len(w.protocols["compute"]) == dependency_lower_bound(d, r)
        for x in product((0, 1), repeat=d):
            fin = run_actions(w, tuple(list(x) + [0]), ["compute"])
            assert fin is not None and fin[d] == sum(x) % 2
    assert repair_events_general_r2(CODE_WITNESSES["P4_even_parity"], 4, 0) == 2
    assert repair_events_linear_r2(CODE_WITNESSES["C3"], 4, 3) == 2
    assert repair_events_general_r2(CODE_WITNESSES["C3"], 4, 3) == 1


if __name__ == "__main__":
    _self_check()
    print("g4_core self-check PASS")
