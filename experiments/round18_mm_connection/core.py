"""Exact core arithmetic for the Round-18 lane `round18_mm_connection`.

All central computations use Python integers and fractions.Fraction only.
No floating point, no randomness, no wall clock and no sibling-lane imports.
"""

from __future__ import annotations

from fractions import Fraction
import itertools


def F(x) -> Fraction:
    return Fraction(x)


def qstr(x) -> str:
    return str(Fraction(x))


def _clean(T):
    return {k: Fraction(v) for k, v in T.items() if Fraction(v) != 0}


# ---------------------------------------------------------------------------
# Tensors and flattenings
# ---------------------------------------------------------------------------

def unit_tensor(r: int, k: int):
    T = {tuple([i] * k): Fraction(1) for i in range(r)}
    return T, tuple([r] * k)


def matrix_mult_tensor(n: int):
    """M_n = sum_{i,j,k} |(i,j),(j,k),(k,i)> with labels 2i+j etc."""
    T = {}
    for i in range(n):
        for j in range(n):
            for k in range(n):
                T[(n * i + j, n * j + k, n * k + i)] = Fraction(1)
    return T, (n * n, n * n, n * n)


def rect_matmul_tensor(n: int, m: int, p: int):
    """Rectangular matrix multiplication tensor <n,m,p>.

    Local dimensions are (n*m, m*p, p*n); labels are
    (i*m+j, j*p+k, k*n+i).
    """
    T = {}
    for i in range(n):
        for j in range(m):
            for k in range(p):
                T[(i * m + j, j * p + k, k * n + i)] = Fraction(1)
    return T, (n * m, m * p, p * n)


def tensor_product(A, dimsA, B, dimsB):
    """Kronecker tensor product with local labels a*lenB + b."""
    T = {}
    for ka, va in A.items():
        for kb, vb in B.items():
            key = tuple(ka[t] * dimsB[t] + kb[t] for t in range(len(dimsA)))
            T[key] = T.get(key, Fraction(0)) + Fraction(va) * Fraction(vb)
    return _clean(T), tuple(dimsA[t] * dimsB[t] for t in range(len(dimsA)))


def graph_tensor(edges, n: int = 2):
    """CVZ graph tensor T_n(G).

    Vertices are the sorted set of endpoints.  For each vertex the incident
    edges are ordered by their index in `edges` and colours are encoded in
    base n (first incident edge is the most significant digit).
    """
    vertices = sorted({v for e in edges for v in e})
    incidence = {v: [idx for idx, e in enumerate(edges) if v in e] for v in vertices}
    dims = tuple(n ** len(incidence[v]) for v in vertices)
    T = {}
    for colors in itertools.product(range(n), repeat=len(edges)):
        key = []
        for v in vertices:
            lab = 0
            for ei in incidence[v]:
                lab = lab * n + colors[ei]
            key.append(lab)
        T[tuple(key)] = Fraction(1)
    return T, dims, vertices, list(edges), incidence


def flattening_matrix(T, dims, mask: int):
    k = len(dims)
    left = [i for i in range(k) if (mask >> i) & 1]
    right = [i for i in range(k) if not ((mask >> i) & 1)]
    m = 1
    for i in left:
        m *= dims[i]
    p = 1
    for i in right:
        p *= dims[i]
    M = [[Fraction(0)] * p for _ in range(m)]
    for key, val in T.items():
        r = 0
        for i in left:
            r = r * dims[i] + key[i]
        c = 0
        for i in right:
            c = c * dims[i] + key[i]
        M[r][c] += Fraction(val)
    return M


def rank_matrix(rows):
    """Exact rank over Q by fraction Gaussian elimination."""
    A = [[Fraction(x) for x in row] for row in rows]
    if not A:
        return 0
    n = len(A)
    m = len(A[0])
    r = 0
    for c in range(m):
        piv = None
        for i in range(r, n):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = Fraction(1) / A[r][c]
        A[r] = [x * inv for x in A[r]]
        for i in range(n):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                ai = A[i]
                ar = A[r]
                A[i] = [ai[j] - f * ar[j] for j in range(m)]
        r += 1
        if r == n:
            break
    return r


def canonical_masks(k: int):
    full = (1 << k) - 1
    return [m for m in range(1, 1 << k) if (m & 1) and m != full]


