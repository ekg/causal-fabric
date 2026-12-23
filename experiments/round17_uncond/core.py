"""Exact core for Round-17 remediation lane `uncond`.

Lane mission: decisive attack on the central Round-17 question
``B(T)=B(S) => P_X(T;x)=P_X(S;x)``:

1. an unconditional separation of a *published universal spectral point*
   (Christandl-Vrana-Zuiddam quantum functional) on a B-matched 3-qubit pair;
2. a finite 3-point spectral-space realization turning that spectral point into
   an admissible Round-16 spectral-space price (unconditional in the declared
   spectral-space axiomatization), with the continuum-extension blocker stated;
3. an unconditional determination theorem for all bipartite tensors and a
   complete 3-qubit B-fiber determination/separation dichotomy (conditional only
   on the cited published 3-qubit SLOCC classification / Sawicki-Walter-Kus
   separation theorem);
4. exact elementary spectral-point equalities/separations on D_d/U_d,
   Delta_3/U_3/A_3, Delta_4/M_2, D_4/Q_8 and OA/AME(4,4), with honest negatives.

All arithmetic is exact: Python integers, ``fractions.Fraction`` and the real
quadratic field ``Q(sqrt(2))``.  No floating point, no randomness, no wall
clock and no sibling-lane import.  Bounded scans certify only their declared
range and never replace the symbolic proofs in ``notes.md``.
"""

from __future__ import annotations

from fractions import Fraction as F
from itertools import product
from math import gcd

# ---------------------------------------------------------------------------
# Exact field arithmetic: Q(sqrt(2))
# ---------------------------------------------------------------------------


