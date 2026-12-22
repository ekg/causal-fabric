"""Deterministic Round-7 lane-5 example tables and exact ratios."""

from __future__ import annotations

from math import gcd
from typing import Any, Dict, List, Sequence, Tuple

from . import core as c


def exact_ratio(num: int, den: int) -> Dict[str, Any]:
    if den == 0:
        raise ZeroDivisionError
    g = gcd(abs(num), abs(den))
    n = num // g
    d = den // g
    if d < 0:
        n, d = -n, -d
    return {"numerator": n, "denominator": d, "exact": f"{n}/{d}"}


def _lcg_word(n: int, seed: int = 1) -> Tuple[int, ...]:
    x = seed & 0xFFFF
    out = []
    for _ in range(n):
        x = (1103515245 * x + 12345) & 0x7FFFFFFF
        out.append((x >> 16) & 1)
    return tuple(out)


def rule_classification_summary() -> Dict[str, Any]:
    rows = []
    for r in sorted(c.AFFINE_RULES):
        a, b, cc, e = c.affine_coefficients(r)
        rows.append(
            {
                "rule": r,
                "left": a,
                "center": b,
                "right": cc,
                "constant": e,
                "additive": e == 0,
                "linear_part_rule": c.linear_part_rule(r),
                "polynomial_terms": list(c.polynomial_terms(r)),
            }
        )
    return {
        "all_rule_count": 256,
        "affine_count": len(c.AFFINE_RULES),
        "additive_count": len(c.ADDITIVE_RULES),
        "affine_nonlinear_count": len(c.AFFINE_NONLINEAR_RULES),
        "affine_rules": list(c.AFFINE_RULES),
        "additive_rules": list(c.ADDITIVE_RULES),
        "affine_nonlinear_rules": list(c.AFFINE_NONLINEAR_RULES),
        "rows": rows,
    }


def grammar_shape_rows() -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    cases = [
        (3, (0, 1, 1)),
        (4, (1, 0, 0, 1)),
        (5, (1, 1, 0, 1, 0)),
        (8, (1, 0, 1, 1, 0, 0, 1, 0)),
        (12, _lcg_word(12, 23)),
        (16, _lcg_word(16, 29)),
    ]
    for n, word in cases:
        builders: List[Tuple[str, c.SLP1]] = [
            ("balanced", c.slp_from_word(word)),
            ("left_fold", c.slp_left_fold(word)),
        ]
        if n & (n - 1) == 0:
            builders.append(("canonical_dyadic", c.canonical_dyadic_from_word(word)))
            builders.append(("dyadic_delta_0", c.dyadic_delta(n.bit_length() - 1, 0)))
        builders.append(("arbitrary_delta_last", c.slp_delta(n, n - 1)))
        builders.append(("periodic_first_bit", c.slp_periodic(n, word[:1])))
        for name, slp in builders:
            bits = c.slp_program_bits(slp)
            visits = []
            for p in range(n):
                _b, v = c.slp_query(slp, p)
                visits.append(v)
            rows.append(
                {
                    "length": n,
                    "grammar": name,
                    "nodes_reachable": bits["reachable_nodes"],
                    "depth_nodes": c.slp_max_depth(slp),
                    "program_bits": bits["program_bits"],
                    "explicit_bits": n,
                    "explicit_bits_with_header": bits["explicit_bits_with_header"],
                    "min_query_visits": min(visits),
                    "max_query_visits": max(visits),
                    "canonical_dyadic": c.is_canonical_dyadic(slp),
                    "program_bits_to_explicit": exact_ratio(bits["program_bits"], n),
                    "nodes_to_explicit": exact_ratio(bits["reachable_nodes"], n),
                }
            )
    return rows


