#!/usr/bin/env python3
"""Independent checker for the W7-F lab.

Recomputes the finite combinatorial facts from scratch without importing
w7f_lab.py, and cross-checks the recorded results.json summary fields.
It does NOT verify any infinite/complexity claim.
"""

import json
import os
import unittest
from itertools import combinations, product

BITS = ("0", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
LAB_DIR = os.path.dirname(HERE)


def pref(s):
    return [s[:i] for i in range(len(s) + 1)]


def comp_tree(S, depth):
    T = set()
    for n in range(depth + 1):
        for bits in product(BITS, repeat=n):
            s = "".join(bits)
            if not any(p in S and S[p] <= n for p in pref(s)):
                T.add(s)
    return T


def kids(T, s):
    return [s + b for b in BITS if s + b in T]


def interior_dead(T, depth):
    return sorted([s for s in T if len(s) < depth and not kids(T, s)],
                  key=lambda x: (len(x), x))


def greedy_ends_at(T, depth):
    s = ""
    while len(s) < depth:
        ks = kids(T, s)
        if not ks:
            break
        s = ks[0]
    return s


def all_trees(N):
    trees = {("",)}
    for d in range(N):
        nxt = set()
        for key in trees:
            T = set(key)
            leaves = sorted([s for s in T if len(s) == d], key=lambda x: (len(x), x))
            choices = list(product(*[
                [frozenset(), frozenset([s + "0"]), frozenset([s + "1"]),
                 frozenset([s + "0", s + "1"])] for s in leaves]))
            for combo in choices:
                U = set(T)
                for c in combo:
                    U |= c
                nxt.add(tuple(sorted(U)))
        trees = nxt
    return [set(t) for t in trees]


def block(tau, r=0):
    return {(tau, j, r) for j in range(3)}


def hist(sigma):
    out = set()
    for k in range(1, len(sigma) + 1):
        out |= block(sigma[:k], 0)
    return frozenset(out)


def independent_repair(survivor):
    """Same local rule recomputed independently: fill each present block to 3."""
    by = {}
    for e in survivor:
        by.setdefault(e[0], set()).add(e)
    out = set(survivor)
    for tau, have in by.items():
        j = 0
        r = 1
        while len(have) < 3:
            cand = (tau, j, r)
            if cand not in have:
                have.add(cand)
                out.add(cand)
            j = (j + 1) % 3
            if j == 0:
                r += 1
    return frozenset(out)


def enc(s):
    return "1" * len(s) + "0" + s


def parse_trace(s):
    out = []
    i = 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] == "1":
            j += 1
        if j >= len(s) or s[j] != "0":
            return None
        n = j - i
        j += 1
        if j + n > len(s):
            return None
        out.append(s[j:j + n])
        i = j + n
    return out


class TestTreeCensus(unittest.TestCase):
    def test_toy_tree_structure(self):
        T = comp_tree({"00": 1, "01": 1}, 5)
        self.assertEqual(len(T), 33)
        self.assertTrue(all(p in T for s in T for p in pref(s)))
        self.assertEqual(interior_dead(T, 5), ["0"])
        self.assertEqual(greedy_ends_at(T, 5), "0")
        self.assertEqual(len([s for s in T if len(s) == 5]), 16)

    def test_greedy_no_go_census_depth3(self):
        trees = all_trees(3)
        self.assertEqual(len(trees), 676)
        no_dead = 0
        for T in trees:
            if not interior_dead(T, 3):
                no_dead += 1
                self.assertEqual(len(greedy_ends_at(T, 3)), 3)
        self.assertEqual(no_dead, 255)


