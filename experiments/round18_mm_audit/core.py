"""Independent exact core arithmetic for the Round-18 audit lane `round18_mm_audit`.

Everything here is written from scratch for auditing `round18_mm_connection`.
No floats, no randomness, no wall clock, no sibling or target imports.
All finite computations are exact over Q (fractions.Fraction) or GF(p).
"""

from __future__ import annotations

from fractions import Fraction
import itertools


def qstr(x) -> str:
    return str(Fraction(x))


# ---------------------------------------------------------------------------
# Tensors over Q (dicts key -> Fraction, dims tuple)
# ---------------------------------------------------------------------------

def clean(T):
    return {k: Fraction(v) for k, v in T.items() if Fraction(v) != 0}


def unit_tensor(r, k):
    return {tuple([i] * k): Fraction(1) for i in range(r)}, tuple([r] * k)


def matrix_mult(n):
    """M_n = sum |(i,j),(j,k),(k,i)> with labels 2i+j (n=2) / n*i+j."""
    T = {}
    for i in range(n):
        for j in range(n):
            for k in range(n):
                T[(n * i + j, n * j + k, n * k + i)] = Fraction(1)
    return T, (n * n, n * n, n * n)


def rect_matmul(n, m, p):
    T = {}
    for i in range(n):
        for j in range(m):
            for k in range(p):
                T[(i * m + j, j * p + k, k * n + i)] = Fraction(1)
    return T, (n * m, m * p, p * n)


def tensor_product(A, dA, B, dB):
    T = {}
    for ka, va in A.items():
        for kb, vb in B.items():
            key = tuple(ka[t] * dB[t] + kb[t] for t in range(len(dA)))
            T[key] = T.get(key, Fraction(0)) + va * vb
    return clean(T), tuple(dA[t] * dB[t] for t in range(len(dA)))


def graph_tensor(edges, n=2):
    """T_n(G): vertices sorted; incident edges ordered by edge index; base-n label."""
    vertices = sorted({v for e in edges for v in e})
    incidence = {v: [i for i, e in enumerate(edges) if v in e] for v in vertices}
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


def pad_unit(T, dims):
    return {k + (0,): Fraction(v) for k, v in T.items()}, tuple(dims) + (1,)


# ---------------------------------------------------------------------------
# Exact linear algebra over Q
# ---------------------------------------------------------------------------

def rank_q(rows):
    A = [[Fraction(x) for x in row] for row in rows]
    if not A:
        return 0
    n, m = len(A), len(A[0])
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
                Ai, Ar = A[i], A[r]
                A[i] = [Ai[j] - f * Ar[j] for j in range(m)]
        r += 1
        if r == n:
            break
    return r


def canonical_masks(k):
    full = (1 << k) - 1
    return [m for m in range(1, 1 << k) if (m & 1) and m != full]


def flatten(T, dims, mask):
    k = len(dims)
    left = [i for i in range(k) if (mask >> i) & 1]
    right = [i for i in range(k) if not ((mask >> i) & 1)]
    ml = 1
    for i in left:
        ml *= dims[i]
    mr = 1
    for i in right:
        mr *= dims[i]
    M = [[Fraction(0)] * mr for _ in range(ml)]
    for key, val in T.items():
        r = 0
        for i in left:
            r = r * dims[i] + key[i]
        c = 0
        for i in right:
            c = c * dims[i] + key[i]
        M[r][c] += Fraction(val)
    return M


def flattening_ranks(T, dims, masks=None):
    if masks is None:
        masks = canonical_masks(len(dims))
    return [rank_q(flatten(T, dims, m)) for m in masks]


def cut_flatness(T, dims, mask):
    """Exact flatness G^2 = lambda G of the Gram matrix of the flattening."""
    M = flatten(T, dims, mask)
    r = rank_q(M)
    if r == 0:
        return {"mask": mask, "rank": 0, "flat": True, "lambda": "0"}
    m, n = len(M), len(M[0])
    if m <= n:
        G = [[sum(M[a][c] * M[b][c] for c in range(n)) for b in range(m)] for a in range(m)]
    else:
        G = [[sum(M[c][a] * M[c][b] for c in range(m)) for b in range(n)] for a in range(n)]
    gs = len(G)
    tr = sum(G[i][i] for i in range(gs))
    lam = Fraction(tr, r)
    flat = all(
        sum(G[a][c] * G[c][b] for c in range(gs)) == lam * G[a][b]
        for a in range(gs) for b in range(gs)
    )
    return {"mask": mask, "rank": r, "flat": bool(flat), "lambda": qstr(lam)}