def flattening_ranks(T, dims, masks=None):
    if masks is None:
        masks = canonical_masks(len(dims))
    return [rank_matrix(flattening_matrix(T, dims, m)) for m in masks]


def cut_flatness(T, dims, mask: int, exact_limit: int = 64):
    """Exact flatness report of a bipartition.

    For the flattening matrix M and its smaller Gram matrix G, flatness of the
    nonzero eigenvalues is equivalent to G^2 = lambda G with lambda = tr(G)/rank(M).
    For larger cuts we test the necessary scalar identity
    rank * tr(G^2) = tr(G)^2; a failure certifies non-flatness.
    """
    M = flattening_matrix(T, dims, mask)
    r = rank_matrix(M)
    m = len(M)
    n = len(M[0])
    if r == 0:
        return {"mask": mask, "rank": 0, "flat": True, "method": "zero",
                "lambda": "0"}
    if m <= n:
        # G = M M^T, size m x m; entries sum over columns
        G = [[sum(M[a][c] * M[b][c] for c in range(n)) for b in range(m)]
             for a in range(m)]
        gs = m
    else:
        # G = M^T M, size n x n; entries sum over rows
        G = [[sum(M[c][a] * M[c][b] for c in range(m)) for b in range(n)]
             for a in range(n)]
        gs = n
    tr = sum(G[i][i] for i in range(gs))
    if gs <= exact_limit:
        lam = tr / r
        flat = all(
            sum(G[a][c] * G[c][b] for c in range(gs)) == lam * G[a][b]
            for a in range(gs) for b in range(gs)
        )
        return {"mask": mask, "rank": r, "flat": bool(flat),
                "method": "exact_G2_eq_lambdaG", "lambda": qstr(lam)}
    tr2 = sum(G[a][b] * G[b][a] for a in range(gs) for b in range(gs))
    scalar_ok = (r * tr2 == tr * tr)
    return {"mask": mask, "rank": r, "flat": (None if scalar_ok else False),
            "method": "scalar_necessary_nonflat_if_false",
            "lambda": qstr(tr / r), "scalar_flat_necessary": bool(scalar_ok)}


def balanced_report(T, dims):
    """Check that every one-party marginal is a scalar multiple of I.

    For a pure tensor state in an orthogonal product basis the one-party
    marginal of party p has entries
      M[a][a'] = sum_{other} coeff(other,a) * coeff(other,a').
    """
    k = len(dims)
    out = []
    ok = True
    for party in range(k):
        d = dims[party]
        others = [i for i in range(k) if i != party]
        buckets = {}
        for key, val in T.items():
            oth = tuple(key[i] for i in others)
            buckets.setdefault(oth, {})[key[party]] = Fraction(val)
        M = [[Fraction(0)] * d for _ in range(d)]
        for oth, vec in buckets.items():
            for a in range(d):
                for ap in range(d):
                    va = vec.get(a, Fraction(0))
                    vap = vec.get(ap, Fraction(0))
                    if va != 0 and vap != 0:
                        M[a][ap] += va * vap
        scalar = M[0][0] if d else Fraction(0)
        is_scalar = all(
            M[a][ap] == (scalar if a == ap else Fraction(0))
            for a in range(d) for ap in range(d)
        )
        ok = ok and is_scalar
        out.append({
            "party": party, "dim": d,
            "diagonal": [qstr(M[a][a]) for a in range(d)],
            "off_diagonal_zero": all(M[a][ap] == 0 for a in range(d)
                                     for ap in range(d) if a != ap),
            "scalar": qstr(scalar), "scalar_identity": bool(is_scalar),
        })
    return {"balanced": bool(ok), "marginals": out}


def singleton_quantum_uniform_value(dims):
    """Value of the uniform singleton quantum functional on a balanced tensor.

    For balanced t with local dimensions d_i, F^theta(t) = prod_i d_i^{theta_i}.
    This returns the exact rational value when all d_i are equal (and the
    vertices values d_i in general).
    """
    d = dims
    if len(set(d)) == 1:
        return {"exact_rational": True, "value": int(d[0])}
    return {"exact_rational": False, "value": None,
            "vertices": [int(x) for x in d]}


# ---------------------------------------------------------------------------
# Box (monomial) restrictions
# ---------------------------------------------------------------------------

