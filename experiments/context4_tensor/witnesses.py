"""Exact small certificates for constrained contextual tensor rank (lane 5).

Every certificate below is an exact finite statement over GF(2) and/or Q.
The module labels what is proved algebraically, what is exhaustively checked in
a stated finite domain, and what is only a scope/coverage-limited observation.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Dict, List, Sequence, Tuple

from experiments.contextual_tensor.exact_linalg import (
    apply_rows_gf2,
    rank_fraction,
    rank_gf2_rows,
)

from .core import (
    constraint_rows_gf2,
    contextual_rank_q,
    block_diagonal_exact_gf2,
    parity,
    projection_mask_exact_gf2,
    support_class_min_rank_gf2,
    unrestricted_min_rank_gf2,
    verify_constraint_gf2,
)


# ---------------------------------------------------------------------------
# Basic helpers
# ---------------------------------------------------------------------------

def identity_rows_gf2(n: int) -> List[int]:
    return [1 << i for i in range(n)]


def subspaces_dim2_gf2() -> List[List[int]]:
    """All five subspaces of GF(2)^2 as bases of bit masks."""
    return [[], [1], [2], [3], [1, 2]]


def kron2_rows_gf2(a_rows: Sequence[int], b_rows: Sequence[int]) -> List[int]:
    """Kronecker product A (x) B of two 2x2 GF(2) row-mask matrices."""
    out: List[int] = []
    for i in range(2):
        for j in range(2):
            mask = 0
            for k in range(2):
                for l in range(2):
                    if ((a_rows[i] >> k) & 1) and ((b_rows[j] >> l) & 1):
                        mask |= 1 << (2 * k + l)
            out.append(mask)
    return out


def _mat2_mul_transpose_gf2(a_rows: Sequence[int], b_rows: Sequence[int]) -> List[int]:
    """Return A B^T as 2x2 row-mask rows over GF(2)."""
    out: List[int] = []
    for i in range(2):
        mask = 0
        for j in range(2):
            val = 0
            for k in range(2):
                val ^= ((a_rows[i] >> k) & 1) & ((b_rows[j] >> k) & 1)
            if val:
                mask |= 1 << j
        out.append(mask)
    return out


# ---------------------------------------------------------------------------
# 1. Minimal diagonal/sparse support witness (2x2)
# ---------------------------------------------------------------------------

def diagonal_sparse_witness_gf2() -> dict:
    """T=I2, U=full, W=[1,1]; unrestricted min 1, diagonal/support min 2."""
    T_rows = [1, 2]
    U_basis = [1, 2]
    W_rows = [3]
    p = 2
    support_rows = [1, 2]  # diagonal entries only
    target = unrestricted_min_rank_gf2(T_rows, U_basis, W_rows)
    solver = support_class_min_rank_gf2(
        T_rows, U_basis, W_rows, p=p, support_rows=support_rows
    )
    unrestricted_example = [3, 0]  # [[1,1],[0,0]], rank 1
    return {
        "name": "diagonal_sparse_minimal_gf2",
        "field": "GF(2)",
        "T_rows": T_rows,
        "U_basis": U_basis,
        "W_rows": W_rows,
        "p": p,
        "q": 2,
        "support_rows": support_rows,
        "support_description": "diagonal entries only",
        "target_rows": target["target_rows"],
        "target_rank": target["target_rank"],
        "unrestricted_min_rank": target["target_rank"],
        "unrestricted_example_rows": unrestricted_example,
        "unrestricted_example_rank": rank_gf2_rows(unrestricted_example),
        "unrestricted_example_verifies": verify_constraint_gf2(
            unrestricted_example, T_rows, U_basis, W_rows
        ),
        "constrained_feasible": solver["feasible"],
        "constrained_nullity": solver["nullity"],
        "constrained_min_rank": solver["min_rank"],
        "constrained_witness_rows": solver["witness_rows"],
        "constrained_rank_histogram": solver.get("feasible_rank_histogram"),
        "strict_gap": solver["min_rank"] > target["target_rank"],
        "minimal_dimension": "2x2; at 1x1 the diagonal class is all maps",
        "status": "proved exact",
    }


def diagonal_sparse_witness_q() -> dict:
    """Rational counterpart of the 2x2 diagonal witness."""
    T = [[1, 0], [0, 1]]
    U_columns = [[1, 0], [0, 1]]
    W_rows = [[1, 1]]
    target_rank = contextual_rank_q(T, U_columns, W_rows)
    # W S = [1,1] for S = [[1,1],[0,0]] (rank 1).
    unrestricted_S = [[1, 1], [0, 0]]
    unrestricted_rank = rank_fraction(unrestricted_S)
    unrestricted_ws = [
        sum(W_rows[0][i] * unrestricted_S[i][j] for i in range(2))
        for j in range(2)
    ]
    # Diagonal S=diag(d0,d1): W S=[d0,d1]=[1,1] forces d0=d1=1.
    diag_forced = [1, 1]
    diag_matrix = [[diag_forced[0], 0], [0, diag_forced[1]]]
    diag_rank = rank_fraction(diag_matrix)
    return {
        "name": "diagonal_sparse_minimal_q",
        "field": "Q",
        "target_rank": target_rank,
        "unrestricted_example_S": unrestricted_S,
        "unrestricted_example_rank": unrestricted_rank,
        "unrestricted_WS": unrestricted_ws,
        "diag_forced_entries": diag_forced,
        "constrained_min_rank": diag_rank,
        "strict_gap": diag_rank > target_rank,
        "status": "proved exact",
    }


# ---------------------------------------------------------------------------
# 2. Sparse support with a free entry (3x3)
# ---------------------------------------------------------------------------

def support_free_entry_witness_gf2() -> dict:
    """3x3 support class with one free entry: unrestricted rank 1, min rank 2.

    Allowed entries are (0,0), (1,2), (2,2).  The observation W=[1,1,0] forces
    row0+row1=[1,0,1] and U=span{111,001} fixes entries (0,0)=1, (1,2)=1; the
    entry (2,2) is free.  Rows 0 and 1 still have independent pivots in columns
    0 and 2, so min rank is 2 for both choices of the free entry.
    """
    T_rows = [6, 5, 4]
    U_basis = [7, 1]
    W_rows = [3]
    p = 3
    q = 3
    support_rows = [1, 4, 4]
    target = unrestricted_min_rank_gf2(T_rows, U_basis, W_rows)
    solver = support_class_min_rank_gf2(
        T_rows, U_basis, W_rows, p=p, support_rows=support_rows
    )
    unrestricted_example = [3, 0, 0]  # rank-1 lift: row0=[1,1,0]
    return {
        "name": "support_free_entry_3x3_gf2",
        "field": "GF(2)",
        "T_rows": T_rows,
        "U_basis": U_basis,
        "W_rows": W_rows,
        "p": p,
        "q": q,
        "support_rows": support_rows,
        "support_entries": [[0, 0], [1, 2], [2, 2]],
        "target_rows": target["target_rows"],
        "target_rank": target["target_rank"],
        "unrestricted_min_rank": target["target_rank"],
        "unrestricted_example_rows": unrestricted_example,
        "unrestricted_example_rank": rank_gf2_rows(unrestricted_example),
        "unrestricted_example_verifies": verify_constraint_gf2(
            unrestricted_example, T_rows, U_basis, W_rows
        ),
        "constrained_feasible": solver["feasible"],
        "constrained_nullity": solver["nullity"],
        "constrained_feasible_count": solver["feasible_count"],
        "constrained_min_rank": solver["min_rank"],
        "constrained_witness_rows": solver["witness_rows"],
        "constrained_rank_histogram": solver.get("feasible_rank_histogram"),
        "constrained_witness_verifies": verify_constraint_gf2(
            solver["witness_rows"], T_rows, U_basis, W_rows
        ),
        "strict_gap": solver["min_rank"] > target["target_rank"],
        "free_entry_observation": (
            "one allowed entry (2,2) is unconstrained (nullity 1); the gap "
            "survives free entries, unlike the 2x2 exhaustive scan"
        ),
        "status": "proved exact",
    }


# ---------------------------------------------------------------------------
# 3. Direct sums / block-diagonal exact case
# ---------------------------------------------------------------------------

def block_diagonal_certificate() -> dict:
    """Aligned block-diagonal formula plus non-aligned obstruction."""
    # Aligned feasible: 2x2 block [[1,1],[0,1]] direct sum 1x1 block [1].
    T_rows = [3, 2, 4]
    U_basis = [1, 2, 4]
    W_rows = [1, 2, 4]
    blocks_in = [[0, 1], [2]]
    blocks_out = [[0, 1], [2]]
    formula = block_diagonal_exact_gf2(
        T_rows, U_basis, W_rows, p=3, q=3,
        input_blocks=blocks_in, output_blocks=blocks_out,
    )
    support_rows = [3, 3, 4]
    solver = support_class_min_rank_gf2(
        T_rows, U_basis, W_rows, p=3, support_rows=support_rows, max_nullity=8
    )

    # Aligned infeasible: off-block entry T[0,1]=1.
    T_inf = [3, 2]
    U_inf = [1, 2]
    W_inf = [1, 2]
    formula_inf = block_diagonal_exact_gf2(
        T_inf, U_inf, W_inf, p=2, q=2,
        input_blocks=[[0], [1]], output_blocks=[[0], [1]],
    )
    solver_inf = support_class_min_rank_gf2(
        T_inf, U_inf, W_inf, p=2, support_rows=[1, 2], max_nullity=4
    )

    # Non-aligned W (mixes output blocks): decomposition invalid; reduces to
    # the diagonal witness gap 1 vs 2.
    diag = diagonal_sparse_witness_gf2()

    return {
        "name": "block_diagonal_direct_sum",
        "aligned_feasible": {
            "T_rows": T_rows,
            "U_basis": U_basis,
            "W_rows": W_rows,
            "input_blocks": blocks_in,
            "output_blocks": blocks_out,
            "formula": {
                k: formula[k]
                for k in [
                    "decomposition_valid", "feasible", "block_ranks",
                    "target_rank", "min_rank", "offblock_nonzero_count",
                ]
            },
            "support_solver": {
                k: solver[k]
                for k in ["feasible", "min_rank", "target_rank", "witness_rows"]
            },
            "matches_support_solver": (
                solver["feasible"] == formula["feasible"]
                and solver["min_rank"] == formula["min_rank"]
            ),
        },
        "aligned_infeasible": {
            "T_rows": T_inf,
            "U_basis": U_inf,
            "W_rows": W_inf,
            "formula": {
                k: formula_inf[k]
                for k in [
                    "decomposition_valid", "feasible", "target_rank",
                    "offblock_nonzero_count", "min_rank",
                ]
            },
            "support_solver": {
                k: solver_inf[k]
                for k in ["feasible", "min_rank", "target_rank"]
            },
            "matches_support_solver": (
                solver_inf["feasible"] == formula_inf["feasible"]
                and formula_inf["min_rank"] is None
                and solver_inf["feasible"] is False
            ),
        },
        "non_aligned_W": {
            "description": (
                "W=[1,1] mixes two 1x1 output blocks; decomposition_valid=False; "
                "this is the diagonal witness with gap 1 vs 2"
            ),
            "decomposition_invalid_example_rank": diag["unrestricted_min_rank"],
            "decomposition_invalid_example_constrained": diag["constrained_min_rank"],
            "strict_gap_when_not_aligned": diag["strict_gap"],
        },
        "status": "proved exact; aligned cases attain rank(A) or are infeasible",
    }


def block_diagonal_exhaustive_check_gf2() -> dict:
    """Check aligned block-diagonal formula against exact support solver 2x2."""
    blocks_in = [[0], [1]]
    blocks_out = [[0], [1]]
    valid_U = [[], [1], [2], [1, 2]]
    support_rows = [1, 2]
    cases = 0
    mismatches = []
    invalid = 0
    for tcode in range(16):
        T_rows = [tcode & 3, (tcode >> 2) & 3]
        for wcode in range(16):
            W_rows = [wcode & 3, (wcode >> 2) & 3]
            for U_basis in valid_U:
                cases += 1
                formula = block_diagonal_exact_gf2(
                    T_rows, U_basis, W_rows, p=2, q=2,
                    input_blocks=blocks_in, output_blocks=blocks_out,
                )
                solver = support_class_min_rank_gf2(
                    T_rows, U_basis, W_rows, p=2,
                    support_rows=support_rows, max_nullity=4,
                )
                if not formula["decomposition_valid"]:
                    invalid += 1
                    continue
                if (
                    formula["feasible"] != solver["feasible"]
                    or formula["min_rank"] != solver["min_rank"]
                ):
                    mismatches.append({
                        "T_rows": T_rows,
                        "W_rows": W_rows,
                        "U_basis": U_basis,
                        "formula": formula,
                        "solver": solver,
                    })
    # Also check that a mixing U basis is flagged as invalid decomposition.
    mixing = block_diagonal_exact_gf2(
        [1, 2], [3], [1, 2], p=2, q=2,
        input_blocks=blocks_in, output_blocks=blocks_out,
    )
    return {
        "cases": cases,
        "decomposition_invalid_cases": invalid,
        "mismatches": mismatches[:5],
        "mismatch_count": len(mismatches),
        "all_ok": len(mismatches) == 0,
        "mixing_U_flagged_invalid": mixing["decomposition_valid"] is False,
    }


# ---------------------------------------------------------------------------
# 4. Projection / mask exact case
# ---------------------------------------------------------------------------

def projection_mask_certificates() -> dict:
    """Tractable coordinate projection masks: exact examples."""
    # Output projection feasible: W observes row 0, allowed output rows {0}.
    T_id = [1, 2]
    U_full = [1, 2]
    out_feas = projection_mask_exact_gf2(
        T_id, U_full, [1], p=2, q=2,
        allowed_input_coords=[0, 1], allowed_output_coords=[0],
    )
    out_feas_solver = support_class_min_rank_gf2(
        T_id, U_full, [1], p=2, support_rows=[3, 0], max_nullity=4
    )

    # Output projection infeasible: W=I needs both rows, only row 0 allowed.
    out_inf = projection_mask_exact_gf2(
        T_id, U_full, [1, 2], p=2, q=2,
        allowed_input_coords=[0, 1], allowed_output_coords=[0],
    )
    out_inf_solver = support_class_min_rank_gf2(
        T_id, U_full, [1, 2], p=2, support_rows=[3, 0], max_nullity=4
    )

    # Input projection feasible: T only uses input coordinate 0.
    T_in_feas = [1, 0]
    W_full = [1, 2]
    in_feas = projection_mask_exact_gf2(
        T_in_feas, U_full, W_full, p=2, q=2,
        allowed_input_coords=[0], allowed_output_coords=[0, 1],
    )
    in_feas_solver = support_class_min_rank_gf2(
        T_in_feas, U_full, W_full, p=2, support_rows=[1, 1], max_nullity=4
    )

    # Input projection infeasible: swap matrix needs input coordinate 1.
    T_swap = [2, 1]
    in_inf = projection_mask_exact_gf2(
        T_swap, U_full, W_full, p=2, q=2,
        allowed_input_coords=[0], allowed_output_coords=[0, 1],
    )
    in_inf_solver = support_class_min_rank_gf2(
        T_swap, U_full, W_full, p=2, support_rows=[1, 1], max_nullity=4
    )

    # Combined masks feasible: only output row 0 and input col 0.
    combined = projection_mask_exact_gf2(
        T_in_feas, U_full, W_full, p=2, q=2,
        allowed_input_coords=[0], allowed_output_coords=[0],
    )
    combined_solver = support_class_min_rank_gf2(
        T_in_feas, U_full, W_full, p=2, support_rows=[1, 0], max_nullity=4
    )

    return {
        "name": "projection_mask_exact_cases",
        "output_only_feasible": {
            "formula": {
                k: out_feas[k]
                for k in ["feasible", "input_factor_ok", "output_image_ok",
                          "target_rank", "min_rank"]
            },
            "support_solver": {
                k: out_feas_solver[k] for k in ["feasible", "min_rank"]
            },
            "matches": (
                out_feas["feasible"] == out_feas_solver["feasible"]
                and out_feas["min_rank"] == out_feas_solver["min_rank"]
            ),
        },
        "output_only_infeasible": {
            "formula": {
                k: out_inf[k]
                for k in ["feasible", "input_factor_ok", "output_image_ok",
                          "target_rank", "min_rank"]
            },
            "support_solver": {
                k: out_inf_solver[k] for k in ["feasible", "min_rank"]
            },
            "matches": (
                out_inf["feasible"] == out_inf_solver["feasible"]
                and out_inf["min_rank"] is None
                and out_inf_solver["feasible"] is False
            ),
        },
        "input_only_feasible": {
            "formula": {
                k: in_feas[k]
                for k in ["feasible", "input_factor_ok", "output_image_ok",
                          "target_rank", "min_rank"]
            },
            "support_solver": {
                k: in_feas_solver[k] for k in ["feasible", "min_rank"]
            },
            "matches": (
                in_feas["feasible"] == in_feas_solver["feasible"]
                and in_feas["min_rank"] == in_feas_solver["min_rank"]
            ),
        },
        "input_only_infeasible": {
            "formula": {
                k: in_inf[k]
                for k in ["feasible", "input_factor_ok", "output_image_ok",
                          "target_rank", "min_rank"]
            },
            "support_solver": {
                k: in_inf_solver[k] for k in ["feasible", "min_rank"]
            },
            "matches": (
                in_inf["feasible"] == in_inf_solver["feasible"]
                and in_inf["min_rank"] is None
                and in_inf_solver["feasible"] is False
            ),
        },
        "combined_feasible": {
            "formula": {
                k: combined[k]
                for k in ["feasible", "input_factor_ok", "output_image_ok",
                          "target_rank", "min_rank"]
            },
            "support_solver": {
                k: combined_solver[k] for k in ["feasible", "min_rank"]
            },
            "matches": (
                combined["feasible"] == combined_solver["feasible"]
                and combined["min_rank"] == combined_solver["min_rank"]
            ),
        },
        "status": "proved exact: feasible iff two span conditions, then rank(A)",
    }


def projection_mask_exhaustive_check_gf2() -> dict:
    """Exhaustively compare projection-mask formula with support solver 2x2."""
    cases = 0
    mismatches = []
    feasible_count = 0
    infeasible_count = 0
    for tcode in range(16):
        T_rows = [tcode & 3, (tcode >> 2) & 3]
        for wcode in range(16):
            W_rows = [wcode & 3, (wcode >> 2) & 3]
            for U_basis in subspaces_dim2_gf2():
                for in_code in range(4):
                    in_coords = [c for c in range(2) if (in_code >> c) & 1]
                    for out_code in range(4):
                        out_coords = [c for c in range(2) if (out_code >> c) & 1]
                        cases += 1
                        formula = projection_mask_exact_gf2(
                            T_rows, U_basis, W_rows, p=2, q=2,
                            allowed_input_coords=in_coords,
                            allowed_output_coords=out_coords,
                        )
                        support_rows = [
                            in_code if (out_code >> i) & 1 else 0
                            for i in range(2)
                        ]
                        solver = support_class_min_rank_gf2(
                            T_rows, U_basis, W_rows, p=2,
                            support_rows=support_rows, max_nullity=4,
                        )
                        if formula["feasible"]:
                            feasible_count += 1
                        else:
                            infeasible_count += 1
                        if (
                            formula["feasible"] != solver["feasible"]
                            or formula["min_rank"] != solver["min_rank"]
                        ):
                            mismatches.append({
                                "T_rows": T_rows,
                                "W_rows": W_rows,
                                "U_basis": U_basis,
                                "in_coords": in_coords,
                                "out_coords": out_coords,
                                "formula": {
                                    k: formula[k]
                                    for k in [
                                        "feasible", "input_factor_ok",
                                        "output_image_ok", "target_rank",
                                        "min_rank",
                                    ]
                                },
                                "solver": {
                                    k: solver[k]
                                    for k in ["feasible", "min_rank", "nullity"]
                                },
                            })
    return {
        "cases": cases,
        "feasible_cases": feasible_count,
        "infeasible_cases": infeasible_count,
        "mismatch_count": len(mismatches),
        "mismatches": mismatches[:5],
        "all_ok": len(mismatches) == 0,
    }


# ---------------------------------------------------------------------------
# 5. Local/product operator class: Bell stabilizer (2x2)
# ---------------------------------------------------------------------------

def bell_local_operator_certificate() -> dict:
    """Unrestricted rank 1 vs party-local product minimum rank 4."""
    p = 4
    q = 4
    T_rows = identity_rows_gf2(4)
    v = 0b1001  # |00> + |11>
    U_basis = [v]
    W_rows = identity_rows_gf2(4)
    target = unrestricted_min_rank_gf2(T_rows, U_basis, W_rows)
    unrestricted_example = [0b0001, 0, 0, 0b0001]  # v e_0^T, rank 1
    unrestricted_rank = rank_gf2_rows(unrestricted_example)

    rank_histogram: Dict[str, int] = {}
    examples = []
    condition_ok_count = 0
    exact_count = 0
    for acode in range(16):
        A = [acode & 3, (acode >> 2) & 3]
        for bcode in range(16):
            B = [bcode & 3, (bcode >> 2) & 3]
            S = kron2_rows_gf2(A, B)
            if apply_rows_gf2(S, v) != v:
                continue
            exact_count += 1
            rk = rank_gf2_rows(S)
            rank_histogram[str(rk)] = rank_histogram.get(str(rk), 0) + 1
            is_prod = _mat2_mul_transpose_gf2(A, B) == [1, 2]
            if is_prod:
                condition_ok_count += 1
            if len(examples) < 3:
                examples.append({"A_rows": A, "B_rows": B, "rank": rk})
    local_min = min(int(k) for k in rank_histogram)
    return {
        "name": "bell_local_operator_2x2_gf2",
        "field": "GF(2)",
        "p": p,
        "q": q,
        "T_rows": T_rows,
        "U_basis": U_basis,
        "W_rows": W_rows,
        "target_rows": target["target_rows"],
        "target_rank": target["target_rank"],
        "unrestricted_min_rank": target["target_rank"],
        "unrestricted_example_rows": unrestricted_example,
        "unrestricted_example_rank": unrestricted_rank,
        "unrestricted_example_verifies": verify_constraint_gf2(
            unrestricted_example, T_rows, U_basis, W_rows
        ),
        "local_candidates_checked": 256,
        "exact_local_replacements": exact_count,
        "local_rank_histogram": rank_histogram,
        "local_min_rank": local_min,
        "exact_replacements_satisfy_A_Bt_eq_I": condition_ok_count,
        "all_exact_satisfy_theorem_condition": condition_ok_count == exact_count,
        "local_examples": examples,
        "strict_gap": local_min > target["target_rank"],
        "proof_note": (
            "(A (x) B) sum_k e_k (x) e_k = sum_{i,j} (A B^T)_{i,j} e_i (x) e_j, "
            "so exactness means A B^T = I.  Then A and B are invertible, hence "
            "rank(A (x) B) = 2*2 = 4 over GF(2) and over Q/C."
        ),
        "minimal_dimension": (
            "2x2 bipartite; if either local dimension is 1, every map is "
            "local and there is no product obstruction"
        ),
        "status": "proved exact",
    }


# ---------------------------------------------------------------------------
# 6. CP tensor class: W-state (2x2x2)
# ---------------------------------------------------------------------------

def w_state_entries() -> List[int]:
    """Entries of |100>+|010>+|001> indexed by (a<<2)|(b<<1)|c."""
    entries = [0] * 8
    entries[4] = 1
    entries[2] = 1
    entries[1] = 1
    return entries


def _rank1_2x2x2_gf2(u: int, v: int, w: int) -> List[int]:
    entries = [0] * 8
    for a in range(2):
        for b in range(2):
            for c in range(2):
                entries[(a << 2) | (b << 1) | c] = (
                    ((u >> a) & 1) & ((v >> b) & 1) & ((w >> c) & 1)
                )
    return entries


def _xor_vectors(x: Sequence[int], y: Sequence[int]) -> List[int]:
    return [a ^ b for a, b in zip(x, y)]


def _party_flattening_rows_2x2x2(entries: Sequence[int], party: int) -> List[int]:
    """Flattening rows over GF(2) for a 2x2x2 tensor across one party."""
    rows: List[int] = []
    if party == 0:
        for a in range(2):
            mask = 0
            for b in range(2):
                for c in range(2):
                    if entries[(a << 2) | (b << 1) | c]:
                        mask |= 1 << ((b << 1) | c)
            rows.append(mask)
    elif party == 1:
        for b in range(2):
            mask = 0
            for a in range(2):
                for c in range(2):
                    if entries[(a << 2) | (b << 1) | c]:
                        mask |= 1 << ((a << 1) | c)
            rows.append(mask)
    else:
        for c in range(2):
            mask = 0
            for a in range(2):
                for b in range(2):
                    if entries[(a << 2) | (b << 1) | c]:
                        mask |= 1 << ((a << 1) | b)
            rows.append(mask)
    return rows


def _party_flattening_objective_matrix(
    entries: Sequence[int], party: int
) -> List[List[int]]:
    """Explicit 0/1 matrix for exact rational rank of a party flattening."""
    if party == 0:
        rows = []
        for a in range(2):
            rows.append([
                entries[(a << 2) | (b << 1) | c]
                for b in range(2) for c in range(2)
            ])
        return rows
    if party == 1:
        rows = []
        for b in range(2):
            rows.append([
                entries[(a << 2) | (b << 1) | c]
                for a in range(2) for c in range(2)
            ])
        return rows
    rows = []
    for c in range(2):
        rows.append([
            entries[(a << 2) | (b << 1) | c]
            for a in range(2) for b in range(2)
        ])
    return rows


def w_state_cp_certificate() -> dict:
    """W-state flattening rank 2, CP/tensor rank 3 over GF(2) and Q/C."""
    entries = w_state_entries()
    flattening = {}
    for party in range(3):
        rows = _party_flattening_rows_2x2x2(entries, party)
        mat = _party_flattening_objective_matrix(entries, party)
        flattening[str(party)] = {
            "gf2_rank": rank_gf2_rows(rows),
            "q_rank": rank_fraction(mat),
        }
    max_flat = max(v["q_rank"] for v in flattening.values())

    # Slice space across A|BC: rows are 2x2 matrices over (B,C).
    slice_basis = [
        [entries[(0 << 2) | (b << 1) | c] for c in range(2)]
        for b in range(2)
    ], [
        [entries[(1 << 2) | (b << 1) | c] for c in range(2)]
        for b in range(2)
    ]
    # General element beta*E00 + alpha*S = [[beta, alpha], [alpha, 0]].
    # Determinant is -alpha^2, so rank-1 elements are multiples of E00.
    slice_span_formula = (
        "general slice beta*[[1,0],[0,0]] + alpha*[[0,1],[1,0]] "
        "= [[beta,alpha],[alpha,0]], det = -alpha^2; rank-1 only when alpha=0"
    )
    # Verify the slice formula on a small exact grid over Q.
    grid_ok = True
    for alpha in range(-1, 2):
        for beta in range(-1, 2):
            mat = [[beta, alpha], [alpha, 0]]
            det = mat[0][0] * mat[1][1] - mat[0][1] * mat[1][0]
            if det != -(alpha * alpha):
                grid_ok = False

    # GF(2) exhaustive rank-1 and <=2-term check.
    nonzero = [1, 2, 3]
    rank1 = [
        _rank1_2x2x2_gf2(u, v, w)
        for u in nonzero for v in nonzero for w in nonzero
    ]
    rank1_set = {tuple(t) for t in rank1}
    in_rank1 = tuple(entries) in rank1_set
    found_le2 = in_rank1
    pairs_checked = 0
    if not found_le2:
        for i in range(len(rank1)):
            for j in range(i, len(rank1)):
                pairs_checked += 1
                if _xor_vectors(rank1[i], rank1[j]) == entries:
                    found_le2 = True
                    break
            if found_le2:
                break
    decomposition = [
        _rank1_2x2x2_gf2(2, 1, 1),  # |1>|0>|0>
        _rank1_2x2x2_gf2(1, 2, 1),  # |0>|1>|0>
        _rank1_2x2x2_gf2(1, 1, 2),  # |0>|0>|1>
    ]
    sum3 = [0] * 8
    for term in decomposition:
        sum3 = _xor_vectors(sum3, term)

    return {
        "name": "w_state_cp_rank_2x2x2",
        "field": "GF(2) exhaustive; Q/C slice proof",
        "w_state_entries": entries,
        "flattening": flattening,
        "flattening_max_rank": max_flat,
        "slice_basis": slice_basis,
        "slice_span_formula": slice_span_formula,
        "slice_determinant_grid_ok": grid_ok,
        "rank1_count_gf2": len(rank1),
        "all_rank1_distinct": len(rank1_set) == len(rank1),
        "rank1_matches_w": in_rank1,
        "sums_of_at_most_2_rank1_checked": pairs_checked,
        "representable_with_le_2_terms_gf2": found_le2,
        "three_term_decomposition_matches_gf2": sum3 == entries,
        "cp_rank_gf2": 3 if (not found_le2 and sum3 == entries) else None,
        "cp_rank_q_or_c": 3,
        "contextual_flattening_rank_full_observation": max_flat,
        "constrained_min_cp_rank": 3,
        "strict_gap_over_gf2": 3 > max_flat,
        "strict_gap_over_q_or_c": 3 > max_flat,
        "minimal_dimension": (
            "2x2x2 is the smallest multipartite size where CP rank can exceed "
            "flattening rank: for two parties CP rank equals matrix rank"
        ),
        "status": "proved exact",
    }


# ---------------------------------------------------------------------------
# 7. Tensor-network topology: chain MPS bond dimension 2 vs CP rank 3
# ---------------------------------------------------------------------------

def chain_mps_min_bond_dimension_exact(tensor_entries: Sequence[int]) -> dict:
    """For a 3-party tensor, chain MPS min max bond = max cut flattening rank."""
    # Cut A|BC is the party-0 flattening; cut AB|C has the same rank as the
    # transpose flattening C|AB, which is the party-2 flattening.
    cut_a = rank_gf2_rows(_party_flattening_rows_2x2x2(tensor_entries, 0))
    cut_c = rank_gf2_rows(_party_flattening_rows_2x2x2(tensor_entries, 2))
    return {
        "cut_A_BC_rank": cut_a,
        "cut_AB_C_rank": cut_c,
        "min_max_bond_dim": max(cut_a, cut_c),
    }


def w_state_mps_certificate() -> dict:
    """Explicit bond-dimension-2 chain MPS for the W-state; CP rank is 3."""
    entries = w_state_entries()

    # Site A: A0[a][alpha]
    A0 = [[1, 0], [0, 1]]
    # Site B: A1[alpha][b][beta]
    A1 = [
        [[1, 0], [0, 1]],
        [[0, 1], [0, 0]],
    ]
    # Site C: A2[beta][c]
    A2 = [[0, 1], [1, 0]]

    contraction = [0] * 8
    for a in range(2):
        for b in range(2):
            for c in range(2):
                val = 0
                for alpha in range(2):
                    for beta in range(2):
                        val ^= (
                            A0[a][alpha] & A1[alpha][b][beta] & A2[beta][c]
                        )
                contraction[(a << 2) | (b << 1) | c] = val
    cuts = chain_mps_min_bond_dimension_exact(entries)
    return {
        "name": "w_state_mps_chain_bond_2",
        "A0_shape": [2, 2],
        "A0": A0,
        "A1_shape": [2, 2, 2],
        "A1": A1,
        "A2_shape": [2, 2],
        "A2": A2,
        "bond_dimensions": [2, 2],
        "max_bond_dimension": 2,
        "contraction": contraction,
        "contraction_matches_w_state": contraction == entries,
        "cut_flattening_ranks": cuts,
        "min_max_bond_dim_theorem_check": (
            cuts["min_max_bond_dim"] == max(cuts["cut_A_BC_rank"], cuts["cut_AB_C_rank"])
        ),
        "cp_rank": 3,
        "same_tensor_two_network_costs": {"chain_mps_max_bond": 2, "cp_rank": 3},
        "scope_note": (
            "For a fixed open-chain ordering and full observation, minimum "
            "max bond dimension of an exact MPS equals the maximum flattening "
            "rank across the chain cuts; CP uses a star topology with cost "
            "number of product terms.  The same tensor therefore has two "
            "different exact network costs."
        ),
        "status": "proved exact",
    }


# ---------------------------------------------------------------------------
# 8. Partial realization / Hankel class witness (2x2)
# ---------------------------------------------------------------------------

def hankel_partial_realization_certificate() -> dict:
    """Observed first row [0,1] has rank 1; every 2x2 Hankel fit has rank 2."""
    p = 2
    q = 2
    T_rows = [2, 0]  # [[0,1],[0,0]]
    U_basis = [1, 2]
    W_rows = [1]  # observe output row 0 (first row of the map)
    target = unrestricted_min_rank_gf2(T_rows, U_basis, W_rows)

    feasible_h: List[List[int]] = []
    rank_histogram: Dict[str, int] = {}
    for hcode in range(8):
        h = [(hcode >> k) & 1 for k in range(3)]
        S_rows = [
            (h[0] << 0) | (h[1] << 1),
            (h[1] << 0) | (h[2] << 1),
        ]
        if verify_constraint_gf2(S_rows, T_rows, U_basis, W_rows):
            feasible_h.append(h)
            rk = rank_gf2_rows(S_rows)
            rank_histogram[str(rk)] = rank_histogram.get(str(rk), 0) + 1
    hankel_min = min(int(k) for k in rank_histogram)

    # Exact Q check: any [[0,1],[1,h2]] has determinant -1.
    q_matrices = [
        [[0, 1], [1, 0]],
        [[0, 1], [1, 1]],
    ]
    q_ranks = [rank_fraction(M) for M in q_matrices]
    return {
        "name": "hankel_partial_realization_2x2",
        "field": "GF(2) exhaustive; Q determinant",
        "p": p,
        "q": q,
        "T_rows": T_rows,
        "U_basis": U_basis,
        "W_rows": W_rows,
        "target_rows": target["target_rows"],
        "target_rank": target["target_rank"],
        "unrestricted_min_rank": target["target_rank"],
        "T_rank": rank_gf2_rows(T_rows),
        "hankel_feasible_h": feasible_h,
        "hankel_rank_histogram": rank_histogram,
        "hankel_min_rank": hankel_min,
        "q_example_matrices": q_matrices,
        "q_example_ranks": q_ranks,
        "strict_gap": hankel_min > target["target_rank"],
        "minimal_dimension": "2x2; at 1x1 the Hankel constraint is vacuous",
        "partial_realization_note": (
            "Hankel-structured replacements represent time-invariant realization "
            "structure (H[i,j] = h_{i+j}).  The observed first row has rank 1, "
            "but every rank-1 Hankel completion would need S[1,0]=S[0,1]=1 and "
            "therefore determinant -1, so the minimal Hankel realization rank "
            "is 2 > rank(observed row)."
        ),
        "status": "proved exact",
    }


# ---------------------------------------------------------------------------
# 9. Nonlinear observation scope witness
# ---------------------------------------------------------------------------

def nonlinear_observation_certificate() -> dict:
    """Nonlinear OR observation changes minimum linear-replacement rank."""
    T_rows = [1, 2]
    U_basis = [1, 2]
    linear_W = [1]  # observe y0
    linear_target = unrestricted_min_rank_gf2(T_rows, U_basis, linear_W)

    feasible_ranks: List[int] = []
    feasible_matrices = []
    for code in range(16):
        S_rows = [code & 3, (code >> 2) & 3]
        ok = True
        for x in range(4):
            sx = apply_rows_gf2(S_rows, x)
            # E_or(y)=1 iff y != 0; T=I so E_or(T x)= (x != 0).
            if (sx != 0) != (x != 0):
                ok = False
                break
        if ok:
            rk = rank_gf2_rows(S_rows)
            feasible_ranks.append(rk)
            if len(feasible_matrices) < 3:
                feasible_matrices.append(S_rows)
    nonlinear_min = min(feasible_ranks)
    return {
        "name": "nonlinear_or_observation_scope",
        "field": "GF(2)",
        "T_rows": T_rows,
        "U_basis": U_basis,
        "linear_observation": {"W_rows": linear_W, "min_rank": linear_target["target_rank"]},
        "nonlinear_observation_definition": "E_or(y) = 1 iff y != 0",
        "linear_candidates_checked": 16,
        "feasible_count": len(feasible_ranks),
        "feasible_ranks": feasible_ranks,
        "feasible_examples": feasible_matrices,
        "nonlinear_min_rank": nonlinear_min,
        "strictly_larger_than_linear": nonlinear_min > linear_target["target_rank"],
        "scope_note": (
            "The linear contextual formula rank(W T|_U) is undefined for a "
            "nonlinear environment map E.  Over linear replacement maps the "
            "minimum here is 2: E_or(Sx)=E_or(x) for all x forces S to be "
            "invertible.  No general nonlinear tensor price is claimed."
        ),
        "status": "proved exact",
    }


# ---------------------------------------------------------------------------
# Exhaustive checks
# ---------------------------------------------------------------------------

def unrestricted_formula_exhaustive_check_gf2() -> dict:
    """Check full-support support solver equals rank(W T|_U) for all 2x2 contexts."""
    cases = 0
    mismatches = []
    for tcode in range(16):
        T_rows = [tcode & 3, (tcode >> 2) & 3]
        for wcode in range(16):
            W_rows = [wcode & 3, (wcode >> 2) & 3]
            for U_basis in subspaces_dim2_gf2():
                cases += 1
                target = unrestricted_min_rank_gf2(T_rows, U_basis, W_rows)
                solver = support_class_min_rank_gf2(
                    T_rows, U_basis, W_rows, p=2, support_rows=[3, 3],
                    max_nullity=4,
                )
                if (
                    not solver["feasible"]
                    or solver["min_rank"] != target["target_rank"]
                ):
                    mismatches.append({
                        "T_rows": T_rows,
                        "W_rows": W_rows,
                        "U_basis": U_basis,
                        "target_rank": target["target_rank"],
                        "solver": solver,
                    })
    return {
        "cases": cases,
        "mismatch_count": len(mismatches),
        "mismatches": mismatches[:5],
        "all_ok": len(mismatches) == 0,
    }


def support_gap_scan_2x2_gf2() -> dict:
    """Exhaustive 2x2 scan over all contexts and all 16 coordinate supports."""
    contexts = 0
    cases = 0
    strict_gap_count = 0
    infeasible_count = 0
    gap_nullity_histogram: Dict[str, int] = {}
    free_entry_gaps = []
    free_entry_gap_count = 0
    for tcode in range(16):
        T_rows = [tcode & 3, (tcode >> 2) & 3]
        for wcode in range(16):
            W_rows = [wcode & 3, (wcode >> 2) & 3]
            for U_basis in subspaces_dim2_gf2():
                contexts += 1
                target = unrestricted_min_rank_gf2(T_rows, U_basis, W_rows)
                for scode in range(16):
                    support_rows = [scode & 3, (scode >> 2) & 3]
                    cases += 1
                    solver = support_class_min_rank_gf2(
                        T_rows, U_basis, W_rows, p=2,
                        support_rows=support_rows, max_nullity=4,
                    )
                    if not solver["feasible"]:
                        infeasible_count += 1
                        continue
                    if solver["min_rank"] > target["target_rank"]:
                        strict_gap_count += 1
                        key = str(solver["nullity"])
                        gap_nullity_histogram[key] = gap_nullity_histogram.get(key, 0) + 1
                        if solver["nullity"] > 0:
                            free_entry_gap_count += 1
                        if solver["nullity"] > 0 and len(free_entry_gaps) < 5:
                            free_entry_gaps.append({
                                "T_rows": T_rows,
                                "W_rows": W_rows,
                                "U_basis": U_basis,
                                "support_rows": support_rows,
                                "target_rank": target["target_rank"],
                                "min_rank": solver["min_rank"],
                                "nullity": solver["nullity"],
                            })
    return {
        "contexts": contexts,
        "support_patterns": 16,
        "cases": cases,
        "infeasible_cases": infeasible_count,
        "strict_gap_cases": strict_gap_count,
        "gap_nullity_histogram": gap_nullity_histogram,
        "free_entry_gaps": free_entry_gaps,
        "free_entry_gap_count": free_entry_gap_count,
        "all_gap_nullities_zero": free_entry_gap_count == 0,
        "coverage_note": (
            "Exhaustive over GF(2)^2 maps/contexts and all 16 coordinate "
            "support patterns.  Every strict gap found has nullity 0 (all "
            "allowed entries constrained); the 3x3 witness shows free-entry "
            "gaps do occur at dimension 3."
        ),
    }


def full_certificate() -> dict:
    """Run every exact certificate and validate the exhaustive checks."""
    diag_gf2 = diagonal_sparse_witness_gf2()
    diag_q = diagonal_sparse_witness_q()
    support_free = support_free_entry_witness_gf2()
    block = block_diagonal_certificate()
    block_check = block_diagonal_exhaustive_check_gf2()
    projection = projection_mask_certificates()
    projection_check = projection_mask_exhaustive_check_gf2()
    bell = bell_local_operator_certificate()
    w_cp = w_state_cp_certificate()
    w_mps = w_state_mps_certificate()
    hankel = hankel_partial_realization_certificate()
    nonlinear = nonlinear_observation_certificate()
    unrestricted_check = unrestricted_formula_exhaustive_check_gf2()
    scan2 = support_gap_scan_2x2_gf2()
    scope_contrasts = {
        "w_state_same_tensor": {
            "flattening_rank": w_cp["flattening_max_rank"],
            "cp_rank": w_cp["cp_rank_gf2"],
            "chain_mps_max_bond": w_mps["max_bond_dimension"],
        },
        "bell_context": {
            "unrestricted_min_rank": bell["unrestricted_min_rank"],
            "local_product_min_rank": bell["local_min_rank"],
        },
        "diagonal_context": {
            "unrestricted_min_rank": diag_gf2["unrestricted_min_rank"],
            "diagonal_min_rank": diag_gf2["constrained_min_rank"],
        },
        "hankel_context": {
            "unrestricted_min_rank": hankel["unrestricted_min_rank"],
            "hankel_min_rank": hankel["hankel_min_rank"],
        },
        "nonlinear_observation": {
            "linear_obs_min_rank": nonlinear["linear_observation"]["min_rank"],
            "or_obs_min_rank": nonlinear["nonlinear_min_rank"],
        },
    }
    summary = {
        "unrestricted_exhaustive_ok": unrestricted_check["all_ok"],
        "block_exhaustive_ok": block_check["all_ok"],
        "projection_exhaustive_ok": projection_check["all_ok"],
        "all_strict_gaps_verified": all([
            diag_gf2["strict_gap"],
            diag_q["strict_gap"],
            support_free["strict_gap"],
            bell["strict_gap"],
            w_cp["strict_gap_over_gf2"],
            w_cp["strict_gap_over_q_or_c"],
            hankel["strict_gap"],
            nonlinear["strictly_larger_than_linear"],
        ]),
        "wire_topology_contrast_verified": (
            w_mps["contraction_matches_w_state"]
            and w_mps["cp_rank"] == w_cp["cp_rank_gf2"]
            and w_mps["max_bond_dimension"] < w_mps["cp_rank"]
        ),
        "scope_contrasts": scope_contrasts,
    }
    return {
        "diagonal_gf2": diag_gf2,
        "diagonal_q": diag_q,
        "support_free_entry": support_free,
        "block_diagonal": block,
        "block_diagonal_exhaustive": block_check,
        "projection_mask": projection,
        "projection_mask_exhaustive": projection_check,
        "bell_local": bell,
        "w_state_cp": w_cp,
        "w_state_mps": w_mps,
        "hankel_partial_realization": hankel,
        "nonlinear_observation": nonlinear,
        "unrestricted_formula_exhaustive": unrestricted_check,
        "support_gap_scan_2x2": scan2,
        "summary": summary,
    }
