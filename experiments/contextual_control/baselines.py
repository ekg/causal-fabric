"""Static and linear baselines for contextual observation and control.

These baselines are deliberately independent of the environment E:
- static one-step graph-tensor party cut profiles and, for GF(2)-linear CA
  rules, the tripartite stabilizer quantity g;
- linear block observability/reachability ranks under a fixed boundary
  convention.

They are reported for comparison only; none of them depends on the declared
environment interface, so any improvement produced by changing E cannot be
explained by these static quantities alone.
"""

from __future__ import annotations

from experiments.observability.cut_profiles import graph_cut_profile_general
from experiments.observability.gf2 import rank, transpose_rows
from experiments.observability.invariants import g_tripartite
from experiments.observability.linear import ca_matrix, linear_coefficients

from .systems import apply_block


def static_cut_profile(
    rule: int, n: int, blocks: list[list[int]], steps: int = 1
) -> dict:
    """Compact exact rational cut-profile summary for the n-cell ring rule map."""
    out = []
    for block in blocks:
        prof = graph_cut_profile_general(rule, n, block, steps=steps)
        out.append(
            {
                "party_cells": list(block),
                "flattening_rank": prof["flattening_rank"],
                "flat_certified": prof["flat_certified"],
                "normalized_squared_singular_value": prof[
                    "normalized_squared_singular_value"
                ],
                "multiplicity": prof["multiplicity"],
            }
        )
    return {
        "rule": rule,
        "n": n,
        "steps": steps,
        "profiles": out,
    }


def static_tripartite_cut_and_g(
    rule: int, n: int = 3, blocks: list[list[int]] | None = None
) -> dict:
    """Party cut profiles and g (when defined) for the one-step ring map."""
    if blocks is None:
        if n != 3:
            raise ValueError("default three parties require n=3")
        blocks = [[0], [1], [2]]
    profiles = [graph_cut_profile_general(rule, n, b, steps=1) for b in blocks]
    compact = [
        {
            "party_cells": list(b),
            "flattening_rank": p["flattening_rank"],
            "log2_rank": (
                p["flattening_rank"].bit_length() - 1
                if p["flattening_rank"] > 0
                and (p["flattening_rank"] & (p["flattening_rank"] - 1)) == 0
                else None
            ),
            "flat_certified": p["flat_certified"],
            "normalized_squared_singular_value": p[
                "normalized_squared_singular_value"
            ],
            "multiplicity": p["multiplicity"],
        }
        for b, p in zip(blocks, profiles)
    ]
    info: dict = {"rule": rule, "n": n, "blocks": blocks, "party_profiles": compact}
    if linear_coefficients(rule) is None:
        info["g_defined"] = False
        info["g"] = None
        info["g_reason"] = "rule is not GF(2)-linear; not a stabilizer graph state"
    else:
        gdata = g_tripartite(ca_matrix(rule, n), n, blocks)
        info["g_defined"] = True
        info["g"] = gdata["g"]
        info["s_schmidt"] = gdata["s_schmidt"]
        info["e"] = gdata["e"]
    return info


def block_linear_matrix(rule: int, w: int, boundary: int = 0) -> list[int]:
    """Row matrix of the block step at fixed boundary (linear rules only).

    Requires the local rule to be GF(2)-linear (f(0,0,0)=0).  For boundary
    != 0 the map is affine with a constant shift; the returned matrix is its
    linear part (the constant vector is available from ``apply_block(...)``).
    """
    if linear_coefficients(rule) is None:
        raise ValueError(f"rule {rule} is not GF(2)-linear")
    rows = [0] * w
    for j in range(w):
        y = apply_block(rule, w, 1 << j, boundary)
        for i in range(w):
            if (y >> i) & 1:
                rows[i] |= 1 << j
    return rows


def linear_observability_rank(
    rule: int,
    w: int,
    t_horizon: int,
    output_cells: list[int] | tuple[int, ...],
    boundary: int = 0,
) -> dict:
    """Rank of rows C A^j, j=0..T, for the fixed-boundary block linear part."""
    if linear_coefficients(rule) is None:
        return {
            "applicable": False,
            "reason": "rule is not GF(2)-linear",
            "rule": rule,
            "w": w,
            "t_horizon": t_horizon,
        }
    A = block_linear_matrix(rule, w, boundary=boundary)
    C = [1 << c for c in output_cells]
    rows = []
    cur = C
    for t in range(t_horizon + 1):
        rows.extend(cur)
        cur = [row_mul_A(row, A) for row in cur]
    return {
        "applicable": True,
        "rule": rule,
        "w": w,
        "t_horizon": t_horizon,
        "boundary": boundary,
        "output_cells": list(output_cells),
        "observability_rows": rows,
        "observability_rank": rank(rows),
    }


def row_mul_A(row: int, A_rows: list[int]) -> int:
    from experiments.observability.gf2 import xor_selected

    return xor_selected(A_rows, row)


def linear_reachability_rank(
    rule: int,
    w: int,
    t_horizon: int,
    actuator_cells: list[int] | tuple[int, ...],
    boundary: int = 0,
) -> dict:
    """Rank of actuator columns A^j B, j=0..T, for the fixed-boundary matrix."""
    if linear_coefficients(rule) is None:
        return {
            "applicable": False,
            "reason": "rule is not GF(2)-linear",
            "rule": rule,
            "w": w,
            "t_horizon": t_horizon,
        }
    A = block_linear_matrix(rule, w, boundary=boundary)
    B_cols = [1 << c for c in actuator_cells]
    cols = []
    cur = B_cols
    for t in range(t_horizon + 1):
        cols.extend(cur)
        cur = [mat_vec_local(A, v) for v in cur]
    # Rank of columns = rank of transposed row masks.
    rows = transpose_from_column_masks(cols, w)
    return {
        "applicable": True,
        "rule": rule,
        "w": w,
        "t_horizon": t_horizon,
        "boundary": boundary,
        "actuator_cells": list(actuator_cells),
        "reachability_rank": rank(rows),
    }


def mat_vec_local(A_rows: list[int], v: int) -> int:
    from experiments.observability.gf2 import mat_vec

    return mat_vec(A_rows, v)


def transpose_from_column_masks(cols: list[int], n: int) -> list[int]:
    """Rows of a matrix from a list of n-bit column masks."""
    rows = [0] * n
    for j, col in enumerate(cols):
        for i in range(n):
            if (col >> i) & 1:
                rows[i] |= 1 << j
    return rows


def baseline_summary_for_region(rule: int, w: int, t_horizon: int) -> dict:
    """Static and linear baselines that do not depend on E."""
    blocks = [[i] for i in range(w)]
    return {
        "static_one_step_cut_profile": static_cut_profile(rule, w, blocks, steps=1),
        "static_tripartite_n3_cut_and_g": static_tripartite_cut_and_g(rule, 3),
        "linear_observability": linear_observability_rank(
            rule, w, t_horizon, output_cells=(0, w - 1), boundary=0
        ),
        "linear_reachability": linear_reachability_rank(
            rule, w, t_horizon, actuator_cells=tuple(range(w)), boundary=0
        ),
    }
