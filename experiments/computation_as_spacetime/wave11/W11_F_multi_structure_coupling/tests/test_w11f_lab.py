#!/usr/bin/env python3
"""Independent checks for the W11-F multi-structure local carrier lab.

Does not import the producer. Rebuilds the local token dynamics, structure
types, views and exact rational arithmetic from scratch, then compares against
results.json and the statements in the W11-F note.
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
PRODUCER = HERE / "w11f_lab.py"
F = Fraction


def load():
    return json.loads(RESULTS.read_text(encoding="utf-8"))


# ---- independent model implementation -------------------------------------

def effective(e, c0, types, a, b, lamL, lamF, floor):
    val = F(c0[e])
    if "L" in types.get(e, ()):
        val += F(lamL) * a.get(e, 0)
    if "F" in types.get(e, ()):
        val -= F(lamF) * b.get(e, 0)
    return max(F(floor), val)


def available(e, types, w, gate_limit):
    if "G" in types.get(e, ()):
        return w.get(e, 0) < gate_limit[e]
    return True


def choose(arcs, pos, c0, types, a, b, w, lamL, lamF, floor, gate_limit,
           removed=()):
    cand = []
    for e in sorted(arcs):
        if e[0] != pos or e in removed:
            continue
        if available(e, types, w, gate_limit):
            cand.append((effective(e, c0, types, a, b, lamL, lamF, floor), e))
    if not cand:
        return None
    best_val = min(v for v, _ in cand)
    return min(e for v, e in cand if v == best_val)


def run(arcs, start_pos, c0, types, lamL=F(1), lamF=F(1), floor=F(1, 2),
        capL=10, capF=10, gate_limit=None, init_a=None, init_b=None,
        init_w=None, steps=30):
    """Independent local simulation. Returns (trace, final_state, halted)."""
    gate_limit = gate_limit or {}
    a = {e: int((init_a or {}).get(e, 0)) for e in arcs}
    b = {e: int((init_b or {}).get(e, 0)) for e in arcs}
    w = {e: int((init_w or {}).get(e, 0)) for e in arcs}
    pos = start_pos
    trace = []
    for _ in range(steps):
        sel = choose(arcs, pos, c0, types, a, b, w, lamL, lamF, floor, gate_limit)
        rec = {"pos": pos, "selected": sel}
        if sel is None:
            trace.append(rec)
            return trace, {"pos": pos, "a": a, "b": b, "w": w}, True
        if "L" in types.get(sel, ()):
            a[sel] = min(capL, a[sel] + 1)
        if "F" in types.get(sel, ()):
            b[sel] = min(capF, b[sel] + 1)
        if "G" in types.get(sel, ()):
            w[sel] = min(gate_limit[sel], w[sel] + 1)
        pos = sel[1]
        trace.append(rec)
    return trace, {"pos": pos, "a": a, "b": b, "w": w}, False


def path_cost_list(arcs, weights, s, t):
    adj = {}
    for u, v in arcs:
        adj.setdefault(u, []).append(v)
    out = []

    def dfs(u, path, seen, cost):
        if u == t:
            out.append((tuple(path), cost))
            return
        for v in sorted(adj.get(u, ())):
            if v not in seen:
                dfs(v, path + [v], seen | {v}, cost + F(weights[(u, v)]))

    dfs(s, [s], {s}, F(0))
    return sorted(out)


def ball_view(arcs, st, c0, types, lamL, lamF, floor, gate_limit, root, R):
    nbr = {}
    for u, v in arcs:
        nbr.setdefault(u, set()).add(v)
        nbr.setdefault(v, set()).add(u)
    dist = {root: 0}
    frontier = [root]
    for _ in range(R):
        nxt = []
        for u in frontier:
            for v in sorted(nbr.get(u, ())):
                if v not in dist:
                    dist[v] = dist[u] + 1
                    nxt.append(v)
        frontier = nxt
    ball = set(dist)
    ind = []
    for e in sorted(arcs):
        if e[0] in ball and e[1] in ball:
            av = available(e, types, st["w"], gate_limit)
            ind.append((e, st["a"].get(e, 0), st["b"].get(e, 0), st["w"].get(e, 0),
                        av, effective(e, c0, types, st["a"], st["b"], lamL, lamF, floor)))
    return (tuple(sorted(ball)), tuple(sorted(dist.items())), tuple(ind),
            st["pos"] if st["pos"] in ball else "outside")


def gradient_ok(arcs, weights):
    """Propagate potentials; return (consistent, phi)."""
    verts = sorted({u for u, _ in arcs} | {v for _, v in arcs})
    adj = {v: [] for v in verts}
    for u, v in arcs:
        adj[u].append((v, F(weights[(u, v)])))
        adj[v].append((u, -F(weights[(u, v)])))
    phi = {}
    for s in verts:
        if s in phi:
            continue
        phi[s] = F(0)
        stack = [s]
        while stack:
            u = stack.pop()
            for v, d in adj[u]:
                want = phi[u] + d
                if v in phi:
                    if phi[v] != want:
                        return False, None
                else:
                    phi[v] = want
                    stack.append(v)
    return True, phi


HUB = ((0, 1), (0, 2), (1, 0), (2, 0))
TRAP = ((0, 1), (0, 2), (1, 0), (2, 3))
E1, E2, R1, R2 = (0, 1), (0, 2), (1, 0), (2, 0)
E01, E10, E02, E23 = (0, 1), (1, 0), (0, 2), (2, 3)


class TestW11F(unittest.TestCase):
    def test_determinism_and_top_level(self):
        env1 = dict(os.environ, PYTHONHASHSEED="1", PYTHONDONTWRITEBYTECODE="1")
        env2 = dict(os.environ, PYTHONHASHSEED="2", PYTHONDONTWRITEBYTECODE="1")
        subprocess.run([sys.executable, str(PRODUCER)], capture_output=True, env=env1, check=True)
        b1 = RESULTS.read_bytes()
        subprocess.run([sys.executable, str(PRODUCER)], capture_output=True, env=env2, check=True)
        b2 = RESULTS.read_bytes()
        self.assertEqual(b1, b2)
        d = json.loads(b1)
        self.assertTrue(d["all_checks_pass"])
        self.assertEqual(d["checks_passed"], d["checks_total"])
        self.assertEqual(d["checks_total"], 5)
        src = PRODUCER.read_text(encoding="utf-8")
        for bad in ("import random", "import time", "import datetime",
                    "from random", "from time", "from datetime"):
            self.assertNotIn(bad, src)

    def test_choice_vertex_heterogeneous_feedback(self):
        c0 = {e: F(1) for e in HUB}
        base = dict(arcs=HUB, c0=c0, lamL=F(1, 2), lamF=F(1, 2), floor=F(1, 2),
                    capL=10, capF=10, gate_limit={E1: 3})
        worlds = {
            "L": dict(base, types={E1: ("L",)}),
            "F": dict(base, types={E1: ("F",)}),
            "G": dict(base, types={E1: ("G",)}),
            "LF_matched": dict(base, types={E1: ("L", "F")}),
            "LF_mismatched": dict(base, types={E1: ("L", "F")}, lamF=F(1, 4)),
        }
        expected = {
            "L": [E1] + [E2] * 7,
            "F": [E1] * 8,
            "G": [E1, E1, E1] + [E2] * 5,
            "LF_matched": [E1] * 8,
            "LF_mismatched": [E1] + [E2] * 7,
        }
        data = load()["groups"]["choice_vertex"]["worlds"]
        for name, kw in worlds.items():
            tr, final, halted = run(start_pos=0, types=kw["types"],
                                    lamL=kw["lamL"], lamF=kw["lamF"],
                                    c0=c0, arcs=HUB, floor=kw["floor"],
                                    gate_limit=kw["gate_limit"], steps=24)
            deps = [r["selected"] for r in tr if r["pos"] == 0 and r["selected"]]
            self.assertEqual(deps[:8], expected[name], name)
            self.assertEqual([tuple(x) for x in data[name]["departures_from_0"]],
                             expected[name])
            self.assertFalse(halted)
            # final local state of e1 agrees with exact semantics
            self.assertEqual(data[name]["final_a_e1"], final["a"][E1])
            self.assertEqual(data[name]["final_b_e1"], final["b"][E1])
            self.assertEqual(data[name]["final_w_e1"], final["w"][E1])
        # explicit final-state distinctions
        self.assertEqual(data["L"]["final_effective_cost_e1"], "3/2")
        self.assertEqual(data["F"]["final_effective_cost_e1"], "1/2")
        self.assertFalse(data["G"]["final_e1_available"])
        self.assertTrue(data["L"]["final_e1_available"])

    def test_local_trap_dynamic_accessibility(self):
        c0 = {E01: F(1), E10: F(1), E02: F(2), E23: F(1)}
        common = dict(arcs=TRAP, c0=c0, lamL=F(2), lamF=F(1), floor=F(1, 2),
                      capL=10, capF=10, gate_limit={E01: 2})
        cases = [
            ("baseline", {}, {}, None, False, [0, 1]),
            ("L_on_e01_lam2", {E01: ("L",)}, {}, None, True, [0, 1, 2, 3]),
            ("G_on_e01_K2", {E01: ("G",)}, {}, None, True, [0, 1, 2, 3]),
            ("F_on_e02_zero_init", {E02: ("F",)}, {}, None, False, [0, 1]),
            ("F_on_e02_init_b2", {E02: ("F",)}, {E02: 2}, None, True, [0, 2, 3]),
        ]
        data = load()["groups"]["local_trap"]["worlds"]
        for name, types, init_b, _, want_halt, want_visited in cases:
            tr, final, halted = run(start_pos=0, types=types, c0=c0, arcs=TRAP,
                                    lamL=F(2), lamF=F(1), floor=F(1, 2),
                                    gate_limit={E01: 2}, init_b=init_b, steps=14)
            visited = sorted({r["pos"] for r in tr if r["selected"] is not None} |
                             ({final["pos"]} if halted else set()))
            self.assertEqual(visited, want_visited, name)
            self.assertEqual(halted, want_halt, name)
            self.assertEqual(data[name]["reached_3"], 3 in want_visited)
            self.assertEqual(data[name]["halted"], want_halt)
        # global shortest path exists while the local rule picks cheap dead-end arc
        gw = {e: F(c0[e]) for e in TRAP}
        gp = path_cost_list(TRAP, gw, 0, 3)
        self.assertEqual(gp, [((0, 2, 3), F(3))])
        self.assertEqual(choose(TRAP, 0, c0, {}, {}, {}, {}, F(2), F(1), F(1, 2), {}),
                         E01)

    def test_trajectory_indistinguishability_and_intervention(self):
        c0 = {E1: F(1), E2: F(2), R1: F(1), R2: F(1)}
        kw = dict(c0=c0, arcs=HUB, lamL=F(1, 2), lamF=F(1, 2), floor=F(1, 2),
                  capL=10, capF=10, gate_limit={E1: 3}, steps=20)
        trL, _, _ = run(start_pos=0, types={E1: ("L",)}, **kw)
        trG, _, _ = run(start_pos=0, types={E1: ("G",)}, **kw)
        depL = [r["selected"] for r in trL if r["pos"] == 0 and r["selected"]]
        depG = [r["selected"] for r in trG if r["pos"] == 0 and r["selected"]]
        exp = [E1, E1, E1, E2, E2, E2, E2, E2]
        self.assertEqual(depL[:8], exp)
        self.assertEqual(depG[:8], exp)
        # matched n=3 intervention
        a = {e: 0 for e in HUB}
        w = {e: 0 for e in HUB}
        b = {e: 0 for e in HUB}
        a[E1] = 3
        w[E1] = 3
        self.assertEqual(choose(HUB, 0, c0, {E1: ("L",)}, a, b, w,
                                F(1, 2), F(1, 2), F(1, 2), {}), E2)
        self.assertEqual(choose(HUB, 0, c0, {E1: ("G",)}, a, b, w,
                                F(1, 2), F(1, 2), F(1, 2), {E1: 3}), E2)
        self.assertEqual(choose(HUB, 0, c0, {E1: ("L",)}, a, b, w,
                                F(1, 2), F(1, 2), F(1, 2), {}, removed=(E2,)), E1)
        self.assertIsNone(choose(HUB, 0, c0, {E1: ("G",)}, a, b, w,
                                 F(1, 2), F(1, 2), F(1, 2), {E1: 3}, removed=(E2,)))
        self.assertEqual(effective(E1, c0, {E1: ("L",)}, a, b, F(1, 2), F(1, 2), F(1, 2)),
                         F(5, 2))

    def test_common_algebra_obstructions(self):
        # (a) G availability vs finite additive costs
        arcs2 = ((0, 1), (1, 0))
        c0 = {(0, 1): F(1), (1, 0): F(1)}
        tr, final, halted = run(start_pos=0, types={(0, 1): ("G",)}, c0=c0,
                                arcs=arcs2, gate_limit={(0, 1): 1}, steps=8)
        self.assertTrue(halted)
        self.assertEqual([r["selected"] for r in tr], [(0, 1), (1, 0), None])
        self.assertEqual(final["pos"], 0)
        for cval in (F(1, 4), F(1, 2), F(1), F(2), F(16), F(100)):
            # finite additive cost on the unique outgoing arc never removes it
            sel = choose(arcs2, 0, {(0, 1): cval, (1, 0): F(1)}, {}, {}, {}, {}, F(1), F(1), F(1, 2), {})
            self.assertEqual(sel, (0, 1))
        # (b) matched activity n=3 at c0(e1)=1, c0(e2)=2
        c0b = {E1: F(1), E2: F(2), R1: F(1), R2: F(1)}
        vals = {}
        for name, types, init in (
            ("L", {E1: ("L",)}, {"a": {E1: 3}}),
            ("F", {E1: ("F",)}, {"b": {E1: 3}}),
            ("G", {E1: ("G",)}, {"w": {E1: 3}}),
        ):
            a = {e: 0 for e in HUB}
            b = {e: 0 for e in HUB}
            w = {e: 0 for e in HUB}
            for k, d in init.items():
                (a if k == "a" else b if k == "b" else w).update(d)
            av = available(E1, types, w, {E1: 3})
            val = effective(E1, c0b, types, a, b, F(1, 2), F(1, 2), F(1, 2)) if av else None
            sel = choose(HUB, 0, c0b, types, a, b, w, F(1, 2), F(1, 2), F(1, 2), {E1: 3})
            vals[name] = (av, val, sel)
        self.assertEqual(vals["L"], (True, F(5, 2), E2))
        self.assertEqual(vals["F"], (True, F(1, 2), E1))
        self.assertEqual(vals["G"], (False, None, E2))
        # (c) gradient baseline diamond, non-gradient after one L activity
        diamond = ((0, 1), (0, 2), (1, 3), (2, 3))
        wbase = {e: F(1) for e in diamond}
        okb, phib = gradient_ok(diamond, wbase)
        self.assertTrue(okb)
        self.assertEqual(phib, {0: F(0), 1: F(1), 2: F(1), 3: F(2)})
        wpert = dict(wbase)
        wpert[(0, 1)] = F(3, 2)
        okp, _ = gradient_ok(diamond, wpert)
        self.assertFalse(okp)
        self.assertEqual(wpert[(0, 1)] + wpert[(1, 3)] - wpert[(0, 2)] - wpert[(2, 3)],
                         F(1, 2))
        # (d) matched L+F cancellation vs mismatch
        for n in range(5):
            a = {e: 0 for e in HUB}
            b = {e: 0 for e in HUB}
            a[E1] = n
            b[E1] = n
            self.assertEqual(effective(E1, {E1: F(1), E2: F(1), R1: F(1), R2: F(1)},
                                       {E1: ("L", "F")}, a, b, F(1, 2), F(1, 2), F(1, 2)),
                             F(1))
            self.assertEqual(effective(E1, {E1: F(1), E2: F(1), R1: F(1), R2: F(1)},
                                       {E1: ("L", "F")}, a, b, F(1, 2), F(1, 4), F(1, 2)),
                             F(1) + F(n, 4))

    def test_fixed_and_adapting_geometry(self):
        # fixed carrier: L changes weighted cost, adjacency untouched
        arcs = ((0, 1), (0, 2))
        c0 = {(0, 1): F(1), (0, 2): F(2)}
        w0 = {(0, 1): F(1), (0, 2): F(2)}
        w1 = {(0, 1): F(3, 2), (0, 2): F(2)}
        self.assertEqual(path_cost_list(arcs, w0, 0, 1)[0][1], F(1))
        self.assertEqual(path_cost_list(arcs, w1, 0, 1)[0][1], F(3, 2))
        self.assertEqual(path_cost_list(arcs, w1, 0, 2), [((0, 2), F(2))])
        # adapting carrier: G gate removes 0->1; active reachability 0->2 lost
        arcs_b = ((0, 1), (1, 2))
        c0b = {(0, 1): F(1), (1, 2): F(1)}
        tr, final, halted = run(start_pos=0, types={(0, 1): ("G",)}, c0=c0b,
                                arcs=arcs_b, gate_limit={(0, 1): 1}, steps=8)
        self.assertTrue(halted)
        self.assertEqual([r["selected"] for r in tr], [(0, 1), (1, 2), None])
        self.assertEqual(sorted({r["pos"] for r in tr if r["selected"]} |
                                {final["pos"]}), [0, 1, 2])
        # after t=0, 0->1 unavailable; active arcs = [(1,2)]; no 0->2 active path
        active_after = [e for e in arcs_b if available(e, {(0, 1): ("G",)},
                                                       {(0, 1): 1}, {(0, 1): 1})]
        self.assertEqual(active_after, [(1, 2)])
        self.assertEqual(path_cost_list(tuple(active_after), c0b, 0, 2), [])

    def test_observer_witness(self):
        arcs = ((3, 0), (3, 2), (0, 1), (2, 1))
        c0 = {(3, 0): F(2), (3, 2): F(1), (0, 1): F(1), (2, 1): F(1)}
        types = {(0, 1): ("L",), (2, 1): ("L",), (3, 2): ("L",)}
        kw = dict(c0=c0, arcs=arcs, types=types, lamL=F(1), lamF=F(1),
                  floor=F(1, 2), gate_limit={}, capL=10, capF=10, steps=6)
        trA, finA, _ = run(start_pos=3, **kw)
        trB, finB, _ = run(start_pos=3, init_a={(3, 2): 2}, **kw)
        self.assertEqual([r["selected"] for r in trA[:2]], [(3, 2), (2, 1)])
        self.assertEqual([r["selected"] for r in trB[:2]], [(3, 0), (0, 1)])
        stA0 = {"pos": 3, "a": {e: 0 for e in arcs}, "b": {e: 0 for e in arcs},
                "w": {e: 0 for e in arcs}}
        stB0 = {"pos": 3, "a": {e: 0 for e in arcs}, "b": {e: 0 for e in arcs},
                "w": {e: 0 for e in arcs}}
        stB0["a"][(3, 2)] = 2
        vA0 = ball_view(arcs, stA0, c0, types, F(1), F(1), F(1, 2), {}, 1, 1)
        vB0 = ball_view(arcs, stB0, c0, types, F(1), F(1), F(1, 2), {}, 1, 1)
        self.assertEqual(vA0, vB0)
        # states after two selected events
        stA2 = {"pos": 1, "a": {e: 0 for e in arcs}, "b": {e: 0 for e in arcs},
                "w": {e: 0 for e in arcs}}
        stA2["a"][(2, 1)] = 1
        stB2 = {"pos": 1, "a": {e: 0 for e in arcs}, "b": {e: 0 for e in arcs},
                "w": {e: 0 for e in arcs}}
        stB2["a"][(0, 1)] = 1
        vA2 = ball_view(arcs, stA2, c0, types, F(1), F(1), F(1, 2), {}, 1, 1)
        vB2 = ball_view(arcs, stB2, c0, types, F(1), F(1), F(1, 2), {}, 1, 1)
        self.assertNotEqual(vA2, vB2)
        # external weighted distances 3->1 differ (2 vs 3)
        wA = {(3, 0): F(2), (3, 2): F(1), (0, 1): F(1), (2, 1): F(1)}
        wB = {(3, 0): F(2), (3, 2): F(3), (0, 1): F(1), (2, 1): F(1)}
        self.assertEqual(min(c for _, c in path_cost_list(arcs, wA, 3, 1)), F(2))
        self.assertEqual(min(c for _, c in path_cost_list(arcs, wB, 3, 1)), F(3))
        # local token view sees outgoing arcs and determines next arc
        vTA = ball_view(arcs, stA0, c0, types, F(1), F(1), F(1, 2), {}, 3, 1)
        vTB = ball_view(arcs, stB0, c0, types, F(1), F(1), F(1, 2), {}, 3, 1)
        self.assertNotEqual(vTA, vTB)
        self.assertEqual(choose(arcs, 3, c0, types, stA0["a"], stA0["b"], stA0["w"],
                                F(1), F(1), F(1, 2), {}), (3, 2))
        self.assertEqual(choose(arcs, 3, c0, types, stB0["a"], stB0["b"], stB0["w"],
                                F(1), F(1), F(1, 2), {}), (3, 0))


if __name__ == "__main__":
    unittest.main()
