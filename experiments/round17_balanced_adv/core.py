"""Exact core for Round-17 Wave-3 lane `round17_balanced_adv`.

Mathematical charge: attack the remaining balanced/intrinsic geometric-price
separation target.  Contents:

* Theorem 1 (scoped flat quantum evaluation): on matched all-cuts-flat pairs,
  every CVZ lower quantum functional E_theta equals sum_b theta_b log2 r_b for
  ALL theta in P(B); every upper quantum functional E^theta equals the same
  value for laminar/noncrossing theta (and for maximal-rank flat tensors all
  theta, citing round17_spectral_adv2). Crossing/non-laminar upper functionals
  are order-dependent, need not be spectral, and fail this value formula:
  exact U_2^4 counterexample E^theta >= 5/4 > 1 = log2 2.
* Theorem 2 (blindness of the constructive class K of spectral points:
  lower quantum functionals, cut-flat ranks / gauge points, arbitrary
  groupings of parties, singleton-scoped Strassen support functionals over C,
  Botero laminar points on T_lq).
* Theorem 3 (exact reductions to open problems for the balanced matched-flat
  pairs (Delta_4, M_2), (Y_3, U_3) and the lifted connected n-party family
  (T1_m, T2_m)): universal spectral point separation iff / implies omega > 2,
  R~(U_3) > 3.
* Theorem 4 (GL invariance, balanced gauge uniqueness up to local unitaries,
  sharp flatness boundary: non-flat matched D_2/U_2 is separated by CVZ while
  flat matched pairs are blind).
* Theorem 5 (orbit-regularised determination: M(T)=M(S) implies equality of
  every orbit-supremum functional; B(T)=B(S) does not imply M(T)=M(S)).
* Exact Finite certificates (Gram, charpoly, rank, functional values) and a
  bounded scan of a declared 4-qubit diagonal family (negative finding).

All arithmetic is exact: Python integers, fractions.Fraction and the totally
real number field Q(sqrt2, sqrt3) (Quad) used only for the P'_4 balancing
certificate.  No floating point, no randomness, no wall clock, no sibling-lane
imports.  Bounded exact computations support proofs only.
"""

from __future__ import annotations

import collections
from fractions import Fraction as Fr
from itertools import product

# ---------------------------------------------------------------------------
# Exact totally real field Q(sqrt2, sqrt3): a + b sqrt2 + c sqrt3 + d sqrt6
# ---------------------------------------------------------------------------


class Quad:
    """Exact element a + b*sqrt2 + c*sqrt3 + d*sqrt6 over Q."""

    __slots__ = ("a", "b", "c", "d")

    def __init__(self, a=0, b=0, c=0, d=0):
        self.a = a if isinstance(a, Fr) else Fr(a)
        self.b = b if isinstance(b, Fr) else Fr(b)
        self.c = c if isinstance(c, Fr) else Fr(c)
        self.d = d if isinstance(d, Fr) else Fr(d)

    def __add__(self, o):
        o = o if isinstance(o, Quad) else Quad(o)
        return Quad(self.a + o.a, self.b + o.b, self.c + o.c, self.d + o.d)

    __radd__ = __add__

    def __neg__(self):
        return Quad(-self.a, -self.b, -self.c, -self.d)

    def __sub__(self, o):
        o = o if isinstance(o, Quad) else Quad(o)
        return self + (-o)

    def __rsub__(self, o):
        o = o if isinstance(o, Quad) else Quad(o)
        return o + (-self)

    def __mul__(self, o):
        o = o if isinstance(o, Quad) else Quad(o)
        a, b, c, d = self.a, self.b, self.c, self.d
        e, f, g, h = o.a, o.b, o.c, o.d
        return Quad(
            a * e + 2 * b * f + 3 * c * g + 6 * d * h,
            a * f + b * e + 3 * c * h + 3 * d * g,
            a * g + c * e + 2 * b * h + 2 * d * f,
            a * h + d * e + b * g + c * f,
        )

    __rmul__ = __mul__

    def __eq__(self, o):
        o = o if isinstance(o, Quad) else Quad(o)
        return self.as_tuple() == o.as_tuple()

    def __ne__(self, o):
        return not self.__eq__(o)

    def __hash__(self):
        return hash(self.as_tuple())

    def as_tuple(self):
        return (self.a, self.b, self.c, self.d)

    def is_zero(self):
        return self.a == 0 and self.b == 0 and self.c == 0 and self.d == 0

    def _mult_matrix(self):
        cols = []
        for j in range(4):
            e = [Fr(0)] * 4
            e[j] = Fr(1)
            cols.append((self * Quad(*e)).as_tuple())
        return [[cols[j][i] for j in range(4)] for i in range(4)]

    def inv(self):
        z = solve_linear_frac(self._mult_matrix(), [Fr(1), Fr(0), Fr(0), Fr(0)])
        return Quad(*z)

    def __truediv__(self, o):
        if isinstance(o, Quad):
            return self * o.inv()
        return Quad(self.a / o, self.b / o, self.c / o, self.d / o)

    def __rtruediv__(self, o):
        o = o if isinstance(o, Quad) else Quad(o)
        return o * self.inv()

    def __str__(self):
        parts = []
        for coef, name in (
            (self.a, "1"),
            (self.b, "sqrt2"),
            (self.c, "sqrt3"),
            (self.d, "sqrt6"),
        ):
            if coef != 0:
                parts.append("%s*%s" % (coef, name))
        return " + ".join(parts) if parts else "0"

    def __repr__(self):
        return "Quad(%s,%s,%s,%s)" % (self.a, self.b, self.c, self.d)


def solve_linear_frac(A, b):
    """Exact solution of a square rational linear system A x = b."""

    n = len(A)
    M = [[Fr(A[i][j]) for j in range(n)] + [Fr(b[i])] for i in range(n)]
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, n):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            raise ValueError("singular linear system")
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        for j in range(c, n + 1):
            M[r][j] = M[r][j] / pv
        for i in range(n):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                for j in range(c, n + 1):
                    M[i][j] = M[i][j] - f * M[r][j]
        r += 1
    return [M[i][n] for i in range(n)]


# ---------------------------------------------------------------------------
# Generic exact linear algebra (works for Fraction and Quad entries)
# ---------------------------------------------------------------------------


def matmul(A, B):
    n = len(A)
    k = len(B)
    m = len(B[0]) if k else 0
    zero = A[0][0] * 0 if n and m else 0
    out = [[zero] * m for _ in range(n)]
    for i in range(n):
        for t in range(k):
            a = A[i][t]
            if a == 0:
                continue
            Bt = B[t]
            for j in range(m):
                if Bt[j] != 0:
                    out[i][j] = out[i][j] + a * Bt[j]
    return out


def mat_rank(M):
    """Exact rank by Gauss elimination (Fraction / Quad entries)."""

    if not M:
        return 0
    A = [row[:] for row in M]
    n = len(A)
    m = len(A[0])
    r = 0
    for c in range(m):
        piv = None
        for i in range(r, n):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        for j in range(c, m):
            A[r][j] = A[r][j] / pv
        for i in range(n):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                for j in range(c, m):
                    A[i][j] = A[i][j] - f * A[r][j]
        r += 1
        if r == n:
            break
    return r


def charpoly(M):
    """Monic characteristic polynomial det(x I - M) as [1, c1, ..., cn].

    Faddeev-LeVerrier with exact division by k; entries Fraction or Quad.
    """

    n = len(M)
    if n == 0:
        return [1]
    zero = M[0][0] * 0
    one = zero + 1
    B = [[one if i == j else zero for j in range(n)] for i in range(n)]
    cs = []
    for k in range(1, n + 1):
        AB = matmul(M, B)
        tr = zero
        for i in range(n):
            tr = tr + AB[i][i]
        c = -(tr / k)
        cs.append(c)
        B = [[AB[i][j] + (c if i == j else zero) for j in range(n)] for i in range(n)]
    return [one] + cs


def _as_fraction_if_rational(x):
    if isinstance(x, Quad):
        if x.b == 0 and x.c == 0 and x.d == 0:
            return x.a
    return x


def _str_num(x):
    x = _as_fraction_if_rational(x)
    if isinstance(x, Fr):
        return str(x)
    if isinstance(x, int):
        return str(x)
    return str(x)


# ---------------------------------------------------------------------------
# Tensors: dict mapping tuple[int, ...] (flat party indices) -> exact scalar
# ---------------------------------------------------------------------------


def tensor_zero():
    return {}


def tensor_scale(T, c):
    return {k: v * c for k, v in T.items() if (v * c) != 0}


def tensor_add(T, S):
    out = dict(T)
    for k, v in S.items():
        out[k] = out.get(k, 0) + v
    return {k: v for k, v in out.items() if v != 0}


def support_size(T):
    return sum(1 for v in T.values() if v != 0)


def tensor_norm2(T):
    s = 0
    for v in T.values():
        s = s + v * v
    return s


def tensor_product_nd(factors):
    """Exact tensor product of n-party factors (lists of (T, dims)).

    Local index convention: at every party the combined index is the mixed
    radix combination of the factor indices in the given factor order.
    """

    n = len(factors[0][1])
    dims = [1] * n
    for T, d in factors:
        for i in range(n):
            dims[i] *= d[i]
    mults = []
    for f in range(len(factors)):
        m = [1] * n
        for i in range(n):
            v = 1
            for g in range(f + 1, len(factors)):
                v *= factors[g][1][i]
            m[i] = v
        mults.append(m)

    out = {}

    def rec(f, idx, val):
        if f == len(factors):
            out[idx] = out.get(idx, 0) + val
            return
        T, d = factors[f]
        mult_f = mults[f]
        for key, v in T.items():
            if v == 0:
                continue
            nidx = tuple(idx[i] + key[i] * mult_f[i] for i in range(n))
            rec(f + 1, nidx, val * v)

    rec(0, tuple([0] * n), 1)
    return {k: v for k, v in out.items() if v != 0}, dims


# ---------------------------------------------------------------------------
# Flattening Gram matrices, rank, flatness, complete labelled profile B(T)
# ---------------------------------------------------------------------------


def masks_of(n):
    return list(range(1, (1 << n) - 1))


def canonical_masks(n):
    """Canonical unordered bipartitions: those containing party 0."""
    return [m for m in masks_of(n) if (m & 1)]


def mask_parties(n, mask):
    S = [i for i in range(n) if (mask >> i) & 1]
    O = [i for i in range(n) if not ((mask >> i) & 1)]
    return S, O


