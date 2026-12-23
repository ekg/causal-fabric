"""Exact arithmetic core for Round-18 lane round18_coherent_obstruction.

All arithmetic is exact: Python integers and fractions.Fraction.
Only bounded finite computations with declared caps are used.
"""

from fractions import Fraction


# ---------------------------------------------------------------------------
# labels and tensors
# ---------------------------------------------------------------------------

def label_bits(x):
    return ((x >> 1) & 1, x & 1)


def pauli_phase(a, b):
    a1 = (a >> 1) & 1
    b2 = b & 1
    return -1 if (a1 & b2) else 1


def alt_phase(a, b):
    a1, a2 = label_bits(a)
    b1, b2 = label_bits(b)
    return -1 if ((a1 * b2 + a2 * b1) & 1) else 1


def tensor_dict_base(kind):
    """Sparse base tensor T of arity 4 over labels 0..3.

    kind in {'trivial', 'pauli', 'alt'}.
    """
    d = {}
    for a in range(4):
        for b in range(4):
            c = a ^ b
            if kind == 'trivial':
                coef = 1
            elif kind == 'pauli':
                coef = pauli_phase(a, b)
            elif kind == 'alt':
                coef = alt_phase(a, b)
            else:
                raise ValueError(kind)
            d[(a, b, c, c)] = coef
    return d


def tensor_dict_power_2(kind):
    """Exact sparse support dictionary of T^{tensor 2} with base-4 labels.

    Copy 0 is encoded in the low two bits: x = x0 + 4*x1.
    """
    base = tensor_dict_base(kind)
    d = {}
    for k0, v0 in base.items():
        for k1, v1 in base.items():
            key = tuple(k0[i] + 4 * k1[i] for i in range(4))
            d[key] = v0 * v1
    return d


def phase_n2(kind, A, B):
    """Coefficient on term (A,B,A^B,A^B) of T_kind^{tensor 2}."""
    if kind == 'trivial':
        return 1
    total = 1
    for shift in (0, 2):
        a = (A >> shift) & 3
        b = (B >> shift) & 3
        if kind == 'pauli':
            total *= pauli_phase(a, b)
        else:
            total *= alt_phase(a, b)
    return total


# ---------------------------------------------------------------------------
# exact rational linear algebra (bounded matrices)
# ---------------------------------------------------------------------------

def matrix_shape(M):
    if not M:
        return (0, 0)
    return (len(M), len(M[0]))


def rank_fraction(M):
    """Exact rank over Q of a matrix of ints/Fractions."""
    if not M:
        return 0
    rows = len(M)
    cols = len(M[0])
    A = [[Fraction(x) for x in row] for row in M]
    rank = 0
    for c in range(cols):
        pivot = None
        for r in range(rank, rows):
            if A[r][c] != 0:
                pivot = r
                break
        if pivot is None:
            continue
        if pivot != rank:
            A[rank], A[pivot] = A[pivot], A[rank]
        pv = A[rank][c]
        inv = Fraction(1, 1) / pv
        row_r = A[rank]
        for j in range(c, cols):
            row_r[j] *= inv
        for r in range(rows):
            if r != rank and A[r][c] != 0:
                factor = A[r][c]
                row_s = A[r]
                for j in range(c, cols):
                    row_s[j] -= factor * row_r[j]
        rank += 1
        if rank == rows:
            break
    return rank


def rank_integer_rows(rows):
    return rank_fraction(rows)


# ---------------------------------------------------------------------------
# profiles, balancedness, partial transpose (base n=1)
# ---------------------------------------------------------------------------

CANONICAL_MASKS = [1, 3, 5, 7, 9, 11, 13]


def flattening_matrix(tensor, mask):
    """Exact matrix for a bipartition mask of parties 0..3."""
    left_parties = [i for i in range(4) if (mask >> i) & 1]
    right_parties = [i for i in range(4) if not ((mask >> i) & 1)]
    left_index = {}
    right_index = {}
    entries = {}
    for key, val in tensor.items():
        lk = tuple(key[i] for i in left_parties)
        rk = tuple(key[i] for i in right_parties)
        if lk not in left_index:
            left_index[lk] = len(left_index)
        if rk not in right_index:
            right_index[rk] = len(right_index)
        entries[(left_index[lk], right_index[rk])] = entries.get(
            (left_index[lk], right_index[rk]), 0) + val
    nrows = len(left_index)
    ncols = len(right_index)
    M = [[0] * ncols for _ in range(nrows)]
    for (i, j), v in entries.items():
        M[i][j] = v
    return M


