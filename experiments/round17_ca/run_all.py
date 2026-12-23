"""Deterministic runner for Round-17 lane `ca`.

Usage (from repo root):
    python3 -m experiments.round17_ca.run_all

Writes ``data/results.json`` with canonical JSON (sorted keys, sorted
indentation) containing every exact certificate, the bounded screens and the
provenance hashes of the Round-16/17 inputs the lane builds on.
"""

from __future__ import annotations

import json
from pathlib import Path

from . import core

PROVENANCE_PATHS = [
    "ROUND17_BRIEF.md",
    "LANE_BOARD_ROUND17.md",
    "GOAL_SPEC.md",
    "report_round16.md",
    "experiments/round16_ca_lab/notes.md",
    "experiments/round16_ca_lab/data/results.json",
    "experiments/round16_separations/notes.md",
    "experiments/round16_invariants/notes.md",
]


def build_results() -> dict:
    return {
        "lane": "round17_ca",
        "owner": "round17-ca",
        "round": 17,
        "conventions": core.conventions_section(),
        "spectral_determinacy": core.spectral_determinacy_section(),
        "affine_equals_linear_spectra": core.affine_linear_spectra_section(),
        "duality_isospectral": core.duality_isospectral_section(),
        "rule150_periodicity": core.rule150_periodicity_section(),
        "minimal_depth": core.minimal_depth_section(),
        "frobenius_decimation": core.decimation_section(),
        "frame_depth_tradeoff": core.frame_tradeoff_section(),
        "reversible_epr_prices": core.reversible_epr_section(),
        "lambda_classification": core.lambda_classification_section(),
        "all_rule_census": core.all_rule_census_section(),
        "field_separation": core.field_separation_section(),
        "port_regrouping": core.port_regrouping_section(),
        "output_complement": core.output_complement_section(),
        "obstruction_register": core.obstruction_register_section(),
        "provenance_sha256": core.provenance_hashes(PROVENANCE_PATHS),
    }


def main() -> None:
    out_dir = Path(__file__).resolve().parent / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    results = build_results()
    out_path = out_dir / "results.json"
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    out_path.write_text(text, encoding="utf-8")
    sd = results["spectral_determinacy"]
    du = results["duality_isospectral"]
    rp = results["rule150_periodicity"]
    md = results["minimal_depth"]
    dec = results["frobenius_decimation"]
    fr = results["frame_depth_tradeoff"]
    rev = results["reversible_epr_prices"]
    print(f"wrote {out_path} ({len(text.encode('utf-8'))} bytes)")
    print(f"spectral determinacy: cuts={sd['cuts_checked']} "
          f"mismatches(formula/gram/GF2/conn/charpoly)="
          f"{sd['mismatches_rank_Q_vs_formula']}/{sd['mismatches_gram_flat_identity']}"
          f"/{sd['mismatches_rank_GF2']}/{sd['mismatches_matroid_connectivity_identity']}"
          f"/{sd['charpoly_mismatches']} all={sd['all_checks_pass']}")
    print(f"duality isospectral: subspace_cuts={du['subspace_cut_checks']} "
          f"mismatches={du['subspace_mismatches']} all={du['all_checks_pass']}")
    print(f"rule150 periodicity all={rp['all_checks_pass']}")
    print(f"minimal depth all={md['all_checks_pass']}")
    print(f"decimation all={dec['all_checks_pass']}")
    print(f"frame/depth tradeoff all={fr['all_checks_pass']}")
    print(f"reversible EPR prices all={rev['all_checks_pass']}")
    print(f"lambda classification all={results['lambda_classification']['all_checks_pass']}")
    print(f"field separation all={results['field_separation']['all_checks_pass']}")
    print(f"port regrouping all={results['port_regrouping']['all_checks_pass']}")


if __name__ == "__main__":
    main()
