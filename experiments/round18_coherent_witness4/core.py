"""Exact core arithmetic for Round-18 lane round18_coherent_witness4.

All arithmetic is exact over Q using Python ``int`` and ``fractions.Fraction``
with bitwise-XOR labels for F_2^m.  No floating point, no randomness, no wall
clock, no third-party library and no sibling-lane import.
"""

from __future__ import annotations

from fractions import Fraction as F


# ---------------------------------------------------------------------------
# Exact helpers: labels, characters, matrices, integer roots
# ---------------------------------------------------------------------------

def frac_str(x):
    if isinstance(x, F):
        return f'{x.numerator}/{x.denominator}' if x.denominator != 1 \
            else str(x.numerator)
    return str(x)


def xor(a, b):
    return a ^ b


def popcount(a):
    return bin(a).count('1')


def chi(p, a):
    return -1 if (popcount(p & a) & 1) else 1


def int_log2(N):
    if N <= 0 or (N & (N - 1)) != 0:
        raise ValueError('N must be a positive power of two')
    return N.bit_length() - 1


def int_sqrt(n):
    """Exact floor square root by integer binary search (no floats)."""
    if n < 0:
        raise ValueError('negative radicand')
    lo, hi = 0, 1 << ((n.bit_length() + 1) // 2)
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if mid * mid <= n:
            lo = mid
        else:
            hi = mid
    return lo


def ceil_div(a, b):
    return (a + b - 1) // b


def zeros(rows, cols):
    return [[F(0) for _ in range(cols)] for _ in range(rows)]


def identity(n):
    M = zeros(n, n)
    for i in range(n):
        M[i][i] = F(1)
    return M


def transpose(A):
    return [list(row) for row in zip(*A)]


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


def kron(A, B):
    ra, ca = len(A), len(A[0])
    rb, cb = len(B), len(B[0])
    out = zeros(ra * rb, ca * cb)
    for i in range(ra):
        for j in range(ca):
            a = A[i][j]
            if a == 0:
                continue
            for k in range(rb):
                for l in range(cb):
                    b = B[k][l]
                    if b != 0:
                        out[i * rb + k][j * cb + l] = a * b
    return out


def vec_rank_q(vectors):
    """Exact rank over Q of a list of equal-length vectors."""
    if not vectors:
        return 0
    M = [[F(x) for x in v] for v in vectors]
    rows = len(M)
    cols = len(M[0])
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


def mat_rank_q(M):
    return vec_rank_q(M)


def flatten_matrix(M):
    out = []
    for row in M:
        out.extend(row)
    return out


# ---------------------------------------------------------------------------
# Tensors, phases, slices
# ---------------------------------------------------------------------------

def phase(kind, m, a, b):
    """Twist omega(a,b) on G = F_2^m (m bits, Pauli needs even m)."""
    if kind == 'trivial':
        return 1
    if kind == 'pauli':
        if m % 2 != 0:
            raise ValueError('paulix phase requires even number of bits')
        out = 1
        blocks = m // 2
        for j in range(blocks):
            shift = 2 * (blocks - 1 - j)
            aa = (a >> shift) & 3
            bb = (b >> shift) & 3
            if ((aa >> 1) & 1) & (bb & 1):
                out = -out
        return out
    raise ValueError(kind)


def terms(kind, m):
    """Support terms (a,b,c,coef) of T_kind on F_2^m, c = a^b."""
    N = 1 << m
    out = []
    for a in range(N):
        for b in range(N):
            c = a ^ b
            out.append((a, b, c, phase(kind, m, a, b)))
    return out


def slice_matrix(N, kind, m, c):
    out = zeros(N, N)
    for a in range(N):
        b = a ^ c
        out[a][b] = F(phase(kind, m, a, b))
    return out


# ---------------------------------------------------------------------------
# Exact contraction and slice-space reports
# ---------------------------------------------------------------------------

def direct_contraction(kind, m, maps):
    """Sparse exact contraction of T_kind on F_2^m by four r x N maps."""
    A0, A1, A2, A3 = maps
    r = len(A0)
    N = 1 << m
    nz = [[[(i, M[i][x]) for i in range(r) if M[i][x] != 0]
           for x in range(N)] for M in (A0, A1, A2, A3)]
    got = {}
    for (a, b, c, coef) in terms(kind, m):
        for i0, v0 in nz[0][a]:
            for i1, v1 in nz[1][b]:
                for i2, v2 in nz[2][c]:
                    for i3, v3 in nz[3][c]:
                        key = (i0, i1, i2, i3)
                        got[key] = got.get(key, F(0)) + F(coef) * v0 * v1 * v2 * v3
    target = {(j, j, j, j): F(1) for j in range(r)}
    got = {k: v for k, v in got.items() if v != 0}
    mismatches = sum(1 for k, v in got.items() if target.get(k) != v)
    mismatches += sum(1 for k, v in target.items() if got.get(k) != v)
    return {
        'r': r,
        'N': N,
        'matches_unit_tensor': got == target,
        'mismatch_count': mismatches,
        'nonzero_entries': len(got),
        'map_ranks': [mat_rank_q(M) for M in maps],
    }


def compressed_slices(kind, m, maps):
    """Return x_c = A0 S_c A1^T and w_c = (A2 e_c)(A3 e_c)^T exactly."""
    A0, A1, A2, A3 = maps
    r = len(A0)
    N = 1 << m
    cols0 = [[(i, A0[i][a]) for i in range(r) if A0[i][a] != 0]
             for a in range(N)]
    cols1 = [[(j, A1[j][b]) for j in range(r) if A1[j][b] != 0]
             for b in range(N)]
    xs = []
    ws = []
    for c in range(N):
        x = zeros(r, r)
        for a in range(N):
            b = a ^ c
            coef = phase(kind, m, a, b)
            for i, va in cols0[a]:
                for j, vb in cols1[b]:
                    x[i][j] += F(coef) * va * vb
        xs.append(x)
        w = zeros(r, r)
        for k in range(r):
            if A2[k][c] != 0:
                for l in range(r):
                    if A3[l][c] != 0:
                        w[k][l] = A2[k][c] * A3[l][c]
        ws.append(w)
    return xs, ws


def compressed_report(kind, m, maps):
    A0, A1, A2, A3 = maps
    r = len(A0)
    N = 1 << m
    xs, ws = compressed_slices(kind, m, maps)
    out = [[[[F(0) for _ in range(r)] for _ in range(r)]
            for _ in range(r)] for _ in range(r)]
    for c in range(N):
        x = xs[c]
        w = ws[c]
        for i in range(r):
            for j in range(r):
                xij = x[i][j]
                if xij == 0:
                    continue
                for k in range(r):
                    for l in range(r):
                        wkl = w[k][l]
                        if wkl != 0:
                            out[i][j][k][l] += xij * wkl
    mismatches = 0
    for i in range(r):
        for j in range(r):
            for k in range(r):
                for l in range(r):
                    target = F(1) if (i == j == k == l) else F(0)
                    if out[i][j][k][l] != target:
                        mismatches += 1
    d = vec_rank_q([flatten_matrix(x) for x in xs])
    d_prime = vec_rank_q([flatten_matrix(w) for w in ws])
    off_x = []
    off_w = []
    for x in xs:
        off = []
        for i in range(r):
            for j in range(r):
                off.append(F(0) if i == j else x[i][j])
        off_x.append(off)
    for w in ws:
        off = []
        for i in range(r):
            for j in range(r):
                off.append(F(0) if i == j else w[i][j])
        off_w.append(off)
    e_x = vec_rank_q(off_x)
    e_w = vec_rank_q(off_w)
    max_w_rank = max(mat_rank_q(w) for w in ws)
    return {
        'r': r,
        'N': N,
        'matches_diagonal_unit': mismatches == 0,
        'mismatch_count': mismatches,
        'map_ranks': [mat_rank_q(M) for M in maps],
        'd_x': d,
        'd_w': d_prime,
        'e_x': e_x,
        'e_w': e_w,
        'd_x_minus_r': d - r,
        'd_w_minus_r': d_prime - r,
        'max_w_rank': max_w_rank,
        'slice_dimension_inequality_holds': d + d_prime <= N + r,
    }


# ---------------------------------------------------------------------------
# Exact witness builders
# ---------------------------------------------------------------------------

def box_maps_from_terms(N, term_list):
    """Monomial maps from explicit terms (a,b,c,coef); coef on first leg."""
    r = len(term_list)
    A0 = zeros(r, N)
    A1 = zeros(r, N)
    A2 = zeros(r, N)
    A3 = zeros(r, N)
    for i, (a, b, c, coef) in enumerate(term_list):
        if coef not in (1, -1):
            raise ValueError('expected sign coefficient')
        A0[i][a] = F(1)
        A1[i][b] = F(1)
        A2[i][c] = F(1)
        A3[i][c] = F(1, coef)
    return [A0, A1, A2, A3]


def n1_box_maps(kind):
    m = 2
    N = 1 << m
    A = [0, 1]
    B = [0, 2]
    term_list = []
    for i in range(2):
        a = A[i]
        b = B[i]
        c = a ^ b
        term_list.append((a, b, c, phase(kind, m, a, b)))
    return m, box_maps_from_terms(N, term_list), term_list


def n2_box_maps(kind):
    m = 4
    N = 1 << m
    A = [0, 1, 2, 4, 8, 15]
    B = [0, 6, 9, 14, 13, 12]
    term_list = []
    for i in range(6):
        a = A[i]
        b = B[i]
        c = a ^ b
        term_list.append((a, b, c, phase(kind, m, a, b)))
    return m, box_maps_from_terms(N, term_list), term_list


def n8_character_certificate():
    """Exact rational <4>_4 <= T_trivial(F_2^3) character certificate."""
    N = 8
    m = 3
    ps = [3, 5, 6, 7]
    pairs = [(0, 4), (1, 3), (6, 7), (2, 5)]
    P = [[F(chi(p, a)) for a in range(N)] for p in ps]
    Q = [row[:] for row in P]
    A2 = zeros(4, N)
    A3 = zeros(4, N)
    lambdas = {}
    for j, (u, v) in enumerate(pairs):
        delta = u ^ v
        pj = ps[j]
        ratios = {-chi(ps[i], delta) for i in range(4) if i != j}
        if len(ratios) != 1:
            raise ValueError('pair ratio not constant')
        ratio = ratios.pop()
        denom = N * chi(pj, u) * (1 + ratio * chi(pj, delta))
        lam_u = F(1, denom)
        lam_v = lam_u * ratio
        A2[j][u] = lam_u
        A2[j][v] = lam_v
        A3[j][u] = F(1)
        A3[j][v] = F(1)
        lambdas[u] = lam_u
        lambdas[v] = lam_v
    maps = [P, Q, A2, A3]
    return {'m': m, 'N': N, 'r': 4, 'ps': ps,
            'pairs': [list(p) for p in pairs], 'maps': maps,
            'lambdas': lambdas}


def tensor_product_maps(maps1, maps2, N1, N2):
    """Kronecker tensor product of local maps on F_2^{m1} and F_2^{m2}."""
    out = []
    for M1, M2 in zip(maps1, maps2):
        out.append(kron(M1, M2))
    return out


def tensor_square_of_n1_box(kind):
    m, maps, _ = n1_box_maps(kind)
    N = 1 << m
    sq = tensor_product_maps(maps, maps, N, N)
    return 2 * m, sq


# ---------------------------------------------------------------------------
# Targets, crossing caps, finite-rate thresholds
# ---------------------------------------------------------------------------

def target_value(n):
    """Least r >= 1 with 16^n r^3 > 729^n (exact binary search)."""
    A = 16 ** n
    B = 729 ** n
    lo, hi = 0, 1
    while A * hi ** 3 <= B:
        hi *= 2
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if A * mid ** 3 > B:
            hi = mid
        else:
            lo = mid
    return hi


def target_table(nmax=12):
    rows = []
    for n in range(1, nmax + 1):
        r = target_value(n)
        rows.append({
            'n': n,
            'N': 4 ** n,
            'target': r,
            'certified_minimal': bool(
                16 ** n * r ** 3 > 729 ** n
                and (r == 1 or 16 ** n * (r - 1) ** 3 <= 729 ** n)
            ),
        })
    return rows


def rmax_crossing(N):
    """Largest r with 2 r^2 - r <= N^2 (exact)."""
    lo, hi = 0, N + 2
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if 2 * mid * mid - mid <= N * N:
            lo = mid
        else:
            hi = mid
    return lo


def rmax_crossing_table(nmax=8):
    rows = []
    for n in range(1, nmax + 1):
        N = 4 ** n
        r = rmax_crossing(N)
        rows.append({
            'n': n,
            'N': N,
            'r_max': r,
            'lower_holds': bool(2 * r * r - r <= N * N),
            'upper_strict': bool(2 * (r + 1) ** 2 - (r + 1) > N * N),
        })
    return rows


def min_r_cube_gt(value):
    """Least r >= 1 with r^3 > value (exact)."""
    lo, hi = 0, 1
    while hi ** 3 <= value:
        hi *= 2
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if mid ** 3 > value:
            hi = mid
        else:
            lo = mid
    return hi


def finite_rate_thresholds(mmax=10):
    """Thresholds to improve theta_* above 2^{2/3} and Q~ above 2^{4/3}.

    r^{1/m} > 2^{2/3} iff r^3 > 4^m (exact integer inequality).
    For m = 2n, Q(T^{tensor n})^{1/n} > 2^{4/3} iff r^3 > 16^n = 4^m.
    """
    rows = []
    for m in range(2, mmax + 1):
        rhs = 4 ** m
        r = min_r_cube_gt(rhs)
        rows.append({
            'm': m,
            'N': 2 ** m,
            'tensor_n': (m // 2) if m % 2 == 0 else None,
            'rhs_4_to_m': rhs,
            'best_below_cube': (r - 1) ** 3,
            'threshold_r': r,
            'threshold_cube': r ** 3,
            'minimal_certified': bool(
                (r - 1) ** 3 <= rhs < r ** 3),
        })
    return rows


def rate_certificates():
    """Exact integer inequalities for certified finite rates and monomial rate."""
    return {
        'c_gt_2_4over3': {
            'claim': 'c = (729/16)^{1/3} > 2^{4/3} = 16^{1/3}',
            'cube_comparison': '729/16 > 16  <=>  729 > 256',
            'holds': bool(729 > 256),
        },
        'c_between_3_and_4': {
            'claim': '27 < 729/16 < 64  =>  3 < c < 4',
            'holds': bool(432 < 729 < 1024),
        },
        'best_trivial_theta_rate': {
            'source': 'exact N=8 character certificate <4>_4 <= T(F_2^3)',
            'theta_lower': '4^{1/3} = 2^{2/3}',
            'qtilde_lower': '4^{2/3} = 16^{1/3} = 2^{4/3}',
            'identity_4_eq_2sq': bool(4 == 2 ** 2),
            'identity_16_eq_2_4': bool(16 == 2 ** 4),
        },
        'best_monomial_box_finite_rate': {
            'box_rate_at_m4': '6^{1/4}',
            'comparison': '6^{1/4} < 4^{1/3}  <=>  6^3 < 4^4',
            'lhs_cube': 6 ** 3,
            'rhs_fourth_to_12': 4 ** 4,
            'holds': bool(6 ** 3 < 4 ** 4),
        },
        'pauli_best_finite_rate': {
            'qtilde_lower': '6^{1/2} from n=2 box',
            'theta_lower': '6^{1/4}',
            'comparison_qtilde': '6^{1/2} < 2^{4/3}  <=>  6^3 < 2^8',
            'lhs_cube': 6 ** 3,
            'rhs_power8': 2 ** 8,
            'holds': bool(6 ** 3 < 2 ** 8),
        },
    }


# ---------------------------------------------------------------------------
# Structured caps and candidate necessary conditions
# ---------------------------------------------------------------------------

def max_r_x_diagonal(N):
    best = 0
    for r in range(1, N + 1):
        lhs = r * ceil_div(N, 2 * N - 2 * r + 1)
        if lhs <= N:
            best = r
    return best


def structured_caps_table():
    rows = []
    ms = [2, 3, 4, 6, 8]
    for m in ms:
        N = 2 ** m
        n = m // 2 if m % 2 == 0 else None
        monomial_exp2 = (N + 2) // 3
        monomial_general = (N + 1) // 2
        monomial_cap = min(monomial_exp2, monomial_general)
        class_diag = N // 2
        x_diag = max_r_x_diagonal(N)
        sqrt_cap = 2 ** (m // 2) if m % 2 == 0 else None
        pair_class_char = min(m + 1, 2 ** (m - 1))
        one_sided_char = (N + 1) // 2
        crossing = rmax_crossing(N)
        trivial_d_minus_2 = (4 ** n - 2) if n is not None else None
        pauli_quadratic = (
            2 ** (n - 1) * (2 ** n + 1) - 1 if n is not None else None
        )
        thresh = min_r_cube_gt(4 ** m)
        excluded = []
        if thresh > monomial_cap:
            excluded.append('monomial_box_exp2')
        if thresh > class_diag:
            excluded.append('class_structured_or_output_diagonal')
        if thresh > x_diag:
            excluded.append('x_diagonal')
        if sqrt_cap is not None and thresh > sqrt_cap:
            excluded.append('sqrt_families')
        if thresh > pair_class_char:
            excluded.append('pair_class_character')
        if thresh > one_sided_char:
            excluded.append('one_sided_character_rowspace')
        if thresh > crossing:
            excluded.append('crossing_sylvester')
        if pauli_quadratic is not None and thresh > pauli_quadratic:
            excluded.append('pauli_quadratic_contraction')
        rows.append({
            'm': m,
            'N': N,
            'tensor_n': n,
            'threshold_r_for_finite_rate_improvement': thresh,
            'monomial_box_exp2_cap': monomial_exp2,
            'monomial_box_general_cap': monomial_general,
            'monomial_box_cap': monomial_cap,
            'class_structured_or_output_diagonal_cap': class_diag,
            'x_diagonal_cap': x_diag,
            'sqrt_families_cap': sqrt_cap,
            'pair_class_character_cap': pair_class_char,
            'one_sided_character_cap': one_sided_char,
            'crossing_cap': crossing,
            'trivial_D_minus_2_cap': trivial_d_minus_2,
            'pauli_quadratic_cap': pauli_quadratic,
            'structured_caps_excluding_threshold': excluded,
        })
    return rows


def dimension_case_table(N, r, x_diag_cap, class_diag_cap, list_limit=200):
    """Exact surviving (d,d') pairs under slice-dimension necessary conditions.

    Conditions used (independently recomputed committed CTN4-1/CTN4-3):
    r <= d,d' <= N; d + d' <= N + r; if d = r then r <= x_diag_cap;
    if d' = r then r <= class_diag_cap.  The consequences d = N => d' = r
    and d' = N => d = r are automatic from the inequality.
    """
    total = 0
    pairs = []
    row_bounds = []
    for d in range(r, N + 1):
        if d == r and r > x_diag_cap:
            continue
        dmin = r
        dmax = min(N, N + r - d)
        if dmax < dmin:
            continue
        if dmin == r and r > class_diag_cap:
            dmin += 1
        if dmax < dmin:
            continue
        cnt = dmax - dmin + 1
        total += cnt
        row_bounds.append({'d': d, 'd_prime_min': dmin,
                           'd_prime_max': dmax, 'count': cnt})
        if len(pairs) < list_limit:
            for dp in range(dmin, dmax + 1):
                if len(pairs) < list_limit:
                    pairs.append([d, dp])
    return {
        'N': N,
        'r': r,
        'x_diag_cap': x_diag_cap,
        'class_diag_cap': class_diag_cap,
        'surviving_pair_count': total,
        'pairs': pairs,
        'pairs_truncated': bool(total > len(pairs)),
        'row_bounds': row_bounds,
        'row_bounds_count': len(row_bounds),
    }


def candidate_condition_tables():
    rows = []
    # trivial candidates: first r strictly above best certified rate at m
    for (m, n) in [(3, None), (4, 2), (6, 3), (8, 4)]:
        N = 2 ** m
        r = min_r_cube_gt(4 ** m)
        xdiag = max_r_x_diagonal(N)
        diag = N // 2
        case = dimension_case_table(N, r, xdiag, diag, list_limit=30)
        rows.append({
            'family': 'trivial',
            'm': m,
            'N': N,
            'tensor_n': n,
            'candidate_r': r,
            'monomial_box_cap': min((N + 2) // 3, (N + 1) // 2),
            'class_structured_cap': diag,
            'x_diagonal_cap': xdiag,
            'pair_class_character_cap': min(m + 1, 2 ** (m - 1)),
            'sqrt_families_cap': (
                2 ** (m // 2) if m % 2 == 0 else None
            ),
            'crossing_cap': rmax_crossing(N),
            'dimension_cases': case,
        })
    # Pauli candidates at n=2 (N=16): quadratic cap 9, crossing 11, r >= 7
    N = 16
    m = 4
    for r in [7, 8, 9]:
        case = dimension_case_table(N, r, N // 2, N // 2, list_limit=60)
        rows.append({
            'family': 'pauli',
            'm': m,
            'N': N,
            'tensor_n': 2,
            'candidate_r': r,
            'monomial_box_cap': min((N + 2) // 3, (N + 1) // 2),
            'class_structured_cap': N // 2,
            'x_diagonal_cap': N // 2,
            'pair_class_character_cap': min(m + 1, 2 ** (m - 1)),
            'sqrt_families_cap': 4,
            'crossing_cap': rmax_crossing(N),
            'pauli_quadratic_cap': 9,
            'dimension_cases': case,
        })
    return rows


# ---------------------------------------------------------------------------
# Lower-bound DP and tensor-product checks
# ---------------------------------------------------------------------------

def lower_bound_dp(blocks, nmax):
    """Max product over partitions of n using exact block ranks."""
    dp = [0] * (nmax + 1)
    choice = [None] * (nmax + 1)
    dp[0] = 1
    for n in range(1, nmax + 1):
        best = 0
        best_k = None
        for k, val in blocks.items():
            if k <= n and dp[n - k] * val > best:
                best = dp[n - k] * val
                best_k = k
        dp[n] = best
        choice[n] = best_k
    return dp[1:], choice[1:]


def lower_bounds_table(nmax=8):
    triv_blocks = {1: 2, 2: 6, 3: 16}
    pauli_blocks = {1: 2, 2: 6}
    triv_vals, triv_choice = lower_bound_dp(triv_blocks, nmax)
    pauli_vals, pauli_choice = lower_bound_dp(pauli_blocks, nmax)
    rows = []
    for i in range(nmax):
        n = i + 1
        rows.append({
            'n': n,
            'N': 4 ** n,
            'trivial_lower': triv_vals[i],
            'trivial_last_block': triv_choice[i],
            'pauli_lower': pauli_vals[i],
            'pauli_last_block': pauli_choice[i],
            'target': target_value(n),
            'trivial_obstructed_by_lower': bool(triv_vals[i] < target_value(n)),
            'pauli_obstructed_by_lower': bool(pauli_vals[i] < target_value(n)),
        })
    return rows
