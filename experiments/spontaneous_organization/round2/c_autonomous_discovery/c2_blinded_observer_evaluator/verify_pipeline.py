"""Independent validation checks for the Round 2 C2 pipeline.

Single validation pass (not an iterative audit loop): recomputes artifact
hashes, re-runs the observer in an isolated sandbox, re-runs evaluation from
the committed files, and confirms that tamper probes are rejected.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import evaluator
import leakage_tests

PUBLIC_FILES = ("train.json", "queries.json", "measurement_schema.json")


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _scan_public_text(public_payload: Dict[str, bytes]) -> List[str]:
    text = "\n".join(public_payload[n].decode("utf-8") for n in PUBLIC_FILES).lower()
    hits = [tok for tok in leakage_tests.PRIVATE_IDS if tok in text]
    for word in leakage_tests.FORBIDDEN_WORDS_PUBLIC:
        pat = rf"\b{re.escape(word)}\b"
        if re.search(pat, text):
            hits.append(word)
    return sorted(set(hits))


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate Round 2 C2 pipeline artifacts.")
    parser.add_argument("--data-dir", default=str(HERE / "data"))
    args = parser.parse_args()
    data_dir = Path(args.data_dir).resolve()
    checks: List[Dict[str, Any]] = []

    validation_path = data_dir / "validation.json"
    validation = json.loads(validation_path.read_text())

    # 1. Artifact hashes.
    artifact_mismatches = []
    for name, expected in validation["artifact_sha256"].items():
        artifact_path = HERE / name if name == "prereg.json" else data_dir / name
        actual = _sha256_file(artifact_path)
        if actual != expected:
            artifact_mismatches.append({"artifact": name, "expected": expected, "actual": actual})
    checks.append(
        {
            "id": "V01_artifact_hashes",
            "passed": not artifact_mismatches,
            "details": {
                "artifacts_checked": len(validation["artifact_sha256"]),
                "mismatches": artifact_mismatches,
            },
        }
    )

    # 2. Prereg hash.
    prereg_path = HERE / "prereg.json"
    prereg_ok = _sha256_file(prereg_path) == validation["prereg_sha256"]
    checks.append(
        {
            "id": "V02_prereg_hash",
            "passed": prereg_ok,
            "details": {"prereg_sha256": _sha256_file(prereg_path), "validation_value": validation["prereg_sha256"]},
        }
    )

    # 3. Sandbox observer rerun matches committed predictions.
    public_payload = {n: (data_dir / "public" / n).read_bytes() for n in PUBLIC_FILES}
    sb_pred, _, sb_inventory = leakage_tests.run_observer_sandbox(
        public_payload, HERE / "observer.py"
    )
    sb_sha = hashlib.sha256(
        (json.dumps(sb_pred, indent=2, sort_keys=True) + "\n").encode("utf-8")
    ).hexdigest()
    committed_sha = validation["observer_commitment"]["predictions_sha256"]
    checks.append(
        {
            "id": "V03_isolated_observer_rerun_reproduces_commitment",
            "passed": sb_sha == committed_sha,
            "details": {"sandbox_sha256": sb_sha, "committed_sha256": committed_sha, "sandbox_inventory": sb_inventory},
        }
    )

    # 4. Re-run evaluator from committed files and compare to validation summary.
    reeval = evaluator.evaluate(
        data_dir / "public",
        data_dir / "private" / "truth.json",
        data_dir / "observer",
        None,
    )
    checks.append(
        {
            "id": "V04_evaluator_replay_matches_validation",
            "passed": reeval["summary"] == validation["evaluation"]["summary"],
            "details": {
                "all_fields_exact": reeval["summary"]["all_fields_exact"],
                "matched_field_checks": reeval["summary"]["matched_field_checks"],
                "total_field_checks": reeval["summary"]["total_field_checks"],
                "mismatch_count": reeval["summary"]["mismatch_count"],
            },
        }
    )

    # 5. Missing commitment is rejected.
    tamper: Dict[str, Any] = {}
    with tempfile.TemporaryDirectory() as td:
        sb = Path(td)
        pub_copy = sb / "public"
        obs_copy = sb / "observer"
        shutil.copytree(data_dir / "public", pub_copy)
        shutil.copytree(data_dir / "observer", obs_copy)
        queries_doc = json.loads((pub_copy / "queries.json").read_text())
        (obs_copy / "commitment.json").unlink()
        try:
            evaluator.verify_commitment(pub_copy, obs_copy, queries_doc)
            tamper["missing_commitment_rejected"] = False
        except evaluator.RevealBlockedError:
            tamper["missing_commitment_rejected"] = True
        shutil.rmtree(obs_copy)
        shutil.copytree(data_dir / "observer", obs_copy)
        pred_doc = json.loads((obs_copy / "predictions.json").read_text())
        pred_doc["predictions"][0]["persistent_org"] = not pred_doc["predictions"][0]["persistent_org"]
        (obs_copy / "predictions.json").write_text(json.dumps(pred_doc, indent=2, sort_keys=True) + "\n")
        try:
            evaluator.verify_commitment(pub_copy, obs_copy, queries_doc)
            tamper["post_commit_tamper_rejected"] = False
        except evaluator.CommitmentMismatchError:
            tamper["post_commit_tamper_rejected"] = True
    checks.append(
        {
            "id": "V05_commitment_tamper_probes",
            "passed": bool(tamper.get("missing_commitment_rejected") and tamper.get("post_commit_tamper_rejected")),
            "details": tamper,
        }
    )

    # 6. Stored private truth tamper is caught by independent recomputation.
    with tempfile.TemporaryDirectory() as td:
        sb = Path(td)
        pub_copy = sb / "public"
        obs_copy = sb / "observer"
        priv_copy = sb / "private" / "truth.json"
        shutil.copytree(data_dir / "public", pub_copy)
        shutil.copytree(data_dir / "observer", obs_copy)
        priv_copy.parent.mkdir()
        truth_doc = json.loads((data_dir / "private" / "truth.json").read_text())
        changed = False
        for rec in truth_doc["provenance"]["truth_records"]:
            if rec["split"] == "query":
                rec["truth"]["persistent_org"] = not rec["truth"]["persistent_org"]
                changed = True
                break
        priv_copy.write_text(json.dumps(truth_doc, indent=2, sort_keys=True) + "\n")
        try:
            evaluator.evaluate(pub_copy, priv_copy, obs_copy, None)
            truth_tamper_caught = False
            err = None
        except evaluator.TruthConsistencyError as exc:
            truth_tamper_caught = bool(changed)
            err = type(exc).__name__
    checks.append(
        {
            "id": "V06_private_truth_tamper_rejected",
            "passed": truth_tamper_caught,
            "details": {"changed_one_query_truth_field": changed, "error": err},
        }
    )

    # 7. Provenance token scanner baseline clean + detects injected token.
    baseline_hits = _scan_public_text(public_payload)
    injected = dict(public_payload)
    train_doc = json.loads(injected["train.json"].decode("utf-8"))
    train_doc["worlds"][0]["rule_family"] = "rule_const0"
    injected["train.json"] = (json.dumps(train_doc, indent=2, sort_keys=True) + "\n").encode("utf-8")
    injected_hits = _scan_public_text(injected)
    checks.append(
        {
            "id": "V07_provenance_scanner_sensitivity",
            "passed": (not baseline_hits) and ("rule_const0" in injected_hits),
            "details": {"baseline_hits": baseline_hits, "injected_hits": injected_hits},
        }
    )

    # 8. Validation gates PASS.
    checks.append(
        {
            "id": "V08_validation_gates",
            "passed": bool(
                validation["validation_status"] == "PASS"
                and validation["pass_criteria_check"]["all_validation_gates_passed"]
            ),
            "details": validation["pass_criteria_check"],
        }
    )

    passed = sum(1 for c in checks if c["passed"])
    result = {
        "protocol": "r2c2_independent_validation_v1",
        "check_count": len(checks),
        "passed_count": passed,
        "all_passed": passed == len(checks),
        "status": "PASS" if passed == len(checks) else "FAIL",
        "checks": checks,
        "validation_json_sha256": _sha256_file(validation_path),
        "observer_source_sha256": _sha256_file(HERE / "observer.py"),
        "evaluator_source_sha256": _sha256_file(HERE / "evaluator.py"),
    }
    out_path = data_dir / "verification.json"
    out_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(
        json.dumps(
            {
                "status": result["status"],
                "check_count": result["check_count"],
                "passed_count": result["passed_count"],
                "failed": [c["id"] for c in checks if not c["passed"]],
                "verification_file": str(out_path),
            },
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
