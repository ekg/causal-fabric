"""Exact rational linear algebra helpers for small tensor certificates.

All matrices are lists of rows of ints/Fractions; results are exact over Q.
No numerical SVD or tolerance is used here.
"""

from fractions import Fraction
from typing import List, Sequence


def to_fraction_matrix(rows: Sequence[Sequence]) -> List[List[Fraction]]:
    return [[Fraction(x) for x in row] for row in rows]


def rank_q(rows: Sequence[Sequence]) -> int:
    """Exact rank over Q by Gauss-Jordan elimination."""
    M = to_fraction_matrix(rows)
    if not M:
        return 0
    n_rows = len(M)
    n_cols = len(M[0])
    r = 0
    for c in range(n_cols):
        pivot = None
        for i in range(r, n_rows):
            if M[i][c] != 0:
                pivot = i
                break
        if pivot is None:
            continue
        M[r], M[pivot] = M[pivot], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(n_rows):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        r += 1
        if r == n_rows:
            break
    return r


def det_q(rows: Sequence[Sequence]) -> Fraction:
    """Exact determinant over Q (small square matrices)."""
    M = to_fraction_matrix(rows)
    n = len(M)
    if n == 0:
        return Fraction(1)
    if any(len(row) != n for row in M):
        raise ValueError("determinant requires a square matrix")
    det = Fraction(1)
    for c in range(n):
        pivot = None
        for i in range(c, n):
            if M[i][c] != 0:
                pivot = i
                break
        if pivot is None:
            return Fraction(0)
        if pivot != c:
            M[c], M[pivot] = M[pivot], M[c]
            det = -det
        pv = M[c][c]
        det *= pv
        for i in range(c + 1, n):
            if M[i][c] != 0:
                f = M[i][c] / pv
                M[i] = [a - f * b for a, b in zip(M[i], M[c])]
    return det
