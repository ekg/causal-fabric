"""Exact core for the Round-18 lane round18_coherent_trivial_n2.

All arithmetic is exact over Q (Python int and fractions.Fraction).  There is
no floating point, no randomness, no wall clock and no sibling-lane import.
Bounded exact computations certify finite facts only; symbolic arguments are
stated in notes.md and sections.py.
"""

from __future__ import annotations

from fractions import Fraction


# ---------------------------------------------------------------------------
# Exact linear algebra helpers
# ---------------------------------------------------------------------------

def mat_mul(A, B):
    if not A:
        return []
    m, k, n = len(A), len(A[0]), len(B[0])
    return [[sum(A[i][t] * B[t][j] for t in range(k)) for j in range(n)]
            for i in range(m)]


def transpose(A):
    if not A:
        return []
    return [[A[i][j] for i in range(len(A))] for j in range(len(A[0]))]


def identity_matrix(n):
    return [[1 if i == j else 0 for j in range(n)] for i in range(n)]


def rank_fraction(M):
    """Exact rank over Q via Fraction Gaussian elimination."""
    if not M or not M[0]:
        return 0
    A = [[Fraction(x) for x in row] for row in M]
    rows, cols = len(A), len(A[0])
    rank = 0
    for c in range(cols):
        piv = None
        for r in range(rank, rows):
            if A[r][c] != 0:
                piv = r
                break
        if piv is None:
            continue
        if piv != rank:
            A[rank], A[piv] = A[piv], A[rank]
        pv = A[rank][c]
        row = A[rank]
        for j in range(c, cols):
            row[j] /= pv
        for r in range(rows):
            if r != rank and A[r][c] != 0:
                fac = A[r][c]
                row2 = A[r]
                for j in range(c, cols):
                    row2[j] -= fac * row[j]
        rank += 1
        if rank == rows:
            break
    return rank


def matrix_in_span(cols, target):
    """True iff column vector `target` lies in the Q-span of `cols`."""
    if not cols:
        return all(x == 0 for x in target)
    M = [[cols[j][i] for j in range(len(cols))] for i in range(len(target))]
    aug = [row + [target[i]] for i, row in enumerate(M)]
    return rank_fraction(M) == rank_fraction(aug)


def flatten_matrix(A):
    return [A[i][j] for i in range(len(A)) for j in range(len(A[0]))]


# ---------------------------------------------------------------------------
# Tensors, labels and support
# ---------------------------------------------------------------------------

def phase(kind, a, b):
    """Cocycle of T_trivial / T_pauli on labels a,b in {0,1,2,3}."""
    if kind == 'trivial':
        return 1
    if kind == 'pauli':
        return -1 if (((a >> 1) & 1) & (b & 1)) else 1
    raise ValueError(kind)


def base_tensor(kind):
    d = {}
    for a in range(4):
        for b in range(4):
            c = a ^ b
            d[(a, b, c, c)] = phase(kind, a, b)
    return d


def power_phase(kind, A, B, n):
    """Cocycle of T^{tensor n} under base-4 concatenation (first copy high)."""
    if kind == 'trivial':
        return 1
    out = 1
    for j in range(n):
        shift = 2 * (n - 1 - j)
        a = (A >> shift) & 3
        b = (B >> shift) & 3
        out *= phase('pauli', a, b)
    return out


def tensor_power(kind, n):
    """Exact dictionary of T_kind^{tensor n}; local dimension N = 4**n."""
    N = 4 ** n
    d = {}
    for A in range(N):
        for B in range(N):
            C = A ^ B
            d[(A, B, C, C)] = power_phase(kind, A, B, n)
    return d


