"""Run all Round-8 lane X3 held-out benchmarks and write deterministic outputs.

Commands:
    python3 -m experiments.round8_bench.run_all
    python3 -m pytest -q tests/test_round8_bench.py

Writes ``data/results.json`` (deterministic, hashed by ``manifest.json``),
``manifest.json``, and ``data/timings.json`` (wall-clock, deliberately not
hashed by the deterministic manifest).
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, Tuple

from . import checks, examples

ROOT = Path(__file__).resolve().parent
SOURCE_FILES = ("core.py", "additive.py", "rule110.py", "quotients.py", "checks.py", "examples.py", "run_all.py")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compute() -> Dict[str, Any]:
    check_results = checks.collect_checks()
    additive_grid = examples.heldout_additive_grid()
    huge_additive = examples.heldout_huge_additive()
    rule110_grid = examples.heldout_rule110_grid()
    quotient_grid = examples.heldout_quotient_grid()
    grammar_rows = examples.grammar_fixtures()

    boundary_failures = {
        "additive": {
            "noncanonical_grammar": additive_grid["boundary_grid"],
            "open_vs_infinite": check_results["batteries"]["open_boundary_battery"][
                "witnesses"
            ],
            "separation_counts": check_results["batteries"][
                "open_boundary_battery"
            ]["separation_counts"],
            "huge_expansion_impossible": {
                "delta_cases": huge_additive["delta"]["count"],
                "periodic_cases": huge_additive["periodic"]["count"],
            },
        },
        "rule110": {
            "periodic_background_vs_seed": check_results["batteries"][
                "rule110_window_and_seed_battery"
            ]["seed_background"],
            "window_cone": check_results["batteries"][
                "rule110_window_and_seed_battery"
            ]["window"],
            "block_codebook_bounded": {
                key: {
                    "subsets_checked": val["subsets_checked"],
                    "closed_nontrivial_count": val["closed_nontrivial_count"],
                    "closed_proper_nontrivial_count": val[
                        "closed_proper_nontrivial_count"
                    ],
                    "max_subset_size": val["max_subset_size"],
                }
                for key, val in check_results["batteries"][
                    "rule110_block_codebooks"
                ]["searches"].items()
            },
        },
        "quotients": {
            "feedback_scan": check_results["batteries"][
                "quotient_feedback_battery"
            ]["feedback_scan"],
            "clock_convention_diff_h": check_results["batteries"][
                "quotient_clock_and_linear"
            ]["clock_bit_convention_diff_h"],
        },
    }
    false_positives = {
        "additive": check_results["batteries"][
            "additive_false_positive_probes"
        ]["probes"],
        "rule110": {
            "partial_screen": check_results["batteries"][
                "rule110_block_codebooks"
            ]["partial_screen_false_positives"],
            "one_step_screen": check_results["batteries"][
                "rule110_block_codebooks"
            ]["one_step_screen_false_positives"],
            "window_grid": {
                "truncated_trials": rule110_grid["truncated_trials"],
                "truncated_mismatches": rule110_grid["truncated_mismatches"],
            },
        },
        "quotients": {
            "horizon_screen": check_results["batteries"][
                "quotient_feedback_battery"
            ]["horizon_screen_false_positives"],
            "donotcare_merge": check_results["batteries"][
                "quotient_feedback_battery"
            ]["donotcare_merge"],
            "linear_rank_vs_exact": {
                "mismatch_cases": check_results["batteries"][
                    "quotient_clock_and_linear"
                ]["rank_vs_exact_mismatch_cases"],
                "sample": check_results["batteries"][
                    "quotient_clock_and_linear"
                ]["rank_vs_exact_sample"],
            },
            "heldout_reversals": quotient_grid["reversal_examples"],
        },
    }
    ratios = {
        "additive_selected": additive_grid["selected_ratio_rows"],
        "additive_huge_sample": huge_additive["delta"]["cases"][:8],
        "additive_periodic_huge_sample": huge_additive["periodic"]["cases"][:8],
        "rule110_window_sample": rule110_grid["rows"],
        "rule110_slp_sample": check_results["batteries"][
            "rule110_slp_battery"
        ]["rows"],
        "quotient_heldout_cases": quotient_grid["cases"],
    }
    results = {
        "lane": "round8_bench",
        "status_labels": (
            "proved exact finite identities and exact arithmetic where stated; "
            "bounded exact verification on declared finite grids; no asymptotic "
            "fits from small sizes"
        ),
        "cost_units": (
            "exact SLP node-record inspections, base SLP point queries, local "
            "rule evaluations, declared bit operations, index/loop operations, "
            "matrix multiplications/term updates as diagnostic breakdowns, "
            "declared memory bits; total_ops = slp_node_visits + "
            "slp_point_queries + rule_evals + bit_ops + index_ops. Runtime is "
            "machine-dependent and lives in data/timings.json only."
        ),
        "models": {
            "additive": (
                "fixed affine radius-one elementary rule, binary-concatenation "
                "SLP initial row, ring / infinite zero-background / open "
                "absorbing-zero boundaries; T>=0 integer; exact GF(2)"
            ),
            "rule110": (
                "fixed binary radius-one Rule 110; explicit or SLP ring rows, "
                "aligned block codebooks, periodic backgrounds, bounded windows; "
                "bounded sizes only"
            ),
            "quotients": (
                "finite deterministic block transducer over {0,1}^w with "
                "declared boundary alphabet, endpoint raw output, partial "
                "observation map (label or -1 unobserved), and deterministic "
                "environment feedback using observed or raw signals"
            ),
        },
        "parameters": {
            "heldout_seed": examples.HELDOUT_SEED,
            "calibration_seed_reference": examples.CALIBRATION_SEED_REFERENCE,
            "additive_canonical_grammars": [
                "dyadic_lcg8",
                "dyadic_delta8",
                "dyadic_periodic8",
            ],
            "additive_canonical_times": [0, 2, 5, 6],
            "additive_huge_H": [16, 32, 64],
            "additive_huge_periodic_H": [16, 32],
            "rule110_window_sizes": [16, 24, 32],
            "rule110_block_lengths": [2, 3, 4],
            "rule110_block_L4_max_subset_size": 4,
            "rule110_ether_max_p": 6,
            "rule110_ether_max_t": 6,
            "quotient_heldout_cases": 32,
            "quotient_heldout_widths": [2, 3, 4],
            "quotient_heldout_horizons": [1, 2, 3],
            "quotient_small_battery_rules": 256,
            "quotient_small_battery_w": 2,
            "quotient_small_battery_h": 1,
        },
        "grammar_fixtures": grammar_rows,
        "heldout": {
            "additive": additive_grid,
            "huge_additive": huge_additive,
            "rule110": rule110_grid,
            "quotients": quotient_grid,
        },
        "checks": check_results,
        "boundary_failures": boundary_failures,
        "false_positives": false_positives,
        "ratios": ratios,
    }
    return results


def collect() -> Dict[str, Any]:
    return compute()


def main() -> None:
    results = compute()
    out_dir = ROOT / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "results.json"
    out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    manifest = {
        "command": "python3 -m experiments.round8_bench.run_all",
        "results_file": "results.json",
        "results_sha256": _sha256(out),
        "results_bytes": out.stat().st_size,
        "parameters": results["parameters"],
        "source_files": {
            name: {"sha256": _sha256(ROOT / name), "bytes": (ROOT / name).stat().st_size}
            for name in SOURCE_FILES
        },
        "timings_file": "data/timings.json",
        "timings_excluded_from_manifest": True,
    }
    (ROOT / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    timings = examples.collect_timings()
    (out_dir / "timings.json").write_text(
        json.dumps(timings, indent=2, sort_keys=True) + "\n"
    )
    print(f"wrote {out} ({out.stat().st_size} bytes)")
    print("manifest sha256:", manifest["results_sha256"])
    print("timings:", out_dir / "timings.json")


if __name__ == "__main__":
    main()
