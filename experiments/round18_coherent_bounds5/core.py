"""Round-18 lane ``round18_coherent_bounds5`` core: exact coherent extraction bounds V.

Setting
-------
``G = F_2^m`` (labels are Python ``int`` bit patterns, group law ``^``), ``N = 2^m``.
For a phase ``omega : G x G -> {+1,-1}`` with all entries nonzero define

    T_omega = sum_{a,b in G} omega(a,b) e_a (x) e_b (x) e_{a^b} (x) e_{a^b}

a 4-party tensor on ``C^N (x) C^N (x) C^N (x) C^N``.

* ``m = 2n``, ``twist = 'trivial'``: ``T_trivial^{tensor n}`` (``omega == 1``).
* ``m = 2n``, ``twist = 'pauli'``: ``T_pauli^{tensor n}`` with the per-copy
  twisted phase ``omega(a,b) = (-1)^{<a_high, b_low>}`` on the split
  ``a = (a_low, a_high)`` of ``n`` bits each (at ``n = 1`` this is the cocycle
  relation ``P_A P_B = (-1)^{A_high B_low} P_{A^B}``).

A restriction ``<r>_4 <= T_omega`` is a quadruple of ``r x N`` matrices
``A_0..A_3`` (rows are output coordinates) with

    sum_{a,b} omega(a,b) u_a (x) v_b (x) W_{a^b} (x) Y_{a^b}
        = sum_{j<r} e_j (x) e_j (x) e_j (x) e_j ,
    u_a = A_0 e_a, v_b = A_1 e_b, W_c = A_2 e_c, Y_c = A_3 e_c.

All arithmetic in this module is exact: Python ``int`` and
``fractions.Fraction`` with ``F_2`` bit labels.  Rank/dimension statements hold
over any field; Walsh/character statements are stated for char != 2.
No floats, no RNG, no clock, no third-party and no sibling-lane imports.
"""

from fractions import Fraction
from itertools import product

TWISTS = ('trivial', 'pauli')

# c = (729/16)^{1/3} = 9 / 2^{4/3}; c^3 is rational.
C_CUBE = Fraction(729, 16)


# ---------------------------------------------------------------------------
# group / character / phase helpers
# ---------------------------------------------------------------------------

def popcount(x):
    return bin(x).count('1')


def chi(p, a):
    """Walsh character ``(-1)^{<p,a>}`` of ``G = F_2^m`` (bit labels)."""
    return -1 if popcount(p & a) % 2 else 1


def omega(a, b, m, twist):
    """Phase entry of ``T_twist`` on ``G = F_2^m`` (all entries nonzero)."""
    if twist == 'trivial':
        return 1
    if twist != 'pauli':
        raise ValueError('unknown twist ' + repr(twist))
    if m % 2:
        raise ValueError('pauli twist needs even m = 2n')
    n = m // 2
    high = a >> n
    low = b & ((1 << n) - 1)
    return -1 if popcount(high & low) % 2 else 1


def rank_f2(vectors):
    """Exact rank over F_2 of a list of bit-vector labels (Gaussian elim)."""
    pivots = {}
    for v in vectors:
        x = v
        while x:
            hb = x.bit_length() - 1
            if hb in pivots:
                x ^= pivots[hb]
            else:
                pivots[hb] = x
                break
    return len(pivots)


# ---------------------------------------------------------------------------
# exact linear algebra over Q
# ---------------------------------------------------------------------------

def transpose(A):
    if not A:
        return []
    return [list(col) for col in zip(*A)]


def mat_mul(A, B):
    if not A or not B:
        return []
    inner = len(B)
    cols = len(B[0])
    out = []
    for row in A:
        r = []
        for k in range(cols):
            s = Fraction(0)
            for t in range(inner):
                if row[t] != 0 and B[t][k] != 0:
                    s += row[t] * B[t][k]
            r.append(s)
        out.append(r)
    return out


