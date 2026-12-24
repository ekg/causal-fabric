"""Exact core for Round-18 Wave-10 lane ``round18_monotone_frontier4``.

Owned lane paths only.  All arithmetic is exact over ``Q``: Python ``int`` and
:class:`fractions.Fraction`.  No floating point, randomness, wall clock,
third-party numerical library or sibling-lane import occurs in this module,
``sections.py``, ``run_all.py``, ``data/results.json`` or ``manifest.json``.

Conventions
-----------
* A ``k``-tensor is ``(dims, supp)`` with ``supp`` a dict from index tuples to
  nonzero exact amplitudes; global nonzero scaling never changes any rank /
  slice-rank / Koszul invariant below.
* Canonical cut masks contain party 0 and not the full mask:
  ``k=3 -> (1, 3, 5)``, ``k=4 -> (1, 3, 5, 7, 9, 11, 13)``.  Bit ``i`` is
  party ``i``.
* Restriction follows CVZ (arXiv:1709.07851v3, Sec. 1.1): a tensor ``g`` is a
  restriction of ``f`` if ``g = f o (A_1, ..., A_k)`` for linear maps ``A_i``
  (possibly singular, possibly rectangular).  ``apply_local`` uses the same
  convention: ``mats[i][r][c]`` is the coefficient of old basis vector ``c``
  in new basis vector ``r``.
* All rank computations are exact Gaussian elimination over ``Q``.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product
from typing import Any, Dict, List, Optional, Sequence, Tuple

F = Fraction
Matrix = List[List[F]]
Tensor = Tuple[Tuple[int, ...], Dict[Tuple[int, ...], F]]

MASKS_3 = (1, 3, 5)
MASKS_4 = (1, 3, 5, 7, 9, 11, 13)


# ---------------------------------------------------------------------------
# exact rational linear algebra
# ---------------------------------------------------------------------------


def zeros(m: int, n: Optional[int] = None) -> Matrix:
    n = m if n is None else n
    return [[F(0)] * n for _ in range(m)]


def eye(d: int) -> Matrix:
    return [[F(1) if i == j else F(0) for j in range(d)] for i in range(d)]


def mat_copy(A: Sequence[Sequence[Any]]) -> Matrix:
    return [[F(x) for x in row] for row in A]


def mat_mul(A: Sequence[Sequence[Any]], B: Sequence[Sequence[Any]]) -> Matrix:
    m = len(A)
    k = len(B)
    n = len(B[0]) if B else 0
    C = [[F(0)] * n for _ in range(m)]
    for i in range(m):
        Ai = A[i]
        for t in range(k):
            a = Ai[t]
            if a:
                Bt = B[t]
                for j in range(n):
                    b = Bt[j]
                    if b:
                        C[i][j] += F(a) * F(b)
    return C


def transpose(A: Sequence[Sequence[Any]]) -> Matrix:
    if not A:
        return []
    return [[F(A[i][j]) for i in range(len(A))] for j in range(len(A[0]))]


def rref(rows: Sequence[Sequence[Any]], ncols: int):
    """Reduced row echelon form over Q.  Returns ``(nonzero_rows, pivots)``."""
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


def matrix_rank(A: Sequence[Sequence[Any]]) -> int:
    if not A:
        return 0
    ncols = len(A[0])
    if ncols == 0:
        return 0
    _, piv = rref(A, ncols)
    return len(piv)


def det_matrix(A: Sequence[Sequence[Any]]) -> F:
    n = len(A)
    M = [[F(x) for x in row] for row in A]
    det = F(1)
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
            det = -det
        pv = M[c][c]
        det *= pv
        for i in range(c + 1, n):
            if M[i][c] != 0:
                f = M[i][c] / pv
                for j in range(c, n):
                    M[i][j] -= f * M[c][j]
    return det


def inverse_matrix(A: Sequence[Sequence[Any]]) -> Matrix:
    n = len(A)
    aug = [[F(A[i][j]) for j in range(n)] + [F(1) if i == j else F(0)
                                             for j in range(n)]
           for i in range(n)]
    for c in range(n):
        p = None
        for i in range(c, n):
            if aug[i][c] != 0:
                p = i
                break
        if p is None:
            raise ValueError("singular matrix")
        aug[c], aug[p] = aug[p], aug[c]
        pv = aug[c][c]
        aug[c] = [x / pv for x in aug[c]]
        for i in range(n):
            if i != c and aug[i][c] != 0:
                f = aug[i][c]
                aug[i] = [aug[i][j] - f * aug[c][j] for j in range(2 * n)]
    return [row[n:] for row in aug]


def solve_linear(A: Sequence[Sequence[Any]], b: Sequence[Any]):
    """Solve ``A x = b`` over Q; return one solution or ``None``."""
    m = len(A)
    n = len(A[0]) if m else 0
    aug = [[F(A[i][j]) for j in range(n)] + [F(b[i])] for i in range(m)]
    R, piv = rref(aug, n + 1)
    if piv and piv[-1] == n:
        return None
    x = [F(0)] * n
    for i, c in enumerate(piv):
        if c < n:
            x[c] = R[i][n]
    return x


def nullspace_rows(rows: Sequence[Sequence[Any]], ncols: int) -> List[List[F]]:
    R, piv = rref(rows, ncols)
    free = [c for c in range(ncols) if c not in piv]
    basis = []
    for fc in free:
        v = [F(0)] * ncols
        v[fc] = F(1)
        for i, pc in enumerate(piv):
            v[pc] = -R[i][fc]
        basis.append(v)
    return basis


# ---------------------------------------------------------------------------
# tensors and exact tensor operations
# ---------------------------------------------------------------------------


def make_tensor(dims: Sequence[int], supp: Dict[Tuple[int, ...], Any]) -> Tensor:
    return (tuple(int(d) for d in dims),
            {tuple(int(i) for i in k): F(v) for k, v in supp.items()
             if F(v) != 0})


def _bits(a: int) -> Tuple[int, int]:
    return ((a >> 1) & 1, a & 1)


def _g2add(a: int, b: int) -> int:
    """Addition in F_2^2, encoded 0..3 with high bit first."""
    return (((a >> 1) ^ (b >> 1)) << 1) | ((a & 1) ^ (b & 1))


def _gf4_mul(x: int, y: int) -> int:
    """GF(4) multiplication: low bit + high bit * omega, omega^2 = omega + 1."""
    a0, a1 = x & 1, x >> 1
    b0, b1 = y & 1, y >> 1
    c0 = (a0 * b0) ^ (a1 * b1)
    c1 = (a0 * b1) ^ (a1 * b0) ^ (a1 * b1)
    return (c1 << 1) | c0


# --- 4-party catalogue (dims 4,4,4,4) -------------------------------------


def tensor_T_trivial() -> Tensor:
    return make_tensor((4, 4, 4, 4), {
        (a, b, _g2add(a, b), _g2add(a, b)): 1
        for a in range(4) for b in range(4)})


def tensor_T_pauli() -> Tensor:
    s = {}
    for a in range(4):
        for b in range(4):
            a1, _ = _bits(a)
            _, b2 = _bits(b)
            s[(a, b, _g2add(a, b), _g2add(a, b))] = -1 if (a1 * b2) % 2 else 1
    return make_tensor((4, 4, 4, 4), s)


def tensor_T_alt() -> Tensor:
    s = {}
    for a in range(4):
        for b in range(4):
            a1, a2 = _bits(a)
            b1, b2 = _bits(b)
            s[(a, b, _g2add(a, b), _g2add(a, b))] = (
                -1 if (a1 * b2 + a2 * b1) % 2 else 1)
    return make_tensor((4, 4, 4, 4), s)


def tensor_K4() -> Tensor:
    s = {}
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                for l in (0, 1):
                    s[(2 * i + j, 2 * j + k, 2 * k + l, 2 * l + i)] = 1
    return make_tensor((4, 4, 4, 4), s)


def tensor_OA(minus: bool = False) -> Tensor:
    s = {}
    for i in range(4):
        for j in range(4):
            idx = (i, j, i ^ j, _gf4_mul(i, 2) ^ j)
            s[idx] = -1 if (minus and i == 0 and j == 0) else 1
    return make_tensor((4, 4, 4, 4), s)


# --- unit tensors and 3-party catalogue ------------------------------------


def tensor_unit(r: int, k: int, d: Optional[int] = None) -> Tensor:
    """Diagonal tensor <r>_k with r nonzero diagonal entries in dims d^k."""
    d = r if d is None else d
    return make_tensor(tuple([d] * k), {tuple([j] * k): 1 for j in range(r)})


def tensor_Y3() -> Tensor:
    return tensor_unit(3, 3, 3)


def tensor_U3() -> Tensor:
    s: Dict[Tuple[int, int, int], int] = {}
    for j in (1, 2):
        for idx in ((0, j, j), (j, 0, j), (j, j, 0)):
            s[idx] = s.get(idx, 0) + 1
    return make_tensor((3, 3, 3), s)


def tensor_Delta4() -> Tensor:
    return tensor_unit(4, 3, 4)


def tensor_MM2() -> Tensor:
    s = {}
    for i in (0, 1):
        for j in (0, 1):
            for l in (0, 1):
                s[(2 * i + j, 2 * j + l, 2 * i + l)] = 1
    return make_tensor((4, 4, 4), s)


def tensor_skew() -> Tensor:
    entries = [
        [(1, 2, 1), (2, 1, -1)],
        [(2, 0, 1), (0, 2, -1)],
        [(0, 1, 1), (1, 0, -1)],
    ]
    s = {}
    for a, ents in enumerate(entries):
        for i, j, v in ents:
            s[(a, i, j)] = v
    return make_tensor((3, 3, 3), s)


def tensor_s_prime() -> Tensor:
    entries = [
        [(0, 0, 1), (1, 1, 1)],
        [(0, 1, 1), (2, 2, 1)],
        [(1, 2, 1), (2, 0, 1)],
    ]
    s = {}
    for a, ents in enumerate(entries):
        for i, j, v in ents:
            s[(a, i, j)] = s.get((a, i, j), 0) + v
    return make_tensor((3, 3, 3), s)


def tensor_W3() -> Tensor:
    return make_tensor((2, 2, 2),
                       {(0, 1, 1): 1, (1, 0, 1): 1, (1, 1, 0): 1})


def tensor_Td() -> Tensor:
    return make_tensor((2, 2, 2), {(0, 0, 0): 1, (1, 1, 1): 1})


def tensor_Tx() -> Tensor:
    return make_tensor((2, 2, 2), {(0, 0, 0): 1, (0, 1, 1): 1})


def tensor_Ty() -> Tensor:
    """Companion slice tensor |000> + |101> (party 1 fixed to 0)."""
    return make_tensor((2, 2, 2), {(0, 0, 0): 1, (1, 0, 1): 1})


def tensor_pair_ghz_4(r: int, i: int, j: int) -> Tensor:
    """4-party tensor supported on the diagonal of parties i,j (rank r)."""
    assert 0 <= i < j < 4
    dims = [1, 1, 1, 1]
    dims[i] = r
    dims[j] = r
    s = {}
    for a in range(r):
        idx = [0, 0, 0, 0]
        idx[i] = a
        idx[j] = a
        s[tuple(idx)] = 1
    return make_tensor(dims, s)


def direct_sum(T: Tensor, S: Tensor) -> Tensor:
    dimsT, suppT = T
    dimsS, suppS = S
    assert len(dimsT) == len(dimsS)
    dims = tuple(dimsT[i] + dimsS[i] for i in range(len(dimsT)))
    out: Dict[Tuple[int, ...], F] = {}
    for idx, amp in suppT.items():
        out[idx] = out.get(idx, F(0)) + amp
    for idx, amp in suppS.items():
        nidx = tuple(idx[i] + dimsT[i] for i in range(len(idx)))
        out[nidx] = out.get(nidx, F(0)) + amp
    return make_tensor(dims, out)


def kron(T: Tensor, S: Tensor) -> Tensor:
    dimsT, suppT = T
    dimsS, suppS = S
    assert len(dimsT) == len(dimsS)
    dims = tuple(dimsT[i] * dimsS[i] for i in range(len(dimsT)))
    out: Dict[Tuple[int, ...], F] = {}
    for i, a in suppT.items():
        for j, b in suppS.items():
            k = tuple(i[t] * dimsS[t] + j[t] for t in range(len(dimsT)))
            out[k] = out.get(k, F(0)) + a * b
    return make_tensor(dims, out)


def apply_local(T: Tensor, mats: Sequence[Sequence[Sequence[Any]]]) -> Tensor:
    """Apply local linear maps: ``mats[i][r][c]`` = coeff of old c in new r."""
    dims, supp = T
    assert len(mats) == len(dims)
    newdims = tuple(len(m) for m in mats)
    out: Dict[Tuple[int, ...], F] = {}
    for idx, amp in supp.items():
        choices = []
        for i in range(len(dims)):
            col = [F(mats[i][r][idx[i]]) for r in range(newdims[i])]
            choices.append([(r, v) for r, v in enumerate(col) if v != 0])
        for combo in product(*choices):
            nidx = tuple(c[0] for c in combo)
            val = amp
            for c in combo:
                val = val * c[1]
            out[nidx] = out.get(nidx, F(0)) + val
    return make_tensor(newdims, out)


# ---------------------------------------------------------------------------
# flattenings / profiles
# ---------------------------------------------------------------------------


def canonical_masks(k: int) -> List[int]:
    if k == 3:
        return list(MASKS_3)
    if k == 4:
        return list(MASKS_4)
    full = (1 << k) - 1
    return [m for m in range(1, full)
            if (m & 1) and m != full and m <= (full ^ m)]


def flatten_matrix(T: Tensor, mask: int):
    dims, supp = T
    k = len(dims)
    A = [i for i in range(k) if (mask >> i) & 1]
    B = [i for i in range(k) if not ((mask >> i) & 1)]
    da = 1
    for i in A:
        da *= dims[i]
    db = 1
    for i in B:
        db *= dims[i]
    M = [[F(0)] * db for _ in range(da)]
    for idx, amp in supp.items():
        ia = 0
        for i in A:
            ia = ia * dims[i] + idx[i]
        ib = 0
        for i in B:
            ib = ib * dims[i] + idx[i]
        M[ia][ib] += amp
    return M, da, db


def flatten_rank(T: Tensor, mask: int) -> int:
    M, _, _ = flatten_matrix(T, mask)
    return matrix_rank(M)


def flatten_report(T: Tensor, mask: int) -> Dict[str, Any]:
    """Rank and flatness of the reduced Gram matrix on the smaller side."""
    M, da, db = flatten_matrix(T, mask)
    r = matrix_rank(M)
    d = da if da <= db else db
    if da <= db:
        H = [[sum(M[i][t] * M[j][t] for t in range(db))
              for j in range(da)] for i in range(da)]
    else:
        H = [[sum(M[t][i] * M[t][j] for t in range(da))
              for j in range(db)] for i in range(db)]
    tr = sum(H[i][i] for i in range(d))
    H2 = [[sum(H[i][t] * H[t][j] for t in range(d))
           for j in range(d)] for i in range(d)]
    flat = all(r * H2[i][j] == tr * H[i][j]
               for i in range(d) for j in range(d))
    return {"mask": mask, "rank": r, "flat": flat, "trace": tr}


def profile(T: Tensor) -> List[Dict[str, Any]]:
    return [flatten_report(T, m) for m in canonical_masks(len(T[0]))]


def rank_vector(T: Tensor) -> List[int]:
    return [flatten_rank(T, m) for m in canonical_masks(len(T[0]))]


def all_cuts_flat(T: Tensor) -> bool:
    return all(x["flat"] for x in profile(T))


def support_size(T: Tensor) -> int:
    return len(T[1])


# ---------------------------------------------------------------------------
# rank-vector semiring operations on tuples
# ---------------------------------------------------------------------------


def vec_add(u: Sequence[int], v: Sequence[int]) -> Tuple[int, ...]:
    return tuple(a + b for a, b in zip(u, v))


def vec_mul(u: Sequence[int], v: Sequence[int]) -> Tuple[int, ...]:
    return tuple(a * b for a, b in zip(u, v))


# ---------------------------------------------------------------------------
# slice rank (3-party, Alman 2021 definition) and exact small certificates
# ---------------------------------------------------------------------------


def slice_rank_upper_by_flattening(T: Tensor) -> int:
    """Upper bound ``min_p R_p(T)``: rank-factorize the smallest flattening."""
    return min(flatten_rank(T, 1 << p) for p in range(3))


def is_slice_rank_one(T: Tensor) -> bool:
    """A nonzero 3-tensor has slice rank 1 iff some party flattening rank is 1."""
    return min(flatten_rank(T, 1 << p) for p in range(3)) == 1


def mixed_pair_matrices(T: Tensor, a: int, b: int) -> List[Matrix]:
    """Matrices ``A_k[i][j] = T[..i_a..j_b..k_c..]`` for the third party c."""
    dims, supp = T
    c = 3 - a - b
    mats = [zeros(dims[a], dims[b]) for _ in range(dims[c])]
    for idx, amp in supp.items():
        mats[idx[c]][idx[a]][idx[b]] += amp
    return mats


def mixed_pair_obstruction(T: Tensor, a: int, b: int) -> Dict[str, Any]:
    """Exact necessary-condition check for ``T = x_a-slice + x_b-slice``.

    Lemma (lane MF4-4): if ``T = u (x) M + v (x) N`` with ``u in V_a``,
    ``v in V_b`` nonzero, then for every third-party index ``k`` the matrix
    ``A_k`` satisfies ``A_k(v^perp) subset span(u)``.  Consequently:
      * rank(A_k) == 3 is impossible (image of v^perp has dim 2);
      * rank(A_k) == 2 forces ``ker(A_k) subset v^perp``, i.e. ``v . w_k = 0``
        for a nonzero kernel vector ``w_k in V_b``;
      * rank(A_k) <= 1 gives no linear condition on v.
    If the collected kernel vectors span V_b (matrix rank == dim V_b), no
    nonzero v exists and no mixed decomposition in modes (a,b) exists.
    """
    dims, _ = T
    mats = mixed_pair_matrices(T, a, b)
    ranks = [matrix_rank(M) for M in mats]
    out: Dict[str, Any] = {"modes": [a, b], "third": 3 - a - b,
                           "block_ranks": ranks}
    if any(r == 3 for r in ranks):
        out.update({"obstructed": True, "reason": "rank3_block"})
        return out
    kernels = []
    for M, r in zip(mats, ranks):
        if r == 0:
            continue
        if r == 2:
            for kvec in nullspace_rows(M, dims[b]):
                kernels.append(kvec)
        elif r == 1:
            out.update({"obstructed": False, "reason": "rank1_block"})
            return out
    if not kernels:
        out.update({"obstructed": False, "reason": "no_rank2_blocks"})
        return out
    # v must be orthogonal to every kernel basis vector
    kmat = [[kvec[j] for j in range(dims[b])] for kvec in kernels]
    krank = matrix_rank(kmat)
    out["kernel_matrix_rank"] = krank
    out["v_space_dim"] = dims[b] - krank
    if krank == dims[b]:
        out.update({"obstructed": True, "reason": "kernels_span_Vb"})
    else:
        out.update({"obstructed": False, "reason": "nonzero_v_space"})
    return out


def rank1_block_obstruction(T: Tensor, a: int, b: int) -> Dict[str, Any]:
    """Exact obstruction for mixed decompositions when all blocks have rank <=1.

    Write ``A_k = alpha_k beta_k^T`` (rank 1).  Then
    ``A_k(v^perp) = span(alpha_k)`` unless ``beta_k`` is parallel to ``v``
    (in which case the image is 0).  If the ``beta_k`` are linearly
    independent and every two ``alpha_k`` are independent, then at least
    ``(#blocks - 1) >= 2`` blocks have nonzero image and distinct lines, so no
    common line ``span(u)`` exists for any nonzero ``v``.
    """
    dims, _ = T
    mats = mixed_pair_matrices(T, a, b)
    ranks = [matrix_rank(M) for M in mats]
    out: Dict[str, Any] = {"modes": [a, b], "block_ranks": ranks}
    if any(r > 1 for r in ranks):
        out.update({"obstructed": False, "reason": "block_rank_gt_1"})
        return out
    alphas = []
    betas = []
    for M, r in zip(mats, ranks):
        if r == 0:
            continue
        # rank-1: find nonzero column -> alpha, nonzero row -> beta (scaled)
        ai = None
        bj = None
        for i in range(dims[a]):
            for j in range(dims[b]):
                if M[i][j] != 0:
                    ai, bj = i, j
                    break
            if ai is not None:
                break
        alpha = [M[i][bj] for i in range(dims[a])]
        beta = [M[ai][j] for j in range(dims[b])]
        alphas.append(alpha)
        betas.append(beta)
    if len(alphas) < 2:
        out.update({"obstructed": False, "reason": "too_few_blocks"})
        return out
    beta_rank = matrix_rank(betas)
    out["beta_rank"] = beta_rank
    out["b_dim"] = dims[b]
    alpha_indep = all(
        matrix_rank([alphas[i], alphas[j]]) == 2
        for i in range(len(alphas)) for j in range(i + 1, len(alphas)))
    out["alphas_pairwise_independent"] = alpha_indep
    obstructed = (beta_rank == dims[b] and alpha_indep and
                  len(alphas) - 1 >= 2)
    out["obstructed"] = obstructed
    out["reason"] = ("rank1_blocks_span" if obstructed else "unclassified")
    return out


def slice_rank_max_2_obstruction(T: Tensor) -> Dict[str, Any]:
    """Certify ``slice_rank(T) >= 3`` from flattenings and mixed obstructions.

    Applies when every party flattening rank is >= 3 (ruling out slice rank
    <= 2 concentrated in one mode) and every mixed mode pair is obstructed by
    rank-2 blocks (``mixed_pair_obstruction``) or rank-1 blocks
    (``rank1_block_obstruction``).  Returns exact certificate dict.
    """
    flats = [flatten_rank(T, 1 << p) for p in range(3)]
    out: Dict[str, Any] = {"party_flattening_ranks": flats,
                           "pairs": {}}
    if any(r < 3 for r in flats):
        out["certified_ge_3"] = False
        out["reason"] = "some_singleton_flattening_rank_lt_3"
        return out
    all_obstructed = True
    for a, b in ((0, 1), (0, 2), (1, 2)):
        obs = mixed_pair_obstruction(T, a, b)
        if not obs["obstructed"]:
            obs = rank1_block_obstruction(T, a, b)
        out["pairs"][f"{a},{b}"] = obs
        if not obs["obstructed"]:
            all_obstructed = False
    out["certified_ge_3"] = all_obstructed
    out["reason"] = "all_mixed_pairs_obstructed" if all_obstructed else "open_pair"
    return out


# ---------------------------------------------------------------------------
# Koszul flattenings (Landsberg-Ottaviani; Guan; exact formula)
# ---------------------------------------------------------------------------


def regroup_tensor(T: Tensor, groups: Sequence[Sequence[int]]) -> Tensor:
    dims, supp = T
    newdims = []
    for g in groups:
        d = 1
        for i in g:
            d *= dims[i]
        newdims.append(d)
    out: Dict[Tuple[int, ...], F] = {}
    for idx, amp in supp.items():
        nidx = []
        for g in groups:
            v = 0
            for i in g:
                v = v * dims[i] + idx[i]
            nidx.append(v)
        key = tuple(nidx)
        out[key] = out.get(key, F(0)) + amp
    return make_tensor(newdims, out)


def _wedge_sign(comp: Sequence[int], i: int):
    """Return ``(sign, sorted_tuple)`` for ``a_i ^ omega_comp`` or ``None``."""
    if i in comp:
        return None
    arr = [i] + list(comp)
    sign = 1
    for a in range(len(arr)):
        for b in range(a + 1, len(arr)):
            if arr[a] > arr[b]:
                arr[a], arr[b] = arr[b], arr[a]
                sign = -sign
    return sign, tuple(arr)


def koszul_flattening_matrix(T3: Tensor, p: int,
                             precompute: Optional[Dict[str, Any]] = None
                             ) -> Matrix:
    """Matrix of ``K_p: Lambda^p A (x) B^* -> Lambda^{p+1} A (x) C``.

    ``T3`` has dims ``(da, db, dc)``.  Basis convention follows
    Landsberg-Ottaviani: ``omega (x) beta |-> sum_{i,j,k} T^{ijk}
    beta(b_j) (a_i ^ omega) (x) c_k`` for ``omega`` in the ``p``-th exterior
    power basis and ``beta`` in the dual basis of ``B``.
    """
    dims, supp = T3
    da, db, dc = dims
    Acomp = list(combinations(range(da), p))
    Bcomp = list(combinations(range(da), p + 1))
    ncols = len(Acomp) * db
    nrows = len(Bcomp) * dc
    rows = [[F(0)] * ncols for _ in range(nrows)]
    Bidx = {c: i for i, c in enumerate(Bcomp)}
    wedge = {}
    for oi, comp in enumerate(Acomp):
        for i in range(da):
            wedge[(oi, i)] = _wedge_sign(comp, i)
    for (i, j, k), amp in supp.items():
        for oi in range(len(Acomp)):
            res = wedge[(oi, i)]
            if res is None:
                continue
            sign, newcomp = res
            rows[Bidx[newcomp] * dc + k][oi * db + j] += amp * sign
    return rows


def koszul_rank(T3: Tensor, p: int) -> int:
    if p < 0 or p > min(T3[0]):
        return 0
    M = koszul_flattening_matrix(T3, p)
    ncols = len(M[0]) if M else 0
    if ncols == 0 or not M:
        return 0
    return matrix_rank(M)


# ---------------------------------------------------------------------------
# 4-party rank-vector basis tensors
# ---------------------------------------------------------------------------


def four_party_basis_tensors() -> List[Dict[str, Any]]:
    """The seven explicit 4-party tensors whose rank vectors form a Q-basis.

    ``unit1`` is ``<1>_4`` (dims 1) and the six others are rank-2 pair GHZ
    tensors on each unordered pair of parties (dims 2 on the pair, 1 off it).
    """
    out = []
    T = tensor_unit(1, 4)
    out.append({"name": "unit1", "tensor": T,
                "rank_vector": rank_vector(T)})
    for i in range(4):
        for j in range(i + 1, 4):
            T = tensor_pair_ghz_4(2, i, j)
            out.append({"name": f"pair{i}{j}_2", "tensor": T,
                        "rank_vector": rank_vector(T)})
    return out


def four_party_rank_vector_basis() -> Dict[str, Any]:
    items = four_party_basis_tensors()
    vectors = [it["rank_vector"] for it in items]
    mat = [[F(x) for x in v] for v in vectors]
    det = det_matrix(mat)
    inv = inverse_matrix(mat) if det != 0 else None
    return {
        "names": [it["name"] for it in items],
        "vectors": vectors,
        "matrix": [[str(x) for x in row] for row in mat],
        "determinant": str(det),
        "inverse_exists": inv is not None,
        "inverse": [[str(x) for x in row] for row in inv] if inv else None,
    }