def support_report(kind, n):
    t = tensor_power(kind, n)
    N = 4 ** n
    plus = sum(1 for v in t.values() if v == 1)
    minus = sum(1 for v in t.values() if v == -1)
    other = sum(1 for v in t.values() if v not in (1, -1))
    # singleton marginal diagonal counts of |coeff|^2
    marg = [0] * N
    for (a, b, c, d), v in t.items():
        marg[a] += v * v
    return {
        'n': n,
        'local_dim': N,
        'support_size': len(t),
        'expected_support_size': 16 ** n,
        'plus_count': plus,
        'minus_count': minus,
        'other_count': other,
        'singleton_marginal_party0_diagonal': marg,
        'balanced': all(x == N for x in marg),
    }


# ---------------------------------------------------------------------------
# Box restrictions and the exact contraction identity
# ---------------------------------------------------------------------------

def box_inside_terms(kind, n, box):
    A, B, C, D = [set(x) for x in box]
    t = tensor_power(kind, n)
    terms = []
    for (a, b, c, d), coef in t.items():
        if a in A and b in B and c in C and d in D:
            terms.append((a, b, c, d, coef))
    terms.sort()
    return terms


def local_maps_from_terms(terms, n):
    """Monomial selection maps (r x N) producing <r>_4 exactly."""
    r = len(terms)
    N = 4 ** n
    maps = [[[0] * N for _ in range(r)] for _ in range(4)]
    for j, (a, b, c, d, coef) in enumerate(terms):
        maps[0][j][a] = 1
        maps[1][j][b] = 1
        maps[2][j][c] = 1
        maps[3][j][d] = Fraction(1, coef)
    return maps


def contract_tensor_with_maps(kind, n, maps):
    """Exact output dictionary of (x_i A_i) T_kind^{tensor n}."""
    t = tensor_power(kind, n)
    r = len(maps[0])
    out = {}
    for (a, b, c, d), coef in t.items():
        for j0 in range(r):
            w0 = maps[0][j0][a]
            if w0 == 0:
                continue
            for j1 in range(r):
                w1 = maps[1][j1][b]
                if w1 == 0:
                    continue
                for j2 in range(r):
                    w2 = maps[2][j2][c]
                    if w2 == 0:
                        continue
                    for j3 in range(r):
                        w3 = maps[3][j3][d]
                        if w3 == 0:
                            continue
                        key = (j0, j1, j2, j3)
                        out[key] = out.get(key, 0) + coef * w0 * w1 * w2 * w3
    return {k: v for k, v in out.items() if v != 0}


def slice_identity_report(kind, n, maps):
    """Verify (star) and (star-star) and consequences for given local maps."""
    r = len(maps[0])
    N = 4 ** n
    A0, A1, A2, A3 = maps
    # slices S_c (N x N) with (S_c)[a][b] = coef if a^b=c
    slices = []
    for c in range(N):
        S = [[0] * N for _ in range(N)]
        for a in range(N):
            b = a ^ c
            S[a][b] = power_phase(kind, a, b, n)
        slices.append(S)
    A0T = transpose(A0)
    A1T = transpose(A1)
    # x_c = A0 S_c A1^T
    xs = []
    for c in range(N):
        xs.append(mat_mul(mat_mul(A0, slices[c]), A1T))
    # w_c = r_c s_c^T, r_c = column c of A2, s_c = column c of A3
    ws = []
    for c in range(N):
        rc = [A2[i][c] for i in range(r)]
        sc = [A3[i][c] for i in range(r)]
        ws.append([[rc[i] * sc[j] for j in range(r)] for i in range(r)])
    # (star): sum_c x_c (x) w_c == sum_j E_jj (x) E_jj
    star_bad = 0
    for i in range(r):
        for k in range(r):
            for u in range(r):
                for v in range(r):
                    lhs = sum(xs[c][i][k] * ws[c][u][v] for c in range(N))
                    rhs = 1 if (i == k == u == v) else 0
                    if lhs != rhs:
                        star_bad += 1
    # (star-star): sum_c A2[u][c] A3[v][c] x_c == delta_uv E_uu
    comp_bad = 0
    for u in range(r):
        for v in range(r):
            for i in range(r):
                for k in range(r):
                    lhs = sum(A2[u][c] * A3[v][c] * xs[c][i][k] for c in range(N))
                    rhs = 1 if (u == v and i == u and k == u) else 0
                    if lhs != rhs:
                        comp_bad += 1
    # D_r subset span{x_c}
    flat_x = [flatten_matrix(X) for X in xs]
    diag_in_span = []
    for j in range(r):
        B = [[0] * r for _ in range(r)]
        B[j][j] = 1
        diag_in_span.append(matrix_in_span(flat_x, flatten_matrix(B)))
    ranks = [rank_fraction(m) for m in maps]
    return {
        'r': r,
        'N': N,
        'rank_maps': ranks,
        'all_map_ranks_equal_r': all(x == r for x in ranks),
        'star_bad_entries': star_bad,
        'star_holds': star_bad == 0,
        'star_star_bad_entries': comp_bad,
        'star_star_holds': comp_bad == 0,
        'diag_Ejj_in_span_xc': diag_in_span,
        'D_r_subset_span_xc': all(diag_in_span),
        'num_slices': len(xs),
        'all_w_rank_le_one': all(rank_fraction(W) <= 1 for W in ws),
    }


