"""Small exact linear-algebra helpers for the transducer lane.

Conventions:
- Binary matrices are lists of lists of integers.
- GF(2) rows are Python ints, bit j of the int is column j.
- ``rational_rank`` uses exact integer Gaussian elimination with content
  reduction.  It is not a floating-point or numerical-SVD rank.
"""

from __future__ import annotations

from fractions import Fraction
from math import gcd
from typing import Iterable, List, Sequence


def gf2_rank_rows(rows: Iterable[int]) -> int:
    """Rank over GF(2) of integer bit-vector rows.

    The bit at position j is column j of the row.
    """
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


def matrix_to_gf2_rows(matrix: Sequence[Sequence[int]]) -> List[int]:
    rows: List[int] = []
    for row in matrix:
        mask = 0
        for j, v in enumerate(row):
            if v & 1:
                mask |= 1 << j
        rows.append(mask)
    return rows


def gf2_rank(matrix: Sequence[Sequence[int]]) -> int:
    return gf2_rank_rows(matrix_to_gf2_rows(matrix))


def _drop_zero_and_duplicate_rows(A: List[List[int]]) -> List[List[int]]:
    seen = set()
    out: List[List[int]] = []
    for row in A:
        if not any(row):
            continue
        t = tuple(row)
        if t not in seen:
            seen.add(t)
            out.append(row)
    return out


def _drop_zero_and_duplicate_cols(A: List[List[int]]) -> List[List[int]]:
    if not A:
        return A
    n = len(A[0])
    keep: List[int] = []
    seen = set()
    for j in range(n):
        col = tuple(row[j] for row in A)
        if not any(col):
            continue
        if col not in seen:
            seen.add(col)
            keep.append(j)
    if len(keep) == n:
        return A
    return [[row[j] for j in keep] for row in A]


def _clean_and_orient(matrix: Sequence[Sequence[int]]) -> List[List[int]]:
    A = [list(map(int, row)) for row in matrix]
    if not A:
        return []
    n = len(A[0])
    if any(len(row) != n for row in A):
        raise ValueError("ragged matrix")
    # Dropping zero/duplicate rows and columns preserves rank and avoids
    # carrying huge sparse indicator matrices into elimination.
    A = _drop_zero_and_duplicate_rows(A)
    if not A:
        return []
    A = _drop_zero_and_duplicate_cols(A)
    if not A or not A[0]:
        return []
    A = _drop_zero_and_duplicate_rows(A)
    if not A:
        return []
    # Keep the shorter dimension as the row count.
    if len(A) > len(A[0]):
        A = [list(col) for col in zip(*A)]
    return A


def rank_mod_prime(matrix: Sequence[Sequence[int]], p: int) -> int:
    """Gaussian elimination rank over F_p for a small integer matrix."""
    if p < 2:
        raise ValueError("p must be prime >= 2")
    A = _clean_and_orient(matrix)
    if not A:
        return 0
    m, n = len(A), len(A[0])
    A = [[v % p for v in row] for row in A]
    row = 0
    for col in range(n):
        piv = None
        for i in range(row, m):
            if A[i][col] % p:
                piv = i
                break
        if piv is None:
            continue
        if piv != row:
            A[row], A[piv] = A[piv], A[row]
        inv = pow(A[row][col] % p, -1, p)
        prow = A[row]
        for j in range(col, n):
            prow[j] = (prow[j] * inv) % p
        for i in range(row + 1, m):
            factor = A[i][col] % p
            if factor:
                ri = A[i]
                for j in range(col, n):
                    ri[j] = (ri[j] - factor * prow[j]) % p
        row += 1
        if row == m:
            break
    return row


def _content_reduce(ints: List[int], start: int) -> None:
    g = 0
    for j in range(start, len(ints)):
        v = ints[j]
        if v:
            g = gcd(g, abs(v))
            if g == 1:
                return
    if g > 1:
        for j in range(start, len(ints)):
            ints[j] //= g


def rational_rank(matrix: Sequence[Sequence[int]]) -> int:
    """Exact rank over Q by integer row elimination.

    At each elimination step a pivot row is selected, both rows are scaled by
    integers to clear the pivot coefficient, and each modified row is divided
    by its integer content.  All operations are exact over Q; no division by a
    non-divisible integer and no floating point is used.
    """
    A = _clean_and_orient(matrix)
    if not A:
        return 0
    m, n = len(A), len(A[0])
    row = 0
    for col in range(n):
        piv = None
        for i in range(row, m):
            if A[i][col] != 0:
                piv = i
                break
        if piv is None:
            continue
        if piv != row:
            A[row], A[piv] = A[piv], A[row]
        prow = A[row]
        _content_reduce(prow, col)
        pivot = prow[col]
        for i in range(row + 1, m):
            factor = A[i][col]
            if factor == 0:
                continue
            ri = A[i]
            g0 = gcd(abs(pivot), abs(factor))
            a = pivot // g0
            b = factor // g0
            for j in range(col, n):
                ri[j] = a * ri[j] - b * prow[j]
            _content_reduce(ri, col + 1)
            ri[col] = 0
        row += 1
        if row == m:
            break
    return row


def fraction_rank(matrix: Sequence[Sequence[int]]) -> int:
    """Reference exact rank over Q via Fraction Gaussian elimination (slow)."""
    A = [[Fraction(v) for v in row] for row in matrix]
    A = [row for row in A if any(v != 0 for v in row)]
    if not A:
        return 0
    m, n = len(A), len(A[0])
    row = 0
    for col in range(n):
        piv = None
        for i in range(row, m):
            if A[i][col] != 0:
                piv = i
                break
        if piv is None:
            continue
        if piv != row:
            A[row], A[piv] = A[piv], A[row]
        pivot = A[row][col]
        prow = A[row]
        for j in range(col, n):
            prow[j] /= pivot
        for i in range(row + 1, m):
            factor = A[i][col]
            if factor:
                ri = A[i]
                for j in range(col, n):
                    ri[j] -= factor * prow[j]
        row += 1
        if row == m:
            break
    return row


# Small fixed primes for modular cross-checks.  A prime-mod rank is a lower
# bound on the rational rank unless equality with an upper bound is known.
DEFAULT_PRIMES = (2, 3, 5, 7, 1000003)


def rank_report(matrix: Sequence[Sequence[int]]) -> dict:
    """Return exact rational rank plus modular/GF(2) cross-checks."""
    q_rank = rational_rank(matrix)
    return {
        "rational_rank": q_rank,
        "rank_mod_1000003": rank_mod_prime(matrix, 1000003),
        "gf2_rank": gf2_rank(matrix),
        "fraction_rank_check": fraction_rank(matrix),
    }
