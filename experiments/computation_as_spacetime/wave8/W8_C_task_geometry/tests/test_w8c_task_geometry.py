#!/usr/bin/env python3
"""Independent unittest checker for the W8-C task-language geometry lab.

Does NOT import `w8c_task_geometry.py`; rebuilds all graphs, views, covers,
doubling covers, metrics, planarity certificates and posets independently.
"""

import itertools
import json
import math
import os
import unittest
from collections import Counter
from fractions import Fraction


# ---------------------------------------------------------------------------
# independent basic graph utilities
# ---------------------------------------------------------------------------


def adj(n, edges):
    a = [set() for _ in range(n)]
    for u, v in edges:
        a[u].add(v)
        a[v].add(u)
    return a


def bfs(n, a, s):
    d = [-1] * n
    d[s] = 0
    q = [s]
    for u in q:
        for w in a[u]:
            if d[w] < 0:
                d[w] = d[u] + 1
                q.append(w)
    return d


def dists(n, a):
    return [bfs(n, a, s) for s in range(n)]


def diam(n, a):
    return max(max(row) for row in dists(n, a))


def girth(n, edges, a):
    best = None
    for s in range(n):
        d = [-1] * n
        p = [-1] * n
        d[s] = 0
        q = [s]
        for u in q:
            for v in a[u]:
                if d[v] < 0:
                    d[v] = d[u] + 1
                    p[v] = u
                    q.append(v)
                elif p[u] != v and p[v] != u:
                    c = d[u] + d[v] + 1
                    if best is None or c < best:
                        best = c
    return 0 if best is None else best


def is_bipartite(n, a):
    col = {}
    for s in range(n):
        if s in col:
            continue
        col[s] = 0
        q = [s]
        for u in q:
            for v in a[u]:
                if v in col:
                    if col[v] == col[u]:
                        return False
                else:
                    col[v] = 1 - col[u]
                    q.append(v)
    return True


def triangle_count(n, a):
    return sum(
        1
        for x, y, z in itertools.combinations(range(n), 3)
        if y in a[x] and z in a[x] and z in a[y]
    )


def charpoly(A):
    n = len(A)
    B = [[Fraction(1 if i == j else 0) for j in range(n)] for i in range(n)]
    cs = [Fraction(1)]
    for k in range(1, n + 1):
        AB = [[sum(A[i][t] * B[t][j] for t in range(n)) for j in range(n)] for i in range(n)]
        ck = -sum(AB[i][i] for i in range(n)) / k
        cs.append(ck)
        B = [[AB[i][j] + (ck if i == j else 0) for j in range(n)] for i in range(n)]
    return [int(x) for x in cs]  # all integral for graph adjacency matrices


def adj_matrix(n, a):
    return [[Fraction(1 if j in a[i] else 0) for j in range(n)] for i in range(n)]


# ---------------------------------------------------------------------------
# independent views / colour refinement / covers
# ---------------------------------------------------------------------------


def view(a, v, R, colors=None):
    c = 0 if colors is None else colors[v]
    if R == 0:
        return (c, ())
    return (c, tuple(sorted(view(a, u, R - 1, colors) for u in a[v])))


def view_types(n, a, R, colors=None):
    return Counter(view(a, v, R, colors) for v in range(n))


def wl_classes(n, a):
    col = [0] * n
    while True:
        sig = [(col[v], tuple(sorted(col[u] for u in a[v]))) for v in range(n)]
        uq = {s: i for i, s in enumerate(sorted(set(sig)))}
        new = [uq[s] for s in sig]
        if len(set(new)) == len(set(col)):
            return len(set(new))
        col = new


def is_cover(nh, ah, ng, ag, pi):
    if set(pi) != set(range(ng)):
        return False
    for v in range(nh):
        if len(ah[v]) != len(ag[pi[v]]):
            return False
        if {pi[u] for u in ah[v]} != ag[pi[v]]:
            return False
    return True


# ---------------------------------------------------------------------------
# independent ball-cover / doubling
# ---------------------------------------------------------------------------


def ball(a, v, R):
    d = bfs(len(a), a, v)
    return frozenset(i for i in range(len(a)) if 0 <= d[i] <= R)


def min_cover(S, masks):
    S = frozenset(S)
    best = len(S)

    def go(cov, k):
        nonlocal best
        if k >= best:
            return
        if S <= cov:
            best = k
            return
        u = min(S - cov, key=lambda x: sum(1 for m in masks if x in m))
        for m in masks:
            if u in m and not (m <= cov):
                go(cov | m, k + 1)

    go(frozenset(), 0)
    return best


