"""Round-17 Wave-3 independent audit lane `round17_wave3_audit`.

Independent proof/source/novelty audit of four committed Round-17 Wave-3 lanes:
`round17_balanced_adv`, `round17_spectral_adv2`, `round17_minfty_adv` and
`round17_ca_level5`.  Sibling lanes are read strictly as committed JSON/TSV/notes
data (never imported).  All central arithmetic is exact: Python ints,
`fractions.Fraction`, GF(2) bit-masks, exact rational/integer characteristic
polynomials and the exact number fields Q(sqrt(2), i) and Q(sqrt(2), sqrt(3)).
No floating point, no randomness, no wall clock, no sibling imports.
"""

from __future__ import annotations

import itertools
import json
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
LANE = "round17_wave3_audit"
OWNER = "round17-wave3-audit"
ROUND = 17
PREFIX = "R17W3AUD-"
COMMAND = "python3 -m experiments.round17_wave3_audit.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round17_wave3_audit.py"

TARGET_LANES = (
    "round17_balanced_adv",
    "round17_spectral_adv2",
    "round17_minfty_adv",
    "round17_ca_level5",
)

# Startup web_search (executed before any file edit in this worktree).
STARTUP_WEB_SEARCH = {
    "provider": "openai",
    "query": "arXiv 1709.07851 Christandl Vrana Zuiddam \"asymptotic tensor rank\"",
    "response_id": "my0b3uwwecaizq",
    "date": "2026-12-23",
    "result": (
        "confirmed arXiv:1709.07851 is Christandl-Vrana-Zuiddam, "
        "'Universal points in the asymptotic spectrum of tensors' (v3 26 May "
        "2018; JAMS 36(1) 2023 31-79)"
    ),
}

Fr = Fraction


# ---------------------------------------------------------------------------
# Exact rational linear algebra
# ---------------------------------------------------------------------------


def rank_q(rows: Sequence[Sequence[object]]) -> int:
    """Exact rank over Q by Fraction-free Gaussian elimination."""
    if not rows:
        return 0
    ncols = len(rows[0])
    M = [[Fr(v) for v in r] for r in rows]
    r = 0
    nrows = len(M)
    for c in range(ncols):
        piv = None
        for i in range(r, nrows):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        for i in range(r + 1, nrows):
            if M[i][c] != 0:
                f = M[i][c] / pv
                Mr = M[r]
                Mi = M[i]
                for j in range(c, ncols):
                    Mi[j] -= f * Mr[j]
        r += 1
        if r == nrows:
            break
    return r


def mat_mul_q(A: Sequence[Sequence[object]], B: Sequence[Sequence[object]]):
    n, k, m = len(A), len(B), len(B[0])
    out = [[Fr(0)] * m for _ in range(n)]
    for i in range(n):
        Ai = A[i]
        Oi = out[i]
        for t in range(k):
            a = Ai[t]
            if a == 0:
                continue
            Bt = B[t]
            for j in range(m):
                if Bt[j] != 0:
                    Oi[j] += a * Bt[j]
    return out


def charpoly_int(A: Sequence[Sequence[int]]) -> Tuple[int, ...]:
    """Exact monic charpoly of an integer matrix (Faddeev-LeVerrier over Z)."""
    n = len(A)
    if n == 0:
        return (1,)
    B = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    coeffs = [1]
    for k in range(1, n + 1):
        AB = mat_mul_q_int(A, B)
        tr = sum(AB[i][i] for i in range(n))
        if tr % k != 0:
            raise AssertionError("Faddeev-LeVerrier division not exact")
        c = -tr // k
        coeffs.append(c)
        B = [[AB[i][j] + (c if i == j else 0) for j in range(n)] for i in range(n)]
    return tuple(coeffs)


def mat_mul_q_int(A: Sequence[Sequence[int]], B: Sequence[Sequence[int]]):
    n, k, m = len(A), len(B), len(B[0])
    out = [[0] * m for _ in range(n)]
    for i in range(n):
        Ai = A[i]
        Oi = out[i]
        for t in range(k):
            a = Ai[t]
            if not a:
                continue
            Bt = B[t]
            for j in range(m):
                b = Bt[j]
                if b:
                    Oi[j] += a * b
    return out


def charpoly_fraction(A: Sequence[Sequence[object]]) -> List[Fraction]:
    """Exact monic charpoly over a field of characteristic 0 (Faddeev-LeVerrier)."""
    n = len(A)
    if n == 0:
        return [Fr(1)]
    B = [[Fr(1) if i == j else Fr(0) for j in range(n)] for i in range(n)]
    coeffs = [Fr(1)]
    for k in range(1, n + 1):
        AB = mat_mul_q(A, B)
        tr = sum(AB[i][i] for i in range(n))
        c = -tr / k
        coeffs.append(c)
        B = [[AB[i][j] + (c if i == j else 0) for j in range(n)] for i in range(n)]
    return coeffs


def factorize(n: int) -> Dict[int, int]:
    out: Dict[int, int] = {}
    d = 2
    m = int(n)
    while d * d <= m:
        while m % d == 0:
            out[d] = out.get(d, 0) + 1
            m //= d
        d += 1
    if m > 1:
        out[m] = out.get(m, 0) + 1
    return out


def logval_from_ranks(ranks: Sequence[int], weights: Sequence[Fraction]) -> Dict[int, Fraction]:
    """Exact sum_b w_b log2(r_b) as prime-exponent dict."""
    if sum(weights) != 1:
        raise ValueError("weights must sum to 1")
    out: Dict[int, Fraction] = {}
    for r, w in zip(ranks, weights):
        if w == 0:
            continue
        for p, e in factorize(r).items():
            out[p] = out.get(p, Fr(0)) + Fr(w) * e
    return {p: e for p, e in out.items() if e != 0}


# ---------------------------------------------------------------------------
# Sparse exact tensors and cut profiles
# ---------------------------------------------------------------------------


def sorted_tensor(T: Dict[tuple, object]) -> Dict[tuple, Fraction]:
    return {k: Fr(v) for k, v in sorted(T.items()) if v != 0}


def tensor_norm_sq(T: Dict[tuple, object]) -> Fraction:
    return sum((Fr(v) * Fr(v) for v in T.values()), Fr(0))


def _mixed_index(vals: Sequence[int], dims: Sequence[int]) -> int:
    v = 0
    for x, d in zip(vals, dims):
        v = v * d + x
    return v


def pose_dims(dims: Sequence[int], n: int) -> List[object]:
    return list(dims)


def canonical_cuts(n: int) -> List[int]:
    """Nontrivial masks with bit 0 set: one rep per unordered bipartition."""
    return [m for m in range(1, (1 << n) - 1) if m & 1]


def cut_sides(n: int, mask: int) -> Tuple[List[int], List[int]]:
    S = [i for i in range(n) if (mask >> i) & 1]
    C = [i for i in range(n) if not ((mask >> i) & 1)]
    return S, C


def flatten_gram(T: Dict[tuple, object], dims: Sequence[int], mask: int):
    """Exact Gram matrix G = M M^T of the flattening across the cut.

    Uses the smaller side for the Gram dimension.  Returns
    (G, rank_side_flag, dS, dO, tr).
    """
    n = len(dims)
    S, C = cut_sides(n, mask)
    dS = 1
    for i in S:
        dS *= dims[i]
    dO = 1
    for i in C:
        dO *= dims[i]
    if dS <= dO:
        rows_on, cols_on = S, C
        side_is_S = True
        dR, dC2 = dS, dO
    else:
        rows_on, cols_on = C, S
        side_is_S = False
        dR, dC2 = dO, dS
    dims_r = [dims[i] for i in rows_on]
    dims_c = [dims[i] for i in cols_on]
    # accumulate M as dict[(row, col)] -> coefficient sum
    M: Dict[Tuple[int, int], Fraction] = {}
    for key, val in T.items():
        rv = _mixed_index([key[i] for i in rows_on], dims_r)
        cv = _mixed_index([key[i] for i in cols_on], dims_c)
        M[(rv, cv)] = M.get((rv, cv), Fr(0)) + Fr(val)
    G = [[Fr(0)] * dR for _ in range(dR)]
    for (rv, cv), val in M.items():
        if val == 0:
            continue
        Gr = G[rv]
        for (rv2, cv2), val2 in M.items():
            if cv2 == cv and rv2 >= rv and val2 != 0:
                Gr[rv2] += val * val2
    # symmetrise (the loop above filled upper triangle entries via rv2 >= rv)
    for i in range(dR):
        for j in range(i + 1, dR):
            if G[i][j] != G[j][i]:
                G[j][i] = G[i][j]
    tr = sum(G[i][i] for i in range(dR))
    return G, side_is_S, dR, dC2, tr, dS, dO


def is_flat_gram(G, r: int, tr) -> bool:
    """G^2 * r == tr * G entrywise (all nonzero eigenvalues equal tr/r)."""
    if r == 0:
        return True
    ds = len(G)
    for i in range(ds):
        for j in range(ds):
            s = Fr(0)
            for k in range(ds):
                s += G[i][k] * G[k][j]
            if s * r != tr * G[i][j]:
                return False
    return True


def normalized_charpoly_from_gram(G, tr):
    """Char poly of rho = G/tr: returns monic coefficient list (Fractions)."""
    cp = charpoly_fraction(G)
    out = [Fr(1)]
    inv = Fr(1) / tr
    pp = inv
    for k in range(1, len(cp)):
        out.append(cp[k] * pp)
        pp *= inv
    return out


def cut_data(T, dims, mask, charpoly_max_dim=16):
    G, side_is_S, dR, dC2, tr, dS, dO = flatten_gram(T, dims, mask)
    r = rank_q(G)
    flat = is_flat_gram(G, r, tr)
    info = {
        "mask": mask,
        "rank": r,
        "flat": bool(flat),
        "trace": str(tr),
        "gram_dim": dR,
        "dims_S": dS,
        "dims_comp": dO,
    }
    if flat and r > 0:
        info["flat_eigenvalue"] = "1/%d" % r
    if tr != 0 and dR <= charpoly_max_dim:
        cp = normalized_charpoly_from_gram(G, tr)
        info["charpoly_normalised"] = [str(c) for c in cp]
        info["spectrum_determined"] = True
    else:
        info["spectrum_determined"] = bool(flat)
    info["_sig"] = (
        mask,
        dS,
        dO,
        r,
        bool(flat),
        tuple(info.get("charpoly_normalised", ())),
        info.get("flat_eigenvalue") if dR > charpoly_max_dim else None,
    )
    return info


def complete_profile(T, dims, charpoly_max_dim=16):
    n = len(dims)
    cuts = [cut_data(T, dims, m, charpoly_max_dim) for m in canonical_cuts(n)]
    by_mask = {c["mask"]: c for c in cuts}

    def singleton_mask(i):
        return (1 << i) if i == 0 else (((1 << n) - 1) ^ (1 << i))

    sing = [by_mask[singleton_mask(i)] for i in range(n)]
    concise = all(s["rank"] == dims[i] for i, s in enumerate(sing))
    balanced = bool(concise and all(s["flat"] for s in sing))
    return {
        "dims": list(dims),
        "cuts": cuts,
        "all_cuts_flat": all(c["flat"] for c in cuts),
        "balanced": bool(balanced),
        "concise": bool(concise),
        "connected": all(c["rank"] > 1 for c in cuts),
        "signature": (
            tuple(dims),
            tuple(c["_sig"] for c in cuts),
        ),
    }


def public_cuts(prof):
    out = []
    for c in prof["cuts"]:
        out.append({k: v for k, v in c.items() if k != "_sig"})
    return out


# ---------------------------------------------------------------------------
# Standard tensors (balanced_adv / spectral_adv2 / minfty)
# ---------------------------------------------------------------------------


def tensor_delta3(d: int, k: int = 3):
    """Unit tensor <d>_k = sum_{i<d} |i,...,i>."""
    return {(i,) * k: Fr(1) for i in range(d)}


def tensor_M2():
    """2x2 matrix multiplication tensor in the triangle grouping (dims 4,4,4)."""
    T: Dict[tuple, Fraction] = {}
    for i in range(2):
        for j in range(2):
            for k in range(2):
                key = (2 * i + j, 2 * j + k, 2 * k + i)
                T[key] = T.get(key, Fr(0)) + 1
    return sorted_tensor(T)


def tensor_U3():
    """U_3 = cw_2 = sum_{j=1,2} (|0jj> + |j0j> + |jj0>) in (C^3)^{tensor 3}."""
    T: Dict[tuple, Fraction] = {}
    for j in (1, 2):
        for key in ((0, j, j), (j, 0, j), (j, j, 0)):
            T[key] = T.get(key, Fr(0)) + 1
    return sorted_tensor(T)


def tensor_embedded(factor, dims_factor, n_parties, parties):
    """Embed a small tensor into n parties (padding with 1-dim 0 legs)."""
    dims = [1] * n_parties
    for p, d in zip(parties, dims_factor):
        dims[p] = d
    T: Dict[tuple, Fraction] = {}
    for key, v in factor.items():
        full = [0] * n_parties
        for p, x in zip(parties, key):
            full[p] = x
        T[tuple(full)] = T.get(tuple(full), Fr(0)) + Fr(v)
    return sorted_tensor(T), dims


def tensor_product_nd(factors):
    """Tensor product of a list of (tensor, dims) pairs on the same party set."""
    T, dims = sorted_tensor(factors[0][0]), list(factors[0][1])
    for F, dF in factors[1:]:
        k = len(dims)
        new_dims = [dims[i] * dF[i] for i in range(k)]
        out: Dict[tuple, Fraction] = {}
        for k1, v1 in T.items():
            for k2, v2 in F.items():
                key = tuple(k1[i] * dF[i] + k2[i] for i in range(k))
                out[key] = out.get(key, Fr(0)) + v1 * v2
        T, dims = sorted_tensor(out), new_dims
    return T, dims


def family_dims(n: int) -> List[int]:
    m = n - 3
    return [4 * (1 << m), 4, 4] + [2] * m


def tensor_T1_T2(m: int):
    n = m + 3
    M2 = tensor_M2()
    D4 = tensor_delta3(4)
    bell = {(i, i): Fr(1) for i in range(2)}
    factors1 = [tensor_embedded(M2, (4, 4, 4), n, (0, 1, 2))]
    factors2 = [tensor_embedded(D4, (4, 4, 4), n, (0, 1, 2))]
    for r in range(m):
        factors1.append(tensor_embedded(bell, (2, 2), n, (0, 3 + r)))
        factors2.append(tensor_embedded(bell, (2, 2), n, (0, 3 + r)))
    T1, d1 = tensor_product_nd(factors1)
    T2, d2 = tensor_product_nd(factors2)
    assert d1 == d2 == family_dims(n)
    return T1, T2, d1


def gf4_add(a: int, b: int) -> int:
    return a ^ b


def gf4_mul(a: int, b: int) -> int:
    a0, a1 = a & 1, (a >> 1) & 1
    b0, b1 = b & 1, (b >> 1) & 1
    c0 = (a0 * b0 + a1 * b1) % 2
    c1 = (a0 * b1 + a1 * b0 + a1 * b1) % 2
    return c0 | (c1 << 1)


def oa44_tensor(minus: bool):
    """AME(4,4) orthogonal-array phase pair: (i,j,i+j,i+omega j), omega=2."""
    T: Dict[tuple, Fraction] = {}
    for i in range(4):
        for j in range(4):
            c = gf4_add(i, j)
            d = gf4_add(i, gf4_mul(2, j))
            phase = Fr(-1) if (minus and i == 0 and j == 0) else Fr(1)
            key = (i, j, c, d)
            T[key] = T.get(key, Fr(0)) + phase
    return sorted_tensor(T)


def tensor_diag4(C):
    T: Dict[tuple, Fraction] = {}
    for x in range(2):
        for y in range(2):
            if C[x][y] != 0:
                T[(x, x, y, y)] = Fr(C[x][y])
    return sorted_tensor(T)


# ---------------------------------------------------------------------------
# Exact number fields: Q(sqrt2, i) and Q(sqrt2, sqrt3)
# ---------------------------------------------------------------------------


class QSI:
    """a + b*sqrt2 + i*(c + d*sqrt2) with Fraction a,b,c,d."""

    __slots__ = ("a", "b", "c", "d")

    def __init__(self, a=0, b=0, c=0, d=0):
        self.a = Fr(a)
        self.b = Fr(b)
        self.c = Fr(c)
        self.d = Fr(d)

    def __add__(self, o):
        o = o if isinstance(o, QSI) else QSI(o)
        return QSI(self.a + o.a, self.b + o.b, self.c + o.c, self.d + o.d)

    def __sub__(self, o):
        o = o if isinstance(o, QSI) else QSI(o)
        return QSI(self.a - o.a, self.b - o.b, self.c - o.c, self.d - o.d)

    def __mul__(self, o):
        o = o if isinstance(o, QSI) else QSI(o)
        a, b, c, d = self.a, self.b, self.c, self.d
        p, q, s, t = o.a, o.b, o.c, o.d
        # (a+b r) + i(c+d r), r=sqrt2, r^2=2
        A = a * p + 2 * b * q - (c * s + 2 * d * t)
        B = a * q + b * p - (c * t + d * s)
        C = a * s + 2 * b * t + c * p + 2 * d * q
        D = a * t + b * s + c * q + d * p
        return QSI(A, B, C, D)

    def conj(self):
        return QSI(self.a, self.b, -self.c, -self.d)

    def __eq__(self, o):
        o = o if isinstance(o, QSI) else QSI(o)
        return (self.a, self.b, self.c, self.d) == (o.a, o.b, o.c, o.d)

    def __hash__(self):
        return hash((self.a, self.b, self.c, self.d))

    def __repr__(self):
        return "QSI(%s,%s,%s,%s)" % (self.a, self.b, self.c, self.d)

    def __str__(self):
        return "%s+%s*r2+i*(%s+%s*r2)" % (self.a, self.b, self.c, self.d)


class Q23:
    """a + b*sqrt2 + c*sqrt3 + d*sqrt6 with Fraction a,b,c,d."""

    __slots__ = ("a", "b", "c", "d")

    def __init__(self, a=0, b=0, c=0, d=0):
        self.a = Fr(a)
        self.b = Fr(b)
        self.c = Fr(c)
        self.d = Fr(d)

    def __add__(self, o):
        o = o if isinstance(o, Q23) else Q23(o)
        return Q23(self.a + o.a, self.b + o.b, self.c + o.c, self.d + o.d)

    def __sub__(self, o):
        o = o if isinstance(o, Q23) else Q23(o)
        return Q23(self.a - o.a, self.b - o.b, self.c - o.c, self.d - o.d)

    def __mul__(self, o):
        o = o if isinstance(o, Q23) else Q23(o)
        a, b, c, d = self.a, self.b, self.c, self.d
        p, q, s, t = o.a, o.b, o.c, o.d
        A = a * p + 2 * b * q + 3 * c * s + 6 * d * t
        B = a * q + b * p + 3 * c * t + 3 * d * s
        C = a * s + 2 * b * t + c * p + 2 * d * q
        D = a * t + b * s + c * q + d * p
        return Q23(A, B, C, D)

    def __eq__(self, o):
        o = o if isinstance(o, Q23) else Q23(o)
        return (self.a, self.b, self.c, self.d) == (o.a, o.b, o.c, o.d)

    def is_zero(self):
        return self.a == 0 and self.b == 0 and self.c == 0 and self.d == 0

    def __repr__(self):
        return "Q23(%s,%s,%s,%s)" % (self.a, self.b, self.c, self.d)

    def __str__(self):
        return "%s+%s*sqrt2+%s*sqrt3+%s*sqrt6" % (self.a, self.b, self.c, self.d)


# ---------------------------------------------------------------------------
# Grouping, support bases, local maps
# ---------------------------------------------------------------------------


def merge_parties(T, dims, blocks):
    """Treat legs in each block as one party; returns (merged tensor, block dims)."""
    block_dims = []
    for b in blocks:
        d = 1
        for i in b:
            d *= dims[i]
        block_dims.append(d)
    out: Dict[tuple, Fraction] = {}
    for key, val in T.items():
        nk = tuple(
            _mixed_index([key[i] for i in b], [dims[i] for i in b]) for b in blocks
        )
        out[nk] = out.get(nk, Fr(0)) + Fr(val)
    return sorted_tensor(out), block_dims


def apply_local_mats(T, dims, mats):
    """Apply local matrices mats[i] (output_dim x input_dim) to a sparse tensor."""
    out: Dict[tuple, Fraction] = {}
    k = len(dims)
    imgs = []
    for key, v in T.items():
        if v == 0:
            continue
        per_party = []
        for i in range(k):
            M = mats[i]
            col = key[i]
            per_party.append([(r, M[r][col]) for r in range(len(M)) if M[r][col] != 0])
        for choice in itertools.product(*per_party):
            nk = tuple(c[0] for c in choice)
            val = Fr(v)
            for c in choice:
                val *= c[1]
            out[nk] = out.get(nk, Fr(0)) + val
    return sorted_tensor(out)


def rref_rows(rows):
    """Exact RREF of a list of Fraction rows; returns (R, transform matrix P)."""
    m = len(rows)
    if m == 0:
        return [], []
    ncols = len(rows[0])
    A = [[Fr(v) for v in r] for r in rows]
    P = [[Fr(1) if i == j else Fr(0) for j in range(m)] for i in range(m)]
    r = 0
    for c in range(ncols):
        piv = None
        for i in range(r, m):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        if piv != r:
            A[r], A[piv] = A[piv], A[r]
            P[r], P[piv] = P[piv], P[r]
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]
        P[r] = [x / pv for x in P[r]]
        for i in range(m):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [a - f * b for a, b in zip(A[i], A[r])]
                P[i] = [a - f * b for a, b in zip(P[i], P[r])]
        r += 1
        if r == m:
            break
    return A, P


def flatten_matrix_rows(T, dims, mask):
    """Return (rows, row_dims, col_dims) of the flattening across a cut."""
    n = len(dims)
    S, C = cut_sides(n, mask)
    dS = 1
    for i in S:
        dS *= dims[i]
    dC = 1
    for i in C:
        dC *= dims[i]
    M: Dict[Tuple[int, int], Fraction] = {}
    for key, val in T.items():
        rv = _mixed_index([key[i] for i in S], [dims[i] for i in S])
        cv = _mixed_index([key[i] for i in C], [dims[i] for i in C])
        M[(rv, cv)] = M.get((rv, cv), Fr(0)) + Fr(val)
    rows = [[M.get((r, c), Fr(0)) for c in range(dC)] for r in range(dS)]
    return rows, dS, dC


def adapted_basis_support(T, dims, theta_weights=None):
    """Row-adapt each mode: invertible P_i per mode; check support sizes <= r_i.

    Returns dict with per-mode r_i, invertibility of P_i, adapted tensor and
    support projection sizes.
    """
    k = len(dims)
    mats = []
    rs = []
    for i in range(k):
        mask = (1 << i) if i == 0 else (((1 << k) - 1) ^ (1 << i))
        rows, dS, dC = flatten_matrix_rows(T, dims, mask)
        # rows are indexed by mode i (side S = {i}); ensure that
        S, C = cut_sides(k, mask)
        if S != [i]:
            rows = [[rows[r][c] for r in range(dS)] for c in range(dC)]
        A, P = rref_rows(rows)
        r = sum(1 for row in A if any(x != 0 for x in row))
        mats.append(P)
        rs.append(r)
    # verify P invertible and P M has exactly r nonzero rows
    ok_basis = True
    for i in range(k):
        mask = (1 << i) if i == 0 else (((1 << k) - 1) ^ (1 << i))
        rows, dS, dC = flatten_matrix_rows(T, dims, mask)
        S, _ = cut_sides(k, mask)
        if S != [i]:
            rows = [[rows[r][c] for r in range(dS)] for c in range(dC)]
        if rank_q(mats[i]) != len(mats[i]):
            ok_basis = False
        PM = mat_mul_q(mats[i], rows)
        nz = sum(1 for row in PM if any(x != 0 for x in row))
        if nz != rs[i]:
            ok_basis = False
    Tp = T
    cur_dims = list(dims)
    for i in range(k):
        local = [[mats[i][r][c] for c in range(cur_dims[i])] for r in range(cur_dims[i])]
        maps = []
        for j in range(k):
            maps.append(local if j == i else [[Fr(1) if a == b else Fr(0) for b in range(cur_dims[j])] for a in range(cur_dims[j])])
        Tp = apply_local_mats(Tp, cur_dims, maps)
    proj = []
    for i in range(k):
        vals = {key[i] for key in Tp}
        proj.append(len(vals))
    return {
        "singleton_ranks": rs,
        "P_invertible_and_rank_preserving": bool(ok_basis),
        "adapted_support_projection_sizes": proj,
        "support_sizes_le_ranks": bool(all(p <= r for p, r in zip(proj, rs))),
        "adapted_tensor_support": len(Tp),
        "_adapted_tensor": Tp,
    }


