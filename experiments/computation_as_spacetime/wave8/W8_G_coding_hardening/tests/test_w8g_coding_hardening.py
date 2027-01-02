import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

import w8g_coding_hardening as w  # noqa: E402


class TestW8G(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bases = w.Bases()

    def test_base_parameters(self):
        b = self.bases
        self.assertEqual(b.base_params["H20_rows19_d10"], (20, 19, 10))
        self.assertEqual(b.base_params["H24_rows23_d12"], (24, 23, 12))
        self.assertEqual(b.base_params["H28_rows27_d14"], (28, 27, 14))
        self.assertEqual(b.base_params["p18_select16"], (16, 18, 9))
        self.assertEqual(b.base_params["w1035"], (8, 10, 5))
        self.assertEqual(b.base_params["w157"], (32, 15, 7))
        self.assertEqual(b.base_params["nadler"], (32, 12, 5))

    def test_exact_n3_samples(self):
        b = self.bases
        for f in range(0, 17):
            words, length, d = b.build_exact(3, f)
            self.assertEqual(length, w.expected_m(3, f))
            self.assertGreaterEqual(w.dmin(words), f + 1)

    def test_exact_n4_samples(self):
        b = self.bases
        for f in range(0, 17):
            words, length, d = b.build_exact(4, f)
            self.assertEqual(length, w.expected_m(4, f))
            self.assertGreaterEqual(w.dmin(words), f + 1)

    def test_exact_n5_exact_residues_and_small(self):
        b = self.bases
        for f in [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 22, 23]:
            res = b.build_exact(5, f)
            self.assertIsNotNone(res)
            words, length, d = res
            self.assertEqual(length, w.expected_m(5, f))
            self.assertGreaterEqual(w.dmin(words), f + 1)

    def test_brackets_new_rows(self):
        out4, out6 = w.coding_brackets()
        self.assertEqual((out4["12"]["lo"], out4["12"]["hi"]), (8, 9))
        self.assertEqual((out4["17"]["lo"], out4["17"]["hi"]), (9, 10))
        self.assertEqual((out4["23"]["lo"], out4["23"]["hi"]), (10, 10))
        self.assertEqual((out4["29"]["lo"], out4["29"]["hi"]), (10, 11))
        self.assertEqual((out6["13"]["lo"], out6["13"]["hi"]), (12, 13))
        self.assertEqual((out6["15"]["lo"], out6["15"]["hi"]), (13, 14))
        self.assertEqual((out6["17"]["lo"], out6["17"]["hi"]), (13, 14))

    def test_countblind_interval_predicate(self):
        for f in range(1, 5):
            for m in range(f + 1, f + 5):
                block = set(range(m - f, m))
                for t in range(0, 2 * (f + m) + 1):
                    J = set(range(max(0, t - f + 1), t + 1))
                    pred = t <= m - f - 1 or t >= m + f - 1
                    self.assertEqual(not pred, bool(J & block))

    def test_repeated_fault_bridge_rules(self):
        adj, blocks = w.build_f1_bridge_cycle()
        self.assertIsNone(w.check_carrier(adj, blocks, 1, w.rule_R1)["fail"])
        adj, blocks = w.build_f2_bridge_k4()
        self.assertIsNone(w.check_carrier(adj, blocks, 2, w.rule_C2)["fail"])
        self.assertIsNotNone(w.check_carrier(adj, blocks, 2, w.rule_W7C)["fail"])
        adj, blocks = w.build_f3_bridge_two_blocks()
        self.assertIsNone(w.check_carrier(adj, blocks, 3, w.rule_C2)["fail"])

    def test_countblind_high_arity(self):
        for f in (2, 3):
            adj, blocks, c = w.build_higharity_countblind(f)
            self.assertEqual(len(adj[c]), 2 * (f + 1))
            res = w.check_carrier(adj, blocks, f, w.make_countblind_rule(f + 1, f))
            self.assertIsNone(res["fail"])

    def test_parity_1slr(self):
        for s in range(3, 7):
            self.assertTrue(w.parity_1slr_check(s)["ok"])

    def test_hypercube_uniqueness(self):
        for m in (2, 3, 4):
            r = w.max_codes_hypercube_unique(m)
            self.assertEqual(r["max_codes"], 2)
            self.assertEqual(r["parity_classes"], 2)

    def test_dual_identity_and_rate_bounds(self):
        for rec in w.dual_identity_checks():
            self.assertTrue(rec["identity"])
        for rec in w.rate_bound_checks():
            self.assertTrue(rec["strictly_below_1"])


if __name__ == "__main__":
    unittest.main()