def balanced_marginals(T, dims):
    """One-party marginals of the coefficient tensor (not normalised)."""
    k = len(dims)
    out = {}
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
                for b in range(d):
                    va = vec.get(a, Fraction(0))
                    vb = vec.get(b, Fraction(0))
                    if va != 0 and vb != 0:
                        M[a][b] += va * vb
        scalar = M[0][0] if d else Fraction(0)
        is_scalar = all(
            M[a][b] == (scalar if a == b else Fraction(0))
            for a in range(d) for b in range(d)
        )
        ok = ok and is_scalar
        out[str(party)] = {
            "dim": d, "scalar": qstr(scalar), "scalar_identity": bool(is_scalar),
            "diagonal": [qstr(M[a][a]) for a in range(d)],
        }
    return {"balanced": bool(ok), "marginals": out}


def profile_report(T, dims):
    masks = canonical_masks(len(dims))
    ranks = flattening_ranks(T, dims, masks)
    flats = [cut_flatness(T, dims, m) for m in masks]
    return {
        "dims": list(dims), "support": len(T), "canonical_masks": masks,
        "flattening_ranks": ranks,
        "flatness": flats,
        "all_cuts_flat": all(f["flat"] is True for f in flats),
        "balanced": balanced_marginals(T, dims)["balanced"],
    }


# ---------------------------------------------------------------------------
# M_2 slice space (exact symbolic check)
# ---------------------------------------------------------------------------

SLICE_ROW_PERM = [0, 2, 1, 3]


def m2_slice_matrices():
    T, _ = matrix_mult(2)
    S = []
    for a in range(4):
        M = [[Fraction(0)] * 4 for _ in range(4)]
        for (aa, b, c), val in T.items():
            if aa == a:
                M[b][c] = Fraction(val)
        S.append(M)
    return S


def symbolic_slice_block_identity():
    """Verify the identity of matrices of linear forms:
    row-permuted S(c) equals blockdiag(N(c), N(c)), N = [[c0,c2],[c1,c3]].
    Each entry is represented as a coefficient 4-tuple in Q^4."""
    S = m2_slice_matrices()
    # linear form for entry (r,c) of S at index a has coefficient S[a][r][c]
    def lin(r, c):
        return tuple(S[a][r][c] for a in range(4))
    ok = True
    basis_report = []
    for i in range(4):          # new row index
        old_r = SLICE_ROW_PERM[i]
        for j in range(4):      # column index
            lhs = lin(old_r, j)
            # blockdiag(N,N): block = i//2, internal row = i%2
            blk = i // 2
            ir = i % 2
            if j // 2 != blk:
                rhs = (Fraction(0),) * 4
            else:
                jr = j % 2
                # N = [[c0,c2],[c1,c3]]: N[ir][jr]
                idx = {0: (0, 2), 1: (1, 3)}[ir][jr]
                rhs = tuple(Fraction(1) if a == idx else Fraction(0) for a in range(4))
            if lhs != rhs:
                ok = False
    # rank samples: slice matrices now contain fractions
    samples = [(1, 0, 0, 0), (0, 1, 0, 0), (1, 1, 1, 1), (1, 2, 3, 4),
               (2, -1, 3, 1), (1, 2, 2, 4), (0, 1, 1, 0)]
    samples_ok = True
    ranks_seen = set()
    for coeffs in samples:
        M = [[sum(Fraction(coeffs[t]) * S[t][r][c] for t in range(4))
              for c in range(4)] for r in range(4)]
        N = [[Fraction(coeffs[0]), Fraction(coeffs[2])],
             [Fraction(coeffs[1]), Fraction(coeffs[3])]]
        rkM, rkN = rank_q(M), rank_q(N)
        samples_ok = samples_ok and (rkM == 2 * rkN)
        ranks_seen.add(rkM)
    basis_ranks = [rank_q(S[a]) for a in range(4)]
    return {
        "symbolic_block_identity": bool(ok),
        "rank_formula_symbolic": "rank(S(c0,c1,c2,c3)) = 2*rank([[c0,c2],[c1,c3]])",
        "basis_slice_ranks": basis_ranks,
        "rank_formula_samples_ok": bool(samples_ok),
        "sample_ranks_seen": sorted(ranks_seen),
        "all_ranks_even": all(r % 2 == 0 for r in ranks_seen),
        "no_rank_one_in_slice_space": bool(
            ok and all(r != 1 for r in basis_ranks) and all(r % 2 == 0 for r in ranks_seen)
        ),
    }


# ---------------------------------------------------------------------------
# Box restrictions and exhaustive n=1 monomial box search
# ---------------------------------------------------------------------------

