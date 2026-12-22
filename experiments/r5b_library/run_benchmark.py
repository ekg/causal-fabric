"""Deterministic benchmark driver for Round 5B lane 7 (heterogeneous library).

Writes ``experiments/r5b_library/results.json`` and a SHA-256 manifest
``experiments/r5b_library/manifest.json``.  All quantities are exact
integers, exact integer comparisons, or exact fractions; no random result
depends on wall-clock state.  The only randomness is a seeded deterministic
population/sequence generator.
"""

from __future__ import annotations

import hashlib
import json
import platform
import random
import time
from fractions import Fraction
from itertools import product
from pathlib import Path
from typing import Dict, List, Optional, Sequence

from experiments.contextual_use import core as ca
from experiments.r5b_library import core as lib

ROOT = Path(__file__).resolve().parent
RESULTS_PATH = ROOT / "results.json"
MANIFEST_PATH = ROOT / "manifest.json"

SEED = 20250501
H = 2

CATALOG_SPECS = [
    ("W2_A", 2, (30, 90)),
    ("W2_B", 2, (110, 150)),
    ("W3_A", 3, (110, 30, 90)),
    ("W3_B", 3, (150, 60, 204)),
    ("W4_A", 4, (90, 150, 30, 60)),
    ("W4_B", 4, (30, 110, 204, 90)),
]


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _json_safe(obj):
    if isinstance(obj, Fraction):
        return str(obj)
    if isinstance(obj, dict):
        return {str(k): _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_safe(v) for v in obj]
    if isinstance(obj, set):
        return sorted(_json_safe(v) for v in obj)
    return obj


def _catalog() -> List[Dict]:
    out = []
    for type_id, w, rules in CATALOG_SPECS:
        out.append(lib.make_type(type_id, w, rules))
    return out


def _metric_verification(catalog: Sequence[Dict]) -> Dict:
    rows = []
    total_entries = 0
    total_mismatches = 0
    cost_mismatches = 0
    for typ in catalog:
        ver = lib.verify_compiled_program(typ["w"], typ["rules"])
        total_entries += ver["entries_checked"]
        total_mismatches += ver["mismatches"]
        full = ca.cost_full_state(typ["w"], 0)
        checks = {
            "table_entries_match_context4": full["full_transition_entries"] == typ["table_entries"],
            "table_bits_match_context4": full["full_transition_bits"] == typ["table_storage_bits"],
            "table_compile_gates_match_context4": full["preprocessing_cell_evals_if_full_table"] == typ["table_compile_gates"],
            "table_runtime_lookup_matches_context4": full["runtime_table_lookups_per_step"] == typ["table_runtime_lookups_per_step"],
            "program_runtime_matches_context4": full["runtime_on_the_fly_cell_evals_per_step"] == typ["program_runtime_gate_evals_per_step"],
        }
        cost_mismatches += sum(1 for v in checks.values() if not v)
        rows.append({
            "type": typ,
            "compiled_program_verification": ver,
            "context4_cost_full_state_checks": checks,
        })
    return {
        "rows": rows,
        "types_checked": len(catalog),
        "entries_checked": total_entries,
        "mismatches": total_mismatches,
        "context4_metric_mismatches": cost_mismatches,
        "ok": total_mismatches == 0 and cost_mismatches == 0,
    }


