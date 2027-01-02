"""Independent stdlib checks for the Wave-3 M6 visual-story prototype.

Nothing here imports the page's JavaScript: every number is recomputed from
the declared finite definitions, then cross-checked against the committed
Wave-2 lab artifacts and against the self-contained HTML.

Run from the repository root:
    python3 -m unittest experiments/computation_as_spacetime/wave3/visual_story/test_story.py -v
"""
import json
import re
import shutil
import subprocess
import unittest
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
HTML = HERE / "index.html"
L6_RESULTS = REPO / "experiments/computation_as_spacetime/wave2/L6_observer/results.json"
L4_RESULTS = REPO / "experiments/computation_as_spacetime/wave2/L4_compatibility/results.json"

W, T, SEED = 13, 9, (2, 3)


# ---------------------------------------------------------------- fabric ---
def rule80(l, c, r):
    return 1 if (l, c, r) in ((1, 1, 0), (1, 0, 0)) else 0


def simulate():
    row = [0] * W
    for x in SEED:
        row[x] = 1
    rows = [row[:]]
    for _ in range(1, T):
        prev = rows[-1]
        nxt = [0] * W
        for x in range(W):
            l = prev[x - 1] if x > 0 else 0
            r = prev[x + 1] if x + 1 < W else 0
            nxt[x] = rule80(l, prev[x], r)
        rows.append(nxt)
    return rows


def build_fabric():
    rows = simulate()
    events = [(t, x, rows[t][x]) for t in range(T) for x in range(W)]
    idx = {i: (t, x, lab) for i, (t, x, lab) in enumerate(events)}
    covers = []
    for t in range(T - 1):
        for x in range(W):
            for dx in (-1, 0, 1):
                nx = x + dx
                if 0 <= nx < W:
                    covers.append((t * W + x, (t + 1) * W + nx))
    reaches = [set() for _ in events]
    for t in range(T - 2, -1, -1):
        for x in range(W):
            u = t * W + x
            for dx in (-1, 0, 1):
                nx = x + dx
                if 0 <= nx < W:
                    v = (t + 1) * W + nx
                    reaches[u].add(v)
                    reaches[u] |= reaches[v]
    return rows, events, covers, reaches


def comparable(reaches, u, v):
    return v in reaches[u] or u in reaches[v]


def max_matching(nodes, has_edge):
    match_r = {}

    def kuhn(u, seen):
        for v in nodes:
            if not has_edge(u, v) or v in seen:
                continue
            seen.add(v)
            if v not in match_r or kuhn(match_r[v], seen):
                match_r[v] = u
                return True
        return False

    return sum(1 for u in nodes if kuhn(u, set()))


def detect_object(events, reaches):
    zeros = sum(1 for _, _, lab in events if lab == 0)
    ones = len(events) - zeros
    background = 0 if zeros >= ones else 1
    defect = [i for i, (_, _, lab) in enumerate(events) if lab != background]
    seen, comps = set(), []
    for start in defect:
        if start in seen:
            continue
        comp, stack = [], [start]
        seen.add(start)
        while stack:
            u = stack.pop()
            comp.append(u)
            for v in defect:
                if v not in seen and comparable(reaches, u, v):
                    seen.add(v)
                    stack.append(v)
        comps.append(sorted(comp))
    matching = max_matching(defect, lambda u, v: v in reaches[u])
    width = len(defect) - matching
    dp = {}
    height = 0
    order = sorted(defect, key=lambda u: -events[u][0])
    for u in order:
        best = 1
        for v in defect:
            if v in reaches[u]:
                best = max(best, 1 + dp[v])
        dp[u] = best
        height = max(height, best)
    return {
        "counts": [zeros, ones], "background": background, "defect": defect,
        "components": comps, "width": width, "height": height,
    }


# --------------------------------------------------------------- slicing ---
def f1(event):
    t, x, _ = event
    return t


def f2(event):
    t, x, _ = event
    raw = 2 * t + x
    if raw <= 1:
        return 0
    if raw >= 27:
        return 26
    return raw - 1


