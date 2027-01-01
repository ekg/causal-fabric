"""B6 geometry necessity bounds: exact finite structural and endogenous-link probes.

Round 3 Program B, worker B6.  Governing vision: ``DIRECTION.md``.  This module
is self-contained (standard library only) and is an exact finite calibration
artifact; it makes no priority, asymptotic or physical claim.

No primitive global clock, metric, lattice or physical geometry is assumed.
Three declared finite models are used:

1. ``structural`` -- supplied undirected potential graphs.  Realized link
   geometries are subgraphs ``H <= G`` (a link register exists for every
   supplied potential edge and is written by a local event).  Exact invariants:
   diameter, vertex connectivity, spanning trees, minimum-diameter spanning
   tree, the exact *diameter/register frontier* (minimum realized register
   count for each achievable realized-subgraph graph diameter and vice versa),
   and the exact minimum register count for (k+1)-vertex-connected
   realizations.

2. ``endogenous`` -- a finite one-site-write local-event world on ``n`` signal
   sites plus one binary register site per supplied edge.  ``install_e`` writes
   a register, ``prop`` propagates liveness along an installed register,
   ``kill_v``/``break_e`` are damage events.  Organisation means: all signal
   sites live and the realized register graph connected.  Exact BFS/DP gives
   minimum formation cost, optimal goal-state counts, and repair costs.
   Nowhere is a global clock, round counter, metric or supplied geometry
   (beyond the declared potential adjacency) assumed.

3. ``observer`` -- two finite local-event worlds (direct vs relay) with
   identical signal-interface trace semantics on all finite words (exact
   product BFS, same trace convention as Round-2 B3) but different realized
   register counts, reachable live support, install costs and internal causal
   distance.  Propagation events require an active link register and install
   events require a live endpoint (matching the endogenous model); reachability
   and maintenance summaries are computed from the declared raw transition
   system, never hardcoded.

Effective propagation is measured from the current live source set
``L(s) = {u : live_u = 1}`` (any live source may enable a propagation), not
from a source-specific graph distance alone: with registers frozen the
prop-only distance to a target ``v`` is ``min_{u in L(s)} d_H(u,v)``, and
with install events the constructive distance is at most that.  Equality
with a source-specific ``d_H(u0,v)`` needs live-source and no-install-
shortcut conditions.  The 4/4/2 and {0,3}-live path examples below separate
the two failure modes.

A fourth exact object is a declared finite stochastic maintenance chain: a
step is one constructive event slot; each live required bit decodes
independently with probability ``p``; one dead bit is repaired if a live bit
remains (k=0 absorbing because repair needs a live enabler).  All rationals
are exact ``fractions.Fraction`` values.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from fractions import Fraction
from heapq import heappop, heappush
from itertools import combinations
from math import comb
from typing import Any, Callable, Dict, Iterable, Iterator, List, Optional, Sequence, Set, Tuple

Edge = Tuple[int, int]
State = Tuple[Any, ...]


# ---------------------------------------------------------------------------
# Graph constructors
# ---------------------------------------------------------------------------

def norm_edges(n: int, edges: Iterable[Edge]) -> List[Edge]:
    out: Set[Edge] = set()
    for u, v in edges:
        if u == v:
            raise ValueError("self loop")
        if not (0 <= u < n and 0 <= v < n):
            raise ValueError("edge out of range")
        out.add((min(u, v), max(u, v)))
    return sorted(out)


def _path(n: int) -> Tuple[int, List[Edge]]:
    return n, [(i, i + 1) for i in range(n - 1)]


def _cycle(n: int) -> Tuple[int, List[Edge]]:
    return n, [(i, (i + 1) % n) for i in range(n)]


def _grid(rows: int, cols: int) -> Tuple[int, List[Edge]]:
    idx = lambda r, c: r * cols + c
    edges: List[Edge] = []
    for r in range(rows):
        for c in range(cols):
            if c + 1 < cols:
                edges.append((idx(r, c), idx(r, c + 1)))
            if r + 1 < rows:
                edges.append((idx(r, c), idx(r + 1, c)))
    return rows * cols, edges


def _star(n: int) -> Tuple[int, List[Edge]]:
    return n, [(0, i) for i in range(1, n)]


def _complete(n: int) -> Tuple[int, List[Edge]]:
    return n, [(i, j) for i in range(n) for j in range(i + 1, n)]


def _cube(d: int) -> Tuple[int, List[Edge]]:
    n = 1 << d
    edges: List[Edge] = []
    for x in range(n):
        for b in range(d):
            y = x ^ (1 << b)
            if x < y:
                edges.append((x, y))
    return n, edges


def _wagner_m8() -> Tuple[int, List[Edge]]:
    # Mobius ladder on 8 vertices: cycle C8 plus 4 opposite chords.
    edges = [(i, (i + 1) % 8) for i in range(8)] + [(i, i + 4) for i in range(4)]
    return 8, edges


def _k33() -> Tuple[int, List[Edge]]:
    return 6, [(i, j) for i in range(3) for j in range(3, 6)]


def world_specs8() -> Dict[str, Tuple[int, List[Edge]]]:
    specs = {
        "path8": _path(8),
        "cycle8": _cycle(8),
        "grid2x4": _grid(2, 4),
        "star8": _star(8),
        "complete8": _complete(8),
        "cube_Q3": _cube(3),
        "wagner_M8": _wagner_m8(),
    }
    return {k: (n, norm_edges(n, e)) for k, (n, e) in specs.items()}


def world_specs6() -> Dict[str, Tuple[int, List[Edge]]]:
    specs = {
        "path6": _path(6),
        "cycle6": _cycle(6),
        "grid2x3": _grid(2, 3),
        "star6": _star(6),
        "K3,3": _k33(),
    }
    return {k: (n, norm_edges(n, e)) for k, (n, e) in specs.items()}


def world_specs5() -> Dict[str, Tuple[int, List[Edge]]]:
    specs = {
        "path5": _path(5),
        "cycle5": _cycle(5),
        "star5": _star(5),
        "complete5": _complete(5),
    }
    return {k: (n, norm_edges(n, e)) for k, (n, e) in specs.items()}


# ---------------------------------------------------------------------------
# Basic exact graph invariants
# ---------------------------------------------------------------------------

def adjacency(n: int, edges: Sequence[Edge]) -> Tuple[Tuple[int, ...], ...]:
    nbrs: List[List[int]] = [[] for _ in range(n)]
    for u, v in edges:
        nbrs[u].append(v)
        nbrs[v].append(u)
    return tuple(tuple(sorted(x)) for x in nbrs)


def bfs_dist(n: int, nbrs: Sequence[Sequence[int]], start: int) -> List[int]:
    dist = [-1] * n
    dist[start] = 0
    q = deque([start])
    while q:
        x = q.popleft()
        for y in nbrs[x]:
            if dist[y] < 0:
                dist[y] = dist[x] + 1
                q.append(y)
    return dist


def all_pairs_distances(n: int, edges: Sequence[Edge]) -> List[List[int]]:
    nbrs = adjacency(n, edges)
    return [bfs_dist(n, nbrs, s) for s in range(n)]


def diameter(n: int, edges: Sequence[Edge]) -> int:
    d = all_pairs_distances(n, edges)
    if any(x < 0 for row in d for x in row):
        return -1
    return max(max(row) for row in d)


def is_connected(n: int, edges: Sequence[Edge]) -> bool:
    if n <= 1:
        return True
    nbrs = adjacency(n, edges)
    return all(x >= 0 for x in bfs_dist(n, nbrs, 0))


def vertex_connectivity(n: int, edges: Sequence[Edge]) -> int:
    """Exact vertex connectivity; kappa(K_n) = n-1 (standard convention)."""
    edges = norm_edges(n, edges)
    if n <= 1:
        return 0
    if len(edges) == n * (n - 1) // 2:
        return n - 1
    verts = list(range(n))
    for k in range(1, n):
        for removed in combinations(verts, k):
            rem = set(removed)
            keep = [v for v in verts if v not in rem]
            if not keep:
                continue
            idx = {v: i for i, v in enumerate(keep)}
            sub = [(idx[u], idx[v]) for (u, v) in edges if u not in rem and v not in rem]
            if not is_connected(len(keep), sub):
                return k
    return n - 1


def degree_stats(n: int, edges: Sequence[Edge]) -> Tuple[int, int]:
    nbrs = adjacency(n, edges)
    degs = [len(x) for x in nbrs]
    return min(degs), max(degs)


# ---------------------------------------------------------------------------
# Spanning trees and the diameter/register frontier
# ---------------------------------------------------------------------------

def _is_tree(n: int, edges: Sequence[Edge]) -> bool:
    if len(edges) != n - 1:
        return False
    parent = list(range(n))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for u, v in edges:
        ru, rv = find(u), find(v)
        if ru == rv:
            return False
        parent[ru] = rv
    return True


def enumerate_spanning_trees(n: int, edges: Sequence[Edge], cap: int = 60000) -> List[Tuple[Edge, ...]]:
    edges = norm_edges(n, edges)
    if comb(len(edges), n - 1) > cap:
        raise ValueError("spanning-tree enumeration exceeds cap; use a special case")
    trees: List[Tuple[Edge, ...]] = []
    for comb_edges in combinations(edges, n - 1):
        if _is_tree(n, comb_edges):
            trees.append(tuple(comb_edges))
    return trees


def spanning_tree_count(n: int, edges: Sequence[Edge]) -> int:
    """Exact number of spanning trees via the Matrix-Tree theorem (Kirchhoff)."""
    nbrs = adjacency(n, edges)
    lap = [[Fraction(0) for _ in range(n)] for _ in range(n)]
    for u in range(n):
        lap[u][u] = Fraction(len(nbrs[u]))
        for v in nbrs[u]:
            lap[u][v] -= Fraction(1)
    minor = [row[: n - 1] for row in lap[: n - 1]]
    return int(_exact_det(minor))


def _exact_det(mat: List[List[Fraction]]) -> Fraction:
    n = len(mat)
    m = [row[:] for row in mat]
    sign = 1
    det = Fraction(1)
    for col in range(n):
        piv = None
        for r in range(col, n):
            if m[r][col] != 0:
                piv = r
                break
        if piv is None:
            return Fraction(0)
        if piv != col:
            m[col], m[piv] = m[piv], m[col]
            sign = -sign
        det *= m[col][col]
        inv = Fraction(1, 1) / m[col][col]
        for r in range(col + 1, n):
            if m[r][col] != 0:
                factor = m[r][col] * inv
                for c in range(col, n):
                    m[r][c] -= factor * m[col][c]
    return det * sign


def min_diameter_spanning_tree(n: int, edges: Sequence[Edge]) -> Dict[str, Any]:
    edges = norm_edges(n, edges)
    if n == 8 and len(edges) == 28:
        # K8: any star spanning tree has diameter 2; a tree on 8 >= 3 vertices
        # has diameter >= 2, so 2 is the exact minimum.
        star = tuple(sorted((0, i) for i in range(1, 8)))
        return {
            "min_diameter": 2,
            "witness": star,
            "max_degree": 7,
            "n_min_diameter_trees": None,
            "note": "K8 star spanning tree reaches the tree diameter lower bound 2; "
                    "tree count not enumerated (8^6 = 262144 by Cayley)",
        }
    trees = enumerate_spanning_trees(n, edges)
    best_d = None
    best: List[Tuple[Edge, ...]] = []
    for t in trees:
        d = diameter(n, t)
        if best_d is None or d < best_d:
            best_d, best = d, [t]
        elif d == best_d:
            best.append(t)
    best = sorted(best)
    witness = best[0]
    degs = [0] * n
    for u, v in witness:
        degs[u] += 1
        degs[v] += 1
    return {
        "min_diameter": best_d,
        "witness": witness,
        "max_degree": max(degs),
        "n_min_diameter_trees": len(best),
        "n_spanning_trees": len(trees),
    }


def diameter_register_frontier(n: int, edges: Sequence[Edge]) -> Dict[str, Any]:
    """Exact realized-subgraph diameter/register frontier for H <= G.

    Returns for each connected edge count e the minimum achievable effective
    diameter, and for each achievable diameter d the minimum edge count.
    Realized link registers are binary and one per supplied edge, so |E(H)|
    is also the number of link registers that must be installed and refreshed.
    """
    edges = norm_edges(n, edges)
    emax = len(edges)
    if emax > 14:
        # Complete graphs are the only >14-edge worlds used here.  For K_n:
        # any spanning tree has diameter >= 2; a star has diameter 2 and n-1
        # edges; a graph of diameter 1 is complete and needs all n(n-1)/2 edges.
        if emax != n * (n - 1) // 2:
            raise ValueError("frontier: dense non-complete graph not supported")
        by_edges = {e: 2 for e in range(n - 1, emax)}
        by_edges[emax] = 1
        by_diameter = {2: n - 1, 1: emax}
        return {
            "by_edges": {str(k): v for k, v in sorted(by_edges.items())},
            "by_diameter": {str(k): v for k, v in sorted(by_diameter.items())},
            "n_connected_by_edges": sorted(by_edges),
            "witness_by_diameter": {
                "2": sorted((0, i) for i in range(1, n)),
                "1": [list(e) for e in edges],
            },
            "note": "complete graph analytic frontier: star tree diameter 2 at n-1 "
                    "edges; complete realization diameter 1 at all edges",
        }
    by_edges: Dict[int, int] = {}
    witness_by_edges: Dict[int, Tuple[Edge, ...]] = {}
    by_diameter: Dict[int, int] = {}
    witness_by_diameter: Dict[int, Tuple[Edge, ...]] = {}
    for mask in range(1 << emax):
        sub = [edges[i] for i in range(emax) if (mask >> i) & 1]
        e = len(sub)
        if e < n - 1:
            continue
        if not is_connected(n, sub):
            continue
        d = diameter(n, sub)
        if e not in by_edges or d < by_edges[e]:
            by_edges[e] = d
            witness_by_edges[e] = tuple(sub)
        if d not in by_diameter or e < by_diameter[d]:
            by_diameter[d] = e
            witness_by_diameter[d] = tuple(sub)
    # close down: achievable diameter <= d
    ds = sorted(by_diameter)
    by_diameter_le: Dict[int, int] = {}
    best_e = None
    for d in range(min(ds), max(ds) + 1):
        if d in by_diameter:
            best_e = by_diameter[d] if best_e is None else min(best_e, by_diameter[d])
        if best_e is not None:
            by_diameter_le[d] = best_e
    return {
        "by_edges": {str(k): v for k, v in sorted(by_edges.items())},
        "by_diameter": {str(k): v for k, v in sorted(by_diameter.items())},
        "by_diameter_le": {str(k): v for k, v in sorted(by_diameter_le.items())},
        "witness_by_edges": {str(k): [list(x) for x in v] for k, v in sorted(witness_by_edges.items())},
        "witness_by_diameter": {str(k): [list(x) for x in v] for k, v in sorted(witness_by_diameter.items())},
    }


# ---------------------------------------------------------------------------
# Fault-tolerant (k+1)-vertex-connected realizations
# ---------------------------------------------------------------------------

def _is_kappa_vertex_connected(n: int, edges: Sequence[Edge], kappa: int) -> bool:
    """True iff removal of any < kappa vertices leaves the rest connected."""
    if kappa <= 1:
        return is_connected(n, edges)
    verts = list(range(n))
    for j in range(1, kappa):
        for removed in combinations(verts, j):
            rem = set(removed)
            keep = [v for v in verts if v not in rem]
            if len(keep) <= 1:
                continue
            idx = {v: i for i, v in enumerate(keep)}
            sub = [(idx[u], idx[v]) for (u, v) in edges if u not in rem and v not in rem]
            if not is_connected(len(keep), sub):
                return False
    return True


def min_edges_for_vertex_connectivity(n: int, edges: Sequence[Edge], kappa: int) -> Optional[int]:
    """Exact minimum |E(H)| over spanning H <= G with kappa(H) >= kappa.

    kappa = 1 is plain connectivity: n-1 edges iff G is connected.
    For kappa >= 2 the elementary degree-sum bound applies:
      kappa(H) >= kappa => delta(H) >= kappa => |E(H)| >= ceil(kappa*n/2).
    Complete graphs attain ceil(kappa*n/2) for 2 <= kappa < n (Harary 1962).
    For K_n with n <= 6 the value is checked by exact enumeration here.
    """
    edges = norm_edges(n, edges)
    if kappa <= 1:
        return (n - 1) if is_connected(n, edges) else None
    lower = (kappa * n + 1) // 2
    emax = len(edges)
    if emax == n * (n - 1) // 2:
        if n <= 6:
            found = _search_min_kappa(n, edges, kappa, lower)
            if found != lower:
                raise AssertionError(f"complete graph K{n}: kappa={kappa} found {found} != {lower}")
        return lower
    return _search_min_kappa(n, edges, kappa, lower)


def _search_min_kappa(n: int, edges: Sequence[Edge], kappa: int, lower: int) -> Optional[int]:
    emax = len(edges)
    for e in range(max(lower, n - 1), emax + 1):
        for sub in combinations(edges, e):
            if _is_kappa_vertex_connected(n, sub, kappa):
                return e
    return None


# ---------------------------------------------------------------------------
# Endogenous-link local-event world
# ---------------------------------------------------------------------------

class EndogenousWorld:
    """Finite one-site-write local-event world with endogenous link registers.

    Sites: signals 0..n-1 plus one binary register site per supplied edge.
    Constructive events (cost 1 each, one site written):
      install_e : enabled iff at least one endpoint of e is live; writes reg_e=1
      prop_{e,v}: enabled iff reg_e=1 and the other endpoint is live;
                  writes signal v := 1
    Damage events (used only to construct damaged states, never in repair):
      kill_v    : writes signal v := 0
      break_e   : writes reg_e := 0
    Organisation O: all n signal sites live AND the realized register graph
    (supplied edges whose register is 1) is connected on all n sites.
    """

    def __init__(self, name: str, n: int, edges: Sequence[Edge]):
        self.name = name
        self.n = n
        self.edges: List[Edge] = norm_edges(n, edges)
        self.r = len(self.edges)
        self.full_live = (1 << n) - 1
        self.full_reg = (1 << self.r) - 1
        self.edge_masks = [(1 << u) | (1 << v) for (u, v) in self.edges]

    # -- events ------------------------------------------------------------
    def event_names(self) -> List[str]:
        names = [f"install:{i}" for i in range(self.r)]
        for i, (u, v) in enumerate(self.edges):
            names.append(f"prop:{i}:{u}")
            names.append(f"prop:{i}:{v}")
        return names

    def event_cost(self, ev: str) -> int:
        return 1

    def apply(self, state: Tuple[int, int], ev: str) -> Optional[Tuple[int, int]]:
        live, reg = state
        kind, _, rest = ev.partition(":")
        if kind == "install":
            i = int(rest)
            if (live & self.edge_masks[i]) == 0:
                return None
            return (live, reg | (1 << i))
        if kind == "prop":
            i_s, _, v_s = rest.partition(":")
            i, v = int(i_s), int(v_s)
            u, w = self.edges[i]
            other = w if v == u else u
            if not (reg >> i) & 1:
                return None
            if not (live >> other) & 1:
                return None
            return (live | (1 << v), reg)
        if kind == "kill":
            v = int(rest)
            return (live & ~(1 << v), reg)
        if kind == "break":
            i = int(rest)
            return (live, reg & ~(1 << i))
        raise KeyError(ev)

    def realized_connected(self, reg: int) -> bool:
        sub = [self.edges[i] for i in range(self.r) if (reg >> i) & 1]
        return is_connected(self.n, sub)

    def is_goal(self, state: Tuple[int, int]) -> bool:
        live, reg = state
        return live == self.full_live and self.realized_connected(reg)

    def reg_mask(self, edges: Sequence[Edge]) -> int:
        lookup = {tuple(e): i for i, e in enumerate(self.edges)}
        mask = 0
        for e in edges:
            u, v = min(e), max(e)
            mask |= 1 << lookup[(u, v)]
        return mask

    # -- exact search ------------------------------------------------------
    def bfs_from_initial(self) -> Dict[str, Any]:
        start = (1, 0)  # one live seed, no installed geometry
        dist: Dict[Tuple[int, int], int] = {start: 0}
        parent: Dict[Tuple[int, int], Tuple[Tuple[int, int], str]] = {}
        q = deque([start])
        events = self.event_names()
        while q:
            st = q.popleft()
            for ev in events:
                nxt = self.apply(st, ev)
                if nxt is None or nxt == st:
                    continue
                if nxt not in dist:
                    dist[nxt] = dist[st] + 1
                    parent[nxt] = (st, ev)
                    q.append(nxt)
        goal_states = [st for st in dist if self.is_goal(st)]
        if not goal_states:
            raise AssertionError("no goal reachable")
        min_d = min(dist[s] for s in goal_states)
        min_goals = sorted(s for s in goal_states if dist[s] == min_d)
        # reconstruct one witness word
        st = min_goals[0]
        word: List[str] = []
        while st in parent:
            prev, ev = parent[st]
            word.append(ev)
            st = prev
        word.reverse()
        return {
            "min_formation_cost": min_d,
            "n_goal_states_at_min": len(min_goals),
            "min_goal_reg_masks": [s[1] for s in min_goals],
            "witness_word": word,
            "n_reachable_states": len(dist),
        }

    def repair_cost_table(self) -> Dict[Tuple[int, int], int]:
        """Exact min constructive events to reach O from every state.

        Constructive events only add live/reg bits (monotone), and O is
        upward-closed, so exact DP over states in descending popcount works.
        """
        nbits = self.n + self.r
        events = self.event_names()
        INF = 10 ** 9
        dist: Dict[Tuple[int, int], int] = {}
        states = list(range(1 << nbits))
        # enumeration order: descending popcount of live+reg
        def key(m: int) -> int:
            return bin(m).count("1")
        # iterate over all (live, reg) pairs in descending total popcount
        by_pop: List[List[Tuple[int, int]]] = [[] for _ in range(nbits + 1)]
        for live in range(1 << self.n):
            pl = bin(live).count("1")
            for reg in range(1 << self.r):
                by_pop[pl + bin(reg).count("1")].append((live, reg))
        for pop in range(nbits, -1, -1):
            for st in by_pop[pop]:
                if self.is_goal(st):
                    dist[st] = 0
                    continue
                best = INF
                for ev in events:
                    nxt = self.apply(st, ev)
                    if nxt is None or nxt == st:
                        continue
                    d = dist.get(nxt, INF)
                    if d + 1 < best:
                        best = d + 1
                dist[st] = best
        return dist

    def canonical_goal(self, mdst_edges: Sequence[Edge]) -> Tuple[int, int]:
        return (self.full_live, self.reg_mask(mdst_edges))


# ---------------------------------------------------------------------------
# Observation semantics (same trace convention as Round-2 B3)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Event:
    name: str
    reads: Tuple[int, ...]
    write: int
    rule: Callable[[Tuple[Any, ...], Any], Any]
    cost: int = 1


@dataclass
class OWorld:
    name: str
    n: int
    initial: State
    events: Dict[str, Event]
    protocols: Dict[str, Tuple[str, ...]]
    signal_sites: Tuple[int, ...]
    potential_links: Tuple[Tuple[int, int], ...]
    link_registers: Dict[Tuple[int, int], int]


def apply_raw_event(w: OWorld, state: State, name: str) -> Optional[State]:
    ev = w.events.get(name)
    if ev is None:
        return None
    vals = tuple(state[i] for i in ev.reads)
    new = ev.rule(vals, state[ev.write])
    if new is None:
        return None
    out = list(state)
    out[ev.write] = new
    return tuple(out)


def apply_action(w: OWorld, state: State, label: str) -> Optional[State]:
    seq = w.protocols.get(label)
    if seq is None:
        seq = (label,) if label in w.events else None
    if seq is None:
        return None
    cur: Optional[State] = state
    for nm in seq:
        if cur is None:
            return None
        cur = apply_raw_event(w, cur, nm)
    return cur


def action_cost(w: OWorld, label: str) -> Optional[int]:
    seq = w.protocols.get(label)
    if seq is None:
        seq = (label,) if label in w.events else None
    if seq is None:
        return None
    return sum(w.events[nm].cost for nm in seq)


def observation_projection(state: State, reads: Sequence[int]) -> Tuple[Any, ...]:
    return tuple(state[i] for i in reads)


def observation_trace(w: OWorld, state: State, word: Sequence[str], reads: Sequence[int]) -> Tuple[Tuple[str, Any], ...]:
    st: Optional[State] = state
    tr: List[Tuple[str, Any]] = [("obs", observation_projection(state, reads))]
    for label in word:
        if st is None:
            break
        nxt = apply_action(w, st, label)
        if nxt is None:
            tr.append(("disabled", label))
            break
        st = nxt
        tr.append(("obs", observation_projection(st, reads)))
    return tuple(tr)


def observation_equivalence(
    w1: OWorld, s1: State, w2: OWorld, s2: State,
    reads: Sequence[int], actions: Sequence[str],
) -> Dict[str, Any]:
    """Exact product-BFS trace equivalence over all finite words."""
    reads_t = tuple(reads)
    acts = tuple(sorted(set(actions)))
    if observation_projection(s1, reads_t) != observation_projection(s2, reads_t):
        return {"equivalent": False, "relation_size": 0, "witness_word": [], "minimal_depth": 0}
    start = (s1, s2)
    q: deque[Tuple[Tuple[State, State], Tuple[str, ...]]] = deque([(start, ())])
    seen = {start}
    while q:
        (a_st, b_st), word = q.popleft()
        for label in acts:
            na = apply_action(w1, a_st, label)
            nb = apply_action(w2, b_st, label)
            if (na is None) != (nb is None):
                return {"equivalent": False, "relation_size": len(seen),
                        "witness_word": list(word + (label,)), "minimal_depth": len(word) + 1}
            if na is None and nb is None:
                continue
            assert na is not None and nb is not None
            if observation_projection(na, reads_t) != observation_projection(nb, reads_t):
                return {"equivalent": False, "relation_size": len(seen),
                        "witness_word": list(word + (label,)), "minimal_depth": len(word) + 1}
            pair = (na, nb)
            if pair not in seen:
                seen.add(pair)
                q.append((pair, word + (label,)))
    return {"equivalent": True, "relation_size": len(seen), "witness_word": None, "minimal_depth": None}


def live_count(state: State) -> int:
    return sum(1 for v in state if v == 1)


def reachable_raw_states(w: OWorld) -> Set[State]:
    """Exact reachability under the world's declared raw event alphabet."""
    start = w.initial
    seen: Set[State] = {start}
    q: deque[State] = deque([start])
    names = sorted(w.events)
    while q:
        st = q.popleft()
        for nm in names:
            nxt = apply_raw_event(w, st, nm)
            if nxt is not None and nxt not in seen:
                seen.add(nxt)
                q.append(nxt)
    return seen


