#!/usr/bin/env python3
"""Unittest checks for W7-G lab (stdlib only, independent of the producer).

Run from repo root:
  python3 -m unittest experiments/computation_as_spacetime/wave7/W7_G_coding_hardening/tests/test_w7g_coding_hardening.py -v
"""
import hashlib
import json
import math
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
sys.path.insert(0, LAB)
import independent_check as ic  # noqa: E402


class TestW7GCodingHardening(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(LAB, "results.json")) as fh:
            cls.res = json.load(fh)

    def test_r2_f4_exact_rows(self):
        r2 = self.res["coding"]["r2_f4"]
        expected_exact = {1: 4, 2: 6, 3: 7, 4: 7, 5: 7, 6: 7, 7: 7, 8: 7,
                          9: 8, 10: 8, 11: 8, 13: 9, 14: 9}
        for n, r in expected_exact.items():
            rec = r2[str(n)]
            self.assertEqual(rec["kind"], "exact")
            self.assertEqual(rec["r"], r)
        self.assertEqual(r2["12"]["kind"], "interval")
        self.assertEqual((r2["12"]["r_possible_lower"], r2["12"]["r_guaranteed_upper"]), (8, 9))
        for n in (15, 16, 17):
            self.assertEqual((r2[str(n)]["r_possible_lower"], r2[str(n)]["r_guaranteed_upper"]), (9, 10))

    def test_r2_f5_parity_and_f6_values(self):
        r4 = self.res["coding"]["r2_f4"]
        r5 = self.res["coding"]["r2_f5"]
        for n in range(1, 18):
            if r4[str(n)]["kind"] == "exact":
                self.assertEqual(r5[str(n)]["r"], r4[str(n)]["r"] + 1)
        r6 = self.res["coding"]["r2_f6"]
        for n in range(1, 13):
            self.assertEqual(r6[str(n)]["kind"], "exact_database_record")
        self.assertEqual(r6["1"]["r"], 6)
        self.assertEqual(r6["2"]["r"], 9)
        for n in (3, 4, 5):
            self.assertEqual(r6[str(n)]["r"], 10)
        for n in range(6, 13):
            self.assertEqual(r6[str(n)]["r"], 11)
        self.assertEqual((r6["13"]["r_possible_lower"], r6["13"]["r_guaranteed_upper"]), (12, 13))

    def test_linear_nonlinear_separations(self):
        rel = self.res["coding"]["linear_vs_nonlinear"]
        for n in (5, 6, 7, 8, 10, 11):
            self.assertEqual(rel[str(n)]["relation"], "nonlinear_strictly_better", n)
        for n in (1, 2, 3, 4, 9, 13, 14):
            self.assertEqual(rel[str(n)]["relation"], "equal", n)
        for n in (12, 15, 16):
            self.assertEqual(rel[str(n)]["relation"], "undetermined_r2_interval", n)

    def test_hamming_plotkin_bounds(self):
        r2 = self.res["coding"]["r2_f4"]
        for n in range(1, 18):
            lb = r2[str(n)]["lower_bounds"]
            self.assertLessEqual(lb["hamming_lower"], r2[str(n)]["r_possible_lower"])
            self.assertLessEqual(lb["plotkin_lower"], r2[str(n)]["r_possible_lower"])
            # exact recomputation for Hamming at r-1 exclusion where applicable
            r = r2[str(n)]["r_possible_lower"]
            if lb["hamming_lower"] == r and r > 0:
                m = n + r - 1
                self.assertGreater((1 << n) * ic.v2_ball(m, 2), 1 << m)
            if lb["hamming_lower"] > 0:
                h = lb["hamming_lower"]
                self.assertLessEqual((1 << n) * ic.v2_ball(n + h, 2), 1 << (n + h))

    def test_nr_and_derived_codes(self):
        nr = ic.nr_code()
        self.assertEqual(len(nr), 256)
        self.assertEqual(ic.min_dist(nr), 6)
        self.assertEqual(ic.code_hash(nr), self.res["coding"]["explicit_codes"]["NR"]["derived"]["NR_16_256_6"]["hash"])
        p15 = ic.punct(nr)
        s14 = ic.shorten(p15)
        s13 = ic.shorten(s14)
        s12 = ic.shorten(s13)
        self.assertEqual((len(p15), ic.min_dist(p15)), (256, 5))
        self.assertEqual((len(s14), ic.min_dist(s14)), (128, 5))
        self.assertEqual((len(s13), ic.min_dist(s13)), (64, 5))
        self.assertEqual((len(s12), ic.min_dist(s12)), (32, 5))

    def test_qr_codes(self):
        cyc, ext = ic.qr_code()
        self.assertEqual((len(cyc), ic.min_dist(cyc)), (512, 5))
        self.assertEqual((len(ext), ic.min_dist(ext)), (512, 6))
        self.assertEqual(ic.code_hash(cyc), self.res["coding"]["explicit_codes"]["QR"]["derived"]["QR_17_9_5"]["hash"])
        self.assertEqual(ic.code_hash(ext), self.res["coding"]["explicit_codes"]["QR"]["derived"]["QR_ext_18_9_6"]["hash"])

    def test_n2_formula_spot_values(self):
        # recompute the balanced linear [m,2,d] construction on a sample
        for f in (0, 1, 2, 3, 4, 5, 6, 7, 10, 25, 100):
            d = f + 1
            if d % 2 == 0:
                x = y = z = d // 2
            else:
                x = (d + 1) // 2
                y = (d + 1) // 2
                z = (d - 1) // 2
            wts = [x + z, y + z, x + y]
            m = x + y + z
            self.assertGreaterEqual(min(wts), d)
            self.assertEqual(m, ic.ceil_div(3 * d, 2))
            r_expected = 0 if f == 0 else ic.ceil_div(3 * f - 1, 2)
            self.assertEqual(m - 2, r_expected)

    def test_clique_gap_small(self):
        for s in (3, 4, 5):
            for f in (2, 3):
                if f + 1 > s:
                    continue
                words = [tuple((mask >> i) & 1 for i in range(s)) for mask in range(1 << s)]
                for i, x in enumerate(words):
                    for y in words[i + 1:]:
                        safe = abs(sum(x) - sum(y)) >= f + 1
                        conf = ic.conflict(x, y, s, f)
                        self.assertNotEqual(safe, conf, (s, f, x, y))

    def test_rule_hashes_and_persistence(self):
        rules = self.res["repeated_faults"]["rules"]
        for arity in (3, 4, 5, 6):
            rec = rules[f"rule_C_arity{arity}"]
            self.assertEqual(rec["sha256"], ic.truth_hash_C(arity))
            self.assertTrue(rec["symmetric"] and rec["bits_persist"] and rec["inert_persists"])
        self.assertEqual(rules["rule_T2_arity3"]["sha256"], rules["rule_C_arity3"]["sha256"])

    def test_threshold_summary(self):
        tf = self.res["repeated_faults"]["threshold_isolated"]
        self.assertTrue(all(r["ok"] for r in tf))
        self.assertEqual(len(tf), 45)
        tc = self.res["repeated_faults"]["threshold_carrier"]
        self.assertTrue(all(r["ok"] for r in tc))
        self.assertEqual(len(tc), 9)
        cb = self.res["repeated_faults"]["count_blind_necessity"]
        self.assertEqual(len(cb), 20)
        self.assertTrue(all(r["conflict"] for r in cb))

    def test_campaigns_and_structural(self):
        self.assertTrue(all(v["ok"] for v in self.res["repeated_faults"]["campaigns"].values()))
        self.assertEqual(len(self.res["repeated_faults"]["campaigns"]), 16)
        sc = self.res["coding"]["local_coding"]["structural_cores"]
        self.assertTrue(sc["f3_torus4x4"]["core_equals_blocks"])
        self.assertTrue(sc["f4_torus4x4"]["core_equals_blocks"])
        self.assertFalse(sc["f2_cycle16"]["core_contains_only_blocks"])
        local = self.res["repeated_faults"]["rule_C_local_closure"]
        self.assertTrue(all(x["ok"] for x in local))
        self.assertEqual([x["V"] for x in local], [12, 16, 20])

    def test_producer_deterministic(self):
        p = os.path.join(LAB, "w7g_coding_hardening.py")
        rj = os.path.join(LAB, "results.json")
        with open(rj, "rb") as fh:
            before = fh.read()
        subprocess.run([sys.executable, p], check=True, stdout=subprocess.DEVNULL)
        with open(rj, "rb") as fh:
            after = fh.read()
        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