def rref(M):
    """Exact RREF of a Fraction matrix; returns (M, pivot columns)."""
    M = [[Fraction(x) for x in row] for row in M]
    nrows = len(M)
    ncols = len(M[0]) if nrows else 0
    piv = []
    r = 0
    for c in range(ncols):
        p = None
        for i in range(r, nrows):
            if M[i][c] != 0:
                p = i
                break
        if p is None:
            continue
        M[r], M[p] = M[p], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(nrows):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        piv.append(c)
        r += 1
        if r == nrows:
            break
    return M, piv


def rank_q(rows, ncols=None):
    """Exact rank over Q (a zero-row matrix has rank 0)."""
    if not rows:
        return 0
    if ncols is None:
        ncols = len(rows[0])
    M, piv = rref([[Fraction(x) for x in row] for row in rows])
    del M, ncols
    return len(piv)


def nullspace(rows, ncols):
    """Exact basis of ``{v in Q^ncols : rows . v = 0}``."""
    if not rows:
        return [[Fraction(1) if i == j else Fraction(0)
                 for i in range(ncols)] for j in range(ncols)]
    M, piv = rref(rows)
    free = [c for c in range(ncols) if c not in piv]
    basis = []
    for fc in free:
        v = [Fraction(0)] * ncols
        v[fc] = Fraction(1)
        for i, pc in enumerate(piv):
            v[pc] = -M[i][fc]
        basis.append(v)
    return basis


def solve_exact(A, b, nvar):
    """Return one exact solution of ``A x = b`` or ``None`` if inconsistent."""
    aug = [[Fraction(x) for x in row] + [Fraction(y)]
           for row, y in zip(A, b)]
    M, piv = rref(aug)
    for row in M:
        if all(x == 0 for x in row[:nvar]) and row[nvar] != 0:
            return None
    x = [Fraction(0)] * nvar
    for i, pc in enumerate(piv):
        if pc < nvar:
            x[pc] = M[i][nvar]
    return x


# ---------------------------------------------------------------------------
# target / cap arithmetic (exact integers and Fractions)
# ---------------------------------------------------------------------------

def target_value(n):
    """min r in Z_{>0} with 16^n r^3 > 729^n, certified by both inequalities."""
    lhs = 16 ** n
    rhs = 729 ** n
    r = 1
    while lhs * r ** 3 <= rhs:
        r += 1
    if not (lhs * r ** 3 > rhs and lhs * (r - 1) ** 3 <= rhs):
        raise AssertionError('target certification failed')
    return r


def target_table(nmax=12):
    return [{'n': n, 'N': 4 ** n, 'target': target_value(n)}
            for n in range(1, nmax + 1)]


def rmax_crossing(N):
    """max r with 2 r^2 - r <= N^2 (crossing-cut Sylvester cap)."""
    r = 1
    while 2 * (r + 1) ** 2 - (r + 1) <= N * N:
        r += 1
    return r


def rmax_crossing_table(nmax=8):
    rows = []
    for n in range(1, nmax + 1):
        N = 4 ** n
        r = rmax_crossing(N)
        ok = (2 * r * r - r <= N * N) and (2 * (r + 1) ** 2 - (r + 1) > N * N)
        rows.append({'n': n, 'N': N, 'rmax_crossing': r, 'boundary_ok': ok})
    return rows


def trivial_D_minus_2(N):
    """Committed group-algebra bound ``Q(T_trivial^{tensor n}) <= 4^n - 2``."""
    return N - 2


def pauli_quadratic_upper(n):
    """Committed quadratic bound ``Q(M_{2^n}) <= 2^{n-1}(2^n + 1) - 1``."""
    m = 1 << n
    return (1 << (n - 1)) * (m + 1) - 1


