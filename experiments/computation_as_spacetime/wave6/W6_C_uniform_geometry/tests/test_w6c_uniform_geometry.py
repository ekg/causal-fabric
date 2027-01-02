#!/usr/bin/env python3
"""Independent stdlib checks for Wave-6 W6-C uniform geometry lab.

Reads results.json and independently recomputes the exact tiny controls,
coding constructions, repeated-fault gadgets, blow-up constraints and carrier
metrics.  Does not import the producer module.
"""

from __future__ import annotations

import itertools
import json
import math
import subprocess
import sys
import unittest
from collections import deque
from fractions import Fraction
from pathlib import Path

LANE = Path(__file__).resolve().parent.parent
RESULTS = LANE / "results.json"
PRODUCER = LANE / "w6c_uniform_geometry.py"

BLANK, INERT, BIT0, BIT1 = 0, 1, 2, 3


# ---------------------------------------------------------------------------
# Independent tiny helpers
# ---------------------------------------------------------------------------

def v2(m, t):
    if t < 0:
        return 0
    if t >= m:
        return 1 << m
    return sum(math.comb(m, i) for i in range(t + 1))


def ceil_log2(x):
    return 0 if x <= 1 else (x - 1).bit_length()


def gf2_rank(cols):
    basis = {}
    for x in cols:
        while x:
            p = x.bit_length() - 1
            if p in basis:
                x ^= basis[p]
            else:
                basis[p] = x
                break
    return len(basis)


def octacode_words():
    G = [
        [1, 1, 2, 1, 3, 0, 0, 0],
        [1, 0, 1, 2, 1, 3, 0, 0],
        [1, 0, 0, 1, 2, 1, 3, 0],
        [1, 0, 0, 0, 1, 2, 1, 3],
    ]
    phi = {0: (0, 0), 1: (0, 1), 2: (1, 1), 3: (1, 0)}
    words = []
    for coeffs in itertools.product(range(4), repeat=4):
        z = [0] * 8
        for c, row in zip(coeffs, G):
            for j in range(8):
                z[j] = (z[j] + c * row[j]) % 4
        bits = []
        for val in z:
            bits.extend(phi[val % 4])
        w = 0
        for b in bits:
            w = (w << 1) | b
        words.append(w)
    return words


def min_dist(words):
    return min((x ^ y).bit_count() for x, y in itertools.combinations(words, 2))


# transparent 0/1 reachable dynamics for f_rep on an initially all-1 block:
# 1 persists; blank becomes 1 iff at least one neighbour is 1 (ties default 0
# is irrelevant because every reachable bit is 1).
def frep_step_01(state, deleted, adj):
    s = list(state)
    for i in deleted:
        s[i] = 0
    return tuple(1 if s[i] == 1 or any(s[j] == 1 for j in adj[i]) else 0
                 for i in range(len(s)))


def bfs_extinction_01(m, edges, f):
    adj = [[] for _ in range(m)]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    start = tuple([1] * m)
    actions = []
    for k in range(0, min(f, m) + 1):
        actions.extend(itertools.combinations(range(m), k))
    seen = {start: 0}
    dq = deque([start])
    while dq:
        st = dq.popleft()
        for D in actions:
            ns = frep_step_01(st, D, adj)
            if not any(ns):
                return seen[st] + 1
            if ns not in seen:
                seen[ns] = seen[st] + 1
                dq.append(ns)
    return None


def rule_h(self_state, nbs):
    if self_state in (BIT0, BIT1):
        return self_state
    if self_state == INERT:
        return INERT
    z = sum(s == BIT0 for s in nbs)
    o = sum(s == BIT1 for s in nbs)
    if z + o >= 2:
        return BIT1 if o > z else BIT0
    return INERT


def make_adj_from_edges(N, edges):
    adj = [[] for _ in range(N)]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    return adj


def distances(adj, s):
    d = [-1] * len(adj)
    d[s] = 0
    dq = deque([s])
    while dq:
        u = dq.popleft()
        for v in adj[u]:
            if d[v] < 0:
                d[v] = d[u] + 1
                dq.append(v)
    return d


