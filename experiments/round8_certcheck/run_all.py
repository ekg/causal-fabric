"""Build and verify the X5 certificate registry, then write results/manifest."""

from __future__ import annotations

import json
from pathlib import Path

from . import builder, core, verifier

ROOT = Path(__file__).resolve().parents[2]
LANE = Path(__file__).resolve().parent


def _write_json(path: Path, data: object) -> None:
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def collect() -> tuple[dict, dict]:
    registry = builder.build_registry(ROOT)
    registry_path = LANE / "registry.json"
    registry_path.write_text(builder.registry_text(registry), encoding="utf-8")

    policy = verifier.VerificationPolicy()
    runner = verifier.PytestRunner(ROOT, policy)
    verification = verifier.verify_registry(registry, ROOT, policy, runner)
    results = {
        "lane": "round8_certcheck",
        "schema": core.REGISTRY_SCHEMA,
        "command": "python3 -m experiments.round8_certcheck.run_all",
        "status_labels": (
            "proved, independently reproduced, numerically supported, "
            "conjectural, refuted"
        ),
        "scope": (
            "independent hash/claim/theorem/test/audit verifier; accepted "
            "certificates are machine-checked evidence packages, not new "
            "mathematical proofs beyond their linked claims"
        ),
        "policy": verification["summary"]["policy"],
        "registry_sha256": core.sha256_file(registry_path),
        "accepted": verification["accepted"],
        "registry_errors": verification["registry_errors"],
        "summary": verification["summary"],
        "certificates": verification["certificates"],
    }
    manifest = {
        "lane": "round8_certcheck",
        "command": "python3 -m experiments.round8_certcheck.run_all",
        "validation": "passed" if verification["accepted"] else "failed",
        "registry_file": "registry.json",
        "registry_sha256": core.sha256_file(registry_path),
        "source_files": {
            path.name: core.sha256_file(path)
            for path in sorted(LANE.glob("*.py"))
        },
        "claims_sha256": core.sha256_file(LANE / "claims.tsv"),
        "notes_sha256": core.sha256_file(LANE / "notes.md"),
        "test_file": "tests/test_round8_certcheck.py",
        "test_file_sha256": core.sha256_file(ROOT / "tests/test_round8_certcheck.py"),
        "policy": verification["summary"]["policy"],
    }
    return results, manifest


def main() -> int:
    results, manifest = collect()
    results_path = LANE / "results.json"
    _write_json(results_path, results)
    manifest["results_file"] = "results.json"
    manifest["results_sha256"] = core.sha256_file(results_path)
    manifest["results_bytes"] = results_path.stat().st_size
    _write_json(LANE / "manifest.json", manifest)
    summary = results["summary"]
    print(
        f"round8_certcheck: accepted={results['accepted']} "
        f"certificates={summary['accepted']}/{summary['certificates']} "
        f"files={summary['files_verified']} claims={summary['claims_checked']} "
        f"theorems={summary['theorems_checked']} "
        f"tests={summary['tests_passed']}/{summary['test_invocations_run']}"
    )
    return 0 if results["accepted"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