def expansion_baseline_comparison() -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    cases = [
        (8, _lcg_word(8, 31), 90, 3, 5),
        (16, _lcg_word(16, 37), 90, 4, 9),
        (16, _lcg_word(16, 41), 150, 5, 2),
        (32, _lcg_word(32, 43), 150, 6, 17),
        (32, _lcg_word(32, 47), 60, 5, 11),
        (32, _lcg_word(32, 53), 204, 4, 13),
        (32, _lcg_word(32, 59), 170, 4, 13),
        (32, _lcg_word(32, 61), 102, 5, 11),
        (12, _lcg_word(12, 67), 90, 4, 7),
        (23, _lcg_word(23, 71), 150, 4, 13),
    ]
    for n, word, rule, T, target in cases:
        balanced = c.slp_from_word(word)
        left = c.slp_left_fold(word)
        expanded = c.predict_expanded_baseline(
            balanced, rule, T, target, model="ring", max_len=20000, max_steps=100
        )
        terms = c.predict_slp_terms(balanced, rule, T, target, model="ring")
        cone = c.predict_generic_cone(balanced, rule, T, target, model="ring")
        row: Dict[str, Any] = {
            "length": n,
            "rule": rule,
            "time": T,
            "target": target,
            "canonical_dyadic": c.is_canonical_dyadic(balanced),
            "expanded": expanded,
            "terms_balanced": {
                "bit": terms["bit"],
                "support_size": terms["support_size"],
                "max_support": terms["max_support"],
                "term_updates": terms["term_updates"],
                "terms_in_range": terms["terms_in_range"],
                "slp_queries": terms["slp_queries"],
                "slp_node_visits": terms["slp_node_visits"],
                "declared_term_memory_bits": terms["declared_term_memory_bits"],
            },
            "generic_cone_balanced": {
                "bit": cone["bit"],
                "computed_cells": cone["computed_cells"],
                "rule_evaluations": cone["rule_evaluations"],
                "slp_queries": cone["slp_queries"],
                "slp_node_visits": cone["slp_node_visits"],
            },
            "five_methods_agree": (
                expanded["bit"]
                == terms["bit"]
                == cone["bit"]
            ),
        }
        terms_left = c.predict_slp_terms(left, rule, T, target, model="ring")
        row["terms_left_fold"] = {
            "bit": terms_left["bit"],
            "slp_queries": terms_left["slp_queries"],
            "slp_node_visits": terms_left["slp_node_visits"],
            "grammar_depth": c.slp_max_depth(left),
        }
        if c.is_canonical_dyadic(balanced):
            fast = c.predict_dyadic(balanced, rule, T, target, model="ring")
            row["fast_dyadic"] = {
                "bit": fast["bit"],
                "node_evaluations": fast["node_evaluations"],
                "matrix_multiplications": fast["matrix_multiplications"],
                "matrix_row_operations": fast["matrix_row_operations"],
                "transition_build_levels": fast["transition_build_levels"],
                "declared_memory_bits": fast["declared_memory_bits"],
                "shortcut_zero": fast["shortcut_zero"],
            }
            row["five_methods_agree"] = (
                expanded["bit"] == terms["bit"] == cone["bit"] == fast["bit"]
            )
            row["expansion_rule_evals_to_fast_node_evals"] = exact_ratio(
                expanded["simulation_rule_evaluations"],
                max(1, fast["node_evaluations"]),
            )
            row["expansion_rule_evals_to_terms_visits"] = exact_ratio(
                expanded["simulation_rule_evaluations"],
                max(1, terms["slp_node_visits"]),
            )
            row["expansion_bits_to_program_bits"] = exact_ratio(
                expanded["expanded_row_bits"],
                c.slp_program_bits(balanced)["program_bits"],
            )
        rows.append(row)
    return rows


