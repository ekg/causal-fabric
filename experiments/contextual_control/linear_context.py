"""Exact GF(2) contextual linear rank and minimal linear replacement.

For a finite linear map T: GF(2)^n -> GF(2)^n, an allowed input subspace
U <= GF(2)^n (given by a basis of row vectors), and an observed output
quotient W (given by output covector rows), define

    r(T | U, W) = rank(W T|_U).

This module computes r exactly over GF(2), constructs an explicit linear map
S: GF(2)^n -> GF(2)^n satisfying W S|_U = W T|_U with rank(S) = r(T|U,W),
and provides a bounded brute-force minimal-rank check for n <= 3.

Conventions: vectors are Python ints; GF(2) matrices are lists of row masks
as in experiments.observability.gf2.  A row vector c acts on the right:
c T is XOR of rows selected by c.
"""

from __future__ import annotations

from itertools import combinations

from experiments.observability.gf2 import (
    mat_vec,
    parity,
    rank,
    rref,
    rowspace_basis,
    xor_selected,
)


def subspace_from_cells(cells: list[int] | tuple[int, ...], n: int) -> list[int]:
    """Basis of the coordinate subspace supported on the listed cells."""
    basis = []
    seen = set()
    for c in cells:
        if c < 0 or c >= n:
            raise ValueError("cell index out of range")
        if c not in seen:
            seen.add(c)
            basis.append(1 << c)
    return basis


def span_basis(vectors: list[int]) -> list[int]:
    return rowspace_basis(vectors)


def additive_span_contains(basis: list[int], v: int) -> bool:
    return rank(list(basis) + [v]) == len(rowspace_basis(list(basis)))


def contextual_rank(
    T_rows: list[int], U_basis: list[int], W_rows: list[int]
) -> int:
    """rank(W T|_U): rows are W T evaluated on basis vectors of U."""
    WT_rows = [xor_selected(T_rows, w) for w in W_rows]
    eval_rows = []
    for wt in WT_rows:
        m = 0
        for j, u in enumerate(U_basis):
            if parity(wt & u):
                m |= 1 << j
        eval_rows.append(m)
    return rank(eval_rows)


def _solve_preimage(W_rows: list[int], y_mask: int, n: int) -> int | None:
    """Find v in GF(2)^n with W v = y_mask (row parity equations)."""
    pivot_rows: dict[int, tuple[int, int]] = {}
    for i, wrow in enumerate(W_rows):
        m = wrow
        rhs = (y_mask >> i) & 1
        while m:
            p = m.bit_length() - 1
            if p in pivot_rows:
                pm, pr = pivot_rows[p]
                m ^= pm
                rhs ^= pr
            else:
                pivot_rows[p] = (m, rhs)
                break
        if m == 0 and rhs:
            return None
    v = 0
    for p in sorted(pivot_rows):
        row, rhs = pivot_rows[p]
        rest = row & ~(1 << p)
        bit = rhs ^ parity(rest & v)
        if bit:
            v |= 1 << p
    return v


def _express_in_basis(y: int, basis: list[int]) -> int:
    """Coefficients mask expressing y as XOR of basis rows (RREF basis)."""
    v = y
    coeff = 0
    for i, b in enumerate(basis):
        p = (b & -b).bit_length() - 1
        if (v >> p) & 1:
            v ^= b
            coeff |= 1 << i
    if v != 0:
        raise ValueError("vector not in span of basis")
    return coeff


def _extend_basis_to_full(U_basis: list[int], n: int) -> list[int]:
    """Return a basis of GF(2)^n extending independent U_basis."""
    basis = rowspace_basis(list(U_basis))
    for j in range(n):
        e = 1 << j
        if rank(basis + [e]) > len(basis):
            basis = rowspace_basis(basis + [e])
        if len(basis) == n:
            break
    return basis


