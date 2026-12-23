"""Round-16 lane B4 `separations`: exact core (standard library only).

This module proves/checks exact algebra for:
  1. Target baseline formalization (exact/border/asymptotic rank, flattening
     ranks/spectra, entropy, matroid connectivity, treewidth/branchwidth/
     cutwidth, quantum/support functionals, Euclidean/tripod prices).
  2. The Euclidean cut-collapse theorem for products of shared labels: the
     Euclidean price is a nonnegative linear functional of the full party-cut
     flattening-rank profile, with geometry-only coefficients `a_U(S)`.
  3. Family separations: the Coppersmith-Winograd-type family
     `(diag_d, W_d)` with equal flattening ranks across every party bipartition
     and strictly different Euclidean price for all d >= 25 (parameterised by
     `(d, t)` tensor powers), and the EPR/GHZ null-direction family where all
     party-cut spectra/entropies/ranks and the Euclidean price coincide while
     the conditional tripod price differs (algebraically by `2u/3`).
  4. Constructive exact algorithms with cost analysis for Euclidean prices,
     cut-decomposition coefficients and separator decisions on rational-distance
     placements.
  5. Negative/obstruction certificates: exact cut-incidence kernels for
     n <= 6, the unique triple relation for n <= 5, six extra null relations at
     n = 6, and the exact n = 6 non-identifiability witness.

All arithmetic is exact: integers, `fractions.Fraction`, and integer/Fraction
planar coordinates whose required pairwise distances are rational. No floating
point, randomness, wall clock or sibling-lane imports.
"""

from __future__ import annotations

from collections import defaultdict
from fractions import Fraction
from functools import reduce
from itertools import combinations, product
from math import gcd, isqrt
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

F = Fraction

# ---------------------------------------------------------------------------
# Exact linear algebra over Q
# ---------------------------------------------------------------------------


def rref_fraction(rows: Sequence[Sequence[object]]) -> Tuple[List[List[Fraction]], List[int]]:
    """Reduced row echelon form of a matrix over Q; returns (nonzero rows, pivots)."""
    if not rows:
        return [], []
    R = [[F(x) for x in row] for row in rows]
    m = len(R)
    n = len(R[0])
    pivots: List[int] = []
    row = 0
    for col in range(n):
        p = None
        for i in range(row, m):
            if R[i][col] != 0:
                p = i
                break
        if p is None:
            continue
        R[row], R[p] = R[p], R[row]
        pv = R[row][col]
        R[row] = [x / pv for x in R[row]]
        for i in range(m):
            if i != row and R[i][col] != 0:
                f = R[i][col]
                R[i] = [R[i][j] - f * R[row][j] for j in range(n)]
        pivots.append(col)
        row += 1
        if row == m:
            break
    return R[:row], pivots


def matrix_rank_fraction(rows: Sequence[Sequence[object]]) -> int:
    if not rows:
        return 0
    _, pivots = rref_fraction(rows)
    return len(pivots)


def nullspace_fraction(rows: Sequence[Sequence[object]]) -> List[List[Fraction]]:
    """Basis of {v : rows @ v = 0} over Q."""
    if not rows:
        return []
    m = len(rows)
    n = len(rows[0])
    R, pivots = rref_fraction(rows)
    free = [j for j in range(n) if j not in pivots]
    basis: List[List[Fraction]] = []
    for f in free:
        v = [F(0)] * n
        v[f] = F(1)
        for i, col in enumerate(pivots):
            v[col] = -R[i][f]
        basis.append(v)
    return basis


def solve_linear_fraction(
    A: Sequence[Sequence[object]], b: Sequence[object]
) -> Tuple[Optional[List[Fraction]], Optional[List[int]]]:
    """Solve A x = b over Q. Returns (particular solution, pivots) or (None, None)."""
    m = len(A)
    n = len(A[0]) if m else 0
    aug = [[F(x) for x in row] + [F(bi)] for row, bi in zip(A, b)]
    pivots: List[int] = []
    row = 0
    for col in range(n):
        p = None
        for i in range(row, m):
            if aug[i][col] != 0:
                p = i
                break
        if p is None:
            continue
        aug[row], aug[p] = aug[p], aug[row]
        pv = aug[row][col]
        aug[row] = [x / pv for x in aug[row]]
        for i in range(m):
            if i != row and aug[i][col] != 0:
                f = aug[i][col]
                aug[i] = [aug[i][j] - f * aug[row][j] for j in range(n + 1)]
        pivots.append(col)
        row += 1
        if row == m:
            break
    for i in range(row, m):
        if all(aug[i][j] == 0 for j in range(n)) and aug[i][n] != 0:
            return None, None
    x = [F(0)] * n
    for i, col in enumerate(pivots):
        x[col] = aug[i][n]
    return x, pivots


def frac_str(x: Fraction) -> str:
    return str(x)


def frac_list(xs: Iterable[Fraction]) -> List[str]:
    return [str(x) for x in xs]


# ---------------------------------------------------------------------------
# Cut incidence / hyperedge products
# ---------------------------------------------------------------------------


def site_cut_reps(n: int) -> List[frozenset]:
    """One representative U per unordered nontrivial cut {U, U^c}, containing 0."""
    out: List[frozenset] = []
    for mask in range(1, 1 << n):
        U = frozenset(i for i in range(n) if (mask >> i) & 1)
        if 0 in U and len(U) < n:
            out.append(U)
    return out


def hyperedge_subsets(n: int) -> List[frozenset]:
    """All potential shared-label supports I with 2 <= |I| <= n (including full S)."""
    out: List[frozenset] = []
    for k in range(2, n + 1):
        for e in combinations(range(n), k):
            out.append(frozenset(e))
    return out


def crosses(e: frozenset, U: frozenset) -> bool:
    return bool(e & U) and bool(e - U)


def cut_incidence_matrix(n: int) -> Tuple[List[frozenset], List[frozenset], List[List[int]]]:
    """Return (edges, cuts, M) with M[u][e] = 1 iff edge e crosses cut u."""
    edges = hyperedge_subsets(n)
    cuts = site_cut_reps(n)
    M = [[1 if crosses(e, U) else 0 for e in edges] for U in cuts]
    return edges, cuts, M


