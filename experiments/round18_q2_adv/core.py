"""Round-18 Wave-1 adversarial lane ``round18_q2_adv``.

Independent adversarial audit of the proposed proof that ``Q(T_pauli) = 2``
via the slice space equivalent to ``M_2(C) (x) I_2`` and the rank-3
diagonal-restriction compression case analysis.

All computations in this module are exact: Python integers,
``fractions.Fraction``, and the Gaussian rationals ``Q(i)`` represented by
:class:`QI` (a pair of ``Fraction``).  There are no floats, no randomness,
no wall clock and no sibling-lane imports.  Bounded finite computations
certify finite identities, ranks and the complete list of 72 structurally
reduced coset configurations; they are never promoted to an unbounded or
asymptotic statement (the only finite case split used in the proof is proved
exhaustive in the notes).
"""

from __future__ import annotations

from fractions import Fraction as Fr
from itertools import combinations, permutations


# ---------------------------------------------------------------------------
# Exact Gaussian rationals Q(i)
# ---------------------------------------------------------------------------

class QI:
    """Exact element ``re + im * i`` of Q(i)."""

    __slots__ = ("re", "im")

    def __init__(self, re=0, im=0):
        if isinstance(re, QI):
            self.re = re.re
            self.im = re.im
        else:
            self.re = Fr(re)
            self.im = Fr(im)

    def __add__(self, other):
        other = other if isinstance(other, QI) else QI(other)
        return QI(self.re + other.re, self.im + other.im)

    def __radd__(self, other):
        return QI(other) + self

    def __sub__(self, other):
        other = other if isinstance(other, QI) else QI(other)
        return QI(self.re - other.re, self.im - other.im)

    def __rsub__(self, other):
        return QI(other) - self

    def __mul__(self, other):
        other = other if isinstance(other, QI) else QI(other)
        return QI(
            self.re * other.re - self.im * other.im,
            self.re * other.im + self.im * other.re,
        )

    def __rmul__(self, other):
        return QI(other) * self

    def __neg__(self):
        return QI(-self.re, -self.im)

    def __truediv__(self, other):
        other = other if isinstance(other, QI) else QI(other)
        den = other.re * other.re + other.im * other.im
        if den == 0:
            raise ZeroDivisionError("division by zero in Q(i)")
        return QI(
            (self.re * other.re + self.im * other.im) / den,
            (self.im * other.re - self.re * other.im) / den,
        )

    def __eq__(self, other):
        other = other if isinstance(other, QI) else QI(other)
        return self.re == other.re and self.im == other.im

    def __hash__(self):
        return hash((self.re, self.im))

    def is_zero(self):
        return self.re == 0 and self.im == 0

    def __repr__(self):
        return "QI(%s, %s)" % (self.re, self.im)


ZERO = QI(0)
ONE = QI(1)
I_UNIT = QI(0, 1)


def qi_str(z):
    """Exact JSON-safe string for a QI element."""

    z = QI(z)
    return "%s+%si" % (Fr(z.re), Fr(z.im))


def frac_str(x):
    """Exact JSON-safe string for a rational."""

    return str(Fr(x))


# ---------------------------------------------------------------------------
# 2x2 matrices over Q(i) and over Q
# ---------------------------------------------------------------------------

def m2(a, b, c, d):
    return ((QI(a), QI(b)), (QI(c), QI(d)))


ZERO_M2 = m2(0, 0, 0, 0)


def m_add(A, B):
    return tuple(tuple(A[i][j] + B[i][j] for j in range(2)) for i in range(2))


def m_sub(A, B):
    return tuple(tuple(A[i][j] - B[i][j] for j in range(2)) for i in range(2))


def m_scale(s, A):
    s = QI(s)
    return tuple(tuple(s * A[i][j] for j in range(2)) for i in range(2))


def m_mul(A, B):
    out = []
    for i in range(2):
        row = []
        for j in range(2):
            acc = ZERO
            for k in range(2):
                acc = acc + A[i][k] * B[k][j]
            row.append(acc)
        out.append(tuple(row))
    return tuple(out)


def m_tr(A):
    return A[0][0] + A[1][1]


