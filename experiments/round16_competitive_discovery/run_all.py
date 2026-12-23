"""Deterministic runner for Round-16 Stage-B lane B5 competitive discovery.

Usage (from repo root):
    python3 -m experiments.round16_competitive_discovery.run_all

Writes ``data/results.json`` and ``manifest.json`` with exact rational /
integer / GF(2) evidence.  No floating point, randomness or sibling imports.
"""

from __future__ import annotations

import json
from pathlib import Path

from . import core

LANE = "round16_competitive_discovery"
OWNER = "round16-competitive-discovery"
LANE_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = LANE_DIR / "manifest.json"
RESULTS_PATH = LANE_DIR / "data" / "results.json"

PROVENANCE_PATHS = [
    "ROUND16_BRIEF.md",
    "LANE_BOARD_ROUND16.md",
    "BRIEF.md",
    "sources.md",
    "sources/round16_findings.md",
    "sources/round16_claims.tsv",
    "experiments/round16_tensor_foundations/notes.md",
    "experiments/round16_euclidean_chart/notes.md",
    "experiments/geometry/notes.md",
    "experiments/geometry/round2_notes.md",
]

OWNED_SOURCE_PATHS = [
    "experiments/round16_competitive_discovery/__init__.py",
    "experiments/round16_competitive_discovery/core.py",
    "experiments/round16_competitive_discovery/run_all.py",
    "experiments/round16_competitive_discovery/notes.md",
    "experiments/round16_competitive_discovery/claims.tsv",
    "tests/test_round16_competitive_discovery.py",
]


def build_results() -> dict:
    cfgs = core.configurations()
    return {
        "lane": LANE,
        "owner": OWNER,
        "round": 16,
        "title": "Cut decomposition of Euclidean mean-width prices on shared-label tensor products",
        "evidence_conventions": {
            "exact_arithmetic": "fractions.Fraction for geometry and prices; integer GF(2) elimination for linear CA and matroid cut ranks",
            "field": "geometry over R^d (finite-dimensional Euclidean, exact rational coordinates); tensor amplitudes in the shared-label class over Q/C; linear CA over GF(2)",
            "asymptotic_status": "the reflection and cut-decomposition theorems are universal algebraic/probabilistic identities proved in notes.md; finite exact checks only support them and never prove asymptotic claims",
            "source_conditionality": "Euclidean Theorem 1.1/5.3 and the tripod contact value D(1,1,1)=8/3 are cited source/preprint statements; tripod algebra is conditional on that contact value",
        },
        "pointwise_identities": core.pointwise_identity_section(),
        "structural_ranks": core.structural_rank_section(n_max=7),
        "configurations": core.all_configs_section(cfgs),
        "kernel_n5": core.kernel_annihilation_section(cfgs),
        "tensor_prices": core.tensor_price_section(cfgs),
        "tripod_noncut": core.tripod_section(),
        "ca_lab": core.ca_lab_section(),
        "caps": core.caps(),
        "provenance_sha256": core.provenance_hashes(PROVENANCE_PATHS),
    }


def build_manifest(results_text: str, results: dict) -> dict:
    source_sha = {
        rel: core.sha256_file(core.ROOT / rel) for rel in OWNED_SOURCE_PATHS
    }
    return {
        "lane": LANE,
        "owner": OWNER,
        "round": 16,
        "command": "python3 -m experiments.round16_competitive_discovery.run_all",
        "test_command": "python3 -m pytest -q tests/test_round16_competitive_discovery.py",
        "results_file": "data/results.json",
        "results_sha256": core.sha256_file(RESULTS_PATH),
        "results_bytes": len(results_text.encode("utf-8")),
        "source_sha256": source_sha,
        "parameters": {
            "caps": results["caps"],
            "evidence_conventions": results["evidence_conventions"],
        },
        "notes": "Round-16 Stage-B lane B5 independent competitive discovery: exact cut decomposition of Gaussian mean-width prices, tensor-price corollary, no-separation obstruction and tripod non-cut criterion.",
    }


def main() -> None:
    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    results = build_results()
    results_text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    RESULTS_PATH.write_text(results_text, encoding="utf-8")
    manifest = build_manifest(results_text, results)
    MANIFEST_PATH.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(f"wrote {RESULTS_PATH} ({len(results_text.encode('utf-8'))} bytes)")
    print(
        "pointwise vectors checked:",
        results["pointwise_identities"]["total_vectors_checked"],
        "all_pass:",
        results["pointwise_identities"]["all_pass"],
    )
    print(
        "configurations all_ok:",
        results["configurations"]["all_ok"],
        "structural all_ok:",
        results["structural_ranks"]["all_ok"],
    )
    print(
        "matched-cut no separation:",
        all(
            v["all_same_cut_and_price"]
            for v in results["tensor_prices"]["matched_cut_no_separation"].values()
        ),
    )
    print(
        "CA calibration profiles equal:",
        results["ca_lab"]["t1_profiles_equal"],
        "prices equal:",
        results["ca_lab"]["t1_prices_equal"],
    )


if __name__ == "__main__":
    main()
