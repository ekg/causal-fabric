import unittest
from collections import deque
from itertools import combinations
import json
import os


# ---------- independent graph builders ----------
def adj_from_edges(n, edges):
    a = [set() for _ in range(n)]
    for u, v in edges:
        if u != v:
            a[u].add(v)
            a[v].add(u)
    return [sorted(s) for s in a]


def path(n):
    return adj_from_edges(n, [(i, i + 1) for i in range(n - 1)])


def cycle(n):
    return adj_from_edges(n, [(i, (i + 1) % n) for i in range(n)])


def torus(L):
    edges = []
    for x in range(L):
        for y in range(L):
            u = x * L + y
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                v = ((x + dx) % L) * L + ((y + dy) % L)
                if u < v:
                    edges.append((u, v))
    return adj_from_edges(L * L, edges)


def circulant(n, gens):
    edges = []
    for i in range(n):
        for g in gens:
            j = (i + g) % n
            if i < j:
                edges.append((i, j))
    return adj_from_edges(n, edges)


def q4():
    edges = []
    for i in range(16):
        for b in range(4):
            j = i ^ (1 << b)
            if i < j:
                edges.append((i, j))
    return adj_from_edges(16, edges)


def petersen():
    edges = []
    for i in range(5):
        edges += [(i, (i + 1) % 5), (i, i + 5)]
        edges += [(5 + i, 5 + (i + 2) % 5)]
    return adj_from_edges(10, edges)


def heawood():
    edges = []
    for li in range(7):
        for p in (li, (li + 1) % 7, (li + 3) % 7):
            edges.append((p, 7 + li))
    return adj_from_edges(14, edges)


def mgg_simple(n):
    edges = set()
    for x in range(n):
        for y in range(n):
            u = x * n + y
            cs = [(x + 2 * y, y), (x + 2 * y + 1, y),
                  (x, y + 2 * x), (x, y + 2 * x + 1),
                  (x - 2 * y, y), (x - 2 * y - 1, y),
                  (x, y - 2 * x), (x, y - 2 * x - 1)]
            for a, b in cs:
                v = (a % n) * n + (b % n)
                if u != v:
                    edges.add((min(u, v), max(u, v)))
    return adj_from_edges(n * n, sorted(edges))


# ---------- independent invariant routines ----------
def bfs(adj, s, skip=None):
    d = {s: 0}
    q = deque([s])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if skip and ((u, v) == skip or (v, u) == skip):
                continue
            if v not in d:
                d[v] = d[u] + 1
                q.append(v)
    return d


def diam_rad(adj):
    ds = [bfs(adj, s) for s in range(len(adj))]
    ecc = [max(d.values()) for d in ds]
    return max(ecc), min(ecc), ds


def girth(adj):
    g = None
    for s in range(len(adj)):
        dist = {s: 0}
        par = {s: -1}
        q = deque([s])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    par[v] = u
                    q.append(v)
                elif par[u] != v:
                    cand = dist[u] + dist[v] + 1
                    g = cand if g is None else min(g, cand)
    return g


def or_step(state, adj):
    n = len(adj)
    new = state[:]
    for v in range(n):
        if any(state[u] for u in adj[v]):
            new[v] = 1
    return new


def mincut(adj, s, t):
    n = len(adj)
    cap = [dict() for _ in range(n)]
    for u in range(n):
        for v in adj[u]:
            if u < v:
                cap[u][v] = 1
                cap[v][u] = 1
    flow = 0
    while True:
        par = {s: None}
        q = deque([s])
        while q and t not in par:
            u = q.popleft()
            for v in range(n):
                if v in cap[u] and cap[u][v] > 0 and v not in par:
                    par[v] = u
                    q.append(v)
        if t not in par:
            return flow
        v = t
        while v != s:
            u = par[v]
            cap[u][v] -= 1
            cap[v][u] += 1
            v = u
        flow += 1