def shortest_raw_word(w: OWorld, start: State, target: State) -> Tuple[Optional[int], Optional[List[str]]]:
    """Shortest raw-event word from start to target (exact BFS), else (None, None)."""
    if start == target:
        return 0, []
    dist: Dict[State, int] = {start: 0}
    parent: Dict[State, Tuple[State, str]] = {}
    q: deque[State] = deque([start])
    names = sorted(w.events)
    while q:
        st = q.popleft()
        for nm in names:
            nxt = apply_raw_event(w, st, nm)
            if nxt is None or nxt in dist:
                continue
            dist[nxt] = dist[st] + 1
            parent[nxt] = (st, nm)
            if nxt == target:
                word: List[str] = []
                cur = target
                while cur != start:
                    prev, ev = parent[cur]
                    word.append(ev)
                    cur = prev
                word.reverse()
                return dist[target], word
            q.append(nxt)
    return None, None


def interleaved_reset_cycle_report(w: OWorld, target: State) -> Dict[str, Any]:
    """Computed single-site interleaved reset/repair cycle cost for ``target``.

    For every live site of ``target``, reset that site alone and compute the
    shortest raw-event repair word back to ``target`` by exact BFS.  A cycle
    in which each live site is reset once and repaired before the next reset
    costs the sum of these per-site costs; each reset live site must be
    written at least once after its last reset, so the lower bound is the
    number of live sites (one write per event).  If every single-site repair
    costs one event the lower and sequential-repair upper bounds coincide.
    """
    target = tuple(target)
    reach = reachable_raw_states(w)
    live_sites = [i for i, v in enumerate(target) if v == 1]
    costs: Dict[str, Optional[int]] = {}
    words: Dict[str, Optional[List[str]]] = {}
    for i in live_sites:
        damaged = list(target)
        damaged[i] = 0
        cost, word = shortest_raw_word(w, tuple(damaged), target)
        costs[str(i)] = cost
        words[str(i)] = word
    feasible = all(c is not None for c in costs.values())
    lower = len(live_sites)
    upper = sum(c for c in costs.values() if c is not None) if feasible else None
    return {
        "target_state": list(target),
        "target_reachable_from_initial": target in reach,
        "n_live_sites": lower,
        "single_reset_repair_costs": costs,
        "single_reset_repair_witness_words": words,
        "all_single_resets_repairable": feasible,
        "interleaved_reset_lower_bound_writes": lower,
        "sequential_immediate_repair_upper_bound_writes": upper,
        "exact_interleaved_cycle_writes": lower if (feasible and upper == lower) else None,
        "note": "each live site reset individually (interleaved) and repaired; "
                "lower bound is one write per reset live site",
    }


