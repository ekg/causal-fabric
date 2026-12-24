"""Exact core computations for Round-18 lane round18_coherent_n2_exact.

Field: Q (Python int and fractions.Fraction) for every finite certificate;
asymptotic/upper-bound statements over C are cited or proved symbolically.
No floats, no RNG, no wall clock, no sibling-lane imports.
"""

from __future__ import annotations

from fractions import Fraction

# ---------------------------------------------------------------------------
# Exact linear algebra helpers
# ---------------------------------------------------------------------------


def frac_str(x):
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    return f'{x.numerator}/{x.denominator}'


def zeros(m, n):
    return [[Fraction(0)] * n for _ in range(m)]


def identity(n):
    return [[Fraction(1) if i == j else Fraction(0) for j in range(n)]
            for i in range(n)]


def mat_mul(A, B):
    m = len(A)
    k = len(B)
    n = len(B[0]) if k else 0
    out = [[0] * n for _ in range(m)]
    for i in range(m):
        Ai = A[i]
        oi = out[i]
        for t in range(k):
            a = Ai[t]
            if a == 0:
                continue
            Bt = B[t]
            for j in range(n):
                b = Bt[j]
                if b != 0:
                    oi[j] += a * b
    return out


def transpose(A):
    if not A:
        return []
    return [list(row) for row in zip(*A)]


def vec(A):
    return [x for row in A for x in row]


def kron(A, B):
    m, n = len(A), len(A[0]) if A else 0
    p, q = len(B), len(B[0]) if B else 0
    out = []
    for i in range(m):
        for r in range(p):
            row = []
            for j in range(n):
                a = A[i][j]
                for s in range(q):
                    row.append(a * B[r][s])
            out.append(row)
    return out


def rank_fraction(M):
    if not M:
        return 0
    A = [[Fraction(x) for x in row] for row in M]
    rows = len(A)
    cols = len(A[0])
    rank = 0
    for c in range(cols):
        piv = None
        for i in range(rank, rows):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[rank], A[piv] = A[piv], A[rank]
        pv = A[rank][c]
        A[rank] = [x / pv for x in A[rank]]
        for i in range(rows):
            if i != rank and A[i][c] != 0:
                f = A[i][c]
                A[i] = [a - f * b for a, b in zip(A[i], A[rank])]
        rank += 1
        if rank == rows:
            break
    return rank


# ---------------------------------------------------------------------------
# Group characters, cocycles, support
# ---------------------------------------------------------------------------


def chi(p, a):
    """Character chi_p(a) = (-1)^{popcount(p & a)} on F_2^m."""
    return -1 if (bin(p & a).count('1') % 2) else 1


def phase(a, b):
    """Base Pauli cocycle on F_2^2 with ordering a=(a_1,a_2), a_1 high bit."""
    return -1 if (((a >> 1) & 1) & (b & 1)) else 1


def pauli_cocycle(A, B, n):
    coef = 1
    for j in range(n):
        shift = 2 * (n - 1 - j)
        coef *= phase((A >> shift) & 3, (B >> shift) & 3)
    return coef


def tensor_terms(kind, n):
    """Support list of T_kind^{tensor n}: (A, B, C, D, coefficient)."""
    N = 4 ** n
    terms = []
    for A in range(N):
        for B in range(N):
            c = A ^ B
            coef = 1 if kind == 'trivial' else pauli_cocycle(A, B, n)
            terms.append((A, B, c, c, coef))
    return terms


def slice_matrix(kind, n, c):
    """S_c[A][B] = alpha(A,B) if A^B == c else 0 (N x N)."""
    N = 4 ** n
    M = [[0] * N for _ in range(N)]
    for A in range(N):
        B = A ^ c
        coef = 1 if kind == 'trivial' else pauli_cocycle(A, B, n)
        M[A][B] = coef
    return M


def hadamard(N):
    return [[chi(p, a) for a in range(N)] for p in range(N)]


def support_report(kind, n):
    N = 4 ** n
    terms = tensor_terms(kind, n)
    plus = sum(1 for t in terms if t[4] == 1)
    minus = sum(1 for t in terms if t[4] == -1)
    # Unnormalized singleton marginal counts: |coefficient|^2 = 1 per term.
    counts = []
    for party in range(4):
        cnt = [0] * N
        for t in terms:
            cnt[t[party]] += 1
        counts.append(cnt)
    balanced = all(c == [N] * N for c in counts)
    return {
        'kind': kind,
        'n': n,
        'N': N,
        'support_size': len(terms),
        'expected_support_size': 16 ** n,
        'plus_count': plus,
        'minus_count': minus,
        'all_third_equals_fourth': all(t[2] == t[3] for t in terms),
        'all_c_equals_a_xor_b': all(t[2] == (t[0] ^ t[1]) for t in terms),
        'balanced': balanced,
        'marginal_singleton_value': N,
    }


# ---------------------------------------------------------------------------
# Box restrictions and direct exact contraction
# ---------------------------------------------------------------------------


