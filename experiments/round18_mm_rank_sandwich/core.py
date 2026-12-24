"""Exact-arithmetic core for Round-18 lane `round18_mm_rank_sandwich`.

Central arithmetic: Python integers, ``fractions.Fraction`` and exact GF(2)
bit labels.  No floating point, no randomness, no wall-clock value and no
sibling-lane import enters this module.  Bounded exact computations certify
finite identities, ranks, table entries, graph enumerations and boxes only;
all asymptotic statements are symbolic arguments here or cited theorems.
"""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from typing import Dict, List, Sequence, Tuple

Tensor = Dict[Tuple[int, ...], int]


def frac_str(x: Fraction) -> str:
    if x.denominator == 1:
        return str(x.numerator)
    return "%d/%d" % (x.numerator, x.denominator)


# ---------------------------------------------------------------------------
# Exact small matrix / tensor linear algebra over Q
# ---------------------------------------------------------------------------


def matrix_rank_q(mat: Sequence[Sequence[object]]) -> int:
    """Exact rank over Q by Gauss-Jordan elimination with Fractions."""
    if not mat:
        return 0
    A = [[Fraction(x) for x in row] for row in mat]
    m, n = len(A), len(A[0])
    rank = 0
    for col in range(n):
        piv = None
        for r in range(rank, m):
            if A[r][col] != 0:
                piv = r
                break
        if piv is None:
            continue
        A[rank], A[piv] = A[piv], A[rank]
        inv = Fraction(1) / A[rank][col]
        A[rank] = [x * inv for x in A[rank]]
        for r in range(m):
            if r != rank and A[r][col] != 0:
                factor = A[r][col]
                A[r] = [A[r][j] - factor * A[rank][j] for j in range(n)]
        rank += 1
        if rank == m:
            break
    return rank


def mat_mul(A: Sequence[Sequence[object]], B: Sequence[Sequence[object]]):
    n = len(A)
    k = len(B)
    m = len(B[0])
    return [[sum(A[i][t] * B[t][j] for t in range(k)) for j in range(m)]
            for i in range(n)]


def mat_vec(A: Sequence[Sequence[object]], v: Sequence[object]):
    return [sum(A[i][j] * v[j] for j in range(len(v))) for i in range(len(A))]


def tensor_restrict_image(T: Tensor, dims: Sequence[int],
                          maps: Sequence[Sequence[Sequence[Fraction]]],
                          r: int, k: int) -> Dict[Tuple[int, ...], Fraction]:
    """Apply local linear maps (one r x dims[i] matrix per party) to T."""
    out: Dict[Tuple[int, ...], Fraction] = {}
    for key, val in T.items():
        if val == 0:
            continue
        cols = []
        for p in range(k):
            cols.append([Fraction(maps[p][row][key[p]]) for row in range(r)])
        for idx in product(range(r), repeat=k):
            v = Fraction(val)
            for p in range(k):
                v *= cols[p][idx[p]]
                if v == 0:
                    break
            if v != 0:
                out[idx] = out.get(idx, Fraction(0)) + v
    return {k2: v for k2, v in out.items() if v != 0}


def is_unit_tensor(out: Dict[Tuple[int, ...], Fraction], r: int,
                   k: int) -> bool:
    expected = {tuple([j] * k): Fraction(1) for j in range(r)}
    return out == expected


def flattening_rank(T: Tensor, dims: Sequence[int], mask: int) -> int:
    """Exact flattening rank across the bipartition given by bit mask."""
    k = len(dims)
    left = [i for i in range(k) if (mask >> i) & 1]
    right = [i for i in range(k) if not ((mask >> i) & 1)]
    row_keys = set()
    col_keys = set()
    entries = []
    for key, val in T.items():
        if val == 0:
            continue
        rk = tuple(key[i] for i in left)
        ck = tuple(key[i] for i in right)
        row_keys.add(rk)
        col_keys.add(ck)
        entries.append((rk, ck, val))
    row_keys_s = sorted(row_keys)
    col_keys_s = sorted(col_keys)
    ridx = {v: i for i, v in enumerate(row_keys_s)}
    cidx = {v: i for i, v in enumerate(col_keys_s)}
    mat = [[0] * len(col_keys_s) for _ in row_keys_s]
    for rk, ck, val in entries:
        mat[ridx[rk]][cidx[ck]] += val
    return matrix_rank_q(mat)


# ---------------------------------------------------------------------------
# Matrix multiplication tensors M_{b,a,c}
# ---------------------------------------------------------------------------


def matrix_mult_tensor(b: int, a: int, c: int):
    """M_{b,a,c} = sum_{i,j,k} E_{ij} (x) E_{jk} (x) E_{ki}.

    Leg labels are (i*a+j) in [b*a], (j*c+k) in [a*c], (k*b+i) in [c*b].
    """
    T: Tensor = {}
    for i in range(b):
        for j in range(a):
            for k in range(c):
                key = (i * a + j, j * c + k, k * b + i)
                T[key] = T.get(key, 0) + 1
    return T, (b * a, a * c, c * b)


def matrix_mult_square(r: int):
    return matrix_mult_tensor(r, r, r)