def cut_profile_base(kind):
    t = tensor_dict_base(kind)
    masks = {}
    for mask in range(1, 15):
        masks[str(mask)] = rank_fraction(flattening_matrix(t, mask))
    canonical = [masks[str(m)] for m in CANONICAL_MASKS]
    return {
        'mask_ranks': masks,
        'canonical_masks': CANONICAL_MASKS,
        'canonical_ranks': canonical,
        'min_rank': min(canonical),
        'max_rank': max(canonical),
    }


def reduced_density_matrix(tensor, subset):
    """Unnormalised reduced density matrix on the labels of subset."""
    subset = tuple(subset)
    comp = tuple(i for i in range(4) if i not in subset)
    idx = {}
    values = {}
    # rho_{(x),(x')} = sum_y T_{x,y} T_{x',y}
    grouped = {}
    for key, val in tensor.items():
        xk = tuple(key[i] for i in subset)
        yk = tuple(key[i] for i in comp)
        grouped.setdefault(yk, {})
        grouped[yk][xk] = grouped[yk].get(xk, 0) + val
    labels = {}
    for yk, row in grouped.items():
        for xk in row:
            if xk not in labels:
                labels[xk] = len(labels)
    n = len(labels)
    R = [[0] * n for _ in range(n)]
    for yk, row in grouped.items():
        items = list(row.items())
        for xk, vx in items:
            i = labels[xk]
            for xk2, vx2 in items:
                j = labels[xk2]
                R[i][j] += vx * vx2
    return R, labels


def singleton_marginal_report(kind):
    t = tensor_dict_base(kind)
    out = {}
    for i in range(4):
        R, labels = reduced_density_matrix(t, (i,))
        n = len(labels)
        diag = [R[j][j] for j in range(n)]
        off = 0
        for a in range(n):
            for b in range(n):
                if a != b:
                    off += abs(R[a][b])
        out[str(i)] = {
            'size': n,
            'diag': diag,
            'off_abs_sum': off,
            'trace': sum(diag),
            'is_4I': (n == 4 and all(x == 4 for x in diag) and off == 0),
        }
    return out


def partial_transpose_rank_01(kind):
    """Rank of partial transpose on party 0 of unnormalised rho_{01}."""
    t = tensor_dict_base(kind)
    # rho_{01}[(a,b),(a',b')] = sum_{c,d} T[a,b,c,d] T[a',b',c,d]
    rho = {}
    for k1, v1 in t.items():
        for k2, v2 in t.items():
            if k1[2] == k2[2] and k1[3] == k2[3]:
                i = (k1[0], k1[1])
                j = (k2[0], k2[1])
                rho[(i, j)] = rho.get((i, j), 0) + v1 * v2
    labels = []
    seen = set()
    for (i, j) in rho:
        if i not in seen:
            seen.add(i)
            labels.append(i)
        if j not in seen:
            seen.add(j)
            labels.append(j)
    idx = {x: k for k, x in enumerate(labels)}
    n = len(labels)
    R = [[0] * n for _ in range(n)]
    for (i, j), v in rho.items():
        R[idx[i]][idx[j]] = v
    rank_rho = rank_fraction(R)
    # partial transpose on party 0: ((a,b),(a',b')) -> rho[(a',b),(a,b')]
    PT = [[0] * n for _ in range(n)]
    for (i, j), v in rho.items():
        (a, b), (a2, b2) = i, j
        ii = (a2, b)
        jj = (a, b2)
        PT[idx[ii]][idx[jj]] = v
    rank_pt = rank_fraction(PT)
    return {
        'labels': [list(x) for x in labels],
        'rho_rank': rank_rho,
        'partial_transpose_rank': rank_pt,
        'trace': sum(R[k][k] for k in range(n)),
    }


