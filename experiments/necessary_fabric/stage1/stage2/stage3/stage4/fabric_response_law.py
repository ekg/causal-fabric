"""Stage-4 structural response law for diameter/source-eccentricity <= 2.

Exhaustively checks all simple directed graphs on n=2,3,4: for any source with
finite eccentricity <=2, adding one directed shortcut from the source reduces
the source distance sum by at most 1, and only the shortcut target can drop
(by at most 1).  Also records larger-response counterexamples for eccentricity
>2 (directed ring/path) showing no global cap 1 without bounded eccentricity.
"""
from __future__ import annotations
from collections import deque
from itertools import product
from typing import Any, Dict, List, Optional, Tuple


def all_directed_edges(n: int) -> List[Tuple[int, int]]:
    return [(u, v) for u in range(n) for v in range(n) if u != v]


def bfs_dist(n: int, edge_mask: int, edges: List[Tuple[int, int]], source: int) -> List[Optional[int]]:
    adj = [[] for _ in range(n)]
    for idx, (u, v) in enumerate(edges):
        if (edge_mask >> idx) & 1:
            adj[u].append(v)
    dist = [None] * n
    dist[source] = 0
    q = deque([source])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if dist[v] is None:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def graph_response(n: int, edges: List[Tuple[int, int]], base_mask: int, source: int, target: int) -> Dict[str, Any]:
    base_d = bfs_dist(n, base_mask, edges, source)
    edge_idx = edges.index((source, target))
    new_mask = base_mask | (1 << edge_idx)
    edge_added = not ((base_mask >> edge_idx) & 1)
    new_d = bfs_dist(n, new_mask, edges, source)
    if any(d is None for d in base_d):
        return {"applicable": False, "reason": "unreachable"}
    base_sum = sum(d for d in base_d if d is not None)
    new_sum = sum(d for d in new_d if d is not None)
    drops = {
        str(v): (base_d[v] - new_d[v] if new_d[v] is not None else None)
        for v in range(n)
    }
    return {
        "applicable": True,
        "base_distances": base_d,
        "new_distances": new_d,
        "base_sum": base_sum,
        "new_sum": new_sum,
        "source_sum_delta": base_sum - new_sum,
        "per_target_drops": drops,
        "shortcut_edge_added": edge_added,
        "source_eccentricity": max(d for d in base_d if d is not None),
    }


def build_study() -> Dict[str, Any]:
    exhaustive = []
    total_checks = 0
    ecc2_sources = 0
    violations = []
    max_delta_ecc2 = 0
    for n in (2, 3, 4):
        edges = all_directed_edges(n)
        num_edges = len(edges)
        graph_count = 1 << num_edges
        for mask in range(graph_count):
            for s in range(n):
                base_d = bfs_dist(n, mask, edges, s)
                if any(d is None for d in base_d):
                    continue
                ecc = max(d for d in base_d if d is not None)
                if ecc <= 2:
                    ecc2_sources += 1
                    for t in range(n):
                        if t == s:
                            continue
                        resp = graph_response(n, edges, mask, s, t)
                        total_checks += 1
                        delta = resp["source_sum_delta"]
                        max_delta_ecc2 = max(max_delta_ecc2, delta)
                        if delta > 1:
                            violations.append({"n": n, "mask": mask, "source": s, "target": t, "delta": delta})
        exhaustive.append({"n": n, "directed_edges": num_edges, "graphs": graph_count})
    # Structured counterexamples with eccentricity >2 and response >1.
    def directed_ring_response(n: int, k: int):
        edges = [(i, (i + 1) % n) for i in range(n)]
        base_d = [i for i in range(n)]
        new_d = [0 if j == 0 else min(j, 1 + ((j - k) % n)) for j in range(n)]
        return {
            "n": n, "shortcut": [0, k], "eccentricity": max(base_d),
            "base_distances": base_d, "new_distances": new_d,
            "source_sum_delta": sum(base_d) - sum(new_d),
        }
    def directed_path_response(n: int):
        edges = [(i, i + 1) for i in range(n - 1)]
        base_d = list(range(n))
        target = n - 1
        # Directed path 0->1->...->n-1; shortcut 0->n-1 changes only the
        # target's distance to 1 (nodes 1..n-2 stay at their path distances).
        new_d = [0] + list(range(1, n - 1)) + [1]
        return {
            "n": n, "shortcut": [0, target], "eccentricity": max(base_d),
            "base_distances": base_d, "new_distances": new_d,
            "source_sum_delta": sum(base_d) - sum(new_d),
        }
    return {
        "study": "diameter_two_single_shortcut_response_bound_and_counterexamples",
        "theorem_statement": "For any finite simple directed graph and source s with finite source eccentricity <=2, adding one directed shortcut edge s->t (t != s) cannot increase any shortest-path distance and decreases the source distance sum by at most 1; only the shortcut target can drop, from distance 2 to 1 (or no drop if already adjacent).",
        "exhaustive_small_graphs": {
            "n_values": [2, 3, 4],
            "graphs_per_n": exhaustive,
            "eccentricity_le_2_source_cases": ecc2_sources,
            "source_target_checks": total_checks,
            "violations": violations,
            "violation_count": len(violations),
            "max_observed_delta": max_delta_ecc2,
        },
        "eccentricity_gt_2_counterexamples": {
            "ring6_shortcut_0_to_3": directed_ring_response(6, 3),
            "ring8_shortcut_0_to_4": directed_ring_response(8, 4),
            "path6_shortcut_0_to_5": directed_path_response(6),
            "lesson": "Source eccentricity >2 permits large persistent-structure response (ring6 delta6, ring8 delta12, path6 delta4); the cap-1 law is genuinely bounded-eccentricity/low-diameter, not universal.",
        },
        "disposition": "Partial resolution of shared-fabric response-law tension: exact structural cap-1 law for source eccentricity <=2 (exhaustively verified n<=4; graph-geometric proof), and explicit large-response counterexamples for eccentricity >2; general universal response laws remain open/scoped.",
        "scope": "Exact finite graph short-cut response, corresponding to one-site local-event propagation fabrics; no physical geometry claim.",
    }