def box_restriction_certificate(T, dims, subsets):
    k = len(dims)
    if len(subsets) != k:
        return {"certified": False, "reason": "leg count"}
    sizes = [len(s) for s in subsets]
    if len(set(sizes)) != 1 or sizes[0] == 0:
        return {"certified": False, "reason": "unequal subset sizes"}
    r = sizes[0]
    for t in range(k):
        if len(set(subsets[t])) != r or any(
                x < 0 or x >= dims[t] for x in subsets[t]):
            return {"certified": False, "reason": "bad subset"}
    sets = [set(s) for s in subsets]
    inside = [key for key in T if all(key[t] in sets[t] for t in range(k))]
    if len(inside) != r:
        return {"certified": False, "reason": "inside count", "inside": len(inside)}
    for t in range(k):
        used = sorted(key[t] for key in inside)
        if used != sorted(subsets[t]):
            return {"certified": False, "reason": "not a matching"}
    coeffs = [T[key] for key in inside]
    certified = all(Fraction(c) != 0 for c in coeffs)
    return {
        "certified": bool(certified),
        "r": r,
        "subsets": [list(s) for s in subsets],
        "terms": [list(key) for key in inside],
        "coefficients": [qstr(c) for c in coeffs],
    }


def max_monomial_box_n1(T, dims, cap_boxes: int = 20000):
    """Exhaustive n=1 monomial box search over all non-empty subsets."""
    k = len(dims)
    choices = []
    for d in dims:
        opts = []
        for r in range(1, d + 1):
            for comb in itertools.combinations(range(d), r):
                opts.append(comb)
        choices.append(opts)
    best = 0
    best_count = 0
    checked = 0
    for fam in itertools.product(*choices):
        checked += 1
        if checked > cap_boxes:
            return {"exhaustive": False, "cap_hit": True, "checked": checked,
                    "best_r": best, "best_count": best_count}
        c = box_restriction_certificate(T, dims, fam)
        if c.get("certified"):
            r = c["r"]
            if r > best:
                best = r
                best_count = 1
            elif r == best:
                best_count += 1
    return {"exhaustive": True, "cap_hit": False, "checked": checked,
            "best_r": best, "best_count": best_count}


# ---------------------------------------------------------------------------
# M_2 exact structure, slices, Strassen 7-term certificate
# ---------------------------------------------------------------------------

M2_A_SLICE_PERM = [0, 2, 1, 3]


def m2_slice_matrices():
    """The four A-slices of M_2 as 4x4 matrices indexed by (B,C) labels."""
    T, dims = matrix_mult_tensor(2)
    S = []
    for a in range(4):
        M = [[Fraction(0)] * 4 for _ in range(4)]
        for (aa, b, c), val in T.items():
            if aa == a:
                M[b][c] = Fraction(val)
        S.append(M)
    return S


def m2_slice_block_identity():
    """Exact block identity: row-permuted slice is blockdiag(N,N)."""
    S = m2_slice_matrices()
    basis_ok = True
    for a in range(4):
        M = S[a]
        rows = [M[r][:] for r in M2_A_SLICE_PERM]
        c = [0, 0, 0, 0]
        c[a] = 1
        N = [[c[0], c[2]], [c[1], c[3]]]
        block = [
            [N[0][0], N[0][1], Fraction(0), Fraction(0)],
            [N[1][0], N[1][1], Fraction(0), Fraction(0)],
            [Fraction(0), Fraction(0), N[0][0], N[0][1]],
            [Fraction(0), Fraction(0), N[1][0], N[1][1]],
        ]
        if rows != block:
            basis_ok = False
    # finite sanity samples of rank formula rank(M) = 2 rank(N)
    samples = [(1, 0, 0, 0), (1, 1, 1, 1), (1, 2, 3, 4), (2, -1, 3, 1),
               (1, 2, 2, 4)]
    samples_ok = True
    sample_report = []
    for c in samples:
        M = [[sum(Fraction(c[t]) * S[t][r][cc] for t in range(4))
              for cc in range(4)] for r in range(4)]
        N = [[Fraction(c[0]), Fraction(c[2])],
             [Fraction(c[1]), Fraction(c[3])]]
        rkM = rank_matrix(M)
        rkN = rank_matrix(N)
        samples_ok = samples_ok and (rkM == 2 * rkN)
        sample_report.append({"coeffs": [qstr(x) for x in c],
                              "rank_slice": rkM, "rank_N": rkN})
    return {
        "row_permutation": list(M2_A_SLICE_PERM),
        "block_identity_on_basis": bool(basis_ok),
        "rank_formula_samples_ok": bool(samples_ok),
        "rank_formula_samples": sample_report,
        "rank_formula_symbolic": "rank(S(c0,c1,c2,c3)) = 2*rank([[c0,c2],[c1,c3]])",
        "min_nonzero_slice_rank": 2,
    }


