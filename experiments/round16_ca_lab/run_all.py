"""Deterministic runner for the Round-16 B1 ca-lab lane.

Usage (from repo root):
    python3 -m experiments.round16_ca_lab.run_all

Writes data/results.json with canonical JSON (sorted keys, fixed indentation)
containing all exact certificates, bounded screens and provenance hashes.
"""

from __future__ import annotations

import json
from pathlib import Path

from . import core

PROVENANCE_PATHS = [
    "ROUND16_BRIEF.md",
    "LANE_BOARD_ROUND16.md",
    "context.md",
    "sources/round16_findings.md",
    "sources/round16_claims.tsv",
    "sources/round16_sources.md",
    "experiments/round16_tensor_foundations/notes.md",
    "experiments/round16_tensor_foundations/data/results.json",
    "experiments/round16_euclidean_chart/notes.md",
    "experiments/round16_euclidean_chart/data/results.json",
    "experiments/round16_arithmetic_geom/notes.md",
    "experiments/round16_arithmetic_geom/data/results.json",
    "experiments/geometry/notes.md",
    "experiments/ring_atlas/notes.md",
]


def build_results() -> dict:
    return {
        "lane": "round16_ca_lab",
        "owner": "round16-ca-lab",
        "round": 16,
        "conventions": core.conventions_section(),
        "linear_algebra_sanity": core.linear_algebra_sanity_section(),
        "tensor_constructions": core.tensor_construction_section(),
        "theorem_linear_cut_formula": core.linear_cut_formula_section(),
        "theorem_locality_bound": core.locality_bound_section(),
        "calibration_family": core.calibration_family_section(),
        "no_go_spectral_collapse": core.no_go_collapse_section(),
        "frames": core.frames_section(),
        "open_spacetime_boundary_tensors": core.open_spacetime_section(),
        "field_separation": core.field_separation_section(),
        "mpo_baseline": core.mpo_baseline_section(),
        "provenance_sha256": core.provenance_hashes(PROVENANCE_PATHS),
    }


def main() -> None:
    out_dir = Path(__file__).resolve().parent / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    results = build_results()
    out_path = out_dir / "results.json"
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    out_path.write_text(text, encoding="utf-8")
    lcf = results["theorem_linear_cut_formula"]
    loc = results["theorem_locality_bound"]
    cal = results["calibration_family"]
    sep = results["field_separation"]
    print(f"wrote {out_path} ({len(text.encode('utf-8'))} bytes)")
    print(f"linear cut formula: cuts={lcf['cuts_checked']} mismatches={lcf['mismatches_rank_Q']}/{lcf['mismatches_rank_GF2']} all={lcf['all_checks_pass']}")
    print(f"locality bound: cuts={loc['bound_cuts_checked']} violations={loc['bound_violations']} all={loc['all_checks_pass']}")
    print(f"calibration family all match: {cal['all_match_expected_family']}; Euclidean pair equal: {cal['calibration_pair_euclidean_prices_equal_all_t_triples']}")
    print(f"field separation any witness strict: {sep['any_witness_strict']}")
    print(f"frames all orbits equal: {results['frames']['all_orbit_checks_pass']}")
    print(f"open spacetime all checks pass: {results['open_spacetime_boundary_tensors']['all_checks_pass']}")


if __name__ == "__main__":
    main()
