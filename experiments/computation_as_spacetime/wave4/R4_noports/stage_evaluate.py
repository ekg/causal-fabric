"""Truth-reveal evaluator subprocess for the Wave-4 R4 experiment.

Runs in a fresh Python interpreter after the orchestrator has persisted the
SHA-256 commitment to the predictions bundle.  It:

  1. reads the commitment and the predictions file;
  2. verifies the predictions SHA-256 and size against the commitment, and
     verifies the commitment file existed before this process started;
  3. only after successful verification, reads the private truth file;
  4. computes all frozen R4 metrics, the label-shuffle diagnostic and the
     ordered-vs-noports comparison using the unchanged `evaluator` module.

A hash/size mismatch writes an attestation with `verified: false` and exits
code 2 without reading truth.  A timing-order failure exits code 3.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import evaluator  # noqa: E402


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")


def epoch_to_iso(epoch: float) -> str:
    return datetime.fromtimestamp(epoch, tz=timezone.utc).isoformat(
        timespec="microseconds").replace("+00:00", "Z")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_pretty_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, sort_keys=False, ensure_ascii=True) + "\n")


def main() -> int:
    process_started_epoch = time.time()
    process_started_ns = time.time_ns()
    process_started_utc = utc_now()

    parser = argparse.ArgumentParser()
    parser.add_argument("--truth", required=True)
    parser.add_argument("--predictions", required=True)
    parser.add_argument("--commitment", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    truth_path = Path(args.truth).resolve()
    predictions_path = Path(args.predictions).resolve()
    commitment_path = Path(args.commitment).resolve()
    out_path = Path(args.out).resolve()

    commitment = json.loads(commitment_path.read_text())
    pred_bytes = predictions_path.read_bytes()
    actual_sha = sha256_bytes(pred_bytes)
    actual_size = len(pred_bytes)
    expected_sha = commitment.get("predictions_sha256")
    expected_size = commitment.get("predictions_size_bytes")
    commitment_stat = commitment_path.stat()
    commitment_mtime_ns = commitment_stat.st_mtime_ns

    verification = {
        "commitment_path": str(commitment_path),
        "predictions_path": str(predictions_path),
        "expected_sha256": expected_sha,
        "actual_sha256": actual_sha,
        "hash_match": (actual_sha == expected_sha),
        "expected_size_bytes": expected_size,
        "actual_size_bytes": actual_size,
        "size_match": (expected_size == actual_size),
        "predictions_filename_matches_commitment": (
            predictions_path.name == commitment.get("predictions_filename")),
        "committed_at_utc": commitment.get("committed_at_utc"),
        "committed_at_epoch": commitment.get("committed_at_epoch"),
        "commitment_sha256": sha256_bytes(commitment_path.read_bytes()),
        "commitment_file_mtime_ns": commitment_mtime_ns,
        "commitment_file_mtime_utc": epoch_to_iso(commitment_mtime_ns / 1e9),
        "commitment_file_mtime_epoch": commitment_mtime_ns / 1e9,
        "process_started_at_utc": process_started_utc,
        "process_started_at_epoch": process_started_epoch,
        "process_started_epoch_ns": process_started_ns,
        "commitment_mtime_before_process_start": (commitment_mtime_ns <= process_started_ns),
    }
    verification["verified"] = bool(
        verification["hash_match"]
        and verification["size_match"]
        and verification["predictions_filename_matches_commitment"]
    )
    verification["verified_and_committed_before_start"] = bool(
        verification["verified"] and verification["commitment_mtime_before_process_start"]
    )

    base = {
        "stage": "evaluate",
        "pid": os.getpid(),
        "argv": sys.argv,
        "process_started_at_utc": process_started_utc,
        "process_started_at_epoch": process_started_epoch,
        "process_started_epoch_ns": process_started_ns,
        "commitment_verification": verification,
        "truth_read": False,
    }

    if not verification["verified"]:
        base["error"] = "commitment verification failed: predictions hash/size mismatch"
        base["process_finished_at_utc"] = utc_now()
        base["process_finished_at_epoch"] = time.time()
        write_pretty_json(out_path, base)
        print("evaluator error: commitment verification failed", file=sys.stderr)
        return 2
    if not verification["commitment_mtime_before_process_start"]:
        base["error"] = "commitment file mtime is not before evaluator process start"
        base["process_finished_at_utc"] = utc_now()
        base["process_finished_at_epoch"] = time.time()
        write_pretty_json(out_path, base)
        print("evaluator error: commitment timing check failed", file=sys.stderr)
        return 3

    verification_completed_epoch = time.time()
    truth_read_started_epoch = time.time()
    truth_bytes = truth_path.read_bytes()
    truth_sha = sha256_bytes(truth_bytes)
    truth_data = json.loads(truth_bytes.decode("utf-8"))
    truth_read_completed_epoch = time.time()

    verification["verification_completed_at_utc"] = epoch_to_iso(verification_completed_epoch)
    verification["verification_completed_epoch"] = verification_completed_epoch
    verification["truth_read_started_at_utc"] = epoch_to_iso(truth_read_started_epoch)
    verification["truth_read_started_epoch"] = truth_read_started_epoch
    verification["truth_read_completed_at_utc"] = epoch_to_iso(truth_read_completed_epoch)
    verification["verification_completed_before_truth_read"] = (
        verification_completed_epoch <= truth_read_started_epoch)

    bundle = json.loads(pred_bytes.decode("utf-8"))
    if bundle.get("bundle_format") != "R4_committed_predictions_v1":
        raise ValueError("unexpected predictions bundle format")

    main_truth_rows = truth_data["main"]
    ref_truth_rows = truth_data["ordered"]
    main_examples = [{"example_id": r["example_id"], "truth": r["truth"]} for r in main_truth_rows]
    ref_examples = [{"example_id": r["example_id"], "truth": r["truth"]} for r in ref_truth_rows]

    main_pred_by_id = {p["example_id"]: p for p in bundle["main_noports"]["predictions"]}
    ref_pred_by_id = {p["example_id"]: p for p in bundle["ordered_reference"]["predictions"]}
    main_predictions = []
    for r in main_truth_rows:
        eid = r["example_id"]
        if eid not in main_pred_by_id:
            raise KeyError(f"missing main prediction for {eid}")
        p = main_pred_by_id[eid]
        main_predictions.append({
            "example_id": eid,
            "features": p.get("features", {}),
            "predictions": p["predictions"],
        })
    ref_predictions = []
    for r in ref_truth_rows:
        eid = r["example_id"]
        if eid not in ref_pred_by_id:
            raise KeyError(f"missing ordered-reference prediction for {eid}")
        p = ref_pred_by_id[eid]
        ref_predictions.append({
            "example_id": eid,
            "features": p.get("features", {}),
            "predictions": p["predictions"],
        })

    main_metrics = evaluator.evaluate(main_examples, main_predictions,
                                      block_name="noports_main")
    ref_metrics = evaluator.evaluate(ref_examples, ref_predictions,
                                     block_name="ordered_reference")

    # label-shuffle diagnostic (main noports, localized core), exact original code
    sh_pred_by_id = {
        p["example_id"]: p["predictions"]
        for p in bundle["main_noports"]["label_shuffle_predictions"]
    }
    shuffle_pairs = []
    for r in main_truth_rows:
        truth = r["truth"]
        if truth["family"] in evaluator.CORE_FAMILIES and truth.get("localized"):
            eid = r["example_id"]
            if eid not in sh_pred_by_id:
                raise KeyError(f"missing label-shuffle prediction for {eid}")
            shuffle_pairs.append({
                "example_id": eid,
                "truth": truth,
                "shuffled_predictions": sh_pred_by_id[eid],
            })

    if shuffle_pairs:
        sh_truth_arity = [str(r["truth"]["effective_arity"]) for r in shuffle_pairs]
        sh_pred_arity = [evaluator._norm_arity(r["shuffled_predictions"]["effective_arity"])
                         for r in shuffle_pairs]
        sh_truth_obj = [bool(r["truth"]["object_present"]) for r in shuffle_pairs]
        sh_pred_obj = [bool(r["shuffled_predictions"]["object_present"]) for r in shuffle_pairs]
        sh_truth_dim = [r["truth"]["dimension"] for r in shuffle_pairs]
        sh_pred_dim = [r["shuffled_predictions"]["dimension"] for r in shuffle_pairs]
        sh_truth_arrow = [r["truth"]["arrow"] for r in shuffle_pairs]
        sh_pred_arrow = [r["shuffled_predictions"]["arrow"] for r in shuffle_pairs]
        label_shuffle = {
            "n": len(shuffle_pairs),
            "definition": "main noports localized core examples with event labels randomly "
                          "permuted (fixed seed); same graph/ids/unordered preds",
            "effective_arity_accuracy": round(evaluator._accuracy(sh_truth_arity, sh_pred_arity), 4),
            "object_present_accuracy": round(evaluator._accuracy(
                [str(int(x)) for x in sh_truth_obj], [str(int(x)) for x in sh_pred_obj]), 4),
            "dimension_accuracy": round(evaluator._accuracy(sh_truth_dim, sh_pred_dim), 4),
            "arrow_accuracy": round(evaluator._accuracy(sh_truth_arrow, sh_pred_arrow), 4),
        }
    else:
        label_shuffle = {"n": 0}

    # comparison between main noports and ordered reference on structured examples
    structured_ids = truth_data["structured_ids"]
    obj_agree = sum(1 for eid in structured_ids
                    if bool(main_pred_by_id[eid]["predictions"]["object_present"]) ==
                    bool(ref_pred_by_id[eid]["predictions"]["object_present"]))
    arity_agree = sum(1 for eid in structured_ids
                      if evaluator._norm_arity(
                          main_pred_by_id[eid]["predictions"]["effective_arity"]) ==
                      evaluator._norm_arity(
                          ref_pred_by_id[eid]["predictions"]["effective_arity"]))
    dim_agree = sum(1 for eid in structured_ids
                    if main_pred_by_id[eid]["predictions"]["dimension"] ==
                    ref_pred_by_id[eid]["predictions"]["dimension"])
    arrow_agree = sum(1 for eid in structured_ids
                      if main_pred_by_id[eid]["predictions"]["arrow"] ==
                      ref_pred_by_id[eid]["predictions"]["arrow"])
    truth_by_id = {r["example_id"]: r["truth"] for r in main_truth_rows}
    trans = {}
    for eid in structured_ids:
        t = truth_by_id[eid]
        key = f"{t.get('arrow_ordered')}->{t.get('arrow')}"
        trans[key] = trans.get(key, 0) + 1
    comparison = {
        "n_structured": len(structured_ids),
        "object_prediction_agreement": round(obj_agree / len(structured_ids), 4),
        "arity_prediction_agreement": round(arity_agree / len(structured_ids), 4),
        "dimension_prediction_agreement": round(dim_agree / len(structured_ids), 4),
        "arrow_prediction_agreement": round(arrow_agree / len(structured_ids), 4),
        "ordered_arrow_truth_to_unordered_arrow_truth_all_structured": trans,
        "ordered_reference_targets": {
            t: ref_metrics["targets"][t]["accuracy"] for t in evaluator.TARGETS},
    }

    process_finished_epoch = time.time()
    result = {
        "stage": "evaluate",
        "pid": os.getpid(),
        "argv": sys.argv,
        "process_started_at_utc": process_started_utc,
        "process_started_at_epoch": process_started_epoch,
        "process_started_epoch_ns": process_started_ns,
        "process_finished_at_utc": epoch_to_iso(process_finished_epoch),
        "process_finished_at_epoch": process_finished_epoch,
        "commitment_verification": verification,
        "truth_read": True,
        "truth": {
            "path": str(truth_path),
            "sha256": truth_sha,
            "size_bytes": len(truth_bytes),
            "read_started_at_epoch": truth_read_started_epoch,
            "read_completed_at_epoch": truth_read_completed_epoch,
        },
        "predictions": {
            "path": str(predictions_path),
            "sha256": actual_sha,
            "size_bytes": actual_size,
        },
        "label_shuffle": label_shuffle,
        "comparison": comparison,
        "metrics_noports_main": main_metrics,
        "metrics_ordered_reference": ref_metrics,
    }
    write_pretty_json(out_path, result)
    print(json.dumps({"stage": "evaluate", "pid": os.getpid(),
                      "commitment_verified": verification["verified"],
                      "hash": actual_sha[:16]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
