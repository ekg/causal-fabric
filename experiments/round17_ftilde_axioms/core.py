"""Round-17 Wave-7 lane ``ftilde_axioms``: exact core.

Self-contained exact core for the multiplicativity/additivity status of the
regularised lower quantum functional ``F~_theta = 2^{R_theta}``,
``R_theta(T) = sup_n (1/n) E_theta(T^{x n})``, for laminar non-singleton
weightings ``theta`` on ``k >= 4`` legs, plus the relation to Strassen's
support functionals, exact finite-power certificates, an abstract toy-semiring
sharpness (no-go) certificate, and an honest open ledger.

All arithmetic is exact: Python ``int``, :class:`fractions.Fraction`, the
cyclotomic fields ``Q(i)`` and ``Q(sqrt(2), i)`` (minimal exact classes
below), and symbolic formulas.  There is no floating point, randomness, wall
clock, third-party numerical library or sibling-lane import anywhere in this
module, ``sections.py``, ``run_all.py``, ``data/results.json`` or
``manifest.json``.

Conventions
-----------
* A ``k``-tensor is ``(dims, supp)`` with ``dims`` a tuple of positive ints
  and ``supp`` mapping index tuples of length ``k`` to nonzero integer
  amplitudes.
* A bipartition of ``[k]`` is a canonical mask ``m`` with bit 0 set and
  ``m != (1 << k) - 1``; ``side(m) = {i : bit i of m is set}``.  The
  singleton-vs-the-rest bipartition of party ``i`` is ``party_mask(k, i)``.
* ``rho_m(T) = Tr_{m^c} |T><T| / <T,T>``; its nonzero spectrum is the rational
  spectrum of the integer Gram matrix ``G = M M^T`` divided by ``tr G``.
* ``H(p) = -sum_i p_i log_2 p_i`` is never evaluated in floating point.  For
  rational ``p_i = a_i/L`` (``sum a_i = L``) the identity
  ``2^{H(p) L} = L^L / prod_i a_i^{a_i}`` decides every rational comparison
  ``H(p) ? q`` by exact integer powers.
* ``theta`` is a probability distribution on bipartitions, represented as a
  tuple of nonnegative :class:`Fraction` weights in canonical-mask order.
  ``M^theta(T) = prod_b R_b(T)^{theta_b}``; ``log``-scale quantities are
  ``E = log_2 F``.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from math import gcd
from typing import Dict, List, Optional, Sequence, Tuple

F = Fraction
Support = Dict[Tuple[int, ...], int]
Tensor = Tuple[Tuple[int, ...], Support]
Matrix = List[List[int]]


# ---------------------------------------------------------------------------
# exact integer / rational linear algebra
# ---------------------------------------------------------------------------


def rank_int(M: Sequence[Sequence[int]]) -> int:
    """Exact rank over Q of an integer matrix (fraction-free elimination)."""
    if not M or not M[0]:
        return 0
    A = [[int(x) for x in row] for row in M]
    m, n = len(A), len(A[0])
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, m):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        for i in range(r + 1, m):
            fac = A[i][c]
            if fac:
                A[i] = [pv * A[i][j] - fac * A[r][j] for j in range(n)]
                g = 0
                for x in A[i]:
                    g = gcd(g, abs(x))
                if g > 1:
                    A[i] = [x // g for x in A[i]]
        r += 1
        if r == m:
            break
    return r


def det_int(M: Sequence[Sequence[int]]) -> int:
    """Exact integer determinant (Bareiss fraction-free elimination)."""
    n = len(M)
    if n == 0:
        return 1
    A = [[int(x) for x in row] for row in M]
    sign = 1
    prev = 1
    for k in range(n - 1):
        if A[k][k] == 0:
            swap = None
            for i in range(k + 1, n):
                if A[i][k] != 0:
                    swap = i
                    break
            if swap is None:
                return 0
            A[k], A[swap] = A[swap], A[k]
            sign = -sign
        piv = A[k][k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * piv - A[i][k] * A[k][j])
                if k > 0:
                    A[i][j] //= prev
        prev = piv
    return sign * A[n - 1][n - 1]


def matmul_int(A: Sequence[Sequence[int]], B: Sequence[Sequence[int]]) -> Matrix:
    m = len(A)
    k = len(B)
    n = len(B[0]) if B else 0
    C = [[0] * n for _ in range(m)]
    for i in range(m):
        Ai = A[i]
        Ci = C[i]
        for t in range(k):
            a = Ai[t]
            if a:
                Bt = B[t]
                for j in range(n):
                    b = Bt[j]
                    if b:
                        Ci[j] += a * b
    return C


def transpose(M: Sequence[Sequence[int]]) -> Matrix:
    if not M:
        return []
    return [[M[i][j] for i in range(len(M))] for j in range(len(M[0]))]


def kron_int(A: Sequence[Sequence[int]], B: Sequence[Sequence[int]]) -> Matrix:
    """Kronecker product of two integer matrices (row index (i,k), col (j,l))."""
    ra, ca = len(A), len(A[0])
    rb, cb = len(B), len(B[0])
    out = [[0] * (ca * cb) for _ in range(ra * rb)]
    for i in range(ra):
        for k in range(rb):
            row = out[i * rb + k]
            for j in range(ca):
                a = A[i][j]
                if a:
                    for l in range(cb):
                        b = B[k][l]
                        if b:
                            row[j * cb + l] = a * b
    return out


def charpoly_fraction(M: Sequence[Sequence[Fraction]]) -> List[Fraction]:
    """Coefficients of ``det(x I - M)`` over Q (Faddeev-LeVerrier)."""
    n = len(M)
    A = [[F(x) for x in row] for row in M]
    coeffs = [F(0)] * (n + 1)
    coeffs[n] = F(1)
    Bprev = [[F(0)] * n for _ in range(n)]
    for k in range(1, n + 1):
        AB = [[F(0)] * n for _ in range(n)]
        for i in range(n):
            for t in range(n):
                a = A[i][t]
                if a:
                    for j in range(n):
                        if Bprev[t][j]:
                            AB[i][j] += a * Bprev[t][j]
        ck1 = coeffs[n - k + 1]
        Bk = [[AB[i][j] + (ck1 if i == j else F(0)) for j in range(n)]
              for i in range(n)]
        tr = sum(A[i][j] * Bk[j][i] for i in range(n) for j in range(n))
        coeffs[n - k] = -tr / k
        Bprev = Bk
    return coeffs


def _divisors(n: int) -> List[int]:
    n = abs(n)
    out: List[int] = []
    i = 1
    while i * i <= n:
        if n % i == 0:
            out.append(i)
            if i != n // i:
                out.append(n // i)
        i += 1
    return sorted(out)


def _rational_roots(coeffs: Sequence[Fraction]) -> List[Fraction]:
    """All rational roots (with multiplicity) of a polynomial over Q."""
    L = 1
    for c in coeffs:
        L = L * c.denominator // gcd(L, c.denominator)
    ints = [int(c * L) for c in coeffs]
    if not ints:
        return []
    roots: List[Fraction] = []
    while ints and ints[0] == 0:
        roots.append(F(0))
        ints = ints[1:]
    if not ints:
        return roots

    def poly_eval(p: List[int], x: Fraction) -> Fraction:
        val = F(0)
        for c in reversed(p):
            val = val * x + c
        return val

    def poly_div(p: List[int], x: Fraction) -> List[int]:
        q: List[Fraction] = []
        acc = F(0)
        for c in reversed(p):
            acc = acc * x + c
            q.append(acc)
        q = list(reversed(q))[1:]
        Lq = 1
        for c in q:
            Lq = Lq * c.denominator // gcd(Lq, c.denominator)
        return [int(c * Lq) for c in q]

    while len(ints) > 1:
        a0, an = ints[0], ints[-1]
        found = None
        for p in _divisors(a0):
            for q in _divisors(an):
                for s in (1, -1):
                    x = F(s * p, q)
                    if poly_eval(ints, x) == 0:
                        found = x
                        break
                if found is not None:
                    break
            if found is not None:
                break
        if found is None:
            break
        roots.append(found)
        ints = poly_div(ints, found)
        while ints and ints[0] == 0:
            roots.append(F(0))
            ints = ints[1:]
    return roots


def rational_eigenvalues(G: Sequence[Sequence[int]]) -> List[Fraction]:
    """All eigenvalues of a symmetric integer matrix when they are rational."""
    n = len(G)
    M = [[F(G[i][j]) for j in range(n)] for i in range(n)]
    coeffs = charpoly_fraction(M)
    roots = _rational_roots(coeffs)
    if len(roots) != n:
        raise ValueError("characteristic polynomial does not split over Q")
    return sorted(roots, reverse=True)


# ---------------------------------------------------------------------------
# tensor primitives
# ---------------------------------------------------------------------------


def canonical_masks(k: int) -> List[int]:
    full = (1 << k) - 1
    return [m for m in range(1, full) if (m & 1) == 1]


def side(mask: int, k: int) -> List[int]:
    return [i for i in range(k) if (mask >> i) & 1]


def other_side(mask: int, k: int) -> List[int]:
    return [i for i in range(k) if not ((mask >> i) & 1)]


def party_mask(k: int, i: int) -> int:
    """Canonical mask representing the bipartition ``{i} | [k] \\ {i}``."""
    full = (1 << k) - 1
    m = 1 << i
    return m if (m & 1) else (full ^ m)


def singleton_masks(k: int) -> List[int]:
    return sorted({party_mask(k, i) for i in range(k)})


def tensor_norm_sq(t: Tensor) -> int:
    return sum(v * v for v in t[1].values())


def flatten(t: Tensor, mask: int) -> Matrix:
    """Integer flattening matrix across bipartition ``mask``."""
    dims, supp = t
    k = len(dims)
    s = side(mask, k)
    o = other_side(mask, k)
    nr = 1
    for i in s:
        nr *= dims[i]
    nc = 1
    for j in o:
        nc *= dims[j]
    M = [[0] * nc for _ in range(nr)]
    for idx, val in supp.items():
        if val == 0:
            continue
        r = 0
        for i in s:
            r = r * dims[i] + idx[i]
        c = 0
        for j in o:
            c = c * dims[j] + idx[j]
        M[r][c] += val
    return M


def gram(M: Sequence[Sequence[int]]) -> Matrix:
    return matmul_int(M, transpose(M))


def cut_rank(t: Tensor, mask: int) -> int:
    return rank_int(flatten(t, mask))


def cut_profile(t: Tensor) -> List[int]:
    return [cut_rank(t, m) for m in canonical_masks(len(t[0]))]


def flatness_identity_residual(t: Tensor, mask: int) -> Tuple[int, int, int]:
    """``(r, lhs, rhs)`` with ``lhs = r G^2`` and ``rhs = tr G`` for ``G = M M^T``."""
    M = flatten(t, mask)
    G = gram(M)
    r = rank_int(M)
    tr = sum(G[i][i] for i in range(len(G)))
    G2 = matmul_int(G, G)
    lhs = [[r * G2[i][j] for j in range(len(G))] for i in range(len(G))]
    rhs = [[tr * G[i][j] for j in range(len(G))] for i in range(len(G))]
    return r, lhs, rhs


def is_flat(t: Tensor, mask: int) -> bool:
    r, lhs, rhs = flatness_identity_residual(t, mask)
    return lhs == rhs


def all_cuts_flat(t: Tensor) -> bool:
    return all(is_flat(t, m) for m in canonical_masks(len(t[0])))


def balanced(t: Tensor) -> bool:
    """``rho_i(T) = I_{d_i}/d_i`` for every party (rank + flatness)."""
    dims = t[0]
    k = len(dims)
    for i in range(k):
        m = party_mask(k, i)
        if cut_rank(t, m) != dims[i]:
            return False
        if not is_flat(t, m):
            return False
    return True


def _pad(t: Tensor, offsets: Sequence[int]) -> Dict[Tuple[int, ...], int]:
    dims, supp = t
    out = {}
    for idx, val in supp.items():
        if val:
            out[tuple(idx[i] + offsets[i] for i in range(len(dims)))] = val
    return out


def direct_sum(A: Tensor, B: Tensor) -> Tensor:
    """Direct sum in block-diagonal local spaces ``V_i (+) W_i``."""
    if len(A[0]) != len(B[0]):
        raise ValueError("leg counts differ")
    dims = tuple(a + b for a, b in zip(A[0], B[0]))
    sa = _pad(A, [0] * len(A[0]))
    sb = _pad(B, list(A[0]))
    supp = dict(sa)
    supp.update(sb)
    return (dims, supp)


def kron_tensor(A: Tensor, B: Tensor) -> Tensor:
    """Kronecker product grouping the ``i``-th legs of ``A`` and ``B``."""
    if len(A[0]) != len(B[0]):
        raise ValueError("leg counts differ")
    dims = tuple(a * b for a, b in zip(A[0], B[0]))
    supp: Support = {}
    for ia, va in A[1].items():
        if not va:
            continue
        for ib, vb in B[1].items():
            if not vb:
                continue
            idx = tuple(ia[i] * B[0][i] + ib[i] for i in range(len(dims)))
            supp[idx] = supp.get(idx, 0) + va * vb
    supp = {k: v for k, v in supp.items() if v}
    return (dims, supp)


def apply_maps(t: Tensor, maps: Sequence[Sequence[Sequence[int]]]) -> Tensor:
    """Apply integer linear maps ``A_i`` to the ``i``-th leg of ``t``."""
    dims, supp = t
    k = len(dims)
    out_dims = tuple(len(maps[i]) for i in range(k))
    new_supp: Support = {}
    for idx, val in supp.items():
        if not val:
            continue
        partial: List[Tuple[Tuple[int, ...], int]] = [((), 1)]
        for leg in range(k):
            A = maps[leg]
            col = idx[leg]
            nxt = []
            for prefix, coeff in partial:
                for r in range(len(A)):
                    a = A[r][col]
                    if a:
                        nxt.append((prefix + (r,), coeff * a))
            partial = nxt
        for out_idx, coeff in partial:
            new_supp[out_idx] = new_supp.get(out_idx, 0) + val * coeff
    new_supp = {kk: vv for kk, vv in new_supp.items() if vv}
    return (out_dims, new_supp)


def unit_tensor(r: int, k: int) -> Tensor:
    return (tuple([r] * k), {tuple([j] * k): 1 for j in range(r)})


def rho_probs(t: Tensor, mask: int) -> List[Fraction]:
    """Nonzero eigenvalues of ``rho_mask(t)``, normalised to sum to 1."""
    M = flatten(t, mask)
    G = gram(M)
    tr = sum(G[i][i] for i in range(len(G)))
    if tr == 0:
        raise ValueError("zero tensor")
    eigs = rational_eigenvalues(G)
    return [F(e, tr) for e in eigs if e != 0]


# ---------------------------------------------------------------------------
# exact entropies and exact rational comparisons
# ---------------------------------------------------------------------------


def _lcm(a: int, b: int) -> int:
    return a // gcd(a, b) * b


def two_to_entropy_power(probs: Sequence[Fraction]) -> Tuple[int, int, int]:
    """For rational probs ``p_i = a_i/L`` (sum 1) return ``(num, den, L)``
    with ``2^{H(p) L} = num / den`` exactly (``H`` in bits, base 2)."""
    L = 1
    for p in probs:
        L = _lcm(L, p.denominator)
    a = [int(p * L) for p in probs]
    if sum(a) != L:
        raise ValueError("probabilities do not sum to 1")
    num = L ** L
    den = 1
    for x in a:
        if x > 0:
            den *= x ** x
    g = gcd(num, den)
    return num // g, den // g, L


def entropy_cmp_rational(probs: Sequence[Fraction], q: Fraction) -> int:
    """Compare ``H(probs)`` (bits) with rational ``q``: -1, 0 or 1."""
    q = F(q)
    if q < 0:
        return 1
    num, den, L = two_to_entropy_power(probs)
    u, v = q.numerator, q.denominator
    lhs = num ** v
    rhs = (den ** v) * (2 ** (u * L))
    if lhs < rhs:
        return -1
    if lhs > rhs:
        return 1
    return 0


def prob_product(probs: Sequence[Fraction]) -> Fraction:
    out = F(1)
    for p in probs:
        out *= p
    return out


def geo_power_compare(ranks: Sequence[int], thetas: Sequence[Fraction],
                      target: Fraction) -> int:
    """Compare ``prod_b ranks[b] ** thetas[b]`` with rational ``target``."""
    target = F(target)
    if target <= 0:
        return 1
    L = 1
    for th in thetas:
        L = _lcm(L, th.denominator)
    left = 1
    for r, th in zip(ranks, thetas):
        e = int(th * L)
        if e:
            left *= int(r) ** e
    lhs = left * (target.denominator ** L)
    rhs = target.numerator ** L
    if lhs < rhs:
        return -1
    if lhs > rhs:
        return 1
    return 0


# ---------------------------------------------------------------------------
# exact cyclotomic field arithmetic: Q(i) and Q(sqrt(2), i)
# ---------------------------------------------------------------------------


class Qi:
    """Exact element ``re + im*i`` of Q(i)."""

    __slots__ = ("re", "im")

    def __init__(self, re=0, im=0):
        self.re = F(re)
        self.im = F(im)

    def __add__(self, o):
        o = o if isinstance(o, Qi) else Qi(o)
        return Qi(self.re + o.re, self.im + o.im)

    def __sub__(self, o):
        o = o if isinstance(o, Qi) else Qi(o)
        return Qi(self.re - o.re, self.im - o.im)

    def __mul__(self, o):
        o = o if isinstance(o, Qi) else Qi(o)
        return Qi(self.re * o.re - self.im * o.im,
                  self.re * o.im + self.im * o.re)

    def conj(self):
        return Qi(self.re, -self.im)

    def __eq__(self, o):
        o = o if isinstance(o, Qi) else Qi(o)
        return self.re == o.re and self.im == o.im

    def __repr__(self):
        return f"Qi({self.re},{self.im})"


class Qsqrt2i:
    """Exact element ``a + b*sqrt(2) + c*i + d*i*sqrt(2)`` of Q(sqrt(2), i)."""

    __slots__ = ("a", "b", "c", "d")

    def __init__(self, a=0, b=0, c=0, d=0):
        self.a = F(a)
        self.b = F(b)
        self.c = F(c)
        self.d = F(d)

    def __add__(self, o):
        o = o if isinstance(o, Qsqrt2i) else Qsqrt2i(o)
        return Qsqrt2i(self.a + o.a, self.b + o.b,
                       self.c + o.c, self.d + o.d)

    def __sub__(self, o):
        o = o if isinstance(o, Qsqrt2i) else Qsqrt2i(o)
        return Qsqrt2i(self.a - o.a, self.b - o.b,
                       self.c - o.c, self.d - o.d)

    def __mul__(self, o):
        o = o if isinstance(o, Qsqrt2i) else Qsqrt2i(o)
        a, b, c, d = self.a, self.b, self.c, self.d
        A, B, C, D = o.a, o.b, o.c, o.d
        r0 = (a * A + 2 * b * B) - (c * C + 2 * d * D)
        r1 = (a * B + b * A) - (c * D + d * C)
        i0 = (a * C + 2 * b * D) + (c * A + 2 * d * B)
        i1 = (a * D + b * C) + (c * B + d * A)
        return Qsqrt2i(r0, r1, i0, i1)

    def conj(self):
        return Qsqrt2i(self.a, self.b, -self.c, -self.d)

    def is_zero(self):
        return self.a == 0 and self.b == 0 and self.c == 0 and self.d == 0

    def __eq__(self, o):
        o = o if isinstance(o, Qsqrt2i) else Qsqrt2i(o)
        return (self.a == o.a and self.b == o.b
                and self.c == o.c and self.d == o.d)

    def __repr__(self):
        return f"Qsqrt2i({self.a},{self.b},{self.c},{self.d})"


def qi_matmul(A, B):
    n, m, p = len(A), len(B), len(B[0])
    C = [[Qi(0) for _ in range(p)] for _ in range(n)]
    for i in range(n):
        for t in range(m):
            a = A[i][t]
            if a.re or a.im:
                for j in range(p):
                    C[i][j] = C[i][j] + a * B[t][j]
    return C


def qsqrt2i_matmul(A, B):
    n, m, p = len(A), len(B), len(B[0])
    C = [[Qsqrt2i(0) for _ in range(p)] for _ in range(n)]
    for i in range(n):
        for t in range(m):
            a = A[i][t]
            if not a.is_zero():
                for j in range(p):
                    C[i][j] = C[i][j] + a * B[t][j]
    return C


def is_unitary_qi(U) -> bool:
    n = len(U)
    Ud = [[U[j][i].conj() for j in range(n)] for i in range(n)]
    P = qi_matmul(Ud, U)
    return all(P[i][j] == Qi(1 if i == j else 0)
               for i in range(n) for j in range(n))


def is_unitary_qsqrt2i(U) -> bool:
    n = len(U)
    Ud = [[U[j][i].conj() for j in range(n)] for i in range(n)]
    P = qsqrt2i_matmul(Ud, U)
    return all(P[i][j] == Qsqrt2i(1 if i == j else 0)
               for i in range(n) for j in range(n))


def hadamard2_qsqrt2i():
    """``(1/sqrt(2)) [[1,1],[1,-1]]`` over ``Q(sqrt(2), i)``."""
    h = F(1, 2)
    return [[Qsqrt2i(0, h), Qsqrt2i(0, h)],
            [Qsqrt2i(0, h), Qsqrt2i(0, -h)]]


def swap2_qi():
    return [[Qi(1), Qi(0), Qi(0), Qi(0)],
            [Qi(0), Qi(0), Qi(1), Qi(0)],
            [Qi(0), Qi(1), Qi(0), Qi(0)],
            [Qi(0), Qi(0), Qi(0), Qi(1)]]


# ---------------------------------------------------------------------------
# exact catalogue tensors (integer amplitudes)
# ---------------------------------------------------------------------------


def unit4(r: int) -> Tensor:
    return unit_tensor(r, 4)


def unit3(r: int) -> Tensor:
    return unit_tensor(r, 3)


def flat_pair_tensor(k: int = 4, d: int = 4) -> Tensor:
    """All-cuts-flat ``k``-tensor with every cut rank ``d`` (embedded OA)."""
    if k != 4:
        raise ValueError("only k=4 declared here")
    supp: Support = {}
    for t in range(d):
        supp[(t, t, t, t)] = 1
    return ((d, d, d, d), supp)


def a1_flat() -> Tensor:
    """Flat 3-tensor ``e_0 (x) sum_j e_j e_j``, party ranks (1,4,4)."""
    return ((2, 4, 4), {(0, j, j): 1 for j in range(4)})


def a2_flat() -> Tensor:
    """Flat 3-tensor ``(sum_j e_j e_j) (x) e_0``, party ranks (4,4,1)."""
    return ((4, 4, 2), {(j, j, 0): 1 for j in range(4)})


def s_p_integer() -> Tensor:
    """Choi-type integer representative of BCFLN ``S_p`` (p = 1/5, rescaled).

    ``S = (e_0^4 + e_1^4) + 2 (e_0 e_1 e_0 e_1 + e_1 e_0 e_1 e_0)``
    = ``sqrt(10) * S_{1/5}``.
    """
    return ((2, 2, 2, 2), {
        (0, 0, 0, 0): 1,
        (1, 1, 1, 1): 1,
        (0, 1, 0, 1): 2,
        (1, 0, 1, 0): 2,
    })


def q_int_tensor() -> Tensor:
    """Integer representative of BCFLN ``Q_gamma`` at ``gamma = 12/13``."""
    return ((2, 2, 2, 2), {
        (0, 0, 0, 0): 4,
        (1, 1, 1, 1): 4,
        (0, 1, 0, 1): 3,
        (1, 0, 1, 0): 3,
        (0, 1, 1, 0): 1,
        (1, 0, 0, 1): 1,
    })


def w4() -> Tensor:
    """Four-party W tensor ``|0100> + |1000> + |0001> + |0010>``."""
    return ((2, 2, 2, 2), {
        (0, 1, 0, 0): 1,
        (1, 0, 0, 0): 1,
        (0, 0, 0, 1): 1,
        (0, 0, 1, 0): 1,
    })


def choi_tensor(M: Sequence[Sequence[int]]) -> Tensor:
    """Choi-type tensor ``T_M = sum_{i,j} M[i][j] |i,j,i,j>`` (k = 4)."""
    d_rows = len(M)
    d_cols = len(M[0])
    supp: Support = {}
    for i in range(d_rows):
        for j in range(d_cols):
            if M[i][j]:
                supp[(i, j, i, j)] = int(M[i][j])
    return ((d_rows, d_cols, d_rows, d_cols), supp)


def b_product_tensor(u_dims: Tuple[int, int], v_dims: Tuple[int, int]) -> Tensor:
    """``T = u_{AB} (x) v_{CD}``: a product tensor across the cut ``AB|CD``.

    ``u = e_0 (x) e_0 + e_1 (x) e_1`` and ``v = e_0 (x) e_0``.  Its ``AB|CD``
    flattening has rank 1, so ``E_{delta_{AB|CD}}(T) = 0`` and
    ``F_{delta_{AB|CD}}(T) = 1``, while its singleton flattenings have rank 2.
    """
    da, db = u_dims
    dc, dd = v_dims
    if da != db or da < 2 or dc < 1 or dd < 1:
        raise ValueError("unsupported dims")
    supp: Support = {}
    for i in range(2):
        supp[(i, i, 0, 0)] = 1
    supp = {k: v for k, v in supp.items()
            if k[0] < da and k[1] < db and k[2] < dc and k[3] < dd}
    return ((da, db, dc, dd), supp)


def entrywise_square(M: Sequence[Sequence[int]]) -> Matrix:
    return [[int(x) * int(x) for x in row] for row in M]


def kron_power_int(A: Matrix, n: int) -> Matrix:
    out = [[1]]
    for _ in range(n):
        out = kron_int(out, A)
    return out


# ---------------------------------------------------------------------------
# weightings theta (probability distributions on bipartitions)
# ---------------------------------------------------------------------------


def theta_uniform(k: int) -> Tuple[Fraction, ...]:
    masks = canonical_masks(k)
    w = F(1, len(masks))
    return tuple(w for _ in masks)


def theta_delta(k: int, mask: int) -> Tuple[Fraction, ...]:
    masks = canonical_masks(k)
    if mask not in masks:
        raise ValueError("not a canonical mask")
    return tuple(F(1) if m == mask else F(0) for m in masks)


def theta_mix(k: int, parts: Sequence[Tuple[int, Fraction]]) -> Tuple[Fraction, ...]:
    """``theta = sum_i parts[i][1] * delta_{parts[i][0]}`` (canonical masks)."""
    masks = canonical_masks(k)
    out = [F(0)] * len(masks)
    for mask, w in parts:
        if mask not in masks:
            raise ValueError("not a canonical mask")
        out[masks.index(mask)] += F(w)
    if sum(out) != 1:
        raise ValueError("weights must sum to 1")
    return tuple(out)


def theta_is_laminar(k: int, theta: Sequence[Fraction]) -> bool:
    """True iff the support of ``theta`` is a laminar (non-crossing) family.

    Two bipartitions ``S|S^c`` and ``T|T^c`` cross when the four intersections
    of a side of each with a side of the other are all nonempty.
    """
    masks = canonical_masks(k)
    supp = [m for m, w in zip(masks, theta) if w > 0]
    for x, y in product(supp, supp):
        if x == y:
            continue
        sx, sy = set(side(x, k)), set(side(y, k))
        pieces = [sx & sy, sx - sy, sy - sx,
                  set(range(k)) - (sx | sy)]
        if all(pieces):
            return False
    return True


def m_theta_compare(profile: Sequence[int], theta: Sequence[Fraction],
                    target: Fraction) -> int:
    """Compare ``M^theta = prod_b R_b^{theta_b}`` with rational ``target``."""
    return geo_power_compare(profile, theta, target)


# ---------------------------------------------------------------------------
# determinant-bound / entropy-slack quantities (BCFLN Lemma 3.9, Prop A.1)
# ---------------------------------------------------------------------------


def det_bound_constant(t: Tensor, mask: int) -> Fraction:
    """``c(T) = |det M|^2 / ||T||^{2d}`` for a 1-uniform tensor (d = #rows)."""
    M = flatten(t, mask)
    d = len(M)
    return F(det_int(M) ** 2, tensor_norm_sq(t) ** d)


def slack(eps_base: Fraction, n: int) -> Fraction:
    """``eps_n = (256 c_1)^{n 4^{n-1}}`` for a diagonal ``4 x 4`` flattening."""
    return eps_base ** (n * 4 ** (n - 1))


def pinsker_delta_lower(n: int, eps_n: Fraction) -> Fraction:
    """Exact rational lower bound on ``Delta_n`` from the determinant bound.

    ``E_theta(T^{x n}) <= log_2 d_n - (1-eps_n)^2/(8 d_n^2)`` with
    ``d_n = 4^n`` (Pinsker plus the elementary product bound, using
    ``ln 2 < 1``), so ``Delta_n(T) >= (1-eps_n)^2/(8*16^n)``.
    """
    return (1 - eps_n) ** 2 / (8 * 16 ** n)


# ---------------------------------------------------------------------------
# abstract toy Strassen semiring: sharpness (no-go) certificate
# ---------------------------------------------------------------------------

# Semiring S = N[s, t]: monomials s^a t^b are Kronecker powers, + is direct
# sum.  Weights:
#     w(s^a t^b) = 2^{a + min(a,b)}          (supermultiplicative, monotone)
#     v(s^a t^b) = 2^{a + b}                 (multiplicative, monotone)
# extended additively to formal sums.  Then w <= v, w is normalised,
# superadditive and supermultiplicative; but the regularisation
#     F_w(x) = sup_n w(x^n)^{1/n}
# is neither multiplicative (F_w(st) = 4 != 2 * 1 = F_w(s) F_w(t)) nor
# additive (F_w(s+t) = 4 > 3 = F_w(s) + F_w(t)).
# A one-generator toy (N[s] only) has F_w multiplicative and additive
# (Fekete), so the abstract axioms decide nothing.


def toy_log_w(a: int, b: int) -> int:
    """``log_2 w(s^a t^b) = a + min(a,b)``."""
    return a + min(a, b)


def toy_w(a: int, b: int) -> int:
    """Exact integer value ``w(s^a t^b) = 2^{a + min(a,b)}``."""
    return 2 ** toy_log_w(a, b)


def toy_v(a: int, b: int) -> int:
    """Exact integer value ``v(s^a t^b) = 2^{a+b}``."""
    return 2 ** (a + b)


def toy_w_of_sum(terms: Sequence[Tuple[int, int, int]]) -> int:
    """``w(sum_i c_i s^{a_i} t^{b_i}) = sum_i c_i w(s^{a_i} t^{b_i})``."""
    return sum(c * toy_w(a, b) for c, a, b in terms)


def toy_power_of_sum_plus(terms: Sequence[Tuple[int, int, int]], n: int) -> int:
    """Exact ``w((sum_i c_i s^{a_i} t^{b_i})^{x n})`` for ``x = s + t``.

    ``(s+t)^{x n} = sum_{k=0}^{n} C(n,k) s^k t^{n-k}`` in the semiring, and
    ``w`` is additive on sums, so the value is
    ``sum_k C(n,k) 2^{k + min(k, n-k)}``.
    """
    total = 0
    for k in range(n + 1):
        total += _binom(n, k) * toy_w(k, n - k)
    return total


def _binom(n: int, k: int) -> int:
    if k < 0 or k > n:
        return 0
    num = 1
    den = 1
    for i in range(k):
        num *= n - i
        den *= i + 1
    return num // den


def toy_one_gen_power(n: int) -> int:
    """One-generator toy: ``w_1(s^n) = 2^{n + floor(n/2)}`` (supermultiplicative)."""
    return 2 ** (n + n // 2)


# ---------------------------------------------------------------------------
# misc
# ---------------------------------------------------------------------------

CND_NOTE = (
    "Exact integer/Fraction arithmetic only; no floats, randomness, clock, "
    "third-party numerical libraries or sibling-lane imports."
)


# ---------------------------------------------------------------------------
# exact Q(sqrt(2), i) tensor action (local-unitary invariance certificates)
# ---------------------------------------------------------------------------


def apply_maps_qsqrt2i(t: Tensor, maps) -> Tuple[Tuple[int, ...], Dict]:
    """Apply exact ``Q(sqrt(2), i)`` matrices to the legs of ``t``."""
    dims, supp = t
    k = len(dims)
    out_dims = tuple(len(maps[i]) for i in range(k))
    new_supp: Dict[Tuple[int, ...], Qsqrt2i] = {}
    for idx, val in supp.items():
        if not val:
            continue
        partial = [((), Qsqrt2i(val))]
        for leg in range(k):
            A = maps[leg]
            col = idx[leg]
            nxt = []
            for prefix, coeff in partial:
                for r in range(len(A)):
                    a = A[r][col]
                    if not a.is_zero():
                        nxt.append((prefix + (r,), coeff * a))
            partial = nxt
        for out_idx, coeff in partial:
            cur = new_supp.get(out_idx, Qsqrt2i(0))
            new_supp[out_idx] = cur + coeff
    new_supp = {kk: vv for kk, vv in new_supp.items() if not vv.is_zero()}
    return (out_dims, new_supp)


def flatten_qsqrt2i(t, mask: int):
    """Flatten an exact ``Q(sqrt(2), i)`` tensor across ``mask``."""
    dims, supp = t
    k = len(dims)
    s = side(mask, k)
    o = other_side(mask, k)
    nr = 1
    for i in s:
        nr *= dims[i]
    nc = 1
    for j in o:
        nc *= dims[j]
    M = [[Qsqrt2i(0) for _ in range(nc)] for _ in range(nr)]
    for idx, val in supp.items():
        r = 0
        for i in s:
            r = r * dims[i] + idx[i]
        c = 0
        for j in o:
            c = c * dims[j] + idx[j]
        M[r][c] = M[r][c] + val
    return M


def gram_qsqrt2i_dagger(M):
    """``M M^dagger`` over ``Q(sqrt(2), i)``."""
    n, m = len(M), len(M[0])
    G = [[Qsqrt2i(0) for _ in range(n)] for _ in range(n)]
    for i in range(n):
        for j in range(n):
            acc = Qsqrt2i(0)
            for r in range(m):
                acc = acc + M[i][r] * M[j][r].conj()
            G[i][j] = acc
    return G


def kron_qsqrt2i(A, B):
    """Kronecker product of two ``Q(sqrt(2), i)`` matrices."""
    ra, ca = len(A), len(A[0])
    rb, cb = len(B), len(B[0])
    out = [[Qsqrt2i(0) for _ in range(ca * cb)] for _ in range(ra * rb)]
    for i in range(ra):
        for k in range(rb):
            for j in range(ca):
                a = A[i][j]
                if a.is_zero():
                    continue
                for l in range(cb):
                    out[i * rb + k][j * cb + l] = a * B[k][l]
    return out


def cut_gram_similarity_holds(t: Tensor, maps, mask: int) -> bool:
    """Exact identity ``G' = A_S G A_S^dagger`` over ``Q(sqrt(2), i)``.

    With ``A_i^dagger A_i = I`` on every leg, the ``mask`` flattening of
    ``(x)_i A_i`` is ``A_S M A_{S^c}^T`` with ``A_{S^c}^T conj(A_{S^c}) = I``,
    so the Gram matrix is ``A_S G A_S^dagger``; ``A_S`` is invertible
    (unitary), hence ``rho_mask`` has exactly the same spectrum.  This is the
    exact local-unitary invariance of ``B(T)`` and of every ``F_theta``.
    """
    t2 = apply_maps_qsqrt2i(t, maps)
    M2 = flatten_qsqrt2i(t2, mask)
    G2 = gram_qsqrt2i_dagger(M2)
    G1 = gram(flatten(t, mask))
    k = len(t[0])
    A_S = [[Qsqrt2i(1)]]
    for i in side(mask, k):
        A_S = kron_qsqrt2i(A_S, maps[i])
    n = len(G1)
    Adag = [[A_S[j][i].conj() for j in range(n)] for i in range(n)]
    G1q = [[Qsqrt2i(G1[i][j]) for j in range(n)] for i in range(n)]
    lhs = qsqrt2i_matmul(qsqrt2i_matmul(A_S, G1q), Adag)
    return all(lhs[i][j] == G2[i][j] for i in range(n) for j in range(n))
