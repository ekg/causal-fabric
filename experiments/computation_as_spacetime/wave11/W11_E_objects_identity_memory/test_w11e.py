#!/usr/bin/env python3
"""Stdlib unittest suite for W11-E (does not import the producer)."""
import hashlib, json, os, subprocess, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))

class TestW11E(unittest.TestCase):
    def run_py(self, script, env=None):
        e = dict(os.environ); e["PYTHONDONTWRITEBYTECODE"] = "1"
        if env: e.update(env)
        return subprocess.run([sys.executable, os.path.join(HERE, script)],
                              cwd=HERE, env=e, capture_output=True, text=True, timeout=60)

    def test_lab_exit_and_all_checks(self):
        p = self.run_py("w11e_lab.py")
        self.assertEqual(p.returncode, 0, p.stderr + p.stdout)
        self.assertIn("all_checks_pass= True", p.stdout)
        with open(os.path.join(HERE, "results.json")) as f:
            res = json.load(f)
        self.assertTrue(res["all_checks_pass"])
        self.assertEqual(res["checks_count"], res["checks_passed"])
        self.assertGreaterEqual(res["checks_count"], 25)

    def test_independent_checker(self):
        p = self.run_py("check_results.py")
        self.assertEqual(p.returncode, 0, p.stderr + p.stdout)
        self.assertIn("ok= True", p.stdout)

    def test_memory_relations(self):
        with open(os.path.join(HERE, "results.json")) as f:
            res = json.load(f)
        mem = res["memory"]
        self.assertEqual(mem["A_frozen"]["relation"], [[0, 0], [1, 1]])
        self.assertEqual(mem["B_frozen"]["relation"], [[0, 0], [1, 1]])
        self.assertFalse(mem["A_clean"]["product"])
        self.assertTrue(mem["B_clean"]["product"])
        self.assertTrue(mem["A_full"]["product"])
        self.assertTrue(mem["B_full"]["product"])
        self.assertTrue(mem["A_Lflip"]["product"])
        self.assertTrue(mem["A_Rflip"]["product"])
        self.assertEqual(res["memory_no_repairable_object"]["relation"], [[0, 0], [1, 1]])
        self.assertTrue(res["memory_object_no_memory"]["product"])

    def test_behavior_and_repair_separations(self):
        with open(os.path.join(HERE, "results.json")) as f:
            res = json.load(f)
        beh = res["behavior_table"]
        self.assertEqual(beh["1111"], beh["1010"])
        self.assertEqual(beh["1111"], beh["1000"])
        self.assertEqual(beh["0000"], beh["0101"])
        rc = res["repair_closure"]
        # Encoding-specific same-codeword repair closure:
        self.assertTrue(rc["rep_1111_Rcopy"])
        self.assertFalse(rc["alt_1010_Rcopy"])
        self.assertTrue(rc["alt_1010_Rcn"])
        self.assertFalse(rc["single_1_Rcopy"])
        self.assertTrue(rc["single_1_Rcn"])
        self.assertTrue(rc["hom_Rcopy"])
        # Logical-bit target {1111,1010}: both A_1 and B_1 repairable under R_copy.
        self.assertTrue(rc["bit1_from_1111_Rcopy"])
        self.assertTrue(rc["bit1_from_1010_Rcopy"])
        self.assertTrue(rc["bit1_from_1111_Rcn"])
        self.assertTrue(rc["bit1_from_1010_Rcn"])
        self.assertIn("encoding_specific", res["repair_target_predicates"])
        self.assertIn("logical_bit", res["repair_target_predicates"])

    def test_deterministic_rerun_hash_seeds(self):
        hashes = []
        for seed in ("1", "2"):
            p = self.run_py("w11e_lab.py", {"PYTHONHASHSEED": seed})
            self.assertEqual(p.returncode, 0, p.stderr + p.stdout)
            with open(os.path.join(HERE, "results.json"), "rb") as f:
                hashes.append(hashlib.sha256(f.read()).hexdigest())
        self.assertEqual(hashes[0], hashes[1])

if __name__ == "__main__":
    unittest.main()
