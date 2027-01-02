#!/usr/bin/env python3
"""Unit tests for the W7-C exact lab (stdlib unittest only)."""

from fractions import Fraction as F
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
sys.path.insert(0, LAB)

import experiment as E  # noqa: E402


class TestParity(unittest.TestCase):
    def test_sections_and_cover(self):
        p = E.parity_scenario()
        self.assertEqual(p["global_sections"], 0)
        self.assertEqual(p["forbidden_event_count"], 6)
        self.assertTrue(p["forbidden_cover_all"])
        self.assertEqual(p["violation_min"], 1)
        self.assertEqual(p["violation_max"], 3)

    def test_separators(self):
        p = E.parity_scenario()
        self.assertEqual(p["separator_ell_PAR"]["max_on_X"], 2)
        self.assertEqual(p["separator_ell_PAR"]["value_on_face"], 3)
        self.assertEqual(p["separator_ell_PAR"]["gap"], 1)
        self.assertEqual(p["separator_ell_cover"]["max_on_X"], -1)
        self.assertEqual(p["separator_ell_cover"]["value_on_face"], 0)
        self.assertEqual(p["separator_ell_cover"]["gap"], 1)

    def test_stochastic_comparison(self):
        p = E.parity_scenario()
        self.assertEqual(p["compatible_deterministic_families"], 0)
        self.assertTrue(p["delta_Gamma_empty"])
        self.assertTrue(p["compatible_uniform_distribution_family"])
        self.assertFalse(
            p["comparison_map_DeltaGamma_to_GammaDelta_surjective"])


class TestMermin(unittest.TestCase):
    def test_counts(self):
        m = E.mermin_scenario()
        self.assertEqual(m["global_sections"], 0)
        self.assertEqual(m["forbidden_event_count"], 24)
        self.assertTrue(m["forbidden_cover_all"])
        self.assertEqual(m["violation_min"], 1)
        self.assertEqual(m["violation_max"], 5)

    def test_separator(self):
        m = E.mermin_scenario()
        self.assertEqual(m["separator_ell_M"]["values_on_X"], [-4, 0, 4])
        self.assertEqual(m["separator_ell_M"]["max_on_X"], 4)
        self.assertEqual(m["separator_ell_M"]["value_on_face"], 6)
        self.assertEqual(m["separator_ell_M"]["gap"], 2)


class TestToyTargets(unittest.TestCase):
    def test_gap_and_rank(self):
        t = {x["C"]: x for x in E.toy_targets()["targets"]}
        self.assertEqual(t["{0}"]["tau"], 1)
        self.assertFalse(t["{0}"]["gap_nonempty"])
        self.assertEqual(t["{1/2}"]["tau"], 2)
        self.assertTrue(t["{1/2}"]["gap_nonempty"])
        self.assertIsNone(t["{3/2}"]["tau"])
        self.assertFalse(t["{3/2}"]["gap_nonempty"])
        self.assertEqual(t["[1/2,1]"]["tau"], 1)
        self.assertTrue(t["[1/2,1]"]["gap_nonempty"])
        self.assertEqual(t["[1/3,2/3]"]["tau"], 2)
        self.assertTrue(t["[1/3,2/3]"]["gap_nonempty"])

    def test_separators(self):
        t = {x["C"]: x for x in E.toy_targets()["targets"]}
        self.assertFalse(t["{1/2}"]["strict_separator_exists"])
        self.assertTrue(t["{3/2}"]["strict_separator_exists"])
        self.assertFalse(t["{0}"]["strict_separator_exists"])


class TestKernelCounterexamples(unittest.TestCase):
    def test_square(self):
        s = E.square_example()
        self.assertEqual(s["fixed_point_count"], 16)
        self.assertTrue(s["all_16_subsets_fixed"])
        self.assertTrue(s["C1_exact"])
        self.assertTrue(s["C2_exact"])
        self.assertTrue(s["intersection_gap_nonempty"])
        self.assertEqual(s["int_of_intersection"], [])
        self.assertEqual(s["intersection_C1_C2"], [["1/2", "1/2"]])
        self.assertTrue(s["join_conv_union_is_K"])
        self.assertEqual(s["tau_center"], 2)

    def test_square_diagonal_not_face(self):
        s = E.square_example()
        self.assertFalse(s["C1_is_face_of_K"])
        w = s["C1_fixed_but_not_face_witness"]
        self.assertTrue(w["center_in_K"])
        self.assertTrue(w["center_in_C1"])
        self.assertFalse(w["center_on_K_boundary"])

    def test_collinear_nondistributive(self):
        c = E.collinear_example()
        self.assertEqual(c["closed_subset_count"], 7)
        w = c["nondistributivity_witness"]
        self.assertFalse(w["equal"])
        self.assertEqual(w["b_meet_(a_join_c)"], ["1/2"])
        self.assertEqual(w["(b_meet_a)_join_(b_meet_c)"], [])


