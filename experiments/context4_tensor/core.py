"""Exact constrained contextual rank over GF(2) and Q for small instances.

Conventions
-----------
A linear map ``T : F^p -> F^q`` over GF(2) is represented by ``T_rows``: a list
of ``q`` ints, where bit ``j`` of ``T_rows[i]`` is the matrix entry ``T[i, j]``.

A linear context is ``E = (U, W)``:

* ``U_basis`` is a list of independent input-bit masks spanning the admissible
  input subspace ``U <= F^p`` (each list element is a column vector);
* ``W_rows`` is a list of output-bit masks; row ``r`` of the observed quotient
  ``W : F^q -> F^k`` has bit ``i`` equal to ``W[r, i]``.

The contextual constraint is ``W S |_U = W T |_U``.  In coordinates of the
given basis of ``U`` this is the ``k x dim(U)`` matrix returned by
``constraint_rows_gf2``; its rank is the unrestricted contextual minimum by the
unconstrained linear rank theorem (proved independently in lane 3 and
cross-checked here).

A replacement class is declared separately.  ``support_rows`` describes a
coordinate sparsity class: bit ``j`` of ``support_rows[i]`` is 1 iff entry
``S[i, j]`` is allowed to be nonzero.  Everything else in this module is a
special case (diagonal, block sparsity) or a different declared class
(Hankel, local product, CP, chain MPS, output/input projection mask).

All ranks are exact GF(2) row ranks or exact rational ranks via
``fractions.Fraction``; no floating point or SVD is used.
"""

from __future__ import annotations

from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from experiments.contextual_tensor.exact_linalg import (
    apply_rows_gf2,
    rank_fraction,
    rank_gf2_rows,
)


# ---------------------------------------------------------------------------
# Constraint extraction
# ---------------------------------------------------------------------------

def parity(x: int) -> int:
    return x.bit_count() & 1


def constraint_rows_gf2(
    T_rows: Sequence[int],
    U_basis: Sequence[int],
    W_rows: Sequence[int],
) -> dict:
    """Return the observed target matrix ``A = W T |_U`` on the U basis.

    ``target_rows`` has one entry per row of ``W``; bit ``c`` is the observed
    output bit for the ``c``-th basis vector of ``U``.  Hence the matrix shape
    is ``len(W_rows) x dim(U)``.
    """
    T_rows = list(T_rows)
    U_basis = list(U_basis)
    W_rows = list(W_rows)
    target_rows: List[int] = []
    for w in W_rows:
        row = 0
        for c, u in enumerate(U_basis):
            tu = apply_rows_gf2(T_rows, u)
            if parity(w & tu):
                row |= 1 << c
        target_rows.append(row)
    return {
        "target_rows": target_rows,
        "target_rank": rank_gf2_rows(target_rows),
        "input_dim": len(U_basis),
        "output_dim": len(T_rows),
        "observed_rows": len(W_rows),
    }


def unrestricted_min_rank_gf2(
    T_rows: Sequence[int],
    U_basis: Sequence[int],
    W_rows: Sequence[int],
) -> dict:
    """Unrestricted linear replacement value ``rank(W T|_U)``."""
    info = constraint_rows_gf2(T_rows, U_basis, W_rows)
    info["unrestricted_min_rank"] = info["target_rank"]
    info["attainable"] = True
    return info


# ---------------------------------------------------------------------------
# Exact support/sparsity class solver over GF(2)
# ---------------------------------------------------------------------------

def _solve_affine_gf2(
    equations: Sequence[int],
    nvars: int,
) -> Optional[Tuple[int, List[int], List[int]]]:
    """Solve a GF(2) linear system given as ``mask | (rhs << nvars)`` rows.

    Returns ``(particular, nullspace_basis, pivot_columns)`` or ``None`` if
    inconsistent.  ``particular`` and each nullspace vector are int masks over
    the ``nvars`` unknowns.
    """
    rows = list(equations)
    r = 0
    pivots: List[int] = []
    for col in range(nvars):
        pivot = None
        for i in range(r, len(rows)):
            if (rows[i] >> col) & 1:
                pivot = i
                break
        if pivot is None:
            continue
        rows[r], rows[pivot] = rows[pivot], rows[r]
        for i in range(len(rows)):
            if i != r and ((rows[i] >> col) & 1):
                rows[i] ^= rows[r]
        pivots.append(col)
        r += 1
    for i in range(r, len(rows)):
        if (rows[i] >> nvars) & 1:
            return None
    particular = 0
    for i, col in enumerate(pivots):
        if (rows[i] >> nvars) & 1:
            particular |= 1 << col
    pivot_set = set(pivots)
    nullspace: List[int] = []
    for free_col in range(nvars):
        if free_col in pivot_set:
            continue
        vec = 1 << free_col
        for i, col in enumerate(pivots):
            if (rows[i] >> free_col) & 1:
                vec |= 1 << col
        nullspace.append(vec)
    return particular, nullspace, pivots