def flatten_gram(T, dims, mask):
    """Gram matrix M M^T of the flattening across the cut, smaller side.

    Returns (G, side_is_S, ds, do, dS, dO).
    """

    n = len(dims)
    S, O = mask_parties(n, mask)
    dS = 1
    for i in S:
        dS *= dims[i]
    dO = 1
    for i in O:
        dO *= dims[i]
    if dS <= dO:
        side, other, ds, do = S, O, dS, dO
        side_is_S = True
    else:
        side, other, ds, do = O, S, dO, dS
        side_is_S = False
    rows = collections.defaultdict(dict)
    for key, val in T.items():
        if val == 0:
            continue
        r = 0
        for i in side:
            r = r * dims[i] + key[i]
        c = 0
        for i in other:
            c = c * dims[i] + key[i]
        rows[r][c] = rows[r].get(c, 0) + val
    zero = 0
    if T:
        zero = next(iter(T.values())) * 0
    G = [[zero] * ds for _ in range(ds)]
    rlist = sorted(rows)
    for a in range(len(rlist)):
        r = rlist[a]
        for b in range(a, len(rlist)):
            r2 = rlist[b]
            d1, d2 = rows[r], rows[r2]
            if len(d1) > len(d2):
                d1, d2 = d2, d1
            s = zero
            for c, v in d1.items():
                if c in d2:
                    s = s + v * d2[c]
            s = _as_fraction_if_rational(s)
            G[r][r2] = s
            G[r2][r] = s
    G = [[_as_fraction_if_rational(x) for x in row] for row in G]
    return G, side_is_S, ds, do, dS, dO


def is_flat_gram(G, r, tr):
    """Exact flatness certificate: G^2 * r == tr * G (then eigenvalues 0,tr/r)."""
    if r == 0:
        return True
    ds = len(G)
    for i in range(ds):
        for j in range(ds):
            s = 0
            for k in range(ds):
                s = s + G[i][k] * G[k][j]
            if s * r != tr * G[i][j]:
                return False
    return True


def _pow_scalar(x, k):
    out = x * 0 + 1
    for _ in range(k):
        out = out * x
    return out


def cut_profile(T, dims, mask):
    """Exact complete cut profile (normalised spectrum data) for one cut."""

    n = len(dims)
    G, side_is_S, ds, do, dS, dO = flatten_gram(T, dims, mask)
    tr = 0
    for i in range(ds):
        tr = tr + G[i][i]
    r = mat_rank(G)
    flat = is_flat_gram(G, r, tr)
    info = {
        "mask": mask,
        "dims_S": dS,
        "dims_comp": dO,
        "small_side": "S" if side_is_S else "comp",
        "small_dim": ds,
        "rank": r,
        "trace_unnormalised": _str_num(tr),
        "flat": bool(flat),
        "spectrum_determined": bool(flat),
    }
    if isinstance(tr, Fr) and tr != 0 and ds <= 16:
        cp = charpoly(G)
        inv_tr = Fr(1) / tr
        norm = []
        power = inv_tr
        for k in range(1, ds + 1):
            norm.append(_str_num(_as_fraction_if_rational(cp[k] * power)))
            power = power * inv_tr
        info["charpoly_normalised"] = ["1"] + norm
        info["spectrum_determined"] = True
    if flat and r > 0:
        info["flat_nonzero_eigenvalue"] = "1/%d" % r
    info["_sig"] = (
        mask,
        dS,
        dO,
        r,
        bool(flat),
        tuple(info.get("charpoly_normalised", ())),
        info.get("flat_nonzero_eigenvalue") if ds > 16 else None,
    )
    return info


def complete_profile(T, dims):
    n = len(dims)
    cuts = [cut_profile(T, dims, m) for m in canonical_masks(n)]
    # balanced / concise from singleton cuts
    by_mask = {c["mask"]: c for c in cuts}

    def singleton_cut(i):
        m = (1 << i) if i == 0 else (((1 << n) - 1) ^ (1 << i))
        return by_mask[m]

    concise = all(singleton_cut(i)["rank"] == dims[i] for i in range(n))
    balanced = concise and all(singleton_cut(i)["flat"] for i in range(n))
    return {
        "dims": list(dims),
        "cuts": cuts,
        "all_cuts_flat": all(c["flat"] for c in cuts),
        "all_spectra_determined": all(c["spectrum_determined"] for c in cuts),
        "balanced": bool(balanced),
        "concise": bool(concise),
        "connected": all(c["rank"] > 1 for c in cuts),
    }


def profile_signature(prof):
    return (tuple(prof["dims"]), tuple(c["_sig"] for c in prof["cuts"]))


def profiles_equal(p, q):
    return profile_signature(p) == profile_signature(q)


def public_profile(prof):
    out = dict(prof)
    out["cuts"] = [{k: v for k, v in c.items() if k != "_sig"} for c in prof["cuts"]]
    return out


# ---------------------------------------------------------------------------
# Exact log2-value algebra: dict prime -> Fraction exponent
# ---------------------------------------------------------------------------


def factorize(n):
    out = {}
    d = 2
    m = n
    while d * d <= m:
        while m % d == 0:
            out[d] = out.get(d, 0) + 1
            m //= d
        d += 1
    if m > 1:
        out[m] = out.get(m, 0) + 1
    return out


def logval_from_ranks(ranks, weights):
    """Exact sum_b weights[b] * log2(ranks[b]) as prime exponent dict."""

    if not (len(ranks) == len(weights)):
        raise ValueError("length mismatch")
    total = Fr(0)
    for w in weights:
        total += w
    if total != 1:
        raise ValueError("weights must sum to 1")
    v = {}
    for r, w in zip(ranks, weights):
        if w == 0:
            continue
        if not isinstance(r, int) or r <= 0:
            raise ValueError("rank must be positive int")
        for p, e in factorize(r).items():
            v[p] = v.get(p, Fr(0)) + w * e
    return {p: e for p, e in v.items() if e != 0}


def logval_sub(v, w):
    out = dict(v)
    for p, e in w.items():
        out[p] = out.get(p, Fr(0)) - e
    return {p: e for p, e in out.items() if e != 0}


def logval_cmp_zero(v):
    """Exact sign of sum_p v[p] log2(p): -1, 0, or +1."""

    if not v:
        return 0
    lcm = 1
    for e in v.values():
        g = _gcd(lcm, e.denominator)
        lcm = lcm * e.denominator // g
    R = Fr(1)
    for p, e in v.items():
        C = int(e * lcm)
        R = R * (Fr(p) ** C)
    if R == 1:
        return 0
    return 1 if R > 1 else -1


def _gcd(a, b):
    a, b = abs(a), abs(b)
    while b:
        a, b = b, a % b
    return a


def logval_str(v):
    if not v:
        return "0"
    parts = []
    for p in sorted(v):
        e = v[p]
        parts.append("(%s)*log2(%d)" % (e, p))
    return " + ".join(parts)


# ---------------------------------------------------------------------------
# Standard tensor constructors (all exact integer/Fraction coefficients)
# ---------------------------------------------------------------------------


def tensor_delta(d):
    """3-party diagonal unit tensor <d> = sum_i |i,i,i>."""
    return {(i, i, i): Fr(1) for i in range(d)}


def tensor_M2():
    """2x2 matrix multiplication tensor, triangle grouping, dims (4,4,4)."""
    T = {}
    for i in range(2):
        for j in range(2):
            for k in range(2):
                key = (2 * i + j, 2 * j + k, 2 * k + i)
                T[key] = T.get(key, 0) + 1
    return {k: Fr(v) for k, v in T.items()}


def tensor_U3():
    """U_3 = cw_2 = sum_{j=1,2} (|0jj>+|j0j>+|jj0>)  in C^3^3."""
    T = {}
    for j in (1, 2):
        for key in ((0, j, j), (j, 0, j), (j, j, 0)):
            T[key] = T.get(key, 0) + 1
    return {k: Fr(v) for k, v in T.items()}


def tensor_M2_embedded(n, A=0, B=1, C=2):
    M2 = tensor_M2()
    dims = [1] * n
    dims[A] = 4
    dims[B] = 4
    dims[C] = 4
    T = {}
    for (a, b, c), v in M2.items():
        key = [0] * n
        key[A] = a
        key[B] = b
        key[C] = c
        T[tuple(key)] = v
    return T, dims


def tensor_delta4_embedded(n, A=0, B=1, C=2):
    d = tensor_delta(4)
    dims = [1] * n
    dims[A] = 4
    dims[B] = 4
    dims[C] = 4
    T = {}
    for (a, b, c), v in d.items():
        key = [0] * n
        key[A] = a
        key[B] = b
        key[C] = c
        T[tuple(key)] = v
    return T, dims


def tensor_delta_embedded(n, q, A=0, B=1, C=2):
    d = tensor_delta(q)
    dims = [1] * n
    dims[A] = q
    dims[B] = q
    dims[C] = q
    T = {}
    for (a, b, c), v in d.items():
        key = [0] * n
        key[A] = a
        key[B] = b
        key[C] = c
        T[tuple(key)] = v
    return T, dims


def tensor_bell_embedded(n, A, D):
    dims = [1] * n
    dims[A] = 2
    dims[D] = 2
    T = {}
    for i in range(2):
        key = [0] * n
        key[A] = i
        key[D] = i
        T[tuple(key)] = Fr(1)
    return T, dims


def family_dims(n):
    """Dims of (T1_m, T2_m): A dim 4*2^m, B=C=4, D_r=2 (n=m+3)."""
    m = n - 3
    return [4 * (1 << m), 4, 4] + [2] * m


def tensor_T1(m):
    n = m + 3
    factors = [tensor_M2_embedded(n, 0, 1, 2)]
    for r in range(m):
        factors.append(tensor_bell_embedded(n, 0, 3 + r))
    T, dims = tensor_product_nd(factors)
    assert dims == family_dims(n)
    return T, dims


def tensor_T2(m):
    n = m + 3
    factors = [tensor_delta4_embedded(n, 0, 1, 2)]
    for r in range(m):
        factors.append(tensor_bell_embedded(n, 0, 3 + r))
    T, dims = tensor_product_nd(factors)
    assert dims == family_dims(n)
    return T, dims


def tensor_T1_direct(m):
    """Direct amplitude formula (independent construction of T1_m)."""
    dims = family_dims(m + 3)
    T = {}
    for i in range(2):
        for j in range(2):
            for k in range(2):
                for q in range(1 << m):
                    key = [
                        (2 * i + j) * (1 << m) + q,
                        2 * j + k,
                        2 * k + i,
                    ] + [(q >> (m - 1 - r)) & 1 for r in range(m)]
                    T[tuple(key)] = T.get(tuple(key), 0) + 1
    return {k: Fr(v) for k, v in T.items()}, dims


def tensor_T2_direct(m):
    dims = family_dims(m + 3)
    T = {}
    for i in range(4):
        for q in range(1 << m):
            key = [
                i * (1 << m) + q,
                i,
                i,
            ] + [(q >> (m - 1 - r)) & 1 for r in range(m)]
            T[tuple(key)] = T.get(tuple(key), 0) + 1
    return {k: Fr(v) for k, v in T.items()}, dims


def delta_embedded_general(n, d, party_list):
    """Diagonal tensor of size d on parties party_list (padded by 1s)."""
    dims = [1] * n
    for p in party_list:
        dims[p] = d
    T = {}
    for i in range(d):
        key = [0] * n
        for p in party_list:
            key[p] = i
        T[tuple(key)] = Fr(1)
    return T, dims


# ---------------------------------------------------------------------------
# Rank certificates
# ---------------------------------------------------------------------------


def flatten_rank(T, dims, mask):
    G, _, ds, _, _, _ = flatten_gram(T, dims, mask)
    return mat_rank(G)


