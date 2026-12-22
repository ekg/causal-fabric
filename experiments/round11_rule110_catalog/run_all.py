"""Deterministic driver for the Round-11 Rule-110 catalogue lane.

Run from the repository root::

    python3 -m experiments.round11_rule110_catalog.run_all

Writes ``data/results.json`` and ``manifest.json`` (SHA-256 of results, all
owned source/notes/claims/test files, command and declared caps).
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict

from .controls import (
    fixed_point_window_control,
    nonselected_background_scans,
    random_rows_control,
    reflection_rule_control,
    rule30_control,
    window_growth_scan,
)
from .ether import ETHER_CAPS, discover_ether
from .interfaces import INTERFACE_CAPS, analyze_species_interface, block_step_reference
from .rules import RULE110
from .species import CATALOGUE_CAPS, SCAN_CAPS, catalogue_entries, discover_species

LANE = "round11-rule110-catalog"
ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
OWNED_SOURCE_FILES = [
    "experiments/round11_rule110_catalog/__init__.py",
    "experiments/round11_rule110_catalog/rules.py",
    "experiments/round11_rule110_catalog/ether.py",
    "experiments/round11_rule110_catalog/species.py",
    "experiments/round11_rule110_catalog/interfaces.py",
    "experiments/round11_rule110_catalog/controls.py",
    "experiments/round11_rule110_catalog/run_all.py",
    "experiments/round11_rule110_catalog/notes.md",
    "experiments/round11_rule110_catalog/claims.tsv",
    "tests/test_round11_rule110_catalog.py",
]


def _witness_key(entry: Dict):
    return (
        entry["q"],
        entry["d"],
        tuple(tuple(sh) for sh in entry["canonical_shape_cycle"]),
    )


def compute_results() -> Dict:
    ether = discover_ether(ETHER_CAPS)
    background = ether["background"]
    rule = RULE110

    scan = discover_species(rule, background, SCAN_CAPS)
    entries, context = catalogue_entries(rule, background, scan, CATALOGUE_CAPS)

    graph_cache: Dict = {}
    quotient_cache: Dict = {}
    interfaces: Dict[str, Dict] = {}
    for entry in entries:
        witness = context["witness_cache"][_witness_key(entry)]
        interfaces[entry["id"]] = analyze_species_interface(
            rule, entry, witness, INTERFACE_CAPS, graph_cache, quotient_cache
        )

    selected_entry = entries[0]
    selected_witness = context["witness_cache"][_witness_key(selected_entry)]
    block_reference = block_step_reference(rule, selected_entry, selected_witness)

    rule30 = rule30_control({"word": "0", "p": 1, "s": 0}, SCAN_CAPS)
    nonselected = nonselected_background_scans(
        rule,
        ether["background"]["word"],
        ether["census"]["candidates"],
        SCAN_CAPS,
    )
    random_rows = random_rows_control(
        rule,
        background,
        ring_width=scan["caps"]["ring_width"],
        horizon=60,
        trials=32,
        seed=20240918,
        stride=7919,
        q_max=CATALOGUE_CAPS["block_pair_q_max"],
        d_abs_max=CATALOGUE_CAPS["block_pair_d_abs_max"],
        span_cap=SCAN_CAPS["span_max"],
    )
    reflection_rule = reflection_rule_control(rule)
    w0 = selected_entry["min_window_width_balanced"]
    growth = window_growth_scan(
        rule, selected_entry, selected_witness, [w0, w0 + 1, w0 + 2, w0 + 3]
    )
    fixed_window = fixed_point_window_control(
        block_reference["fixed_points_under_natural_input"],
        width=w0,
        trials=32,
        seed=20240917,
        stride=7919,
    )

    reflection_partners = sum(
        1 for entry in entries if entry["reflection"]["partner_id"] is not None
    )
    totals = context["totals"]
    checks_summary = {
        "ether_census_checks": ether["census"]["checks"],
        "ether_census_failures": ether["census"]["failures"],
        "ether_basin_checks": ether["census"]["basin_checks"],
        "ether_basin_failures": ether["census"]["basin_failures"],
        "ether_phase_formula_checks": ether["verification"]["phase_formula_checks"],
        "ether_phase_formula_failures": ether["verification"]["phase_formula_failures"],
        "scan_full_shift_checks": scan["full_shift_checks"],
        "scan_full_shift_failures": scan["full_shift_failures"],
        "witness_translation_checks": totals["witness_translation_checks"],
        "witness_translation_failures": totals["witness_translation_failures"],
        "window_containment_failures": totals["window_containment_failures"],
        "natural_transition_checks": totals["natural_transition_checks"],
        "natural_transition_failures": totals["natural_transition_failures"],
        "valid_pair_checks": totals["valid_pair_checks"],
        "phase_robustness_checks": totals["phase_robustness_checks"],
        "phase_robustness_failures": totals["phase_robustness_failures"],
        "rule30_full_shift_failures": rule30["full_shift_failures"],
        "nonselected_full_shift_failures": sum(
            row["full_shift_failures"] for row in nonselected["scans"]
        ),
        "reflection_partners": reflection_partners,
    }
    failures = sum(
        value
        for key, value in checks_summary.items()
        if key.endswith("failures") or key.endswith("containment_failures")
    )

    results = {
        "lane": LANE,
        "round": 11,
        "rule": rule,
        "conventions": {
            "local_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "ring": "cell i is bit i; cell 0 leftmost; shift_s[i]=x[(i-s) mod n]",
            "lab_velocity": "exact rational d/q (cells per lab step, right positive)",
            "ether_frame": "raw d - s*q over q steps; residue mod p; signed in (-p/2,p/2]",
            "window_periodic_schedule": (
                "period-q integer offsets c_r with c_0=0 and drift d per period; "
                "increments e_r=c_{r+1}-c_r, e_{q-1}=d-c_{q-1}"
            ),
            "window_balanced_linear": (
                "period-q schedule with increments in {floor(d/q), ceil(d/q)}, "
                "lexicographically smallest minimal-width schedule"
            ),
            "per_step_interface": (
                "input at time t is row at t on (backward cone of W_{t+1}) minus W_t; "
                "n_L=max(0,1-Delta), n_R=max(0,1+Delta)"
            ),
            "hashes": "SHA-256 over exact ASCII serialisations documented in notes.md",
        },
        "caps": {
            "ether": ETHER_CAPS,
            "scan": SCAN_CAPS,
            "catalogue": CATALOGUE_CAPS,
            "interfaces": INTERFACE_CAPS,
            "controls": {
                "rule30_ring_periods": SCAN_CAPS["ring_periods"],
                "random_row_trials": 32,
                "random_row_seed": 20240918,
                "random_row_stride": 7919,
                "fixed_point_window_trials": 32,
                "fixed_point_window_seed": 20240917,
                "fixed_point_window_stride": 7919,
                "window_growth_widths": [w0, w0 + 1, w0 + 2, w0 + 3],
            },
        },
        "ether": ether,
        "scan": scan,
        "catalogue": entries,
        "interfaces": interfaces,
        "selected_species_id": selected_entry["id"],
        "block_step_reference": block_reference,
        "alternatives": {
            "window_growth_scan": growth,
            "inadmissible_ether_frame_velocities": [
                {
                    "velocity_raw_residue": background["s"],
                    "velocity_signed": background["s_signed"],
                    "reason": (
                        "ether phase velocity has |v| > 1; not an admissible causal "
                        "moving boundary (|d| <= q fails)"
                    ),
                }
            ],
            "reflection_matches_in_catalogue": reflection_partners,
        },
        "negative_controls": {
            "rule30_scan": rule30,
            "nonselected_background_scans": nonselected,
            "random_rows": random_rows,
            "reflection_rule": reflection_rule,
            "fixed_point_windows": fixed_window,
        },
        "checks_summary": {
            **checks_summary,
            "total_failures": failures,
        },
    }
    return results


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_outputs(results: Dict) -> None:
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    results_path = data_dir / "results.json"
    payload = json.dumps(results, sort_keys=True, indent=2) + "\n"
    results_path.write_text(payload, encoding="utf-8")
    results_sha = _sha256_file(results_path)

    source_hashes: Dict[str, str] = {}
    for rel in OWNED_SOURCE_FILES:
        path = ROOT / rel
        if not path.exists():
            raise FileNotFoundError(f"required owned file missing: {rel}")
        source_hashes[rel] = _sha256_file(path)

    manifest = {
        "lane": LANE,
        "command": "python3 -m experiments.round11_rule110_catalog.run_all",
        "results_file": "data/results.json",
        "results_sha256": results_sha,
        "source_sha256": source_hashes,
        "parameters": results["caps"],
    }
    manifest_path = LANE_DIR / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )


def main() -> None:
    results = compute_results()
    write_outputs(results)
    summary = {
        "ether_word": results["ether"]["background"]["word"],
        "ether_p": results["ether"]["background"]["p"],
        "ether_s": results["ether"]["background"]["s"],
        "species_count": results["scan"]["species_count"],
        "seeds_tested": results["scan"]["seeds_tested"],
        "seeds_accepted": results["scan"]["seeds_accepted"],
        "species_ids": [
            (e["id"], e["q"], e["d"], e["min_window_width_periodic"],
             e["min_window_width_balanced"])
            for e in results["catalogue"]
        ],
        "total_failures": results["checks_summary"]["total_failures"],
    }
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
