"""Deterministic runner for the Round-20 lane ``round20_graph_theory``."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core, sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round20_graph_theory"
OWNER = "round20-graph-theory"
ROUND = 20
PREFIX = "R20GT-"
COMMAND = "python3 -m experiments.round20_graph_theory.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round20_graph_theory.py"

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
        "Python int only; log2 costs represented symbolically as a + b*log2(3) with exact "
        "integer exponent comparison (3^b vs 2^c); all products and bounds are exact integers. "
        "No floats, no RNG, no clock, no third-party library, no sibling-lane import."
    ),
    "field": "Z (exact integer products) and symbolic log2(3) comparisons via integer exponentiation",
    "no_floating_point": True,
    "no_randomness": True,
    "no_sibling_imports": True,
    "caps": sections.CAPS,
    "cost": "exact integer product P = prod_v q(pi_v); bit cost log2 P = sum_v log2 q(pi_v)",
    "graph_model": "finite simple undirected graphs; loops excluded; isolated vertices and constants allowed",
    "obstruction_basis": (
        "six unordered input pairs; collision sets of partitions of a four-element set; "
        "disjointness on graph edges; 3 complementary perfect matchings"
    ),
}


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    return sha256_bytes(path.read_bytes())


def claim_count():
    path = LANE_DIR / "claims.tsv"
    if not path.exists():
        return 0
    lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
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
        "definitions": sections.DEFINITIONS,
        "provenance": sections.PROVENANCE,
        "theorems": sections.THEOREMS,
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "failed_checks": failed,
            "all_checks_passed": len(failed) == 0,
            "claim_count": claim_count(),
            "check_names": [c["name"] for c in checks],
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
        path = LANE_DIR / name
        if path.exists():
            source_hashes[str(path.relative_to(ROOT))] = sha256_file(path)
    test_path = ROOT / "tests" / "test_round20_graph_theory.py"
    if test_path.exists():
        source_hashes[str(test_path.relative_to(ROOT))] = sha256_file(test_path)
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "claim_ids": [PREFIX + "%02d" % i for i in range(1, claim_count() + 1)],
        "claim_count": claim_count(),
        "check_count": results["summary"]["check_count"],
        "evidence_type": (
            "exact int/symbolic certificates: exhaustive 15-state partition/collision catalogue, "
            "branch-and-bound and brute-force exact optimisation on all 52 unlabeled graphs with "
            "1..5 vertices, exact tree/cycle DP, collision-budget integer program, exact "
            "3-colourability and binary-cap backtracking, Mycielski/Grotzsch certificates, and "
            "analytic proofs recorded in notes.md"
        ),
        "parameters": PARAMETERS,
        "notes": (
            "Proved: weighted pointwise inequality, collision-alpha bound 2|V|-3 alpha(H) "
            "(candidate true), equality characterization, sharp collision-budget relaxation and "
            "its converse refutation (C4), exact bipartite/cycle/complete formulas, component "
            "factorization, binary cap iff 3-colourability, homomorphism/OA connection, "
            "Grotzsch/Mycielski local-vs-global separation. Open: general exact P*(H), "
            "unbalanced elimination conjecture, scalable high-girth (girth>=5) construction."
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