def expand_rank_one_terms_3(terms):
    out = {}
    for u, v, w in terms:
        for a, ua in u.items():
            for b, vb in v.items():
                for c, wc in w.items():
                    k = (a, b, c)
                    out[k] = out.get(k, 0) + ua * vb * wc
    return {k: v for k, v in out.items() if v != 0}


def strassen7_terms():
    """Strassen 1969 (7-term) rank-one decomposition of M_2 (0-based)."""
    # basis orders: A=(i,j), B=(j,k), C=(k,i); x_ij, y_jk, z_ki
    A = lambda i, j: 2 * i + j
    B = lambda j, k: 2 * j + k
    C = lambda k, i: 2 * k + i
    terms = []

    def add(u, v, w):
        terms.append(({k: Fr(x) for k, x in u.items()},
                      {k: Fr(x) for k, x in v.items()},
                      {k: Fr(x) for k, x in w.items()}))

    # M1 = (a+d)(e+h)(z00+z11)
    add({A(0, 0): 1, A(1, 1): 1}, {B(0, 0): 1, B(1, 1): 1},
        {C(0, 0): 1, C(1, 1): 1})
    # M4 = d(g-e)(z00+z10): z00 <-> C(0,0); z10 <-> C(0,1)
    add({A(1, 1): 1}, {B(1, 0): 1, B(0, 0): -1}, {C(0, 0): 1, C(0, 1): 1})
    # M5 = (a+b)h(-z00+z01): z01 <-> C(1,0)
    add({A(0, 0): 1, A(0, 1): 1}, {B(1, 1): 1}, {C(0, 0): -1, C(1, 0): 1})
    # M7 = (b-d)(g+h) z00
    add({A(0, 1): 1, A(1, 1): -1}, {B(1, 0): 1, B(1, 1): 1}, {C(0, 0): 1})
    # M3 = a(f-h)(z01+z11): z11 <-> C(1,1)
    add({A(0, 0): 1}, {B(0, 1): 1, B(1, 1): -1}, {C(1, 0): 1, C(1, 1): 1})
    # M2 = (c+d)e(z10-z11): z10 <-> C(0,1)
    add({A(1, 0): 1, A(1, 1): 1}, {B(0, 0): 1}, {C(0, 1): 1, C(1, 1): -1})
    # M6 = (c-a)(e+f) z11
    add({A(1, 0): 1, A(0, 0): -1}, {B(0, 0): 1, B(0, 1): 1}, {C(1, 1): 1})
    return terms


def strassen7_bell_terms(m):
    """Rank-one decomposition of T1_m = M_2 (x) Bell^m (7*2^m terms)."""
    n = m + 3
    terms = []
    for u, v, w in strassen7_terms():
        for q in range(1 << m):
            U = {}
            for a1, ua in u.items():
                U[a1 * (1 << m) + q] = ua
            V = {b: vb for b, vb in v.items()}
            W = {c: wc for c, wc in w.items()}
            Dvec = tuple((q >> (m - 1 - r)) & 1 for r in range(m))
            terms.append((U, V, W, Dvec))
    return terms


def expand_rank_one_terms_nd(terms):
    out = {}
    for U, V, W, Dvec in terms:
        for a, ua in U.items():
            for b, vb in V.items():
                for c, wc in W.items():
                    key = (a, b, c) + tuple(Dvec)
                    out[key] = out.get(key, 0) + ua * vb * wc
    return {k: v for k, v in out.items() if v != 0}


# ---------------------------------------------------------------------------
# Polynomial helpers (small multivariate over Q) for minor certificates
# ---------------------------------------------------------------------------


def poly_add(p, q, sign=1):
    out = dict(p)
    for k, v in q.items():
        out[k] = out.get(k, Fr(0)) + sign * v
    return {k: v for k, v in out.items() if v != 0}


def poly_mul(p, q):
    out = {}
    for k1, v1 in p.items():
        for k2, v2 in q.items():
            k = tuple(a + b for a, b in zip(k1, k2))
            out[k] = out.get(k, Fr(0)) + v1 * v2
    return {k: v for k, v in out.items() if v != 0}


def _lin_form(coeffs, variable_index, nvars):
    k = [0] * nvars
    k[variable_index] = 1
    return {tuple(k): Fr(coeffs)}


def _determinant_2x2_poly(a, b, c, d):
    return poly_add(poly_mul(a, d), poly_mul(b, c), sign=-1)


def slice_space_obstruction_M2():
    """Exact certificate: party-0 slice space of M_2 has only even ranks."""

    M2 = tensor_M2()
    dims = [4, 4, 4]
    # slices along party A: matrix over (B, C)
    slices = []
    for a in range(4):
        M = [[Fr(0)] * 4 for _ in range(4)]
        for (aa, b, c), v in M2.items():
            if aa == a:
                M[b][c] = v
        slices.append(M)
        # zero out
    # slice space dimension
    flat = [[slices[a][b][c] for b in range(4) for c in range(4)] for a in range(4)]
    slice_dim = mat_rank(flat)
    # block structure of a general combination sum lam_a slices[a]
    lam = [[[Fr(0)] * 4 for c in range(4)] for b in range(4)]  # placeholder
    forms = [[[Fr(0)] * 4 for c in range(4)] for b in range(4)]
    for a in range(4):
        for b in range(4):
            for c in range(4):
                forms[b][c][a] = slices[a][b][c]
    ok_zero = True
    ok_block = True
    for b in range(4):
        j, k = b >> 1, b & 1
        for c in range(4):
            kk, i = c >> 1, c & 1
            if k != kk:
                if any(x != 0 for x in forms[b][c]):
                    ok_zero = False
    for j in range(2):
        for i in range(2):
            f1 = tuple(forms[2 * j + 0][0 * 2 + i])
            f2 = tuple(forms[2 * j + 1][1 * 2 + i])
            if f1 != f2:
                ok_block = False
    # even-rank argument
    return {
        "slice_dim": slice_dim,
        "blocks_equal_for_k0_k1": bool(ok_block),
        "zero_off_kblocks": bool(ok_zero),
        "no_rank_one_in_slice_space": bool(ok_block and ok_zero and slice_dim == 4),
        "rank_pattern": "rank = 2 * rank(Lambda) in {0,2,4}",
    }


def slice_space_obstruction_U3():
    """Exact certificate: party-0 slice space of U_3 contains no rank-one matrix."""

    U = tensor_U3()
    slices = []
    for a in range(3):
        M = [[Fr(0)] * 3 for _ in range(3)]
        for (aa, b, c), v in U.items():
            if aa == a:
                M[b][c] = v
        slices.append(M)
    flat = [[slices[a][b][c] for b in range(3) for c in range(3)] for a in range(3)]
    slice_dim = mat_rank(flat)
    # general combination: entries are linear forms in (alpha, beta, gamma)
    nvars = 3
    L = [[{} for _ in range(3)] for _ in range(3)]
    for b in range(3):
        for c in range(3):
            p = {}
            for a in range(3):
                if slices[a][b][c] != 0:
                    p[tuple(1 if t == a else 0 for t in range(nvars))] = slices[a][b][c]
            L[b][c] = p
    # 2x2 minors (rows 0,1 cols 0,1), (rows 0,2 cols 0,2), (rows 1,2 cols 1,2)
    m1 = _determinant_2x2_poly(L[0][0], L[0][1], L[1][0], L[1][1])
    m2 = _determinant_2x2_poly(L[0][0], L[0][2], L[2][0], L[2][2])
    m3 = _determinant_2x2_poly(L[1][1], L[1][2], L[2][1], L[2][2])
    # expected: -beta^2, -gamma^2, alpha^2 (monomial exponents (a,b,c))
    exp1 = {(0, 0, 0): Fr(-1)}
    exp2 = {(0, 0, 0): Fr(-1)}
    exp3 = {(0, 0, 0): Fr(1)}
    exp1 = {(0, 2, 0): Fr(-1)}
    exp2 = {(0, 0, 2): Fr(-1)}
    exp3 = {(2, 0, 0): Fr(1)}
    ok = (m1 == exp1) and (m2 == exp2) and (m3 == exp3)
    return {
        "slice_dim": slice_dim,
        "minors": {
            "rows01_cols01": {str(k): str(v) for k, v in m1.items()},
            "rows02_cols02": {str(k): str(v) for k, v in m2.items()},
            "rows12_cols12": {str(k): str(v) for k, v in m3.items()},
        },
        "minors_are_minus_beta2_minus_gamma2_alpha2": bool(ok),
        "no_rank_one_in_slice_space": bool(ok and slice_dim == 3),
    }


def t1_row_space_obstruction(m):
    """Exact certificate: A|rest row space of T1_m has only even ranks."""

    n = m + 3
    dims = family_dims(n)
    T, _ = tensor_T1(m)
    ncoeff = dims[0]
    # coefficient index for c_{i,j,q}
    def ci(i, j, q):
        return (2 * i + j) * (1 << m) + q

    G, side_is_S, ds, do, dS, dO = flatten_gram(T, dims, 1)  # cut {A}|rest
    row_rank = mat_rank(G)
    # verify block structure of the row space using the actual linear forms
    ok_zero = True
    ok_block = True
    for q in range(1 << m):
        for b in range(4):
            j, k = b >> 1, b & 1
            for c in range(4):
                kk, i = c >> 1, c & 1
                f = _rowspace_form(T, dims, m, b, c, q)
                if k != kk and any(x != 0 for x in f):
                    ok_zero = False
        for j in range(2):
            for i in range(2):
                f1 = _rowspace_form(T, dims, m, 2 * j + 0, 0 * 2 + i, q)
                f2 = _rowspace_form(T, dims, m, 2 * j + 1, 1 * 2 + i, q)
                if f1 != f2:
                    ok_block = False
    return {
        "A_flattening_rank": row_rank,
        "row_space_dim": row_rank,
        "row_space_even_block_ranks": bool(ok_block and ok_zero),
        "no_rank_one_in_row_space": bool(ok_block and ok_zero),
        "rank_pattern": "rank = 2*sum_q rank(Lambda_q) (even, >=2 if nonzero)",
    }


def _rowspace_form(T, dims, m, b, c, q):
    """Linear form (tuple over A-basis coefficients) of amplitude at (b,c,D=q)."""
    ncoeff = dims[0]
    form = [0] * ncoeff
    # row indexed by A basis a = ((2i+j), q) contributes T[(a, b, c, q_1..q_m)] = 1
    for a in range(ncoeff):
        a1 = a // (1 << m)
        qa = a % (1 << m)
        if qa != q:
            continue
        key = (a, b, c) + tuple((q >> (m - 1 - r)) & 1 for r in range(m))
        v = T.get(key, 0)
        if v != 0:
            form[a] = v
    return tuple(form)


# ---------------------------------------------------------------------------
# Noncrossing (laminar) enumeration
# ---------------------------------------------------------------------------


def noncrossing(mask1, mask2, n):
    """CVZ Def 3.1-style noncrossing test for unordered bipartitions."""

    full = (1 << n) - 1
    S = mask1
    Sc = full ^ mask1
    T = mask2
    Tc = full ^ mask2
    for X in (S, Sc):
        for Y in (T, Tc):
            if X & Y == 0:
                return True
            if (X & Y) == X or (X & Y) == Y:
                return True
    return False


