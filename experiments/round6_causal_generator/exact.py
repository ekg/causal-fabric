"""Exact rational linear algebra and entropy utilities for Round 6 lane 9.

All decisions use `fractions.Fraction`; no floating point appears in rank,
stationary-distribution, factorization, rank-bound, or entropy-inequality
decisions.  `entropy_bits_rounded` is display-only.
"""

from __future__ import annotations

from fractions import Fraction
from math import lcm, log2
from typing import Iterable, Sequence

Frac = Fraction


def as_fraction(x: object) -> Fraction:
    if isinstance(x, Fraction):
        return x
    if isinstance(x, bool):
        raise TypeError("booleans are not probabilities")
    if isinstance(x, int):
        return Fraction(x)
    if isinstance(x, str):
        return Fraction(x)
    raise TypeError(f"cannot convert {type(x)!r} to an exact Fraction")


def validate_distribution(dist: Sequence[Fraction], name: str = "distribution") -> None:
    if not dist:
        raise ValueError(f"{name}: empty distribution")
    for x in dist:
        if not isinstance(x, Fraction):
            raise TypeError(f"{name}: entries must be Fraction, got {type(x)!r}")
        if x < 0:
            raise ValueError(f"{name}: negative probability {x}")
    if sum(dist) != 1:
        raise ValueError(f"{name}: probabilities sum to {sum(dist)}, expected 1")


def validate_stochastic_matrix(
    P: Sequence[Sequence[Fraction]], name: str = "stochastic matrix"
) -> int:
    if not P:
        raise ValueError(f"{name}: empty matrix")
    n = len(P)
    for row in P:
        if len(row) != n:
            raise ValueError(f"{name}: not square")
        if any(not isinstance(x, Fraction) or x < 0 for x in row):
            raise ValueError(f"{name}: invalid entry")
        if sum(row) != 1:
            raise ValueError(f"{name}: row sum {sum(row)} != 1")
    return n


def ceil_log2(n: int) -> int:
    if n < 1:
        raise ValueError("ceil_log2 expects a positive count")
    return 0 if n == 1 else (n - 1).bit_length()


# ---------------------------------------------------------------------------
# Exact matrices / vectors
# ---------------------------------------------------------------------------

def matrix_multiply(
    A: Sequence[Sequence[Fraction]], B: Sequence[Sequence[Fraction]]
) -> list[list[Fraction]]:
    rows = len(A)
    inner = len(B)
    cols = len(B[0]) if B else 0
    return [
        [sum(A[i][k] * B[k][j] for k in range(inner)) for j in range(cols)]
        for i in range(rows)
    ]


def row_vector_matrix(
    v: Sequence[Fraction], M: Sequence[Sequence[Fraction]]
) -> list[Fraction]:
    cols = len(M[0]) if M else 0
    return [sum(v[i] * M[i][j] for i in range(len(v))) for j in range(cols)]


def matrix_vector(
    M: Sequence[Sequence[Fraction]], v: Sequence[Fraction]
) -> list[Fraction]:
    return [sum(row[j] * v[j] for j in range(len(v))) for row in M]


def transpose(M: Sequence[Sequence[Fraction]]) -> list[list[Fraction]]:
    return [list(col) for col in zip(*M)]


def rank(M: Sequence[Sequence[Fraction]]) -> int:
    """Exact rank over Q by Gauss-Jordan elimination."""
    if not M:
        return 0
    ncols = len(M[0])
    rows = [[Fraction(x) for x in row] for row in M]
    if any(len(row) != ncols for row in rows):
        raise ValueError("ragged matrix")
    m = len(rows)
    r = 0
    for c in range(ncols):
        pivot = next((i for i in range(r, m) if rows[i][c] != 0), None)
        if pivot is None:
            continue
        rows[r], rows[pivot] = rows[pivot], rows[r]
        pv = rows[r][c]
        rows[r] = [x / pv for x in rows[r]]
        for i in range(m):
            if i != r and rows[i][c] != 0:
                factor = rows[i][c]
                rows[i] = [rows[i][j] - factor * rows[r][j] for j in range(ncols)]
        r += 1
        if r == m:
            break
    return r


def nonzero_minor_2x2(
    M: Sequence[Sequence[Fraction]],
) -> tuple[int, int, int, int, Fraction] | None:
    """Return (r0, r1, c0, c1, det) for the first nonzero 2x2 minor."""
    m = len(M)
    if m < 2 or len(M[0]) < 2:
        return None
    for r0 in range(m):
        for r1 in range(r0 + 1, m):
            for c0 in range(len(M[0])):
                for c1 in range(c0 + 1, len(M[0])):
                    det = M[r0][c0] * M[r1][c1] - M[r0][c1] * M[r1][c0]
                    if det != 0:
                        return r0, r1, c0, c1, det
    return None


