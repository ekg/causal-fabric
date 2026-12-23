"""Exact certificates for Round-18 lane `round18_q2_proof`.

Lane goal: independently attack the proposed slice-space compression proof of
``Q(T_pauli) = 2``.  Every computation here is exact (Python integers and
``fractions.Fraction`` internally; results.json stores integers, strings,
booleans, lists and dicts only).  The theorem itself is proved symbolically in
``notes.md``; the finite computations in this module certify the finite
identities, ranks, dimensions and bounds used in that proof.
"""

from __future__ import annotations

import hashlib
from fractions import Fraction
from itertools import product

G = (0, 1, 2, 3)
CANONICAL_MASKS = (1, 3, 5, 7, 9, 11, 13)
PAULI_MASK_ORDER = (1, 2, 4, 8)


# ---------------------------------------------------------------------------
# Basic exact linear algebra (Fraction internally, integers in stored output)
# ---------------------------------------------------------------------------

def identity(n):
    return [[1 if i == j else 0 for j in range(n)] for i in range(n)]


def transpose(A):
    return [[A[j][i] for j in range(len(A))] for i in range(len(A[0]))]


def matmul(A, B):
    n = len(A)
    k = len(B)
    m = len(B[0])
    return [
        [sum(A[i][t] * B[t][j] for t in range(k)) for j in range(m)]
        for i in range(n)
    ]


