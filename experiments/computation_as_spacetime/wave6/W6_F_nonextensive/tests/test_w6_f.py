#!/usr/bin/env python3
"""Stdlib unittest checks for W6-F exact witnesses."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import unittest
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAB = HERE.parent


def load_experiment():
    spec = importlib.util.spec_from_file_location("w6f_experiment", LAB / "experiment.py")
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


class W6FTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exp = load_experiment()
        cls.res = cls.exp.build_results()

    def test_parity_face_obstruction(self):
        p = self.res["parity_face_CTX"]
        self.assertEqual(p["num_global_sections"], 0)
        self.assertEqual(p["num_forbidden_local_events"], 6)
        self.assertGreaterEqual(p["forbidden_cover_min_violations"], 1)
        self.assertEqual(p["separator_max_on_global_diracs"], 2)
        self.assertEqual(p["separator_min_on_face_product"], 3)
        self.assertEqual(p["strict_gap"], 1)

    def test_mermin_face_obstruction(self):
        m = self.res["mermin_face_CTX"]
        self.assertEqual(m["num_global_sections"], 0)
        self.assertEqual(m["num_forbidden_local_events"], 24)
        self.assertGreaterEqual(m["forbidden_cover_min_violations"], 1)
        self.assertEqual(m["separator_max_on_global_diracs"], 4)
        self.assertEqual(m["separator_value_on_face_product"], 6)
        self.assertEqual(m["strict_gap"], 2)
        self.assertEqual(m["separator_coefficients"]["C3"], -1)

    def test_mermin_global_value_support(self):
        # Actual enumeration: ell takes only -4, 0, 4 on all 512 assignments.
        m = self.res["mermin_face_CTX"]
        self.assertEqual(m["global_value_set"], [-4, 0, 4])

    def test_toy_fiber_convexification_gap(self):
        t = self.res["toy_fiber_gap"]
        self.assertEqual(t["mean_of_half_mix"], "1/2")
        self.assertFalse(t["dirac_feasible_for_w_in"])
        self.assertTrue(t["separator_valid_for_w_out"])
        self.assertEqual(t["max_y_times_aX"], "1/1")
        self.assertEqual(t["y_times_w_out"], "3/2")

    def test_bw_edet1_validity(self):
        b = self.res["bw_fiber_CNS"]
        self.assertTrue(b["eq98_match"])
        self.assertTrue(b["logically_consistent_all_local_ops"])
        self.assertTrue(b["direct_total_probability_all_ones"])
        self.assertEqual(b["matrix_column_sums"], [1] * 8)
        self.assertEqual(b["game_functional_Edet1"], "1/1")

    def test_bw_total_order_separator(self):
        b = self.res["bw_fiber_CNS"]
        self.assertEqual(b["num_total_order_deterministic_envs"], 488)
        self.assertEqual(b["max_game_functional_on_total_order_envs"], "5/8")
        self.assertEqual(b["separator_gap"], "3/8")
        self.assertFalse(b["order_set_contains_Edet1"])
        self.assertTrue(b["all_total_order_envs_logically_consistent"])

    def test_common_separator_schema(self):
        cs = self.res["common_schema"]
        self.assertLess(cs["parity"]["max"], cs["parity"]["min"])
        self.assertLess(cs["mermin"]["max"], cs["mermin"]["min"])
        self.assertLess(Fraction(cs["bw"]["max"]), Fraction(cs["bw"]["min"]))
        self.assertLess(Fraction(cs["toy_infeasible"]["max"]),
                        Fraction(cs["toy_infeasible"]["min"]))

    def test_independent_checker(self):
        proc = subprocess.run(
            [sys.executable, str(LAB / "check.py")],
            capture_output=True,
            text=True,
            timeout=120,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)
        self.assertIn("CHECK OK", proc.stdout)


if __name__ == "__main__":
    unittest.main()
