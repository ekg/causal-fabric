"""Stdlib unittest checks for the Round 2 C2 blinded observer/evaluator pipeline."""
from __future__ import annotations

import copy
import hashlib
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

import evaluator
import generate_corpus
import leakage_tests
import null_models
import observer
import sensitivity
import world_model as wm


class PipelineTestBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.data = Path(cls.tmp.name) / "data"
        info = generate_corpus.generate_public(cls.data)
        cls.gen_private = info["private_payload"]
        observer.commit(cls.data / "public", cls.data / "observer")
        generate_corpus.write_private(cls.gen_private, cls.data)
        cls.evaluation = evaluator.evaluate(
            cls.data / "public",
            cls.data / "private" / "truth.json",
            cls.data / "observer",
            cls.data / "evaluation.json",
        )
        cls.train = json.loads((cls.data / "public" / "train.json").read_text())
        cls.queries = json.loads((cls.data / "public" / "queries.json").read_text())
        cls.predictions = json.loads((cls.data / "observer" / "predictions.json").read_text())
        cls.commitment = json.loads((cls.data / "observer" / "commitment.json").read_text())

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()


class TestHomogeneity(PipelineTestBase):
    def test_vertex_transitivity_witnesses(self):
        for fabric, n in (
            ("fabric_cycle", 5),
            ("fabric_cycle", 6),
            ("fabric_cycle", 7),
            ("fabric_cycle", 8),
            ("fabric_complete", 5),
            ("fabric_complete", 6),
            ("fabric_complete", 7),
            ("fabric_complete", 8),
            ("fabric_circulant", 7),
            ("fabric_circulant", 8),
        ):
            w = wm.fabric_automorphism_witnesses(fabric, n)
            self.assertTrue(w["regular"], msg=(fabric, n))
            self.assertEqual(w["witness_count"], n)
            self.assertTrue(w["witnesses_all_valid_map_0_to_each_site"], msg=(fabric, n))

    def test_rule_equivariance(self):
        # Full state-action check for one size per fabric and all nine rules.
        for fabric, n in (
            ("fabric_cycle", 5),
            ("fabric_complete", 5),
            ("fabric_circulant", 7),
        ):
            for rule in wm.ALL_RULE_IDS:
                check = wm.equivariance_check(fabric, n, rule)
                self.assertEqual(check["equivariance_failures"], 0, msg=(fabric, n, rule))
                self.assertTrue(check["initial_all0_generator_invariant"])
                self.assertTrue(check["initial_all1_generator_invariant"])

    def test_initial_states_have_no_privileged_site(self):
        for world in self.train["worlds"] + self.queries["worlds"]:
            initial = world["states"][world["initial_index"]]
            self.assertTrue(all(v == initial[0] for v in initial), msg=world["id"])

    def test_public_worlds_have_allowed_keys_only(self):
        for doc in (self.train, self.queries):
            for world in doc["worlds"]:
                self.assertEqual(set(world.keys()), leakage_tests.ALLOWED_WORLD_KEYS)