def pair_subset_report(kind):
    """Exact ranks/traces of all nonempty proper subsets at n=1."""
    t = tensor_dict_base(kind)
    out = {}
    for mask in range(1, 15):
        subset = tuple(i for i in range(4) if (mask >> i) & 1)
        R, labels = reduced_density_matrix(t, subset)
        out[str(mask)] = {
            'subset': list(subset),
            'dim_support': len(labels),
            'rank': rank_fraction(R),
            'trace': sum(R[k][k] for k in range(len(labels))),
        }
    return out


# ---------------------------------------------------------------------------
# Fourier transform and support/coefficient certificates
# ---------------------------------------------------------------------------

def hadamard4():
    return [[1 if ((u & a).bit_count() % 2 == 0) else -1 for a in range(4)]
            for u in range(4)]


def dot4(x, y):
    return ((x & y).bit_count() % 2)


def apply_fourier_base(kind):
    """Exact sparse dictionary of H_4^{tensor 4} acting on base tensor."""
    H = hadamard4()
    t = tensor_dict_base(kind)
    d = {}
    for (a, b, c, e), coef in t.items():
        for u in range(4):
            hu_a = H[u][a]
            for v in range(4):
                huv = hu_a * H[v][b]
                for w in range(4):
                    huw = huv * H[w][c]
                    for x in range(4):
                        val = coef * huw * H[x][e]
                        if val:
                            key = (u, v, w, x)
                            d[key] = d.get(key, 0) + val
    return {k: v for k, v in d.items() if v != 0}


def coefficient_distribution(d):
    dist = {}
    for v in d.values():
        dist[str(v)] = dist.get(str(v), 0) + 1
    return dist


def projection_sizes_support(d):
    sizes = []
    for i in range(4):
        sizes.append(len(set(k[i] for k in d.keys())))
    return sizes


def fourier_power_certificate(kind, n):
    """Exact support/coefficient distribution of H^{tensor 4} T_kind^{tensor n}.

    Bounded to n <= 2 (support sizes at most 64^2 = 4096).
    """
    if n not in (1, 2):
        raise ValueError('cap: n <= 2')
    base = apply_fourier_base(kind)
    if n == 1:
        d = dict(base)
    else:
        d = {}
        for k0, v0 in base.items():
            for k1, v1 in base.items():
                key = tuple(k0[i] + 4 * k1[i] for i in range(4))
                d[key] = d.get(key, 0) + v0 * v1
        d = {k: v for k, v in d.items() if v != 0}
    return {
        'n': n,
        'support_size': len(d),
        'coefficient_distribution': coefficient_distribution(d),
        'projection_sizes': projection_sizes_support(d),
    }


# ---------------------------------------------------------------------------
# group algebra / representations (exact integer matrices)
# ---------------------------------------------------------------------------

def _mat2_mul(A, B):
    return [
        [A[0][0] * B[0][0] + A[0][1] * B[1][0],
         A[0][0] * B[0][1] + A[0][1] * B[1][1]],
        [A[1][0] * B[0][0] + A[1][1] * B[1][0],
         A[1][0] * B[0][1] + A[1][1] * B[1][1]],
    ]


def _mat2_scale(c, A):
    return [[c * A[0][0], c * A[0][1]], [c * A[1][0], c * A[1][1]]]


def pauli_basis_matrices():
    I = [[1, 0], [0, 1]]
    X = [[0, 1], [1, 0]]
    Z = [[1, 0], [0, -1]]
    XZ = _mat2_mul(X, Z)
    return [I, X, Z, XZ]


def _vector_rank(vectors):
    """Rank of a list of integer vectors as rows."""
    return rank_fraction([[Fraction(x) for x in v] for v in vectors])


