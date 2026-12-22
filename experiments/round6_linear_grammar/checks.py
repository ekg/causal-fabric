"""Bounded exact verification checks for Round-6 lane 5.

Every check is an exact finite computation with explicit caps.  No floating
point, no timing and no unbounded search is used.  These checks support the
symbolic proofs in notes.md; they are bounded tests, not proofs beyond the
declared finite ranges.
"""

from __future__ import annotations

from typing import Dict, List, Tuple

from . import core as c


def _poly_from_rows_dict(
    supp: Dict[Tuple[int, int], int], t: int
) -> Dict[int, int]:
    return {x: 1 for (x, tt) in supp if tt == t}


def check_frobenius_identity(max_j: int = 4) -> Dict[str, object]:
    """Exact GF(2) check p(S)^(2^j) == p(S^(2^j)) for linear rules."""
    rows: List[Dict[str, object]] = []
    checks = 0
    failures = 0
    for rule, terms in c.linear_elementary_rules():
        p = c.terms_to_poly(terms)
        for j in range(1, max_j + 1):
            lhs = c.poly_pow_1d(p, 1 << j)
            rhs = c.poly_frobenius_scaled(p, j)
            checks += 1
            if lhs != rhs:
                failures += 1
            rows.append(
                {
                    "rule": rule,
                    "terms": list(terms),
                    "j": j,
                    "ok": lhs == rhs,
                }
            )
    return {
        "checks": checks,
        "failures": failures,
        "max_j": max_j,
        "rows": rows,
    }


def check_dyadic_product_identity(k_max: int = 4) -> Dict[str, object]:
    """Check [T^t] prod_j (1 + T^(2^j) p(S^(2^j))) == p(S)^t.

    The product is expanded directly as a GF(2) support dictionary; the RHS
    is computed by exact 1D Laurent polynomial exponentiation.  Bounded to
    k_max <= 5 by default in callers.
    """
    checks = 0
    failures = 0
    for rule, terms in c.linear_elementary_rules():
        p = c.terms_to_poly(terms)
        for k in range(0, k_max + 1):
            # Direct product over j=0..k-1, keeping (x,t) supports.
            prod: Dict[Tuple[int, int], int] = {(0, 0): 1}
            for j in range(k):
                d = 1 << j
                new = dict(prod)  # "1" factor
                for term in terms:
                    shifted = {
                        (x + term * d, t + d): 1 for (x, t) in prod
                    }
                    for key in shifted:
                        if key in new:
                            del new[key]
                        else:
                            new[key] = 1
                prod = new
            for t in range(0, 1 << k):
                lhs = _poly_from_rows_dict(prod, t)
                rhs = c.poly_pow_1d(p, t)
                checks += 1
                if lhs != rhs:
                    failures += 1
    return {
        "checks": checks,
        "failures": failures,
        "k_max": k_max,
    }


