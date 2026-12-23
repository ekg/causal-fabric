"""Round-17 Wave-6 lane ``spectral_status``.

Self-contained exact core for the regularised-lower quantum functional
``F~_theta`` (spectral-point status: axioms, multiplicativity, additivity),
exact finite-power flat-``b``-marginal obstructions, exact determinant-bound
certificates, and exact no-go statements for declared spectral-point
candidate classes.

All arithmetic is exact: Python integers, :class:`fractions.Fraction`, the
cyclotomic fields ``Q(i)`` and ``Q(sqrt(2), i)`` (minimal exact classes
below), and symbolic formulas.  There is no floating point, randomness, wall
clock, third-party numerical libraries, or sibling-lane import in this module, ``sections.py``,
``run_all.py``, ``data/results.json`` or ``manifest.json``.

Conventions
-----------
* A ``k``-tensor is a pair ``(dims, supp)`` where ``dims`` is a tuple of
  positive integers and ``supp`` maps index tuples (length ``k``) to nonzero
  integer amplitudes.
* A bipartition is a canonical mask ``m`` with bit 0 set and
  ``m != (1 << k) - 1``; ``side(m) = {i : bit i of m is set}``.  The
  singleton-vs-the-rest bipartition of party ``i`` is represented by
  ``party_mask(k, i)``.
* ``flatten(t, m)`` is the integer matrix with rows indexed by the coordinates
  on ``side(m)`` and columns by the complement.
* ``rho_m(T) = Tr_{m^c} |T><T| / <T,T>``; its nonzero spectrum is the
  rational spectrum of the integer Gram matrix ``G = M M^T`` divided by
  ``tr G = <T,T>``.
* A cut ``m`` is *flat* when every nonzero eigenvalue of ``rho_m`` equals
  ``1/r`` with ``r = rank M``; with integer ``M``, ``G = M M^T``, ``tr = tr G``
  and ``r = rank M`` this is the exact integer identity ``r G^2 == tr G``.
* ``H(p) = -sum_i p_i log_2 p_i`` is never evaluated in floating point.  For a
  rational probability vector ``p_i = a_i / L`` (``sum a_i = L``) the identity
  ``2^{H(p) L} = L^L / prod_i a_i^{a_i}`` decides every rational comparison
  ``H(p) ? q`` by exact integer powers.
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


def identity_int(n: int) -> Matrix:
    return [[1 if i == j else 0 for j in range(n)] for i in range(n)]


def charpoly_fraction(M: Sequence[Sequence[Fraction]]) -> List[Fraction]:
    """Characteristic polynomial of a square matrix over Q (Faddeev-LeVerrier).

    Returns coefficients ``[c_0, c_1, ..., c_n]`` with
    ``det(x I - M) = sum_j c_j x^j``.
    """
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
    # x = 0 roots (count them with multiplicity)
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
    """All eigenvalues of a symmetric integer matrix when they are rational.

    Returns the eigenvalues with multiplicity, sorted in decreasing order.
    Raises ``ValueError`` if the characteristic polynomial does not split
    over Q (never happens for the declared catalogue matrices, which are
    verified diagonal or block-diagonal with rational eigenvalues).
    """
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


def tensor_norm_sq(t: Tensor) -> int:
    return sum(v * v for v in t[1].values())


def support_size(t: Tensor) -> int:
    return sum(1 for v in t[1].values() if v != 0)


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


def party_rank(t: Tensor, i: int) -> int:
    return cut_rank(t, party_mask(len(t[0]), i))


def party_ranks(t: Tensor) -> List[int]:
    return [party_rank(t, i) for i in range(len(t[0]))]


def cut_profile(t: Tensor) -> List[int]:
    return [cut_rank(t, m) for m in canonical_masks(len(t[0]))]


def flatness_identity_residual(t: Tensor, mask: int) -> Tuple[int, int, int]:
    """Return ``(r, lhs, rhs)`` with ``lhs = r * G^2`` and ``rhs = tr * G``.

    ``mask`` is flat iff ``lhs == rhs`` entrywise.
    """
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
    """``rho_i(T) = I_{d_i} / d_i`` for every party (rank + flatness)."""
    dims = t[0]
    k = len(dims)
    for i in range(k):
        m = party_mask(k, i)
        if cut_rank(t, m) != dims[i]:
            return False
        if not is_flat(t, m):
            return False
    return True


def is_balanced_1uniform(t: Tensor) -> bool:
    """Rank-one reduced states of all parties (no normalization assumption)."""
    return balanced(t)


def tensor_eq(A: Tensor, B: Tensor) -> bool:
    if A[0] != B[0]:
        return False
    keys = set(A[1]) | set(B[1])
    return all(A[1].get(x, 0) == B[1].get(x, 0) for x in keys)


def _pad(t: Tensor, offsets: Sequence[int]) -> Dict[Tuple[int, ...], int]:
    dims, supp = t
    out = {}
    for idx, val in supp.items():
        if val:
            out[tuple(idx[i] + offsets[i] for i in range(len(dims)))] = val
    return out


def direct_sum(A: Tensor, B: Tensor) -> Tensor:
    """Direct sum in block-diagonal local spaces ``V_i (+) W_i``."""
    dims = tuple(a + b for a, b in zip(A[0], B[0]))
    sa = _pad(A, [0] * len(A[0]))
    sb = _pad(B, list(A[0]))
    supp = dict(sa)
    supp.update(sb)
    return (dims, supp)


def kron_tensor(A: Tensor, B: Tensor) -> Tensor:
    """Kronecker product grouping the ``i``-th legs of ``A`` and ``B``."""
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
        # round-robin expansion over output indices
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
    """Nonzero eigenvalues of ``rho_mask(t)`` normalized to sum to 1."""
    M = flatten(t, mask)
    G = gram(M)
    tr = sum(G[i][i] for i in range(len(G)))
    if tr == 0:
        raise ValueError("zero tensor")
    eigs = rational_eigenvalues(G)
    return [F(e, tr) for e in eigs if e != 0]


# ---------------------------------------------------------------------------
# exact entropies and exact geometric-mean comparisons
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
    # H < u/v  <=>  num^v < den^v * 2^{u L}
    lhs = num ** v
    rhs = (den ** v) * (2 ** (u * L))
    if lhs < rhs:
        return -1
    if lhs > rhs:
        return 1
    return 0


def entropy_rational_bracket(probs: Sequence[Fraction],
                             lo: Fraction, hi: Fraction) -> bool:
    return entropy_cmp_rational(probs, lo) > 0 and \
        entropy_cmp_rational(probs, hi) < 0


def geo_power_compare(ranks: Sequence[int], thetas: Sequence[Fraction],
                      target: Fraction) -> int:
    """Compare ``prod_b ranks[b] ** thetas[b]`` with rational ``target``.

    Returns -1, 0 or 1.  ``thetas`` must be nonnegative rationals.
    """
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
    # left = value^L ; compare left vs target^L
    rhs = (target.numerator ** L)
    lhs = left * (target.denominator ** L)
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

    def norm(self):
        return self.re * self.re + self.im * self.im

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
        # (a + b r + c i + d i r)(A + B r + C i + D i r), r^2 = 2, i^2 = -1
        a, b, c, d = self.a, self.b, self.c, self.d
        A, B, C, D = o.a, o.b, o.c, o.d
        # real part (no i): (a+b r)(A+B r) - (c+d r)(C+D r)
        r0 = (a * A + 2 * b * B) - (c * C + 2 * d * D)
        r1 = (a * B + b * A) - (c * D + d * C)
        # i part: (a+b r)(C+D r) + (c+d r)(A+B r)
        i0 = (a * C + 2 * b * D) + (c * A + 2 * d * B)
        i1 = (a * D + b * C) + (c * B + d * A)
        return Qsqrt2i(r0, r1, i0, i1)

    def conj(self):
        """Complex conjugation (fixes sqrt(2), negates i)."""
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
    """Check ``U^dagger U = I`` exactly over Q(i)."""
    n = len(U)
    Ud = [[U[j][i].conj() for j in range(n)] for i in range(n)]
    P = qi_matmul(Ud, U)
    return all(P[i][j] == Qi(1 if i == j else 0) for i in range(n) for j in range(n))


def is_unitary_qsqrt2i(U) -> bool:
    """Check ``U^dagger U = I`` exactly over Q(sqrt(2), i)."""
    n = len(U)
    Ud = [[U[j][i].conj() for j in range(n)] for i in range(n)]
    P = qsqrt2i_matmul(Ud, U)
    return all(P[i][j] == Qsqrt2i(1 if i == j else 0)
               for i in range(n) for j in range(n))


# ---------------------------------------------------------------------------
# catalogue tensors (exact integer amplitudes)
# ---------------------------------------------------------------------------


def tx() -> Tensor:
    """T_x = |000> + |011>, canonical profile (1,2,2)."""
    return ((2, 2, 2), {(0, 0, 0): 1, (0, 1, 1): 1})


def ty() -> Tensor:
    """T_y = |000> + |101>, canonical profile (2,1,2)."""
    return ((2, 2, 2), {(0, 0, 0): 1, (1, 0, 1): 1})


def tz() -> Tensor:
    """T_z = |000> + |110>, canonical profile (2,2,1)."""
    return ((2, 2, 2), {(0, 0, 0): 1, (1, 1, 0): 1})


def w3() -> Tensor:
    """W_3 = e_0 e_0 e_1 + e_0 e_1 e_0 + e_1 e_0 e_0."""
    return ((2, 2, 2), {(0, 0, 1): 1, (0, 1, 0): 1, (1, 0, 0): 1})


def profile_322() -> Tensor:
    """Tensor with flattening ranks (3,2,2), dims (3,2,2) (non-flat)."""
    dims = (3, 2, 2)
    supp: Support = {}
    for idx in [(0, 0, 0), (1, 1, 1)]:
        supp[idx] = 1
    for a in (0, 1):
        for b in (0, 1):
            supp[(2, a, b)] = 1
    return (dims, supp)


def profile_223() -> Tensor:
    t = profile_322()
    return ((2, 2, 3), {(c, b, a): v for (a, b, c), v in t[1].items()})


def profile_233_flat() -> Tensor:
    supp: Support = {}
    phi0 = [(0, 0), (1, 1), (2, 2)]
    phi1 = [(0, 1), (1, 2), (2, 0)]
    for a, b in phi0:
        supp[(0, a, b)] = 1
    for a, b in phi1:
        supp[(1, a, b)] = 1
    return ((2, 3, 3), supp)


def profile_332_flat() -> Tensor:
    t = profile_233_flat()
    return ((3, 3, 2), {(c, b, a): v for (a, b, c), v in t[1].items()})


def mm_tensor(n1: int, n2: int, n3: int) -> Tensor:
    """Rectangular matrix-multiplication tensor ``<n1,n2,n3>``.

    Legs indexed by matrix coordinates: leg 1 by ``(i,j)`` (i<n1, j<n2),
    leg 2 by ``(j,k)`` (j<n2, k<n3), leg 3 by ``(i,k)``.
    """
    d1, d2, d3 = n1 * n2, n2 * n3, n1 * n3
    supp: Support = {}
    for i in range(n1):
        for j in range(n2):
            for k in range(n3):
                supp[(i * n2 + j, j * n3 + k, i * n3 + k)] = 1
    return ((d1, d2, d3), supp)


def a1_flat() -> Tensor:
    """Flat tensor ``e_0^(1) (x) sum_j e_j e_j``, party ranks (1,4,4)."""
    dims = (2, 4, 4)
    supp: Support = {(0, j, j): 1 for j in range(4)}
    return (dims, supp)


def a2_flat() -> Tensor:
    """Flat tensor ``(sum_j e_j e_j) (x) e_0^(3)``, party ranks (4,4,1)."""
    dims = (4, 4, 2)
    supp: Support = {(j, j, 0): 1 for j in range(4)}
    return (dims, supp)


def a1_a2_direct_sum() -> Tensor:
    """Direct sum ``a1 (+) a2`` in dims (6,8,6), party ranks (5,8,5)."""
    return direct_sum(a1_flat(), a2_flat())


def s_p_integer() -> Tensor:
    """Choi-type integer representative of BCFLN ``S_p`` (p=1/5, rescaled).

    ``S = (e_0^4 + e_1^4) + 2 (e_0 e_1 e_0 e_1 + e_1 e_0 e_1 e_0)``;
    equals ``sqrt(10) * S_{1/5}``.
    """
    return ((2, 2, 2, 2), {
        (0, 0, 0, 0): 1,
        (1, 1, 1, 1): 1,
        (0, 1, 0, 1): 2,
        (1, 0, 1, 0): 2,
    })


def choi_tensor(M: Sequence[Sequence[int]]) -> Tensor:
    """Choi-type tensor ``T_M = sum_{i,j} M[i][j] |i,j,i,j>`` (k=4)."""
    d_rows = len(M)
    d_cols = len(M[0])
    supp: Support = {}
    for i in range(d_rows):
        for j in range(d_cols):
            if M[i][j]:
                supp[(i, j, i, j)] = int(M[i][j])
    return ((d_rows, d_cols, d_rows, d_cols), supp)


def q_int_tensor() -> Tensor:
    """Integer representative of the BCFLN ``Q_gamma`` tensor at ``gamma=12/13``.

    Scaled by ``2*sqrt(13)``; entries in the AB|CD basis give singular values
    proportional to ``(1/13, 4/13, 4/13, 4/13)`` (spectrum in 1-uniform form).
    """
    return ((2, 2, 2, 2), {
        (0, 0, 0, 0): 4,
        (1, 1, 1, 1): 4,
        (0, 1, 0, 1): 3,
        (1, 0, 1, 0): 3,
        (0, 1, 1, 0): 1,
        (1, 0, 0, 1): 1,
    })


def w4() -> Tensor:
    """Four-party W tensor ``W_4 = |0100>+|1000>+|0001>+|0010>``."""
    return ((2, 2, 2, 2), {
        (0, 1, 0, 0): 1,
        (1, 0, 0, 0): 1,
        (0, 0, 0, 1): 1,
        (0, 0, 1, 0): 1,
    })


def unit3(r: int) -> Tensor:
    return unit_tensor(r, 3)


def unit4(r: int) -> Tensor:
    return unit_tensor(r, 4)


# ---------------------------------------------------------------------------
# exact rank-1 diagonal-factorisation obstruction (Choi family)
# ---------------------------------------------------------------------------


def entrywise_square(M: Sequence[Sequence[int]]) -> Matrix:
    return [[int(x) * int(x) for x in row] for row in M]


def kron_power_int(A: Matrix, n: int) -> Matrix:
    out = [[1]]
    for _ in range(n):
        out = kron_int(out, A)
    return out


def choi_diagonal_factorisation_rank(M: Sequence[Sequence[int]], n: int) -> int:
    """Exact rank of ``(M^{circ 2})^{otimes n}`` (the diagonal obstruction matrix).

    For ``T_M^{otimes n}`` flatness of an orbit-closure ``AB|CD`` marginal
    forces this matrix to have rank 1 (see notes Theorem 4).  Its exact rank
    is ``rank(M^{circ 2}) ** n``.
    """
    W = entrywise_square(M)
    return rank_int(kron_power_int(W, n))


CND_NOTE = (
    "Exact integer/Fraction arithmetic only; no floats, randomness, clock, "
    "third-party numerical libraries or sibling-lane imports."
)
