"""Deterministic runner for Round-17 Wave-1 lane `foundations`.

Usage (from repo root):
    python3 -m experiments.round17_foundations.run_all

Writes:
  data/results.json   canonical JSON (sorted keys, indent 2)
  manifest.json       canonical manifest with SHA-256 hashes and caps
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round17_foundations"
OWNER = "round17-foundations"
ROUND = 17
PREFIX = "R17FOUND-"
COMMAND = "python3 -m experiments.round17_foundations.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round17_foundations.py"


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def build_results() -> dict:
    return {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "status_labels": {
            "proved": "symbolic proof in notes.md + exact Fraction verification where finite",
            "independently_reproduced": "recomputed independently in this lane from definitions",
            "numerically_supported": "bounded numerical evidence only, never used for a central claim",
            "conjectural": "explicitly open",
            "refuted": "explicit counterexample",
        },
        "conventions": {
            "field": "real plane R^2 convex bodies for geometric-price claims; exact Q/Fraction arithmetic for finite certificates; R^3 only for higher-dimensional obstruction",
            "exact_arithmetic": "fractions.Fraction for all central computations; no randomness, wall clock, or sibling imports",
            "floating_point": "only in fields explicitly named decimal_support*; never used for a central claim",
            "bounded_scan_policy": "finite scans certify only the scanned range; asymptotic/unbounded statements are proved in notes.md",
            "leg_ordering": "3-party tensors use basis |a,b,c>; party-A Gram is sum over (b,c) with rows a; normalized spectrum sums to 1",
            "price_normalization": "W_2(K)=(1/2) perimeter(K)=(1/2) integral h_K dtheta; segment value length; singleton value 0",
        },
        "conjecture_F": core.conjecture_F_checks(),
        "convex_union": core.convex_union_checks(),
        "triangulation": core.triangulation_checks(),
        "hausdorff_continuity": core.hausdorff_checks(),
        "higher_dimensional": core.higher_dim_checks(),
        "d25_correction": core.d25_checks(),
        "entropy_audit": core.entropy_audit(),
        "functional_audit": core.functional_audit(),
        "correction_matrix": core.correction_matrix(),
        "source_audit": core.source_audit(),
        "parameters": {
            "caps": {
                "triangle_family_count": 6,
                "support_directions_per_triangle": 14,
                "convex_union_cases": 8,
                "triangulation_rectangles": 3,
                "d_inequality_scan": "2..64 exact integers (plus first positive up to 199)",
                "d_threshold_table_range": "2..30 exact rational comparisons",
                "entropy_spectrum_computation_d_max": 6,
                "entropy_factorisation_check_d_max": 30,
                "higher_dim_obstruction": "one explicit regular tetrahedron in R^3",
                "note": "bounded checks are supporting certificates only; all unbounded statements are proved symbolically in notes.md",
            },
            "exact_arithmetic": "fractions.Fraction",
            "no_randomness": True,
        },
    }


def write_results_and_manifest(results: dict):
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    blob = (json.dumps(results, sort_keys=True, indent=2) + "\n").encode("utf-8")
    results_path = data_dir / "results.json"
    results_path.write_bytes(blob)
    results_sha = sha256_bytes(blob)

    source_files = [
        "__init__.py",
        "core.py",
        "run_all.py",
        "notes.md",
        "claims.tsv",
    ]
    source_sha = {}
    for name in source_files:
        p = LANE_DIR / name
        if p.exists():
            source_sha[str((REL_DIR / name).as_posix())] = sha256_file(p)
    test_path = ROOT / "tests" / "test_round17_foundations.py"
    if test_path.exists():
        source_sha["tests/test_round17_foundations.py"] = sha256_file(test_path)

    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "results_file": "data/results.json",
        "results_sha256": results_sha,
        "results_bytes": len(blob),
        "source_sha256": source_sha,
        "parameters": results["parameters"],
        "notes": "Round-17 Wave-1 lane foundations: step-by-step Conjecture F proof audit (difference body, support identity, convex-union valuation, triangulation, Hausdorff extension), higher-dimensional tetrahedron obstruction, d=25 overclaim correction with actual threshold bounds and d=3 spectral coincidence, entropy correction U_2=(1/3,2/3) entropy log2 3-2/3<1, functional classification/signed-Radon hypothesis audit, exact correction matrix and primary-source novelty audit.",
    }
    manifest_blob = (json.dumps(manifest, sort_keys=True, indent=2) + "\n").encode("utf-8")
    (LANE_DIR / "manifest.json").write_bytes(manifest_blob)
    return results_path, manifest


def main():
    results = build_results()
    path, manifest = write_results_and_manifest(results)
    print(f"wrote {path}")
    print(f"results_sha256={manifest['results_sha256']}")
    print(f"results_bytes={manifest['results_bytes']}")
    print(f"source_files={len(manifest['source_sha256'])}")
    print(f"correction_matrix_entries={results['correction_matrix']['count']}")


if __name__ == "__main__":
    main()