def verify_dyadic_rule90(k_max: int = 8) -> Dict[str, object]:
    """Exact explicit-simulation vs DAG checks for Rule-90 dyadic blocks."""
    checks = 0
    failures = 0
    rows: List[Dict[str, object]] = []
    for k in range(0, k_max + 1):
        dag = c.build_dyadic_dag(c.rule90_terms(), k)
        supp = c.dag_support_dict(dag)
        height = 1 << k
        width = 2 * height - 1
        sim_rows, sim_width, origin = c.simulate_additive_rows(
            c.rule90_terms(), height - 1
        )
        assert sim_width == width and origin == height - 1
        sim_supp = c.rows_to_support_dict(sim_rows, origin)
        if supp != sim_supp:
            failures += 1
        checks += 1

        bb_sim = c.pack_rows_bitboard(sim_rows, width)
        bb_dag, stats = c.eval_dag_bitboard(
            dag, dag.root, width=width, height=height, origin_index=origin
        )
        if bb_dag != bb_sim:
            failures += 1
        checks += 1

        expected_nodes = 1 + 3 * k
        expected_leaves = 3 ** k
        expected_tree = (5 * (3 ** k) - 3) // 2
        unfolds = c.unfolded_counts(dag)
        if c.program_bits_breakdown(dag)["program_nodes"] != expected_nodes:
            failures += 1
        checks += 1
        if len(supp) != expected_leaves:
            failures += 1
        checks += 1
        if unfolds["delta_leaves"] != expected_leaves:
            failures += 1
        checks += 1
        if unfolds["unfolded_tree_nodes"] != expected_tree:
            failures += 1
        checks += 1
        if stats["node_evals"] != expected_nodes:
            failures += 1
        checks += 1
        if stats["bigint_shift_ops"] != 2 * k:
            failures += 1
        checks += 1
        if stats["bigint_xor_ops"] != 2 * k:
            failures += 1
        checks += 1
        if bb_dag.bit_count() != expected_leaves:
            failures += 1
        checks += 1
        rows.append(
            {
                "k": k,
                "height": height,
                "width": width,
                "support_points": len(supp),
                "expected_points": expected_leaves,
                "dag_nodes": c.program_bits_breakdown(dag)["program_nodes"],
                "unfolded_tree_nodes": unfolds["unfolded_tree_nodes"],
                "delta_leaves": unfolds["delta_leaves"],
                "bitboard_matches": bb_dag == bb_sim,
                "stats": stats,
            }
        )
    return {
        "k_max": k_max,
        "checks": checks,
        "failures": failures,
        "rows": rows,
    }


def verify_general_additive_rules(k_max: int = 5) -> Dict[str, object]:
    """Exact checks of dyadic DAGs for all nonzero additive elementary rules."""
    checks = 0
    failures = 0
    rows: List[Dict[str, object]] = []
    nonzero = [(r, t) for r, t in c.linear_elementary_rules() if t]
    for rule, terms in nonzero:
        m = len(terms)
        for k in range(0, k_max + 1):
            dag = c.build_dyadic_dag(terms, k)
            supp = c.dag_support_dict(dag)
            height = 1 << k
            radius = max(abs(d) for d in terms)
            width = 2 * radius * (height - 1) + 1
            origin = radius * (height - 1)
            sim_rows, sim_width, sim_origin = c.simulate_additive_rows(
                terms, height - 1
            )
            if sim_width != width or sim_origin != origin:
                failures += 1
            checks += 1
            sim_supp = c.rows_to_support_dict(sim_rows, origin)
            if supp != sim_supp:
                failures += 1
            checks += 1
            bb_sim = c.pack_rows_bitboard(sim_rows, width)
            bb_dag, stats = c.eval_dag_bitboard(
                dag, dag.root, width=width, height=height, origin_index=origin
            )
            if bb_dag != bb_sim:
                failures += 1
            checks += 1
            expected_nodes = 1 + k * (m + 1)
            if c.program_bits_breakdown(dag)["program_nodes"] != expected_nodes:
                failures += 1
            checks += 1
            if stats["node_evals"] != expected_nodes:
                failures += 1
            checks += 1
            if stats["bigint_shift_ops"] != k * m:
                failures += 1
            checks += 1
            if stats["bigint_xor_ops"] != k * m:
                failures += 1
            checks += 1
            rows.append(
                {
                    "rule": rule,
                    "terms": list(terms),
                    "m_terms": m,
                    "k": k,
                    "dag_nodes": expected_nodes,
                    "support_points": len(supp),
                    "bitboard_matches": bb_dag == bb_sim,
                }
            )
    return {
        "k_max": k_max,
        "rules_checked": [r for r, _ in nonzero],
        "checks": checks,
        "failures": failures,
        "rows": rows,
    }