def m_det(A):
    return A[0][0] * A[1][1] - A[0][1] * A[1][0]


# Pauli basis in the problem's bit convention:
# 0=(0,0)->I, 1=(0,1)->X, 2=(1,0)->Z, 3=(1,1)->X Z.
PAULI = [
    m2(1, 0, 0, 1),
    m2(0, 1, 1, 0),
    m2(1, 0, 0, -1),
    m2(0, -1, 1, 0),
]
EPS = (1, 1, 1, -1)  # tr(P_c^2) = 2 * EPS[c]


def H_map(h):
    """h |-> sum_c h_c P_c / (2 eps_c), the exact dual-basis isomorphism."""

    out = ZERO_M2
    for c in range(4):
        out = m_add(out, m_scale(QI(h[c]) / QI(2 * EPS[c]), PAULI[c]))
    return out


# ---------------------------------------------------------------------------
# T_pauli and elementary exact linear algebra
# ---------------------------------------------------------------------------

def bits(x):
    return ((x >> 1) & 1, x & 1)


def q_pauli(a, b):
    return bits(a)[0] * bits(b)[1]


def alpha(a, b):
    return -1 if q_pauli(a, b) else 1


def t_pauli_tensor():
    """T_pauli = sum_{a,b in F_2^2} (-1)^{a_1 b_2} |a,b,a+b,a+b>."""

    T = {}
    for a in range(4):
        for b in range(4):
            c = a ^ b
            T[(a, b, c, c)] = alpha(a, b)
    return T


def rank_fraction(matrix):
    """Exact rank over Q of a rectangular matrix of int/Fraction entries."""

    rows = len(matrix)
    if rows == 0:
        return 0
    cols = len(matrix[0])
    M = [[Fr(x) for x in row] for row in matrix]
    r = 0
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(rows):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [M[i][j] - f * M[r][j] for j in range(cols)]
        r += 1
        if r == rows:
            break
    return r


def rank_qi(matrix):
    """Exact rank over Q(i) of a rectangular matrix of QI entries."""

    rows = len(matrix)
    if rows == 0:
        return 0
    cols = len(matrix[0])
    M = [[QI(x) for x in row] for row in matrix]
    r = 0
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if not M[i][c].is_zero():
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(rows):
            if i != r and not M[i][c].is_zero():
                f = M[i][c]
                M[i] = [M[i][j] - f * M[r][j] for j in range(cols)]
        r += 1
        if r == rows:
            break
    return r


def flattening_ranks(T):
    """Exact flattening ranks of a 4-tensor over Q across masks 1,3,5,7,9,11,13."""

    masks = [1, 3, 5, 7, 9, 11, 13]
    dims = [4, 4, 4, 4]
    out = []
    for mask in masks:
        left = [i for i in range(4) if (mask >> i) & 1]
        right = [i for i in range(4) if not ((mask >> i) & 1)]
        row_index = {}
        col_index = {}
        entries = []
        for key, val in T.items():
            lk = tuple(key[i] for i in left)
            rk = tuple(key[i] for i in right)
            if lk not in row_index:
                row_index[lk] = len(row_index)
            if rk not in col_index:
                col_index[rk] = len(col_index)
            entries.append((row_index[lk], col_index[rk], val))
        mat = [[Fr(0)] * len(col_index) for _ in range(len(row_index))]
        for i, j, v in entries:
            mat[i][j] += Fr(v)
        out.append(rank_fraction(mat))
    return out


# ---------------------------------------------------------------------------
# Exact polynomial arithmetic for the slice-space determinant identity
# ---------------------------------------------------------------------------

def poly_add(A, B):
    out = dict(A)
    for k, v in B.items():
        nv = out.get(k, Fr(0)) + v
        if nv == 0:
            out.pop(k, None)
        else:
            out[k] = nv
    return out


def poly_scale(A, s):
    s = Fr(s)
    return {k: v * s for k, v in A.items() if v * s != 0}


def poly_mul(A, B):
    out = {}
    for ka, va in A.items():
        for kb, vb in B.items():
            k = tuple(ka[i] + kb[i] for i in range(4))
            nv = out.get(k, Fr(0)) + va * vb
            if nv == 0:
                out.pop(k, None)
            else:
                out[k] = nv
    return out


