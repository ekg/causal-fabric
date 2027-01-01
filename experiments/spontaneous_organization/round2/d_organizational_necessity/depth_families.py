#!/usr/bin/env python3
"""Exact infinite-family organizational-depth analysis (Round 2, Program D, D3).

Self-contained standard-library script.  It defines finite *maintenance worlds*
with one-site-write guarded repair events and single-site damage, then computes
operationally:

  * SM(A): A is self-maintaining under every single-site damage in A;
  * Nec_A(v): sites that are operationally necessary to repair v in A
    (no repair word internal to A\\{u} restores v);
  * ESD_A: essential-support depth = longest directed path (in edges) in the
    SCC condensation of the relation u -> v for u in Nec_A(v);
  * LAD: layered-ablation depth (nested SM unions with per-layer ablation
    necessity), for small worlds by exhaustive ordered-partition search;
  * naive nested-SM chain height (no necessity), a documented failure mode.

Families:
  C_k        catalyst chain, 2-site autonomous core + k dependent sites
  F_k        flat fork, same counts and same single-damage repair cost
  B_m        bundling of m independent 2-site cores with m-1 attachments
  T_k        full binary AND-dependency tree, 2^(k+1)-1 sites, depth k
  I_m        m disjoint independent 2-site cores
  Flat_n     unconditional (guard-free) repairs, n sites
  OR_guard   alternative (OR) repair pathways counterexample
  Serial     one q-ary site with serial repair length k but depth 0

All assertions are exact (integer/rational finite computation).  No files are
written.  Run directly:  python3 depth_families.py
"""
from __future__ import annotations

import json
import sys
from collections import deque
from dataclasses import dataclass
from typing import Dict, FrozenSet, Iterable, List, Optional, Sequence, Tuple


# ---------------------------------------------------------------------------
# Finite maintenance worlds
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Event:
    """One-site-write monotone repair event.

    Enabled at state x iff x[write] == 0 and every site in guard is 1.
    Writes x[write] := 1.  (No event writes 0; damage is the only erasing
    action.  This is the monotone guarded-repair (MGR) class.)
    """

    name: str
    guard: Tuple[int, ...]
    write: int

    @property
    def read_write(self) -> FrozenSet[int]:
        return frozenset(self.guard) | {self.write}


@dataclass(frozen=True)
class Damage:
    name: str
    site: int


@dataclass
class World:
    name: str
    n: int
    events: Tuple[Event, ...]
    damages: Tuple[Damage, ...]

    def all_active(self) -> Tuple[int, ...]:
        return (1,) * self.n

    def internal_events(self, mask: int, forbidden: Optional[int] = None) -> Tuple[Event, ...]:
        out = []
        for e in self.events:
            if not (mask >> e.write) & 1:
                continue
            if any(not ((mask >> u) & 1) for u in e.guard):
                continue
            if forbidden is not None and forbidden in e.read_write:
                continue
            out.append(e)
        return tuple(out)

    def internal_damages(self, mask: int) -> Tuple[Damage, ...]:
        return tuple(d for d in self.damages if (mask >> d.site) & 1)


def enabled(e: Event, state: Tuple[int, ...]) -> bool:
    return state[e.write] == 0 and all(state[u] == 1 for u in e.guard)


def apply(e: Event, state: Tuple[int, ...]) -> Tuple[int, ...]:
    y = list(state)
    y[e.write] = 1
    return tuple(y)


def repair_reachable(
    world: World,
    mask: int,
    start: Tuple[int, ...],
    forbidden: Optional[int] = None,
) -> Tuple[bool, int]:
    """Return (all sites in mask reachable active, shortest distance).

    Only events whose guard and write lie in mask (and avoid ``forbidden``)
    are available.  BFS over states (small finite worlds; monotone repairs).
    """
    sites = [i for i in range(world.n) if (mask >> i) & 1]
    events = world.internal_events(mask, forbidden=forbidden)
    seen = {start: 0}
    dq = deque([start])
    while dq:
        x = dq.popleft()
        d = seen[x]
        if all(x[i] == 1 for i in sites):
            return True, d
        for e in events:
            if enabled(e, x):
                y = apply(e, x)
                if y not in seen:
                    seen[y] = d + 1
                    dq.append(y)
    return False, -1


def state_after_damage(world: World, mask: int, v: int) -> Tuple[int, ...]:
    x = [0] * world.n
    for i in range(world.n):
        if (mask >> i) & 1:
            x[i] = 1
    x[v] = 0
    return tuple(x)


