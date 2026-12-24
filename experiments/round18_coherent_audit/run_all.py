"""Deterministic runner for Round-18 audit lane `round18_coherent_audit`.

Usage:
    python3 -m experiments.round18_coherent_audit.run_all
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
    "experiments/round18_coherent_audit/__init__.py",
    "experiments/round18_coherent_audit/claims.tsv",
    "experiments/round18_coherent_audit/core.py",
    "experiments/round18_coherent_audit/notes.md",
    "experiments/round18_coherent_audit/run_all.py",
    "experiments/round18_coherent_audit/sections.py",
    "tests/test_round18_coherent_audit.py",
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


def claim_count():
    p = ROOT / "experiments/round18_coherent_audit/claims.tsv"
    return max(0, len(p.read_text().splitlines()) - 1)


def build_manifest(results_bytes, results, sources):
    return {
        "lane": results["lane"],
        "owner": results["owner"],
        "round": results["round"],
        "prefix": results["prefix"],
        "base_commit": results["base_commit"],
        "command": results["command"],
        "test_command": results["test_command"],
        "notes_file": "notes.md",
        "results_file": "data/results.json",
        "results_sha256": hashlib.sha256(results_bytes).hexdigest(),
        "results_bytes": len(results_bytes),
        "source_sha256": sources,
        "check_count": results["summary"]["check_count"],
        "claim_count": claim_count(),
        "evidence_type": (
            "independent exact rational recomputation of committed certificates, "
            "exact counterexample to a proof lemma, read-only committed-target "
            "snapshot/reconciliation, primary-source search verification, "
            "verdict ledger and discrepancy register"
        ),
        "parameters": results["parameters"],
        "notes": (
            "Independent Round-18 audit of round18_coherent_obstruction (R18COBS-) "
            "and round18_coherent_construction (R18CCOH-). Obstruction lane "
            "targets, contraction/KMZ20 n=2 Pauli obstruction 12<13, cut "
            "profiles and class-K minimum 4^n are confirmed; the construction "
            "lane's Theorem 1 forward proof lemma span{u_c}=D_r is refuted by an "
            "exact Mat_2 x Mat_2 counterexample, its converse is verified, and "
            "Theorem 2 is open because its proof depends on the invalid step; "
            "all construction upper bounds/exact equalities are therefore "
            "conditional, while its lower-bound certificates and non-tightness "
            "are confirmed. Discrepancies D1-D8 (including the R18COBS-12/13 vs "
            "R18CCOH-04/05 sibling contradiction and R18COBS-06 class-K wording) "
            "are recorded."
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
    s = results["summary"]
    print("lane:", results["lane"])
    print("checks:", s["check_count"], "passed:", s["checks_passed"],
          "failed:", s["checks_failed"], "all_passed:", s["all_checks_passed"])
    if s["checks_failed"]:
        for c in results["checks"]:
            if not c["ok"]:
                print("FAILED CHECK:", c["name"], "-", c["detail"])
    print("verdict_counts:", s["verdict_counts"])
    print("results_bytes:", manifest["results_bytes"])
    print("results_sha256:", manifest["results_sha256"])
    if s["checks_failed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
