#!/usr/bin/env python3
"""R9 explorer tests (Python standard library + optional Node core check).

Run:
    python3 -m unittest discover -s experiments/computation_as_spacetime/wave4/R9_explorer -p 'test_*.py' -v
    node experiments/computation_as_spacetime/wave4/R9_explorer/test_core.mjs
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent


def load_generator():
    spec = importlib.util.spec_from_file_location("r9_generate_explorer", HERE / "generate_explorer.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


GEN = load_generator()
INDEX = HERE / "index.html"
TEMPLATE = HERE / "template.html"


def embedded_data(html: str) -> dict:
    marker = '<script id="lab-data" type="application/json">'
    assert marker in html
    payload = html.split(marker, 1)[1].split("</script>", 1)[0]
    return json.loads(payload)


class TagCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
        self.ids = []
        self.roles = []
        self.attrs = []

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        d = dict(attrs)
        self.attrs.append((tag, d))
        if "id" in d:
            self.ids.append(d["id"])
        if "role" in d:
            self.roles.append(d["role"])


class TestExplorer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = INDEX.read_text(encoding="utf-8")
        cls.data = embedded_data(cls.html)
        cls.parser = TagCollector()
        cls.parser.feed(cls.html)

    def test_committed_index_is_fresh_and_deterministic(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            pa = GEN.generate(Path(a))
            pb = GEN.generate(Path(b))
            self.assertEqual(pa.read_bytes(), pb.read_bytes())
            self.assertEqual(pa.read_bytes(), INDEX.read_bytes())
            self.assertNotIn("__LAB_DATA__", pa.read_text(encoding="utf-8"))

    def test_embedded_data_equals_independent_build(self):
        self.assertEqual(self.data, GEN.build_data())

    def test_source_hashes_match_committed_json(self):
        self.assertEqual(len(self.data["sources"]), 10)
        for key, rec in self.data["sources"].items():
            path = GEN.ROOT / rec["path"]
            self.assertTrue(path.is_file())
            self.assertEqual(len(rec["sha256"]), 64)
            if key == "wave2_L1":
                # Volatile L1 run metadata must not invalidate the embedded hash.
                obj = json.loads(path.read_text(encoding="utf-8"))
                core = {k: v for k, v in obj.items()
                        if k not in ("runtime_seconds", "generated_utc")}
                expected = hashlib.sha256(json.dumps(
                    core, sort_keys=True, separators=(",", ":"),
                    ensure_ascii=True).encode("utf-8")).hexdigest()
                self.assertEqual(rec["sha256"], expected, key)
                self.assertEqual(rec.get("hash_scope"), "canonical_core")
                self.assertEqual(rec.get("excluded_volatile_fields"),
                                 ["runtime_seconds", "generated_utc"])
            else:
                raw = path.read_bytes()
                self.assertEqual(rec["sha256"], hashlib.sha256(raw).hexdigest(), key)
                self.assertEqual(rec.get("hash_scope"), "raw_file")

    def test_l1_source_digest_ignores_volatile_fields(self):
        path = GEN.ROOT / GEN.SOURCES["wave2_L1"]
        obj = json.loads(path.read_text(encoding="utf-8"))
        core = {k: v for k, v in obj.items()
                if k not in ("runtime_seconds", "generated_utc")}
        base = GEN.canonical_core_sha256(core)
        mutated = dict(obj)
        mutated["runtime_seconds"] = float(obj.get("runtime_seconds", 0)) + 123.45
        mutated["generated_utc"] = "2099-01-01T00:00:00Z"
        core_mut = {k: v for k, v in mutated.items()
                    if k not in ("runtime_seconds", "generated_utc")}
        self.assertEqual(base, GEN.canonical_core_sha256(core_mut))
        self.assertEqual(self.data["sources"]["wave2_L1"]["sha256"], base)

    def test_self_containment_no_external_resources(self):
        html = self.html
        low = html.lower()
        # The only permitted http occurrence is the SVG namespace literal in JS.
        stripped = low.replace("http://www.w3.org/2000/svg", "")
        self.assertNotIn("http://", stripped)
        self.assertNotIn("https://", stripped)
        for needle in ("<script src", "<link", "@import", "url(", "<img", "xlink:href",
                       " src=", "srcset=", "@font-face", "//cdn", "integrity=", "crossorigin",
                       "window.fetch", "xmlhttprequest", "websocket", "eventsource"):
            self.assertNotIn(needle, low, needle)
        self.assertNotIn(str(GEN.ROOT), html)
        self.assertNotIn("__LAB_DATA__", html)

    def test_required_explorations_present(self):
        for panel in ("panel-ca", "panel-fol", "panel-gen", "panel-con", "panel-obs", "panel-note", "panel-tensor", "panel-geo"):
            self.assertIn(panel, self.parser.ids)
        for needle in ("Rule 80", "Foliations", "Generativity", "Conflict / contextuality",
                       "Covering twins", "C3 vs C6", "Parity triangle", "K4 proper 3-coloring",
                       "star-of-corners", "Tensor factorization", "Reconstructed geometry",
                       "T13-C non-forcing", "Declared factorization and class",
                       "Supplied vs reconstructed", "Parity tensor: real vs Boolean rank"):
            self.assertIn(needle, self.html)
        self.assertEqual(self.data["ca"]["rule80"]["event_count"], 117)
        self.assertEqual(self.data["generativity"]["n_examples"], 480)
        self.assertEqual(self.data["conflict"]["parity_triangle"]["global_count"], 0)
        self.assertEqual(self.data["observer"]["c3c6"]["C3_active_return_time"], 3)

    def test_exact_headline_values_embedded(self):
        d = self.data
        self.assertEqual(d["ca"]["rule80"]["cover_count"], 296)
        self.assertEqual(d["ca"]["rule80"]["label_counts"], {"0": 99, "1": 18})
        self.assertEqual(d["ca"]["rule80"]["defect_count"], 18)
        self.assertEqual(d["ca"]["rule80"]["defect_width"], 2)
        self.assertEqual(d["ca"]["rule80"]["defect_height"], 9)
        self.assertEqual(d["ca"]["rule80"]["foliations"]["F1"]["slice_count"], 9)
        self.assertEqual(d["ca"]["rule80"]["foliations"]["F2"]["slice_count"], 27)
        self.assertEqual(d["conflict"]["k4"]["proper_count"], 0)
        self.assertEqual(d["conflict"]["parity_square"]["global_count"], 2)
        self.assertEqual(d["conflict"]["join_tree"]["global_section_count"], 24)
        self.assertEqual(d["generativity"]["blinding"]["balanced_accuracy"], 0.9938)
        self.assertEqual(d["observer"]["twins"]["sheet2"]["num_events"], 8)
        self.assertEqual(d["observer"]["twins"]["sheet3"]["num_configurations"], 16)
        # Panel 7: star-of-corners exact values
        tf = d["tensor_factorization"]
        self.assertEqual(tf["m_values"], [2, 3, 4, 5])
        for m, size, beta, bp, L1, unc_l1, unc_peak, unc_total, min_peak, min_total, pprem, tprem, nalloc in (
            (2, 7, 2, 3, 2, 1, 3, 6, 4, 7, 1, 1, 3),
            (3, 10, 3, 4, 6, 2, 4, 8, 5, 10, 1, 2, 6),
            (4, 13, 4, 5, 12, 3, 5, 10, 6, 12, 1, 2, 11),
            (5, 16, 5, 6, 20, 4, 6, 12, 8, 15, 2, 3, 17),
        ):
            c = tf["cases"][str(m)]
            self.assertEqual(c["relation_size"], size)
            self.assertEqual(c["beta"], beta)
            self.assertEqual(c["bp"], bp)
            self.assertEqual(c["L1_unstratified"], L1)
            self.assertEqual(c["unrestricted"]["L1_cov"], unc_l1)
            self.assertEqual(c["unrestricted"]["peak"], unc_peak)
            self.assertEqual(c["unrestricted"]["total"], unc_total)
            self.assertEqual(c["unrestricted"]["nerve"]["components"], 1)
            self.assertEqual(c["unrestricted"]["nerve"]["H1_gf2"], 0)
            self.assertEqual(c["lossless_min"]["peak"], min_peak)
            self.assertEqual(c["lossless_min"]["total"], min_total)
            self.assertEqual(c["lossless_min"]["peak_premium"], pprem)
            self.assertEqual(c["lossless_min"]["total_premium"], tprem)
            self.assertEqual(len(c["valid_allocations"]), nalloc)
            for a in c["valid_allocations"]:
                self.assertEqual(a["L1_cov"], 0)
                self.assertEqual(a["nerve_components"], m)
                self.assertEqual(a["nerve_H1_gf2"], 0)
        pt = tf["parity_tensor"]
        self.assertEqual((pt["real_rank"], pt["boolean_rank"]), (2, 4))
        self.assertEqual(pt["flatten_rank"], 2)
        self.assertTrue(pt["real_decomposition_verified"])
        self.assertEqual((pt["boolean_box_count"], pt["boolean_max_box_size"]), (4, 1))
        self.assertEqual(pt["l4_cross_check"], {"real_rank": 2, "boolean_rank": 4})
        self.assertEqual(pt["r8_parity_E3_beta_A1"], 4)
        self.assertEqual(tf["r8_cross_check"]["recomputed_box_closure"], 4)
        self.assertEqual(tf["r8_cross_check"]["recomputed_join_loss"], 1)
        self.assertEqual(tf["r8_cross_check"]["recomputed_ord"], 2)
        self.assertEqual(tf["r8_cross_check"]["recomputed_missing_corner"], [[2, 2]])
        self.assertEqual(tf["r12_operational_anchor"]["round34_positive_premium"]["peak_premium"], 3)
        self.assertEqual(tf["r12_operational_anchor"]["round34_positive_premium"]["min_peak_unrestricted"], 3)
        self.assertEqual(tf["r12_operational_anchor"]["round34_positive_premium"]["min_peak_lossless"], 6)
        self.assertEqual(tf["r12_operational_anchor"]["round34_positive_premium"]["total_premium"], 3)
        self.assertEqual(tf["r12_operational_anchor"]["exhaustive_R3_A1"]["premium_peak_distribution"], {"0": 72})
        self.assertEqual(tf["r12_operational_anchor"]["exhaustive_R4_grid_A1"]["premium_peak_distribution"], {"0": 24})
        self.assertEqual(tf["r12_operational_anchor"]["witness_replay"]["raw_join_loss"], 1)
        # Panel 8: exact R3/R14 geometry carriers
        geo = d["geometry"]
        self.assertEqual(geo["carrier_ids"], ["torus_6x6", "rewired_torus_6x6", "cycle_36", "path_36", "binary_tree_heap_36", "random_4regular_36"])
        self.assertEqual([geo["carriers"][cid]["n"] for cid in geo["carrier_ids"]], [36] * 6)
        self.assertEqual([geo["carriers"][cid]["edges"] for cid in geo["carrier_ids"]], [72, 72, 36, 35, 35, 72])
        self.assertEqual([geo["carriers"][cid]["diameter"] for cid in geo["carrier_ids"]], [6, 5, 18, 35, 9, 4])
        for cid in ("torus_6x6", "rewired_torus_6x6", "random_4regular_36"):
            self.assertEqual(geo["carriers"][cid]["degree_sequence"], "4" * 36)
        tor = geo["carriers"]["torus_6x6"]
        rew = geo["carriers"]["rewired_torus_6x6"]
        self.assertEqual(tor["degree_sequence"], rew["degree_sequence"])
        self.assertEqual((tor["diameter"], rew["diameter"]), (6, 5))
        self.assertEqual((tor["ball_mean_by_radius"][2], round(rew["ball_mean_by_radius"][2], 4)), (13.0, 15.7222))
        self.assertEqual((tor["doubling_r14"]["r1"]["cover_greedy_max"], rew["doubling_r14"]["r1"]["cover_greedy_max"]), (4, 7))
        self.assertEqual((tor["separator_r14"]["lower_bound"], tor["separator_r14"]["upper_bound_bfs_cut"]), (4, 8))
        self.assertEqual((rew["separator_r14"]["lower_bound"], rew["separator_r14"]["upper_bound_bfs_cut"]), (4, 8))
        self.assertEqual(geo["carriers"]["cycle_36"]["separator_r14"]["value"], 2)
        self.assertEqual(geo["carriers"]["path_36"]["separator_r14"]["value"], 1)
        self.assertEqual(geo["carriers"]["binary_tree_heap_36"]["separator_r14"]["value"], 1)
        self.assertEqual(geo["carriers"]["random_4regular_36"]["separator_r14"]["upper_bound_bfs_cut"], 9)
        for cid in geo["carrier_ids"]:
            c = geo["carriers"][cid]
            self.assertTrue(c["repair"]["pass"])
            self.assertEqual(c["repair"]["max_heal_time"], 3)
            self.assertEqual(c["repair"]["n_failures"], 0)
            self.assertTrue(c["code"]["pass"])
            self.assertEqual(c["code"]["exact_min_distance"], 4)
            self.assertTrue(c["accumulation"]["pass"])
            self.assertFalse(c["accumulation"]["endogenous_growth_claimed"])
            self.assertEqual(c["effective_dependence"]["mean_local_effective_slots"], 1.0)
        self.assertEqual([geo["carriers"][cid]["accumulation"]["n_blocks_capacity"] for cid in geo["carrier_ids"]], [2, 2, 6, 6, 3, 2])
        self.assertEqual([geo["carriers"][cid]["effective_dependence"]["syntactic_cone_radius3"]["mean"] for cid in geo["carrier_ids"]], [23.0, 31.5, 7.0, 6.5, 9.0, 29.0])
        self.assertEqual(geo["carriers"]["torus_6x6"]["r3_reconstruction"]["edge_f1"], 0.666667)
        self.assertEqual(geo["carriers"]["cycle_36"]["r3_reconstruction"]["edge_f1"], 1.0)
        self.assertEqual(geo["carriers"]["path_36"]["r3_reconstruction"]["predicted_class"], "1d_ordered")
        self.assertEqual(geo["carriers"]["binary_tree_heap_36"]["r3_reconstruction"]["predicted_class"], "tree")
        self.assertTrue(geo["carriers"]["torus_6x6"]["r3_reconstruction"]["exact_same_graph"])
        self.assertFalse(geo["carriers"]["random_4regular_36"]["r3_reconstruction"]["exact_same_graph"])
        self.assertEqual(len(geo["r3_reference"]), 6)
        self.assertEqual(geo["r3_reference"][4]["edge_f1"], 0.911392)
        self.assertEqual(geo["r3_reference"][5]["edge_f1"], 0.86747)
        self.assertEqual(geo["r3_boundary_controls"]["c4_torus_equals_q4"]["bijection"], True)
        self.assertEqual(geo["r3_boundary_controls"]["grid_4x4_torus_observer"]["predicted_class"], "low_diameter")
        self.assertEqual(geo["non_forcing"]["n_carriers"], 6)
        self.assertTrue(geo["non_forcing"]["same_rule_hash_all_carriers"])
        self.assertEqual(geo["non_forcing"]["max_heal_times"], [3])
        self.assertEqual(geo["non_forcing"]["local_effective_slots"], [1.0])
        self.assertEqual(geo["torus_vs_rewired"]["torus_diameter"], 6)
        self.assertEqual(geo["torus_vs_rewired"]["rewired_diameter"], 5)
        self.assertEqual(geo["torus_vs_rewired"]["degree_sequence_shared"], "4" * 36)

    def test_accessibility_structure(self):
        self.assertGreaterEqual(self.parser.roles.count("tab"), 8)
        self.assertGreaterEqual(self.parser.roles.count("tabpanel"), 8)
        self.assertEqual(self.parser.roles.count("tablist"), 1)
        self.assertGreaterEqual(sum(1 for _, a in self.parser.attrs if "aria-live" in a), 8)
        self.assertGreaterEqual(sum(1 for _, a in self.parser.attrs if "aria-label" in a), 16)
        for needle in ("aria-selected", "Skip to explorer", "<noscript>", "Legend for Rule 80 spacetime",
                       "prefers-reduced-motion", "focus-visible", "ArrowRight", "ev.key === \"Enter\"",
                       "slice colors:", "filled = 1, hollow = 0",
                       "Legend for the current star-of-corners chart boxes",
                       "Legend for the carrier view", "supplied carrier edge",
                       "Fill/text and the table below encode ball membership"):
            self.assertIn(needle, self.html)
        # No color-only encoding: legends and status text describe every swatch/role.
        self.assertIn("label 0 (background, 99 events)", self.html)
        self.assertIn("defect support D", self.html)

    def test_html_structure_and_scripts(self):
        self.assertEqual(self.html.lower().count("<!doctype html>"), 1)
        self.assertEqual(self.html.lower().count("</html>"), 1)
        self.assertEqual(len(re.findall(r"<script\b", self.html)), 3)
        self.assertEqual(len(re.findall(r"</script>", self.html)), 3)
        self.assertIn('<script id="lab-data"', self.html)
        self.assertIn('<script id="lab-core">', self.html)
        self.assertIn('<script id="lab-app">', self.html)
        self.assertIn('type="application/json"', self.html)
        # Titles/descriptions for SVG figures are created and labels are present.
        self.assertIn("svgEl(\"desc\"", self.html)
        self.assertIn("svgEl(\"title\"", self.html)

    def test_template_and_generator_present(self):
        self.assertTrue(TEMPLATE.is_file())
        self.assertIn("__LAB_DATA__", TEMPLATE.read_text(encoding="utf-8"))
        self.assertTrue((HERE / "test_core.mjs").is_file())
        self.assertTrue((HERE / "README.md").is_file())
        self.assertTrue((HERE / "generate_explorer.py").is_file())

    def test_new_panel_independent_recomputations(self):
        # Recompute star-of-corners invariants directly from generator definitions.
        for m in (2, 3, 4, 5):
            E = set(GEN.star_relation(m))
            S = list(range(m + 1))
            boxes = GEN.boxes_inside_relation(E, S, S)
            self.assertEqual(len(E), 3 * m + 1)
            self.assertEqual(GEN.minimum_box_cover(E, boxes), m)
            self.assertEqual(GEN.minimum_box_partition(E, boxes), m + 1)
            self.assertEqual((m + 1) ** 2 - len(E), m * (m - 1))
            unc = GEN.star_allocation(m, 1, 1)
            self.assertEqual((unc["L1_cov"], unc["peak"], unc["total"]), (m - 1, m + 1, 2 * m + 2))
            self.assertEqual(unc["nerve"]["components"], 1)
            self.assertEqual(unc["nerve"]["H1_gf2"], 0)
            opt = self.data["tensor_factorization"]["cases"][str(m)]["optimal_allocation"]
            loss = GEN.star_allocation(m, opt["r"], opt["s"])
            self.assertTrue(loss["valid_lossless"])
            self.assertEqual(loss["L1_cov"], 0)
            self.assertEqual(loss["nerve"]["components"], m)
        # Recompute one exact R14 carrier metric and live doubling spot check.
        adj = GEN.g_torus(6)
        D = GEN.g_all_distances(adj)
        self.assertEqual(GEN.g_diameter_stats(D), {"diameter": 6, "radius": 6, "mean_distance": 3.0})
        live = GEN.g_live_check(adj, D, 0, 2)
        self.assertEqual((live["ball_size"], live["shell_size"], live["half_radius"]), (13, 8, 1))
        self.assertEqual((live["packing_lower"], live["greedy_upper"], live["exact"]), (1, 4, False))
        self.assertEqual(self.data["geometry"]["carriers"]["torus_6x6"]["spot_checks_center0"][2], live)

    def test_node_core_and_syntax(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed; Python exact checks still ran")
        res = subprocess.run([node, str(HERE / "test_core.mjs")], capture_output=True, text=True, timeout=60)
        self.assertEqual(res.returncode, 0, res.stdout + "\n" + res.stderr)
        self.assertIn("exact checks passed", res.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