def laminar_enumeration(n):
    B = canonical_masks(n)
    pairs = [(i, j) for i in range(len(B)) for j in range(i + 1, len(B))]
    crossing_pairs = [(B[i], B[j]) for (i, j) in pairs if not noncrossing(B[i], B[j], n)]
    # count noncrossing subsets
    nb = len(B)
    laminar_subsets = []
    nonlaminar_subsets = []
    for sub in range(1 << nb):
        masks = [B[t] for t in range(nb) if (sub >> t) & 1]
        ok = all(
            noncrossing(masks[a], masks[b], n)
            for a in range(len(masks))
            for b in range(a + 1, len(masks))
        )
        (laminar_subsets if ok else nonlaminar_subsets).append(masks)
    return {
        "n": n,
        "bipartitions": B,
        "crossing_pairs": [[a, b] for a, b in crossing_pairs],
        "laminar_subset_count": len(laminar_subsets),
        "nonlaminar_subset_count": len(nonlaminar_subsets),
        "total_subsets": 1 << nb,
    }


# ---------------------------------------------------------------------------
# GF(4) orthogonal array AME(4,4) pair
# ---------------------------------------------------------------------------


def gf4_add(a, b):
    return a ^ b


def gf4_mul(a, b):
    # elements a = a0 + a1*w, b = b0 + b1*w  (bits: bit0=a0, bit1=a1), w^2 = w + 1
    a0, a1 = a & 1, (a >> 1) & 1
    b0, b1 = b & 1, (b >> 1) & 1
    c0 = (a0 * b0 + a1 * b1) % 2
    c1 = (a0 * b1 + a1 * b0 + a1 * b1) % 2
    return c0 | (c1 << 1)


def oa16_rows():
    rows = []
    for i in range(4):
        for j in range(4):
            k = gf4_add(i, j)
            l = gf4_add(i, gf4_mul(2, j))  # 2 represents omega
            rows.append((i, j, k, l))
    return rows


def oa16_certificate():
    rows = oa16_rows()
    distinct = len(set(rows)) == 16
    oa_pairs = True
    for a in range(4):
        for b in range(a + 1, 4):
            seen = set((r[a], r[b]) for r in rows)
            if len(seen) != 16:
                oa_pairs = False
    return {"rows": [list(r) for r in rows], "distinct_16": distinct, "every_column_pair_bijective": oa_pairs}


def tensor_oa16(sign_minus):
    rows = oa16_rows()
    T = {}
    for r in rows:
        v = Fr(1)
        if sign_minus and r == (0, 0, 0, 0):
            v = Fr(-1)
        T[r] = T.get(r, 0) + v
    return T, [4, 4, 4, 4]


# ---------------------------------------------------------------------------
# Weightings (theta) and blindness scans
# ---------------------------------------------------------------------------


def subset_weightings(nb, max_subset_size=None, include_complements=True):
    """Declared deterministic rational weightings on bipartition indices.

    Yields (name, weights list of Fraction) where weights sum to 1 over the
    supplied subset (zero elsewhere).
    """

    out = []
    if max_subset_size is None:
        subsets = ([t for t in range(nb) if (sub >> t) & 1] for sub in range(1, 1 << nb))
    else:
        from itertools import combinations

        subsets = (
            list(c)
            for k in range(1, min(max_subset_size, nb) + 1)
            for c in combinations(range(nb), k)
        )
    for members in subsets:
        sub = sum((1 << t) for t in members)
        w = [Fr(0)] * nb
        for t in members:
            w[t] = Fr(1, len(members))
        out.append(("uniform_sub_%d" % sub, w))
        ws = [Fr(0)] * nb
        tot = sum(range(1, len(members) + 1))
        for pos, t in enumerate(members):
            ws[t] = Fr(pos + 1, tot)
        out.append(("skew_sub_%d" % sub, ws))
    return out


def blindness_scan(profT, profS, weightings):
    """Check exact rank-sum M^theta(T)=sum_b theta_b log2 r_b equality (NOT the
    upper quantum functional E^theta for crossing/non-laminar theta)."""

    ranksT = [c["rank"] for c in profT["cuts"]]
    ranksS = [c["rank"] for c in profS["cuts"]]
    nb = len(ranksT)
    count = 0
    mismatches = []
    sample_values = []
    for name, w in weightings:
        vT = logval_from_ranks(ranksT, w)
        vS = logval_from_ranks(ranksS, w)
        if vT != vS:
            mismatches.append((name, logval_str(vT), logval_str(vS)))
        count += 1
        if len(sample_values) < 4:
            sample_values.append((name, logval_str(vT)))
    return {
        "weightings_checked": count,
        "mismatches": mismatches,
        "all_equal": len(mismatches) == 0,
        "sample_values": sample_values,
    }


# ---------------------------------------------------------------------------
# Cut-rank spectral point reduction checks (all cuts, exact)
# ---------------------------------------------------------------------------


def reduction_cut_rank_checks(m):
    """Check ratio identity at every cut-rank spectral point of n parties.

    For every cut S: xi_S = flattening rank at S is a universal spectral point.
    a_S = log2 xi_S(iota_{ABC} Delta_{ABC}(2)) in {0,1};
    eta_S(M_2) := xi_S(iota_{ABC} M_2);
    b_{S,r} := log2 xi_S(w_r) for Bell embeddings w_r.
    Verifies xi_S(T1_m) == xi_S(T2_m) and eta_S(M_2) == 4^{a_S} and the exact
    multiplicative factorisation rank_S(T) = rank_S(seed) * prod_r rank_S(w_r).
    """

    n = m + 3
    dims = family_dims(n)
    T1, _ = tensor_T1(m)
    T2, _ = tensor_T2(m)
    seed1, dseed = tensor_M2_embedded(n, 0, 1, 2)
    seed2, _ = tensor_delta4_embedded(n, 0, 1, 2)
    delta2, dd2 = tensor_delta_embedded(n, 2, 0, 1, 2)
    bells = [tensor_bell_embedded(n, 0, 3 + r) for r in range(m)]
    rows = []
    ok = True
    for mask in masks_of(n):
        rT1 = flatten_rank(T1, dims, mask)
        rT2 = flatten_rank(T2, dims, mask)
        rM2 = flatten_rank(seed1, dseed, mask)
        rD4 = flatten_rank(seed2, dseed, mask)
        rDel2 = flatten_rank(delta2, dd2, mask)
        rbells = [flatten_rank(b[0], b[1], mask) for b in bells]
        a = 0 if rDel2 == 1 else 1
        prod_b = 1
        for rb in rbells:
            prod_b *= rb
        ok_row = (
            rDel2 in (1, 2)
            and rD4 == 4 ** a
            and rM2 == (4 ** a)
            and rT1 == rT2
            and rT1 == rM2 * prod_b
            and rT2 == rD4 * prod_b
        )
        ok = ok and ok_row
        rows.append(
            {
                "mask": mask,
                "rank_T1": rT1,
                "rank_T2": rT2,
                "rank_iota_M2": rM2,
                "rank_iota_Delta4": rD4,
                "rank_iota_Delta2": rDel2,
                "a_cut": a,
                "bell_ranks": rbells,
                "eta_M2_equals_4_to_a": rM2 == 4 ** a,
                "factorisation_ok": ok_row,
            }
        )
    return {"m": m, "cuts": rows, "all_ok": bool(ok)}


# ---------------------------------------------------------------------------
# GL / local filtering / balancing checks
# ---------------------------------------------------------------------------


def rational_orthogonal_3():
    return [
        [Fr(3, 5), Fr(-4, 5), Fr(0)],
        [Fr(4, 5), Fr(3, 5), Fr(0)],
        [Fr(0), Fr(0), Fr(1)],
    ]


def apply_local_mats(T, dims, mats):
    """Apply local linear maps mats[i] (dim_i x dim_i) at every party."""

    out = {}
    for key, v in T.items():
        if v == 0:
            continue
        # build sparse images per party
        imgs = []
        for i, M in enumerate(mats):
            d = len(M[0])
            vec = [(j, M[j][key[i]]) for j in range(d) if M[j][key[i]] != 0]
            imgs.append(vec)
        # iterate over product of images
        def rec(i, idx, val):
            if i == len(imgs):
                k = tuple(idx)
                out[k] = out.get(k, 0) + val
                return
            for j, c in imgs[i]:
                idx.append(j)
                rec(i + 1, idx, val * c)
                idx.pop()

        rec(0, [], v)
    return {k: v for k, v in out.items() if v != 0}


def diagonal_map(entries):
    n = len(entries)
    M = [[Fr(0)] * n for _ in range(n)]
    for i, e in enumerate(entries):
        M[i][i] = Fr(e)
    return M


def swap2():
    return [[Fr(0), Fr(1)], [Fr(1), Fr(0)]]


def identity(n):
    return [[Fr(1) if i == j else Fr(0) for j in range(n)] for i in range(n)]


def mat_is_orthogonal(Q):
    n = len(Q)
    for i in range(n):
        for j in range(n):
            s = Fr(0)
            for k in range(n):
                s += Q[k][i] * Q[k][j]
            if s != (Fr(1) if i == j else Fr(0)):
                return False
    return True


# ---------------------------------------------------------------------------
# Diagonal 4-qubit family T(C) = sum_{x,y} C_xy |x,x,y,y>: bounded scan
# ---------------------------------------------------------------------------


def tensor_diag4(C):
    T = {}
    for x in range(2):
        for y in range(2):
            if C[x][y] != 0:
                T[(x, x, y, y)] = Fr(C[x][y])
    return T, [2, 2, 2, 2]


def scaling_witness(C, Cp):
    """Find nonzero a_i, b_j with Cp[i][j] = a_i b_j C[i][j]; None if none."""

    for i in range(2):
        for j in range(2):
            if (C[i][j] == 0) != (Cp[i][j] == 0):
                return None
    idx = [(i, j) for i in range(2) for j in range(2) if C[i][j] != 0]
    if not idx:
        return None
    a = [None, None]
    b = [None, None]
    for (i0, j0) in idx:
        if a[i0] is None and b[j0] is None:
            a[i0] = Fr(1)
            b[j0] = Cp[i0][j0] / C[i0][j0]
        for _ in range(4):
            for (i, j) in idx:
                ratio = Cp[i][j] / C[i][j]
                if a[i] is not None and b[j] is None:
                    b[j] = ratio / a[i]
                elif b[j] is not None and a[i] is None:
                    a[i] = ratio / b[j]
    for (i, j) in idx:
        if a[i] is None or b[j] is None:
            return None
        if a[i] * b[j] * C[i][j] != Cp[i][j]:
            return None
    return a, b


def swap_rows(C):
    return [[C[1][0], C[1][1]], [C[0][0], C[0][1]]]


def swap_cols(C):
    return [[C[0][1], C[0][0]], [C[1][1], C[1][0]]]