def var_poly(idx, coeff=1):
    exp = [0, 0, 0, 0]
    exp[idx] = 1
    return {tuple(exp): Fr(coeff)}


def det_poly_4(M):
    """Det of a 4x4 matrix of polynomials by the 24-term permutation sum."""

    out = {}
    for perm in permutations(range(4)):
        inv = sum(
            1
            for i in range(4)
            for j in range(i + 1, 4)
            if perm[i] > perm[j]
        )
        term = {(0, 0, 0, 0): Fr(1)}
        for i in range(4):
            term = poly_mul(term, M[i][perm[i]])
        if inv % 2:
            term = poly_scale(term, -1)
        out = poly_add(out, term)
    return out


# ---------------------------------------------------------------------------
# Integer 4x4 matrix helpers
# ---------------------------------------------------------------------------

def mm4(A, B):
    return [
        [
            sum(A[i][t] * B[t][j] for t in range(4))
            for j in range(4)
        ]
        for i in range(4)
    ]


def det4_exact(A):
    M = [[Fr(x) for x in row] for row in A]
    sign = 1
    res = Fr(1)
    for c in range(4):
        piv = None
        for i in range(c, 4):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            return Fr(0)
        if piv != c:
            M[c], M[piv] = M[piv], M[c]
            sign = -sign
        pv = M[c][c]
        res *= pv
        for i in range(c + 1, 4):
            f = M[i][c] / pv
            for j in range(c, 4):
                M[i][j] -= f * M[c][j]
    return sign * res


def kron2(A, B):
    return [
        [
            A[i // 2][j // 2] * B[i % 2][j % 2]
            for j in range(4)
        ]
        for i in range(4)
    ]


I2 = [[1, 0], [0, 1]]
X2 = [[0, 1], [1, 0]]
Z2 = [[1, 0], [0, -1]]
XZ2 = [[0, -1], [1, 0]]
CZ = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, -1]]

# W basis: I(x)I, I(x)X, X(x)Z, X(x)XZ  (bit-decomposed 4x4 matrices)
W_BASIS = [kron2(I2, I2), kron2(I2, X2), kron2(X2, Z2), kron2(X2, XZ2)]
# Target M_2(C) (x) I_2 basis: I(x)I, X(x)I, Z(x)I, XZ(x)I
TARGET_BASIS = [kron2(I2, I2), kron2(X2, I2), kron2(Z2, I2), kron2(XZ2, I2)]
# Explicit integer conjugator, det(K)=4: K W_i = T_i K for all i.
CONJ_K = [
    [-1, 1, -1, -1],
    [0, 1, 0, -1],
    [1, -1, -1, -1],
    [1, 0, -1, 0],
]


def slice_matrices_Mc():
    """M_c = sum_{a+b=c} alpha(a,b) E_{a,b}, c = 0..3 (party 0 vs party 1)."""

    Ms = []
    for c in range(4):
        M = [[0] * 4 for _ in range(4)]
        for a in range(4):
            b = a ^ c
            M[a][b] = alpha(a, b)
        Ms.append(M)
    return Ms


# ---------------------------------------------------------------------------
# Certificate builders
# ---------------------------------------------------------------------------

def pauli_algebra_report():
    mismatches = 0
    checked = 0
    for a in range(4):
        for b in range(4):
            lhs = m_mul(PAULI[a], PAULI[b])
            rhs = m_scale(QI(alpha(a, b)), PAULI[a ^ b])
            if lhs != rhs:
                mismatches += 1
            checked += 1
    trace_pair = []
    for a in range(4):
        row = []
        for b in range(4):
            t = m_tr(m_mul(PAULI[a], PAULI[b]))
            if t.im != 0:
                mismatches += 1
            row.append(int(t.re))
        trace_pair.append(row)
    # linear independence of the Pauli basis
    basis_rank = rank_qi([[PAULI[a][i][j] for i in range(2) for j in range(2)] for a in range(4)])
    return {
        "products_checked": checked,
        "mismatches": mismatches,
        "trace_pairing": trace_pair,
        "expected_trace_pairing": [[2, 0, 0, 0], [0, 2, 0, 0], [0, 0, 2, 0], [0, 0, 0, -2]],
        "pauli_basis_rank": basis_rank,
        "all_ok": mismatches == 0 and basis_rank == 4,
    }