def _homogeneous_section(catalog: Sequence[Dict]) -> Dict:
    rows = []
    threshold_checks = 0
    threshold_mismatches = 0
    for typ in catalog:
        for preset, (lam, mu) in lib.WEIGHT_PRESETS.items():
            for h in (1, 2, 3, 4):
                th = lib.single_type_threshold(typ, h, lib.weights(lam, mu))
                for n in range(1, 13):
                    table = lib.design_cost([typ], [n], [], h, lib.weights(lam, mu), None)
                    shared = lib.design_cost([typ], [n], [0], h, lib.weights(lam, mu), None)
                    actual = shared["scalar_cost"] < table["scalar_cost"]
                    if th["scalar_min_n_strict"] is None:
                        predicted = False
                    else:
                        predicted = n >= th["scalar_min_n_strict"]
                    threshold_checks += 1
                    if actual != predicted:
                        threshold_mismatches += 1
                    # Storage-only and compile-only inequalities are checked
                    # directly on the component fields too.
                    if n >= th["storage_only_min_n"]:
                        if not (shared["program_storage_bits"] < table["table_storage_bits"]):
                            threshold_mismatches += 1
                    if n >= th["compile_only_min_n"]:
                        if not (shared["compile_gates"] < table["compile_gates"]):
                            threshold_mismatches += 1
                rows.append({
                    "type_id": typ["id"],
                    "w": typ["w"],
                    "h": h,
                    "preset": preset,
                    "weights": {"compile_gates": lam, "runtime_ops": mu},
                    "threshold": th,
                })

    # Exact runtime-weight crossover mu_crit where shared == table for a
    # given multiplicity n (compile weight lambda = 1).
    mu_rows = []
    mu_mismatches = 0
    for typ in catalog:
        if typ["id"] not in ("W2_A", "W3_A", "W4_A"):
            continue
        for h in (2, 4):
            for n in (1, 2, 4, 8):
                lam = 1
                t = typ["table_storage_bits"]
                b = typ["table_compile_gates"]
                p = typ["program_storage_bits"]
                q = typ["program_compile_gates"]
                g = typ["program_runtime_gate_evals_per_step"]
                if g == 1:
                    mu_crit = None
                else:
                    mu_crit = Fraction(n * (t + lam * b) - (p + lam * q), n * h * (g - 1))
                if mu_crit is not None:
                    # delta(shared-table) = const + mu * n*h*(g-1), with
                    # const = p + lam*q - n*(t + lam*b).
                    const = p + lam * q - n * (t + lam * b)
                    slope = n * h * (g - 1)
                    if const + mu_crit * slope != 0:
                        mu_mismatches += 1
                    if const + (mu_crit - 1) * slope >= 0:
                        mu_mismatches += 1
                    if const + (mu_crit + 1) * slope <= 0:
                        mu_mismatches += 1
                mu_rows.append({
                    "type_id": typ["id"],
                    "w": typ["w"],
                    "h": h,
                    "multiplicity": n,
                    "compile_weight": lam,
                    "mu_critical": mu_crit,
                    "shared_strictly_cheaper_iff": "mu < mu_critical" if mu_crit is not None else "never (g=1 tie)",
                })
    return {
        "h_values": [1, 2, 3, 4],
        "threshold_rows": rows,
        "threshold_checks": threshold_checks,
        "threshold_mismatches": threshold_mismatches,
        "runtime_weight_critical_rows": mu_rows,
        "runtime_weight_critical_mismatches": mu_mismatches,
    }


def _types_by_id(catalog: Sequence[Dict]) -> Dict[str, Dict]:
    return {t["id"]: t for t in catalog}


def _subset_rows_for_witness(analysis: Dict) -> List[Dict]:
    rows = analysis.get("rows")
    if rows is None:
        return []
    out = []
    for r in rows:
        out.append({
            "mask": r["mask"],
            "compiled_indices": r["compiled_indices"],
            "compiled_type_ids": [
                r["per_type"][i]["type_id"] for i in r["compiled_indices"]
            ],
            "feasible": r["feasible"],
            "program_storage_bits": r["program_storage_bits"],
            "table_storage_bits": r["table_storage_bits"],
            "total_storage_bits": r["total_storage_bits"],
            "compile_gates": r["compile_gates"],
            "runtime_table_lookups": r["runtime_table_lookups"],
            "runtime_program_gate_evals": r["runtime_program_gate_evals"],
            "runtime_ops_total": r["runtime_ops_total"],
            "scalar_cost": r["scalar_cost"],
            "library_hits": r["library_hits"],
            "table_fallbacks": r["table_fallbacks"],
        })
    return out


