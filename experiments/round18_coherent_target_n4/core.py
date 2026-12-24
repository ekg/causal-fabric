"""Exact core arithmetic for Round-18 lane round18_coherent_target_n4.

All central arithmetic is exact: Python ``int``, ``fractions.Fraction`` and
``F_2`` bit labels for group elements and Walsh characters.  No floating
point, no randomness, no wall clock, no third-party library and no sibling
lane import.
"""

from __future__ import annotations

from fractions import Fraction as F


# ---------------------------------------------------------------------------
# Basic exact helpers: bit labels, characters, matrices
# ---------------------------------------------------------------------------

def frac_str(x):
    """Canonical exact string for a Fraction/int (never a float)."""
    if isinstance(x, F):
        return f'{x.numerator}/{x.denominator}' if x.denominator != 1 \
            else str(x.numerator)
    return str(x)


def xor(a, b):
    """Bitwise XOR of nonnegative integer labels (group law of F_2^m)."""
    r = 0
    bit = 1
    while a or b:
        r |= bit * ((a & 1) ^ (b & 1))
        a >>= 1
        b >>= 1
        bit <<= 1
    return r


def popcount(a):
    c = 0
    while a:
        c += a & 1
        a >>= 1
    return c


def chi(p, a):
    """Walsh character chi_p(a) = (-1)^{<p,a>} in {+1,-1}."""
    return -1 if (popcount(p & a) & 1) else 1


def H_matrix(N):
    """Unnormalised Walsh-Hadamard matrix (N = 2^m); H^2 = N I."""
    return [[chi(p, a) for a in range(N)] for p in range(N)]


def transpose(A):
    return [list(row) for row in zip(*A)]


def zeros(rows, cols):
    return [[F(0) for _ in range(cols)] for _ in range(rows)]


def identity(n):
    M = zeros(n, n)
    for i in range(n):
        M[i][i] = F(1)
    return M


def mat_mul(A, B):
    n = len(A)
    k = len(B)
    m = len(B[0])
    out = zeros(n, m)
    for i in range(n):
        Ai = A[i]
        for t in range(k):
            a = Ai[t]
            if a == 0:
                continue
            Bt = B[t]
            oi = out[i]
            for j in range(m):
                b = Bt[j]
                if b != 0:
                    oi[j] += a * b
    return out


def mat_rank_q(M):
    """Exact rank over Q by fraction Gaussian elimination."""
    M = [[F(x) for x in row] for row in M]
    rows = len(M)
    cols = len(M[0]) if rows else 0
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


def kron(A, B):
    ra = len(A)
    ca = len(A[0])
    rb = len(B)
    cb = len(B[0])
    out = zeros(ra * rb, ca * cb)
    for i in range(ra):
        for j in range(ca):
            a = A[i][j]
            if a == 0:
                continue
            for p in range(rb):
                for q in range(cb):
                    b = B[p][q]
                    if b != 0:
                        out[i * rb + p][j * cb + q] += a * b
    return out