def lam_int(n, a):
    D = diam(n, a)
    ds = dists(n, a)
    best = 1
    for v in range(n):
        for R in range(1, 2 * D + 1):
            S = frozenset(i for i in range(n) if 0 <= ds[v][i] <= R)
            masks = [frozenset(i for i in range(n) if 2 * ds[c][i] <= R) for c in range(n)]
            best = max(best, min_cover(S, masks))
    return best


def matmul(A, B):
    n = len(A)
    return [[sum(A[i][t] * B[t][j] for t in range(n)) for j in range(n)]
            for i in range(n)]


def traces(n, a, kmax):
    A = [[1 if j in a[i] else 0 for j in range(n)] for i in range(n)]
    P = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    out = []
    for _ in range(kmax):
        P = matmul(P, A)
        out.append(sum(P[i][i] for i in range(n)))
    return out


def induced_ball_code(n, a, v, r):
    d = bfs(n, a, v)
    ballv = [i for i in range(n) if 0 <= d[i] <= r]
    order = [v] + [u for u in ballv if u != v]
    k = len(order)
    pos = {u: i for i, u in enumerate(order)}
    S = set(ballv)
    ie = [(pos[x], pos[y]) for x in ballv for y in a[x] if y in S and pos[x] < pos[y]]
    if len(ie) == k - 1:
        t = [set() for _ in range(k)]
        for x, y in ie:
            t[x].add(y)
            t[y].add(x)

        def code(u, p):
            return tuple(sorted(code(w, u) for w in t[u] if w != p))

        return ("T", code(0, -1))
    assert k <= 8
    best = None
    for perm in itertools.permutations(range(1, k)):
        m = [0] + list(perm)
        adjnew = [0] * k
        for x, y in ie:
            a1, b1 = m[x], m[y]
            adjnew[a1] |= 1 << b1
            adjnew[b1] |= 1 << a1
        enc = tuple(adjnew[i] >> (i + 1) for i in range(k))
        if best is None or enc < best:
            best = enc
    return ("G", k, best)


def hanf_types(n, a, r):
    return Counter(induced_ball_code(n, a, v, r) for v in range(n))


def two_lift(edges, signs):
    edges = sorted({(min(a, b), max(a, b)) for a, b in edges})
    e = []
    for i, (u, v) in enumerate(edges):
        sg = signs[i]
        e += [(2 * u, 2 * v + sg), (2 * u + 1, 2 * v + 1 - sg)]
    return sorted({(min(a, b), max(a, b)) for a, b in e})


def heawood():
    lines = [(0, 1, 3), (1, 2, 4), (2, 3, 5), (3, 4, 6), (4, 5, 0), (5, 6, 1), (6, 0, 2)]
    es = {(min(p, 7 + i), max(p, 7 + i)) for i, l in enumerate(lines) for p in l}
    return sorted(es)


# ---------------------------------------------------------------------------
# independent poset utilities
# ---------------------------------------------------------------------------


def closure(rels):
    rel = set(rels)
    while True:
        add = {(a, d) for (a, b) in rel for (c, d) in rel if b == c and (a, d) not in rel}
        if not add:
            return rel
        rel |= add


def extensions(elems, rels):
    rels = closure(rels)
    out = []

    def rec(order, used):
        if len(order) == len(elems):
            out.append(tuple(order))
            return
        for e in elems:
            if e not in used and all((p, e) not in rels or p in used for p in elems):
                rec(order + [e], used | {e})

    rec([], set())
    return out


def is_ext(perm, rels):
    pos = {e: i for i, e in enumerate(perm)}
    return len(pos) == len(perm) and all(pos[a] < pos[b] for a, b in rels)


def inter_eq(perms, elems, rels):
    cl = closure(rels)
    for x in elems:
        for y in elems:
            if x == y:
                continue
            same = all(p.index(x) < p.index(y) for p in perms)
            if same != ((x, y) in cl):
                return False
    return True


def S(n):
    elems = [("a", i) for i in range(n)] + [("b", i) for i in range(n)]
    rels = {(("a", i), ("b", j)) for i in range(n) for j in range(n) if i != j}
    return elems, rels


def S_realizer(n):
    out = []
    for i in range(n):
        L = [("a", j) for j in range(n) if j != i] + [("b", i), ("a", i)] + [
            ("b", j) for j in range(n) if j != i
        ]
        out.append(tuple(L))
    return out