def _compact_analysis(analysis: Dict, include_rows: bool = False) -> Dict:
    out = {
        "m": analysis["m"],
        "capacity_bits": analysis["capacity_bits"],
        "h": analysis["h"],
        "weights": analysis["weights"],
        "deltas": analysis["deltas"],
        "regime": analysis["regime"],
        "is_partial_optimum": analysis["is_partial_optimum"],
        "optimal_masks": analysis["optimal_masks"],
        "optimal_subset_count": analysis["optimal_subset_count"],
        "partial_beats_table_only": analysis["partial_beats_table_only"],
        "partial_beats_full_library_scalar": analysis["partial_beats_full_library_scalar"],
        "partial_beats_full_library_including_infeasible": analysis["partial_beats_full_library_including_infeasible"],
        "full_library_feasible": analysis["full_library_feasible"],
        "homogeneous_group_feasible": analysis["homogeneous_group_feasible"],
        "partial_beats_homogeneous_group_scalar": analysis["partial_beats_homogeneous_group_scalar"],
        "partial_equals_homogeneous_group": analysis["partial_equals_homogeneous_group"],
        "partial_beats_dominant_scalar": analysis["partial_beats_dominant_scalar"],
        "partial_beats_all_or_none": analysis["partial_beats_all_or_none"],
        "dp_cross_check": analysis["dp_cross_check"],
        "table_only": analysis["table_only"],
        "full_library": analysis["full_library"],
        "homogeneous_group_sharing": analysis["homogeneous_group_sharing"],
        "dominant_type_sharing": analysis["dominant_type_sharing"],
        "dominant_index": analysis["dominant_index"],
        "best_single_type_compilation": analysis["best_single_type_compilation"],
        "partial_library_optimum": analysis["partial_library_optimum"],
    }
    if include_rows:
        out["subset_rows"] = _subset_rows_for_witness(analysis)
    return out


