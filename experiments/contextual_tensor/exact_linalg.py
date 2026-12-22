"""Exact small linear algebra over Q and GF(2) for contextual tensor work.

All rational arithmetic uses :class:`fractions.Fraction`; ranks and
characteristic polynomials are exact.  GF(2) rows are Python ints with bit ``j``
equal to column ``j``.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Iterable, List, Sequence, Tuple


# ---------------------------------------------------------------------------
# Exact ranks and characteristic polynomial over Q
# ---------------------------------------------------------------------------

def rank_fraction(matrix: Sequence[Sequence]) -> int:
    """Exact rank over Q by Fraction Gaussian elimination."""
    if not matrix or not matrix[0]:
        return 0
    a = [[Fraction(v) for v in row] for row in matrix]
    n = len(a)
    m = len(a[0])
    row = 0
    for col in range(m):
        pivot = None
        for i in range(row, n):
            if a[i][col] != 0:
                pivot = i
                break
        if pivot is None:
            continue
        a[row], a[pivot] = a[pivot], a[row]
        inv = a[row][col]
        a[row] = [x / inv for x in a[row]]
        for i in range(n):
            if i != row and a[i][col] != 0:
                factor = a[i][col]
                a[i] = [a[i][j] - factor * a[row][j] for j in range(m)]
        row += 1
        if row == n:
            break
    return row


def rref_fraction(matrix: Sequence[Sequence]) -> Tuple[List[List[Fraction]], List[int]]:
    """Reduced row echelon form over Q; returns (rref, pivot_columns)."""
    a = [[Fraction(v) for v in row] for row in matrix]
    if not a:
        return a, []
    n = len(a)
    m = len(a[0])
    pivots: List[int] = []
    row = 0
    for col in range(m):
        pivot = None
        for i in range(row, n):
            if a[i][col] != 0:
                pivot = i
                break
        if pivot is None:
            continue
        a[row], a[pivot] = a[pivot], a[row]
        inv = a[row][col]
        a[row] = [x / inv for x in a[row]]
        for i in range(n):
            if i != row and a[i][col] != 0:
                factor = a[i][col]
                a[i] = [a[i][j] - factor * a[row][j] for j in range(m)]
        pivots.append(col)
        row += 1
        if row == n:
            break
    return a, pivots


def solve_fraction(matrix: Sequence[Sequence], rhs: Sequence) -> List[Fraction] | None:
    """One particular solution of A x = b over Q (free variables set to 0)."""
    a = [[Fraction(v) for v in row] + [Fraction(b)] for row, b in zip(matrix, rhs)]
    rref, pivots = rref_fraction(a)
    m = len(matrix[0]) if matrix else 0
    # Check consistency of zero rows with nonzero right-hand side.
    for row in rref:
        if all(x == 0 for x in row[:m]) and row[m] != 0:
            return None
    x = [Fraction(0)] * m
    for i, col in enumerate(pivots):
        if col < m:
            x[col] = rref[i][m]
    return x


def norm2_squared(matrix: Sequence[Sequence]) -> int | Fraction:
    """Frobenius norm squared of an integer/rational matrix."""
    total = Fraction(0)
    for row in matrix:
        for v in row:
            total += Fraction(v) * Fraction(v)
    return total if total.denominator != 1 else total.numerator


def gram_matrix(matrix: Sequence[Sequence]) -> List[List[Fraction]]:
    """Row-side Gram matrix M M^T of a matrix, over Q."""
    m = len(matrix)
    n = len(matrix[0]) if m else 0
    return [
        [sum(Fraction(matrix[i][k]) * Fraction(matrix[j][k]) for k in range(n)) for j in range(m)]
        for i in range(m)
    ]


def charpoly_fraction(matrix: Sequence[Sequence]) -> Tuple[Fraction, ...]:
    """Return ``(1, c1, ..., cn)`` for det(lambda I - matrix), via Faddeev-LeVerrier."""
    n = len(matrix)
    if n == 0:
        return (Fraction(1),)
    a = [[Fraction(matrix[i][j]) for j in range(n)] for i in range(n)]

    def matmul(x, y):
        return [
            [sum(x[i][k] * y[k][j] for k in range(n)) for j in range(n)]
            for i in range(n)
        ]

    def trace(x):
        return sum(x[i][i] for i in range(n))

    b_prev = [[Fraction(1 if i == j else 0) for j in range(n)] for i in range(n)]
    coeffs: List[Fraction] = [Fraction(1)]
    for k in range(1, n + 1):
        ab = matmul(a, b_prev)
        ck = -trace(ab) / k
        coeffs.append(ck)
        b_prev = [
            [ab[i][j] + (ck if i == j else 0) for j in range(n)]
            for i in range(n)
        ]
    return tuple(coeffs)


def charpoly_int_gram(matrix: Sequence[Sequence]) -> Tuple[int, ...]:
    """Integer characteristic polynomial of an integer symmetric Gram matrix.

    Returns ``(1, c1, ..., cn)`` with integer coefficients (the Gram matrix is
    symmetric with rational integer entries so the characteristic polynomial
    has integer coefficients by integrality of symmetric integer matrices).
    """
    cp = charpoly_fraction(matrix)
    out: List[int] = []
    for c in cp:
        if c.denominator != 1:
            raise ValueError(f"non-integral charpoly coefficient {c}")
        out.append(int(c))
    return tuple(out)


# ---------------------------------------------------------------------------
# GF(2) helpers
# ---------------------------------------------------------------------------

def rank_gf2_rows(rows: Iterable[int]) -> int:
    """Rank over GF(2) of integer bit-vector rows."""
    basis: dict[int, int] = {}
    rank = 0
    for row in rows:
        x = int(row)
        while x:
            pivot = x.bit_length() - 1
            b = basis.get(pivot)
            if b is None:
                basis[pivot] = x
                rank += 1
                break
            x ^= b
    return rank


def rank_gf2_matrix(matrix: Sequence[Sequence]) -> int:
    rows = []
    for row in matrix:
        mask = 0
        for j, v in enumerate(row):
            if int(v) & 1:
                mask |= 1 << j
        rows.append(mask)
    return rank_gf2_rows(rows)


def apply_rows_gf2(rows: Sequence[int], x: int) -> int:
    """Apply GF(2) matrix given by row bitmasks to input bitmask x."""
    out = 0
    for i, row in enumerate(rows):
        if (row & x).bit_count() & 1:
            out |= 1 << i
    return out


def matrix_rows_from_columns_q(columns: Sequence[Sequence]) -> List[List[Fraction]]:
    """Convert a list of column vectors into a row-major Fraction matrix."""
    if not columns:
        return []
    n = len(columns[0])
    return [[Fraction(columns[j][i]) for j in range(len(columns))] for i in range(n)]


def q_matmul(a: Sequence[Sequence], b: Sequence[Sequence]) -> List[List[Fraction]]:
    if not a or not b:
        return []
    m, k = len(a), len(a[0])
    k2, n = len(b), len(b[0])
    if k != k2:
        raise ValueError("incompatible matrix shapes")
    return [
        [sum(Fraction(a[i][t]) * Fraction(b[t][j]) for t in range(k)) for j in range(n)]
        for i in range(m)
    ]


def q_matvec(a: Sequence[Sequence], x: Sequence) -> List[Fraction]:
    return [sum(Fraction(a[i][j]) * Fraction(x[j]) for j in range(len(x))) for i in range(len(a))]