def _rows_from_assignment(
    assignment: int,
    q: int,
    index_to_entry: Sequence[Tuple[int, int]],
) -> List[int]:
    rows = [0] * q
    for idx, (i, j) in enumerate(index_to_entry):
        if (assignment >> idx) & 1:
            rows[i] |= 1 << j
    return rows


def support_class_min_rank_gf2(
    T_rows: Sequence[int],
    U_basis: Sequence[int],
    W_rows: Sequence[int],
    p: int,
    support_rows: Sequence[int],
    max_nullity: int = 16,
) -> dict:
    """Exact minimum rank over the coordinate support class on small instances.

    ``support_rows`` has one int per output row; bit ``j`` allows entry
    ``(i, j)``.  The constraint ``W S|_U = W T|_U`` becomes an affine GF(2)
    linear system in the allowed entries.  The solver computes the affine
    solution space exactly and enumerates all ``2**nullity`` feasible matrices
    when ``nullity <= max_nullity``.  ``min_rank`` is exact in that case; the
    lower bound ``target_rank <= min_rank`` holds for every feasible class.
    """
    T_rows = list(T_rows)
    U_basis = list(U_basis)
    W_rows = list(W_rows)
    support_rows = list(support_rows)
    q = len(T_rows)
    if len(support_rows) != q:
        raise ValueError("support_rows length must equal number of output rows")

    target = constraint_rows_gf2(T_rows, U_basis, W_rows)
    target_rows = target["target_rows"]
    target_rank = target["target_rank"]

    index_to_entry: List[Tuple[int, int]] = []
    entry_to_index: Dict[Tuple[int, int], int] = {}
    for i in range(q):
        for j in range(p):
            if (support_rows[i] >> j) & 1:
                entry_to_index[(i, j)] = len(index_to_entry)
                index_to_entry.append((i, j))
    nvars = len(index_to_entry)

    equations: List[int] = []
    for r, w in enumerate(W_rows):
        for c, u in enumerate(U_basis):
            mask = 0
            for (i, j), idx in entry_to_index.items():
                if ((w >> i) & 1) and ((u >> j) & 1):
                    mask ^= 1 << idx
            rhs = (target_rows[r] >> c) & 1
            equations.append(mask | (rhs << nvars))

    solved = _solve_affine_gf2(equations, nvars)
    if solved is None:
        return {
            "feasible": False,
            "target_rows": target_rows,
            "target_rank": target_rank,
            "support_size": nvars,
            "nullity": None,
            "feasible_count": 0,
            "min_rank": None,
            "witness_rows": None,
            "enumeration_exact": True,
            "max_nullity": max_nullity,
        }

    particular, nullspace, _pivots = solved
    nullity = len(nullspace)
    out = {
        "feasible": True,
        "target_rows": target_rows,
        "target_rank": target_rank,
        "support_size": nvars,
        "nullity": nullity,
        "feasible_count": 1 << nullity,
        "min_rank": None,
        "witness_rows": None,
        "enumeration_exact": nullity <= max_nullity,
        "max_nullity": max_nullity,
    }
    if nullity > max_nullity:
        return out

    best_rank: Optional[int] = None
    best_rows: Optional[List[int]] = None
    rank_histogram: Dict[str, int] = {}
    for combo in range(1 << nullity):
        assignment = particular
        for t, vec in enumerate(nullspace):
            if (combo >> t) & 1:
                assignment ^= vec
        S_rows = _rows_from_assignment(assignment, q, index_to_entry)
        rk = rank_gf2_rows(S_rows)
        rank_histogram[str(rk)] = rank_histogram.get(str(rk), 0) + 1
        if best_rank is None or rk < best_rank:
            best_rank = rk
            best_rows = S_rows
    out["min_rank"] = best_rank
    out["witness_rows"] = best_rows
    out["lower_bound_attained"] = best_rank == target_rank
    out["feasible_rank_histogram"] = rank_histogram
    return out


def verify_constraint_gf2(
    S_rows: Sequence[int],
    T_rows: Sequence[int],
    U_basis: Sequence[int],
    W_rows: Sequence[int],
) -> bool:
    """Check ``W S|_U = W T|_U`` exactly over GF(2)."""
    return (
        constraint_rows_gf2(S_rows, U_basis, W_rows)["target_rows"]
        == constraint_rows_gf2(T_rows, U_basis, W_rows)["target_rows"]
    )


