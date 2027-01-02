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
        self.assertEqual(len(self.data["sources"]), 6)
        for key, rec in self.data["sources"].items():
            raw = (GEN.ROOT / rec["path"]).read_bytes()
            self.assertEqual(rec["sha256"], hashlib.sha256(raw).hexdigest(), key)
            self.assertEqual(len(rec["sha256"]), 64)
            self.assertTrue((GEN.ROOT / rec["path"]).is_file())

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
        for panel in ("panel-ca", "panel-fol", "panel-gen", "panel-con", "panel-obs", "panel-note"):
            self.assertIn(panel, self.parser.ids)
        for needle in ("Rule 80", "Foliations", "Generativity", "Conflict / contextuality",
                       "Covering twins", "C3 vs C6", "Parity triangle", "K4 proper 3-coloring"):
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

    def test_accessibility_structure(self):
        self.assertGreaterEqual(self.parser.roles.count("tab"), 6)
        self.assertGreaterEqual(self.parser.roles.count("tabpanel"), 6)
        self.assertEqual(self.parser.roles.count("tablist"), 1)
        self.assertGreaterEqual(sum(1 for _, a in self.parser.attrs if "aria-live" in a), 5)
        self.assertGreaterEqual(sum(1 for _, a in self.parser.attrs if "aria-label" in a), 8)
        for needle in ("aria-selected", "Skip to explorer", "<noscript>", "Legend for Rule 80 spacetime",
                       "prefers-reduced-motion", "focus-visible", "ArrowRight", "ev.key === \"Enter\"",
                       "slice colors:", "filled = 1, hollow = 0"):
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

    def test_node_core_and_syntax(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed; Python exact checks still ran")
        res = subprocess.run([node, str(HERE / "test_core.mjs")], capture_output=True, text=True, timeout=60)
        self.assertEqual(res.returncode, 0, res.stdout + "\n" + res.stderr)
        self.assertIn("exact checks passed", res.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
