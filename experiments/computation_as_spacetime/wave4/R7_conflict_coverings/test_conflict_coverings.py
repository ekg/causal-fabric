#!/usr/bin/env python3
"""Unit tests for R7 conflict-fabric coverings experiment (stdlib unittest)."""

import json
import sys
import unittest
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import conflict_coverings as CC  # noqa: E402

RESULTS = None


def setUpModule():
    global RESULTS
    RESULTS = CC.build_results()


class TestOrientationAndHeredity(unittest.TestCase):
    def test_r6_orientation_caveat_resolved(self):
        base = CC.diamond_base()
        F2 = CC.r6_conflict_cover(base, 2)
        stored = F2["oriented_storage"]
        sym = F2["conflict_symmetric"]
        self.assertFalse(CC.is_symmetric(stored))
        self.assertTrue(CC.oriented_hereditary(F2["events"], F2["less"], stored)[0])
        self.assertTrue(CC.symmetric_conflict_hereditary(
            F2["events"], F2["less"], sym)[0])
        confs = CC.conflict_free_downsets(F2["events"], F2["less"], sym)
        derived = CC.derived_conflict(
            {"events": F2["events"],
             "configs": [(frozenset(c), frozenset()) for c in confs]})
        self.assertEqual(derived, sym)

    def test_minimal_nonhereditary_conflict(self):
        E = ("a", "b", "c")
        L = CC._pairs([("a", "b"), ("b", "c"), ("a", "c")])
        C = CC._pairs([("a", "b"), ("b", "a")])
        ok, wit = CC.symmetric_conflict_hereditary(E, L, C)
        self.assertFalse(ok)
        self.assertIsNotNone(wit)
        confs = CC.conflict_free_downsets(E, L, C)
        live = set().union(*[set(c) for c in confs])
        self.assertEqual(live, {"a"})
        self.assertEqual(set(E) - live, {"b", "c"})

    def test_full_directed_order_encoding(self):
        # Regression against the R6 past-view code bug: encoding only i<j
        # allowed reverse topological permutations to make every order bit 0.
        base = CC.diamond_base()
        code = CC.past_view_code(base, "d")
        self.assertEqual(code[0], 4)
        self.assertTrue(any(code[1]))
        B = CC.make_B()
        hc = CC.hist_codes(B, with_labels=True)
        chain_bits = list(hc["e"])[0][2]
        self.assertTrue(any(chain_bits))

    def test_derived_conflict_symmetric_but_not_hereditary(self):
        B = CC.make_B()
        P = CC.make_P()
        C = CC.derived_conflict(B)
        self.assertTrue(CC.is_symmetric(C))
        ok, wit = CC.derived_conflict_hereditary(B)
        self.assertFalse(ok)
        self.assertIsNotNone(wit)
        okP, witP = CC.derived_conflict_hereditary(P)
        self.assertFalse(okP)
        self.assertIsNotNone(witP)


class TestPrimeFabricCovers(unittest.TestCase):
    def test_r6_covers_configs_and_views(self):
        base = CC.diamond_base()
        base_confs = CC.conflict_free_downsets(base["events"], base["less"],
                                               base["conflict"])
        for sheets, expected in ((2, 11), (3, 16)):
            F = CC.r6_conflict_cover(base, sheets)
            confs = CC.conflict_free_downsets(F["events"], F["less"],
                                              F["conflict_symmetric"])
            self.assertEqual(len(confs), expected)
            self.assertEqual(len(confs), 1 + sheets * (len(base_confs) - 1))
            for (i, x) in F["events"]:
                self.assertEqual(CC.past_view_code(F, (i, x)),
                                 CC.past_view_code(base, x))
                past = [e for e in F["events"]
                        if e == (i, x) or (e, (i, x)) in F["less"]]
                mapping = {e: e[1] for e in past}
                self.assertTrue(CC.view_isomorphism_witness(
                    F, (i, x), base, x, mapping))

    def test_r6_cover_fibration_classes(self):
        base = CC.diamond_base()
        for sheets in (2, 3):
            F = CC.r6_conflict_cover(base, sheets)
            p = {(i, x): x for (i, x) in F["events"]}
            checks = CC.conflict_fibration_check(F, base, p)
            self.assertTrue(checks["is_order_fibration"])
            self.assertTrue(checks["is_weak_conflict_fibration"])
            self.assertFalse(checks["is_strong_conflict_fibration"])
            self.assertFalse(checks["conflict_monotone"])
            self.assertGreater(checks["intra_fibre_conflict_pairs"], 0)
            self.assertIsNotNone(checks["intra_fibre_conflict_witness"])
            self.assertTrue(checks["conflict_monotone_witness"]["intra_fibre"])
            self.assertEqual(
                checks["intra_fibre_conflict_witness"]["image"],
                checks["conflict_monotone_witness"]["images"][0])
            self.assertEqual(
                checks["conflict_monotone_witness"]["images"][0],
                checks["conflict_monotone_witness"]["images"][1])

    def test_crown_control(self):
        b, c, p = CC.crown_pair()
        oc = CC.order_fibration_check(c, b, p)
        fc = CC.conflict_fibration_check(c, b, p)
        self.assertTrue(oc["is_order_fibration"])
        self.assertTrue(fc["is_strong_conflict_fibration"])