def tensor_decomposition_lower_bounds(nmax=8):
    """Exact max-product DP over certified blocks.

    Blocks (committed; the small ones are re-certified in-lane): trivial
    ``{1: 2, 2: 6, 3: 16}``, pauli ``{1: 2, 2: 6}``.  Blocks compose because
    ``T_omega^{tensor a} (x) T_omega^{tensor b} = T_omega^{tensor (a+b)}`` and
    ``<r>_4 (x) <s>_4 = <rs>_4``.
    """
    blocks = {'trivial': {1: 2, 2: 6, 3: 16}, 'pauli': {1: 2, 2: 6}}
    out = {}
    for twist, blk in blocks.items():
        best = {0: 1}
        for n in range(1, nmax + 1):
            cands = [best[n - k] * val for k, val in blk.items() if k <= n]
            best[n] = max(cands)
        out[twist] = [best[n] for n in range(1, nmax + 1)]
    return out


def frontier_table(nmax=8):
    """Exact intervals ``[lower, upper]`` and target verdicts per n."""
    lower = tensor_decomposition_lower_bounds(nmax)
    cross = {row['n']: row['rmax_crossing'] for row in rmax_crossing_table(nmax)}
    rows = []
    for n in range(1, nmax + 1):
        N = 4 ** n
        tgt = target_value(n)
        up_triv = min(cross[n], trivial_D_minus_2(N))
        up_pauli = min(cross[n], trivial_D_minus_2(N), pauli_quadratic_upper(n))
        rows.append({
            'n': n, 'N': N, 'target': tgt,
            'trivial_lower': lower['trivial'][n - 1],
            'trivial_upper': up_triv,
            'trivial_status': ('obstructed' if up_triv < tgt else 'open'),
            'pauli_lower': lower['pauli'][n - 1],
            'pauli_upper': up_pauli,
            'pauli_status': ('obstructed' if up_pauli < tgt else 'open'),
        })
    return rows


# ---------------------------------------------------------------------------
# restriction certificates
# ---------------------------------------------------------------------------

def build_box_maps(m, twist, A, B, Cset, coeffs=None):
    """Local maps of a coordinate-box restriction (exact Fractions).

    ``A, B`` are ordered label lists and ``Cset`` is the (unordered) set of
    output labels; the matching is ``c_i = A[i] ^ B[i]``, and the tri-colored
    sum-free condition ``A[i] ^ B[j] not in Cset`` for ``i != j`` is checked.
    """
    N = 1 << m
    r = len(A)
    if len(B) != r or len(Cset) != r:
        raise ValueError('box legs must have equal length')
    if coeffs is None:
        coeffs = [1] * r
    match = [A[i] ^ B[i] for i in range(r)]
    if sorted(set(match)) != sorted(set(Cset)):
        raise ValueError('box matching broken')
    cset = set(Cset)
    for i in range(r):
        for j in range(r):
            if i != j and (A[i] ^ B[j]) in cset:
                raise ValueError('box not tri-colored sum-free')
    A0 = [[Fraction(0)] * N for _ in range(r)]
    A1 = [[Fraction(0)] * N for _ in range(r)]
    A2 = [[Fraction(0)] * N for _ in range(r)]
    A3 = [[Fraction(0)] * N for _ in range(r)]
    for i in range(r):
        A0[i][A[i]] = Fraction(1)
        A1[i][B[i]] = Fraction(1)
        A2[i][match[i]] = Fraction(coeffs[i])
        w = omega(A[i], B[i], m, twist)
        A3[i][match[i]] = Fraction(1, coeffs[i] * w)
    return [A0, A1, A2, A3]


