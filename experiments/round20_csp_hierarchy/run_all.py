"""Deterministic runner for the Round-20 lane ``round20_csp_hierarchy``."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core, sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
LANE = "round20_csp_hierarchy"
OWNER = "round20-csp-hierarchy"
ROUND = 20
PREFIX = "R20CSP-"
COMMAND = "python3 -m experiments.round20_csp_hierarchy.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round20_csp_hierarchy.py"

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
        "Python int, fractions.Fraction, GF(2) bitmask linear algebra; costs are carried as "
        "exact integer class-count products and reported in bits only when the product is an "
        "exact power of two; no floating point, no RNG, no clock, no third-party library, no "
        "sibling lane import"
    ),
    "fields": ["finite integer domains", "Q (exact rationals)", "GF(2) for affine relations"],
    "no_floating_point": True,
    "no_randomness": True,
    "no_sibling_imports": True,
    "caps": sections.CAPS,
    "cost": "total bits log2 prod_e |image(m_e)| over all declared edges (exact product form)",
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
        "definitions": {**core_definitions_report(), **sections.DEFINITIONS},
        "sources": sections.SOURCES,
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


def core_definitions_report():
    return {
        "partition": (
            "canonical restricted-growth tuple over range(n); refinement order p <= q iff "
            "every p-block lies in a q-block; meet = block intersection, join = transitive "
            "closure of the identifications"
        ),
        "bell_numbers_used": {str(n): core.bell(n) for n in range(0, 9)},
        "stirling_second_kind_4": {str(k): core.stirling2(4, k) for k in range(0, 5)},
    }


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
    test_path = ROOT / "tests" / "test_round20_csp_hierarchy.py"
    if test_path.exists():
        source_hashes[str(test_path.relative_to(ROOT))] = sha256_file(test_path)
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "claim_ids": ["R20CSP-%02d" % i for i in range(1, claim_count() + 1)],
        "claim_count": claim_count(),
        "check_count": results["summary"]["check_count"],
        "evidence_type": (
            "exact finite deterministic certificates: bounded exhaustive enumeration of CSP "
            "relation families over a two-element domain, exact hypergraph predicates "
            "(running intersection, join-tree search, GYO reduction, treewidth over all "
            "elimination orders), exact partition-lattice computations with brute-force "
            "cross-checks, exact GF(2) rank and dependency-circuit certificates for affine "
            "relations, exact permutation-group holonomy computations, exact integer "
            "Bell/Stirling counting bounds, and analytic proofs of the join-tree, "
            "adjacent-agreement, width-consistency, canonical-amalgam, holonomy-coboundary "
            "and kernel-universality theorems"
        ),
        "parameters": PARAMETERS,
        "notes": (
            "Positive: every finite behavior is realized by the message-kernel relation "
            "language at exact cost log2 |image(F)| (0 or 1 bit for a CSP indicator), so "
            "arbitrary finite CSPs are simulated with zero declared-cost overhead on the "
            "universe X = the assignment space.  Negative: that universe is exponential "
            "(least universe for all n-variable Boolean relations satisfies Bell(N) >= "
            "2^(2^n); exact N = 3,5,7 for n = 1,2,3), the kernel language distinguishes a "
            "relation only up to complementation, and it is blind to the relation-level "
            "gluing obstruction.  The join-tree theorem under running intersection is proved "
            "and refuted without it (triangle and 4-cycle parity witnesses, exact counts over "
            "4096 families)."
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
