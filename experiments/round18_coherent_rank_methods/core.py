"""Exact core for Round-18 lane round18_coherent_rank_methods.

All central arithmetic is exact over Q (Python int and fractions.Fraction),
with F_2 bit labels for the group G = F_2^m.  There is no floating point, no
randomness, no wall clock and no sibling-lane import.  Bounded exact
computations certify finite facts only; symbolic proofs live in notes.md and
sections.py.
"""

from __future__ import annotations

from fractions import Fraction

# ---------------------------------------------------------------------------
# Exact helpers
# ---------------------------------------------------------------------------

def frac_str(x):
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    return f'{x.numerator}/{x.denominator}'


def comb_int(n, k):
    if k < 0 or k > n:
        return 0
    k = min(k, n - k)
    num = 1
    den = 1
    for i in range(1, k + 1):
        num *= n - k + i
        den *= i
    return num // den


def transpose(A):
    return [[A[i][j] for i in range(len(A))] for j in range(len(A[0]))]


def mat_mul(A, B):
    rows = len(A)
    inner = len(B)
    cols = len(B[0])
    out = [[0] * cols for _ in range(rows)]
    for i in range(rows):
        Ai = A[i]
        for k in range(inner):
            aik = Ai[k]
            if aik == 0:
                continue
            Bk = B[k]
            Oi = out[i]
            for j in range(cols):
                Oi[j] += aik * Bk[j]
    return out


def zeros(rows, cols):
    return [[0] * cols for _ in range(rows)]


def identity(n):
    return [[1 if i == j else 0 for j in range(n)] for i in range(n)]


def mat_rank_q(M):
    """Exact rank over Q via Fraction Gaussian elimination."""
    if not M or not M[0]:
        return 0
    A = [[Fraction(x) for x in row] for row in M]
    rows = len(A)
    cols = len(A[0])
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


# ---------------------------------------------------------------------------
# Group labels, characters and phases
# ---------------------------------------------------------------------------

def chi(p, a):
    """Walsh character (-1)^{popcount(p & a)} on F_2^m."""
    return -1 if (bin(p & a).count('1') % 2) else 1


def base_pauli_phase(a2, b2):
    """Pauli cocycle on F_2^2 with two-bit labels a2,b2."""
    ah = (a2 >> 1) & 1
    bl = b2 & 1
    return -1 if (ah and bl) else 1