def solve_linear_system(
    A: Sequence[Sequence[Fraction]], b: Sequence[Fraction]
) -> list[Fraction] | None:
    """Solve A x = b over Q.  None if inconsistent; ValueError if not unique."""
    m = len(A)
    if m == 0:
        return []
    n = len(A[0])
    aug = [[Fraction(x) for x in A[i]] + [Fraction(b[i])] for i in range(m)]
    row = 0
    pivots: list[int] = []
    for col in range(n):
        pivot = next((r for r in range(row, m) if aug[r][col] != 0), None)
        if pivot is None:
            continue
        aug[row], aug[pivot] = aug[pivot], aug[row]
        pv = aug[row][col]
        aug[row] = [x / pv for x in aug[row]]
        for r in range(m):
            if r != row and aug[r][col] != 0:
                factor = aug[r][col]
                aug[r] = [aug[r][k] - factor * aug[row][k] for k in range(n + 1)]
        pivots.append(col)
        row += 1
        if row == m:
            break
    for r in range(row, m):
        if all(aug[r][c] == 0 for c in range(n)) and aug[r][n] != 0:
            return None
    if len(pivots) < n:
        raise ValueError("linear system has infinitely many solutions")
    x = [Fraction(0)] * n
    for r, col in enumerate(pivots):
        x[col] = aug[r][n]
    return x


def stationary_distribution(P: Sequence[Sequence[Fraction]]) -> list[Fraction]:
    """Unique stationary distribution of a finite Markov kernel."""
    n = validate_stochastic_matrix(P)
    A: list[list[Fraction]] = []
    for i in range(n):
        A.append([P[j][i] - (Fraction(1) if i == j else Fraction(0)) for j in range(n)])
    A.append([Fraction(1)] * n)
    b = [Fraction(0)] * n + [Fraction(1)]
    try:
        pi = solve_linear_system(A, b)
    except ValueError as exc:
        raise ValueError(
            "stationary distribution is not unique (multiple closed classes)"
        ) from exc
    if pi is None:
        raise ValueError("stationary distribution system is inconsistent")
    validate_distribution(pi, "stationary_distribution")
    for j in range(n):
        lhs = sum(pi[i] * P[i][j] for i in range(n))
        if lhs != pi[j]:
            raise ValueError("computed vector is not stationary")
    return pi


class VectorBasis:
    """Exact row-echelon basis of a rational vector subspace."""

    def __init__(self, dimension: int):
        self.dimension = dimension
        self.basis: list[list[Fraction]] = []

    def reduce(self, v: Iterable[Fraction]) -> list[Fraction]:
        w = [Fraction(x) for x in v]
        if len(w) != self.dimension:
            raise ValueError("vector has wrong dimension")
        for b in self.basis:
            piv = next((i for i, x in enumerate(b) if x != 0), None)
            if piv is None:
                continue
            if w[piv] != 0:
                factor = w[piv] / b[piv]
                w = [w[i] - factor * b[i] for i in range(self.dimension)]
        return w

    def add(self, v: Iterable[Fraction]) -> bool:
        w = self.reduce(v)
        if all(x == 0 for x in w):
            return False
        piv = next(i for i, x in enumerate(w) if x != 0)
        w = [x / w[piv] for x in w]
        self.basis.append(w)
        return True

    def __len__(self) -> int:
        return len(self.basis)


# ---------------------------------------------------------------------------
# Exact entropy comparison
# ---------------------------------------------------------------------------

def _two_pow_D_H(dist: Sequence[Fraction], D: int) -> Fraction:
    product = Fraction(1)
    for x in dist:
        if x == 0:
            continue
        a = x * D
        if a.denominator != 1:
            raise ValueError("common denominator does not divide entry")
        ai = a.numerator
        product *= Fraction(D, ai) ** ai
    return product


def entropy_cmp(p: Sequence[Fraction], q: Sequence[Fraction]) -> int:
    """Exact comparison of Shannon entropies in bits: -1/0/+1."""
    validate_distribution(p, "p")
    validate_distribution(q, "q")
    D = 1
    for x in list(p) + list(q):
        D = lcm(D, x.denominator)
    vp = _two_pow_D_H(p, D)
    vq = _two_pow_D_H(q, D)
    return (vp > vq) - (vp < vq)


def entropy_bits_rounded(dist: Sequence[Fraction]) -> float:
    """Display-only rounded entropy in bits (not a certificate)."""
    validate_distribution(dist, "dist")
    return -sum(float(x) * log2(float(x)) for x in dist if x > 0)
