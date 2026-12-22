"""Exact rational linear-algebra and entropy utilities for lane 6.

No floating point is used for any decision: stationary distributions, span
bases, lumpability tests, word probabilities and entropy comparisons are exact
`Fraction`/integer computations.  `entropy_bits_rounded` returns a display-only
float.

Exact entropy comparison
------------------------
For a rational probability vector p with common denominator D (p_i = a_i / D),
`2^(D * H(p)) = prod_i (1/p_i)^(D p_i) = prod_i (D/a_i)^(a_i)` is an exact
rational number.  Comparing `2^(D H(p))` with `2^(D H(q))` for the same D is
therefore an exact comparison of `H(p)` and `H(q)` in bits, with no
transcendental arithmetic.
"""

from __future__ import annotations

from fractions import Fraction
from math import lcm, log2
from typing import Iterable, Sequence

Frac = Fraction


def as_fraction(x: object) -> Fraction:
    """Convert an int/Fraction/str to an exact Fraction."""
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
    """Validate a nonnegative exact probability vector summing to 1."""
    if not dist:
        raise ValueError(f"{name}: empty distribution")
    for x in dist:
        if not isinstance(x, Fraction):
            raise TypeError(f"{name}: entries must be Fraction, got {type(x)!r}")
        if x < 0:
            raise ValueError(f"{name}: negative probability {x}")
    if sum(dist) != 1:
        raise ValueError(f"{name}: probabilities sum to {sum(dist)}, expected 1")


def ceil_log2(n: int) -> int:
    """Smallest b >= 0 with 2**b >= n (n >= 1)."""
    if n < 1:
        raise ValueError("ceil_log2 expects a positive count")
    return 0 if n == 1 else (n - 1).bit_length()


# ---------------------------------------------------------------------------
# Exact rational matrices / vectors
# ---------------------------------------------------------------------------

def matrix_vector(M: Sequence[Sequence[Fraction]], v: Sequence[Fraction]) -> list[Fraction]:
    """Matrix (m x n) times column vector (n)."""
    return [sum(M[i][j] * v[j] for j in range(len(v))) for i in range(len(M))]


def row_vector_matrix(v: Sequence[Fraction], M: Sequence[Sequence[Fraction]]) -> list[Fraction]:
    """Row vector (m) times matrix (m x n)."""
    n = len(M[0]) if M else 0
    return [sum(v[i] * M[i][j] for i in range(len(v))) for j in range(n)]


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


def solve_linear_system(
    A: Sequence[Sequence[Fraction]], b: Sequence[Fraction]
) -> list[Fraction] | None:
    """Solve A x = b over Q by exact Gauss-Jordan elimination.

    Returns None if no solution exists; raises ValueError if the solution is not
    unique (rank-deficient system).
    """
    m = len(A)
    if m == 0:
        return []
    n = len(A[0])
    aug = [list(A[i]) + [b[i]] for i in range(m)]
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


class VectorBasis:
    """Exact row-echelon basis of a rational vector subspace.

    Vectors are reduced against existing basis vectors in insertion order.
    """

    def __init__(self, dimension: int):
        self.dimension = dimension
        self.basis: list[list[Fraction]] = []

    def reduce(self, v: Iterable[Fraction]) -> list[Fraction]:
        w = list(v)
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
        """Add v to the span; return True iff it increased the rank."""
        w = self.reduce(v)
        if all(x == 0 for x in w):
            return False
        piv = next(i for i, x in enumerate(w) if x != 0)
        w = [x / w[piv] for x in w]
        self.basis.append(w)
        return True

    def contains(self, v: Iterable[Fraction]) -> bool:
        w = self.reduce(v)
        return all(x == 0 for x in w)

    def __len__(self) -> int:
        return len(self.basis)

    def __iter__(self):
        return iter(self.basis)


# ---------------------------------------------------------------------------
# Exact stationary distribution
# ---------------------------------------------------------------------------