def sm(world: World, mask: int) -> bool:
    """Single-damage self-maintenance of nonempty site set ``mask``."""
    if mask == 0:
        return False
    for d in world.internal_damages(mask):
        start = state_after_damage(world, mask, d.site)
        ok, _ = repair_reachable(world, mask, start)
        if not ok:
            return False
    return True


def sm_count(world: World, n_limit: int = 12) -> Tuple[int, List[int]]:
    if world.n > n_limit:
        raise ValueError("subset enumeration limited to small worlds")
    masks = []
    for mask in range(1, 1 << world.n):
        if sm(world, mask):
            masks.append(mask)
    return len(masks), masks


def repair_nec(world: World, mask: int, v: int) -> Tuple[int, ...]:
    """Sites u in mask\\{v} without which damage to v is not repairable."""
    if not sm(world, mask):
        raise ValueError("Nec is defined only for an SM organization")
    start = state_after_damage(world, mask, v)
    out = []
    for u in range(world.n):
        if u == v or not ((mask >> u) & 1):
            continue
        ok, _ = repair_reachable(world, mask, start, forbidden=u)
        if not ok:
            out.append(u)
    return tuple(out)


def condensation_height(n: int, edges: Iterable[Tuple[int, int]]) -> Tuple[int, List[Tuple[int, ...]]]:
    """Longest directed path in edges of the SCC condensation of a digraph."""
    adj: List[List[int]] = [[] for _ in range(n)]
    for u, v in edges:
        if u != v:
            adj[u].append(v)
    # Kosaraju iterative
    radj: List[List[int]] = [[] for _ in range(n)]
    for u in range(n):
        for v in adj[u]:
            radj[v].append(u)

    seen = [False] * n
    order: List[int] = []
    for s in range(n):
        if seen[s]:
            continue
        stack = [(s, 0)]
        seen[s] = True
        while stack:
            v, i = stack[-1]
            if i < len(adj[v]):
                w = adj[v][i]
                stack[-1] = (v, i + 1)
                if not seen[w]:
                    seen[w] = True
                    stack.append((w, 0))
            else:
                order.append(v)
                stack.pop()
    comp = [-1] * n
    comps: List[Tuple[int, ...]] = []
    cid = 0
    for s in reversed(order):
        if comp[s] != -1:
            continue
        members = []
        stack = [s]
        comp[s] = cid
        while stack:
            v = stack.pop()
            members.append(v)
            for w in radj[v]:
                if comp[w] == -1:
                    comp[w] = cid
                    stack.append(w)
        comps.append(tuple(sorted(members)))
        cid += 1

    dag_sets: List[set] = [set() for _ in range(cid)]
    for u in range(n):
        for v in adj[u]:
            if comp[u] != comp[v]:
                dag_sets[comp[u]].add(comp[v])
    indeg = [0] * cid
    for u in range(cid):
        for v in dag_sets[u]:
            indeg[v] += 1
    dq = deque([c for c in range(cid) if indeg[c] == 0])
    topo = []
    while dq:
        c = dq.popleft()
        topo.append(c)
        for v in dag_sets[c]:
            indeg[v] -= 1
            if indeg[v] == 0:
                dq.append(v)
    dp = [0] * cid
    for c in topo:
        for v in dag_sets[c]:
            if dp[c] + 1 > dp[v]:
                dp[v] = dp[c] + 1
    height = max(dp) if dp else 0
    return height, comps


def esd(world: World, mask: Optional[int] = None) -> Dict[str, object]:
    """Essential-support depth of the full (or given SM) organization."""
    if mask is None:
        mask = (1 << world.n) - 1
    if not sm(world, mask):
        return {"sm": False, "esd": None}
    nec = {v: repair_nec(world, mask, v) for v in range(world.n) if (mask >> v) & 1}
    edges = [(u, v) for v, us in nec.items() for u in us]
    height, comps = condensation_height(world.n, edges)
    return {"sm": True, "esd": height, "nec": nec, "edges": edges, "sccs": comps}


# ---------------------------------------------------------------------------
# Layered ablation depth (LAD) and naive nested-SM chain height
# ---------------------------------------------------------------------------