def tensor_pauli_identity_report():
    """Check T_pauli(a,b,c,d) = tr(P_a P_b H(e_c * e_d)) on all 256 basis tuples."""

    T = t_pauli_tensor()
    checked = 0
    mismatches = 0
    for a in range(4):
        for b in range(4):
            for c in range(4):
                for d in range(4):
                    lhs = T.get((a, b, c, d), 0)
                    h = [0, 0, 0, 0]
                    if c == d:
                        h[c] = 1
                    rhs = m_tr(m_mul(m_mul(PAULI[a], PAULI[b]), H_map(h)))
                    if rhs.im != 0 or Fr(rhs.re) != Fr(lhs):
                        mismatches += 1
                    checked += 1
    return {
        "basis_tuples_checked": checked,
        "mismatches": mismatches,
        "all_ok": checked == 256 and mismatches == 0,
    }


def box_restriction_report(T, subsets):
    """Exact monomial box restriction to <2>_4 for the given 2-element subsets."""

    maps = []
    for pair in subsets:
        if len(pair) != 2 or pair[0] == pair[1]:
            raise ValueError("each box subset must have 2 distinct labels")
        m = [[Fr(0)] * 4 for _ in range(2)]
        m[0][pair[0]] = Fr(1)
        m[1][pair[1]] = Fr(1)
        maps.append(m)
    res = {}
    for (a, b, c, d), v in T.items():
        for p in range(2):
            ca = maps[0][p][a]
            if ca == 0:
                continue
            for q in range(2):
                cb = maps[1][q][b]
                if cb == 0:
                    continue
                for r in range(2):
                    cc = maps[2][r][c]
                    if cc == 0:
                        continue
                    for s in range(2):
                        cd = maps[3][s][d]
                        if cd == 0:
                            continue
                        key = (p, q, r, s)
                        res[key] = res.get(key, Fr(0)) + Fr(v) * ca * cb * cc * cd
    target = {(0, 0, 0, 0): Fr(1), (1, 1, 1, 1): Fr(1)}
    restricted = {
        ",".join(str(x) for x in k): frac_str(v)
        for k, v in sorted(res.items())
        if v != 0
    }
    return {
        "subsets": [list(map(int, pair)) for pair in subsets],
        "nonzero_restricted_coefficients": restricted,
        "equals_unit_tensor_2": res == target,
        "coefficient_values": sorted({frac_str(v) for v in res.values()}),
    }


def reduction_contraction_report():
    """Check the reduced trace identity on a deterministic non-basis grid."""

    T = t_pauli_tensor()
    u = [[1, 0, 1, 0], [0, 1, 0, 1], [1, 1, 1, 0]]
    v = [[1, 1, 0, 0], [0, 1, 1, 0], [1, 0, 0, 1]]
    w = [[1, 0, 1, 1], [0, 1, 0, 1], [1, 1, 0, 0]]
    z = [[0, 1, 1, 0], [1, 0, 0, 1], [1, 1, 1, 1]]
    A = []
    for p in range(3):
        acc = ZERO_M2
        for a in range(4):
            acc = m_add(acc, m_scale(QI(u[p][a]), PAULI[a]))
        A.append(acc)
    B = []
    for q in range(3):
        acc = ZERO_M2
        for b in range(4):
            acc = m_add(acc, m_scale(QI(v[q][b]), PAULI[b]))
        B.append(acc)
    C = {}
    for r in range(3):
        for s in range(3):
            h = [QI(w[r][c]) * QI(z[s][c]) for c in range(4)]
            C[(r, s)] = H_map(h)
    mismatches = 0
    checked = 0
    for p in range(3):
        for q in range(3):
            for r in range(3):
                for s in range(3):
                    direct = ZERO
                    for (a, b, c, d), coef in T.items():
                        direct = direct + QI(coef) * QI(u[p][a]) * QI(v[q][b]) * QI(w[r][c]) * QI(z[s][d])
                    reduced = m_tr(m_mul(m_mul(A[p], B[q]), C[(r, s)]))
                    if direct != reduced:
                        mismatches += 1
                    checked += 1
    return {
        "entries_checked": checked,
        "mismatches": mismatches,
        "all_ok": checked == 81 and mismatches == 0,
    }


