"""Exact core for the Round-18 lane round18_coherent_asymptotic3.

All central arithmetic is exact over Q (Python int and fractions.Fraction)
with F_2 bit labels for group elements and Walsh characters.  There is no
floating point, no square roots (integer square roots only), no randomness,
no wall clock and no sibling-lane import.  Bounded exact computations carry
declared caps and certify finite facts only; the symbolic proofs live in
notes.md and sections.py.
"""

from __future__ import annotations

import math
from fractions import Fraction

# ---------------------------------------------------------------------------
# Basic exact helpers, F_2 labels and Walsh characters
# ---------------------------------------------------------------------------

def popcount(x: int) -> int:
    return bin(x).count('1')


def chi(p: int, a: int) -> int:
    """Walsh character chi_p(a) = (-1)^{<p,a>} on F_2^m, entries +-1."""
    return 1 if popcount(p & a) % 2 == 0 else -1


def xor_group(m: int):
    return list(range(1 << m))


def walsh(m: int):
    """Unnormalised Walsh matrix W_{p,a} = chi_p(a) of order 2^m."""
    N = 1 << m
    return [[Fraction(chi(p, a)) for a in range(N)] for p in range(N)]


def frac_str(x) -> str:
    f = Fraction(x)
    return str(f.numerator) if f.denominator == 1 else f'{f.numerator}/{f.denominator}'


# ---------------------------------------------------------------------------
# Exact linear algebra over Q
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
    rows, mid, cols = len(A), len(B), len(B[0])
    out = [[Fraction(0)] * cols for _ in range(rows)]
    for i in range(rows):
        for k in range(mid):
            aik = A[i][k]
            if aik == 0:
                continue
            for j in range(cols):
                if B[k][j] != 0:
                    out[i][j] += aik * B[k][j]
    return out


def mat_vec(A, v):
    return [sum((A[i][j] * v[j] for j in range(len(v))), Fraction(0))
            for i in range(len(A))]


def transpose(A):
    if not A:
        return []
    return [[A[i][j] for i in range(len(A))] for j in range(len(A[0]))]


def nullspace_left(W):
    """Basis of {v : v^T W = 0} over Q (rows of W are vectors)."""
    if not W:
        return []
    A = [[Fraction(W[i][j]) for i in range(len(W))] for j in range(len(W[0]))]
    rows, cols = len(A), len(A[0])
    # row reduce A
    pivots = []
    r = 0
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        for j in range(c, cols):
            A[r][j] /= pv
        for i in range(rows):
            if i != r and A[i][c] != 0:
                fac = A[i][c]
                for j in range(c, cols):
                    A[i][j] -= fac * A[r][j]
        pivots.append(c)
        r += 1
        if r == rows:
            break
    free = [c for c in range(cols) if c not in pivots]
    basis = []
    for fc in free:
        v = [Fraction(0)] * cols
        v[fc] = Fraction(1)
        for i, pc in enumerate(pivots):
            v[pc] = -A[i][fc]
        basis.append(v)
    return basis


def is_diagonal(M) -> bool:
    n = len(M)
    for i in range(n):
        for j in range(n):
            if i != j and M[i][j] != 0:
                return False
    return True


def diagonal_rank(M) -> int:
    return sum(1 for i in range(len(M)) if M[i][i] != 0)


# ---------------------------------------------------------------------------
# Phases and tensors T_omega on G = F_2^m
# ---------------------------------------------------------------------------
# T_omega = sum_{a,b in G} omega(a,b) e_a e_b e_{a+b} e_{a+b}.
# omega = 1 (trivial) or the block cocycle prod_j (-1)^{a^{(j)}_high
# b^{(j)}_low} on consecutive two-bit blocks (a^{(j)} occupies bits
# 2j, 2j+1 with bit 2j+1 the high bit of the block).

