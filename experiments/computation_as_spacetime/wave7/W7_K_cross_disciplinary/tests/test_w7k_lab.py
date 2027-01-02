#!/usr/bin/env python3
"""Independent checks for the W7-K cross-disciplinary finite lab.

The tests read results.json and recompute selected facts with independent
implementations (they do not import the producer module).
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import unittest
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
RESULTS = HERE / "results.json"
PRODUCER = HERE / "w7k_lab.py"


def load():
    return json.loads(RESULTS.read_text(encoding="utf-8"))


def adj_from_edges(n, edges):
    adj = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    return adj


def balls(n, adj, radius):
    out = []
    for p in range(n):
        dist = {p: 0}
        frontier = [p]
        for u in frontier:
            if dist[u] == radius:
                continue
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    frontier.append(v)
        out.append(frozenset(dist))
    return out


def min_cover(n, views, req):
    if any(len(v) < req for v in views):
        return None
    for k in range(1, n + 1):
        for S in combinations(range(n), k):
            Ss = set(S)
            if all(len(Ss & v) >= req for v in views):
                return k
    return None


def gadget(m):
    A = list(range(m))
    w1, w2 = m, m + 1
    B = list(range(m + 2, 2 * m + 2))
    n = 2 * m + 2
    edges = []
    for block in (A, B):
        edges.extend(combinations(block, 2))
    edges.extend([(A[0], w1), (w1, w2), (w2, B[0])])
    adj = adj_from_edges(n, edges)
    return n, A, w1, w2, B, adj


def h_rule(self_state, neigh):
    if self_state in ("0", "1"):
        return self_state
    if self_state == "I":
        return "I"
    bits = [s for s in neigh if s in ("0", "1")]
    z, o = bits.count("0"), bits.count("1")
    if z + o >= 2:
        return "1" if o > z else "0"
    return "I"


def frep_rule(self_state, neigh):
    if self_state in ("0", "1"):
        return self_state
    if self_state == "I":
        return "I"
    bits = [s for s in neigh if s in ("0", "1")]
    if not bits:
        return "B"
    z, o = bits.count("0"), bits.count("1")
    return "1" if o > z else "0"


def update(state, v, adj, rule):
    s = list(state)
    s[v] = rule(s[v], [s[u] for u in adj[v]])
    return tuple(s)


def initial(m, xA, xB):
    n, A, w1, w2, B, adj = gadget(m)
    st = ["I"] * n
    for i in A:
        st[i] = xA
    for i in B:
        st[i] = xB
    return tuple(st)


class TestW7KLab(unittest.TestCase):
    def setUp(self):
        self.r = load()

    def test_observer_bounds_independent(self):
        # Path P6, radius 1, f=1: each closed 1-ball needs >=2 selected.
        n = 6
        edges = [(i, i + 1) for i in range(n - 1)]
        adj = adj_from_edges(n, edges)
        views = balls(n, adj, 1)
        self.assertEqual(len(views[0]), 2)
        self.assertEqual(min_cover(n, views, 2), 5)
        rows = {(x["graph"], x["radius"], x["f"]): x
                for x in self.r["observer_bounds"]["rows"]}
        self.assertEqual(rows[("P6", 1, 1)]["all_position_min"], 5)
        self.assertTrue(rows[("P6", 1, 1)]["designated_feasible"])
        self.assertIsNone(rows[("P6", 1, 2)]["all_position_min"])
        # radius 0 never carries f+1 >= 2 bits on one cell
        for (g, rad, f), row in rows.items():
            self.assertEqual(row["global_min"], f + 1)
            if rad == 0:
                self.assertFalse(row["all_position_feasible"])
                self.assertFalse(row["designated_feasible"])
        # C6 radius1 f=1 independent recomputation
        adj_c6 = adj_from_edges(6, [(i, (i + 1) % 6) for i in range(6)])
        self.assertEqual(min_cover(6, balls(6, adj_c6, 1), 2), 4)
        self.assertEqual(rows[("C6", 1, 1)]["all_position_min"], 4)

    def test_h_invariant_and_attack_independent(self):
        # local closure for f=1 on K3 gadget: invariant states with <=1 blank
        m, f = 3, 1
        n, A, w1, w2, B, adj = gadget(m)
        checked = 0
        for valsA in product(("1", "B"), repeat=m):
            for valsB in product(("0", "B"), repeat=m):
                for valsC in product(("I", "B"), repeat=2):
                    st = tuple(valsA) + valsC + tuple(valsB)
                    if st.count("B") > f:
                        continue
                    checked += 1
                    for v in range(n):
                        nxt = update(st, v, adj, h_rule)
                        self.assertLessEqual(nxt.count("B"), f)
                        self.assertTrue(all(nxt[i] in ("1", "B") for i in A))
                        self.assertTrue(all(nxt[i] in ("0", "B") for i in B))
                        self.assertTrue(all(nxt[i] in ("I", "B") for i in (w1, w2)))
                        if st[v] == "B":
                            self.assertEqual(nxt.count("B"), st.count("B") - 1)
        self.assertEqual(checked, 9)
        self.assertEqual(
            self.r["async_repair"]["h_full_invariant"]["1"]["invariant_states"], 9
        )

        # explicit attack trace on K5 + h must preserve blocks and connectors
        m = 5
        n, A, w1, w2, B, adj = gadget(m)
        st = initial(m, "1", "0")
        steps = [
            ("erase", [w2]), ("update", [w2]),
            ("erase", [w1]), ("update", [w1]),
            ("erase", [A[0], A[1], A[2]]), ("update", [A[0], A[1], A[2]]),
            ("erase", [A[3]]), ("update", [A[3]]),
        ]
        max_b = 0
        for kind, nodes in steps:
            s = list(st)
            if kind == "erase":
                for v in nodes:
                    s[v] = "B"
                st = tuple(s)
                max_b = max(max_b, st.count("B"))
            else:
                for v in nodes:
                    st = update(st, v, adj, h_rule)
        self.assertEqual(max_b, 3)
        self.assertTrue(all(st[i] == "1" for i in A))
        self.assertTrue(all(st[i] == "0" for i in B))
        self.assertEqual((st[w1], st[w2]), ("I", "I"))

    def test_frep_attack_single_burst_and_clocked(self):
        # explicit f_rep attack on K4 corrupts A=1 to 0 with <=3 concurrent blanks
        m = 4
        n, A, w1, w2, B, adj = gadget(m)
        st = initial(m, "1", "0")
        steps = [
            ("erase", [w2]), ("update", [w2]),
            ("erase", [w1]), ("update", [w1]),
            ("erase", [A[0], A[1], A[2]]), ("update", [A[0], A[1], A[2]]),
            ("erase", [A[3]]), ("update", [A[3]]),
        ]
        max_b = 0
        for kind, nodes in steps:
            s = list(st)
            if kind == "erase":
                for v in nodes:
                    s[v] = "B"
                st = tuple(s)
                max_b = max(max_b, st.count("B"))
            else:
                for v in nodes:
                    st = update(st, v, adj, frep_rule)
        self.assertEqual(max_b, 3)
        self.assertTrue(all(st[i] == "0" for i in A))
        self.assertEqual(self.r["async_repair"]["frep_attack"]["final"]["A"], "0000")

        # one-burst deletion of <=3 A cells restores blocks under all update orders
        m = 4
        n, A, w1, w2, B, adj = gadget(m)
        start = initial(m, "1", "0")
        for k in range(0, 4):
            for D in combinations(range(n), k):
                s0 = list(start)
                for v in D:
                    s0[v] = "B"
                s0 = tuple(s0)
                seen = {s0}
                stack = [s0]
                while stack:
                    s = stack.pop()
                    for v in range(n):
                        s2 = update(s, v, adj, frep_rule)
                        if s2 not in seen:
                            seen.add(s2)
                            stack.append(s2)
                for s in seen:
                    self.assertTrue(all(s[i] in ("1", "B") for i in A))
                    self.assertTrue(all(s[i] in ("0", "B") for i in B))
        self.assertTrue(self.r["async_repair"]["frep_burst"]["blocks_always_restored"])

        # clocked Lc: every round from pristine returns pristine
        allD = [d for k in range(0, 4) for d in combinations(range(n), k)]
        for xA, xB in (("1", "0"), ("0", "1")):
            start = initial(m, xA, xB)
            for D in allD:
                pre = list(start)
                for v in D:
                    pre[v] = "B"
                nxt = list(pre)
                for v in range(n):
                    nxt[v] = frep_rule(pre[v], [pre[u] for u in adj[v]])
                nxt[w1] = "I"
                nxt[w2] = "I"
                nxt = tuple(nxt)
                self.assertTrue(all(nxt[i] == xA for i in A))
                self.assertTrue(all(nxt[i] == xB for i in B))
        self.assertTrue(self.r["async_repair"]["clocked_lc"]["always_pristine_after_epoch"])

    def test_crash_delay_protocol_enumeration_independent(self):
        S, H = 2, 1
        total = sat = 0
        for vals in product(range(S), repeat=2 * S):
            delta = {}
            for q in range(S):
                delta[(q, 0)] = vals[2 * q]
                delta[(q, 1)] = vals[2 * q + 1]
            q = 0
            for _ in range(H):
                q = delta[(q, 0)]
            for out in product((0, 1), repeat=S):
                total += 1
                if out[q] == 1 and out[q] == 0:
                    sat += 1
        self.assertEqual((total, sat), (64, 0))
        row = [x for x in self.r["observer_crash_delay"]["rows"]
               if x["states"] == S and x["horizon"] == H][0]
        self.assertEqual((row["protocols"], row["satisfying_local"]), (64, 0))
        self.assertTrue(self.r["observer_crash_delay"]["witnesses_satisfy_task"])

    def test_viability_selection_persistence(self):
        vsp = self.r["viability_selection_persistence"]
        self.assertEqual(
            vsp["selection"]["S_cost_on_T_burst3_clockfree"]["selected"], "L"
        )
        self.assertEqual(
            vsp["viability"]["T_rep3_async_clockfree"],
            {"Z": False, "L": False, "H": True, "Lc": None},
        )
        eco = vsp["ecology_results"]
        self.assertEqual(eco["E_carrier_all"]["all_L"]["final_counts"],
                         {"L": 0, "H": 0, "empty": 6})
        self.assertEqual(eco["E_carrier_all"]["all_H"]["final_counts"],
                         {"L": 0, "H": 6, "empty": 0})
        self.assertEqual(eco["E_carrier_all"]["one_H_seed"]["final_counts"],
                         {"L": 0, "H": 6, "empty": 0})
        self.assertEqual(eco["E_burst"]["all_L"]["final_counts"],
                         {"L": 6, "H": 0, "empty": 0})
        self.assertEqual(eco["E_carrier_site0_only"]["all_L"]["final_counts"],
                         {"L": 6, "H": 0, "empty": 0})

    def test_raf_boundary_independent(self):
        food = {"f"}
        reactions = {
            "r1": ({"f"}, {"p1"}, {"p2"}),
            "r2": ({"p1"}, {"p2"}, {"p1"}),
        }

        def closure(Rsub):
            W = set(food)
            changed = True
            while changed:
                changed = False
                for r in Rsub:
                    react, prod, cats = reactions[r]
                    if react <= W and not prod <= W:
                        W |= prod
                        changed = True
            return W

        def is_raf(Rsub):
            if not Rsub:
                return False
            W = closure(Rsub)
            for r in Rsub:
                react, prod, cats = reactions[r]
                if not react <= W or not (cats & W):
                    return False
            return True

        rafs = [s for k in range(1, 3) for s in combinations(sorted(reactions), k)
                if is_raf(set(s))]
        self.assertEqual(rafs, [("r1", "r2")])
        self.assertIsNone(self.r["raf_boundary"]["non_generative_raf"]["max_genraf"])
        self.assertEqual(self.r["raf_boundary"]["non_generative_raf"]["rafs_in_Q_restricted_to_F"], [])
        self.assertIsNotNone(
            self.r["raf_boundary"]["generative_contrast"]["max_genraf"]
        )

    def test_determinism_and_static_stdlib(self):
        src = PRODUCER.read_text(encoding="utf-8")
        for bad in ("import random", "import time", "import datetime",
                    "from random", "from time", "from datetime"):
            self.assertNotIn(bad, src)
        before = RESULTS.read_bytes()
        hashes = []
        for seed in ("1", "2"):
            env = dict(os.environ)
            env["PYTHONHASHSEED"] = seed
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            cp = subprocess.run([sys.executable, str(PRODUCER)], env=env,
                                cwd=str(HERE), capture_output=True, text=True)
            self.assertEqual(cp.returncode, 0, cp.stderr)
            data = RESULTS.read_bytes()
            hashes.append(hashlib.sha256(data).hexdigest())
            self.assertEqual(data, before)
        self.assertEqual(hashes[0], hashes[1])
        self.assertTrue(self.r["all_checks_pass"])


if __name__ == "__main__":
    unittest.main()