def m2_slice_rank_one_free():
    """No rank-one matrix lies in the A-slice space (exact consequence)."""
    # From the block identity, every slice is blockdiag(N,N), rank 2*rank(N).
    # Hence every non-zero slice has rank 2 or 4.
    S = m2_slice_matrices()
    ok = True
    for c in [(1, 0, 0, 0), (0, 1, 0, 0), (1, 1, 0, 0), (1, 1, 1, 1),
              (0, 1, 1, 0), (1, 2, 3, 4)]:
        M = [[sum(Fraction(c[t]) * S[t][r][cc] for t in range(4))
              for cc in range(4)] for r in range(4)]
        rk = rank_matrix(M)
        if rk not in (0, 2, 4):
            ok = False
    return {"no_rank_one_slice": bool(ok),
            "slice_ranks_possible": [0, 2, 4]}


STRASSEN_TERMS = [
    ([1, 0, 0, 1], [1, 0, 0, 1], [1, 0, 0, 1]),
    ([0, 0, 1, 1], [1, 0, 0, 0], [0, 1, 0, -1]),
    ([1, 0, 0, 0], [0, 1, 0, -1], [0, 0, 1, 1]),
    ([0, 0, 0, 1], [-1, 0, 1, 0], [1, 1, 0, 0]),
    ([1, 1, 0, 0], [0, 0, 0, 1], [-1, 0, 1, 0]),
    ([-1, 0, 1, 0], [1, 1, 0, 0], [0, 0, 0, 1]),
    ([0, 1, 0, -1], [0, 0, 1, 1], [1, 0, 0, 0]),
]


def strassen_identity():
    T = {}
    for u, v, w in STRASSEN_TERMS:
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    coeff = Fraction(u[a]) * Fraction(v[b]) * Fraction(w[c])
                    if coeff != 0:
                        T[(a, b, c)] = T.get((a, b, c), Fraction(0)) + coeff
    T = _clean(T)
    M2, _ = matrix_mult_tensor(2)
    return {"equal_to_M2": bool(T == M2), "terms": len(STRASSEN_TERMS),
            "support": len(T), "rank_upper": len(STRASSEN_TERMS)}


# ---------------------------------------------------------------------------
# Rectangular factorization M_2 = <2,1,1> tensor <1,2,1> tensor <1,1,2>
# ---------------------------------------------------------------------------

def rectangular_factorization():
    A, dA = rect_matmul_tensor(2, 1, 1)
    B, dB = rect_matmul_tensor(1, 2, 1)
    C, dC = rect_matmul_tensor(1, 1, 2)
    AB, dAB = tensor_product(A, dA, B, dB)
    P, dP = tensor_product(AB, dAB, C, dC)
    # local bit swap on party 2 maps product support to M_2 support
    def swap2(x):
        # labels are 4-bit? After products dims 4, 4, 4; swap two bits of party2
        return [0, 2, 1, 3][x]
    Tperm = {(k[0], k[1], swap2(k[2])): v for k, v in P.items()}
    M2, dM = matrix_mult_tensor(2)
    # factor profiles and endpoints
    factors = {}
    for name, (X, dims) in [("A_211", (A, dA)), ("B_121", (B, dB)),
                            ("C_112", (C, dC))]:
        prof = flattening_ranks(X, dims)
        factors[name] = {
            "dims": list(dims),
            "support": len(X),
            "profile": prof,
            "min_singleton_rank": min(dims),
            "Q": 1,
            "Q_tilde": 1,
            "R": 2,
            "R_tilde": 2,
            "rank_lower_flattening": max(prof),
            "rank_upper_support": len(X),
        }
    return {
        "equal_to_M2_after_party2_bit_swap": bool(Tperm == M2 and dP == dM),
        "product_dims": list(dP),
        "product_support": len(P),
        "factors": factors,
        "factor_Q_product": 1,
        "factor_Q_tilde_product": 1,
        "factor_R_product": 8,
        "factor_R_tilde_product": 8,
    }


