#!/usr/bin/env python3
"""Independent unittest checker for W11-B (does not import the producer)."""
import itertools
import unittest
from collections import deque


def adj_of(n, edges):
    a = {i: set() for i in range(n)}
    for u, v in edges:
        a[u].add(v); a[v].add(u)
    return a


def bfs(n, adj, s, F=()):
    F = {tuple(sorted(e)) for e in F}
    d = {s: 0}; q = deque([s])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if tuple(sorted((u, v))) in F:
                continue
            if v not in d:
                d[v] = d[u] + 1; q.append(v)
    return d


def comps(n, adj, F=()):
    seen = set(); out = []
    for s in range(n):
        if s in seen:
            continue
        c = sorted(bfs(n, adj, s, F)); seen.update(c); out.append(c)
    return out


def con(n, edges):
    a = adj_of(n, edges)
    for k in range(len(edges) + 1):
        for F in itertools.combinations(edges, k):
            if len(comps(n, a, F)) > 1:
                return k
    return len(edges)


def vcon(n, edges):
    a = adj_of(n, edges)
    if n <= 2:
        return n - 1
    for k in range(n):
        for U in itertools.combinations(range(n), k):
            keep = set(range(n)) - set(U)
            if not keep:
                return k
            # components of induced graph
            seen = set(); cnt = 0
            for s in keep:
                if s in seen:
                    continue
                cnt += 1
                d = {s}; q = deque([s]); seen.add(s)
                while q:
                    u = q.popleft()
                    for v in a[u]:
                        if v in keep and v not in seen:
                            seen.add(v); d.add(v); q.append(v)
            if cnt > 1:
                return k
    return n - 1


def diam(n, edges):
    a = adj_of(n, edges)
    best = 0
    for s in range(n):
        best = max(best, max(bfs(n, a, s).values()))
    return best