class TestPosetEventStructures(unittest.TestCase):
    def test_family_properties(self):
        B, P, V = CC.make_B(), CC.make_P(), CC.make_V()
        for F in (B, P, V):
            fp = CC.family_properties(F)
            self.assertTrue(fp["configs_are_strict_posets"])
            self.assertTrue(fp["prefix_closed"])
            self.assertTrue(fp["coherent"])
            self.assertTrue(fp["events_union"])
            self.assertTrue(fp["empty_configuration"])
            self.assertTrue(fp["rooted_configuration_structure"])
            self.assertFalse(fp["event_set_family_hereditary"])
        self.assertTrue(CC.family_properties(B)["unique_minimal_event"])
        self.assertEqual(CC.family_properties(B)["least_event_in_all_nonempty_configs"],
                         ["r"])
        self.assertFalse(CC.family_properties(P)["unique_minimal_event"])
        self.assertEqual(set(CC.family_properties(P)["minimal_events_from_configs"]),
                         {"r0", "r1"})

    def test_sheet_swap_and_connectedness(self):
        P = CC.make_P()
        sigma = {x: (x[0] + "1" if x[1] == "0" else x[0] + "0")
                 for x in P["events"]}
        self.assertTrue(CC.check_automorphism(P, sigma))
        cg = CC.cooccurrence_graph(P)
        self.assertTrue(cg["connected"])
        self.assertEqual(cg["num_edges"], 12)
        self.assertEqual(len(CC.maximal_configurations(P)), 4)
        self.assertEqual(len(CC.maximal_configurations(CC.make_B())), 2)

    def test_history_profile_precision(self):
        B, P = CC.make_B(), CC.make_P()
        hcB = CC.hist_codes(B, with_labels=True)
        huB = CC.hist_codes(B, with_labels=False)
        self.assertEqual(len(hcB["e"]), 2)
        self.assertEqual(len(huB["e"]), 1)
        self.assertNotEqual(hcB["b"], hcB["c"])
        pB = {"r0": "r", "r1": "r", "b0": "b", "b1": "b",
              "c0": "c", "c1": "c", "e0": "e", "e1": "e"}
        hcP = CC.hist_codes(P, with_labels=True)
        for x in P["events"]:
            self.assertEqual(hcP[x], hcB[pB[x]])


class TestACF(unittest.TestCase):
    def test_p_to_B_proper(self):
        P, B = CC.make_P(), CC.make_B()
        pB = {"r0": "r", "r1": "r", "b0": "b", "b1": "b",
              "c0": "c", "c1": "c", "e0": "e", "e1": "e"}
        blocks = CC._blocks_from_map(P, pB)
        self.assertIsNotNone(CC.poset_base(P, blocks, require_labels=True,
                                           require_hist=True, hist_labels=True))
        self.assertIsNotNone(CC.poset_base(P, blocks, require_labels=False,
                                           require_hist=True, hist_labels=False))
        self.assertIsNotNone(CC.weak_set_base(P, blocks, require_labels=False))
        self.assertTrue(RESULTS["poset_event_structures"]["p_to_B"]
                        ["past_profile_equality_every_event"])

    def test_pV_weak_vs_proper(self):
        P = CC.make_P()
        pV = {"r0": 0, "r1": 0, "b0": 1, "b1": 2, "c0": 2, "c1": 1,
              "e0": 2, "e1": 1}
        blocks = CC._blocks_from_map(P, pV)
        self.assertIsNotNone(CC.weak_set_base(P, blocks, require_labels=False))
        self.assertIsNone(CC.weak_set_base(P, blocks, require_labels=True))
        self.assertIsNone(CC.poset_base(P, blocks, require_labels=False,
                                        require_hist=False))
        self.assertIsNone(CC.poset_base(P, blocks, require_labels=True,
                                        require_hist=False))
        orders = defaultdict(set)
        for S, O in P["configs"]:
            A = frozenset(pV[x] for x in S)
            orders[A].add(frozenset((pV[a], pV[b]) for a, b in O))
        self.assertTrue(any(len(v) > 1 for v in orders.values()))
        mixed = [sorted(es) for es in CC._fibres_from_map(pV).values()
                 if len({P["labels"][e] for e in es}) > 1]
        self.assertEqual(len(mixed), 2)


