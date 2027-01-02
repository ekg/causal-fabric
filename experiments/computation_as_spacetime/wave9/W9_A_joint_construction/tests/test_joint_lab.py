#!/usr/bin/env python3
"""Independent unittests for the W9-A finite laboratory.

The tests read results.json and independently recompute/verify the load-bearing
finite facts.  They do not import joint_lab.py.
"""

import json
import os
import unittest
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "..", "results.json")


def load():
    with open(RESULTS, "r", encoding="utf-8") as f:
        return json.load(f)


class TestW9ALab(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = load()

    def test_results_all_pass(self):
        self.assertTrue(self.res["all_checks_pass"])
        self.assertEqual(self.res["n_failed"], 0)
        self.assertEqual(self.res["n_checks"], len(self.res["all_checks"]))
        self.assertGreaterEqual(self.res["n_checks"], 60)

    def test_monotone_and_self_dual_counts(self):
        def is_mono(t):
            pts = [((i >> 0) & 1, (i >> 1) & 1, (i >> 2) & 1) for i in range(8)]
            return all(
                not (
                    all(pts[i][k] <= pts[j][k] for k in range(3))
                    and t[i] > t[j]
                )
                for i in range(8)
                for j in range(8)
            )

        def is_sd(t):
            return all(t[i] == 1 - t[7 ^ i] for i in range(8))

        funcs = list(product((0, 1), repeat=8))
        mono = [t for t in funcs if is_mono(t)]
        sd = [t for t in funcs if is_sd(t)]
        msd = [t for t in mono if is_sd(t)]
        self.assertEqual(len(mono), 20)
        self.assertEqual(len(sd), 16)
        self.assertEqual(len(msd), 4)
        c = self.res["part_a_semantic_clones"]["counts"]
        self.assertEqual(c["monotone"], 20)
        self.assertEqual(c["self_dual"], 16)
        self.assertEqual(c["monotone_self_dual"], 4)
        self.assertEqual(c["all_boolean_functions_3var"], 256)

    def test_clone_counts_match_post_table_fragments(self):
        c = self.res["part_a_semantic_clones"]["counts"]
        self.assertEqual(c["clone_and_no_constants"], 7)
        self.assertEqual(c["clone_or_no_constants"], 7)
        self.assertEqual(c["clone_and_or_no_constants"], 18)
        self.assertEqual(c["clone_maj_no_constants"], 4)
        self.assertEqual(c["clone_and_constants"], 9)
        self.assertEqual(c["clone_or_constants"], 9)
        self.assertEqual(c["clone_and_or_constants"], 20)
        self.assertEqual(c["clone_maj_constants"], 20)
        self.assertEqual(c["monotone_nonconstant"], 18)

    def test_majority_formula_and_constants(self):
        X = lambda i: (i >> 0) & 1
        Y = lambda i: (i >> 1) & 1
        Z = lambda i: (i >> 2) & 1
        maj = [((X(i) & Y(i)) | (X(i) & Z(i)) | (Y(i) & Z(i))) for i in range(8)]
        self.assertEqual(maj, [1 if bin(i).count("1") >= 2 else 0 for i in range(8)])
        # maj(x,y,0)=x&y, maj(x,y,1)=x|y
        self.assertEqual([(X(i) & Y(i)) | (X(i) & 0) | (Y(i) & 0) for i in range(8)],
                         [X(i) & Y(i) for i in range(8)])
        self.assertEqual([(X(i) & Y(i)) | (X(i) & 1) | (Y(i) & 1) for i in range(8)],
                         [X(i) | Y(i) for i in range(8)])
        self.assertTrue(self.res["part_a_semantic_clones"]["checks"]["maj_formula_from_and_or"])

    def test_joint_witness_flags(self):
        ch = self.res["part_a_semantic_clones"]["checks"]
        self.assertTrue(ch["and_or_incomparable_nc"])
        self.assertTrue(ch["joint_sep_witness_nc"])
        self.assertTrue(ch["maj_does_not_dominate_and_or_nc"])
        self.assertTrue(ch["and_or_incomparable_c"])
        self.assertTrue(ch["joint_dom_witness_c"])
        self.assertTrue(ch["joint_sep_also_holds_c"])

    def test_finite_ceiling(self):
        ch = self.res["part_a_semantic_clones"]["checks"]
        self.assertTrue(ch["clone_andor_c_is_all_monotone_20"])
        self.assertTrue(ch["ceiling_closed_under_and_or_800"])
        self.assertTrue(ch["ceiling_excludes_not"])
        self.assertTrue(ch["ceiling_excludes_xor"])
        self.assertTrue(ch["not_and_with_constants_full_256"])

    def test_turnover_carrier_counts(self):
        ft = self.res["part_b_consuming_assembly"]["full_tree"]
        self.assertEqual(ft["branches"], 16)
        self.assertEqual(ft["rules"]["total"], 40)
        self.assertEqual(ft["rules"]["split"], 20)
        self.assertEqual(ft["rules"]["joint"], 20)
        self.assertEqual(ft["rules"]["split_profile"], [[1, 2]])
        self.assertEqual(ft["rules"]["joint_profile"], [[2, 1]])
        self.assertEqual(ft["live_count_sequence"], [1, 2, 1, 2, 1])
        self.assertEqual(ft["joint_fires_per_branch"], 2)
        self.assertEqual(ft["consuming_steps_per_branch"], 2)
        self.assertEqual(ft["stage_module_counts"], [1, 4, 16])

    def test_incomparability_and_knockout(self):
        ft = self.res["part_b_consuming_assembly"]["full_tree"]
        self.assertEqual(ft["incomparable_cross_lane_pairs"], 20)
        self.assertEqual(ft["cross_lane_reachable_pairs"], 0)
        allc = self.res["all_checks"]
        self.assertTrue(allc["B.knockout_blocks_every_joint_target_60"])
        self.assertTrue(allc["B.each_nonroot_module_unique_producer"])
        self.assertTrue(allc["B.no_rule_single_lane_reactant"])
        self.assertTrue(allc["B.restriction_coherence_all_16"])
        self.assertTrue(allc["B.history_stage_prefix_retained"])

    def test_repair_and_full_stage(self):
        ft = self.res["part_b_consuming_assembly"]["full_tree"]
        self.assertEqual(ft["repair_patterns_checked"], 256)
        self.assertTrue(ft["bounded_repair_all_ok"])
        self.assertEqual(ft["full_stage_ambiguous_survivors"], 4)
        self.assertEqual(ft["full_stage_distinct_targets"], 4)
        self.assertFalse(ft["full_stage_repairable"])

    def test_control_separation_and_spectator(self):
        cu = self.res["part_b_consuming_assembly"]["control_unary"]
        self.assertEqual(cu["rules"], 40)
        self.assertEqual(cu["binary_rules"], 0)
        self.assertEqual(cu["live_count_sequence"], [1, 1, 1, 1, 1])
        self.assertTrue(cu["same_final_module_states"])
        sp = self.res["part_b_consuming_assembly"]["spectator"]
        self.assertEqual(sp["mixing_rules"], 0)
        self.assertEqual(sp["x_relative_joint_rules_before"], 20)
        self.assertEqual(sp["x_relative_joint_rules_after"], 20)

    def test_structural_predicate_independent_of_subtree(self):
        subs = self.res["part_b_consuming_assembly"]["subtrees"]
        self.assertEqual(set(subs), {"full_depth2", "single_branch", "dead_end_depth1", "mixed"})
        for name, v in subs.items():
            self.assertTrue(v["has_joint_rule"], name)
            self.assertGreaterEqual(v["joint_fires"], 1, name)
            self.assertTrue(v["live_non_monotone"], name)

    def test_gadget_form_recorded(self):
        form = self.res["part_c_gadget_reduction"]["gadget"]["predicate_form"]
        self.assertEqual(
            form,
            "OG_0^{forall-inf-exists}(J(T)) and Joint(J(T)) <=> GA^{forall-inf-exists}(F_T)",
        )


if __name__ == "__main__":
    unittest.main()
