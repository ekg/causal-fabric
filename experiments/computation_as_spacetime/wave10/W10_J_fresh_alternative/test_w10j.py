#!/usr/bin/env python3
"""Unit tests for W10-J fresh-alternative finite lab (stdlib unittest)."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


class TestW10J(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lab = subprocess.run(
            [sys.executable, str(HERE / "w10j_lab.py")],
            capture_output=True, text=True, check=True, cwd=str(HERE),
        )
        cls.check = subprocess.run(
            [sys.executable, str(HERE / "independent_check.py")],
            capture_output=True, text=True, cwd=str(HERE),
        )
        cls.res = json.loads((HERE / "results.json").read_text(encoding="utf-8"))

    def test_independent_check_passes(self):
        self.assertEqual(self.check.returncode, 0, self.check.stderr)
        out = json.loads(self.check.stdout)
        self.assertTrue(out["ok"])
        self.assertEqual(out["checks_passed"], out["checks_total"])

    def test_role_capacity(self):
        rc = self.res["role_capacity"]
        self.assertEqual(rc["1"]["n_functions"], 4)
        self.assertEqual(rc["1"]["max_min_depth"], 2)
        self.assertEqual(rc["2"]["n_functions"], 16)
        self.assertEqual(rc["2"]["missing_count"], 0)
        self.assertEqual(rc["2"]["max_min_depth"], 3)
        self.assertEqual(rc["2"]["essential_variable_counts"]["0,1"], 10)
        self.assertEqual(rc["3"]["n_functions"], 256)

    def test_presentation_swap(self):
        sw = self.res["presentation_swap"]
        self.assertTrue(sw["same_completed_fabric"])
        self.assertEqual(sw["P1_support_size"], 1)
        self.assertEqual(sw["P2_support_size"], 3)
        self.assertEqual(sw["min_support"], 1)

    def test_min_support_is_sources(self):
        p = self.res["presentations_3node"]
        self.assertEqual(p["min_support_counts"], {"1": 24, "2": 32, "3": 8})
        self.assertEqual(p["n_distinct_completed_labelled_fabrics"], 64)
        self.assertEqual(p["total_presentations"], 216)

    def test_repair_boundary(self):
        rb = self.res["repair_boundary"]
        self.assertEqual(rb["F1_target"], 1)
        self.assertEqual(rb["F2_target"], 0)
        self.assertTrue(rb["no_uniform_deterministic_repair"])
        self.assertEqual(rb["candidates_matching_both_targets"], [])
        self.assertTrue(rb["positive_control_succeeds"])

    def test_syntactic_vs_semantic(self):
        ch = self.res["syntactic_vs_semantic"]
        self.assertEqual(ch["n_events"], 4)
        self.assertEqual(ch["n_distinct_roles"], 2)
        self.assertEqual(ch["role_cap_b1"], 4)


if __name__ == "__main__":
    unittest.main()