def ceil_div(a, b):
    return -(-a // b)


# ---------------------------------------------------------------------------
# Tensors, phases, slices
# ---------------------------------------------------------------------------

def phase(kind, m, a, b):
    """Twist omega(a,b) on G = F_2^{2m}: trivial or Pauli block cocycle."""
    if kind == 'trivial':
        return 1
    w = 1
    for j in range(m):
        a_high = (a >> (2 * j + 1)) & 1
        b_low = (b >> (2 * j)) & 1
        if a_high and b_low:
            w = -w
    return w


def slices(N, kind, m):
    """The N slice matrices S_c with (S_c)[a][b] = omega(a,b) if a^b = c."""
    out = []
    for c in range(N):
        M = [[F(0)] * N for _ in range(N)]
        for a in range(N):
            b = xor(a, c)
            M[a][b] = F(phase(kind, m, a, b))
        out.append(M)
    return out


def selector_map(idxs, N):
    """Monomial (coordinate-selecting) r x N matrix with rows e_{idxs[i]}."""
    M = [[0] * N for _ in idxs]
    for i, j in enumerate(idxs):
        M[i][j] = 1
    return M


def direct_contraction(kind, m, maps, r):
    """Exact 4-party contraction (A0 x A1 x A2 x A3) T_kind^{tensor m}.

    Computes the full coefficient tensor on the support
    {(a,b,a^b,a^b)} of size N^2 (declared cap r <= 6, so r^4 <= 1296
    coefficients).  Returns the diagonal coefficients, the number of
    nonzero off-diagonal entries, and whether the tensor equals <r>_4
    exactly or up to unit-modulus rescaling of the last leg.
    """
    A0, A1, A2, A3 = maps
    N = len(A0[0])
    coeff = {}
    for a in range(N):
        col0 = [F(A0[i][a]) for i in range(r)]
        if not any(col0):
            continue
        for b in range(N):
            c = xor(a, b)
            w = F(phase(kind, m, a, b))
            col1 = [F(A1[i][b]) for i in range(r)]
            col2 = [F(A2[i][c]) for i in range(r)]
            col3 = [F(A3[i][c]) for i in range(r)]
            for i0 in range(r):
                v0 = col0[i0]
                if v0 == 0:
                    continue
                for i1 in range(r):
                    v01 = v0 * col1[i1]
                    if v01 == 0:
                        continue
                    for i2 in range(r):
                        v012 = v01 * col2[i2]
                        if v012 == 0:
                            continue
                        for i3 in range(r):
                            v = w * v012 * col3[i3]
                            if v != 0:
                                key = (i0, i1, i2, i3)
                                coeff[key] = coeff.get(key, F(0)) + v
    coeff = {k: v for k, v in coeff.items() if v != 0}
    diag = [coeff.get((i, i, i, i), F(0)) for i in range(r)]
    offdiag = {k: v for k, v in coeff.items()
               if not (k[0] == k[1] == k[2] == k[3])}
    return {
        'diagonal': diag,
        'diagonal_nonzero_count': sum(1 for v in diag if v != 0),
        'offdiagonal_nonzero': len(offdiag),
        'offdiagonal_entries': {str(k): frac_str(v)
                                for k, v in sorted(offdiag.items())},
        'equals_unit_exactly': (not offdiag
                                and all(v == 1 for v in diag)),
        'absorvable_into_last_leg': (not offdiag
                                     and all(v != 0 for v in diag)),
        'absorvable_unit_modulus': (not offdiag
                                    and all(abs(v) == 1 for v in diag)),
    }


def box_certificate(matching, N):
    """Build the monomial coordinate-box maps from an explicit matching.

    ``matching`` is a list of triples (a_i, b_i, c_i) with a_i ^ b_i = c_i,
    pairwise distinct in each coordinate.  Row i of A_0 selects a_i, of A_1
    selects b_i, of A_2 and A_3 select c_i.
    """
    r = len(matching)
    A0 = [[0] * N for _ in range(r)]
    A1 = [[0] * N for _ in range(r)]
    A2 = [[0] * N for _ in range(r)]
    A3 = [[0] * N for _ in range(r)]
    for i, (a, b, c) in enumerate(matching):
        if xor(a, b) != c:
            raise ValueError('matching triple violates a^b=c')
        A0[i][a] = 1
        A1[i][b] = 1
        A2[i][c] = 1
        A3[i][c] = 1
    return A0, A1, A2, A3


# ---------------------------------------------------------------------------
# Pair-class character certificates (exact rational, T_trivial)
# ---------------------------------------------------------------------------

def build_pair_certificate(N, p_list, pairs):
    """Exact rational character pair-class restriction certificate.

    A_0 = A_1 = P (rows the characters p_list), classes are the disjoint
    pairs ``pairs`` and A_2 carries the exact lambdas solving
    N * sum_{c in C_j} lambda_c chi_{p_q}(c) = delta_{qj}; A_3 has the pair
    indicators.  Requires chi_{p_q}(delta_j) to be independent of q != j.
    """
    r = len(p_list)
    A2 = zeros(r, N)
    A3 = zeros(r, N)
    for j, (u, v) in enumerate(pairs):
        dlt = xor(u, v)
        others = [q for q in range(r) if q != j]
        s = chi(p_list[others[0]], dlt)
        for q in others:
            if chi(p_list[q], dlt) != s:
                raise ValueError(
                    f'pair {j}: delta character not constant on q != j')
        denom = N * (chi(p_list[j], v) - s * chi(p_list[j], u))
        if denom == 0:
            raise ValueError(f'pair {j}: degenerate lambda denominator')
        lam_v = F(1) / F(denom)
        lam_u = -lam_v * s
        A2[j][u] = lam_u
        A2[j][v] = lam_v
        A3[j][u] = F(1)
        A3[j][v] = F(1)
    P = [[F(chi(p, a)) for a in range(N)] for p in p_list]
    return P, [row[:] for row in P], A2, A3


# ---------------------------------------------------------------------------
# Slice-space invariants: d = dim span{x_c}, d' = dim span{w_c}
# ---------------------------------------------------------------------------

def vector_span_rank(vectors):
    if not vectors:
        return 0
    return mat_rank_q(vectors)


def slice_maps(maps, N, kind, m):
    """Compressed slices x_c = A_0 S_c A_1^T and output slices w_c=u_c v_c^T."""
    A0, A1, A2, A3 = maps
    S = slices(N, kind, m)
    r = len(A0)
    A1T = transpose(A1)
    X = [mat_mul(mat_mul(A0, S[c]), A1T) for c in range(N)]
    W = []
    for c in range(N):
        u = [A2[i][c] for i in range(r)]
        v = [A3[i][c] for i in range(r)]
        W.append([[u[i] * v[j] for j in range(r)] for i in range(r)])
    return X, W


def slice_space_report(maps, N, kind, m):
    """Exact report of d, d', the two off-diagonal profile spans and the
    master identity sum_c x_c (x) w_c = sum_j E_jj (x) E_jj."""
    A0, A1, A2, A3 = maps
    r = len(A0)
    X, W = slice_maps(maps, N, kind, m)

    d = vector_span_rank([[x for row in M for x in row] for M in X])
    dp = vector_span_rank([[x for row in M for x in row] for M in W])

    # master identity as an r^2 x r^2 matrix equality:
    #   sum_c x_c (x) w_c = sum_j c_j E_jj (x) E_jj   with all c_j != 0
    # (c_j are the coefficients of the unit tensor, absorbable into the
    # last leg by rescaling A_3 if desired).
    D = r * r
    total = zeros(D, D)
    for c in range(N):
        K = kron(X[c], W[c])
        for i in range(D):
            for j in range(D):
                if K[i][j] != 0:
                    total[i][j] += K[i][j]
    coeffs = [total[j * r + j][j * r + j] for j in range(r)]
    off_support = 0
    for i in range(D):
        for j in range(D):
            if i == j and i % (r + 1) == 0:
                continue
            if total[i][j] != 0:
                off_support += 1
    master_ok = (off_support == 0 and all(v != 0 for v in coeffs))

    # off-diagonal profile spans: X(E_off) and Y(E_off)
    x_off = []
    w_off = []
    for a in range(r):
        for b in range(r):
            if a == b:
                continue
            x_off.append([X[c][a][b] for c in range(N)])
            w_off.append([W[c][a][b] for c in range(N)])
    e_x = vector_span_rank(x_off)
    e_w = vector_span_rank(w_off)

    # diagonal profiles are independent (master identity)
    x_diag = [[X[c][a][a] for c in range(N)] for a in range(r)]
    w_diag = [[W[c][a][a] for c in range(N)] for a in range(r)]
    x_diag_rank = vector_span_rank(x_diag)
    w_diag_rank = vector_span_rank(w_diag)

    x_all_diag = all(
        X[c][a][b] == 0 for c in range(N)
        for a in range(r) for b in range(r) if a != b)
    w_all_diag = all(
        W[c][a][b] == 0 for c in range(N)
        for a in range(r) for b in range(r) if a != b)

    rank_A = [mat_rank_q(A) for A in maps]
    return {
        'N': N, 'r': r, 'd': d, 'd_prime': dp,
        'd_plus_d_prime': d + dp, 'N_plus_r': N + r,
        'dimension_inequality_holds': d + dp <= N + r,
        'e_x_offdiag': e_x, 'e_w_offdiag': e_w,
        'e_x_equals_d_minus_r': e_x == d - r,
        'e_w_equals_d_prime_minus_r': e_w == dp - r,
        'x_offdiag_span_dim': e_x, 'w_offdiag_span_dim': e_w,
        'x_diag_profile_rank': x_diag_rank,
        'w_diag_profile_rank': w_diag_rank,
        'x_slices_diagonal': x_all_diag,
        'w_slices_diagonal': w_all_diag,
        'master_identity_holds': master_ok,
        'unit_tensor_coefficients': [frac_str(v) for v in coeffs],
        'unit_tensor_off_support_entries': off_support,
        'unit_tensor_exact_unit': all(v == 1 for v in coeffs)
        and off_support == 0,
        'rank_A': rank_A,
        'rank_A_all_equal_r': all(v == r for v in rank_A),
    }


# ---------------------------------------------------------------------------
# Fourier pairing system for T_trivial (Theorem CTN4-2)
# ---------------------------------------------------------------------------

def walsh(v):
    N = len(v)
    H = H_matrix(N)
    return [sum(H[p][a] * v[a] for a in range(N)) for p in range(N)]


def convolution(u, v):
    N = len(u)
    out = [F(0)] * N
    for x in range(N):
        if u[x] == 0:
            continue
        for y in range(N):
            if v[y] == 0:
                continue
            out[xor(x, y)] += u[x] * v[y]
    return out


def pairing_system_report(maps, N):
    """Exact verification of the T_trivial Fourier pairing system.

    B_0 = A_0 H, B_1 = A_1 H (rows beta_a, beta'_b); gamma_i = F(row_i A_2),
    gamma'_j = F(row_j A_3); wtilde_ij(p) = sum_c (A_2)_{ic}(A_3)_{jc}
    chi_p(c) = (1/N)(gamma_i * gamma'_j)(p).  The restriction <r>_4 <=
    T_trivial is equivalent to

        sum_p beta_a(p) beta'_b(p) wtilde_ij(p)
            = N * delta_{ab} delta_{ai} delta_{bi}      (all a,b,i,j).
    """
    A0, A1, A2, A3 = maps
    r = len(A0)
    H = H_matrix(N)
    B0 = mat_mul(A0, H)
    B1 = mat_mul(A1, H)
    beta = [[F(v) for v in B0[a]] for a in range(r)]
    betap = [[F(v) for v in B1[b]] for b in range(r)]
    gamma = [walsh([F(v) for v in A2[i]]) for i in range(r)]
    gammap = [walsh([F(v) for v in A3[j]]) for j in range(r)]
    wtilde = [[[sum(A2[i][c] * A3[j][c] * chi(p, c)
                    for c in range(N)) for p in range(N)]
               for j in range(r)] for i in range(r)]

    conv_ok = True
    for i in range(r):
        for j in range(r):
            cv = convolution(gamma[i], gammap[j])
            for p in range(N):
                if F(wtilde[i][j][p]) != F(cv[p], N):
                    conv_ok = False

    violations = 0
    for a in range(r):
        for b in range(r):
            for i in range(r):
                for j in range(r):
                    s = sum(beta[a][p] * betap[b][p] * wtilde[i][j][p]
                            for p in range(N))
                    want = F(N) if (i == j == a == b) else F(0)
                    if s != want:
                        violations += 1

    # biorthogonality of the diagonal families and off-diagonal orthogonality
    off_orth = True
    for a in range(r):
        for b in range(r):
            if a == b:
                continue
            for i in range(r):
                for j in range(r):
                    s = sum(beta[a][p] * betap[b][p] * wtilde[i][j][p]
                            for p in range(N))
                    if s != 0:
                        off_orth = False
    diag_pair = [sum(beta[a][p] * betap[a][p] * wtilde[a][a][p]
                     for p in range(N)) for a in range(r)]

    return {
        'N': N, 'r': r,
        'B_ranks_equal_r': (mat_rank_q(B0) == r and mat_rank_q(B1) == r),
        'wtilde_equals_conv_over_N': conv_ok,
        'pairing_system_violations': violations,
        'pairing_system_holds': violations == 0,
        'offdiagonal_orthogonality_holds': off_orth,
        'diagonal_pairings': [frac_str(v) for v in diag_pair],
        'diagonal_pairings_all_N': all(v == F(N) for v in diag_pair),
    }


# ---------------------------------------------------------------------------
# x-diagonal no-go arithmetic (Theorem CTN4-3)
# ---------------------------------------------------------------------------

def x_diagonal_bound(N, r):
    """Necessary condition r * |supp(lambda_a)| <= N with
    |supp(lambda_a)| >= ceil(N / (2N - 2r + 1))."""
    denom = 2 * N - 2 * r + 1
    if denom <= 0:
        return {'N': N, 'r': r, 'denom': denom, 'min_supp': None,
                'lhs': None, 'satisfiable': False}
    m_supp = ceil_div(N, denom)
    lhs = r * m_supp
    return {'N': N, 'r': r, 'denom': denom, 'min_supp': m_supp,
            'lhs': lhs, 'satisfiable': lhs <= N}


def max_r_x_diagonal(N):
    best = 0
    for r in range(1, N + 1):
        if x_diagonal_bound(N, r)['satisfiable']:
            best = r
    return best


def x_diagonal_table(nmax=8):
    rows = []
    for n in range(1, nmax + 1):
        N = 4 ** n
        mx = max_r_x_diagonal(N)
        allowed = [r for r in range(1, N + 1)
                   if x_diagonal_bound(N, r)['satisfiable']]
        rows.append({
            'n': n, 'N': N, 'max_r': mx, 'N_over_2': N // 2,
            'equals_N_over_2': mx == N // 2,
            'contiguous': allowed == list(range(1, mx + 1)),
            'first_excluded_r': mx + 1 if mx < N else None,
            'first_excluded_lhs': (
                x_diagonal_bound(N, mx + 1)['lhs'] if mx < N else None),
        })
    return rows


# ---------------------------------------------------------------------------
# Character-span helper (Theorem CTN4-4)
# ---------------------------------------------------------------------------

def min_character_span(A, N):
    """Minimum |P| with rowspace(A) content in span{chi_p : p in P}.

    Exhaustive over subsets P of the character index set {0,...,N-1};
    used only for N <= 8 (2^N <= 256 subsets, declared cap).
    """
    r = len(A)
    best = None
    best_sets = []
    for mask in range(1, 1 << N):
        P = [p for p in range(N) if (mask >> p) & 1]
        k = len(P)
        if best is not None and k > best:
            continue
        # rowspace(A) subseteq span{characters P} iff rank([A ; P_rows]) == k
        rows = [[F(chi(p, a)) for a in range(N)] for p in P]
        rows += [[F(v) for v in row] for row in A]
        if mat_rank_q(rows) == k:
            if best is None or k < best:
                best = k
                best_sets = [P]
            elif k == best:
                best_sets.append(P)
    return {'min_size': best, 'sets': best_sets, 'subset_count': 1 << N}


# ---------------------------------------------------------------------------
# Hadamard / convolution subspace dimension lemma (Lemma CTN4-5)
# ---------------------------------------------------------------------------

def hadamard_span_dim(U, W):
    """Exact dim of span{u odot w : u in U, w in W} for row-bases U, W."""
    prods = []
    for u in U:
        for w in W:
            prods.append([F(u[i]) * F(w[i]) for i in range(len(u))])
    return vector_span_rank(prods)


def hadamard_lemma_instances():
    """Deterministic exact instances of dim(U odot W) >= dim U + dim W - N."""
    instances = []

    def add(name, N, U, W):
        a = mat_rank_q([[F(v) for v in u] for u in U])
        b = mat_rank_q([[F(v) for v in w] for w in W])
        d = hadamard_span_dim(U, W)
        instances.append({
            'name': name, 'N': N, 'dim_U': a, 'dim_W': b,
            'dim_product': d, 'bound': a + b - N,
            'holds': d >= a + b - N, 'tight': d == a + b - N,
        })

    # N = 4 coordinate subspaces
    add('N4_coord_full_x_full', 4, [[1, 0, 0, 0], [0, 1, 0, 0],
                                    [0, 0, 1, 0], [0, 0, 0, 1]],
        [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
    add('N4_coord_disjoint_half', 4, [[1, 0, 0, 0], [0, 1, 0, 0]],
        [[0, 0, 1, 0], [0, 0, 0, 1]])
    add('N4_coord_overlap2', 4, [[1, 0, 0, 0], [0, 1, 0, 0]],
        [[0, 1, 0, 0], [0, 0, 1, 0]])
    add('N4_walsh_rows', 4, [[1, 1, 1, 1], [1, -1, 1, -1]],
        [[1, 1, 1, 1], [1, 1, -1, -1]])
    # N = 6 coordinate and non-coordinate instances
    N = 6
    e = [[1 if i == j else 0 for j in range(N)] for i in range(N)]
    add('N6_coord_half_x_half', N, e[:3], e[3:])
    add('N6_coord_overlap', N, e[:4], e[2:])
    add('N6_diag_plus_ones', N, [[1, 1, 1, 1, 1, 1], e[0]],
        [[1, 1, 1, 1, 1, 1], e[1]])
    # N = 8 instances
    N = 8
    e = [[1 if i == j else 0 for j in range(N)] for i in range(N)]
    add('N8_coord_full_x_full', N, e, e)
    add('N8_coord_disjoint_half', N, e[:4], e[4:])
    add('N8_coord_5_and_4', N, e[:5], e[3:])
    add('N8_affine_character_pair', N, [[chi(p, a) for a in range(N)]
                                        for p in (0, 1, 4, 5)],
        [[chi(p, a) for a in range(N)] for p in (0, 2, 5, 7)])
    return {
        'instances': instances,
        'all_hold': all(x['holds'] for x in instances),
        'count': len(instances),
    }


# ---------------------------------------------------------------------------
# Targets, bounds, frontier tables (reproducing committed frontier)
# ---------------------------------------------------------------------------

def target_value(n):
    """target_n = min{r in Z_{>0} : 16^n r^3 > 729^n}."""
    r = 1
    while 16 ** n * r ** 3 <= 729 ** n:
        r += 1
    return r


def target_table(nmax=12):
    return [{'n': n, 'target': target_value(n)} for n in range(1, nmax + 1)]


def rmax_from_N(N):
    """max{r : 2 r^2 - r <= N^2} (committed crossing-cut Sylvester cap)."""
    r = 0
    while 2 * (r + 1) ** 2 - (r + 1) <= N * N:
        r += 1
    return r


def rmax_crossing_n(n):
    return rmax_from_N(4 ** n)


def quadratic_pauli_upper(n):
    """Committed CALG-1 quadratic contraction bound at m = 2^n (even)."""
    m = 2 ** n
    return m * (m + 1) // 2 - 1


def monomial_box_cap(N):
    """Committed exponent-2 monomial box bound floor((N+2)/3)."""
    return (N + 2) // 3


def quadratic_integer_refinement(r):
    """min_{0 <= j <= r} floor(r (j(j+1) + (r+1-j)(r-j)) / (r+1))."""
    vals = []
    for j in range(0, r + 1):
        num = r * (j * (j + 1) + (r + 1 - j) * (r - j))
        vals.append(num // (r + 1))
    return min(vals)


def lower_bound_dp(blocks, nmax):
    """Max product of block values over partitions with sum of sizes <= n."""
    best = [1] * (nmax + 1)
    for n in range(1, nmax + 1):
        for size, val in blocks.items():
            if size <= n:
                cand = val * best[n - size]
                if cand > best[n]:
                    best[n] = cand
    return best


def tensor_decomposition_lower_bounds(nmax=8):
    """Certified lower bounds from exact tensor products of boxes.

    Blocks: trivial {1: 2, 2: 6, 3: 16} (16 = 4^2 from the N=8 <4>_4
    certificate squared); Pauli {1: 2, 2: 6}.
    """
    triv = lower_bound_dp({1: 2, 2: 6, 3: 16}, nmax)
    pauli = lower_bound_dp({1: 2, 2: 6}, nmax)
    return {
        'trivial': [{'n': n, 'lower': triv[n]}
                    for n in range(1, nmax + 1)],
        'pauli': [{'n': n, 'lower': pauli[n]} for n in range(1, nmax + 1)],
    }


def frontier_table(nmax=8, lower=None):
    if lower is None:
        lower = tensor_decomposition_lower_bounds(nmax)
    triv = {row['n']: row['lower'] for row in lower['trivial']}
    pauli = {row['n']: row['lower'] for row in lower['pauli']}
    rows = []
    for n in range(1, nmax + 1):
        N = 4 ** n
        target = target_value(n)
        rmax = rmax_crossing_n(n)
        q_pauli = quadratic_pauli_upper(n)
        triv_upper = min(N - 1, rmax)
        pauli_upper = min(N - 1, rmax, q_pauli)
        rows.append({
            'n': n, 'N': N, 'target': target,
            'trivial_lower': triv[n], 'pauli_lower': pauli[n],
            'crossing_rmax': rmax,
            'trivial_upper': triv_upper, 'pauli_upper': pauli_upper,
            'trivial_status': (
                'obstructed' if triv_upper < target else 'open'),
            'pauli_status': (
                'obstructed' if pauli_upper < target else 'open'),
            'N_over_2': N // 2,
            'N_over_2_obstructs': N // 2 < target,
            'monomial_box_cap': monomial_box_cap(N),
            'monomial_box_obstructs': monomial_box_cap(N) < target,
            'x_diagonal_cap': max_r_x_diagonal(N),
            'character_row_cap': N // 2,
        })
    return rows


# ---------------------------------------------------------------------------
# Matrix multiplication tensor box verifier (for Q(M_4) = 9)
# ---------------------------------------------------------------------------

def verify_m_matrix_box(r, triples):
    """Verify a clean coordinate matching for M_r = <r,r,r>.

    Checks (i) leg-label injectivity ((i,j), (j,k), (k,i) distinct), and
    (ii) that the coordinate box generated by the three leg projections
    contains exactly the matching triples (no extra triangles), hence the
    coordinate contraction equals <|T|>_3 exactly.
    """
    T = set(triples)
    for (i, j, k) in triples:
        if not (0 <= i < r and 0 <= j < r and 0 <= k < r):
            return {'valid': False, 'reason': 'index out of range',
                    'size': 0}
    S1 = set((i, j) for i, j, k in triples)
    S2 = set((j, k) for i, j, k in triples)
    S3 = set((k, i) for i, j, k in triples)
    if len(S1) != len(T) or len(S2) != len(T) or len(S3) != len(T):
        return {'valid': False, 'reason': 'leg labels not distinct',
                'size': len(T)}
    surviving = set()
    for (i, j) in S1:
        for (j2, k) in S2:
            if j2 != j:
                continue
            for (k2, i2) in S3:
                if k2 == k and i2 == i:
                    surviving.add((i, j, k))
    extra = sorted(surviving - T)
    missing = sorted(T - surviving)
    return {
        'valid': not extra and not missing,
        'size': len(T),
        'extra_triangles': [list(x) for x in extra],
        'missing': [list(x) for x in missing],
        'leg_projections': [len(S1), len(S2), len(S3)],
    }


M4_BOX_TRIPLES = [
    (0, 1, 1), (1, 0, 1), (1, 2, 0), (0, 2, 2), (2, 0, 2),
    (2, 3, 0), (0, 3, 3), (3, 0, 3), (3, 1, 0),
]