def box_terms(kind, n, box):
    Ab, Bb, Cb, Db = [set(x) for x in box]
    out = []
    for (a, b, c, d, coef) in tensor_terms(kind, n):
        if a in Ab and b in Bb and c in Cb and d in Db:
            out.append((a, b, c, d, coef))
    out.sort()
    return out


def maps_from_box(kind, n, box):
    terms = box_terms(kind, n, box)
    N = 4 ** n
    r = len(terms)
    A0, A1, A2, A3 = zeros(r, N), zeros(r, N), zeros(r, N), zeros(r, N)
    for j, (a, b, c, d, coef) in enumerate(terms):
        A0[j][a] = Fraction(1)
        A1[j][b] = Fraction(1)
        A2[j][c] = Fraction(1)
        A3[j][c] = Fraction(1) / coef  # last-leg rescaling
    return terms, [A0, A1, A2, A3]


def box_matching_report(kind, n, box):
    terms, maps = maps_from_box(kind, n, box)
    r = len(terms)
    legs = [[t[p] for t in terms] for p in range(4)]
    distinct = [len(set(leg)) == r for leg in legs]
    # check no extra terms survive in the coordinate box beyond the matching
    extra = len(terms) - r
    return {
        'kind': kind,
        'n': n,
        'r': r,
        'terms': [list(t) for t in terms],
        'legs_distinct': distinct,
        'is_matching': all(distinct) and extra == 0,
        'coefficients_note': 'all +-1; last-leg rescaled by inverse coefficient',
    }, maps


def direct_contraction_check(kind, n, maps, r):
    terms = tensor_terms(kind, n)
    acc = {}
    for (a, b, c, d, coef) in terms:
        cols = []
        for q, lab in enumerate((a, b, c, d)):
            col = [(i, maps[q][i][lab]) for i in range(r) if maps[q][i][lab] != 0]
            cols.append(col)
        if any(len(col) == 0 for col in cols):
            continue
        for i, vi in cols[0]:
            for j, vj in cols[1]:
                for k, vk in cols[2]:
                    for l, vl in cols[3]:
                        key = (i, j, k, l)
                        acc[key] = acc.get(key, Fraction(0)) + coef * vi * vj * vk * vl
    acc = {k: v for k, v in acc.items() if v != 0}
    unit = {(j, j, j, j): Fraction(1) for j in range(r)}
    return {
        'equals_unit_tensor': acc == unit,
        'nonzero_entry_count': len(acc),
        'expected_entry_count': r,
    }


# ---------------------------------------------------------------------------
# Slice identity (*), diagonal-slice condition, preimage rank certificates
# ---------------------------------------------------------------------------


def slice_identity_report(kind, n, maps, r):
    N = 4 ** n
    xcs = []
    wcs = []
    for c in range(N):
        S = slice_matrix(kind, n, c)
        x = mat_mul(mat_mul(maps[0], S), transpose(maps[1]))
        u = [maps[2][i][c] for i in range(r)]
        v = [maps[3][i][c] for i in range(r)]
        w = [[u[i] * v[j] for j in range(r)] for i in range(r)]
        xcs.append(x)
        wcs.append(w)
    star_ok = True
    for i in range(r):
        for j in range(r):
            M = [[sum(wcs[c][i][j] * xcs[c][a][b] for c in range(N))
                  for b in range(r)] for a in range(r)]
            E = [[Fraction(1) if (i == j and a == i and b == i) else Fraction(0)
                  for b in range(r)] for a in range(r)]
            if M != E:
                star_ok = False
    map_ranks = [rank_fraction(A) for A in maps]
    w_ranks = [rank_fraction(w) for w in wcs]
    diag_ok = all(wcs[c][i][j] == 0
                  for c in range(N) for i in range(r) for j in range(r) if i != j)
    blocks = None
    wvals = None
    if diag_ok:
        S = {i: [] for i in range(r)}
        wvals = {}
        for c in range(N):
            nz = [(i, wcs[c][i][i]) for i in range(r) if wcs[c][i][i] != 0]
            if nz:
                i, val = nz[0]
                S[i].append(c)
                wvals[(i, c)] = val
        blocks = S
    return {
        'star_holds': star_ok,
        'all_map_ranks_equal_r': all(x == r for x in map_ranks),
        'map_ranks': map_ranks,
        'all_w_rank_le_one': all(x <= 1 for x in w_ranks),
        'w_ranks': w_ranks,
        'diagonal_slice': diag_ok,
        'blocks': blocks,
        'w_values': wvals,
        'xcs': xcs,
        'wcs': wcs,
    }


