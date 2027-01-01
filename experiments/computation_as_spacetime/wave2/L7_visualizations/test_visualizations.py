#!/usr/bin/env python3
"""Tests for the L7 stdlib-only visualization generator."""

from __future__ import annotations

import re
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import generate_visualizations as gv  # noqa: E402

SVG_NS = "http://www.w3.org/2000/svg"


class TestFabricAndGlider(unittest.TestCase):
    def test_rule80_truth_table_and_pair_glider(self):
        table = gv.eca_table(80)
        expected = {
            (1, 1, 1): 0, (1, 1, 0): 1, (1, 0, 1): 0, (1, 0, 0): 1,
            (0, 1, 1): 0, (0, 1, 0): 0, (0, 0, 1): 0, (0, 0, 0): 0,
        }
        self.assertEqual(table, expected)
        number = sum(table[n] << (7 - i) for i, n in enumerate(
            [(1, 1, 1), (1, 1, 0), (1, 0, 1), (1, 0, 0),
             (0, 1, 1), (0, 1, 0), (0, 0, 1), (0, 0, 0)]))
        self.assertEqual(number, 80)

        grid = gv.simulate_eca()
        self.assertEqual(len(grid), 9)
        for t, row in enumerate(grid):
            ones = [x for x, v in enumerate(row) if v == 1]
            self.assertEqual(ones, [2 + t, 3 + t], f"row {t}")

    def test_complete_fabric_events_covers_and_order(self):
        fabric = gv.build_fabric()
        events = fabric["events"]
        covers = fabric["covers"]
        self.assertEqual(len(events), 13 * 9)
        self.assertEqual(len(covers), 8 * (2 + 11 * 3 + 2))
        self.assertEqual(len(covers), 296)
        self.assertEqual(set(events), {(x, t) for x in range(13) for t in range(9)})
        # covers are exactly radius-1 one-step edges
        for u, v in covers:
            self.assertEqual(v[1], u[1] + 1)
            self.assertLessEqual(abs(v[0] - u[0]), 1)
        # transitive closure equals the finite light-cone order on the open box
        reaches = fabric["reaches"]
        for u in events:
            self.assertNotIn(u, reaches[u])
            for v in events:
                expected = v[1] > u[1] and abs(v[0] - u[0]) <= v[1] - u[1]
                self.assertEqual(v in reaches[u], expected, (u, v))

    def test_object_detection_uses_only_order_and_labels(self):
        fabric = gv.build_fabric()
        det = gv.detect_intrinsic_object(fabric)
        self.assertEqual(det["background_label"], 0)
        self.assertEqual(det["label_counts"], {0: 99, 1: 18})
        self.assertTrue(det["unique_component"])
        self.assertEqual(det["component_count"], 1)
        expected = {(2 + t, t) for t in range(9)} | {(3 + t, t) for t in range(9)}
        self.assertEqual(set(det["object_events"]), expected)
        self.assertEqual(len(det["object_events"]), 18)
        self.assertEqual(gv.poset_width(det["object_events"], fabric["reaches"]), 2)
        self.assertEqual(gv.poset_height(det["object_events"], fabric["reaches"]), 9)
        self.assertTrue(gv.cover_connected(det["object_events"], fabric["covers"]))

        # Relabel events by opaque ids: coordinates are not needed.
        ids = {e: f"ev{i}" for i, e in enumerate(fabric["events"])}
        relabelled = {
            "events": list(ids.values()),
            "labels": {ids[e]: fabric["labels"][e] for e in fabric["events"]},
            "reaches": {ids[u]: {ids[v] for v in fabric["reaches"][u]}
                        for u in fabric["events"]},
        }
        det2 = gv.detect_intrinsic_object(relabelled)
        self.assertEqual(len(det2["object_events"]), 18)
        self.assertEqual(det2["component_count"], 1)
        self.assertEqual(det2["background_label"], 0)

    def test_detection_is_translation_equivariant(self):
        base = gv.detect_intrinsic_object(gv.build_fabric())
        shifted = gv.detect_intrinsic_object(gv.build_fabric(width=15, seeds=(4, 5)))
        self.assertEqual(len(shifted["object_events"]), 18)
        expected = {(e[0] + 2, e[1]) for e in base["object_events"]}
        self.assertEqual(set(shifted["object_events"]), expected)
        self.assertEqual(gv.poset_width(shifted["object_events"],
                                        gv.build_fabric(width=15, seeds=(4, 5))["reaches"]), 2)