def large_delta_formula_rows() -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    specs = [
        (16, (1 << 15) - 1, 90, 1),
        (32, (1 << 31) - 1, 90, 12345),
        (64, (1 << 63) - 1, 90, 987654321),
        (64, (1 << 62) + (1 << 17) + (1 << 3) + 1, 150, 3),
        (96, (1 << 95) - 1, 60, 11),
        (96, (1 << 94) + (1 << 20) + 3, 102, 7),
        (128, (1 << 127) - 1, 204, 5),
        (128, (1 << 126) + (1 << 5) + 1, 170, 5),
    ]
    for H, T, rule, seed_pos in specs:
        N = 1 << H
        slp = c.dyadic_delta(H, seed_pos)
        bits = c.slp_program_bits(slp)
        target_ring = (seed_pos + T) % N
        fast = c.predict_dyadic(slp, rule, T, target_ring, model="ring")
        formula = c.predict_delta_formula(
            rule, T, target_ring, model="ring", N=N, seed_pos=seed_pos
        )
        row: Dict[str, Any] = {
            "height": H,
            "ring_width": N,
            "time": T,
            "time_bits": T.bit_length(),
            "rule": rule,
            "seed_pos": seed_pos,
            "target": target_ring,
            "grammar_nodes": bits["reachable_nodes"],
            "grammar_program_bits": bits["program_bits"],
            "grammar_program_bits_to_explicit": exact_ratio(bits["program_bits"], N),
            "grammar_nodes_to_explicit": exact_ratio(bits["reachable_nodes"], N),
            "fast_dyadic": {
                "bit": fast["bit"],
                "node_evaluations": fast["node_evaluations"],
                "matrix_multiplications": fast["matrix_multiplications"],
                "matrix_row_operations": fast["matrix_row_operations"],
                "transition_build_levels": fast["transition_build_levels"],
                "high_levels_processed": fast["high_levels_processed"],
                "declared_memory_bits": fast["declared_memory_bits"],
                "shortcut_zero": fast["shortcut_zero"],
            },
            "delta_formula": {
                "bit": formula["bit"],
                "coefficient_bit_steps": formula["coefficient_bit_steps"],
            },
            "agrees": fast["bit"] == formula["bit"],
            "expansion_row_bits": N,
            "expansion_row_table_bits_with_header": N + c.ceil_log2(N + 1),
            "expansion_ring_simulation_rule_evals": N * T,
            "fast_ops_to_expansion_rule_evals": exact_ratio(
                max(1, fast["node_evaluations"] + fast["matrix_multiplications"]),
                N * T,
            ),
            "program_bits_to_expansion_bits": exact_ratio(bits["program_bits"], N),
        }
        # Independent infinite-line formula at the same grammar/target.
        fast_inf = c.predict_dyadic(slp, rule, T, target_ring, model="infinite")
        formula_inf = c.predict_delta_formula(
            rule, T, target_ring, model="infinite", seed_pos=seed_pos
        )
        row["infinite_line"] = {
            "target": target_ring,
            "fast_bit": fast_inf["bit"],
            "formula_bit": formula_inf["bit"],
            "agrees": fast_inf["bit"] == formula_inf["bit"],
            "high_levels_processed": fast_inf["high_levels_processed"],
            "declared_memory_bits": fast_inf["declared_memory_bits"],
        }
        if rule in c.CLOSED_FORM_RULES:
            closed = c.closed_form_elementary_infinite(
                rule, T, target_ring - seed_pos
            )
            row["closed_form_infinite_bit"] = closed
            row["closed_form_matches"] = closed == formula_inf["bit"]
        rows.append(row)
    return rows


def large_periodic_formula_rows() -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    specs = [
        (2, (1, 0), 32, (1 << 80) + 12345, 90, 0),
        (2, (1, 1), 64, (1 << 100) - 1, 15, 1),
        (4, (1, 0, 1, 1), 32, (1 << 80) + 7, 60, 3),
        (4, (1, 0, 1, 1), 64, (1 << 100) + 99, 150, 9),
        (8, (1, 0, 1, 1, 0, 0, 1, 0), 32, (1 << 80) - 1, 150, 5),
        (8, (1, 0, 1, 1, 0, 0, 1, 0), 40, (1 << 90) + 17, 255, 7),
        (4, (0, 1, 1, 0), 96, (1 << 120) + 3, 102, 2),
    ]
    for period, pattern, H, T, rule, target in specs:
        N = 1 << H
        slp = c.dyadic_periodic_pattern(H, pattern)
        bits = c.slp_program_bits(slp)
        fast = c.predict_dyadic(slp, rule, T, target, model="ring")
        formula = c.periodic_row_formula(pattern, rule, T, target)
        rows.append(
            {
                "period": period,
                "pattern": list(pattern),
                "height": H,
                "ring_width": N,
                "time": T,
                "time_bits": T.bit_length(),
                "rule": rule,
                "target": target,
                "grammar_nodes": bits["reachable_nodes"],
                "grammar_program_bits": bits["program_bits"],
                "program_bits_to_explicit": exact_ratio(bits["program_bits"], N),
                "fast_dyadic": {
                    "bit": fast["bit"],
                    "node_evaluations": fast["node_evaluations"],
                    "matrix_multiplications": fast["matrix_multiplications"],
                    "transition_build_levels": fast["transition_build_levels"],
                    "high_levels_processed": fast["high_levels_processed"],
                    "shortcut_zero": fast["shortcut_zero"],
                    "declared_memory_bits": fast["declared_memory_bits"],
                },
                "periodic_matrix_formula": {
                    "bit": formula["bit"],
                    "matrix_dimension": formula["matrix_dimension"],
                    "matrix_multiplications": formula["matrix_multiplications"],
                    "declared_bit_operations": formula["declared_bit_operations"],
                },
                "agrees": fast["bit"] == formula["bit"],
                "expansion_row_bits": N,
                "expansion_ring_simulation_rule_evals": N * T,
                "fast_ops_to_expansion_rule_evals": exact_ratio(
                    max(1, fast["node_evaluations"] + fast["matrix_multiplications"]),
                    N * T,
                ),
            }
        )
    return rows


