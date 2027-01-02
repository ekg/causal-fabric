import json
import os
import sys
import unittest
from itertools import combinations, product

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(HERE, "results.json")


def table(bits):
    n = len(bits)
    m = n + 2
    P = {0} | {i + 2 for i, b in enumerate(bits) if b}
    comp = set(range(m)) - P
    return tuple(
        int(any((a >> i) & 1 for i in P) and any((a >> j) & 1 for j in comp))
        for a in range(1 << m)
    )


def monotone(tt, m):
    for a in range(1 << m):
        if tt[a]:
            for i in range(m):
                if not (a >> i) & 1 and not tt[a | (1 << i)]:
                    return False
    return True


def load():
    if not os.path.exists(RESULTS):
        raise RuntimeError("results.json missing; run w10b_lab.py first")
    with open(RESULTS, encoding="utf-8") as fh:
        return json.load(fh)


class TestW10B(unittest.TestCase):
    def test_results_summary(self):
        r = load()
        self.assertTrue(r["all_checks_pass"])
        self.assertEqual(r["checks_total"], r["checks_passed"])
        self.assertEqual(r["checks_passed"], 114)
        self.assertEqual(r["parts"]["A"]["cut_counts_by_n"], {"1": 2, "2": 4, "3": 8})

    def test_cut_functions_monotone_not_conj_disj(self):
        for n in (1, 2, 3):
            tabs = [table(bits) for bits in product((0, 1), repeat=n)]
            self.assertEqual(len(set(tabs)), 2 ** n)
            for bits in product((0, 1), repeat=n):
                tt, m = table(bits), n + 2
                self.assertTrue(monotone(tt, m))
                conj = any(
                    all(tt[a] == int((a & mask) == mask) for a in range(1 << m))
                    for mask in range(1, 1 << m))
                disj = any(
                    all(tt[a] == int((a & mask) != 0) for a in range(1 << m))
                    for mask in range(1, 1 << m))
                self.assertFalse(conj)
                self.assertFalse(disj)

    def test_dedekind_small(self):
        def ded(m):
            c = 0
            for code in range(1 << (1 << m)):
                tt = tuple((code >> a) & 1 for a in range(1 << m))
                if monotone(tt, m):
                    c += 1
            return c
        self.assertEqual([ded(m) for m in range(4)], [2, 3, 6, 20])
        self.assertEqual(load()["parts"]["C"]["dedekind_counts_m0_to_m4"][4], 168)

    def test_abstract_infinite_rank_axioms(self):
        N, TOP = 6, 7
        dom = list(range(TOP + 1))
        def imp(P, b):
            return (max(P) if P else 0) >= b
        subs = [set(c) for r in range(len(dom) + 1)
                for c in combinations(dom, r)]
        self.assertTrue(all(imp(P, b) <= imp(Q, b)
                            for P in subs for Q in subs if P <= Q for b in dom))
        self.assertTrue(all(imp({b}, b) for b in dom))
        self.assertTrue(all(imp({a, b}, max(a, b))
                            for a in dom for b in dom))
        self.assertTrue(all(imp({TOP}, b) for b in dom))
        self.assertFalse(any(not imp({a}, b) and not imp({b}, a)
                             for a in dom for b in dom if a != b))

    def test_binf_restriction_and_branches(self):
        nodes = [bits for n in (1, 2, 3)
                 for bits in product((0, 1), repeat=n)]
        self.assertEqual(len(nodes), 14)
        keys = set()
        for bits in nodes:
            tt = table(bits)
            keys.add((len(bits) + 2, tt))
            if len(bits) > 1:
                par = table(bits[:-1])
                self.assertEqual(tt[:len(par)], par)
        self.assertEqual(len(keys), 14)
        traces = {tuple(table(b[:k]) for k in (1, 2, 3))
                  for b in product((0, 1), repeat=3)}
        self.assertEqual(len(traces), 8)

    def test_tree_census(self):
        nodes = [bits for n in (1, 2, 3)
                 for bits in product((0, 1), repeat=n)]
        count = 0
        total = 0
        for mask in range(1 << len(nodes)):
            s = {()}
            for i, p in enumerate(nodes):
                if (mask >> i) & 1:
                    s.add(p)
            if not all(tuple(q[:i]) in s for q in s for i in range(len(q))):
                continue
            count += 1
            if all(any((p + (c,)) in s for c in (0, 1))
                   for p in s if len(p) < 2):
                total += 1
        self.assertEqual(count, 676)
        self.assertEqual(total, 624)
        r = load()["parts"]["E"]
        self.assertEqual(r["binary_trees_depth_le_3"], 676)
        self.assertEqual(r["total_up_to_depth_2"], 624)
        self.assertEqual(r["greedy_paths_ok"], 624)


if __name__ == "__main__":
    unittest.main()