def cut_profile(edges: Sequence[frozenset], cuts: Sequence[frozenset],
                multiplicities: Sequence[int]) -> List[int]:
    """Crossing-count profile lambda(U) = sum_e m_e * 1[e crosses U]."""
    out: List[int] = []
    for U in cuts:
        out.append(sum(int(m) for e, m in zip(edges, multiplicities) if crosses(e, U)))
    return out


def degree_profile(edges: Sequence[frozenset], n: int,
                   multiplicities: Sequence[int]) -> List[int]:
    """Local shared-label counts (log2 local flattening ranks for binary labels)."""
    deg = [0] * n
    for e, m in zip(edges, multiplicities):
        for i in e:
            deg[i] += int(m)
    return deg


def profile_price(cuts: Sequence[frozenset], a: Sequence[Fraction],
                  profile: Sequence[int]) -> Fraction:
    return sum(F(a_u) * F(lam) for a_u, lam in zip(a, profile))


# ---------------------------------------------------------------------------
# Exact planar geometry (rational pairwise distances only)
# ---------------------------------------------------------------------------


def exact_distance(p: Sequence[object], q: Sequence[object]) -> Fraction:
    """Exact Euclidean distance; raises unless the distance is rational."""
    dx = F(p[0]) - F(q[0])
    dy = F(p[1]) - F(q[1])
    d2 = dx * dx + dy * dy
    num, den = d2.numerator, d2.denominator
    rn, rd = isqrt(num), isqrt(den)
    if rn * rn == num and rd * rd == den:
        return F(rn, rd)
    raise ValueError(f"irrational distance squared={d2}")


def convex_hull(points: Sequence[Sequence[object]]) -> List[Tuple[Fraction, Fraction]]:
    """Exact monotone-chain convex hull (includes collinear endpoints, drops interior)."""
    pts = sorted({(F(x), F(y)) for x, y in points})
    if len(pts) <= 1:
        return pts

    def cross(o: Tuple[Fraction, Fraction], a: Tuple[Fraction, Fraction],
              b: Tuple[Fraction, Fraction]) -> Fraction:
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower: List[Tuple[Fraction, Fraction]] = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper: List[Tuple[Fraction, Fraction]] = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def mean_width_exact(points: Sequence[Sequence[object]], subset: Iterable[int]) -> Fraction:
    """Exact normalized mean width W(I) for a rational-distance planar point set.

    In the plane W(I) is half the perimeter of conv(points in I); for a segment
    it is the distance; for a singleton 0. Uses exact convex hull and rational
    pairwise distances.
    """
    I = sorted(set(int(i) for i in subset))
    if len(I) <= 1:
        return F(0)
    pts = [(F(points[i][0]), F(points[i][1])) for i in I]
    hull = convex_hull(pts)
    if len(hull) <= 1:
        return F(0)
    if len(hull) == 2:
        return exact_distance(hull[0], hull[1])
    per = F(0)
    for k in range(len(hull)):
        per += exact_distance(hull[k], hull[(k + 1) % len(hull)])
    return per / 2


def euclidean_price_exact(points: Sequence[Sequence[object]],
                          edges: Sequence[frozenset],
                          multiplicities: Optional[Sequence[int]] = None) -> Fraction:
    """Exact Euclidean price sum_e m_e W(I_e) for a product of binary shared labels."""
    if multiplicities is None:
        multiplicities = [1] * len(edges)
    return sum(F(m) * mean_width_exact(points, e) for e, m in zip(edges, multiplicities))


def config_triangle_345() -> List[Tuple[int, int]]:
    return [(0, 0), (3, 0), (0, 4)]


def config_rectangle_3x4() -> List[Tuple[int, int]]:
    return [(0, 0), (3, 0), (3, 4), (0, 4)]


def config_rectangle_center() -> List[Tuple[object, object]]:
    return [(0, 0), (3, 0), (3, 4), (0, 4), (F(3, 2), F(2))]


def config_collinear(n: int) -> List[Tuple[Fraction, Fraction]]:
    return [(F(i), F(0)) for i in range(n)]


# ---------------------------------------------------------------------------
# 1. Cut-incidence kernel and collapse theorem certificates
# ---------------------------------------------------------------------------


def triple_relation_vectors(n: int, edges: Sequence[frozenset]) -> List[List[Fraction]]:
    """Cut-indicator null vectors 2*1_triple - sum_{pairs in triple} 1_pair."""
    idx = {e: i for i, e in enumerate(edges)}
    out: List[List[Fraction]] = []
    for tri in combinations(range(n), 3):
        ft = frozenset(tri)
        if ft not in idx:
            continue
        v = [F(0)] * len(edges)
        v[idx[ft]] = F(2)
        ok = True
        for pair in combinations(tri, 2):
            fp = frozenset(pair)
            if fp not in idx:
                ok = False
                break
            v[idx[fp]] = -F(1)
        if ok:
            out.append(v)
    return out


