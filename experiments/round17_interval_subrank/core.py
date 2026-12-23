"""Exact-arithmetic core for the Round-17 Wave-5 lane `interval_subrank`.

Owned paths: ``experiments/round17_interval_subrank/`` and
``tests/test_round17_interval_subrank.py``.  No floating point, no randomness,
no wall clock and no sibling-lane import enters this module.

Arithmetic fields used:

* ``int`` and ``fractions.Fraction``;
* the Gaussian rationals ``Q(i)`` represented as pairs ``(re, im)`` of
  ``Fraction`` objects;
* the exact field ``Q(sqrt(2), i)`` represented as 4-tuples
  ``(a, b, c, d) = a + b i + c sqrt(2) + d i sqrt(2)`` of ``Fraction``
  objects (used only for the D4/Q8 Fourier unitary re-verification);
* ``GF(4)`` represented as ``F_2^2`` with explicit multiplication table
  (used to build the AME(4,4) orthogonal-array support).

All finite computations are exact certificates; bounded finite checks never
prove an unbounded or asymptotic statement.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from typing import Any, Dict, Iterable, List, Sequence, Tuple

# ---------------------------------------------------------------------------
# Q(i) exact arithmetic: pairs (re, im) of Fractions
# ---------------------------------------------------------------------------

QI = Tuple[Fraction, Fraction]


def qi(a: Any = 0, b: Any = 0) -> QI:
    if isinstance(a, tuple):
        return (Fraction(a[0]), Fraction(a[1]))
    return (Fraction(a), Fraction(b))


Q0: QI = (Fraction(0), Fraction(0))
Q1: QI = (Fraction(1), Fraction(0))


def q_add(x: QI, y: QI) -> QI:
    return (x[0] + y[0], x[1] + y[1])


def q_sub(x: QI, y: QI) -> QI:
    return (x[0] - y[0], x[1] - y[1])


def q_neg(x: QI) -> QI:
    return (-x[0], -x[1])


def q_mul(x: QI, y: QI) -> QI:
    return (
        x[0] * y[0] - x[1] * y[1],
        x[0] * y[1] + x[1] * y[0],
    )


def q_conj(x: QI) -> QI:
    return (x[0], -x[1])


def q_norm_sq(x: QI) -> Fraction:
    return x[0] * x[0] + x[1] * x[1]


def q_inv(x: QI) -> QI:
    n = q_norm_sq(x)
    if n == 0:
        raise ZeroDivisionError("zero Gaussian rational")
    return (x[0] / n, -x[1] / n)


def q_is_zero(x: QI) -> bool:
    return x[0] == 0 and x[1] == 0


def q_is_real(x: QI) -> bool:
    return x[1] == 0


def q_str(x: QI) -> str:
    a, b = x
    if b == 0:
        return str(a)
    if a == 0:
        return "%si" % (b,)
    if b > 0:
        return "%s+%si" % (a, b)
    return "%s%si" % (a, b)


def as_q(x: Any) -> QI:
    if isinstance(x, tuple):
        return qi(x)
    return (Fraction(x), Fraction(0))


# ---------------------------------------------------------------------------
# Q(sqrt(2), i) exact arithmetic: (a, b, c, d) = a + b s + i (c + d s)
# with s = sqrt(2), s^2 = 2, i^2 = -1, and i, s commuting.
# ---------------------------------------------------------------------------

QSI = Tuple[Fraction, Fraction, Fraction, Fraction]


def qsi(a: Any = 0, b: Any = 0, c: Any = 0, d: Any = 0) -> QSI:
    return (Fraction(a), Fraction(b), Fraction(c), Fraction(d))


QSI0: QSI = qsi(0)
QSI1: QSI = qsi(1)
QSI_NEG1: QSI = qsi(-1)
QSI_I: QSI = qsi(0, 0, 1, 0)
QSI_Q: QSI = qsi(0, Fraction(1, 4), 0, 0)  # 1/sqrt(8) = sqrt(2)/4


def qsi_add(x: QSI, y: QSI) -> QSI:
    return (x[0] + y[0], x[1] + y[1], x[2] + y[2], x[3] + y[3])


def qsi_neg(x: QSI) -> QSI:
    return (-x[0], -x[1], -x[2], -x[3])


def qsi_mul(x: QSI, y: QSI) -> QSI:
    # (a + b s) + i (c + d s) with s = sqrt(2), i^2 = -1
    a, b, c, d = x
    e, f, g, h = y
    re0 = a * e + 2 * b * f - (c * g + 2 * d * h)
    re1 = a * f + b * e - (c * h + d * g)
    im0 = a * g + 2 * b * h + c * e + 2 * d * f
    im1 = a * h + b * g + c * f + d * e
    return (re0, re1, im0, im1)


def qsi_conj(x: QSI) -> QSI:
    # conjugation over Q(i), fixing sqrt(2)
    return (x[0], x[1], -x[2], -x[3])


def qsi_is_zero(x: QSI) -> bool:
    return x == QSI0


def qsi_matmul(A: List[List[QSI]], B: List[List[QSI]]) -> List[List[QSI]]:
    n, k, m = len(A), len(B), len(B[0])
    out = [[QSI0 for _ in range(m)] for _ in range(n)]
    for i in range(n):
        for t in range(k):
            a = A[i][t]
            if qsi_is_zero(a):
                continue
            for j in range(m):
                b = B[t][j]
                if not qsi_is_zero(b):
                    out[i][j] = qsi_add(out[i][j], qsi_mul(a, b))
    return out


def qsi_dag(A: List[List[QSI]]) -> List[List[QSI]]:
    return [[qsi_conj(A[j][i]) for j in range(len(A))] for i in range(len(A[0]))]


def qsi_is_unitary(U: List[List[QSI]]) -> bool:
    n = len(U)
    P = qsi_matmul(qsi_dag(U), U)
    return all(P[i][j] == (QSI1 if i == j else QSI0)
               for i in range(n) for j in range(n))


def qsi_apply_legs(T: Dict[Tuple[int, ...], QSI],
                   Gs: Sequence[List[List[QSI]]]) -> Dict[Tuple[int, ...], QSI]:
    cur = dict(T)
    for leg, G in enumerate(Gs):
        out: Dict[Tuple[int, ...], QSI] = {}
        for key, val in cur.items():
            old = key[leg]
            for new in range(len(G)):
                w = G[new][old]
                if qsi_is_zero(w):
                    continue
                nk = key[:leg] + (new,) + key[leg + 1:]
                out[nk] = qsi_add(out.get(nk, QSI0), qsi_mul(val, w))
        cur = {k: v for k, v in out.items() if not qsi_is_zero(v)}
    return cur


# ---------------------------------------------------------------------------
# GF(4) exact arithmetic for the AME(4,4) orthogonal-array support
# Elements are 0,1,2,3 with bits (a0,a1); 2 represents omega with omega^2 = omega + 1.
# ---------------------------------------------------------------------------

def gf4_add(a: int, b: int) -> int:
    return a ^ b


def gf4_mul(a: int, b: int) -> int:
    a0, a1 = a & 1, (a >> 1) & 1
    b0, b1 = b & 1, (b >> 1) & 1
    c0 = a0 * b0
    c1 = a0 * b1 + a1 * b0
    c2 = a1 * b1  # omega^2 = omega + 1
    return ((c0 + c2) % 2) | (((c1 + c2) % 2) << 1)


# ---------------------------------------------------------------------------
# Tensors: dict from coordinate tuple to Q(i) coefficient (Fraction pairs)
# ---------------------------------------------------------------------------

Tensor = Dict[Tuple[int, ...], QI]


def t_from_int(d: Dict[Tuple[int, ...], int]) -> Tensor:
    return {k: (Fraction(v), Fraction(0)) for k, v in d.items() if v != 0}


def t_support(T: Tensor) -> int:
    return sum(1 for v in T.values() if not q_is_zero(v))


def t_norm_sq(T: Tensor) -> Fraction:
    s = Fraction(0)
    for v in T.values():
        s += q_norm_sq(v)
    return s


def t_equal(T: Tensor, S: Tensor) -> bool:
    keys = set(T) | set(S)
    for k in keys:
        if q_sub(T.get(k, Q0), S.get(k, Q0)) != Q0:
            return False
    return True


def unit_tensor(k: int, r: int) -> Tensor:
    return {tuple([j] * k): Q1 for j in range(r)}


def apply_local_maps(T: Tensor, dims: Sequence[int],
                     maps: Sequence[List[List[QI]]]) -> Tensor:
    """Apply local linear maps ``maps[leg][new][old]`` to every leg of ``T``."""
    k = len(dims)
    out: Dict[Tuple[int, ...], QI] = {}
    for coord, val in T.items():
        if q_is_zero(val):
            continue
        opts = []
        for leg in range(k):
            M = maps[leg]
            col = [t for t in range(len(M)) if not q_is_zero(M[t][coord[leg]])]
            opts.append((col, M, coord[leg]))
        for choice in product(*[range(len(o[0])) for o in opts]):
            new_coord = []
            w = val
            for leg in range(k):
                col, M, old = opts[leg]
                new = col[choice[leg]]
                new_coord.append(new)
                w = q_mul(w, M[new][old])
            key = tuple(new_coord)
            out[key] = q_add(out.get(key, Q0), w)
    return {k2: v for k2, v in out.items() if not q_is_zero(v)}


def tensor_product(A: Tensor, dimsA: Sequence[int],
                   B: Tensor, dimsB: Sequence[int]) -> Tuple[Tensor, Tuple[int, ...]]:
    """Kronecker product of two k-tensors grouping the legs (Strassen semiring)."""
    k = len(dimsA)
    dims = [dimsA[i] * dimsB[i] for i in range(k)]
    out: Dict[Tuple[int, ...], QI] = {}
    for ka, va in A.items():
        if q_is_zero(va):
            continue
        for kb, vb in B.items():
            if q_is_zero(vb):
                continue
            key = tuple(ka[i] * dimsB[i] + kb[i] for i in range(k))
            out[key] = q_add(out.get(key, Q0), q_mul(va, vb))
    return ({k2: v for k2, v in out.items() if not q_is_zero(v)}, tuple(dims))


def tensor_power(T: Tensor, dims: Sequence[int], n: int) -> Tuple[Tensor, Tuple[int, ...]]:
    k = len(dims)
    cur: Tensor = {tuple([0] * k): Q1}
    cur_dims: Tuple[int, ...] = tuple([1] * k)
    for _ in range(n):
        cur, cur_dims = tensor_product(cur, cur_dims, T, dims)
    return cur, cur_dims


# ---------------------------------------------------------------------------
# Declared tensor constructors
# ---------------------------------------------------------------------------

def delta_tensor(k: int, d: int) -> Tensor:
    """Unit tensor <d>_k = sum_{j=0}^{d-1} |j>^{otimes k}."""
    return {tuple([j] * k): Q1 for j in range(d)}


def matrix_mult_2() -> Tensor:
    """2x2 matrix multiplication tensor M_2, dims (4,4,4), triangle grouping."""
    T: Dict[Tuple[int, int, int], int] = {}
    for i, j, k in product((0, 1), repeat=3):
        key = (2 * i + j, 2 * j + k, 2 * k + i)
        T[key] = T.get(key, 0) + 1
    return t_from_int(T)


def u3_tensor() -> Tensor:
    """U_3 = cw_2 = sum_{j=1,2} (|0jj> + |j0j> + |jj0>), dims (3,3,3)."""
    T: Dict[Tuple[int, int, int], int] = {}
    for j in (1, 2):
        for key in ((0, j, j), (j, 0, j), (j, j, 0)):
            T[key] = T.get(key, 0) + 1
    return t_from_int(T)


def oa_rows() -> List[Tuple[int, int, int, int]]:
    """The 16 orthogonal-array rows (i, j, i+j, i+omega*j) over GF(4)."""
    rows = []
    for i in range(4):
        for j in range(4):
            k = gf4_add(i, j)
            l = gf4_add(i, gf4_mul(2, j))  # 2 is omega in GF(4)
            rows.append((i, j, k, l))
    return rows


def oa_tensor(sign_minus: bool = False) -> Tensor:
    """AME(4,4) phase tensor: OA sum with optional -1 at (0,0,0,0)."""
    T: Dict[Tuple[int, int, int, int], int] = {}
    for r in oa_rows():
        v = -1 if (sign_minus and r == (0, 0, 0, 0)) else 1
        T[r] = T.get(r, 0) + v
    return t_from_int(T)


def twisted_tensor(kind: str = "trivial") -> Tensor:
    """Twisted Z_2 x Z_2 4-party tensor T_omega = sum omega(a,b)|a,b,a+b,a+b>."""
    if kind not in ("trivial", "pauli"):
        raise ValueError("kind must be 'trivial' or 'pauli'")
    T: Dict[Tuple[int, int, int, int], int] = {}
    for a in range(4):
        for b in range(4):
            if kind == "pauli":
                a1 = (a >> 1) & 1
                b2 = b & 1
                s = -1 if (a1 * b2) % 2 else 1
            else:
                s = 1
            key = (a, b, a ^ b, a ^ b)
            T[key] = T.get(key, 0) + s
    return t_from_int(T)


def rect_tensor(conjugate: bool = False) -> Tensor:
    """Non-flat balanced 4-qubit rectangle pair T = c0|0000>+|0011>+|1100>+c3|1111>."""
    im = Fraction(-1) if conjugate else Fraction(1)
    c = (Fraction(1), im)
    return {
        (0, 0, 0, 0): c,
        (0, 0, 1, 1): Q1,
        (1, 1, 0, 0): Q1,
        (1, 1, 1, 1): c,
    }


def family_dims(m: int) -> List[int]:
    return [4 * (1 << m), 4, 4] + [2] * m


def t1_family(m: int) -> Tuple[Tensor, Tuple[int, ...]]:
    """T1_m = M_2(A1,B,C) (x) Bell(A2,D1) (x) ... (x) Bell(A_{m+1},D_m)."""
    dims = family_dims(m)
    T: Dict[Tuple[int, ...], int] = {}
    for i, j, k in product((0, 1), repeat=3):
        for q in range(1 << m):
            key = [(2 * i + j) * (1 << m) + q, 2 * j + k, 2 * k + i]
            key += [(q >> (m - 1 - r)) & 1 for r in range(m)]
            T[tuple(key)] = T.get(tuple(key), 0) + 1
    return t_from_int(T), tuple(dims)


def t2_family(m: int) -> Tuple[Tensor, Tuple[int, ...]]:
    """T2_m = Delta_4(A1,B,C) (x) Bell(A2,D1) (x) ... (x) Bell(A_{m+1},D_m)."""
    dims = family_dims(m)
    T: Dict[Tuple[int, ...], int] = {}
    for i in range(4):
        for q in range(1 << m):
            key = [i * (1 << m) + q, i, i]
            key += [(q >> (m - 1 - r)) & 1 for r in range(m)]
            T[tuple(key)] = T.get(tuple(key), 0) + 1
    return t_from_int(T), tuple(dims)


# ---------------------------------------------------------------------------
# Order-8 groups D4, Q8 and their group tensors
# ---------------------------------------------------------------------------

def group_d4() -> Tuple[List[List[int]], List[int]]:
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
    return mul, inv


def group_q8() -> Tuple[List[List[int]], List[int]]:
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
    return mul, inv


def group_axioms(mul: List[List[int]], inv: List[int]) -> Dict[str, Any]:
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
    return {"identity": ident, "associative": assoc, "inverses": inv_ok,
            "ok": bool(ident is not None and assoc and inv_ok)}


def group_tensor_qsi(mul: List[List[int]], inv: List[int]) -> Dict[Tuple[int, ...], QSI]:
    """4-party group tensor sum_{abcd=e} |a,b,c,d> with Q(sqrt(2),i) unit entries."""
    n = len(mul)
    T: Dict[Tuple[int, ...], QSI] = {}
    for a in range(n):
        for b in range(n):
            for c in range(n):
                d = inv[mul[mul[a][b]][c]]
                T[(a, b, c, d)] = QSI1
    return T


# ---------------------------------------------------------------------------
# Exact matrix rank and cut profiles (shorter-side Gram)
# ---------------------------------------------------------------------------

def _rank_fraction(mat: List[List[Fraction]]) -> int:
    m = len(mat)
    if m == 0:
        return 0
    n = len(mat[0])
    a = [row[:] for row in mat]
    r = 0
    for col in range(n):
        piv = None
        for i in range(r, m):
            if a[i][col] != 0:
                piv = i
                break
        if piv is None:
            continue
        if piv != r:
            a[r], a[piv] = a[piv], a[r]
        pv = a[r][col]
        rowr = [x / pv for x in a[r]]
        a[r] = rowr
        for i in range(r + 1, m):
            f = a[i][col]
            if f != 0:
                a[i] = [a[i][j] - f * rowr[j] for j in range(n)]
        r += 1
        if r == m:
            break
    return r


def _rank_qi(mat: List[List[QI]]) -> int:
    m = len(mat)
    if m == 0:
        return 0
    n = len(mat[0])
    a = [row[:] for row in mat]
    r = 0
    for col in range(n):
        piv = None
        for i in range(r, m):
            if not q_is_zero(a[i][col]):
                piv = i
                break
        if piv is None:
            continue
        if piv != r:
            a[r], a[piv] = a[piv], a[r]
        inv = q_inv(a[r][col])
        rowr = [q_mul(x, inv) for x in a[r]]
        a[r] = rowr
        for i in range(r + 1, m):
            f = a[i][col]
            if not q_is_zero(f):
                a[i] = [q_sub(a[i][j], q_mul(f, rowr[j])) for j in range(n)]
        r += 1
        if r == m:
            break
    return r


def rank_qi(mat: List[List[QI]]) -> int:
    """Exact rank over Q(i); uses a real Fraction fast path when possible."""
    if all(q_is_real(x) for row in mat for x in row):
        real = [[x[0] for x in row] for row in mat]
        return _rank_fraction(real)
    return _rank_qi(mat)


def canonical_masks(k: int) -> List[int]:
    full = (1 << k) - 1
    return [m for m in range(1, 1 << k) if (m & 1) and m != full]


def _cut_party_sets(k: int, mask: int) -> Tuple[List[int], List[int]]:
    s = [p for p in range(k) if (mask >> p) & 1]
    c = [p for p in range(k) if not ((mask >> p) & 1)]
    return s, c


def _leg_index(coord: Tuple[int, ...], dims: Sequence[int], parties: Sequence[int]) -> int:
    v = 0
    for p in parties:
        v = v * dims[p] + coord[p]
    return v


def flatten_matrix(T: Tensor, dims: Sequence[int], mask: int) -> Tuple[List[List[QI]], int, int]:
    s, c = _cut_party_sets(len(dims), mask)
    dS = 1
    for p in s:
        dS *= dims[p]
    dC = 1
    for p in c:
        dC *= dims[p]
    M = [[Q0 for _ in range(dC)] for _ in range(dS)]
    for coord, amp in T.items():
        if q_is_zero(amp):
            continue
        M[_leg_index(coord, dims, s)][_leg_index(coord, dims, c)] = q_add(
            M[_leg_index(coord, dims, s)][_leg_index(coord, dims, c)], amp)
    return M, dS, dC


def gram_short_side(T: Tensor, dims: Sequence[int], mask: int) -> Dict[str, Any]:
    """Return the Gram matrix on the smaller side of a bipartition cut."""
    M, dS, dC = flatten_matrix(T, dims, mask)
    if dS <= dC:
        d = dS
        G = [[Q0 for _ in range(d)] for _ in range(d)]
        for i in range(d):
            for k in range(dC):
                aik = M[i][k]
                if q_is_zero(aik):
                    continue
                for j in range(d):
                    b = M[j][k]
                    if not q_is_zero(b):
                        G[i][j] = q_add(G[i][j], q_mul(aik, q_conj(b)))
        side = "S"
    else:
        d = dC
        G = [[Q0 for _ in range(d)] for _ in range(d)]
        for k in range(d):
            for i in range(dS):
                a = q_conj(M[i][k])
                if q_is_zero(a):
                    continue
                for l in range(d):
                    b = M[i][l]
                    if not q_is_zero(b):
                        G[k][l] = q_add(G[k][l], q_mul(a, b))
        side = "comp"
    return {"G": G, "dim": d, "dim_S": dS, "dim_comp": dC, "side": side}


def _flat_check(G: List[List[QI]], r: int, trace: Fraction) -> bool:
    """Exact check G^2 = (trace/r) G on the shorter-side Gram matrix."""
    d = len(G)
    lam = trace / r
    # If all entries are rational, scale to an integer matrix for fast exact algebra.
    if all(q_is_real(x) for row in G for x in row):
        den = 1
        for row in G:
            for x in row:
                den = den * x[0].denominator // _gcd(den, x[0].denominator)
        H = [[int(x[0] * den) for x in row] for row in G]
        # G^2 = lam G  <=>  r * den * H^2 = tr * H
        trH = int(trace * den)
        for i in range(d):
            for j in range(d):
                acc = 0
                for k in range(d):
                    acc += H[i][k] * H[k][j]
                if r * den * acc != trH * H[i][j]:
                    return False
        return True
    lam_q = (lam, Fraction(0))
    for i in range(d):
        for j in range(d):
            acc = Q0
            for k in range(d):
                acc = q_add(acc, q_mul(G[i][k], G[k][j]))
            if acc != q_mul(lam_q, G[i][j]):
                return False
    return True


def _gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return abs(a)


def cut_profile(T: Tensor, dims: Sequence[int], mask: int) -> Dict[str, Any]:
    info = gram_short_side(T, dims, mask)
    G = info["G"]
    d = info["dim"]
    trace = t_norm_sq(T)
    Gtrace = Fraction(0)
    for i in range(d):
        Gtrace += G[i][i][0]
    if Gtrace != trace:
        raise ValueError("Gram trace/norm mismatch")
    r = rank_qi(G)
    flat = _flat_check(G, r, trace) if r else False
    return {
        "mask": mask,
        "dim_S": info["dim_S"],
        "dim_comp": info["dim_comp"],
        "rank": r,
        "flat": bool(flat),
        "trace": str(trace),
        "gram_side": info["side"],
        "normalized_nonzero_eigenvalue": ("1/%d" % r) if flat else None,
        "zero_multiplicity_S": info["dim_S"] - r,
        "zero_multiplicity_comp": info["dim_comp"] - r,
    }


def tensor_profile(T: Tensor, dims: Sequence[int]) -> Dict[str, Any]:
    k = len(dims)
    masks = canonical_masks(k)
    cuts = [cut_profile(T, dims, m) for m in masks]
    # singleton-party cuts: for every party i choose the canonical mask of {i}|rest
    full = (1 << k) - 1
    singleton = []
    for i in range(k):
        one = 1 << i
        mask = one if (one & 1) else (full ^ one)
        cut = next(c for c in cuts if c["mask"] == mask)
        singleton.append({
            "party": i,
            "mask": mask,
            "dim": dims[i],
            "rank": cut["rank"],
            "flat": cut["flat"],
            "normalized_nonzero_eigenvalue": cut["normalized_nonzero_eigenvalue"],
        })
    balanced = all(
        s["flat"] and s["rank"] == s["dim"] and
        s["normalized_nonzero_eigenvalue"] == "1/%d" % s["dim"]
        for s in singleton
    )
    return {
        "dims": list(dims),
        "support_size": t_support(T),
        "norm_sq": str(t_norm_sq(T)),
        "cuts": cuts,
        "singleton": singleton,
        "balanced": bool(balanced),
        "all_cuts_flat": all(c["flat"] for c in cuts),
        "max_cut_rank": max(c["rank"] for c in cuts),
        "min_cut_rank": min(c["rank"] for c in cuts),
        "connected": all(c["rank"] > 1 for c in cuts),
        "concise": all(s["rank"] == s["dim"] for s in singleton),
    }


def profiles_matched(PA: Dict[str, Any], PB: Dict[str, Any]) -> bool:
    if list(PA["dims"]) != list(PB["dims"]):
        return False
    if len(PA["cuts"]) != len(PB["cuts"]):
        return False
    for a, b in zip(PA["cuts"], PB["cuts"]):
        for key in ("mask", "dim_S", "dim_comp", "rank", "flat",
                    "zero_multiplicity_S", "zero_multiplicity_comp",
                    "normalized_nonzero_eigenvalue"):
            if a[key] != b[key]:
                return False
    return True


# ---------------------------------------------------------------------------
# Restriction certificates
# ---------------------------------------------------------------------------

def box_restriction_certificate(T: Tensor, dims: Sequence[int],
                                subsets: Sequence[Sequence[int]]) -> Dict[str, Any]:
    """Verify the box-diagonal restriction <r>_k <= T for declared subsets.

    ``subsets[i]`` lists the r old basis indices of leg i in label order.  The
    local map sends old index ``subsets[i][j]`` to ``e_j`` and kills all other
    basis vectors.  A certificate holds when the image is exactly a diagonal
    tensor with nonzero diagonal entries (after which a diagonal scaling on the
    first leg turns it into ``<r>_k``).
    """
    k = len(dims)
    r = len(subsets[0])
    if any(len(s) != r for s in subsets):
        raise ValueError("all subsets must have the same size")
    maps: List[List[List[QI]]] = []
    for leg in range(k):
        M = [[Q0 for _ in range(dims[leg])] for _ in range(r)]
        for j in range(r):
            old = subsets[leg][j]
            M[j][old] = q_add(M[j][old], Q1)
        maps.append(M)
    img = apply_local_maps(T, dims, maps)
    diag_keys = {tuple([j] * k) for j in range(r)}
    if set(img.keys()) != diag_keys:
        return {"ok": False, "reason": "image not diagonal on all r labels",
                "r": r, "subsets": [list(s) for s in subsets]}
    coeffs = [img[tuple([j] * k)] for j in range(r)]
    if any(q_is_zero(c) for c in coeffs):
        return {"ok": False, "reason": "zero diagonal coefficient",
                "r": r, "subsets": [list(s) for s in subsets]}
    # scale label j on leg 0 by coeffs[j]^{-1}
    scaled = [[Q0 for _ in range(dims[0])] for _ in range(r)]
    for j in range(r):
        inv = q_inv(coeffs[j])
        for old in range(dims[0]):
            if not q_is_zero(maps[0][j][old]):
                scaled[j][old] = q_mul(inv, maps[0][j][old])
    maps_unit = [scaled] + maps[1:]
    unit_img = apply_local_maps(T, dims, maps_unit)
    target = unit_tensor(k, r)
    ok = t_equal(unit_img, target)
    return {
        "ok": bool(ok),
        "r": r,
        "subsets": [list(s) for s in subsets],
        "diagonal_coefficients": [q_str(c) for c in coeffs],
        "unit_image_verified": bool(ok),
    }


def local_map_identity_certificate(T: Tensor, dims: Sequence[int],
                                   maps: Sequence[List[List[QI]]],
                                   target: Tensor) -> bool:
    return t_equal(apply_local_maps(T, dims, maps), target)


# ---------------------------------------------------------------------------
# Exact algebra multiplication tensors and their local equivalences
# ---------------------------------------------------------------------------

def algebra_tensor(kind: str) -> Tensor:
    """3-party algebra multiplication tensor A_omega = sum omega(a,b)|a,b,a+b>."""
    if kind not in ("trivial", "pauli"):
        raise ValueError("kind must be 'trivial' or 'pauli'")
    T: Dict[Tuple[int, int, int], int] = {}
    for a in range(4):
        for b in range(4):
            if kind == "pauli":
                a1 = (a >> 1) & 1
                b2 = b & 1
                s = -1 if (a1 * b2) % 2 else 1
            else:
                s = 1
            T[(a, b, a ^ b)] = T.get((a, b, a ^ b), 0) + s
    return t_from_int(T)


def fourier_hadamard_4() -> List[List[QI]]:
    """4x4 character table of Z_2 x Z_2 with +-1 entries."""
    def chi(w: int, a: int) -> int:
        return -1 if bin(w & a).count("1") % 2 else 1
    return [[qi(chi(w, a)) for a in range(4)] for w in range(4)]


def pauli_change_matrix() -> List[List[QI]]:
    """Change-of-basis matrix rows p_a in the matrix-unit basis E_{ij} (index 2i+j).

    p_0 = I, p_1 = X, p_2 = Z, p_3 = XZ = E10 - E01.
    """
    rows = [
        [1, 0, 0, 1],    # I = E00 + E11
        [0, 1, 1, 0],    # X = E01 + E10
        [1, 0, 0, -1],   # Z = E00 - E11
        [0, -1, 1, 0],   # XZ = -E01 + E10
    ]
    return [[qi(v) for v in row] for row in rows]


def leg3_swap_matrix() -> List[List[QI]]:
    """Permutation matrix on a 4-dim leg swapping coordinate order (k,i) <-> (i,k)."""
    S = [[Q0 for _ in range(4)] for _ in range(4)]
    for i in range(2):
        for k in range(2):
            S[2 * i + k][2 * k + i] = Q1
    return S


def qi_matmul(A: List[List[QI]], B: List[List[QI]]) -> List[List[QI]]:
    n, k, m = len(A), len(B), len(B[0])
    out = [[Q0 for _ in range(m)] for _ in range(n)]
    for i in range(n):
        for t in range(k):
            a = A[i][t]
            if q_is_zero(a):
                continue
            for j in range(m):
                b = B[t][j]
                if not q_is_zero(b):
                    out[i][j] = q_add(out[i][j], q_mul(a, b))
    return out


def qi_det_nonzero(A: List[List[QI]]) -> bool:
    return rank_qi(A) == len(A)


# ---------------------------------------------------------------------------
# Fourier unitaries over Q(sqrt(2), i) for D4 and Q8
# ---------------------------------------------------------------------------

def _d4_two_dim_rep(r: int, s: int) -> List[List[QSI]]:
    R = [[QSI0, QSI_NEG1], [QSI1, QSI0]]
    S = [[QSI1, QSI0], [QSI0, QSI_NEG1]]
    M = [[QSI1, QSI0], [QSI0, QSI1]]
    for _ in range(r):
        M = qsi_matmul(M, R)
    if s:
        M = qsi_matmul(M, S)
    return M


def _q8_two_dim_rep(sign: int, u: int) -> List[List[QSI]]:
    I2 = [[QSI_I, QSI0], [QSI0, qsi_neg(QSI_I)]]
    J2 = [[QSI0, QSI1], [QSI_NEG1, QSI0]]
    K2 = qsi_matmul(I2, J2)
    base = {
        0: [[QSI1, QSI0], [QSI0, QSI1]],
        1: I2,
        2: J2,
        3: K2,
    }
    M = base[u]
    if sign == -1:
        M = [[qsi_neg(x) for x in row] for row in M]
    return M


def fourier_unitary_d4() -> List[List[QSI]]:
    elems = [(r, s) for s in (0, 1) for r in range(4)]
    chars = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
    U = [[QSI0 for _ in range(8)] for _ in range(8)]
    for ci, (eps, eta) in enumerate(chars):
        for gi, (r, s) in enumerate(elems):
            U[ci][gi] = qsi_mul(QSI_Q, qsi((eps ** r) * (eta ** s)))
    for gi, (r, s) in enumerate(elems):
        M = _d4_two_dim_rep(r, s)
        for a in range(2):
            for b in range(2):
                U[4 + 2 * a + b][gi] = qsi_mul(qsi(Fraction(1, 2)), M[a][b])
    return U


def fourier_unitary_q8() -> List[List[QSI]]:
    elems = [(sg, u) for sg in (1, -1) for u in range(4)]
    chars = [(1, 1), (1, -1), (-1, 1), (-1, -1)]

    def chi(a: int, b: int, u: int) -> int:
        if u == 0:
            return 1
        if u == 1:
            return a
        if u == 2:
            return b
        return a * b

    U = [[QSI0 for _ in range(8)] for _ in range(8)]
    for ci, (a, b) in enumerate(chars):
        for gi, (sg, u) in enumerate(elems):
            U[ci][gi] = qsi_mul(QSI_Q, qsi(chi(a, b, u)))
    for gi, (sg, u) in enumerate(elems):
        M = _q8_two_dim_rep(sg, u)
        for a in range(2):
            for b in range(2):
                U[4 + 2 * a + b][gi] = qsi_mul(qsi(Fraction(1, 2)), M[a][b])
    return U


def d4_q8_lu_certificate() -> Dict[str, Any]:
    """Exact local-unitary equivalence certificate for the D4 and Q8 group tensors."""
    mulD, invD = group_d4()
    mulQ, invQ = group_q8()
    axD = group_axioms(mulD, invD)
    axQ = group_axioms(mulQ, invQ)
    TD = group_tensor_qsi(mulD, invD)
    TQ = group_tensor_qsi(mulQ, invQ)
    UD = fourier_unitary_d4()
    UQ = fourier_unitary_q8()
    uniD = qsi_is_unitary(UD)
    uniQ = qsi_is_unitary(UQ)
    W = qsi_matmul(qsi_dag(UQ), UD)
    uniW = qsi_is_unitary(W)
    img = qsi_apply_legs(TD, [W, W, W, W])
    entries_ok = (img == TQ)
    return {
        "ok": bool(axD["ok"] and axQ["ok"] and uniD and uniQ and uniW and entries_ok),
        "group_axioms_D4": axD,
        "group_axioms_Q8": axQ,
        "unitary_D4": bool(uniD),
        "unitary_Q8": bool(uniQ),
        "unitary_W": bool(uniW),
        "entry_count": len(TD),
        "maps_D4_to_Q8_on_all_entries": bool(entries_ok),
    }


# ---------------------------------------------------------------------------
# Strassen 7-term decomposition of M_2 (exact integer certificate)
# ---------------------------------------------------------------------------

def strassen7_decomposition() -> List[Tuple[Dict[int, int], Dict[int, int], Dict[int, int]]]:
    """Explicit exact 7-term integer decomposition of M_2 (Strassen 1969).

    M_2 = sum_{i,j,k in {0,1}} |2i+j, 2j+k, 2k+i> with index order
    A=(i,j), B=(j,k), C=(k,i).  The seven products (for 0-based 2x2 matrices)
    are written out explicitly; reconstruction is verified exactly in
    ``sections.algebra_multiplication``.
    """
    # Standard Strassen 7 multiplications for 2x2 matrices:
    # m1 = (a00+a11)(b00+b11)
    # m2 = (a10+a11) b00
    # m3 = a00 (b01-b11)
    # m4 = a11 (b10-b00)
    # m5 = (a00+a01) b11
    # m6 = (a10-a00)(b00+b01)
    # m7 = (a01-a11)(b10+b11)
    # C = [[m1+m4-m5+m7, m3+m5],[m2+m4, m1-m2+m3+m6]]
    # Each product m_l = (sum alpha_{i,j} a_{ij}) (sum beta_{j,k} b_{jk})
    # contributes a tensor product of the A-index vector, B-index vector and
    # the C-index vector of output entries.
    # A-index (i,j) -> 2*i+j ; B-index (j,k) -> 2*j+k ; C-index (k,i) -> 2*k+i.
    # m1 = (a00+a11)(b00+b11) -> outputs C00, C11
    # In tensor form each m_l is a sum over outputs of (A-vector) x (B-vector) x (C-vector).
    def A(i: int, j: int) -> int:
        return 2 * i + j

    def B(j: int, k: int) -> int:
        return 2 * j + k

    def C(k: int, i: int) -> int:
        return 2 * k + i

    # Output matrix entry C_{i,k} has tensor index C(k,i) = 2*k+i.
    # Strassen 0-based identities:
    #   C00 = M1 + M4 - M5 + M7
    #   C01 = M3 + M5
    #   C10 = M2 + M4
    #   C11 = M1 - M2 + M3 + M6
    terms: List[Tuple[Dict[int, int], Dict[int, int], Dict[int, int]]] = []
    # M1 = (A00+A11)(B00+B11): C-vector {C00:+1, C11:+1}
    terms.append(({A(0, 0): 1, A(1, 1): 1}, {B(0, 0): 1, B(1, 1): 1},
                  {C(0, 0): 1, C(1, 1): 1}))
    # M2 = (A10+A11)B00: C-vector {C10:+1, C11:-1}
    terms.append(({A(1, 0): 1, A(1, 1): 1}, {B(0, 0): 1},
                  {C(0, 1): 1, C(1, 1): -1}))
    # M3 = A00(B01-B11): C-vector {C01:+1, C11:+1}
    terms.append(({A(0, 0): 1}, {B(0, 1): 1, B(1, 1): -1},
                  {C(1, 0): 1, C(1, 1): 1}))
    # M4 = A11(B10-B00): C-vector {C00:+1, C10:+1}
    terms.append(({A(1, 1): 1}, {B(1, 0): 1, B(0, 0): -1},
                  {C(0, 0): 1, C(0, 1): 1}))
    # M5 = (A00+A01)B11: C-vector {C00:-1, C01:+1}
    terms.append(({A(0, 0): 1, A(0, 1): 1}, {B(1, 1): 1},
                  {C(0, 0): -1, C(1, 0): 1}))
    # M6 = (A10-A00)(B00+B01): C-vector {C11:+1}
    terms.append(({A(1, 0): 1, A(0, 0): -1}, {B(0, 0): 1, B(0, 1): 1},
                  {C(1, 1): 1}))
    # M7 = (A01-A11)(B10+B11): C-vector {C00:+1}
    terms.append(({A(0, 1): 1, A(1, 1): -1}, {B(1, 0): 1, B(1, 1): 1},
                  {C(0, 0): 1}))
    return terms