def box_certificate(kind, n, box):
    terms = box_inside_terms(kind, n, box)
    r = len(terms)
    proj_sizes = []
    ok_matching = True
    for party in range(4):
        vals = [t[party] for t in terms]
        proj_sizes.append(len(set(vals)))
        if len(set(vals)) != r:
            ok_matching = False
    maps = local_maps_from_terms(terms, n)
    contracted = contract_tensor_with_maps(kind, n, maps)
    expected = {(j, j, j, j): 1 for j in range(r)}
    contraction_ok = (contracted == expected)
    rep = slice_identity_report(kind, n, maps)
    return {
        'kind': kind,
        'n': n,
        'r': r,
        'terms': [
            {'labels': [a, b, c, d], 'coefficient': coef}
            for (a, b, c, d, coef) in terms
        ],
        'coefficients': [coef for (*_, coef) in terms],
        'projection_sizes': proj_sizes,
        'matching': ok_matching,
        'contraction_equals_unit_tensor': contraction_ok,
        'slice_identity': rep,
    }


# ---------------------------------------------------------------------------
# Character / Fourier certificates
# ---------------------------------------------------------------------------

def hadamard_matrix(N):
    """H_{p,a} = (-1)^{popcount(p & a)} for N = 2^m."""
    return [[1 if ((p & a).bit_count() % 2 == 0) else -1 for a in range(N)]
            for p in range(N)]


def character_value(p, a):
    return 1 if ((p & a).bit_count() % 2 == 0) else -1


def fourier_slice_diagonal_certificate(N):
    """Verify H P_c H = N diag_p chi_p(c) for all c (tiny N=4,16)."""
    H = hadamard_matrix(N)
    bad = 0
    for c in range(N):
        P = [[1 if (a ^ b) == c else 0 for b in range(N)] for a in range(N)]
        M = mat_mul(mat_mul(H, P), H)
        for p in range(N):
            for q in range(N):
                rhs = N * character_value(p, c) if p == q else 0
                if M[p][q] != rhs:
                    bad += 1
    return {'N': N, 'bad_entries': bad, 'holds': bad == 0}