def _shortest_constructive_word_to_target(
    w: EndogenousWorld, start: Tuple[int, int], target: Tuple[int, int]
) -> Tuple[Optional[int], Optional[List[str]]]:
    """Exact BFS over constructive (install/prop) events from ``start`` to ``target``."""
    if start == target:
        return 0, []
    allowed = [ev for ev in w.event_names() if ev.startswith(("install:", "prop:"))]
    dist: Dict[Tuple[int, int], int] = {start: 0}
    parent: Dict[Tuple[int, int], Tuple[Tuple[int, int], str]] = {}
    q: deque[Tuple[int, int]] = deque([start])
    while q:
        st = q.popleft()
        for ev in allowed:
            nxt = w.apply(st, ev)
            if nxt is None or nxt == st or nxt in dist:
                continue
            dist[nxt] = dist[st] + 1
            parent[nxt] = (st, ev)
            if nxt == target:
                word: List[str] = []
                cur = target
                while cur != start:
                    prev, pev = parent[cur]
                    word.append(pev)
                    cur = prev
                word.reverse()
                return dist[target], word
            q.append(nxt)
    return None, None


def _shortest_constructive_word_to_goal(
    w: EndogenousWorld, start: Tuple[int, int]
) -> Tuple[Optional[int], Optional[List[str]]]:
    """Exact BFS over constructive events from ``start`` to the organisation predicate O."""
    if w.is_goal(start):
        return 0, []
    allowed = [ev for ev in w.event_names() if ev.startswith(("install:", "prop:"))]
    dist: Dict[Tuple[int, int], int] = {start: 0}
    parent: Dict[Tuple[int, int], Tuple[Tuple[int, int], str]] = {}
    q: deque[Tuple[int, int]] = deque([start])
    while q:
        st = q.popleft()
        for ev in allowed:
            nxt = w.apply(st, ev)
            if nxt is None or nxt == st or nxt in dist:
                continue
            dist[nxt] = dist[st] + 1
            parent[nxt] = (st, ev)
            if w.is_goal(nxt):
                word: List[str] = []
                cur = nxt
                while cur != start:
                    prev, pev = parent[cur]
                    word.append(pev)
                    cur = prev
                word.reverse()
                return dist[nxt], word
            q.append(nxt)
    return None, None