def C(n):
    elems = [("a", i) for i in range(n)] + [("b", i) for i in range(n)]
    rels = {(("a", i), ("b", j)) for i in range(n) for j in range(n)}
    return elems, rels


def C_realizer(n):
    return [
        tuple([("a", i) for i in range(n)] + [("b", j) for j in range(n)]),
        tuple([("a", i) for i in reversed(range(n))] + [("b", j) for j in reversed(range(n))]),
    ]


def S_ext(n, L):
    elems, rels = S(n)
    chain = [("c", i) for i in range(L)]
    rels = set(rels)
    for i in range(L - 1):
        rels.add((("c", i), ("c", i + 1)))
    if L:
        for j in range(n):
            rels.add((("c", L - 1), ("a", j)))
    elems = chain + elems
    return elems, closure(rels)


def S_ext_realizer(n, L):
    out = []
    for i in range(n):
        Lst = [("c", t) for t in range(L)]
        Lst += [("a", j) for j in range(n) if j != i]
        Lst += [("b", i), ("a", i)]
        Lst += [("b", j) for j in range(n) if j != i]
        out.append(tuple(Lst))
    return out


def hasse_stats(elems, rels):
    rel = closure(rels)
    covers = []
    for a, b in rel:
        if not any((a, c) in rel and (c, b) in rel for c in elems if c not in (a, b)):
            covers.append((a, b))
    idx = {e: i for i, e in enumerate(elems)}
    n = len(elems)
    a = adj(n, [(idx[x], idx[y]) for x, y in covers])
    for i in range(n):
        for j in list(a[i]):
            a[j].add(i)
    return {
        "n": n,
        "hasse_edges": len(covers),
        "beta1": len(covers) - n + 1,
        "diameter": diam(n, a),
    }


# ---------------------------------------------------------------------------
# fixtures built independently
# ---------------------------------------------------------------------------


def cyc(n):
    return [(i, (i + 1) % n) for i in range(n)]


def graphs():
    g = {}
    g["C3"] = (3, cyc(3))
    g["C6"] = (6, cyc(6))
    g["K4"] = (4, [(i, j) for i in range(4) for j in range(i + 1, 4)])
    g["Q3"] = (8, [(v, v ^ (1 << b)) for v in range(8) for b in range(3) if v < (v ^ (1 << b))])
    g["K3_3"] = (6, [(i, 3 + j) for i in range(3) for j in range(3)])
    g["prism"] = (6, [(0, 1), (1, 2), (2, 0), (3, 4), (4, 5), (5, 3), (0, 3), (1, 4), (2, 5)])
    g["M8"] = (8, cyc(8) + [(i, i + 4) for i in range(4)])
    g["P6"] = (6, [(i, i + 1) for i in range(5)])
    g["bin_tree_15"] = (
        15,
        [e for i in range(7) for e in ((i, 2 * i + 1), (i, 2 * i + 2))],
    )
    tor = set()
    for i in range(4):
        for j in range(4):
            v = 4 * i + j
            tor.add(tuple(sorted((v, 4 * ((i + 1) % 4) + j))))
            tor.add(tuple(sorted((v, 4 * i + (j + 1) % 4))))
    g["torus_C4xC4"] = (16, sorted(tor))
    sub = []
    nxt = 6
    for i in range(5):
        sub += [(i, nxt), (nxt, i + 1)]
        nxt += 1
    g["subdiv_P6"] = (nxt, sub)
    return g


G = graphs()
A = {name: adj(n, e) for name, (n, e) in G.items()}


# ---------------------------------------------------------------------------
# tests
# ---------------------------------------------------------------------------