class TestBlockStack(unittest.TestCase):
    def test_block_stack_census(self):
        T = comp_tree({"00": 1, "01": 1}, 5)
        nodes = sorted(T, key=lambda x: (len(x), x))
        hs = {hist(s) for s in nodes}
        self.assertEqual(len(hs), 33)
        events = set()
        for s in nodes:
            for k in range(1, len(s) + 1):
                events |= block(s[:k], 0)
        self.assertEqual(len(events), 96)
        for s in nodes:
            for c in kids(T, s):
                self.assertLess(hist(s), hist(c))
                self.assertEqual(set(hist(c)) - set(hist(s)), block(c, 0))

    def test_repair_budgets(self):
        blocks = ["1", "10", "100"]
        original = set().union(*[block(t, 0) for t in blocks])
        for dmax, expected in [(1, 64), (2, 343)]:
            n = 0
            for per_block in product(*[
                [frozenset()] + [frozenset(c) for k in range(1, dmax + 1)
                                 for c in combinations(sorted(block(t, 0)), k)]
                for t in blocks
            ]):
                D = frozenset().union(*per_block)
                rep = independent_repair(original - D)
                self.assertTrue((original - D) <= rep)
                self.assertTrue(rep.isdisjoint(D))
                self.assertEqual(len(rep), len(original))
                self.assertEqual({e[0] for e in rep}, set(blocks))
                self.assertTrue(all(sum(1 for e in rep if e[0] == t) == 3 for t in blocks))
                n += 1
            self.assertEqual(n, expected)

    def test_full_stage_deletion_ambiguous(self):
        h0, h1 = hist("100"), hist("101")
        s0 = h0 - block("100", 0)
        s1 = h1 - block("101", 0)
        self.assertEqual(s0, s1)
        self.assertNotEqual(h0, h1)
        rep = independent_repair(s0)
        self.assertNotEqual(rep, h0)
        self.assertNotEqual(rep, h1)
        self.assertFalse(any(e[0] in ("100", "101") for e in rep))

    def test_separation_equal_proxies(self):
        T = comp_tree({"00": 1, "01": 1}, 5)
        self.assertEqual(len(T), 33)  # same node/type/max-history proxies
        # repair differs: noise tree has no block structure to repair,
        # while the block stack passes d=1 repair; checked elsewhere.
        block_events = {e for s in T for k in range(1, len(s) + 1)
                        for e in block(s[:k], 0)}
        self.assertEqual(len(block_events), 96)


class TestEncoding(unittest.TestCase):
    def test_self_delimiting_trace(self):
        seen = set()
        for n in range(11):
            for bits in product(BITS, repeat=n):
                p = "".join(bits)
                self.assertEqual(parse_trace(enc(p)), [p])
                seen.add(p)
        self.assertEqual(len(seen), sum(2 ** n for n in range(11)))
        for n in range(1, 11):
            p = ("10" * ((n + 1) // 2))[:n]
            s = "".join(enc(p[:i]) for i in range(1, n + 1))
            self.assertEqual(parse_trace(s), [p[:i] for i in range(1, n + 1)])
            self.assertEqual(len(s), n * (n + 2))


class TestRecordedResults(unittest.TestCase):
    def test_results_json_summary(self):
        path = os.path.join(LAB_DIR, "results.json")
        with open(path, encoding="utf-8") as f:
            r = json.load(f)
        self.assertTrue(r["all_checks_pass"])
        self.assertEqual(r["metadata"]["lane"], "W7-F")
        self.assertFalse(r["metadata"]["computes_kolmogorov"])
        self.assertTrue(r["metadata"]["infinite_claims_symbolic"])
        self.assertEqual(r["toy_tree"]["census"]["nodes"], 33)
        self.assertEqual(r["toy_tree"]["census"]["interior_dead_ends"], ["0"])
        self.assertEqual(r["block_stack"]["events"], 96)
        self.assertEqual(r["block_stack"]["configurations"], 33)
        self.assertEqual(r["repair_budget_checks"]["at_most_1_deletion_per_block"]["patterns"], 64)
        self.assertEqual(r["repair_budget_checks"]["at_most_2_deletions_per_block"]["patterns"], 343)
        self.assertEqual(r["greedy_no_go_census"]["total_trees"], 676)
        self.assertEqual(r["greedy_no_go_census"]["trees_without_interior_dead_end"], 255)
        self.assertTrue(r["repair_budget_checks"]["full_stage_deletion"]["survivors_equal"])
        self.assertFalse(r["repair_budget_checks"]["full_stage_deletion"]["deterministic_map_can_restore_both"])
        self.assertEqual(len(r["tower"]["census"]["greedy_path"]), 5)


if __name__ == "__main__":
    unittest.main()