def separated(adj, removed, beta_num=2, beta_den=3):
    n = len(adj)
    seen = set(removed)
    for s in range(n):
        if s in seen:
            continue
        seen.add(s)
        dq = deque([s])
        sz = 0
        while dq:
            u = dq.popleft()
            sz += 1
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    dq.append(v)
        if sz * beta_den > beta_num * n:
            return False
    return True


def exact_separator(adj):
    n = len(adj)
    for k in range(0, 7):
        for rem in itertools.combinations(range(n), k):
            if separated(adj, rem):
                return k
    return None


def exact_doubling_s1(adj):
    n = len(adj)
    D = [distances(adj, s) for s in range(n)]
    balls = []
    for c in range(n):
        mask = 0
        for v in range(n):
            if D[c][v] <= 1:
                mask |= 1 << v
        balls.append(mask)
    worst = 0
    for x in range(n):
        target = 0
        for v in range(n):
            if D[x][v] <= 2:
                target |= 1 << v
        found = None
        for k in range(1, n + 1):
            for comb_ in itertools.combinations(range(n), k):
                m = 0
                for c in comb_:
                    m |= balls[c]
                if (m & target) == target:
                    found = k
                    break
            if found is not None:
                break
        worst = max(worst, found if found is not None else n)
    return worst