def build_pair_class_maps(m, p_list, pairs, lambdas):
    """Pair-class character construction (committed family, rebuilt here).

    ``A_0 = A_1`` are the character rows of ``p_list``; the output label set is
    partitioned into disjoint pairs ``pairs[j] = (u_j, v_j)``; ``A_2`` carries
    the diagonal weights ``lambdas`` (dict on labels) and ``A_3`` the pair
    indicators.
    """
    N = 1 << m
    r = len(p_list)
    used = [c for pr in pairs for c in pr]
    if len(set(used)) != 2 * r:
        raise ValueError('pairs not disjoint')
    A0 = [[Fraction(chi(p, a)) for a in range(N)] for p in p_list]
    A1 = [row[:] for row in A0]
    A2 = [[Fraction(0)] * N for _ in range(r)]
    A3 = [[Fraction(0)] * N for _ in range(r)]
    for j, (u, v) in enumerate(pairs):
        for c in (u, v):
            A2[j][c] = Fraction(lambdas[c])
            A3[j][c] = Fraction(1)
    return [A0, A1, A2, A3]


def slice_maps(m, twist, maps, r):
    """Return ``x_c`` (r x r) and ``w_c`` (r x r) for every ``c in G``.

    ``x_c = sum_{a ^ b == c} omega(a,b) u_a (x) v_b`` written as an r x r
    matrix, and ``w_c = W_c Y_c^T = (A_2 e_c)(A_3 e_c)^T``.
    """
    N = 1 << m
    A0, A1, A2, A3 = maps
    xs, ws = [], []
    for c in range(N):
        X = [[Fraction(0)] * r for _ in range(r)]
        for a in range(N):
            co = omega(a, a ^ c, m, twist)
            b = a ^ c
            for i in range(r):
                v = A0[i][a]
                if v == 0:
                    continue
                for j in range(r):
                    u = A1[j][b]
                    if u == 0:
                        continue
                    X[i][j] += co * v * u
        xs.append(X)
        w = [[A2[i][c] * A3[j][c] for j in range(r)] for i in range(r)]
        ws.append(w)
    return xs, ws


def slice_identity_check(m, twist, maps, r):
    """Verify ``sum_c x_c (x) w_c == sum_j E_jj (x) E_jj`` exactly.

    Reports the ranks of the four local maps, of every ``w_c`` and of every
    ``x_c``.
    """
    N = 1 << m
    xs, ws = slice_maps(m, twist, maps, r)
    M = [[Fraction(0)] * (r * r) for _ in range(r * r)]
    for c in range(N):
        X, w = xs[c], ws[c]
        for i in range(r):
            for j in range(r):
                xv = X[i][j]
                if xv == 0:
                    continue
                row = M[i * r + j]
                for k in range(r):
                    for l in range(r):
                        wv = w[k][l]
                        if wv == 0:
                            continue
                        row[k * r + l] += xv * wv
    target = [[Fraction(0)] * (r * r) for _ in range(r * r)]
    for j in range(r):
        target[j * r + j][j * r + j] = Fraction(1)
    return {
        'ok': (M == target),
        'map_ranks': [rank_q(A, N) for A in maps],
        'w_ranks_max': max(rank_q(w, r) for w in ws),
        'w_ranks_min': min(rank_q(w, r) for w in ws),
        'x_ranks_min': min(rank_q(X, r) for X in xs),
        'x_ranks_max': max(rank_q(X, r) for X in xs),
    }


def direct_contraction_check(m, twist, maps, r, max_r4=4000):
    """Independent sparse direct contraction of the 4-party tensor identity."""
    N = 1 << m
    A0, A1, A2, A3 = maps
    if r ** 4 > max_r4:
        return {'ok': None, 'reason': 'r^4 above declared cap'}
    sup0 = [[a for a in range(N) if A0[i][a] != 0] for i in range(r)]
    sup1 = [[b for b in range(N) if A1[j][b] != 0] for j in range(r)]
    sup2 = [[c for c in range(N) if A2[k][c] != 0] for k in range(r)]
    sup3 = [[c for c in range(N) if A3[l][c] != 0] for l in range(r)]
    set2 = [set(v) for v in sup2]
    set3 = [set(v) for v in sup3]
    out = {}
    for i in range(r):
        for j in range(r):
            for k in range(r):
                for l in range(r):
                    s = Fraction(0)
                    for a in sup0[i]:
                        for b in sup1[j]:
                            c = a ^ b
                            if c in set2[k] and c in set3[l]:
                                s += (omega(a, b, m, twist) * A0[i][a]
                                      * A1[j][b] * A2[k][c] * A3[l][c])
                    if s != 0:
                        out[(i, j, k, l)] = s
    unit = {(j, j, j, j): Fraction(1) for j in range(r)}
    return {
        'ok': out == unit,
        'nz_terms': len(out),
        'support_sizes': [len(v) for v in sup0],
        'all_map_ranks_equal_r': all(rank_q(A, N) == r for A in maps),
    }


