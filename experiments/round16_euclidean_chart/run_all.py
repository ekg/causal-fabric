"""Deterministic runner for the Round-16 A3 Euclidean-chart lane.

Usage (from repo root):
    python3 -m experiments.round16_euclidean_chart.run_all

Writes data/results.json with canonical JSON (sorted keys, fixed indentation)
containing exact rational/quadratic evidence plus explicitly labelled
numerical quadrature support.
"""

from __future__ import annotations

import json
from pathlib import Path

from . import core

PROVENANCE_PATHS = [
    "ROUND16_BRIEF.md",
    "LANE_BOARD_ROUND16.md",
    "BRIEF.md",
    "sources.md",
    "sources/lane4_findings.md",
    "sources/lane4_sources.md",
    "sources/round3_sources.md",
    "experiments/geometry/notes.md",
    "experiments/geometry/round2_notes.md",
]


def build_results() -> dict:
    return {
        "lane": "round16_euclidean_chart",
        "owner": "round16-euclidean-chart",
        "round": 16,
        "evidence_conventions": {
            "exact_arithmetic": "fractions.Fraction and exact Q(sqrt(3)) (Quad3)",
            "numerical_evidence_label": "numerically supported only (quadrature; not a certificate)",
            "field": "tensor amplitude checks over Q; geometry over R^d (finite-dimensional Euclidean)",
            "source_conditionality": "Euclidean Theorem 1.1/1.2/5.3 and tripod contact are cited source statements; all our algebraic verifications are conditional on those axioms and labelled accordingly",
        },
        "definitions_and_basic_theory": core.mean_width_basic_section(),
        "numerical_support_quadrature": core.numerical_quadrature_section(),
        "normal_form_and_null_direction": core.normal_form_identity_checks(),
        "blindness_criterion": core.blindness_criterion_checks(),
        "calibration_pair": core.calibration_pair_checks(),
        "calibration_cut_spectrum": core.calibration_cut_spectrum_checks(),
        "shared_label_products": core.shared_label_linearity_checks(),
        "four_party_rectangle": core.four_party_rectangle_checks(),
        "tripod_contact": core.tripod_section(),
        "triangle_extraction": core.triangle_extraction_checks(),
        "incremental_copying_gap": core.incremental_copying_gap_section(),
        "cut_integral": core.cut_integral_section(),
        "convexity_obstruction": core.convexity_obstruction_section(),
        "caps": core.caps(),
        "provenance_sha256": core.provenance_hashes(PROVENANCE_PATHS),
    }


def main() -> None:
    out_dir = Path(__file__).resolve().parent / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    results = build_results()
    out_path = out_dir / "results.json"
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    out_path.write_text(text, encoding="utf-8")
    print(f"wrote {out_path} ({len(text.encode('utf-8'))} bytes)")
    print(f"normal_form grid checks: {results['normal_form_and_null_direction']['grid_checks']}")
    print(f"calibration pair all prices equal: {results['calibration_pair']['all_prices_equal']}")
    print(f"cut integral direct-sum additive: {results['cut_integral']['direct_sum_obstruction']['additive']}")
    print(f"triangle extraction all exact equal: {results['triangle_extraction']['all_exact_equal']}")
    print(f"convexity obstruction ordering: {results['convexity_obstruction']['equilateral_values']['ordering_exact']}")


if __name__ == "__main__":
    main()
