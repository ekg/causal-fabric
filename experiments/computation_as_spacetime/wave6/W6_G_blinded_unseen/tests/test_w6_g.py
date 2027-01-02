"""Tests for W6-G separate-process blinded unseen-universe lab (dev split only)."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))

import generator  # noqa: E402
import observer  # noqa: E402


def parse_ts(text):
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    return datetime.fromisoformat(text)


class W6GDevProtocolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="w6g_test_"))
        cls.run_dir = cls.tmp / "run_dev"
        proc = subprocess.run(
            [sys.executable, "-I", str(BASE / "run_experiment.py"),
             "--split", "dev", "--outdir", str(cls.run_dir)],
            cwd=str(BASE), capture_output=True, text=True, timeout=150,
        )
        if proc.returncode != 0:
            raise RuntimeError("dev protocol failed: " + proc.stderr[-2000:])
        cls.protocol = json.loads((cls.run_dir / "protocol_log.json").read_text())
        cls.evaluation = json.loads((cls.run_dir / "evaluation" / "evaluation.json").read_text())
        cls.public = json.loads((cls.run_dir / "public" / "public_fabrics.json").read_text())
        cls.truth = json.loads((cls.run_dir / "private" / "truth_private.json").read_text())
        cls.predictions = json.loads((cls.run_dir / "predictions.json").read_text())

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_public_schema_counts_and_no_metadata_leaks(self):
        self.assertEqual(self.public["format"], "w6g_public_bundle_v1")
        self.assertEqual(len(self.public["examples"]), 144)
        self.assertEqual(self.truth["n_examples"], 144)
        classes = {}
        for tr in self.truth["examples"].values():
            classes[tr["class"]] = classes.get(tr["class"], 0) + 1
        self.assertEqual(classes, {"1D": 48, "2D": 48, "none": 48})
        self.assertEqual(generator.contains_forbidden_public_metadata(self.public), [])
        for ex in self.public["examples"]:
            fab = ex["fabric"]
            self.assertEqual(fab["format"], "w6g_causal_fabric_v1")
            ids = sorted(e["id"] for e in fab["events"])
            self.assertEqual(ids, list(range(len(fab["events"]))))
            for e in fab["events"]:
                self.assertEqual(set(e.keys()), {"id", "label", "preds"})
                self.assertNotIn(e["id"], e["preds"])
                self.assertEqual(len(set(e["preds"])), len(e["preds"]))
            # every fabric is a layered 5-regular DAG (matched local counts)
            self.assertEqual(sum(1 for e in fab["events"] if not e["preds"]), len(fab["events"]) // 6)

    def test_generator_deterministic_and_fresh_seed_domain(self):
        salt_a = "0123456789abcdef0123456789abcdef"
        salt_b = "fedcba9876543210fedcba9876543210"
        spec = generator.build_spec("dev", salt_a)
        self.assertEqual(len(spec), 144)
        self.assertEqual({s["family"] for s in spec}, {"geom_1d", "geom_2d", "ctrl_random"})
        self.assertEqual({s["block"] for s in spec}, {"constant", "dynamic"})
        self.assertEqual(len({s["seed"] for s in spec}), 144)
        # no seed from prior L5/R2/R4 ranges; domain-separated 64-bit values
        for s in spec:
            self.assertFalse(90000 <= s["seed"] < 99000)
            self.assertGreater(s["seed"], 100000)
        a_pub, a_truth = generator.generate_all("dev", salt_a)
        b_pub, b_truth = generator.generate_all("dev", salt_a)
        self.assertEqual(a_pub, b_pub)
        self.assertEqual(a_truth, b_truth)
        # a different secret salt changes bundle order/public_ids but not the universe draws
        c_pub, c_truth = generator.generate_all("dev", salt_b)
        self.assertNotEqual([e["public_id"] for e in a_pub["examples"]],
                            [e["public_id"] for e in c_pub["examples"]])
        self.assertEqual({t["seed"] for t in a_truth["examples"].values()},
                         {t["seed"] for t in c_truth["examples"].values()})
        # different split produces different universe draws
        eval_spec_seeds = {s["seed"] for s in generator.build_spec("eval", salt_a)}
        self.assertTrue(eval_spec_seeds.isdisjoint({s["seed"] for s in spec}))

    def test_observer_structure_only_and_boundaries(self):
        preds = {p["public_id"]: p for p in self.predictions["predictions"]}
        for pid, tr in list(self.truth["examples"].items()):
            p = preds[pid]
            if tr["class"] == "1D":
                self.assertEqual(p["predicted_dimension"], "1D")
                self.assertAlmostEqual(p["features"]["m2"], 9.0, places=9)
            elif tr["class"] == "2D":
                self.assertEqual(p["predicted_dimension"], "2D")
                self.assertTrue(any(abs(p["features"]["m2"] - x) < 1e-9 for x in (11, 12, 13)))
            else:
                self.assertEqual(p["predicted_dimension"], "none")
                self.assertGreater(p["features"]["m2"], 13.5)
        # labels are ignored: flipping all labels leaves predictions unchanged
        ex = self.public["examples"][0]
        base = observer.observe_fabric(ex["fabric"])
        flipped = {"format": ex["fabric"]["format"],
                   "events": [{"id": e["id"], "label": 1 - e["label"], "preds": list(e["preds"])}
                              for e in ex["fabric"]["events"]]}
        self.assertEqual(observer.observe_fabric(flipped), base)

    def test_protocol_isolation_commitments_and_ordering(self):
        summary = self.protocol["isolation_assertions"]["summary"]
        for key, value in summary.items():
            self.assertTrue(value, key)
        iso = self.protocol["isolation_assertions"]["observer"]
        self.assertEqual(iso["sandbox_files_before"], ["observer.py", "public_fabrics.json"])
        self.assertEqual(iso["private_dir_mode_during_all_observers"], "0o0")
        self.assertTrue(iso["orchestrator_restricted_probe_blocked"])
        self.assertTrue(iso["observer_process_restricted_probe_blocked"])
        self.assertTrue(iso["sandbox_root_outside_run_eval"])
        self.assertEqual(iso["private_dir_mode_restored"], iso["private_dir_mode_before"])
        self.assertFalse(iso["private_dir_inside_sandbox_any"])
        for label in ("invariance", "label_shuffle"):
            aud = self.protocol["audits"][label]
            self.assertTrue(aud["orchestrator_restricted_probe_blocked"])
            self.assertTrue(aud["observer_process_restricted_probe_blocked"])
        procs = {p["label"]: p for p in self.protocol["processes"]}
        truth_c = json.loads((self.run_dir / "commitment" / "truth_commitment.json").read_text())
        pre_c = json.loads((self.run_dir / "commitment" / "prereveal_commitment.json").read_text())
        reveal = json.loads((self.run_dir / "commitment" / "salt_reveal.json").read_text())
        self.assertLessEqual(parse_ts(truth_c["created_utc"]), parse_ts(procs["observer"]["start_utc"]))
        self.assertLessEqual(parse_ts(procs["observer"]["end_utc"]), parse_ts(pre_c["created_utc"]))
        self.assertLess(parse_ts(pre_c["created_utc"]), parse_ts(procs["evaluator"]["start_utc"]))
        self.assertGreaterEqual(parse_ts(reveal["created_utc"]),
                                parse_ts(procs["audit_observer_invariance"]["end_utc"]))
        self.assertGreaterEqual(parse_ts(reveal["created_utc"]),
                                parse_ts(procs["audit_observer_label_shuffle"]["end_utc"]))
        self.assertTrue(self.evaluation["commitment_verification"]["verified"])
        self.assertEqual(self.protocol["audits"]["invariance"]["predictions_identical"], True)
        self.assertEqual(self.protocol["audits"]["label_shuffle"]["predictions_identical"], True)
        # Salt revealed only after observers; absent from observer argv/env/cwd and public.
        salt_hex = reveal["salt_hex"]
        self.assertEqual(len(bytes.fromhex(salt_hex)), 16)
        self.assertNotIn(salt_hex, json.dumps(self.public))
        self.assertNotIn(salt_hex, (self.run_dir / "commitment" / "truth_commitment.json").read_text())
        for lbl in ("observer", "audit_observer_invariance", "audit_observer_label_shuffle"):
            ctx = json.dumps({k: procs[lbl].get(k) for k in ("command", "cwd", "env_keys")})
            self.assertNotIn(salt_hex, ctx)
        ba = self.protocol["audits"]["blinding_salt_reconstruction"]["result"]
        self.assertEqual(ba["with_revealed_salt"]["truth_records_exact_matches"], 144)
        self.assertEqual(ba["with_revealed_salt"]["public_id_matches"], 144)
        self.assertEqual(ba["without_secret"]["legacy_public_id_formula_matches"], 0)

    def test_repair_addendum_s1_iii_failed_on_both(self):
        rep = self.evaluation["repair_addendum"]["S1_iii_overlap"]
        self.assertEqual(rep["status"], "failed")
        self.assertFalse(rep["median_slope_diff_le_0.15"])
        self.assertFalse(rep["auc_two_sided_overlap_0.25_0.75"])
        self.assertTrue(rep["frozen_one_sided_auc_le_0.75"])
        self.assertEqual(set(rep["failed_on"]),
                         {"median_slope_diff_2d_vs_control_gt_0.15",
                          "auc_two_sided_outside_0.25_0.75"})
        self.assertFalse(self.evaluation["prereg_all_checked_pass"])
        self.assertEqual(self.evaluation["effective_distinct_structures"]["geom_1d_distinct_graphs"], 16)
        self.assertEqual(self.evaluation["effective_distinct_structures"]["geom_2d_distinct_graphs"], 16)

    def test_evaluator_rejects_tampered_predictions(self):
        tampered = json.loads((self.run_dir / "predictions.json").read_text())
        tampered["predictions"][0]["predicted_dimension"] = "none"
        tpath = self.tmp / "tampered_predictions.json"
        tpath.write_text(json.dumps(tampered))
        outp = self.tmp / "tampered_eval.json"
        proc = subprocess.run(
            [sys.executable, "-I", str(BASE / "evaluator.py"),
             "--predictions", str(tpath),
             "--truth", str(self.run_dir / "private" / "truth_private.json"),
             "--commitment", str(self.run_dir / "commitment" / "prereveal_commitment.json"),
             "--truth-commitment", str(self.run_dir / "commitment" / "truth_commitment.json"),
             "--public", str(self.run_dir / "public" / "public_fabrics.json"),
             "--observer-script", str(BASE / "observer.py"),
             "--generator-script", str(BASE / "generator.py"),
             "--prereg-sha256", self.protocol["preregistration"]["sha256"],
             "--out", str(outp)],
            cwd=str(BASE), capture_output=True, text=True, timeout=60,
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("COMMITMENT_VERIFICATION_FAILED", proc.stderr)
        self.assertFalse(outp.exists())

    def test_independent_verifier_passes_on_dev_run(self):
        proc = subprocess.run(
            [sys.executable, "-I", str(BASE / "independent_verify.py"), str(self.run_dir)],
            cwd=str(BASE), capture_output=True, text=True, timeout=120,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr[-2000:])
        ver = json.loads((self.run_dir / "verification.json").read_text())
        self.assertTrue(ver["ok"])
        self.assertTrue(ver["checks"]["metrics_recomputed_match"])
        self.assertTrue(ver["checks"]["generator_deterministic_replay"])
        self.assertTrue(ver["checks"]["phase_ordering_ok"])


if __name__ == "__main__":
    unittest.main()