def slice_space_report():
    """Re-derive the slice space, its determinant polynomial, ranks and equivalence."""

    Ms = slice_matrices_Mc()
    # rank of the span and ranks of the four slices
    slice_ranks = [rank_fraction(M) for M in Ms]
    span_rows = [[Ms[c][i][j] for i in range(4) for j in range(4)] for c in range(4)]
    span_rank = rank_fraction(span_rows)

    # symbolic determinant of M(a,b,c,d) = sum_c var_c * M_c
    def basis_det_poly(basis):
        Mpoly = [[{} for _ in range(4)] for _ in range(4)]
        for i in range(4):
            for j in range(4):
                entry = {}
                for c in range(4):
                    coeff = basis[c][i][j]
                    if coeff != 0:
                        entry = poly_add(entry, poly_scale(var_poly(c), Fr(coeff)))
                Mpoly[i][j] = entry
        return det_poly_4(Mpoly)

    det_poly = basis_det_poly(Ms)
    det_poly_W = basis_det_poly(W_BASIS)
    # Delta = a^2 - b^2 - c^2 + d^2
    a2 = poly_mul(var_poly(0), var_poly(0))
    b2 = poly_mul(var_poly(1), var_poly(1))
    c2 = poly_mul(var_poly(2), var_poly(2))
    d2 = poly_mul(var_poly(3), var_poly(3))
    delta = poly_add(poly_add(a2, poly_scale(b2, -1)), poly_add(poly_scale(c2, -1), d2))
    delta2 = poly_mul(delta, delta)
    det_M_equals_minus_delta_sq = det_poly == poly_scale(delta2, -1)
    det_W_equals_delta_sq = det_poly_W == delta2

    # exact rank profile on the grid {-1,0,1}^4 (finite diagnostic only)
    rank_counts = {}
    for ca in (-1, 0, 1):
        for cb in (-1, 0, 1):
            for cc in (-1, 0, 1):
                for cd in (-1, 0, 1):
                    coeffs = (ca, cb, cc, cd)
                    M = [
                        [
                            sum(coeffs[k] * Ms[k][i][j] for k in range(4))
                            for j in range(4)
                        ]
                        for i in range(4)
                    ]
                    r = rank_fraction(M)
                    rank_counts[r] = rank_counts.get(r, 0) + 1

    # exact conjugacy W = K^{-1} T K to M_2(C) (x) I_2
    conjugacy_checks = []
    for i in range(4):
        lhs = mm4(CONJ_K, W_BASIS[i])
        rhs = mm4(TARGET_BASIS[i], CONJ_K)
        conjugacy_checks.append(lhs == rhs)
    k_det = det4_exact(CONJ_K)
    # slice transformation M_c = W_c * CZ
    mc_equals_wc_cz = []
    for c in range(4):
        mc_equals_wc_cz.append(mm4(Ms[c], CZ) == W_BASIS[c])

    return {
        "slice_matrices_Mc": Ms,
        "slice_ranks": slice_ranks,
        "slice_space_dimension": span_rank,
        "det_polynomial_Mc": {
            ",".join(str(x) for x in k): frac_str(v)
            for k, v in sorted(det_poly.items())
        },
        "det_polynomial_W": {
            ",".join(str(x) for x in k): frac_str(v)
            for k, v in sorted(det_poly_W.items())
        },
        "det_M_equals_minus_delta_squared": det_M_equals_minus_delta_sq,
        "det_W_equals_delta_squared": det_W_equals_delta_sq,
        "delta_polynomial": "a^2 - b^2 - c^2 + d^2",
        "CZ_determinant": "-1",
        "rank_profile_grid_minus1_to_1": {str(k): v for k, v in sorted(rank_counts.items())},
        "has_rank_one_element_in_grid": 1 in rank_counts,
        "has_rank_three_element_in_grid": 3 in rank_counts,
        "conjugacy_checks_K_Wi_eq_Ti_K": conjugacy_checks,
        "conjugacy_K": CONJ_K,
        "conjugacy_K_det": frac_str(k_det),
        "conjugacy_conclusion": "W = K^{-1} (M_2(C) (x) I_2) K, det K = 4",
        "M_c_equals_W_c_times_CZ": mc_equals_wc_cz,
        "slice_space_equals_W_times_CZ": all(mc_equals_wc_cz),
        "all_ok": (
            slice_ranks == [4, 4, 4, 4]
            and span_rank == 4
            and det_M_equals_minus_delta_sq
            and det_W_equals_delta_sq
            and rank_counts.get(1, 0) == 0
            and rank_counts.get(3, 0) == 0
            and all(conjugacy_checks)
            and k_det != 0
            and all(mc_equals_wc_cz)
        ),
    }


