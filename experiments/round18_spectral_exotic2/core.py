"""Exact core for Round-18 lane ``round18_spectral_exotic2``.

Owned lane paths only.  All arithmetic is exact: Python ``int`` and
:class:`fractions.Fraction`.  No floating point, randomness, wall clock,
third-party library or sibling-lane import occurs anywhere in this lane.

Objects
-------
* ``Tensor = (dims, supp)`` with ``dims`` a tuple of positive ints and
  ``supp`` a dict from index tuples to nonzero exact rational amplitudes.
* Primary slicing schemes: 4-party ``(row, col, fixed) = (0, 1, (2, 3))``;
  3-party ``(row, col, fixed) = (1, 2, (0,))``.
* ``slice_space(T)``: exact rational span of the slice matrices.
* ``maxrank`` (Derksen-Makam Definition 1.3), ``ncrank`` (Fortin-Reutenauer /
  Ivanyos-Qiao-Subrahmanyam / Derksen-Makam), ``commutator_dim``,
  ``k111_dim`` (Landsberg Definition 7.3 / Theorem 7.4), Koszul flattening
  ranks (Landsberg-Ottaviani; Landsberg Section 2.4.1), Cayley
  hyperdeterminant on 2x2x2 tensors, column-matroid basis count.

All finite computations are capped in ``sections.CAPS`` and certify finite
facts only.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product
from typing import Dict, List, Optional, Sequence, Tuple

F = Fraction
Matrix = List[List[F]]
Tensor = Tuple[Tuple[int, ...], Dict[Tuple[int, ...], F]]

CANONICAL_MASKS_3 = (1, 3, 5)
ALL_MASKS_3 = (1, 2, 3, 4, 5, 6, 7)
CANONICAL_MASKS_4 = (1, 3, 5, 7, 9, 11, 13)


# ---------------------------------------------------------------------------
# exact rational linear algebra
# ---------------------------------------------------------------------------


def zeros(m: int, n: int) -> Matrix:
    return [[F(0)] * n for _ in range(m)]


def eye(n: int) -> Matrix:
    return [[F(1) if i == j else F(0) for j in range(n)] for i in range(n)]


def mat_copy(A: Sequence[Sequence[F]]) -> Matrix:
    return [[F(x) for x in row] for row in A]


def mat_mul(A: Sequence[Sequence[F]], B: Sequence[Sequence[F]]) -> Matrix:
    m = len(A)
    k = len(B)
    n = len(B[0]) if B else 0
    C = [[F(0)] * n for _ in range(m)]
    for i in range(m):
        for t in range(k):
            a = A[i][t]
            if a:
                for j in range(n):
                    b = B[t][j]
                    if b:
                        C[i][j] += a * b
    return C


def mat_sub(A: Sequence[Sequence[F]], B: Sequence[Sequence[F]]) -> Matrix:
    return [[A[i][j] - B[i][j] for j in range(len(A[0]))]
            for i in range(len(A))]


def transpose(A: Sequence[Sequence[F]]) -> Matrix:
    if not A:
        return []
    return [[F(A[j][i]) for j in range(len(A))] for i in range(len(A[0]))]


def rref(rows: Sequence[Sequence[F]], ncols: int):
    A = [[F(x) for x in r] for r in rows]
    piv: List[int] = []
    r = 0
    for c in range(ncols):
        p = None
        for i in range(r, len(A)):
            if A[i][c] != 0:
                p = i
                break
        if p is None:
            continue
        A[r], A[p] = A[p], A[r]
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]
        for i in range(len(A)):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [A[i][j] - f * A[r][j] for j in range(ncols)]
        piv.append(c)
        r += 1
        if r == len(A):
            break
    return A[:r], piv


def rank(rows: Sequence[Sequence[F]], ncols: int) -> int:
    if not rows:
        return 0
    red, _ = rref(rows, ncols)
    return len(red)


def nullspace_dim(rows: Sequence[Sequence[F]], ncols: int) -> int:
    red, piv = rref(rows, ncols)
    return ncols - len(piv)


def det(A: Sequence[Sequence[F]]) -> F:
    n = len(A)
    M = mat_copy(A)
    sign = F(1)
    for c in range(n):
        p = None
        for i in range(c, n):
            if M[i][c] != 0:
                p = i
                break
        if p is None:
            return F(0)
        if p != c:
            M[c], M[p] = M[p], M[c]
            sign = -sign
        pv = M[c][c]
        for i in range(c + 1, n):
            if M[i][c] != 0:
                f = M[i][c] / pv
                for j in range(c, n):
                    M[i][j] -= f * M[c][j]
    out = sign
    for i in range(n):
        out *= M[i][i]
    return out


def charpoly(M: Sequence[Sequence[F]]) -> List[F]:
    """Characteristic polynomial over Q, highest coefficient first."""
    n = len(M)
    if n == 0:
        return [F(1)]
    A = mat_copy(M)
    c = [F(1)]
    B = zeros(n, n)
    for k in range(1, n + 1):
        AB = mat_mul(A, B)
        B = [[AB[i][j] + (c[-1] if i == j else F(0)) for j in range(n)]
             for i in range(n)]
        ABk = mat_mul(A, B)
        tr = sum(ABk[i][i] for i in range(n))
        c.append(-tr / k)
    return c


def poly_str(coeffs: Sequence[F]) -> str:
    parts: List[str] = []
    deg = len(coeffs) - 1
    for idx, c in enumerate(coeffs):
        if c == 0:
            continue
        p = deg - idx
        sc = str(c)
        if p == 0:
            parts.append(sc)
        elif p == 1:
            parts.append(("" if c == 1 else sc) + "L")
        else:
            parts.append(("" if c == 1 else sc) + "L^" + str(p))
    if not parts:
        return "0"
    return "+".join(parts).replace("+-", "-")


def mat_kron(A: Sequence[Sequence[F]], B: Sequence[Sequence[F]]) -> Matrix:
    m, n = len(A), len(A[0])
    p, q = len(B), len(B[0])
    C = zeros(m * p, n * q)
    for i in range(m):
        for j in range(n):
            a = A[i][j]
            if a:
                for u in range(p):
                    for v in range(q):
                        b = B[u][v]
                        if b:
                            C[i * p + u][j * q + v] = a * b
    return C


# ---------------------------------------------------------------------------
# exact tensors
# ---------------------------------------------------------------------------


def _g2add(a: int, b: int) -> int:
    return (((a >> 1) ^ (b >> 1)) << 1) | ((a & 1) ^ (b & 1))


def _bits(a: int) -> Tuple[int, int]:
    return ((a >> 1) & 1, a & 1)


def _gf4_mul(x: int, y: int) -> int:
    """GF(4) multiplication with omega^2 = omega + 1."""
    a0, a1 = x & 1, x >> 1
    b0, b1 = y & 1, y >> 1
    c0 = (a0 * b0) ^ (a1 * b1)
    c1 = (a0 * b1) ^ (a1 * b0) ^ (a1 * b1)
    return (c1 << 1) | c0


def tensor_T_trivial() -> Tensor:
    return ((4, 4, 4, 4), {(a, b, _g2add(a, b), _g2add(a, b)): F(1)
                           for a in range(4) for b in range(4)})


def tensor_T_pauli() -> Tensor:
    s: Dict[Tuple[int, ...], F] = {}
    for a in range(4):
        for b in range(4):
            a1, _ = _bits(a)
            _, b2 = _bits(b)
            s[(a, b, _g2add(a, b), _g2add(a, b))] = F(-1 if (a1 * b2) % 2 else 1)
    return ((4, 4, 4, 4), s)


def tensor_K4() -> Tensor:
    s: Dict[Tuple[int, ...], F] = {}
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                for l in (0, 1):
                    s[(2 * i + j, 2 * j + k, 2 * k + l, 2 * l + i)] = F(1)
    return ((4, 4, 4, 4), s)


def tensor_OA(minus: bool = False) -> Tensor:
    s: Dict[Tuple[int, ...], F] = {}
    for i in range(4):
        for j in range(4):
            s[(i, j, i ^ j, _gf4_mul(i, 2) ^ j)] = F(
                -1 if (minus and i == 0 and j == 0) else 1)
    return ((4, 4, 4, 4), s)


def tensor_M2() -> Tensor:
    """M_2 = <2,2,2> grouped multiplication tensor in C^4 x C^4 x C^4."""
    s: Dict[Tuple[int, ...], F] = {}
    for i in (0, 1):
        for j in (0, 1):
            for l in (0, 1):
                s[(2 * i + j, 2 * j + l, 2 * i + l)] = F(1)
    return ((4, 4, 4), s)


def tensor_unit(r: int, k: int, d: int) -> Tensor:
    return (tuple([d] * k), {tuple([j] * k): F(1) for j in range(r)})


def tensor_T_sk() -> Tensor:
    A1 = [[0, 0, 0], [0, 0, 1], [0, -1, 0]]
    A2 = [[0, 0, -1], [0, 0, 0], [1, 0, 0]]
    A3 = [[0, 1, 0], [-1, 0, 0], [0, 0, 0]]
    return tensor_from_slices([A1, A2, A3])


def tensor_S_prime() -> Tensor:
    N1 = [[1, 0, 0], [0, 1, 0], [0, 0, 0]]
    N2 = [[0, 1, 0], [0, 0, 0], [0, 0, 1]]
    N3 = [[0, 0, 0], [0, 0, 1], [1, 0, 0]]
    return tensor_from_slices([N1, N2, N3])


def tensor_W3() -> Tensor:
    return ((2, 2, 2), {(0, 1, 1): F(1), (1, 0, 1): F(1), (1, 1, 0): F(1)})


def tensor_Tx() -> Tensor:
    return ((2, 2, 2), {(0, 0, 0): F(1), (0, 1, 1): F(1)})


def tensor_from_slices(S: Sequence[Sequence[Sequence[int]]]) -> Tensor:
    dA = len(S)
    dB = len(S[0])
    dC = len(S[0][0])
    supp: Dict[Tuple[int, ...], F] = {}
    for a, M in enumerate(S):
        for b in range(dB):
            for c in range(dC):
                if M[b][c]:
                    supp[(a, b, c)] = F(M[b][c])
    return ((dA, dB, dC), supp)


def apply_local_maps(T: Tensor, maps: Sequence[Matrix]) -> Tensor:
    dims, supp = T
    k = len(dims)
    out_dims = tuple(len(maps[p]) for p in range(k))
    out: Dict[Tuple[int, ...], F] = {}
    for jidx in product(*[range(d) for d in out_dims]):
        val = F(0)
        for iidx, amp in supp.items():
            pv = amp
            for p in range(k):
                pv *= maps[p][jidx[p]][iidx[p]]
                if pv == 0:
                    break
            if pv:
                val += pv
        if val != 0:
            out[jidx] = val
    return (out_dims, out)


def kron_tensor(T: Tensor, S: Tensor) -> Tensor:
    d1, s1 = T
    d2, s2 = S
    nd = tuple(a * b for a, b in zip(d1, d2))
    out: Dict[Tuple[int, ...], F] = {}
    for i1, a1 in s1.items():
        for i2, a2 in s2.items():
            idx = tuple(a * bdim + b for a, b, bdim in zip(i1, i2, d2))
            out[idx] = out.get(idx, F(0)) + a1 * a2
    return (nd, out)


def direct_sum_tensor(T: Tensor, S: Tensor) -> Tensor:
    d1, s1 = T
    d2, s2 = S
    nd = tuple(a + b for a, b in zip(d1, d2))
    out: Dict[Tuple[int, ...], F] = {}
    for idx, a in s1.items():
        out[idx] = out.get(idx, F(0)) + a
    off = tuple(d1)
    for idx, a in s2.items():
        j = tuple(x + y for x, y in zip(idx, off))
        out[j] = out.get(j, F(0)) + a
    return (nd, out)


def restrict_indices(T: Tensor, keeps: Sequence[Sequence[int]]) -> Tensor:
    """Apply coordinate-selection maps (rows indexed by keeps[leg])."""
    dims, supp = T
    k = len(dims)
    maps: List[Matrix] = []
    for p in range(k):
        keep = list(keeps[p])
        M = zeros(len(keep), dims[p])
        for r, c in enumerate(keep):
            M[r][c] = F(1)
        maps.append(M)
    return apply_local_maps(T, maps)


def group_tensor(T: Tensor, groups: Sequence[Sequence[int]]) -> Tensor:
    """Regroup legs into three groups (ordered A, B, C)."""
    dims, supp = T
    nd = []
    for g in groups:
        d = 1
        for leg in g:
            d *= dims[leg]
        nd.append(d)
    maps = []
    for g in groups:
        mp: Dict[Tuple[int, ...], int] = {}
        for idx in product(*[range(dims[l]) for l in g]):
            v = 0
            for x, l in zip(idx, g):
                v = v * dims[l] + x
            mp[idx] = v
        maps.append(mp)
    out: Dict[Tuple[int, ...], F] = {}
    for idx, amp in supp.items():
        key = tuple(maps[gi][tuple(idx[l] for l in g)]
                    for gi, g in enumerate(groups))
        out[key] = out.get(key, F(0)) + amp
    return (tuple(nd), out)


# ---------------------------------------------------------------------------
# flattening profiles
# ---------------------------------------------------------------------------


def flatten_matrix(T: Tensor, row_parties: Sequence[int]) -> Matrix:
    dims, supp = T
    k = len(dims)
    rp = sorted(row_parties)
    cp = [i for i in range(k) if i not in rp]
    rows = list(product(*[range(dims[i]) for i in rp]))
    cols = list(product(*[range(dims[i]) for i in cp]))
    ri = {t: i for i, t in enumerate(rows)}
    ci = {t: i for i, t in enumerate(cols)}
    M = zeros(len(rows), len(cols))
    for idx, val in supp.items():
        M[ri[tuple(idx[i] for i in rp)]][ci[tuple(idx[i] for i in cp)]] += val
    return M


def is_flat(G: Sequence[Sequence[F]], rk: int) -> bool:
    """Exact flatness criterion r G^2 = tr(G) G for a PSD Gram matrix."""
    n = len(G)
    tr = sum(G[i][i] for i in range(n))
    G2 = mat_mul(G, G)
    for i in range(n):
        for j in range(n):
            if rk * G2[i][j] != tr * G[i][j]:
                return False
    return True


def cut_profile(T: Tensor, mask: int) -> dict:
    """Exact labelled-cut profile using the smaller Gram matrix."""
    dims = T[0]
    k = len(dims)
    row_parties = [i for i in range(k) if (mask >> i) & 1]
    M = flatten_matrix(T, row_parties)
    rows = len(M)
    cols = len(M[0]) if M else 0
    if rows <= cols:
        G = mat_mul(M, transpose(M))
        side = "row"
    else:
        G = mat_mul(transpose(M), M)
        side = "col"
    rk = rank(G, len(G[0])) if G else 0
    cp = charpoly(G) if G else [F(1)]
    tr = sum(G[i][i] for i in range(len(G))) if G else F(1)
    return {
        "mask": mask,
        "flat": is_flat(G, rk) if G else True,
        "gram_dim": len(G),
        "gram_side": side,
        "gram_rank": rk,
        "trace": str(tr),
        "gram_charpoly": poly_str(cp),
        "gram_charpoly_coeffs": [str(x) for x in cp],
    }


def profiles(T: Tensor, masks: Sequence[int]) -> List[dict]:
    return [cut_profile(T, m) for m in masks]


def party_profiles(T: Tensor) -> List[dict]:
    dims = T[0]
    return [cut_profile(T, 1 << i) for i in range(len(dims))]


def is_balanced(T: Tensor) -> bool:
    dims = T[0]
    pp = party_profiles(T)
    return all(p["gram_rank"] == dims[i] and p["flat"]
               for i, p in enumerate(pp))


def profile_signature(T: Tensor, masks: Sequence[int]) -> List[Tuple[int, bool, str]]:
    return [(p["gram_rank"], p["flat"], p["gram_charpoly"])
            for p in profiles(T, masks)]


def normalized_spectrum_signature(T: Tensor, masks: Sequence[int]) -> List[Tuple[int, bool, Tuple[str, ...]]]:
    """Complete labelled bipartite spectrum: eigenvalues of rho_b = G/tr(G)."""
    out = []
    for p in profiles(T, masks):
        tr = F(p["trace"])
        coeffs = [F(x) for x in p["gram_charpoly_coeffs"]]
        # charpoly(G/tr): coefficient of lambda^(n-k) is c_k / tr^k
        norm = tuple(str(c / (tr ** k)) for k, c in enumerate(coeffs))
        out.append((p["gram_rank"], p["flat"], norm))
    return out


# ---------------------------------------------------------------------------
# slice spaces and operator invariants
# ---------------------------------------------------------------------------


def slice_space(T: Tensor, row: int, col: int, fixed: Sequence[int]):
    dims, supp = T
    dr, dc = dims[row], dims[col]
    fixed = tuple(fixed)
    raw: List[Matrix] = []
    for f in product(*[range(dims[i]) for i in fixed]):
        M = zeros(dr, dc)
        for idx, val in supp.items():
            if tuple(idx[i] for i in fixed) == tuple(f):
                M[idx[row]][idx[col]] += val
        if any(x != 0 for r in M for x in r):
            raw.append(M)
    vecs: List[List[F]] = []
    mats: List[Matrix] = []
    ncols = dr * dc
    for M in raw:
        v = [M[i][j] for i in range(dr) for j in range(dc)]
        if rank(vecs + [v], ncols) > len(vecs):
            vecs.append(v)
            mats.append(M)
    return mats, dr, dc


def rank_of_combination(W: Sequence[Matrix], coeffs: Sequence[F]) -> int:
    n = len(W[0])
    M = zeros(n, n)
    for c, A in zip(coeffs, W):
        if c:
            for i in range(n):
                for j in range(n):
                    M[i][j] += c * A[i][j]
    return rank(M, n)


def greedy_maxrank(W: Sequence[Matrix], ambient: int):
    """Deterministic greedy witness: add basis elements that increase rank."""
    coeffs = [0] * len(W)
    cur = 0
    for i in range(len(W)):
        trial = list(coeffs)
        trial[i] = 1
        r = rank_of_combination(W, [F(x) for x in trial])
        if r > cur:
            coeffs = trial
            cur = r
            if cur == ambient:
                break
    return coeffs, cur


def commutator_dim(W: Sequence[Matrix], n: int) -> int:
    rows = []
    for i in range(len(W)):
        for j in range(len(W)):
            A = mat_mul(W[i], W[j])
            B = mat_mul(W[j], W[i])
            Cm = mat_sub(A, B)
            rows.append([Cm[a][b] for a in range(n) for b in range(n)])
    return rank(rows, n * n) if rows else 0


def k111_dim(T: Tensor) -> int:
    """Dimension of the 111-algebra {(X,Y,Z): X._A T = Y._B T = Z._C T}.

    X._A T has output indices (a,b,c) with coefficient
    sum_i X[a,i] T[i,b,c]; Y._B T has sum_j Y[b,j] T[a,j,c];
    Z._C T has sum_k Z[c,k] T[a,b,k].  Equality of the three tensors gives
    2*d^3 linear equations in the 3*d^2 unknowns.
    """
    dims, supp = T
    da, db, dc = dims
    assert da == db == dc
    d = da
    nx = d * d
    ncols = 3 * nx
    rows: List[List[F]] = []
    for a in range(d):
        for b in range(d):
            for c in range(d):
                row1 = [F(0)] * ncols
                row2 = [F(0)] * ncols
                for i in range(d):
                    v = supp.get((i, b, c), F(0))
                    if v:
                        row1[a * d + i] += v
                for j in range(d):
                    v = supp.get((a, j, c), F(0))
                    if v:
                        row2[nx + b * d + j] += v
                for k in range(d):
                    v = supp.get((a, b, k), F(0))
                    if v:
                        row1[2 * nx + c * d + k] -= v
                        row2[2 * nx + c * d + k] -= v
                rows.append(row1)
                rows.append(row2)
    return nullspace_dim(rows, ncols)


# ---------------------------------------------------------------------------
# Koszul flattening (Landsberg-Ottaviani; Landsberg Section 2.4.1)
# ---------------------------------------------------------------------------


def _wedge_reduce(tup: Sequence[int]):
    if len(set(tup)) != len(tup):
        return 0, None
    arr = list(tup)
    sign = 1
    for i in range(len(arr)):
        for j in range(i + 1, len(arr)):
            if arr[i] > arr[j]:
                arr[i], arr[j] = arr[j], arr[i]
                sign = -sign
    return sign, tuple(arr)


def koszul_rank(T: Tensor, p: int) -> int:
    """Rank of K_p(T): Lambda^p A (x) B* -> Lambda^{p+1} A (x) C."""
    dims, supp = T
    da, db, dc = dims
    dom = [(comb, b) for comb in combinations(range(da), p) for b in range(db)]
    cod = [(comb, cc) for comb in combinations(range(da), p + 1)
           for cc in range(dc)]
    if not dom or not cod:
        return 0
    cidx = {x: i for i, x in enumerate(cod)}
    rows = []
    for comb, b in dom:
        row = [F(0)] * len(cod)
        for a in range(da):
            for cc in range(dc):
                amp = supp.get((a, b, cc), F(0))
                if amp == 0:
                    continue
                sign, st = _wedge_reduce((a,) + comb)
                if sign == 0:
                    continue
                row[cidx[(st, cc)]] += F(sign) * amp
        rows.append(row)
    return rank(rows, len(cod))


# ---------------------------------------------------------------------------
# Cayley hyperdeterminant on 2 x 2 x 2 tensors (Bremner-Hu)
# ---------------------------------------------------------------------------


def cayley_det_2x2x2(T: Tensor) -> F:
    dims, supp = T
    assert tuple(dims) == (2, 2, 2)
    a = lambda i, j, k: supp.get((i, j, k), F(0))
    first = (a(0, 0, 0) ** 2 * a(1, 1, 1) ** 2
             + a(0, 0, 1) ** 2 * a(1, 1, 0) ** 2
             + a(0, 1, 0) ** 2 * a(1, 0, 1) ** 2
             + a(1, 0, 0) ** 2 * a(0, 1, 1) ** 2)
    cross = (a(0, 0, 0) * a(0, 0, 1) * a(1, 1, 0) * a(1, 1, 1)
             + a(0, 0, 0) * a(0, 1, 0) * a(1, 0, 1) * a(1, 1, 1)
             + a(0, 0, 0) * a(1, 0, 0) * a(0, 1, 1) * a(1, 1, 1)
             + a(0, 0, 1) * a(0, 1, 0) * a(1, 0, 1) * a(1, 1, 0)
             + a(0, 0, 1) * a(1, 0, 0) * a(0, 1, 1) * a(1, 1, 0)
             + a(0, 1, 0) * a(1, 0, 0) * a(0, 1, 1) * a(1, 0, 1))
    last = (a(0, 0, 0) * a(0, 1, 1) * a(1, 0, 1) * a(1, 1, 0)
            + a(0, 0, 1) * a(0, 1, 0) * a(1, 0, 0) * a(1, 1, 1))
    return first - 2 * cross + 4 * last


# ---------------------------------------------------------------------------
# column matroid basis count (bounded exact enumeration)
# ---------------------------------------------------------------------------


def column_basis_count(T: Tensor, row_parties: Sequence[int],
                       max_bases_scan: int = 5000):
    """Number of column bases of the flattening (rank-sized independent sets)."""
    M = flatten_matrix(T, row_parties)
    rows = len(M)
    cols = len(M[0]) if M else 0
    rk = rank(M, cols)
    if cols > 8:
        return None, rk, cols
    vecs = [[M[i][j] for i in range(rows)] for j in range(cols)]
    cnt = 0
    scanned = 0
    for comb in combinations(range(cols), rk):
        scanned += 1
        if scanned > max_bases_scan:
            break
        sub = [[vecs[j][i] for j in comb] for i in range(rows)]
        if rank(sub, rk) == rk:
            cnt += 1
    return cnt, rk, cols
