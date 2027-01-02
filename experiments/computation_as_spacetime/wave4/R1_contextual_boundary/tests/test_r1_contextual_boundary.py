#!/usr/bin/env python3
"""Exact validation for R1 contextual-boundary lab (stdlib unittest)."""

from __future__ import annotations

import importlib.util
import json
import sys
import unittest
from pathlib import Path

LANE = Path(__file__).resolve().parent.parent
MODULE = LANE / "experiment.py"
RESULTS = LANE / "results.json"


def load_module():
    spec = importlib.util.spec_from_file_location("r1_contextual_boundary", MODULE)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


class TestR1ContextualBoundary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load_module()
        cls.res = json.loads(RESULTS.read_text(encoding="utf-8"))
        cls.models = cls.res["classical_models"]
        cls.proc = cls.res["process_matrix"]

    def test_top_level_manifest(self):
        self.assertEqual(self.res["experiment"], "R1_contextual_boundary")
        self.assertEqual(self.res["wave"], 4)
        self.assertIn("summary", self.res)
        self.assertIn("classical_models", self.res)

    def test_classical_section_counts(self):
        self.assertEqual(self.models["definite_chain"]["global_section_count"], 4)
        self.assertEqual(self.models["branching_conflict"]["global_section_count"], 4)
        self.assertEqual(self.models["join_tree_acyclic_control"]["global_section_count"], 24)
        self.assertEqual(self.models["parity_triangle"]["global_section_count"], 0)
        self.assertEqual(self.models["mermin_square"]["global_section_count"], 0)

    def test_definite_possibility_fabrics(self):
        chain = self.models["definite_chain"]
        self.assertTrue(chain["definite_causal_order"])
        self.assertTrue(chain["unique_maximal"])
        self.assertTrue(chain["union_closed"])
        self.assertTrue(chain["intersection_closed"])
        self.assertFalse(chain["empty_global_section"])
        branch = self.models["branching_conflict"]
        self.assertEqual(branch["maximal_configuration_count"], 2)
        self.assertFalse(branch["unique_maximal"])
        self.assertFalse(branch["all_events_cooccur"])
        self.assertFalse(branch["empty_global_section"])

    def test_parity_triangle_exact(self):
        p = self.models["parity_triangle"]
        self.assertEqual(p["local_section_counts"], [2, 2, 2])
        self.assertTrue(p["pairwise_projection_agreement"])
        self.assertFalse(p["every_local_section_extends"])
        self.assertEqual(p["global_section_count"], 0)
        self.assertEqual(p["gf2"]["coefficient_rank"], 2)
        self.assertEqual(p["gf2"]["augmented_rank"], 3)
        self.assertFalse(p["gf2"]["consistent"])
        self.assertEqual(p["minimal_unsatisfiable_context_subsets"], [[0, 1, 2]])
        self.assertEqual(p["minimal_obstruction_arity"], 3)
        self.assertFalse(p["alpha_acyclic"])
        self.assertEqual(p["primal_cycle_rank"], 1)
        self.assertEqual(p["local_support_box_size"], 8)

    def test_mermin_square_exact(self):
        m = self.models["mermin_square"]
        self.assertEqual(m["n_contexts"], 6)
        self.assertEqual(m["context_arities"], [3, 3, 3, 3, 3, 3])
        self.assertEqual(m["local_section_counts"], [4, 4, 4, 4, 4, 4])
        self.assertTrue(m["pairwise_projection_agreement"])
        self.assertFalse(m["every_local_section_extends"])
        self.assertEqual(m["global_section_count"], 0)
        self.assertEqual(m["gf2"]["coefficient_rank"], 5)
        self.assertEqual(m["gf2"]["augmented_rank"], 6)
        self.assertFalse(m["gf2"]["consistent"])
        self.assertEqual(m["minimal_unsatisfiable_context_subsets"],
                         [[0, 1, 2, 3, 4, 5]])
        self.assertEqual(m["minimal_obstruction_arity"], 6)
        self.assertTrue(m["single_variable_marginals_full"])
        self.assertEqual(set(m["variable_context_occurrence"].values()), {2})
        self.assertFalse(m["alpha_acyclic"])
        self.assertEqual(m["local_support_box_size"], 512)

    def test_join_tree_positive_control(self):
        j = self.models["join_tree_acyclic_control"]
        self.assertEqual(j["local_section_counts"], [6, 12, 12])
        self.assertTrue(j["pairwise_projection_agreement"])
        self.assertTrue(j["every_local_section_extends"])
        self.assertTrue(j["alpha_acyclic"])
        self.assertEqual(j["minimal_unsatisfiable_context_subsets"], [])
        self.assertIsNone(j["minimal_obstruction_arity"])
        self.assertEqual(j["decomposable_level"], 2)
        self.assertEqual(j["closure_profile"]["1"]["closure_size"], 243)
        self.assertEqual(j["closure_profile"]["2"]["closure_size"], 24)
        self.assertEqual(j["local_support_box_size"], 243)

    def test_diagonal_image_of_classical_models(self):
        img = self.res["diagonal_image_of_classical_models"]
        self.assertEqual(img["parity_triangle"]["diagonal_image_size"], 0)
        self.assertTrue(img["parity_triangle"]["empty_image"])
        self.assertEqual(img["mermin_square"]["diagonal_image_size"], 0)
        self.assertTrue(img["mermin_square"]["empty_image"])
        self.assertEqual(img["join_tree_acyclic_control"]["diagonal_image_size"], 24)
        self.assertEqual(img["definite_chain"]["diagonal_image_size"], 4)

    def test_stochastic_parity_diagonal_obstruction(self):
        s = self.res["parity_stochastic_diagonal_obstruction"]
        self.assertEqual(s["coefficient_rank"], 7)
        self.assertEqual(s["augmented_rank"], 7)
        self.assertTrue(s["signed_system_consistent"])
        self.assertEqual(s["linear_solution_free_dimension"], 1)
        self.assertFalse(s["nonnegative_joint_exists"])
        self.assertEqual(s["lower_bound_on_free_parameter"], "1/2")
        self.assertEqual(s["upper_bound_on_free_parameter"], "0")

    def test_ocb_process_validity_and_exact_value(self):
        ocb = self.proc["ocb_process"]
        self.assertEqual(ocb["trace"]["exact"], "4")
        self.assertTrue(ocb["psd_proof"]["W_hermitian"])
        self.assertTrue(ocb["psd_proof"]["T1_T2_anticommute"])
        self.assertTrue(ocb["psd_proof"]["W_equals_half_P_plus"])
        self.assertEqual(ocb["psd_proof"]["P_plus_trace"]["exact"], "8")
        self.assertEqual(ocb["forbidden_pauli_terms_nonzero"], [])
        self.assertIn("A_preceq_B:A2B1", ocb["allowed_term_labels_used"])
        self.assertIn("B_preceq_A:A1B1B2", ocb["allowed_term_labels_used"])
        self.assertGreater(ocb["non_diagonal_entry_count"], 0)
        self.assertEqual(ocb["cptp_normalization_checks"]["measure_and_prepare"]["exact"], "1")
        self.assertEqual(ocb["cptp_normalization_checks"]["identity_channel"]["exact"], "1")
        game = ocb["game"]
        self.assertTrue(game["all_outcome_probabilities_normalized"])
        self.assertEqual(game["p_succ"]["exact"], "sqrt(2)/4 + 1/2")
        self.assertEqual(game["causal_bound"]["exact"], "3/4")
        self.assertTrue(game["violates_causal_inequality"])
        self.assertEqual(game["violation_margin"]["exact"], "-1/4 + sqrt(2)/4")

    def test_pinched_process_is_diagonal_causal_order_and_below_bound(self):
        pin = self.proc["pinched_process"]
        self.assertEqual(pin["trace"]["exact"], "4")
        self.assertTrue(pin["equals_pinching_of_ocb"])
        self.assertTrue(pin["diagonal_in_computational_basis"])
        self.assertEqual(pin["non_diagonal_entry_count"], 0)
        self.assertEqual(pin["forbidden_pauli_terms_nonzero"], [])
        self.assertEqual(pin["allowed_term_labels_used"], ["A_preceq_B:A2B1", "identity"])
        self.assertTrue(pin["in_A_preceq_B_causal_order_cone"])
        self.assertTrue(pin["causally_separable"])
        self.assertEqual(pin["cptp_normalization_checks"]["measure_and_prepare"]["exact"], "1")
        g = pin["game"]
        self.assertTrue(g["all_outcome_probabilities_normalized"])
        self.assertEqual(g["P_x_eq_b_given_bprime0"]["exact"], "1/2")
        self.assertEqual(g["P_y_eq_a_given_bprime1"]["exact"], "sqrt(2)/4 + 1/2")
        self.assertEqual(g["p_succ"]["exact"], "sqrt(2)/8 + 1/2")
        self.assertFalse(g["violates_causal_inequality"])

    def test_diagonal_embedding_retraction_and_failures(self):
        emb = self.proc["diagonal_embedding_retraction"]
        self.assertTrue(emb["Pi_after_E_on_probability_vector"])
        self.assertTrue(emb["Pi_after_E_on_deterministic_history"])
        self.assertTrue(emb["off_diagonal_coherence_lost"])
        self.assertTrue(emb["W_ocb_differs_from_pinching"])
        self.assertTrue(emb["non_functorial_under_channel_composition"])
        self.assertEqual(emb["full_composition_then_pinch_exact"], [["1", "0"], ["0", "0"]])
        self.assertEqual(emb["pinching_between_composition_exact"],
                         [["1/2", "0"], ["0", "1/2"]])

    def test_recomputation_matches_stored_summary(self):
        recomputed = self.mod.process_matrix_analysis()
        stored = self.proc
        self.assertEqual(
            recomputed["ocb_process"]["game"]["p_succ"]["exact"],
            stored["ocb_process"]["game"]["p_succ"]["exact"],
        )
        self.assertEqual(
            recomputed["pinched_process"]["game"]["p_succ"]["exact"],
            stored["pinched_process"]["game"]["p_succ"]["exact"],
        )
        self.assertEqual(
            recomputed["pinched_process"]["allowed_term_labels_used"],
            stored["pinched_process"]["allowed_term_labels_used"],
        )
        # Recompute the parity model from its definitions.
        p = self.mod.parity_triangle()
        self.assertEqual(p["global_section_count"], 0)
        self.assertEqual(p["minimal_unsatisfiable_context_subsets"], [[0, 1, 2]])
        # Recompute the Mermin model from its definitions.
        m = self.mod.mermin_square()
        self.assertEqual(m["global_section_count"], 0)
        self.assertEqual(m["minimal_obstruction_arity"], 6)


if __name__ == "__main__":
    unittest.main(verbosity=2)