# ---------------------------------------------------------------------------
# Theorem B1 audit: one-sided character ansatz
# ---------------------------------------------------------------------------

def pattern_classes(m, p_list):
    """Pattern classes (cosets of ``V^perp``, ``V = span_F2{p_i}``)."""
    N = 1 << m
    classes = {}
    for c in range(N):
        pat = tuple(chi(p, c) for p in p_list)
        classes.setdefault(pat, []).append(c)
    return classes


def character_ansatz_report(m, twist, maps, r, p_list, max_rank_checks=64):
    """Audit a restriction against Theorem B1 (one-sided character ansatz).

    Requires ``A_0`` to be exactly the character matrix of ``p_list`` (that is
    ``C = I``; Lemma B0 shows the general mixing reduces to diagonal scaling).
    Computed exactly:

    * ``t = dim_F2 span{p_i}`` and the pattern classes, all of size ``N/2^t``;
    * the slice matrices ``w_c`` and ``S_sigma = sum_{c in class sigma} w_c``;
    * the Fourier coefficient matrices ``F_i = sum_sigma pat[i] S_sigma``
      (equal to ``sum_c chi(p_i, c) w_c``) and whether ``F_i = a_i E_ii``;
    * the exact decomposition ``S_sigma = D(sigma) + G(sigma)`` with ``D``
      invertible diagonal and ``rank G(sigma) <= 2^t - r``;
    * the numerical content of ``2r <= 2^t + N/2^t``.
    """
    N = 1 << m
    A0, A1, A2, A3 = maps
    A0_expected = [[Fraction(chi(p, a)) for a in range(N)] for p in p_list]
    is_character_matrix = (A0 == A0_expected)
    t = rank_f2(p_list)
    classes = pattern_classes(m, p_list)
    class_sizes = sorted(set(len(v) for v in classes.values()))
    num_pat = len(classes)
    s = N >> t
    ws = [[[A2[i][c] * A3[j][c] for j in range(r)] for i in range(r)]
          for c in range(N)]
    pats = sorted(classes.keys())
    S = {}
    for pat in pats:
        Sm = [[Fraction(0)] * r for _ in range(r)]
        for c in classes[pat]:
            for a in range(r):
                for b in range(r):
                    if ws[c][a][b] != 0:
                        Sm[a][b] += ws[c][a][b]
        S[pat] = Sm
    Fhat = {}
    for i in range(r):
        M = [[Fraction(0)] * r for _ in range(r)]
        for pat in pats:
            sgn = pat[i]
            for a in range(r):
                for b in range(r):
                    if S[pat][a][b] != 0:
                        M[a][b] += sgn * S[pat][a][b]
        Fhat[i] = M
    # equality with the direct Fourier coefficient sum_c chi(p_i,c) w_c
    fourier_cross_check = True
    for i, p in enumerate(p_list):
        M = [[Fraction(0)] * r for _ in range(r)]
        for c in range(N):
            sgn = chi(p, c)
            for a in range(r):
                for b in range(r):
                    if ws[c][a][b] != 0:
                        M[a][b] += sgn * ws[c][a][b]
        if M != Fhat[i]:
            fourier_cross_check = False
    f_diagonal = all(
        Fhat[i][a][b] == 0
        for i in range(r) for a in range(r) for b in range(r) if a != b)
    f_diag_nonzero = all(Fhat[i][i][i] != 0 for i in range(r))
    f_diag_position_ok = all(
        Fhat[i][j][j] == 0
        for i in range(r) for j in range(r) if i != j)
    rank_S_max = max(rank_q(S[pat], r) for pat in pats)
    rank_D_ok = True
    rank_G_max = 0
    rank_F_ok = True
    for pat in pats[:max_rank_checks]:
        D = [[Fraction(0)] * r for _ in range(r)]
        for i in range(r):
            D[i][i] = Fraction(1, num_pat) * Fhat[i][i][i] * pat[i]
        if rank_q(D, r) != r:
            rank_D_ok = False
        G = [[S[pat][a][b] - D[a][b] for b in range(r)] for a in range(r)]
        rg = rank_q(G, r)
        rank_G_max = max(rank_G_max, rg)
        if rg > num_pat - r:
            rank_F_ok = False
    return {
        'is_character_matrix': is_character_matrix,
        't': t,
        'num_pattern_classes': num_pat,
        'class_sizes': class_sizes,
        's_class_size': s,
        'classes_equal_size_s': class_sizes == [s],
        'F_equals_direct_fourier': fourier_cross_check,
        'F_diagonal': f_diagonal and f_diag_position_ok,
        'F_diag_nonzero_all': f_diag_nonzero,
        'rank_S_max': rank_S_max,
        'rank_S_le_s': rank_S_max <= s,
        'rank_D_is_r': rank_D_ok,
        'rank_G_max': rank_G_max,
        'rank_G_le_num_pat_minus_r': rank_F_ok,
        'lhs_2r': 2 * r,
        'rhs_2t_plus_s': num_pat + s,
        'bound_holds': 2 * r <= num_pat + s,
    }


