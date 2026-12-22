"""Deterministic benchmark fixtures and summaries for Round-7B lane 9."""

from __future__ import annotations

import time
from typing import Dict, List, Sequence, Tuple

from . import core as c

RELATION_T_CAP = 5
FOLD_T_MAX = 5
LCG_SEED = c.DEFAULT_LCG_SEED

# Selected panel: all 16 affine rules (8 direct trivial + 8 nontrivial affine),
# 8 nonlinear finite-relation candidates, all 6 monotone-fold rules, and 6
# nonlinear rules without a certified shortcut within the declared caps.
SELECTED_RULES: Tuple[int, ...] = (
    0, 2, 4, 8, 15, 17, 18, 19, 30, 45, 51, 57, 60, 64, 85, 90,
    102, 105, 110, 119, 128, 136, 150, 153, 165, 170, 184, 192,
    195, 200, 204, 238, 240, 252, 254, 255,
)
SELECTED_NONLINEAR_RELATION = (2, 4, 8, 17, 19, 64, 119, 200)
SELECTED_NONLINEAR_FOLD = (128, 136, 192, 238, 252, 254)
SELECTED_NONLINEAR_NO_SHORTCUT = (30, 110, 18, 45, 57, 184)

MAIN_GRAMMARS: Tuple[str, ...] = (
    "alt_balanced",
    "seed_balanced",
    "lcg_balanced",
    "lcg_leftfold",
)
SIZES: Tuple[int, ...] = (16, 32)
TIMES: Tuple[int, ...] = (0, 1, 4, 8, 16)
TARGETS: Dict[int, int] = {16: 7, 32: 13}


def rule_family(profile: Dict[str, object]) -> str:
    if profile["is_affine"] and profile["direct"] is not None:
        return "affine_trivial_direct"
    if profile["is_affine"]:
        return "affine_nontrivial"
    if profile["fold"] is not None:
        return "nonlinear_monotone_fold"
    if profile["finite_relation"] is not None:
        return "nonlinear_finite_relation"
    return "nonlinear_no_certified_shortcut"


def compact_profiles(profiles: Dict[int, Dict[str, object]]) -> List[Dict[str, object]]:
    rows: List[Dict[str, object]] = []
    for rule in sorted(profiles):
        p = profiles[rule]
        rel = p["finite_relation"]
        direct = p["direct"]
        rows.append(
            {
                "rule": rule,
                "family": rule_family(p),
                "depends_on": list(p["depends_on"]),  # type: ignore[arg-type]
                "one_sided": p["one_sided"],
                "affine_form": list(p["affine_form"]) if p["affine_form"] is not None else None,
                "is_affine": p["is_affine"],
                "is_homogeneous_linear": p["is_homogeneous_linear"],
                "is_affine_with_offset": p["is_affine_with_offset"],
                "anf_degree": p["anf_degree"],
                "anf_gate_ops": p["anf_gate_ops"],
                "direct_kind": direct["kind"] if direct is not None else None,
                "fold": p["fold"],
                "finite_relation": (
                    {
                        "t": rel["t"],
                        "s": rel["s"],
                        "d": rel["d"],
                        "delta": rel["delta"],
                        "windows_checked": rel["windows_checked"],
                    }
                    if rel is not None
                    else None
                ),
                "has_certified_shortcut": p["has_certified_shortcut"],
            }
        )
    return rows


def grammar_table() -> Dict[str, object]:
    sizes = (16, 32, 64, 128, 256)
    rows = []
    first_below = {}
    for grammar_type in c.GRAMMAR_TYPES:
        first = None
        for n in sizes:
            metrics = c.grammar_metrics(grammar_type, n, LCG_SEED)
            rows.append(metrics)
            if first is None and metrics["program_bits"] < metrics["explicit_bits"]:
                first = n
        first_below[grammar_type] = first
    return {
        "sizes": list(sizes),
        "grammar_types": list(c.GRAMMAR_TYPES),
        "first_size_program_bits_below_explicit": first_below,
        "rows": rows,
    }


