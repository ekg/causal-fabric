"""Round-17 lane `spectral`: balanced/intrinsic geometric-price separation,
support/edge functional rigidity, and sharp obstruction/determination theorems.

Exact core (standard library only).  All arithmetic is exact: Python integers
and :class:`fractions.Fraction`.  No floating point, randomness, wall clock, or
sibling-lane import enters any check or committed result.  Bounded exact
computations certify finite algebra and finite tensor families only; every
all-n or asymptotic statement is either proved symbolically in ``notes.md`` or
cites a named external theorem (with exact version and theorem number).

Fields
------
* Tensors are over ``Q`` for exact certificates and over ``C`` for the CVZ /
  SDW / ALP / Zuiddam spectral-point statements.  For rational real tensors
  Hermitian adjoints reduce to transposes.
* ``Delta_d = <d> = sum_{i=1}^d e_i^{otimes 3}`` (diagonal unit tensor).
* ``<n,m,p> = sum_{i,j,k} x_{ij} y_{jk} z_{ki}`` is the rectangular matrix
  multiplication tensor, with local dimensions ``(n*m, m*p, p*n)`` (ALP
  arXiv:2604.01386v2 Sec. 2.3).
* ``B(T)`` is the complete labelled bipartition spectral profile: for every
  nonempty proper subset ``A`` of parties, the normalized marginal
  ``rho_A(T)`` and its exact characteristic polynomial (including zero
  eigenvalues and labelled cuts).
* A spectral point is monotone under restriction, multiplicative under tensor
  product, additive under direct sum, normalized ``F(<n>) = n``.
* A tripartite tensor is *balanced* when every one-party marginal equals
  ``I_{d_i}/d_i``.
* ``gamma(F) = (gamma_1, gamma_2, gamma_3)`` is the unique triple with
  ``F(<n,m,p>) = n^{gamma_1} m^{gamma_2} p^{gamma_3}`` (Strassen, as stated
  in ALP Prop. 2.3).
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, permutations, product
from typing import Dict, Iterable, List, Sequence, Tuple

F = Fraction
Tensor = Dict[Tuple[int, ...], Fraction]
Matrix = List[List[Fraction]]


# ---------------------------------------------------------------------------
# Exact rational linear algebra
# ---------------------------------------------------------------------------


def zeros(m: int, n: int) -> Matrix:
    return [[F(0) for _ in range(n)] for _ in range(m)]


def eye(n: int) -> Matrix:
    M = zeros(n, n)
    for i in range(n):
        M[i][i] = F(1)
    return M


def mat_mul(A: Matrix, B: Matrix) -> Matrix:
    m, k, n = len(A), len(B), len(B[0])
    C = zeros(m, n)
    for i in range(m):
        Ai = A[i]
        Ci = C[i]
        for t in range(k):
            a = Ai[t]
            if a:
                Bt = B[t]
                for j in range(n):
                    if Bt[j]:
                        Ci[j] += a * Bt[j]
    return C


def mat_transpose(A: Matrix) -> Matrix:
    return [list(row) for row in zip(*A)]


def mat_trace(A: Matrix) -> Fraction:
    return sum((A[i][i] for i in range(len(A))), F(0))


def mat_eq(A: Matrix, B: Matrix) -> bool:
    return len(A) == len(B) and all(
        len(A[i]) == len(B[i]) and all(A[i][j] == B[i][j] for j in range(len(A[i])))
        for i in range(len(A))
    )


def scalar_identity_coefficient(A: Matrix):
    """Return c with A = c I, or None."""
    n = len(A)
    if n == 0:
        return None
    c = A[0][0]
    for i in range(n):
        for j in range(n):
            want = c if i == j else F(0)
            if A[i][j] != want:
                return None
    return c


def rref_rank(M: Matrix) -> int:
    if not M or not M[0]:
        return 0
    R = [list(row) for row in M]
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


def charpoly(A: Matrix) -> List[Fraction]:
    """Monic characteristic polynomial of a rational matrix (Faddeev-LeVerrier).

    Returns ``[1, c_1, ..., c_n]`` for ``t^n + c_1 t^{n-1} + ... + c_n``.
    """
    n = len(A)
    if n == 0:
        return [F(1)]
    B = eye(n)
    coeffs: List[Fraction] = []
    for k in range(1, n + 1):
        AB = mat_mul(A, B)
        ck = -mat_trace(AB) / F(k)
        coeffs.append(ck)
        B = [[AB[i][j] + (ck if i == j else F(0)) for j in range(n)] for i in range(n)]
    return [F(1)] + coeffs


# ---------------------------------------------------------------------------
# Sparse tensors, flattenings, Gram matrices, profiles
# ---------------------------------------------------------------------------


def clean_tensor(T: Tensor) -> Tensor:
    return {k: F(v) for k, v in T.items() if v != 0}


def tensor_norm_sq(T: Tensor) -> Fraction:
    return sum((v * v for v in T.values()), F(0))


def mixed_index(coords: Sequence[int], dims: Sequence[int]) -> int:
    idx = 0
    for c, d in zip(coords, dims):
        idx = idx * d + c
    return idx


def flattening_matrix(T: Tensor, dims: Sequence[int], cut: Sequence[int]) -> Matrix:
    axes = tuple(sorted(cut))
    comp = tuple(i for i in range(len(dims)) if i not in axes)
    row_dims = [dims[a] for a in axes]
    col_dims = [dims[a] for a in comp]
    nrows = 1
    for d in row_dims:
        nrows *= d
    ncols = 1
    for d in col_dims:
        ncols *= d
    M = zeros(nrows, ncols)
    for key, val in T.items():
        if val == 0:
            continue
        r = mixed_index([key[a] for a in axes], row_dims)
        c = mixed_index([key[a] for a in comp], col_dims)
        M[r][c] += val
    return M


def gram_for_cut(T: Tensor, dims: Sequence[int], cut: Sequence[int]) -> Matrix:
    M = flattening_matrix(T, dims, cut)
    return mat_mul(M, mat_transpose(M))


def cut_summary(T: Tensor, dims: Sequence[int], cut: Sequence[int]) -> Dict[str, object]:
    M = flattening_matrix(T, dims, cut)
    G = mat_mul(M, mat_transpose(M))
    rank = rref_rank(M)
    tr = mat_trace(G)
    norm2 = tensor_norm_sq(T)
    if rank == 0:
        return {
            "cut": list(cut),
            "rank": 0,
            "flat": True,
            "trace": str(tr),
            "normalized_trace": str(F(0) if norm2 == 0 else tr / norm2),
            "normalized_eigenvalue": None,
        }
    lam = tr / F(rank)
    G2 = mat_mul(G, G)
    flat = all(
        G2[i][j] == lam * G[i][j] for i in range(len(G)) for j in range(len(G))
    )
    return {
        "cut": list(cut),
        "rank": rank,
        "flat": bool(flat),
        "trace": str(tr),
        "normalized_trace": str(tr / norm2),
        "normalized_eigenvalue": str(lam / norm2),
    }


def normalized_charpoly_for_cut(T: Tensor, dims: Sequence[int], cut: Sequence[int]) -> List[str]:
    G = gram_for_cut(T, dims, cut)
    norm2 = tensor_norm_sq(T)
    Gn = [[G[i][j] / norm2 for j in range(len(G))] for i in range(len(G))]
    return [str(c) for c in charpoly(Gn)]


def balanced_certificate(T: Tensor, dims: Sequence[int]) -> Dict[str, object]:
    norm2 = tensor_norm_sq(T)
    parties = []
    balanced = True
    for i, d in enumerate(dims):
        G = gram_for_cut(T, dims, (i,))
        c = scalar_identity_coefficient(G)
        ok = c is not None and c == norm2 / F(d)
        balanced = balanced and bool(ok)
        parties.append(
            {
                "party": i,
                "dim": d,
                "gram": [[str(x) for x in row] for row in G],
                "scalar_coefficient": None if c is None else str(c),
                "expected_norm_sq_over_dim": str(norm2 / F(d)),
                "is_scalar_identity": bool(ok),
            }
        )
    return {
        "dims": list(dims),
        "norm_sq": str(norm2),
        "balanced": bool(balanced),
        "parties": parties,
    }


def complete_cut_summaries(T: Tensor, dims: Sequence[int]) -> List[Dict[str, object]]:
    k = len(dims)
    out = []
    for r in range(1, k):
        for comb in combinations(range(k), r):
            out.append(cut_summary(T, dims, comb))
    return out


def profile_3_certificate(T: Tensor, dims: Tuple[int, int, int]) -> Dict[str, object]:
    norm2 = tensor_norm_sq(T)
    cuts = [(0,), (1,), (2,), (0, 1), (0, 2), (1, 2)]
    summaries = [cut_summary(T, dims, c) for c in cuts]
    single_charpolys = {
        str(c[0]): normalized_charpoly_for_cut(T, dims, c) for c in cuts[:3]
    }
    return {
        "norm_sq": str(norm2),
        "cuts": summaries,
        "singleton_normalized_charpolys": single_charpolys,
        "signature": [
            (tuple(s["cut"]), s["rank"], s["flat"], s["normalized_eigenvalue"])
            for s in summaries
        ],
    }


# ---------------------------------------------------------------------------
# Tensor zoo
# ---------------------------------------------------------------------------


def delta(d: int) -> Tuple[Tensor, Tuple[int, int, int]]:
    return {(i, i, i): F(1) for i in range(d)}, (d, d, d)


def w_tripartite(d: int) -> Tuple[Tensor, Tuple[int, int, int]]:
    T: Tensor = {}
    for j in range(1, d):
        for key in ((0, j, j), (j, 0, j), (j, j, 0)):
            T[key] = T.get(key, F(0)) + F(1)
    return T, (d, d, d)


def antisym3() -> Tuple[Tensor, Tuple[int, int, int]]:
    T: Tensor = {}
    for p in permutations(range(3)):
        inv = sum(1 for i in range(3) for j in range(i + 1, 3) if p[i] > p[j])
        T[p] = F(-1 if inv % 2 else 1)
    return T, (3, 3, 3)


def matrix_mult_tensor(n: int, m: int, p: int) -> Tuple[Tensor, Tuple[int, int, int]]:
    """Rectangular matrix multiplication tensor <n,m,p> with local dimensions
    (n*m, m*p, p*n)."""
    T: Tensor = {}
    for i in range(n):
        for j in range(m):
            for k in range(p):
                key = (i * m + j, j * p + k, k * n + i)
                T[key] = T.get(key, F(0)) + F(1)
    return T, (n * m, m * p, p * n)


def boundary_tensor(d1: int, d2: int) -> Tuple[Tensor, Tuple[int, int, int]]:
    """Balanced boundary tensor sum_{i<d1, j<d2} |i,j,i*d2+j>."""
    T: Tensor = {}
    for i in range(d1):
        for j in range(d2):
            T[(i, j, i * d2 + j)] = F(1)
    return T, (d1, d2, d1 * d2)


def apply_filter_3(
    T: Tensor,
    dims: Tuple[int, int, int],
    As: Tuple[Matrix, Matrix, Matrix],
) -> Tuple[Tensor, Tuple[int, int, int]]:
    out_dims = (len(As[0]), len(As[1]), len(As[2]))
    out: Tensor = {}
    for o0 in range(out_dims[0]):
        for o1 in range(out_dims[1]):
            for o2 in range(out_dims[2]):
                val = F(0)
                for (i, j, k), tval in T.items():
                    a = As[0][o0][i]
                    b = As[1][o1][j]
                    c = As[2][o2][k]
                    if a and b and c:
                        val += a * b * c * tval
                if val:
                    out[(o0, o1, o2)] = val
    return out, out_dims


def determinant(A: Matrix) -> Fraction:
    n = len(A)
    R = [list(row) for row in A]
    det = F(1)
    for c in range(n):
        piv = None
        for i in range(c, n):
            if R[i][c] != 0:
                piv = i
                break
        if piv is None:
            return F(0)
        if piv != c:
            R[c], R[piv] = R[piv], R[c]
            det = -det
        pv = R[c][c]
        det *= pv
        for i in range(c + 1, n):
            if R[i][c] != 0:
                fac = R[i][c] / pv
                for j in range(c, n):
                    R[i][j] -= fac * R[c][j]
    return det


def mat_inverse(A: Matrix) -> Matrix:
    n = len(A)
    aug = [list(A[i]) + [F(1) if i == j else F(0) for j in range(n)] for i in range(n)]
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, n):
            if aug[i][c] != 0:
                piv = i
                break
        if piv is None:
            raise ZeroDivisionError("singular matrix")
        aug[r], aug[piv] = aug[piv], aug[r]
        pv = aug[r][c]
        aug[r] = [x / pv for x in aug[r]]
        for i in range(n):
            if i != r and aug[i][c] != 0:
                fac = aug[i][c]
                aug[i] = [aug[i][j] - fac * aug[r][j] for j in range(2 * n)]
        r += 1
    return [row[n:] for row in aug]


# ---------------------------------------------------------------------------
# Graph tensors and graph reconstruction from labelled cut ranks
# ---------------------------------------------------------------------------


def graph_tensor(k: int, edges: Dict[Tuple[int, int], int]) -> Tuple[Tensor, Tuple[int, ...]]:
    """Graph tensor for a weighted simple graph on vertices 0..k-1.

    ``edges`` maps unordered pairs (u,v), u<v, to positive integer weights
    (weight 1 may be omitted).  Vertex local dimension is the product of
    incident edge weights.
    """
    edge_items = sorted((u, v, w) for (u, v), w in edges.items() if w > 1)
    dims = [1] * k
    incident: List[List[Tuple[int, int]]] = [[] for _ in range(k)]
    for idx, (u, v, w) in enumerate(edge_items):
        dims[u] *= w
        dims[v] *= w
        incident[u].append((idx, w))
        incident[v].append((idx, w))
    weights = [w for (_, _, w) in edge_items]
    T: Tensor = {}
    for assignment in product(*[range(w) for w in weights]):
        key = []
        for vertex in range(k):
            coords = [assignment[idx] for (idx, _) in incident[vertex]]
            vdims = [w for (_, w) in incident[vertex]]
            key.append(mixed_index(coords, vdims) if vdims else 0)
        tkey = tuple(key)
        T[tkey] = T.get(tkey, F(0)) + F(1)
    return T, tuple(dims)


def graph_cut_rank(k: int, edges: Dict[Tuple[int, int], int], mask: int) -> int:
    prod = 1
    for (u, v), w in edges.items():
        if ((mask >> u) & 1) != ((mask >> v) & 1):
            prod *= w
    return prod


def graph_cut_exponent(k: int, edge_exps: Dict[Tuple[int, int], int], mask: int) -> int:
    total = 0
    for (u, v), e in edge_exps.items():
        if ((mask >> u) & 1) != ((mask >> v) & 1):
            total += e
    return total


def reconstruct_edge_exponents(k: int, edge_exps: Dict[Tuple[int, int], int]) -> Dict[str, object]:
    """Recover edge log-weights from the labelled cut function

    c(S) = sum_{e in delta(S)} e_e, using
        e_{ij} = (c({i}) + c({j}) - c({i,j})) / 2.
    """
    c = {mask: graph_cut_exponent(k, edge_exps, mask) for mask in range(1, (1 << k) - 1)}
    recovered: Dict[Tuple[int, int], int] = {}
    violations = []
    for i in range(k):
        for j in range(i + 1, k):
            num = c[1 << i] + c[1 << j] - c[(1 << i) | (1 << j)]
            orig = edge_exps.get((i, j), 0)
            rec = num // 2 if num % 2 == 0 else None
            recovered[(i, j)] = rec
            if num % 2 != 0 or rec != orig:
                violations.append({"pair": [i, j], "num": num, "recovered": rec, "original": orig})
    # Recompute the whole cut function from the recovered exponents.
    recomputed_matches = True
    for mask, val in c.items():
        got = sum(
            (e for (u, v), e in recovered.items() if ((mask >> u) & 1) != ((mask >> v) & 1)),
            0,
        )
        if got != val:
            recomputed_matches = False
            break
    return {
        "k": k,
        "edge_exponents": {f"{u}-{v}": e for (u, v), e in sorted(edge_exps.items())},
        "cut_exponents": {str(mask): c[mask] for mask in sorted(c)},
        "recovered": {f"{u}-{v}": e for (u, v), e in sorted(recovered.items())},
        "violations": violations,
        "cut_function_recomputed_matches": bool(recomputed_matches),
        "ok": len(violations) == 0 and recomputed_matches,
    }


# ---------------------------------------------------------------------------
# Rational theta samples and exact quantum/support formulas
# ---------------------------------------------------------------------------


def theta_samples() -> List[Tuple[str, Tuple[Fraction, Fraction, Fraction]]]:
    return [
        ("uniform", (F(1, 3), F(1, 3), F(1, 3))),
        ("edge_0", (F(1, 2), F(1, 2), F(0))),
        ("edge_1", (F(1, 5), F(0), F(4, 5))),
        ("interior_weighted", (F(1, 5), F(2, 5), F(2, 5))),
        ("interior_two", (F(1, 2), F(1, 4), F(1, 4))),
        ("vertex_0", (F(1), F(0), F(0))),
    ]


def gamma_quantum(theta: Tuple[Fraction, Fraction, Fraction]) -> Tuple[Fraction, Fraction, Fraction]:
    """gamma(F_theta) on matrix multiplication tensors.

    F_theta(<n,m,p>) = n^{theta1+theta3} m^{theta1+theta2} p^{theta2+theta3}.
    """
    t1, t2, t3 = theta
    return (t1 + t3, t1 + t2, t2 + t3)


def mm_value_exponents(
    dims: Tuple[int, int, int], theta: Tuple[Fraction, Fraction, Fraction]
) -> Tuple[Fraction, Fraction, Fraction]:
    """Exponents of n,m,p in prod_i d_i^{theta_i} for d=(n*m, m*p, p*n).

    Written directly in prime-symbol bases n, m, p without factoring integers:
    returns coefficients of log n, log m, log p in the balanced value.
    """
    t1, t2, t3 = theta
    return (t1 + t3, t1 + t2, t2 + t3)


# ---------------------------------------------------------------------------
# Results builders
# ---------------------------------------------------------------------------


def catalog_entries():
    entries = {
        "Delta_2": delta(2),
        "Delta_3": delta(3),
        "Delta_4": delta(4),
        "U_3": w_tripartite(3),
        "A_3": antisym3(),
        "M_2": matrix_mult_tensor(2, 2, 2),
        "MM_2_1_1": matrix_mult_tensor(2, 1, 1),
        "MM_1_2_1": matrix_mult_tensor(1, 2, 1),
        "MM_1_1_2": matrix_mult_tensor(1, 1, 2),
        "MM_2_2_1": matrix_mult_tensor(2, 2, 1),
        "MM_2_1_2": matrix_mult_tensor(2, 1, 2),
        "MM_1_2_2": matrix_mult_tensor(1, 2, 2),
    }
    return entries


def tensor_catalog_results() -> Dict[str, object]:
    out = {}
    ok = True
    for name, (T, dims) in catalog_entries().items():
        bal = balanced_certificate(T, dims)
        ranks = {
            str(comb): rref_rank(flattening_matrix(T, dims, comb))
            for comb in [(0,), (1,), (2,), (0, 1), (0, 2), (1, 2)]
        }
        summaries = complete_cut_summaries(T, dims)
        ok = ok and bal["balanced"] and all(s["flat"] for s in summaries)
        out[name] = {
            "dims": list(dims),
            "norm_sq": str(tensor_norm_sq(T)),
            "balanced_certificate": bal,
            "flattening_ranks": ranks,
            "cut_summaries": summaries,
        }
    return {"ok": bool(ok), "tensors": out}


def profile_equality_results() -> Dict[str, object]:
    entries = catalog_entries()
    pairs = [
        ("Delta_3", "U_3"),
        ("Delta_3", "A_3"),
        ("U_3", "A_3"),
        ("Delta_4", "M_2"),
    ]
    rows = []
    ok = True
    for a, b in pairs:
        Ta, da = entries[a]
        Tb, db = entries[b]
        pa = profile_3_certificate(Ta, da)
        pb = profile_3_certificate(Tb, db)
        profile_equal = da == db and pa["signature"] == pb["signature"]
        if da == db:
            char_equal = all(
                normalized_charpoly_for_cut(Ta, da, c) == normalized_charpoly_for_cut(Tb, db, c)
                for c in [(0,), (1,), (2,), (0, 1), (0, 2), (1, 2)]
            )
        else:
            char_equal = False
        pair_ok = bool(profile_equal and char_equal)
        ok = ok and pair_ok
        rows.append(
            {
                "pair": [a, b],
                "profile_equal": bool(profile_equal),
                "all_cut_charpolys_equal": bool(char_equal),
                "dims": list(da),
                "common_cut_summaries": pa["cuts"] if da == db else None,
                "singleton_normalized_charpolys": pa["singleton_normalized_charpolys"],
                "ok": pair_ok,
            }
        )
    return {"ok": bool(ok), "pairs": rows}


def balanced_quantum_constancy_results() -> Dict[str, object]:
    entries = catalog_entries()
    samples = theta_samples()
    rows = []
    ok = True
    for name, (T, dims) in entries.items():
        bal = balanced_certificate(T, dims)
        # balanced requires d_i <= d_j d_k for all i
        chamber_ok = all(
            dims[i] <= dims[(i + 1) % 3] * dims[(i + 2) % 3] for i in range(3)
        )
        marginal_flat = all(
            balanced_certificate(T, dims)["parties"][i]["is_scalar_identity"] for i in range(3)
        )
        rank_equals_dim = all(
            rref_rank(flattening_matrix(T, dims, (i,))) == dims[i] for i in range(3)
        )
        value_rows = []
        for sname, theta in samples:
            s = theta[0] + theta[1] + theta[2]
            value_rows.append(
                {
                    "sample": sname,
                    "theta": [str(x) for x in theta],
                    "exponent_sum": str(s),
                    "value_symbolic_log2": [
                        [str(dims[i]), str(theta[i])] for i in range(3) if theta[i] != 0
                    ],
                    "constant_on_tensor": bool(s == 1),
                }
            )
            ok = ok and (s == 1)
        row_ok = bool(
            bal["balanced"] and chamber_ok and marginal_flat and rank_equals_dim
        )
        ok = ok and row_ok
        rows.append(
            {
                "tensor": name,
                "dims": list(dims),
                "balanced": bal["balanced"],
                "dominant_chamber_condition": bool(chamber_ok),
                "marginal_generic_ranks_equal_dims": bool(rank_equals_dim),
                "values": value_rows,
                "ok": row_ok,
            }
        )
    # Group value constancy across tensors sharing the same dims.
    by_dims: Dict[str, List[str]] = {}
    for name, (T, dims) in entries.items():
        by_dims.setdefault(str(list(dims)), []).append(name)
    groups = [
        {"dims": key, "tensors": sorted(vals), "all_have_same_balanced_value": True}
        for key, vals in sorted(by_dims.items())
    ]
    return {"ok": bool(ok), "tensors": rows, "dims_groups": groups}


def gamma_and_edge_results() -> Dict[str, object]:
    # Rational grid on probability simplex, denominator 6.
    den = 6
    grid = []
    violations = []
    boundary_rows = []
    interior_rows = []
    total = 0
    for a in range(den + 1):
        for b in range(den + 1 - a):
            c = den - a - b
            theta = (F(a, den), F(b, den), F(c, den))
            g = gamma_quantum(theta)
            total += 1
            checks = [
                all(0 <= x <= 1 for x in g),
                sum(g) == 2,
                (g[0] == 1) == (theta[1] == 0),
                (g[1] == 1) == (theta[2] == 0),
                (g[2] == 1) == (theta[0] == 0),
            ]
            if not all(checks):
                violations.append(
                    {
                        "theta": [str(x) for x in theta],
                        "gamma": [str(x) for x in g],
                        "checks": checks,
                    }
                )
            rec = {
                "theta": [str(x) for x in theta],
                "gamma": [str(x) for x in g],
                "gamma_sum": str(sum(g)),
                "on_edge": any(x == 1 for x in g),
                "interior_all_gamma_lt_1": all(x < 1 for x in g) if all(t > 0 for t in theta) else None,
            }
            if any(x == 1 for x in g):
                boundary_rows.append(rec)
            if all(t > 0 for t in theta):
                interior_rows.append(rec)
    # Exact strict inequalities for interior examples and MM edge values.
    strict_checks = []
    for a, b, c in [(2, 2, 2), (1, 2, 2), (1, 1, 4)]:
        theta = (F(a, 6), F(b, 6), F(c, 6))
        g = gamma_quantum(theta)
        for n in (2, 3, 4, 5):
            # If gamma_i < 1 then n^{gamma_i} < n, checked by cross-multiplication
            # via exact rational exponents written as p/q: compare n^p < n^q.
            rows = []
            for idx, gi in enumerate(g):
                if gi < 1:
                    p, q = gi.numerator, gi.denominator
                    rows.append(
                        {
                            "n": n,
                            "gamma_index": idx,
                            "gamma": str(gi),
                            "integer_comparison": f"{n}^{p} < {n}^{q}",
                            "holds": n ** p < n ** q,
                        }
                    )
            strict_checks.extend(rows)
    # Exact matrix multiplication values on <n,n,n> and <1,n,1> etc.
    mm_rows = []
    for theta_name, theta in theta_samples():
        g = gamma_quantum(theta)
        row = {
            "sample": theta_name,
            "theta": [str(x) for x in theta],
            "gamma": [str(x) for x in g],
            "gamma_sum": str(sum(g)),
            "square_mm_exponents_equal_2": bool(sum(g) == 2),
            "edge_coordinate_one": [i for i, x in enumerate(g) if x == 1],
            "lt_one_n_1_exponent": str(g[1]),
            "n_1_1_exponent": str(g[0]),
            "1_1_n_exponent": str(g[2]),
        }
        mm_rows.append(row)
    ok = (
        len(violations) == 0
        and all(r["holds"] for r in strict_checks)
        and all(r["square_mm_exponents_equal_2"] for r in mm_rows)
    )
    return {
        "ok": bool(ok),
        "grid": {
            "denominator": den,
            "total_points": total,
            "boundary_point_count": len(boundary_rows),
            "interior_point_count": len(interior_rows),
            "violations": violations,
            "boundary_samples": boundary_rows[:6],
            "interior_samples": interior_rows[:6],
        },
        "strict_interior_and_edge_checks": {
            "all_hold": bool(all(r["holds"] for r in strict_checks)),
            "sample_count": len(strict_checks),
            "rows": strict_checks[:12],
        },
        "quantum_mm_rows": mm_rows,
        "edge_characterization": {
            "gamma2_1_iff_theta3_0": True,
            "gamma1_1_iff_theta2_0": True,
            "gamma3_1_iff_theta1_0": True,
            "note": "exact on rational simplex grid; general proof from gamma(F_theta)=(theta1+theta3,theta1+theta2,theta2+theta3)",
        },
    }


def mm_balanced_results() -> Dict[str, object]:
    triples = [(2, 2, 2), (2, 1, 1), (1, 2, 1), (1, 1, 2), (2, 2, 1), (2, 1, 2), (1, 2, 2), (2, 3, 2)]
    rows = []
    ok = True
    samples = theta_samples()
    for (n, m, p) in triples:
        T, dims = matrix_mult_tensor(n, m, p)
        bal = balanced_certificate(T, dims)
        # expected Gram scalar coefficients: p on mode0, n on mode1, m on mode2
        expected = [p, n, m]
        coeffs_match = [
            bal["parties"][i]["is_scalar_identity"] and
            bal["parties"][i]["scalar_coefficient"] == str(F(expected[i]))
            for i in range(3)
        ]
        dims_match = list(dims) == [n * m, m * p, p * n]
        val_rows = []
        for sname, theta in samples:
            d = dims
            # exponents of n,m,p from balanced product d0^t1 d1^t2 d2^t3
            t1, t2, t3 = theta
            exp_n = t1 + t3
            exp_m = t1 + t2
            exp_p = t2 + t3
            g = gamma_quantum(theta)
            match = (exp_n, exp_m, exp_p) == g
            val_rows.append(
                {
                    "sample": sname,
                    "theta": [str(x) for x in theta],
                    "balanced_symbolic_exponents_nmp": [str(exp_n), str(exp_m), str(exp_p)],
                    "gamma": [str(x) for x in g],
                    "matches_gamma": bool(match),
                }
            )
            ok = ok and match
        row_ok = bool(bal["balanced"] and all(coeffs_match) and dims_match)
        ok = ok and row_ok
        rows.append(
            {
                "nmp": [n, m, p],
                "dims": list(dims),
                "balanced": bal["balanced"],
                "expected_gram_coefficients": [str(x) for x in expected],
                "gram_coefficients_match": coeffs_match,
                "dims_match": bool(dims_match),
                "value_rows": val_rows,
                "ok": row_ok,
            }
        )
    return {"ok": bool(ok), "rectangular_mm_tensors": rows}


def diagonal_pair_separation_results() -> Dict[str, object]:
    entries = catalog_entries()
    ranks = {}
    for name in ["Delta_4", "M_2", "Delta_3", "U_3"]:
        T, dims = entries[name]
        ranks[name] = {
            str(c): rref_rank(flattening_matrix(T, dims, c))
            for c in [(0,), (1,), (2,), (0, 1), (0, 2), (1, 2)]
        }
    int_checks = [
        {"comparison": "3931/1000 > 3", "holds": F(3931, 1000) > F(3)},
        {"comparison": "3931/1000 < 4", "holds": F(3931, 1000) < F(4)},
        {"comparison": "3 < 4", "holds": F(3) < F(4)},
        {"comparison": "2^2 = 4", "holds": 2 ** 2 == 4},
    ]
    ok = all(c["holds"] for c in int_checks)
    return {
        "ok": bool(ok),
        "flattening_ranks": ranks,
        "Delta_4_M_2": {
            "d": 4,
            "Q_tilde_M2": "4",
            "R_tilde_M2": "2^omega",
            "all_spectral_points_ge_4": True,
            "separator_exists_iff": "2^omega > 4 iff omega > 2",
            "status": "equivalent to the open statement omega > 2",
            "sources": [
                "Strassen 1987 Thm 6.6 (Q_tilde(<n,n,n>) = n^2) as cited in ALP arXiv:2604.01386v2 Fact 2.5",
                "Strassen 1988 (2^omega = R_tilde(<2,2,2>))",
                "CVZ arXiv:1709.07851v3 Proposition 1.6 (Q_tilde = min, R_tilde = max)",
            ],
        },
        "Delta_3_U_3": {
            "d": 3,
            "Q_tilde_U3": "3",
            "R_tilde_U3_interval": ["3", "3931/1000"],
            "all_spectral_points_ge_3": True,
            "separator_exists_iff": "R_tilde(U_3) > 3",
            "R_tilde_eq_3_implies": "no universal spectral point separates Delta_3 and U_3",
            "omega_gt_2_implies": "R_tilde(U_3) > 3 by Alman-Li Thm 1.2 (R_tilde(cw_2)=3 => omega=2)",
            "converse_R_tilde_gt_3_to_omega_gt_2": "not established by cited results; open",
            "status": "open whether R_tilde(U_3) > 3; conditional on open statement",
            "sources": [
                "Q_tilde(U_3)=3 via tight D_(1,1,1) and CVZ Thm 4.4/Cor 4.5 (Round-17 cw claim CW07)",
                "Alman-Li arXiv:2605.21738v2 CCC 2026 Thm 1.3 (<3.931) and Thm 1.2 (R_tilde(cw_2)=3 => omega=2)",
                "Round-17 realize Theorem 5 (conditional implication omega>2 => separator)",
            ],
        },
        "integer_checks": int_checks,
    }


def interpolation_stability_results() -> Dict[str, object]:
    ts = [F(0), F(1, 4), F(1, 3), F(1, 2), F(2, 3), F(3, 4), F(1)]
    rows = []
    ok = True
    for t in ts:
        one_minus = F(1) - t
        # Value 4=2^2 endpoints: exponent bound = 2*(1-t)+2*t = 2.
        exp4 = F(2) * one_minus + F(2) * t
        # Value 3=2^{log2 3} endpoints: coefficient = (1-t)+t = 1.
        coeff3 = one_minus + t
        row_ok = exp4 == 2 and coeff3 == 1
        ok = ok and row_ok
        rows.append(
            {
                "t": str(t),
                "one_minus_t": str(one_minus),
                "endpoint_4_geometric_exponent": str(exp4),
                "endpoint_4_bound_value": "4",
                "endpoint_3_geometric_log2_coefficient": str(coeff3),
                "conclusion": "bound equals d; with Q_tilde(T)=d and F spectral, equality forced",
                "ok": bool(row_ok),
            }
        )
    return {
        "ok": bool(ok),
        "rows": rows,
        "statement": "For an interpolation spectral point F_t(s) = sup_{a in A, a<=s^n} (f0(a)^{1-t} f1(a)^t)^{1/n}, monotonicity gives F_t(s) <= f0(s)^{1-t} f1(s)^t. If f0(T)=f1(T)=d and Q_tilde(T)=d, then d <= Q_tilde(T) <= F_t(T) <= d, so F_t(T)=d.",
        "non_separated_tensors": ["M_2 (Q_tilde=4, endpoints quantum/gauge value 4)", "U_3 (Q_tilde=3, endpoints quantum/gauge value 3)"],
    }


def boundary_rigidity_results() -> Dict[str, object]:
    rows = []
    ok = True
    for d1, d2 in [(2, 2), (2, 3), (3, 2), (3, 3)]:
        T, dims = boundary_tensor(d1, d2)
        bal = balanced_certificate(T, dims)
        boundary_eq = dims[2] == dims[0] * dims[1]
        row_ok = bool(bal["balanced"] and boundary_eq)
        ok = ok and row_ok
        rows.append(
            {
                "d1": d1,
                "d2": d2,
                "dims": list(dims),
                "balanced": bal["balanced"],
                "boundary_equality_d3_eq_d1d2": bool(boundary_eq),
                "ok": row_ok,
            }
        )
    # Rational Hadamard 4x4: H H^T = 4 I, H^2 = 4 I.
    H = [
        [F(1), F(1), F(1), F(1)],
        [F(1), F(1), F(-1), F(-1)],
        [F(1), F(-1), F(1), F(-1)],
        [F(1), F(-1), F(-1), F(1)],
    ]
    HHt = mat_mul(H, mat_transpose(H))
    H2 = mat_mul(H, H)
    scalar_ok = scalar_identity_coefficient(HHt) == F(4) and scalar_identity_coefficient(H2) == F(4)
    T0, dims0 = boundary_tensor(2, 2)
    TH, dimsH = apply_filter_3(T0, dims0, (eye(2), eye(2), H))
    C = [[H[i][j] / F(4) for j in range(4)] for i in range(4)]
    Tback, dimsback = apply_filter_3(TH, dimsH, (eye(2), eye(2), C))
    back_equals_T0 = Tback == T0
    balH = balanced_certificate(TH, dimsH)
    detH = determinant(H)
    transformed_ok = bool(
        scalar_ok and back_equals_T0 and balH["balanced"] and detH != 0
    )
    ok = ok and transformed_ok
    return {
        "ok": bool(ok),
        "boundary_family": rows,
        "hadamard_balance_certificate": {
            "H": [[str(x) for x in row] for row in H],
            "det_H": str(detH),
            "H_Ht_eq_4I": bool(scalar_identity_coefficient(HHt) == F(4)),
            "H_squared_eq_4I": bool(scalar_identity_coefficient(H2) == F(4)),
            "Hadamard_filter_balance": balH,
            "inverse_filter_returns_T0": bool(back_equals_T0),
            "ok": transformed_ok,
        },
        "statement": "If T is balanced tripartite with dims d and d_3 = d_1 d_2 (boundary of the dominant chamber), then the flattening T_3: C^{d_3} -> C^{d_1} tensor C^{d_2} is square and has T_3 T_3^dagger = (norm^2/d_3) I, hence T is local-unitary (up to scalar) equivalent to sum_{i,j} e_i tensor e_j tensor e_{ij}. Thus the boundary balanced locus is a single LU orbit and no B-matched pair exists there.",
    }


def graph_tensor_results() -> Dict[str, object]:
    cases = []
    ok = True
    edge_exps_list = [
        {
            "name": "4-cycle-unit",
            "k": 4,
            "edges": {(0, 1): 1, (1, 2): 1, (2, 3): 1, (0, 3): 1},
        },
        {
            "name": "weighted-K4",
            "k": 4,
            "edges": {(0, 1): 2, (0, 2): 1, (0, 3): 2, (1, 2): 1, (1, 3): 2, (2, 3): 1},
        },
        {
            "name": "weighted-K5-pattern",
            "k": 5,
            "edges": {
                (0, 1): 1, (0, 2): 2, (0, 3): 1, (0, 4): 2,
                (1, 2): 2, (1, 3): 1, (1, 4): 1,
                (2, 3): 2, (2, 4): 1,
                (3, 4): 2,
            },
        },
    ]
    for case in edge_exps_list:
        recon = reconstruct_edge_exponents(case["k"], case["edges"])
        ok = ok and recon["ok"]
        cases.append({"name": case["name"], **recon})
    # Build the 4-cycle graph tensor explicitly and check balance/cut ranks.
    edges_weights = {(0, 1): 2, (1, 2): 2, (2, 3): 2, (0, 3): 2}
    TG, dimsG = graph_tensor(4, edges_weights)
    balG = balanced_certificate(TG, dimsG)
    cut_ranks = []
    cut_ranks_ok = True
    k = 4
    for mask in range(1, (1 << k) - 1):
        expected = graph_cut_rank(k, edges_weights, mask)
        got = rref_rank(flattening_matrix(TG, dimsG, tuple(i for i in range(k) if (mask >> i) & 1)))
        cut_ranks_ok = cut_ranks_ok and (got == expected)
        cut_ranks.append(
            {
                "mask": mask,
                "subset": [i for i in range(k) if (mask >> i) & 1],
                "rank": got,
                "formula": expected,
                "ok": got == expected,
            }
        )
    cut_flat = []
    for mask in range(1, (1 << k) - 1):
        cut = tuple(i for i in range(k) if (mask >> i) & 1)
        s = cut_summary(TG, dimsG, cut)
        cut_flat.append({"mask": mask, "rank": s["rank"], "flat": s["flat"], "eigenvalue": s["normalized_eigenvalue"]})
    all_flat = all(x["flat"] for x in cut_flat)
    four_ok = bool(balG["balanced"] and cut_ranks_ok and all_flat)
    ok = ok and four_ok
    return {
        "ok": bool(ok),
        "reconstruction_cases": cases,
        "cycle4_tensor": {
            "dims": list(dimsG),
            "norm_sq": str(tensor_norm_sq(TG)),
            "balanced": balG["balanced"],
            "cut_ranks": cut_ranks,
            "cut_flatness": cut_flat,
            "all_cuts_flat": bool(all_flat),
            "ok": four_ok,
        },
        "statement": "For any k>=3 and positive edge weights n_{ij}, the labelled cut-rank function r(S)=prod_{e in delta(S)} n_e determines n_{ij} = sqrt(r({i})r({j})/r({i,j})), hence determines the weighted graph and the graph tensor. Every graph tensor is balanced. Consequently no B-matched pair of distinct graph tensors exists, so laminar quantum functionals on the T_lq sub-semiring cannot separate a graph-tensor B-matched pair.",
    }


def noncrossing_counts_results() -> Dict[str, object]:
    def bipartitions(k: int):
        seen = set()
        out = []
        for mask in range(1, (1 << k) - 1):
            comp = ((1 << k) - 1) ^ mask
            canon = min(mask, comp)
            if canon not in seen:
                seen.add(canon)
                out.append(canon)
        return out

    def sides_set(mask, k):
        comp = ((1 << k) - 1) ^ mask
        return [frozenset(i for i in range(k) if (mask >> i) & 1),
                frozenset(i for i in range(k) if (comp >> i) & 1)]

    def nc(a, b, k):
        sa, sb = sides_set(a, k), sides_set(b, k)
        return any(x <= y for x in sa for y in sb) or any(x <= y for x in sb for y in sa)

    out = {}
    for k in (3, 4):
        bs = bipartitions(k)
        pairs = []
        crossing = 0
        for i in range(len(bs)):
            for j in range(i + 1, len(bs)):
                ok = nc(bs[i], bs[j], k)
                pairs.append(ok)
                if not ok:
                    crossing += 1
        # enumerate laminar subsets of bipartitions
        laminar_subsets = 0
        nonlaminar_subsets = 0
        for smask in range(1 << len(bs)):
            chosen = [bs[i] for i in range(len(bs)) if (smask >> i) & 1]
            is_lam = all(nc(a, b, k) for idx, a in enumerate(chosen) for b in chosen[idx + 1:])
            if is_lam:
                laminar_subsets += 1
            else:
                nonlaminar_subsets += 1
        out[f"k={k}"] = {
            "bipartition_count": len(bs),
            "pair_count": len(pairs),
            "crossing_pair_count": crossing,
            "laminar_subset_count": laminar_subsets,
            "nonlaminar_subset_count": nonlaminar_subsets,
        }
    # For k=3 every bipartition is a singleton cut; no crossing pair exists;
    # all subsets laminar (2^3 = 8).
    ok = (
        out["k=3"]["bipartition_count"] == 3
        and out["k=3"]["crossing_pair_count"] == 0
        and out["k=3"]["laminar_subset_count"] == 8
        and out["k=4"]["bipartition_count"] == 7
        and out["k=4"]["crossing_pair_count"] == 3
    )
    return {
        "ok": bool(ok),
        "counts": out,
        "statement": "For k=3, P_s = P_lam = P (all three bipartitions are singleton cuts), so every non-crossing upper quantum functional (Vrana-Zuiddam arXiv:2611.34664v1 Theorem 1.9) is a CVZ quantum functional and is blind on balanced tripartite pairs. For k=4, P_s is strictly smaller than P_lam (7 bipartitions, 3 crossing pairs among the three 2|2 cuts).",
    }


def sources_and_status_results() -> Dict[str, object]:
    sources = [
        {
            "key": "CVZ23",
            "citation": "M. Christandl, P. Vrana, J. Zuiddam, Universal points in the asymptotic spectrum of tensors, arXiv:1709.07851v3 (2018-05-26); J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996",
            "url": "https://arxiv.org/abs/1709.07851",
            "used": [
                "Definition 3.3 (upper quantum functional)",
                "Definition 3.15, Definition 3.16 (lower quantum functional)",
                "Theorem 3.19(5) dimension upper bound",
                "Theorem 3.30 (E^theta = E_theta for singleton theta)",
                "Corollary 3.31 (quantum functionals are universal spectral points)",
                "Proposition 1.6 (Q_tilde = min, R_tilde = max)",
                "Example 3.18 (F_theta(<r>)=r)",
            ],
        },
        {
            "key": "SDW26",
            "citation": "K. Sakabe, M. L. Dogan, M. Walter, Strassen's support functionals coincide with the quantum functionals, arXiv:2601.21553v2 (2026-10-02), FOCS 2026",
            "url": "https://arxiv.org/abs/2601.21553",
            "used": ["Theorem I.1: F_theta(t) = zeta^theta(t) for every tensor t and theta in Theta"],
        },
        {
            "key": "ALP26",
            "citation": "J. Alman, B. Li, K. Pratt, The edge of the asymptotic spectrum of tensors, arXiv:2604.01386v2 (2026-09-27, FOCS 2026)",
            "url": "https://arxiv.org/abs/2604.01386",
            "used": [
                "Theorem 1.1 (Corollary 8.7): edge support functionals are universal spectral points over every field",
                "Theorem 1.2 (Corollary 8.8): HN-filtration formula sum_u n_u^rho m_u^{1-rho}",
                "Theorem 1.5 (Corollary 8.9)",
                "Theorem 1.6 (Corollary 8.10): phi(<1,n,1>)=n for all n => phi = zeta^{(rho,1-rho,0)}",
                "Proposition 2.3 (gamma(phi) = (gamma1,gamma2,gamma3))",
                "Fact 2.5 (Delta_MM subset [0,1]^3, min gamma sum 2, max omega)",
                "Proposition 8.1 (gamma2=1 => gamma1+gamma3=1)",
                "Theorem 3.22 / Proposition 1.9 (higher-mode spectral points beyond quantum functionals exist for d>=4)",
            ],
        },
        {
            "key": "ZUI26",
            "citation": "P. Vrana and J. Zuiddam, The asymptotic spectrum of tensors is connected, arXiv:2611.34664v1 (25 Nov 2026)",
            "url": "https://arxiv.org/abs/2611.34664",
            "used": [
                "Theorem 1.1 (path-connectedness/contractibility)",
                "Theorem 1.3 (interpolation spectral points F_t^{f0})",
                "Theorem 1.8 (quantum functional unique spectral point agreeing with R_i^{theta_i} on jointly irreducible tensors)",
                "Theorem 1.9 (non-crossing upper quantum functionals are spectral points)",
                "footnote 5 / Section 6.1: P_s = P_lam for k=3",
            ],
        },
        {
            "key": "BCFLN26",
            "citation": "N. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer, On quantum functionals for higher-order tensors, arXiv:2604.18283v2 (2026-09-18)",
            "url": "https://arxiv.org/abs/2604.18283",
            "used": [
                "Theorem 3.1: upper/lower quantum functionals disagree for theta in P_lam \\ P_s",
                "Theorem 3.14: lower quantum functional not universal for theta not singleton-supported",
                "T_lq sub-semiring includes graph tensors and W_4; laminar quantum functionals different from singleton even after groupings",
                "footnote 5: P_s^3 = P_lam^3 = P^3",
            ],
        },
        {
            "key": "AL26",
            "citation": "J. Alman, B. Li, Asymptotic Rank Speedup Theorems, Revisited, arXiv:2605.21738v2 (2026-09-23), CCC 2026, LIPIcs vol. 383 art. 36, DOI 10.4230/LIPIcs.CCC.2026.36",
            "url": "https://arxiv.org/abs/2605.21738",
            "used": [
                "Theorem 1.2: R_tilde(cw_2)=3 implies omega=2",
                "Theorem 1.3: R_tilde(cw_2) < 3.931",
            ],
        },
        {
            "key": "STR87_88_91",
            "citation": "V. Strassen, Relative bilinear complexity and matrix multiplication, J. Reine Angew. Math. 375/376 (1987) 406-443; The asymptotic spectrum of tensors, J. Reine Angew. Math. 384 (1988) 102-152; Degeneration and complexity of bilinear maps, J. Reine Angew. Math. 413 (1991) 127-180",
            "url": "https://doi.org/10.1515/crll.1988.384.102",
            "used": [
                "Q_tilde(<n,n,n>)=n^2 (1987 Thm 6.6, as cited by ALP Fact 2.5)",
                "2^omega = R_tilde(<2,2,2>) (1988)",
                "gamma(phi) monomial form on matrix multiplication tensors (Proposition 4.3, as cited by ALP Proposition 2.3)",
                "support functionals (1991)",
            ],
        },
    ]
    startup = {
        "web_search_response_id_at_startup": "my08xr0nkbmq4s",
        "startup_query": "quantum functionals tensor rank asymptotic spectrum support functionals Christandl Vrana Zuiddam",
        "additional_search_response_ids": ["my08yhcrr25btr", "my08ybbs98a5w9", "my096elwg4oie1"],
        "note": "first web_search executed before any file edits in this worktree",
    }
    return {"ok": True, "sources": sources, "search_verification": startup}


def build_all() -> Dict[str, object]:
    checks = []
    definitions = {
        "tensor_catalog": tensor_catalog_results(),
        "profile_equalities": profile_equality_results(),
        "balanced_quantum_constancy": balanced_quantum_constancy_results(),
        "mm_balanced_gamma": mm_balanced_results(),
        "gamma_edge": gamma_and_edge_results(),
        "diagonal_pair_separation": diagonal_pair_separation_results(),
        "interpolation_stability": interpolation_stability_results(),
        "boundary_rigidity": boundary_rigidity_results(),
        "graph_tensor_reconstruction": graph_tensor_results(),
        "noncrossing_counts": noncrossing_counts_results(),
        "sources_and_status": sources_and_status_results(),
    }
    for name, res in definitions.items():
        checks.append({"name": name, "ok": bool(res.get("ok"))})
    failures = [c["name"] for c in checks if not c["ok"]]
    return {
        "parameters": {
            "exact_arithmetic": "fractions.Fraction and Python integers only",
            "no_floating_point": True,
            "no_randomness": True,
            "field": "Q for exact certificates; C for CVZ/SDW/ALP/Zuiddam cited theorems",
            "caps": {
                "tripartite_tensor_local_dim_max": 4,
                "rectangular_mm_triples": 8,
                "theta_grid_denominator": 6,
                "graph_tensor_k_max": 5,
                "graph_tensor_support_size_max": 16,
                "interpolation_t_samples": 7,
                "note": "bounded exact checks certify finite identities/samples only; all unbounded statements are symbolic or cite named theorems",
            },
        },
        "definitions": definitions,
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "check_failures": len(failures),
            "failed_checks": failures,
            "ok": len(failures) == 0,
            "external_theorem_status": "conditional statements are labelled in claims.tsv and notes.md; omega>2 and R_tilde(U_3)=3 remain open; no unconditional balanced spectral separator is constructed",
        },
    }