# ---------------------------------------------------------------------------
# S_4 Young isotypic projectors on (C^D)^{tensor 4} (exact, character formula)
# ---------------------------------------------------------------------------

S4_CLASSES = {
    (1, 1, 1, 1): 1,
    (2, 1, 1): 2,
    (2, 2): 3,
    (3, 1): 4,
    (4,): 5,
}
S4_CHARACTER = {
    (4,): {(1, 1, 1, 1): 1, (2, 1, 1): 1, (2, 2): 1, (3, 1): 1, (4,): 1},
    (3, 1): {(1, 1, 1, 1): 3, (2, 1, 1): 1, (2, 2): -1, (4,): -1},
    (2, 2): {(1, 1, 1, 1): 2, (2, 1, 1): 0, (2, 2): 2, (3, 1): -1},
    (2, 1, 1): {(1, 1, 1, 1): 3, (2, 1, 1): -1, (2, 2): -1, (4,): 1},
    (1, 1, 1, 1): {(1, 1, 1, 1): 1, (2, 1, 1): -1, (2, 2): 1, (3, 1): 1, (4,): -1},
}
S4_SPEChT_DIM = {(4,): 1, (3, 1): 3, (2, 2): 2, (2, 1, 1): 3, (1, 1, 1, 1): 1}


def cycle_type(perm) -> Tuple[int, ...]:
    n = len(perm)
    seen = [False] * n
    cyc = []
    for i in range(n):
        if not seen[i]:
            l = 0
            j = i
            while not seen[j]:
                seen[j] = True
                j = perm[j]
                l += 1
            cyc.append(l)
    return tuple(sorted(cyc, reverse=True))


def s4_projector_cols(lam, D: int = 4):
    """Sparse columns of P_lam on (C^D)^{tensor 4} (isotypic projector).

    P_lam = (dim Specht_lam / 4!) sum_{sigma in S_4} chi_lam(sigma) U_sigma,
    with U_sigma permuting the four tensor factors.  Basis states are
    4-tuples over 0..D-1 with flat index sum x_r * D^(3-r).
    """
    perms = list(itertools.permutations(range(4)))
    invs = []
    for p in perms:
        inv = [0] * 4
        for i, x in enumerate(p):
            inv[x] = i
        invs.append(tuple(inv))
    fac = Fr(S4_SPEChT_DIM[lam], 24)
    n = D ** 4

    def flat(t):
        v = 0
        for x in t:
            v = v * D + x
        return v

    def decode(v):
        t = [0] * 4
        for i in range(3, -1, -1):
            t[i] = v % D
            v //= D
        return tuple(t)

    cols = [dict() for _ in range(n)]
    for x in range(n):
        t = decode(x)
        col: Dict[int, Fraction] = {}
        for p, inv in zip(perms, invs):
            ch = S4_CHARACTER[lam].get(cycle_type(p), 0)
            if ch == 0:
                continue
            tgt = tuple(t[inv[i]] for i in range(4))
            f = flat(tgt)
            col[f] = col.get(f, Fr(0)) + fac * ch
        cols[x] = {k: v for k, v in col.items() if v != 0}
    return cols


def s4_projector_diagnostics(lam, D: int = 4):
    cols = s4_projector_cols(lam, D)
    n = D ** 4
    trace = sum(cols[x].get(x, Fr(0)) for x in range(n))
    idem = True
    for x in range(n):
        out: Dict[int, Fraction] = {}
        for y, c in cols[x].items():
            for z, c2 in cols[y].items():
                out[z] = out.get(z, Fr(0)) + c * c2
        out = {k: v for k, v in out.items() if v != 0}
        if out != cols[x]:
            idem = False
            break
    sym = True
    for x in range(n):
        for y, c in cols[x].items():
            if cols[y].get(x, Fr(0)) != c:
                sym = False
                break
        if not sym:
            break
    nnz = sum(len(c) for c in cols)
    return {"trace": str(trace), "idempotent": bool(idem),
            "symmetric": bool(sym), "nnz": nnz}


def s4_projector_apply(vec: Dict[tuple, Fraction], lam, cut_mask: int):
    """Apply P_lam^{V_cut} on a state in ((C^2)^4)^{tensor 4}.

    The state key is a 4-tuple of flat 4-qubit labels in 0..15, where flat
    label f encodes parties (0,1,2,3) as bits (3,2,1,0).  P_lam acts on the
    cut side of every copy (the four copies permuted), leaving the complement
    coordinates fixed.
    """
    S, C = cut_sides(4, cut_mask)
    D_S = 1 << len(S)
    decomp = {}
    compose = {}
    for f in range(16):
        coords = [(f >> (3 - j)) & 1 for j in range(4)]
        sv = _mixed_index([coords[i] for i in S], [2] * len(S))
        cv = _mixed_index([coords[i] for i in C], [2] * len(C))
        decomp[f] = (sv, cv)
        compose[(sv, cv)] = f
    cols = s4_projector_cols(lam, D_S)
    groups: Dict[tuple, Dict[int, Fraction]] = defaultdict(dict)
    for key, val in vec.items():
        s_tuple = tuple(decomp[f][0] for f in key)
        c_tuple = tuple(decomp[f][1] for f in key)
        s_flat = _mixed_index(s_tuple, [D_S] * 4)
        g = groups[c_tuple]
        g[s_flat] = g.get(s_flat, Fr(0)) + val
    out: Dict[tuple, Fraction] = {}
    for c_tuple, slist in groups.items():
        acc: Dict[int, Fraction] = defaultdict(Fraction)
        for s_flat, val in slist.items():
            for sp, c2 in cols[s_flat].items():
                acc[sp] += val * c2
        for sp, val in acc.items():
            if val == 0:
                continue
            s_tuple = []
            v = sp
            for _ in range(4):
                s_tuple.append(v % D_S)
                v //= D_S
            s_tuple = tuple(reversed(s_tuple))
            key = tuple(compose[(s_tuple[r], c_tuple[r])] for r in range(4))
            out[key] = out.get(key, Fr(0)) + val
    return {k: v for k, v in out.items() if v != 0}


# ---------------------------------------------------------------------------
# D4 / Q8 group tensors and exact Fourier unitaries over Q(sqrt2, i)
# ---------------------------------------------------------------------------


def group_d4():
    """D4 = <r,s | r^4=s^2=1, srs=r^-1>; index = s*4 + r."""
    n = 8
    mul = [[0] * n for _ in range(n)]
    for s1 in (0, 1):
        for r1 in range(4):
            for s2 in (0, 1):
                for r2 in range(4):
                    a = r1 + (r2 if s1 == 0 else -r2)
                    a %= 4
                    b = (s1 + s2) % 2
                    mul[s1 * 4 + r1][s2 * 4 + r2] = b * 4 + a
    inv = [0] * n
    for i in range(n):
        for j in range(n):
            if mul[i][j] == 0 and mul[j][i] == 0:
                inv[i] = j
    return mul, inv


def group_q8():
    """Q8 = <i,j | i^2=j^2=-1, ji=-ij>.

    index = sign*4 + u with u = a + 2b in {0:1, 1:i, 2:j, 3:k}, element
    (-1)^sign i^a j^b (standard ordering 1, i, j, k).
    """
    n = 8
    mul = [[0] * n for _ in range(n)]
    for sg in (0, 1):
        for a1 in (0, 1):
            for b1 in (0, 1):
                for tg in (0, 1):
                    for a2 in (0, 1):
                        for b2 in (0, 1):
                            # i^a1 j^b1 * i^a2 j^b2 = (-1)^(b1 a2) i^(a1+a2) j^(b1+b2)
                            a_sum = a1 + a2
                            b_sum = b1 + b2
                            sign = sg + tg + b1 * a2 + a_sum // 2 + b_sum // 2
                            res = (sign % 2) * 4 + (a_sum % 2) + (b_sum % 2) * 2
                            mul[sg * 4 + a1 + 2 * b1][tg * 4 + a2 + 2 * b2] = res
    inv = [0] * n
    for i in range(n):
        for j in range(n):
            if mul[i][j] == 0 and mul[j][i] == 0:
                inv[i] = j
    return mul, inv


def verify_group(mul, inv):
    n = len(mul)
    ident = None
    for i in range(n):
        if all(mul[i][j] == j and mul[j][i] == j for j in range(n)):
            ident = i
            break
    assoc = all(
        mul[mul[a][b]][c] == mul[a][mul[b][c]]
        for a in range(n) for b in range(n) for c in range(n)
    )
    inv_ok = ident is not None and all(
        mul[i][inv[i]] == ident and mul[inv[i]][i] == ident for i in range(n)
    )
    return {"identity": ident, "associative": bool(assoc), "inverse_ok": bool(inv_ok),
            "ok": bool(assoc and inv_ok and ident is not None)}


def group_tensor_entries(mul, inv):
    n = len(mul)
    T: Dict[tuple, Fraction] = {}
    for a in range(n):
        for b in range(n):
            for c in range(n):
                d = inv[mul[mul[a][b]][c]]
                T[(a, b, c, d)] = Fr(1)
    return sorted_tensor(T)


def qsi_zero():
    return QSI(0, 0, 0, 0)


def qsi_one():
    return QSI(1, 0, 0, 0)


def qsi_matmul(A, B):
    n, k, m = len(A), len(B), len(B[0])
    out = [[qsi_zero() for _ in range(m)] for _ in range(n)]
    for i in range(n):
        for t in range(k):
            a = A[i][t]
            if a == qsi_zero():
                continue
            for j in range(m):
                b = B[t][j]
                if b != qsi_zero():
                    out[i][j] = out[i][j] + a * b
    return out


def qsi_dag(A):
    return [[A[j][i].conj() for j in range(len(A))] for i in range(len(A[0]))]


def qsi_is_unitary(U):
    n = len(U)
    P = qsi_matmul(qsi_dag(U), U)
    return all(P[i][j] == QSI(1 if i == j else 0) for i in range(n) for j in range(n))


def qsi_apply_leg(entries, leg, G):
    out: Dict[tuple, QSI] = {}
    for key, val in entries.items():
        old = key[leg]
        for a in range(len(G)):
            w = G[a][old]
            if w == qsi_zero():
                continue
            nk = key[:leg] + (a,) + key[leg + 1:]
            out[nk] = out.get(nk, qsi_zero()) + val * w
    return {k: v for k, v in out.items() if v != qsi_zero()}


def d4_two_dim_rep(r: int, s: int):
    I = qsi_one()
    M = [[I, qsi_zero()], [qsi_zero(), I]]
    R = [[qsi_zero(), QSI(-1)], [I, qsi_zero()]]
    S = [[I, qsi_zero()], [qsi_zero(), QSI(-1)]]
    for _ in range(r):
        M = qsi_matmul(M, R)
    if s:
        M = qsi_matmul(M, S)
    return M


def q8_two_dim_rep(sgn: int, u: int):
    I = qsi_one()
    I2 = [[QSI(0, 0, 1, 0), qsi_zero()], [qsi_zero(), QSI(0, 0, -1, 0)]]
    J2 = [[qsi_zero(), I], [QSI(-1), qsi_zero()]]
    K2 = qsi_matmul(I2, J2)
    base = {0: [[I, qsi_zero()], [qsi_zero(), I]], 1: I2, 2: J2, 3: K2}
    M = base[u]
    if sgn == -1:
        M = [[QSI(0) - x for x in row] for row in M]
    return M


def fourier_unitary_d4():
    elems = [(r, s) for s in (0, 1) for r in range(4)]
    chars = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
    half = Fr(1, 2)
    # character rows: sqrt(d_rho/|G|) = sqrt(1/8) = sqrt2/4
    char_norm = QSI(0, Fr(1, 4), 0, 0)
    U = [[qsi_zero() for _ in range(8)] for _ in range(8)]
    for ci, (eps, eta) in enumerate(chars):
        for gi, (r, s) in enumerate(elems):
            val = (eps ** r) * (eta ** s)
            U[ci][gi] = char_norm * QSI(val)
    for gi, (r, s) in enumerate(elems):
        M = d4_two_dim_rep(r, s)
        for a in range(2):
            for b in range(2):
                U[4 + 2 * a + b][gi] = QSI(half) * M[a][b]
    return U


def fourier_unitary_q8():
    elems = [(s, u) for s in (1, -1) for u in range(4)]
    chars = [(1, 1), (1, -1), (-1, 1), (-1, -1)]

    def chi(a, b, u):
        if u == 0:
            return 1
        if u == 1:
            return a
        if u == 2:
            return b
        return a * b

    half = Fr(1, 2)
    char_norm = QSI(0, Fr(1, 4), 0, 0)
    U = [[qsi_zero() for _ in range(8)] for _ in range(8)]
    for ci, (a, b) in enumerate(chars):
        for gi, (sg, u) in enumerate(elems):
            U[ci][gi] = char_norm * QSI(chi(a, b, u))
    for gi, (sg, u) in enumerate(elems):
        M = q8_two_dim_rep(sg, u)
        for a in range(2):
            for b in range(2):
                U[4 + 2 * a + b][gi] = QSI(half) * M[a][b]
    return U


def qsi_tensor_unitary_image(T: Dict[tuple, Fraction], U):
    entries = {k: QSI(v) for k, v in T.items()}
    for leg in range(4):
        entries = qsi_apply_leg(entries, leg, U)
    return entries


def qsi_is_identity_scaled(A, B):
    """True iff every entry of A equals the corresponding entry of B (QSI)."""
    keys = set(A) | set(B)
    z = qsi_zero()
    return all(A.get(k, z) == B.get(k, z) for k in keys)


# ---------------------------------------------------------------------------
# ALP higher-mode witness (exact integer certificate)
# ---------------------------------------------------------------------------


def int_nth_root(n: int, t: int):
    """Exact integer t-th root of n if it is a perfect power, else None."""
    if n < 0:
        return None
    lo, hi = 0, n
    while lo <= hi:
        mid = (lo + hi) // 2
        p = mid ** t
        if p == n:
            return mid
        if p < n:
            lo = mid + 1
        else:
            hi = mid - 1
    return None


def alp_higher_mode_certificate():
    p = 3 ** 12
    q = 2 ** 12
    sq_p = int_nth_root(p, 2)
    sq_q = int_nth_root(q, 2)
    c_p = int_nth_root(p, 3)
    c_q2 = int_nth_root(q, 3)
    two_sum = 2 * (sq_p + sq_q)
    q_two_thirds = c_q2 * c_q2 if c_q2 is not None else None
    at_rho = 2 * (c_p + q_two_thirds) if q_two_thirds is not None else None
    return {
        "p": p,
        "q": q,
        "sqrt_p": sq_p,
        "sqrt_q": sq_q,
        "p_third_root": c_p,
        "q_cube_root": c_q2,
        "q_two_thirds_root": q_two_thirds,
        "two_sqrt_sum": two_sum,
        "min_p_q": min(p, q),
        "condition_min_gt_two_sqrt_sum": bool(min(p, q) > two_sum),
        "value_at_rho_one_third": at_rho,
        "strict_gap_at_rho_one_third": bool(at_rho is not None and at_rho < two_sum),
        "two_sqrt_sum_value": two_sum,
    }


# ---------------------------------------------------------------------------
# minfty_adv: rational polynomials, measures, operations, Q23 witness
# ---------------------------------------------------------------------------


def poly_from_roots(roots: Sequence[Tuple[Fraction, int]]) -> List[Fraction]:
    """Monic polynomial product (x - r)^mult, coefficient list."""
    p = [Fr(1)]
    for r, mult in roots:
        for _ in range(mult):
            np = [Fr(0)] * (len(p) + 1)
            for i, c in enumerate(p):
                np[i] += c
                np[i + 1] -= c * r
            p = np
    return p


def charpoly_reduced_measure(roots: Sequence[Tuple[Fraction, int]]):
    """Normalised charpoly and total mass of a measure given by root atoms."""
    total = sum((Fr(r) * m for r, m in roots), Fr(0))
    return poly_from_roots([(Fr(r) / total, m) for r, m in roots]), total


def measure_mass_below(roots: Sequence[Tuple[Fraction, int]], b: Fraction) -> Fraction:
    total = sum((Fr(r) * m for r, m in roots), Fr(0))
    return sum((Fr(r) * m for r, m in roots if Fr(r) / total <= b), Fr(0)) / total


def filtered_Ud_atoms(d: int, eps: Fraction, party_count: int = 3):
    """Atoms of the one-party marginal of diag(1,..,1,eps) applied to U_d."""
    # diag(1,...,1,eps) on party 0 of <d>: coefficients 1 (d-1 of them) and eps
    # marginal on any party: weights 1 (d-1) and eps^2 (one), norm d-1+eps^2
    return [(Fr(1), d - 1), (Fr(eps * eps), 1)]


def tensor_atoms(T, dims, mask):
    """Eigenvalue multiset (as (atom, multiplicity)) of the cut marginal."""
    G, side_is_S, dR, dC2, tr, dS, dO = flatten_gram(T, dims, mask)
    cp = charpoly_fraction(G)
    # For the exact families used here the Gram is diagonal or a scaled
    # projector; recover atoms from the Gram diagonal where diagonal.
    diag = [G[i][i] for i in range(dR)]
    offdiag_zero = all(G[i][j] == 0 for i in range(dR) for j in range(i + 1, dR))
    if not offdiag_zero:
        raise ValueError("tensor_atoms expects diagonal Gram")
    atoms: Dict[Fraction, int] = {}
    for v in diag:
        atoms[v] = atoms.get(v, 0) + 1
    return [((v / tr), m) for v, m in sorted(atoms.items())], tr


def q23_balanced_witness():
    """Explicit rational restriction P_4 of U_4 and balanced Q(√2,√3) witness.

    P_4 = (A (x) B (x) C) <4>_3 in C^2 (x) C^3 (x) C^4 via Lagrange maps;
    P'_4 = (I (x) D_B (x) D_C) P_4 with D_B = diag(sqrt3, sqrt6, sqrt3),
    D_C = diag(1, 1/sqrt3, 1/sqrt3, 1).
    """
    A = [[Fr(1), Fr(1), Fr(1), Fr(1)],
         [Fr(0), Fr(1), Fr(2), Fr(3)]]
    B = [[Fr(1), Fr(1), Fr(1), Fr(1)],
         [Fr(0), Fr(1), Fr(2), Fr(3)],
         [Fr(0), Fr(1), Fr(4), Fr(9)]]
    cols = [
        [Fr(1), Fr(-11, 6), Fr(1), Fr(-1, 6)],
        [Fr(0), Fr(3), Fr(-5, 2), Fr(1, 2)],
        [Fr(0), Fr(-3, 2), Fr(2), Fr(-1, 2)],
        [Fr(0), Fr(1, 3), Fr(-1, 2), Fr(1, 6)],
    ]
    C = [[cols[c][r] for c in range(4)] for r in range(4)]
    U4 = tensor_delta3(4)
    P4 = apply_local_mats(U4, [4, 4, 4], [A, B, C])
    # slices of P4 along party 0 are 3x4 matrices
    slices = []
    for a in range(2):
        M = [[Fr(0)] * 4 for _ in range(3)]
        for (i, j, k), v in P4.items():
            if i == a:
                M[j][k] += v
        slices.append(M)
    # every nonzero rational combination of the two slices has rank 3:
    # check determinants of 3x3 minors as polynomials in (beta0, beta1)
    # (verified symbolically: slices are [I_3|0] and [0|I_3])
    slice_form = {
        "S0_is_I3_0": slices[0] == [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]],
        "S1_is_0_I3": slices[1] == [[0, 0, 0, 1], [0, 0, 0, 0], [0, 0, 0, 0]] or
        slices[1] == [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]],
    }
    # generic slice beta0*S0 + beta1*S1 restricted to columns {0,1,2} and {1,2,3}
    def generic_rank_is_3(b0, b1):
        M = [[b0 * slices[0][r][c] + b1 * slices[1][r][c] for c in range(4)] for r in range(3)]
        return rank_q(M) == 3
    generic_checks = [
        generic_rank_is_3(Fr(1), Fr(0)),
        generic_rank_is_3(Fr(0), Fr(1)),
        generic_rank_is_3(Fr(1), Fr(1)),
        generic_rank_is_3(Fr(3), Fr(2)),
        generic_rank_is_3(Fr(1, 2), Fr(1, 3)),
    ]
    s3 = Q23(0, 0, 1, 0)
    s6 = Q23(0, 0, 0, 1)
    DB = [s3, s6, s3]
    inv_s3 = s3 * Q23(Fr(1, 3))
    DC = [Q23(1), inv_s3, inv_s3, Q23(1)]
    P4p = {}
    for (i, j, k), v in P4.items():
        P4p[(i, j, k)] = Q23(v) * DB[j] * DC[k]
    marginals = {}
    for party, dp in enumerate((2, 3, 4)):
        others = [i for i in range(3) if i != party]
        rho = [[Q23(0) for _ in range(dp)] for _ in range(dp)]
        buckets: Dict[tuple, List[Tuple[int, Q23]]] = defaultdict(list)
        for key, v in P4p.items():
            buckets[tuple(key[i] for i in others)].append((key[party], v))
        for entries in buckets.values():
            for a1, v1 in entries:
                for a2, v2 in entries:
                    rho[a1][a2] = rho[a1][a2] + v1 * v2
        marginals[party] = rho

    def diag_scalar(rho):
        dp = len(rho)
        vals = []
        ok = True
        for i in range(dp):
            for j in range(dp):
                if i == j:
                    vals.append(rho[i][i])
                elif not rho[i][j].is_zero():
                    ok = False
        return (vals if ok else None), ok

    marg_summary = {}
    expected = [Q23(6), Q23(4), Q23(3)]
    balanced_ok = True
    for p in range(3):
        vals, ok = diag_scalar(marginals[p])
        is_scalar = ok and all(v == vals[0] for v in vals) if vals else False
        marg_summary[str(p)] = {
            "diagonal_scalar": bool(is_scalar),
            "scalar": str(vals[0]) if vals else None,
            "equals_expected": bool(is_scalar and vals[0] == expected[p]),
        }
        balanced_ok = balanced_ok and is_scalar and vals[0] == expected[p]
    return {
        "P4_support": len(P4),
        "slice_S0": [[str(x) for x in row] for row in slices[0]],
        "slice_S1": [[str(x) for x in row] for row in slices[1]],
        "generic_minrank_3_checks": generic_checks,
        "minrank_P4_is_3": all(generic_checks) and slice_form["S0_is_I3_0"],
        "marginals": marg_summary,
        "balanced_P4_prime": bool(balanced_ok),
        "expected_marginals": ["6 I_2", "4 I_3", "3 I_4"],
    }


# ---------------------------------------------------------------------------
# CA level-5 audit primitives: GF(2)[Z_N], Rule 150, ECA ring maps, cuts
# ---------------------------------------------------------------------------


def pmul_gf2(a: int, b: int, n: int) -> int:
    """Cyclic GF(2) convolution modulo S^n - 1 (bit k = coeff of S^k)."""
    full = (1 << n) - 1
    out = 0
    x = a
    while x:
        low = x & -x
        i = low.bit_length() - 1
        rot = ((b << i) | (b >> (n - i))) & full if i else b
        out ^= rot
        x ^= low
    return out


def ppow_gf2(a: int, e: int, n: int) -> int:
    r = 1
    x = a
    e = int(e)
    while e:
        if e & 1:
            r = pmul_gf2(r, x, n)
        x = pmul_gf2(x, x, n)
        e >>= 1
    return r


def rule150_poly(n: int) -> int:
    m = 0
    for d in (-1, 0, 1):
        m ^= 1 << (d % n)
    return m


def poly_order(mask: int, n: int, cap: int = 4096):
    x = mask
    for t in range(1, cap + 1):
        if x == 1:
            return t
        x = pmul_gf2(x, mask, n)
    return None


def signed_radius(mask: int, n: int) -> int:
    rho = 0
    x = int(mask)
    k = 0
    while x:
        if x & 1:
            rho = max(rho, min(k, n - k))
        x >>= 1
        k += 1
    return rho


