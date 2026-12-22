"""Run the Round-9 Rule-110 object-discovery lane; write results + manifest."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict

from . import discovery, transducer

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SOURCE_FILES = [
    "experiments/round9_object_rule110/__init__.py",
    "experiments/round9_object_rule110/rules.py",
    "experiments/round9_object_rule110/discovery.py",
    "experiments/round9_object_rule110/transducer.py",
    "experiments/round9_object_rule110/run_all.py",
    "experiments/round9_object_rule110/notes.md",
    "experiments/round9_object_rule110/claims.tsv",
    "tests/test_round9_object_rule110.py",
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def collect() -> Dict:
    joint = discovery.joint_analysis()
    bg = joint["background_report"]
    gl = joint["glider_report"]
    cert = joint["certificate"]
    analyses = transducer.object_transducer_analyses(cert)
    narrow = transducer.narrow_window_table(cert)
    pair_costs = transducer.block_pair_alternative_costs(
        cert, joint["valid_block_pairs"]["valid_pairs"]
    )
    neg = transducer.negative_controls(
        110, bg["background"], gl, cert
    )

    alternatives = {
        "window_width_scan_full_quotients": analyses["width_scan_full_quotients"],
        "narrow_window_leakage": narrow,
        "block_pair_alternatives": pair_costs,
        "valid_block_pairs_grid": joint["valid_block_pairs"],
        "frame_velocity_table": joint["frame_width_table"],
        "species_alternatives": [
            {
                "q": row["q"],
                "d": row["d"],
                "phase_locked": row["phase_locked"],
                "window_width": row["window_width"],
                "width_method": row["width_method"],
                "width_witness": row["width_witness"],
                "defect_sizes_by_phase": row["defect_sizes_by_phase"],
                "defect_spans_by_phase": row["defect_spans_by_phase"],
                "occurrences": row["occurrences"],
                "first_hit": row["first_hit"],
                "canonical_shape_cycle": row["canonical_shape_cycle"],
            }
            for row in joint["species_widths"]
        ],
        "selected_species": joint["selected_species"],
    }

    model = {
        "rule_convention": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1; Rule 110 = 110",
        "ring_boundary": "synchronous radius-one ring, cell i neighbours i-1 and i+1 mod n",
        "bit_encoding": "cell i = bit i of an integer; cell 0 leftmost; shift_s[i] = x[i-s]",
        "moving_frame_block_map": "Y_k[j] = X_{k*q}[a_0 + d*k + j]; G(Y)[j] = F_R^q(Y)[j + d]",
        "block_transducer_state": "x in {0,1}^w window contents at block time k",
        "block_transducer_input": (
            "u_L = Y[-n_L..-1], n_L = max(0, q-d); u_R = Y[w..w+n_R-1], n_R = max(0, q+d); "
            "total 2*q bits; transition delta(x,u) = shrink_row(u_L + x + u_R, rule, q)"
        ),
        "block_transducer_output_layers": (
            "y_L = x[0..q+d-1], y_R = x[w-(q-d)..w-1]; total 2*q bits"
        ),
        "block_transducer_output_edges": "sensitivity alternative: y = (x[0], x[w-1])",
        "behavioral_quotient": (
            "exact Moore/Mealy equivalence (partition refinement over all finite input words) "
            "on a declared initial-state set Omega"
        ),
        "cost_vector_fields": [
            "frame_block_time_q",
            "frame_displacement_d",
            "frame_velocity_lab",
            "window_width_w",
            "quotient_states",
            "state_bits",
            "input_alphabet_bits_per_block",
            "output_bits_per_block",
            "input_bits_per_lab_step",
            "output_bits_per_lab_step",
            "input_alphabet_size",
            "transition_table_entries",
            "program_bits_declared",
            "clock_bits",
            "encoder_bits_declared",
        ],
        "evidence_type": (
            "exact integer/rational/boolean enumeration; deterministic LCG ensemble; "
            "no floating point, no sampling-based inference, no wall-clock dependence"
        ),
        "labels": "proved, independently reproduced, numerically supported, conjectural, refuted",
    }

    checks_summary = {
        "background_census_checks": bg["census_checks"],
        "background_census_failures": bg["census_failures"],
        "background_phase_formula_checks": bg["verification"]["phase_formula_checks"],
        "background_phase_formula_failures": bg["verification"]["phase_formula_failures"],
        "background_basin_checks": bg["basin_checks"],
        "background_basin_failures": bg["basin_failures"],
        "glider_seeds_tested": gl["seeds_tested"],
        "glider_seeds_accepted": gl["seeds_accepted"],
        "glider_seeds_rejected": gl["seeds_rejected"],
        "glider_full_shift_checks": gl["full_shift_checks"],
        "glider_full_shift_failures": gl["full_shift_failures"],
        "glider_rigidity_checks": gl["rigidity_checks"],
        "certificate_translation_checks": cert["periodicity"]["spacetime_translation_checks"],
        "certificate_translation_failures": cert["periodicity"]["spacetime_translation_failures"],
        "certificate_window_period_checks": cert["periodicity"]["comoving_window_period_checks"],
        "certificate_window_period_failures": cert["periodicity"]["comoving_window_period_failures"],
        "certificate_block_stream_checks": cert["boundary_streams"]["block_step"]["constant_stream_checks"],
        "certificate_block_stream_failures": cert["boundary_streams"]["block_step"]["constant_stream_failures"],
        "valid_block_pair_grid_checks": joint["valid_block_pairs"]["checks"],
        "transducer_states_full": analyses["declared_initial_state_sets"]["Omega_all"]["states"],
        "transducer_quotient_full": analyses["declared_initial_state_sets"]["Omega_all"]["quotient_states"],
        "negative_controls_summary": {
            "rule110_rejected_seeds": neg["rule110_seed_rejection"]["seeds_rejected"],
            "rule30_accepted_seeds": neg["rule30_growth_control"]["seeds_accepted"],
            "random_ring_rows_with_translation": neg["random_ring_translation_control"][
                "rows_with_any_valid_block_pair"
            ],
        },
    }

    return {
        "lane": "round9_object_rule110",
        "status_labels": "proved, independently reproduced, numerically supported, conjectural, refuted",
        "evidence_type": model["evidence_type"],
        "model": model,
        "caps": {
            "background": discovery.BACKGROUND_CAPS,
            "glider": discovery.GLIDER_CAPS,
            "certificate": discovery.CERT_CAPS,
        },
        "background_discovery": bg,
        "glider_discovery": gl,
        "certificate": cert,
        "boundary_transducer": analyses,
        "alternatives": alternatives,
        "negative_controls": neg,
        "checks_summary": checks_summary,
    }


def main() -> None:
    results = collect()
    out_dir = BASE / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "results.json"
    out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    sources: Dict[str, str] = {}
    for rel in SOURCE_FILES:
        path = ROOT / rel
        if path.exists():
            sources[rel] = sha256_file(path)
    manifest = {
        "lane": "round9_object_rule110",
        "command": "python3 -m experiments.round9_object_rule110.run_all",
        "results_file": "data/results.json",
        "results_sha256": sha256_file(out),
        "source_sha256": sources,
        "parameters": {
            "background": discovery.BACKGROUND_CAPS,
            "glider": discovery.GLIDER_CAPS,
            "certificate": discovery.CERT_CAPS,
        },
    }
    (BASE / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    cs = results["checks_summary"]
    print(
        "wrote",
        out,
        "| background",
        results["background_discovery"]["background"]["word"],
        "| glider seeds",
        cs["glider_seeds_tested"],
        "->",
        cs["glider_seeds_accepted"],
        "| species",
        results["glider_discovery"]["species_count"],
        "| failure total",
        sum(
            cs[k]
            for k in (
                "background_census_failures",
                "background_phase_formula_failures",
                "background_basin_failures",
                "glider_full_shift_failures",
                "certificate_translation_failures",
                "certificate_window_period_failures",
                "certificate_block_stream_failures",
            )
        ),
    )


if __name__ == "__main__":
    main()