# ---------------------------------------------------------------------------
# Tractable exact case 1: direct sums / block-diagonal classes
# ---------------------------------------------------------------------------

def _mask_supported_in(mask: int, block_mask: int) -> bool:
    return (mask & ~block_mask) == 0


def block_diagonal_exact_gf2(
    T_rows: Sequence[int],
    U_basis: Sequence[int],
    W_rows: Sequence[int],
    p: int,
    q: int,
    input_blocks: Sequence[Sequence[int]],
    output_blocks: Sequence[Sequence[int]],
) -> dict:
    """Exact formula for aligned block-diagonal replacement classes.

    ``input_blocks`` and ``output_blocks`` partition the input and output
    coordinate lists into matching blocks.  The allowed replacement class is
    the set of matrices supported only on entries ``(i, j)`` with output
    coordinate ``i`` and input coordinate ``j`` in the same block index.

    The decomposition is valid only if every U basis vector is supported in a
    single input block and every W row is supported in a single output block.
    Under that condition:

    * if some off-block target entry is nonzero, no block-diagonal replacement
      exists (minimum = infinity);
    * otherwise the constraints decouple by block, and the minimum rank is
      ``sum_i rank(A_ii) = rank(A)``.
    """
    T_rows = list(T_rows)
    U_basis = list(U_basis)
    W_rows = list(W_rows)
    in_blocks = [list(block) for block in input_blocks]
    out_blocks = [list(block) for block in output_blocks]
    valid = len(in_blocks) == len(out_blocks)
    valid = valid and sorted(c for b in in_blocks for c in b) == list(range(p))
    valid = valid and sorted(c for b in out_blocks for c in b) == list(range(q))

    in_block_masks = [sum(1 << c for c in block) for block in in_blocks]
    out_block_masks = [sum(1 << c for c in block) for block in out_blocks]

    # Assign U basis vectors and W rows to blocks.
    u_groups: List[List[int]] = [[] for _ in in_blocks]
    w_groups: List[List[int]] = [[] for _ in out_blocks]
    if valid:
        for c, u in enumerate(U_basis):
            owners = [i for i, m in enumerate(in_block_masks) if _mask_supported_in(u, m)]
            if len(owners) != 1:
                valid = False
                break
            u_groups[owners[0]].append(c)
        for r, w in enumerate(W_rows):
            if w == 0:
                # A zero W row constrains nothing; assign it to block 0.
                w_groups[0].append(r)
                continue
            owners = [i for i, m in enumerate(out_block_masks) if _mask_supported_in(w, m)]
            if len(owners) != 1:
                valid = False
                break
            w_groups[owners[0]].append(r)

    target = constraint_rows_gf2(T_rows, U_basis, W_rows)
    target_rows = target["target_rows"]
    if not valid:
        return {
            "decomposition_valid": False,
            "feasible": None,
            "target_rows": target_rows,
            "target_rank": target["target_rank"],
            "block_ranks": None,
            "offblock_nonzero_count": None,
            "min_rank": None,
        }

    offblock_nonzero = 0
    block_ranks: List[int] = []
    for i in range(len(in_blocks)):
        for r in w_groups[i]:
            for c in range(len(U_basis)):
                if not (target_rows[r] >> c) & 1:
                    continue
                owner = None
                for j, group in enumerate(u_groups):
                    if c in group:
                        owner = j
                        break
                if owner != i:
                    offblock_nonzero += 1
    if offblock_nonzero:
        return {
            "decomposition_valid": True,
            "feasible": False,
            "target_rows": target_rows,
            "target_rank": target["target_rank"],
            "block_ranks": None,
            "offblock_nonzero_count": offblock_nonzero,
            "min_rank": None,
        }

    for i in range(len(in_blocks)):
        local_rows: List[int] = []
        group = u_groups[i]
        for r in w_groups[i]:
            local_mask = 0
            for local_c, c in enumerate(group):
                if (target_rows[r] >> c) & 1:
                    local_mask |= 1 << local_c
            local_rows.append(local_mask)
        block_ranks.append(rank_gf2_rows(local_rows))
    return {
        "decomposition_valid": True,
        "feasible": True,
        "target_rows": target_rows,
        "target_rank": target["target_rank"],
        "block_ranks": block_ranks,
        "offblock_nonzero_count": 0,
        "min_rank": sum(block_ranks),
        "formula_matches_target_rank": sum(block_ranks) == target["target_rank"],
    }


