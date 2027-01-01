#!/usr/bin/env python3
"""L6 — Embedded observer views: exact finite covering, horizon, memory and intervention experiments.

Self-contained Wave-2 experiment (Computation as Spacetime, lane L6).
Standard library only; reads no repository files.  Writes results.json next
to this script when executed.

Objects
-------
* Graph-fabric specialization (undirected, unlabelled graph) used for the
  covering pair C3 vs C6 and for paths/trees.  An embedded observer is a
  vertex; its passive depth-h view is the rooted non-backtracking walk tree
  truncated at depth h (the universal-cover construction of Krebs-Verbitsky
  2015, arXiv:1407.3175, sec. 2.1; Fig. 1 shows C6 covers C3 and the infinite
  path is the universal cover of both).
* Acyclic causal-fabric specialization (finite labelled poset) used for
  causal horizons and accessible pasts.  An embedded observer is a boundary
  event b; its causal past is down(b), its depth-h radius view is the
  induced subposet on events at causal distance <= h from b.
* Finite record architectures collapse an observation into at most m record
  values.  Exact equivalence classes, reconstructible invariants and explicit
  indistinguishable pairs are computed for every family.
* Interventions contrast active probes (identity-return probe, single-lift
  edge cut) against passive observation and against fibre-symmetric controls.

All equivalence classes are exact finite canonical-form computations.  The
infinite-depth graph-view comparison uses Krebs-Verbitsky Lemma 2.7 (2n-1
depth bound) and also asserts partition stabilization at the next depth.
"""

from __future__ import annotations

import itertools
import json
from collections import defaultdict, deque
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS_PATH = HERE / "results.json"

# ---------------------------------------------------------------------------
# Graph-fabric primitives
# ---------------------------------------------------------------------------


def _ekey(u: int, v: int) -> tuple[int, int]:
    return (u, v) if u <= v else (v, u)


def cycle_graph(n: int) -> dict:
    edges = sorted({_ekey(i, (i + 1) % n) for i in range(n)})
    return {"name": f"C{n}", "n": n, "edges": tuple(edges)}


def path_graph(n: int) -> dict:
    edges = tuple((i, i + 1) for i in range(n - 1))
    return {"name": f"P{n}", "n": n, "edges": edges}


def star_graph(k: int) -> dict:
    edges = tuple((0, i) for i in range(1, k + 1))
    return {"name": f"K1_{k}", "n": k + 1, "edges": edges}


