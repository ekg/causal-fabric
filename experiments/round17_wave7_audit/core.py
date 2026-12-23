"""Independent exact-arithmetic core for the Round-17 Wave-7 audit lane.

Owned paths: ``experiments/round17_wave7_audit/`` and
``tests/test_round17_wave7_audit.py``.  No floating point, no randomness, no
wall clock, no third-party numerical library and no sibling-lane import enters
this module.  Sibling lanes are read elsewhere only as committed JSON/TSV/
manifest/notes text data.

All arithmetic is exact: Python integers, ``fractions.Fraction``, the
Gaussian rationals ``Q(i)`` and the cyclotomic field ``Q(sqrt(2), i)``.
Bounded finite computations certify finite identities, ranks and orderings
only.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product
from math import gcd
from typing import Dict, List, Sequence, Tuple

F = Fraction
Tensor = Dict[Tuple[int, ...], int]


# ---------------------------------------------------------------------------
# exact rational linear algebra
# ---------------------------------------------------------------------------


def rank_frac(rows: Sequence[Sequence[object]]) -> int:
    if not rows or not rows[0]:
        return 0
    A = [[F(x) for x in row] for row in rows]
    m, n = len(A), len(A[0])
    r = 0
    for c in range(n):
        if r >= m:
            break
        piv = None
        for i in range(r, m):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]
        for i in range(m):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [x - f * y for x, y in zip(A[i], A[r])]
        r += 1
    return r


def nullspace_frac(rows: Sequence[Sequence[object]]) -> Tuple[int, List[List[Fraction]], int]:
    if not rows:
        return 0, [], 0
    A = [[F(x) for x in row] for row in rows]
    m, n = len(A), len(A[0])
    pivots: List[int] = []
    r = 0
    for c in range(n):
        if r >= m:
            break
        piv = None
        for i in range(r, m):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]
        for i in range(m):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [x - f * y for x, y in zip(A[i], A[r])]
        pivots.append(c)
        r += 1
    free = [c for c in range(n) if c not in pivots]
    basis = []
    for fc in free:
        v = [F(0)] * n
        v[fc] = F(1)
        for ri, pc in enumerate(pivots):
            v[pc] = -A[ri][fc]
        basis.append(v)
    return len(free), basis, r


def det_int(M: Sequence[Sequence[int]]) -> int:
    n = len(M)
    if n == 0:
        return 1
    A = [[int(x) for x in row] for row in M]
    sign = 1
    prev = 1
    for k in range(n - 1):
        if A[k][k] == 0:
            sw = None
            for i in range(k + 1, n):
                if A[i][k] != 0:
                    sw = i
                    break
            if sw is None:
                return 0
            A[k], A[sw] = A[sw], A[k]
            sign = -sign
        pv = A[k][k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = A[i][j] * pv - A[i][k] * A[k][j]
                if k > 0:
                    A[i][j] //= prev
        prev = pv
    return sign * A[n - 1][n - 1]


def charpoly_frac(M: Sequence[Sequence[object]]) -> List[Fraction]:
    n = len(M)
    A = [[F(x) for x in row] for row in M]
    coeffs = [F(0)] * (n + 1)
    coeffs[n] = F(1)
    Bprev = [[F(0)] * n for _ in range(n)]
    for k in range(1, n + 1):
        AB = [[F(0)] * n for _ in range(n)]
        for i in range(n):
            for t in range(n):
                if A[i][t]:
                    for j in range(n):
                        if Bprev[t][j]:
                            AB[i][j] += A[i][t] * Bprev[t][j]
        ck1 = coeffs[n - k + 1]
        Bk = [[AB[i][j] + (ck1 if i == j else F(0)) for j in range(n)] for i in range(n)]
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


def rational_roots(coeffs: Sequence[Fraction]) -> List[Fraction]:
    L = 1
    for c in coeffs:
        L = L * c.denominator // gcd(L, c.denominator)
    ints = [int(c * L) for c in coeffs]
    zero_roots = 0
    while ints and ints[0] == 0:
        zero_roots += 1
        ints = ints[1:]
    if not ints:
        return [F(0)] * zero_roots

    def pval(p: List[int], x: Fraction) -> Fraction:
        val = F(0)
        for c in reversed(p):
            val = val * x + c
        return val

    def pdiv(p: List[int], x: Fraction) -> List[int]:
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

    roots: List[Fraction] = [F(0)] * zero_roots
    while len(ints) > 1:
        a0, an = ints[0], ints[-1]
        found = None
        for p in _divisors(a0):
            for q in _divisors(an):
                for s in (1, -1):
                    x = F(s * p, q)
                    if pval(ints, x) == 0:
                        found = x
                        break
                if found is not None:
                    break
            if found is not None:
                break
        if found is None:
            break
        roots.append(found)
        ints = pdiv(ints, found)
        while ints and len(ints) > 1 and ints[0] == 0:
            roots.append(F(0))
            ints = ints[1:]
    return roots


def rational_eigenvalues(G: Sequence[Sequence[int]]) -> List[Fraction]:
    n = len(G)
    coeffs = charpoly_frac([[F(G[i][j]) for j in range(n)] for i in range(n)])
    roots = rational_roots(coeffs)
    if len(roots) != n:
        raise ValueError("characteristic polynomial does not split over Q")
    return sorted(roots, reverse=True)


# ---------------------------------------------------------------------------
# cyclotomic arithmetic: Q(i) and Q(sqrt(2), i)
# ---------------------------------------------------------------------------


class QI:
    __slots__ = ("re", "im")

    def __init__(self, re=0, im=0):
        self.re = F(re)
        self.im = F(im)

    def __add__(self, o):
        o = o if isinstance(o, QI) else QI(o)
        return QI(self.re + o.re, self.im + o.im)

    def __sub__(self, o):
        o = o if isinstance(o, QI) else QI(o)
        return QI(self.re - o.re, self.im - o.im)

    def __mul__(self, o):
        o = o if isinstance(o, QI) else QI(o)
        return QI(self.re * o.re - self.im * o.im,
                  self.re * o.im + self.im * o.re)

    def conj(self):
        return QI(self.re, -self.im)

    def inv(self):
        n = self.re * self.re + self.im * self.im
        if n == 0:
            raise ZeroDivisionError("zero Gaussian rational")
        return QI(self.re / n, -self.im / n)

    def is_zero(self):
        return self.re == 0 and self.im == 0

    def __eq__(self, o):
        o = o if isinstance(o, QI) else QI(o)
        return self.re == o.re and self.im == o.im

    def __repr__(self):
        return "QI(%s,%s)" % (self.re, self.im)


class QS:
    """Exact element a + b*sqrt(2) + c*i + d*i*sqrt(2)."""

    __slots__ = ("a", "b", "c", "d")

    def __init__(self, a=0, b=0, c=0, d=0):
        self.a = F(a)
        self.b = F(b)
        self.c = F(c)
        self.d = F(d)

    def __add__(self, o):
        o = o if isinstance(o, QS) else QS(o)
        return QS(self.a + o.a, self.b + o.b, self.c + o.c, self.d + o.d)

    def __sub__(self, o):
        o = o if isinstance(o, QS) else QS(o)
        return QS(self.a - o.a, self.b - o.b, self.c - o.c, self.d - o.d)

    def __mul__(self, o):
        o = o if isinstance(o, QS) else QS(o)
        a, b, c, d = self.a, self.b, self.c, self.d
        A, B, C, D = o.a, o.b, o.c, o.d
        r0 = (a * A + 2 * b * B) - (c * C + 2 * d * D)
        r1 = (a * B + b * A) - (c * D + d * C)
        i0 = (a * C + 2 * b * D) + (c * A + 2 * d * B)
        i1 = (a * D + b * C) + (c * B + d * A)
        return QS(r0, r1, i0, i1)

    def conj(self):
        return QS(self.a, self.b, -self.c, -self.d)

    def is_zero(self):
        return self.a == 0 and self.b == 0 and self.c == 0 and self.d == 0

    def __eq__(self, o):
        o = o if isinstance(o, QS) else QS(o)
        return (self.a == o.a and self.b == o.b
                and self.c == o.c and self.d == o.d)

    def __repr__(self):
        return "QS(%s,%s,%s,%s)" % (self.a, self.b, self.c, self.d)


def qi_rank(rows: Sequence[Sequence[QI]]) -> int:
    if not rows or not rows[0]:
        return 0
    A = [list(r) for r in rows]
    m, n = len(A), len(A[0])
    r = 0
    for c in range(n):
        if r >= m:
            break
        piv = None
        for i in range(r, m):
            if not A[i][c].is_zero():
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        iv = A[r][c].inv()
        A[r] = [x * iv for x in A[r]]
        for i in range(m):
            if i != r and not A[i][c].is_zero():
                f = A[i][c]
                A[i] = [x - f * y for x, y in zip(A[i], A[r])]
        r += 1
    return r


def qs_matmul(A, B):
    n, m, p = len(A), len(B), len(B[0])
    C = [[QS(0) for _ in range(p)] for _ in range(n)]
    for i in range(n):
        for t in range(m):
            if not A[i][t].is_zero():
                for j in range(p):
                    C[i][j] = C[i][j] + A[i][t] * B[t][j]
    return C


def qi_matmul(A, B):
    n, m, p = len(A), len(B), len(B[0])
    C = [[QI(0) for _ in range(p)] for _ in range(n)]
    for i in range(n):
        for t in range(m):
            if not A[i][t].is_zero():
                for j in range(p):
                    C[i][j] = C[i][j] + A[i][t] * B[t][j]
    return C


def qs_unitary(U) -> bool:
    n = len(U)
    Ud = [[U[j][i].conj() for j in range(n)] for i in range(n)]
    P = qs_matmul(Ud, U)
    return all(P[i][j] == QS(1 if i == j else 0)
               for i in range(n) for j in range(n))


def qi_unitary(U) -> bool:
    n = len(U)
    Ud = [[U[j][i].conj() for j in range(n)] for i in range(n)]
    P = qi_matmul(Ud, U)
    return all(P[i][j] == QI(1 if i == j else 0)
               for i in range(n) for j in range(n))


# ---------------------------------------------------------------------------
# declared tensor catalogue (independent constructors)
# ---------------------------------------------------------------------------


def k4() -> Tensor:
    T: Tensor = {}
    for i, j, k, l in product((0, 1), repeat=4):
        key = (2 * i + j, 2 * j + k, 2 * k + l, 2 * l + i)
        T[key] = T.get(key, 0) + 1
    return {k: v for k, v in T.items() if v}


def cvz_t2_c4_true() -> Tensor:
    """T_2(C_4) per CVZ arXiv:1609.07476v2 Def. 1.1.1 (parties = vertices).

    Edge indices i1=(v1,v2), i2=(v2,v3), i3=(v3,v4), i4=(v4,v1); vertex
    local labels are the ordered pairs of incident edge colours.
    """
    T: Tensor = {}
    for i1, i2, i3, i4 in product((0, 1), repeat=4):
        key = (2 * i1 + i4, 2 * i1 + i2, 2 * i2 + i3, 2 * i3 + i4)
        T[key] = T.get(key, 0) + 1
    return {k: v for k, v in T.items() if v}


def permute_parties(T: Tensor, perm: Sequence[int]) -> Tensor:
    return {tuple(key[p] for p in perm): v for key, v in T.items()}


def swap_local_bits_at(T: Tensor, party: int, dim: int = 4) -> Tensor:
    out: Tensor = {}
    for key, v in T.items():
        nk = list(key)
        a, b = divmod(nk[party], 2)
        nk[party] = 2 * b + a
        out[tuple(nk)] = v
    return out


def k_general(N: int) -> Tensor:
    T: Tensor = {}
    for i, j, k, l in product(range(N), repeat=4):
        key = (i * N + j, j * N + k, k * N + l, l * N + i)
        T[key] = T.get(key, 0) + 1
    return {k: v for k, v in T.items() if v}


def kron_tensor(A: Tensor, dimsA: Sequence[int], B: Tensor,
                dimsB: Sequence[int]) -> Tensor:
    out: Tensor = {}
    for ka, va in A.items():
        for kb, vb in B.items():
            key = tuple(ka[i] * dimsB[i] + kb[i] for i in range(len(dimsA)))
            out[key] = out.get(key, 0) + va * vb
    return {k: v for k, v in out.items() if v}


def k4_square() -> Tensor:
    return kron_tensor(k4(), (4, 4, 4, 4), k4(), (4, 4, 4, 4))


def k4square_label_map(N: int = 2) -> List[int]:
    M = N * N
    out = []
    for i in range(N * N):
        a, b = divmod(i, N)
        for j in range(N * N):
            c, d = divmod(j, N)
            out.append((a * N + c) * M + (b * N + d))
    return out


def transfer_subsets(subsets: Sequence[Sequence[int]], iso: Sequence[int]) -> List[List[int]]:
    inv = {t: s for s, t in enumerate(iso)}
    return [sorted(inv[x] for x in S) for S in subsets]


def twisted(kind: str = "trivial") -> Tensor:
    T: Tensor = {}
    for a in range(4):
        for b in range(4):
            s = 1
            if kind == "pauli":
                s = -1 if (((a >> 1) & 1) * (b & 1)) % 2 else 1
            key = (a, b, a ^ b, a ^ b)
            T[key] = T.get(key, 0) + s
    return {k: v for k, v in T.items() if v}


def oa_tensor(sign_minus: bool = False) -> Tensor:
    def gf4_mul(a: int, b: int) -> int:
        a0, a1 = a & 1, (a >> 1) & 1
        b0, b1 = b & 1, (b >> 1) & 1
        c0 = a0 * b0
        c1 = a0 * b1 + a1 * b0
        c2 = a1 * b1
        return ((c0 + c2) % 2) | (((c1 + c2) % 2) << 1)

    T: Tensor = {}
    for i in range(4):
        for j in range(4):
            row = (i, j, i ^ j, i ^ gf4_mul(2, j))
            s = -1 if (sign_minus and row == (0, 0, 0, 0)) else 1
            T[row] = T.get(row, 0) + s
    return {k: v for k, v in T.items() if v}


def w4() -> Tensor:
    return {(0, 1, 0, 0): 1, (1, 0, 0, 0): 1,
            (0, 0, 0, 1): 1, (0, 0, 1, 0): 1}


def s_p() -> Tensor:
    return {(0, 0, 0, 0): 1, (1, 1, 1, 1): 1,
            (0, 1, 0, 1): 2, (1, 0, 1, 0): 2}


def q_gamma() -> Tensor:
    return {(0, 0, 0, 0): 4, (1, 1, 1, 1): 4,
            (0, 1, 0, 1): 3, (1, 0, 1, 0): 3,
            (0, 1, 1, 0): 1, (1, 0, 0, 1): 1}


def unit_flat(k: int, r: int) -> Tensor:
    return {tuple([j] * k): 1 for j in range(r)}


def a1_flat() -> Tensor:
    return {(0, j, j): 1 for j in range(4)}


def a2_flat() -> Tensor:
    return {(j, j, 0): 1 for j in range(4)}


def direct_sum(A: Tensor, dimsA: Sequence[int], B: Tensor,
               dimsB: Sequence[int]) -> Tensor:
    out = dict(A)
    off = list(dimsA)
    for key, v in B.items():
        nk = tuple(key[i] + off[i] for i in range(len(off)))
        out[nk] = out.get(nk, 0) + v
    return {k: v for k, v in out.items() if v}


# ---------------------------------------------------------------------------
# flattening / ranks / flatness / balanced
# ---------------------------------------------------------------------------

MASKS4 = [1, 3, 5, 7, 9, 11, 13]


def side(mask: int, k: int) -> List[int]:
    return [i for i in range(k) if (mask >> i) & 1]


def flatten_matrix(T: Tensor, dims: Sequence[int], mask: int) -> List[List[int]]:
    k = len(dims)
    A = side(mask, k)
    B = [i for i in range(k) if i not in A]
    nr = 1
    for i in A:
        nr *= dims[i]
    nc = 1
    for j in B:
        nc *= dims[j]
    M = [[0] * nc for _ in range(nr)]
    for key, v in T.items():
        r = 0
        for i in A:
            r = r * dims[i] + key[i]
        c = 0
        for j in B:
            c = c * dims[j] + key[j]
        M[r][c] += v
    return M


def flatten_ranks(T: Tensor, dims: Sequence[int],
                  masks: Sequence[int] = MASKS4) -> List[int]:
    out = []
    for m in masks:
        M = flatten_matrix(T, dims, m)
        out.append(rank_frac(M))
    return out


def gram_int(M: Sequence[Sequence[int]]) -> List[List[int]]:
    n = len(M)
    m = len(M[0]) if M else 0
    return [[sum(M[i][t] * M[j][t] for t in range(m)) for j in range(n)]
            for i in range(n)]


def matmul_int(A: Sequence[Sequence[int]], B: Sequence[Sequence[int]]) -> List[List[int]]:
    m, k, n = len(A), len(B), len(B[0])
    C = [[0] * n for _ in range(m)]
    for i in range(m):
        for t in range(k):
            if A[i][t]:
                for j in range(n):
                    if B[t][j]:
                        C[i][j] += A[i][t] * B[t][j]
    return C


def is_flat(T: Tensor, dims: Sequence[int], mask: int) -> bool:
    M = flatten_matrix(T, dims, mask)
    G = gram_int(M)
    r = rank_frac(M)
    tr = sum(G[i][i] for i in range(len(G)))
    G2 = matmul_int(G, G)
    return all(r * G2[i][j] == tr * G[i][j]
               for i in range(len(G)) for j in range(len(G)))


def all_cuts_flat(T: Tensor, dims: Sequence[int]) -> bool:
    return all(is_flat(T, dims, m) for m in MASKS4)


def flat_masks(T: Tensor, dims: Sequence[int]) -> List[int]:
    return [m for m in MASKS4 if is_flat(T, dims, m)]


def party_mask(k: int, i: int) -> int:
    full = (1 << k) - 1
    m = 1 << i
    return m if (m & 1) else (full ^ m)


def singleton_masks(k: int) -> List[int]:
    return sorted({party_mask(k, i) for i in range(k)})


def balanced_flat(T: Tensor, dims: Sequence[int]) -> bool:
    k = len(dims)
    for i in range(k):
        m = party_mask(k, i)
        if flatten_ranks(T, dims, [m])[0] != dims[i]:
            return False
        if not is_flat(T, dims, m):
            return False
    return True


def balanced_rank_only(T: Tensor, dims: Sequence[int]) -> bool:
    k = len(dims)
    return all(flatten_ranks(T, dims, [party_mask(k, i)])[0] == dims[i]
               for i in range(k))


def tensor_norm_sq(T: Tensor) -> int:
    return sum(v * v for v in T.values())


# ---------------------------------------------------------------------------
# box restriction certificates
# ---------------------------------------------------------------------------


def tensor_slice(T: Tensor, dims: Sequence[int],
                 subsets: Sequence[Sequence[int]]) -> Tuple[int, List[Tuple[Tuple[int, ...], int]]]:
    pos = [{v: i for i, v in enumerate(S)} for S in subsets]
    inside = [(key, v) for key, v in T.items()
              if all(key[t] in pos[t] for t in range(len(dims)))]
    return len(inside), inside


def box_certificate(T: Tensor, dims: Sequence[int],
                    subsets: Sequence[Sequence[int]]) -> Dict:
    """Independent coordinate-box certificate for <r>_4 <= T.

    Checks that exactly r support terms lie inside the product box, that the
    selected terms form a monomial matching (one term per output index on
    every leg), that all selected coefficients are nonzero, and that after
    normalising leg 1 the image equals <r>_4 with unit diagonal coefficients.
    """
    r = len(subsets[0])
    if any(len(S) != r for S in subsets):
        raise ValueError("unequal subset sizes")
    pos = [{v: i for i, v in enumerate(S)} for S in subsets]
    inside = [(key, v) for key, v in T.items()
              if all(key[t] in pos[t] for t in range(len(dims)))]
    projections = [sorted(pos[t][key[t]] for key, _v in inside) for t in range(4)]
    matching = len(inside) == r and all(p == list(range(r)) for p in projections)
    # A monomial matching means each leg uses every output label exactly once.
    # Then independent output reindexings on legs 2..4 put all selected terms
    # on the diagonal, and row rescaling of leg 1 normalises every nonzero
    # diagonal coefficient to 1.  Thus matching plus nonzero coefficients is
    # exactly the coordinate-box certificate for <r>_4 <= T.
    coefs = []
    if matching:
        for p in range(r):
            hits = [(key, v) for key, v in inside if pos[0][key[0]] == p]
            if len(hits) != 1:
                matching = False
                break
            coefs.append(hits[0][1])
    certified = bool(matching and coefs and all(c != 0 for c in coefs))
    return {
        "r": r,
        "subsets": [list(S) for S in subsets],
        "inside_count": len(inside),
        "projections": projections,
        "inside_terms": [[list(key), v] for key, v in sorted(inside)],
        "diagonal_coefficients": coefs,
        "diagonal_only_after_matching": bool(matching),
        "matching": bool(matching),
        "certified": certified,
    }


# ---------------------------------------------------------------------------
# slice / trace delta certificates
# ---------------------------------------------------------------------------


def mat_mul_small(A, B):
    n = len(A)
    C = [[0] * n for _ in range(n)]
    for i in range(n):
        for k in range(n):
            if A[i][k]:
                for j in range(n):
                    if B[k][j]:
                        C[i][j] += A[i][k] * B[k][j]
    return C


def mat_trace(A):
    return sum(A[i][i] for i in range(len(A)))


def unit_matrix(N: int, a: int, b: int):
    M = [[0] * N for _ in range(N)]
    M[a][b] = 1
    return M


def delta_slice_check(N: int, families: Sequence[Sequence[Tuple[int, int]]]) -> Dict:
    S = [[unit_matrix(N, a, b) for (a, b) in fam] for fam in families]
    r = len(families[0])
    ok = True
    for p, q, rr, s in product(range(r), repeat=4):
        val = mat_trace(mat_mul_small(mat_mul_small(mat_mul_small(
            S[0][p], S[1][q]), S[2][rr]), S[3][s]))
        want = 1 if (p == q == rr == s) else 0
        if val != want:
            ok = False
    ranks = []
    for t in range(4):
        rows = [[M[i][j] for i in range(N) for j in range(N)] for M in S[t]]
        ranks.append(rank_frac(rows))
    return {
        "N": N,
        "r": r,
        "checked_tuples": r ** 4,
        "delta_certified": bool(ok),
        "family_ranks": ranks,
        "all_family_ranks_equal_r": all(x == r for x in ranks),
    }


def cycle_box_families(N: int) -> List[List[Tuple[int, int]]]:
    return [
        [(i, i) for i in range(N)] + [(0, 1)],
        [(i, i) for i in range(N)] + [(1, 2)],
        [(i, i) for i in range(N)] + [(2, 3)],
        [(i, i) for i in range(N)] + [(3, 0)],
    ]


def disjoint_cycle_box_families(N: int) -> List[List[Tuple[int, int]]]:
    c = N // 4
    fams = [[(i, i) for i in range(N)] for _ in range(4)]
    for b in range(c):
        v = 4 * b
        fams[0].append((v, v + 1))
        fams[1].append((v + 1, v + 2))
        fams[2].append((v + 2, v + 3))
        fams[3].append((v + 3, v))
    return fams


def family_to_subsets(N: int, fams: Sequence[Sequence[Tuple[int, int]]]) -> List[List[int]]:
    return [[a * N + b for (a, b) in fam] for fam in fams]


# ---------------------------------------------------------------------------
# tightness systems
# ---------------------------------------------------------------------------


def tightness_system(T: Tensor) -> List[List[int]]:
    rows = []
    for key in sorted(T.keys()):
        row = [0] * 16
        for t in range(4):
            row[t * 4 + key[t]] += 1
        rows.append(row)
    return rows


def tightness_report(T: Tensor) -> Dict:
    rows = tightness_system(T)
    dim, basis, rk = nullspace_frac(rows)
    const = []
    for t in range(4):
        const.append(bool(all(len({v[t * 4 + x] for x in range(4)}) <= 1 for v in basis)))
    return {
        "support_size": len(rows),
        "system_rank": rk,
        "solution_dim": dim,
        "party_projection_constant": const,
        "blocked_by_constant_party": bool(any(const)),
    }


def k4_tight_maps() -> List[List[int]]:
    return [
        [8 * i - 4 * j for (i, j) in [(a // 2, a % 2) for a in range(4)]],
        [4 * j - 2 * k for (j, k) in [(a // 2, a % 2) for a in range(4)]],
        [2 * k - l for (k, l) in [(a // 2, a % 2) for a in range(4)]],
        [l - 8 * i for (l, i) in [(a // 2, a % 2) for a in range(4)]],
    ]


def tight_map_check(T: Tensor, maps: Sequence[Sequence[int]]) -> Dict:
    inj = all(len(set(part)) == len(part) for part in maps)
    zero = all(sum(maps[t][key[t]] for t in range(4)) == 0 for key in T)
    return {"injective": bool(inj), "support_zero_sum": bool(zero),
            "certified": bool(inj and zero)}


def fourier_family_int() -> List[List[int]]:
    rows = []
    for u in range(4):
        u1, u2 = u // 2, u % 2
        row = []
        for a in range(4):
            a1, a2 = a // 2, a % 2
            row.append(-1 if (u1 * a2 + u2 * a1) % 2 else 1)
        rows.append(row)
    return rows


def apply_integer_maps(T: Tensor, maps: Sequence[Sequence[Sequence[int]]]) -> Tensor:
    cur = dict(T)
    for t, A in enumerate(maps):
        new: Tensor = {}
        for key, v in cur.items():
            col = key[t]
            for r in range(len(A)):
                c = A[r][col]
                if c:
                    nk = list(key)
                    nk[t] = r
                    nk = tuple(nk)
                    new[nk] = new.get(nk, 0) + v * c
        cur = {k: v for k, v in new.items() if v}
    return cur


# ---------------------------------------------------------------------------
# stabilizer Lie algebra dimensions
# ---------------------------------------------------------------------------


def stabilizer_lie_dim(T: Tensor, d: int = 4) -> Dict:
    idx = {key: i for i, key in enumerate(product(range(d), repeat=4))}
    n_eq = d ** 4
    n_var = 4 * d * d
    M = [[0] * n_var for _ in range(n_eq)]
    for key, v in T.items():
        for t in range(4):
            for b in range(d):
                nk = list(key)
                nk[t] = b
                row = idx[tuple(nk)]
                M[row][t * d * d + b * d + key[t]] += v
    dim, _basis, rk = nullspace_frac(M)
    return {"equations": n_eq, "unknowns": n_var, "rank": rk, "stabilizer_dim": dim}


# ---------------------------------------------------------------------------
# D4 / Q8, Wedderburn block identity, six-term restriction
# ---------------------------------------------------------------------------


def group_d4() -> List[List[int]]:
    out = []
    for x in range(8):
        row = []
        for y in range(8):
            r1, s1 = x % 4, x // 4
            r2, s2 = y % 4, y // 4
            r = (r1 + (r2 if s1 == 0 else -r2)) % 4
            row.append((s1 ^ s2) * 4 + r)
        out.append(row)
    return out


def group_q8() -> List[List[int]]:
    tab = {(0, u): (0, u) for u in range(4)}
    for u in range(4):
        tab[(u, 0)] = (0, u)
    tab.update({(1, 1): (1, 0), (2, 2): (1, 0), (3, 3): (1, 0),
                (1, 2): (0, 3), (2, 1): (1, 3), (2, 3): (0, 1),
                (3, 2): (1, 1), (3, 1): (0, 2), (1, 3): (1, 2)})
    out = []
    for x in range(8):
        row = []
        for y in range(8):
            sx = 1 if x // 4 == 0 else -1
            ux = x % 4
            sy = 1 if y // 4 == 0 else -1
            uy = y % 4
            sgn, u = tab[(ux, uy)]
            s = sx * sy * (1 if sgn == 0 else -1)
            row.append((0 if s == 1 else 1) * 4 + u)
        out.append(row)
    return out


def group_inverses(M: List[List[int]]) -> List[int]:
    n = len(M)
    inv = []
    for g in range(n):
        found = None
        for h in range(n):
            if M[g][h] == 0 and M[h][g] == 0:
                found = h
                break
        inv.append(found)
    return inv


def group_axioms(M: List[List[int]]) -> Dict:
    n = len(M)
    assoc = all(M[M[a][b]][c] == M[a][M[b][c]]
                for a in range(n) for b in range(n) for c in range(n))
    inv = group_inverses(M)
    inv_ok = all(x is not None and M[i][x] == 0 and M[x][i] == 0
                 for i, x in enumerate(inv))
    return {"associative": bool(assoc), "inverses": bool(inv_ok),
            "order": n, "ok": bool(assoc and inv_ok)}


def group_tensor(M: List[List[int]]) -> Tensor:
    inv = group_inverses(M)
    T: Tensor = {}
    for a in range(8):
        for b in range(8):
            for c in range(8):
                T[(a, b, c, inv[M[M[a][b]][c]])] = 1
    return T


def mm2(A, B):
    return [[A[i][0] * B[0][j] + A[i][1] * B[1][j] for j in range(2)]
            for i in range(2)]


def _pow2(A, n):
    out = [[QI(1), QI(0)], [QI(0), QI(1)]]
    for _ in range(n):
        out = mm2(A, out)
    return out


def d4_irrep(g: int):
    s, r = g // 4, g % 4
    R = [[QI(0), QI(-1)], [QI(1), QI(0)]]
    S = [[QI(1), QI(0)], [QI(0), QI(-1)]]
    A = _pow2(R, r)
    return mm2(A, S) if s else A


def d4_chars() -> List[List[int]]:
    return [[(-1) ** (a * (g // 4) + b * (g % 4)) for g in range(8)]
            for a in (0, 1) for b in (0, 1)]


def quaternion_labeling(M: List[List[int]]) -> List[Tuple[int, str]]:
    units = [(1, 'I'), (-1, 'I'), (1, 'i'), (-1, 'i'),
             (1, 'j'), (-1, 'j'), (1, 'k'), (-1, 'k')]

    def wmul(a, b):
        s1, u1 = a
        s2, u2 = b
        tab = {('i', 'i'): (-1, 'I'), ('i', 'j'): (1, 'k'), ('i', 'k'): (-1, 'j'),
               ('j', 'i'): (-1, 'k'), ('j', 'j'): (-1, 'I'), ('j', 'k'): (1, 'i'),
               ('k', 'i'): (1, 'j'), ('k', 'j'): (-1, 'i'), ('k', 'k'): (-1, 'I')}
        if u1 == 'I':
            return (s1 * s2, u2)
        if u2 == 'I':
            return (s1 * s2, u1)
        sgn, u = tab[(u1, u2)]
        return (s1 * s2 * sgn, u)

    # deterministic backtracking search (no permutations import)
    def search(pos, cand):
        if pos == 8:
            return cand if all(wmul(cand[a], cand[b]) == cand[M[a][b]]
                               for a in range(8) for b in range(8)) else None
        for u in units[1:]:
            if u not in cand:
                res = search(pos + 1, cand + [u])
                if res is not None:
                    return res
        return None

    res = search(1, [(1, 'I')])
    if res is None:
        raise ValueError("no quaternion labeling")
    return res


def q8_irrep(g: int, labeling: Sequence[Tuple[int, str]]):
    s, u = labeling[g]
    Mi = [[QI(0, 1), QI(0)], [QI(0), QI(0, -1)]]
    Mj = [[QI(0), QI(1)], [QI(-1), QI(0)]]
    base = [[QI(s), QI(0)], [QI(0), QI(s)]]
    if u == 'i':
        return mm2(base, Mi)
    if u == 'j':
        return mm2(base, Mj)
    if u == 'k':
        return mm2(mm2(base, Mi), Mj)
    return base


def q8_chars() -> List[List[int]]:
    M = group_q8()
    out = []
    for f in product((1, -1), repeat=8):
        if all(f[M[a][b]] == f[a] * f[b] for a in range(8) for b in range(8)):
            out.append(list(f))
    return out


def wedderburn_matrix(chars: Sequence[Sequence[int]], irreps) -> List[List[QI]]:
    rows = [[QI(c) for c in ch] for ch in chars]
    for (a, b) in [(0, 0), (0, 1), (1, 0), (1, 1)]:
        rows.append([irreps[g][a][b] for g in range(8)])
    return rows


def apply_qi_maps(tensors: Dict[Tuple[int, ...], QI], maps) -> Dict[Tuple[int, ...], QI]:
    cur = dict(tensors)
    for t, A in enumerate(maps):
        new: Dict[Tuple[int, ...], QI] = {}
        for key, v in cur.items():
            col = key[t]
            for r in range(len(A)):
                c = A[r][col]
                if not c.is_zero():
                    nk = list(key)
                    nk[t] = r
                    nk = tuple(nk)
                    new[nk] = new.get(nk, QI(0)) + v * c
        cur = {k: v for k, v in new.items() if not v.is_zero()}
    return cur


def group_tensor_qi(M: List[List[int]]) -> Dict[Tuple[int, ...], QI]:
    inv = group_inverses(M)
    T = {}
    for a in range(8):
        for b in range(8):
            for c in range(8):
                T[(a, b, c, inv[M[M[a][b]][c]])] = QI(1)
    return T


def wedderburn_block_report(M: List[List[int]], Phi: List[List[QI]],
                             six_box: Sequence[Sequence[int]]) -> Dict:
    T = group_tensor_qi(M)
    That = apply_qi_maps(T, [Phi, Phi, Phi, Phi])
    char_ok = True
    mat_ok = True
    mixed = 0
    n_char = 0
    n_mat = 0
    for key, val in That.items():
        if all(x < 4 for x in key):
            n_char += 1
            want = 512 if len(set(key)) == 1 else 0
            if val != QI(want):
                char_ok = False
        elif all(x >= 4 for x in key):
            n_mat += 1
            kk = [x - 4 for x in key]
            ij = [(x // 2, x % 2) for x in kk]
            cond = all(ij[t][1] == ij[(t + 1) % 4][0] for t in range(4))
            want = 64 if cond else 0
            if val != QI(want):
                mat_ok = False
        else:
            mixed += 1
    # six-term restriction: 4 character rows + K4 box rows from matrix block
    maps = []
    for t in range(4):
        A = [[QI(0)] * 8 for _ in range(6)]
        for j in range(4):
            A[j] = list(Phi[j])
        for idx, lab in enumerate(six_box[t]):
            A[4 + idx] = list(Phi[4 + lab])
        maps.append(A)
    S = apply_qi_maps(T, maps)
    diag_only = all(len(set(k)) == 1 for k in S)
    coefs = {k[0]: v for k, v in S.items() if len(set(k)) == 1}
    six_ok = bool(diag_only and len(S) == 6 and
                  all(coefs.get(p, QI(0)) == QI(512 if p < 4 else 64)
                      for p in range(6)))
    return {
        "phi_rank": qi_rank(Phi),
        "total_nonzero": len(That),
        "char_block_nonzero": n_char,
        "matrix_block_nonzero": n_mat,
        "mixed_nonzero": mixed,
        "char_block_is_512_unit4": bool(char_ok and n_char == 4),
        "matrix_block_is_64_K4": bool(mat_ok and n_mat == 16),
        "six_diagonal_only": bool(diag_only and len(S) == 6),
        "six_coefficients": [str(coefs.get(p, QI(0)).re) for p in range(6)],
        "six_certified": six_ok,
    }


# ---------------------------------------------------------------------------
# ftilde exact entropies and matrices
# ---------------------------------------------------------------------------


def two_to_entropy_power(probs: Sequence[Fraction]) -> Tuple[int, int, int]:
    L = 1
    for p in probs:
        L = L * p.denominator // gcd(L, p.denominator)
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


def entropy_cmp(probs: Sequence[Fraction], q: Fraction) -> int:
    q = F(q)
    if q < 0:
        return 1
    num, den, L = two_to_entropy_power(probs)
    u, v = q.numerator, q.denominator
    lhs = num ** v
    rhs = (den ** v) * (2 ** (u * L))
    return (-1 if lhs < rhs else (1 if lhs > rhs else 0))


def rho_probs(T: Tensor, dims: Sequence[int], mask: int) -> List[Fraction]:
    M = flatten_matrix(T, dims, mask)
    G = gram_int(M)
    tr = sum(G[i][i] for i in range(len(G)))
    eigs = rational_eigenvalues(G)
    return sorted([F(e, tr) for e in eigs if e != 0], reverse=True)


def det_bound_constant(T: Tensor, dims: Sequence[int], mask: int) -> Fraction:
    M = flatten_matrix(T, dims, mask)
    d = len(M)
    return F(det_int(M) ** 2, tensor_norm_sq(T) ** d)


def m_theta_compare(profile: Sequence[int], theta: Sequence[Fraction],
                    target: Fraction) -> int:
    target = F(target)
    if target <= 0:
        return 1
    L = 1
    for th in theta:
        L = L * th.denominator // gcd(L, th.denominator)
    left = 1
    for r, th in zip(profile, theta):
        e = int(th * L)
        if e:
            left *= int(r) ** e
    lhs = left * (target.denominator ** L)
    rhs = target.numerator ** L
    return (-1 if lhs < rhs else (1 if lhs > rhs else 0))


def canonical_masks(k: int) -> List[int]:
    full = (1 << k) - 1
    return [m for m in range(1, full) if m & 1]


def theta_mix(k: int, parts: Sequence[Tuple[int, Fraction]]) -> List[Fraction]:
    masks = canonical_masks(k)
    out = [F(0)] * len(masks)
    for m, w in parts:
        out[masks.index(m)] += F(w)
    if sum(out) != 1:
        raise ValueError("weights do not sum to 1")
    return out


def theta_delta(k: int, mask: int) -> List[Fraction]:
    masks = canonical_masks(k)
    return [F(1) if m == mask else F(0) for m in masks]


def theta_uniform(k: int) -> List[Fraction]:
    masks = canonical_masks(k)
    return [F(1, len(masks)) for _ in masks]


def theta_is_laminar(k: int, theta: Sequence[Fraction]) -> bool:
    masks = canonical_masks(k)
    supp = [m for m, w in zip(masks, theta) if w > 0]
    for x, y in product(supp, supp):
        if x == y:
            continue
        sx, sy = set(side(x, k)), set(side(y, k))
        pieces = [sx & sy, sx - sy, sy - sx, set(range(k)) - (sx | sy)]
        if all(pieces):
            return False
    return True


def entrywise_square(M: Sequence[Sequence[int]]) -> List[List[int]]:
    return [[x * x for x in row] for row in M]


def kron_matrix_power(A: Sequence[Sequence[int]], n: int) -> List[List[int]]:
    out = [[1]]
    for _ in range(n):
        ra, ca = len(out), len(out[0])
        rb, cb = len(A), len(A[0])
        nxt = [[0] * (ca * cb) for _ in range(ra * rb)]
        for i in range(ra):
            for k in range(rb):
                for j in range(ca):
                    if out[i][j]:
                        for l in range(cb):
                            nxt[i * rb + k][j * cb + l] += out[i][j] * A[k][l]
        out = nxt
    return out


# ---------------------------------------------------------------------------
# Q(sqrt(2), i) tensor action and cut Gram similarity
# ---------------------------------------------------------------------------


def qs_tensor(t: Tensor) -> Dict[Tuple[int, ...], QS]:
    return {k: QS(v) for k, v in t.items()}


def apply_qs_maps(t: Dict[Tuple[int, ...], QS], maps):
    cur = dict(t)
    for leg, A in enumerate(maps):
        new: Dict[Tuple[int, ...], QS] = {}
        for key, v in cur.items():
            col = key[leg]
            for r in range(len(A)):
                c = A[r][col]
                if not c.is_zero():
                    nk = list(key)
                    nk[leg] = r
                    nk = tuple(nk)
                    new[nk] = new.get(nk, QS(0)) + v * c
        cur = {k: v for k, v in new.items() if not v.is_zero()}
    return cur


def flatten_qs(t: Dict[Tuple[int, ...], QS], dims: Sequence[int], mask: int):
    k = len(dims)
    A = side(mask, k)
    B = [i for i in range(k) if i not in A]
    nr = 1
    for i in A:
        nr *= dims[i]
    nc = 1
    for j in B:
        nc *= dims[j]
    M = [[QS(0) for _ in range(nc)] for _ in range(nr)]
    for key, v in t.items():
        r = 0
        for i in A:
            r = r * dims[i] + key[i]
        c = 0
        for j in B:
            c = c * dims[j] + key[j]
        M[r][c] = M[r][c] + v
    return M


def gram_qs_dagger(M):
    n = len(M)
    m = len(M[0]) if M else 0
    G = [[QS(0) for _ in range(n)] for _ in range(n)]
    for i in range(n):
        for j in range(n):
            acc = QS(0)
            for r in range(m):
                acc = acc + M[i][r] * M[j][r].conj()
            G[i][j] = acc
    return G


def kron_qs(A, B):
    ra, ca = len(A), len(A[0])
    rb, cb = len(B), len(B[0])
    out = [[QS(0) for _ in range(ca * cb)] for _ in range(ra * rb)]
    for i in range(ra):
        for k in range(rb):
            for j in range(ca):
                if A[i][j].is_zero():
                    continue
                for l in range(cb):
                    out[i * rb + k][j * cb + l] = A[i][j] * B[k][l]
    return out


def hadamard_qs():
    h = F(1, 2)
    return [[QS(0, h), QS(0, h)], [QS(0, h), QS(0, -h)]]


def cut_gram_similarity_holds(t: Tensor, dims: Sequence[int], maps, mask: int) -> bool:
    t2 = apply_qs_maps(qs_tensor(t), maps)
    M2 = flatten_qs(t2, dims, mask)
    G2 = gram_qs_dagger(M2)
    G1 = gram_int(flatten_matrix(t, dims, mask))
    k = len(dims)
    A_S = [[QS(1)]]
    for i in side(mask, k):
        A_S = kron_qs(A_S, maps[i])
    n = len(G1)
    Adag = [[A_S[j][i].conj() for j in range(n)] for i in range(n)]
    G1q = [[QS(G1[i][j]) for j in range(n)] for i in range(n)]
    lhs = qs_matmul(qs_matmul(A_S, G1q), Adag)
    return all(lhs[i][j] == G2[i][j] for i in range(n) for j in range(n))


# ---------------------------------------------------------------------------
# toy semiring and determinant slack
# ---------------------------------------------------------------------------


def toy_w(a: int, b: int) -> int:
    return 2 ** (a + min(a, b))


def toy_v(a: int, b: int) -> int:
    return 2 ** (a + b)


def binom(n: int, k: int) -> int:
    num = 1
    den = 1
    for i in range(k):
        num *= n - i
        den *= i + 1
    return num // den


def toy_power_sum(n: int) -> int:
    return sum(binom(n, k) * toy_w(k, n - k) for k in range(n + 1))


def slack(eps_base: Fraction, n: int) -> Fraction:
    return eps_base ** (n * 4 ** (n - 1))


def pinsker_lower(n: int, eps_n: Fraction) -> Fraction:
    return (1 - eps_n) ** 2 / (8 * 16 ** n)