def naive_nested_sm_height(world: World) -> int:
    """Max k with A_0 < ... < A_k all nonempty SM sets (no necessity)."""
    if world.n > 12:
        raise ValueError("small worlds only")
    sm_masks = [m for m in range(1, 1 << world.n) if sm(world, m)]
    sm_set = set(sm_masks)
    best = 0
    # dp[mask] = longest strict inclusion chain ending at mask
    memo: Dict[int, int] = {}

    def dp(mask: int) -> int:
        if mask in memo:
            return memo[mask]
        val = 0
        sub = (mask - 1) & mask
        while sub:
            if sub in sm_set:
                val = max(val, 1 + dp(sub))
            sub = (sub - 1) & mask
        memo[mask] = val
        return val

    for m in sm_masks:
        best = max(best, dp(m))
    return best


def lad(world: World, max_n: int = 8) -> Optional[int]:
    """Exact layered-ablation depth by exhaustive ordered partitions (n<=8).

    A layered maintenance structure is a sequence (L_0,...,L_k) of nonempty
    disjoint site sets with U_i = L_0 u ... u L_i SM for every i and
    U_{i+1}\\L_i non-SM for every i < k.  Depth = k (number of extensions).
    """
    if world.n > max_n:
        raise ValueError("exhaustive LAD limited to n<=8")
    full = (1 << world.n) - 1
    smtab = [False] * (1 << world.n)
    for m in range(1, 1 << world.n):
        smtab[m] = sm(world, m)

    best = -1

    def dfs(union: int, layers: Tuple[int, ...]) -> None:
        nonlocal best
        if layers:
            best = max(best, len(layers) - 1)
        remaining = full ^ union
        sub = remaining
        while sub:
            new_union = union | sub
            if smtab[new_union]:
                if not layers:
                    dfs(new_union, (sub,))
                else:
                    prev = layers[-1]
                    # U_new \ prev = (union \ prev) u sub
                    if not smtab[(union ^ prev) | sub]:
                        dfs(new_union, layers + (sub,))
            sub = (sub - 1) & remaining

    dfs(0, ())
    return best


def check_layer_sequence(world: World, layers: Sequence[int]) -> Tuple[bool, List[dict]]:
    """Check a candidate LMS without enumerating all partitions (for large n)."""
    u = 0
    checks = []
    ok = True
    for i, layer in enumerate(layers):
        if layer == 0 or (u & layer):
            ok = False
            checks.append({"i": i, "disjoint_nonempty": False})
            continue
        u_new = u | layer
        sm_ok = sm(world, u_new)
        nec_ok = True
        if i > 0:
            removed = u_new ^ layers[i - 1]
            nec_ok = not sm(world, removed)
        checks.append({
            "i": i,
            "union": u_new,
            "sm": sm_ok,
            "necessity_not_sm_after_removing_prev": nec_ok,
        })
        ok = ok and sm_ok and nec_ok
        u = u_new
    return ok, checks


# ---------------------------------------------------------------------------
# Family constructions
# ---------------------------------------------------------------------------

def chain_world(k: int) -> World:
    """C_k: sites 0,1 core (mutual repair); sites 2..k+1 chain from site 0."""
    events = [
        Event("repair_c0", (1,), 0),
        Event("repair_c1", (0,), 1),
    ]
    for i in range(1, k + 1):
        pred = 0 if i == 1 else i  # s_{i-1} at site index i; s_i at i+1
        events.append(Event(f"repair_s{i}", (pred,), i + 1))
    damages = [Damage(f"dmg_{i}", i) for i in range(k + 2)]
    return World(f"C_{k}", k + 2, tuple(events), tuple(damages))


def fork_world(k: int) -> World:
    """F_k: sites 0,1 core; sites 2..k+1 each guarded only by core site 0."""
    events = [
        Event("repair_c0", (1,), 0),
        Event("repair_c1", (0,), 1),
    ]
    for i in range(1, k + 1):
        events.append(Event(f"repair_s{i}", (0,), i + 1))
    damages = [Damage(f"dmg_{i}", i) for i in range(k + 2)]
    return World(f"F_{k}", k + 2, tuple(events), tuple(damages))


def independent_cores_world(m: int) -> World:
    """I_m: m disjoint 2-site mutually repairing cores."""
    events = []
    damages = []
    for j in range(m):
        a, b = 2 * j, 2 * j + 1
        events.append(Event(f"repair_{a}", (b,), a))
        events.append(Event(f"repair_{b}", (a,), b))
        damages.append(Damage(f"dmg_{a}", a))
        damages.append(Damage(f"dmg_{b}", b))
    return World(f"I_{m}", 2 * m, tuple(events), tuple(damages))