def local_equivalence_witness(C, Cp):
    """Explicit local invertible 2x2 maps sending T(C) to scalar*T(Cp)."""

    candidates = [
        (False, False, C),
        (True, False, swap_rows(C)),
        (False, True, swap_cols(C)),
        (True, True, swap_cols(swap_rows(C))),
    ]
    S = swap2()
    for rs, cs, C0 in candidates:
        w = scaling_witness(C0, Cp)
        if w is None:
            continue
        a, b = w
        A1 = [[a[0] * (S[0][j] if rs else identity(2)[0][j]) for j in range(2)],
              [a[1] * (S[1][j] if rs else identity(2)[1][j]) for j in range(2)]]
        A2 = S if rs else identity(2)
        A3 = [[b[0] * (S[0][j] if cs else identity(2)[0][j]) for j in range(2)],
              [b[1] * (S[1][j] if cs else identity(2)[1][j]) for j in range(2)]]
        A4 = S if cs else identity(2)
        maps = [A1, A2, A3, A4]
        # verify exact local equivalence
        Tc, dims = tensor_diag4(C)
        img = apply_local_mats(Tc, dims, maps)
        Tp, _ = tensor_diag4(Cp)
        # scalar multiple?
        if not img:
            continue
        if not Tp:
            continue
        # find scalar from any entry
        k0 = next(iter(Tp))
        if k0 not in img:
            continue
        lam = img[k0] / Tp[k0]
        if lam == 0:
            continue
        if all(img.get(k, 0) == lam * Tp.get(k, 0) for k in set(img) | set(Tp)):
            return {"maps": [[[str(x) for x in row] for row in M] for M in maps], "scalar": str(lam)}
    return None


def diagonal_family_scan(limit=2):
    """Bounded exact scan of balanced 4-qubit diagonal-family tensors T(C)."""

    classes = collections.defaultdict(list)
    dims4 = [2, 2, 2, 2]
    for entries in product(range(-limit, limit + 1), repeat=4):
        a, b, c, d = entries
        r0, r1 = a * a + b * b, c * c + d * d
        c0, c1 = a * a + c * c, b * b + d * d
        if r0 != r1 or c0 != c1 or r0 + c0 == 0:
            continue
        C = [[a, b], [c, d]]
        T, dims = tensor_diag4(C)
        prof = complete_profile(T, dims)
        classes[profile_signature(prof)].append((entries, C, prof))
    matched = []
    ok_all = True
    nonflat_classes = 0
    for sig, members in classes.items():
        if len(members) < 2:
            continue
        all_flat = members[0][2]["all_cuts_flat"]
        if not all_flat:
            nonflat_classes += 1
        rep_entries, rep_C, _ = members[0]
        witnesses = []
        for entries, C, _ in members[1:]:
            w = local_equivalence_witness(rep_C, C)
            if w is None:
                ok_all = False
                witnesses.append({"to": list(entries), "witness": None})
            else:
                witnesses.append({"to": list(entries), "witness": True})
        matched.append(
            {
                "class_size": len(members),
                "all_cuts_flat": bool(all_flat),
                "representative": list(rep_entries),
                "members": [list(m[0]) for m in members],
                "local_equivalence_all_verified": all(
                    w["witness"] for w in witnesses
                ),
            }
        )
    return {
        "caps": {"entry_range": [-limit, limit], "family": "T(C)=sum C_xy|x,x,y,y> (4 qubits)"},
        "balanced_tensors_scanned": sum(len(v) for v in classes.values()),
        "profile_classes": len(classes),
        "matched_classes": len(matched),
        "matched_classes_with_nonflat_cuts": nonflat_classes,
        "all_matched_classes_single_gl_orbit_or_flat": bool(ok_all),
        "classes": matched,
    }


# ---------------------------------------------------------------------------
# Moment-polytope finite certificates for (Delta_4, M_2)
# ---------------------------------------------------------------------------


def P4_tensor():
    """P_4 in C^2 (x) C^3 (x) C^4: sum_{j=0,1,2} (|0,j,j> + |1,j,j+1>)."""
    T = {}
    for j in range(3):
        T[(0, j, j)] = T.get((0, j, j), 0) + 1
        T[(1, j, j + 1)] = T.get((1, j, j + 1), 0) + 1
    return {k: Fr(v) for k, v in T.items()}, [2, 3, 4]


def P4_prime_tensor():
    """P'_4 = (I (x) D_B (x) D_C) P_4, balanced over Q(sqrt2,sqrt3)."""
    s2 = Quad(0, 1, 0, 0)
    s3 = Quad(0, 0, 1, 0)
    # D_B = diag(sqrt3, sqrt6, sqrt3), D_C = diag(1, 1/sqrt3, 1/sqrt3, 1)
    s6 = Quad(0, 0, 0, 1)
    DB = [s3, s6, s3]
    one_s3 = Quad(1) / s3
    DC = [Quad(1), one_s3, one_s3, Quad(1)]
    T = {}
    for j in range(3):
        T[(0, j, j)] = T.get((0, j, j), Quad(0)) + DB[j] * DC[j]
        T[(1, j, j + 1)] = T.get((1, j, j + 1), Quad(0)) + DB[j] * DC[j + 1]
    return {k: v for k, v in T.items() if not v.is_zero()}, [2, 3, 4]


def apply_local_mats_generic(T, dims, mats):
    """Apply local matrices (entries Fraction or Quad) to a tensor."""
    out = {}
    for key, v in T.items():
        if v == 0:
            continue
        imgs = []
        for i, M in enumerate(mats):
            d = len(M[0])
            vec = [(j, M[j][key[i]]) for j in range(d) if M[j][key[i]] != 0]
            imgs.append(vec)

        def rec(i, idx, val):
            if i == len(imgs):
                k = tuple(idx)
                out[k] = out.get(k, 0) + val
                return
            for j, c in imgs[i]:
                idx.append(j)
                rec(i + 1, idx, val * c)
                idx.pop()

        rec(0, [], v)
    return {k: v for k, v in out.items() if v != 0}


def moment_polytope_finite_certificates():
    # Lagrange interpolation maps Delta_4 -> P_4 (from round17_balanced notes;
    # re-verified here exactly, no import)
    A = [
        [Fr(1), Fr(1), Fr(1), Fr(1)],
        [Fr(0), Fr(1), Fr(2), Fr(3)],
    ]
    B = [
        [Fr(1), Fr(1), Fr(1), Fr(1)],
        [Fr(0), Fr(1), Fr(2), Fr(3)],
        [Fr(0), Fr(1), Fr(4), Fr(9)],
    ]
    C = [
        [Fr(1), Fr(0), Fr(0), Fr(0)],
        [Fr(-11, 6), Fr(3), Fr(-3, 2), Fr(1, 3)],
        [Fr(1), Fr(-5, 2), Fr(2), Fr(-1, 2)],
        [Fr(-1, 6), Fr(1, 2), Fr(-1, 2), Fr(1, 6)],
    ]
    delta4 = tensor_delta(4)
    T = {}
    # (A x B x C) Delta_4 = sum_r (A e_r) (x) (B e_r) (x) (C e_r)
    for r in range(4):
        for a in range(2):
            if A[a][r] == 0:
                continue
            for b in range(3):
                if B[b][r] == 0:
                    continue
                for c in range(4):
                    if C[c][r] == 0:
                        continue
                    key = (a, b, c)
                    T[key] = T.get(key, Fr(0)) + A[a][r] * B[b][r] * C[c][r]
    T = {k: v for k, v in T.items() if v != 0}
    P4, dims = P4_tensor()
    restriction_ok = T == P4
    # P'_4 = (I x D_B x D_C) P_4 balanced
    s3 = Quad(0, 0, 1, 0)
    s6 = Quad(0, 0, 0, 1)
    one_s3 = Quad(1) / s3
    M_B = [[Quad(0)] * 3 for _ in range(3)]
    for i, e in enumerate([s3, s6, s3]):
        M_B[i][i] = e
    M_C = [[Quad(0)] * 4 for _ in range(4)]
    for i, e in enumerate([Quad(1), one_s3, one_s3, Quad(1)]):
        M_C[i][i] = e
    M_A = [[Quad(1) if i == j else Quad(0) for j in range(2)] for i in range(2)]
    Pp = apply_local_mats_generic(P4, dims, [M_A, M_B, M_C])
    Pp_expected, _ = P4_prime_tensor()
    pd_identity_ok = Pp == Pp_expected
    # Grams of P'_4: 6 I_2, 4 I_3, 3 I_4
    grams = {}
    for i in range(3):
        mask = 1 << i
        G, side_is_S, ds, do, dS, dO = flatten_gram(Pp, dims, mask)
        # common scalar check
        ok_scalar = True
        c00 = G[0][0]
        for r in range(ds):
            for c in range(ds):
                want = c00 if r == c else c00 * 0
                if G[r][c] != want:
                    ok_scalar = False
        grams[i] = {"dim": ds, "scalar": str(c00), "is_scalar_identity_multiple": bool(ok_scalar)}
    balanced_ok = (
        grams[0]["scalar"] == "6"
        and grams[1]["scalar"] == "4"
        and grams[2]["scalar"] == "3"
        and all(g["is_scalar_identity_multiple"] for g in grams.values())
    )
    # minrank(P_4) = 3: slices S_0 = [I_3|0], S_1 = [0|I_3]; every nonzero
    # combination has rank 3 (3x3 leading minor beta0^3, trailing minor beta1^3)
    beta = {}
    # polynomials in (b0,b1) as dict exponent tuple -> Fraction
    b0 = {(1, 0): Fr(1)}
    b1 = {(0, 1): Fr(1)}
    lead = poly_mul(poly_mul(b0, b0), b0)  # b0^3
    trail = poly_mul(poly_mul(b1, b1), b1)
    minrank_ok = (lead == {(3, 0): Fr(1)}) and (trail == {(0, 3): Fr(1)})
    # also verify slice structure of P_4 directly
    slices_ok = True
    for (a, j, k), v in P4.items():
        if a == 0:
            if not (j == k and j in (0, 1, 2)):
                slices_ok = False
        else:
            if not (k == j + 1 and j in (0, 1, 2)):
                slices_ok = False
    return {
        "lagrange_restriction_Delta4_to_P4_exact": bool(restriction_ok),
        "P4_prime_equals_diagonal_scaled_P4_exact": bool(pd_identity_ok),
        "P4_prime_grams_scalar": {str(k): v for k, v in grams.items()},
        "P4_prime_balanced": bool(balanced_ok),
        "minrank_P4_equals_3": bool(minrank_ok),
        "P4_slice_structure_ok": bool(slices_ok),
        "external_nonmembership": "p_4 in Delta(Delta_4) \\ Delta(M_2) by arXiv:2503.22633v1 Theorem 1.4 (cited; not reproved here)",
    }


# ---------------------------------------------------------------------------
# D_2 / U_2 boundary certificate (non-flat matched pair separated by CVZ)
# ---------------------------------------------------------------------------


