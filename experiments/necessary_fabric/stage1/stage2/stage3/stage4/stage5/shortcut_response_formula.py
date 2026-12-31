"""Stage-5 exact one-shortcut response formula for arbitrary finite directed graphs."""
from __future__ import annotations
from collections import deque
from typing import Any, Dict, List, Optional, Tuple


def all_directed_edges(n: int) -> List[Tuple[int, int]]:
    return [(u, v) for u in range(n) for v in range(n) if u != v]


def bfs(n: int, mask: int, edges: List[Tuple[int, int]], src: int) -> List[Optional[int]]:
    adj = [[] for _ in range(n)]
    for idx, (u, v) in enumerate(edges):
        if (mask >> idx) & 1:
            adj[u].append(v)
    dist: List[Optional[int]] = [None] * n
    dist[src] = 0
    q = deque([src])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if dist[v] is None:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def formula_new_dist(ds: Optional[int], dt: Optional[int]) -> Optional[int]:
    # Base route vs one shortcut s->t followed by shortest t->v route.
    cand = None if dt is None else 1 + dt
    if ds is None:
        return cand
    if cand is None:
        return ds
    return min(ds, cand)


def formula_delta(n: int, ds: List[Optional[int]], dt: List[Optional[int]]) -> int:
    delta = 0
    for v in range(n):
        if ds[v] is None:
            continue
        nd = formula_new_dist(ds[v], dt[v])
        if nd is not None:
            delta += ds[v] - nd
    return delta


def build_study() -> Dict[str, Any]:
    total_distance_checks = 0
    total_source_target_checks = 0
    violations = []
    max_delta = 0
    max_witness = None
    graph_counts = []
    for n in (2, 3, 4):
        edges = all_directed_edges(n)
        graphs = 1 << len(edges)
        graph_counts.append({"n": n, "edges": len(edges), "graphs": graphs})
        for mask in range(graphs):
            dist = [bfs(n, mask, edges, s) for s in range(n)]
            for s in range(n):
                for t in range(n):
                    if t == s:
                        continue
                    tidx = edges.index((s, t))
                    mask2 = mask | (1 << tidx)
                    actual = bfs(n, mask2, edges, s)
                    for v in range(n):
                        expected = formula_new_dist(dist[s][v], dist[t][v])
                        total_distance_checks += 1
                        if actual[v] != expected:
                            violations.append({"n": n, "mask": mask, "s": s, "t": t, "v": v, "expected": expected, "actual": actual[v]})
                    total_source_target_checks += 1
                    delta = formula_delta(n, dist[s], dist[t])
                    if delta > max_delta:
                        max_delta = delta
                        max_witness = {"n": n, "mask": mask, "source": s, "target": t, "delta": delta}
    # Structured family checks
    structured = {}
    def check_family(name: str, n: int, edges: List[Tuple[int, int]], s: int, t: int):
        # add shortcut if not present
        mask = 0
        for i, e in enumerate(edges):
            if e in edges:
                mask |= (1 << i)
        # build complete edge universe for formula
        universe = all_directed_edges(n)
        idx_map = {e: i for i, e in enumerate(universe)}
        m = 0
        for e in edges:
            m |= (1 << idx_map[e])
        m2 = m | (1 << idx_map[(s, t)])
        ds = bfs(n, m, universe, s); dt = bfs(n, m, universe, t)
        actual = bfs(n, m2, universe, s)
        expected = [formula_new_dist(ds[v], dt[v]) for v in range(n)]
        delta = sum((ds[v] - actual[v] for v in range(n) if ds[v] is not None and actual[v] is not None), 0)
        structured[name] = {"n": n, "source": s, "target": t, "delta": delta, "formula_matches": actual == expected}
    check_family("ring6_0_3", 6, [(i, (i + 1) % 6) for i in range(6)], 0, 3)
    check_family("ring8_0_4", 8, [(i, (i + 1) % 8) for i in range(8)], 0, 4)
    check_family("path6_0_5", 6, [(i, i + 1) for i in range(5)], 0, 5)
    check_family("star6_1_2", 6, [(0, i) for i in range(1, 6)] + [(i, 0) for i in range(1, 6)], 1, 2)
    return {
        "study": "exact_single_shortcut_distance_formula_all_directed_graphs",
        "theorem_statement": "For every finite simple directed graph, source s, target t != s, adding directed shortcut s->t yields d_new(s,v)=min(d(s,v), 1+d(t,v)) for every v (extended with infinities), and source distance-sum reduction Delta=sum_{v from s reachable} max(0, d(s,v)-1-d(t,v)).",
        "proof_sketch": "Any path in the augmented graph either uses no shortcut (>= d(s,v)) or first uses s->t and then a shortest t->v path (>=1+d(t,v)); a shortest path uses at most one shortcut since a second shortcut revisits s and can be shortened. Taking min gives the identity; summing positive reductions gives Delta.",
        "exhaustive_checks": {
            "n_values": [2, 3, 4],
            "graphs_per_n": graph_counts,
            "source_target_checks": total_source_target_checks,
            "vertex_distance_checks": total_distance_checks,
            "violations": violations,
            "violation_count": len(violations),
            "max_delta_n_le_4": max_delta,
            "max_delta_witness": max_witness,
        },
        "corollary_eccentricity_le_2": "If finite source eccentricity<=2, then for v != t, d(t,v)>=1, so 1+d(t,v)>=2>=d(s,v), no drop; only v=t can drop from2 to1; hence Delta<=1 (matches Stage-4 exhaustive cap-1 theorem).",
        "structured_families": structured,
        "scope": "Exact one-shortcut identity for finite directed graphs; general dynamic/multiple-shortcut/adaptive shared-fabric response laws remain open/scoped.",
    }
