#!/usr/bin/env python3
"""Independent stdlib tests for Wave-5 R14 uniform repair geometry lab.

Reads results.json and recomputes the exact tiny controls and structural
consistency checks independently; does not import the producer module.
"""

from __future__ import annotations

import itertools
import json
import math
import unittest
from collections import deque
from pathlib import Path

LANE = Path(__file__).resolve().parent.parent
RESULTS = LANE / "results.json"

BLANK, INERT, BIT0, BIT1 = 0, 1, 2, 3


def rule(self_state, nbs):
    if self_state in (BIT0, BIT1):
        return self_state
    if self_state == INERT:
        return INERT
    z = sum(s == BIT0 for s in nbs)
    o = sum(s == BIT1 for s in nbs)
    if z + o == 0:
        return BLANK
    return BIT1 if o > z else BIT0


def p4_trace():
    adj = {0: [1], 1: [0, 2], 2: [1, 3], 3: [2]}
    st = [BLANK, BLANK, BLANK, BIT1]
    out = [list(st)]
    for _ in range(3):
        st = [rule(st[v], [st[u] for u in adj[v]]) for v in range(4)]
        out.append(list(st))
    return out


def torus(L):
    adj = [set() for _ in range(L * L)]
    for r in range(L):
        for c in range(L):
            u = r * L + c
            for dr, dc in ((1, 0), (0, 1)):
                v = ((r + dr) % L) * L + (c + dc) % L
                if u != v:
                    adj[u].add(v); adj[v].add(u)
    return [sorted(s) for s in adj]


def distances(adj):
    D = []
    for s in range(len(adj)):
        d = [-1] * len(adj); d[s] = 0; q = deque([s])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if d[v] < 0:
                    d[v] = d[u] + 1; q.append(v)
        D.append(d)
    return D


def ball(D, c, r):
    return {u for u in range(len(D)) if D[c][u] <= r}


def components(adj, removed):
    seen = set(removed); sizes = []
    for s in range(len(adj)):
        if s in seen:
            continue
        seen.add(s); q = deque([s]); sz = 0
        while q:
            u = q.popleft(); sz += 1
            for v in adj[u]:
                if v not in seen:
                    seen.add(v); q.append(v)
        sizes.append(sz)
    return sizes


def balanced(adj, removed):
    return all(x <= (2.0 / 3.0) * len(adj) for x in components(adj, removed))