def box_restriction_certificate(T, dims, subsets):
    k = len(dims)
    if len(subsets) != k:
        return {"certified": False, "reason": "leg count"}
    sizes = [len(s) for s in subsets]
    if len(set(sizes)) != 1 or sizes[0] == 0:
        return {"certified": False, "reason": "unequal sizes"}
    r = sizes[0]
    for t in range(k):
        if len(set(subsets[t])) != r or any(x < 0 or x >= dims[t] for x in subsets[t]):
            return {"certified": False, "reason": "bad subset"}
    sets = [set(s) for s in subsets]
    inside = [key for key in T if all(key[t] in sets[t] for t in range(k))]
    if len(inside) != r:
        return {"certified": False, "reason": "inside count", "inside": len(inside)}
    for t in range(k):
        if sorted(key[t] for key in inside) != sorted(subsets[t]):
            return {"certified": False, "reason": "not matching"}
    if not all(Fraction(T[key]) != 0 for key in inside):
        return {"certified": False, "reason": "zero coefficient"}
    return {
        "certified": True, "r": r,
        "subsets": [list(s) for s in subsets],
        "terms": [list(key) for key in sorted(inside)],
    }


def explicit_box_restriction(T, dims, subsets):
    """Build coordinate-projection maps and contract the tensor exactly."""
    r = len(subsets[0])
    maps = []
    for t in range(len(dims)):
        A = [[Fraction(1) if j == subsets[t][i] else Fraction(0) for j in range(dims[t])]
             for i in range(r)]
        maps.append(A)
    out = {}
    for (a, b, c), val in T.items():
        for p in range(r):
            if maps[0][p][a] == 0:
                continue
            for q in range(r):
                if maps[1][q][b] == 0:
                    continue
                for s in range(r):
                    if maps[2][s][c] == 0:
                        continue
                    key = (p, q, s)
                    out[key] = out.get(key, Fraction(0)) + val
    return clean(out)


def monomial_box_search(T, dims, cap=20000):
    opts = []
    for d in dims:
        o = []
        for r in range(1, d + 1):
            for c in itertools.combinations(range(d), r):
                o.append(c)
        opts.append(o)
    best = 0
    best_count = 0
    checked = 0
    best_examples = []
    for fam in itertools.product(*opts):
        checked += 1
        if checked > cap:
            return {"exhaustive": False, "cap_hit": True, "checked": checked,
                    "best_r": best, "best_count": best_count}
        c = box_restriction_certificate(T, dims, fam)
        if c.get("certified"):
            r = c["r"]
            if r > best:
                best = r
                best_count = 1
                best_examples = [c["subsets"]]
            elif r == best:
                best_count += 1
                if len(best_examples) < 4:
                    best_examples.append(c["subsets"])
    return {"exhaustive": True, "cap_hit": False, "checked": checked,
            "best_r": best, "best_count": best_count,
            "example_size_best": best_examples}


# ---------------------------------------------------------------------------
# Strassen 7-term and rectangular factorization
# ---------------------------------------------------------------------------

STRASSEN_TERMS = [
    ([1, 0, 0, 1], [1, 0, 0, 1], [1, 0, 0, 1]),
    ([0, 0, 1, 1], [1, 0, 0, 0], [0, 1, 0, -1]),
    ([1, 0, 0, 0], [0, 1, 0, -1], [0, 0, 1, 1]),
    ([0, 0, 0, 1], [-1, 0, 1, 0], [1, 1, 0, 0]),
    ([1, 1, 0, 0], [0, 0, 0, 1], [-1, 0, 1, 0]),
    ([-1, 0, 1, 0], [1, 1, 0, 0], [0, 0, 0, 1]),
    ([0, 1, 0, -1], [0, 0, 1, 1], [1, 0, 0, 0]),
]


def strassen_tensor():
    T = {}
    for u, v, w in STRASSEN_TERMS:
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    val = Fraction(u[a]) * Fraction(v[b]) * Fraction(w[c])
                    if val != 0:
                        T[(a, b, c)] = T.get((a, b, c), Fraction(0)) + val
    return clean(T)


def rectangular_factorization():
    A, dA = rect_matmul(2, 1, 1)
    B, dB = rect_matmul(1, 2, 1)
    C, dC = rect_matmul(1, 1, 2)
    AB, dAB = tensor_product(A, dA, B, dB)
    P, dP = tensor_product(AB, dAB, C, dC)
    swap = {0: 0, 1: 2, 2: 1, 3: 3}
    Pswap = {(k[0], k[1], swap[k[2]]): v for k, v in P.items()}
    return {
        "factor_dims": [list(dA), list(dB), list(dC)],
        "factor_supports": [len(A), len(B), len(C)],
        "factor_profiles": [flattening_ranks(A, dA), flattening_ranks(B, dB),
                            flattening_ranks(C, dC)],
        "factor_min_dims": [min(dA), min(dB), min(dC)],
        "product_dims": list(dP), "product_support": len(P),
        "relabel_swap_party2": [swap[i] for i in range(4)],
        "equal_to_M2_after_party2_swap": bool(Pswap == matrix_mult(2)[0]),
    }


