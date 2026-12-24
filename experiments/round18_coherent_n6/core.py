"""Exact core for the Round-18 lane round18_coherent_n6.

All arithmetic is exact over Q (Python int and fractions.Fraction) and over
F_2 bit labels.  There is no floating point, no randomness, no wall clock and
no sibling-lane import.  Bounded exact computations certify finite facts only;
the symbolic proofs live in notes.md and sections.py.
"""

from __future__ import annotations

import math
from fractions import Fraction

# ---------------------------------------------------------------------------
# Exact linear algebra helpers (over Q)
# ---------------------------------------------------------------------------

def mat_rank(M):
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


def mat_mul(A, B):
    m, k, n = len(A), len(A[0]), len(B[0])
    return [[sum(A[i][t] * B[t][j] for t in range(k)) for j in range(n)]
            for i in range(m)]


def transpose(A):
    return [[A[i][j] for i in range(len(A))] for j in range(len(A[0]))]


def identity_matrix(n):
    return [[1 if i == j else 0 for j in range(n)] for i in range(n)]


def rank_over_f2_bitrows(rows, n):
    """Rank over F_2 of a list of integer bitmasks (each row an n-bit vector)."""
    basis = []
    for v in rows:
        x = v
        for b in basis:
            x = min(x, x ^ b)
        if x:
            basis.append(x)
            basis.sort(reverse=True)
    return len(basis)


# ---------------------------------------------------------------------------
# Twisted tensor families
# ---------------------------------------------------------------------------

def base_phase(kind, a, b):
    """Cocycle of T_trivial / T_pauli on labels a,b in {0,1,2,3}."""
    if kind == 'trivial':
        return 1
    if kind == 'pauli':
        return -1 if (((a >> 1) & 1) & (b & 1)) else 1
    raise ValueError(kind)


def power_phase(kind, A, B, n):
    """Cocycle of T_kind^{tensor n} under base-4 concatenation (first high)."""
    if kind == 'trivial':
        return 1
    if kind == 'pauli':
        out = 1
        for j in range(n):
            shift = 2 * (n - 1 - j)
            a = (A >> shift) & 3
            b = (B >> shift) & 3
            out *= base_phase('pauli', a, b)
        return out
    raise ValueError(kind)


def power_terms(kind, n):
    """Exact list of (a,b,c,d,coef) support terms of T_kind^{tensor n}."""
    N = 4 ** n
    out = []
    for A in range(N):
        for B in range(N):
            C = A ^ B
            out.append((A, B, C, C, power_phase(kind, A, B, n)))
    return out


