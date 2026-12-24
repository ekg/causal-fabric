"""Deterministic runner for the Round-19 lane ``round19_gap``."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core, sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round19_gap"
OWNER = "round19-gap"
ROUND = 19
PREFIX = "R19GAP-"
COMMAND = "python3 -m experiments.round19_gap.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round19_gap.py"

SOURCE_NAMES = [
    "__init__.py",
    "core.py",
    "sections.py",
    "run_all.py",
    "notes.md",
    "claims.tsv",
]

PARAMETERS = {
    "exact_arithmetic": (
        "Python int, fractions.Fraction, GF(2) vectors; log2 costs handled symbolically as exact "
        "rational class-count products or exact rational powers compared by exact integer "
        "exponentiation; no floating point, no RNG, no clock, no third-party library, no sibling "
        "lane import"
    ),
    "field": "Q (exact rationals) and GF(2) (linear subspace certificates)",
    "no_floating_point": True,
    "no_randomness": True,
    "no_sibling_imports": True,
    "caps": sections.CAPS,
    "cost": "total bits sum_e log2 |pi_e| over all declared edges (exact product form prod_e q_e)",
}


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
        "parameters": PARAMETERS,
        "definitions": {**core.definitions_report(), **sections.DEFINITIONS},
        "startup_provenance": sections.STARTUP_PROVENANCE,
        "theorems": sections.THEOREMS,
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "failed_checks": failed,
            "all_checks_passed": len(failed) == 0,
            "claim_count": claim_count(),
        },
    }
    return results


def write_results(results):
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    path = data_dir / "results.json"
    path.write_text(text, encoding="utf-8")
    return path


def build_manifest(results, results_path):
    source_hashes = {}
    for name in SOURCE_NAMES:
        p = LANE_DIR / name
        if p.exists():
            source_hashes[str(p.relative_to(ROOT))] = sha256_file(p)
    test_path = ROOT / "tests" / "test_round19_gap.py"
    if test_path.exists():
        source_hashes[str(test_path.relative_to(ROOT))] = sha256_file(test_path)
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "claim_ids": ["R19GAP-%02d" % i for i in range(1, claim_count() + 1)],
        "claim_count": claim_count(),
        "check_count": results["summary"]["check_count"],
        "evidence_type": (
            "exact finite deterministic partition-network certificates (bounded enumeration of "
            "realizations and relaxations), exact rational LP vertex enumeration, exact integer "
            "profile/clique searches, exact GF(2) subspace certificates for linear message "
            "constructions, analytic proofs of relaxation validity, nonnegativity, tractable "
            "exactness and product additivity, and cited primary-theorem metadata"
        ),
        "parameters": PARAMETERS,
        "notes": (
            "Local relaxations R1 (separator/cut LP), R1+DMB (dominator-meet), R2 "
            "(incidence-decoupled), R4/R4* (pair-agreement averaging with LP/averaging/integrality), "
            "R4c (integer collision bound) and R5 (vertexwise optimum sum) are proved valid lower "
            "bounds; Delta >= 0.  Delta = 0 on chains, trees and diamonds and, with R4c included, on "
            "all declared pairwise-injective rows: the corrected G* optimum is 2048 (repeated "
            "discrete partitions allowed), not 2916; R4*=1458 gives diagnostic log2(2048/1458) and "
            "R4c=2048 closes the gap.  Historical 2916/1-bit claims are preserved as refuted ledger "
            "entries; no unbounded gap is claimed for the standard pairwise model."
        ),
        "notes_file": "notes.md",
        "results_file": "data/results.json",
        "results_sha256": sha256_file(results_path),
        "results_bytes": results_path.stat().st_size,
        "source_sha256": source_hashes,
    }
    path = LANE_DIR / "manifest.json"
    path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def main():
    results = build_results()
    results_path = write_results(results)
    manifest_path = build_manifest(results, results_path)
    print("wrote", results_path.relative_to(ROOT))
    print("wrote", manifest_path.relative_to(ROOT))
    print(
        "checks:",
        results["summary"]["check_count"],
        "failed:",
        results["summary"]["failed_checks"],
    )
    if results["summary"]["failed_checks"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