# ---------------------------------------------------------------------------
# Finite-field search for a <3>_3 <= M_2 restriction over GF(q)
# ---------------------------------------------------------------------------

M2_SUPPORT = [(0, 0, 0), (0, 1, 2), (1, 2, 0), (1, 3, 2),
              (2, 0, 1), (2, 1, 3), (3, 2, 1), (3, 3, 3)]


def _proj_points_gf(q):
    pts = []
    for x in itertools.product(range(q), repeat=4):
        for i in range(4):
            if x[i] % q:
                if x[i] % q == 1:
                    pts.append(x)
                break
    return pts


def kernel_reps_gf(q):
    """Projective representatives of 1-dim kernels in GF(q)^4."""
    return _proj_points_gf(q)


def annihilator_rows_gf(l, q):
    """Basis (3 rows) of {x in GF(q)^4 : l.x = 0}."""
    l = [x % q for x in l]
    piv = next(i for i in range(4) if l[i] % q)
    inv = pow(l[piv], q - 2, q) if q > 2 else 1
    rows = []
    for j in range(4):
        if j == piv:
            continue
        v = [0, 0, 0, 0]
        v[j] = 1
        v[piv] = (-l[j] * inv) % q
        rows.append(v)
    return rows


def _rank_gf(rows, q):
    A = [[x % q for x in row] for row in rows]
    if not A:
        return 0
    n, m = len(A), len(A[0])
    r = 0
    for c in range(m):
        piv = None
        for i in range(r, n):
            if A[i][c] % q:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        if q > 2:
            inv = pow(A[r][c], q - 2, q)
            A[r] = [(x * inv) % q for x in A[r]]
        for i in range(n):
            if i != r and A[i][c] % q:
                f = A[i][c]
                A[i] = [(A[i][j] - f * A[r][j]) % q for j in range(m)]
        r += 1
        if r == n:
            break
    return r


def _rank1_3x3_gf(M, q):
    for i in range(3):
        a = M[i]
        for j in range(i + 1, 3):
            b = M[j]
            if (a[0] * b[1] - a[1] * b[0]) % q:
                return False
            if (a[0] * b[2] - a[2] * b[0]) % q:
                return False
            if (a[1] * b[2] - a[2] * b[1]) % q:
                return False
    return True


_GF_PROJ3 = {}


def proj_points_gf3(q):
    if q not in _GF_PROJ3:
        pts = []
        for x in itertools.product(range(q), repeat=3):
            for i in range(3):
                if x[i] % q:
                    if x[i] % q == 1:
                        pts.append(x)
                    break
        _GF_PROJ3[q] = pts
    return _GF_PROJ3[q]


def _ff_tensor(A, B, C, q):
    T = [[[0] * 3 for _ in range(3)] for _ in range(3)]
    for a, b, c in M2_SUPPORT:
        va = [A[p][a] % q for p in range(3)]
        vb = [B[r][b] % q for r in range(3)]
        vc = [C[s][c] % q for s in range(3)]
        for p in range(3):
            if not va[p]:
                continue
            for r in range(3):
                if not vb[r]:
                    continue
                v = va[p] * vb[r]
                for s in range(3):
                    if vc[s]:
                        T[p][r][s] = (T[p][r][s] + v * vc[s]) % q
    return T


def _has_subrank3_gf(T, q):
    """Exact criterion on 3x3x3 tensors over GF(q):
    subrank 3 <=> concise (all three flattening ranks 3) and the 3-dim
    slice space is spanned by rank-one matrices (3 non-collinear rank-1 points)."""
    if _rank_gf([[T[p][r][s] for r in range(3) for s in range(3)] for p in range(3)], q) != 3:
        return False
    if _rank_gf([[T[p][r][s] for p in range(3) for s in range(3)] for r in range(3)], q) != 3:
        return False
    if _rank_gf([[T[p][r][s] for p in range(3) for r in range(3)] for s in range(3)], q) != 3:
        return False
    good = []
    for x0, x1, x2 in proj_points_gf3(q):
        M = [[(x0 * T[0][r][s] + x1 * T[1][r][s] + x2 * T[2][r][s]) % q
              for s in range(3)] for r in range(3)]
        if _rank1_3x3_gf(M, q):
            good.append((x0, x1, x2))
    ng = len(good)
    if ng < 3:
        return False
    for i in range(ng):
        for j in range(i + 1, ng):
            for k in range(j + 1, ng):
                a, b, c = good[i], good[j], good[k]
                det = (a[0] * (b[1] * c[2] - b[2] * c[1])
                       - a[1] * (b[0] * c[2] - b[2] * c[0])
                       + a[2] * (b[0] * c[1] - b[1] * c[0])) % q
                if det:
                    return True
    return False


