#!/usr/bin/env python3
"""Independent checker for W7-B finite lab.

Does not import the producer. Rebuilds the small objects from definitions and
compares the independently computed facts with results.json.
"""

from __future__ import annotations

import itertools
import json
import math
import unittest
from collections import deque
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[1] / "results.json"


# ---------- independent graph helpers ----------

def make_graph(n, edges):
    a = [set() for _ in range(n)]
    for u, v in edges:
        if u != v:
            a[u].add(v)
            a[v].add(u)
    return [tuple(sorted(x)) for x in a]


def edge_list(adj):
    es = []
    for u, nbrs in enumerate(adj):
        for v in nbrs:
            if u < v:
                es.append((u, v))
    return es


def bfs(adj, s):
    d = [-1] * len(adj)
    d[s] = 0
    q = deque([s])
    while q:
        v = q.popleft()
        for u in adj[v]:
            if d[u] == -1:
                d[u] = d[v] + 1
                q.append(u)
    return d


def diam(adj):
    return max(max(bfs(adj, s)) for s in range(len(adj)))


def girth(adj):
    n = len(adj)
    best = None
    for u, v in edge_list(adj):
        d = [-1] * n
        d[u] = 0
        q = deque([u])
        while q:
            x = q.popleft()
            for y in adj[x]:
                if (x == u and y == v) or (x == v and y == u):
                    continue
                if d[y] == -1:
                    d[y] = d[x] + 1
                    q.append(y)
        if d[v] >= 0:
            cand = d[v] + 1
            best = cand if best is None else min(best, cand)
    return best


def beta1(adj):
    return len(edge_list(adj)) - len(adj) + 1


def is_bip(adj):
    col = [-1] * len(adj)
    for s in range(len(adj)):
        if col[s] != -1:
            continue
        col[s] = 0
        q = deque([s])
        while q:
            v = q.popleft()
            for u in adj[v]:
                if col[u] == -1:
                    col[u] = 1 - col[v]
                    q.append(u)
                elif col[u] == col[v]:
                    return False
    return True


def cycle(n):
    return make_graph(n, [(i, (i + 1) % n) for i in range(n)])


def path(n):
    return make_graph(n, [(i, i + 1) for i in range(n - 1)])


def k4():
    return make_graph(4, [(i, j) for i in range(4) for j in range(i + 1, 4)])


def q3():
    es = []
    for x in range(8):
        for b in range(3):
            y = x ^ (1 << b)
            if x < y:
                es.append((x, y))
    return make_graph(8, es)


def k33():
    return make_graph(6, [(i, j) for i in range(3) for j in range(3, 6)])


def prism():
    return make_graph(6, [(0, 1), (1, 2), (2, 0), (3, 4), (4, 5), (5, 3),
                          (0, 3), (1, 4), (2, 5)])


def mobius8():
    return make_graph(8, [(i, (i + 1) % 8) for i in range(8)]
                      + [(i, i + 4) for i in range(4)])


def torus4():
    es = set()
    for i in range(4):
        for j in range(4):
            u = 4 * i + j
            for v in (4 * ((i + 1) % 4) + j, 4 * i + (j + 1) % 4):
                if u != v:
                    es.add((min(u, v), max(u, v)))
    return make_graph(16, sorted(es))


def bintree(n):
    es = []
    for i in range(n):
        if 2 * i + 1 < n:
            es.append((i, 2 * i + 1))
        if 2 * i + 2 < n:
            es.append((i, 2 * i + 2))
    return make_graph(n, es)


def view(adj, color, root, depth):
    if depth == 0:
        return (color[root],)
    return (color[root], tuple(sorted(view(adj, color, u, depth - 1) for u in adj[root])))


def is_cover(adjp, adjb, mapping):
    if set(mapping) != set(range(len(adjb))):
        return False
    for v in range(len(adjp)):
        if sorted(mapping[u] for u in adjp[v]) != sorted(adjb[mapping[v]]):
            return False
    return True


# ---------- independent exact doubling ----------