def analyze_slicing(events, reaches, key_fn):
    fibers = defaultdict(list)
    for i, e in enumerate(events):
        fibers[key_fn(e)].append(i)
    keys = sorted(fibers)
    order_preserving = all(
        key_fn(events[u]) < key_fn(events[v]) for u in range(len(events)) for v in reaches[u]
    )
    antichain = all(
        not comparable(reaches, u, v)
        for members in fibers.values() for u, v in combinations(members, 2)
    )
    adjacent_linked = all(
        any(v in reaches[u] for u in fibers[a] for v in fibers[b])
        for a, b in zip(keys, keys[1:])
    )
    partition = tuple(tuple(sorted(m)) for m in (fibers[k] for k in keys))
    order = sorted(range(len(events)), key=lambda i: (key_fn(events[i]), events[i][0], events[i][1]))
    pos = {i: p for p, i in enumerate(order)}
    linear_extension = all(pos[u] < pos[v] for u in range(len(events)) for v in reaches[u])
    sizes = [len(fibers[k]) for k in keys]
    return {
        "slices": len(keys), "min_size": min(sizes), "max_size": max(sizes),
        "order_preserving": order_preserving, "antichain": antichain,
        "linked": order_preserving and antichain and adjacent_linked,
        "partition": partition, "linear_extension": linear_extension,
        "fibers": dict(fibers),
    }


# ----------------------------------------------------------------- parity ---
def xor_analysis(n, edges):
    assignments = list(product((0, 1), repeat=n))
    per_edge = [sum(1 for a in assignments if (a[i] ^ a[j]) == b) for i, j, b in edges]
    per_pair = [
        sum(1 for a in assignments
            if (a[edges[p][0]] ^ a[edges[p][1]]) == edges[p][2]
            and (a[edges[q][0]] ^ a[edges[q][1]]) == edges[q][2])
        for p, q in combinations(range(len(edges)), 2)
    ]
    sols = ["".join(map(str, a)) for a in assignments
            if all((a[i] ^ a[j]) == b for i, j, b in edges)]
    cycle_xor = 0
    for _, _, b in edges:
        cycle_xor ^= b
    return {
        "total": len(assignments), "per_edge": per_edge, "per_pair": per_pair,
        "solutions": sols, "global_count": len(sols), "cycle_xor": cycle_xor,
    }


# ------------------------------------------------------------ C3/C6 twins ---
def cycle_adj(n):
    return [sorted([(i - 1) % n, (i + 1) % n]) for i in range(n)]


def view_code(n, root, depth):
    adj = cycle_adj(n)

    def rec(prev, cur, rem):
        if rem == 0:
            return "()"
        kids = sorted(rec(cur, nxt, rem - 1) for nxt in adj[cur] if nxt != prev)
        return "(" + "".join(kids) + ")"

    return rec(None, root, depth)


def return_time(n):
    pos = 0
    for k in range(1, n + 1):
        pos = (pos + 1) % n
        if pos == 0:
            return k
    raise AssertionError


