import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
sys.path.insert(0, LAB)

import meaningful_lab as L  # noqa: E402


class TestMeaningfulLab(unittest.TestCase):
    def test_model_class_has_all_and_patterns(self):
        self.assertGreater(len(L.MODELS), 100)
        self.assertEqual(L.h_x("00001011", 0), 8)
        self.assertEqual(L.h_x("00001011", 2), 4)

    def test_structured_vs_raw(self):
        self.assertEqual(L.typed_specificity("00001011", 2), 4)
        self.assertEqual(L.naive_mi("00001011", 2), 4)
        self.assertEqual(L.typed_specificity("10110110", 2), 0)
        self.assertEqual(L.naive_mi("10110110", 2), 0)

    def test_duplication_padding_attack(self):
        u = "1011"
        self.assertEqual(L.naive_mi(u + u, 1), 4)          # naive counts redundancy
        self.assertEqual(L.typed_specificity(u, 1, content_len=4), 0)  # typed cancels it

    def test_tower_has_zero_residual(self):
        self.assertEqual(L.h_x("00000000", 10), 0)  # singleton/zero model; residual 0

    def test_turnover_fabric(self):
        b = L.part_b()
        self.assertTrue(b["turnover_non_monotone"])
        self.assertEqual(b["n_branches"], 4)
        self.assertEqual(sorted(set(map(tuple, b["live_counts_per_branch"]))), [(1, 2, 1, 2, 1)])
        self.assertTrue(b["one_token_incomparable"])
        self.assertEqual(b["knockout_module_producer_violations"], 0)
        self.assertEqual(b["n_nonroot_modules"], 5)
        self.assertTrue(b["unique_producer_each_nonroot"])
        self.assertEqual((b["repair_ok"], b["repair_checked"]), (64, 64))
        self.assertFalse(b["full_stage_ambiguity"]["deterministic_record_only_repair"])

    def test_gadget_invariance_and_padding(self):
        c = L.part_c()
        self.assertTrue(c["all_typed_spec_invariant"])
        self.assertEqual(c["padding_attack"]["g1_all_padded_raw_naive_mi"], [1])
        self.assertEqual(c["padding_attack"]["g2_all_padded_raw_naive_mi"], [2])
        self.assertEqual(c["padding_attack"]["g1_all_typed_spec_ext_alpha"], [0])
        self.assertEqual(c["padding_attack"]["g2_all_typed_spec_ext_alpha"], [0])

    def test_producer_and_checker_run(self):
        out = os.path.join(LAB, "results.json")
        r = subprocess.run([sys.executable, os.path.join(LAB, "meaningful_lab.py"), out],
                           cwd=LAB, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("all_checks_pass=True", r.stdout)
        r2 = subprocess.run([sys.executable, os.path.join(LAB, "check_meaningful.py"), out],
                            cwd=LAB, capture_output=True, text=True)
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        self.assertIn("INDEPENDENT CHECK PASSED", r2.stdout)


if __name__ == "__main__":
    unittest.main()
