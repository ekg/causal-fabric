#!/usr/bin/env python3
"""Unit tests for the W6-E minimum-base / conflict-fibration laboratory."""

import unittest

import minimum_base as mb


class W6EMinimumBaseTests(unittest.TestCase):
    def test_pes_witnesses_valid(self):
        Bc, Pc, _ = mb.witness_chain2()
        Bh, Ph, V, _ = mb.witness_hub()
        Bs, Ps, _, _, _ = mb.witness_split()
        for name, F in [("Bc", Bc), ("Pc", Pc), ("Bh", Bh), ("Ph", Ph),
                        ("V", V), ("Bs", Bs), ("Ps", Ps)]:
            val = mb.pes_validation(F)
            self.assertTrue(val["configs_are_strict_posets"], name)
            self.assertTrue(val["empty_configuration"], name)
            self.assertTrue(val["events_union"], name)
            self.assertTrue(val["prefix_closed"], name)
            self.assertTrue(val["coherent"], name)

    def test_chain2_acf_event_and_config_fibres(self):
        B, P, part = mb.witness_chain2()
        T = mb.acf_check(P, part, mode="poset", proper="weak")
        self.assertIsNotNone(T)
        self.assertEqual(mb.event_fibre_sizes(P, part), {"0": 2, "1": 1})
        inv = mb.config_fibre_invariance_check(P, T, part, mode="poset")
        self.assertTrue(inv["equal_counts_on_all_nonempty_ordered_pairs"])
        self.assertTrue(inv["restriction_bijections_verified"])
        self.assertEqual({e["count"] for e in inv["nonempty_config_fibre_counts"]},
                         {2})

    def test_chain2_unique_minimum_base(self):
        _, P, _ = mb.witness_chain2()
        res = mb.enumerate_bases(P, mode="poset", proper="weak")
        self.assertEqual(res["minimum_size"], 2)
        self.assertEqual(res["minimum_iso_classes"], 1)
        self.assertEqual(res["iso_classes_by_size"], {"2": 1, "3": 1})

    def test_hub_proper_acf_and_counts(self):
        B, P, V, part = mb.witness_hub()
        self.assertIsNotNone(mb.acf_check(P, part, mode="poset", proper="weak"))
        self.assertTrue(mb.cooccurrence_connected(P))
        self.assertEqual(set(mb.event_fibre_sizes(P, part).values()), {2})
        T = mb.acf_check(P, part, mode="poset", proper="weak")
        inv = mb.config_fibre_invariance_check(P, T, part, mode="poset")
        self.assertTrue(inv["equal_counts_on_all_nonempty_ordered_pairs"])
        self.assertTrue(inv["restriction_bijections_verified"])
        self.assertEqual({e["count"] for e in inv["nonempty_config_fibre_counts"]},
                         {2})

    def test_hub_base_tables_match_wave4_r7(self):
        B, P, V, part = mb.witness_hub()
        weak = mb.enumerate_bases(P, mode="weak")
        proper = mb.enumerate_bases(P, mode="poset", proper="weak")
        self.assertEqual(weak["raw_by_size"],
                         {"3": 1, "4": 7, "5": 9, "6": 10, "7": 5, "8": 1})
        self.assertEqual(weak["iso_classes_by_size"],
                         {"3": 1, "4": 3, "5": 4, "6": 5, "7": 3, "8": 1})
        self.assertEqual(proper["raw_by_size"],
                         {"4": 2, "5": 3, "6": 6, "7": 5, "8": 1})
        self.assertEqual(proper["iso_classes_by_size"],
                         {"4": 1, "5": 2, "6": 3, "7": 3, "8": 1})
        self.assertEqual(weak["minimum_size"], 3)
        self.assertEqual(weak["minimum_iso_classes"], 1)
        self.assertEqual(proper["minimum_size"], 4)
        self.assertEqual(proper["minimum_iso_classes"], 1)

    def test_hub_weak_prime_bases_and_minimum_distinction(self):
        B, P, V, part = mb.witness_hub()
        self.assertEqual(mb.enumerate_bases(B, mode="weak")["iso_classes_by_size"],
                         {"4": 1})
        self.assertEqual(mb.enumerate_bases(V, mode="weak")["iso_classes_by_size"],
                         {"3": 1})
        weak = mb.enumerate_bases(P, mode="weak")
        # both B (size 4) and V (size 3) are weak-prime bases of P;
        # the least-cardinality base is nevertheless unique (V).
        code_B = mb.canonical_target_code(
            {"events": B["events"],
             "configs": frozenset(S for S, _ in B["configs"])}, "weak")
        code_V = mb.canonical_target_code(
            {"events": V["events"],
             "configs": frozenset(S for S, _ in V["configs"])}, "weak")
        self.assertIn(code_V, weak["codes_by_size"]["3"])
        self.assertIn(code_B, weak["codes_by_size"]["4"])
        self.assertEqual(weak["minimum_iso_classes"], 1)

    def test_split_acf_and_labelled_proper_failure(self):
        B, P, part, labels_P, labels_B = mb.witness_split()
        self.assertIsNotNone(mb.acf_check(P, part, mode="poset", proper="weak",
                                          labels=labels_P, hist_labels=False))
        self.assertIsNone(mb.acf_check(P, part, mode="poset", proper="weak",
                                      labels=labels_P, hist_labels=True,
                                      require_labels=True))
        hc_l = mb.hist_codes(P, labels=labels_P, with_labels=True)
        hc_u = mb.hist_codes(P, with_labels=False)
        self.assertNotEqual(hc_l["e0"], hc_l["e1"])
        self.assertEqual(hc_u["e0"], hc_u["e1"])

    def test_split_history_surjectivity_failure_and_bases(self):
        B, P, part, labels_P, labels_B = mb.witness_split()
        T = mb.acf_check(P, part, mode="poset", proper="weak")
        tlabels = {i: labels_P[block[0]] for i, block in enumerate(part)}
        hs = mb.history_surjective_check(P, T, part, labels_source=labels_P,
                                         labels_target=tlabels, with_labels=True)
        self.assertFalse(hs["e0"]["surjective"])
        self.assertFalse(hs["e1"]["surjective"])
        self.assertTrue(hs["r0"]["surjective"])
        res = mb.enumerate_bases(P, mode="poset", proper="weak")
        self.assertEqual(res["minimum_size"], 4)
        self.assertEqual(res["minimum_iso_classes"], 1)
        self.assertEqual(mb.event_fibre_sizes(P, part),
                         {"0": 1, "1": 1, "2": 1, "3": 2})

    def test_bounded_search_counts(self):
        out = mb.bounded_nonuniqueness_search()
        self.assertEqual(out["2"]["families_checked"], 10)
        self.assertEqual(out["3"]["families_checked"], 523)
        self.assertEqual(out["2"]["nonunique_minimum_proper_base"], 0)
        self.assertEqual(out["3"]["nonunique_minimum_proper_base"], 0)


if __name__ == "__main__":
    unittest.main()