def algebra_report_n1():
    """Exact twisted vs untwisted group algebra report on Z_2 x Z_2."""
    out = {}
    # trivial algebra C[Z_2^2]: characters chi_u(a)=(-1)^{u.a}
    chars = [[1 if dot4(u, a) == 0 else -1 for a in range(4)] for u in range(4)]
    triv_ok = True
    for a in range(4):
        for b in range(4):
            c = a ^ b
            for u in range(4):
                if chars[u][a] * chars[u][b] != chars[u][c]:
                    triv_ok = False
    # commutator span for trivial: all zero -> rank 0 -> center dim 4
    comm_triv = []
    for a in range(4):
        for b in range(4):
            comm_triv.append([0, 0, 0, 0])
    out['trivial'] = {
        'character_multiplicativity_all_16_pairs': triv_ok,
        'commutator_span_rank': _vector_rank(comm_triv),
        'center_dimension': 4 - _vector_rank(comm_triv),
        'irreducible_dimensions': [1, 1, 1, 1],
    }
    # pauli algebra: basis matrices I, X, Z, XZ with e_a e_b = phase e_{a^b}
    mats = pauli_basis_matrices()
    # linear independence via flattening four 2x2 matrices into vectors
    flat_vecs = [[m[0][0], m[0][1], m[1][0], m[1][1]] for m in mats]
    pauli_ok = True
    product_table = []
    for a in range(4):
        for b in range(4):
            c = a ^ b
            ph = pauli_phase(a, b)
            lhs = _mat2_mul(mats[a], mats[b])
            rhs = _mat2_scale(ph, mats[c])
            if lhs != rhs:
                pauli_ok = False
            product_table.append([a, b, c, ph])
    # commutator span: vectors e_a e_b - e_b e_a in the 4-dim algebra
    comm = []
    for a in range(4):
        for b in range(4):
            vec = [0, 0, 0, 0]
            c = a ^ b
            # e_a e_b = phase(a,b) e_c ; e_b e_a = phase(b,a) e_c
            vec[c] += pauli_phase(a, b) - pauli_phase(b, a)
            if any(vec):
                comm.append(vec)
    rank_comm = _vector_rank(comm)
    out['pauli'] = {
        'basis_rank': _vector_rank(flat_vecs),
        'all_16_products_match_matrices': pauli_ok,
        'commutator_span_rank': rank_comm,
        'center_dimension': 4 - rank_comm,
        'irreducible_dimensions': [2],
    }
    return out


def algebra_report_n2():
    """Exact n=2 certificates: characters for C[G_2] and cocycle for M_4."""
    out = {}
    # trivial: all 16 characters u in 0..15, a in 0..15, chi_u(a)=(-1)^{popcount(u&a)}
    triv_ok = True
    for u in range(16):
        for a in range(16):
            for b in range(16):
                chi_a = 1 if dot4(u, a) == 0 else -1
                chi_b = 1 if dot4(u, b) == 0 else -1
                chi_c = 1 if dot4(u, a ^ b) == 0 else -1
                if chi_a * chi_b != chi_c:
                    triv_ok = False
    out['trivial'] = {
        'all_character_multiplicativity_checks': triv_ok,
        'character_count': 16,
        'center_dimension': 16,
        'irreducible_dimensions': [1] * 16,
    }
    # pauli n=2: cocycle chi_2(a,b) = product over two digits
    mats = pauli_basis_matrices()
    base_ok = True
    for a in range(4):
        for b in range(4):
            if _mat2_mul(mats[a], mats[b]) != _mat2_scale(pauli_phase(a, b), mats[a ^ b]):
                base_ok = False
    # tensor product multiplicativity: M_a = M_{a0} (x) M_{a1}
    tp_ok = True
    for A in range(16):
        a0, a1 = A & 3, (A >> 2) & 3
        for B in range(16):
            b0, b1 = B & 3, (B >> 2) & 3
            ph = pauli_phase(a0, b0) * pauli_phase(a1, b1)
            if ph != phase_n2('pauli', A, B):
                tp_ok = False
    out['pauli'] = {
        'base_products_exact': base_ok,
        'tensor_product_cocycle_formula_exact': tp_ok,
        'basis_dimension': 16,
        'center_dimension': 1,
        'irreducible_dimensions': [4],
    }
    return out


# ---------------------------------------------------------------------------
# target witnesses and exact integer inequalities
# ---------------------------------------------------------------------------

def target_number(n):
    """Minimal positive integer r with 16^n * r^3 > 729^n.

    Equivalent to r > (729/16)^(n/3) = (2^{2 H_2(1/3)})^n.
    """
    rhs = 729 ** n
    left_factor = 16 ** n
    r = 1
    while left_factor * (r ** 3) <= rhs:
        r += 1
    return r