def primitive_integer_vector(v: Sequence[Fraction]) -> List[int]:
    """Scale a rational vector to primitive integers (gcd = 1)."""
    den = 1
    for x in v:
        den = den * x.denominator // gcd(den, x.denominator)
    ints = [int(F(x) * den) for x in v]
    nz = [abs(x) for x in ints if x != 0]
    if nz:
        g = reduce(gcd, nz)
        ints = [x // g for x in ints]
    return ints


def cut_kernel_checks() -> Dict[str, object]:
    rows: List[Dict[str, object]] = []
    extra_witnesses: Dict[str, object] = {}
    for n in (3, 4, 5, 6):
        edges, cuts, M = cut_incidence_matrix(n)
        rank = matrix_rank_fraction(M)
        kern = nullspace_fraction(M)
        tri_vecs = triple_relation_vectors(n, edges)
        tri_rank = matrix_rank_fraction(tri_vecs) if tri_vecs else 0
        entry = {
            "n": n,
            "edges": len(edges),
            "cuts": len(cuts),
            "cut_matrix_rank": rank,
            "kernel_dim": len(kern),
            "triple_relation_span_dim": tri_rank,
            "extra_kernel_dim": len(kern) - tri_rank,
        }
        rows.append(entry)

        if len(kern) - tri_rank > 0:
            # Reduce each nullspace basis vector modulo the triple-relation span
            # to extract a primitive integer vector not generated by triples.
            if tri_vecs:
                R, piv = rref_fraction(tri_vecs)
            else:
                R, piv = [], []
            extra_vecs: List[List[Fraction]] = []
            for v in kern:
                w = list(v)
                for i, col in enumerate(piv):
                    f = w[col]
                    if f:
                        w = [w[j] - f * R[i][j] for j in range(len(w))]
                if any(x != 0 for x in w):
                    extra_vecs.append(w)
            v = extra_vecs[0]
            ints = primitive_integer_vector(v)
            pos = {edges[i]: ints[i] for i in range(len(edges)) if ints[i] > 0}
            neg = {edges[i]: -ints[i] for i in range(len(edges)) if ints[i] < 0}
            mismatches = 0
            for U in cuts:
                cp = sum(m for e, m in pos.items() if crosses(e, U))
                cn = sum(m for e, m in neg.items() if crosses(e, U))
                if cp != cn:
                    mismatches += 1
            if n == 5:
                pts = config_rectangle_center()
                label = "rectangle_3x4_center"
            else:
                pts = config_collinear(n)
                label = "collinear_6"
            w_dot_v = sum(
                (F(ints[i]) * mean_width_exact(pts, edges[i]) for i in range(len(edges))),
                F(0),
            )
            extra_witnesses[f"n{n}"] = {
                "n": n,
                "extra_kernel_dim": len(extra_vecs),
                "primitive_vector": ints,
                "vector_sum": sum(ints),
                "nonzero_entries": sum(1 for x in ints if x != 0),
                "positive_support": [
                    {"edge": sorted(e), "multiplicity": m}
                    for e, m in sorted(pos.items(), key=lambda kv: (len(kv[0]), sorted(kv[0])))
                ],
                "negative_support": [
                    {"edge": sorted(e), "multiplicity": m}
                    for e, m in sorted(neg.items(), key=lambda kv: (len(kv[0]), sorted(kv[0])))
                ],
                "cut_profile_mismatches": mismatches,
                "all_cut_counts_equal": mismatches == 0,
                "geometry_label": label,
                "W_dot_v": frac_str(w_dot_v),
                "W_orthogonal": w_dot_v == 0,
                "not_in_triple_span": True,
            }
    return {"rows": rows, "extra_witnesses": extra_witnesses}


def cut_span_checks() -> Dict[str, object]:
    configs = [
        ("triangle_3_4_5", config_triangle_345()),
        ("rectangle_3x4", config_rectangle_3x4()),
        ("rectangle_3x4_center", config_rectangle_center()),
        ("collinear_6", config_collinear(6)),
    ]
    results: List[Dict[str, object]] = []
    total_profile_checks = 0
    total_mismatches = 0
    for name, pts in configs:
        n = len(pts)
        edges, cuts, M = cut_incidence_matrix(n)
        E, C = len(edges), len(cuts)
        w = [mean_width_exact(pts, e) for e in edges]
        # M^T a = w : row e has coefficient M[u][e] for unknown a_u.
        A = [[F(M[u][e]) for u in range(C)] for e in range(E)]
        sol, piv = solve_linear_fraction(A, w)
        consistent = sol is not None
        residual_zero = False
        nonneg = False
        if sol is not None:
            residual = [sum(sol[u] * F(M[u][e]) for u in range(C)) - w[e] for e in range(E)]
            residual_zero = all(x == 0 for x in residual)
            nonneg = all(x >= 0 for x in sol)

        # Price-from-profile equality over a deterministic set of multiplicities.
        if E <= 11:
            samples = [list(m) for m in product((0, 1), repeat=E)]
        else:
            samples = []
            samples.append([1] * E)
            for i in range(E):
                m = [0] * E
                m[i] = 1
                samples.append(m)
            for i in range(min(E, 8)):
                for j in range(i + 1, min(E, 8)):
                    m = [0] * E
                    m[i] = 1
                    m[j] = 1
                    samples.append(m)
            samples.append([(7 * i + 3) % 3 for i in range(E)])
            samples.append([(5 * i * i + 2 * i + 1) % 4 for i in range(E)])
        mism = 0
        for mult in samples:
            direct = sum(F(m) * mean_width_exact(pts, e) for e, m in zip(edges, mult))
            prof = cut_profile(edges, cuts, mult)
            if sol is not None:
                via_cuts = profile_price(cuts, sol, prof)
                if via_cuts != direct:
                    mism += 1
            else:
                mism += 1
        total_profile_checks += len(samples)
        total_mismatches += mism

        entry: Dict[str, object] = {
            "name": name,
            "n": n,
            "edges": E,
            "cuts": C,
            "cut_matrix_rank": matrix_rank_fraction(M),
            "consistent": consistent,
            "residual_zero": residual_zero,
            "particular_solution": frac_list(sol) if sol is not None else None,
            "particular_solution_nonnegative": nonneg,
            "num_nonzero_coefficients": sum(1 for x in sol if x != 0) if sol is not None else None,
            "profile_price_samples": len(samples),
            "profile_price_mismatches": mism,
        }

        if name == "rectangle_3x4":
            # A nonnegative integer decomposition supported only on linearly
            # separable cuts (the diagonal cut {0,2}|{1,3} has coefficient 0).
            a_sep = [F(1), F(2), F(0), F(1), F(1), F(1), F(1)]
            sep_ok = all(
                sum(a_sep[u] * F(M[u][e]) for u in range(C)) == w[e] for e in range(E)
            )
            sep_nonneg = all(x >= 0 for x in a_sep)
            # Check the zero coefficient is on the alternating pair cut {0,2}.
            zero_idx = [i for i, x in enumerate(a_sep) if x == 0]
            zero_cuts = [sorted(cuts[i]) for i in zero_idx]
            entry["separable_support_solution"] = {
                "cuts": [sorted(c) for c in cuts],
                "coefficients": frac_list(a_sep),
                "matches_mean_width": sep_ok,
                "nonnegative": sep_nonneg,
                "zero_cuts": zero_cuts,
                "support_cuts": [
                    sorted(c) for i, c in enumerate(cuts) if a_sep[i] > 0
                ],
            }
        if name.startswith("collinear"):
            # Unit-gap prefix decomposition: W(I) = sum_{k=0}^{n-2} 1[I crosses {0..k}].
            prefix_coeff = {frozenset(range(k + 1)): F(1) for k in range(n - 1)}
            a_gap = [prefix_coeff.get(c, F(0)) for c in cuts]
            gap_ok = all(
                sum(a_gap[u] * F(M[u][e]) for u in range(C)) == w[e] for e in range(E)
            )
            entry["unit_gap_prefix_solution"] = {
                "coefficients": frac_list(a_gap),
                "matches_mean_width": gap_ok,
                "nonnegative": all(x >= 0 for x in a_gap),
            }
        results.append(entry)

    return {
        "configs": results,
        "total_profile_price_checks": total_profile_checks,
        "total_profile_price_mismatches": total_mismatches,
        "all_consistent": all(r["consistent"] for r in results),
        "all_residual_zero": all(r["residual_zero"] for r in results),
        "all_profile_prices_match": total_mismatches == 0,
    }


# ---------------------------------------------------------------------------
# 2. Family separation: diag_d versus W_d (Coppersmith-Winograd type)
# ---------------------------------------------------------------------------


def diag_tensor(d: int) -> Dict[Tuple[object, object, object], Fraction]:
    return {(j, j, j): F(1) for j in range(d)}


def w_tensor(d: int) -> Dict[Tuple[object, object, object], Fraction]:
    """U_d = sum_{j=1}^{d-1} (e_0 tensor e_j tensor e_j + cyclic)."""
    T: Dict[Tuple[object, object, object], Fraction] = {}
    for j in range(1, d):
        for key in ((0, j, j), (j, 0, j), (j, j, 0)):
            T[key] = T.get(key, F(0)) + F(1)
    return T


def tensor_product(
    T1: Dict[Tuple[object, object, object], Fraction],
    T2: Dict[Tuple[object, object, object], Fraction],
) -> Dict[Tuple[object, object, object], Fraction]:
    out: Dict[Tuple[object, object, object], Fraction] = defaultdict(F)
    for k1, v1 in T1.items():
        for k2, v2 in T2.items():
            key = ((k1[0], k2[0]), (k1[1], k2[1]), (k1[2], k2[2]))
            out[key] += v1 * v2
    return {k: v for k, v in out.items() if v != 0}


def tensor_power(T: Dict[Tuple[object, object, object], Fraction], t: int):
    if t < 1:
        raise ValueError("t must be >= 1")
    cur = T
    for _ in range(t - 1):
        cur = tensor_product(cur, T)
    return cur


def party_flatten_data(T: Dict[Tuple[object, object, object], Fraction], party: int):
    rows: Dict[object, Dict[Tuple[object, object], Fraction]] = defaultdict(dict)
    for key, val in T.items():
        r = key[party]
        col = tuple(key[i] for i in range(3) if i != party)
        rows[r][col] = rows[r].get(col, F(0)) + val
    rkeys = sorted(rows.keys(), key=repr)
    cols = sorted({c for row in rows.values() for c in row}, key=repr)
    M = [[rows[r].get(c, F(0)) for c in cols] for r in rkeys]
    return rkeys, cols, M


def party_flatten_rank(T: Dict[Tuple[object, object, object], Fraction], party: int) -> int:
    _, _, M = party_flatten_data(T, party)
    return matrix_rank_fraction(M)


def party_gram(T: Dict[Tuple[object, object, object], Fraction], party: int):
    rkeys, _, M = party_flatten_data(T, party)
    if not M:
        return rkeys, []
    G = [
        [sum(M[i][k] * M[j][k] for k in range(len(M[0]))) for j in range(len(M))]
        for i in range(len(M))
    ]
    return rkeys, G


def normalized_spectrum_from_gram(G: Sequence[Sequence[Fraction]]) -> List[Fraction]:
    """Normalized squared singular spectrum when G is diagonal; else raises."""
    diag = [G[i][i] for i in range(len(G))]
    if any(G[i][j] != 0 for i in range(len(G)) for j in range(len(G)) if i != j):
        raise ValueError("Gram matrix is not diagonal")
    tr = sum(diag)
    if tr == 0:
        return []
    return [x / tr for x in diag]


def w_family_checks(rank_d_scan: int = 8, threshold_d_max: int = 64) -> Dict[str, object]:
    rank_rows: List[Dict[str, object]] = []
    all_rank_equal = True
    for d in range(2, rank_d_scan + 1):
        Y = diag_tensor(d)
        U = w_tensor(d)
        ranks_y = [party_flatten_rank(Y, p) for p in range(3)]
        ranks_u = [party_flatten_rank(U, p) for p in range(3)]
        equal = ranks_y == ranks_u == [d, d, d]
        all_rank_equal = all_rank_equal and equal
        rank_rows.append({
            "d": d,
            "diag_ranks": ranks_y,
            "w_ranks": ranks_u,
            "all_equal_d": equal,
        })

    gram_rows: List[Dict[str, object]] = []
    for d in range(2, 7):
        Y = diag_tensor(d)
        U = w_tensor(d)
        rk_y, G_y = party_gram(Y, 0)
        rk_u, G_u = party_gram(U, 0)
        spec_y = normalized_spectrum_from_gram(G_y)
        spec_u = normalized_spectrum_from_gram(G_u)
        scalar_y = all(G_y[i][j] == (F(1) if i == j else F(0))
                       for i in range(len(G_y)) for j in range(len(G_y)))
        diag_u = [G_u[i][i] for i in range(len(G_u))]
        off_u_zero = all(G_u[i][j] == 0 for i in range(len(G_u))
                         for j in range(len(G_u)) if i != j)
        expected_diag_u = [F(d - 1)] + [F(2)] * (d - 1)
        gram_rows.append({
            "d": d,
            "diag_rank_0": len(rk_y),
            "w_rank_0": len(rk_u),
            "diag_gram_is_identity": scalar_y,
            "w_gram_diagonal": frac_list(diag_u),
            "w_gram_matches_d_minus_1_then_twos": off_u_zero and diag_u == expected_diag_u,
            "diag_normalized_spectrum": frac_list(spec_y),
            "w_normalized_spectrum": frac_list(spec_u),
            "spectra_equal": spec_y == spec_u,
        })

    # Exact strict-gap threshold of the ordinary-sum upper-bound certificate
    # comparison: exact H_E(Y_d) > wire upper bound for H_E(U_d) iff d^3 > 27(d-1)^2.
    # This is NOT the actual tensor-price separation threshold: the actual
    # threshold is open for 2 <= d <= 24 (including d=3).
    strict_ds = [d for d in range(2, threshold_d_max + 1)
                 if d ** 3 > 27 * (d - 1) ** 2]
    first_strict = strict_ds[0] if strict_ds else None
    # Proof that g(d)=d^3-27(d-1)^2 > 0 for every d >= 25:
    # g(25)=73 and g(d+1)-g(d)=3 d^2 - 51 d + 28 > 0 for d >= 25.
    diff_at_25 = 3 * 25 ** 2 - 51 * 25 + 28
    g25 = 25 ** 3 - 27 * 24 ** 2
    diff_quadratic_positive_from = None
    for d in range(2, threshold_d_max + 1):
        # 3d^2-51d+28 >0 and remains increasing for d>=9
        if 3 * d * d - 51 * d + 28 > 0 and d >= 9:
            diff_quadratic_positive_from = d
            break
    all_from_25 = all(d ** 3 > 27 * (d - 1) ** 2 for d in range(25, threshold_d_max + 1))
    none_below_25 = all(not (d ** 3 > 27 * (d - 1) ** 2) for d in range(2, 25))

    # Exact entropy/spectrum correction: base-2 von Neumann entropy of the
    # normalized squared spectrum.  H(Y_d)=log2 d; H(U_d)=log2 3-2/3+(2/3)log2(d-1);
    # H(Y_d)-H(U_d)=(1/3)log2(4 d^3/(27(d-1)^2)); sign = sign(4d^3-27(d-1)^2)
    # = sign((d-3)^2(4d-3)), positive for d>=2 except equality at d=3.
    entropy_factor_all_ok = True
    entropy_positive_except_d3 = True
    for d in range(2, threshold_d_max + 1):
        poly = 4 * d ** 3 - 27 * (d - 1) ** 2
        factored = (d - 3) ** 2 * (4 * d - 3)
        if poly != factored:
            entropy_factor_all_ok = False
        if (poly > 0) != (d != 3):
            entropy_positive_except_d3 = False
    entropy_spectra_correction = {
        "normalization": "base-2 von Neumann entropy of the normalized squared bipartite spectrum (sums to 1); equals log2 flattening rank only for flat spectra",
        "Y_d_spectrum": "(1/d repeated d times)",
        "U_d_spectrum": "(1/3, 2/(3(d-1)) repeated d-1 times)",
        "H_Y_d": "log2 d",
        "H_U_d": "log2 3 - 2/3 + (2/3) log2(d-1)",
        "H_Y_minus_H_U": "(1/3) log2(4 d^3 / (27 (d-1)^2))",
        "difference_sign_polynomial": "4 d^3 - 27 (d-1)^2 = (d-3)^2 (4d-3)",
        "factorization_checked_d_2_to_max": entropy_factor_all_ok,
        "H_Y_strictly_gt_H_U_for_d_ge_2_except_d3": entropy_positive_except_d3,
        "d2_witness": {
            "U_2_spectrum": ["1/3", "2/3"],
            "Y_2_spectrum": ["1/2", "1/2"],
            "H_U_2_symbolic": "log2 3 - 2/3",
            "H_Y_2_symbolic": "1",
            "exact_inequality": "4*2^3 = 32 > 27 = 27*1^2 (27 < 32)",
            "direction": "U_2 has strictly SMALLER entropy than Y_2 (corrected Round-16 statement)",
        },
        "d3_equality": "at d=3 both spectra are uniform (1/3,1/3,1/3) and H=log2 3",
        "large_d_asymptotic": "H(Y_d)-H(U_d) = (1/3) log2 d - (log2 3 - 2/3) + o(1); U_d has smaller entropy by ~(1/3) log2 d",
        "uniform_maximizes_entropy": "at fixed dimension the uniform spectrum maximizes von Neumann entropy",
    }

    # Tensor powers: exact ranks d^t and strict price ratio powers.
    power_rows: List[Dict[str, object]] = []
    for d, t in ((2, 2), (2, 3), (3, 2), (4, 2)):
        Yt = tensor_power(diag_tensor(d), t)
        Ut = tensor_power(w_tensor(d), t)
        ranks_y = [party_flatten_rank(Yt, p) for p in range(3)]
        ranks_u = [party_flatten_rank(Ut, p) for p in range(3)]
        power_rows.append({
            "d": d,
            "t": t,
            "expected_rank": d ** t,
            "diag_ranks": ranks_y,
            "w_ranks": ranks_u,
            "equal_d_power_t": ranks_y == ranks_u == [d ** t] * 3,
        })

    d25_powers = []
    for t in (1, 2, 3):
        lhs = (25 ** 3) ** t
        rhs = (27 * 24 ** 2) ** t
        d25_powers.append({
            "t": t,
            "integer_ratio_gt_1": lhs > rhs,
            "lhs": str(lhs),
            "rhs": str(rhs),
        })

    sample_ratios = []
    for d in (25, 30, 50, 64):
        ratio = F(d ** 3, 27 * (d - 1) ** 2)
        sample_ratios.append({
            "d": d,
            "ratio_d3_over_27_dminus1_sq": frac_str(ratio),
            "ratio_gt_1": ratio > 1,
            "two_times_price_gap_bits_is_log2_ratio": frac_str(ratio),
            "relative_gap_fraction_limit_note": "price gap = (1/2) log2 ratio; ratio ~ d/27, so relative gap tends to 1/3",
        })

    return {
        "rank_scan_d_max": rank_d_scan,
        "rank_rows": rank_rows,
        "all_rank_profiles_equal_d": all_rank_equal,
        "gram_rows": gram_rows,
        "threshold_scan_d_max": threshold_d_max,
        "strict_inequality_first_d": first_strict,
        "upper_bound_certificate_inequality_first_d": first_strict,
        "strict_inequality_meaning": "threshold of the comparison between exact H_E(Y_d)=(3/2)log2 d and the ordinary-sum wire upper bound H_E(U_d) <= (1/2)log2(27(d-1)^2); NOT the actual tensor-price separation threshold",
        "separation_certificate": "ordinary_sum_upper_bound",
        "certified_d_range": "d>=25" if first_strict == 25 else f"d>={first_strict}",
        "actual_price_threshold_status": "open",
        "actual_price_threshold_open_range": "2<=d<=24 (including d=3 unresolved)",
        "strict_inequality_none_below_25": none_below_25,
        "strict_inequality_all_25_to_max": all_from_25,
        "entropy_spectra_correction": entropy_spectra_correction,
        "proof_monotonicity": {
            "g25": g25,
            "g_diff_at_25": diff_at_25,
            "g_diff_quadratic_positive_from_d": diff_quadratic_positive_from,
        },
        "power_rows": power_rows,
        "d25_power_inequalities": d25_powers,
        "sample_exact_ratios": sample_ratios,
        "exact_rank_bounds_note": {
            "diag_d_exact_rank": "R(diag_d)=d: flattening lower bound d and d rank-1 terms",
            "w_d_rank_bounds": "d <= R(U_d) <= 3(d-1): flattening lower bound d; three fixed-vector wires upper bound",
            "exact_rank_not_claimed_equal": True,
        },
    }


# ---------------------------------------------------------------------------
# 3. EPR/GHZ normal forms, null direction, tripod-versus-Euclidean separation
# ---------------------------------------------------------------------------


def normal_form_tensor(e_ab: int, e_bc: int, e_ca: int, g: int):
    """Exact unnormalized tensor product of binary EPR pairs and GHZ triples.

    Local basis at each party is the tuple of bits on its incident labels.
    """
    labels: List[str] = (
        ["ab"] * e_ab + ["bc"] * e_bc + ["ca"] * e_ca + ["g"] * g
    )
    inc_a = [k for k, lab in enumerate(labels) if lab in ("ab", "ca", "g")]
    inc_b = [k for k, lab in enumerate(labels) if lab in ("ab", "bc", "g")]
    inc_c = [k for k, lab in enumerate(labels) if lab in ("bc", "ca", "g")]
    T: Dict[Tuple[object, object, object], Fraction] = {}
    for bits in product((0, 1), repeat=len(labels)):
        a = tuple(bits[k] for k in inc_a)
        b = tuple(bits[k] for k in inc_b)
        c = tuple(bits[k] for k in inc_c)
        T[(a, b, c)] = F(1)
    return T


def normal_form_checks() -> Dict[str, object]:
    # Exact Gram formula: Gram_A = 2^{e_bc} I_{2^{s_A}}, cyclic.
    gram_samples = [
        (0, 0, 0, 1), (1, 1, 1, 0), (0, 0, 0, 2), (1, 1, 1, 1),
        (2, 1, 1, 1), (1, 2, 2, 1), (2, 0, 2, 1), (0, 2, 0, 2),
    ]
    gram_rows = []
    all_gram_ok = True
    for e_ab, e_bc, e_ca, g in gram_samples:
        T = normal_form_tensor(e_ab, e_bc, e_ca, g)
        s = [e_ab + e_ca + g, e_ab + e_bc + g, e_bc + e_ca + g]
        expected = [2 ** e_bc, 2 ** e_ca, 2 ** e_ab]
        ok = True
        specs = []
        for party in range(3):
            rkeys, G = party_gram(T, party)
            d = len(rkeys)
            scalar = expected[party]
            good = d == 2 ** s[party]
            good = good and all(
                G[i][j] == (F(scalar) if i == j else F(0))
                for i in range(d) for j in range(d)
            )
            ok = ok and good
            spec = normalized_spectrum_from_gram(G)
            flat = len(spec) == d and all(x == F(1, d) for x in spec)
            specs.append({
                "party": party,
                "rank": d,
                "gram_scalar": scalar,
                "gram_scalar_identity": good,
                "normalized_flat": flat,
            })
        all_gram_ok = all_gram_ok and ok
        gram_rows.append({
            "counts": [e_ab, e_bc, e_ca, g],
            "local_log2_ranks": s,
            "party_checks": specs,
            "all_ok": ok,
        })

    # Null-direction algebra for all counts and u in a bounded grid.
    null_cases = 0
    s_mismatches = 0
    euclid_mismatches = 0
    tripod_mismatches = 0
    tripod_deltas = set()
    for e_ab in range(4):
        for e_bc in range(4):
            for e_ca in range(4):
                for g in range(4):
                    s0 = (e_ab + e_ca + g, e_ab + e_bc + g, e_bc + e_ca + g)
                    sum_e0 = e_ab + e_bc + e_ca
                    for u in range(3):
                        ep = (e_ab + u, e_bc + u, e_ca + u)
                        gp = g - 2 * u
                        if gp < 0:
                            continue
                        null_cases += 1
                        s1 = (ep[0] + ep[2] + gp, ep[0] + ep[1] + gp, ep[1] + ep[2] + gp)
                        if s0 != s1:
                            s_mismatches += 1
                        # Unit-arm tripod leaves at pairwise distance 2:
                        # Euclidean triple rate 3, pair rate 2.
                        e0 = F(2 * sum_e0 + 3 * g)
                        e1 = F(2 * sum(ep) + 3 * gp)
                        if e0 != e1:
                            euclid_mismatches += 1
                        # Tripod price 2*sum e + (8/3) g.
                        t0 = F(2 * sum_e0) + F(8, 3) * g
                        t1 = F(2 * sum(ep)) + F(8, 3) * gp
                        if t1 - t0 != F(2 * u, 3):
                            tripod_mismatches += 1
                        tripod_deltas.add(frac_str(t1 - t0))
    return {
        "gram_rows": gram_rows,
        "all_gram_formulas_ok": all_gram_ok,
        "null_direction_cases": null_cases,
        "null_s_mismatches": s_mismatches,
        "null_euclidean_mismatches": euclid_mismatches,
        "null_tripod_delta_mismatches": tripod_mismatches,
        "tripod_delta_values": sorted(tripod_deltas),
        "tripod_delta_formula": "tripod_price(after) - tripod_price(before) = 2*u/3 (unit arms, p=2, D=8/3)",
    }


def null_pair_tensor_checks() -> Dict[str, object]:
    """Verify normalized spectra/ranks equal for actual null-direction tensor pairs."""
    samples = [
        {"t": 1, "counts_a": [0, 0, 0, 2], "counts_b": [1, 1, 1, 0]},
        {"t": 2, "counts_a": [0, 0, 0, 4], "counts_b": [2, 2, 2, 0]},
    ]
    rows = []
    all_ok = True
    for smp in samples:
        Ta = normal_form_tensor(*smp["counts_a"])
        Tb = normal_form_tensor(*smp["counts_b"])
        ranks_a = [party_flatten_rank(Ta, p) for p in range(3)]
        ranks_b = [party_flatten_rank(Tb, p) for p in range(3)]
        spectra = []
        ok = ranks_a == ranks_b
        for T, label in ((Ta, "a"), (Tb, "b")):
            party_specs = []
            for p in range(3):
                rk, G = party_gram(T, p)
                spec = normalized_spectrum_from_gram(G)
                flat = len(spec) == len(rk) and len(spec) > 0 and all(
                    x == F(1, len(spec)) for x in spec
                )
                ok = ok and flat
                party_specs.append({"party": p, "rank": len(rk), "normalized_flat": flat})
            spectra.append({"label": label, "party_specs": party_specs})
        all_ok = all_ok and ok
        rows.append({
            "t": smp["t"],
            "counts_a": smp["counts_a"],
            "counts_b": smp["counts_b"],
            "ranks_a": ranks_a,
            "ranks_b": ranks_b,
            "ranks_equal": ranks_a == ranks_b,
            "spectra": spectra,
            "all_flat_and_equal": ok,
        })
    return {"samples": rows, "all_spectra_equal_flat": all_ok}


def tripod_family_table(max_t: int = 16) -> Dict[str, object]:
    """Exact scaled family: Rule 90 (GHZ^{2t}) versus Rule 102 (EPR triangle^t)."""
    rows = []
    all_equal_euclid = True
    all_rank_equal = True
    all_tripod_delta = True
    for t in range(1, max_t + 1):
        counts_90 = (0, 0, 0, 2 * t)
        counts_102 = (t, t, t, 0)
        s_90 = [counts_90[0] + counts_90[2] + counts_90[3],
                counts_90[0] + counts_90[1] + counts_90[3],
                counts_90[1] + counts_90[2] + counts_90[3]]
        s_102 = [counts_102[0] + counts_102[2] + counts_102[3],
                 counts_102[0] + counts_102[1] + counts_102[3],
                 counts_102[1] + counts_102[2] + counts_102[3]]
        if s_90 != s_102 or s_90 != [2 * t] * 3:
            all_rank_equal = False
        # Unit-arm tripod leaves: Euclidean triple rate 3, pair rate 2.
        p_e_90 = F(2 * sum(counts_90[:3]) + 3 * counts_90[3])
        p_e_102 = F(2 * sum(counts_102[:3]) + 3 * counts_102[3])
        if p_e_90 != p_e_102:
            all_equal_euclid = False
        p_t_90 = F(2 * sum(counts_90[:3])) + F(8, 3) * counts_90[3]
        p_t_102 = F(2 * sum(counts_102[:3])) + F(8, 3) * counts_102[3]
        if p_t_102 - p_t_90 != F(2 * t, 3):
            all_tripod_delta = False
        rows.append({
            "t": t,
            "rule90_counts": list(counts_90),
            "rule102_counts": list(counts_102),
            "local_log2_ranks": s_90,
            "euclidean_price_rule90": frac_str(p_e_90),
            "euclidean_price_rule102": frac_str(p_e_102),
            "tripod_price_rule90": frac_str(p_t_90),
            "tripod_price_rule102": frac_str(p_t_102),
            "tripod_raw_gap": frac_str(p_t_102 - p_t_90),
            "tripod_normalized_rule90": frac_str(p_t_90 / F(8, 3)),
            "tripod_normalized_rule102": frac_str(p_t_102 / F(8, 3)),
            "tripod_normalized_gap": frac_str((p_t_102 - p_t_90) / F(8, 3)),
        })
    return {
        "t_max": max_t,
        "rows": rows,
        "all_rank_profiles_equal": all_rank_equal,
        "all_euclidean_prices_equal": all_equal_euclid,
        "all_tripod_gaps_2t_over_3": all_tripod_delta,
        "conditional": "tripod separation is conditional on the unverified preprint contact value D(1,1,1)=8/3; Euclidean blindness is unconditional algebra",
    }


def cut_determined_price_checks() -> Dict[str, object]:
    """For linear tripartite normal-form prices, cut-determination iff c=3p/2."""
    rows = []
    mismatch = 0
    for p in (0, 1, 2, 3):
        for c in (F(0), F(2), F(3), F(8, 3), F(4)):
            zero_for_all_u = True
            deltas = set()
            for u in range(-2, 3):
                delta = F(u) * (3 * F(p) - 2 * F(c))
                deltas.add(frac_str(delta))
                if delta != 0:
                    zero_for_all_u = False
            expected_blind = (F(c) == F(3 * p, 2))
            if zero_for_all_u != expected_blind:
                mismatch += 1
            rows.append({
                "p": str(p),
                "c": frac_str(F(c)),
                "cut_determined_iff_c_eq_3p_over_2": zero_for_all_u,
                "expected_blind": expected_blind,
                "null_deltas": sorted(deltas),
            })
    return {
        "rows": rows,
        "mismatches": mismatch,
        "theorem": "P = (p/2)(s_A+s_B+s_C) + (c-3p/2)g; null direction changes P by u(3p-2c); cut-determined iff c=3p/2",
    }


# ---------------------------------------------------------------------------
# 4. Constructive exact algorithms: price, coefficients, separator decision
# ---------------------------------------------------------------------------


def geometry_cut_coefficients(points: Sequence[Sequence[object]]):
    """Solve M^T a = W exactly over Q for a rational-distance configuration."""
    n = len(points)
    edges, cuts, M = cut_incidence_matrix(n)
    E, C = len(edges), len(cuts)
    w = [mean_width_exact(points, e) for e in edges]
    A = [[F(M[u][e]) for u in range(C)] for e in range(E)]
    sol, piv = solve_linear_fraction(A, w)
    return edges, cuts, M, w, sol


def direct_price(points, edges, mult) -> Fraction:
    return sum(F(m) * mean_width_exact(points, e) for e, m in zip(edges, mult))


def cut_evaluated_price(cuts, coeffs, profile) -> Fraction:
    return profile_price(cuts, coeffs, profile)


def separator_decision(points, mult1, mult2) -> Dict[str, object]:
    """Exact sign of P(H1) - P(H2) for two products of shared labels."""
    edges, cuts, M, w, coeffs = geometry_cut_coefficients(points)
    assert coeffs is not None
    prof1 = cut_profile(edges, cuts, mult1)
    prof2 = cut_profile(edges, cuts, mult2)
    direct_diff = direct_price(points, edges, mult1) - direct_price(points, edges, mult2)
    profile_diff = cut_evaluated_price(cuts, coeffs, prof1) - cut_evaluated_price(
        cuts, coeffs, prof2
    )
    return {
        "direct_difference": frac_str(direct_diff),
        "profile_difference": frac_str(profile_diff),
        "agree": direct_diff == profile_diff,
        "sign": (1 if direct_diff > 0 else (-1 if direct_diff < 0 else 0)),
        "equal": direct_diff == 0,
    }


def algorithm_checks() -> Dict[str, object]:
    pts = config_rectangle_3x4()
    edges, cuts, M, w, coeffs = geometry_cut_coefficients(pts)
    assert coeffs is not None
    # Two concrete products: one label on each pair vs one 4-label.
    diff_same = separator_decision(pts, [1] * len(edges), [1] * len(edges))
    # Single 4-hyperedge not in hyperedge set; use a pair vs a triple.
    m1 = [0] * len(edges)
    m2 = [0] * len(edges)
    idx = {e: i for i, e in enumerate(edges)}
    m1[idx[frozenset({0, 1})]] = 1
    m2[idx[frozenset({0, 1, 2})]] = 1
    dec = separator_decision(pts, m1, m2)
    # Profile-only evaluation on all binary products of the rectangle.
    grid_ok = True
    grid_count = 0
    for mask in range(1 << len(edges)):
        mult = [(mask >> i) & 1 for i in range(len(edges))]
        prof = cut_profile(edges, cuts, mult)
        if cut_evaluated_price(cuts, coeffs, prof) != direct_price(pts, edges, mult):
            grid_ok = False
        grid_count += 1
    return {
        "rectangle_coefficients": {
            "cuts": [sorted(c) for c in cuts],
            "coefficients": frac_list(coeffs),
            "all_nonnegative": all(x >= 0 for x in coeffs),
        },
        "identical_product_difference": diff_same,
        "pair_vs_triple_decision": dec,
        "binary_grid_products_checked": grid_count,
        "binary_grid_all_match": grid_ok,
        "complexity": {
            "direct_hypergraph_price": "O(E * n log n) exact arithmetic operations for E distinct hyperedges and n sites (convex hull per hyperedge plus rational half-perimeter)",
            "geometry_coefficient_solve": "O(C^3) fraction operations for C = 2^{n-1}-1 unordered nontrivial cuts; used only for small certified configurations",
            "profile_price_evaluation": "O(C) additions after geometry coefficients are fixed; in the plane coefficients can be supported on O(n^2) linearly separable cuts",
            "tripod_normal_form_price": "O(1) rational arithmetic",
        },
        "separator_theorem": "For fixed rational-distance point set S and products of shared labels with multiplicity vectors m1,m2, sign(P(H1)-P(H2)) = sign(sum_e (m1_e-m2_e) W(I_e)) = sign(sum_U a_U (lambda_1(U)-lambda_2(U))).",
    }


# ---------------------------------------------------------------------------
# 5. Baseline formalization table (machine-readable)
# ---------------------------------------------------------------------------


def baseline_definitions() -> Dict[str, object]:
    return {
        "fields": {
            "Euclidean_price": "tensor amplitudes over any field in source Theorem 1.1; placement in finite-dimensional Euclidean R^D; exact checks use rational Q amplitudes",
            "flattening_ranks": "Q/C linear algebra on amplitude tensor; exact Fraction arithmetic here",
            "support_matroid": "GF(2) linear code support; never conflated with Q/C amplitudes",
            "entropy": "von Neumann entropy of normalized squared singular spectrum; local entropy equals log2 flattening rank only when the party-cut spectrum is flat",
            "exact_border_asymptotic_rank": "over algebraic closure / declared field; exact rank minimum rank-1 terms, border rank Zariski closure rank, asymptotic rank lim R(T^{tensor t})^{1/t}; kept distinct",
            "treewidth_branchwidth_cutwidth": "integer graph parameters of the dependency network; contraction/runtime baselines not automatically comparable to static tensor prices",
            "quantum_support_functionals": "Strassen/CVZ spectral points over C; no explicit general computation used here",
            "tripod_price": "conditional spectral-point algebra with pair rate p=2 and triple rate c=8/3 on a unit-arm metric tripod; contact D(1,1,1)=8/3 is a conditional preprint claim",
        },
        "hypotheses": [
            "finite site set S and finite-dimensional local spaces",
            "restriction preorder S <= T iff S=(tensor product local linear maps) T",
            "price H additive under grouped tensor products and monotone under restriction; prices are not direct-sum additive",
            "shared label Delta_I(d) has Euclidean price W(I) log2 d (source Theorem 1.1)",
            "products of shared labels use binary multiplicities in exact code; general integer dimensions scale linearly in log2 d",
            "matroid connectivity l_M(U)=dim proj_U C + dim proj_V C - k equals log2 Q flattening rank of the equal-superposition support tensor when amplitudes are flat",
        ],
        "caps": {
            "exact_cut_matrix_n_max": 6,
            "family_rank_d_max": 8,
            "family_threshold_d_max": 64,
            "family_gram_d_max": 6,
            "normal_form_count_grid_max": 3,
            "power_samples": [[2, 2], [2, 3], [3, 2], [4, 2]],
            "note": "bounded exact checks only support the proofs; no bounded computation proves an asymptotic or all-n statement",
        },
        "source_conditionality": [
            "Euclidean Theorem 1.1/5.3, ordinary-sum bound and tripod contact are cited preprint/source results from Stage-A reconstruction; exact algebra here is conditional on those hypotheses",
            "omega_F is kept symbolic; no numeric claim about omega_F=9/4 is used",
        ],
    }