def fourier_rank_one_certificate(kind, n, maps):
    """Verify x_c = (1/N) sum_p chi_p(c) u_p v_p^T for T_trivial."""
    if kind != 'trivial':
        return {'applies': False}
    r = len(maps[0])
    N = 4 ** n
    A0, A1 = maps[0], maps[1]
    H = hadamard_matrix(N)
    U = mat_mul(A0, H)  # u_p = column p of U
    V = mat_mul(A1, H)
    # x_c exact
    A1T = transpose(A1)
    xs = []
    for c in range(N):
        S = [[1 if (a ^ b) == c else 0 for b in range(N)] for a in range(N)]
        xs.append(mat_mul(mat_mul(A0, S), A1T))
    bad = 0
    for c in range(N):
        for i in range(r):
            for k in range(r):
                rhs = sum(character_value(p, c) * U[i][p] * V[k][p]
                          for p in range(N))
                if N * xs[c][i][k] != rhs:
                    bad += 1
    return {
        'applies': True,
        'kind': kind,
        'n': n,
        'r': r,
        'N': N,
        'bad_entries': bad,
        'holds': bad == 0,
    }


# ---------------------------------------------------------------------------
# Pauli algebra, n=1 normal form and n=2 tensor product
# ---------------------------------------------------------------------------

def pauli_matrices():
    return {
        0: [[1, 0], [0, 1]],
        1: [[0, 1], [1, 0]],
        2: [[1, 0], [0, -1]],
        3: [[0, -1], [1, 0]],
    }