def construct_minimal_replacement(
    T_rows: list[int], U_basis: list[int], W_rows: list[int]
) -> dict:
    """Construct a linear S with W S|_U = W T|_U and rank(S)=r(T|U,W).

    The construction chooses a linear section of W on Im(W) and extends it
    by zero on a complement of U.  The lower bound rank(S) >= rank(W S|_U)
    then certifies minimality among arbitrary linear replacements S.
    """
    n = len(T_rows)
    U = rowspace_basis(list(U_basis))
    if len(U) != len(list(U_basis)):
        raise ValueError("U_basis must be linearly independent")
    WT_rows = [xor_selected(T_rows, w) for w in W_rows]
    r = contextual_rank(T_rows, U, W_rows)

    # Build a basis of Im(W) and one preimage for each basis vector.
    col_generators = []
    for j in range(n):
        y_col = 0
        for i, wrow in enumerate(W_rows):
            if (wrow >> j) & 1:
                y_col |= 1 << i
        if y_col:
            col_generators.append(y_col)
    y_basis = rowspace_basis(col_generators) if col_generators else []
    preimages = []
    for y in y_basis:
        v = _solve_preimage(W_rows, y, n)
        if v is None:
            raise AssertionError("image basis vector must have a preimage")
        preimages.append(v)
    if len(y_basis) != rank(W_rows):
        raise AssertionError("image dimension must equal rank(W)")

    def section(y_mask: int) -> int:
        if y_mask == 0:
            return 0
        coeff = _express_in_basis(y_mask, y_basis)
        v = 0
        for i, pv in enumerate(preimages):
            if (coeff >> i) & 1:
                v ^= pv
        return v

    # Action of S on each domain basis vector: on U follow the section,
    # on a complement extend by zero.
    full_basis = _extend_basis_to_full(U, n)
    U_set = set(U)
    S_on_basis: dict[int, int] = {}
    for j, e in enumerate(full_basis):
        if e in U_set:
            # Desired W T e as k-bit vector.
            y = 0
            for i, wt in enumerate(WT_rows):
                if parity(wt & e):
                    y |= 1 << i
            S_on_basis[e] = section(y)
        else:
            S_on_basis[e] = 0

    # Matrix rows of S: row i has bit j = bit i of S(e_j).
    # Build columns on the standard basis by expressing e_j in full_basis.
    S_cols = [0] * n
    for j in range(n):
        e = 1 << j
        coeff = _express_in_basis(e, full_basis)
        out = 0
        for k, bvec in enumerate(full_basis):
            if (coeff >> k) & 1:
                out ^= S_on_basis[bvec]
        S_cols[j] = out
    S_rows = [0] * n
    for j, out in enumerate(S_cols):
        for i in range(n):
            if (out >> i) & 1:
                S_rows[i] |= 1 << j

    # Verify interface agreement on U basis and rank.
    for u in U:
        Su = mat_vec(S_rows, u)
        WS_u = 0
        for i, wrow in enumerate(W_rows):
            if parity(wrow & Su):
                WS_u |= 1 << i
        WT_u = 0
        for i, wt in enumerate(WT_rows):
            if parity(wt & u):
                WT_u |= 1 << i
        if WS_u != WT_u:
            raise AssertionError("constructed S does not preserve W S|_U")
    if rank(S_rows) != r:
        raise AssertionError("constructed S does not attain contextual rank")
    return {
        "S_rows": S_rows,
        "rank": rank(S_rows),
        "contextual_rank": r,
        "verified_interface": True,
    }


def minimal_replacement_rank_bruteforce(
    T_rows: list[int], U_basis: list[int], W_rows: list[int]
) -> int | None:
    """Exact minimum rank over all linear maps S for small n (n <= 3)."""
    n = len(T_rows)
    if n > 3:
        raise ValueError("brute force is limited to n <= 3")
    U = rowspace_basis(list(U_basis))
    WT_rows = [xor_selected(T_rows, w) for w in W_rows]
    target = []
    for wt in WT_rows:
        m = 0
        for j, u in enumerate(U):
            if parity(wt & u):
                m |= 1 << j
        target.append(m)
    best = None
    num_maps = 1 << (n * n)
    for code in range(num_maps):
        S_rows = [(code >> (n * i)) & ((1 << n) - 1) for i in range(n)]
        ok = True
        for wi, wrow in enumerate(W_rows):
            for j, u in enumerate(U):
                # W S u evaluated via parity of each S row? S u then W dot.
                Su = mat_vec(S_rows, u)
                if parity(wrow & Su) != ((target[wi] >> j) & 1):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            rS = rank(S_rows)
            if best is None or rS < best:
                best = rS
    return best


def contextual_rank_monotonicity_examples() -> dict:
    """Exact monotonicity checks for CA maps and coordinate subspace pairs."""
    from experiments.observability.linear import LINEAR_RULES, ca_matrix

    checks = []
    for rule in LINEAR_RULES:
        for n in (2, 3):
            T = ca_matrix(rule, n)
            # U1 subset U2: span(e0) subset span(e0,e1)
            U1 = subspace_from_cells([0], n)
            U2 = subspace_from_cells([0, 1], n)
            for W1, W2 in [
                (subspace_from_cells([0], n), subspace_from_cells([0, 1], n)),
                (subspace_from_cells([0], n), subspace_from_cells([1], n)),
            ]:
                if not all(additive_span_contains(W2, w) for w in W1):
                    continue
                r11 = contextual_rank(T, U1, W1)
                r12 = contextual_rank(T, U1, W2)
                r21 = contextual_rank(T, U2, W1)
                r22 = contextual_rank(T, U2, W2)
                checks.append(
                    {
                        "rule": rule,
                        "n": n,
                        "r_U1W1": r11,
                        "r_U1W2": r12,
                        "r_U2W1": r21,
                        "r_U2W2": r22,
                        "monotone": r11 <= r12 <= r22 and r11 <= r21 <= r22,
                    }
                )
    return {
        "checks": checks,
        "all_monotone": all(c["monotone"] for c in checks),
    }