def _static_section(catalog: Sequence[Dict]) -> Dict:
    by_id = _types_by_id(catalog)
    t2, t3, t4 = by_id["W2_A"], by_id["W3_A"], by_id["W4_A"]
    types = [t2, t3, t4]
    mults = [1, 6, 3]

    # Named witnesses.
    witnesses = []
    witness_specs = [
        ("partial_beats_no_capacity_runtime_moderate", None, "runtime_moderate", True),
        ("partial_beats_full_feasible_runtime_moderate", 72, "runtime_moderate", True),
        ("partial_capacity_binds_balanced_cap48", 48, "balanced", True),
        ("partial_capacity_binds_balanced_cap56", 56, "balanced", False),
    ]
    for name, cap, preset, include_rows in witness_specs:
        lam, mu = lib.WEIGHT_PRESETS[preset]
        w = lib.weights(lam, mu)
        an = lib.analyze_population(types, mults, H, w, capacity=cap, include_rows=include_rows)
        witnesses.append({
            "name": name,
            "type_ids": [t["id"] for t in types],
            "multiplicities": mults,
            "h": H,
            "preset": preset,
            "capacity_bits": cap,
            "analysis": _compact_analysis(an, include_rows=include_rows),
        })

    # Seeded heterogeneous population panel.
    rng = random.Random(SEED)
    cap_options = [None, 16, 24, 32, 40, 48, 56, 64, 72, 80, 96, 112, 128]
    populations = []
    for idx in range(120):
        m = rng.choice([3, 4, 5])
        chosen = sorted(rng.sample(range(len(catalog)), m))
        mults_i = [rng.randint(1, 8) for _ in range(m)]
        cap = rng.choice(cap_options)
        populations.append((idx, chosen, mults_i, cap))

    preset_names = ["storage_only", "balanced", "runtime_moderate", "runtime_high"]
    aggregate = {}
    subset_evaluations = 0
    dp_checks = 0
    dp_mismatches = 0
    for preset in preset_names:
        lam, mu = lib.WEIGHT_PRESETS[preset]
        w = lib.weights(lam, mu)
        stats = {
            "populations": 0,
            "regime_counts": {"table_only": 0, "partial": 0, "full_library": 0},
            "partial_beats_all_or_none": 0,
            "partial_beats_table_only": 0,
            "partial_beats_full_library_scalar": 0,
            "full_library_feasible": 0,
            "full_library_infeasible": 0,
            "homogeneous_group_feasible": 0,
            "homogeneous_group_infeasible": 0,
            "partial_equals_homogeneous_group": 0,
            "partial_beats_homogeneous_group_scalar": 0,
            "partial_beats_dominant_scalar": 0,
            "tied_scalar_optima": 0,
            "capacity_none": 0,
            "capacity_binding": 0,
        }
        witness_examples = []
        for idx, chosen, mults_i, cap in populations:
            chosen_types = [catalog[i] for i in chosen]
            an = lib.analyze_population(
                chosen_types, mults_i, H, w, capacity=cap, include_rows=False
            )
            stats["populations"] += 1
            subset_evaluations += 1 << len(chosen_types)
            stats["regime_counts"][an["regime"]] += 1
            if an["partial_beats_all_or_none"]:
                stats["partial_beats_all_or_none"] += 1
                if len(witness_examples) < 3:
                    witness_examples.append({
                        "population_id": idx,
                        "type_indices": chosen,
                        "type_ids": [t["id"] for t in chosen_types],
                        "multiplicities": mults_i,
                        "capacity_bits": cap,
                        "optimal_compiled_indices": an["partial_library_optimum"]["compiled_indices"],
                        "scalar_table_only": an["table_only"]["scalar_cost"],
                        "scalar_full_library": an["full_library"]["scalar_cost"],
                        "scalar_partial_optimum": an["partial_library_optimum"]["scalar_cost"],
                        "full_library_feasible": an["full_library_feasible"],
                    })
            stats["partial_beats_table_only"] += int(an["partial_beats_table_only"])
            stats["partial_beats_full_library_scalar"] += int(an["partial_beats_full_library_scalar"])
            stats["full_library_feasible"] += int(an["full_library_feasible"])
            stats["full_library_infeasible"] += int(not an["full_library_feasible"])
            stats["homogeneous_group_feasible"] += int(an["homogeneous_group_feasible"])
            stats["homogeneous_group_infeasible"] += int(not an["homogeneous_group_feasible"])
            stats["partial_equals_homogeneous_group"] += int(an["partial_equals_homogeneous_group"])
            stats["partial_beats_homogeneous_group_scalar"] += int(an["partial_beats_homogeneous_group_scalar"])
            stats["partial_beats_dominant_scalar"] += int(an["partial_beats_dominant_scalar"])
            stats["tied_scalar_optima"] += int(an["optimal_subset_count"] > 1)
            stats["capacity_none"] += int(cap is None)
            stats["capacity_binding"] += int(cap is not None and not an["full_library_feasible"])
            if cap is not None:
                dp_checks += 1
                if not an["dp_cross_check"]["matches_exhaustive_scalar"]:
                    dp_mismatches += 1
        stats["witness_examples"] = witness_examples
        aggregate[preset] = stats

    # Exact two-type threshold grid with closed-form prediction check.
    grid_types = [t2, t3]
    grid_rows = {"grid_points": 0, "prediction_mismatches": 0, "cells": []}
    for preset in ["balanced", "runtime_moderate"]:
        lam, mu = lib.WEIGHT_PRESETS[preset]
        w = lib.weights(lam, mu)
        # Per-copy denominator D_i for type i at multiplicity n.
        for cap in [None, 16, 40]:
            for n1 in range(1, 9):
                for n2 in range(1, 9):
                    mults_g = [n1, n2]
                    an = lib.analyze_population(
                        grid_types, mults_g, H, w, capacity=cap, include_rows=False
                    )
                    grid_rows["grid_points"] += 1
                    d = lib.delta_components(grid_types, mults_g, H, w)
                    # Closed-form prediction: unconstrained optimal set is
                    # {i: delta_i < 0}; under capacity enumerate subsets
                    # using the delta criterion (same integer knapsack).
                    if cap is None:
                        pred_mask = sum(1 << i for i in range(2) if d[i]["delta_scalar_cost"] < 0)
                    else:
                        # Capacity constraints over 2 items: enumerate the
                        # four subsets with the exact delta formula.
                        feasible_pred = []
                        for mask in range(4):
                            idxs = [i for i in range(2) if (mask >> i) & 1]
                            used = sum(grid_types[i]["program_storage_bits"] for i in idxs)
                            if used <= cap:
                                total_delta = sum(d[i]["delta_scalar_cost"] for i in idxs)
                                feasible_pred.append((total_delta, used, mask))
                        feasible_pred.sort()
                        best_delta = feasible_pred[0][0]
                        pred_masks = {mask for delta, used, mask in feasible_pred if delta == best_delta}
                        pred_mask = min(pred_masks)
                        if pred_masks != set(an["optimal_masks"]):
                            # Allow tie-break differences only if scalar costs
                            # coincide (they must by construction).
                            if an["partial_library_optimum"]["scalar_cost"] != an["table_only"]["scalar_cost"] + best_delta:
                                grid_rows["prediction_mismatches"] += 1
                    if cap is None:
                        # Predicted unconstrained mask is optimal iff its
                        # delta sum equals best; compare scalar directly.
                        base = an["table_only"]["scalar_cost"]
                        pred_delta = sum(
                            d[i]["delta_scalar_cost"] for i in range(2) if (pred_mask >> i) & 1
                        )
                        if an["partial_library_optimum"]["scalar_cost"] != base + pred_delta:
                            grid_rows["prediction_mismatches"] += 1
                    if (n1, n2) in ((1, 1), (1, 4), (2, 1), (2, 4), (8, 8)):
                        grid_rows["cells"].append({
                            "preset": preset,
                            "capacity_bits": cap,
                            "multiplicities": [n1, n2],
                            "optimal_compiled_indices": an["partial_library_optimum"]["compiled_indices"],
                            "optimal_masks": an["optimal_masks"],
                            "regime": an["regime"],
                            "deltas": [d[0]["delta_scalar_cost"], d[1]["delta_scalar_cost"]],
                            "scalar_table_only": an["table_only"]["scalar_cost"],
                            "scalar_full_library": an["full_library"]["scalar_cost"],
                            "scalar_partial_optimum": an["partial_library_optimum"]["scalar_cost"],
                            "full_library_feasible": an["full_library_feasible"],
                            "homogeneous_group_feasible": an["homogeneous_group_feasible"],
                        })

    return {
        "witnesses": witnesses,
        "seeded_population_panel": {
            "seed": SEED,
            "populations": len(populations),
            "capacity_options": [None if c is None else c for c in cap_options],
            "aggregate_by_preset": aggregate,
        },
        "two_type_threshold_grid": grid_rows,
        "subset_evaluations": subset_evaluations,
        "dp_checks": dp_checks,
        "dp_mismatches": dp_mismatches,
    }