def exact_doubling(dist):
    n = len(dist)
    diam_ = max(max(row) for row in dist)
    balls = {(v, r): 0 for v in range(n) for r in range(diam_ + 1)}
    for v in range(n):
        for r in range(diam_ + 1):
            m = 0
            for u in range(n):
                if dist[v][u] <= r:
                    m |= 1 << u
            balls[(v, r)] = m

    def mincover(target, masks):
        # small exact recursion, independent implementation
        if target == 0:
            return 0
        cand = []
        for m in masks:
            m &= target
            if m and m not in cand:
                cand.append(m)
        cand.sort(key=lambda x: -x.bit_count())
        best = [10 ** 9]

        def rec(rem, used):
            if rem == 0:
                best[0] = min(best[0], used)
                return
            if used + 1 >= best[0]:
                return
            # pick uncovered bit with fewest candidate masks
            bits = [i for i in range(n) if rem & (1 << i)]
            bit = min(bits, key=lambda i: sum(1 for m in cand if m & (1 << i)))
            for m in cand:
                if m & (1 << bit):
                    rec(rem & ~m, used + 1)

        rec(target, 0)
        return best[0]

    lam = 1
    for r in range(1, diam_ + 1):
        half = r // 2
        masks = [balls[(c, half)] for c in range(n)]
        for x in range(n):
            t = balls[(x, r)]
            cov = t.bit_count() if half == 0 else mincover(t, masks)
            lam = max(lam, cov)
    return lam, diam_


# ---------- independent repair helpers ----------

BLANK, INERT, ZERO, ONE = 0, 1, 2, 3


def h_step(adj, state):
    out = []
    for v, s in enumerate(state):
        if s in (ZERO, ONE):
            out.append(s)
        elif s == INERT:
            out.append(INERT)
        else:
            z = sum(1 for u in adj[v] if state[u] == ZERO)
            o = sum(1 for u in adj[v] if state[u] == ONE)
            out.append((ONE if o > z else ZERO) if z + o >= 2 else INERT)
    return tuple(out)


def blowup(base, f):
    n = len(base)
    k = f + 2
    adj = [set() for _ in range(n * k)]
    for b in range(n):
        for i in range(k):
            for j in range(i + 1, k):
                adj[b * k + i].add(b * k + j)
                adj[b * k + j].add(b * k + i)
    port = [0] * n
    for u, v in edge_list(base):
        pu = u * k + port[u]
        port[u] += 1
        pv = v * k + port[v]
        port[v] += 1
        w1 = len(adj)
        adj.append(set())
        w2 = len(adj)
        adj.append(set())
        for a, b in ((pu, w1), (w1, w2), (w2, pv)):
            adj[a].add(b)
            adj[b].add(a)
    return [tuple(sorted(x)) for x in adj]


def pristine(adj, nblocks, f, bits):
    k = f + 2
    st = [INERT] * len(adj)
    for b in range(nblocks):
        val = ONE if bits[b] else ZERO
        for i in range(k):
            st[b * k + i] = val
    return tuple(st)


