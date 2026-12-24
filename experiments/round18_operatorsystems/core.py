"""Exact core for Round-18 lane ``round18_operatorsystems``.

Owned lane paths only.  All arithmetic is exact: Python ``int`` and
:class:`fractions.Fraction`.  No floating point, randomness, wall clock,
third-party numerical library or sibling-lane import occurs anywhere in this
lane.  Bounded finite computations have declared caps and certify finite facts
only.

Objects
-------
* A ``k``-tensor is ``(dims, supp)`` with ``dims`` a tuple of positive ints
  and ``supp`` a dict from index tuples to nonzero exact rational amplitudes.
* A slicing scheme ``(row, col, fixed)`` partitions the legs; ``row`` indexes
  matrix rows, ``col`` matrix columns and ``fixed`` indexes the slices.
* The **slice space** ``W(T)`` is the exact rational span of the slice
  matrices in ``Mat_{m x n}(Q)``.
* ``W^perp = {Y : tr(M^T Y) = 0 for all M in W}`` is the trace-orthogonal
  dual slice space.
* ``maxrank(W)`` (Derksen-Makam Definition 1.3 commutative rank) and
  ``ncrank(W)`` (Fortin-Reutenauer; Ivanyos-Qiao-Subrahmanyam;
  Derksen-Makam Definition 1.9) are recorded only with explicit exact
  certificates (witness + structural/ambient upper bound, or shrinkable
  subspace / explicit tensor-blow-up witness).
* ``stab_dim(W)`` is the dimension of the infinitesimal left-right
  stabiliser Lie algebra
  ``{(X, Y) : X M + M Y^T in W for every M in W}`` of the matrix space ``W``.
* Slice determinant ``D_W(lambda) = det(sum_i lambda_i B_i)`` (basis
  independent up to nonzero scalar) and the Amitsur-Levitzki alternating
  operator ``S_k(W) = s_k(B_1, ..., B_k)`` are intrinsic matrix-space
  invariants; their failure to be left-right invariants is certified by exact
  counterexamples.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import permutations, product
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

F = Fraction
Matrix = List[List[F]]
Tensor = Tuple[Tuple[int, ...], Dict[Tuple[int, ...], F]]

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


def mat_add(A: Sequence[Sequence[F]], B: Sequence[Sequence[F]]) -> Matrix:
    return [[A[i][j] + B[i][j] for j in range(len(A[0]))]
            for i in range(len(A))]


def mat_sub(A: Sequence[Sequence[F]], B: Sequence[Sequence[F]]) -> Matrix:
    return [[A[i][j] - B[i][j] for j in range(len(A[0]))]
            for i in range(len(A))]


def mat_scale(A: Sequence[Sequence[F]], c: F) -> Matrix:
    return [[F(c) * x for x in row] for row in A]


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
    if n == 0:
        return F(1)
    M = [[F(x) for x in row] for row in A]
    sign = F(1)
    d = F(1)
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
        d *= pv
        for i in range(c + 1, n):
            if M[i][c] != 0:
                f = M[i][c] / pv
                for j in range(c, n):
                    M[i][j] -= f * M[c][j]
    return sign * d


def inverse(A: Sequence[Sequence[F]]) -> Matrix:
    n = len(A)
    aug = [list(map(F, A[i])) + [F(1) if i == j else F(0) for j in range(n)]
           for i in range(n)]
    red, piv = rref(aug, 2 * n)
    if piv != list(range(n)):
        raise ValueError("singular matrix")
    return [row[n:] for row in red]


def trace(A: Sequence[Sequence[F]]) -> F:
    return sum((A[i][i] for i in range(len(A))), F(0))


def charpoly(A: Sequence[Sequence[F]]) -> List[F]:
    """Characteristic polynomial det(L I - A), Faddeev-LeVerrier over Q.

    Returns coefficients ``[c_0, ..., c_n]`` of ``c_0 L^n + ... + c_n``
    (``c_0 = 1``).
    """
    n = len(A)
    if n == 0:
        return [F(1)]
    coeffs = [F(1)]
    B = zeros(n, n)
    for k in range(1, n + 1):
        AB = mat_mul(A, B)
        # B_k = A B_{k-1} + c_{k-1} I
        B = mat_add(AB, mat_scale(eye(n), coeffs[-1]))
        tr = trace(mat_mul(A, B))
        ck = -tr / F(k)
        coeffs.append(ck)
    return coeffs


# ---------------------------------------------------------------------------
# tensors and slice matrices
# ---------------------------------------------------------------------------


def make_tensor(dims: Sequence[int], supp: Dict[Tuple[int, ...], object]) -> Tensor:
    out: Dict[Tuple[int, ...], F] = {}
    for k, v in supp.items():
        fv = F(v)
        if fv != 0:
            out[tuple(int(i) for i in k)] = out.get(tuple(int(i) for i in k), F(0)) + fv
    return (tuple(int(d) for d in dims), out)


def mat_to_vec(M: Sequence[Sequence[F]]) -> List[F]:
    return [F(x) for row in M for x in row]


def vec_to_mat(v: Sequence[F], m: int, n: int) -> Matrix:
    return [[F(v[i * n + j]) for j in range(n)] for i in range(m)]


def slice_space(t: Tensor, row: int, col: int, fixed: Sequence[int]):
    dims, supp = t
    drow, dcol = dims[row], dims[col]
    slices: Dict[Tuple[int, ...], Matrix] = {}
    for idx, val in supp.items():
        key = tuple(idx[k] for k in fixed)
        if key not in slices:
            slices[key] = zeros(drow, dcol)
        slices[key][idx[row]][idx[col]] += val
    keys = sorted(slices)
    return [slices[k] for k in keys], keys


def basis_of_space(space: Sequence[Matrix], m: int, n: int):
    basis: List[Matrix] = []
    bvecs: List[List[F]] = []
    for M in space:
        v = mat_to_vec(M)
        if rank(bvecs + [v], m * n) > len(bvecs):
            basis.append(mat_copy(M))
            bvecs.append(v)
    return basis, bvecs


def dual_basis(W: Sequence[Matrix], m: int, n: int):
    """A rational basis of the trace-orthogonal dual space W^perp."""
    bvecs = [mat_to_vec(M) for M in W]
    ns = nullspace_basis(bvecs, m * n)
    return [vec_to_mat(v, m, n) for v in ns]


def mat_in_space(M: Matrix, basis: Sequence[Matrix], bvecs: Sequence[Sequence[F]],
                 m: int, n: int):
    v = mat_to_vec(M)
    k = len(bvecs)
    if k == 0:
        return all(x == 0 for x in v), []
    rows = [[bvecs[i][j] for i in range(k)] + [v[j]] for j in range(m * n)]
    red, piv = rref(rows, k + 1)
    if k in piv:
        return False, None
    c = [F(0)] * k
    for row, p in zip(red, piv):
        if p < k:
            c[p] = row[k]
    return True, c


# ---------------------------------------------------------------------------
# deterministic coefficient patterns and exact rank certificates
# ---------------------------------------------------------------------------


def coeff_patterns(k: int, seed: int = 0) -> List[List[int]]:
    if k == 0:
        return [[0]]
    pats: List[List[int]] = []
    for i in range(k):
        e = [0] * k
        e[i] = 1
        pats.append(e)
    pats.append([1] * k)
    pats.append([(-1 if i % 2 else 1) for i in range(k)])
    pats.append([i + 1 for i in range(k)])
    pats.append([(i * 7 + 3) % 11 - 5 for i in range(k)])
    pats.append([(i * i + 3 * i + 1) % 13 - 6 for i in range(k)])
    for s in range(6):
        pats.append([((i + 1) * (s + seed + 3)) % 7 - 3 for i in range(k)])
    return pats


def combine(basis: Sequence[Matrix], coeffs: Sequence[F]) -> Matrix:
    m = len(basis[0]) if basis else 0
    n = len(basis[0][0]) if basis else 0
    out = zeros(m, n)
    for c, M in zip(coeffs, basis):
        if c:
            for i in range(m):
                for j in range(n):
                    out[i][j] += c * M[i][j]
    return out


def maxrank_witness(W: Sequence[Matrix], m: int, n: int,
                    structural_upper: Optional[int] = None):
    """Deterministic witness search; returns exact maxrank when bounded.

    The returned dictionary records the best witness found and whether an
    exact value is certified by an ambient or declared structural upper bound.
    """
    basis, _ = basis_of_space(W, m, n)
    best = F(0)
    best_rank = 0
    best_coeffs: Optional[List[int]] = None
    for pat in coeff_patterns(len(basis)):
        M = combine(basis, [F(x) for x in pat])
        r = rank(M, n)
        if r > best_rank:
            best_rank = r
            best = F(1)
            best_coeffs = pat
            if best_rank == min(m, n):
                break
    upper = min(m, n)
    if structural_upper is not None:
        upper = min(upper, structural_upper)
    exact = best_rank == upper
    return {
        "maxrank": best_rank if exact else None,
        "witness_rank": best_rank,
        "witness_coeffs": best_coeffs,
        "upper_bound": upper,
        "is_exact": exact,
    }


# ---------------------------------------------------------------------------
# dual, nc-rank and shrinkable certificates
# ---------------------------------------------------------------------------


def dual_table_row(W: Sequence[Matrix], m: int, n: int,
                   structural_upper: Optional[int] = None):
    basis, _ = basis_of_space(W, m, n)
    dual = dual_basis(basis, m, n)
    dbasis, _ = basis_of_space(dual, m, n)
    if not dbasis:
        return {
            "dim_W": len(basis),
            "dim_W_perp": 0,
            "maxrank_W_perp_witness": 0,
            "maxrank_W_perp_exact": 0,
            "maxrank_W_perp_upper": 0,
            "is_exact": True,
            "witness_coeffs": [],
        }
    dmax = maxrank_witness(dbasis, m, n, structural_upper=structural_upper)
    return {
        "dim_W": len(basis),
        "dim_W_perp": len(dbasis),
        "maxrank_W_perp_witness": dmax["witness_rank"],
        "maxrank_W_perp_exact": dmax["maxrank"],
        "maxrank_W_perp_upper": dmax["upper_bound"],
        "is_exact": dmax["is_exact"],
        "witness_coeffs": dmax["witness_coeffs"],
    }


def shrink_defect(W: Sequence[Matrix], U_basis: Sequence[Sequence[F]],
                  m: int, n: int) -> int:
    """Return dim U - dim(W U) for a subspace U <= Q^n (basis rows)."""
    U_basis = [list(map(F, u)) for u in U_basis]
    cols: List[List[F]] = []
    for M in W:
        for u in U_basis:
            vec = [sum(M[i][j] * u[j] for j in range(n)) for i in range(m)]
            cols.append(vec)
    return len(U_basis) - rank(cols, m)


def blowup_rank_witness(basis: Sequence[Matrix], m: int, n: int, d: int,
                        element_terms: Sequence[Tuple[int, int, int, int]]) -> int:
    """Rank of an explicit blow-up element.

    ``element_terms`` lists ``(basis_index, a, b, coefficient)`` and the
    element is ``sum coeff * basis[idx] tensor E_{ab}`` (Kronecker layout
    ``(row_outer, a; col_outer, b)``).
    """
    M = zeros(m * d, n * d)
    for idx, a, b, coeff in element_terms:
        B = basis[idx]
        for i in range(m):
            for j in range(n):
                if B[i][j] != 0:
                    M[i * d + a][j * d + b] += F(coeff) * B[i][j]
    return rank(M, n * d)


def ncrank_certificate(W: Sequence[Matrix], m: int, n: int,
                       maxrank_exact: int):
    """Exact ncrank certificate where available.

    Ambient upper bound ``min(m, n)``; lower bound ``maxrank``; additional
    explicit shrinkable-subspace or tensor-blow-up witnesses are provided for
    the declared auxiliary spaces.
    """
    basis, _ = basis_of_space(W, m, n)
    out = {
        "ambient_upper": min(m, n),
        "maxrank_lower": maxrank_exact,
        "ncrank": None,
        "certificate": "ambient+ambient-rank",
    }
    if maxrank_exact == min(m, n):
        out["ncrank"] = maxrank_exact
        return out
    # declared auxiliary spaces
    if m == n == 2:
        # single-row or single-column support spaces
        nonzero_rows = [i for i in range(2)
                        if any(M[i][j] != 0 for M in basis for j in range(2))]
        nonzero_cols = [j for j in range(2)
                        if any(M[i][j] != 0 for M in basis for i in range(2))]
        if len(nonzero_rows) == 1:
            U = [[F(1), F(0)], [F(0), F(1)]]
            defect = shrink_defect(basis, U, 2, 2)
            out["shrinkable"] = {"U_basis": [[1, 0], [0, 1]], "defect": defect}
            out["ncrank"] = max(maxrank_exact, 2 - defect)
            out["certificate"] = "explicit-shrinkable-subspace"
            return out
        if len(nonzero_cols) == 1:
            # U = span e_j where j is the zero column index
            zero_col = [j for j in range(2) if j not in nonzero_cols][0]
            U = [[F(1) if i == zero_col else F(0) for i in range(2)]]
            defect = shrink_defect(basis, U, 2, 2)
            out["shrinkable"] = {"U_basis": [[int(x) for x in U[0]]],
                                 "defect": defect}
            out["ncrank"] = max(maxrank_exact, 2 - defect)
            out["certificate"] = "explicit-shrinkable-subspace"
            return out
    if m == n == 4:
        # all 2x2 matrices embedded in rows/columns {0,1}/{0,2}: 4-dim space
        if len(basis) == 4:
            # W(U) for U = Q^4 has dimension <= 2 when at most two rows active
            nonzero_rows = [i for i in range(4)
                            if any(M[i][j] != 0 for M in basis for j in range(4))]
            if len(nonzero_rows) == 2:
                U = [[F(1) if i == j else F(0) for j in range(4)]
                     for i in range(4)]
                defect = shrink_defect(basis, U, 4, 4)
                out["shrinkable"] = {"U_basis": "identity_4", "defect": defect}
                out["ncrank"] = max(maxrank_exact, 4 - defect)
                out["certificate"] = "explicit-shrinkable-subspace"
                return out
    if m == n == 3 and len(basis) == 3:
        # skew-symmetric 3x3 slice space: explicit d=2 blow-up witness
        if all(transpose(M) == mat_scale(M, F(-1)) for M in basis):
            terms = [(0, 0, 0, 1), (1, 0, 1, 1), (1, 1, 0, 1),
                     (2, 1, 1, 1)]
            br = blowup_rank_witness(basis, 3, 3, 2, terms)
            out["blowup_d2_rank"] = br
            out["ncrank"] = max(maxrank_exact, br // 2)
            out["certificate"] = "explicit-d2-blowup-rank-6-style (DM18 Example 1.6)"
            return out
    return out


# ---------------------------------------------------------------------------
# left-right infinitesimal stabiliser Lie algebra of a matrix space
# ---------------------------------------------------------------------------


def stab_dim(W: Sequence[Matrix], m: int, n: int) -> int:
    """Dimension of {(X,Y): X M + M Y^T in W for all M in W}.

    Uses an independent basis ``B_1,...,B_k`` of W and auxiliary coefficients
    ``c_{ij}`` with ``X B_i + B_i Y^T = sum_j c_{ij} B_j``; since the B_j are
    independent, the solution space of the resulting homogeneous linear
    system is in bijection with the stabiliser Lie algebra.
    """
    basis, _ = basis_of_space(W, m, n)
    k = len(basis)
    if k == 0:
        return m * m + n * n
    nu = m * m + n * n + k * k
    eqs: List[List[F]] = []
    for bi, B in enumerate(basis):
        # X B_i + B_i Y^T - sum_j c_ij B_j = 0 entrywise
        for r in range(m):
            for s in range(n):
                row = [F(0)] * nu
                # (X B_i)[r][s] = sum_a X[r][a] B_i[a][s]
                for a in range(m):
                    row[r * m + a] += B[a][s]
                # (B_i Y^T)[r][s] = sum_a B_i[r][a] Y[s][a]
                for a in range(n):
                    row[m * m + s * n + a] += B[r][a]
                # - sum_j c_{i j} B_j[r][s]
                for j in range(k):
                    row[m * m + n * n + bi * k + j] -= basis[j][r][s]
                if any(x != 0 for x in row):
                    eqs.append(row)
    return len(nullspace_basis(eqs, nu))


# ---------------------------------------------------------------------------
# labelled cut profiles
# ---------------------------------------------------------------------------


def cut_flattening(t: Tensor, mask: int) -> Matrix:
    dims, supp = t
    k = len(dims)
    mask_idx = [i for i in range(k) if (mask >> i) & 1]
    comp_idx = [i for i in range(k) if not ((mask >> i) & 1)]
    row_tuples = list(product(*[range(dims[i]) for i in mask_idx]))
    col_tuples = list(product(*[range(dims[i]) for i in comp_idx]))
    rmap = {rt: r for r, rt in enumerate(row_tuples)}
    cmap = {ct: c for c, ct in enumerate(col_tuples)}
    M = zeros(len(row_tuples), len(col_tuples))
    for idx, val in supp.items():
        rt = tuple(idx[i] for i in mask_idx)
        ct = tuple(idx[i] for i in comp_idx)
        M[rmap[rt]][cmap[ct]] += val
    return M


def gram_spectrum(t: Tensor, mask: int):
    """Exact rank, trace/flatness and (when small) Gram characteristic poly.

    Uses the Gram matrix on the smaller flattening side (nonzero spectrum is
    identical for M M^T and M^T M).
    """
    M = cut_flattening(t, mask)
    m, n = len(M), len(M[0]) if M else 0
    if m <= n:
        G = mat_mul(M, transpose(M))
    else:
        G = mat_mul(transpose(M), M)
    r = rank(G, len(G))
    tr = trace(G)
    flat = False
    if r > 0:
        G2 = mat_mul(G, G)
        flat = all(G2[i][j] * r == tr * G[i][j]
                   for i in range(len(G)) for j in range(len(G)))
    out = {
        "mask": mask,
        "rank": r,
        "trace": int(tr) if tr.denominator == 1 else str(tr),
        "flat": bool(flat),
    }
    if len(G) <= 16 and r > 0:
        cp = charpoly(G)
        out["charpoly_coeffs"] = [int(c) if c.denominator == 1 else str(c)
                                  for c in cp]
    return out


# ---------------------------------------------------------------------------
# slice determinant polynomial and square-root certificate
# ---------------------------------------------------------------------------


def poly_add(a: Dict[Tuple[int, ...], F], b: Dict[Tuple[int, ...], F]):
    out = dict(a)
    for k, v in b.items():
        out[k] = out.get(k, F(0)) + v
        if out[k] == 0:
            del out[k]
    return out


def poly_mul(a: Dict[Tuple[int, ...], F], b: Dict[Tuple[int, ...], F]):
    out: Dict[Tuple[int, ...], F] = {}
    for ka, va in a.items():
        for kb, vb in b.items():
            k = tuple(x + y for x, y in zip(ka, kb))
            out[k] = out.get(k, F(0)) + va * vb
    return {k: v for k, v in out.items() if v != 0}


def poly_scale(a: Dict[Tuple[int, ...], F], c: F):
    if c == 0:
        return {}
    return {k: v * c for k, v in a.items() if v * c != 0}


def poly_linear(v: Sequence[F], var: int, nvars: int):
    e = [0] * nvars
    e[var] = 1
    return {tuple(e): F(v)} if v != 0 else {}


def determinant_polynomial(basis: Sequence[Matrix]):
    """Homogeneous determinant polynomial det(sum_i lambda_i basis[i]).

    Only for square matrices of size <= 4 (Leibniz expansion, exact).
    """
    d = len(basis[0])
    k = len(basis)
    if any(len(M) != d or len(M[0]) != d for M in basis):
        raise ValueError("square basis required")
    out: Dict[Tuple[int, ...], F] = {}
    for perm in permutations(range(d)):
        # sign
        inv = sum(1 for i in range(d) for j in range(i + 1, d)
                  if perm[i] > perm[j])
        sgn = F(1) if inv % 2 == 0 else F(-1)
        term: Dict[Tuple[int, ...], F] = {tuple([0] * k): F(1)}
        for r in range(d):
            c = perm[r]
            form: Dict[Tuple[int, ...], F] = {}
            for var in range(k):
                val = basis[var][r][c]
                if val != 0:
                    e = [0] * k
                    e[var] = 1
                    form[tuple(e)] = val
            term = poly_mul(term, form)
            if not term:
                break
        if term:
            out = poly_add(out, poly_scale(term, sgn))
    return out


def det_factor_product_linear(basis: Sequence[Matrix], forms: Sequence[Sequence[F]]):
    """Product of linear forms L_r(lambda) = sum_i forms[r][i] lambda_i."""
    k = len(basis)
    P: Dict[Tuple[int, ...], F] = {tuple([0] * k): F(1)}
    for coef in forms:
        L: Dict[Tuple[int, ...], F] = {}
        for i, val in enumerate(coef):
            if val:
                e = [0] * k
                e[i] = 1
                L[tuple(e)] = F(val)
        P = poly_mul(P, L)
    return P


# ---------------------------------------------------------------------------
# Amitsur-Levitzki standard polynomial and alternating invariant
# ---------------------------------------------------------------------------


def standard_poly(mats: Sequence[Matrix]) -> Matrix:
    k = len(mats)
    n = len(mats[0])
    out = zeros(n, n)
    for perm in permutations(range(k)):
        inv = sum(1 for i in range(k) for j in range(i + 1, k)
                  if perm[i] > perm[j])
        sgn = F(1) if inv % 2 == 0 else F(-1)
        acc = eye(n)
        for idx in perm:
            acc = mat_mul(acc, mats[idx])
        out = mat_add(out, mat_scale(acc, sgn))
    return out


def alternating_invariant(W: Sequence[Matrix], m: int, n: int):
    """S_k(W) = s_k(B_1,...,B_k) for a basis of a k-dimensional space."""
    basis, _ = basis_of_space(W, m, n)
    if not basis:
        return {"zero": True, "rank": 0, "matrix": []}
    S = standard_poly(basis)
    r = rank(S, n)
    return {
        "zero": all(x == 0 for row in S for x in row),
        "rank": r,
        "matrix": [[str(x) for x in row] for row in S],
    }


# ---------------------------------------------------------------------------
# coordinate matroid and finite-field rank loci
# ---------------------------------------------------------------------------


def coordinate_matroid(W: Sequence[Matrix], m: int, n: int):
    """Matroid of coordinate functionals on W (basis independent).

    Ground set coordinates ``(i, j)``; rank of a subset S is the dimension
    of the span of the functionals ``M -> M[i][j]`` restricted to W.
    """
    basis, _ = basis_of_space(W, m, n)
    k = len(basis)
    coords = [(i, j) for i in range(m) for j in range(n)]
    # functional vectors in W^* (length k) for each coordinate
    funcs = []
    for (i, j) in coords:
        funcs.append([basis[t][i][j] for t in range(k)])
    table = {}
    for mask in range(1 << len(coords)):
        rows = []
        for c, (i, j) in enumerate(coords):
            if (mask >> c) & 1:
                rows.append(funcs[c])
        table[str(mask)] = rank(rows, k) if rows else 0
    return {"ground_size": len(coords), "rank_table": table,
            "coord_order": [list(c) for c in coords]}


def gf_rank(rows: Sequence[Sequence[int]], ncols: int, p: int = 3) -> int:
    A = [[int(x) % p for x in r] for r in rows]
    r = 0
    piv = 0
    for c in range(ncols):
        pivrow = None
        for i in range(r, len(A)):
            if A[i][c] % p:
                pivrow = i
                break
        if pivrow is None:
            continue
        A[r], A[pivrow] = A[pivrow], A[r]
        inv = pow(A[r][c], p - 2, p)
        A[r] = [(x * inv) % p for x in A[r]]
        for i in range(len(A)):
            if i != r and A[i][c] % p:
                f = A[i][c]
                A[i] = [(A[i][j] - f * A[r][j]) % p for j in range(ncols)]
        r += 1
        if r == len(A):
            break
    return r


def gf3_rank_distribution(W: Sequence[Matrix], m: int, n: int):
    basis, _ = basis_of_space(W, m, n)
    k = len(basis)
    # convert matrices to integer entries (integral basis expected)
    int_basis = []
    for M in basis:
        B = [[int(x) for x in row] for row in M]
        int_basis.append(B)
    counts: Dict[int, int] = {}
    for coeffs in product(range(3), repeat=k):
        M = [[0] * n for _ in range(m)]
        for c, B in zip(coeffs, int_basis):
            if c:
                for i in range(m):
                    for j in range(n):
                        M[i][j] = (M[i][j] + c * B[i][j]) % 3
        r = gf_rank(M, n, 3)
        counts[r] = counts.get(r, 0) + 1
    return {str(k2): v for k2, v in sorted(counts.items())}


# ---------------------------------------------------------------------------
# catalogue tensors (exact definitions; read-only sibling definitions cited
# as committed text, recomputed independently here)
# ---------------------------------------------------------------------------


def _bits(a: int) -> Tuple[int, int]:
    return ((a >> 1) & 1, a & 1)


def _g2add(a: int, b: int) -> int:
    return (((a >> 1) ^ (b >> 1)) << 1) | ((a & 1) ^ (b & 1))


def _gf4_mul(x: int, y: int) -> int:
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


def tensor_unit(r: int, k: int, d: Optional[int] = None) -> Tensor:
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


def tensor_T_sk() -> Tensor:
    entries = [[(1, 2, 1), (2, 1, -1)],
               [(2, 0, 1), (0, 2, -1)],
               [(0, 1, 1), (1, 0, -1)]]
    s = {}
    for a, ents in enumerate(entries):
        for i, j, v in ents:
            s[(a, i, j)] = v
    return make_tensor((3, 3, 3), s)


def tensor_S_prime() -> Tensor:
    entries = [[(0, 0, 1), (1, 1, 1)],
               [(0, 1, 1), (2, 2, 1)],
               [(1, 2, 1), (2, 0, 1)]]
    s = {}
    for a, ents in enumerate(entries):
        for i, j, v in ents:
            s[(a, i, j)] = s.get((a, i, j), 0) + v
    return make_tensor((3, 3, 3), s)


def tensor_M2_slices() -> Tensor:
    """3-party tensor with slice space exactly Mat_2 (scheme (1,2|0))."""
    s = {}
    for i in range(2):
        for j in range(2):
            s[(2 * i + j, i, j)] = 1
    return make_tensor((4, 2, 2), s)


def tensor_Td() -> Tensor:
    return tensor_unit(2, 3, 2)


def tensor_Tx() -> Tensor:
    return make_tensor((2, 2, 2), {(0, 0, 0): 1, (0, 1, 1): 1})


def tensor_Ty() -> Tensor:
    return make_tensor((2, 2, 2), {(0, 0, 0): 1, (1, 0, 1): 1})


def tensor_W3() -> Tensor:
    return make_tensor((2, 2, 2), {(0, 0, 0): 1, (1, 1, 1): 1,
                                   (0, 1, 1): 1, (1, 0, 0): 1})


PHI_M0 = (3, 1, 1, 0, 0, 2, 2, 3, 2, 0, 3, 3, 2, 0, 1, 1)
SIGNS_M0 = (1, 1, 1, -1, -1, 1, 1, -1, -1, -1, -1, 1, -1, 1, -1, 1)
PHI_M1 = (2, 0, 2, 1, 0, 1, 2, 2, 0, 3, 3, 1, 3, 3, 1, 0)
SIGNS_M1 = (1, -1, -1, 1, 1, 1, -1, 1, -1, 1, 1, -1, -1, 1, 1, 1)


def function_lift(phi: Sequence[int], signs: Sequence[int]) -> Tensor:
    s = {}
    for a in range(4):
        for b in range(4):
            i = 4 * a + b
            s[(a, b, _g2add(a, b), phi[i])] = signs[i]
    return make_tensor((4, 4, 4, 4), s)


# --- order-8 group/cocycle records (exact finite tables, independently built)


def _z2z4_mul(a: int, b: int) -> int:
    a1, a2 = divmod(a, 4)
    b1, b2 = divmod(b, 4)
    return ((a1 ^ b1) % 2) * 4 + ((a2 + b2) % 4)


def _z2z4_inv(a: int) -> int:
    a1, a2 = divmod(a, 4)
    return a1 * 4 + ((-a2) % 4)


def _z2z4_cocycle(a: int, b: int) -> int:
    _, a2 = divmod(a, 4)
    b1, _ = divmod(b, 4)
    return -1 if (a2 * b1) % 2 else 1


def _d4_mul(a: int, b: int) -> int:
    k1, j1 = divmod(a, 2)
    k2, j2 = divmod(b, 2)
    if j1 == 0:
        k, j = (k1 + k2) % 4, j2
    else:
        k, j = (k1 - k2) % 4, j1 ^ j2
    return k * 2 + j


def _d4_inv(a: int) -> int:
    k, j = divmod(a, 2)
    return ((-k) % 4) * 2 if j == 0 else a


def _d4_nontriv_cocycle(a: int, b: int) -> int:
    """Normalised +-1 cocycle from the double cover D_16 -> D_4."""
    k1, j1 = divmod(a, 2)
    k2, j2 = divmod(b, 2)
    u = k1 + (1 if j1 == 0 else -1) * k2
    u_mod = u % 4
    return -1 if ((u - u_mod) // 4) % 2 else 1


def _q8_mul(a: int, b: int) -> int:
    t1, n1 = divmod(a, 2)
    t2, n2 = divmod(b, 2)
    table = [
        [(0, 0), (1, 0), (2, 0), (3, 0)],
        [(1, 0), (0, 1), (3, 0), (2, 1)],
        [(2, 0), (3, 1), (0, 1), (1, 0)],
        [(3, 0), (2, 0), (1, 1), (0, 1)],
    ]
    t, n = table[t1][t2]
    n ^= (n1 ^ n2)
    return 2 * t + n


def _q8_inv(a: int) -> int:
    return {0: 0, 1: 1, 2: 3, 3: 2, 4: 5, 5: 4, 6: 7, 7: 6}[a]


def group_tensor(mul, d: int, cocycle=None, inv=None, four: bool = True) -> Tensor:
    s: Dict[Tuple[int, ...], int] = {}
    for a in range(d):
        for b in range(d):
            c = mul(a, b)
            alpha = cocycle(a, b) if cocycle is not None else 1
            if four:
                key = (a, b, c, inv(c))
            else:
                key = (a, b, c)
            s[key] = s.get(key, 0) + alpha
    return make_tensor(tuple([d] * (4 if four else 3)), s)


def order8_records():
    """Order-8 group/cocycle tensors (4-party T and 3-party A)."""
    out = {}
    groups = {
        "Z2Z4_triv": (_z2z4_mul, 8, None, _z2z4_inv),
        "Z2Z4_nontriv": (_z2z4_mul, 8, _z2z4_cocycle, _z2z4_inv),
        "D4_triv": (_d4_mul, 8, None, _d4_inv),
        "D4_nontriv": (_d4_mul, 8, _d4_nontriv_cocycle, _d4_inv),
        "Q8_triv": (_q8_mul, 8, None, _q8_inv),
    }
    for name, (mul, d, coc, inv) in groups.items():
        out["T_" + name] = group_tensor(mul, d, coc, inv, four=True)
        out["A_" + name] = group_tensor(mul, d, coc, inv, four=False)
    return out, groups


def verify_group_cocycle_table(group_data) -> dict:
    mul, d, coc, inv = group_data
    assoc = 0
    inv_ok = 0
    coc_norm = 0
    coc_unit = 0
    coc_ident = 0
    ident = None
    for a in range(d):
        if all(mul(a, b) == b for b in range(d)):
            ident = a
            break
    if ident is None:
        ident = 0
    for a in range(d):
        for b in range(d):
            for c in range(d):
                if mul(mul(a, b), c) != mul(a, mul(b, c)):
                    assoc += 1
                lhs = (coc(a, b) if coc else 1) * (coc(mul(a, b), c) if coc else 1)
                rhs = (coc(b, c) if coc else 1) * (coc(a, mul(b, c)) if coc else 1)
                if lhs != rhs:
                    coc_ident += 1
        if mul(a, inv(a)) != ident or mul(inv(a), a) != ident:
            inv_ok += 1
        if (coc(ident, a) if coc else 1) != 1 or (coc(a, ident) if coc else 1) != 1:
            coc_norm += 1
        for b in range(d):
            if abs(coc(a, b) if coc else 1) != 1:
                coc_unit += 1
    return {
        "order": d,
        "identity": ident,
        "associativity_violations": assoc,
        "inverse_violations": inv_ok,
        "cocycle_identity_violations": coc_ident,
        "cocycle_normalisation_violations": coc_norm,
        "cocycle_unit_modulus_violations": coc_unit,
    }


# ---------------------------------------------------------------------------
# local filter application (for invariance checks / axiom witnesses)
# ---------------------------------------------------------------------------


def restrict_tensor(t: Tensor, maps: Sequence[Optional[Sequence[Sequence[F]]]]) -> Tensor:
    """Apply local linear maps A_i on each party (None means identity)."""
    dims, supp = t
    mats = []
    new_dims = []
    for i, d in enumerate(dims):
        A = maps[i] if i < len(maps) else None
        if A is None:
            A = eye(d)
        mats.append([[F(x) for x in row] for row in A])
        new_dims.append(len(A))
    out: Dict[Tuple[int, ...], F] = {}
    for idx, val in supp.items():
        # start with one term; apply each local map
        terms = {tuple([0] * len(dims)): val}
        for i, A in enumerate(mats):
            new_terms: Dict[Tuple[int, ...], F] = {}
            for tidx, coeff in terms.items():
                for a_out in range(len(A)):
                    entry = A[a_out][idx[i]]
                    if entry != 0:
                        nidx = list(tidx)
                        nidx[i] = a_out
                        nt = tuple(nidx)
                        new_terms[nt] = new_terms.get(nt, F(0)) + coeff * entry
            terms = new_terms
        for idx2, coeff in terms.items():
            if coeff != 0:
                out[idx2] = out.get(idx2, F(0)) + coeff
    return make_tensor(tuple(new_dims), out)


def invertible_filter_dims2():
    """A few exact invertible rational 2x2 and 4x4 filters."""
    return {
        "shear_2": [[F(1), F(1)], [F(0), F(1)]],
        "diag_2_12": [[F(1), F(0)], [F(0), F(2)]],
        "shear_4": [[F(1), F(1), F(0), F(0)],
                    [F(0), F(1), F(0), F(0)],
                    [F(0), F(0), F(1), F(0)],
                    [F(0), F(0), F(0), F(1)]],
        "diag_4_1211": [[F(1), F(0), F(0), F(0)],
                        [F(0), F(2), F(0), F(0)],
                        [F(0), F(0), F(1), F(0)],
                        [F(0), F(0), F(0), F(1)]],
    }