def _build_P(A, B, q):
    P = [[[0] * 4 for _ in range(3)] for _ in range(3)]
    for a, b, c in M2_SUPPORT:
        for p in range(3):
            x = A[p][a] % q
            if not x:
                continue
            for r in range(3):
                y = B[r][b] % q
                if y:
                    P[p][r][c] = (P[p][r][c] + x * y) % q
    return P


def _T_from_PC(P, C, q):
    T = [[[0] * 3 for _ in range(3)] for _ in range(3)]
    for p in range(3):
        Pp = P[p]
        for r in range(3):
            row = Pp[r]
            for s in range(3):
                cs = C[s]
                T[p][r][s] = (row[0] * cs[0] + row[1] * cs[1]
                              + row[2] * cs[2] + row[3] * cs[3]) % q
    return T


def ff_search(q, full=True):
    """Enumerate rank-3 A,B,C up to left GL_3 (kernel-line reps) over GF(q).

    Row space of a rank-3 3x4 matrix A is l^perp for a unique projective
    kernel line l in GF(q)^4.  full=False fixes l_A to one representative of
    each of the two rank orbits of the GL_2 x GL_2 local symmetry group of M_2
    (rank 1 and rank 2), justified by symmetry_generators_certificate() and
    two_orbit_certificate(q).
    """
    lines = kernel_reps_gf(q)
    bases = [annihilator_rows_gf(l, q) for l in lines]
    if full:
        A_starts = bases
    else:
        reps = []
        for l in lines:
            M = [[l[0], l[1]], [l[2], l[3]]]
            det = (M[0][0] * M[1][1] - M[0][1] * M[1][0]) % q
            rank = 2 if det % q else 1
            reps.append(rank)
        # canonical kernel reps: (1,0,0,0) rank 1 and (1,0,0,1) rank 2
        A_starts = [annihilator_rows_gf((1, 0, 0, 0), q),
                    annihilator_rows_gf((1, 0, 0, 1), q)]
    tested = 0
    hits = 0
    for A in A_starts:
        for B in bases:
            P = _build_P(A, B, q)
            for C in bases:
                tested += 1
                T = _T_from_PC(P, C, q)
                if _has_subrank3_gf(T, q):
                    hits += 1
    return {
        "field": "GF(%d)" % q,
        "mode": "full" if full else "symmetry_reduced",
        "kernel_lines": len(lines),
        "A_starts": len(A_starts),
        "triples_tested": tested,
        "hits_subrank3": hits,
        "exhaustive_over_reduced_space": bool(True),
    }


# ---------------------------------------------------------------------------
# Symmetry certificate over Q and two-orbit certificate over GF(q)
# ---------------------------------------------------------------------------

def _gl2_q(q):
    out = []
    for a, b, c, d in itertools.product(range(q), repeat=4):
        if (a * d - b * c) % q:
            out.append(((a, b), (c, d)))
    return out


def _mm2(X, Y, q):
    return (((X[0][0] * Y[0][0] + X[0][1] * Y[1][0]) % q,
             (X[0][0] * Y[0][1] + X[0][1] * Y[1][1]) % q),
            ((X[1][0] * Y[0][0] + X[1][1] * Y[1][0]) % q,
             (X[1][0] * Y[0][1] + X[1][1] * Y[1][1]) % q))


def _inv2_q(M, q):
    det = (M[0][0] * M[1][1] - M[0][1] * M[1][0]) % q
    inv = pow(det, q - 2, q) if q > 2 else 1
    return (((M[1][1] * inv) % q, (-M[0][1] * inv) % q),
            ((-M[1][0] * inv) % q, (M[0][0] * inv) % q))


def _mat_to_basis_matrix(M):
    """4x4 matrix acting on coordinates (labels 2i+j) by X -> M_left X M_right."""
    raise NotImplementedError


def _left_right_matrix(P, Q):
    """4x4 matrix of the linear map X -> P X Q on M_2 in basis label 2i+j."""
    M = [[Fraction(0)] * 4 for _ in range(4)]
    for j in range(2):
        for i in range(2):
            col = 2 * i + j
            # X = E_ij ; P E_ij Q
            for a in range(2):
                for b in range(2):
                    # (P E_ij Q)_{a,b} = P_{a,i} Q_{j,b}
                    row = 2 * a + b
                    M[row][col] = Fraction(P[a][i] * Q[j][b])
    return M


def _apply_three(L1, L2, L3, T):
    """Apply local linear maps L1,L2,L3 (4x4) on the three parties."""
    out = {}
    for (a, b, c), val in T.items():
        for i in range(4):
            if L1[i][a] == 0:
                continue
            for j in range(4):
                if L2[j][b] == 0:
                    continue
                for k in range(4):
                    if L3[k][c] == 0:
                        continue
                    key = (i, j, k)
                    out[key] = out.get(key, Fraction(0)) + val * L1[i][a] * L2[j][b] * L3[k][c]
    return clean(out)