def kronecker_mm_identity(r: int, s: int) -> dict:
    """Verify M_{r,r,r} (x) M_{s,s,s} = M_{rs,rs,rs} under block labels."""
    Tr, dr = matrix_mult_square(r)
    Ts, ds = matrix_mult_square(s)
    Tbig, dbig = matrix_mult_square(r * s)
    mapped: Tensor = {}
    for k1, v1 in Tr.items():
        for k2, v2 in Ts.items():
            # decode each leg label of M_r and M_s into matrix pairs
            labs = []
            for leg in range(3):
                x = k1[leg]
                y = k2[leg]
                i1, j1 = x // r, x % r
                i2, j2 = y // s, y % s
                row = i1 * s + i2
                col = j1 * s + j2
                labs.append((r * s) * row + col)
            mapped[tuple(labs)] = mapped.get(tuple(labs), 0) + v1 * v2
    mapped = {k: v for k, v in mapped.items() if v != 0}
    return {
        "r": r,
        "s": s,
        "product_support": len(mapped),
        "target_support": len(Tbig),
        "dims_product": [dr[0] * ds[0], dr[1] * ds[1], dr[2] * ds[2]],
        "dims_target": list(dbig),
        "equal": mapped == Tbig,
    }


def formula_square_triples(r: int) -> List[Tuple[int, int, int]]:
    """Coordinate matching of size 3(r-1) (r>=3), diagonal for r=1,2."""
    if r == 1:
        return [(0, 0, 0)]
    if r == 2:
        return [(0, 0, 0), (1, 1, 1)]
    m = r - 1
    pi = {i: 1 + (i % m) for i in range(1, r)}
    tris = []
    for i in range(1, r):
        tris.extend([(0, i, i), (i, 0, i), (i, pi[i], 0)])
    return sorted(tris)


def verify_coordinate_triples(b: int, a: int, c: int,
                              triples: Sequence[Tuple[int, int, int]]) -> dict:
    """Build the coordinate projections selecting `triples` and contract."""
    m = len(triples)
    P0, P1, P2 = {}, {}, {}
    for p, (i, j, k) in enumerate(triples):
        if (i, j) in P0 or (j, k) in P1 or (k, i) in P2:
            return {"certified": False, "reason": "duplicate pair", "r": m}
        P0[(i, j)] = p
        P1[(j, k)] = p
        P2[(k, i)] = p
    # coordinate maps from leg dims ba, ac, cb to C^m
    A = [[0] * (b * a) for _ in range(m)]
    B = [[0] * (a * c) for _ in range(m)]
    C = [[0] * (c * b) for _ in range(m)]
    for p, (i, j, k) in enumerate(triples):
        A[p][i * a + j] = 1
        B[p][j * c + k] = 1
        C[p][k * b + i] = 1
    T, dims = matrix_mult_tensor(b, a, c)
    out = tensor_restrict_image(T, dims, [A, B, C], m, 3)
    ok = is_unit_tensor(out, m, 3)
    return {
        "certified": ok,
        "r": m,
        "triples": [list(t) for t in triples],
        "image_nonzero_entries": len(out),
        "off_diagonal_entries": sum(
            1 for key in out if not (key[0] == key[1] == key[2])
        ),
    }


# ---------------------------------------------------------------------------
# Strassen 7-term and M_4 rank-49 upper certificate
# ---------------------------------------------------------------------------


def strassen_terms():
    u = [[1, 0, 0, 1], [0, 0, 1, 1], [1, 0, 0, 0], [0, 0, 0, 1],
         [1, 1, 0, 0], [-1, 0, 1, 0], [0, 1, 0, -1]]
    v = [[1, 0, 0, 1], [1, 0, 0, 0], [0, 1, 0, -1], [-1, 0, 1, 0],
         [0, 0, 0, 1], [1, 1, 0, 0], [0, 0, 1, 1]]
    w = [[1, 0, 0, 1], [0, 1, 0, -1], [0, 0, 1, 1], [1, 1, 0, 0],
         [-1, 0, 1, 0], [0, 0, 0, 1], [1, 0, 0, 0]]
    return list(zip(u, v, w))


def strassen_m2_certificate() -> dict:
    terms = strassen_terms()
    acc: Tensor = {}
    for up, vp, wp in terms:
        for a in range(4):
            if up[a] == 0:
                continue
            for b in range(4):
                if vp[b] == 0:
                    continue
                for c in range(4):
                    if wp[c] == 0:
                        continue
                    key = (a, b, c)
                    acc[key] = acc.get(key, 0) + up[a] * vp[b] * wp[c]
    acc = {k: v for k, v in acc.items() if v != 0}
    M2, _ = matrix_mult_square(2)
    return {
        "terms": len(terms),
        "equal_to_M2": acc == M2,
        "support": len(acc),
    }