# ---------------------------------------------------------------------------
# Catalog tensors
# ---------------------------------------------------------------------------

def k4_cycle_tensor():
    """T_2(C_4), equal to K_4 = sum |(i,j),(j,k),(k,l),(l,i)> up to a
    local bit swap at party 0 (matching the graph edge ordering)."""
    edges = [(0, 1), (1, 2), (2, 3), (3, 0)]
    T, dims, verts, eds, inc = graph_tensor(edges, 2)
    return T, dims


C4_TO_K4_PARTY0_SWAP = [0, 2, 1, 3]


def k4_cycle_equals_prior():
    T, dims = k4_cycle_tensor()
    P, dP = prior_K4_label_tensor()
    sw = C4_TO_K4_PARTY0_SWAP
    mapped = {(sw[k[0]], k[1], k[2], k[3]): v for k, v in T.items()}
    return bool(mapped == P)



def prior_K4_label_tensor():
    """The K_4 tensor in the (i,j),(j,k),(k,l),(l,i) labeling."""
    T = {}
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                for l in (0, 1):
                    T[(2 * i + j, 2 * j + k, 2 * k + l, 2 * l + i)] = Fraction(1)
    return T, (4, 4, 4, 4)


def graph_c3_tensor():
    return graph_tensor([(0, 1), (1, 2), (2, 0)], 2)


def oa_tensor(sign_minus: bool):
    add = lambda a, b: a ^ b
    gmul = [[0, 0, 0, 0], [0, 1, 2, 3], [0, 2, 3, 1], [0, 3, 1, 2]]
    T = {}
    for i in range(4):
        for j in range(4):
            c = add(i, j)
            d = add(i, gmul[2][j])
            T[(i, j, c, d)] = Fraction(1)
    if sign_minus:
        T[(0, 0, 0, 0)] = Fraction(-1)
    return T, (4, 4, 4, 4)


def twisted_tensor(kind: str = "trivial"):
    """4-party tensor with support {(a,b,a^b,a^b)} on F_2^2.

    `pauli` uses the asymmetric Pauli cocycle sign (-1)^{a_1 b_2}
    with labels a = 2*a1 + a2.
    """
    T = {}
    for a in range(4):
        for b in range(4):
            c = a ^ b
            val = Fraction(1)
            if kind == "pauli":
                a1, a2 = divmod(a, 2)
                b1, b2 = divmod(b, 2)
                if (a1 * b2) % 2 == 1:
                    val = Fraction(-1)
            T[(a, b, c, c)] = val
    return T, (4, 4, 4, 4)


def group_d4():
    elems = [(a, b) for b in (0, 1) for a in range(4)]
    idx = {e: i for i, e in enumerate(elems)}
    table = [[0] * 8 for _ in range(8)]
    for i, (a, b) in enumerate(elems):
        for j, (c, d) in enumerate(elems):
            exp = (a + (c if b == 0 else -c)) % 4
            table[i][j] = idx[(exp, b ^ d)]
    return table, elems


def group_q8():
    elems = [(a, b) for b in (0, 1) for a in range(4)]
    idx = {e: i for i, e in enumerate(elems)}
    table = [[0] * 8 for _ in range(8)]
    for i, (a, b) in enumerate(elems):
        for j, (c, d) in enumerate(elems):
            exp = (a + (c if b == 0 else -c) + 2 * b * d) % 4
            table[i][j] = idx[(exp, b ^ d)]
    return table, elems


def group_axioms(table, ident: int = 0):
    n = len(table)
    assoc = all(table[table[i][j]][k] == table[i][table[j][k]]
                for i in range(n) for j in range(n) for k in range(n))
    identity = all(table[ident][i] == i and table[i][ident] == i
                   for i in range(n))
    inverses = all(any(table[i][j] == ident and table[j][i] == ident
                       for j in range(n)) for i in range(n))
    return {"associative": bool(assoc), "identity": bool(identity),
            "inverses": bool(inverses), "ok": bool(assoc and identity and inverses)}


def group_tensor(table):
    n = len(table)
    ident = 0
    T = {}
    for a in range(n):
        for b in range(n):
            ab = table[a][b]
            for c in range(n):
                abc = table[ab][c]
                for d in range(n):
                    if table[abc][d] == ident:
                        T[(a, b, c, d)] = Fraction(1)
    return T, (n, n, n, n)


