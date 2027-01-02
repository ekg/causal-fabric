#!/usr/bin/env python3
"""Deterministic tests for the R3 matched-budget geometry experiment (stdlib unittest)."""

import importlib.util
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RESULTS = os.path.join(ROOT, "results.json")
MODULE = os.path.join(ROOT, "r3_geometry.py")


def load_module():
    spec = importlib.util.spec_from_file_location("r3_geometry", MODULE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestR3Geometry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(RESULTS) as fh:
            cls.res = json.load(fh)
        cls.mod = load_module()
        cls.main = {x["name"]: x for x in cls.res["main_families"]}
        cls.small = {x["name"]: x for x in cls.res["exact_small_controls"]}

    def test_required_schema(self):
        for key in ("experiment", "declared_budget", "definitions",
                    "exact_small_controls", "main_families", "checks"):
            self.assertIn(key, self.res)
        self.assertEqual(self.res["experiment"], "R3_geometry_matched_budget")
        self.assertEqual(len(self.res["main_families"]), 10)
        self.assertEqual(len(self.res["exact_small_controls"]), 8)

    def test_matched_budget(self):
        for name, x in self.main.items():
            if x["kind"] == "graph":
                self.assertLessEqual(x["graph"]["max_degree"], 4, name)
                self.assertTrue(x["graph"]["connected"], name)
            else:
                self.assertEqual(x["observer"]["recovered_max_fanin"], 5, name)
        self.assertLessEqual(self.small["star_16"]["graph"]["max_degree"], 15)
        self.assertGreater(self.small["star_16"]["observer"]["recovered_max_fanin"], 5)
        self.assertGreater(self.small["complete_16"]["observer"]["recovered_max_fanin"], 5)

    def test_c4_torus_is_q4_exactly(self):
        c = self.res["checks"]["c4_torus_equals_q4"]
        self.assertTrue(c["edges_preserved"])
        self.assertTrue(c["bijection"])

    def test_syntactic_support_depends_on_closed_neighbourhood_size(self):
        star_maj = self.small["star_16"]["rules"]["majority"]["syntactic_support_by_fanin"]
        self.assertEqual(star_maj["2"]["support_mask"], 1)   # self only; neighbour inessential
        self.assertEqual(star_maj["2"]["essential_slots"], [0])
        star_par = self.small["star_16"]["rules"]["parity"]["syntactic_support_by_fanin"]
        self.assertEqual(star_par["2"]["support_mask"], 3)
        grid_par = self.main["grid_6x6_torus"]["rules"]["parity"]["syntactic_support_by_fanin"]
        self.assertEqual(grid_par["5"]["support_mask"], 31)
        grid_maj = self.main["grid_6x6_torus"]["rules"]["majority"]["syntactic_support_by_fanin"]
        self.assertEqual(grid_maj["5"]["support_mask"], 31)
        self.assertEqual(grid_maj["5"]["analytic_uniform_direct_fraction_other"], 0.375)

    def test_exact_small_balanced_separators(self):
        got = {n: x["graph"]["balanced_separator"]["size"] for n, x in self.small.items()}
        self.assertEqual(got, {
            "path_16": 1, "cycle_16": 2, "grid_4x4_torus": 6, "tree_16": 1,
            "random_4reg_16_r0": 5, "rewired_grid_16_r0": 5,
            "star_16": 1, "complete_16": 8,
        })
        for n, x in self.small.items():
            self.assertTrue(x["graph"]["balanced_separator"]["exact"], n)

    def test_direct_effective_equals_time1_perturbation(self):
        self.assertTrue(self.res["checks"]["direct_local_equals_time1_perturbation_all"]["all"])
        self.assertTrue(self.res["checks"]["parity_direct_effective_fraction_is_one"]["all"])
        for name, x in self.main.items():
            for rule in ("parity", "majority"):
                cc = x["rules"][rule]["cross_check_direct_vs_time1"]
                self.assertTrue(cc["exact_match"], (name, rule))

    def test_zero_inference_and_defect_controls(self):
        self.assertTrue(self.res["checks"]["zero_background_control_defects_zero_all"]["all"])
        # majority tie-break self degenerates at degree-1 path endpoint: seed persists
        d_path = self.main["path_36"]["rules"]["majority"]["defects"]
        self.assertEqual(d_path["defect_events"], 8)
        self.assertEqual(d_path["final_layer_defects"], 1)
        d_cycle = self.main["cycle_36"]["rules"]["majority"]["defects"]
        self.assertEqual(d_cycle["defect_events"], 1)
        self.assertEqual(d_cycle["final_layer_defects"], 0)
        # parity defect counts vary strongly with topology
        self.assertLess(self.main["path_36"]["rules"]["parity"]["defects"]["defect_events"],
                        self.main["tree_36"]["rules"]["parity"]["defects"]["defect_events"])
        self.assertLess(self.main["grid_6x6_torus"]["rules"]["parity"]["defects"]["defect_events"],
                        self.main["tree_36"]["rules"]["parity"]["defects"]["defect_events"])

    def test_effective_vs_syntactic_layers(self):
        for name, x in self.main.items():
            a = x["rules"]["parity"]["effective_analysis"]
            self.assertLess(a["effective_coverage_of_syntactic"], 1.0, name)
            self.assertGreater(a["effective_pairs"], 0, name)
        # grid parity has strong cancellation
        a_grid = self.main["grid_6x6_torus"]["rules"]["parity"]["effective_analysis"]
        self.assertAlmostEqual(a_grid["effective_coverage_of_syntactic"], 0.375221, places=5)
        self.assertGreater(a_grid["transitivity_violation_fraction"], 0.5)
        # majority shields context: direct fraction <1 and effective closure is sparse
        a_maj = self.main["grid_6x6_torus"]["rules"]["majority"]["effective_analysis"]
        d_maj = self.main["grid_6x6_torus"]["rules"]["majority"]["direct_effective"]
        self.assertLess(d_maj["direct_effective_fraction"], 0.2)
        self.assertEqual(a_maj["effective_closure_pairs"], a_maj["effective_pairs"])
        self.assertEqual(a_maj["transitivity_violations"], 0)
        self.assertGreater(a_maj["effective_closure_poset_width"], a_maj["syntactic_poset_width"])
        # syntactic depth equals T-1 for everything
        for name, x in self.main.items():
            for rule in ("parity", "majority"):
                self.assertEqual(x["rules"][rule]["effective_analysis"]["syntactic_longest_chain_edges"], 7)

    def test_reconstruction_accuracy_and_boundary(self):
        rec = self.res["checks"]["reconstruction_main"]
        self.assertEqual(rec["topology_class_accuracy"], 1.0)
        self.assertAlmostEqual(rec["edge_f1_families"]["path_36"], 1.0)
        self.assertAlmostEqual(rec["edge_f1_families"]["cycle_36"], 1.0)
        self.assertAlmostEqual(rec["edge_f1_families"]["tree_36"], 1.0)
        self.assertAlmostEqual(rec["edge_f1_families"]["grid_6x6_torus"], 2.0 / 3.0, places=5)
        self.assertIsNone(rec["edge_f1_families"]["random_layered_36_r0"])
        self.assertEqual(self.main["random_layered_36_r0"]["evaluation"]["predicted_class"], "nonstationary")
        self.assertFalse(self.main["random_layered_36_r0"]["observer"]["stationary_overlap_signature"])
        # exact small boundary: 4x4 torus is Q4, overlap reconstruction sees 10-regular Q4 signature
        self.assertEqual(self.small["grid_4x4_torus"]["evaluation"]["predicted_class"], "low_diameter")
        self.assertEqual(self.small["grid_4x4_torus"]["target_class"], "2d_grid")
        self.assertTrue(self.res["checks"]["rank_reconstruction_all"]["all"])

    def test_geometry_proxies_and_forced_vs_supplied(self):
        g = self.main["grid_6x6_torus"]["graph"]
        t = self.main["tree_36"]["graph"]
        r = self.main["random_4reg_36_r0"]["graph"]
        self.assertEqual(g["diameter"], 6)
        self.assertEqual(g["radius"], 6)
        self.assertEqual(t["radius"], 5)
        self.assertEqual(r["radius"], 4)
        self.assertEqual(self.main["path_36"]["graph"]["radius"], 18)
        self.assertEqual(g["growth"]["mean_ball_size_by_radius"][2], 13.0)
        self.assertLess(self.main["path_36"]["graph"]["growth"]["mean_ball_size_by_radius"][2],
                        g["growth"]["mean_ball_size_by_radius"][2])
        self.assertGreater(t["growth"]["mean_ball_size_by_radius"][3],
                           self.main["path_36"]["graph"]["growth"]["mean_ball_size_by_radius"][3])
        self.assertGreater(r["growth"]["mean_ball_size_by_radius"][2],
                           g["growth"]["mean_ball_size_by_radius"][2])
        # doubling bounds: path exact 3; grid [5,8]; random [7,10]
        self.assertEqual(self.main["path_36"]["graph"]["doubling"]["lambda_upper"], 3)
        self.assertEqual(g["doubling"]["lambda_upper"], 8)
        self.assertEqual(r["doubling"]["lambda_lower"], 7)
        # separator bounds
        self.assertEqual(self.main["path_36"]["graph"]["balanced_separator"]["upper_bound"], 1)
        self.assertEqual(self.main["cycle_36"]["graph"]["balanced_separator"]["upper_bound"], 2)
        self.assertGreaterEqual(g["balanced_separator"]["lower_bound"], 4)
        self.assertLessEqual(g["balanced_separator"]["upper_bound"], 10)
        self.assertGreaterEqual(r["balanced_separator"]["upper_bound"], 12)
        fr = self.res["checks"]["depth_volume_doubling_inequalities"]
        self.assertTrue(fr["all_hold"])
        rows = {row["family"]: row for row in fr["rows"] if "family" in row}
        self.assertEqual(rows["grid_6x6_torus"]["radius_gather_depth_t"], 6)
        self.assertIn("centralized_collapse_control", self.res)
        self.assertTrue(self.res["centralized_collapse_control"]["violates_local_budget"])
        self.assertEqual(self.res["centralized_collapse_control"]["causal_depth_edges"], 1)

    def test_committed_results_match_recomputation(self):
        # recompute one small control exactly and compare key fields
        x = self.mod.analyse_family("path_16", "graph", lambda: self.mod.path_graph(16),
                                    "1d_ordered", 16, self.mod.T_LAYERS, full=False)
        y = self.small["path_16"]
        for rule in ("parity", "majority"):
            a, b = x["rules"][rule], y["rules"][rule]
            self.assertEqual(a["effective_analysis"], b["effective_analysis"])
            self.assertEqual(a["defects"], b["defects"])
            # JSON round-trip normalizes integer-by-fanin dict keys to strings
            self.assertEqual(json.loads(json.dumps(a["direct_effective"])), b["direct_effective"])
        self.assertEqual(x["graph"]["balanced_separator"], y["graph"]["balanced_separator"])
        self.assertEqual(x["observer"], y["observer"])
        self.assertEqual(x["evaluation"], y["evaluation"])


if __name__ == "__main__":
    unittest.main()