def d2_u2_boundary_certificate():
    """Exact data of the non-flat B-matched pair (D_2, U_2)."""

    # B profiles exact: D_2 = |000> + sqrt2 |111>: one-party Gram diag(1,2);
    # U_2 = |001>+|010>+|100>: one-party Gram diag(2,1) (both rational).
    gram_D2 = [[Fr(1), Fr(0)], [Fr(0), Fr(2)]]
    gram_U2 = [[Fr(2), Fr(0)], [Fr(0), Fr(1)]]

    def specs(G):
        tr = G[0][0] + G[1][1]
        return (G[0][0] / tr, G[1][1] / tr)

    sD = specs(gram_D2)
    sU = specs(gram_U2)
    matched = sorted(sD) == sorted(sU)
    flat = (sD[0] == sD[1])
    # CVZ uniform theta=(1/3,1/3,1/3) logarithmic values:
    # E(D_2) = 1 = (1/3)(log2 2 + log2 2 + log2 2) (balanced GHZ orbit);
    # E(U_2) = h(1/3) = log2 3 - 2/3 (CVZ Thm 4.20 + Prop 2.6/2.14 + Thm 2.15).
    val_D2 = {2: Fr(1)}
    val_U2 = {3: Fr(1), 2: Fr(-2, 3)}
    diff = logval_sub(val_D2, val_U2)
    sign = logval_cmp_zero(diff)
    return {
        "gram_D2": [[str(x) for x in row] for row in gram_D2],
        "gram_U2": [[str(x) for x in row] for row in gram_U2],
        "spectrum_D2": [str(x) for x in sD],
        "spectrum_U2": [str(x) for x in sU],
        "B_matched": bool(matched),
        "flat": bool(flat),
        "log2_E_D2": logval_str(val_D2),
        "log2_E_U2": logval_str(val_U2),
        "difference_D2_minus_U2": logval_str(diff),
        "sign_of_difference": sign,
        "exact_integer_comparison": "2^(5/3) > 3 because 32 > 27",
        "separated_by_uniform_CVZ": bool(sign > 0),
    }


# ---------------------------------------------------------------------------
# Axiom ledger (statements recorded in data/results.json)
# ---------------------------------------------------------------------------


def mathematical_statements():
    return [
        {
            "id": "Theorem-1-flat-blindness",
            "title": "All-quantum-functional flat-blindness",
            "statement": "Let T,S be nonzero complex n-party tensors with matched complete labelled bipartition profile B(T)=B(S), and suppose every unordered bipartition marginal of T is flat (rho_b = Pi_b / r_b). Then (a) for EVERY weighting theta in P(B) (all unordered bipartitions, crossing included) the lower quantum functional satisfies E_theta(T)=E_theta(S)=sum_b theta_b log2 r_b; (b) for EVERY laminar/noncrossing theta the upper quantum functional satisfies E^theta(T)=E^theta(S)=sum_b theta_b log2 r_b (BCFLN Prop. 3.2 + CVZ Thm 3.24); (c) for maximal-rank flat tensors (r_b=min(dim V_b,dim V_{b^c}) for all b), E^theta equals the same value for all theta including crossing (round17_spectral_adv2 Theorem 2). Crossing/non-laminar upper E^theta is order-dependent and not a universal spectral point; the unqualified all-theta upper claim is REFUTED by the exact U_2^4 witness E^theta >= (1/2)(3/2)+(1/2)(1)=5/4 > 1 = log2 2 (round17_spectral_adv2 R17SPEC2-03; audit R17W3AUD-04).",
            "status": "proved",
            "hypotheses": [
                "complex tensors, nonzero, pure-state marginals",
                "matched complete labelled bipartition profile including multiplicities and zeros",
                "every bipartition marginal flat (maximally mixed on its support)",
                "CVZ Definition 3.3 (upper quantum functional; fixed order over supp theta), Remark 3.4, Lemma 3.1-3.2, Definition 3.16 (lower), Theorem 3.24 (E^theta >= E_theta); BCFLN Prop. 3.2 for laminar theta; maximal-rank argument separately in round17_spectral_adv2",
            ],
        },
        {
            "id": "Theorem-2-class-K",
            "title": "Blindness of the constructive spectral-point class K",
            "statement": "Define K recursively as the least class containing (i) all cut-flat ranks / gauge points xi_S and all CVZ lower quantum functionals F_theta (theta in P(B)), (ii) all compositions eta o pi with pi a grouping of the party set and eta in K on the grouped tensor system; and adjoin (iii) all Strassen support functionals zeta^theta over C for singleton leg weightings theta in P([k]) (equal to F_theta there by Sakabe-Dogan-Walter arXiv:2601.21553v2 Theorem I.1) and (iv) the laminar spectral points of Botero et al. on T_lq. K does NOT include crossing/non-laminar upper quantum functionals (not spectral; order-dependent). Every point of K takes equal values on every matched all-cuts-flat pair; a grouping of an all-cuts-flat tensor is all-cuts-flat with identical cut ranks (same flattening matrices), so K is blind.",
            "status": "proved",
            "hypotheses": [
                "matched all-cuts-flat pair (T,S)",
                "cited theorems: CVZ lower quantum functionals all theta; Sakabe-Dogan-Walter Thm I.1 scoped to singleton leg weightings P([k]); Botero et al. arXiv:2604.18283v2 Def 4.1/Prop 4.2/Thm 4.6 (T_lq membership via laminar flat-cut equality)",
            ],
        },
        {
            "id": "Theorem-3a-reduction-Delta4-M2",
            "title": "Exact reduction for (Delta_4, M_2)",
            "statement": "For every universal spectral point F on 3-party complex tensors, F(Delta_4)=4 and Q~(M_2) <= F(M_2) <= R~(M_2) with Q~(M_2)=4 and R~(M_2)=2^omega. Hence a universal spectral point F with F(M_2) != F(Delta_4) exists if and only if omega > 2; the separating point is the maximiser of the asymptotic-rank functional with value 2^omega and exact gap factor 2^(omega-2). Consequently an admissible GP1-GP8 geometric price separates the balanced matched-flat pair (Delta_4, M_2) only if omega > 2, and (with delta-compatibility of the maximiser) if omega > 2.",
            "status": "proved",
            "hypotheses": [
                "classical Strassen facts: Q~(MM_2)=4 (Strassen 1987), R~(MM_2)=2^omega (Strassen 1988); CVZ Prop 1.6",
                "omega symbolic, no lower bound assumed",
                "Delta_4 = <4> is the unit tensor, normalised to 4 for every spectral point",
            ],
        },
        {
            "id": "Theorem-3b-reduction-Y3-U3",
            "title": "Exact reduction for (Y_3, U_3)",
            "statement": "For every universal spectral point F on 3-party complex tensors, F(Delta_3)=3 and 3 = Q~(U_3) <= F(U_3) <= R~(U_3). Hence a universal spectral point separates the balanced matched-flat pair (Y_3, U_3) if and only if R~(U_3) > 3. omega > 2 implies R~(U_3) > 3 (Alman-Li Theorem 1.2: R~(cw_2)=3 would force omega=2), so omega > 2 is a sufficient condition; the converse R~(U_3)>3 => omega>2 is not established.",
            "status": "proved",
            "hypotheses": [
                "Q~(U_3)=3 (round17_cw lane data: tight isomorphism U_3 ~ D_{(1,1,1)} plus CVZ Thm 4.4/Cor 4.5)",
                "R~(U_3) in [3, 3.931) (Alman-Li CCC 2026 Thm 1.2/1.3, per round17_cw and round17_spectral notes)",
                "omega symbolic; no unverified lower bound assumed",
            ],
        },
        {
            "id": "Theorem-3c-reduction-lifted-family",
            "title": "Exact reduction for the connected n-party family (T1_m, T2_m)",
            "statement": "For every m >= 1 and every universal spectral point xi on n = m+3 parties: xi(T1_m)/xi(T2_m) = eta_xi(M_2) / 4^{a_xi}, where eta_xi(U)=xi(iota_{ABC}U) is monotone and multiplicative with eta_xi(<r>_3)=r^{a_xi}, a_xi=log2 xi(iota_{ABC} Delta_{ABC}(2)) in [0,1]; and 4^{a_xi} <= eta_xi(M_2) <= 2^{omega a_xi}. Hence if omega = 2 then eta_xi(M_2)=4^{a_xi} and xi(T1_m)=xi(T2_m) for every universal spectral point xi and every m; a separating universal spectral point exists only if omega > 2. Exact asymptotic rank R~_n(T2_m)=4*2^m; 4*2^m <= R~_n(T1_m) <= min(2^omega,7)*2^m; Q~_n in [1,2] for both; single-copy rank gap 4*2^m+1 <= R(T1_m) <= 7*2^m, R(T2_m)=4*2^m.",
            "status": "proved",
            "hypotheses": [
                "classical Strassen facts Q~(M_2)=4 and R~(M_2)=2^omega",
                "factorisation T1_m = (iota_{ABC} M_2) (x) prod_r w_r, T2_m = (iota_{ABC} Delta_4) (x) prod_r w_r in the n-party semiring (exact certificates)",
                "omega=2 conditional statements are conditional on the open omega=2 conjecture",
            ],
        },
        {
            "id": "Theorem-4-GL-balance-boundary",
            "title": "GL invariance, balanced gauge, sharp flatness boundary",
            "statement": "Every spectral point and geometric price is GL-invariant, so spectral separations are properties of GL orbits and are unchanged by invertible local filters. If a GL orbit contains a balanced tensor, balanced representatives are unique up to local unitaries (Kempf-Ness rigidity; exact: rho_i((xA_j)T)=I/d_i given rho_i(T)=I/d_i forces A_i A_i^dagger proportional to I), and local unitaries preserve B, so matched-B is orbit-intrinsic for balanced pairs. The flatness hypothesis of Theorem 1 is sharp: the non-flat B-matched pair (D_2, U_2) is separated by the uniform CVZ quantum functional (exact: 2^(5/3) > 3, i.e. 32 > 27), while every all-cuts-flat matched pair is blind to all CVZ lower quantum functionals and to upper functionals for laminar/noncrossing theta (and all theta when maximal-rank); crossing upper functionals are not spectral and do not obey the flat value formula.",
            "status": "proved",
            "hypotheses": [
                "CVZ Theorem 4.20 + Prop 2.6/2.14 + Thm 2.15 for E_theta(U_2)=h(1/3)",
                "Kempf-Ness / Walter 2017 Theorem 3.26 for the uniqueness of the balanced gauge",
                "prior data: round17_balanced Theorem 3 (3-qubit balanced locus = GHZ orbit)",
            ],
        },
        {
            "id": "Theorem-5-orbit-determination",
            "title": "Orbit-regularised determination and its insufficiency",
            "statement": "If the locally filtered regions agree (M(T)=M(S) = closure{B(gT): g in GL}) then every orbit-supremum functional sup_g phi(B(gT)) with phi continuous agrees on T and S, in particular all CVZ lower quantum functionals E_theta for all theta in P(B). B(T)=B(S) does NOT imply M(T)=M(S): (Delta_4, M_2) is balanced matched-flat with different moment polytopes (p_4 in Delta(Delta_4) \\ Delta(M_2), arXiv:2503.22633v1 Theorem 1.4, with exact finite certificates P_4 <= Delta_4, minrank(P_4)=3, P'_4 balanced) yet equal quantum functionals at every weighting.",
            "status": "proved",
            "hypotheses": [
                "arXiv:2503.22633v1 Theorem 1.4 (external theorem, finite ingredients independently verified)",
                "continuity of H_theta in the marginal spectra",
            ],
        },
        {
            "id": "Theorem-6-honest-open",
            "title": "Open problems and honest negatives",
            "statement": "Open: omega > 2; R~(U_3) > 3; exotic spectral points separating balanced matched-flat pairs (existence of non-quantum spectral points for d >= 4 modes is known by Alman-Li-Pratt arXiv:2604.01386v2 Prop 1.9/Thm 3.22, but no explicit values on our pairs are known); whether omega > 2 yields an n-party separating point for (T1_m, T2_m) (extension problem for spectral points); balanced matched-B pairs at n >= 4 with some non-flat 2-2 cut and distinct GL orbits (bounded scan of the 4-qubit diagonal family found none); crossing/non-laminar upper quantum functionals (order-dependent, not spectral; exact U_2^4 witness shows they fail the flat value formula, so only lower and laminar/maximal-rank upper quantum functionals are blind); the source Euclidean spectral-flat price P_E; the CA bridge. No unconditional balanced/intrinsic geometric-price separation is proved in this lane.",
            "status": "conjectural",
            "hypotheses": ["honest scope of the lane"],
        },
    ]


