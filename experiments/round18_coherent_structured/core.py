"""Exact core for the Round-18 lane round18_coherent_structured.

All arithmetic is exact over Q (Python int and fractions.Fraction) with F_2
bit labels.  No floating point, randomness, wall clock, third-party numerical
library or sibling-lane import is used.  Bounded exact computations certify
finite facts only; symbolic statements are proved in notes.md and sections.py.
"""

from __future__ import annotations

from fractions import Fraction
import math

# ---------------------------------------------------------------------------
# Exact linear algebra over Q
# ---------------------------------------------------------------------------

def mat_rank(M):
    """Exact rank over Q by Fraction Gaussian elimination."""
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


def mat_mul(A, B):
    n = len(A)
    k = len(B)
    m = len(B[0])
    out = [[Fraction(0) for _ in range(m)] for _ in range(n)]
    for i in range(n):
        Ai = A[i]
        for t in range(k):
            a = Ai[t]
            if a == 0:
                continue
            Bt = B[t]
            for j in range(m):
                if Bt[j] != 0:
                    out[i][j] += a * Bt[j]
    return out


def mat_inv(M):
    """Exact inverse of a square invertible matrix over Q."""
    n = len(M)
    A = [[Fraction(M[i][j]) for j in range(n)]
         + [Fraction(1 if i == j else 0) for j in range(n)]
         for i in range(n)]
    for c in range(n):
        piv = None
        for r in range(c, n):
            if A[r][c] != 0:
                piv = r
                break
        if piv is None:
            raise ValueError('singular matrix')
        if piv != c:
            A[c], A[piv] = A[piv], A[c]
        pv = A[c][c]
        A[c] = [x / pv for x in A[c]]
        for r in range(n):
            if r != c and A[r][c] != 0:
                fac = A[r][c]
                A[r] = [A[r][j] - fac * A[c][j] for j in range(2 * n)]
    return [row[n:] for row in A]


def kron(A, B):
    ra, ca = len(A), len(A[0])
    rb, cb = len(B), len(B[0])
    out = [[Fraction(0) for _ in range(ca * cb)] for _ in range(ra * rb)]
    for i in range(ra):
        for j in range(ca):
            a = A[i][j]
            if a == 0:
                continue
            for k in range(rb):
                for l in range(cb):
                    if B[k][l] != 0:
                        out[i * rb + k][j * cb + l] += a * B[k][l]
    return out


def frac_str(fr):
    fr = Fraction(fr)
    if fr.denominator == 1:
        return str(fr.numerator)
    return f'{fr.numerator}/{fr.denominator}'


def matrix_frac_str(M):
    return [[frac_str(x) for x in row] for row in M]


# ---------------------------------------------------------------------------
# Group labels, characters, phases and slices
# ---------------------------------------------------------------------------

def chi(p, a):
    """Walsh character (-1)^{popcount(p & a)}."""
    return -1 if bin(p & a).count('1') % 2 else 1


def group_phase(kind, m, a, b):
    """Phase of T_kind on F_2^m (m bits; Pauli needs even m)."""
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
            out *= -1 if (((aa >> 1) & 1) & (bb & 1)) else 1
        return out
    raise ValueError(kind)


def int_log2(N):
    if N <= 0 or (N & (N - 1)) != 0:
        raise ValueError('N must be a power of two')
    return N.bit_length() - 1


def slice_matrix(N, kind, c):
    """S_c with (S_c)[a][b] = phase(a,b) if a^b = c else 0."""
    m = int_log2(N)
    out = [[Fraction(0) for _ in range(N)] for _ in range(N)]
    for a in range(N):
        b = a ^ c
        out[a][b] = Fraction(group_phase(kind, m, a, b))
    return out


def group_terms(m, kind):
    """Exact support terms (a,b,c,c,coef) of T_kind on F_2^m."""
    N = 1 << m
    out = []
    for a in range(N):
        for b in range(N):
            c = a ^ b
            out.append((a, b, c, c, group_phase(kind, m, a, b)))
    return out