def bundling_world(m: int) -> World:
    """B_m: m independent cores; a_j (j<m) guarded by one site of core j.

    Constructed layers L_0=K_0, L_j={a_j} u K_{j+1} satisfy ablation
    necessity, so LAD >= m-1 while ESD == 1 (for m>=2).
    """
    events = []
    damages = []
    for j in range(m):
        a, b = 2 * j, 2 * j + 1
        events.append(Event(f"repair_{a}", (b,), a))
        events.append(Event(f"repair_{b}", (a,), b))
        damages.append(Damage(f"dmg_{a}", a))
        damages.append(Damage(f"dmg_{b}", b))
    for j in range(m - 1):
        site = 2 * m + j
        events.append(Event(f"repair_attach_{j}", (2 * j,), site))
        damages.append(Damage(f"dmg_attach_{j}", site))
    return World(f"B_{m}", 2 * m + (m - 1), tuple(events), tuple(damages))


def bundling_layers(m: int) -> List[int]:
    layers = [0b11]  # L_0 = K_0 = {0,1}
    for j in range(m - 1):
        core_next = (1 << (2 * (j + 1))) | (1 << (2 * (j + 1) + 1))
        attach = 1 << (2 * m + j)
        layers.append(core_next | attach)
    return layers


def binary_and_tree_world(k: int) -> World:
    """T_k: full binary AND tree on 2^(k+1)-1 sites; leaves guard-free bases.

    Level 0 has 2^k base sites; internal node guards its two children.
    ESD(full) = k, while n = 2^(k+1)-1, so depth = Theta(log n).
    """
    events: List[Event] = []
    damages: List[Damage] = []
    levels: List[List[int]] = []
    idx = 0
    for lev in range(k + 1):
        cnt = 2 ** (k - lev)
        levels.append(list(range(idx, idx + cnt)))
        idx += cnt
    total = idx
    for v in levels[0]:
        events.append(Event(f"base_{v}", (), v))
    for lev in range(1, k + 1):
        children = levels[lev - 1]
        parents = levels[lev]
        assert len(children) == 2 * len(parents)
        for j, p in enumerate(parents):
            c1, c2 = children[2 * j], children[2 * j + 1]
            events.append(Event(f"node_{p}", (c1, c2), p))
    for i in range(total):
        damages.append(Damage(f"dmg_{i}", i))
    return World(f"T_{k}", total, tuple(events), tuple(damages))


def padded_chain_world(k: int, pad: int) -> World:
    """C_k plus ``pad`` guard-free inert sites: counts grow, ESD unchanged."""
    base = chain_world(k)
    n = k + 2 + pad
    events = list(base.events)
    damages = list(base.damages)
    for j in range(pad):
        v = k + 2 + j
        events.append(Event(f"free_pad_{j}", (), v))
        damages.append(Damage(f"dmg_pad_{j}", v))
    return World(f"C_{k}_pad{pad}", n, tuple(events), tuple(damages))


def externally_repaired_chain(k: int) -> World:
    """C_k plus an external guard-free repair event for every site.

    Necessity is relative to the declared event alphabet: adding unconditional
    repair events makes every subset SM and collapses ESD to 0.
    """
    base = chain_world(k)
    events = list(base.events) + [Event(f"free_{v}", (), v) for v in range(k + 2)]
    return World(f"C_{k}_free_external", k + 2, tuple(events), base.damages)


def flat_unconditional_world(n: int) -> World:
    events = tuple(Event(f"repair_{i}", (), i) for i in range(n))
    damages = tuple(Damage(f"dmg_{i}", i) for i in range(n))
    return World(f"Flat_{n}", n, events, damages)


def or_guard_world() -> World:
    """OR-pathway counterexample: c base; a<-c; b<-{a} or {c}; d<-b."""
    events = (
        Event("r_c", (), 0),
        Event("r_a", (0,), 1),
        Event("r_b_from_a", (1,), 2),
        Event("r_b_from_c", (0,), 2),
        Event("r_d", (2,), 3),
    )
    damages = tuple(Damage(f"dmg_{i}", i) for i in range(4))
    return World("OR_guard", 4, events, damages)