class TestSimplexRank(unittest.TestCase):
    def test_rank_attains_every_value(self):
        rows = E.simplex_rank()
        for block in rows:
            d = block["d"]
            ks = [r["k"] for r in block["rows"]]
            taus = [r["min_support"] for r in block["rows"]]
            self.assertEqual(ks, list(range(1, d + 2)))
            self.assertEqual(taus, list(range(1, d + 2)))
            for r in block["rows"]:
                self.assertTrue(r["barycentric_matches"])


class TestOCB(unittest.TestCase):
    def test_validity_and_psd(self):
        o = E.ocb_witness()
        self.assertTrue(o["T1_squared_identity"])
        self.assertTrue(o["T2_squared_identity"])
        self.assertTrue(o["T1_T2_anticommute"])
        self.assertTrue(o["W_OCB_psd_certificate"])
        self.assertTrue(o["W_pinch_psd_certificate"])
        self.assertEqual(o["trace_W_OCB"], {"a": "4", "b": "0"})
        self.assertEqual(o["trace_W_pinch"], {"a": "4", "b": "0"})
        self.assertEqual(o["W_OCB_forbidden_terms"], [])
        self.assertEqual(o["W_pinch_forbidden_terms"], [])
        self.assertTrue(o["W_pinch_terms_in_A_preceq_B"])

    def test_game_values(self):
        o = E.ocb_witness()
        # (2+sqrt2)/4 = 1/2 + (1/4)sqrt2
        self.assertEqual(o["protocol_W_OCB"]["p_succ"],
                         {"a": "1/2", "b": "1/4"})
        # (4+sqrt2)/8 = 1/2 + (1/8)sqrt2
        self.assertEqual(o["protocol_W_pinch"]["p_succ"],
                         {"a": "1/2", "b": "1/8"})
        self.assertTrue(o["p_succ_W_OCB_gt_3_4"])
        self.assertTrue(o["p_succ_W_pinch_le_3_4"])
        self.assertTrue(o["protocol_W_OCB"]["normalized"])
        self.assertTrue(o["protocol_W_pinch"]["normalized"])

    def test_reductions_and_non_saturation(self):
        o = E.ocb_witness()
        self.assertTrue(o["reductions_equal"])
        self.assertTrue(o["same_proper_lab_reductions"])
        self.assertTrue(o["different_causal_status"])
        self.assertEqual(o["reduction_A_W_OCB"], [["II", {"a": "1", "b": "0"}]])
        self.assertEqual(o["reduction_A_W_pinch"], [["II", {"a": "1", "b": "0"}]])
        self.assertEqual(o["reduction_B_W_OCB"], [["II", {"a": "1", "b": "0"}]])
        self.assertEqual(o["reduction_B_W_pinch"], [["II", {"a": "1", "b": "0"}]])


class TestSupportShadow(unittest.TestCase):
    def test_shadow_equality_and_feasibility_difference(self):
        s = E.support_shadow_witness()
        self.assertTrue(s["oriented_support_shadows_equal"])
        self.assertTrue(s["feasible_1_2"])
        self.assertFalse(s["feasible_3_2"])
        self.assertFalse(s["strict_separator_exists_1_2"])
        self.assertTrue(s["strict_separator_exists_3_2"])


class TestResultsFile(unittest.TestCase):
    def test_results_json_present_and_roundtrip(self):
        path = os.path.join(LAB, "results.json")
        self.assertTrue(os.path.isfile(path))
        with open(path, encoding="utf-8") as fh:
            R = json.load(fh)
        self.assertEqual(R["lane"], "W7-C")
        self.assertEqual(R["parity"]["global_sections"], 0)
        self.assertEqual(R["mermin"]["global_sections"], 0)
        self.assertEqual(R["square_kernel"]["fixed_point_count"], 16)
        self.assertTrue(R["ocb_witness"]["reductions_equal"])


if __name__ == "__main__":
    unittest.main()
