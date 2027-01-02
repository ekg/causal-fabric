#!/usr/bin/env python3
import json
from pathlib import Path
import unittest

import check_results as chk
import minimum_base_w10 as prod

HERE = Path(__file__).resolve().parent


class TestW10E(unittest.TestCase):
    def test_orbits(self):
        G, orbits = chk.orbits_and_reversals()
        self.assertEqual(len(G), 4)
        sizes = sorted(o["size"] for o in orbits)
        self.assertEqual(sizes, [2, 4, 4, 4, 4])
        self.assertEqual(sum(1 for o in orbits if o["rev"]), 1)

    def test_family_independent(self):
        self.assertTrue(chk.check_family())

    def test_w1_unsaturated(self):
        self.assertTrue(chk.check_w1())
        w1 = prod.w1_witness()
        self.assertTrue(w1["acf"])
        self.assertFalse(w1["saturated_source"])
        self.assertFalse(w1["flags"]["multiset_exact_labelled"])
        self.assertTrue(w1["flags"]["history_surjective_labelled"])

    def test_dictionary_arithmetic(self):
        self.assertTrue(chk.check_dictionary_arithmetic())

    def test_dictionary_small_exhaustive(self):
        rec = prod.typed_dictionary_bounded()
        self.assertEqual(rec["mismatches"], [])
        self.assertEqual(rec["instances"], 12628)

    def test_results_summary(self):
        results = json.loads((HERE / "results.json").read_text())
        s = results["summary"]
        self.assertTrue(s["all_typed_cover_ok"])
        self.assertTrue(s["all_gcd_2"])
        self.assertTrue(s["all_min_base_attained"])
        self.assertTrue(s["all_bases_prime_by_gcd"])
        self.assertTrue(s["all_bases_non_isomorphic"])
        self.assertTrue(s["all_join_invalid"])
        self.assertTrue(s["all_generic_acf_true"])
        self.assertTrue(s["all_flags_true_on_checked"])
        self.assertEqual(s["dictionary_mismatches"], 0)

    def test_typed_pes_validity(self):
        orbits_info = prod.wprime_group_orbits()
        orbits = [o for o in orbits_info["orbits"] if not o["reversing"]] + \
                 [o for o in orbits_info["orbits"] if o["reversing"]]
        for k in (0, 1):
            for m in (0, 1, 4):
                row = prod.analyse_family_member(k, m, orbits, generic_acf_limit=2)
                for name in ("p1", "p2"):
                    self.assertTrue(row[name]["P_valid_pes"])
                    self.assertTrue(row[name]["base_valid_pes"])
                    self.assertTrue(row[name]["P_saturated_2_truncated"])
                    self.assertTrue(row[name]["typed_cover_ok"])
                if m >= 1:
                    self.assertTrue(row["p1"]["P_has_chain_configs"])


if __name__ == "__main__":
    unittest.main()
