#!/usr/bin/env python3
"""Stdlib unittests for W11-C lab (run from this directory or via unittest path)."""

import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))


class TestW11C(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results_path = os.path.join(HERE, "results.json")
        with open(cls.results_path) as f:
            cls.R = json.load(f)

    def test_closure_counts_and_recurrence(self):
        self.assertEqual(self.R["closure_counts_by_size"], [1, 2, 6, 22, 90])
        self.assertEqual(self.R["closure_counts_by_size"], self.R["recurrence_counts_by_size"])
        self.assertTrue(self.R["counts_match_recurrence"])
        self.assertEqual(self.R["total_terms_up_to_N"], 121)

    def test_closure_state_reachable_from_seed(self):
        cs = self.R["closure_state_from_seed"]
        self.assertTrue(cs["all_types_present"])
        self.assertEqual(cs["leaf_multiplicity"], 2)
        self.assertEqual(cs["total_tokens"], 2 + cs["firings"])

    def test_profile_caps_and_exact_counts(self):
        q = self.R["profile_cap_values"]
        self.assertEqual(q, [1, 3, 13, 183, 33673, 1133904603])
        rows = self.R["profile_rows"]
        self.assertEqual([r["distinct_profiles"] for r in rows], [1, 3, 13, 67, 121, 121])
        for r in rows:
            self.assertTrue(r["cap_holds"])
            self.assertLessEqual(r["distinct_profiles"], r["cap_q_b"])
        self.assertEqual(rows[1]["distinct_profiles"], q[1])
        self.assertEqual(rows[2]["distinct_profiles"], q[2])

    def test_witness_pairs_new_distinctions(self):
        for row in self.R["witness_pairs"]:
            self.assertTrue(row["in_closure"])
            self.assertTrue(row["trunc_b_equal"])
            self.assertTrue(row["trunc_b_plus_1_different"])
            self.assertEqual(row["min_distinguishing_budget"], row["b"] + 1)
            self.assertEqual(row["size_u"], row["b"])
            self.assertEqual(row["size_v"], row["b"] + 1)

    def test_repair(self):
        self.assertTrue(self.R["repair_N4_plan"]["all_repaired"])
        self.assertEqual(self.R["repair_N4_plan"]["failures"], [])
        self.assertEqual(self.R["repair_N4_plan"]["terms_checked"], 121)
        self.assertTrue(self.R["repair_N2_bfs"]["all_reachable"])
        self.assertTrue(all(r["reachable"] for r in self.R["repair_N2_bfs"]["rows"]))

    def test_external_control_and_digest(self):
        ec = self.R["external_control"]
        self.assertTrue(ec["endogenous_derivability"])
        self.assertFalse(ec["closure_has_external_atom"])
        self.assertEqual(ec["fresh_atoms_found_in_closure"], [])
        # independent checker must pass
        out = subprocess.run(
            [sys.executable, os.path.join(HERE, "check_w11c.py"), self.results_path],
            capture_output=True, text=True, timeout=120,
        )
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn("ALL W11-C INDEPENDENT CHECKS PASSED", out.stdout)


if __name__ == "__main__":
    unittest.main()
