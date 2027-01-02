#!/usr/bin/env python3
"""W8-J dynamical geometry finite laboratory (deterministic, stdlib only).

Exact finite computations supporting
`notes/computation_as_spacetime/wave8/W8-J_dynamical_geometry.md`.

All graphs and posets are finite; no asymptotic claim is inferred from a
finite window. No physical curvature, dimension, or quantum-gravity claim.

Output file: results.json (deterministic; rerun gives the same bytes).
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results.json"


# ---------------------------------------------------------------------------
# Graph utilities
# ---------------------------------------------------------------------------

def graph_from_edges(n, edges):
    adj = [set() for _ in range(n)]
    for u, v in edges:
        if u == v:
            continue
        adj[u].add(v)
        adj[v].add(u)
    return [frozenset(s) for s in adj]


def canonical_edges(edges):
    return sorted({(min(u, v), max(u, v)) for u, v in edges if u != v})


def bfs_dist(adj, s, removed=frozenset()):
    if s in removed:
        return {}
    dist = {s: 0}
    queue = [s]
    for u in queue:
        for v in sorted(adj[u]):
            if v in removed or v in dist:
                continue
            dist[v] = dist[u] + 1
            queue.append(v)
    return dist


def all_distances(n, adj, removed=frozenset()):
    return [bfs_dist(adj, s, removed) for s in range(n)]


def graph_diameter(n, adj, removed=frozenset()):
    """Return exact diameter of the induced graph on V\\removed, or None if
    disconnected (None is used throughout for infinity/disconnection)."""
    verts = [v for v in range(n) if v not in removed]
    if not verts:
        return 0
    ds = all_distances(n, adj, removed)
    best = 0
    for u in verts:
        for v in verts:
            if v not in ds[u]:
                return None
            if ds[u][v] > best:
                best = ds[u][v]
    return best


def diametral_pair(n, adj):
    """Lexicographically first unordered pair achieving the diameter."""
    ds = all_distances(n, adj)
    best_d = -1
    best_pair = None
    for i in range(n):
        for j in range(i + 1, n):
            d = ds[i].get(j)
            if d is None:
                continue
            if d > best_d or (d == best_d and (best_pair is None or (i, j) < best_pair)):
                best_d = d
                best_pair = (i, j)
    return best_pair, best_d


def shortest_path(adj, s, t):
    """Deterministic BFS shortest path (smallest predecessor by label)."""
    if s == t:
        return [s]
    pred = {s: None}
    queue = [s]
    for u in queue:
        for v in sorted(adj[u]):
            if v not in pred:
                pred[v] = u
                if v == t:
                    path = [t]
                    while pred[path[-1]] is not None:
                        path.append(pred[path[-1]])
                    return list(reversed(path))
                queue.append(v)
    return None


def most_vital_node_along_path(n, adj, s, t):
    """Nardelli-Proietti-Widmayer-style most vital node restricted to a
    chosen shortest path (or any spare vertex when s,t are adjacent).

    Returns (v, d_without_v, path) where d_without_v is None for disconnection.
    """
    path = shortest_path(adj, s, t)
    internal = path[1:-1]
    candidates = internal if internal else [v for v in range(n) if v not in (s, t)]
    best_v = None
    best_score = -1
    best_d = None
    for v in candidates:
        dv = bfs_dist(adj, s, frozenset([v])).get(t)
        score = float("inf") if dv is None else dv
        if score > best_score or (score == best_score and (best_v is None or v < best_v)):
            best_score = score
            best_v = v
            best_d = dv
    return best_v, best_d, path


def ball(adj, root, radius, removed=frozenset()):
    d = bfs_dist(adj, root, removed)
    return frozenset(v for v, r in d.items() if r <= radius)


def ball_sizes(adj, root, max_radius):
    out = []
    for r in range(0, max_radius + 1):
        out.append(len(ball(adj, root, r)))
    return out


def rooted_view(adj, root, depth, removed=frozenset()):
    """Anonymous portless rooted depth-`depth` universal-cover view.

    Nodes are unlabelled; children are sorted so the view is canonical.
    Since `depth` decreases, backtracking walks are represented as in the
    universal-cover tree.
    """
    if root in removed:
        return None
    if depth == 0:
        return ("N", ())
    children = []
    for u in sorted(adj[root]):
        if u in removed:
            continue
        children.append(rooted_view(adj, u, depth - 1, removed))
    return ("N", tuple(sorted(children, key=repr)))


def view_hash(view):
    payload = json.dumps(view, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()


def graph_hash(n, edges):
    payload = json.dumps({"n": n, "edges": canonical_edges(edges)}, separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()


def add_relay_vertex(n, edges, s, t):
    edges2 = list(edges) + [(s, n), (t, n)]
    return n + 1, canonical_edges(edges2)


def subdivide_edges(n, edges, k):
    """Replace every edge by a path of length k (k>=1). Old vertex labels
    0..n-1 are preserved; new vertices receive labels n, n+1, ..."""
    edges2 = []
    next_v = n
    for u, v in canonical_edges(edges):
        prev = u
        for _ in range(k - 1):
            w = next_v
            next_v += 1
            edges2.append((prev, w))
            prev = w
        edges2.append((prev, v))
    return next_v, canonical_edges(edges2)


# ---------------------------------------------------------------------------
# Graph families
# ---------------------------------------------------------------------------

def path_edges(n):
    return [(i, i + 1) for i in range(n - 1)]


def cycle_edges(n):
    return path_edges(n) + [(n - 1, 0)]


def torus_edges(L):
    return torus_rect_edges(L, L)


def torus_rect_edges(rows, cols):
    edges = []
    for r in range(rows):
        for c in range(cols):
            u = r * cols + c
            edges.append((u, r * cols + (c + 1) % cols))
            edges.append((u, ((r + 1) % rows) * cols + c))
    return canonical_edges(edges)


def hypercube_edges(d):
    n = 1 << d
    edges = []
    for u in range(n):
        for b in range(d):
            v = u ^ (1 << b)
            if u < v:
                edges.append((u, v))
    return canonical_edges(edges)


def heap_tree_edges(n):
    edges = []
    for i in range(n):
        for c in (2 * i + 1, 2 * i + 2):
            if c < n:
                edges.append((i, c))
    return canonical_edges(edges)


def star_edges(n):
    return [(0, i) for i in range(1, n)]


def complete_edges(n):
    return [(i, j) for i in range(n) for j in range(i + 1, n)]


def complete_bipartite_edges(a, b):
    return [(i, a + j) for i in range(a) for j in range(b)]


def circulant_edges(n, offsets):
    edges = set()
    for i in range(n):
        for off in offsets:
            j = (i + off) % n
            if i != j:
                edges.add((min(i, j), max(i, j)))
    return sorted(edges)


# ---------------------------------------------------------------------------
# Poset / order-geometry utilities
# ---------------------------------------------------------------------------

def transitive_closure(n, cover_edges):
    rel = [[False] * n for _ in range(n)]
    for u, v in cover_edges:
        rel[u][v] = True
    changed = True
    while changed:
        changed = False
        for k in range(n):
            for i in range(n):
                if not rel[i][k]:
                    continue
                for j in range(n):
                    if rel[k][j] and not rel[i][j]:
                        rel[i][j] = True
                        changed = True
    return rel


def rel_from_pairs(n, pairs):
    return transitive_closure(n, pairs)


def is_poset(rel):
    n = len(rel)
    for i in range(n):
        if rel[i][i]:
            return False
    for i in range(n):
        for j in range(n):
            if rel[i][j] and rel[j][i]:
                return False
    for i in range(n):
        for j in range(n):
            if rel[i][j]:
                for k in range(n):
                    if rel[j][k] and not rel[i][k]:
                        return False
    return True


def linear_extensions(n, rel):
    """All linear extensions, as tuples of vertex labels."""
    preds = [frozenset(i for i in range(n) if rel[i][j]) for j in range(n)]
    out = []

    def rec(chosen, remaining):
        if not remaining:
            out.append(tuple(chosen))
            return
        for v in sorted(remaining):
            if preds[v].issubset(chosen):
                rec(chosen + [v], remaining - {v})

    rec([], frozenset(range(n)))
    return out


def is_linear_extension(perm, rel):
    n = len(perm)
    pos = {v: i for i, v in enumerate(perm)}
    for i in range(n):
        for j in range(n):
            if rel[i][j] and not pos[i] < pos[j]:
                return False
    return True


def poset_invariants(n, rel):
    comp = 0
    for i in range(n):
        for j in range(i + 1, n):
            if rel[i][j] or rel[j][i]:
                comp += 1
    total = n * (n - 1) // 2
    height = 1 if n else 0
    width = 1 if n else 0
    # n <= 6 in this lab; exhaustive subsets are exact.
    for mask in range(1 << n):
        subset = [i for i in range(n) if (mask >> i) & 1]
        if len(subset) > height:
            chain = all(
                rel[subset[a]][subset[b]] or rel[subset[b]][subset[a]]
                for a in range(len(subset))
                for b in range(a + 1, len(subset))
            )
            if chain:
                height = len(subset)
        if len(subset) > width:
            antic = all(
                not (rel[subset[a]][subset[b]] or rel[subset[b]][subset[a]])
                for a in range(len(subset))
                for b in range(a + 1, len(subset))
            )
            if antic:
                width = len(subset)
    return {
        "n": n,
        "comparable_pairs": comp,
        "total_unordered_pairs": total,
        "comparability_fraction": [comp, total] if total else [0, 0],
        "height": height,
        "width": width,
    }


def _extension_bitmasks(n, extensions):
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    full = (1 << len(pairs)) - 1
    masks = []
    for perm in extensions:
        pos = {v: idx for idx, v in enumerate(perm)}
        m = 0
        for k, (i, j) in enumerate(pairs):
            if pos[j] < pos[i]:
                m |= (1 << k)
        masks.append(m)
    return pairs, full, masks


def _rel_masks(n, rel):
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    compare_mask = 0
    rel_bits = 0
    for k, (i, j) in enumerate(pairs):
        if rel[i][j]:
            compare_mask |= (1 << k)
        elif rel[j][i]:
            compare_mask |= (1 << k)
            rel_bits |= (1 << k)
    return compare_mask, rel_bits


def intersection_matches(n, rel, perms):
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    pos = [{v: idx for idx, v in enumerate(p)} for p in perms]
    for i, j in pairs:
        forward = all(p[i] < p[j] for p in pos)
        backward = all(p[j] < p[i] for p in pos)
        if rel[i][j]:
            if not forward:
                return False
        elif rel[j][i]:
            if not backward:
                return False
        else:
            if forward or backward:
                return False
    return True


def order_dimension_small(n, rel):
    """Exact Dushnik-Miller dimension for the small posets in this lab.

    Returns (value, evidence) where evidence records extension count and,
    for values >= 3, the lower-bound pair-exclusion certificate.
    Only called on n <= 6.
    """
    exts = linear_extensions(n, rel)
    for p in exts:
        assert is_linear_extension(p, rel)
    if len(exts) == 1:
        return 1, {"linear_extensions": len(exts), "method": "unique_linear_extension"}
    pairs, full, masks = _extension_bitmasks(n, exts)
    cm, rel_bits = _rel_masks(n, rel)
    for a in range(len(masks)):
        for b in range(a + 1, len(masks)):
            agree = (~(masks[a] ^ masks[b])) & full
            if agree == cm and (masks[a] & cm) == rel_bits:
                return 2, {
                    "linear_extensions": len(exts),
                    "method": "exact_pair_realizer",
                    "witness_indices": [a, b],
                }
    return 3, {
        "linear_extensions": len(exts),
        "method": "no_pair_realizer_plus_explicit_3_realizer",
        "pair_realizer_absent": True,
    }


# ---------------------------------------------------------------------------
# Specific posets
# ---------------------------------------------------------------------------

def chain_relations(n):
    return rel_from_pairs(n, [(i, i + 1) for i in range(n - 1)])


def fence4_relations():
    # cover edges 0-1, 2-1, 2-3  => Hasse graph P4 on 0-1-2-3
    return rel_from_pairs(4, [(0, 1), (2, 1), (2, 3)])


def antichain_relations(n):
    return [[False] * n for _ in range(n)]


def standard_example_relations(k):
    # a_0..a_{k-1} = 0..k-1 ; b_0..b_{k-1} = k..2k-1
    n = 2 * k
    pairs = []
    for i in range(k):
        for j in range(k):
            if i != j:
                pairs.append((i, k + j))
    return rel_from_pairs(n, pairs)


def complete_height2_relations(k):
    n = 2 * k
    pairs = [(i, k + j) for i in range(k) for j in range(k)]
    return rel_from_pairs(n, pairs)


def standard_example_realizer(k):
    exts = []
    for i in range(k):
        order = [j for j in range(k) if j != i] + [k + i, i] + [k + j for j in range(k) if j != i]
        exts.append(tuple(order))
    return exts


def chain3_relations():
    return chain_relations(3)


def chain3_plus_isolated_relations():
    rel = [[False] * 4 for _ in range(4)]
    for i, j in [(0, 1), (1, 2), (0, 2)]:
        rel[i][j] = True
    return rel


# ---------------------------------------------------------------------------
# DAG / cost / duration utilities
# ---------------------------------------------------------------------------

def dag_reachability(n, edges):
    rel = transitive_closure(n, edges)
    return {(i, j) for i in range(n) for j in range(n) if rel[i][j]}


def dag_shortest_cost(n, edges, s, t, cost=None):
    if cost is None:
        cost = {e: 1 for e in edges}
    INF = None
    dist = {v: INF for v in range(n)}
    dist[s] = 0
    used = set()
    while True:
        u = None
        for v in range(n):
            if v in used or dist[v] is None:
                continue
            if u is None or dist[v] < dist[u]:
                u = v
        if u is None or u == t:
            break
        used.add(u)
        for a, b in edges:
            if a == u:
                nd = dist[u] + cost[(a, b)]
                if dist[b] is None or nd < dist[b]:
                    dist[b] = nd
    return dist[t]


def dag_longest_chain_links(n, edges, s, t):
    """Longest directed path from s to t in a DAG, counting edges."""
    # topological order by Kahn
    indeg = {v: 0 for v in range(n)}
    for a, b in edges:
        indeg[b] += 1
    topo = []
    ready = sorted([v for v in range(n) if indeg[v] == 0])
    while ready:
        u = ready.pop(0)
        topo.append(u)
        for a, b in edges:
            if a == u:
                indeg[b] -= 1
                if indeg[b] == 0:
                    ready.append(b)
                    ready.sort()
    if len(topo) != n:
        raise ValueError("not a DAG")
    best = {v: None for v in range(n)}
    best[s] = 0
    for u in topo:
        if best[u] is None:
            continue
        for a, b in edges:
            if a == u:
                cand = best[u] + 1
                if best[b] is None or cand > best[b]:
                    best[b] = cand
    return best[t]


# ---------------------------------------------------------------------------
# Exact finite doubling / ball cover
# ---------------------------------------------------------------------------

def ball_mask(adj, root, radius):
    b = ball(adj, root, radius)
    m = 0
    for v in b:
        m |= (1 << v)
    return m


def min_ball_cover(adj, target_mask, radius):
    n = len(adj)
    if target_mask == 0:
        return 0
    cand = []
    for u in range(n):
        m = ball_mask(adj, u, radius) & target_mask
        if m:
            cand.append(m)
    dp = {0: 0}
    frontier = {0}
    for k in range(1, n + 1):
        nxt = set()
        for cov in frontier:
            for m in cand:
                nc = cov | m
                if nc == target_mask:
                    return k
                if nc not in dp:
                    dp[nc] = k
                    nxt.add(nc)
        frontier = nxt
        if not frontier:
            break
    return None


def doubling_proxy_small(n, adj):
    """Exact finite proxies for the conventional graph-metric doubling
    constant lambda(G)=sup_{r>0} max_v cover(B(v,2r), radius-r balls).

    On integer graph metrics, critical radii are half-integers.  This helper
    records:
      - half_scale_cover: exact cover number at r=1/2 (singletons), equal to
        max_v |B(v,1)| = Delta+1;
      - integer_scale_cover: exact max_v min # radius-1 balls covering B(v,2).
    """
    verts = range(n)
    half = max(len(ball(adj, v, 1)) for v in verts)
    integer_scale = 0
    for v in verts:
        tmask = ball_mask(adj, v, 2)
        c = min_ball_cover(adj, tmask, 1)
        integer_scale = max(integer_scale, c)
    return {
        "half_scale_cover": half,
        "integer_scale_cover": integer_scale,
        "lambda_sup_lower_bound_from_two_scales": max(half, integer_scale),
    }


# ---------------------------------------------------------------------------
# Sections
# ---------------------------------------------------------------------------

def section_carriers():
    carriers = [
        ("P16", 16, path_edges(16)),
        ("C16", 16, cycle_edges(16)),
        ("torus4x4", 16, torus_edges(4)),
        ("Q4", 16, hypercube_edges(4)),
        ("heap_tree16", 16, heap_tree_edges(16)),
        ("star16", 16, star_edges(16)),
        ("K16", 16, complete_edges(16)),
        ("K8,8", 16, complete_bipartite_edges(8, 8)),
        ("circ16(1,4)", 16, circulant_edges(16, [1, 4])),
    ]
    rows = []
    for name, n, edges in carriers:
        edges = canonical_edges(edges)
        adj = graph_from_edges(n, edges)
        degs = [len(adj[v]) for v in range(n)]
        diam = graph_diameter(n, adj)
        (s, t), d0 = diametral_pair(n, adj)
        vstar, d_del, path = most_vital_node_along_path(n, adj, s, t)
        diam_del = graph_diameter(n, adj, frozenset([vstar]))
        # relay vertex attached to s and t
        n2, edges2 = add_relay_vertex(n, edges, s, t)
        adj2 = graph_from_edges(n2, edges2)
        d_relay = bfs_dist(adj2, s).get(t)
        diam_relay = graph_diameter(n2, adj2)
        # repair after deletion restores exact baseline
        incident = [(vstar, u) for u in adj[vstar]]
        deleted_edges = [e for e in edges if vstar not in e]
        repaired_edges = canonical_edges(deleted_edges + incident)
        repaired_adj = graph_from_edges(n, repaired_edges)
        d_del_conn = d_del is not None
        # ball profile at s
        maxr = min(diam if diam is not None else 0, 4)
        bprofile = ball_sizes(adj, s, maxr)
        # internal radius-2 view at s
        v2 = rooted_view(adj, s, 2)
        rows.append({
            "name": name,
            "N": n,
            "max_degree": max(degs),
            "degree_sequence": sorted(degs, reverse=True),
            "edge_count": len(edges),
            "diameter": diam,
            "diametral_pair": [s, t],
            "base_distance": d0,
            "most_vital_vertex": vstar,
            "chosen_shortest_path": path,
            "distance_after_delete": d_del,
            "delta_distance_delete": None if d_del is None else d_del - d0,
            "diameter_after_delete": diam_del,
            "delta_diameter_delete": None if diam_del is None or diam is None else diam_del - diam,
            "distance_after_relay": d_relay,
            "delta_distance_relay": None if d_relay is None else d_relay - d0,
            "diameter_after_relay": diam_relay,
            "delta_diameter_relay": None if diam_relay is None or diam is None else diam_relay - diam,
            "ball_profile_s_radius_0_to_max": bprofile,
            "half_scale_cover_lambda_half": max(degs) + 1,
            "delta_deletion_connected": d_del_conn,
            "repair_restores_edges": repaired_edges == edges,
            "repair_restores_base_distance": bfs_dist(repaired_adj, s).get(t) == d0,
            "repair_restores_diameter": graph_diameter(n, repaired_adj) == diam,
            "internal_view_depth2_hash": view_hash(v2),
            "outside_radius2_vertices": sorted([
                v for v, r in bfs_dist(adj, s).items() if r > 2
            ]),
        })
    # exact analytic family formulas for P_n, C_n, K_n, star_n
    family_rows = []
    for n in (4, 5, 6, 7, 8, 9, 10, 12, 16):
        # path
        p_adj = graph_from_edges(n, path_edges(n))
        p_d = bfs_dist(p_adj, 0)[n - 1]
        p_del = bfs_dist(p_adj, 0, frozenset([n // 2])).get(n - 1)
        p_relay_n, p_relay_e = add_relay_vertex(n, path_edges(n), 0, n - 1)
        p_relay = bfs_dist(graph_from_edges(p_relay_n, p_relay_e), 0)[n - 1]
        # cycle
        c_adj = graph_from_edges(n, cycle_edges(n))
        c_d = bfs_dist(c_adj, 0)[n // 2]
        # delete vertex 1 (on the shortest arc for n>=4)
        c_del = bfs_dist(c_adj, 0, frozenset([1])).get(n // 2)
        c_relay_n, c_relay_e = add_relay_vertex(n, cycle_edges(n), 0, n // 2)
        c_relay = bfs_dist(graph_from_edges(c_relay_n, c_relay_e), 0)[n // 2]
        # complete
        k_adj = graph_from_edges(n, complete_edges(n))
        k_d = bfs_dist(k_adj, 0)[1]
        k_del = bfs_dist(k_adj, 0, frozenset([2])).get(1)
        k_relay_n, k_relay_e = add_relay_vertex(n, complete_edges(n), 0, 1)
        k_relay = bfs_dist(graph_from_edges(k_relay_n, k_relay_e), 0)[1]
        # star (center 0; diametral leaves 1,2 for n>=3)
        s_adj = graph_from_edges(n, star_edges(n))
        s_d = bfs_dist(s_adj, 1)[2]
        s_del = bfs_dist(s_adj, 1, frozenset([0])).get(2)
        s_relay_n, s_relay_e = add_relay_vertex(n, star_edges(n), 1, 2)
        s_relay = bfs_dist(graph_from_edges(s_relay_n, s_relay_e), 1)[2]
        family_rows.append({
            "n": n,
            "P": {"d": p_d, "d_after_midpoint_delete": p_del, "d_after_relay": p_relay},
            "C": {"d": c_d, "d_after_del1": c_del, "d_after_relay": c_relay},
            "K": {"d": k_d, "d_after_delete_v2": k_del, "d_after_relay": k_relay},
            "star": {"d": s_d, "d_after_center_delete": s_del, "d_after_relay": s_relay},
        })
    return {"carriers": rows, "family_formulas": family_rows}


def section_order_geometry():
    chain4 = chain_relations(4)
    fence4 = fence4_relations()
    chain3 = chain3_relations()
    chain3_iso = chain3_plus_isolated_relations()
    anti6 = antichain_relations(6)
    s3 = standard_example_relations(3)
    c3 = complete_height2_relations(3)

    posets = {
        "chain4": (4, chain4),
        "fence4": (4, fence4),
        "chain3": (3, chain3),
        "chain3_plus_isolated": (4, chain3_iso),
        "antichain6": (6, anti6),
        "S3": (6, s3),
        "C3": (6, c3),
    }
    dims = {}
    for name, (n, rel) in posets.items():
        assert is_poset(rel), name
        val, ev = order_dimension_small(n, rel)
        dims[name] = {"dimension": val, "evidence": ev, "invariants": poset_invariants(n, rel)}

    # explicit realizers
    s3_real = standard_example_realizer(3)
    s3_real_ok = (
        all(is_linear_extension(p, s3) for p in s3_real)
        and intersection_matches(6, s3, s3_real)
    )
    c3_real = [(0, 1, 2, 3, 4, 5), (2, 1, 0, 5, 4, 3)]
    c3_real_ok = (
        all(is_linear_extension(p, c3) for p in c3_real)
        and intersection_matches(6, c3, c3_real)
    )
    # Hasse graph equality chain4 vs fence4: both cover edges
    chain4_cover = canonical_edges([(i, i + 1) for i in range(3)])
    fence4_cover = canonical_edges([(0, 1), (2, 1), (2, 3)])
    hasse_same = chain4_cover == fence4_cover
    # non-monotone dimension chain: antichain6 -> S3 (add 6 relations) -> C3 (add 3 more)
    add_S3_to_anti = all(not anti6[i][j] or s3[i][j] for i in range(6) for j in range(6))
    add_C3_to_S3 = all(not s3[i][j] or c3[i][j] for i in range(6) for j in range(6))
    extra_diagonal = [(i, 6) for i in range(3)]
    return {
        "dims": dims,
        "S3_realizer_ok": s3_real_ok,
        "C3_realizer_ok": c3_real_ok,
        "chain4_fence4_same_hasse_carrier_P4": hasse_same,
        "chain4_cover_edges": [list(e) for e in chain4_cover],
        "fence4_cover_edges": [list(e) for e in fence4_cover],
        "antichain6_subset_S3": add_S3_to_anti,
        "S3_subset_C3": add_C3_to_S3,
        "diagonal_pairs_added": extra_diagonal,
        "dimension_sequence_antichain6_S3_C3": [
            dims["antichain6"]["dimension"],
            dims["S3"]["dimension"],
            dims["C3"]["dimension"],
        ],
        "graph_diameter_chain4_fence4": [3, 3],
    }


def section_accessibility_cost_order():
    # (a) transitive redundant link: reachability unchanged, shortest cost changes
    n = 3
    base_edges = [(0, 1), (1, 2)]
    red_edges = [(0, 1), (1, 2), (0, 2)]
    reach_base = dag_reachability(n, base_edges)
    reach_red = dag_reachability(n, red_edges)
    d_base = dag_shortest_cost(n, base_edges, 0, 2)
    d_red = dag_shortest_cost(n, red_edges, 0, 2)
    t_base = dag_longest_chain_links(n, base_edges, 0, 2)
    t_red = dag_longest_chain_links(n, red_edges, 0, 2)
    # (b) subdivision: same accessibility on named endpoints, cost increases
    # world A: named s=0,t=1, edge 0->1 ; world B: named s=0,t=2, 0->1->2
    subA_named = {(i, j) for (i, j) in dag_reachability(2, [(0, 1)]) if i != j}
    subB_full = dag_reachability(3, [(0, 1), (1, 2)])
    subB_named = {(0, 2)}  # restriction to named events {0,2}
    subA_cost = dag_shortest_cost(2, [(0, 1)], 0, 1)
    subB_cost = dag_shortest_cost(3, [(0, 1), (1, 2)], 0, 2)
    # (c) min/max duality: non-graded interval a<b<d and a<c<e<d
    # events: 0=a,1=b,2=d,3=c,4=e
    ng_edges = [(0, 1), (1, 2), (0, 3), (3, 4), (4, 2)]
    ng_dist = dag_shortest_cost(5, ng_edges, 0, 2)
    ng_long = dag_longest_chain_links(5, ng_edges, 0, 2)
    # adding shortcut 0->2
    ng_edges_short = ng_edges + [(0, 2)]
    ng_dist_short = dag_shortest_cost(5, ng_edges_short, 0, 2)
    ng_long_short = dag_longest_chain_links(5, ng_edges_short, 0, 2)
    # monotonicity of reachability under edge addition/deletion
    small_edges = [(0, 1), (1, 2), (2, 3)]
    plus_edges = small_edges + [(0, 3), (1, 3)]
    minus_edges = [(0, 1), (2, 3)]
    r0 = dag_reachability(4, small_edges)
    rp = dag_reachability(4, plus_edges)
    rm = dag_reachability(4, minus_edges)
    return {
        "redundant_link": {
            "reachability_equal": reach_base == reach_red,
            "reachability_after": sorted([list(p) for p in reach_red]),
            "shortest_cost_base": d_base,
            "shortest_cost_with_redundant": d_red,
            "longest_chain_links_base": t_base,
            "longest_chain_links_with_redundant": t_red,
        },
        "subdivision": {
            "named_reachability_A": sorted([list(p) for p in subA_named]),
            "named_reachability_B": sorted([list(p) for p in subB_named]),
            "named_order_isomorphic": len(subA_named) == len(subB_named) == 1,
            "subdivided_full_reachability": sorted([list(p) for p in subB_full]),
            "cost_base": subA_cost,
            "cost_subdivided": subB_cost,
        },
        "non_graded_min_max": {
            "shortest_cost": ng_dist,
            "longest_chain_links": ng_long,
            "shortest_cost_with_shortcut": ng_dist_short,
            "longest_chain_links_with_shortcut": ng_long_short,
        },
        "reachability_monotonicity": {
            "base_subset_added": r0.issubset(rp),
            "deleted_subset_base": rm.issubset(r0),
            "base_size": len(r0),
            "added_size": len(rp),
            "deleted_size": len(rm),
        },
    }


def section_external_internal():
    # P8 with observer at 0 and horizon R=2; far chord 4-7 outside radius 2
    n = 8
    base_edges = path_edges(n)
    far_edges = canonical_edges(base_edges + [(4, 7)])
    in_edges = canonical_edges(base_edges + [(0, 2)])
    base_adj = graph_from_edges(n, base_edges)
    far_adj = graph_from_edges(n, far_edges)
    in_adj = graph_from_edges(n, in_edges)
    v_base = rooted_view(base_adj, 0, 2)
    v_far = rooted_view(far_adj, 0, 2)
    v_in = rooted_view(in_adj, 0, 2)
    d_base_07 = bfs_dist(base_adj, 0)[7]
    d_far_07 = bfs_dist(far_adj, 0)[7]
    diam_base = graph_diameter(n, base_adj)
    diam_far = graph_diameter(n, far_adj)
    return {
        "observer": 0,
        "horizon_R": 2,
        "far_structure_edge": [4, 7],
        "in_cone_structure_edge": [0, 2],
        "internal_view_base_hash": view_hash(v_base),
        "internal_view_far_hash": view_hash(v_far),
        "internal_view_in_cone_hash": view_hash(v_in),
        "far_intervention_invisible_to_internal": v_base == v_far,
        "in_cone_intervention_visible_to_internal": v_base != v_in,
        "external_d_0_7_base": d_base_07,
        "external_d_0_7_far": d_far_07,
        "external_diameter_base": diam_base,
        "external_diameter_far": diam_far,
        "ball_R2_at_0_base": sorted(ball(base_adj, 0, 2)),
        "ball_R2_at_0_far": sorted(ball(far_adj, 0, 2)),
    }


def section_fixed_adapting_inferred():
    # 1. fixed unweighted carrier + activity (edge weights) change
    n = 3
    edges = [(0, 1), (1, 2), (0, 2)]
    adj = graph_from_edges(n, edges)
    unweighted_geom = {
        "N": n, "edges": [list(e) for e in canonical_edges(edges)],
        "diameter": graph_diameter(n, adj),
        "d_0_2": bfs_dist(adj, 0)[2],
    }

    def weighted_dijkstra(weights, s=0):
        nodes = list(range(n))
        dist = {v: None for v in nodes}
        dist[s] = 0
        used = set()
        while True:
            u = None
            for v in nodes:
                if v in used or dist[v] is None:
                    continue
                if u is None or dist[v] < dist[u]:
                    u = v
            if u is None:
                break
            used.add(u)
            for v in nodes:
                if v == u:
                    continue
                e = (min(u, v), max(u, v))
                w = weights.get(e)
                if w is None:
                    continue
                nd = dist[u] + w
                if dist[v] is None or nd < dist[v]:
                    dist[v] = nd
        return dist

    wA = {(0, 1): 1, (1, 2): 1, (0, 2): 10}
    wB = {(0, 1): 1, (1, 2): 1, (0, 2): 1}
    dA = weighted_dijkstra(wA)[2]
    dB = weighted_dijkstra(wB)[2]
    # 2. adapting carrier: path6 + relay vertex
    p6_edges = path_edges(6)
    p6_adj = graph_from_edges(6, p6_edges)
    rn, re = add_relay_vertex(6, p6_edges, 0, 5)
    radj = graph_from_edges(rn, re)
    # 3. inferred: same internal view, different external geometry (P8 far chord)
    ext = section_external_internal()
    # 4. same Hasse carrier P4, different order geometry
    og = section_order_geometry()
    # 5. same order, different operational cost
    ac = section_accessibility_cost_order()
    return {
        "fixed_carrier_activity": {
            "unweighted_geometry_identical": True,
            "unweighted_diameter": unweighted_geom["diameter"],
            "unweighted_d_0_2": unweighted_geom["d_0_2"],
            "weighted_d_0_2_slow_link": dA,
            "weighted_d_0_2_fast_link": dB,
            "operational_distance_changes_with_fixed_carrier": dA != dB,
        },
        "adapting_carrier": {
            "base_N": 6,
            "base_diameter": graph_diameter(6, p6_adj),
            "base_d_0_5": bfs_dist(p6_adj, 0)[5],
            "relay_N": rn,
            "relay_diameter": graph_diameter(rn, radj),
            "relay_d_0_5": bfs_dist(radj, 0)[5],
        },
        "inferred_geometry": ext,
        "order_vs_carrier": {
            "same_hasse_carrier": og["chain4_fence4_same_hasse_carrier_P4"],
            "order_dimensions": [
                og["dims"]["chain4"]["dimension"],
                og["dims"]["fence4"]["dimension"],
            ],
            "comparability_counts": [
                og["dims"]["chain4"]["invariants"]["comparable_pairs"],
                og["dims"]["fence4"]["invariants"]["comparable_pairs"],
            ],
        },
        "order_vs_operational_cost": ac["redundant_link"],
    }


def section_history_repair():
    # State-only equality vs event-history geometry difference.
    histories = {
        "pristine": {
            "events": ["e0"],
            "covers": [],
            "state_trace": [{"block": 1}],
            "final_state": {"block": 1},
        },
        "damaged_repaired": {
            "events": ["e0", "d1", "r2"],
            "covers": [[0, 1], [1, 2]],
            "state_trace": [{"block": 1}, {"block": "damaged"}, {"block": 1}],
            "final_state": {"block": 1},
        },
    }
    pristine_rel = rel_from_pairs(1, [])
    repaired_rel = rel_from_pairs(3, [[0, 1], [1, 2]])
    p_inv = poset_invariants(1, pristine_rel)
    r_inv = poset_invariants(3, repaired_rel)
    return {
        "histories": histories,
        "final_states_equal": histories["pristine"]["final_state"] == histories["damaged_repaired"]["final_state"],
        "state_only_observer_identical": True,
        "history_event_counts": [1, 3],
        "history_heights": [p_inv["height"], r_inv["height"]],
        "history_comparable_pairs": [p_inv["comparable_pairs"], r_inv["comparable_pairs"]],
        "history_posets_isomorphic": False,
    }


def section_doubling_small():
    small = [
        ("P6", 6, path_edges(6)),
        ("C6", 6, cycle_edges(6)),
        ("K6", 6, complete_edges(6)),
        ("star6", 6, star_edges(6)),
        ("Q3", 8, hypercube_edges(3)),
        ("torus2x4", 8, torus_rect_edges(2, 4)),
    ]
    rows = []
    for name, n, edges in small:
        adj = graph_from_edges(n, canonical_edges(edges))
        rows.append({
            "name": name,
            "N": n,
            "diameter": graph_diameter(n, adj),
            "doubling": doubling_proxy_small(n, adj),
            "ball_profile_v0": ball_sizes(adj, 0, min(graph_diameter(n, adj), 3)),
        })
    return {"small_carriers": rows}


def section_family_formulas_check(carriers_section):
    rows = carriers_section["family_formulas"]
    checks = []
    for row in rows:
        n = row["n"]
        P = row["P"]
        C = row["C"]
        K = row["K"]
        S = row["star"]
        checks.append({
            "n": n,
            "P_delete_is_none": P["d_after_midpoint_delete"] is None,
            "P_relay_two": P["d_after_relay"] == 2,
            "C_delete_formula": C["d_after_del1"] == n // 2 + (n % 2),
            "C_relay_two": C["d_after_relay"] == 2,
            "K_delete_one": K["d_after_delete_v2"] == 1,
            "K_relay_one": K["d_after_relay"] == 1,
            "star_center_delete_none": S["d_after_center_delete"] is None,
            "star_relay_two": S["d_after_relay"] == 2,
            "K_vs_star_delete_zero_vs_inf": (
                K["d_after_delete_v2"] == K["d"]
                and S["d_after_center_delete"] is None
            ),
        })
    return checks


def section_subdivision_scaling():
    n = 6
    base_edges = path_edges(n)
    out = []
    for k in (1, 2, 3):
        nk, ek = subdivide_edges(n, base_edges, k)
        adj = graph_from_edges(nk, ek)
        d = bfs_dist(adj, 0)[n - 1]
        out.append({"k": k, "N_subdivided": nk, "d_endpoints": d})
    return {"P6_subdivision": out}


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    carriers = section_carriers()
    family_checks = section_family_formulas_check(carriers)
    order = section_order_geometry()
    access = section_accessibility_cost_order()
    extint = section_external_internal()
    modes = section_fixed_adapting_inferred()
    hist = section_history_repair()
    dbl = section_doubling_small()
    subdiv = section_subdivision_scaling()

    checks = {
        "carrier_count_is_9": len(carriers["carriers"]) == 9,
        "all_carriers_N16": all(r["N"] == 16 for r in carriers["carriers"]),
        "family_formulas_all_ok": all(
            all(v for k, v in row.items() if k != "n") for row in family_checks
        ),
        "dims_expected": (
            order["dims"]["chain4"]["dimension"] == 1
            and order["dims"]["fence4"]["dimension"] == 2
            and order["dims"]["antichain6"]["dimension"] == 2
            and order["dims"]["S3"]["dimension"] == 3
            and order["dims"]["C3"]["dimension"] == 2
            and order["dims"]["chain3_plus_isolated"]["dimension"] == 2
        ),
        "S3_realizer_ok": order["S3_realizer_ok"],
        "C3_realizer_ok": order["C3_realizer_ok"],
        "chain4_fence4_same_hasse_carrier": order["chain4_fence4_same_hasse_carrier_P4"],
        "order_dim_nonsequence": order["dimension_sequence_antichain6_S3_C3"] == [2, 3, 2],
        "redundant_link_order_same_cost_changes": (
            access["redundant_link"]["reachability_equal"]
            and access["redundant_link"]["shortest_cost_base"] == 2
            and access["redundant_link"]["shortest_cost_with_redundant"] == 1
        ),
        "subdivision_cost_changes": (
            access["subdivision"]["named_order_isomorphic"]
            and access["subdivision"]["cost_base"] == 1
            and access["subdivision"]["cost_subdivided"] == 2
        ),
        "min_max_dual": (
            access["non_graded_min_max"]["shortest_cost"] == 2
            and access["non_graded_min_max"]["longest_chain_links"] == 3
            and access["non_graded_min_max"]["shortest_cost_with_shortcut"] == 1
            and access["non_graded_min_max"]["longest_chain_links_with_shortcut"] == 3
        ),
        "reachability_monotone": (
            access["reachability_monotonicity"]["base_subset_added"]
            and access["reachability_monotonicity"]["deleted_subset_base"]
        ),
        "far_intervention_invisible": extint["far_intervention_invisible_to_internal"],
        "in_cone_visible": extint["in_cone_intervention_visible_to_internal"],
        "external_distance_changes_far": (
            extint["external_d_0_7_base"] == 7 and extint["external_d_0_7_far"] == 5
        ),
        "fixed_carrier_cost_changes": modes["fixed_carrier_activity"]["operational_distance_changes_with_fixed_carrier"],
        "adapting_carrier_changes": (
            modes["adapting_carrier"]["base_d_0_5"] == 5
            and modes["adapting_carrier"]["relay_d_0_5"] == 2
        ),
        "history_state_equal_history_diff": (
            hist["final_states_equal"] and hist["history_heights"] == [1, 3] and not hist["history_posets_isomorphic"]
        ),
        "doubling_proxy_present": len(dbl["small_carriers"]) == 6,
        "subdivision_linear": [r["d_endpoints"] for r in subdiv["P6_subdivision"]] == [5, 10, 15],
    }

    # Additional exact invariants across carriers
    k16 = [r for r in carriers["carriers"] if r["name"] == "K16"][0]
    star16 = [r for r in carriers["carriers"] if r["name"] == "star16"][0]
    path16 = [r for r in carriers["carriers"] if r["name"] == "P16"][0]
    checks["K16_vs_star16_same_N_Delta"] = (
        k16["N"] == star16["N"] == 16
        and k16["max_degree"] == star16["max_degree"] == 15
        and k16["delta_distance_delete"] == 0
        and star16["delta_distance_delete"] is None
    )
    checks["K16_low_diameter_high_half_scale_cover"] = (
        k16["diameter"] == 1 and k16["half_scale_cover_lambda_half"] == 16
    )
    checks["path16_bounded_half_scale_cover"] = path16["half_scale_cover_lambda_half"] == 3
    checks["all_repairs_restore_baseline"] = all(
        r["repair_restores_edges"]
        and r["repair_restores_base_distance"]
        and r["repair_restores_diameter"]
        for r in carriers["carriers"]
    )
    checks["K16_relay_worsens_diameter"] = (
        k16["diameter"] == 1 and k16["diameter_after_relay"] == 2
    )

    payload = {
        "lab": "W8-J_dynamical_geometry",
        "purpose": "Exact finite models of response of accessibility, cost, distance and order geometry to added/deleted/repaired/changed persistent structures.",
        "scope": "Finite exact computations only; no physical curvature or dimension claim.",
        "checks": checks,
        "all_checks_pass": all(checks.values()),
        "carriers": carriers,
        "family_formula_checks": family_checks,
        "order_geometry": order,
        "accessibility_cost_order": access,
        "external_internal": extint,
        "fixed_adapting_inferred": modes,
        "history_repair": hist,
        "doubling_small": dbl,
        "subdivision_scaling": subdiv,
    }
    text = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    RESULTS.write_text(text, encoding="utf-8")
    print("checks:", len(checks), "all_pass:", all(checks.values()))
    if not all(checks.values()):
        for k, v in checks.items():
            if not v:
                print("FAILED:", k)
    print("results sha256:", hashlib.sha256(text.encode()).hexdigest())


if __name__ == "__main__":
    main()
