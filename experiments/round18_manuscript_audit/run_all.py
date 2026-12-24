"""Deterministic runner for Round-18 audit lane `round18_manuscript_audit`.

Usage:
    python3 -m experiments.round18_manuscript_audit.run_all
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE = Path(__file__).resolve().parent
RESULTS_PATH = LANE / "data" / "results.json"
MANIFEST_PATH = LANE / "manifest.json"

SOURCE_FILES = [
    "experiments/round18_manuscript_audit/__init__.py",
    "experiments/round18_manuscript_audit/claims.tsv",
    "experiments/round18_manuscript_audit/core.py",
    "experiments/round18_manuscript_audit/notes.md",
    "experiments/round18_manuscript_audit/run_all.py",
    "experiments/round18_manuscript_audit/sections.py",
    "tests/test_round18_manuscript_audit.py",
]


def build_results():
    return sections.build_results()


def source_hashes():
    out = {}
    for rel in SOURCE_FILES:
        p = ROOT / rel
        if not p.exists():
            raise FileNotFoundError(rel)
        out[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def build_manifest(results_bytes, results, sources):
    return {
        "lane": results["lane"],
        "owner": results["owner"],
        "round": results["round"],
        "prefix": results["prefix"],
        "command": results["command"],
        "test_command": results["test_command"],
        "notes_file": "notes.md",
        "results_file": "data/results.json",
        "results_sha256": hashlib.sha256(results_bytes).hexdigest(),
        "results_bytes": len(results_bytes),
        "source_sha256": sources,
        "check_count": results["summary"]["check_count"],
        "claim_count": results["summary"]["claim_count"],
        "evidence_type": (
            "exact integer/Fraction recomputation of manuscript certificates "
            "(Pauli slice normal form, M_2 slice block identity, threshold "
            "table, group-basis profile/PT ranks, GF(4) OA catalogue, "
            "operator-matriod invariants, Rule-150 cycle identities), "
            "read-only committed-artifact consistency audit of 27 lane "
            "manifests/results/claims and the Round-18 docs/manuscript, "
            "primary-source metadata verification with recorded response ids, "
            "and a component verdict ledger with discrepancy register"
        ),
        "parameters": results["parameters"],
        "notes": (
            "Independent Round-18 manuscript/artifact consistency audit for goal "
            "my0rmxio-n1hkoc. Verdicts: no refuted target-lane result is promoted "
            "in any canonical manifest/results/claim or in the manuscript; the "
            "manuscript proofs are internally complete and every recomputed "
            "certificate matches; discrepancies are prose staleness in two lane "
            "notes files (geometry_monotones GF(4) pre-correction values, "
            "ca_bridge overbroad reversible wording), one doc count (GOAL_SPEC "
            "wave2_audit 12 vs 15), an unverifiable test-count snapshot, five "
            "stale audit-lane target-snapshot hashes, and five bibliography "
            "metadata defects plus one missing reference (CLVW20). All "
            "promoted open problems and honest negatives are preserved."
        ),
    }


def write_outputs():
    results = build_results()
    results_text = json.dumps(results, sort_keys=True, indent=2) + "\n"
    results_bytes = results_text.encode("utf-8")
    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_PATH.write_bytes(results_bytes)
    manifest = build_manifest(results_bytes, results, source_hashes())
    manifest_text = json.dumps(manifest, sort_keys=True, indent=2) + "\n"
    MANIFEST_PATH.write_text(manifest_text, encoding="utf-8")
    return results, manifest


def main():
    results, manifest = write_outputs()
    failed = results["summary"]["failed_checks"]
    print("lane:", results["lane"])
    print("checks:", results["summary"]["check_count"],
          "passed:", results["summary"]["all_checks_passed"])
    if failed:
        print("failed:", failed)
    print("verdict_counts:", results["verdict_ledger"]["counts"])
    print("discrepancy_severity:", results["discrepancy_register"]["severity_counts"])
    print("results_bytes:", manifest["results_bytes"])
    print("results_sha256:", manifest["results_sha256"])
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