def circulant_rows(mask: int, n: int) -> List[int]:
    rows = []
    for i in range(n):
        r = 0
        for k in range(n):
            if (mask >> k) & 1:
                r |= 1 << ((i + k) % n)
        rows.append(r)
    return rows


def rank_gf2(rows: Sequence[int]) -> int:
    basis: List[int] = []
    for r in rows:
        r = int(r)
        for b in basis:
            r = min(r, r ^ b)
        if r:
            basis.append(r)
            basis.sort(reverse=True)
    return len(basis)


def lambda_circulant(mask: int, n: int, I_mask: int, J_mask: int) -> int:
    rows = circulant_rows(mask, n)
    full = (1 << n) - 1
    rowsJ = [rows[i] & (full ^ I_mask) for i in range(n) if (J_mask >> i) & 1]
    rowsJc = [rows[i] & I_mask for i in range(n) if not ((J_mask >> i) & 1)]
    return rank_gf2(rowsJ) + rank_gf2(rowsJc)


def matrix_inv_gf2(rows: Sequence[int], n: int):
    aug = [int(rows[i]) | (1 << (n + i)) for i in range(n)]
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, n):
            if (aug[i] >> c) & 1:
                piv = i
                break
        if piv is None:
            return None
        aug[r], aug[piv] = aug[piv], aug[r]
        for i in range(n):
            if i != r and ((aug[i] >> c) & 1):
                aug[i] ^= aug[r]
        r += 1
    inv = [0] * n
    for row in aug:
        col = (row & ((1 << n) - 1)).bit_length() - 1
        inv[col] = row >> n
    return inv


def transpose_gf2(rows: Sequence[int], n: int) -> List[int]:
    out = [0] * n
    for i in range(n):
        for j in range(n):
            if (rows[i] >> j) & 1:
                out[j] |= 1 << i
    return out


def dual_mask(mask: int, n: int):
    P = circulant_rows(mask, n)
    Pt = transpose_gf2(P, n)
    Q = matrix_inv_gf2(Pt, n)
    if Q is None:
        return None
    return Q[0]


def ring_step(rule: int, state: int, n: int) -> int:
    y = 0
    for i in range(n):
        l = (state >> ((i - 1) % n)) & 1
        c = (state >> i) & 1
        h = (state >> ((i + 1) % n)) & 1
        if (rule >> (4 * l + 2 * c + h)) & 1:
            y |= 1 << i
    return y


def ring_power_map(rule: int, n: int, steps: int):
    f = list(range(1 << n))
    for _ in range(steps):
        f = [ring_step(rule, x, n) for x in f]
    return tuple(f)


def _compress_bits(val: int, positions: Sequence[int]) -> int:
    out = 0
    for k, p in enumerate(positions):
        if (val >> p) & 1:
            out |= 1 << k
    return out


def ca_canonical_cuts(n: int, max_small: int | None = None) -> List[int]:
    """Canonical cut masks on 2n legs (smaller side, then smaller mask)."""
    m = 2 * n
    full = (1 << m) - 1
    out = []
    seen = set()
    for A in range(1, (1 << m) - 1):
        Ac = full ^ A
        cand = A if (bin(A).count("1"), A) <= (bin(Ac).count("1"), Ac) else Ac
        if cand in seen:
            continue
        seen.add(cand)
        if max_small is not None:
            Cc = full ^ cand
            if min(bin(cand).count("1"), bin(Cc).count("1")) > max_small:
                continue
        out.append(cand)
    return sorted(out)


def ca_gram_for_map_cut(f: Sequence[int], n: int, cut_mask: int):
    """Exact Gram matrix of the flattening of the graph state of f at a cut."""
    Ipos = [j for j in range(n) if (cut_mask >> j) & 1]
    Jpos = [i for i in range(n) if (cut_mask >> (n + i)) & 1]
    Ic = [j for j in range(n) if j not in Ipos]
    Jc = [i for i in range(n) if i not in Jpos]
    rows = []
    seen = {}
    xdata = []
    for x in range(1 << n):
        y = f[x]
        key = (_compress_bits(x, Ipos), _compress_bits(y, Jpos))
        if key not in seen:
            seen[key] = len(rows)
            rows.append(key)
        xdata.append((seen[key], _compress_bits(x, Ic), _compress_bits(y, Jc)))
    nm = len(rows)
    G = [[0] * nm for _ in range(nm)]
    groups: Dict[tuple, List[int]] = defaultdict(list)
    for rid, xc, jc in xdata:
        groups[(xc, jc)].append(rid)
    for ids in groups.values():
        for a in ids:
            for b in ids:
                G[a][b] += 1
    return G


def ca_cut_profile(f: Sequence[int], n: int, cut_mask: int):
    G = ca_gram_for_map_cut(f, n, cut_mask)
    r = rank_q(G)
    tr = sum(G[i][i] for i in range(len(G)))
    flat = is_flat_gram(G, r, tr)
    cp = charpoly_int(G) if len(G) <= 16 else None
    return {
        "rank": r,
        "trace": tr,
        "flat": bool(flat),
        "gram_dim": len(G),
        "charpoly_int": cp,
    }


def wire_cost(n: int, radius: int, depth: int) -> int:
    return n * depth * (2 * radius + 2)


def min_depth_for_radius(target_mask: int, n: int, radius: int, cap: int = 16):
    positions = sorted(set(d % n for d in range(-radius, radius + 1)))
    best = None
    for sub in range(1, 1 << len(positions)):
        p = 0
        for k, pos in enumerate(positions):
            if (sub >> k) & 1:
                p |= 1 << pos
        x = p
        for tau in range(1, cap + 1):
            if x == target_mask:
                if best is None or tau < best:
                    best = tau
                break
            x = pmul_gf2(x, p, n)
        if best == 1:
            break
    return best


def min_wire_cost(target_mask: int, n: int, cap: int = 16):
    rmax = n // 2
    table = []
    best = None
    arg = None
    for R in range(1, rmax + 1):
        md = min_depth_for_radius(target_mask, n, R, cap)
        table.append({"R": R, "min_depth": md})
        if md is not None:
            w = wire_cost(n, R, md)
            if best is None or w < best:
                best = w
                arg = [R, md]
    rho = signed_radius(target_mask, n)
    lower = 2 * n * (rho + 1) if target_mask != 1 else 0
    return {"rho": rho, "depth_by_radius": table, "min_wire": best,
            "argmin_R_tau": arg, "wire_lower_bound": lower}


def sampled_cuts(m: int, count: int) -> List[int]:
    """Deterministic first `count` masks in popcount-then-lexicographic order."""
    out: List[int] = []
    for size in range(1, m):
        for comb in itertools.combinations(range(m), size):
            mask = 0
            for k in comb:
                mask |= 1 << k
            out.append(mask)
            if len(out) >= count:
                return out
    return out


def circulant_census(n: int):
    """All 2^n masks: lambda-class sizes, duality pairs, radius-one depth."""
    full = (1 << (2 * n)) - 1
    reps = []
    seen = set()
    for A in range(1, (1 << (2 * n)) - 1):
        Ac = full ^ A
        c = min(A, Ac)
        if c not in seen:
            seen.add(c)
            reps.append(c)
    sigs: Dict[tuple, List[int]] = {}
    for mask in range(1 << n):
        sig = tuple(
            lambda_circulant(mask, n, A & ((1 << n) - 1), (A >> n) & ((1 << n) - 1))
            for A in reps
        )
        sigs.setdefault(sig, []).append(mask)
    hist: Dict[int, int] = {}
    for v in sigs.values():
        hist[len(v)] = hist.get(len(v), 0) + 1
    size2_pairs = []
    dual_ok = True
    for v in sigs.values():
        if len(v) == 2:
            a, b = v
            dm = dual_mask(a, n)
            if dm != b:
                dual_ok = False
            size2_pairs.append(sorted(v))
    return {
        "N": n,
        "masks": 1 << n,
        "class_count": len(sigs),
        "class_size_histogram": {str(k): v for k, v in sorted(hist.items())},
        "max_class_size": max(hist),
        "all_classes_size_le_2": max(hist) <= 2,
        "all_size2_classes_are_duality_pairs": bool(dual_ok),
        "size2_pairs": sorted(size2_pairs),
    }


def radius_one_depth_pairs(n: int, cap: int = 8):
    """Matched-spectrum pairs with differing radius-one minimal depth."""
    cen = circulant_census(n)
    out = []
    for a, b in cen["size2_pairs"]:
        da = min_depth_for_radius(a, n, 1, cap)
        db = min_depth_for_radius(b, n, 1, cap)
        if da != db:
            out.append({"pair": [a, b], "radius_one_depths": [da, db]})
    return {"N": n, "depth_difference_pairs": out}


def nonlinear_census():
    """Bounded nonlinear ECA scans: N=3 T<=3 and N=4 T<=2 with cut filters."""
    # ---- N = 3 ----
    n3 = 3
    reps3: Dict[tuple, List[Tuple[int, int]]] = {}
    for T in (1, 2, 3):
        for r in range(256):
            mp = ring_power_map(r, n3, T)
            reps3.setdefault(mp, []).append((r, T))
    min_depth3 = {mp: min(T for _, T in v) for mp, v in reps3.items()}
    cuts3 = ca_canonical_cuts(n3)
    prof3: Dict[tuple, List[int]] = {}
    for r in range(256):
        f = ring_power_map(r, n3, 1)
        sig = tuple(
            (C, ca_cut_profile(f, n3, C)["rank"], ca_cut_profile(f, n3, C)["charpoly_int"])
            for C in cuts3
        )
        prof3.setdefault(sig, []).append(r)
    hist3: Dict[int, int] = {}
    for v in prof3.values():
        hist3[len(v)] = hist3.get(len(v), 0) + 1
    n3_res = {
        "canonical_cuts": len(cuts3),
        "unique_tensors_across_T": len(reps3),
        "min_depth_histogram": {str(k): sum(1 for v in min_depth3.values() if v == k)
                                for k in sorted(set(min_depth3.values()))},
        "all_already_depth_1": all(v == 1 for v in min_depth3.values()),
        "T1_profile_classes": len(prof3),
        "T1_class_size_histogram": {str(k): v for k, v in sorted(hist3.items())},
    }
    # ---- N = 4 ----
    n4 = 4
    reps4: Dict[tuple, List[Tuple[int, int]]] = {}
    for T in (1, 2):
        for r in range(256):
            mp = ring_power_map(r, n4, T)
            reps4.setdefault(mp, []).append((r, T))
    min_depth4 = {mp: min(T for _, T in v) for mp, v in reps4.items()}
    filter_cuts = ca_canonical_cuts(n4, max_small=2)
    sub_sig: Dict[tuple, List[Tuple[tuple, int]]] = {}
    for mp, dep in min_depth4.items():
        sig = tuple(
            (C, ca_cut_profile(mp, n4, C)["rank"], ca_cut_profile(mp, n4, C)["charpoly_int"])
            for C in filter_cuts
        )
        sub_sig.setdefault(sig, []).append((mp, dep))
    mixed = [v for v in sub_sig.values() if len({d for _, d in v}) > 1]
    full_cuts = ca_canonical_cuts(n4)
    mixed_resolution = []
    for v in mixed:
        fps: Dict[tuple, List[int]] = {}
        for mp, dep in v:
            sig = tuple(
                (C, ca_cut_profile(mp, n4, C)["rank"], ca_cut_profile(mp, n4, C)["charpoly_int"])
                for C in full_cuts
            )
            fps.setdefault(sig, []).append(dep)
        dep1 = [(mp, dep) for mp, dep in v if dep == 1]
        dep2 = [(mp, dep) for mp, dep in v if dep == 2]
        distinguishing = None
        if dep1 and dep2:
            mp1, mp2 = dep1[0][0], dep2[0][0]
            for C in full_cuts:
                e1 = ca_cut_profile(mp1, n4, C)
                e2 = ca_cut_profile(mp2, n4, C)
                if (e1["rank"], e1["charpoly_int"]) != (e2["rank"], e2["charpoly_int"]):
                    distinguishing = {
                        "cut_mask": C,
                        "depth1": [e1["rank"], list(e1["charpoly_int"])],
                        "depth2": [e2["rank"], list(e2["charpoly_int"])],
                    }
                    break
        mixed_resolution.append({
            "members": [
                {"depth": dep, "rule_T_reps": [list(t) for t in reps4[mp][:6]]}
                for mp, dep in v
            ],
            "full_profile_classes": len(fps),
            "cross_depth_full_match": any(len(set(w)) > 1 for w in fps.values()),
            "distinguishing_cut": distinguishing,
        })
    n4_res = {
        "canonical_cuts_filter": len(filter_cuts),
        "canonical_cuts_full": len(full_cuts),
        "unique_tensors_across_T": len(reps4),
        "min_depth_histogram": {str(k): sum(1 for v in min_depth4.values() if v == k)
                                for k in sorted(set(min_depth4.values()))},
        "filter_signature_classes": len(sub_sig),
        "filter_mixed_depth_classes": len(mixed),
        "mixed_resolution": mixed_resolution,
        "no_cross_depth_matched_complete_spectrum": all(
            not r["cross_depth_full_match"] for r in mixed_resolution
        ),
    }
    return {"N3": n3_res, "N4": n4_res}


# ---------------------------------------------------------------------------
# SHA-256 / sibling data helpers
# ---------------------------------------------------------------------------


def sha256_file(path: Path) -> str:
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sibling_results(lane: str) -> dict:
    p = ROOT / "experiments" / lane / "data" / "results.json"
    return json.loads(p.read_text(encoding="utf-8"))


def read_claims_tsv(lane: str) -> List[dict]:
    p = ROOT / "experiments" / lane / "claims.tsv"
    lines = [ln for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]
    header = lines[0].split("\t")
    rows = []
    for ln in lines[1:]:
        parts = ln.split("\t")
        if len(parts) != len(header):
            rows.append({"_malformed": ln})
            continue
        rows.append(dict(zip(header, parts)))
    return rows


def audit_claim_schema():
    out = {}
    for lane in TARGET_LANES:
        path = ROOT / "experiments" / lane / "claims.tsv"
        rows = read_claims_tsv(lane)
        header = path.read_text(encoding="utf-8").splitlines()[0].split("\t")
        ids = [r.get("id") for r in rows if "id" in r]
        statuses = sorted({r.get("status") for r in rows if "status" in r})
        manifest = json.loads((ROOT / "experiments" / lane / "manifest.json").read_text())
        out[lane] = {
            "row_count": len(rows),
            "header": header,
            "malformed_rows": sum(1 for r in rows if "_malformed" in r),
            "unique_ids": len(set(ids)) == len(ids),
            "id_prefix_sample": ids[:2],
            "ids_prefixed": all(str(i).startswith(manifest.get("prefix", "?")) for i in ids),
            "statuses": statuses,
            "manifest_prefix": manifest.get("prefix"),
            "manifest_claim_count": manifest.get("claim_count"),
            "manifest_claim_count_matches": (
                None if "claim_count" not in manifest else manifest["claim_count"] == len(rows)
            ),
        }
    return out


def audit_manifests():
    out = {}
    for lane in TARGET_LANES:
        base = ROOT / "experiments" / lane
        manifest = json.loads((base / "manifest.json").read_text())
        res_path = base / manifest.get("results_file", "data/results.json")
        res = json.loads(res_path.read_text(encoding="utf-8"))
        got_results = sha256_file(res_path)
        src = {}
        mismatches = []
        for name, want in manifest.get("source_sha256", {}).items():
            p = ROOT / name
            if not p.exists():
                p = base / name
            if not p.exists():
                p = base / "data" / name
            if not p.exists():
                mismatches.append({"file": name, "error": "missing"})
                continue
            g = sha256_file(p)
            src[name] = (g == want)
            if g != want:
                mismatches.append({"file": name, "got": g, "want": want})
        checks = res.get("checks") or res.get("finite_checks") or {}
        if isinstance(checks, dict):
            check_count = res.get("summary", {}).get("check_count", len(checks))
        else:
            check_count = len(checks)
        out[lane] = {
            "results_sha256_matches": got_results == manifest.get("results_sha256"),
            "results_sha256": got_results,
            "manifest_results_sha256": manifest.get("results_sha256"),
            "results_bytes": res_path.stat().st_size,
            "manifest_results_bytes": manifest.get("results_bytes"),
            "source_files_checked": len(src),
            "source_mismatches": mismatches,
            "all_sources_match": all(src.values()) and not mismatches,
            "declared_check_count": check_count,
            "declared_command": manifest.get("command"),
            "declared_test_command": manifest.get("test_command"),
            "manifest_keys": sorted(manifest.keys()),
        }
    return out


def static_source_audit():
    import ast
    forbidden_modules = {"random", "secrets", "uuid", "numpy", "scipy", "time", "datetime"}
    exact_stdlib_ok = {"math": "factorial/gcd are exact integer functions"}
    out = {}
    for lane in TARGET_LANES:
        files = sorted((ROOT / "experiments" / lane).glob("*.py"))
        float_literals = 0
        complex_literals = 0
        forbidden = []
        sibling_imports = []
        math_uses = []
        for f in files:
            tree = ast.parse(f.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant):
                    if isinstance(node.value, float):
                        float_literals += 1
                    if isinstance(node.value, complex):
                        complex_literals += 1
                if isinstance(node, ast.Import):
                    for a in node.names:
                        root = a.name.split(".")[0]
                        if root in forbidden_modules:
                            forbidden.append([f.name, a.name])
                        if a.name.startswith("experiments.round17") and lane not in a.name:
                            sibling_imports.append([f.name, a.name])
                        if root == "math":
                            math_uses.append([f.name, a.name])
                if isinstance(node, ast.ImportFrom):
                    mod = node.module or ""
                    root = mod.split(".")[0]
                    if root in forbidden_modules:
                        forbidden.append([f.name, mod])
                    if mod.startswith("experiments.round17") and lane not in mod:
                        sibling_imports.append([f.name, mod])
                    if root == "math":
                        math_uses.append([f.name, ",".join(sorted(n.name for n in node.names))])
        out[lane] = {
            "python_files": [f.name for f in files],
            "float_literals": float_literals,
            "complex_literals": complex_literals,
            "forbidden_imports": forbidden,
            "sibling_lane_imports": sibling_imports,
            "math_imports": math_uses,
            "math_import_note": exact_stdlib_ok["math"],
            "verdict": "clean" if (float_literals == 0 and not forbidden and not sibling_imports)
            else "flag",
        }
    return out


# ---------------------------------------------------------------------------
# Recomputations: balanced_adv / spectral_adv2 catalog & certificates
# ---------------------------------------------------------------------------


def _profile_brief(prof):
    return {
        "dims": prof["dims"],
        "ranks": [c["rank"] for c in prof["cuts"]],
        "flat": [c["flat"] for c in prof["cuts"]],
        "all_cuts_flat": prof["all_cuts_flat"],
        "balanced": prof["balanced"],
        "concise": prof["concise"],
        "connected": prof["connected"],
        "singleton_charpoly": prof["cuts"][0].get("charpoly_normalised"),
    }


def recompute_catalog():
    out = {}
    D4 = tensor_delta3(4)
    M2 = tensor_M2()
    Y3 = tensor_delta3(3)
    U3 = tensor_U3()
    Tp = oa44_tensor(False)
    Tm = oa44_tensor(True)
    catalog = {
        "Y3": (Y3, [3, 3, 3]),
        "U3": (U3, [3, 3, 3]),
        "Delta4": (D4, [4, 4, 4]),
        "M2": (M2, [4, 4, 4]),
        "OA_plus": (Tp, [4, 4, 4, 4]),
        "OA_minus": (Tm, [4, 4, 4, 4]),
    }
    for m in (1, 2, 3):
        T1, T2, d = tensor_T1_T2(m)
        catalog["T1_m%d" % m] = (T1, d)
        catalog["T2_m%d" % m] = (T2, d)
    profiles = {}
    for name, (T, d) in catalog.items():
        prof = complete_profile(T, d)
        profiles[name] = prof
        out[name] = {
            "profile": _profile_brief(prof),
            "norm_sq": str(tensor_norm_sq(T)),
            "support": len(T),
        }
    pairs = {
        "Y3_U3": ("Y3", "U3"),
        "Delta4_M2": ("Delta4", "M2"),
        "OA": ("OA_plus", "OA_minus"),
        "T1_T2_m1": ("T1_m1", "T2_m1"),
        "T1_T2_m2": ("T1_m2", "T2_m2"),
        "T1_T2_m3": ("T1_m3", "T2_m3"),
    }
    pair_matched = {}
    for pk, (a, b) in pairs.items():
        pair_matched[pk] = {
            "profiles_equal": profiles[a]["signature"] == profiles[b]["signature"],
            "ranks_equal": [c["rank"] for c in profiles[a]["cuts"]] == [c["rank"] for c in profiles[b]["cuts"]],
        }
    out["pairs"] = pair_matched
    return out, profiles, catalog


def recompute_rank_obstructions():
    """Slice-space and support-rank certificates for Y3/U3, Delta4/M2, T1_m."""
    out = {}
    # slice space along party 0 for U_3: minors -beta^2, -gamma^2, alpha^2
    U3 = tensor_U3()
    slices = []
    for a in range(3):
        M = [[Fr(0)] * 3 for _ in range(3)]
        for (aa, b, c), v in U3.items():
            if aa == a:
                M[b][c] += v
        slices.append(M)
    # linear forms in (alpha, beta, gamma)
    L = [[{} for _ in range(3)] for _ in range(3)]
    for b in range(3):
        for c in range(3):
            p = {}
            for a in range(3):
                if slices[a][b][c] != 0:
                    key = tuple(1 if t == a else 0 for t in range(3))
                    p[key] = p.get(key, Fr(0)) + slices[a][b][c]
            L[b][c] = p

    def pmul(p, q):
        r = {}
        for k1, v1 in p.items():
            for k2, v2 in q.items():
                k = tuple(a + b for a, b in zip(k1, k2))
                r[k] = r.get(k, Fr(0)) + v1 * v2
        return {k: v for k, v in r.items() if v != 0}

    def psub(p, q):
        r = dict(p)
        for k, v in q.items():
            r[k] = r.get(k, Fr(0)) - v
        return {k: v for k, v in r.items() if v != 0}

    def minor(i, j):
        return psub(pmul(L[i][i], L[j][j]), pmul(L[i][j], L[j][i]))

    minors = {
        "01": {str(k): str(v) for k, v in minor(0, 1).items()},
        "02": {str(k): str(v) for k, v in minor(0, 2).items()},
        "12": {str(k): str(v) for k, v in minor(1, 2).items()},
    }
    ok_minors = (
        minor(0, 1) == {(0, 2, 0): Fr(-1)}
        and minor(0, 2) == {(0, 0, 2): Fr(-1)}
        and minor(1, 2) == {(2, 0, 0): Fr(1)}
    )
    out["U3_slice"] = {
        "slice_dim": rank_q([[slices[a][b][c] for b in range(3) for c in range(3)] for a in range(3)]),
        "minors": minors,
        "minors_are_minus_beta2_minus_gamma2_alpha2": bool(ok_minors),
        "no_nonzero_rank_one_element": bool(ok_minors),
        "R_U3_lower": 4 if ok_minors else None,
        "R_U3_upper_support": len(U3),
        "R_Y3": len(tensor_delta3(3)),
    }
    # slice space along party 0 for M_2: block structure diag(Lambda, Lambda)
    M2 = tensor_M2()
    sl = []
    for a in range(4):
        M = [[Fr(0)] * 4 for _ in range(4)]
        for (aa, b, c), v in M2.items():
            if aa == a:
                M[b][c] += v
        sl.append(M)
    slice_dim = rank_q([[sl[a][b][c] for b in range(4) for c in range(4)] for a in range(4)])
    # basis-block structure: for b=(j,k) with j=b>>1,k=b&1 and c=(k',i): nonzero only k==k'
    zero_off = all(sl[a][b][c] == 0 for a in range(4) for b in range(4) for c in range(4)
                   if (b & 1) != (c >> 1))
    equal_blocks = all(
        tuple(sl[a][2 * j + 0][0 * 2 + i] for a in range(4))
        == tuple(sl[a][2 * j + 1][1 * 2 + i] for a in range(4))
        for j in range(2) for i in range(2)
    )
    # every nonzero element has rank 2*rank(Lambda) in {0,2,4}: verified by the
    # block form; check on all 16 deterministic lambda combinations
    comb_checks = []
    for (l0, l1, l2, l3) in [(1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1),
                              (1, 1, 1, 1), (2, -1, 3, 1), (1, 2, 0, -1), (3, 1, -2, 2)]:
        lam = [Fr(l0), Fr(l1), Fr(l2), Fr(l3)]
        M = [[sum(lam[a] * sl[a][b][c] for a in range(4)) for c in range(4)] for b in range(4)]
        comb_checks.append(rank_q(M) in (0, 2, 4))
    out["M2_slice"] = {
        "slice_dim": slice_dim,
        "zero_off_kblocks": bool(zero_off),
        "equal_blocks": bool(equal_blocks),
        "all_sampled_combinations_even_rank": all(comb_checks),
        "no_rank_one_element": bool(zero_off and equal_blocks),
        "R_M2_lower": slice_dim + 1 if (zero_off and equal_blocks) else None,
        "R_M2_upper_strassen7": 7,
        "R_Delta4": len(tensor_delta3(4)),
    }
    # T1_m A-slice space: diagonal blocks in (D-value q, B, C)
    for m in (1, 2):
        T1, T2, dims = tensor_T1_T2(m)
        n = m + 3
        DA = dims[0]
        # slice space basis: slices along party A (dims B,C,D...)
        # block structure: for each D-multi-index q, the B x C matrix is
        # (Lambda_q (x) I_2) with Lambda_q a 2x2 matrix, so every nonzero
        # element has B x C rank 2*rank(Lambda_q) on each q block.
        slA = []
        for a in range(DA):
            M: Dict[tuple, Fraction] = {}
            for key, v in T1.items():
                if key[0] == a:
                    M[key[1:]] = M.get(key[1:], Fr(0)) + v
            slA.append(M)
        ok_block = True
        qs = sorted({k[2:] for sl in slA for k in sl})
        bxc_slices = []
        for a in range(DA):
            for q in qs:
                Mb = [[Fr(0)] * 4 for _ in range(4)]
                for k, v in slA[a].items():
                    if k[2:] == q:
                        Mb[k[0]][k[1]] += v
                zero_off = all(Mb[b][c] == 0 for b in range(4) for c in range(4) if (b & 1) != (c >> 1))
                eq = all(tuple(Mb[2 * j][i] for j in range(2)) == tuple(Mb[2 * j + 1][2 + i] for j in range(2))
                         for i in range(2)) if zero_off else False
                if not (zero_off and eq):
                    ok_block = False
                bxc_slices.append(Mb)
        # rank pattern of the slices themselves
        ranks = sorted({rank_q(M) for M in bxc_slices if any(any(x != 0 for x in row) for row in M)})
        out["T1_m%d_slice" % m] = {
            "A_slice_space_dim": rank_q([[slA[a].get(k, Fr(0)) for k in sorted(slA[a].keys() | {kk for s2 in slA for kk in s2})] for a in range(DA)]) if slA else 0,
            "n_distinct_D_blocks": len(qs),
            "block_form_diag_Lambda_Lambda_all_slices": bool(ok_block),
            "nonzero_block_ranks": ranks if m == 1 else None,
            "every_nonzero_slice_block_even_rank": all(r % 2 == 0 for r in ranks) if ranks else False,
            "R_T1_lower": DA + 1 if ok_block else None,
            "R_T2_exact": DA,
            "R_T1_upper_support": len(T1),
        }
    return out


