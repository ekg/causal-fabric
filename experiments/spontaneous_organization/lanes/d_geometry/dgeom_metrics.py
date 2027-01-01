"""Exact graph-operational metrics computed on behaviorally derived influence graphs.

All metrics are label-invariant functions of an undirected simple graph; none
reads externally supplied coordinates, metrics or graph names.  Exact integer
enumeration is used for n <= 16; for n = 64, global edge connectivity uses the
exact Stoer-Wagner algorithm, minimum boundary at m = 4 is exact over all
4-subsets, and ball profiles are exact BFS.
"""
from __future__ import annotations

from collections import deque
from itertools import combinations
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple


def undirected_neighbors(n: int, directed_edges: Iterable[Tuple[int, int]]) -> Tuple[Tuple[int, ...], ...]:
    adj: List[Set[int]] = [set() for _ in range(n)]
    for u, v in directed_edges:
        if u != v:
            adj[u].add(v)
            adj[v].add(u)
    return tuple(tuple(sorted(a)) for a in adj)


def edge_count(nbrs: Sequence[Sequence[int]]) -> int:
    return sum(len(a) for a in nbrs) // 2


def degree_sequence(nbrs: Sequence[Sequence[int]]) -> List[int]:
    return sorted(len(a) for a in nbrs)


def all_pairs_distances(n: int, nbrs: Sequence[Sequence[int]], max_distance: Optional[int] = None) -> List[List[int]]:
    out: List[List[int]] = []
    for s in range(n):
        dist = [-1] * n
        dist[s] = 0
        q: deque[int] = deque([s])
        while q:
            u = q.popleft()
            du = dist[u]
            if max_distance is not None and du >= max_distance:
                continue
            for v in nbrs[u]:
                if dist[v] == -1:
                    dist[v] = du + 1
                    q.append(v)
        out.append(dist)
    return out


def horizon_metrics(n: int, nbrs: Sequence[Sequence[int]]) -> Dict[str, Any]:
    dists = all_pairs_distances(n, nbrs)
    reachable_pairs = 0
    finite_dists: List[int] = []
    ecc: List[int] = []
    connected = True
    for i in range(n):
        if any(d < 0 for d in dists[i]):
            connected = False
        row_finite = [d for d in dists[i] if d >= 0]
        ecc.append(max(row_finite))
        finite_dists.extend(row_finite)
        reachable_pairs += len(row_finite)
    diameter = max(ecc) if ecc else 0
    radius = min(ecc) if ecc else 0
    # Ball profiles: mean/min/max number of sites within depth k.
    profiles: List[Dict[str, Any]] = []
    site_ball: List[List[int]] = []
    half_radii: List[int] = []
    for i in range(n):
        prof = [sum(1 for d in dists[i] if 0 <= d <= k) for k in range(diameter + 1)]
        site_ball.append(prof)
        # smallest k with |B_i(k)| >= ceil(n/2)
        target = (n + 1) // 2
        hr = next((k for k, val in enumerate(prof) if val >= target), None)
        if hr is not None:
            half_radii.append(hr)
    for k in range(diameter + 1):
        vals = [site_ball[i][k] for i in range(n)]
        num = sum(vals)
        profiles.append({
            "k": k,
            "mean_num": num, "mean_den": n,
            "mean": round(num / n, 4),
            "min": min(vals), "max": max(vals),
        })
    half_sorted = sorted(half_radii)
    return {
        "n": n,
        "connected": connected,
        "diameter": diameter,
        "radius": radius,
        "eccentricity_sequence": ecc,
        "mean_distance_num": sum(finite_dists),
        "mean_distance_den": n * (n - 1),
        "mean_distance": round(sum(finite_dists) / (n * (n - 1)), 4),
        "reachable_ordered_pairs": reachable_pairs,
        "ball_profiles": profiles,
        "ball_sizes_by_site": site_ball if n <= 16 else None,
        "half_occupation_radius_min": min(half_radii) if half_radii else None,
        "half_occupation_radius_max": max(half_radii) if half_radii else None,
        "half_occupation_radius_values_histogram": {str(v): half_sorted.count(v) for v in sorted(set(half_sorted))},
    }


def _boundary_of_mask(mask: int, adj_masks: Sequence[int], n: int) -> Tuple[int, int]:
    """Return (vertex boundary size, edge boundary size) for subset bitmask."""
    outside_mask = ((1 << n) - 1) ^ mask
    # vertex boundary = outside vertices adjacent to at least one inside vertex
    vmask = 0
    inside_nodes = mask
    while inside_nodes:
        lsb = inside_nodes & -inside_nodes
        i = lsb.bit_length() - 1
        vmask |= adj_masks[i] & outside_mask
        inside_nodes ^= lsb
    vbound = vmask.bit_count()
    # edge boundary = sum over inside nodes of outside neighbours
    ebound = 0
    inside_nodes = mask
    while inside_nodes:
        lsb = inside_nodes & -inside_nodes
        i = lsb.bit_length() - 1
        ebound += (adj_masks[i] & outside_mask).bit_count()
        inside_nodes ^= lsb
    return vbound, ebound


