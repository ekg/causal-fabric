"""Exact unit tests for L6 embedded-observer-view experiments."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

import l6_observer_views as L  # noqa: E402


class TestGraphCoveringAndViews(unittest.TestCase):
    def setUp(self):
        self.res = L.run()
        self.g = self.res["graph_fabric"]

    def test_c3_c6_passive_views_equal_all_tested_depths(self):
        c3, c6 = L.cycle_graph(3), L.cycle_graph(6)
        for h in range(0, 15):
            self.assertEqual(L.view_code(c3, 0, h), L.view_code(c6, 0, h))
        self.assertTrue(
            self.g["c3_c6_covering_pair"]["passive_views_equal_all_tested_depths"]
        )
        self.assertTrue(self.g["c3_c6_covering_pair"]["infinite_passive_views_equal"])

    def test_cycle_universal_cover_is_infinite_path_like(self):
        # depth-2 rooted view of any cycle is the 5-vertex path rooted at centre;
        # P5 at its centre has the same depth-2 view but separates at depth 3.
        c3 = L.cycle_graph(3)
        p5 = L.path_graph(5)
        self.assertEqual(L.view_code(c3, 0, 2), L.view_code(p5, 2, 2))
        self.assertNotEqual(L.view_code(c3, 0, 3), L.view_code(p5, 2, 3))
        self.assertEqual(
            self.g["selected_min_separation_depths"]["C3:v0_vs_P5:v2_center"], 3
        )

    def test_infinite_view_classes_merge_c3_c6_and_keep_p5_center_apart(self):
        c3c6 = [c for c in self.g["infinite_view_classes"] if "C3:v0" in c][0]
        self.assertIn("C6:v0", c3c6)
        self.assertNotIn("P5:v2", c3c6)
        separate = [c for c in self.g["infinite_view_classes"] if "P5:v2" in c][0]
        self.assertEqual(separate, ["P5:v2"])
        self.assertEqual(len(self.g["infinite_view_classes"]), 15)
        self.assertEqual(self.g["partition_stabilised_from_depth"], 4)

    def test_reconstructible_and_nonreconstructible_invariants(self):
        ft = self.g["feature_reconstructibility"]
        for f in ("is_connected", "root_degree", "max_degree", "is_tree", "is_cycle", "is_2_regular"):
            self.assertTrue(ft[f]["reconstructible_from_infinite_passive_view"], f)
            self.assertIsNotNone(ft[f]["minimal_passive_depth"], f)
        self.assertEqual(ft["is_connected"]["minimal_passive_depth"], 0)
        self.assertEqual(ft["root_degree"]["minimal_passive_depth"], 1)
        self.assertEqual(ft["is_tree"]["minimal_passive_depth"], 3)
        for f in ("num_vertices", "num_edges", "girth", "diameter", "is_bipartite", "has_triangle", "active_return_time"):
            self.assertFalse(ft[f]["reconstructible_from_infinite_passive_view"], f)
            self.assertIsNone(ft[f]["minimal_passive_depth"], f)
            self.assertIsNotNone(ft[f]["indistinguishable_witness"], f)
        # C3/C6 witness for num_vertices and bipartiteness
        self.assertEqual(ft["num_vertices"]["indistinguishable_witness"][:3], ["C3:v0", "C6:v0", 3])
        self.assertEqual(ft["num_vertices"]["indistinguishable_witness"][3], 6)
        self.assertEqual(ft["is_bipartite"]["indistinguishable_witness"][2:], [False, True])

    def test_explicit_indistinguishable_pairs_and_separation_depths(self):
        sel = self.g["selected_min_separation_depths"]
        self.assertIsNone(sel["C3:v0_vs_C6:v0"])
        self.assertIsNone(sel["C3:v0_vs_C3:v1"])
        self.assertEqual(sel["C3:v0_vs_P3:v1_center"], 2)
        self.assertEqual(sel["C3:v0_vs_P5:v2_center"], 3)
        self.assertEqual(sel["P2:v0_vs_P3:v0"], 2)
        self.assertEqual(sel["P3:v1_vs_P1:v0"], 1)
        never = {tuple(p) for p in self.g["never_separated_pairs"]}
        self.assertIn(("C3:v0", "C6:v0"), never)
        self.assertIn(("C3:v0", "C3:v1"), never)
        self.assertNotIn(("C3:v0", "P5:v2"), never)


class TestPosetHorizonAndAccess(unittest.TestCase):
    def setUp(self):
        self.res = L.run()
        self.p = self.res["poset_fabric"]

    def test_causal_past_class_is_exact(self):
        cls = [c for c in self.p["views"]["causal_past_classes"] if "K2@1" in c][0]
        expected = [
            "DIAMOND@1",
            "FORK@1",
            "FORK@2",
            "FORKCHAIN@1",
            "K2@1",
            "K3@1",
            "TWOC@1",
        ]
        self.assertEqual(cls, expected)
        # all of these have the same 2-chain past view
        vals = self.p["feature_values"]["past_size"]
        self.assertEqual({vals[s] for s in cls}, {2})
        self.assertTrue(all(self.p["feature_values"]["past_is_chain"][s] for s in cls))

    def test_past_reconstructs_past_only_not_future(self):
        pt = self.p["causal_past_reconstructibility"]
        for f in ("past_size", "past_height", "past_is_chain"):
            self.assertTrue(pt[f]["reconstructible"], f)
        for f in (
            "total_events",
            "num_components",
            "height",
            "root_is_maximal",
            "above_root_count",
            "outside_count",
            "has_incomparable_pair",
            "full_is_chain",
        ):
            self.assertFalse(pt[f]["reconstructible"], f)
            self.assertIsNotNone(pt[f]["witness"], f)

    def test_explicit_poset_indistinguishable_pairs(self):
        pairs = self.p["explicit_indistinguishable_pairs"]
        # same past (chain2), different total size / horizon
        self.assertEqual(pairs["K2@1_vs_FORK@1"]["total_events"], [2, 3])
        self.assertEqual(pairs["K2@1_vs_FORK@1"]["outside_count"], [0, 1])
        # same past and same size, different future shape / maximality
        self.assertEqual(pairs["FORK@1_vs_K3@1"]["total_events"], [3, 3])
        self.assertEqual(pairs["FORK@1_vs_K3@1"]["root_is_maximal"], [True, False])
        self.assertEqual(pairs["FORK@1_vs_K3@1"]["has_incomparable_pair"], [True, False])
        # same size and incomparability, different components
        self.assertEqual(pairs["FORK@1_vs_TWOC@1"]["num_components"], [1, 2])
        # same full size and past, different future shape
        self.assertEqual(pairs["DIAMOND@1_vs_FORKCHAIN@1"]["root_is_maximal"], [False, True])

    def test_full_fabric_view_reconstructs_every_feature(self):
        ft = self.p["full_fabric_reconstructibility"]
        for f, v in ft.items():
            self.assertTrue(v["reconstructible"], f)
            self.assertIsNone(v["witness"], f)

    def test_depth_truncated_horizon_minimal_depths(self):
        d = self.p["truncated_horizon_minimal_depth"]
        self.assertEqual(d["past_is_chain"]["minimal_horizon_h"], 1)
        self.assertEqual(d["past_size"]["minimal_horizon_h"], 3)
        self.assertEqual(d["past_height"]["minimal_horizon_h"], 3)
        for f in ("total_events", "num_components", "height", "root_is_maximal", "outside_count", "has_incomparable_pair", "full_is_chain"):
            self.assertIsNone(d[f]["minimal_horizon_h"], f)

    def test_access_limited_pair_identical_view_but_different_past(self):
        ex = self.p["access_limited_example"]
        self.assertEqual(ex["DIAMOND@3|access_ab_view"], ex["K3@2|full_access_view"])
        at = self.p["access_limited_reconstructibility"]
        self.assertFalse(at["past_size"]["reconstructible"])
        self.assertEqual(at["past_size"]["witness"], [
            "DIAMOND@3|access_ab",
            "K3@2|full_access",
            4,
            3,
        ])
        self.assertFalse(at["past_is_chain"]["reconstructible"])
        self.assertFalse(at["full_is_chain"]["reconstructible"])
        self.assertTrue(at["root_is_maximal"]["reconstructible"])


class TestMemoryAndIntervention(unittest.TestCase):
    def setUp(self):
        self.res = L.run()
        self.m = self.res["memory_and_record_capacity"]
        self.i = self.res["intervention_vs_passive"]

    def test_saturating_counter_partitions_and_witnesses(self):
        a = self.m["architectures"]["saturating_counter_m2"]
        self.assertEqual(a["classes"], [["chain_1"], ["chain_2", "chain_3", "chain_4", "chain_5", "chain_6", "chain_7", "chain_8"]])
        self.assertEqual(a["capacity_used"], 2)
        self.assertIn("exact_length", a["nonreconstructible_witnesses"])
        self.assertEqual(a["nonreconstructible_witnesses"]["exact_length"][:2], ["chain_2", "chain_3"])
        self.assertEqual(a["reconstructible_features"], [])

    def test_horizon_equals_saturating_counter_on_chains(self):
        self.assertEqual(
            self.m["horizon_equals_saturating_counter"],
            {"h0==m1": True, "h1==m2": True, "h2==m3": True, "h3==m4": True},
        )
        self.assertEqual(
            self.m["architectures"]["causal_horizon_h1"]["classes"],
            self.m["architectures"]["saturating_counter_m2"]["classes"],
        )
        self.assertEqual(
            self.m["architectures"]["causal_horizon_h3"]["classes"],
            [
                ["chain_1"],
                ["chain_2"],
                ["chain_3"],
                ["chain_4", "chain_5", "chain_6", "chain_7", "chain_8"],
            ],
        )

    def test_mod_counter_reconstructs_parity_but_not_length(self):
        m2 = self.m["architectures"]["mod_counter_k2"]
        self.assertEqual(m2["reconstructible_features"], ["parity"])
        self.assertIn("exact_length", m2["nonreconstructible_witnesses"])
        self.assertEqual(m2["classes"], [["chain_1", "chain_3", "chain_5", "chain_7"], ["chain_2", "chain_4", "chain_6", "chain_8"]])
        m3 = self.m["architectures"]["mod_counter_k3"]
        self.assertEqual(m3["reconstructible_features"], ["length_mod_3"])

    def test_capacity_lower_bounds_and_covering_override(self):
        self.assertEqual(self.m["minimal_capacity_unbounded_access"]["exact_length"], 8)
        self.assertEqual(self.m["minimal_capacity_unbounded_access"]["parity"], 2)
        self.assertEqual(self.m["capacity_pigeonhole"]["min_capacity_to_identify_all_chains"], 8)
        gv = self.m["graph_view_capacity"]
        self.assertEqual(gv["num_infinite_passive_view_classes"], 15)
        self.assertFalse(gv["C3_C6_separable_by_any_record_capacity"])

    def test_intervention_contrast(self):
        self.assertTrue(self.i["passive_observation"]["C3_vs_C6_passive_views_equal_all_depths_0_to_8"])
        self.assertEqual(
            (
                self.i["intervention_return_probe"]["C3_outcome"],
                self.i["intervention_return_probe"]["C6_outcome"],
            ),
            (3, 6),
        )
        self.assertTrue(self.i["intervention_return_probe"]["not_a_function_of_passive_view"])
        self.assertEqual(self.i["intervention_single_lift_cut"]["min_depth_that_distinguishes"], 3)
        self.assertTrue(self.i["intervention_single_lift_cut"]["depth_2_equal"])
        self.assertTrue(self.i["control_fibre_symmetric_cut"]["views_equal_all_depths_0_to_8"])
        self.assertEqual(
            self.i["control_fibre_symmetric_cut"]["C3_post_cut_view_depths_0_to_4"],
            self.i["control_fibre_symmetric_cut"]["C6_post_cut_view_depths_0_to_4"],
        )


if __name__ == "__main__":
    unittest.main()