def _compact_cache_policy(result: Dict) -> Dict:
    return {
        "policy": result["policy"],
        "capacity_bits": result["capacity_bits"],
        "requests": result["requests"],
        "hits": result["hits"],
        "misses": result["misses"],
        "hit_rate": result["hit_rate"],
        "compile_gates": result["compile_gates"],
        "misses_by_type": result["misses_by_type"],
        "hits_by_type": result["hits_by_type"],
        "runtime_program_gate_evals": result["runtime_program_gate_evals"],
        "evictions": result["evictions"],
    }


def _dynamic_cache_section(catalog: Sequence[Dict]) -> Dict:
    by_id = _types_by_id(catalog)
    types = [by_id["W2_A"], by_id["W3_A"], by_id["W4_A"]]
    p_sizes = [int(t["program_storage_bits"]) for t in types]
    subset_caps = sorted({0} | {
        sum(p_sizes[i] for i in range(len(types)) if (mask >> i) & 1)
        for mask in range(1 << len(types))
    })
    nonzero_caps = [c for c in subset_caps if c > 0]

    witness_sequences = []
    for name, seq in [
        ("short_cycle", [0, 1, 2, 0, 1]),
        ("long_cycle", [0, 1, 2, 0, 1, 0, 2, 0, 1]),
    ]:
        frontier = lib.cache_capacity_frontier(seq, types, compile_weight=1)
        policy_rows = []
        for cap in subset_caps:
            pol = {
                "capacity_bits": cap,
                "offline_dp": _compact_cache_policy(lib.cache_dp(seq, types, cap)),
                "mandatory_insert_dp": _compact_cache_policy(
                    lib.cache_mandatory_insert_dp(seq, types, cap)
                ),
                "belady_farthest": _compact_cache_policy(lib.cache_belady(seq, types, cap)),
                "lru": _compact_cache_policy(lib.cache_lru(seq, types, cap)),
                "fifo": _compact_cache_policy(lib.cache_fifo(seq, types, cap)),
            }
            policy_rows.append(pol)
        # Optimal capacity for declared storage prices sigma (bits per
        # compile gate): minimise sigma*B + compile_gates.
        price_rows = []
        for sigma_s in ["0", "1/2", "3/2", "5/2", "3", "4"]:
            sigma = Fraction(sigma_s)
            best_val = None
            best_caps = []
            for r in frontier["rows"]:
                val = sigma * r["capacity_bits"] + r["compile_gates"]
                if best_val is None or val < best_val:
                    best_val = val
                    best_caps = [r["capacity_bits"]]
                elif val == best_val:
                    best_caps.append(r["capacity_bits"])
            price_rows.append({
                "storage_price_sigma": sigma_s,
                "optimal_capacities": best_caps,
                "min_scalar": str(best_val),
                "all_optimal_tie": len(best_caps) > 1,
            })
        witness_sequences.append({
            "name": name,
            "sequence": seq,
            "type_ids": [t["id"] for t in types],
            "frontier": frontier,
            "policies_by_capacity": policy_rows,
            "no_cache": _compact_cache_policy(lib.cache_no_cache(seq, types)),
            "full_cache": _compact_cache_policy(lib.cache_full(seq, types)),
            "optimal_capacity_by_storage_price": price_rows,
        })

    caps = [c for c in nonzero_caps if c <= 72]
    belady_ca_bypass = lib.search_weighted_belady_counterexample(
        types, caps, max_len=6, bypass_allowed=True
    )
    belady_ca_mandatory = lib.search_weighted_belady_counterexample(
        types, caps, max_len=6, bypass_allowed=False
    )
    belady_abstract_bypass = lib.weighted_belady_abstract_search(
        [16, 16, 16], [1, 50, 2], [16, 32], max_len=4, bypass_allowed=True
    )
    belady_abstract_mandatory = lib.weighted_belady_abstract_search(
        [16, 16, 16], [1, 50, 2], [16, 32], max_len=5, bypass_allowed=False
    )

    def _compact_belady(w: Optional[Dict]) -> Optional[Dict]:
        if w is None:
            return None
        out = dict(w)
        out["belady"] = _compact_cache_policy(w["belady"])
        out["offline_dp"] = _compact_cache_policy(w["offline_dp"])
        return out

    # Seeded sequence panel aggregate.
    rng = random.Random(SEED + 101)
    seq_panel = {
        "seed": SEED + 101,
        "sequences": 60,
        "length": 8,
        "capacities": caps,
        "checks": 0,
        "exact_better_than_belady": 0,
        "exact_better_than_lru": 0,
        "exact_better_than_fifo": 0,
        "exact_better_than_mandatory": 0,
        "exact_worse_than_policies": 0,
        "total_belady_regret_gates": 0,
        "max_belady_regret_gates": 0,
        "total_lru_regret_gates": 0,
        "total_fifo_regret_gates": 0,
        "total_hits_exact": 0,
        "total_misses_exact": 0,
        "full_capacity_policy_agreement": 0,
        "full_capacity_checks": 0,
    }
    full_cap = sum(p_sizes)
    for _ in range(seq_panel["sequences"]):
        seq = [rng.randrange(len(types)) for _ in range(seq_panel["length"])]
        for cap in caps:
            seq_panel["checks"] += 1
            exact = lib.cache_dp(seq, types, cap)
            bel = lib.cache_belady(seq, types, cap)
            lru = lib.cache_lru(seq, types, cap)
            fifo = lib.cache_fifo(seq, types, cap)
            mand = lib.cache_mandatory_insert_dp(seq, types, cap)
            if exact["compile_gates"] > min(
                bel["compile_gates"], lru["compile_gates"], fifo["compile_gates"],
                mand["compile_gates"],
            ):
                seq_panel["exact_worse_than_policies"] += 1
            if exact["compile_gates"] < bel["compile_gates"]:
                seq_panel["exact_better_than_belady"] += 1
            if exact["compile_gates"] < lru["compile_gates"]:
                seq_panel["exact_better_than_lru"] += 1
            if exact["compile_gates"] < fifo["compile_gates"]:
                seq_panel["exact_better_than_fifo"] += 1
            if exact["compile_gates"] < mand["compile_gates"]:
                seq_panel["exact_better_than_mandatory"] += 1
            rb = bel["compile_gates"] - exact["compile_gates"]
            rl = lru["compile_gates"] - exact["compile_gates"]
            rf = fifo["compile_gates"] - exact["compile_gates"]
            seq_panel["total_belady_regret_gates"] += rb
            seq_panel["max_belady_regret_gates"] = max(seq_panel["max_belady_regret_gates"], rb)
            seq_panel["total_lru_regret_gates"] += rl
            seq_panel["total_fifo_regret_gates"] += rf
            seq_panel["total_hits_exact"] += exact["hits"]
            seq_panel["total_misses_exact"] += exact["misses"]
        # No-eviction agreement at full capacity.
        seq_panel["full_capacity_checks"] += 1
        pols = [
            lib.cache_dp(seq, types, full_cap)["compile_gates"],
            lib.cache_belady(seq, types, full_cap)["compile_gates"],
            lib.cache_lru(seq, types, full_cap)["compile_gates"],
            lib.cache_fifo(seq, types, full_cap)["compile_gates"],
            lib.cache_full(seq, types)["compile_gates"],
        ]
        if len(set(pols)) == 1:
            seq_panel["full_capacity_policy_agreement"] += 1

    return {
        "type_ids": [t["id"] for t in types],
        "program_storage_bits": p_sizes,
        "program_compile_gates": [int(t["program_compile_gates"]) for t in types],
        "program_runtime_gate_evals": [int(t["program_runtime_gate_evals_per_step"]) for t in types],
        "subset_capacities": subset_caps,
        "witness_sequences": witness_sequences,
        "belady_counterexamples": {
            "ca_bypass_allowed": _compact_belady(belady_ca_bypass),
            "ca_mandatory_insert": _compact_belady(belady_ca_mandatory),
            "abstract_weighted_bypass_allowed": _compact_belady(belady_abstract_bypass),
            "abstract_weighted_mandatory_insert": _compact_belady(belady_abstract_mandatory),
        },
        "seeded_sequence_panel": seq_panel,
    }