def realized_graph_distance(w: EndogenousWorld, state: Tuple[int, int], src: int, dst: int) -> Optional[int]:
    """Source-specific shortest-path distance d_H(src,dst) in the realized graph H(s).

    H(s) is the subgraph of supplied edges whose link register is 1 at
    ``state``.  This is a graph-metric quantity computed with registers frozen;
    it is not by itself the executable propagation distance from the state's
    live source set L(s), which allows any live source and, with install
    events enabled, supplied-but-uninstalled shortcuts.  Not a physical
    distance.
    """
    if src == dst:
        return 0
    reg = state[1]
    sub = [w.edges[i] for i in range(w.r) if (reg >> i) & 1]
    d = bfs_dist(w.n, adjacency(w.n, sub), src)
    return None if d[dst] < 0 else d[dst]


def live_source_set(w: EndogenousWorld, state: Tuple[int, int]) -> List[int]:
    """Current live signal sites L(s) = {u : live_u = 1}."""
    live, _reg = state
    return [u for u in range(w.n) if (live >> u) & 1]


def live_source_min_graph_distance(
    w: EndogenousWorld, state: Tuple[int, int], dst: int
) -> Optional[int]:
    """Return min_{u in L(s)} d_H(u,dst), or None if no live source reaches dst.

    This is the frozen-register prop-only propagation distance from the state's
    current live source set (any live source may originate propagation), not a
    source-specific graph distance unless that source is the nearest live one.
    """
    vals = []
    for u in live_source_set(w, state):
        d = realized_graph_distance(w, state, u, dst)
        if d is not None:
            vals.append(d)
    return min(vals) if vals else None