class TestStoryData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.events, cls.covers, cls.reaches = build_fabric()
        cls.obj = detect_object(cls.events, cls.reaches)
        cls.f1 = analyze_slicing(cls.events, cls.reaches, f1)
        cls.f2 = analyze_slicing(cls.events, cls.reaches, f2)
        cls.html = HTML.read_text(encoding="utf-8")

    def test_fabric_counts(self):
        self.assertEqual(len(self.events), 117)
        self.assertEqual(len(self.covers), 296)
        self.assertEqual(self.obj["counts"], [99, 18])
        self.assertEqual(self.obj["background"], 0)
        self.assertEqual(len(self.obj["defect"]), 18)
        self.assertEqual(len(self.obj["components"]), 1)
        self.assertEqual(self.obj["width"], 2)
        self.assertEqual(self.obj["height"], 9)

    def test_glider_moves_one_cell_per_layer(self):
        for t in range(T):
            live = [x for x in range(W) if self.rows[t][x] == 1]
            self.assertEqual(live, [2 + t, 3 + t], f"layer {t}")

    def test_slicings(self):
        for name, a in (("f1", self.f1), ("f2", self.f2)):
            self.assertTrue(a["order_preserving"], name)
            self.assertTrue(a["antichain"], name)
            self.assertTrue(a["linked"], name)
            self.assertTrue(a["linear_extension"], name)
        self.assertEqual((self.f1["slices"], self.f1["min_size"], self.f1["max_size"]), (9, 13, 13))
        self.assertEqual((self.f2["slices"], self.f2["min_size"], self.f2["max_size"]), (27, 2, 7))
        self.assertNotEqual(self.f1["partition"], self.f2["partition"])
        # endpoint merges of the tilted slicing
        self.assertEqual(sorted(self.f2["fibers"][0]), [0, 1])          # (0,0),(1,0)
        self.assertEqual(sorted(self.f2["fibers"][26]), [115, 116])    # (11,8),(12,8)

    def test_parity(self):
        tri = xor_analysis(3, [(0, 1, 1), (1, 2, 1), (2, 0, 1)])
        sq = xor_analysis(4, [(0, 1, 1), (1, 2, 1), (2, 3, 1), (3, 0, 1)])
        self.assertEqual((tri["total"], tri["per_edge"], tri["per_pair"], tri["global_count"], tri["cycle_xor"]),
                         (8, [4, 4, 4], [2, 2, 2], 0, 1))
        self.assertEqual((sq["total"], sq["per_edge"], sq["per_pair"], sq["global_count"], sq["cycle_xor"]),
                         (16, [8, 8, 8, 8], [4, 4, 4, 4, 4, 4], 2, 0))
        self.assertEqual(sq["solutions"], ["0101", "1010"])

    def test_twins(self):
        for h in range(9):
            self.assertEqual(view_code(3, 0, h), view_code(6, 0, h), f"depth {h}")
        self.assertEqual(view_code(3, 0, 2), "((())(()))")
        self.assertEqual(return_time(3), 3)
        self.assertEqual(return_time(6), 6)

    def test_cross_check_wave2_l6_results(self):
        d = json.loads(L6_RESULTS.read_text(encoding="utf-8"))
        pair = d["graph_fabric"]["c3_c6_covering_pair"]
        self.assertEqual(pair["C3_active_return_time"], 3)
        self.assertEqual(pair["C6_active_return_time"], 6)
        self.assertTrue(pair["infinite_passive_views_equal"])
        self.assertTrue(pair["passive_views_equal_all_tested_depths"])
        self.assertEqual(pair["C3_view_depth_2"], "((())(()))")
        self.assertEqual(pair["C6_view_depth_2"], "((())(()))")

    def test_cross_check_wave2_l4_results(self):
        d = json.loads(L4_RESULTS.read_text(encoding="utf-8"))
        tri = d["summary"]["headline"]["parity_triangle"]
        self.assertEqual(tri["global_sections"], 0)
        self.assertTrue(tri["pairwise_consistent"])
        self.assertTrue(tri["arc_consistent"])

    def test_html_self_contained(self):
        stripped = self.html.replace("http://www.w3.org/2000/svg", "")  # required SVG namespace, not a network fetch
        for banned in (r"<script[^>]+src=", r"href=", r"https?://", r"@import", r"<img\b", r"url\("):
            self.assertIsNone(re.search(banned, stripped, flags=re.I),
                              f"external reference matched {banned}")
        self.assertIn("<noscript>", self.html)
        self.assertIn("STORY-CORE-BEGIN", self.html)
        self.assertIn("STORY-CORE-END", self.html)

    def test_html_contains_headline_facts(self):
        # Headline numbers are computed at runtime and checked by test_core.mjs;
        # here we check that the page keeps its scope labels and disclaimer text.
        for needle in ("Complete causal fabric", "rule 80", "ESTABLISHED", "BOUNDARY", "OPEN",
                       "background-relative", "not a quantum-contextuality model",
                       "not a general theorem and not a physical claim"):
            self.assertIn(needle, self.html)

    def test_node_core_and_interaction(self):
        if shutil.which("node") is None:
            self.skipTest("node not installed")
        proc = subprocess.run(["node", str(HERE / "test_core.mjs")],
                              capture_output=True, text=True, cwd=str(REPO), timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
        payload = json.loads(proc.stdout)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["computed"]["events"], 117)
        self.assertEqual(payload["computed"]["covers"], 296)
        self.assertEqual(payload["computed"]["defect"]["width"], 2)
        self.assertEqual(payload["computed"]["defect"]["height"], 9)


if __name__ == "__main__":
    unittest.main(verbosity=2)
