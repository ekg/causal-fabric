"""Operational compressed spacetime query benchmark for Round 7, lane 10.

All comparisons are exact declared counters (rule evaluations, SLP node
inspections, support XOR insertions, metadata visits) and exact declared memory
bits.  No wall-clock timing, sampling or floating point enters a certificate.
Finite caps are declared in the returned data and reproduced by the test suite.
"""

from __future__ import annotations

import copy
import json
from collections import Counter
from pathlib import Path

from . import ca
from . import grammars as gr
from .evaluate_queue import evaluate_queue, evaluate_queue_file
from .slp import ceil_log2, expansion_ops

REPO_ROOT = Path(__file__).resolve().parents[2]

VERIFY_SMALL_N_MAX = 10
VERIFY_SMALL_T_MAX = 6
VERIFY_MEDIUM_GRIDS = [
    {"N": 32, "T_values": [0, 1, 2, 3, 5, 8, 12], "grammars": ["periodic_01", "single_seed", "thue_morse_k5", "lcg"]},
    {"N": 64, "T_values": [0, 1, 2, 4], "grammars": ["periodic_01", "thue_morse_k6"]},
]
ADDITIVE_K_MAX = 10
NONLINEAR_K_MAX = 8
LARGE_N = 1 << 30


def _grammar_rows_for_n(n: int, include_lcg: bool = True) -> list[gr.GrammarRow]:
    rows = [
        gr.all_zero(n),
        gr.all_one(n),
        gr.single_seed(n, n // 2),
    ]
    if n % 2 == 0:
        rows.append(gr.periodic_01(n))
    if n & (n - 1) == 0:
        rows.append(gr.thue_morse(n.bit_length() - 1))
    fib_lengths = gr.fibonacci_lengths(8)
    if n in fib_lengths:
        rows.append(gr.fibonacci(fib_lengths.index(n)))
    if include_lcg:
        rows.append(gr.lcg_row(n))
    return rows


def _small_rows() -> list[gr.GrammarRow]:
    rows: list[gr.GrammarRow] = []
    for n in range(1, VERIFY_SMALL_N_MAX + 1):
        rows.extend(_grammar_rows_for_n(n))
    return rows


def _verification_grid(
    rows_with_t: list[tuple[gr.GrammarRow, list[int]]],
    label: str,
) -> dict:
    support_cache: dict[tuple[int, int, int], dict] = {}
    algorithm_cell_checks: Counter = Counter()
    formula_checks = 0
    failure_count = 0
    failures: list[str] = []

    def fail(message: str) -> None:
        nonlocal failure_count
        failure_count += 1
        if len(failures) < 30:
            failures.append(message)

    def check_formula(condition: bool, message: str) -> None:
        nonlocal formula_checks
        formula_checks += 1
        if not condition:
            fail(message)

    def compare_bit(algorithm: str, predicted: int, expected: int, context: str) -> None:
        algorithm_cell_checks[algorithm] += 1
        if predicted != expected:
            fail(f"{algorithm} bit mismatch {context}: {predicted} != {expected}")

    for row, t_values in rows_with_t:
        n = row.n
        g = row.g
        gb = row.bits["total_bits"]
        expanded = row.slp.expand(row.root)
        if len(expanded) != n:
            fail(f"grammar {row.name} expands to {len(expanded)} != {n}")
            continue
        for rule in ca.BENCHMARK_RULES:
            for T in t_values:
                brute = ca.evolve(expanded, T, rule)
                profile = None
                if ca.RULE_INFO[rule]["D"] is not None:
                    key = (n, rule, T)
                    if key not in support_cache:
                        support_cache[key] = ca.additive_support_profile(n, rule, T)
                    profile = support_cache[key]
                # Expanded full baseline: execute once per (row, rule, T).
                target0 = (n - 1) // 2
                ef = ca.expanded_full_prediction(
                    row.slp, row.root, n, rule, T, target0, gb
                )
                compare_bit(
                    "expanded_full",
                    ef["predicted_bit"],
                    brute[target0],
                    f"{row.name} rule={rule} T={T} target={target0}",
                )
                check_formula(
                    ef["time_ops"] == expansion_ops(n) + T * n + 1,
                    f"expanded_full time formula {row.name} rule={rule} T={T}",
                )
                expected_ef_mem = max(gb + n, 2 * n if T > 0 else n)
                check_formula(
                    ef["memory_bits"] == expected_ef_mem,
                    f"expanded_full memory formula {row.name} rule={rule} T={T}",
                )
                for target in range(n):
                    context = f"{row.name} rule={rule} T={T} target={target}"
                    ec = ca.expanded_cone_prediction(
                        row.slp, row.root, n, rule, T, target, gb
                    )
                    compare_bit("expanded_cone", ec["predicted_bit"], brute[target], context)
                    cc = ca.compressed_cone_prediction(
                        row.slp, row.root, n, rule, T, target, gb
                    )
                    compare_bit("compressed_cone_slp", cc["predicted_bit"], brute[target], context)
                    expected_E = ca.cone_rule_evals(n, T)
                    expected_B = ca.cone_base_queries(n, T)
                    check_formula(
                        cc["rule_evals"] == expected_E
                        and ec["rule_evals"] == expected_E,
                        f"cone rule-eval formula {context}",
                    )
                    check_formula(
                        cc["base_queries"] == expected_B
                        and ec["base_queries"] == expected_B,
                        f"cone base-query formula {context}",
                    )
                    check_formula(
                        cc["time_ops"] == cc["base_visits"] + cc["rule_evals"] + 1,
                        f"compressed cone time formula {context}",
                    )
                    check_formula(
                        cc["memory_bits"] == gb + cc["peak_layer_terms"],
                        f"compressed cone memory formula {context}",
                    )
                    check_formula(
                        ec["time_ops"] == expansion_ops(n) + expected_B + expected_E + 1,
                        f"expanded cone time formula {context}",
                    )
                    check_formula(
                        ec["memory_bits"]
                        == max(gb + n, n + expected_B, ec["peak_layer_terms"]),
                        f"expanded cone memory formula {context}",
                    )
                    check_formula(
                        ec["peak_layer_terms"] == cc["peak_layer_terms"],
                        f"cone peak-layer identity {context}",
                    )
                    if profile is not None:
                        ad = ca.additive_prediction(
                            row.slp, row.root, n, rule, T, target, gb, profile
                        )
                        compare_bit("compressed_additive", ad["predicted_bit"], brute[target], context)
                        D = ca.RULE_INFO[rule]["D"]
                        bound = min(n, len(D) ** profile["popcount_T"])
                        check_formula(
                            profile["support_size"] <= bound,
                            f"support bound {context}: {profile['support_size']} > {bound}",
                        )
                        check_formula(
                            ad["time_ops"]
                            == profile["factor_ops"] + profile["conv_ops"] + ad["slp_visits"] + 1,
                            f"additive time formula {context}",
                        )
                        check_formula(
                            ad["memory_bits"]
                            == gb + profile["peak_terms"] * max(1, ceil_log2(n)),
                            f"additive memory formula {context}",
                        )
                        check_formula(
                            ad["slp_queries"] == profile["support_size"],
                            f"additive query count {context}",
                        )
                    tr = ca.trivial_prediction(
                        row.slp, row.root, n, rule, T, target, gb
                    )
                    if tr is not None:
                        compare_bit("compressed_trivial", tr["predicted_bit"], brute[target], context)
                        check_formula(
                            tr["time_ops"] >= 1 and tr["memory_bits"] >= gb,
                            f"trivial lower bounds {context}",
                        )
                        if ca.RULE_INFO[rule]["closed_form"] == "and_cone" and T >= 1:
                            check_formula(
                                tr["window_length"] == min(n, 2 * T + 1),
                                f"rule128 window length {context}",
                            )
    return {
        "label": label,
        "failure_count": failure_count,
        "failures": failures,
        "formula_checks": formula_checks,
        "cell_comparisons": dict(sorted(algorithm_cell_checks.items())),
        "cell_comparisons_total": sum(algorithm_cell_checks.values()),
        "rows_checked": len(rows_with_t),
        "total_checks": formula_checks + sum(algorithm_cell_checks.values()),
    }


def verification_battery() -> dict:
    small = _verification_grid(
        [(row, list(range(VERIFY_SMALL_T_MAX + 1))) for row in _small_rows()],
        "small_exhaustive",
    )
    medium_specs = []
    for spec in VERIFY_MEDIUM_GRIDS:
        n = spec["N"]
        rows = []
        for name in spec["grammars"]:
            if name == "periodic_01":
                rows.append(gr.periodic_01(n))
            elif name == "single_seed":
                rows.append(gr.single_seed(n, n // 3))
            elif name == "thue_morse_k5":
                rows.append(gr.thue_morse(5))
            elif name == "thue_morse_k6":
                rows.append(gr.thue_morse(6))
            elif name == "lcg":
                rows.append(gr.lcg_row(n))
            else:
                raise ValueError(name)
        medium_specs.extend([(row, list(spec["T_values"])) for row in rows])
    medium = _verification_grid(medium_specs, "medium_targeted")
    failure_count = small["failure_count"] + medium["failure_count"]
    return {
        "failure_count": failure_count,
        "total_checks": small["total_checks"] + medium["total_checks"],
        "formula_checks": small["formula_checks"] + medium["formula_checks"],
        "cell_comparisons_total": small["cell_comparisons_total"]
        + medium["cell_comparisons_total"],
        "caps": {
            "small_N": [1, VERIFY_SMALL_N_MAX],
            "small_T": [0, VERIFY_SMALL_T_MAX],
            "medium_grids": VERIFY_MEDIUM_GRIDS,
        },
        "batteries": {"small_exhaustive": small, "medium_targeted": medium},
    }


def large_closed_form_checks() -> dict:
    """Exact checks at N=2^30 where expanded simulation has >=2^59 ops."""
    n = LARGE_N
    tm = gr.thue_morse(30)
    p01 = gr.periodic_01(n)
    one = gr.all_one(n)
    zero = gr.all_zero(n)
    analytic = {
        "thue_morse": (tm, lambda p: p.bit_count() & 1, False),
        "periodic_01": (p01, lambda p: p & 1, False),
        "all_one": (one, lambda p: 1, True),
        "all_zero": (zero, lambda p: 0, False),
    }
    positions = [
        0,
        1,
        2,
        3,
        7,
        n - 1,
        n // 2,
        n // 3,
        n // 2 + 12345,
        123456789 % n,
        987654321 % n,
    ]
    point_checks = 0
    trivial_checks = 0
    additive_checks = 0
    counter_checks = 0
    failure_count = 0
    failures: list[str] = []
    examples: list[dict] = []

    def fail(message: str) -> None:
        nonlocal failure_count
        failure_count += 1
        if len(failures) < 30:
            failures.append(message)

    def check(condition: bool, message: str, counter: str) -> None:
        nonlocal counter_checks
        counter_checks += 1
        if not condition:
            fail(message)

    # 1. SLP point queries against analytic row formulas at N=2^30.
    for name, (row, bit_at, _all_one) in analytic.items():
        g = row.g
        for pos in positions:
            bit, visits = row.slp.point_query(row.root, pos)
            point_checks += 1
            check(bit == bit_at(pos), f"point bit {name} pos={pos}: {bit} != {bit_at(pos)}", "point")
            check(1 <= visits <= g, f"point visits {name} pos={pos}: {visits} > g={g}", "visits")

    # 2. Trivial/affine/nilpotent closed forms at huge horizons and positions.
    trivial_rules = [0, 51, 128, 170, 204, 240, 255]
    huge_T_values = [0, 1, 2, 3, 7, 1 << 29, n - 1, n + 5]
    targets = [0, 1, 1 << 29, n - 1, 123456789 % n]
    for name, (row, bit_at, all_one_flag) in analytic.items():
        g = row.g
        gb = row.bits["total_bits"]
        for rule in trivial_rules:
            for T in huge_T_values:
                for target in targets:
                    tr = ca.trivial_prediction(
                        row.slp, row.root, n, rule, T, target, gb
                    )
                    if tr is None:
                        fail(f"missing trivial predictor rule={rule}")
                        continue
                    closed = ca.RULE_INFO[rule]["closed_form"]
                    if closed == "constant_zero":
                        expected = bit_at(target) if T == 0 else 0
                    elif closed == "constant_one":
                        expected = bit_at(target) if T == 0 else 1
                    elif closed == "not_center":
                        expected = bit_at(target) ^ (T & 1)
                    elif closed == "identity":
                        expected = bit_at(target)
                    elif closed == "shift_plus_T":
                        expected = bit_at((target + T) % n)
                    elif closed == "shift_minus_T":
                        expected = bit_at((target - T) % n)
                    elif closed == "and_cone":
                        expected = bit_at(target) if T == 0 else (1 if all_one_flag else 0)
                    else:
                        raise ValueError(closed)
                    trivial_checks += 1
                    check(
                        tr["predicted_bit"] == expected,
                        f"trivial bit {name} rule={rule} T={T} target={target}: "
                        f"{tr['predicted_bit']} != {expected}",
                        "trivial",
                    )
                    if closed in ("constant_zero", "constant_one") and T >= 1:
                        check(
                            tr["time_ops"] == 1 and tr["slp_queries"] == 0,
                            f"constant counters {name} rule={rule} T={T}",
                            "trivial_counters",
                        )
                    elif closed in (
                        "not_center",
                        "identity",
                        "shift_plus_T",
                        "shift_minus_T",
                    ):
                        check(
                            tr["slp_queries"] == 1
                            and tr["time_ops"] == tr["slp_visits"] + 1
                            and tr["slp_visits"] <= g,
                            f"point trivial counters {name} rule={rule} T={T}",
                            "trivial_counters",
                        )
                    elif closed == "and_cone" and T >= 1:
                        check(
                            tr["metadata_prep_ops"] == g,
                            f"rule128 metadata prep {name} T={T}",
                            "trivial_counters",
                        )
                        if 2 * T + 1 >= n:
                            check(
                                tr["window_length"] == n
                                and tr["range_visits"] == 0
                                and tr["time_ops"] == g + 1,
                                f"rule128 full-window counters {name} T={T}",
                                "trivial_counters",
                            )
                        else:
                            check(
                                tr["window_length"] == 2 * T + 1
                                and tr["range_visits"] > 0
                                and tr["time_ops"] == g + tr["range_visits"] + 1,
                                f"rule128 range counters {name} T={T}",
                                "trivial_counters",
                            )
                    if name in ("thue_morse", "periodic_01") and rule in (51, 128) and T in (1, 1 << 29):
                        examples.append(
                            {
                                "grammar": name,
                                "rule": rule,
                                "T": T,
                                "target": target,
                                "predicted_bit": tr["predicted_bit"],
                                "time_ops": tr["time_ops"],
                                "memory_bits": tr["memory_bits"],
                                "metadata_prep_ops": tr.get("metadata_prep_ops", 0),
                                "range_visits": tr.get("range_visits", 0),
                            }
                        )

    # 3. Additive sparse-support exact checks at N=2^30.
    additive_rules = [60, 90, 102, 150, 170, 204, 240]
    additive_T_values = [
        0,
        1,
        2,
        (1 << 29),
        (1 << 29) + (1 << 28),
        (1 << 29) + (1 << 28) + (1 << 27),
    ]
    additive_targets = [0, 1 << 29, n - 1, 123456789 % n]
    for name in ("thue_morse", "periodic_01"):
        row, bit_at, _ = analytic[name]
        gb = row.bits["total_bits"]
        for rule in additive_rules:
            for T in additive_T_values:
                profile = ca.additive_support_profile(n, rule, T)
                p = profile["popcount_T"]
                D = ca.RULE_INFO[rule]["D"]
                upper = min(n, len(D) ** p)
                check(
                    profile["support_size"] <= upper,
                    f"additive support bound {name} rule={rule} T={T}: "
                    f"{profile['support_size']} > {upper}",
                    "additive_support",
                )
                for target in additive_targets:
                    ad = ca.additive_prediction(
                        row.slp, row.root, n, rule, T, target, gb, profile
                    )
                    expected = 0
                    for d in profile["support"]:
                        expected ^= bit_at((target - d) % n)
                    additive_checks += 1
                    check(
                        ad["predicted_bit"] == expected,
                        f"additive bit {name} rule={rule} T={T} target={target}: "
                        f"{ad['predicted_bit']} != {expected}",
                        "additive",
                    )
                    check(
                        ad["time_ops"]
                        == profile["factor_ops"] + profile["conv_ops"] + ad["slp_visits"] + 1,
                        f"additive time counters {name} rule={rule} T={T}",
                        "additive_counters",
                    )
                    check(
                        ad["memory_bits"]
                        == gb + profile["peak_terms"] * max(1, ceil_log2(n)),
                        f"additive memory counters {name} rule={rule} T={T}",
                        "additive_counters",
                    )
                    if name == "thue_morse" and target == 0 and T == (1 << 29):
                        examples.append(
                            {
                                "grammar": name,
                                "rule": rule,
                                "T": T,
                                "target": target,
                                "predicted_bit": ad["predicted_bit"],
                                "support_size": ad["support_size"],
                                "support": ad["support"],
                                "time_ops": ad["time_ops"],
                                "memory_bits": ad["memory_bits"],
                            }
                        )
        # Exact predicted supports for the single-bit horizon T=2^29.
        T = 1 << 29
        expected_supports = {
            60: (0, T),
            90: (),
            102: (0, T),
            150: (0,),
            170: (T,),
            204: (0,),
            240: (T,),
        }
        for rule in additive_rules:
            profile = ca.additive_support_profile(n, rule, T)
            check(
                profile["support"] == expected_supports[rule],
                f"exact support at T=2^29 rule={rule}: {profile['support']} != {expected_supports[rule]}",
                "additive_support_exact",
            )

    expansion_lower_bound = expansion_ops(n) + (1 << 29) * n + 1
    return {
        "N": n,
        "N_log2": 30,
        "failure_count": failure_count,
        "failures": failures,
        "point_checks": point_checks,
        "trivial_checks": trivial_checks,
        "additive_checks": additive_checks,
        "counter_checks": counter_checks,
        "total_checks": point_checks + trivial_checks + additive_checks + counter_checks,
        "explicit_expansion_infeasible": True,
        "explicit_expansion_time_ops_lower_bound_at_T_2p29": expansion_lower_bound,
        "grammar_node_counts": {
            "thue_morse": tm.g,
            "periodic_01": p01.g,
            "all_one": one.g,
            "all_zero": zero.g,
        },
        "grammar_bits": {
            "thue_morse": tm.bits["total_bits"],
            "periodic_01": p01.bits["total_bits"],
            "all_one": one.bits["total_bits"],
            "all_zero": zero.bits["total_bits"],
        },
        "examples": examples,
    }


def _full_expanded_counts(n: int, T: int, grammar_bits: int) -> dict:
    return {
        "time_ops": expansion_ops(n) + T * n + 1,
        "memory_bits": max(grammar_bits + n, 2 * n if T > 0 else n),
        "rule_evals": T * n,
        "expansion_ops": expansion_ops(n),
    }


def _cone_expanded_counts(n: int, T: int, grammar_bits: int, peak_layer_terms: int) -> dict:
    B = ca.cone_base_queries(n, T)
    E = ca.cone_rule_evals(n, T)
    return {
        "time_ops": expansion_ops(n) + B + E + 1,
        "memory_bits": max(grammar_bits + n, n + B, peak_layer_terms),
        "rule_evals": E,
        "base_queries": B,
        "peak_layer_terms": peak_layer_terms,
        "expansion_ops": expansion_ops(n),
    }


def additive_scaling_table(k_max: int = ADDITIVE_K_MAX) -> dict:
    rows: list[dict] = []
    support_cache: dict[tuple[int, int, int], dict] = {}
    for k in range(1, k_max + 1):
        n = 3 * (1 << k)
        grammars = [
            gr.periodic_01(n),
            gr.single_seed(n, n // 3),
        ]
        if k <= 5:
            grammars.append(gr.lcg_row(n))
        horizons = [
            ("dense_popcount", (1 << k) - 1),
            ("sparse_power_two", 1 << k),
        ]
        for row in grammars:
            gb = row.bits["total_bits"]
            for horizon_kind, T in horizons:
                expanded = _full_expanded_counts(n, T, gb)
                for rule in (60, 90, 102, 150):
                    key = (n, rule, T)
                    if key not in support_cache:
                        support_cache[key] = ca.additive_support_profile(n, rule, T)
                    profile = support_cache[key]
                    target = n // 2
                    ad = ca.additive_prediction(
                        row.slp, row.root, n, rule, T, target, gb, profile
                    )
                    cc = ca.compressed_cone_prediction(
                        row.slp, row.root, n, rule, T, target, gb
                    )
                    ec = _cone_expanded_counts(n, T, gb, cc["peak_layer_terms"])
                    rows.append(
                        {
                            "family": "additive",
                            "k": k,
                            "N": n,
                            "T": T,
                            "horizon_kind": horizon_kind,
                            "rule": rule,
                            "grammar": row.family,
                            "grammar_name": row.name,
                            "g": row.g,
                            "grammar_bits": gb,
                            "target": target,
                            "additive": {
                                "predicted_bit": ad["predicted_bit"],
                                "time_ops": ad["time_ops"],
                                "memory_bits": ad["memory_bits"],
                                "support_size": ad["support_size"],
                                "popcount_T": ad["popcount_T"],
                                "support_upper_bound": min(
                                    n,
                                    len(ca.RULE_INFO[rule]["D"]) ** ad["popcount_T"],
                                ),
                                "factor_ops": ad["factor_ops"],
                                "conv_ops": ad["conv_ops"],
                                "slp_visits": ad["slp_visits"],
                                "slp_queries": ad["slp_queries"],
                            },
                            "expanded_full": expanded,
                            "compressed_cone_slp": {
                                "time_ops": cc["time_ops"],
                                "memory_bits": cc["memory_bits"],
                                "rule_evals": cc["rule_evals"],
                            },
                            "expanded_cone": ec,
                            "beats_expanded_full_time": ad["time_ops"] < expanded["time_ops"],
                            "beats_expanded_full_memory": ad["memory_bits"]
                            < expanded["memory_bits"],
                        }
                    )
    return {
        "k_max": k_max,
        "rows": rows,
        "row_count": len(rows),
    }


def nonlinear_scaling_table(k_max: int = NONLINEAR_K_MAX) -> dict:
    rows: list[dict] = []
    for k in range(4, k_max + 1):
        n = 1 << k
        grammars = [
            gr.thue_morse(k),
            gr.periodic_01(n),
            gr.single_seed(n, 1 << (k - 2)),
        ]
        if k == 6:
            grammars.append(gr.lcg_row(n))
        horizon_specs = [
            ("small_1", 1),
            ("small_8", 8),
            ("half", n // 2),
            ("full", n),
        ]
        seen_T: set[int] = set()
        for horizon_kind, T in horizon_specs:
            if T in seen_T:
                continue
            seen_T.add(T)
            for row in grammars:
                gb = row.bits["total_bits"]
                expanded = _full_expanded_counts(n, T, gb)
                target = n // 2
                for rule in (30, 110):
                    cc = ca.compressed_cone_prediction(
                        row.slp, row.root, n, rule, T, target, gb
                    )
                    ec = _cone_expanded_counts(n, T, gb, cc["peak_layer_terms"])
                    rows.append(
                        {
                            "family": "nonlinear_cone",
                            "k": k,
                            "N": n,
                            "T": T,
                            "horizon_kind": horizon_kind,
                            "rule": rule,
                            "grammar": row.family,
                            "grammar_name": row.name,
                            "g": row.g,
                            "grammar_bits": gb,
                            "target": target,
                            "compressed_cone_slp": {
                                "predicted_bit": cc["predicted_bit"],
                                "time_ops": cc["time_ops"],
                                "memory_bits": cc["memory_bits"],
                                "rule_evals": cc["rule_evals"],
                                "base_queries": cc["base_queries"],
                                "base_visits": cc["base_visits"],
                                "peak_layer_terms": cc["peak_layer_terms"],
                            },
                            "expanded_full": expanded,
                            "expanded_cone": ec,
                            "beats_expanded_full_time": cc["time_ops"]
                            < expanded["time_ops"],
                            "beats_expanded_full_memory": cc["memory_bits"]
                            < expanded["memory_bits"],
                            "beats_expanded_cone_time": cc["time_ops"]
                            < ec["time_ops"],
                        }
                    )
                for rule in (128, 51, 255):
                    tr = ca.trivial_prediction(
                        row.slp, row.root, n, rule, T, target, gb
                    )
                    rows.append(
                        {
                            "family": "trivial_closed_form",
                            "k": k,
                            "N": n,
                            "T": T,
                            "horizon_kind": horizon_kind,
                            "rule": rule,
                            "grammar": row.family,
                            "grammar_name": row.name,
                            "g": row.g,
                            "grammar_bits": gb,
                            "target": target,
                            "closed_form": tr["closed_form"],
                            "compressed_trivial": {
                                "predicted_bit": tr["predicted_bit"],
                                "time_ops": tr["time_ops"],
                                "memory_bits": tr["memory_bits"],
                                "slp_queries": tr["slp_queries"],
                                "slp_visits": tr["slp_visits"],
                                "metadata_prep_ops": tr.get("metadata_prep_ops", 0),
                                "range_visits": tr.get("range_visits", 0),
                            },
                            "expanded_full": expanded,
                            "beats_expanded_full_time": tr["time_ops"]
                            < expanded["time_ops"],
                            "beats_expanded_full_memory": tr["memory_bits"]
                            < expanded["memory_bits"],
                        }
                    )
    return {
        "k_max": k_max,
        "rows": rows,
        "row_count": len(rows),
    }


def _compact_row(row: dict) -> dict:
    """Small exact summary row used in finite_boundaries."""
    out = {
        "k": row["k"],
        "N": row["N"],
        "T": row["T"],
        "rule": row["rule"],
        "grammar": row["grammar"],
        "horizon_kind": row["horizon_kind"],
        "g": row["g"],
        "grammar_bits": row["grammar_bits"],
    }
    for key in (
        "additive",
        "expanded_full",
        "compressed_cone_slp",
        "expanded_cone",
        "compressed_trivial",
    ):
        if key in row:
            out[key] = row[key]
    return out


def finite_boundaries(additive: dict, nonlinear: dict) -> dict:
    add_rows = additive["rows"]
    nl_rows = nonlinear["rows"]

    # Support-size separation between dense and sparse horizons for each rule.
    dense_support: dict[tuple[int, int], int] = {}
    sparse_support: dict[tuple[int, int], int] = {}
    for row in add_rows:
        key = (row["k"], row["rule"])
        if row["horizon_kind"] == "dense_popcount":
            dense_support[key] = row["additive"]["support_size"]
        else:
            sparse_support[key] = row["additive"]["support_size"]
    support_separation = []
    for rule in (60, 90, 102, 150):
        first = None
        for k in range(1, additive["k_max"] + 1):
            if dense_support[(k, rule)] > sparse_support[(k, rule)]:
                first = {
                    "k": k,
                    "N": 3 * (1 << k),
                    "T_dense": (1 << k) - 1,
                    "T_sparse": 1 << k,
                    "dense_support": dense_support[(k, rule)],
                    "sparse_support": sparse_support[(k, rule)],
                }
                break
        support_separation.append({"rule": rule, "first_separation": first})

    add_time_strict_loss = [
        _compact_row(row)
        for row in add_rows
        if row["additive"]["time_ops"] > row["expanded_full"]["time_ops"]
    ]
    add_time_ties = [
        _compact_row(row)
        for row in add_rows
        if row["additive"]["time_ops"] == row["expanded_full"]["time_ops"]
    ]
    add_mem_strict_loss = [
        _compact_row(row)
        for row in add_rows
        if row["additive"]["memory_bits"] > row["expanded_full"]["memory_bits"]
    ]
    add_mem_ties = [
        _compact_row(row)
        for row in add_rows
        if row["additive"]["memory_bits"] == row["expanded_full"]["memory_bits"]
    ]
    dense_mem_wins = [
        row
        for row in add_rows
        if row["horizon_kind"] == "dense_popcount"
        and row["beats_expanded_full_memory"]
    ]
    first_add_sparse_mem_wins: dict[tuple[str, int], dict] = {}
    for row in sorted(add_rows, key=lambda r: r["k"]):
        if row["horizon_kind"] == "sparse_power_two" and row["beats_expanded_full_memory"]:
            key = (row["grammar"], row["rule"])
            if key not in first_add_sparse_mem_wins:
                first_add_sparse_mem_wins[key] = {
                    "grammar": row["grammar"],
                    "rule": row["rule"],
                    "k": row["k"],
                    "N": row["N"],
                    "T": row["T"],
                    "additive_memory_bits": row["additive"]["memory_bits"],
                    "expanded_full_memory_bits": row["expanded_full"]["memory_bits"],
                }

    def split_rows(rows: list[dict], family: str, mode: str, metrics: str) -> tuple[list[dict], list[dict]]:
        strict = []
        ties = []
        for row in rows:
            if row["family"] != family:
                continue
            if mode == "cone_ec":
                lhs = row["compressed_cone_slp"]["time_ops"]
                rhs = row["expanded_cone"]["time_ops"]
            elif mode == "cone_ef_time":
                lhs = row["compressed_cone_slp"]["time_ops"]
                rhs = row["expanded_full"]["time_ops"]
            elif mode == "cone_ef_mem":
                lhs = row["compressed_cone_slp"]["memory_bits"]
                rhs = row["expanded_full"]["memory_bits"]
            elif mode == "triv_time":
                lhs = row["compressed_trivial"]["time_ops"]
                rhs = row["expanded_full"]["time_ops"]
            elif mode == "triv_mem":
                lhs = row["compressed_trivial"]["memory_bits"]
                rhs = row["expanded_full"]["memory_bits"]
            else:
                raise ValueError(mode)
            if lhs > rhs:
                strict.append(row)
            elif lhs == rhs:
                ties.append(row)
        return strict, ties

    cone_ec_strict, cone_ec_ties = split_rows(nl_rows, "nonlinear_cone", "cone_ec", "time")
    cone_ef_time_strict, cone_ef_time_ties = split_rows(
        nl_rows, "nonlinear_cone", "cone_ef_time", "time"
    )
    cone_ef_mem_strict, cone_ef_mem_ties = split_rows(
        nl_rows, "nonlinear_cone", "cone_ef_mem", "memory"
    )
    triv_time_strict, triv_time_ties = split_rows(
        nl_rows, "trivial_closed_form", "triv_time", "time"
    )
    triv_mem_strict, triv_mem_ties = split_rows(
        nl_rows, "trivial_closed_form", "triv_mem", "memory"
    )

    first_cone_ec_loss: dict[str, dict] = {}
    for row in sorted(nl_rows, key=lambda r: (r["k"], r["T"], r["grammar_name"], r["rule"])):
        if row["family"] != "nonlinear_cone":
            continue
        if row["compressed_cone_slp"]["time_ops"] <= row["expanded_cone"]["time_ops"]:
            continue
        key = row["grammar"]
        if key not in first_cone_ec_loss:
            first_cone_ec_loss[key] = _compact_row(row)
    first_cone_ef_mem_loss: dict[str, dict] = {}
    for row in sorted(nl_rows, key=lambda r: (r["k"], r["T"], r["grammar_name"], r["rule"])):
        if row["family"] != "nonlinear_cone":
            continue
        if row["compressed_cone_slp"]["memory_bits"] <= row["expanded_full"]["memory_bits"]:
            continue
        key = row["grammar"]
        if key not in first_cone_ef_mem_loss:
            first_cone_ef_mem_loss[key] = _compact_row(row)
    first_triv_mem_win: dict[tuple[str, int], dict] = {}
    for row in sorted(nl_rows, key=lambda r: (r["k"], r["T"], r["grammar_name"])):
        if row["family"] != "trivial_closed_form":
            continue
        if row["compressed_trivial"]["memory_bits"] >= row["expanded_full"]["memory_bits"]:
            continue
        key = (row["grammar"], row["rule"])
        if key not in first_triv_mem_win:
            first_triv_mem_win[key] = {
                "grammar": row["grammar"],
                "rule": row["rule"],
                "k": row["k"],
                "N": row["N"],
                "T": row["T"],
                "grammar_name": row["grammar_name"],
                "trivial_memory_bits": row["compressed_trivial"]["memory_bits"],
                "expanded_full_memory_bits": row["expanded_full"]["memory_bits"],
            }

    return {
        "additive": {
            "support_dense_vs_sparse_first_separation": support_separation,
            "time_strict_losses_vs_expanded_full": add_time_strict_loss,
            "time_strict_loss_count": len(add_time_strict_loss),
            "time_tie_count": len(add_time_ties),
            "memory_strict_losses_vs_expanded_full_examples": add_mem_strict_loss[:5],
            "memory_strict_loss_count": len(add_mem_strict_loss),
            "memory_tie_count": len(add_mem_ties),
            "memory_wins_sparse_count": sum(
                1
                for row in add_rows
                if row["horizon_kind"] == "sparse_power_two"
                and row["beats_expanded_full_memory"]
            ),
            "memory_wins_dense_count": len(dense_mem_wins),
            "dense_memory_win_k_max": max(
                [row["k"] for row in dense_mem_wins], default=None
            ),
            "first_sparse_memory_win_by_grammar_rule": [
                value for _, value in sorted(first_add_sparse_mem_wins.items())
            ],
        },
        "nonlinear": {
            "cone_vs_expanded_cone_time_strict_loss_count": len(cone_ec_strict),
            "cone_vs_expanded_cone_time_tie_count": len(cone_ec_ties),
            "first_cone_vs_expanded_cone_time_loss_by_grammar": [
                value for _, value in sorted(first_cone_ec_loss.items())
            ],
            "cone_vs_expanded_full_time_strict_loss_count": len(cone_ef_time_strict),
            "cone_vs_expanded_full_time_tie_count": len(cone_ef_time_ties),
            "first_cone_vs_expanded_full_time_loss": (
                _compact_row(cone_ef_time_strict[0]) if cone_ef_time_strict else None
            ),
            "cone_vs_expanded_full_memory_strict_loss_count": len(cone_ef_mem_strict),
            "cone_vs_expanded_full_memory_tie_count": len(cone_ef_mem_ties),
            "first_cone_vs_expanded_full_memory_loss_by_grammar": [
                value for _, value in sorted(first_cone_ef_mem_loss.items())
            ],
            "trivial_time_strict_loss_count": len(triv_time_strict),
            "trivial_time_tie_count": len(triv_time_ties),
            "trivial_memory_strict_loss_count": len(triv_mem_strict),
            "trivial_memory_tie_count": len(triv_mem_ties),
            "first_trivial_strict_memory_win_by_grammar_rule": [
                value for _, value in sorted(first_triv_mem_win.items())
            ],
        },
    }


def poly_classification() -> dict:
    return {
        "proved_poly": [
            {
                "rules": [0, 255],
                "closed_form": "constant after first step; T=0 falls back to 1 SLP point query",
                "query_cost": "0 SLP queries for T>=1 (time_ops=1); 1 point query for T=0 (<=g node visits)",
                "report_label": "poly_observed_and_proved",
            },
            {
                "rules": [51],
                "closed_form": "w_T[i] = w_0[i] XOR (T mod 2)",
                "query_cost": "exactly 1 SLP point query, at most g node visits, time_ops=visits+1",
                "report_label": "poly_observed_and_proved",
            },
            {
                "rules": [170, 204, 240],
                "closed_form": "w_T[i] = w_0[(i+T) mod N], w_0[i], w_0[(i-T) mod N]",
                "query_cost": "exactly 1 SLP point query, at most g node visits, time_ops=visits+1",
                "report_label": "poly_observed_and_proved",
            },
            {
                "rules": [128],
                "closed_form": "w_T[i] = AND over radius-T cyclic window; full-window case is root all_one",
                "query_cost": "g metadata visits + O(g) range visits for T>=1, 1 point query for T=0; memory grammar_bits + g*(ceil_log2(N+1)+1) + stack bits",
                "report_label": "poly_observed_and_proved",
            },
        ],
        "conditional_additive_support": {
            "rules": [60, 90, 102, 150],
            "exact_formula": "time_ops = factor_ops + conv_ops + sum exact SLP point visits + 1; support_size <= min(N, |D|^popcount(T)); conv_ops <= sum over set bits |support_before|*|factor|; memory = grammar_bits + peak_terms*ceil_log2(N)",
            "poly_observed_regime": "popcount(T) = O(log log T) (e.g. T a power of two gives support_size <= |D| <= 3), so time is poly(g, log T) and memory poly(grammar_bits)",
            "poly_failure": "N=3*2^k, T=2^k-1, grammars periodic_01/single_seed with g=O(k): for rules 60/90/102 support_size = T+1 = 2^k exactly (proved; no wrap because 2T<N), so slp_visits >= support_size = T+1 = 2^k, exponential in log T= k; additive memory uses peak_terms*ceil_log2(N) = Theta(N*k) for N=3*2^k",
            "rule_150_note": "exact dense support sequence for k=1..10 is 3,5,11,21,43,85,171,341,683,1365 (nearly doubles each k); upper bound 3^k; exact values proved finite, asymptotic recurrence not claimed here",
            "report_label": "poly_conditional_on_popcount; fails on proved dense family for 60/90/102",
        },
        "nonlinear_cone": {
            "rules": [30, 110],
            "exact_formula": "rule_evals E(N,T)=m^2+(T-m)N with m=min(T,floor(N/2)); base_queries B=min(N,2T+1); time_ops=base_visits+E+1; memory=grammar_bits+peak_layer_terms",
            "fails_poly": "for N>=2T+1, E=T^2 and B=2T+1; along T=2^k with N=3*2^k (or N>=2T+1), time >= T^2 = 2^(2k), not poly(g,logN,logT); for T>=N/2, E approaches N*T",
            "strongest_objection": "This is an upper bound and failure of the declared cone algorithm, not an impossibility theorem for nonlinear compressed prediction; no heuristic search is used as a hardness proof",
            "report_label": "poly_fails_under_declared_cone_algorithm",
        },
        "finite_caps": {
            "verification_small_N_max": VERIFY_SMALL_N_MAX,
            "verification_small_T_max": VERIFY_SMALL_T_MAX,
            "verification_medium_grids": VERIFY_MEDIUM_GRIDS,
            "additive_k_max": ADDITIVE_K_MAX,
            "nonlinear_k_max": NONLINEAR_K_MAX,
            "large_closed_form_N_log2": 30,
        },
    }


def queue_evaluator_self_tests(
    queue_path: Path | str = REPO_ROOT / "mission_queue.json",
    repo_root: Path | str = REPO_ROOT,
) -> dict:
    """Deterministic mutation tests for the queue evaluator."""
    root = Path(repo_root)
    queue = json.loads(Path(queue_path).read_text(encoding="utf-8"))
    cases: list[dict] = []

    def run_case(name: str, mutated: dict, expect_ok: bool, expect_substrings: list[str]) -> None:
        report = evaluate_queue(mutated, root)
        text = "\n".join(report.get("errors", []))
        substring_ok = all(sub in text for sub in expect_substrings)
        passed = report.get("ok") is expect_ok and substring_ok
        cases.append(
            {
                "name": name,
                "ok": report.get("ok"),
                "expected_ok": expect_ok,
                "expected_error_substrings": expect_substrings,
                "substrings_found": substring_ok,
                "passed": passed,
                "error_count": len(report.get("errors", [])),
                "sample_errors": report.get("errors", [])[:3],
                "criteria_summary": report.get("summary", {}).get("criteria", {}),
            }
        )

    baseline = evaluate_queue(queue, root)
    run_case("baseline_committed_queue_passes", copy.deepcopy(queue), True, [])

    q = copy.deepcopy(queue)
    del q["goals"][0]["objective"]
    run_case("missing_goal_objective", q, False, ["objective"])

    q = copy.deepcopy(queue)
    q["goals"][0]["status"] = "banana"
    run_case("invalid_goal_status", q, False, ["status", "banana"])

    q = copy.deepcopy(queue)
    q["goals"][0]["status_label"] = "certain"
    run_case("invalid_status_label", q, False, ["status_label", "certain"])

    q = copy.deepcopy(queue)
    q["goals"][2]["dependencies"].append("GX")
    run_case("unknown_dependency", q, False, ["unknown dependency", "GX"])

    q = copy.deepcopy(queue)
    q["goals"][0]["dependencies"] = ["G2"]
    q["goals"][1]["dependencies"] = ["G1"]
    run_case("dependency_cycle", q, False, ["cycle"])

    q = copy.deepcopy(queue)
    q["goals"][0]["priority"] = 3
    q["goals"][2]["priority"] = 1
    q["priorities"] = ["G3", "G2", "G1"]
    run_case("priority_order_violates_dependency", q, False, ["dependency", "priority"])

    q = copy.deepcopy(queue)
    q["goals"][1]["id"] = "G1"
    run_case("duplicate_goal_id", q, False, ["duplicate goal id"])

    q = copy.deepcopy(queue)
    del q["goals"][0]["stop_rules"][0]["redirect"]
    run_case("stop_rule_missing_redirect", q, False, ["redirect"])

    q = copy.deepcopy(queue)
    q["current_round"] = 7
    q["goals"][0]["last_progress_round"] = 5
    q["goals"][0].pop("obstruction_record", None)
    run_case("two_round_stall_without_obstruction", q, False, ["stalled", "obstruction_record"])

    q = copy.deepcopy(queue)
    done_task = next(
        task for goal in q["goals"] for task in goal["tasks"] if task["id"] == "G2-T5"
    )
    done_task["evidence"].append("experiments/round7_goal_bench/does_not_exist.py")
    run_case("done_task_missing_evidence_file", q, False, ["evidence file missing"])

    q = copy.deepcopy(queue)
    criteria = next(
        crit
        for goal in q["goals"]
        for task in goal["tasks"]
        if task["id"] == "G2-T5"
        for crit in task["acceptance_criteria"]
        if crit["id"] == "G2-T5-A6"
    )
    criteria["allowed_statuses"] = ["conjectural"]
    run_case("done_task_claim_status_mismatch", q, False, ["criterion G2-T5-A6 failed"])

    q = copy.deepcopy(queue)
    q["goals"][0]["acceptance_criteria"][0]["kind"] = "magic"
    run_case("invalid_criterion_kind", q, False, ["kind", "magic"])

    q = copy.deepcopy(queue)
    criteria = next(
        crit
        for goal in q["goals"]
        for task in goal["tasks"]
        if task["id"] == "G2-T5"
        for crit in task["acceptance_criteria"]
        if crit["id"] == "G2-T5-A6"
    )
    criteria["claim_id"] = "G7-L10-C999"
    run_case("missing_claim_id", q, False, ["claim G7-L10-C999 not found"])

    q = copy.deepcopy(queue)
    q["queue_checks"][2]["path"] = "experiments/round7_goal_bench/no_evaluator.py"
    run_case("failed_queue_check", q, False, ["criterion Q-3 failed"])

    failure_count = sum(0 if case["passed"] else 1 for case in cases)
    return {
        "failure_count": failure_count,
        "cases_total": len(cases),
        "cases_passed": sum(1 for case in cases if case["passed"]),
        "baseline_ok": baseline.get("ok") is True,
        "baseline_summary": baseline.get("summary", {}),
        "cases": cases,
    }


def collect() -> dict:
    verification = verification_battery()
    large = large_closed_form_checks()
    additive = additive_scaling_table()
    nonlinear = nonlinear_scaling_table()
    boundaries = finite_boundaries(additive, nonlinear)
    poly = poly_classification()
    return {
        "lane": "round7_goal_bench",
        "status_labels": ca.STATUS_LABELS,
        "cost_units": (
            "exact declared operations: local CA rule evaluations, SLP node "
            "inspections/expansions, support residue computations and XOR "
            "insertions, rule128 metadata/range node visits; exact declared "
            "memory bits (grammar serialization, row/layer buffers, support "
            "entries, metadata/stack); no wall-clock, sampling or floating point"
        ),
        "benchmark_rules": ca.BENCHMARK_RULES,
        "additive_rules": ca.ADDITIVE_RULES,
        "trivial_rules": ca.TRIVIAL_RULES,
        "nonlinear_rules": ca.NONLINEAR_RULES,
        "rule_classification": {str(rule): ca.RULE_INFO[rule] for rule in ca.BENCHMARK_RULES},
        "poly_classification": poly,
        "benchmark": {
            "additive_scaling": additive,
            "nonlinear_scaling": nonlinear,
            "finite_boundaries": boundaries,
        },
        "checks": {
            "verification": verification,
            "large_closed_form": large,
        },
    }