def cmom_lemma_grid(r_max=3, vals=(-1, 0, 1)):
    """Bounded exact grid check of the C-monomial lemma (Lemma B0).

    Reduction: with ``A_0 = C`` times the ``r`` character rows (``C``
    invertible), the restricted identity reads
    ``N sum_k e_k (x) G_{.k} (x) F_k = sum_j f_j (x) E_jj`` with ``f_j`` the
    columns of ``C^{-1}``.  Comparing the ``e_k`` coefficient on the first leg
    gives, for every ``k``, the matrix equation ``N (G_{.k})_i F_k
    = (C^{-1})_{ki} E_ii`` for all ``i``, i.e. ``r^3`` scalar equations in the
    ``r^2`` entries of ``F_k``.  We enumerate every nonzero row ``a`` of a
    putative ``C^{-1}`` and every nonzero ``v = G_{.k}`` on the grid, solve the
    system exactly over Q, and count violations: rows ``a`` with at least two
    nonzero entries admitting a nonzero solution ``F_k`` (Lemma B0 claims
    none).  Every nonzero row vector on the grid is a row of an invertible
    matrix, so the row enumeration covers all invertible ``C^{-1}``.
    """
    r = r_max
    nvar = r * r
    checked = 0
    violations = 0
    rows_seen = 0
    for a in product(vals, repeat=r):
        if all(x == 0 for x in a):
            continue
        rows_seen += 1
        multi = sum(1 for x in a if x != 0) > 1
        for v in product(vals, repeat=r):
            if all(x == 0 for x in v):
                continue
            A = []
            b = []
            for i in range(r):
                for p in range(r):
                    for q in range(r):
                        eq = [Fraction(0)] * nvar
                        eq[p * r + q] += Fraction(v[i])
                        A.append(eq)
                        b.append(Fraction(a[i]) if (p == i and q == i)
                                 else Fraction(0))
            sol = solve_exact(A, b, nvar)
            checked += 1
            if not multi:
                continue
            if sol is None:
                continue
            nonzero = any(x != 0 for x in sol) or bool(nullspace(A, nvar))
            if nonzero:
                violations += 1
    # coverage: every invertible C^{-1} on the grid for r = 2 has its rows
    # among the enumerated rows (checked explicitly)
    invertible_r2 = 0
    cov_ok = True
    if r >= 2:
        for entries in product(vals, repeat=4):
            C2 = [list(entries[:2]), list(entries[2:])]
            if rank_q(C2, 2) != 2:
                continue
            invertible_r2 += 1
            for row in C2:
                if all(x == 0 for x in row):
                    cov_ok = False
    return {
        'r_max': r_max,
        'value_grid': list(vals),
        'rows_enumerated': rows_seen,
        'systems_checked': checked,
        'violations': violations,
        'invertible_2x2_on_grid': invertible_r2,
        'row_coverage_ok': cov_ok,
        'lemma_B0_holds_on_grid': violations == 0 and cov_ok,
    }


