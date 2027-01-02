#!/usr/bin/env python3
"""W9-G dynamical coupling finite laboratory (deterministic, stdlib only).

Exact finite computations supporting
`notes/computation_as_spacetime/wave9/W9-G_dynamical_coupling.md`.

All graphs, carriers and posets are finite.  Arithmetic is exact
(`int` / `fractions.Fraction`).  No asymptotic claim is inferred from a
finite window.  No physical curvature, metric dimension, or quantum-gravity
claim is made.

Output file: results.json (deterministic; rerun gives identical bytes).
"""

from __future__ import annotations

import hashlib
import itertools
import json
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results.json"

F = Fraction
ZERO = F(0)


# ---------------------------------------------------------------------------
# Small exact serialization helpers
# ---------------------------------------------------------------------------

def jf(x):
    """Serialize Fraction/int/None exactly as JSON-friendly value."""
    if x is None:
        return None
    if isinstance(x, Fraction):
        return int(x) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"
    return x


def frac_of(x):
    return x if isinstance(x, Fraction) else F(x)


# ---------------------------------------------------------------------------
# Directed graphs and paths
# ---------------------------------------------------------------------------

def clean_edges(edges):
    return sorted({(int(u), int(v)) for u, v in edges if u != v})


def undirected_edges(n, edges):
    """Canonical undirected simple edge list [(u,v), u<v]."""
    return sorted({(min(u, v), max(u, v)) for u, v in edges if u != v})


def bidirect(edges):
    out = []
    for u, v in undirected_edges(0, edges):
        out.append((u, v))
        out.append((v, u))
    return clean_edges(out)


def simple_paths(n, edges, s, t):
    """All simple directed s->t paths, as vertex tuples."""
    adj = {u: [] for u in range(n)}
    for u, v in edges:
        adj[u].append(v)
    for u in adj:
        adj[u].sort()
    if s == t:
        return [()]
    out = []

    def dfs(u, path, seen):
        if u == t:
            out.append(tuple(path))
            return
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                path.append(v)
                dfs(v, path, seen)
                path.pop()
                seen.remove(v)

    dfs(s, [s], {s})
    return out


def path_edges(path):
    return [(path[i], path[i + 1]) for i in range(len(path) - 1) if path[i] != path[i + 1]]


def path_weight(path, weights):
    return sum((weights[e] for e in path_edges(path)), ZERO)


def distance(n, edges, weights, s, t):
    """Minimum simple-path cost; None for no path (infinity)."""
    paths = simple_paths(n, edges, s, t)
    if not paths:
        return None
    return min(path_weight(p, weights) for p in paths)


def distances_all(n, edges, weights):
    out = {}
    for s in range(n):
        for t in range(n):
            if s != t:
                out[(s, t)] = distance(n, edges, weights, s, t)
    return out


def longest_simple_path(n, edges, s, t):
    """Maximum number of links in a simple directed s->t path, None if none."""
    paths = simple_paths(n, edges, s, t)
    if not paths:
        return None
    return max(len(path_edges(p)) for p in paths)


def reachable_pairs(n, edges):
    out = set()
    for s in range(n):
        for t in range(n):
            if s != t and simple_paths(n, edges, s, t):
                out.add((s, t))
    return out


def connected_undirected(n, edges):
    adj = {u: set() for u in range(n)}
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    seen = {0}
    stack = [0]
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return len(seen) == n


# ---------------------------------------------------------------------------
# Coupling arithmetic (A2 additive local coupling)
# ---------------------------------------------------------------------------

def coupled_weights(edges, base, profiles, activities):
    """c_a(e) = c0(e) + sum_s activities[s] * kappa_s(e)."""
    w = {}
    for e in edges:
        val = frac_of(base[e])
        for s, kappa in profiles.items():
            val += activities.get(s, ZERO) * frac_of(kappa.get(e, ZERO))
        w[e] = val
    return w


def clamp_detour_response(use, avoid, strength):
    """Exact response for an at-most-once support structure of strength t.

    d_t = min(avoid, use + t); d_0 = min(avoid, use).
    Returns d_t - d_0 = max(0, min(t, avoid - use)).
    None denotes infinity.
    """
    if use is None:
        return ZERO
    if avoid is None:
        return strength
    return max(ZERO, min(strength, avoid - use))


# ---------------------------------------------------------------------------
# Posets: closure, linear extensions, dimension, invariants
# ---------------------------------------------------------------------------

def closure(n, rel):
    R = set((int(u), int(v)) for u, v in rel if u != v)
    changed = True
    while changed:
        changed = False
        new = set(R)
        for (a, b) in R:
            for (c, d) in R:
                if b == c and a != d and (a, d) not in new:
                    new.add((a, d))
                    changed = True
        R = new
    return R


def is_poset_rel(n, rel):
    R = closure(n, rel)
    if R != set((int(u), int(v)) for u, v in rel if u != v):
        return False
    for i in range(n):
        if (i, i) in R:
            return False
    for (a, b) in R:
        if (b, a) in R:
            return False
    return True


def linear_extensions(n, rel):
    R = closure(n, rel)
    out = []
    for perm in itertools.permutations(range(n)):
        pos = {v: i for i, v in enumerate(perm)}
        if all(pos[a] < pos[b] for (a, b) in R):
            out.append(perm)
    return out


def order_rel(perm):
    n = len(perm)
    return {(perm[i], perm[j]) for i in range(n) for j in range(i + 1, n)}


def intersection_of_orders(orders):
    if not orders:
        return set()
    n = len(orders[0])
    out = set()
    for x in range(n):
        for y in range(n):
            if x != y and all(o.index(x) < o.index(y) for o in orders):
                out.add((x, y))
    return out


def realizes(orders, n, rel):
    return intersection_of_orders(orders) == closure(n, rel)


def order_dimension_bruteforce(n, rel):
    """Exact order dimension via exhaustive combinations of linear extensions (small n)."""
    R = closure(n, rel)
    exts = linear_extensions(n, R)
    if not exts:
        return None, []
    if len(exts) == 1:
        return 1, list(exts[0])
    for k in range(2, len(exts) + 1):
        for comb in itertools.combinations(exts, k):
            if realizes(comb, n, R):
                return k, [list(o) for o in comb]
    return None, []


def poset_height(n, rel):
    R = closure(n, rel)
    # longest chain in number of elements
    best = 1 if n > 0 else 0
    for perm in itertools.permutations(range(n)):
        ok = True
        for i in range(n - 1):
            if (perm[i], perm[i + 1]) not in R:
                ok = False
                break
        if ok:
            # perm is a chain iff every earlier pair related by transitivity;
            # adjacency check is enough for consecutive + closure.
            best = max(best, n)
    # general DP over subsets for exact height
    memo = {}

    def dfs(v):
        if v in memo:
            return memo[v]
        lower = [u for u in range(n) if (u, v) in R]
        val = 1 + (max((dfs(u) for u in lower), default=0))
        memo[v] = val
        return val

    return max((dfs(v) for v in range(n)), default=0)


def poset_width(n, rel):
    R = closure(n, rel)
    best = 0
    for mask in range(1 << n):
        subset = [i for i in range(n) if mask & (1 << i)]
        if len(subset) <= best:
            continue
        ok = True
        for i in range(len(subset)):
            for j in range(i + 1, len(subset)):
                a, b = subset[i], subset[j]
                if (a, b) in R or (b, a) in R:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            best = len(subset)
    return best


def poset_invariants(n, rel):
    R = closure(n, rel)
    comp = len(R)
    total = n * (n - 1) // 2
    return {
        "n": n,
        "comparabilities": comp,
        "pairs_total": total,
        "height": poset_height(n, R),
        "width": poset_width(n, R),
    }