class TestW7B(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with RESULTS.open(encoding="utf-8") as fh:
            cls.r = json.load(fh)

    def test_checks_all_passed(self):
        c = self.r["checks"]
        self.assertTrue(c["all_passed"])
        self.assertEqual(c["total"], c["passed"])

    def test_fiber_decomposition_toy(self):
        # independent enumeration of 2^5-1 nonempty behaviors
        recs = [("r0", "a", 0), ("r1", "a", 0), ("r2", "b", 1),
                ("r3", "b", 1), ("r4", "b", 0)]
        ids = [x[0] for x in recs]
        obs = {x[0]: x[1] for x in recs}
        gv = {x[0]: x[2] for x in recs}
        fibers = {}
        for i in ids:
            fibers.setdefault(obs[i], set()).add(i)
        n_forced = n_rec = n_obsdef = 0
        for mask in range(1, 1 << len(ids)):
            F = [ids[i] for i in range(len(ids)) if mask & (1 << i)]
            forced = len({gv[x] for x in F}) == 1
            rec = all(not (obs[F[i]] == obs[F[j]] and gv[F[i]] != gv[F[j]])
                      for i in range(len(F)) for j in range(i + 1, len(F)))
            is_obsdef = all(fibers[obs[x]].issubset(set(F)) for x in F)
            self.assertFalse(forced and not rec)
            n_forced += forced
            n_rec += rec
            n_obsdef += is_obsdef
            if is_obsdef and rec:
                by = {}
                for x in F:
                    by.setdefault(obs[x], set()).add(gv[x])
                const_on_profile = all(len(v) == 1 for v in by.values())
                vals = {next(iter(v)) for v in by.values()}
                const_on_profile = const_on_profile and len(vals) <= 1
                self.assertEqual(forced, const_on_profile)
        toy = self.r["fiber_decomposition_toy"]
        self.assertEqual(toy["n_nonempty_behaviors"], 31)
        self.assertEqual(toy["n_forced"], n_forced)
        self.assertEqual(toy["n_recoverable"], n_rec)
        self.assertEqual(toy["n_obs_defined"], n_obsdef)
        self.assertTrue(toy["recoverable_not_forced_witness"])

    def test_regular_views_and_invariants(self):
        graphs = {
            "C3": cycle(3), "C6": cycle(6), "K4": k4(), "Q3": q3(),
            "K3_3": k33(), "prism": prism(), "Mobius8": mobius8(),
        }
        for pair, (a, b) in {
            "C3_C6": ("C3", "C6"),
            "K4_Q3": ("K4", "Q3"),
            "K33_prism": ("K3_3", "prism"),
            "Q3_Mobius8": ("Q3", "Mobius8"),
        }.items():
            ga, gb = graphs[a], graphs[b]
            # same regular degree
            self.assertEqual(len(set(map(len, ga))), 1)
            self.assertEqual(len(ga[0]), len(gb[0]))
            va = [view(ga, [0] * len(ga), v, 3) for v in range(len(ga))]
            vb = [view(gb, [0] * len(gb), v, 3) for v in range(len(gb))]
            self.assertTrue(all(x == va[0] for x in va))
            self.assertEqual(va[0], vb[0])
            stored = self.r["regular_graph_view_nonforcing"]["pairs"][pair]
            self.assertTrue(stored["views_equal_up_to_depth_3"])
            for name, g in ((a, ga), (b, gb)):
                inv = stored["invariants"][name]
                self.assertEqual(inv["N"], len(g))
                self.assertEqual(inv["diameter"], diam(g))
                self.assertEqual(inv["girth"], girth(g))
                self.assertEqual(inv["beta1"], beta1(g))
                self.assertEqual(inv["bipartite"], is_bip(g))

    def test_covering_pairs(self):
        cases = {
            "C6_to_C3": (cycle(6), cycle(3),
                         [i % 3 for i in range(6)]),
            "Q3_to_K4": (q3(), k4(), [0, 1, 2, 3, 3, 2, 1, 0]),
        }
        for name, (gp, gb, mp) in cases.items():
            self.assertTrue(is_cover(gp, gb, mp))
            st = self.r["cover_transfer"][name]
            self.assertEqual(st["N_base"], len(gb))
            self.assertEqual(st["N_cover"], len(gp))
            self.assertEqual(st["covering_degree"], len(gp) // len(gb))
            self.assertEqual(st["beta1_base"], beta1(gb))
            self.assertEqual(st["beta1_cover"], beta1(gp))
            self.assertEqual(st["beta1_cover"],
                             st["covering_degree"] * (st["beta1_base"] - 1) + 1)
            self.assertEqual(st["diam_base"], diam(gb))
            self.assertEqual(st["diam_cover"], diam(gp))
            self.assertEqual(st["girth_base"], girth(gb))
            self.assertEqual(st["girth_cover"], girth(gp))
            # independent ball volumes for root 0
            db = bfs(gb, mp[0])
            dp = bfs(gp, 0)
            maxr = max(diam(gb), diam(gp))
            bb = [sum(1 for x in db if 0 <= x <= r) for r in range(1, maxr + 1)]
            bp = [sum(1 for x in dp if 0 <= x <= r) for r in range(1, maxr + 1)]
            self.assertEqual(st["ball_sizes_base_radii"], bb)
            self.assertEqual(st["ball_sizes_cover_radii"], bp)
            # views equal under a lifted non-uniform colouring
            cb = [(i * 7 + 1) % 2 for i in range(len(gb))]
            cp = [cb[mp[i]] for i in range(len(gp))]
            for depth in (1, 2, 3):
                vb = [view(gb, cb, v, depth) for v in range(len(gb))]
                vp = [view(gp, cp, v, depth) for v in range(len(gp))]
                self.assertTrue(all(vp[i] == vb[mp[i]] for i in range(len(gp))))

    def test_repair_blowup_f1(self):
        bases = {
            "P4": (path(4), [1, 0, 1, 0]),
            "C4": (cycle(4), [1, 1, 0, 0]),
            "K4": (k4(), [1, 0, 1, 1]),
            "star4": (make_graph(4, [(0, 1), (0, 2), (0, 3)]), [1, 0, 1, 0]),
        }
        stored = self.r["repair_blowup_f1"]["carriers"]
        for name, (base, bits) in bases.items():
            adj = blowup(base, 1)
            self.assertEqual(len(adj), stored[name]["blowup_N"])
            self.assertEqual(len(edge_list(adj)), stored[name]["blowup_E"])
            self.assertEqual(diam(adj), stored[name]["blowup_diameter"])
            # all block properties independently
            k = 3
            for b in range(len(base)):
                block = set(range(b * k, (b + 1) * k))
                for v in block:
                    self.assertEqual(sum(1 for u in adj[v] if u in block), k - 1)
                    self.assertLessEqual(len(adj[v]) - (k - 1), 1)
            for v in range(len(base) * k, len(adj)):
                self.assertLessEqual(sum(1 for u in adj[v] if u < len(base) * k), 1)
            # exhaustive one-step from pristine for all single deletions,
            # plus empty deletion, for every carrier (independent T=1 slice)
            init = pristine(adj, len(base), 1, bits)
            for D in [()] + [(v,) for v in range(len(adj))]:
                att = list(init)
                for v in D:
                    att[v] = BLANK
                for b in range(len(base)):
                    vals = [att[b * k + i] for i in range(k) if att[b * k + i] in (ZERO, ONE)]
                    self.assertGreaterEqual(len(vals), 2)
                    self.assertEqual(len(set(vals)), 1)
                self.assertEqual(h_step(adj, att), init)
            self.assertTrue(stored[name]["adaptive_campaign_T3_ok"])
            self.assertTrue(stored[name]["property_checks"]["all_ok"])

    def test_repair_blowup_f2_closure(self):
        cases = {"P3": (path(3), [1, 0, 1]), "C3": (cycle(3), [1, 0, 0])}
        stored = self.r["repair_blowup_f2_one_step"]["carriers"]
        for name, (base, bits) in cases.items():
            adj = blowup(base, 2)
            init = pristine(adj, len(base), 2, bits)
            dels = [()] + [(v,) for v in range(len(adj))]
            dels += list(itertools.combinations(range(len(adj)), 2))
            bad = 0
            for D in dels:
                att = list(init)
                for v in D:
                    att[v] = BLANK
                if h_step(adj, att) != init:
                    bad += 1
            self.assertEqual(bad, 0)
            self.assertEqual(len(dels), stored[name]["delete_actions_checked"])
            self.assertEqual(stored[name]["bad_transitions"], 0)
            self.assertTrue(stored[name]["one_step_closure_ok"])

    def test_metric_dressing(self):
        adj = path(6)
        dist_path = [bfs(adj, s) for s in range(6)]
        dist_eq = [[0 if i == j else 1 for j in range(6)] for i in range(6)]
        for label, dist in (("path_shortest_path", dist_path),
                            ("equilateral_unit", dist_eq)):
            lam, d = exact_doubling(dist)
            M = max(sum(1 for j in range(6) if dist[i][j] <= 1) for i in range(6))
            st = self.r["metric_dressing_P6"]["metrics"][label]
            self.assertEqual(st["M_unit_ball"], M)
            self.assertEqual(st["lambda_discrete"], lam)
            self.assertEqual(st["diameter"], d)
            for i, nbrs in enumerate(adj):
                for j in nbrs:
                    self.assertLessEqual(dist[i][j], 1)
        self.assertNotEqual(
            self.r["metric_dressing_P6"]["metrics"]["path_shortest_path"]["lambda_discrete"],
            self.r["metric_dressing_P6"]["metrics"]["equilateral_unit"]["lambda_discrete"],
        )

    def test_order_dimension_standard_example(self):
        stored = self.r["order_dimension_standard_example"]
        for n in (2, 3, 4):
            m = 2 * n
            rel = {(i, n + j) for i in range(n) for j in range(n) if i != j}
            # enumerate linear extensions independently
            exts = []
            for p in itertools.permutations(range(m)):
                pos = {x: i for i, x in enumerate(p)}
                if all(pos[u] < pos[v] for u, v in rel):
                    exts.append(p)
            self.assertEqual(stored[f"n{n}"]["num_linear_extensions"], len(exts))
            maxrev = 0
            for p in exts:
                pos = {x: i for i, x in enumerate(p)}
                maxrev = max(maxrev, sum(1 for i in range(n) if pos[n + i] < pos[i]))
            self.assertEqual(maxrev, 1)
            # corrected explicit realizer
            L = []
            for i in range(n):
                order = [j for j in range(n) if j != i]
                order += [n + i, i]
                order += [n + j for j in range(n) if j != i]
                L.append(order)
            for order in L:
                pos = {x: i for i, x in enumerate(order)}
                self.assertTrue(all(pos[u] < pos[v] for u, v in rel))
            inter = set()
            for u in range(m):
                for v in range(m):
                    if u != v and all(o.index(u) < o.index(v) for o in L):
                        inter.add((u, v))
            self.assertEqual(inter, rel)
            # the naive "b_i first, then all a's" is NOT a linear extension
            naive = [n + 0] + [j for j in range(n)] + [n + j for j in range(1, n)]
            pos = {x: i for i, x in enumerate(naive)}
            self.assertFalse(all(pos[u] < pos[v] for u, v in rel))
            # coordinator: all a_i < b_j, dim 2
            relc = {(i, n + j) for i in range(n) for j in range(n)}
            o1 = list(range(m))
            o2 = list(range(n - 1, -1, -1)) + list(range(m - 1, n - 1, -1))
            inter_c = set()
            for u in range(m):
                for v in range(m):
                    if u != v and o1.index(u) < o1.index(v) and o2.index(u) < o2.index(v):
                        inter_c.add((u, v))
            self.assertEqual(inter_c, relc)
            self.assertTrue(stored[f"n{n}"]["explicit_corrected_realizer_valid"])
            self.assertTrue(stored[f"n{n}"]["coordinator_two_order_intersection_is_complete_height2"])

    def test_ball_doubling_inequalities(self):
        graphs = {
            "C6": cycle(6), "K4": k4(), "Q3": q3(), "torus4x4": torus4(),
            "bintree15": bintree(15), "C16": cycle(16),
        }
        table = self.r["ball_doubling_table"]
        for name, adj in graphs.items():
            dist = [bfs(adj, s) for s in range(len(adj))]
            lam, d = exact_doubling(dist)
            M = max(sum(1 for j in range(len(adj)) if dist[i][j] <= 1)
                    for i in range(len(adj)))
            st = table[name]
            self.assertEqual(st["lambda_discrete"], lam)
            self.assertEqual(st["diameter"], d)
            self.assertEqual(st["M_unit_ball"], M)
            self.assertEqual(st["N"], len(adj))
            for x in range(len(adj)):
                for R in range(1, d + 1):
                    bsz = sum(1 for y in range(len(adj)) if dist[x][y] <= R)
                    self.assertLessEqual(bsz, M * lam ** ((R - 1).bit_length()))
                    self.assertLessEqual(bsz, (max(map(len, adj)) + 1) ** R)
            self.assertTrue(st["ball_inequality_ok"])
            self.assertTrue(st["cone_inequality_ok"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