class W8CTaskGeometryTests(unittest.TestCase):
    def test_matched_regular_views_and_invariants(self):
        for x, y in (("K3_3", "prism"), ("Q3", "M8")):
            nx, ex = G[x]
            ny, ey = G[y]
            self.assertEqual(nx, ny)
            self.assertEqual(max(len(A[x][v]) for v in range(nx)),
                             max(len(A[y][v]) for v in range(ny)))
            for R in (1, 2, 3):
                vx = view_types(nx, A[x], R)
                vy = view_types(ny, A[y], R)
                self.assertEqual(len(vx), 1)
                self.assertEqual(len(vy), 1)
                self.assertEqual(set(vx), set(vy))
            self.assertEqual(wl_classes(nx, A[x]), 1)
            self.assertEqual(wl_classes(ny, A[y]), 1)
        # K3,3 vs prism: same girth? no
        self.assertEqual(girth(6, G["K3_3"][1], A["K3_3"]), 4)
        self.assertEqual(girth(6, G["prism"][1], A["prism"]), 3)
        self.assertTrue(is_bipartite(6, A["K3_3"]))
        self.assertFalse(is_bipartite(6, A["prism"]))
        self.assertEqual(triangle_count(6, A["K3_3"]), 0)
        self.assertEqual(triangle_count(6, A["prism"]), 2)
        # Q3 vs M8: diameter 3 vs 2, bipartite differs
        self.assertEqual(diam(8, A["Q3"]), 3)
        self.assertEqual(diam(8, A["M8"]), 2)
        self.assertTrue(is_bipartite(8, A["Q3"]))
        self.assertFalse(is_bipartite(8, A["M8"]))
        # characteristic polynomials differ
        self.assertNotEqual(
            charpoly(adj_matrix(6, A["K3_3"])),
            charpoly(adj_matrix(6, A["prism"])),
        )
        self.assertNotEqual(
            charpoly(adj_matrix(8, A["Q3"])),
            charpoly(adj_matrix(8, A["M8"])),
        )

    def test_cover_maps_and_fibrewise_views(self):
        pi63 = [i % 3 for i in range(6)]
        self.assertTrue(is_cover(6, A["C6"], 3, A["C3"], pi63))
        piq = [0, 1, 2, 3, 3, 2, 1, 0]
        self.assertTrue(is_cover(8, A["Q3"], 4, A["K4"], piq))
        for (hn, gn, pi) in (("C6", "C3", pi63), ("Q3", "K4", piq)):
            nh = G[hn][0]
            ng = G[gn][0]
            base = [(i * 5 + 3) % 4 for i in range(ng)]
            cols = [base[pi[v]] for v in range(nh)]
            for R in (1, 2, 3):
                for v in range(nh):
                    self.assertEqual(view(A[hn], v, R, cols), view(A[gn], pi[v], R, base))
        # invariants differ on cover pair
        self.assertNotEqual(diam(6, A["C6"]), diam(3, A["C3"]))
        self.assertNotEqual(charpoly(adj_matrix(8, A["Q3"])),
                            charpoly(adj_matrix(4, A["K4"])))

    def test_access_clause_witnesses(self):
        # K3,3/prism: n=6 bits, R=2, anchor 0; ball covers all vertices
        for name in ("K3_3", "prism"):
            n, _ = G[name]
            self.assertTrue(len(ball(A[name], 0, 2)) >= 6)
            self.assertLessEqual(diam(n, A[name]), 2)
        # Q3/M8: n=8 bits, R=3
        for name in ("Q3", "M8"):
            n, _ = G[name]
            self.assertTrue(len(ball(A[name], 0, 3)) >= 8)
            self.assertLessEqual(diam(n, A[name]), 3)
        # finite doubling inequality: n <= (Delta+1) * lambda^{ceil(log2 R)}
        checks = [("K3_3", 2, 6), ("prism", 2, 6), ("Q3", 3, 8), ("M8", 3, 8),
                  ("bin_tree_15", 6, 15), ("torus_C4xC4", 4, 16)]
        for name, R, bits in checks:
            n, _ = G[name]
            Delta = max(len(A[name][v]) for v in range(n))
            lam = lam_int(n, A[name])
            exp = 0 if R == 1 else math.ceil(math.log2(R))
            self.assertLessEqual(bits, (Delta + 1) * (lam ** exp), name)
            # also check inequality over all vertices/radii for small graphs
            if n <= 8:
                for v in range(n):
                    for RR in range(1, diam(n, A[name]) + 1):
                        e = 0 if RR == 1 else math.ceil(math.log2(RR))
                        self.assertLessEqual(len(ball(A[name], v, RR)),
                                             (Delta + 1) * (lam ** e))

    def test_expected_lambda_values(self):
        self.assertEqual(lam_int(6, A["K3_3"]), 4)
        self.assertEqual(lam_int(6, A["prism"]), 4)
        self.assertEqual(lam_int(8, A["Q3"]), 4)
        self.assertEqual(lam_int(8, A["M8"]), 4)
        self.assertEqual(lam_int(15, A["bin_tree_15"]), 5)
        self.assertEqual(lam_int(16, A["torus_C4xC4"]), 5)

    def test_supplied_metrics_on_P6(self):
        n, edges = G["P6"]

        def mcheck(M):
            for i in range(n):
                for j in range(n):
                    if M[i][j] != M[j][i] or (i != j and M[i][j] <= 0):
                        return False
                    for k in range(n):
                        if M[i][k] > M[i][j] + M[j][k]:
                            return False
            return True

        def mdbl(M):
            D = max(max(r) for r in M)
            out = 1
            for x in range(n):
                for R in range(1, D + 1):
                    S = frozenset(y for y in range(n) if M[x][y] <= R)
                    masks = [frozenset(y for y in range(n) if 2 * M[c][y] <= R)
                             for c in range(n)]
                    out = max(out, min_cover(S, masks))
            return out

        Mp = [[abs(i - j) for j in range(n)] for i in range(n)]
        Me = [[0 if i == j else 1 for j in range(n)] for i in range(n)]
        self.assertTrue(mcheck(Mp) and mcheck(Me))
        self.assertTrue(all(Mp[u][v] <= 1 for u, v in edges))
        self.assertTrue(all(Me[u][v] <= 1 for u, v in edges))
        self.assertEqual(max(len([y for y in range(n) if Mp[x][y] <= 1]) for x in range(n)), 3)
        self.assertEqual(max(len([y for y in range(n) if Me[x][y] <= 1]) for x in range(n)), 6)
        self.assertEqual(mdbl(Mp), 3)
        self.assertEqual(mdbl(Me), 6)
        self.assertEqual(max(max(r) for r in Mp), 5)
        self.assertEqual(max(max(r) for r in Me), 1)

    def test_subdivision_presentation_witness(self):
        n, _ = G["P6"]
        ns, _ = G["subdiv_P6"]
        self.assertEqual(diam(n, A["P6"]), 5)
        self.assertEqual(diam(ns, A["subdiv_P6"]), 10)
        self.assertTrue(is_bipartite(n, A["P6"]))
        self.assertTrue(is_bipartite(ns, A["subdiv_P6"]))
        dsub = bfs(ns, A["subdiv_P6"], 0)
        dp6 = bfs(n, A["P6"], 0)
        self.assertEqual(max(dp6[v] for v in range(6)), 5)
        self.assertEqual(max(dsub[v] for v in range(6)), 10)
        # fixed R=5 access clause: satisfied by P6, violated by subdivision
        self.assertLessEqual(max(dp6[v] for v in range(6)), 5)
        self.assertGreater(max(dsub[v] for v in range(6)), 5)

    def test_planarity_certificates(self):
        def sphere_ok(n, edges, faces):
            directed = set()
            for f in faces:
                for i in range(len(f)):
                    directed.add((f[i], f[(i + 1) % len(f)]))
            if len(directed) != 2 * len(edges):
                return False
            und = {(min(a, b), max(a, b)) for a, b in directed}
            return und == {(min(a, b), max(a, b)) for a, b in edges} and \
                n - len(edges) + len(faces) == 2

        prism_faces = [(0, 1, 2), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0), (3, 5, 4)]
        self.assertTrue(sphere_ok(6, G["prism"][1], prism_faces))
        q3_faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (1, 5, 7, 3), (3, 7, 6, 2), (2, 6, 4, 0)]
        self.assertTrue(sphere_ok(8, G["Q3"][1], q3_faces))

        # exhaustive rotation systems for K3,3 (6 vertices of degree 3 -> 6^6)
        a = A["K3_3"]
        nbrs = [sorted(a[v]) for v in range(6)]
        best = 0
        for choice in itertools.product(*[list(itertools.permutations(x)) for x in nbrs]):
            succ = {}
            for v in range(6):
                order = choice[v]
                for i, u in enumerate(order):
                    succ[(u, v)] = order[(i + 1) % 3]
            seen = set()
            faces = 0
            darts = [(u, v) for u in range(6) for v in a[u]]
            for d in darts:
                if d in seen:
                    continue
                faces += 1
                cur = d
                while cur not in seen:
                    seen.add(cur)
                    cur = (cur[1], succ[cur])
            best = max(best, faces)
        # sphere requires V-E+F=2 -> F=5; max is 3 (torus embeddings)
        self.assertEqual(best, 3)

    def test_standard_example_dimension(self):
        for n in (2, 3):
            elems, rels = S(n)
            exts = extensions(elems, rels)
            self.assertEqual(len(exts), 6 if n == 2 else 48)
            for p in exts:
                rev = sum(1 for i in range(n) if p.index(("b", i)) < p.index(("a", i)))
                self.assertLessEqual(rev, 1)
            for i in range(n):
                self.assertTrue(any(p.index(("b", i)) < p.index(("a", i)) for p in exts))
            real = S_realizer(n)
            self.assertTrue(all(is_ext(p, rels) for p in real))
            self.assertTrue(inter_eq(real, elems, rels))
            naive = [("b", 0)] + [("a", j) for j in range(n)] + [("b", j) for j in range(1, n)]
            self.assertFalse(is_ext(naive, rels))
            # coordinator: same total relation set pattern but dim 2
            celems, crels = C(n)
            creal = C_realizer(n)
            self.assertTrue(inter_eq(creal, celems, crels))
            self.assertNotIn((("a", 0), ("a", 1)), crels)
            self.assertNotIn((("a", 1), ("a", 0)), crels)

    def test_extended_S3_pattern_hasse_variation(self):
        e0, r0 = S_ext(3, 0)
        e4, r4 = S_ext(3, 4)
        base_rels = S(3)[1]
        designated = [("a", i) for i in range(3)] + [("b", i) for i in range(3)]
        for L, (e, r) in ((0, (e0, r0)), (4, (e4, r4))):
            ind = {(x, y) for x, y in r if x in designated and y in designated}
            self.assertEqual(ind, base_rels)
            real = S_ext_realizer(3, L)
            self.assertTrue(all(is_ext(p, r) for p in real))
            self.assertTrue(inter_eq(real, e, r))
        s0 = hasse_stats(e0, r0)
        s4 = hasse_stats(e4, r4)
        self.assertEqual(s0, {"n": 6, "hasse_edges": 6, "beta1": 1, "diameter": 3})
        self.assertEqual(s4, {"n": 10, "hasse_edges": 12, "beta1": 3, "diameter": 5})

    def test_hanf_local_witnesses(self):
        # Q3 vs M8: radius-1 induced balls identical (triangle-free cubic, N=8)
        self.assertEqual(hanf_types(8, A["Q3"], 1), hanf_types(8, A["M8"], 1))
        self.assertEqual(list(hanf_types(8, A["Q3"], 1).values()), [8])
        self.assertNotEqual(hanf_types(8, A["Q3"], 2), hanf_types(8, A["M8"], 2))
        # K3,3 vs prism are NOT radius-1 Hanf equivalent (triangle in prism)
        self.assertNotEqual(hanf_types(6, A["K3_3"], 1), hanf_types(6, A["prism"], 1))

        # Heawood base and two connected 2-lifts (N=28, girth >= 6)
        he = heawood()
        ah = adj(14, he)
        self.assertEqual(girth(14, he, ah), 6)
        self.assertTrue(is_bipartite(14, ah))
        found = []
        for seed in range(1, 40):
            signs = [1 if ((i * seed + 3 * seed * seed) % 7) < 3 else 0 for i in range(len(he))]
            lift = two_lift(he, signs)
            al = adj(28, lift)
            if not all(x >= 0 for x in bfs(28, al, 0)):
                continue
            found.append((seed, signs, al, diam(28, al), traces(28, al, 6)))
        self.assertGreaterEqual(len(found), 2)
        pair = None
        for i in range(len(found)):
            for j in range(i + 1, len(found)):
                if found[i][3] != found[j][3] or found[i][4] != found[j][4]:
                    pair = (found[i], found[j])
                    break
            if pair:
                break
        self.assertIsNotNone(pair)
        (s1, sg1, a1, d1, t1), (s2, sg2, a2, d2, t2) = pair
        for sg, aL in ((sg1, a1), (sg2, a2)):
            # cover Heawood under v -> v//2
            self.assertTrue(is_cover(28, aL, 14, ah, [v // 2 for v in range(28)]))
            self.assertGreaterEqual(girth(28, two_lift(he, sg), aL), 6)
            r2 = hanf_types(28, aL, 2)
            self.assertEqual(len(r2), 1)
            self.assertEqual(list(r2.values()), [28])
            self.assertEqual(next(iter(r2))[0], "T")
        self.assertEqual(hanf_types(28, a1, 2), hanf_types(28, a2, 2))
        self.assertTrue(d1 != d2 or t1 != t2)

    def test_results_json_manifest(self):
        here = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(os.path.dirname(here), "results.json")
        if not os.path.exists(path):
            self.skipTest("results.json not generated yet")
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(data["checks"]["passed"], data["checks"]["total"])
        self.assertGreaterEqual(data["checks"]["total"], 120)
        self.assertEqual(data["meta"]["lane"], "W8-C")


if __name__ == "__main__":
    unittest.main()