def compressed_tensor_report(N, kind, maps):
    """Exact contraction of T_kind on F_2^m by four r x N maps.

    Verifies sum_c x_c (x) w_c = sum_j E_jj (x) E_jj with
    x_c = A_0 S_c A_1^T and w_c = (A_2 e_c)(A_3 e_c)^T.
    """
    r = len(maps[0])
    if any(len(M) != r or len(M[0]) != N for M in maps):
        raise ValueError('map shape mismatch')
    A0, A1, A2, A3 = maps
    m = int_log2(N)
    out = [[[[Fraction(0) for _ in range(r)] for _ in range(r)]
            for _ in range(r)] for _ in range(r)]
    for c in range(N):
        # x_c = A0 S_c A1^T
        x = [[Fraction(0) for _ in range(r)] for _ in range(r)]
        for b in range(N):
            a = b ^ c
            coef = group_phase(kind, m, a, b)
            colA0 = [A0[i][a] for i in range(r)]
            colA1 = [A1[j][b] for j in range(r)]
            for i in range(r):
                ai = colA0[i]
                if ai == 0:
                    continue
                for j in range(r):
                    bj = colA1[j]
                    if bj != 0:
                        x[i][j] += Fraction(coef) * ai * bj
        u = [A2[k][c] for k in range(r)]
        v = [A3[l][c] for l in range(r)]
        for i in range(r):
            for j in range(r):
                xij = x[i][j]
                if xij == 0:
                    continue
                for k in range(r):
                    uk = u[k]
                    if uk == 0:
                        continue
                    for l in range(r):
                        vl = v[l]
                        if vl != 0:
                            out[i][j][k][l] += xij * uk * vl
    mismatches = 0
    nonzero = 0
    for i in range(r):
        for j in range(r):
            for k in range(r):
                for l in range(r):
                    target = Fraction(1) if (i == j == k == l) else Fraction(0)
                    if out[i][j][k][l] != 0:
                        nonzero += 1
                    if out[i][j][k][l] != target:
                        mismatches += 1
    return {
        'r': r,
        'N': N,
        'matches_diagonal_unit': mismatches == 0,
        'mismatch_count': mismatches,
        'nonzero_entries': nonzero,
        'map_ranks': [mat_rank(M) for M in maps],
    }


def identity_entry_report(N, kind, maps):
    """Direct coordinate contraction (sparse) checking <r>_4 identity.

    Also returns the number of nonzero terms entering each target coordinate.
    Uses the full support of T_kind so extra monomials are detected.
    """
    r = len(maps[0])
    m = int_log2(N)
    out = {}
    for (a, b, c, d, coef) in group_terms(m, kind):
        nz = []
        for party, coord in enumerate((a, b, c, d)):
            M = maps[party]
            nz.append([(i, M[i][coord]) for i in range(r) if M[i][coord] != 0])
        for i0, v0 in nz[0]:
            for i1, v1 in nz[1]:
                for i2, v2 in nz[2]:
                    for i3, v3 in nz[3]:
                        key = (i0, i1, i2, i3)
                        out[key] = out.get(key, Fraction(0)) + Fraction(coef) * v0 * v1 * v2 * v3
    target = {(j, j, j, j): Fraction(1) for j in range(r)}
    got = {k: v for k, v in out.items() if v != 0}
    return {
        'r': r,
        'matches': got == target,
        'nonzero_entries': len(got),
        'entries_match_count': sum(1 for k, v in got.items() if target.get(k) == v),
        'extra_keys': len([k for k in got if k not in target]),
    }


# ---------------------------------------------------------------------------
# Target arithmetic and crossing / quadratic bounds (reproduced)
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
            'previous_below_or_equal': (16 ** n) * ((r - 1) ** 3) <= 729 ** n,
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


def pauli_quadratic_upper(n):
    m = 2 ** n
    return m * (m + 1) // 2 - 1


