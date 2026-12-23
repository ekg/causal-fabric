"""Deterministic runner for the Round-18 lane `round18_geometry_compression`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_geometry_compression"
OWNER = "round18-geometry-compression"
ROUND = 18
PREFIX = "R18COMP-"
COMMAND = "python3 -m experiments.round18_geometry_compression.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_geometry_compression.py"

SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py",
                "notes.md", "claims.tsv"]

PARAMETERS = {
    "exact_arithmetic": (
        "int and fractions.Fraction over Q; modular arithmetic over GF(3), "
        "GF(5), GF(7); no floats, no RNG, no wall clock, no sibling imports"
    ),
    "field": (
        "Q exact rational identities and certificates; GF(3), GF(5), GF(7) "
        "finite classifications; asymptotic/spectral statements over C via "
        "cited theorems"
    ),
    "no_floating_point": True,
    "no_randomness": True,
    "no_sibling_imports": True,
    "caps": {
        "compression_gf3_pairs_checked": 1600,
        "compression_gf3_kernel_lines": 40,
        "m2_subspaces_gf3_nonzero": 211,
        "m2_subspaces_gf3_total": 212,
        "rank_distribution_fields": [3, 5, 7],
        "minor_constraint_fields": [3, 5],
        "contraction_identity_pairs_per_space": 6561,
        "rational_negative_control_coefficient_tuples_cap": 6561,
        "eval_matroid_catalog_spaces": 6,
        "rank_generating_brute_models": 2,
        "note": "bounded exact computations certify finite facts only",
    },
}


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def claim_count() -> int:
    p = LANE_DIR / "claims.tsv"
    if not p.exists():
        return 0
    lines = [ln for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return max(0, len(lines) - 1)


def build_results() -> dict:
    body = sections.build_all()
    return {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "parameters": PARAMETERS,
        **body,
    }


def write_results_and_manifest(results: dict):
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    blob = (json.dumps(results, sort_keys=True, indent=2) + "\n").encode("utf-8")
    (data_dir / "results.json").write_bytes(blob)
    results_sha = sha256_bytes(blob)
    source_sha = {}
    for name in SOURCE_NAMES:
        p = LANE_DIR / name
        if p.exists():
            source_sha[str((REL_DIR / name).as_posix())] = sha256_file(p)
    test_path = ROOT / "tests" / "test_round18_geometry_compression.py"
    if test_path.exists():
        source_sha["tests/test_round18_geometry_compression.py"] = sha256_file(test_path)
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
        "check_count": results["summary"]["check_count"],
        "claim_count": claim_count(),
        "evidence_type": (
            "exact rational Wedderburn compression and polynomial rank "
            "identities, exhaustive GF(3) compression classification over 1600 "
            "projective classes, exact GF(3)/GF(5)/GF(7) rank-locus and minor "
            "constraint counts, exact matroid contraction and rank generating "
            "polynomial certificates, GF(3) classification of all 211 nonzero "
            "subspaces of M_2, orthogonal-complement and tensor-power "
            "minrank certificates, and primary literature with exact "
            "versions/URLs/theorem numbers"
        ),
        "notes_file": "notes.md",
        "parameters": PARAMETERS,
        "notes": (
            "New slice-space geometry of simultaneous tensor compression: the "
            "T_pauli slice space is wedderburn-compressed over Q to M_2(Q) "
            "(x) I_2 (no rank-1 or rank-3 elements); a rank-three diagonal "
            "compression obstruction is proved (symbolic case proof + "
            "exhaustive 1600-class GF(3) certificate) and gives Q(T_pauli)=2 "
            "exactly (repairing the committed [2,3] open bracket); rank loci, "
            "local-to-global 2x2 minor constraint systems, evaluation "
            "matroids and their slice-hyperplane contractions, rank generating "
            "polynomials, a GF(3) sharp classification of M_2 subspaces, and "
            "the regularized slice-space minrank invariant (separating "
            "A_trivial from A_pauli with identical flattening ranks and Q~=4, "
            "while failing normalization and restriction monotonicity) are "
            "certified exactly; no new spectral point or endpoint separator."
        ),
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main():
    results = build_results()
    manifest = write_results_and_manifest(results)
    print(json.dumps({
        "lane": manifest["lane"],
        "results_bytes": manifest["results_bytes"],
        "results_sha256": manifest["results_sha256"],
        "source_files": len(manifest["source_sha256"]),
        "checks": results["summary"]["check_count"],
        "checks_passed": results["summary"]["checks_passed"],
        "all_checks_passed": results["summary"]["all_checks_passed"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