def shortest_event_word_to_live(
    w: EndogenousWorld, start: Tuple[int, int], dst: int,
    allowed_kinds: Sequence[str],
) -> Dict[str, Any]:
    """Exact BFS over events of ``allowed_kinds`` to make signal ``dst`` live.

    The BFS starts from the whole state ``start``, so its source set is the
    current live source set L(start): any live site may enable propagation.
    ``allowed_kinds`` is e.g. ``("install", "prop")`` for executable
    constructive distance (both event kinds cost 1) or ``("prop",)`` for the
    frozen-register prop-only distance.  For prop-only, when L(start) is
    nonempty the event count equals min_{u in L(start)} d_H(u,dst), not
    necessarily the source-specific d_H(u0,dst) for a chosen live u0.  Returns
    the minimum event count and a shortest witness word from ``start`` to any
    state with ``dst`` live.
    """
    if (start[0] >> dst) & 1:
        return {"reachable": True, "event_count": 0, "witness_word": [],
                "allowed_kinds": list(allowed_kinds)}
    allowed_set = set(allowed_kinds)
    allowed = [ev for ev in w.event_names() if ev.split(":")[0] in allowed_set]
    dist: Dict[Tuple[int, int], int] = {start: 0}
    parent: Dict[Tuple[int, int], Tuple[Tuple[int, int], str]] = {}
    q: deque[Tuple[int, int]] = deque([start])
    while q:
        st = q.popleft()
        for ev in allowed:
            nxt = w.apply(st, ev)
            if nxt is None or nxt == st or nxt in dist:
                continue
            dist[nxt] = dist[st] + 1
            parent[nxt] = (st, ev)
            if (nxt[0] >> dst) & 1:
                word: List[str] = []
                cur = nxt
                while cur != start:
                    prev, pev = parent[cur]
                    word.append(pev)
                    cur = prev
                word.reverse()
                return {"reachable": True, "event_count": dist[nxt],
                        "witness_word": word, "allowed_kinds": list(allowed_kinds)}
            q.append(nxt)
    return {"reachable": False, "event_count": None, "witness_word": None,
            "allowed_kinds": list(allowed_kinds)}


def complete5_damaged_constructive_distance() -> Dict[str, Any]:
    """Complete5 damaged path, unique live source {0}: realized 4, frozen 4, constructive 2.

    Start from the reachable five-register cycle realization A of the
    writable-break counterexample, break the register of supplied edge (0,4)
    (register index 3 in the sorted complete5 edge list), leaving the realized
    path 0-1-2-3-4, and damage signal sites 1..4 dead so only site 0 is live.
    The damaged state is reachable from the one-seed initial state by the
    9-event formation word followed by break:3, kill:1, kill:2, kill:3, kill:4.

    In this state L(s) = {0}, so the frozen-register prop-only distance to site
    4 equals the source-specific graph distance d_H(0,4) = 4; the executable
    constructive distance is 2 via install:3 (supplied edge (0,4)) and
    prop:3:4.  This is the install-shortcut failure mode.  The frozen-register
    equality here relies on the unique live source; it is NOT a general
    frozen-register condition (see complete5_live_source_set_counterexample,
    where L(s) = {0,3} and prop-only already costs 1 via prop:9:4 while
    d_H(0,4) = 4).
    """
    n, edges = world_specs5()["complete5"]
    w = EndogenousWorld("complete5", n, edges)
    cycle_edges = norm_edges(n, [(0, 1), (1, 2), (2, 3), (3, 4), (0, 4)])
    cycle_reg = w.reg_mask(cycle_edges)
    goal = (w.full_live, cycle_reg)
    d_form, form_word = _shortest_constructive_word_to_target(w, (1, 0), goal)
    assert d_form == 9 and form_word is not None
    break_idx = w.edges.index((0, 4))
    assert break_idx == 3
    damage_word = [f"break:{break_idx}"] + [f"kill:{v}" for v in range(1, n)]
    st = goal
    assert w.is_goal(st)
    for ev in damage_word:
        st = w.apply(st, ev)
        assert st is not None
    live, reg = st
    realized_edges = [list(w.edges[i]) for i in range(w.r) if (reg >> i) & 1]
    d_real = realized_graph_distance(w, st, 0, 4)
    assert live_source_set(w, st) == [0]
    assert live_source_min_graph_distance(w, st, 4) == 4
    frozen = shortest_event_word_to_live(w, st, 4, ("prop",))
    constructive = shortest_event_word_to_live(w, st, 4, ("install", "prop"))
    assert d_real == 4
    assert frozen["event_count"] == 4
    assert constructive["event_count"] == 2
    assert constructive["witness_word"] == ["install:3", "prop:3:4"]
    # the damaged state is reachable from the one-seed initial state
    replay = (1, 0)
    for ev in form_word + damage_word:
        replay = w.apply(replay, ev)
        assert replay is not None
    assert replay == st
    return {
        "world": "complete5",
        "n": n,
        "m_supplied_edges": len(edges),
        "source_goal_realization": "writable_damage_break_counterexample.networks.edge34_on_cycle",
        "source_goal_edges": [list(e) for e in cycle_edges],
        "formation_events_from_one_seed": d_form,
        "formation_witness_word": form_word,
        "damage_word_from_goal": damage_word,
        "reachable_from_initial": True,
        "reachable_from_initial_witness": form_word + damage_word,
        "damaged_state_live_bits": [1 if (live >> i) & 1 else 0 for i in range(n)],
        "damaged_state_live_sites": live_source_set(w, st),
        "damaged_state_register_mask": reg,
        "realized_edges": realized_edges,
        "realized_graph_distance_0_to_4": d_real,
        "graph_distance_from_live_source_set_to_4": live_source_min_graph_distance(w, st, 4),
        "frozen_register_prop_distance_0_to_4": frozen["event_count"],
        "frozen_register_witness_word": frozen["witness_word"],
        "executable_constructive_distance_0_to_4": constructive["event_count"],
        "executable_constructive_witness_word": constructive["witness_word"],
        "unique_live_source": True,
        "frozen_register_prop_equals_source_specific_graph_distance": bool(
            frozen["event_count"] == d_real),
        "frozen_prop_equality_reason": "L(s)={0} is a singleton live source, so "
                                      "min_{u in L(s)} d_H(u,4)=d_H(0,4)=4",
        "executable_constructive_changes_distance_via_install_shortcut": bool(
            constructive["event_count"] < d_real),
        "note": "Reachable damaged complete5 realization (five-register cycle A "
                "with register 3 / edge (0,4) broken, sites 1..4 damaged dead, "
                "only site 0 live, so L(s)={0}). Realized graph H(s) is the path "
                "0-1-2-3-4; d_H(0,4)=4 and the frozen-register prop-only "
                "distance from L(s) is 4 (unique live source), but executable "
                "constructive distance is 2 via install:3, prop:3:4. This shows "
                "install shortcuts break equality even when L(s) is a singleton; "
                "it does not show frozen registers alone are sufficient.",
    }


