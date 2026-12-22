"""Exact univariate-polynomial and dense-matrix algebra over a ``Field``.

All arithmetic is exact: elements of ``fields.RationalField`` (Q) or
``fields.CyclotomicField(m)`` (Q(zeta_m)).  No floating point is used.

Dense polynomials are coefficient lists in ascending order; ``poly_trim``,
``poly_divmod`` and ``poly_gcd`` are exact over any declared field of
characteristic zero.  ``faddeev_leverrier`` computes ``det(lambda I - A)`` over
any commutative Q-algebra given a ``RingOps`` bundle (it only divides by the
integers 1..n); it is used for dense field matrices, and ``dispersion`` reuses
it with a Laurent-polynomial + matrix coefficient ring.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Dict, List, Sequence, Tuple

from . import fields as F

Element = F.Element
Laurent = Dict[int, Element]


# ==========================================================================
# ring-ops bundles (so one Faddeev-LeVerrier serves every coefficient ring)
# ==========================================================================
class FieldRingOps:
    def __init__(self, field: F.Field):
        self.F = field
        self.zero = field.zero()
        self.one = field.one()

    def add(self, a, b):
        return self.F.add(a, b)

    def sub(self, a, b):
        return self.F.sub(a, b)

    def mul(self, a, b):
        return self.F.mul(a, b)

    def scale_fraction(self, a, q: Fraction):
        return self.F.scale(a, q)

    def is_zero(self, a) -> bool:
        return self.F.is_zero(a)


# ==========================================================================
# univariate dense polynomials over F (ascending coefficients)
# ==========================================================================
def poly_trim(Ff: F.Field, a: Sequence[Element]) -> List[Element]:
    out = list(a)
    while out and Ff.is_zero(out[-1]):
        out.pop()
    return out



def poly_sub(Ff: F.Field, a: Sequence[Element], b: Sequence[Element]) -> List[Element]:
    n = max(len(a), len(b))
    out = []
    for i in range(n):
        x = a[i] if i < len(a) else Ff.zero()
        y = b[i] if i < len(b) else Ff.zero()
        out.append(Ff.sub(x, y))
    return poly_trim(Ff, out)


def poly_mul_dense(Ff: F.Field, a: Sequence[Element], b: Sequence[Element]) -> List[Element]:
    if not a or not b:
        return []
    out = [Ff.zero()] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        if Ff.is_zero(ai):
            continue
        for j, bj in enumerate(b):
            if Ff.is_zero(bj):
                continue
            out[i + j] = Ff.add(out[i + j], Ff.mul(ai, bj))
    return poly_trim(Ff, out)


def poly_monic(Ff: F.Field, a: Sequence[Element]) -> List[Element]:
    a = poly_trim(Ff, a)
    if not a:
        return []
    inv = Ff.inv(a[-1])
    return [Ff.mul(c, inv) for c in a]


def poly_divmod(Ff: F.Field, a: Sequence[Element], b: Sequence[Element]):
    a = poly_trim(Ff, a)
    b = poly_trim(Ff, b)
    if not b:
        raise ZeroDivisionError("polynomial division by zero")
    if len(a) < len(b):
        return [], a
    r = list(a)
    q = [Ff.zero()] * (len(a) - len(b) + 1)
    inv_lc = Ff.inv(b[-1])
    while r and len(r) >= len(b):
        shift = len(r) - len(b)
        coeff = Ff.mul(r[-1], inv_lc)
        q[shift] = coeff
        for j, bj in enumerate(b):
            r[shift + j] = Ff.sub(r[shift + j], Ff.mul(coeff, bj))
        r = poly_trim(Ff, r)
    return poly_trim(Ff, q), r


def poly_gcd(Ff: F.Field, a: Sequence[Element], b: Sequence[Element]) -> List[Element]:
    r0 = poly_trim(Ff, a)
    r1 = poly_trim(Ff, b)
    while r1:
        _q, r2 = poly_divmod(Ff, r0, r1)
        r0, r1 = r1, r2
    return poly_monic(Ff, r0)




# ==========================================================================
# matrices over F, and Faddeev-LeVerrier over a commutative ring
# ==========================================================================
def mat_zero(Ff: F.Field, n: int, m: int) -> List[List[Element]]:
    return [[Ff.zero() for _ in range(m)] for _ in range(n)]


def mat_identity(Ff: F.Field, n: int) -> List[List[Element]]:
    return [[Ff.one() if i == j else Ff.zero() for j in range(n)] for i in range(n)]


def mat_add(Ff: F.Field, A, B):
    return [
        [Ff.add(A[i][j], B[i][j]) for j in range(len(A[0]))] for i in range(len(A))
    ]



def mat_mul(Ff: F.Field, A, B):
    n, k, m = len(A), len(B), len(B[0])
    out = mat_zero(Ff, n, m)
    for i in range(n):
        for t in range(k):
            a = A[i][t]
            if Ff.is_zero(a):
                continue
            for j in range(m):
                b = B[t][j]
                if Ff.is_zero(b):
                    continue
                out[i][j] = Ff.add(out[i][j], Ff.mul(a, b))
    return out


def mat_dagger(Ff: F.Field, A):
    return [
        [Ff.conj(A[j][i]) for j in range(len(A))] for i in range(len(A[0]))
    ]


def mat_eq(Ff: F.Field, A, B) -> bool:
    return len(A) == len(B) and all(
        Ff.eq(A[i][j], B[i][j])
        for i in range(len(A))
        for j in range(len(A[0]))
    )


def mat_is_unitary(Ff: F.Field, A) -> bool:
    n = len(A)
    return mat_eq(Ff, mat_mul(Ff, mat_dagger(Ff, A), A), mat_identity(Ff, n))


def mat_rank(Ff: F.Field, A) -> int:
    """Exact rank over the field F."""
    M = [row[:] for row in A]
    n = len(M)
    m = len(M[0]) if n else 0
    rank = 0
    for col in range(m):
        piv = None
        for r in range(rank, n):
            if not Ff.is_zero(M[r][col]):
                piv = r
                break
        if piv is None:
            continue
        M[rank], M[piv] = M[piv], M[rank]
        inv = Ff.inv(M[rank][col])
        M[rank] = [Ff.mul(v, inv) for v in M[rank]]
        for r in range(n):
            if r != rank and not Ff.is_zero(M[r][col]):
                fac = M[r][col]
                M[r] = [Ff.sub(v, Ff.mul(fac, w)) for v, w in zip(M[r], M[rank])]
        rank += 1
        if rank == n:
            break
    return rank


def faddeev_leverrier(ops, A) -> List:
    """Characteristic polynomial det(lambda I - A) = sum_k c_k lambda^k.

    Returns ascending coefficients [c_0, ..., c_n] (with c_n = 1) over the
    coefficient ring described by ``ops`` (only integer divisions are used).
    """
    n = len(A)
    zero, one = ops.zero, ops.one
    B = [[zero for _ in range(n)] for _ in range(n)]
    coeffs = [zero] * (n + 1)
    coeffs[n] = one
    M = [[A[i][j] for j in range(n)] for i in range(n)]  # M_1 = A
    for k in range(1, n + 1):
        # c_{n-k} = -(1/k) tr(A M_k)
        tr = zero
        for i in range(n):
            tr = ops.add(tr, M[i][i])
        c = ops.scale_fraction(tr, Fraction(-1, k))
        coeffs[n - k] = c
        if k == n:
            break
        # M_{k+1} = A (M_k + c I)
        inner = [
            [
                ops.add(M[i][j], c if i == j else zero) for j in range(n)
            ]
            for i in range(n)
        ]
        N = [[zero for _ in range(n)] for _ in range(n)]
        for i in range(n):
            for t in range(n):
                a = A[i][t]
                if ops.is_zero(a):
                    continue
                for j in range(n):
                    b = inner[t][j]
                    if ops.is_zero(b):
                        continue
                    N[i][j] = ops.add(N[i][j], ops.mul(a, b))
        M = N
    return coeffs


def mat_charpoly(Ff: F.Field, A) -> List[Element]:
    return faddeev_leverrier(FieldRingOps(Ff), A)

