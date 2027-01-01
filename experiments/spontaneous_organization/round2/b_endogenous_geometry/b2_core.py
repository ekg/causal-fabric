"""B2 necessary-geometry conditions: exact finite local-event and graph probes.

Self-contained exact implementation for Round 2 Program B, worker B2.

No primitive global clock, metric, lattice or physical geometry is assumed.
Two declared finite models are used:

1. ``nucleus`` — the Round-1 Lane-D base local-event rule family on a supplied
   potential graph (labelled an explicit specialization).  States are
   VACANT/RAW/SCAFFOLD/ROLE; events nucleate/grow/role/disrupt write exactly one
   site and read the declared neighbours.  We study exact writable-damage
   repair: damage sets selected organized sites to VACANT, repair uses only
   constructive local events (no further disrupt), and minimum event cost to
   re-reach the organization predicate is computed by exact BFS.
2. ``channel`` — a minimal local support model with protected endpoints:
   a site is VACANT or SCAFFOLD; ``grow_i`` writes SCAFFOLD at a vacant site
   with a scaffold neighbour; ``block_i`` (damage) sets a site BLOCKED, which
   no constructive event can overwrite.  Organization means a scaffold path
   between two declared terminals.  For blocked damage, persistence reduces
   exactly to s-t connectivity of G minus the blocked set; the minimum number
   of non-terminal blocked sites that breaks the channel is the minimum
   internal vertex separator, equal to the maximum number of internally
   vertex-disjoint paths (Menger/Diestel Thm 3.3.1).

Graph structure here is a declared specialization; no physical curvature,
dimension or metric claim is made.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from itertools import combinations
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

VACANT, RAW, SCAFFOLD, ROLE = 0, 1, 2, 3
BLOCKED = 4


# ---------------------------------------------------------------------------
# Undirected graph constructors (declared potential adjacency specialization)
# ---------------------------------------------------------------------------

def _norm(edges: Iterable[Tuple[int, int]], n: int) -> List[Tuple[int, int]]:
    out: Set[Tuple[int, int]] = set()
    for u, v in edges:
        if u == v:
            raise ValueError("self loop")
        if not (0 <= u < n and 0 <= v < n):
            raise ValueError("edge out of range")
        out.add((min(u, v), max(u, v)))
    return sorted(out)


def _path(n: int) -> Tuple[int, List[Tuple[int, int]]]:
    return n, [(i, i + 1) for i in range(n - 1)]


def _cycle(n: int) -> Tuple[int, List[Tuple[int, int]]]:
    return n, [(i, (i + 1) % n) for i in range(n)]


def _grid(rows: int, cols: int) -> Tuple[int, List[Tuple[int, int]]]:
    idx = lambda r, c: r * cols + c
    edges: List[Tuple[int, int]] = []
    for r in range(rows):
        for c in range(cols):
            if c + 1 < cols:
                edges.append((idx(r, c), idx(r, c + 1)))
            if r + 1 < rows:
                edges.append((idx(r, c), idx(r + 1, c)))
    return rows * cols, edges


def _star(n: int) -> Tuple[int, List[Tuple[int, int]]]:
    return n, [(0, i) for i in range(1, n)]


def _complete(n: int) -> Tuple[int, List[Tuple[int, int]]]:
    return n, [(i, j) for i in range(n) for j in range(i + 1, n)]


def _cube(d: int) -> Tuple[int, List[Tuple[int, int]]]:
    n = 1 << d
    edges = []
    for x in range(n):
        for bit in range(d):
            y = x ^ (1 << bit)
            if x < y:
                edges.append((x, y))
    return n, edges


def _wagner_m8() -> Tuple[int, List[Tuple[int, int]]]:
    edges = [(i, (i + 1) % 8) for i in range(8)]
    edges += [(i, i + 4) for i in range(4)]
    return 8, edges


WORLDS: Dict[str, Tuple[int, List[Tuple[int, int]]]] = {
    "path8": _path(8),
    "cycle8": _cycle(8),
    "grid2x4": _grid(2, 4),
    "star8": _star(8),
    "complete8": _complete(8),
    "cube_Q3": _cube(3),
    "wagner_M8": _wagner_m8(),
}
WORLD_NAMES = tuple(WORLDS)


def adjacency(n: int, edges: Sequence[Tuple[int, int]]) -> Tuple[Tuple[int, ...], ...]:
    adj: List[Set[int]] = [set() for _ in range(n)]
    for u, v in _norm(edges, n):
        adj[u].add(v)
        adj[v].add(u)
    return tuple(tuple(sorted(a)) for a in adj)


def graph_record(name: str) -> Dict[str, Any]:
    n, raw_edges = WORLDS[name]
    edges = _norm(raw_edges, n)
    nbrs = adjacency(n, edges)
    return {
        "name": name,
        "n": n,
        "edges": [list(e) for e in edges],
        "edge_count": len(edges),
        "neighbors": nbrs,
        "degree_sequence": sorted(len(a) for a in nbrs),
    }


# ---------------------------------------------------------------------------
# Exact graph metrics
# ---------------------------------------------------------------------------

def all_pairs_distances(n: int, nbrs: Sequence[Sequence[int]]) -> List[List[int]]:
    inf = n + 1
    D = [[inf] * n for _ in range(n)]
    for s in range(n):
        D[s][s] = 0
        q = deque([s])
        while q:
            u = q.popleft()
            for v in nbrs[u]:
                if D[s][v] == inf:
                    D[s][v] = D[s][u] + 1
                    q.append(v)
    return D


def diameter(n: int, nbrs: Sequence[Sequence[int]]) -> int:
    D = all_pairs_distances(n, nbrs)
    return max(max(row) for row in D)


def connected_after_deleting(n: int, nbrs: Sequence[Sequence[int]],
                             deleted: Set[int]) -> bool:
    keep = [v for v in range(n) if v not in deleted]
    if not keep:
        return False
    seen = {keep[0]}
    q = deque([keep[0]])
    while q:
        u = q.popleft()
        for v in nbrs[u]:
            if v not in deleted and v not in seen:
                seen.add(v)
                q.append(v)
    return len(seen) == len(keep)


def vertex_connectivity(n: int, nbrs: Sequence[Sequence[int]]) -> int:
    """Exact vertex connectivity: min vertices whose deletion disconnects.

    For K_n there is no disconnecting set, and the standard convention
    kappa(K_n)=n-1 is returned.
    """
    if not connected_after_deleting(n, nbrs, set()):
        return 0
    if all(len(nbrs[v]) == n - 1 for v in range(n)):
        return n - 1
    for k in range(1, n - 1):
        for S in combinations(range(n), k):
            if not connected_after_deleting(n, nbrs, set(S)):
                return k
    return n - 1


def balanced_boundaries(n: int, nbrs: Sequence[Sequence[int]]) -> Dict[str, Any]:
    """Exact minimum vertex and edge boundaries over |A| = n/2."""
    if n % 2:
        raise ValueError("balanced boundary requires even n")
    m = n // 2
    best_v: Optional[Tuple[int, Tuple[int, ...]]] = None
    best_e: Optional[Tuple[int, Tuple[int, ...]]] = None
    for A in combinations(range(n), m):
        As = set(A)
        B = [v for v in range(n) if v not in As]
        boundary = [v for v in B if any(u in As for u in nbrs[v])]
        ecount = sum(1 for v in A for u in nbrs[v] if u not in As)
        if best_v is None or (len(boundary), A) < (best_v[0], best_v[1]):
            best_v = (len(boundary), A)
        if best_e is None or (ecount, A) < (best_e[0], best_e[1]):
            best_e = (ecount, A)
    assert best_v is not None and best_e is not None
    return {
        "size": m,
        "min_vertex_boundary": best_v[0],
        "min_vertex_boundary_set": list(best_v[1]),
        "min_edge_boundary": best_e[0],
        "min_edge_boundary_set": list(best_e[1]),
    }


def ball_profile(n: int, nbrs: Sequence[Sequence[int]], max_r: Optional[int] = None) -> Dict[str, Any]:
    D = all_pairs_distances(n, nbrs)
    R = max(max(row) for row in D) if max_r is None else max_r
    means = []
    for r in range(R + 1):
        vals = [sum(1 for v in range(n) if D[s][v] <= r) for s in range(n)]
        means.append({"r": r, "mean": sum(vals) / len(vals), "min": min(vals), "max": max(vals)})
    return {"max_r": R, "profile": means}


def moore_bound(max_degree: int, diam: int) -> Optional[int]:
    """Moore bound 1 + Delta * sum_{i=0}^{D-1} (Delta-1)^i (Miller-Siran eq (1)).

    For Delta = 1 only D = 1 is meaningful; for Delta = 2 the formula is 2D+1.
    """
    if max_degree < 1:
        return None
    if max_degree == 1:
        return 2
    if max_degree == 2:
        return 2 * diam + 1
    return 1 + max_degree * sum((max_degree - 1) ** i for i in range(diam))


def min_internal_separator(n: int, nbrs: Sequence[Sequence[int]], s: int, t: int) -> Optional[int]:
    """Minimum X subset V\\{s,t} disconnecting s from t; None if s,t adjacent and
    cannot be disconnected by internal vertices (Menger's nonadjacent case)."""
    if s == t:
        raise ValueError("distinct terminals required")
    if t in nbrs[s]:
        # Adjacent terminals cannot be disconnected by deleting other vertices.
        return None
    others = [v for v in range(n) if v not in (s, t)]
    for k in range(0, len(others) + 1):
        for X in combinations(others, k):
            Xs = set(X)
            # BFS from s avoiding Xs
            seen = {s}
            q = deque([s])
            while q:
                u = q.popleft()
                for v in nbrs[u]:
                    if v in (s, t) or v not in Xs:
                        if v not in seen:
                            seen.add(v)
                            q.append(v)
            if t not in seen:
                return k
    return None


def max_internal_disjoint_paths(n: int, nbrs: Sequence[Sequence[int]], s: int, t: int) -> int:
    """Exact max internally vertex-disjoint s-t paths via unit vertex-capacity flow.

    Vertex splitting: v_in -> v_out capacity 1 for v not in {s,t}; s,t capacity
    high (n).  Undirected edge {u,v} becomes arcs u_out->v_in and v_out->u_in
    capacity n.  Edmonds-Karp on integer capacities; exact for small n.
    """
    if s == t:
        raise ValueError("distinct terminals required")
    # node ids: in(v)=2v, out(v)=2v+1; source=out(s), sink=in(t)
    N = 2 * n
    cap = [[0] * N for _ in range(N)]

    def add(u: int, v: int, c: int) -> None:
        cap[u][v] += c

    big = n
    for v in range(n):
        c = big if v in (s, t) else 1
        add(2 * v, 2 * v + 1, c)
    for u in range(n):
        for v in nbrs[u]:
            if u < v:
                add(2 * u + 1, 2 * v, big)
                add(2 * v + 1, 2 * u, big)
    source, sink = 2 * s + 1, 2 * t
    flow = 0
    while True:
        parent = [-1] * N
        parent[source] = source
        q = deque([source])
        while q and parent[sink] == -1:
            u = q.popleft()
            for v in range(N):
                if parent[v] == -1 and cap[u][v] > 0:
                    parent[v] = u
                    q.append(v)
        if parent[sink] == -1:
            break
        # find bottleneck
        b = big
        v = sink
        while v != source:
            u = parent[v]
            b = min(b, cap[u][v])
            v = u
        v = sink
        while v != source:
            u = parent[v]
            cap[u][v] -= b
            cap[v][u] += b
            v = u
        flow += b
    return flow


def menger_records(n: int, nbrs: Sequence[Sequence[int]]) -> Dict[str, Any]:
    """For every nonadjacent terminal pair: min internal separator vs max disjoint paths."""
    pairs = []
    for s in range(n):
        for t in range(s + 1, n):
            if t in nbrs[s]:
                continue
            sep = min_internal_separator(n, nbrs, s, t)
            disjoint = max_internal_disjoint_paths(n, nbrs, s, t)
            pairs.append({"s": s, "t": t, "separator": sep, "disjoint_paths": disjoint,
                          "menger_equal": sep == disjoint})
    seps = [p["separator"] for p in pairs if p["separator"] is not None]
    return {
        "nonadjacent_pairs": pairs,
        "all_menger_equal": all(p["menger_equal"] for p in pairs),
        "min_separator_over_nonadjacent_pairs": min(seps) if seps else None,
        "separator_histogram": {str(k): sum(1 for p in pairs if p["separator"] == k)
                                for k in sorted(set(seps))},
    }


def horizon_check(n: int, nbrs: Sequence[Sequence[int]]) -> Dict[str, Any]:
    """Exact min grow events from a single scaffold seed at s to scaffold at t.

    Model: VACANT/SCAFFOLD only; grow_i writes SCAFFOLD at vacant i iff an
    adjacent site is SCAFFOLD.  Exact BFS over 2^n states.
    """
    D = all_pairs_distances(n, nbrs)
    mismatches = []
    max_events = 0
    for s in range(n):
        start = 1 << s
        # BFS over scaffold subsets reachable by grow
        dist = {start: 0}
        q = deque([start])
        while q:
            mask = q.popleft()
            d = dist[mask]
            for i in range(n):
                if mask >> i & 1:
                    continue
                if any(mask >> j & 1 for j in nbrs[i]):
                    nm = mask | (1 << i)
                    if nm not in dist:
                        dist[nm] = d + 1
                        q.append(nm)
        for t in range(n):
            got = min((d for mask, d in dist.items() if (mask >> t) & 1), default=None)
            if got != D[s][t]:
                mismatches.append({"s": s, "t": t, "got": got, "distance": D[s][t]})
            max_events = max(max_events, got if got is not None else -1)
    return {
        "all_pairs_equal_shortest_path_distance": len(mismatches) == 0,
        "mismatches": mismatches,
        "max_events_over_pairs": max_events,
        "equals_diameter": max_events == diameter(n, nbrs),
    }


# ---------------------------------------------------------------------------
# Model 1: nucleus finite local-event world (Lane-D base family)
# ---------------------------------------------------------------------------

def _neighbors_lists(name: str) -> Tuple[int, Tuple[Tuple[int, ...], ...]]:
    rec = graph_record(name)
    return rec["n"], rec["neighbors"]


def build_nucleus_info(name: str) -> Dict[str, Any]:
    """Canonical raw pair, goal witness and organized site set for a world.

    Returns a light dict (not a class) sufficient for the exact damage study.
    """
    n, nbrs = _neighbors_lists(name)
    nbr_sets = [set(x) for x in nbrs]

    prep = None
    for a in range(n):
        for b in range(a + 1, n):
            common = sorted((nbr_sets[a] & nbr_sets[b]) - {a, b})
            if common:
                prep = (a, b, common[0])
                break
        if prep:
            break
    if prep is None:
        raise ValueError(f"no valid raw pair in {name}")
    a, b, c = prep
    state = [VACANT] * n
    state[a] = RAW
    state[b] = RAW

    def apply_nucleus(st: Sequence[int], ev: str) -> Optional[Tuple[int, ...]]:
        kind, idx = ev.split("_")
        i = int(idx)
        old = st[i]
        reads = [st[j] for j in nbrs[i]]
        if kind == "nucleate":
            if old == VACANT and sum(1 for v in reads if v == RAW) >= 2:
                out = list(st); out[i] = SCAFFOLD; return tuple(out)
            return None
        if kind == "grow":
            if old in (VACANT, RAW) and any(v == SCAFFOLD for v in reads):
                out = list(st); out[i] = SCAFFOLD; return tuple(out)
            return None
        if kind == "role":
            if old in (VACANT, RAW) and any(v in (SCAFFOLD, ROLE) for v in reads):
                out = list(st); out[i] = ROLE; return tuple(out)
            return None
        if kind == "disrupt":
            out = list(st); out[i] = VACANT; return tuple(out)
        raise ValueError(ev)

    events = [f"{kind}_{i}" for i in range(n)
              for kind in ("nucleate", "grow", "role", "disrupt")]

    def goal(st: Sequence[int]) -> bool:
        return sum(1 for v in st if v == SCAFFOLD) >= 3 and sum(1 for v in st if v == ROLE) >= 2

    # Build canonical 5-event witness: nucleate_c, grow_a, grow_b, role_x, role_y
    base_events = [f"nucleate_{c}", f"grow_{a}", f"grow_{b}"]
    st = tuple(state)
    for ev in base_events:
        nxt = apply_nucleus(st, ev)
        if nxt is None:
            raise RuntimeError(f"base witness disabled: {ev} in {name}")
        st = nxt
    organized = [i for i, v in enumerate(st) if v in (SCAFFOLD, ROLE)]
    vacants = [i for i, v in enumerate(st) if v == VACANT]
    chosen = None
    for x in vacants:
        sx = apply_nucleus(st, f"role_{x}")
        if sx is None:
            continue
        for y in vacants:
            if y == x:
                continue
            sy = apply_nucleus(sx, f"role_{y}")
            if sy is not None and goal(sy):
                chosen = (x, y)
                break
        if chosen:
            break
    if chosen is None:
        raise RuntimeError(f"no 5-event goal witness in {name}")
    x, y = chosen
    word = base_events + [f"role_{x}", f"role_{y}"]
    for ev in (f"role_{x}", f"role_{y}"):
        nxt = apply_nucleus(st, ev)
        assert nxt is not None
        st = nxt
    assert goal(st)
    scaffold_sites = [i for i, v in enumerate(st) if v == SCAFFOLD]
    role_sites = [i for i, v in enumerate(st) if v == ROLE]
    return {
        "name": name,
        "n": n,
        "neighbors": nbrs,
        "prep": {"a": a, "b": b, "c": c},
        "goal_word": word,
        "goal_state": list(st),
        "organized_sites": scaffold_sites + role_sites,
        "scaffold_sites": scaffold_sites,
        "role_sites": role_sites,
        "apply_nucleus": apply_nucleus,
        "events_constructive": [f"{kind}_{i}" for kind in ("nucleate", "grow", "role")
                                for i in range(n)],
        "goal": goal,
    }


def min_constructive_repair_cost(info: Dict[str, Any], damaged_state: Tuple[int, ...],
                                 max_states: int = 200_000) -> Optional[int]:
    """Exact BFS over monotone constructive events (no disrupt) to goal predicate."""
    n = info["n"]
    goal = info["goal"]
    apply_nucleus = info["apply_nucleus"]
    events = info["events_constructive"]
    if goal(damaged_state):
        return 0
    parent: Dict[Tuple[int, ...], Optional[Tuple[int, ...]]] = {damaged_state: None}
    dist: Dict[Tuple[int, ...], int] = {damaged_state: 0}
    q = deque([damaged_state])
    while q:
        st = q.popleft()
        d = dist[st]
        for ev in events:
            nxt = apply_nucleus(st, ev)
            if nxt is None or nxt in parent:
                continue
            parent[nxt] = st
            dist[nxt] = d + 1
            if goal(nxt):
                return d + 1
            if len(parent) > max_states:
                raise RuntimeError("repair BFS cap exceeded")
            q.append(nxt)
    return None


def writable_damage_study(name: str) -> Dict[str, Any]:
    info = build_nucleus_info(name)
    n = info["n"]
    organized = info["organized_sites"]
    scaffold_sites = set(info["scaffold_sites"])
    goal_state = tuple(info["goal_state"])
    rows = []
    by_size: Dict[int, Dict[str, Any]] = {}
    for size in range(1, len(organized) + 1):
        costs = []
        unrecoverable = []
        for D in combinations(organized, size):
            st = list(goal_state)
            for i in D:
                st[i] = VACANT
            cost = min_constructive_repair_cost(info, tuple(st))
            if cost is None:
                unrecoverable.append(list(D))
            else:
                costs.append(cost)
                rows.append({"damage": list(D), "size": size, "min_repair_cost": cost})
        by_size[size] = {
            "total": len(list(combinations(organized, size))),
            "recoverable": len(costs),
            "unrecoverable": len(unrecoverable),
            "min_repair_cost_min": min(costs) if costs else None,
            "min_repair_cost_max": max(costs) if costs else None,
            "unrecoverable_sets": unrecoverable,
        }
    min_unrecoverable = None
    for size in sorted(by_size):
        if by_size[size]["unrecoverable"] > 0:
            min_unrecoverable = size
            break
    # Is every recoverable set repaired in exactly |D| events?
    costs_equal_size = all(r["min_repair_cost"] == r["size"] for r in rows)
    # Unrecoverable sets should be exactly those containing all scaffold sites.
    def is_all_scaffold(D: Iterable[int]) -> bool:
        return scaffold_sites.issubset(set(D))
    unrecoverable_matches_scaffold_cover = True
    for size, rec in by_size.items():
        for D in rec["unrecoverable_sets"]:
            if not is_all_scaffold(D):
                unrecoverable_matches_scaffold_cover = False
        # all subsets containing all scaffolds must be unrecoverable
        for D in combinations(organized, size):
            if is_all_scaffold(D):
                if list(D) not in rec["unrecoverable_sets"]:
                    unrecoverable_matches_scaffold_cover = False
    return {
        "name": name,
        "n": n,
        "scaffold_sites": sorted(scaffold_sites),
        "role_sites": sorted(info["role_sites"]),
        "organized_sites": sorted(organized),
        "goal_state": list(goal_state),
        "by_damage_size": {str(k): v for k, v in by_size.items()},
        "min_unrecoverable_damage_size": min_unrecoverable,
        "every_recoverable_cost_equals_damage_size": costs_equal_size,
        "unrecoverable_exactly_scaffold_supersets": unrecoverable_matches_scaffold_cover,
        "deficit_factor": n - len(organized),
    }


# ---------------------------------------------------------------------------
# Full per-world record
# ---------------------------------------------------------------------------

def world_analysis(name: str) -> Dict[str, Any]:
    rec = graph_record(name)
    n, nbrs = rec["n"], rec["neighbors"]
    D = all_pairs_distances(n, nbrs)
    diam = max(max(row) for row in D)
    max_deg = max(rec["degree_sequence"])
    return {
        "name": name,
        "n": n,
        "edges": rec["edges"],
        "edge_count": rec["edge_count"],
        "degree_sequence": rec["degree_sequence"],
        "min_degree": min(rec["degree_sequence"]),
        "max_degree": max_deg,
        "diameter": diam,
        "vertex_connectivity": vertex_connectivity(n, nbrs),
        "balanced_boundaries": balanced_boundaries(n, nbrs),
        "ball_profile": ball_profile(n, nbrs),
        "moore_bound": moore_bound(max_deg, diam),
        "moore_holds": n <= (moore_bound(max_deg, diam) or 0),
        "menger": menger_records(n, nbrs),
        "horizon": horizon_check(n, nbrs),
        "nucleus_writable_damage": writable_damage_study(name),
    }


def all_analyses() -> Dict[str, Any]:
    return {"worlds": {name: world_analysis(name) for name in WORLD_NAMES}}


if __name__ == "__main__":
    import json
    print(json.dumps(all_analyses(), indent=2)[:4000])
