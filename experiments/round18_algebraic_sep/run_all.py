"""Deterministic runner for the Round-18 lane ``round18_algebraic_sep``."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_algebraic_sep"
OWNER = "round18-algebraic-separation"
ROUND = 18
PREFIX = "R18ALSEP-"
COMMAND = "python3 -m experiments.round18_algebraic_sep.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_algebraic_sep.py"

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
        "Python int and fractions.Fraction over Q; GF(2)/GF(3) bit/residue linear "
        "algebra; Q(zeta_3) as pairs of Fractions; no floating point, no RNG, no clock, "
        "no sibling-lane import"
    ),
    "field": (
        "Q / GF(2) / GF(3) / Q(zeta_3) exact certificates; asymptotic subrank/rank/spectral "
        "statements over C via cited Strassen/CVZ/Kleinberg/Alder-Strassen theorems"
    ),
    "no_floating_point": True,
    "no_randomness": True,
    "no_sibling_imports": True,
    "caps": {
        "groups": ["C4", "F_2^2", "F_2^3", "D_4", "Q_8", "F_2^4", "Z_3^2"],
        "max_4party_support": 256,
        "max_3party_support": 256,
        "labelled_cuts_4party": 14,
        "labelled_cuts_3party": 6,
        "cut_gram_component_block_max_size": 16,
        "pt_direct_matrix_max_dimension": 64,
        "pt_block_size_max": 16,
        "pt_charpoly_max_degree": 16,
        "f2_cocycle_enumeration": {"r2": 16, "r3": 1024, "r4": "rank/kernel only; 2^21 not enumerated"},
        "alternating_forms_enumerated_r4": 64,
        "algebra_matrix_max_size": 4,
        "algebra_center_system_rows_max": 256,
        "fourier_transform_max_label_dimension": 9,
        "monomial_box_exhaustive_max_order": 4,
        "note": "bounded exact computations certify finite facts only; no finite cap is promoted to an unbounded/asymptotic theorem",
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
    test_path = ROOT / "tests" / "test_round18_algebraic_sep.py"
    if test_path.exists():
        source_sha["tests/test_round18_algebraic_sep.py"] = sha256_file(test_path)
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
            "exact Q/GF(2)/GF(3)/Q(zeta_3) group-basis tensor profiles, cut Gram "
            "rank/flatness certificates, partial-transpose rank/charpoly certificates, "
            "twisted group-algebra centre/matrix-representation certificates, cocycle "
            "classification by exact GF(2) linear algebra, Alder-Strassen rank windows, "
            "basis-dependent Fourier diagnostics, exact radical cube-root brackets, "
            "and cited primary theorems with exact versions/URLs/theorem numbers"
        ),
        "notes_file": "notes.md",
        "parameters": PARAMETERS,
        "notes": (
            "Connected balanced 4-party group-basis tensors T_{G,alpha} have identical "
            "complete labelled flat cut profiles [d,d,d^2,d,d^2,d,d] for every finite group "
            "of order d and every unit-modulus cocycle, exact rank/border/asymptotic rank "
            "d^2, and cocycle-independent monomial subrank lower bounds.  The internal "
            "twisted group algebras differ; for finite abelian G the partial transpose rank "
            "is exactly |G|^2/|R| (R the radical of the alternating bicharacter), separating "
            "LU/GL/single-copy restriction classes.  Internal noncommutativity yields exact "
            "single-copy multiplication-rank cost (C^d vs M_2^m etc via Alder-Strassen), but "
            "no measurable asymptotic cost for the 4-party tensors and no class-K spectral "
            "point or geometric-price separator; omega and exotic spectral points remain open."
        ),
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main():
    results = build_results()
    manifest = write_results_and_manifest(results)
    print("lane=%s checks=%d all_ok=%s results_sha256=%s bytes=%d" % (
        LANE,
        results["summary"]["check_count"],
        results["summary"]["all_checks_passed"],
        manifest["results_sha256"],
        manifest["results_bytes"],
    ))
    if not results["summary"]["all_checks_passed"]:
        print("FAILED:", results["summary"]["failed_checks"])
        raise SystemExit(1)


if __name__ == "__main__":
    main()