class TestMinimumBases(unittest.TestCase):
    def test_t7_counts_and_min_base(self):
        mb = RESULTS["minimum_base_enumeration"]
        p = mb["P"]
        self.assertEqual(p["weak_set_unlabelled"]["iso_classes_by_size"],
                         {"3": 1, "4": 3, "5": 4, "6": 5, "7": 3, "8": 1})
        self.assertEqual(p["proper_unlabelled_hist"]["iso_classes_by_size"],
                         {"4": 1, "5": 2, "6": 3, "7": 3, "8": 1})
        self.assertEqual(p["proper_labelled"]["iso_classes_by_size"],
                         {"4": 1, "5": 1, "6": 3, "7": 3, "8": 1})
        self.assertTrue(mb["comparisons_with_T7"]["weak_set_unlabelled_matches_T7"])
        self.assertTrue(mb["comparisons_with_T7"]["proper_unlabelled_hist_matches_T7"])
        self.assertFalse(mb["comparisons_with_T7"]["strict_labelled_proper_matches_T7"])
        # minimum bases
        self.assertEqual(p["weak_set_unlabelled"]["min_size"], 3)
        self.assertEqual(p["weak_set_unlabelled"]["min_iso_classes"], 1)
        for variant in ("proper_unlabelled_hist", "proper_labelled"):
            self.assertEqual(p[variant]["min_size"], 4)
            self.assertEqual(p[variant]["min_iso_classes"], 1)
        # B and V are self-prime in every variant
        for name, size in (("B", 4), ("V", 3)):
            for variant in p:
                if not isinstance(p[variant], dict) or "min_size" not in p[variant]:
                    continue
                self.assertEqual(mb[name][variant]["min_size"], size)
                self.assertEqual(mb[name][variant]["min_iso_classes"], 1)
                self.assertEqual(len(mb[name][variant]["min_partition_examples"]), 1)
                self.assertEqual(sorted(mb[name][variant]["min_partition_examples"][0]),
                                 sorted([[e] for e in
                                         (CC.make_B() if name == "B" else CC.make_V())["events"]]))


class TestR6MinimumBase(unittest.TestCase):
    def test_exhaustive_past_view_bases(self):
        mb = RESULTS["prime_conflict_fabrics"]["minimum_base_past_view_fibration"]
        for key in ("cover_2", "cover_3"):
            info = mb[key]
            self.assertEqual(info["fabrics_tested_by_size"],
                             {"1": 1, "2": 4, "3": 41, "4": 916})
            for k in ("1", "2", "3"):
                self.assertEqual(info["admitting_by_size"][k]["admitting"], 0)
            self.assertEqual(info["minimum_size"], 4)
            self.assertEqual(info["admitting_isomorphism_classes"], 1)
            self.assertTrue(info["minimum_base_is_unique_iso_class"])


class TestResultsJSON(unittest.TestCase):
    def test_results_file_matches_build(self):
        path = HERE / "results.json"
        self.assertTrue(path.exists())
        loaded = json.loads(path.read_text())
        self.assertEqual(loaded["experiment"], "R7_conflict_coverings")
        self.assertTrue(loaded["independent_checks"]["all_passed"])
        self.assertEqual(loaded["prime_conflict_fabrics"]["covers"]["2"]
                         ["num_configurations_sym_conflict"], 11)
        self.assertEqual(loaded["prime_conflict_fabrics"]["covers"]["3"]
                         ["num_configurations_sym_conflict"], 16)
        self.assertEqual(loaded["minimum_base_enumeration"]["P"]
                         ["weak_set_unlabelled"]["iso_classes_by_size"],
                         RESULTS["minimum_base_enumeration"]["P"]
                         ["weak_set_unlabelled"]["iso_classes_by_size"])


if __name__ == "__main__":
    unittest.main()