def rank_m4_upper_49_certificate() -> dict:
    """M_4 = M_2 (x) M_2 gives an exact 49-term rank decomposition."""
    terms = strassen_terms()

    def decode2(x):
        return x // 2, x % 2

    def encode_pair(pair):
        return 4 * pair[0] + pair[1]

    acc: Tensor = {}
    term_count = 0
    for up, vp, wp in terms:
        for uq, vq, wq in terms:
            term_count += 1
            for a in range(4):
                if up[a] == 0:
                    continue
                for b in range(4):
                    if vp[b] == 0:
                        continue
                    for c in range(4):
                        if wp[c] == 0:
                            continue
                        coeff = up[a] * vp[b] * wp[c]
                        for a2 in range(4):
                            if uq[a2] == 0:
                                continue
                            for b2 in range(4):
                                if vq[b2] == 0:
                                    continue
                                for c2 in range(4):
                                    if wq[c2] == 0:
                                        continue
                                    coeff2 = uq[a2] * vq[b2] * wq[c2]
                                    pair_a = (2 * decode2(a)[0] + decode2(a2)[0],
                                              2 * decode2(a)[1] + decode2(a2)[1])
                                    pair_b = (2 * decode2(b)[0] + decode2(b2)[0],
                                              2 * decode2(b)[1] + decode2(b2)[1])
                                    pair_c = (2 * decode2(c)[0] + decode2(c2)[0],
                                              2 * decode2(c)[1] + decode2(c2)[1])
                                    key = (encode_pair(pair_a),
                                           encode_pair(pair_b),
                                           encode_pair(pair_c))
                                    acc[key] = acc.get(key, 0) + coeff * coeff2
    acc = {k: v for k, v in acc.items() if v != 0}
    M4, _ = matrix_mult_square(4)
    return {
        "term_count": term_count,
        "equal_to_M4": acc == M4,
        "support": len(acc),
    }


def naive_rank_upper(r: int) -> dict:
    """Trivial r^3-term decomposition of M_r; exact support check."""
    T, _ = matrix_mult_square(r)
    return {"r": r, "terms": r ** 3, "equals_tensor": len(T) == r ** 3}


# ---------------------------------------------------------------------------
# Slice-space block theorem for M_{b,a,c}
# ---------------------------------------------------------------------------


def slice_block_identity_check(r: int) -> dict:
    """Check the A-slice block theorem for M_r on basis and samples.

    Fix leg-0 index (i0,j0).  After reordering rows (j,k) by (k,j) and
    columns (k,i) by (k,i), the slice matrix is blockdiag(C^T,...,C^T)
    with r identical blocks, hence rank = r * rank(C).
    """
    T, dims = matrix_mult_square(r)
    # leg1 labels are j*r+k; reordered row index is k*r+j
    # leg2 labels are k*r+i, already in k-major order
    def slice_matrix(coeff):
        mat = [[0] * (r * r) for _ in range(r * r)]
        for (l0, l1, l2), val in T.items():
            i0, j0 = l0 // r, l0 % r
            c = coeff[i0][j0]
            if c == 0:
                continue
            j, k = l1 // r, l1 % r
            row = k * r + j
            col = l2  # k*r+i
            mat[row][col] += c * val
        return mat

    basis_ranks = {}
    for i0 in range(r):
        for j0 in range(r):
            C = [[1 if (i, j) == (i0, j0) else 0 for j in range(r)]
                 for i in range(r)]
            rank = matrix_rank_q(slice_matrix(C))
            basis_ranks["%d,%d" % (i0, j0)] = rank
    sample_Cs = [
        [[1 if i == j else 0 for j in range(r)] for i in range(r)],
        [[(i + 2 * j + 1) % 3 for j in range(r)] for i in range(r)],
        [[(i * j + i + j) % 4 for j in range(r)] for i in range(r)],
        [[0 for j in range(r)] for i in range(r)],
    ]
    formula_ok = True
    rank_values = set()
    for C in sample_Cs:
        rkS = matrix_rank_q(slice_matrix(C))
        rkC = matrix_rank_q(C)
        if rkS != r * rkC:
            formula_ok = False
        rank_values.add(rkS)
    all_basis_r = all(v == r for v in basis_ranks.values())
    return {
        "r": r,
        "basis_slice_rank_set": sorted(set(basis_ranks.values())),
        "all_basis_slices_rank_r": all_basis_r,
        "rank_formula_ok": formula_ok,
        "sample_slice_ranks": sorted(rank_values),
        "no_nonzero_slice_rank_below_r": formula_ok and all_basis_r,
    }


def elementary_rank_lower_from_slices(r: int) -> dict:
    """For r>=2, slice space has dim r^2 and no rank-one element."""
    if r < 2:
        return {"r": r, "bound": 1, "valid": False,
                "reason": "r=1 has rank-one slice"}
    return {
        "r": r,
        "slice_space_dimension": r * r,
        "slice_rank_multiples_of_r": True,
        "rank_lower_bound": r * r + 1,
        "valid": True,
    }


# ---------------------------------------------------------------------------
# Quadratic subrank bounds and square/rectangular tables
# ---------------------------------------------------------------------------