def orthogonality_check(mmax=6, pmax=6):
    """Exact check of ``sum_{sigma in L} sigma_i sigma_j = |L| delta_ij``."""
    out = []
    for m in range(1, mmax + 1):
        N = 1 << m
        sets = 0
        for r in range(1, min(pmax, N - 1) + 1):
            for p_list in _bounded_character_sets(N, r):
                t = rank_f2(p_list)
                classes = pattern_classes(m, p_list)
                pats = sorted(classes.keys())
                if len(pats) != (1 << t):
                    raise AssertionError('pattern count mismatch')
                for i in range(r):
                    for j in range(r):
                        acc = sum(pat[i] * pat[j] for pat in pats)
                        want = len(pats) if i == j else 0
                        if acc != want:
                            raise AssertionError('character orthogonality')
                sets += 1
        out.append({'m': m, 'character_sets_checked': sets})
    return out


def _bounded_character_sets(N, r, cap=40):
    """Deterministic bounded family of character sets (declared cap)."""
    out = []
    # standard families: consecutive blocks, weight-1 vectors, and the
    # lexicographically first r-tuples with distinct elements (bounded)
    out.append(list(range(1, r + 1)))
    out.append([1 << (i % (N.bit_length() - 1)) for i in range(r)])
    if N - 1 >= r:
        out.append([(N - 1 - i) for i in range(r)])
    cnt = 0
    for start in range(1, N):
        tup = [(start + i) % N for i in range(r)]
        if len(set(tup)) != r or 0 in tup:
            continue
        out.append(tup)
        cnt += 1
        if cnt >= cap:
            break
    uniq = []
    seen = set()
    for tup in out:
        if len(set(tup)) != r or any(x == 0 or x >= N for x in tup):
            continue
        key = tuple(sorted(tup))
        if key in seen:
            continue
        seen.add(key)
        uniq.append(list(tup))
    return uniq


# ---------------------------------------------------------------------------
# Lemma A audit: output-slice linear dependencies
# ---------------------------------------------------------------------------