def complete5_live_source_set_counterexample() -> Dict[str, Any]:
    """Reachable complete5 path with live sites {0,3}: d_H(0,4)=4 but prop cost 1.

    Same reachable damaged five-register cycle A / realized path P_5 as
    complete5_damaged_constructive_distance, but damage only sites 1, 2 and 4
    dead so the live source set is L(s) = {0,3}.  Then:
      * source-specific graph distance d_H(0,4) = 4;
      * min_{u in L(s)} d_H(u,4) = d_H(3,4) = 1;
      * frozen-register (prop-only) distance from the state to a live site 4 is
        1 via prop:9:4 (register 9 is edge (3,4), already installed, and live
        site 3 is the enabler);
      * executable constructive distance is also 1 with witness ["prop:9:4"].
    Thus frozen registers alone are insufficient: the effective distance from
    the state depends on the whole current live source set L(s), not solely on
    frozen registers or a source-specific graph distance.
    """
    n, edges = world_specs5()["complete5"]
    w = EndogenousWorld("complete5", n, edges)
    cycle_edges = norm_edges(n, [(0, 1), (1, 2), (2, 3), (3, 4), (0, 4)])
    cycle_reg = w.reg_mask(cycle_edges)
    goal = (w.full_live, cycle_reg)
    d_form, form_word = _shortest_constructive_word_to_target(w, (1, 0), goal)
    assert d_form == 9 and form_word is not None
    break_idx = w.edges.index((0, 4))
    assert break_idx == 3
    damage_word = [f"break:{break_idx}", "kill:1", "kill:2", "kill:4"]
    st = goal
    assert w.is_goal(st)
    for ev in damage_word:
        st = w.apply(st, ev)
        assert st is not None
    live, reg = st
    assert live_source_set(w, st) == [0, 3]
    realized_edges = [list(w.edges[i]) for i in range(w.r) if (reg >> i) & 1]
    d_source = realized_graph_distance(w, st, 0, 4)
    d_live_min = live_source_min_graph_distance(w, st, 4)
    frozen = shortest_event_word_to_live(w, st, 4, ("prop",))
    constructive = shortest_event_word_to_live(w, st, 4, ("install", "prop"))
    assert d_source == 4
    assert d_live_min == 1
    assert frozen["event_count"] == 1
    assert frozen["witness_word"] == ["prop:9:4"]
    assert constructive["event_count"] == 1
    assert constructive["witness_word"] == ["prop:9:4"]
    assert w.apply(st, "prop:9:4") is not None
    # the damaged state is reachable from the one-seed initial state
    replay = (1, 0)
    for ev in form_word + damage_word:
        replay = w.apply(replay, ev)
        assert replay is not None
    assert replay == st
    return {
        "world": "complete5",
        "n": n,
        "m_supplied_edges": len(edges),
        "source_goal_realization": "writable_damage_break_counterexample.networks.edge34_on_cycle",
        "source_goal_edges": [list(e) for e in cycle_edges],
        "formation_events_from_one_seed": d_form,
        "formation_witness_word": form_word,
        "damage_word_from_goal": damage_word,
        "reachable_from_initial": True,
        "reachable_from_initial_witness": form_word + damage_word,
        "damaged_state_live_bits": [1 if (live >> i) & 1 else 0 for i in range(n)],
        "damaged_state_live_sites": live_source_set(w, st),
        "damaged_state_register_mask": reg,
        "realized_edges": realized_edges,
        "realized_graph_distance_0_to_4": d_source,
        "graph_distance_from_live_source_set_to_4": d_live_min,
        "nearest_live_source_for_target_4": 3,
        "frozen_register_prop_distance_live_set_to_4": frozen["event_count"],
        "frozen_register_witness_word": frozen["witness_word"],
        "executable_constructive_distance_live_set_to_4": constructive["event_count"],
        "executable_constructive_witness_word": constructive["witness_word"],
        "frozen_registers_alone_sufficient_for_source_specific_equality": False,
        "note": "Reachable damaged complete5 realization (five-register cycle A "
                "with register 3 / edge (0,4) broken, leaving realized path "
                "0-1-2-3-4; sites 1,2,4 killed, so live source set L(s)={0,3}). "
                "Source-specific graph distance d_H(0,4)=4, but min_{u in L(s)} "
                "d_H(u,4)=d_H(3,4)=1 and prop-only (frozen-register) distance "
                "from the state to a live site 4 is 1 via prop:9:4 (edge (3,4) "
                "already installed, live site 3 enables it); executable "
                "constructive distance is also 1. Frozen registers alone do not "
                "determine the state's effective propagation distance; the "
                "current live source set does.",
    }


def _reset_recovery_bfs(
    w: EndogenousWorld, target: Tuple[int, int],
    goal_fn: Callable[[Tuple[int, int]], bool], max_writes: int,
) -> Dict[str, Any]:
    """Exact Dijkstra over (live, reg, reset_mask) for an interleaved reset cycle.

    Start at ``target``.  The adversary resets each bit that is live in
    ``target`` at least once, one bit at a time (cost 0); resets are only
    applied to currently-live target bits and at most once per bit (repeating a
    reset cannot lower the number of writes and can be deleted).  A reset that
    would leave no live signal enabler is disallowed.  Constructive install/prop
    events cost 1 and may be interleaved arbitrarily.  Goal: ``reset_mask``
    covers every target-live bit and the current (live, reg) satisfies
    ``goal_fn``.
    """
    live_bits = ([(0, i) for i in range(w.n) if (target[0] >> i) & 1]
                 + [(1, i) for i in range(w.r) if (target[1] >> i) & 1])
    full_mask = (1 << len(live_bits)) - 1
    start = (target[0], target[1], 0)
    dist: Dict[Tuple[int, int, int], int] = {start: 0}
    parent: Dict[Tuple[int, int, int], Tuple[Tuple[int, int, int], str]] = {}
    heap: List[Tuple[int, Tuple[int, int, int]]] = [(0, start)]
    constructive = [ev for ev in w.event_names() if ev.startswith(("install:", "prop:"))]
    while heap:
        d, key = heappop(heap)
        if d != dist.get(key):
            continue
        live, reg, rm = key
        if rm == full_mask and goal_fn((live, reg)):
            actions: List[str] = []
            cur = key
            while cur in parent:
                prev, act = parent[cur]
                actions.append(act)
                cur = prev
            actions.reverse()
            return {
                "found": True,
                "writes": d,
                "witness_actions": actions,
                "n_states_explored": len(dist),
            }
        if d > max_writes:
            continue
        # adversary resets (cost 0)
        for k, (kind, idx) in enumerate(live_bits):
            if (rm >> k) & 1:
                continue
            if kind == 0:
                if not ((live >> idx) & 1):
                    continue
                nl = live & ~(1 << idx)
                if nl == 0:
                    continue  # keep at least one live signal enabler
                ns = (nl, reg, rm | (1 << k))
                label = f"reset:signal:{idx}"
            else:
                if not ((reg >> idx) & 1):
                    continue
                ns = (live, reg & ~(1 << idx), rm | (1 << k))
                label = f"reset:register:{idx}"
            if d < dist.get(ns, 10 ** 9):
                dist[ns] = d
                parent[ns] = (key, label)
                heappush(heap, (d, ns))
        # constructive writes (cost 1)
        for ev in constructive:
            nxt = w.apply((live, reg), ev)
            if nxt is None or nxt == (live, reg):
                continue
            ns = (nxt[0], nxt[1], rm)
            nd = d + 1
            if nd < dist.get(ns, 10 ** 9):
                dist[ns] = nd
                parent[ns] = (key, ev)
                heappush(heap, (nd, ns))
    return {"found": False, "writes": None, "witness_actions": None,
            "n_states_explored": len(dist)}


def reset_recovery_report(w: EndogenousWorld, target: Tuple[int, int]) -> Dict[str, Any]:
    """Exact reset-cycle costs: exact restoration vs organization-predicate recovery.

    The adversary resets every bit live in ``target`` at least once, interleaved
    with constructive writes.  ``exact_restoration_writes`` is the exact minimum
    number of constructive writes to end in ``target`` itself (lower bound
    n+e = number of live bits of target).  ``predicate_recovery_writes`` is the
    exact minimum to end in the organization predicate O (lower bound
    n+(n-1) = 2n-1 when all e>=n-1 realized registers are reset).  For a
    spanning tree (e=n-1) the two coincide at 2n-1; for e>n-1 they can differ.
    """
    live_bits = ([(0, i) for i in range(w.n) if (target[0] >> i) & 1]
                 + [(1, i) for i in range(w.r) if (target[1] >> i) & 1])
    m_live = len(live_bits)
    e_regs = sum(1 for kind, _ in live_bits if kind == 1)
    exact = _reset_recovery_bfs(w, target, lambda st: st == target, m_live)
    predicate = _reset_recovery_bfs(w, target, w.is_goal, m_live)
    exact_lower = m_live
    predicate_lower = w.n + (w.n - 1)
    return {
        "world": w.name,
        "n": w.n,
        "m_supplied_edges": w.r,
        "target_live_bits": [1 if (target[0] >> i) & 1 else 0 for i in range(w.n)],
        "target_register_mask": target[1],
        "target_register_count": e_regs,
        "target_edges": [list(w.edges[i]) for i in range(w.r) if (target[1] >> i) & 1],
        "target_goal_satisfied": w.is_goal(target),
        "n_initially_live_bits": m_live,
        "exact_restoration_lower_bound": exact_lower,
        "predicate_recovery_lower_bound": predicate_lower,
        "exact_restoration_writes": exact["writes"],
        "exact_restoration_witness_actions": exact["witness_actions"],
        "exact_restoration_matches_lower_bound": bool(
            exact["found"] and exact["writes"] == exact_lower),
        "predicate_recovery_writes": predicate["writes"],
        "predicate_recovery_witness_actions": predicate["witness_actions"],
        "predicate_recovery_matches_lower_bound": bool(
            predicate["found"] and predicate["writes"] == predicate_lower),
        "n_states_explored_exact": exact["n_states_explored"],
        "n_states_explored_predicate": predicate["n_states_explored"],
        "reset_semantics": "adversary resets each target-live bit at least once "
                           "one bit at a time (cost 0) interleaved with constructive "
                           "writes (cost 1), keeping at least one live signal "
                           "enabler; repeated resets of a bit are omitted because "
                           "they cannot reduce the write count",
    }