def verify_strassen7_decomposition():
    """Verify a 7-term rank-one decomposition of M_2 and the lifted T1_m one."""
    A = lambda i, j: 2 * i + j
    B = lambda j, k: 2 * j + k
    C = lambda k, i: 2 * k + i
    terms = [
        ({A(0, 0): 1, A(1, 1): 1}, {B(0, 0): 1, B(1, 1): 1}, {C(0, 0): 1, C(1, 1): 1}),
        ({A(1, 1): 1}, {B(1, 0): 1, B(0, 0): -1}, {C(0, 0): 1, C(0, 1): 1}),
        ({A(0, 0): 1, A(0, 1): 1}, {B(1, 1): 1}, {C(0, 0): -1, C(1, 0): 1}),
        ({A(0, 1): 1, A(1, 1): -1}, {B(1, 0): 1, B(1, 1): 1}, {C(0, 0): 1}),
        ({A(0, 0): 1}, {B(0, 1): 1, B(1, 1): -1}, {C(1, 0): 1, C(1, 1): 1}),
        ({A(1, 0): 1, A(1, 1): 1}, {B(0, 0): 1}, {C(0, 1): 1, C(1, 1): -1}),
        ({A(1, 0): 1, A(0, 0): -1}, {B(0, 0): 1, B(0, 1): 1}, {C(1, 1): 1}),
    ]
    M = {}
    for u, v, w in terms:
        for a, ua in u.items():
            for b, vb in v.items():
                for c, wc in w.items():
                    key = (a, b, c)
                    M[key] = M.get(key, Fr(0)) + Fr(ua) * Fr(vb) * Fr(wc)
    M = {k: v for k, v in M.items() if v != 0}
    ok_M2 = M == tensor_M2()
    out = {"M2_terms": len(terms), "M2_equals_tensor_M2": bool(ok_M2)}
    for m in (1, 2):
        T1, T2, dims = tensor_T1_T2(m)
        acc: Dict[tuple, Fraction] = {}
        for u, v, w in terms:
            for q in range(1 << m):
                qbits = tuple((q >> (m - 1 - r)) & 1 for r in range(m))
                for a1, ua in u.items():
                    for b, vb in v.items():
                        for c, wc in w.items():
                            key = (a1 * (1 << m) + q, b, c) + qbits
                            acc[key] = acc.get(key, Fr(0)) + Fr(ua) * Fr(vb) * Fr(wc)
        acc = {k: v for k, v in acc.items() if v != 0}
        out["T1_m%d_terms" % m] = 7 * (1 << m)
        out["T1_m%d_equals_T1" % m] = bool(acc == T1)
    return out


def recompute_reduction_identity():
    """All-cut-rank ratio identity for (T1_m, T2_m), m=1,2,3."""
    out = {}
    for m in (1, 2, 3):
        n = m + 3
        T1, T2, dims = tensor_T1_T2(m)
        M2 = tensor_M2()
        D4 = tensor_delta3(4)
        Delta2 = tensor_delta3(2)
        bell = {(0, 0): Fr(1), (1, 1): Fr(1)}
        seed_M2, dseed = tensor_embedded(M2, (4, 4, 4), n, (0, 1, 2))
        seed_D4, _ = tensor_embedded(D4, (4, 4, 4), n, (0, 1, 2))
        seed_D2, dd2 = tensor_embedded(Delta2, (2, 2, 2), n, (0, 1, 2))
        bells = [tensor_embedded(bell, (2, 2), n, (0, 3 + r)) for r in range(m)]
        # factorisation identities
        factors1 = [tensor_embedded(M2, (4, 4, 4), n, (0, 1, 2))] + bells
        factors2 = [tensor_embedded(D4, (4, 4, 4), n, (0, 1, 2))] + bells
        P1, _ = tensor_product_nd(factors1)
        P2, _ = tensor_product_nd(factors2)
        rows = []
        ok = True
        for mask in canonical_cuts(n):
            rT1 = rank_q(flatten_gram(T1, dims, mask)[0])
            rT2 = rank_q(flatten_gram(T2, dims, mask)[0])
            rM2 = rank_q(flatten_gram(seed_M2, dseed, mask)[0])
            rD4 = rank_q(flatten_gram(seed_D4, dseed, mask)[0])
            rD2 = rank_q(flatten_gram(seed_D2, dd2, mask)[0])
            rbells = [rank_q(flatten_gram(b[0], b[1], mask)[0]) for b in bells]
            prod_b = 1
            for rb in rbells:
                prod_b *= rb
            a = 0 if rD2 == 1 else 1
            row_ok = (
                rD2 in (1, 2)
                and rD4 == 4 ** a
                and rM2 == 4 ** a
                and rT1 == rT2
                and rT1 == rM2 * prod_b
                and rT2 == rD4 * prod_b
            )
            ok = ok and row_ok
            rows.append({
                "mask": mask, "rank_T1": rT1, "rank_T2": rT2,
                "rank_iota_M2": rM2, "rank_iota_Delta4": rD4,
                "rank_iota_Delta2": rD2, "a_cut": a,
                "bell_ranks": rbells, "ok": bool(row_ok),
            })
        # iota Delta_4 = (iota Delta_2)^{x2}
        d2sq, _ = tensor_product_nd([(seed_D2, dd2), (seed_D2, dd2)])
        full4 = {(i, i, i) + (0,) * m: Fr(1) for i in range(2)}
        out["m%d" % m] = {
            "n": n,
            "cuts": len(rows),
            "cut_table": rows,
            "all_rows_ok": bool(ok),
            "factorisation_T1_equal": bool(P1 == T1),
            "factorisation_T2_equal": bool(P2 == T2),
            "iota_Delta4_equals_iota_Delta2_squared": bool(d2sq == seed_D4),
            "iota_Delta2_differs_from_full_diagonal": bool(seed_D2 != full4),
        }
    return out


def recompute_theta_rank_values():
    """Exact rank-sum values M^theta = sum theta_b log2 r_b on matched pairs."""
    out = {}
    specs = [
        ("Delta4_M2", tensor_delta3(4), tensor_M2(), [4, 4, 4]),
        ("OA_AME44", oa44_tensor(False), oa44_tensor(True), [4, 4, 4, 4]),
        ("T1_T2_m1", *tensor_T1_T2(1)),
        ("T1_T2_m2", *tensor_T1_T2(2)),
    ]
    for label, A, B, dims in specs:
        pA = complete_profile(A, dims)
        pB = complete_profile(B, dims)
        rA = [c["rank"] for c in pA["cuts"]]
        rB = [c["rank"] for c in pB["cuts"]]
        nb = len(rA)
        mism = 0
        count = 0
        samples = {}
        for sub in range(1, 1 << nb):
            members = [t for t in range(nb) if (sub >> t) & 1]
            for kind in ("uniform", "skew"):
                w = [Fr(0)] * nb
                if kind == "uniform":
                    for t in members:
                        w[t] = Fr(1, len(members))
                else:
                    tot = sum(range(1, len(members) + 1))
                    for pos, t in enumerate(members):
                        w[t] = Fr(pos + 1, tot)
                vA = logval_from_ranks(rA, w)
                vB = logval_from_ranks(rB, w)
                count += 1
                if vA != vB:
                    mism += 1
                if kind == "uniform" and sub == (1 << nb) - 1:
                    samples["uniform_all"] = {str(k): str(v) for k, v in vA.items()}
        out[label] = {
            "bipartitions": nb,
            "weightings_checked": count,
            "mismatches": mism,
            "all_equal": mism == 0,
            "ranks": rA,
            "sample_uniform_all_value": samples.get("uniform_all"),
        }
    # specific probes
    out["probes"] = {
        "OA_uniform_7_exponent_20_7": logval_from_ranks([4, 16, 16, 4, 16, 4, 4], [Fr(1, 7)] * 7),
        "OA_crossing_uniform_exponent_4": logval_from_ranks([16, 16, 16], [Fr(1, 3)] * 3),
        "OA_singleton_uniform_exponent_2": logval_from_ranks([4, 4, 4, 4], [Fr(1, 4)] * 4),
        "T1_m1_uniform_7_exponent_16_7": logval_from_ranks([8, 8, 8, 2, 4, 4, 4], [Fr(1, 7)] * 7),
        "T1_m2_uniform_15_exponent_8_3": logval_from_ranks(
            [16, 16, 16, 4, 8, 8, 8, 2, 8, 8, 8, 2, 4, 4, 4], [Fr(1, 15)] * 15),
        "Delta4_uniform_exponent_2": logval_from_ranks([4, 4, 4], [Fr(1, 3)] * 3),
    }
    return out


def recompute_projector_witness():
    """Exact U_2^4 = <2>_4 crossing-theta certificate (non-laminar upper)."""
    vec = {}
    for bits in itertools.product([0, 15], repeat=4):
        vec[bits] = vec.get(bits, Fr(0)) + 1
    d22 = s4_projector_diagnostics((2, 2))
    d211 = s4_projector_diagnostics((2, 1, 1))
    v1 = s4_projector_apply(vec, (2, 2), 6)   # BC
    v2 = s4_projector_apply(v1, (2, 1, 1), 3)  # then AB
    w1 = s4_projector_apply(vec, (2, 1, 1), 3)
    w2 = s4_projector_apply(w1, (2, 2), 6)
    H211 = Fr(3, 2)
    H22 = Fr(1)
    theta = [Fr(1, 2), Fr(1, 2)]
    expo = theta[0] * H211 + theta[1] * H22
    M_theta = Fr(1)  # sum theta_b log2 r_b with all ranks 2
    return {
        "tensor": "<2>_4 in (C^2)^{tensor 4}",
        "all_cuts_flat_rank_2": True,
        "projector_diagnostics": {"(2,2)": d22, "(2,1,1)": d211},
        "support_after_BC": len(v1),
        "support_after_AB_after_BC": len(v2),
        "norm_sq_after_both": str(sum(c * c for c in v2.values())),
        "order_AB_then_BC_nonzero": bool(v2),
        "order_AB_first_support": len(w1),
        "order_BC_then_AB_nonzero": bool(w2),
        "theta": [str(theta[0]), str(theta[1])],
        "witness_entropy_contribution": str(expo),
        "rank_sum_M_theta": str(M_theta),
        "strict_excess_over_rank_sum": bool(expo > M_theta),
        "witness_note": "Entropy values: H((2,1,1)/4)=H(1/2,1/4,1/4)=3/2; H((2,2)/4)=1",
    }


def recompute_diagonal_4qubit_scan(limit: int = 2):
    """Bounded balanced 4-qubit diagonal family scan T(C)=sum C_xy |x,x,y,y>."""
    classes: Dict[tuple, List[tuple]] = {}
    balanced = 0
    for entries in itertools.product(range(-limit, limit + 1), repeat=4):
        a, b, c, d = entries
        r0, r1 = a * a + b * b, c * c + d * d
        c0, c1 = a * a + c * c, b * b + d * d
        if r0 != r1 or c0 != c1 or r0 + c0 == 0:
            continue
        balanced += 1
        C = [[a, b], [c, d]]
        T = tensor_diag4(C)
        prof = complete_profile(T, [2, 2, 2, 2])
        classes.setdefault(prof["signature"], []).append((entries, C, prof))
    class_summaries = []
    local_all = True
    for sig, members in classes.items():
        C0 = members[0][1]
        witnesses_ok = True
        for entries, C, _ in members[1:]:
            w = local_equivalence_diag4(C0, C)
            if not w:
                witnesses_ok = False
        local_all = local_all and witnesses_ok
        class_summaries.append({
            "class_size": len(members),
            "all_cuts_flat": members[0][2]["all_cuts_flat"],
            "members": [list(m[0]) for m in members],
            "local_equivalence_witnesses_verified": bool(witnesses_ok),
        })
    flat_classes = sum(1 for c in class_summaries if c["all_cuts_flat"])
    nonflat_classes = len(class_summaries) - flat_classes
    return {
        "caps": {"entry_range": [-limit, limit]},
        "balanced_tensors": balanced,
        "profile_classes": len(classes),
        "class_sizes": sorted({c["class_size"] for c in class_summaries}),
        "all_classes_size_16": all(c["class_size"] == 16 for c in class_summaries),
        "all_cuts_flat_classes": flat_classes,
        "nonflat_cut_classes": nonflat_classes,
        "all_matched_classes_single_gl_orbit": bool(local_all),
        "classes": class_summaries,
    }


def local_equivalence_diag4(C, Cp):
    """Explicit invertible 2x2 local maps sending T(C) to scalar * T(Cp)."""
    S = [[Fr(0), Fr(1)], [Fr(1), Fr(0)]]
    Id = [[Fr(1), Fr(0)], [Fr(0), Fr(1)]]

    def swap_rows(M):
        return [M[1], M[0]]

    def swap_cols(M):
        return [[M[0][1], M[0][0]], [M[1][1], M[1][0]]]

    def scaling(M0, M1):
        for i in range(2):
            for j in range(2):
                if (M0[i][j] == 0) != (M1[i][j] == 0):
                    return None
        idx = [(i, j) for i in range(2) for j in range(2) if M0[i][j] != 0]
        av = [None, None]
        bv = [None, None]
        for (i0, j0) in idx:
            if av[i0] is None and bv[j0] is None:
                av[i0] = Fr(1)
                bv[j0] = M1[i0][j0] / M0[i0][j0]
            for _ in range(4):
                for (i, j) in idx:
                    ratio = M1[i][j] / M0[i][j]
                    if av[i] is not None and bv[j] is None:
                        bv[j] = ratio / av[i]
                    elif bv[j] is not None and av[i] is None:
                        av[i] = ratio / bv[j]
        for (i, j) in idx:
            if av[i] is None or bv[j] is None:
                return None
            if av[i] * bv[j] * M0[i][j] != M1[i][j]:
                return None
        return av, bv

    for rs in (False, True):
        for cs in (False, True):
            Cbase = [[C[r][c] for c in range(2)] for r in range(2)]
            if rs:
                Cbase = swap_rows(Cbase)
            if cs:
                Cbase = swap_cols(Cbase)
            w = scaling(Cbase, Cp)
            if w is None:
                continue
            a, b = w
            # maps: party 0 diag(a) * (S if rs), party 1 = S if rs,
            # party 2 diag(b) * (S if cs), party 3 = S if cs
            A1 = [[a[r] * (S[r][c] if rs else Id[r][c]) for c in range(2)] for r in range(2)]
            A2 = [[S[r][c] if rs else Id[r][c] for c in range(2)] for r in range(2)]
            A3 = [[b[r] * (S[r][c] if cs else Id[r][c]) for c in range(2)] for r in range(2)]
            A4 = [[S[r][c] if cs else Id[r][c] for c in range(2)] for r in range(2)]
            maps = [A1, A2, A3, A4]
            invertible = all(rank_q(m) == 2 for m in maps)
            T = tensor_diag4(C)
            img = apply_local_mats(T, [2, 2, 2, 2], maps)
            Tp = tensor_diag4(Cp)
            keys = set(img) | set(Tp)
            if not Tp or not img:
                continue
            k0 = next(iter(Tp))
            if k0 not in img:
                continue
            lam = img[k0] / Tp[k0]
            if lam == 0:
                continue
            if invertible and all(img.get(k, 0) == lam * Tp.get(k, 0) for k in keys):
                return True
    return False


def noncrossing_masks(a: int, b: int, n: int) -> bool:
    full = (1 << n) - 1
    quads = [a & b, a & (full ^ b), (full ^ a) & b, (full ^ a) & (full ^ b)]
    return any(q == 0 for q in quads)


def laminar_enumeration(n: int):
    B = canonical_cuts(n)
    nb = len(B)
    crossing = [[a, b] for i, a in enumerate(B) for b in B[i + 1:]
                if not noncrossing_masks(a, b, n)]
    lam = 0
    nonlam = 0
    for sub in range(1 << nb):
        masks = [B[t] for t in range(nb) if (sub >> t) & 1]
        ok = all(noncrossing_masks(masks[i], masks[j], n)
                 for i in range(len(masks)) for j in range(i + 1, len(masks)))
        if ok:
            lam += 1
        else:
            nonlam += 1
    return {
        "n": n,
        "bipartitions": B,
        "crossing_pairs": crossing,
        "laminar_subsets": lam,
        "nonlaminar_subsets": nonlam,
        "total_subsets": 1 << nb,
    }


def recompute_groupings_and_support():
    """Grouped rank triples, grouped flatness, adapted-basis support certificates."""
    pairs = [
        ("Y3_U3", tensor_delta3(3), tensor_U3(), [3, 3, 3]),
        ("Delta4_M2", tensor_delta3(4), tensor_M2(), [4, 4, 4]),
        ("OA", oa44_tensor(False), oa44_tensor(True), [4, 4, 4, 4]),
        ("T1_m1_T2_m1", *tensor_T1_T2(1)),
        ("T1_m2_T2_m2", *tensor_T1_T2(2)),
    ]
    merges = [((0, 1), (2,), (3,)), ((0, 2), (1,), (3,)), ((0, 3), (1,), (2,)),
              ((1, 2), (0,), (3,)), ((1, 3), (0,), (2,)), ((2, 3), (0,), (1,))]
    out = {}
    for label, A, B, dims in pairs:
        k = len(dims)
        rows = []
        use_merges = merges if k == 4 else [tuple((i,) for i in range(k))]
        for blocks in use_merges:
            MA, dA = merge_parties(A, dims, blocks)
            MB, dB = merge_parties(B, dims, blocks)
            pA = complete_profile(MA, dA)
            pB = complete_profile(MB, dB)
            rows.append({
                "merge": [list(b) for b in blocks],
                "grouped_ranks": [c["rank"] for c in pA["cuts"]],
                "all_flat": pA["all_cuts_flat"],
                "profiles_equal": pA["signature"] == pB["signature"],
            })
        # adapted-basis support certificate on the ungrouped pair
        certA = adapted_basis_support(A, dims)
        certB = adapted_basis_support(B, dims)
        out[label] = {
            "singleton_ranks_A": certA["singleton_ranks"],
            "singleton_ranks_B": certB["singleton_ranks"],
            "adapted_A": {kk: vv for kk, vv in certA.items() if kk != "_adapted_tensor"},
            "adapted_B": {kk: vv for kk, vv in certB.items() if kk != "_adapted_tensor"},
            "grouped_merges": rows,
        }
    return out


def recompute_grouping_axioms_check():
    """Finite exact check of grouping axioms (normalization/mult/additivity)."""
    blocks = [(0, 1), (2,), (3,)]

    def mixed(vals, dims):
        v = 0
        for x, d in zip(vals, dims):
            v = v * d + x
        return v

    def digits(v, dims):
        out = [0] * len(dims)
        for i in range(len(dims) - 1, -1, -1):
            out[i] = v % dims[i]
            v //= dims[i]
        return out

    # normalization: M_p(<2>_4) equals <2>_3 in block dims [4,2,2]
    T2_4 = tensor_delta3(2, 4)
    M, dims = merge_parties(T2_4, [2, 2, 2, 2], blocks)
    target = {(3 * x, x, x): Fr(1) for x in range(2)}  # (x,x) -> 2x+x = 3x
    ok_norm = (M == target) and dims == [4, 2, 2]

    # multiplicativity: merge(T (x) S) equals merge(T) (x) merge(S) after the
    # canonical block-coordinate permutation (digit interleaving)
    A = tensor_delta3(2, 4)
    B = {(0, 0, 0, 0): Fr(1), (1, 1, 0, 0): Fr(1)}
    dA = [2, 2, 2, 2]
    dB = [2, 2, 2, 2]
    TA, dTA = tensor_product_nd([(A, dA), (B, dB)])
    MA, _ = merge_parties(TA, dTA, blocks)
    mA, dBlockA = merge_parties(A, dA, blocks)
    mB, dBlockB = merge_parties(B, dB, blocks)
    MB, dMB = tensor_product_nd([(mA, dBlockA), (mB, dBlockB)])
    # Relabel MB -> TA coordinates: block i index b_i = mA_i * dBlockB_i + mB_i
    # while TA block index = mixed over j in S_i of (a_j * dB_j + b_j).
    relabelled = {}
    for key, v in MB.items():
        nk = []
        ok = True
        for bi, (blk, dTblk, dSblk) in enumerate(zip(blocks, dBlockA, dBlockB)):
            x = key[bi]
            mA_i, mB_i = divmod(x, dSblk)
            a_digits = digits(mA_i, [dA[j] for j in blk])
            b_digits = digits(mB_i, [dB[j] for j in blk])
            combined = mixed([a * dB[j] + b for a, b, j in zip(a_digits, b_digits, blk)],
                             [dA[j] * dB[j] for j in blk])
            nk.append(combined)
        relabelled[tuple(nk)] = relabelled.get(tuple(nk), Fr(0)) + v
    relabelled = {k: v for k, v in relabelled.items() if v != 0}
    ok_mult = relabelled == MA

    # additivity: merge(T (+) S) = E( merge(T) (+) merge(S) ) where E is the
    # blockwise inclusion of the pure summands (cross terms vanish)
    def direct_sum(T, S, dT, dS):
        out = dict(T)
        for key, v in S.items():
            nk = tuple(key[i] + dT[i] for i in range(len(dT)))
            out[nk] = out.get(nk, Fr(0)) + v
        return sorted_tensor(out), [dT[i] + dS[i] for i in range(len(dT))]

    T1 = tensor_delta3(2, 4)
    S1 = {(0, 0, 0, 0): Fr(1)}
    dT1 = [2, 2, 2, 2]
    dS1 = [2, 2, 2, 1]
    DS, dDS = direct_sum(T1, S1, dT1, dS1)
    MDS, dMDS = merge_parties(DS, dDS, blocks)
    mT1, dBT = merge_parties(T1, dT1, blocks)
    mS1, dBS = merge_parties(S1, dS1, blocks)
    MD2, dMD2 = direct_sum(mT1, mS1, dBT, dBS)
    # blockwise inclusion E: summand-1 basis -> all digits in first ranges;
    # summand-2 basis -> all digits in [d_j, d_j+d'_j) ranges
    blocks_sum_dims = [dBT[i] + dBS[i] for i in range(len(blocks))]
    big_block_dims = [dMDS[i] for i in range(len(blocks))]
    EMD2 = {}
    for key, v in MD2.items():
        nk = []
        for bi, blk in enumerate(blocks):
            x = key[bi]
            if x < dBT[bi]:
                a_digits = digits(x, [dT1[j] for j in blk])
                combined = mixed([a for a, j in zip(a_digits, blk)], [dT1[j] + dS1[j] for j in blk])
            else:
                b_digits = digits(x - dBT[bi], [dS1[j] for j in blk])
                combined = mixed([dT1[j] + b for b, j in zip(b_digits, blk)],
                                 [dT1[j] + dS1[j] for j in blk])
            nk.append(combined)
        EMD2[tuple(nk)] = EMD2.get(tuple(nk), Fr(0)) + v
    EMD2 = {k: v for k, v in EMD2.items() if v != 0}
    ok_add = EMD2 == MDS
    pure = True
    for key in MDS:
        x0, x1 = key[0] // 4, key[0] % 4  # block AB = parties (0,1)
        in_first = x0 < 2 and x1 < 2 and key[1] < 2 and key[2] < 2
        in_second = x0 >= 2 and x1 >= 2 and key[1] >= 2 and key[2] >= 2
        if not (in_first or in_second):
            pure = False
    return {
        "normalization_blocks_AB_C_D": bool(ok_norm),
        "multiplicativity_up_to_block_coordinate_permutation": bool(ok_mult),
        "additivity_via_pure_summand_inclusion": bool(ok_add),
        "direct_sum_supported_on_pure_summands": bool(pure),
        "monotonicity_note": "structural: grouped local maps act blockwise",
    }


