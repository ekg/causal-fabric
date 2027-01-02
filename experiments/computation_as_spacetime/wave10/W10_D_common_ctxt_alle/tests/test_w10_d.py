import json
import os
import subprocess
import sys
import unittest
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)


class W10DTests(unittest.TestCase):
    def test_experiment_and_check(self):
        r = subprocess.run([sys.executable, os.path.join(LAB, "experiment.py")],
                           capture_output=True, text=True, cwd=LAB)
        self.assertEqual(r.returncode, 0, r.stderr)
        r2 = subprocess.run([sys.executable, os.path.join(LAB, "check.py")],
                            capture_output=True, text=True, cwd=LAB)
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertIn("CHECK OK", r2.stdout)

    def test_results_json_flags(self):
        with open(os.path.join(LAB, "results.json"), encoding="utf-8") as f:
            res = json.load(f)
        self.assertTrue(res["all_checks_pass"])
        self.assertTrue(res["t14_independence"])
        c = res["chsh_affine_solvability"]
        self.assertEqual(c["rank_A"], 9)
        self.assertEqual(c["affine_rank_differences"], 8)
        self.assertEqual(c["linear_solution_dim"], 7)
        self.assertTrue(c["same_affine_solvability_data"])
        self.assertTrue(c["same_full_support"])
        self.assertTrue(c["uniform"]["feasible"])
        self.assertFalse(c["quantum"]["feasible"])
        self.assertEqual(c["quantum"]["CHSH_value"], {"a": "0", "b": "2"})
        cns = res["cns_affine"]
        self.assertTrue(cns["sep_decomposition_matches"])
        self.assertTrue(cns["ocb_signed_decomposition_matches"])
        self.assertTrue(cns["separable_nonnegative_barycentric"])
        self.assertTrue(cns["ocb_barycentric_has_negative_component"])
        self.assertTrue(cns["support_equal"])
        self.assertEqual(cns["support_sep"], ["I", "T1", "T2"])
        self.assertEqual(cns["support_ocb"], ["I", "T1", "T2"])
        self.assertEqual(res["parity_face"]["global_sections"], 0)
        self.assertEqual(res["parity_face"]["local_model_compatible"], True)
        self.assertEqual(res["mermin"]["global_sections"], 0)

    def test_t14_profiles_distinct(self):
        with open(os.path.join(LAB, "results.json"), encoding="utf-8") as f:
            res = json.load(f)
        profiles = [(r["CTX"], r["CNS"]) for r in res["t14_profiles"]]
        self.assertEqual(set(profiles), {(True, False), (False, True), (False, False), (True, True)})

    def test_no_floats(self):
        with open(os.path.join(LAB, "results.json"), encoding="utf-8") as f:
            res = json.load(f)

        def walk(x):
            if isinstance(x, float):
                raise AssertionError("float present")
            if isinstance(x, dict):
                for v in x.values():
                    walk(v)
            elif isinstance(x, list):
                for v in x:
                    walk(v)

        walk(res)


if __name__ == "__main__":
    unittest.main()