def union_guard_graph_height(world: World) -> int:
    """Longest path of union-of-all-guards graph (naive OR-graph proxy)."""
    edges = set()
    for e in world.events:
        for u in e.guard:
            edges.add((u, e.write))
    return condensation_height(world.n, edges)[0]


# ---------------------------------------------------------------------------
# Path counting for assembly / repair words
# ---------------------------------------------------------------------------

def count_shortest_paths(world: World, start: Tuple[int, ...], target: Tuple[int, ...]) -> Tuple[int, int]:
    """Exact (shortest length, number of shortest legal event sequences)."""
    events = world.events
    dist: Dict[Tuple[int, ...], int] = {start: 0}
    ways: Dict[Tuple[int, ...], int] = {start: 1}
    dq = deque([start])
    while dq:
        x = dq.popleft()
        if x == target:
            continue
        for e in events:
            if enabled(e, x):
                y = apply(e, x)
                nd = dist[x] + 1
                if y not in dist:
                    dist[y] = nd
                    ways[y] = ways[x]
                    dq.append(y)
                elif dist[y] == nd:
                    ways[y] += ways[x]
    if target not in dist:
        return -1, 0
    return dist[target], ways[target]


def seeded_state(world: World, k_core: int = 2) -> Tuple[int, ...]:
    x = [0] * world.n
    for i in range(k_core):
        x[i] = 1
    return tuple(x)


# ---------------------------------------------------------------------------
# Exhaustive MGR theorem check
# ---------------------------------------------------------------------------

def mgr_world_from_pred(n: int, preds: Sequence[int]) -> World:
    events = []
    for v in range(n):
        guard = tuple(u for u in range(n) if (preds[v] >> u) & 1)
        events.append(Event(f"r_{v}", guard, v))
    return World(f"MGR_{preds}", n, tuple(events), tuple(Damage(f"d_{v}", v) for v in range(n)))


def mgr_exhaustive(n: int) -> Dict[str, object]:
    """All single-guard MGR worlds on n sites: operational ESD == height(G)."""
    options = 1 << (n - 1)
    count = 0
    mismatch_esd = 0
    mismatch_sm = 0
    for code in range(options ** n):
        preds = []
        t = code
        for v in range(n):
            raw = t % options
            t //= options
            # lift (n-1)-bit mask to n-bit mask skipping bit v
            mask = 0
            bit = 0
            for u in range(n):
                if u == v:
                    continue
                if (raw >> bit) & 1:
                    mask |= 1 << u
                bit += 1
            preds.append(mask)
        w = mgr_world_from_pred(n, preds)
        graph_edges = [(u, v) for v in range(n) for u in range(n) if (preds[v] >> u) & 1]
        # SM characterization check on every nonempty subset; for SM subsets also
        # check the operational ESD against the condensation height of G[A].
        for A in range(1, 1 << n):
            closed = all(((preds[v] & ~A) == 0) for v in range(n) if (A >> v) & 1)
            if sm(w, A) != closed:
                mismatch_sm += 1
            if closed:
                op_A = esd(w, A)["esd"]
                edges_A = [(u, v) for (u, v) in graph_edges if ((A >> u) & 1) and ((A >> v) & 1)]
                h_A = condensation_height(n, edges_A)[0]
                if op_A != h_A:
                    mismatch_esd += 1
        count += 1
    return {
        "n": n,
        "worlds": count,
        "esd_mismatches": mismatch_esd,
        "sm_mismatches": mismatch_sm,
    }


def serial_counter(k: int) -> Dict[str, object]:
    """One site with values 0..k, serial increment events, damage reset.

    Repair from 0 to k needs exactly k events, but every event reads/writes
    only the single site, so there is no distinct necessary site: ESD = 0 and
    LAD = 0 (one site).  Demonstrates repair length != organizational depth.
    """
    # shortest path in the single-site transition system
    # events: state j -> j+1 for j<k; damage: k->0
    start = 0
    target = k
    dist = {start: 0}
    dq = deque([start])
    while dq:
        v = dq.popleft()
        if v == target:
            continue
        # repair event inc_v
        if v < k and (v + 1) not in dist:
            dist[v + 1] = dist[v] + 1
            dq.append(v + 1)
    return {
        "sites": 1,
        "events": k,
        "damages": 1,
        "states": k + 1,
        "sm_full": True,
        "repair_steps": dist[target],
        "nec_distinct_sites": [],
        "esd": 0,
        "lad": 0,
    }


