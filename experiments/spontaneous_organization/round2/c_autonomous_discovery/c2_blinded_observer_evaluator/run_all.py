"""End-to-end Round 2 Program C2 blinded pipeline.

Phase order (blinding is enforced operationally, not merely asserted):

1. Generate public corpus only; private truth payload stays in memory.
2. Run observer in a fresh process (`python -I`) on public inputs; it writes
   predictions.json and commitment.json.
3. Materialize private truth (the reveal step) only after commitment exists.
4. Evaluate committed predictions, run leakage suite, measurement sensitivity,
   exact symmetric-rule null enumeration, and a deterministic sandbox rerun.
5. Write exact validation summary to data/validation.json.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import evaluator
import generate_corpus
import leakage_tests
import null_models
import sensitivity


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _clean_data_dir(data_dir: Path) -> None:
    for name in ("public", "private", "observer"):
        p = data_dir / name
        if p.exists():
            shutil.rmtree(p)
    for name in (
        "phase_log.json",
        "evaluation.json",
        "leakage_report.json",
        "sensitivity_report.json",
        "null_report.json",
        "validation.json",
        "verification.json",
    ):
        p = data_dir / name
        if p.exists():
            p.unlink()


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Round 2 C2 blinded pipeline.")
    parser.add_argument("--data-dir", default=str(HERE / "data"))
    args = parser.parse_args()
    data_dir = Path(args.data_dir).resolve()
    data_dir.mkdir(parents=True, exist_ok=True)
    _clean_data_dir(data_dir)

    prereg_path = HERE / "prereg.json"
    prereg = json.loads(prereg_path.read_text())
    prereg_sha = _sha256_file(prereg_path)
    events = []

    def log_event(event: str, **payload: Any) -> None:
        events.append({"sequence": len(events) + 1, "event": event, **payload})

    # 1. Public corpus only.
    gen_info = generate_corpus.generate_public(data_dir)
    private_path = data_dir / "private" / "truth.json"
    if private_path.exists():
        raise RuntimeError("private truth must not exist before observer commitment")
    log_event(
        "public_corpus_written",
        train_world_count=gen_info["train_world_count"],
        query_world_count=gen_info["query_world_count"],
        public_input_sha256=gen_info["public_hashes"],
    )

    # 2. Observer phase in fresh isolated process.
    observer_dir = data_dir / "observer"
    cmd = [
        sys.executable,
        "-I",
        str(HERE / "observer.py"),
        "--public-dir",
        str(data_dir / "public"),
        "--out-dir",
        str(observer_dir),
    ]
    proc = subprocess.run(cmd, cwd=str(HERE), capture_output=True, text=True, check=True)
    commitment = json.loads((observer_dir / "commitment.json").read_text())
    predictions_sha = _sha256_file(observer_dir / "predictions.json")
    private_present_at_commit = private_path.exists()
    if private_present_at_commit:
        raise RuntimeError("private truth appeared before observer commitment completed")
    if predictions_sha != commitment["predictions_sha256"]:
        raise RuntimeError("observer commitment hash mismatch immediately after run")
    log_event(
        "observer_commit",
        commitment_sha256=_sha256_file(observer_dir / "commitment.json"),
        predictions_sha256=predictions_sha,
        predicted_world_count=commitment["prediction_count"],
        private_truth_present_at_commit=private_present_at_commit,
        observer_stdout_exit_code=proc.returncode,
    )

    # 3. Reveal: materialize private truth only now.
    priv_info = generate_corpus.write_private(gen_info["private_payload"], data_dir)
    log_event(
        "private_truth_reveal",
        truth_sha256=priv_info["truth_sha256"],
        materialized_after_commitment=True,
    )

    # 4. Evaluator reveal.
    evaluation_path = data_dir / "evaluation.json"
    truth_path = data_dir / "private" / "truth.json"
    evaluation = evaluator.evaluate(
        data_dir / "public",
        truth_path,
        observer_dir,
        evaluation_path,
    )
    log_event(
        "evaluator_reveal",
        reveal_after_commitment_verified=evaluation["reveal_after_commitment_verified"],
        all_fields_exact=evaluation["summary"]["all_fields_exact"],
        mismatch_count=evaluation["summary"]["mismatch_count"],
        truth_consistency_mismatches=evaluation["truth_recomputation"]["consistency_mismatches"],
    )
    (data_dir / "phase_log.json").write_text(
        json.dumps({"protocol": "r2c2_phase_log_v1", "events": events}, indent=2, sort_keys=True)
        + "\n"
    )

    # 5. Leakage suite.
    leakage = leakage_tests.run_leakage_suite(data_dir)
    (data_dir / "leakage_report.json").write_text(
        json.dumps(leakage, indent=2, sort_keys=True) + "\n"
    )
    log_event(
        "leakage_suite",
        check_count=leakage["check_count"],
        passed_count=leakage["passed_count"],
        all_passed=leakage["all_passed"],
    )

    # 6. Measurement sensitivity.
    sens = sensitivity.run_sensitivity(data_dir)
    (data_dir / "sensitivity_report.json").write_text(
        json.dumps(sens, indent=2, sort_keys=True) + "\n"
    )
    log_event(
        "sensitivity_analysis",
        query_count=sens["query_count"],
        persistence_variant_count=len(sens["persistence_variant_flip_counts"]),
        generativity_variant_count=len(sens["generativity_variant_flip_counts"]),
        horizon_levels=len(sens["horizon_truncation"]),
    )

    # 7. Exact symmetric-rule nulls.
    nulls = null_models.run_null_models(data_dir)
    (data_dir / "null_report.json").write_text(
        json.dumps(nulls, indent=2, sort_keys=True) + "\n"
    )
    log_event(
        "null_models",
        configurations=sorted(nulls["configurations"].keys()),
        named_rule_matches=len(nulls["named_rule_matches"]),
        enumeration=nulls["enumeration"],
    )

    # 8. Determinism check: isolated sandbox rerun.
    public_payload = {
        name: (data_dir / "public" / name).read_bytes()
        for name in leakage_tests.PUBLIC_FILES
    }
    rerun_pred, rerun_commit, rerun_inventory = leakage_tests.run_observer_sandbox(
        public_payload, HERE / "observer.py"
    )
    rerun_sha = _sha256_bytes(
        (json.dumps(rerun_pred, indent=2, sort_keys=True) + "\n").encode("utf-8")
    )
    determinism_ok = rerun_sha == predictions_sha
    log_event(
        "determinism_rerun",
        sandbox_predictions_sha256=rerun_sha,
        committed_predictions_sha256=predictions_sha,
        equal=determinism_ok,
    )
    (data_dir / "phase_log.json").write_text(
        json.dumps({"protocol": "r2c2_phase_log_v1", "events": events}, indent=2, sort_keys=True)
        + "\n"
    )

    # 9. Assemble exact validation.
    hom = gen_info["private_payload"]["homogeneity"]
    dups = gen_info["private_payload"]["duplicates"]
    initial_invariance_failures = sum(
        1
        for c in hom["equivariance_checks"]
        if not (c["initial_all0_generator_invariant"] and c["initial_all1_generator_invariant"])
    )
    gate_observer_exact = bool(evaluation["summary"]["all_fields_exact"])
    gate_truth_consistent = (
        evaluation["truth_recomputation"]["consistency_mismatches"] == 0
    )
    gate_leakage = bool(leakage["all_passed"])
    gate_homogeneity = (
        hom["equivariance_failures_total"] == 0
        and hom["vertex_transitivity_failures"] == 0
        and initial_invariance_failures == 0
    )
    gate_determinism = bool(determinism_ok)
    gate_ordering = bool(
        evaluation["reveal_after_commitment_verified"]
        and not private_present_at_commit
    )
    gates = {
        "observer_all_fields_exact": gate_observer_exact,
        "truth_recomputation_consistent": gate_truth_consistent,
        "leakage_checks_all_passed": gate_leakage,
        "homogeneity_checks_all_passed": gate_homogeneity,
        "deterministic_sandbox_rerun": gate_determinism,
        "commitment_before_reveal": gate_ordering,
    }
    gates["all_validation_gates_passed"] = all(gates.values())

    persistence_summary = {
        name: {
            "flip_count": v["flip_count"],
            "false_to_true": v["false_to_true"],
            "true_to_false": v["true_to_false"],
            "agreement_count": v["agreement_count"],
            "total": v["total"],
        }
        for name, v in sens["persistence_variant_flip_counts"].items()
    }
    generativity_summary = {
        name: {
            "flip_count": v["flip_count"],
            "false_to_true": v["false_to_true"],
            "true_to_false": v["true_to_false"],
            "agreement_count": v["agreement_count"],
            "total": v["total"],
        }
        for name, v in sens["generativity_variant_flip_counts"].items()
    }
    horizon_summary = {
        h: {
            "worlds_truncated": v["worlds_truncated"],
            "sum_states_retained": v["sum_states_retained"],
            "persistent_org_flip_count": v["persistent_org"]["flip_count"],
            "generative_flip_count": v["generative"]["flip_count"],
            "recurrent_activity_flip_count": v["recurrent_activity"]["flip_count"],
            "organization_class_change_count": v["organization_class_change_count"],
        }
        for h, v in sens["horizon_truncation"].items()
    }
    init_sens = sens["initial_condition_sensitivity"]
    init_summary = {
        "pairs": init_sens["pairs"],
        "persistent_org_changed": init_sens["persistent_org_changed"],
        "generative_changed": init_sens["generative_changed"],
        "organization_class_changed": init_sens["organization_class_changed"],
        "max_core_size_changed": init_sens["max_core_size_changed"],
        "by_rule": init_sens["by_rule"],
    }
    null_config_summary = {}
    for cfg_key, cfg in nulls["configurations"].items():
        full = cfg["own_state_dependent_class"]["aggregate_pooled"]
        neigh = cfg["neighbor_only_class"]["aggregate_pooled"]
        null_config_summary[cfg_key] = {
            "fabric": cfg["fabric"],
            "n_sites": cfg["n_sites"],
            "degree": cfg["degree"],
            "full_class_worlds": full["worlds"],
            "full_class_persistent_org_rate": full["persistent_org_rate"]["reduced"],
            "full_class_generative_rate": full["generative_rate"]["reduced"],
            "full_class_organization_class_counts": full["organization_class_counts"],
            "neighbor_only_worlds": neigh["worlds"],
            "neighbor_only_persistent_org_rate": neigh["persistent_org_rate"]["reduced"],
            "neighbor_only_generative_rate": neigh["generative_rate"]["reduced"],
            "neighbor_only_organization_class_counts": neigh["organization_class_counts"],
        }
    null_matched_summary = [
        {
            "config": m["config"],
            "rule_family": m["rule_family"],
            "initial_kind": m["initial_kind"],
            "rule_uses_own_state": m["rule_uses_own_state"],
            "named_persistent_org": m["named_profile"]["persistent_org"],
            "named_generative": m["named_profile"]["generative"],
            "named_class": m["named_profile"]["organization_class"],
            "named_max_core_size": m["named_profile"]["max_terminal_core_size"],
            "named_reachable_state_count": m["named_profile"]["reachable_state_count"],
            "full_class_max_core_ge_rate": m["nullable_matches"]["full_own_state_dependent_class"]["max_core_size_ge_named"]["reduced"],
            "full_class_persistent_org_rate": m["nullable_matches"]["full_own_state_dependent_class"]["persistent_org_true_rate"]["reduced"],
            "matched_state_count_worlds": m["nullable_matches"]["full_own_state_dependent_class"]["matched_reachable_state_count_control"]["matched_worlds"],
            "matched_state_count_persistent_rate": m["nullable_matches"]["full_own_state_dependent_class"]["matched_reachable_state_count_control"]["matched_persistent_rate"]["reduced"],
        }
        for m in nulls["named_rule_matches"]
    ]

    validation: Dict[str, Any] = {
        "program": "Round 2 Program C2 blinded observer/evaluator pipeline",
        "protocol_version": "r2c2-pipeline-validation-v1",
        "prereg_path": "prereg.json",
        "prereg_sha256": prereg_sha,
        "validation_status": "PASS" if gates["all_validation_gates_passed"] else "FAIL",
        "pass_criteria_check": gates,
        "phase_log": {
            "events": events,
            "commitment_before_reveal": gate_ordering,
            "private_truth_present_at_commit": private_present_at_commit,
        },
        "corpus": {
            "train_world_count": gen_info["train_world_count"],
            "query_world_count": gen_info["query_world_count"],
            "total_world_count": gen_info["train_world_count"] + gen_info["query_world_count"],
            "public_input_sha256": gen_info["public_hashes"],
            "private_truth_sha256": priv_info["truth_sha256"],
            "query_by_holdout_cell": {
                cell: {
                    "count": v["count"],
                    "all_fields_correct": v["all_fields_correct"],
                    "persistent_correct": v["persistent_correct"],
                    "generative_correct": v["generative_correct"],
                    "class_correct": v["class_correct"],
                }
                for cell, v in evaluation["by_holdout_cell"].items()
            },
            "by_heldout_factor": evaluation["by_heldout_factor"],
        },
        "homogeneity": {
            "equivariance_check_count": len(hom["equivariance_checks"]),
            "equivariance_triples_checked": hom["equivariance_triples_total"],
            "equivariance_failures": hom["equivariance_failures_total"],
            "vertex_transitivity_check_count": len(hom["vertex_transitivity_checks"]),
            "vertex_transitivity_failures": hom["vertex_transitivity_failures"],
            "initial_state_invariance_failures": initial_invariance_failures,
            "initial_states": ["all0", "all1"],
            "rule_uniform_across_sites": True,
            "no_root_or_privileged_site": True,
            "no_externally_installed_roles": True,
            "scope": "supplied vertex-transitive interaction fabrics; no self-generated connectivity claimed",
        },
        "duplicates": dups,
        "observer_commitment": {
            "commitment_sha256": _sha256_file(observer_dir / "commitment.json"),
            "predictions_sha256": predictions_sha,
            "prediction_count": commitment["prediction_count"],
            "public_input_sha256": commitment["public_input_sha256"],
            "observer_source_sha256": _sha256_file(HERE / "observer.py"),
            "observer_imports": ["argparse", "fractions", "hashlib", "json", "pathlib", "sys", "typing"],
        },
        "evaluation": {
            "summary": evaluation["summary"],
            "truth_recomputation": evaluation["truth_recomputation"],
            "reveal_after_commitment_verified": evaluation["reveal_after_commitment_verified"],
            "mismatches": evaluation["mismatches"],
            "organization_class_confusion": evaluation["organization_class_confusion"],
            "null_and_surface_baselines": evaluation["null_and_surface_baselines"],
            "descriptor_collisions": evaluation["descriptor_collisions"],
            "by_rule_family": evaluation["by_rule_family"],
            "by_fabric": evaluation["by_fabric"],
            "by_size": evaluation["by_size"],
        },
        "leakage": {
            "check_count": leakage["check_count"],
            "passed_count": leakage["passed_count"],
            "all_passed": leakage["all_passed"],
            "checks": leakage["checks"],
        },
        "sensitivity_summary": {
            "query_count": sens["query_count"],
            "base_class_distribution": sens["base_class_distribution"],
            "persistence_variant_flip_counts": persistence_summary,
            "generativity_variant_flip_counts": generativity_summary,
            "horizon_truncation": horizon_summary,
            "coarse_graining": {
                "activity_mismatch_vs_recurrent_activity": sens["coarse_graining"]["activity_mismatch_vs_recurrent_activity"]["flip_count"],
                "persistent_mismatch_vs_lumped_activity": sens["coarse_graining"]["persistent_mismatch_vs_lumped_activity"]["flip_count"],
                "worlds_with_lumped_absorbing_zero": sens["coarse_graining"]["worlds_with_lumped_absorbing_zero"],
                "base_recurrent_activity_worlds": sens["coarse_graining"]["base_recurrent_activity_worlds"],
                "base_persistent_worlds": sens["coarse_graining"]["base_persistent_worlds"],
            },
            "initial_condition_sensitivity": init_summary,
            "core_threshold_sweep": sens["core_threshold_sweep"],
        },
        "null_summary": {
            "enumeration": nulls["enumeration"],
            "null_class_definition": nulls["null_class_definition"],
            "matched_resource_controls": nulls["matched_resource_controls"],
            "configurations": null_config_summary,
            "named_rule_matches_count": len(null_matched_summary),
            "named_rule_matches": null_matched_summary,
        },
        "determinism": {
            "sandbox_predictions_sha256": rerun_sha,
            "committed_predictions_sha256": predictions_sha,
            "equal": determinism_ok,
            "sandbox_inventory_file_count": len(rerun_inventory["files_present_during_run"]),
        },
        "artifact_sha256": {
            "prereg.json": prereg_sha,
            "public/train.json": _sha256_file(data_dir / "public" / "train.json"),
            "public/queries.json": _sha256_file(data_dir / "public" / "queries.json"),
            "public/measurement_schema.json": _sha256_file(data_dir / "public" / "measurement_schema.json"),
            "private/truth.json": _sha256_file(data_dir / "private" / "truth.json"),
            "observer/commitment.json": _sha256_file(observer_dir / "commitment.json"),
            "observer/predictions.json": _sha256_file(observer_dir / "predictions.json"),
            "phase_log.json": _sha256_file(data_dir / "phase_log.json"),
            "evaluation.json": _sha256_file(evaluation_path),
            "leakage_report.json": _sha256_file(data_dir / "leakage_report.json"),
            "sensitivity_report.json": _sha256_file(data_dir / "sensitivity_report.json"),
            "null_report.json": _sha256_file(data_dir / "null_report.json"),
        },
        "scope_and_residual_risks": [
            "Finite n<=8, binary alphabet, deterministic total one-site local events, supplied vertex-transitive fabrics only.",
            "Training/query split is a declared factorial extrapolation over size/rule/fabric; not a random population claim or asymptotic extrapolation.",
            "Cross-split duplicate public tables occur for behaviourally identical trivial/nontrivial worlds; they carry no public outcome metadata but create provenance ambiguity (reported exactly).",
            "The observer is an exact operational discoverer, not a learned model; the generic feature tree baseline is a deliberately weaker surface-feature control.",
            "Measurement variants change labels (reported exact flip counts); the primary definition is a declared choice, not uniquely forced by the tables.",
            "Null enumeration is exact for five declared configurations; other sizes/configurations are not exhaustively enumerated.",
            "No physical, quantum, gravitational, agency, selection or universal-emergence claim is made.",
        ],
    }
    validation_path = data_dir / "validation.json"
    validation_path.write_text(json.dumps(validation, indent=2, sort_keys=True) + "\n")
    print(
        json.dumps(
            {
                "validation_status": validation["validation_status"],
                "pass_criteria_check": gates,
                "corpus": {
                    "train": validation["corpus"]["train_world_count"],
                    "query": validation["corpus"]["query_world_count"],
                },
                "observer_all_fields_exact": evaluation["summary"]["all_fields_exact"],
                "field_checks": {
                    "matched": evaluation["summary"]["matched_field_checks"],
                    "total": evaluation["summary"]["total_field_checks"],
                    "mismatch_count": evaluation["summary"]["mismatch_count"],
                },
                "leakage": {
                    "passed": leakage["passed_count"],
                    "total": leakage["check_count"],
                    "all_passed": leakage["all_passed"],
                },
                "homogeneity": validation["homogeneity"],
                "determinism_equal": determinism_ok,
                "null_configs": sorted(nulls["configurations"].keys()),
                "validation_file": str(validation_path),
            },
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
