#!/usr/bin/env python3
"""Independent checks for the W8-J dynamical geometry finite lab.

Does not import the producer. Rebuilds graphs, distances, views, posets and
linear-extension certificates from scratch, then compares against results.json.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
RESULTS = HERE / "results.json"
PRODUCER = HERE / "w8j_lab.py"


def load():
    return json.loads(RESULTS.read_text(encoding="utf-8"))


def adj_from_edges(n, edges):
    adj = [set() for _ in range(n)]
    for u, v in edges:
        if u != v:
            adj[u].add(v)
            adj[v].add(u)
    return [frozenset(s) for s in adj]


def bfs(adj, s, removed=frozenset()):
    if s in removed:
        return {}
    dist = {s: 0}
    q = [s]
    for u in q:
        for v in sorted(adj[u]):
            if v in removed or v in dist:
                continue
            dist[v] = dist[u] + 1
            q.append(v)
    return dist


def diam(n, adj, removed=frozenset()):
    verts = [v for v in range(n) if v not in removed]
    ds = [bfs(adj, v, removed) for v in range(n)]
    best = 0
    for u in verts:
        for v in verts:
            if v not in ds[u]:
                return None
            best = max(best, ds[u][v])
    return best


def diametral_pair(n, adj):
    ds = [bfs(adj, v) for v in range(n)]
    best = (-1, None)
    for i in range(n):
        for j in range(i + 1, n):
            if j in ds[i]:
                d = ds[i][j]
                if d > best[0] or (d == best[0] and (best[1] is None or (i, j) < best[1])):
                    best = (d, (i, j))
    return best[1], best[0]


def shortest_path(adj, s, t):
    pred = {s: None}
    q = [s]
    for u in q:
        for v in sorted(adj[u]):
            if v not in pred:
                pred[v] = u
                if v == t:
                    path = [t]
                    while pred[path[-1]] is not None:
                        path.append(pred[path[-1]])
                    return list(reversed(path))
                q.append(v)
    return None


def most_vital(n, adj, s, t):
    path = shortest_path(adj, s, t)
    cands = path[1:-1] if len(path) > 2 else [v for v in range(n) if v not in (s, t)]
    best_v, best_score, best_d = None, -1, None
    for v in cands:
        dv = bfs(adj, s, frozenset([v])).get(t)
        score = 10**9 if dv is None else dv
        if score > best_score or (score == best_score and (best_v is None or v < best_v)):
            best_score, best_v, best_d = score, v, dv
    return best_v, best_d


def build(name):
    if name == "P16":
        n, edges = 16, [(i, i + 1) for i in range(15)]
    elif name == "C16":
        n, edges = 16, [(i, i + 1) for i in range(15)] + [(15, 0)]
    elif name == "torus4x4":
        L = 4
        edges = []
        for r in range(L):
            for c in range(L):
                u = r * L + c
                edges.append((u, r * L + (c + 1) % L))
                edges.append((u, ((r + 1) % L) * L + c))
        n, edges = 16, sorted({(min(a, b), max(a, b)) for a, b in edges})
    elif name == "Q4":
        n = 16
        edges = [(u, u ^ (1 << b)) for u in range(16) for b in range(4) if u < (u ^ (1 << b))]
    elif name == "heap_tree16":
        n = 16
        edges = []
        for i in range(n):
            for c in (2 * i + 1, 2 * i + 2):
                if c < n:
                    edges.append((i, c))
    elif name == "star16":
        n, edges = 16, [(0, i) for i in range(1, 16)]
    elif name == "K16":
        n, edges = 16, [(i, j) for i in range(16) for j in range(i + 1, 16)]
    elif name == "K8,8":
        n, edges = 16, [(i, 8 + j) for i in range(8) for j in range(8)]
    elif name == "circ16(1,4)":
        n = 16
        edges = set()
        for i in range(n):
            for off in (1, 4):
                j = (i + off) % n
                edges.add((min(i, j), max(i, j)))
        edges = sorted(edges)
    else:
        raise ValueError(name)
    return n, sorted(set(edges))


def root_view(adj, root, depth):
    if depth == 0:
        return ("N", ())
    kids = [root_view(adj, u, depth - 1) for u in sorted(adj[root])]
    return ("N", tuple(sorted(kids, key=repr)))


def view_hash(v):
    return hashlib.sha256(json.dumps(v, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def closure(n, covers):
    r = [[False] * n for _ in range(n)]
    for u, v in covers:
        r[u][v] = True
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if r[i][k] and r[k][j]:
                    r[i][j] = True
    return r


def extensions(n, rel):
    out = []

    def rec(prefix, remaining):
        if not remaining:
            out.append(tuple(prefix))
            return
        for v in sorted(remaining):
            if all(not rel[u][v] or u in prefix for u in range(n)):
                rec(prefix + [v], remaining - {v})

    rec([], frozenset(range(n)))
    return out


def intersects_to(n, rel, exts):
    for i in range(len(exts)):
        for j in range(i + 1, len(exts)):
            pos1 = {v: k for k, v in enumerate(exts[i])}
            pos2 = {v: k for k, v in enumerate(exts[j])}
            ok = True
            for a in range(n):
                for b in range(a + 1, n):
                    fwd = pos1[a] < pos1[b] and pos2[a] < pos2[b]
                    bwd = pos1[b] < pos1[a] and pos2[b] < pos2[a]
                    if rel[a][b] != fwd or rel[b][a] != bwd:
                        ok = False
                        break
                if not ok:
                    break
            if ok:
                return [list(exts[i]), list(exts[j])]
    return None


def intersection_is(n, rel, perms):
    pos = [{v: k for k, v in enumerate(p)} for p in perms]
    for a in range(n):
        for b in range(a + 1, n):
            fwd = all(p[a] < p[b] for p in pos)
            bwd = all(p[b] < p[a] for p in pos)
            if rel[a][b] != fwd or rel[b][a] != bwd:
                return False
    return True


def poset_stats(n, rel):
    comp = sum(1 for i in range(n) for j in range(i + 1, n) if rel[i][j] or rel[j][i])
    height = 1
    width = 1
    for mask in range(1, 1 << n):
        sel = [i for i in range(n) if (mask >> i) & 1]
        if all(rel[a][b] or rel[b][a] for a in sel for b in sel if a < b):
            height = max(height, len(sel))
        if all(not (rel[a][b] or rel[b][a]) for a in sel for b in sel if a < b):
            width = max(width, len(sel))
    return comp, height, width


class TestW8JLab(unittest.TestCase):
    def setUp(self):
        self.r = load()

    def test_checks_all_pass(self):
        self.assertTrue(self.r["all_checks_pass"])
        self.assertTrue(all(self.r["checks"].values()))
        self.assertGreaterEqual(len(self.r["checks"]), 25)

    def test_carrier_table_independent(self):
        rows = {row["name"]: row for row in self.r["carriers"]["carriers"]}
        names = ["P16", "C16", "torus4x4", "Q4", "heap_tree16", "star16", "K16", "K8,8", "circ16(1,4)"]
        self.assertEqual(sorted(rows), sorted(names))
        for name in names:
            n, edges = build(name)
            adj = adj_from_edges(n, edges)
            self.assertEqual(rows[name]["N"], n)
            self.assertEqual(rows[name]["diameter"], diam(n, adj))
            self.assertEqual(rows[name]["max_degree"], max(len(a) for a in adj))
            # ball profile from diameter pair's first endpoint
            s, t = rows[name]["diametral_pair"]
            ip, idist = diametral_pair(n, adj)
            self.assertEqual((s, t), ip)
            self.assertEqual(rows[name]["base_distance"], bfs(adj, s)[t])
            # most vital node along chosen shortest path and deletion response
            vstar, d_del = most_vital(n, adj, s, t)
            self.assertEqual(rows[name]["most_vital_vertex"], vstar)
            self.assertEqual(rows[name]["distance_after_delete"], d_del)
            self.assertEqual(rows[name]["diameter_after_delete"], diam(n, adj, frozenset([vstar])))
            # root depth-2 view hash
            self.assertEqual(rows[name]["internal_view_depth2_hash"], view_hash(root_view(adj, s, 2)))
            # half-scale cover equals Delta+1
            self.assertEqual(rows[name]["half_scale_cover_lambda_half"], max(len(a) for a in adj) + 1)
            # relay: d(s,t) becomes min(d0,2)
            self.assertEqual(
                rows[name]["distance_after_relay"],
                min(rows[name]["base_distance"], 2),
            )
            # repair metadata true
            self.assertTrue(rows[name]["repair_restores_edges"])
            self.assertTrue(rows[name]["repair_restores_base_distance"])
            self.assertTrue(rows[name]["repair_restores_diameter"])

    def test_K16_star16_matched_response(self):
        rows = {row["name"]: row for row in self.r["carriers"]["carriers"]}
        k, s = rows["K16"], rows["star16"]
        self.assertEqual((k["N"], k["max_degree"]), (16, 15))
        self.assertEqual((s["N"], s["max_degree"]), (16, 15))
        self.assertEqual(k["distance_after_delete"], 1)
        self.assertIsNone(s["distance_after_delete"])
        self.assertEqual(k["diameter"], 1)
        self.assertEqual(k["diameter_after_relay"], 2)  # relay creates a pendant-like diameter-2 vertex
        self.assertEqual(s["diameter_after_relay"], 3)

    def test_family_formulas_independent(self):
        rows = {row["n"]: row for row in self.r["carriers"]["family_formulas"]}
        for n in (4, 5, 6, 7, 8, 9, 10, 12, 16):
            p_adj = adj_from_edges(n, [(i, i + 1) for i in range(n - 1)])
            self.assertEqual(rows[n]["P"]["d"], n - 1)
            self.assertIsNone(rows[n]["P"]["d_after_midpoint_delete"])
            self.assertEqual(rows[n]["P"]["d_after_relay"], 2)
            c_edges = [(i, (i + 1) % n) for i in range(n)]
            c_adj = adj_from_edges(n, c_edges)
            self.assertEqual(rows[n]["C"]["d"], n // 2)
            self.assertEqual(
                rows[n]["C"]["d_after_del1"],
                bfs(c_adj, 0, frozenset([1])).get(n // 2),
            )
            self.assertEqual(rows[n]["C"]["d_after_del1"], n // 2 + (n % 2))
            self.assertEqual(rows[n]["C"]["d_after_relay"], 2)
            k_adj = adj_from_edges(n, [(i, j) for i in range(n) for j in range(i + 1, n)])
            self.assertEqual(rows[n]["K"]["d_after_delete_v2"], bfs(k_adj, 0, frozenset([2])).get(1))
            self.assertEqual(rows[n]["K"]["d_after_delete_v2"], 1)
            self.assertEqual(rows[n]["K"]["d_after_relay"], 1)
            s_adj = adj_from_edges(n, [(0, i) for i in range(1, n)])
            self.assertEqual(rows[n]["star"]["d"], bfs(s_adj, 1)[2])
            self.assertIsNone(rows[n]["star"]["d_after_center_delete"])
            self.assertEqual(rows[n]["star"]["d_after_relay"], 2)

    def test_order_geometry_and_nonce(self):
        # independently construct the posets
        chain4 = closure(4, [(0, 1), (1, 2), (2, 3)])
        fence4 = closure(4, [(0, 1), (2, 1), (2, 3)])
        anti6 = [[False] * 6 for _ in range(6)]
        s3 = closure(6, [(i, 3 + j) for i in range(3) for j in range(3) if i != j])
        c3 = closure(6, [(i, 3 + j) for i in range(3) for j in range(3)])
        dims = self.r["order_geometry"]["dims"]
        # chain4 total -> dim 1
        self.assertEqual(len(extensions(4, chain4)), 1)
        self.assertEqual(dims["chain4"]["dimension"], 1)
        # fence4 not total, 2 realizer exists
        fe = extensions(4, fence4)
        self.assertEqual(len(fe), 5)
        self.assertIsNotNone(intersects_to(4, fence4, fe))
        self.assertEqual(dims["fence4"]["dimension"], 2)
        # antichain6 dim 2
        ae = extensions(6, anti6)
        self.assertEqual(len(ae), 720)
        self.assertIsNotNone(intersects_to(6, anti6, ae))
        # S3: no pair realizer, explicit 3 realizer
        se = extensions(6, s3)
        self.assertEqual(len(se), 48)
        self.assertIsNone(intersects_to(6, s3, se))
        self.assertEqual(dims["S3"]["dimension"], 3)
        s3_real = []
        for i in range(3):
            s3_real.append(tuple([j for j in range(3) if j != i] + [3 + i, i] + [3 + j for j in range(3) if j != i]))
        self.assertTrue(intersection_is(6, s3, s3_real))
        # C3 dim 2
        ce = extensions(6, c3)
        self.assertEqual(len(ce), 36)
        c3_real = [(0, 1, 2, 3, 4, 5), (2, 1, 0, 5, 4, 3)]
        self.assertTrue(intersection_is(6, c3, c3_real))
        self.assertEqual(dims["C3"]["dimension"], 2)
        self.assertEqual(
            self.r["order_geometry"]["dimension_sequence_antichain6_S3_C3"],
            [2, 3, 2],
        )
        # same Hasse carrier P4
        self.assertEqual(
            sorted([tuple(sorted(e)) for e in [(0, 1), (1, 2), (2, 3)]]),
            sorted([tuple(sorted(e)) for e in [(0, 1), (2, 1), (2, 3)]]),
        )
        self.assertTrue(self.r["order_geometry"]["chain4_fence4_same_hasse_carrier_P4"])

    def test_error_accessibility_cost(self):
        # chain3 vs chain3 + redundant shortcut
        reach_base = closure(3, [(0, 1), (1, 2)])
        reach_red = closure(3, [(0, 1), (1, 2), (0, 2)])
        self.assertEqual(reach_base, reach_red)
        ac = self.r["accessibility_cost_order"]
        self.assertTrue(ac["redundant_link"]["reachability_equal"])
        self.assertEqual((ac["redundant_link"]["shortest_cost_base"], ac["redundant_link"]["shortest_cost_with_redundant"]), (2, 1))
        self.assertEqual((ac["redundant_link"]["longest_chain_links_base"], ac["redundant_link"]["longest_chain_links_with_redundant"]), (2, 2))
        # non-graded interval: shortest 2, longest 3; shortcut lowers only min
        self.assertEqual(ac["non_graded_min_max"]["shortest_cost"], 2)
        self.assertEqual(ac["non_graded_min_max"]["longest_chain_links"], 3)
        self.assertEqual(ac["non_graded_min_max"]["shortest_cost_with_shortcut"], 1)
        self.assertEqual(ac["non_graded_min_max"]["longest_chain_links_with_shortcut"], 3)
        # subdivision named order
        self.assertTrue(ac["subdivision"]["named_order_isomorphic"])
        self.assertEqual((ac["subdivision"]["cost_base"], ac["subdivision"]["cost_subdivided"]), (1, 2))
        # monotonicity
        self.assertTrue(ac["reachability_monotonicity"]["base_subset_added"])
        self.assertTrue(ac["reachability_monotonicity"]["deleted_subset_base"])

    def test_external_internal_horizon(self):
        n = 8
        base = adj_from_edges(n, [(i, i + 1) for i in range(7)])
        far = adj_from_edges(n, [(i, i + 1) for i in range(7)] + [(4, 7)])
        inc = adj_from_edges(n, [(i, i + 1) for i in range(7)] + [(0, 2)])
        vb, vf, vi = root_view(base, 0, 2), root_view(far, 0, 2), root_view(inc, 0, 2)
        self.assertEqual(vb, vf)
        self.assertNotEqual(vb, vi)
        self.assertEqual(bfs(base, 0)[7], 7)
        self.assertEqual(bfs(far, 0)[7], 5)
        ext = self.r["external_internal"]
        self.assertTrue(ext["far_intervention_invisible_to_internal"])
        self.assertTrue(ext["in_cone_intervention_visible_to_internal"])
        self.assertEqual((ext["external_d_0_7_base"], ext["external_d_0_7_far"]), (7, 5))
        self.assertEqual(sorted(x for x, d in bfs(base, 0).items() if d <= 2), [0, 1, 2])
        self.assertEqual(sorted(x for x, d in bfs(far, 0).items() if d <= 2), [0, 1, 2])

    def test_modes_and_history(self):
        modes = self.r["fixed_adapting_inferred"]
        self.assertTrue(modes["fixed_carrier_activity"]["operational_distance_changes_with_fixed_carrier"])
        self.assertEqual(modes["fixed_carrier_activity"]["weighted_d_0_2_slow_link"], 2)
        self.assertEqual(modes["fixed_carrier_activity"]["weighted_d_0_2_fast_link"], 1)
        self.assertEqual(modes["adapting_carrier"]["base_d_0_5"], 5)
        self.assertEqual(modes["adapting_carrier"]["relay_d_0_5"], 2)
        hist = self.r["history_repair"]
        self.assertTrue(hist["final_states_equal"])
        self.assertEqual(hist["history_heights"], [1, 3])
        self.assertEqual(hist["history_comparable_pairs"], [0, 3])
        rep_rel = closure(3, [(0, 1), (1, 2)])
        self.assertTrue(all(rep_rel[i][j] for i, j in [(0, 1), (1, 2), (0, 2)]))
        self.assertEqual(sum(1 for i in range(3) for j in range(i + 1, 3) if rep_rel[i][j] or rep_rel[j][i]), 3)

    def test_doubling_small_independent(self):
        rows = {row["name"]: row for row in self.r["doubling_small"]["small_carriers"]}
        for name, n, edges in [
            ("P6", 6, [(i, i + 1) for i in range(5)]),
            ("C6", 6, [(i, (i + 1) % 6) for i in range(6)]),
            ("K6", 6, [(i, j) for i in range(6) for j in range(i + 1, 6)]),
            ("star6", 6, [(0, i) for i in range(1, 6)]),
        ]:
            adj = adj_from_edges(n, edges)
            half = max(len([u for u, d in bfs(adj, v).items() if d <= 1]) for v in range(n))
            self.assertEqual(rows[name]["doubling"]["half_scale_cover"], half)
        # K6 at half scale covers all of B(v,1)=V by 6 singleton radius-1/2 balls;
        # at integer scale one radius-1 ball covers V.
        self.assertEqual(rows["K6"]["doubling"]["half_scale_cover"], 6)
        self.assertEqual(rows["K6"]["doubling"]["integer_scale_cover"], 1)
        self.assertEqual(rows["P6"]["doubling"]["half_scale_cover"], 3)
        self.assertEqual(rows["P6"]["doubling"]["integer_scale_cover"], 2)

    def test_subdivision_scaling(self):
        # P6 subdivided k times has endpoint distance 5k
        for k, expected_N, expected_d in [(1, 6, 5), (2, 11, 10), (3, 16, 15)]:
            next_v = 6
            edges = []
            for i in range(5):
                prev = i
                for _ in range(k - 1):
                    edges.append((prev, next_v))
                    prev = next_v
                    next_v += 1
                edges.append((prev, i + 1))
            self.assertEqual(next_v, expected_N)
            adj = adj_from_edges(next_v, edges)
            self.assertEqual(bfs(adj, 0)[5], expected_d)
        rows = {r["k"]: r for r in self.r["subdivision_scaling"]["P6_subdivision"]}
        self.assertEqual([rows[k]["d_endpoints"] for k in (1, 2, 3)], [5, 10, 15])

    def test_determinism_and_hygiene(self):
        source = PRODUCER.read_text(encoding="utf-8")
        for banned in ("import random", "import time", "import datetime", "from random", "from time", "from datetime"):
            self.assertNotIn(banned, source)
        before = RESULTS.read_bytes()
        hashes = []
        for seed in ("1", "2"):
            env = dict(os.environ)
            env["PYTHONHASHSEED"] = seed
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            proc = subprocess.run(
                [sys.executable, str(PRODUCER)],
                cwd=str(HERE),
                env=env,
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            hashes.append(hashlib.sha256(RESULTS.read_bytes()).hexdigest())
        self.assertEqual(hashes[0], hashes[1])
        self.assertEqual(hashlib.sha256(before).hexdigest(), hashes[0])


if __name__ == "__main__":
    unittest.main()
