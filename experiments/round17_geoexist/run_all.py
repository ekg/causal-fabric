"""Deterministic runner for Round-17 remediation lane `geoexist`.

Usage (from repo root):
    python3 -m experiments.round17_geoexist.run_all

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
LANE = "round17_geoexist"
OWNER = "round17-geoexist"
ROUND = 17
PREFIX = "R17GEO-"
COMMAND = "python3 -m experiments.round17_geoexist.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round17_geoexist.py"


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def build_results() -> dict:
    body = core.build_all()
    results = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "status_labels": {
            "proved": "symbolic proof in notes.md plus exact arithmetic certificates where finite",
            "independently reproduced": "recomputed independently in this lane from definitions and primary sources",
            "numerically_supported": "not used; all central arithmetic is exact (decimal values only labelled support)",
            "conjectural": "explicitly open / not claimed",
            "refuted": "exact counterexample or contradiction recorded",
        },
        "conventions": {
            "field": "tensor category over C for CVZ quantum functionals; exact finite certificates in Q and Q(sqrt(2)) subset R subset C; entropies symbolic in log_2(rational) with exact integer comparisons",
            "exact_arithmetic": "fractions.Fraction, Q(sqrt(2)), exact Gaussian elimination over Q(sqrt(2)), exact Log2Expr comparisons; no randomness, wall clock, or sibling imports",
            "floating_point": "only fields named decimal_support_only; never used for a central claim",
            "bounded_scan_policy": "bounded scans (rational triangles, integer triples 1..6) are supporting certificates only; universal statements are proved symbolically in notes.md",
            "leg_ordering": "3-party tensors use basis |a,b,c>; party-A Gram is sum over remaining parties; normalized spectrum sums to 1",
            "B_profile": "B(T) = complete labeled bipartition spectra including multiplicities and zero eigenvalues; for 3 parties this is the three single-party marginal spectra plus local dimensions",
            "price_normalization": "Euclidean mean width W(S): singleton 0, segment length, planar triangle half-perimeter (W_3 triangle equals half perimeter); spectral point normalization F_S(Delta_S(2))=2; price = delta(S) log_2 F_S",
            "axiom_scope": "declared finite-metric spectral-space axioms GP1-GP8 (GP8 optional Euclidean mean-width refinement); OpenAI Euclidean preprint is an unverified source record and is not assumed",
        },
        **body,
        "parameters": {
            "caps": {
                "theta_rational_cases": 4,
                "subset_masks_per_theta": 7,
                "deltas_q_checked": "2,3,4",
                "padding_subset_degree_checks": 84,
                "free_semiring_derived_checks": "each base inequality multiplied by each generator plus additivity checks",
                "star_decomposition_triples_explicit_valid": 6,
                "star_decomposition_triples_explicit_invalid": 2,
                "bounded_integer_triangle_scan": "1..6 (156 triangle triples) supporting only",
                "transport_rows": 7,
                "two_party_matrix_cases": 6,
                "balanced_tensors_checked": 6,
                "pair_delta_polytope_vertices_enumerated": 5,
                "matched_pairs_checked": ["D_2 vs U_2=W", "Y_3 vs U_3", "Delta_4 vs M_2", "2GHZ vs 3EPR"],
                "note": "all caps are bounded supporting certificates; universal results are symbolic proofs in notes.md",
            },
            "exact_arithmetic": "Fraction / Q(sqrt(2)) / exact Log2Expr",
            "no_randomness": True,
        },
    }
    return results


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
    test_path = ROOT / "tests" / "test_round17_geoexist.py"
    if test_path.exists():
        source_sha["tests/test_round17_geoexist.py"] = sha256_file(test_path)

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
        "notes": "Round-17 remediation lane geoexist: spectral-space/geometric-price existence construction from CVZ quantum functionals on 3-point triangle/star metrics; exact normalization F^{1/e} analysis; unconditional B-matched separation of D_2 and U_2=W for the CVZ-induced admissible price P_theta (exact via 27<32); realizability criterion, perimeter identity, free semiring obstruction models, two-point uniqueness, balanced blindness, honest scope limits.",
    }
    manifest_path = LANE_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n")
    return manifest


def main():
    results = build_results()
    manifest = write_results_and_manifest(results)
    print(
        json.dumps(
            {
                "lane": manifest["lane"],
                "results_bytes": manifest["results_bytes"],
                "results_sha256": manifest["results_sha256"],
                "source_files": len(manifest["source_sha256"]),
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