def permute_world(w: World, perm: Sequence[int]) -> World:
    events = tuple(
        Event(e.name, tuple(sorted(perm[u] for u in e.guard)), perm[e.write])
        for e in w.events
    )
    damages = tuple(Damage(d.name, perm[d.site]) for d in w.damages)
    return World(w.name + "_perm", w.n, events, damages)


# ---------------------------------------------------------------------------
# Main analysis
# ---------------------------------------------------------------------------

def main(argv: Optional[Sequence[str]] = None) -> int:
    results: Dict[str, object] = {}

    # 1. Chain and fork families: exact profile for k=1..6
    chain_rows = []
    fork_rows = []
    for k in range(1, 7):
        c = chain_world(k)
        f = fork_world(k)
        c_esd = esd(c)["esd"]
        f_esd = esd(f)["esd"]
        c_sm_count, _ = sm_count(c)
        f_sm_count, _ = sm_count(f)
        c_lad = lad(c) if c.n <= 8 else None
        f_lad = lad(f) if f.n <= 8 else None
        seed = seeded_state(c, 2)
        target = c.all_active()
        c_len, c_ways = count_shortest_paths(c, seed, target)
        f_len, f_ways = count_shortest_paths(f, seed, target)
        assert c_esd == k and f_esd == 1
        assert c_sm_count == k + 1 and f_sm_count == 2 ** k
        assert c_lad == k and f_lad == 1
        assert c_len == k and f_len == k
        assert c_ways == 1 and f_ways == __import__("math").factorial(k)
        # every single-site damage repaired in exactly one event
        for w in (c, f):
            for v in range(w.n):
                start = state_after_damage(w, (1 << w.n) - 1, v)
                ok, d = repair_reachable(w, (1 << w.n) - 1, start)
                assert ok and d == 1
        chain_rows.append({
            "k": k,
            "n": c.n,
            "events": len(c.events),
            "damages": len(c.damages),
            "states": 2 ** c.n,
            "sm_subsets": c_sm_count,
            "esd": c_esd,
            "lad": c_lad,
            "assembly_len": c_len,
            "assembly_orders": c_ways,
            "single_damage_repair_len": 1,
        })
        fork_rows.append({
            "k": k,
            "n": f.n,
            "events": len(f.events),
            "damages": len(f.damages),
            "states": 2 ** f.n,
            "sm_subsets": f_sm_count,
            "esd": f_esd,
            "lad": f_lad,
            "assembly_len": f_len,
            "assembly_orders": f_ways,
            "single_damage_repair_len": 1,
        })
    results["chain_rows"] = chain_rows
    results["fork_rows"] = fork_rows

    # 2. Naive nested-SM height (must fail to separate fork from chain)
    naive_rows = []
    for k in range(1, 7):
        c = chain_world(k)
        f = fork_world(k)
        naive_rows.append({
            "k": k,
            "chain_naive_nested_sm_height": naive_nested_sm_height(c),
            "fork_naive_nested_sm_height": naive_nested_sm_height(f),
            "chain_esd": esd(c)["esd"],
            "fork_esd": esd(f)["esd"],
        })
    results["naive_nested_sm_rows"] = naive_rows

    # 3. Independent cores and bundling
    indep_rows = []
    for m in range(1, 5):
        w = independent_cores_world(m)
        row = {
            "m": m,
            "n": w.n,
            "sm_subsets": sm_count(w)[0],
            "esd": esd(w)["esd"],
            "lad": lad(w) if w.n <= 8 else None,
            "naive_nested_sm_height": naive_nested_sm_height(w),
        }
        assert row["esd"] == 0 and row["lad"] == 0
        assert row["naive_nested_sm_height"] == m - 1
        indep_rows.append(row)
    results["independent_cores_rows"] = indep_rows

    bundling_rows = []
    for m in range(2, 7):
        w = bundling_world(m)
        seq_ok, checks = check_layer_sequence(w, bundling_layers(m))
        assert seq_ok
        row = {
            "m": m,
            "n": w.n,
            "esd": esd(w)["esd"],
            "lad_lower_bound_from_layers": len(bundling_layers(m)) - 1,
            "layers_valid": seq_ok,
            "lad_exhaustive": lad(w) if w.n <= 8 else None,
            "naive_nested_sm_height": naive_nested_sm_height(w) if w.n <= 10 else None,
        }
        assert row["esd"] == 1
        assert row["lad_lower_bound_from_layers"] == m - 1
        if w.n <= 8:
            assert row["lad_exhaustive"] == m - 1
        bundling_rows.append(row)
    results["bundling_rows"] = bundling_rows

    # 4. Binary AND tree: depth k with n = 2^(k+1)-1 (Theta(log n))
    tree_rows = []
    for k in range(0, 5):
        w = binary_and_tree_world(k)
        e = esd(w)["esd"]
        assert e == k
        tree_rows.append({
            "k": k,
            "n": w.n,
            "events": len(w.events),
            "states": 2 ** w.n if w.n <= 20 else None,
            "esd": e,
        })
    results["binary_tree_rows"] = tree_rows

    # 5. Counter world: serial one-site repair length k, depth 0
    serial_rows = [serial_counter(k) for k in range(1, 7)]
    for row in serial_rows:
        assert row["repair_steps"] == row["events"]
    results["serial_counter_rows"] = serial_rows

    # 6. Flat unconditional repairs: any n, depth 0
    flat_rows = []
    for n in range(2, 8):
        w = flat_unconditional_world(n)
        assert esd(w)["esd"] == 0
        assert lad(w) == 0
        flat_rows.append({
            "n": n,
            "sm_subsets": sm_count(w)[0],
            "esd": esd(w)["esd"],
            "lad": lad(w),
            "naive_nested_sm_height": naive_nested_sm_height(w),
        })
    results["flat_rows"] = flat_rows

    # 6b. Inert padding and external unconditional repair controls
    padding_rows = []
    for k in (3, 4):
        for pad in (1, 3):
            w = padded_chain_world(k, pad)
            assert esd(w)["esd"] == k
            padding_rows.append({
                "k": k,
                "pad": pad,
                "n": w.n,
                "events": len(w.events),
                "esd": esd(w)["esd"],
            })
    results["padding_rows"] = padding_rows

    external_rows = []
    for k in range(1, 5):
        w = externally_repaired_chain(k)
        assert esd(w)["esd"] == 0
        external_rows.append({
            "k": k,
            "n": w.n,
            "events": len(w.events),
            "esd": esd(w)["esd"],
        })
    results["external_repair_collapse_rows"] = external_rows

    # 7. OR-guard counterexample: operational ESD 1 vs union-graph height 3
    orw = or_guard_world()
    or_esd = esd(orw)
    or_union_height = union_guard_graph_height(orw)
    assert or_esd["esd"] == 1
    assert or_union_height == 3
    results["or_guard_counterexample"] = {
        "esd": or_esd["esd"],
        "nec": {str(k): list(v) for k, v in or_esd["nec"].items()},
        "union_guard_graph_height": or_union_height,
    }

    # 8. Exhaustive MGR dependency-height theorem check
    results["mgr_exhaustive"] = [mgr_exhaustive(3), mgr_exhaustive(4)]
    for row in results["mgr_exhaustive"]:
        assert row["esd_mismatches"] == 0 and row["sm_mismatches"] == 0

    # 9. Relabeling invariance on C_4 and F_4
    relabel_rows = []
    for builder in (chain_world, fork_world):
        w = builder(4)
        perm = [3, 0, 5, 1, 2, 4]
        wp = permute_world(w, perm)
        relabel_rows.append({
            "base": w.name,
            "base_esd": esd(w)["esd"],
            "permuted_esd": esd(wp)["esd"],
            "base_sm_count": sm_count(w)[0],
            "permuted_sm_count": sm_count(wp)[0],
        })
        assert relabel_rows[-1]["base_esd"] == relabel_rows[-1]["permuted_esd"]
        assert relabel_rows[-1]["base_sm_count"] == relabel_rows[-1]["permuted_sm_count"]
    results["relabel_invariance_rows"] = relabel_rows

    # 10. A 1-site self-repair base gives tight bound ESD <= n-1
    tight_rows = []
    for k in range(1, 7):
        # site 0 guard-free; sites 1..k guarded by predecessor
        events = [Event("repair_0", (), 0)]
        for i in range(1, k + 1):
            events.append(Event(f"repair_{i}", (i - 1,), i))
        w = World(f"Tight_{k}", k + 1, tuple(events),
                  tuple(Damage(f"d_{i}", i) for i in range(k + 1)))
        assert esd(w)["esd"] == k
        tight_rows.append({"k": k, "n": w.n, "esd": esd(w)["esd"]})
    results["tight_bound_rows"] = tight_rows

    print(json.dumps(results, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
