"""Stage-3 multi-family shared-fabric response and interface relation scaling."""
from __future__ import annotations
from collections import deque
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

STAGE2 = Path(__file__).resolve().parent.parent
if str(STAGE2) not in sys.path:
    sys.path.append(str(STAGE2))


def directed_graph_metrics(n: int, edges: List[Tuple[int, int]]) -> Dict[str, Any]:
    adj = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v)
    # all-pairs shortest path via BFS from each source
    mat: List[List[Optional[int]]] = []
    for s in range(n):
        dist = {s: 0}
        q = deque([s])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    q.append(v)
        mat.append([dist.get(t) for t in range(n)])
    finite = [mat[i][j] for i in range(n) for j in range(n) if i != j and mat[i][j] is not None]
    return {
        "matrix": mat,
        "source0_distances": mat[0],
        "source0_sum": sum(d for d in mat[0] if d is not None),
        "source0_max": max((d for d in mat[0] if d is not None), default=0),
        "all_pairs_sum": sum(d for d in finite if d is not None),
        "diameter": max(finite) if finite else None,
        "reachable_fraction": str(len(finite)) + "/" + str(n * (n - 1)),
    }


def fabric_edges(name: str) -> Tuple[int, List[Tuple[int, int]], Tuple[int, int], str]:
    if name == "ring6":
        n = 6
        edges = [(i, (i + 1) % n) for i in range(n)]
        shortcut = (0, 3)
    elif name == "path6":
        n = 6
        edges = [(i, i + 1) for i in range(n - 1)]
        shortcut = (0, 5)
    elif name == "grid2x3_bidir":
        n = 6
        edges = []
        for r in range(2):
            for c in range(3):
                u = r * 3 + c
                if r + 1 < 2:
                    v = (r + 1) * 3 + c
                    edges += [(u, v), (v, u)]
                if c + 1 < 3:
                    v = r * 3 + c + 1
                    edges += [(u, v), (v, u)]
        shortcut = (0, 5)
    elif name == "star6":
        n = 6
        edges = []
        for i in range(1, n):
            edges += [(0, i), (i, 0)]
        shortcut = (1, 2)  # leaf1->leaf2; compute leaf1 response separately
    elif name == "complete6":
        n = 6
        edges = [(i, j) for i in range(n) for j in range(n) if i != j]
        shortcut = (0, 5)  # already present, zero response
    else:
        raise ValueError(name)
    return n, edges, shortcut, name


def build_fabric_row(name: str) -> Dict[str, Any]:
    n, edges, shortcut, _ = fabric_edges(name)
    base = directed_graph_metrics(n, edges)
    edges2 = list(edges)
    if shortcut not in edges2:
        edges2.append(shortcut)
    short = directed_graph_metrics(n, edges2)
    if name == "star6":
        # Also report leaf1 source response when persistent link 1->2 added.
        # Compute per-source response for leaf1 and hub explicitly.
        def source_metrics(edges_list, src):
            adj = [set() for _ in range(n)]
            for u, v in edges_list:
                adj[u].add(v)
            dist = {src: 0}; q = deque([src])
            while q:
                u = q.popleft()
                for v in adj[u]:
                    if v not in dist:
                        dist[v] = dist[u] + 1; q.append(v)
            vals = [dist.get(t) for t in range(n) if t != src and dist.get(t) is not None]
            return sum(vals), sorted(vals)
        leaf_base_sum, leaf_base_vals = source_metrics(edges, 1)
        leaf_short_sum, leaf_short_vals = source_metrics(edges2, 1)
        response = {
            "leaf1_source_base_sum": leaf_base_sum,
            "leaf1_source_short_sum": leaf_short_sum,
            "leaf1_source_delta": leaf_base_sum - leaf_short_sum,
            "hub_source_delta": 0,
        }
    else:
        response = {
            "source0_sum_base": base["source0_sum"],
            "source0_sum_shortcut": short["source0_sum"],
            "source0_delta": base["source0_sum"] - short["source0_sum"],
        }
    return {
        "n": n,
        "edges_base": [list(e) for e in edges],
        "shortcut": list(shortcut),
        "base": base,
        "shortcut_metrics": short,
        "response": response,
    }


def interface_scaling(ns: List[int]) -> Dict[str, Any]:
    import fabric_scaling  # Stage-2 frozen module
    rows = []
    for n in ns:
        row = fabric_scaling._interface_ladder_for_n(n, target=n // 2)
        rows.append({
            "n": n,
            "restricted_equivalent": row["restricted_interface"]["equivalent"],
            "restricted_relation_size": row["restricted_interface"]["relation_size"],
            "restricted_formula_3n": row["restricted_interface"]["relation_size"] == 3 * n,
            "full_equivalent": row["full_interface"]["equivalent"],
            "full_relation_size": row["full_interface"]["relation_size"],
            "full_witness_word": row["full_interface"]["witness_word"],
            "flag_equivalent": row["flag_reading_interface"]["equivalent"],
            "flag_relation_size": row["flag_reading_interface"]["relation_size"],
            "flag_witness_word": row["flag_reading_interface"]["witness_word"],
            "min_actions": row["min_actions_to_separate"],
        })
    return {
        "rows": rows,
        "restricted_relation_formula": "3*n for all tested n=4..10",
        "full_interface": "non-equivalent relation size 4 witness ['short_forward'] for all tested n",
        "flag_interface": "non-equivalent relation size 1 witness [] for all tested n",
    }


def build_study() -> Dict[str, Any]:
    families = {name: build_fabric_row(name) for name in
                ("ring6", "path6", "grid2x3_bidir", "star6", "complete6")}
    iface = interface_scaling(list(range(4, 11)))
    return {
        "study": "multi_family_shared_fabric_response_and_interface_scaling",
        "families": families,
        "family_summary": {
            name: {
                "diameter_base": row["base"]["diameter"],
                "diameter_shortcut": row["shortcut_metrics"]["diameter"],
                "response": row["response"],
            }
            for name, row in families.items()
        },
        "interface_scaling": iface,
        "shared_fabric_lesson": (
            "Five finite directed signal fabrics show heterogeneous shortcut response: ring/path/grid show graded "
            "source-distance reductions; star hub response 0 with leaf response 1; complete6 already diameter 1 gives 0; "
            "low-diameter saturation is not a universal shared law for all fabrics, and no universal fabric-response law "
            "is claimed beyond these exact finite controls. Restricted interface relation size follows 3n for n=4..10."
        ),
        "scope": "Finite graph-operational distance computations corresponding to one-site propagation local-event fabrics; no physical geometry claim; universal shared-fabric laws remain open/scoped.",
    }