def benchmark_grid(
    profiles: Dict[int, Dict[str, object]],
) -> Dict[str, object]:
    grammar_cache: Dict[Tuple[int, str], c.SLP1Grammar] = {}
    for n in SIZES:
        for gt in MAIN_GRAMMARS:
            grammar_cache[(n, gt)] = c.build_grammar(gt, n, LCG_SEED)
    cases: List[Dict[str, object]] = []
    algorithm_case_counts: Dict[str, int] = {}
    failures = 0
    for n in SIZES:
        target = TARGETS[n]
        for gt in MAIN_GRAMMARS:
            grammar = grammar_cache[(n, gt)]
            for rule in SELECTED_RULES:
                profile = profiles[rule]
                names = c.applicable_algorithms(profile)
                for t in TIMES:
                    records: Dict[str, Dict[str, object]] = {}
                    for name in names:
                        rec = c.run_algorithm(name, grammar, profile, n, t, target)
                        records[name] = rec
                        algorithm_case_counts[name] = algorithm_case_counts.get(name, 0) + 1
                    expanded = records["expanded_simulation"]
                    expected_output = int(expanded["output"])
                    mismatched = sorted(
                        name for name, rec in records.items()
                        if int(rec["output"]) != expected_output
                    )
                    failures += len(mismatched)
                    compressed_names = [name for name in names if name != "expanded_simulation"]
                    best_name = min(
                        compressed_names,
                        key=lambda name: (int(records[name]["total_ops"]), name),
                    )
                    best_ops = int(records[best_name]["total_ops"])
                    expanded_ops = int(expanded["total_ops"])
                    cases.append(
                        {
                            "rule": rule,
                            "family": rule_family(profile),
                            "n": n,
                            "grammar_type": gt,
                            "t": t,
                            "target": target,
                            "expanded_output": expected_output,
                            "algorithms": {
                                name: c.compact_algorithm_record(rec)
                                for name, rec in records.items()
                            },
                            "best_compressed_algorithm": best_name,
                            "best_compressed_total_ops": best_ops,
                            "expanded_total_ops": expanded_ops,
                            "expanded_over_best": {
                                "num": expanded_ops,
                                "den": best_ops,
                                "defined": best_ops > 0,
                            },
                            "output_mismatch_algorithms": mismatched,
                            "output_match": not mismatched,
                        }
                    )
    canonical_ratios = _canonical_ratio_rows(cases)
    return {
        "parameters": {
            "rules": list(SELECTED_RULES),
            "grammars": list(MAIN_GRAMMARS),
            "sizes": list(SIZES),
            "times": list(TIMES),
            "targets": {str(k): v for k, v in TARGETS.items()},
            "lcg_seed": LCG_SEED,
        },
        "case_count": len(cases),
        "algorithm_case_counts": algorithm_case_counts,
        "output_mismatch_count": failures,
        "cases": cases,
        "canonical_ratio_rows": canonical_ratios,
    }


def _canonical_ratio_rows(cases: Sequence[Dict[str, object]]) -> List[Dict[str, object]]:
    index = {
        (case["rule"], case["n"], case["grammar_type"], case["t"]): case
        for case in cases
    }
    rows: List[Dict[str, object]] = []
    for rule in SELECTED_RULES:
        alt = index[(rule, 32, "alt_balanced", 8)]
        left = index[(rule, 32, "lcg_leftfold", 8)]
        row = {
            "rule": rule,
            "family": alt["family"],
            "n": 32,
            "t": 8,
            "target": TARGETS[32],
            "alt_expanded_ops": alt["expanded_total_ops"],
            "alt_best_algorithm": alt["best_compressed_algorithm"],
            "alt_best_ops": alt["best_compressed_total_ops"],
            "alt_expanded_over_best": alt["expanded_over_best"],
            "alt_cone_ops": alt["algorithms"]["cone_query"]["total_ops"],
            "alt_expanded_over_cone": {
                "num": alt["expanded_total_ops"],
                "den": alt["algorithms"]["cone_query"]["total_ops"],
                "defined": True,
            },
            "left_expanded_ops": left["expanded_total_ops"],
            "left_best_algorithm": left["best_compressed_algorithm"],
            "left_best_ops": left["best_compressed_total_ops"],
            "left_expanded_over_best": left["expanded_over_best"],
            "left_cone_ops": left["algorithms"]["cone_query"]["total_ops"],
            "left_expanded_over_cone": {
                "num": left["expanded_total_ops"],
                "den": left["algorithms"]["cone_query"]["total_ops"],
                "defined": True,
            },
        }
        rows.append(row)
    return rows