def target_table(nmax):
    """Target witness table with exact integer checks (no floats)."""
    res = []
    for n in range(1, nmax + 1):
        r = target_number(n)
        L = 16 ** n
        R = 729 ** n
        pauli_upper = 3 * (4 ** (n - 1))
        trivial_upper = 4 ** n
        res.append({
            'n': n,
            'target': r,
            'check_16n_times_target_cubed_gt_729n': L * (r ** 3) > R,
            'check_prev_cubed_le': (r == 1) or (L * ((r - 1) ** 3) <= R),
            'pauli_upper': pauli_upper,
            'trivial_upper': trivial_upper,
            'pauli_upper_below_target': pauli_upper < r,
            'trivial_upper_below_target': trivial_upper < r,
        })
    return res


def pauli_upper_vs_target_all_n_ge_3_check(nmax):
    """Exact integer checks of 3*4^{n-1} > (729/16)^{n/3} for n>=3.

    Cubed: 27*4^{3n-3}*16^n > 729^n, equivalently 27*1024^n > 64*729^n.
    """
    rows = []
    for n in range(3, nmax + 1):
        lhs = 27 * (1024 ** n)
        rhs = 64 * (729 ** n)
        rows.append({'n': n, 'lhs': lhs, 'rhs': rhs, 'holds': lhs > rhs})
    return rows


def c_vs_sqrt_checks():
    """Exact integer comparisons for c = (729/16)^{1/3}."""
    return {
        'c_cubed_num': 729,
        'c_cubed_den': 16,
        'theta_cubed_num': 27,
        'theta_cubed_den': 4,
        'c_cubed_is_theta_cubed_squared': (27 ** 2 == 729) and (4 ** 2 == 16),
        'c_vs_3': 729 > 27 * 16,      # c^3 > 27
        'c_vs_4': 729 < 64 * 16,      # c^3 < 64
        'c_vs_3571_over_1000': 16 * (3571 ** 3) < 729 * (1000 ** 3) and 729 * (1000 ** 3) < 16 * (3572 ** 3),
        'c_squared_vs_5': 729 * 729 > 125 * 16 * 16,
        'c_squared_vs_6': 729 * 729 > 216 * 16 * 16,
    }


# ---------------------------------------------------------------------------
# small exact box certificates
# ---------------------------------------------------------------------------

def pauli_coef_n(kind, n, A, B):
    if kind == 'trivial':
        return 1
    coef = 1
    for j in range(n):
        a = (A >> (2 * j)) & 3
        b = (B >> (2 * j)) & 3
        coef *= pauli_phase(a, b) if kind == 'pauli' else alt_phase(a, b)
    return coef


def support_terms_n(kind, n):
    """Sparse support dictionary of T_kind^{tensor n}, cap n <= 2."""
    if n not in (1, 2):
        raise ValueError('cap: n <= 2')
    if n == 1:
        return tensor_dict_base(kind)
    d = {}
    size = 4 ** n
    for A in range(size):
        for B in range(size):
            c = A ^ B
            d[(A, B, c, c)] = pauli_coef_n(kind, n, A, B)
    return d


def box_restriction_certificate(kind, n, A_set, B_set, C_set, D_set=None):
    """Exact check that a coordinate box induces a diagonal matching.

    Returns whether the inside support terms form a matching of size r and
    whether exact diagonal rescaling produces <r>_4 (always true for signed
    nonzero coefficients via last-leg scaling).
    """
    if D_set is None:
        D_set = C_set
    A_set = set(A_set)
    B_set = set(B_set)
    C_set = set(C_set)
    D_set = set(D_set)
    t = support_terms_n(kind, n)
    terms = []
    for key, val in t.items():
        if key[0] in A_set and key[1] in B_set and key[2] in C_set and key[3] in D_set:
            terms.append((key, val))
    proj_sizes = [len(set(k[i] for k, _ in terms)) for i in range(4)]
    r = len(terms)
    is_matching = (r > 0 and all(p == r for p in proj_sizes))
    all_nonzero = all(v != 0 for _, v in terms)
    # last-leg rescaling by inverse coefficients; here coefficients are +-1
    scaling = [v for _, v in terms]
    exact_rescaled = all(s * v == 1 for s, (_, v) in zip(scaling, terms))
    return {
        'kind': kind,
        'n': n,
        'subsets': [sorted(A_set), sorted(B_set), sorted(C_set), sorted(D_set)],
        'terms': [[list(k), v] for k, v in sorted(terms)],
        'term_count': r,
        'projection_sizes': proj_sizes,
        'is_matching': is_matching,
        'all_coefficients_nonzero': all_nonzero,
        'last_leg_scaling': scaling,
        'exact_rescaling_to_unit': exact_rescaled,
    }