def verify_row_program(t_max: int = 255) -> Dict[str, object]:
    """Exact row-program vs explicit-simulation checks for all t <= t_max."""
    # Simulate in a universal canvas with margin so compact row masks can be
    # obtained by right-shifting the universal row.
    universal_t = t_max
    sim_rows, width, origin = c.simulate_additive_rows(
        c.rule90_terms(), universal_t
    )
    mask_all = (1 << width) - 1
    checks = 0
    failures = 0
    rows: List[Dict[str, object]] = []
    for t in range(0, t_max + 1):
        dag = c.build_row_rule90_dag(t)
        s = t.bit_count()
        compact_width = 2 * t + 1
        bits, stats = c.eval_dag_bitboard(
            dag, dag.root, width=compact_width, height=1, origin_index=t
        )
        expected = (sim_rows[t] >> (universal_t - t)) & ((1 << compact_width) - 1)
        if bits != expected:
            failures += 1
        checks += 1
        # Support / unfolding counts (bounded to t <= 255: 2^8 leaves max).
        supp_len = bits.bit_count()
        if supp_len != 2 ** s:
            failures += 1
        checks += 1
        if s <= 8:
            support_dict = c.dag_support_dict(dag)
            if len(support_dict) != supp_len:
                failures += 1
            checks += 1
        unfolds = c.unfolded_counts(dag)
        expected_tree = 4 * (2 ** s) - 3
        if unfolds["unfolded_tree_nodes"] != expected_tree:
            failures += 1
        checks += 1
        if unfolds["delta_leaves"] != 2 ** s:
            failures += 1
        checks += 1
        if stats["node_evals"] != 1 + 3 * s:
            failures += 1
        checks += 1
        if stats["bigint_shift_ops"] != 2 * s:
            failures += 1
        checks += 1
        if stats["bigint_xor_ops"] != s:
            failures += 1
        checks += 1
        rows.append(
            {
                "t": t,
                "popcount": s,
                "support_bits": supp_len,
                "nodes": c.program_bits_breakdown(dag)["program_nodes"],
                "unfolded_tree_nodes": unfolds["unfolded_tree_nodes"],
                "delta_leaves": unfolds["delta_leaves"],
                "bigint_shift_ops": stats["bigint_shift_ops"],
                "bigint_xor_ops": stats["bigint_xor_ops"],
                "row_payload_bits": compact_width,
            }
        )
    return {
        "t_max": t_max,
        "checks": checks,
        "failures": failures,
        "rows": rows,
    }


def verify_cell_queries(t_max: int = 127) -> Dict[str, object]:
    """Exact checks of formula and DAG path queries for t <= t_max.

    Test coordinates include a margin x in [-t-3, t+3], so both supported
    cells and zeros outside the bounding cone are tested.
    """
    margin = 3
    universal_t = t_max + margin
    sim_rows, width, origin = c.simulate_additive_rows(
        c.rule90_terms(), universal_t
    )
    formula_checks = 0
    dag_checks = 0
    failures = 0
    valid_nonzero = 0
    bad_valid_cost = 0
    max_entries_any = 0
    max_child_tests_any = 0
    max_entries_valid = 0
    observed_valid_stats = set()
    for t in range(0, t_max + 1):
        dag = c.build_row_rule90_dag(t)
        boxes = c.node_bboxes(dag)
        s = t.bit_count()
        for x in range(-t - margin, t + margin + 1):
            expected = (sim_rows[t] >> (origin + x)) & 1
            got_formula = c.rule90_cell_formula(t, x)
            formula_checks += 1
            if got_formula != expected:
                failures += 1
            got_dag, stats = c.query_point(dag, dag.root, x, 0, boxes=boxes)
            dag_checks += 1
            if got_dag != expected:
                failures += 1
            max_entries_any = max(max_entries_any, stats["node_entries"])
            max_child_tests_any = max(
                max_child_tests_any, stats["child_bbox_tests"]
            )
            if expected == 1:
                valid_nonzero += 1
                max_entries_valid = max(
                    max_entries_valid, stats["node_entries"]
                )
                observed_valid_stats.add(
                    (
                        s,
                        stats["node_entries"],
                        stats["child_bbox_tests"],
                        stats["leaf_entries"],
                    )
                )
                if (
                    stats["node_entries"] != 2 * s + 1
                    or stats["child_bbox_tests"] != 2 * s
                    or stats["leaf_entries"] != 1
                ):
                    bad_valid_cost += 1
    return {
        "t_max": t_max,
        "margin": margin,
        "formula_checks": formula_checks,
        "dag_query_checks": dag_checks,
        "failures": failures,
        "valid_nonzero_queries": valid_nonzero,
        "bad_valid_cost_count": bad_valid_cost,
        "max_node_entries_any": max_entries_any,
        "max_child_tests_any": max_child_tests_any,
        "max_node_entries_valid_nonzero": max_entries_valid,
        "valid_cost_stats": [
            {
                "popcount": s,
                "node_entries": ne,
                "child_bbox_tests": cb,
                "leaf_entries": le,
            }
            for (s, ne, cb, le) in sorted(observed_valid_stats)
        ],
        "formula_word_ops_upper_bound": c.rule90_cell_formula_cost_bound(),
    }


