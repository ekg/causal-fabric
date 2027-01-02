#!/usr/bin/env python3
"""W8-C Task-language / intrinsic-geometry classification laboratory.

Deterministic, stdlib-only finite lab supporting
`notes/computation_as_spacetime/wave8/W8-C_task_language_geometry.md`.

Everything computed here is an exact finite witness for the declared
realization classes: anonymous portless regular graph fabrics, bounded-depth
view data, cover maps, single-anchor access clauses, supplied A4 metrics on
P6, subdivision presentations, and finite posets (order-dimension pattern
clauses). No asymptotic claim is inferred from a finite window; the asymptotic
divergence theorem is analytic in the companion note.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import math
import os
from collections import Counter
from fractions import Fraction


# ---------------------------------------------------------------------------
# Graph construction and exact invariants
# ---------------------------------------------------------------------------


def make_graphs():
    graphs = {}

    def cyc(n):
        return [(i, (i + 1) % n) for i in range(n)]

    graphs["C3"] = (3, cyc(3))
    graphs["C6"] = (6, cyc(6))

    graphs["K4"] = (4, [(i, j) for i in range(4) for j in range(i + 1, 4)])

    # Cube Q3: vertices 0..7 as 3-bit strings; edges differ in one bit.
    q3 = []
    for v in range(8):
        for b in range(3):
            w = v ^ (1 << b)
            if v < w:
                q3.append((v, w))
    graphs["Q3"] = (8, q3)

    # Complete bipartite K_{3,3}.
    k33 = [(i, 3 + j) for i in range(3) for j in range(3)]
    graphs["K3_3"] = (6, k33)

    # Triangular prism: two triangles plus three matching spokes.
    prism = (
        [(0, 1), (1, 2), (2, 0), (3, 4), (4, 5), (5, 3)]
        + [(0, 3), (1, 4), (2, 5)]
    )
    graphs["prism"] = (6, prism)

    # Mobius ladder M8: C8 plus opposite chords.
    m8 = cyc(8) + [(i, i + 4) for i in range(4)]
    graphs["M8"] = (8, m8)

    # Path P6.
    graphs["P6"] = (6, [(i, i + 1) for i in range(5)])

    # Complete binary tree on 15 vertices (root 0).
    bt_edges = []
    for i in range(7):
        bt_edges.append((i, 2 * i + 1))
        bt_edges.append((i, 2 * i + 2))
    graphs["bin_tree_15"] = (15, bt_edges)

    # 4x4 torus C4 x C4 (16 vertices).
    tor = []
    for i in range(4):
        for j in range(4):
            v = 4 * i + j
            tor.append((v, 4 * ((i + 1) % 4) + j))
            tor.append((v, 4 * i + (j + 1) % 4))
    # de-duplicate undirected edges defensively
    tor = sorted({(min(a, b), max(a, b)) for a, b in tor})
    graphs["torus_C4xC4"] = (16, tor)

    # 2-subdivision of P6: every edge replaced by a path of length 2.
    n_old = 6
    sub_edges = []
    next_v = n_old
    for a, b in [(i, i + 1) for i in range(5)]:
        sub_edges.append((a, next_v))
        sub_edges.append((next_v, b))
        next_v += 1
    graphs["subdiv_P6"] = (next_v, sub_edges)

    return graphs


def adj_list(n, edges):
    adj = [set() for _ in range(n)]
    for a, b in edges:
        assert a != b
        adj[a].add(b)
        adj[b].add(a)
    return adj


def bfs_dist(n, adj, src):
    dist = [-1] * n
    dist[src] = 0
    q = [src]
    head = 0
    while head < len(q):
        u = q[head]
        head += 1
        for w in sorted(adj[u]):
            if dist[w] == -1:
                dist[w] = dist[u] + 1
                q.append(w)
    return dist


def connected(n, adj):
    return all(d != -1 for d in bfs_dist(n, adj, 0))


def diameter(n, adj):
    return max(max(bfs_dist(n, adj, s)) for s in range(n))


def eccentricities(n, adj):
    return [max(bfs_dist(n, adj, s)) for s in range(n)]


def girth(n, edges, adj):
    """Exact girth for an undirected simple graph; 0 if acyclic."""
    best = None
    for s in range(n):
        dist = [-1] * n
        parent = [-1] * n
        dist[s] = 0
        q = [s]
        head = 0
        while head < len(q):
            u = q[head]
            head += 1
            for v in sorted(adj[u]):
                if dist[v] == -1:
                    dist[v] = dist[u] + 1
                    parent[v] = u
                    q.append(v)
                elif parent[u] != v and parent[v] != u:
                    cand = dist[u] + dist[v] + 1
                    if best is None or cand < best:
                        best = cand
    return 0 if best is None else best


def bipartite(n, adj):
    col = [-1] * n
    for s in range(n):
        if col[s] != -1:
            continue
        col[s] = 0
        q = [s]
        head = 0
        while head < len(q):
            u = q[head]
            head += 1
            for v in adj[u]:
                if col[v] == -1:
                    col[v] = 1 - col[u]
                    q.append(v)
                elif col[v] == col[u]:
                    return False
    return True


def triangles(n, adj):
    cnt = 0
    for a in range(n):
        for b in adj[a]:
            if b <= a:
                continue
            for c in adj[a]:
                if c <= b:
                    continue
                if c in adj[b]:
                    cnt += 1
    return cnt


def matrix_multiply(A, B):
    n = len(A)
    m = len(B[0])
    k = len(B)
    return [
        [sum(A[i][t] * B[t][j] for t in range(k)) for j in range(m)]
        for i in range(n)
    ]


def charpoly_adj(n, adj):
    """Exact characteristic polynomial of the adjacency matrix.

    Returns integer coefficients [c0, c1, ..., cn] for
    det(lambda I - A) = lambda^n + c1 lambda^(n-1) + ... + cn,
    via Faddeev-LeVerrier over Fraction.
    """
    A = [[Fraction(0)] * n for _ in range(n)]
    for u in range(n):
        for v in adj[u]:
            A[u][v] = Fraction(1)
    B = [[Fraction(1) if i == j else Fraction(0) for j in range(n)] for i in range(n)]
    coeffs = [Fraction(1)]
    for k in range(1, n + 1):
        AB = matrix_multiply(A, B)
        tr = sum(AB[i][i] for i in range(n))
        ck = -tr / k
        coeffs.append(ck)
        B = [[AB[i][j] + (ck if i == j else 0) for j in range(n)] for i in range(n)]
    ints = []
    for c in coeffs:
        assert c.denominator == 1
        ints.append(c.numerator)
    return ints


def ball(n, adj, v, R):
    """Closed radius-R ball around v via BFS."""
    dist = bfs_dist(n, adj, v)
    return frozenset(i for i in range(n) if dist[i] != -1 and dist[i] <= R)


def ball_sizes(n, adj):
    d = diameter(n, adj)
    out = []
    for R in range(1, d + 1):
        out.append(sorted(len(ball(n, adj, v, R)) for v in range(n)))
    return out


def min_set_cover(universe, masks):
    """Exact minimum number of masks whose union covers `universe`."""
    universe = frozenset(universe)
    masks = [frozenset(m) for m in masks if m]
    if not universe:
        return 0
    # remove dominated masks (keep maximal only)
    maximal = []
    for m in masks:
        if not any(m < other for other in masks):
            if m not in maximal:
                maximal.append(m)
    masks = maximal
    best = len(universe)

    def rec(covered, count):
        nonlocal best
        if count >= best:
            return
        if covered >= universe:
            best = count
            return
        uncovered = universe - covered
        # pick uncovered vertex covered by the fewest masks
        u = min(uncovered, key=lambda x: sum(1 for m in masks if x in m))
        for m in masks:
            if u in m:
                rec(covered | m, count + 1)

    rec(frozenset(), 0)
    return best


def doubling_lambda_int(n, adj):
    """Exact finite discrete doubling constant (maximal over radii).

    For each v and R>=1, lambda(v,R) is the minimum number of closed balls of
    radius R/2 (exact rational: 2*d <= R) whose union covers B(v,R).
    lambda_int = max_{v,R} lambda(v,R), R in 1..2*diameter.
    """
    diam = diameter(n, adj)
    if diam == 0:
        return 1
    dists = [bfs_dist(n, adj, v) for v in range(n)]
    lam = 1
    for v in range(n):
        for R in range(1, 2 * diam + 1):
            S = frozenset(i for i in range(n) if dists[v][i] != -1 and dists[v][i] <= R)
            if not S:
                continue
            masks = []
            for c in range(n):
                masks.append(frozenset(i for i in range(n) if 2 * dists[c][i] <= R))
            k = min_set_cover(S, masks)
            if k > lam:
                lam = k
    return lam


def verify_doubling_inequality(n, adj, lam):
    """Check |B(v,R)| <= (Delta+1) * lam^{ceil(log2 R)} for all v,R."""
    deg = max(len(adj[v]) for v in range(n))
    diam = diameter(n, adj)
    ok = True
    details = []
    for R in range(1, diam + 1):
        exp = 0 if R == 1 else math.ceil(math.log2(R))
        bound = (deg + 1) * (lam ** exp)
        for v in range(n):
            sz = len(ball(n, adj, v, R))
            details.append((v, R, sz, bound))
            if sz > bound:
                ok = False
    return ok, details


# ---------------------------------------------------------------------------
# Views, colour refinement, covers
# ---------------------------------------------------------------------------


def rooted_view(adj, v, R, colors=None):
    """Canonical rooted depth-R universal-cover/view tree (back-tracking allowed)."""
    if colors is None:
        c = 0
    else:
        c = colors[v]
    if R == 0:
        return (c, ())
    children = [rooted_view(adj, u, R - 1, colors) for u in adj[v]]
    children.sort()
    return (c, tuple(children))


def view_type_counts(n, adj, R, colors=None):
    cnt = Counter(rooted_view(adj, v, R, colors) for v in range(n))
    return cnt


def color_refinement_rounds(n, adj, max_rounds=None):
    """1-WL colour refinement; returns (num_classes, rounds, partition_sizes)."""
    colors = [0] * n
    if max_rounds is None:
        max_rounds = n + 1
    rounds = 0
    while rounds < max_rounds:
        sigs = [(colors[v], tuple(sorted(colors[u] for u in adj[v]))) for v in range(n)]
        uniq = sorted(set(sigs))
        newcolors = [uniq.index(s) for s in sigs]
        if len(set(newcolors)) == len(set(colors)):
            # partition did not refine (colour names may have changed)
            colors = newcolors
            break
        colors = newcolors
        rounds += 1
    sizes = sorted(Counter(colors).values(), reverse=True)
    return len(set(colors)), rounds, sizes


def int_matmul(A, B):
    n = len(A)
    return [[sum(A[i][t] * B[t][j] for t in range(n)) for j in range(n)]
            for i in range(n)]


def trace_powers(n, adj, kmax):
    """Exact integer traces tr(A^k), k=1..kmax."""
    A = [[1 if j in adj[i] else 0 for j in range(n)] for i in range(n)]
    P = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    out = []
    for _ in range(kmax):
        P = int_matmul(P, A)
        out.append(sum(P[i][i] for i in range(n)))
    return out


def induced_ball_code(n, adj, v, r):
    """Canonical rooted isomorphism code for the induced radius-r ball at v.

    Tree balls use AHU canonical rooted-tree form; cyclic balls of size <= 8
    use exhaustive rooted-graph canonicalisation fixing the root at index 0.
    """
    dist = bfs_dist(n, adj, v)
    ballv = [i for i in range(n) if dist[i] != -1 and dist[i] <= r]
    order = [v] + [u for u in ballv if u != v]
    k = len(order)
    idx = {u: i for i, u in enumerate(order)}
    S = set(ballv)
    iedges = []
    for a in ballv:
        for b in adj[a]:
            if b in S and idx[a] < idx[b]:
                iedges.append((idx[a], idx[b]))
    if len(iedges) == k - 1:
        tadj = [set() for _ in range(k)]
        for a, b in iedges:
            tadj[a].add(b)
            tadj[b].add(a)

        def tcode(u, parent):
            return tuple(sorted(tcode(w, u) for w in tadj[u] if w != parent))

        return ("tree", tcode(0, -1))
    if k <= 8:
        best = None
        for perm in itertools.permutations(range(1, k)):
            mp = [0] + list(perm)
            adj_new = [0] * k
            for a, b in iedges:
                na, nb = mp[a], mp[b]
                adj_new[na] |= 1 << nb
                adj_new[nb] |= 1 << na
            enc = tuple(adj_new[i] >> (i + 1) for i in range(k))
            if best is None or enc < best:
                best = enc
        return ("graph", k, best)
    raise RuntimeError(f"induced ball too large for exact canonicalisation: k={k}")


def hanf_type_counts(n, adj, r):
    """Multiset of rooted induced radius-r ball isomorphism types (Hanf types)."""
    return Counter(induced_ball_code(n, adj, v, r) for v in range(n))


def two_lift(n, edges, signs):
    """2-lift of a simple graph: 2*v+s; sign 0 keeps sheet, sign 1 swaps."""
    edges = sorted({(min(a, b), max(a, b)) for a, b in edges})
    out = []
    for eidx, (a, b) in enumerate(edges):
        sgn = signs[eidx]
        out.append((2 * a, 2 * b + sgn))
        out.append((2 * a + 1, 2 * b + (1 - sgn)))
    return 2 * n, sorted({(min(a, b), max(a, b)) for a, b in out})


def heawood_graph():
    # Levi/incidence graph of the Fano plane: 7 points (0..6), 7 lines (7..13).
    lines = [(0, 1, 3), (1, 2, 4), (2, 3, 5), (3, 4, 6),
             (4, 5, 0), (5, 6, 1), (6, 0, 2)]
    edges = set()
    for li, line in enumerate(lines):
        for p in line:
            edges.add((min(p, 7 + li), max(p, 7 + li)))
    return 14, sorted(edges)


def find_heawood_lifts():
    """Deterministically find two connected non-isomorphic 2-lifts of Heawood."""
    n, edges = heawood_graph()
    cands = []
    for seed in range(1, 40):
        signs = [1 if ((i * seed + 3 * seed * seed) % 7) < 3 else 0
                 for i in range(len(edges))]
        N, lift = two_lift(n, edges, signs)
        adjL = adj_list(N, lift)
        if not connected(N, adjL):
            continue
        D = diameter(N, adjL)
        tr = trace_powers(N, adjL, 6)
        cands.append({
            "seed": seed, "signs": signs, "n": N, "edges": lift,
            "adj": adjL, "diameter": D, "traces": tr,
        })
    for i in range(len(cands)):
        for j in range(i + 1, len(cands)):
            if cands[i]["diameter"] != cands[j]["diameter"] or cands[i]["traces"] != cands[j]["traces"]:
                return n, edges, cands[i], cands[j]
    raise RuntimeError("no distinct Heawood 2-lifts found in seed range")


def cover_check(nH, adjH, nG, adjG, pi):
    """Check that pi: H -> G is a surjective local-bijection graph covering."""
    if not all(0 <= pi[v] < nG for v in range(nH)):
        return False
    if len(set(pi)) != nG:
        return False
    for v in range(nH):
        img = {pi[u] for u in adjH[v]}
        if img != adjG[pi[v]] or len(img) != len(adjH[v]):
            return False
    return True


# ---------------------------------------------------------------------------
# Finite metrics and A4 witness on P6
# ---------------------------------------------------------------------------


def metric_path(n):
    return [[abs(i - j) for j in range(n)] for i in range(n)]


def metric_equilateral(n):
    return [[0 if i == j else 1 for j in range(n)] for i in range(n)]


def metric_check(M):
    n = len(M)
    for i in range(n):
        if M[i][i] != 0:
            return False
        for j in range(n):
            if M[i][j] != M[j][i] or (i != j and M[i][j] <= 0):
                return False
    for i in range(n):
        for j in range(n):
            for k in range(n):
                if M[i][k] > M[i][j] + M[j][k]:
                    return False
    return True


def metric_ball(M, x, R_times2):
    """Ball of radius R/2 where R is an integer; uses 2*d <= R."""
    return frozenset(y for y in range(len(M)) if 2 * M[x][y] <= R_times2)


def metric_ball_exact(M, x, R):
    return frozenset(y for y in range(len(M)) if M[x][y] <= R)


def metric_doubling_lambda(M):
    n = len(M)
    diam = max(max(row) for row in M)
    lam = 1
    # cover B(x,R) by radius-R/2 balls, R = 1..diam (integer radius)
    for x in range(n):
        for R in range(1, diam + 1):
            S = metric_ball_exact(M, x, R)
            masks = [metric_ball(M, c, R) for c in range(n)]
            k = min_set_cover(S, masks)
            if k > lam:
                lam = k
    return lam


def a4_step_check(M, edges):
    return all(M[a][b] <= 1 for a, b in edges)


def metric_M(M):
    return max(len(metric_ball(M, x, 2)) for x in range(len(M)))


def metric_diameter(M):
    return max(max(row) for row in M)


# ---------------------------------------------------------------------------
# Planarity certificates (rotation systems / face lists)
# ---------------------------------------------------------------------------


def faces_form_sphere(n, edges, faces):
    """Verify that `faces` are the faces of an orientable cellular sphere embedding."""
    directed = set()
    for face in faces:
        if len(face) < 3:
            return False, "face shorter than 3"
        k = len(face)
        for i in range(k):
            directed.add((face[i], face[(i + 1) % k]))
    if len(directed) != 2 * len(edges):
        return False, "wrong number of directed edge occurrences"
    undirected = set()
    for a, b in directed:
        if a == b:
            return False, "loop in face"
        undirected.add((min(a, b), max(a, b)))
    edge_set = {(min(a, b), max(a, b)) for a, b in edges}
    if undirected != edge_set:
        return False, "face edges do not match graph edges"
    euler = n - len(edges) + len(faces)
    return (euler == 2), f"V-E+F={euler}"


def _darts_from_edges(edges):
    darts = []
    for a, b in edges:
        darts.append((a, b))
        darts.append((b, a))
    return darts


def _face_count_for_rotation(n, adj, rot):
    """Trace faces of the orientable rotation system rot[v] (cyclic order)."""
    darts = _darts_from_edges([(min(u, v), max(u, v)) for u in range(n) for v in adj[u] if u < v])
    next_pos = {}
    for v in range(n):
        order = rot[v]
        k = len(order)
        for i, u in enumerate(order):
            next_pos[(u, v)] = order[(i + 1) % k]  # arrive along (u->v), leave to successor
    seen = set()
    faces = 0
    for d in darts:
        if d in seen:
            continue
        faces += 1
        cur = d
        while cur not in seen:
            seen.add(cur)
            u, v = cur
            w = next_pos[cur]
            cur = (v, w)
    return faces


def max_faces_over_rotation_systems(n, edges, limit=None):
    """Exhaustive max face count over all rotation systems (deg! per vertex)."""
    adj = adj_list(n, edges)
    neighbor_lists = [sorted(adj[v]) for v in range(n)]
    perms = [list(itertools.permutations(lst)) for lst in neighbor_lists]
    total = 1
    for p in perms:
        total *= len(p)
    if limit is not None and total > limit:
        raise RuntimeError(f"rotation enumeration too large: {total}")
    best = 0
    for choice in itertools.product(*perms):
        f = _face_count_for_rotation(n, adj, list(choice))
        if f > best:
            best = f
    return best, total


# ---------------------------------------------------------------------------
# Finite posets: order dimension and Hasse diagrams
# ---------------------------------------------------------------------------


def closure_relations(elements, rels):
    """Transitive closure of strict relations as a set of ordered pairs."""
    rel = set(rels)
    changed = True
    while changed:
        changed = False
        for a, b in list(rel):
            for c, d in list(rel):
                if b == c and (a, d) not in rel:
                    rel.add((a, d))
                    changed = True
    return rel


def is_strict_poset(elements, rels):
    for a, b in rels:
        if a == b or (b, a) in rels:
            return False
    return closure_relations(elements, rels) == set(rels)


def linear_extensions(elements, rels):
    """Generate all linear extensions of a finite strict poset."""
    elements = list(elements)
    rels = set(rels)
    preds = {e: set() for e in elements}
    for a, b in rels:
        preds[b].add(a)
    out = []
    used = set()
    order = []

    def rec():
        if len(order) == len(elements):
            out.append(tuple(order))
            return
        for e in elements:
            if e in used:
                continue
            if preds[e] <= used:
                used.add(e)
                order.append(e)
                rec()
                order.pop()
                used.remove(e)

    rec()
    return out


def intersection_equals(perms, elements, rels):
    """True iff intersection of total orders `perms` equals strict closure of rels."""
    cl = closure_relations(elements, rels)
    for a in elements:
        for b in elements:
            if a == b:
                continue
            in_all = all(p.index(a) < p.index(b) for p in perms)
            if in_all != ((a, b) in cl):
                return False
    return True


def standard_example(n):
    elems = [("a", i) for i in range(n)] + [("b", i) for i in range(n)]
    rels = set()
    for i in range(n):
        for j in range(n):
            if i != j:
                rels.add((("a", i), ("b", j)))
    return elems, rels


def standard_example_realizer(n):
    orders = []
    for i in range(n):
        L = []
        for j in range(n):
            if j != i:
                L.append(("a", j))
        L.append(("b", i))
        L.append(("a", i))
        for j in range(n):
            if j != i:
                L.append(("b", j))
        orders.append(tuple(L))
    return orders


def coordinator_poset(n):
    elems = [("a", i) for i in range(n)] + [("b", i) for i in range(n)]
    rels = set()
    for i in range(n):
        for j in range(n):
            rels.add((("a", i), ("b", j)))
    return elems, rels


def coordinator_realizer(n):
    L1 = tuple([("a", i) for i in range(n)] + [("b", j) for j in range(n)])
    L2 = tuple([("a", i) for i in reversed(range(n))]
               + [("b", j) for j in reversed(range(n))])
    return [L1, L2]


def extended_standard_example(n, chain_len):
    elems, rels = standard_example(n)
    elems = list(elems)
    chain = [("c", i) for i in range(chain_len)]
    elems = chain + elems
    rels = set(rels)
    for i in range(chain_len - 1):
        rels.add((("c", i), ("c", i + 1)))
    if chain_len > 0:
        top = ("c", chain_len - 1)
        for j in range(n):
            rels.add((top, ("a", j)))
    rels = closure_relations(elems, rels)
    return elems, rels


def extended_realizer(n, chain_len):
    orders = []
    for i in range(n):
        L = [("c", t) for t in range(chain_len)]
        for j in range(n):
            if j != i:
                L.append(("a", j))
        L.append(("b", i))
        L.append(("a", i))
        for j in range(n):
            if j != i:
                L.append(("b", j))
        orders.append(tuple(L))
    return orders


def hasse_edges(elements, rels):
    rel = closure_relations(elements, rels)
    covers = []
    for a, b in rel:
        if not any((a, c) in rel and (c, b) in rel for c in elements if c != a and c != b):
            covers.append((a, b))
    return covers


def hasse_invariants(elements, rels):
    he = hasse_edges(elements, rels)
    idx = {e: i for i, e in enumerate(elements)}
    n = len(elements)
    adj = adj_list(n, [(idx[a], idx[b]) for a, b in he])
    # underlying undirected Hasse graph
    for i in range(n):
        for j in adj[i]:
            adj[j].add(i)
    # connectivity of the underlying graph
    conn = connected(n, adj) if n > 0 else False
    beta1 = len(he) - n + 1 if conn else None
    diam = diameter(n, adj) if conn else None
    return {
        "n_elements": n,
        "hasse_edges": len(he),
        "connected": conn,
        "beta1": beta1,
        "diameter": diam,
    }


def poset_height(elements, rels):
    rel = closure_relations(elements, rels)
    # longest chain length in elements
    memo = {}

    def longest_from(x):
        if x in memo:
            return memo[x]
        nxt = [y for (a, y) in rel if a == x]
        if not nxt:
            memo[x] = 1
        else:
            memo[x] = 1 + max(longest_from(y) for y in nxt)
        return memo[x]

    return max(longest_from(x) for x in elements) if elements else 0


# ---------------------------------------------------------------------------
# Checks and main driver
# ---------------------------------------------------------------------------


class Checker:
    def __init__(self):
        self.items = []

    def check(self, name, cond, detail=""):
        ok = bool(cond)
        self.items.append({"name": name, "ok": ok, "detail": str(detail)})
        if not ok:
            raise AssertionError(f"CHECK FAILED: {name}: {detail}")
        return ok

    @property
    def n_ok(self):
        return sum(1 for it in self.items if it["ok"])

    @property
    def n_total(self):
        return len(self.items)


def main():
    ck = Checker()
    out = {}

    graphs = make_graphs()

    # ---- A. exact graph invariants --------------------------------------
    inv = {}
    adj_by_name = {}
    for name, (n, edges) in graphs.items():
        adj = adj_list(n, edges)
        adj_by_name[name] = adj
        connected_ = connected(n, adj)
        lam = doubling_lambda_int(n, adj)
        ineq_ok, _ = verify_doubling_inequality(n, adj, lam)
        classes, rounds, sizes = color_refinement_rounds(n, adj)
        views = {}
        for R in (1, 2, 3):
            cnt = view_type_counts(n, adj, R)
            views[f"R{R}"] = {"num_types": len(cnt), "counts": sorted(cnt.values())}
        inv[name] = {
            "n": n,
            "m": len(edges),
            "degree_sequence": sorted(len(adj[v]) for v in range(n)),
            "max_degree": max(len(adj[v]) for v in range(n)),
            "connected": connected_,
            "diameter": diameter(n, adj),
            "girth": girth(n, edges, adj),
            "bipartite": bipartite(n, adj),
            "beta1": len(edges) - n + 1 if connected_ else None,
            "triangles": triangles(n, adj),
            "charpoly": charpoly_adj(n, adj),
            "ball_sizes_by_radius": ball_sizes(n, adj),
            "lambda_int": lam,
            "doubling_ineq_ok": ineq_ok,
            "color_refinement": {
                "classes": classes,
                "rounds": rounds,
                "class_sizes": sizes,
            },
            "unfolding_view_types": views,
        }
        ck.check(f"graph:{name}:connected", connected_)
        ck.check(f"graph:{name}:doubling_ineq", ineq_ok,
                 f"lambda_int={lam}")
    out["graphs"] = inv

    # ---- B. regular/view witnesses --------------------------------------
    matched_pairs = [
        ("K3_3", "prism"),
        ("Q3", "M8"),
    ]
    view_witnesses = []
    for a, b in matched_pairs:
        na, ea = graphs[a]
        nb, eb = graphs[b]
        adja, adjb = adj_by_name[a], adj_by_name[b]
        # matched N and Delta
        ck.check(f"match:{a}/{b}:N", na == nb)
        ck.check(f"match:{a}/{b}:Delta",
                 max(len(adja[v]) for v in range(na)) ==
                 max(len(adjb[v]) for v in range(nb)))
        # all vertices same depth-1..3 view inside each, and views agree across
        for R in (1, 2, 3):
            ca = view_type_counts(na, adja, R)
            cb = view_type_counts(nb, adjb, R)
            ck.check(f"match:{a}/{b}:view_R{R}:single_type_each",
                     len(ca) == 1 and len(cb) == 1,
                     f"{len(ca)},{len(cb)}")
            only_a = set(ca.keys())
            only_b = set(cb.keys())
            ck.check(f"match:{a}/{b}:view_R{R}:equal_canonical",
                     only_a == only_b)
        # color refinement collapses to one class for both
        cka = color_refinement_rounds(na, adja)
        ckb = color_refinement_rounds(nb, adjb)
        ck.check(f"match:{a}/{b}:CR_single_class",
                 cka[0] == 1 and ckb[0] == 1, f"{cka}, {ckb}")
        # matched N but differing intrinsic invariants
        diff_fields = {}
        for f in ("diameter", "girth", "bipartite", "triangles", "lambda_int"):
            if inv[a][f] != inv[b][f]:
                diff_fields[f] = [inv[a][f], inv[b][f]]
        ck.check(f"match:{a}/{b}:differs", len(diff_fields) > 0, str(diff_fields))
        ck.check(f"match:{a}/{b}:charpoly_differs",
                 inv[a]["charpoly"] != inv[b]["charpoly"])
        view_witnesses.append({
            "pair": [a, b],
            "N": na,
            "Delta": inv[a]["max_degree"],
            "n_unfolding_view_types_R1_R3": [
                inv[a]["unfolding_view_types"]["R3"]["num_types"],
                inv[b]["unfolding_view_types"]["R3"]["num_types"]],
            "differing_invariants": diff_fields,
        })
    out["matched_view_witnesses"] = view_witnesses

    # ---- B2. Hanf (induced-ball) local witnesses ------------------------
    # Q3 vs M8: triangle-free cubic N=8, so radius-1 induced balls are all the
    # same star (Hanf d=1 equivalent), but radius-2 balls differ.
    q3_h1 = hanf_type_counts(8, adj_by_name["Q3"], 1)
    m8_h1 = hanf_type_counts(8, adj_by_name["M8"], 1)
    q3_h2 = hanf_type_counts(8, adj_by_name["Q3"], 2)
    m8_h2 = hanf_type_counts(8, adj_by_name["M8"], 2)
    k33_h1 = hanf_type_counts(6, adj_by_name["K3_3"], 1)
    prism_h1 = hanf_type_counts(6, adj_by_name["prism"], 1)
    ck.check("hanf:Q3/M8:r1_matched", q3_h1 == m8_h1 and len(q3_h1) == 1,
             f"{len(q3_h1)} vs {len(m8_h1)}")
    ck.check("hanf:Q3/M8:r2_differs", q3_h2 != m8_h2)
    ck.check("hanf:K3_3/prism:r1_differs", k33_h1 != prism_h1,
             f"{len(k33_h1)} vs {len(prism_h1)} types")

    # Heawood 2-lifts: two connected 2-covers of the 14-vertex Heawood graph
    # (3-regular, girth 6). Both have N=28, girth >= 6, hence every radius-2
    # induced ball is the same 10-vertex rooted tree; exact Hanf d=2 match.
    nh, he = heawood_graph()
    adj_h = adj_list(nh, he)
    ck.check("heawood:girth6", girth(nh, he, adj_h) == 6,
             f"girth={girth(nh, he, adj_h)}")
    ck.check("heawood:bipartite", bipartite(nh, adj_h))
    n_base_h, edgesH, lift1, lift2 = find_heawood_lifts()
    nH = 2 * n_base_h
    hanf_lifts = []
    for tag, lift in (("A", lift1), ("B", lift2)):
        adjL = lift["adj"]
        pi = [v // 2 for v in range(nH)]
        ck.check(f"heawood_lift{tag}:connected", connected(nH, adjL))
        ck.check(f"heawood_lift{tag}:cover", cover_check(nH, adjL, nh, adj_h, pi))
        ck.check(f"heawood_lift{tag}:N28", nH == 28)
        ck.check(f"heawood_lift{tag}:Delta3",
                 max(len(adjL[v]) for v in range(nH)) == 3)
        ck.check(f"heawood_lift{tag}:bipartite", bipartite(nH, adjL))
        r2 = hanf_type_counts(nH, adjL, 2)
        ck.check(f"heawood_lift{tag}:r2_single_tree_type",
                 len(r2) == 1 and list(r2.values()) == [28],
                 f"types={len(r2)}, counts={list(r2.values())}")
        # radius-2 induced balls are trees of 10 vertices
        code, = list(r2.keys())
        ck.check(f"heawood_lift{tag}:r2_tree_code", code[0] == "tree")
        hanf_lifts.append({
            "tag": tag,
            "seed": lift["seed"],
            "N": nH,
            "diameter": lift["diameter"],
            "traces_1_6": lift["traces"],
            "r2_type_counts": list(r2.values()),
        })
    ck.check("heawood_liftA/B:d2_hanf_match",
             hanf_type_counts(nH, lift1["adj"], 2) == hanf_type_counts(nH, lift2["adj"], 2))
    ck.check("heawood_liftA/B:geometry_differs",
             lift1["diameter"] != lift2["diameter"]
             or lift1["traces"] != lift2["traces"],
             f"diam {lift1['diameter']} vs {lift2['diameter']}")
    out["hanf_witnesses"] = {
        "Q3_vs_M8_radius1": {
            "matched": q3_h1 == m8_h1,
            "type_counts": list(q3_h1.values()),
            "radius2_matched": q3_h2 == m8_h2,
        },
        "K3_3_vs_prism_radius1": {
            "matched": k33_h1 == prism_h1,
            "K3_3_type_counts": sorted(k33_h1.values()),
            "prism_type_counts": sorted(prism_h1.values()),
        },
        "heawood_base": {
            "n": nh, "m": len(he),
            "girth": girth(nh, he, adj_h),
            "bipartite": bipartite(nh, adj_h),
            "diameter": diameter(nh, adj_h),
        },
        "heawood_2lifts": hanf_lifts,
    }

    # ---- C. covers -------------------------------------------------------
    covers = []
    # C6 -> C3: i mod 3
    n6, e6 = graphs["C6"]
    n3, e3 = graphs["C3"]
    pi63 = [i % 3 for i in range(6)]
    ck.check("cover:C6->C3", cover_check(n6, adj_by_name["C6"], n3, adj_by_name["C3"], pi63))
    # Q3 -> K4: 000,111 -> 0 ; unit vectors -> 1,2,3 by bit position; complements -> complement index
    # label: 0=000, 1=100, 2=010, 3=001, 4=011 (=comp of 1), 5=101 (comp of 2), 6=110 (comp of 3), 7=111
    pi_q3_k4 = [0, 1, 2, 3, 3, 2, 1, 0]
    # check adjacency mapping: Q3 vertex 1=001? Careful: our q3 generation uses bit-to-value:
    # v=1 (001) -> adjacent to 0,3 (011),5 (101). Mapping pi[1]=1, neighbors image {0,3,2} = all except 1 in K4 -> good.
    ck.check("cover:Q3->K4",
             cover_check(8, adj_by_name["Q3"], 4, adj_by_name["K4"], pi_q3_k4))
    for (hname, gname, pi) in [("C6", "C3", pi63), ("Q3", "K4", pi_q3_k4)]:
        nh, eh = graphs[hname]
        ng, eg = graphs[gname]
        adh, adg = adj_by_name[hname], adj_by_name[gname]
        # lifted non-uniform base colouring
        base_colors = [(i * 7 + 1) % 4 for i in range(ng)]
        colors_h = [base_colors[pi[v]] for v in range(nh)]
        ok_views = True
        for R in (1, 2, 3):
            for v in range(nh):
                if rooted_view(adh, v, R, colors_h) != rooted_view(adg, pi[v], R, base_colors):
                    ok_views = False
        ck.check(f"cover:{hname}->{gname}:fibrewise_views", ok_views)
        diff = {}
        for f in ("n", "beta1", "diameter", "girth", "charpoly"):
            if inv[hname][f] != inv[gname][f]:
                diff[f] = [inv[hname][f], inv[gname][f]]
        ck.check(f"cover:{hname}->{gname}:differs", len(diff) > 0, str(diff))
        covers.append({
            "cover": f"{hname}->{gname}",
            "map": pi,
            "fibrewise_views_equal": ok_views,
            "differing_invariants": diff,
        })
    out["cover_witnesses"] = covers

    # ---- D. access-clause witnesses -------------------------------------
    access = []
    access_pairs = [
        ("K3_3", "prism", 2, 6),
        ("Q3", "M8", 3, 8),
    ]
    for a, b, R, nbits in access_pairs:
        for name in (a, b):
            n, edges = graphs[name]
            adj = adj_by_name[name]
            # source-separated interface: one bit at every vertex (b=1)
            # anchor 0; check every vertex is inside B(0,R) => cone has >= nbits
            ball_a = ball(n, adj, 0, R)
            ck.check(f"access:{name}:ball_covers_nbits",
                     len(ball_a) >= nbits, f"|B|={len(ball_a)}, n={nbits}")
            ck.check(f"access:{name}:diameter<=R", inv[name]["diameter"] <= R,
                     f"diam={inv[name]['diameter']}, R={R}")
            # finite doubling lower bound check
            Delta = inv[name]["max_degree"]
            lam = inv[name]["lambda_int"]
            # from n/b <= |B| <= (Delta+1) lambda^ceil(log2 R)
            exp = 0 if R == 1 else math.ceil(math.log2(R))
            ck.check(f"access:{name}:finite_lower_bound",
                     nbits <= (Delta + 1) * (lam ** exp),
                     f"{nbits} <= {(Delta+1)}*{lam}^{exp}")
        access.append({
            "pair": [a, b],
            "R": R,
            "bits": nbits,
            "Delta": inv[a]["max_degree"],
            "diameters": [inv[a]["diameter"], inv[b]["diameter"]],
            "differing_invariants": {
                f: [inv[a][f], inv[b][f]]
                for f in ("diameter", "girth", "bipartite", "triangles")
                if inv[a][f] != inv[b][f]
            },
        })
    out["access_witnesses"] = access

    # threshold witness: torus (polynomial radius) vs binary tree (log radius)
    out["threshold_finite"] = {
        "torus_C4xC4": {
            "n": inv["torus_C4xC4"]["n"],
            "diameter": inv["torus_C4xC4"]["diameter"],
            "lambda_int": inv["torus_C4xC4"]["lambda_int"],
        },
        "bin_tree_15": {
            "n": inv["bin_tree_15"]["n"],
            "diameter": inv["bin_tree_15"]["diameter"],
            "lambda_int": inv["bin_tree_15"]["lambda_int"],
        },
    }

    # ---- E. supplied A4 metrics on P6 -----------------------------------
    n_p6, e_p6 = graphs["P6"]
    adj_p6 = adj_by_name["P6"]
    M_path = metric_path(n_p6)
    M_eq = metric_equilateral(n_p6)
    ck.check("metric:path_valid", metric_check(M_path))
    ck.check("metric:equilateral_valid", metric_check(M_eq))
    ck.check("metric:path_steps_leq1", a4_step_check(M_path, e_p6))
    ck.check("metric:equilateral_steps_leq1", a4_step_check(M_eq, e_p6))
    path_rec = {
        "M": metric_M(M_path),
        "lambda_int": metric_doubling_lambda(M_path),
        "diameter": metric_diameter(M_path),
        "step_ok": a4_step_check(M_path, e_p6),
    }
    eq_rec = {
        "M": metric_M(M_eq),
        "lambda_int": metric_doubling_lambda(M_eq),
        "diameter": metric_diameter(M_eq),
        "step_ok": a4_step_check(M_eq, e_p6),
    }
    ck.check("metric:path_values", path_rec == {"M": 3, "lambda_int": 3, "diameter": 5, "step_ok": True}, str(path_rec))
    ck.check("metric:equilateral_values", eq_rec == {"M": 6, "lambda_int": 6, "diameter": 1, "step_ok": True}, str(eq_rec))
    out["supplied_metrics_P6"] = {"path": path_rec, "equilateral": eq_rec}

    # ---- F. subdivision presentation witness -----------------------------
    # P6 vs 2-subdivision: same 1-complex topology (beta1=0, tree), different
    # N, diameter, and required access depth for the same 6 source bits.
    nsub, esub = graphs["subdiv_P6"]
    adj_sub = adj_by_name["subdiv_P6"]
    # images of the 6 original vertices are indices 0..5; anchor = 0
    dist_sub = bfs_dist(nsub, adj_sub, 0)
    max_dist_sub = max(dist_sub[v] for v in range(6))
    dist_p6 = bfs_dist(n_p6, adj_p6, 0)
    max_dist_p6 = max(dist_p6[v] for v in range(6))
    ck.check("subdivision:beta1_same", inv["P6"]["beta1"] == inv["subdiv_P6"]["beta1"] == 0)
    ck.check("subdivision:bipartite_same", inv["P6"]["bipartite"] and inv["subdiv_P6"]["bipartite"])
    ck.check("subdivision:diameter_doubles", inv["subdiv_P6"]["diameter"] == 2 * inv["P6"]["diameter"],
             f"{inv['P6']['diameter']} -> {inv['subdiv_P6']['diameter']}")
    ck.check("subdivision:depth_budget_splits",
             max_dist_p6 == 5 and max_dist_sub == 10,
             f"max source-anchor distance {max_dist_p6} vs {max_dist_sub}")
    out["subdivision_witness"] = {
        "P6": {"n": n_p6, "beta1": inv["P6"]["beta1"], "diameter": inv["P6"]["diameter"],
               "max_source_anchor_distance": max_dist_p6},
        "subdiv_P6": {"n": nsub, "beta1": inv["subdiv_P6"]["beta1"],
                      "diameter": inv["subdiv_P6"]["diameter"],
                      "max_source_anchor_distance": max_dist_sub},
        "fixed_depth_R5_clause": {"satisfied_by_P6": max_dist_p6 <= 5,
                                   "satisfied_by_subdiv_P6": max_dist_sub <= 5},
    }

    # ---- G. planarity certificates --------------------------------------
    # explicit sphere embeddings for prism and Q3
    prism_faces = [
        (0, 1, 2),
        (0, 3, 4, 1),
        (1, 4, 5, 2),
        (2, 5, 3, 0),
        (3, 5, 4),
    ]
    okp, msgp = faces_form_sphere(6, graphs["prism"][1], prism_faces)
    ck.check("planarity:prism_face_cert", okp, msgp)

    q3_faces = [
        (0, 1, 3, 2),      # outer square on bit2=0 (000,001,011,010)
        (4, 6, 7, 5),      # inner square on bit2=1 (100,110,111,101)
        (0, 4, 5, 1),      # side
        (1, 5, 7, 3),      # side
        (3, 7, 6, 2),      # side
        (2, 6, 4, 0),      # side
    ]
    okq, msgq = faces_form_sphere(8, graphs["Q3"][1], q3_faces)
    ck.check("planarity:Q3_face_cert", okq, msgq)

    # validate the rotation-system enumerator on prism (known planar: max faces 5)
    maxf_prism, total_rot_prism = max_faces_over_rotation_systems(
        6, graphs["prism"][1], limit=100000)
    ck.check("planarity:prism_rotation_enum_finds_sphere",
             maxf_prism == 5,
             f"max faces={maxf_prism} over {total_rot_prism} rotation systems")
    # K3,3: exhaustive over all orientable rotation systems; max faces must be < 5
    maxf_k33, total_rot_k33 = max_faces_over_rotation_systems(
        6, graphs["K3_3"][1], limit=100000)
    ck.check("planarity:K3_3_no_sphere_rotation",
             maxf_k33 < 5,
             f"max faces={maxf_k33} over {total_rot_k33} rotation systems (sphere needs 5)")
    out["planarity"] = {
        "prism": {"faces": [list(f) for f in prism_faces], "certificate": msgp, "ok": okp},
        "Q3": {"faces": [list(f) for f in q3_faces], "certificate": msgq, "ok": okq},
        "K3_3": {"max_faces": maxf_k33, "rotation_systems": total_rot_k33,
                  "sphere_requires_faces": 5, "planar": False},
    }

    # ---- H. order-dimension witnesses -----------------------------------
    order_out = {}
    for n in (2, 3, 4):
        elems, rels = standard_example(n)
        ck.check(f"order:S{n}:is_poset", is_strict_poset(elems, rels))
        exts = linear_extensions(elems, rels)
        # histogram of number of reversed diagonal pairs per linear extension
        hist = Counter()
        for perm in exts:
            pos = {e: i for i, e in enumerate(perm)}
            rev = sum(1 for i in range(n) if pos[("b", i)] < pos[("a", i)])
            hist[rev] += 1
        ck.check(f"order:S{n}:at_most_one_diagonal_reversed", set(hist.keys()) <= {0, 1}, str(dict(hist)))
        ck.check(f"order:S{n}:each_diagonal_reversible",
                 all(any(perm.index(("b", i)) < perm.index(("a", i)) for perm in exts)
                     for i in range(n)))
        realizer = standard_example_realizer(n)
        ck.check(f"order:S{n}:corrected_realizer_linear_extensions",
                 all(is_linear_extension_(perm, rels) for perm in realizer))
        ck.check(f"order:S{n}:corrected_realizer_intersection",
                 intersection_equals(realizer, elems, rels))
        # naive H3 order for i=0 must fail for n>=2
        naive = [("b", 0)] + [("a", j) for j in range(n)] + [("b", j) for j in range(1, n)]
        ck.check(f"order:S{n}:naive_H3_order_invalid",
                 not is_linear_extension_(naive, rels), str(naive))
        # coordinator same boundary, dim 2
        celems, crels = coordinator_poset(n)
        creal = coordinator_realizer(n)
        ck.check(f"order:C{n}:realizer_intersection",
                 intersection_equals(creal, celems, crels))
        ck.check(f"order:C{n}:not_chain",
                 not (("a", 0), ("a", 1)) in crels and not (("a", 1), ("a", 0)) in crels)
        order_out[f"S{n}"] = {
            "linear_extensions": len(exts),
            "reversed_diagonal_histogram": {str(k): v for k, v in sorted(hist.items())},
            "dim_lower_bound": n,
            "dim_upper_bound": n,
            "dim": n,
            "corrected_realizer_ok": True,
            "coordinator_dim": 2,
        }
    # extended pattern witnesses (same induced S3, different Hasse geometry)
    for L in (0, 4):
        elems, rels = extended_standard_example(3, L)
        ck.check(f"order:S3ext{L}:is_poset", is_strict_poset(elems, rels))
        # induced subposet on designated S_3 elements equals S_3
        designated = [("a", i) for i in range(3)] + [("b", i) for i in range(3)]
        ind = {(x, y) for x, y in rels if x in designated and y in designated}
        base_rels = standard_example(3)[1]
        ck.check(f"order:S3ext{L}:induced_S3", ind == base_rels)
        # dim >= 3 by induced subposet; explicit 3-realizer gives dim <= 3
        realizer = extended_realizer(3, L)
        ck.check(f"order:S3ext{L}:realizer_valid",
                 all(is_linear_extension_(perm, rels) for perm in realizer))
        ck.check(f"order:S3ext{L}:realizer_intersection",
                 intersection_equals(realizer, elems, rels))
        h = hasse_invariants(elems, rels)
        h["height"] = poset_height(elems, rels)
        order_out[f"S3ext_chain{L}"] = {
            "dim": 3,
            "induced_S3": True,
            "hasse": h,
        }
    # check Hasse geometry differs between L=0 and L=4
    ck.check("order:S3ext:hasse_varies",
             order_out["S3ext_chain0"]["hasse"]["n_elements"] != order_out["S3ext_chain4"]["hasse"]["n_elements"]
             and order_out["S3ext_chain0"]["hasse"]["diameter"] != order_out["S3ext_chain4"]["hasse"]["diameter"],
             f"{order_out['S3ext_chain0']['hasse']} vs {order_out['S3ext_chain4']['hasse']}")
    out["order_dimension"] = order_out

    # ---- I. classification summary table ---------------------------------
    out["classification_witnesses"] = [
        {"stratum": "V (unfolding-view set, N-blind)",
         "witness": "K3_3 vs prism (N=6, Delta=3); any N",
         "same": ["set of rooted unfolding views at all R", "Delta"],
         "different": ["N (6 vs 3 for C6/C3 cover)", "planarity",
                        "girth (4 vs 3)", "bipartite (yes vs no)",
                        "triangles (0 vs 2)"]},
        {"stratum": "VC (unfolding-view counts = 1-WL/FO^2#), matched N",
         "witness": "K3_3 vs prism (N=6); Q3 vs Mobius M8 (N=8)",
         "same": ["rooted unfolding view multiset at all R", "N", "Delta",
                   "1-WL class (one class)"],
         "different": ["planarity (nonplanar vs planar)", "girth (4 vs 3)",
                        "bipartite (yes vs no)", "diameter (3 vs 2)"]},
        {"stratum": "H (Hanf induced-ball types = FO-local)",
         "witness": "Q3 vs M8 r=1 (N=8); Heawood 2-lifts r=2 (N=28)",
         "same": ["rooted induced r-ball type counts", "N", "Delta"],
         "different": ["diameter", "adjacency spectrum (traces)",
                        "bipartite (not for Heawood covers; threshold-Hanf family)"]},
        {"stratum": "A (single-anchor access, R=2/3)",
         "witness": "K3_3 vs prism (R=2, 6 bits); Q3 vs M8 (R=3, 8 bits)",
         "same": ["n bits", "Delta", "R", "access clause"],
         "different": ["girth", "bipartite", "triangles", "diameter"]},
        {"stratum": "P (order pattern S_3)",
         "witness": "S3 vs S3 + chain below (same 6 designated events)",
         "same": ["induced S_3", "order dimension 3"],
         "different": ["N", "Hasse diameter", "Hasse beta1"]},
        {"stratum": "P vs boundary I/O",
         "witness": "S_n vs central coordinator C_n",
         "same": ["trivial boundary output 0"],
         "different": ["order dimension n vs 2"]},
        {"stratum": "G/R supplied metric",
         "witness": "P6 with path vs equilateral A4 metric",
         "same": ["carrier P6", "direct steps length <=1"],
         "different": ["M (3 vs 6)", "lambda_int (3 vs 6)"]},
        {"stratum": "presentation refinement",
         "witness": "P6 vs 2-subdivision P6'",
         "same": ["beta1=0", "bipartite"],
         "different": ["N (6 vs 11)", "diameter (5 vs 10)",
                        "max source-anchor distance (5 vs 10)"]},
    ]

    out["checks"] = {"passed": ck.n_ok, "total": ck.n_total,
                     "items": ck.items}
    out["meta"] = {
        "lane": "W8-C",
        "note": "notes/computation_as_spacetime/wave8/W8-C_task_language_geometry.md",
        "stdlib_only": True,
        "exact_arithmetic": "int/Fraction",
    }

    # Deterministic canonical JSON serialisation
    blob = json.dumps(out, sort_keys=True, indent=2, ensure_ascii=True)
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "results.json")
    with open(path, "w", encoding="utf-8") as f:
        f.write(blob + "\n")
    digest = hashlib.sha256((blob + "\n").encode()).hexdigest()
    print(f"wrote {path}")
    print(f"checks: {ck.n_ok}/{ck.n_total}")
    print(f"sha256: {digest}")


def is_linear_extension_(perm, rels):
    pos = {e: i for i, e in enumerate(perm)}
    if len(pos) != len(perm):
        return False
    return all(pos[a] < pos[b] for a, b in rels)


if __name__ == "__main__":
    main()
