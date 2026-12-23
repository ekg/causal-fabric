"""Round-17 Wave-3 lane ``spectral_adv2``.

Exact, self-contained core for concrete non-quantum universal spectral points,
flat matched-B pairs, non-laminar upper quantum functionals, grouped/support
functionals, and sharp no-go theorems.

All central arithmetic is exact: Python integers and :class:`fractions.Fraction`
(plus the exact quadratic field ``Q(sqrt(2), i)`` for the D4/Q8 Fourier
unitary).  No floating point, randomness, wall clock or sibling-lane import
enters any check or committed result.  Bounded finite computations certify
finite algebra and finite tensor families only; every all-n or asymptotic
statement is proved symbolically in ``notes.md`` or cites a named external
theorem with exact version and theorem number.

Fields
------
* Tensors are over ``Q`` for exact certificates and over ``C`` for CVZ / SDW /
  Botero et al. / Vrana-Zuiddam / ALP spectral-point statements.  The support
  functional evaluation theorem is also proved over arbitrary fields containing
  the coefficients by a field-comparison argument.
* A bipartition of ``[k]`` is an unordered pair ``{S, S^c}``; canonical masks
  carry bit 0.
* A tensor is *flat* when every nontrivial bipartition marginal has all
  nonzero eigenvalues equal to ``1/r_b`` where ``r_b`` is its flattening rank.
* A tensor is *maximal-rank flat* when additionally ``r_b = min(dim V_S,
  dim V_{S^c})`` for every nontrivial cut ``b``.
* The *upper* and *lower* quantum functionals are CVZ Definition 3.3 / 3.16.
  The *noncrossing* (laminar) distributions are CVZ Definition 3.14: a family
  of bipartitions is pairwise noncrossing iff any two are nested up to
  complement.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, permutations, product
from math import factorial, gcd
from typing import Dict, Iterable, List, Sequence, Tuple

F = Fraction
Tensor = Dict[Tuple[int, ...], Fraction]
Matrix = List[List[object]]


# ---------------------------------------------------------------------------
# Exact linear algebra and flat profiles
# ---------------------------------------------------------------------------


def zeros(m: int, n: int) -> List[List[Fraction]]:
    return [[F(0) for _ in range(n)] for _ in range(m)]


def mat_transpose(A):
    return [list(row) for row in zip(*A)]


def mat_mul(A, B):
    m, k, n = len(A), len(B), len(B[0])
    C = [[0 for _ in range(n)] for _ in range(m)]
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


def mat_trace(A):
    return sum((A[i][i] for i in range(len(A))), 0)


def rank_int(M: Sequence[Sequence[int]]) -> int:
    """Exact rank over Q for an integer matrix (fraction-free elimination)."""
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
            if fac != 0:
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


def rank_rational(M: Sequence[Sequence[object]]) -> int:
    R = [[F(x) for x in row] for row in M]
    if not R or not R[0]:
        return 0
    m, n = len(R), len(R[0])
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, m):
            if R[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        R[r], R[piv] = R[piv], R[r]
        pv = R[r][c]
        R[r] = [x / pv for x in R[r]]
        for i in range(m):
            if i != r and R[i][c] != 0:
                fac = R[i][c]
                R[i] = [R[i][j] - fac * R[r][j] for j in range(n)]
        r += 1
        if r == m:
            break
    return r


def charpoly_fraction(A: Sequence[Sequence[object]]) -> List[Fraction]:
    """Monic characteristic polynomial (Faddeev-LeVerrier)."""
    n = len(A)
    if n == 0:
        return [F(1)]
    M = [[F(x) for x in row] for row in A]
    B = [[F(1) if i == j else F(0) for j in range(n)] for i in range(n)]
    coeffs: List[Fraction] = []
    for k in range(1, n + 1):
        AB = mat_mul(M, B)
        ck = -F(mat_trace(AB)) / F(k)
        coeffs.append(ck)
        B = [[AB[i][j] + (ck if i == j else F(0)) for j in range(n)]
             for i in range(n)]
    return [F(1)] + coeffs


def scalar_identity_coefficient(G) -> object:
    n = len(G)
    if n == 0:
        return None
    c = G[0][0]
    for i in range(n):
        for j in range(n):
            want = c if i == j else 0
            if G[i][j] != want:
                return None
    return c


def mixed_index(coords: Sequence[int], dims: Sequence[int]) -> int:
    v = 0
    for c, d in zip(coords, dims):
        v = v * d + c
    return v


def decode_mixed(x: int, dims: Sequence[int]) -> Tuple[int, ...]:
    coords = [0] * len(dims)
    for i in range(len(dims) - 1, -1, -1):
        coords[i] = x % dims[i]
        x //= dims[i]
    return tuple(coords)


def tensor_norm_sq(T: Tensor) -> Fraction:
    return sum((v * v for v in T.values()), F(0))


def clean_tensor(T: Dict[Tuple[int, ...], object]) -> Tensor:
    return {k: F(v) for k, v in T.items() if v != 0}


def enumerate_unordered_cuts(k: int) -> List[int]:
    """Canonical bipartition masks: bit 0 set, not the full mask."""
    full = (1 << k) - 1
    return [mask for mask in range(1, full) if mask & 1]


def mask_to_tuple(mask: int, k: int) -> Tuple[int, ...]:
    return tuple(i for i in range(k) if (mask >> i) & 1)


def cut_tuple(cut: Sequence[int]) -> Tuple[int, ...]:
    return tuple(sorted(cut))


def _side_dims(dims: Sequence[int], cut: Sequence[int]):
    comp = tuple(i for i in range(len(dims)) if i not in cut)
    sd = 1
    for i in cut:
        sd *= dims[i]
    cd = 1
    for i in comp:
        cd *= dims[i]
    return comp, sd, cd


def flattening_data(T: Tensor, dims: Sequence[int], cut: Sequence[int]):
    """Return (M, row_side, col_side, row_dim, col_dim) using the smaller side."""
    cut = cut_tuple(cut)
    comp, sd, cd = _side_dims(dims, cut)
    if cd < sd:
        cut, comp = comp, cut
        sd, cd = cd, sd
    M = [[0] * cd for _ in range(sd)]
    for key, val in T.items():
        if val == 0:
            continue
        r = mixed_index([key[a] for a in cut], [dims[a] for a in cut])
        c = mixed_index([key[a] for a in comp], [dims[a] for a in comp])
        M[r][c] += val
    return M, cut, comp, sd, cd


def support_projection_info(T: Tensor, dims: Sequence[int], cut: Sequence[int]):
    """Support-projection sizes and diagonal uniformity on the side ``cut``."""
    cut = cut_tuple(cut)
    sd = 1
    for i in cut:
        sd *= dims[i]
    counts: Dict[int, int] = {}
    diag: Dict[int, Fraction] = {}
    coeff_moduli = {abs(v) for v in T.values() if v != 0}
    for key, val in T.items():
        if val == 0:
            continue
        r = mixed_index([key[a] for a in cut], [dims[a] for a in cut])
        counts[r] = counts.get(r, 0) + 1
        diag[r] = diag.get(r, F(0)) + val * val
    support_size = len(counts)
    uniform_counts = len(set(counts.values())) <= 1 if counts else False
    uniform_diag = len({v for v in diag.values()}) <= 1 if diag else False
    return {
        "cut": list(cut),
        "side_dim": sd,
        "support_projection_size": support_size,
        "uniform_projection_counts": bool(uniform_counts),
        "uniform_diagonal": bool(uniform_diag),
        "coeff_moduli": sorted(str(x) for x in coeff_moduli),
        "projection_counts": {str(k): counts[k] for k in sorted(counts)},
    }


def cut_summary_full(T: Tensor, dims: Sequence[int], cut: Sequence[int],
                     charpoly_max: int = 8) -> dict:
    cut = cut_tuple(cut)
    comp, side_dim, comp_dim = _side_dims(dims, cut)
    M, row_side, col_side, rd, cd = flattening_data(T, dims, cut)
    rank = rank_int(M) if all(isinstance(x, int) for row in M for x in row) else rank_rational(M)
    G = mat_mul(M, mat_transpose(M))
    tr = mat_trace(G)
    norm2 = tensor_norm_sq(T)
    flat = True
    if rank:
        G2 = mat_mul(G, G)
        flat = all(rank * G2[i][j] == tr * G[i][j]
                   for i in range(rd) for j in range(rd))
    norm_eig = None
    if flat and rank:
        norm_eig = F(tr, rank * norm2) if norm2 else None
    charpoly = None
    if flat and rank and rd <= charpoly_max and norm2:
        Gn = [[F(G[i][j]) / norm2 for j in range(rd)] for i in range(rd)]
        charpoly = [str(c) for c in charpoly_fraction(Gn)]
    support_info = support_projection_info(T, dims, cut)
    return {
        "cut": list(cut),
        "side_dim": side_dim,
        "complement_dim": comp_dim,
        "rank": rank,
        "flat": bool(flat),
        "trace": str(tr),
        "norm_sq": str(norm2),
        "normalized_eigenvalue": None if norm_eig is None else str(norm_eig),
        "zero_multiplicity_on_side": side_dim - rank,
        "normalized_charpoly": charpoly,
        "support_projection_size": support_info["support_projection_size"],
        "support_uniform": bool(support_info["uniform_projection_counts"]
                                and support_info["uniform_diagonal"]),
        "min_side_dim": min(side_dim, comp_dim),
        "maximal_rank": bool(rank == min(side_dim, comp_dim)),
    }


def balanced_certificate(T: Tensor, dims: Sequence[int]) -> dict:
    norm2 = tensor_norm_sq(T)
    parties = []
    balanced = True
    for i, d in enumerate(dims):
        M, _, _, _, _ = flattening_data(T, dims, (i,))
        G = mat_mul(M, mat_transpose(M))
        c = scalar_identity_coefficient(G)
        ok = (c is not None) and (F(c) == norm2 / F(d))
        balanced = balanced and bool(ok)
        parties.append({
            "party": i,
            "dim": d,
            "gram_scalar": None if c is None else str(c),
            "expected_norm_sq_over_dim": str(norm2 / F(d)),
            "is_scalar_identity": bool(ok),
        })
    return {"dims": list(dims), "norm_sq": str(norm2),
            "balanced": bool(balanced), "parties": parties}


def complete_profile(T: Tensor, dims: Sequence[int], charpoly_max: int = 8) -> dict:
    k = len(dims)
    ordered = []
    for mask in range(1, (1 << k) - 1):
        cut = mask_to_tuple(mask, k)
        s = cut_summary_full(T, dims, cut, charpoly_max=charpoly_max)
        s["mask"] = mask
        ordered.append(s)
    by_cut = {tuple(s["cut"]): s for s in ordered}
    cross_ok = True
    for s in ordered:
        comp = tuple(i for i in range(k) if i not in tuple(s["cut"]))
        cs = by_cut[comp]
        if (s["rank"] != cs["rank"] or s["flat"] != cs["flat"]
                or s["normalized_eigenvalue"] != cs["normalized_eigenvalue"]):
            cross_ok = False
    unordered = []
    for mask in enumerate_unordered_cuts(k):
        cut = mask_to_tuple(mask, k)
        s = dict(by_cut[cut])
        s["mask"] = mask
        unordered.append(s)
    return {
        "dims": list(dims),
        "norm_sq": str(tensor_norm_sq(T)),
        "support_size": len([v for v in T.values() if v != 0]),
        "ordered_cuts": ordered,
        "unordered_bipartitions": unordered,
        "complement_consistency": bool(cross_ok),
        "all_flat": bool(all(s["flat"] for s in unordered)),
        "all_maximal_rank": bool(all(s["maximal_rank"] for s in unordered)),
        "all_support_uniform": bool(all(s["support_uniform"] for s in unordered)),
        "balanced_certificate": balanced_certificate(T, dims),
    }


def profile_signature(profile: dict):
    return [(tuple(s["cut"]), s["rank"], s["flat"], s["normalized_eigenvalue"])
            for s in profile["unordered_bipartitions"]]


def pair_profile(nameA: str, TA: Tensor, dA, nameB: str, TB: Tensor, dB,
                 charpoly_max: int = 8) -> dict:
    pA = complete_profile(TA, dA, charpoly_max=charpoly_max)
    pB = complete_profile(TB, dB, charpoly_max=charpoly_max)
    sigA = profile_signature(pA)
    sigB = profile_signature(pB)
    ranks_match = all(a[1] == b[1] for a, b in zip(sigA, sigB))
    flat_match = all(a[2] == b[2] for a, b in zip(sigA, sigB))
    eig_match = all(a[3] == b[3] for a, b in zip(sigA, sigB))
    charpolys_match = True
    charpoly_entries = 0
    for a, b in zip(pA["unordered_bipartitions"], pB["unordered_bipartitions"]):
        ca, cb = a["normalized_charpoly"], b["normalized_charpoly"]
        if ca is not None or cb is not None:
            charpoly_entries += 1
            if ca != cb:
                charpolys_match = False
    return {
        "pair": f"{nameA}_vs_{nameB}",
        "dims": list(dA),
        "dims_match": list(dA) == list(dB),
        "norm_sq_A": pA["norm_sq"],
        "norm_sq_B": pB["norm_sq"],
        "profile_equal": bool(sigA == sigB),
        "ranks_match": bool(ranks_match),
        "flat_match": bool(flat_match),
        "normalized_eigenvalues_match": bool(eig_match),
        "charpolys_match": bool(charpolys_match),
        "charpoly_entries_compared": charpoly_entries,
        "A_all_flat": pA["all_flat"],
        "B_all_flat": pB["all_flat"],
        "A_all_maximal_rank": pA["all_maximal_rank"],
        "B_all_maximal_rank": pB["all_maximal_rank"],
        "A_all_support_uniform": pA["all_support_uniform"],
        "B_all_support_uniform": pB["all_support_uniform"],
        "A_balanced": pA["balanced_certificate"]["balanced"],
        "B_balanced": pB["balanced_certificate"]["balanced"],
        "A_profile": pA,
        "B_profile": pB,
        "ok": bool(
            list(dA) == list(dB) and sigA == sigB
            and pA["complement_consistency"] and pB["complement_consistency"]
            and pA["all_flat"] and pB["all_flat"]
            and charpolys_match
            and pA["balanced_certificate"]["balanced"]
            and pB["balanced_certificate"]["balanced"]
        ),
    }


# ---------------------------------------------------------------------------
# Tensor zoo
# ---------------------------------------------------------------------------


def unit_tensor(r: int, k: int):
    T = {(i,) * k: F(1) for i in range(r)}
    return T, tuple([r] * k)


def delta3(d: int):
    return {(i, i, i): F(1) for i in range(d)}, (d, d, d)


def delta4(d: int):
    return {(i, i, i, i): F(1) for i in range(d)}, (d, d, d, d)


def matrix_mult_tensor(n: int, m: int, p: int):
    T = {}
    for i in range(n):
        for j in range(m):
            for k in range(p):
                key = (i * m + j, j * p + k, k * n + i)
                T[key] = T.get(key, F(0)) + F(1)
    return T, (n * m, m * p, p * n)


def group_abelian_z4():
    n = 4
    mul = [[(i + j) % n for j in range(n)] for i in range(n)]
    inv = [(-i) % n for i in range(n)]
    return mul, inv, n


def group_z2z2():
    elems = [0, 1, 2, 3]
    mul = [[a ^ b for b in elems] for a in elems]
    inv = [a for a in elems]
    return mul, inv, 4


def group_d4():
    # index = s*4 + r with s in {0,1}, element a^r b^s, b a b = a^{-1}
    def mul_one(x, y):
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
    # units 0=1, 1=i, 2=j, 3=k with i^2=j^2=k^2=ijk=-1
    # represent element as sign in {+1,-1} and unit in {0,1,2,3}; index = (0 if +1 else 1)*4 + u
    table = {}
    for u in range(4):
        table[(0, u)] = (0, u)
        table[(u, 0)] = (0, u)
    table[(1, 1)] = (1, 0)
    table[(2, 2)] = (1, 0)
    table[(3, 3)] = (1, 0)
    table[(1, 2)] = (0, 3)
    table[(2, 1)] = (1, 3)
    table[(2, 3)] = (0, 1)
    table[(3, 2)] = (1, 1)
    table[(3, 1)] = (0, 2)
    table[(1, 3)] = (1, 2)

    def mul_one(x, y):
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


def verify_group_axioms(mul, inv) -> dict:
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
            "inverse_ok": bool(inv_ok), "identity_ok": ident is not None,
            "ok": bool(assoc and inv_ok and ident is not None)}


def group_tensor(mul, inv) -> Tuple[Tensor, Tuple[int, int, int, int]]:
    n = len(mul)
    T = {}
    for a in range(n):
        for b in range(n):
            for c in range(n):
                d = inv[mul[mul[a][b]][c]]
                T[(a, b, c, d)] = F(1)
    return T, (n, n, n, n)


def gf4_mul(x: int, y: int) -> int:
    res = 0
    for i in range(2):
        if (y >> i) & 1:
            res ^= x << i
    if res & 4:
        res ^= 0b111
    return res & 3


def oa44_tensor(phases: Dict[Tuple[int, int], int]):
    """T = sum_{i,j in GF(4)} alpha_{i,j} |i,j,i+j,i+omega j>."""
    T: Dict[Tuple[int, int, int, int], int] = {}
    for i in range(4):
        for j in range(4):
            k = i ^ j
            l = i ^ gf4_mul(2, j)
            coeff = phases.get((i, j), 1)
            T[(i, j, k, l)] = T.get((i, j, k, l), 0) + coeff
    return clean_tensor(T), (4, 4, 4, 4)


def T1_m(m: int):
    """T1_m = M_2(A1,B,C) (x) Bell(A2,D1) (x) ... (x) Bell(A_{m+1},D_m),
    grouping A = A1 (x) ... (x) A_{m+1}."""
    dims = (4 * (2 ** m), 4, 4) + tuple([2] * m)
    T: Tensor = {}
    for i, j, k in product([0, 1], repeat=3):
        for qs in product([0, 1], repeat=m):
            a = mixed_index((i, j) + qs, (2,) * (m + 2))
            b = mixed_index((j, k), (2, 2))
            c = mixed_index((k, i), (2, 2))
            T[(a, b, c) + qs] = F(1)
    return T, dims


def T2_m(m: int):
    """T2_m = Delta_4(A1,B,C) (x) Bell(A2,D1) (x) ... (x) Bell(A_{m+1},D_m)."""
    dims = (4 * (2 ** m), 4, 4) + tuple([2] * m)
    T: Tensor = {}
    for i in range(4):
        for qs in product([0, 1], repeat=m):
            a = mixed_index((i,) + qs, (4,) + (2,) * m)
            T[(a, i, i) + qs] = F(1)
    return T, dims


# ---------------------------------------------------------------------------
# Q(sqrt(2), i) arithmetic and the D4/Q8 Fourier unitary (adapted from the
# Round-17 regular lane construction; exact, self-contained, no import).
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
            return (p[0] * q[0] + 2 * p[1] * q[1], p[0] * q[1] + p[1] * q[0])

        def add2(p, q):
            return (p[0] + q[0], p[1] + q[1])

        def sub2(p, q):
            return (p[0] - q[0], p[1] - q[1])

        x, y = (self.a, self.b), (self.c, self.d)
        z, w = (o.a, o.b), (o.c, o.d)
        re = sub2(mul2(x, z), mul2(y, w))
        im = add2(mul2(x, w), mul2(y, z))
        return QSI(re[0], re[1], im[0], im[1])

    def conj(self):
        return QSI(self.a, self.b, -self.c, -self.d)

    def __eq__(self, o):
        if not isinstance(o, QSI):
            o = QSI(o)
        return (self.a, self.b, self.c, self.d) == (o.a, o.b, o.c, o.d)

    def __hash__(self):
        return hash((self.a, self.b, self.c, self.d))

    def __repr__(self):
        return f"QSI({self.a},{self.b},{self.c},{self.d})"


QSI_ZERO = QSI(0)
QSI_ONE = QSI(1)
QSI_MONE = QSI(-1)
QSI_I = QSI(0, 0, 1, 0)
QSI_HALF2 = QSI(0, F(1, 4))


def qsi_str(x: QSI) -> str:
    return f"{x.a}+{x.b}*sqrt2+({x.c}+{x.d}*sqrt2)i"


def qsi_matmul(A, B):
    n, k, m = len(A), len(B), len(B[0])
    out = [[QSI_ZERO for _ in range(m)] for _ in range(n)]
    for i in range(n):
        for t in range(k):
            a = A[i][t]
            if a == QSI_ZERO:
                continue
            for j in range(m):
                if B[t][j] != QSI_ZERO:
                    out[i][j] = out[i][j] + a * B[t][j]
    return out


def qsi_dag(A):
    return [[A[j][i].conj() for j in range(len(A))] for i in range(len(A[0]))]


def qsi_is_unitary(U) -> bool:
    n = len(U)
    P = qsi_matmul(qsi_dag(U), U)
    return all(P[i][j] == QSI(1 if i == j else 0)
               for i in range(n) for j in range(n))


def qsi_apply_tensor(T: Dict[Tuple[int, ...], QSI], Gs) -> Dict[Tuple[int, ...], QSI]:
    def apply_leg(entries, leg, G):
        out: Dict[Tuple[int, ...], QSI] = {}
        for key, val in entries.items():
            old = key[leg]
            for a in range(len(G)):
                w = G[a][old]
                if w == QSI_ZERO:
                    continue
                nk = key[:leg] + (a,) + key[leg + 1:]
                out[nk] = out.get(nk, QSI_ZERO) + val * w
        return {k: v for k, v in out.items() if v != QSI_ZERO}

    cur = dict(T)
    for leg in range(len(Gs)):
        cur = apply_leg(cur, leg, Gs[leg])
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
            U[ci][gi] = QSI_HALF2 * QSI((eps ** r) * (eta ** s))
    for gi, (r, s) in enumerate(elems):
        M = _d4_two_dim_rep(r, s)
        for a in range(2):
            for b in range(2):
                U[4 + 2 * a + b][gi] = QSI(F(1, 2)) * M[a][b]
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

    U = [[QSI_ZERO for _ in range(8)] for _ in range(8)]
    for ci, (a, b) in enumerate(chars):
        for gi, (sg, u) in enumerate(elems):
            U[ci][gi] = QSI_HALF2 * QSI(chi(a, b, u))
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


def qsi_matrix_rows(U):
    return [[qsi_str(x) for x in row] for row in U]


# ---------------------------------------------------------------------------
# Young isotypic projections (exact, S_n character formula) for U_2^4
# ---------------------------------------------------------------------------

CHAR_TABLE = {
    (4,):      {(1, 1, 1, 1): 1, (2, 1, 1): 1, (2, 2): 1, (3, 1): 1, (4,): 1},
    (3, 1):    {(1, 1, 1, 1): 3, (2, 1, 1): 1, (2, 2): -1, (3, 1): 0, (4,): -1},
    (2, 2):    {(1, 1, 1, 1): 2, (2, 1, 1): 0, (2, 2): 2, (3, 1): -1, (4,): 0},
    (2, 1, 1): {(1, 1, 1, 1): 3, (2, 1, 1): -1, (2, 2): -1, (3, 1): 0, (4,): 1},
    (1, 1, 1, 1): {(1, 1, 1, 1): 1, (2, 1, 1): -1, (2, 2): 1, (3, 1): 1, (4,): -1},
}
SPECHT_DIM = {(4,): 1, (3, 1): 3, (2, 2): 2, (2, 1, 1): 3, (1, 1, 1, 1): 1}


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


def build_projector_cols(lam: Tuple[int, ...], D: int, n: int):
    """Sparse columns of P_lam on (C^D)^{otimes n} via the character formula."""
    perms = list(permutations(range(n)))
    invs = []
    for p in perms:
        inv = [0] * n
        for i, x in enumerate(p):
            inv[x] = i
        invs.append(tuple(inv))
    fac = F(SPECHT_DIM[lam], factorial(n))
    cols = [dict() for _ in range(D ** n)]

    def to_flat(t):
        v = 0
        for x in t:
            v = v * D + x
        return v

    for x in range(D ** n):
        t = decode_mixed(x, [D] * n)
        col: Dict[int, Fraction] = {}
        for p, inv in zip(perms, invs):
            chi = CHAR_TABLE[lam][cycle_type(p)]
            if chi == 0:
                continue
            tgt = tuple(t[inv[i]] for i in range(n))
            f = to_flat(tgt)
            col[f] = col.get(f, F(0)) + fac * chi
        cols[x] = {k: v for k, v in col.items() if v != 0}
    return cols


def projector_diagnostics(cols, D: int, n: int) -> dict:
    # idempotence and trace
    idem = True
    for x in range(D ** n):
        out: Dict[int, Fraction] = {}
        for y, c in cols[x].items():
            for z, c2 in cols[y].items():
                out[z] = out.get(z, F(0)) + c * c2
        out = {k: v for k, v in out.items() if v != 0}
        if out != cols[x]:
            idem = False
            break
    trace = sum((cols[x].get(x, F(0)) for x in range(D ** n)), F(0))
    nnz = sum(len(c) for c in cols)
    return {"idempotent": bool(idem), "trace": str(trace), "nnz": nnz}


class CutDecomp:
    """Bijection between full basis labels and (cut side, complement) labels."""

    def __init__(self, dims: Sequence[int], cut: Sequence[int]):
        self.dims = list(dims)
        self.k = len(dims)
        self.cut = cut_tuple(cut)
        self.comp = tuple(i for i in range(self.k) if i not in self.cut)
        self.D_S = 1
        for i in self.cut:
            self.D_S *= dims[i]
        self.D_C = 1
        for i in self.comp:
            self.D_C *= dims[i]
        self.total = self.D_S * self.D_C
        self.decomp = {}
        self.compose = {}
        for f in range(self.total):
            coords = decode_mixed(f, self.dims)
            s = mixed_index([coords[i] for i in self.cut],
                            [dims[i] for i in self.cut])
            c = mixed_index([coords[i] for i in self.comp],
                            [dims[i] for i in self.comp])
            self.decomp[f] = (s, c)
            self.compose[(s, c)] = f


def _to_flat_s(s_tuple, D_S, n):
    v = 0
    for x in s_tuple:
        v = v * D_S + x
    return v


def _decode_flat_s(x, D_S, n):
    t = [0] * n
    for i in range(n - 1, -1, -1):
        t[i] = x % D_S
        x //= D_S
    return tuple(t)


def apply_projector_on_cut(vec, cd: CutDecomp, cols, n: int):
    D_S, D_C = cd.D_S, cd.D_C
    groups: Dict[tuple, Dict[int, Fraction]] = {}
    for key, val in vec.items():
        s_flat = _to_flat_s(tuple(cd.decomp[f][0] for f in key), D_S, n)
        c_tuple = tuple(cd.decomp[f][1] for f in key)
        g = groups.setdefault(c_tuple, {})
        g[s_flat] = g.get(s_flat, F(0)) + val
    out: Dict[tuple, Fraction] = {}
    for c_tuple, slist in groups.items():
        acc: Dict[int, Fraction] = {}
        for s_flat, val in slist.items():
            for sp, c2 in cols[s_flat].items():
                acc[sp] = acc.get(sp, F(0)) + val * c2
        for sp, val in acc.items():
            if val == 0:
                continue
            s_tuple = _decode_flat_s(sp, D_S, n)
            key = tuple(cd.compose[(s_tuple[r], c_tuple[r])] for r in range(n))
            out[key] = out.get(key, F(0)) + val
    return {k: v for k, v in out.items() if v != 0}


def apply_global_symmetrizer(vec, n: int):
    perms = list(permutations(range(n)))
    invs = []
    for p in perms:
        inv = [0] * n
        for i, x in enumerate(p):
            inv[x] = i
        invs.append(tuple(inv))
    fac = F(1, factorial(n))
    out: Dict[tuple, Fraction] = {}
    for key, val in vec.items():
        for inv in invs:
            nk = tuple(key[inv[i]] for i in range(n))
            out[nk] = out.get(nk, F(0)) + val * fac
    return {k: v for k, v in out.items() if v != 0}


def tensor_power_vec(T: Tensor, dims: Sequence[int], n: int):
    support = sorted(T.items())
    vec: Dict[tuple, Fraction] = {}
    for choices in product(support, repeat=n):
        key = tuple(mixed_index(k, dims) for k, _ in choices)
        val = F(1)
        for _, coeff in choices:
            val *= coeff
        vec[key] = vec.get(key, F(0)) + val
    return {k: v for k, v in vec.items() if v != 0}


# ---------------------------------------------------------------------------
# Grouping, direct sums, tensor products, local maps
# ---------------------------------------------------------------------------


def merge_parties(T: Tensor, dims: Sequence[int],
                  blocks: Sequence[Sequence[int]]):
    """Group parties into blocks; returns (merged_tensor, block_dims)."""
    block_dims = []
    for block in blocks:
        d = 1
        for i in block:
            d *= dims[i]
        block_dims.append(d)
    out: Tensor = {}
    for key, val in T.items():
        if val == 0:
            continue
        nk = tuple(
            mixed_index([key[i] for i in block], [dims[i] for i in block])
            for block in blocks
        )
        out[nk] = out.get(nk, F(0)) + val
    return out, tuple(block_dims)


def all_three_block_groupings_4():
    """All six groupings of four parties into three blocks (one pair merged)."""
    out = []
    for i, j in combinations(range(4), 2):
        pair = (i, j)
        rest = [k for k in range(4) if k not in pair]
        blocks = [pair, (rest[0],), (rest[1],)]
        out.append({"name": f"merge_{i}{j}", "blocks": [list(b) for b in blocks]})
    return out


def tensor_product(T: Tensor, dims: Sequence[int], S: Tensor,
                   dimsS: Sequence[int]):
    out: Tensor = {}
    for k1, v1 in T.items():
        for k2, v2 in S.items():
            key = tuple(k1[i] * dimsS[i] + k2[i] for i in range(len(dims)))
            out[key] = out.get(key, F(0)) + v1 * v2
    return out, tuple(dims[i] * dimsS[i] for i in range(len(dims)))


def direct_sum_tensor(T: Tensor, dims: Sequence[int], S: Tensor,
                      dimsS: Sequence[int]):
    """Strassen direct sum in blocks of (V_i direct sum V_i')."""
    outDims = tuple(dims[i] + dimsS[i] for i in range(len(dims)))
    out: Tensor = {}
    for key, val in T.items():
        out[key] = out.get(key, F(0)) + val
    for key, val in S.items():
        nk = tuple(key[i] + dims[i] for i in range(len(dims)))
        out[nk] = out.get(nk, F(0)) + val
    return out, outDims


def apply_local_maps(T: Tensor, dims: Sequence[int], maps):
    """Apply local linear maps maps[i] of shape (out_dim, in_dim)."""
    out_dims = [len(M) for M in maps]
    out: Tensor = {}
    for oi in product(*[range(d) for d in out_dims]):
        val = F(0)
        for key, tval in T.items():
            w = F(1)
            for leg in range(len(dims)):
                w *= maps[leg][oi[leg]][key[leg]]
                if w == 0:
                    break
            if w:
                val += w * tval
        if val:
            out[tuple(oi)] = val
    return out, tuple(out_dims)


# ---------------------------------------------------------------------------
# Rank / exponent helpers (ranks are powers of two in the declared catalogue)
# ---------------------------------------------------------------------------


def is_power_of_two(r: int) -> bool:
    return r > 0 and (r & (r - 1)) == 0


def log2_int(r: int) -> int:
    if not is_power_of_two(r):
        raise ValueError(f"rank {r} is not a power of two")
    return r.bit_length() - 1


def rational_theta_grid_4():
    """Deterministic rational theta samples on the 7 bipartitions of [4].

    Canonical masks (bit 0 set): 1=A, 3=AB, 5=AC, 7=ABC(D), 9=AD(BC),
    11=ABD(C), 13=ACD(B).
    """
    cuts = enumerate_unordered_cuts(4)
    out = []
    out.append({"name": "uniform7",
                "theta": {str(m): F(1, 7) for m in cuts}})
    out.append({"name": "uniform_crossing_pairs",
                "theta": {"3": F(1, 3), "5": F(1, 3), "9": F(1, 3)}})
    out.append({"name": "laminar_A_AB_ABC_ABD",
                "theta": {"1": F(1, 4), "3": F(1, 4),
                          "7": F(1, 4), "11": F(1, 4)}})
    out.append({"name": "single_AB",
                "theta": {"3": F(1)}})
    out.append({"name": "crossing_AC_AD",
                "theta": {"5": F(1, 2), "9": F(1, 2)}})
    out.append({"name": "singleton_uniform",
                "theta": {"1": F(1, 4), "7": F(1, 4),
                          "11": F(1, 4), "13": F(1, 4)}})
    return out


def theta_grid_3():
    return [
        {"name": "uniform", "theta": ["1/3", "1/3", "1/3"]},
        {"name": "vertex0", "theta": ["1", "0", "0"]},
        {"name": "vertex1", "theta": ["0", "1", "0"]},
        {"name": "vertex2", "theta": ["0", "0", "1"]},
        {"name": "edge01", "theta": ["1/2", "1/2", "0"]},
        {"name": "edge02", "theta": ["1/2", "0", "1/2"]},
        {"name": "edge12", "theta": ["0", "1/2", "1/2"]},
        {"name": "quarter", "theta": ["1/4", "3/4", "0"]},
        {"name": "skew", "theta": ["1/4", "1/4", "1/2"]},
    ]


def exponent_value_str(exp: Fraction) -> str:
    return f"2^({exp})"


def quantum_exponents_for_theta(profile: dict, theta_by_mask: dict):
    """Exponent sum_b theta_b log2 r_b on unordered bipartitions."""
    exp = F(0)
    terms = {}
    for s in profile["unordered_bipartitions"]:
        mask = s["mask"]
        w = theta_by_mask.get(str(mask), theta_by_mask.get(mask, F(0)))
        if w == 0:
            continue
        r = s["rank"]
        if not is_power_of_two(r):
            return None
        l2 = log2_int(r)
        terms[str(mask)] = {"theta": str(w), "rank": r, "log2_rank": l2}
        exp += w * l2
    return {"exponent": str(exp), "value": exponent_value_str(exp),
            "terms": terms}


def theta_float_free(theta):
    return {str(k): str(F(v)) for k, v in theta.items()}


def exponent_value_str(exp: Fraction) -> str:
    return f"2^({exp})"


# ---------------------------------------------------------------------------
# Row-space adapted bases: exact upper bounds for support functionals
# ---------------------------------------------------------------------------


def flatten_mode_matrix(T: Tensor, dims: Sequence[int], mode: int):
    d = dims[mode]
    rest = [i for i in range(len(dims)) if i != mode]
    cd = 1
    for i in rest:
        cd *= dims[i]
    M = [[0] * cd for _ in range(d)]
    for key, val in T.items():
        if val == 0:
            continue
        c = mixed_index([key[i] for i in rest], [dims[i] for i in rest])
        M[key[mode]][c] += val
    return M


def row_adaptation_matrix(M, d: int, c: int):
    """Fraction-free row operations P on the d rows of M (d x c) with P M.

    Returns ``(P, rank, nonzero_rows, PM)`` where ``P`` is integer
    invertible and ``PM`` has at most ``rank`` nonzero rows.
    """
    A = [[int(x) for x in row] for row in M]
    P = [[1 if i == j else 0 for j in range(d)] for i in range(d)]
    r = 0
    for col in range(c):
        piv = None
        for i in range(r, d):
            if A[i][col] != 0:
                piv = i
                break
        if piv is None:
            continue
        if piv != r:
            A[r], A[piv] = A[piv], A[r]
            P[r], P[piv] = P[piv], P[r]
        pv = A[r][col]
        for i in range(r + 1, d):
            fac = A[i][col]
            if fac != 0:
                A[i] = [pv * A[i][j] - fac * A[r][j] for j in range(c)]
                P[i] = [pv * P[i][j] - fac * P[r][j] for j in range(d)]
                g = 0
                for x in A[i]:
                    g = gcd(g, abs(x))
                for x in P[i]:
                    g = gcd(g, abs(x))
                if g > 1:
                    A[i] = [x // g for x in A[i]]
                    P[i] = [x // g for x in P[i]]
        r += 1
        if r == d:
            break
    nonzero_rows = sum(1 for row in A if any(x != 0 for x in row))
    return P, r, nonzero_rows, A


def apply_maps_sparse(T: Tensor, maps):
    cur = dict(T)
    out_dims = []
    for leg, M in enumerate(maps):
        d_out = len(M)
        out_dims.append(d_out)
        out: Dict[Tuple[int, ...], Fraction] = {}
        for key, val in cur.items():
            old = key[leg]
            for o in range(d_out):
                w = M[o][old]
                if w:
                    nk = key[:leg] + (o,) + key[leg + 1:]
                    out[nk] = out.get(nk, F(0)) + val * F(w)
        cur = {k: v for k, v in out.items() if v != 0}
    return cur, tuple(out_dims)


def support_functional_basis_certificate(T: Tensor, dims: Sequence[int],
                                         singleton_ranks: Sequence[int],
                                         theta_list: Sequence[Sequence[Fraction]]):
    """Explicit rational basis whose support projection sizes are <= ranks."""
    k = len(dims)
    maps = []
    mode_info = []
    for mode in range(k):
        M = flatten_mode_matrix(T, dims, mode)
        d = dims[mode]
        c = len(M[0]) if d else 0
        rank = rank_int(M)
        identity_used = (rank == d)
        if identity_used:
            P = [[1 if i == j else 0 for j in range(d)] for i in range(d)]
            normalized_rows = d
        else:
            P, r, nz, PM = row_adaptation_matrix(M, d, c)
            normalized_rows = nz
        p_rank = rank_int(P)
        maps.append(P)
        mode_info.append({
            "mode": mode,
            "dim": d,
            "flattening_rank": rank,
            "identity_used": bool(identity_used),
            "P_rank": p_rank,
            "P_invertible": bool(p_rank == d),
            "nonzero_rows_after_P": normalized_rows,
            "rank_equals_singleton_rank": bool(rank == int(singleton_ranks[mode])),
        })
    Tnew, _ = apply_maps_sparse(T, maps)
    sizes = []
    for mode in range(k):
        labels = {key[mode] for key in Tnew}
        sizes.append(len(labels))
    exp_rows = []
    all_ok = True
    for theta in theta_list:
        lower = F(0)
        upper = F(0)
        ok = True
        for mode in range(k):
            r = int(singleton_ranks[mode])
            s = sizes[mode]
            if not is_power_of_two(r) or not is_power_of_two(s):
                ok = False
                break
            lower += F(theta[mode]) * log2_int(r)
            upper += F(theta[mode]) * log2_int(s)
        all_ok = all_ok and ok and (upper <= lower)
        exp_rows.append({
            "theta": [str(x) for x in theta],
            "lower_quantum_exponent": str(lower),
            "adapted_basis_support_exponent": str(upper),
            "upper_le_lower": bool(upper <= lower),
            "ok": bool(ok),
        })
    return {
        "modes": mode_info,
        "adapted_support_projection_sizes": sizes,
        "singleton_ranks": [int(x) for x in singleton_ranks],
        "support_sizes_le_ranks": bool(all(sizes[i] <= int(singleton_ranks[i])
                                           for i in range(k))),
        "exponent_rows": exp_rows,
        "final_support_size": len(Tnew),
        "ok": bool(all(m["P_invertible"] and m["rank_equals_singleton_rank"]
                        for m in mode_info)
                    and all(sizes[i] <= int(singleton_ranks[i]) for i in range(k))
                    and all_ok),
    }