def exact_isoperimetry_profile(n: int, nbrs: Sequence[Sequence[int]]) -> List[Dict[str, Any]]:
    """Exact minimum vertex and edge boundary for each subset size m <= n/2.

    Enumerates all 2^n - 1 nonempty subsets of the n-site graph (n <= 16).
    """
    if n > 20:
        raise ValueError("full subset enumeration only for n <= 20")
    adj_masks = [0] * n
    for i, a in enumerate(nbrs):
        for j in a:
            adj_masks[i] |= 1 << j
    best_v: Dict[int, Tuple[int, int]] = {}
    best_e: Dict[int, Tuple[int, int]] = {}
    counts: Dict[int, int] = {}
    half = n // 2
    for mask in range(1, 1 << n):
        m = mask.bit_count()
        counts[m] = counts.get(m, 0) + 1
        if m > half:
            continue
        vb, eb = _boundary_of_mask(mask, adj_masks, n)
        if m not in best_v or vb < best_v[m][0]:
            best_v[m] = (vb, mask)
        if m not in best_e or eb < best_e[m][0]:
            best_e[m] = (eb, mask)
    rows = []
    for m in sorted(best_v):
        vmask = best_v[m][1]
        emask = best_e[m][1]
        rows.append({
            "m": m,
            "subsets_enumerated": counts[m],
            "min_vertex_boundary": best_v[m][0],
            "min_vertex_boundary_set": [i for i in range(n) if (vmask >> i) & 1],
            "min_edge_boundary": best_e[m][0],
            "min_edge_boundary_set": [i for i in range(n) if (emask >> i) & 1],
        })
    return rows


def min_isoperimetry_for_m(n: int, nbrs: Sequence[Sequence[int]], m: int) -> Dict[str, Any]:
    """Exact minimum boundary over all m-subsets (used for n=64, m=4)."""
    if m > n // 2:
        raise ValueError("use m <= n/2")
    adj_masks = [0] * n
    for i, a in enumerate(nbrs):
        for j in a:
            adj_masks[i] |= 1 << j
    best_v: Optional[Tuple[int, int]] = None
    best_e: Optional[Tuple[int, int]] = None
    total = 0
    for comb in combinations(range(n), m):
        mask = 0
        for i in comb:
            mask |= 1 << i
        total += 1
        vb, eb = _boundary_of_mask(mask, adj_masks, n)
        if best_v is None or vb < best_v[0]:
            best_v = (vb, mask)
        if best_e is None or eb < best_e[0]:
            best_e = (eb, mask)
    assert best_v is not None and best_e is not None
    return {
        "m": m,
        "subsets_enumerated": total,
        "min_vertex_boundary": best_v[0],
        "min_vertex_boundary_set": [i for i in range(n) if (best_v[1] >> i) & 1],
        "min_edge_boundary": best_e[0],
        "min_edge_boundary_set": [i for i in range(n) if (best_e[1] >> i) & 1],
    }


def _is_connected_after_removing(n: int, nbrs: Sequence[Sequence[int]], removed_mask: int) -> bool:
    remaining = [i for i in range(n) if not ((removed_mask >> i) & 1)]
    if len(remaining) <= 1:
        return True
    start = remaining[0]
    seen = {start}
    q: deque[int] = deque([start])
    while q:
        u = q.popleft()
        for v in nbrs[u]:
            if ((removed_mask >> v) & 1) == 0 and v not in seen:
                seen.add(v)
                q.append(v)
    return len(seen) == len(remaining)


def exact_vertex_connectivity(n: int, nbrs: Sequence[Sequence[int]]) -> int:
    if n <= 1:
        return 0
    if edge_count(nbrs) == n * (n - 1) // 2:
        return n - 1
    if not _is_connected_after_removing(n, nbrs, 0):
        return 0
    max_k = min(len(a) for a in nbrs)
    for k in range(1, max_k + 1):
        for comb in combinations(range(n), k):
            mask = 0
            for i in comb:
                mask |= 1 << i
            if not _is_connected_after_removing(n, nbrs, mask):
                return k
    return max_k


def exact_edge_connectivity_small(n: int, nbrs: Sequence[Sequence[int]]) -> int:
    """Exact global edge connectivity by enumerating all cuts (n <= 16)."""
    best = None
    full = (1 << n) - 1
    # fix vertex 0 on one side to avoid duplicate cuts
    for mask in range(1, full):
        if not (mask & 1):
            continue
        cut = 0
        for i in range(n):
            if (mask >> i) & 1:
                for j in nbrs[i]:
                    if not ((mask >> j) & 1):
                        cut += 1
        if best is None or cut < best:
            best = cut
    return 0 if best is None else best