def phase(kind: str, m: int, a: int, b: int) -> int:
    if kind == 'trivial':
        return 1
    if kind == 'pauli':
        if m % 2 != 0:
            raise ValueError('Pauli block cocycle needs even m')
        s = 1
        for j in range(m // 2):
            a_high = (a >> (2 * j + 1)) & 1
            b_low = (b >> (2 * j)) & 1
            if a_high and b_low:
                s = -s
        return s
    raise ValueError(kind)


def T_terms(kind: str, m: int):
    """Support terms (a, b, a^b, a^b, omega(a,b)) of T_kind on F_2^m."""
    N = 1 << m
    out = []
    for a in range(N):
        for b in range(N):
            c = a ^ b
            out.append((a, b, c, c, phase(kind, m, a, b)))
    return out


def all_entries_nonzero_missing(kind: str, m: int) -> int:
    return sum(1 for t in T_terms(kind, m) if t[4] == 0)


def contract(maps, terms, r):
    """Contract (A_0 x A_1 x A_2 x A_3) T; maps[i] is r x N over Q."""
    # sparse: collect nonzero contributions
    out = {}
    for (a, b, c, d, coef) in terms:
        if coef == 0:
            continue
        # gather nonzero indices per party
        cols = [[(j, maps[i][j][x]) for j in range(r) if maps[i][j][x] != 0]
                for i, x in enumerate((a, b, c, d))]
        if any(not c_ for c_ in cols):
            continue
        for j0, v0 in cols[0]:
            for j1, v1 in cols[1]:
                w01 = v0 * v1 * coef
                for j2, v2 in cols[2]:
                    w012 = w01 * v2
                    for j3, v3 in cols[3]:
                        key = (j0, j1, j2, j3)
                        out[key] = out.get(key, Fraction(0)) + w012 * v3
    return {k: v for k, v in out.items() if v != 0}


def is_unit_tensor(out, r) -> bool:
    return out == {(j, j, j, j): Fraction(1) for j in range(r)}


def selector_map(m, subset):
    """r x N (r = |subset|) coordinate selector for the given label list."""
    N = 1 << m
    M = [[Fraction(0)] * N for _ in subset]
    for j, x in enumerate(subset):
        M[j][x] = Fraction(1)
    return M


# ---------------------------------------------------------------------------
# Coordinate boxes / tri-colored sum-free sets
# ---------------------------------------------------------------------------

def matched_terms(m, A, B, C, kind):
    """All support terms with a in A, b in B, a^b in C (and a^b in C)."""
    SA, SB, SC = set(A), set(B), set(C)
    out = []
    for (a, b, c, d, coef) in T_terms(kind, m):
        if a in SA and b in SB and c in SC:
            out.append((a, b, c, coef))
    return out


def verify_box(m, A, B, C, kind):
    """Exact certificate that the coordinate box (A,B,C,C) contracts to <r>_4.

    A box is valid iff |A|=|B|=|C|=r, every a in A, b in B, c in C has
    a^b = c only for the matched r triples, and the matched triples have
    pairwise distinct labels in each party.  Returns an exact report.
    """
    A, B, C = list(A), list(B), list(C)
    r = len(A)
    report = {
        'm': m, 'kind': kind, 'r': r,
        'sizes': [len(A), len(B), len(C)],
        'a_distinct': len(set(A)) == r,
        'b_distinct': len(set(B)) == r,
        'c_distinct': len(set(C)) == r,
    }
    if not (report['a_distinct'] and report['b_distinct']
            and report['c_distinct'] and len(B) == r and len(C) == r):
        report['ok'] = False
        return report
    inside = matched_terms(m, A, B, C, kind)
    report['inside_terms'] = len(inside)
    ok = len(inside) == r
    if ok:
        report['a_proj_distinct'] = len({t[0] for t in inside}) == r
        report['b_proj_distinct'] = len({t[1] for t in inside}) == r
        report['c_proj_distinct'] = len({t[2] for t in inside}) == r
        ok = (report['a_proj_distinct'] and report['b_proj_distinct']
              and report['c_proj_distinct'])
        ok = ok and all(t[3] != 0 for t in inside)
    if ok:
        # build explicit maps aligned by matched-triple index j: the j-th row
        # of every map selects the j-th matched triple, so the contraction
        # is diagonal with coefficient omega absorbed into the last leg.
        A0 = [[Fraction(0)] * (1 << m) for _ in range(r)]
        A1 = [[Fraction(0)] * (1 << m) for _ in range(r)]
        A2 = [[Fraction(0)] * (1 << m) for _ in range(r)]
        A3 = [[Fraction(0)] * (1 << m) for _ in range(r)]
        for j, (a, b, c, coef) in enumerate(inside):
            A0[j][a] = Fraction(1)
            A1[j][b] = Fraction(1)
            A2[j][c] = Fraction(1)
            A3[j][c] = Fraction(1, coef)
        out = contract([A0, A1, A2, A3], T_terms(kind, m), r)
        report['contraction_is_unit'] = is_unit_tensor(out, r)
        report['contraction_nonzero_entries'] = len(out)
        ok = report['contraction_is_unit']
    report['ok'] = bool(ok)
    if ok:
        report['matched_triples'] = [[t[0], t[1], t[2]] for t in inside]
    return report


def box_max_m3_exact():
    """Bounded exact exhaustion: no valid coordinate box of size 3 in F_2^3.

    By translation normalisation (a,b,c) -> (a+x, b+y, c+x+y) any valid box
    of size r contains a matched triple; translate it to (0,0,0).  Then
    A' = A\\{0}, B' = B\\{0}, C' = C\\{0} are pairwise disjoint subsets of
    F_2^3\\{0} (committed CRM-1 argument).  For r = 3 each has size 2 and
    occupies 6 of the 7 nonzero labels.  We enumerate all such configurations
    and check the exact matching condition.  Bounded: 21 * 10 * 3 = 630.
    """
    G = list(range(1, 8))
    cases = 0
    valid = 0
    for i in range(len(G)):
        for j in range(i + 1, len(G)):
            A2 = [G[i], G[j]]
            rest = [x for x in G if x not in A2]
            for p in range(len(rest)):
                for q in range(p + 1, len(rest)):
                    B2 = [rest[p], rest[q]]
                    rest2 = [x for x in rest if x not in B2]
                    for s in range(len(rest2)):
                        for t in range(s + 1, len(rest2)):
                            C2 = [rest2[s], rest2[t]]
                            cases += 1
                            rep = verify_box(3, [0] + A2, [0] + B2,
                                             [0] + C2, 'trivial')
                            if rep['ok']:
                                valid += 1
    return {'cases_checked': cases, 'valid_r3_boxes': valid,
            'box_max_m3': 2 if valid == 0 else None,
            'cap_note': 'bounded exact exhaustion of 630 normalised cases'}


def kleinberg_bound(m: int) -> int:
    return 6 * math.comb(m, m // 3)


def crm1_box_bound(m: int) -> int:
    """Committed CRM-1 monomial box bound r <= floor((N+2)/3), N = 2^m."""
    return ((1 << m) + 2) // 3


def T_bounds():
    """Certified exact lower/upper bounds for T(m) = max tri-colored sum-free.

    T(m) is the maximum coordinate-box subrank of T_omega(F_2^m) for every
    all-nonzero phase (Theorem CA3-1).  Lower bounds come from explicit boxes
    and from product supermultiplicativity T(m1+m2) >= T(m1)T(m2); upper
    bounds from the committed CRM-1 inequality r <= floor((2^m+2)/3).
    """
    upper = {}
    for m in range(1, 13):
        upper[m] = crm1_box_bound(m)
    lower = {m: 0 for m in range(1, 13)}
    # explicit exact boxes / coherent-free monomial witnesses
    lower[1] = 1
    lower[2] = 2
    lower[3] = 2
    lower[4] = 6
    # product supermultiplicativity closure
    changed = True
    while changed:
        changed = False
        for a in range(1, 13):
            for b in range(1, 13):
                if a + b <= 12 and lower[a] * lower[b] > lower[a + b]:
                    lower[a + b] = lower[a] * lower[b]
                    changed = True
    rows = []
    for m in range(1, 13):
        rows.append({
            'm': m,
            'N': 1 << m,
            'T_lower': lower[m],
            'T_upper_crm1': upper[m],
            'T_upper_kleinberg': kleinberg_bound(m),
            'T_upper': min(upper[m], kleinberg_bound(m)),
        })
    return {'rows': rows, 'lower': lower, 'upper': upper}


# ---------------------------------------------------------------------------
# Targets, constants, crossing bound
# ---------------------------------------------------------------------------

def target_value(n: int) -> int:
    """Least r in Z_{>0} with 16^n r^3 > 729^n (exact binary search).

    Exact integer arithmetic only: r > c^n with c = (729/16)^{1/3}, and
    1 <= r <= 4^n.
    """
    lhs = 16 ** n
    rhs = 729 ** n
    lo, hi = 1, 1 << (2 * n)
    best = 0
    while lo <= hi:
        mid = (lo + hi) // 2
        if lhs * mid ** 3 <= rhs:
            best = mid
            lo = mid + 1
        else:
            hi = mid - 1
    return best + 1


def target_table(nmax=12):
    rows = []
    for n in range(1, nmax + 1):
        r = target_value(n)
        rows.append({
            'n': n,
            'target': r,
            'gt_check': (16 ** n) * (r ** 3) > 729 ** n,
            'le_check_prev': (16 ** n) * ((r - 1) ** 3) <= 729 ** n,
        })
    return rows


def rmax_from_N2(N2: int) -> int:
    r = (1 + math.isqrt(1 + 8 * N2)) // 4
    while 2 * (r + 1) ** 2 - (r + 1) <= N2:
        r += 1
    while r > 0 and 2 * r * r - r > N2:
        r -= 1
    return r


def rmax_table(mmax=8):
    rows = []
    for m in range(1, mmax + 1):
        N = 1 << m
        r = rmax_from_N2(N * N)
        rows.append({
            'm': m, 'N': N, 'r_max': r,
            'in_bound': 2 * r * r - r <= N * N,
            'out_bound': 2 * (r + 1) ** 2 - (r + 1) > N * N,
        })
    return rows


# ---------------------------------------------------------------------------
# Marginal / entanglement computations (exact Q)
# ---------------------------------------------------------------------------

def reduced_density(kind: str, m: int, party: int):
    """Exact reduced density matrix rho_party of t = T_kind(F_2^m).

    The pure state is t / ||t|| with ||t||^2 = N^2 (all phase entries +-1).
    Returns an N x N matrix over Q.
    """
    N = 1 << m
    terms = T_terms(kind, m)
    groups = {}
    for (a, b, c, d, coef) in terms:
        tup = (a, b, c, d)
        key = tuple(tup[i] for i in range(4) if i != party)
        groups.setdefault(key, []).append((tup[party], coef))
    rho = [[Fraction(0)] * N for _ in range(N)]
    for key, entries in groups.items():
        for i, w1 in entries:
            for j, w2 in entries:
                rho[i][j] += Fraction(w1 * w2, N * N)
    return rho


def is_flat_marginal(rho) -> bool:
    N = len(rho)
    for i in range(N):
        for j in range(N):
            want = Fraction(1, N) if i == j else Fraction(0)
            if rho[i][j] != want:
                return False
    return True


def flat_marginal_table(mmax=4):
    rows = []
    for kind, mlist in (('trivial', (2, 4)), ('pauli', (2, 4))):
        for m in mlist:
            if m > mmax:
                continue
            entry = {'kind': kind, 'm': m, 'N': 1 << m,
                     'n': m // 2, 'parties': []}
            for party in range(4):
                rho = reduced_density(kind, m, party)
                entry['parties'].append({
                    'party': party,
                    'flat': is_flat_marginal(rho),
                    'entropy_bits': m,       # log2 N exactly (uniform)
                })
            entry['all_flat'] = all(p['flat'] for p in entry['parties'])
            rows.append(entry)
    return rows


def support_uniform_marginals(m: int):
    """Marginals of the uniform distribution on the standard-basis support.

    The support of T_omega(F_2^m) is {(a, b, a^b, a^b)} of size N^2.  Each
    projection onto a party is all of F_2^m (surjective), so the uniform
    distribution has uniform marginals on N labels, Shannon entropy
    log2(N) = m bits in every party.  Returns exact label counts.
    """
    N = 1 << m
    terms = T_terms('trivial', m)
    counts = []
    for party in range(4):
        vals = {}
        for t in terms:
            vals[t[party]] = vals.get(t[party], 0) + 1
        counts.append({
            'party': party,
            'distinct_labels': len(vals),
            'min_count': min(vals.values()),
            'max_count': max(vals.values()),
            'uniform_marginal': len(set(vals.values())) == 1
            and len(vals) == N,
        })
    return {'m': m, 'N': N, 'support_size': len(terms),
            'marginals': counts}


def spectral_values_for_theta(theta, m: int):
    """Exact value of H_theta and the functionals at T_omega(F_2^m).

    theta is a rational probability vector on the 4 parties.  For flat
    single-party marginals and constant support projections:
      * every single-party entropy equals log2(N) = m bits,
      * H_theta = m * sum(theta) = m bits,
      * 2^{H_theta} = 2^m = N = 4^{n} (m = 2n),
      * the Strassen upper support functional equals 2^{rho^theta} = N and
        the CVZ quantum functional equals 2^{E_theta} = N.
    Returned entries are exact integers / rationals (no logarithms of
    non-powers of two are ever needed).
    """
    N = 1 << m
    assert sum(theta) == 1
    entropy_bits = sum(Fraction(t) * m for t in theta)
    return {
        'theta': [frac_str(t) for t in theta],
        'entropy_bits': frac_str(entropy_bits),
        'functional_value': N,
        'functional_value_str': str(N),
        'exact': entropy_bits == m,
    }


# ---------------------------------------------------------------------------
# Fourier-side rank-forcing certificates
# ---------------------------------------------------------------------------

def walsh_square_check(m: int):
    W = walsh(m)
    N = 1 << m
    W2 = mat_mul(W, W)
    ok = all(W2[i][j] == (N if i == j else 0) for i in range(N)
             for j in range(N))
    return {'m': m, 'N': N, 'W2_equals_N_I': ok,
            'W_rank': mat_rank(W)}


def balanced_coset_pair_inversion_check(s: int):
    """Exact certificate for the Fourier inversion step of Theorem CA3-3.

    For Q = F_2^s of order r = 2^s, the character matrix W_{u,q} = chi_q(u)
    satisfies W^2 = r I.  Given nonzero scalars c_u, the matrices
    M_q = (1/r) sum_u chi_q(u) c_u E_uu are diagonal with r nonzero entries,
    hence rank(M_q) = r > 1 for r >= 2.
    """
    r = 1 << s
    W = walsh(s)
    W2 = mat_mul(W, W)
    inv_ok = all(W2[u][v] == (r if u == v else 0)
                 for u in range(r) for v in range(r))
    c = [Fraction(u + 1) for u in range(r)]
    rows = []
    for q in range(r):
        M = [[Fraction(0)] * r for _ in range(r)]
        for u in range(r):
            M[u][u] = Fraction(chi(q, u)) * c[u] / r
        rows.append({
            'q': q,
            'diagonal': is_diagonal(M),
            'diag_all_nonzero': diagonal_rank(M) == r,
            'rank': mat_rank(M),
        })
    return {
        's': s, 'r': r,
        'W2_equals_r_I': inv_ok,
        'forced_diagonal': all(row['diagonal'] for row in rows),
        'all_ranks_equal_r': all(row['rank'] == r for row in rows),
        'rank_gt_one': all(row['rank'] > 1 for row in rows),
        'rows': rows[:4],
    }


def hyperplane_rank_check(m: int):
    """(I + D_delta) has rank N/2 and diagonal pattern 2,0,2,0,..."""
    N = 1 << m
    delta = 1  # any nonzero delta
    diag = [1 + chi(p, delta) for p in range(N)]
    nonzero = sum(1 for x in diag if x != 0)
    return {'m': m, 'N': N, 'delta': delta,
            'diagonal_entries': diag,
            'nonzero_count': nonzero,
            'rank_equals_half_N': nonzero == N // 2,
            'entries_in_0_2': set(diag) <= {0, 2}}


# ---------------------------------------------------------------------------
# Two-sided character-spanned singleton-class lemma certificates
# ---------------------------------------------------------------------------

def plus_minus_matrices(r: int):
    out = []
    for mask in range(1 << (r * r)):
        M = [[Fraction(1) if (mask >> (i * r + j)) & 1 else Fraction(-1)
              for j in range(r)] for i in range(r)]
        out.append(M)
    return out


def forced_diagonal_obstruction_check():
    """Exact check of the two-sided character-spanned lemma CA3-4.

    For r x r sign matrices W (entries +-1):
      * singular W: a nonzero left-kernel vector v gives sum_j v_j E_jj = 0,
        impossible since the E_jj are independent;
      * invertible W: M_p = sum_j c_j (W^{-1})_{pj} E_jj is forced diagonal
        with c_j != 0, so rank(M_p) = #nonzero entries in row p of W^{-1};
        a rank <= 1 family requires W^{-1} monomial, i.e. W monomial, which
        is impossible for r >= 2 because every entry of W is +-1 != 0.
    """
    report = {}
    for r in (2, 3):
        mats = plus_minus_matrices(r)
        singular = 0
        invertible = 0
        left_kernel_identity_ok = True
        forced_family_infeasible = True
        for W in mats:
            ker = nullspace_left(W)
            if ker:
                singular += 1
                for v in ker:
                    # v^T W = 0 must force sum_j v_j E_jj = 0
                    vw = [sum((v[i] * W[i][j] for i in range(r)), Fraction(0))
                          for j in range(r)]
                    if any(x != 0 for x in vw):
                        left_kernel_identity_ok = False
                    if all(x == 0 for x in v):
                        left_kernel_identity_ok = False
            else:
                invertible += 1
                # exact inverse by Gauss-Jordan
                A = [row[:] + [Fraction(1) if i == j else Fraction(0)
                               for j in range(r)] for i, row in enumerate(W)]
                for c in range(r):
                    piv = next(i for i in range(c, r) if A[i][c] != 0)
                    A[c], A[piv] = A[piv], A[c]
                    pv = A[c][c]
                    A[c] = [x / pv for x in A[c]]
                    for i in range(r):
                        if i != c and A[i][c] != 0:
                            fac = A[i][c]
                            A[i] = [A[i][k] - fac * A[c][k]
                                    for k in range(2 * r)]
                Winv = [row[r:] for row in A]
                cvec = [Fraction(j + 1) for j in range(r)]
                ranks = []
                for p in range(r):
                    M = [[Fraction(0)] * r for _ in range(r)]
                    for j in range(r):
                        M[j][j] = cvec[j] * Winv[p][j]
                    if not is_diagonal(M):
                        forced_family_infeasible = False
                    ranks.append(mat_rank(M))
                if all(rk <= 1 for rk in ranks):
                    forced_family_infeasible = False
        report[f'r{r}'] = {
            'matrices': len(mats),
            'singular': singular,
            'invertible': invertible,
            'left_kernel_identity_ok': left_kernel_identity_ok,
            'forced_rank_le_one_infeasible': forced_family_infeasible,
        }
    return report


def box_character_span(m: int, subset):
    """Support of the Fourier input columns a_p = (chi_p(a_i))_i for a box."""
    N = 1 << m
    rows = []
    for p in range(N):
        vec = [chi(p, a) for a in subset]
        rows.append(vec)
    nonzero_p = sum(1 for vec in rows if any(x != 0 for x in vec))
    # span of the N characters restricted to the r box labels is the row
    # space of the character matrix (r x N); P = set of characters with
    # nonzero column of A_0 H, here always all N characters.
    return {'m': m, 'N': N, 'r': len(subset),
            'characters_with_nonzero_column': nonzero_p,
            't_equals_N': nonzero_p == N,
            't_ge_r_plus_1': nonzero_p >= len(subset) + 1}


# ---------------------------------------------------------------------------
# Rate comparisons without floating point
# ---------------------------------------------------------------------------

def rate_lt(a: int, pa: int, b: int, pb: int) -> bool:
    """Return a^{1/pa} < b^{1/pb} by exact integer comparison a^pb < b^pa."""
    lhs = a ** pb
    rhs = b ** pa
    return lhs < rhs


def rate_le(a: int, pa: int, b: int, pb: int) -> bool:
    return a ** pb <= b ** pa


def binomial_theta_checks(kmax=12):
    """Exact certificate that 4^k C(3k,k) <= 27^k, i.e. C(3k,k)^{1/(3k)} <=
    theta = 3/2^{2/3} with theta^3 = 27/4."""
    rows = []
    for k in range(1, kmax + 1):
        c3k = math.comb(3 * k, k)
        rows.append({
            'k': k,
            'binom': c3k,
            'lhs_4k_binom': (4 ** k) * c3k,
            'rhs_27k': 27 ** k,
            'ok': (4 ** k) * c3k <= 27 ** k,
        })
    return rows


def binomial_theta_all_m_checks(mmax=24):
    """Exact certificate C(m, floor(m/3))^{1/m} <= theta = 3/2^{2/3} for all m.

    From (1+rho)^m >= C(m,k) rho^k at rho = 1/2 and k = floor(m/3):
    C(m,k) <= (3/2)^m 2^k, i.e. 2^{m-k} C(m,k) <= 3^m, and
    k/m <= 1/3 gives C(m,k)^{1/m} <= (3/2) 2^{1/3} = theta.
    """
    rows = []
    for m in range(1, mmax + 1):
        k = m // 3
        c = math.comb(m, k)
        rows.append({
            'm': m, 'k': k,
            'binom': c,
            'lhs_2_m_minus_k_binom': (2 ** (m - k)) * c,
            'rhs_3_m': 3 ** m,
            'ok': (2 ** (m - k)) * c <= 3 ** m,
        })
    return rows


def theta_cube_identity():
    return {'theta_cube': frac_str(Fraction(27, 4)),
            'c_cube': frac_str(Fraction(729, 16)),
            'c_equals_theta_squared': Fraction(729, 16) == Fraction(27, 4) ** 2}


# ---------------------------------------------------------------------------
# Lower bounds and rate tables
# ---------------------------------------------------------------------------

def lower_bound_dp(nmax=8, blocks=None):
    """Exact tensor-product lower bounds from certified blocks (n-tower)."""
    if blocks is None:
        blocks = [(1, 2), (2, 6)]
    best = {0: 1}
    for n in range(1, nmax + 1):
        val = 0
        for size, value in blocks:
            if n - size in best and best[n - size] * value > val:
                val = best[n - size] * value
        best[n] = val
    return [best[n] for n in range(1, nmax + 1)]


def m_tower_bounds(mmax=12):
    """Exact certified bounds on a_m = Q(T_omega(F_2^m)) for the trivial twist.

    Lower: block DP with certified coherent blocks
        a_1 >= 1 (singleton), a_2 >= 2 (box), a_3 >= 4 (N=8 coherent
        character certificate, re-certified exactly in core.n8_certificate),
        a_4 >= 6 (box).
    Upper: a_m <= min(2^m - 1, r_max(2^m), 2^m - 2) where r_max is the
        committed crossing-cut Sylvester cap and 2^m - 2 the committed
        D - 2 bound (char != 2).
    """
    blocks = [(1, 1), (2, 2), (3, 4), (4, 6)]
    lower = {0: 1}
    for m in range(1, mmax + 1):
        val = 0
        for size, value in blocks:
            if m - size in lower and lower[m - size] * value > val:
                val = lower[m - size] * value
        lower[m] = val
    rows = []
    for m in range(1, mmax + 1):
        N = 1 << m
        rm = rmax_from_N2(N * N)
        d2 = N - 2 if N >= 4 else N - 1   # committed CGA-1 needs D = 4^n >= 4
        upper = min(N - 1, rm, d2)
        rows.append({
            'm': m, 'N': N,
            'a_lower': lower[m],
            'a_upper_crossing': rm,
            'a_upper_D_minus_1': N - 1,
            'a_upper_D_minus_2': d2,
            'a_upper': upper,
            'point': (m % 2 == 0),
            'target': target_value(m // 2) if m % 2 == 0 else None,
        })
    return rows


def certified_rate_table():
    """Best certified exponential-rate lower bounds (exact comparisons).

    For the m-tower: theta_* := lim_m a_m^{1/m} = sup_m a_m^{1/m}.
    From certified finite values: m=1 -> 1, m=2 -> 2^{1/2}, m=3 -> 4^{1/3},
    m=4 -> 6^{1/4}, m=5 -> 8^{1/5}, m=6 -> 16^{1/6} = 4^{1/3}.
    The maximum is 4^{1/3} = 2^{2/3} (exact integer comparisons).
    In the n-tower Q~(T_trivial) = theta_*^2 >= 4^{2/3} = 2^{4/3}.
    Asymptotic monomial rate: theta = 3/2^{2/3}; c = theta^2 = 9/2^{4/3}.
    """
    cand = [
        ('m1', 1, 1),
        ('m2', 2, 2),
        ('m3', 4, 3),   # value 4 = coherent N=8 certificate, exponent m=3
        ('m4', 6, 4),
        ('m5', 8, 5),
        ('m6', 16, 6),
        ('m7', 24, 7),
        ('m8', 36, 8),
        ('m9', 64, 9),
    ]
    rows = []
    for name, value, exp in cand:
        rows.append({'tag': name, 'value': value, 'exponent': exp,
                     'it_is_the_max': False})
    # exact max by pairwise integer comparison
    best_row = rows[0]
    for row in rows[1:]:
        if rate_lt(best_row['value'], best_row['exponent'],
                   row['value'], row['exponent']):
            best_row = row
    for row in rows:
        row['it_is_the_max'] = row['tag'] == best_row['tag']
    comparisons = {
        '4^1/3_gt_6^1/4': rate_lt(6, 4, 4, 3),      # 6^3=216 < 256=4^4
        '4^1/3_gt_2^1/2': rate_lt(2, 2, 4, 3),      # 2^3=8 < 16=4^2
    }
    # theta_* >= 4^{1/3} = 2^{2/3}; compare with theta = 3/2^{2/3}:
    # (4^{1/3})^3 = 4 < 27/4 = theta^3.
    theta_cmp = {
        'finite_rate_cubed': 4,
        'theta_cubed': frac_str(Fraction(27, 4)),
        'finite_rate_cubed_lt_theta_cubed': 4 < Fraction(27, 4),
        'Qtilde_lower_cubed': 16,
        'c_cubed': frac_str(Fraction(729, 16)),
        'Qtilde_lower_cubed_lt_c_cubed': 16 < Fraction(729, 16),
    }
    return {'rows': rows, 'best': best_row, 'comparisons': comparisons,
            'theta_comparison': theta_cmp}


def n_tower_rows(nmax=8):
    """Exact n-tower frontier table (reproduced committed bounds)."""
    triv_lower = lower_bound_dp(nmax, [(1, 2), (2, 6)])
    # trivial lower uses the coherent N=8 certificate at n=3 (block 3 -> 4
    # squared gives 16 at n=6? no: N=8 = T(F_2^3) is T(F_2)^{otimes 3}, not
    # a power of T_trivial = T(F_2^2).  Use the committed n-tower blocks:
    # n=1: 2, n=2: 6, plus the coherent square of T(F_2^3)^2 = <16>_4 <=
    # T(F_2^6) = T_trivial^{otimes 3}.
    pauli_lower = lower_bound_dp(nmax, [(1, 2), (2, 6)])
    rows = []
    for n in range(1, nmax + 1):
        N = 4 ** n
        tgt = target_value(n)
        rm = rmax_from_N2(N * N)
        pauli_quad = 2 ** (n - 1) * (2 ** n + 1) - 1
        triv_up = min(N - 1, rm, N - 2)
        pauli_up = min(N - 1, rm, N - 2, pauli_quad)
        rows.append({
            'n': n, 'N': N, 'target': tgt,
            'triv_lower_block': triv_lower[n - 1],
            'triv_upper': triv_up,
            'pauli_lower': pauli_lower[n - 1],
            'pauli_upper': pauli_up,
            'N_half': N // 2,
            'box_cap': ((N) + 2) // 3,
            'crossing_rmax': rm,
            'pauli_quadratic': pauli_quad,
            'triv_target_obstructed': triv_up < tgt,
            'pauli_target_obstructed': pauli_up < tgt,
        })
    return rows


def box_target_table(nmax=24):
    """Coordinate-box targets: B_n = T(2n) vs Kleinberg and target_n."""
    rows = []
    for n in range(1, nmax + 1):
        m = 2 * n
        tgt = target_value(n)
        K = kleinberg_bound(m)
        Bcap = crm1_box_bound(m)
        rows.append({
            'n': n, 'm': m, 'target': tgt,
            'kleinberg_K': K,
            'crm1_cap': Bcap,
            'min_cap_lt_target': min(K, Bcap) < tgt,
            'K_lt_target': K < tgt,
            'Bcap_lt_target': Bcap < tgt,
        })
    return rows


# ---------------------------------------------------------------------------
# Exact re-certification of two committed coherent lower-bound witnesses
# ---------------------------------------------------------------------------

def n8_coherent_certificate():
    """Exact rational restriction <4>_4 <= T_trivial(F_2^3) (committed).

    Characters p = (3,5,6,7) in A_0 = A_1; disjoint pair classes
    {0,4},{1,3},{6,7},{2,5} with differences (4,2,1,7).  The weights
    lambda are the exact rational solution of the restriction identity.
    Re-certified here by direct contraction over the full support.
    """
    m = 3
    N = 8
    p_list = [3, 5, 6, 7]
    deltas = [4, 2, 1, 7]
    u_list = [0, 1, 6, 2]
    r = len(p_list)
    pairs = [(u_list[j], u_list[j] ^ deltas[j]) for j in range(r)]
    A0 = [[Fraction(chi(p_list[i], a)) for a in range(N)] for i in range(r)]
    A1 = [row[:] for row in A0]
    A2 = [[Fraction(0)] * N for _ in range(r)]
    A3 = [[Fraction(0)] * N for _ in range(r)]
    weights = []
    for j, (u, v) in enumerate(pairs):
        i_other = 1 if j == 0 else 0
        s = chi(p_list[i_other], deltas[j])
        ratio = -s
        denom = N * chi(p_list[j], u) * (1 + ratio * chi(p_list[j], deltas[j]))
        lam_u = Fraction(1, denom)
        lam_v = lam_u * ratio
        weights.append((lam_u, lam_v))
        A2[j][u] = lam_u
        A2[j][v] = lam_v
        A3[j][u] = Fraction(1)
        A3[j][v] = Fraction(1)
    out = contract([A0, A1, A2, A3], T_terms('trivial', m), r)
    return {
        'm': m, 'N': N, 'r': r,
        'characters': p_list,
        'deltas': deltas,
        'pairs': [list(pr) for pr in pairs],
        'weights': [[frac_str(a), frac_str(b)] for (a, b) in weights],
        'classes_disjoint': len({c for pr in pairs for c in pr}) == 2 * r,
        'differences_constant': len(set(deltas)) == 1,
        'weights_balanced_per_class': all(a == b for (a, b) in weights),
        'contraction_is_unit': is_unit_tensor(out, r),
        'contraction_nonzero_entries': len(out),
        'map_ranks': [mat_rank(A) for A in (A0, A1, A2, A3)],
    }


def n4_coset_certificate_weights():
    """Committed coset-structured N=4 r=2 certificate weights (unbalanced).

    classes {0,1} and {2,3} (cosets of H = {0,1}) with common profile
    lambda_0 = lambda_2 = 1, lambda_1 = lambda_3 = 2: within each class the
    two weights are 1 and 2 (not balanced), so Theorem CA3-3 does not apply.
    """
    classes = [[0, 1], [2, 3]]
    weights = [[Fraction(1), Fraction(2)], [Fraction(1), Fraction(2)]]
    return {
        'classes': classes,
        'weights': [[frac_str(x) for x in row] for row in weights],
        'differences': [1, 1],
        'differences_constant': True,
        'weights_balanced_per_class': all(row[0] == row[1] for row in weights),
    }


def tensor_square_support_check(m1: int, kind: str = 'trivial'):
    """Check T_kind(F_2^{m1}) tensor T_kind(F_2^{m1}) = T_kind(F_2^{2 m1}).

    Labels concatenate as (a1, a2) <-> a1 | (a2 << m1); the tensor product
    support is exactly the support of T_kind on F_2^{2 m1} with product
    phases (for the block cocycle this holds because the blocks do not mix).
    """
    N1 = 1 << m1
    N = 1 << (2 * m1)
    terms = T_terms(kind, 2 * m1)
    prod = {}
    for a1 in range(N1):
        for b1 in range(N1):
            c1 = a1 ^ b1
            w1 = phase(kind, m1, a1, b1)
            for a2 in range(N1):
                for b2 in range(N1):
                    c2 = a2 ^ b2
                    w2 = phase(kind, m1, a2, b2)
                    A = a1 | (a2 << m1)
                    B = b1 | (b2 << m1)
                    C = c1 | (c2 << m1)
                    prod[(A, B, C, C)] = w1 * w2
    direct = {(a, b, c, d): w for (a, b, c, d, w) in terms}
    return {
        'm1': m1, 'N1': N1, 'N': N,
        'product_support_size': len(prod),
        'direct_support_size': len(direct),
        'supports_equal': set(prod) == set(direct),
        'phases_equal': prod == direct,
        'expected_size': N * N,
    }


def n_tower_lower_bounds(nmax=8, include_coherent=True):
    """Certified n-tower lower bounds for Q(T_trivial^{tensor n}).

    Certified blocks: n=1 -> 2 (box), n=2 -> 6 (box), and with
    include_coherent n=3 -> 16 from <4>_4 tensor <4>_4 = <16>_4 <= T(F_2^3)
    tensor T(F_2^3) = T(F_2^6) = T_trivial^{tensor 3} (coherent square of the
    N=8 character certificate).
    """
    blocks = [(1, 2), (2, 6)]
    if include_coherent:
        blocks.append((3, 16))
    best = {0: 1}
    for n in range(1, nmax + 1):
        val = 0
        for size, value in blocks:
            if n - size in best and best[n - size] * value > val:
                val = best[n - size] * value
        best[n] = val
    return [best[n] for n in range(1, nmax + 1)]
