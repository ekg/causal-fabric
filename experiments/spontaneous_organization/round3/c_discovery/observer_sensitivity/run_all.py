"""Orchestrate Round 3 C7 observer-sensitivity audit.

Phase order:
1. Read only public C2 input files; hash them.
2. Run public-only observers; write predictions and SHA-256 commitment.
3. Run isolated public-only sandbox reproduction before any private file read.
4. Read committed private truth and score committed public-only predictions.
5. Run post-reveal sensitivity, baseline and leakage probes.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import sys
import tempfile
import time
from pathlib import Path

import c7_eval as E
import c7_observers as O


def default_source_dir(workspace: Path) -> Path:
    return workspace.parents[2] / "round2" / "c_autonomous_discovery" / "c2_blinded_observer_evaluator" / "data"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-dir", default=None)
    parser.add_argument("--out-dir", default=None)
    args = parser.parse_args()
    workspace = Path(__file__).resolve().parent
    source_dir = Path(args.source_dir).resolve() if args.source_dir else default_source_dir(workspace)
    out_dir = Path(args.out_dir).resolve() if args.out_dir else workspace / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    phase_events = []
    t_start = time.time()

    # Phase 1: public inputs only
    public_dir = source_dir / "public"
    raw_public = {
        name: (public_dir / name).read_bytes()
        for name in ("train.json", "queries.json", "measurement_schema.json")
    }
    public_hashes = {name: E.sha256_bytes(data) for name, data in raw_public.items()}
    train_doc = json.loads(raw_public["train.json"])
    queries_doc = json.loads(raw_public["queries.json"])
    schema_doc = json.loads(raw_public["measurement_schema.json"])
    phase_events.append(
        {
            "event": "public_inputs_hashed",
            "utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            "public_sha256": public_hashes,
            "private_truth_read": False,
        }
    )

    # Phase 2: public-only observer bundle and commitment
    query_worlds = queries_doc["worlds"]
    train_worlds = train_doc["worlds"]
    t0 = time.time()
    bundle = O.pure_observer_bundle(query_worlds)
    bundle_sha = O.hash_predictions(bundle)
    commitment = {
        "protocol": "round3-c7-observer-sensitivity-v1",
        "created_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "public_input_sha256": public_hashes,
        "observer_source_sha256": {
            "c7_observers.py": E.sha256_file(workspace / "c7_observers.py"),
            "observer_cli.py": E.sha256_file(workspace / "observer_cli.py"),
        },
        "bundle_sha256": bundle_sha,
        "world_count": bundle["world_count"],
    }
    (out_dir / "commitment.json").write_text(json.dumps(commitment, indent=2, sort_keys=True) + "\n")
    (out_dir / "pure_predictions.json").write_text(json.dumps(bundle, indent=2, sort_keys=True) + "\n")
    phase_events.append(
        {
            "event": "observer_commitment_written",
            "utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            "bundle_sha256": bundle_sha,
            "private_truth_read": False,
            "elapsed_seconds": round(time.time() - t0, 3),
        }
    )

    # Phase 3: isolated sandbox reproduction before truth is read
    t0 = time.time()
    sandbox = E.run_observer_sandbox(source_dir / "public" / "queries.json", workspace)
    sandbox_hash = sandbox.pop("predictions_doc")["bundle_sha256"]
    sandbox["bundle_sha256_matches_commitment"] = sandbox_hash == bundle_sha
    # Static decoy metadata sandbox run (no truth required)
    decoy_static_doc = json.loads(json.dumps(queries_doc))
    decoy_static_doc["truth"] = "DECOY_TOP_LEVEL"
    decoy_static_doc["rule_family"] = "DECOY_TOP_LEVEL"
    decoy_static_doc["description"] = "DECOY: rewritten public description"
    for w in decoy_static_doc["worlds"]:
        w.update(
            {
                "rule_family": "DECOY_RULE", "fabric": "DECOY_FABRIC",
                "fabric_class": "DECOY_CLASS", "initial_kind": "DECOY_INIT",
                "split": "DECOY_SPLIT", "truth": {"persistent_org": "DECOY"},
                "persistent_org": "DECOY", "generative": "DECOY",
                "organization_class": "DECOY", "label": "DECOY",
                "notes": "DECOY", "private": "DECOY",
            }
        )
    sandbox_decoy = E.run_observer_sandbox(
        source_dir / "public" / "queries.json", workspace, decoy_query_doc=decoy_static_doc
    )
    sandbox_decoy_hash = sandbox_decoy.pop("predictions_doc")["bundle_sha256"]
    sandbox_decoy["bundle_sha256_matches_commitment"] = sandbox_decoy_hash == bundle_sha
    phase_events.append(
        {
            "event": "sandbox_reproduction_before_truth",
            "utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            "bundle_sha256_matches": sandbox["bundle_sha256_matches_commitment"],
            "decoy_bundle_sha256_matches": sandbox_decoy["bundle_sha256_matches_commitment"],
            "elapsed_seconds": round(time.time() - t0, 3),
        }
    )

    # Phase 4: reveal private truth and score committed predictions
    private_truth_path = source_dir / "private" / "truth.json"
    truth_bytes = private_truth_path.read_bytes()
    truth_doc = json.loads(truth_bytes)
    truth_records = truth_doc["provenance"]["truth_records"]
    truth_by_id = {r["id"]: r for r in truth_records}
    phase_events.append(
        {
            "event": "private_truth_revealed",
            "utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            "private_truth_sha256": E.sha256_bytes(truth_bytes),
        }
    )
    t0 = time.time()
    scoring = E.score_bundle(bundle, truth_by_id)
    scoring["elapsed_seconds"] = round(time.time() - t0, 3)

    # Phase 5: post-reveal baselines and leakage probes
    t0 = time.time()
    baselines = E.impoverished_baselines(
        train_worlds,
        {r["id"]: r for r in truth_records if r["split"] == "train"},
        query_worlds,
        {r["id"]: r for r in truth_records if r["split"] == "query"},
    )
    baselines["elapsed_seconds"] = round(time.time() - t0, 3)

    t0 = time.time()
    token = E.token_scan(
        {"train_doc": train_doc, "queries_doc": queries_doc},
        {name: raw_public[name] for name in raw_public},
    )
    token["elapsed_seconds"] = round(time.time() - t0, 3)

    t0 = time.time()
    decoy = E.decoy_invariance_probe(query_worlds, truth_by_id, bundle)
    decoy["elapsed_seconds"] = round(time.time() - t0, 3)

    t0 = time.time()
    id_order = E.id_order_salt_probe(query_worlds, bundle)
    id_order["elapsed_seconds"] = round(time.time() - t0, 3)

    t0 = time.time()
    relabel = E.relabel_invariance_probe(query_worlds, bundle)
    relabel["elapsed_seconds"] = round(time.time() - t0, 3)

    t0 = time.time()
    duplicates = E.duplicate_transfer_probe(train_worlds + query_worlds, truth_by_id)
    duplicates["elapsed_seconds"] = round(time.time() - t0, 3)

    t0 = time.time()
    audit = E.static_source_audit(workspace)
    audit["elapsed_seconds"] = round(time.time() - t0, 3)

    # Headline summary and pass criteria
    primary_ok = scoring["primary"]["all_fields_exact"]
    procedures_ok = scoring["procedures"]["all_procedures_equal_primary"]
    full_horizon_ok = True
    # check per-world max-depth horizon equals primary
    horizon_full_mismatch = 0
    for rec in bundle["worlds"]:
        max_h = str(max(int(k) for k in rec["horizons"].keys()))
        hp = rec["horizons"][max_h]
        for f in O.PRIMARY_FIELDS:
            if hp.get(f) != rec["primary"].get(f):
                horizon_full_mismatch += 1
    full_horizon_ok = horizon_full_mismatch == 0
    action_union_ok = bool(scoring["action_union"]["all_fields_exact"])
    # site full control
    full_site_ok = scoring["site_prefix"]["full_site_count_control"]["exact_field_matches"] == scoring["site_prefix"]["full_site_count_control"]["exact_field_checks"]
    graph_only_ok = scoring["graph_only"]["all_exact"]
    initial_struct_ok = scoring["initial_oblivious"]["structural_all_exact"]
    decoy_ok = all(v.get("ignored") for v in decoy.values() if isinstance(v, dict) and "ignored" in v)
    id_order_ok = id_order.get("order_and_id_blind", False)
    relabel_ok = all(v.get("all_fields_exact") for v in relabel.values() if isinstance(v, dict) and "all_fields_exact" in v)
    sandbox_ok = sandbox["bundle_sha256_matches_commitment"] and sandbox_decoy["bundle_sha256_matches_commitment"]
    token_ok = token["total_provenance_token_hits"] == 0 and token["world_key_violation_count"] == 0
    static_ok = all(
        not v["disallowed_imports"] and not v["forbidden_non_docstring_literal_hits"]
        for v in audit.values()
        if isinstance(v, dict) and "disallowed_imports" in v
    )
    validation_pass = all(
        [
            primary_ok,
            procedures_ok,
            full_horizon_ok,
            action_union_ok,
            full_site_ok,
            graph_only_ok,
            initial_struct_ok,
            decoy_ok,
            id_order_ok,
            relabel_ok,
            sandbox_ok,
            token_ok,
            static_ok,
        ]
    )
    summary = {
        "protocol": "round3-c7-observer-sensitivity-v1",
        "source_data_dir": str(source_dir),
        "source_public_sha256": public_hashes,
        "source_private_truth_sha256": E.sha256_bytes(truth_bytes),
        "bundle_sha256": bundle_sha,
        "pass_criteria": {
            "primary_all_fields_exact": primary_ok,
            "all_procedures_equal_primary": procedures_ok,
            "max_depth_horizon_equals_primary": full_horizon_ok,
            "action_union_equals_primary": action_union_ok,
            "full_site_projection_equals_primary": full_site_ok,
            "graph_only_structural_fields_exact": graph_only_ok,
            "initial_oblivious_structural_fields_exact": initial_struct_ok,
            "decoys_ignored": decoy_ok,
            "id_and_order_blind": id_order_ok,
            "relabel_blind": relabel_ok,
            "sandbox_reproduction_matches_commitment": sandbox_ok,
            "public_token_scan_clean": token_ok,
            "static_source_audit_clean": static_ok,
        },
        "validation_pass": validation_pass,
        "horizon_full_mismatch_fields": horizon_full_mismatch,
    }
    validation = {
        "summary": summary,
        "commitment": commitment,
        "phase_log": phase_events,
        "sandbox": {"static": sandbox, "decoy_static": sandbox_decoy},
        "scoring": scoring,
        "impoverished_baselines": baselines,
        "token_scan": token,
        "decoy_invariance": decoy,
        "id_order_salt": id_order,
        "relabel_invariance": relabel,
        "duplicate_transfer": duplicates,
        "source_audit": audit,
        "total_elapsed_seconds": round(time.time() - t_start, 3),
    }
    (out_dir / "validation.json").write_text(json.dumps(validation, indent=2, sort_keys=True) + "\n")
    # keep a small headline file for quick reading
    headline = {
        "validation_pass": validation_pass,
        "primary_exact": primary_ok,
        "primary_field_matches": scoring["primary"]["total_field_matches"],
        "primary_field_checks": scoring["primary"]["total_field_checks"],
        "procedures_equal": procedures_ok,
        "bundle_sha256": bundle_sha,
        "headlines": {
            "persistent_flips_definitions": {
                k: scoring["definition_variants"][k]["flip_count"]
                for k in (
                    "persistent_core_at_least_half",
                    "persistent_union_support_any",
                    "persistent_multistate_terminal_active",
                    "persistent_intersection_all_terminal_core",
                    "persistent_reachable_cycle_active_any",
                )
            },
            "horizon_accuracy": {
                h: {
                    "persistent": v["persistent_accuracy"],
                    "generative": v["generative_accuracy"],
                    "class": v["organization_class_accuracy"],
                }
                for h, v in scoring["horizons"].items()
            },
            "action_union_accuracy": {
                "persistent": scoring["action_union"]["persistent_accuracy"],
                "generative": scoring["action_union"]["generative_accuracy"],
                "class": scoring["action_union"]["organization_class_accuracy"],
            },
            "action_prefix_accuracy": {
                k: {
                    "persistent": v["persistent_accuracy"],
                    "generative": v["generative_accuracy"],
                    "class": v["organization_class_accuracy"],
                }
                for k, v in scoring["action_prefix"].items()
            },
            "site_prefix_accuracy": {
                k: {
                    "persistent": v["persistent_accuracy"],
                    "generative": v["generative_accuracy"],
                    "class": v["organization_class_accuracy"],
                    "strongly_lumpable_worlds": v["strongly_lumpable_worlds"],
                }
                for k, v in scoring["site_prefix"].items()
                if k in ("1", "2", "4")
            },
            "site_prefix_full_control": scoring["site_prefix"]["full_site_count_control"],
            "weight_projection": {
                "recurrent_activity_accuracy": scoring["weight"]["recurrent_activity_accuracy"],
                "persistent_has_positive_accuracy": scoring["weight"]["persistent_has_positive_accuracy"],
                "persistent_core_all_positive_accuracy": scoring["weight"]["persistent_core_all_positive_accuracy"],
                "generative_accuracy": scoring["weight"]["generative_accuracy"],
            },
            "initial_oblivious_accuracy": {
                "persistent": scoring["initial_oblivious"]["persistent_accuracy"],
                "generative": scoring["initial_oblivious"]["generative_accuracy"],
                "class": scoring["initial_oblivious"]["organization_class_accuracy"],
            },
            "baselines": {
                t: {
                    "descriptor5_knn1_persistent_correct": baselines["targets"][t]["knn1_descriptor5_correct"],
                    "surface18_knn1_correct": baselines["targets"][t]["knn1_18surface_correct"],
                    "surface18_knn1_tie_majority_correct": baselines["targets"][t]["knn1_18surface_tie_majority_correct"],
                    "surface_tree_depth2_correct": baselines["targets"][t]["surface_tree_depth2_correct"],
                    "descriptor_majority_lookup_correct": baselines["targets"][t]["descriptor_majority_lookup_correct"],
                    "train_majority_correct": baselines["targets"][t]["train_majority_correct"],
                }
                for t, _ in baselines["targets"].items()
            },
            "descriptor_groups": baselines["descriptor_groups"],
            "duplicates": duplicates,
            "decoy_invariance": {k: v.get("ignored") for k, v in decoy.items() if isinstance(v, dict)},
            "id_order_blind": id_order_ok,
            "relabel_blind": relabel_ok,
        },
    }
    (out_dir / "headlines.json").write_text(json.dumps(headline, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"validation_pass": validation_pass, "bundle_sha256": bundle_sha, "out_dir": str(out_dir)}, indent=2))


if __name__ == "__main__":
    main()