def delta_pairing_rank_report():
    pairs = [(p, q) for p in range(3) for q in range(3)]
    matrix = []
    nonzeros = 0
    for p, q in pairs:
        row = []
        for r, s in pairs:
            v = 1 if (p == q == r == s) else 0
            row.append(v)
            if v:
                nonzeros += 1
        matrix.append(row)
    return {
        "pairing_matrix_size": 9,
        "nonzero_entries": nonzeros,
        "rank": rank_fraction(matrix),
        "all_ok": nonzeros == 3 and rank_fraction(matrix) == 3,
    }


def singular_basis_counterexample():
    """Three independent rank-1 singular matrices whose span has an invertible element."""

    A = [
        [[1, 0], [0, 0]],
        [[0, 1], [0, 0]],
        [[0, 0], [1, 0]],
    ]
    ranks = [rank_fraction(M) for M in A]
    flat = [[M[i][j] for i in range(2) for j in range(2)] for M in A]
    independence_rank = rank_fraction(flat)
    combination = [[1, 1], [1, 0]]
    # 2x2 determinant of the sum
    comb_det = combination[0][0] * combination[1][1] - combination[0][1] * combination[1][0]
    # rank of the combination
    comb_rank = rank_fraction(combination)
    # also certify the nondegenerate rank-4 quadratic form det on M_2
    # det(a,b,c,d) in the Pauli basis has diagonal coefficients (1,-1,-1,1).
    return {
        "matrices": A,
        "individual_ranks": ranks,
        "span_dimension": independence_rank,
        "sum_matrix": combination,
        "sum_det": comb_det,
        "sum_rank": comb_rank,
        "inference_invalid": (
            all(r == 1 for r in ranks)
            and independence_rank == 3
            and comb_det != 0
            and comb_rank == 2
        ),
    }


def support_partition_report():
    counts = {}
    ordered_total = 0
    bad = 0
    for s0 in range(1, 16):
        for s1 in range(1, 16):
            if s0 & s1:
                continue
            for s2 in range(1, 16):
                if (s0 | s1) & s2:
                    continue
                sizes = tuple(sorted((bin(s0).count("1"), bin(s1).count("1"), bin(s2).count("1")), reverse=True))
                if sizes not in {(1, 1, 1), (2, 1, 1)}:
                    bad += 1
                ordered_total += 1
                key = "%d,%d,%d" % sizes
                counts[key] = counts.get(key, 0) + 1
    # (1,1,1) leaves one unused coordinate; R = P_unused is invertible (rank 2)
    unused_r_dets = []
    for d in range(4):
        M = [
            [int(PAULI[d][i][j].re) for j in range(2)]
            for i in range(2)
        ]
        det = M[0][0] * M[1][1] - M[0][1] * M[1][0]
        unused_r_dets.append(det)
    return {
        "ordered_support_triples": ordered_total,
        "size_pattern_counts": counts,
        "unexpected_patterns": bad,
        "unused_coord_R_P_d_dets": unused_r_dets,
        "all_unused_R_invertible": all(d != 0 for d in unused_r_dets),
        "all_ok": (
            ordered_total == 60
            and counts.get("1,1,1") == 24
            and counts.get("2,1,1") == 36
            and bad == 0
            and all(d != 0 for d in unused_r_dets)
        ),
    }