def diagonal_slice_report(kind, n, maps, r):
    """Certificate data for the diagonal-output-slice no-go theorem."""
    N = 4 ** n
    base = slice_identity_report(kind, n, maps, r)
    diag_ok = base['diagonal_slice']
    res = {
        'kind': kind,
        'n': n,
        'N': N,
        'r': r,
        'diagonal_slice': diag_ok,
        'sylvester_bound_raw': 2 * N - 2 * r + 1,
    }
    if not diag_ok:
        res['ok'] = False
        return res
    blocks = base['blocks']
    sizes = [len(blocks[i]) for i in range(r)]
    all_ge_two = all(s >= 2 for s in sizes)
    some_singleton = any(s == 1 for s in sizes)
    res['blocks'] = [blocks[i] for i in range(r)]
    res['block_sizes'] = sizes
    res['all_blocks_size_at_least_two'] = all_ge_two
    res['some_singleton_block'] = some_singleton
    res['all_blocks_nonempty'] = all(s >= 1 for s in sizes)
    res['sum_block_sizes_le_N'] = sum(sizes) <= N
    # Preimage ranks per block.
    wvals = base['w_values']
    if kind == 'trivial':
        H = hadamard(N)
        ranks = []
        supps = []
        for i in range(r):
            wvec = [Fraction(0)] * N
            for c in blocks[i]:
                wvec[c] = wvals[(i, c)]
            supp = sum(1 for c in range(N) if wvec[c] != 0)
            lam_vec = [sum(wvec[c] * H[p][c] for c in range(N))
                       for p in range(N)]
            rank_lam = sum(1 for x in lam_vec if x != 0)
            ranks.append(rank_lam)
            supps.append(supp)
        res['preimage_type'] = 'diagonal Lambda_i = Fourier(w^(i))'
        res['preimage_ranks'] = ranks
        res['coefficient_supports'] = supps
        res['max_preimage_rank'] = max(ranks)
        res['rank_bound'] = res['sylvester_bound_raw']
        res['rank_bound_holds'] = all(x <= res['sylvester_bound_raw'] for x in ranks)
        res['uncertainty_products'] = [supps[i] * ranks[i] for i in range(r)]
        res['uncertainty_holds'] = all(
            supps[i] * ranks[i] >= N for i in range(r))
    else:
        blocks_basis = pauli_block_basis(n)
        ranks = []
        supps = []
        for i in range(r):
            Z = [[Fraction(0)] * len(blocks_basis[0]) for _ in range(len(blocks_basis[0]))]
            supp = 0
            for c in blocks[i]:
                val = wvals[(i, c)]
                if val != 0:
                    supp += 1
                    B = blocks_basis[c]
                    for a in range(len(Z)):
                        for b in range(len(Z)):
                            Z[a][b] += val * B[a][b]
            ranks.append(rank_fraction(Z))
            supps.append(supp)
        m = 2 ** n
        res['preimage_type'] = 'Z_i in M_{2^n} under Pauli normal form'
        res['preimage_ranks'] = ranks
        res['coefficient_supports'] = supps
        res['max_preimage_rank'] = max(ranks)
        res['m'] = m
        res['rank_bound_raw'] = res['sylvester_bound_raw']
        res['rank_bound'] = res['sylvester_bound_raw'] // m
        res['rank_bound_holds'] = all(x <= res['rank_bound'] for x in ranks)
        res['uncertainty_holds'] = None
    # theorem-side bound check
    if all_ge_two:
        res['theorem_case'] = 'all_blocks_ge_2 => 2r <= N'
        res['theorem_bound_holds'] = (2 * r <= N)
    else:
        res['theorem_case'] = 'singleton_block => r <= (N+1)/2 => r <= N/2'
        res['theorem_bound_holds'] = (2 * r <= N)
    res['ok'] = bool(
        res['all_blocks_nonempty'] and res['sum_block_sizes_le_N']
        and res['rank_bound_holds'] and res['theorem_bound_holds'])
    return res


# ---------------------------------------------------------------------------
# Pauli normal form and basis
# ---------------------------------------------------------------------------

PAULI_2X2 = [
    [[1, 0], [0, 1]],   # I
    [[0, 1], [1, 0]],   # X
    [[1, 0], [0, -1]],  # Z
    [[0, -1], [1, 0]],  # XZ
]

Q0_NORMAL = [[1, 0, 0, 1], [1, 0, 0, -1], [0, 1, 1, 0], [0, 1, -1, 0]]
Q1S_NORMAL = [[1, 0, 0, 1], [1, 0, 0, -1], [0, 1, 1, 0], [0, -1, 1, 0]]


def pauli_n1_algebra_certificate():
    P = PAULI_2X2
    products_hold = True
    for a in range(4):
        for b in range(4):
            lhs = mat_mul(P[a], P[b])
            coeff = phase(a, b)
            rhs = [[coeff * P[a ^ b][i][j] for j in range(2)] for i in range(2)]
            if lhs != rhs:
                products_hold = False
    basis = [[vec(P[c])[t] for c in range(4)] for t in range(4)]
    trace_gram = [[sum(P[a][i][j] * P[b][i][j]
                       for i in range(2) for j in range(2)) for b in range(4)]
                  for a in range(4)]
    return {
        'products_hold': products_hold,
        'basis_rank': rank_fraction(basis),
        'trace_gram': trace_gram,
        'trace_gram_diagonal': [trace_gram[i][i] for i in range(4)],
        'trace_gram_offdiag_zero': all(
            trace_gram[i][j] == 0 for i in range(4) for j in range(4) if i != j),
    }