def non_dyadic_boundary_rows() -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    periodic3 = tuple((1, 1, 0)[i % 3] for i in range(12))
    periodic3b = tuple((1, 0, 1)[i % 3] for i in range(24))
    specs = [
        (3, (1, 1, 0), 8, 90, 3),
        (5, (1, 0, 1, 1, 0), 6, 150, 4),
        (6, tuple((1, 0, 1)[i % 3] for i in range(6)), 5, 60, 2),
        (7, (1, 1, 0, 1, 0, 0, 1), 4, 102, 6),
        (12, periodic3, 5, 90, 7),
        (24, periodic3b, 4, 150, 13),
    ]
    for n, word, T, rule, target in specs:
        slp = c.slp_from_word(word)
        periodic = c.periodic_row_formula(
            tuple(word[i % 3] for i in range(3)),
            rule,
            T,
            target,
        ) if n % 3 == 0 else None
        expanded = c.predict_expanded_baseline(
            slp, rule, T, target, model="ring", max_len=1000, max_steps=50
        )
        terms = c.predict_slp_terms(slp, rule, T, target, model="ring")
        row = {
            "length": n,
            "length_is_power_of_two": (n & (n - 1)) == 0,
            "rule": rule,
            "time": T,
            "target": target,
            "canonical_dyadic": c.is_canonical_dyadic(slp),
            "grammar_nodes": c.slp_program_bits(slp)["reachable_nodes"],
            "grammar_program_bits": c.slp_program_bits(slp)["program_bits"],
            "explicit_bits": n,
            "expanded_bit": expanded["bit"],
            "terms_bit": terms["bit"],
            "terms_support_size": terms["support_size"],
            "terms_slp_node_visits": terms["slp_node_visits"],
            "agrees": expanded["bit"] == terms["bit"],
        }
        if periodic is not None:
            row["period3_formula_bit"] = periodic["bit"]
            row["period3_formula_agrees"] = periodic["bit"] == terms["bit"]
        rows.append(row)
    return rows


def edge_case_rows() -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    # N = 1
    for word in ((0,), (1,)):
        slp = c.canonical_dyadic_from_word(word)
        for rule in (0, 15, 90, 150, 204, 255):
            for T in (0, 1, 2, 5):
                res = c.predict_dyadic(slp, rule, T, 0, model="ring")
                terms = c.predict_slp_terms(slp, rule, T, 0, model="ring")
                rows.append(
                    {
                        "case": "N=1",
                        "word": list(word),
                        "rule": rule,
                        "time": T,
                        "ring_dyadic_bit": res["bit"],
                        "terms_bit": terms["bit"],
                        "agree": res["bit"] == terms["bit"],
                        "shortcut_zero": res["shortcut_zero"],
                    }
                )
    # Infinite line boundaries and out-of-support targets.
    word = (1, 0, 0, 1)
    slp = c.canonical_dyadic_from_word(word)
    for target in (-3, -1, 0, 3, 4, 7):
        for T in (0, 1, 2, 3):
            fast = c.predict_dyadic(slp, 90, T, target, model="infinite")
            terms = c.predict_slp_terms(slp, 90, T, target, model="infinite")
            rows.append(
                {
                    "case": "infinite_boundary",
                    "word": list(word),
                    "rule": 90,
                    "time": T,
                    "target": target,
                    "fast_dyadic_bit": fast["bit"],
                    "terms_bit": terms["bit"],
                    "agree": fast["bit"] == terms["bit"],
                    "terms_in_range": terms["terms_in_range"],
                }
            )
    # Affine constant accumulation witnesses on ring: odd and even |D|.
    for rule in (90, 150, 15, 255):
        D = c.polynomial_terms(rule)
        for T in (0, 1, 2, 3, 4):
            rows.append(
                {
                    "case": "affine_constant",
                    "rule": rule,
                    "D": list(D),
                    "|D|_mod_2": len(D) & 1,
                    "time": T,
                    "affine_constant": c.affine_accumulation(T, D),
                }
            )
    # High-bit dyadic ring behaviour.
    H = 4
    N = 1 << H
    word = _lcg_word(N, 97)
    slp = c.canonical_dyadic_from_word(word)
    for rule in (60, 90, 150, 170):
        for T in ((1 << H), (1 << H) + 1, (1 << (H + 5))):
            res = c.predict_dyadic(slp, rule, T, 3, model="ring")
            rows.append(
                {
                    "case": "ring_high_time_bits",
                    "rule": rule,
                    "D_size_mod_2": len(c.polynomial_terms(rule)) & 1,
                    "H": H,
                    "time": T,
                    "target": 3,
                    "bit": res["bit"],
                    "shortcut_zero": res["shortcut_zero"],
                    "high_levels_processed": res["high_levels_processed"],
                }
            )
    return rows


