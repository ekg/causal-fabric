#!/usr/bin/env python3
"""Independent checker for the W8-B ULRF lab.

Reads tables/E1_ulrf.json and results.json, re-implements the semi-Thue
stepping and branch-tree enumeration from scratch (does not import
w8b_ulrf.py), and recomputes the finite facts.  It does NOT verify any
infinite-branch, Kolmogorov-complexity, or noncomputability claim.
"""

import hashlib
import json
import os
import unittest
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
TABLE = os.path.join(LAB, "tables", "E1_ulrf.json")
RESULTS = os.path.join(LAB, "results.json")
DEPTH = 6


def load_json(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def step_sites(word, lhs):
    n = len(lhs)
    return [j for j in range(len(word) - n + 1) if word[j:j + n] == lhs]


def applies(word, rules):
    out = []
    for r in rules:
        for j in step_sites(word, r["lhs"]):
            out.append((r, j))
    return out


def replace(word, r, j):
    return word[:j] + list(r["rhs"]) + word[j + len(r["lhs"]):]


def classify(word, rules):
    apps = applies(word, rules)
    if not apps:
        return "dead", []
    br = [(r, j) for (r, j) in apps if r["branch"]]
    de = [(r, j) for (r, j) in apps if not r["branch"]]
    if br and de:
        return "mixed", apps
    if br:
        labs = [r["label"] for (r, j) in br]
        if len(labs) != len(set(labs)):
            return "dup", br
        return "branch", br
    if len(de) == 1:
        return "det", de[0]
    return "nondet", de


def to_phase(word, rules, cap=10):
    w = list(word)
    for _ in range(cap + 1):
        k, info = classify(w, rules)
        if k == "branch":
            return "branch", w, info
        if k == "dead":
            return "dead", w, []
        if k != "det":
            return "error", w, info
        r, j = info
        w = replace(w, r, j)
    return "cap", w, []


def record_of(word, phases):
    for i, s in enumerate(word):
        if s in phases:
            return tuple(word[:i])
    return None


def pref_L(w):
    n = len(w)
    if all(s == "0" for s in w) or all(s == "2" for s in w):
        return True
    a = 0
    while a < n and w[a] == "0":
        a += 1
    if a == 0:
        return False
    b = 0
    while a + b < n and w[a + b] == "1":
        b += 1
    if a + b == n and 1 <= b <= a:
        return True
    if b == a and a + b < n and all(s == "2" for s in w[a + b:]):
        return True
    return False


class TestE1Table(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = load_json(TABLE)
        cls.res = load_json(RESULTS)
        cls.rules = cls.t["rules"]
        cls.seed = cls.t["seed"]
        cls.alpha = cls.t["alphabet"]
        cls.phases = set(cls.t["branch_phase_symbols"])

    def test_01_schema(self):
        self.assertEqual(len(self.alpha), len(set(self.alpha)))
        self.assertEqual(len(self.rules), 11)
        self.assertEqual(sum(1 for r in self.rules if r["branch"]), 6)
        self.assertEqual(sum(1 for r in self.rules if not r["branch"]), 5)
        for r in self.rules:
            self.assertTrue(set(r["lhs"]) <= set(self.alpha))
            self.assertTrue(set(r["rhs"]) <= set(self.alpha))
            self.assertLessEqual(len(r["lhs"]), 2)
            self.assertLessEqual(len(r["rhs"]), 2)
            if r["branch"]:
                self.assertIsNotNone(r["label"])
            else:
                self.assertIsNone(r["label"])
        self.assertTrue(set(self.seed) <= set(self.alpha))

    def test_02_per_phase_label_uniqueness_and_seed(self):
        for ph in self.phases:
            labs = [r["label"] for r in self.rules
                    if r["branch"] and r["lhs"] == [ph]]
            self.assertEqual(len(labs), len(set(labs)), ph)
        k, info = classify(list(self.seed), self.rules)
        self.assertEqual(k, "branch")
        self.assertEqual(sorted(x[0]["label"] for x in info), ["0", "1", "2"])

    def test_03_branch_tree_matches_analytic_prefixes(self):
        by_depth = {d: set() for d in range(DEPTH + 1)}
        dead = set()
        frontier = [tuple(self.seed)]
        by_depth[0].add(())
        for d in range(DEPTH):
            nxt = []
            for w in frontier:
                k, info = classify(list(w), self.rules)
                self.assertEqual(k, "branch")
                for (r, j) in info:
                    w1 = replace(list(w), r, j)
                    k2, w2, _ = to_phase(w1, self.rules)
                    if k2 == "dead":
                        rec = record_of(list(w), self.phases) + (r["label"],)
                        dead.add(rec)
                    else:
                        self.assertEqual(k2, "branch")
                        rec = record_of(w2, self.phases)
                        by_depth[d + 1].add(rec)
                        nxt.append(tuple(w2))
            frontier = nxt
        for d in range(DEPTH + 1):
            analytic = {t for t in product("012", repeat=d) if pref_L(t)}
            self.assertEqual(by_depth[d], analytic, d)
        # repeated-run longest counts: all runs of 0 or 2 length d exist
        self.assertIn(("0",) * DEPTH, by_depth[DEPTH])
        self.assertIn(("2",) * DEPTH, by_depth[DEPTH])
        self.assertNotIn(("0", "2"), by_depth[2])
        # dead ends: analytic minimal bad branch words
        exp_dead = set()
        for n in range(1, DEPTH + 1):
            for t in product("012", repeat=n):
                if pref_L(t[:-1]) and not pref_L(t):
                    p = t[:-1]
                    ph = "Q2" if "2" in p else ("Q1" if "1" in p else "Q0")
                    avail = {"Q0": {"0", "1", "2"}, "Q1": {"1", "2"}, "Q2": {"2"}}[ph]
                    if t[-1] in avail:
                        exp_dead.add(t)
        self.assertEqual(dead, exp_dead)
        self.assertEqual(len(dead), 12)

    def test_04_deterministic_phases_unique(self):
        # Every reachable word is either a branch phase (all applicable rules
        # are branch rules with distinct labels), a deterministic phase with
        # exactly one applicable rule, or a dead end.  No mixed/nondet phases.
        seen = set()
        frontier = [tuple(self.seed)]
        for _ in range(DEPTH):
            nxt = []
            for w in frontier:
                w_cur = list(w)
                while True:
                    seen.add(tuple(w_cur))
                    k, info = classify(w_cur, self.rules)
                    if k == "branch":
                        for (r, j) in info:
                            w1 = replace(w_cur, r, j)
                            k2, w2, _ = to_phase(w1, self.rules, cap=4)
                            self.assertIn(k2, ("branch", "dead"))
                            if k2 == "branch":
                                nxt.append(tuple(w2))
                        break
                    if k == "dead":
                        break
                    self.assertEqual(k, "det", (w_cur, k, info))
                    r, j = info
                    w_cur = replace(w_cur, r, j)
            frontier = nxt
        self.assertTrue(seen)
        for w in seen:
            k, _ = classify(list(w), self.rules)
            self.assertIn(k, ("dead", "det", "branch"))

    def test_05_type_codes_and_lassos(self):
        binmap = {"0": "00", "1": "01", "2": "10"}
        codes = []
        for t in product("012", repeat=DEPTH):
            if pref_L(t):
                b = "".join(binmap[x] for x in t)
                c = "1" * len(b) + "0" + b
                self.assertEqual(len(c), 4 * DEPTH + 1)
                self.assertEqual(c.find("0"), 2 * DEPTH)
                codes.append(c)
        self.assertEqual(len(codes), len(set(codes)))
        s = set(codes)
        for c in codes:
            for i in range(len(c)):
                self.assertNotIn(c[:i], s)

    def test_06_results_json_matches(self):
        c = self.res["checks"]
        self.assertTrue(c["ALL_CHECKS_PASS"])
        self.assertEqual(c["records_at_depth"]["6"], 7)
        self.assertEqual(c["dead_ends_observed_count"], 12)
        self.assertTrue(c["observed_bad_matches_analytic"])
        self.assertEqual(c["lasso_samples"]["zero_branch_0^omega"]["status"], "branch")
        self.assertEqual(c["lasso_samples"]["two_branch_2^omega"]["status"], "branch")
        self.assertEqual(c["lasso_samples"]["zero_one_two_n2"]["status"], "branch")
        # table hash agrees with serialized file
        with open(TABLE, "rb") as f:
            raw = f.read()
        self.assertEqual(c["table_sha256"], hashlib.sha256(raw).hexdigest())

    def test_07_branch_language_decomposition_finite(self):
        # L = {0^omega} U {0^n1^n : n>=0} {2}^omega; check 0^n1^n is
        # context-free membership pattern by counts on small n.
        def u_member(s):
            if len(s) % 2:
                return False
            k = len(s) // 2
            return s == "0" * k + "1" * k
        for n in range(0, 8):
            self.assertTrue(u_member("0" * n + "1" * n))
        for a in range(0, 6):
            for b in range(0, 6):
                if a != b:
                    self.assertFalse(u_member("0" * a + "1" * b))


if __name__ == "__main__":
    unittest.main()
