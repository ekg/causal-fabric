"""Stdlib unittest suite for the Wave-4 R10 independent oracle."""

from __future__ import annotations

import ast
import json
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[5]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from experiments.computation_as_spacetime.wave4.R10_independent import core, crosscheck, run_all  # noqa: E402

LANE_DIR = Path(__file__).resolve().parent.parent
RESULTS_PATH = LANE_DIR / "results.json"
NOTE_PATH = REPO / "notes" / "computation_as_spacetime" / "wave4" / "R10_independent_oracle.md"


def _no_floats(obj):
    if isinstance(obj, float):
        return False
    if isinstance(obj, dict):
        return all(_no_floats(v) for v in obj.values())
    if isinstance(obj, list):
        return all(_no_floats(v) for v in obj)
    return True


class TestR10Independent(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))

    def test_results_file_and_all_checks(self):
        self.assertIn("theorem_checks", self.results)
        self.assertEqual(len(self.results["theorem_checks"]), 14)
        for check in self.results["theorem_checks"]:
            self.assertEqual(check["status"], "passed", check["id"])
        self.assertTrue(self.results["summary"]["all_checks_passed"])

    def test_no_floats_or_randomness(self):
        self.assertTrue(_no_floats(self.results))
        self.assertTrue(self.results["stdlib_only"])

    def test_exact_headline_values(self):
        r = self.results
        cfg = r["configuration_families"]
        self.assertEqual(cfg["rooted_family_totals_n0_to_n4"], [1, 2, 8, 128, 32768])
        self.assertEqual(cfg["rooted_hereditary_counts_n0_to_n4"], [1, 2, 5, 19, 167])
        self.assertEqual(cfg["rooted_active_all_counts_n0_to_n4"], [1, 1, 5, 109, 32297])
        self.assertEqual(cfg["forcing_n3"]["quotient_size_distribution"],
                         {"1": 2, "2": 18, "3": 108})
        self.assertEqual(cfg["forcing_n4"]["quotient_size_distribution"],
                         {"1": 2, "2": 42, "3": 648, "4": 32076})
        self.assertEqual(cfg["forcing_n3"]["families_with_some_local_non_global_order"], 38)
        ben = r["benchmarks"]
        self.assertFalse(ben["ternary_conflict_3"]["closure"]["s2_closed"])
        self.assertFalse(ben["ternary_conflict_3"]["closure"]["coherent"])
        self.assertTrue(ben["rensinck_example19_3"]["closure"]["s2_closed"] is False)
        self.assertEqual(ben["rensinck_example19_3"]["minimal_forbidden_masks"], [4])
        self.assertEqual(ben["rensinck_example19_3"]["prime_multiplicity_beta"],
                         {"0": 1, "1": 1, "2": 2})
        self.assertFalse(ben["unstable_disjunctive_3"]["closure"]["t_bullet_closed"])
        self.assertEqual(ben["unstable_disjunctive_3"]["prime_multiplicity_beta"],
                         {"0": 1, "1": 1, "2": 3})
        self.assertEqual(r["conflict_model_search"]["models_of_ternary_conflict_family"], 0)
        uni = r["uniform_rule_generativity"]
        self.assertEqual(uni["elementary_rule_properties"],
                         {"total": 256, "reflection_symmetric": 64,
                          "complement_equivariant": 16, "additive": 8, "affine": 16})
        self.assertEqual(
            {k: (v["preperiod"], v["period"])
             for k, v in uni["start_cycles"].items()},
            {"rule90_n5_seed1": (1, 3), "rule90_n6_seed1": (1, 2),
             "rule90_n7_seed1": (1, 7), "rule110_n5_seed1": (5, 1),
             "rule110_n6_seed1": (2, 9), "rule110_n5_allones": (1, 1),
             "rotation_left_5": (0, 5), "zero_fill_shift_5": (5, 1)})
        ctx = r["contextual_sections"]
        self.assertEqual(ctx["parity_triangle"]["global_section_count_join_dp"], 0)
        self.assertEqual(ctx["pr_box"]["global_section_count_join_dp"], 0)
        self.assertEqual(ctx["process_cycle"]["global_section_count_join_dp"], 0)
        self.assertEqual(ctx["control_independent_bits"]["global_section_count_join_dp"], 4)
        self.assertEqual(ctx["parity_triangle"]["linear_gf2_diagnostic"]["coefficient_rank"], 2)
        self.assertEqual(ctx["pr_box"]["linear_gf2_diagnostic"]["coefficient_rank"], 3)
        rep = r["repair_bounds"]
        self.assertEqual([row["max_n_with_n_le_2_pow_r_minus_1"]
                          for row in rep["record_table_r1_to_r6"]], [1, 3, 7, 15, 31, 63])
        self.assertTrue(all(row["exact_restorable"] == (row["k"] < row["n"])
                            for row in rep["repetition_code_{0^n,1^n}_erasure_tests"]))
        cov = r["covering_views"]
        for depth in range(7):
            self.assertIn(["C3", "C4", "C6", "C8"],
                          cov["classes_by_depth"][str(depth)])
            self.assertIn(["K33", "K4"], cov["classes_by_depth"][str(depth)])
        self.assertTrue(cov["covering_C6_to_C3"]["is_covering"])
        self.assertTrue(cov["covering_C8_to_C4"]["is_covering"])
        self.assertTrue(cov["crown_4_covered_by_8"]["is_causal_fibration"])
        fac = r["factorization_invariants"]
        self.assertEqual(fac["parity_interface_table"]["E6_A3"]["ord"], 2)
        self.assertEqual(fac["parity_interface_table"]["E6_A3"]["beta"], 2)
        self.assertEqual(fac["single_corner_relation"]["E5_corner_A1"]["ord"], 2)
        self.assertEqual(fac["single_corner_relation"]["E5_corner_A2"]["ord"], 1)
        self.assertEqual(fac["join_loss_witness"]["direct_sum_L1"], 1)
        self.assertEqual(fac["join_loss_witness"]["support_multiplicity_sum"], 1)
        self.assertEqual(fac["literal_configuration_dictionary"]["conflict_order_rho"], 3)

    def test_crosscheck_against_siblings(self):
        c = self.results["crosscheck"]
        self.assertTrue(c["all_targeted_checks_ok"])
        self.assertTrue(c["wave3_r8"]["available"])
        self.assertEqual(c["wave3_r8"]["checks_passed"], c["wave3_r8"]["checks_total"])
        self.assertGreaterEqual(c["wave3_r8"]["checks_total"], 100)
        for entry in c["wave4_siblings_discovered"]:
            self.assertEqual(len(entry["sha256"]), 64)
            self.assertFalse(entry.get("parse_error"), entry["lane"])
        self.assertEqual(c["wave4_sibling_mismatches"], [])
        # R2 and R8 were present in this run; generic/specific checks agreed.
        lanes = {e["lane"]: e for e in c["wave4_siblings_discovered"]}
        self.assertEqual(lanes["R2_replication"]["agreed_count"], 3)
        self.assertEqual(lanes["R8_factorization"]["specific_checks_agreed"], 32)

    def test_rebuild_pure_sections_match_stored(self):
        fresh = run_all.build_results()
        normalized = json.loads(json.dumps(fresh, sort_keys=True))
        for key in ("configuration_families", "benchmarks", "conflict_model_search",
                    "uniform_rule_generativity", "contextual_sections",
                    "repair_bounds", "covering_views", "factorization_invariants"):
            self.assertEqual(normalized[key], self.results[key], key)
        # Cross-check details depend on mutable sibling JSONs; compare only the
        # stable check ids/statuses and assert the fresh build passes all checks.
        self.assertEqual([(c["id"], c["status"]) for c in normalized["theorem_checks"]],
                         [(c["id"], c["status"]) for c in self.results["theorem_checks"]])
        self.assertEqual(normalized["summary"]["all_checks_passed"], True)

    def test_stdlib_only_imports(self):
        allowed = set(getattr(sys, "stdlib_module_names", ()))
        for name in ("core.py", "run_all.py", "crosscheck.py"):
            tree = ast.parse((LANE_DIR / name).read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        root = alias.name.split(".")[0]
                        self.assertTrue(root in allowed or root in ("experiments",),
                                        f"{name}: {root}")
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        root = node.module.split(".")[0]
                        self.assertTrue(root in allowed or root in ("experiments",),
                                        f"{name}: {root}")

    def test_note_and_readme_present(self):
        self.assertTrue(NOTE_PATH.exists(), NOTE_PATH)
        self.assertTrue((LANE_DIR / "README.md").exists())
        text = NOTE_PATH.read_text(encoding="utf-8")
        self.assertIn("DIRECTION.md", text)
        self.assertIn("Primary sources", text)

    def test_algorithm_sanity_checks(self):
        # GF(2) rank of the parity triangle rows is 2, augmented 3.
        self.assertEqual(core.gf2_rank([0b011, 0b110, 0b101]), 2)
        self.assertEqual(core.gf2_rank([0b011, 0b110, 0b101 | (1 << 3)]), 3)
        # complete-past DP equals direct intersection on a non-hereditary family.
        fam = [0, 1, 2, 3, 5, 6, 7]
        self.assertEqual(core.complete_past_dp(fam, 3),
                         core.complete_past_direct(fam, 3))
        # S2 on the literal rensinck family fails only through extendable pairs.
        prof = core.closure_profile([0, 1, 2, 3, 5, 6], 3)
        self.assertFalse(prof["s2_closed"])
        self.assertTrue(prof["coherent"])


if __name__ == "__main__":
    unittest.main()