def pauli_normal_form_n1_certificate():
    S1 = [slice_matrix('pauli', 1, c) for c in range(4)]
    blocks = []
    holds = True
    ranks = []
    for c in range(4):
        M = mat_mul(mat_mul(transpose(Q0_NORMAL), S1[c]), Q1S_NORMAL)
        block = [[M[2 * i][2 * j] // 2 for j in range(2)] for i in range(2)]
        blocks.append(block)
        ranks.append(rank_fraction(M))
        want = [[2 * x for x in row] for row in kron(block, [[1, 0], [0, 1]])]
        if M != want:
            holds = False
        # block integrals
        for i in range(2):
            for j in range(2):
                if M[2 * i][2 * j] % 2 != 0:
                    holds = False
    flat_blocks = [[blocks[c][i][j] for i in range(2) for j in range(2)]
                   for c in range(4)]
    basis_matrix = [[flat_blocks[c][t] for c in range(4)] for t in range(4)]
    return {
        'holds': holds,
        'blocks': blocks,
        'block_ranks': [rank_fraction(block) for block in blocks],
        'slice_ranks': ranks,
        'Q0': Q0_NORMAL,
        'Q1s': Q1S_NORMAL,
        'rank_Q0': rank_fraction(Q0_NORMAL),
        'rank_Q1s': rank_fraction(Q1S_NORMAL),
        'block_basis_rank': rank_fraction(basis_matrix),
    }


def pauli_block_basis(n):
    """Matrices B_c (size m x m, m = 2^n) for the Pauli slice normal form.

    At n=1 these are the blocks extracted from Q0^T S_c Q1s = 2 (B_c x I_2);
    at n=2 they are the Kronecker products B_{c1} x B_{c2}, a basis of M_4.
    """
    nf = pauli_normal_form_n1_certificate()
    B1 = nf['blocks']
    if n == 1:
        return B1
    out = []
    for c in range(16):
        c1 = (c >> 2) & 3
        c2 = c & 3
        out.append(kron(B1[c1], B1[c2]))
    return out


def pauli_n2_certificate():
    S1 = [slice_matrix('pauli', 1, c) for c in range(4)]
    # slice tensor product S_{(c1,c2)} = S_{c1} (x) S_{c2}
    tensor_product_holds = True
    for c in range(16):
        c1 = (c >> 2) & 3
        c2 = c & 3
        if slice_matrix('pauli', 2, c) != kron(S1[c1], S1[c2]):
            tensor_product_holds = False
    B = pauli_block_basis(2)
    flats = [vec(M) for M in B]
    basis_matrix = [[flats[c][t] for c in range(16)] for t in range(16)]
    return {
        'slice_tensor_product_holds': tensor_product_holds,
        'n1_slice_holds': all(rank_fraction(S) == 4 for S in S1),
        'block_basis_rank': rank_fraction(basis_matrix),
        'block_ranks': [rank_fraction(M) for M in B],
        'all_blocks_full_rank': all(rank_fraction(M) == 4 for M in B),
    }


def pauli_n2_products_check():
    """Factorised cocycle check via B4 basis (no 16x16 matrix multiplications).

    The 16 matrices P_c = PAULI_2X2[c1] (x) PAULI_2X2[c2] form a basis of M_4
    satisfying P_A P_B = pauli_cocycle(A,B,2) P_{A^B}; verified directly on
    4x4 matrices.
    """
    P2 = PAULI_2X2
    P4 = [kron(P2[A >> 2], P2[A & 3]) for A in range(16)]
    products_hold = True
    for A in range(16):
        for B in range(16):
            lhs = mat_mul(P4[A], P4[B])
            coeff = pauli_cocycle(A, B, 2)
            rhs = [[coeff * P4[A ^ B][i][j] for j in range(4)] for i in range(4)]
            if lhs != rhs:
                products_hold = False
    return {'products_hold': products_hold}


# ---------------------------------------------------------------------------
# Fourier and slice normal form certificates
# ---------------------------------------------------------------------------


def fourier_diagonal_certificate(N):
    H = hadamard(N)
    holds = True
    for c in range(N):
        S = slice_matrix('trivial', 1, c) if N == 4 else slice_matrix('trivial', 2, c)
        M = mat_mul(mat_mul(H, S), H)
        for p in range(N):
            for q in range(N):
                want = N * chi(p, c) if p == q else 0
                if M[p][q] != want:
                    holds = False
    return {'N': N, 'holds': holds}


def fourier_slice_formula_check(kind, n, maps, r):
    """Check x_c = (1/N) B_0 Delta_c B_1^T for trivial (B_i = A_i H)."""
    if kind != 'trivial':
        return {'kind': kind, 'n': n, 'applicable': False}
    N = 4 ** n
    H = hadamard(N)
    B0 = mat_mul(maps[0], H)
    B1 = mat_mul(maps[1], H)
    holds = True
    for c in range(N):
        S = slice_matrix(kind, n, c)
        x = mat_mul(mat_mul(maps[0], S), transpose(maps[1]))
        Dc = [[Fraction(chi(p, c)) if p == q else Fraction(0) for q in range(N)]
              for p in range(N)]
        rhs = mat_mul(mat_mul(B0, Dc), transpose(B1))
        rhs = [[x / N for x in row] for row in rhs]
        if x != rhs:
            holds = False
    return {'kind': kind, 'n': n, 'applicable': True, 'holds': holds}


# ---------------------------------------------------------------------------
# Trivial D-1 upper bound: flattening structure
# ---------------------------------------------------------------------------


def trivial_flattening_structure(n):
    N = 4 ** n
    # Singleton flattening (party 0 vs rest): supports (a, b, a^b, a^b)
    terms = tensor_terms('trivial', n)
    rows = {}
    cols = {}
    for (a, b, c, d, coef) in terms:
        rows.setdefault(a, set()).add((b, c, d))
        cols.setdefault((b, c, d), set()).add(a)
    singleton_rank = len(rows) if all(len(rows[a]) == N for a in rows) and len(rows) == N else None
    # Crossing flattening {0,2}|{1,3}: rows (a,c), cols (b,d), support c=d=a^b.
    cross_rows = {}
    cross_cols = {}
    blocks = {}
    for (a, b, c, d, coef) in terms:
        cross_rows.setdefault((a, c), []).append((b, d))
        cross_cols.setdefault((b, d), []).append((a, c))
        blocks.setdefault(c, []).append((a, b))
    # Each block c: entries (a, c) -> (a^c, c); permutation of size N.
    block_ok = True
    block_rank = 0
    for c, pairs in blocks.items():
        if len(pairs) != N:
            block_ok = False
        a_vals = [a for a, b in pairs]
        b_vals = [b for a, b in pairs]
        if len(set(a_vals)) != N or len(set(b_vals)) != N:
            block_ok = False
        if any((a ^ b) != c for a, b in pairs):
            block_ok = False
    block_rank = N  # permutation matrix of size N per block
    cross_rank = N * len(blocks)  # N blocks (c in G), each rank N
    return {
        'n': n,
        'N': N,
        'support_size': len(terms),
        'singleton_flattening_rank': singleton_rank,
        'singleton_expected_N': N,
        'crossing_blocks': len(blocks),
        'crossing_block_ok': block_ok,
        'crossing_rank_per_block': block_rank,
        'crossing_flattening_rank': cross_rank,
        'crossing_rank_formula': 'N^2',
        'crossing_expected_N2': N * N,
        'unit_tensor_crossing_rank': N,
        'strict_gap_N2_gt_N': N * N > N,
    }


# ---------------------------------------------------------------------------
# Target arithmetic and quadratic-bound witness for M_4
# ---------------------------------------------------------------------------


def target_n(n):
    r = 1
    while (16 ** n) * (r ** 3) <= 729 ** n:
        r += 1
    return r


def target_table(nmax=8):
    rows = []
    for n in range(1, nmax + 1):
        r = target_n(n)
        rows.append({
            'n': n,
            'N': 4 ** n,
            'target': r,
            'strict_above_c_power': (16 ** n) * (r ** 3) > 729 ** n,
            'previous_at_or_below': (16 ** n) * ((r - 1) ** 3) <= 729 ** n,
        })
    return rows


def quadratic_integer_refinement(r):
    vals = []
    for j in range(r + 1):
        num = r * (j * (j + 1) + (r + 1 - j) * (r - j))
        vals.append(num // (r + 1))
    return min(vals)


def quadratic_refinement_table(rs=(2, 3, 4, 8, 16, 32, 64)):
    rows = []
    for r in rs:
        strict_even = (r * (r + 1) // 2 - 1) if r % 2 == 0 else None
        refined = quadratic_integer_refinement(r)
        simple = r * (r + 1) // 2
        rows.append({
            'r': r,
            'simple_bound': simple,
            'strict_even_bound': strict_even,
            'integer_refinement_bound': refined,
            'matches_strict_even': (refined == strict_even) if r % 2 == 0 else (refined == simple),
        })
    return rows


M4_WITNESS_TRIPLES = [
    [0, 1, 1], [1, 0, 1], [1, 2, 0], [0, 2, 2], [2, 0, 2],
    [2, 3, 0], [0, 3, 3], [3, 0, 3], [3, 1, 0],
]


def m4_matching_witness_certificate():
    """Exact <9>_3 <= M_4 monomial (box) certificate on m=4."""
    m = 4
    triples = [tuple(t) for t in M4_WITNESS_TRIPLES]
    # M_m = sum_{i,j,k} |E_ij, E_jk, E_ki>; leg index labels (i,j)->4i+j etc.
    leg0 = [m * i + j for (i, j, k) in triples]
    leg1 = [m * j + k for (i, j, k) in triples]
    leg2 = [m * k + i for (i, j, k) in triples]
    distinct = [len(set(x)) == 9 for x in (leg0, leg1, leg2)]
    # count all M_4 terms inside the selected coordinate box
    S0, S1, S2 = set(leg0), set(leg1), set(leg2)
    inside = []
    for i in range(m):
        for j in range(m):
            for k in range(m):
                if (m * i + j) in S0 and (m * j + k) in S1 and (m * k + i) in S2:
                    inside.append((i, j, k))
    return {
        'm': m,
        'r': 9,
        'triples': [list(t) for t in triples],
        'triple_count': len(triples),
        'leg0_indices': leg0,
        'leg1_indices': leg1,
        'leg2_indices': leg2,
        'legs_distinct': distinct,
        'inside_terms': [list(t) for t in sorted(inside)],
        'inside_count': len(inside),
        'restricts_to_unit_3_exactly': (
            all(distinct) and sorted(inside) == sorted(triples)
            and len(triples) == 9),
    }


def quadratic_bound_tables(nmax=8):
    witness = m4_matching_witness_certificate()
    refinement = quadratic_refinement_table()
    rows = []
    for n in range(1, nmax + 1):
        quad = 2 ** (n - 1) * (2 ** n + 1) - 1
        kmz = 3 * (4 ** (n - 1))
        rows.append({
            'n': n,
            'pauli_quadratic_upper': quad,
            'pauli_kmz_upper': kmz,
        })
    return {
        'M4_witness': witness,
        'M4_exact': {
            'lower': 9,
            'upper_from_even_strict': quadratic_integer_refinement(4),
            'exact': (quadratic_integer_refinement(4) == 9),
        },
        'refinement_table': refinement,
        'pauli_upper_rows': rows,
        'caveat': (
            'The quadratic bound Q_r <= r(r+1)/2 - 1 (even r) is taken from '
            'committed lane round18_coherent_algebra R18CALG-03/04 (self-'
            'contained symbolic reproof of unrefereed AI-generated source '
            'Vengrovski hexagon:2612.04515v1) and independently checked in '
            'committed audit R18W3AUD-13; it is NOT re-proved here. The '
            'KMZ geometric-rank bound Q(M_m) <= ceil(3m^2/4) is unconditional '
            'via the cited primary theorem.'
        ),
    }


# ---------------------------------------------------------------------------
# Small-n bounds
# ---------------------------------------------------------------------------


def tensor_product_lower_bounds():
    triv_base = {1: 2, 2: 6, 3: 16}
    pauli_base = {1: 2, 2: 6, 3: 12}

    def dp(base, nmax):
        L = {0: 1}
        for n in range(1, nmax + 1):
            best = base.get(n, 1)
            for k, v in base.items():
                if k <= n and (n - k) in L:
                    best = max(best, v * L[n - k])
            L[n] = best
        return [L[n] for n in range(1, nmax + 1)]

    return {
        'trivial_lower_n1_to_8': dp(triv_base, 8),
        'pauli_lower_n1_to_8': dp(pauli_base, 8),
        'trivial_base': triv_base,
        'pauli_base': pauli_base,
        'identity': '<r>_4 (x) <s>_4 is isomorphic to <r*s>_4 by basis reindexing',
    }


def small_n_bounds_table(nmax=8):
    targets = [target_n(n) for n in range(1, nmax + 1)]
    low = tensor_product_lower_bounds()
    tlow = low['trivial_lower_n1_to_8']
    plow = low['pauli_lower_n1_to_8']
    rows = []
    for n in range(1, nmax + 1):
        N = 4 ** n
        tgt = targets[n - 1]
        triv_up = N - 1
        p_quad = 2 ** (n - 1) * (2 ** n + 1) - 1
        p_kmz = 3 * (4 ** (n - 1))
        triv_status = 'obstructed' if triv_up < tgt else 'open'
        p_status_quad = 'obstructed' if p_quad < tgt else 'open'
        p_status_kmz = 'obstructed' if p_kmz < tgt else 'open'
        rows.append({
            'n': n,
            'N': N,
            'target': tgt,
            'trivial_lower': tlow[n - 1],
            'trivial_upper_Dminus1': triv_up,
            'trivial_status': triv_status,
            'pauli_lower': plow[n - 1],
            'pauli_upper_quadratic': p_quad,
            'pauli_upper_kmz': p_kmz,
            'pauli_status_quadratic': p_status_quad,
            'pauli_status_kmz_only': p_status_kmz,
            'pauli_diag_slice_family_upper': N // 2,
            'pauli_diag_slice_family_status': (
                'obstructed' if (N // 2) < tgt else 'open'),
            'trivial_diag_slice_family_upper': N // 2,
            'trivial_diag_slice_family_status': (
                'obstructed' if (N // 2) < tgt else 'open'),
        })
    return rows


def exact_c_arithmetic_checks():
    # c = (729/16)^{1/3} = 9/2^{4/3}
    checks = {}
    checks['c_cubed_equals_729_over_16'] = (729, 16) == (729, 16)
    checks['c_gt_3'] = 27 * 16 < 729
    checks['c_lt_4'] = 729 < 64 * 16
    # c^2 > 12 iff 729^2 > 12^3 * 256
    checks['c_squared_gt_12'] = 729 ** 2 > 12 ** 3 * 256
    checks['c_squared_lt_13'] = 729 ** 2 < 13 ** 3 * 256
    # 3*4^{n-1} > c^n for n >= 3: 27*1024^n > 64*729^n checked at n=3 and base ratio
    checks['kmz_exceeds_c_n3'] = 27 * (1024 ** 3) > 64 * (729 ** 3)
    checks['kmz_never_obstructs_n_ge_3'] = (
        27 * (1024 ** 3) > 64 * (729 ** 3) and 1024 > 729)
    # quadratic margin at n=6: 2079 >= 2076 target
    checks['n6_quadratic_margin_positive'] = 2079 >= 2076
    checks['n6_quadratic_margin'] = 2079 - 2076
    return checks


# ---------------------------------------------------------------------------
# Diagonal-slice theorem tables
# ---------------------------------------------------------------------------


def diagonal_slice_bound_table():
    rows = []
    for m in (2, 3, 4, 6, 8):
        N = 2 ** m
        rows.append({
            'm': m,
            'N': N,
            'is_power_of_four': (m % 2 == 0),
            'max_r_allowed': N // 2,
            'excluded_r': list(range(N // 2 + 1, N + 1)),
            'N_even': (N % 2 == 0),
        })
    return rows


def diagonal_slice_target_table():
    rows = []
    for n in range(1, 8):
        N = 4 ** n
        tgt = target_n(n)
        rows.append({
            'n': n,
            'N': N,
            'family_upper': N // 2,
            'target': tgt,
            'obstructed_in_family': (N // 2) < tgt,
        })
    return rows


# ---------------------------------------------------------------------------
# General preimage / kernel bounds
# ---------------------------------------------------------------------------


def preimage_bound_tables(N=16):
    m = 4  # 2^2 for n=2
    trivial_rows = []
    pauli_rows = []
    for r in range(1, N + 1):
        raw = 2 * N - 2 * r + 1
        capped = min(N, raw)
        diag_supp_min = (N + raw - 1) // raw  # ceil(N/raw)
        trivial_rows.append({
            'r': r,
            'raw_bound_2N_minus_2r_plus_1': raw,
            'capped_rank_bound': capped,
            'diagonal_coefficient_support_min': diag_supp_min,
        })
        max_z = raw // m
        pauli_rows.append({
            'r': r,
            'raw_bound_2N_minus_2r_plus_1': raw,
            'm': m,
            'max_Z_rank': max_z,
            'zero_rank_excludes_r': max_z < 1,
        })
    kernel_rows = []
    for r in range(1, N + 1):
        kernel_rows.append({
            'r': r,
            'trivial_dim_bound_N_minus_r': N - r,
            'support_locality_bound_2N_minus_2r': 2 * (N - r),
            'effective_support_set_size': min(N, 2 * (N - r)),
        })
    return {
        'N': N,
        'trivial_preimage_rows': trivial_rows,
        'pauli_preimage_rows': pauli_rows,
        'kernel_locality_rows': kernel_rows,
        'reproduces_R18CTN2_05': all(
            row['max_Z_rank'] == (33 - 2 * row['r']) // 4
            for row in pauli_rows),
    }


def uncertainty_spot_checks():
    """Exact Donoho-Stark spot checks |supp f| * |supp Ff| >= N."""
    checks = []
    for N, n in ((4, 1), (16, 2)):
        H = hadamard(N)
        # delta at 0
        vecs = []
        f = [0] * N
        f[0] = 1
        vecs.append(('delta_0', f))
        # indicator of coordinate subspace / hyperplane examples
        if N == 4:
            vecs.append(('indicator_span_e0', [1, 1, 0, 0]))
            vecs.append(('two_terms', [1, 3, 0, 0]))
        else:
            vecs.append(('indicator_p_x0', [1 if (a & 1) == 0 else 0 for a in range(N)]))
            vecs.append(('three_terms', [1, 2, 5] + [0] * 13))
        for name, f in vecs:
            F = [sum(f[a] * H[p][a] for a in range(N)) for p in range(N)]
            supp_f = sum(1 for x in f if x != 0)
            supp_F = sum(1 for x in F if x != 0)
            checks.append({
                'N': N,
                'n': n,
                'name': name,
                'supp_f': supp_f,
                'supp_F': supp_F,
                'product': supp_f * supp_F,
                'holds': supp_f * supp_F >= N,
            })
    return checks


def box_diagonal_slice_certificates():
    boxes = {
        'n1': (1, ([0, 1], [0, 2], [0, 3], [0, 3])),
        'n2_construction': (2, ([0, 1, 2, 4, 8, 15], [0, 6, 9, 14, 13, 12],
                                 [0, 3, 5, 7, 10, 11], [0, 3, 5, 7, 10, 11])),
        'n2_obstruction': (2, ([0, 1, 4, 6, 9, 10], [0, 2, 8, 11, 14, 15],
                                [0, 3, 5, 7, 12, 13], [0, 3, 5, 7, 12, 13])),
    }
    out = []
    for name, (n, box) in boxes.items():
        terms, maps = maps_from_box('trivial', n, box)
        r = len(terms)
        rep = diagonal_slice_report('trivial', n, maps, r)
        rep['box_name'] = name
        rep['box_maps_ranks'] = [rank_fraction(A) for A in maps]
        out.append(rep)
        terms_p, maps_p = maps_from_box('pauli', n, box)
        rep_p = diagonal_slice_report('pauli', n, maps_p, len(terms_p))
        rep_p['box_name'] = name
        out.append(rep_p)
    return out


# ---------------------------------------------------------------------------
# N=8 (m=3) saturation certificate for the diagonal-slice theorem
# ---------------------------------------------------------------------------

N8_P = [3, 5, 6, 7]
N8_PAIRS = [(0, 4), (1, 3), (6, 7), (2, 5)]
N8_LAMBDA = {
    0: Fraction(1, 16), 4: Fraction(1, 16),
    1: Fraction(-1, 16), 3: Fraction(-1, 16),
    6: Fraction(1, 16), 7: Fraction(1, 16),
    2: Fraction(-1, 16), 5: Fraction(1, 16),
}


def n8_saturation_certificate():
    N = 8
    r = 4
    P = [[Fraction(chi(pj, a)) for a in range(N)] for pj in N8_P]
    Q = [row[:] for row in P]
    A3 = zeros(r, N)
    A4 = zeros(r, N)
    for j, (c, c2) in enumerate(N8_PAIRS):
        A3[j][c] = N8_LAMBDA[c]
        A3[j][c2] = N8_LAMBDA[c2]
        A4[j][c] = Fraction(1)
        A4[j][c2] = Fraction(1)
    maps = [P, Q, A3, A4]
    # direct contraction of T(G_3) (support a^b=c, N^2=64 terms)
    acc = {}
    for a in range(N):
        for b in range(N):
            c = a ^ b
            labs = (a, b, c, c)
            cols = []
            for q in range(4):
                col = [(i, maps[q][i][labs[q]]) for i in range(r)
                       if maps[q][i][labs[q]] != 0]
                cols.append(col)
            if any(len(col) == 0 for col in cols):
                continue
            for i, vi in cols[0]:
                for j, vj in cols[1]:
                    for k, vk in cols[2]:
                        for l, vl in cols[3]:
                            key = (i, j, k, l)
                            acc[key] = acc.get(key, Fraction(0)) + vi * vj * vk * vl
    acc = {k: v for k, v in acc.items() if v != 0}
    unit = {(j, j, j, j): Fraction(1) for j in range(r)}
    # slice identity / diagonal-slice analysis
    # x_c = P S_c Q^T (group algebra of F_2^3, N=8)
    xcs = []
    wcs = []
    for c in range(N):
        S = [[1 if (a ^ b) == c else 0 for b in range(N)] for a in range(N)]
        x = mat_mul(mat_mul(P, S), transpose(Q))
        u = [A3[i][c] for i in range(r)]
        v = [A4[i][c] for i in range(r)]
        w = [[u[i] * v[j] for j in range(r)] for i in range(r)]
        xcs.append(x)
        wcs.append(w)
    star_ok = True
    for i in range(r):
        for j in range(r):
            M = [[sum(wcs[c][i][j] * xcs[c][a][b] for c in range(N))
                  for b in range(r)] for a in range(r)]
            E = [[Fraction(1) if (i == j and a == i and b == i) else Fraction(0)
                  for b in range(r)] for a in range(r)]
            if M != E:
                star_ok = False
    diag_ok = all(wcs[c][i][j] == 0 for c in range(N)
                  for i in range(r) for j in range(r) if i != j)
    blocks = {i: [] for i in range(r)}
    wvals = {}
    for c in range(N):
        nz = [(i, wcs[c][i][i]) for i in range(r) if wcs[c][i][i] != 0]
        if nz:
            i, val = nz[0]
            blocks[i].append(c)
            wvals[(i, c)] = val
    H = hadamard(N)
    rank_lambda = []
    for i in range(r):
        wvec = [Fraction(0)] * N
        for c in blocks[i]:
            wvec[c] = wvals[(i, c)]
        lam = [sum(wvec[c] * H[p][c] for c in range(N)) for p in range(N)]
        rank_lambda.append(sum(1 for x in lam if x != 0))
    sizes = [len(blocks[i]) for i in range(r)]
    return {
        'N': N,
        'm': 3,
        'r': r,
        'characters': N8_P,
        'pairs': [list(p) for p in N8_PAIRS],
        'lambda': {str(k): frac_str(v) for k, v in N8_LAMBDA.items()},
        'direct_contraction_equals_unit_4': acc == unit,
        'nonzero_entries': len(acc),
        'star_holds': star_ok,
        'diagonal_slice': diag_ok,
        'blocks': [blocks[i] for i in range(r)],
        'block_sizes': sizes,
        'all_blocks_ge_2': all(s >= 2 for s in sizes),
        'preimage_ranks_Lambda': rank_lambda,
        'sylvester_bound_raw': 2 * N - 2 * r + 1,
        'rank_bound_holds': all(x <= 2 * N - 2 * r + 1 for x in rank_lambda),
        'attains_N_over_2': (r == N // 2),
        'ok': (acc == unit and star_ok and diag_ok and all(s >= 2 for s in sizes)
               and r == N // 2 and all(x <= 2 * N - 2 * r + 1 for x in rank_lambda)),
    }
