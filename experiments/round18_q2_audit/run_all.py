"""Deterministic runner for Round-18 audit lane `round18_q2_audit`.

Usage:
    python3 -m experiments.round18_q2_audit.run_all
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
    "experiments/round18_q2_audit/__init__.py",
    "experiments/round18_q2_audit/claims.tsv",
    "experiments/round18_q2_audit/core.py",
    "experiments/round18_q2_audit/notes.md",
    "experiments/round18_q2_audit/run_all.py",
    "experiments/round18_q2_audit/sections.py",
    "tests/test_round18_q2_audit.py",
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
        "claim_count": results["summary"].get("claim_count", 14),
        "evidence_type": (
            "independent exact rational/Q(i)/GF(p) recomputation of target "
            "certificates, symbolic polynomial rank identities, read-only "
            "committed-target snapshot/reconciliation, primitive source quotes "
            "with SHA-256, and component verdict ledger"
        ),
        "parameters": results["parameters"],
        "notes": (
            "Independent Round-18 audit of the three committed proofs of "
            "Q(T_pauli)=2: slice compression + 2x2 orthogonality (q2_proof), "
            "rank-one collinearity + 72-case affine-coset enumeration (q2_adv), "
            "and rank-three compression no-go + GF(3) exhaustive classification "
            "(geometry_compression). All three conclusions, slice normal forms, "
            "rank spectrum {0,2,4}, lower-bound box, finite GF certificates and "
            "relation to committed Q(T_trivial)=2/[2,3] interval are confirmed; "
            "q2_adv's uncommitted-sibling statement is reconciled (targets now "
            "committed); two notation/citation qualifications and open Q~/char-2 "
            "questions are recorded."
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
    print("results_bytes:", manifest["results_bytes"])
    print("results_sha256:", manifest["results_sha256"])
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