# ---------------------------------------------------------------------------
# Tractable exact case 2: input/output projection masks
# ---------------------------------------------------------------------------

def rows_in_span_gf2(vectors: Sequence[int], candidates: Sequence[int]) -> bool:
    """True iff every candidate row lies in span(vectors)."""
    base_rank = rank_gf2_rows(vectors)
    return rank_gf2_rows(list(vectors) + list(candidates)) == base_rank


def columns_in_span_gf2(
    vector_columns: Sequence[int],
    candidate_columns: Sequence[int],
) -> bool:
    """Span check for column vectors encoded as ints (bit r = row r)."""
    base_rank = rank_gf2_rows(vector_columns)
    return rank_gf2_rows(list(vector_columns) + list(candidate_columns)) == base_rank


def projection_mask_exact_gf2(
    T_rows: Sequence[int],
    U_basis: Sequence[int],
    W_rows: Sequence[int],
    p: int,
    q: int,
    allowed_input_coords: Optional[Sequence[int]] = None,
    allowed_output_coords: Optional[Sequence[int]] = None,
) -> dict:
    """Exact minimum rank for coordinate projection masks.

    The allowed class consists of replacements supported on the Cartesian
    product ``allowed_output_coords x allowed_input_coords`` (entry
    ``S[i, j]`` can be nonzero only if ``i`` and ``j`` are allowed).  This is
    the class ``S = P_Y S' P_X`` for coordinate projections.

    Let ``A = W T|_U``.  Feasibility is exactly:

    1. every row of ``A`` lies in the row space of ``P_X|_U`` (the target must
       factor through the allowed input coordinates), and
    2. every column of ``A`` lies in the column space of ``W P_Y`` (the target
       values must be realizable from the allowed output coordinates).

    If both conditions hold, ``min rank(S) = rank(A)``; otherwise the class is
    infeasible (minimum = infinity).
    """
    T_rows = list(T_rows)
    U_basis = list(U_basis)
    W_rows = list(W_rows)
    m_u = len(U_basis)
    k = len(W_rows)
    in_coords = list(range(p)) if allowed_input_coords is None else list(allowed_input_coords)
    out_coords = list(range(q)) if allowed_output_coords is None else list(allowed_output_coords)
    for c in in_coords:
        if not (0 <= c < p):
            raise ValueError("allowed_input_coords out of range")
    for c in out_coords:
        if not (0 <= c < q):
            raise ValueError("allowed_output_coords out of range")

    target = constraint_rows_gf2(T_rows, U_basis, W_rows)
    target_rows = target["target_rows"]
    target_rank = target["target_rank"]

    # Condition 1: rows of A in row space of P_X|_U.
    p_rows: List[int] = []
    for coord in in_coords:
        row = 0
        for c, u in enumerate(U_basis):
            if (u >> coord) & 1:
                row |= 1 << c
        p_rows.append(row)
    input_factor_ok = rows_in_span_gf2(p_rows, target_rows)

    # Condition 2: columns of A in column space of W P_Y.
    allowed_out_columns: List[int] = []
    for coord in out_coords:
        col = 0
        for r, w in enumerate(W_rows):
            if (w >> coord) & 1:
                col |= 1 << r
        allowed_out_columns.append(col)
    target_columns: List[int] = []
    for c in range(m_u):
        col = 0
        for r in range(k):
            if (target_rows[r] >> c) & 1:
                col |= 1 << r
        target_columns.append(col)
    output_image_ok = columns_in_span_gf2(allowed_out_columns, target_columns)

    feasible = input_factor_ok and output_image_ok
    return {
        "feasible": feasible,
        "input_factor_ok": input_factor_ok,
        "output_image_ok": output_image_ok,
        "target_rows": target_rows,
        "target_rank": target_rank,
        "min_rank": target_rank if feasible else None,
        "input_rows": p_rows,
        "allowed_output_columns": allowed_out_columns,
        "target_columns": target_columns,
    }


# ---------------------------------------------------------------------------
# Exact rational helpers for field-independent witnesses
# ---------------------------------------------------------------------------

def contextual_rank_q(
    T: Sequence[Sequence],
    U_columns: Sequence[Sequence],
    W_rows: Sequence[Sequence],
) -> int:
    """Exact rational rank of W T|_U for small matrices over Q."""
    n = len(T)
    m = len(T[0]) if T else 0
    ucount = len(U_columns)
    target = [
        [
            sum(
                W_rows[r][i] * T[i][j] * U_columns[c][j]
                for i in range(n)
                for j in range(m)
            )
            for c in range(ucount)
        ]
        for r in range(len(W_rows))
    ]
    return rank_fraction(target)
