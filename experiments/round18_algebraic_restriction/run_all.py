"""Deterministic runner for the Round-18 lane ``round18_algebraic_restriction``."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_algebraic_restriction"
OWNER = "round18-algebraic-restriction"
ROUND = 18
PREFIX = "R18AR-"
COMMAND = "python3 -m experiments.round18_algebraic_restriction.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_algebraic_restriction.py"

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
        "Python int and fractions.Fraction over Q; Q(i) and Q(zeta_3) as exact "
        "pairs of Fractions; no floating point, no RNG, no clock, no third-party "
        "library, no sibling-lane import"
    ),
    "field": (
        "Q / Q(i) / Q(zeta_3) exact finite certificates; asymptotic restriction "
        "and spectral-point statements over C via cited CVZ/Frobenius theorems"
    ),
    "no_floating_point": True,
    "no_randomness": True,
    "no_sibling_imports": True,
    "caps": {
        "records": 12,
        "orders": [4, 8, 9, 16],
        "max_support_n1": 256,
        "labelled_cuts_all": 14,
        "gram_block_max_size": 16,
        "pt_direct_max_matrix_dim": 64,
        "pt_abelian_blocks_max": 16,
        "pt_charpoly_max_degree": 16,
        "det_probe_vectors_per_record": 5,
        "cocycle_enumeration_f2_2_free_bits": 9,
        "cocycle_count_f2_2": 16,
        "power2_check_support": 256,
        "note": "bounded exact computations certify finite facts only; no finite cap is promoted to an asymptotic theorem",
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
    test_path = ROOT / "tests" / "test_round18_algebraic_restriction.py"
    if test_path.exists():
        source_sha["tests/test_round18_algebraic_restriction.py"] = sha256_file(test_path)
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
            "exact Q/Q(i)/Q(zeta_3) group/cocycle and labelled cut-profile certificates; "
            "partial-transpose rank/charpoly certificates and explicit GL non-invariance filter; "
            "slice-space determinant Frobenius/Wedderburn identities and exact irreducible-factor "
            "pattern certificates; tensor-power/Gram invariants; directed degeneration obstructions; "
            "Fourier gauge-dependence and class-K blindness ledgers; cited primary theorems with "
            "exact versions/URLs/theorem labels"
        ),
        "notes_file": "notes.md",
        "parameters": PARAMETERS,
        "notes": (
            "Matched-profile 4-party group-basis tensors T_{G,alpha} have identical complete "
            "labelled flat profiles, exact R=R~=d^2 and identical constructive CVZ spectral values. "
            "The slice-space determinant factor pattern is a genuine GL^4 invariant (not relying "
            "on balanced rigidity) and separates all 11 PT-separated pairs at n=1 and 10 pairs for "
            "all tensor powers; standard asymptotic restriction with n+o(n) copies remains open. "
            "An exact counterexample refutes the sibling balanced-rigidity lemma; PT rank is "
            "LU-only and not GL-invariant."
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
