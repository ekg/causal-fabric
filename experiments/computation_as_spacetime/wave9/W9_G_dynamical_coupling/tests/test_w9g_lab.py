#!/usr/bin/env python3
"""Independent checks for the W9-G dynamical coupling finite lab.

Does not import the producer.  Rebuilds carriers, paths, views, posets,
linear-extension certificates and integer/rational arithmetic from scratch,
then compares against results.json.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import os
import subprocess
import sys
import unittest
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
RESULTS = HERE / "results.json"
PRODUCER = HERE / "w9g_lab.py"
F = Fraction


def load():
    return json.loads(RESULTS.read_text(encoding="utf-8"))


def jf(x):
    if x is None:
        return None
    if isinstance(x, Fraction):
        return int(x) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"
    return x


# directed graphs -----------------------------------------------------------

def paths(n, edges, s, t):
    adj = {u: [] for u in range(n)}
    for u, v in edges:
        adj[u].append(v)
    out = []

    def dfs(u, cur, seen):
        if u == t:
            out.append(tuple(cur))
            return
        for v in sorted(adj[u]):
            if v not in seen:
                dfs(v, cur + [v], seen | {v})

    if s == t:
        return [()]
    dfs(s, [s], {s})
    return out


def pweight(p, w):
    return sum((w[(p[i], p[i + 1])] for i in range(len(p) - 1)), F(0))


def dcost(n, edges, w, s, t):
    ps = paths(n, edges, s, t)
    return None if not ps else min(pweight(p, w) for p in ps)


def all_d(n, edges, w):
    return {(s, t): dcost(n, edges, w, s, t)
            for s in range(n) for t in range(n) if s != t}


def bidirect(edges):
    out = set()
    for u, v in edges:
        if u != v:
            out.add((min(u, v), max(u, v)))
            out.add((max(u, v), min(u, v)))
    return sorted(out)


def und_edges(edges):
    return sorted({(min(u, v), max(u, v)) for u, v in edges if u != v})


# undirected weighted shortest / views -------------------------------------

def und_distance(n, edges, w, s, t, removed=()):
    removed = set(removed)
    if s in removed or t in removed:
        return None
    adj = {u: [] for u in range(n)}
    for (u, v) in und_edges(edges):
        if u in removed or v in removed:
            continue
        adj[u].append((v, w[(u, v)]))
        adj[v].append((u, w[(u, v)]))
    import heapq
    dist = {s: F(0)}
    pq = [(F(0), s)]
    while pq:
        d, u = heapq.heappop(pq)
        if d != dist.get(u):
            continue
        for v, ww in adj[u]:
            nd = d + ww
            if v not in dist or nd < dist[v]:
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    return dist.get(t)


def und_diam(n, edges, w):
    ds = [und_distance(n, edges, w, s, t) for s in range(n) for t in range(n) if s != t]
    return None if any(x is None for x in ds) else max(ds)


def hop_ball(n, edges, o, R):
    adj = {u: [] for u in range(n)}
    for (u, v) in und_edges(edges):
        adj[u].append(v)
        adj[v].append(u)
    dist = {o: 0}
    q = [o]
    for u in q:
        for v in sorted(adj[u]):
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def view(n, edges, w, labels, o, R, use_edges=None):
    hd = hop_ball(n, use_edges or edges, o, R)
    ball = sorted(v for v in hd if hd[v] <= R)
    bset = set(ball)
    es = []
    for (u, v) in und_edges(edges):
        if u in bset and v in bset:
            es.append((u, v, jf(w[(u, v)])))
    return (tuple(sorted((v, hd[v]) for v in ball)),
            tuple(sorted(es)),
            tuple((v, labels.get(v, "0")) for v in ball))


def induced_dist(n, edges, w, o, R, x, y):
    hd = hop_ball(n, edges, o, R)
    ball = {v for v, d in hd.items() if d <= R}
    if x not in ball or y not in ball:
        return None
    sub = [(u, v) for (u, v) in und_edges(edges) if u in ball and v in ball]
    return und_distance(n, sub, w, x, y) if any(x in e for e in sub) else (F(0) if x == y else None)


def half_cover(n, edges):
    return max(sum(1 for d in hop_ball(n, edges, v, 1).values() if d <= 1) for v in range(n))


# posets -------------------------------------------------------------------

def clos(n, rel):
    R = set((a, b) for a, b in rel if a != b)
    changed = True
    while changed:
        changed = False
        add = set()
        for a, b in R:
            for c, d in R:
                if b == c and a != d and (a, d) not in R:
                    add.add((a, d))
        if add:
            R |= add
            changed = True
    return R


def lin_ext(n, rel):
    R = clos(n, rel)
    out = []
    for p in itertools.permutations(range(n)):
        pos = {v: i for i, v in enumerate(p)}
        if all(pos[a] < pos[b] for a, b in R):
            out.append(p)
    return out


def intersect_orders(orders):
    n = len(orders[0])
    return {(x, y) for x in range(n) for y in range(n) if x != y
            and all(o.index(x) < o.index(y) for o in orders)}


def realizes(orders, n, rel):
    return intersect_orders(orders) == clos(n, rel)


def odim(n, rel):
    R = clos(n, rel)
    exts = lin_ext(n, R)
    if len(exts) == 1:
        return 1
    for k in range(2, len(exts) + 1):
        for comb in itertools.combinations(exts, k):
            if realizes(comb, n, R):
                return k
    return None


def width(n, rel):
    R = clos(n, rel)
    best = 0
    for mask in range(1 << n):
        sub = [i for i in range(n) if mask & (1 << i)]
        if len(sub) <= best:
            continue
        if all((a, b) not in R and (b, a) not in R
               for a, b in itertools.combinations(sub, 2)):
            best = len(sub)
    return best


def mat_rank(rows):
    M = [[F(x) for x in row] for row in rows]
    if not M:
        return 0
    nr, nc = len(M), len(M[0])
    r = 0
    for c in range(nc):
        piv = next((i for i in range(r, nr) if M[i][c] != 0), None)
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(nr):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [M[i][j] - f * M[r][j] for j in range(nc)]
        r += 1
    return r


def inc_rank(n, edges):
    B = [[F(0) for _ in edges] for _ in range(n)]
    for j, (u, v) in enumerate(edges):
        B[u][j] = F(-1)
        B[v][j] = F(1)
    return mat_rank(B)


# ---------------------------------------------------------------------------

class W9GTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = load()

    # -- Part 1 -------------------------------------------------------------
    def test_envelope_clamp_concavity(self):
        par = [(0, 1), (1, 3), (0, 2), (2, 3)]
        base = {e: F(1) for e in par}
        vals = {}
        for (a, b) in [(0, 0), (1, 0), (0, 1), (1, 1)]:
            w = dict(base)
            if a:
                w[(0, 1)] += F(1)
            if b:
                w[(0, 2)] += F(1)
            vals[(a, b)] = dcost(4, par, w, 0, 3)
        self.assertEqual(vals, {(0, 0): F(2), (1, 0): F(2), (0, 1): F(2), (1, 1): F(3)})
        self.assertEqual(self.r["envelope"]["parallel2_d03"]["(1, 1)"], 3)
        self.assertTrue(self.r["envelope"]["parallel2_clamp_ok"])

        tri = [(0, 1), (1, 2), (0, 2)]
        tb = {(0, 1): F(1), (1, 2): F(1), (0, 2): F(3, 2)}
        f = lambda a: min(F(3, 2) + a, F(2))
        pts = [F(0), F(1, 4), F(1, 2), F(3, 4), F(1), F(3, 2), F(2)]
        for a in pts:
            w = dict(tb)
            w[(0, 2)] += a
            self.assertEqual(dcost(3, tri, w, 0, 2), f(a))
            self.assertEqual(self.r["envelope"]["triangle_d02_of_a"][str(a)], jf(f(a)))
        for x, y in itertools.combinations(pts, 2):
            self.assertGreaterEqual(f((x + y) / 2), (f(x) + f(y)) / 2)
        eps = F(1, 1000)
        self.assertEqual((f(eps) - f(0)) / eps, F(1))
        self.assertEqual((f(1) - f(1 - eps)) / eps, F(0))
        self.assertTrue(self.r["envelope"]["triangle_concave"])
        self.assertTrue(self.r["envelope"]["triangle_clamp_ok"])
        self.assertTrue(self.r["envelope"]["P5_bridge_law_ok"])

        # P5 bridge law independently
        p5 = [(i, i + 1) for i in range(4)]
        arcs = bidirect(p5)
        w0 = {e: F(1) for e in arcs}
        kap = {e: (F(1) if {e[0], e[1]} == {1, 2} else F(0)) for e in arcs}
        w1 = {e: w0[e] + kap[e] for e in arcs}
        for x in range(5):
            for y in range(5):
                if x == y:
                    continue
                resp = dcost(5, arcs, w1, x, y) - dcost(5, arcs, w0, x, y)
                separated = (x in (0, 1)) != (y in (0, 1))
                self.assertEqual(resp, F(1) if separated else F(0))

    def test_bridge_corollary_reachability_qualifier(self):
        # Directed one-arc carrier u->v: pair (v,u) is separated by the
        # underlying undirected bridge cut but is not reachable in that
        # direction; both one-sided minima are +infinity and Delta is
        # undefined (infinity - infinity), not t.
        arc = [(0, 1)]
        w0 = {(0, 1): F(1)}
        self.assertEqual(dcost(2, arc, w0, 0, 1), F(1))
        self.assertIsNone(dcost(2, arc, w0, 1, 0))
        w1 = {(0, 1): F(2)}
        self.assertEqual(dcost(2, arc, w1, 0, 1), F(2))
        self.assertIsNone(dcost(2, arc, w1, 1, 0))
        # Reachable crossing pair responds t=1; reverse pair remains undefined.
        self.assertEqual(dcost(2, arc, w1, 0, 1) - dcost(2, arc, w0, 0, 1), F(1))

    # -- Part 2 -------------------------------------------------------------
    def test_gradient_conservation_and_ranks(self):
        c3 = [(0, 1), (1, 2), (2, 0)]
        base = {e: F(10) for e in c3}
        phi = {0: F(0), 1: F(1), 2: F(2)}
        wg = {(u, v): phi[v] - phi[u] for u, v in c3}
        for a in (F(0), F(1)):
            w = {e: base[e] + a * wg[e] for e in c3}
            for x in range(3):
                for y in range(3):
                    if x != y:
                        self.assertEqual(dcost(3, c3, w, x, y) - dcost(3, c3, base, x, y),
                                         a * (phi[y] - phi[x]))
        self.assertTrue(self.r["conservation"]["C3_gradient_all_ok"])

        # bidirected square gradient leaves optimal path sets unchanged
        sq = [(0, 1), (1, 2), (2, 3), (3, 0)]
        arcs = bidirect(sq)
        bs = {e: (F(3) if e in [(0, 1), (1, 2)] else F(4)) for e in arcs}
        phi2 = {0: F(0), 1: F(1), 3: F(1), 2: F(2)}
        g = {(u, v): phi2[v] - phi2[u] for u, v in arcs}
        for x in range(4):
            for y in range(4):
                if x == y:
                    continue
                p0 = paths(4, arcs, x, y)
                d0 = min(pweight(p, bs) for p in p0)
                opt0 = {p for p in p0 if pweight(p, bs) == d0}
                for a in (F(0), F(1, 2), F(1)):
                    w = {e: bs[e] + a * g[e] for e in arcs}
                    d1 = min(pweight(p, w) for p in p0)
                    self.assertEqual(d1, d0 + a * (phi2[y] - phi2[x]))
                    self.assertEqual({p for p in p0 if pweight(p, w) == d1}, opt0)

        # incidence ranks and circulation dimensions
        carriers = {"P5": (5, [(i, i + 1) for i in range(4)]),
                    "C4": (4, sq),
                    "K4": (4, [(i, j) for i in range(4) for j in range(i + 1, 4)]),
                    "K33": (6, [(i, j) for i in (0, 1, 2) for j in (3, 4, 5)])}
        for name, (n, es) in carriers.items():
            es = und_edges(es)
            rk = inc_rank(n, es)
            self.assertEqual(rk, n - 1)
            self.assertEqual(len(es) - rk, len(es) - n + 1)
            row = self.r["conservation"]["cycle_ranks"][name]
            self.assertEqual(row["incidence_rank"], rk)
            self.assertEqual(row["circulation_dim"], len(es) - rk)

        # symmetric +1 on bidirected edges gives 2-cycle sum 2
        self.assertTrue(self.r["conservation"]["symmetric_nonzero_not_gradient"])
        for u, v in sq:
            self.assertEqual(F(1) + F(1), F(2))
        # DAG diamond
        dag = [(0, 1), (0, 2), (1, 3), (2, 3)]
        wg2 = {(0, 1): F(1), (1, 3): F(2), (0, 2): F(2), (2, 3): F(1)}
        wn2 = {(0, 1): F(1), (1, 3): F(2), (0, 2): F(3), (2, 3): F(1)}
        self.assertEqual(sorted({pweight(p, wg2) for p in paths(4, dag, 0, 3)}), [F(3)])
        self.assertEqual(sorted({pweight(p, wn2) for p in paths(4, dag, 0, 3)}), [F(3), F(4)])
        self.assertTrue(self.r["conservation"]["dag_diamond_ok"])
        self.assertEqual(self.r["conservation"]["sc3_graph_count"], 18)
        self.assertTrue(self.r["conservation"]["gradient_iff_cycle_zero_all"])

    # -- Part 3 -------------------------------------------------------------
    def test_structure_profile_and_context(self):
        base = {(0, 1): F(1)}
        for k in (F(0), F(1), F(2)):
            vals = [dcost(2, [(0, 1)], {(0, 1): F(1) + a * k}, 0, 1) for a in (F(0), F(1), F(2))]
            self.assertEqual(vals, [1, 1 + k, 1 + 2 * k])
            self.assertEqual(self.r["structure_profiles"]["single_edge_profile_responses"][str(k)],
                             {"0": jf(1), "1": jf(1 + k), "2": jf(1 + 2 * k)})
        self.assertTrue(self.r["structure_profiles"]["same_kappa_same_weights"])
        self.assertTrue(self.r["structure_profiles"]["context_dependence_ok"])

        tri = [(0, 1), (1, 2), (0, 2)]
        tb = {(0, 1): F(3, 4), (1, 2): F(3, 4), (0, 2): F(1)}
        wdir = dict(tb)
        wdir[(0, 2)] += 1
        self.assertEqual(dcost(3, tri, wdir, 0, 2) - dcost(3, tri, tb, 0, 2), F(1, 2))
        woff = dict(tb)
        woff[(0, 1)] += 1
        self.assertEqual(dcost(3, tri, woff, 0, 2) - dcost(3, tri, tb, 0, 2), F(0))

        # bridge P3
        br = [(0, 1), (1, 2)]
        arcs = bidirect(br)
        w0 = {e: F(1) for e in arcs}
        kap = {e: (F(1) if {e[0], e[1]} == {0, 1} else F(0)) for e in arcs}
        w1 = {e: w0[e] + kap[e] for e in arcs}
        self.assertEqual(dcost(3, arcs, w1, 0, 2) - dcost(3, arcs, w0, 0, 2), F(1))

    # -- Part 4 -------------------------------------------------------------
    def test_non_additivity_and_gradient_additivity(self):
        self.assertTrue(self.r["non_additivity"]["synergy_joint_gt_sum"])
        self.assertTrue(self.r["non_additivity"]["saturation_subadditive"])
        self.assertTrue(self.r["non_additivity"]["gradient_two_structure_additivity"])

        par = [(0, 1), (1, 3), (0, 2), (2, 3)]
        base = {e: F(1) for e in par}
        w = dict(base)
        w[(0, 1)] += 1
        w[(0, 2)] += 1
        self.assertEqual(dcost(4, par, w, 0, 3), F(3))
        # saturation
        sat = [(0, 1), (1, 3), (0, 2), (2, 3)]
        sb = {(0, 1): F(1, 2), (1, 3): F(1, 2), (0, 2): F(3, 2), (2, 3): F(3, 2)}
        d0 = dcost(4, sat, sb, 0, 3)
        w1 = dict(sb); w1[(0, 1)] += 2
        w2 = dict(sb); w2[(1, 3)] += 2
        w3 = dict(sb); w3[(0, 1)] += 2; w3[(1, 3)] += 2
        self.assertEqual((d0, dcost(4, sat, w1, 0, 3), dcost(4, sat, w2, 0, 3), dcost(4, sat, w3, 0, 3)),
                         (F(1), F(3), F(3), F(3)))
        # gradient additivity on C3
        c3 = [(0, 1), (1, 2), (2, 0)]
        b3 = {e: F(10) for e in c3}
        ps = {0: F(0), 1: F(1), 2: F(2)}
        pt = {0: F(0), 1: F(1), 2: F(0)}
        ws = {(u, v): ps[v] - ps[u] for u, v in c3}
        wt = {(u, v): pt[v] - pt[u] for u, v in c3}
        for a, b in itertools.product((F(0), F(1, 2), F(1)), repeat=2):
            d0 = dcost(3, c3, b3, 0, 2)
            dst = dcost(3, c3, {e: b3[e] + a * ws[e] + b * wt[e] for e in c3}, 0, 2)
            da = dcost(3, c3, {e: b3[e] + a * ws[e] for e in c3}, 0, 2)
            db = dcost(3, c3, {e: b3[e] + b * wt[e] for e in c3}, 0, 2)
            self.assertEqual(dst - d0, (da - d0) + (db - d0))

    # -- Part 5 -------------------------------------------------------------
    def test_observer_horizon_and_internal_order(self):
        p6 = [(i, i + 1) for i in range(5)]
        w = {e: F(1) for e in p6}
        lab = {v: "0" for v in range(6)}
        base_view = view(6, p6, w, lab, 0, 2)
        hd6 = hop_ball(6, p6, 0, 2)
        ball = {v for v, d in hd6.items() if d <= 2}
        self.assertEqual(ball, {0, 1, 2})
        for v in range(6):
            l2 = dict(lab); l2[v] = "1"
            self.assertEqual(view(6, p6, w, l2, 0, 2) != base_view, v in ball)
        for e in w:
            w2 = dict(w); w2[e] = F(2)
            self.assertEqual(view(6, p6, w2, lab, 0, 2) != base_view, e[0] in ball and e[1] in ball)
        self.assertTrue(self.r["observer"]["visibility_criterion_ok"])

        # P8 far chord
        p8 = [(i, i + 1) for i in range(7)]
        w8 = {e: F(1) for e in p8}
        l8 = {v: "0" for v in range(8)}
        far = p8 + [(4, 7)]
        wf = dict(w8); wf[(4, 7)] = F(1)
        self.assertEqual(view(8, far, wf, l8, 0, 2), view(8, p8, w8, l8, 0, 2))
        in_edges = p8 + [(0, 2)]
        wi = dict(w8); wi[(0, 2)] = F(1)
        self.assertNotEqual(view(8, in_edges, wi, l8, 0, 2), view(8, p8, w8, l8, 0, 2))
        self.assertEqual(und_distance(8, p8, w8, 0, 7), F(7))
        self.assertEqual(und_distance(8, far, wf, 0, 7), F(5))
        self.assertEqual(und_diam(8, p8, w8), F(7))
        self.assertEqual(und_diam(8, far, wf), F(6))
        self.assertEqual(jf(und_distance(8, in_edges, wi, 0, 2)), 1)
        self.assertTrue(self.r["observer"]["P8_far_chord_ok"])

        # radius exactness: C6 strict witness and P6 implication
        c6 = und_edges([(i, (i + 1) % 6) for i in range(6)])
        w6 = {e: F(1) for e in c6}
        hd = hop_ball(6, c6, 0, 5)
        full = und_distance(6, c6, w6, 2, 4)
        ball_dist = induced_dist(6, c6, w6, 0, 2, 2, 4)
        self.assertEqual(full, F(2))
        self.assertEqual(ball_dist, F(4))
        self.assertEqual(self.r["observer"]["radius_exactness"]["C6_strict_witness"],
                         {"R": 2, "x": 2, "y": 4, "full": 2, "ball": 4})
        hd_p6 = hop_ball(6, p6, 0, 5)
        for R in range(6):
            for x in range(6):
                for y in range(6):
                    if x == y:
                        continue
                    dfull = und_distance(6, p6, w, x, y)
                    if R >= hd_p6.get(x, 99) + int(dfull):
                        self.assertEqual(induced_dist(6, p6, w, 0, R, x, y), dfull)

        # internal order view
        chain3 = clos(3, [(0, 1), (1, 2)])
        chain3iso = clos(4, [(0, 1), (1, 2)])
        self.assertEqual(len(lin_ext(3, chain3)), 1)
        self.assertEqual(len(lin_ext(4, chain3iso)), 4)
        self.assertEqual(odim(3, chain3), 1)
        self.assertTrue(realizes([(3, 0, 1, 2), (0, 1, 2, 3)], 4, chain3iso))
        self.assertFalse(realizes([lin_ext(4, chain3iso)[0]], 4, chain3iso))
        self.assertTrue(self.r["observer"]["order_internal_witness_ok"])

    # -- Part 6 -------------------------------------------------------------
    def test_order_dimension_and_metric_response(self):
        # full labeled posets on 4
        pairs = [(i, j) for i in range(4) for j in range(4) if i != j]
        count = 0
        hist = {}
        for mask in range(1 << len(pairs)):
            rel = {pairs[b] for b in range(len(pairs)) if mask & (1 << b)}
            R = clos(4, rel)
            if R != rel or any((i, i) in R for i in range(4)):
                continue
            if any((b, a) in R for (a, b) in R):
                continue
            count += 1
            d = odim(4, R)
            hist[str(d)] = hist.get(str(d), 0) + 1
            self.assertLessEqual(d, width(4, R))
            for x in range(4):
                keep = [v for v in range(4) if v != x]
                idx = {v: i for i, v in enumerate(keep)}
                sub = {(idx[a], idx[b]) for a, b in R if a != x and b != x}
                ds = odim(3, sub)
                self.assertLessEqual(ds, d)
                self.assertLessEqual(d, 1 + ds)
        self.assertEqual(count, 219)
        self.assertEqual(hist, {"1": 24, "2": 195})
        self.assertEqual(self.r["order_metric_response"]["labeled_posets_on_4"], 219)
        self.assertEqual(self.r["order_metric_response"]["labeled_dim_hist"], hist)
        self.assertTrue(self.r["order_metric_response"]["labeled_width_bound_ok"])
        self.assertTrue(self.r["order_metric_response"]["labeled_event_lipschitz_ok"])

        # S3 / C3
        S3 = clos(6, [(i, 3 + j) for i in range(3) for j in range(3) if i != j])
        C3 = clos(6, [(i, 3 + j) for i in range(3) for j in range(3)])
        eS, eC = lin_ext(6, S3), lin_ext(6, C3)
        self.assertEqual((len(eS), len(eC)), (48, 36))
        self.assertTrue(all(not realizes(comb, 6, S3) for comb in itertools.combinations(eS, 2)))
        L3 = []
        for i in range(3):
            L3.append(tuple([j for j in range(3) if j != i] + [3 + i, i]
                            + [3 + j for j in range(3) if j != i]))
        self.assertTrue(realizes(L3, 6, S3))
        self.assertTrue(realizes([(0, 1, 2, 3, 4, 5), (2, 1, 0, 5, 4, 3)], 6, C3))
        self.assertTrue(self.r["order_metric_response"]["order_dim_nonsequence_ok"])

        # signs
        step = [(0, 1), (1, 2)]
        plus = [(0, 1), (1, 2), (0, 2)]
        wb = {e: F(1) for e in step}
        wp = {e: F(1) for e in plus}
        self.assertEqual(dcost(4, step, wb, 0, 2), F(2))
        self.assertEqual(dcost(4, plus, wp, 0, 2), F(1))
        self.assertEqual(max(len(p) - 1 for p in paths(4, step, 0, 2)), 2)
        self.assertEqual(max(len(p) - 1 for p in paths(4, plus, 0, 2)), 2)
        self.assertTrue(self.r["order_metric_response"]["sign_redundant_ok"])
        self.assertTrue(self.r["order_metric_response"]["sign_chain_event_ok"])

        # metric proxies
        p4 = [(i, i + 1) for i in range(3)]
        k4 = [(i, j) for i in range(4) for j in range(i + 1, 4)]
        self.assertEqual((und_diam(4, und_edges(p4), {e: F(1) for e in und_edges(p4)}),
                          und_diam(4, und_edges(k4), {e: F(1) for e in und_edges(k4)})),
                         (F(3), F(1)))
        self.assertEqual((half_cover(4, p4), half_cover(4, k4)), (3, 4))
        k6 = und_edges([(i, j) for i in range(6) for j in range(i + 1, 6)])
        star6 = und_edges([(0, i) for i in range(1, 6)])
        w6 = {e: F(1) for e in k6}
        ws = {e: F(1) for e in star6}
        self.assertEqual(und_diam(6, k6, w6), F(1))
        self.assertEqual(und_diam(6, star6, ws), F(2))
        self.assertEqual((half_cover(6, k6), half_cover(6, star6)), (6, 6))
        self.assertEqual(und_distance(6, k6, w6, 0, 1, removed={2}), F(1))
        self.assertIsNone(und_distance(6, star6, ws, 1, 2, removed={0}))
        self.assertTrue(self.r["order_metric_response"]["matched_pair_ok"])
        self.assertTrue(self.r["order_metric_response"]["edge_add_metric_ok"])
        self.assertTrue(self.r["order_metric_response"]["matched_P6_C6_ok"])

    # -- Part 7 -------------------------------------------------------------
    def test_axiom_witnesses(self):
        # subdivision: n=6,11,16; d=5,10,15; global link coupling response 5k
        for k, nn in [(1, 6), (2, 11), (3, 16)]:
            edges = []
            next_v = 6
            for i in range(5):
                prev = i
                for _ in range(k - 1):
                    edges.append((prev, next_v))
                    prev = next_v
                    next_v += 1
                edges.append((prev, i + 1))
            self.assertEqual(next_v, nn)
            w = {e: F(1) for e in edges}
            self.assertEqual(dcost(nn, edges, w, 0, 5), F(5 * k))
            w2 = {e: F(2) for e in edges}
            self.assertEqual(dcost(nn, edges, w2, 0, 5) - dcost(nn, edges, w, 0, 5), F(5 * k))
        self.assertTrue(self.r["axiom_witnesses"]["subdivision_ok"])

        # coupling maps: availability vs cost
        self.assertEqual(dcost(2, [(0, 1)], {(0, 1): F(2)}, 0, 1), F(2))
        self.assertEqual(dcost(2, [(0, 1)], {(0, 1): F(1)}, 0, 1), F(1))
        self.assertTrue(self.r["axiom_witnesses"]["coupling_maps_ok"])

        # repair state vs history
        self.assertEqual(len(clos(1, [])), 0)
        self.assertEqual(len(clos(3, [(0, 1), (1, 2)])), 3)
        self.assertTrue(self.r["axiom_witnesses"]["repair_ok"])
        self.assertEqual(self.r["axiom_witnesses"]["repair"]["history_height"], [1, 3])

        # dynamics
        self.assertEqual(self.r["axiom_witnesses"]["dynamics"],
                         {"snapshot_d_both": 2, "decay_next_d": 1, "persist_next_d": 2})
        self.assertTrue(self.r["axiom_witnesses"]["dynamics_ok"])
        self.assertTrue(self.r["axiom_witnesses"]["A7_same_profile_same_response_matrix"])

    # -- hygiene ------------------------------------------------------------
    def test_manifest_determinism_hygiene(self):
        self.assertTrue(self.r["all_checks_pass"])
        self.assertEqual(len(self.r["checks"]), 7)
        self.assertTrue(all(self.r["checks"].values()))
        src = PRODUCER.read_text(encoding="utf-8")
        for banned in ("import random", "import time", "import datetime",
                       "from random", "from time", "from datetime"):
            self.assertNotIn(banned, src)
        before = RESULTS.read_bytes()
        hs = []
        for seed in ("1", "2"):
            env = dict(os.environ)
            env["PYTHONHASHSEED"] = seed
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            proc = subprocess.run([sys.executable, str(PRODUCER)], cwd=str(HERE),
                                  env=env, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            hs.append(hashlib.sha256(RESULTS.read_bytes()).hexdigest())
        self.assertEqual(hs[0], hs[1])
        self.assertEqual(hashlib.sha256(before).hexdigest(), hs[0])


if __name__ == "__main__":
    unittest.main()