def group_phase(kind, m, a, b):
    """Phase of T_kind on F_2^m (pauli requires even m, block length 2)."""
    if kind == 'trivial':
        return 1
    if kind == 'pauli':
        if m % 2 != 0:
            raise ValueError('pauli phase requires even m')
        out = 1
        for j in range(m // 2):
            aa = (a >> (2 * j)) & 3
            bb = (b >> (2 * j)) & 3
            out *= base_pauli_phase(aa, bb)
        return out
    raise ValueError(kind)


# ---------------------------------------------------------------------------
# Target arithmetic, crossing bound and quadratic Pauli upper
# ---------------------------------------------------------------------------

def target_value(n):
    """Least r >= 1 with 16^n * r^3 > 729^n (exact binary search)."""
    rhs = 729 ** n
    lhs_coeff = 16 ** n
    lo, hi = 1, 1
    while lhs_coeff * hi ** 3 <= rhs:
        hi *= 2
    while lo < hi:
        mid = (lo + hi) // 2
        if lhs_coeff * mid ** 3 > rhs:
            hi = mid
        else:
            lo = mid + 1
    return lo


def target_table(nmax):
    rows = []
    for n in range(1, nmax + 1):
        r = target_value(n)
        ok_strict = 16 ** n * r ** 3 > 729 ** n
        ok_prev = (r == 1) or (16 ** n * (r - 1) ** 3 <= 729 ** n)
        rows.append({
            'n': n,
            'target': r,
            'strict_inequality_holds': bool(ok_strict),
            'minimality_inequality_holds': bool(ok_prev),
        })
    return rows


def rmax_from_N(N):
    """Largest integer r >= 0 with 2 r^2 - r <= N^2."""
    lo, hi = 0, N
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if 2 * mid * mid - mid <= N * N:
            lo = mid
        else:
            hi = mid - 1
    return lo


def rmax_crossing_n(n):
    return rmax_from_N(4 ** n)


def quadratic_pauli_upper(n):
    """Committed CALG-1 even-r bound Q(M_{2^n}) <= 2^{n-1}(2^n+1)-1."""
    return 2 ** (n - 1) * (2 ** n + 1) - 1


def trivial_d_minus_2(n):
    """Committed R18CGA-1 bound Q(T_trivial^{tensor n}) <= 4^n - 2."""
    return 4 ** n - 2


# ---------------------------------------------------------------------------
# Lower bounds via tensor decomposition into known small blocks
# ---------------------------------------------------------------------------

def lower_bound_dp(parts, max_m):
    """Exact max product over partitions of m using allowed (part, value).
    Returns list of (best_value, partition_witness) for m=0..max_m."""
    dp = [(0, []) for _ in range(max_m + 1)]
    dp[0] = (1, [])
    for m in range(1, max_m + 1):
        for p, val in parts:
            if m >= p and dp[m - p][0] > 0:
                cand = val * dp[m - p][0]
                if cand > dp[m][0]:
                    dp[m] = (cand, dp[m - p][1] + [p])
    return dp


def tensor_decomposition_lower_bounds(nmax):
    """Known exact blocks: m=2 value 2; m=3 value 4 (trivial only);
    m=4 value 6.  Return values and partitions for m = 2n, n=1..nmax."""
    trivial_parts = [(2, 2), (3, 4), (4, 6)]
    pauli_parts = [(2, 2), (4, 6)]
    triv_dp = lower_bound_dp(trivial_parts, 2 * nmax)
    pauli_dp = lower_bound_dp(pauli_parts, 2 * nmax)
    triv_rows = []
    pauli_rows = []
    for n in range(1, nmax + 1):
        m = 2 * n
        triv_rows.append({
            'n': n, 'm': m, 'lower': triv_dp[m][0],
            'partition': sorted(triv_dp[m][1]),
            'tensor': 'T_trivial',
        })
        pauli_rows.append({
            'n': n, 'm': m, 'lower': pauli_dp[m][0],
            'partition': sorted(pauli_dp[m][1]),
            'tensor': 'T_pauli',
        })
    return {'trivial': triv_rows, 'pauli': pauli_rows}


# ---------------------------------------------------------------------------
# Monomial / coordinate-box theorem and exact box certificates
# ---------------------------------------------------------------------------

def monomial_box_bound(N):
    """Exponent-2 monomial-box bound: 3(r-1) <= N-1, i.e. r <= (N+2)//3."""
    return (N + 2) // 3


def kleinberg_bound(n):
    """Tri-colored sum-free bound in F_2^{2n}: 6 C(2n, floor(2n/3))."""
    m = 2 * n
    return 6 * comb_int(m, m // 3)


def monomial_target_table(nmax=24):
    rows = []
    for n in range(1, nmax + 1):
        N = 4 ** n
        target = target_value(n)
        B = monomial_box_bound(N)
        K = kleinberg_bound(n)
        mixed = min(B, K)
        rows.append({
            'n': n,
            'N': N,
            'target': target,
            'box_bound': B,
            'box_obstructs': bool(B < target),
            'kleinberg_bound': K,
            'kleinberg_obstructs': bool(K < target),
            'min_bound': mixed,
            'min_obstructs': bool(mixed < target),
        })
    return rows


def box_matching_report(kind, m, A, B, C):
    """Exact report for a coordinate box in F_2^m on T_kind."""
    N = 1 << m
    r = len(A)
    valid_sets = (
        len(B) == r and len(C) == r
        and len(set(A)) == r and len(set(B)) == r and len(set(C)) == r
        and all(0 <= x < N for x in list(A) + list(B) + list(C))
    )
    report = {'kind': kind, 'm': m, 'N': N, 'r': r, 'valid_sets': bool(valid_sets)}
    if not valid_sets:
        report['valid'] = False
        return report
    C_index = {c: i for i, c in enumerate(C)}
    triples = []
    for ia, a in enumerate(A):
        for ib, b in enumerate(B):
            c = a ^ b
            if c in C_index:
                triples.append({
                    'ia': ia, 'ib': ib, 'ic': C_index[c],
                    'a': a, 'b': b, 'c': c, 'coef': group_phase(kind, m, a, b),
                })
    used_a = sorted(t['ia'] for t in triples)
    used_b = sorted(t['ib'] for t in triples)
    used_c = sorted(t['ic'] for t in triples)
    perfect = (
        len(triples) == r
        and used_a == list(range(r))
        and used_b == list(range(r))
        and used_c == list(range(r))
    )
    report['triples'] = triples
    report['perfect_matching'] = bool(perfect)
    report['valid'] = bool(perfect)
    if not perfect:
        report['contraction_equals_unit'] = False
        return report
    triples_sorted = sorted(triples, key=lambda t: t['ia'])
    A0 = zeros(r, N)
    A1 = zeros(r, N)
    A2 = zeros(r, N)
    A3 = zeros(r, N)
    for i, t in enumerate(triples_sorted):
        A0[i][t['a']] = Fraction(1)
        A1[i][t['b']] = Fraction(1)
        A2[i][t['c']] = Fraction(1)
        A3[i][t['c']] = Fraction(1, t['coef'])
    maps = [A0, A1, A2, A3]
    maps_rank = [mat_rank_q(M) for M in maps]
    report['ordered_pairs'] = [
        [t['a'], t['b'], t['c'], t['coef']] for t in triples_sorted
    ]
    report['maps_rank'] = maps_rank
    report['contraction_equals_unit'] = direct_contraction_equals_unit(
        kind, m, maps, r)
    return report


def direct_contraction_equals_unit(kind, m, maps, r):
    """Exact check (A_0 x A_1 x A_2 x A_3) T_kind == <r>_4 over Q."""
    N = 1 << m
    acc = {}
    for a in range(N):
        for b in range(N):
            c = a ^ b
            coef = Fraction(group_phase(kind, m, a, b))
            labs = (a, b, c, c)
            cols = []
            feasible = True
            for q in range(4):
                M = maps[q]
                col = [(i, M[i][labs[q]]) for i in range(r)
                       if M[i][labs[q]] != 0]
                if not col:
                    feasible = False
                    break
                cols.append(col)
            if not feasible:
                continue
            for i, vi in cols[0]:
                for j, vj in cols[1]:
                    for k, vk in cols[2]:
                        for l, vl in cols[3]:
                            key = (i, j, k, l)
                            acc[key] = acc.get(key, Fraction(0)) + (
                                coef * vi * vj * vk * vl)
    acc = {k: v for k, v in acc.items() if v != 0}
    unit = {(j, j, j, j): Fraction(1) for j in range(r)}
    return acc == unit


# ---------------------------------------------------------------------------
# Character certificate at N=8 and character-row diagnostics
# ---------------------------------------------------------------------------

N8_P = [3, 5, 6, 7]
N8_PAIRS = [(0, 4), (1, 3), (6, 7), (2, 5)]
N8_LAMBDA = {
    0: Fraction(1, 16), 4: Fraction(1, 16),
    1: Fraction(-1, 16), 3: Fraction(-1, 16),
    6: Fraction(1, 16), 7: Fraction(1, 16),
    2: Fraction(-1, 16), 5: Fraction(1, 16),
}


def character_rows(N, p_list):
    return [[Fraction(chi(p, a)) for a in range(N)] for p in p_list]


def build_n8_certificate():
    N = 8
    r = 4
    P = character_rows(N, N8_P)
    Q = [row[:] for row in P]
    A2 = zeros(r, N)
    A3 = zeros(r, N)
    for j, (c1, c2) in enumerate(N8_PAIRS):
        A2[j][c1] = N8_LAMBDA[c1]
        A2[j][c2] = N8_LAMBDA[c2]
        A3[j][c1] = Fraction(1)
        A3[j][c2] = Fraction(1)
    maps = [P, Q, A2, A3]
    contraction_ok = direct_contraction_equals_unit('trivial', 3, maps, r)
    # x_c = P S_c Q^T (trivial group algebra on F_2^3)
    x_diag_values = []
    offdiag_zero = True
    for c in range(N):
        S = [[1 if (a ^ b) == c else 0 for b in range(N)] for a in range(N)]
        x = mat_mul(mat_mul(P, S), transpose(Q))
        diag = [x[i][i] for i in range(r)]
        x_diag_values.append(diag)
        if any(x[i][j] != 0 for i in range(r) for j in range(r) if i != j):
            offdiag_zero = False
    diag_formula_ok = True
    for c in range(N):
        for i in range(r):
            if x_diag_values[c][i] != Fraction(N * chi(N8_P[i], c)):
                diag_formula_ok = False
    # span of diagonal x_c equals all diagonal matrices iff these vectors span
    diag_vec_rank = mat_rank_q(x_diag_values)
    # w_c = (A_2 e_c)(A_3 e_c)^T (here A2 = party 2, A3 = party 3)
    block_sizes = []
    for i in range(r):
        block_sizes.append(sum(1 for c in range(N)
                               if A2[i][c] != 0 and A3[i][c] != 0))
    # for each i, A_2 D_i A_3^T = E_ii with D_i = diag(N chi_{p_i}(c))
    sylvester_ok = True
    for i in range(r):
        D_i = [[Fraction(N * chi(N8_P[i], cc)) if rr == cc else Fraction(0)
                for cc in range(N)] for rr in range(N)]
        prod = mat_mul(mat_mul(A2, D_i), transpose(A3))
        target = [[Fraction(1) if (rr == i and cc == i) else Fraction(0)
                   for cc in range(r)] for rr in range(r)]
        if prod != target:
            sylvester_ok = False
    return {
        'N': N, 'm': 3, 'r': r,
        'characters': N8_P,
        'pairs': [list(p) for p in N8_PAIRS],
        'lambda': {str(k): frac_str(v) for k, v in N8_LAMBDA.items()},
        'direct_contraction_equals_unit': bool(contraction_ok),
        'x_c_diagonal': bool(offdiag_zero),
        'x_diag_formula_N_chi': bool(diag_formula_ok),
        'diag_value_span_rank': diag_vec_rank,
        'block_sizes': block_sizes,
        'all_blocks_ge_2': bool(all(s >= 2 for s in block_sizes)),
        'A2_D_i_A3T_equals_Eii': bool(sylvester_ok),
        'D_i_rank': N,
        'sylvester_2r_minus_N': 2 * r - N,
        'sylvester_bound_holds': bool(1 >= 2 * r - N),
        'r_equals_N_over_2': bool(2 * r == N),
    }


def character_row_n4_check():
    """Explicit N=4, r=2 character-row algebra check (trivial tensor)."""
    N = 4
    r = 2
    p_list = [0, 1]
    P = character_rows(N, p_list)
    Q = [row[:] for row in P]
    x_diag_values = []
    offdiag_zero = True
    for c in range(N):
        S = [[1 if (a ^ b) == c else 0 for b in range(N)] for a in range(N)]
        x = mat_mul(mat_mul(P, S), transpose(Q))
        x_diag_values.append([x[i][i] for i in range(r)])
        if any(x[i][j] != 0 for i in range(r) for j in range(r) if i != j):
            offdiag_zero = False
    formula_ok = all(
        x_diag_values[c][i] == Fraction(N * chi(p_list[i], c))
        for c in range(N) for i in range(r)
    )
    return {
        'N': N, 'r': r, 'characters': p_list,
        'x_c_diagonal': bool(offdiag_zero),
        'x_diag_formula_N_chi': bool(formula_ok),
        'diag_value_span_rank': mat_rank_q(x_diag_values),
        'D_i_rank': N,
        'sylvester_2r_minus_N': 2 * r - N,
        'sylvester_bound_holds': bool(1 >= 2 * r - N),
        'r_equals_N_over_2': bool(2 * r == N),
    }


def mixing_lemma_grid_check():
    """r=2 exact grid check of: C D M diagonal for all diagonal D iff C,M
    are matching weighted permutations.  Grid entries in {-1,0,1}."""
    vals = [-1, 0, 1]

    def det2(M):
        return M[0][0] * M[1][1] - M[0][1] * M[1][0]

    def is_diag(M):
        return all(M[i][j] == 0 for i in range(2) for j in range(2) if i != j)

    def matching(C, M):
        for k in range(2):
            col = [C[i][k] for i in range(2)]
            row = [M[k][j] for j in range(2)]
            sc = [i for i, x in enumerate(col) if x != 0]
            sm = [j for j, x in enumerate(row) if x != 0]
            if len(sc) != 1 or len(sm) != 1 or sc[0] != sm[0]:
                return False
        return True

    invertible = []
    for a in vals:
        for b in vals:
            for c in vals:
                for d in vals:
                    M = [[a, b], [c, d]]
                    if det2(M) != 0:
                        invertible.append(M)
    ok = True
    satisfying = 0
    total = 0
    for C in invertible:
        for M in invertible:
            total += 1
            cond = True
            for k in range(2):
                D = [[1 if (i == k and j == k) else 0 for j in range(2)]
                     for i in range(2)]
                if not is_diag(mat_mul(mat_mul(C, D), M)):
                    cond = False
                    break
            mono = matching(C, M)
            if cond != mono:
                ok = False
            if cond:
                satisfying += 1
    return {
        'r': 2,
        'grid_entries': vals,
        'invertible_matrix_count': len(invertible),
        'pairs_checked': total,
        'pairs_satisfying_diagonal_condition': satisfying,
        'equivalence_holds': bool(ok),
    }


# ---------------------------------------------------------------------------
# Tensor square support checks and lower bound 16 at n=3
# ---------------------------------------------------------------------------

def tensor_square_support_check():
    """Verify T(G_3) tensor T(G_3) = T(G_6) on supports (trivial) and
    <4>_4 tensor <4>_4 = <16>_4; yields <16>_4 <= T_trivial^{tensor 3}."""
    N3 = 8
    def enc3(x, y):
        return x | (y << 3)

    t3_support = set()
    for a in range(N3):
        for b in range(N3):
            c = a ^ b
            t3_support.add((a, b, c, c))
    sq_support = set()
    for t1 in t3_support:
        for t2 in t3_support:
            sq_support.add((
                enc3(t1[0], t2[0]),
                enc3(t1[1], t2[1]),
                enc3(t1[2], t2[2]),
                enc3(t1[3], t2[3]),
            ))
    t6_support = set()
    for A in range(64):
        for B in range(64):
            C = A ^ B
            t6_support.add((A, B, C, C))
    tensor_square_ok = (sq_support == t6_support and len(t6_support) == 4096)

    unit4_sq = set()
    for i in range(4):
        for j in range(4):
            k = i | (j << 2)
            unit4_sq.add((k, k, k, k))
    unit16 = set((k, k, k, k) for k in range(16))
    unit_product_ok = (unit4_sq == unit16 and len(unit16) == 16)
    return {
        't3_support_size': len(t3_support),
        'square_support_size': len(sq_support),
        't6_support_size': len(t6_support),
        'T_G3_tensor_T_G3_equals_T_G6': bool(tensor_square_ok),
        'unit4_tensor_unit4_equals_unit16': bool(unit_product_ok),
        'lower_bound_n3_from_N8_square': 16,
    }


# ---------------------------------------------------------------------------
# Single-cut Sylvester caps, slice/partition/geometric caps
# ---------------------------------------------------------------------------

def aligned_cap(N):
    """Largest r with 2 r^2 - r <= 2 N^2 - N (aligned 2|2 cut of rank N)."""
    lo, hi = 0, N
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if 2 * mid * mid - mid <= 2 * N * N - N:
            lo = mid
        else:
            hi = mid - 1
    return lo


def single_cut_caps(N):
    return {
        'N': N,
        'singleton_triple_cut_rank_N_cap': N,
        'aligned_2_2_cut_rank_N_cap': aligned_cap(N),
        'crossing_2_2_cut_rank_N2_cap': rmax_from_N(N),
        'best_single_cut_cap': min(
            N, aligned_cap(N), rmax_from_N(N)),
    }


def single_cut_cap_table(nmax=8):
    return [dict(n=n, **single_cut_caps(4 ** n)) for n in range(1, nmax + 1)]


def geometric_rank_cap_after_contraction(kind, n):
    """Q(T_trivial^{tensor n}) <= D and Q(T_pauli^{tensor n}) <= ceil(3 m^2/4)
    with D = 4^n and m = 2^n, from committed duplicate-output contraction."""
    if kind == 'trivial':
        return 4 ** n
    if kind == 'pauli':
        m = 2 ** n
        return (3 * m * m + 3) // 4
    raise ValueError(kind)


def method_caps_table(nmax=8):
    rows = []
    for n in range(1, nmax + 1):
        N = 4 ** n
        rows.append({
            'n': n,
            'N': N,
            'flattening_min_cut_cap': N,
            'slice_rank_cap': N,
            'partition_rank_cap': N,
            'single_cut_sylvester_cap': rmax_from_N(N),
            'trivial_contraction_geometric_cap': geometric_rank_cap_after_contraction('trivial', n),
            'pauli_contraction_geometric_cap': geometric_rank_cap_after_contraction('pauli', n),
            'pauli_quadratic_cap': quadratic_pauli_upper(n),
            'monomial_box_cap': monomial_box_bound(N),
            'character_row_cap': N // 2,
        })
    return rows


def koszul_rankone_identity_table():
    """Exact binomial identity for the rank of K_p on a rank-one tensor:
    rank(omega -> omega wedge u on Lambda^p A) = C(a,p)-C(a-1,p-1)=C(a-1,p).
    This is a lower-bound (border-rank) direction, not an upper bound on Q."""
    rows = []
    ok = True
    for a in range(2, 7):
        for p in range(1, a):
            lhs = comb_int(a, p) - comb_int(a - 1, p - 1)
            rhs = comb_int(a - 1, p)
            if lhs != rhs:
                ok = False
            rows.append({'a': a, 'p': p, 'rank_one_rank': lhs,
                         'binom_a_minus_1_p': rhs})
    return {'identity_holds': bool(ok), 'rows': rows}


# ---------------------------------------------------------------------------
# CALG-1 multiset feasibility at m=64 and diagonal-incidence necessities
# ---------------------------------------------------------------------------

def m64_calg_multiset_check():
    items = [(33, 32, 1039), (32, 33, 1039), (32, 32, 1)]
    count = sum(c for _, _, c in items)
    max_sum = max(t + u for t, u, _ in items)
    sum_t = sum(Fraction(c, t) for t, u, c in items)
    sum_u = sum(Fraction(c, u) for t, u, c in items)
    bound = 64 * 65 // 2 - 1
    return {
        'r': 64,
        'multiset': [{'t': t, 'u': u, 'count': c} for t, u, c in items],
        'count': count,
        'max_t_plus_u': max_sum,
        't_plus_u_le_65': bool(max_sum <= 65),
        'sum_inv_t': frac_str(sum_t),
        'sum_inv_u': frac_str(sum_u),
        'sum_inv_t_le_64': bool(sum_t <= 64),
        'sum_inv_u_le_64': bool(sum_u <= 64),
        'calg_even_bound': bound,
        'attains_calg_bound': bool(count == bound),
    }


def diagonal_excess_table(nmax=8):
    """Necessary diagonal-incidence excess if r = target_n > N/2
    (committed CF2-1 theorem)."""
    rows = []
    for n in range(1, nmax + 1):
        N = 4 ** n
        target = target_value(n)
        if target > N // 2:
            rows.append({
                'n': n, 'N': N, 'target': target,
                'requires_sum_t_at_least': 2 * target,
                'excess_over_N': 2 * target - N,
                'some_slice_has_at_least_two_diagonal_entries': True,
            })
    return rows


# ---------------------------------------------------------------------------
# Full frontier table
# ---------------------------------------------------------------------------

def frontier_table(nmax=8, lower_bounds=None):
    if lower_bounds is None:
        lower_bounds = tensor_decomposition_lower_bounds(nmax)
    triv_lb = {row['n']: row['lower'] for row in lower_bounds['trivial']}
    pauli_lb = {row['n']: row['lower'] for row in lower_bounds['pauli']}
    rows = []
    for n in range(1, nmax + 1):
        N = 4 ** n
        target = target_value(n)
        rmax = rmax_from_N(N)
        triv_upper = min(rmax, trivial_d_minus_2(n))
        pauli_upper = min(rmax, quadratic_pauli_upper(n))
        if n == 1:
            # committed exact Q=2 for both twists; in-lane upper D-2=2
            triv_upper_exact = 2
            pauli_upper_exact = 2
        else:
            triv_upper_exact = triv_upper
            pauli_upper_exact = pauli_upper
        rows.append({
            'n': n,
            'N': N,
            'target': target,
            'trivial_lower': triv_lb[n],
            'trivial_upper': triv_upper_exact,
            'trivial_status': 'obstructed' if triv_upper_exact < target else 'open',
            'pauli_lower': pauli_lb[n],
            'pauli_upper': pauli_upper_exact,
            'pauli_status': 'obstructed' if pauli_upper_exact < target else 'open',
            'crossing_cap': rmax,
        })
    return rows
