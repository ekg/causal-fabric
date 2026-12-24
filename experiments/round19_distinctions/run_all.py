"""Deterministic runner for Round-19 lane `round19_distinctions`.

Usage:
    python3 -m experiments.round19_distinctions.run_all
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE = Path(__file__).resolve().parent
RESULTS_PATH = LANE / "data" / "results.json"
MANIFEST_PATH = LANE / "manifest.json"

SOURCE_FILES = [
    "experiments/round19_distinctions/__init__.py",
    "experiments/round19_distinctions/claims.tsv",
    "experiments/round19_distinctions/core.py",
    "experiments/round19_distinctions/notes.md",
    "experiments/round19_distinctions/run_all.py",
    "experiments/round19_distinctions/sections.py",
    "tests/test_round19_distinctions.py",
]


def source_hashes():
    out = {}
    for rel in SOURCE_FILES:
        p = ROOT / rel
        if not p.exists():
            raise FileNotFoundError(rel)
        out[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def claim_ids():
    path = LANE / "claims.tsv"
    with path.open(newline="", encoding="utf-8") as f:
        return [row["id"] for row in csv.DictReader(f, delimiter="\t") if row.get("id")]


def claim_row_count():
    return len(claim_ids())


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
        "claim_count": claim_row_count(),
        "claim_ids": claim_ids(),
        "theorem_count": results["summary"]["theorem_count"],
        "failed_checks": [c["id"] for c in results["checks"] if not c["passed"]],
        "caps": results["caps"],
        "no_floats_no_rng_no_clock_no_sibling_import": True,
        "evidence_type": (
            "exact integer/Fraction finite certificates for interface distinctness, "
            "Myhill-Nerode/distributed-interface quotients, communication complexity, "
            "matroids, causal cuts and non-canonicity counterexamples; bounded caps declared"
        ),
        "parameters": {
            "caps": results["caps"],
            "exact_arithmetic": "int, fractions.Fraction; no floats/RNG/clock/third-party/sibling imports",
        },
    }


def main():
    results = sections.build_results()
    results_bytes = (json.dumps(results, indent=2, sort_keys=True) + "\n").encode("utf-8")
    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_PATH.write_bytes(results_bytes)
    sources = source_hashes()
    manifest = build_manifest(results_bytes, results, sources)
    MANIFEST_PATH.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    summary = results["summary"]
    print(
        f"wrote {RESULTS_PATH} ({len(results_bytes)} bytes); checks "
        f"{summary['checks_passed']}/{summary['check_count']} passed; "
        f"recovered_prior_all_match={summary['recovered_prior_all_match']}"
    )
    if summary["checks_failed"]:
        raise SystemExit("failed checks present")


if __name__ == "__main__":
    main()