def symmetry_generators_certificate():
    """Verify (g1 tensor g2 tensor g3) M_2 = M_2 for explicit invertible
    local symmetries g1(X)=P X Q, g2(Y)=Q^{-1} Y R, g3(Z)=R^{-1} P^{-1}."""
    M2, _ = matrix_mult(2)
    mats = [
        ([[1, 0], [0, 1]], [[0, 1], [1, 0]], [[1, 1], [0, 1]]),
        ([[1, 0], [0, 2]], [[2, 0], [0, 1]], [[1, 0], [1, 1]]),
        ([[0, 1], [1, 1]], [[1, 2], [0, 1]], [[2, 1], [1, 0]]),
        ([[1, 1], [1, 0]], [[0, 1], [2, 1]], [[1, 0], [0, 1]]),
    ]
    ok = True
    for P, Q, R in mats:
        def inv2(A):
            a, b = Fraction(A[0][0]), Fraction(A[0][1])
            c, d = Fraction(A[1][0]), Fraction(A[1][1])
            det = a * d - b * c
            return [[d / det, -b / det], [-c / det, a / det]]
        Qi = inv2(Q)
        Pi = inv2(P)
        Ri = inv2(R)
        L1 = _left_right_matrix(P, Q)
        L2 = _left_right_matrix(Qi, R)
        L3 = _left_right_matrix(Ri, Pi)
        T = _apply_three(L1, L2, L3, M2)
        if T != M2:
            ok = False
    # rank preservation of every left-right map used above
    rank_ok = True
    for P, Q in [([[1, 0], [0, 2]], [[2, 0], [0, 1]]),
                 ([[1, 1], [1, 0]], [[0, 1], [2, 1]])]:
        L = _left_right_matrix(P, Q)
        # action on a rank-1 and a rank-2 basis matrix
        for X in [([[1, 0], [0, 0]]), ([[1, 0], [0, 1]])]:
            rk_in = 1 if X[0][1] == 0 and X[1][0] == 0 and (X[0][0] == 0 or X[1][1] == 0) else 2
            # map X -> P X Q and compute rank over Q
            Y = [[sum(P[a][c] * X[c][d] * Q[d][b] for c in range(2) for d in range(2))
                  for b in range(2)] for a in range(2)]
            det = Y[0][0] * Y[1][1] - Y[0][1] * Y[1][0]
            rk_out = 2 if det != 0 else 1
            if rk_out != rk_in:
                rank_ok = False
    return {"symmetry_identity_holds": bool(ok), "generators_checked": len(mats),
            "left_right_rank_preserved": bool(rank_ok)}


def two_orbit_certificate(q):
    """Constructively verify that GL_2(q) x GL_2(q) (left-right multiplication)
    has exactly two orbits on nonzero projective 2x2 matrices: rank 1 and rank 2.
    For every projective vector l in GF(q)^4 we find invertible P,Q with
    P M_l Q equal to E_00 (rank 1) or I_2 (rank 2)."""
    lines = kernel_reps_gf(q)
    all_ok = True
    rank1 = 0
    rank2 = 0
    e00 = ((1 % q, 0), (0, 0))
    ident = ((1 % q, 0), (0, 1 % q))
    for l in lines:
        M = ((l[0] % q, l[1] % q), (l[2] % q, l[3] % q))
        det = (M[0][0] * M[1][1] - M[0][1] * M[1][0]) % q
        if det:
            rank2 += 1
            P = _inv2_q(M, q)
            Q = ident
            if _mm2(_mm2(P, M, q), Q, q) != ident:
                all_ok = False
        else:
            rank1 += 1
            # factor M = u v^T
            u = None
            for j in range(2):
                cand = (M[0][j], M[1][j])
                if cand[0] or cand[1]:
                    u = cand
                    break
            if u is None:
                all_ok = False
                continue
            if u[0]:
                invu = pow(u[0], q - 2, q) if q > 2 else 1
                v = ((M[0][0] * invu) % q, (M[0][1] * invu) % q)
            else:
                invu = pow(u[1], q - 2, q) if q > 2 else 1
                v = ((M[1][0] * invu) % q, (M[1][1] * invu) % q)
            if ((u[0] * v[0]) % q, (u[0] * v[1]) % q) != (M[0][0], M[0][1]) or \
               ((u[1] * v[0]) % q, (u[1] * v[1]) % q) != (M[1][0], M[1][1]):
                all_ok = False
                continue
            # P with P u = e_0 : P = inverse([u, w] columns)
            w = (0, 1) if u[0] else (1, 0)
            Bm = ((u[0], w[0]), (u[1], w[1]))
            P = _inv2_q(Bm, q)
            # Q with v^T Q = e_0^T : Q^T = inverse([v, w2] columns); Q = transpose
            w2 = (0, 1) if v[0] else (1, 0)
            Bv = ((v[0], w2[0]), (v[1], w2[1]))
            Qt = _inv2_q(Bv, q)
            Q = ((Qt[0][0], Qt[1][0]), (Qt[0][1], Qt[1][1]))
            Y = _mm2(_mm2(P, M, q), Q, q)
            if Y != e00:
                all_ok = False
    return {
        "field": "GF(%d)" % q,
        "projective_lines": len(lines),
        "rank1_count": rank1,
        "rank2_count": rank2,
        "expected_rank1": (q + 1) * (q + 1),
        "expected_rank2": q * (q * q - 1),
        "counts_match": bool(rank1 == (q + 1) * (q + 1) and rank2 == q * (q * q - 1)),
        "two_orbit_transitivity_constructive": bool(all_ok),
    }