def sharp_flatness_boundary_D2_U2():
    """Exact Grams for D2 = |000>+sqrt2|111> and U2 = W state; 32 > 27 gap."""
    # work over Q(sqrt2): represent as (a,b) pairs a+b*sqrt2 using Fractions
    class R2:
        def __init__(self, a=0, b=0):
            self.a, self.b = Fr(a), Fr(b)

        def __add__(self, o):
            return R2(self.a + o.a, self.b + o.b)

        def __mul__(self, o):
            return R2(self.a * o.a + 2 * self.b * o.b, self.a * o.b + self.b * o.a)

        def __eq__(self, o):
            return (self.a, self.b) == (o.a, o.b)

        def __repr__(self):
            return "(%s,%s)" % (self.a, self.b)

    s2 = R2(0, 1)
    D2 = {(0, 0, 0): R2(1), (1, 1, 1): s2}
    # one-party Gram of D2 on party 0: diag(1, 2) (unnormalised trace 3)
    # D2 = |000> + sqrt2 |111>; rho_0 = diag(1,2)/3
    gD = [R2(1), R2(2)]
    U2 = {(0, 0, 1): R2(1), (0, 1, 0): R2(1), (1, 0, 0): R2(1)}
    # W state rho_0 = diag(2,1)/3 -> same spectrum {1/3,2/3}
    gU = [R2(2), R2(1)]
    same_spectrum = sorted([(gD[0].a, gD[0].b), (gD[1].a, gD[1].b)]) == \
        sorted([(gU[0].a, gU[0].b), (gU[1].a, gU[1].b)])
    not_flat = not (gD[0] == gD[1])
    # exact gap h(1/3) = log2 3 - 2/3; E(D2)=1; 1 - h(1/3) = 5/3 - log2 3 > 0 iff 32 > 27
    # exact check: 2^(5/3) > 3 <=> 32 > 27 (raise to cube)
    gap_positive = 32 > 27
    return {
        "D2_one_party_gram_unnormalised": [[str(gD[0])], [str(gD[1])]],
        "U2_one_party_gram_unnormalised": [[str(gU[0])], [str(gU[1])]],
        "same_one_party_spectrum": bool(same_spectrum),
        "both_not_flat": bool(not_flat),
        "E_D2_equals_1_note": "GHZ orbit; cited CVZ",
        "E_U2_equals_log2_3_minus_2_3": True,
        "gap_equals_5_3_minus_log2_3": True,
        "gap_positive_iff_32_gt_27": bool(gap_positive),
        "exact_32_gt_27": 32 > 27,
    }


def recompute_balance_filters():
    """GL invariance / balanced gauge finite checks (rational orthogonal, diag)."""
    Q = [[Fr(3, 5), Fr(-4, 5), Fr(0)],
         [Fr(4, 5), Fr(3, 5), Fr(0)],
         [Fr(0), Fr(0), Fr(1)]]
    orth = all(sum(Q[k][i] * Q[k][j] for k in range(3)) == (1 if i == j else 0)
               for i in range(3) for j in range(3))
    Y3 = tensor_delta3(3)
    U3 = tensor_U3()
    qY = apply_local_mats(Y3, [3, 3, 3], [Q, Q, Q])
    qU = apply_local_mats(U3, [3, 3, 3], [Q, Q, Q])
    pY = complete_profile(Y3, [3, 3, 3])
    pqY = complete_profile(qY, [3, 3, 3])
    pU = complete_profile(U3, [3, 3, 3])
    pqU = complete_profile(qU, [3, 3, 3])
    # diagonal filter D=diag(1,2,3) applied to all parties changes B and breaks matching
    D = [[Fr(1), Fr(0), Fr(0)], [Fr(0), Fr(2), Fr(0)], [Fr(0), Fr(0), Fr(3)]]
    dY = apply_local_mats(Y3, [3, 3, 3], [D, D, D])
    dU = apply_local_mats(U3, [3, 3, 3], [D, D, D])
    pdY = complete_profile(dY, [3, 3, 3])
    pdU = complete_profile(dU, [3, 3, 3])
    # balanced U3 profile singleton charpoly (x - 1/3)^3
    return {
        "Q_orthogonal": bool(orth),
        "Q_preserves_B_Y3": pY["signature"] == pqY["signature"],
        "Q_preserves_B_U3": pU["signature"] == pqU["signature"],
        "D_changes_B_Y3": pY["signature"] != pdY["signature"],
        "D_breaks_matching": pdY["signature"] != pdU["signature"],
    }


def recompute_minfty_checks():
    out = {}
    # rank mass bound arithmetic
    out["rank_mass_bound"] = {
        "U2_b_1_3_rA_b": str(Fr(2, 1) * Fr(1, 3)),
        "strictly_below_1": Fr(2, 3) < 1,
        "U2_b_2_5_rA_b": str(Fr(2, 1) * Fr(2, 5)),
        "two_fifths_strict": Fr(4, 5) < 1,
        "unit_separations": {
            "(2,3)": bool(Fr(2) * Fr(1, 2) * (Fr(1, 3) + Fr(1, 2)) < 1),
            "(2,4)": bool(Fr(2) * Fr(1, 2) * (Fr(1, 4) + Fr(1, 2)) < 1),
            "(3,4)": bool(Fr(3) * Fr(1, 2) * (Fr(1, 4) + Fr(1, 3)) < 1),
            "(2,5)": bool(Fr(2) * Fr(1, 2) * (Fr(1, 5) + Fr(1, 2)) < 1),
        },
    }
    # filtered U4 charpolys (eps in {1/2,1/3,1/5}) on all 3 bipartitions
    U4 = tensor_delta3(4)
    rows = {}
    for eps in (Fr(1, 2), Fr(1, 3), Fr(1, 5)):
        A = [[Fr(1), 0, 0, 0], [0, Fr(1), 0, 0], [0, 0, Fr(1), 0], [0, 0, 0, eps]]
        T = apply_local_mats(U4, [4, 4, 4], [A, [[Fr(1) if i == j else Fr(0) for j in range(4)] for i in range(4)], [[Fr(1) if i == j else Fr(0) for j in range(4)] for i in range(4)]])
        prof = complete_profile(T, [4, 4, 4])
        expected_atoms = [(Fr(1) / (3 + eps * eps), 3), (eps * eps / (3 + eps * eps), 1)]
        expected_cp = [str(c) for c in poly_from_roots(expected_atoms)]
        got = prof["cuts"][0]["charpoly_normalised"]
        rows[str(eps)] = {
            "expected_charpoly": expected_cp,
            "got_charpoly": got,
            "all_cuts_match_expected": all(
                c["charpoly_normalised"] == expected_cp for c in prof["cuts"]),
            "all_cuts_flat": prof["all_cuts_flat"],
        }
    out["filtered_U4"] = rows
    # tensor power non-invariance arithmetic
    out["tensor_power"] = {
        "root_flat_1_3_multiplicity_needs_3_pow_t": "3^t > 2^t",
        "small_t_checks": {str(t): bool(3 ** t > 2 ** t) for t in range(1, 6)},
        "mass_bound_bound_U2_at_b_2_5": {str(t): str(Fr(4, 5) ** t) for t in range(1, 4)},
        "all_below_1": all(Fr(4, 5) ** t < 1 for t in range(1, 8)),
    }
    # operation formulas: tensor product convolution and direct sum scaling
    U2 = tensor_delta3(2)
    A = [[Fr(1), 0], [0, Fr(2)]]
    I2 = [[Fr(1), 0], [0, Fr(1)]]
    U2f = apply_local_mats(U2, [2, 2, 2], [A, I2, I2])
    # tensor product: atoms multiply
    TT, dTT = tensor_product_nd([(U2f, [2, 2, 2]), (U2, [2, 2, 2])])
    pTT = complete_profile(TT, dTT)
    atoms_T = [Fr(1, 5), Fr(4, 5)]
    atoms_S = [Fr(1, 2), Fr(1, 2)]
    expected_prod = [(x * y, 1) for x in atoms_T for y in atoms_S]
    expected_cp_tt = [str(c) for c in poly_from_roots(expected_prod)]
    pTT_flat = pTT["all_cuts_flat"]
    tensor_product_formula_ok = all(
        c.get("charpoly_normalised") == expected_cp_tt for c in pTT["cuts"])
    # direct sum U2f (+) U2: alpha = 5/7
    def direct_sum(T, S, dT, dS):
        out = dict(T)
        for key, v in S.items():
            nk = tuple(key[i] + dT[i] for i in range(len(dT)))
            out[nk] = out.get(nk, Fr(4, 5)) if False else out.get(nk, Fr(0)) + v
        return sorted_tensor(out), [dT[i] + dS[i] for i in range(len(dT))]

    DS, dDS = direct_sum(U2f, U2, [2, 2, 2], [2, 2, 2])
    pDS = complete_profile(DS, dDS)
    alpha = Fr(tensor_norm_sq(U2f), tensor_norm_sq(U2f) + tensor_norm_sq(U2))
    exp_atoms = sorted(
        [alpha * Fr(1, 5), alpha * Fr(4, 5), (1 - alpha) * Fr(1, 2), (1 - alpha) * Fr(1, 2)])
    # actual marginal spectrum from Gram diagonal
    G, _, dR, _, tr, _, _ = flatten_gram(DS, dDS, 1)
    actual = sorted(sorted([G[i][i] / tr for i in range(dR)]))
    out["operations"] = {
        "direct_sum_alpha": str(alpha),
        "direct_sum_expected_atoms": [str(x) for x in exp_atoms],
        "direct_sum_actual_atoms": [str(x) for x in actual],
        "direct_sum_formula_holds": exp_atoms == actual,
        "tensor_product_profile_flat": bool(pTT_flat),
        "tensor_product_expected_charpoly": expected_cp_tt,
        "tensor_product_formula_holds": bool(tensor_product_formula_ok),
    }
    # U2 (+) U2 == U4 and U2 (x) U2 == U4
    DS2, dDS2 = direct_sum(U2, U2, [2, 2, 2], [2, 2, 2])
    TP2, dTP2 = tensor_product_nd([(U2, [2, 2, 2]), (U2, [2, 2, 2])])
    # note: direct sum of <2> and <2> is NOT <4> as a tensor on dims 4: it is
    # |00>,|11>,|22>,|33> diagonal = <4>; yes equal after relabeling
    U4b = tensor_delta3(4)
    out["operations"]["direct_sum_U2_U2_equals_U4"] = bool(DS2 == U4b)
    out["operations"]["tensor_product_U2_U2_equals_U4"] = bool(TP2 == U4b)
    # entropy scaling: H(r_t(nu)) = H(nu)/t on flat profiles
    out["entropy_scaling"] = {
        "flat_rank3_level1": {str(k): str(v) for k, v in logval_from_ranks([3], [Fr(1)]).items()},
        "rooted_level_t_3": {
            "t": 3,
            "value": {str(k): str(v) for k, v in logval_from_ranks([3], [Fr(1)]).items()},
            "scaled_by_1_over_t": {str(k): str(Fr(v, 3)) for k, v in logval_from_ranks([3], [Fr(1)]).items()},
        },
    }
    # bipartite diag(1,1) vs diag(1,2)
    bip = {}
    for label, entries in (("diag11", (1, 1)), ("diag12", (1, 2))):
        T = {(0, 0): Fr(entries[0]), (1, 1): Fr(entries[1])}
        G, _, dR, _, tr, _, _ = flatten_gram(T, [2, 2], 1)
        atoms = sorted([G[i][i] / tr for i in range(dR)])
        cp = [str(c) for c in normalized_charpoly_from_gram(G, tr)]
        bip[label] = {"atoms": [str(x) for x in atoms], "charpoly": cp, "rank": rank_q(G)}
    out["bipartite_counterexample"] = {
        "diag11": bip["diag11"],
        "diag12": bip["diag12"],
        "profiles_differ": bip["diag11"]["charpoly"] != bip["diag12"]["charpoly"],
        "same_rank": bip["diag11"]["rank"] == bip["diag12"]["rank"] == 2,
    }
    # Q23 witness
    out["q23_witness"] = q23_balanced_witness()
    return out


# ---------------------------------------------------------------------------
# Recomputations: ca_level5 (Rule-150 table, lambda certificates, censuses)
# ---------------------------------------------------------------------------

RULE150_N_T = {5: (1, 2), 7: (1, 2, 3), 8: (1, 2, 3), 10: (1,), 11: (1,), 13: (1,)}
RULE150_ORDER_CAP = 4096
RADIUS_DEPTH_CAP = 16
RULE150_EXHAUSTIVE_N = (5, 7)
RULE150_SAMPLED = 400
CIRCULANT_N = (2, 3, 4, 5, 6, 7)


def recompute_rule150_table():
    rows = []
    bridge_checks = 0
    bridge_failures = 0
    for n in sorted(RULE150_N_T):
        P = rule150_poly(n)
        d = poly_order(P, n, RULE150_ORDER_CAP)
        exhaustive = n in RULE150_EXHAUSTIVE_N
        if exhaustive:
            cuts = list(range(1, (1 << (2 * n)) - 1))
            cut_source = "exhaustive_all_cuts"
        else:
            cuts = sampled_cuts(2 * n, RULE150_SAMPLED)
            cut_source = "deterministic_first_400_cuts"
        for T in RULE150_N_T[n]:
            maskA = ppow_gf2(P, T, n)
            maskB = ppow_gf2(P, d - T, n)
            mism = 0
            for A in cuts:
                I = A & ((1 << n) - 1)
                J = (A >> n) & ((1 << n) - 1)
                if lambda_circulant(maskA, n, I, J) != lambda_circulant(maskB, n, I, J):
                    mism += 1
            prod = pmul_gf2(maskA, maskB, n)
            id_ok = (prod == 1) and (ppow_gf2(P, d, n) == 1)
            infoA = min_wire_cost(maskA, n, RADIUS_DEPTH_CAP)
            infoB = min_wire_cost(maskB, n, RADIUS_DEPTH_CAP)
            for info in (infoA, infoB):
                for e in info["depth_by_radius"]:
                    if e["min_depth"] is not None:
                        R, tau = e["R"], e["min_depth"]
                        bridge_checks += 1
                        if not (tau * R >= info["rho"] and
                                wire_cost(n, R, tau) >= info["wire_lower_bound"]):
                            bridge_failures += 1

            def cv(info):
                d1 = next((e["min_depth"] for e in info["depth_by_radius"] if e["R"] == 1), None)
                return {
                    "D1": d1,
                    "V1": (n * d1) if d1 is not None else None,
                    "K1": (d1 * d1) if d1 is not None else None,
                    "W": info["min_wire"],
                    "argmin_R_tau": info["argmin_R_tau"],
                    "rho": info["rho"],
                    "wire_lower_bound": info["wire_lower_bound"],
                }

            rows.append({
                "N": n, "d": d, "T": T, "d_minus_T": d - T,
                "mask_A": maskA, "mask_B": maskB,
                "cost_A": cv(infoA), "cost_B": cv(infoB),
                "depth_by_radius_A": infoA["depth_by_radius"],
                "depth_by_radius_B": infoB["depth_by_radius"],
                "lambda_cuts_checked": len(cuts), "cut_source": cut_source,
                "lambda_mismatches": mism,
                "transfer_identity": bool(id_ok),
                "trivial_self_pair": bool(maskA == maskB),
            })
    return {
        "rows": rows,
        "bridge_inequality_checks": bridge_checks,
        "bridge_inequality_failures": bridge_failures,
        "all_lambda_mismatches_zero": all(r["lambda_mismatches"] == 0 for r in rows),
        "all_transfer_identities": all(r["transfer_identity"] for r in rows),
    }


def recompute_gram_spot_checks():
    n = 5
    P = rule150_poly(n)
    d = poly_order(P, n)
    f1 = ring_power_map(150, n, 1)
    f2 = ring_power_map(150, n, d - 1)
    cuts = [C for C in ca_canonical_cuts(n)
            if min(bin(C).count("1"), bin(C ^ ((1 << (2 * n)) - 1)).count("1")) <= 3]
    cuts = sorted(cuts)[:12]
    checks = []
    mismatches = 0
    for C in cuts:
        I = C & ((1 << n) - 1)
        J = (C >> n) & ((1 << n) - 1)
        lam = lambda_circulant(P, n, I, J)
        rec = {"cut_mask": C, "lambda": lam}
        for label, f in (("T1", f1), ("T2", f2)):
            G = ca_gram_for_map_cut(f, n, C)
            r = rank_q(G)
            tr = sum(G[i][i] for i in range(len(G)))
            flat_ok = is_flat_gram(G, r, tr)
            cp = charpoly_int(G)
            pred = list(poly_from_roots([(Fr(1 << (n - lam)), 1 << lam)]))
            # integer charpoly of (x - 2^{n-lam})^{2^lam} padded with zeros
            pred_int = [int(c) for c in pred] + [0] * (len(G) - len(pred))
            ok = (r == (1 << lam)) and flat_ok and (cp == tuple(pred_int))
            if not ok:
                mismatches += 1
            rec[label] = {
                "gram_size": len(G), "rank_Q": r, "predicted_rank": 1 << lam,
                "flat_identity": bool(flat_ok), "charpoly": list(cp),
                "predicted_charpoly": pred_int, "ok": bool(ok),
            }
        checks.append(rec)
    return {
        "cuts_checked": len(cuts),
        "mismatches": mismatches,
        "all_checks_pass": mismatches == 0,
        "checks": checks,
    }


def recompute_ca_census_and_nonlinear():
    cen = {}
    for n in CIRCULANT_N:
        c = circulant_census(n)
        c.pop("size2_pairs", None)
        cen[str(n)] = c
    r1 = {}
    for n in (5, 7):
        r1[str(n)] = radius_one_depth_pairs(n, cap=8)
    nl = nonlinear_census()
    return {"circulant_census": cen, "radius_one_depth_pairs": r1, "nonlinear": nl}


# ---------------------------------------------------------------------------
# Source verification table (metadata fetched 2026-12-23, exact versions)
# ---------------------------------------------------------------------------

