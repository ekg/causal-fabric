#!/usr/bin/env python3
"""Independent checker for W6-B finite computations.

Recomputes finite windows/completions/toy facts from definitions WITHOUT importing the
producer, then cross-checks results.json.  Stdlib only; deterministic.

Run:  python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
RESULTS = os.path.join(BASE, "results.json")
PRODUCER = os.path.join(BASE, "w6b_cofinal.py")


def rd():
    with open(RESULTS) as f:
        return json.load(f)


def bits_of(x):
    return [i for i in range(x.bit_length()) if (x >> i) & 1]


def subset(a, b):
    return (a & ~b) == 0


def strict(a, b):
    return a != b and subset(a, b)


def longest_chain(fam):
    fam = sorted(set(fam), key=lambda x: (bin(x).count("1"), x))
    dp = {}
    best = 0
    for i, x in enumerate(fam):
        dp[x] = 1
        for y in fam[:i]:
            if strict(y, x):
                dp[x] = max(dp[x], dp[y] + 1)
        best = max(best, dp[x])
    return best


def Dn_mask(n, N):
    out = 0
    step = 1 << n
    for m in range(1, N):
        if m % step == 0 and ((m // step) & 1) == 1:
            out |= 1 << m
    return out


def o2_window(N, K):
    full = (1 << N) - 1
    fam = {0, full}
    A = {}
    for n in range(K):
        base = (1 << (n + 1)) - 1
        a = base | Dn_mask(n, N)
        A[n] = a
        fam.add(a)
    return fam, A, full


class TestFiniteWindows(unittest.TestCase):
    def test_o2_disjoint_tail_window(self):
        r = rd()["finite_window_diagnostics"]["O2_disjoint_tail_incomparability"]
        N, K = 48, 6
        fam, A, full = o2_window(N, K)
        self.assertEqual(len(fam), 8)
        for n in range(K):
            for m in range(K):
                if n < m:
                    self.assertFalse(subset(A[n], A[m]), (n, m))
                    self.assertFalse(subset(A[m], A[n]), (n, m))
        # FPA on subsets of [0,4]
        for F in range(1 << 5):
            self.assertTrue(
                any(subset(F, A[n]) and A[n] != full for n in range(K)),
                F,
            )
        lc = longest_chain(fam)
        self.assertEqual(lc, 3)
        self.assertFalse(lc >= 4)
        # cross-check json
        self.assertEqual(r["N"], N)
        self.assertEqual(r["K"], K)
        self.assertEqual(r["family_size"], len(fam))
        self.assertTrue(r["pairwise_incomparable_all"])
        self.assertEqual(r["incomparable_pair_count"], 15)
        self.assertTrue(r["fpa_holds_on_0_4"])
        self.assertEqual(r["longest_strict_chain_cardinality"], lc)
        self.assertFalse(r["has_4_element_strict_chain"])
        for n in range(K):
            self.assertEqual(r["A_masks"][str(n)], A[n])
        # small window minimal forbidden patterns
        fs, As, fulls = o2_window(6, 3)
        self.assertEqual(len(fs), 5)
        mfp = recompute_minimal_forbidden(fs, 6)
        self.assertEqual(len(mfp), 19)
        counts = {str(k): 0 for k in range(1, 7)}
        for ones, zeros in mfp:
            k = bin(ones | zeros).count("1")
            counts[str(k)] += 1
        self.assertEqual(counts, {"2": 13, "3": 6, "1": 0, "4": 0, "5": 0, "6": 0})
        self.assertEqual(r["small_window"]["minimal_forbidden_pattern_count"], 19)
        self.assertEqual(r["small_window"]["by_literal_count"], counts)

    def test_e7_top_jump(self):
        r = rd()["finite_window_diagnostics"]["E7_top_jump"]
        N = 6
        full = (1 << N) - 1
        fam = {0, full}
        self.assertEqual(longest_chain(fam), 2)
        # no proper member contains the singleton {0}
        self.assertFalse(any(subset(1, x) and x != full and x != 1 for x in fam))
        self.assertEqual(r["longest_strict_chain_cardinality"], 2)
        self.assertTrue(r["fpa_fails_for_singleton"])

    def test_pfin_window(self):
        r = rd()["finite_window_diagnostics"]["P_fin_chain_window"]
        N = 6
        full = (1 << N) - 1
        fam = set(range(full + 1))
        chain = [(1 << (n + 1)) - 1 for n in range(N)]
        self.assertTrue(all(strict(chain[i], chain[i + 1]) for i in range(N - 1)))
        self.assertEqual(chain[-1], full)
        self.assertEqual(longest_chain(fam), N + 1)
        self.assertEqual(r["family_size"], 64)
        self.assertTrue(r["chain_strict"])
        self.assertTrue(r["chain_union_equals_window"])
        self.assertEqual(r["longest_strict_chain_cardinality"], N + 1)


def recompute_minimal_forbidden(fam, n):
    fam = list(set(fam))

    def ext(ones, zeros):
        return any((x & ones) == ones and (x & zeros) == 0 for x in fam)

    out = []
    for assign in product((0, 1, 2), repeat=n):
        ones = zeros = 0
        for i, a in enumerate(assign):
            if a == 1:
                ones |= 1 << i
            elif a == 2:
                zeros |= 1 << i
        if ext(ones, zeros):
            continue
        is_min = True
        for b in bits_of(ones | zeros):
            bit = 1 << b
            if ones & bit:
                if not ext(ones ^ bit, zeros):
                    is_min = False
                    break
            else:
                if not ext(ones, zeros ^ bit):
                    is_min = False
                    break
        if is_min:
            out.append((ones, zeros))
    return out


class TestFiniteDatums(unittest.TestCase):
    def build_datums(self, max_events=2):
        out = []
        for n in range(max_events + 1):
            full = (1 << n) - 1
            subsets_ = list(range(full + 1))
            for choice in product((0, 1), repeat=len(subsets_)):
                out.append((n, [subsets_[i] for i, c in enumerate(choice) if c]))
        return out

    def test_datums_count_and_completions(self):
        r = rd()["no_finite_certificate_enumeration"]
        datums = self.build_datums(2)
        self.assertEqual(len(datums), 22)
        self.assertEqual(r["num_datums_size_le_2"], 22)
        self.assertTrue(r["expected_num_datums"] == 22)
        # chain completion and incomparable completion, independently
        M = 16
        for n0, T0 in datums:
            N = n0 + M
            full = (1 << N) - 1
            E0 = (1 << n0) - 1
            # chain completion
            fam = set(range(1 << n0))
            chain = []
            for k in range(M + 1):
                h = E0
                for i in range(k):
                    h |= 1 << (n0 + i)
                chain.append(h)
            fam |= set(chain) | {full}
            self.assertTrue(all(t in fam for t in T0))
            self.assertEqual(chain[0], E0)
            self.assertEqual(chain[-1], full)
            for i in range(M):
                self.assertTrue(strict(chain[i], chain[i + 1]))
            # incomparable completion
            fam_a, A, fullA = o2_window(M, min(5, max(1, M - 2)))
            fam_E = set(range(1 << n0))
            fam_A = {a << n0 for a in fam_a}
            fam_ic = fam_E | fam_A
            self.assertTrue(all(t in fam_ic for t in T0))
            for x in fam_ic:
                left = x & E0
                right = x >> n0
                self.assertFalse(left != 0 and right != 0)
            self.assertEqual(longest_chain(fam_ic), 3)
        self.assertTrue(r["chain_completion_realizes_all_datums"])
        self.assertTrue(r["incomp_completion_realizes_all_datums"])
        self.assertTrue(r["incomp_completion_no_member_meets_both_components"])
        self.assertEqual(r["incomp_completion_longest_chain_values"], [3])


class TestToyMachine(unittest.TestCase):
    def test_kraft_and_counting(self):
        r = rd()["mlr_toy_checks"]
        cws = ["1" * i + "0" for i in range(8)]
        self.assertTrue(
            all(not (i != j and b.startswith(a)) for i, a in enumerate(cws) for j, b in enumerate(cws))
        )
        kraft = sum(Fraction(1, 1 << len(c)) for c in cws)
        self.assertEqual(kraft, Fraction(1) - Fraction(1, 256))
        self.assertEqual(r["prefix_machine"]["kraft_sum"], str(kraft))
        self.assertTrue(r["prefix_machine"]["prefix_free"])
        for m in range(1, 9):
            cnt = sum(1 for c in cws if len(c) <= m)
            self.assertLessEqual(cnt, 2 ** m)

    def test_rk_toy_tree(self):
        r = rd()["mlr_toy_checks"]["rk_tree"]
        N, K = 6, 8
        special = {format(i, "0{}b".format(N)): 2 for i in range(K)}

        def Ktoy(s):
            return special.get(s, len(s))

        def in_tree(s, k):
            return all(Ktoy(s[:m]) >= m - k for m in range(len(s) + 1))

        all_s = []
        for ln in range(N + 1):
            for i in range(1 << ln):
                all_s.append(format(i, "0{}b".format(ln)) if ln else "")
        for k in range(N + 1):
            S = {s for s in all_s if in_tree(s, k)}
            self.assertTrue(all(s[:m] in S for s in S for m in range(len(s))))
            self.assertEqual(r["trees"][str(k)]["size"], len(S))
        self.assertEqual(r["trees"]["0"]["size"], 119)
        self.assertEqual(r["trees"]["0"]["n_leaves"], 56)
        self.assertEqual(r["trees"]["4"]["size"], 127)
        self.assertEqual(r["trees"]["4"]["n_leaves"], 64)
        self.assertTrue(r["all_prefix_closed"])
        self.assertTrue(r["monotone_in_k"])
        self.assertTrue(r["nonempty_k_equals_N"])


class TestSeparationAndDeterminism(unittest.TestCase):
    def test_separation_consistency(self):
        tab = rd()["separation_table"]
        self.assertTrue(tab["consistent"])
        names = [row["name"] for row in tab["rows"]]
        self.assertEqual(
            names,
            [
                "W7_preprogrammed_chain",
                "C4_free_binary_tree",
                "E_T_Kleene_tree",
                "E_Rc_ML_random_tree",
                "W8_oracle_chain",
            ],
        )
        for row in tab["rows"]:
            if row["has_computable_cofinal_chain"]:
                self.assertFalse(row["all_cofinal_noncomputable"])
            if row["all_cofinal_ML_random"] is True:
                self.assertTrue(row["all_cofinal_noncomputable"])
        by = {row["name"]: row for row in tab["rows"]}
        self.assertTrue(by["E_Rc_ML_random_tree"]["effective_presentable"])
        self.assertFalse(by["E_Rc_ML_random_tree"]["has_computable_cofinal_chain"])
        self.assertTrue(by["E_Rc_ML_random_tree"]["all_cofinal_ML_random"])
        self.assertFalse(by["W8_oracle_chain"]["effective_presentable"])

    def test_symbolic_claims_present(self):
        ids = [c["id"] for c in rd()["symbolic_claims"]]
        for need in (
            "Thm1",
            "Thm2",
            "Thm2_Cor_effective",
            "Thm3",
            "Prop4_obstructions",
            "Thm5_no_finite_certificate",
            "Thm6_MLR_positive",
            "Thm7_separation",
            "Thm8_finite_observable_no_go",
        ):
            self.assertIn(need, ids)

    def test_all_checks_true(self):
        r = rd()
        self.assertTrue(r["all_checks_pass"])
        for k, v in r["checks"].items():
            self.assertTrue(v, k)

    def test_producer_deterministic_and_hash(self):
        with tempfile.TemporaryDirectory() as td:
            out = os.path.join(td, "results.json")
            subprocess.run(
                [sys.executable, PRODUCER, "--out", out],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            with open(out, "rb") as f:
                new = f.read()
            with open(RESULTS, "rb") as f:
                old = f.read()
            self.assertEqual(new, old)
            digest = hashlib.sha256(old).hexdigest()
            with open(RESULTS + ".sha256") as f:
                side = f.read().split()[0]
            self.assertEqual(side, digest)


if __name__ == "__main__":
    unittest.main()
