"""Deterministic runner for Round-16 Stage-B lane B3 (``inverse``).

Usage (from repo root):
    python3 -m experiments.round16_inverse.run_all

Writes data/results.json (canonical JSON: sorted keys, fixed indentation)
containing exact GF(2)/rational evidence and explicit theorem/gap labels.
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
    "sources/round16_findings.md",
    "sources/round16_sources.md",
    "sources/lane4_sources.md",
    "sources/round3_sources.md",
    "experiments/geometry/notes.md",
    "experiments/geometry/round2_notes.md",
    "experiments/matroids/notes.md",
    "experiments/round16_tensor_foundations/notes.md",
    "experiments/round16_euclidean_chart/notes.md",
]


def build_results() -> dict:
    return {
        "lane": "round16_inverse",
        "owner": "round16-inverse",
        "round": 16,
        "evidence_conventions": {
            "exact_arithmetic": "GF(2) packed elimination; fractions.Fraction; exact integer Gram/hyperdeterminant",
            "field": "Boolean support over GF(2) kept distinct from Q tensor amplitudes/flattening ranks",
            "gauge": "G_GL = local invertible linear maps (invariant: flattening ranks and spectral points); G_U = local unitaries (invariant: Schmidt spectra/entropies)",
            "bounded_claims": "enumeration/orbit/graph/CA scans are exact finite certificates only; no asymptotic/unbounded claim inferred",
        },
        "definitions": core.section_definitions(),
        "flat_spectrum_and_connectivity": core.section_flat_spectrum_and_connectivity(),
        "gauge_invariance": core.section_gauge_invariance(),
        "cut_rank_insufficiency": core.section_cut_rank_insufficiency(),
        "boolean_matroid_reconstruction": core.section_boolean_matroid_reconstruction(),
        "graph_reconstruction": core.section_graph_reconstruction(),
        "ca_boundary_geometry": core.section_ca_boundary_geometry(),
        "price_reconstruction": core.section_price_reconstruction(),
        "identification_table": core.section_identification_table(),
        "obstructions_and_gaps": core.section_obstructions_and_gaps(),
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
    print(f"flat-spectrum certificates all flat: "
          f"{results['flat_spectrum_and_connectivity']['all_certificates_flat']}")
    print(f"GHZ_3 vs W_3 all cut ranks equal: "
          f"{results['cut_rank_insufficiency']['all_cut_ranks_equal']}")
    print(f"labeled matroid reconstruction exact (n=4,5,6): "
          f"{all(v['all_codes_reconstructed_exactly'] for v in results['boolean_matroid_reconstruction']['reconstruction_algorithm_checks'].values())}")
    print(f"graph reconstruction exact: "
          f"{all(v['all_reconstructed_exactly'] for v in results['graph_reconstruction']['simple_graph_checks'].values())}")
    print(f"CA calibration party ambiguity (g 90 vs 102): "
          f"{results['ca_boundary_geometry']['t1_ring_N3']['90']['bfg']['g']} vs "
          f"{results['ca_boundary_geometry']['t1_ring_N3']['102']['bfg']['g']}")
    print(f"price tripod separates: {results['price_reconstruction']['all_tripod_separate']}")


if __name__ == "__main__":
    main()
