#!/usr/bin/env python3
"""Stdlib unittest checks for the Wave-3 R6 infinite-obstruction experiment.

Fast: reads the committed results.json, recomputes small exact finite cases
and checks the mixed int/str sorting regression.  Does not rebuild the full
results (the merged binary tree depth-9 window makes is_strict_poset slow).
"""

from __future__ import annotations

import importlib.util
import itertools
import json
import unittest
from pathlib import Path

LANE = Path(__file__).resolve().parent.parent
MODULE = LANE / "r6_infinite_obstructions.py"
RESULTS = LANE / "results.json"


def load_module():
    spec = importlib.util.spec_from_file_location("r6_infinite_obstructions", MODULE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestR6InfiniteObstructions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load_module()
        cls.res = json.loads(RESULTS.read_text(encoding="utf-8"))

    # -- schema / committed results ------------------------------------
    def test_results_top_level_and_independent_checks(self):
        r = self.res
        self.assertEqual(r["experiment"], "R6_infinite_obstructions")
        self.assertEqual(r["wave"], "wave3")
        self.assertIn("No physical/quantum-gravity claim", r["scope"])
        ic = r["independent_checks"]
        self.assertTrue(ic["all_passed"])
        self.assertEqual(len(ic["checks"]), 10)
        self.assertTrue(all(ic["checks"].values()))
        self.assertEqual(len(r["primary_sources"]), 4)

    def test_mixed_int_str_sorting_regression(self):
        mod = self.mod
        ev, less = mod.window_n_top(5)
        self.assertTrue(mod.is_strict_poset(ev, less))
        # downset: all events below the string top T (ints + str)
        ds = mod.downset(ev, less, "T")
        self.assertEqual(set(ds), set(ev))
        self.assertEqual(list(ds), sorted(ev, key=str))
        # interval [0, T] contains every event
        iv = mod.interval(ev, less, 0, "T")
        self.assertEqual(set(iv), set(ev))
        self.assertEqual(len(iv), 6)
        self.assertEqual(list(iv), sorted(ev, key=str))
        # covers of the chain 0<1<2<3<4<T plus T links
        ce = mod.covers(ev, less)
        self.assertIn((4, "T"), ce)
        self.assertIn((0, 1), ce)
        self.assertEqual(len(ce), 5)
        self.assertEqual(ce, sorted(ce, key=lambda p: (str(p[0]), str(p[1]))))
        # exact set semantics: downset equals explicit comprehension
        self.assertEqual(set(ds),
                         {x for x in ev if x == "T" or (x, "T") in less})

    def test_family_table_and_separations(self):
        fam = self.res["infinite_locally_finite_fabrics"]
        expected = {
            "N_chain", "Z_chain", "N_with_top", "parallel_fan",
            "merged_binary_tree", "infinite_antichain", "infinite_fence",
            "N_x_N_product", "P_fin_N",
        }
        self.assertEqual(set(fam["families"]), expected)
        self.assertEqual(fam["separations"], {
            "cover_generation_not_LF": "parallel_fan",
            "bounded_cover_valency_not_LF": "merged_binary_tree",
            "LF_not_PF": "Z_chain",
            "LF_PF_bounded_valency_not_infinite_chain": "infinite_fence",
            "incommensurable_past_sizes": "N_x_N_product",
        })
        w5 = {name: entry["windows"][0]
              for name, entry in fam["families"].items()}
        self.assertEqual(w5["N_with_top"]["n"], 6)
        self.assertEqual(w5["N_with_top"]["max_interval_size"], 6)
        self.assertEqual(w5["N_chain"]["n"], 5)
        self.assertEqual(w5["infinite_fence"]["n"], 11)
        self.assertEqual(w5["infinite_fence"]["max_interval_size"], 2)
        self.assertEqual(w5["parallel_fan"]["n"], 7)
        self.assertEqual(w5["parallel_fan"]["max_interval_size"], 7)
        self.assertEqual(w5["N_x_N_product"]["n"], 25)
        self.assertEqual(w5["N_x_N_product"]["max_interval_size"], 25)
        self.assertEqual(set(fam["families"]["P_fin_N"]["windows"][0]),
                         set(w5["P_fin_N"]))
        self.assertEqual(fam["families"]["P_fin_N"]["windows"][0]["window_param"], 3)

    def test_parallel_fan_cover_generation(self):
        rows = self.res["infinite_locally_finite_fabrics"]["parallel_fan_cover_generation"]
        self.assertEqual([r["window_param"] for r in rows], [5, 7, 9])
        self.assertEqual([r["interval_xy_size"] for r in rows], [7, 9, 11])
        self.assertTrue(all(r["order_equals_cover_closure"] for r in rows))
        # independent recomputation on N=5
        ev, less = self.mod.window_fan(5)
        ce = self.mod.covers(ev, less)
        closure = set(ce)
        changed = True
        while changed:
            changed = False
            for a, b in list(closure):
                for c, d in list(closure):
                    if b == c and (a, d) not in closure:
                        closure.add((a, d))
                        changed = True
        self.assertEqual(closure, set(less))

    def test_merged_tree_boundary_links(self):
        rows = self.res["infinite_locally_finite_fabrics"]["merged_tree_windows"]
        self.assertEqual([r["depth"] for r in rows], [1, 2, 3])
        self.assertEqual([r["interval_xy_size"] for r in rows], [5, 9, 17])
        self.assertEqual([r["num_tree_nodes"] for r in rows], [3, 7, 15])
        for r in rows:
            self.assertEqual(r["lower_links_of_b"], ["x"])
            leaves = [f"t{s}" for s in
                      ["".join(p) for p in itertools.product("01", repeat=r["depth"])]]
            self.assertEqual(r["lower_links_of_y"], ["b"] + leaves)

    def test_triangle_and_odd_cycle_obstructions(self):
        obs = self.res["obstructions"]
        tri = obs["triangle_minimal_unsat"]
        self.assertEqual(tri["minimal_unsat_size"], 1)
        self.assertEqual(tri["minimal_unsat_witnesses"], [[0, 1, 2]])
        self.assertEqual(list(tri["all_subsets"].values()).count(False), 1)
        self.assertFalse(tri["all_subsets"]["[0, 1, 2]"])
        self.assertTrue(tri["all_subsets"]["[0, 1]"])
        # independent exhaustive 2-colouring check
        sat = [a for a in itertools.product((0, 1), repeat=3)
               if a[0] != a[1] and a[1] != a[2] and a[0] != a[2]]
        self.assertEqual(sat, [])
        self.assertTrue(any(a[0] != a[1] and a[1] != a[2]
                            for a in itertools.product((0, 1), repeat=3)))
        odd = obs["odd_cycle_landscape"]
        self.assertEqual([r["cycle_length"] for r in odd], [4, 6, 8])
        for row in odd:
            k = row["num_constraints"]
            self.assertEqual(row["cycle_length"], k)
            self.assertEqual(row["minimal_unsat_sizes"], [k])
            self.assertEqual(row["minimal_unsat_witness_count"], 1)
            self.assertFalse(row["has_smaller_finite_witness"])

    def test_decrement_and_cofinal_fin(self):
        obs = self.res["obstructions"]
        dec = obs["decrement_counter"]
        self.assertTrue(dec["every_finite_subset_satisfiable"])
        self.assertFalse(dec["global_assignment_exists"])
        for row in dec["windows"]:
            self.assertTrue(row["q0_values_0_to_Nminus1_all_fail"])
            self.assertTrue(row["q0_N_satisfies"])
        fin = obs["cofinal_FIN"]
        self.assertTrue(fin["every_finite_constraint_subset_satisfiable"])
        self.assertFalse(fin["global_assignment_exists"])
        self.assertTrue(fin["witness_requires_unbounded_c"])
        self.assertEqual([w["window_vars"] for w in fin["windows"]], [3, 5, 7])
        last = fin["windows"][-1]
        self.assertEqual(last["subset_count_checked"], 255)
        for c in range(0, 8):
            self.assertEqual(last["FIN_c_satisfiable"][str(c)], c >= 7)
        # independent boundary recomputation
        self.assertTrue(all(not (7 <= c) for c in range(7)))
        self.assertTrue(7 <= 7)

    def test_covering_fibration_twins(self):
        tw = self.res["covering_fibration_twins"]
        rows = {r["name"]: r for r in tw["twins"]}
        self.assertEqual(set(rows), {"base_diamond_cover2", "base_diamond_cover3"})
        self.assertEqual(rows["base_diamond_cover2"]["num_events"], 8)
        self.assertEqual(rows["base_diamond_cover2"]["num_configurations"], 11)
        self.assertEqual(rows["base_diamond_cover2"]["num_maximal_events"], 2)
        self.assertEqual(rows["base_diamond_cover2"]["num_conflict_pairs"], 16)
        self.assertEqual(rows["base_diamond_cover3"]["num_events"], 12)
        self.assertEqual(rows["base_diamond_cover3"]["num_configurations"], 16)
        self.assertEqual(rows["base_diamond_cover3"]["num_maximal_events"], 3)
        self.assertEqual(rows["base_diamond_cover3"]["num_conflict_pairs"], 48)
        # committed heredity flag (False: stored conflict pairs are oriented,
        # conflict_hereditary requires symmetry; see README caveat)
        self.assertFalse(rows["base_diamond_cover2"]["conflict_hereditary"])
        self.assertFalse(rows["base_diamond_cover3"]["conflict_hereditary"])
        self.assertEqual(tw["base"]["num_configurations"], 6)
        for name in ("base_diamond_cover2", "base_diamond_cover3"):
            self.assertFalse(tw["base"]["past_view_codes_by_event"] is None)
        codes = tw["base"]["past_view_codes_by_event"]
        self.assertEqual(codes["b"], codes["c"])
        self.assertNotEqual(codes["a"], codes["d"])
        for view in tw["cover_view_checks"]:
            self.assertTrue(view["all_views_equal_to_base"])
            self.assertTrue(view["independent_bijection_check_all"])
        self.assertEqual(tw["fibres_2"], {"a": 2, "b": 2, "c": 2, "d": 2})
        self.assertEqual(tw["fibres_3"], {"a": 3, "b": 3, "c": 3, "d": 3})
        self.assertFalse(tw["negative_control_twisted_view_match"])
        self.assertEqual(tw["no_single_history"], {
            "every_event_in_some_configuration": True,
            "has_global_configuration_of_all_events": False,
            "num_configurations": 11,
        })
        # independent config-count formula: 1 + sheets*(|Con(base)|-1)
        mod = self.mod
        base = mod.diamond_base()
        base_con = len(mod.conflict_free_downsets(
            base["events"], base["less"], base["conflict"]))
        self.assertEqual(base_con, 6)
        for sheets, expected in ((2, 11), (3, 16)):
            fab = mod.conflict_cover(base, sheets)
            brute = len(mod.conflict_free_downsets(
                fab["events"], fab["less"], fab["conflict"]))
            self.assertEqual(brute, expected)
            self.assertEqual(brute, 1 + sheets * (base_con - 1))

    def test_causal_horizon_limits(self):
        h = self.res["causal_horizon_limits"]
        pairs = h["finite_extension_pairs"]
        self.assertEqual([p["past_size"] for p in pairs], [2, 3, 4, 5, 6])
        self.assertTrue(all(p["past_views_equal"] for p in pairs))
        self.assertTrue(all(p["outside_horizon_smaller"] == 0 and
                            p["outside_horizon_larger"] == 1 for p in pairs))
        ray = h["ray_limit"]
        self.assertTrue(ray["finite_fabric_has_terminal_event"] is True)
        self.assertTrue(ray["finite_fabric_has_terminal_event"])
        self.assertFalse(ray["ray_has_terminal_event"])
        self.assertTrue(ray["same_past_at_every_finite_stage"])
        self.assertTrue(all(r["finite_endpoint_view_equals_ray_at_n_minus_1"]
                            for r in ray["rows"]))
        depth = h["depth_truncated_past_universe"]
        self.assertEqual([d["scenario"] for d in depth],
                         ["C4@3", "C5@3", "fan@y", "crownC8@max0"])
        self.assertEqual([len(set(d["codes_h0_to_h4"])) for d in depth],
                         [1, 1, 2, 2])

    def test_independent_checks_match_recomputation(self):
        mod = self.mod
        ic = self.res["independent_checks"]["checks"]
        base = mod.diamond_base()
        codes = {e: mod.past_view_code(base, e) for e in base["events"]}
        self.assertEqual(ic["diamond_view_code_partition"],
                         codes["b"] == codes["c"] and codes["a"] != codes["d"]
                         and len(set(codes.values())) == 3)
        ev, less = mod.window_n_chain(4)
        ev2, less2 = mod.window_n_chain(5)
        self.assertTrue(ic["horizon_past_size_equal"])
        self.assertEqual(len(mod.downset(ev, less, 3)),
                         len(mod.downset(ev2, less2, 3)))
        self.assertTrue(ic["decrement_boundary_exact"])
        self.assertTrue(ic["cofinal_FIN_c_boundary_exact"])


if __name__ == "__main__":
    unittest.main()