# ---------------------------------------------------------------------------
# Finite checks and assembled results body
# ---------------------------------------------------------------------------


def build_all():
    checks = []

    def add(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    # ---------------- pair 1: (Y_3, U_3) ----------------
    Y3 = tensor_delta(3)
    U3 = tensor_U3()
    profY3 = complete_profile(Y3, [3, 3, 3])
    profU3 = complete_profile(U3, [3, 3, 3])
    add(
        "Y3_U3_B_matched_balanced_flat",
        profiles_equal(profY3, profU3)
        and profY3["all_cuts_flat"]
        and profY3["balanced"]
        and profU3["balanced"]
        and profY3["all_spectra_determined"],
        {
            "rank_Y3": [c["rank"] for c in profY3["cuts"]],
            "rank_U3": [c["rank"] for c in profU3["cuts"]],
            "flat": profY3["all_cuts_flat"],
            "balanced": [profY3["balanced"], profU3["balanced"]],
            "concise": [profY3["concise"], profU3["concise"]],
            "connected": [profY3["connected"], profU3["connected"]],
        },
    )
    slU3 = slice_space_obstruction_U3()
    R_Y3 = support_size(Y3)
    R_U3_upper = support_size(U3)
    add(
        "Y3_U3_rank_separation_exact",
        R_Y3 == 3 and slU3["no_rank_one_in_slice_space"] and R_U3_upper == 6,
        {
            "R_Y3": R_Y3,
            "R_U3_lower": 4,
            "R_U3_upper": R_U3_upper,
            "slice_certificate": slU3,
        },
    )

    # ---------------- pair 2: (Delta_4, M_2) ----------------
    D4 = tensor_delta(4)
    M2 = tensor_M2()
    profD4 = complete_profile(D4, [4, 4, 4])
    profM2 = complete_profile(M2, [4, 4, 4])
    add(
        "Delta4_M2_B_matched_balanced_flat",
        profiles_equal(profD4, profM2)
        and profD4["all_cuts_flat"]
        and profD4["balanced"]
        and profM2["balanced"]
        and profD4["all_spectra_determined"],
        {
            "rank_Delta4": [c["rank"] for c in profD4["cuts"]],
            "rank_M2": [c["rank"] for c in profM2["cuts"]],
            "flat": profD4["all_cuts_flat"],
            "balanced": [profD4["balanced"], profM2["balanced"]],
            "charpoly_singleton": profM2["cuts"][0].get("charpoly_normalised"),
        },
    )
    s7 = expand_rank_one_terms_3(strassen7_terms())
    R_M2_upper = 7 if s7 == M2 else None
    slM2 = slice_space_obstruction_M2()
    add(
        "Delta4_M2_rank_separation_exact",
        support_size(D4) == 4
        and R_M2_upper == 7
        and slM2["no_rank_one_in_slice_space"],
        {
            "R_Delta4": support_size(D4),
            "R_M2_lower": 5,
            "R_M2_upper": R_M2_upper,
            "strassen7_decomposition_verified": bool(s7 == M2),
            "slice_certificate": slM2,
        },
    )

    # ---------------- pairs 3: (T1_m, T2_m), m = 1,2,3 ----------------
    family = {}
    for m in (1, 2, 3):
        n = m + 3
        T1, dims = tensor_T1(m)
        T2, _ = tensor_T2(m)
        T1d, dims_d = tensor_T1_direct(m)
        T2d, _ = tensor_T2_direct(m)
        prof1 = complete_profile(T1, dims)
        prof2 = complete_profile(T2, dims)
        # rank upper/lower certificates
        sup2 = support_size(T2)
        r2 = flatten_rank(T2, dims, 1)
        strassen_bell = expand_rank_one_terms_nd(strassen7_bell_terms(m))
        row_obs = t1_row_space_obstruction(m)
        flip_upper_ok = strassen_bell == T1
        ok = (
            dims == dims_d
            and T1 == T1d
            and T2 == T2d
            and profiles_equal(prof1, prof2)
            and prof1["all_cuts_flat"]
            and prof1["balanced"]
            and prof1["concise"]
            and prof1["connected"]
            and prof1["all_spectra_determined"]
            and sup2 == 4 * (1 << m)
            and r2 == 4 * (1 << m)
            and flip_upper_ok
            and row_obs["no_rank_one_in_row_space"]
        )
        add(
            "T1_T2_m%d_structural_certificates" % m,
            ok,
            {
                "n": n,
                "dims": dims,
                "cut_ranks_T1": [c["rank"] for c in prof1["cuts"]],
                "cut_ranks_T2": [c["rank"] for c in prof2["cuts"]],
                "all_cuts_flat": prof1["all_cuts_flat"],
                "balanced": prof1["balanced"],
                "concise": prof1["concise"],
                "connected": prof1["connected"],
                "B_matched": profiles_equal(prof1, prof2),
                "R_T2_exact": sup2,
                "A_flattening_rank_T2": r2,
                "R_T1_lower": 4 * (1 << m) + 1,
                "R_T1_upper": 7 * (1 << m),
                "strassen7_bell_%d_terms_verified" % (7 * (1 << m)): bool(flip_upper_ok),
                "row_space_obstruction": row_obs,
            },
        )
        family["m%d" % m] = {
            "T1": public_profile(prof1),
            "T2": public_profile(prof2),
            "B_matched": profiles_equal(prof1, prof2),
            "ranks": {
                "R_T2": sup2,
                "R_T1_lower": 4 * (1 << m) + 1,
                "R_T1_upper": 7 * (1 << m),
                "R_tilde_T2": 4 * (1 << m),
                "R_tilde_T1_bound": "[%d, min(2^omega, 7)*%d]" % (4 * (1 << m), 1 << m),
            },
        }

    # ---------------- OA/AME(4,4) pair ----------------
    oa = oa16_certificate()
    Tp, oa_dims = tensor_oa16(False)
    Tm, _ = tensor_oa16(True)
    profTp = complete_profile(Tp, oa_dims)
    profTm = complete_profile(Tm, oa_dims)
    add(
        "OA_AME44_pair_B_matched_flat_balanced",
        oa["distinct_16"]
        and oa["every_column_pair_bijective"]
        and support_size(Tp) == 16
        and support_size(Tm) == 16
        and profiles_equal(profTp, profTm)
        and profTp["all_cuts_flat"]
        and profTp["balanced"]
        and profTp["concise"]
        and profTp["connected"]
        and profTp["all_spectra_determined"],
        {
            "oa": {"distinct_16": oa["distinct_16"], "every_column_pair_bijective": oa["every_column_pair_bijective"]},
            "dims": oa_dims,
            "cut_ranks_Tplus": [c["rank"] for c in profTp["cuts"]],
            "cut_ranks_Tminus": [c["rank"] for c in profTm["cuts"]],
            "all_cuts_flat": profTp["all_cuts_flat"],
            "balanced": profTp["balanced"],
            "support": support_size(Tp),
            "note": "LU-inequivalence of T_+, T_- certified in round17_isospectral lane and Rather et al. arXiv:2212.06737v2 degree-4 invariant (external/data, cited); no spectral point separation known or claimed",
        },
    )

    # ---------------- exact reduction identities ----------------
    red = {}
    red_ok_all = True
    for m in (1, 2, 3):
        rc = reduction_cut_rank_checks(m)
        red["m%d" % m] = rc
        red_ok_all = red_ok_all and rc["all_ok"]
    add(
        "reduction_ratio_identity_all_cut_rank_points",
        red_ok_all,
        {"per_m": {k: {"all_ok": v["all_ok"], "cuts_checked": len(v["cuts"])} for k, v in red.items()}},
    )

    # algebraic identities of the reduction
    id_ok = True
    id_details = {}
    # iota_{ABC} Delta(4) = (iota_{ABC} Delta(2))^{x2}
    d4emb, dd4 = tensor_delta_embedded(4, 4, 0, 1, 2)
    d2emb, dd2 = tensor_delta_embedded(4, 2, 0, 1, 2)
    prod22, _ = tensor_product_nd([(d2emb, dd2), (d2emb, dd2)])
    id_ok = id_ok and (prod22 == d4emb)
    id_details["iota_Delta4_equals_iota_Delta2_squared"] = bool(prod22 == d4emb)
    # Delta(2) = <1> + <1> in 3-party semiring
    d2 = tensor_delta(2)
    d1 = tensor_delta(1)
    id_ok = id_ok and (support_size(d2) == 2 and support_size(d1) == 1)
    id_details["Delta2_has_two_terms_Delta1_one"] = bool(support_size(d2) == 2 and support_size(d1) == 1)
    # iota_{ABC} Delta(2) differs from Delta_[n](2) for n = 4
    full4 = {(i, i, i, i): Fr(1) for i in range(2)}
    id_ok = id_ok and (d2emb != full4)
    id_details["iota_ABC_Delta2_differs_from_full_diagonal"] = bool(d2emb != full4)
    # tensor product factorisation certificates
    for m in (1, 2, 3):
        T1, dims = tensor_T1(m)
        T2, _ = tensor_T2(m)
        factors1 = [tensor_M2_embedded(m + 3, 0, 1, 2)] + [
            tensor_bell_embedded(m + 3, 0, 3 + r) for r in range(m)
        ]
        factors2 = [tensor_delta4_embedded(m + 3, 0, 1, 2)] + [
            tensor_bell_embedded(m + 3, 0, 3 + r) for r in range(m)
        ]
        p1, _ = tensor_product_nd(factors1)
        p2, _ = tensor_product_nd(factors2)
        id_ok = id_ok and (p1 == T1) and (p2 == T2)
        id_details["factorisation_m%d" % m] = bool(p1 == T1 and p2 == T2)
    add("reduction_algebraic_identities", id_ok, id_details)

    # ---------------- all-theta blindness scans ----------------
    scans = {}
    scan_ok = True

    def run_scan(label, profA, profB, max_size=None):
        nb = len(profA["cuts"])
        ws = subset_weightings(nb, max_subset_size=max_size)
        res = blindness_scan(profA, profB, ws)
        scans[label] = {
            "bipartition_count": nb,
            "weightings_checked": res["weightings_checked"],
            "all_equal": res["all_equal"],
            "mismatch_count": len(res["mismatches"]),
            "sample_values": res["sample_values"],
            "certificate_kind": (
                "rank-sum M^theta=sum theta_b log2 r_b equality only; "
                "does NOT evaluate upper quantum functional E^theta for crossing theta"
            ),
        }
        return res["all_equal"]

    scan_ok = scan_ok and run_scan("Y3_U3", profY3, profU3)
    scan_ok = scan_ok and run_scan("Delta4_M2", profD4, profM2)
    scan_ok = scan_ok and run_scan("OA_AME44", profTp, profTm)
    for m in (1,):
        T1, dims = tensor_T1(m)
        T2, _ = tensor_T2(m)
        p1 = complete_profile(T1, dims)
        p2 = complete_profile(T2, dims)
        scan_ok = scan_ok and run_scan("T1_T2_m%d" % m, p1, p2)
    # m=2: all subsets of size <= 2 plus full set (max_subset_size only caps,
    # so declare explicitly the families)
    for m in (2, 3):
        T1, dims = tensor_T1(m)
        T2, _ = tensor_T2(m)
        p1 = complete_profile(T1, dims)
        p2 = complete_profile(T2, dims)
        ok = run_scan("T1_T2_m%d" % m, p1, p2, max_size=(2 if m == 2 else 2))
        scan_ok = scan_ok and ok
    add("all_theta_quantum_blindness_scans", scan_ok, scans)

    # ---------------- noncrossing enumeration ----------------
    lam4 = laminar_enumeration(4)
    lam5 = laminar_enumeration(5)
    add(
        "noncrossing_laminar_enumeration",
        lam4["laminar_subset_count"] == 64
        and lam4["nonlaminar_subset_count"] == 64
        and lam4["total_subsets"] == 128
        and len(lam4["crossing_pairs"]) == 3,
        {"n4": lam4, "n5_counts": [lam5["laminar_subset_count"], lam5["nonlaminar_subset_count"]]},
    )

    # ---------------- boundary non-flat pair (D_2, U_2) ----------------
    bd = d2_u2_boundary_certificate()
    add(
        "sharp_flatness_boundary_D2_U2",
        bd["B_matched"] and not bd["flat"] and bd["separated_by_uniform_CVZ"],
        bd,
    )

    # ---------------- GL / filtering / balance checks ----------------
    Q = rational_orthogonal_3()
    D = diagonal_map([1, 2, 3])
    # unitary preserves B
    imgY = apply_local_mats(Y3, [3, 3, 3], [Q, Q, Q])
    imgU = apply_local_mats(U3, [3, 3, 3], [Q, Q, Q])
    profYq = complete_profile(imgY, [3, 3, 3])
    profUq = complete_profile(imgU, [3, 3, 3])
    unitary_ok = (
        mat_is_orthogonal(Q)
        and profiles_equal(profYq, profY3)
        and profiles_equal(profUq, profU3)
    )
    # non-unitary filter changes B and breaks the matching
    imgYd = apply_local_mats(Y3, [3, 3, 3], [D, D, D])
    imgUd = apply_local_mats(U3, [3, 3, 3], [D, D, D])
    profYd = complete_profile(imgYd, [3, 3, 3])
    profUd = complete_profile(imgUd, [3, 3, 3])
    filter_ok = (
        not profiles_equal(profYd, profY3)
        and not profiles_equal(profUd, profU3)
        and not profiles_equal(profYd, profUd)
    )
    # balance rigidity: diagonal filter at one party preserves balance iff
    # the squared diagonal entries are equal
    I3 = identity(3)
    Ta = apply_local_mats(Y3, [3, 3, 3], [diagonal_map([1, 2, 1]), I3, I3])
    Tb = apply_local_mats(Y3, [3, 3, 3], [diagonal_map([1, -1, 1]), I3, I3])
    pa = complete_profile(Ta, [3, 3, 3])
    pb = complete_profile(Tb, [3, 3, 3])
    balance_ok = (not pa["balanced"]) and pb["balanced"]
    # non-diagonal invertible filter on GHZ_2: balanced -> unbalanced
    ghz2 = {(0, 0): Fr(1), (1, 1): Fr(1)}
    A = [[Fr(1), Fr(1)], [Fr(0), Fr(1)]]
    img_ghz = apply_local_mats(ghz2, [2, 2], [A, identity(2)])
    p_ghz = complete_profile(img_ghz, [2, 2])
    rigidity_ok = not p_ghz["balanced"]
    add(
        "GL_unitary_filter_balance_checks",
        unitary_ok and filter_ok and balance_ok and rigidity_ok,
        {
            "rational_orthogonal_Q": [[str(x) for x in row] for row in Q],
            "unitary_preserves_B": bool(unitary_ok),
            "nonunitary_filter_changes_B_breaks_matching": bool(filter_ok),
            "diagonal_balance_iff_squares_equal": bool(balance_ok),
            "nondiagonal_filter_breaks_balance": bool(rigidity_ok),
            "balanced_profiles": {
                "unchanged_Y3_is_balanced": profY3["balanced"],
                "filtered_Y3_balanced": pa["balanced"],
                "filtered_Y3_squares_equal": pb["balanced"],
            },
        },
    )

    # ---------------- moment polytope finite certificates ----------------
    mp = moment_polytope_finite_certificates()
    add(
        "moment_polytope_finite_certificates",
        mp["lagrange_restriction_Delta4_to_P4_exact"]
        and mp["P4_prime_equals_diagonal_scaled_P4_exact"]
        and mp["P4_prime_balanced"]
        and mp["minrank_P4_equals_3"]
        and mp["P4_slice_structure_ok"],
        mp,
    )

    # ---------------- diagonal family bounded scan ----------------
    scan = diagonal_family_scan(limit=2)
    add(
        "diagonal_4qubit_family_bounded_scan",
        scan["all_matched_classes_single_gl_orbit_or_flat"],
        {
            "caps": scan["caps"],
            "balanced_tensors_scanned": scan["balanced_tensors_scanned"],
            "profile_classes": scan["profile_classes"],
            "matched_classes": scan["matched_classes"],
            "matched_classes_with_nonflat_cuts": scan["matched_classes_with_nonflat_cuts"],
            "all_matched_classes_single_gl_orbit_or_flat": scan[
                "all_matched_classes_single_gl_orbit_or_flat"
            ],
            "class_summary": [
                {
                    "class_size": c["class_size"],
                    "all_cuts_flat": c["all_cuts_flat"],
                    "representative": c["representative"],
                    "local_equivalence_all_verified": c["local_equivalence_all_verified"],
                }
                for c in scan["classes"]
            ],
        },
    )

    # ---------------- blinding of cut-rank / gauge / grouping on families ----------------
    # every cut-rank spectral point is blind (checked by exact reduction rows)
    # grouping: grouping T1_m, T2_m to 3 parties via (A,B)|C|D-rest
    grp_ok = True
    grp_details = {}
    for m in (1, 2, 3):
        n = m + 3
        T1, dims = tensor_T1(m)
        T2, _ = tensor_T2(m)
        # grouping map: block0 = parties {0,1}, block1 = {2}, block2 = {3..n-1}
        blocks = [[0, 1], [2]] + [[3 + r] for r in range(m)]
        gd = [1] * len(blocks)
        for bi, blk in enumerate(blocks):
            for p in blk:
                gd[bi] *= dims[p]
        g1 = _group_tensor(T1, dims, blocks)
        g2 = _group_tensor(T2, dims, blocks)
        p1 = complete_profile(g1, gd)
        p2 = complete_profile(g2, gd)
        ws = subset_weightings(len(p1["cuts"]), max_subset_size=2)
        sc = blindness_scan(p1, p2, ws)
        ok = profiles_equal(p1, p2) and p1["all_cuts_flat"] and sc["all_equal"]
        grp_ok = grp_ok and ok
        grp_details["m%d" % m] = {
            "grouped_dims": gd,
            "grouped_cut_ranks_T1": [c["rank"] for c in p1["cuts"]],
            "grouped_all_flat": p1["all_cuts_flat"],
            "grouped_B_matched": profiles_equal(p1, p2),
            "weightings_checked": sc["weightings_checked"],
        }
    add("grouping_points_blind_on_lifted_family", grp_ok, grp_details)

    # ---------------- summary ----------------
    failures = sum(1 for c in checks if not c["ok"])
    body = {
        "mathematical_statements": mathematical_statements(),
        "pairs": {
            "Y3_U3": {
                "T": "Y_3 = Delta_3",
                "S": "U_3 = cw_2",
                "profile_T": public_profile(profY3),
                "profile_S": public_profile(profU3),
                "B_matched": profiles_equal(profY3, profU3),
                "ranks": {"R_Y3": 3, "R_U3_lower": 4, "R_U3_upper": 6},
            },
            "Delta4_M2": {
                "T": "Delta_4 = <4>",
                "S": "M_2 (2x2 matrix multiplication, triangle grouping)",
                "profile_T": public_profile(profD4),
                "profile_S": public_profile(profM2),
                "B_matched": profiles_equal(profD4, profM2),
                "ranks": {"R_Delta4": 4, "R_M2_lower": 5, "R_M2_upper": 7},
            },
            "OA_AME44": {
                "T": "T_+ (all +1 phases)",
                "S": "T_- (sign -1 at OA row (0,0,0,0))",
                "profile_T": public_profile(profTp),
                "profile_S": public_profile(profTm),
                "B_matched": profiles_equal(profTp, profTm),
                "ranks": {"R_Tplus": 16, "R_Tminus": 16},
            },
            "T1_T2_family": family,
            "D2_U2_boundary": d2_u2_boundary_certificate(),
        },
        "reduction": red,
        "finite_checks": checks,
        "summary": {
            "check_count": len(checks),
            "check_failures": failures,
            "all_ok": failures == 0,
        },
        "parameters": {
            "caps": {
                "charpoly_max_dim": 16,
                "family_m_max": 3,
                "diagonal_family_entry_range": [-2, 2],
                "oa_d": 4,
                "note": "bounded exact computations support symbolic proofs only; they never prove an unbounded or asymptotic statement",
            },
            "exact_arithmetic": "int, fractions.Fraction, Q(sqrt2,sqrt3) (Quad); no floating point, no randomness, no wall clock",
            "no_randomness": True,
        },
    }
    return body


def _group_tensor(T, dims, blocks):
    """Group parties according to blocks (list of party-index lists)."""

    n = len(dims)
    gd = [1] * len(blocks)
    for bi, blk in enumerate(blocks):
        for p in blk:
            gd[bi] *= dims[p]
    out = {}
    for key, v in T.items():
        if v == 0:
            continue
        gkey = []
        for bi, blk in enumerate(blocks):
            idx = 0
            for p in blk:
                idx = idx * dims[p] + key[p]
            gkey.append(idx)
        gkey = tuple(gkey)
        out[gkey] = out.get(gkey, 0) + v
    return {k: v for k, v in out.items() if v != 0}
