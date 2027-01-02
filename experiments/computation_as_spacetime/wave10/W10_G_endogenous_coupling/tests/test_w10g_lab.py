#!/usr/bin/env python3
"""Independent checks for the W10-G endogenous coupling finite lab.

Does not import the producer. Rebuilds carriers, paths, views, dynamics and
exact rational arithmetic from scratch, then compares against results.json.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
RESULTS = HERE / "results.json"
PRODUCER = HERE / "w10g_lab.py"
F = Fraction


def load():
    return json.loads(RESULTS.read_text(encoding="utf-8"))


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

    dfs(s, [s], {s})
    return sorted(out)


def pe(p):
    return [(p[i], p[i + 1]) for i in range(len(p) - 1)]


def route(n, edges, c0, a, s, t):
    best, bc = None, None
    for p in paths(n, edges, s, t):
        c = sum(F(c0[e]) + F(a.get(e, 0)) for e in pe(p))
        if bc is None or c < bc:
            best, bc = p, c
    return best, bc


def step(n, edges, c0, a, s, t, eta, delta):
    p, _ = route(n, edges, c0, a, s, t)
    used = set(pe(p)) if p else set()
    return {e: (1 - delta) * F(a.get(e, 0)) + (eta if e in used else 0) for e in edges}


def vec(edges, a):
    return tuple(F(a.get(e, 0)) for e in edges)


class TestW10G(unittest.TestCase):
    def test_determinism_and_checks(self):
        env1 = dict(os.environ, PYTHONHASHSEED="1", PYTHONDONTWRITEBYTECODE="1")
        env2 = dict(os.environ, PYTHONHASHSEED="2", PYTHONDONTWRITEBYTECODE="1")
        r1 = subprocess.run([sys.executable, str(PRODUCER)], capture_output=True, env=env1, check=True)
        b1 = RESULTS.read_bytes()
        r2 = subprocess.run([sys.executable, str(PRODUCER)], capture_output=True, env=env2, check=True)
        b2 = RESULTS.read_bytes()
        self.assertEqual(b1, b2)
        data = json.loads(b1)
        self.assertTrue(data["all_checks_pass"])
        self.assertEqual(data["checks_passed"], data["checks_total"])
        src = PRODUCER.read_text(encoding="utf-8")
        for bad in ("import random", "import time", "import datetime", "from random", "from time"):
            self.assertNotIn(bad, src)

    def test_two_route_diamond_fixed_and_period2(self):
        n = 4
        edges = [(0, 1), (1, 3), (0, 2), (2, 3)]
        eta = F(1)
        # delta=1: fixed point iff gap >= 2; exact 2-cycle for gap<2.
        for g in (F(0), F(1), F(3, 2), F(2), F(3)):
            c0 = {(0, 1): F(1), (1, 3): F(1),
                  (0, 2): F(1) + g / 2, (2, 3): F(1) + g / 2}
            # candidate states: route A loaded or route B loaded
            cands = []
            for p in paths(n, edges, 0, 3):
                a = {e: F(0) for e in edges}
                for e in pe(p):
                    a[e] = eta
                psel, _ = route(n, edges, c0, a, 0, 3)
                if psel == p:
                    cands.append(p)
            if g >= 2:
                self.assertEqual(cands, [(0, 1, 3)])
            else:
                self.assertEqual(cands, [])
            if g < 2:
                hi, lo = (eta + eta) / 2, (eta - eta) / 2  # delta=1: hi=1, lo=0
                a1 = {(0, 1): hi, (1, 3): hi, (0, 2): lo, (2, 3): lo}
                a2 = {(0, 1): lo, (1, 3): lo, (0, 2): hi, (2, 3): hi}
                n1 = step(n, edges, c0, a1, 0, 3, eta, F(1))
                n2 = step(n, edges, c0, a2, 0, 3, eta, F(1))
                p1 = route(n, edges, c0, a1, 0, 3)[0]
                p2 = route(n, edges, c0, a2, 0, 3)[0]
                self.assertEqual(p1, (0, 2, 3))
                self.assertEqual(p2, (0, 1, 3))
                self.assertEqual(vec(edges, n1), vec(edges, a2))
                self.assertEqual(vec(edges, n2), vec(edges, a1))
        # delta=1/2: exact period-2 orbit at gap 0 (per-edge values 4/3,2/3).
        delta = F(1, 2)
        c0 = {e: F(1) for e in edges}
        a1 = {(0, 1): F(4, 3), (1, 3): F(4, 3), (0, 2): F(2, 3), (2, 3): F(2, 3)}
        a2 = {(0, 1): F(2, 3), (1, 3): F(2, 3), (0, 2): F(4, 3), (2, 3): F(4, 3)}
        n1 = step(n, edges, c0, a1, 0, 3, eta, delta)
        n2 = step(n, edges, c0, a2, 0, 3, eta, delta)
        p1 = route(n, edges, c0, a1, 0, 3)[0]
        p2 = route(n, edges, c0, a2, 0, 3)[0]
        self.assertEqual(p1, (0, 2, 3))
        self.assertEqual(p2, (0, 1, 3))
        self.assertEqual(vec(edges, n1), vec(edges, a2))
        self.assertEqual(vec(edges, n2), vec(edges, a1))

    def test_fixed_point_classification_against_json(self):
        data = load()
        car = {c["name"]: c for c in data["groups"]["fixed_point_classification"]["carriers"]}
        self.assertEqual(car["diamond_gap3"]["num_fixed"], 1)
        self.assertEqual(car["diamond_gap3"]["fixed_points"][0]["path"], [0, 1, 3])
        self.assertEqual(car["diamond_symmetric"]["num_fixed"], 0)
        self.assertEqual(car["graded_plus_direct"]["num_fixed"], 0)
        self.assertEqual(car["c4_bidirected"]["num_fixed"], 0)
        # Rebuild diamond_gap3 and verify the fixed point directly.
        edges = [(0, 1), (1, 3), (0, 2), (2, 3)]
        c0 = {(0, 1): F(1), (1, 3): F(1), (0, 2): F(5, 2), (2, 3): F(5, 2)}
        a = {e: F(0) for e in edges}
        a[(0, 1)] = a[(1, 3)] = F(1)
        nv = step(4, edges, c0, a, 0, 3, F(1), F(1))
        self.assertEqual(vec(edges, nv), vec(edges, a))
        self.assertEqual(route(4, edges, c0, a, 0, 3)[0], (0, 1, 3))

    def test_gradient_route_invariance_and_closed_form(self):
        edges = [(0, 1), (1, 3), (0, 2), (2, 3)]
        c0 = {e: F(1) for e in edges}
        phi1 = {(0, 1): F(1), (1, 3): F(0), (0, 2): F(0), (2, 3): F(1)}
        phi2 = {(0, 1): F(0), (1, 3): F(1), (0, 2): F(1), (2, 3): F(0)}
        for a1 in (F(0), F(1, 4), F(1, 2), F(3, 4)):
            for a2 in (F(0), F(1, 4), F(1, 2), F(3, 4)):
                a = {e: a1 * phi1[e] + a2 * phi2[e] for e in edges}
                self.assertEqual(route(4, edges, c0, a, 0, 3)[0], (0, 1, 3))
                ca = sum(c0[e] + a[e] for e in pe((0, 1, 3)))
                cb = sum(c0[e] + a[e] for e in pe((0, 2, 3)))
                self.assertEqual(ca, cb)
                self.assertEqual(ca, 2 + a1 + a2)
        # Endogenous scalar recurrence with u=(1,0), delta=1/2 -> a1(t)=2(1-2^-t).
        al = [F(0), F(0)]
        for t in range(8):
            self.assertEqual(al[0], 2 * (1 - F(1, 2) ** t))
            self.assertEqual(al[1], 0)
            al = [F(1, 2) * al[0] + 1, F(1, 2) * al[1]]

    def test_aggregate_invariant_and_non_graded_failure(self):
        edges = [(0, 1), (1, 3), (0, 2), (2, 3)]
        c0 = {e: F(1) for e in edges}
        for delta in (F(1), F(3, 4), F(1, 2)):
            for a0v in (F(0), F(1, 2), F(2)):
                a = {e: a0v for e in edges}
                A0 = 4 * a0v
                for t in range(7):
                    A = sum(vec(edges, a))
                    pred = (1 - delta) ** t * A0 + ((2 * F(1)) / delta) * (1 - (1 - delta) ** t)
                    self.assertEqual(A, pred)
                    a = step(4, edges, c0, a, 0, 3, F(1), delta)
        # Non-graded: 0->2 direct (1 link) and 0->1->2 (2 links), delta=1.
        edges_ng = [(0, 1), (1, 2), (0, 2)]
        c0_ng = {e: F(1) for e in edges_ng}
        a = {e: F(0) for e in edges_ng}
        totals = []
        for _ in range(4):
            totals.append(sum(vec(edges_ng, a)))
            a = step(3, edges_ng, c0_ng, a, 0, 2, F(1), F(1))
        self.assertEqual(totals, [0, 1, 2, 1])
        self.assertGreater(len(set(totals[t + 1] - totals[t] for t in range(3))), 1)

    def test_availability_collapse_and_persistence(self):
        n, edges = 3, [(0, 1), (1, 2)]
        c0 = {e: F(1) for e in edges}
        eta, delta = F(1), F(1, 2)

        def run(a0, theta):
            a = dict(a0)
            tr = []
            for _ in range(10):
                active = [e for e in edges if a[e] >= theta]
                p, _ = route(n, active, c0, a, 0, 2)
                used = set(pe(p)) if p else set()
                tr.append((tuple(a[e] for e in edges), None if p is None else p))
                a = {e: (1 - delta) * a[e] + (eta if e in used else 0) for e in edges}
            return tr

        # theta > cap=2: active start collapses at t=2 and then decays.
        tr = run({e: F(3) for e in edges}, F(5, 2))
        self.assertEqual(tr[0], ((3, 3), (0, 1, 2)))
        self.assertEqual(tr[1], ((F(5, 2), F(5, 2)), (0, 1, 2)))
        self.assertEqual(tr[2], ((F(9, 4), F(9, 4)), None))
        self.assertEqual(tr[3], ((F(9, 8), F(9, 8)), None))
        self.assertEqual(tr[4], ((F(9, 16), F(9, 16)), None))
        # theta <= cap: active start stays active and follows 2 + 2^-t.
        tr2 = run({e: F(3) for e in edges}, F(1))
        for t in range(10):
            self.assertEqual(tr2[t][1], (0, 1, 2))
            self.assertEqual(tr2[t][0][0], 2 + F(1, 2) ** t)
        # zero state absorbing
        tr0 = run({e: F(0) for e in edges}, F(1))
        self.assertTrue(all(r[1] is None and r[0] == (0, 0) for r in tr0))

    def test_observer_witnesses_independent(self):
        # Demand witness on P3, root 2, R=2.
        edges = [(0, 1), (1, 2)]
        c0 = {e: F(1) for e in edges}
        a0 = {e: F(0) for e in edges}
        self.assertEqual(route(3, edges, c0, a0, 0, 2)[0], (0, 1, 2))
        self.assertEqual(route(3, edges, c0, a0, 0, 1)[0], (0, 1))
        a_a = step(3, edges, c0, a0, 0, 2, F(1), F(1))
        a_b = step(3, edges, c0, a0, 0, 1, F(1), F(1))
        self.assertEqual((a_a[(0, 1)], a_a[(1, 2)]), (1, 1))
        self.assertEqual((a_b[(0, 1)], a_b[(1, 2)]), (1, 0))
        # Outside-cone topology witness: radius-1 view at 0 unchanged.
        base = [(0, 1), (1, 2), (2, 5), (0, 3), (3, 4), (4, 5)]
        wb = {(0, 1): F(1), (1, 2): F(1), (2, 5): F(2),
              (0, 3): F(1), (3, 4): F(1), (4, 5): F(3)}
        aug = base + [(3, 2)]
        wa = dict(wb)
        wa[(3, 2)] = F(1, 2)
        zero = {e: F(0) for e in base}
        self.assertEqual(route(6, base, wb, zero, 0, 5)[0], (0, 1, 2, 5))
        self.assertEqual(route(6, aug, wa, zero, 0, 5)[0], (0, 3, 2, 5))
        ab = step(6, base, wb, zero, 0, 5, F(1), F(1))
        aa = step(6, aug, wa, zero, 0, 5, F(1), F(1))
        self.assertEqual((ab[(0, 1)], ab[(0, 3)]), (1, 0))
        self.assertEqual((aa[(0, 1)], aa[(0, 3)]), (0, 1))
        # B_1(0) under undirected hop distance is {0,1,3} in both carriers.
        def ball1(edges_):
            adj = {}
            for u, v in edges_:
                adj.setdefault(u, set()).add(v)
                adj.setdefault(v, set()).add(u)
            return sorted({0} | adj.get(0, set()))
        self.assertEqual(ball1(base), [0, 1, 3])
        self.assertEqual(ball1(aug), [0, 1, 3])

    def test_geometry_modes(self):
        data = load()
        gm = data["groups"]["geometry_modes"]
        self.assertTrue(gm["fixed_carrier"]["check_ok"])
        self.assertEqual(gm["fixed_carrier"]["path_cost_before"], 2)
        self.assertEqual(gm["fixed_carrier"]["path_cost_after"], 4)
        self.assertTrue(gm["adapting_carrier"]["check_ok"])
        self.assertIsNone(gm["adapting_carrier"]["route_t2"])
        self.assertTrue(gm["inferred_geometry"]["t0_view_equal_future_local_differs"])


if __name__ == "__main__":
    unittest.main()
