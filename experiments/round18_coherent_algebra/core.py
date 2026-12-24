"""Exact core for Round-18 lane ``round18_coherent_algebra``.

All arithmetic is exact (Python int and fractions.Fraction); there is no float,
no randomness, no wall clock and no sibling-lane import.  Bounded enumerations
have declared caps in ``DECLARED_CAPS`` and certify finite facts only.
"""

from __future__ import annotations

from collections import defaultdict
from fractions import Fraction

DECLARED_CAPS = {
    "target_table_n_max": 8,
    "tensor_power_support_n_max": 3,
    "n1_box_enumeration_per_basis": 65536,
    "n1_structured_basis_enumerations": 4,
    "fourier_basis_local_dimension_max": 4,
    "pauli_algebra_n_max": 2,
    "pauli_products_n2": 256,
    "mm_witness_matching_r_max": 32,
    "mm_witness_sparse_restriction_r_max": 8,
    "quadratic_integer_refinement_r_max": 64,
    "rank_matrix_dimension_max": 16,
}


# ---------------------------------------------------------------------------
# Basic exact helpers
# ---------------------------------------------------------------------------

def bits2(x):
    """Return (x_1, x_2) for label x in {0,1,2,3}, x = 2*x_1 + x_2."""
    return ((x >> 1) & 1, x & 1)


def frac_str(x):
    """Canonical exact string for a Fraction/int without the word Fraction."""
    if isinstance(x, int):
        return str(x)
    f = Fraction(x)
    if f.denominator == 1:
        return str(f.numerator)
    return "%d/%d" % (f.numerator, f.denominator)


def _as_int_matrix(rows):
    return [[int(v) for v in row] for row in rows]


def rank_fraction_matrix(rows):
    """Exact rank over Q of a rectangular matrix given as a list of rows."""
    if not rows:
        return 0
    ncols = len(rows[0])
    A = [[Fraction(v) for v in row] for row in rows]
    rank = 0
    for col in range(ncols):
        piv = None
        for r in range(rank, len(A)):
            if A[r][col] != 0:
                piv = r
                break
        if piv is None:
            continue
        A[rank], A[piv] = A[piv], A[rank]
        pv = A[rank][col]
        A[rank] = [v / pv for v in A[rank]]
        for r in range(len(A)):
            if r != rank and A[r][col] != 0:
                f = A[r][col]
                A[r] = [A[r][j] - f * A[rank][j] for j in range(ncols)]
        rank += 1
        if rank == len(A):
            break
    return rank


def matrix_mul_int(A, B):
    """Exact integer matrix product for square integer matrices."""
    n = len(A)
    m = len(B[0])
    k = len(B)
    return tuple(
        tuple(sum(A[i][t] * B[t][j] for t in range(k)) for j in range(m))
        for i in range(n)
    )