def group_terms(m, kind='trivial'):
    """Support terms of T(F_2^m) = sum_{a,b} e_a e_b e_{a+b} e_{a+b}.

    For even m = 2n with kind='trivial' this is exactly T_trivial^{tensor n}.
    For kind='pauli' the two-bit-block phase chi_n is used (requires even m).
    """
    N = 1 << m
    out = []
    for a in range(N):
        for b in range(N):
            c = a ^ b
            if kind == 'trivial':
                coef = 1
            elif kind == 'pauli':
                if m % 2 != 0:
                    raise ValueError('pauli phase needs even m')
                coef = power_phase('pauli', a, b, m // 2)
            else:
                raise ValueError(kind)
            out.append((a, b, c, c, coef))
    return out


# ---------------------------------------------------------------------------
# Target arithmetic and crossing-cut r_max bound
# ---------------------------------------------------------------------------

def target_value(n):
    """least r >= 1 with 16^n r^3 > 729^n."""
    r = 1
    while (16 ** n) * (r ** 3) <= 729 ** n:
        r += 1
    return r


def target_table(nmax):
    rows = []
    for n in range(1, nmax + 1):
        r = target_value(n)
        rows.append({
            'n': n,
            'target': r,
            'above_strict': (16 ** n) * (r ** 3) > 729 ** n,
            'below_nonexclusive': (16 ** n) * ((r - 1) ** 3) <= 729 ** n,
        })
    return rows


def rmax_crossing(n):
    """Largest integer r with 2 r^2 - r <= 16^n (exact)."""
    N2 = 16 ** n
    r = (1 + math.isqrt(1 + 8 * N2)) // 4
    while 2 * (r + 1) ** 2 - (r + 1) <= N2:
        r += 1
    while 2 * r ** 2 - r > N2:
        r -= 1
    return r


def rmax_crossing_boundary(n):
    r = rmax_crossing(n)
    N2 = 16 ** n
    return {
        'n': n,
        'N': 4 ** n,
        'N_squared': N2,
        'rmax': r,
        'holds_at_rmax': 2 * r * r - r <= N2,
        'fails_at_rmax_plus_1': 2 * (r + 1) ** 2 - (r + 1) > N2,
    }


# ---------------------------------------------------------------------------
# Flattening rank profile and crossing-cut invertibility certificates
# ---------------------------------------------------------------------------

CUTS = ((0,), (1,), (2,), (3,), (0, 1), (0, 2), (0, 3))


def dense_flattening_rank(kind, n, cut):
    """Exact Q-rank of the flattening across `cut` (dense; only small n)."""
    terms = power_terms(kind, n)
    S = tuple(cut)
    comp = tuple(i for i in range(4) if i not in S)
    rows = {}
    cols = {}
    entries = []
    for (tup, coef) in [(t[:4], t[4]) for t in terms]:
        if coef == 0:
            continue
        rk = tuple(tup[i] for i in S)
        ck = tuple(tup[i] for i in comp)
        if rk not in rows:
            rows[rk] = len(rows)
        if ck not in cols:
            cols[ck] = len(cols)
        entries.append((rows[rk], cols[ck], coef))
    R, C = len(rows), len(cols)
    M = [[Fraction(0)] * C for _ in range(R)]
    for i, j, v in entries:
        M[i][j] += v
    return {
        'cut': list(cut),
        'rows_used': R,
        'cols_used': C,
        'terms': len(entries),
        'rank': mat_rank(M),
    }


def crossing_cut_bijection_certificate(kind, n):
    """Structural certificate that the {02}|{13} flattening is a weighted
    permutation, hence invertible of rank N^2 (any nonzero phase)."""
    N = 4 ** n
    terms = power_terms(kind, n)
    row_to_col = {}
    col_to_row = {}
    ok = True
    for (a, b, c, d, coef) in terms:
        if coef == 0:
            ok = False
            continue
        if c != d or c != (a ^ b):
            ok = False
        row = (a, c)          # parties 0 and 2
        col = (b, d)          # parties 1 and 3
        if row in row_to_col and row_to_col[row] != col:
            ok = False
        if col in col_to_row and col_to_row[col] != row:
            ok = False
        row_to_col[row] = col
        col_to_row[col] = row
    expected = N * N
    bijective = (
        ok
        and len(row_to_col) == expected
        and len(col_to_row) == expected
        and len(terms) == expected
    )
    return {
        'kind': kind,
        'n': n,
        'N': N,
        'support_size': len(terms),
        'expected_N_squared': expected,
        'distinct_rows': len(row_to_col),
        'distinct_cols': len(col_to_row),
        'weighted_permutation_bijection': bijective,
    }


def singleton_flattening_certificate(kind, n):
    """Structural certificate: singleton flattening has N rows with pairwise
    disjoint column supports and no zero row, hence rank exactly N."""
    N = 4 ** n
    terms = power_terms(kind, n)
    ok = True
    for party in range(4):
        row_cols = {a: set() for a in range(N)}
        for t in terms:
            a, b, c, d, coef = t
            tup = (a, b, c, d)
            key = tup[party]
            colkey = tuple(tup[i] for i in range(4) if i != party)
            # row projection must be full (all N labels) and rows disjoint
            row_cols[key].add(colkey)
        # disjointness: total distinct columns equals sum of row sizes
        total = sum(len(v) for v in row_cols.values())
        allcols = set()
        for v in row_cols.values():
            allcols |= v
        if not all(len(v) > 0 for v in row_cols.values()):
            ok = False
        if total != len(allcols):
            ok = False
    return {'kind': kind, 'n': n, 'N': N, 'rows_full_and_disjoint': ok}


# ---------------------------------------------------------------------------
# Box lower-bound certificates
# ---------------------------------------------------------------------------

def box_inside_terms(kind, n, box):
    A, B, C, D = [set(x) for x in box]
    terms = []
    for t in power_terms(kind, n):
        a, b, c, d, coef = t
        if a in A and b in B and c in C and d in D:
            terms.append(t)
    terms.sort()
    return terms


def contract_tensor(kind, n, maps):
    """Contract T_kind^{tensor n} by four local maps (r x N exact matrices).

    Output is a dict (j0,j1,j2,j3) -> Fraction for nonzero entries.
    """
    r = len(maps[0])
    terms = power_terms(kind, n)
    out = {}
    for j0 in range(r):
        row0 = maps[0][j0]
        for j1 in range(r):
            row1 = maps[1][j1]
            for j2 in range(r):
                row2 = maps[2][j2]
                for j3 in range(r):
                    row3 = maps[3][j3]
                    s = 0
                    for (a, b, c, d, coef) in terms:
                        v0 = row0[a]
                        if v0 == 0:
                            continue
                        v1 = row1[b]
                        if v1 == 0:
                            continue
                        v2 = row2[c]
                        if v2 == 0:
                            continue
                        v3 = row3[d]
                        if v3 == 0:
                            continue
                        s += v0 * v1 * v2 * v3 * coef
                    if s != 0:
                        out[(j0, j1, j2, j3)] = s
    return out


def verify_box(kind, n, box):
    """Verify that the coordinate box contracts to <r>_4 (matching box)."""
    terms = box_inside_terms(kind, n, box)
    r = len(terms)
    # party-wise injectivity
    injective = True
    for party in range(4):
        labels = [t[party] for t in terms]
        if len(set(labels)) != r:
            injective = False
    N = 4 ** n
    maps = [[[Fraction(0)] * N for _ in range(r)] for _ in range(4)]
    for j, t in enumerate(terms):
        maps[0][j][t[0]] = Fraction(1)
        maps[1][j][t[1]] = Fraction(1)
        maps[2][j][t[2]] = Fraction(1)
        maps[3][j][t[3]] = Fraction(1, t[4])  # absorb coefficient
    out = contract_tensor(kind, n, maps)
    expected = {(j, j, j, j): Fraction(1) for j in range(r)}
    return {
        'kind': kind,
        'n': n,
        'r': r,
        'inside_terms': len(terms),
        'party_injective_matching': injective,
        'contraction_equals_unit_tensor': out == expected,
        'terms': [(t[0], t[1], t[2], t[3], t[4]) for t in terms],
    }


N1_BOX = ([0, 1], [0, 2], [0, 3], [0, 3])
N2_BOX = ([0, 1, 2, 4, 8, 15], [0, 6, 9, 14, 13, 12],
          [0, 3, 5, 7, 10, 11], [0, 3, 5, 7, 10, 11])


def lower_bound_table(nmax):
    """Tensor-product lower bounds from certified n=1 (2) and n=2 (6) boxes."""
    base = {1: 2, 2: 6}
    out = {}
    for n in range(1, nmax + 1):
        if n in base:
            out[n] = base[n]
            continue
        best = 0
        for a in range(0, n + 1):
            for b in range(0, n + 1):
                if a + 2 * b == n:
                    best = max(best, (2 ** a) * (6 ** b))
        out[n] = best
    return out


# ---------------------------------------------------------------------------
# Pair-class character construction and its rank obstruction
# ---------------------------------------------------------------------------

def chi(p, a):
    """Character (-1)^{popcount(p & a)} of F_2^m."""
    return -1 if bin(p & a).count('1') % 2 else 1


def pair_class_point_matrix(p_list, deltas):
    """M[i][j] = popcount(p_i & delta_j) mod 2 over F_2."""
    return [[(p_list[i] & deltas[j]).bit_count() % 2
             for j in range(len(deltas))] for i in range(len(p_list))]


def pair_class_bound_table(mmax):
    """r <= min(m+1, 2^{m-1}) for pair-class character constructions."""
    rows = []
    for m in range(1, mmax + 1):
        rows.append({
            'm': m,
            'N': 1 << m,
            'm_plus_1': m + 1,
            'two_pow_m_minus_1': 1 << (m - 1),
            'r_max_pair_class': min(m + 1, 1 << (m - 1)),
        })
    return rows


def build_pair_class_maps(m, p_list, deltas, u_list):
    """Build exact local maps for the pair-class character construction.

    Classes are pairs C_j = {u_j, u_j ^ delta_j}; A0=A1 are character rows;
    A2 (party 2) carries lambda weights; A3 (party 3) carries indicators.
    """
    N = 1 << m
    r = len(p_list)
    pairs = [(u_list[j], u_list[j] ^ deltas[j]) for j in range(r)]
    used = [c for pr in pairs for c in pr]
    if len(set(used)) != 2 * r:
        raise ValueError('pairs not disjoint')
    A0 = [[Fraction(chi(p_list[i], a)) for a in range(N)] for i in range(r)]
    A1 = [row[:] for row in A0]
    A2 = [[Fraction(0)] * N for _ in range(r)]
    A3 = [[Fraction(0)] * N for _ in range(r)]
    for j, (u, v) in enumerate(pairs):
        i_other = 1 if j == 0 else 0
        s = chi(p_list[i_other], deltas[j])
        ratio = -s
        denom = N * chi(p_list[j], u) * (1 + ratio * chi(p_list[j], deltas[j]))
        lam_u = Fraction(1, denom)
        lam_v = lam_u * ratio
        if lam_u == 0 or lam_v == 0:
            raise ValueError('degenerate lambda')
        A2[j][u] = lam_u
        A2[j][v] = lam_v
        A3[j][u] = Fraction(1)
        A3[j][v] = Fraction(1)
    return [A0, A1, A2, A3], pairs


def verify_pair_class_construction(m, p_list, deltas, u_list):
    maps, pairs = build_pair_class_maps(m, p_list, deltas, u_list)
    r = len(p_list)
    terms = group_terms(m, 'trivial')
    # contract via direct support sum (reuse contract_tensor on group terms)
    out = {}
    for j0 in range(r):
        row0 = maps[0][j0]
        for j1 in range(r):
            row1 = maps[1][j1]
            for j2 in range(r):
                row2 = maps[2][j2]
                for j3 in range(r):
                    row3 = maps[3][j3]
                    s = 0
                    for (a, b, c, d, coef) in terms:
                        v0 = row0[a]
                        if v0 == 0:
                            continue
                        v1 = row1[b]
                        if v1 == 0:
                            continue
                        v2 = row2[c]
                        if v2 == 0:
                            continue
                        v3 = row3[d]
                        if v3 == 0:
                            continue
                        s += v0 * v1 * v2 * v3 * coef
                    if s != 0:
                        out[(j0, j1, j2, j3)] = s
    expected = {(j, j, j, j): Fraction(1) for j in range(r)}
    M = pair_class_point_matrix(p_list, deltas)
    row_masks = []
    for row in M:
        val = 0
        for j, bit in enumerate(row):
            if bit:
                val |= (1 << j)
        row_masks.append(val)
    rankM = rank_over_f2_bitrows(row_masks, r)
    return {
        'm': m,
        'N': 1 << m,
        'r': r,
        'characters': list(p_list),
        'deltas': list(deltas),
        'pairs': [list(pr) for pr in pairs],
        'M_rows_mod2': M,
        'rank_M_mod2': rankM,
        'contraction_equals_unit_tensor': out == expected,
        'nonzero_entries': len(out),
    }


# ---------------------------------------------------------------------------
# Class-structured N/2 theorem arithmetic
# ---------------------------------------------------------------------------

def class_structured_bound_table(nmax):
    """For N = 4^n, disjoint-class (selector-type) restrictions satisfy
    r <= (N+1)/2, i.e. r <= N/2 for even N."""
    rows = []
    for n in range(1, nmax + 1):
        N = 4 ** n
        rows.append({
            'n': n,
            'N': N,
            'half_N': N // 2,
            'singular_class_max_r': (N + 1) // 2,
            'claimed_max_r': N // 2,
            'tight_note': 'singleton class forces 2r+N-2N<=1; otherwise 2r<=N',
        })
    return rows


# ---------------------------------------------------------------------------
# Forward-lemma counterexample (reproduction, exact Q)
# ---------------------------------------------------------------------------

def forward_lemma_counterexample():
    """Reproduce the exact Mat_2 x Mat_2 counterexample to the construction
    lane's forward lemma span{u_c}=D_r: T_1=E11,T_2=E22,T_3=E11,
    u_1=E11+E12,u_2=E22,u_3=-E12."""
    # Represent 2x2 matrices as tuples of 4 Fractions (row-major).
    def E(i, j):
        M = [[0, 0], [0, 0]]
        M[i][j] = 1
        return M

    def add(A, B):
        return [[A[i][j] + B[i][j] for j in range(2)] for i in range(2)]

    def scale(A, s):
        return [[A[i][j] * s for j in range(2)] for i in range(2)]

    T = [E(0, 0), E(1, 1), E(0, 0)]
    u = [add(E(0, 0), E(0, 1)), E(1, 1), scale(E(0, 1), -1)]
    # sum_c T_c tensor u_c
    acc = [[0] * 4 for _ in range(4)]
    for c in range(3):
        for i in range(2):
            for j in range(2):
                for x in range(2):
                    for y in range(2):
                        acc[i * 2 + j][x * 2 + y] += T[c][i][j] * u[c][x][y]
    rhs = [[0] * 4 for _ in range(4)]
    # E11 tensor E11 + E22 tensor E22
    rhs[0][0] += 1
    rhs[3][3] += 1
    # flatten u_c to vectors and compute span dimension
    flats = [[u[c][i][j] for i in range(2) for j in range(2)] for c in range(3)]
    span_rank = mat_rank([[flats[c][t] for c in range(3)] for t in range(4)])
    # u_1 diagonal?
    u1 = u[0]
    u1_diagonal = (u1[0][1] == 0 and u1[1][0] == 0)
    return {
        'star_holds': acc == rhs,
        'lhs_equals_rhs': acc == rhs,
        'span_u_rank': span_rank,
        'dim_D_2': 2,
        'span_exceeds_D_2': span_rank > 2,
        'u_1_diagonal': u1_diagonal,
        'forward_lemma_false_for_this_data': acc == rhs and span_rank > 2,
    }


# ---------------------------------------------------------------------------
# CALG-1 necessary-condition ILP feasible points (r=64 witness for n=6)
# ---------------------------------------------------------------------------

def calg1_ilp_witness(r):
    """Explicit feasible (t_i,u_i) multiset of maximal size for the necessary
    conditions of the quadratic subrank bound: integers t,u in [1,r] with
    t+u <= r+1, sum 1/t <= r, sum 1/u <= r.  Returns None if r not modelled."""
    pairs = []
    if r == 2:
        pairs = [(1, 1)] * 2
    elif r == 4:
        pairs = [(3, 2)] * 4 + [(2, 3)] * 4 + [(2, 2)] * 1
    elif r == 8:
        # r+1=9; pairs (5,4),(4,5) cost 1/5+1/4=9/20; budgets 8
        a = 0
        s = Fraction(1, 5) + Fraction(1, 4)
        a = int(Fraction(r) / s)
        pairs = [(5, 4)] * a + [(4, 5)] * a
        # try to add (4,4) pairs while budgets allow
        ts = sum(Fraction(1, t) for t, u in pairs)
        us = sum(Fraction(1, u) for t, u in pairs)
        while ts + Fraction(1, 4) <= r and us + Fraction(1, 4) <= r:
            pairs.append((4, 4))
            ts += Fraction(1, 4)
            us += Fraction(1, 4)
    elif r == 16:
        s = Fraction(1, 9) + Fraction(1, 8)
        a = int(Fraction(r) / s)
        pairs = [(9, 8)] * a + [(8, 9)] * a
        ts = sum(Fraction(1, t) for t, u in pairs)
        us = sum(Fraction(1, u) for t, u in pairs)
        while ts + Fraction(1, 8) <= r and us + Fraction(1, 8) <= r:
            pairs.append((8, 8))
            ts += Fraction(1, 8)
            us += Fraction(1, 8)
    elif r == 64:
        pairs = ([(33, 32)] * 1039 + [(32, 33)] * 1039 + [(32, 32)] * 1)
    else:
        return None
    n = len(pairs)
    tsum = sum(Fraction(1, t) for t, u in pairs)
    usum = sum(Fraction(1, u) for t, u in pairs)
    analytic = r * (r + 1) // 2 - 1 if r % 2 == 0 else r * (r + 1) // 2
    return {
        'r': r,
        'n_pairs': n,
        'analytic_bound': analytic,
        'attains_analytic': n == analytic,
        'within_bounds': all(1 <= t <= r and 1 <= u <= r for t, u in pairs),
        't_plus_u_le_r_plus_1': all(t + u <= r + 1 for t, u in pairs),
        't_sum_le_r': tsum <= r,
        'u_sum_le_r': usum <= r,
        't_sum_excerpt': str(tsum),
        'u_sum_excerpt': str(usum),
    }


# ---------------------------------------------------------------------------
# Character-diagonal ansatz Sylvester table
# ---------------------------------------------------------------------------

def character_ansatz_table(N):
    """Necessary condition 2r-N <= 1 for the character-diagonal ansatz."""
    allowed = [r for r in range(1, N + 1) if 2 * r - N <= 1]
    excluded = [r for r in range(1, N + 1) if 2 * r - N > 1]
    return {
        'N': N,
        'max_allowed_r': max(allowed) if allowed else 0,
        'excluded_r': excluded,
        'excludes_above_Nhalf': all(r > N // 2 for r in excluded) if N % 2 == 0 else None,
    }
