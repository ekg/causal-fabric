"""Tests for W7-H separate-process blinded lab (fast; official artifacts checked read-only)."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
import generator  # noqa: E402
import observer  # noqa: E402
import evaluator  # noqa: E402


class W7HTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.calibration = json.loads((BASE / "frozen_calibration.json").read_text())
        cls.run_eval = BASE / "run_eval"
        cls.evaluation = json.loads((cls.run_eval / "evaluation" / "evaluation.json").read_text())
        cls.protocol = json.loads((cls.run_eval / "protocol_log.json").read_text())
        cls.verification = json.loads((cls.run_eval / "verification.json").read_text())
        cls.public = json.loads((cls.run_eval / "public" / "public_fabrics.json").read_text())
        cls.truth = json.loads((cls.run_eval / "private" / "truth_private.json").read_text())

    def test_eval_spec_counts_disjoint_seeds_and_salt_blinding(self):
        spec = generator.build_canonical_spec("eval")
        self.assertEqual(len(spec), 96)
        self.assertEqual(len({x["pair_id"] for x in spec}), 48)
        counts = {}
        for x in spec:
            counts[x["class"]] = counts.get(x["class"], 0) + 1
        self.assertEqual(counts, {"G2": 24, "G3": 24, "N2": 24, "N3": 24})
        eval_seeds = {x["seed"] for x in spec}
        dev_seeds = {x["seed"] for x in generator.build_canonical_spec("dev")}
        self.assertTrue(eval_seeds.isdisjoint(dev_seeds))
        self.assertEqual(len({x["null_seed"] for x in spec if x["kind"] == "null"}),
                         len({x["null_seed"] for x in spec}))
        pub_a, truth_a = generator.generate_all("eval", "0123456789abcdef0123456789abcdef")
        pub_b, truth_b = generator.generate_all("eval", "fedcba9876543210fedcba9876543210")
        self.assertNotEqual([e["public_id"] for e in pub_a["examples"]],
                            [e["public_id"] for e in pub_b["examples"]])
        self.assertEqual({t["seed"] for t in truth_a["examples"].values()},
                         {t["seed"] for t in truth_b["examples"].values()})
        self.assertNotEqual(public_meta_hash(pub_a), public_meta_hash(pub_b))

    def test_single_pair_degree_match_noniso_and_observer_consistency(self):
        spec = [x for x in generator.build_canonical_spec("eval")
                if x["pair_id"] == "G2|N48|seed00"]
        salt = "00112233445566778899aabbccddeeff"
        pub_by_kind = {}
        truth_by_kind = {}
        for i, item in enumerate(spec):
            pub, tr = generator.generate_example(item, "eval", i, salt)
            pub_by_kind[tr["kind"]] = pub
            truth_by_kind[tr["kind"]] = tr
        s_tr = truth_by_kind["source"]
        n_tr = truth_by_kind["null"]
        for k in ("n_events", "n_edges", "in_degree_hist", "out_degree_hist",
                  "total_degree_hist", "max_in_degree", "max_out_degree",
                  "n_sources", "n_sinks"):
            self.assertEqual(s_tr[k], n_tr[k], k)
        self.assertTrue(n_tr["non_isomorphic_certificate"])
        self.assertGreater(n_tr["edge_symdiff_fraction"], 0.0)
        for kind, pub in pub_by_kind.items():
            feats = observer.compute_features(pub["fabric"])
            pm, pmm, ps = evaluator.recompute_decisions(feats, self.calibration)
            obs = observer.observe_fabric(pub["fabric"], self.calibration)
            self.assertEqual(obs["predictions"]["pred_metric"], pm)
            self.assertEqual(obs["predictions"]["pred_mm"], pmm)
            self.assertEqual(obs["predictions"]["pred_struct"], ps)

    def test_myrheim_meyer_inverse_and_observer_invariance(self):
        r2 = observer._myrheim_meyer_r(2.0)
        r3 = observer._myrheim_meyer_r(3.0)
        self.assertAlmostEqual(r2, 0.5, places=12)
        self.assertAlmostEqual(r3, 0.22857142857142856, places=10)
        self.assertAlmostEqual(observer.myrheim_meyer_dimension(r2), 2.0, places=8)
        self.assertAlmostEqual(observer.myrheim_meyer_dimension(r3), 3.0, places=8)
        item = [x for x in generator.build_canonical_spec("eval")
                if x["pair_id"] == "G3|N64|seed00" and x["kind"] == "source"][0]
        pub, _ = generator.generate_example(item, "eval", 0, "00112233445566778899aabbccddeeff")
        base = observer.compute_features(pub["fabric"])
        # event-id / event-order / preds-order permutation
        import random
        rng = random.Random(7)
        ev = pub["fabric"]["events"]
        n = len(ev)
        perm = list(range(n))
        rng.shuffle(perm)
        ne = []
        for e in ev:
            ps = [perm[p] for p in e["preds"]]
            rng.shuffle(ps)
            ne.append({"id": perm[e["id"]], "preds": ps})
        rng.shuffle(ne)
        fab2 = {"format": pub["fabric"]["format"], "events": ne}
        self.assertEqual(observer.compute_features(fab2), base)

    def test_official_protocol_and_blinding(self):
        self.assertTrue(self.verification["ok"])
        self.assertEqual(self.verification["failures"], [])
        self.assertEqual(self.verification["metric_mismatches"], [])
        self.assertEqual(len(self.public["examples"]), 96)
        self.assertEqual(len(self.truth["examples"]), 96)
        summary = self.protocol["isolation_assertions"]["summary"]
        for k, v in summary.items():
            self.assertTrue(v, k)
        iso = self.protocol["isolation_assertions"]["observer"]
        self.assertEqual(iso["sandbox_files_before"],
                         ["frozen_calibration.json", "observer.py", "public_fabrics.json"])
        self.assertEqual(iso["private_dir_mode_during_all_observers"], "0o0")
        self.assertTrue(iso["sandbox_root_outside_run_eval"])
        self.assertTrue(iso["orchestrator_restricted_probe_blocked"])
        self.assertTrue(iso["observer_process_restricted_probe_blocked"])
        aud = self.protocol["audits"]
        self.assertTrue(aud["permutation"]["predictions_identical"])
        self.assertTrue(aud["public_id_relabel"]["predictions_identical"])
        self.assertEqual(aud["blinding_salt_reconstruction"]["result"]["with_revealed_salt"]
                         ["truth_records_exact_matches"], 96)
        self.assertEqual(aud["blinding_salt_reconstruction"]["result"]["without_secret"]
                         ["legacy_public_id_formula_matches"], 0)
        self.assertNotIn(self.protocol["secret_reveal"]["payload"]["salt_hex"],
                         json.dumps(self.public))

    def test_official_results_honest_misses_and_effective_sample(self):
        e = self.evaluation
        self.assertEqual(e["n_examples"], 96)
        self.assertEqual(e["n_pairs"], 48)
        self.assertEqual(e["class_counts"], {"G2": 24, "G3": 24, "N2": 24, "N3": 24})
        eff = e["effective_sample_size"]
        self.assertEqual(eff["n_source_null_pairs"], 48)
        self.assertEqual(eff["n_independent_source_seeds"], 48)
        self.assertEqual(eff["copies_per_structure"], 1)
        self.assertEqual(e["matched_feature_matching"]["groups_with_identical_matched_features"], 48)
        self.assertEqual(e["matched_feature_matching"]["non_isomorphic_certificate_pairs"], 48)
        self.assertAlmostEqual(e["metadata_baseline"]["balanced_accuracy"], 0.5, places=9)
        # exact expected honest misses: the three band geometric-accuracy thresholds
        h = e["hypothesis_checks"]
        self.assertFalse(h["H1_myrheim_meyer_geometry"]["geometric_2class_accuracy_ge_0.95"])
        self.assertFalse(h["H2_naive_metric"]["metric_geometric_accuracy_ge_0.85"])
        self.assertFalse(h["H4_mm_band_rejection_fails"]["mm_geometric_accuracy_ge_0.95"])
        self.assertFalse(e["prereg_all_checked_pass"])
        # all other primary checks true
        for hname, checks in h.items():
            for cname, val in checks.items():
                if (hname, cname) in {
                    ("H1_myrheim_meyer_geometry", "geometric_2class_accuracy_ge_0.95"),
                    ("H2_naive_metric", "metric_geometric_accuracy_ge_0.85"),
                    ("H4_mm_band_rejection_fails", "mm_geometric_accuracy_ge_0.95"),
                }:
                    continue
                self.assertTrue(val, f"{hname}.{cname}")
        for k, v in e["diagnostics_checks"].items():
            self.assertTrue(v, k)
        self.assertGreater(e["O_struct"]["balanced_accuracy"], 0.60)
        # blind to d_mm and ball_exp under matched rewiring
        for c in ("G2", "G3"):
            for feat in ("d_mm", "ball_exp"):
                auc = e["paired_diagnostics"]["by_source_class"][c][feat]["auc_source_vs_null"]
                self.assertTrue(0.25 <= auc <= 0.75, (c, feat, auc))

    def test_evaluator_rejects_tampered_predictions(self):
        import tempfile
        tied = json.loads((self.run_eval / "predictions.json").read_text())
        tied["predictions"][0]["pred_struct"] = "N2"
        with tempfile.TemporaryDirectory() as td:
            tpath = Path(td) / "tampered_predictions.json"
            tpath.write_text(json.dumps(tied))
            outp = Path(td) / "out.json"
            proc = subprocess.run(
                [sys.executable, "-I", str(BASE / "evaluator.py"),
                 "--predictions", str(tpath),
                 "--truth", str(self.run_eval / "private" / "truth_private.json"),
                 "--commitment", str(self.run_eval / "commitment" / "prereveal_commitment.json"),
                 "--truth-commitment", str(self.run_eval / "commitment" / "truth_commitment.json"),
                 "--public", str(self.run_eval / "public" / "public_fabrics.json"),
                 "--observer-script", str(BASE / "observer.py"),
                 "--generator-script", str(BASE / "generator.py"),
                 "--calibration", str(BASE / "frozen_calibration.json"),
                 "--prereg", str(BASE / "PREREGISTRATION.md"),
                 "--out", str(outp)],
                cwd=str(BASE), capture_output=True, text=True, timeout=60,
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("COMMITMENT_VERIFICATION_FAILED", proc.stderr)
            self.assertFalse(outp.exists())


def public_meta_hash(bundle):
    import hashlib
    meta = [(e["public_id"], len(e["fabric"]["events"])) for e in bundle["examples"]]
    return hashlib.sha256(json.dumps(meta, sort_keys=True).encode()).hexdigest()


if __name__ == "__main__":
    unittest.main()