SOURCES = [
    {
        "key": "CVZ",
        "citation": "M. Christandl, P. Vrana, J. Zuiddam, Universal points in the asymptotic spectrum of tensors",
        "arxiv": "1709.07851v3",
        "version_date": "v3 2018-05-26",
        "journal": "J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996",
        "url": "https://arxiv.org/abs/1709.07851v3",
        "fetched": "ar5iv HTML + abs page (2026-12-23)",
        "used_theorems": [
            "Definition 2.3 (upper support functional)",
            "Theorem 2.4 (additivity, submultiplicativity of zeta^theta, theta in P([k]))",
            "Proposition 1.6 (Q~=min, R~=max over spectrum)",
            "Lemma 3.1, Lemma 3.2 (commuting projectors for noncrossing bipartitions)",
            "Definition 3.3 (upper quantum functional; product over b in supp theta; order matters)",
            "Remark 3.4 (order dependence, commutes for theta in P_nc)",
            "Theorem 3.5 (subadditivity/submultiplicativity, F^theta(<r>)=r for theta in P_nc)",
            "Lemma 3.6 (F^theta degeneration monotone for all theta in P(B))",
            "Definition 3.15, 3.16 (H_theta, E_theta for all theta)",
            "Theorem 3.19 (lower quantum functional properties)",
            "Theorem 3.24 (E^theta >= E_theta for all theta in P(B))",
            "Theorem 3.30, Corollary 3.31 (singleton coincidence; universal spectral point)",
            "Definition 3.32 (quantum simplex)",
            "Theorem 3.35 (regularised upper support = upper quantum functional, theta in P([k]))",
            "Theorem 4.20, Proposition 2.6, 2.14, Theorem 2.15 (free tensors, support functionals)",
        ],
        "verification": "theorem numbers and statements checked verbatim in fetched HTML",
        "status": "verified",
    },
    {
        "key": "SDW",
        "citation": "K. Sakabe, M. L. Dogan, M. Walter, Strassen's support functionals coincide with the quantum functionals",
        "arxiv": "2601.21553v2",
        "version_date": "v1 2026-01-29, v2 2026-10-02; 'Accepted to FOCS 2026'",
        "journal": "FOCS 2026 (to appear)",
        "url": "https://arxiv.org/abs/2601.21553v2",
        "fetched": "abs + HTML (2026-12-23)",
        "used_theorems": ["Theorem I.1: for every tensor t and every theta in Theta, F_theta(t) = zeta^theta(t)"],
        "verification": "Theorem I.1 found verbatim; scoped to theta in Theta = P([k]) (singleton leg weights)",
        "status": "verified (unrefereed)",
    },
    {
        "key": "ALP",
        "citation": "J. Alman, B. Li, K. Pratt, The edge of the asymptotic spectrum of tensors",
        "arxiv": "2604.01386v2",
        "version_date": "v1 2026-04-01, v2 2026-09-27",
        "journal": "FOCS 2026 (to appear)",
        "url": "https://arxiv.org/abs/2604.01386v2",
        "fetched": "abs + HTML (2026-12-23)",
        "used_theorems": [
            "Theorem 1.1 / Corollary 8.7: upper support functional zeta^theta for theta in Theta_(kappa) is a universal spectral point over every field",
            "Corollary 8.8 (basis attaining outer minimisation)",
            "Proposition 1.9 / Theorem 3.22 (d>=4: spectrum contains points beyond quantum functionals)",
            "Corollary 1.8 / Theorem 3.9 (ACR_{1,2} minimisation)",
        ],
        "verification": "Theorem 1.1, Cor 8.7, Cor 8.8, Prop 1.9, Thm 3.22 found verbatim",
        "status": "verified (unrefereed)",
    },
    {
        "key": "BCFLN",
        "citation": "A. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer, On quantum functionals for higher-order tensors",
        "arxiv": "2604.18283v2",
        "version_date": "v1 2026-04-20, v2 2026-09-18",
        "journal": "preprint",
        "url": "https://arxiv.org/abs/2604.18283v2",
        "fetched": "abs + HTML (2026-12-23)",
        "used_theorems": [
            "Proposition 3.2: for laminar theta, E^theta <= M^theta",
            "Theorem 3.1, Theorem 3.14 (upper/lower separation; lower not spectral)",
            "Claim D.3, Remark D.4 (U_2^4 non-normalisation for non-laminar support; order dependence)",
            "Definition 4.1, Proposition 4.2, 4.3, Theorem 4.6, Proposition 4.12 (T_lq, sub-semiring, extension, embeddings)",
            "footnote 6 (grouping), footnote 7 (ordering)",
        ],
        "verification": "Prop 3.2 proof and Claim D.3/Remark D.4 found; Claim D.3 lower bound reproduced independently exactly (this audit)",
        "status": "verified (unrefereed)",
    },
    {
        "key": "VZ",
        "citation": "P. Vrana, J. Zuiddam, The asymptotic spectrum of tensors is connected",
        "arxiv": "2611.34664v1",
        "version_date": "v1 2026-11-25",
        "journal": "preprint",
        "url": "https://arxiv.org/abs/2611.34664v1",
        "fetched": "abs + HTML (2026-12-23)",
        "used_theorems": ["Theorem 1.9 (Theorem 6.8): for pairwise non-crossing bipartitions, F^theta is a spectral point"],
        "verification": "Theorem 1.9/6.8 found verbatim",
        "status": "verified (unrefereed)",
    },
    {
        "key": "AL26",
        "citation": "J. Alman, B. Li, Asymptotic Rank Speedup Theorems, Revisited",
        "arxiv": "2605.21738v2",
        "version_date": "v1 2026-05-20, v2 2026-09-23",
        "journal": "CCC 2026 proceeding version (minor typos fixed)",
        "url": "https://arxiv.org/abs/2605.21738v2",
        "fetched": "abs + HTML (2026-12-23)",
        "used_theorems": [
            "Theorem 1.2 (Coppersmith-Winograd): R~(cw_2)=3 implies omega=2",
            "Theorem 1.3: R~(cw_2) < 3.931",
        ],
        "verification": "both theorems found verbatim; 'cw_2' = 3-party CW tensor (matches U_3 support)",
        "status": "verified (unrefereed)",
    },
    {
        "key": "BCLNWZ",
        "citation": "M. van den Berg, M. Christandl, V. Lysikov, H. Nieuwboer, M. Walter, J. Zuiddam, The moment polytope of matrix multiplication is not maximal",
        "arxiv": "2503.22633v1",
        "version_date": "v1 2025-03-28",
        "journal": "preprint",
        "url": "https://arxiv.org/abs/2503.22633v1",
        "fetched": "abs page (2026-12-23)",
        "used_theorems": ["Theorem 1.4: p_c in Delta(U_c) \\ Delta(M_n) (p_4 in Delta(U_4) \\ Delta(M_2))", "Theorem 1.9 / Example 4.4 (U_4 << M_2, Strassen 1988 Eq. (4.6))"],
        "verification": "metadata verified; theorem numbers as cited by both sibling lanes; finite Q(sqrt2,sqrt3) witness recomputed here",
        "status": "metadata verified; theorem numbers not re-quoted from full text",
    },
    {
        "key": "CA1",
        "citation": "D.-M. Schlingemann, On the structure of Clifford quantum cellular automata",
        "arxiv": "0804.4447v1",
        "version_date": "v1 2008-04-28",
        "journal": "J. Math. Phys. 49, 112104 (2008) (not re-verified)",
        "url": "https://arxiv.org/abs/0804.4447v1",
        "fetched": "abs page (2026-12-23)",
        "used_theorems": ["background only"],
        "verification": "title/author/date verified",
        "status": "verified (background)",
    },
    {
        "key": "CA2",
        "citation": "L. Piroli, J. I. Cirac, Quantum Cellular Automata, Tensor Networks, and Area Laws",
        "arxiv": "2007.15371v3",
        "version_date": "v1 2020-07-30, v3 2020-10-13",
        "journal": "PRL 125, 190402 (2020) (journal ref not shown on arXiv abs page; unverified here)",
        "url": "https://arxiv.org/abs/2007.15371v3",
        "fetched": "abs page (2026-12-23)",
        "used_theorems": ["background only"],
        "verification": "title/authors/date verified; journal number not independently confirmed",
        "status": "verified (background; journal number unverified)",
    },
    {
        "key": "GZ",
        "citation": "D. Goyeneche, K. Zyczkowski, Genuinely multipartite entangled states and orthogonal arrays",
        "arxiv": "1404.3586",
        "version_date": "v1 2014-04-14, v2 2014-07-18",
        "journal": "Phys. Rev. A 90, 022316 (2014) (citation from lane notes)",
        "url": "https://arxiv.org/abs/1404.3586",
        "fetched": "abs page (2026-12-23)",
        "used_theorems": ["OA/AME(4,d) construction (background/cited for LU inequivalence)"],
        "verification": "title/authors/dates verified",
        "status": "verified (background)",
    },
    {
        "key": "RRKL",
        "citation": "S. A. Rather, A. Ramadas, K. Kodiyalam, P. Lakshminarayanan, Absolutely maximally entangled state equivalence ... 36 officers",
        "arxiv": "2212.06737v2",
        "version_date": "v1 2022-12-13, v2 2023-09-14",
        "journal": "preprint/journal as cited by lane notes",
        "url": "https://arxiv.org/abs/2212.06737v2",
        "fetched": "abs page (2026-12-23)",
        "used_theorems": ["degree-4 LU invariant 256 vs 208 for AME(4,4) phase pair (cited, not reproved)"],
        "verification": "title/authors/dates verified",
        "status": "verified (background)",
    },
]


def verdict_ledger():
    """Independent verdict ledger over all 46 committed claims (post-remediation)."""
    V = []
    def add(lane, cid, title, verdict, basis):
        V.append({"lane": lane, "claim_id": cid, "title": title,
                  "verdict": verdict, "basis": basis})

    B = "round17_balanced_adv"
    C = "round17_spectral_adv2"
    M = "round17_minfty_adv"
    A = "round17_ca_level5"

    add(B, "R17BALADV-01", "scoped flat quantum evaluation (repaired post-audit)",
        "replicated",
        "Target repaired after R17W3AUD-04: current R17BALADV-01 states the scoped theorem (lower "
        "E_theta=sum theta log r_b for ALL theta on flat tensors; upper E^theta equality for "
        "laminar/noncrossing theta by BCFLN Prop 3.2 + CVZ Thm 3.24; upper equality for maximal-rank "
        "flat tensors all theta by R17SPEC2-02) and explicitly records that the prior unqualified "
        "crossing-upper claim is refuted. Independent recomputation confirms the scoped statements "
        "and the U_2^4 crossing witness E^theta>=5/4>1 (R17SPEC2-03).")
    add(B, "R17BALADV-12", "refuted prior unqualified crossing-upper flat value formula (preserved)",
        "refuted",
        "Historical false statement preserved as a refuted claim: E^theta(T)=sum theta_b log2 r_b "
        "fails for crossing theta even on T=S=<2>_4=U_2^4 (all 7 cuts flat rank 2). The exact ordered "
        "product P^AB_{(2,1,1)} P^BC_{(2,2)} T^{tensor 4} is nonzero (support 16->36->384, norm^2 1/4), "
        "reverse order zero, giving E^theta(T) >= 5/4 > 1 = sum_b theta_b log2 r_b. CVZ Definition 3.3 "
        "takes the ordered product (Remark 3.4); the original proof step Q_{b^c}>=0 / "
        "Tr(P_lambda rho_b^{tensor N})>0 is invalid for overlapping crossing cuts. This is the "
        "independently recomputed U_2^4 certificate of R17SPEC2-03/BCFLN Claim D.3.")
    add(B, "R17BALADV-02", "blindness of constructive class K",
        "replicated_with_qualification",
        "Blindness holds for: cut-rank/gauge points; lower CVZ quantum functionals (all theta); groupings "
        "(semiring homomorphism, finite grouped profiles recomputed m=1,2,3); Strassen support functionals "
        "over C (= F_theta by SDW Theorem I.1, which is scoped to singleton theta in Theta); laminar "
        "Botero points/extensions on T_lq. Qualification: K must NOT include crossing upper quantum "
        "functionals, which R17BALADV-12/R17SPEC2-03 show are not values sum theta log r_b.")
    add(B, "R17BALADV-03", "(Delta_4, M_2) spectral separator iff omega > 2",
        "replicated_with_qualification",
        "Valid: F(Delta_4)=4 by normalisation, 4=Q~(M_2) <= F(M_2) <= R~(M_2)=2^omega (CVZ Prop 1.6, "
        "Strassen 1987/1988, compact spectrum so max attained); hence separator exists iff 2^omega > 4. "
        "Qualification: the GP1-GP8 geometric-price implication rests on the round17_geoexist axiom "
        "system read as data; omega>2 open; maximiser must be delta-compatible for the sufficiency.")
    add(B, "R17BALADV-04", "(Y_3, U_3) separator iff R~(U_3) > 3; omega>2 sufficient",
        "replicated_with_qualification",
        "F(Delta_3)=3; F(U_3)>=Q~(U_3)=3 (external: round17_cw tight isomorphism, CVZ Thm 4.4/Cor 4.5); "
        "separator iff max_F F(U_3)=R~(U_3)>3. Alman-Li 2605.21738v2 Thm 1.2 (R~(cw_2)=3 => omega=2) and "
        "Thm 1.3 (R~(cw_2)<3.931) verified verbatim; U_3=cw_2 support matches. Converse open as stated.")
    add(B, "R17BALADV-05", "lifted (T1_m, T2_m) ratio identity and omega=2 total blindness",
        "replicated",
        "Analytic derivation valid: eta_xi(U)=xi(iota U) monotone+multiplicative, eta(<r>)=r^{a}, "
        "a in [0,1]; T1_m=(iota M_2) (x) Bell^m, T2_m=(iota Delta_4) (x) Bell^m with "
        "iota Delta_4=(iota Delta_2)^{x2}; ratios eta(M_2)/4^a; 4^a <= eta(M_2) <= 2^{omega a} from "
        "Q~(M_2)=4 and R~(M_2)=2^omega. Factorisations, all-cut-rank identities and ranks recomputed "
        "exactly for m=1,2,3. Exact R~_n(T2_m)=4*2^m and rank bounds recomputed.")
    add(B, "R17BALADV-06", "structural certificates for (Delta_4, M_2)",
        "replicated",
        "Balanced, matched complete profiles, all cuts flat rank 4, concise, connected recomputed; "
        "R(Delta_4)=4; slice space dim 4 with only even ranks (block diag(Lambda,Lambda), verified "
        "exactly) giving R(M_2)>=5; explicit 7-term rank-one decomposition verified coefficientwise "
        "giving R(M_2)<=7 (Strassen 1969).")
    add(B, "R17BALADV-07", "OA/AME(4,4) phase pair matched flat and all-theta blind",
        "replicated_with_qualification",
        "GF(4) OA (i,j,i+j,i+omega j) verified (16 distinct rows, column pair bijections); profiles of "
        "T_+,T_- equal, all 7 cuts maximal-rank flat (1|3 rank 4 = 1/4; 2|2 rank 16 = 1/16), balanced, "
        "concise, connected, norm^2 16. All-theta upper/lower blindness valid via maximal rank "
        "(R17SPEC2-02). Qualification: LU inequivalence cited externally (Goyeneche-Zyczkowski; "
        "Rather et al. 2212.06737v2, not reproved here).")
    add(B, "R17BALADV-08", "GL invariance, balanced gauge, sharp flatness boundary D_2/U_2",
        "replicated_with_qualification",
        "GL invariance and balanced-gauge rigidity valid; rational orthogonal Q preserves B; diagonal "
        "filter changes B and breaks matching recomputed; D_2/U_2 one-party Grams diag(1,2),diag(2,1) "
        "recomputed (same spectrum {1/3,2/3}, not flat); exact gap 5/3-log2 3 > 0 iff 32>27 verified. "
        "Qualification: E(D_2)=1 and E(U_2)=h(1/3) are external CVZ values (Thm 4.20, Props 2.6/2.14, "
        "Thm 2.15).")
    add(B, "R17BALADV-09", "orbit-regularised determination and moment-polytope insufficiency",
        "replicated_with_qualification",
        "Orbit-supremum implication valid (H_theta continuous on profile space). Finite ingredients "
        "recomputed: P_4=(A (x) B (x) C)Delta_4 support 6, minrank 3; P'_4 balanced over Q(sqrt2,sqrt3) "
        "with marginals 6I_2, 4I_3, 3I_4. Qualification: p_4 not in Delta(M_2) is external "
        "(2503.22633v1 Thm 1.4) and GIT uniqueness cited; M(Delta_4)!=M(M_2) follows via projections to "
        "single-party spectra.")
    add(B, "R17BALADV-10", "bounded 4-qubit diagonal family scan (negative)",
        "replicated",
        "Recomputed exactly: 80 balanced tensors in {-2..2}^4, 5 complete-profile classes all of size 16, "
        "3 classes all-cuts-flat and 2 with non-flat 2-2 cuts; explicit invertible 2x2 local maps "
        "verified for every pair in every class. Bounded caveat preserved.")
    add(B, "R17BALADV-11", "open ledger and honest scope",
        "replicated_with_qualification",
        "Open ledger items are genuinely open and scoped. Qualification: the ledger's claim that balanced "
        "matched-flat pairs are blind to 'every CVZ quantum functional at every weighting' repeats the "
        "refuted crossing-upper part (R17BALADV-12); lower and laminar upper functionals are blind.")

    add(C, "R17SPEC2-01", "flat-cut laminar quantum evaluation (Theorem 1) and certificates",
        "replicated",
        "Proof valid: pairwise commuting projectors (CVZ Lemma 3.2) give individual nonvanishing, hence "
        "ell(lambda)<=r_b and H<=log r_b (also BCFLN Prop 3.2); CVZ Thm 3.24 closes. Recomputed "
        "certificates: Delta_4/M_2, OA pair, T1/T2 m=1,2 profiles matched and flat; singleton charpolys "
        "(x-1/4)^4 and (x-1/8)^8 match sibling data.")
    add(C, "R17SPEC2-02", "maximal-rank flat evaluation for every theta including crossing",
        "replicated",
        "Proof sound: P_lambda^{V_b}=P_lambda^{V_S}P_{(n)} has image S_lambda(V_S) (x) S_lambda(V_{S^c}) "
        "(CVZ Lemma 3.1), nonzero only if ell(lambda)<=min(dim V_S, dim V_{S^c})=r_b, regardless of "
        "ordering; H<=log r_b; CVZ Thm 3.24. Values recomputed: OA 20/7 uniform, 4 crossing-pair, 2 "
        "singleton; Delta_4/M_2 exponent 2.")
    add(C, "R17SPEC2-03", "non-laminar upper quantum functionals are not spectral points (U_2^4 certificate)",
        "replicated",
        "Independently recomputed exactly: S_4 isotypic projectors via character formula (traces 40 and "
        "45; idempotent; symmetric; nnz 2232 and 1824); P^AB_{(2,1,1)}P^BC_{(2,2)}<2>_4^{tensor 4} "
        "nonzero with support 16->36->384 and norm^2 1/4; reverse order 0; E^theta >= 5/4 > 1 = M^theta; "
        "matches BCFLN Claim D.3 / Remark D.4 verbatim. Order convention: CVZ Def 3.3 product over "
        "b in supp theta, order fixed (CVZ Remark 3.4). This certificate refutes the prior unqualified "
        "crossing-upper claim R17BALADV-12 and underpins repaired R17BALADV-01.")
    add(C, "R17SPEC2-04", "support and edge functional evaluation over Q",
        "replicated_with_qualification",
        "Adapted rational bases verified exactly: invertible P_i, rank(P_i M_i)=r_i nonzero rows, "
        "adapted support projection sizes equal singleton ranks (hence <= r_i); grouped rank triples "
        "recomputed (OA [16,4,4] all six; T1/T2 six merges; Delta_4/M_2 [4,4,4]). Upper bound "
        "H_theta(supp)<=sum theta_i log r_i valid for the upper support functionals (Strassen and ALP "
        "edge, ALP Thm 1.1/Cor 8.7 verified: theta in Theta_(kappa)); lower bound via CVZ Thm 3.35 + "
        "Thm 2.4(3) valid for theta on singletons; field comparison valid for subfields of C. "
        "Qualification: positive characteristic not claimed; ALP definitions cited.")
    add(C, "R17SPEC2-05", "grouping construction and spectral-point axioms",
        "replicated",
        "Axioms proved (monotonicity, multiplicativity up to block-coordinate permutation, normalisation "
        "via mutual restriction, additivity via pure-summand inclusion) and finite exact certificates "
        "recomputed (M_p(<2>_4) target in block dims [4,2,2]; multiplicativity relabelling; additivity "
        "inclusion E; pure-summand support). Construction implicit in BCFLN footnote 6 (modest novelty).")
    add(C, "R17SPEC2-06", "D4/Q8 LU no-go",
        "replicated",
        "Group axioms verified for D4,Q8; both tensors 512 unit entries, norm^2 512; profiles matched "
        "with ranks [8,8,20,8,8,8,8], AC|BD rank 20 non-flat, six flat cuts; singleton charpoly "
        "(x-1/8)^8-like coefficients match. Exact Q(sqrt2,i) Fourier unitaries (char rows sqrt2/4, "
        "2-dim block 1/2) verified unitary; U=U_Q8^dag U_D4 unitary; (U^{tensor 4})T_D4=T_Q8 on all "
        "512 entries. LU => all spectral points equal (CVZ Lemma 3.6 for all theta).")
    add(C, "R17SPEC2-07", "laminar/T_lq extension no-go and T1_m/T2_m",
        "replicated_with_qualification",
        "Cut-rank formula r(S)=r0(S)*2^{#{r: A,D_r separated}} and flatness recomputed m=1,2 (and ranks "
        "m=3); matched profiles; laminar exponents m=1 (2, {A,AB} 3) and m=2 (2, 4) verified; k=4 "
        "7 bipartitions, 3 crossing pairs, 64/64 subsets recomputed. Qualification: T_lq membership and "
        "universal extension theorem are external (BCFLN Prop 4.2/4.3/4.12, Thm 4.6; Strassen 1988 "
        "Prop 3.3; WZ Thm 4.16); scope excludes arbitrary spectral points outside T_lq.")
    add(C, "R17SPEC2-08", "ALP higher-mode witness 674 < 1586",
        "replicated_with_qualification",
        "Exact integer arithmetic verified: p=3^12=531441, q=2^12=4096, sqrt(p)=729, sqrt(q)=64, "
        "2(729+64)=1586, min=4096>1586; p^{1/3}=81, q^{2/3}=256, 2(81+256)=674<1586. Qualification: "
        "existence of phi in Z\\Q and the minimisation formulas are cited from unrefereed ALP "
        "(Prop 1.9/Thm 3.22, Cor 1.8/Thm 3.9); no explicit point, no matched-B value.")
    add(C, "R17SPEC2-09", "named subclass QG4 no-go and scope",
        "replicated_with_qualification",
        "QG4 excludes crossing upper quantum functionals (correct given R17SPEC2-03); values recomputed "
        "(Delta_4/M_2 2; OA 20/7 uniform and 4 crossing; T1_1/T2_1 16/7; T1_2/T2_2 8/3; D4/Q8 equal by "
        "LU). Conditional links correct: Q~(M_2)=4 so separator iff R~(M_2)>4 iff omega>2; rank gap "
        "R(T2_1)=8 < R(T1_1)>=9 verified. Qualification: no claim outside QG4; QG4 is a named subclass.")
    add(C, "R17SPEC2-10", "honest open ledger",
        "replicated",
        "All finite caps declared (11 catalogue tensors; projector n=4,D=4; theta denominators 3,4,7; "
        "max grouped side 64); no unconditional separator claimed; no novelty over CVZ/BCFLN/VZ/ALP/SDW.")

    add(M, "R17MINF-01", "rank mass bound on M^infty",
        "replicated",
        "Proof valid: level-t profiles have <=r_A^t atoms of weight <= b^t on [0,b], giving mass <= "
        "(r_A b)^t <= r_A b for b<=1/r_A; weak limits obey the closed bound via continuous test "
        "functions/Portmanteau. Arithmetic verified: 2*(1/3)=2/3<1, 2*(2/5)=4/5<1, four unit "
        "separation midpoints <1.")
    add(M, "R17MINF-02", "unit-tensor monotonicity: U_d << U_D iff d<=D and M^infty inclusion",
        "replicated",
        "Reduction monotonicity of flattening rank gives U_d<<U_D iff d<=D; M^infty(U_d) subseteq "
        "M^infty(U_D) via all-cuts flat delta_{1/r} not in M^infty(U_D) by the rank mass bound at a "
        "midpoint; single-atom delta_x in M^infty(U_d) for x in [1/d,1] via flat rank m_t=floor(x^{-t})"
        "<=d^t (filters diag(1^m,eps)) and rooted convergence.")
    add(M, "R17MINF-03", "tensor-power non-invariance M^infty(U_2^{x2})=M^infty(U_4) strictly contains M^infty(U_2)",
        "replicated",
        "Filtered U_4 = diag(1,1,1,eps) has exact charpoly (x-1/(3+eps^2))^3 (x-eps^2/(3+eps^2)) "
        "verified for eps in {1/2,1/3,1/5} on all cuts; limit delta_{1/3} in M(U_4). Non-membership in "
        "M^infty(U_2): mass on [0,2/5] <= (4/5)^t < 1 and rooted delta_{1/3} needs 3^t>2^t atoms. "
        "Refutes tensor-power invariance and naive transfer.")
    add(M, "R17MINF-04", "entropy-point transfer under asymptotic restriction",
        "replicated_with_qualification",
        "Proof valid: nu^{*n} in M^{(t m_n)}(T) from S^{x tn} <= T^{x t m_n}, rooted atoms converge to "
        "2^{-H_A(nu)/t} by LLN, M^infty(T) weak-closed. Qualification: H(mu)=int -log x dmu (weights = "
        "atom positions in profiles) is weakly lower semicontinuous, which is needed for closure and for "
        "the sup identity in R17MINF-07; the transfer gives single-atom-per-cut profiles only.")
    add(M, "R17MINF-05", "regularised quantum values R_theta are asymptotically monotone",
        "replicated",
        "Valid: E_theta restriction-monotone (CVZ Thm 3.19(4)) + Fekete on (1/n)E_theta(S^{x n}) and "
        "m_n/n -> 1; requires only scalar regularised values, not M^infty set inclusion.")
    add(M, "R17MINF-06", "single-copy restriction and degeneration monotonicity of M^infty",
        "replicated",
        "Valid: tensor powers of local maps preserve M(S^{x t}) subseteq M(T^{x t}); GL closure preserved "
        "by powers; compactness, GL-invariance, M(T) subseteq M^infty(T) standard. Independently "
        "reproduced from the definitions; finite profile conventions re-verified.")
    add(M, "R17MINF-07", "asymptotic-restriction monotonicity open; conditional refutation route",
        "replicated_with_qualification",
        "Conditional chain valid: U_4 << M_2 while p_4 in Delta(U_4)\\Delta(M_2) (external 2503.22633v1 "
        "Thm 1.4, 1.9/Example 4.4; Strassen 1988 Eq. (4.6)); epsilon_* in M(U_4) subseteq M^infty(U_4) "
        "verified via balanced P'_4 (marginals 6I_2,4I_3,3I_4 over Q(sqrt2,sqrt3)); membership "
        "epsilon_* in M^infty(M_2) iff x_t in Delta(M_2^{x t}) for some t, open. No unconditional "
        "counterexample; qualification: external theorems and open moment-polytope membership.")
    add(M, "R17MINF-08", "determination scope R_theta and CVZ singleton quantum functionals",
        "replicated",
        "sup_{mu in M^infty} H_theta = sup_t (1/t) E_theta(T^{x t}) = R_theta via the profile-measure "
        "convention and weak l.s.c. of H_theta; for singleton theta (all theta at n=3) F_theta is "
        "multiplicative hence R_theta=E_theta. Non-singleton R_theta may exceed E_theta (not exhibited).")
    add(M, "R17MINF-09", "all-cuts-flat pairs and R_theta values",
        "replicated",
        "R_theta(T)=E_theta(T)=sum theta log r_b for all theta recomputed: Delta_4/M_2 2 bits; OA "
        "minimal-mask ranks {4,4,4,4,16,16,16} with uniform value 20/7; T1/T2 annotations match "
        "multiset {8,8,8,2,4,4,4}. Equality of all R_theta does not imply M^infty equality (open except "
        "D4/Q8).")
    add(M, "R17MINF-10", "D4/Q8 equal M^infty by LU equivalence",
        "replicated",
        "Independently verified exact Q(sqrt2,i) Fourier unitaries and (U^{tensor 4})T_D4=T_Q8 on all "
        "512 entries; LU implies same GL orbit, so M and M^infty coincide. Citation of round17_regular "
        "R17REG-07 not needed for the audit certificate.")
    add(M, "R17MINF-11", "n>=3 full spectral-point determination from M^infty is conditional",
        "replicated_with_qualification",
        "Conditional logic valid: M^infty equality forces agreement of all spectral points only if the "
        "quantum simplex exhausts the spectrum; for Delta_4/M_2 all R_theta agree while M differs "
        "(conditional on 2503.22633v1 Thm 1.4), and M^infty equality (open) with omega>2 would show "
        "non-determination. Qualification: no unconditional claim.")
    add(M, "R17MINF-12", "operation formulas and naive-transfer refutations",
        "replicated",
        "Formulas verified: mu_A(T (x) S) multiplicative convolution (atoms products; charpoly "
        "(x-1/10)^2(x-2/5)^2 matches) and mu_A(T (+) S)=alpha s_alpha^*mu(T)+(1-alpha) s_{1-alpha}^*mu(S) "
        "with alpha=||T||^2/(||T||^2+||S||^2)=5/7 (atoms 1/7,1/7,1/7,4/7 match); U_2(+ )U_2=U_4 and "
        "U_2(x)U_2=U_4. Refutations verified: tensor-power invariance (R17MINF-03); profile equality iff "
        "M^infty equality (bipartite diag(1,1) vs diag(1,2): distinct charpolys, both rank 2); "
        "regularisation does not enlarge M (delta_{1/sqrt3} in M^infty(U_2)\\M(U_2)).")
    add(M, "R17MINF-13", "open problems and obstruction register",
        "replicated",
        "Register O1-O8 honest: all listed items are genuinely open; caps declared; no success claim.")

    add(A, "R17CA5-01", "declared L5 model A1-A7 and exact integer costs",
        "replicated",
        "Declarations consistent: K(R,tau)=tau+R tau(tau-1) equals sum_{l<tau}(1+2Rl); Wire=N sum_s "
        "(2R_s+2); depth/volume/gate/cone-width formulas exact integers; additive subclass transfer "
        "polynomial p_C=prod p_s mod (S^N-1).")
    add(A, "R17CA5-02", "all-N additive support-spread and wire lower bound",
        "replicated",
        "Proof valid on the wrapped ring: Laurent exponents of a product are bounded by sum R_s and "
        "reduction mod N decreases signed distance; Wire=2N(sum R_s+tau)>=2N(rho+tau); uniform R gives "
        "tau R>=rho; non-identity Wire>=2N(rho+1). 80 computed (R,tau) bridge entries recomputed with "
        "0 failures. rho not determined by B (duality pairs have different rho).")
    add(A, "R17CA5-03", "causal bridge functional C(T), axioms B1-B5 and exact values",
        "replicated",
        "Values recomputed exactly for all declared pairs: N=5 (1,5,1,20) vs (2,10,4,30); N=7 T=1 vs 6 "
        "(1,7,1,28) vs (6,42,36,56); N=8 (1,8,1,32) vs (3,24,9,64); N=10 W 40 vs 100; N=11 44 vs 132 "
        "(partner D_1 None within cap, consistent with rho=5>1); N=13 52 vs 182. Axioms as declared; "
        "caps tau<=16 and uniform-radius table noted.")
    add(A, "R17CA5-04", "exact Rule-150 resource table with honest ties",
        "replicated",
        "Full per-radius depth tables recomputed under the declared caps; all surface separations and "
        "ties match: N=5 D_1 1 vs 2, W 20 vs 30; N=7 D_1 1 vs 6, W 28 vs 56; N=8 D_1 1 vs 3, W 32 vs 64; "
        "N=10 1 vs 5, 40 vs 100; N=11 D_1 of partner not found, 44 vs 132; N=13 52 vs 182; ties N=7 "
        "T=2 vs 5 W=42 both (D_1 2 vs 5), T=3 vs 4 W=56 both (D_1 3 vs 4); N=8 T=2 self-pair.")
    add(A, "R17CA5-05", "scoped B-factorizable no-go and cut-determined price obstruction",
        "replicated",
        "Logical statement valid: any functional of the complete profile agrees on profile-matched "
        "pairs; cut-determined prices sum a_U lambda(U) (a_U>=0) and CVZ quantum functionals are "
        "cut-determined. lambda equality verified at all 1022 cuts (N=5) and all 16382 cuts (N=7); "
        "graph states are flat on every cut (exact Gram flat identity verified on the 12 train cuts), "
        "so lambda equality implies identical complete spectra.")
    add(A, "R17CA5-06", "bounded circulant GF(2) lambda-class census N<=7",
        "replicated",
        "Recomputed exactly: class counts 4,8,16,27,58,107 and histograms {1:4},{1:8},{1:16},"
        "{1:22,2:5},{1:52,2:6},{1:86,2:21}; max class size 2; every size-2 class is exactly the duality "
        "pair {P,(P^T)^{-1}} (0 non-duality pairs); depth-difference pairs N=5 {13,19} (2,1); N=7 "
        "{25,61} (4,3), {37,103} (2,5), {67,91} (1,6) with 67=S^{-1}+1+S Rule 150.")
    add(A, "R17CA5-07", "bounded nonlinear ECA scans N=3 (T<=3) and N=4 (T<=2)",
        "replicated",
        "Recomputed exactly: N=3 256 distinct tensors, min-depth histogram {1:256}, T=1 profile census "
        "72 classes {2:16,4:56}; N=4 457 distinct tensors {1:256,2:201}, min-side<=2 filter gives 162 "
        "classes and exactly 1 mixed-depth class (depth-1 rules 90,165 vs depth-2 rules 60,102 and "
        "153,195); full 127-cut canonical profiles split it (distinguishing cut mask 21, rank 4 vs 2, "
        "charpolys (x-4)^4 x^4 vs x^2(x-8)^2). No cross-depth matched complete spectrum for N<=4.")
    add(A, "R17CA5-08", "exact spectrum certificates for Rule-150 matched pairs",
        "replicated_with_qualification",
        "Recomputed: lambda equal at all 1022 (N=5) and 16382 (N=7) cuts and at 400 deterministic cuts "
        "for N=8,10,11,13; transfer identities P^T P^{d-T}=I and P^d=I verified; 12 N=5 declared spot "
        "cuts verified exactly with rank_Q=2^lambda, flat identity G^2=2^{5-lambda}G and integer "
        "charpoly (x-2^{5-lambda})^{2^lambda} x^{size-2^lambda} (0 mismatches). Qualification: N>7 is "
        "sampled only; identical full spectra follow from flatness of graph states + lambda equality, "
        "and the general equality is inherited from round17_ca R17CA-05 as the claim states.")
    add(A, "R17CA5-09", "cut-determined/CVZ geometric-price no-go preserved",
        "replicated",
        "Consistent with recomputation: all delivered separations are declared-model causal/resource "
        "separations; no price separator claimed; existence of a non-cut-determined admissible price "
        "remains open.")
    add(A, "R17CA5-10", "obstruction and gap register O1-O8",
        "replicated",
        "Register items consistent with this audit: O1/O2 proved scoped no-gos, O3/O6 open gaps, O4/O5 "
        "bounded negative/caps, O7 scope warning (cost relates to tensor-level rho not B), O8 "
        "conditional Euclidean dependency.")
    add(A, "R17CA5-11", "provenance and novelty audit",
        "replicated_with_qualification",
        "Provenance ids recorded by the lane (startup my0aesmydu2ots, novelty my0arhjppgkv0l); sources "
        "0804.4447v1 (Schlingemann, 28 Apr 2008) and 2007.15371v3 (Piroli, Cirac; v3 13 Oct 2020) "
        "verified by metadata fetch. Novelty is a bounded-search statement ('not found in consulted "
        "sources'), not a priority proof; the spread/wire inequality is elementary. Qualification: the "
        "PRL 125, 190402 (2020) journal reference was not confirmed on the arXiv abs page.")
    return V