def writable_break_counterexample_complete5() -> Dict[str, Any]:
    """Same-cost, different-repair five-register networks on complete5.

    Two reachable goal states with exactly five realized link registers, both
    at exact construction distance 9 events from one live seed, require 0 vs 1
    constructive repair events after breaking supplied edge (3,4): the edge is
    a non-bridge on a cycle in the first realization (O still holds) and a
    bridge in the second (O fails).  Thus writable-damage repair is not
    geometry-invariant, refuting an unqualified geometry-idle claim.
    """
    n, edges = world_specs5()["complete5"]
    w = EndogenousWorld("complete5", n, edges)
    break_edge = (3, 4)
    bi = w.edges.index(break_edge)
    specs = {
        "edge34_on_cycle": [(0, 1), (1, 2), (2, 3), (3, 4), (0, 4)],
        "edge34_bridge": [(0, 1), (1, 2), (2, 3), (3, 4), (0, 3)],
    }
    start = (1, 0)
    nets: Dict[str, Any] = {}
    for name, es in specs.items():
        es_norm = norm_edges(n, es)
        reg = w.reg_mask(es_norm)
        target = (w.full_live, reg)
        goal = w.is_goal(target)
        d, word = _shortest_constructive_word_to_target(w, start, target)
        broken = w.apply(target, f"break:{bi}")
        assert broken is not None
        after_goal = w.is_goal(broken)
        repair_cost, repair_word = _shortest_constructive_word_to_goal(w, broken)
        remaining = [e for e in es_norm if e != break_edge]
        is_bridge = not is_connected(n, remaining)
        nets[name] = {
            "edges": [list(e) for e in es_norm],
            "register_count": bin(reg).count("1"),
            "register_mask": reg,
            "goal_satisfied": goal,
            "min_construction_events_from_one_seed": d,
            "formation_witness_word": word,
            "edge34_is_bridge": is_bridge,
            "goal_satisfied_after_break34": after_goal,
            "repair_events_after_break34": repair_cost,
            "repair_witness_word": repair_word,
        }
    repair_values = sorted({v["repair_events_after_break34"] for v in nets.values()})
    return {
        "world": "complete5",
        "n": n,
        "m_supplied_edges": len(w.edges),
        "break_edge": list(break_edge),
        "break_edge_index": bi,
        "networks": nets,
        "same_register_count": 5,
        "same_construction_cost_events": 9,
        "repair_event_values": repair_values,
        "distinction": "Two reachable five-register goal states on complete5, both "
                      "constructed in exactly 9 events from one live seed, require "
                      "0 vs 1 repair events after breaking supplied edge (3,4): the "
                      "edge lies on a cycle in one realization (non-bridge, O still "
                      "holds) and is a bridge in the other (O disconnects). Geometry "
                      "is not universally idle under writable damage.",
    }


def oworld_potential_hop_distance(w: OWorld, src: int, dst: int) -> Optional[int]:
    """Shortest-path hop distance on the declared potential link graph (schema only)."""
    nbrs: Dict[int, Set[int]] = {s: set() for s in w.signal_sites}
    for u, v in w.potential_links:
        nbrs.setdefault(u, set()).add(v)
        nbrs.setdefault(v, set()).add(u)
    if src == dst:
        return 0
    dist: Dict[int, int] = {src: 0}
    q: deque[int] = deque([src])
    while q:
        x = q.popleft()
        for y in sorted(nbrs.get(x, ())):
            if y not in dist:
                dist[y] = dist[x] + 1
                if y == dst:
                    return dist[y]
                q.append(y)
    return None


def _oworld_propagation_events(w: OWorld) -> List[str]:
    reg_sites = set(w.link_registers.values())
    return [nm for nm in sorted(w.events)
            if any(r in reg_sites for r in w.events[nm].reads)]


def _oworld_link_install_events(w: OWorld) -> List[str]:
    reg_sites = set(w.link_registers.values())
    return [nm for nm in sorted(w.events)
            if w.events[nm].write in reg_sites
            and not any(r in reg_sites for r in w.events[nm].reads)]


def oworld_executable_propagation_distance(w: OWorld, src: int, dst: int) -> Dict[str, Any]:
    """Executable propagation distance 0-1 BFS from live ``src`` to live ``dst``.

    Start state: one live signal seed at ``src``, all other signal sites dead,
    register sites as in ``w.initial`` (no supplied active geometry in these
    worlds).  Alphabet: declared link-install events (cost 0) and propagation
    events (cost 1), respecting each event's register-gating and live-enabler
    rules; set/reset/toggle events are excluded so the path cannot flip the
    destination directly.  The potential link-graph hop distance is reported
    separately and is never equated with this executable quantity.
    """
    if src == dst:
        return {
            "src": src, "dst": dst,
            "executable_propagation_events": 0,
            "witness_events": [],
            "witness_constructive_events": 0,
            "witness_propagation_event_count": 0,
            "potential_hop_distance": 0,
            "scope": "executable 0-1 BFS over link-install and propagation events",
        }
    reg_sites = set(w.link_registers.values())
    props = set(_oworld_propagation_events(w))
    installs = set(_oworld_link_install_events(w))
    allowed = sorted(props | installs)
    start_state = list(w.initial)
    for s in w.signal_sites:
        start_state[s] = 1 if s == src else 0
    start = tuple(start_state)
    INF = 10 ** 9
    dist: Dict[State, int] = {start: 0}
    parent: Dict[State, Tuple[State, str]] = {}
    q: deque[State] = deque([start])
    while q:
        st = q.popleft()
        for nm in allowed:
            nxt = apply_raw_event(w, st, nm)
            if nxt is None or nxt == st:
                continue
            wgt = 1 if nm in props else 0
            nd = dist[st] + wgt
            if nd < dist.get(nxt, INF):
                dist[nxt] = nd
                parent[nxt] = (st, nm)
                if wgt == 0:
                    q.appendleft(nxt)
                else:
                    q.append(nxt)
    live_targets = [st for st in dist if st[dst] == 1]
    if not live_targets:
        return {
            "src": src, "dst": dst,
            "executable_propagation_events": None,
            "witness_events": [],
            "witness_constructive_events": None,
            "witness_propagation_event_count": None,
            "potential_hop_distance": oworld_potential_hop_distance(w, src, dst),
            "scope": "executable 0-1 BFS over link-install and propagation events",
        }
    best_state = min(live_targets, key=lambda st: (dist[st], st))
    word: List[str] = []
    cur = best_state
    while cur in parent:
        prev, pev = parent[cur]
        word.append(pev)
        cur = prev
    word.reverse()
    return {
        "src": src,
        "dst": dst,
        "start_state": list(start),
        "executable_propagation_events": dist[best_state],
        "witness_events": word,
        "witness_constructive_events": len(word),
        "witness_propagation_event_count": sum(1 for nm in word if nm in props),
        "potential_hop_distance": oworld_potential_hop_distance(w, src, dst),
        "propagation_event_names": sorted(props),
        "link_install_event_names": sorted(installs),
        "scope": "exact 0-1 BFS over link-install (cost 0) and propagation (cost 1) "
                 "events from one live seed at src with no installed registers; "
                 "potential hop distance is schema metadata only",
    }


def oworld_pulse_summary(w: OWorld, label: str = "pulse") -> Dict[str, Any]:
    """Exact result and composition of one declared protocol action."""
    seq = w.protocols.get(label)
    if seq is None:
        return {"label": label, "exists": False}
    cur: Optional[State] = w.initial
    written: List[int] = []
    for nm in seq:
        if cur is None:
            break
        ev = w.events.get(nm)
        if ev is None:
            cur = None
            break
        written.append(ev.write)
        cur = apply_raw_event(w, cur, nm)
    final = apply_action(w, w.initial, label)
    reg_sites = set(w.link_registers.values())
    return {
        "label": label,
        "exists": True,
        "event_count": len(seq),
        "event_cost": action_cost(w, label),
        "final_state": None if final is None else list(final),
        "final_live_bits": None if final is None else live_count(final),
        "distinct_sites_written": sorted(set(written)),
        "n_distinct_sites_written": len(set(written)),
        "install_event_names": [nm for nm in seq if w.events[nm].write in reg_sites],
        "propagation_event_names": [nm for nm in seq
                                     if any(r in reg_sites for r in w.events[nm].reads)],
    }


