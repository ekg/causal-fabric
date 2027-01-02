"""Unit tests for the W9-D exact lab (stdlib unittest, no third-party deps)."""

import json
import os
import unittest
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)


def load():
    with open(os.path.join(LAB, "results.json"), encoding="utf-8") as f:
        return json.load(f)


def q(d):
    return (F(d["a"]), F(d["b"]))


def qadd(x, y):
    return (x[0] + y[0], x[1] + y[1])


def qmul(x, y):
    return (x[0] * y[0] + 2 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def qsign(x):
    a, b = x
    if a == 0 and b == 0:
        return 0
    if a >= 0 and b >= 0:
        return 1
    if a <= 0 and b <= 0:
        return -1
    if a > 0:
        return 1 if a * a > 2 * b * b else -1
    return 1 if 2 * b * b > a * a else -1


class TestW9D(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = load()
        cls.cns = cls.res["cns_diamond"]
        cls.ctx = cls.res["ctx_gluing"]

    def test_no_float_in_results(self):
        def has_float(x):
            if isinstance(x, float):
                return True
            if isinstance(x, dict):
                return any(has_float(v) for v in x.values())
            if isinstance(x, list):
                return any(has_float(v) for v in x)
            return False
        self.assertFalse(has_float(self.res))

    def test_T_relations_and_square_identity(self):
        rel = self.cns["T1_T2_relations"]
        self.assertTrue(rel["T1_sq_I"])
        self.assertTrue(rel["T2_sq_I"])
        self.assertTrue(rel["anticommute"])
        self.assertEqual(self.cns["T1_key"], "IZZI")
        self.assertEqual(self.cns["T2_key"], "ZIXZ")
        self.assertTrue(self.cns["square_identity_checks"])

    def test_validity_and_diamond_classification(self):
        rows = { (r["a"], r["b"]): r for r in self.cns["classification_grid"] }
        self.assertTrue(rows[("0", "0")]["valid_process"])
        self.assertTrue(rows[("1", "0")]["in_A_preceq_B_cone"])
        self.assertTrue(rows[("0", "1")]["in_B_preceq_A_cone"])
        # valid but outside the diamond: radial boundary of disk exceeds diamond
        self.assertTrue(rows[("3/5", "3/5")]["valid_process"])
        self.assertFalse(rows[("3/5", "3/5")]["causally_separable_diamond"])
        self.assertTrue(rows[("2/3", "2/3")]["valid_process"])
        self.assertFalse(rows[("2/3", "2/3")]["causally_separable_diamond"])
        # boundary of diamond is separable
        self.assertTrue(rows[("1/2", "1/2")]["causally_separable_diamond"])
        # invalid points are outside the disk
        self.assertFalse(rows[("3/4", "3/4")]["valid_process"])
        self.assertFalse(rows[("1", "1")]["valid_process"])

    def test_OCB_and_pinch_p_succ(self):
        p_ocb = q(self.cns["named_processes"]["W_OCB"]["protocol"]["p_succ"])
        p_pinch = q(self.cns["named_processes"]["W_pinch"]["protocol"]["p_succ"])
        three_q = (F(3, 4), F(0))
        self.assertEqual(qsign(qadd(p_ocb, (-three_q[0], -three_q[1]))), 1)
        self.assertEqual(qsign(qadd(p_pinch, (-three_q[0], -three_q[1]))), -1)
        # exact values (2+sqrt2)/4 and (4+sqrt2)/8
        self.assertEqual(p_ocb, (F(1, 2), F(1, 4)))
        self.assertEqual(p_pinch, (F(1, 2), F(1, 8)))
        for name in ("W_OCB", "W_pinch", "W_sep", "W_mix"):
            self.assertTrue(self.cns["named_processes"][name]["protocol"]["normalized"])
            self.assertTrue(self.cns["named_processes"][name]["protocol"]
                            ["all_probabilities_nonnegative"])

    def test_same_support_pair(self):
        ss = self.cns["same_support_pair"]
        self.assertTrue(ss["W_sep_and_W_OCB_same_support"])
        self.assertEqual(ss["W_sep_support"], ["IIII", "IZZI", "ZIXZ"])
        self.assertEqual(ss["W_OCB_support"], ["IIII", "IZZI", "ZIXZ"])
        self.assertEqual(ss["OCB_forbidden_terms"], [])
        self.assertTrue(ss["W_OCB_valid_process"])
        self.assertTrue(ss["W_sep_valid_process"])
        self.assertTrue(ss["W_sep_causally_separable"])
        self.assertTrue(ss["W_OCB_causally_nonseparable_diamond"])
        self.assertTrue(ss["W_OCB_p_succ_gt_3_4"])
        self.assertTrue(ss["W_sep_p_succ_eq_3_4"])
        # coefficients: identity 1/4; W_sep has 1/8, W_OCB has sqrt2/8 = (0,1/8)
        self.assertEqual(q(ss["W_sep_coeffs"][0]), (F(1, 4), F(0)))
        self.assertEqual(q(ss["W_OCB_coeffs"][1]), (F(0), F(1, 8)))
        self.assertEqual(q(ss["W_sep_coeffs"][1]), (F(1, 8), F(0)))

    def test_separable_decomposition(self):
        d = self.cns["separable_decomposition"]
        self.assertTrue(d["matches"])
        self.assertIn("(1/2) W(1,0) + (1/2) W(0,1)", d["identity"])

    def test_proper_reductions_equal(self):
        pr = self.cns["proper_reductions"]
        self.assertTrue(pr["all_equal_I_A1A2"])
        self.assertTrue(pr["all_equal_I_B1B2"])
        for name in ("W_OCB", "W_sep", "W_pinch"):
            self.assertEqual(pr["by_process"][name]["reduction_A"],
                             [["IIII", {"a": "1", "b": "0"}]])
            self.assertEqual(pr["by_process"][name]["reduction_B"],
                             [["IIII", {"a": "1", "b": "0"}]])

    def test_segment_threshold(self):
        tc = self.cns["threshold_checks"]
        tstar = q(tc["t_star"])
        self.assertEqual(tstar, (F(-1), F(1)))  # sqrt(2) - 1
        self.assertTrue(tc["W_at_t_star_causally_separable_boundary"])
        self.assertTrue(tc["W_at_t_star_p_succ_eq_3_4"])
        self.assertTrue(tc["for_t_gt_t_star_p_succ_gt_3_4"])
        self.assertTrue(tc["for_t_lt_t_star_separable"])
        rows = { (r["t"]["a"], r["t"]["b"]): r
                 for r in self.cns["segment_pinch_to_OCB"] }
        for r in rows.values():
            self.assertTrue(r["matches_convex_combination_of_pinch_and_OCB"])
            self.assertTrue(r["valid_process"])
        self.assertTrue(rows[("0", "0")]["causally_separable_diamond"])
        self.assertFalse(rows[("1/2", "0")]["causally_separable_diamond"])
        self.assertTrue(rows[("1/2", "0")]["p_succ_gt_3_4"])

    def test_p_succ_formula(self):
        self.assertTrue(self.cns["p_succ_formula_all_match"])
        for r in self.cns["p_succ_formula_checks"]:
            a = F(r["a"])
            b = F(r["b"])
            self.assertEqual(q(r["p_succ"]), (F(1, 2) + (a + b) / 4, F(0)))

    def test_parity_triangle(self):
        p = self.ctx["parity_triangle"]
        self.assertEqual(p["n_global_sections"], 0)
        self.assertTrue(p["all_pairwise_compatible"])
        self.assertEqual(p["separator_Pr_xy_Pr_yz_Pr_x_neq_z"]["max_over_atoms"], 2)
        self.assertEqual(p["separator_Pr_xy_Pr_yz_Pr_x_neq_z"]["model_value"], "3")
        self.assertEqual(p["separator_Pr_xy_Pr_yz_Pr_x_neq_z"]["gap"], "1")

    def test_four_cycle(self):
        f = self.ctx["four_cycle"]
        self.assertEqual(f["n_global_assignments"], 16)
        self.assertEqual(f["n_global_sections"], 0)
        self.assertEqual(f["max_over_atoms"], 3)
        self.assertEqual(f["gap"], "1")

    def test_tree_gluing(self):
        t = self.ctx["tree_gluing"]
        self.assertTrue(t["case1_positive_Y_marginal"]["glues_exactly"])
        self.assertTrue(t["case2_zero_mass_on_y1"]["glues_exactly"])
        # explicit normalization of joint 1
        j = t["case1_positive_Y_marginal"]["joint"]
        self.assertEqual(sum(F(v) for v in j.values()), F(1))

    def test_support_tree_contrast(self):
        s = self.ctx["support_tree_contrast"]
        self.assertEqual(s["n_global_sections"], 0)
        self.assertFalse(s["overlap_projections_agree"])
        self.assertFalse(s["pairwise_consistent_support_relations"])
        self.assertEqual(s["overlap_Y_projection_XY"], [0])
        self.assertEqual(s["overlap_Y_projection_YZ"], [1])

    def test_support_parity_pairwise_consistent(self):
        p = self.ctx["support_parity_pairwise_consistent"]
        self.assertTrue(p["pairwise_consistent"])
        self.assertEqual(p["n_global_sections"], 0)

    def test_singleton_outcome_cycle_has_global_extension(self):
        # Triangle with O_v0={0}, O_v1=O_v2={0,1}: every compatible family
        # extends. Enumerate a denominator-4 rational grid of p12; p01 and
        # p20 are forced by the marginals because v0 is deterministic.
        O1 = [0, 1]
        O2 = [0, 1]

        def compositions(total, k, prefix=()):
            if k == 1:
                yield prefix + (total,)
                return
            for i in range(total + 1):
                yield from compositions(total - i, k - 1, prefix + (i,))

        checked = 0
        for tup in compositions(4, 4):
            p12 = {(y1, y2): F(tup[2 * y1 + y2], 4)
                   for y1 in O1 for y2 in O2}
            self.assertEqual(sum(p12.values()), F(1))
            q1 = {y1: sum(p12[(y1, y2)] for y2 in O2) for y1 in O1}
            q2 = {y2: sum(p12[(y1, y2)] for y1 in O1) for y2 in O2}
            p01 = {(0, y1): q1[y1] for y1 in O1}
            p20 = {(y2, 0): q2[y2] for y2 in O2}
            # global P(0,y1,y2)=p12(y1,y2)
            m01 = {(0, y1): sum(p12[(y1, y2)] for y2 in O2) for y1 in O1}
            m20 = {(y2, 0): sum(p12[(y1, y2)] for y1 in O1) for y2 in O2}
            self.assertEqual(m01, p01)
            self.assertEqual(m20, p20)
            global_P = {(0, y1, y2): p12[(y1, y2)]
                        for y1 in O1 for y2 in O2}
            self.assertEqual(sum(global_P.values()), F(1))
            m12 = {(y1, y2): sum(v for (x0, a, b), v in global_P.items()
                                   if x0 == 0 and a == y1 and b == y2)
                   for y1 in O1 for y2 in O2}
            self.assertEqual(m12, p12)
            checked += 1
        self.assertEqual(checked, 35)  # C(4+3,3) rational-grid families

    def test_mermin_zero_sections(self):
        m = self.ctx["mermin_square"]
        self.assertEqual(m["n_global_assignments"], 512)
        self.assertEqual(m["n_global_sections"], 0)

    def test_t14_witness_combinations_distinct(self):
        ws = self.res["t14_independence"]["witnesses"]
        combos = {(w["CTX_support"], w["CNS"]) for w in ws}
        self.assertEqual(combos, {(True, False), (False, True),
                                  (False, False), (True, True)})

    def test_summary_flags(self):
        sm = self.res["summary"]
        self.assertTrue(sm["W_OCB_p_succ_gt_3_4"])
        self.assertTrue(sm["W_sep_p_succ_eq_3_4"])
        self.assertTrue(sm["W_sep_W_OCB_same_support"])
        self.assertTrue(sm["proper_reductions_all_equal"])
        self.assertTrue(sm["p_succ_formula_all_match"])


if __name__ == "__main__":
    unittest.main()
