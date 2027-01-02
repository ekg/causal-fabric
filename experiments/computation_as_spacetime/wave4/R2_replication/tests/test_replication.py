"""Tests for independent Wave-4 replication of Wave-3 lanes R3/R4/R6/R8."""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import replicate  # noqa: E402


class TestReplication(unittest.TestCase):
    def test_r3_q4_and_small_controls(self):
        q4 = replicate.q4_torus_identity()
        self.assertTrue(q4["bijection"])
        self.assertTrue(q4["edges_preserved"])
        self.assertEqual(q4["n_edges"], 32)
        self.assertEqual(q4["mapping"]["0"], "0000")
        self.assertEqual(q4["mapping"]["1"], "0100")
        torus = replicate.torus_grid(4)
        st = replicate.graph_stats(torus)
        self.assertEqual((st["diameter"], st["radius"]), (4, 4))
        sep, _ = replicate.exact_balanced_separator(torus)
        self.assertEqual(sep, 6)
        lam = replicate.doubling_constant_exact(torus, st["dist"], 16)
        self.assertEqual(lam, 5)
        ov = replicate.overlap_edge_counts(torus)
        self.assertEqual((ov["true_edges"], ov["predicted_edges"],
                          ov["true_positives"], ov["edge_f1"]),
                         (32, 80, 32, 0.571429))

    def test_r3_path_and_grid6_overlap(self):
        path = replicate.path_graph(16)
        self.assertEqual(replicate.overlap_edge_counts(path)["edge_f1"], 1.0)
        grid6 = replicate.torus_grid(6)
        ov = replicate.overlap_edge_counts(grid6)
        self.assertEqual((ov["true_edges"], ov["predicted_edges"]), (72, 144))
        self.assertEqual(ov["edge_f1"], 0.666667)
        self.assertEqual(replicate.separator_lower_bound(grid6, 3), 4)

    def test_r4_threads_and_erasure_witness(self):
        r4 = replicate.r4_replication()
        relay = r4["relay_chain::chain2_rooted"]["strict_interior"]
        self.assertEqual(relay["n_realizations"], 15)
        self.assertEqual(relay["n_edges"], 20)
        self.assertEqual(relay["thread_sizes"], [5, 4, 3, 2, 1])
        self.assertEqual(
            r4["relay_chain::chain2_rooted"]["literal_D4"]["n_edges"], 40)
        self.assertEqual(
            r4["branch_merge::chain2_rooted"]["strict_interior"]["thread_sizes"],
            [5, 2, 2, 1, 1])
        self.assertEqual(
            r4["two_copies::chain2_rooted"]["strict_interior"]["thread_sizes"],
            [1, 1])
        audit = r4["erasure_record_audit_delete_bit0"]
        self.assertTrue(audit["00,11"]["injective"])
        self.assertTrue(audit["01,10"]["injective"])
        self.assertFalse(audit["00,10"]["injective"])
        self.assertEqual(audit["00,10"]["records"], ["0", "0"])

    def test_r6_cover_twins_and_finite_obstruction(self):
        r6 = replicate.r6_replication()
        c2, c3 = r6["covers"]["cover2"], r6["covers"]["cover3"]
        self.assertEqual((c2["num_events"], c2["num_configurations"],
                          c2["num_maximal_events"]), (8, 11, 2))
        self.assertEqual((c3["num_events"], c3["num_configurations"],
                          c3["num_maximal_events"]), (12, 16, 3))
        self.assertTrue(c2["all_past_views_equal_base"])
        self.assertTrue(c3["all_past_views_equal_base"])
        self.assertTrue(c2["conflict_hereditary_symmetric"])
        self.assertFalse(c2["has_configuration_of_all_events"])
        self.assertTrue(c2["every_event_in_some_configuration"])
        self.assertFalse(r6["negative_control_twisted_view_match"])
        self.assertEqual(r6["triangle_csp"]["minimal_unsat_witnesses"], [[0, 1, 2]])
        self.assertTrue(r6["triangle_csp"]["every_2_subset_satisfiable"])
        self.assertFalse(r6["fin_and_inf"]["finite_witness_exists"])

    def test_r8_rooted_counts_and_forcing_quotient(self):
        r8 = replicate.r8_replication()
        self.assertEqual(r8["rooted_family_totals_n0_to_n4"],
                         [1, 2, 8, 128, 32768])
        self.assertEqual(r8["rooted_hereditary_counts_n0_to_n4"],
                         [1, 2, 5, 19, 167])
        self.assertEqual(r8["rooted_active_all_counts_n0_to_n4"],
                         [1, 1, 5, 109, 32297])
        f = r8["forcing_n3"]
        self.assertEqual(f["quotient_size_distribution"],
                         {"1": 2, "2": 18, "3": 108})
        self.assertEqual(f["families_with_local_non_global_order"], 38)
        self.assertEqual(f["configurations_lower_sets_count"], 128)

    def test_committed_results(self):
        with open(os.path.join(HERE, "results.json")) as fh:
            res = json.load(fh)
        self.assertTrue(res["all_checks_passed"])
        self.assertEqual(res["checks_passed"], res["checks_total"])
        self.assertEqual(res["checks_total"], 78)


if __name__ == "__main__":
    unittest.main()
