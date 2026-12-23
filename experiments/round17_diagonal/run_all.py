"""Deterministic runner for the Round-17 Wave-1 lane `diagonal`.

Usage (from repo root):
    python3 -m experiments.round17_diagonal.run_all

Writes canonical sorted `data/results.json` (exact arithmetic only) and
`manifest.json` with SHA-256 hashes of results and owned source files.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
RESULTS_FILE = LANE_DIR / "data" / "results.json"
MANIFEST_FILE = LANE_DIR / "manifest.json"

OWNED_SOURCE_PATHS = [
    "experiments/round17_diagonal/__init__.py",
    "experiments/round17_diagonal/core.py",
    "experiments/round17_diagonal/run_all.py",
    "experiments/round17_diagonal/notes.md",
    "experiments/round17_diagonal/claims.tsv",
    "tests/test_round17_diagonal.py",
]

PROVENANCE_PATHS = [
    "ROUND17_BRIEF.md",
    "LANE_BOARD_ROUND17.md",
    "report_round16.md",
    "GOAL_SPEC.md",
    "sources/round16_sources.md",
    "sources/round16_findings.md",
    "experiments/round16_separations/notes.md",
    "experiments/round16_separations/claims.tsv",
    "experiments/round16_tensor_foundations/notes.md",
    "experiments/round16_euclidean_chart/notes.md",
    "experiments/round16_arithmetic_geom/notes.md",
]

PARAMETERS = {
    "lane": "round17_diagonal",
    "owner": "round17-diagonal",
    "round": 17,
    "stage": "wave-1",
    "exact_arithmetic": (
        "int, fractions.Fraction, exact multiquadratic radical field "
        "Q(sqrt(squarefree integers)); no floating point, no randomness, no wall clock"
    ),
    "caps": {
        "tiny_d_samples": [2, 3, 4, 5, 25],
        "threshold_scan_d_range": [2, 64],
        "rank_and_gram_d_max": 25,
        "tensor_power_samples": [[2, 2], [2, 3], [3, 2], [4, 2]],
        "d25_power_t_max": 3,
        "symmetric_constraint_scan_d_range": [2, 40],
    },
    "note": (
        "bounded exact computation supports proofs only; it never proves an "
        "asymptotic or all-n statement"
    ),
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def count_claims(path: Path) -> int:
    lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return max(0, len(lines) - 1)


def main() -> None:
    results = core.run_core()
    results["parameters"] = PARAMETERS
    results["provenance_sha256"] = {
        rel: sha256_file(ROOT / rel) for rel in PROVENANCE_PATHS if (ROOT / rel).exists()
    }
    # canonical deterministic JSON
    data = json.dumps(results, indent=2, sort_keys=True) + "\n"
    RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_FILE.write_text(data, encoding="utf-8")
    results_bytes = RESULTS_FILE.stat().st_size
    results_sha = sha256_file(RESULTS_FILE)
    source_hashes = {}
    for rel in OWNED_SOURCE_PATHS:
        path = ROOT / rel
        if path.exists():
            source_hashes[rel] = sha256_file(path)
    manifest = {
        "lane": "round17_diagonal",
        "owner": "round17-diagonal",
        "round": 17,
        "stage": "wave-1",
        "command": "python3 -m experiments.round17_diagonal.run_all",
        "test_command": "python3 -m pytest -q tests/test_round17_diagonal.py",
        "results_file": "data/results.json",
        "results_sha256": results_sha,
        "results_bytes": results_bytes,
        "source_sha256": source_hashes,
        "parameters": PARAMETERS,
        "claim_count": count_claims(LANE_DIR / "claims.tsv")
        if (LANE_DIR / "claims.tsv").exists() else 0,
        "evidence_type": (
            "exact int/Fraction/multiquadratic radical arithmetic and symbolic "
            "polynomial identities; no floating point, no randomness, no wall clock"
        ),
        "check_count": results["check_count"],
        "check_failures": results["check_failures"],
    }
    MANIFEST_FILE.write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n",
                             encoding="utf-8")
    print("lane round17_diagonal: checks=%d failures=%d results_bytes=%d results_sha256=%s"
          % (results["check_count"], results["check_failures"], results_bytes, results_sha))


if __name__ == "__main__":
    main()