def kron(A, B):
    na, nb = len(A), len(B)
    return [
        [A[i // nb][j // nb] * B[i % nb][j % nb] for j in range(na * nb)]
        for i in range(na * nb)
    ]


def mat_scale(A, c):
    return [[x * c for x in row] for row in A]


def flatten_matrix(M):
    return [x for row in M for x in row]


def matrix_rank(rows):
    """Exact rank over Q via Fraction Gaussian elimination."""
    if not rows:
        return 0
    m = len(rows)
    n = len(rows[0])
    M = [[Fraction(x) for x in row] for row in rows]
    r = 0
    for c in range(n):
        p = None
        for i in range(r, m):
            if M[i][c] != 0:
                p = i
                break
        if p is None:
            continue
        M[r], M[p] = M[p], M[r]
        piv = M[r][c]
        M[r] = [x / piv for x in M[r]]
        for i in range(r + 1, m):
            if M[i][c] != 0:
                f = M[i][c]
                M[i] = [M[i][j] - f * M[r][j] for j in range(n)]
        r += 1
        if r == m:
            break
    return r


def determinant_fraction(A):
    n = len(A)
    M = [[Fraction(x) for x in row] for row in A]
    d = Fraction(1)
    for c in range(n):
        p = None
        for i in range(c, n):
            if M[i][c] != 0:
                p = i
                break
        if p is None:
            return Fraction(0)
        if p != c:
            M[c], M[p] = M[p], M[c]
            d = -d
        piv = M[c][c]
        d *= piv
        M[c] = [x / piv for x in M[c]]
        for i in range(c + 1, n):
            if M[i][c] != 0:
                f = M[i][c]
                M[i] = [M[i][j] - f * M[c][j] for j in range(n)]
    return d


def determinant_int(A):
    d = determinant_fraction(A)
    if d.denominator != 1:
        raise ValueError("expected integer determinant")
    return d.numerator


def rank_of_matrices(mats):
    return matrix_rank([flatten_matrix(M) for M in mats])


# ---------------------------------------------------------------------------
# Tensor definitions and flattening ranks
# ---------------------------------------------------------------------------

def bits(x):
    """Bits (x_1, x_2) with x = 2*x_1 + x_2."""
    return ((x >> 1) & 1, x & 1)


def omega(a, b):
    """Pauli cocycle phase (-1)^(a_1 b_2)."""
    a1 = (a >> 1) & 1
    b2 = b & 1
    return -1 if (a1 * b2) % 2 else 1


def tensor_pauli_dense():
    """Dense 4x4x4x4 coefficient array in lexicographic (a,b,c,d) order."""
    out = []
    for a, b, c, d in product(range(4), repeat=4):
        coeff = omega(a, b) if (c == (a ^ b) and d == (a ^ b)) else 0
        out.append(coeff)
    return out


def tensor_trivial_dense():
    out = []
    for a, b, c, d in product(range(4), repeat=4):
        coeff = 1 if (c == (a ^ b) and d == (a ^ b)) else 0
        out.append(coeff)
    return out


def unit_tensor_dense(r):
    """Dense 4-party unit tensor <r>_4 = sum_{j=0}^{r-1} e_j^{otimes 4}."""
    out = []
    for a, b, c, d in product(range(r), repeat=4):
        out.append(1 if (a == b == c == d) else 0)
    return out


def tensor_support(dense, dims=(4, 4, 4, 4)):
    terms = []
    for idx, tup in enumerate(product(*[range(d) for d in dims])):
        if dense[idx] != 0:
            terms.append([list(tup), dense[idx]])
    return terms


def flattening_rank_dense(dense, dims, mask):
    row_legs = [i for i in range(4) if (mask >> i) & 1]
    col_legs = [i for i in range(4) if not ((mask >> i) & 1)]
    row_dim = 1
    for i in row_legs:
        row_dim *= dims[i]
    col_dim = 1
    for i in col_legs:
        col_dim *= dims[i]
    mat = [[Fraction(0) for _ in range(col_dim)] for _ in range(row_dim)]
    for idx, tup in enumerate(product(*[range(d) for d in dims])):
        coeff = dense[idx]
        if coeff == 0:
            continue
        ri = 0
        for i in row_legs:
            ri = ri * dims[i] + tup[i]
        ci = 0
        for i in col_legs:
            ci = ci * dims[i] + tup[i]
        mat[ri][ci] += Fraction(coeff)
    return matrix_rank(mat)


def canonical_flattening_ranks(dense, dims):
    return {str(m): flattening_rank_dense(dense, dims, m) for m in CANONICAL_MASKS}


# ---------------------------------------------------------------------------
# Structural report and the rank-3 local-map lemma
# ---------------------------------------------------------------------------

def structural_report():
    pauli = tensor_pauli_dense()
    trivial = tensor_trivial_dense()
    unit3 = unit_tensor_dense(3)
    support_pauli = tensor_support(pauli)
    support_trivial = tensor_support(trivial)

    coeff_counts = {}
    for _, c in support_pauli:
        key = str(c)
        coeff_counts[key] = coeff_counts.get(key, 0) + 1

    negative_positions = [t[0] for t in support_pauli if t[1] == -1]

    pauli_ranks = canonical_flattening_ranks(pauli, (4, 4, 4, 4))
    trivial_ranks = canonical_flattening_ranks(trivial, (4, 4, 4, 4))
    unit3_ranks = canonical_flattening_ranks(unit3, (3, 3, 3, 3))
    unit3_singleton_ranks = [
        flattening_rank_dense(unit3, (3, 3, 3, 3), m) for m in PAULI_MASK_ORDER
    ]
    pauli_singleton_ranks = [
        flattening_rank_dense(pauli, (4, 4, 4, 4), m) for m in PAULI_MASK_ORDER
    ]

    return {
        "field_of_tensor_entries": "Q (entries in {+1,-1,0})",
        "support_size_pauli": len(support_pauli),
        "support_size_trivial": len(support_trivial),
        "same_support_pauli_trivial": [t[0] for t in support_pauli]
        == [t[0] for t in support_trivial],
        "pauli_coefficient_counts": coeff_counts,
        "pauli_negative_support_positions": negative_positions,
        "pauli_support_terms": support_pauli,
        "pauli_canonical_flattening_ranks_masks_1_3_5_7_9_11_13": pauli_ranks,
        "trivial_canonical_flattening_ranks_masks_1_3_5_7_9_11_13": trivial_ranks,
        "pauli_singleton_flattening_ranks_masks_1_2_4_8": pauli_singleton_ranks,
        "unit3_canonical_flattening_ranks_masks_1_3_5_7_9_11_13": unit3_ranks,
        "unit3_singleton_flattening_ranks_masks_1_2_4_8": unit3_singleton_ranks,
        "rank3_map_lemma": {
            "statement": (
                "If (A_0 tensor A_1 tensor A_2 tensor A_3) T_pauli = <3>_4 with "
                "A_i: C^4 -> C^3, then rank(A_i) = 3 for every i."
            ),
            "proof": (
                "The singleton flattening rank of <3>_4 is 3, while that of the "
                "left side is at most rank(A_i) <= 3. Hence rank(A_i) >= 3, so "
                "rank(A_i) = 3."
            ),
            "hypothesis_verified": pauli_singleton_ranks == [4, 4, 4, 4]
            and unit3_singleton_ranks == [3, 3, 3, 3],
        },
    }


# ---------------------------------------------------------------------------
# Wedderburn algebra certificate for the Pauli cocycle
# ---------------------------------------------------------------------------

def pauli_X_mats():
    I = [[1, 0], [0, 1]]
    Z = [[1, 0], [0, -1]]
    X = [[0, 1], [1, 0]]
    ZX = [[0, 1], [-1, 0]]
    return {0: I, 1: Z, 2: X, 3: ZX}


def slice_matrices():
    out = []
    for c in range(4):
        S = [[0] * 4 for _ in range(4)]
        for a in range(4):
            b = a ^ c
            S[a][b] = omega(a, b)
        out.append(S)
    return out


def wedderburn_report():
    X = pauli_X_mats()
    X_list = [X[a] for a in range(4)]
    omega_table = [[omega(a, b) for b in range(4)] for a in range(4)]

    products_ok = True
    for a in range(4):
        for b in range(4):
            lhs = matmul(X[a], X[b])
            rhs = mat_scale(X[a ^ b], omega(a, b))
            if lhs != rhs:
                products_ok = False

    basis_rank = rank_of_matrices(X_list)

    cocycle_triples = 0
    cocycle_violations = 0
    for a, b, c in product(range(4), repeat=3):
        cocycle_triples += 1
        lhs = omega(a, b) * omega(a ^ b, c)
        rhs = omega(b, c) * omega(a, b ^ c)
        if lhs != rhs:
            cocycle_violations += 1

    # Coordinate matrix of phi(e_a)=X_a in the row-major matrix-unit basis:
    # index i = 2*row + col.
    Bmat = [
        [X[a][i // 2][i % 2] for a in range(4)]
        for i in range(4)
    ]
    Bmat_det = determinant_int(Bmat)

    P = [[omega(b, b) if i == b else 0 for b in range(4)] for i in range(4)]
    L_mats = []
    for c in range(4):
        L = [[0] * 4 for _ in range(4)]
        for b in range(4):
            L[c ^ b][b] = omega(c, b)
        L_mats.append(L)

    S_mats = slice_matrices()
    identity_S_eq_LP = all(
        matmul(L_mats[c], P) == S_mats[c] for c in range(4)
    )

    return {
        "omega_table_rows_a_0_to_3_cols_b_0_to_3": omega_table,
        "X_mats_in_order_a_0_1_2_3": X_list,
        "X_mats_description": [
            "I_2", "diag(1,-1)", "[[0,1],[1,0]]", "[[0,1],[-1,0]]"
        ],
        "all_16_basis_products_verified": products_ok,
        "X_linear_independence_rank": basis_rank,
        "algebra_statement": (
            "phi(e_a)=X_a is a unital Q-algebra isomorphism "
            "C^omega[G] -> M_2(Q) with omega(a,b)=(-1)^(a_1 b_2)."
        ),
        "cocycle_triples_checked": cocycle_triples,
        "cocycle_violations": cocycle_violations,
        "coordinate_matrix_B_columns_vec_Xa": Bmat,
        "coordinate_matrix_det": Bmat_det,
        "P_diagonal_entries_b_0_to_3": [P[i][i] for i in range(4)],
        "identity_S_c_equals_L_c_P": identity_S_eq_LP,
    }


# ---------------------------------------------------------------------------
# Slice-space normal form certificate (equivalence to M_2(C) tensor I_2)
# ---------------------------------------------------------------------------

def slice_space_report():
    X = pauli_X_mats()
    I2 = identity(2)
    S_mats = slice_matrices()
    dets = [determinant_int(S) for S in S_mats]
    span_rank = rank_of_matrices(S_mats)

    # Explicit invertible integer matrices with Q0^T S_c Q1s = 2 (X_c tensor I_2).
    Q0 = [
        [1, 0, 0, 1],
        [1, 0, 0, -1],
        [0, 1, 1, 0],
        [0, 1, -1, 0],
    ]
    Q1s = [
        [1, 0, 0, 1],
        [1, 0, 0, -1],
        [0, 1, 1, 0],
        [0, -1, 1, 0],
    ]
    Q0_det = determinant_int(Q0)
    Q1s_det = determinant_int(Q1s)

    kron_X = [kron(X[c], I2) for c in range(4)]
    identities_ok = True
    for c in range(4):
        lhs = matmul(matmul(transpose(Q0), S_mats[c]), Q1s)
        rhs = mat_scale(kron_X[c], 2)
        if lhs != rhs:
            identities_ok = False

    M2I2_basis = []
    for p in range(2):
        for q in range(2):
            E = [[1 if (i, j) == (p, q) else 0 for j in range(2)] for i in range(2)]
            M2I2_basis.append(kron(E, I2))
    M2I2_rank = rank_of_matrices(M2I2_basis)
    combined_rank = rank_of_matrices(kron_X + M2I2_basis)

    return {
        "slices_S_c_c_0_to_3": S_mats,
        "slice_determinants_c_0_to_3": dets,
        "all_slices_invertible": all(abs(d) == 1 for d in dets),
        "slice_span_dimension": span_rank,
        "equivalence_Q0": Q0,
        "equivalence_Q1_scaled": Q1s,
        "Q0_det": Q0_det,
        "Q1_scaled_det": Q1s_det,
        "scaling_factor_in_identity": 2,
        "identity_Q0T_S_c_Q1scaled_equals_2_Xc_tensor_I2": identities_ok,
        "Xc_tensor_I2_mats_c_0_to_3": kron_X,
        "M2_tensor_I2_basis_Epq_tensor_I2": M2I2_basis,
        "M2_tensor_I2_span_dimension": M2I2_rank,
        "combined_span_rank_Xc_tensor_I2_and_M2I2": combined_rank,
        "span_equals_M2_tensor_I2": combined_rank == M2I2_rank == 4,
        "normal_form_lemma": {
            "statement": (
                "For any rank-3 linear maps A_0,A_1: C^4 -> C^3, the compressed "
                "slice space span{A_0 S_c A_1^T : c in G} equals "
                "{U (X tensor I_2) V : X in M_2(C)} for some rank-3 matrices "
                "U in C^{3x4} and V in C^{4x3}."
            ),
            "derivation": (
                "From Q0^T S_c Q1s = 2 (X_c tensor I_2) and invertibility of Q0,Q1s, "
                "S_c = 2 Q0^{-T}(X_c tensor I_2)Q1s^{-1}. Put U=A_0 Q0^{-T} and "
                "V=Q1s^{-1} A_1^T. Then A_0 S_c A_1^T = U (2 X_c tensor I_2) V; "
                "since 2X_c ranges over M_2(C), the claim follows. Conversely every "
                "rank-3 U,V arises from A_0=U Q0^T and A_1=(Q1s V)^T, so the "
                "normal form captures all rank-3 compressions."
            ),
            "finite_identity_certificate": identities_ok
            and Q0_det != 0
            and Q1s_det != 0
            and span_rank == 4
            and combined_rank == 4,
        },
    }


# ---------------------------------------------------------------------------
# Case A certificates
# ---------------------------------------------------------------------------

def case_A_report():
    # Enumerate label patterns for the four product vectors w_c.  Label 0
    # denotes w_c = 0; labels 1,2,3 denote nonzero w_c proportional to delta_p.
    valid_patterns = []
    zero_count_patterns = 0
    no_zero_patterns = 0
    all_have_unique = True
    for z in product(range(4), repeat=4):
        labels = set(z)
        if not ({1, 2, 3} <= labels):
            continue
        counts = {p: z.count(p) for p in (1, 2, 3)}
        unique = any(v == 1 for v in counts.values())
        if not unique:
            all_have_unique = False
        if 0 in z:
            zero_count_patterns += 1
        else:
            no_zero_patterns += 1
        valid_patterns.append([list(z), counts, unique])

    S_mats = slice_matrices()
    A0 = [row[:] for row in identity(4)[:3]]
    A1 = [row[:] for row in identity(4)[:3]]
    example_compression_ranks = []
    for S in S_mats:
        X = matmul(matmul(A0, S), transpose(A1))
        example_compression_ranks.append(matrix_rank(X))

    return {
        "label_pattern_cap": 256,
        "valid_label_patterns_with_all_three_labels": len(valid_patterns),
        "patterns_with_at_least_one_zero_w": zero_count_patterns,
        "patterns_with_all_four_nonzero_w": no_zero_patterns,
        "every_valid_pattern_has_a_singleton_label": all_have_unique,
        "example_rank3_compression_ranks_c_0_to_3": example_compression_ranks,
        "example_min_compression_rank": min(example_compression_ranks),
        "sylvester_rank_bound": {
            "statement": (
                "For rank-3 A_0,A_1 in C^{3x4} and invertible S in M_4(C), "
                "rank(A_0 S A_1^T) >= rank(A_0) + rank(A_1^T) - 4 = 2."
            ),
            "proof": (
                "rank(A_0 S)=rank(A_0)=3; then Sylvester gives "
                "rank((A_0 S) A_1^T) >= 3 + 3 - 4 = 2."
            ),
            "example_ranks_all_at_least_2": min(example_compression_ranks) >= 2,
        },
        "case_A_statement": (
            "If dim span{w_c : c in G} = 3, then span{w_c}=D_3. Each nonzero "
            "product vector w_c is a nonzero scalar multiple of some delta_p; "
            "surjectivity onto {delta_1,delta_2,delta_3} with four indices gives "
            "a label p* attained exactly once, say at c*. Coefficient matching "
            "in sum_c x_c tensor w_c = sum_p delta_p tensor delta_p gives "
            "x_{c*} proportional to delta_{p*}, of matrix rank 1, contradicting "
            "rank(x_{c*}) = rank(A_0 S_{c*} A_1^T) >= 2."
        ),
    }


# ---------------------------------------------------------------------------
# Case B certificates and the core rank/orthogonality obstruction
# ---------------------------------------------------------------------------

def _dot_f2(a, b):
    return (a[0] * b[0] + a[1] * b[1]) % 2


def case_B_report():
    vecs = [(1, 0), (0, 1), (1, 1)]
    total = 0
    offdiag_zero = 0
    all_cross_zero = 0
    unusual = 0
    for b1, b2, b3, d1, d2, d3 in product(vecs, repeat=6):
        total += 1
        bs = [b1, b2, b3]
        ds = [d1, d2, d3]
        if all(_dot_f2(bs[p], ds[q]) == 0 for p in range(3) for q in range(3) if p != q):
            offdiag_zero += 1
            if all(_dot_f2(bs[p], ds[q]) == 0 for p in range(3) for q in range(3)):
                all_cross_zero += 1
            else:
                unusual += 1

    # Counterexample to the literal "rank-one elements cannot span" claim in
    # the 3-dim space {M in M_2 : M_00 = 0}.
    E01 = [[0, 1], [0, 0]]
    E10 = [[0, 0], [1, 0]]
    E11 = [[0, 0], [0, 1]]
    counter_mats = [E01, E10, E11]
    counter_ranks = [matrix_rank(M) for M in counter_mats]
    counter_entry00 = [M[0][0] for M in counter_mats]
    counter_span = rank_of_matrices(counter_mats)

    E00 = [[1, 0], [0, 0]]
    trace_E01 = E01[0][0] + E01[1][1]
    trace_E00 = E00[0][0] + E00[1][1]

    return {
        "orthogonality_lemma": {
            "statement": (
                "Let b_1,b_2,b_3,d_1,d_2,d_3 in C^2 be nonzero with "
                "b_p . d_q = 0 for all p != q. Then all b_p lie on one line L "
                "and all d_q lie on the orthogonal line L^perp; in particular "
                "b_p . d_q = 0 for all p,q."
            ),
            "F2_sanity_check": {
                "cap": 729,
                "assignments_enumerated": total,
                "assignments_with_offdiag_orthogonality": offdiag_zero,
                "assignments_with_all_cross_orthogonality": all_cross_zero,
                "exceptions": unusual,
                "scope_note": (
                    "Finite F_2 specialization of the field-independent "
                    "2x2 line-orthogonality core; not a proof by enumeration "
                    "over C (the symbolic proof is in notes.md)."
                ),
            },
        },
        "core_obstruction_lemma": {
            "statement": (
                "There are no U in C^{3x4} and V in C^{4x3} of rank 3 such "
                "that U (X tensor I_2) V is diagonal for every X in M_2(C)."
            ),
            "proof_outline": (
                "Write rows u_p of U and columns v_q of V, reshape to 2x2 "
                "matrices U_p, W_q. Off-diagonal vanishing for all X gives "
                "U_p W_q^T = 0 for p != q. Rank 3 of U,V forces all U_p,W_q "
                "to be nonzero rank-one matrices, hence U_p = a_p b_p^T and "
                "W_q = c_q d_q^T with b_p . d_q = 0 for p != q. The 2x2 "
                "orthogonality lemma puts all b_p in a line L, so the three "
                "matrices U_p lie in the 2-dimensional space {a b^T : a in C^2}, "
                "contradicting linear independence of U_1,U_2,U_3 (row rank 3)."
            ),
        },
        "literal_rank_one_spanning_counterexample": {
            "space_dim": counter_span,
            "matrices": counter_mats,
            "matrix_ranks": counter_ranks,
            "top_left_entry_values": counter_entry00,
            "all_rank_one": counter_ranks == [1, 1, 1],
            "all_annihilate_top_left_coefficient": counter_entry00 == [0, 0, 0],
            "span_dimension": counter_span,
            "span_equals_top_left_zero_subspace": counter_span == 3,
        },
        "nilpotent_rank_one_normalization_caveat": {
            "E00_trace": trace_E00,
            "E01_trace": trace_E01,
            "both_rank_one": matrix_rank(E00) == 1 and matrix_rank(E01) == 1,
            "conjugation_preserves_trace": True,
            "note": (
                "E_01 (entry (0,1), i.e. E_12 in 1-indexing) is nilpotent "
                "rank one (trace 0) and cannot be conjugated to E_00 (E_11 in "
                "1-indexing, trace 1); normalization of a rank-one kernel "
                "element to E_11 tensor I_2 therefore requires left-right "
                "equivalence (which preserves the slice subspace), not "
                "conjugation."
            ),
        },
        "case_B_statement": (
            "If dim span{w_c : c in G} = 4, then the w_c are linearly "
            "independent; expanding delta_p in this basis and matching the "
            "coefficients of w_c in sum_c x_c tensor w_c = sum_p delta_p "
            "tensor delta_p shows x_c in D_3 for every c. By the slice-space "
            "normal form, {x_c} = {U (X tensor I_2) V : X in M_2} with U,V "
            "rank 3, and the core obstruction lemma contradicts diagonality "
            "for all X."
        ),
    }


# ---------------------------------------------------------------------------
# Certified lower bound <2>_4 <= T_pauli (coordinate box)
# ---------------------------------------------------------------------------

def box_lower_bound_report():
    A = [0, 1]
    B = [0, 2]
    C = [0, 3]
    D = [0, 3]
    inside = []
    for a in A:
        for b in B:
            for c in C:
                for d in D:
                    if c == (a ^ b) and d == (a ^ b):
                        inside.append([a, b, c, d, omega(a, b)])
    inside.sort()

    projections = []
    for party, chosen in enumerate((A, B, C, D)):
        used = sorted({term[party] for term in inside})
        projections.append(used)
    matching = all(len(p) == 2 for p in projections) and all(
        [term[party] for term in inside].count(label) == 1
        for party in range(4)
        for label in projections[party]
    )

    # Map selected labels to 0,1 in increasing order and build restricted tensor.
    maps = []
    for chosen in (A, B, C, D):
        maps.append({label: idx for idx, label in enumerate(sorted(chosen))})

    restricted = [0] * 16
    all_coeff_one = True
    for a, b, c, d, coeff in inside:
        if coeff != 1:
            all_coeff_one = False
        idx = (
            ((maps[0][a] * 2 + maps[1][b]) * 2 + maps[2][c]) * 2 + maps[3][d]
        )
        restricted[idx] += coeff

    unit2 = unit_tensor_dense(2)

    return {
        "box": {"A": A, "B": B, "C": C, "D": D},
        "inside_support_terms_a_b_c_d_coeff": inside,
        "party_projections": projections,
        "can_be_rescaled_to_unit_2": all_coeff_one,
        "matching": matching,
        "restricted_dense_in_2x2x2x2_labelling": restricted,
        "restricted_equals_unit_tensor_2": restricted == unit2,
        "certificate_statement": (
            "The coordinate box A={0,1}, B={0,2}, C=D={0,3} contains exactly "
            "the two matching support terms (0,0,0,0) and (1,2,3,3), both "
            "with Pauli coefficient +1; hence it restricts T_pauli to <2>_4."
        ),
    }


# ---------------------------------------------------------------------------
# Comparison with committed results
# ---------------------------------------------------------------------------

def comparison_report():
    prior_interval = "[2,3]"
    new_value = 2
    # Exact integer certificate for 9/2^(4/3) > 3:
    # (9/2^(4/3))^3 = 729/16 and 3^3 = 27 = 432/16; 729 > 432.
    nine_cubed = 9 ** 3
    three_cubed_times_16 = 27 * 16
    return {
        "committed_Q_T_trivial": "2 exact (committed R17K4-08 / R17PAULI-16, cited as data only)",
        "committed_Q_T_pauli_before_this_lane": prior_interval,
        "committed_Q_T_pauli_source": (
            "R17K4-08 / R17PAULI-16: Q(T_pauli) in [2,3], product-pairing "
            "d_B=3 gap recorded"
        ),
        "new_Q_T_pauli": new_value,
        "strict_improvement_over_committed_interval": True,
        "compatible_with_committed_interval": 2 >= 2 and 2 <= 3,
        "committed_Qtilde_T_pauli_lower": (
            ">= 2^{2 H_2(1/3)} = 9/2^{4/3} > 3 (committed R17PAULI-05/06, "
            "cited as data only)"
        ),
        "exact_cube_certificate_qtilde_above_3": {
            "nine_cubed": nine_cubed,
            "three_cubed_times_16": three_cubed_times_16,
            "strict_inequality": nine_cubed > three_cubed_times_16,
            "meaning": "(9/2^(4/3))^3 = 729/16 > 27 = 3^3",
        },
        "strict_single_copy_asymptotic_gap": True,
        "gap_comment": (
            "Since Q(T_pauli)=2 and committed Q~(T_pauli) >= 9/2^(4/3) > 3, "
            "the single-copy/asymptotic gap 2 = Q(T_pauli) < Q~(T_pauli) "
            "is strict; exact Q~ remains open."
        ),
        "relation_to_committed_R17K4_theorems": (
            "Committed round17_k4_subrank Theorem 4 gives the trace-slice "
            "characterization for K^{(N)} and Theorem 5 is the product-pairing "
            "single-copy theorem whose d_B=3 gap left T_pauli in [2,3]. This "
            "lane does not use Theorem 5: it proves the twisted slice-space "
            "normal form directly (Q0^T S_c Q1s = 2(X_c tensor I_2)) and "
            "closes the single-copy value at 2 by the core obstruction lemma."
        ),
    }


# ---------------------------------------------------------------------------
# Audit of the proposed Case-B proof sketch
# ---------------------------------------------------------------------------

def proposed_case_B_audit_report():
    return {
        "proposed_sketch_restated": (
            "If the four product vectors on the remaining two legs span "
            "dimension 4, the compressed Pauli slice space must itself be the "
            "3-dimensional diagonal space, its compression kernel contains a "
            "nonzero singular matrix, normalize to E_11 tensor I_2, resulting "
            "compressed space has a 2-dimensional block proportional to the "
            "remaining bottom-right coefficient, every rank-one element must "
            "annihilate that coefficient, so rank-one elements cannot span "
            "the space."
        ),
        "valid_parts": [
            "In the dim-4 case, independence of w_c and matching coefficients "
            "forces x_c in D_3 for all c and span{x_c}=D_3.",
            "The compression map on the 4-dimensional slice space L has 1-dimensional "
            "kernel, and any nonzero element of that kernel is singular: if an "
            "element were invertible, its compression would have rank >= 2, not 0.",
            "A nonzero singular element of L corresponds, under the slice-space "
            "normal form, to X tensor I_2 with rank-one X in M_2.",
        ],
        "gaps_and_caveats": [
            "The phrase 'normalize to E_11 tensor I_2' is only valid via a "
            "left-right equivalence preserving the subspace M_2 tensor I_2 "
            "(using transformations (A tensor B)^T (X tensor I_2) (C tensor "
            "(B^T)^{-1}) = (A^T X C) tensor I_2); conjugation alone cannot map "
            "the nilpotent rank-one matrix E_12 to E_11 because trace is a "
            "conjugation invariant.",
            "The final inference 'resulting compressed space has a 2-dimensional "
            "block ... every rank-one element must annihilate that coefficient, "
            "so rank-one elements cannot span the space' is not rigorously "
            "specified (which 2-dimensional block and which coefficient). As a "
            "standalone statement about the 3-dimensional subspace "
            "{M in M_2 : M_00 = 0}, it is false: E_12, E_21, E_22 are rank-one "
            "matrices annihilating the top-left coefficient and they span the "
            "whole 3-dimensional subspace.",
        ],
        "repair_used_in_this_lane": (
            "The core obstruction lemma (no rank-3 U,V with U(X tensor I_2)V "
            "diagonal for all X) closes Case B directly from the slice-space "
            "normal form; the normalization/kernel-block sketch is therefore "
            "unnecessary and is not relied upon as written."
        ),
        "verdict_on_sketch": (
            "The proposed sketch is directionally sound but incomplete as "
            "written; its final rank-one spanning step is refuted by an "
            "explicit counterexample and its normalization step requires "
            "left-right equivalence. The theorem Q(T_pauli)=2 is nevertheless "
            "proved by the repaired/independent argument of this lane."
        ),
    }


# ---------------------------------------------------------------------------
# Sources and startup web-search record
# ---------------------------------------------------------------------------

def startup_report():
    return {
        "note": (
            "web_search and fetch_content were executed before any lane file "
            "was created or edited."
        ),
        "web_search_enabled_observed": True,
        "searches": [
            {
                "query": (
                    "Christandl Vrana Zuiddam Universal points in the "
                    "asymptotic spectrum of tensors arXiv 1709.07851 "
                    "subrank definition restriction"
                ),
                "response_id": "my0rz6ah88av3y",
            },
            {
                "query": (
                    "tensor subrank slice space compression diagonal "
                    "restriction <r>_4 unit tensor M_2(C) Pauli twisted "
                    "group algebra"
                ),
                "response_id": "my0rz9f7y7lrfj",
            },
            {
                "query": (
                    "subrank of multiplication tensor M_2(C) Q(M_2)=3 "
                    "single copy exact"
                ),
                "response_id": "my0rz8nknx7su6",
            },
            {
                "query": (
                    "Christandl Gesmundo Zuiddam \"subrank of matrix "
                    "multiplication\" exact Q(M_2)=3 Theorem"
                ),
                "response_id": "my0rzk4k93ggg6",
            },
            {
                "query": (
                    "\"subrank\" \"matrix multiplication\" \"Theorem\" "
                    "Q(<2,2,2>)=3 Christandl Gesmundo Zuiddam 2020"
                ),
                "response_id": "my0rztjgh5k1ur",
            },
        ],
        "fetches": [
            {
                "url": "https://arxiv.org/abs/1709.07851",
                "mode": "readable",
                "response_id": "my0rzcf39j4r3w",
                "status": "ok",
            },
            {
                "url": "https://arxiv.org/pdf/1709.07851",
                "mode": "readable",
                "response_id": "my0rzo1cgu5ld1",
                "status": "ok",
                "pdf_text_sha256": (
                    "88bba3bce34f8d4ed85264fa6cc0693cdc2f1f57195762c237331ee2a1642ac6"
                ),
            },
            {
                "url": "https://toc.cs.uchicago.edu/articles/v017a002/v017a002.pdf",
                "mode": "readable",
                "response_id": None,
                "status": "failed_dns",
                "note": "not used; recorded as an honest fetch failure",
            },
            {
                "url": "https://arxiv.org/abs/2212.01668",
                "mode": "readable",
                "response_id": "my0rzmgcotm7fc",
                "status": "ok",
            },
        ],
    }


def sources_report():
    quote = (
        "subrank Q(f) = max{s in N | <s> <= f}, asymptotic subrank "
        "Q~(f) = lim_{n->infty} Q(f^{tensor n})^{1/n}"
    )
    quote_hash = hashlib.sha256(quote.encode("utf-8")).hexdigest()
    return {
        "primary": [
            {
                "key": "CVZ1709",
                "authors": "Matthias Christandl, Peter Vrana, Jeroen Zuiddam",
                "title": "Universal points in the asymptotic spectrum of tensors",
                "arxiv": "arXiv:1709.07851v3",
                "version_date": "26 May 2018",
                "journal": (
                    "Journal of the American Mathematical Society 36(1) "
                    "(2023) 31-79"
                ),
                "doi": "10.1090/jams/996",
                "url": "https://arxiv.org/abs/1709.07851",
                "pdf_url": "https://arxiv.org/pdf/1709.07851",
                "used": (
                    "Section 1.1 definitions of restriction f >= g, tensor "
                    "product, unit tensor <n>, subrank Q(f)=max{s: <s> <= f}, "
                    "and asymptotic subrank Q~(f)=lim_n Q(f^{tensor n})^{1/n}."
                ),
                "response_ids": ["my0rzcf39j4r3w", "my0rzo1cgu5ld1"],
                "pdf_text_sha256": (
                    "88bba3bce34f8d4ed85264fa6cc0693cdc2f1f57195762c237331ee2a1642ac6"
                ),
                "normalized_quote": quote,
                "normalized_quote_sha256": quote_hash,
            },
            {
                "key": "CGS2212",
                "authors": "Matthias Christandl, Fulvio Gesmundo, Jeroen Zuiddam",
                "title": "A Gap in the Subrank of Tensors",
                "arxiv": "arXiv:2212.01668v2",
                "version_date": "24 Nov 2023",
                "journal": (
                    "SIAM J. Applied Alg. Geom. 7(4) (2023) 742-767"
                ),
                "doi": "10.1137/22M1543276",
                "url": "https://arxiv.org/abs/2212.01668",
                "used": "abstract context only; not used for the proof",
                "response_ids": ["my0rzmgcotm7fc"],
            },
        ],
        "failed_fetches": [
            {
                "url": "https://toc.cs.uchicago.edu/articles/v017a002/v017a002.pdf",
                "status": "failed_dns",
                "used": False,
            }
        ],
        "committed_siblings_read_as_data_only": [
            "experiments/round17_k4_subrank/notes.md",
            "experiments/round17_k4_subrank/claims.tsv",
            "experiments/round17_pauli/notes.md",
            "experiments/round17_pauli/claims.tsv",
        ],
        "committed_sibling_claims_cited_as_data": [
            "R17K4-08: Q(T_trivial)=2; Q(T_pauli) in [2,3] with product-pairing d_B=3 gap",
            "R17PAULI-16: committed single-copy interval citation",
            "R17PAULI-05/R17PAULI-06: Q~(T_pauli) >= 2^{2H_2(1/3)} = 9/2^{4/3}",
        ],
        "novelty_note": (
            "The definitions of restriction/subrank are from CVZ; the "
            "slice-space compression argument, its finite certificates and the "
            "corrected Case-B obstruction are proved independently in this "
            "lane. No priority claim is made."
        ),
    }