def stationary_distribution(P: Sequence[Sequence[Fraction]]) -> list[Fraction]:
    """Exact stationary distribution of an irreducible finite Markov chain.

    Solves pi P = pi and sum(pi) = 1.  Raises ValueError if the stationary
    distribution is not unique (more than one closed communicating class),
    which prevents silently choosing an arbitrary one.
    """
    n = len(P)
    if n == 0:
        raise ValueError("empty transition matrix")
    # Use all n stationarity equations plus the normalization.  One stationarity
    # equation is always redundant (columns of P^T - I sum to zero), so the
    # overdetermined system is consistent and full rank iff there is a unique
    # stationary distribution (one closed communicating class).
    A: list[list[Fraction]] = []
    for i in range(n):
        A.append([P[j][i] - (Fraction(1) if i == j else Fraction(0)) for j in range(n)])
    A.append([Fraction(1)] * n)
    b = [Fraction(0)] * n + [Fraction(1)]
    try:
        pi = solve_linear_system(A, b)
    except ValueError as exc:
        raise ValueError("stationary distribution is not unique (multiple recurrent classes)") from exc
    if pi is None:
        raise ValueError("stationary distribution system is inconsistent")
    validate_distribution(pi, "stationary_distribution")
    for j in range(n):
        lhs = sum(pi[i] * P[i][j] for i in range(n))
        if lhs != pi[j]:
            raise ValueError("computed vector is not stationary")
    return pi


# ---------------------------------------------------------------------------
# Exact entropy comparison
# ---------------------------------------------------------------------------

def _two_pow_D_H(dist: Sequence[Fraction], D: int) -> Fraction:
    """Exact rational 2^(D * H(dist)) for p_i = a_i / D."""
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
    """Exact comparison of Shannon entropies in bits.

    Returns -1 if H(p) < H(q), 0 if equal, +1 if H(p) > H(q).
    """
    validate_distribution(p, "p")
    validate_distribution(q, "q")
    D = 1
    for x in list(p) + list(q):
        D = lcm(D, x.denominator)
    vp = _two_pow_D_H(p, D)
    vq = _two_pow_D_H(q, D)
    return (vp > vq) - (vp < vq)


def entropy_bits_rounded(dist: Sequence[Fraction]) -> float:
    """Display-only rounded entropy in bits (floating point; not a certificate)."""
    validate_distribution(dist, "dist")
    return -sum(float(x) * log2(float(x)) for x in dist if x > 0)


# ---------------------------------------------------------------------------
# Exact comparison of rational-weighted entropy sums (conditional entropies)
# ---------------------------------------------------------------------------

def entropy_sum_cmp(
    terms_p: Sequence[tuple[Fraction, Sequence[Fraction]]],
    terms_q: Sequence[tuple[Fraction, Sequence[Fraction]]],
) -> int:
    """Exact comparison of sums sum_k w_k H(dist_k) in bits.

    Weights and distributions are rational.  Let D clear all denominators of
    products w_k * p_{k,i}; then

        2^(D * sum_k w_k H(dist_k)) = prod_{k,i} (1/p_{k,i})^(D w_k p_{k,i})

    is an exact rational, so the comparison is exact.
    """
    all_terms = list(terms_p) + list(terms_q)
    D = 1
    for w, dist in all_terms:
        w = as_fraction(w)
        if w < 0:
            raise ValueError("negative entropy weight")
        validate_distribution(dist, "entropy_sum_term")
        for p in dist:
            if p > 0 and w > 0:
                D = lcm(D, (w * p).denominator)

    def value(terms):
        prod = Fraction(1)
        for w, dist in terms:
            w = as_fraction(w)
            if w == 0:
                continue
            for p in dist:
                if p == 0:
                    continue
                exp = w * p * D
                if exp.denominator != 1:
                    raise ValueError("common denominator did not clear weighted exponent")
                prod *= (Fraction(1) / p) ** exp.numerator
        return prod

    vp = value(terms_p)
    vq = value(terms_q)
    return (vp > vq) - (vp < vq)


def entropy_sum_bits_rounded(
    terms: Sequence[tuple[Fraction, Sequence[Fraction]]],
) -> float:
    """Display-only rounded value of sum_k w_k H(dist_k) in bits."""
    total = 0.0
    for w, dist in terms:
        total += float(w) * entropy_bits_rounded(dist)
    return total
