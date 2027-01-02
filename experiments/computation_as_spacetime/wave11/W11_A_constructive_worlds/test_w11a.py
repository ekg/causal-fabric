#!/usr/bin/env python3
"""Stdlib unittest suite for the W11-A constructive worlds lab."""

import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import w11a_lab as lab  # noqa: E402


class W11ATests(unittest.TestCase):
    def test_mass_potential_and_active_bound(self):
        for n, m, edges, rules in [
            (2, 3, lab.path_edges(2), "positive"),
            (3, 2, lab.cycle_edges(3), "positive"),
            (2, 4, lab.path_edges(2), "tower"),
            (2, 4, lab.path_edges(2), "hardened"),
        ]:
            inv = lab.invariant_checks(lab.initial_positive(n, m), edges, rules, True)
            self.assertTrue(inv["mass_conserved"], (n, m, rules))
            self.assertTrue(inv["potential_strictly_decreasing"], (n, m, rules))
            self.assertTrue(inv["all_sites_A_at_least_1"], (n, m, rules))

    def test_positive_terminal_invariants_exact_counts(self):
        expected = {
            (2, 2): (75, 3, 1296),
            (2, 3): (388, 5, 3330558),
            (2, 4): (1669, 10, 12286304210),
            (3, 2): (955, 13, 9952032),
        }
        for (n, m), (states, terms, runs) in expected.items():
            edges = lab.path_edges(n) if n == 2 else lab.cycle_edges(3)
            summ = lab.terminal_summary(lab.initial_positive(n, m), edges, "positive")
            self.assertEqual(summ["n_states"], states)
            self.assertEqual(summ["n_terminals"], terms)
            self.assertEqual(summ["total_runs"], runs)
            self.assertEqual(summ["org_runs"], runs)
            M = n * m
            for row in summ["terminal_rows"]:
                self.assertTrue(all(x[0] == 0 and x[1] == 1 for x in row["state"]))
                self.assertEqual(row["S"], M)
                self.assertTrue(row["org"])
                self.assertGreaterEqual(row["assembled"], 1)

    def test_profile_is_multidimensional_not_single_scalar(self):
        rows = lab.terminal_summary(
            lab.initial_positive(2, 4), lab.path_edges(2), "positive"
        )["terminal_rows"]
        self.assertEqual({r["S"] for r in rows}, {8})
        self.assertGreater(len({r["assembled"] for r in rows}), 1)
        self.assertGreater(len({tuple(r["types_present"]) for r in rows}), 1)
        self.assertGreater(len({tuple(r["site_S"]) for r in rows}), 1)

    def test_positive_structural_repair_all_continuations(self):
        n = 2
        init = lab.initial_positive(n, 4)
        mid = tuple((2, 1, 0, 1, 0) for _ in range(n))
        row = lab.repair_row(init, lab.path_edges(2), "positive", v=0, mid=mid)
        self.assertTrue(row["mid_reachable"])
        self.assertEqual(row["clear_struct"]["org_runs"], 4649)
        self.assertEqual(row["clear_struct"]["runs_total"], 4649)
        self.assertEqual(row["clear_struct"]["min_events_to_org"], 2)
        self.assertTrue(row["clear_struct"]["org_immediate"] is False)

    def test_positive_active_deletion_is_partial_and_honest(self):
        n = 2
        init = lab.initial_positive(n, 4)
        mid = tuple((2, 1, 0, 1, 0) for _ in range(n))
        row = lab.repair_row(init, lab.path_edges(2), "positive", v=0, mid=mid)
        self.assertEqual(row["del_A"]["org_runs"], 55)
        self.assertEqual(row["del_A"]["runs_total"], 62)
        self.assertLess(row["del_A"]["org_runs"], row["del_A"]["runs_total"])
        self.assertEqual(row["del_A"]["min_events_to_org"], 2)

    def test_dead_and_static_controls(self):
        dead_init = tuple((3, 0, 0, 0, 0) for _ in range(2))
        self.assertFalse(lab.org(dead_init))
        self.assertEqual(len(lab.enabled_events(dead_init, lab.path_edges(2))), 0)
        static_init = tuple((0, 1, 0, 1, 0) for _ in range(2))
        self.assertTrue(lab.org(static_init))
        self.assertEqual(len(lab.enabled_events(static_init, lab.path_edges(2))), 0)
        row = lab.repair_row(static_init, lab.path_edges(2), "positive", mid=static_init)
        self.assertEqual(row["del_D"]["org_runs"], 0)
        self.assertIsNone(row["del_D"]["min_events_to_org"])

    def test_tower_and_hardened_controls_fail_active_repair(self):
        tower_init = lab.initial_positive(2, 4)
        tower_mid = tuple((2, 1, 0, 1, 0) for _ in range(2))
        tr = lab.repair_row(tower_init, lab.path_edges(2), "tower", mid=tower_mid)
        self.assertEqual(tr["del_A"]["org_runs"], 0)
        self.assertEqual(tr["clear_struct"]["org_runs"], tr["clear_struct"]["runs_total"])
        tflux = lab.active_flux_summary(tower_init, lab.path_edges(2), "tower")
        self.assertTrue(tflux["all_transitions_zero_flux"])

        hard_init = tuple((2, 1, 0, 1, 0) for _ in range(2))
        hr = lab.repair_row(hard_init, lab.path_edges(2), "hardened", mid=hard_init)
        self.assertEqual(hr["del_A"]["org_runs"], 0)
        self.assertEqual(hr["clear_struct"]["org_runs"], hr["clear_struct"]["runs_total"])
        hflux = lab.active_flux_summary(hard_init, lab.path_edges(2), "hardened")
        self.assertTrue(hflux["all_transitions_zero_flux"])

    def test_positive_active_flux_both_signs(self):
        flux = lab.active_flux_summary(
            lab.initial_positive(2, 4), lab.path_edges(2), "positive"
        )
        self.assertTrue(flux["has_positive_flux"])
        self.assertTrue(flux["has_negative_flux"])
        self.assertFalse(flux["all_transitions_zero_flux"])

    def test_noise_control_no_sustained_organization(self):
        ens = lab.noise_ensemble()
        self.assertEqual(ens["seeds_with_sustained_last_half"], 0)
        self.assertLess(ens["max_org_spell_observed"], lab.NOISE_STEPS // 2)
        self.assertGreater(ens["episodes_min"], 1)
        # Declared exogenous token-relabeling process, not a rule-instance world.
        self.assertIn("exogenous", ens["declared_process"].lower())
        self.assertFalse(ens["mass_conserved"])
        self.assertGreater(ens["max_abs_mass_drift_overall"], 0)
        self.assertEqual(ens["initial_mass_common"], 8)

    def test_causal_reach_path_and_star(self):
        p = lab.colonize_path(food=4)
        self.assertTrue(p["invariant_causal_depth_2d_minus_1"])
        self.assertTrue(p["food_cost_equals_2d"])
        self.assertEqual(
            [p["deliveries"][d]["causal_depth"] for d in (1, 2, 3)], [1, 3, 5]
        )
        s = lab.colonize_star(leaves=3, food_center=6)
        self.assertEqual(
            [s["deliveries"][l]["causal_depth"] for l in (1, 2, 3)], [1, 3, 5]
        )
        self.assertEqual(s["max_causal_depth"], 5)

    def test_rules_are_uniform_and_no_target_module_encoded(self):
        joined = " ".join(lab.POSITIVE_RULES).lower()
        for token in ("site0", "site_0", "module", "target", "tower", "repair_rule"):
            self.assertNotIn(token, joined)
        self.assertEqual(len(lab.POSITIVE_RULES), 5)
        self.assertIn("R5 edge u->v", lab.POSITIVE_RULES[-1])


if __name__ == "__main__":
    unittest.main()
