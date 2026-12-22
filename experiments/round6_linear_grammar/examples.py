"""Exact tables and witnesses for Round-6 lane 5.

All values are exact integers, booleans, tuples/lists of integers, or exact
rational strings `num/den`.  No floating point is used.
"""

from __future__ import annotations

from typing import Dict, Sequence, Tuple

from . import core as c


def _ratio(num: int, den: int) -> Dict[str, object]:
    if den <= 0:
        raise ValueError("ratio denominator must be positive")
    return {"num": num, "den": den, "exact": f"{num}/{den}"}


def dyadic_rule90_row(k: int) -> Dict[str, object]:
    """One exact table row for the Rule-90 dyadic spacetime block D_k."""
    if k < 0:
        raise ValueError("k must be non-negative")
    height = 1 << k
    width = 2 * height - 1
    dense = c.dense_table_encoding_bits(height, width)
    points = 3 ** k
    bx = height - 1
    bt = height - 1
    sparse = c.sparse_table_encoding_bits(points, bx, bt)
    dag = c.build_dyadic_dag(c.rule90_terms(), k)
    info = c.program_bits_breakdown(dag)
    unfolds = c.unfolded_counts(dag)
    return {
        "k": k,
        "height": height,
        "width": width,
        "dense_cells": dense["payload_bits"],
        "dense_table_bits": dense["total_bits"],
        "ones_count": points,
        "sparse_table_bits": sparse["total_bits"],
        "program_nodes": info["program_nodes"],
        "program_bits": info["total_bits"],
        "program_bits_breakdown": info,
        "unfolded_tree_nodes": unfolds["unfolded_tree_nodes"],
        "delta_leaves": unfolds["delta_leaves"],
        "dense_to_program": _ratio(dense["total_bits"], info["total_bits"]),
        "sparse_to_program": _ratio(sparse["total_bits"], info["total_bits"]),
        "dense_payload_to_program": _ratio(
            dense["payload_bits"], info["total_bits"]
        ),
        "arith_shift_eval": {
            "canvas_total_bits": height * width,
            "node_evals": 1 + 3 * k,
            "bigint_shift_ops": 2 * k,
            "bigint_xor_ops": 2 * k,
        },
        "explicit_cone_cells": height * height,
        "program_lt_dense_table": info["total_bits"] < dense["total_bits"],
        "program_lt_sparse_table": info["total_bits"] < sparse["total_bits"],
        "program_lt_dense_payload": info["total_bits"] < dense["payload_bits"],
    }


def dyadic_rule90_table(k_max: int = 12, verify_k: int = 8) -> Dict[str, object]:
    """Rows k=0..k_max; verification cap recorded explicitly."""
    rows = [dyadic_rule90_row(k) for k in range(0, k_max + 1)]
    dense_first = next(
        (r["k"] for r in rows if r["program_lt_dense_table"]), None
    )
    payload_first = next(
        (r["k"] for r in rows if r["program_lt_dense_payload"]), None
    )
    sparse_first = next(
        (r["k"] for r in rows if r["program_lt_sparse_table"]), None
    )
    return {
        "k_max": k_max,
        "verify_k_for_explicit_simulation": verify_k,
        "rows": rows,
        "first_k_program_lt_dense_table": dense_first,
        "first_k_program_lt_dense_payload": payload_first,
        "first_k_program_lt_sparse_table": sparse_first,
        "small_reversal_rows": [
            {
                "k": r["k"],
                "program_bits": r["program_bits"],
                "dense_table_bits": r["dense_table_bits"],
            }
            for r in rows
            if not r["program_lt_dense_table"]
        ],
    }