# ---------------------------------------------------------------------------
# Catalog tensors
# ---------------------------------------------------------------------------

def prior_K4_label_tensor():
    T = {}
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                for l in (0, 1):
                    T[(2 * i + j, 2 * j + k, 2 * k + l, 2 * l + i)] = Fraction(1)
    return T, (4, 4, 4, 4)


def oa_tensor(sign_minus):
    gmul = [[0, 0, 0, 0], [0, 1, 2, 3], [0, 2, 3, 1], [0, 3, 1, 2]]
    T = {}
    for i in range(4):
        for j in range(4):
            T[(i, j, i ^ j, i ^ gmul[2][j])] = Fraction(1)
    if sign_minus:
        T[(0, 0, 0, 0)] = Fraction(-1)
    return T, (4, 4, 4, 4)


def twisted_tensor(kind):
    T = {}
    for a in range(4):
        for b in range(4):
            c = a ^ b
            val = Fraction(1)
            if kind == "pauli":
                a1, a2 = divmod(a, 2)
                b1, b2 = divmod(b, 2)
                if (a1 * b2) % 2:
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
    return table


def group_q8():
    elems = [(a, b) for b in (0, 1) for a in range(4)]
    idx = {e: i for i, e in enumerate(elems)}
    table = [[0] * 8 for _ in range(8)]
    for i, (a, b) in enumerate(elems):
        for j, (c, d) in enumerate(elems):
            exp = (a + (c if b == 0 else -c) + 2 * b * d) % 4
            table[i][j] = idx[(exp, b ^ d)]
    return table


def group_axioms(table):
    n = len(table)
    assoc = all(table[table[i][j]][k] == table[i][table[j][k]]
                for i in range(n) for j in range(n) for k in range(n))
    ident = all(table[0][i] == i and table[i][0] == i for i in range(n))
    invs = all(any(table[i][j] == 0 and table[j][i] == 0 for j in range(n))
               for i in range(n))
    return {"associative": bool(assoc), "identity": bool(ident),
            "inverses": bool(invs), "ok": bool(assoc and ident and invs)}


def group_tensor(table):
    n = len(table)
    T = {}
    for a in range(n):
        for b in range(n):
            ab = table[a][b]
            for c in range(n):
                abc = table[ab][c]
                for d in range(n):
                    if table[abc][d] == 0:
                        T[(a, b, c, d)] = Fraction(1)
    return T, (n, n, n, n)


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

GRAPH_CATALOG_EDGES = {
    "C3": [(0, 1), (1, 2), (2, 0)],
    "C4": [(0, 1), (1, 2), (2, 3), (3, 0)],
    "C5": [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)],
    "K4_complete": [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)],
    "P4_path": [(0, 1), (1, 2), (2, 3)],
    "K13_star": [(0, 1), (0, 2), (0, 3)],
}


def cut_sizes(edges, vertices):
    k = len(vertices)
    pos = {v: i for i, v in enumerate(vertices)}
    out = {}
    for mask in range(1, (1 << k) - 1):
        S = {vertices[i] for i in range(k) if (mask >> i) & 1}
        out[mask] = sum(1 for u, v in edges if (u in S) != (v in S))
    return out


def graph_is_bipartite(edges, vertices):
    k = len(vertices)
    pos = {v: i for i, v in enumerate(vertices)}
    for colors in itertools.product([0, 1], repeat=k):
        if all(colors[pos[u]] != colors[pos[v]] for u, v in edges):
            return True
    return False