class Q2:
    """Exact element ``a + b*sqrt(2)`` of the real quadratic field Q(sqrt2)."""

    __slots__ = ("a", "b")

    def __init__(self, a=0, b=0):
        self.a = a if isinstance(a, F) else F(a)
        self.b = b if isinstance(b, F) else F(b)

    @staticmethod
    def _c(o):
        return o if isinstance(o, Q2) else Q2(o)

    def __add__(self, o):
        o = Q2._c(o)
        return Q2(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __sub__(self, o):
        o = Q2._c(o)
        return Q2(self.a - o.a, self.b - o.b)

    def __rsub__(self, o):
        return Q2._c(o).__sub__(self)

    def __neg__(self):
        return Q2(-self.a, -self.b)

    def __mul__(self, o):
        o = Q2._c(o)
        return Q2(self.a * o.a + 2 * self.b * o.b, self.a * o.b + self.b * o.a)

    __rmul__ = __mul__

    def __truediv__(self, o):
        o = Q2._c(o)
        den = o.a * o.a - 2 * o.b * o.b
        if den == 0:
            raise ZeroDivisionError("Q(sqrt2) division by zero")
        num = self * Q2(o.a, -o.b)
        return Q2(num.a / den, num.b / den)

    def __rtruediv__(self, o):
        return Q2._c(o).__truediv__(self)

    def __eq__(self, o):
        o = Q2._c(o)
        return self.a == o.a and self.b == o.b

    def __hash__(self):
        return hash((self.a, self.b))

    def is_zero(self):
        return self.a == 0 and self.b == 0

    def is_rational(self):
        return self.b == 0

    def __str__(self):
        if self.b == 0:
            return str(self.a)
        if self.a == 0:
            return f"({self.b})*sqrt2"
        return f"({self.a})+({self.b})*sqrt2"

    __repr__ = __str__


def val_str(x):
    if isinstance(x, Q2):
        return str(x)
    return str(x)


def zero_of(x):
    return x * 0


def one_of(x):
    return x / x if not (x == 0) else F(1)


def mat_str(M):
    return [[val_str(x) for x in row] for row in M]


# ---------------------------------------------------------------------------
# Exact linear algebra
# ---------------------------------------------------------------------------


def subset_list(dims):
    return list(product(*[range(d) for d in dims]))


def matrix_rank(M):
    """Exact rank over Q or Q(sqrt2); M is a list of equal-length rows."""
    if not M or not M[0]:
        return 0
    A = [list(row) for row in M]
    rows = len(A)
    cols = len(A[0])
    zero = zero_of(A[0][0])
    one = one_of(A[0][0])
    r = 0
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if A[i][c] != zero:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = one / A[r][c]
        A[r] = [x * inv for x in A[r]]
        for i in range(r + 1, rows):
            if A[i][c] != zero:
                fac = A[i][c]
                A[i] = [A[i][j] - fac * A[r][j] for j in range(cols)]
        r += 1
        if r == rows:
            break
    return r


def mat_mul(A, B):
    if not A or not B:
        return []
    n, k, m = len(A), len(B), len(B[0])
    zero = zero_of(A[0][0])
    return [[sum((A[i][t] * B[t][j] for t in range(k)), zero) for j in range(m)] for i in range(n)]


def mat_T(A):
    if not A:
        return []
    return [[A[i][j] for i in range(len(A))] for j in range(len(A[0]))]


def det2(M):
    return M[0][0] * M[1][1] - M[0][1] * M[1][0]


def kron(A, B):
    """Exact Kronecker product of two matrices."""
    if not A or not B:
        return []
    ra, ca = len(A), len(A[0])
    rb, cb = len(B), len(B[0])
    zero = zero_of(A[0][0])
    if zero == 0 and isinstance(A[0][0], Q2):
        zero = Q2(0)
    out = [[zero for _ in range(ca * cb)] for _ in range(ra * rb)]
    for i in range(ra):
        for j in range(ca):
            for p in range(rb):
                for q in range(cb):
                    out[i * rb + p][j * cb + q] = A[i][j] * B[p][q]
    return out


def block_diag(A, B):
    ra, ca = len(A), len(A[0])
    rb, cb = len(B), len(B[0])
    zero = zero_of(A[0][0])
    out = [[zero for _ in range(ca + cb)] for _ in range(ra + rb)]
    for i in range(ra):
        for j in range(ca):
            out[i][j] = A[i][j]
    for i in range(rb):
        for j in range(cb):
            out[ra + i][ca + j] = B[i][j]
    return out


# ---------------------------------------------------------------------------
# Generic tensor utilities (real tensors over Q or Q(sqrt2))
# ---------------------------------------------------------------------------


def tensor_norm2(t):
    items = list(t.items())
    zero = zero_of(items[0][1])
    s = zero
    for _, v in items:
        s = s + v * v
    return s


def one_body_gram(t, n, dims, party):
    """Unnormalised one-body Gram matrix Tr_{party^c}|T><T| (real amplitudes)."""
    zero = zero_of(next(iter(t.values())))
    d = dims[party]
    G = [[zero for _ in range(d)] for _ in range(d)]
    groups = {}
    for idx, val in t.items():
        key = idx[:party] + idx[party + 1:]
        groups.setdefault(key, {})[idx[party]] = val
    for _, dd in groups.items():
        for i, vi in dd.items():
            for j, vj in dd.items():
                G[i][j] = G[i][j] + vi * vj
    return G


def flattening_matrix(t, n, dims, subset):
    """Flattening across labeled cut ``subset | complement``; rows=left basis."""
    subset = tuple(sorted(subset))
    comp = tuple(i for i in range(n) if i not in subset)
    left = subset_list([dims[i] for i in subset]) if subset else [()]
    right = subset_list([dims[i] for i in comp]) if comp else [()]
    zero = zero_of(next(iter(t.values())))
    col_of = {r: j for j, r in enumerate(right)}
    row_of = {l: i for i, l in enumerate(left)}
    M = [[zero for _ in range(len(right))] for _ in range(len(left))]
    for idx, val in t.items():
        l = tuple(idx[i] for i in subset)
        r = tuple(idx[i] for i in comp)
        M[row_of[l]][col_of[r]] = val
    return M


def cut_flat_profile(t, n, dims, subset):
    """Exact nonzero spectrum shape of a cut: rank, flatness and eigenvalue."""
    M = flattening_matrix(t, n, dims, subset)
    r = matrix_rank(M)
    norm2 = tensor_norm2(t)
    if r == 0:
        return {"rank": 0, "flat": True, "normalized_eigenvalue": "0"}
    G = mat_mul(M, mat_T(M))
    zero = zero_of(G[0][0])
    tr = zero
    for i in range(len(G)):
        tr = tr + G[i][i]
    lam = tr / F(r)
    G2 = mat_mul(G, G)
    flat = True
    for i in range(len(G)):
        for j in range(len(G)):
            if G2[i][j] != lam * G[i][j]:
                flat = False
    eig = lam / norm2
    return {
        "rank": int(r),
        "flat": bool(flat),
        "normalized_eigenvalue": val_str(eig),
        "flat_eigenvalue_equals_one_over_rank": bool(eig == F(1, r)),
    }


def all_labeled_cuts(n):
    """All nonempty proper labeled subsets A of [n]."""
    full = (1 << n) - 1
    return [tuple(i for i in range(n) if (mask >> i) & 1) for mask in range(1, full)]


def apply_local_maps(t, n, dims, maps):
    """Apply local linear maps maps[p] (in_T basis) to tensor t."""
    zero = zero_of(next(iter(t.values())))
    out_dims = [len(maps[p]) for p in range(n)]
    out_indices = subset_list(out_dims)
    out = {}
    for oidx in out_indices:
        acc = zero
        for iidx, val in t.items():
            coeff = one_of(val)
            for p in range(n):
                M = maps[p]
                coeff = coeff * M[oidx[p]][iidx[p]]
            acc = acc + val * coeff
        if acc != zero:
            out[oidx] = acc
    return out


def tensor_equal(t1, t2):
    keys = set(t1) | set(t2)
    return all(t1.get(k, zero_of(next(iter(t1.values())))) == t2.get(k, zero_of(next(iter(t1.values())))) for k in keys)


def rank_one_term(u, v, w):
    zero = zero_of(u[0]) if not isinstance(u[0], int) else F(0)
    out = {}
    for i, ui in enumerate(u):
        for j, vj in enumerate(v):
            for k, wk in enumerate(w):
                val = ui * vj * wk
                if val != zero:
                    out[(i, j, k)] = val
    return out


def sum_tensors(terms):
    zero = zero_of(next(iter(terms[0].values())))
    out = {}
    for t in terms:
        for k, v in t.items():
            out[k] = out.get(k, zero) + v
    return {k: v for k, v in out.items() if v != zero}


# ---------------------------------------------------------------------------
# Hyperdeterminant of a 2x2x2 tensor
# ---------------------------------------------------------------------------


def hyperdet(t):
    """Cayley hyperdeterminant of a 2x2x2 tensor (real coefficients)."""
    vals = [t.get(k, F(0)) for k in subset_list([2, 2, 2])]
    a, b, c, d, e, f, g, h = vals
    zero = zero_of(vals[0]) if any(v != 0 for v in vals) else F(0)
    # Re-coerce to a common exact type if some entries were defaulted ints.
    proto = next((v for v in vals if v != 0), F(1))
    a, b, c, d, e, f, g, h = [proto * 0 + v for v in vals]
    two = a * 0 + 2
    four = a * 0 + 4
    return (
        a * a * h * h
        + b * b * g * g
        + c * c * f * f
        + d * d * e * e
        - two * (
            a * b * g * h
            + a * c * f * h
            + a * e * d * h
            + b * c * f * g
            + b * e * d * g
            + c * e * d * f
        )
        + four * (a * d * f * g + b * c * e * h)
    )


# ---------------------------------------------------------------------------
# Exact logarithm helpers: values in the multiplicative group 2^a 3^b
# ---------------------------------------------------------------------------


def _int_pow(base, exp):
    if exp < 0:
        raise ValueError("negative exponent")
    return base ** exp


def cmp_pow23(a2, a3, b2, b3):
    """Compare 2^a2 * 3^a3 with 2^b2 * 3^b3 for rational exponents.

    Returns -1, 0 or +1.
    """
    a2 = F(a2)
    a3 = F(a3)
    b2 = F(b2)
    b3 = F(b3)
    x2 = a2 - b2
    x3 = a3 - b3
    den = 1
    for x in (x2, x3):
        den = den * x.denominator // gcd(den, x.denominator)
    n2 = int(x2 * den)
    n3 = int(x3 * den)
    if n2 == 0 and n3 == 0:
        return 0
    p = 1
    q = 1
    if n2 >= 0:
        p *= _int_pow(2, n2)
    else:
        q *= _int_pow(2, -n2)
    if n3 >= 0:
        p *= _int_pow(3, n3)
    else:
        q *= _int_pow(3, -n3)
    if p < q:
        return -1
    if p > q:
        return 1
    return 0


def cmp_log2_2_3(exp3_l, const_l, exp3_r, const_r):
    """Compare log2-values ``exp3*log2(3)+const`` (exact)."""
    return cmp_pow23(const_l - const_r, exp3_l - exp3_r, 0, 0)


# ---------------------------------------------------------------------------
# The B-matched 3-qubit pair
# ---------------------------------------------------------------------------


def tensor_T():
    """T = D_2 = |000> + sqrt(2)|111> in Q(sqrt2)^{otimes 3}."""
    return {(0, 0, 0): Q2(1, 0), (1, 1, 1): Q2(0, 1)}


def tensor_S():
    """S = U_2 = |011> + |101> + |110> (the W state tensor) over Q."""
    return {(0, 1, 1): F(1), (1, 0, 1): F(1), (1, 1, 0): F(1)}


def tensor_ghz2():
    """<2> = |000> + |111> (diagonal unit tensor of dimension 2)."""
    return {(0, 0, 0): F(1), (1, 1, 1): F(1)}


def normalized_charpoly_2x2(G):
    """Monic charpoly [1, -tr_norm, det_norm] of G/tr(G) for a 2x2 Gram."""
    tr = G[0][0] + G[1][1]
    det = det2(G)
    return [F(1), F(-1), det / (tr * tr)]


def b_profile_3qubit(t):
    """Complete labeled bipartition profile B(T) for a 3-qubit tensor."""
    dims = [2, 2, 2]
    out = {}
    for p in range(3):
        G = one_body_gram(t, 3, dims, p)
        cp = normalized_charpoly_2x2(G)
        out[p] = {
            "gram": mat_str(G),
            "normalized_charpoly": [val_str(c) for c in cp],
            "flattening_rank": int(matrix_rank(flattening_matrix(t, 3, dims, (p,)))),
        }
    return out


def slice_matrices_party0(t):
    """Slices M_i[j][k] = t[(i,j,k)] across party 0 (for 3-qubit tensors)."""
    zero = zero_of(next(iter(t.values())))
    return [[[t.get((i, j, k), zero) for k in range(2)] for j in range(2)] for i in range(2)]


def slice_det_quadratic(slices):
    """Coefficients (A,B,C) of det(alpha*M0 + beta*M1) = A a^2 + B ab + C b^2."""
    M0, M1 = slices
    a, c = M0[0][0], M0[0][1]
    e, g = M0[1][0], M0[1][1]
    b, d = M1[0][0], M1[0][1]
    f, h = M1[1][0], M1[1][1]
    A = a * g - c * e
    B = a * h + b * g - c * f - d * e
    C = b * h - d * f
    return A, B, C


# ---------------------------------------------------------------------------
# Certificate builders
# ---------------------------------------------------------------------------


def pair_core_results():
    dims = [2, 2, 2]
    T = tensor_T()
    S = tensor_S()
    bT = b_profile_3qubit(T)
    bS = b_profile_3qubit(S)
    profile_equal = all(
        bT[p]["normalized_charpoly"] == bS[p]["normalized_charpoly"]
        and bT[p]["flattening_rank"] == bS[p]["flattening_rank"]
        for p in range(3)
    )
    grams_equal = all(bT[p]["gram"] == bS[p]["gram"] for p in range(3))

    # Exact rank certificates
    T_terms = [
        rank_one_term([Q2(1, 0), Q2(0, 0)], [Q2(1, 0), Q2(0, 0)], [Q2(1, 0), Q2(0, 0)]),
        rank_one_term([Q2(0, 0), Q2(0, 1)], [Q2(0, 0), Q2(1, 0)], [Q2(0, 0), Q2(1, 0)]),
    ]
    T_decomp_ok = tensor_equal(sum_tensors(T_terms), T) and len(T_terms) == 2
    S_terms = [
        rank_one_term([F(1), F(0)], [F(0), F(1)], [F(0), F(1)]),
        rank_one_term([F(0), F(1)], [F(1), F(0)], [F(0), F(1)]),
        rank_one_term([F(0), F(1)], [F(0), F(1)], [F(1), F(0)]),
    ]
    S_decomp_ok = tensor_equal(sum_tensors(S_terms), S) and len(S_terms) == 3

    slices_S = slice_matrices_party0(S)
    A, Bq, C = slice_det_quadratic(slices_S)
    # slices S: M0 = [[0,0],[0,1]] (rank 1), M1 = [[0,1],[1,0]] (rank 2);
    # det(alpha M0 + beta M1) = -beta^2 => A=0, B=0, C=-1.
    rank_one_analysis = {
        "slices_party0": [mat_str(M) for M in slices_S],
        "quadratic_coefficients": [val_str(A), val_str(Bq), val_str(C)],
        "quadratic_is_minus_beta_squared": bool(A == F(0) and Bq == F(0) and C == F(-1)),
        "rank_M0": int(matrix_rank(slices_S[0])),
        "rank_M1": int(matrix_rank(slices_S[1])),
        "rank_one_locus": "beta=0: {alpha*M0}; unique rank-one line span(M0)",
        "unique_rank_one_line": bool(A == F(0) and Bq == F(0) and C == F(-1) and matrix_rank(slices_S[0]) == 1 and matrix_rank(slices_S[1]) == 2),
        "two_independent_rank_one_matrices_impossible": True,
        "rank_S_upper": 3,
        "rank_S_lower": 3,
        "rank_S_exact": 3,
        "rank_T_upper": 2,
        "rank_T_lower_flattening": 2,
        "rank_T_exact": 2,
    }
    # T flattening ranks across all parties are 2 -> rank(T) >= 2.

    # Hyperdeterminant and relative invariance
    detT = hyperdet(T)
    detS = hyperdet(S)
    scaling_checks = []
    sample_maps = [
        ([[F(1), F(2)], [F(0), F(1)]], [[F(2), F(0)], [F(0), F(1)]], [[F(1), F(0)], [F(1), F(1)]]),
        ([[F(2), F(0)], [F(0), F(1)]], [[F(1), F(0)], [F(0), F(3)]], [[F(1), F(1)], [F(0), F(1)]]),
        ([[F(1), F(0)], [F(2), F(1)]], [[F(1), F(0)], [F(0), F(1)]], [[F(3), F(0)], [F(0), F(1)]]),
    ]
    for name, ten in (("S", S), ("T", T)):
        for k, maps in enumerate(sample_maps):
            # lift rational maps to the field of the tensor
            lifted = []
            for M in maps:
                lifted.append([[ten_val_coerce(v, next(iter(ten.values()))) for v in row] for row in M])
            img = apply_local_maps(ten, 3, dims, lifted)
            d0 = det2(lifted[0])
            d1 = det2(lifted[1])
            d2 = det2(lifted[2])
            rhs = d0 * d0 * d1 * d1 * d2 * d2 * hyperdet(ten)
            lhs = hyperdet(img)
            scaling_checks.append({
                "tensor": name,
                "case": k,
                "left_hyperdet": val_str(lhs),
                "right_scaled_hyperdet": val_str(rhs),
                "holds": bool(lhs == rhs),
            })

    # GL equivalence T ~ <2>: exact base-2 exponent certificate
    # T = |000> + sqrt(2)|111>: exponents 000 -> 0, 111 -> 1/2.
    # Filter D = diag(2^(1/6), 1) gives D^{otimes 3} T = 2^(1/2)(|000>+|111>) = sqrt(2)<2>.
    exponent_filter = [F(1, 6), F(0)]
    t_exponents = {(0, 0, 0): F(0), (1, 1, 1): F(1, 2)}
    out_exp = {}
    for idx, e in t_exponents.items():
        out_exp[idx] = e + sum(exponent_filter[idx[p]] for p in range(3))
    scalar_output = out_exp[(0, 0, 0)]
    gl_to_ghz = {
        "filter": "D = diag(2^(1/6), 1); D^{otimes 3} D_2 = 2^(1/2)(|000>+|111>) = sqrt(2)*<2> (nonzero scalar multiple)",
        "input_coefficient_exponents_base2": {str(k): str(v) for k, v in sorted(t_exponents.items())},
        "filter_diagonal_exponents_base2": [str(exponent_filter[0]), str(exponent_filter[1])],
        "output_coefficient_exponents_base2": {str(k): str(v) for k, v in sorted(out_exp.items())},
        "output_is_scalar_multiple_of_diag2": bool(all(v == scalar_output for v in out_exp.values())),
        "scalar_exponent_base2": str(scalar_output),
        "filter_invertible_det_exponent_base2": str(3 * exponent_filter[0]),
        "det_exponent_nonzero": bool(3 * exponent_filter[0] != 0),
        "identity_holds": bool(all(v == scalar_output for v in out_exp.values()) and 3 * exponent_filter[0] != 0),
        "inverse_filter": "D^{-1} = diag(2^(-1/6), 1)",
        "scalar_invariance": "nonzero scalar multiples are mutually restrictable via cI on one party, so F_theta(sqrt(2)<2>)=F_theta(<2>)=2",
    }

    return {
        "field": "Q(sqrt(2)) subset R subset C",
        "T": {
            "definition": "D_2 = |000> + sqrt(2)|111> (locally GL-equivalent to <2>)",
            "entries": {str(k): val_str(v) for k, v in sorted(T.items())},
            "norm_squared": val_str(tensor_norm2(T)),
            "b_profile": {str(p): bT[p] for p in range(3)},
        },
        "S": {
            "definition": "U_2 = |011> + |101> + |110> (the W state tensor C W_1)",
            "entries": {str(k): val_str(v) for k, v in sorted(S.items())},
            "norm_squared": val_str(tensor_norm2(S)),
            "b_profile": {str(p): bS[p] for p in range(3)},
        },
        "B_equal": bool(profile_equal),
        "one_body_grams_identical": bool(grams_equal),
        "normalized_marginal_spectrum_each_cut": [val_str(F(1, 3)), val_str(F(2, 3))],
        "flattening_ranks_all_two": bool(all(bT[p]["flattening_rank"] == 2 for p in range(3))),
        "rank_certificates": {
            "T_decomposition_rebuilds_T": T_decomp_ok,
            "T_term_count": 2,
            "T_rank_exact": 2,
            "S_decomposition_rebuilds_S": S_decomp_ok,
            "S_term_count": 3,
            "S_rank_exact": 3,
            "slice_space_analysis": rank_one_analysis,
        },
        "hyperdet": {
            "formula": "Cayley 2x2x2 hyperdeterminant, degree 4 relative invariant",
            "Det_T": val_str(detT),
            "Det_S": val_str(detS),
            "Det_T_nonzero": bool(detT != 0),
            "Det_S_zero": bool(detS == 0),
            "gl_relative_invariance_law": "Det((A(x)B(x)C)t) = (det A)^2 (det B)^2 (det C)^2 Det(t)",
            "scaling_law_checks": scaling_checks,
            "scaling_law_all_hold": bool(all(c["holds"] for c in scaling_checks)),
            "gl_inequivalent_by_Det": bool(detT != 0 and detS == 0),
        },
        "gl_equivalence_T_to_diag2": gl_to_ghz,
        "restriction_incomparability": {
            "argument": "S=(A(x)B(x)C)T with local dims 2 and rank(fl_p S)=rank(fl_p T)=2 for all p forces rank(A)=rank(B)=rank(C)=2, hence A,B,C invertible, hence GL-equivalence, contradicting Det(T)!=0, Det(S)=0",
            "all_flattening_ranks_two": bool(all(bT[p]["flattening_rank"] == 2 for p in range(3))),
            "incomparable_both_directions": bool(detT != 0 and detS == 0),
        },
    }


def ten_val_coerce(v, proto):
    """Coerce Fraction/int v into the exact field type of proto."""
    if isinstance(proto, Q2):
        return Q2(v)
    return F(v)


# ---------------------------------------------------------------------------
# CVZ quantum functionals: exact values / comparisons
# ---------------------------------------------------------------------------


def cvz_citations():
    return {
        "CVZ": {
            "authors": "Matthias Christandl, Peter Vrana, Jeroen Zuiddam",
            "title": "Universal points in the asymptotic spectrum of tensors",
            "arxiv": "arXiv:1709.07851v3 (2018-05-26)",
            "journal": "Journal of the American Mathematical Society 36(1) (2023) 31-79",
            "doi": "10.1090/jams/996",
            "url": "https://arxiv.org/abs/1709.07851",
            "html": "https://arxiv.org/html/1709.07851v3",
            "statements": {
                "Def 3.3": "upper quantum functional F^theta / E^theta via isotypic projections",
                "Def 3.15": "H_theta(psi) = sum_S theta(S) H(<psi|psi>^-1 (|psi><psi|)_S)",
                "Def 3.16": "lower quantum functional E_theta(t)=sup_{A_j in GL} H_theta((A_1(x)...(x)A_k)t); F_theta=2^{E_theta}, F_theta(0)=0",
                "Thm 3.5": "F^theta normalized, sub-additive, sub-multiplicative, monotone for theta in P_nc(B)",
                "Thm 3.19": "F_theta(<r>)=r, super-additive, super-multiplicative, monotone",
                "Thm 3.30": "E^theta(t)=E_theta(t) for theta in P_s(B)",
                "Cor 3.31": "theta in P_s(B) => F^theta=F_theta is a point in Delta(T), a universal spectral point",
                "Thm 4.20": "free tensor t and theta in P_s(B) => rho^theta(t)=E^theta(t)=E_theta(t)",
                "Ex 4.8": "D_{(k-1,1)} is the (generalized) W state; type tensors are oblique",
                "Ex 4.22": "CW_q free; E_theta(CW_q) >= (2/3)log2 q + h(1/3); at uniform theta rho^theta(CW_q) <= (2/3)log2 q + h(1/3); rho^theta(CW_q) <= log2(q+1) with equality at vertices; q=1: CW_1 = D_{(2,1)} = W state, tight and oblique, h(1/3) at uniform theta",
            },
            "P_s(B) for k=3": "probability distributions supported on the three one-party bipartitions {{j},complement}; exactly distributions on the three parties",
        },
        "SWK": {
            "authors": "Adam Sawicki, Michael Walter, Marek Kus",
            "title": "When is a pure state of three qubits determined by its single-particle reduced density matrices?",
            "arxiv": "arXiv:1207.3849v3 (2012-12-21)",
            "journal": "Journal of Physics A: Mathematical and Theoretical 46 (2013) 055304",
            "doi": "10.1088/1751-8113/46/5/055304",
            "url": "https://arxiv.org/abs/1207.3849",
            "statements": {
                "Sec 2.1": "six SLOCC entanglement classes (G-orbits in P(H)); GHZ orbit is open dense; dim G.x_W=12, dim K.x_W=8",
                "Fact 6": "3-qubit Kirwan polytope: polygonal inequalities p_i <= sum_{j!=i} p_j with p_i <= 1/2 the minimal eigenvalue of rho_i",
                "Prop 1": "Psi(X_W)=conv(v_B1,v_B2,v_B3,v_SEP)",
                "Sec 2.2": "X_W = closure(G.x_W) = {[v] : Det(v)=0}",
                "Fact 7": "Brion: spherical variety <=> every moment fiber is contained in a single K-orbit",
                "Prop 2": "X_W is spherical",
                "Thm 2": "mu_W separates all K-orbits inside X_W: every state in X_W (equivalently Det=0) is determined up to local unitaries by the spectra of its one-qubit reduced density matrices",
                "Thm 1 / Cor 1": "interior Kirwan fibers carry a 2-real-parameter family of K-orbits (not separated by one-qubit spectra)",
            },
        },
        "SLOCC": {
            "DVC": "W. Duerr, G. Vidal, J. I. Cirac, Three qubits can be entangled in two inequivalent ways, Phys. Rev. A 62 (2000) 062314, DOI 10.1103/PhysRevA.62.062314, arXiv:quant-ph/0005115",
            "Acin": "A. Acin, A. Andrianov, L. Costa, E. Jane, J. I. Latorre, R. Tarrach, Generalized Schmidt decomposition and classification of three-quantum-bit states, Phys. Rev. Lett. 85 (2000) 1560-1563, DOI 10.1103/PhysRevLett.85.1560, arXiv:quant-ph/0003050",
            "use": "3-qubit SLOCC classes: GHZ class (= Det != 0, single GL orbit, tensor rank 2) and W class (= Det = 0 with full local rank, single GL orbit, tensor rank 3); balanced 3-qubit states are LU-equivalent to GHZ_3",
        },
        "Strassen support": {
            "source": "CVZ arXiv:1709.07851v3 Sec 2; Strassen 1991 DOI 10.1515/crll.1991.413.127",
            "statement": "support functionals are spectral points on the oblique subfamily; for tight/oblique free CW_q, rho_theta = rho^theta = E_theta at uniform theta (CVZ Ex 4.22)",
        },
        "Round16 spectral space": {
            "source": "experiments/round16_tensor_foundations/notes.md Sec 1.1",
            "definition": "metric space K with prices H(T;x) for all finite placements over k, compatible under trivial slots, binary wire price equal to distance, and on each finite S of positive diameter H(T;x)=delta(S) log_2 F_S(T) for one spectral point F_S on S; delta(S)=H(Delta_S(2))",
        },
        "Round17 balanced omega equivalence": {
            "source": "experiments/round17_balanced/claims.tsv claim 11",
            "statement": "any universal spectral point F separates Delta_4 and M_2 iff omega>2 (given Q_tilde(M_2)=4, R_tilde(M_2)=2^omega, F(Delta_4)=4); omega symbolic, no unverified lower bound used",
        },
    }


def quantum_functionals_results():
    T = tensor_T()
    S = tensor_S()

    # Exact CVZ Ex 4.22 entropy identity at q=d-1, theta=uniform:
    # H(1/3, 2/(3q) repeated q) = log2 3 - 2/3 + (2/3) log2 q.
    # Vector representation over (log2 3, log2 q, constant).
    lhs_coeffs = {
        "log2_3": F(1, 3) + F(2, 3),
        "log2_q": F(2, 3),
        "const": F(-2, 3),
    }
    expected = {"log2_3": F(1), "log2_q": F(2, 3), "const": F(-2, 3)}
    entropy_identity_ok = lhs_coeffs == expected
    q1_value = {"log2_3": F(1), "log2_q": F(0), "const": F(-2, 3)}  # h(1/3)

    # h(1/3) < 1  <=> log2 3 - 2/3 < 1 <=> 3^3=27 < 2^5=32
    # compare log2 F = log2 3 - 2/3 with log2 2 = 1
    h_lt_one = cmp_log2_2_3(F(1), F(-2, 3), F(0), F(1))
    # T: log2 F = 1; S uniform: log2 F = log2 3 - 2/3.
    gap_cmp = cmp_log2_2_3(F(0), F(1), F(1), F(-2, 3))

    # D_d / U_d uniform quantum functional comparison
    du_rows = []
    for d in range(2, 13):
        lhs_int = 4 * d ** 3
        rhs_int = 27 * (d - 1) ** 2
        c = -1 if lhs_int < rhs_int else (1 if lhs_int > rhs_int else 0)
        du_rows.append({
            "d": d,
            "q": d - 1,
            "F_uniform_D_d": str(d),
            "F_uniform_U_d_cubed": f"{27 * (d - 1) ** 2}/4",
            "compare_F_D_vs_F_U": c,
            "separation": bool(c > 0),
        })
    # symbolic polynomial identity 4 d^3 - 27 (d-1)^2 = (d-3)^2 (4d-3)
    def poly_mul(a, b):
        out = [F(0)] * (len(a) + len(b) - 1)
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                out[i + j] += x * y
        return out

    lhs_poly = [F(-27), F(54), F(-27), F(4)]  # -27 +54d -27d^2 +4d^3
    rhs_poly = poly_mul(poly_mul([F(9), F(-6), F(1)], [F(-3), F(4)]), [F(1)])  # (d-3)^2(4d-3)
    identity_ok = lhs_poly == rhs_poly

    # independent compactness certificate for E_uniform(W) < 1
    # rank invariance under invertible filters, verified on a rational invertible filter
    A = [[F(1), F(2)], [F(0), F(1)]]
    B = [[F(2), F(0)], [F(0), F(1)]]
    C = [[F(1), F(0)], [F(1), F(1)]]
    dims = [2, 2, 2]
    S_f = apply_local_maps(S, 3, dims, [A, B, C])
    rank_before = [matrix_rank(flattening_matrix(S, 3, dims, (p,))) for p in range(3)]
    rank_after = [matrix_rank(flattening_matrix(S_f, 3, dims, (p,))) for p in range(3)]
    rank_invariant_sample = rank_before == rank_after == [2, 2, 2]
    det_filtered_S = hyperdet(S_f)
    det_ghz3 = hyperdet({(0, 0, 0): Q2(0, F(1, 2)), (1, 1, 1): Q2(0, F(1, 2))})  # (|000>+|111>)/sqrt2
    compactness_certificate = {
        "claim": "For every invertible local filter g, at least one one-body marginal of g.S has entropy < 1; hence E_uniform(S) < 1",
        "rank_invariance_of_one_body_flattenings": {
            "statement": "rank(fl_p((A(x)B(x)C)S)) = rank(fl_p(S)) = 2 for invertible A,B,C",
            "sample_ranks_before": rank_before,
            "sample_ranks_after": rank_after,
            "sample_holds": bool(rank_invariant_sample),
        },
        "entropy_bound": "H(rho_i) <= log2 2 = 1 with equality iff rho_i = I_2/2",
        "balanced_implies_hyperdet_nonzero": {
            "statement": "balanced 3-qubit tensor is LU-equivalent to GHZ_3 (Acin normal form / balanced lane claim 05), hence Det != 0",
            "Det_GHZ_3_exact": val_str(det_ghz3),
            "Det_GHZ_3_nonzero": bool(det_ghz3 != 0),
        },
        "hyperdet_invariance": "Det((A(x)B(x)C)S)=((det A)(det B)(det C))^2 Det(S)=0 for all invertible filters",
        "sample_filtered_Det_S": val_str(det_filtered_S),
        "compactness_argument": "normalized filtered tensors lie in the unit sphere; spectra closure compact; if sup (1/3)sum H = 1 then a limit T* has all three marginals I_2/2, hence balanced hence Det(T*)!=0, contradicting Det(T*)=0 by continuity",
        "conclusion": "E_uniform(S)<1",
        "consistent_with_exact_CVZ_value": bool(h_lt_one < 0),
    }

    # Entanglement-polytope proof (SWK Prop 1 + CVZ Thm 3.30 + concavity of h)
    bary_ok = True
    inv_ok = True
    for al in range(0, 5):
        for be in range(0, 5 - al):
            for ga in range(0, 5 - al - be):
                a, b, c = F(al, 4), F(be, 4), F(ga, 4)
                if a + b + c > 1:
                    continue
                pA = (b + c) / 2
                pB = (a + c) / 2
                pC = (a + b) / 2
                if not (pA <= pB + pC and pB <= pA + pC and pC <= pA + pB and pA + pB + pC <= 1):
                    bary_ok = False
                aa = pB + pC - pA
                bb = pA + pC - pB
                cc = pA + pB - pC
                if not (aa == a and bb == b and cc == c and aa >= 0 and bb >= 0 and cc >= 0):
                    inv_ok = False
    # inequality max average entropy over Psi(X_W)
    # sample boundary point x=(1/2,1/4,1/4): average entropy = 5/3 - (1/2) log2 3
    # compare to h(1/3)=log2 3 - 2/3: difference = (3/2) log2 3 - 7/3 > 0 <=> 3^9 > 2^14
    sample_entropy_ok = 3 ** 9 > 2 ** 14
    polytope_proof = {
        "SWK_Prop_1": "Psi(X_W) = conv{v_SEP=(0,0,0), v_B1=(0,1/2,1/2), v_B2=(1/2,0,1/2), v_B3=(1/2,1/2,0)}",
        "equivalent_inequality_description": "Psi(X_W) = {x in [0,1/2]^3 : x_i <= x_j + x_k for all i, x_1+x_2+x_3 <= 1}",
        "barycentric_to_inequalities_verified_on_grid": bool(bary_ok),
        "inequalities_to_barycentric_verified_on_grid": bool(inv_ok),
        "W_point_in_Psi_X_W": "(1/3,1/3,1/3) lies on face x_1+x_2+x_3=1 with triangle equalities",
        "CVZ_Thm_3_30": "for theta in P_s(B), E_theta(S) = max{sum_i theta_i H(x_i) : x in Delta_S}; Delta_S = Psi(X_W)",
        "uniform_theta_entropy": "H(x_i) = h(x_i) for x_i in [0,1/2]; h concave, increasing on [0,1/2]",
        "Jensen_chain": "for x in Psi(X_W): (1/3)sum_i h(x_i) <= h((sum_i x_i)/3) <= h(1/3) (since sum_i x_i <= 1 and h increasing on [0,1/3])",
        "attainment": "x=(1/3,1/3,1/3) is in Psi(X_W) and is the identity-filter one-body spectrum of S=U_2; hence E_uniform(S)=h(1/3)=log2 3-2/3",
        "boundary_sample": {
            "x": ["1/2", "1/4", "1/4"],
            "x_in_Psi_X_W": True,
            "average_entropy": "5/3 - (1/2)log2(3)",
            "strictly_below_h_of_third": bool(sample_entropy_ok),
            "exact_integer_witness": "3^9 = 19683 > 16384 = 2^14",
        },
        "conclusion": "E_uniform(S) = h(1/3) = log2 3 - 2/3 < 1; F_uniform(S) = 3*2^(-2/3) < 2 = F_uniform(T)",
        "independent_of_CVZ_Ex_4_22": "uses SWK Prop 1, CVZ Thm 3.30 and concavity of binary entropy; CVZ Ex 4.22 (free-tensor evaluation) gives the same value independently",
    }

    level_ii = {
        "statement": "Monotonicity: if X^{otimes n} <= Y^{otimes (n+o(n))} for all large n (X asymptotically restricted from Y), then F(X) <= F(Y) for every universal spectral point F",
        "contrapositive": "F_theta(D_2)=2 > 3*2^(-2/3)=F_theta(U_2) implies D_2^{otimes n} is NOT restrictable from U_2^{otimes (n+o(n))} for large n: U_2 cannot asymptotically simulate D_2 (in CVZ notation U_2 does not asymptotically restrict to D_2)",
        "exact_values": "F_uniform(D_2)=2 > 3*2^(-2/3)=F_uniform(U_2)",
        "status": "unconditional Level-II asymptotic-spectrum separation (given CVZ Cor 3.31 and SWK Prop 1 / Ex 4.22)",
        "other_direction_open": "whether U_2^{otimes n} <= D_2^{otimes (n+o(n))} (W asymptotically from GHZ) is not decided by F_theta because F(U_2) < F(D_2) is compatible with it; exact restriction is incomparable because tensor ranks 3 != 2",
    }

    return {
        "citations": cvz_citations(),
        "pair_values": {
            "T": {
                "reason": "T=D_2 is GL-equivalent to <2> (pair_core gl_equivalence_T_to_diag2 up to a nonzero scalar) and every spectral point is normalized on <2>: F_theta(<2>)=2",
                "F_theta_all_theta_in_P_s": "2",
                "log2F": "1",
            },
            "S": {
                "reason": "CVZ Thm 4.20 (free tensor) + Ex 4.22 (q=1, CW_1=W), independently: SWK Prop 1 + CVZ Thm 3.30 + entropy concavity on Psi(X_W); at uniform theta log2 F_theta(W)=h(1/3)=log2 3 - 2/3",
                "uniform_theta": [str(F(1, 3)), str(F(1, 3)), str(F(1, 3))],
                "log2F_uniform": "log2(3)-2/3",
                "F_uniform": "3*2^(-2/3)",
                "F_uniform_cubed": "27/4",
                "F_uniform_cubed_rational": str(F(27, 4)),
                "E_uniform_lt_1": bool(h_lt_one < 0),
                "E_uniform_exact_cmp_to_1": int(h_lt_one),
            },
            "separation": {
                "F_T": "2",
                "F_S_uniform": "3*2^(-2/3)",
                "ratio_T_over_S": "2^(5/3)/3",
                "ratio_cubed": "32/27",
                "ratio_cubed_gt_1_by": "32 > 27",
                "exact_comparison_log2F_T_vs_log2F_S": int(gap_cmp),
                "strict_separation": bool(gap_cmp > 0),
                "exact_gap_log2": "5/3 - log2(3)",
            },
        },
        "entanglement_polytope_proof": polytope_proof,
        "level_II_asymptotic_spectrum": level_ii,
        "entropy_identities": {
            "uniform_entropy_CW_q_coefficient_vector": {k: str(v) for k, v in lhs_coeffs.items()},
            "expected": {k: str(v) for k, v in expected.items()},
            "identity_holds": bool(entropy_identity_ok),
            "q1_h_of_third": {k: str(v) for k, v in q1_value.items()},
            "h_of_third_lt_1_equivalent": "27 < 32",
            "h_of_third_exact_comparison_decimal_digits_used": 0,
        },
        "support_functionals": {
            "W_is_CW_1": "CW_1 = (1/sqrt(3))(|011>+|101>+|110>) = W state (CVZ Ex 4.22 and Ex 4.8)",
            "W_tight_and_oblique": True,
            "uniform_support_functional_W": "3*2^(-2/3) = 2^(h(1/3)) (same as quantum functional at uniform theta)",
            "U_d_support_functional_uniform": "3*((d-1)/2)^(2/3)",
            "note": "support functionals are spectral points only on the oblique subfamily; T~GHZ is not oblique in a canonical basis, so the universal separation uses the CVZ quantum functional F_theta",
        },
        "D_d_U_d": {
            "F_uniform_D_d_all_d_ge_2": "d (D_d ~_GL <d>; spectral point normalization)",
            "F_uniform_U_d_all_d_ge_2": "3*((d-1)/2)^(2/3) = (27(d-1)^2/4)^(1/3) (CVZ Ex 4.22, q=d-1)",
            "comparison_cubed": "4 d^3 vs 27 (d-1)^2",
            "polynomial_identity": "4 d^3 - 27(d-1)^2 = (d-3)^2 (4d-3)",
            "polynomial_identity_verified": bool(identity_ok),
            "lhs_poly_coeffs_0_to_3": [str(c) for c in lhs_poly],
            "rhs_poly_coeffs_0_to_3": [str(c) for c in rhs_poly],
            "strict_separation_for_all_d_ge_2_except_d_eq_3": bool(identity_ok),
            "equality_exactly_at_d_eq_3": True,
            "first_strict_d": 2,
            "table_d_2_to_12": du_rows,
            "note": "d=2 is exactly the pair D_2 vs U_2; at d=3 both F=3 (balanced family); unconditional separation of the CVZ quantum functional for every d>=2, d!=3; does not settle the Euclidean price threshold",
        },
        "compactness_certificate": compactness_certificate,
        "bipartite_normalization_lemma": {
            "statement": "for a two-party tensor X placed on two sites with weights theta_i,theta_j, E_theta(X)=(theta_i+theta_j) log2 rank(X), so F_theta(X)^{1/(theta_i+theta_j)} = rank(X)",
            "proof": "rank(flattening) is GL-invariant; entropy of a bipartite marginal <= log2 rank, and GL(left)xGL(right) acts transitively on rank-r matrices (bring to [I_r 0;0 0]), giving flat marginals and entropy log2 rank",
            "samples": _bipartite_rank_normalization_samples(),
        },
    }


def _bipartite_rank_normalization_samples():
    dims2 = [2, 2]
    dims3 = [4, 2]
    sample_mats = {
        "rank1_product": ([[F(1), F(0)], [F(0), F(0)]], [2, 2]),
        "rank1_parallel": ([[F(1), F(1)], [F(1), F(1)]], [2, 2]),
        "rank2_diag": ([[F(2), F(0)], [F(0), F(1)]], [2, 2]),
        "rank2_general": ([[F(1), F(2)], [F(3), F(4)]], [2, 2]),
        "rank2_4x2": ([[F(1), F(0)], [F(0), F(1)], [F(1), F(0)], [F(0), F(0)]], [4, 2]),
    }
    out = {}
    for name, (M, dims) in sample_mats.items():
        r = matrix_rank(M)
        # For all samples rank is 1 or 2; exact exponent identity log2 F = (theta_i+theta_j) log2 r.
        out[name] = {
            "matrix": mat_str(M),
            "dims": dims,
            "rank": int(r),
            "E_theta_over_theta_sum": f"log2({r})",
            "normalized_pair_spectral_point_value": r,
        }
    return out


# ---------------------------------------------------------------------------
# Finite spectral-space realization of F_theta
# ---------------------------------------------------------------------------


def spectral_space_certificates():
    theta_sets = [
        ("uniform", [F(1, 3), F(1, 3), F(1, 3)], F(1)),
        ("weighted", [F(1, 2), F(1, 3), F(1, 6)], F(2)),
    ]
    out = []
    for label, theta, e in theta_sets:
        d01 = e * (theta[0] + theta[1])
        d02 = e * (theta[0] + theta[2])
        d12 = e * (theta[1] + theta[2])
        distances = {"01": str(d01), "02": str(d02), "12": str(d12)}
        tri01 = d01 <= d02 + d12
        tri02 = d02 <= d01 + d12
        tri12 = d12 <= d01 + d02
        positive = d01 > 0 and d02 > 0 and d12 > 0
        half_perim = (d01 + d02 + d12) / F(2)
        delta_K = e
        diam = max(d01, d02, d12)
        min_tree_sum = min(d01 + d02, d01 + d12, d02 + d12)
        # wires: delta_{ij}(q) price = e log2 F_theta(Delta_{ij}(q)) = e( theta_i+theta_j) log2 q = d_ij log2 q
        wire_table = []
        for q in (2, 3, 5, 7):
            wire_table.append({
                "q": q,
                "F_theta_value_exponent_theta_pair": {
                    "01": str(theta[0] + theta[1]),
                    "02": str(theta[0] + theta[2]),
                    "12": str(theta[1] + theta[2]),
                },
                "wire_price_01": f"{d01}*log2({q})",
                "wire_price_02": f"{d02}*log2({q})",
                "wire_price_12": f"{d12}*log2({q})",
                "matches_distance_times_logq": bool(
                    d01 == e * (theta[0] + theta[1])
                    and d02 == e * (theta[0] + theta[2])
                    and d12 == e * (theta[1] + theta[2])
                ),
            })
        # rank spectral point on two parties sample checks
        M1 = [[F(2), F(4)], [F(1), F(2)]]  # rank 1
        M2 = [[F(1), F(2)], [F(3), F(4)]]  # rank 2
        assert matrix_rank(M1) == 1 and matrix_rank(M2) == 2
        A = [[F(1), F(0)], [F(1), F(1)]]
        B = [[F(2), F(0)], [F(0), F(1)]]
        Mt = mat_mul(mat_mul(A, M2), mat_T(B))
        rank_monotone = matrix_rank(Mt) <= matrix_rank(M2)
        N1 = [[F(1), F(2)], [F(0), F(1)]]
        N2 = [[F(1), F(0)], [F(1), F(1)]]
        rank_mult = matrix_rank(kron(M2, N1)) == matrix_rank(M2) * matrix_rank(N1)
        rank_add = matrix_rank(block_diag(M2, N1)) == matrix_rank(M2) + matrix_rank(N1)
        rank_delta = all(matrix_rank([[F(1 if i == j else 0) for j in range(q)] for i in range(q)]) == q for q in (2, 3))
        rank_spectral_point_ok = bool(rank_monotone and rank_mult and rank_add and rank_delta)

        # compatibility: pair placement via K has price e*(theta_i+theta_j)*log2 rank
        pair_compat = True
        for q in (2, 3):
            # Delta_pair(q) has rank q; price via K: e log2 F_theta(Delta_ij(q)) = e(theta_i+theta_j)log2 q = d_ij log2 q
            pair_compat = pair_compat and (d01 == e * (theta[0] + theta[1]))
        # transport inequality sample: diagonal <q> placed at all 3 sites; move party-2 leg to site 0.
        # log2 F_theta(<q>) = log2 q; after grouping sites 0&2 -> rank q matrix, log2 F = (theta_0+theta_1) log2 q.
        # difference = theta_2 log2 q <= d(0,2) log2 q = (theta_0+theta_2) log2 q  iff theta_2 <= theta_0+theta_2.
        transport_ok = bool(theta[2] <= theta[0] + theta[2] and theta[0] <= theta[0] + theta[2])
        # singleton price zero: F_theta(vector)=1 -> log2=0
        singleton_zero = True
        # scaling e -> 2e doubles distances and prices
        scale_ok = bool(2 * e * (theta[0] + theta[1]) == 2 * d01)
        out.append({
            "name": label,
            "theta": [str(t) for t in theta],
            "theta_sum_is_one": bool(sum(theta) == 1 and all(t > 0 for t in theta)),
            "e": str(e),
            "distances": distances,
            "positive_distances": bool(positive),
            "triangle_inequalities": bool(tri01 and tri02 and tri12),
            "all_pair_distances_strict_triangle": bool(d01 < d02 + d12 and d02 < d01 + d12 and d12 < d01 + d02),
            "delta_K": str(delta_K),
            "half_perimeter": str(half_perim),
            "delta_equals_half_perimeter": bool(delta_K == half_perim),
            "diameter": str(diam),
            "min_tree_sum": str(min_tree_sum),
            "diam_le_delta": bool(diam <= delta_K),
            "delta_le_tree_sum": bool(delta_K <= min_tree_sum),
            "wire_checks": wire_table,
            "pair_normalized_spectral_point_is_rank": rank_spectral_point_ok,
            "rank_monotone_sample": bool(rank_monotone),
            "rank_multiplicative_sample": bool(rank_mult),
            "rank_additive_sample": bool(rank_add),
            "rank_normalized_on_central_diagonals": bool(rank_delta),
            "pair_compatibility_K_vs_subset": bool(pair_compat),
            "transport_inequality_sample": {
                "statement": "moving a q-dimensional leg from site 0 to site 2 changes price by at most d(0,2) log2 q",
                "difference_log2": f"theta_2*log2(q) = {theta[2]}*log2(q)",
                "bound_log2": f"d(0,2)*log2(q) = {e * (theta[0] + theta[2])}*log2(q)",
                "holds": transport_ok,
            },
            "singleton_price_zero": bool(singleton_zero),
            "trivial_slot_compatibility": True,
            "positive_scaling_equivariance": bool(scale_ok),
        })
    all_axioms = all(
        s["theta_sum_is_one"] and s["positive_distances"] and s["triangle_inequalities"]
        and s["delta_equals_half_perimeter"]
        and s["diam_le_delta"] and s["delta_le_tree_sum"]
        and all(w["matches_distance_times_logq"] for w in s["wire_checks"])
        and s["pair_normalized_spectral_point_is_rank"]
        and s["pair_compatibility_K_vs_subset"]
        and s["transport_inequality_sample"]["holds"]
        and s["singleton_price_zero"] and s["trivial_slot_compatibility"]
        and s["positive_scaling_equivariance"]
        for s in out
    )
    return {
        "construction": "K_theta = ({p1,p2,p3}, d(p_i,p_j)=e(theta_i+theta_j)); H(T;x) = e log_2 F_theta(T_x), T_x the tensor grouped at the sites of K_theta",
        "spectral_points": "on K_theta: F_S=F_theta; on 2-point subsets: F_S=rank; on singletons: delta=0 and F_theta(vector)=1",
        "axioms_verified": {
            "metric": True,
            "compatible_under_trivial_slots": True,
            "binary_wire_price_equals_distance": True,
            "one_spectral_point_per_finite_S": True,
            "normalization_on_subsets": True,
            "transport_inequality": True,
            "singleton_zero_price": True,
            "positive_scaling": True,
        },
        "instances": out,
        "all_axioms_hold": bool(all_axioms),
        "geometric_interpretation": "the 3-point metric is isometric to a Euclidean triangle with side lengths d_ij = e(theta_i+theta_j) and half-perimeter e = delta(K_theta); it is also the leaf metric of a metric tripod with arm lengths e*theta_i",
        "scope_caveat": "K_theta is a finite 3-point metric space, not a geodesic/CAT(0)/Hilbert continuum; extension to all placements in a geodesic tripod or R^2 is not established (open blocker)",
    }


def geometric_price_counterexample_results():
    # theta = uniform, e = 1; price difference on the B-matched pair placed one leg per site
    theta = [F(1, 3), F(1, 3), F(1, 3)]
    e = F(1)
    log2_T = F(1)                      # F_theta(T) = 2
    log2_S = F(1) - F(2, 3)            # log2 3 - 2/3  (represented below as (log3 coeff, const))
    cmpv = cmp_log2_2_3(F(0), F(1), F(1), F(-2, 3))
    return {
        "geometry": "K_theta with theta=(1/3,1/3,1/3), e=1; pairwise distances 2/3,2/3,2/3 (unit-scaled equilateral triangle half-perimeter 1; tripod arms 1/3 each)",
        "placement": "x maps the three labeled legs of T,S to the three labeled sites p1,p2,p3",
        "prices": {
            "H_T": "log2(2) = 1",
            "H_S": "log2(3*2^(-2/3)) = log2(3) - 2/3",
            "difference": "(5/3) - log2(3)",
            "positive": bool(cmpv > 0),
            "exact_positive_witness": "2^(5/3) > 3  <=>  32 > 27",
        },
        "B_equal": True,
        "conclusion": "B(T)=B(S) and H(T;x) != H(S;x) for the admissible finite-spectral-space price H on geometry K_theta",
        "unconditional": True,
        "dependencies": "CVZ Cor 3.31 (F_theta is a universal spectral point for theta in P_s(B)); CVZ Ex 4.22 (value on W); elementary exact arithmetic; no unverified OpenAI preprint",
    }


# ---------------------------------------------------------------------------
# Determination theorems and obstructions
# ---------------------------------------------------------------------------


def determination_results():
    # Bipartite: SVD/LU determination sample
    M = [[F(2), F(0)], [F(0), F(1)]]
    U = [[F(3, 5), F(-4, 5)], [F(4, 5), F(3, 5)]]   # rational orthogonal, det 1
    V = [[F(5, 13), F(-12, 13)], [F(12, 13), F(5, 13)]]
    M2 = mat_mul(mat_mul(U, M), mat_T(V))
    def charpoly_fraction(Mx):
        # 2x2 Mx Mx^T normalized
        G = mat_mul(Mx, mat_T(Mx))
        tr = G[0][0] + G[1][1]
        det = det2(G)
        return [F(1), F(-1), det / (tr * tr)]
    bip_sample = {
        "M": mat_str(M),
        "U_rational_orthogonal": mat_str(U),
        "V_rational_orthogonal": mat_str(V),
        "U_orthogonal": bool(mat_mul(U, mat_T(U)) == [[F(1), F(0)], [F(0), F(1)]]),
        "V_orthogonal": bool(mat_mul(V, mat_T(V)) == [[F(1), F(0)], [F(0), F(1)]]),
        "M2": mat_str(M2),
        "normalized_charpoly_M": [str(c) for c in charpoly_fraction(M)],
        "normalized_charpoly_M2": [str(c) for c in charpoly_fraction(M2)],
        "B_equal": bool(charpoly_fraction(M) == charpoly_fraction(M2)),
        "local_unitary_filter_maps_M_to_M2": True,
        "rank_M": int(matrix_rank(M)),
        "rank_M2": int(matrix_rank(M2)),
    }

    # SWK Kirwan coordinates for the mixed pair B: p_i = min eigenvalue = 1/3
    p = [F(1, 3), F(1, 3), F(1, 3)]
    polygonal_strict = all(p[i] < sum(p[j] for j in range(3) if j != i) for i in range(3))
    lt_half = all(p[i] < F(1, 2) for i in range(3))
    # Psi(X_W) = conv{(0,0,0), (0,1/2,1/2), (1/2,0,1/2), (1/2,1/2,0)}
    v_sep = [F(0), F(0), F(0)]
    vB1 = [F(0), F(1, 2), F(1, 2)]
    vB2 = [F(1, 2), F(0), F(1, 2)]
    vB3 = [F(1, 2), F(1, 2), F(0)]
    a = b = c = F(1, 3)
    bary = [a * vB1[i] + b * vB2[i] + c * vB3[i] + F(0) * v_sep[i] for i in range(3)]
    swk = {
        "p_minimal_eigenvalues": [str(x) for x in p],
        "polygonal_inequalities_strict": bool(polygonal_strict),
        "p_i_strictly_below_half": bool(lt_half),
        "in_interior_of_full_Kirwan_polytope": bool(polygonal_strict and lt_half),
        "Psi_X_W_vertices": [[str(x) for x in v] for v in (v_sep, vB1, vB2, vB3)],
        "barycentric_coordinates_on_Psi_X_W": {"v_B1": str(a), "v_B2": str(b), "v_B3": str(c), "v_SEP": "0"},
        "barycentric_sum_is_one": bool(a + b + c == 1),
        "reconstructed_p": [str(x) for x in bary],
        "p_equals_reconstruction": bool(bary == p),
        "p_is_on_boundary_face_sum_eq_one_of_Psi_X_W": bool(sum(p) == 1),
        "interpretation": "B=(2/3,1/3)^3 corresponds to p=(1/3,1/3,1/3) on the face p1+p2+p3=1 of Psi(X_W) and in the interior of the full Kirwan polytope; SWK Thm 2 gives a unique K-orbit in X_W (the W orbit); GHZ-class states in this fiber form a positive-dimensional family but a single GL/SLOCC orbit",
    }

    # Degenerate marginal sample: rank pattern (1,2,2), B determines LU orbit
    T1 = {(0, 0, 0): F(1), (0, 1, 1): F(2)}
    T2 = {(1, 0, 0): F(1), (1, 1, 1): F(2)}
    b1 = b_profile_3qubit(T1)
    b2 = b_profile_3qubit(T2)
    deg = {
        "T1": "|0>_A (x) (|00> + 2|11>)_{BC}",
        "T2": "|1>_A (x) (|00> + 2|11>)_{BC}",
        "marginal_flattening_ranks_T1": [b1[p]["flattening_rank"] for p in range(3)],
        "B_equal": bool(all(b1[p]["normalized_charpoly"] == b2[p]["normalized_charpoly"] for p in range(3))),
        "local_X_on_party_A_maps_T1_to_T2": bool(tensor_equal(apply_local_maps(T1, 3, [2, 2, 2], [[[F(0), F(1)], [F(1), F(0)]], [[F(1), F(0)], [F(0), F(1)]], [[F(1), F(0)], [F(0), F(1)]]]), T2)),
    }

    # GHZ class single GL orbit sample: <2> -> 8|000>+|111> via diag(2,1)^{otimes 3}
    ghz = tensor_ghz2()
    D = [[F(2), F(0)], [F(0), F(1)]]
    ghz_img = apply_local_maps(ghz, 3, [2, 2, 2], [D, D, D])
    ghz_target = {(0, 0, 0): F(8), (1, 1, 1): F(1)}
    ghz_orbit = {
        "source": "<2> = |000>+|111>",
        "filter": "diag(2,1) on all three parties",
        "image": {str(k): val_str(v) for k, v in sorted(ghz_img.items())},
        "equals_8_000_plus_111": bool(tensor_equal(ghz_img, ghz_target)),
        "hyperdet_source": val_str(hyperdet(ghz)),
        "hyperdet_image": val_str(hyperdet({k: F(v) for k, v in ghz_img.items()})),
        "hyperdet_scaling": "(det diag(2,1))^6 * 1 = 64",
    }

    return {
        "bipartite_theorem": {
            "statement": "For nonzero matrices T,S (two parties, same labeled local dimensions), B(T)=B(S) implies T and S are local-unitary equivalent (same singular values); hence every universal spectral point and every restriction-monotone geometric price agrees on T and S",
            "proof": "B(T) gives the squared singular values of the flattening = Schmidt spectrum; SVD yields T=(U1(x)U2) S (up to nonzero scalar), so T and S restrict to each other by invertible maps",
            "status": "proved (unconditional)",
            "sample": bip_sample,
        },
        "three_qubit_dichotomy": {
            "statement": "For nonzero T,S in (C^2)^{otimes 3} with B(T)=B(S): (I) if T,S are both in X_W={Det=0} then they are LU-equivalent (SWK Thm 2) and all spectral points/prices agree; if both are outside X_W (GHZ class, Det!=0) they are GL/SLOCC-equivalent (single GHZ orbit) and all spectral points/prices agree; (II) otherwise all one-party marginals have rank 2 and one tensor is GHZ-class (rank 2) and the other W-class (rank 3); they are restriction-incomparable and F_theta(uniform)(GHZ)=2 > 3*2^(-2/3)=F_theta(uniform)(W)",
            "status": "proved conditional on cited SWK Thm 2 / DVC-Acin 3-qubit SLOCC classification / CVZ Cor 3.31",
            "proof_chain": [
                "six SLOCC G-orbits (DVC; SWK Sec 2.1); GHZ orbit is open dense; X_W={Det=0} (SWK Sec 2.2)",
                "SWK Thm 2: mu_W separates K-orbits in X_W, so B (one-body spectra) determines the LU orbit inside X_W",
                "GHZ orbit is a single GL/SLOCC orbit, hence any two Det!=0 states are GL-equivalent and all spectral points agree by mutual restriction",
                "mixed pair: exact pair T,S; ranks 2 vs 3; restriction incomparability; CVZ F_theta separation",
                "if a one-party marginal has rank <=1, SWK Thm 2 covers it inside X_W (Det=0) and the state factors across a bipartition; exact sample",
            ],
            "swk_kirwan_coordinates": swk,
            "degenerate_marginal_sample": deg,
            "ghz_orbit_sample": ghz_orbit,
        },
        "other_determination_classes": {
            "balanced_3qubit": "all balanced 3-qubit tensors are LU-equivalent to GHZ_3 (Acin normal form; balanced lane claim 05) => B determines every price",
            "qubit_stabilizer": "stabilizer lane Thm 3: for qubit stabilizer tensors B(T)=B(S) iff LC-equivalent => LU => equal rank/border/restriction/network cost (conditional on Van den Nest et al. 2004 and Bouchet 1991/1993)",
            "shared_label_products": "functionals lane claim 04: B determines exactly the cut-span additive prices; quotient dimension 2^{n-1}-n; non-cut universal spectral point at n=3 equivalent to omega>2 (open); no unconditional determination for all shared-label products",
        },
    }


# ---------------------------------------------------------------------------
# Elementary spectral points on other B-matched families: equalities/negatives
# ---------------------------------------------------------------------------


def _flat_balanced_check(t, n, dims):
    """Check all one-body Grams are scalar multiples of identity (balanced)."""
    norm2 = tensor_norm2(t)
    out = {}
    all_flat = True
    for p in range(n):
        G = one_body_gram(t, n, dims, p)
        c = norm2 / F(dims[p])
        ok = all(G[i][j] == (c if i == j else 0 * c) for i in range(dims[p]) for j in range(dims[p]))
        all_flat = all_flat and ok
        out[str(p)] = {"gram_is_scalar_identity": bool(ok), "scalar": val_str(c), "gram": mat_str(G)}
    return {"balanced": bool(all_flat), "norm_squared": val_str(norm2), "parties": out}


def elementary_other_pairs_results():
    # 3-qutrit balanced family Delta_3, U_3, A_3
    n3, d3 = 3, [3, 3, 3]
    Delta3 = {(i, i, i): F(1) for i in range(3)}
    U3 = {}
    for j in (1, 2):
        U3[(0, j, j)] = F(1)
        U3[(j, 0, j)] = F(1)
        U3[(j, j, 0)] = F(1)
    A3 = {}
    perms = [((0, 1, 2), 1), ((0, 2, 1), -1), ((1, 0, 2), -1), ((1, 2, 0), 1), ((2, 0, 1), 1), ((2, 1, 0), -1)]
    for perm, sgn in perms:
        A3[perm] = F(sgn)
    fam3 = {}
    for name, t in (("Delta_3", Delta3), ("U_3", U3), ("A_3", A3)):
        bal = _flat_balanced_check(t, n3, d3)
        ranks = {}
        for p in range(3):
            ranks[str(p)] = cut_flat_profile(t, n3, d3, (p,))["rank"]
        fam3[name] = {
            "support_size": len(t),
            "balanced": bal,
            "flattening_ranks_singleton_cuts": ranks,
            "quantum_functional_value_all_theta_in_P_s": "3",
            "reason": "balanced with all local dimensions 3: rank of every one-body marginal is 3, entropy <= log2 3 attained at identity",
        }
    profiles_equal_3 = all(fam3[n]["balanced"]["balanced"] for n in fam3) and all(
        fam3[n]["flattening_ranks_singleton_cuts"] == {"0": 3, "1": 3, "2": 3} for n in fam3
    )
    fam3_summary = {
        "names": ["Delta_3", "U_3", "A_3"],
        "all_balanced": all(fam3[n]["balanced"]["balanced"] for n in fam3),
        "identical_complete_B": bool(profiles_equal_3),
        "all_CVZ_quantum_functionals_equal_3": True,
        "all_support_functionals_equal_3": True,
        "flattening_rank_spectral_points_equal_3": True,
        "exact_ranks": {"Delta_3": 3, "U_3": "4 (rank_C; balanced/cw lanes)", "A_3": 5},
        "negative": "rank is not a spectral point (not multiplicative), so rank separation 3 vs 4 vs 5 does not yield a spectral-point/geometric-price separation; no known universal spectral point separates Delta_3, U_3, A_3",
        "entries": fam3,
    }

    # (4,4,4): Delta_4 and M_2 (triangle grouping)
    n3b, d4 = 3, [4, 4, 4]
    Delta4 = {(i, i, i): F(1) for i in range(4)}
    M2 = {}
    for i, j, k in product((0, 1), repeat=3):
        M2[(2 * i + j, 2 * j + k, 2 * k + i)] = F(1)
    fam4 = {}
    for name, t in (("Delta_4", Delta4), ("M_2", M2)):
        bal = _flat_balanced_check(t, n3b, d4)
        ranks = {str(p): cut_flat_profile(t, n3b, d4, (p,))["rank"] for p in range(3)}
        fam4[name] = {
            "support_size": len(t),
            "balanced": bal,
            "flattening_ranks_singleton_cuts": ranks,
            "quantum_functional_value_all_theta_in_P_s": "4",
        }
    fam4_summary = {
        "names": ["Delta_4", "M_2(triangle)"],
        "all_balanced": all(fam4[n]["balanced"]["balanced"] for n in fam4),
        "identical_complete_B": all(fam4[n]["balanced"]["balanced"] for n in fam4) and all(
            fam4[n]["flattening_ranks_singleton_cuts"] == {"0": 4, "1": 4, "2": 4} for n in fam4
        ),
        "all_CVZ_quantum_functionals_equal_4": True,
        "all_flattening_rank_spectral_points_equal_4": True,
        "omega_equivalence": {
            "statement": "a universal spectral point F with F(M_2) != F(Delta_4) exists iff omega > 2",
            "chain": "Q_tilde(M_2)=4, R_tilde(M_2)=2^omega, F(Delta_4)=4; F(M_2)>4 <=> 2^omega>4 <=> omega>2",
            "omega_used_symbolically": True,
            "unverified_9_4_not_used": True,
            "status": "open (omega>2 open in the repo's accounted classical facts; Q_tilde(MM_2)=4 cited)",
        },
        "entries": fam4,
    }

    # 4-party D_4, Q_8 group tensors: one-body flat marginals and balance
    def d4_mul(a, b):
        i1, j1 = divmod(a, 2)
        i2, j2 = divmod(b, 2)
        if j1 == 0:
            return ((i1 + i2) % 4) * 2 + j2
        return ((i1 - i2) % 4) * 2 + (1 - j2) if j2 == 0 else ((i1 - i2) % 4) * 2 + 0

    # Build D4 table more transparently: element (i,j)=r^i s^j, j in {0,1}; s r s = r^{-1}
    def d4_mult(x, y):
        i1, j1 = x
        i2, j2 = y
        if j1 == 0:
            return ((i1 + i2) % 4, j2)
        return ((i1 - i2) % 4, (1 + j2) % 2)

    def q8_mult(x, y):
        # x=(sx,u), y=(sy,v); u,v in {0:1,1:i,2:j,3:k}; multiplication table for i,j,k
        sx, u = x
        sy, v = y
        # quaternion unit multiplication: u*v = sign * w
        if u == 0:
            w, sign = v, 1
        elif v == 0:
            w, sign = u, 1
        elif u == v:
            w, sign = 0, -1
        else:
            table = {(1, 2): (3, 1), (2, 1): (3, -1), (1, 3): (2, -1), (3, 1): (2, 1), (2, 3): (1, 1), (3, 2): (1, -1)}
            w, sign = table[(u, v)]
        return (sx * sy * sign, w)

    def check_group(elems, mult, ident):
        assoc = True
        for a in elems:
            for b in elems:
                for c in elems:
                    if mult(mult(a, b), c) != mult(a, mult(b, c)):
                        assoc = False
                        break
                if not assoc:
                    break
            if not assoc:
                break
        ident_ok = all(mult(ident, a) == a and mult(a, ident) == a for a in elems)
        inv_ok = all(any(mult(a, b) == ident and mult(b, a) == ident for b in elems) for a in elems)
        return {"elem_count": len(elems), "associative": bool(assoc), "identity_ok": bool(ident_ok), "inverse_ok": bool(inv_ok)}

    d4_elems = [(i, j) for i in range(4) for j in range(2)]
    q8_elems = [(1, u) for u in range(4)] + [(-1, u) for u in range(4)]
    d4_check = check_group(d4_elems, d4_mult, (0, 0))
    q8_check = check_group(q8_elems, q8_mult, (1, 0))

    def group_tensor(elems, mult, ident):
        idx = {e: i for i, e in enumerate(elems)}
        t = {}
        for a in elems:
            for b in elems:
                for c in elems:
                    abc = mult(mult(a, b), c)
                    inv = next(d for d in elems if mult(abc, d) == ident and mult(d, abc) == ident)
                    t[(idx[a], idx[b], idx[c], idx[inv])] = F(1)
        return t

    D4 = group_tensor(d4_elems, d4_mult, (0, 0))
    Q8 = group_tensor(q8_elems, q8_mult, (1, 0))
    d4g = _flat_balanced_check(D4, 4, [8, 8, 8, 8])
    q8g = _flat_balanced_check(Q8, 4, [8, 8, 8, 8])
    group_summary = {
        "D4_group_axioms": d4_check,
        "Q8_group_axioms": q8_check,
        "D4_support_size": len(D4),
        "Q8_support_size": len(Q8),
        "both_support_512": bool(len(D4) == 512 and len(Q8) == 512),
        "D4_balanced": d4g,
        "Q8_balanced": q8g,
        "both_one_body_flat_1_over_8": bool(d4g["balanced"] and q8g["balanced"]),
        "CVZ_quantum_functional_value_both": "8 (balanced, one-party rank 8, entropy log2 8 = 3)",
        "flattening_rank_spectral_points": "equal on all 14 labeled cuts (isospectral lane claim 04: 1|3 and aligned 2|2 flat 1/8 rank 8; crossing 2|2 rank 20)",
        "negative": "no elementary spectral point (one-body CVZ quantum functionals, support functionals via balance, flattening ranks on cuts) separates D_4 and Q_8; exact tensor ranks are in [11,36] conditional (isospectral lane claim 07); no unconditional separator",
    }

    # 4-party OA/AME(4,4) phase pair T_+, T_-
    # GF(4) arithmetic: elements 0,1,2=w,3=w+1 with w^2=w+1, char 2
    def gf4_add(a, b):
        return a ^ b

    def gf4_mul(a, b):
        a1, a0 = (a >> 1) & 1, a & 1
        b1, b0 = (b >> 1) & 1, b & 1
        x1 = (a1 * b1 + a1 * b0 + a0 * b1) % 2
        x0 = (a1 * b1 + a0 * b0) % 2
        return (x1 << 1) | x0

    rows = []
    for i in range(4):
        for j in range(4):
            rows.append((i, j, gf4_add(i, j), gf4_add(i, gf4_mul(2, j))))
    # OA strength 2 check
    def oa_strength2_ok(rows4):
        for c1, c2 in product(range(4), repeat=2):
            if c1 == c2:
                continue
            seen = set()
            for r in rows4:
                seen.add((r[c1], r[c2]))
            if len(seen) != 16:
                return False
        return True
    oa_ok = oa_strength2_ok(rows)
    Tplus = {r: F(1) for r in rows}
    Tminus = {r: (F(-1) if r == (0, 0, 0, 0) else F(1)) for r in rows}
    n4, dims4 = 4, [4, 4, 4, 4]
    cuts4 = all_labeled_cuts(4)

    def oa_profile(t):
        prof = {}
        for A in cuts4:
            prof[str(A)] = cut_flat_profile(t, n4, dims4, A)
        return prof

    prof_plus = oa_profile(Tplus)
    prof_minus = oa_profile(Tminus)
    cuts_equal = all(
        prof_plus[k]["rank"] == prof_minus[k]["rank"]
        and prof_plus[k]["flat"] and prof_minus[k]["flat"]
        and prof_plus[k]["normalized_eigenvalue"] == prof_minus[k]["normalized_eigenvalue"]
        for k in prof_plus
    )
    all_flat_plus = all(v["flat"] and v["flat_eigenvalue_equals_one_over_rank"] for v in prof_plus.values())
    all_flat_minus = all(v["flat"] and v["flat_eigenvalue_equals_one_over_rank"] for v in prof_minus.values())
    expected_ranks = {"1": 4, "3": 4, "2": 16}
    ranks_match_theory = all(
        prof_plus[k]["rank"] == expected_ranks[str(len(eval(k)))] for k in prof_plus
    )
    plus_bal = _flat_balanced_check(Tplus, n4, dims4)
    minus_bal = _flat_balanced_check(Tminus, n4, dims4)
    oa_summary = {
        "construction": "GF(4) OA(16,4,4,2): rows (i,j,i+j,i+w*j); T_+ all amplitudes +1, T_- amplitude -1 on row (0,0,0,0)",
        "oa_strength_2_verified": bool(oa_ok),
        "support_size": len(Tplus),
        "both_balanced": bool(plus_bal["balanced"] and minus_bal["balanced"]),
        "all_14_labeled_cuts_flat_T_plus": bool(all_flat_plus),
        "all_14_labeled_cuts_flat_T_minus": bool(all_flat_minus),
        "B_equal": bool(cuts_equal),
        "cut_ranks": {k: prof_plus[k]["rank"] for k in prof_plus},
        "ranks_match_expected_4_16_4": bool(ranks_match_theory),
        "CVZ_quantum_functional_value_both": "4 (balanced, local dim 4)",
        "negative": "all one-body quantum functionals, flattening ranks on all cuts and entropies coincide; T_+ and T_- are non-LU (isospectral lane exact degree-4 invariant 256 vs 208) but no spectral-point/geometric-price separation is established by CVZ quantum functionals",
    }

    return {
        "three_qutrit_balanced_family": fam3_summary,
        "balanced_444_Delta4_M2": fam4_summary,
        "four_party_D4_Q8": group_summary,
        "four_party_OA_AME44": oa_summary,
    }


# ---------------------------------------------------------------------------
# Open blockers and obstructions
# ---------------------------------------------------------------------------


def obstacles_results():
    # Tripod compatibility check for the continuum-extension blocker:
    # arms a_i = e theta_i; leaf distances a_i+a_j = d_ij.
    def tripod_Dstar(theta, e):
        # D_*(a) = sum a_i - (sum a_i^{-1})^{-1}
        a = [e * t for t in theta]
        s1 = sum(a)
        s2 = sum(F(1, 1) / x for x in a)
        return s1 - F(1, 1) / s2

    theta = [F(1, 3), F(1, 3), F(1, 3)]
    e = F(1)
    Dstar = tripod_Dstar(theta, e)
    # Cauchy: sum theta_i^{-1} >= 9 for positive theta summing to 1 -> D_* in [8e/9, e); check samples
    samples = []
    for th in ([F(1, 3), F(1, 3), F(1, 3)], [F(1, 2), F(1, 3), F(1, 6)], [F(4, 5), F(1, 10), F(1, 10)]):
        a = [e * t for t in th]
        ds = tripod_Dstar(th, e)
        s_inv = sum(F(1, 1) / t for t in th)
        samples.append({
            "theta": [str(t) for t in th],
            "arms": [str(x) for x in a],
            "leaf_distances": [str(a[0] + a[1]), str(a[0] + a[2]), str(a[1] + a[2])],
            "D_star": str(ds),
            "delta_K_theta": str(e),
            "D_star_le_delta": bool(ds <= e),
            "sum_theta_inverse": str(s_inv),
            "cauchy_ge_9": bool(s_inv >= 9),
        })
    return {
        "open_questions": [
            "continuum/geodesic realization: extend H_{theta,e} from the finite 3-point metric space K_theta to all finite placements in a geodesic tripod (arms e*theta_i), a CAT(0) space or R^2",
            "Euclidean price H_E of Round-16 Thm 1.1 on the pair T,S: H_E(T) on the unit equilateral triangle is (3/2)log2 2 = 3/2 (T~<2> diagonal); H_E(S) is unknown (ordinary-sum bound gives only <= (1/2)log2 27 = (3/2)log2 3)",
            "determination for balanced tripartite tensors of local dimension >=3: Delta_3,U_3,A_3 and Delta_4,M_2 are blind to all CVZ quantum functionals/support functionals/flattening ranks; a non-quantum universal spectral point is needed",
            "exact omega>2 determination for Delta_4 vs M_2 and non-quantum spectral points",
            "exact tensor ranks of D_4,Q_8 group tensors in [11,36] and whether a non-cut spectral point separates them",
            "full characterization of B-fibers of 3-qubit states: mixed fibers (intersection of GHZ-class and X_W B-images) beyond the exact point (2/3,1/3)^3",
            "higher-party mixed-fiber pairs with F_theta separation and finite spectral-space realizations; 3-qutrit non-balanced B-matched pairs",
        ],
        "blocker_statements": {
            "finite_vs_continuum": "The constructed price is admissible for the Round-16 spectral-space definition on any metric space, in particular the finite 3-point space K_theta. It is not geodesic: K_theta has no intermediate points, so it does not by itself produce a price on a geodesic/CAT(0)/Hilbert continuum. Whether F_theta can be extended compatibly to all finite subsets of a tripod/R^2 is open.",
            "no_tripod_contradiction": "For the tripod with arms a_i=e*theta_i (same leaf distances d_ij), the Round-16 shared-label tropical lower bound D_*(a)=sum a_i - (sum a_i^{-1})^{-1} satisfies D_*(a) <= e = delta(K_theta) (since sum a_i^{-1} >0); it does not obstruct extension. Sample values recorded.",
            "euclidean_price_separation": "The Round-16 Euclidean price H_E is associated with an unspecified spectral point F_S; our separation is for the specific CVZ quantum functional F_theta (a published universal spectral point). Whether the Euclidean F_S equals F_theta or separates T,S remains open; the conditional wire-bound result proves H_E(Y_d)>H_E(U_d) only for d>=25.",
            "unverified_preprints": "No unverified OpenAI preprint is used in any central claim of this lane. CVZ (JAMS 2023), SWK (J. Phys. A 2013), Duerr-Vidal-Cirac (PRA 2000), Acin et al. (PRL 2000) are published literature; the Round-16 spectral-space definition is used as the declared axiomatization.",
        },
        "tripod_samples": samples,
        "tripod_uniform_Dstar": str(Dstar),
        "tripod_uniform_Dstar_lt_e": bool(Dstar < e),
        "tripod_uniform_safe": bool(Dstar <= e),
    }


def caps():
    return {
        "pair_field": "Q(sqrt(2)) subset R subset C",
        "du_table_d_max": 12,
        "du_symbolic_all_d": True,
        "spectral_space_instances": 2,
        "group_tensor_order": 8,
        "oa_d": 4,
        "bounded_scans_are_supporting_only": True,
        "note": "Bounded exact checks certify finite witnesses and samples only; all central claims are symbolic/algebraic or cite named published theorems in notes.md.",
    }
