"""Tests for the Wave-5 R11 independent Wave-4 replication.

Tests exercise replicate_wave4.py computations directly (no sibling imports).
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import replicate_wave4 as rw


class TestR1(unittest.TestCase):
    def test_parity_triangle(self):
        r = rw.r1_contextual()["parity_triangle"]
        self.assertEqual(r["global_sections"], 0)
        self.assertEqual(r["local_sections_per_context"], [2, 2, 2])
        self.assertEqual(r["gf2_rank_coefficients"], 2)
        self.assertEqual(r["gf2_rank_augmented"], 3)

    def test_mermin_square(self):
        r = rw.r1_contextual()["mermin_square"]
        self.assertEqual(r["global_sections"], 0)
        self.assertEqual(r["local_sections_per_context"], [4] * 6)
        self.assertEqual(r["gf2_rank_coefficients"], 5)
        self.assertEqual(r["gf2_rank_augmented"], 6)

    def test_stochastic_parity_bounds(self):
        r = rw.r1_contextual()["parity_stochastic"]
        self.assertEqual(r["coefficient_rank"], 7)
        self.assertEqual(r["augmented_rank"], 7)
        self.assertEqual(r["free_dimension"], 1)
        self.assertFalse(r["nonnegative_joint_exists"])
        self.assertEqual(r["free_parameter_bounds"], ["1/2", "0"])

    def test_ocb_psd_and_games(self):
        out = rw.r1_contextual()["ocb"]
        alg = out["algebra"]
        for key in ("T1_squared_identity", "T2_squared_identity",
                    "T1_T2_anticommute", "Pplus_projection",
                    "W_equals_half_Pplus", "W_hermitian"):
            self.assertTrue(alg[key], key)
        self.assertEqual(alg["trace_W"], "4")
        self.assertEqual(alg["trace_Pplus"], "8")
        self.assertTrue(out["protocol_ocb"]["violates_causal_bound_3_4"])
        self.assertEqual(out["protocol_ocb"]["p_succ"],
                         "sqrt(2)/4 + 1/2")
        self.assertFalse(out["protocol_pinched"]["violates_causal_bound_3_4"])
        self.assertEqual(out["protocol_pinched"]["p_succ"],
                         "sqrt(2)/8 + 1/2")


class TestR7(unittest.TestCase):
    def test_fabric_counts(self):
        self.assertEqual(rw.fabric_counts(),
                         {"1": 1, "2": 4, "3": 41, "4": 916})

    def test_covers_and_views(self):
        out = rw.r7_conflict()
        c2, c3 = out["covers"]["2"], out["covers"]["3"]
        self.assertEqual((c2["events"], c2["configurations"]), (8, 11))
        self.assertEqual((c3["events"], c3["configurations"]), (12, 16))
        self.assertEqual((c2["order_components"], c3["order_components"]),
                         (2, 3))
        for c in (c2, c3):
            self.assertTrue(c["order_fibration"])
            self.assertTrue(c["weak_conflict_fibration"])
            self.assertFalse(c["strong_conflict_fibration"])
            self.assertTrue(c["all_past_views_equal_base_image"])
        self.assertEqual(c2["intra_fibre_ordered_conflict_pairs"], 8)
        self.assertEqual(c3["intra_fibre_ordered_conflict_pairs"], 24)

    def test_minimum_base_F2_and_F3(self):
        out = rw.r7_conflict()["minimum_base_enumeration"]
        for name in ("F_2", "F_3"):
            e = out[name]
            self.assertEqual(e["fabrics_tested_by_size"],
                             {"1": 1, "2": 4, "3": 41, "4": 916})
            self.assertEqual(e["admitting_by_size"]["4"]["admitting"], 12)
            self.assertEqual(e["admitting_fabric_count"], 12)
            self.assertEqual(e["admitting_isomorphism_classes"], 1)
            self.assertEqual(e["minimum_size"], 4)

    def test_poset_structures_and_P_to_B(self):
        out = rw.r7_conflict()
        b, p = out["structures"]["B"], out["structures"]["P"]
        self.assertEqual((b["configurations"], p["configurations"]), (6, 11))
        self.assertEqual((b["maximal_configurations"],
                          p["maximal_configurations"]), (2, 4))
        self.assertEqual(b["derived_conflict_ordered_pairs"], 2)
        self.assertEqual(p["derived_conflict_ordered_pairs"], 32)
        self.assertFalse(b["derived_conflict_hereditary"])
        self.assertFalse(p["derived_conflict_hereditary"])
        self.assertTrue(b["least_event_in_all_nonempty"])
        self.assertFalse(p["least_event_in_all_nonempty"])
        self.assertEqual(p["minimal_events_from_configs"], ["r0", "r1"])
        pb = out["P_to_B"]
        self.assertTrue(pb["all_fibres_size_2"])
        self.assertTrue(pb["injective_on_configs"])
        self.assertTrue(pb["order_well_defined_matches_B"])
        self.assertTrue(pb["base_coverage"])
        self.assertTrue(pb["UEL"])
        self.assertTrue(pb["proper_hist_profile_match"])
        self.assertTrue(pb["cooccurrence_graph_connected"])
        self.assertTrue(pb["sheet_swap_automorphism"])

    def test_P_base_iso_tables(self):
        counts = rw.r7_conflict()["base_counts"]["P"]
        self.assertEqual(counts["weak_unlabelled"]["iso_classes_by_size"],
                         {"3": 1, "4": 3, "5": 4, "6": 5, "7": 3, "8": 1})
        self.assertEqual(counts["weak_labelled"]["iso_classes_by_size"],
                         {"4": 1, "5": 1, "6": 3, "7": 3, "8": 1})
        self.assertEqual(counts["poset_unlabelled"]["iso_classes_by_size"],
                         {"4": 1, "5": 2, "6": 3, "7": 3, "8": 1})
        self.assertEqual(counts["proper_labelled"]["iso_classes_by_size"],
                         {"4": 1, "5": 1, "6": 3, "7": 3, "8": 1})
        self.assertEqual(counts["proper_labelled"]["valid_partition_count"], 9)

    def test_V_partition_and_oriented_caveat(self):
        out = rw.r7_conflict()
        self.assertEqual(out["V_partition"], {
            "weak_unlabelled_valid": True,
            "weak_labelled_valid": False,
            "poset_unlabelled_valid": False,
            "poset_labelled_valid": False,
        })
        self.assertEqual(out["R6_oriented_caveat"], {
            "stored_relation_symmetric": False,
            "orientation_closed": True,
            "symmetrization_hereditary": True,
            "symmetrization_equals_derived_conflict": True,
        })


class TestR8(unittest.TestCase):
    def test_single_corner(self):
        r = rw.r8_factorization()["single_corner"]
        self.assertEqual((r["A1_join_loss"], r["A1_ord"]), (1, 2))
        self.assertEqual((r["A2_join_loss"], r["A2_ord"]), (0, 1))

    def test_factorization_table_close(self):
        rows = [x for x in rw.factorization_table()
                if x["n"] in (2, 3, 4)]
        self.assertTrue(all(x["matches"] for x in rows))
        self.assertTrue(all(x["box_cover_verified"] for x in rows))
        # spot values
        by = {(x["n"], x["A"]): x for x in rows}
        self.assertEqual((by[(4, 2)]["ord_min"], by[(4, 2)]["beta_min"]), (2, 2))
        self.assertEqual((by[(3, 1)]["ord_min"], by[(3, 1)]["beta_min"]), (3, 4))

    def test_join_loss_identity(self):
        r = rw.charted_identity_check()
        self.assertEqual(r["realizations_checked"], 350)
        self.assertEqual(r["identity_holds_count"], 350)
        self.assertEqual(r["lossless_iff_L1_L2_count"], 350)
        self.assertEqual(r["lossless_realizations"], 230)

    def test_premium_small_and_sequence(self):
        p = rw.premium_incidence()
        q = {row["Q_size"]: row for row in p["exhaustive_Q_le_3"]}
        self.assertEqual((q[2]["specs"], q[2]["positive_premium"],
                          q[2]["max_premium"]), (144, 26, 2))
        self.assertEqual((q[3]["specs"], q[3]["positive_premium"],
                          q[3]["max_premium"]), (3136, 1258, 2))
        self.assertEqual(p["complete_availability_premium_m_1_to_8"],
                         [0, 2, 3, 4, 10, 12, 14, 16])
        self.assertEqual(
            p["complete_availability_exhaustive_min_peak_m_le_3"],
            {"1": 1, "2": 4, "3": 6})


if __name__ == "__main__":
    unittest.main()