def pad_unit_one(T, dims):
    T2 = {key + (0,): Fraction(val) for key, val in T.items()}
    return T2, tuple(dims) + (1,)


def u3_tensor():
    T = {}
    for j in (1, 2):
        T[(0, j, j)] = Fraction(1)
        T[(j, 0, j)] = Fraction(1)
        T[(j, j, 0)] = Fraction(1)
    return T, (3, 3, 3)


# ---------------------------------------------------------------------------
# Graph invariants
# ---------------------------------------------------------------------------

def cut_sizes(edges, vertices):
    k = len(vertices)
    pos = {v: i for i, v in enumerate(vertices)}
    sizes = {}
    for mask in range(1, (1 << k) - 1):
        S = {vertices[i] for i in range(k) if (mask >> i) & 1}
        sizes[mask] = sum(1 for u, v in edges if (u in S) != (v in S))
    return sizes


def graph_is_bipartite(edges, vertices):
    k = len(vertices)
    pos = {v: i for i, v in enumerate(vertices)}
    for colors in itertools.product([0, 1], repeat=k):
        if all(colors[pos[u]] != colors[pos[v]] for u, v in edges):
            return True
    return False


GRAPH_CATALOG_EDGES = {
    "C3": [(0, 1), (1, 2), (2, 0)],
    "C4": [(0, 1), (1, 2), (2, 3), (3, 0)],
    "C5": [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)],
    "K4_complete": [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)],
    "P4_path": [(0, 1), (1, 2), (2, 3)],
    "K13_star": [(0, 1), (0, 2), (0, 3)],
}


def graph_catalog():
    out = {}
    for name, edges in GRAPH_CATALOG_EDGES.items():
        T, dims, verts, eds, inc = graph_tensor(edges, 2)
        masks = canonical_masks(len(dims))
        ranks = flattening_ranks(T, dims, masks)
        cuts = cut_sizes(eds, verts)
        formula_ok = True
        for mask, rk in zip(masks, ranks):
            # mask bit positions correspond to vertices sorted order
            if rk != 2 ** cuts[mask]:
                formula_ok = False
        mincut = min(cuts.values())
        maxcut = max(cuts.values())
        bip = graph_is_bipartite(eds, verts)
        entry = {
            "vertices": verts,
            "edges": [list(e) for e in eds],
            "dims": list(dims),
            "support": len(T),
            "canonical_masks": masks,
            "flattening_ranks": ranks,
            "cut_sizes": {str(k): v for k, v in sorted(cuts.items())},
            "mincut": mincut,
            "maxcut": maxcut,
            "bipartite": bool(bip),
            "cut_rank_formula_ok": bool(formula_ok),
            "Q_tilde": 2 ** mincut,
            "Q_tilde_formula": "2^mincut",
        }
        if bip:
            entry["R_tilde"] = 2 ** maxcut
            entry["R_tilde_formula"] = "2^maxcut"
            entry["R_tilde_exact"] = True
        elif name == "C3":
            entry["R_tilde"] = "2^omega"
            entry["R_tilde_formula"] = "2^omega(T(C3)) = 2^omega"
            entry["R_tilde_exact"] = False
        else:
            entry["R_tilde_lower"] = 2 ** maxcut
            entry["R_tilde_upper"] = len(T)
            entry["R_tilde_formula"] = "2^maxcut <= R~ <= support"
            entry["R_tilde_exact"] = False
        out[name] = entry
    return out


# ---------------------------------------------------------------------------
# Catalog profiles and flatness
# ---------------------------------------------------------------------------

def profile_report(T, dims, flat=True):
    masks = canonical_masks(len(dims))
    ranks = flattening_ranks(T, dims, masks)
    flats = []
    if flat:
        for mask in masks:
            flats.append(cut_flatness(T, dims, mask))
    bal = balanced_report(T, dims)
    return {
        "dims": list(dims),
        "support": len(T),
        "canonical_masks": masks,
        "flattening_ranks": ranks,
        "flatness": flats,
        "balanced": bal["balanced"],
        "balance_marginals": bal["marginals"],
    }


def dtype_str(dims):
    return "(" + ",".join(str(d) for d in dims) + ")"
