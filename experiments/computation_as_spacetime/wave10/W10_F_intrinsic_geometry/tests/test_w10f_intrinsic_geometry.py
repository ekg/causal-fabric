#!/usr/bin/env python3
"""Independent unittest checker for W10-F. Does not import the producer."""
import unittest
from itertools import combinations
from collections import deque

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def adj(n, edges, removed=frozenset()):
    a = [set() for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        if i in removed:
            continue
        a[u].add(v)
        a[v].add(u)
    return a


def comps(n, edges):
    a = adj(n, edges)
    seen = set()
    c = 0
    for s in range(n):
        if s in seen:
            continue
        c += 1
        seen.add(s)
        st = [s]
        while st:
            u = st.pop()
            for v in a[u]:
                if v not in seen:
                    seen.add(v)
                    st.append(v)
    return c


def beta(n, edges):
    return len(edges) - n + comps(n, edges)


def mincut(n, edges):
    best = len(edges)
    for mask in range(1 << (n - 1)):
        A = {0} | {i + 1 for i in range(n - 1) if (mask >> i) & 1}
        if len(A) == n:
            continue
        c = sum(1 for u, v in edges if (u in A) != (v in A))
        best = min(best, c)
    return best


def bfs(n, edges, src, removed=frozenset()):
    a = adj(n, edges, removed)
    d = [-1] * n
    d[src] = 0
    q = deque([src])
    while q:
        u = q.popleft()
        for v in a[u]:
            if d[v] < 0:
                d[v] = d[u] + 1
                q.append(v)
    return d


def rft(n, edges, a, S, f, R):
    m = len(edges)
    for r in range(f + 1):
        for F in combinations(range(m), r):
            d = bfs(n, edges, a, set(F))
            for s in S:
                if d[s] < 0 or (R is not None and d[s] > R):
                    return False
    return True


def E(pairs):
    return [tuple(sorted(p)) for p in pairs]


C6 = E([(i, (i + 1) % 6) for i in range(6)])
K33 = E([(i, 3 + j) for i in range(3) for j in range(3)])
PRISM = E([(0, 1), (1, 2), (0, 2), (3, 4), (4, 5), (3, 5), (0, 3), (1, 4), (2, 5)])
SD = E([(0, 2), (2, 1), (0, 3), (3, 1), (0, 4), (4, 5), (5, 1)])
CUBE = E([(i, i ^ 1) for i in range(8) if i < (i ^ 1)] +
         [(i, i ^ 2) for i in range(8) if i < (i ^ 2)] +
         [(i, i ^ 4) for i in range(8) if i < (i ^ 4)])
K44 = E([(i, 4 + j) for i in range(4) for j in range(4)])
CUBE7 = E(CUBE + [(0, 7)])


def enum_n6(delta):
    all_edges = list(combinations(range(6), 2))
    M = len(all_edges)
    vinc = [0] * 6
    for i, (u, v) in enumerate(all_edges):
        vinc[u] |= 1 << i
        vinc[v] |= 1 << i
    cuts = []
    for mask in range(1 << 5):
        A = {0} | {i + 1 for i in range(5) if (mask >> i) & 1}
        if len(A) == 6:
            continue
        cm = 0
        for i, (u, v) in enumerate(all_edges):
            if (u in A) != (v in A):
                cm |= 1 << i
        cuts.append(cm)
    assert len(cuts) == 31
    h2, h3 = {}, {}
    addable = 0
    nonmax = {}
    total2 = total3 = sat3 = 0
    for mask in range(1 << M):
        degs = [(mask & vinc[v]).bit_count() for v in range(6)]
        if max(degs) > delta:
            continue
        mc = min((mask & cm).bit_count() for cm in cuts)
        if mc == 0:
            continue
        ecount = mask.bit_count()
        b = ecount - 6 + 1
        if mc >= 2:
            total2 += 1
            h2[b] = h2.get(b, 0) + 1
            can = any(not ((mask >> i) & 1) and degs[u] < delta and degs[v] < delta
                      for i, (u, v) in enumerate(all_edges))
            if can:
                addable += 1
            elif not all(d == delta for d in degs):
                nonmax[str(ecount)] = nonmax.get(str(ecount), 0) + 1
        if mc >= 3:
            total3 += 1
            h3[b] = h3.get(b, 0) + 1
            if all(d == delta for d in degs):
                sat3 += 1
    return total2, h2, addable, nonmax, total3, h3, sat3


class W10FTests(unittest.TestCase):
    def test_invariants(self):
        expected = {
            (6, tuple(C6)): (6, 1, 2),
            (6, tuple(K33)): (9, 4, 3),
            (6, tuple(PRISM)): (9, 4, 3),
            (6, tuple(SD)): (7, 2, 2),
            (8, tuple(CUBE)): (12, 5, 3),
            (8, tuple(K44)): (16, 9, 4),
            (8, tuple(CUBE7)): (13, 6, 3),
        }
        for (n, e), (ne, b, lam) in expected.items():
            e = list(e)
            self.assertEqual(len(e), ne)
            self.assertEqual(beta(n, e), b)
            self.assertEqual(mincut(n, e), lam)

    def test_rft_pairs(self):
        S6 = [1, 2, 3, 4, 5]
        S8 = [1, 2, 3, 4, 5, 6, 7]
        # Q1 single-query no-go pair
        self.assertTrue(rft(6, C6, 0, S6, 1, 5))
        self.assertTrue(rft(6, K33, 0, S6, 1, 5))
        self.assertNotEqual(beta(6, C6), beta(6, K33))
        # Q2 budget-saturated
        self.assertTrue(rft(6, PRISM, 0, S6, 2, 6))
        self.assertTrue(rft(6, K33, 0, S6, 2, 6))
        # Q3 variation at N=8 Delta<=4
        self.assertTrue(rft(8, CUBE, 0, S8, 2, 4))
        self.assertTrue(rft(8, K44, 0, S8, 2, 4))
        self.assertTrue(rft(8, CUBE7, 0, S8, 2, 4))
        self.assertEqual((beta(8, CUBE), beta(8, K44), beta(8, CUBE7)), (5, 9, 6))
        # exact threshold pair
        for g in (C6, SD):
            self.assertTrue(rft(6, g, 0, S6, 1, 6))
            self.assertFalse(rft(6, g, 0, S6, 2, 6))
        self.assertEqual((beta(6, C6), beta(6, SD)), (1, 2))

    def test_planarity_rotation_cert(self):
        def planarity(n, edges):
            nbrs = [sorted(x) for x in adj(n, edges)]
            choices = []
            for v in range(n):
                cyc = nbrs[v]
                if len(cyc) <= 2:
                    choices.append([tuple(cyc)])
                else:
                    first = cyc[0]
                    rest = cyc[1:]
                    perms = []
                    for i, x in enumerate(rest):
                        perms.append((first, x, rest[1 - i]))
                    choices.append(perms)
            found = False
            maxf = -1
            # cartesian product
            stack = [()]
            for ch in choices:
                stack = [p + (x,) for p in stack for x in ch]
            for combo in stack:
                succ = {}
                for v in range(n):
                    cyc = combo[v]
                    k = len(cyc)
                    for i, u in enumerate(cyc):
                        succ[(v, u)] = cyc[(i + 1) % k]
                darts = [(u, v) for u, v in edges] + [(v, u) for u, v in edges]
                seen = set()
                faces = 0
                for d0 in darts:
                    if d0 in seen:
                        continue
                    faces += 1
                    cur = d0
                    while cur not in seen:
                        seen.add(cur)
                        u, v = cur
                        w = succ[(v, u)]
                        cur = (v, w)
                maxf = max(maxf, faces)
                if n - len(edges) + faces == 2:
                    found = True
            return found, maxf
        self.assertEqual(planarity(6, C6), (True, 2))
        self.assertEqual(planarity(6, PRISM), (True, 5))
        self.assertEqual(planarity(6, K33), (False, 3))
        p, mf = planarity(8, CUBE)
        self.assertTrue(p)
        self.assertEqual(mf, 6)

    def test_exhaustive_n6_monotone_classification(self):
        t2, h2, addable, nonmax, t3, h3, sat3 = enum_n6(3)
        self.assertEqual(t2, 1660)
        self.assertEqual(h2, {1: 60, 2: 720, 3: 810, 4: 70})
        self.assertEqual(addable, 1410)
        self.assertEqual(nonmax, {"8": 180})
        self.assertEqual(t3, 70)
        self.assertEqual(h3, {4: 70})
        self.assertEqual(sat3, 70)
        # Delta=4 admits beta1 variation in the lambda>=3 fiber
        t2b, h2b, _, _, t3b, h3b, _ = enum_n6(4)
        self.assertEqual(t3b, 820)
        self.assertEqual(h3b, {4: 70, 5: 465, 6: 270, 7: 15})
        self.assertGreaterEqual(len(h3b), 2)

    def test_directed_and_time_unfolded(self):
        def directed_reach(n, arcs, src, removed):
            a = [[] for _ in range(n)]
            for i, (u, v) in enumerate(arcs):
                if i not in removed:
                    a[u].append(v)
            seen = {src}
            st = [src]
            while st:
                u = st.pop()
                for v in a[u]:
                    if v not in seen:
                        seen.add(v)
                        st.append(v)
            return seen

        def mincut_dir(n, arcs, a, s):
            for r in range(len(arcs) + 1):
                for R in combinations(range(len(arcs)), r):
                    if s not in directed_reach(n, arcs, a, set(R)):
                        return r
            return len(arcs)

        def pack_dir(n, arcs, a, s):
            paths = set()

            def rec(v, vis, used):
                if v == s:
                    paths.add(frozenset(used))
                    return
                for i, (u, w) in enumerate(arcs):
                    if u != v or i in used or (w in vis and w != s):
                        continue
                    rec(w, vis | {w}, used + [i])
            rec(a, {a}, [])
            P = list(paths)
            best = 0

            def bt(i, used, cnt):
                nonlocal best
                if cnt + len(P) - i <= best:
                    return
                if i == len(P):
                    best = max(best, cnt)
                    return
                bt(i + 1, used, cnt)
                if not (P[i] & used):
                    bt(i + 1, used | P[i], cnt + 1)
            bt(0, frozenset(), 0)
            return best

        def ub(n, arcs):
            es = sorted({tuple(sorted(p)) for p in arcs})
            return beta(n, es)

        diamond = [(0, 1), (0, 2), (1, 3), (2, 3)]
        theta3 = [(0, 1), (0, 2), (0, 3), (1, 4), (2, 4), (3, 4)]
        path = [(0, 1), (1, 2)]
        self.assertEqual(mincut_dir(4, diamond, 0, 3), 2)
        self.assertEqual(pack_dir(4, diamond, 0, 3), 2)
        self.assertEqual(ub(4, diamond), 1)
        self.assertEqual(mincut_dir(5, theta3, 0, 4), 3)
        self.assertEqual(pack_dir(5, theta3, 0, 4), 3)
        self.assertEqual(ub(5, theta3), 2)
        self.assertEqual(ub(3, path), 0)
        # time-unfolded C4
        arcs = []
        for t in range(2):
            for u in range(4):
                for w in ((u + 1) % 4, (u - 1) % 4):
                    arcs.append((t * 4 + u, (t + 1) * 4 + w))
        self.assertEqual(mincut_dir(12, arcs, 0, 8), 2)
        self.assertEqual(pack_dir(12, arcs, 0, 8), 2)
        self.assertEqual(ub(12, arcs), 6)
        self.assertEqual(comps(12, sorted({tuple(sorted(p)) for p in arcs})), 2)

    def test_hypergraph_non_graph_carrier(self):
        def reach(nv, hedges, src, removed):
            R = {src}
            changed = True
            while changed:
                changed = False
                for i, e in enumerate(hedges):
                    if i in removed:
                        continue
                    if any(v in R for v in e):
                        for v in e:
                            if v not in R:
                                R.add(v)
                                changed = True
            return R

        def mincut(nv, hedges, a, s):
            for r in range(len(hedges) + 1):
                for R in combinations(range(len(hedges)), r):
                    if s not in reach(nv, hedges, a, set(R)):
                        return r
            return len(hedges)

        def paths(nv, hedges, a, s):
            out = set()

            def rec(v, vis, used):
                if v == s:
                    out.add(frozenset(used))
                    return
                for i, e in enumerate(hedges):
                    if i in used or v not in e:
                        continue
                    for w in e:
                        if w == v or (w in vis and w != s):
                            continue
                        rec(w, vis | {w}, used + [i])
            rec(a, {a}, [])
            return out

        def packing(nv, hedges, a, s):
            P = [p for p in paths(nv, hedges, a, s)]
            best = 0

            def bt(i, used, cnt):
                nonlocal best
                if i == len(P):
                    best = max(best, cnt)
                    return
                bt(i + 1, used, cnt)
                if not (P[i] & used):
                    bt(i + 1, used | P[i], cnt + 1)
            bt(0, frozenset(), 0)
            return best

        def levi_beta1(nv, hedges):
            n_inc = nv + len(hedges)
            es = []
            for i, e in enumerate(hedges):
                for v in e:
                    es.append((v, nv + i))
            return len(es) - n_inc + comps(n_inc, es)

        sharp = (4, [frozenset({0, 1, 2}), frozenset({0, 1, 3})])
        shared = (7, [frozenset({0, 2, 6}), frozenset({6, 1, 3}),
                      frozenset({0, 4, 6}), frozenset({6, 5, 1})])
        for (nv, hs), exp_cut, exp_pack, exp_beta in [
                (sharp, 2, 2, 1), (shared, 2, 2, 2)]:
            self.assertEqual(mincut(nv, hs, 0, 1), exp_cut)
            self.assertEqual(packing(nv, hs, 0, 1), exp_pack)
            self.assertEqual(levi_beta1(nv, hs), exp_beta)

    def test_single_query_language_no_go(self):
        # For signature I={(a=0,S=V\{0},f=1,R=5)}, both C6 and K3,3 have
        # profile True, while beta1 and planarity differ. Any Boolean clause
        # in this language satisfied by one is satisfied by both, so no such
        # clause can force either value on a fiber containing them.
        S6 = [1, 2, 3, 4, 5]
        prof = [rft(6, g, 0, S6, 1, 5) for g in (C6, K33)]
        self.assertEqual(prof, [True, True])
        self.assertNotEqual(beta(6, C6), beta(6, K33))


if __name__ == "__main__":
    unittest.main()
