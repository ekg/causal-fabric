#!/usr/bin/env python3
"""Independent stdlib checker for W9-C.  Does not import the producer.
Rebuilds all graphs and recomputes invariants, edge-fault reachability,
unfolding views, and induced-ball Hanf types from scratch."""
import unittest
from collections import Counter
from itertools import combinations, permutations


def adj_from_edges(n, edges):
    a = [set() for _ in range(n)]
    for u, v in edges:
        assert u != v
        a[u].add(v)
        a[v].add(u)
    return a


def cyc(L, off=0):
    return [(off + i, off + (i + 1) % L) for i in range(L)]


def edges_of(a):
    return [(u, v) for u in range(len(a)) for v in a[u] if u < v]


def degs(a):
    return [len(x) for x in a]


def comps(a):
    seen = set()
    c = 0
    for s in range(len(a)):
        if s in seen:
            continue
        c += 1
        st = [s]
        seen.add(s)
        while st:
            u = st.pop()
            for w in a[u]:
                if w not in seen:
                    seen.add(w)
                    st.append(w)
    return c


def b1(a):
    return len(edges_of(a)) - len(a) + comps(a)


def bfs(a, s):
    d = {s: 0}
    q = [s]
    for u in q:
        for w in a[u]:
            if w not in d:
                d[w] = d[u] + 1
                q.append(w)
    return d


def diam(a):
    ds = [bfs(a, v) for v in range(len(a))]
    if any(len(d) != len(a) for d in ds):
        return None
    return max(max(d.values()) for d in ds)