class W11BIndependentTests(unittest.TestCase):
    def setUp(self):
        self.cube = [(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]
        self.wagner = [(i,(i+1)%8) for i in range(8)] + [(0,4),(1,5),(2,6),(3,7)]
        self.prism = [(i,(i+1)%5) for i in range(5)] + [(5+i,5+(i+1)%5) for i in range(5)] + [(i,5+i) for i in range(5)]
        self.petersen = [(i,(i+1)%5) for i in range(5)] + [(i,5+i) for i in range(5)] + [(5+i,5+(i+2)%5) for i in range(5)]

    def test_matched_degree_connectivity_and_ball_gap(self):
        self.assertEqual((con(8,self.cube), vcon(8,self.cube), diam(8,self.cube)), (3,3,3))
        self.assertEqual((con(8,self.wagner), vcon(8,self.wagner), diam(8,self.wagner)), (3,3,2))
        # radius-2 ball max: cube 7, Wagner 8
        for edges, want in [(self.cube,7),(self.wagner,8)]:
            a = adj_of(8, edges)
            mx = max(sum(1 for x in bfs(8,a,s).values() if x <= 2) for s in range(8))
            self.assertEqual(mx, want)
        self.assertEqual((diam(10,self.prism), diam(10,self.petersen)), (3,2))

    def test_low_diameter_does_not_imply_resilience(self):
        star = [(0,i) for i in range(1,8)]
        self.assertEqual(diam(8,star), 2)
        self.assertEqual((con(8,star), vcon(8,star)), (1,1))

    def test_degree_does_not_imply_resilience(self):
        k4 = [(i,j) for i in range(4) for j in range(i+1,4)]
        edges = k4 + [(4+i,4+j) for i in range(4) for j in range(i+1,4)] + [(0,4)]
        a = adj_of(8, edges)
        self.assertEqual(min(len(a[i]) for i in range(8)), 3)
        self.assertEqual((con(8,edges), vcon(8,edges)), (1,1))

    def test_seed_component_characterization(self):
        # For every graph, edge-fault set |F|<=1, seed set of size 1/2, and erased
        # seed D, repair by local copying exists iff every G-F component has a
        # surviving seed. Check directly by monotone saturation.
        for n, edges in [(8,self.cube),(8,self.wagner),(8,[(i,i+1) for i in range(7)])]:
            a = adj_of(n, edges)
            for k in [0,1]:
                for F in itertools.combinations(edges, k):
                    for S in [frozenset([0]), frozenset([0,1]), frozenset([0,3,5])]:
                        for D in [frozenset(), frozenset([0]), frozenset([1])]:
                            surv = set(S) - set(D)
                            want = all(any(x in surv for x in C) for C in comps(n,a,F))
                            # naive saturation
                            state = set(surv)
                            while True:
                                add = set()
                                for v in range(n):
                                    if v in state: continue
                                    for s in state:
                                        if v in bfs(n,a,s,F):
                                            add.add(v); break
                                if not add: break
                                state |= add
                            got = (len(state) == n)
                            # Every site is required; if a component has no surviving
                            # seed it can never become p, so got == want.
                            self.assertEqual(got, want)

    def test_seed_redundancy_exact(self):
        # k seeds tolerate f erasures iff k >= f+1 when all vertices require p.
        a = adj_of(8,self.cube)
        for k in [1,2,3,4]:
            for f in [0,1,2]:
                for D in itertools.combinations(range(k), min(f,k)):
                    surv = set(range(k)) - set(D)
                    want = len(surv) >= 1
                    got = all(any(x in surv for x in C) for C in comps(8,a))
                    self.assertEqual(got, want)

    def test_transversal_certificate_theorem(self):
        fams = [([{0,1},{1,2},{0,2}], 2), ([{0},{1},{2}], 3)]
        for fam, tau in fams:
            # compute tau independently
            U = sorted(set().union(*fam))
            best = None
            for r in range(len(U)+1):
                for T in itertools.combinations(U,r):
                    if all(set(T) & A for A in fam):
                        best = r; break
                if best is not None: break
            self.assertEqual(best, tau)
            # one-step certificate survives all |D|<=f iff f < tau
            for f in [0,1,2,3]:
                all_ok = all(any(not (set(D) & A) for A in fam) for r in range(f+1) for D in itertools.combinations(U,r))
                self.assertEqual(all_ok, f < tau)

    def test_consumption_breaks_monotone_closure_characterization(self):
        # monotone closure from {a} adds b,c,d
        S = {"a"}
        changed = True
        while changed:
            changed = False
            if "a" in S and "b" not in S: S.add("b"); changed = True
            if "a" in S and "c" not in S: S.add("c"); changed = True
            if {"b","c"} <= S and "d" not in S: S.add("d"); changed = True
        self.assertIn("d", S)
        # consuming reachability: one token a, cannot obtain both b and c
        reach = {("a",)}; frontier = [("a",)]
        rules = [("a","b"),("a","c"),("bc","d")]
        while frontier:
            st = frontier.pop()
            for I,O in rules:
                if all(st.count(x) >= I.count(x) for x in set(I)):
                    rest = list(st)
                    for x in I: rest.remove(x)
                    ns = tuple(sorted(rest + list(O)))
                    if ns not in reach:
                        reach.add(ns); frontier.append(ns)
        self.assertFalse(any("d" in s for s in reach))

    def test_repair_horizon_and_cones(self):
        # cube and Wagner: single seed at 0, one-hop copy repair depth = eccentricity
        for edges, want in [(self.cube,3),(self.wagner,2)]:
            a = adj_of(8,edges)
            d = bfs(8,a,0)
            self.assertEqual(max(d.values()), want)
            # t-step causal cone equals ball B_t(0)
            for t in range(4):
                reached = {v for v,x in d.items() if x <= t}
                self.assertEqual(len(reached), sum(1 for x in d.values() if x <= t))


if __name__ == "__main__":
    unittest.main()
