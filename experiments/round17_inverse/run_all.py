"""Deterministic runner for Round-17 Wave-1 lane ``inverse`` (prefix ``R17INV-``).

Usage (from repo root):
    python3 -m experiments.round17_inverse.run_all

Writes ``data/results.json`` (canonical JSON: sorted keys, fixed indentation)
with exact rational / GF(2) certificates and explicit theorem / gap labels.
"""

from __future__ import annotations

import json
from pathlib import Path

from . import core

PROVENANCE_PATHS = [
    "ROUND17_BRIEF.md",
    "LANE_BOARD_ROUND17.md",
    "report_round16.md",
    "GOAL_SPEC.md",
    "sources/round16_findings.md",
    "sources/round16_sources.md",
    "experiments/round16_inverse/notes.md",
    "experiments/round16_invariants/notes.md",
    "experiments/round16_separations/notes.md",
    "experiments/round16_ca_lab/notes.md",
]


def build_results() -> dict:
    return {
        "lane": "round17_inverse",
        "owner": "round17-inverse",
        "round": 17,
        "evidence_conventions": {
            "exact_arithmetic": "fractions.Fraction Gaussian elimination for rational flattening ranks, exact constructions and simplex; packed GF(2) elimination for codes and profiles; no floating point",
            "fields": "Q for tensor amplitudes/ranks/constructions/LP; GF(2) for Boolean codes, matroid connectivity and the 4-party profile scan; declared per section",
            "cost_coordinates": "kept separate: max bond, total bond bits sum_e log_2 D_e, tensor rank R(T) (bus dimension), circuit depth tau (declared causal model only)",
            "causal_bridge": "depth/range bounds are statements inside the declared 1D circuit model; static restriction obstructions are never equated with causal complexity",
            "bounded_claims": "all enumerations are bounded exact certificates; no asymptotic or unbounded statement is inferred",
        },
        "definitions": core.section_definitions(),
        "network_cut_bound": core.section_cut_bound(reps_per_shape=8),
        "exact_geometries": core.section_exact_geometries(),
        "cut_lp_bounds": core.section_cut_lp(),
        "bus_non_tightness": core.section_bus_non_tightness(),
        "communication_costs": core.section_communication_costs(),
        "isospectral_resource_separation": core.section_isospectral_resource(),
        "submodularity_and_profiles": core.section_submodularity_and_profiles(),
        "matroid_catalogue": core.section_matroid_catalogue(),
        "circuit_range_depth": core.section_circuit_range_depth(),
        "geometry_gap": core.section_geometry_gap(),
        "identification_table": core.section_identification_table(),
        "obstructions_and_gaps": core.section_obstructions_and_gaps(),
        "caps": core.CAPS,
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
    cb = results["network_cut_bound"]
    print(f"cut bound: {cb['total_cut_checks']} checks, "
          f"{cb['total_violations']} violations, {cb['tight_cut_checks']} tight")
    eg = results["exact_geometries"]
    print(f"exact geometries: path {eg['path_certificates_ok']}, star {eg['star_certificates_ok']}, "
          f"double-star {eg['double_star_certificates_ok']}")
    iso = results["isospectral_resource_separation"]
    print(f"isospectral separation: identical spectra {iso['identical_complete_labelled_spectra']}, "
          f"bus bits {iso['bus_cost_bits']}")
    sub = results["submodularity_and_profiles"]["field_gf2_exhaustive"]
    print(f"GF(2) 4-party profiles: {sub['distinct_labelled_gf2_profiles']} distinct, "
          f"{sub['profiles_failing_submodularity']} fail rank-normalised submodularity")
    cat = results["matroid_catalogue"]
    print(f"matroid catalogue: identity checks {cat['identity_checks']}, "
          f"violations {cat['identity_violations']}")
    crd = results["circuit_range_depth"]
    print(f"circuit range-depth: all R bounds satisfied {crd['all_R_bounds_satisfied']}")
    gg = results["geometry_gap"]
    print("geometry ranking: " + ", ".join(
        f"{c['tensor']}: path {c['exact_path_memory_cost_bits']} vs star {c['exact_star_cost_bits']}"
        for c in gg["cases"]))


if __name__ == "__main__":
    main()
