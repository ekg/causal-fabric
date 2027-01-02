#!/usr/bin/env python3
"""Unit tests for W7-E finite witnesses (stdlib only, deterministic)."""
import json
import unittest
from pathlib import Path

import minimum_base_w7 as lab

HERE = Path(__file__).resolve().parent
R = json.loads((HERE / "results.json").read_text())


class TestW7E(unittest.TestCase):
    def test_results_present_and_scope(self):
        self.assertEqual(R["lane"], "W7-E")
        self.assertIn("incomplete_searches", R)
        self.assertEqual(R["incomplete_searches"][0]["status"].split(";")[0], "terminated by supervisor as resource-bounded")

    def test_sep_history_multiplicity(self):
        self.assertTrue(R["witness_sep"]["acf_poset"])
        self.assertEqual(R["witness_sep"]["history_count_at_x"], 2)
        self.assertEqual(R["witness_sep"]["history_count_at_y"], 1)
        self.assertTrue(R["witness_sep"]["weak_proper_labelled"])
        self.assertTrue(R["witness_sep"]["history_surjective_labelled_all"])
        self.assertFalse(R["witness_sep"]["strong_proper_labelled"])
        self.assertFalse(R["witness_sep"]["strong_proper_unlabelled"])

    def test_split_unlabelled_vs_labelled(self):
        self.assertTrue(R["witness_split"]["acf_poset"])
        self.assertTrue(R["witness_split"]["weak_proper_unlabelled"])
        self.assertTrue(R["witness_split"]["strong_proper_unlabelled"])
        self.assertFalse(R["witness_split"]["weak_proper_labelled"])
        self.assertFalse(R["witness_split"]["history_surjective_labelled_all"])
        self.assertTrue(R["witness_split"]["prime_es_P"]["prime_es"])
        self.assertFalse(R["witness_split"]["prime_es_B"]["prime_es"])

    def test_prime16_two_prime_minimum_bases(self):
        p = R["witness_prime16"]
        self.assertTrue(p["map_tau1"]["ok"])
        self.assertTrue(p["map_tau2"]["ok"])
        self.assertEqual(p["base_sizes"], [8, 8])
        self.assertTrue(p["bases_non_isomorphic"])
        self.assertTrue(p["base1_prime"]["prime_conflict_fabric"])
        self.assertTrue(p["base2_prime"]["prime_conflict_fabric"])
        self.assertTrue(p["prime_conflict_fabric_P"]["prime_conflict_fabric"])
        self.assertEqual(p["proper_labelled_both"], [True, True])
        self.assertEqual(p["strong_proper_both"], [True, True])

    def test_prime16_no_smaller_base_by_degree(self):
        p = R["witness_prime16"]
        self.assertEqual(p["degree_multiplicities"], {"2": 12, "3": 4})
        possible = p["possible_covering_fibre_sizes"]
        self.assertEqual([(x["fibre"], x["base_size"], x["graphical_possible"]) for x in possible],
                         [(1, 16, True), (2, 8, True), (4, 4, False)])

    def test_hex_candidate_refuted(self):
        h = R["witness_hex_failed_candidate"]
        self.assertTrue(h["map_prism_local_bijection_ok"])
        self.assertFalse(h["prism_target_coherent"])
        self.assertEqual(h["valid_acf_bases_found"], ["k33"])

    def test_join_of_minimum_congruences_fails(self):
        j = R["join_failure_hex"]
        self.assertFalse(j["join_is_valid_acf"])
        self.assertIsNotNone(j["injectivity_violation_witness"])

    def test_n3_small_completed_search(self):
        s = R["bounded_search_n3_oneorder"]
        self.assertEqual(s["families"], 403)
        self.assertEqual(s["nonunique_min_base_families"], 0)
        self.assertEqual(s["min_base_size_histogram"], {"1": 1, "2": 3, "3": 399})
        # deterministic re-run of the same completed tiny search
        again = lab.bounded_search_n3_oneorder()
        self.assertEqual(again["families"], s["families"])
        self.assertEqual(again["nonunique_min_base_families"], 0)

    def test_determinism_of_witnesses(self):
        a = lab.analyse_sep()
        b = lab.analyse_sep()
        self.assertEqual(a, b)
        c = lab.analyse_prime16()
        d = lab.analyse_prime16()
        self.assertEqual(c, d)


if __name__ == "__main__":
    unittest.main()
