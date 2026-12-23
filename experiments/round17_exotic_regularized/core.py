"""Round-17 Wave-5 lane ``exotic_regularized``.

Self-contained exact core for regularisation/limit/optimisation candidates for
universal spectral points, and exact no-go statements for the corresponding
candidate classes.

All arithmetic is exact: Python integers and :class:`fractions.Fraction`.
There is no floating point, randomness, wall clock, or sibling-lane import in
this module, ``sections.py``, ``run_all.py``, ``data/results.json`` or
``manifest.json``.

Conventions
-----------
* A ``k``-tensor is a pair ``(dims, supp)`` where ``dims`` is a tuple of
  positive integers and ``supp`` is a ``dict`` mapping index tuples (length
  ``k``) to nonzero integer amplitudes.
* A bipartition is a canonical mask ``m`` with bit 0 set and
  ``m != (1 << k) - 1`` (both sides nonempty); canonical masks of ``k`` legs
  are listed in increasing order.  ``side(m) = {i : bit i of m is set}``.
* ``flatten(t, m)`` is the matrix with rows indexed by the coordinates on
  ``side(m)`` and columns by the coordinates on the complement.
* ``rho_m(T) = Tr_{m^c} |T><T| / <T,T>``; its nonzero spectrum is the
  spectrum of the Gram matrix ``G = M M^T`` divided by ``tr G = <T,T>``.
* A cut ``m`` is *flat* when every nonzero eigenvalue of ``rho_m`` equals
  ``1/r`` where ``r`` is the flattening rank.  With integer flattening matrix
  ``M``, ``G = M M^T``, ``tr = tr G`` and ``r = rank M`` this is the exact
  integer identity ``r * G^2 == tr * G``.
* Quantum entropies are never evaluated as floating point numbers; every
  entropy comparison is decided by exact integer arithmetic (see
  ``entropy_lt_rational`` and ``weighted_entropy_lt_rational``).
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from math import gcd
from typing import Dict, List, Sequence, Tuple

F = Fraction
Support = Dict[Tuple[int, ...], int]
Tensor = Tuple[Tuple[int, ...], Support]


# ---------------------------------------------------------------------------
# basic exact integer/rational linear algebra
# ---------------------------------------------------------------------------


def rank_int(M: Sequence[Sequence[int]]) -> int:
    """Exact rank over Q of an integer matrix by fraction-free elimination."""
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


def matmul_int(A: Sequence[Sequence[int]], B: Sequence[Sequence[int]]) -> List[List[int]]:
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


def transpose(M: Sequence[Sequence[int]]) -> List[List[int]]:
    if not M:
        return []
    return [[M[i][j] for i in range(len(M))] for j in range(len(M[0]))]


def charpoly_fraction(M: Sequence[Sequence[Fraction]]):
    """Characteristic polynomial of a square matrix over Q (Faddeev-LeVerrier).

    Returns coefficients ``[c_0, c_1, ..., c_n]`` with
    ``det(x I - M) = sum_j c_j x^j``.
    """
    n = len(M)
    A = [[F(x) for x in row] for row in M]
    # c_n = 1; B_0 = 0; for k=1..n: B_k = A B_{k-1} + c_{n-k+1} I, c_{n-k} = -tr(A B_k)/k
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
        # add c_{n-k+1} I
        ck1 = coeffs[n - k + 1]
        Bk = [[AB[i][j] + (ck1 if i == j else F(0)) for j in range(n)] for i in range(n)]
        tr = sum(A[i][j] * Bk[j][i] for i in range(n) for j in range(n))
        coeffs[n - k] = -tr / k
        Bprev = Bk
    return coeffs


def _rational_roots(coeffs: Sequence[Fraction]) -> List[Fraction]:
    """All rational roots (with multiplicity) of a polynomial over Q."""
    # clear denominators
    L = 1
    for c in coeffs:
        L = L * c.denominator // gcd(L, c.denominator)
    ints = [int(c * L) for c in coeffs]
    while ints and ints[0] == 0:
        ints = ints[1:]
    if not ints:
        return []
    roots: List[Fraction] = []
    # x = 0 root
    while ints and ints[0] == 0:
        roots.append(F(0))
        ints = ints[1:]
    if not ints:
        return roots

    def divisors(n: int) -> List[int]:
        n = abs(n)
        out = []
        i = 1
        while i * i <= n:
            if n % i == 0:
                out.append(i)
                if i != n // i:
                    out.append(n // i)
            i += 1
        return sorted(out)

    def poly_eval(p: List[int], x: Fraction) -> Fraction:
        val = F(0)
        for c in reversed(p):
            val = val * x + c
        return val

    def poly_div(p: List[int], x: Fraction) -> List[int]:
        # divide by (t - x) using Fraction arithmetic then clear denominators
        q: List[Fraction] = []
        acc = F(0)
        for c in reversed(p):
            acc = acc * x + c
            q.append(acc)
        q = list(reversed(q))[1:]  # drop remainder
        Lq = 1
        for c in q:
            Lq = Lq * c.denominator // gcd(Lq, c.denominator)
        return [int(c * Lq) for c in q]

    while len(ints) > 1:
        a0 = ints[0]
        an = ints[-1]
        found = None
        for p in divisors(a0):
            for q in divisors(an):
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
    return sorted(roots)


def rational_spectrum(G: Sequence[Sequence[int]], tr: int) -> List[Fraction]:
    """Eigenvalues of the density matrix ``G/tr`` when they are all rational.

    Raises ValueError when the characteristic polynomial has a non-rational
    root; all tensors used in this lane have diagonal reduced density matrices
    or rational spectra, so the failure branch is never used.
    """
    n = len(G)
    M = [[F(G[i][j], tr) for j in range(n)] for i in range(n)]
    roots = _rational_roots(charpoly_fraction(M))
    if len(roots) != n:
        raise ValueError("non-rational eigenvalue encountered")
    return roots


# ---------------------------------------------------------------------------
# tensors
# ---------------------------------------------------------------------------


def canonical_masks(k: int) -> List[int]:
    """Canonical bipartition masks (bit 0 set, not the full mask), increasing."""
    full = (1 << k) - 1
    return [m for m in range(1, full) if m & 1]


def side(mask: int, k: int):
    return tuple(i for i in range(k) if (mask >> i) & 1)


def other_side(mask: int, k: int):
    return tuple(i for i in range(k) if not ((mask >> i) & 1))


def t_add(A: Tensor, B: Tensor) -> Tensor:
    dims = tuple(max(x, y) for x, y in zip(A[0], B[0]))
    supp: Support = {}
    for idx, v in A[1].items():
        supp[idx] = supp.get(idx, 0) + v
    for idx, v in B[1].items():
        supp[idx] = supp.get(idx, 0) + v
    return (dims, {idx: v for idx, v in supp.items() if v != 0})


def t_scale(A: Tensor, c: int) -> Tensor:
    if c == 0:
        return (A[0], {})
    return (A[0], {idx: c * v for idx, v in A[1].items()})


def direct_sum(A: Tensor, B: Tensor) -> Tensor:
    """Block direct sum: V_i -> V_i (+) W_i."""
    k = len(A[0])
    dims = tuple(A[0][i] + B[0][i] for i in range(k))
    offA = []
    offB = []
    for i in range(k):
        dimsA = A[0]
        full = dims
        # coordinates of A block come first, B block second
        offA.append(0)
        offB.append(dimsA[i])
    supp: Support = {}
    for idx, v in A[1].items():
        new = tuple(idx[i] + offA[i] for i in range(k))
        supp[new] = supp.get(new, 0) + v
    for idx, v in B[1].items():
        new = tuple(idx[i] + offB[i] for i in range(k))
        supp[new] = supp.get(new, 0) + v
    return (dims, {idx: v for idx, v in supp.items() if v != 0})


def kron_pairs(A: Tensor, B: Tensor) -> Tensor:
    """Tensor product with grouped legs: leg i has basis e_a (x) e_b."""
    k = len(A[0])
    dims = tuple(A[0][i] * B[0][i] for i in range(k))
    supp: Support = {}
    for ia, va in A[1].items():
        for ib, vb in B[1].items():
            new = tuple(ia[i] * B[0][i] + ib[i] for i in range(k))
            supp[new] = supp.get(new, 0) + va * vb
    return (dims, {idx: v for idx, v in supp.items() if v != 0})


def flatten(t: Tensor, mask: int) -> List[List[int]]:
    """Flattening matrix across the bipartition ``mask``."""
    dims, supp = t
    k = len(dims)
    S = side(mask, k)
    T = other_side(mask, k)
    # precompute mixed-radix maps
    row_index = {}
    for coords in product(*[range(dims[i]) for i in S]):
        # mixed radix
        r = 0
        for c, i in zip(coords, S):
            r = r * dims[i] + c
        row_index[coords] = r
    col_index = {}
    for coords in product(*[range(dims[i]) for i in T]):
        r = 0
        for c, i in zip(coords, T):
            r = r * dims[i] + c
        col_index[coords] = r
    nrows = 1
    for i in S:
        nrows *= dims[i]
    ncols = 1
    for i in T:
        ncols *= dims[i]
    M = [[0] * ncols for _ in range(nrows)]
    for idx, v in supp.items():
        r = row_index[tuple(idx[i] for i in S)]
        c = col_index[tuple(idx[i] for i in T)]
        M[r][c] += v
    return M


def gram(M: Sequence[Sequence[int]]) -> List[List[int]]:
    return matmul_int(M, transpose(M))


def cut_rank(t: Tensor, mask: int) -> int:
    return rank_int(flatten(t, mask))


def cut_profile(t: Tensor) -> List[int]:
    k = len(t[0])
    return [cut_rank(t, m) for m in canonical_masks(k)]


def party_rank(t: Tensor, i: int) -> int:
    """Flattening rank across the singleton bipartition ``{i} | rest``."""
    k = len(t[0])
    full = (1 << k) - 1
    bit = 1 << i
    cm = bit if (bit & 1) else (full ^ bit)
    return cut_rank(t, cm)


def party_ranks(t: Tensor) -> List[int]:
    return [party_rank(t, i) for i in range(len(t[0]))]


def is_flat(t: Tensor, mask: int) -> bool:
    M = flatten(t, mask)
    G = gram(M)
    r = rank_int(M)
    if r == 0:
        return True
    tr = sum(G[i][i] for i in range(len(G)))
    G2 = matmul_int(G, G)
    n = len(G)
    for i in range(n):
        for j in range(n):
            if r * G2[i][j] != tr * G[i][j]:
                return False
    return True


def all_cuts_flat(t: Tensor) -> bool:
    k = len(t[0])
    return all(is_flat(t, m) for m in canonical_masks(k))


def balanced(t: Tensor) -> bool:
    """rho_i(T) = I/d_i for every party i (singleton flattenings flat, rank d_i)."""
    k = len(t[0])
    dims = t[0]
    for i in range(k):
        mask = 1 << i
        # canonical representative
        full = (1 << k) - 1
        cm = mask if (mask & 1) else (full ^ mask)
        if not is_flat(t, cm):
            return False
        if cut_rank(t, cm) != dims[i]:
            return False
    return True


def support_size(t: Tensor) -> int:
    return len(t[1])


def norm_sq(t: Tensor) -> int:
    return sum(v * v for v in t[1].values())


def apply_maps(t: Tensor, maps: Sequence[Sequence[Sequence[int]]]) -> Tensor:
    """Apply linear maps A_i (integer matrices, len(A_i) x dims[i]) on each leg."""
    dims, supp = t
    k = len(dims)
    out_dims = tuple(len(maps[i]) for i in range(k))
    # build output tensor by iterating over output multi-indices
    out: Support = {}
    # incremental contraction: represent current tensor over output index tuple -> dict over remaining? do naive
    for out_idx in product(*[range(out_dims[i]) for i in range(k)]):
        val = 0
        for idx, v in supp.items():
            coef = v
            for i in range(k):
                coef *= maps[i][out_idx[i]][idx[i]]
                if coef == 0:
                    break
            val += coef
        if val:
            out[out_idx] = val
    return (out_dims, out)


def unit_tensor(r: int, k: int) -> Tensor:
    dims = (r,) * k
    supp = {tuple([i] * k): 1 for i in range(r)}
    return (dims, supp)


def tensor_eq(A: Tensor, B: Tensor) -> bool:
    if A[0] != B[0]:
        return False
    for idx in set(A[1]) | set(B[1]):
        if A[1].get(idx, 0) != B[1].get(idx, 0):
            return False
    return True


# ---------------------------------------------------------------------------
# exact entropy comparisons
# ---------------------------------------------------------------------------


def _lcm(a: int, b: int) -> int:
    return a // gcd(a, b) * b


def two_to_entropy_power(probs: Sequence[Fraction]) -> Tuple[Fraction, int]:
    """Return (N, D) with ``2^H(probs) = N^(1/D)``, N and D positive integers.

    With ``probs_i = a_i / D`` (integers ``a_i`` summing to ``D``),
    ``2^H = prod_i (D / a_i) ^ (a_i / D)``, so
    ``(2^H)^D = D^D / prod_i a_i^{a_i}``.
    """
    D = 1
    for p in probs:
        D = _lcm(D, p.denominator)
    a = [int(p * D) for p in probs]
    assert sum(a) == D, (probs, D, a)
    num = D ** D
    den = 1
    for ai in a:
        if ai:
            den *= ai ** ai
    N = F(num, den)
    return N, D


def entropy_lt_rational(probs: Sequence[Fraction], q: Fraction) -> bool:
    """Exact decision of ``H(probs) < q`` (base 2) for rational probs and q."""
    return _cmp_entropy(probs, q) < 0


def entropy_cmp_rational(probs: Sequence[Fraction], q: Fraction) -> int:
    return _cmp_entropy(probs, q)


def _cmp_entropy(probs: Sequence[Fraction], q: Fraction) -> int:
    N, D = two_to_entropy_power(probs)
    # compare 2^H = N^{1/D} with 2^q  <=>  N with 2^{qD}  <=> raise to q.denominator
    qd = q.denominator
    qn = q.numerator
    # N^{qd} vs 2^{qn D}
    left = N ** qd
    right = F(2) ** (qn * D)
    if left < right:
        return -1
    if left > right:
        return 1
    return 0


def weighted_entropy_cmp_rational(
    probs_list: Sequence[Sequence[Fraction]],
    weights: Sequence[Fraction],
    q: Fraction,
) -> int:
    """Exact comparison of H_theta = sum_b w_b H(probs_b) with rational q."""
    assert len(probs_list) == len(weights)
    assert sum(weights) == 1
    parts = []
    M = q.denominator
    for probs, w in zip(probs_list, weights):
        N, D = two_to_entropy_power(probs)
        e = w / D  # exponent of N in 2^{H_theta}
        M = _lcm(M, e.denominator)
        parts.append((N, e))
    # raise everything to M: (2^{H_theta})^M = prod N^{e*M}
    lhs = F(1)
    for N, e in parts:
        lhs *= N ** int(e * M)
    rhs = F(2) ** (q * M)
    if lhs < rhs:
        return -1
    if lhs > rhs:
        return 1
    return 0


def weighted_entropy_lt_rational(
    probs_list: Sequence[Sequence[Fraction]],
    weights: Sequence[Fraction],
    q: Fraction,
) -> bool:
    return weighted_entropy_cmp_rational(probs_list, weights, q) < 0


# ---------------------------------------------------------------------------
# catalogue tensors
# ---------------------------------------------------------------------------


def tx() -> Tensor:
    """T_x = |000> + |011>, profile (1,2,2)."""
    return ((2, 2, 2), {(0, 0, 0): 1, (0, 1, 1): 1})


def ty() -> Tensor:
    """T_y = |000> + |101>, profile (2,1,2)."""
    return ((2, 2, 2), {(0, 0, 0): 1, (1, 0, 1): 1})


def tz() -> Tensor:
    """T_z = |000> + |110>, profile (2,2,1)."""
    return ((2, 2, 2), {(0, 0, 0): 1, (1, 1, 0): 1})


def w_tensor() -> Tensor:
    """W_3 = e1 e1 e2 + e1 e2 e1 + e2 e1 e1 (0-based: (0,0,1),(0,1,0),(1,0,0))."""
    return ((2, 2, 2), {(0, 0, 1): 1, (0, 1, 0): 1, (1, 0, 0): 1})


def profile_322() -> Tensor:
    """Flat-free tensor with flattening ranks (3,2,2) (dims (3,2,2))."""
    dims = (3, 2, 2)
    supp: Support = {}
    for idx in [(0, 0, 0), (1, 1, 1)]:
        supp[idx] = 1
    for a in (0, 1):
        for b in (0, 1):
            supp[(2, a, b)] = 1
    return (dims, supp)


def profile_223() -> Tensor:
    """Flattening ranks (2,2,3) (mirror of profile_322, dims (2,2,3))."""
    t = profile_322()
    return ((2, 2, 3), {(c, b, a): v for (a, b, c), v in t[1].items()})


def profile_233_flat() -> Tensor:
    """All-cuts-flat integer tensor with flattening ranks (2,3,3), dims (2,3,3)."""
    supp: Support = {}
    phi0 = [(0, 0), (1, 1), (2, 2)]
    phi1 = [(0, 1), (1, 2), (2, 0)]
    for a, b in phi0:
        supp[(0, a, b)] = 1
    for a, b in phi1:
        supp[(1, a, b)] = 1
    return ((2, 3, 3), supp)


def profile_332_flat() -> Tensor:
    """All-cuts-flat integer tensor with flattening ranks (3,3,2), dims (3,3,2)."""
    t = profile_233_flat()
    return ((3, 3, 2), {(c, b, a): v for (a, b, c), v in t[1].items()})


def mm_tensor(n1: int, n2: int, n3: int) -> Tensor:
    """Rectangular matrix-multiplication tensor <n1,n2,n3>.

    Legs are indexed by matrix coordinates: leg 1 by (row i, col j) with
    i < n1, j < n2; leg 2 by (j, k) with j < n2, k < n3; leg 3 by (k, i).
    """
    d1 = n1 * n2
    d2 = n2 * n3
    d3 = n1 * n3
    supp: Support = {}
    for i in range(n1):
        for j in range(n2):
            for k in range(n3):
                supp[(i * n2 + j, j * n3 + k, i * n3 + k)] = 1
    return ((d1, d2, d3), supp)


def s_p_integer() -> Tensor:
    """BCFLN S_p up to scaling, p = 1/5 (integer amplitudes).

    S = (e1^4 + e2^4) + 2 (e1 e2 e1 e2 + e2 e1 e2 e1)  (0-based indices).
    """
    dims = (2, 2, 2, 2)
    supp: Support = {
        (0, 0, 0, 0): 1,
        (1, 1, 1, 1): 1,
        (0, 1, 0, 1): 2,
        (1, 0, 1, 0): 2,
    }
    return (dims, supp)


def q8_mul(a: int, b: int) -> int:
    """Multiplication in Q8: 0:+1, 1:-1, 2:+i, 3:-i, 4:+j, 5:-j, 6:+k, 7:-k."""
    ua, ub = a // 2, b // 2
    sa = -1 if (a % 2) else 1
    sb = -1 if (b % 2) else 1
    if ua == 0:
        ru, rs = ub, 1
    elif ub == 0:
        ru, rs = ua, 1
    elif ua == ub:
        ru, rs = 0, -1
    elif (ua, ub) in ((1, 2), (2, 3), (3, 1)):
        ru, rs = {(1, 2): 3, (2, 3): 1, (3, 1): 2}[(ua, ub)], 1
    else:
        ru, rs = {(2, 1): 3, (3, 2): 1, (1, 3): 2}[(ua, ub)], -1
    sign = sa * sb * rs
    return 2 * ru if sign == 1 else 2 * ru + 1


def d4_mul(a: int, b: int) -> int:
    """Multiplication in D4 with elements r^k s^e, index k + 4*e."""
    ka, ea = a % 4, a // 4
    kb, eb = b % 4, b // 4
    k = (ka + (kb if ea == 0 else -kb)) % 4
    e = (ea + eb) % 2
    return k + 4 * e


def is_group_table(mul) -> bool:
    """Check associativity, identity 0, and inverses for a table on 0..7."""
    elems = range(8)
    for a in elems:
        if mul(0, a) != a or mul(a, 0) != a:
            return False
    for a in elems:
        if not any(mul(a, b) == 0 and mul(b, a) == 0 for b in elems):
            return False
    for a in elems:
        for b in elems:
            for c in elems:
                if mul(mul(a, b), c) != mul(a, mul(b, c)):
                    return False
    return True


def group_tensor(name: str) -> Tensor:
    """Four-party group tensor T_G = sum_{a b c d = e} |a,b,c,d> (dims 8^4)."""
    if name == "D4":
        mul = d4_mul
    elif name == "Q8":
        mul = q8_mul
    else:
        raise ValueError(name)
    supp: Support = {}
    for a in range(8):
        for b in range(8):
            for c in range(8):
                abc = mul(mul(a, b), c)
                for d in range(8):
                    if mul(abc, d) == 0:
                        supp[(a, b, c, d)] = 1
                        break
    return ((8, 8, 8, 8), supp)


# ---------------------------------------------------------------------------
# slice rank / partition rank certificates
# ---------------------------------------------------------------------------


def slice_rank_check_two_slices(t: Tensor, terms) -> bool:
    """Verify t == sum of slice terms.

    Each term is a pair ``(leg, vector, rest)`` representing the slice
    ``v (x) rest`` placed on ``leg``; ``vector`` is a dict {index: coeff} over
    the leg basis and ``rest`` is a dict over the remaining legs.
    """
    dims = t[0]
    k = len(dims)
    acc: Support = {}
    for leg, vec, rest in terms:
        for vi, vc in vec.items():
            for ridx, rc in rest.items():
                idx = [0] * k
                idx[leg] = vi
                others = [i for i in range(k) if i != leg]
                for pos, i in enumerate(others):
                    idx[i] = ridx[pos]
                key = tuple(idx)
                acc[key] = acc.get(key, 0) + vc * rc
    acc = {i: v for i, v in acc.items() if v != 0}
    return tensor_eq((dims, acc), t)


def tx_z_product_two_slices():
    """Explicit two-slice certificate for T_x (x) T_z (dims 4^3)."""
    # leg1 basis index = a*2 + b (a from T_x, b from T_z), similarly legs 2,3
    vec_a = {0: 1}  # e_0 (x) e_0 -> index 0
    vec_b = {1: 1}  # e_0 (x) e_1 -> index 1
    rest_a = {
        (0, 0): 1,  # (e0(x)e0) leg2, (e0(x)e0) leg3
        (2, 2): 1,  # (e1(x)e0) leg2, (e1(x)e0) leg3
    }
    rest_b = {
        (1, 0): 1,  # (e0(x)e1) leg2, (e0(x)e0) leg3
        (3, 2): 1,  # (e1(x)e1) leg2, (e1(x)e0) leg3
    }
    return [(0, vec_a, rest_a), (0, vec_b, rest_b)]


def strassen_seven_terms() -> List[Tuple[Dict[int, int], Dict[int, int], Dict[int, int]]]:
    """Strassen's seven rank-one terms for <2,2,2>.

    Returns triples (u, v, w) of sparse coefficient dicts on the (i,j), (j,k)
    and (k,i) bases of the three legs (each leg dim 4: index = 2*row + col).
    """

    def e(i, j):
        return 2 * i + j

    raw = [
        ({e(0, 0): 1, e(1, 1): 1}, {e(0, 0): 1, e(1, 1): 1}, {e(0, 0): 1, e(1, 1): 1}),
        ({e(1, 0): 1, e(1, 1): 1}, {e(0, 0): 1}, {e(0, 1): 1, e(1, 1): -1}),
        ({e(0, 0): 1}, {e(0, 1): 1, e(1, 1): -1}, {e(1, 0): 1, e(1, 1): 1}),
        ({e(1, 1): 1}, {e(1, 0): 1, e(0, 0): -1}, {e(0, 0): 1, e(0, 1): 1}),
        ({e(0, 0): 1, e(0, 1): 1}, {e(1, 1): 1}, {e(1, 0): 1, e(0, 0): -1}),
        ({e(1, 0): 1, e(0, 0): -1}, {e(0, 0): 1, e(0, 1): 1}, {e(1, 1): 1}),
        ({e(0, 1): 1, e(1, 1): -1}, {e(1, 0): 1, e(1, 1): 1}, {e(0, 0): 1}),
    ]
    # ``raw`` uses leg-3 index 2*k + i; the lane convention is 2*i + k.
    def transpose_leg3(w):
        out = {}
        for idx, c in w.items():
            k, i = idx // 2, idx % 2
            out[2 * i + k] = c
        return out

    return [(u, v, transpose_leg3(w)) for u, v, w in raw]


def rank_one_sum_check(dims, terms) -> bool:
    """Verify a tensor equals sum_t u_t (x) v_t (x) w_t (for k=3)."""
    acc: Support = {}
    for u, v, w in terms:
        for i, a in u.items():
            for j, b in v.items():
                for l, c in w.items():
                    acc[(i, j, l)] = acc.get((i, j, l), 0) + a * b * c
    acc = {i: v for i, v in acc.items() if v != 0}
    return tensor_eq((tuple(dims), acc), mm_tensor(2, 2, 2))


def rho_probs_diagonal(t: Tensor, mask: int) -> List[Fraction]:
    """Reduced density matrix spectrum when rho_m is diagonal in the support basis.

    Returns sorted positive probabilities.  Raises ValueError when the
    flattened Gram matrix is not diagonal.
    """
    M = flatten(t, mask)
    G = gram(M)
    n = len(G)
    tr = sum(G[i][i] for i in range(n))
    probs = []
    for i in range(n):
        for j in range(n):
            if i != j and G[i][j] != 0:
                raise ValueError("Gram matrix not diagonal")
        if G[i][i] != 0:
            probs.append(F(G[i][i], tr))
    return sorted(probs, reverse=True)
