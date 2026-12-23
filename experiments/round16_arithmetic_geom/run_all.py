"""Deterministic driver for Round-16 lane A4 ``arithmetic-geom``.

Run from the repository root::

    python3 -m experiments.round16_arithmetic_geom.run_all

Writes ``data/results.json`` and ``manifest.json`` inside this lane directory.
All arithmetic is exact; no floating point, randomness or wall-clock values
enter either output file.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict

from . import core

LANE_DIR = Path(__file__).resolve().parent
ROOT = LANE_DIR.parents[1]
RESULTS_FILE = LANE_DIR / "data/results.json"
MANIFEST_FILE = LANE_DIR / "manifest.json"

SOURCE_FILES = (
    "experiments/round16_arithmetic_geom/__init__.py",
    "experiments/round16_arithmetic_geom/core.py",
    "experiments/round16_arithmetic_geom/run_all.py",
    "experiments/round16_arithmetic_geom/notes.md",
    "experiments/round16_arithmetic_geom/claims.tsv",
    "tests/test_round16_arithmetic_geom.py",
)

PARAMETERS_AND_CAPS = {
    "eca_snf_atlas": {
        "ring_N_steps": [[3, 1], [3, 2], [3, 3], [4, 1]],
        "rules": "all 256 ECA rules",
        "cuts": "all nontrivial leg bipartitions (31 for N=3, 127 for N=4)",
        "matrices_scanned": 7936 * 3 + 32512,
        "party_cut_checks_N6_t2_rules": [90, 102, 170, 30, 110],
    },
    "place_dependent_rank": {
        "quadratic_d_values": [-1, 2, 3],
        "primes_exhaustive_rank_le_2": [2, 3, 5, 7, 11],
        "max_prime_rank1_enumeration": 11,
        "rank1_enumeration_complete": True,
    },
    "coppersmith_winograd": {
        "rank_rows_d_max": 8,
        "gap_threshold_scan_d_max": 64,
    },
    "theorem61_example": {"m_max": 4},
    "group_average": {"d": 2},
    "product_formula": {
        "Q_examples": 5,
        "Zi_examples": 6,
        "function_field_examples": 6,
    },
    "smith_adelic_matrices": {"matrices": 10, "lambda_values": [1, 2, 3, 4]},
}


def serialize_results(results: Dict[str, object]) -> str:
    """Canonical deterministic JSON text (ASCII, sorted keys)."""
    return json.dumps(results, sort_keys=True, indent=1, ensure_ascii=True) + "\n"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def count_claims() -> int:
    path = LANE_DIR / "claims.tsv"
    if not path.exists():
        return 0
    lines = path.read_text(encoding="utf-8").strip().splitlines()
    if not lines:
        return 0
    return max(0, len(lines) - 1)


def collect_source_hashes() -> Dict[str, str]:
    hashes: Dict[str, str] = {}
    for rel in SOURCE_FILES:
        path = ROOT / rel
        if not path.exists():
            raise FileNotFoundError(f"required source file missing: {rel}")
        hashes[rel] = sha256_bytes(path.read_bytes())
    return hashes


def write_results() -> Dict[str, object]:
    results = core.build_results()
    text = serialize_results(results)
    RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_FILE.write_text(text, encoding="utf-8")
    return results


def write_manifest(results: Dict[str, object]) -> Dict[str, object]:
    raw = RESULTS_FILE.read_bytes()
    manifest = {
        "lane": "round16_arithmetic_geom",
        "owner": "round16-arithmetic-geom",
        "round": 16,
        "stage": "A",
        "command": "python3 -m experiments.round16_arithmetic_geom.run_all",
        "test_command": "python3 -m pytest -q tests/test_round16_arithmetic_geom.py",
        "results_file": "data/results.json",
        "results_sha256": sha256_bytes(raw),
        "results_bytes": len(raw),
        "check_count": int(results["check_count"]),
        "check_failures": int(results["check_failures"]),
        "claim_count": count_claims(),
        "claim_file": "claims.tsv",
        "theorem_count": sum(
            len(v) for v in results["theorem_numbers"].values()  # type: ignore[union-attr]
        ),
        "source_sha256": collect_source_hashes(),
        "parameters": PARAMETERS_AND_CAPS,
        "missing_source_files": [],
        "evidence_type": (
            "exact integer/Fraction/F_p/complex-rational arithmetic, exact Smith "
            "normal form, exact planar rational geometry, finite exhaustive scans; "
            "no floating point, no randomness, no wall clock"
        ),
        "primary_sources": results["primary_sources"],
    }
    MANIFEST_FILE.write_text(
        json.dumps(manifest, sort_keys=True, indent=1, ensure_ascii=True) + "\n",
        encoding="utf-8",
    )
    return manifest


def main() -> None:
    results = write_results()
    manifest = write_manifest(results)
    print(
        json.dumps(
            {
                "results_file": str(RESULTS_FILE.relative_to(ROOT)),
                "results_sha256": manifest["results_sha256"],
                "results_bytes": manifest["results_bytes"],
                "check_count": manifest["check_count"],
                "check_failures": manifest["check_failures"],
                "claim_count": manifest["claim_count"],
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
