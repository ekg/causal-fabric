"""Packed GF(2) linear algebra.

Conventions
-----------
Vectors in GF(2)^n are Python integers; bit i (value 1 << i) is coordinate i.
Matrices are lists of row integers: row i is e_i^T M, so for a row vector c
(interpreted as a bit mask of basis rows) the product c M is the XOR of rows
selected by c.  Product of a matrix and a column vector x is the vector whose
i-th entry is the parity of row_i & x.

Everything here is exact integer/GF(2) arithmetic; no floating point is used.
"""

from __future__ import annotations


def parity(x: int) -> int:
    return x.bit_count() & 1


def xor_selected(rows: list[int], mask: int) -> int:
    """XOR rows[i] for each set bit i of mask (row vector times matrix)."""
    out = 0
    while mask:
        lsb = mask & -mask
        i = lsb.bit_length() - 1
        out ^= rows[i]
        mask ^= lsb
    return out


def mat_vec(rows: list[int], x: int) -> int:
    """Matrix (listed by rows) times column vector x over GF(2)."""
    out = 0
    for i, row in enumerate(rows):
        if parity(row & x):
            out |= 1 << i
    return out


def mat_mul(a_rows: list[int], b_rows: list[int]) -> list[int]:
    """Product A*B where a_rows and b_rows are row lists."""
    return [xor_selected(b_rows, r) for r in a_rows]


def transpose_rows(rows: list[int]) -> list[int]:
    """Transpose of a square matrix given by row bitmasks (n = number of rows)."""
    n = len(rows)
    out = [0] * n
    for i, row in enumerate(rows):
        v = row
        while v:
            lsb = v & -v
            j = lsb.bit_length() - 1
            out[j] |= 1 << i
            v ^= lsb
    return out


def mat_pow(a_rows: list[int], exponent: int) -> list[int]:
    n = len(a_rows)
    result = [1 << i for i in range(n)]
    base = list(a_rows)
    e = exponent
    while e:
        if e & 1:
            result = mat_mul(result, base)
        base = mat_mul(base, base)
        e >>= 1
    return result


def rref(rows: list[int]) -> tuple[list[int], list[int]]:
    """Reduced row echelon basis of the span of rows.

    Returns (basis_rows, pivot_columns).  Pivot columns are strictly
    increasing; each basis row has a 1 in its pivot column and 0 in every
    other pivot column.
    """
    basis: list[int] = []
    pivots: list[int] = []
    for row in rows:
        v = row
        for b, p in zip(basis, pivots):
            if (v >> p) & 1:
                v ^= b
        if v:
            p = (v & -v).bit_length() - 1
            # Eliminate the new pivot from existing rows to get RREF.
            for i, b in enumerate(basis):
                if (b >> p) & 1:
                    basis[i] = b ^ v
            basis.append(v)
            pivots.append(p)
    order = sorted(range(len(pivots)), key=lambda i: pivots[i])
    return [basis[i] for i in order], [pivots[i] for i in order]


def rowspace_basis(rows: list[int]) -> list[int]:
    return rref(rows)[0]


def rank(rows: list[int]) -> int:
    return len(rowspace_basis(rows))


def dim_sum(*subspaces: list[int]) -> int:
    """Dimension of the sum of subspaces given as spanning lists."""
    all_rows: list[int] = []
    for s in subspaces:
        all_rows.extend(s)
    return rank(all_rows)


def in_span(v: int, basis: list[int]) -> bool:
    return rank(list(basis) + [v]) == len(rowspace_basis(list(basis)))


def nullspace(rows: list[int], n: int) -> list[int]:
    """Basis of {x in GF(2)^n : row . x = 0 for all rows}, as bit vectors x."""
    basis, pivots = rref(rows)
    pivot_set = set(pivots)
    free = [j for j in range(n) if j not in pivot_set]
    # Back-substitute: for each free variable set to 1, solve pivot variables.
    out: list[int] = []
    for f in free:
        x = 1 << f
        for b, p in zip(reversed(basis), reversed(pivots)):
            # b has pivot p and coordinates > p possibly; RREF has no other
            # pivot columns but may have free columns above p.
            val = parity(b & x)
            if val:
                x |= 1 << p
        out.append(x)
    return out


def subspace_projection_dim(subspace_basis: list[int], coordinates: list[int]) -> int:
    """Dimension of the projection of a subspace onto the given coordinates."""
    projected = []
    mask = 0
    for c in coordinates:
        mask |= 1 << c
    for v in subspace_basis:
        projected.append(v & mask)
    return rank(projected)


def span_of(*subspaces: list[int]) -> list[int]:
    rows: list[int] = []
    for s in subspaces:
        rows.extend(s)
    return rowspace_basis(rows)