def _placement_section(catalog: Sequence[Dict]) -> Dict:
    by_id = _types_by_id(catalog)
    types = [by_id["W2_A"], by_id["W3_A"], by_id["W4_A"]]
    witnesses = []
    witness_specs = [
        ("capacity_binding_partial_beats_all", [[9, 2, 1], [2, 2, 3]], [40, 48], "balanced"),
        ("capacity_binding_partial_beats_all_runtime_moderate", [[9, 2, 1], [2, 2, 3]], [40, 48], "runtime_moderate"),
        ("full_feasible_partial_beats_full_runtime_high", [[1, 4, 3], [1, 5, 2]], [72, 72], "runtime_high"),
    ]
    for name, counts, caps, preset in witness_specs:
        lam, mu = lib.WEIGHT_PRESETS[preset]
        an = lib.placement_analyze(types, counts, caps, H, lib.weights(lam, mu))
        witnesses.append({
            "name": name,
            "type_ids": [t["id"] for t in types],
            "host_counts": counts,
            "host_caps": caps,
            "preset": preset,
            "analysis": an,
        })

    rng = random.Random(SEED + 202)
    cap_pairs = [(40, 40), (40, 48), (48, 48), (56, 56), (72, 72)]
    preset_names = ["balanced", "runtime_moderate", "runtime_high"]
    aggregate = {}
    total_feasible_configs = 0
    for preset in preset_names:
        lam, mu = lib.WEIGHT_PRESETS[preset]
        w = lib.weights(lam, mu)
        stats = {
            "cases": 0,
            "partial_placement_optimum": 0,
            "partial_beats_all_local": 0,
            "full_replicated_feasible": 0,
            "full_replicated_infeasible": 0,
            "partial_beats_all_or_none": 0,
            "partial_beats_host_independent_scalar": 0,
            "tied_optimal_configs": 0,
            "feasible_configs_total": 0,
        }
        for _ in range(40):
            counts = [
                [rng.randint(0, 6) for _ in range(3)]
                for _ in range(2)
            ]
            # Avoid an empty total population in a case.
            if sum(sum(row) for row in counts) == 0:
                counts[0][0] = 1
            caps = list(rng.choice(cap_pairs))
            an = lib.placement_analyze(types, counts, caps, H, w)
            stats["cases"] += 1
            stats["partial_placement_optimum"] += int(an["is_partial_placement"])
            stats["partial_beats_all_local"] += int(an["partial_beats_all_local"])
            stats["full_replicated_feasible"] += int(an["full_replicated"]["feasible"])
            stats["full_replicated_infeasible"] += int(not an["full_replicated"]["feasible"])
            stats["partial_beats_all_or_none"] += int(an["partial_beats_all_or_none"])
            stats["partial_beats_host_independent_scalar"] += int(an["partial_beats_host_independent_scalar"])
            stats["tied_optimal_configs"] += int(an["optimal_config_count"] > 1)
            stats["feasible_configs_total"] += an["feasible_config_count"]
            total_feasible_configs += an["feasible_config_count"]
        aggregate[preset] = stats

    return {
        "type_ids": [t["id"] for t in types],
        "witnesses": witnesses,
        "seeded_placement_panel": {
            "seed": SEED + 202,
            "cases": 40,
            "host_caps_options": [list(c) for c in cap_pairs],
            "aggregate_by_preset": aggregate,
        },
        "feasible_configs_checked": total_feasible_configs,
    }