def row_rule90_row(t: int, verify_max: int = 255) -> Dict[str, object]:
    """One exact table row for the Rule-90 row program R_t."""
    if t < 0:
        raise ValueError("t must be non-negative")
    s = t.bit_count()
    width = 2 * t + 1
    row_table = c.dense_table_encoding_bits(1, width)
    dag = c.build_row_rule90_dag(t)
    info = c.program_bits_breakdown(dag)
    unfolds = c.unfolded_counts(dag)
    return {
        "t": t,
        "popcount": s,
        "row_width": width,
        "row_payload_bits": width,
        "row_table_bits": row_table["total_bits"],
        "support_bits": 2 ** s,
        "program_nodes": info["program_nodes"],
        "program_bits": info["total_bits"],
        "program_bits_breakdown": info,
        "unfolded_tree_nodes": unfolds["unfolded_tree_nodes"],
        "delta_leaves": unfolds["delta_leaves"],
        "row_table_to_program": _ratio(row_table["total_bits"], info["total_bits"]),
        "row_payload_to_program": _ratio(width, info["total_bits"]),
        "row_eval": {
            "node_evals": 1 + 3 * s,
            "bigint_shift_ops": 2 * s,
            "bigint_xor_ops": s,
            "operand_width_bits": width,
        },
        "formula_query": {
            "word_ops_upper_bound": c.rule90_cell_formula_cost_bound()
        },
        "dag_path_query_valid_nonzero": {
            "node_entries": 2 * s + 1,
            "child_bbox_tests": 2 * s,
            "leaf_entries": 1,
        },
        "program_lt_row_table": info["total_bits"] < row_table["total_bits"],
        "program_lt_row_payload": info["total_bits"] < width,
        "verified_against_simulation": t <= verify_max,
    }


DEFAULT_ROW_TIMES: Tuple[int, ...] = (
    0,
    1,
    2,
    3,
    5,
    6,
    7,
    10,
    15,
    31,
    63,
    127,
    255,
    511,
    1023,
    2047,
    4095,
    16383,
    65535,
)


def row_rule90_table(
    times: Sequence[int] = DEFAULT_ROW_TIMES, verify_max: int = 255
) -> Dict[str, object]:
    rows = [row_rule90_row(t, verify_max=verify_max) for t in times]
    return {
        "times": list(times),
        "verify_max_for_explicit_simulation": verify_max,
        "rows": rows,
        "first_t_program_lt_row_table": next(
            (r["t"] for r in rows if r["program_lt_row_table"]), None
        ),
        "first_t_program_lt_row_payload": next(
            (r["t"] for r in rows if r["program_lt_row_payload"]), None
        ),
        "small_reversal_rows": [
            {
                "t": r["t"],
                "program_bits": r["program_bits"],
                "row_table_bits": r["row_table_bits"],
            }
            for r in rows
            if not r["program_lt_row_table"]
        ],
    }


def linear_rule_summary(k: int = 5) -> Dict[str, object]:
    """Dyadic DAG sizes/support for all additive elementary rules at fixed k."""
    rows = []
    for rule, terms in c.linear_elementary_rules():
        if not terms:
            rows.append(
                {
                    "rule": rule,
                    "terms": [],
                    "nonzero": False,
                    "note": "zero rule: no shifts needed; not built",
                }
            )
            continue
        dag = c.build_dyadic_dag(terms, k)
        info = c.program_bits_breakdown(dag)
        supp = c.dag_support_dict(dag)
        rows.append(
            {
                "rule": rule,
                "terms": list(terms),
                "m_terms": len(terms),
                "nonzero": True,
                "k": k,
                "program_nodes": info["program_nodes"],
                "expected_nodes_formula": 1 + k * (len(terms) + 1),
                "program_bits": info["total_bits"],
                "support_points": len(supp),
                "unfolded": c.unfolded_counts(dag),
            }
        )
    return {"k": k, "rows": rows}


def proof_witnesses() -> Dict[str, object]:
    """Small exact witnesses for the formula and polynomial factorization."""
    out: Dict[str, object] = {}
    for t in (0, 1, 2, 3, 5, 7, 15):
        row_dag = c.build_row_rule90_dag(t)
        supp = c.dag_support_dict(row_dag)
        positions = sorted(x for (x, tt) in supp if tt == 0)
        out[f"t_{t}"] = {
            "t": t,
            "binary": bin(t),
            "popcount": t.bit_count(),
            "support_positions": positions,
            "support_count": len(positions),
            "expected_count": 2 ** t.bit_count(),
            "formula_support_matches": all(
                (c.rule90_cell_formula(t, x) == 1) for x in positions
            )
            and all(
                c.rule90_cell_formula(t, x) == 0
                for x in range(-t - 2, t + 3)
                if x not in positions
            ),
        }
    # Rule-150 small dyadic contrast: collisions occur (m=3), unlike Rule 90.
    for k in (1, 2, 3):
        dag = c.build_dyadic_dag((-1, 0, 1), k)
        supp = c.dag_support_dict(dag)
        out[f"rule150_k_{k}"] = {
            "k": k,
            "support_points": len(supp),
            "unfolded_delta_leaves": c.unfolded_counts(dag)["delta_leaves"],
            "collisions_present": len(supp)
            < c.unfolded_counts(dag)["delta_leaves"],
        }
    return out
