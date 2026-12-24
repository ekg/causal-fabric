"""Exact core for Round-18 lane ``round18_spectral_monotones2``.

Owned lane paths only.  All arithmetic is exact: Python ``int`` and
:class:`fractions.Fraction`.  No floating point, randomness, wall clock,
third-party numerical library or sibling-lane import occurs in this module,
``sections.py``, ``run_all.py``, ``data/results.json`` or ``manifest.json``.

Conventions
-----------
* A ``k``-tensor is ``(dims, supp)`` with ``supp`` a dict from index tuples to
  nonzero exact amplitudes; global nonzero scaling never changes any invariant
  used here.
* Canonical masks for ``k`` parties are the odd masks containing party 0 and
  not equal to the full mask: ``k=3 -> (1,3,5)``, ``k=4 -> (1,3,5,7,9,11,13)``.
  Bit ``i`` is party ``i``.
* A slicing scheme is ``(row, col, fixed)``: a partition of the leg set, with
  ``row``/``col`` indexing the slices' matrix rows/columns and ``fixed``
  labelling the slices.  Primary schemes used throughout:
  ``THREE_PARTY_SCHEME = ((1,2),(0,))`` (row parties 1,2; fixed party 0) and
  ``FOUR_PARTY_SCHEME = ((0,1),(2,3))``.  Slice-space dimension equals the
  flattening rank across the bipartition ``{row} u {col} | fixed``.
* All rank/determinant/normal-form computations are exact over ``Q``.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

F = Fraction
Matrix = List[List[F]]
Tensor = Tuple[Tuple[int, ...], Dict[Tuple[int, ...], F]]

THREE_PARTY_SCHEME = ((1, 2), (0,))
FOUR_PARTY_SCHEME = ((0, 1), (2, 3))


# ---------------------------------------------------------------------------
# exact rational linear algebra
# ---------------------------------------------------------------------------


def zeros(d: int, e: Optional[int] = None) -> Matrix:
    e = d if e is None else e
    return [[F(0)] * e for _ in range(d)]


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
        Ci = C[i]
        for t in range(k):
            a = Ai[t]
            if a:
                Bt = B[t]
                for j in range(n):
                    b = Bt[j]
                    if b:
                        Ci[j] += F(a) * F(b)
    return C


def mat_sub(A: Sequence[Sequence[Any]], B: Sequence[Sequence[Any]]) -> Matrix:
    return [[F(A[i][j]) - F(B[i][j]) for j in range(len(A[0]))]
            for i in range(len(A))]


def mat_scale(A: Sequence[Sequence[Any]], c: Any) -> Matrix:
    c = F(c)
    return [[c * F(x) for x in row] for row in A]


def transpose(A: Sequence[Sequence[Any]]) -> Matrix:
    if not A:
        return []
    return [[F(A[i][j]) for i in range(len(A))] for j in range(len(A[0]))]


def flat(M: Sequence[Sequence[Any]]) -> List[F]:
    return [F(M[i][j]) for i in range(len(M)) for j in range(len(M[0]))]


def rref(rows: Sequence[Sequence[Any]], ncols: int):
    """Reduced row echelon form over Q.  Returns ``(red_rows, pivots)``."""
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


def rank_rows(rows: Sequence[Sequence[Any]], ncols: int) -> int:
    if not rows:
        return 0
    red, _ = rref(rows, ncols)
    return len(red)


def matrix_rank(A: Sequence[Sequence[Any]]) -> int:
    if not A:
        return 0
    return rank_rows(A, len(A[0]))


def det_matrix(A: Sequence[Sequence[Any]]) -> F:
    """Exact determinant over Q by Gaussian elimination."""
    n = len(A)
    if n == 0:
        return F(1)
    M = [[F(x) for x in row] for row in A]
    sign = 1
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
            sign = -sign
        pv = M[c][c]
        det *= pv
        for i in range(c + 1, n):
            f = M[i][c] / pv
            if f:
                for j in range(c, n):
                    M[i][j] -= f * M[c][j]
    return det * sign


def nullspace_rows(rows: Sequence[Sequence[Any]], ncols: int) -> List[List[F]]:
    """Basis of the nullspace of the row system ``rows`` (row vectors)."""
    if not rows:
        return [[F(1) if t == i else F(0) for t in range(ncols)]
                for i in range(ncols)]
    red, piv = rref(rows, ncols)
    pset = set(piv)
    free = [c for c in range(ncols) if c not in pset]
    basis: List[List[F]] = []
    for f in free:
        v = [F(0)] * ncols
        v[f] = F(1)
        for row, p in zip(red, piv):
            v[p] = -row[f]
        basis.append(v)
    return basis


def solve_linear(A: Sequence[Sequence[Any]], b: Sequence[Any]):
    """One solution of ``A x = b`` over Q, or None if inconsistent."""
    m = len(A)
    n = len(A[0]) if A else 0
    aug = [[F(A[i][j]) for j in range(n)] + [F(b[i])] for i in range(m)]
    red, piv = rref(aug, n + 1)
    for row in red:
        if all(row[j] == 0 for j in range(n)) and row[n] != 0:
            return None
    x = [F(0)] * n
    for row, p in zip(red, piv):
        if p < n:
            x[p] = row[n]
    return x


def space_span_equal(W1: Sequence[Matrix], W2: Sequence[Matrix],
                     dr: int, dc: int) -> bool:
    v1 = [flat(M) for M in W1]
    v2 = [flat(M) for M in W2]
    r1 = rank_rows(v1, dr * dc)
    r2 = rank_rows(v2, dr * dc)
    rb = rank_rows(v1 + v2, dr * dc)
    return r1 == r2 == rb


# ---------------------------------------------------------------------------
# tensors and exact tensor operations
# ---------------------------------------------------------------------------


def make_tensor(dims: Sequence[int], supp: Dict[Tuple[int, ...], Any]) -> Tensor:
    return (tuple(int(d) for d in dims),
            {tuple(int(i) for i in k): F(v) for k, v in supp.items() if F(v) != 0})


def _g2add(a: int, b: int) -> int:
    return (((a >> 1) ^ (b >> 1)) << 1) | ((a & 1) ^ (b & 1))


def _bits(a: int) -> Tuple[int, int]:
    return ((a >> 1) & 1, a & 1)


def _gf4_mul(x: int, y: int) -> int:
    """GF(4) multiplication: low bit + high bit * omega, omega^2 = omega + 1."""
    a0, a1 = x & 1, x >> 1
    b0, b1 = y & 1, y >> 1
    c0 = (a0 * b0) ^ (a1 * b1)
    c1 = (a0 * b1) ^ (a1 * b0) ^ (a1 * b1)
    return (c1 << 1) | c0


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


def tensor_unit(r: int, k: int, d: int) -> Tensor:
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
    """T_sk = sum_a e_a (x) A_a with A_a a basis of skew 3x3 matrices."""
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
    return make_tensor((2, 2, 2), {(0, 1, 1): 1, (1, 0, 1): 1, (1, 1, 0): 1})


def tensor_Td() -> Tensor:
    return make_tensor((2, 2, 2), {(0, 0, 0): 1, (1, 1, 1): 1})


def tensor_Tx() -> Tensor:
    return make_tensor((2, 2, 2), {(0, 0, 0): 1, (0, 1, 1): 1})


def tensor_rankvec_221() -> Tensor:
    """Canonical cut-rank vector (2,2,1)."""
    return make_tensor((2, 2, 2), {(0, 0, 0): 1, (1, 0, 1): 1})


def tensor_rankvec_212() -> Tensor:
    """Canonical cut-rank vector (2,1,2)."""
    return make_tensor((2, 2, 2), {(0, 0, 0): 1, (1, 1, 0): 1})


def tensor_rankvec_122() -> Tensor:
    """Canonical cut-rank vector (1,2,2)."""
    return make_tensor((2, 2, 2), {(0, 0, 0): 1, (0, 1, 1): 1})


def tensor_x321() -> Tensor:
    """Profile (3,2,2), used for max-rank axiom witness."""
    return make_tensor((3, 2, 2), {(0, 0, 0): 1, (1, 0, 1): 1, (2, 1, 0): 1})


def tensor_y232() -> Tensor:
    """Profile (2,3,2), used for max-rank axiom witness."""
    return make_tensor((2, 2, 3), {(0, 0, 0): 1, (1, 0, 1): 1, (0, 1, 2): 1})


def direct_sum(T: Tensor, S: Tensor) -> Tensor:
    dimsT, suppT = T
    dimsS, suppS = S
    assert len(dimsT) == len(dimsS)
    dims = tuple(dimsT[i] + dimsS[i] for i in range(len(dimsT)))
    out: Dict[Tuple[int, ...], F] = {}
    for idx, amp in suppT.items():
        out[idx] = amp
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
    """Apply local maps ``mats[i]`` (rows = new basis, cols = old basis)."""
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


def support_size(T: Tensor) -> int:
    return len(T[1])


def support_is_full_box(T: Tensor) -> bool:
    dims, supp = T
    total = 1
    for d in dims:
        total *= d
    if len(supp) != total:
        return False
    all_idx = set(product(*[range(d) for d in dims]))
    return set(supp.keys()) == all_idx


# ---------------------------------------------------------------------------
# flattenings, profiles, flatness, balancedness
# ---------------------------------------------------------------------------


def canonical_masks(k: int) -> List[int]:
    if k == 3:
        return [1, 3, 5]
    if k == 4:
        return [1, 3, 5, 7, 9, 11, 13]
    masks = []
    full = (1 << k) - 1
    for m in range(1, full):
        if (m & 1) and m != full and m <= (full ^ m):
            masks.append(m)
    return masks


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


def flatten_report(T: Tensor, mask: int) -> Dict[str, Any]:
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
    return [x["rank"] for x in profile(T)]


def all_cuts_flat(T: Tensor) -> bool:
    return all(x["flat"] for x in profile(T))


def is_balanced(T: Tensor) -> bool:
    dims = T[0]
    for i, d in enumerate(dims):
        rep = flatten_report(T, 1 << i)
        if rep["rank"] != d or not rep["flat"]:
            return False
    return True


# ---------------------------------------------------------------------------
# slicing schemes, slice spaces, maxrank / ncrank
# ---------------------------------------------------------------------------


def canonical_partitions(k: int) -> List[Tuple[Tuple[int, ...], Tuple[int, ...], Tuple[int, ...]]]:
    seen = []
    for assign in product((0, 1, 2), repeat=k):
        row = tuple(i for i, a in enumerate(assign) if a == 0)
        col = tuple(i for i, a in enumerate(assign) if a == 1)
        fixed = tuple(i for i, a in enumerate(assign) if a == 2)
        if not row or not col:
            continue
        if row > col:
            continue
        key = (row, col, fixed)
        if key not in seen:
            seen.append(key)
    return sorted(seen)


def slice_space(T: Tensor, row: Sequence[int], col: Sequence[int],
                fixed: Sequence[int]):
    """Return ``(basis, dr, dc, dimW)`` for the slicing scheme."""
    dims, supp = T
    dr = 1
    for i in row:
        dr *= dims[i]
    dc = 1
    for j in col:
        dc *= dims[j]
    slices: Dict[Tuple[int, ...], Matrix] = {}
    for idx, amp in supp.items():
        key = tuple(idx[i] for i in fixed)
        if key not in slices:
            slices[key] = [[F(0)] * dc for _ in range(dr)]
        r = 0
        for i in row:
            r = r * dims[i] + idx[i]
        q = 0
        for j in col:
            q = q * dims[j] + idx[j]
        slices[key][r][q] += amp
    basis: List[Matrix] = []
    vecs: List[List[F]] = []
    for M in slices.values():
        v = flat(M)
        if rank_rows(vecs + [v], dr * dc) > len(vecs):
            vecs.append(v)
            basis.append(M)
    return basis, dr, dc, len(basis)


def rank_of_combination(W: Sequence[Matrix], coeffs: Sequence[Any],
                        dr: int, dc: int) -> int:
    M = [[sum(F(coeffs[k]) * W[k][i][j] for k in range(len(W)))
          for j in range(dc)] for i in range(dr)]
    return matrix_rank(M) if M else 0


def combination_matrix(W: Sequence[Matrix], coeffs: Sequence[Any],
                       dr: int, dc: int) -> Matrix:
    return [[sum(F(coeffs[k]) * W[k][i][j] for k in range(len(W)))
             for j in range(dc)] for i in range(dr)]


def all_skew(W: Sequence[Matrix], dr: int, dc: int) -> bool:
    if dr != dc:
        return False
    for M in W:
        T = transpose(M)
        for i in range(dr):
            for j in range(dc):
                if T[i][j] != -M[i][j]:
                    return False
    return True


def bracket_grid(W: Sequence[Matrix], dr: int, dc: int,
                 bound: int = 1):
    """Enumerate nonzero coefficient tuples in ``[-bound,bound]^dimW``."""
    d = len(W)
    vals = list(range(-bound, bound + 1))
    for coeffs in product(vals, repeat=d):
        if all(c == 0 for c in coeffs):
            continue
        yield coeffs


def rank_grid_counts(W: Sequence[Matrix], dr: int, dc: int,
                     bound: int = 1) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for coeffs in bracket_grid(W, dr, dc, bound=bound):
        r = rank_of_combination(W, coeffs, dr, dc)
        key = str(r)
        counts[key] = counts.get(key, 0) + 1
    return dict(sorted(counts.items(), key=lambda kv: int(kv[0])))


def maxrank_witness_search(W: Sequence[Matrix], dr: int, dc: int,
                           bound: int = 1):
    """Deterministic bounded search.  Returns (best_rank, coeffs or None)."""
    best = 0
    best_coeffs = None
    ambient = min(dr, dc)
    # deterministic structured candidates first
    cand_list: List[List[int]] = []
    d = len(W)
    cand_list.append([1] * d)
    cand_list.append([1 if k % 2 == 0 else -1 for k in range(d)])
    cand_list.append([k + 1 for k in range(d)])
    for k in range(d):
        v = [0] * d
        v[k] = 1
        cand_list.append(v)
    for v in cand_list:
        r = rank_of_combination(W, v, dr, dc)
        if r > best:
            best = r
            best_coeffs = v
        if best == ambient:
            return best, best_coeffs
    if d <= 4:
        for coeffs in bracket_grid(W, dr, dc, bound=bound):
            r = rank_of_combination(W, coeffs, dr, dc)
            if r > best:
                best = r
                best_coeffs = list(coeffs)
            if best == ambient:
                return best, best_coeffs
    return best, best_coeffs


def common_support(W: Sequence[Matrix], dr: int, dc: int):
    """Active row and column index sets of a matrix space."""
    rows = set()
    cols = set()
    for M in W:
        for i in range(dr):
            for j in range(dc):
                if M[i][j] != 0:
                    rows.add(i)
                    cols.add(j)
    return sorted(rows), sorted(cols)


def maxrank_analysis(W: Sequence[Matrix], dr: int, dc: int) -> Dict[str, Any]:
    """Exact maxrank determination with declared certificate type.

    Supported exact certificates: single-matrix space; full matrix space;
    explicit witness attaining the ambient upper bound ``min(dr,dc)``;
    explicit witness plus structural upper bound (common row/column support
    or 3x3 skew-symmetry).
    """
    ambient = min(dr, dc)
    dimW = len(W)
    active_rows, active_cols = common_support(W, dr, dc)
    support_upper = min(len(active_rows), len(active_cols))
    out: Dict[str, Any] = {"dimW": dimW, "dr": dr, "dc": dc,
                           "ambient_upper": ambient,
                           "active_rows": active_rows,
                           "active_cols": active_cols,
                           "support_upper": support_upper}
    if dimW == 0:
        out.update({"maxrank": 0, "certificate": {"type": "zero_space"}})
        return out
    if dimW == 1:
        r = matrix_rank(W[0])
        out.update({"maxrank": r,
                    "certificate": {"type": "single_matrix", "rank": r}})
        return out
    if dimW == dr * dc:
        cert: Dict[str, Any] = {"type": "full_matrix_space",
                                "ambient_upper": ambient}
        if dr == dc:
            target = eye(dr)
            coeff = solve_linear([flat(M) for M in W], flat(target))
            if coeff is not None:
                cert["identity_coefficients"] = [str(x) for x in coeff]
                cert["identity_det"] = str(det_matrix(combination_matrix(W, coeff, dr, dc)))
        out.update({"maxrank": ambient, "certificate": cert})
        return out
    best, coeffs = maxrank_witness_search(W, dr, dc, bound=1)
    if best == ambient:
        cert = {"type": "ambient_witness",
                "witness_coefficients": [int(x) for x in coeffs] if coeffs is not None else None,
                "witness_rank": best}
        if dr == dc and coeffs is not None:
            M = combination_matrix(W, coeffs, dr, dc)
            cert["witness_det"] = str(det_matrix(M))
        out.update({"maxrank": best, "certificate": cert})
        return out
    if support_upper < ambient and best == support_upper:
        cert = {"type": "structural_upper_and_witness",
                "structural_upper": support_upper,
                "reason": "all elements supported on active_rows x active_cols",
                "witness_coefficients": [int(x) for x in coeffs] if coeffs is not None else None,
                "witness_rank": best}
        out.update({"maxrank": best, "certificate": cert})
        return out
    if all_skew(W, dr, dc) and dr == 3:
        # Every element is skew-symmetric; over char != 2 det(A) = det(-A^T)
        # = -det(A), hence det = 0 and rank <= 2.  A rank-2 witness is found.
        if best == 2:
            cert = {"type": "structural_upper_and_witness",
                    "structural_upper": 2,
                    "reason": "skew-symmetric 3x3: det=0 over Q, rank<=2",
                    "witness_coefficients": [int(x) for x in coeffs] if coeffs is not None else None,
                    "witness_rank": best}
            out.update({"maxrank": 2, "certificate": cert})
            return out
    out.update({"maxrank": None,
                "certificate": {"type": "unresolved", "best_found": best,
                                "coeffs": [int(x) for x in coeffs] if coeffs is not None else None}})
    return out


def blowup_element(W: Sequence[Matrix], S_list: Sequence[Matrix]) -> Matrix:
    """Sum_k W[k] (x) S_list[k]; exact block matrix."""
    d = len(W[0])
    k = len(W)
    assert len(S_list) == k
    e = len(S_list[0])
    out = [[F(0)] * (d * e) for _ in range(d * e)]
    for t in range(k):
        for i in range(d):
            for j in range(d):
                a = W[t][i][j]
                if not a:
                    continue
                for r in range(e):
                    for c in range(e):
                        out[i * e + r][j * e + c] += a * S_list[t][r][c]
    return out


def skew_blowup_certificate(W: Sequence[Matrix]) -> Dict[str, Any]:
    """DM18 Example 1.6 style d=2 blow-up for the 3x3 skew space."""
    S = [
        [[F(1), F(0)], [F(0), F(0)]],
        [[F(0), F(1)], [F(1), F(0)]],
        [[F(0), F(0)], [F(0), F(1)]],
    ]
    best: Dict[str, Any] = {"d": 2}
    order = [0, 1, 2]
    # Try the declared basis order first, then deterministic permutations.
    from itertools import permutations
    for perm in [tuple(order)] + list(permutations(order)):
        bu = blowup_element(W, [S[perm[t]] for t in range(3)])
        r = matrix_rank(bu)
        if best.get("rank", -1) < r:
            best = {"d": 2, "rank": r,
                    "S_permutation": list(perm),
                    "ratio_numerator": r, "ratio_denominator": 2}
        if r == 6:
            break
    return best


def ncrank_analysis(W: Sequence[Matrix], dr: int, dc: int,
                    maxrank_info: Dict[str, Any]) -> Dict[str, Any]:
    ambient = min(dr, dc)
    maxrank = maxrank_info["maxrank"]
    dimW = len(W)
    if maxrank == ambient:
        return {"ncrank": ambient,
                "certificate": "maxrank=ambient and blow-up bound ncrk<=ambient"}
    if dimW == 1:
        return {"ncrank": maxrank,
                "certificate": "single matrix: rk(W{d})/d = rank(A)"}
    active_rows, active_cols = common_support(W, dr, dc)
    support_upper = min(len(active_rows), len(active_cols))
    if support_upper < ambient and maxrank == support_upper:
        return {"ncrank": maxrank,
                "certificate": "active_rows x active_cols support gives blow-up upper maxrank"}
    if all_skew(W, dr, dc) and dr == 3 and maxrank == 2:
        bu = skew_blowup_certificate(W)
        assert bu["rank"] == 6, bu
        return {"ncrank": 3,
                "certificate": "explicit d=2 blow-up rank 6 gives ncrk>=3; ambient<=3",
                "blowup": bu}
    return {"ncrank": None,
            "certificate": "unresolved"}


def slice_space_audit(T: Tensor, row: Sequence[int], col: Sequence[int],
                      fixed: Sequence[int]) -> Dict[str, Any]:
    W, dr, dc, dimW = slice_space(T, row, col, fixed)
    mr = maxrank_analysis(W, dr, dc)
    nr = ncrank_analysis(W, dr, dc, mr)
    # Flattening rank of the bipartition (row u col) | fixed
    mask = 0
    for i in row:
        mask |= 1 << i
    for j in col:
        mask |= 1 << j
    flat_rank = flatten_report(T, mask)["rank"]
    return {"dimW": dimW, "maxrank": mr["maxrank"],
            "maxrank_certificate": mr["certificate"],
            "ncrank": nr["ncrank"],
            "ncrank_certificate": nr["certificate"],
            "cut_mask": mask, "cut_flattening_rank": flat_rank,
            "dimW_equals_cut_rank": dimW == flat_rank}


# ---------------------------------------------------------------------------
# slice algebra (noncommutative / ideal invariant candidates)
# ---------------------------------------------------------------------------


def _vecs_to_mats(vecs: Sequence[Sequence[F]], d: int) -> List[Matrix]:
    return [[[vecs[k][i * d + j] for j in range(d)] for i in range(d)]
            for k in range(len(vecs))]


def slice_algebra_report(T: Tensor, row: Sequence[int], col: Sequence[int],
                         fixed: Sequence[int]) -> Dict[str, Any]:
    W, dr, dc, dimW = slice_space(T, row, col, fixed)
    if dr != dc:
        return {"rectangular": True, "dr": dr, "dc": dc, "dimL": dimW}
    d = dr
    # commutator span of the slice-space basis
    comm_vecs: List[List[F]] = []
    for i in range(len(W)):
        for j in range(i + 1, len(W)):
            AB = mat_mul(W[i], W[j])
            BA = mat_mul(W[j], W[i])
            C = mat_sub(AB, BA)
            comm_vecs.append(flat(C))
    comm_dim = rank_rows(comm_vecs, d * d) if comm_vecs else 0

    I = eye(d)
    # unital algebra closure (adds identity)
    u_vecs: List[List[F]] = []
    u_mats: List[Matrix] = []

    def add_u(M: Matrix) -> bool:
        v = flat(M)
        if rank_rows(u_vecs + [v], d * d) > len(u_vecs):
            u_vecs.append(v)
            u_mats.append(M)
            return True
        return False

    for M in [I] + list(W):
        add_u(M)
    if len(u_vecs) < d * d:
        frontier = [M for M in u_mats]
        for _ in range(24):
            if len(u_vecs) == d * d or not frontier:
                break
            new_frontier = []
            cur = list(u_mats)
            for A in frontier:
                for B in cur:
                    P = mat_mul(A, B)
                    if add_u(P):
                        new_frontier.append(P)
            frontier = new_frontier
    # nonunital algebra closure
    n_vecs: List[List[F]] = []
    n_mats: List[Matrix] = []

    def add_n(M: Matrix) -> bool:
        v = flat(M)
        if rank_rows(n_vecs + [v], d * d) > len(n_vecs):
            n_vecs.append(v)
            n_mats.append(M)
            return True
        return False

    for M in W:
        add_n(M)
    if len(n_vecs) < d * d:
        frontier = list(n_mats)
        for _ in range(24):
            if len(n_vecs) == d * d or not frontier:
                break
            new_frontier = []
            cur = list(n_mats)
            for A in frontier:
                for B in cur:
                    P = mat_mul(A, B)
                    if add_n(P):
                        new_frontier.append(P)
            frontier = new_frontier

    # centre dimension of the unital algebra
    m = len(u_mats)
    eqs: List[List[F]] = []
    for U in u_mats:
        for i in range(d):
            for j in range(d):
                rowcoef: List[F] = []
                for Bk in u_mats:
                    BU = mat_mul(Bk, U)
                    UB = mat_mul(U, Bk)
                    rowcoef.append(BU[i][j] - UB[i][j])
                if any(x != 0 for x in rowcoef):
                    eqs.append(rowcoef)
    centre_dim = m - rank_rows(eqs, m) if m else 0

    return {
        "dimL": len(W), "dr": dr, "dc": dc,
        "dimA_unital": len(u_mats),
        "dimA_nonunital": len(n_mats),
        "centre_dim": centre_dim,
        "commutator_span_dim": comm_dim,
        "closed_unital": len(u_mats) == d * d or not frontier,
    }


# ---------------------------------------------------------------------------
# minimal rank and rank-locus (bounded exact grids)
# ---------------------------------------------------------------------------


def minrank_report(T: Tensor, row: Sequence[int], col: Sequence[int],
                   fixed: Sequence[int], bound: int = 1) -> Dict[str, Any]:
    W, dr, dc, dimW = slice_space(T, row, col, fixed)
    counts = rank_grid_counts(W, dr, dc, bound=bound) if dimW <= 4 else None
    min_grid = None
    if counts:
        min_grid = min(int(k) for k in counts.keys())
    return {"dimW": dimW, "dr": dr, "dc": dc,
            "grid_bound": bound,
            "grid_rank_counts_nonzero": counts,
            "grid_minrank": min_grid}


def m2_structure_check(W: Sequence[Matrix], dr: int, dc: int) -> bool:
    """Check span(W) = {A (x) I_2 : A in Mat_2} in Mat_4."""
    if dr != 4 or dc != 4:
        return False
    I2 = eye(2)
    basis_A = []
    for i in range(2):
        for j in range(2):
            A = zeros(2)
            A[i][j] = F(1)
            basis_A.append(A)
    model = []
    for A in basis_A:
        M = [[F(0)] * 4 for _ in range(4)]
        for i in range(2):
            for j in range(2):
                for r in range(2):
                    for c in range(2):
                        M[i * 2 + r][j * 2 + c] = A[i][j] * I2[r][c]
        model.append(M)
    return space_span_equal(W, model, 4, 4)


def s_prime_structure_check(W: Sequence[Matrix], dr: int, dc: int) -> bool:
    if dr != 3 or dc != 3:
        return False
    # General element is M(alpha,beta,gamma):
    # [[alpha, beta, 0], [0, alpha, gamma], [gamma, 0, beta]]
    model = [
        [[F(1), F(0), F(0)], [F(0), F(1), F(0)], [F(0), F(0), F(0)]],
        [[F(0), F(1), F(0)], [F(0), F(0), F(0)], [F(0), F(0), F(1)]],
        [[F(0), F(0), F(0)], [F(0), F(0), F(1)], [F(1), F(0), F(0)]],
    ]
    return space_span_equal(W, model, 3, 3)


def u3_structure_check(W: Sequence[Matrix], dr: int, dc: int) -> bool:
    if dr != 3 or dc != 3:
        return False
    model = [
        [[F(0), F(0), F(0)], [F(0), F(1), F(0)], [F(0), F(0), F(1)]],
        [[F(0), F(1), F(0)], [F(1), F(0), F(0)], [F(0), F(0), F(0)]],
        [[F(0), F(0), F(1)], [F(0), F(0), F(0)], [F(1), F(0), F(0)]],
    ]
    return space_span_equal(W, model, 3, 3)


# ---------------------------------------------------------------------------
# sheaf-like kernel incidence iota
# ---------------------------------------------------------------------------


def left_kernel_of_cut(T: Tensor, mask: int):
    M, da, db = flatten_matrix(T, mask)
    if da == 0:
        return [], 0
    MT = [[M[i][j] for i in range(da)] for j in range(db)]
    return nullspace_rows(MT, da), da


def iota_kernel_incidence(T: Tensor, S_parties: Sequence[int],
                          Tbig_parties: Sequence[int]) -> int:
    S = tuple(sorted(S_parties))
    Tbig = tuple(sorted(Tbig_parties))
    assert set(S).issubset(set(Tbig))
    dims = T[0]
    D = tuple(sorted(set(Tbig) - set(S)))
    kS, daS = left_kernel_of_cut(T, sum(1 << i for i in S))
    kT, daT = left_kernel_of_cut(T, sum(1 << i for i in Tbig))
    dD = 1
    for i in D:
        dD *= dims[i]
    emb: List[List[F]] = []
    for v in kS:
        for q in range(dD):
            idxD = []
            qq = q
            for i in reversed(D):
                idxD.append(qq % dims[i])
                qq //= dims[i]
            idxD = list(reversed(idxD))
            vec = [F(0)] * daT
            for a in range(daS):
                aa = []
                qq = a
                for i in reversed(S):
                    aa.append(qq % dims[i])
                    qq //= dims[i]
                aa = list(reversed(aa))
                full: Dict[int, int] = {i: aa[j] for j, i in enumerate(S)}
                for j, i in enumerate(D):
                    full[i] = idxD[j]
                idx = 0
                for i in Tbig:
                    idx = idx * dims[i] + full[i]
                vec[idx] = v[a]
            emb.append(vec)
    rT = rank_rows(kT, daT)
    rE = rank_rows(emb, daT) if emb else 0
    rBoth = rank_rows(kT + emb, daT)
    return rT + rE - rBoth


# ---------------------------------------------------------------------------
# explicit filter witnesses and support no-go witnesses
# ---------------------------------------------------------------------------


def filter_witness_2x2():
    I2 = eye(2)
    B = [[F(1), F(1)], [F(1), F(2)]]  # det 1
    return I2, B


def support_no_go_witnesses():
    H = [[F(1), F(1)], [F(1), F(-1)]]
    D = [[F(1), F(0)], [F(0), F(2)]]
    T = apply_local(tensor_unit(2, 3, 2), [H, H, D])
    R = make_tensor((2, 2, 2), {idx: 1 for idx in product(range(2), repeat=3)})
    L = [[F(1), F(0)], [F(1), F(1)]]  # det 1, maps |0> -> (1,1)
    R_gl = apply_local(make_tensor((2, 2, 2), {(0, 0, 0): 1}), [L, L, L])
    return {"T_image": T, "R_full_support": R, "R_from_unit": R_gl,
            "H": H, "D": D, "L": L}


def support_monotonicity_witness():
    A = [[F(1), F(0)], [F(1), F(0)]]  # maps |0> -> (1,1); rank 1
    I = eye(2)
    T = make_tensor((2, 2, 2), {(0, 0, 0): 1})
    S = apply_local(T, [A, I, I])
    return T, S, A


def support_gl_witness():
    H = [[F(1), F(1)], [F(1), F(-1)]]
    T = make_tensor((2, 2, 2), {(0, 0, 0): 1})
    S = apply_local(T, [H, H, H])
    return T, S, H