def observer_world_summary(w: OWorld) -> Dict[str, Any]:
    """Computed reachability and resource summary for an observer world."""
    reach = reachable_raw_states(w)
    all_live = tuple([1] * w.n)
    max_live = max(live_count(s) for s in reach)
    witnesses = sorted(s for s in reach if live_count(s) == max_live)
    sites_written = sorted({ev.write for ev in w.events.values()})
    sites_ever_live = sorted({i for s in reach for i, val in enumerate(s) if val == 1})
    pulse = oworld_pulse_summary(w, "pulse")
    exec_prop = oworld_executable_propagation_distance(w, 0, 2)
    return {
        "n_sites": w.n,
        "n_signal_sites": len(w.signal_sites),
        "n_registers": len(w.link_registers),
        "reachable_state_count": len(reach),
        "all_live_state": list(all_live),
        "all_live_reachable": all_live in reach,
        "max_reachable_live_bits": max_live,
        "max_reachable_live_state_witness": list(witnesses[0]),
        "n_max_reachable_live_state_witnesses": len(witnesses),
        "sites_written_by_some_event": sites_written,
        "sites_ever_live": sites_ever_live,
        "potential_hop_distance_0_to_2": oworld_potential_hop_distance(w, 0, 2),
        "executable_propagation_distance_0_to_2": exec_prop["executable_propagation_events"],
        "executable_propagation_report_0_to_2": exec_prop,
        "pulse": pulse,
    }


def build_direct_relay_worlds() -> Dict[str, OWorld]:
    """Direct (1 register) vs hidden-relay (2 registers) endogenous worlds.

    Observer interface: read signal sites {0,2}; actions pulse, reset1, toggle.
    Propagation events require an active link register (and a live enabler);
    install events require at least one live endpoint, as in the endogenous
    model.  The relay world has one extra internal signal site and one extra
    register.  In the direct world site 1 is a declared signal site that no
    event writes, so its all-live state is unreachable; all reachability and
    maintenance claims are computed from the raw transition system.
    """
    def const(v: int):
        return lambda reads, old: v

    def propagate(reads, old):
        # reads = (link_register, live_enabler); writes the target live iff both are 1
        if reads[0] != 1 or reads[-1] != 1:
            return None
        return 1

    def install_if_live_endpoint(reads, old):
        return 1 if any(x == 1 for x in reads) else None

    def toggle(reads, old):
        return 1 - old

    direct = OWorld(
        name="direct",
        n=4,
        initial=(0, 0, 0, 0),
        events={
            "d_set0": Event("d_set0", (), 0, const(1), 1),
            "d_clear0": Event("d_clear0", (), 0, const(0), 1),
            "d_install": Event("d_install", (0, 2), 3, install_if_live_endpoint, 1),
            "d_prop": Event("d_prop", (3, 0), 2, propagate, 1),
            "d_reset": Event("d_reset", (), 2, const(0), 1),
            "d_toggle": Event("d_toggle", (), 2, toggle, 1),
        },
        protocols={
            "pulse": ("d_set0", "d_install", "d_prop"),
            "reset1": ("d_clear0", "d_reset"),
            "toggle": ("d_toggle",),
        },
        signal_sites=(0, 1, 2),
        potential_links=((0, 2),),
        link_registers={(0, 2): 3},
    )
    relay = OWorld(
        name="relay",
        n=5,
        initial=(0, 0, 0, 0, 0),
        events={
            "r_set0": Event("r_set0", (), 0, const(1), 1),
            "r_clear0": Event("r_clear0", (), 0, const(0), 1),
            "r_install_a": Event("r_install_a", (0, 1), 3, install_if_live_endpoint, 1),
            "r_install_b": Event("r_install_b", (1, 2), 4, install_if_live_endpoint, 1),
            "r_copy01": Event("r_copy01", (3, 0), 1, propagate, 1),
            "r_copy12": Event("r_copy12", (4, 1), 2, propagate, 1),
            "r_reset": Event("r_reset", (), 2, const(0), 1),
            "r_toggle": Event("r_toggle", (), 2, toggle, 1),
        },
        protocols={
            # r_install_b requires live endpoint site 1, so it follows r_copy01.
            "pulse": ("r_set0", "r_install_a", "r_copy01", "r_install_b", "r_copy12"),
            "reset1": ("r_clear0", "r_reset"),
            "toggle": ("r_toggle",),
        },
        signal_sites=(0, 1, 2),
        potential_links=((0, 1), (1, 2)),
        link_registers={(0, 1): 3, (1, 2): 4},
    )
    return {"direct": direct, "relay": relay}


# ---------------------------------------------------------------------------
# Exact stochastic maintenance chain
# ---------------------------------------------------------------------------

def chain_transitions(M: int, p: Fraction) -> List[List[Tuple[int, Fraction]]]:
    """Transitions of the declared maintenance chain on k = 0..M live bits.

    One step = one constructive event slot.  Each of the k live required bits
    independently decodes with probability p.  If at least one live bit
    remains after decoding, one dead bit is repaired (one-site write); if all
    k bits decoded, no live enabler remains, so k=0 is absorbing.
    """
    p = Fraction(p)
    q = 1 - p
    trans: List[List[Tuple[int, Fraction]]] = []
    for k in range(M + 1):
        if k == 0:
            trans.append([(0, Fraction(1))])
            continue
        acc: Dict[int, Fraction] = {}
        for j in range(k + 1):
            prob = Fraction(comb(k, j)) * (p ** j) * (q ** (k - j))
            if prob == 0:
                continue
            k2 = 0 if j == k else min(M, k - j + 1)
            acc[k2] = acc.get(k2, Fraction(0)) + prob
        trans.append(sorted(acc.items()))
    return trans


def _solve_exact(mat: List[List[Fraction]], rhs: List[Fraction]) -> List[Fraction]:
    n = len(rhs)
    aug = [mat[i][:] + [rhs[i]] for i in range(n)]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if aug[r][col] != 0:
                piv = r
                break
        if piv is None:
            raise ValueError("singular system")
        if piv != col:
            aug[col], aug[piv] = aug[piv], aug[col]
        inv = Fraction(1, 1) / aug[col][col]
        for c in range(col, n + 1):
            aug[col][c] *= inv
        for r in range(n):
            if r != col and aug[r][col] != 0:
                f = aug[r][col]
                for c in range(col, n + 1):
                    aug[r][c] -= f * aug[col][c]
    return [aug[i][n] for i in range(n)]


def expected_absorption_times(M: int, p: Fraction) -> List[Fraction]:
    """Exact expected steps to absorption at k=0 from every starting k."""
    trans = chain_transitions(M, p)
    # unknown t_1..t_M; t_0 = 0.  Equation: t_k - sum_{k'>=1} P t_k' = 1
    mat: List[List[Fraction]] = []
    rhs: List[Fraction] = []
    for k in range(1, M + 1):
        row = [Fraction(0)] * M
        row[k - 1] = Fraction(1)
        for k2, pr in trans[k]:
            if k2 >= 1:
                row[k2 - 1] -= pr
        mat.append(row)
        rhs.append(Fraction(1))
    sol = _solve_exact(mat, rhs)
    return [Fraction(0)] + sol


def expected_drift(M: int, p: Fraction) -> List[Fraction]:
    trans = chain_transitions(M, p)
    out: List[Fraction] = []
    for k in range(M + 1):
        d = Fraction(0)
        for k2, pr in trans[k]:
            d += pr * (k2 - k)
        out.append(d)
    return out


def interior_drift_formula(k: int, p: Fraction) -> Fraction:
    """Closed form for 1 <= k < M: D(k) = 1 - p*k - p**k."""
    p = Fraction(p)
    return 1 - p * k - p ** k


def top_drift_formula(M: int, p: Fraction) -> Fraction:
    """Closed form at full occupancy k = M: D(M) = 1 - p*M - p**M - (1-p)**M."""
    p = Fraction(p)
    return 1 - p * M - p ** M - (1 - p) ** M


def drift_difference_formula(k: int, M: int, p: Fraction) -> Fraction:
    """Exact D(k) - D(k+1) for 1 <= k <= M-1.

    For 1 <= k <= M-2 the interior formula gives p - p**k*(1-p).  At the
    k = M-1 boundary the full-occupancy correction contributes an extra
    (1-p)**M term: p - p**(M-1)*(1-p) + (1-p)**M.  Both are strictly positive.
    """
    p = Fraction(p)
    if k == M - 1:
        return p - p ** (M - 1) * (1 - p) + (1 - p) ** M
    return p - p ** k * (1 - p)


def capacity_k(p: Fraction) -> int:
    """Largest k >= 1 with p*k + p**k < 1 (0 if none).

    For interior states 1 <= k < M, D(k) > 0 iff k <= capacity_k(p).  The
    full state k = M is not covered by this interior formula: D(M) < 0 for
    every finite M and 0 < p < 1 (indeed D(M) <= -p**M by Bernoulli).
    """
    p = Fraction(p)
    k = 0
    while p * (k + 1) + p ** (k + 1) < 1:
        k += 1
    return k


def absorption_accessible_bound(M: int, p: Fraction) -> Fraction:
    """From any k >= 1, probability all k live bits decode in one step = p^k.

    (Used for the a.s. and finite-expectation statement in the note.)
    """
    return Fraction(p) ** M
