#!/usr/bin/env python3
"""Tests for the Wave-3 R7 stdlib-only visual exploration generator."""

from __future__ import annotations

import re
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import generate_visuals as gv  # noqa: E402

SVG_NS = "http://www.w3.org/2000/svg"
EXPECTED = [
    "fig1_grid_expander_tree.svg",
    "fig2_covering_twins.svg",
    "fig3_repair_lineage.svg",
]


class TestGeometryContrast(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = gv.build_data()["fig1"]

    def test_canonical_metrics(self):
        expected = {
            "grid": dict(n=15, m=22, max_degree=4, diameter=6, radius=3, sep=3),
            "tree": dict(n=15, m=14, max_degree=3, diameter=6, radius=3, sep=1),
            "expander": dict(n=15, m=30, max_degree=4, diameter=3, radius=3, sep=6),
        }
        for name, exp in expected.items():
            info = self.data[name]
            m = info["metrics"]
            self.assertEqual(
                (m["n"], m["m"], m["max_degree"], m["diameter"], m["radius"],
                 info["separator"][0]),
                (exp["n"], exp["m"], exp["max_degree"], exp["diameter"],
                 exp["radius"], exp["sep"]),
                name,
            )
            self.assertTrue(all(deg <= 4 for deg in m["degrees"]), name)

    def test_balanced_separators_are_exact_and_witnessed(self):
        # Exhaustive minima plus a direct check that the witness separates.
        expected_witness = {"grid": (1, 7, 12), "tree": (0,), "expander": (0, 1, 3, 6, 8, 9)}
        for name, witness in expected_witness.items():
            adj = self.data[name]["adj"]
            k, _ = self.data[name]["separator"]
            self.assertEqual(len(witness), k, name)
            self.assertTrue(gv.is_balanced_separator(adj, set(witness)), name)
            # No subset of size k-1 can suffice (exhaustive).
            for combo in __import__("itertools").combinations(range(15), k - 1):
                self.assertFalse(gv.is_balanced_separator(adj, set(combo)), (name, combo))

    def test_ball_profiles_and_or_influence_equality(self):
        expected = {
            "grid": [1, 3, 6, 9, 12, 14, 15],
            "tree": [1, 3, 7, 15],
            "expander": [1, 5, 13, 15],
        }
        for name, prof in expected.items():
            info = self.data[name]
            self.assertEqual(info["metrics"]["root_ball_profile"], prof, name)
            self.assertEqual(info["metrics"]["root_eccentricity"], len(prof) - 1, name)
            self.assertTrue(info["influence"]["all_balls_exact"], name)
            # Check the marked t=2 ball equals the cumulative profile entry.
            self.assertEqual(prof[2], {k: v for k, v in
                                       {"grid": 6, "tree": 7, "expander": 13}.items()}[name])
        # Radius ties at 3: a single depth scalar does not separate the three.
        self.assertEqual({self.data[k]["metrics"]["radius"] for k in expected}, {3})


class TestCoveringTwins(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = gv.covering_pair_analysis()

    def test_genuine_two_fold_cover(self):
        c = self.data["cover"]
        self.assertTrue(c["edge_preserved"])
        self.assertTrue(c["locally_bijective"])
        self.assertEqual(c["fiber_sizes"], [2, 2, 2])
        self.assertTrue(c["connected_fibers"])
        self.assertEqual(set(c["preimage_edges_per_base_edge"].values()), {2})
        self.assertEqual((c["total_edges_base"], c["total_edges_cover"]), (3, 6))

    def test_passive_views_equal_and_global_invariants_differ(self):
        p = self.data["passive"]
        self.assertTrue(p["equal_at_all_tested_depths"])
        self.assertIsNone(p["first_separation_depth"])
        for h in range(9):
            self.assertEqual(p["codes_1"][h], p["codes_2"][h], h)
            expected_code = "()" if h == 0 else "(" + 2 * ("(" * h + ")" * h) + ")"
            self.assertEqual(p["codes_1"][h], expected_code, h)
        i3, i6 = self.data["invariants_c3"], self.data["invariants_c6"]
        self.assertEqual((i3["n"], i6["n"]), (3, 6))
        self.assertEqual((i3["girth"], i6["girth"]), (3, 6))
        self.assertEqual((i3["bipartite"], i6["bipartite"]), (False, True))
        self.assertEqual((i3["diameter"], i6["diameter"]), (1, 3))

    def test_interventions(self):
        self.assertEqual(self.data["return_probe"], {"C3": 3, "C6": 6})
        single = self.data["single_lift_cut"]
        self.assertEqual(single["first_separation_depth"], 3)
        self.assertEqual(single["codes_1"][2], single["codes_2"][2])
        self.assertNotEqual(single["codes_1"][3], single["codes_2"][3])
        sym = self.data["fibre_symmetric_cut"]
        self.assertTrue(sym["equal_at_all_tested_depths"])
        self.assertIsNone(sym["first_separation_depth"])
        self.assertTrue(self.data["fibre_symmetric_cover_checks"]["locally_bijective"])


class TestRepairAndLineage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fig3 = gv.build_data()["fig3"]

    def test_redundant_and_nonredundant_repair(self):
        red = self.fig3["repair_records"]["redundant"]
        self.assertEqual(red["records"], {"000": "00", "111": "11"})
        self.assertTrue(red["record_injective"])
        self.assertTrue(red["exact_restoration_possible"])
        self.assertEqual(red["exact_decoder"], {"00": "000", "11": "111"})

        bad = self.fig3["repair_records"]["no_redundancy"]
        self.assertEqual(bad["records"], {"00": "0", "10": "0"})
        self.assertFalse(bad["record_injective"])
        self.assertEqual(bad["collisions"], {"0": ["00", "10"]})
        self.assertFalse(bad["exact_restoration_possible"])
        self.assertIsNone(bad["exact_decoder"])
        self.assertTrue(bad["functional_repair_possible"])
        self.assertEqual(bad["functional_target"], "00")

    def test_t8_as_written_witness_is_not_a_collision(self):
        t8 = self.fig3["repair_records"]["t8_as_written_witness"]
        self.assertEqual(t8["records"], {"00": "0", "11": "1"})
        self.assertTrue(t8["record_injective"])
        self.assertFalse(self.fig3["repair_records"]["t8_witness_collides"])

    def test_lineage_and_interface(self):
        lin = self.fig3["lineage"]
        self.assertTrue(lin["all_supports_are_two_chains"])
        self.assertTrue(lin["pairwise_interiors_disjoint"])
        self.assertTrue(lin["B_in_future_of_A"])
        self.assertTrue(lin["C_in_future_of_B"])
        self.assertTrue(lin["thread_connected"])
        self.assertEqual(lin["events_retained"], 6)
        self.assertEqual(lin["supports"], {"A": ["a0", "a1"], "B": ["b0", "b1"], "C": ["c0", "c1"]})
        iface = self.fig3["interface_witness"]
        self.assertEqual(iface["interface"], ["a"])
        self.assertTrue(iface["interiors_disjoint"])
        self.assertTrue(iface["B_in_future_of_A"])
        self.assertTrue(iface["both_two_chains"])
        self.assertTrue(iface["b_incomparable_c"])

    def test_y_poset_ambiguous_successor(self):
        y = self.fig3["y_poset"]
        self.assertEqual(y["aut_fixing_p_count"], 2)
        self.assertTrue(y["rooted_automophic_successors"])
        self.assertTrue(y["q_incomparable_r"])


class TestSvgOutputs(unittest.TestCase):
    def test_outputs_valid_self_contained_deterministic(self):
        with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
            r1 = gv.generate_all(Path(d1))
            r2 = gv.generate_all(Path(d2))
            self.assertEqual(set(r1["paths"]), set(EXPECTED))
            for name in EXPECTED:
                t1 = Path(r1["paths"][name]).read_text(encoding="utf-8")
                t2 = Path(r2["paths"][name]).read_text(encoding="utf-8")
                self.assertEqual(t1, t2, name)
                root = ET.fromstring(t1)
                self.assertEqual(root.tag, f"{{{SVG_NS}}}svg")
                self.assertGreater(int(root.attrib["width"]), 0)
                self.assertGreater(int(root.attrib["height"]), 0)
                self.assertIsNone(re.search(
                    r"<script|href\s*=|xlink:href|url\(|@import|<image", t1, re.I))
                stripped = t1.replace(f'xmlns="{SVG_NS}"', "")
                self.assertNotIn("http", stripped, name)

    def test_required_content(self):
        with tempfile.TemporaryDirectory() as d:
            r = gv.generate_all(Path(d))
            texts = {name: Path(r["paths"][name]).read_text(encoding="utf-8")
                     for name in EXPECTED}
        for needle in ["P3 □ P5", "Perfect binary tree", "Circulant expander",
                       "Cumulative influence |ball(source, t)|",
                       "balanced vertex separator = 3", "balanced vertex separator = 1",
                       "balanced vertex separator = 6", "marked-source t=2 ball = 6, 7, 13",
                       "low diameter/high connectivity is not spatial dimension"]:
            self.assertIn(needle, texts["fig1_grid_expander_tree.svg"])
        for needle in ["2-fold covering map", "Passive rooted views", "equal for h = 0..8",
                       "returns at k = 3", "returns at k = 6", "first separation at depth = 3",
                       "equal at all tested depths 0..6", "local bijection = True",
                       "Krebs &amp; Verbitsky", "Yamashita &amp; Kameda", "not an acyclic"]:
            self.assertIn(needle, texts["fig2_covering_twins.svg"])
        for needle in ["Redundant repetition code", "record injective = True",
                       "exact restore: impossible", "functional reset → 00",
                       "T8 §3.3", "{00,10}", "Ambiguous successor", "Lineage thread",
                       "thread connected = True", "Event identity is not required"]:
            self.assertIn(needle, texts["fig3_repair_lineage.svg"])

    def test_committed_outputs_match_generator(self):
        with tempfile.TemporaryDirectory() as d:
            r = gv.generate_all(Path(d))
            for name in EXPECTED:
                committed = HERE / "outputs" / name
                self.assertTrue(committed.exists(), committed)
                self.assertEqual(committed.read_text(encoding="utf-8"),
                                 Path(r["paths"][name]).read_text(encoding="utf-8"), name)

    def test_readme_runner_and_note_present(self):
        self.assertTrue((HERE / "README.md").exists())
        self.assertTrue((HERE / "run_lab.py").exists())
        self.assertTrue((HERE.parents[3] / "notes" / "computation_as_spacetime" /
                         "wave3" / "R7_visuals.md").exists())


if __name__ == "__main__":
    unittest.main()