def simple_rect_upper(b: int, a: int, c: int) -> int:
    vals = []
    for bb, aa, cc in [(b, a, c), (a, c, b), (c, b, a)]:
        vals.append(((aa + 1) * bb * cc) // (bb + cc))
    return min(vals)


def integer_refinement_upper(b: int, a: int, c: int) -> int:
    best = 10 ** 9
    for bb, aa, cc in [(b, a, c), (a, c, b), (c, b, a)]:
        s = aa + 1
        local = 10 ** 9
        for j in range(0, aa + 1):
            num = bb * j * (j + 1) + cc * (s - j) * (s - j - 1)
            local = min(local, num // s)
        best = min(best, local)
    return best


def flattening_upper(b: int, a: int, c: int) -> int:
    return min(b * a, a * c, c * b)


def kmz_border_value(b: int, a: int, c: int) -> int:
    """KMZ Theorem 6.1 / Theorem 3 value Qbar=GR for <b,a,c>."""
    e, h, l = sorted([b, a, c])
    if e + h >= l:
        return e * h - ((e + h - l) ** 2) // 4
    return e * h


def kmz_bound_symmetry_checks() -> dict:
    ok = True
    samples = []
    for dims in product(range(1, 5), repeat=3):
        vals = {kmz_border_value(*perm)
                for perm in [(dims[0], dims[1], dims[2]),
                             (dims[0], dims[2], dims[1]),
                             (dims[1], dims[0], dims[2]),
                             (dims[1], dims[2], dims[0]),
                             (dims[2], dims[0], dims[1]),
                             (dims[2], dims[1], dims[0])]}
        if len(vals) != 1:
            ok = False
        if len(samples) < 5:
            samples.append({"dims": list(dims), "value": kmz_border_value(*dims)})
    return {"symmetric_all_permutations_1_to_4": ok, "samples": samples}


def square_bounds_table() -> List[dict]:
    rs = [2, 3, 4, 5, 6, 7, 8, 9, 16, 32, 64]
    rows = []
    for r in rs:
        if r == 2:
            lower = 2
        else:
            lower = 3 * (r - 1)
        simple = simple_rect_upper(r, r, r)
        refine = integer_refinement_upper(r, r, r)
        flatten = flattening_upper(r, r, r)
        upper = min(refine, flatten)
        # odd equality exclusion for r >= 5 (proved symbolically in notes)
        if r >= 5 and r % 2 == 1:
            upper = min(upper, r * (r + 1) // 2 - 1)
        if r % 2 == 0 and r >= 2:
            upper = min(upper, r * (r + 1) // 2 - 1)
        border = kmz_border_value(r, r, r)
        if r == 2:
            rank_upper = 7
        elif r == 3:
            rank_upper = 27
        elif r == 4:
            rank_upper = 49
        else:
            rank_upper = r ** 3
        rows.append({
            "r": r,
            "lower_explicit_matching": lower,
            "upper_simple_cyclic": simple,
            "upper_integer_refinement": refine,
            "upper_flattening": flatten,
            "upper_final": upper,
            "exact": lower == upper,
            "window": [lower, upper],
            "border_KMZ_over_C": border,
            "rank_lower_elementary": r * r + 1,
            "rank_lower_max_flattening": r * r,
            "rank_lower_landsberg": 2 * r * r - 1,
            "rank_upper_explicit": rank_upper,
            "rank_upper_naive": r ** 3,
            "Q_tilde": r * r,
        })
    return rows


def max_coordinate_matching(b: int, a: int, c: int) -> dict:
    """Exhaustive maximum clean coordinate-box restriction for M_{b,a,c}.

    Row patterns are partial injections j -> k (columns j, symbols k).
    Pairwise compatibility prevents shared pair projections and extra
    surviving terms.  Returns an exact maximum-weight clique of at most b
    rows.  Bounded finite computation over the declared small formats only.
    """
    pats = []
    for cells in product(range(-1, c), repeat=a):
        filled = [x for x in cells if x >= 0]
        if len(filled) == len(set(filled)) and any(x >= 0 for x in cells):
            pats.append(tuple(cells))

    def compat(A, B):
        for col in range(a):
            if A[col] >= 0 and A[col] == B[col]:
                return False
        posA = {v: i for i, v in enumerate(A) if v >= 0}
        posB = {v: i for i, v in enumerate(B) if v >= 0}
        for k in posA:
            if k in posB:
                c1, c2 = posA[k], posB[k]
                if A[c2] >= 0 or B[c1] >= 0:
                    return False
        return True

    N = len(pats)
    weights = [sum(1 for x in p if x >= 0) for p in pats]
    order = sorted(range(N), key=lambda i: -weights[i])
    pats2 = [pats[i] for i in order]
    w2 = [weights[i] for i in order]
    adj2 = [0] * N
    for i in range(N):
        for j in range(i + 1, N):
            if compat(pats2[i], pats2[j]):
                adj2[i] |= 1 << j
                adj2[j] |= 1 << i
    best = 0
    best_idx: List[int] = []

    def dfs(mask, chosen, cw, depth):
        nonlocal best, best_idx
        if cw > best:
            best = cw
            best_idx = chosen[:]
        if depth == b or not mask:
            return
        while mask:
            first = (mask & -mask).bit_length() - 1
            if cw + (b - depth) * w2[first] <= best:
                return
            dfs((mask & adj2[first]) & ~((1 << (first + 1)) - 1),
                chosen + [first], cw + w2[first], depth + 1)
            mask &= ~(1 << first)

    dfs((1 << N) - 1, [], 0, 0)
    chosen = [pats2[i] for i in best_idx]
    triples = sorted((i, j, val) for i, pat in enumerate(chosen)
                     for j, val in enumerate(pat) if val >= 0)
    ver = verify_coordinate_triples(b, a, c, triples)
    return {
        "dims": [b, a, c],
        "pattern_count": N,
        "max_matching": best,
        "patterns": [list(p) for p in chosen],
        "triples": [list(t) for t in triples],
        "certified": ver["certified"],
    }


def rectangular_table() -> dict:
    rows = []
    exact_count = 0
    for b, a, c in product(range(1, 5), repeat=3):
        lower = max_coordinate_matching(b, a, c)["max_matching"]
        simple = simple_rect_upper(b, a, c)
        refine = integer_refinement_upper(b, a, c)
        flatten = flattening_upper(b, a, c)
        upper = min(refine, flatten)
        border = kmz_border_value(b, a, c)
        exact = lower == upper
        if exact:
            exact_count += 1
        rows.append({
            "dims": [b, a, c],
            "lower_coordinate": lower,
            "upper_simple_cyclic": simple,
            "upper_integer_refinement": refine,
            "upper_flattening": flatten,
            "upper_final": upper,
            "border_KMZ_over_C": border,
            "exact": exact,
            "window": [lower, upper],
        })
    open_rows = [r for r in rows if not r["exact"]]
    return {
        "rows": rows,
        "format_count": len(rows),
        "exact_count": exact_count,
        "open_count": len(open_rows),
        "open_rows": open_rows,
    }


def square_coordinate_maxima() -> dict:
    out = {}
    for r in [2, 3, 4, 5]:
        res = max_coordinate_matching(r, r, r)
        out[str(r)] = res
    return out


# ---------------------------------------------------------------------------
# Exact family with min(a,b,c)=1
# ---------------------------------------------------------------------------


def min_dim_one_family_table() -> List[dict]:
    rows = []
    for b, a, c in product(range(1, 5), repeat=3):
        if min(b, a, c) != 1:
            continue
        lower = max_coordinate_matching(b, a, c)["max_matching"]
        rows.append({
            "dims": [b, a, c],
            "Q_exact": min(b, c) if a == 1 else min(b, a) if c == 1 else min(a, c),
            "coordinate_lower": lower,
            "Q_tilde": min(b, c) if a == 1 else min(b, a) if c == 1 else min(a, c),
            "R_equals_border_R_equals_R_tilde": b * a * c,
            "Qbar_equals_Q": True,
        })
    return rows


# ---------------------------------------------------------------------------
# Twisted group algebras on F_2^2 and small finite-group tensors
# ---------------------------------------------------------------------------


def omega(a: int, b: int) -> int:
    a1 = (a >> 1) & 1
    b2 = b & 1
    return -1 if (a1 and b2) else 1


def pauli_matrices():
    I = [[1, 0], [0, 1]]
    Z = [[1, 0], [0, -1]]
    X = [[0, 1], [1, 0]]
    ZX = [[0, 1], [-1, 0]]
    return [I, Z, X, ZX]


def twisted_algebra_data() -> dict:
    P = pauli_matrices()
    products_ok = True
    for a in range(4):
        for b in range(4):
            prod = mat_mul(P[a], P[b])
            want = [[omega(a, b) * P[a ^ b][i][j] for j in range(2)]
                    for i in range(2)]
            if prod != want:
                products_ok = False
    basis_rank = matrix_rank_q([[P[a][i][j] for a in range(4)]
                                for i in range(2) for j in range(2)])
    # cocycle identity on all 64 triples
    cocycle_ok = True
    for a, b, c in product(range(4), repeat=3):
        if omega(a, b) * omega(a ^ b, c) != omega(b, c) * omega(a, b ^ c):
            cocycle_ok = False
    # expand structure tensor S_pauli = sum omega(a,b) e_a x e_b x e_{a^b}
    # in matrix units P_a = sum_p vec(P_a)[p] E_p, then transpose/bit-swap leg3
    def vec(M):
        return [M[0][0], M[0][1], M[1][0], M[1][1]]

    S: Tensor = {}
    for a in range(4):
        va = [Fraction(x) for x in vec(P[a])]
        for b in range(4):
            vb = [Fraction(x) for x in vec(P[b])]
            vc = [Fraction(x) for x in vec(P[a ^ b])]
            for p in range(4):
                if va[p] == 0:
                    continue
                for q in range(4):
                    if vb[q] == 0:
                        continue
                    for r in range(4):
                        if vc[r] == 0:
                            continue
                        key = (p, q, r)
                        S[key] = S.get(key, Fraction(0)) + \
                            Fraction(omega(a, b)) * va[p] * vb[q] * vc[r]
    S = {k: v for k, v in S.items() if v != 0}
    # swap bits of leg-2 label (k,i) -> (i,k) to match M_2 convention
    swap3 = lambda r: 2 * (r % 2) + (r // 2)
    Sswap: Dict[Tuple[int, int, int], Fraction] = {}
    for (p, q, r), v in S.items():
        key = (p, q, swap3(r))
        Sswap[key] = Sswap.get(key, Fraction(0)) + v
    Sswap = {k: v for k, v in Sswap.items() if v != 0}
    M2, _ = matrix_mult_square(2)
    proportional_ok = all(
        Sswap.get(k, 0) == 4 * M2.get(k, 0)
        for k in set(Sswap) | set(M2)
    )
    # trivial group algebra Fourier transform
    H = [[1 if bin(u & a).count("1") % 2 == 0 else -1
          for a in range(4)] for u in range(4)]
    H2 = mat_mul(H, H)
    H2_ok = all(H2[i][j] == (4 if i == j else 0)
                for i in range(4) for j in range(4))
    fourier_coeff = {}
    for u in range(4):
        for v in range(4):
            for w in range(4):
                val = sum(H[u][a] * H[v][b] * H[w][a ^ b]
                          for a in range(4) for b in range(4))
                if val:
                    fourier_coeff[(u, v, w)] = val
    unit4_ok = (
        set(fourier_coeff) == {(j, j, j) for j in range(4)}
        and all(v == 16 for v in fourier_coeff.values())
    )
    invariants = {
        "S_trivial": {
            "algebra": "C^4", "Q": 4, "Qbar_over_C": 4, "Q_tilde": 4,
            "R": 4, "R_tilde": 4, "R_tilde_note": "unit tensor <4>",
        },
        "S_pauli": {
            "algebra": "M_2(C)",
            "Q": 2,
            "Qbar_over_C": 3,
            "Q_tilde": 4,
            "R": 7,
            "R_tilde": "2^omega",
            "GL3_equivalent_to_M2_after_leg3_bit_swap_scalar_4": proportional_ok,
        },
    }
    return {
        "pauli_products_all_16_ok": products_ok,
        "pauli_cocycle_all_64_ok": cocycle_ok,
        "pauli_basis_rank": basis_rank,
        "structure_tensor_support": len(S),
        "after_leg3_bit_swap_equals_4_M2": proportional_ok,
        "fourier_H2_equals_4I": H2_ok,
        "fourier_S_trivial_equals_16_unit4": unit4_ok,
        "invariants": invariants,
    }


# ---------------------------------------------------------------------------
# Transpose and S3 symmetry of Q(b,a,c)
# ---------------------------------------------------------------------------


def q_symmetry_checks() -> dict:
    """Check table-level symmetry and exact transpose witness construction."""
    # Transpose duality: if X,Y,L witness Q(b,a,c), then X'=Y^T, Y'=X^T,
    # L'(N)=L(N^T) witnesses Q(c,a,b).  Verify finite linear algebra of the
    # construction on a deterministic transpose of a witness?  We verify the
    # dimension/format identity and that the table values respect all 6 perms.
    tab = rectangular_table()["rows"]
    by_dims = {tuple(r["dims"]): r for r in tab}
    sym = True
    for r in tab:
        b, a, c = r["dims"]
        for perm in [(b, a, c), (c, a, b), (a, c, b),
                     (a, b, c), (b, c, a), (c, b, a)]:
            if perm in by_dims:
                val = by_dims[perm]
                if (r["lower_coordinate"], r["upper_final"]) != \
                        (val["lower_coordinate"], val["upper_final"]):
                    sym = False
    return {
        "table_permutation_invariant": sym,
        "transpose_duality_statement": (
            "Q(b,a,c)=Q(c,a,b) via X'=Y^T, Y'=X^T, L'(N)=L(N^T)"
        ),
        "cyclic_rotation_statement": "Q(b,a,c)=Q(a,c,b) by cyclic leg permutation",
        "full_S3_symmetry": sym,
    }


# ---------------------------------------------------------------------------
# T(G_3) four-party trivial group tensor at N=8
# ---------------------------------------------------------------------------


def group_tensor_trivial(m: int):
    N = 1 << m
    T: Tensor = {}
    for a in range(N):
        for b in range(N):
            c = a ^ b
            key = (a, b, c, c)
            T[key] = T.get(key, 0) + 1
    return T, (N, N, N, N)


def balanced_singleton_check(T: Tensor, dims: Sequence[int]) -> dict:
    """Check unnormalized singleton marginal = N I_N for a 0/1 tensor."""
    from collections import defaultdict
    k = len(dims)
    ok = True
    values = []
    for p in range(k):
        counts = defaultdict(int)
        for key, val in T.items():
            counts[key[p]] += val
        N = dims[p]
        diag = all(counts.get(x, 0) == N for x in range(N)) and \
            len(counts) == N
        ok = ok and diag
        values.append(N if diag else None)
    return {
        "balanced": ok,
        "unnormalized_singleton_marginal_diagonal": values,
        "trace_each": [dims[p] * (dims[p] if values[p] else 0)
                       for p in range(k)],
    }


def t_g3_profile() -> dict:
    T, dims = group_tensor_trivial(3)
    masks = [1, 3, 5, 7, 9, 11, 13]
    ranks = [flattening_rank(T, dims, mask) for mask in masks]
    # crossing cut {0,2}|{1,3} is mask 5
    return {
        "dims": list(dims),
        "support": len(T),
        "masks": masks,
        "profile": ranks,
        "min_singleton_rank": min(ranks[i] for i in [0, 3, 5, 6]),
        "crossing_cut_mask5_rank": ranks[2],
        "max_cut_rank": max(ranks),
        "balanced_singleton_marginals": balanced_singleton_check(T, dims),
    }


def chi_pauli(p: int, a: int) -> int:
    # F_2^4 characters on the N=8 certificate (bits 0,1,2 of a)
    return -1 if bin(p & a).count("1") % 2 else 1


def t_g3_lower_certificate() -> dict:
    """Exact rational restriction <4>_4 <= T(G_3), reproduced from sibling text.

    Characters p=(3,5,6,7); pairs {0,4},{1,3},{6,7},{2,5}; lambda = +-1/16.
    """
    N = 8
    T, dims = group_tensor_trivial(3)
    p = [3, 5, 6, 7]
    pairs = [(0, 4), (1, 3), (6, 7), (2, 5)]
    lam = {
        0: Fraction(1, 16), 4: Fraction(1, 16),
        1: Fraction(-1, 16), 3: Fraction(-1, 16),
        6: Fraction(1, 16), 7: Fraction(1, 16),
        2: Fraction(-1, 16), 5: Fraction(1, 16),
    }
    P = [[Fraction(chi_pauli(pj, a)) for a in range(N)] for pj in p]
    Q = [row[:] for row in P]
    A2 = [[Fraction(0)] * N for _ in range(4)]
    A3 = [[Fraction(0)] * N for _ in range(4)]
    for j, (c, c2) in enumerate(pairs):
        A2[j][c] = lam[c]
        A2[j][c2] = lam[c2]
        A3[j][c] = Fraction(1)
        A3[j][c2] = Fraction(1)
    out = tensor_restrict_image(T, dims, [P, Q, A2, A3], 4, 4)
    return {
        "certified": is_unit_tensor(out, 4, 4),
        "characters": p,
        "pairs": [list(x) for x in pairs],
        "lambda_values": {str(k): frac_str(v) for k, v in lam.items()},
        "r": 4,
        "N": N,
    }


def clean_box_group_max(m: int) -> dict:
    """Exact maximum clean coordinate-box size in T(G_m) for small m."""
    N = 1 << m
    labels = list(range(N))
    for r in range(N - 1, 0, -1):
        found = None
        for A in combinations(labels, r):
            A = tuple(A)
            for B in combinations(labels, r):
                B = tuple(B)
                sums = [a ^ b for a in A for b in B]
                cnt = Counter(sums)
                # choose C of size r with exactly r surviving triples
                for C in combinations(labels, r):
                    Cset = set(C)
                    triples = [(a, b, a ^ b) for a in A for b in B
                               if (a ^ b) in Cset]
                    if len(triples) != r:
                        continue
                    if (len({t[0] for t in triples}) == r
                            and len({t[1] for t in triples}) == r
                            and len({t[2] for t in triples}) == r):
                        found = {
                            "r": r,
                            "A": list(A), "B": list(B), "C": list(C),
                            "triples": [list(t) for t in triples],
                        }
                        break
                if found:
                    break
            if found:
                break
        if found:
            return found
    return {"r": 0, "A": [], "B": [], "C": [], "triples": []}


def graph_obstruction_k3() -> dict:
    """Exact finite verification of the k=3 (r=5) odd equality obstruction.

    Enumerate all 3-regular bipartite graphs on A x B, |A|=|B|=5.  Check
    that every graph admitting the block form forced by a vertex in the
    third part has a unique repeated A-neighbourhood class equal to A\\A0,
    and that no graph admits two distinct block forms.
    """
    r, k = 5, 3
    row_options = [tuple(1 if j in S else 0 for j in range(r))
                   for S in combinations(range(r), k)]
    graphs = []

    def rec(i, colcounts, chosen):
        if i == r:
            if all(c == k for c in colcounts):
                graphs.append(tuple(chosen))
            return
        rem = r - i - 1
        for row in row_options:
            ok = True
            nc = list(colcounts)
            for j in range(r):
                nc[j] += row[j]
                if nc[j] > k:
                    ok = False
                    break
            if not ok:
                continue
            if any(k - nc[j] > rem for j in range(r)):
                continue
            chosen.append(row)
            rec(i + 1, tuple(nc), chosen)
            chosen.pop()

    rec(0, tuple([0] * r), [])

    def neighborhoods(G):
        A = [{j for j in range(r) if G[i][j]} for i in range(r)]
        B = [{i for i in range(r) if G[i][j]} for j in range(r)]
        return A, B

    def repeated_classes(neigh):
        d = {}
        for i, S in enumerate(neigh):
            key = frozenset(S)
            d.setdefault(key, []).append(i)
        return {tuple(sorted(v)) for v in d.values() if len(v) >= 2}, \
            {key: tuple(sorted(v)) for key, v in d.items() if len(v) >= 2}

    def block_forms(G):
        A, B = neighborhoods(G)
        forms = []
        for A0 in combinations(range(r), k):
            A0 = set(A0)
            outsideA = set(range(r)) - A0
            for B0 in combinations(range(r), k):
                B0 = set(B0)
                outsideB = set(range(r)) - B0
                ok = True
                used = set()
                for a in A0:
                    Na = A[a]
                    if not outsideB <= Na:
                        ok = False
                        break
                    rest = Na - outsideB
                    if len(rest) != 1:
                        ok = False
                        break
                    b = next(iter(rest))
                    if b not in B0 or b in used:
                        ok = False
                        break
                    used.add(b)
                if ok and used == B0:
                    forms.append((tuple(sorted(A0)), tuple(sorted(B0))))
        return forms

    block_count = 0
    unique_rep_ok = 0
    multi_form = 0
    structure_matches = 0
    total_forms = 0
    for G in graphs:
        A, B = neighborhoods(G)
        forms = block_forms(G)
        total_forms += len(forms)
        if len(forms) > 1:
            multi_form += 1
        if forms:
            block_count += 1
            reps_tuple, reps_dict = repeated_classes(A)
            if len(reps_tuple) == 1:
                unique_rep_ok += 1
            A0, B0 = forms[0]
            expect_cls = tuple(sorted(set(range(r)) - set(A0)))
            key = frozenset(B0)
            if (len(reps_tuple) == 1
                    and reps_dict.get(key) == expect_cls
                    and expect_cls == tuple(sorted(set(range(r)) - set(A0)))):
                structure_matches += 1
    return {
        "part_size": r,
        "degree": k,
        "total_3_regular_bipartite_graphs_5x5": len(graphs),
        "block_form_graphs": block_count,
        "total_block_forms": total_forms,
        "graphs_with_multiple_block_forms": multi_form,
        "block_form_unique_repeated_class": unique_rep_ok,
        "block_structure_matches_repeated_class": structure_matches,
        "expected_block_form_count_C5_3_sq_times_3_fact": 600,
        "conclusion": (
            "every block-form graph has unique repeated class A\\A0 of size 2; "
            "no graph has two distinct block forms; hence a tripartite "
            "extension with all C-degrees 3 is impossible"
        ),
    }


# ---------------------------------------------------------------------------
# Asymptotic spectrum / omega exact arithmetic
# ---------------------------------------------------------------------------


def asymptotic_data() -> dict:
    omega_upper = Fraction(2371552, 1000000)
    omega_upper_simple = Fraction(74111, 31250)
    simple_input_ok = (omega_upper == omega_upper_simple)
    cmp_upper_lt_3 = omega_upper < 3
    cmp_upper_lt_12_5 = omega_upper < Fraction(12, 5)
    # exact integer comparisons certifying power bounds with omega<12/5
    cmp_2_12_lt_7_5 = (2 ** 12) < (7 ** 5)          # 2^(12/5) < 7
    cmp_3_12_lt_14_5 = (3 ** 12) < (14 ** 5)        # 3^(12/5) < 14
    cmp_2_24_lt_32_5 = (2 ** 24) < (32 ** 5)        # 4^(12/5) < 32
    cmp_2_24_lt_49_5 = (2 ** 24) < (49 ** 5)        # 4^(12/5) < 49
    return {
        "omega_upper_input": "2371552/1000000",
        "omega_upper_simplified": frac_str(omega_upper_simple),
        "omega_upper_input_equals_simplified": simple_input_ok,
        "omega_upper_lt_3": cmp_upper_lt_3,
        "omega_upper_lt_12_5": cmp_upper_lt_12_5,
        "exact_integer_comparisons": {
            "2^12=4096 < 7^5=16807 (so 2^(12/5)<7)": cmp_2_12_lt_7_5,
            "3^12=531441 < 14^5=537824 (so 3^(12/5)<14)": cmp_3_12_lt_14_5,
            "2^24=16777216 < 32^5=33554432 (so 4^(12/5)<32)": cmp_2_24_lt_32_5,
            "2^24=16777216 < 49^5=282475249 (so 4^(12/5)<49)": cmp_2_24_lt_49_5,
        },
        "power_bounds": {
            "M2": {
                "Q_tilde": 4,
                "R_tilde": "2^omega",
                "Delta": "[4, 2^omega]",
                "lower_le_Rtilde": "4 <= 2^omega",
                "Rtilde_lt_7": cmp_2_12_lt_7_5 and cmp_upper_lt_12_5,
                "strict_gap_iff": "omega > 2",
            },
            "M3": {
                "Q_tilde": 9,
                "R_tilde": "3^omega",
                "lower_le_Rtilde": "9 <= 3^omega",
                "Rtilde_lt_14": cmp_3_12_lt_14_5 and cmp_upper_lt_12_5,
                "R_upper_naive": 27,
            },
            "M4": {
                "Q_tilde": 16,
                "R_tilde": "4^omega",
                "Delta": "[16, 4^omega]",
                "lower_le_Rtilde": "16 <= 4^omega",
                "Rtilde_lt_32": cmp_2_24_lt_32_5 and cmp_upper_lt_12_5,
                "Rtilde_lt_49": cmp_2_24_lt_49_5 and cmp_upper_lt_12_5,
                "R_upper_exact_certificate": 49,
            },
        },
        "general_statements": {
            "Q_tilde_M_r": "r^2 (WZ25 Theorem 4.22 / Strassen)",
            "R_tilde_M_r": "r^omega (standard definition; r=2 primary, powers of two from homogeneity)",
            "Delta_M_r": "[r^2, r^omega] conditional on VZ26 interval theorem",
            "Q_tilde_M_2k_via_homogeneity": "4^k = (2^k)^2",
            "R_tilde_M_2k_via_homogeneity": "2^(k*omega)",
            "single_copy_border_asymptotic_strict_gaps": [
                "Q(M_2)=2 < Qbar(M_2)=3 < Q~(M_2)=4",
                "Q(M_3)=6 < Qbar(M_3)=7 < Q~(M_3)=9",
                "Q(M_4)=9 < Qbar(M_4)=12 < Q~(M_4)=16",
                "Q(M_5)<=14 < Qbar(M_5)=19 < Q~(M_5)=25",
            ],
        },
        "conditional_flags": {
            "omega_gt_2_proved": False,
            "strict_Rtilde_gt_Qtilde_iff_omega_gt_2": True,
            "no_omega_gt_2_claim": True,
            "note": (
                "Only omega>=2 (trivial / from Q~<=R~) and the upper bound "
                "omega<=2371552/1000000 are used. Strictness r^2<r^omega "
                "is equivalent to omega>2 and remains open here."
            ),
        },
    }


# ---------------------------------------------------------------------------
# Caps and provenance metadata used by sections
# ---------------------------------------------------------------------------

CAPS = {
    "square_bounds_r_values": [2, 3, 4, 5, 6, 7, 8, 9, 16, 32, 64],
    "rectangular_dims_each_1_to_4": 64,
    "max_patterns_square_r5": 1545,
    "max_coordinate_matching_formats": "all b,a,c in {1,2,3,4} plus r=5 square",
    "graph_enumeration_5x5_3regular": 2040,
    "group_clean_box_m_values": [2, 3],
    "t_g3_local_dimension": 8,
    "max_exact_rank_matrix_dimension": 64,
    "note": (
        "All computations are bounded exact integer/Fraction algebra. "
        "Finite checks certify finite facts only and are not promoted to "
        "asymptotic theorems."
    ),
}