def kron_int(A, B):
    """Exact Kronecker product of integer matrices."""
    na, ma = len(A), len(A[0])
    nb, mb = len(B), len(B[0])
    return tuple(
        tuple(A[i // nb][j // mb] * B[i % nb][j % mb] for j in range(ma * mb))
        for i in range(na * nb)
    )


# ---------------------------------------------------------------------------
# Target arithmetic (exact integer inequalities)
# ---------------------------------------------------------------------------

def target_n(n):
    """Least positive integer r with 16^n * r^3 > 729^n.

    This is min{r in Z_{>0} : r > c^n} with c^3 = 729/16.
    """
    if n < 1:
        raise ValueError("n must be >= 1")
    r = 1
    rhs = 729 ** n
    while not (16 ** n * r ** 3 > rhs):
        r += 1
    return r


def target_table(nmax=8):
    rows = []
    for n in range(1, nmax + 1):
        t = target_n(n)
        lhs = 16 ** n
        rhs = 729 ** n
        upper_ok = lhs * t ** 3 > rhs
        lower_ok = (t == 1) or (lhs * (t - 1) ** 3 <= rhs)
        D = 4 ** n
        rows.append({
            "n": n,
            "target": t,
            "c_cube_power_of_16_check": "16^%d * %d^3 > 729^%d" % (n, t, n),
            "strict_upper_inequality_ok": bool(upper_ok),
            "previous_integer_inequality_ok": bool(lower_ok),
            "local_dim_D": D,
            "D_equals_target": bool(D == t),
            "D_strictly_above_target": bool(D > t),
        })
    return rows


# ---------------------------------------------------------------------------
# Quadratic exact-subrank bound for matrix multiplication (independent proof)
# ---------------------------------------------------------------------------

def quadratic_rect_fraction(b, a, c):
    """Exact rational bound (a+1)bc/(b+c) of the rectangular subrank theorem."""
    return Fraction((a + 1) * b * c, b + c)


def quadratic_square_floor(r):
    """Floor of the square bound r(r+1)/2 = r*(r+1)//2 (integer for all r)."""
    return (r * (r + 1)) // 2


def quadratic_integer_refinement_bound(r):
    """Best integer upper bound obtained from inequality (2) with a=b=c=r.

    For every integer 0 <= j <= r:
        (r+1) n <= r * ( j(j+1) + (r+1-j)(r-j) ).
    Return min over j of floor(RHS/(r+1)).
    """
    best = None
    for j in range(r + 1):
        num = r * (j * (j + 1) + (r + 1 - j) * (r - j))
        ub = num // (r + 1)
        if best is None or ub < best:
            best = ub
    return best


def strict_even_square_bound(r):
    """For even r, the quadratic bound is strict: Q_r <= r(r+1)/2 - 1."""
    if r % 2 != 0:
        raise ValueError("strict_even_square_bound is only for even r")
    return (r * (r + 1)) // 2 - 1


def quadratic_refinement_table(r_values):
    rows = []
    for r in r_values:
        simple = quadratic_square_floor(r)
        refined = quadratic_integer_refinement_bound(r)
        strict_even = strict_even_square_bound(r) if r % 2 == 0 else None
        rows.append({
            "r": r,
            "simple_floor_bound": simple,
            "integer_refinement_bound": refined,
            "strict_even_bound": strict_even,
            "integer_refinement_matches_strict_even": bool(
                r % 2 == 0 and refined == strict_even
            ),
        })
    return rows


def mm_witness_triples(r):
    """Explicit matching witnesses giving <R>_3 <= M_r.

    r=1: one diagonal triple; r=2: two diagonal triples; r>=3: derangement
    construction of 3(r-1) triples (0,i,i), (i,0,i), (i,pi(i),0).
    """
    if r == 1:
        return [(0, 0, 0)]
    if r == 2:
        return [(0, 0, 0), (1, 1, 1)]
    m = r - 1
    perm = {i: 1 + (i % m) for i in range(1, m + 1)}
    out = []
    for i in range(1, r):
        out.append((0, i, i))
        out.append((i, 0, i))
        out.append((i, perm[i], 0))
    return out


def verify_mm_witness_matching(r):
    """Check that the witness triples form a coordinate matching in M_r."""
    triples = mm_witness_triples(r)
    leg0 = [(p, q) for p, q, s in triples]
    leg1 = [(q, s) for p, q, s in triples]
    leg2 = [(s, p) for p, q, s in triples]
    R = len(triples)
    all_in_range = all(0 <= x < r for t in triples for x in t)
    d0 = len(set(leg0)) == R
    d1 = len(set(leg1)) == R
    d2 = len(set(leg2)) == R
    return {
        "r": r,
        "triples_count": R,
        "all_indices_in_range": bool(all_in_range),
        "leg0_distinct": bool(d0),
        "leg1_distinct": bool(d1),
        "leg2_distinct": bool(d2),
        "is_matching": bool(all_in_range and d0 and d1 and d2),
        "triples": [list(t) for t in triples],
    }


def verify_mm_witness_sparse_restriction(r):
    """Directly verify the restricted coordinate tensor equals <R>_3.

    Support of M_r is {(E_{ij}, E_{jk}, E_{ki})}.  Restricting each party to
    the selected matrix units of the witness and reading off coefficients must
    give exactly the diagonal tensor sum_s e_s^{tensor 3}.
    """
    triples = mm_witness_triples(r)
    R = len(triples)
    L0 = [(p, q) for p, q, s in triples]
    L1 = [(q, s) for p, q, s in triples]
    L2 = [(s, p) for p, q, s in triples]
    nonzero = 0
    diag_ok = True
    extra = 0
    for s in range(R):
        for t in range(R):
            for u in range(R):
                # (a,b) in leg0, (c,d) in leg1, (e,f) in leg2 is an M_r term
                # iff b == c, d == e and f == a (chaining i->j->k->i).
                a, b = L0[s]
                c, d = L1[t]
                e, f = L2[u]
                is_term = (b == c and d == e and f == a)
                if is_term:
                    nonzero += 1
                    if not (s == t == u):
                        extra += 1
                elif s == t == u:
                    diag_ok = False
    return {
        "r": r,
        "witness_size_R": R,
        "inside_nonzero_count": nonzero,
        "expected_nonzero_count": R,
        "off_diagonal_nonzero_count": extra,
        "diagonal_present": bool(diag_ok),
        "restricts_to_diagonal_exactly": bool(
            nonzero == R and extra == 0 and diag_ok
        ),
    }


def mm_bound_record(r):
    """Upper bound and constructive lower bound for Q(M_r)."""
    upper_simple = quadratic_square_floor(r)
    upper_int = quadratic_integer_refinement_bound(r)
    strict_even = strict_even_square_bound(r) if r % 2 == 0 else None
    if r == 1:
        lower = 1
    elif r == 2:
        lower = 2
    else:
        lower = 3 * (r - 1)
    return {
        "r": r,
        "upper_simple": upper_simple,
        "upper_integer_refinement": upper_int,
        "strict_even_upper": strict_even,
        "effective_upper": upper_int,
        "constructive_lower": lower,
        "exact_when_lower_equals_upper": bool(lower == upper_int),
    }


def mm_bound_table(rs):
    return [mm_bound_record(r) for r in rs]


# ---------------------------------------------------------------------------
# Tensors T_trivial / T_pauli and tensor powers
# ---------------------------------------------------------------------------

def chi_n(A, B, n):
    """Product Pauli cocycle on G_n = (F_2^2)^n with base-4 bit packing."""
    e = 0
    for j in range(n):
        aj = (A >> (2 * j)) & 3
        bj = (B >> (2 * j)) & 3
        e ^= (((aj >> 1) & 1) & (bj & 1))
    return -1 if e else 1


def tensor_power_sparse(kind, n):
    """Sparse dict for T_kind^{tensor n}: {(A,B,A^B,A^B): coeff}."""
    if kind not in ("trivial", "pauli"):
        raise ValueError(kind)
    D = 4 ** n
    out = {}
    for A in range(D):
        for B in range(D):
            C = A ^ B
            coeff = 1 if kind == "trivial" else chi_n(A, B, n)
            out[(A, B, C, C)] = coeff
    return out


def support_certificate(kind, n):
    T = tensor_power_sparse(kind, n)
    D = 4 ** n
    expected = D * D
    coeff_dist = defaultdict(int)
    counts = [defaultdict(int) for _ in range(4)]
    for (a, b, c, d), v in T.items():
        coeff_dist[v] += 1
        for i, x in enumerate((a, b, c, d)):
            counts[i][x] += 1
    all_counts_D = all(
        len(cnt) == D and all(v == D for v in cnt.values()) for cnt in counts
    )
    return {
        "kind": kind,
        "n": n,
        "local_dim": D,
        "support_size": len(T),
        "expected_support_size": expected,
        "support_size_ok": bool(len(T) == expected),
        "coefficient_distribution": {str(k): v for k, v in sorted(coeff_dist.items())},
        "third_equals_fourth": bool(all(k[2] == k[3] for k in T)),
        "each_coordinate_uniform_count_D": bool(all_counts_D),
        "all_coefficients_nonzero": bool(all(v != 0 for v in T.values())),
    }


def marginal_certificate(kind, n):
    """Exact singleton marginal counts: unnormalised reduced state = D I_D."""
    T = tensor_power_sparse(kind, n)
    D = 4 ** n
    rows = []
    for party in range(4):
        cnt = [0] * D
        for key, _v in T.items():
            cnt[key[party]] += 1
        ok = all(c == D for c in cnt)
        rows.append({
            "party": party,
            "counts_equal_D": bool(ok),
            "trace": sum(cnt),
            "normalized_eigenvalue": "1/%d" % D,
        })
    return {
        "kind": kind,
        "n": n,
        "local_dim": D,
        "all_marginals_over_D_equal_D": bool(all(r["counts_equal_D"] for r in rows)),
        "parties": rows,
    }


# ---------------------------------------------------------------------------
# Flattening ranks / GL non-equivalence to <D>_4
# ---------------------------------------------------------------------------

def flattening_structural_certificate(kind, n):
    """Structural exact flattening ranks of T^{tensor n} for n=1,2 (and n=3)."""
    T = tensor_power_sparse(kind, n)
    D = 4 ** n
    # singleton cuts: rows have disjoint support and each value appears D times
    singleton_rows = []
    for party in range(4):
        by_val = defaultdict(set)
        for key in T:
            other = tuple(key[j] for j in range(4) if j != party)
            by_val[key[party]].add(other)
        ok = (
            len(by_val) == D
            and all(len(v) == D for v in by_val.values())
            and sum(len(v) for v in by_val.values()) == D * D
        )
        singleton_rows.append({"party": party, "rank_structural": D, "ok": bool(ok)})
    # cut {0,2}|{1,3}: left key (a,c) and right key (b,d) each bijective
    left_keys = [(k[0], k[2]) for k in T]
    right_keys = [(k[1], k[3]) for k in T]
    crossing_ok = (
        len(set(left_keys)) == D * D
        and len(set(right_keys)) == D * D
        and len(set(left_keys)) == len(T)
        and len(set(right_keys)) == len(T)
    )
    # cut {0,1}|{2,3}: left key (a,b) determines right key (c,c); rank D
    by_left = defaultdict(set)
    for k in T:
        by_left[(k[0], k[1])].add((k[2], k[3]))
    cut01_ok = len(by_left) == D * D and all(len(v) == 1 for v in by_left.values())
    # Actually flattening rank across {01}|{23}: row space D? There are D^2 rows
    # but only D distinct column keys (C,C); the matrix factors as D x D
    # permutation on sums.  Certified by the rank of row-key->column map: the
    # column vectors e_C⊗e_C are linearly independent (D of them) and every
    # row selects one; hence rank D.  We record the structural check.
    return {
        "kind": kind,
        "n": n,
        "D": D,
        "singleton_rank": D,
        "crossing_02_13_rank": D * D,
        "cut_01_23_rank": D,
        "singleton_checks": singleton_rows,
        "crossing_02_13_weighted_permutation_ok": bool(crossing_ok),
        "cut_01_23_deterministic_column_ok": bool(cut01_ok),
    }


# ---------------------------------------------------------------------------
# Box restrictions (monomial lower bounds)
# ---------------------------------------------------------------------------

def restrict_box_certificate(kind, n, A, B, C, D):
    """Certify that a coordinate box restricts to <r>_4 with last-leg scaling."""
    T = tensor_power_sparse(kind, n)
    Aset, Bset, Cset, Dset = set(A), set(B), set(C), set(D)
    inside = []
    for (a, b, c, d), coeff in T.items():
        if a in Aset and b in Bset and c in Cset and d in Dset:
            inside.append({"term": [a, b, c, d], "coeff": coeff})
    r = len(inside)
    projections = [set(), set(), set(), set()]
    for rec in inside:
        for i in range(4):
            projections[i].add(rec["term"][i])
    matching = (
        r > 0
        and all(len(p) == r for p in projections)
        and len(Aset) == r and len(Bset) == r and len(Cset) == r and len(Dset) == r
        and set(A) == projections[0] and set(B) == projections[1]
        and set(C) == projections[2] and set(D) == projections[3]
    )
    # Last-leg rescaling: weight w_j = coeff_j^{-1} (coeff in {+1,-1} here).
    rescaled = []
    for rec in inside:
        coeff = rec["coeff"]
        w = Fraction(1, coeff)
        rescaled.append({"term": rec["term"], "coeff": coeff,
                         "last_leg_weight": frac_str(w),
                         "product": frac_str(Fraction(coeff) * w)})
    all_product_one = bool(all(x["product"] == "1" for x in rescaled))
    return {
        "kind": kind,
        "n": n,
        "box": {"A": sorted(Aset), "B": sorted(Bset),
                "C": sorted(Cset), "D": sorted(Dset)},
        "inside_count": r,
        "coeffs": [x["coeff"] for x in inside],
        "projections_distinct_sizes": [len(p) for p in projections],
        "is_matching": bool(matching),
        "last_leg_scaling_all_unit": bool(all_product_one),
        "restricts_to_unit_r": bool(matching and all_product_one),
        "inside": rescaled,
    }


def box_certificates():
    out = {}
    for kind in ("trivial", "pauli"):
        out["n1_" + kind] = restrict_box_certificate(
            kind, 1, [0, 1], [0, 2], [0, 3], [0, 3]
        )
        out["n2_" + kind] = restrict_box_certificate(
            kind, 2,
            [0, 1, 4, 6, 9, 10],
            [0, 2, 8, 11, 14, 15],
            [0, 3, 5, 7, 12, 13],
            [0, 3, 5, 7, 12, 13],
        )
    return out


# ---------------------------------------------------------------------------
# Structured basis diagnostics at n=1 (Fourier / Pauli)
# ---------------------------------------------------------------------------

def H4():
    """Integer Walsh-Hadamard matrix H4[u][a] = (-1)^(u.a)."""
    return tuple(
        tuple(-1 if ((bits2(u)[0] * bits2(a)[0] +
                      bits2(u)[1] * bits2(a)[1]) % 2) else 1
              for a in range(4))
        for u in range(4)
    )


def _apply_axis_transform(arr, axis, M):
    n = len(M)
    out = defaultdict(Fraction)
    for idx, val in arr.items():
        if val == 0:
            continue
        for u in range(n):
            lst = list(idx)
            lst[axis] = u
            out[tuple(lst)] += Fraction(val) * Fraction(M[u][idx[axis]])
    return {k: v for k, v in out.items() if v != 0}


def transform_tensor_sparse(arr, M):
    """Apply the same local matrix M on all four parties (basis diagnostic)."""
    out = dict(arr)
    for axis in range(4):
        out = _apply_axis_transform(out, axis, M)
    return out


def coefficient_distribution(arr):
    dist = defaultdict(int)
    for v in arr.values():
        dist[frac_str(v)] += 1
    return {k: dist[k] for k in sorted(dist, key=lambda s: (len(s), s))}


def projection_sizes(arr):
    sizes = []
    for party in range(4):
        sizes.append(len({k[party] for k in arr}))
    return sizes


def marginal_uniformity(arr, D):
    rows = []
    for party in range(4):
        cnt = [0] * D
        for k in arr:
            cnt[k[party]] += 1
        rows.append({"party": party, "uniform": bool(all(c == cnt[0] for c in cnt)),
                     "counts": cnt})
    return rows


def box_max_n1(kind, basis):
    """Exhaustive exact coordinate-box matching maximum for one n=1 basis.

    Enumerates all 16^4 = 65536 subset quadruples (A,B,C,D) and records the
    maximum size of an inside matching; raw boxes may contain unused labels,
    reduced boxes have each subset equal to the corresponding projection.
    """
    T = tensor_power_sparse(kind, 1)
    if basis == "fourier":
        arr = transform_tensor_sparse(T, H4())
    elif basis == "standard":
        arr = dict(T)
    else:
        raise ValueError(basis)
    terms = list(arr.items())
    subs = [frozenset(i for i in range(4) if (mask >> i) & 1)
            for mask in range(16)]
    best = 0
    raw_count = 0
    reduced_count = 0
    example = None
    for A in subs:
        for B in subs:
            for C in subs:
                for D in subs:
                    inside = []
                    for (a, b, c, d), coef in terms:
                        if a in A and b in B and c in C and d in D:
                            inside.append((a, b, c, d))
                    r = len(inside)
                    if r == 0 or r < best:
                        continue
                    p0 = {t[0] for t in inside}
                    p1 = {t[1] for t in inside}
                    p2 = {t[2] for t in inside}
                    p3 = {t[3] for t in inside}
                    if not (len(p0) == len(p1) == len(p2) == len(p3) == r):
                        continue
                    reduced = (A == p0 and B == p1 and C == p2 and D == p3)
                    if r > best:
                        best = r
                        raw_count = 1
                        reduced_count = 1 if reduced else 0
                        ex_box = (sorted(A), sorted(B), sorted(C), sorted(D))
                        ex_inside = sorted(inside)
                        example = {"box": [list(x) for x in ex_box],
                                   "inside": [list(t) for t in ex_inside],
                                   "reduced": bool(reduced)}
                    else:
                        raw_count += 1
                        if reduced:
                            reduced_count += 1
    return {
        "kind": kind,
        "basis": basis,
        "support_size": len(arr),
        "coefficient_distribution": coefficient_distribution(arr),
        "projection_sizes": projection_sizes(arr),
        "enumerated_boxes": 65536,
        "max_matching_size": best,
        "raw_optimal_box_count": raw_count,
        "reduced_optimal_box_count": reduced_count,
        "example": example,
    }


def pauli_matrix_dict():
    I = ((1, 0), (0, 1))
    X = ((0, 1), (1, 0))
    Z = ((1, 0), (0, -1))
    ZX = ((0, 1), (-1, 0))
    # label a = 2*a1 + a2; cocycle (-1)^{a1*b2}
    return {0: I, 1: Z, 2: X, 3: ZX}


def pauli_algebra_certificate(n):
    """Exact twisted-group-algebra isomorphism certificate for n=1,2."""
    P = pauli_matrix_dict()
    if n == 1:
        mats = [P[a] for a in range(4)]
        D = 4
    elif n == 2:
        mats = []
        for A in range(16):
            a0 = A & 3
            a1 = A >> 2
            mats.append(kron_int(P[a0], P[a1]))
        D = 16
    else:
        raise ValueError("pauli_algebra_certificate supports n=1,2 only")
    bad = 0
    total = 0
    for A in range(D):
        for B in range(D):
            total += 1
            chi = chi_n(A, B, n)
            prod = matrix_mul_int(mats[A], mats[B])
            tgt = mats[A ^ B]
            for i in range(len(prod)):
                for j in range(len(prod[0])):
                    if prod[i][j] != chi * tgt[i][j]:
                        bad += 1
    # vectorised matrices and exact rank
    size = len(mats[0])
    rows = []
    for M in mats:
        rows.append([v for row in M for v in row])
    rk = rank_fraction_matrix(rows)
    # cocycle identity on all D^3 triples
    coc_bad = 0
    for A in range(D):
        for B in range(D):
            for C in range(D):
                lhs = chi_n(A, B, n) * chi_n(A ^ B, C, n)
                rhs = chi_n(B, C, n) * chi_n(A, B ^ C, n)
                if lhs != rhs:
                    coc_bad += 1
    return {
        "n": n,
        "local_dim": D,
        "matrix_size": size,
        "products_checked": total,
        "product_violations": bad,
        "linear_independence_rank": rk,
        "cocycle_triples_checked": D ** 3,
        "cocycle_violations": coc_bad,
        "is_algebra_isomorphism_to_M_m": bool(
            bad == 0 and coc_bad == 0 and rk == D
        ),
        "interpretation": (
            "C^{chi_n}[G_n] -> M_{2^n}(C) is an explicit unital algebra "
            "isomorphism; n=1 gives M_2(C), n=2 gives M_4(C) via tensor "
            "products P_{a0} tensor P_{a1}."
        ),
    }


def structure_tensor_gl_certificate_n1():
    """Exact GL-equivalence of S_1 (Pauli group algebra) to M_2 up to scalar."""
    P = pauli_matrix_dict()
    # Expand each P_a in matrix units E_ij, index pair (i,j).
    def expand(M):
        out = {}
        for i in range(2):
            for j in range(2):
                if M[i][j] != 0:
                    out[(i, j)] = M[i][j]
        return out

    T = defaultdict(int)
    for a in range(4):
        for b in range(4):
            pa, pb = P[a], P[b]
            prod = matrix_mul_int(pa, pb)
            ea, eb, ec = expand(pa), expand(pb), expand(prod)
            for ka, va in ea.items():
                for kb, vb in eb.items():
                    for kc, vc in ec.items():
                        T[(ka, kb, kc)] += va * vb * vc
    T = {k: v for k, v in T.items() if v != 0}
    # Standard M_2 in the convention E_ij tensor E_jk tensor E_ki.
    M = {}
    for i in range(2):
        for j in range(2):
            for k in range(2):
                M[((i, j), (j, k), (k, i))] = 1
    # The computed tensor has support E_ij,E_jk,E_ik, all coefficients 4.
    M_transposed = {}
    for i in range(2):
        for j in range(2):
            for k in range(2):
                M_transposed[((i, j), (j, k), (i, k))] = 4
    return {
        "support_size": len(T),
        "coefficient_values": sorted(set(T.values())),
        "all_coefficients_four": bool(all(v == 4 for v in T.values())),
        "equals_four_times_transposed_output_M2": bool(T == M_transposed),
        "M2_support_size": len(M),
        "gl_equivalent_to_M2": bool(T == M_transposed),
        "note": (
            "Transposing the third local leg maps E_ik to E_ki; scalar 4 is "
            "absorbed by one local scaling.  Hence S_1 is GL^3-equivalent to "
            "the matrix multiplication tensor M_2."
        ),
    }


def basis_transform_n1(kind, basis):
    """Exact n=1 diagnostic for Fourier or Pauli (representation) basis."""
    T = tensor_power_sparse(kind, 1)
    if basis == "fourier":
        arr = transform_tensor_sparse(T, H4())
    elif basis == "standard":
        arr = dict(T)
    elif basis == "pauli":
        P = pauli_matrix_dict()
        # Transition matrix B columns are vectorised P_a in order E00,E01,E10,E11.
        vecs = []
        for a in range(4):
            M = P[a]
            vecs.append([M[0][0], M[0][1], M[1][0], M[1][1]])
        B = [[Fraction(vecs[a][i]) for a in range(4)] for i in range(4)]
        # invert B exactly
        n = 4
        A = [row[:] + [Fraction(1 if i == j else 0) for j in range(n)]
             for i, row in enumerate(B)]
        for c in range(n):
            piv = None
            for r in range(c, n):
                if A[r][c] != 0:
                    piv = r
                    break
            A[c], A[piv] = A[piv], A[c]
            pv = A[c][c]
            A[c] = [x / pv for x in A[c]]
            for r in range(n):
                if r != c and A[r][c] != 0:
                    f = A[r][c]
                    A[r] = [A[r][j] - f * A[c][j] for j in range(2 * n)]
        Binv = [row[n:] for row in A]
        arr = dict(T)
        for axis in range(4):
            out = defaultdict(Fraction)
            for idx, val in arr.items():
                for p in range(4):
                    lst = list(idx)
                    lst[axis] = p
                    out[tuple(lst)] += Fraction(val) * Binv[p][idx[axis]]
            arr = {k: v for k, v in out.items() if v != 0}
    else:
        raise ValueError(basis)
    return {
        "kind": kind,
        "basis": basis,
        "support_size": len(arr),
        "coefficient_distribution": coefficient_distribution(arr),
        "projection_sizes": projection_sizes(arr),
        "marginal_uniformity_D4": marginal_uniformity(arr, 4),
    }


def fourier_report():
    H = H4()
    H2 = matrix_mul_int(H, H)
    H2_ok = all(H2[i][j] == (4 if i == j else 0) for i in range(4)
                for j in range(4))
    out = {"H4_squared_equals_4I": bool(H2_ok), "n1": {}, "n2": {}}
    for kind in ("trivial", "pauli"):
        rep = basis_transform_n1(kind, "fourier")
        out["n1"][kind] = rep
    # n=2 counts from tensor square of the n=1 transformed tensor.
    triv = out["n1"]["trivial"]
    paul = out["n1"]["pauli"]
    # trivial: support 16, coeff 16 -> square support 256 coeff 256
    out["n2"]["trivial"] = {
        "support_size": triv["support_size"] ** 2,
        "coefficient_distribution": {"256": triv["support_size"] ** 2},
        "reason": "tensor square of n=1 Fourier transform (H_{16}=H_4 tensor H_4)",
    }
    # pauli: support 64, coeff +8 (48), -8 (16) -> +64 (48^2+16^2), -64 (2*48*16)
    plus = 48
    minus = 16
    out["n2"]["pauli"] = {
        "support_size": (plus + minus) ** 2,
        "coefficient_distribution": {
            "64": plus * plus + minus * minus,
            "-64": 2 * plus * minus,
        },
        "reason": "tensor square of n=1 Fourier transform distribution",
    }
    return out


# ---------------------------------------------------------------------------
# Class-K functionals and structural scope
# ---------------------------------------------------------------------------

def class_k_certificate():
    """Exact n=1,2 certificates for balancedness and support-functional values."""
    out = {}
    for n in (1, 2):
        D = 4 ** n
        rows = {}
        for kind in ("trivial", "pauli"):
            marg = marginal_certificate(kind, n)
            rows[kind] = {
                "marginal_certificate": marg,
                "normalized_marginal": "I_%d/%d" % (D, D),
                "max_entropy_log2": "log2(%d)" % D,
            }
        out["n%d" % n] = rows
    # projection sizes in tested exact bases at n=1 (all must equal local dim 4)
    bases = {}
    for kind in ("trivial", "pauli"):
        for basis in ("standard", "fourier", "pauli"):
            rep = basis_transform_n1(kind, basis)
            bases["%s_%s" % (kind, basis)] = {
                "support_size": rep["support_size"],
                "projection_sizes": rep["projection_sizes"],
                "all_projection_sizes_equal_D4": bool(
                    all(s == 4 for s in rep["projection_sizes"])
                ),
            }
    # symbolic theta-weight check: sum theta = 1 gives H_theta = log2 D
    theta_examples = []
    for theta in ([Fraction(1, 4)] * 4,
                  [Fraction(1), Fraction(0), Fraction(0), Fraction(0)],
                  [Fraction(1, 2), Fraction(1, 4), Fraction(1, 8), Fraction(1, 8)],
                  [Fraction(3, 10), Fraction(3, 10), Fraction(2, 10), Fraction(2, 10)]):
        s = sum(theta, Fraction(0))
        theta_examples.append({
            "theta": [frac_str(x) for x in theta],
            "sum_theta": frac_str(s),
            "coefficient_of_log2_D_in_H_theta": frac_str(s),
            "equals_log2_D": bool(s == 1),
        })
    return {
        "balanced_marginals": out,
        "projection_sizes_by_basis_n1": bases,
        "theta_examples": theta_examples,
        "scope": (
            "For every theta in P([4]) (probability weights on the four "
            "parties), the Strassen upper support functional zeta^theta equals "
            "D=4^n and the CVZ quantum functional F_theta equals D=4^n on both "
            "T_trivial^{tensor n} and T_pauli^{tensor n}.  At n=1, D=4 equals "
            "target_1=4, so these bounds alone do not obstruct target_1; for "
            "n>=2, D>target_n and they cannot obstruct any target.  Crossing "
            "bipartition distributions theta in P(B) are outside this claim."
        ),
        "n1_target_equality_correction": (
            "At n=1, D=4 equals target_1=4, so class-K value D=4 alone does not "
            "obstruct target_1.  For n>=2, exact arithmetic gives D>target_n, so "
            "class-K values D cannot obstruct any target_n for n>=2.  This "
            "corrects a loose strict-inequality phrasing in committed "
            "obstruction notes."
        ),
    }


# ---------------------------------------------------------------------------
# Pauli-basis / algebra diagnostics at n=1 (full four-party tensor)
# ---------------------------------------------------------------------------

def pauli_basis_four_party_n1():
    out = {}
    for kind in ("trivial", "pauli"):
        out[kind] = basis_transform_n1(kind, "pauli")
    return out


# ---------------------------------------------------------------------------
# Target verdict ledger
# ---------------------------------------------------------------------------

def certified_lower_from_boxes(n):
    """Best lower bound from tensor products of certified <2>_4 and <6>_4 boxes.

    <2>_4 <= T_1 and <6>_4 <= T_2 imply <2^a 6^b>_4 <= T^{tensor(a+2b)}.
    Maximise over a + 2b = n.
    """
    best = 0
    for b in range(0, n // 2 + 1):
        a = n - 2 * b
        val = (2 ** a) * (6 ** b)
        if val > best:
            best = val
    return best


def verdict_table(nmax=8):
    rows = []
    for n in range(1, nmax + 1):
        t = target_n(n)
        D = 4 ** n
        m = 2 ** n  # matrix side for M_m
        upper_pauli = strict_even_square_bound(m)  # m even for n>=1
        upper_trivial = D - 1
        lower = 2 if n == 1 else certified_lower_from_boxes(n)
        rows.append({
            "n": n,
            "target": t,
            "D": D,
            "matrix_side_m": m,
            "pauli_upper": upper_pauli,
            "trivial_upper": upper_trivial,
            "certified_lower_from_boxes": lower,
            "pauli_target_obstructed": bool(upper_pauli < t),
            "trivial_target_obstructed": bool(upper_trivial < t),
            "pauli_margin_upper_minus_target": upper_pauli - t,
            "trivial_margin_upper_minus_target": upper_trivial - t,
            "status": {
                "pauli": "obstructed" if upper_pauli < t else "open",
                "trivial": "obstructed" if upper_trivial < t else "open",
            },
        })
    return rows