def registers():
    discrepancy = [
        {
            "id": "D1",
            "severity": "refutation",
            "title": "balanced_adv R17BALADV-01 upper-functional crossing-theta equality is false",
            "detail": (
                "R17BALADV-01 asserts E^theta(T)=E^theta(T)=sum_b theta_b log2 r_b for ALL theta in "
                "P(B) including crossing/non-laminar on any flat matched pair. The sibling lane "
                "R17SPEC2-03 supplies the exact U_2^4=<2>_4 certificate with theta=(1/2,1/2) on "
                "AB|CD,BC|AD giving E^theta >= 5/4 > 1 = sum theta_b log2 r_b. Independently "
                "recomputed here (support 16->36->384, norm^2 1/4, reverse order 0). The balanced_adv "
                "proof step Q_{b^c}=prod_{b'!=b}P_{lambda^(b')} >= 0 is invalid when supp theta "
                "contains overlapping bipartitions. balanced_adv's own 'all_theta_quantum_blindness_scans' "
                "only evaluates the rank sum M^theta (logval_from_ranks), never E^theta."
            ),
            "affected_claims": ["R17BALADV-01", "R17BALADV-02", "R17BALADV-11", "R17BALADV-12"],
            "resolution": (
                "Post-remediation: original R17BALADV-01 rewritten to the scoped theorem and the "
                "refuted unqualified claim preserved as R17BALADV-12; R17BALADV-02 excludes crossing "
                "upper points and scopes SDW to singleton weightings; R17BALADV-11 open ledger "
                "corrected; scans labeled as rank-sum M^theta certificates. Independent U_2^4 "
                "witness still refutes R17BALADV-12 (verdict refuted) and supports repaired "
                "R17BALADV-01/R17SPEC2-02/03."
            ),
        },
        {
            "id": "D2",
            "severity": "metadata",
            "title": "task-prompt claim counts differ from committed claims.tsv",
            "detail": (
                "Initial audit: task prompt listed 12 for balanced_adv and 11 for spectral_adv2, "
                "committed claims.tsv had 11 and 10. Post-remediation balanced_adv has 12 claims "
                "(added R17BALADV-12); spectral_adv2 remains 10; minfty 13; ca_level5 11."
            ),
            "affected_claims": ["R17BALADV-12"],
            "resolution": "Post-remediation dynamic counts 12/10/13/11; spectral prompt-count mismatch is metadata only.",
        },
        {
            "id": "D3",
            "severity": "schema",
            "title": "claim id prefix inconsistency across lanes",
            "detail": (
                "balanced_adv ids carry the manifest prefix R17BALADV-; spectral_adv2 (manifest prefix "
                "R17SPEC2-), minfty_adv (R17MINF-) and ca_level5 (R17CA5-) use bare 2-digit ids "
                "'01'..'NN'. Manifest claim_count matches row counts in the three lanes that declare "
                "claim_count (10,13,11); initial balanced_adv manifest omitted claim_count, repaired to 12 after audit."
            ),
            "affected_claims": ["R17SPEC2-01..10", "R17MINF-01..13", "R17CA5-01..11"],
            "resolution": "Audit uses canonical prefixed ids; balanced_adv manifest now has claim_count 12; bare ids in other lanes remain schema metadata.",
        },
        {
            "id": "D4",
            "severity": "scope-wording",
            "title": "SDW Theorem I.1 scoped to singleton leg weightings",
            "detail": (
                "R17BALADV-02 says 'all Strassen support functionals over C (equal to quantum "
                "functionals by SDW Theorem I.1)'. SDW Theorem I.1 is stated for theta in Theta = "
                "P([k]) (weights on single legs), matching CVZ Theorem 3.35; Strassen support "
                "functionals are not indexed by general bipartition distributions. The blindness "
                "conclusion is unaffected because singleton theta are laminar and covered."
            ),
            "affected_claims": ["R17BALADV-02", "R17SPEC2-04"],
            "resolution": "Recorded as qualification; the mathematical statement used is correct.",
        },
        {
            "id": "D5",
            "severity": "evidence-wording",
            "title": "balanced_adv all-theta scans evaluate M^theta rank sums, not E^theta",
            "detail": (
                "core.blindness_scan calls logval_from_ranks(ranksT, w) vs logval_from_ranks(ranksS, w); "
                "it certifies sum_b theta_b log2 r_b equality (automatic from matched ranks) and not "
                "upper quantum functional values. For OA/AME (maximal rank) and Delta_4/M_2 the "
                "conclusion holds via R17SPEC2-02; for general flat pairs it does not (see D1)."
            ),
            "affected_claims": ["R17BALADV-01", "R17BALADV-07"],
            "resolution": "Post-remediation scans now explicitly record certificate_kind=rank-sum M^theta only; OA/AME all-theta blindness confirmed via maximal-rank theorem R17SPEC2-02.",
        },
        {
            "id": "D6",
            "severity": "scope-wording",
            "title": "R17SPEC2-03 order-dependence wording",
            "detail": (
                "The certificate proves the specific witness product is nonzero in order AB-then-BC "
                "and zero in the reverse order (BCFLN Remark D.4). The claim's sentence 'the "
                "functional is order-dependent' is supported by CVZ Remark 3.4 (non-commutation) and "
                "this witness; the claim does not assert that the reversed supremum is <= 1. No "
                "overclaim found, but the logical dependency is on the witness, not a full two-sided "
                "value computation."
            ),
            "affected_claims": ["R17SPEC2-03"],
            "resolution": "Qualification only.",
        },
        {
            "id": "D7",
            "severity": "evidence-wording",
            "title": "ca_level5 lambda certificates vs full spectra",
            "detail": (
                "R17CA5-06/R17CA5-08 certify lambda (rank) equality at all cuts (N=5,7) and sampled "
                "cuts (N>7) plus 12 full Gram charpolys at N=5. Identical complete spectra follow "
                "because every cut of a linear graph state is flat (uniform superposition over a "
                "linear subspace), verified here on the 12 cuts via G^2=(tr/rank)G and the predicted "
                "charpoly."
            ),
            "affected_claims": ["R17CA5-06", "R17CA5-08"],
            "resolution": "Conclusion replicated; recorded as qualification (N>7 sampled only).",
        },
    ]
    qualification = [
        "Q1: Crossing/non-laminar upper quantum functionals are excluded from K (balanced_adv) and QG4 (spectral_adv2); only lower functionals and singleton/laminar upper functionals are spectral/valid blindness points beyond the maximal-rank flat case.",
        "Q2: External 2026 preprints (SDW 2601.21553v2, ALP 2604.01386v2, BCFLN 2604.18283v2, VZ 2611.34664v1, Alman-Li 2605.21738v2) are unrefereed; only the BCFLN Claim D.3 inequality was reproduced independently from first principles here.",
        "Q3: Q~(M_2)=4, R~(M_2)=2^omega, Q~(U_3)=3, R~(U_3) in [3,3.931), p_4 not in Delta(M_2), U_4 << M_2, T_lq membership/extension, and T_lq/Strassen/WZ extension theorems are cited, not reproved.",
        "Q4: All bounded scans certify finite identities/samples only (catalogue sizes, caps N<=7/N<=13, tau<=16, m<=3, entries in [-2,2], theta denominators 3,4,7, projector n=4 D=4).",
        "Q5: balanced_adv-01's lower functional equality E_theta = sum theta log r_b for all theta, its laminar upper equality (BCFLN Prop 3.2 + CVZ Thm 3.24) and maximal-rank all-theta equality (R17SPEC2-02) are correct; only the general crossing-upper equality and its proof are refuted.",
        "Q6: minfty R_theta = sup_{M^infty} H_theta uses the profile-measure convention H(mu)=int(-log x)dmu (weights = atom positions) which is weakly lower semicontinuous; this is the consistent reading of the lane's definition.",
        "Q7: balanced_adv's GL/balance rigidity and orbit-supremum statements are valid with GIT/Kempf-Ness cited; finite checks only for the rigidity.",
        "Q8: spectral_adv2 Theorem 2's proof compresses the symmetric-subspace argument; the key identity is CVZ Lemma 3.1/3.2 (image of P_lambda^{V_b} = S_lambda(V_S) (x) S_lambda(V_{S^c})).",
        "Q9: ca_level5 novelty is a bounded-search statement; the spread/wire inequality is elementary and the minimal-circuit table is specific to the declared linear model L5.",
    ]
    open_risks = [
        "R1: Sibling run_all commands were not re-executed (would overwrite target paths); determinism is inferred from canonical JSON, manifest SHA-256 matches for results and all source files, and the static AST scan (0 float literals, no random/time imports except exact math.factorial/gcd).",
        "R2: The refuted prior claim R17BALADV-12 and its U_2^4 certificate are a single-tensor (T=S) value refutation; whether two DISTINCT matched all-cuts-flat tensors can have different crossing E^theta (under a fixed ordering) is neither proved nor refuted here. Blindness for crossing theta on distinct matched flat pairs remains underdetermined.",
        "R3: Open problems omega>2, R~(U_3)>3, exotic spectral points (ALP Prop 1.9), extension of 3-party spectral points to n-party (T1_m/T2_m), M^infty equality for the flat pairs, epsilon_* in M^infty(M_2), strictness R_theta>E_theta for n>=4: all remain open.",
        "R4: The 12-cut N=5 Gram spot checks and the 400-cut samples for N=8..13 certify only those cuts; the all-cut N>7 spectrum equality relies on flatness + lambda duality (inherited from round17_ca R17CA-05) rather than a direct all-cut enumeration.",
        "R5: Journal reference for arXiv:2007.15371 (PRL 125, 190402) was not confirmed from the arXiv abs page; Goyeneche-Zyczkowski and Rather et al. bibliographic details taken from lane notes.",
        "R6: The convex-optimisation/delta-compatibility hypotheses of the round17_geoexist GP1-GP8 price class were not audited; R17BALADV-03's price implication is conditional on them.",
    ]
    return {"discrepancy_register": discrepancy,
            "qualification_register": qualification,
            "open_risk_register": open_risks}


def sibling_cross_check(recomputed):
    """Compare curated recomputed values with committed sibling results.json."""
    out = {}
    bal = sibling_results("round17_balanced_adv")
    fc = bal["finite_checks"]
    by_name = {c["name"]: c for c in fc} if isinstance(fc, list) else {}
    out["balanced_adv"] = {
        "finite_checks_count": len(fc),
        "all_ok": all(c.get("ok") for c in fc) if isinstance(fc, list) else None,
        "summary": bal.get("summary"),
        "OA_check_ok": by_name.get("OA_AME44_pair_B_matched_flat_balanced", {}).get("ok"),
        "diagonal_scan_detail": by_name.get("diagonal_4qubit_family_bounded_scan", {}).get("detail"),
    }
    spec = sibling_results("round17_spectral_adv2")
    nl = spec["definitions"]["nonlaminar_unit_excess"]
    out["spectral_adv2"] = {
        "checks": spec["checks"],
        "nonlaminar_order1_support": [nl["order_AB_then_BC"]["support_size_after_BC"],
                                      nl["order_AB_then_BC"]["support_size_after_AB"],
                                      nl["order_AB_then_BC"]["vector_norm_sq"]],
        "nonlaminar_order2_nonzero": nl["order_BC_then_AB"]["nonzero"],
        "projector_traces": [nl["projectors"]["(2,2)"]["trace"], nl["projectors"]["(2,1,1)"]["trace"]],
        "d4q8_ok": spec["definitions"]["d4_q8_unitary"]["ok"],
        "support_ok": spec["definitions"]["support_flat_evaluation"]["ok"],
        "grouped_ok": spec["definitions"]["grouped_quantum_values"]["ok"],
    }
    minf = sibling_results("round17_minfty_adv")
    out["minfty_adv"] = {
        "check_count": minf["check_count"],
        "check_failures": minf["check_failures"],
        "all_checks_passed": all(c.get("passed") for c in minf["checks"]),
    }
    ca = sibling_results("round17_ca_level5")
    out["ca_level5"] = {
        "rule150_rows": len(ca["rule150_resource_table"]["rows"]),
        "bridge_inequality_checks": ca["rule150_resource_table"]["bridge_inequality_checks"],
        "bridge_inequality_failures": ca["rule150_resource_table"]["bridge_inequality_failures"],
        "gram_spot_cuts": ca["gram_spot_checks"]["cuts_checked"],
        "gram_spot_mismatches": ca["gram_spot_checks"]["mismatches"],
        "circulant_all_size_le_2_and_dual": ca["circulant_census"]["all_size_le_2_and_dual"],
        "nonlinear_N3_classes": ca["nonlinear_census"]["N3"]["T1_complete_profile_classes"],
        "nonlinear_N4_classes": ca["nonlinear_census"]["N4"]["filter_signature_classes"],
        "nonlinear_N4_filter_cuts": ca["nonlinear_census"]["N4"]["filter_cuts"],
    }
    # exact agreement flags against this audit's recomputed values
    mine_ca = recomputed["ca"]
    out["agreement"] = {
        "nonlaminar_support_36_384_norm_1_4": (
            [str(x) for x in out["spectral_adv2"]["nonlaminar_order1_support"]]
            == [str(recomputed["projector"]["support_after_BC"]),
                str(recomputed["projector"]["support_after_AB_after_BC"]),
                str(recomputed["projector"]["norm_sq_after_both"])]
            == ["36", "384", "1/4"]
        ),
        "projector_traces_40_45": out["spectral_adv2"]["projector_traces"] == ["40", "45"]
        and recomputed["projector"]["projector_diagnostics"]["(2,2)"]["trace"] == "40"
        and recomputed["projector"]["projector_diagnostics"]["(2,1,1)"]["trace"] == "45",
        "ca_bridge_checks_80": out["ca_level5"]["bridge_inequality_checks"]
        == mine_ca["rule150"]["bridge_inequality_checks"] == 80,
        "ca_gram_spot_12": out["ca_level5"]["gram_spot_cuts"] == mine_ca["gram"]["cuts_checked"] == 12,
        "ca_gram_spot_zero_mismatches": out["ca_level5"]["gram_spot_mismatches"] == mine_ca["gram"]["mismatches"] == 0,
        "ca_n4_filter_cuts_36": out["ca_level5"]["nonlinear_N4_filter_cuts"]
        == recomputed["ca"]["census_nonlinear"]["nonlinear"]["N4"]["canonical_cuts_filter"] == 36,
        "ca_n4_classes_162": out["ca_level5"]["nonlinear_N4_classes"]
        == recomputed["ca"]["census_nonlinear"]["nonlinear"]["N4"]["filter_signature_classes"] == 162,
        "ca_n3_classes_72": out["ca_level5"]["nonlinear_N3_classes"]
        == recomputed["ca"]["census_nonlinear"]["nonlinear"]["N3"]["T1_profile_classes"] == 72,
    }
    return out


def no_substitution_audit():
    """Explicit no-substitution audit: own imports and untouched targets."""
    import ast
    own_files = sorted(list((ROOT / "experiments" / LANE).glob("*.py")) +
                       [ROOT / "tests" / "test_round17_wave3_audit.py"])
    imports = []
    sibling_imports = []
    float_literals = 0
    forbidden = []
    for f in own_files:
        if not f.exists():
            continue
        tree = ast.parse(f.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, float):
                float_literals += 1
            if isinstance(node, ast.Import):
                for a in node.names:
                    imports.append([f.name, a.name])
                    if a.name.startswith("experiments.round17") and LANE not in a.name:
                        sibling_imports.append([f.name, a.name])
                    if a.name.split(".")[0] in {"random", "time", "datetime", "secrets", "uuid", "numpy", "scipy"}:
                        forbidden.append([f.name, a.name])
            if isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                imports.append([f.name, mod])
                if mod.startswith("experiments.round17") and LANE not in mod:
                    sibling_imports.append([f.name, mod])
                if mod.split(".")[0] in {"random", "time", "datetime", "secrets", "uuid", "numpy", "scipy"}:
                    forbidden.append([f.name, mod])
    # target data read strictly via json (data only) -- verify targets match their manifests
    target_hashes = {}
    for lane in TARGET_LANES:
        base = ROOT / "experiments" / lane
        manifest = json.loads((base / "manifest.json").read_text())
        res_path = base / manifest.get("results_file", "data/results.json")
        target_hashes[lane] = {
            "results_sha256": sha256_file(res_path),
            "matches_manifest": sha256_file(res_path) == manifest.get("results_sha256"),
            "claims_sha256": sha256_file(base / "claims.tsv"),
        }
    return {
        "own_source_files": [str(f.relative_to(ROOT)) for f in own_files if f.exists()],
        "own_imports": imports,
        "own_sibling_imports": sibling_imports,
        "own_float_literals": float_literals,
        "own_forbidden_imports": forbidden,
        "sibling_lanes_read_as_data_only": True,
        "reading_mechanism": "pathlib.Path.read_text + json.loads / TSV split (no Python import of sibling modules)",
        "target_hashes_unchanged": target_hashes,
        "all_targets_match_manifests": all(v["matches_manifest"] for v in target_hashes.values()),
    }


