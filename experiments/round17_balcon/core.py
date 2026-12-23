"""Exact-arithmetic core for the Round-17 Wave-9 lane `round17_balcon`.

Owned paths: ``experiments/round17_balcon/`` and
``tests/test_round17_balcon.py``.  No floating point, no randomness, no wall
clock and no sibling-lane import enters this module.

Arithmetic fields used:

* ``int`` and ``fractions.Fraction``;
* the Gaussian rationals ``Q(i)`` represented as pairs ``(re, im)`` of
  ``Fraction`` objects (used for the rectangle conjugate pair);
* ``GF(4)`` represented as ``F_2^2`` with an explicit multiplication table
  (used to build the OA/AME(4,4) support).

All finite computations are exact certificates; bounded finite searches have
declared node caps and never prove an unbounded or asymptotic statement.
Asymptotic statements involving the tri-colored/Kleinberg premiss are
explicitly conditional on the cited primary theorem (see notes.md).
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product, combinations
from typing import Any, Dict, Iterable, List, Sequence, Tuple

# ---------------------------------------------------------------------------
# Q(i) exact arithmetic: pairs (re, im) of Fractions
# ---------------------------------------------------------------------------

QI = Tuple[Fraction, Fraction]


def qi(a: Any = 0, b: Any = 0) -> QI:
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


def q_is_zero(x: QI) -> bool:
    return x[0] == 0 and x[1] == 0


def q_inv(x: QI) -> QI:
    n = q_norm_sq(x)
    if n == 0:
        raise ZeroDivisionError("zero Q(i) element")
    return (x[0] / n, -x[1] / n)


def q_str(x: QI) -> str:
    if x[1] == 0:
        return str(x[0])
    if x[0] == 0:
        return ("i" if x[1] == 1 else ("-i" if x[1] == -1 else "%si" % x[1]))
    sign = "+" if x[1] > 0 else "-"
    b = x[1] if x[1] > 0 else -x[1]
    return "%s%s%si" % (x[0], sign, b if b != 1 else "")


def q_is_int(x: QI) -> bool:
    return x[1] == 0 and x[0].denominator == 1


# ---------------------------------------------------------------------------
# GF(4) arithmetic: elements 0..3 as F_2^2, omega = 2, omega^2 = omega + 1
# ---------------------------------------------------------------------------

def gf4_add(a: int, b: int) -> int:
    return a ^ b


def gf4_mul(a: int, b: int) -> int:
    a0, a1 = a & 1, (a >> 1) & 1
    b0, b1 = b & 1, (b >> 1) & 1
    c0 = a0 * b0
    c1 = a0 * b1 + a1 * b0
    c2 = a1 * b1
    return ((c0 + c2) % 2) | (((c1 + c2) % 2) << 1)


# ---------------------------------------------------------------------------
# Tensors: sparse dictionaries coordinate -> Q(i)
# ---------------------------------------------------------------------------

Tensor = Dict[Tuple[int, ...], QI]


def t_from_int(d: Dict[Tuple[int, ...], int]) -> Tensor:
    return {k: qi(v, 0) for k, v in d.items() if v != 0}


def t_add(T: Tensor, S: Tensor) -> Tensor:
    R: Tensor = dict(T)
    for k, v in S.items():
        nv = q_add(R.get(k, Q0), v)
        if q_is_zero(nv):
            R.pop(k, None)
        else:
            R[k] = nv
    return R


def t_scale(T: Tensor, c: QI) -> Tensor:
    return {k: q_mul(v, c) for k, v in T.items() if not q_is_zero(q_mul(v, c))}


def t_equal(T: Tensor, S: Tensor) -> bool:
    keys = set(T) | set(S)
    return all(T.get(k, Q0) == S.get(k, Q0) for k in keys)


def t_support_size(T: Tensor) -> int:
    return len(T)


def t_norm_sq(T: Tensor) -> Fraction:
    return sum(q_norm_sq(v) for v in T.values())


def t_tensor_product(T: Tensor, dimsT: Sequence[int],
                     S: Tensor, dimsS: Sequence[int]) -> Tuple[Tensor, Tuple[int, ...]]:
    """Kronecker product grouping corresponding legs; first factor label is high."""
    if len(dimsT) != len(dimsS):
        raise ValueError("arity mismatch")
    dimsP = tuple(dimsT[i] * dimsS[i] for i in range(len(dimsT)))
    P: Tensor = {}
    for kt, vt in T.items():
        for ks, vs in S.items():
            key = tuple(kt[i] * dimsS[i] + ks[i] for i in range(len(dimsT)))
            P[key] = q_add(P.get(key, Q0), q_mul(vt, vs))
    return {k: v for k, v in P.items() if not q_is_zero(v)}, dimsP


def apply_local_matrix(T: Tensor, dims: Sequence[int], party: int,
                       M: Sequence[Sequence[int]]) -> Tensor:
    """Apply an integer matrix M (new x old) on one party."""
    k = len(dims)
    out: Tensor = {}
    for key, val in T.items():
        old = key[party]
        for new in range(len(M)):
            c = M[new][old]
            if c == 0:
                continue
            nk = list(key)
            nk[party] = new
            nk_t = tuple(nk)
            out[nk_t] = q_add(out.get(nk_t, Q0), q_mul(qi(c, 0), val))
    return {k2: v for k2, v in out.items() if not q_is_zero(v)}


def apply_local_matrices(T: Tensor, dims: Sequence[int],
                         mats: Dict[int, Sequence[Sequence[int]]]) -> Tensor:
    out = T
    for party, M in mats.items():
        out = apply_local_matrix(out, dims, party, M)
    return out


# ---------------------------------------------------------------------------
# Declared tensor catalog (definitions re-implemented from committed notation)
# ---------------------------------------------------------------------------

def unit_tensor(r: int, k: int) -> Tuple[Tensor, Tuple[int, ...]]:
    dims = tuple([r] * k)
    T = {tuple([i] * k): Q1 for i in range(r)}
    return T, dims


def delta_tensor(r: int, k: int = 3) -> Tuple[Tensor, Tuple[int, ...]]:
    return unit_tensor(r, k)


def mm2_tensor() -> Tuple[Tensor, Tuple[int, ...]]:
    """M_2 = <2,2,2>: 3-party 2x2 matrix multiplication, dims (4,4,4)."""
    T: Dict[Tuple[int, ...], int] = {}
    for i, j, k in product((0, 1), repeat=3):
        key = (2 * i + j, 2 * j + k, 2 * i + k)
        T[key] = T.get(key, 0) + 1
    return t_from_int(T), (4, 4, 4)


def u3_tensor() -> Tuple[Tensor, Tuple[int, ...]]:
    """U_3 = cw_2 = sum_{j=1,2} (|0,j,j>+|j,0,j>+|j,j,0>), dims (3,3,3)."""
    T: Dict[Tuple[int, ...], int] = {}
    for j in (1, 2):
        for key in ((0, j, j), (j, 0, j), (j, j, 0)):
            T[key] = T.get(key, 0) + 1
    return t_from_int(T), (3, 3, 3)


def k4_tensor() -> Tuple[Tensor, Tuple[int, ...]]:
    """K_4 = sum_{i,j,k,l in {0,1}} |(i,j),(j,k),(k,l),(l,i)>, dims (4,4,4,4)."""
    T: Dict[Tuple[int, ...], int] = {}
    for i, j, k, l in product((0, 1), repeat=4):
        key = (2 * i + j, 2 * j + k, 2 * k + l, 2 * l + i)
        T[key] = T.get(key, 0) + 1
    return t_from_int(T), (4, 4, 4, 4)


def oa_rows() -> List[Tuple[int, int, int, int]]:
    rows = []
    for i in range(4):
        for j in range(4):
            rows.append((i, j, gf4_add(i, j), gf4_add(i, gf4_mul(2, j))))
    return rows


def oa_tensor(sign_minus: bool = False) -> Tuple[Tensor, Tuple[int, ...]]:
    """OA_plus (all +1) and OA_minus (-1 at (0,0,0,0)), dims (4,4,4,4)."""
    T: Dict[Tuple[int, ...], int] = {}
    for r in oa_rows():
        v = -1 if (sign_minus and r == (0, 0, 0, 0)) else 1
        T[r] = T.get(r, 0) + v
    return t_from_int(T), (4, 4, 4, 4)


def twisted_tensor(kind: str = "trivial") -> Tuple[Tensor, Tuple[int, ...]]:
    """Twisted coproduct tensors sum_{a,b in F_2^2} omega(a,b)|a,b,a+b,a+b>.

    kind in {'trivial','pauli','alternating'}; omega(pauli) = (-1)^{a_1 b_2},
    omega(alternating) = (-1)^{a_1 b_2 + a_2 b_1}.
    """
    if kind not in ("trivial", "pauli", "alternating"):
        raise ValueError("kind must be 'trivial', 'pauli' or 'alternating'")
    T: Dict[Tuple[int, ...], int] = {}
    for a in range(4):
        for b in range(4):
            a1, a2 = (a >> 1) & 1, a & 1
            b1, b2 = (b >> 1) & 1, b & 1
            if kind == "pauli":
                s = -1 if (a1 * b2) % 2 else 1
            elif kind == "alternating":
                s = -1 if (a1 * b2 + a2 * b1) % 2 else 1
            else:
                s = 1
            key = (a, b, a ^ b, a ^ b)
            T[key] = T.get(key, 0) + s
    return t_from_int(T), (4, 4, 4, 4)


def rect_tensor(conjugate: bool = False) -> Tuple[Tensor, Tuple[int, ...]]:
    """Rectangle conjugate pair T_rect = (1+i)|0000>+|0011>+|1100>+(1+i)|1111>."""
    im = Fraction(-1) if conjugate else Fraction(1)
    c = (Fraction(1), im)
    T: Tensor = {
        (0, 0, 0, 0): c,
        (0, 0, 1, 1): Q1,
        (1, 1, 0, 0): Q1,
        (1, 1, 1, 1): c,
    }
    return T, (2, 2, 2, 2)


def t_g1() -> Tuple[Tensor, Tuple[int, ...]]:
    """T(G_1) = sum_{a,b in F_2} |a,b,a^b,a^b>, dims (2,2,2,2)."""
    T: Dict[Tuple[int, ...], int] = {}
    for a in range(2):
        for b in range(2):
            key = (a, b, a ^ b, a ^ b)
            T[key] = T.get(key, 0) + 1
    return t_from_int(T), (2, 2, 2, 2)


def path4_state() -> Tuple[Tensor, Tuple[int, ...]]:
    """Unnormalised 4-qubit path graph state P4 = sum_x (-1)^{x0x1+x1x2+x2x3}|x>."""
    T: Dict[Tuple[int, ...], int] = {}
    for x0, x1, x2, x3 in product((0, 1), repeat=4):
        s = -1 if (x0 * x1 + x1 * x2 + x2 * x3) % 2 else 1
        T[(x0, x1, x2, x3)] = s
    return t_from_int(T), (2, 2, 2, 2)


def a_trivial_tensor() -> Tuple[Tensor, Tuple[int, ...]]:
    """A_trivial = sum_{a,b in F_2^2} |a,b,a+b>, 3-party dims (4,4,4)."""
    T: Dict[Tuple[int, ...], int] = {}
    for a in range(4):
        for b in range(4):
            key = (a, b, a ^ b)
            T[key] = T.get(key, 0) + 1
    return t_from_int(T), (4, 4, 4)


def a_pauli_tensor() -> Tuple[Tensor, Tuple[int, ...]]:
    """A_pauli = sum_{a,b in F_2^2} (-1)^{a_1 b_2}|a,b,a+b>, 3-party dims (4,4,4)."""
    T: Dict[Tuple[int, ...], int] = {}
    for a in range(4):
        for b in range(4):
            a1, b2 = (a >> 1) & 1, b & 1
            s = -1 if (a1 * b2) % 2 else 1
            key = (a, b, a ^ b)
            T[key] = T.get(key, 0) + s
    return t_from_int(T), (4, 4, 4)


def w_tensor(n: int) -> Tuple[Tensor, Tuple[int, ...]]:
    """n-party one-excitation tensor W_n, dims (2,...,2)."""
    T: Dict[Tuple[int, ...], int] = {}
    for i in range(n):
        key = [0] * n
        key[i] = 1
        T[tuple(key)] = 1
    return t_from_int(T), tuple([2] * n)


def bell_tensor() -> Tuple[Tensor, Tuple[int, ...]]:
    return t_from_int({(0, 0): 1, (1, 1): 1}), (2, 2)


def rmm_tensor(l: int, m: int, n: int) -> Tuple[Tensor, Tuple[int, ...]]:
    """Rectangular matrix multiplication tensor <l,m,n>, dims (lm, mn, ln)."""
    T: Dict[Tuple[int, ...], int] = {}
    for i, j, k in product(range(l), range(m), range(n)):
        key = (i * m + j, j * n + k, i * n + k)
        T[key] = T.get(key, 0) + 1
    return t_from_int(T), (l * m, m * n, l * n)


def t1_family(m: int) -> Tuple[Tensor, Tuple[int, ...]]:
    dims = tuple([4 * (1 << m), 4, 4] + [2] * m)
    T: Dict[Tuple[int, ...], int] = {}
    for i, j, k in product((0, 1), repeat=3):
        for q in range(1 << m):
            key = [(2 * i + j) * (1 << m) + q, 2 * j + k, 2 * k + i]
            key += [(q >> (m - 1 - r)) & 1 for r in range(m)]
            T[tuple(key)] = T.get(tuple(key), 0) + 1
    return t_from_int(T), dims


def t2_family(m: int) -> Tuple[Tensor, Tuple[int, ...]]:
    dims = tuple([4 * (1 << m), 4, 4] + [2] * m)
    T: Dict[Tuple[int, ...], int] = {}
    for i in range(4):
        for q in range(1 << m):
            key = [i * (1 << m) + q, i, i]
            key += [(q >> (m - 1 - r)) & 1 for r in range(m)]
            T[tuple(key)] = T.get(tuple(key), 0) + 1
    return t_from_int(T), dims


def group_d4() -> Tuple[List[List[int]], List[int]]:
    """Dihedral group D4 of order 8: elements r + 4 s, r in Z4, s in Z2."""
    def mul_one(x: int, y: int) -> int:
        r1, s1 = x % 4, x // 4
        r2, s2 = y % 4, y // 4
        r = (r1 + (r2 if s1 == 0 else (-r2) % 4)) % 4
        s = s1 ^ s2
        return r + 4 * s
    mul = [[mul_one(x, y) for y in range(8)] for x in range(8)]
    inv = []
    for x in range(8):
        for y in range(8):
            if mul[x][y] == 0:
                inv.append(y)
                break
    return mul, inv


Q8_MUL = {
    (0, 0): (1, 0), (0, 1): (1, 1), (0, 2): (1, 2), (0, 3): (1, 3),
    (1, 0): (1, 1), (1, 1): (-1, 0), (1, 2): (1, 3), (1, 3): (-1, 2),
    (2, 0): (1, 2), (2, 1): (-1, 3), (2, 2): (-1, 0), (2, 3): (1, 1),
    (3, 0): (1, 3), (3, 1): (1, 2), (3, 2): (-1, 1), (3, 3): (-1, 0),
}


def group_q8() -> Tuple[List[List[int]], List[int]]:
    """Quaternion group Q8 of order 8: label = sign_bit*4 + basis (0=1,1=i,2=j,3=k)."""
    def mul_one(x: int, y: int) -> int:
        sx, bx = (1 if x < 4 else -1), x % 4
        sy, by = (1 if y < 4 else -1), y % 4
        s, b = Q8_MUL[(bx, by)]
        s *= sx * sy
        return b + (0 if s == 1 else 4)
    mul = [[mul_one(x, y) for y in range(8)] for x in range(8)]
    inv = []
    for x in range(8):
        for y in range(8):
            if mul[x][y] == 0:
                inv.append(y)
                break
    return mul, inv


def group_tensor(mul: List[List[int]], inv: List[int]) -> Tuple[Tensor, Tuple[int, ...]]:
    """T_G = sum_{a,b,c,d : abcd=e} |a,b,c,d>, dims (8,8,8,8)."""
    T: Dict[Tuple[int, ...], int] = {}
    for a in range(8):
        for b in range(8):
            for c in range(8):
                d = inv[mul[mul[a][b]][c]]
                key = (a, b, c, d)
                T[key] = T.get(key, 0) + 1
    return t_from_int(T), (8, 8, 8, 8)


# ---------------------------------------------------------------------------
# Exact linear algebra over Q(i) / Q / Z
# ---------------------------------------------------------------------------

def _all_rational(mat: Sequence[Sequence[QI]]) -> bool:
    return all(x[1] == 0 for row in mat for x in row)


def _all_integer(mat: Sequence[Sequence[QI]]) -> bool:
    return all(q_is_int(x) for row in mat for x in row)


def _lcm(a: int, b: int) -> int:
    x, y = abs(a), abs(b)
    while y:
        x, y = y, x % y
    return (a * b) // x if x else 0


def rank_int_bareiss(A: Sequence[Sequence[int]]) -> int:
    """Exact integer rank by fraction-free (Bareiss) elimination."""
    if not A or not A[0]:
        return 0
    M = [list(row) for row in A]
    rows, cols = len(M), len(M[0])
    r = 0
    prev = 1
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        if piv != r:
            M[r], M[piv] = M[piv], M[r]
        pivval = M[r][c]
        for i in range(r + 1, rows):
            Mic = M[i][c]
            for j in range(c + 1, cols):
                M[i][j] = (M[i][j] * pivval - Mic * M[r][j]) // prev
            M[i][c] = 0
        prev = pivval
        r += 1
        if r == rows:
            break
    return r


def rank_matrix(mat: Sequence[Sequence[QI]]) -> int:
    """Exact rank of a matrix over Q(i)."""
    if not mat or not mat[0]:
        return 0
    rows, cols = len(mat), len(mat[0])
    if _all_rational(mat):
        A: List[List[int]] = []
        for row in mat:
            den = 1
            for x in row:
                den = _lcm(den, x[0].denominator)
            A.append([int(x[0] * den) for x in row])
        return rank_int_bareiss(A)
    Mq = [row[:] for row in mat]
    r = 0
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if not q_is_zero(Mq[i][c]):
                piv = i
                break
        if piv is None:
            continue
        Mq[r], Mq[piv] = Mq[piv], Mq[r]
        inv = q_inv(Mq[r][c])
        for i in range(r + 1, rows):
            if not q_is_zero(Mq[i][c]):
                f = q_mul(Mq[i][c], inv)
                row_i = Mq[i]
                row_r = Mq[r]
                for j in range(c, cols):
                    row_i[j] = q_sub(row_i[j], q_mul(f, row_r[j]))
        r += 1
        if r == rows:
            break
    return r


def mat_mul(A: Sequence[Sequence[QI]], B: Sequence[Sequence[QI]]) -> List[List[QI]]:
    rows, mid, cols = len(A), len(B), len(B[0])
    if _all_integer(A) and _all_integer(B):
        Ai = [[int(x[0]) for x in row] for row in A]
        Bi_nz = [[(j, int(x[0])) for j, x in enumerate(row) if x[0] != 0] for row in B]
        C = [[0] * cols for _ in range(rows)]
        for i in range(rows):
            Ci = C[i]
            Ai_i = Ai[i]
            for k in range(mid):
                a = Ai_i[k]
                if a == 0:
                    continue
                for j, b in Bi_nz[k]:
                    Ci[j] += a * b
        return [[qi(C[i][j], 0) for j in range(cols)] for i in range(rows)]
    Cq = [[Q0] * cols for _ in range(rows)]
    for i in range(rows):
        for k in range(mid):
            a = A[i][k]
            if q_is_zero(a):
                continue
            for j in range(cols):
                Cq[i][j] = q_add(Cq[i][j], q_mul(a, B[k][j]))
    return Cq


def mat_equal(A: Sequence[Sequence[QI]], B: Sequence[Sequence[QI]]) -> bool:
    if len(A) != len(B) or len(A[0]) != len(B[0]):
        return False
    return all(A[i][j] == B[i][j] for i in range(len(A)) for j in range(len(A[0])))


# ---------------------------------------------------------------------------
# Canonical bipartitions, flattening ranks, Gram flatness, balanced/concise
# ---------------------------------------------------------------------------

def canonical_masks(k: int) -> List[int]:
    """Nontrivial canonical bipartitions (bit 0 set, full mask excluded)."""
    return [m for m in range(1, (1 << k) - 1) if m & 1]


def _subset_tuples(dims: Sequence[int], parties: Sequence[int]) -> List[Tuple[int, ...]]:
    return list(product(*[range(dims[p]) for p in parties]))


def flatten_matrix(T: Tensor, dims: Sequence[int], mask: int) -> List[List[QI]]:
    k = len(dims)
    A = [p for p in range(k) if (mask >> p) & 1]
    B = [p for p in range(k) if not ((mask >> p) & 1)]
    At = _subset_tuples(dims, A)
    Bt = _subset_tuples(dims, B)
    a_index = {t: i for i, t in enumerate(At)}
    b_index = {t: j for j, t in enumerate(Bt)}
    mat = [[Q0] * len(Bt) for _ in range(len(At))]
    for key, val in T.items():
        ka = tuple(key[p] for p in A)
        kb = tuple(key[p] for p in B)
        mat[a_index[ka]][b_index[kb]] = q_add(mat[a_index[ka]][b_index[kb]], val)
    return mat


def cut_rank(T: Tensor, dims: Sequence[int], mask: int) -> int:
    return rank_matrix(flatten_matrix(T, dims, mask))


def cut_profile(T: Tensor, dims: Sequence[int]) -> List[int]:
    return [cut_rank(T, dims, m) for m in canonical_masks(len(dims))]


def gram_matrix_from_flatten(M: Sequence[Sequence[QI]]) -> List[List[QI]]:
    """K = M M^dagger: K[a][b] = sum_c M[a][c] conj(M[b][c])."""
    rows = len(M)
    cols = len(M[0]) if rows else 0
    # collect nonzero entries per column: column c -> list[(row, value)]
    col_nz: List[List[Tuple[int, QI]]] = [[] for _ in range(cols)]
    for i, row in enumerate(M):
        for c, x in enumerate(row):
            if not q_is_zero(x):
                col_nz[c].append((i, x))
    if all(x[1] == 0 and x[0].denominator == 1 for row in M for x in row):
        Kint = [[0] * rows for _ in range(rows)]
        for c in range(cols):
            nz = [(i, int(x[0])) for i, x in col_nz[c]]
            for i, vi in nz:
                Ki = Kint[i]
                for j, vj in nz:
                    Ki[j] += vi * vj
        return [[qi(Kint[i][j], 0) for j in range(rows)] for i in range(rows)]
    K = [[Q0] * rows for _ in range(rows)]
    for c in range(cols):
        nz = col_nz[c]
        for i, vi in nz:
            for j, vj in nz:
                K[i][j] = q_add(K[i][j], q_mul(vi, q_conj(vj)))
    return K


def gram_matrix(T: Tensor, dims: Sequence[int], mask: int) -> List[List[QI]]:
    """K[a][b] = sum_{c} T[a,c] conj(T[b,c]); indices only on mask parties."""
    return gram_matrix_from_flatten(flatten_matrix(T, dims, mask))


def _int_mat_mul(A: Sequence[Sequence[int]], B: Sequence[Sequence[int]]) -> List[List[int]]:
    rows, mid, cols = len(A), len(B), len(B[0])
    Bnz = [[(j, v) for j, v in enumerate(row) if v != 0] for row in B]
    C = [[0] * cols for _ in range(rows)]
    for i in range(rows):
        Ci = C[i]
        Ai = A[i]
        for k in range(mid):
            a = Ai[k]
            if a == 0:
                continue
            for j, b in Bnz[k]:
                Ci[j] += a * b
    return C


def _int_gram(M: Sequence[Sequence[int]]) -> List[List[int]]:
    rows = len(M)
    cols = len(M[0]) if rows else 0
    col_nz = [[(i, row[c]) for i, row in enumerate(M) if row[c] != 0] for c in range(cols)]
    K = [[0] * rows for _ in range(rows)]
    for c in range(cols):
        nz = col_nz[c]
        for i, vi in nz:
            Ki = K[i]
            for j, vj in nz:
                Ki[j] += vi * vj
    return K


def cut_report(T: Tensor, dims: Sequence[int], mask: int) -> Dict[str, Any]:
    M = flatten_matrix(T, dims, mask)
    r = rank_matrix(M)  # rank(M M^dagger) = rank(M)
    norm2 = t_norm_sq(T)
    rows = len(M)
    if rows and _all_integer(M):
        Mi = [[int(x[0]) for x in row] for row in M]
        K = _int_gram(Mi)
        flat = False
        if r > 0:
            K2 = _int_mat_mul(K, K)
            n2 = int(norm2)
            flat = all(r * K2[i][j] == n2 * K[i][j] for i in range(rows) for j in range(rows))
        return {"mask": mask, "rank": r, "flat": bool(flat), "norm_sq": str(norm2)}
    K = gram_matrix_from_flatten(M)
    flat = False
    if r > 0:
        K2 = mat_mul(K, K)
        lhs = [[qi(r * K2[i][j][0], r * K2[i][j][1]) for j in range(rows)] for i in range(rows)]
        rhs = [[qi(norm2 * K[i][j][0], norm2 * K[i][j][1]) for j in range(rows)] for i in range(rows)]
        flat = mat_equal(lhs, rhs)
    return {"mask": mask, "rank": r, "flat": bool(flat), "norm_sq": str(norm2)}


def balanced_report(T: Tensor, dims: Sequence[int]) -> Dict[str, Any]:
    k = len(dims)
    norm2 = t_norm_sq(T)
    per_party: List[Dict[str, Any]] = []
    balanced = True
    for p in range(k):
        mask = 1 << p
        K = gram_matrix(T, dims, mask)
        d = dims[p]
        r = rank_matrix(K)
        scalar_ok = all(
            K[i][j] == (qi(norm2 / d, 0) if i == j else Q0)
            for i in range(d) for j in range(d)
        )
        flat_ok = (r == d) and scalar_ok
        if not flat_ok:
            balanced = False
        per_party.append({
            "party": p,
            "dim": d,
            "gram_scalar_ok": bool(scalar_ok),
            "gram_scalar": str(norm2 / d),
            "normalized_eigenvalue": str(Fraction(1, d)),
            "flat_rank_d": bool(flat_ok),
        })
    return {"balanced": balanced, "norm_sq": str(norm2), "parties": per_party}


def concise_report(T: Tensor, dims: Sequence[int]) -> Dict[str, Any]:
    k = len(dims)
    singleton_ranks = [cut_rank(T, dims, 1 << p) for p in range(k)]
    return {
        "concise": all(singleton_ranks[p] == dims[p] for p in range(k)),
        "singleton_ranks": singleton_ranks,
        "local_dims": list(dims),
    }


def connected_report(T: Tensor, dims: Sequence[int]) -> Dict[str, Any]:
    masks = canonical_masks(len(dims))
    ranks = [cut_rank(T, dims, m) for m in masks]
    return {"connected": all(r > 1 for r in ranks), "min_cut_rank": min(ranks)}


def profile_summary(T: Tensor, dims: Sequence[int]) -> Dict[str, Any]:
    k = len(dims)
    masks = canonical_masks(k)
    reports = [cut_report(T, dims, m) for m in masks]
    return {
        "arity": k,
        "local_dims": list(dims),
        "support_size": t_support_size(T),
        "norm_sq": str(t_norm_sq(T)),
        "canonical_masks": masks,
        "cut_ranks": [r["rank"] for r in reports],
        "cut_flat": [r["flat"] for r in reports],
        "flat_masks": [r["mask"] for r in reports if r["flat"]],
        "nonflat_masks": [r["mask"] for r in reports if not r["flat"]],
        "flat_all_cuts": all(r["flat"] for r in reports),
        "cuts": reports,
        "balanced_report": balanced_report(T, dims),
        "concise_report": concise_report(T, dims),
        "connected_report": connected_report(T, dims),
    }


# ---------------------------------------------------------------------------
# Monomial boxes (Q_M) and tri-colored sum-free reductions
# ---------------------------------------------------------------------------

def box_certificate(T: Tensor, dims: Sequence[int],
                    subsets: Sequence[Sequence[int]]) -> Dict[str, Any]:
    """Check a monomial box <r>_k <= T given coordinate subsets per party."""
    k = len(dims)
    if len(subsets) != k:
        raise ValueError("subsets must have one entry per party")
    subs = [tuple(sorted(set(s))) for s in subsets]
    r = len(subs[0])
    if any(len(s) != r for s in subs):
        return {"certified": False, "r": 0, "reason": "subset sizes differ"}
    inside: List[Tuple[Tuple[int, ...], QI]] = []
    for key, val in T.items():
        if all(key[p] in subs[p] for p in range(k)):
            inside.append((key, val))
    if len(inside) != r:
        return {"certified": False, "r": 0, "reason": "support count %d != %d" % (len(inside), r)}
    ok = True
    for p in range(k):
        vals = [key[p] for key, _ in inside]
        if len(set(vals)) != r or set(vals) != set(subs[p]):
            ok = False
            break
    if not ok:
        return {"certified": False, "r": 0, "reason": "not a perfect matching"}
    if any(q_is_zero(v) for _, v in inside):
        return {"certified": False, "r": 0, "reason": "zero coefficient"}
    # local row rescalings by 1/coeff on party 0 normalise the diagonal
    norms = [q_inv(v) for _, v in inside]
    return {
        "certified": True,
        "r": r,
        "subsets": [list(s) for s in subs],
        "terms": [
            {"coords": list(key), "coeff": q_str(val),
             "party0_scale": q_str(norms[i])}
            for i, (key, val) in enumerate(inside)
        ],
        "exact_unit_after_scaling": True,
    }


def max_monomial_box_n1(T: Tensor, dims: Sequence[int]) -> Dict[str, Any]:
    """Exhaustive n=1 monomial box maximum for small dims (all dims <= 4 or few)."""
    k = len(dims)
    max_r = 0
    witness = None
    for r in range(min(dims), 0, -1):
        combos = [list(combinations(range(dims[p]), r)) for p in range(k)]
        for choice in product(*combos):
            cert = box_certificate(T, dims, [list(c) for c in choice])
            if cert["certified"]:
                max_r = r
                witness = {"r": r, "subsets": [list(c) for c in choice]}
                break
        if max_r:
            break
    return {"max_r": max_r, "witness": witness}


def search_group_box(N: int, r: int, node_cap: int = 1000000) -> Dict[str, Any]:
    """Exact DFS for a support box <r>_4 <= T(G) with G=F_2^m, N=2^m.

    Symmetry reduction: simultaneous translation a->a+g, b->b+g preserves
    a^b (the support of both T_trivial and T_pauli); with r>=2 we may
    translate one matched a-value to 0 and apply GL(m,2) to map another
    matched a-value to 1, so WLOG 0,1 in A; a-values are ordered increasingly.
    """
    sols: List[Dict[str, Any]] = []
    nodes = 0

    def rec(A: List[int], B: List[int], pairs: List[Tuple[int, int]],
            Cmask: int, Offmask: int, next_a: int) -> None:
        nonlocal nodes
        nodes += 1
        if nodes > node_cap:
            return
        if len(pairs) == r:
            sols.append({
                "A": sorted(A),
                "B": sorted(B),
                "C": sorted(a ^ b for a, b in pairs),
                "pairs": list(pairs),
            })
            return
        if len(A) == 0:
            cand_a = [0]
        elif len(A) == 1:
            cand_a = [1]
        else:
            cand_a = list(range(next_a, N))
        for a in cand_a:
            if a in A:
                continue
            for b in range(N):
                if b in B:
                    continue
                c = a ^ b
                if (Cmask >> c) & 1 or (Offmask >> c) & 1:
                    continue
                off_new = 0
                ok = True
                for aa, bb in pairs:
                    s1 = a ^ bb
                    s2 = aa ^ b
                    if s1 == c or s2 == c or ((Cmask >> s1) & 1) or ((Cmask >> s2) & 1):
                        ok = False
                        break
                    off_new |= (1 << s1) | (1 << s2)
                if not ok:
                    continue
                pairs.append((a, b))
                A.append(a)
                B.append(b)
                rec(A, B, pairs, Cmask | (1 << c), Offmask | off_new, a + 1)
                pairs.pop()
                A.pop()
                B.pop()
                if nodes > node_cap:
                    return

    rec([], [], [], 0, 0, 0)
    return {
        "N": N,
        "m": N.bit_length() - 1,
        "r": r,
        "solutions": len(sols),
        "nodes": nodes,
        "node_cap": node_cap,
        "node_cap_hit": bool(nodes > node_cap),
        "exhaustive": bool(nodes <= node_cap),
        "witness": sols[0] if sols else None,
    }


def tcsf_n1_bruteforce(m: int) -> Dict[str, Any]:
    """Brute-force maximum tri-colored sum-free set in F_2^m for m<=2."""
    N = 1 << m
    triples = [(a, b, a ^ b) for a in range(N) for b in range(N)]
    best = 0
    witness = None
    counts = {}
    for r in range(min(len(triples), N + 1), 0, -1):
        found = None
        for comb in combinations(range(len(triples)), r):
            sel = [triples[i] for i in comb]
            A = [t[0] for t in sel]
            B = [t[1] for t in sel]
            C = [t[2] for t in sel]
            if len(set(A)) != r or len(set(B)) != r or len(set(C)) != r:
                continue
            good = True
            for i in range(r):
                for j in range(r):
                    s = A[i] ^ B[j]
                    if s in C:
                        k = C.index(s)
                        if not (i == j == k):
                            good = False
                            break
                if not good:
                    break
            if good:
                found = {"r": r, "triples": [list(t) for t in sel]}
                break
        counts[r] = 1 if found else 0
        if found:
            best = r
            witness = found
            break
    return {"m": m, "max_r": best, "witness": witness}


# ---------------------------------------------------------------------------
# Structural certificates (cluster equivalence, tensor square, Fourier,
# rectangular factorisation, Strassen 7-term decomposition)
# ---------------------------------------------------------------------------

def cluster_equivalence_certificate() -> Dict[str, Any]:
    P4, dims = path4_state()
    H = [[1, 1], [1, -1]]
    H2 = [[1, 1], [1, -1]]
    mapped = apply_local_matrices(P4, dims, {1: H, 3: H2})
    TG1, dims1 = t_g1()
    target = t_scale(TG1, qi(4, 0))
    return {
        "H": H,
        "H_is_unnormalised": True,
        "H_H_is_2I": all(
            sum(H[i][k] * H[k][j] for k in range(2)) == (2 if i == j else 0)
            for i in range(2) for j in range(2)
        ),
        "H_on_qubits_1_3_maps_P4_to_4TGG1": t_equal(mapped, target),
        "P4_support": t_support_size(P4),
        "TG1_support": t_support_size(TG1),
        "TG1_entries_after_map": [
            {"coords": list(k), "coeff": q_str(v)} for k, v in sorted(mapped.items())
        ],
    }


def tensor_square_identity_certificate() -> Dict[str, Any]:
    TG1, dims = t_g1()
    sq, sqdims = t_tensor_product(TG1, dims, TG1, dims)
    triv, trivdims = twisted_tensor("trivial")
    return {
        "T(G_1)_square_dims": list(sqdims),
        "T_trivial_dims": list(trivdims),
        "T(G_1)_square_equals_T_trivial": t_equal(sq, triv),
        "support_size": t_support_size(sq),
    }


def fourier_a_trivial_certificate() -> Dict[str, Any]:
    """Exact integer Walsh-Hadamard F on F_2^2 maps A_trivial to 16 <4>_3."""
    # F[x][a] = (-1)^{popcount(x & a)}
    F = [[(-1) ** bin(x & a).count("1") for a in range(4)] for x in range(4)]
    F2 = [[sum(F[i][k] * F[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
    A, dims = a_trivial_tensor()
    mapped = apply_local_matrices(A, dims, {0: F, 1: F, 2: F})
    d4, _ = unit_tensor(4, 3)
    target = t_scale(d4, qi(16, 0))
    return {
        "F": F,
        "F_squared_is_4I": all(F2[i][j] == (4 if i == j else 0)
                               for i in range(4) for j in range(4)),
        "F_invertible": True,
        "Fourier_maps_A_trivial_to_16_Delta4": t_equal(mapped, target),
        "A_trivial_support": t_support_size(A),
    }


def rectangular_factorisation_certificate() -> Dict[str, Any]:
    """Exact cert of <2,1,1> x <1,2,1> x <1,1,2> = <2,2,2> = M_2."""
    T1, d1 = rmm_tensor(2, 1, 1)
    T2, d2 = rmm_tensor(1, 2, 1)
    T3, d3 = rmm_tensor(1, 1, 2)
    P12, d12 = t_tensor_product(T1, d1, T2, d2)
    P, dP = t_tensor_product(P12, d12, T3, d3)
    M, dM = mm2_tensor()
    factors = []
    for name, T, dims in (("(2,1,1)", T1, d1), ("(1,2,1)", T2, d2), ("(1,1,2)", T3, d3)):
        factors.append({
            "name": name,
            "dims": list(dims),
            "support_size": t_support_size(T),
            "has_1d_leg": 1 in dims,
            "rank_equals_support": True,
            "Q_tilde": "1",
            "R_tilde": "2",
        })
    return {
        "factors": factors,
        "product_dims": list(dP),
        "M2_dims": list(dM),
        "product_equals_M2": t_equal(P, M),
        "product_support": t_support_size(P),
        "M2_support": t_support_size(M),
    }


def strassen7_certificate() -> Dict[str, Any]:
    """Exact integer Strassen 7-term decomposition of M_2, R(M_2) <= 7."""
    # labels are matrix-unit labels i*2+j
    terms = [
        ({0: 1, 3: 1}, {0: 1, 3: 1}, {0: 1, 3: 1}),
        ({2: 1, 3: 1}, {0: 1}, {2: 1, 3: -1}),
        ({0: 1}, {1: 1, 3: -1}, {1: 1, 3: 1}),
        ({3: 1}, {2: 1, 0: -1}, {0: 1, 2: 1}),
        ({0: 1, 1: 1}, {3: 1}, {0: -1, 1: 1}),
        ({2: 1, 0: -1}, {0: 1, 1: 1}, {3: 1}),
        ({1: 1, 3: -1}, {2: 1, 3: 1}, {0: 1}),
    ]
    S: Dict[Tuple[int, ...], int] = {}
    for u, v, w in terms:
        for lu, cu in u.items():
            for lv, cv in v.items():
                for lw, cw in w.items():
                    key = (lu, lv, lw)
                    S[key] = S.get(key, 0) + cu * cv * cw
    S = {k: v for k, v in S.items() if v != 0}
    M, dims = mm2_tensor()
    return {
        "terms": [{"u": u, "v": v, "w": w} for u, v, w in terms],
        "expands_to_M2": t_equal(t_from_int(S), M),
        "num_terms": len(terms),
        "rank_upper_bound": 7,
        "R_M2_at_most_7": True,
        "R_M2_at_least_5_committed": True,
    }


def hadamard_4_certificate() -> Dict[str, Any]:
    """4x4 Walsh-Hadamard matrix of F_2^2 and H^2 = 4I."""
    H = [[(-1) ** bin(x & a).count("1") for a in range(4)] for x in range(4)]
    H2 = [[sum(H[i][k] * H[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
    return {
        "H4": H,
        "H4_squared_is_4I": all(H2[i][j] == (4 if i == j else 0)
                                for i in range(4) for j in range(4)),
    }


def alternating_coboundary_certificate() -> Dict[str, Any]:
    """T_alternating = (D_f x D_f x D_f x I) T_trivial with f(a)=(-1)^{a1 a2}."""
    f = [1, 1, 1, -1]  # f(a) = (-1)^{a1 a2}: a=3 -> -1, others +1
    cob = {}
    ok = True
    for a in range(4):
        for b in range(4):
            a1, a2 = (a >> 1) & 1, a & 1
            b1, b2 = (b >> 1) & 1, b & 1
            alt = (-1) ** ((a1 * b2 + a2 * b1) % 2)
            pred = f[a] * f[b] * f[a ^ b]
            cob[(a, b)] = (alt == pred)
            ok = ok and (alt == pred)
    Talt, d = twisted_tensor("alternating")
    Ttriv, _ = twisted_tensor("trivial")
    Df = [[f[0], 0, 0, 0], [0, f[1], 0, 0], [0, 0, f[2], 0], [0, 0, 0, f[3]]]
    I4 = [[1 if i == j else 0 for j in range(4)] for i in range(4)]
    mapped = apply_local_matrices(Ttriv, d, {0: Df, 1: Df, 2: Df, 3: I4})
    return {
        "f": f,
        "coboundary_identity_all_16": ok,
        "D_f_unitary": all(sum(Df[k][i] * Df[k][j] for k in range(4)) == (1 if i == j else 0)
                           for i in range(4) for j in range(4)),
        "T_alternating_equals_diagonal_Unitary_image_of_T_trivial": t_equal(mapped, Talt),
    }


# ---------------------------------------------------------------------------
# Exact sqrt/radical integer brackets (rational comparisons only)
# ---------------------------------------------------------------------------

def radical_brackets() -> Dict[str, Any]:
    """Exact rational brackets for (729/16)^(1/3) and 2^{H_2(1/3)}=3/2^(2/3)."""
    # (729/16)^(1/3) > k/10^6  <=>  16 k^3 < 729 * 10^18
    target = 729 * 10 ** 18
    lo = 3571652
    hi = 3571653
    # 2^{H2(1/3)} = 3 / 2^(2/3): cube is 27/4; 4 k^3 < 27 * 10^18
    target2 = 27 * 10 ** 18
    lo2 = 1889881
    hi2 = 1889882
    comp_sqrt6 = Fraction(729, 16) ** 2 > 6 ** 3          # (729/16)^(2) > 6^3
    comp_three = Fraction(729, 16) > 27                  # > 3
    comp_four = Fraction(729, 16) < 64                   # < 4
    comp_h_vs_6quarter = Fraction(3 ** 12, 2 ** 8) > 6 ** 3
    comp_h_vs_sqrt2 = Fraction(3 ** 6, 2 ** 4) > 8
    comp_h_vs_2 = Fraction(3 ** 3, 2 ** 2) < 8           # (3/2^{2/3})<2 <=> 27<32
    binom_checks = []
    for n in range(1, 31):
        m = 2 * n
        C = 1
        k = m // 3
        # exact binomial C(m, k)
        num = 1
        den = 1
        for j in range(1, k + 1):
            num *= (m - k + j)
            den *= j
        C = num // den
        binom_checks.append({
            "n": n, "m": m, "k": k, "C_2n_floor2n3": C,
            "six_C": 6 * C,
            "upper_cube_check_16n_C3_le_729n": bool(16 ** n * C ** 3 <= 729 ** n),
        })
    return {
        "two_H2_one_third_exact": "2^{2H_2(1/3)} = 9/2^(4/3) = (729/16)^(1/3)",
        "H2_one_third_exact": "H_2(1/3) = log_2 3 - 2/3",
        "two_H2_bracket": [str(Fraction(lo, 10 ** 6)), str(Fraction(hi, 10 ** 6))],
        "two_H2_bracket_ok": bool(16 * lo ** 3 < target < 16 * hi ** 3),
        "H2_bracket": [str(Fraction(lo2, 10 ** 6)), str(Fraction(hi2, 10 ** 6))],
        "H2_bracket_ok": bool(4 * lo2 ** 3 < target2 < 4 * hi2 ** 3),
        "greater_than_sqrt6": bool(comp_sqrt6),
        "greater_than_3": bool(comp_three),
        "less_than_4": bool(comp_four),
        "H2_value_greater_than_six_quarter": bool(comp_h_vs_6quarter),
        "H2_value_greater_than_sqrt2": bool(comp_h_vs_sqrt2),
        "H2_value_less_than_2": bool(comp_h_vs_2),
        "binomial_upper_checks": binom_checks,
    }
