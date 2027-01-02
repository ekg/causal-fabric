#!/usr/bin/env python3
"""Unittest suite for W8-E lab (stdlib only, deterministic)."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

import minimum_base_w8 as lab

HERE = Path(__file__).resolve().parent


class TestW8E(unittest.TestCase):
    def test_sep_hierarchy_flags(self):
        P, B, part, labels_P, labels_B = lab.witness_sep()
        T = lab.acf_check(P, part, mode="poset", labels=labels_P, require_labels=True)
        self.assertIsNotNone(T)
        tgt_labels = {i: labels_P[block[0]] for i, block in enumerate(part)}
        flags = lab.comparison_flags(P, T, part, labels_P, tgt_labels)
        self.assertTrue(flags["weak_proper_labelled"])
        self.assertTrue(flags["history_surjective_labelled"])
        self.assertFalse(flags["strong_proper_labelled"])
        self.assertFalse(flags["multiset_proper_labelled"])
        self.assertFalse(flags["multiset_exact_labelled"])
        self.assertEqual(flags["source_history_multiset_sizes"]["x"], 2)
        self.assertEqual(flags["source_history_multiset_sizes"]["y"], 1)

    def test_double_separates_strong_from_multiset_exact(self):
        P, B, part, labels_P, labels_B = lab.witness_double()
        T = lab.acf_check(P, part, mode="poset", labels=labels_P, require_labels=True)
        self.assertIsNotNone(T)
        tgt_labels = {i: labels_P[block[0]] for i, block in enumerate(part)}
        flags = lab.comparison_flags(P, T, part, labels_P, tgt_labels)
        self.assertTrue(flags["weak_proper_labelled"])
        self.assertTrue(flags["strong_proper_labelled"])
        self.assertTrue(flags["multiset_proper_labelled"])
        self.assertTrue(flags["history_surjective_labelled"])
        self.assertFalse(flags["multiset_exact_labelled"])
        self.assertEqual(flags["source_history_multiset_sizes"]["x"], 2)
        self.assertEqual(flags["source_history_multiset_sizes"]["y"], 2)
        self.assertEqual(flags["target_history_multiset_sizes"]["2"], 1)

    def test_split_label_collapse_boundary(self):
        P, B, part, labels_P, labels_B = lab.witness_split()
        dist = lab.analyse_witness("distinct", P, B, part, labels_P, labels_B)
        self.assertFalse(dist["flags"]["weak_proper_labelled"])
        self.assertFalse(dist["flags"]["history_surjective_labelled"])
        self.assertTrue(dist["flags"]["strong_proper_unlabelled"])
        lab2 = {k: ("x" if v in ("b", "c") else v) for k, v in labels_P.items()}
        labB2 = {k: ("x" if v in ("b", "c") else v) for k, v in labels_B.items()}
        coll = lab.analyse_witness("collapsed", P, B, part, lab2, labB2)
        self.assertTrue(coll["acf_poset_labelled"])
        self.assertTrue(coll["flags"]["weak_proper_labelled"])
        self.assertTrue(coll["flags"]["strong_proper_labelled"])
        self.assertTrue(coll["flags"]["history_surjective_labelled"])
        self.assertFalse(coll["flags"]["multiset_exact_labelled"])

    def test_prefix_antichain_on_witnesses(self):
        for build in (lab.witness_sep, lab.witness_split, lab.witness_double):
            P = build()[0]
            total, bad = lab.prefix_antichain_report(P)
            self.assertGreater(total, 0)
            self.assertEqual(bad, [])

    def test_wprime_data_and_quotients(self):
        wp = lab.wprime_w7e_data()
        self.assertEqual(wp["n"], 16)
        self.assertEqual(len(wp["edges"]), 18)
        self.assertEqual(sorted(lab.graph_degrees(16, wp["edges"])).count(3), 4)
        self.assertEqual(sorted(lab.graph_degrees(16, wp["edges"])).count(2), 12)
        self.assertEqual(len(lab.bridge_edges(8, wp["e1"])), 0)
        self.assertEqual(len(lab.bridge_edges(8, wp["e2"])), 1)
        self.assertFalse(lab.graph_bipartite(8, wp["e1"]))
        self.assertTrue(lab.graph_bipartite(8, wp["e2"]))
        self.assertTrue(lab.verify_covering_map(16, wp["edges"], 8, wp["e1"], wp["p1"])["ok"])
        self.assertTrue(lab.verify_covering_map(16, wp["edges"], 8, wp["e2"], wp["p2"])["ok"])

    def test_subdivision_family_k1_and_k2(self):
        for k in (0, 1, 2):
            row, store = lab.analyse_family_member(k, generic_acf_limit=2)
            nS, eS, nB1, eB1, pk1, pk2, part1, part2 = store
            self.assertEqual(nS, 18 * 2 ** k - 2)
            self.assertEqual(len(eS), 18 * 2 ** k)
            self.assertEqual(nB1, 9 * 2 ** k - 1)
            self.assertTrue(row["P_connected"] and row["P_triangle_free"])
            self.assertTrue(row["map1_covering"] and row["map2_covering"])
            self.assertTrue(row["generic_acf_p1"] and row["generic_acf_p1_matches_graph_pes"])
            self.assertTrue(row["generic_acf_p2"])
            self.assertEqual(row["P_degree_multiplicity_gcd"], 4 if k == 0 else 2)
            self.assertEqual(row["min_base_size_from_covers"], nS // 2)
            self.assertNotEqual(row["base1_bridges"], row["base2_bridges"])
            self.assertTrue(row["base_prime_by_degree_necessary_conditions"])
            fl = row["flags_p1"]
            self.assertTrue(fl["strong_proper_labelled"])
            self.assertTrue(fl["history_surjective_labelled"])
            self.assertTrue(fl["multiset_exact_labelled"])
            self.assertFalse(row["join_is_valid_covering_or_acf"])

    def test_join_failure_witness(self):
        row, _ = lab.analyse_family_member(0, generic_acf_limit=0)
        self.assertFalse(row["join_is_valid_covering_or_acf"])
        self.assertEqual(row["join_edges_inside_blocks_count"], 2)
        row1, _ = lab.analyse_family_member(1, generic_acf_limit=0)
        self.assertFalse(row1["join_is_valid_covering_or_acf"])
        self.assertIn("local injectivity", row1["join_invalid_reason"])

    def test_conflict_obstruction(self):
        wp = lab.wprime_w7e_data()
        for base_edges, p in ((wp["e1"], wp["p1"]), (wp["e2"], wp["p2"])):
            c = lab.conflict_obstruction(16, wp["edges"], 8, base_edges, p)
            self.assertEqual(c["intra_fibre_derived_conflict_pairs"], 8)
            self.assertEqual(c["intra_fibre_pairs_that_are_edges"], 0)
            self.assertEqual(c["base_conflict_pairs_count"], 19)
            w = c["weak_unique_conflict_lift_witness"]
            self.assertIsNotNone(w)
            self.assertGreaterEqual(len(w["lifts_of_second_over_first"]), 2)
            self.assertTrue(w["all_lifts_conflict_with_source"])
            s = c["strong_conflict_fibration_witness"]
            self.assertIsNotNone(s)
            self.assertEqual(s["image_pair"][0], s["image_pair"][1])

    def test_graph_pes_acf_dictionary_bounded(self):
        res = lab.graph_pes_acf_equivalence_bounded(3)
        self.assertEqual(res["mismatches"], 0)
        self.assertGreater(res["graphs_checked"], 0)
        self.assertGreater(res["partition_instances_checked"], 0)

    def test_bounded_census_n_le_5(self):
        res = lab.bounded_graph_census(5)
        self.assertEqual(res["total_graphs_checked"], 1 + 1 + 3 + 19 + 207)
        self.assertEqual(res["nonunique_min_base_graphs_total"], 0)

    def test_results_json_present_and_key_fields(self):
        path = HERE / "results.json"
        self.assertTrue(path.exists())
        data = json.loads(path.read_text())
        self.assertEqual(data["lane"], "W8-E")
        rows = data["infinite_family"]["rows_checked_k_0_to_4"]
        self.assertEqual([r["k"] for r in rows], [0, 1, 2, 3, 4])
        self.assertTrue(all(r["bases_non_isomorphic"] for r in rows))
        self.assertTrue(all(r["min_base_size_from_covers"] == 9 * 2 ** r["k"] - 1 for r in rows))


if __name__ == "__main__":
    unittest.main()