class TestObserverExactness(PipelineTestBase):
    def test_all_field_checks_exact(self):
        s = self.evaluation["summary"]
        self.assertEqual(s["query_count"], 132)
        self.assertEqual(s["total_field_checks"], 132 * 13)
        self.assertEqual(s["matched_field_checks"], 132 * 13)
        self.assertEqual(s["mismatch_count"], 0)
        self.assertTrue(s["all_fields_exact"])
        self.assertEqual(self.evaluation["truth_recomputation"]["consistency_mismatches"], 0)

    def test_three_scc_algorithms_agree(self):
        truth_rows = {
            r["id"]: r
            for r in json.loads((self.data / "private" / "truth.json").read_text())["provenance"]["truth_records"]
        }
        for world in self.queries["worlds"][:40]:
            bitset = wm.truth_profile_from_table(
                world["site_count"],
                world["states"],
                world["transitions"],
                world["initial_index"],
            )
            kosaraju = evaluator.independent_profile(world)
            tarjan = observer.compute_generic_profile(world)
            for field in (
                "persistent_org",
                "generative",
                "recurrent_activity",
                "organization_class",
                "max_terminal_core_size",
                "max_terminal_union_support",
                "max_terminal_active",
                "organization_signature",
                "terminal_total_states",
            ):
                self.assertEqual(bitset[field], kosaraju[field], msg=(world["id"], field))
                self.assertEqual(tarjan[field], kosaraju[field], msg=(world["id"], field))
                self.assertEqual(truth_rows[world["id"]]["truth"][field], kosaraju[field])

    def test_prediction_contract_has_no_provenance_tokens(self):
        target_names = [
            t["name"]
            for t in json.loads(
                (self.data / "public" / "measurement_schema.json").read_text()
            )["targets"]
        ]
        allowed_classes = {
            "extinct",
            "active_noncore",
            "persistent_static",
            "persistent_generative",
        }
        text = (self.data / "observer" / "predictions.json").read_text().lower()
        for tok in leakage_tests.PRIVATE_IDS:
            self.assertNotIn(tok, text)
        for pred in self.predictions["predictions"]:
            for name in target_names:
                self.assertIn(name, pred)
            self.assertIn(pred["organization_class"], allowed_classes)

    def test_commitment_hash_matches_predictions(self):
        pred_bytes = (self.data / "observer" / "predictions.json").read_bytes()
        self.assertEqual(
            hashlib.sha256(pred_bytes).hexdigest(),
            self.commitment["predictions_sha256"],
        )
        self.assertEqual(self.commitment["prediction_count"], 132)
        self.assertFalse((self.data / "observer" / "predictions.json").exists() is False)

    def test_public_token_scan_clean(self):
        payload = {n: (self.data / "public" / n).read_bytes() for n in leakage_tests.PUBLIC_FILES}
        text = "\n".join(payload[n].decode() for n in payload).lower()
        for tok in leakage_tests.PRIVATE_IDS:
            self.assertNotIn(tok, text)

    def test_descriptors_alone_are_insufficient(self):
        # Evaluator's descriptor collision report must show conflicts.
        dc = self.evaluation["descriptor_collisions"]
        self.assertGreaterEqual(dc["groups_with_conflicting_persistent_org"], 1)
        self.assertGreaterEqual(dc["groups_with_conflicting_organization_class"], 1)
        self.assertLess(
            dc["oracle_descriptor_group_majority_accuracy"]["organization_class"]["correct"],
            132,
        )


class TestCommitmentProtection(PipelineTestBase):
    def test_missing_commitment_blocks_reveal(self):
        with tempfile.TemporaryDirectory() as td:
            sb = Path(td)
            shutil.copytree(self.data / "public", sb / "public")
            shutil.copytree(self.data / "observer", sb / "observer")
            (sb / "observer" / "commitment.json").unlink()
            queries_doc = json.loads((sb / "public" / "queries.json").read_text())
            with self.assertRaises(evaluator.RevealBlockedError):
                evaluator.verify_commitment(sb / "public", sb / "observer", queries_doc)

    def test_post_commit_tamper_detected(self):
        with tempfile.TemporaryDirectory() as td:
            sb = Path(td)
            shutil.copytree(self.data / "public", sb / "public")
            shutil.copytree(self.data / "observer", sb / "observer")
            pred_path = sb / "observer" / "predictions.json"
            doc = json.loads(pred_path.read_text())
            doc["predictions"][0]["generative"] = not doc["predictions"][0]["generative"]
            pred_path.write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n")
            queries_doc = json.loads((sb / "public" / "queries.json").read_text())
            with self.assertRaises(evaluator.CommitmentMismatchError):
                evaluator.verify_commitment(sb / "public", sb / "observer", queries_doc)

    def test_truth_tamper_detected(self):
        with tempfile.TemporaryDirectory() as td:
            sb = Path(td)
            shutil.copytree(self.data / "public", sb / "public")
            shutil.copytree(self.data / "observer", sb / "observer")
            (sb / "private").mkdir()
            truth = json.loads((self.data / "private" / "truth.json").read_text())
            for rec in truth["provenance"]["truth_records"]:
                if rec["split"] == "query":
                    rec["truth"]["persistent_org"] = not rec["truth"]["persistent_org"]
                    break
            truth_path = sb / "private" / "truth.json"
            truth_path.write_text(json.dumps(truth, indent=2, sort_keys=True) + "\n")
            with self.assertRaises(evaluator.TruthConsistencyError):
                evaluator.evaluate(sb / "public", truth_path, sb / "observer", None)


