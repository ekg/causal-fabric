"""Round-17 Wave-4 lane ``spectral_exotic``.

Self-contained exact core for candidate universal spectral points and
no-go statements beyond the Wave-3 class QG4.

All arithmetic is exact: Python integers and :class:`fractions.Fraction`,
plus the exact quadratic field ``Q(sqrt(2), i)`` (class ``QSI``) used for the
D4/Q8 Fourier-unitary re-check.  There is no floating point, randomness,
wall clock, or sibling-lane import in this module, ``sections.py``,
``run_all.py``, ``data/results.json`` or ``manifest.json``.

Conventions
-----------
* A ``k``-tensor is a sparse ``dict`` mapping index tuples of length ``k`` to
  integer amplitudes (all tensor families in this lane are integer-valued).
* A bipartition is represented by a canonical mask ``m`` with bit 0 set and
  ``m != (1<<k)-1`` (i.e. both the subset and its complement are nonempty).
* ``rho_b(T) = Tr_{b^c} |T><T| / <T,T>``; the flattening rank across ``b`` is
  the rank of the flattened matrix.
* A cut is *flat* when every nonzero eigenvalue of ``rho_b`` equals
  ``1/r_b`` where ``r_b`` is the flattening rank.  With integer flattening
  matrix ``M`` and Gram matrix ``G = M M^T`` (rank ``r``, trace ``tr``), this
  is equivalent to the exact integer identity ``r G^2 = tr G``.
* All bounded finite computations certify finite identities/orderings only.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from math import gcd
from typing import Dict, List, Sequence, Tuple

F = Fraction
Tensor = Dict[Tuple[int, ...], int]
IntMatrix = List[List[int]]


# ---------------------------------------------------------------------------
# exact integer linear algebra
# ---------------------------------------------------------------------------


def rank_int(M: Sequence[Sequence[int]]) -> int:
    """Exact rank over Q of an integer matrix via fraction-free elimination."""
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


def rank_fraction(M: Sequence[Sequence[object]]) -> int:
    """Exact rank over Q of a matrix with Fraction/int entries."""
    if not M or not M[0]:
        return 0
    A = [[F(x) for x in row] for row in M]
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
        r += 1
        if r == m:
            break
    return r


def matmul_int(A: Sequence[Sequence[int]], B: Sequence[Sequence[int]]) -> IntMatrix:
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


# ---------------------------------------------------------------------------
# tensors: construction, direct sum, tensor product, restrictions
# ---------------------------------------------------------------------------


def clean(T: Dict[Tuple[int, ...], int]) -> Tensor:
    return {k: v for k, v in T.items() if v}


def tensor_norm_sq(T: Tensor) -> int:
    return sum(v * v for v in T.values())


def support_size(T: Tensor) -> int:
    return len(T)


def unit_tensor(r: int, k: int):
    T = {(i,) * k: 1 for i in range(r)}
    return T, tuple([r] * k)


def delta_tensor(d: int, k: int):
    return unit_tensor(d, k)


def matrix_mult_tensor(n1: int, n2: int, n3: int):
    """Tensor of matrix multiplication (n1 x n2) times (n2 x n3).

    Local dimensions are (n1*n2, n2*n3, n1*n3); the third mode indexes
    output entries (i, k).  The bracket convention is <n1, n2, n3>.
    """
    T: Dict[Tuple[int, ...], int] = {}
    for i in range(n1):
        for j in range(n2):
            for k in range(n3):
                key = (i * n2 + j, j * n3 + k, i * n3 + k)
                T[key] = T.get(key, 0) + 1
    return clean(T), (n1 * n2, n2 * n3, n1 * n3)


def group_z2z2():
    n = 4
    mul = [[a ^ b for b in range(n)] for a in range(n)]
    inv = list(range(n))
    return mul, inv, n


def group_d4():
    def mul_one(x: int, y: int) -> int:
        r1, s1 = x % 4, x // 4
        r2, s2 = y % 4, y // 4
        r = (r1 + (r2 if s1 == 0 else -r2)) % 4
        s = s1 ^ s2
        return s * 4 + r

    n = 8
    mul = [[mul_one(i, j) for j in range(n)] for i in range(n)]
    inv = [0] * n
    for i in range(n):
        for j in range(n):
            if mul[i][j] == 0 and mul[j][i] == 0:
                inv[i] = j
    return mul, inv, n


def group_q8():
    table = {(0, u): (0, u) for u in range(4)}
    for u in range(4):
        table[(u, 0)] = (0, u)
    table.update({
        (1, 1): (1, 0), (2, 2): (1, 0), (3, 3): (1, 0),
        (1, 2): (0, 3), (2, 1): (1, 3),
        (2, 3): (0, 1), (3, 2): (1, 1),
        (3, 1): (0, 2), (1, 3): (1, 2),
    })

    def mul_one(x: int, y: int) -> int:
        sx = 1 if x // 4 == 0 else -1
        ux = x % 4
        sy = 1 if y // 4 == 0 else -1
        uy = y % 4
        sgn, u = table[(ux, uy)]
        s = sx * sy * (1 if sgn == 0 else -1)
        return (0 if s == 1 else 1) * 4 + u

    n = 8
    mul = [[mul_one(i, j) for j in range(n)] for i in range(n)]
    inv = [0] * n
    for i in range(n):
        for j in range(n):
            if mul[i][j] == 0 and mul[j][i] == 0:
                inv[i] = j
    return mul, inv, n


def group_axioms(mul, inv) -> dict:
    n = len(mul)
    ident = None
    for i in range(n):
        if all(mul[i][j] == j and mul[j][i] == j for j in range(n)):
            ident = i
            break
    assoc = all(mul[mul[a][b]][c] == mul[a][mul[b][c]]
                for a in range(n) for b in range(n) for c in range(n))
    inv_ok = all(mul[i][inv[i]] == ident and mul[inv[i]][i] == ident
                 for i in range(n))
    return {"order": n, "identity": ident, "associative": bool(assoc),
            "inverse_ok": bool(inv_ok), "ok": bool(assoc and inv_ok and ident is not None)}


def group_tensor(mul, inv):
    """Four-party group tensor T_G = sum_{abcd = e} |a,b,c,d>."""
    n = len(mul)
    T: Dict[Tuple[int, ...], int] = {}
    for a in range(n):
        for b in range(n):
            for c in range(n):
                d = inv[mul[mul[a][b]][c]]
                T[(a, b, c, d)] = T.get((a, b, c, d), 0) + 1
    return clean(T), (n, n, n, n)


def twisted_z2z2_tensor(cocycle: bool):
    """T_alpha = sum_{a,b in Z2^2} alpha(a,b) |a, b, a+b, a+b>.

    ``cocycle=False`` is the trivial cocycle (group algebra C[Z2^2]);
    ``cocycle=True`` the nondegenerate alternating cocycle
    alpha(a,b) = (-1)^{a1 b2 + a2 b1} (twisted group algebra M_2(C)).
    """
    T: Dict[Tuple[int, ...], int] = {}
    for a in range(4):
        for b in range(4):
            c = a ^ b
            alpha = 1
            if cocycle:
                a1, a2 = a & 1, (a >> 1) & 1
                b1, b2 = b & 1, (b >> 1) & 1
                alpha = -1 if (a1 * b2 + a2 * b1) % 2 else 1
            key = (a, b, c, c)
            T[key] = T.get(key, 0) + alpha
    return clean(T), (4, 4, 4, 4)


def gf4_mul(x: int, y: int) -> int:
    res = 0
    for i in range(2):
        if (y >> i) & 1:
            res ^= x << i
    if res & 4:
        res ^= 0b111
    return res & 3


def oa44_tensor(phases: Dict[Tuple[int, int], int]):
    """T = sum_{i,j in GF(4)} alpha_{i,j} |i, j, i+j, i+omega j>."""
    T: Dict[Tuple[int, ...], int] = {}
    for i in range(4):
        for j in range(4):
            k = i ^ j
            l = i ^ gf4_mul(2, j)
            T[(i, j, k, l)] = T.get((i, j, k, l), 0) + phases.get((i, j), 1)
    return clean(T), (4, 4, 4, 4)


def mixed_index(tup: Tuple[int, ...], dims: Tuple[int, ...]) -> int:
    idx = 0
    for a, b in zip(tup, dims):
        idx = idx * b + a
    return idx


def T1_m(m: int):
    """T1_m = M_2(A1,B,C) (x) Bell(A2,D1) (x) ... (x) Bell(A_{m+1},D_m).

    Parties are A = A1 (x) ... (x) A_{m+1}, B, C, D_1, ..., D_m.
    """
    dims = (4 * (2 ** m), 4, 4) + tuple([2] * m)
    T: Dict[Tuple[int, ...], int] = {}
    for i, j, k in product([0, 1], repeat=3):
        for qs in product([0, 1], repeat=m):
            a = mixed_index((i, j) + qs, (2,) * (m + 2))
            b = mixed_index((j, k), (2, 2))
            c = mixed_index((k, i), (2, 2))
            key = (a, b, c) + qs
            T[key] = T.get(key, 0) + 1
    return clean(T), dims


def T2_m(m: int):
    """T2_m = Delta_4(A1,B,C) (x) Bell(A2,D1) (x) ... (x) Bell(A_{m+1},D_m)."""
    dims = (4 * (2 ** m), 4, 4) + tuple([2] * m)
    T: Dict[Tuple[int, ...], int] = {}
    for i in range(4):
        for qs in product([0, 1], repeat=m):
            a = mixed_index((i,) + qs, (4,) + (2,) * m)
            key = (a, i, i) + qs
            T[key] = T.get(key, 0) + 1
    return clean(T), dims


def w_tensor():
    """W-like three-party tensor e1(x)e1(x)e2 + e1(x)e2(x)e1 + e2(x)e1(x)e1."""
    T = {(0, 0, 1): 1, (0, 1, 0): 1, (1, 0, 0): 1}
    return T, (2, 2, 2)


def permute_parties(T: Tensor, dims: Sequence[int], perm: Sequence[int]):
    """New party i is old party perm[i]."""
    T2: Dict[Tuple[int, ...], int] = {}
    for key, val in T.items():
        T2[tuple(key[perm[i]] for i in range(len(dims)))] = val
    dims2 = tuple(dims[perm[i]] for i in range(len(dims)))
    return clean(T2), dims2


def direct_sum(T: Tensor, dims: Sequence[int], S: Tensor, dims2: Sequence[int]):
    """Strassen direct sum: blocks in every party space."""
    k = len(dims)
    D = tuple(dims[i] + dims2[i] for i in range(k))
    out: Dict[Tuple[int, ...], int] = {}
    for key, val in T.items():
        out[key] = out.get(key, 0) + val
    for key, val in S.items():
        nk = tuple(key[i] + dims[i] for i in range(k))
        out[nk] = out.get(nk, 0) + val
    return clean(out), D


def tensor_product(T: Tensor, dims: Sequence[int], S: Tensor, dims2: Sequence[int]):
    """Kronecker / grouped tensor product."""
    k = len(dims)
    D = tuple(dims[i] * dims2[i] for i in range(k))
    out: Dict[Tuple[int, ...], int] = {}
    for key1, val1 in T.items():
        for key2, val2 in S.items():
            nk = tuple(key1[i] * dims2[i] + key2[i] for i in range(k))
            out[nk] = out.get(nk, 0) + val1 * val2
    return clean(out), D


def apply_maps(T: Tensor, dims: Sequence[int], maps: Sequence[Sequence[Sequence[int]]]):
    """Apply linear maps on each leg: S = (A_1 (x) ... (x) A_k) T.

    ``maps[i]`` has shape (out_dim_i, dims[i]).
    """
    k = len(dims)
    out_dims = tuple(len(maps[i]) for i in range(k))
    cur: Dict[Tuple[int, ...], int] = dict(T)
    for leg in range(k):
        A = maps[leg]
        nxt: Dict[Tuple[int, ...], int] = {}
        for key, val in cur.items():
            old = key[leg]
            for a in range(out_dims[leg]):
                w = A[a][old]
                if w:
                    nk = key[:leg] + (a,) + key[leg + 1:]
                    nxt[nk] = nxt.get(nk, 0) + val * w
        cur = {kk: vv for kk, vv in nxt.items() if vv}
    return clean(cur), out_dims


def identity_map(d: int) -> IntMatrix:
    return [[1 if i == j else 0 for j in range(d)] for i in range(d)]


# ---------------------------------------------------------------------------
# flattenings, Gram matrices, flatness, rank profiles
# ---------------------------------------------------------------------------


def canonical_masks(k: int) -> List[int]:
    full = (1 << k) - 1
    return [m for m in range(1, full) if (m & 1)]


def flatten_matrix(T: Tensor, dims: Sequence[int], mask: int):
    """Return (M, row_keys, col_keys, dim_S, dim_C) for the cut ``mask``.

    Rows are indexed by the subset of parties in ``mask``, columns by the
    complementary subset, both in sorted lexicographic order.
    """
    k = len(dims)
    S = [i for i in range(k) if (mask >> i) & 1]
    C = [i for i in range(k) if not ((mask >> i) & 1)]
    rows: Dict[Tuple[int, ...], Dict[Tuple[int, ...], int]] = {}
    for key, val in T.items():
        if not val:
            continue
        rk = tuple(key[i] for i in S)
        ck = tuple(key[i] for i in C)
        d = rows.setdefault(rk, {})
        d[ck] = d.get(ck, 0) + val
    row_keys = sorted(rows.keys())
    cols = set()
    for rk in row_keys:
        for ck, v in rows[rk].items():
            if v:
                cols.add(ck)
    col_keys = sorted(cols)
    ci = {c: i for i, c in enumerate(col_keys)}
    M = [[0] * len(col_keys) for _ in row_keys]
    for i, rk in enumerate(row_keys):
        for ck, v in rows[rk].items():
            if v:
                M[i][ci[ck]] = v
    dim_S = 1
    for i in S:
        dim_S *= dims[i]
    dim_C = 1
    for i in C:
        dim_C *= dims[i]
    return M, row_keys, col_keys, dim_S, dim_C


def _as_wide(M):
    """Return a version of M with at most as many rows as columns."""
    if len(M) > (len(M[0]) if M else 0):
        return [list(row) for row in zip(*M)]
    return M


def cut_rank(T: Tensor, dims: Sequence[int], mask: int) -> int:
    M, _, _, _, _ = flatten_matrix(T, dims, mask)
    return rank_int(_as_wide(M))


def cut_info(T: Tensor, dims: Sequence[int], mask: int) -> dict:
    M, _, _, dim_S, dim_C = flatten_matrix(T, dims, mask)
    M = _as_wide(M)
    r = rank_int(M)
    n = len(M)
    G = [[0] * n for _ in range(n)]
    for i in range(n):
        Mi = M[i]
        for j in range(i, n):
            Mj = M[j]
            s = 0
            for t in range(len(Mi)):
                if Mi[t] and Mj[t]:
                    s += Mi[t] * Mj[t]
            G[i][j] = s
            G[j][i] = s
    tr = sum(G[i][i] for i in range(n))
    flat = True
    if r == 0:
        flat = True
    else:
        for i in range(n):
            if not flat:
                break
            Gi = G[i]
            for j in range(n):
                s = 0
                for t in range(n):
                    if Gi[t] and G[t][j]:
                        s += Gi[t] * G[t][j]
                if r * s != tr * G[i][j]:
                    flat = False
                    break
    return {
        "mask": mask,
        "dim_S": dim_S,
        "dim_C": dim_C,
        "rank": r,
        "flat": bool(flat),
        "trace_G": tr,
        "nonzero_eig": ("1/" + str(r)) if (flat and r) else None,
        "zeros": dim_S - r,
        "max_rank": bool(r == min(dim_S, dim_C)),
    }


def profile(T: Tensor, dims: Sequence[int], k: int) -> List[dict]:
    return [cut_info(T, dims, m) for m in canonical_masks(k)]


def profile_ranks(T: Tensor, dims: Sequence[int], k: int) -> Tuple[int, ...]:
    return tuple(c["rank"] for c in profile(T, dims, k))


def profile_vector(T: Tensor, dims: Sequence[int], k: int) -> Tuple[int, ...]:
    return profile_ranks(T, dims, k)


def profile_signature(prof: List[dict]):
    return tuple((c["mask"], c["rank"], c["flat"], c["nonzero_eig"],
                  c["zeros"], c["dim_S"], c["dim_C"]) for c in prof)


def profiles_equal(p: List[dict], q: List[dict]) -> bool:
    return profile_signature(p) == profile_signature(q)


def balanced_info(T: Tensor, dims: Sequence[int], k: int) -> dict:
    """Balanced means rho_i(T) = I_{d_i}/d_i on every singleton cut."""
    full = (1 << k) - 1
    rows = []
    ok = True
    for i in range(k):
        mask = 1 if i == 0 else (full ^ (1 << i))
        info = cut_info(T, dims, mask)
        b = bool(info["flat"] and info["rank"] == dims[i])
        rows.append({"party": i, "mask": mask, "rank": info["rank"],
                     "dim": dims[i], "flat": info["flat"], "balanced": b})
        ok = ok and b
    return {"balanced": ok, "parties": rows}


# ---------------------------------------------------------------------------
# Q(sqrt(2), i) and D4/Q8 Fourier unitaries (independent re-certification)
# ---------------------------------------------------------------------------


class QSI:
    """Exact a + b*sqrt(2) + (c + d*sqrt(2)) i with rational entries."""

    __slots__ = ("a", "b", "c", "d")

    def __init__(self, a=0, b=0, c=0, d=0):
        self.a = F(a)
        self.b = F(b)
        self.c = F(c)
        self.d = F(d)

    def __add__(self, o):
        if not isinstance(o, QSI):
            o = QSI(o)
        return QSI(self.a + o.a, self.b + o.b, self.c + o.c, self.d + o.d)

    def __sub__(self, o):
        if not isinstance(o, QSI):
            o = QSI(o)
        return QSI(self.a - o.a, self.b - o.b, self.c - o.c, self.d - o.d)

    def __neg__(self):
        return QSI(-self.a, -self.b, -self.c, -self.d)

    def __mul__(self, o):
        if not isinstance(o, QSI):
            o = QSI(o)

        def mul2(p, q):
            return (p[0] * q[0] + 2 * p[1] * q[1],
                    p[0] * q[1] + p[1] * q[0])

        x, y = (self.a, self.b), (self.c, self.d)
        z, w = (o.a, o.b), (o.c, o.d)
        re = (x[0] * z[0] + 2 * x[1] * z[1] - (y[0] * w[0] + 2 * y[1] * w[1]),
              x[0] * z[1] + x[1] * z[0] - (y[0] * w[1] + y[1] * w[0]))
        im = (x[0] * w[0] + 2 * x[1] * w[1] + y[0] * z[0] + 2 * y[1] * z[1],
              x[0] * w[1] + x[1] * w[0] + y[0] * z[1] + y[1] * z[0])
        return QSI(re[0], re[1], im[0], im[1])

    def conj(self):
        return QSI(self.a, self.b, -self.c, -self.d)

    def __eq__(self, o):
        if not isinstance(o, QSI):
            o = QSI(o)
        return (self.a, self.b, self.c, self.d) == (o.a, o.b, o.c, o.d)

    def __repr__(self):
        return f"QSI({self.a},{self.b},{self.c},{self.d})"


QSI_ZERO = QSI(0)
QSI_ONE = QSI(1)
QSI_MONE = QSI(-1)
QSI_I = QSI(0, 0, 1, 0)
QSI_Q = QSI(0, F(1, 4))


def qsi_matmul(A, B):
    n, k, m = len(A), len(B), len(B[0])
    out = [[QSI_ZERO for _ in range(m)] for _ in range(n)]
    for i in range(n):
        for t in range(k):
            a = A[i][t]
            if a == QSI_ZERO:
                continue
            for j in range(m):
                b = B[t][j]
                if b != QSI_ZERO:
                    out[i][j] = out[i][j] + a * b
    return out


def qsi_dag(A):
    return [[A[j][i].conj() for j in range(len(A))] for i in range(len(A[0]))]


def qsi_is_unitary(U) -> bool:
    n = len(U)
    P = qsi_matmul(qsi_dag(U), U)
    return all(P[i][j] == QSI(1 if i == j else 0)
               for i in range(n) for j in range(n))


def qsi_apply_legs(T: Dict[Tuple[int, ...], QSI], Gs):
    cur: Dict[Tuple[int, ...], QSI] = dict(T)
    for leg in range(len(Gs)):
        G = Gs[leg]
        out: Dict[Tuple[int, ...], QSI] = {}
        for key, val in cur.items():
            old = key[leg]
            for a in range(len(G)):
                w = G[a][old]
                if w != QSI_ZERO:
                    nk = key[:leg] + (a,) + key[leg + 1:]
                    out[nk] = out.get(nk, QSI_ZERO) + val * w
        cur = {k: v for k, v in out.items() if v != QSI_ZERO}
    return cur


def _d4_two_dim_rep(r: int, s: int):
    R = [[QSI_ZERO, QSI_MONE], [QSI_ONE, QSI_ZERO]]
    S = [[QSI_ONE, QSI_ZERO], [QSI_ZERO, QSI_MONE]]
    M = [[QSI_ONE, QSI_ZERO], [QSI_ZERO, QSI_ONE]]
    for _ in range(r):
        M = qsi_matmul(M, R)
    if s:
        M = qsi_matmul(M, S)
    return M


def _q8_two_dim_rep(sign: int, u: int):
    I2 = [[QSI_I, QSI_ZERO], [QSI_ZERO, -QSI_I]]
    J2 = [[QSI_ZERO, QSI_ONE], [QSI_MONE, QSI_ZERO]]
    K2 = qsi_matmul(I2, J2)
    base = {0: [[QSI_ONE, QSI_ZERO], [QSI_ZERO, QSI_ONE]],
            1: I2, 2: J2, 3: K2}
    M = base[u]
    if sign == -1:
        M = [[-x for x in row] for row in M]
    return M


def fourier_unitary_d4():
    elems = [(r, s) for s in (0, 1) for r in range(4)]
    chars = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
    U = [[QSI_ZERO for _ in range(8)] for _ in range(8)]
    for ci, (eps, eta) in enumerate(chars):
        for gi, (r, s) in enumerate(elems):
            U[ci][gi] = QSI_Q * QSI((eps ** r) * (eta ** s))
    for gi, (r, s) in enumerate(elems):
        M = _d4_two_dim_rep(r, s)
        for a in range(2):
            for b in range(2):
                U[4 + 2 * a + b][gi] = QSI(F(1, 2)) * M[a][b]
    return U


def fourier_unitary_q8():
    elems = [(sg, u) for sg in (1, -1) for u in range(4)]
    chars = [(1, 1), (1, -1), (-1, 1), (-1, -1)]

    def chi(a, b, u):
        if u == 0:
            return 1
        if u == 1:
            return a
        if u == 2:
            return b
        return a * b

    U = [[QSI_ZERO for _ in range(8)] for _ in range(8)]
    for ci, (a, b) in enumerate(chars):
        for gi, (sg, u) in enumerate(elems):
            U[ci][gi] = QSI_Q * QSI(chi(a, b, u))
    for gi, (sg, u) in enumerate(elems):
        M = _q8_two_dim_rep(sg, u)
        for a in range(2):
            for b in range(2):
                U[4 + 2 * a + b][gi] = QSI(F(1, 2)) * M[a][b]
    return U


def group_tensor_qsi(mul, inv):
    n = len(mul)
    T = {}
    for a in range(n):
        for b in range(n):
            for c in range(n):
                d = inv[mul[mul[a][b]][c]]
                T[(a, b, c, d)] = QSI_ONE
    return T


# ---------------------------------------------------------------------------
# helpers for exact integer/interval certificates
# ---------------------------------------------------------------------------


def frac_pow_lt(a: int, b: int, k: int, num: int, den: int = 1) -> bool:
    """Return True iff (a/b)^k < num/den, exactly in integers."""
    return (a ** k) * den < num * (b ** k)


def frac_pow_gt(a: int, b: int, k: int, num: int, den: int = 1) -> bool:
    return (a ** k) * den > num * (b ** k)


def poly_difference_strassen_reference():
    """Return the seven integer terms (u,v,w) of Strassen's 7-mult algorithm."""
    return [
        ([1, 0, 0, 1], [1, 0, 0, 1], [1, 0, 0, 1]),
        ([0, 0, 1, 1], [1, 0, 0, 0], [0, 0, 1, -1]),
        ([1, 0, 0, 0], [0, 1, 0, -1], [0, 1, 0, 1]),
        ([0, 0, 0, 1], [-1, 0, 1, 0], [1, 0, 1, 0]),
        ([1, 1, 0, 0], [0, 0, 0, 1], [-1, 1, 0, 0]),
        ([-1, 0, 1, 0], [1, 1, 0, 0], [0, 0, 0, 1]),
        ([0, 1, 0, -1], [0, 0, 1, 1], [1, 0, 0, 0]),
    ]


def T_pq(p: int, q: int):
    """ALP tensor T_{p,q} = <p>_{1,3} (+) <q>_{1,4} (+) <p>_{2,4} (+) <q>_{2,3}.

    Modes are indexed 0,1,2,3 corresponding to 1,2,3,4 in ALP.
    """
    summands = [((0, 2), p), ((0, 3), q), ((1, 3), p), ((1, 2), q)]
    dims = [0, 0, 0, 0]
    starts = []
    for modes_, n in summands:
        st = [dims[m] for m in range(4)]
        for m in range(4):
            dims[m] += (n if m in modes_ else 1)
        starts.append(st)
    T: Dict[Tuple[int, ...], int] = {}
    for si, (modes_, n) in enumerate(summands):
        for k in range(n):
            key = tuple(starts[si][m] + (k if m in modes_ else 0) for m in range(4))
            T[key] = T.get(key, 0) + 1
    return clean(T), tuple(dims)