def graph_catalog():
    out = {}
    for name, edges in GRAPH_CATALOG_EDGES.items():
        T, dims, verts, eds, inc = graph_tensor(edges, 2)
        masks = canonical_masks(len(dims))
        ranks = flattening_ranks(T, dims, masks)
        cuts = cut_sizes(eds, verts)
        formula_ok = all(rk == 2 ** cuts[m] for m, rk in zip(masks, ranks))
        mincut = min(cuts.values())
        maxcut = max(cuts.values())
        bip = graph_is_bipartite(eds, verts)
        entry = {
            "vertices": verts, "edges": [list(e) for e in eds],
            "dims": list(dims), "support": len(T),
            "canonical_masks": masks, "flattening_ranks": ranks,
            "cut_sizes": {str(k): v for k, v in sorted(cuts.items())},
            "mincut": mincut, "maxcut": maxcut, "bipartite": bool(bip),
            "cut_rank_formula_ok": bool(formula_ok),
            "Q_tilde": 2 ** mincut,
        }
        if bip:
            entry["R_tilde"] = 2 ** maxcut
            entry["R_tilde_exact"] = True
        elif name == "C3":
            entry["R_tilde"] = "2^omega"
            entry["R_tilde_exact"] = False
        else:
            entry["R_tilde_lower"] = 2 ** maxcut
            entry["R_tilde_upper"] = len(T)
            entry["R_tilde_exact"] = False
        out[name] = entry
    return out


# ---------------------------------------------------------------------------
# Exact rational certificates for omega / separation arithmetic
# ---------------------------------------------------------------------------

W_OMEGA_UPPER_INPUT = (2371552, 1000000)   # VVWXZ24: omega <= 2.371552
W_OMEGA_2026_OPEQ = (9, 4)                 # VZ26 cites [Ope26]: omega <= 9/4


def omega_certificates():
    num, den = W_OMEGA_UPPER_INPUT
    up = Fraction(num, den)
    n9, d9 = W_OMEGA_2026_OPEQ
    ope = Fraction(n9, d9)
    return {
        "omega_upper_input": "%d/%d" % (num, den),
        "omega_upper_simplified": qstr(up),
        "exact_decimal_matches": bool(up == Fraction("2.371552")),
        "upper_lt_3": bool(num < 3 * den),
        "upper_gt_2": bool(num > 2 * den),
        "omega_lower": "2",
        "lower_le_upper": bool(Fraction(2) <= up),
        "two_pow_omega_ge_4": bool(Fraction(2) <= up),
        "two_pow_omega_lt_8": bool(num < 3 * den),
        "omega_2026_ope26_upper": "%d/%d" % (n9, d9),
        "ope26_lt_vvwxz": bool(n9 * den < num * d9),
        "ope26_gt_2": bool(n9 > 2 * d9),
        "ope26_lt_3": bool(n9 < 3 * d9),
        "two_pow_omega_lt_8_with_ope26": bool(n9 < 3 * d9),
        "note": "2371552<3000000 certifies 2^(2371552/1000000)<8 by monotonicity; "
                "VZ26 reports the later 2026 bound omega<=9/4 [Ope26]; both keep 2^omega<8",
    }


def separation_arithmetic():
    """Exact rational facts used by the decoupling ledger."""
    w3_cube = Fraction(27, 4)
    return {
        "Q_Delta4": 4,
        "Q_M2": 2,
        "Q_gap": bool(4 > 2),
        "R_Delta4": 4,
        "R_M2": 7,
        "R_gap": bool(4 < 7),
        "border_Delta4": 4,
        "border_M2": 7,
        "border_gap": bool(4 < 7),
        "Y3_R_tilde": 3,
        "Y3_disjoint_M2": bool(3 < 4),
        "W3_Q_tilde_cube": qstr(w3_cube),
        "W3_Q_tilde_cube_lt_8": bool(w3_cube < 8),
        "W3_disjoint_M2": bool(w3_cube < 8 and 2 < 4),
        "GP8_e_each_pair": "2/3",
        "GP8_perimeter_sum": "2",
        "GP8_perimeter_identity": bool(Fraction(2, 3) + Fraction(2, 3) + Fraction(2, 3) == 2),
        "classK_uniform_quantum_value_M2": 4,
        "classK_uniform_quantum_value_Delta4": 4,
        "classK_uniform_average_log2": "2",
        "R_tilde_K4": 16,
        "R_tilde_M2_lt_R_tilde_K4": bool(Fraction(2) ** 3 == 8 and Fraction(8) < 16),
    }


def nonmultiplicativity_arithmetic():
    return {
        "Q_M2": 2, "Q_factor_product": 1, "Q_fails_multiplicativity": bool(2 > 1),
        "Q_tilde_M2": 4, "Q_tilde_factor_product": 1,
        "Q_tilde_fails_multiplicativity": bool(4 > 1),
        "R_M2": 7, "R_factor_product": 8,
        "R_fails_multiplicativity": bool(7 < 8),
        "R_tilde_M2": "2^omega", "R_tilde_factor_product": 8,
        "R_tilde_fails_multiplicativity": bool(Fraction(2371552, 1000000) < 3),
    }