class TestLeakageInvariance(PipelineTestBase):
    def test_sandbox_observer_matches_and_has_no_private(self):
        payload = {n: (self.data / "public" / n).read_bytes() for n in leakage_tests.PUBLIC_FILES}
        pred_doc, commit_doc, inventory = leakage_tests.run_observer_sandbox(
            payload, ROOT / "observer.py"
        )
        sb_sha = hashlib.sha256(
            (json.dumps(pred_doc, indent=2, sort_keys=True) + "\n").encode()
        ).hexdigest()
        self.assertEqual(sb_sha, self.commitment["predictions_sha256"])
        self.assertFalse(
            any("private" in f or "truth" in f for f in inventory["files_present_during_run"])
        )

    def test_id_salt_relabel_and_decoy_metadata_invariance(self):
        # Salt ids, reorder queries, relabel one world, inject decoy fields.
        q = copy.deepcopy(self.queries)
        id_map_back = {}
        for i, w in enumerate(q["worlds"]):
            old = w["id"]
            new = f"opaque_{i:04d}"
            id_map_back[new] = old
            w["id"] = new
        q["worlds"] = list(reversed(q["worlds"]))
        w0 = q["worlds"][0]
        n = w0["site_count"]
        a_count = w0["action_count"]
        perm = list(reversed(range(n)))
        w0.update(
            leakage_tests._relabel_world(
                w0,
                perm,
                list(reversed(range(a_count))),
                "test-state-order",
            )
        )
        w0["id"] = "opaque_0131"
        # Rebuild mapping because relabelled world was originally opaque_0131
        # (first element of reversed list).
        id_map_back["opaque_0131"] = self.queries["worlds"][-1]["id"]
        q["worlds"][0]["fabric"] = "rule_parity_neighbors"
        q["worlds"][0]["truth"] = {"persistent_org": True}
        payload = {
            "train.json": (self.data / "public" / "train.json").read_bytes(),
            "queries.json": (json.dumps(q, indent=2, sort_keys=True) + "\n").encode(),
            "measurement_schema.json": (self.data / "public" / "measurement_schema.json").read_bytes(),
        }
        pred_doc, _, _ = leakage_tests.run_observer_sandbox(payload, ROOT / "observer.py")
        base_map = {p["id"]: p for p in self.predictions["predictions"]}
        other = {p["id"]: p for p in pred_doc["predictions"]}
        mismatches = 0
        for new_id, pred in other.items():
            old_id = id_map_back[new_id]
            for field, val in pred.items():
                if field == "id":
                    continue
                if base_map[old_id].get(field) != val:
                    mismatches += 1
        self.assertEqual(mismatches, 0)


class TestSensitivityAndNulls(PipelineTestBase):
    def test_sensitivity_exact_key_counts(self):
        sens = sensitivity.run_sensitivity(self.data)
        self.assertEqual(sens["query_count"], 132)
        self.assertEqual(
            sens["persistence_variant_flip_counts"]["union_support_any"]["flip_count"], 12
        )
        self.assertEqual(
            sens["persistence_variant_flip_counts"]["core_at_least_half"]["flip_count"], 6
        )
        self.assertEqual(
            sens["persistence_variant_flip_counts"]["multistate_terminal_active"]["flip_count"], 77
        )
        self.assertEqual(sens["horizon_truncation"]["0"]["persistent_org"]["flip_count"], 45)
        self.assertEqual(sens["horizon_truncation"]["1"]["persistent_org"]["flip_count"], 17)
        self.assertEqual(sens["initial_condition_sensitivity"]["pairs"], 66)
        self.assertEqual(
            sens["initial_condition_sensitivity"]["persistent_org_changed"], 21
        )
        self.assertEqual(
            sens["coarse_graining"]["activity_mismatch_vs_recurrent_activity"]["flip_count"], 3
        )

    def test_null_enumeration_small_exact(self):
        rows_full_0 = null_models._enumerate_class("fabric_cycle", 5, "init_all0", True)
        rows_full_1 = null_models._enumerate_class("fabric_cycle", 5, "init_all1", True)
        rows_neigh_0 = null_models._enumerate_class("fabric_cycle", 5, "init_all0", False)
        self.assertEqual(len(rows_full_0), 64)  # 2^(2*(d+1)), d=2
        self.assertEqual(len(rows_full_1), 64)
        self.assertEqual(len(rows_neigh_0), 8)  # 2^(d+1)
        agg_full = null_models._aggregate(rows_full_0 + rows_full_1)
        agg_neigh = null_models._aggregate(
            rows_neigh_0
            + null_models._enumerate_class("fabric_cycle", 5, "init_all1", False)
        )
        self.assertEqual(agg_full["worlds"], 128)
        self.assertEqual(agg_full["persistent_org_rate"]["reduced"], "29/64")
        self.assertEqual(agg_full["generative_rate"]["reduced"], "1/8")
        self.assertEqual(agg_neigh["worlds"], 16)
        self.assertEqual(agg_neigh["persistent_org_rate"]["reduced"], "5/8")
        self.assertEqual(agg_neigh["generative_rate"]["reduced"], "1/4")


if __name__ == "__main__":
    unittest.main()