class TestW11D(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        here = os.path.dirname(os.path.abspath(__file__))
        res_path = os.path.join(os.path.dirname(here), "results.json")
        with open(res_path, encoding="utf-8") as f:
            cls.res = json.load(f)
        cls.torus4 = torus(4)
        cls.circ14 = circulant(16, [1, -1, 4, -4])
        cls.circ15 = circulant(16, [1, -1, 5, -5])
        cls.q4 = q4()

    def test_01_producer_checks_pass(self):
        self.assertTrue(self.res["all_checks_pass"])
        self.assertEqual(self.res["checks_passed"], self.res["checks_total"])

    def test_02_Q4_is_torus4x4_explicitly(self):
        gray = [0b00, 0b01, 0b11, 0b10]
        mp = {(x, y): (gray[x] << 2) | gray[y] for x in range(4) for y in range(4)}
        for x in range(4):
            for y in range(4):
                u = x * 4 + y
                nbrs = {(mp[(xx, yy)]) for xx, yy in
                        [((x + 1) % 4, y), ((x - 1) % 4, y), (x, (y + 1) % 4), (x, (y - 1) % 4)]}
                self.assertEqual(nbrs, set(self.q4[mp[(x, y)]]))
        self.assertEqual(len(set(mp.values())), 16)

    def test_03_or_flooding_cones_equal_graph_balls(self):
        for adj in (path(8), cycle(8), self.torus4, self.circ14, petersen()):
            ds = [bfs(adj, s) for s in range(len(adj))]
            D = max(max(d.values()) for d in ds)
            for x in range(len(adj)):
                state = [0] * len(adj)
                state[x] = 1
                for t in range(D + 1):
                    ball = {v for v in range(len(adj)) if ds[x][v] <= t}
                    self.assertEqual({i for i, z in enumerate(state) if z}, ball)
                    state = or_step(state, adj)

    def test_04_coordination_radius_equals_radius(self):
        for adj in (path(8), cycle(8), self.torus4, self.circ14, petersen(), heawood()):
            D, rad, ds = diam_rad(adj)
            # OR task at a center o reaches a farthest 1 exactly at rad (or ecc(o))
            for o in range(len(adj)):
                ecc = max(ds[o].values())
                x = max(range(len(adj)), key=lambda y: ds[o].get(y, -1))
                state = [0] * len(adj)
                state[x] = 1
                first = None
                for t in range(ecc + 1):
                    if state[o] == 1:
                        first = t
                        break
                    state = or_step(state, adj)
                self.assertEqual(first, ecc)

    def test_05_repair_horizon_formula_and_bounds(self):
        for adj in (cycle(8), self.torus4, self.circ14, petersen(), heawood()):
            g = girth(adj)
            rmax = None
            for u in range(len(adj)):
                for v in adj[u]:
                    if u < v:
                        d = bfs(adj, u, skip=(u, v))
                        self.assertIn(v, d)
                        ell = d[v] + 1
                        r = (ell - 1) // 2
                        rmax = r if rmax is None else max(rmax, r)
            self.assertEqual(rmax, (g - 1) // 2)
            D, rad, _ = diam_rad(adj)
            self.assertLessEqual(rmax, rad)
            self.assertLessEqual(rad, D)
        # path edges are bridges -> infinite repair horizon
        p = path(6)
        d = bfs(p, 0, skip=(0, 1))
        self.assertNotIn(1, d)

    def test_06_mincut_distance_not_metric(self):
        k4l = adj_from_edges(5, [(i, j) for i in range(4) for j in range(i + 1, 4)] + [(0, 4)])
        self.assertEqual(mincut(k4l, 1, 2), 3)
        self.assertEqual(mincut(k4l, 1, 4), 1)
        self.assertEqual(mincut(k4l, 2, 4), 1)
        self.assertGreater(mincut(k4l, 1, 2), mincut(k4l, 1, 4) + mincut(k4l, 2, 4))

    def test_07_subdivision_scales_step_quantities_not_topo_invariants(self):
        c4 = cycle(4)
        # 2-subdivide: each edge replaced by length-2 path
        edges = [(u, v) for u in range(4) for v in c4[u] if u < v]
        nedges = []
        for k, (u, v) in enumerate(edges):
            m = 4 + k
            nedges += [(u, m), (m, v)]
        c8 = adj_from_edges(8, nedges)
        self.assertEqual(bfs(c4, 0)[2], 2)
        self.assertEqual(bfs(c8, 0)[2], 4)
        self.assertEqual(diam_rad(c4)[1], 2)
        self.assertEqual(diam_rad(c8)[1], 4)
        self.assertEqual(mincut(c4, 0, 2), mincut(c8, 0, 2))
        beta1 = lambda g: (sum(len(a) for a in g) // 2) - len(g) + 1
        self.assertEqual(beta1(c4), 1)
        self.assertEqual(beta1(c8), 1)
        self.assertEqual(girth(c4), 4)
        self.assertEqual(girth(c8), 8)

    def test_08_matched_pair_and_identical_ball_profiles(self):
        Dt, rt, dst = diam_rad(self.torus4)
        Dc, rc, dsc = diam_rad(self.circ14)
        self.assertEqual((Dt, rt), (4, 4))
        self.assertEqual((Dc, rc), (3, 3))
        balls = lambda ds: [sum(1 for x in ds[0].values() if x <= r) for r in range(max(ds[0].values()) + 1)]
        self.assertEqual(balls(dst), [1, 5, 11, 15, 16])
        self.assertEqual(balls(dsc), [1, 5, 12, 16])
        # torus vs circ16(1,5): same full ball profile but nonisomorphic (4-cycles differ)
        c15 = self.circ15
        D15, r15, ds15 = diam_rad(c15)
        self.assertEqual(balls(ds15), [1, 5, 11, 15, 16])
        self.assertEqual((D15, r15), (4, 4))
        A = [[1 if j in self.torus4[i] else 0 for j in range(16)] for i in range(16)]
        B = [[1 if j in c15[i] else 0 for j in range(16)] for i in range(16)]
        def mm(X, Y):
            return [[sum(X[i][k] * Y[k][j] for k in range(16)) for j in range(16)] for i in range(16)]
        tr4 = lambda X: sum(mm(mm(X, X), mm(X, X))[i][i] for i in range(16))
        self.assertEqual(tr4(A), 640)
        self.assertEqual(tr4(B), 704)
        self.assertNotEqual(tr4(A), tr4(B))
        # Direct independent enumeration of simple unoriented 4-cycles
        # (4-vertex subsets inducing a 4-cycle); confirms the trace-derived 24/32
        # and that 24/32 are the standard counts, not half-counts.
        import itertools
        SA = [set(x) for x in self.torus4]
        SB = [set(x) for x in c15]
        def c4_direct(adjset):
            return sum(1 for comb in itertools.combinations(range(16), 4)
                       if all(len(adjset[u] & set(comb)) == 2 for u in comb))
        self.assertEqual(c4_direct(SA), 24)
        self.assertEqual(c4_direct(SB), 32)
        # standard identity tr(A^4) = 2E + 2*sum d(d-1) + 8*C4
        for X, c4 in ((A, 24), (B, 32)):
            E = sum(sum(row) for row in X) // 2
            deg = [sum(row) for row in X]
            self.assertEqual(tr4(X), 2 * E + 2 * sum(d * (d - 1) for d in deg) + 8 * c4)

    def test_09_degenerate_rule_erases_carrier_geometry(self):
        carriers = [path(4), cycle(4), adj_from_edges(4, [(i, j) for i in range(4) for j in range(i + 1, 4)])]
        for rule in ("reset", "identity"):
            sigs = []
            for adj in carriers:
                responses = []
                for x in range(4):
                    state = [0] * 4
                    state[x] = 1
                    trace = []
                    for t in range(4):
                        trace.append(tuple(sorted(i for i, z in enumerate(state) if z)))
                        state = [0] * 4 if rule == "reset" else state
                    responses.append(trace)
                sigs.append(responses)
            self.assertEqual(sigs[0], sigs[1])
            self.assertEqual(sigs[1], sigs[2])

    def test_10_mgg_diameter_smaller_than_torus_at_N64(self):
        m = mgg_simple(8)
        t = torus(8)
        Dm, _, _ = diam_rad(m)
        Dt, _, _ = diam_rad(t)
        self.assertEqual(Dm, 4)
        self.assertEqual(Dt, 8)
        self.assertEqual(girth(m), 3)

    def test_11_girth_doubling_bound_finite_Heawood(self):
        # Heawood: Delta=3, girth=6 > 4*1+1=5; |B(v,2)|=10, M_1=4,
        # exact lower bound ((3-2)/3)*2 = 2/3.
        h = heawood()
        ds = [bfs(h, s) for s in range(14)]
        for v in range(14):
            b2 = sum(1 for x in ds[v].values() if x <= 2)
            self.assertEqual(b2, 10)
        self.assertGreaterEqual(10 / 4, 2 / 3)
        self.assertEqual(girth(h), 6)


if __name__ == "__main__":
    unittest.main()