def verify_dyadic_point_queries(k_max: int = 5) -> Dict[str, object]:
    """Exact point-query checks on the dyadic DAG D_k over full canvases."""
    checks = 0
    failures = 0
    max_entries = 0
    max_tests = 0
    max_entries_valid = 0
    rows: List[Dict[str, object]] = []
    for k in range(1, k_max + 1):
        dag = c.build_dyadic_dag(c.rule90_terms(), k)
        boxes = c.node_bboxes(dag)
        height = 1 << k
        width = 2 * height - 1
        origin_x = height - 1
        sim_rows, sim_width, sim_origin = c.simulate_additive_rows(
            c.rule90_terms(), height - 1
        )
        assert sim_width == width and sim_origin == origin_x
        local_entries = 0
        local_tests = 0
        local_fail = 0
        local_valid = 0
        for t in range(0, height):
            for x in range(-(height - 1), height):
                expected = (sim_rows[t] >> (origin_x + x)) & 1
                got, stats = c.query_point(dag, dag.root, x, t, boxes=boxes)
                checks += 1
                if got != expected:
                    failures += 1
                    local_fail += 1
                max_entries = max(max_entries, stats["node_entries"])
                max_tests = max(max_tests, stats["child_bbox_tests"])
                local_entries = max(local_entries, stats["node_entries"])
                local_tests = max(local_tests, stats["child_bbox_tests"])
                if expected == 1:
                    local_valid += 1
                    max_entries_valid = max(
                        max_entries_valid, stats["node_entries"]
                    )
        rows.append(
            {
                "k": k,
                "cells_checked": height * width,
                "failures": local_fail,
                "max_node_entries": local_entries,
                "max_child_tests": local_tests,
                "valid_nonzero_cells": local_valid,
            }
        )
    return {
        "k_max": k_max,
        "checks": checks,
        "failures": failures,
        "max_node_entries_any": max_entries,
        "max_child_tests_any": max_tests,
        "max_node_entries_valid_nonzero": max_entries_valid,
        "rows": rows,
    }


def verify_program_bit_accounting() -> Dict[str, object]:
    """Check declared bit breakdowns add up and match formulas."""
    checks = 0
    failures = 0
    for k in range(0, 9):
        dag = c.build_dyadic_dag(c.rule90_terms(), k)
        info = c.program_bits_breakdown(dag)
        checks += 1
        if info["header_bits"] + info["node_bits"] != info["total_bits"]:
            failures += 1
        if info["program_nodes"] != 1 + 3 * k:
            failures += 1
        checks += 1
        if info["reachable_nodes"] != info["program_nodes"]:
            failures += 1
        checks += 1
    for t in range(0, 256):
        dag = c.build_row_rule90_dag(t)
        info = c.program_bits_breakdown(dag)
        checks += 1
        if info["header_bits"] + info["node_bits"] != info["total_bits"]:
            failures += 1
        if info["program_nodes"] != 1 + 3 * t.bit_count():
            failures += 1
        checks += 1
    return {"checks": checks, "failures": failures}
