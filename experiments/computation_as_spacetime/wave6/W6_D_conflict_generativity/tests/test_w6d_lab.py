#!/usr/bin/env python3
"""Independent checker for the W6-D lab.

Recomputes the finite combinatorial/syntactic facts from scratch without
importing w6d_lab.py.  It also cross-checks the recorded results.json
summary fields.  It does NOT verify any infinite/complexity claim.
"""

import json
import os
import unittest
from fractions import Fraction
from itertools import combinations, product

BITS = ("0", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
LAB_DIR = os.path.dirname(HERE)


def prefixes(s):
    return [s[:i] for i in range(len(s) + 1)]


def configs_tree(nodes):
    out = {frozenset()}
    for s in nodes:
        out.add(frozenset(prefixes(s)))
    return out


def maximal(confs):
    confs = list(confs)
    return [x for x in confs if not any(x < y for y in confs)]


def tree_census_manual(nodes):
    nodes = set(nodes)
    events = sorted(nodes, key=lambda s: (len(s), s))
    confs = configs_tree(nodes)
    maxc = maximal(confs)
    lit_nf = [
        frozenset([e]) for e in events
        if e != "" and frozenset([e]) not in confs
    ]
    her = set()
    for c in confs:
        elems = sorted(c)
        for r in range(len(elems) + 1):
            her.update(frozenset(x) for x in combinations(elems, r))
    incompat = [
        frozenset([u, v]) for u, v in combinations(events, 2)
        if not u.startswith(v) and not v.startswith(u)
    ]
    # minimal non-faces of the hereditary closure of size 2
    her_nf2 = [
        f for f in incompat if f not in her
    ]
    return {
        "events": events,
        "confs": confs,
        "maxc": maxc,
        "lit_nf": lit_nf,
        "her": her,
        "incompat": incompat,
        "her_nf2": her_nf2,
    }


def independent_parse_trace(s):
    """Independent parser: read maximal run of 1s, then 0, then n bits."""
    res = []
    pos = 0
    while pos < len(s):
        start = pos
        while pos < len(s) and s[pos] == "1":
            pos += 1
        if pos >= len(s) or s[pos] != "0":
            return None
        n = pos - start
        pos += 1
        if pos + n > len(s):
            return None
        res.append(s[pos:pos + n])
        pos += n
    return res


class TestTreeCensus(unittest.TestCase):
    def test_full_binary_depth3(self):
        nodes = {""}
        for _ in range(3):
            nodes |= {s + b for s in list(nodes) if len(s) < 3 for b in BITS}
        c = tree_census_manual(nodes)
        self.assertEqual(len(c["events"]), 15)
        self.assertEqual(len(c["confs"]), 16)
        self.assertEqual(len(c["maxc"]), 8)
        self.assertEqual({len(x) for x in c["maxc"]}, {4})
        self.assertEqual(len(c["lit_nf"]), 14)
        self.assertEqual({len(f) for f in c["lit_nf"]}, {1})
        self.assertEqual(len(c["her_nf2"]), 71)
        self.assertEqual({len(f) for f in c["her_nf2"]}, {2})
        self.assertEqual(len(c["incompat"]), 71)
        # beta(e) = 1: unique least config containing e
        for e in c["events"]:
            least = {min([y for y in c["confs"] if e in y and y <= x],
                         key=lambda z: len(z))
                     for x in c["confs"] if e in x}
            self.assertEqual(len(least), 1)

    def test_singleton_chain(self):
        nodes = {"", "0", "00", "000"}
        c = tree_census_manual(nodes)
        self.assertEqual(len(c["events"]), 4)
        self.assertEqual(len(c["confs"]), 5)  # empty + 4 chains
        self.assertEqual(len(c["maxc"]), 1)
        self.assertEqual(len(c["lit_nf"]), 3)
        self.assertEqual(len(c["her_nf2"]), 0)

    def test_winskel_disjunctive_cause_beta2(self):
        events = ["0", "1", "2"]
        confs = {frozenset(x) for x in
                 [(), ("0",), ("1",), ("0", "1"), ("0", "2"), ("1", "2")]}
        maxc = maximal(confs)
        self.assertEqual(len(confs), 6)
        self.assertEqual(len(maxc), 3)
        # least configurations containing 2
        least2 = set()
        for x in confs:
            if "2" in x:
                cands = [y for y in confs if "2" in y and y <= x]
                least2.add(min(cands, key=lambda z: len(z)))
        self.assertEqual(least2, {frozenset(["0", "2"]), frozenset(["1", "2"])})
        # beta(0)=beta(1)=1
        for e in ["0", "1"]:
            least = set()
            for x in confs:
                if e in x:
                    cands = [y for y in confs if e in y and y <= x]
                    least.add(min(cands, key=lambda z: len(z)))
            self.assertEqual(len(least), 1)


class TestComplementTree(unittest.TestCase):
    @staticmethod
    def build(S, depth):
        T = set()
        for n in range(depth + 1):
            for bits in product(BITS, repeat=n):
                s = "".join(bits)
                if not any(p in S and S[p] <= n for p in prefixes(s)):
                    T.add(s)
        return T

    def test_identity_and_measures(self):
        cases = [
            ({"00": 1, "01": 1}, 5, Fraction(1, 2)),
            ({"000": 2, "11": 1}, 6, Fraction(5, 8)),
            ({"010": 1, "011": 1, "10": 3}, 6, Fraction(1, 2)),
        ]
        for S, depth, expected_measure in cases:
            T = self.build(S, depth)
            # downward closed
            for s in T:
                for p in prefixes(s):
                    self.assertIn(p, T)
            # semantic paths = strings of length depth avoiding all S prefixes
            sem = set()
            tree_paths = set()
            for bits in product(BITS, repeat=depth):
                p = "".join(bits)
                if not any(p.startswith(t) for t in S):
                    sem.add(p)
                if all(p[:k] in T for k in range(depth + 1)):
                    tree_paths.add(p)
            self.assertEqual(sem, tree_paths)
            # measure of complement
            mu = sum(Fraction(1, 2 ** len(t)) for t in S)
            self.assertEqual(1 - mu, expected_measure)

    def test_dead_end_compactness_phenomenon(self):
        # S = {00, 01} covers [0] but no prefix of 0 is in S
        S = {"00": 1, "01": 1}
        T = self.build(S, 5)
        self.assertIn("0", T)
        self.assertNotIn("00", T)
        self.assertNotIn("01", T)
        # no children of 0 in T
        self.assertNotIn("00", T)
        self.assertNotIn("01", T)
        # no prefix of "0" is in S
        self.assertFalse(any("0".startswith(t) for t in S))
        # semantic paths are exactly those beginning with 1
        sem = {"".join(b) for b in product(BITS, repeat=5)
               if not any("".join(b).startswith(t) for t in S)}
        self.assertEqual(len(sem), 16)
        self.assertTrue(all(p.startswith("1") for p in sem))

    def test_interior_dead_ends_counts(self):
        # independently verify interior/boundary dead-end counts for S1,S3
        def interior_count(S, depth):
            T = self.build(S, depth)
            interior = [s for s in T if len(s) < depth
                        and s + "0" not in T and s + "1" not in T]
            boundary = [s for s in T if len(s) == depth]
            return len(interior), len(boundary)
        self.assertEqual(interior_count({"00": 1, "01": 1}, 5), (1, 16))
        self.assertEqual(interior_count({"010": 1, "011": 1, "10": 3}, 6), (2, 32))


class TestTraceEncoding(unittest.TestCase):
    @staticmethod
    def enc_type(p):
        return "1" * len(p) + "0" + p

    def test_parser_and_injectivity(self):
        for n in range(1, 9):
            seen = set()
            for bits in product(BITS, repeat=n):
                p = "".join(bits)
                tr = "".join(self.enc_type(p[:k]) for k in range(1, n + 1))
                seen.add(tr)
                self.assertEqual(
                    independent_parse_trace(tr),
                    [p[:k] for k in range(1, n + 1)],
                )
                self.assertEqual(len(tr), n * (n + 2))
            self.assertEqual(len(seen), 2 ** n)


class TestGreedyDeadEnd(unittest.TestCase):
    def test_counts_depth3(self):
        depth = 3
        nonroot = [s for n in range(1, depth + 1)
                   for s in ("".join(b) for b in product(BITS, repeat=n))]
        total = 0
        no_dead = 0
        for mask in range(1 << len(nonroot)):
            T = {""}
            for i, s in enumerate(nonroot):
                if (mask >> i) & 1:
                    T.add(s)
            if any(s != "" and s[:-1] not in T for s in T):
                continue
            total += 1
            internal = [s for s in T if len(s) < depth]
            if all((s + "0" in T) or (s + "1" in T) for s in internal):
                no_dead += 1
                # greedy leftmost path
                cur = ""
                for _ in range(depth):
                    if cur + "0" in T:
                        cur += "0"
                    elif cur + "1" in T:
                        cur += "1"
                    else:
                        self.fail("greedy stuck")
                self.assertEqual(len(cur), depth)
                self.assertIn(cur, T)
        self.assertEqual(total, 676)
        self.assertEqual(no_dead, 255)


class TestNormalForm(unittest.TestCase):
    def test_partitions_bell4(self):
        # generate all equivalences on 0..3 via set partitions (Bell(4)=15)
        parts = []

        def rec(i, blocks):
            if i == 4:
                parts.append(tuple(sorted(tuple(sorted(b)) for b in blocks)))
                return
            for j in range(len(blocks)):
                blocks[j].append(i)
                rec(i + 1, blocks)
                blocks[j].pop()
            blocks.append([i])
            rec(i + 1, blocks)
            blocks.pop()

        rec(0, [])
        parts = sorted(set(parts))
        self.assertEqual(len(parts), 15)
        for part in parts:
            eq = {}
            for b in part:
                for x in b:
                    eq[x] = b[0]
            nf = {c: min(x for x in range(4) if eq[x] == eq[c])
                  for c in range(4)}
            for c in range(4):
                self.assertEqual(eq[nf[c]], eq[c])
            for c in range(4):
                for d in range(4):
                    self.assertEqual(eq[c] == eq[d], nf[c] == nf[d])


class TestIntervalParity(unittest.TestCase):
    def test_one_step_invariants(self):
        # t=0 state [(0,0)], next parity bits A={0:0,1:1}, no R hit
        state = [(0, 0)]
        A = {0: 0, 1: 1}
        new = []
        for x in range(1):
            a, b = state[x]
            old = (b - a) % 2
            new.append((a, b + (A[x] - old)))
        a_new = new[0][1] + 2
        new.append((a_new, a_new + (2 - A[1])))
        self.assertEqual(new[0], (0, 0))
        self.assertEqual((new[0][1] - new[0][0]) % 2, A[0])
        self.assertEqual((new[1][1] - new[1][0]) % 2, A[1])
        self.assertGreaterEqual(new[1][0] - new[0][1], 2 - A[0])

    def test_results_json_invariants(self):
        with open(os.path.join(LAB_DIR, "results.json"), encoding="utf-8") as f:
            data = json.load(f)
        self.assertTrue(data["interval_parity_core"]["invariants_ok"])
        self.assertTrue(data["dead_end_greedy"]["greedy_succeeds_on_all_no_dead_end_trees"])
        self.assertTrue(data["trace_encoding"]["parser_ok"])
        self.assertTrue(data["normal_form"]["normal_form_properties_ok"])
        self.assertEqual(data["normal_form"]["partitions_checked"], 15)


if __name__ == "__main__":
    unittest.main(verbosity=2)