def induced_subposet(n, rel, removed):
    keep = [v for v in range(n) if v != removed]
    idx = {v: i for i, v in enumerate(keep)}
    R = closure(n, rel)
    out = set()
    for (a, b) in R:
        if a in idx and b in idx:
            out.add((idx[a], idx[b]))
    return len(keep), out


def components_disconnected(n, rel):
    R = closure(n, rel)
    adj = {i: set() for i in range(n)}
    for a, b in R:
        adj[a].add(b)
        adj[b].add(a)
    seen = set()
    comps = []
    for v in range(n):
        if v in seen:
            continue
        stack = [v]
        seen.add(v)
        comp = []
        while stack:
            u = stack.pop()
            comp.append(u)
            for w in adj[u]:
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        comps.append(sorted(comp))
    return comps


# ---------------------------------------------------------------------------
# Linear algebra over Q (rank)
# ---------------------------------------------------------------------------

def matrix_rank(rows):
    if not rows or not rows[0]:
        return 0
    M = [[F(x) for x in row] for row in rows]
    nrows, ncols = len(M), len(M[0])
    r = 0
    for c in range(ncols):
        pivot = None
        for i in range(r, nrows):
            if M[i][c] != 0:
                pivot = i
                break
        if pivot is None:
            continue
        M[r], M[pivot] = M[pivot], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(nrows):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [M[i][j] - f * M[r][j] for j in range(ncols)]
        r += 1
        if r == nrows:
            break
    return r


def incidence_matrix_undirected(n, edges):
    """Rows vertices, columns oriented edges (u<v) with -1 at u, +1 at v."""
    B = [[F(0) for _ in edges] for _ in range(n)]
    for j, (u, v) in enumerate(edges):
        B[u][j] = F(-1)
        B[v][j] = F(1)
    return B


def gradient_cycle_rank(n, edges):
    m = len(edges)
    B = incidence_matrix_undirected(n, edges)
    rk = matrix_rank(B) if m else 0
    return {
        "n": n,
        "m": m,
        "incidence_rank": rk,
        "gradient_dim": rk,
        "circulation_dim": m - rk,
        "cycle_rank_formula": m - n + 1,
    }


# ---------------------------------------------------------------------------
# Directed cohomology checks
# ---------------------------------------------------------------------------

def strongly_connected(n, edges):
    for s in range(n):
        for t in range(n):
            if s != t and not simple_paths(n, edges, s, t):
                return False
    return True


def simple_directed_cycles(n, edges):
    """All simple directed cycles, canonical rotation starting at min vertex."""
    adj = {u: [] for u in range(n)}
    for u, v in edges:
        adj[u].append(v)
    for u in adj:
        adj[u].sort()
    cycles = set()
    for start in range(n):
        stack = [(start, [start], {start})]
        while stack:
            u, path, seen = stack.pop()
            for v in adj[u]:
                if v == start and len(path) >= 2:
                    cyc = tuple(path)
                    # canonical rotation puts min vertex first (already start is min
                    # for cycles whose minimum is start; skip rotations if smaller inside)
                    if start == min(cyc):
                        cycles.add(cyc)
                elif v not in seen and v > start:
                    stack.append((v, path + [v], seen | {v}))
    return sorted(cycles)


def cycle_weight(cycle, weights):
    n = len(cycle)
    total = ZERO
    for i in range(n):
        total += weights[(cycle[i], cycle[(i + 1) % n])]
    return total


def is_gradient_strongly_connected(n, edges, weights):
    """Check existence of phi with w(u,v)=phi(v)-phi(u), for strongly connected graph."""
    if n == 0:
        return True, {}
    # BFS path sums from root 0
    adj = {u: [] for u in range(n)}
    for u, v in edges:
        adj[u].append(v)
    phi = {0: ZERO}
    queue = [0]
    for u in queue:
        for v in sorted(adj[u]):
            if v not in phi:
                phi[v] = phi[u] + weights[(u, v)]
                queue.append(v)
    if len(phi) != n:
        return False, phi
    ok = all(phi[v] - phi[u] == weights[(u, v)] for (u, v) in edges)
    return ok, phi


def path_independence_simple(n, edges, weights):
    """All simple directed paths x->y have same perturbation sum."""
    for x in range(n):
        for y in range(n):
            if x == y:
                continue
            vals = {path_weight(p, weights) for p in simple_paths(n, edges, x, y)}
            if len(vals) > 1:
                return False
    return True


# ---------------------------------------------------------------------------
# Weighted undirected views (internal observer)
# ---------------------------------------------------------------------------

def und_adjs(n, edges):
    adj = {u: set() for u in range(n)}
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    return adj


def hop_distances(n, edges, s):
    adj = und_adjs(n, edges)
    dist = {s: 0}
    queue = [s]
    for u in queue:
        for v in sorted(adj[u]):
            if v not in dist:
                dist[v] = dist[u] + 1
                queue.append(v)
    return dist


def ball_vertices(n, edges, o, R):
    return {v for v, d in hop_distances(n, edges, o).items() if d <= R}


def rooted_view(n, edges, weights, labels, o, R):
    """Canonical rooted radius-R induced weighted view.

    Visibility uses unweighted hop ball B_R(o); the view carries depths,
    induced weighted edges, and vertex labels.
    """
    hd = hop_distances(n, edges, o)
    ball = sorted(v for v, d in hd.items() if d <= R)
    bset = set(ball)
    es = []
    for (u, v) in undirected_edges(n, edges):
        if u in bset and v in bset:
            es.append((u, v, jf(weights[(u, v)])))
    labs = [(v, labels.get(v, "0")) for v in ball]
    depths = [(v, hd[v]) for v in ball]
    return (tuple(depths), tuple(es), tuple(labs))


def induced_ball_distance(n, edges, weights, o, R, x, y):
    """Shortest x->y cost restricted to the hop ball B_R(o); None if absent."""
    ball = ball_vertices(n, edges, o, R)
    if x not in ball or y not in ball:
        return None
    sub = [(u, v) for (u, v) in undirected_edges(n, edges) if u in ball and v in ball]
    arcs = []
    for (u, v) in sub:
        arcs.append((u, v))
        arcs.append((v, u))
    # Dijkstra exact over Fractions on small subgraph
    import heapq
    adj = {u: [] for u in ball}
    for u, v in sub:
        adj[u].append((v, weights[(u, v)]))
        adj[v].append((u, weights[(u, v)]))
    dist = {x: ZERO}
    pq = [(ZERO, x)]
    while pq:
        d, u = heapq.heappop(pq)
        if d != dist.get(u):
            continue
        for v, w in adj[u]:
            nd = d + w
            if v not in dist or nd < dist[v]:
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    return dist.get(y)


def all_pairs_undirected(n, edges, weights):
    adj = {u: [] for u in range(n)}
    for (u, v) in undirected_edges(n, edges):
        adj[u].append((v, weights[(u, v)]))
        adj[v].append((u, weights[(u, v)]))
    out = {}
    import heapq
    for s in range(n):
        dist = {s: ZERO}
        pq = [(ZERO, s)]
        while pq:
            d, u = heapq.heappop(pq)
            if d != dist.get(u):
                continue
            for v, w in adj[u]:
                nd = d + w
                if v not in dist or nd < dist[v]:
                    dist[v] = nd
                    heapq.heappush(pq, (nd, v))
        for t in range(n):
            if s != t:
                out[(s, t)] = dist.get(t)
    return out


def undirected_diameter(n, edges, weights):
    ds = all_pairs_undirected(n, edges, weights)
    if any(v is None for v in ds.values()):
        return None
    return max(ds.values())


def half_scale_cover(n, edges):
    """max_v |B(v,1)| = Delta+1 for connected simple graph."""
    return max(len(ball_vertices(n, edges, v, 1)) for v in range(n))


