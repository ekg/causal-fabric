#!/usr/bin/env python3
"""Unit tests for the W8-D exact lab (stdlib unittest only)."""

from fractions import Fraction as F
import json
import os
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(os.path.dirname(HERE), "results.json")


def load():
    with open(RESULTS, encoding="utf-8") as fh:
        return json.load(fh)


def q(obj):
    return (F(obj["a"]), F(obj["b"]))


class TestW8D(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = load()

    def test_required_top_level_keys(self):
        for key in [
            "parity", "mermin", "chsh_same_support_pair",
            "toy_realization_polytopes", "face_target_semiring",
            "ocb_pinch_witness", "P_R_functor_morphism_check", "arithmetic",
        ]:
            self.assertIn(key, self.r)

    def test_no_float_values(self):
        def walk(x):
            self.assertNotIsInstance(x, float)
            if isinstance(x, dict):
                for v in x.values():
                    walk(v)
            elif isinstance(x, list):
                for v in x:
                    walk(v)
        walk(self.r)

    def test_parity(self):
        p = self.r["parity"]
        self.assertEqual(p["n_valuations"], 8)
        self.assertEqual(p["global_sections"], 0)
        self.assertEqual(p["forbidden_events"], 6)
        self.assertEqual(p["ell_PAR_values_on_valuations"], [0, 2])
        self.assertEqual(p["ell_PAR_max_on_valuations"], 2)
        self.assertEqual(q(p["ell_PAR_model_value"]), (F(3), F(0)))
        self.assertEqual(q(p["ell_PAR_gap"]), (F(1), F(0)))
        self.assertTrue(p["stochastic_fiber_empty"])
        self.assertTrue(p["stochastic_model_no_signalling"])

    def test_mermin(self):
        m = self.r["mermin"]
        self.assertEqual(m["n_valuations"], 512)
        self.assertEqual(m["global_sections"], 0)
        self.assertEqual(m["forbidden_events"], 24)
        self.assertEqual(m["ell_M_values"], [-4, 0, 4])
        self.assertEqual(m["ell_M_max_on_X"], 4)
        self.assertEqual(m["ell_M_gap"], 2)
        self.assertTrue(m["forbidden_cover_all"])

    def test_chsh_same_support_and_violation(self):
        c = self.r["chsh_same_support_pair"]
        self.assertTrue(c["support_identical"])
        self.assertTrue(c["quantum_model_stats"]["support_all_full"])
        self.assertTrue(c["uniform_model_stats"]["support_all_full"])
        self.assertTrue(c["quantum_realization"]["E_matches_table_correlations"])
        self.assertEqual(q(c["chsh_separator"]["S_quantum"]), (F(0), F(2)))
        self.assertEqual(c["chsh_separator"]["max_over_16_deterministic"], 2)
        gap = q(c["chsh_separator"]["gap_quantum_minus_bound"])
        self.assertEqual(gap, (F(-2), F(2)))  # 2*sqrt2 - 2 > 0
        self.assertTrue(c["chsh_separator"]["strictly_violates_CHSH"])

    def test_chsh_uniform_global_witness(self):
        c = self.r["chsh_same_support_pair"]
        self.assertTrue(c["chsh_separator"]["uniform_global_witness_matches"])
        u = c["uniform_model_stats"]
        self.assertTrue(u["consistent"])
        self.assertEqual(u["constraint_rank"], 9)
        self.assertEqual(u["fiber_dimension"], 7)
        self.assertEqual(q(u["correlations_E"]["(0, 0)"]), (F(0), F(0)))

    def test_toy_identity_tau1_not_exact(self):
        t = self.r["toy_realization_polytopes"]
        self.assertTrue(t["identity_and_criterion_checks"])
        rows = {r["target"]: r for r in t["rows"]}
        r = rows["[1/2,1]"]
        self.assertTrue(r["feasible"])
        self.assertFalse(r["exact"])
        self.assertTrue(r["defect_nonempty"])
        self.assertEqual(r["tau"], 1)
        self.assertEqual(r["P_vertex_supports"], [2, 1])
        r2 = rows["{1/2}"]
        self.assertEqual(r2["tau"], 2)
        self.assertTrue(r2["defect_nonempty"])
        self.assertFalse(r2["exact"])

    def test_toy_separator_3_2(self):
        t = self.r["toy_realization_polytopes"]
        rows = {r["target"]: r for r in t["rows"]}
        r = rows["{3/2}"]
        self.assertFalse(r["feasible"])
        self.assertEqual(F(r["strict_separator"]["gap"]), F(1, 2))
        self.assertIsNone(r["tau"])

    def test_face_target_semiring(self):
        f = self.r["face_target_semiring"]
        self.assertEqual(f["X_C_size"], 2)
        self.assertEqual(f["B_face_nonempty_subsets_count"], 3)
        self.assertEqual(f["R_face_vertices"], 2)
        self.assertEqual(f["parity_X_C_size"], 0)
        self.assertFalse(f["parity_B_face_realizable"])

    def test_ocb_protocol_values(self):
        o = self.r["ocb_pinch_witness"]
        self.assertEqual(q(o["protocol_W_OCB"]["p_succ"]), (F(1, 2), F(1, 4)))
        self.assertEqual(q(o["protocol_W_pinch"]["p_succ"]), (F(1, 2), F(1, 8)))
        self.assertEqual(o["protocol_W_OCB"]["n_outcome_probabilities"], 32)
        self.assertTrue(o["protocol_W_OCB"]["normalized"])
        self.assertTrue(o["protocol_W_pinch"]["normalized"])
        self.assertTrue(o["p_succ_W_OCB_gt_3_4"])
        self.assertTrue(o["p_succ_W_pinch_le_3_4"])

    def test_ocb_reductions_and_terms(self):
        o = self.r["ocb_pinch_witness"]
        self.assertTrue(o["reductions_equal_OCB_pinch"])
        self.assertEqual(o["W_OCB_forbidden_terms"], [])
        self.assertEqual(o["W_pinch_forbidden_terms"], [])
        self.assertTrue(o["W_OCB_psd_certificate"]["Pplus_idempotent"])
        self.assertTrue(o["W_OCB_psd_certificate"]["Wocb_sq_equals_half_Wocb"])
        self.assertTrue(o["W_pinch_psd"]["in_A_preceq_B"])
        self.assertEqual(o["W_OCB_allowed_term_labels"],
                         ["A_preceq_B:A2B1", "B_preceq_A:A1B1B2", "identity"])

    def test_finite_separator_gap(self):
        o = self.r["ocb_pinch_witness"]
        self.assertEqual(q(o["finite_separator_gap_W_OCB_vs_W_pinch"]),
                         (F(0), F(1, 8)))
        self.assertTrue(o["finite_separator_positive"])

    def test_functor_morphism(self):
        f = self.r["P_R_functor_morphism_check"]
        self.assertTrue(f["source_feasible"])
        self.assertTrue(f["target_feasible"])
        self.assertTrue(f["image_matches"])


if __name__ == "__main__":
    unittest.main()
