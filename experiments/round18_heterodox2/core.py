"""Exact arithmetic core for Round-18 lane ``round18_heterodox2``.

Standing independent heterodox audit, wave 2.  Owned paths:
``experiments/round18_heterodox2/**`` and
``tests/test_round18_heterodox2.py``.

All central arithmetic is exact: Python ``int``, ``fractions.Fraction``,
finite-field arithmetic over GF(3)/GF(5), exact multivariate integer
polynomials, GF(2) cyclic polynomials, exact integer Gaussian elimination and
the Gaussian-rational field ``Q(i)`` (pairs of ``Fraction``).  No floating
point, randomness, wall clock, third-party library or sibling-lane import is
used.  Committed sibling lanes are never imported; their artifacts are read as
text/JSON/TSV only by the runner for hashing and reconciliation.  Bounded
finite computations certify finite facts only and have declared caps.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, permutations, product
from math import gcd


# ===========================================================================
# exact linear algebra over Q
# ===========================================================================


def mat_mul(A, B):
    n = len(A)
    m = len(B)
    p = len(B[0])
    return [[sum(A[i][k] * B[k][j] for k in range(m)) for j in range(p)]
            for i in range(n)]


def transpose(A):
    return [list(r) for r in zip(*A)]


def eye(n):
    return [[1 if i == j else 0 for j in range(n)] for i in range(n)]


def det_fraction(A):
    n = len(A)
    M = [[Fraction(x) for x in row] for row in A]
    d = Fraction(1)
    for c in range(n):
        piv = None
        for r in range(c, n):
            if M[r][c] != 0:
                piv = r
                break
        if piv is None:
            return Fraction(0)
        if piv != c:
            M[c], M[piv] = M[piv], M[c]
            d = -d
        pv = M[c][c]
        d *= pv
        for r in range(c + 1, n):
            if M[r][c] != 0:
                fac = M[r][c] / pv
                for j in range(c, n):
                    M[r][j] -= fac * M[c][j]
    return d


def rank_fraction(A):
    if not A:
        return 0
    M = [[Fraction(x) for x in row] for row in A]
    rows = len(M)
    cols = len(M[0])
    r = 0
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        for i in range(rows):
            if i != r and M[i][c] != 0:
                fac = M[i][c] / pv
                for j in range(c, cols):
                    M[i][j] -= fac * M[r][j]
        r += 1
        if r == rows:
            break
    return r


def inv_fraction(A):
    n = len(A)
    M = [[Fraction(A[i][j]) for j in range(n)] +
         [Fraction(1 if i == j else 0) for j in range(n)] for i in range(n)]
    for c in range(n):
        piv = None
        for r in range(c, n):
            if M[r][c] != 0:
                piv = r
                break
        if piv is None:
            raise ValueError("singular matrix")
        M[c], M[piv] = M[piv], M[c]
        pv = M[c][c]
        M[c] = [x / pv for x in M[c]]
        for r in range(n):
            if r != c and M[r][c] != 0:
                fac = M[r][c]
                M[r] = [M[r][j] - fac * M[c][j] for j in range(2 * n)]
    return [row[n:] for row in M]


def rref_basis(vectors):
    """Exact RREF basis with pivot columns; vectors are flat lists."""
    basis = []
    piv = []
    for v in vectors:
        w = [Fraction(x) for x in v]
        for b, pc in zip(basis, piv):
            f = w[pc]
            if f != 0:
                w = [w[k] - f * b[k] for k in range(len(w))]
        pc = next((k for k in range(len(w)) if w[k] != 0), None)
        if pc is not None:
            pv = w[pc]
            w = [x / pv for x in w]
            basis.append(w)
            piv.append(pc)
    return basis, piv


def in_span(basis, piv, v):
    w = [Fraction(x) for x in v]
    for b, pc in zip(basis, piv):
        f = w[pc]
        if f != 0:
            w = [w[k] - f * b[k] for k in range(len(w))]
    return all(x == 0 for x in w)


def solve_linear_fraction(A, b):
    """One solution of A x = b over Q; None if inconsistent."""
    n = len(A)
    m = len(A[0])
    M = [[Fraction(A[i][j]) for j in range(m)] + [Fraction(b[i])]
         for i in range(n)]
    r = 0
    piv = []
    for c in range(m):
        pivrow = None
        for i in range(r, n):
            if M[i][c] != 0:
                pivrow = i
                break
        if pivrow is None:
            continue
        M[r], M[pivrow] = M[pivrow], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(n):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [M[i][j] - f * M[r][j] for j in range(m + 1)]
        piv.append(c)
        r += 1
        if r == n:
            break
    for i in range(r, n):
        if M[i][m] != 0:
            return None
    x = [Fraction(0)] * m
    for i, c in enumerate(piv):
        x[c] = M[i][m]
    return x


def kronecker(A, B):
    na, ma = len(A), len(A[0])
    nb, mb = len(B), len(B[0])
    return [[A[i // nb][j // mb] * B[i % nb][j % mb]
             for j in range(ma * mb)] for i in range(na * nb)]


def flatten(vec, n):
    return [vec[i * n + j] for i in range(n) for j in range(n)]


def unflatten(vec, n):
    return [[vec[i * n + j] for j in range(n)] for i in range(n)]


# ===========================================================================
# exact GF(p) linear algebra
# ===========================================================================


def mat_mul_mod(A, B, p):
    n, m, q = len(A), len(B), len(B[0])
    return [[sum(A[i][k] * B[k][j] for k in range(m)) % p
             for j in range(q)] for i in range(n)]


def transpose_mod(A):
    return [list(r) for r in zip(*A)]


def rank_mod_p(A, p):
    if not A:
        return 0
    M = [[x % p for x in row] for row in A]
    rows, cols = len(M), len(M[0])
    r = 0
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if M[i][c] % p:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        inv = pow(M[r][c] % p, -1, p)
        M[r] = [(x * inv) % p for x in M[r]]
        for i in range(rows):
            if i != r and M[i][c] % p:
                f = M[i][c] % p
                M[i] = [(M[i][j] - f * M[r][j]) % p for j in range(cols)]
        r += 1
        if r == rows:
            break
    return r


def norm_proj_mod(v, p):
    for x in v:
        if x % p:
            inv = pow(x % p, -1, p)
            return tuple((y * inv) % p for y in v)
    return None


# ===========================================================================
# exact Q(i) arithmetic (Gaussian rationals)
# ===========================================================================


class QI(object):
    __slots__ = ("a", "b")

    def __init__(self, a, b=0):
        self.a = Fraction(a)
        self.b = Fraction(b)

    def __add__(self, o):
        o = o if isinstance(o, QI) else QI(o)
        return QI(self.a + o.a, self.b + o.b)

    def __sub__(self, o):
        o = o if isinstance(o, QI) else QI(o)
        return QI(self.a - o.a, self.b - o.b)

    def __neg__(self):
        return QI(-self.a, -self.b)

    def __mul__(self, o):
        o = o if isinstance(o, QI) else QI(o)
        return QI(self.a * o.a - self.b * o.b,
                  self.a * o.b + self.b * o.a)

    def __truediv__(self, o):
        o = o if isinstance(o, QI) else QI(o)
        den = o.a * o.a + o.b * o.b
        return QI((self.a * o.a + self.b * o.b) / den,
                  (self.b * o.a - self.a * o.b) / den)

    def __eq__(self, o):
        o = o if isinstance(o, QI) else QI(o)
        return self.a == o.a and self.b == o.b

    def __repr__(self):
        return "(%s+%si)" % (self.a, self.b)


def det2_qi(M):
    return M[0][0] * M[1][1] - M[0][1] * M[1][0]


def solve_linear_qi(A, b):
    n = len(A)
    m = len(A[0])
    M = [[A[i][j] if isinstance(A[i][j], QI) else QI(A[i][j])
          for j in range(m)] + [b[i] if isinstance(b[i], QI) else QI(b[i])]
         for i in range(n)]
    r = 0
    piv = []
    for c in range(m):
        pivrow = None
        for i in range(r, n):
            if M[i][c] != QI(0):
                pivrow = i
                break
        if pivrow is None:
            continue
        M[r], M[pivrow] = M[pivrow], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(n):
            if i != r and M[i][c] != QI(0):
                f = M[i][c]
                M[i] = [M[i][j] - f * M[r][j] for j in range(m + 1)]
        piv.append(c)
        r += 1
        if r == n:
            break
    for i in range(r, n):
        if M[i][m] != QI(0):
            return None
    x = [QI(0)] * m
    for i, c in enumerate(piv):
        x[c] = M[i][m]
    return x


# ===========================================================================
# exact multivariate integer polynomials in 4 variables
# ===========================================================================


def poly_add(a, b):
    r = dict(a)
    for k, v in b.items():
        nv = r.get(k, 0) + v
        if nv:
            r[k] = nv
        else:
            r.pop(k, None)
    return r


def poly_mul(a, b):
    r = {}
    for ka, va in a.items():
        for kb, vb in b.items():
            k = tuple(ka[i] + kb[i] for i in range(4))
            nv = r.get(k, 0) + va * vb
            if nv:
                r[k] = nv
            else:
                r.pop(k, None)
    return r


def poly_const(c):
    return {(0, 0, 0, 0): c} if c else {}


def poly_var(i):
    e = [0, 0, 0, 0]
    e[i] = 1
    return {tuple(e): 1}


def poly_det(M):
    n = len(M)
    tot = {}
    for perm in permutations(range(n)):
        inv = sum(1 for i in range(n) for j in range(i + 1, n)
                  if perm[i] > perm[j])
        sgn = -1 if inv % 2 else 1
        prod = poly_const(1)
        for i in range(n):
            prod = poly_mul(prod, M[i][perm[i]])
        tot = poly_add(tot, {k: sgn * v for k, v in prod.items()})
    return tot


# ===========================================================================
# GF(2) cyclic polynomials and CA helpers
# ===========================================================================


def gf2_mul(a, b, n):
    r = [0] * n
    for i in range(n):
        if (a >> i) & 1:
            for j in range(n):
                if (b >> j) & 1:
                    r[(i + j) % n] ^= 1
    return sum(r[e] << e for e in range(n))


def gf2_support(mask, n):
    return [e for e in range(n) if (mask >> e) & 1]


def signed_radius(offsets, n):
    if not offsets:
        return 0
    return max(min(e % n, (n - e % n) % n) for e in offsets)


def rule150_mask(n):
    return (1 << 0) | (1 << 1) | (1 << (n - 1))


def gf2_inverse(pmask, n):
    p = [(pmask >> e) & 1 for e in range(n)]
    A = [[0] * (n + 1) for _ in range(n)]
    for i in range(n):
        for e in range(n):
            A[i][(i + e) % n] = p[e]
        A[i][n] = 1 if i == 0 else 0
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, n):
            if A[i][c]:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        for i in range(n):
            if i != r and A[i][c]:
                A[i] = [x ^ y for x, y in zip(A[i], A[r])]
        r += 1
    sol = [0] * n
    for i in range(n):
        if A[i][n]:
            c = next(j for j in range(n) if A[i][j])
            sol[c] = 1
    q = sum(sol[e] << e for e in range(n))
    if gf2_mul(pmask, q, n) != 1:
        raise ValueError("not invertible")
    return q, sol


# ===========================================================================
# Pauli / cocycle helpers
# ===========================================================================


def omega(a, b):
    return -1 if ((((a >> 1) & 1) & (b & 1))) else 1


PAULI = {
    "I": [[1, 0], [0, 1]],
    "X": [[0, 1], [1, 0]],
    "Z": [[1, 0], [0, -1]],
    "XZ": [[0, -1], [1, 0]],
}
PAULI_LIST = [PAULI["I"], PAULI["X"], PAULI["Z"], PAULI["XZ"]]
EPS = [1, 1, 1, -1]


def pauli_H(h):
    """Dual-basis map H(h)=sum_c h_c P_c/(2 eps_c) over Q(i)."""
    M = [[QI(0), QI(0)], [QI(0), QI(0)]]
    for c in range(4):
        coef = h[c] / QI(2 * EPS[c])
        for i in range(2):
            for j in range(2):
                M[i][j] = M[i][j] + coef * QI(PAULI_LIST[c][i][j])
    return M


def tensor_support_profile(T, dims, masks):
    """Exact Q-ranks of flattenings for the given masks."""
    k = len(dims)
    out = {}
    for mask in masks:
        left = [i for i in range(k) if (mask >> i) & 1]
        right = [i for i in range(k) if not ((mask >> i) & 1)]
        rowkeys = sorted({tuple(key[i] for i in left) for key in T})
        colkeys = sorted({tuple(key[i] for i in right) for key in T})
        ri = {v: i for i, v in enumerate(rowkeys)}
        ci = {v: i for i, v in enumerate(colkeys)}
        M = [[0] * len(colkeys) for _ in rowkeys]
        for key, v in T.items():
            M[ri[tuple(key[i] for i in left)]][
                ci[tuple(key[i] for i in right)]] += v
        out[mask] = rank_fraction(M)
    return out


def singleton_marginal(T, dims, party):
    """Unnormalised reduced Gram on party ``party``."""
    others = [i for i in range(len(dims)) if i != party]
    basis = sorted({key[party] for key in T})
    idx = {v: i for i, v in enumerate(basis)}
    R = [[0] * len(basis) for _ in basis]
    groups = defaultdict(list)
    for key, v in T.items():
        groups[tuple(key[i] for i in others)].append((key[party], v))
    for key, lst in groups.items():
        for p1, v1 in lst:
            for p2, v2 in lst:
                R[idx[p1]][idx[p2]] += v1 * v2
    return basis, R


# ===========================================================================
# report 1: slice-space normal forms (three sibling lanes)
# ===========================================================================


def pauli_slice_matrices():
    """S_c[a][b] = omega(a,b) if a^b=c (q2_proof / q2_adv convention)."""
    S = []
    for c in range(4):
        M = [[0] * 4 for _ in range(4)]
        for a in range(4):
            b = a ^ c
            M[a][b] = omega(a, b)
        S.append(M)
    return S


def geom_slice_matrices():
    """M_a[b][c] = omega(a,b) if c=a^b (geometry_compression convention)."""
    Mlist = []
    for a in range(4):
        M = [[0] * 4 for _ in range(4)]
        for b in range(4):
            c = a ^ b
            M[b][c] = omega(a, b)
        Mlist.append(M)
    return Mlist


def slice_normal_form_report():
    S = pauli_slice_matrices()
    CZ = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, -1]]
    I2 = eye(2)
    Z = PAULI["Z"]
    X = PAULI["X"]
    ZX = mat_mul(Z, X)
    Xc = [I2, Z, X, ZX]  # q2_proof order phi(e_1)=Z, phi(e_2)=X, phi(e_3)=ZX
    Q0 = [[1, 0, 0, 1], [1, 0, 0, -1], [0, 1, 1, 0], [0, 1, -1, 0]]
    Q1s = [[1, 0, 0, 1], [1, 0, 0, -1], [0, 1, 1, 0], [0, -1, 1, 0]]
    q0_identity = []
    for c in range(4):
        lhs = mat_mul(mat_mul(transpose(Q0), S[c]), Q1s)
        rhs = [[2 * v for v in row] for row in kronecker(Xc[c], I2)]
        q0_identity.append(lhs == rhs)
    # q2_adv structures
    W = [mat_mul(M, CZ) for M in S]
    Wbasis = [kronecker(I2, I2), kronecker(I2, X),
              kronecker(X, Z), kronecker(X, ZX)]
    wbasis_flat = [[Wb[i][j] for i in range(4) for j in range(4)]
                   for Wb in Wbasis]
    bW, pW = rref_basis(wbasis_flat)
    w_in_span = [in_span(bW, pW, [M[i][j] for i in range(4) for j in range(4)])
                 for M in W]
    K = [[-1, 1, -1, -1], [0, 1, 0, -1], [1, -1, -1, -1], [1, 0, -1, 0]]
    XZ = PAULI["XZ"]
    Tbasis = [kronecker(I2, I2), kronecker(X, I2),
              kronecker(Z, I2), kronecker(XZ, I2)]
    K_mapping = []
    for i in range(4):
        lhs = mat_mul(K, W[i])
        hit = None
        for j in range(4):
            if lhs == mat_mul(Tbasis[j], K):
                hit = j
        K_mapping.append(hit)
    # geometry_compression conjugator
    P = [[1, 0, 0, 1], [1, 0, 0, -1], [0, 1, 1, 0], [0, -1, 1, 0]]
    Pi = inv_fraction(P)
    GeoM = geom_slice_matrices()
    rho_mats = [I2, [[1, 0], [0, -1]], [[0, 1], [1, 0]], [[0, -1], [1, 0]]]
    geom_identity = []
    for a in range(4):
        lhs = mat_mul(mat_mul(Pi, GeoM[a]), P)
        rhs = kronecker(I2, rho_mats[a])
        geom_identity.append(lhs == rhs)
    same_space = []
    bS, pS = rref_basis([[S[c][i][j] for i in range(4) for j in range(4)]
                         for c in range(4)])
    for M in GeoM:
        same_space.append(in_span(bS, pS,
                                  [M[i][j] for i in range(4) for j in range(4)]))
    return {
        "S_dets": [str(det_fraction(M)) for M in S],
        "Q0_det": str(det_fraction(Q0)),
        "Q1s_det": str(det_fraction(Q1s)),
        "q2_proof_identity_Q0T_S_Q1s_eq_2_Xc_tensor_I2":
            all(q0_identity),
        "q2_adv_W_in_span_I_I_I_X_X_Z_X_XZ": all(w_in_span),
        "K_det": str(det_fraction(K)),
        "q2_adv_K_W_i_eq_T_index_K": K_mapping,
        "q2_adv_K_mapping_all_hit": all(x is not None for x in K_mapping),
        "P_det": str(det_fraction(P)),
        "geom_identity_Pinv_M_a_P_eq_I2_tensor_rho_a": all(geom_identity),
        "geom_slice_space_eq_pauli_slice_space": all(same_space),
        "slice_space_basis_note": "q2_proof/q2_adv slice space V=span{S_c} and geometry_compression A-slice space W=span{M_a}=span{S_c CZ} are distinct 4-dim subspaces of M_4, each left-right equivalent to M_2 tensor I_2; literal equality across conventions is false",
        "all_normal_form_identities": bool(
            all(q0_identity) and all(w_in_span) and
            all(x is not None for x in K_mapping) and all(geom_identity)),
    }


# ===========================================================================
# report 2: determinant polynomial, rank spectrum, Case-A pattterns
# ===========================================================================


def determinant_polynomial_report():
    c0, c1, c2, c3 = [poly_var(i) for i in range(4)]
    Delta = poly_add(
        poly_add(poly_mul(c0, c0),
                 {k: -v for k, v in poly_mul(c1, c1).items()}),
        poly_add({k: -v for k, v in poly_mul(c2, c2).items()},
                 poly_mul(c3, c3)))
    X = [[poly_add(c0, c1),
          poly_add(c2, {k: -v for k, v in c3.items()})],
         [poly_add(c2, c3),
          poly_add(c0, {k: -v for k, v in c1.items()})]]
    B = [[{} for _ in range(4)] for _ in range(4)]
    for i in range(2):
        for j in range(2):
            for k in range(2):
                for l in range(2):
                    B[2 * i + k][2 * j + l] = X[k][l] if i == j else {}
    dB = poly_det(B)
    D2 = poly_mul(Delta, Delta)
    # parametrised S_c matrices
    S = pauli_slice_matrices()
    c = [c0, c1, c2, c3]
    Mat = [[{} for _ in range(4)] for _ in range(4)]
    for i in range(4):
        for j in range(4):
            acc = {}
            for t in range(4):
                if S[t][i][j]:
                    acc = poly_add(
                        acc, {k: v * S[t][i][j] for k, v in c[t].items()})
            Mat[i][j] = acc
    dS = poly_det(Mat)
    negD2 = {k: -v for k, v in D2.items()}
    return {
        "det_I2_tensor_X_eq_Delta_squared": dB == D2,
        "det_I2_tensor_X_terms": len(dB),
        "Delta_terms": len(Delta),
        "det_sum_c_S_eq_minus_Delta_squared": dS == negD2,
        "det_sum_c_S_terms": len(dS),
        "rank_spectrum_theorem":
            "nonzero elements of W_pauli=~I2 tensor M2 have rank 2 or 4; "
            "rank 1 and rank 3 do not occur (rank(I2 tensor X)=2 rank(X))",
    }


def gf_rank_distribution_report():
    def counts(p):
        out = Counter()
        for co in product(range(p), repeat=4):
            c0, c1, c2, c3 = co
            X = [[(c0 + c1) % p, (c2 - c3) % p],
                 [(c2 + c3) % p, (c0 - c1) % p]]
            B = [[0] * 4 for _ in range(4)]
            for i in range(2):
                for k in range(2):
                    for l in range(2):
                        B[2 * i + k][2 * i + l] = X[k][l]
            r = rank_mod_p(B, p)
            out[str(r)] += 1
        return dict(sorted(out.items(), key=lambda kv: int(kv[0])))
    c3 = counts(3)
    c5 = counts(5)
    closed = {
        "formula": "#rank0=1, #rank2=(p-1)(p+1)^2, #rank4=p^4-1-#rank2",
        "p3_matches": c3 == {"0": 1, "2": 32, "4": 48},
        "p5_matches": c5 == {"0": 1, "2": 144, "4": 480},
    }
    return {"gf3": c3, "gf5": c5, "closed_form_check": closed}


def case_A_pattern_report():
    pats = 0
    withzero = 0
    allnonzero = 0
    singleton = 0
    for vals in product([0, 1, 2, 3], repeat=4):
        labs = set(vals) - {0}
        if labs != {1, 2, 3}:
            continue
        pats += 1
        if 0 in vals:
            withzero += 1
        else:
            allnonzero += 1
        cnt = Counter(v for v in vals if v)
        if any(cnt[l] == 1 for l in (1, 2, 3)):
            singleton += 1
    return {
        "valid_patterns": pats,
        "with_zero": withzero,
        "all_nonzero": allnonzero,
        "patterns_with_singleton_label": singleton,
        "all_have_singleton": singleton == pats == 60,
    }


def f2_orthogonality_report():
    vecs = [v for v in product([0, 1], repeat=2) if any(v)]

    def dot(x, y):
        return (x[0] * y[0] + x[1] * y[1]) % 2

    good = 0
    all_cross = 0
    for bs in product(vecs, repeat=3):
        for ds in product(vecs, repeat=3):
            if all(dot(bs[p], ds[q]) == 0
                   for p in range(3) for q in range(3) if p != q):
                good += 1
                if all(dot(bs[p], ds[q]) == 0
                       for p in range(3) for q in range(3)):
                    all_cross += 1
    return {
        "assignments": 729,
        "good_offdiagonal": good,
        "all_cross_zero": all_cross,
        "expected_3_and_3": good == 3 and all_cross == 3,
    }


# ===========================================================================
# report 3: q2_adv 72-case Q(i) coset enumeration and counterexamples
# ===========================================================================


def q2_adv_coset_report():
    roots = {
        (0, 1): [QI(1), QI(-1)],
        (0, 2): [QI(1), QI(-1)],
        (0, 3): [QI(0, 1), QI(0, -1)],
        (1, 2): [QI(0, 1), QI(0, -1)],
        (1, 3): [QI(1), QI(-1)],
        (2, 3): [QI(1), QI(-1)],
    }
    configs = 0
    bad = 0
    counts = Counter()
    for pair in combinations(range(4), 2):
        a, b = pair
        rest = [c for c in range(4) if c not in pair]
        for tv in roots[pair]:
            h_two = [QI(0)] * 4
            h_two[a] = QI(1)
            h_two[b] = tv
            for tblock in range(3):
                for order in permutations(rest):
                    hs = [None, None, None]
                    hs[tblock] = h_two
                    others = [i for i in range(3) if i != tblock]
                    h0 = [QI(0)] * 4
                    h0[order[0]] = QI(1)
                    hs[others[0]] = h0
                    h1 = [QI(0)] * 4
                    h1[order[1]] = QI(1)
                    hs[others[1]] = h1
                    configs += 1
                    Rcoef = [QI(0)] * 4
                    Rcoef[a] = QI(1)
                    Rcoef[b] = -tv
                    allinv = []
                    for pidx in range(3):
                        bvec = [QI(1 if r == pidx else 0) for r in range(3)]
                        x = solve_linear_qi(hs, bvec)
                        D = [[QI(0), QI(0)], [QI(0), QI(0)]]
                        R = [[QI(0), QI(0)], [QI(0), QI(0)]]
                        for c in range(4):
                            for i in range(2):
                                for j in range(2):
                                    D[i][j] = D[i][j] + x[c] * QI(
                                        PAULI_LIST[c][i][j])
                                    R[i][j] = R[i][j] + Rcoef[c] * QI(
                                        PAULI_LIST[c][i][j])
                        dD = det2_qi(D)
                        dDR = det2_qi([[D[i][j] + R[i][j] for j in range(2)]
                                       for i in range(2)])
                        if dD != QI(0) and dDR - dD == QI(0):
                            allinv.append(pidx)
                    key = "%d:%s" % (len(allinv), ",".join(map(str, allinv)))
                    counts[key] += 1
                    if allinv != [i for i in range(3) if i != tblock]:
                        bad += 1
    unused_dets = [str(det_fraction([[int(v) for v in row]
                                     for row in PAULI_LIST[x0]]))
                   for x0 in range(4)]
    return {
        "configurations": configs,
        "bad_configurations": bad,
        "all_invertible_coset_distribution": dict(sorted(counts.items())),
        "unused_coordinate_P_x0_dets": unused_dets,
        "all_singleton_cosets_all_invertible": bad == 0 and configs == 72,
    }


def counterexample_report():
    E01 = [[0, 1], [0, 0]]
    E10 = [[0, 0], [1, 0]]
    E11 = [[0, 0], [0, 1]]
    vecs = [[M[0][0], M[0][1], M[1][0], M[1][1]]
            for M in (E01, E10, E11)]
    span_dim = rank_fraction(vecs)
    # q2_adv C09 singular-basis counterexample
    A0 = [[1, 0], [0, 0]]
    A1 = [[0, 1], [0, 0]]
    A2 = [[0, 0], [1, 0]]
    Asum = [[1, 1], [1, 0]]
    # left-right normalisation formula check with integer matrices
    P = [[1, 2], [0, 1]]
    Q = [[1, 0], [1, 1]]
    R = [[1, 1], [0, 1]]
    I2 = eye(2)
    Xm = [[2, -1], [3, 0]]
    A_t = transpose(P)
    B_t = transpose(Q)
    B_t_inv = inv_fraction(B_t)
    lhs = mat_mul(mat_mul(kronecker(A_t, B_t), kronecker(Xm, I2)),
                  kronecker(R, B_t_inv))
    rhs = kronecker(mat_mul(mat_mul(transpose(P), Xm), R), I2)
    return {
        "rank_one_spanning": {
            "E01_E10_E11_ranks": [rank_fraction(M) for M in (E01, E10, E11)],
            "span_dim": span_dim,
            "all_have_M00_zero": all(M[0][0] == 0 for M in (E01, E10, E11)),
            "refutes_rank_one_spanning_claim": span_dim == 3,
            "traces_E12_vs_E11": [0, 1],
        },
        "singular_basis_counterexample": {
            "ranks": [rank_fraction(A) for A in (A0, A1, A2)],
            "sum_det": str(det_fraction(Asum)),
            "sum_rank": rank_fraction(Asum),
            "refutes_all_individual_singular_inference":
                rank_fraction(Asum) == 2,
        },
        "left_right_normalisation_identity": bool(lhs == rhs),
    }


# ===========================================================================
# report 4: GF(3) compression classification (geometry_compression Thm 2)
# ===========================================================================


def _gf3_projective_lines_4():
    lines = []
    for v in product(range(3), repeat=4):
        nv = norm_proj_mod(v, 3)
        if nv is not None and nv not in lines:
            lines.append(nv)
    return lines


def _gf3_kernel_matrix(k):
    # rows: basis of k^perp in F_3^4; kernel = span(k)
    A = [list(k)]
    pivots = []
    r = 0
    for c in range(4):
        piv = None
        for i in range(r, len(A)):
            if A[i][c] % 3:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = pow(A[r][c] % 3, -1, 3)
        A[r] = [(x * inv) % 3 for x in A[r]]
        pivots.append(c)
        r += 1
    free = [c for c in range(4) if c not in pivots]
    basis = []
    for f in free:
        v = [0] * 4
        v[f] = 1
        for row_i in range(len(pivots) - 1, -1, -1):
            pc = pivots[row_i]
            s = sum(A[row_i][j] * v[j] for j in range(4)) % 3
            v[pc] = (-s * A[row_i][pc]) % 3
        basis.append(v)
    return basis


def _gf3_span_points(mats):
    flat = [[m[i][j] for i in range(3) for j in range(3)] for m in mats]
    basis = []
    piv = []
    for v in flat:
        w = [x % 3 for x in v]
        for b, pc in zip(basis, piv):
            f = w[pc]
            if f:
                w = [(w[k] - f * b[k]) % 3 for k in range(9)]
        pc = next((k for k in range(9) if w[k] % 3), None)
        if pc is not None:
            inv = pow(w[pc], -1, 3)
            w = [(x * inv) % 3 for x in w]
            basis.append(w)
            piv.append(pc)
    pts = set()
    m = len(basis)
    for coeffs in product(range(3), repeat=m):
        if all(c == 0 for c in coeffs):
            continue
        vec = [sum(coeffs[i] * basis[i][k] for i in range(m)) % 3
               for k in range(9)]
        nv = norm_proj_mod(vec, 3)
        if nv is not None:
            pts.add(nv)
    return len(basis), pts


def _gf3_rank1_factors(vec9):
    M = [[vec9[i * 3 + j] for j in range(3)] for i in range(3)]
    if rank_mod_p(M, 3) != 1:
        return None
    u = None
    for j in range(3):
        col = tuple(M[i][j] for i in range(3))
        if any(col):
            u = norm_proj_mod(col, 3)
            break
    if u is None:
        return None
    for i in range(3):
        row = [M[i][j] for j in range(3)]
        v = norm_proj_mod(row, 3)
        if v is not None:
            return (u, v)
    return None


def _has_independent_triple(rank1_list):
    if len(rank1_list) < 3:
        return False
    for a, b, c in combinations(range(len(rank1_list)), 3):
        us = [list(rank1_list[i][0]) for i in (a, b, c)]
        vs = [list(rank1_list[i][1]) for i in (a, b, c)]
        if rank_mod_p(us, 3) == 3 and rank_mod_p(vs, 3) == 3:
            return True
    return False


def _max_batch(rank1_list):
    if _has_independent_triple(rank1_list):
        return 3
    for a, b in combinations(range(len(rank1_list)), 2):
        us = [list(rank1_list[i][0]) for i in (a, b)]
        vs = [list(rank1_list[i][1]) for i in (a, b)]
        if rank_mod_p(us, 3) == 2 and rank_mod_p(vs, 3) == 2:
            return 2
    return 1 if rank1_list else 0


def gf3_compression_report():
    lines = _gf3_projective_lines_4()
    I2 = eye(2)
    E = [[[1, 0], [0, 0]], [[0, 1], [0, 0]],
         [[0, 0], [1, 0]], [[0, 0], [0, 1]]]
    Wbasis = [kronecker(I2, Eij) for Eij in E]
    Pmat = {tuple(k): _gf3_kernel_matrix(k) for k in lines}
    dimhist = Counter()
    batchhist = Counter()
    d3_classes = 0
    for k in lines:
        P = Pmat[tuple(k)]
        Pt = transpose_mod(P)
        for l in lines:
            Q = Pmat[tuple(l)]
            Qt = transpose_mod(Q)
            mats = []
            for Wb in Wbasis:
                M = mat_mul_mod(mat_mul_mod(P, Wb, 3), Qt, 3)
                mats.append(M)
            dim, pts = _gf3_span_points(mats)
            dimhist[str(dim)] += 1
            r1 = []
            for pt in pts:
                fac = _gf3_rank1_factors(pt)
                if fac is not None:
                    r1.append(fac)
            mb = _max_batch(r1)
            batchhist[str(mb)] += 1
            if mb == 3:
                d3_classes += 1
    return {
        "projective_lines": len(lines),
        "rank3_pair_classes": len(lines) * len(lines),
        "image_dimension_histogram": dict(sorted(dimhist.items())),
        "max_independent_diagonal_batch_histogram":
            dict(sorted(batchhist.items())),
        "D3_type_classes": d3_classes,
        "matches_sibling_claims": bool(
            len(lines) == 40 and
            dict(dimhist) == {"3": 64, "4": 1536} and
            dict(batchhist) == {"0": 576, "1": 768, "2": 256} and
            d3_classes == 0),
    }


# ===========================================================================
# report 5: Q(M_2) slice block structure, boxes, rank-one negative control
# ===========================================================================


def matrix_mult_tensor(n):
    T = {}
    for i in range(n):
        for j in range(n):
            for k in range(n):
                T[(n * i + j, n * j + k, n * k + i)] = 1
    return T


def m2_report():
    T = matrix_mult_tensor(2)
    dims = (4, 4, 4)
    S = []
    for a in range(4):
        M = [[0] * 4 for _ in range(4)]
        for (aa, b, c), v in T.items():
            if aa == a:
                M[b][c] += v
        S.append(M)
    # block identity under row permutation (0,2,1,3)
    perm = [0, 2, 1, 3]
    block_ok = True
    for co in product([0, 1, -1, 2], repeat=4):
        if all(x == 0 for x in co):
            continue
        Msum = [[sum(co[t] * S[t][i][j] for t in range(4))
                 for j in range(4)] for i in range(4)]
        Mp = [Msum[perm[i]] for i in range(4)]
        N = [[co[0], co[2]], [co[1], co[3]]]
        block = [[0] * 4 for _ in range(4)]
        for i in range(2):
            for j in range(2):
                block[i][j] = N[i][j]
                block[i + 2][j + 2] = N[i][j]
        if Mp != block:
            block_ok = False
            break
    # nonzero slice ranks {2,4}
    rank_hist = Counter()
    for co in product([-1, 0, 1], repeat=4):
        if all(x == 0 for x in co):
            continue
        Msum = [[sum(co[t] * S[t][i][j] for t in range(4))
                 for j in range(4)] for i in range(4)]
        rank_hist[str(rank_fraction(Msum))] += 1
    # certified box subsets [0,1],[0,3],[0,2]
    A, B, C = [0, 1], [0, 3], [0, 2]
    inside = sorted(k for k in T if k[0] in A and k[1] in B and k[2] in C)
    # exhaustive monomial box search n=1
    opts = []
    for r in range(1, 5):
        for comb in combinations(range(4), r):
            opts.append(comb)
    best = 0
    best_count = 0
    checked = 0
    for fam in product(opts, opts, opts):
        checked += 1
        AA, BB, CC = fam
        if not (len(AA) == len(BB) == len(CC)):
            continue
        r = len(AA)
        ins = [key for key in T
               if key[0] in AA and key[1] in BB and key[2] in CC]
        if len(ins) != r:
            continue
        if (sorted(k[0] for k in ins) != sorted(AA) or
                sorted(k[1] for k in ins) != sorted(BB) or
                sorted(k[2] for k in ins) != sorted(CC)):
            continue
        if r > best:
            best = r
            best_count = 1
        elif r == best:
            best_count += 1
    return {
        "support_size": len(T),
        "support": [list(k) for k in sorted(T)],
        "slice_dets": [str(det_fraction(M)) for M in S],
        "block_identity_under_row_perm_0_2_1_3": block_ok,
        "nonzero_slice_rank_histogram_on_grid": dict(rank_hist),
        "no_rank1_slices": "1" not in rank_hist,
        "box_terms": [list(k) for k in inside],
        "box_is_size_2_matching": len(inside) == 2,
        "monomial_box_search": {
            "checked": checked,
            "max_r": best,
            "count_at_max": best_count,
            "matches_sibling_3375_2_16": bool(
                checked == 3375 and best == 2 and best_count == 16),
        },
        "R_M2_at_least_5_from_slice": "no rank-one slice => 4-term rank "
                                      "decomposition impossible => R>=5",
    }


def negative_control_report():
    P = [[1, 2, -1, 2], [1, -1, 2, -2], [1, 2, 0, 1]]
    Q = [[-2, 0, -1, -1], [-2, 0, -2, -2], [0, 0, -1, 1]]
    I2 = eye(2)
    E = [[[1, 0], [0, 0]], [[0, 1], [0, 0]],
         [[0, 0], [1, 0]], [[0, 0], [0, 1]]]
    Wstd = [kronecker(I2, Eij) for Eij in E]
    mats = [mat_mul(mat_mul(P, W), transpose(Q)) for W in Wstd]
    basis, piv = rref_basis([[M[i][j] for i in range(3) for j in range(3)]
                             for M in mats])
    rank1_count = 0
    rank1_items = []
    for co in product(range(-4, 5), repeat=4):
        if all(x == 0 for x in co):
            continue
        v = [sum(co[t] * mats[t][i][j] for t in range(4))
             for i in range(3) for j in range(3)]
        M = unflatten(v, 3)
        if rank_fraction(M) == 1:
            rank1_count += 1
            if len(rank1_items) < 400:
                rank1_items.append((co, M))
    triple = None
    for idxs in combinations(range(len(rank1_items)), 3):
        Ms = [rank1_items[i][1] for i in idxs]
        vs = [[M[i][j] for i in range(3) for j in range(3)] for M in Ms]
        if rank_fraction(vs) != 3:
            continue
        factors = []
        for M in Ms:
            got = None
            for j in range(3):
                col = [M[i][j] for i in range(3)]
                if any(col):
                    # left factor col, right factor from pivot row
                    for i in range(3):
                        if col[i] != 0:
                            row = [M[i][k] / col[i] for k in range(3)]
                            got = (col, row)
                            break
                if got:
                    break
            factors.append(got)
        if all(f is not None for f in factors):
            us = [f[0] for f in factors]
            vs2 = [f[1] for f in factors]
            if rank_fraction(us) == 2 and rank_fraction(vs2) == 2:
                triple = {
                    "coefficients":
                        [list(rank1_items[i][0]) for i in idxs],
                    "left_factor_rank": rank_fraction(us),
                    "right_factor_rank": rank_fraction(vs2),
                    "matrix_rank_span_dim": 3,
                }
                break
    return {
        "image_dimension": len(basis),
        "grid_rank1_elements_found": rank1_count,
        "triple_with_left_and_right_rank_2_but_no_D3_type": triple,
        "negative_control_certified": bool(len(basis) == 4 and
                                           triple is not None),
    }


# ===========================================================================
# report 6: balance refutation of the A_triv/A_pauli claim
# ===========================================================================


def build_3party_algebra(kind):
    T = {}
    for a in range(4):
        for b in range(4):
            coef = 1 if kind == "trivial" else omega(a, b)
            T[(a, b, a ^ b)] = coef
    return T


def flat_gram_check(T, dims, mask):
    k = len(dims)
    left = [i for i in range(k) if (mask >> i) & 1]
    right = [i for i in range(k) if not ((mask >> i) & 1)]
    rowkeys = sorted({tuple(key[i] for i in left) for key in T})
    colkeys = sorted({tuple(key[i] for i in right) for key in T})
    ri = {v: i for i, v in enumerate(rowkeys)}
    ci = {v: i for i, v in enumerate(colkeys)}
    M = [[0] * len(colkeys) for _ in rowkeys]
    for key, v in T.items():
        M[ri[tuple(key[i] for i in left)]][
            ci[tuple(key[i] for i in right)]] += v
    G = [[sum(M[i][t] * M[j][t] for t in range(len(colkeys)))
          for j in range(len(rowkeys))] for i in range(len(rowkeys))]
    r = rank_fraction(G)
    tr = sum(G[i][i] for i in range(len(rowkeys)))
    flat = True
    if r > 0:
        for i in range(len(rowkeys)):
            for j in range(len(rowkeys)):
                lhs = sum(G[i][t] * G[t][j] for t in range(len(rowkeys)))
                if r * lhs != tr * G[i][j]:
                    flat = False
    return {"rank": r, "trace": tr, "flat": flat}


def balance_refutation_report():
    Atriv = build_3party_algebra("trivial")
    Apaul = build_3party_algebra("pauli")
    out = {}
    for name, T in (("A_triv", Atriv), ("A_pauli", Apaul)):
        bal = []
        for party in range(3):
            basis, R = singleton_marginal(T, (4, 4, 4), party)
            diag = [R[i][i] for i in range(len(basis))]
            off = sum(abs(R[i][j]) for i in range(len(basis))
                      for j in range(len(basis)) if i != j)
            bal.append({
                "party": party,
                "diag": diag,
                "off_abs_sum": off,
                "is_4I": diag == [4, 4, 4, 4] and off == 0,
            })
        S = []
        for val in range(4):
            M = [[0] * 4 for _ in range(4)]
            for (a, b, c), v in T.items():
                if a == val:
                    M[b][c] += v
            S.append(M)
        mn = 99
        for co in product(range(-2, 3), repeat=4):
            if all(x == 0 for x in co):
                continue
            M = [[sum(co[t] * S[t][i][j] for t in range(4))
                  for j in range(4)] for i in range(4)]
            r = rank_fraction(M)
            if r < mn:
                mn = r
        # canonical masks [1,3,5]
        prof = tensor_support_profile(T, (4, 4, 4), [1, 3, 5])
        flat = {str(mask): flat_gram_check(T, (4, 4, 4), mask)
                for mask in (1, 3, 5)}
        out[name] = {
            "balanced_per_party": bal,
            "balanced": all(x["is_4I"] for x in bal),
            "support": len(T),
            "slice_minrank_scan_grid_minus2_to_2": mn,
            "canonical_profile": {str(k): v for k, v in prof.items()},
            "flat_checks": flat,
        }
    # Fourier transform of A_triv with F=H2 tensor H2
    H2 = [[1, 1], [1, -1]]
    F4 = kronecker(H2, H2)
    res = {}
    for (i, j, k), v in Atriv.items():
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    coef = F4[a][i] * F4[b][j] * F4[c][k] * v
                    res[(a, b, c)] = res.get((a, b, c), 0) + coef
    nz = {k: v for k, v in res.items() if v}
    fourier_ok = (len(nz) == 4 and
                  all(nz.get((a, a, a)) == 16 for a in range(4)))
    return {
        "spaces": out,
        "pair_is_balanced_matched_B": bool(
            out["A_triv"]["balanced"] and out["A_pauli"]["balanced"] and
            out["A_triv"]["canonical_profile"] ==
            out["A_pauli"]["canonical_profile"] and
            all(v["flat"] for v in out["A_triv"]["flat_checks"].values()) and
            all(v["flat"] for v in out["A_pauli"]["flat_checks"].values())),
        "canonical_profiles_equal": bool(
            out["A_triv"]["canonical_profile"] ==
            out["A_pauli"]["canonical_profile"]),
        "fourier_A_triv_eq_16_unit4": fourier_ok,
        "fourier_nonzero_entries": len(nz),
        "rank_facts": {
            "R_A_triv": 4,
            "R_A_triv_status": "proved here via GL-equivalence to <4>_3",
            "R_A_pauli": 7,
            "R_A_pauli_status":
                "cited from committed sibling Strassen 7-term certificate; "
                "not recomputed in this lane",
        },
        "refutes_R18COMP_18_A_pauli_not_balanced": bool(
            out["A_pauli"]["balanced"]),
    }


# ===========================================================================
# report 7: CA spacetime all-n formula, layout decimation and cost compare
# ===========================================================================


def ca_all_n_report(cap=60):
    rows = []
    failures = 0
    for n in range(4, cap + 1):
        if n % 3 == 0:
            continue
        pm = rule150_mask(n)
        qm, sol = gf2_inverse(pm, n)
        E = gf2_support(qm, n)
        k = (n - n % 3) // 3
        r = n % 3
        pred_support = sorted(
            e for e in range(n) if e % 3 in ({0, r} if r else {0}))
        rho_q = signed_radius(E, n)
        rho_p = signed_radius(gf2_support(pm, n), n)
        ok = (E == pred_support and len(E) == 2 * k + 1 and
              rho_p == 1 and rho_q == (n - 1) // 2 and
              (qm != pm) == (n >= 5))
        if not ok:
            failures += 1
        rows.append({
            "n": n, "k": k, "r": r, "support_size": len(E),
            "pred_support_size": 2 * k + 1,
            "rho_P": rho_p, "rho_Q": rho_q,
            "floor_half": (n - 1) // 2,
            "distinct": qm != pm,
            "ok": ok,
        })
    return {
        "cap_n": cap,
        "checked_n_count": len(rows),
        "failures": failures,
        "all_ok": failures == 0 and len(rows) == 38,
        "rows_sample": [row for row in rows
                        if row["n"] in (4, 5, 7, 8, 10, 11, 13, 16, 32, 64)
                        or row["n"] in (60, 59)],
    }


def ca_layout_report():
    declared = [5, 7, 8, 10, 11, 13, 16, 32, 64]
    table = []
    formula_ok = True
    count_formula = 0
    for n in range(4, 61):
        if n % 3 == 0:
            continue
        pm = rule150_mask(n)
        qm, _ = gf2_inverse(pm, n)
        E = gf2_support(qm, n)
        k = (n - 1) // 3
        m = k if n % 3 == 1 else k + 1
        if gcd(m, n) != 1:
            formula_ok = False
            continue
        mE = sorted((m * e) % n for e in E)
        ball = sorted(e for e in range(n) if min(e, n - e) <= k)
        if mE != ball:
            formula_ok = False
        count_formula += 1
        if n in declared:
            best = None
            for u in range(1, n):
                if gcd(u, n) == 1:
                    r = signed_radius([(u * e) % n for e in E], n)
                    if best is None or r < best[0]:
                        best = (r, u)
            rhoP = signed_radius(gf2_support(pm, n), n)
            rhoQ = signed_radius(E, n)
            mP = signed_radius([(m * e) % n
                                for e in gf2_support(pm, n)], n)
            mQ = signed_radius([(m * e) % n for e in E], n)
            table.append({
                "n": n,
                "standard_rho_P": rhoP,
                "standard_rho_Q": rhoQ,
                "layout_min_rho_Q_over_units": best[0],
                "argmin_unit": best[1],
                "support_size_Q": len(E),
                "support_lower_bound_k": len(E) // 2,
                "decimated_m": m,
                "decimated_rho_P": mP,
                "decimated_rho_Q": mQ,
                "decimated_gap_abs": abs(mP - mQ),
                "standard_gap": rhoQ - rhoP,
            })
    # supplemental declared n beyond the formula-verification cap (n=64)
    have = {row["n"] for row in table}
    for n in declared:
        if n in have:
            continue
        pm = rule150_mask(n)
        qm, _ = gf2_inverse(pm, n)
        E = gf2_support(qm, n)
        k = (n - 1) // 3
        m = k if n % 3 == 1 else k + 1
        best = None
        for u in range(1, n):
            if gcd(u, n) == 1:
                r = signed_radius([(u * e) % n for e in E], n)
                if best is None or r < best[0]:
                    best = (r, u)
        rhoP = signed_radius(gf2_support(pm, n), n)
        rhoQ = signed_radius(E, n)
        mP = signed_radius([(m * e) % n
                            for e in gf2_support(pm, n)], n)
        mQ = signed_radius([(m * e) % n for e in E], n)
        table.append({
            "n": n,
            "standard_rho_P": rhoP,
            "standard_rho_Q": rhoQ,
            "layout_min_rho_Q_over_units": best[0],
            "argmin_unit": best[1],
            "support_size_Q": len(E),
            "support_lower_bound_k": len(E) // 2,
            "decimated_m": m,
            "decimated_rho_P": mP,
            "decimated_rho_Q": mQ,
            "decimated_gap_abs": abs(mP - mQ),
            "standard_gap": rhoQ - rhoP,
        })
    table.sort(key=lambda row: row["n"])
    # n=5 explicit conjugacy Pi P Pi^-1 = Q with pi(i)=2i mod 5
    n = 5
    pm = rule150_mask(n)
    qm, _ = gf2_inverse(pm, n)
    P5 = [[1 if (((j - i) % n) in gf2_support(pm, n)) else 0
           for j in range(n)] for i in range(n)]
    Q5 = [[1 if (((j - i) % n) in gf2_support(qm, n)) else 0
           for j in range(n)] for i in range(n)]
    perm = [(2 * i) % n for i in range(n)]
    conj = [[P5[perm[i]][perm[j]] for j in range(n)] for i in range(n)]
    # N=2^m tie / diff-one report
    two_m = []
    for mm in range(3, 7):
        N = 2 ** mm
        pmN = rule150_mask(N)
        qmN, _ = gf2_inverse(pmN, N)
        EN = gf2_support(qmN, N)
        k = (N - 1) // 3
        m = k if N % 3 == 1 else k + 1
        mP = signed_radius([(m * e) % N for e in gf2_support(pmN, N)], N)
        mQ = signed_radius([(m * e) % N for e in EN], N)
        two_m.append({
            "two_power_exponent": mm, "N": N, "decimated_m": m,
            "rho_P_under_m": mP, "rho_Q_under_m": mQ,
            "abs_gap": abs(mP - mQ),
            "standard_gap": (N // 2 - 1) - 1,
        })
    return {
        "unit_decimation_theorem_checked_n4_to_60":
            {"count": count_formula, "all_ok": formula_ok},
        "formula": "m = k if n=3k+1; m = k+1 if n=3k+2; then "
                   "m*supp(Q_n) = ball radius k = floor((n-1)/3)",
        "table": table,
        "n5_conjugacy": {
            "perm": perm,
            "Pi_P5_Pi_inv_eq_Q5": conj == Q5,
            "P5_eq_Q5": P5 == Q5,
            "standard_rho_P": 1, "standard_rho_Q": 2,
            "decimated_rho_P": signed_radius(
                [(2 * e) % 5 for e in gf2_support(pm, 5)], 5),
            "decimated_rho_Q": signed_radius(
                [(2 * e) % 5 for e in gf2_support(qm, 5)], 5),
            "note": "cell permutation i->2i swaps P5 and Q5; minimal "
                    "layout-invariant cost is 1 for both",
        },
        "two_power_table": two_m,
    }


def ca_cost_compare_report():
    rows = []
    for n in [5, 7, 8, 10, 11, 13, 16, 32, 64]:
        pm = rule150_mask(n)
        qm, _ = gf2_inverse(pm, n)
        rP = signed_radius(gf2_support(pm, n), n)
        rQ = signed_radius(gf2_support(qm, n), n)
        rows.append({
            "n": n,
            "rho_P": rP, "rho_Q": rQ,
            "V_min_both": n,
            "tau_unbounded_both": 1,
            "Omega_spacetime_P": n * (2 * rP + 1),
            "Omega_spacetime_Q": n * (2 * rQ + 1),
            "W_R_bridge_P": 2 * n * (rP + 1),
            "W_R_bridge_Q": 2 * n * (rQ + 1),
            "Omega_ratio_str": "%d/%d" % (n * (2 * rQ + 1),
                                          n * (2 * rP + 1)),
            "W_R_ratio_str": "%d/%d" % (2 * n * (rQ + 1),
                                        2 * n * (rP + 1)),
            "depth_gate_tie": True,
        })
    return {
        "rows": rows,
        "ties": ["tau_min unbounded = 1 for both",
                 "V_min = n gates for both",
                 "peak interlayer memory = 0 at depth 1 for both"],
        "coordinate_definitions": {
            "Omega_spacetime": "n*(2 sum_s R_s + tau)",
            "W_R_bridge": "N*sum_s (2 R_s + 2)",
            "V": "N*tau",
        },
        "note": "both separating coordinates are linear in declared range "
                "radius; unweighted gate count ties; the two sibling lanes "
                "use different cost formulas for the same pair",
    }


# ===========================================================================
# report 8: PT rank, balance, twisted-pair separation and gauge-mismatch audit
# ===========================================================================


def build_4party_tensor(kind):
    T = {}
    for a in range(4):
        for b in range(4):
            c = a ^ b
            d = c
            if kind == "trivial":
                coef = 1
            elif kind == "pauli":
                coef = omega(a, b)
            else:
                raise ValueError(kind)
            T[(a, b, c, d)] = coef
    return T


def build_c4_trivial():
    T = {}
    for a in range(4):
        for b in range(4):
            c = (a + b) % 4
            d = (-c) % 4
            T[(a, b, c, d)] = 1
    return T


def d4_mul(x, y):
    i, j = x % 4, x // 4
    k, l = y % 4, y // 4
    e = k if j == 0 else (-k) % 4
    return ((i + e) % 4) + 4 * ((j + l) % 2)


def d4_inverse(x):
    for y in range(8):
        if d4_mul(x, y) == 0 and d4_mul(y, x) == 0:
            return y
    raise ValueError("no inverse")


def build_d4_cocycle_trivial():
    T = {}
    for a in range(8):
        for b in range(8):
            c = d4_mul(a, b)
            d = d4_inverse(c)
            T[(a, b, c, d)] = 1
    return T


def build_d4_trace_tensor():
    T = {}
    for a in range(8):
        for b in range(8):
            for c in range(8):
                abc = d4_mul(d4_mul(a, b), c)
                d = d4_inverse(abc)
                T[(a, b, c, d)] = 1
    return T


def rho01_and_pt(T, d):
    keys = [(a, b) for a in range(d) for b in range(d)]
    idx = {k: i for i, k in enumerate(keys)}
    R = [[0] * len(keys) for _ in keys]
    groups = defaultdict(list)
    for key, v in T.items():
        groups[(key[2], key[3])].append((key[0], key[1], v))
    for key, lst in groups.items():
        for a, b, va in lst:
            for a2, b2, vb in lst:
                R[idx[(a, b)]][idx[(a2, b2)]] += va * vb
    P = [[0] * len(keys) for _ in keys]
    for (a, b) in keys:
        for (a2, b2) in keys:
            P[idx[(a, b)]][idx[(a2, b2)]] = R[idx[(a, b2)]][idx[(a2, b)]]
    return R, P


def pt_audit_report():
    Ttriv = build_4party_tensor("trivial")
    Tpaul = build_4party_tensor("pauli")
    Tc4 = build_c4_trivial()
    Td4 = build_d4_cocycle_trivial()
    Td4trace = build_d4_trace_tensor()
    masks4 = [1, 3, 5, 7, 9, 11, 13]
    prof = {
        "T_trivial": tensor_support_profile(Ttriv, (4,) * 4, masks4),
        "T_pauli": tensor_support_profile(Tpaul, (4,) * 4, masks4),
        "T_C4_trivial": tensor_support_profile(Tc4, (4,) * 4, masks4),
        "T_D4_cocycle_trivial":
            tensor_support_profile(Td4, (8,) * 4, masks4),
    }
    pt_ranks = {}
    for name, T, d in (("T_trivial", Ttriv, 4), ("T_pauli", Tpaul, 4),
                       ("T_C4_trivial", Tc4, 4), ("T_D4_cocycle_trivial", Td4, 8)):
        R, P = rho01_and_pt(T, d)
        pt_ranks[name] = {
            "rank_rho01": rank_fraction(R),
            "PT_rank_rho01": rank_fraction(P),
        }
    # spectator filter diag(1,2,1,1) on party 2 of T_trivial
    Tf = {}
    for (a, b, c, d), v in Ttriv.items():
        Tf[(a, b, c, d)] = v * [1, 2, 1, 1][c]
    Rf, Pf = rho01_and_pt(Tf, 4)
    spectator = {
        "filter": [1, 2, 1, 1],
        "rank_rho01": rank_fraction(Rf),
        "PT_rank_rho01": rank_fraction(Pf),
        "changes_4_to_16": (rank_fraction(Pf) == 16),
        "shows_PT_rank_not_GL_invariant":
            rank_fraction(Pf) != pt_ranks["T_trivial"]["PT_rank_rho01"],
    }
    # balanced checks for all balanced catalogue tensors
    bal = {}
    for name, T, d in (("T_trivial", Ttriv, 4), ("T_pauli", Tpaul, 4),
                       ("T_C4_trivial", Tc4, 4),
                       ("T_D4_cocycle_trivial", Td4, 8)):
        ok = True
        for party in range(4):
            basis, R = singleton_marginal(T, (d,) * 4, party)
            if any(R[i][j] != (d if i == j else 0)
                   for i in range(len(basis)) for j in range(len(basis))):
                ok = False
        bal[name] = ok
    # rank/asymptotic rank of the 4-party twisted pair
    rank_pair = {}
    for name, T in (("T_trivial", Ttriv), ("T_pauli", Tpaul)):
        prof_n = prof[name]
        rank_pair[name] = {
            "support": len(T),
            "crossing_rank": prof_n[5],
            "R_exact": len(T),
            "R_asymptotic": len(T),
            "reason": "support upper bound 16 equals {02}|{13} flattening "
                      "rank lower bound 16; powers likewise d^{2n}",
        }
    trace_profile = "cited from committed round17_balcon/round17_isospectral " \
                    "text: support 512, canonical ranks [8,8,20,8,8,8,8], " \
                    "mask 5 non-flat"
    return {
        "profiles": {k: {str(m): v for m, v in p.items()}
                     for k, p in prof.items()},
        "pt_ranks": pt_ranks,
        "spectator_filter_PT_noninvarianance": spectator,
        "balanced": bal,
        "twisted_pair_rank_equal_16": rank_pair,
        "T_D4_trace_tensor_support": len(Td4trace),
        "T_D4_trace_tensor_profile": trace_profile,
        "T_D4_family_distinction":
            "algebraic_sep T_{D4,1} has support 64 and profile "
            "[8,8,64,8,64,8,8]; the round-17 trace tensor sum_{abcd=e} has "
            "support 512 and profile [8,8,20,8,8,8,8]",
        "balanced_1_uniform_rigidity":
            "if S=(x A_i)T with A_i invertible and both S,T balanced, then "
            "A_i A_i^dagger = c_i I, so A_i is scalar x unitary; hence "
            "non-LU => non-GL => restriction-incomparable on concise "
            "balanced tensors (proof restated, not re-derived in core)",
        "gauge_mismatch_response_verdict":
            "algebraic_sep PT-rank separations strengthen orbit inequivalence "
            "to single-copy restriction-incomparability for balanced concise "
            "pairs; they still do not exhibit a monotone/spectral-point "
            "value gap; class-K points remain blind on flat profiles",
    }


def algebra_centre_dim(kind):
    def alpha(a, b):
        if kind == "trivial":
            return 1
        return omega(a, b)

    rows = []
    for a in range(4):
        for b in range(4):
            # coefficient equations for z_a (alpha(a,b)-alpha(b,a)) z_a = 0
            row = [0, 0, 0, 0]
            row[a] = alpha(a, b) - alpha(b, a)
            if any(x != 0 for x in row):
                rows.append(row)
    r = rank_fraction(rows) if rows else 0
    return 4 - r


def pauli_products_report():
    ok = 0
    for a in range(4):
        for b in range(4):
            lhs = mat_mul(PAULI_LIST[a], PAULI_LIST[b])
            rhs = [[omega(a, b) * v for v in row]
                   for row in PAULI_LIST[a ^ b]]
            if lhs == rhs:
                ok += 1
    return {"products_verified": ok, "all_16": ok == 16}


# ===========================================================================
# report 9: coherent target thresholds and group-algebra data
# ===========================================================================


def target_number(n):
    r = 1
    while 16 ** n * r ** 3 <= 729 ** n:
        r += 1
    return r


def coherent_report():
    targets = {}
    for n in range(1, 9):
        t = target_number(n)
        targets[str(n)] = {
            "target": t,
            "upper_ok": 16 ** n * t ** 3 > 729 ** n,
            "lower_fail": 16 ** n * (t - 1) ** 3 <= 729 ** n,
        }
    # c bounds by exact integer cube comparisons
    # c > 3571/1000 iff 729/16 > 3571^3/10^9 iff 729*10^9 > 16*3571^3
    bound_lo = 729 * 10 ** 9 > 16 * 3571 ** 3
    bound_hi = 729 * 10 ** 9 < 16 * 3572 ** 3
    # 3*4^{n-1} > c^n iff 27*1024^n > 64*729^n
    ge3 = {str(n): (27 * 1024 ** n > 64 * 729 ** n)
           for n in range(3, 9)}
    # KMZ bound at n=1,2: 3*4^{n-1}
    kmz = {str(n): 3 * 4 ** (n - 1) for n in range(1, 4)}
    return {
        "targets": targets,
        "targets_1_to_5": [targets[str(i)]["target"] for i in range(1, 6)],
        "targets_match_4_13_46_163_582":
            [targets[str(i)]["target"] for i in range(1, 6)] ==
            [4, 13, 46, 163, 582],
        "c_bounds": {
            "c_cubed": "729/16",
            "c_gt_3571_over_1000": bound_lo,
            "c_lt_3572_over_1000": bound_hi,
            "c_gt_3": 729 > 27 * 16,
            "c_lt_4": 729 < 64 * 16,
        },
        "pauli_kmz_upper_3_times_4_pow_n_minus_1": kmz,
        "n2_pauli_target_13_impossible": kmz["2"] == 12 and 12 < 13,
        "n1_pauli_target_4_impossible": kmz["1"] == 3 and 3 < 4,
        "all_n_ge3_bound_exceeds_c_pow_n": all(ge3.values()),
        "group_algebra": {
            "F2_2_trivial_centre_dim": algebra_centre_dim("trivial"),
            "F2_2_pauli_centre_dim": algebra_centre_dim("pauli"),
            "pauli_products": pauli_products_report(),
        },
        "fekete_equivalence": "Q~(T)>c iff some target_n attained; "
                              "definitional (supermultiplicativity/Fekete) "
                              "given the exact monomial lower bound c",
        "spectral_equivalence": "Q~=min_phi phi(T); given Q~>=c, existence "
                                "of phi with phi(T)=c is equivalent to Q~=c "
                                "(attainment by compactness of Delta)",
    }