class TestW6C(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = RESULTS.read_text(encoding="utf-8")
        cls.r = json.loads(cls.raw)

    # ----- schema and rules -------------------------------------------------
    def test_top_level_schema_scope_rules(self):
        r = self.r
        self.assertEqual(r["experiment"], "W6C_uniform_geometry")
        self.assertEqual(r["wave"], "wave6")
        self.assertIn("no physical", r["scope"].lower())
        self.assertTrue(r["independent_checks"]["all_passed"])
        self.assertGreaterEqual(len(r["independent_checks"]["checks"]), 30)
        self.assertTrue(r["no_commit"])
        rl = r["rules"]
        self.assertEqual(rl["f_rep"]["truth_table_entries"], 4 ** 5)
        self.assertEqual(rl["h"]["truth_table_entries"], 4 ** 6)
        for name in ("f_rep", "h"):
            self.assertTrue(rl[name]["symmetric_in_neighbour_slots"])
            self.assertTrue(rl[name]["bits_persist_lemma"])
            self.assertTrue(rl[name]["inert_never_copies_lemma"])
            self.assertEqual(len(rl[name]["truth_table_sha256"]), 64)
        b = r["budget"]
        self.assertEqual((b["alphabet_size"], b["bits_per_event_b"],
                          b["hardened_max_degree_Delta"],
                          b["hardened_fault_budget_f"],
                          b["n_blocks_carriers"]), (4, 2, 5, 3, 16))

    # ----- coding -----------------------------------------------------------
    def test_shortened_and_extended_hamming_parameters(self):
        c = self.r["coding"]
        self.assertTrue(c["all_shortened_hamming_ok"])
        self.assertTrue(c["all_extended_hamming_ok"])
        for row in c["shortened_hamming_checks"]:
            m = row["m"]
            r = ceil_log2(m + 1)
            cols = list(range(1, m + 1))
            self.assertEqual(r, row["r"])
            self.assertEqual(gf2_rank(cols), r)
            self.assertEqual(len(set(cols)), m)
            self.assertEqual(m - r, m - ceil_log2(m + 1))
        for row in c["extended_hamming_checks"]:
            m = row["m"]
            self.assertEqual(row["dimension"], m - 1 - ceil_log2(m))
        he = c["hamming_7_4_3_enumeration"]
        self.assertEqual((he["hamming_7_4_3_size"],
                          he["hamming_7_4_3_min_distance"],
                          he["extended_8_4_4_size"],
                          he["extended_8_4_4_min_distance"]),
                         (16, 3, 16, 4))

    def test_nordstrom_robinson_construction_independently(self):
        words = octacode_words()
        self.assertEqual(len(set(words)), 256)
        self.assertEqual(min_dist(words), 6)
        S = set(words)
        # must be nonlinear: find an absent xor
        found_nonlinear = False
        for i in range(0, 256, 17):
            for j in range(0, 256, 19):
                if i != j and (words[i] ^ words[j]) not in S:
                    found_nonlinear = True
                    break
            if found_nonlinear:
                break
        self.assertTrue(found_nonlinear)
        # punctured (drop last bit of 16-bit int) -> 15 bits
        punct = [w & ((1 << 15) - 1) for w in words]
        self.assertEqual(len(set(punct)), 256)
        self.assertEqual(min_dist(punct), 5)
        # shorten twice: top two bits 0, drop them -> 14 bits
        sh2 = [w & ((1 << 14) - 1) for w in words if (w >> 14) == 0]
        self.assertEqual(len(sh2), 64)
        self.assertEqual(min_dist(sh2), 6)
        # reported values agree
        nr = self.r["coding"]["nordstrom_robinson_from_octacode"]
        self.assertEqual((nr["size"], nr["min_distance"]), (256, 6))
        self.assertEqual(nr["punctured_15_256_5"],
                         {"size": 256, "min_distance": 5})
        self.assertEqual(nr["shortened_14_64_6"],
                         {"size": 64, "min_distance": 6})
        self.assertIsNotNone(nr["nonlinear_witness"])

    def test_finite_nonlinear_redundancy_advantage_bounds(self):
        # f=4: Hamming radius 2 excludes >=256 codewords at m<=14
        max_bound = 0
        for m in range(1, 15):
            max_bound = max(max_bound, (1 << m) // v2(m, 2))
        self.assertEqual(max_bound, 154)
        self.assertLess(max_bound, 256)
        # f=5: parity relation reduces length m<=15 to length m-1<=14 d=5
        max_bound5 = 0
        for m in range(2, 16):
            L = m - 1
            max_bound5 = max(max_bound5, (1 << L) // v2(L, 2))
        self.assertEqual(max_bound5, 154)
        self.assertLess(max_bound5, 256)
        fr = self.r["coding"]["finite_nonlinear_bit_advantage"]
        self.assertEqual((fr[0]["f"], fr[0]["nonlinear_redundancy"],
                          fr[0]["linear_redundancy_cited"]), (4, 7, 8))
        self.assertEqual((fr[1]["f"], fr[1]["nonlinear_redundancy"],
                          fr[1]["linear_redundancy_cited"]), (5, 8, 9))

    def test_exact_f2_f3_and_bound_table(self):
        c = self.r["coding"]

        def exact_f2(n):
            r = 0
            while n > (1 << r) - 1 - r:
                r += 1
            return r

        for row in c["exact_f2_f3_rows"]:
            n = row["n"]
            self.assertEqual(row["r_f2_exact"], exact_f2(n))
            self.assertEqual(row["r_f3_exact"], 1 + exact_f2(n))
        self.assertTrue(c["exact_formula_checks_all_ok"])
        self.assertTrue(c["bound_table_consistent"])
        for row in c["bound_table"]:
            n, f = row["n"], row["f"]
            t = f // 2
            # hamming lower
            rham = 0
            if t > 0:
                while v2(n + rham, t) > (1 << rham):
                    rham += 1
            self.assertEqual(row["hamming_lower"], rham)
            # GV upper
            rgv = 0
            while v2(n + rgv, f) > (1 << rgv):
                rgv += 1
            self.assertEqual(row["gv_upper"], rgv)
            self.assertLessEqual(row["max_lower"], row["best_upper"])
            self.assertLessEqual(row["max_lower"], row["best_upper"])
            if row["exact"] is not None:
                self.assertLessEqual(row["max_lower"], row["exact"])
                self.assertLessEqual(row["exact"], row["best_upper"])

    # ----- repeated fault gadgets ------------------------------------------
    def test_frep_extinction_depths(self):
        gadgets = {
            "P4": (4, [(0, 1), (1, 2), (2, 3)]),
            "P5": (5, [(i, i + 1) for i in range(4)]),
            "P6": (6, [(i, i + 1) for i in range(5)]),
            "C4": (4, [(0, 1), (1, 2), (2, 3), (3, 0)]),
            "C5": (5, [(i, (i + 1) % 5) for i in range(5)]),
            "Star5": (5, [(0, i) for i in range(1, 5)]),
            "K4": (4, [(i, j) for i in range(4) for j in range(i + 1, 4)]),
            "K5": (5, [(i, j) for i in range(5) for j in range(i + 1, 5)]),
        }
        reported = self.r["repeated_faults"]["frep_extinction_depth_summary"]
        for name, (m, edges) in gadgets.items():
            for f in (1, 2, 3):
                got = bfs_extinction_01(m, edges, f)
                self.assertEqual(got, reported[name][str(f)],
                                 msg=f"{name} f={f}")
        # explicit shortest two-epoch kill trace P4 f=3
        p4 = [x for x in self.r["repeated_faults"]["frep_results"]
              if x["gadget"] == "P4" and x["f"] == 3][0]
        self.assertEqual(p4["extinction_depth"], 2)
        self.assertEqual(len(p4["witness_attacks"]), 2)

    def test_hardened_rule_k5_connectors_one_step(self):
        reported = self.r["repeated_faults"]["hardened_bad_transition_summary"]
        for f in (1, 2, 3):
            k = f + 2
            for nconn in range(0, f + 3):
                m = k + nconn
                edges = [(i, j) for i in range(k) for j in range(i + 1, k)]
                for idx in range(nconn):
                    edges.append((idx, k + idx))
                adj = make_adj_from_edges(m, edges)
                start = [BIT1] * k + [INERT] * nconn
                bad = 0
                for r in range(f + 1):
                    for D in itertools.combinations(range(m), r):
                        s = list(start)
                        for i in D:
                            s[i] = BLANK
                        nxt = [rule_h(s[i], [s[j] for j in adj[i]])
                               for i in range(m)]
                        if nxt != start:
                            bad += 1
                self.assertEqual(bad, 0, msg=f"f={f} nconn={nconn}")
                self.assertEqual(reported[str(f)][str(nconn)], 0)
        self.assertTrue(self.r["repeated_faults"]["all_hardened_closed"])

    # ----- carriers ---------------------------------------------------------
    def test_carrier_base_metrics_and_separators(self):
        for name, c in self.r["carriers"]["carriers"].items():
            bm = c["base_metrics"]
            base_edges = [tuple(e) for e in bm["edges_list"]]
            n = bm["N"]
            adj = make_adj_from_edges(n, base_edges)
            diam = max(max(distances(adj, s)) for s in range(n))
            self.assertEqual(diam, bm["diameter"], msg=name)
            self.assertEqual(exact_separator(adj),
                             bm["balanced_separator_beta_2_3"]["min_k"],
                             msg=name)
            self.assertEqual(exact_doubling_s1(adj),
                             bm["doubling_s1"]["exact_doubling_s1"],
                             msg=name)

    def test_carrier_blowup_constraints_and_metrics(self):
        for name, c in self.r["carriers"]["carriers"].items():
            bl = c["blowup_metrics"]
            edges = [tuple(e) for e in c["blowup_edges_list"]]
            blocks = [list(b) for b in c["blowup_blocks"]]
            N = bl["N"]
            adj = make_adj_from_edges(N, edges)
            self.assertEqual(len(adj), N)
            self.assertEqual(len(edges), c["blowup_constraints"]["edges"])
            self.assertEqual(max(len(a) for a in adj),
                             c["blowup_constraints"]["max_degree"])
            self.assertLessEqual(max(len(a) for a in adj), 5)
            # blocks complete and separated >=3
            block_set = {v for b in blocks for v in b}
            for b in blocks:
                self.assertEqual(len(b), 5)
                for u, v in itertools.combinations(b, 2):
                    self.assertIn(v, adj[u])
            # every non-block vertex is connector, adjacent to <=1 block vertex
            connectors = [v for v in range(N) if v not in block_set]
            self.assertEqual(len(connectors),
                             c["blowup_connectors_count"])
            for w in connectors:
                self.assertLessEqual(
                    sum(1 for u in adj[w] if u in block_set), 1)
            for b in blocks:
                for v in b:
                    self.assertLessEqual(
                        sum(1 for u in adj[v] if u not in block_set), 1)
            # pairwise block distance check
            for i in range(len(blocks)):
                d = [-1] * N
                dq = deque()
                for v in blocks[i]:
                    d[v] = 0
                    dq.append(v)
                while dq:
                    u = dq.popleft()
                    for v in adj[u]:
                        if d[v] < 0:
                            d[v] = d[u] + 1
                            dq.append(v)
                for j in range(i + 1, len(blocks)):
                    self.assertGreaterEqual(min(d[v] for v in blocks[j]), 3)
            # diameter and ball volume radius 2
            D = [distances(adj, s) for s in range(N)]
            self.assertEqual(max(max(row) for row in D), bl["diameter"])
            mean2 = Fraction(sum(sum(1 for x in row if x <= 2) for row in D), N)
            self.assertEqual(str(mean2), bl["mean_ball_r2"])
            # anchor eccentricity to all blocks
            anchor = bl["anchor_vertex"]
            ecc_blocks = max(max(D[anchor][v] for v in b) for b in blocks)
            self.assertEqual(ecc_blocks,
                             bl["anchor_eccentricity_to_all_blocks"])

    def test_carrier_repeated_campaign_replay(self):
        for name, c in self.r["carriers"]["carriers"].items():
            edges = [tuple(e) for e in c["blowup_edges_list"]]
            blocks = [list(b) for b in c["blowup_blocks"]]
            N = c["blowup_metrics"]["N"]
            adj = make_adj_from_edges(N, edges)
            n = len(blocks)
            bits = [i % 2 for i in range(n)]
            pristine = [INERT] * N
            for i, b in enumerate(blocks):
                for v in b:
                    pristine[v] = BIT0 if bits[i] == 0 else BIT1
            state = list(pristine)
            attacks = c["repeated_campaign"]["attacks"]
            self.assertEqual(len(attacks), 12)
            self.assertTrue(c["repeated_campaign"]["all_epochs_ok"])
            for attack in attacks:
                self.assertLessEqual(len(attack), 3)
                attacked = list(state)
                for v in attack:
                    attacked[v] = BLANK
                # each block still has >=2 correct bit cells, no wrong bit
                for i, b in enumerate(blocks):
                    vals = [attacked[v] for v in b
                            if attacked[v] in (BIT0, BIT1)]
                    want = BIT0 if bits[i] == 0 else BIT1
                    self.assertGreaterEqual(len(vals), 2, msg=name)
                    self.assertTrue(all(x == want for x in vals), msg=name)
                state = [rule_h(attacked[i], [attacked[j] for j in adj[i]])
                         for i in range(N)]
                self.assertEqual(state, pristine, msg=name)

    def test_t13_b_necessary_checks(self):
        for name, c in self.r["carriers"]["carriers"].items():
            t = c["t13_b_necessary_checks"]
            n = t["n_bits"]
            self.assertEqual(n, 16)
            # r_2(16,3) = 1 + min r with 16 <= 2^r - 1 - r = 1 + 5 = 6
            self.assertEqual(t["r2_exact_f3"], 6)
            self.assertEqual(t["required_cone_size_lower_bound"], 22)
            self.assertLessEqual(t["required_cone_size_lower_bound"], t["available_N"])
            self.assertTrue(t["cone_lower_bound_satisfied"])
            self.assertGreaterEqual(t["anchor_eccentricity_ge_degree_bound"], True)
            self.assertTrue(t["anchor_eccentricity_ge_degree_bound"])

    def test_nonforcing_finite_metric_spread(self):
        s = self.r["carriers"]["summary"]
        # same rule/task passes on all, while finite metrics spread
        self.assertTrue(all(v["campaign_ok"] for v in s.values()))
        self.assertTrue(all(v["constraints_ok"] for v in s.values()))
        self.assertEqual(min(v["base_separator_min_k"] for v in s.values()), 1)
        self.assertEqual(max(v["base_separator_min_k"] for v in s.values()), 5)
        self.assertEqual(min(v["blowup_diameter"] for v in s.values()), 15)
        self.assertEqual(max(v["blowup_diameter"] for v in s.values()), 61)
        self.assertNotEqual(s["torus4x4"]["base_doubling_s1_exact"],
                            s["random4_16"]["base_doubling_s1_exact"])

    def test_rerun_is_deterministic(self):
        before = self.raw
        proc = subprocess.run([sys.executable, str(PRODUCER)],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        after = RESULTS.read_text(encoding="utf-8")
        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