def main() -> None:
    t0 = time.time()
    catalog = _catalog()
    metric_verification = _metric_verification(catalog)
    homogeneous = _homogeneous_section(catalog)
    static = _static_section(catalog)
    cache = _dynamic_cache_section(catalog)
    placement = _placement_section(catalog)

    results = {
        "meta": {
            "lane": "round5b-lane7-heterogeneous-library",
            "round": "5B",
            "seed": SEED,
            "horizon_default": H,
            "catalog_specs": [
                {"id": tid, "w": w, "rules": list(rules)}
                for tid, w, rules in CATALOG_SPECS
            ],
            "weight_presets": {
                name: {"compile_gates": lam, "runtime_ops": mu}
                for name, (lam, mu) in lib.WEIGHT_PRESETS.items()
            },
            "units": {
                "storage": "bits",
                "compile": "truth-table output-bit evaluations (gates)",
                "program_runtime": "cell-rule gate evaluations per block step",
                "table_runtime": "table lookups per block step",
                "scalar": "total_storage_bits + lambda_compile*compile_gates + mu_runtime*(table_lookups + program_gate_evals)",
            },
            "no_asymptotic_claims": True,
            "commands": [
                "python3 -m experiments.r5b_library.run_benchmark",
                "python3 -m pytest -q tests/test_r5b_library.py",
            ],
        },
        "metric_verification": metric_verification,
        "homogeneous_thresholds": homogeneous,
        "static_library_panels": static,
        "dynamic_cache": cache,
        "multi_host_placement": placement,
        "verification_global": {
            "compiled_program_entries_checked": metric_verification["entries_checked"],
            "compiled_program_mismatches": metric_verification["mismatches"],
            "context4_metric_mismatches": metric_verification["context4_metric_mismatches"],
            "threshold_checks": homogeneous["threshold_checks"],
            "threshold_mismatches": homogeneous["threshold_mismatches"],
            "runtime_weight_critical_mismatches": homogeneous["runtime_weight_critical_mismatches"],
            "static_subset_evaluations": static["subset_evaluations"],
            "static_dp_checks": static["dp_checks"],
            "static_dp_mismatches": static["dp_mismatches"],
            "two_type_grid_points": static["two_type_threshold_grid"]["grid_points"],
            "two_type_prediction_mismatches": static["two_type_threshold_grid"]["prediction_mismatches"],
            "cache_policy_checks": cache["seeded_sequence_panel"]["checks"],
            "cache_exact_worse_than_policies": cache["seeded_sequence_panel"]["exact_worse_than_policies"],
            "placement_feasible_configs_checked": placement["feasible_configs_checked"],
        },
    }
    results = _json_safe(results)
    RESULTS_PATH.write_text(
        json.dumps(results, sort_keys=True, separators=(",", ":")) + "\n"
    )
    digest = _sha256_file(RESULTS_PATH)
    manifest = {
        "files": {
            "results.json": {
                "sha256": digest,
                "bytes": RESULTS_PATH.stat().st_size,
            }
        },
        "source_files": {
            "core.py": _sha256_file(ROOT / "core.py"),
            "run_benchmark.py": _sha256_file(ROOT / "run_benchmark.py"),
        },
        "command": "python3 -m experiments.r5b_library.run_benchmark",
        "seed": SEED,
        "python": platform.python_version(),
        "parameters": {
            "seed": SEED,
            "horizon_default": H,
            "catalog_specs": [
                {"id": tid, "w": w, "rules": list(rules)}
                for tid, w, rules in CATALOG_SPECS
            ],
            "weight_presets": {
                name: {"compile_gates": lam, "runtime_ops": mu}
                for name, (lam, mu) in lib.WEIGHT_PRESETS.items()
            },
        },
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(f"wrote {RESULTS_PATH} ({RESULTS_PATH.stat().st_size} bytes), sha256={digest}")
    print(f"wrote {MANIFEST_PATH}")
    print(f"total wall time {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