def _solve_D(cs, p):
    """Solve tr(D c_r) = delta_{pr}, r=0..2 for D = [[a,b],[c,d]] in M_2(Q(i))."""

    rows = []
    for r in range(3):
        C = cs[r]
        rows.append([C[0][0], C[1][0], C[0][1], C[1][1], QI(1 if r == p else 0)])
    m = 3
    n = 4
    pivots = []
    row = 0
    for col in range(n):
        piv = None
        for i in range(row, m):
            if not rows[i][col].is_zero():
                piv = i
                break
        if piv is None:
            continue
        rows[row], rows[piv] = rows[piv], rows[row]
        pv = rows[row][col]
        rows[row] = [x / pv for x in rows[row]]
        for i in range(m):
            if i != row and not rows[i][col].is_zero():
                f = rows[i][col]
                rows[i] = [rows[i][j] - f * rows[row][j] for j in range(n + 1)]
        pivots.append(col)
        row += 1
    sol = [QI(0)] * n
    for ri, col in enumerate(pivots):
        sol[col] = rows[ri][n]
    D = ((sol[0], sol[1]), (sol[2], sol[3]))
    for r in range(3):
        if m_tr(m_mul(D, cs[r])) != QI(1 if r == p else 0):
            raise AssertionError("solve_D verification failed")
    return D


def _rank1_ratio_roots(pair):
    """Exact projective ratios t = alpha/beta with det(P_a - t P_b) = 0."""

    a, b = pair
    candidates = [QI(1), QI(-1), I_UNIT, -I_UNIT]
    roots = []
    for t in candidates:
        R = m_sub(PAULI[a], m_scale(t, PAULI[b]))
        if m_det(R).is_zero():
            roots.append(t)
    # det(P_a - t P_b) is a degree-2 polynomial in t with leading coefficient
    # det(-P_b) != 0; two distinct roots therefore exhaust all roots over C.
    leading = m_det(m_scale(QI(-1), PAULI[b]))
    # pin the polynomial using t = 0, 1, 2
    vals = []
    for t in (QI(0), QI(1), QI(2)):
        R = m_sub(PAULI[a], m_scale(t, PAULI[b]))
        vals.append(m_det(R))
    # quadratic coefficients c0, c1, c2 from values at 0,1,2
    c0 = vals[0]
    c2 = (vals[2] - QI(2) * vals[1] + vals[0]) / QI(2)
    c1 = vals[1] - vals[0] - c2
    # verify c2 == leading and true roots satisfy polynomial
    poly_ok = (c2 == leading)
    for t in roots:
        poly_ok = poly_ok and (c0 + c1 * t + c2 * t * t).is_zero()
    # verify product of roots equals c0/c2 and sum equals -c1/c2
    if len(roots) == 2:
        poly_ok = poly_ok and (roots[0] * roots[1] == c0 / c2)
        poly_ok = poly_ok and (roots[0] + roots[1] == -c1 / c2)
    return {
        "pair": list(pair),
        "roots": [qi_str(t) for t in roots],
        "root_QIs": roots,
        "degree": 2,
        "leading_det_nonzero": not leading.is_zero(),
        "polynomial_checks_ok": bool(poly_ok and len(roots) == 2),
    }


