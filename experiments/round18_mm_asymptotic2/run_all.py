"""Deterministic runner for Round-18 Wave-10 lane `round18_mm_asymptotic2`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_mm_asymptotic2"
OWNER = "round18-mm-asymptotic2"
ROUND = 18
PREFIX = "R18MMAS2-"
COMMAND = "python3 -m experiments.round18_mm_asymptotic2.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_mm_asymptotic2.py"

SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py",
                "notes.md", "claims.tsv"]

PARAMETERS = {
    "exact_arithmetic": "Python integers and fractions.Fraction, plus an exact "
                        "Gaussian-rational Q(i) pair class for the Q_8 "
                        "2-dimensional quaternionic representation; no floats, "
                        "no RNG, no clock, no third-party libraries, no sibling imports",
    "field": "Q for finite profiles, flatness, group/cocycle and Wedderburn "
             "certificates; C for KMZ Theorem 3 border-subrank/geometric-rank "
             "values (over Q only Q <= Qbar_Q <= GR_C); asymptotic spectral "
             "statements over C via cited theorems",
    "no_floating_point": True,
    "no_randomness": True,
    "no_sibling_imports": True,
    "caps": {
        "group_orders_max": 16,
        "record_count": 11,
        "declared_group_cocycle_records": 11,
        "rectangular_formats": 64,
        "rectangular_dim_bound": 4,
        "power_sandwich_k_max": 4,
        "max_exact_matrix_side_gram": 16,
        "max_flattening_matrix_entries": 16 * 256,
        "no_enumeration_over_120s": True,
        "note": "bounded exact computations certify finite identities, profiles "
                "and powers k<=4 only; every asymptotic statement is a symbolic "
                "proof in notes.md or an explicitly cited primary theorem",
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
    test_path = ROOT / "tests" / "test_round18_mm_asymptotic2.py"
    if test_path.exists():
        source_sha["tests/test_round18_mm_asymptotic2.py"] = sha256_file(test_path)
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
            "exact rational Wedderburn/projective-representation certificates for "
            "11 group/cocycle records, exact group/cocycle axioms, exact "
            "flattening ranks/Gram flatness and group-tensor tensor-product "
            "identities, exact Strassen 7-term rank certificate, exact KMZ "
            "border/geometric-rank arithmetic, exact polynomial threshold checks "
            "in x=2^omega, and cited primary theorems with versions/URLs/theorem numbers"
        ),
        "notes_file": "notes.md",
        "parameters": PARAMETERS,
        "notes": (
            "Exact asymptotic endpoint formulas for twisted group-algebra tensors "
            "(Q~=|G|, R~=sum n_i^omega, powers and product groups), exact rank "
            "records for algebras with only 1- and 2-dimensional Wedderburn blocks, "
            "exact C-border-subrank and geometric-rank formula sum ceil(3n_i^2/4) "
            "with strict gap chain Q<=Qbar<Q~ for noncommutative blocks, exact "
            "asymptotic geometric-rank rates, unconditional order-16 matched chain "
            "C^16 <~ M_2^{oplus 4} <~ M_4, and a scoped padding correction showing "
            "Q~(padded tensor)=1 (sibling Theorem 8 endpoint values [4,2^omega] "
            "should read [1,2^omega]); no proof of omega>2."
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