def complexity_summary() -> Dict[str, Any]:
    return {
        "cost_units": (
            "exact SLP node inspections; exact 4x4 GF(2) matrix/row operations; "
            "exact support/update counts; declared bit encodings; no wall-clock "
            "or floating-point claims"
        ),
        "slp_random_access": {
            "time": "depth node inspections (<= g worst case); canonical dyadic depth H+1=log2(N)+1",
            "memory": "no query-time table; O(length header + root-to-leaf path) if path counted",
            "note": "balancing is cited prior work, not implemented here; builders include dyadic and unbalanced shapes",
        },
        "canonical_dyadic_query": {
            "time_formula": "O(g + H + log T) GF(2) row operations (4x4 matrices; 2 matmuls per cat node)",
            "memory_formula": "16*g matrix bits + 16*(2H+1) transition bits",
            "scope": "affine radius-1 elementary rules; canonical dyadic root N=2^H (ring) or zero-padded infinite line",
            "status": "proved in notes; exact counts in example tables and checks",
        },
        "arbitrary_slp_terms_query": {
            "time_formula": "O(g * depth? -> g * terms_in_range) node inspections plus term enumeration updates O(sum support transitions), support <= min(N, |D|^popcount(T)) on a ring",
            "memory_formula": "declared support_size * ceil_log2(max(2,N)) bits plus O(g) grammar storage",
            "scope": "affine rules, ring/infinite line, arbitrary binary SLP",
            "limitation": "not polynomial in log T in the worst case; cap enforced by max_terms/max_updates",
        },
        "generic_cone_query": {
            "time_formula": "O(computed_cells) rule evaluations + base SLP point queries (<= min(N,2T+1) distinct base positions on a ring)",
            "scope": "all 256 elementary rules; ring/infinite/open boundary models",
            "limitation": "bounded small reference; not a fast compressed algorithm",
        },
        "expanded_baseline": {
            "time_formula": "O(N * T) local rule evaluations plus O(N) expansion bits",
            "memory_formula": "O(N) row bits (ring/open) or O(N+2T) window bits (infinite line)",
            "scope": "small explicit-row reference",
        },
        "large_formulas": {
            "delta_seed": "carry automaton O(log T + log |x|) bit steps on the infinite line; O(log T + H) on a dyadic ring; exact formulas in notes",
            "periodic_row": "O(p^3 log T) bit operations for an augmented (p+1)x(p+1) GF(2) matrix power; exact for rings of width multiple of p",
            "scope": "used for large N/T validation where explicit expansion is impossible",
        },
        "no_fit_statement": (
            "All asymptotic complexity statements are structural formulas from "
            "the algorithms/proofs in notes.md; finite tables are exact "
            "verification at declared sizes, not empirical exponent fits."
        ),
    }


def collect_examples() -> Dict[str, Any]:
    return {
        "rule_classification": rule_classification_summary(),
        "grammar_shapes": grammar_shape_rows(),
        "expansion_baseline_comparison": expansion_baseline_comparison(),
        "large_delta_formula_rows": large_delta_formula_rows(),
        "large_periodic_formula_rows": large_periodic_formula_rows(),
        "non_dyadic_boundary_rows": non_dyadic_boundary_rows(),
        "edge_case_rows": edge_case_rows(),
        "complexity_summary": complexity_summary(),
    }
