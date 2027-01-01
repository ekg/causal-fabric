"""Tests for Round 3 C7 observer sensitivity."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parent.parent
if str(WORKSPACE) not in sys.path:
    sys.path.insert(0, str(WORKSPACE))

import c7_eval as E  # noqa: E402
import c7_observers as O  # noqa: E402

SOURCE_DIR = WORKSPACE.parents[2] / "round2" / "c_autonomous_discovery" / "c2_blinded_observer_evaluator" / "data"


class TestC7ObserverSensitivity(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.source = E.load_source(SOURCE_DIR)
        cls.query_worlds = cls.source["query_worlds"]
        cls.bundle = O.pure_observer_bundle(cls.query_worlds)
        cls.scoring = E.score_bundle(cls.bundle, cls.source["query_truth"])

    def test_primary_matches_committed_c2_truth(self) -> None:
        self.assertTrue(self.scoring["primary"]["all_fields_exact"])
        self.assertEqual(
            self.scoring["primary"]["total_field_checks"],
            len(self.query_worlds) * len(O.PRIMARY_FIELDS),
        )
        self.assertEqual(self.scoring["primary"]["mismatch_count"], 0)

    def test_exact_procedure_invariance(self) -> None:
        self.assertTrue(self.scoring["procedures"]["all_procedures_equal_primary"])
        for rec in self.bundle["worlds"]:
            for p in O.EXACT_PROCEDURES:
                for f in O.PRIMARY_FIELDS:
                    self.assertEqual(rec["procedures"][p][f], rec["primary"][f])

    def test_overlapping_definition_variants_match_c2(self) -> None:
        c2 = json.loads((SOURCE_DIR / "sensitivity_report.json").read_text())
        mapping = {
            "persistent_core_any": ("persistence_variant_flip_counts", "core_any"),
            "persistent_core_at_least_2": ("persistence_variant_flip_counts", "core_at_least_2"),
            "persistent_core_at_least_half": ("persistence_variant_flip_counts", "core_at_least_half"),
            "persistent_union_support_any": ("persistence_variant_flip_counts", "union_support_any"),
            "persistent_recurrent_activity_any": ("persistence_variant_flip_counts", "recurrent_activity_any"),
            "persistent_singleton_terminal_active": ("persistence_variant_flip_counts", "singleton_terminal_active"),
            "persistent_multistate_terminal_active": ("persistence_variant_flip_counts", "multistate_terminal_active"),
            "persistent_core_singleton_terminal": ("persistence_variant_flip_counts", "core_singleton_terminal"),
            "persistent_core_multistate_terminal": ("persistence_variant_flip_counts", "core_multistate_terminal"),
            "generative_primary": ("generativity_variant_flip_counts", "core_plus_extension_gt_initial"),
            "generative_union_plus_extension_gt_initial": ("generativity_variant_flip_counts", "union_plus_extension_gt_initial"),
            "generative_activity_gt_initial": ("generativity_variant_flip_counts", "activity_gt_initial"),
            "generative_core_gt_initial": ("generativity_variant_flip_counts", "core_gt_initial"),
            "generative_core_plus_extension_ge_initial_2": ("generativity_variant_flip_counts", "core_plus_extension_ge_initial_2"),
            "generative_activity_ge_initial_2": ("generativity_variant_flip_counts", "activity_ge_initial_2"),
            "generative_union_plus_extension_ge_initial_2": ("generativity_variant_flip_counts", "union_plus_extension_ge_initial_2"),
        }
        for ours, (bucket, theirs) in mapping.items():
            self.assertEqual(
                self.scoring["definition_variants"][ours]["flip_count"],
                c2[bucket][theirs]["flip_count"],
                msg=f"flip mismatch for {ours}",
            )

    def test_full_controls_exact(self) -> None:
        full_site = self.scoring["site_prefix"]["full_site_count_control"]
        self.assertEqual(full_site["exact_field_matches"], full_site["exact_field_checks"])
        self.assertEqual(full_site["worlds_exact"], len(self.query_worlds))
        max_depth_mismatch = 0
        for rec in self.bundle["worlds"]:
            max_h = str(max(int(k) for k in rec["horizons"].keys()))
            for f in O.PRIMARY_FIELDS:
                if rec["horizons"][max_h][f] != rec["primary"][f]:
                    max_depth_mismatch += 1
        self.assertEqual(max_depth_mismatch, 0)

    def test_impoverished_observers_degrade_or_drop_features(self) -> None:
        n = len(self.query_worlds)
        # action labeling is irrelevant to terminal classes
        self.assertEqual(self.scoring["action_union"]["organization_class_accuracy"], n)
        self.assertEqual(self.scoring["action_union"]["persistent_accuracy"], n)
        # restricting action access or observation horizon degrades classification
        self.assertLess(self.scoring["action_prefix"]["1"]["organization_class_accuracy"], n)
        self.assertLess(self.scoring["horizons"]["0"]["organization_class_accuracy"], n)
        self.assertLess(self.scoring["horizons"]["1"]["organization_class_accuracy"], n)
        # graph-only and initial-oblivious observers preserve exactly the structural fields
        self.assertTrue(self.scoring["graph_only"]["all_exact"])
        self.assertTrue(self.scoring["initial_oblivious"]["structural_all_exact"])
        self.assertLess(self.scoring["initial_oblivious"]["generative_accuracy"], n)

    def test_richer_surface_features_nearly_but_not_exactly_determine_targets(self) -> None:
        baselines = E.impoverished_baselines(
            self.source["train_worlds"],
            self.source["train_truth"],
            self.query_worlds,
            self.source["query_truth"],
        )
        b = baselines["targets"]
        # five C2 descriptors: weak
        self.assertLess(b["persistent_org"]["knn1_descriptor5_correct"], 132)
        # 18 public surface features: nearly sufficient, still not exact
        self.assertGreater(b["persistent_org"]["knn1_18surface_correct"], 120)
        self.assertLess(b["persistent_org"]["knn1_18surface_correct"], 132)
        self.assertEqual(b["generative"]["knn1_18surface_correct"], 132)
        self.assertLess(b["organization_class"]["knn1_18surface_correct"], 132)
        # public descriptor groups conflict and ceilings are below exact
        dg = baselines["descriptor_groups"]
        self.assertGreater(dg["conflicting_groups"]["persistent_org"], 0)
        self.assertLess(dg["oracle_group_majority_ceiling_correct"]["persistent_org"], 132)

    def test_decoy_metadata_and_order_are_ignored(self) -> None:
        subset = self.query_worlds[:4]
        base = O.pure_observer_bundle(subset)
        truth = self.source["truth_by_id"]
        decoy = E._decoy_worlds(subset, truth, "static")
        bundle = O.pure_observer_bundle(decoy)
        self.assertEqual(E.canonical_bytes(base), E.canonical_bytes(bundle))
        # id rename and order reversal
        renamed = []
        for i, w in enumerate(reversed(subset)):
            x = json.loads(json.dumps(w))
            x["id"] = f"q_{i}"
            renamed.append(x)
        bundle2 = O.pure_observer_bundle(renamed)
        self.assertEqual(
            O.hash_predictions({"world_count": len(renamed), "worlds": [
                {k: v for k, v in rec.items() if k != "id"} for rec in bundle2["worlds"]
            ]}),
            O.hash_predictions({"world_count": len(subset), "worlds": [
                {k: v for k, v in rec.items() if k != "id"} for rec in reversed(base["worlds"])
            ]}),
        )

    def test_relabel_invariance_subset(self) -> None:
        subset = self.query_worlds[:5]
        for w in subset:
            base = O.observe_primary(w)
            tw_state = E._state_permutation_world(w, seed=12345)
            tw_action = E._action_permutation_world(w, seed=12345)
            tw_site = E._site_permutation_world(w, seed=12345)
            for tw in (tw_state, tw_action, tw_site):
                other = O.observe_primary(tw)
                for f in O.PRIMARY_FIELDS:
                    self.assertEqual(other[f], base[f], msg=f"{w['id']} {f}")

    def test_public_only_sandbox_subset(self) -> None:
        subset = self.query_worlds[:3]
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            (td_path / "queries.json").write_text(json.dumps({"world_count": len(subset), "worlds": subset}))
            # use the real sandbox helper only on a small temp copy of workspace files
            import shutil
            shutil.copy2(WORKSPACE / "c7_observers.py", td_path / "c7_observers.py")
            shutil.copy2(WORKSPACE / "observer_cli.py", td_path / "observer_cli.py")
            import subprocess
            proc = subprocess.run(
                [sys.executable, "-I", "observer_cli.py", "--queries", "queries.json", "--out", "predictions.json"],
                cwd=str(td_path), capture_output=True, text=True,
                env={"PATH": str(Path(sys.executable).parent), "HOME": td, "TMPDIR": td,
                     "PYTHONDONTWRITEBYTECODE": "1", "PYTHONHASHSEED": "0"},
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            out = json.loads((td_path / "predictions.json").read_text())
            self.assertEqual(out["bundle_sha256"], O.hash_predictions(O.pure_observer_bundle(subset)))

    def test_static_source_audit_clean(self) -> None:
        audit = E.static_source_audit(WORKSPACE)
        for name, rec in audit.items():
            self.assertEqual(rec["disallowed_imports"], [], msg=name)
            self.assertEqual(rec["forbidden_non_docstring_literal_hits"], [], msg=name)
        self.assertEqual(audit["c7_observers.py"]["file_io_call_names"], [])


if __name__ == "__main__":
    unittest.main()