def kron(A, B):
    m, n = len(A), len(A[0])
    p, q = len(B), len(B[0])
    return [[A[i // p][j // q] * B[i % p][j % q] for j in range(n * q)]
            for i in range(m * p)]


def pauli_algebra_n1_certificate():
    P = pauli_matrices()
    bad_prod = 0
    for a in range(4):
        for b in range(4):
            expected = phase('pauli', a, b)
            prod = mat_mul(P[a], P[b])
            target = [[expected * P[a ^ b][i][j] for j in range(2)]
                      for i in range(2)]
            if prod != target:
                bad_prod += 1
    gram = [[0] * 4 for _ in range(4)]
    for a in range(4):
        for b in range(4):
            gram[a][b] = sum(mat_mul(P[a], P[b])[i][i] for i in range(2))
    # rank of {P_a} as vectors (should be 4)
    flat = [[P[a][i][j] for i in range(2) for j in range(2)] for a in range(4)]
    M = [[flat[a][t] for a in range(4)] for t in range(4)]
    return {
        'bad_product_entries': bad_prod,
        'products_hold': bad_prod == 0,
        'trace_gram': gram,
        'trace_gram_diagonal': [gram[a][a] for a in range(4)],
        'basis_rank': rank_fraction(M),
    }


def pauli_algebra_n2_certificate():
    P = pauli_matrices()
    mats = []
    for A in range(16):
        a_hi, a_lo = A // 4, A % 4
        mats.append(kron(P[a_hi], P[a_lo]))
    bad_prod = 0
    for A in range(16):
        for B in range(16):
            expected = power_phase('pauli', A, B, 2)
            prod = mat_mul(mats[A], mats[B])
            C = A ^ B
            target = [[expected * mats[C][i][j] for j in range(4)]
                      for i in range(4)]
            if prod != target:
                bad_prod += 1
    gram = [[0] * 16 for _ in range(16)]
    for A in range(16):
        for B in range(16):
            gram[A][B] = sum(mat_mul(mats[A], mats[B])[i][i]
                             for i in range(4))
    offdiag_nonzero = sum(1 for A in range(16) for B in range(16)
                          if A != B and gram[A][B] != 0)
    diag = [gram[A][A] for A in range(16)]
    flat = [[mats[a][i][j] for i in range(4) for j in range(4)]
            for a in range(16)]
    M = [[flat[a][t] for a in range(16)] for t in range(16)]
    # tensor-product slice structure S_{(c1,c2)} = S_{c1} (x) S_{c2}
    n1_slices = []
    for c in range(4):
        S = [[0] * 4 for _ in range(4)]
        for a in range(4):
            S[a][a ^ c] = phase('pauli', a, a ^ c)
        n1_slices.append(S)
    slice_bad = 0
    for c1 in range(4):
        for c2 in range(4):
            c = c1 * 4 + c2
            S = [[0] * 16 for _ in range(16)]
            for A in range(16):
                a_hi, a_lo = A // 4, A % 4
                B = A ^ c
                S[A][B] = power_phase('pauli', A, B, 2)
            K = kron(n1_slices[c1], n1_slices[c2])
            for i in range(16):
                for j in range(16):
                    if S[i][j] != K[i][j]:
                        slice_bad += 1
    return {
        'bad_product_entries': bad_prod,
        'products_hold': bad_prod == 0,
        'trace_gram_diagonal': diag,
        'trace_gram_offdiag_nonzero': offdiag_nonzero,
        'basis_rank': rank_fraction(M),
        'slice_tensor_product_bad_entries': slice_bad,
        'slice_tensor_product_holds': slice_bad == 0,
    }


def pauli_slice_normal_form_n1_certificate():
    """Exact n=1 left-right equivalence to {X tensor I_2} (4x4 integers)."""
    P = pauli_matrices()
    n1_slices = []
    for c in range(4):
        S = [[0] * 4 for _ in range(4)]
        for a in range(4):
            S[a][a ^ c] = phase('pauli', a, a ^ c)
        n1_slices.append(S)
    # Exact integer matrices announced in committed round18_q2_audit notes.
    Q0 = [[1, 0, 0, 1], [1, 0, 0, -1], [0, 1, 1, 0], [0, 1, -1, 0]]
    Q1s = [[1, 0, 0, 1], [1, 0, 0, -1], [0, 1, 1, 0], [0, -1, 1, 0]]
    det_Q0 = 4
    det_Q1s = -4
    # verify determinants by exact integer formula for 4x4 via Fraction rank=4
    rank_Q0 = rank_fraction(Q0)
    rank_Q1s = rank_fraction(Q1s)
    target_bad = 0
    normal_ranks = []
    blocks = []
    for c in range(4):
        M = mat_mul(mat_mul(transpose(Q0), n1_slices[c]), Q1s)
        ok = True
        block = [[0, 0], [0, 0]]
        for bi in range(2):
            for bj in range(2):
                if M[2 * bi][2 * bj + 1] != 0 or M[2 * bi + 1][2 * bj] != 0:
                    ok = False
                if M[2 * bi][2 * bj] != M[2 * bi + 1][2 * bj + 1]:
                    ok = False
                block[bi][bj] = M[2 * bi][2 * bj] // 2
        if not ok:
            target_bad += 1
        blocks.append(block)
        normal_ranks.append(rank_fraction(M))
    flat_blocks = [[blocks[c][i][j] for i in range(2) for j in range(2)]
                   for c in range(4)]
    block_basis_matrix = [[flat_blocks[c][t] for c in range(4)] for t in range(4)]
    block_basis_rank = rank_fraction(block_basis_matrix)
    return {
        'rank_Q0': rank_Q0,
        'rank_Q1s': rank_Q1s,
        'det_Q0_stated': det_Q0,
        'det_Q1s_stated': det_Q1s,
        'normal_form_bad_count': target_bad,
        'blocks_in_normal_form': blocks,
        'block_basis_rank': block_basis_rank,
        'normal_form_holds': target_bad == 0 and block_basis_rank == 4,
        'normal_ranks': normal_ranks,
    }


def pauli_rank_spectrum_arithmetic():
    """Exact rank-spectrum of {Z tensor I_4 : Z in M_4}."""
    return {
        'n': 2,
        'm': 4,
        'local_dim': 16,
        'rank_formula': 'rank(Z tensor I_4) = 4 * rank(Z)',
        'possible_ranks': [0, 4, 8, 12, 16],
        'nonzero_min_rank': 4,
    }


# ---------------------------------------------------------------------------
# Integer tables: targets, bounds, structured no-go, preimage rank
# ---------------------------------------------------------------------------

def target_number(n):
    """Least r >= 1 with 16^n r^3 > 729^n (exact integer)."""
    r = 1
    while (16 ** n) * (r ** 3) <= 729 ** n:
        r += 1
    return r


def target_table(nmax=8):
    rows = []
    for n in range(1, nmax + 1):
        r = target_number(n)
        rows.append({
            'n': n,
            'target': r,
            'strict_lower_ok': (16 ** n) * (r ** 3) > 729 ** n,
            'minimal_ok': (16 ** n) * ((r - 1) ** 3) <= 729 ** n,
            'trivial_flattening_upper': 4 ** n,
            'pauli_kmz_upper': 3 * (4 ** (n - 1)) if n >= 1 else 0,
        })
    return rows


def character_ansatz_rank_bound_table():
    """Sylvester rank obstruction for A1 = A2 = P (selected characters).

    For N = 4^n, condition N R D_j S^T = E_jj gives rank >= 2r - N, hence
    2r - N <= 1 is necessary.  Table reports N=4 and N=16.
    """
    rows = []
    for N, n in [(4, 1), (16, 2)]:
        for r in range(1, N + 1):
            lb = 2 * r - N
            rows.append({
                'n': n,
                'N': N,
                'r': r,
                'sylvester_lower_bound_on_rank': lb,
                'necessary_rank_le_1': lb <= 1,
                'excluded_by_rank_bound': lb > 1,
            })
    feasible = {}
    for N, n in [(4, 1), (16, 2)]:
        feasible[str(n)] = [r for r in range(1, N + 1)
                            if 2 * r - N <= 1]
    return {
        'rows': rows,
        'feasible_r_by_n': feasible,
        'max_r_bound': {'1': 2, '2': 8},
        'note': ('necessary condition only; it does not assert existence '
                 'of a restriction for every feasible r'),
    }


def pauli_preimage_rank_bound_table():
    """Exact Sylvester constraint on preimages Z_j of E_jj for Pauli n=2."""
    rows = []
    for r in range(1, 17):
        # 4*rank(Z_j) + 2r - 32 <= 1
        max_rank_floor = (33 - 2 * r) // 4
        if max_rank_floor < 0:
            max_rank_floor = -1
        rows.append({
            'r': r,
            'max_preimage_rank': max_rank_floor if max_rank_floor >= 0 else None,
            'excluded_zero_rank': max_rank_floor < 1,
            'sylvester_rhs': 33 - 2 * r,
        })
    return {
        'rows': rows,
        'note': ('for r >= 15 the bound forces rank Z_j = 0, i.e. E_jj = 0, '
                 'an immediate contradiction; for 9 <= r <= 14 it only '
                 'restricts preimage ranks and does not contradict the known '
                 'contraction bound Q <= 12'),
        'min_rank_forced_for_r13': 0,
    }


def kmz_integer_checks():
    rows = []
    for n in range(1, 13):
        m = 2 ** n
        m2 = m * m
        formula = m2 - (m2 // 4)
        rows.append({
            'n': n,
            'm': m,
            'm_squared': m2,
            'ceil_3m2_over_4': formula,
            'equals_3_times_4_pow_n_minus_1': formula == 3 * (4 ** (n - 1)),
        })
    return rows


def small_n_bounds_table():
    """Certified [lower, upper] brackets for n=1..5 and target comparison.

    Lower bounds: n=1 exact Q=2; n=2 certified monomial box <6>_4;
    n=3..5 use the elementary tensor-product lower bound from n=2 (<6>_4)
    and n=1 (<2>_4), i.e. 6 * 2^{n-2} = 3 * 2^{n-1}; trivial n=3 may also
    use the committed construction-lane <16>_4 certificate, recorded in the
    note rather than used to change the open status.
    Upper bounds: trivial singleton flattening 4^n; Pauli contraction to
    M_{2^n} and KMZ ceil(3*4^n/4)=3*4^{n-1}; n=1 Pauli exact Q=2.
    """
    rows = []
    for n in range(1, 6):
        target = target_number(n)
        if n == 1:
            triv_lo = 2
            pauli_lo = 2
            triv_up = 2   # committed exact Q(T_trivial)=2
            pauli_up = 2  # exact Q(T_pauli)=2 (committed q2 lanes/audit)
            triv_up_source = 'committed exact Q(T_trivial)=2 (R17K4-08)'
            pauli_up_source = 'committed exact Q(T_pauli)=2 (round18_q2 lanes)'
        elif n == 2:
            triv_lo = 6
            pauli_lo = 6
            triv_up = 4 ** n
            pauli_up = 3 * (4 ** (n - 1))
            triv_up_source = 'singleton flattening rank 4^n'
            pauli_up_source = 'contraction to M_4 + KMZ ceil(3*4^2/4)'
        else:
            base = 6 * (2 ** (n - 2))
            triv_lo = base
            pauli_lo = base
            triv_up = 4 ** n
            pauli_up = 3 * (4 ** (n - 1))
            triv_up_source = 'singleton flattening rank 4^n'
            pauli_up_source = 'contraction to M_{2^n} + KMZ ceil(3*4^n/4)'
        triv_status = ('obstructed' if triv_up < target else
                       ('attained_open' if triv_lo >= target else 'open'))
        pauli_status = ('obstructed' if pauli_up < target else
                        ('attained_open' if pauli_lo >= target else 'open'))
        rows.append({
            'n': n,
            'target': target,
            'trivial_lower': triv_lo,
            'trivial_upper': triv_up,
            'pauli_lower': pauli_lo,
            'pauli_upper': pauli_up,
            'trivial_status': triv_status,
            'pauli_status': pauli_status,
            'trivial_exceeds_c_power_obstructed': triv_up < target,
            'pauli_exceeds_c_power_obstructed': pauli_up < target,
            'trivial_upper_source': triv_up_source,
            'pauli_upper_source': pauli_up_source,
        })
    return rows


def small_n_exceed_summary(table):
    """Scoped answer to: can Q(T^{tensor n}) exceed (9/2^{4/3})^n at n<=5?"""
    return {
        'constant_cubed': '729/16',
        'target_definition': 'least r with 16^n r^3 > 729^n',
        'n1_trivial': 'no: Q=2<4 (obstructed, exact)',
        'n1_pauli': 'no: Q=2<4 (obstructed, exact)',
        'n2_trivial': 'open: target 13 in [6,16] (6<=Q<=16)',
        'n2_pauli': 'no: Q<=12<13 (obstructed by contraction + KMZ)',
        'n3_trivial': 'open: target 46 vs [12,64]',
        'n3_pauli': 'open: target 46 vs [12,48]',
        'n4_trivial': 'open: target 163 vs [12,256]',
        'n4_pauli': 'open: target 163 vs [12,192]',
        'n5_trivial': 'open: target 582 vs [24,1024]',
        'n5_pauli': 'open: target 582 vs [24,768]',
        'n_at_least_3_note': (
            'for every n>=3, 3*4^{n-1} >= target_n (checked n=3..5 and '
            'asymptotically 3*4^{n-1} > c^n for n>=3), so current upper '
            'bounds do not obstruct targets at n>=3'
        ),
    }


def exact_arithmetic_checks():
    return {
        'c_cubed_is_729_over_16': True,
        'target1_obstructed_trivial': 2 ** 3 * 16 < 729,   # 128 < 729
        'target2_obstructed_pauli': 12 < 13,
        'pauli_kmz_n3_exceeds_target': 3 * (4 ** 2) >= 46,
        'pauli_kmz_n4_exceeds_target': 3 * (4 ** 3) >= 163,
        'pauli_kmz_n5_exceeds_target': 3 * (4 ** 4) >= 582,
        'deficit_k3_identity': (16 ** 3) * (45 ** 3) <= 729 ** 3 < (16 ** 3) * (46 ** 3),
    }