class TestFoliations(unittest.TestCase):
    def setUp(self):
        self.fabric = gv.build_fabric()
        self.std = gv.analyze_slicing(self.fabric, gv.standard_slice)
        self.tilt = gv.analyze_slicing(self.fabric, gv.tilted_slice)

    def test_two_distinct_linked_antichain_foliations(self):
        events = set(self.fabric["events"])
        for an in (self.std, self.tilt):
            self.assertTrue(an["order_preserving"])
            self.assertTrue(an["antichain_fibers"])
            self.assertTrue(an["adjacent_linked"])
            self.assertTrue(an["linked_foliation"])
            covered = set()
            for members in an["fibers"].values():
                covered.update(members)
            self.assertEqual(covered, events)
            # each distinct slice key contributes a disjoint fiber
            self.assertEqual(sum(len(m) for m in an["fibers"].values()), len(events))
        self.assertEqual(self.std["slice_count"], 9)
        self.assertEqual(self.tilt["slice_count"], 27)
        self.assertEqual(self.std["partition"] != self.tilt["partition"], True)
        self.assertEqual([len(m) for m in self.std["fibers"].values()], [13] * 9)
        sizes = [len(m) for m in self.tilt["fibers"].values()]
        self.assertEqual((min(sizes), max(sizes)), (2, 7))

    def test_distinguishing_pairs_and_refining_linearizations(self):
        # (0,0) and (1,0) are same-slice under the tilted map, different under T_h.
        self.assertEqual(gv.standard_slice((0, 0)), gv.standard_slice((1, 0)))
        self.assertEqual(gv.tilted_slice((0, 0)), gv.tilted_slice((1, 0)))
        # (0,0) < (0,1) must be different slices in both.
        self.assertNotEqual(gv.standard_slice((0, 0)), gv.standard_slice((0, 1)))
        self.assertNotEqual(gv.tilted_slice((0, 0)), gv.tilted_slice((0, 1)))
        for fn in (gv.standard_slice, gv.tilted_slice):
            order = gv.slicing_linearization(self.fabric, fn)
            self.assertTrue(gv.is_linear_extension(self.fabric, order))
        lin_std = gv.slicing_linearization(self.fabric, gv.standard_slice)
        lin_tilt = gv.slicing_linearization(self.fabric, gv.tilted_slice)
        self.assertNotEqual(lin_std, lin_tilt)


class TestParityObstruction(unittest.TestCase):
    def test_triangle_local_but_no_global_section(self):
        tri = gv.parity_triangle_analysis()
        self.assertEqual(tri["total_assignments"], 8)
        self.assertEqual(tri["pair_counts"], [4, 4, 4])
        self.assertEqual(tri["edge_pair_counts"], [2, 2, 2])
        self.assertEqual(tri["global_count"], 0)
        self.assertEqual(tri["global_solutions"], [])
        # Odd parity around the cycle: sum of RHS = 3 = 1 mod 2, LHS = 0.
        self.assertEqual(sum(b for _, _, b in tri["edges"]) % 2, 1)

    def test_square_two_global_sections(self):
        sq = gv.parity_square_analysis()
        self.assertEqual(sq["total_assignments"], 16)
        self.assertEqual(sq["pair_counts"], [8, 8, 8, 8])
        self.assertEqual(sq["edge_pair_counts"], [4] * 6)
        self.assertEqual(sq["global_count"], 2)
        self.assertEqual(sq["global_solutions"], ["0101", "1010"])
        self.assertEqual(sum(b for _, _, b in sq["edges"]) % 2, 0)


class TestSvgOutputs(unittest.TestCase):
    EXPECTED = [
        "fig1_ca_glider_fabric.svg",
        "fig2_foliations.svg",
        "fig3_parity_obstruction.svg",
    ]

    def test_generate_outputs_valid_self_contained_and_deterministic(self):
        with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
            r1 = gv.generate_all(Path(d1))
            r2 = gv.generate_all(Path(d2))
            self.assertEqual(set(r1["paths"]), set(self.EXPECTED))
            for name in self.EXPECTED:
                p1 = Path(d1) / name
                p2 = Path(d2) / name
                text = p1.read_text(encoding="utf-8")
                self.assertEqual(text, p2.read_text(encoding="utf-8"))
                root = ET.fromstring(text)
                self.assertEqual(root.tag, f"{{{SVG_NS}}}svg")
                self.assertGreater(int(root.attrib["width"]), 0)
                self.assertGreater(int(root.attrib["height"]), 0)
                # self-contained: no scripts, external references, CSS imports or URLs
                self.assertIsNone(re.search(
                    r"<script|href\s*=|xlink:href|url\(|@import|<image", text, re.I))
                stripped = text.replace(f'xmlns="{SVG_NS}"', "")
                self.assertNotIn("http", stripped)

    def test_required_content_in_figures(self):
        with tempfile.TemporaryDirectory() as d:
            r = gv.generate_all(Path(d))
            fig1 = Path(r["paths"]["fig1_ca_glider_fabric.svg"]).read_text(encoding="utf-8")
            fig2 = Path(r["paths"]["fig2_foliations.svg"]).read_text(encoding="utf-8")
            fig3 = Path(r["paths"]["fig3_parity_obstruction.svg"]).read_text(encoding="utf-8")
        for needle in ["ECA rule 80", "unique maximal comparability-connected defect component",
                       "|D| = 18", "width(D) = 2", "height(D) = 9", "background-relative"]:
            self.assertIn(needle, fig1)
        for needle in ["T_h(x,t) = t", "S(x,t) = 2t + x", "linked foliation = True",
                       "9 slices", "27 slices", "same intrinsic order"]:
            self.assertIn(needle, fig2)
        for needle in ["0/8 global assignments", "2/16 assignments satisfy all four edges",
                       "each pair of edges 4/16", "Abramsky &", "arXiv:1102.0264",
                       "no quantum-measurement or physical claim"]:
            self.assertIn(needle, fig3)

    def test_committed_outputs_match_generator(self):
        with tempfile.TemporaryDirectory() as d:
            r = gv.generate_all(Path(d))
            for name in self.EXPECTED:
                committed = HERE / "outputs" / name
                self.assertTrue(committed.exists(), committed)
                fresh = Path(r["paths"][name]).read_text(encoding="utf-8")
                self.assertEqual(committed.read_text(encoding="utf-8"), fresh, name)

    def test_readme_and_note_present(self):
        self.assertTrue((HERE / "README.md").exists())
        self.assertTrue((HERE.parents[3] / "notes" / "computation_as_spacetime" /
                         "wave2" / "L7_visualizations.md").exists())


if __name__ == "__main__":
    unittest.main()
