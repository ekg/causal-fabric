"""Exact core for Round-18 lane ``round18_operator_matroids``.

Owned lane paths only.  All arithmetic is exact: Python ``int`` and
:class:`fractions.Fraction`.  No floating point, randomness, wall clock,
third-party library or sibling-lane import occurs anywhere in this lane.

Conventions
-----------
* A ``k``-tensor is ``(dims, supp)`` with ``dims`` a tuple of positive ints
  and ``supp`` a dict from index tuples to nonzero exact rational
  amplitudes.
* A slicing scheme ``(row, col, fixed)`` partitions the legs; the leg ``row``
  indexes matrix rows, leg ``col`` matrix columns, and the legs in ``fixed``
  label the slice matrices ``M_f``.
* The **slice space** ``W(T)`` is the exact rational span of the slice
  matrices ``M_f`` (a subspace of ``Mat_{d_row x d_col}(Q)``).
* ``dim W`` is the flattening rank across ``{row, col} | fixed``.
* ``maxrank(W)`` is the maximal matrix rank of an element of ``W`` (the
  commutative rank of the linear matrix, Derksen-Makam Definition 1.3).
* ``ncrank(W)`` is the non-commutative rank of the matrix space
  (Fortin-Reutenauer; Ivanyos-Qiao-Subrahmanyam Definition 1.1 axiom and
  blow-up formula; Derksen-Makam Definition 1.9):
  ``ncrank(W) = n - max{c : exists c-shrunk subspace U}`` for
  ``W <= Mat_{n x n}``, equivalently ``max_d rk(W^{d})/d``.
* ``W^perp`` is the trace-orthogonal annihilator inside ``Mat_{n x n}``.
* All finite computations have declared caps in ``sections.CAPS`` and
  certify finite facts only.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

F = Fraction
Matrix = List[List[F]]
Tensor = Tuple[Tuple[int, ...], Dict[Tuple[int, ...], F]]

# canonical masks for a 3-party tensor (bits 0,1,2); mask 7 is the trivial
# all-vs-empty cut and is included when full labelled profiles are compared.
MASKS_3 = (1, 2, 3, 4, 5, 6, 7)
CANONICAL_MASKS_4 = (1, 3, 5, 7, 9, 11, 13)


# ---------------------------------------------------------------------------
# exact rational matrix algebra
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


def mat_add(A: Sequence[Sequence[F]], B: Sequence[Sequence[F]]) -> Matrix:
    return [[A[i][j] + B[i][j] for j in range(len(A[0]))]
            for i in range(len(A))]


def mat_sub(A: Sequence[Sequence[F]], B: Sequence[Sequence[F]]) -> Matrix:
    return [[A[i][j] - B[i][j] for j in range(len(A[0]))]
            for i in range(len(A))]


def mat_scale(A: Sequence[Sequence[F]], c: F) -> Matrix:
    return [[c * x for x in row] for row in A]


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


def nullspace_basis(rows: Sequence[Sequence[F]], ncols: int) -> List[List[F]]:
    red, piv = rref(rows, ncols)
    pivset = set(piv)
    free = [c for c in range(ncols) if c not in pivset]
    basis: List[List[F]] = []
    for fc in free:
        v = [F(0)] * ncols
        v[fc] = F(1)
        for row, p in zip(red, piv):
            v[p] = -row[fc]
        basis.append(v)
    return basis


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
    """Exact string rendering of an integer-coefficient polynomial."""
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
# tensors
# ---------------------------------------------------------------------------


def _g2add(a: int, b: int) -> int:
    return (((a >> 1) ^ (b >> 1)) << 1) | ((a & 1) ^ (b & 1))


def _bits(a: int) -> Tuple[int, int]:
    return ((a >> 1) & 1, a & 1)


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


def tensor_T_alt() -> Tensor:
    s: Dict[Tuple[int, ...], F] = {}
    for a in range(4):
        for b in range(4):
            a1, a2 = _bits(a)
            b1, b2 = _bits(b)
            s[(a, b, _g2add(a, b), _g2add(a, b))] = F(
                -1 if (a1 * b2 + a2 * b1) % 2 else 1)
    return ((4, 4, 4, 4), s)


def tensor_K4() -> Tensor:
    s: Dict[Tuple[int, ...], F] = {}
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                for l in (0, 1):
                    s[(2 * i + j, 2 * j + k, 2 * k + l, 2 * l + i)] = F(1)
    return ((4, 4, 4, 4), s)


def _gf4_mul(x: int, y: int) -> int:
    """GF(4) multiplication: lowbit + highbit*omega with omega^2=omega+1."""
    a0, a1 = x & 1, x >> 1
    b0, b1 = y & 1, y >> 1
    c0 = (a0 * b0) ^ (a1 * b1)
    c1 = (a0 * b1) ^ (a1 * b0) ^ (a1 * b1)
    return (c1 << 1) | c0


def tensor_OA(minus: bool = False) -> Tensor:
    s: Dict[Tuple[int, ...], F] = {}
    for i in range(4):
        for j in range(4):
            s[(i, j, i ^ j, _gf4_mul(i, 2) ^ j)] = F(
                -1 if (minus and i == 0 and j == 0) else 1)
    return ((4, 4, 4, 4), s)


def tensor_MM2() -> Tensor:
    s: Dict[Tuple[int, ...], F] = {}
    for i in (0, 1):
        for j in (0, 1):
            for l in (0, 1):
                s[(2 * i + j, 2 * j + l, 2 * i + l)] = F(1)
    return ((4, 4, 4), s)


def tensor_unit(r: int, k: int, d: int) -> Tensor:
    return (tuple([d] * k), {tuple([j] * k): F(1) for j in range(r)})


def tensor_Tx() -> Tensor:
    return ((2, 2, 2), {(0, 0, 0): F(1), (0, 1, 1): F(1)})


def tensor_W3() -> Tensor:
    return ((2, 2, 2), {(0, 1, 1): F(1), (1, 0, 1): F(1), (1, 1, 0): F(1)})


def tensor_diag_restriction_pair():
    """T = |000> + |111> (W = D_2, minrank 1) and S = Tx,
    S = (A0 (x) I (x) I) T with A0 = [[1,1],[0,0]] (W(S) = span{E11+E22},
    minrank 2).  Exact restriction monotonicity witness for minrank."""
    T = ((2, 2, 2), {(0, 0, 0): F(1), (1, 1, 1): F(1)})
    A0 = [[F(1), F(1)], [F(0), F(0)]]
    maps = [A0, eye(2), eye(2)]
    S = apply_local_maps(T, maps)
    return T, S, maps


def tensor_from_slices(S: Sequence[Sequence[Sequence[int]]], dead: bool = False) -> Tensor:
    """3-party tensor T = sum_a e_a (x) S_a in dims (dA, dB, dC)."""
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


def tensor_skew() -> Tensor:
    """T_sk: slices are a basis of skew-symmetric 3 x 3 matrices."""
    A1 = [[0, 0, 0], [0, 0, 1], [0, -1, 0]]
    A2 = [[0, 0, -1], [0, 0, 0], [1, 0, 0]]
    A3 = [[0, 1, 0], [-1, 0, 0], [0, 0, 0]]
    return tensor_from_slices([A1, A2, A3])


def tensor_s_prime() -> Tensor:
    """S': orthonormal norm-2 triple with scalar frame sums (frameL =
    frameR = 2 I_3) and maxrank 3.  Matched complete labelled spectrum
    partner of T_sk."""
    N1 = [[1, 0, 0], [0, 1, 0], [0, 0, 0]]
    N2 = [[0, 1, 0], [0, 0, 0], [0, 0, 1]]
    N3 = [[0, 0, 0], [0, 0, 1], [1, 0, 0]]
    return tensor_from_slices([N1, N2, N3])


def tensor_mult_pair() -> Tuple[Tensor, Tensor]:
    """T1 = |000> + |101>, T2 = |000> + |110> (slice spaces W_row =
    span{E11,E12} and W_col = span{E11,E21} in Mat_2)."""
    T1 = ((2, 2, 2), {(0, 0, 0): F(1), (1, 0, 1): F(1)})
    T2 = ((2, 2, 2), {(0, 0, 0): F(1), (1, 1, 0): F(1)})
    return T1, T2


def tensor_dual_pair():
    """T = |000> + |110> (W = span{E11,E21}, W^perp = row space maxrank 1)
    and its restriction S = |110> (W(S) = span{E21}, W(S)^perp contains I,
    maxrank 2): strict anti-monotonicity of the dual invariant."""
    T = ((2, 2, 2), {(0, 0, 0): F(1), (1, 1, 0): F(1)})
    A0 = [[F(0), F(1)], [F(0), F(0)]]
    S = apply_local_maps(T, [A0, eye(2), eye(2)])
    return T, S


def apply_local_maps(T: Tensor, maps: Sequence[Matrix]) -> Tensor:
    dims, supp = T
    k = len(dims)
    out_dims = tuple(len(maps[p]) for p in range(k))
    out: Dict[Tuple[int, ...], F] = {}
    for jidx in product(*[range(d) for d in out_dims]):
        val = F(0)
        for iidx, amp in supp.items():
            prod_val = amp
            for p in range(k):
                prod_val *= maps[p][jidx[p]][iidx[p]]
                if prod_val == 0:
                    break
            if prod_val:
                val += prod_val
        if val != 0:
            out[jidx] = val
    return (out_dims, out)


# ---------------------------------------------------------------------------
# flattenings, Gram profiles, cut spectra
# ---------------------------------------------------------------------------


def _basis_tuples(dims: Sequence[int], parties: Sequence[int]) -> List[Tuple[int, ...]]:
    return list(product(*[range(dims[i]) for i in parties]))


def flatten_matrix(T: Tensor, row_parties: Sequence[int]) -> Matrix:
    """Matrix F with rows indexed by row_parties and cols by the complement."""
    dims, supp = T
    k = len(dims)
    rp = sorted(row_parties)
    cp = [i for i in range(k) if i not in rp]
    rows = _basis_tuples(dims, rp)
    cols = _basis_tuples(dims, cp)
    ri = {t: i for i, t in enumerate(rows)}
    ci = {t: i for i, t in enumerate(cols)}
    M = zeros(len(rows), len(cols))
    for idx, val in supp.items():
        M[ri[tuple(idx[i] for i in rp)]][ci[tuple(idx[i] for i in cp)]] += val
    return M


def cut_gram_profile(T: Tensor, mask: int) -> dict:
    dims = T[0]
    k = len(dims)
    row_parties = [i for i in range(k) if (mask >> i) & 1]
    M = flatten_matrix(T, row_parties)
    G = mat_mul(M, transpose(M))
    rk = rank(G, len(G[0]))
    cp = charpoly(G)
    return {
        "mask": mask,
        "row_parties": row_parties,
        "rows": len(M),
        "cols": len(M[0]) if M else 0,
        "gram": [[str(x) for x in row] for row in G],
        "gram_rank": rk,
        "gram_charpoly": [str(x) for x in cp],
        "gram_charpoly_str": poly_str(cp),
        "flat": is_flat(G, rk),
    }


def is_flat(G: Sequence[Sequence[F]], rk: Optional[int] = None) -> bool:
    """Exact flatness criterion r G^2 = tr(G) G for a PSD Gram matrix."""
    n = len(G)
    rk = rank(G, n) if rk is None else rk
    tr = sum(G[i][i] for i in range(n))
    G2 = mat_mul(G, G)
    for i in range(n):
        for j in range(n):
            if rk * G2[i][j] != tr * G[i][j]:
                return False
    return True


def cut_profiles(T: Tensor, masks: Sequence[int]) -> List[dict]:
    return [cut_gram_profile(T, m) for m in masks]


# ---------------------------------------------------------------------------
# slice spaces
# ---------------------------------------------------------------------------


def slice_matrices(T: Tensor, row: int, col: int, fixed: Sequence[int]):
    """Return (basis, dim_row, dim_col) of the exact rational slice space."""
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
    # incremental exact basis of the span of vectorised matrices
    basis_vecs: List[List[F]] = []
    basis_mats: List[Matrix] = []
    ncols = dr * dc
    for M in raw:
        v = [M[i][j] for i in range(dr) for j in range(dc)]
        if rank(basis_vecs + [v], ncols) > len(basis_vecs):
            basis_vecs.append(v)
            basis_mats.append(M)
    return basis_mats, dr, dc


def space_dim(W: Sequence[Matrix]) -> int:
    if not W:
        return 0
    d = len(W[0])
    v = [[M[i][j] for i in range(d) for j in range(d)] for M in W]
    return rank(v, d * d)


def rank_of_combination(W: Sequence[Matrix], coeffs: Sequence[F]) -> int:
    n = len(W[0])
    M = zeros(n, n)
    for c, A in zip(coeffs, W):
        if c:
            for i in range(n):
                for j in range(n):
                    M[i][j] += c * A[i][j]
    return rank(M, n)


def maxrank_certificate_full(W: Sequence[Matrix], coeffs: Sequence[F]) -> dict:
    """Exact certificate maxrank(W) = d by exhibiting a rank-d element."""
    n = len(W[0])
    M = zeros(n, n)
    for c, A in zip(coeffs, W):
        if c:
            for i in range(n):
                for j in range(n):
                    M[i][j] += c * A[i][j]
    rk = rank(M, n)
    dt = det(M) if n else F(1)
    return {
        "ambient": n,
        "coeffs": [str(c) for c in coeffs],
        "element_rank": rk,
        "element_det": str(dt),
        "certifies_maxrank_full": rk == n,
    }


def shrink_defect(W: Sequence[Matrix], U_basis: Sequence[Sequence[F]]) -> dict:
    """Exact dim U - dim W(U) for a c-shrunk subspace certificate."""
    n = len(W[0])
    k = len(U_basis)
    # image vectors M u for all M in W and u in U
    rows: List[List[F]] = []
    for M in W:
        for u in U_basis:
            v = [sum(M[i][j] * u[j] for j in range(n)) for i in range(n)]
            rows.append(v)
    dimWU = rank(rows, n) if rows else 0
    return {
        "n": n,
        "U_dim": k,
        "dim_W_U": dimWU,
        "defect": k - dimWU,
        "U_basis": [[str(x) for x in u] for u in U_basis],
    }


def blowup_element(W: Sequence[Matrix], S_mats: Sequence[Matrix]) -> dict:
    """Element sum_i W_i (x) S_i of the d-th blow-up; exact rank."""
    d = len(S_mats[0])
    n = len(W[0])
    out = zeros(n * d, n * d)
    for A, S in zip(W, S_mats):
        K = mat_kron(A, S)
        for i in range(n * d):
            for j in range(n * d):
                out[i][j] += K[i][j]
    rk = rank(out, n * d)
    return {
        "ambient_blowup": n * d,
        "d": d,
        "rank": rk,
        "rank_over_d": str(F(rk, d)),
        "certifies_ncrank_lower": rk,
    }


def tensor_product_space(W1: Sequence[Matrix], W2: Sequence[Matrix]) -> List[Matrix]:
    out: List[Matrix] = []
    for A in W1:
        for B in W2:
            out.append(mat_kron(A, B))
    # reduce to exact basis
    d = len(out[0])
    basis_vecs: List[List[F]] = []
    kept: List[Matrix] = []
    for M in out:
        v = [M[i][j] for i in range(d) for j in range(d)]
        if rank(basis_vecs + [v], d * d) > len(basis_vecs):
            basis_vecs.append(v)
            kept.append(M)
    return kept


def direct_sum_space(W1: Sequence[Matrix], W2: Sequence[Matrix]) -> List[Matrix]:
    n1 = len(W1[0])
    n2 = len(W2[0])
    n = n1 + n2
    out: List[Matrix] = []
    for A in W1:
        M = zeros(n, n)
        for i in range(n1):
            for j in range(n1):
                M[i][j] = A[i][j]
        out.append(M)
    for B in W2:
        M = zeros(n, n)
        for i in range(n2):
            for j in range(n2):
                M[n1 + i][n1 + j] = B[i][j]
        out.append(M)
    return out


def orthogonal_complement_basis(W: Sequence[Matrix], n: int) -> List[Matrix]:
    """Exact basis of W^perp = {Y in Mat_n : tr(M^T Y) = 0 for all M in W}."""
    if not W:
        return [mat_copy(M) for M in _matrix_unit_basis(n)]
    rows = [[M[i][j] for i in range(n) for j in range(n)] for M in W]
    ns = nullspace_basis(rows, n * n)
    mats: List[Matrix] = []
    for v in ns:
        mats.append([[v[i * n + j] for j in range(n)] for i in range(n)])
    return mats


def _matrix_unit_basis(n: int) -> List[Matrix]:
    out: List[Matrix] = []
    for a in range(n):
        for b in range(n):
            M = zeros(n, n)
            M[a][b] = F(1)
            out.append(M)
    return out


def finite_field_rank_distribution(W: Sequence[Matrix], p: int) -> dict:
    """Exact counts of element ranks over GF(p) for a small rational space.

    Bounded: enumerates p^{dim W} coefficient vectors.
    """
    dim = space_dim(W)
    n = len(W[0])
    # exact RREF basis over Q
    basis: List[Matrix] = []
    bvecs: List[List[F]] = []
    for M in W:
        v = [M[i][j] for i in range(n) for j in range(n)]
        if rank(bvecs + [v], n * n) > len(bvecs):
            bvecs.append(v)
            basis.append(M)
    counts: Dict[int, int] = {}
    zero_count = 0
    for coeffs in product(range(p), repeat=len(basis)):
        M = [[0] * n for _ in range(n)]
        for c, A in zip(coeffs, basis):
            if c:
                for i in range(n):
                    for j in range(n):
                        M[i][j] = (M[i][j] + int(A[i][j]) * c) % p
        rk = rank_gfp(M, p, n)
        counts[rk] = counts.get(rk, 0) + 1
        if rk == 0:
            zero_count += 1
    return {
        "p": p,
        "dim_W": dim,
        "ambient": n,
        "total_elements": p ** dim,
        "rank_counts": {str(k): v for k, v in sorted(counts.items())},
        "zero_count": zero_count,
    }


def rank_gfp(M: Sequence[Sequence[int]], p: int, n: int) -> int:
    A = [[x % p for x in row] for row in M]
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, n):
            if A[i][c] % p:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = pow(A[r][c] % p, p - 2, p)
        A[r] = [(x * inv) % p for x in A[r]]
        for i in range(n):
            if i != r and A[i][c] % p:
                f = A[i][c] % p
                A[i] = [(A[i][j] - f * A[r][j]) % p for j in range(n)]
        r += 1
        if r == n:
            break
    return r


# ---------------------------------------------------------------------------
# sheaf-like kernel incidence across nested cuts
# ---------------------------------------------------------------------------


def _party_basis_map(dims: Sequence[int], parties: Sequence[int]):
    """Ordered basis tuples for the tensor product over sorted parties."""
    ps = sorted(parties)
    tuples = list(product(*[range(dims[i]) for i in ps]))
    return ps, {t: i for i, t in enumerate(tuples)}, tuples


def cut_kernel_basis(T: Tensor, parties: Sequence[int]) -> List[List[F]]:
    """Basis of K_S = ker(flattening V_S -> V_{S^c}) inside V_S."""
    dims = T[0]
    ps = sorted(parties)
    M = flatten_matrix(T, ps)
    ncols_S = len(_basis_tuples(dims, ps))
    # kernel of M viewed as map V_S -> V_{S^c}: rows of M are V_S coords
    # M x = 0 with x in Q^{dim V_S}? flatten rows S, cols Sc; map from V_S
    # to V_Sc in row convention: use M^T as map (cols Sc)^* -> ...
    # kernel of flattening as map V_S -> V_Sc has matrix M^T.
    return nullspace_basis(transpose(M), ncols_S) if M else []


def _embed_kernel_tensor(K_basis: Sequence[Sequence[F]], dims: Sequence[int],
                         S: Sequence[int], extra: Sequence[int]):
    """Embed K_S (x) V_extra into V_{S union extra}.

    Returns (span vectors in V_{S union extra}) and ambient dimension.
    """
    S_set = set(S)
    extra = [i for i in extra if i not in S_set]
    full = sorted(list(S) + extra)
    ps, full_index, _ = _party_basis_map(dims, full)
    S_sorted = sorted(S)
    _, S_index, _ = _party_basis_map(dims, S_sorted)
    extra_sorted = sorted(extra)
    _, extra_index, _ = _party_basis_map(dims, extra_sorted)
    nS = len(S_index)
    nextra = len(extra_index)
    nfull = len(full_index)
    # For each k in K_basis and each basis vector e of V_extra, form product
    # coordinates in the full basis.
    S_len = len(S_sorted)
    extra_len = len(extra_sorted)
    vecs: List[List[F]] = []
    # precompute index decomposition
    def decode(pos, dims_list):
        out = []
        for d in reversed(dims_list):
            out.append(pos % d)
            pos //= d
        return list(reversed(out))
    full_dims = [dims[i] for i in ps]
    S_dims = [dims[i] for i in S_sorted]
    extra_dims = [dims[i] for i in extra_sorted]
    pos_map_party = {p: idx for idx, p in enumerate(ps)}
    for kb in K_basis:
        for eidx in range(nextra):
            e = [F(1) if t == eidx else F(0) for t in range(nextra)]
            v = [F(0)] * nfull
            for sidx in range(nS):
                c = kb[sidx]
                if c == 0:
                    continue
                for eidx2 in range(nextra):
                    ce = e[eidx2]
                    if ce == 0:
                        continue
                    # build full tuple
                    s_tuple = _basis_tuples(dims, S_sorted)[sidx]
                    e_tuple = _basis_tuples(dims, extra_sorted)[eidx2]
                    coord = [None] * len(full)
                    for p, val in zip(S_sorted, s_tuple):
                        coord[pos_map_party[p]] = val
                    for p, val in zip(extra_sorted, e_tuple):
                        coord[pos_map_party[p]] = val
                    full_pos = full_index[tuple(coord)]
                    v[full_pos] += c * ce
            vecs.append(v)
    return vecs, nfull


def kernel_incidence(T: Tensor, S: Sequence[int], T_big: Sequence[int]) -> dict:
    """Sheaf-like compatibility dimension
    iota(S subset T_big) = dim(K_Tbig cap (K_S (x) V_{T_big \\ S})).
    GL-covariant under invertible local maps."""
    dims = T[0]
    K_S = cut_kernel_basis(T, S)
    K_big = cut_kernel_basis(T, T_big)
    extra = [i for i in T_big if i not in set(S)]
    emb_vecs, nfull = _embed_kernel_tensor(K_S, dims, S, extra)
    full_index = _party_basis_map(dims, T_big)[1]
    # K_big lives in V_{T_big}; its basis vectors coordinates in sorted T_big
    big_sorted = sorted(T_big)
    # reorder K_big coordinates into the same ordering as `full` used above
    _, _, big_tuples = _party_basis_map(dims, big_sorted)
    big_to_full = [full_index[t] for t in big_tuples]
    K_big_emb: List[List[F]] = []
    for kb in K_big:
        v = [F(0)] * nfull
        for i, c in enumerate(kb):
            if c:
                v[big_to_full[i]] += c
        K_big_emb.append(v)
    dimU = rank(emb_vecs, nfull) if emb_vecs else 0
    dimV = rank(K_big_emb, nfull) if K_big_emb else 0
    dimUV = rank(emb_vecs + K_big_emb, nfull) if (emb_vecs or K_big_emb) else 0
    inter = dimU + dimV - dimUV
    return {
        "S": sorted(S),
        "T_big": sorted(T_big),
        "dim_K_S": len(K_S),
        "dim_K_Tbig": len(K_big),
        "dim_embedded": dimU,
        "intersection_dim": inter,
    }


# ---------------------------------------------------------------------------
# explicit local maps used as witnesses
# ---------------------------------------------------------------------------


def local_map_examples() -> Dict[str, Matrix]:
    return {
        "I2": eye(2),
        "A_select_diag": [[F(1), F(1)], [F(0), F(0)]],   # rank 1
        "A_select_slice": [[F(0), F(1)], [F(0), F(0)]],  # maps e1 -> e0
        "shear": [[F(1), F(1)], [F(0), F(1)]],
        "diag_1211": [[F(1), F(0), F(0), F(0)],
                      [F(0), F(2), F(0), F(0)],
                      [F(0), F(0), F(1), F(0)],
                      [F(0), F(0), F(0), F(1)]],
    }