class TestR14(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = json.loads(RESULTS.read_text(encoding="utf-8"))
        cls.main = cls.r["main_carriers"]
        cls.small = cls.r["exact_controls"]["carriers"]

    def test_top_level_schema_and_rule(self):
        r = self.r
        self.assertEqual(r["experiment"], "R14_uniform_repair_geometry")
        self.assertEqual(r["wave"], "wave5")
        self.assertIn("no physical/quantum-gravity", r["scope"].lower())
        self.assertTrue(r["independent_checks"]["all_passed"])
        self.assertEqual(len(r["independent_checks"]["checks"]), 20)
        rl = r["rule"]
        self.assertEqual(rl["alphabet_size"], 4)
        self.assertEqual(rl["truth_table_entries"], 1024)
        self.assertTrue(rl["symmetric_in_neighbour_slots"])
        self.assertTrue(rl["bits_persist_lemma"])
        self.assertTrue(rl["inert_never_copies_lemma"])
        self.assertEqual(rl["name"], "f_rep_majority_heal_deferred_blank")
        b = r["budget"]
        self.assertEqual((b["bits_per_event_b"], b["max_degree_budget_Delta"],
                          b["block_len"], b["fault_tolerance_f"],
                          b["heal_epochs_R"]), (2, 4, 4, 3, 3))
        self.assertFalse(r["no_commit"] is False)

    def test_p4_exact_trace_and_deferred_blank_rule(self):
        tr = p4_trace()
        got = self.r["exact_controls"]["P4_heal_trace"]["trace_t0_to_t3"]
        sym = {BLANK: "blank", INERT: "inert", BIT0: "0", BIT1: "1"}
        want = [[sym[x] for x in row] for row in tr]
        self.assertEqual(got, want)
        self.assertEqual(want[0], ["blank", "blank", "blank", "1"])
        self.assertEqual(want[1], ["blank", "blank", "1", "1"])
        self.assertEqual(want[2], ["blank", "1", "1", "1"])
        self.assertEqual(want[3], ["1", "1", "1", "1"])
        self.assertFalse(self.r["exact_controls"]["P4_heal_trace"]["healed_at_t2"])
        self.assertTrue(self.r["exact_controls"]["P4_heal_trace"]["healed_at_t3"])
        # Radius-2 cone of P4 endpoint is 3 (< ceil(1/2+3)=4): bound impossible.
        pb = self.r["exact_controls"]["P4_conditional_bounds"]
        self.assertEqual(pb["local_anchor_radius3_cones"]["min"], 4)
        self.assertEqual(pb["local_radius2_cones_min"], 3)
        self.assertEqual(pb["local_singleton_required_m"], 4)
        self.assertTrue(pb["local_radius2_bound_says_impossible"])
        self.assertTrue(pb["pass"])

    def test_q4_exact_ball_volume_doubling_separator(self):
        adj = torus(4); D = distances(adj)
        # C4 x C4 = Q4: exact ball volumes from every vertex
        vols = {r: {len(ball(D, c, r)) for c in range(16)} for r in (0, 1, 2)}
        self.assertEqual(vols[0], {1})
        self.assertEqual(vols[1], {5})
        self.assertEqual(vols[2], {11})
        q4 = self.small["Q4_4x4_torus"]
        self.assertEqual(q4["volume_profile"]["1"]["mean"], 5.0)
        self.assertEqual(q4["volume_profile"]["2"]["mean"], 11.0)
        # independent exact radius-1 doubling cover for all centers
        def exact_cover(center, r):
            target = ball(D, center, 2 * r)
            tlist = sorted(target)
            full = (1 << len(tlist)) - 1
            masks = []
            for c in range(16):
                m = 0
                for i, u in enumerate(tlist):
                    if D[c][u] <= r:
                        m |= 1 << i
                masks.append(m)
            for k in range(1, 8):
                for comb in itertools.combinations(range(16), k):
                    m = 0
                    for c in comb:
                        m |= masks[c]
                    if m == full:
                        return k
            return None
        vals = [exact_cover(c, 1) for c in range(16)]
        self.assertEqual(vals, [3] * 16)
        self.assertEqual(q4["doubling"]["r1"]["cover_exact_max"], 3)
        self.assertTrue(q4["doubling"]["r1"]["exact"])
        # independent exact balanced separator beta=2/3: value 5 for Q4
        found = None
        for k in range(0, 6):
            for comb in itertools.combinations(range(16), k):
                if balanced(adj, set(comb)):
                    found = (k, comb); break
            if found:
                break
        self.assertEqual(found[0], 5)
        self.assertEqual(q4["balanced_separator_beta_2over3"]["value"], 5)
        self.assertTrue(q4["balanced_separator_beta_2over3"]["exact"])
        self.assertTrue(balanced(adj, set(q4["balanced_separator_beta_2over3"]["example_removed"])))

    def test_exact_small_carriers_all_repair_and_bounds(self):
        self.assertEqual(set(self.small), {"Q4_4x4_torus", "cycle16", "path16",
                                           "binary_tree_heap16", "random_4regular16"})
        for name, v in self.small.items():
            self.assertEqual(v["N"], 16)
            self.assertTrue(v["repair"]["pass"], name)
            self.assertTrue(v["repair"]["exhaustive_all_del_u3"], name)
            self.assertEqual(v["repair"]["n_deletion_sets_tested"], 697, name)
            self.assertLessEqual(v["repair"]["max_heal_time"], 3, name)
            self.assertTrue(v["code"]["pass"], name)
            self.assertEqual(v["code"]["exact_min_distance"], 4, name)
            self.assertTrue(v["accumulation"]["pass"], name)
            self.assertTrue(v["conditional_bounds"]["pass"], name)
            self.assertTrue(v["effective_dependence"]["pass"], name)
            self.assertEqual(v["effective_dependence"]["mean_local_effective_slots"], 1.0)
            self.assertTrue(v["doubling"]["r1"]["exact"])
            self.assertTrue(v["doubling"]["r2"]["exact"])
            self.assertTrue(v["balanced_separator_beta_2over3"]["exact"])

    def test_main_matched_n_carriers_same_rule_task_all_pass(self):
        self.assertEqual(set(self.main), {"torus_6x6", "cycle_36", "path_36",
                                          "binary_tree_heap_36",
                                          "random_4regular_36",
                                          "rewired_torus_6x6"})
        for name, v in self.main.items():
            self.assertEqual(v["N"], 36, name)
            self.assertTrue(v["repair"]["pass"], name)
            self.assertLessEqual(v["repair"]["max_heal_time"], 3, name)
            self.assertGreater(v["repair"]["n_deletion_sets_tested"], 100, name)
            self.assertTrue(v["code"]["pass"], name)
            self.assertEqual(v["code"]["exact_min_distance"], 4, name)
            self.assertTrue(v["accumulation"]["pass"], name)
            self.assertTrue(v["accumulation"]["all_records_pristine_stable"], name)
            self.assertTrue(v["accumulation"]["write_growth_persists"], name)
            self.assertFalse(v["accumulation"]["endogenous_growth_claimed"], name)
            self.assertTrue(v["effective_dependence"]["pass"], name)
            sets = v["effective_dependence"]["local_effective_influence_sets"]
            self.assertEqual(sets, [[i] for i in range(len(sets))], name)
            self.assertTrue(v["conditional_bounds"]["pass"], name)
            self.assertTrue(v["conditional_bounds"]["local_singleton_holds"], name)
            self.assertTrue(v["conditional_bounds"]["local_hamming_q4_holds"], name)
            self.assertTrue(v["conditional_bounds"]["full_record_singleton_holds"], name)
            self.assertTrue(v["conditional_bounds"]["full_record_hamming_q4_holds"], name)
            self.assertTrue(v["conditional_bounds"]["degree_bound_holds_global"], name)
            # radius-3 local cone covers at least the 4 positions of one slot
            self.assertGreaterEqual(
                v["effective_dependence"]["syntactic_cone_radius3"]["min"], 4, name)

    def test_non_forcing_metrics_differ_same_rule_and_budget(self):
        main = self.main
        diams = {v["diameter_stats"]["diameter"] for v in main.values()}
        self.assertGreaterEqual(len(diams), 4)
        sep_den = {json.dumps(v["balanced_separator_beta_2over3"], sort_keys=True)
                   for v in main.values()}
        self.assertGreaterEqual(len(sep_den), 4)
        vols = {v["volume_profile"]["2"]["mean"] for v in main.values()}
        self.assertGreaterEqual(len(vols), 4)
        fronts = {v["frontier_ball_r2"]["edge_boundary_mean"] for v in main.values()}
        self.assertGreaterEqual(len(fronts), 4)
        # torus vs rewired same 4-regular degree sequence, different structure
        tor = main["torus_6x6"]; rew = main["rewired_torus_6x6"]
        self.assertEqual(tor["degrees"]["degree_sequence"], rew["degrees"]["degree_sequence"])
        self.assertEqual(len(tor["degrees"]["degree_sequence"]), 36)
        self.assertNotEqual(tor["diameter_stats"]["diameter"], rew["diameter_stats"]["diameter"])
        self.assertLess(tor["frontier_ball_r2"]["edge_boundary_mean"],
                        rew["frontier_ball_r2"]["edge_boundary_mean"])
        # range of separators: tree/path 1, cycle 2, grid/expander >=4
        self.assertEqual(main["binary_tree_heap_36"]["balanced_separator_beta_2over3"]["value"], 1)
        self.assertEqual(main["path_36"]["balanced_separator_beta_2over3"]["value"], 1)
        self.assertEqual(main["cycle_36"]["balanced_separator_beta_2over3"]["value"], 2)
        self.assertGreaterEqual(main["torus_6x6"]["balanced_separator_beta_2over3"]["lower_bound"], 4)
        # tree diameter 9 vs grid 6 vs path 35, same budget Delta<=4
        self.assertEqual(main["binary_tree_heap_36"]["diameter_stats"]["diameter"], 9)
        self.assertEqual(main["path_36"]["diameter_stats"]["diameter"], 35)

    def test_exact_small_nonforcing_degree_sequence(self):
        q4 = self.small["Q4_4x4_torus"]; rnd = self.small["random_4regular16"]
        self.assertEqual(q4["degrees"]["degree_sequence"],
                         rnd["degrees"]["degree_sequence"])
        self.assertEqual(q4["degrees"]["max_degree"], 4)
        self.assertNotEqual(q4["doubling"]["r1"]["cover_exact_max"],
                            rnd["doubling"]["r1"]["cover_exact_max"])
        self.assertNotEqual(q4["balanced_separator_beta_2over3"]["value"],
                            rnd["balanced_separator_beta_2over3"]["value"])
        # exact path/cycle/tree separators
        self.assertEqual(self.small["path16"]["balanced_separator_beta_2over3"]["value"], 1)
        self.assertEqual(self.small["cycle16"]["balanced_separator_beta_2over3"]["value"], 2)
        self.assertEqual(self.small["binary_tree_heap16"]["balanced_separator_beta_2over3"]["value"], 1)

    def test_effective_dependence_vs_syntactic_cone(self):
        for name, v in self.main.items():
            eff = v["effective_dependence"]
            nb = v["packing"]["n_blocks"]
            # one logical bit per local block decoder, independent of topology
            self.assertEqual(eff["mean_local_effective_slots"], 1.0, name)
            self.assertEqual(nb, len(eff["local_effective_influence_sets"]), name)
            # syntactic radius-3 cone can be much larger than effective dependence
            self.assertGreaterEqual(eff["syntactic_cone_radius3"]["mean"], 4.0, name)
        # path has a tight min cone 4; expander-like random has mean >= 20
        self.assertEqual(self.main["path_36"]["effective_dependence"]
                         ["syntactic_cone_radius3"]["min"], 4)
        self.assertGreaterEqual(self.main["random_4regular_36"]["effective_dependence"]
                                ["syntactic_cone_radius3"]["mean"], 20)

    def test_accumulation_series_positive_and_growth(self):
        ser = self.r["size_series"]
        self.assertEqual(set(ser), {"cycle", "torus", "binary_tree_heap",
                                    "random_4regular", "rewired_torus"})
        for fam, entries in ser.items():
            self.assertEqual([e["N"] for e in entries], [16, 36, 64], fam)
            for e in entries:
                self.assertGreaterEqual(e["n_blocks"], 1, fam)
                self.assertEqual(e["support"], 4 * e["n_blocks"], fam)
        self.assertLess(ser["cycle"][0]["n_blocks"], ser["cycle"][1]["n_blocks"])
        self.assertLess(ser["cycle"][1]["n_blocks"], ser["cycle"][2]["n_blocks"])
        self.assertEqual([e["n_blocks"] for e in ser["torus"]], [1, 2, 4])
        self.assertEqual([e["n_blocks"] for e in ser["binary_tree_heap"]], [2, 3, 5])

    def test_out_of_budget_star_boundary(self):
        star = self.r["exact_controls"]["out_of_budget_boundary_controls"]["star36"]
        self.assertFalse(star["within_budget_max_degree"])
        self.assertEqual(star["degrees"]["max_degree"], 35)
        self.assertEqual(star["diameter_stats"]["diameter"], 2)
        self.assertEqual(star["volume_profile"]["1"]["max"], 36)  # density M=N
        self.assertIsNone(star["repair"]["pass"])

    def test_residual_risks_and_scope_present(self):
        risks = " ".join(self.r["residual_risks"]).lower()
        self.assertIn("single-burst", risks)
        self.assertIn("finite", risks)
        self.assertIn("supplied", risks)
        self.assertIn("no physical", self.r["scope"].lower())


if __name__ == "__main__":
    unittest.main()
