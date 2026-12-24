"""Deterministic runner for Round-20 lane ``round20_solver``."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core, sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
LANE = "round20_solver"
OWNER = "round20-solver"
ROUND = 20
PREFIX = sections.PREFIX
COMMAND = "python3 -m experiments.round20_solver.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round20_solver.py"
SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py", "notes.md", "claims.tsv"]


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(path):
    return sha256_bytes(path.read_bytes())


def claim_count():
    p = LANE_DIR / "claims.tsv"
    if not p.exists():
        return 0
    lines = [ln for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return max(0, len(lines) - 1)


def build_results():
    checks, failed = sections.build_checks()
    results = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "baseline_commit": sections.BASELINE_COMMIT,
        "parameters": sections.CAPS,
        "definitions": sections.DEFINITIONS,
        "reference_snapshots": {
            "round19_foundation": {
                "source": sections.FOUNDATION_REFERENCE["source"],
                "source_sha256_baseline": sections.FOUNDATION_REFERENCE["source_sha256_baseline"],
                "instance_count": len(sections.FOUNDATION_REFERENCE["instances"]),
            },
            "round19_gap": {
                "source": sections.GAP_REFERENCE["source"],
                "source_sha256_baseline": sections.GAP_REFERENCE["source_sha256_baseline"],
                "instance_count": len(sections.GAP_REFERENCE["instances"]),
            },
        },
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "failed_checks": failed,
            "all_checks_passed": len(failed) == 0,
            "claim_count": claim_count(),
        },
    }
    return results


def write_results_and_manifest(results):
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    blob = (json.dumps(results, indent=2, sort_keys=True) + "\n").encode("utf-8")
    results_path = data_dir / "results.json"
    results_path.write_bytes(blob)
    source_hashes = {}
    for name in SOURCE_NAMES:
        p = LANE_DIR / name
        if p.exists():
            source_hashes[str(p.relative_to(ROOT))] = sha256_file(p)
    test_path = ROOT / "tests" / "test_round20_solver.py"
    if test_path.exists():
        source_hashes[str(test_path.relative_to(ROOT))] = sha256_file(test_path)
    summary = results["summary"]
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "baseline_commit": sections.BASELINE_COMMIT,
        "claim_ids": ["R20SOLV-%02d" % i for i in range(1, claim_count() + 1)],
        "claim_count": claim_count(),
        "check_count": summary["check_count"],
        "evidence_type": (
            "independent brute-force message-function enumeration with collision/factorization "
            "checks, explicit witnesses with independent pointwise verification, exhaustive "
            "no-pruning negative checks, metamorphic tests, and lane-local snapshot comparison "
            "against Round-19 foundation/gap solver outputs"
        ),
        "parameters": sections.CAPS,
        "notes": (
            "Independent solver on declared small networks using normalized surjective message "
            "functions (not production partition enumeration); explicit edge maps, gate/decoder "
            "tables or exhaustive negative certificates; metamorphic tests for relabeling, adding "
            "message edges/inputs, cap relaxation, adding constraints, fanout copies, identical "
            "partitions, constants, repeated labels and repeated discrete partitions; compares "
            "15 round19_foundation cases and 6 round19_gap small cases and lists uncompared caps."
        ),
        "notes_file": "notes.md",
        "results_file": "data/results.json",
        "results_sha256": sha256_bytes(blob),
        "results_bytes": len(blob),
        "source_sha256": source_hashes,
    }
    manifest_path = LANE_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n",
                             encoding="utf-8")
    return results_path, manifest_path


def main():
    results = build_results()
    results_path, manifest_path = write_results_and_manifest(results)
    print("wrote", results_path.relative_to(ROOT))
    print("wrote", manifest_path.relative_to(ROOT))
    print("checks:", results["summary"]["check_count"], "failed:",
          results["summary"]["failed_checks"])
    if results["summary"]["failed_checks"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