def stoer_wagner_edge_connectivity(n: int, nbrs: Sequence[Sequence[int]]) -> int:
    """Exact global min cut for undirected weighted graph (Stoer-Wagner)."""
    if n <= 1:
        return 0
    INF = 10 ** 9
    w = [[0] * n for _ in range(n)]
    for i, a in enumerate(nbrs):
        for j in a:
            if i < j:
                w[i][j] += 1
                w[j][i] += 1
    vertices = list(range(n))
    best = INF
    while len(vertices) > 1:
        used: Set[int] = set()
        weights = {v: 0 for v in vertices}
        prev = -1
        for step in range(len(vertices)):
            sel = max((v for v in vertices if v not in used), key=lambda v: (weights[v], -v))
            if step == len(vertices) - 1:
                # sel is the last-added vertex; its connection weight is the cut of the merge phase
                best = min(best, weights[sel])
                for v in vertices:
                    if v != sel:
                        w[prev][v] += w[sel][v]
                        w[v][prev] = w[prev][v]
                vertices.remove(sel)
                break
            used.add(sel)
            prev = sel
            for v in vertices:
                if v not in used:
                    weights[v] += w[sel][v]
    return best


def edge_connectivity(n: int, nbrs: Sequence[Sequence[int]]) -> int:
    if n <= 16:
        return exact_edge_connectivity_small(n, nbrs)
    return stoer_wagner_edge_connectivity(n, nbrs)


def max_vertex_disjoint_paths_between_sets(
    n: int,
    nbrs: Sequence[Sequence[int]],
    start_set: Sequence[int],
    end_set: Sequence[int],
) -> int:
    """Exact max number of vertex-disjoint paths from start_set to end_set.

    Each start and end site has capacity 1; other sites capacity 1; paths may
    share only the super source/sink.  Implemented with Edmonds-Karp on a
    node-split directed network (n <= 16 use).
    """
    S = 2 * n
    T = 2 * n + 1
    N = 2 * n + 2
    cap: Dict[Tuple[int, int], int] = {}

    def add_edge(u: int, v: int, c: int) -> None:
        cap[(u, v)] = cap.get((u, v), 0) + c
        cap.setdefault((v, u), 0)

    for i in range(n):
        add_edge(2 * i, 2 * i + 1, 1)
    # undirected edges -> both directed arcs with large capacity
    for i, a in enumerate(nbrs):
        for j in a:
            if i < j:
                add_edge(2 * i + 1, 2 * j, n)
                add_edge(2 * j + 1, 2 * i, n)
    for s in start_set:
        add_edge(S, 2 * s, 1)
    for t in end_set:
        add_edge(2 * t + 1, T, 1)

    flow = 0
    while True:
        parent: Dict[int, Optional[int]] = {S: None}
        q: deque[int] = deque([S])
        found = False
        while q and not found:
            u = q.popleft()
            for v in range(N):
                if (u, v) in cap and cap[(u, v)] > 0 and v not in parent:
                    parent[v] = u
                    if v == T:
                        found = True
                        break
                    q.append(v)
        if not found:
            break
        # bottleneck
        v = T
        bottleneck = 10 ** 9
        while parent[v] is not None:
            u = parent[v]
            bottleneck = min(bottleneck, cap[(u, v)])
            v = u
        v = T
        while parent[v] is not None:
            u = parent[v]
            cap[(u, v)] -= bottleneck
            cap[(v, u)] = cap.get((v, u), 0) + bottleneck
            v = u
        flow += bottleneck
    return flow


def transport_profile(n: int, nbrs: Sequence[Sequence[int]]) -> Dict[str, Any]:
    horizon = horizon_metrics(n, nbrs)
    return {
        "n": n,
        "degree_sequence": degree_sequence(nbrs),
        "edge_count": edge_count(nbrs),
        "max_degree": max(len(a) for a in nbrs),
        "min_degree": min(len(a) for a in nbrs),
        "edge_connectivity_lambda": edge_connectivity(n, nbrs),
        "vertex_connectivity_kappa": exact_vertex_connectivity(n, nbrs) if n <= 16 else None,
        "diameter": horizon["diameter"],
        "radius": horizon["radius"],
        "mean_distance": horizon["mean_distance"],
        "ball_profiles": horizon["ball_profiles"],
        "half_occupation_radius_min": horizon["half_occupation_radius_min"],
        "half_occupation_radius_max": horizon["half_occupation_radius_max"],
        "half_occupation_radius_values_histogram": horizon["half_occupation_radius_values_histogram"],
        "sequential_write_lower_bound_events": max(0, n - 1),
    }