def girth(a):
    best = None
    for s in range(len(a)):
        dist = {s: 0}
        par = {s: None}
        q = [s]
        for u in q:
            for v in a[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    par[v] = u
                    q.append(v)
                elif par[u] != v:
                    c = dist[u] + dist[v] + 1
                    best = c if best is None else min(best, c)
    return best


def bipartite(a):
    col = {}
    for s in range(len(a)):
        if s in col:
            continue
        col[s] = 0
        q = [s]
        for u in q:
            for v in a[u]:
                if v not in col:
                    col[v] = 1 - col[u]
                    q.append(v)
                elif col[v] == col[u]:
                    return False
    return True


def remove(a, F):
    F = set(F)
    return adj_from_edges(len(a), [e for e in edges_of(a) if e not in F])


def rft(a, anchor, sources, f, R):
    es = edges_of(a)
    for k in range(f + 1):
        for F in combinations(es, k):
            d = bfs(remove(a, F), anchor)
            for s in sources:
                if s not in d or d[s] > R:
                    return False
    return True


def view(a, v, r):
    if r == 0:
        return ()
    return tuple(sorted(view(a, u, r - 1) for u in a[v]))


def vc(a, R):
    return Counter(view(a, v, R) for v in range(len(a)))


def ball_canon(a, v, d):
    dist = bfs(a, v)
    ball = [v] + sorted(u for u in dist if u != v and dist[u] <= d)
    k = len(ball)
    pos = {u: i for i, u in enumerate(ball)}
    M = []
    for i in range(k):
        row = [0] * k
        for w in a[ball[i]]:
            if w in pos:
                row[pos[w]] = 1
        M.append(row)
    best = None
    for perm in permutations(range(1, k)):
        order = (0,) + perm
        inv = [0] * k
        for p, old in enumerate(order):
            inv[old] = p
        enc = tuple(tuple(sorted(inv[j] for j in range(k) if M[order[p]][j]))
                    for p in range(k))
        if best is None or enc < best:
            best = enc
    return best


def hanf(a, d):
    return Counter(ball_canon(a, v, d) for v in range(len(a)))


def subdiv(a, K=2):
    n = len(a)
    es = []
    nxt = n
    for u, v in edges_of(a):
        prev = u
        for _ in range(K - 1):
            es.append((prev, nxt))
            prev = nxt
            nxt += 1
        es.append((prev, v))
    return adj_from_edges(nxt, es)


class TestW9C(unittest.TestCase):
    def test_invariants_and_rft_forced_cycle(self):
        C6 = adj_from_edges(6, cyc(6))
        K33 = adj_from_edges(6, [(a, b) for a in (0, 1, 2) for b in (3, 4, 5)])
        prism = adj_from_edges(6, [(0, 1), (1, 2), (2, 0), (3, 4), (4, 5),
                                   (5, 3), (0, 3), (1, 4), (2, 5)])
        P6 = adj_from_edges(6, [(i, i + 1) for i in range(5)])
        twoC3 = adj_from_edges(6, cyc(3, 0) + cyc(3, 3))
        self.assertEqual((comps(C6), b1(C6)), (1, 1))
        self.assertEqual((comps(K33), b1(K33)), (1, 4))
        self.assertEqual((comps(P6), b1(P6)), (1, 0))
        self.assertEqual((comps(twoC3), b1(twoC3)), (2, 2))
        S = list(range(1, 6))
        for G in (C6, K33, prism):
            self.assertTrue(rft(G, 0, S, 1, 5))
            self.assertGreaterEqual(b1(G), 1)
        self.assertFalse(rft(P6, 0, S, 1, 5))
        self.assertFalse(rft(twoC3, 0, S, 1, 5))

    def test_rft_fiber_does_not_force_values(self):
        C6 = adj_from_edges(6, cyc(6))
        K33 = adj_from_edges(6, [(a, b) for a in (0, 1, 2) for b in (3, 4, 5)])
        self.assertEqual(len(C6), len(K33))
        self.assertLessEqual(max(degs(C6)), 3)
        self.assertLessEqual(max(degs(K33)), 3)
        self.assertEqual((girth(C6), girth(K33)), (6, 4))
        self.assertEqual((diam(C6), diam(K33)), (3, 2))
        self.assertEqual((bipartite(C6), bipartite(K33)), (True, True))
        self.assertNotEqual(b1(C6), b1(K33))

    def test_subdivision_invariance(self):
        C6 = adj_from_edges(6, cyc(6))
        K33 = adj_from_edges(6, [(a, b) for a in (0, 1, 2) for b in (3, 4, 5)])
        C12 = subdiv(C6)
        K33s = subdiv(K33)
        self.assertEqual((len(C12), b1(C12)), (12, 1))
        self.assertEqual((len(K33s), b1(K33s)), (15, 4))
        self.assertTrue(rft(C12, 0, [1, 2, 3, 4, 5], 1, 10))
        self.assertTrue(rft(K33s, 0, [1, 2, 3, 4, 5], 1, 10))

    def test_static_access_all_sources_forces_connectedness(self):
        C6 = adj_from_edges(6, cyc(6))
        twoC3 = adj_from_edges(6, cyc(3, 0) + cyc(3, 3))
        S = list(range(1, 6))
        self.assertTrue(rft(C6, 0, S, 0, 5))
        self.assertFalse(rft(twoC3, 0, S, 0, 5))

    def test_rft_extended_real_convention_and_theta_sharpness(self):
        # Literal extended-real reading dist<=inf is vacuous at R=inf.
        single = adj_from_edges(2, [(0, 1)])

        def literal_dist_le(adj, anchor, sources, f, R):
            es = edges_of(adj)
            for k in range(f + 1):
                for F in combinations(es, k):
                    d = bfs(remove(adj, F), anchor)
                    for s in sources:
                        if not (d.get(s, float("inf")) <= R):
                            return False
            return True

        self.assertEqual(b1(single), 0)
        self.assertTrue(literal_dist_le(single, 0, [1], 1, float("inf")))
        # The path-existence definition rejects the single edge (no a-s path
        # after deleting it); Theorem A is not vacuous at R=inf.
        self.assertFalse(rft(single, 0, [1], 1, float("inf")))
        # Theta graph with f+1=2 length-2 paths: beta1=1=f, lambda=2=f+1.
        theta = adj_from_edges(4, [(0, 2), (2, 1), (0, 3), (3, 1)])
        self.assertEqual((len(theta), len(edges_of(theta)), b1(theta)), (4, 4, 1))
        self.assertTrue(rft(theta, 0, [1, 2, 3], 1, 3))
        # For f=2 deleting both edges at an internal vertex is allowed.
        self.assertFalse(rft(theta, 0, [1, 2, 3], 2, 3))
        # C6 and 2C3 share degree/radius-0 data and portless unfolding views,
        # but their rooted induced radius-1 (Hanf ball) views differ.
        C6 = adj_from_edges(6, cyc(6))
        twoC3 = adj_from_edges(6, cyc(3, 0) + cyc(3, 3))
        self.assertEqual(sorted(degs(C6)), sorted(degs(twoC3)))
        self.assertEqual(sorted(degs(C6)), [2] * 6)
        self.assertEqual(vc(C6, 1), vc(twoC3, 1))
        self.assertNotEqual(hanf(C6, 1), hanf(twoC3, 1))

    def test_fault_local_observation_cannot_force_topology(self):
        C16 = adj_from_edges(16, cyc(16))
        twoC8 = adj_from_edges(16, cyc(8, 0) + cyc(8, 8))
        self.assertEqual((comps(C16), b1(C16)), (1, 1))
        self.assertEqual((comps(twoC8), b1(twoC8)), (2, 2))
        self.assertEqual(degs(C16), degs(twoC8))
        self.assertEqual(vc(C16, 2), vc(twoC8, 2))
        self.assertEqual(hanf(C16, 2), hanf(twoC8, 2))
        # every single-edge deletion world has matching VC and Hanf d=2
        w16_vc = Counter(tuple(sorted(vc(remove(C16, [e]), 2).items(), key=repr))
                         for e in edges_of(C16))
        w28_vc = Counter(tuple(sorted(vc(remove(twoC8, [e]), 2).items(), key=repr))
                         for e in edges_of(twoC8))
        self.assertEqual(w16_vc, w28_vc)
        w16_h = Counter(tuple(sorted(hanf(remove(C16, [e]), 2).items(), key=repr))
                        for e in edges_of(C16))
        w28_h = Counter(tuple(sorted(hanf(remove(twoC8, [e]), 2).items(), key=repr))
                        for e in edges_of(twoC8))
        self.assertEqual(w16_h, w28_h)

    def test_rft_separates_fault_local_pair(self):
        C16 = adj_from_edges(16, cyc(16))
        twoC8 = adj_from_edges(16, cyc(8, 0) + cyc(8, 8))
        S = list(range(1, 16))
        self.assertTrue(rft(C16, 0, S, 1, 15))
        self.assertFalse(rft(twoC8, 0, S, 1, 15))

    def test_hanf_ball_canonical_shapes(self):
        C10 = adj_from_edges(10, cyc(10))
        # radius 1 of a 2-regular cycle is P3 (3 vertices)
        types = hanf(C10, 1)
        self.assertEqual(len(types), 1)
        t = next(iter(types))
        self.assertEqual(len(t), 3)
        # radius 2 is P5 (5 vertices)
        types2 = hanf(C10, 2)
        self.assertEqual(len(types2), 1)
        self.assertEqual(len(next(iter(types2))), 5)


if __name__ == "__main__":
    unittest.main()
