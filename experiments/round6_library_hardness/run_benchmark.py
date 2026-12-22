"""Deterministic driver for Round 6 lane 7 (library complexity reductions).

Writes ``experiments/round6_library_hardness/results.json`` and a SHA-256
manifest ``manifest.json``.  All reported quantities are exact integers,
exact ``Fraction`` strings, counts of exhaustive checks, or declared
metadata; no wall-clock value or unseeded randomness enters the results.
"""

from __future__ import annotations

import hashlib
import json
import platform
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict

from experiments.r5b_library import core as lib
from experiments.round6_library_hardness import core as h

ROOT = Path(__file__).resolve().parent
RESULTS_PATH = ROOT / "results.json"
MANIFEST_PATH = ROOT / "manifest.json"

SEED = 20260607


def _json_safe(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {str(k): _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_safe(v) for v in obj]
    if isinstance(obj, bool):
        return obj
    if isinstance(obj, int):
        return obj
    if isinstance(obj, str):
        return obj
    if obj is None:
        return None
    from fractions import Fraction

    if isinstance(obj, Fraction):
        return str(obj)
    raise TypeError(f"non-json-safe value: {type(obj)!r}")


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _static_section() -> Dict:
    panel = h.static_knapsack_panel()
    greedy_failure = h.knapsack_greedy_density([1, 10], [10001, 100000], 10)
    greedy_plus = h.knapsack_greedy_plus_single([1, 10], [10001, 100000], 10)
    improved_gap = {
        "weights": [6, 5, 5],
        "values": [7, 5, 5],
        "capacity": 10,
        "exact_value": h.knapsack_exact([6, 5, 5], [7, 5, 5], 10)["best_value"],
        "greedy_plus_single_value": h.knapsack_greedy_plus_single(
            [6, 5, 5], [7, 5, 5], 10
        )["value"],
        "ratio": str(
            frac_ratio(
                h.knapsack_greedy_plus_single([6, 5, 5], [7, 5, 5], 10)["value"],
                h.knapsack_exact([6, 5, 5], [7, 5, 5], 10)["best_value"],
            )
        ),
    }
    lp_gap = {
        "weights": [1, 2, 3],
        "values": [1, 1, 3],
        "capacity": 2,
        "exact_value": h.knapsack_exact([1, 2, 3], [1, 1, 3], 2)["best_value"],
        "lp_bound": str(h.knapsack_lp_bound([1, 2, 3], [1, 1, 3], 2)),
        "lp_over_opt": str(
            frac_ratio(
                h.knapsack_lp_bound([1, 2, 3], [1, 1, 3], 2),
                h.knapsack_exact([1, 2, 3], [1, 1, 3], 2)["best_value"],
            )
        ),
    }
    return {
        "exhaustive_panel": panel,
        "plain_greedy_unbounded_witness": {
            "weights": [1, 10],
            "values": [10001, 100000],
            "capacity": 10,
            "greedy_density": greedy_failure,
            "best_single_value": 100000,
            "greedy_plus_single": greedy_plus,
            "ratio_plain_greedy_over_opt": str(Fraction(10001, 100000)),
        },
        "greedy_plus_single_slack_witness": improved_gap,
        "lp_integrality_gap_witness": lp_gap,
    }


def frac_ratio(a: Any, b: Any):
    from fractions import Fraction

    return Fraction(a) / Fraction(b)


def _ca_tractability_section() -> Dict:
    types = h.ca_catalog()
    rows = []
    mismatches = 0
    for cap in (None, 0, 16, 48, 96, 144, 200):
        bound = h.ca_static_dp_work_bound(types, cap)
        if cap is None:
            dp_cap = bound["effective_capacity_bits"]
            ex = lib.enumerate_subsets(
                types, [1] * len(types), 2, lib.weights(1, 1), None
            )
            dp = lib.subset_knapsack_dp(
                types, [1] * len(types), 2, lib.weights(1, 1), dp_cap
            )
        else:
            ex = lib.enumerate_subsets(
                types, [1] * len(types), 2, lib.weights(1, 1), cap
            )
            dp = lib.subset_knapsack_dp(
                types, [1] * len(types), 2, lib.weights(1, 1), cap
            )
        if ex["best_scalar_cost"] != dp["cost"]["scalar_cost"]:
            mismatches += 1
        rows.append({
            "capacity_arg": cap,
            "effective_capacity_bits": bound["effective_capacity_bits"],
            "dp_state_count": bound["dp_state_count"],
            "dp_work_upper": bound["dp_work_upper"],
            "best_scalar_cost": ex["best_scalar_cost"],
        })
    return {
        "catalog_ids": [t["id"] for t in types],
        "widths": [t["w"] for t in types],
        "program_storage_bits": [t["program_storage_bits"] for t in types],
        "table_storage_bits": [t["table_storage_bits"] for t in types],
        "bounds": h.ca_static_dp_work_bound(types, 48),
        "rows": rows,
        "dp_exhaustive_mismatches": mismatches,
        "statement": (
            "Explicit CA catalog representation lists w local rules per type; "
            "total program storage = 8*sum(w) = O(input length), hence the "
            "capacity-constrained subset 0/1 knapsack DP is polynomial."
        ),
    }


def _dynamic_section() -> Dict:
    return {
        "interval_equivalence_panel": h.cache_interval_panel(),
        "knapsack_reduction_panel": h.cache_knapsack_panel(),
        "strong_hardness_transfer": {
            "citation": (
                "Folwarczny & Sgall 2015, arXiv:1506.07905v1 abstract: "
                "general caching strongly NP-hard with page sizes {1,2,3} "
                "in fault and bit models (abstract-level source audit R5B-S47)."
            ),
            "domain_mapping": (
                "Page size p_i and fault cost q_i map to program_storage_bits "
                "and program_compile_gates.  In the bit model q_i=p_i=s_i; "
                "CA widths w_i in {1,2,3} give p_i=q_i=8*w_i, i.e. the bit "
                "model scaled by 8 with cache capacity 8*K."
            ),
            "caveat": (
                "The cited abstract does not settle the bypass-vs-mandatory "
                "insertion convention of r5b cache_dp; exact bypass-enabled "
                "hardness proved here is weak NP-hardness via knapsack."
            ),
        },
    }


def _coverage_section() -> Dict:
    return {
        "set_cover_reduction_panel": h.coverage_panel(),
        "statement": (
            "Coverage extension: each compiled program may serve several task "
            "types; storage 1 per program and penalty m+1 per uncovered task "
            "maps Set Cover decision (cover with <= k sets) exactly to "
            "min coverage cost <= k for all k <= m."
        ),
        "citations": [
            "Feige 1998: (1-eps) ln n inapproximability for Set Cover.",
            "Khuller, Moss & Naor 1999: budgeted maximum coverage NP-hard.",
        ],
    }


def _placement_section() -> Dict:
    return {
        "h2_panel": h.placement_panel(),
        "h1_reduction_panel": h.placement_h1_panel(),
        "statement": (
            "H=1 placement is exactly static subset compilation (hence "
            "knapsack reduction applies); for a fixed globally compiled set "
            "G, each host independently solves a 0/1 knapsack over i in G. "
            "placement_relaxed_lower_bound ignores global compile gates and "
            "capacities and is a valid scalar lower bound."
        ),
    }


def build_results() -> Dict:
    static = _static_section()
    ca_tract = _ca_tractability_section()
    dynamic = _dynamic_section()
    coverage = _coverage_section()
    placement = _placement_section()
    totals = {
        "static_knapsack_instances_checked": static["exhaustive_panel"]["instances"],
        "static_reduction_mismatches": static["exhaustive_panel"]["reduction_mismatches"],
        "cache_interval_checks": dynamic["interval_equivalence_panel"]["checks"],
        "cache_interval_mismatches": dynamic["interval_equivalence_panel"]["mismatches"],
        "cache_knapsack_instances_checked": dynamic["knapsack_reduction_panel"]["instances"],
        "cache_knapsack_reduction_mismatches": dynamic["knapsack_reduction_panel"]["reduction_mismatches"],
        "coverage_families_checked": coverage["set_cover_reduction_panel"]["families_checked"],
        "coverage_decision_mismatches": coverage["set_cover_reduction_panel"]["decision_mismatches"],
        "placement_h2_cases_checked": placement["h2_panel"]["cases"],
        "placement_h1_cases_checked": placement["h1_reduction_panel"]["cases"],
        "placement_h1_mismatches": placement["h1_reduction_panel"]["mismatches"],
    }
    return {
        "meta": {
            "lane": "round6_library_hardness",
            "seed": SEED,
            "python": platform.python_version(),
            "exact_arithmetic": True,
            "no_wall_clock_dependence": True,
            "accounting_model": (
                "r5b_library exact integer accounting; abstract reductions use "
                "arbitrary declared nonnegative integer metrics and are not "
                "claimed CA-realizable."
            ),
            "status_labels": [
                "proved",
                "reported-standard",
                "numerically supported",
                "open",
            ],
        },
        "static_knapsack_reduction": static,
        "ca_catalog_tractability": ca_tract,
        "dynamic_cache": dynamic,
        "coverage_set_cover": coverage,
        "multi_host_placement": placement,
        "verification_totals": totals,
    }


def write_manifest(results_text: str, results_bytes: int) -> Dict:
    source_files = {}
    for name in ("core.py", "run_benchmark.py"):
        path = ROOT / name
        source_files[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    manifest = {
        "command": "python3 -m experiments.round6_library_hardness.run_benchmark",
        "files": {
            "results.json": {
                "bytes": results_bytes,
                "sha256": _sha256_text(results_text),
            }
        },
        "parameters": {
            "seed": SEED,
            "static_panel": "m=3, weights,values in {1,2,3}, capacity 0..sum(weights)",
            "interval_panel": "3 abstract types, lengths 2..5, capacities 0..6",
            "cache_knapsack_panel": "m=2,3 weights,values in {1,2,3}, capacity 0..sum",
            "coverage_panel": "universe size 3, all families of 1..4 nonempty subsets",
            "placement_h2_panel": "24 seeded cases, 3 CA catalog types, H=2",
            "placement_h1_panel": "counts 0..3, caps {0,16,24,48,96}, preset runtime_moderate",
        },
        "python": platform.python_version(),
        "seed": SEED,
        "source_files": source_files,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    return manifest


def main() -> Dict:
    results = _json_safe(build_results())
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    RESULTS_PATH.write_text(text)
    write_manifest(text, len(text.encode("utf-8")))
    return results


if __name__ == "__main__":
    main()