def dep_kernel_report(m, twist, maps, r, max_combo=64, max_t_tries=8):
    """Exact kernel of ``lambda -> sum_c lambda_c w_c`` (Lemma A audit).

    Records the exact dimension, ``d_w``, the maximum support over the RREF
    kernel basis, and ``max_support_generic``: the support of a deterministic
    combination of basis vectors built to attain the union of the basis
    supports (over the infinite field Q a generic combination attains it; the
    explicit combination below is verified exactly).
    """
    N = 1 << m
    A0, A1, A2, A3 = maps
    wcols = []
    for c in range(N):
        w = [[A2[i][c] * A3[j][c] for j in range(r)] for i in range(r)]
        wcols.append([w[i][j] for i in range(r) for j in range(r)])
    rows = [[wcols[c][t2] for c in range(N)] for t2 in range(r * r)]
    basis = nullspace(rows, N)
    dim_ker = len(basis)
    d_w = N - dim_ker
    supports = [sum(1 for x in v if x != 0) for v in basis]
    # deterministic combination reaching the union support
    cur = [Fraction(0)] * N
    cur_sup = set()
    for b in basis:
        bsup = {c for c in range(N) if b[c] != 0}
        if bsup <= cur_sup:
            continue
        for t in range(1, max_t_tries + 1):
            cand = [cur[c] + t * b[c] for c in range(N)]
            csup = {c for c in range(N) if cand[c] != 0}
            if csup >= cur_sup | bsup:
                cur = cand
                cur_sup = csup
                break
        else:
            cand = [cur[c] + 1 * b[c] for c in range(N)]
            cur = cand
            cur_sup = {c for c in range(N) if cand[c] != 0}
    in_kernel = all(
        all(sum(cur[c] * wcols[c][t2] for c in range(N)) == 0
            for t2 in range(r * r)) for _ in [0])
    combo_max_support = 0
    combos_tested = 0
    if 0 < dim_ker <= 6:
        for mask in range(1, min(1 << dim_ker, max_combo + 1)):
            v = [Fraction(0)] * N
            for bi in range(dim_ker):
                if (mask >> bi) & 1:
                    for c in range(N):
                        v[c] += basis[bi][c]
            if all(x == 0 for x in v):
                continue
            combos_tested += 1
            combo_max_support = max(combo_max_support,
                                    sum(1 for x in v if x != 0))
    generic_support = len(cur_sup) if in_kernel else 0
    max_support = max(supports + [combo_max_support, generic_support])
    bound = 2 * (N - r)
    return {
        'dim_ker': dim_ker,
        'd_w': d_w,
        'basis_max_support': max(supports) if supports else 0,
        'combo_max_support': combo_max_support,
        'combos_tested': combos_tested,
        'max_support_generic': generic_support,
        'max_support_generic_vector_in_kernel': in_kernel,
        'max_support_seen': max_support,
        'lemma_A_bound_2(N-r)': bound,
        'within_bound': max_support <= bound,
        'd_w_ge_2r_minus_N': d_w >= 2 * r - N,
    }


def slice_dimension_method_table(nmax=6):
    """Exact arithmetic of the slice-dimension + dependency method no-go.

    ``d_x + d_w <= N + r`` (Sylvester on the slice matrix product of rank r),
    ``d_x >= 2r - N`` (rank of every ``x_c``) and ``d_w >= 2r - N`` (Lemma A)
    combine to ``4r - 3N <= r``, i.e. ``r <= N`` (trivial).
    """
    rows = []
    for n in range(1, nmax + 1):
        N = 4 ** n
        largest_ok = None
        for r in range(1, N + 1):
            if 4 * r - 3 * N <= r:
                largest_ok = r
        rows.append({
            'n': n, 'N': N,
            'largest_r_not_excluded': largest_ok,
            'trivial_bound_N': N,
            'method_is_trivial': largest_ok == N,
        })
    return rows


def character_family_caps_table(nmax=4):
    """Cap from Theorem B1 in the one-sided character ansatz, per (N, t).

    ``2r <= 2^t + N/2^t`` with ``2^t >= r``; the family cap is the maximum over
    admissible ``t <= m`` of ``floor((2^t + N/2^t)/2)``.
    """
    rows = []
    for n in range(1, nmax + 1):
        m = 2 * n
        N = 1 << m
        per_t = []
        for t in range(1, m + 1):
            num = (1 << t) + (N >> t)
            cap_floor = num // 2
            per_t.append({
                't': t,
                'cap_floor': cap_floor,
                'rhs': num,
                'r_cap_effective': min(cap_floor, 1 << t),
            })
        family_cap = max(row['r_cap_effective'] for row in per_t)
        rows.append({
            'n': n, 'm': m, 'N': N,
            'target': target_value(n),
            'per_t': per_t,
            'family_cap': family_cap,
            'obstructs_target': family_cap < target_value(n),
        })
    return rows
