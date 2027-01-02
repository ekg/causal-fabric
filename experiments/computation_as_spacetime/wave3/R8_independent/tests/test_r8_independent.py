"""Tests for the R8 independent Wave-3 oracle (stdlib unittest-compatible)."""

from __future__ import annotations

import ast
import json
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[5]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from experiments.computation_as_spacetime.wave3.R8_independent import core, crosscheck, run_all  # noqa: E402

LANE_DIR = Path(__file__).resolve().parent.parent
RESULTS_PATH = LANE_DIR / "results.json"
NOTE_PATH = REPO / "notes" / "computation_as_spacetime" / "wave3" / "R8_independent_oracle.md"
RESULTS = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


def _has_float(obj):
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


class TestR8IndependentOracle(unittest.TestCase):
    def test_rebuild_is_exact_and_deterministic(self):
        rebuilt = run_all.serialize_results(run_all.build_results())
        self.assertEqual(rebuilt.encode("utf-8"), RESULTS_PATH.read_bytes())
        self.assertEqual(run_all.serialize_results(run_all.build_results()), rebuilt)

    def test_schema_summary_and_no_floats(self):
        self.assertEqual(RESULTS["lane"], "R8_independent_oracle")
        self.assertEqual(RESULTS["wave"], 3)
        self.assertEqual(RESULTS["schema_version"], 1)
        self.assertIs(RESULTS["stdlib_only"], True)
        s = RESULTS["summary"]
        self.assertEqual(s["check_count"], len(RESULTS["theorem_checks"]))
        self.assertEqual(s["checks_passed"], s["check_count"])
        self.assertIs(s["all_checks_passed"], True)
        self.assertEqual(s["benchmark_family_count"], 8)
        self.assertEqual(s["covering_graph_count"], 8)
        self.assertEqual(s["finite_state_instance_count"], 8)
        self.assertEqual(s["contextual_model_count"], 3)
        self.assertGreaterEqual(s["crosschecked_lane_count"], 4)
        self.assertTrue(all(c["status"] == "passed" for c in RESULTS["theorem_checks"]))
        self.assertFalse(_has_float(RESULTS))

    def test_stdlib_only_and_no_nondeterministic_imports(self):
        stdlib = set(sys.stdlib_module_names)
        local = {"core", "run_all", "crosscheck"}
        for name in ("core.py", "run_all.py", "crosscheck.py"):
            path = LANE_DIR / name
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        self.assertIn(alias.name.split(".")[0], stdlib | local, (name, alias.name))
                elif isinstance(node, ast.ImportFrom):
                    if node.level:
                        self.assertTrue(node.module in local or node.module is None,
                                        (name, node.module))
                    else:
                        self.assertIn((node.module or "").split(".")[0], stdlib, (name, node.module))
            text = path.read_text(encoding="utf-8")
            for token in ("import random", "import time", "import numpy", "datetime", "float("):
                self.assertNotIn(token, text, (name, token))

    def test_configuration_enumeration_and_forcing(self):
        cfg = RESULTS["configuration_families"]
        self.assertEqual(cfg["rooted_family_totals_n0_to_n4"], [1, 2, 8, 128, 32768])
        self.assertEqual(cfg["rooted_hereditary_counts_n0_to_n4"], [1, 2, 5, 19, 167])
        self.assertEqual(cfg["rooted_active_all_counts_n0_to_n4"], [1, 1, 5, 109, 32297])
        f3 = cfg["forcing_n3"]
        self.assertEqual(f3["family_count"], 128)
        self.assertEqual(f3["forcing_algorithms_agree"], 128)
        self.assertEqual(f3["preorders"], 128)
        self.assertEqual(f3["partial_order_quotients"], 128)
        self.assertEqual(f3["all_configurations_lower_sets"], 128)
        self.assertEqual(f3["quotient_size_distribution"], {"1": 2, "2": 18, "3": 108})
        self.assertEqual(f3["local_order_algorithms_agree"], 128)
        self.assertEqual(f3["local_order_restricted_quotient_is_poset"], 128)
        self.assertEqual(f3["global_forcing_implies_local"], 128)
        self.assertEqual(f3["global_equals_intersection_local"], 128)
        self.assertGreater(f3["families_with_some_local_non_global_order"], 0)
        f4 = cfg["forcing_n4"]
        self.assertEqual(f4["forcing_algorithms_agree"], 32768)
        self.assertEqual(f4["preorders"], 32768)

    def test_conflict_closure_and_prime_multiplicity(self):
        b = RESULTS["benchmarks"]
        t = b["ternary_conflict_3"]
        r = b["rensinck_example19_3"]
        d = b["disjunctive_cause_3"]
        u = b["unstable_disjunctive_3"]
        self.assertEqual(t["minimal_forbidden_masks"], [7])
        self.assertEqual(t["conflict_order_rho_hereditary_closure"], 3)
        self.assertFalse(t["closure"]["s2_closed"])
        self.assertFalse(t["closure"]["coherent"])
        self.assertTrue(t["closure"]["t_bullet_closed"])
        self.assertEqual(t["prime_multiplicity_beta"], {"0": 1, "1": 1, "2": 1})
        self.assertEqual(r["minimal_forbidden_masks"], [4])
        self.assertEqual(r["minimal_forbidden_masks_hereditary_closure"], [7])
        self.assertEqual(r["conflict_order_rho_hereditary_closure"], 3)
        self.assertFalse(r["closure"]["s2_closed"])
        self.assertTrue(r["closure"]["coherent"])
        self.assertTrue(r["closure"]["t_bullet_closed"])
        self.assertEqual(r["prime_multiplicity_beta"], {"0": 1, "1": 1, "2": 2})
        self.assertEqual(d["prime_multiplicity_beta"], {"0": 1, "1": 1, "2": 2})
        self.assertEqual(d["forcing"], [])
        self.assertEqual(d["local_order_nonreflexive_pairs_by_config"]["5"], [[0, 2]])
        self.assertEqual(d["local_order_nonreflexive_pairs_by_config"]["6"], [[1, 2]])
        self.assertFalse(u["closure"]["t_bullet_closed"])
        self.assertEqual(u["prime_multiplicity_beta"], {"0": 1, "1": 1, "2": 3})
        self.assertFalse(u["least_primes"]["2"]["all_primes_in_family"])
        self.assertEqual(RESULTS["conflict_model_search"]["models_of_ternary_conflict_family"], 0)

    def test_generativity_obstructions(self):
        g = RESULTS["generativity"]
        self.assertEqual(g["bounded_interface_type_bounds"]["q2_m1"]["type_bound"], 512)
        self.assertEqual(g["bounded_interface_type_bounds"]["q2_m2"]["type_bound"], 2 ** 49)
        self.assertTrue(g["w5_parity_tower"]["all_types_distinct"])
        self.assertEqual(g["w5_parity_tower"]["distinct_operational_types"], 8)
        w6 = g["w6_conflict_branch_truncation"]
        self.assertEqual(w6["max_config_height"], 4)
        self.assertEqual(w6["event_count"], 10)
        self.assertIs(w6["cross_branch_union_absent"], True)
        self.assertIs(w6["UA_in_truncation"], False)
        self.assertEqual([h["max_supported_events"] for h in g["finite_causal_horizon_bounds_k2"]],
                         [1, 3, 7, 15, 31])

    def test_contextual_boundary_sections(self):
        ctx = RESULTS["contextual_sections"]
        pt = ctx["parity_triangle"]
        pr = ctx["pr_box"]
        ct = ctx["control_independent_bits"]
        self.assertEqual(pt["global_section_count_bruteforce"], 0)
        self.assertTrue(pt["algorithms_agree_satisfiability"])
        self.assertTrue(pt["local_supports_nonempty"])
        self.assertTrue(pt["overlap_marginals_equal"])
        self.assertTrue(pt["proper_context_subsets_satisfiable"])
        self.assertEqual(pt["minimal_unsat_core_size"], 3)
        self.assertEqual(pt["linear_gf2_relaxation"]["coefficient_rank"], 2)
        self.assertEqual(pt["linear_gf2_relaxation"]["augmented_rank"], 3)
        self.assertFalse(pt["linear_gf2_relaxation"]["consistent"])
        self.assertEqual(pr["global_section_count_bruteforce"], 0)
        self.assertTrue(pr["no_global_section_but_all_overlap_marginals_full"])
        self.assertEqual(pr["linear_gf2_relaxation"]["coefficient_rank"], 3)
        self.assertEqual(pr["linear_gf2_relaxation"]["augmented_rank"], 4)
        self.assertEqual(ct["global_section_count_bruteforce"], 4)
        self.assertTrue(ct["algorithms_agree_satisfiability"])

    def test_covering_views_and_coverings(self):
        cv = RESULTS["covering_views"]
        self.assertTrue(cv["recursive_equals_message_views_depths_0_to_6"])
        classes = cv["classes_by_depth"]
        for d in range(7):
            self.assertTrue(any(all(c in g for c in ["C3", "C4", "C6", "C8"])
                                for g in classes[str(d)]))
            self.assertTrue(any(all(c in g for c in ["K4", "K33"])
                                for g in classes[str(d)]))
        self.assertEqual(classes["0"][0], ["C3", "C4", "C6", "C8"])
        self.assertEqual(cv["diameters"]["C3"], 1)
        self.assertEqual(cv["diameters"]["C6"], 3)
        self.assertTrue(cv["covering_C6_to_C3"]["is_covering"])
        self.assertTrue(cv["covering_C8_to_C4"]["is_covering"])
        self.assertEqual(cv["covering_C6_to_C3"]["fiber_sizes"], [2, 2, 2])

    def test_finite_state_and_cofinal(self):
        fin = RESULTS["finite_state"]
        expected = {
            "rule90_n5_seed1": [1, 3], "rule90_n6_seed1": [1, 2],
            "rule90_n7_seed1": [1, 7], "rule110_n5_seed1": [5, 1],
            "rule110_n6_seed1": [2, 9], "rule110_n5_allones": [1, 1],
            "rotation_left_5": [0, 5], "zero_fill_shift_5": [5, 1],
        }
        for name, mu_lam in expected.items():
            self.assertEqual(fin[name]["start_brent"], mu_lam)
            self.assertEqual(fin[name]["start_brent"], fin[name]["start_orbit_dict"])
            self.assertTrue(fin[name]["all_states_brent_equals_orbit"])
            self.assertTrue(fin[name]["orbit_bound_mu_plus_lambda_leq_state_count"])
            self.assertTrue(fin[name]["cycle_states_distinct"])
        fi = RESULTS["cofinal"]["fin_and_inf"]
        self.assertFalse(fi["finite_witness_exists"])
        self.assertTrue(fi["cofinal_witness"])
        self.assertTrue(fi["finite_prefix_projections_of_each_constraint_full"])
        ex = RESULTS["cofinal"]["vgp_example20_finite"]
        self.assertTrue(ex["every_finite_prefix_is_configuration"])
        self.assertFalse(ex["finite_witness_for_limit_absence"])
        self.assertFalse(ex["limit_N_is_configuration"])

    def test_crosschecks_and_deliverables(self):
        cross = RESULTS["crosscheck"]
        self.assertTrue(cross["all_targeted_checks_ok"])
        lanes = {l["lane"]: l for l in cross["targeted_lane_checks"]}
        self.assertEqual(set(lanes), {"R1_falsification", "R2_blinded", "R3_geometry", "R4_repair"})
        for lane in lanes.values():
            self.assertTrue(lane["all_ok"])
            self.assertTrue(all(c["ok"] for c in lane["targeted_checks"]))
        discovered = {d["lane"] for d in cross["wave3_results_discovered"]}
        self.assertNotIn("R8_independent", discovered)
        self.assertTrue((LANE_DIR / "README.md").exists())
        self.assertTrue(NOTE_PATH.exists())
        note = NOTE_PATH.read_text(encoding="utf-8")
        for phrase in ("DIRECTION.md", "Orientation", "What this does not claim",
                       "van Glabbeek", "Example 19"):
            self.assertIn(phrase, note)


if __name__ == "__main__":
    unittest.main()