def accounting_examples(profiles: Dict[int, Dict[str, object]]) -> List[Dict[str, object]]:
    samples = [
        (90, "alt_balanced", 32, 8, 13),
        (90, "lcg_leftfold", 32, 8, 13),
        (128, "alt_balanced", 32, 8, 13),
        (4, "alt_balanced", 32, 8, 13),
        (30, "alt_balanced", 32, 8, 13),
        (0, "alt_balanced", 32, 8, 13),
    ]
    out: List[Dict[str, object]] = []
    for rule, gt, n, t, target in samples:
        grammar = c.build_grammar(gt, n, LCG_SEED)
        profile = profiles[rule]
        algorithms: Dict[str, Dict[str, object]] = {}
        for name in c.applicable_algorithms(profile):
            rec = c.run_algorithm(name, grammar, profile, n, t, target)
            algorithms[name] = rec
        expected = int(algorithms["expanded_simulation"]["output"])
        out.append(
            {
                "rule": rule,
                "family": rule_family(profile),
                "grammar_type": gt,
                "n": n,
                "t": t,
                "target": target,
                "expected_output": expected,
                "all_outputs_match": all(
                    int(rec["output"]) == expected for rec in algorithms.values()
                ),
                "algorithms": algorithms,
            }
        )
    return out


def reversal_summary(cases: Sequence[Dict[str, object]]) -> Dict[str, object]:
    index = {
        (case["rule"], case["n"], case["grammar_type"], case["t"]): case
        for case in cases
    }
    generic_cone_reversals: List[Dict[str, object]] = []
    best_loses: List[Dict[str, object]] = []
    for rule in SELECTED_RULES:
        for n in SIZES:
            for t in TIMES:
                alt = index[(rule, n, "alt_balanced", t)]
                left = index[(rule, n, "lcg_leftfold", t)]
                cone_alt = int(alt["algorithms"]["cone_query"]["total_ops"])
                cone_left = int(left["algorithms"]["cone_query"]["total_ops"])
                exp_alt = int(alt["expanded_total_ops"])
                exp_left = int(left["expanded_total_ops"])
                if cone_alt < exp_alt and cone_left > exp_left:
                    generic_cone_reversals.append(
                        {
                            "rule": rule,
                            "n": n,
                            "t": t,
                            "cone_alt_ops": cone_alt,
                            "cone_left_ops": cone_left,
                            "expanded_alt_ops": exp_alt,
                            "expanded_left_ops": exp_left,
                        }
                    )
                best_left = int(left["best_compressed_total_ops"])
                if best_left > exp_left:
                    best_loses.append(
                        {
                            "rule": rule,
                            "n": n,
                            "t": t,
                            "best_algorithm": left["best_compressed_algorithm"],
                            "best_ops": best_left,
                            "expanded_ops": exp_left,
                        }
                    )
    return {
        "cases_scanned": len(SELECTED_RULES) * len(SIZES) * len(TIMES),
        "generic_cone_reversal_count": len(generic_cone_reversals),
        "generic_cone_reversals": generic_cone_reversals,
        "best_compressed_loses_count": len(best_loses),
        "best_compressed_loses": best_loses,
    }


def collect_timings(
    profiles: Dict[int, Dict[str, object]],
    repeats: int = 7,
) -> Dict[str, object]:
    """Wall-clock timings, deliberately separate from deterministic results."""
    samples = [
        (0, "alt_balanced"),
        (90, "alt_balanced"),
        (128, "alt_balanced"),
        (30, "alt_balanced"),
        (90, "lcg_leftfold"),
        (30, "lcg_leftfold"),
    ]
    rows: List[Dict[str, object]] = []
    for rule, gt in samples:
        grammar = c.build_grammar(gt, 32, LCG_SEED)
        profile = profiles[rule]
        for t in (1, 8):
            target = TARGETS[32]
            for name in c.applicable_algorithms(profile):
                def run_once() -> int:
                    rec = c.run_algorithm(name, grammar, profile, 32, t, target)
                    return int(rec["total_ops"])

                run_once()  # warm up
                ns_samples: List[int] = []
                ops_value = 0
                for _ in range(repeats):
                    t0 = time.perf_counter_ns()
                    ops_value = run_once()
                    t1 = time.perf_counter_ns()
                    ns_samples.append(t1 - t0)
                ns_samples.sort()
                median_ns = ns_samples[len(ns_samples) // 2]
                rows.append(
                    {
                        "rule": rule,
                        "grammar_type": gt,
                        "n": 32,
                        "t": t,
                        "target": target,
                        "algorithm": name,
                        "repeats": repeats,
                        "median_ns": median_ns,
                        "min_ns": ns_samples[0],
                        "max_ns": ns_samples[-1],
                        "total_ops": ops_value,
                    }
                )
    return {
        "note": (
            "Wall-clock nanoseconds on the run machine; machine- and "
            "implementation-dependent.  This file is deliberately excluded "
            "from the deterministic manifest hash; exact operation counts in "
            "results.json are the reproducible time evidence."
        ),
        "repeats": repeats,
        "rows": rows,
    }