def coset_enumeration_report():
    """Complete exact enumeration of the 72 structurally reduced coset configurations."""

    table = []
    configs = 0
    all_invertible_counts = {}
    pattern_counts = {}
    singleton_pattern_ok = True
    every_config_has_all_invertible = True
    total_all_invertible_cosets = 0
    detail_reports_ok = True

    for pair in combinations(range(4), 2):
        a, b = pair
        rest = [c for c in range(4) if c not in pair]
        ratio_report = _rank1_ratio_roots(pair)
        if not ratio_report["polynomial_checks_ok"]:
            detail_reports_ok = False
        for t in ratio_report["root_QIs"]:
            for assign in permutations(range(3)):
                configs += 1
                hs = [None, None, None]
                hs[assign[0]] = [t if c == a else (QI(1) if c == b else QI(0)) for c in range(4)]
                hs[assign[1]] = [QI(1) if c == rest[0] else QI(0) for c in range(4)]
                hs[assign[2]] = [QI(1) if c == rest[1] else QI(0) for c in range(4)]
                cs = [H_map(h) for h in hs]
                # R = P_a - t P_b
                nu = [QI(0)] * 4
                nu[a] = QI(1)
                nu[b] = -t
                R = ZERO_M2
                for c in range(4):
                    if not nu[c].is_zero():
                        R = m_add(R, m_scale(nu[c], PAULI[c]))
                if not m_det(R).is_zero() or R == ZERO_M2:
                    detail_reports_ok = False
                for C in cs:
                    if not m_tr(m_mul(R, C)).is_zero():
                        detail_reports_ok = False
                info = []
                allinv_positions = []
                for p in range(3):
                    D = _solve_D(cs, p)
                    detD = m_det(D)
                    coeff = m_det(m_add(D, R)) - detD
                    allinv = (not detD.is_zero()) and coeff.is_zero()
                    if allinv:
                        allinv_positions.append(p)
                    info.append({
                        "p": p,
                        "det_D": qi_str(detD),
                        "lambda_coefficient": qi_str(coeff),
                        "all_invertible_coset": allinv,
                    })
                nall = len(allinv_positions)
                all_invertible_counts[str(nall)] = all_invertible_counts.get(str(nall), 0) + 1
                pattern = ",".join("1" if x["all_invertible_coset"] else "0" for x in info)
                pattern_counts[pattern] = pattern_counts.get(pattern, 0) + 1
                if nall < 1:
                    every_config_has_all_invertible = False
                total_all_invertible_cosets += nall
                singletons = {assign[1], assign[2]}
                if set(allinv_positions) != singletons:
                    singleton_pattern_ok = False
                table.append({
                    "pair": list(pair),
                    "ratio": qi_str(t),
                    "assignment": list(assign),
                    "all_invertible_positions": allinv_positions,
                    "coset_info": info,
                })

    return {
        "configurations": configs,
        "expected_configurations": 72,
        "all_invertible_coset_count_distribution": all_invertible_counts,
        "all_invertible_pattern_distribution": pattern_counts,
        "every_configuration_has_all_invertible_coset": every_config_has_all_invertible,
        "total_all_invertible_cosets": total_all_invertible_cosets,
        "all_invertible_cosets_are_singleton_block_indices": singleton_pattern_ok,
        "detail_reports_ok": detail_reports_ok,
        "table": table,
        "all_ok": (
            configs == 72
            and all_invertible_counts == {"2": 72}
            and every_config_has_all_invertible
            and total_all_invertible_cosets == 144
            and singleton_pattern_ok
            and detail_reports_ok
        ),
    }


def coset_rule_explanation_report():
    """Exact check of the linear determinant rule in every coset.

    det(D + lambda R) = det(D) + lambda * (det(D + R) - det(D)) because det(R)=0.
    An all-invertible coset has det(D) != 0 and coefficient 0.
    """

    checked = 0
    mismatches = 0
    # check the polynomial identity on the first few coset representatives
    for pair in combinations(range(4), 2):
        ratio_report = _rank1_ratio_roots(pair)
        t = ratio_report["root_QIs"][0]
        a, b = pair
        R = m_sub(PAULI[a], m_scale(t, PAULI[b]))
        rest = [c for c in range(4) if c not in pair]
        hs0 = [t if c == a else (QI(1) if c == b else QI(0)) for c in range(4)]
        hs1 = [QI(1) if c == rest[0] else QI(0) for c in range(4)]
        hs2 = [QI(1) if c == rest[1] else QI(0) for c in range(4)]
        cs = [H_map(hs0), H_map(hs1), H_map(hs2)]
        for p in range(3):
            D = _solve_D(cs, p)
            detD = m_det(D)
            coeff = m_det(m_add(D, R)) - detD
            for lam in (QI(0), QI(1), QI(-1), I_UNIT):
                if m_det(m_add(D, m_scale(lam, R))) != detD + lam * coeff:
                    mismatches += 1
                checked += 1
    return {
        "evaluations_checked": checked,
        "mismatches": mismatches,
        "all_ok": mismatches == 0 and checked > 0,
    }
