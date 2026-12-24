"""Exact core for the Round-18 lane round18_coherent_frontier2.

All central arithmetic is exact over Q (Python int and fractions.Fraction)
and F_2 bit labels.  There is no floating point, no randomness, no wall clock
and no sibling-lane import.  Bounded exact computations certify finite facts
only; the symbolic proofs live in notes.md and sections.py.
"""

from __future__ import annotations

import itertools
import math
from fractions import Fraction

# ---------------------------------------------------------------------------
# Exact linear algebra helpers over Q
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


def transpose(A):
    return [[A[i][j] for i in range(len(A))] for j in range(len(A[0]))]


def frac_str(fr):
    """Canonical string for a Fraction (integers as plain integers)."""
    fr = Fraction(fr)
    if fr.denominator == 1:
        return str(fr.numerator)
    return f'{fr.numerator}/{fr.denominator}'


def ceil_fraction(fr):
    """Exact ceiling of a Fraction as an int (no floats)."""
    fr = Fraction(fr)
    return -((-fr.numerator) // fr.denominator)


# ---------------------------------------------------------------------------
# Group tensors T_omega on G = F_2^m
# ---------------------------------------------------------------------------

def chi(p, a):
    """Walsh character (-1)^{popcount(p & a)}."""
    return -1 if bin(p & a).count('1') % 2 else 1


def base_phase(kind, a, b):
    if kind == 'trivial':
        return 1
    if kind == 'pauli':
        return -1 if (((a >> 1) & 1) & (b & 1)) else 1
    raise ValueError(kind)


def group_phase(kind, m, a, b):
    """Phase of T_kind on F_2^m for even m (block length 2)."""
    if kind == 'trivial':
        return 1
    if kind == 'pauli':
        if m % 2 != 0:
            raise ValueError('pauli phase needs even m')
        out = 1
        for j in range(m // 2):
            shift = 2 * (m // 2 - 1 - j)
            aa = (a >> shift) & 3
            bb = (b >> shift) & 3
            out *= base_phase('pauli', aa, bb)
        return out
    raise ValueError(kind)


def group_terms(m, kind):
    """Exact support terms (a,b,c,d,coef) of T_kind on F_2^m."""
    N = 1 << m
    out = []
    for a in range(N):
        for b in range(N):
            c = a ^ b
            out.append((a, b, c, c, group_phase(kind, m, a, b)))
    return out


# ---------------------------------------------------------------------------
# Target arithmetic, crossing bound and quadratic Pauli upper
# ---------------------------------------------------------------------------

def target_value(n):
    """Least r >= 1 with 16^n r^3 > 729^n (exact binary search)."""
    A = 16 ** n
    B = 729 ** n
    lo, hi = 1, 1
    while A * (hi ** 3) <= B:
        hi *= 2
    while lo < hi:
        mid = (lo + hi) // 2
        if A * (mid ** 3) > B:
            hi = mid
        else:
            lo = mid + 1
    return lo


def target_table(nmax):
    rows = []
    for n in range(1, nmax + 1):
        r = target_value(n)
        rows.append({
            'n': n,
            'target': r,
            'strict_above': (16 ** n) * (r ** 3) > 729 ** n,
            'nonexclusive_below': (16 ** n) * ((r - 1) ** 3) <= 729 ** n,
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


def rmax_boundary(n):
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


def pauli_quadratic_upper(n):
    """2^{n-1}(2^n + 1) - 1: quadratic bound on Q(M_{2^n}) for even m=2^n."""
    m = 2 ** n
    return m * (m + 1) // 2 - 1


def trivial_upper(n):
    return min(4 ** n - 1, rmax_crossing(n))


def pauli_upper(n):
    return min(4 ** n - 1, rmax_crossing(n), pauli_quadratic_upper(n))


def max_lower(nmax, stones):
    """Tensor-product DP: maximise product of stone values with total n."""
    best = [0] * (nmax + 1)
    best[0] = 1
    for n in range(1, nmax + 1):
        val = 0
        for k, r in stones.items():
            if k <= n and best[n - k]:
                val = max(val, best[n - k] * r)
        best[n] = val
    return best


def lower_bounds_table(nmax):
    """Certified lower bounds for T_trivial and T_pauli towers.

    Stones: n=1 box size 2, n=2 box size 6, and for trivial n=3 the
    squared N=8 rational certificate (16 = 4^2) which is re-certified in
    the lane.  Pauli stones are 2 and 6 only.
    """
    trivial = max_lower(nmax, {1: 2, 2: 6, 3: 16})
    pauli = max_lower(nmax, {1: 2, 2: 6})
    return {'trivial': trivial, 'pauli': pauli}


def kleinberg_monomial_upper(n):
    """Kleinberg bound 6 * C(2n, floor(2n/3)) for tri-colored sum-free sets."""
    m = 2 * n
    return 6 * math.comb(m, m // 3)


# ---------------------------------------------------------------------------
# Exact contraction helpers for group tensors
# ---------------------------------------------------------------------------

def contract_sparse(maps, terms):
    """Contract `terms` with sparse maps; maps[party] is list of dicts."""
    r = len(maps[0])
    out = {}
    for (a, b, c, d, coef) in terms:
        coords = (a, b, c, d)
        rows = []
        for party in range(4):
            mp = maps[party]
            rows.append([i for i in range(r) if mp[i].get(coords[party], 0) != 0])
        for i0 in rows[0]:
            v0 = maps[0][i0].get(a, 0)
            for i1 in rows[1]:
                v1 = maps[1][i1].get(b, 0)
                vv01 = v0 * v1
                if vv01 == 0:
                    continue
                for i2 in rows[2]:
                    v2 = maps[2][i2].get(c, 0)
                    vv012 = vv01 * v2
                    if vv012 == 0:
                        continue
                    for i3 in rows[3]:
                        v3 = maps[3][i3].get(d, 0)
                        v = vv012 * v3 * coef
                        if v:
                            key = (i0, i1, i2, i3)
                            out[key] = out.get(key, Fraction(0)) + v
    return {k: v for k, v in out.items() if v != 0}


def dense_to_sparse(rows):
    """Convert a list of dense Fraction rows to list of sparse dicts."""
    out = []
    for row in rows:
        d = {}
        for j, v in enumerate(row):
            if v != 0:
                d[j] = Fraction(v)
        out.append(d)
    return out


def selectors_from_box(A, B, C):
    """Selector maps for a coordinate box (party 2 and 3 both use C)."""
    def mk(sel):
        mp = []
        for coord in sel:
            mp.append({coord: Fraction(1)})
        return mp
    return [mk(A), mk(B), mk(C), mk(C)]


def contract_box(kind, m, A, B, C):
    """Exact contraction of a coordinate box to <r>_4 for T_kind on F_2^m."""
    terms = group_terms(m, kind)
    A = list(A)
    B = list(B)
    C = list(C)
    r = len(C)
    sel = [t for t in terms
           if t[0] in A and t[1] in B and t[2] in C and t[3] in C]
    matching = (
        len(sel) == r
        and len({t[0] for t in sel}) == r
        and len({t[1] for t in sel}) == r
        and len({t[2] for t in sel}) == r
        and len({t[3] for t in sel}) == r
    )
    maps = selectors_from_box(A, B, C)
    # absorb the coefficient of each matched term into party 3
    if matching:
        maps[3] = [{} for _ in range(r)]
        for j, t in enumerate(sel):
            maps[3][j][t[3]] = Fraction(1, t[4])
    out = contract_sparse(maps, terms)
    diagonal = {(j, j, j, j): Fraction(1) for j in range(r)}
    return {
        'r': r,
        'selected_terms': [list(t) for t in sel],
        'matching': matching,
        'contraction_ok': out == diagonal,
        'output_support': len(out),
    }


def box_matching_valid(m, A, B, C):
    """Check the tri-colored (monomial box) matching condition."""
    A = list(A)
    B = list(B)
    C = list(C)
    r = len(A)
    if len(B) != r or len(C) != r or len(set(A)) != r:
        return False
    if len(set(B)) != r or len(set(C)) != r:
        return False
    for i, a in enumerate(A):
        for j, b in enumerate(B):
            in_c = (a ^ b) in C
            if in_c != (i == j):
                return False
    return True


def box_max_group(m):
    """Exact monomial/coordinate-box maximum for T(F_2^m), m in {2,3}.

    Bounded exact enumeration (declared cap m <= 3).  A valid box is a
    tri-colored sum-free matching (A,B,C) of common size r.
    """
    if m > 3:
        raise ValueError('declared cap: box enumeration only for m <= 3')
    N = 1 << m
    bound = (N + 1) // 2
    checked = 0
    for r in range(bound, 0, -1):
        subsets = list(itertools.combinations(range(N), r))
        for A in subsets:
            for B in subsets:
                # a valid box induces a bijection pi: A -> B
                for perm in itertools.permutations(B):
                    checked += 1
                    sums = tuple(a ^ b for a, b in zip(A, perm))
                    if len(set(sums)) != r:
                        continue
                    C = tuple(sorted(sums))
                    if box_matching_valid(m, A, B, C):
                        return {
                            'm': m,
                            'N': N,
                            'bound_N_plus_1_over_2': bound,
                            'max_r': r,
                            'example': {'A': list(A), 'B': list(B),
                                        'C': list(C)},
                            'matchings_checked': checked,
                        }
    return {'m': m, 'N': N, 'bound_N_plus_1_over_2': bound,
            'max_r': 0, 'example': None, 'matchings_checked': checked}


# ---------------------------------------------------------------------------
# N=8 rational saturation certificate and output-slice diagonal counts
# ---------------------------------------------------------------------------

def build_n8_saturation_certificate():
    """Exact rational <4>_4 <= T(G_3) certificate (characters + pairs)."""
    m = 3
    N = 8
    r = 4
    p_list = [3, 5, 6, 7]
    deltas = [4, 2, 1, 7]
    u_list = [0, 1, 6, 2]
    pairs = [(u_list[j], u_list[j] ^ deltas[j]) for j in range(r)]
    A0 = [[Fraction(chi(p_list[i], a)) for a in range(N)]
          for i in range(r)]
    A1 = [row[:] for row in A0]
    A2 = [[Fraction(0)] * N for _ in range(r)]
    A3 = [[Fraction(0)] * N for _ in range(r)]
    lambdas = []
    for j, (u, v) in enumerate(pairs):
        i_other = 1 if j == 0 else 0
        s = chi(p_list[i_other], deltas[j])
        ratio = -s
        denom = N * chi(p_list[j], u) * (
            1 + ratio * chi(p_list[j], deltas[j]))
        lam_u = Fraction(1, denom)
        lam_v = lam_u * ratio
        lambdas.append([frac_str(lam_u), frac_str(lam_v)])
        A2[j][u] = lam_u
        A2[j][v] = lam_v
        A3[j][u] = Fraction(1)
        A3[j][v] = Fraction(1)
    maps = [dense_to_sparse(A0), dense_to_sparse(A1),
            dense_to_sparse(A2), dense_to_sparse(A3)]
    terms = group_terms(m, 'trivial')
    out = contract_sparse(maps, terms)
    diagonal = {(j, j, j, j): Fraction(1) for j in range(r)}
    return {
        'm': m,
        'N': N,
        'r': r,
        'p_list': p_list,
        'deltas': deltas,
        'u_list': u_list,
        'pairs': [list(pr) for pr in pairs],
        'lambdas': lambdas,
        'contraction_ok': out == diagonal,
        'output_nonzero_entries': len(out),
        'A2': A2,
        'A3': A3,
    }


def slices_t_c(A2, A3):
    """For output maps A2,A3 (r x N), return t_c = #nonzero diagonal entries
    of w_c = (A2 e_c)(A3 e_c)^T, i.e. #{i : A2[i][c] * A3[i][c] != 0}."""
    r = len(A2)
    N = len(A2[0])
    t = []
    for c in range(N):
        cnt = 0
        for i in range(r):
            if Fraction(A2[i][c]) != 0 and Fraction(A3[i][c]) != 0:
                cnt += 1
        t.append(cnt)
    return t


def diagonal_classes(A2, A3):
    """Return S_i = {c : (w_c)_{ii} != 0} sizes and singleton info."""
    r = len(A2)
    N = len(A2[0])
    S = [[] for _ in range(r)]
    for c in range(N):
        for i in range(r):
            if Fraction(A2[i][c]) != 0 and Fraction(A3[i][c]) != 0:
                S[i].append(c)
    sizes = [len(s) for s in S]
    return {
        'class_sizes': sizes,
        'total_diagonal_incidences': sum(sizes),
        'any_singleton': any(sz == 1 for sz in sizes),
        'all_nonempty': all(sz >= 1 for sz in sizes),
        'disjoint': len(set(c for s in S for c in s)) == sum(sizes),
    }


def diagonal_sparsity_bound(N, r):
    """Return arithmetic bound r <= max((N+1)/2, total/2) helpers."""
    return {
        'singleton_bound_num': N + 1,
        'singleton_bound_den': 2,
        'r_le_half_N_plus_half': Fraction(r) <= Fraction(N + 1, 2),
    }


# ---------------------------------------------------------------------------
# Matrix multiplication tensor M_{b,a,c}: exact bounds and boxes
# ---------------------------------------------------------------------------

def verify_m_box(b, a, c, triples):
    """Verify that `triples` is a closed coordinate box in M_{b,a,c}.

    Returns exact contraction of the selected matrix-unit pairs to <r>_3.
    """
    triples = [tuple(t) for t in triples]
    r = len(triples)
    pairs0 = [(i, j) for i, j, k in triples]
    pairs1 = [(j, k) for i, j, k in triples]
    pairs2 = [(k, i) for i, j, k in triples]
    distinct = (
        len(set(triples)) == r
        and len(set(pairs0)) == r
        and len(set(pairs1)) == r
        and len(set(pairs2)) == r
    )
    t_of_0 = {p: t for t, p in enumerate(pairs0)}
    t_of_1 = {p: t for t, p in enumerate(pairs1)}
    t_of_2 = {p: t for t, p in enumerate(pairs2)}
    out = {}
    for i in range(b):
        for j in range(a):
            t0 = t_of_0.get((i, j))
            if t0 is None:
                continue
            for k in range(c):
                t1 = t_of_1.get((j, k))
                t2 = t_of_2.get((k, i))
                if t1 is None or t2 is None:
                    continue
                key = (t0, t1, t2)
                out[key] = out.get(key, 0) + 1
    expected = {(t, t, t): 1 for t in range(r)}
    return {
        'r': r,
        'distinct_pairs': distinct,
        'contraction_ok': out == expected,
        'output_support': len(out),
        'triples': [list(t) for t in triples],
    }


def m5_box_12():
    r = 5
    m = r - 1
    triples = []
    for i in range(1, r):
        pi = 1 + (i % m)
        triples.extend([(0, i, i), (i, 0, i), (i, pi, 0)])
    return triples


def m4_box_9():
    return [(0, 1, 1), (1, 0, 1), (1, 2, 0), (0, 2, 2), (2, 0, 2),
            (2, 3, 0), (0, 3, 3), (3, 0, 3), (3, 1, 0)]


def rect_box_7():
    return {
        (3, 4, 4): [(0, 0, 0), (0, 1, 1), (0, 2, 2), (1, 0, 3),
                    (1, 3, 1), (2, 1, 3), (2, 3, 0)],
        (4, 3, 4): [(0, 0, 0), (0, 1, 1), (1, 0, 2), (1, 2, 1),
                    (2, 0, 3), (3, 1, 2), (3, 2, 0)],
        (4, 4, 3): [(0, 0, 0), (0, 1, 1), (1, 0, 2), (1, 2, 1),
                    (2, 1, 2), (2, 2, 0), (3, 3, 0)],
    }


def quad_bound_exact(b, a, c):
    """Quadratic bound min over cyclic rotations, exact Fraction."""
    vals = []
    for (x, y, z) in ((b, a, c), (a, c, b), (c, b, a)):
        vals.append(Fraction((y + 1) * x * z, x + z))
    return min(vals)


def quad_bound_ceil(b, a, c):
    return ceil_fraction(quad_bound_exact(b, a, c))


def int_refinement_upper(b, a, c):
    """Integer refinement of the quadratic bound (exact int)."""
    best = None
    for (x, y, z) in ((b, a, c), (a, c, b), (c, b, a)):
        s = y + 1
        vals = []
        for j in range(y + 1):
            lhs = x * j * (j + 1) + z * (s - j) * (s - j - 1)
            vals.append(lhs // s)
        m = min(vals)
        best = m if best is None else min(best, m)
    return best


def slice_rank_upper(b, a, c):
    """Necessary rectangular slice-rank bound (exact int).

    From leg0 slices S(C) of M_{b,a,c} having rank c*rank(C):
    c*rank(C_t) <= c(a+b) - 2n + 1; with rank >= 1 gives
    2n <= c(a+b-1)+1, and cyclically.
    """
    ups = []
    for (x, y, z) in ((b, a, c), (a, c, b), (c, b, a)):
        ups.append((z * (x + y - 1) + 1) // 2)
    return min(ups)


_RECT_EXACT_ALL_GE2 = {
    (2, 2, 2): 2,
    (2, 2, 3): 3,
    (2, 2, 4): 4,
    (2, 3, 3): 4,
    (2, 3, 4): 4,
    (2, 4, 4): 5,
    (3, 3, 3): 6,
    (3, 3, 4): 6,
    (4, 4, 4): 9,
}


def committed_rect_lower(b, a, c):
    """Committed lower value from round18_mm_rank_sandwich table (text).

    Returns (lower, status) with status 'exact' or 'open'.
    """
    dims = sorted((b, a, c))
    if dims[0] == 1:
        # Theorem 4 min-dim-1 family: Q = second smallest dimension.
        return dims[1], 'exact'
    key = tuple(dims)
    if key == (3, 4, 4):
        return 7, 'open'
    if key in _RECT_EXACT_ALL_GE2:
        return _RECT_EXACT_ALL_GE2[key], 'exact'
    raise ValueError(key)


def rectangular_rows():
    rows = []
    for b in range(1, 5):
        for a in range(1, 5):
            for c in range(1, 5):
                q = quad_bound_exact(b, a, c)
                qc = ceil_fraction(q)
                ir = int_refinement_upper(b, a, c)
                sr = slice_rank_upper(b, a, c)
                ub = min(qc, ir)
                lower, status = committed_rect_lower(b, a, c)
                rows.append({
                    'dims': [b, a, c],
                    'quad_exact': frac_str(q),
                    'quad_ceil': qc,
                    'int_refinement': ir,
                    'slice_rank_upper': sr,
                    'upper': ub,
                    'committed_lower': lower,
                    'status': status,
                    'upper_equals_lower': ub == lower,
                    'slice_improves': sr < ub,
                })
    return rows


# ---------------------------------------------------------------------------
# Endpoint scaling arithmetic
# ---------------------------------------------------------------------------

def endpoint_scaling_rows(nmax):
    rows = []
    for n in range(1, nmax + 1):
        N = 4 ** n
        half = N // 2
        rmax = rmax_crossing(n)
        rows.append({
            'n': n,
            'N': N,
            'half_N': half,
            'half_N_equals_2_pow_2n_minus_1': half == 2 ** (2 * n - 1),
            'half_N_lt_N': half < N,
            'rmax': rmax,
            'rmax_le_N': rmax <= N,
            'rmax_plus1_violates_crossing':
                2 * (N + 1) ** 2 - (N + 1) > N * N,
        })
    return rows