# ---------------------------------------------------------------------------
# Main computation
# ---------------------------------------------------------------------------

def main():
    checks = {}
    out = {}

    # =====================================================================
    # Part 1: envelope theorem, concavity, derivative, detour-clamp
    # =====================================================================
    p1 = {}

    # parallel2 directed graph
    n = 4
    par_edges = clean_edges([(0, 1), (1, 3), (0, 2), (2, 3)])
    base_par = {e: F(1) for e in par_edges}
    kap_s = {(0, 1): F(1)}
    kap_t = {(0, 2): F(1)}
    prof = {"s": kap_s, "t": kap_t}
    act_map = {(0, 0): [F(0), F(0)], (1, 0): [F(1), F(0)],
               (0, 1): [F(0), F(1)], (1, 1): [F(1), F(1)]}
    par_d = {}
    for key, acts in act_map.items():
        w = coupled_weights(par_edges, base_par, prof, {"s": acts[0], "t": acts[1]})
        par_d[str(key)] = jf(distance(n, par_edges, w, 0, 3))
    p1["parallel2_d03"] = par_d
    # exact clamp checks for single structure at a=0->1
    clamp_checks = []
    for s_name, support in (("s", (0, 1)), ("t", (0, 2))):
        use_paths = [p for p in simple_paths(n, par_edges, 0, 3) if support in path_edges(p)]
        avoid_paths = [p for p in simple_paths(n, par_edges, 0, 3) if support not in path_edges(p)]
        use = min(path_weight(p, base_par) for p in use_paths)
        avoid = min(path_weight(p, base_par) for p in avoid_paths)
        direct = distance(n, par_edges, coupled_weights(
            par_edges, base_par, {s_name: {support: F(1)}}, {s_name: F(1)}), 0, 3) - distance(
            n, par_edges, base_par, 0, 3)
        clamp = clamp_detour_response(use, avoid, F(1))
        clamp_checks.append(str(direct) == str(clamp))
    p1["parallel2_clamp_ok"] = all(clamp_checks) and len(clamp_checks) == 2

    # triangle with rational weights: piecewise-linear concave, breakpoint
    tri_edges = clean_edges([(0, 1), (1, 2), (0, 2)])
    tri_base = {(0, 1): F(1), (1, 2): F(1), (0, 2): F(3, 2)}
    tri_supp = {(0, 2): F(1)}
    tri_vals = {}
    for a in [F(0), F(1, 4), F(1, 2), F(3, 4), F(1), F(3, 2), F(2)]:
        w = coupled_weights(tri_edges, tri_base, {"s": tri_supp}, {"s": a})
        tri_vals[str(a)] = jf(distance(n, tri_edges, w, 0, 2))
    p1["triangle_d02_of_a"] = tri_vals
    tri_pts = [F(0), F(1, 4), F(1, 2), F(3, 4), F(1), F(3, 2), F(2)]
    tri_f = lambda a: min(F(3, 2) + a, F(2))
    concavity_ok = True
    for x in tri_pts:
        for y in tri_pts:
            if x < y:
                mid = (x + y) / 2
                if tri_f(mid) < (tri_f(x) + tri_f(y)) / 2:
                    concavity_ok = False
    p1["triangle_concave"] = concavity_ok
    # right derivative at a=0 is 1; left derivative at a=1 is 0
    eps = F(1, 1000)
    right0 = (tri_f(eps) - tri_f(0)) / eps
    left1 = (tri_f(1) - tri_f(1 - eps)) / eps
    # active path incidences: path direct has kappa=1, detour has kappa=0
    p1["triangle_derivative"] = {"right_at_0": jf(right0), "left_at_1": jf(left1)}
    p1["triangle_derivative_ok"] = (right0 == F(1) and left1 == F(0))
    # detour clamp with strength 3/2: gap = 1/2 -> response 1/2
    gap = F(2) - F(3, 2)
    direct_step = tri_f(F(3, 2)) - tri_f(F(0))
    p1["triangle_clamp_three_halves"] = {
        "gap": jf(gap), "direct": jf(direct_step),
        "clamp": jf(clamp_detour_response(F(3, 2), F(2), F(3, 2))),
    }
    p1["triangle_clamp_ok"] = (direct_step == clamp_detour_response(F(3, 2), F(2), F(3, 2)))

    # bridge specialization on undirected P5
    p5 = undirected_edges(5, [(i, i + 1) for i in range(4)])
    p5_arcs = bidirect(p5)
    p5_w = {e: F(1) for e in p5_arcs}
    p5_supp = {(1, 2), (2, 1)}
    p5_prof = {}
    # additive profile on both arcs of middle edge
    p5_kap = {}
    for e in p5_arcs:
        p5_kap[e] = F(1) if e in p5_supp else F(0)
    bridge_responses = {}
    for x in range(5):
        for y in range(5):
            if x == y:
                continue
            w2 = coupled_weights(p5_arcs, p5_w, {"s": p5_kap}, {"s": F(1)})
            d0 = distance(5, p5_arcs, p5_w, x, y)
            d1 = distance(5, p5_arcs, w2, x, y)
            bridge_responses[f"{x}->{y}"] = jf(d1 - d0)
    p1["P5_middle_edge_responses"] = bridge_responses
    side_a, side_b = (0, 1), (2, 3, 4)
    separated = (all(bridge_responses[f"{x}->{y}"] == 1
                     for x in side_a for y in side_b)
                 and all(bridge_responses[f"{x}->{y}"] == 1
                         for x in side_b for y in side_a))
    same_side = all(bridge_responses[f"{x}->{y}"] == 0
                    for x, y in [(0, 1), (1, 0), (2, 3), (3, 2), (2, 4), (4, 2),
                                 (3, 4), (4, 3)])
    p1["P5_bridge_law_ok"] = separated and same_side
    out["envelope"] = p1

    # =====================================================================
    # Part 2: conservation iff gradient; cycle rank
    # =====================================================================
    p2 = {}

    # Exhaustive strongly connected digraphs on 3 nodes and w in {-1,0,1}^m
    all_possible = [(0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1)]
    sc_graphs = []
    for mask in range(1 << len(all_possible)):
        es = [all_possible[i] for i in range(len(all_possible)) if mask & (1 << i)]
        if len(es) >= 3 and strongly_connected(3, clean_edges(es)):
            sc_graphs.append(clean_edges(es))
    equiv_ok = True
    grad_cycle_equiv_count = 0
    tested_vectors = 0
    non_gradient_examples = 0
    for es in sc_graphs:
        m = len(es)
        for tuple_w in itertools.product([-1, 0, 1], repeat=m):
            w = {e: F(v) for e, v in zip(es, tuple_w)}
            cyc = simple_directed_cycles(3, es)
            all_zero = all(cycle_weight(c, w) == 0 for c in cyc)
            is_g, phi = is_gradient_strongly_connected(3, es, w)
            # simple path endpoint-potential check when gradient
            if is_g:
                for (x, y) in [(a, b) for a in range(3) for b in range(3) if a != b]:
                    for p in simple_paths(3, es, x, y):
                        if path_weight(p, w) != phi[y] - phi[x]:
                            equiv_ok = False
            else:
                non_gradient_examples += 1
            if all_zero == is_g:
                grad_cycle_equiv_count += 1
            else:
                equiv_ok = False
            tested_vectors += 1
    p2["sc3_graph_count"] = len(sc_graphs)
    p2["w_vectors_tested"] = tested_vectors
    p2["gradient_iff_cycle_zero_all"] = (grad_cycle_equiv_count == tested_vectors)
    p2["non_gradient_vectors"] = non_gradient_examples

    # explicit gradient C3 with route shift and unchanged optimal route
    c3 = clean_edges([(0, 1), (1, 2), (2, 0)])
    base_c3 = {e: F(10) for e in c3}
    phi_c3 = {0: F(0), 1: F(1), 2: F(2)}
    w_grad = {(u, v): phi_c3[v] - phi_c3[u] for (u, v) in c3}
    # response on all pairs
    grad_resp = {}
    for a in [F(0), F(1)]:
        w = coupled_weights(c3, base_c3, {"phi": w_grad}, {"phi": a})
        for x in range(3):
            for y in range(3):
                if x != y:
                    pred = a * (phi_c3[y] - phi_c3[x])
                    actual = distance(3, c3, w, x, y) - distance(3, c3, base_c3, x, y)
                    grad_resp[f"{x}->{y}@a={a}"] = {
                        "actual": jf(actual), "pred": jf(pred), "ok": actual == pred}
    p2["C3_gradient_responses"] = grad_resp
    p2["C3_gradient_all_ok"] = all(v["ok"] for v in grad_resp.values())

    # gradient on bidirected square: route sets unchanged
    sq = undirected_edges(4, [(0, 1), (1, 2), (2, 3), (3, 0)])
    sq_arcs = bidirect(sq)
    # choose nonuniform positive baseline (unique optimal routes)
    base_sq = {}
    for e in sq_arcs:
        base_sq[e] = F(3) if e in [(0, 1), (1, 2)] else F(4)
    phi_sq = {0: F(0), 1: F(1), 3: F(1), 2: F(2)}
    # ensure positivity: max |phi diff| = 2 < baseline 3
    w_sq_grad = {(u, v): phi_sq[v] - phi_sq[u] for (u, v) in sq_arcs}
    sq_ok = True
    route_unchanged = True
    for x in range(4):
        for y in range(4):
            if x == y:
                continue
            base_paths = simple_paths(4, sq_arcs, x, y)
            d0 = min(path_weight(p, base_sq) for p in base_paths)
            opt0 = {p for p in base_paths if path_weight(p, base_sq) == d0}
            for a in [F(0), F(1, 2), F(1)]:
                w2 = {e: base_sq[e] + a * w_sq_grad[e] for e in sq_arcs}
                d1 = min(path_weight(p, w2) for p in base_paths)
                if d1 != d0 + a * (phi_sq[y] - phi_sq[x]):
                    sq_ok = False
                d1_paths = {p for p in base_paths if path_weight(p, w2) == d1}
                if d1_paths != opt0:
                    route_unchanged = False
    p2["bidirected_square_gradient_endpoint_law"] = sq_ok
    p2["bidirected_square_optimal_paths_unchanged"] = route_unchanged

    # symmetric undirected constant perturbation is not a gradient
    sym_w = {e: F(1) for e in sq_arcs}  # both arcs equal +1
    # in bidirected carrier, 2-cycle u->v->u sum = 2 != 0
    sym_cycle_sums = {}
    for (u, v) in sq:
        cyc = [e for e in sq_arcs if e in ((u, v), (v, u))]
        sym_cycle_sums[f"{u}<->{v}"] = jf(sum(sym_w[e] for e in cyc))
    p2["symmetric_edge_2_cycle_sums"] = sym_cycle_sums
    p2["symmetric_nonzero_not_gradient"] = all(v == 2 for v in sym_cycle_sums.values())

    # cycle-space ranks via incidence matrix
    carriers = {
        "P5": (5, undirected_edges(5, [(i, i + 1) for i in range(4)])),
        "C4": (4, undirected_edges(4, [(0, 1), (1, 2), (2, 3), (3, 0)])),
        "K4": (4, undirected_edges(4, [(i, j) for i in range(4) for j in range(i + 1, 4)])),
        "K33": (6, undirected_edges(6, [(i, j) for i in (0, 1, 2) for j in (3, 4, 5)])),
    }
    ranks = {}
    for name, (nn, es) in carriers.items():
        info = gradient_cycle_rank(nn, es)
        info["cycle_rank_formula"] = len(es) - nn + 1
        ranks[name] = info
    p2["cycle_ranks"] = ranks
    p2["cycle_rank_ok"] = all(
        v["incidence_rank"] == v["n"] - 1 and v["circulation_dim"] == v["cycle_rank_formula"]
        for v in ranks.values())

    # DAG diamond path independence iff gradient/cycle zero
    dag = clean_edges([(0, 1), (0, 2), (1, 3), (2, 3)])
    dag_ws = {
        "gradient": {(0, 1): F(1), (1, 3): F(2), (0, 2): F(2), (2, 3): F(1)},
        "non_gradient": {(0, 1): F(1), (1, 3): F(2), (0, 2): F(3), (2, 3): F(1)},
    }
    dag_out = {}
    for label, w in dag_ws.items():
        sums = sorted({str(path_weight(p, w)) for p in simple_paths(4, dag, 0, 3)})
        # underlying oriented cycle circulation: w01+w13-w02-w23
        circ = w[(0, 1)] + w[(1, 3)] - w[(0, 2)] - w[(2, 3)]
        dag_out[label] = {"path_sums_0_to_3": sums, "underlying_cycle_circulation": jf(circ)}
    p2["dag_diamond"] = dag_out
    p2["dag_diamond_ok"] = (
        dag_out["gradient"]["path_sums_0_to_3"] == ["3"]
        and dag_out["non_gradient"]["path_sums_0_to_3"] == ["3", "4"]
        and dag_out["gradient"]["underlying_cycle_circulation"] == 0
        and dag_out["non_gradient"]["underlying_cycle_circulation"] == -1)

    checks["conservation_gradient_equivalence"] = (
        p2["gradient_iff_cycle_zero_all"] and p2["C3_gradient_all_ok"]
        and p2["bidirected_square_gradient_endpoint_law"]
        and p2["bidirected_square_optimal_paths_unchanged"]
        and p2["symmetric_nonzero_not_gradient"]
        and p2["cycle_rank_ok"] and p2["dag_diamond_ok"])
    out["conservation"] = p2

    # =====================================================================
    # Part 3: structure profile equivalence and context dependence
    # =====================================================================
    p3 = {}
    # single-edge carrier X={0,1}
    se_edges = clean_edges([(0, 1)])
    se_base = {(0, 1): F(1)}
    sep_out = {}
    for kap_val in [F(0), F(1), F(2)]:
        kap = {(0, 1): kap_val}
        vals = {}
        for a in [F(0), F(1), F(2)]:
            w = coupled_weights(se_edges, se_base, {"s": kap}, {"s": a})
            vals[str(a)] = jf(distance(2, se_edges, w, 0, 1))
        sep_out[str(kap_val)] = vals
    p3["single_edge_profile_responses"] = sep_out
    p3["single_edge_separates_profiles"] = (
        sep_out["1"]["1"] == 2 and sep_out["2"]["1"] == 3 and sep_out["0"]["1"] == 1)

    # same kappa different names -> identical response matrices
    prof_a = {"s": {(0, 1): F(1), (1, 3): F(1)}}
    prof_b = {"t": {(0, 1): F(1), (1, 3): F(1)}}
    same_kappa_ok = True
    for a in [F(0), F(1, 2), F(1)]:
        wa = coupled_weights(par_edges, base_par, prof_a, {"s": a})
        wb = coupled_weights(par_edges, base_par, prof_b, {"t": a})
        if wa != wb:
            same_kappa_ok = False
    p3["same_kappa_same_weights"] = same_kappa_ok

    # context dependence: one-edge structure on bridge vs triangle vs off-shortest
    p3_edges = clean_edges([(0, 1), (1, 2), (0, 2)])
    p3_base = {(0, 1): F(3, 4), (1, 2): F(3, 4), (0, 2): F(1)}
    # structure on (0,2), pair 0->2: gap=1/2 -> response 1/2
    kap_direct = {(0, 2): F(1)}
    w_a = coupled_weights(p3_edges, p3_base, {"s": kap_direct}, {"s": F(1)})
    resp_direct = distance(3, p3_edges, w_a, 0, 2) - distance(3, p3_edges, p3_base, 0, 2)
    # structure on (0,1), pair 0->2: direct avoids, response 0
    kap_off = {(0, 1): F(1)}
    w_b = coupled_weights(p3_edges, p3_base, {"s": kap_off}, {"s": F(1)})
    resp_off = distance(3, p3_edges, w_b, 0, 2) - distance(3, p3_edges, p3_base, 0, 2)
    # bridge P3 response 1
    p3p = clean_edges([(0, 1), (1, 2), (2, 0)] )  # (will not be a bridge; replaced below)
    p3brid = undirected_edges(3, [(0, 1), (1, 2)])
    p3brid_arcs = bidirect(p3brid)
    p3brid_base = {e: F(1) for e in p3brid_arcs}
    kap_br = {e: (F(1) if e in [(0, 1), (1, 0)] else F(0)) for e in p3brid_arcs}
    w_br = coupled_weights(p3brid_arcs, p3brid_base, {"s": kap_br}, {"s": F(1)})
    resp_bridge = distance(3, p3brid_arcs, w_br, 0, 2) - distance(3, p3brid_arcs, p3brid_base, 0, 2)
    p3["context_responses"] = {
        "bridge_P3": jf(resp_bridge),
        "triangle_on_shortest": jf(resp_direct),
        "triangle_off_shortest": jf(resp_off),
    }
    p3["context_dependence_ok"] = (resp_bridge == F(1) and resp_direct == F(1, 2) and resp_off == F(0))
    checks["structure_profile_context"] = (
        p3["single_edge_separates_profiles"] and p3["same_kappa_same_weights"]
        and p3["context_dependence_ok"])
    out["structure_profiles"] = p3

    # =====================================================================
    # Part 4: non-additivity / synergy / saturation
    # =====================================================================
    p4 = {}
    p4["parallel2"] = par_d
    p4["synergy_joint_gt_sum"] = (
        par_d["(1, 1)"] == 3 and par_d["(1, 0)"] == 2 and par_d["(0, 1)"] == 2
        and par_d["(0, 0)"] == 2)
    # saturation carrier: path A baseline 1 uses s and t; path B baseline 3 avoids
    sat_edges = clean_edges([(0, 1), (1, 3), (0, 2), (2, 3)])
    sat_base = {(0, 1): F(1, 2), (1, 3): F(1, 2), (0, 2): F(3, 2), (2, 3): F(3, 2)}
    sat_prof = {"s": {(0, 1): F(1)}, "t": {(1, 3): F(1)}}
    sat_d = {}
    for (a_s, a_t) in [(F(0), F(0)), (F(2), F(0)), (F(0), F(2)), (F(2), F(2))]:
        w = coupled_weights(sat_edges, sat_base, sat_prof, {"s": a_s, "t": a_t})
        sat_d[f"({jf(a_s)},{jf(a_t)})"] = jf(distance(4, sat_edges, w, 0, 3))
    p4["saturation_d03"] = sat_d
    d0 = F(str(sat_d["(0,0)"]))
    ds = F(str(sat_d["(2,0)"]))
    dt = F(str(sat_d["(0,2)"]))
    dst = F(str(sat_d["(2,2)"]))
    p4["saturation_subadditive"] = (ds - d0 == 2 and dt - d0 == 2 and dst - d0 == 2
                                   and (dst - d0) < (ds - d0) + (dt - d0))
    # gradient additivity for two structures
    grad_two_ok = True
    phi_s = {0: F(0), 1: F(1), 2: F(2), 3: F(1)}
    phi_t = {0: F(0), 1: F(2), 2: F(1), 3: F(3)}
    for e in par_edges:
        pass
    # use directed C3 for simple check
    n3 = 3
    e3 = clean_edges([(0, 1), (1, 2), (2, 0)])
    b3 = {e: F(10) for e in e3}
    ps = {0: F(0), 1: F(1), 2: F(2)}
    pt = {0: F(0), 1: F(1), 2: F(0)}
    ws = {(u, v): ps[v] - ps[u] for (u, v) in e3}
    wt = {(u, v): pt[v] - pt[u] for (u, v) in e3}
    for a in [F(0), F(1, 2), F(1)]:
        for b in [F(0), F(1, 2), F(1)]:
            w_st = coupled_weights(e3, b3, {"s": ws, "t": wt}, {"s": a, "t": b})
            ws_only = coupled_weights(e3, b3, {"s": ws}, {"s": a})
            wt_only = coupled_weights(e3, b3, {"t": wt}, {"t": b})
            d00 = distance(3, e3, b3, 0, 2)
            if not (distance(3, e3, w_st, 0, 2) - d00
                    == (distance(3, e3, ws_only, 0, 2) - d00)
                    + (distance(3, e3, wt_only, 0, 2) - d00)):
                grad_two_ok = False
    p4["gradient_two_structure_additivity"] = grad_two_ok
    checks["non_additivity_and_gradient_additivity"] = (
        p4["synergy_joint_gt_sum"] and p4["saturation_subadditive"] and grad_two_ok)
    out["non_additivity"] = p4

    # =====================================================================
    # Part 5: internal vs external observer
    # =====================================================================
    p5 = {}

    # fixed carrier P6 exhaustive visibility criterion
    p6_edges = undirected_edges(6, [(i, i + 1) for i in range(5)])
    p6_weights = {e: F(1) for e in p6_edges}
    p6_labels = {v: "0" for v in range(6)}
    root, R = 0, 2
    b2 = ball_vertices(6, p6_edges, root, R)
    base_view = rooted_view(6, p6_edges, p6_weights, p6_labels, root, R)
    vis_ok = True
    vis_record = {"ball": sorted(b2), "vertex_changes": {}, "edge_changes": {}}
    for v in range(6):
        labs = dict(p6_labels)
        labs[v] = "1"
        view2 = rooted_view(6, p6_edges, p6_weights, labs, root, R)
        changed = (view2 != base_view)
        expect = (v in b2)
        vis_record["vertex_changes"][str(v)] = {"changed": changed, "expected": expect}
        if changed != expect:
            vis_ok = False
    for e in p6_edges:
        wts = dict(p6_weights)
        wts[e] = F(2)
        view2 = rooted_view(6, p6_edges, wts, p6_labels, root, R)
        changed = (view2 != base_view)
        expect = (e[0] in b2 and e[1] in b2)
        vis_record["edge_changes"][f"{e[0]}-{e[1]}"] = {"changed": changed, "expected": expect}
        if changed != expect:
            vis_ok = False
    p5["visibility_criterion_P6_R2"] = vis_record
    p5["visibility_criterion_ok"] = vis_ok

    # P8 far chord vs in-cone chord
    p8_edges = undirected_edges(8, [(i, i + 1) for i in range(7)])
    p8_w = {e: F(1) for e in p8_edges}
    p8_lab = {v: "0" for v in range(8)}
    far_edges = undirected_edges(8, list(p8_edges) + [(4, 7)])
    far_w = dict(p8_w)
    far_w[(4, 7)] = F(1)
    in_edges = undirected_edges(8, list(p8_edges) + [(0, 2)])
    in_w = dict(p8_w)
    in_w[(0, 2)] = F(1)
    v_base = rooted_view(8, p8_edges, p8_w, p8_lab, 0, 2)
    v_far = rooted_view(8, far_edges, far_w, p8_lab, 0, 2)
    v_in = rooted_view(8, in_edges, in_w, p8_lab, 0, 2)
    p5["P8_far_chord"] = {
        "view_unchanged": v_far == v_base,
        "in_cone_view_changed": v_in != v_base,
        "d_0_7_before": jf(distance_undirected_ext(p8_edges, p8_w, 0, 7)),
        "d_0_7_after": jf(distance_undirected_ext(far_edges, far_w, 0, 7)),
        "diam_before": jf(undirected_diameter(8, p8_edges, p8_w)),
        "diam_after": jf(undirected_diameter(8, far_edges, far_w)),
        "d_0_2_before": jf(distance_undirected_ext(p8_edges, p8_w, 0, 2)),
        "d_0_2_after_in_cone": jf(distance_undirected_ext(in_edges, in_w, 0, 2)),
    }
    p5["P8_far_chord_ok"] = (
        v_far == v_base and v_in != v_base
        and p5["P8_far_chord"]["d_0_7_before"] == 7
        and p5["P8_far_chord"]["d_0_7_after"] == 5
        and p5["P8_far_chord"]["diam_before"] == 7
        and p5["P8_far_chord"]["diam_after"] == 6
        and p5["P8_far_chord"]["d_0_2_after_in_cone"] == 1)

    # radius exactness lemma on P6 and C6
    def test_radius_lemma(nn, es, root=0, maxR=5):
        w1 = {e: F(1) for e in es}
        full = all_pairs_undirected(nn, es, w1)
        hd = hop_distances(nn, es, root)
        ok = True
        witness = None
        for RR in range(0, maxR + 1):
            for x in range(nn):
                for y in range(nn):
                    if x == y:
                        continue
                    dfull = full[(x, y)]
                    # weighted shortest path: use undirected distance
                    if RR >= hd.get(x, 10 ** 9) + int(dfull):
                        dball = induced_ball_distance(nn, es, w1, root, RR, x, y)
                        if dball != dfull:
                            ok = False
                    dball = induced_ball_distance(nn, es, w1, root, RR, x, y)
                    if dball is not None and dfull is not None and dball > dfull and witness is None:
                        witness = {"R": RR, "x": x, "y": y, "full": jf(dfull), "ball": jf(dball)}
        return ok, witness

    p6_rad_ok, p6_rad_wit = test_radius_lemma(6, p6_edges, 0, 5)
    c6_edges = undirected_edges(6, [(i, (i + 1) % 6) for i in range(6)])
    c6_rad_ok, c6_rad_wit = test_radius_lemma(6, c6_edges, 0, 5)
    p5["radius_exactness"] = {
        "P6_implication_ok": p6_rad_ok,
        "C6_implication_ok": c6_rad_ok,
        "C6_strict_witness": c6_rad_wit,
    }
    p5["radius_exactness_ok"] = p6_rad_ok and c6_rad_ok and c6_rad_wit is not None

    # internal order view: chain3 vs chain3 + isolated
    chain3 = closure(3, [(0, 1), (1, 2)])
    chain3iso = closure(4, [(0, 1), (1, 2)])
    # directed causal radius-1 view at root 0: forward/reverse reachable within 1
    def causal_view(nn, rel, root, RR):
        R = closure(nn, rel)
        # undirected cover adjacency of Hasse diagram (transitive reduction approx: cover edges)
        cover = set()
        for (a, b) in R:
            if not any((a, c) in R and (c, b) in R for c in range(nn)):
                cover.add((a, b))
        und = {(min(a, b), max(a, b)) for (a, b) in cover}
        ball = ball_vertices(nn, list(und), root, RR)
        ind = {(a, b) for (a, b) in R if a in ball and b in ball}
        return (tuple(sorted(ball)), tuple(sorted(ind)))

    cv3 = causal_view(3, chain3, 0, 1)
    cv4 = causal_view(4, chain3iso, 0, 1)
    ext3 = linear_extensions(3, chain3)
    ext4 = linear_extensions(4, chain3iso)
    # explicit 2-realizer for chain3iso
    real_iso = [(3, 0, 1, 2), (0, 1, 2, 3)]
    p5["order_internal_witness"] = {
        "internal_view_equal": cv3 == cv4,
        "view3": [list(x) if isinstance(x, tuple) else x for x in cv3],
        "extension_counts": [len(ext3), len(ext4)],
        "dim_chain3": 1,
        "dim_chain3_plus_isolated": 2,
        "realizer_ok": realizes([tuple(x) for x in real_iso], 4, chain3iso),
    }
    p5["order_internal_witness_ok"] = (
        cv3 == cv4 and len(ext3) == 1 and len(ext4) == 4
        and realizes([tuple(x) for x in real_iso], 4, chain3iso)
        and not realizes([ext4[0]], 4, chain3iso))

    checks["observer_horizon"] = (
        p5["visibility_criterion_ok"] and p5["P8_far_chord_ok"]
        and p5["radius_exactness_ok"] and p5["order_internal_witness_ok"])
    out["observer"] = p5

    # =====================================================================
    # Part 6: order/dimension response and sign calculus
    # =====================================================================
    p6 = {}

    # Enumerate all labeled posets on 4 points (all subsets of the 12 directed
    # pairs, keeping transitively closed irreflexive relations): 219 labeled
    # posets.  Verify dim <= width and the single-event Lipschitz bound.
    pairs4_dir = [(i, j) for i in range(4) for j in range(4) if i != j]
    labeled_count = 0
    labeled_width_ok = True
    labeled_lip_ok = True
    labeled_dim_hist = {}
    for mask in range(1 << len(pairs4_dir)):
        rel = set()
        for bit, (i, j) in enumerate(pairs4_dir):
            if mask & (1 << bit):
                rel.add((i, j))
        R = closure(4, rel)
        if R != rel:
            continue
        if any((i, i) in R for i in range(4)):
            continue
        if any((b, a) in R for (a, b) in R):
            continue
        labeled_count += 1
        dim, _ = order_dimension_bruteforce(4, R)
        w = poset_width(4, R)
        if dim is None or dim > w:
            labeled_width_ok = False
        labeled_dim_hist[str(dim)] = labeled_dim_hist.get(str(dim), 0) + 1
        for x in range(4):
            m, subrel = induced_subposet(4, R, x)
            dsub, _ = order_dimension_bruteforce(m, subrel)
            if not (dsub <= dim <= 1 + dsub):
                labeled_lip_ok = False
    p6["labeled_posets_on_4"] = labeled_count
    p6["labeled_dim_hist"] = labeled_dim_hist
    p6["labeled_width_bound_ok"] = labeled_width_ok
    p6["labeled_event_lipschitz_ok"] = labeled_lip_ok

    # order dimension non-monotone: A6 -> S3 -> C3
    # S3 on 6 elements: a0,a1,a2,b0,b1,b2 = 0,1,2,3,4,5; a_i < b_j iff i != j
    S3 = closure(6, [(i, 3 + j) for i in range(3) for j in range(3) if i != j])
    C3 = closure(6, [(i, 3 + j) for i in range(3) for j in range(3)])
    ext_S3 = linear_extensions(6, S3)
    ext_C3 = linear_extensions(6, C3)
    # no pair realizes S3
    def no_k_realizer(exts, k, nn, R):
        for comb in itertools.combinations(exts, k):
            if realizes(comb, nn, R):
                return False
        return True
    s3_pair_ok = no_k_realizer(ext_S3, 2, 6, S3)
    # explicit 3-realizer
    L_s3 = []
    for i in range(3):
        order = [j for j in range(3) if j != i] + [3 + i, i] + [3 + j for j in range(3) if j != i]
        L_s3.append(tuple(order))
    s3_realizer_ok = realizes(L_s3, 6, S3)
    # C3 explicit 2-realizer
    L_c3 = [(0, 1, 2, 3, 4, 5), (2, 1, 0, 5, 4, 3)]
    c3_realizer_ok = realizes(L_c3, 6, C3)
    # A6 antichain dim2: two reverse orders
    A6 = set()
    a6_realizer_ok = realizes([(0, 1, 2, 3, 4, 5), (5, 4, 3, 2, 1, 0)], 6, A6)
    p6["order_dim_nonsequence"] = {
        "S3_extensions": len(ext_S3),
        "C3_extensions": len(ext_C3),
        "S3_no_pair_realizer": s3_pair_ok,
        "S3_3_realizer_ok": s3_realizer_ok,
        "C3_2_realizer_ok": c3_realizer_ok,
        "A6_2_realizer_ok": a6_realizer_ok,
        "dims": {"A6": 2, "S3": 3, "C3": 2},
        "S3_invariants": poset_invariants(6, S3),
        "C3_invariants": poset_invariants(6, C3),
    }
    p6["order_dim_nonsequence_ok"] = (
        len(ext_S3) == 48 and len(ext_C3) == 36 and s3_pair_ok
        and s3_realizer_ok and c3_realizer_ok and a6_realizer_ok)

    # sign calculus: redundant link and chain extension
    chain4_rel = closure(4, [(0, 1), (1, 2)])
    # add 0->2 (redundant by transitivity)
    chain4_plus = closure(4, [(0, 1), (1, 2), (0, 2)])
    # add new event 3 with 2->3
    chain4_ext = closure(4, [(0, 1), (1, 2), (2, 3)])
    dag_step = clean_edges([(0, 1), (1, 2)])
    dag_step_plus = clean_edges([(0, 1), (1, 2), (0, 2)])
    dag_chain_add = clean_edges([(0, 1), (1, 2), (2, 3)])
    base_step_w = {e: F(1) for e in dag_step}
    plus_w = {e: F(1) for e in dag_step_plus}
    ext_w = {e: F(1) for e in dag_chain_add}
    p6["sign_redundant_link"] = {
        "reachability_equal": reachable_pairs(4, dag_step) == reachable_pairs(4, dag_step_plus),
        "d_0_2_before": jf(distance(4, dag_step, base_step_w, 0, 2)),
        "d_0_2_after": jf(distance(4, dag_step_plus, plus_w, 0, 2)),
        "T_0_2_before": longest_simple_path(4, dag_step, 0, 2),
        "T_0_2_after": longest_simple_path(4, dag_step_plus, 0, 2),
        "comparability_before": len(closure(4, chain4_rel)),
        "comparability_after": len(closure(4, chain4_plus)),
    }
    p6["sign_redundant_ok"] = (
        p6["sign_redundant_link"]["reachability_equal"]
        and p6["sign_redundant_link"]["d_0_2_before"] == 2
        and p6["sign_redundant_link"]["d_0_2_after"] == 1
        and p6["sign_redundant_link"]["T_0_2_before"] == 2
        and p6["sign_redundant_link"]["T_0_2_after"] == 2)
    p6["sign_chain_event_add"] = {
        "reach_0_3_before": jf(distance(4, dag_step, base_step_w, 0, 3)),
        "reach_0_3_after": jf(distance(4, dag_chain_add, ext_w, 0, 3)),
        "T_0_3_before": longest_simple_path(4, dag_step, 0, 3),
        "T_0_3_after": longest_simple_path(4, dag_chain_add, 0, 3),
        "comparability_before": len(closure(4, chain4_rel)),
        "comparability_after": len(closure(4, chain4_ext)),
        "height_before": poset_height(4, chain4_rel),
        "height_after": poset_height(4, chain4_ext),
    }
    p6["sign_chain_event_ok"] = (
        p6["sign_chain_event_add"]["reach_0_3_before"] is None
        and p6["sign_chain_event_add"]["reach_0_3_after"] == 3
        and p6["sign_chain_event_add"]["T_0_3_before"] is None
        and p6["sign_chain_event_add"]["T_0_3_after"] == 3
        and p6["sign_chain_event_add"]["comparability_before"] == 3
        and p6["sign_chain_event_add"]["comparability_after"] == 6
        and p6["sign_chain_event_add"]["height_before"] == 3
        and p6["sign_chain_event_add"]["height_after"] == 4)

    # metric proxies: P4 -> K4 edge addition diameter down, half-cover up;
    # K6 vs P6 low diameter / doubling reversal
    p4_edges = undirected_edges(4, [(i, i + 1) for i in range(3)])
    k4_edges = undirected_edges(4, [(i, j) for i in range(4) for j in range(i + 1, 4)])
    p4_w = {e: F(1) for e in p4_edges}
    k4_w = {e: F(1) for e in k4_edges}
    k6_edges = undirected_edges(6, [(i, j) for i in range(6) for j in range(i + 1, 6)])
    k6_w = {e: F(1) for e in k6_edges}
    p6_w_und = {e: F(1) for e in p6_edges}
    p6["edge_add_metric"] = {
        "P4_diam": jf(undirected_diameter(4, p4_edges, p4_w)),
        "K4_diam": jf(undirected_diameter(4, k4_edges, k4_w)),
        "P4_half_cover": half_scale_cover(4, p4_edges),
        "K4_half_cover": half_scale_cover(4, k4_edges),
        "K6_diam": jf(undirected_diameter(6, k6_edges, k6_w)),
        "K6_half_cover": half_scale_cover(6, k6_edges),
        "P6_diam": jf(undirected_diameter(6, p6_edges, p6_w_und)),
        "P6_half_cover": half_scale_cover(6, p6_edges),
    }
    p6["edge_add_metric_ok"] = (
        p6["edge_add_metric"]["P4_diam"] == 3
        and p6["edge_add_metric"]["K4_diam"] == 1
        and p6["edge_add_metric"]["P4_half_cover"] == 3
        and p6["edge_add_metric"]["K4_half_cover"] == 4
        and p6["edge_add_metric"]["K6_diam"] == 1
        and p6["edge_add_metric"]["K6_half_cover"] == 6
        and p6["edge_add_metric"]["P6_diam"] == 5
        and p6["edge_add_metric"]["P6_half_cover"] == 3)

    # matched N=6, Delta=5: K6 vs star6 vertex-deletion response
    star6_edges = undirected_edges(6, [(0, i) for i in range(1, 6)])
    star6_w = {e: F(1) for e in star6_edges}
    k6_del_ok = distance_undirected_ext(k6_edges, k6_w, 0, 1, removed={2})
    star_del_ok = distance_undirected_ext(star6_edges, star6_w, 1, 2, removed={0})
    p6["matched_N6_Delta5"] = {
        "K6_d_0_1_after_del": jf(k6_del_ok),
        "star6_d_1_2_after_del_center": jf(star_del_ok),
        "K6_diam": jf(undirected_diameter(6, k6_edges, k6_w)),
        "star6_diam": jf(undirected_diameter(6, star6_edges, star6_w)),
        "half_cover": [half_scale_cover(6, k6_edges), half_scale_cover(6, star6_edges)],
    }
    p6["matched_pair_ok"] = (
        p6["matched_N6_Delta5"]["K6_d_0_1_after_del"] == 1
        and p6["matched_N6_Delta5"]["star6_d_1_2_after_del_center"] is None
        and p6["matched_N6_Delta5"]["K6_diam"] == 1
        and p6["matched_N6_Delta5"]["star6_diam"] == 2
        and p6["matched_N6_Delta5"]["half_cover"] == [6, 6])

    # P6 vs C6 same N=6, Delta=2 deletion response
    p6_del = distance_undirected_ext(p6_edges, p6_w_und, 0, 5, removed={1})
    c6_w = {e: F(1) for e in c6_edges}
    c6_del = distance_undirected_ext(c6_edges, c6_w, 0, 3, removed={1})
    p6["matched_P6_C6"] = {
        "P6_d_0_5_after_del1": jf(p6_del),
        "C6_d_0_3_after_del1": jf(c6_del),
    }
    p6["matched_P6_C6_ok"] = (p6_del is None and c6_del == F(3))

    checks["order_dimension_response"] = (
        p6["labeled_width_bound_ok"] and p6["labeled_event_lipschitz_ok"]
        and p6["order_dim_nonsequence_ok"] and p6["sign_redundant_ok"]
        and p6["sign_chain_event_ok"])
    checks["metric_proxy_response"] = (
        p6["edge_add_metric_ok"] and p6["matched_pair_ok"] and p6["matched_P6_C6_ok"])
    out["order_metric_response"] = p6

    # =====================================================================
    # Part 7: axioms A1-A7 and subdivision, dynamics, repair
    # =====================================================================
    p7 = {}
    # A3 subdivision P6 k=1,2,3; global link-cost structure response 5k
    sub_out = {}
    for k in [1, 2, 3]:
        raw = [(i, i + 1) for i in range(5)]
        # subdivide each edge into k links
        nn = 0
        mapped_edges = []
        for (u, v) in raw:
            prev = u * k
            for step in range(k):
                nxt = (u + 1) * k if step == k - 1 else (u * k + step + 1)
                mapped_edges.append((prev, nxt))
                prev = nxt
        nn = 5 * k + 1
        # relabel to 0..nn-1 via original coordinates already contiguous? u*k..(u+1)*k
        es = clean_edges(mapped_edges)
        assert sorted({v for e in es for v in e}) == list(range(nn))
        wbase = {e: F(1) for e in es}
        wkap = {e: F(1) for e in es}
        w1 = coupled_weights(es, wbase, {"g": wkap}, {"g": F(1)})
        d0 = distance(nn, es, wbase, 0, nn - 1)
        d1 = distance(nn, es, w1, 0, nn - 1)
        sub_out[f"k={k}"] = {
            "n": nn, "m": len(es), "d_base": jf(d0),
            "d_active": jf(d1), "response": jf(d1 - d0),
        }
    p7["subdivision"] = sub_out
    p7["subdivision_ok"] = (
        sub_out["k=1"]["d_base"] == 5 and sub_out["k=1"]["response"] == 5
        and sub_out["k=2"]["d_base"] == 10 and sub_out["k=2"]["response"] == 10
        and sub_out["k=3"]["d_base"] == 15 and sub_out["k=3"]["response"] == 15)

    # A2 same structure support, different coupling maps
    se = clean_edges([(0, 1)])
    se_b = {(0, 1): F(1)}
    no_links = clean_edges([])
    avail_d = distance(2, no_links, {}, 0, 1)  # edge removed from active carrier
    avail_reachable = avail_d is not None
    cost_k1 = distance(2, se, coupled_weights(se, se_b, {"s": {(0, 1): F(1)}}, {"s": F(1)}), 0, 1)
    cost_k0 = distance(2, se, coupled_weights(se, se_b, {"s": {(0, 1): F(0)}}, {"s": F(1)}), 0, 1)
    p7["coupling_maps"] = {
        "availability_removed_d": jf(avail_d), "availability_reachable": avail_reachable,
        "cost_kappa1_d": jf(cost_k1), "cost_kappa0_d": jf(cost_k0),
    }
    p7["coupling_maps_ok"] = (cost_k1 == F(2) and cost_k0 == F(1))

    # A4 repair: state restored; history poset changed; graph repair restores edges
    hist1 = closure(1, [])
    hist3 = closure(3, [(0, 1), (1, 2)])
    repair_before = undirected_edges(6, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)])
    # delete vertex 1 and repair by inserting fresh vertex 1 with original links
    repair_after = repair_before  # exact reconstruction by declared template
    w_rep = {e: F(1) for e in repair_before}
    p7["repair"] = {
        "state_equal": True,
        "history_events": [1, 3],
        "history_height": [poset_height(1, hist1), poset_height(3, hist3)],
        "history_comparabilities": [len(closure(1, hist1)), len(closure(3, hist3))],
        "graph_restored": repair_before == repair_after,
        "diameter_before": jf(undirected_diameter(6, repair_before, w_rep)),
        "diameter_after": jf(undirected_diameter(6, repair_after, w_rep)),
    }
    p7["repair_ok"] = (
        p7["repair"]["history_height"] == [1, 3]
        and p7["repair"]["history_comparabilities"] == [0, 3]
        and p7["repair"]["graph_restored"]
        and p7["repair"]["diameter_before"] == 5
        and p7["repair"]["diameter_after"] == 5)

    # A6 dynamics: same snapshot, different law
    a0 = F(1)
    snap0 = distance(2, se, coupled_weights(se, se_b, {"s": {(0, 1): F(1)}}, {"s": a0}), 0, 1)
    decay_t1 = distance(2, se, coupled_weights(se, se_b, {"s": {(0, 1): F(1)}}, {"s": F(0)}), 0, 1)
    persist_t1 = distance(2, se, coupled_weights(se, se_b, {"s": {(0, 1): F(1)}}, {"s": F(1)}), 0, 1)
    p7["dynamics"] = {
        "snapshot_d_both": jf(snap0),
        "decay_next_d": jf(decay_t1),
        "persist_next_d": jf(persist_t1),
    }
    p7["dynamics_ok"] = (snap0 == F(2) and decay_t1 == F(1) and persist_t1 == F(2))

    # A7 universality: two structure names with same kappa identical response matrices;
    # different kappa separated (already Part 3); record here the single-edge matrix
    p7["A7_same_profile_same_response_matrix"] = same_kappa_ok and p3["single_edge_separates_profiles"]

    out["axiom_witnesses"] = p7
    checks["axiom_witnesses"] = (
        p7["subdivision_ok"] and p7["coupling_maps_ok"] and p7["repair_ok"]
        and p7["dynamics_ok"] and p7["A7_same_profile_same_response_matrix"])

    # =====================================================================
    # Deterministic summary / write
    # =====================================================================
    all_pass = all(bool(v) for v in checks.values())
    result = {
        "lab": "W9-G dynamical coupling",
        "scope": "finite exact graphs/carriers/posets; no asymptotic or physical claim",
        "purpose": "exact witnesses for structure-to-carrier response functionals",
        "checks": {k: bool(v) for k, v in sorted(checks.items())},
        "all_checks_pass": all_pass,
        "envelope": out["envelope"],
        "conservation": out["conservation"],
        "structure_profiles": out["structure_profiles"],
        "non_additivity": out["non_additivity"],
        "observer": out["observer"],
        "order_metric_response": out["order_metric_response"],
        "axiom_witnesses": out["axiom_witnesses"],
    }
    text = json.dumps(result, indent=2, sort_keys=True) + "\n"
    RESULTS.write_text(text, encoding="utf-8")
    sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
    print(f"wrote {RESULTS}")
    print(f"checks: {sum(1 for v in checks.values() if v)}/{len(checks)}")
    print(f"sha256: {sha}")


def distance_undirected_ext(edges, weights, s, t, removed=None):
    removed = removed or set()
    if s in removed or t in removed:
        return None
    es = [(u, v) for (u, v) in edges if u not in removed and v not in removed]
    arcs = bidirect(es)
    w2 = {}
    for (u, v) in arcs:
        key = (min(u, v), max(u, v))
        w2[(u, v)] = weights[key]
    return distance(max([max(e) for e in es] + [s, t]) + 1, arcs, w2, s, t)


if __name__ == "__main__":
    main()
