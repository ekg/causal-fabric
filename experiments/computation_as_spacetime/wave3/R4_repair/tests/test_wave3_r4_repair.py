#!/usr/bin/env python3
"""Stdlib unittest validation for R4 repair/replacement lineages.

Reads the committed results.json and recomputes the key small exact counts
(relay_chain threads, two_copies separation, redundant_repair reachability)
from r4_repair.py's own definitions.
"""

from __future__ import annotations

import importlib.util
import json
import sys
import unittest
from pathlib import Path

LANE = Path(__file__).resolve().parent.parent
MODULE = LANE / "r4_repair.py"
RESULTS = LANE / "results.json"


def load_module():
    spec = importlib.util.spec_from_file_location("r4_repair", MODULE)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod  # dataclasses resolves cls.__module__ here
    spec.loader.exec_module(mod)
    return mod


class TestR4Repair(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load_module()
        cls.res = json.loads(RESULTS.read_text(encoding="utf-8"))
        cls.summary = cls.res["summary"]

    def test_top_level_and_summary_presence(self):
        self.assertEqual(self.res["experiment"], "R4_repair_lineages")
        self.assertEqual(self.res["wave"], 3)
        for key in ("relay_chain", "branch_merge", "fork_no_successor",
                    "two_copies", "two_sources_one_sink", "redundant_repair",
                    "repair_identifiability", "repair_reachability_vs_threads"):
            self.assertIn(key, self.summary)

    def test_relay_chain_threads_recomputed(self):
        s = self.summary["relay_chain"]
        self.assertEqual(s["n_realizations"], 15)
        self.assertEqual(s["n_threads"], 5)
        self.assertEqual(s["thread_sizes"], [5, 4, 3, 2, 1])
        self.assertFalse(s["threads_equal_overlap_partition"])
        self.assertEqual(s["same_thread_disjoint_interior_pairs"], 20)
        fab = self.mod.build_fabrics()["relay_chain"]
        sch = self.mod.build_schemas()["chain2_rooted"]
        reals = self.mod.enumerate_realizations(fab, sch)
        edges = self.mod.replacement_edges(reals, sch, fab, mode="strict_interior")
        comps = self.mod.components(len(reals), edges)
        self.assertEqual(len(reals), 15)
        self.assertEqual(len(edges), 20)
        self.assertEqual(sorted(len(c) for c in comps), [1, 2, 3, 4, 5])

    def test_branch_merge_and_fork_directions(self):
        bm = self.summary["branch_merge"]
        self.assertEqual(bm["n_realizations"], 11)
        self.assertEqual(bm["n_threads"], 5)
        self.assertEqual(bm["thread_sizes"], [5, 2, 2, 1, 1])
        self.assertEqual(bm["out_degree_max"], 2)
        self.assertEqual(bm["in_degree_max"], 4)
        self.assertFalse(bm["functional_successor"])
        self.assertFalse(bm["injective_replacement"])
        fk = self.summary["fork_no_successor"]
        self.assertEqual(fk["n_realizations"], 2)
        self.assertEqual(fk["n_threads"], 2)
        self.assertEqual(fk["overlap_but_different_thread_pairs"], 1)

    def test_two_copies_same_pattern_different_threads(self):
        tc = self.summary["two_copies"]
        self.assertEqual(tc["n_threads"], 2)
        self.assertEqual(tc["same_pattern_but_different_thread_pairs"], 1)
        self.assertEqual(tc["autom_group_order"], 2)
        self.assertEqual(tc["orbits"], [[0, 1]])

    def test_redundant_repair_reachability_and_records(self):
        rr = self.summary["redundant_repair"]
        self.assertEqual(rr["n_realizations"], 4)
        self.assertEqual(rr["n_threads"], 2)
        self.assertEqual(rr["threads"], [[0, 1], [2, 3]])
        for key, row in self.summary["repair_identifiability"].items():
            self.assertGreater(row["total_cases"], 0, key)
        # committed state-space repair boundary: printed T8 witness {00,11}
        # does NOT collapse; corrected {00,10} does.
        ssp = self.res["state_space_repair"]
        self.assertIn("t8_witness_audit", ssp)
        self.assertIn("does not collapse", ssp["t8_witness_audit"]["verdict"])
        cout = self.mod.code_repair(["00", "11"], [frozenset([0])])
        self.assertTrue(cout["exact_repair_possible_all_masks"])
        cfix = self.mod.code_repair(["00", "10"], [frozenset([0])])
        self.assertFalse(cfix["exact_repair_possible_all_masks"])
        self.assertEqual(cfix["per_mask"]["0"]["collisions"][0]["states"],
                         [["0", "0"], ["1", "0"]])

    def test_repair_reachability_vs_threads_committed(self):
        rows = self.summary["repair_reachability_vs_threads"]
        # Exact boundary: repair reachability is coarser than turnover
        # threads for fork_no_successor and redundant_repair (all_nonempty),
        # equal for the other three fabric/schema cases.
        expected_equal = {
            "fork_no_successor::chain2_rooted::all_nonempty": False,
            "redundant_repair::V_rooted_same_label::all_nonempty": False,
            "redundant_repair::V_rooted_same_label::one_event": True,
            "relay_chain::chain2_rooted::all_nonempty": True,
            "terminal_chain::chain2_rooted::all_nonempty": True,
        }
        self.assertEqual(set(rows), set(expected_equal))
        for key, row in rows.items():
            actual = (sorted(tuple(c) for c in row["reach_components"])
                      == sorted(tuple(t) for t in row["threads"]))
            self.assertEqual(actual, row["equal"], key)
            self.assertEqual(actual, expected_equal[key], key)


if __name__ == "__main__":
    unittest.main()