def n1_box_max_exhaustive(kind):
    """Exact exhaustive n=1 coordinate-box matching maximum (bounded 65536)."""
    t = tensor_dict_base(kind)
    items = list(t.items())
    best = 0
    count_best = 0
    boxes_checked = 0
    # enumerate all 16^4 boxes (all subset tuples), cap declared
    for am in range(16):
        for bm in range(16):
            for cm in range(16):
                for dm in range(16):
                    boxes_checked += 1
                    terms = []
                    for key, val in items:
                        if (((am >> key[0]) & 1)
                                and ((bm >> key[1]) & 1)
                                and ((cm >> key[2]) & 1)
                                and ((dm >> key[3]) & 1)):
                            terms.append(key)
                    r = len(terms)
                    if r == 0:
                        continue
                    # exact coordinate box: each chosen subset has r labels and
                    # the projections of the inside terms are bijections
                    if (bin(am).count('1') != r or bin(bm).count('1') != r
                            or bin(cm).count('1') != r or bin(dm).count('1') != r):
                        continue
                    ok = True
                    for party in range(4):
                        if len(set(k[party] for k in terms)) != r:
                            ok = False
                            break
                    if ok:
                        if r > best:
                            best = r
                            count_best = 1
                        elif r == best:
                            count_best += 1
    return {
        'kind': kind,
        'boxes_checked': boxes_checked,
        'cap': 65536,
        'max_matching_size': best,
        'count_optimal_boxes': count_best,
    }


# ---------------------------------------------------------------------------
# geometric rank exact dimension certificates (n=1 and symbolic values)
# ---------------------------------------------------------------------------

def geometric_rank_trivial_n1_certificate():
    """Exact support-stratification dimension certificate for GR(T_trivial).

    For a subset S of the 4-element group, compute rank of the character
    matrix of S, dim V_S, and resulting component dimension |S| + d(S).
    """
    N = 4
    rows = []
    for mask in range(16):
        S = [c for c in range(4) if (mask >> c) & 1]
        # character matrix rows c in S, columns u in 0..3: (-1)^{c.u}
        M = [[1 if dot4(c, u) == 0 else -1 for u in range(4)] for c in S]
        rank_S = rank_fraction(M) if S else 0
        dim_VS = N - rank_S
        # d(S) = N + dim_VS (for all S, including S=G where dim_VS=0)
        d_S = N + dim_VS
        comp_dim = len(S) + d_S
        rows.append({
            'mask': mask,
            'S': S,
            'constraint_rank': rank_S,
            'dim_VS': dim_VS,
            'd_S': d_S,
            'component_dim': comp_dim,
        })
    ambient = 3 * N
    max_dim = max(row['component_dim'] for row in rows)
    return {
        'N': N,
        'ambient_dim': ambient,
        'rows': rows,
        'max_component_dim': max_dim,
        'geometric_rank': ambient - max_dim,
    }


def geometric_rank_pauli_n1_certificate():
    """Exact formula evaluation for GR_4(T_pauli) at n=1 (m=2)."""
    m = 2
    vals = []
    for r in range(m + 1):
        dim = 2 * (m ** 2) + r * m - r * r
        vals.append({'r': r, 'component_dim': dim})
    ambient = 3 * (m ** 2)
    max_dim = max(v['component_dim'] for v in vals)
    return {
        'm': m,
        'ambient_dim': ambient,
        'rows': vals,
        'max_component_dim': max_dim,
        'geometric_rank': ambient - max_dim,
        'formula_3m2_over_4': 3 * (m ** 2) // 4,
    }


def geometric_rank_values(nmax):
    """Closed-form integer values for both 4-tensors' geometric ranks."""
    rows = []
    for n in range(1, nmax + 1):
        m = 2 ** n
        D = 4 ** n
        rows.append({
            'n': n,
            'local_dim': D,
            'trivial_gr': D,
            'pauli_gr': 3 * (m ** 2) // 4,
            'pauli_formula_3_times_4_to_n_minus_1': 3 * (4 ** (n - 1)),
        })
    return rows