def binary_tree(depth: int) -> dict:
    n = 2 ** (depth + 1) - 1
    edges = tuple(((i - 1) // 2, i) for i in range(1, n))
    return {"name": f"BinTree{depth}", "n": n, "edges": edges}


def graph_adj(g: dict, blocked: frozenset = frozenset()) -> dict[int, tuple[int, ...]]:
    adj: dict[int, list[int]] = {i: [] for i in range(g["n"])}
    for u, v in g["edges"]:
        if _ekey(u, v) in blocked:
            continue
        adj[u].append(v)
        adj[v].append(u)
    return {i: tuple(sorted(vs)) for i, vs in adj.items()}


def view_code(g: dict, root: int, depth: int, blocked: frozenset = frozenset()) -> str:
    """Canonical rooted unordered-tree code of the depth-truncated non-backtracking view.

    Vertices of the view are non-backtracking walks from `root`; children of a
    walk ending at v are one-step extensions through neighbours != previous.
    The recursive parenthesis code identifies rooted trees up to isomorphism.
    """
    if depth == 0:
        return "()"
    adj = graph_adj(g, blocked)

    def rec(prev: int | None, cur: int, rem: int) -> str:
        if rem == 0:
            return "()"
        kids = [rec(cur, nxt, rem - 1) for nxt in adj[cur] if nxt != prev]
        return "(" + "".join(sorted(kids)) + ")"

    return rec(None, root, depth)


def graph_distances(g: dict, blocked: frozenset = frozenset()) -> list[list[int | None]]:
    adj = graph_adj(g, blocked)
    out: list[list[int | None]] = []
    for s in range(g["n"]):
        dist: list[int | None] = [None] * g["n"]
        dist[s] = 0
        q = deque([s])
        while q:
            u = q.popleft()
            for w in adj[u]:
                if dist[w] is None:
                    dist[w] = dist[u] + 1  # type: ignore[operator]
                    q.append(w)
        out.append(dist)
    return out


def graph_girth(g: dict) -> int | None:
    """Shortest cycle length, or None for a forest."""
    best: int | None = None
    adj = graph_adj(g)
    for u, v in g["edges"]:
        # BFS from u to v without using edge (u,v)
        dist = {u: 0}
        q = deque([u])
        while q:
            x = q.popleft()
            if x == v:
                break
            for y in adj[x]:
                if _ekey(x, y) == _ekey(u, v):
                    continue
                if y not in dist:
                    dist[y] = dist[x] + 1
                    q.append(y)
        if v in dist:
            cand = dist[v] + 1
            best = cand if best is None or cand < best else best
    return best


def graph_features(g: dict, root: int) -> dict[str, object]:
    n = g["n"]
    m = len(g["edges"])
    adj = graph_adj(g)
    deg = [len(adj[i]) for i in range(n)]
    dmat = graph_distances(g)
    connected = all(dmat[0][i] is not None for i in range(n))
    # bipartite
    color = {0: 0}
    q = deque([0])
    bipartite = True
    while q:
        u = q.popleft()
        for w in adj[u]:
            if w not in color:
                color[w] = 1 - color[u]
                q.append(w)
            elif color[w] == color[u]:
                bipartite = False
    triangles = 0
    for u in range(n):
        nu = set(adj[u])
        for v in range(u + 1, n):
            if v in nu:
                triangles += len(nu & set(adj[v]))
    has_triangle = triangles > 0
    is_tree = connected and m == n - 1
    is_cycle = connected and n >= 3 and m == n and all(d == 2 for d in deg)
    diameter: object = None
    if connected:
        diameter = max(dmat[0])  # type: ignore[type-var]
    return {
        "num_vertices": n,
        "num_edges": m,
        "girth": graph_girth(g),
        "diameter": diameter,
        "is_connected": connected,
        "is_bipartite": bipartite,
        "has_triangle": has_triangle,
        "is_tree": is_tree,
        "is_cycle": is_cycle,
        "is_2_regular": all(d == 2 for d in deg),
        "root_degree": deg[root],
        "max_degree": max(deg),
        # Active intervention outcome; None when no oriented cycle is present.
        "active_return_time": _clockwise_return_time(n) if is_cycle else None,
    }


def _clockwise_return_time(n: int) -> int:
    """Least k>=1 such that k steps around the numbered cycle return to 0."""
    pos = 0
    for k in range(1, n + 1):
        pos = (pos + 1) % n
        if pos == 0:
            return k
    raise AssertionError("cycle did not return")


def partition_from_values(items, value_map) -> list[list]:
    groups: dict[object, list] = defaultdict(list)
    for it in items:
        groups[value_map[it]].append(it)
    classes = [sorted(v) for v in groups.values()]
    classes.sort(key=lambda c: c[0])
    return classes


def partition_key(classes: list[list]) -> tuple:
    return tuple(sorted(tuple(sorted(c)) for c in classes))


def feature_reconstructibility(items, classes: list[list], fmap: dict) -> tuple[bool, list | None]:
    """Return (constant_on_every_class, first_witness_pair)."""
    for cls in classes:
        vals = {fmap[x] for x in cls}
        if len(vals) > 1:
            a, b = sorted(cls)[:2]
            # pick a concrete pair with different values
            for x, y in itertools.combinations(sorted(cls), 2):
                if fmap[x] != fmap[y]:
                    return False, [x, y, fmap[x], fmap[y]]
            return False, [a, b, fmap[a], fmap[b]]
    return True, None


def minimal_depth_for_feature(partitions: dict[int, list[list]], fmap: dict) -> int | None:
    for h in sorted(partitions):
        ok, _ = feature_reconstructibility(list(fmap), partitions[h], fmap)
        if ok:
            return h
    return None


# ---------------------------------------------------------------------------
# Poset-fabric primitives
# ---------------------------------------------------------------------------


def transitive_closure(n: int, rels) -> frozenset[tuple[int, int]]:
    reach = [[False] * n for _ in range(n)]
    for u, v in rels:
        if u == v:
            raise ValueError("irreflexive poset required")
        reach[u][v] = True
    for k in range(n):
        for i in range(n):
            if reach[i][k]:
                for j in range(n):
                    if reach[k][j]:
                        reach[i][j] = True
    for i in range(n):
        if reach[i][i]:
            raise ValueError("cyclic relation")
    return frozenset((i, j) for i in range(n) for j in range(n) if reach[i][j])


def make_poset(n: int, rels) -> tuple[int, frozenset[tuple[int, int]]]:
    return n, transitive_closure(n, rels)


def downset(n: int, le, root: int) -> frozenset[int]:
    return frozenset({root} | {x for (x, y) in le if y == root})


def induced_poset(n: int, le, subset, root: int) -> tuple[int, frozenset[tuple[int, int]], int]:
    els = sorted(subset)
    idx = {old: i for i, old in enumerate(els)}
    new_le = frozenset((idx[u], idx[v]) for (u, v) in le if u in idx and v in idx)
    return len(els), new_le, idx[root]


@lru_cache(maxsize=None)
def canon_rooted_poset(n: int, le_tuple: tuple[tuple[int, int], ...], root: int) -> str:
    """Exact canonical code of a rooted finite poset by exhaustive permutation."""
    le = frozenset(le_tuple)
    best: str | None = None
    for perm in itertools.permutations(range(n)):
        pos = [0] * n
        for i, old in enumerate(perm):
            pos[old] = i
        bits = "".join(
            "1" if (perm[i], perm[j]) in le else "0"
            for i in range(n)
            for j in range(n)
        )
        code = f"r{pos[root]}|{bits}"
        if best is None or code < best:
            best = code
    assert best is not None
    return best


def canon_view(n: int, le, subset, root: int) -> str:
    k, new_le, new_root = induced_poset(n, le, subset, root)
    return canon_rooted_poset(k, tuple(sorted(new_le)), new_root)


def poset_longest_chain_height(n: int, le) -> int:
    @lru_cache(maxsize=None)
    def up(x: int) -> int:
        nxt = [y for y in range(n) if (x, y) in le]
        return 1 + (max((up(y) for y in nxt), default=0))

    return max((up(x) for x in range(n)), default=0)


def causal_distance_map(n: int, le, root: int) -> dict[int, int]:
    down = downset(n, le, root)

    @lru_cache(maxsize=None)
    def dist(x: int) -> int:
        if x == root:
            return 0
        above = [y for y in down if (x, y) in le]
        return 1 + max(dist(y) for y in above)

    return {x: dist(x) for x in down}


def poset_components(n: int, le) -> int:
    above: dict[int, set[int]] = {i: set() for i in range(n)}
    for u, v in le:
        above[u].add(v)
        above[v].add(u)
    seen = set()
    comps = 0
    for s in range(n):
        if s in seen:
            continue
        comps += 1
        q = deque([s])
        seen.add(s)
        while q:
            u = q.popleft()
            for w in above[u]:
                if w not in seen:
                    seen.add(w)
                    q.append(w)
    return comps


def poset_features(n: int, le, root: int) -> dict[str, object]:
    down = downset(n, le, root)
    all_pairs = list(itertools.combinations(range(n), 2))
    incomparable = any((u, v) not in le and (v, u) not in le for u, v in all_pairs)
    down_pairs = list(itertools.combinations(sorted(down), 2))
    past_is_chain = all((u, v) in le or (v, u) in le for u, v in down_pairs)
    above_root = {y for y in range(n) if (root, y) in le}
    return {
        "past_size": len(down),
        "past_height": poset_longest_chain_height(
            len(down), induced_poset(n, le, down, root)[1]
        ),
        "past_is_chain": past_is_chain,
        "total_events": n,
        "num_components": poset_components(n, le),
        "height": poset_longest_chain_height(n, le),
        "root_is_maximal": len(above_root) == 0,
        "above_root_count": len(above_root),
        "outside_count": n - len(down),
        "has_incomparable_pair": incomparable,
        "full_is_chain": not incomparable,
    }


# ---------------------------------------------------------------------------
# Graph experiment: covering pair, paths/trees, passive view classes
# ---------------------------------------------------------------------------


def build_graph_section() -> dict:
    fabrics = [
        cycle_graph(3),
        cycle_graph(6),
        path_graph(1),
        path_graph(2),
        path_graph(3),
        path_graph(4),
        path_graph(5),
        star_graph(3),
        binary_tree(2),
    ]
    scenarios: list[tuple[str, dict, int]] = []
    for g in fabrics:
        for r in range(g["n"]):
            scenarios.append((f"{g['name']}:v{r}", g, r))
    ids = [sid for sid, _, _ in scenarios]
    by_id = {sid: (g, r) for sid, g, r in scenarios}
    max_n = max(g["n"] for g in fabrics)
    # Krebs-Verbitsky Lemma 2.7: depth <= 2n-1 suffices for connected graphs
    # with at most n vertices.  Check one extra depth to assert stabilisation.
    depth_bound = 2 * max_n - 1
    max_depth = depth_bound + 1
    depths = list(range(max_depth + 1))

    view_by_depth: dict[int, dict[str, str]] = {}
    for h in depths:
        view_by_depth[h] = {sid: view_code(g, r, h) for sid, g, r in scenarios}
    part_by_depth = {
        h: partition_from_values(ids, view_by_depth[h]) for h in depths
    }
    assert partition_key(part_by_depth[depth_bound]) == partition_key(
        part_by_depth[depth_bound + 1]
    )
    first_stable = next(
        h
        for h in depths
        if partition_key(part_by_depth[h]) == partition_key(part_by_depth[depth_bound])
    )

    # pair minimal separation depth (None = equal at every tested depth)
    pair_sep: list[list] = []
    never_pairs: list[list] = []
    for a, b in itertools.combinations(ids, 2):
        sep: int | None = None
        for h in depths:
            if view_by_depth[h][a] != view_by_depth[h][b]:
                sep = h
                break
        pair_sep.append([a, b, sep])
        if sep is None:
            never_pairs.append([a, b])

    feature_names = [
        "num_vertices",
        "num_edges",
        "girth",
        "diameter",
        "is_connected",
        "is_bipartite",
        "has_triangle",
        "is_tree",
        "is_cycle",
        "is_2_regular",
        "root_degree",
        "max_degree",
        "active_return_time",
    ]
    feat_values: dict[str, dict[str, object]] = {f: {} for f in feature_names}
    for sid, g, r in scenarios:
        fv = graph_features(g, r)
        for f in feature_names:
            feat_values[f][sid] = fv[f]

    infinite_partition = part_by_depth[depth_bound]
    feature_table: dict[str, dict] = {}
    for f in feature_names:
        ok, witness = feature_reconstructibility(ids, infinite_partition, feat_values[f])
        min_h = minimal_depth_for_feature(part_by_depth, feat_values[f])
        feature_table[f] = {
            "reconstructible_from_infinite_passive_view": ok,
            "minimal_passive_depth": min_h,
            "indistinguishable_witness": witness,
        }

    # Explicit pair separation examples.
    def sep_of(a: str, b: str) -> object:
        for x, y, d in pair_sep:
            if (x, y) == (a, b) or (x, y) == (b, a):
                return d
        return "same scenario"

    selected_pairs = {
        "C3:v0_vs_C6:v0": sep_of("C3:v0", "C6:v0"),
        "C3:v0_vs_C3:v1": sep_of("C3:v0", "C3:v1"),
        "C3:v0_vs_P3:v1_center": sep_of("C3:v0", "P3:v1"),
        "C3:v0_vs_P5:v2_center": sep_of("C3:v0", "P5:v2"),
        "P2:v0_vs_P3:v0": sep_of("P2:v0", "P3:v0"),
        "P3:v1_vs_P1:v0": sep_of("P3:v1", "P1:v0"),
        "P4:v1_vs_P5:v2": sep_of("P4:v1", "P5:v2"),
        "K1_3:v1_leaf_vs_P3:v0": sep_of("K1_3:v1", "P3:v0"),
        "BinTree2:v0_vs_C3:v0": sep_of("BinTree2:v0", "C3:v0"),
    }

    # Universal-cover facts asserted directly for the C3/C6 pair.
    c3, c6 = cycle_graph(3), cycle_graph(6)
    c3_c6_equal_all = all(
        view_code(c3, 0, h) == view_code(c6, 0, h) for h in range(0, max_depth + 1)
    )
    assert c3_c6_equal_all
    # For a cycle, non-backtracking view from any vertex is a path of radius h:
    # a single root with two non-backtracking rays, so every cycle length is equal.
    for n in (3, 4, 6, 8):
        c = cycle_graph(n)
        for h in range(0, 6):
            assert view_code(c, 0, h) == view_code(cycle_graph(3), 0, h)

    return {
        "fabric_universe": [
            {"name": g["name"], "n": g["n"], "edges": [list(e) for e in g["edges"]]}
            for g in fabrics
        ],
        "scenario_ids": ids,
        "depth_bound_lemma_2_7": depth_bound,
        "partition_stabilised_from_depth": first_stable,
        "depth_partitions": {
            str(h): part_by_depth[h] for h in depths
        },
        "infinite_view_classes": infinite_partition,
        "feature_values": feat_values,
        "feature_reconstructibility": feature_table,
        "selected_min_separation_depths": selected_pairs,
        "never_separated_pairs": never_pairs,
        "pair_min_separation_depth_all": pair_sep,
        "c3_c6_covering_pair": {
            "C3_view_depth_2": view_code(c3, 0, 2),
            "C6_view_depth_2": view_code(c6, 0, 2),
            "passive_views_equal_all_tested_depths": c3_c6_equal_all,
            "infinite_passive_views_equal": sep_of("C3:v0", "C6:v0") is None,
            "C3_active_return_time": _clockwise_return_time(3),
            "C6_active_return_time": _clockwise_return_time(6),
        },
    }


# ---------------------------------------------------------------------------
# Poset experiment: causal horizon, accessible past, access limitation
# ---------------------------------------------------------------------------


def build_poset_section() -> dict:
    posets = {
        "K1": make_poset(1, []),
        "K2": make_poset(2, [(0, 1)]),
        "K3": make_poset(3, [(0, 1), (1, 2)]),
        "K4": make_poset(4, [(0, 1), (1, 2), (2, 3)]),
        "FORK": make_poset(3, [(0, 1), (0, 2)]),
        "FORKCHAIN": make_poset(4, [(0, 1), (0, 2), (2, 3)]),
        "TWOC": make_poset(3, [(0, 1)]),
        "DIAMOND": make_poset(4, [(0, 1), (0, 2), (1, 3), (2, 3)]),
    }
    scenarios = [
        ("K1@0", "K1", 0),
        ("K2@1", "K2", 1),
        ("K3@1", "K3", 1),  # chain observer in the middle: past chain2, future event
        ("K3@2", "K3", 2),
        ("K4@3", "K4", 3),
        ("FORK@1", "FORK", 1),
        ("FORK@2", "FORK", 2),  # automorphic rooted copy of FORK@1
        ("FORKCHAIN@1", "FORKCHAIN", 1),
        ("TWOC@1", "TWOC", 1),
        ("DIAMOND@1", "DIAMOND", 1),
        ("DIAMOND@3", "DIAMOND", 3),
    ]
    ids = [sid for sid, _, _ in scenarios]
    info = {sid: (posets[pname], root) for sid, pname, root in scenarios}

    # Views
    past_vals: dict[str, str] = {}
    full_vals: dict[str, str] = {}
    depth_vals: dict[int, dict[str, str]] = {0: {}, 1: {}, 2: {}, 3: {}}
    for sid, gname, root in scenarios:
        n, le = posets[gname]
        past_vals[sid] = canon_view(n, le, downset(n, le, root), root)
        full_vals[sid] = canon_rooted_poset(n, tuple(sorted(le)), root)
        dmap = causal_distance_map(n, le, root)
        for h in depth_vals:
            subset = {x for x, d in dmap.items() if d <= h}
            depth_vals[h][sid] = canon_view(n, le, subset, root)

    past_classes = partition_from_values(ids, past_vals)
    full_classes = partition_from_values(ids, full_vals)
    depth_classes = {
        h: partition_from_values(ids, vals) for h, vals in depth_vals.items()
    }

    feature_names = [
        "past_size",
        "past_height",
        "past_is_chain",
        "total_events",
        "num_components",
        "height",
        "root_is_maximal",
        "above_root_count",
        "outside_count",
        "has_incomparable_pair",
        "full_is_chain",
    ]
    feat_values: dict[str, dict[str, object]] = {f: {} for f in feature_names}
    for sid, gname, root in scenarios:
        n, le = posets[gname]
        fv = poset_features(n, le, root)
        for f in feature_names:
            feat_values[f][sid] = fv[f]

    past_table: dict[str, dict] = {}
    full_table: dict[str, dict] = {}
    depth_table: dict[str, dict] = {}
    for f in feature_names:
        ok, wit = feature_reconstructibility(ids, past_classes, feat_values[f])
        past_table[f] = {"reconstructible": ok, "witness": wit}
        okf, witf = feature_reconstructibility(ids, full_classes, feat_values[f])
        full_table[f] = {"reconstructible": okf, "witness": witf}
        # depth-h reconstruction: minimal h in 0..3 or None
        min_h = minimal_depth_for_feature(depth_classes, feat_values[f])
        depth_table[f] = {"minimal_horizon_h": min_h}
    assert all(v["reconstructible"] for v in full_table.values())

    # Explicit access-limited pair: DIAMOND@3 accessing only {a,b} vs K3@2 full access.
    nD, leD = posets["DIAMOND"]
    # DIAMOND elements: a=0,b=1,c=2,d=3; access {0,1,3} (drops c)
    access_vals = {
        "DIAMOND@3|access_ab": canon_view(nD, leD, {0, 1, 3}, 3),
        "K3@2|full_access": canon_view(posets["K3"][0], posets["K3"][1], {0, 1, 2}, 2),
    }
    access_ids = ["DIAMOND@3|access_ab", "K3@2|full_access"]
    access_classes = partition_from_values(access_ids, access_vals)
    access_table = {}
    for f in feature_names:
        if f in feat_values:
            fmap = {
                "DIAMOND@3|access_ab": feat_values[f]["DIAMOND@3"],
                "K3@2|full_access": feat_values[f]["K3@2"],
            }
        else:
            fmap = {}
        ok, wit = feature_reconstructibility(access_ids, access_classes, fmap)
        access_table[f] = {"reconstructible": ok, "witness": wit}
    assert access_vals["DIAMOND@3|access_ab"] == access_vals["K3@2|full_access"]

    # Explicit indistinguishable pairs under causal-past equivalence.
    def pair_features(a: str, b: str) -> dict:
        return {f: [feat_values[f][a], feat_values[f][b]] for f in feature_names}

    explicit_pairs = {
        "K2@1_vs_FORK@1": pair_features("K2@1", "FORK@1"),
        "FORK@1_vs_K3@1": pair_features("FORK@1", "K3@1"),
        "FORK@1_vs_TWOC@1": pair_features("FORK@1", "TWOC@1"),
        "FORK@1_vs_DIAMOND@1": pair_features("FORK@1", "DIAMOND@1"),
        "DIAMOND@1_vs_FORKCHAIN@1": pair_features("DIAMOND@1", "FORKCHAIN@1"),
    }
    for pair in explicit_pairs:
        a, b = pair.split("_vs_")
        assert past_vals[a] == past_vals[b]

    return {
        "fabric_universe": {
            name: {
                "n": n,
                "le": [list(e) for e in sorted(le)],
            }
            for name, (n, le) in posets.items()
        },
        "scenario_ids": ids,
        "views": {
            "causal_past_classes": past_classes,
            "full_fabric_classes": full_classes,
            "depth_horizon_classes": {str(h): depth_classes[h] for h in depth_classes},
            "access_limited_classes": access_classes,
        },
        "feature_values": feat_values,
        "causal_past_reconstructibility": past_table,
        "full_fabric_reconstructibility": full_table,
        "truncated_horizon_minimal_depth": depth_table,
        "access_limited_reconstructibility": access_table,
        "access_limited_example": {
            "DIAMOND@3|access_ab_view": access_vals["DIAMOND@3|access_ab"],
            "K3@2|full_access_view": access_vals["K3@2|full_access"],
            "pair": ["DIAMOND@3|access_ab", "K3@2|full_access"],
            "explanation": "same accessible view chain3; full causal past is diamond4 vs chain3",
        },
        "explicit_indistinguishable_pairs": explicit_pairs,
    }


# ---------------------------------------------------------------------------
# Finite memory / record capacity experiment (chain family)
# ---------------------------------------------------------------------------


def build_memory_section(graph_section: dict) -> dict:
    ns = list(range(1, 9))
    ids = [f"chain_{n}" for n in ns]

    def feat(name: str, fn) -> dict[str, object]:
        return {f"chain_{n}": fn(n) for n in ns}

    features = {
        "exact_length": feat("exact_length", lambda n: n),
        "parity": feat("parity", lambda n: n % 2),
        "at_least_3": feat("at_least_3", lambda n: n >= 3),
        "at_most_2": feat("at_most_2", lambda n: n <= 2),
        "length_mod_3": feat("length_mod_3", lambda n: n % 3),
    }

    architectures: dict[str, dict] = {}
    for m in (1, 2, 3, 4):
        rmap = {f"chain_{n}": min(n, m) for n in ns}
        architectures[f"saturating_counter_m{m}"] = {
            "kind": "memory_saturating_counter",
            "declared_capacity": m,
            "record_map": rmap,
        }
    for k in (2, 3):
        rmap = {f"chain_{n}": n % k for n in ns}
        architectures[f"mod_counter_k{k}"] = {
            "kind": "memory_mod_counter",
            "declared_capacity": k,
            "record_map": rmap,
        }
    for h in (0, 1, 2, 3):
        rmap = {f"chain_{n}": min(n, h + 1) for n in ns}
        architectures[f"causal_horizon_h{h}"] = {
            "kind": "causal_depth_truncation",
            "horizon_depth": h,
            "record_map": rmap,
        }

    out_arch: dict[str, dict] = {}
    for name, arch in architectures.items():
        rmap = arch["record_map"]
        classes = partition_from_values(ids, rmap)
        values = sorted(set(rmap.values()))
        recon = {}
        nrecon = {}
        for fname, fmap in features.items():
            ok, wit = feature_reconstructibility(ids, classes, fmap)
            if ok:
                recon[fname] = True
            else:
                nrecon[fname] = wit
        out_arch[name] = {
            **{k: v for k, v in arch.items() if k != "record_map"},
            "record_values_used": values,
            "capacity_used": len(values),
            "num_classes": len(classes),
            "classes": classes,
            "reconstructible_features": sorted(recon),
            "nonreconstructible_witnesses": nrecon,
        }

    # Exact partition identity between causal horizon depth h and saturating
    # counter capacity h+1 on the chain family.
    horizon_memory_equal = {}
    for h in (0, 1, 2, 3):
        pk_h = partition_key(out_arch[f"causal_horizon_h{h}"]["classes"])
        pk_m = partition_key(out_arch[f"saturating_counter_m{h + 1}"]["classes"])
        assert pk_h == pk_m
        horizon_memory_equal[f"h{h}==m{h + 1}"] = True

    # Minimum record capacity to reconstruct each feature with unbounded access.
    min_capacity = {}
    for fname, fmap in features.items():
        min_capacity[fname] = len(set(fmap.values()))

    graph_class_count = len(graph_section["infinite_view_classes"])
    return {
        "chain_lengths": ns,
        "features": features,
        "architectures": out_arch,
        "horizon_equals_saturating_counter": horizon_memory_equal,
        "minimal_capacity_unbounded_access": min_capacity,
        "capacity_pigeonhole": {
            "num_chain_scenarios": len(ids),
            "min_capacity_to_identify_all_chains": len(ids),
            "statement": "any record with m < 8 values merges two of the 8 exact lengths",
        },
        "graph_view_capacity": {
            "num_infinite_passive_view_classes": graph_class_count,
            "min_capacity_to_distinguish_all_passive_view_classes": graph_class_count,
            "C3_C6_separable_by_any_record_capacity": False,
        },
    }


# ---------------------------------------------------------------------------
# Intervention vs passive observation experiment
# ---------------------------------------------------------------------------


def build_intervention_section() -> dict:
    c3, c6 = cycle_graph(3), cycle_graph(6)
    max_depth = 8
    passive_equal = all(
        view_code(c3, 0, h) == view_code(c6, 0, h) for h in range(max_depth + 1)
    )
    assert passive_equal

    # Root marking alone adds no distinguishing information: views are already rooted.
    root_mark_equal = passive_equal

    # Active identity-return probe (clockwise direction supplied by local ports).
    return_time_c3 = _clockwise_return_time(3)
    return_time_c6 = _clockwise_return_time(6)
    assert return_time_c3 == 3 and return_time_c6 == 6

    # Single-lift edge-cut intervention: remove edge {0,1} from both C3 and C6.
    # In C6 this cuts one of the two lifts over the base edge {0,1}; the
    # remaining graph is a path rooted at endpoint 0.
    cut = frozenset({(0, 1)})
    post_c3 = [view_code(c3, 0, h, cut) for h in range(max_depth + 1)]
    post_c6 = [view_code(c6, 0, h, cut) for h in range(max_depth + 1)]
    min_cut_depth = next(
        (h for h in range(max_depth + 1) if post_c3[h] != post_c6[h]), None
    )
    assert min_cut_depth == 3
    assert post_c3[2] == post_c6[2]

    # Fibre-symmetric control: delete every C6 edge over the base edge {0,1}
    # (edges {0,1} and {3,4} under the 2-fold cover C6 -> C3).  The restricted
    # map remains a cover and the resulting local views are identical.
    fibre_block = frozenset({(0, 1), (3, 4)})
    sym_c3 = [view_code(c3, 0, h, cut) for h in range(max_depth + 1)]
    sym_c6 = [view_code(c6, 0, h, fibre_block) for h in range(max_depth + 1)]
    fibre_symmetric_equal = sym_c3 == sym_c6
    assert fibre_symmetric_equal

    return {
        "passive_observation": {
            "C3_vs_C6_passive_views_equal_all_depths_0_to_8": passive_equal,
            "root_mark_only_equal": root_mark_equal,
            "conclusion": "passive rooted view (even marked at root) cannot distinguish C3 from C6",
        },
        "intervention_return_probe": {
            "mechanism": "inject a marked token at root, move clockwise per local port, observe first return to the same event",
            "C3_outcome": return_time_c3,
            "C6_outcome": return_time_c6,
            "distinguishes": return_time_c3 != return_time_c6,
            "not_a_function_of_passive_view": passive_equal,
        },
        "intervention_single_lift_cut": {
            "mechanism": "delete incident edge {0,1} at root, then read passive rooted view at depth h",
            "C3_post_cut_view_depths_0_to_3": post_c3[:4],
            "C6_post_cut_view_depths_0_to_3": post_c6[:4],
            "depth_2_equal": post_c3[2] == post_c6[2],
            "min_depth_that_distinguishes": min_cut_depth,
            "distinguishes": min_cut_depth is not None,
        },
        "control_fibre_symmetric_cut": {
            "mechanism": "delete all C6 edges over base edge {0,1} ({0,1},{3,4}) and {0,1} in C3",
            "C3_post_cut_view_depths_0_to_4": sym_c3[:5],
            "C6_post_cut_view_depths_0_to_4": sym_c6[:5],
            "views_equal_all_depths_0_to_8": fibre_symmetric_equal,
            "conclusion": "a fibre-symmetric intervention descends to the base and preserves indistinguishability; a fibre-selective local intervention does not",
        },
        "contrast_summary": {
            "passive_C3_vs_C6_indistinguishable": passive_equal,
            "return_probe_distinguishes": return_time_c3 != return_time_c6,
            "single_lift_cut_min_depth": min_cut_depth,
            "fibre_symmetric_cut_indistinguishable": fibre_symmetric_equal,
        },
    }


# ---------------------------------------------------------------------------
# Run and write results
# ---------------------------------------------------------------------------


def run() -> dict:
    graph_section = build_graph_section()
    poset_section = build_poset_section()
    memory_section = build_memory_section(graph_section)
    intervention_section = build_intervention_section()

    checks = {
        "c3_c6_passive_views_equal_all_depths_0_to_14": graph_section[
            "c3_c6_covering_pair"
        ]["passive_views_equal_all_tested_depths"],
        "graph_partition_stabilised_at_depth": graph_section[
            "partition_stabilised_from_depth"
        ],
        "c3_c6_never_separated_pair_present": [
            "C3:v0",
            "C6:v0",
        ] in graph_section["never_separated_pairs"],
        "poset_causal_past_class_of_K2": [
            c for c in poset_section["views"]["causal_past_classes"] if "K2@1" in c
        ][0],
        "all_poset_full_fabric_features_reconstructible": all(
            v["reconstructible"]
            for v in poset_section["full_fabric_reconstructibility"].values()
        ),
        "access_limited_pair_same_view": True,
        "horizon_equals_saturating_counter": memory_section[
            "horizon_equals_saturating_counter"
        ],
        "intervention_single_lift_cut_min_depth": intervention_section[
            "intervention_single_lift_cut"
        ]["min_depth_that_distinguishes"],
        "fibre_symmetric_cut_equal": intervention_section[
            "control_fibre_symmetric_cut"
        ]["views_equal_all_depths_0_to_8"],
        "return_probe_outcomes": [
            intervention_section["intervention_return_probe"]["C3_outcome"],
            intervention_section["intervention_return_probe"]["C6_outcome"],
        ],
    }

    results = {
        "experiment": "L6_observer_views",
        "description": "Exact embedded-observer views: C3/C6 cover, paths/trees, causal horizon/accessible past, finite memory/record capacity, intervention vs passive observation.",
        "literature_anchor": {
            "source": "Krebs & Verbitsky (2015), Universal covers, color refinement, and two-variable counting logic: Lower bounds for the depth, LICS 2015, arXiv:1407.3175",
            "facts_used": [
                "sec. 2.1 p.6: universal cover U_x(G) has vertices the non-backtracking walks from x",
                "Fig. 1 p.2: C6 covers C3; infinite path is universal cover of both cycles",
                "Lemma 2.7 p.9: for connected graphs with at most n vertices, universal covers isomorphic iff 2n-1 truncations isomorphic",
            ],
        },
        "graph_fabric": graph_section,
        "poset_fabric": poset_section,
        "memory_and_record_capacity": memory_section,
        "intervention_vs_passive": intervention_section,
        "checks": checks,
    }
    return results


def main() -> None:
    results = run()
    RESULTS_PATH.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    print(f"wrote {RESULTS_PATH}")
    print(json.dumps(results["checks"], indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
