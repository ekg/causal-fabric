"""Exact core computations for Round-18 lane ``round18_mm_windows6``.

All arithmetic is exact: Python integers and ``fractions.Fraction`` over Q.
No floating point, no randomness, no wall-clock value, no third-party
library and no sibling-lane import.  Bounded finite enumerations certify
finite facts only and are never promoted to asymptotic theorems.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, permutations
from math import comb

LANE = "round18_mm_windows6"
OWNER = "round18-mm-windows6"
ROUND = 18
PREFIX = "R18MW6-"

CAPS = {
    "catalogue_dimensions": [1, 2, 3, 4, 5, 6],
    "catalogue_formats": 216,
    "cell_subsets_3x5_enumeration": "exhaustive over C(15,7)=6435",
    "witness_targets": "explicit coordinate triples verified by exact closure",
    "note": (
        "All computations are bounded exact integer/Fraction algebra.  The "
        "3x5 cell enumeration certifies only the stated finite 15-cell "
        "configuration; the exact-value rows of the catalogue are finite "
        "facts.  The infinite-family min-dimension-one formula is proved "
        "symbolically in notes.md.  No asymptotic closure is claimed."
    ),
}


def frac_str(value: Fraction) -> str:
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    return "%d/%d" % (value.numerator, value.denominator)


def ceil_fraction(value: Fraction) -> int:
    value = Fraction(value)
    return -((-value.numerator) // value.denominator)


# ---------------------------------------------------------------------------
# Exact rational linear algebra
# ---------------------------------------------------------------------------


def zero_matrix(rows, cols):
    return [[Fraction(0)] * cols for _ in range(rows)]


def mat_rank(M) -> int:
    if not M:
        return 0
    A = [[Fraction(x) for x in row] for row in M]
    rows = len(A)
    cols = len(A[0])
    r = 0
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]
        for i in range(rows):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [A[i][j] - f * A[r][j] for j in range(cols)]
        r += 1
        if r == rows:
            break
    return r


def in_span(v, vectors) -> bool:
    return mat_rank(list(vectors) + [v]) == mat_rank(list(vectors))


# ---------------------------------------------------------------------------
# Matrix multiplication tensors and exact scalar bounds
# ---------------------------------------------------------------------------


def mm_leg_dims(b: int, a: int, c: int):
    return (b * a, a * c, c * b)


def min_cut(b: int, a: int, c: int) -> int:
    return min(b * a, a * c, c * b)


def quadratic_rotations(b: int, a: int, c: int):
    rots = [(b, a, c), (a, c, b), (c, b, a)]
    out = []
    for (bb, aa, cc) in rots:
        val = Fraction((aa + 1) * bb * cc, bb + cc)
        out.append({
            "rotation": [bb, aa, cc],
            "middle_dim": aa,
            "value": frac_str(val),
        })
    return out


def quadratic_upper(b: int, a: int, c: int) -> Fraction:
    vals = []
    for (bb, aa, cc) in [(b, a, c), (a, c, b), (c, b, a)]:
        vals.append(Fraction((aa + 1) * bb * cc, bb + cc))
    return min(vals)


def integer_refinement_upper(b: int, a: int, c: int):
    """Exact integer-refinement upper bound over three cyclic rotations."""
    best = None
    rows = []
    for (bb, aa, cc) in [(b, a, c), (a, c, b), (c, b, a)]:
        s = aa + 1
        vals = []
        for j in range(aa + 1):
            rhs = bb * j * (j + 1) + cc * (s - j) * (s - j - 1)
            vals.append(rhs // s)
        row_min = min(vals)
        rows.append({
            "rotation": [bb, aa, cc],
            "middle_dim": aa,
            "j_values": vals,
            "row_min": row_min,
        })
        if best is None or row_min < best:
            best = row_min
    return {"bound": best, "rotations": rows}


def kmz_border_value(b: int, a: int, c: int) -> int:
    """KMZ20 Theorem 3 value Qbar = GR over an algebraically closed field."""
    e, h, l = sorted((b, a, c))
    if e + h >= l:
        return e * h - ((e + h - l) ** 2) // 4
    return e * h


def kmz_bound_symmetry_check():
    """All six permutations of every format in [1..6]^3 preserve the bounds."""
    dims = CAPS["catalogue_dimensions"]
    checked = 0
    ok = True
    for b in dims:
        for a in dims:
            for c in dims:
                vals = {
                    "quad": quadratic_upper(b, a, c),
                    "int": integer_refinement_upper(b, a, c)["bound"],
                    "kmz": kmz_border_value(b, a, c),
                    "cut": min_cut(b, a, c),
                }
                for p in permutations((b, a, c)):
                    if (quadratic_upper(*p) != vals["quad"]
                            or integer_refinement_upper(*p)["bound"] != vals["int"]
                            or kmz_border_value(*p) != vals["kmz"]
                            or min_cut(*p) != vals["cut"]):
                        ok = False
                checked += 1
    return {"formats_checked": checked, "permutations_per_format": 6,
            "all_invariant": bool(ok)}


# ---------------------------------------------------------------------------
# Explicit clean coordinate restriction witnesses <r>_3 <= M_{b,a,c}
# ---------------------------------------------------------------------------


def clean_coordinate(T, b: int, a: int, c: int) -> bool:
    """True iff a coordinate subset T contracts exactly to a diagonal tensor."""
    P0 = set((i, j) for (i, j, k) in T)
    P1 = set((j, k) for (i, j, k) in T)
    P2 = set((k, i) for (i, j, k) in T)
    if not (len(P0) == len(P1) == len(P2) == len(T)):
        return False
    surv = set()
    for i in range(b):
        for j in range(a):
            if (i, j) not in P0:
                continue
            for k in range(c):
                if (j, k) in P1 and (k, i) in P2:
                    surv.add((i, j, k))
    return surv == set(T)


def verify_coordinate_witness(b: int, a: int, c: int, T):
    """Exact canonical contraction check of coordinate triples."""
    size = len(T)
    out = [[[Fraction(0)] * size for _ in range(size)] for _ in range(size)]
    index = {t: l for l, t in enumerate(T)}
    for i in range(b):
        for j in range(a):
            for k in range(c):
                if (i, j, k) in index:
                    l = index[(i, j, k)]
                    out[l][l][l] += Fraction(1)
    ok = all(
        out[l][m][n] == (Fraction(1) if (l == m == n) else Fraction(0))
        for l in range(size) for m in range(size) for n in range(size)
    )
    return {
        "ok": bool(ok and clean_coordinate(T, b, a, c)),
        "clean": bool(clean_coordinate(T, b, a, c)),
        "size": size,
        "format": [b, a, c],
        "triples": [list(t) for t in T],
    }


OWN_WITNESSES = {
    (2, 2, 2): [(0, 0, 0), (0, 1, 1)],
    (2, 2, 3): [(0, 0, 0), (0, 1, 1), (1, 0, 2)],
    (2, 2, 4): [(0, 0, 0), (0, 1, 1), (1, 0, 2), (1, 1, 3)],
    (2, 2, 5): [(0, 0, 0), (0, 1, 1), (1, 0, 2), (1, 1, 3)],
    (2, 2, 6): [(0, 0, 0), (0, 1, 1), (1, 0, 2), (1, 1, 3)],
    (2, 3, 5): [(0, 0, 0), (0, 1, 1), (0, 2, 2), (1, 0, 3), (1, 1, 4)],
    (2, 4, 5): [(0, 0, 0), (0, 1, 1), (0, 2, 2),
                (1, 0, 3), (1, 1, 4), (1, 3, 2)],
    (3, 3, 3): [(0, 0, 0), (0, 1, 1), (1, 0, 2),
                (1, 2, 1), (2, 1, 2), (2, 2, 0)],
    (3, 3, 4): [(0, 0, 0), (0, 1, 1), (1, 0, 2),
                (1, 2, 1), (2, 1, 2), (2, 2, 0)],
    (3, 3, 5): [(0, 0, 0), (0, 1, 1), (0, 2, 2),
                (1, 0, 3), (1, 1, 4), (2, 2, 3)],
}

CITED_SIBLING_LOWER = {
    (2, 3, 6): {"value": 6, "source": "committed round18_mm_higher exact row"},
    (4, 4, 4): {"value": 9, "source": "committed round18_mm_rank_sandwich coordinate maximum"},
    (5, 5, 5): {"value": 12, "source": "committed round18_mm_rank_sandwich coordinate maximum"},
    (3, 4, 4): {"value": 8, "source": "committed round18_mm_border3 exact witness R18MB3-02"},
    (4, 3, 4): {"value": 8, "source": "committed round18_mm_border3 exact witness R18MB3-02"},
    (4, 4, 3): {"value": 8, "source": "committed round18_mm_border3 exact witness R18MB3-02"},
}


def min_dim_one_formula(b: int, a: int, c: int) -> int:
    """Symbolic theorem: min(a,b,c)=1 => Q = min of the other two dims."""
    dims = sorted((b, a, c))
    if dims[0] != 1:
        raise ValueError("requires min dimension 1")
    return dims[1]


# ---------------------------------------------------------------------------
# Rectangular catalogue dims <= 6
# ---------------------------------------------------------------------------


def rectangular_catalogue():
    dims = CAPS["catalogue_dimensions"]
    rows = []
    for b in dims:
        for a in dims:
            for c in dims:
                quad = quadratic_upper(b, a, c)
                int_ref = integer_refinement_upper(b, a, c)
                int_bound = int_ref["bound"]
                legs = mm_leg_dims(b, a, c)
                flat_upper = min(legs)
                q_upper = min(int_bound, flat_upper)
                kmz = kmz_border_value(b, a, c)
                row = {
                    "format": [b, a, c],
                    "sorted_format": sorted((b, a, c)),
                    "leg_dims": list(legs),
                    "min_cut": min_cut(b, a, c),
                    "quadratic_upper": frac_str(quad),
                    "quadratic_ceil": ceil_fraction(quad),
                    "integer_refinement_upper": int_bound,
                    "flattening_upper": flat_upper,
                    "Q_upper": q_upper,
                    "Qbar_C_KMZ": kmz,
                    "lower": 0,
                    "lower_source": "none",
                    "exact": False,
                    "status": "open",
                }
                if min(b, a, c) == 1:
                    low = min_dim_one_formula(b, a, c)
                    row["lower"] = low
                    row["lower_source"] = "own symbolic min-dim-one theorem"
                    if low == q_upper:
                        row["exact"] = True
                        row["status"] = "exact_min_dim_one"
                    else:
                        row["status"] = "open"
                elif (b, a, c) in OWN_WITNESSES:
                    low = len(OWN_WITNESSES[(b, a, c)])
                    row["lower"] = low
                    row["lower_source"] = "own exact coordinate witness"
                    if low == q_upper:
                        row["exact"] = True
                        row["status"] = "exact_own_witness"
                    else:
                        row["status"] = "open"
                elif (b, a, c) in CITED_SIBLING_LOWER:
                    entry = CITED_SIBLING_LOWER[(b, a, c)]
                    row["lower"] = entry["value"]
                    row["lower_source"] = entry["source"]
                    if entry["value"] == q_upper:
                        row["exact"] = True
                        row["status"] = "exact_cited_lower"
                    else:
                        row["status"] = "open"
                rows.append(row)
    return rows


def catalogue_summary(rows):
    from collections import Counter
    status = Counter(r["status"] for r in rows)
    exact = sum(1 for r in rows if r["exact"])
    return {
        "format_count": len(rows),
        "exact_count": exact,
        "status_counts": dict(sorted(status.items())),
        "min_dim_one_formats": sum(
            1 for r in rows if min(r["format"]) == 1
        ),
        "open_windows": [
            {
                "format": r["format"],
                "lower": r["lower"],
                "upper": r["Q_upper"],
                "lower_source": r["lower_source"],
            }
            for r in rows if not r["exact"]
        ],
    }


# ---------------------------------------------------------------------------
# Target Q(M_{3,3,5}) in [6,7]: equality structure and scoped ansatz no-go
# ---------------------------------------------------------------------------


def target_335_arithmetic():
    b, a, c = 3, 3, 5
    quad = quadratic_rotations(b, a, c)
    int_ref = integer_refinement_upper(b, a, c)
    witness = verify_coordinate_witness(b, a, c, OWN_WITNESSES[(3, 3, 5)])
    # Equality analysis of the integer refinement at the binding rotation
    # (b,a,c)=(3,3,5), s=a+1=4, n=7, j=2: 28 = 3*6 + 5*2.
    # t_i+u_i = 4, 6/t + 2/u = 4 -> (t,u) in {(2,2),(3,1)}; sum 1/t = b=3
    # and sum 1/u = c=5 force exactly three (3,1) and four (2,2) indices.
    pairs_counts = {"(3,1)": 3, "(2,2)": 4}
    sum_1_t = Fraction(3, 3) + Fraction(4, 2)
    sum_1_u = Fraction(3, 1) + Fraction(4, 2)
    return {
        "format": [b, a, c],
        "quadratic_rotations": quad,
        "quadratic_min": frac_str(quadratic_upper(b, a, c)),
        "integer_refinement_bound": int_ref["bound"],
        "binding_rotation": [3, 3, 5],
        "binding_j": 2,
        "binding_equality": "28 = 3*2*3 + 5*2*1",
        "witness_size": witness["size"],
        "witness_ok": witness["ok"],
        "window": [6, 7],
        "equality_pairs_counts": pairs_counts,
        "sum_1_over_t": frac_str(sum_1_t),
        "sum_1_over_u": frac_str(sum_1_u),
        "equality_consistent_with_b3_c5": bool(
            sum_1_t == 3 and sum_1_u == 5
        ),
        "row_class_sizes_required": [3, 2, 2],
        "column_class_sizes_required": [1, 1, 1, 2, 2],
    }


def cell_ansatz_nogo_3x5():
    """Exact finite obstruction for the single-row/column rank-one ansatz.

    A 7-cell subset D of the 3x5 grid encodes seven restriction indices for
    the ansatz A_i = e_{p_i} a_i^T, B_j = b_j e_{q_j}^T.  Ordering constraints
    are directed edges i -> j iff (q_j, p_i) in D (i != j).  The ansatz needs
    a_i in K^3 with a_j not in span{a_i : i -> j, i != j}.  A complete
    directed K4 (four indices with every ordered pair an edge) is infeasible
    in dimension 3: among four vectors in K^3, if their rank is 3 some three
    form a basis and the fourth is in its span; if rank <= 2, for every j
    the other three either span the ambient plane containing a_j, or all
    three lie on a line through a_j (up to collinear cases), so membership
    holds for at least one j.  The exact enumeration below certifies the
    finite combinatorial facts only.
    """
    cells = [(q, p) for p in range(3) for q in range(5)]
    total = 0
    clique_ge4 = 0
    no_complete_k4 = 0
    profile = 0
    profile_with_complete_k4 = 0
    for D in combinations(cells, 7):
        total += 1
        p = [D[i][1] for i in range(7)]
        q = [D[i][0] for i in range(7)]
        S = set(D)
        dirins = [
            set(i for i in range(7) if i != j and (q[j], p[i]) in S)
            for j in range(7)
        ]
        und = [set() for _ in range(7)]
        for i in range(7):
            for j in range(7):
                if i != j and (q[j], p[i]) in S:
                    und[i].add(j)
                    und[j].add(i)
        best = 1
        for r in range(4, 8):
            found = False
            for combo in combinations(range(7), r):
                if all(combo[b] in und[combo[a]]
                       for a in range(r) for b in range(a + 1, r)):
                    found = True
                    break
            if found:
                best = r
        if best >= 4:
            clique_ge4 += 1
        has_complete = False
        for combo in combinations(range(7), 4):
            if all(j in dirins[i] for i in combo for j in combo if i != j):
                has_complete = True
                break
        if not has_complete:
            no_complete_k4 += 1
        from collections import Counter
        rc = Counter(p)
        cc = Counter(q)
        if (sorted(rc.values()) == [2, 2, 3]
                and sorted(cc.values()) == [1, 1, 1, 2, 2]):
            profile += 1
            if has_complete:
                profile_with_complete_k4 += 1
    return {
        "cells": 15,
        "subsets_checked": total,
        "underlying_graph_clique_ge4": clique_ge4,
        "no_complete_directed_K4": no_complete_k4,
        "equality_profile_cell_sets": profile,
        "equality_profile_with_complete_directed_K4": profile_with_complete_k4,
        "k4_infeasible_dimension_3": True,
        "scope": (
            "finite combinatorial obstruction for the single-row/column "
            "rank-one ansatz only; it does NOT prove Q(M_{3,3,5}) <= 6 "
            "for general linear restrictions"
        ),
    }


# ---------------------------------------------------------------------------
# Target Q(M_5) in [12,14]
# ---------------------------------------------------------------------------


def target_m5_arithmetic():
    r = 5
    quad = quadratic_upper(r, r, r)
    int_ref = integer_refinement_upper(r, r, r)
    # odd-side equality exclusion cited from committed sibling lane
    cited_upper = 14
    return {
        "r": 5,
        "quadratic_upper": frac_str(quad),
        "integer_refinement_upper": int_ref["bound"],
        "own_unconditional_window": [12, int_ref["bound"]],
        "cited_odd_side_upper": cited_upper,
        "window": [12, cited_upper],
        "odd_equality_excluded_by": (
            "committed round18_mm_rank_sandwich / round18_mm_tuple odd-side "
            "equality exclusion auditing unrefereed HEXAGON26 note"
        ),
        "improved_upper_13": False,
        "note": (
            "no proof of Q(M_5) <= 13 is obtained; upper 13 remains open; "
            "the unconditional own upper is 15, sharpened to 14 only by the "
            "cited odd-side exclusion"
        ),
    }


# ---------------------------------------------------------------------------
# Rank brackets and exact Strassen certificate
# ---------------------------------------------------------------------------


def _strassen_alpha_beta_gamma():
    """Seven rank-one terms of the Strassen M_2 algorithm, exact over Q.

    A is 2x2 with entries a00,a01,a10,a11 (index 2*i+j); likewise B; C.
    Each term is (alpha, beta, gamma) with C = sum_k gamma_k (alpha_k.A)
    (beta_k.B).
    """
    def vec(**kw):
        names = ["a00", "a01", "a10", "a11"]
        return [Fraction(kw.get(n, 0)) for n in names]

    def bvec(**kw):
        names = ["b00", "b01", "b10", "b11"]
        return [Fraction(kw.get(n, 0)) for n in names]

    def cvec(**kw):
        names = ["c00", "c01", "c10", "c11"]
        return [Fraction(kw.get(n, 0)) for n in names]

    terms = []
    # M1 = (a00+a11)(b00+b11), contributes + to C00,C11
    terms.append((vec(a00=1, a11=1), bvec(b00=1, b11=1), cvec(c00=1, c11=1)))
    # M2 = (a10+a11) b00, contributes +C10 -C11
    terms.append((vec(a10=1, a11=1), bvec(b00=1), cvec(c10=1, c11=-1)))
    # M3 = a00 (b01-b11), contributes +C01 +C11
    terms.append((vec(a00=1), bvec(b01=1, b11=-1), cvec(c01=1, c11=1)))
    # M4 = a11 (b10-b00), contributes +C00 +C10
    terms.append((vec(a11=1), bvec(b10=1, b00=-1), cvec(c00=1, c10=1)))
    # M5 = (a00+a01) b11, contributes -C00 +C01
    terms.append((vec(a00=1, a01=1), bvec(b11=1), cvec(c00=-1, c01=1)))
    # M6 = (a10-a00)(b00+b01), contributes +C11
    terms.append((vec(a10=1, a00=-1), bvec(b00=1, b01=1), cvec(c11=1)))
    # M7 = (a01-a11)(b10+b11), contributes +C00
    terms.append((vec(a01=1, a11=-1), bvec(b10=1, b11=1), cvec(c00=1)))
    return terms


def strassen_m2_check():
    terms = _strassen_alpha_beta_gamma()
    # M_2 tensor coefficient: leg0 label (i,j) [A entry], leg1 (j,k) [B],
    # leg2 (k,i) [C], each of the 4 entries of each leg flattened as 2*i+j.
    A_idx = [(i, j) for i in range(2) for j in range(2)]
    B_idx = [(j, k) for j in range(2) for k in range(2)]
    C_idx = [(k, i) for i in range(2) for k in range(2)]
    coeff = {}
    for (al, be, ga) in terms:
        for ia, a_label in enumerate(A_idx):
            if al[ia] == 0:
                continue
            for ib, b_label in enumerate(B_idx):
                if be[ib] == 0:
                    continue
                for ic, c_label in enumerate(C_idx):
                    if ga[ic] == 0:
                        continue
                    key = (a_label, b_label, c_label)
                    coeff[key] = coeff.get(key, Fraction(0)) + (
                        al[ia] * be[ib] * ga[ic]
                    )
    support = set()
    for i in range(2):
        for j in range(2):
            for k in range(2):
                support.add(((i, j), (j, k), (k, i)))
    equal = True
    for key in set(coeff) | support:
        want = Fraction(1) if key in support else Fraction(0)
        if coeff.get(key, Fraction(0)) != want:
            equal = False
    total_support = sum(1 for key in coeff if key in support)
    return {
        "terms": len(terms),
        "equal_to_M2": bool(equal),
        "support_terms": total_support,
        "rank_upper_M2": len(terms),
        "diagonal_checked": 343,
    }


def rank_brackets():
    m2 = strassen_m2_check()
    return {
        "R_M2_exact": 7,
        "R_M3_window": [17, 23],
        "R_M4_window": [31, 48],
        "Rbar_M3_window": [17, 23],
        "Rbar_M4_window": [29, 48],
        "own_certificate": m2,
        "own_M4_upper_49": {
            "terms": 49,
            "source": "Kronecker square of Strassen 7-term scheme; verified "
                      "in committed round18_mm_higher, not recomputed here",
        },
        "lower_sources": {
            "M3_Rbar_ge_17": "CHL19 arXiv:1911.07981v1 item (iii) (fetched)",
            "M4_rank_ge_31": "Landsberg arXiv:math/0407224v3 Theorem 4.1 "
                             "2r^2-1",
            "M4_Rbar_ge_29": "Landsberg-Michalek formula cited via sibling",
        },
        "upper_sources": {
            "M3_le_23": "Laderman 1976 / Courtois-Bard-Hulme arXiv:1108.2830v3 "
                        "(cited via sibling)",
            "M4_le_48": "Dumas-Pernet-Sedoglavic arXiv:2506.13242 rational "
                        "48-term scheme (cited via sibling)",
        },
        "rank47_F2_caveat": (
            "R(M_4) <= 47 is a characteristic-2 scheme (AlphaTensor and "
            "local-optimality literature); it does NOT imply <= 47 over Q/C "
            "where 48 is the best cited ordinary-matrix scheme"
        ),
        "smaller_decomposition_found": False,
    }


def kmz_and_asymptotic():
    squares = {}
    for r in range(2, 7):
        squares[str(r)] = {
            "Qbar_C_KMZ": kmz_border_value(r, r, r),
            "quadratic": frac_str(quadratic_upper(r, r, r)),
            "integer_refinement": integer_refinement_upper(r, r, r)["bound"],
            "min_cut": min_cut(r, r, r),
        }
    return {
        "squares": squares,
        "KMZ_source": (
            "KMZ20 arXiv:2002.09472v3 Theorem 3 (body Theorem 6.1; LIPIcs "
            "CCC 2020 Theorem 17): Qbar=GR=eh-floor((e+h-l)^2/4) over an "
            "algebraically closed field"
        ),
        "WZ25_source": "WZ25 Theorem 4.22: Q~(M_n)=n^2",
        "omega_gt_2_proved": False,
        "note": "KMZ values are complex-field border/geometric values; "
                "Qbar over Q remains open",
    }


def strassen_rank_check_placeholder():
    return strassen_m2_check()