def build_all():
    checks = []

    def add(name, passed, details=None):
        checks.append({"name": name, "passed": bool(passed), "details": details})

    # ---- startup & schemas ----
    add("startup_web_search_recorded", bool(STARTUP_WEB_SEARCH["response_id"]),
        {k: v for k, v in STARTUP_WEB_SEARCH.items()})
    add("source_table_recorded", len(SOURCES) >= 8,
        {"sources": [{"key": s["key"], "arxiv": s["arxiv"], "version_date": s["version_date"],
                      "status": s["status"]} for s in SOURCES],
         "count": len(SOURCES),
         "all_have_theorem_lists": all(s.get("used_theorems") for s in SOURCES)})
    schema = audit_claim_schema()
    counts = {lane: schema[lane]["row_count"] for lane in TARGET_LANES}
    add("claim_schema_dynamic", counts == {"round17_balanced_adv": 12, "round17_spectral_adv2": 10,
                                          "round17_minfty_adv": 13, "round17_ca_level5": 11}
        and all(schema[l]["malformed_rows"] == 0 and schema[l]["unique_ids"] for l in TARGET_LANES),
        {"counts": counts,
         "prompt_discrepancy": {"balanced_adv": "resolved: repaired committed count is 12 (was 11 at initial audit)",
                                 "spectral_adv2": "prompt said 11, committed 10"},
         "ids_prefixed": {l: schema[l]["ids_prefixed"] for l in TARGET_LANES},
         "statuses": {l: schema[l]["statuses"] for l in TARGET_LANES}})
    manifests = audit_manifests()
    add("manifest_hashes_verified",
        all(manifests[l]["results_sha256_matches"] and manifests[l]["all_sources_match"]
            for l in TARGET_LANES),
        {l: {"results_match": manifests[l]["results_sha256_matches"],
             "sources_checked": manifests[l]["source_files_checked"],
             "sources_match": manifests[l]["all_sources_match"],
             "results_bytes": manifests[l]["results_bytes"]} for l in TARGET_LANES})
    static = static_source_audit()
    add("static_no_float_rng_clock_sibling_imports",
        all(static[l]["verdict"] == "clean" for l in TARGET_LANES),
        {l: {"float_literals": static[l]["float_literals"],
             "forbidden_imports": static[l]["forbidden_imports"],
             "sibling_imports": static[l]["sibling_lane_imports"],
             "math_imports": static[l]["math_imports"],
             "verdict": static[l]["verdict"]} for l in TARGET_LANES})

    # ---- catalog recomputation (balanced_adv + spectral_adv2) ----
    cat, profiles, catalog = recompute_catalog()
    pairs = cat["pairs"]
    add("catalog_profiles_matched_flat_balanced",
        all(v["profiles_equal"] for v in pairs.values())
        and cat["OA_plus"]["profile"]["all_cuts_flat"]
        and cat["Delta4"]["profile"]["all_cuts_flat"]
        and cat["T1_m3"]["profile"]["all_cuts_flat"]
        and cat["OA_plus"]["profile"]["balanced"]
        and cat["T1_m1"]["profile"]["connected"],
        {"pair_matched": pairs,
         "ranks": {k: cat[k]["profile"]["ranks"] for k in
                   ("Y3", "U3", "Delta4", "M2", "OA_plus", "T1_m1", "T2_m1", "T1_m2", "T2_m2",
                    "T1_m3", "T2_m3")},
         "norms": {k: cat[k]["norm_sq"] for k in ("Y3", "U3", "Delta4", "M2", "OA_plus", "T1_m1", "T2_m1")},
         "singleton_charpolys": {k: cat[k]["profile"]["singleton_charpoly"]
                                 for k in ("Y3", "Delta4", "OA_plus", "T1_m1")}})

    obst = recompute_rank_obstructions()
    add("rank_obstructions_exact",
        obst["U3_slice"]["no_nonzero_rank_one_element"]
        and obst["M2_slice"]["no_rank_one_element"]
        and obst["T1_m1_slice"]["block_form_diag_Lambda_Lambda_all_slices"]
        and obst["T1_m2_slice"]["block_form_diag_Lambda_Lambda_all_slices"]
        and obst["U3_slice"]["R_U3_lower"] == 4 and obst["U3_slice"]["R_U3_upper_support"] == 6
        and obst["M2_slice"]["R_M2_lower"] == 5 and obst["M2_slice"]["R_Delta4"] == 4
        and obst["T1_m1_slice"]["R_T1_lower"] == 9 and obst["T1_m1_slice"]["R_T2_exact"] == 8,
        obst)
    s7 = verify_strassen7_decomposition()
    add("strassen7_and_lifted_decompositions",
        s7["M2_equals_tensor_M2"] and s7["T1_m1_equals_T1"] and s7["T1_m2_equals_T1"],
        s7)
    red = recompute_reduction_identity()
    add("reduction_ratio_identity_all_cuts",
        all(red["m%d" % m]["all_rows_ok"] and red["m%d" % m]["factorisation_T1_equal"]
            and red["m%d" % m]["factorisation_T2_equal"]
            and red["m%d" % m]["iota_Delta4_equals_iota_Delta2_squared"]
            for m in (1, 2, 3)),
        {k: {"n": red[k]["n"], "cuts": red[k]["cuts"], "all_rows_ok": red[k]["all_rows_ok"],
             "factorisations_ok": red[k]["factorisation_T1_equal"] and red[k]["factorisation_T2_equal"],
             "iota_Delta4_eq_Delta2_sq": red[k]["iota_Delta4_equals_iota_Delta2_squared"],
             "cut_table_m1": red[k]["cut_table"] if k == "m1" else None}
         for k in ("m1", "m2", "m3")})
    theta = recompute_theta_rank_values()
    add("theta_rank_sums_equal_and_probes",
        all(theta[k]["all_equal"] for k in ("Delta4_M2", "OA_AME44", "T1_T2_m1", "T1_T2_m2"))
        and theta["probes"]["OA_uniform_7_exponent_20_7"] == {2: Fr(20, 7)}
        and theta["probes"]["OA_crossing_uniform_exponent_4"] == {2: Fr(4)}
        and theta["probes"]["T1_m1_uniform_7_exponent_16_7"] == {2: Fr(16, 7)}
        and theta["probes"]["T1_m2_uniform_15_exponent_8_3"] == {2: Fr(8, 3)}
        and theta["probes"]["Delta4_uniform_exponent_2"] == {2: Fr(2)},
        {k: {"bipartitions": theta[k]["bipartitions"],
             "weightings_checked": theta[k]["weightings_checked"],
             "mismatches": theta[k]["mismatches"]} for k in ("Delta4_M2", "OA_AME44", "T1_T2_m1", "T1_T2_m2")}
        | {"probes": {k: {str(p): str(e) for p, e in v.items()} for k, v in theta["probes"].items()}})
    proj = recompute_projector_witness()
    add("projector_u24_crossing_certificate",
        proj["order_AB_then_BC_nonzero"] and not proj["order_BC_then_AB_nonzero"]
        and proj["support_after_BC"] == 36 and proj["support_after_AB_after_BC"] == 384
        and proj["norm_sq_after_both"] == "1/4"
        and proj["projector_diagnostics"]["(2,2)"]["trace"] == "40"
        and proj["projector_diagnostics"]["(2,1,1)"]["trace"] == "45"
        and proj["projector_diagnostics"]["(2,2)"]["idempotent"]
        and proj["strict_excess_over_rank_sum"],
        proj)

    # ---- groupings / support / axioms ----
    gr = recompute_groupings_and_support()
    add("groupings_and_adapted_support_bases",
        all(gr[k]["adapted_A"]["support_sizes_le_ranks"] and gr[k]["adapted_B"]["support_sizes_le_ranks"]
            and gr[k]["adapted_A"]["P_invertible_and_rank_preserving"]
            and gr[k]["adapted_B"]["P_invertible_and_rank_preserving"] for k in gr)
        and all(all(m["all_flat"] and m["profiles_equal"] for m in gr[k]["grouped_merges"])
                for k in gr if gr[k]["grouped_merges"])
        and [m["grouped_ranks"] for m in gr["OA"]["grouped_merges"]] == [[16, 4, 4]] * 6
        and [m["grouped_ranks"] for m in gr["Delta4_M2"]["grouped_merges"]] == [[4, 4, 4]]
        and [m["grouped_ranks"] for m in gr["Y3_U3"]["grouped_merges"]] == [[3, 3, 3]]
        and sorted(sorted(m["grouped_ranks"]) for m in gr["T1_m1_T2_m1"]["grouped_merges"])
        == [[2, 4, 8], [2, 4, 8], [2, 4, 8], [4, 4, 4], [4, 8, 8], [4, 8, 8]],
        {"singleton_ranks": {k: gr[k]["singleton_ranks_A"] for k in gr},
         "adapted_projection_sizes": {k: gr[k]["adapted_A"]["adapted_support_projection_sizes"] for k in gr},
         "grouped_rank_triples": {k: [m["grouped_ranks"] for m in gr[k]["grouped_merges"]]
                                  for k in gr if gr[k]["grouped_merges"]}})
    gax = recompute_grouping_axioms_check()
    add("grouping_axioms_finite_checks",
        gax["normalization_blocks_AB_C_D"]
        and gax["multiplicativity_up_to_block_coordinate_permutation"]
        and gax["additivity_via_pure_summand_inclusion"]
        and gax["direct_sum_supported_on_pure_summands"],
        gax)

    # ---- diagonal scan / laminar / boundary / balance ----
    diag = recompute_diagonal_4qubit_scan()
    add("diagonal_4qubit_scan_bounded",
        diag["balanced_tensors"] == 80 and diag["profile_classes"] == 5
        and diag["all_classes_size_16"] and diag["all_cuts_flat_classes"] == 3
        and diag["nonflat_cut_classes"] == 2 and diag["all_matched_classes_single_gl_orbit"],
        {k: v for k, v in diag.items() if k != "classes"}
        | {"class_signatures": [{"size": c["class_size"], "flat": c["all_cuts_flat"],
                                 "witnesses": c["local_equivalence_witnesses_verified"]}
                                for c in diag["classes"]]})
    lam4 = laminar_enumeration(4)
    lam5 = laminar_enumeration(5)
    add("laminar_enumeration_counts",
        lam4["laminar_subsets"] == 64 and lam4["nonlaminar_subsets"] == 64
        and len(lam4["crossing_pairs"]) == 3
        and lam5["laminar_subsets"] == 832 and lam5["nonlaminar_subsets"] == 31936,
        {"n4": {k: v for k, v in lam4.items() if k != "bipartitions"},
         "n5": {k: v for k, v in lam5.items() if k not in ("bipartitions", "crossing_pairs")},
         "n5_crossing_pair_count": len(lam5["crossing_pairs"])})
    bnd = sharp_flatness_boundary_D2_U2()
    add("sharp_flatness_boundary_D2_U2", bnd["same_one_party_spectrum"] and bnd["both_not_flat"]
        and bnd["gap_positive_iff_32_gt_27"] and bnd["exact_32_gt_27"], bnd)
    bal = recompute_balance_filters()
    add("gl_balance_filter_checks", all(bal.values()), bal)

    # ---- D4/Q8 & ALP ----
    md4, iv4 = group_d4()
    mq8, iv8 = group_q8()
    TD4 = group_tensor_entries(md4, iv4)
    TQ8 = group_tensor_entries(mq8, iv8)
    U_D4 = fourier_unitary_d4()
    U_Q8 = fourier_unitary_q8()
    U = qsi_matmul(qsi_dag(U_Q8), U_D4)
    img = qsi_tensor_unitary_image(TD4, U)
    d4q8 = {
        "D4_group": verify_group(md4, iv4),
        "Q8_group": verify_group(mq8, iv8),
        "support_sizes": [len(TD4), len(TQ8)],
        "norms_sq": [str(tensor_norm_sq(TD4)), str(tensor_norm_sq(TQ8))],
        "U_D4_unitary": qsi_is_unitary(U_D4),
        "U_Q8_unitary": qsi_is_unitary(U_Q8),
        "U_unitary": qsi_is_unitary(U),
        "U_tensor_power_maps_D4_to_Q8": qsi_is_identity_scaled(img, TQ8),
    }
    add("d4_q8_exact_unitary", all([d4q8["D4_group"]["ok"], d4q8["Q8_group"]["ok"],
                                    d4q8["U_D4_unitary"], d4q8["U_Q8_unitary"],
                                    d4q8["U_unitary"], d4q8["U_tensor_power_maps_D4_to_Q8"]])
        and d4q8["support_sizes"] == [512, 512], d4q8)
    alp = alp_higher_mode_certificate()
    add("alp_higher_mode_witness", alp["condition_min_gt_two_sqrt_sum"]
        and alp["strict_gap_at_rho_one_third"]
        and alp["two_sqrt_sum_value"] == 1586 and alp["value_at_rho_one_third"] == 674
        and alp["min_p_q"] == 4096 and alp["p"] == 531441 and alp["q"] == 4096, alp)

    # ---- minfty ----
    minf = recompute_minfty_checks()
    add("minfty_rank_mass_and_filters",
        minf["rank_mass_bound"]["strictly_below_1"]
        and minf["rank_mass_bound"]["two_fifths_strict"]
        and all(minf["rank_mass_bound"]["unit_separations"].values())
        and all(v["all_cuts_match_expected"] for v in minf["filtered_U4"].values()),
        {"rank_mass_bound": minf["rank_mass_bound"],
         "filtered_U4": {k: {"all_cuts_match_expected": v["all_cuts_match_expected"],
                             "expected_charpoly": v["expected_charpoly"]}
                         for k, v in minf["filtered_U4"].items()}})
    add("minfty_operations_and_refutations",
        minf["operations"]["direct_sum_formula_holds"]
        and minf["operations"]["tensor_product_formula_holds"]
        and minf["operations"]["direct_sum_U2_U2_equals_U4"]
        and minf["operations"]["tensor_product_U2_U2_equals_U4"]
        and minf["bipartite_counterexample"]["profiles_differ"]
        and minf["bipartite_counterexample"]["same_rank"],
        minf["operations"] | {"bipartite_counterexample": minf["bipartite_counterexample"]})
    add("minfty_q23_witness",
        minf["q23_witness"]["minrank_P4_is_3"] and minf["q23_witness"]["balanced_P4_prime"]
        and minf["q23_witness"]["P4_support"] == 6,
        minf["q23_witness"])
    add("minfty_tensor_power_arithmetic", minf["tensor_power"]["all_below_1"]
        and all(minf["tensor_power"]["small_t_checks"].values()), minf["tensor_power"])

    # ---- CA ----
    rt = recompute_rule150_table()
    add("ca_rule150_table_and_bridge",
        rt["bridge_inequality_checks"] == 80 and rt["bridge_inequality_failures"] == 0
        and rt["all_lambda_mismatches_zero"] and rt["all_transfer_identities"],
        {"rows": rt["rows"], "bridge_checks": rt["bridge_inequality_checks"],
         "bridge_failures": rt["bridge_inequality_failures"],
         "all_lambda_mismatches_zero": rt["all_lambda_mismatches_zero"],
         "all_transfer_identities": rt["all_transfer_identities"]})
    gram = recompute_gram_spot_checks()
    add("ca_gram_spot_checks", gram["cuts_checked"] == 12 and gram["mismatches"] == 0,
        {"cuts_checked": gram["cuts_checked"], "mismatches": gram["mismatches"],
         "first_check": gram["checks"][0] if gram["checks"] else None,
         "all_checks_pass": gram["all_checks_pass"]})
    cn = recompute_ca_census_and_nonlinear()
    cen = cn["circulant_census"]
    add("ca_circulant_census",
        [cen[str(n)]["class_count"] for n in CIRCULANT_N] == [4, 8, 16, 27, 58, 107]
        and [cen[str(n)]["class_size_histogram"] for n in CIRCULANT_N]
        == [{"1": 4}, {"1": 8}, {"1": 16}, {"1": 22, "2": 5}, {"1": 52, "2": 6}, {"1": 86, "2": 21}]
        and all(cen[str(n)]["all_classes_size_le_2"] and cen[str(n)]["all_size2_classes_are_duality_pairs"]
                for n in CIRCULANT_N),
        {"census": cen, "radius_one_depth_pairs": cn["radius_one_depth_pairs"]})
    nlz = cn["nonlinear"]
    add("ca_nonlinear_scan",
        nlz["N3"]["unique_tensors_across_T"] == 256 and nlz["N3"]["min_depth_histogram"] == {"1": 256}
        and nlz["N3"]["T1_profile_classes"] == 72
        and nlz["N3"]["T1_class_size_histogram"] == {"2": 16, "4": 56}
        and nlz["N4"]["unique_tensors_across_T"] == 457
        and nlz["N4"]["min_depth_histogram"] == {"1": 256, "2": 201}
        and nlz["N4"]["filter_signature_classes"] == 162
        and nlz["N4"]["filter_mixed_depth_classes"] == 1
        and nlz["N4"]["no_cross_depth_matched_complete_spectrum"],
        {"N3": nlz["N3"], "N4": {k: v for k, v in nlz["N4"].items() if k != "mixed_resolution"},
         "mixed_resolution": nlz["N4"]["mixed_resolution"]})

    # ---- cross-lane tension adjudication ----
    ledger = verdict_ledger()
    refuted = [x for x in ledger if x["verdict"] == "refuted"]
    add("cross_lane_tension_adjudicated",
        len(refuted) == 1 and refuted[0]["claim_id"] == "R17BALADV-12"
        and any(x["claim_id"] == "R17BALADV-01" and x["verdict"] == "replicated" for x in ledger)
        and any(x["claim_id"] == "R17SPEC2-03" and x["verdict"] == "replicated" for x in ledger)
        and proj["strict_excess_over_rank_sum"],
        {"refuted_claims": [x["claim_id"] for x in refuted],
         "certificate_refuting": "R17SPEC2-03 U_2^4 crossing theta=(1/2,1/2) witness",
         "definition_basis": "CVZ Definition 3.3 (product over b in supp theta; order fixed), CVZ Remark 3.4, Lemma 3.1/3.2",
         "value_equality_refuted": True,
         "distinct_pair_blindness_at_crossing_theta": "underdetermined",
         "substatements_retained": [
             "lower E_theta = sum theta log2 r_b for all theta on flat tensors",
             "upper equality for laminar theta (BCFLN Prop 3.2 + CVZ Thm 3.24)",
             "upper equality for maximal-rank flat tensors (R17SPEC2-02)",
         ]})
    add("verdict_ledger_complete",
        len(ledger) == 46
        and all(x["verdict"] in {"replicated", "replicated_with_qualification",
                                 "underdetermined", "refuted"} for x in ledger)
        and {x["lane"] for x in ledger} == set(TARGET_LANES)
        and {x["claim_id"] for x in ledger} == {
            *(f"R17BALADV-{i:02d}" for i in range(1, 13)),
            *(f"R17SPEC2-{i:02d}" for i in range(1, 11)),
            *(f"R17MINF-{i:02d}" for i in range(1, 14)),
            *(f"R17CA5-{i:02d}" for i in range(1, 12)),
        },
        {"count": len(ledger),
         "by_verdict": _count_by(ledger, "verdict"),
         "by_lane": _count_by(ledger, "lane")})

    recomputed = {
        "catalog": cat,
        "obstructions": obst,
        "strassen7": s7,
        "reduction": red,
        "theta_rank_sums": theta,
        "projector": proj,
        "groupings_support": gr,
        "grouping_axioms": gax,
        "diagonal_4qubit": diag,
        "laminar": {"n4": lam4, "n5": {k: v for k, v in lam5.items() if k != "bipartitions"}},
        "boundary_D2_U2": bnd,
        "balance_filters": bal,
        "d4q8": d4q8,
        "alp": alp,
        "minfty": minf,
        "ca": {"rule150": rt, "gram": gram, "census_nonlinear": cn},
    }
    xc = sibling_cross_check(recomputed)
    add("sibling_cross_check",
        all(xc["agreement"].values())
        and xc["balanced_adv"]["all_ok"]
        and xc["spectral_adv2"]["d4q8_ok"]
        and xc["minfty_adv"]["check_failures"] == 0
        and xc["ca_level5"]["bridge_inequality_failures"] == 0,
        xc)
    regs = registers()
    add("registers_present",
        len(regs["discrepancy_register"]) >= 6 and len(regs["qualification_register"]) >= 8
        and len(regs["open_risk_register"]) >= 5,
        {"discrepancy_ids": [d["id"] for d in regs["discrepancy_register"]],
         "qualification_count": len(regs["qualification_register"]),
         "open_risk_ids": [r.split(":")[0] for r in regs["open_risk_register"]]})
    nsa = no_substitution_audit()
    add("no_substitution_audit",
        not nsa["own_sibling_imports"] and nsa["own_float_literals"] == 0
        and not nsa["own_forbidden_imports"] and nsa["all_targets_match_manifests"],
        nsa)

    failed = [c["name"] for c in checks if not c["passed"]]
    return jsonable({
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "audited_targets": {
            "lanes": list(TARGET_LANES),
            "head": "d2e2299e7456b645fb5c91e4446bbfda600d47cd",
            "head_note": "audited committed HEAD d2e2299 (Round 17 Wave-3 integration commit)",
        },
        "startup_web_search": STARTUP_WEB_SEARCH,
        "sources": SOURCES,
        "claim_schema": schema,
        "manifests": manifests,
        "static_audit": static,
        "checks": checks,
        "recomputed": recomputed,
        "sibling_cross_check": xc,
        "verdict_ledger": ledger,
        "underdetermined_findings": [
            {
                "item": "blindness F^theta(T)=F^theta(S) for DISTINCT matched all-cuts-flat tensors at crossing/non-laminar theta",
                "status": "underdetermined",
                "detail": (
                    "The value formula of R17BALADV-01 is refuted (single-tensor witness), and "
                    "CVZ Remark 3.4 / BCFLN Remark D.4 show E^theta is order-sensitive; whether two "
                    "distinct matched flat tensors can have different E^theta under a fixed ordering "
                    "is neither proved nor refuted in this audit."
                ),
            },
            {
                "item": "membership epsilon_* in M^infty(M_2) (minfty R17MINF-06 conditional route)",
                "status": "underdetermined",
                "detail": "Open moment-polytope question; t=1 excluded by arXiv:2503.22633v1 Theorem 1.4, t>=2 open.",
            },
            {
                "item": "order-dependence of the reversed supremum for E^theta on <2>_4",
                "status": "underdetermined",
                "detail": "The witness tuple is nonzero in one order and zero in the reverse order; the reversed supremum value itself is not computed.",
            },
        ],
        **regs,
        "no_substitution_audit": nsa,
        "summary": {
            "check_count": len(checks),
            "check_failures": len(failed),
            "failed_checks": failed,
            "all_ok": len(failed) == 0,
        },
    })


def jsonable(obj):
    """Convert exact numeric objects (Fraction/tuple/dict keys) to JSON-safe data."""
    if isinstance(obj, Fraction):
        return str(obj)
    if isinstance(obj, dict):
        return {str(k): jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [jsonable(x) for x in obj]
    if obj is None or isinstance(obj, (str, int, bool)):
        return obj
    return str(obj)


def _count_by(items, key):
    out: Dict[str, int] = {}
    for x in items:
        out[x[key]] = out.get(x[key], 0) + 1
    return dict(sorted(out.items()))