def lower_bounds_table(nmax):
    """Tensor-product lower bounds from certified stones (reproduced)."""
    stones_trivial = {1: 2, 2: 6, 3: 16}
    stones_pauli = {1: 2, 2: 6}

    def dp(stones):
        best = [0] * (nmax + 1)
        best[0] = 1
        for n in range(1, nmax + 1):
            val = 0
            for k, v in stones.items():
                if k <= n and best[n - k]:
                    val = max(val, best[n - k] * v)
            best[n] = val
        return best

    return {'trivial': dp(stones_trivial), 'pauli': dp(stones_pauli)}


# ---------------------------------------------------------------------------
# Structured Fourier-block family bounds (new theorems, exact arithmetic)
# ---------------------------------------------------------------------------

def sqrt_bound_table(nmax):
    """Arithmetic for r^2 <= N in the subgroup/coset/affine-char families."""
    rows = []
    for n in range(1, nmax + 1):
        N = 4 ** n
        s = math.isqrt(N)
        rows.append({
            'n': n,
            'N': N,
            'sqrt_N': s,
            'sqrt_N_squared_eq_N': s * s == N,
            'max_r_sqrt_bound': s,
            'diag_N_half_bound': N // 2,
            'crossing_rmax': rmax_crossing(n),
            'target': target_value(n),
            'sqrt_lt_target': s < target_value(n),
            'half_lt_target': (N // 2) < target_value(n),
        })
    return rows


def coset_fourier_rank_checks(N, H, Q):
    """Exact rank certificates for the coset-structured Fourier-block lemma.

    H and Q are explicit subgroups with G = H xor Q.  Verifies that for each
    beta in Q^ the character sum M_beta = sum_{u in Q} beta(u) T_u has rank 1
    (where T_u are the regular translations of Q), while the Fourier transform
    of the diagonal matrix units has rank r = |Q|.  The rank inequality then
    gives r <= |H|, i.e. r^2 <= N when classes are the full set of H-cosets.
    """
    H = sorted(set(H))
    Q = sorted(set(Q))
    s = len(H)
    r = len(Q)
    xor_set = {h ^ q for h in H for q in Q}
    direct_sum = (len(H) * len(Q) == N and len(xor_set) == N
                  and len(set(H)) == s and len(set(Q)) == r)
    H_closed = all((a ^ b) in set(H) for a in H for b in H)
    Q_closed = all((a ^ b) in set(Q) for a in Q for b in Q)
    ranks = []
    for v in Q:
        M = [[Fraction(0) for _ in range(r)] for _ in range(r)]
        for u in Q:
            beta = Fraction(chi(v, u))
            for x in range(r):
                y_group = Q[x] ^ u
                y = Q.index(y_group)
                M[x][y] += beta
        ranks.append(mat_rank(M))
    target_ranks = []
    for v in Q:
        diag = [chi(v, u) for u in Q]
        target_ranks.append(sum(1 for x in diag if x != 0))
    return {
        'N': N,
        'H': H,
        'Q': Q,
        'H_size': s,
        'Q_size': r,
        'H_closed': H_closed,
        'Q_closed': Q_closed,
        'direct_sum': direct_sum,
        'requirement_r_le_H': r <= s,
        'r_squared_le_N': r * r <= N,
        'fourier_T_ranks': ranks,
        'max_fourier_T_rank': max(ranks),
        'target_fourier_ranks': target_ranks,
        'min_target_rank': min(target_ranks),
        'rank_inequality_holds': (
            direct_sum and max(ranks) <= s and min(target_ranks) == r),
    }


def affine_subspace_check(points, m):
    """Check whether a set of r=2^k vectors in F_2^m is an affine subspace."""
    pts = sorted(set(points))
    r = len(pts)
    if r == 0 or (r & (r - 1)) != 0:
        return {'is_affine_subspace': False, 'size': r}
    p0 = pts[0]
    diffs = {p ^ p0 for p in pts}
    closed = True
    for a in diffs:
        for b in diffs:
            if (a ^ b) not in diffs:
                closed = False
                break
        if not closed:
            break
    return {
        'is_affine_subspace': closed and len(diffs) == r,
        'size': r,
        'differences_closed_under_xor': closed,
        'zero_in_differences': 0 in diffs,
    }


# ---------------------------------------------------------------------------
# Exact witness builders and class-structured certificates
# ---------------------------------------------------------------------------

def box_maps_from_terms(N, kind, terms):
    """Coordinate maps for a matching list of terms (a,b,c,d,coef)."""
    r = len(terms)
    A0 = [[Fraction(0) for _ in range(N)] for _ in range(r)]
    A1 = [[Fraction(0) for _ in range(N)] for _ in range(r)]
    A2 = [[Fraction(0) for _ in range(N)] for _ in range(r)]
    A3 = [[Fraction(0) for _ in range(N)] for _ in range(r)]
    for i, (a, b, c, d, coef) in enumerate(terms):
        if coef == 0:
            raise ValueError('zero coefficient in matching')
        A0[i][a] = Fraction(1)
        A1[i][b] = Fraction(1)
        A2[i][c] = Fraction(1)
        A3[i][d] = Fraction(1, coef)
    return [A0, A1, A2, A3]


def class_structured_condition(N, kind, classes, lambdas, P, Q):
    """Verify P M_j Q^T = E_jj for diagonal-output classes."""
    r = len(classes)
    ok = True
    details = []
    for j, C in enumerate(classes):
        M = [[Fraction(0) for _ in range(N)] for _ in range(N)]
        for c in C:
            lam = Fraction(lambdas[c])
            if lam == 0:
                ok = False
            Sc = slice_matrix(N, kind, c)
            for a in range(N):
                for b in range(N):
                    if Sc[a][b] != 0:
                        M[a][b] += lam * Sc[a][b]
        prod = mat_mul(mat_mul(P, M), transpose(Q))
        good = all(prod[i][l] == (Fraction(1) if (i == j and l == j) else Fraction(0))
                   for i in range(r) for l in range(r))
        if not good:
            ok = False
        details.append({'j': j, 'class': list(C), 'matches_E_jj': good})
    return {'ok': ok, 'details': details}


def class_structured_maps(N, kind, classes, lambdas, P, Q):
    r = len(classes)
    A2 = [[Fraction(0) for _ in range(N)] for _ in range(r)]
    A3 = [[Fraction(0) for _ in range(N)] for _ in range(r)]
    for j, C in enumerate(classes):
        for c in C:
            A2[j][c] = Fraction(lambdas[c])
            A3[j][c] = Fraction(1)
    return [P, Q, A2, A3]


def char_certificate_pair(N, ps, pairs):
    """Build exact rational pair-class character certificate.

    P = Q rows are characters p in ps; classes are disjoint pairs; lambdas
    are solved from the pair-class character equations.
    """
    r = len(ps)
    if len(pairs) != r:
        raise ValueError('pair count mismatch')
    P = [[Fraction(chi(p, a)) for a in range(N)] for p in ps]
    Q = [list(row) for row in P]
    classes = [[u, v] for (u, v) in pairs]
    lambdas = {}
    for j, (u, v) in enumerate(pairs):
        delta = u ^ v
        pj = ps[j]
        # ratio must be constant over i != j; verify
        ratios = {-chi(ps[i], delta) for i in range(r) if i != j}
        if len(ratios) != 1:
            raise ValueError('pair-class ratio not constant')
        ratio = ratios.pop()
        denom = N * chi(pj, u) * (1 + ratio * chi(pj, delta))
        lam_u = Fraction(1, denom)
        lam_v = lam_u * ratio
        lambdas[u] = lam_u
        lambdas[v] = lam_v
    return {'P': P, 'Q': Q, 'classes': classes, 'lambdas': lambdas,
            'ps': list(ps), 'pairs': [list(p) for p in pairs]}


def n8_character_certificate():
    N = 8
    ps = [3, 5, 6, 7]
    pairs = [(0, 4), (1, 3), (6, 7), (2, 5)]
    cert = char_certificate_pair(N, ps, pairs)
    cond = class_structured_condition(
        N, 'trivial', cert['classes'], cert['lambdas'], cert['P'], cert['Q'])
    maps = class_structured_maps(
        N, 'trivial', cert['classes'], cert['lambdas'], cert['P'], cert['Q'])
    contract = compressed_tensor_report(N, 'trivial', maps)
    return {**cert, 'condition': cond, 'contraction': contract,
            'maps': maps}


def n16_pair_class_character_certificate():
    N = 16
    ps = [0, 1, 2, 4, 8]
    pairs = [(0, 15), (2, 3), (4, 6), (8, 12), (1, 9)]
    cert = char_certificate_pair(N, ps, pairs)
    cond = class_structured_condition(
        N, 'trivial', cert['classes'], cert['lambdas'], cert['P'], cert['Q'])
    maps = class_structured_maps(
        N, 'trivial', cert['classes'], cert['lambdas'], cert['P'], cert['Q'])
    contract = compressed_tensor_report(N, 'trivial', maps)
    return {**cert, 'condition': cond, 'contraction': contract,
            'maps': maps}


def coset_certificate_n4():
    """Exact coset-structured r=2, N=4 witness (H={0,1}, profile 1,2)."""
    N = 4
    kind = 'trivial'
    a, b = Fraction(1), Fraction(2)
    H = [0, 1]
    classes = [[0, 1], [2, 3]]
    lambdas = {0: a, 1: b, 2: a, 3: b}
    # M_0 = a S_0 + b S_1; choose R columns e0,e1 and P as in derivation
    M0 = [[Fraction(0) for _ in range(N)] for _ in range(N)]
    for c, lam in ((0, a), (1, b)):
        Sc = slice_matrix(N, kind, c)
        for i in range(N):
            for j in range(N):
                M0[i][j] += lam * Sc[i][j]
    M0inv = mat_inv(M0)
    Rcols = [[Fraction(1 if (i == 0 and l == 0) or (i == 1 and l == 1) else 0)
              for l in range(2)] for i in range(N)]
    QT = mat_mul(M0inv, Rcols)
    Q = transpose(QT)
    P = [[Fraction(1 if (i == 0 and j == 0) or (i == 1 and j == 3) else 0)
          for j in range(N)] for i in range(2)]
    cond = class_structured_condition(N, kind, classes, lambdas, P, Q)
    maps = class_structured_maps(N, kind, classes, lambdas, P, Q)
    contract = compressed_tensor_report(N, kind, maps)
    direct = identity_entry_report(N, kind, maps)
    return {'N': N, 'r': 2, 'H': H, 'classes': classes, 'lambdas': lambdas,
            'P': P, 'Q': Q, 'condition': cond, 'contraction': contract,
            'direct_contraction': direct, 'maps': maps}


def singleton_subgroup_certificate_n4():
    """n=1 box <2>_4 <= T_trivial with singleton-class labels {0,3}."""
    N = 4
    kind = 'trivial'
    terms = [(0, 0, 0, 0, 1), (1, 2, 3, 3, 1)]
    maps = box_maps_from_terms(N, kind, terms)
    contract = compressed_tensor_report(N, kind, maps)
    direct = identity_entry_report(N, kind, maps)
    labels = [0, 3]
    K = set(labels)
    closed = all((x ^ y) in K for x in K for y in K)
    return {'N': N, 'r': 2, 'terms': terms, 'class_labels': labels,
            'labels_form_subgroup': closed and len(K) == 2,
            'contraction': contract, 'direct_contraction': direct,
            'maps': maps}


def affine_character_certificate_n4():
    """Affine-character ansatz r=2, N=4 with characters {0,1}."""
    N = 4
    ps = [0, 1]
    P = [[Fraction(chi(p, a)) for a in range(N)] for p in ps]
    Q = [list(row) for row in P]
    # A2 = (1/4) R0, A3 = pair indicator; direct contraction verified
    A2 = [[Fraction(1, 8), Fraction(1, 8), Fraction(0), Fraction(0)],
          [Fraction(0), Fraction(0), Fraction(1, 8), Fraction(-1, 8)]]
    A3 = [[Fraction(1), Fraction(1), Fraction(0), Fraction(0)],
          [Fraction(0), Fraction(0), Fraction(1), Fraction(1)]]
    maps = [P, Q, A2, A3]
    contract = compressed_tensor_report(N, 'trivial', maps)
    direct = identity_entry_report(N, 'trivial', maps)
    affine = affine_subspace_check(ps, 2)
    return {'N': N, 'r': 2, 'ps': ps, 'affine_check': affine,
            'maps': maps, 'contraction': contract,
            'direct_contraction': direct}


def tensor_product_maps(maps1, maps2):
    return [kron(A, B) for A, B in zip(maps1, maps2)]


def tensor_square_coset_certificate():
    """r=4, N=16 coset-structured certificate (tensor square of N=4)."""
    base = coset_certificate_n4()
    maps = tensor_product_maps(base['maps'], base['maps'])
    # classes/lambdas in N=16: cosets of H=H1 x H2, product profile
    # row order of kron: i1*2+i2; group label c=(c1<<2)|c2
    H = [(0 << 2) | 0, (0 << 2) | 1, (1 << 2) | 0, (1 << 2) | 1]
    H = [0, 1, 4, 5]
    lambdas_h = {}
    for h1, h2, val in [(0, 0, 1), (0, 1, 2), (1, 0, 2), (1, 1, 4)]:
        lambdas_h[(h1 << 2) | h2] = Fraction(val)
    # output row j=(j1<<1)|j2 -> coset rep u = (u1<<2)|u2 where C_{j1}^1={u1+h}
    reps = [(0 << 2) | 0, (0 << 2) | 2, (2 << 2) | 0, (2 << 2) | 2]
    classes = []
    lambdas = {}
    for j, u in enumerate(reps):
        C = []
        for h in H:
            c = u ^ h
            C.append(c)
            lambdas[c] = lambdas_h[h]
        classes.append(sorted(C))
    P = kron(base['P'], base['P'])
    Q = kron(base['Q'], base['Q'])
    cond = class_structured_condition(16, 'trivial', classes, lambdas, P, Q)
    contract = compressed_tensor_report(16, 'trivial', maps)
    direct = identity_entry_report(16, 'trivial', maps)
    return {'N': 16, 'r': 4, 'H': H, 'classes': classes, 'lambdas': lambdas,
            'P': P, 'Q': Q, 'condition': cond, 'contraction': contract,
            'direct_contraction': direct, 'maps': maps}


def tensor_square_singleton_subgroup_certificate():
    """r=4, N=16 singleton-subgroup certificate (tensor square of n=1 box)."""
    base = singleton_subgroup_certificate_n4()
    maps = tensor_product_maps(base['maps'], base['maps'])
    contract = compressed_tensor_report(16, 'trivial', maps)
    direct = identity_entry_report(16, 'trivial', maps)
    # output labels c=(c1<<2)|c2 with c1,c2 in {0,3}
    labels = []
    for c1 in (0, 3):
        for c2 in (0, 3):
            labels.append((c1 << 2) | c2)
    # row order of kron: i1*2+i2 -> labels order matches (c1 outer, c2 inner)
    K = set(labels)
    closed = all((x ^ y) in K for x in K for y in K)
    # verify singleton support: A2 row i and A3 row i each supported on one label
    A2, A3 = maps[2], maps[3]
    supports = []
    singleton_support = True
    for i in range(4):
        s2 = [c for c in range(16) if A2[i][c] != 0]
        s3 = [c for c in range(16) if A3[i][c] != 0]
        supports.append({'row': i, 'A2_support': s2, 'A3_support': s3})
        if len(s2) != 1 or len(s3) != 1 or s2 != s3:
            singleton_support = False
    return {'N': 16, 'r': 4, 'class_labels': sorted(labels),
            'labels_form_subgroup': closed and len(K) == 4,
            'singleton_support': singleton_support, 'supports': supports,
            'contraction': contract, 'direct_contraction': direct,
            'maps': maps,
            'labels_row_order': labels}


def tensor_square_affine_character_certificate():
    """r=4, N=16 affine-character certificate (tensor square of N=4)."""
    base = affine_character_certificate_n4()
    maps = tensor_product_maps(base['maps'], base['maps'])
    contract = compressed_tensor_report(16, 'trivial', maps)
    direct = identity_entry_report(16, 'trivial', maps)
    ps = [(p1 << 2) | p2 for p1 in base['ps'] for p2 in base['ps']]
    affine = affine_subspace_check(ps, 4)
    return {'N': 16, 'r': 4, 'ps': ps, 'affine_check': affine,
            'contraction': contract, 'direct_contraction': direct,
            'maps': maps}


def box_certificates():
    out = {}
    # n=1 box both twists
    for kind in ('trivial', 'pauli'):
        N = 4
        terms = [(0, 0, 0, 0, 1), (1, 2, 3, 3, 1)]
        maps = box_maps_from_terms(N, kind, terms)
        out[f'n1_{kind}'] = {
            'N': N, 'r': 2, 'terms': terms,
            'contraction': compressed_tensor_report(N, kind, maps),
            'direct_contraction': identity_entry_report(N, kind, maps),
            'maps': maps,
        }
    # n=2 box both twists
    A = [0, 1, 2, 4, 8, 15]
    B = [0, 6, 9, 14, 13, 12]
    C = [0, 3, 5, 7, 10, 11]
    # inside matching terms from committed text
    trivial_terms = [(0, 0, 0, 0, 1), (1, 6, 7, 7, 1), (2, 9, 11, 11, 1),
                     (4, 14, 10, 10, 1), (8, 13, 5, 5, 1), (15, 12, 3, 3, 1)]
    pauli_terms = [(0, 0, 0, 0, 1), (1, 6, 7, 7, 1), (2, 9, 11, 11, -1),
                   (4, 14, 10, 10, 1), (8, 13, 5, 5, -1), (15, 12, 3, 3, -1)]
    for kind, terms in (('trivial', trivial_terms), ('pauli', pauli_terms)):
        N = 16
        maps = box_maps_from_terms(N, kind, terms)
        # verify exact matching: all terms have a^b=c=d and coefficients match
        coeff_ok = all(group_phase(kind, int_log2(N), a, b) == coef
                       for (a, b, c, d, coef) in terms)
        out[f'n2_{kind}'] = {
            'N': N, 'r': 6, 'A': A, 'B': B, 'C': C, 'terms': terms,
            'coefficients_match_phase': coeff_ok,
            'contraction': compressed_tensor_report(N, kind, maps),
            'direct_contraction': identity_entry_report(N, kind, maps),
            'maps': maps,
        }
    return out


# ---------------------------------------------------------------------------
# Target frontier and structured-family obstruction tables
# ---------------------------------------------------------------------------

def frontier_table(nmax):
    lows = lower_bounds_table(nmax)
    rows = []
    for n in range(1, nmax + 1):
        N = 4 ** n
        target = target_value(n)
        rmax = rmax_crossing(n)
        triv_upper = min(N - 1, rmax)
        pauli_upper = min(N - 1, rmax, pauli_quadratic_upper(n))
        half = N // 2
        sqrtn = math.isqrt(N)
        m = 2 * n
        pair_char = min(m + 1, 2 ** (m - 1))
        rows.append({
            'n': n,
            'N': N,
            'target': target,
            'trivial_lower': lows['trivial'][n],
            'pauli_lower': lows['pauli'][n],
            'crossing_rmax': rmax,
            'trivial_unconditional_upper': triv_upper,
            'pauli_unconditional_upper': pauli_upper,
            'diag_class_upper': half,
            'sqrtN_structured_upper': sqrtn,
            'pair_class_char_upper': pair_char,
            'target_obstructed_by_diag_class': half < target,
            'target_obstructed_by_sqrtN_families': sqrtn < target,
            'target_obstructed_by_pair_class_char': pair_char < target,
            'unconditional_trivial_obstructed': triv_upper < target,
            'unconditional_pauli_obstructed': pauli_upper < target,
            'exact_trivial_window': [lows['trivial'][n], triv_upper],
            'exact_pauli_window': [lows['pauli'][n], pauli_upper],
        })
    return rows


def structured_obstruction_arithmetic(nmax):
    rows = []
    for n in range(1, nmax + 1):
        target = target_value(n)
        N = 4 ** n
        sqrtn = 2 ** n
        pair = min(2 * n + 1, 2 ** (2 * n - 1))
        rows.append({
            'n': n,
            'target': target,
            'sqrtN': sqrtn,
            'sqrtN_lt_target': sqrtn < target,
            'power2_lt_c_power_n_check': (sqrtn ** 3) * 16 ** n < 729 ** n,
            'pair_class_char_upper': pair,
            'pair_class_char_lt_target': pair < target,
            'diag_N_half': N // 2,
            'diag_N_half_lt_target': (N // 2) < target,
        })
    return rows


def coherent_monomial_gap_rows():
    """Known exact coherent/monomial values at N=4,8,16."""
    return [
        {
            'N': 4,
            'n_tensor_power': 1,
            'monomial_box_lower': 2,
            'monomial_box_upper': 2,
            'monomial_box_exact_known': 2,
            'coherent_lower_known': 2,
            'coherent_upper_general': 3,
            'coherent_upper_structured_diag': 2,
            'coherent_upper_structured_sqrtN': 2,
            'gap_status': 'no gap at N=4: box 2 = exact Q 2',
        },
        {
            'N': 8,
            'n_tensor_power': None,
            'note': 'T(F_2^3) is a quotient restriction of T_trivial^{tensor 2}',
            'monomial_box_lower': 2,
            'monomial_box_upper': 4,
            'monomial_box_exact_known': 2,
            'coherent_lower_known': 4,
            'coherent_upper_general': None,
            'coherent_upper_structured_diag': 4,
            'coherent_upper_structured_sqrtN': None,
            'gap_status': 'gap at T(F_2^3): box 2 < coherent 4',
        },
        {
            'N': 16,
            'n_tensor_power': 2,
            'monomial_box_lower': 6,
            'monomial_box_upper': 8,
            'monomial_box_exact_known': None,
            'coherent_lower_known': 6,
            'coherent_upper_general': 11,
            'coherent_upper_structured_diag': 8,
            'coherent_upper_structured_sqrtN': 4,
            'gap_status': (
                'no coherent>monomial gap known at N=16: box 6; '
                'pair-class char 5, tight sqrtN families 4, '
                'diag/class upper 8, general trivial upper 11'
            ),
        },
    ]


def target_obstruction_ledger(nmax):
    rows = structured_obstruction_arithmetic(nmax)
    return {
        'rows': rows,
        'all_n_sqrtN_no_go': {
            'statement': (
                'For all n >= 1, 2^n < c^n < target_n because c^3 = 729/16 > '
                '8 = 2^3, so c > 2. Hence no family with r <= 2^n can attain '
                'any target_n for any n.'
            ),
            'c_gt_2_exact': 729 > 16 * 8,
        },
        'all_n_pair_class_char_no_go': {
            'statement': (
                'pair-class character bound b_n = min(2n+1, 2^{2n-1}); '
                'b_1 = 2 < 4; for n >= 2, 2n+1 < 3^n < c^n < target_n '
                'because c > 3 (729/16 > 27) and 2n+1 < 3^n by induction.'
            ),
            'c_gt_3_exact': 729 > 16 * 27,
        },
        'diag_class_scope': (
            'r <= N/2 = 2^{2n-1} obstructs targets exactly for n = 1..6 '
            '(check table), fails for n >= 7; n-th root base is 4 > c, so '
            'this bound cannot prove Q~ = c.'
        ),
    }
