"""Exact core for the Round-18 lane ``round18_spectral_no_go3``.

All arithmetic is exact: Python ``int`` and ``fractions.Fraction`` over Q.
No floating point, randomness, wall clock, third-party library, or sibling-lane
import is used.  Bounded searches carry declared caps and certify finite facts
only.  Committed sibling lanes are never imported or edited.
"""

from __future__ import annotations

from fractions import Fraction as F
from itertools import combinations, permutations, product


# ---------------------------------------------------------------------------
# exact linear algebra over Q
# ---------------------------------------------------------------------------

def rank(rows, ncols=None):
    """Exact rank over Q by Gaussian elimination on a copy of ``rows``."""
    A = [[F(x) for x in r] for r in rows]
    m = len(A)
    if ncols is None:
        ncols = len(A[0]) if m else 0
    r = 0
    c = 0
    while r < m and c < ncols:
        piv = None
        for i in range(r, m):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            c += 1
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]
        for i in range(m):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [A[i][j] - f * A[r][j] for j in range(ncols)]
        r += 1
        c += 1
    return r


def nullspace_dim(rows, ncols):
    """Dimension of the right nullspace of the exact rational matrix ``rows``."""
    A = [[F(x) for x in r] for r in rows]
    m = len(A)
    pivots = []
    r = 0
    c = 0
    while r < m and c < ncols:
        piv = None
        for i in range(r, m):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            c += 1
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]
        for i in range(m):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [A[i][j] - f * A[r][j] for j in range(ncols)]
        pivots.append(c)
        r += 1
        c += 1
    return ncols - len(pivots)


def nullspace_basis(rows, ncols):
    """Exact basis (list of Fraction vectors) of the right nullspace."""
    A = [[F(x) for x in r] for r in rows]
    m = len(A)
    pivots = []
    r = 0
    c = 0
    while r < m and c < ncols:
        piv = None
        for i in range(r, m):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            c += 1
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]
        for i in range(m):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [A[i][j] - f * A[r][j] for j in range(ncols)]
        pivots.append(c)
        r += 1
        c += 1
    free = [j for j in range(ncols) if j not in pivots]
    basis = []
    for fj in free:
        v = [F(0)] * ncols
        v[fj] = F(1)
        for row_i, pcol in enumerate(pivots):
            v[pcol] = -A[row_i][fj]
        basis.append(v)
    return basis


# ---------------------------------------------------------------------------
# exact tensors and profiles
# ---------------------------------------------------------------------------

def unit_tensor(k, r):
    """Unit tensor <r>_k = sum_{j<r} e_j^{(x)k} in local dimensions r."""
    return {(j,) * k: F(1) for j in range(r)}


def direct_sum_units(k, r, s):
    """Embedded <r>_k (+) <s>_k = <r+s>_k in local dimension r+s."""
    return unit_tensor(k, r + s)


def kron_units(k, r, s):
    """Correct Kronecker product grouping the i-th legs: <r>_k (x) <s>_k.

    The product basis element is indexed by ``(i,j)`` in row-major order
    ``index = i*s + j``; this is the corrected legwise Kronecker indexing.
    """
    out = {}
    for i in range(r):
        for j in range(s):
            key = (i * s + j,) * k
            out[key] = out.get(key, F(0)) + F(1)
    return out


def kron_tensors(dims_a, terms_a, dims_b, terms_b):
    """Kronecker product grouping leg i of A with leg i of B.

    Basis index on leg i is ``a_i * dims_b[i] + b_i``.
    """
    out = {}
    for ta, va in terms_a.items():
        for tb, vb in terms_b.items():
            key = tuple(ta[i] * dims_b[i] + tb[i] for i in range(len(dims_a)))
            out[key] = out.get(key, F(0)) + va * vb
    return {k: v for k, v in out.items() if v != 0}


def scaling_filter(terms, dims, scales):
    """Apply diagonal filters diag(scales[i]) to each party."""
    out = {}
    for tup, val in terms.items():
        s = F(1)
        for i, x in enumerate(tup):
            s *= scales[i][x]
        if s != 0:
            out[tup] = val * s
    return out


def _cut_side(dims, mask):
    n = len(dims)
    A = [i for i in range(n) if (mask >> i) & 1]
    B = [i for i in range(n) if not ((mask >> i) & 1)]
    dimA = 1
    dimB = 1
    for i in A:
        dimA *= dims[i]
    for i in B:
        dimB *= dims[i]
    if dimA <= dimB:
        return A, B
    return B, A


def gram_on_smaller_side(terms, dims, mask):
    """Exact reduced Gram matrix on the smaller side of canonical cut ``mask``.

    Basis indices are the observed side tuples; the Gram between side tuples is
    computed in the rest basis.  Zero rows are omitted (they do not affect rank
    or nonzero spectrum).  Returns (side, matrix).
    """
    side, other = _cut_side(dims, mask)
    idx = {}
    by_rest = {}
    for tup, val in sorted(terms.items()):
        if val == 0:
            continue
        key = tuple(tup[i] for i in side)
        if key not in idx:
            idx[key] = len(idx)
        r = idx[key]
        okey = tuple(tup[i] for i in other)
        by_rest.setdefault(okey, []).append((r, val))
    m = len(idx)
    G = [[F(0)] * m for _ in range(m)]
    for okey in sorted(by_rest):
        entries = by_rest[okey]
        # aggregate duplicate side rows for the same rest key
        agg = {}
        for r, val in entries:
            agg[r] = agg.get(r, F(0)) + val
        items = sorted(agg.items())
        for (r1, v1) in items:
            for (r2, v2) in items:
                G[r1][r2] += v1 * v2
    return side, G


def spectrum_diagonal_or_flat(G):
    """Exact normalized nonzero spectrum when G is diagonal or flat.

    Returns (kind, normalized_nonzero_spectrum_sorted).  For a non-diagonal,
    non-flat Gram the exact dense charpoly is deliberately not computed and
    the kind is ``"unresolved"``; no numerical estimation is ever used.
    """
    m = len(G)
    if m == 0:
        return "empty", []
    tr = sum(G[i][i] for i in range(m))
    if tr == 0:
        return "zero", []
    isdiag = True
    for i in range(m):
        for j in range(m):
            if i != j and G[i][j] != 0:
                isdiag = False
                break
        if not isdiag:
            break
    if isdiag:
        vals = [G[i][i] for i in range(m) if G[i][i] != 0]
        s = sum(vals)
        return "diag", sorted([x / s for x in vals], reverse=True)
    r = rank(G, m)
    flat = True
    for i in range(m):
        for j in range(m):
            v = F(0)
            for k in range(m):
                v += G[i][k] * G[k][j]
            if v != (tr / r) * G[i][j]:
                flat = False
                break
        if not flat:
            break
    if flat:
        return "flat", [F(1, r)] * r
    return "unresolved", []


def profile(terms, dims, masks):
    """Full labelled profile on canonical masks."""
    out = []
    for mask in masks:
        _, G = gram_on_smaller_side(terms, dims, mask)
        kind, spec = spectrum_diagonal_or_flat(G)
        out.append({
            "mask": mask,
            "kind": kind,
            "rank": len(spec),
            "spectrum": spec,
            "flat": kind in ("flat", "diag") and (not spec or spec[0] == F(1, len(spec))),
        })
    return out


def profile_ranks(prof):
    return [p["rank"] for p in prof]


def profile_specs(prof):
    return [p["spectrum"] for p in prof]


def profiles_equal(p, q):
    return (
        len(p) == len(q)
        and all(
            a["mask"] == b["mask"]
            and a["rank"] == b["rank"]
            and a["spectrum"] == b["spectrum"]
            for a, b in zip(p, q)
        )
    )


def concise_and_connected(terms, dims):
    """Concise: singleton flattening rank equals local dim; connected: all
    proper nonempty cut flattening ranks > 1."""
    n = len(dims)
    singleton_ok = True
    for i in range(n):
        mask = full_mask_except(n, i)
        _, G = gram_on_smaller_side(terms, dims, mask)
        r = rank(G, len(G))
        if r != dims[i]:
            singleton_ok = False
            break
    connected = True
    for mask in range(1, (1 << n) - 1):
        _, G = gram_on_smaller_side(terms, dims, mask)
        if rank(G, len(G)) <= 1:
            connected = False
            break
    return singleton_ok, connected


def full_mask_except(n, i):
    """Singleton cut whose smaller/party-i side is party i."""
    # mask containing party i and excluding full; for i=0 use 1; for i>0 use
    # complement of (1<<i), which contains party i? No: use full ^ (1<<i)
    # (contains all except i, still identifies party i flattening).
    if i == 0:
        return 1
    return ((1 << n) - 1) ^ (1 << i)


# ---------------------------------------------------------------------------
# group / cocycle tensors (4-party duplicated/inverse output)
# ---------------------------------------------------------------------------

def xor_group(r):
    d = 1 << r
    return d, [[a ^ b for b in range(d)] for a in range(d)]


def cyclic_group(d):
    return d, [[(a + b) % d for b in range(d)] for a in range(d)]


def is_cocycle(table, alpha):
    d = len(table)
    for a in range(d):
        for b in range(d):
            for c in range(d):
                if alpha[a][b] * alpha[table[a][b]][c] != alpha[b][c] * alpha[a][table[b][c]]:
                    return False
    return all(alpha[0][b] == 1 and alpha[a][0] == 1 for a in range(d) for b in range(d))


def cocycle_trivial(d):
    return [[1 for _ in range(d)] for _ in range(d)]


def cocycle_bilinear(r, entries):
    """alpha(a,b) = (-1)^{sum entries[k] * bit_k(a) * bit_l(b)} with declared pairs."""
    d = 1 << r
    A = [[1] * d for _ in range(d)]
    for a in range(d):
        for b in range(d):
            e = 0
            for (i, j) in entries:
                e += ((a >> i) & 1) * ((b >> j) & 1)
            A[a][b] = -1 if (e & 1) else 1
    return A


def group_tensor_4party(table, alpha, inverse_output=True):
    """T_{G,alpha} = sum_{a,b} alpha(a,b) |a,b,ab,(ab)^{-1}>.

    For groups of exponent 2 the inverse is the identity; the label is still
    kept explicitly as a local relabelling of party 3 (bijective on G).
    """
    d = len(table)
    inv = [None] * d
    for a in range(d):
        for b in range(d):
            if table[a][b] == 0:
                inv[a] = b
                break
    terms = {}
    for a in range(d):
        for b in range(d):
            c = table[a][b]
            d3 = inv[c] if inverse_output else c
            key = (a, b, c, d3)
            terms[key] = terms.get(key, F(0)) + F(alpha[a][b])
    return terms


def group_records():
    """Declared small four-party group/cocycle records (d <= 8)."""
    recs = {}
    d4, tab4 = xor_group(2)
    recs["T_F2_2_triv"] = {
        "group": "F2_2", "d": 4, "table": tab4,
        "cocycle": "trivial", "alpha": cocycle_trivial(4),
    }
    recs["T_F2_2_pauli"] = {
        "group": "F2_2", "d": 4, "table": tab4,
        "cocycle": "a0*b1", "alpha": cocycle_bilinear(2, [(0, 1)]),
    }
    recs["T_F2_2_alt"] = {
        "group": "F2_2", "d": 4, "table": tab4,
        "cocycle": "a0*b1+a1*b0", "alpha": cocycle_bilinear(2, [(0, 1), (1, 0)]),
    }
    d8, tab8 = xor_group(3)
    recs["T_F2_3_triv"] = {
        "group": "F2_3", "d": 8, "table": tab8,
        "cocycle": "trivial", "alpha": cocycle_trivial(8),
    }
    recs["T_F2_3_k1"] = {
        "group": "F2_3", "d": 8, "table": tab8,
        "cocycle": "a0*b1", "alpha": cocycle_bilinear(3, [(0, 1)]),
    }
    d4c, tab4c = cyclic_group(4)
    recs["T_C4_triv"] = {
        "group": "C4", "d": 4, "table": tab4c,
        "cocycle": "trivial", "alpha": cocycle_trivial(4),
    }
    for rec in recs.values():
        rec["terms"] = group_tensor_4party(rec["table"], rec["alpha"])
        rec["dims"] = (rec["d"],) * 4
        rec["cocycle_valid"] = is_cocycle(rec["table"], rec["alpha"])
    return recs


def apply_local_map(terms, dims, party, A):
    """Exact local linear map A (list of rows) applied to one party."""
    out = {}
    for tup, val in sorted(terms.items()):
        for i in range(len(A)):
            c = A[i][tup[party]]
            if c:
                k = list(tup)
                k[party] = i
                k = tuple(k)
                out[k] = out.get(k, F(0)) + val * F(c)
    return {k: v for k, v in out.items() if v != 0}


def lp_cycle_histogram(table):
    """Exact cycle-length multiplicity histogram for the LP invariant on
    T_{G,alpha}: unordered pairs {g,h} grouped by order(h^{-1}g)."""
    d = len(table)
    inv = [None] * d
    for a in range(d):
        for b in range(d):
            if table[a][b] == 0:
                inv[a] = b
                break

    def order(k):
        cur = k
        o = 1
        while cur != 0:
            cur = table[cur][k]
            o += 1
        return o

    hist = {}
    for g in range(d):
        for h in range(g + 1, d):
            k = table[inv[h]][g]
            o = order(k)
            hist[o] = hist.get(o, 0) + 1
    return sorted(hist.items())


def diagonal_filter_family(d, kind="two_levels"):
    """Deterministic rational diagonal filters (entrywise positive)."""
    filters = [[F(1)] * d]
    if kind == "two_levels" and d <= 4:
        for pos in range(d):
            v = [F(1)] * d
            v[pos] = F(2)
            filters.append(v)
        v = [F(1)] * d
        for pos in range(0, d, 2):
            v[pos] = F(2)
        filters.append(v)
    else:
        v = [F(1)] * d
        v[0] = F(2)
        filters.append(v)
    return filters


def diagonal_filter_grid_profiles(rec, masks):
    """Exact profiles over the declared diagonal-filter product grid."""
    d = rec["d"]
    fam = diagonal_filter_family(d, "two_levels")
    out = []
    for combo in product(range(len(fam)), repeat=4):
        scales = [fam[i] for i in combo]
        T = scaling_filter(rec["terms"], rec["dims"], scales)
        prof = profile(T, rec["dims"], masks)
        out.append((combo, prof))
    return out


# ---------------------------------------------------------------------------
# 1PS / top-weight selection (coordinate restriction) oracle
# ---------------------------------------------------------------------------

def top_weight_tensor(terms, dims, weight_vectors):
    """Top-weight sub-tensor: keep terms maximising sum_i w_i[t_i]."""
    if not terms:
        return {}
    scored = []
    for tup, val in sorted(terms.items()):
        sc = sum(weight_vectors[i][tup[i]] for i in range(len(dims)))
        scored.append((sc, tup, val))
    W = max(s for s, _, _ in scored)
    return {tup: val for sc, tup, val in scored if sc == W}


def subset_weight_vector(d, subset):
    """Integer weight vector equal to 1 on ``subset`` and 0 outside."""
    v = [0] * d
    for i in subset:
        v[i] = 1
    return v


def top_weight_profile(terms, dims, masks, subsets):
    """Profile of the top-weight sub-tensor selecting coordinate box subsets."""
    wv = [subset_weight_vector(dims[i], subsets[i]) for i in range(len(dims))]
    T = top_weight_tensor(terms, dims, wv)
    return profile(T, dims, masks)


# ---------------------------------------------------------------------------
# operator / matrix-space invariants
# ---------------------------------------------------------------------------

def slice_space(terms, dims, row, col, fixed):
    """Basis of slice matrices M_f[i][j] = T[...i...j...fixed...]."""
    row = tuple(row)
    col = tuple(col)
    fixed = tuple(fixed)
    slices = {}
    m = 1
    for i in row:
        m *= dims[i]
    n = 1
    for j in col:
        n *= dims[j]
    for tup, val in sorted(terms.items()):
        if val == 0:
            continue
        fkey = tuple(tup[i] for i in fixed)
        Mat = slices.setdefault(fkey, [[F(0)] * n for _ in range(m)])
        ri = 0
        for i in row:
            ri = ri * dims[i] + tup[i]
        cj = 0
        for j in col:
            cj = cj * dims[j] + tup[j]
        Mat[ri][cj] += val
    return [slices[k] for k in sorted(slices)]


def space_dim(basis):
    if not basis:
        return 0
    flat = [sum((list(row) for row in B), []) for B in basis]
    return rank(flat, len(flat[0]))


def matrix_in_space_span(flatM, basis):
    """Express flatM as a linear combination of basis matrices; return unique
    coefficient vector if in span else None."""
    k = len(basis)
    vecs = [sum((list(row) for row in B), []) for B in basis]
    ncols = len(vecs[0])
    # solve sum c_j vecs[j] = flatM
    rows = []
    for colidx in range(ncols):
        rows.append([vecs[j][colidx] for j in range(k)] + [flatM[colidx]])
    # Gaussian elimination augmented
    A = [[F(x) for x in r] for r in rows]
    m = len(A)
    r = 0
    pivots = []
    for c in range(k):
        piv = None
        for i in range(r, m):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]
        for i in range(m):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [A[i][j] - f * A[r][j] for j in range(k + 1)]
        pivots.append(c)
        r += 1
    for i in range(r, m):
        if all(A[i][j] == 0 for j in range(k)) and A[i][k] != 0:
            return None
    c = [F(0)] * k
    for row_i, pc in enumerate(pivots):
        c[pc] = A[row_i][k]
    return c


def stab_dim(basis):
    """dim{(X,Y): X M + M Y^T in W for all M in W}."""
    k = len(basis)
    if k == 0:
        return 0
    m = len(basis[0])
    n = len(basis[0][0])
    nX = m * m
    nY = n * n
    # unknown ordering: X[m][m], Y[n][n], c[k][k]
    nvars = nX + nY + k * k
    rows = []
    for bi, B in enumerate(basis):
        for r in range(m):
            for c in range(n):
                eq = [F(0)] * nvars
                # X B: sum_k X[r,k] B[k,c]
                for kk in range(m):
                    eq[r * m + kk] += B[kk][c]
                # B Y^T: sum_l B[r,l] Y[c,l]  (Y^T[l,c]=Y[c,l])
                for l in range(n):
                    eq[nX + c * n + l] += B[r][l]
                # - sum_j c[bi,j] B_j[r,c]
                for j in range(k):
                    eq[nX + nY + bi * k + j] -= basis[j][r][c]
                rows.append(eq)
    return nullspace_dim(rows, nvars)


def dual_space_basis(basis):
    """Trace-orthogonal complement of a matrix subspace in Mat_{m x n}."""
    if not basis:
        return []
    m = len(basis[0])
    n = len(basis[0][0])
    vecs = [sum((list(row) for row in B), []) for B in basis]
    ncols = m * n
    rows = [[vecs[i][j] for j in range(ncols)] for i in range(len(vecs))]
    nb = nullspace_basis(rows, ncols)
    out = []
    for v in nb:
        out.append([[v[i * n + j] for j in range(n)] for i in range(m)])
    return out


def maxrank_upper_from_active(basis):
    """Upper bound min(active rows, active cols) for a matrix space."""
    if not basis:
        return 0
    m = len(basis[0])
    n = len(basis[0][0])
    act_r = set()
    act_c = set()
    for B in basis:
        for i in range(m):
            for j in range(n):
                if B[i][j] != 0:
                    act_r.add(i)
                    act_c.add(j)
    return min(len(act_r), len(act_c), m, n)


def maxrank_search(basis, grid=(-1, 0, 1)):
    """Search the declared coefficient grid for a rank witness.

    Returns (best_rank, best_coeffs).  This is a finite search with cap
    ``len(grid) ** len(basis)`` and yields lower bounds only; callers pair it
    with a structural upper bound.
    """
    k = len(basis)
    best = 0
    best_c = tuple([0] * k)
    if k == 0:
        return 0, best_c
    for coeffs in product(grid, repeat=k):
        if all(c == 0 for c in coeffs):
            continue
        m = len(basis[0])
        n = len(basis[0][0])
        M = [[F(0)] * n for _ in range(m)]
        for c, B in zip(coeffs, basis):
            if c == 0:
                continue
            for i in range(m):
                for j in range(n):
                    M[i][j] += F(c) * B[i][j]
        r = rank(M, n)
        if r > best:
            best = r
            best_c = coeffs
    return best, best_c


def maxrank_exact_simple(basis, declared_upper=None):
    """Exact maxrank when a structural upper bound matches the search witness."""
    best, coeffs = maxrank_search(basis)
    upper = maxrank_upper_from_active(basis) if declared_upper is None else declared_upper
    return {
        "witness_rank": best,
        "witness_coeffs": list(coeffs),
        "structural_upper": upper,
        "exact": best == upper,
        "value": best if best == upper else None,
    }


def minrank_exact(basis, grid=(-1, 0, 1)):
    """Finite search for the minimum nonzero rank on the grid (lower witness)."""
    if not basis:
        return None
    best = None
    for coeffs in product(grid, repeat=len(basis)):
        if all(c == 0 for c in coeffs):
            continue
        m = len(basis[0])
        n = len(basis[0][0])
        M = [[F(0)] * n for _ in range(m)]
        for c, B in zip(coeffs, basis):
            if c == 0:
                continue
            for i in range(m):
                for j in range(n):
                    M[i][j] += F(c) * B[i][j]
        r = rank(M, n)
        if best is None or r < best:
            best = r
    return best


# ---------------------------------------------------------------------------
# slice determinant polynomial
# ---------------------------------------------------------------------------

def poly_add(p, q):
    out = dict(p)
    for e, v in q.items():
        out[e] = out.get(e, F(0)) + v
        if out[e] == 0:
            del out[e]
    return out


def poly_mul(p, q, nvars):
    out = {}
    for e1, v1 in p.items():
        for e2, v2 in q.items():
            e = tuple(e1[i] + e2[i] for i in range(nvars))
            out[e] = out.get(e, F(0)) + v1 * v2
            if out[e] == 0:
                del out[e]
    return out


def poly_scale(p, s):
    return {e: v * s for e, v in p.items() if v * s != 0}


def poly_det_vars(basis):
    """Exact determinant det(sum_i lambda_i B_i) for square k x k slice space.

    ``basis`` has k matrices of size k x k.  Returns dict exponent-tuple ->
    Fraction over variables lambda_0..lambda_{k-1}.
    """
    k = len(basis)
    n = len(basis[0])
    out = {}
    for perm in permutations(range(k)):
        # sign of permutation
        inv = 0
        for i in range(k):
            for j in range(i + 1, k):
                if perm[i] > perm[j]:
                    inv += 1
        sgn = F(-1) if (inv & 1) else F(1)
        term = {(0,) * k: sgn}
        for i in range(k):
            j = perm[i]
            # entry (i, perm[i]) is linear form sum_c B_c[i][j] lambda_c
            lin = {}
            for c in range(k):
                if basis[c][i][j] != 0:
                    e = [0] * k
                    e[c] = 1
                    lin[tuple(e)] = basis[c][i][j]
            term = poly_mul(term, lin, k)
            if not term:
                break
        out = poly_add(out, term)
    return out


def poly_pow(p, n, nvars):
    out = {(0,) * nvars: F(1)}
    for _ in range(n):
        out = poly_mul(out, p, nvars)
    return out


def poly_equals(p, q):
    return p == q


# ---------------------------------------------------------------------------
# alternating contraction and relative-invariant certificates
# ---------------------------------------------------------------------------

def alternating_contraction_diagonal(coeffs):
    """I_d for diagonal tensor sum_{i<d} c_i |i>^{x4} with d=len(coeffs).

    Returns d! * prod c_i (which equals the exact alternating contraction of
    order d on four parties, since each party permutation sign appears with
    even power 4).
    """
    d = len(coeffs)
    prod = F(1)
    for c in coeffs:
        prod *= F(c)
    fact = 1
    for i in range(2, d + 1):
        fact *= i
    return F(fact) * prod


def alternating_contraction_diagonal_4party_scaled(coeffs):
    """Explicit I_4 for four-party diagonal tensors in format 4^4."""
    if len(coeffs) != 4:
        raise ValueError("format 4^4 requires four coefficients")
    total = F(0)
    for perm in permutations(range(4)):
        prod = F(1)
        # term x_k = coeffs[perm[k]] |i>^{x4}; product of four amplitudes
        for k in range(4):
            prod *= F(coeffs[perm[k]])
        # sign in each party for permutation perm; four parties -> sign^4=1
        total += prod
    return total


# ---------------------------------------------------------------------------
# 2x2x2 moment polytopes (rational vertex lists; cited WDGC13 corrected)
# ---------------------------------------------------------------------------

# Corrected 2x2x2 vertex lists in largest-eigenvalue coordinates
# (orbit_separator correction of the cube/upper-pyramid descriptions):
KRONECKER_2x2x2_VERTICES = (
    (F(1, 2), F(1, 2), F(1, 2)),
    (F(1, 2), F(1, 2), F(1)),
    (F(1, 2), F(1), F(1, 2)),
    (F(1), F(1, 2), F(1, 2)),
    (F(1), F(1), F(1)),
)
W_2x2x2_VERTICES = (
    (F(1), F(1), F(1)),
    (F(1), F(1, 2), F(1, 2)),
    (F(1, 2), F(1), F(1, 2)),
    (F(1, 2), F(1, 2), F(1)),
)


def support_functional(vertices, w):
    """Exact max of linear functional w over a rational vertex polytope."""
    vals = [sum(F(wi) * vi for wi, vi in zip(w, v)) for v in vertices]
    return max(vals), vals


# ---------------------------------------------------------------------------
# simplex vertices and support-functional sandwich
# ---------------------------------------------------------------------------

def simplex_vertices(d):
    """Vertices of the sorted probability simplex (majorization chain)."""
    vs = []
    for k in range(1, d + 1):
        v = [F(0)] * d
        for i in range(k):
            v[i] = F(1, k)
        vs.append(tuple(v))
    return tuple(vs)


def ambient_support_max(d, weights_by_party):
    """Exact max over the product of sorted simplices.

    Returns (max_value, list_of_maximising_vertex_index_tuples).
    """
    per_party = []
    total = F(0)
    for d_i, w in zip(d, weights_by_party):
        vs = simplex_vertices(d_i)
        vals = [sum(F(wi) * vi for wi, vi in zip(w, v)) for v in vs]
        m = max(vals)
        ks = tuple(i + 1 for i, x in enumerate(vals) if x == m)
        per_party.append(ks)
        total += m
    return total, per_party


def singleton_profiles_from_profile(prof, dims):
    """Extract the four singleton-party (rank, flat) pairs from a 4-party
    canonical profile in mask order [1,3,5,7,9,11,13]."""
    # party0 mask 1; party1 mask 13; party2 mask 11; party3 mask 7
    by_mask = {p["mask"]: p for p in prof}
    out = []
    for mask in (1, 13, 11, 7):
        p = by_mask[mask]
        out.append((p["rank"], p["flat"]))
    return out


def flat_rank_profile_valid(T, dims, masks, rank_tuple):
    """Check whether the top-weight box selection attains a pure flat-rank
    singleton vertex tuple; build the selection from initial segments of sizes
    k_i."""
    subsets = [tuple(range(k)) for k in rank_tuple]
    prof = top_weight_profile(T, dims, masks, subsets)
    if not prof:
        return False
    singles = singleton_profiles_from_profile(prof, dims)
    for (r, flat), k in zip(singles, rank_tuple):
        if r != k or not flat or k <= 0:
            return False
    return True


def subset_pair_injective(table, r0, r1):
    """Find subsets R0,R1 of sizes r0,r1 for which product is injective."""
    d = len(table)
    for R0 in combinations(range(d), r0):
        for R1 in combinations(range(d), r1):
            prods = [table[a][b] for a in R0 for b in R1]
            if len(set(prods)) == len(prods):
                return R0, R1
    return None


def discover_achievable_vertex_tuples(table, d):
    """Exact map from flat singleton vertex tuple to a coordinate-box witness.

    Each value is a 4-tuple of index subsets (R0,R1,R2,R3) whose top-weight
    box selection realises the singleton spectrum vertex tuple (v_{k0},...,
    v_{k3}).  Constructions used: single-party selections, pure corner,
    injective subset pairs, and finite subgroups (all verified explicitly by
    the caller against BOTH matched tensors).
    """
    allset = tuple(range(d))
    out = {}
    for k in range(1, d + 1):
        out[(k, d, d, d)] = (tuple(range(k)), allset, allset, allset)
        out[(d, k, d, d)] = (allset, tuple(range(k)), allset, allset)
        out[(d, d, k, k)] = (allset, allset, tuple(range(k)), tuple(range(k)))
    out[(1, 1, 1, 1)] = ((0,), (0,), allset, allset)
    for r0 in range(1, d + 1):
        for r1 in range(1, d + 1):
            if r0 * r1 > d:
                continue
            pair = subset_pair_injective(table, r0, r1)
            if pair is not None:
                R0, R1 = pair
                out[(r0, r1, r0 * r1, r0 * r1)] = (R0, R1, allset, allset)
    elems = list(range(d))
    if d <= 8:
        for mask in range(1, 1 << d):
            if not (mask & 1):
                continue
            S = [i for i in elems if (mask >> i) & 1]
            ok = True
            for a in S:
                for b in S:
                    if table[a][b] not in S:
                        ok = False
                        break
                if not ok:
                    break
            if ok:
                k = len(S)
                out[(k, k, k, k)] = (tuple(S), tuple(S), allset, allset)
    return out


def box_realises_vertex_tuple(terms, dims, masks, subsets, rank_tuple):
    prof = top_weight_profile(terms, dims, masks, subsets)
    if not prof:
        return False
    singles = singleton_profiles_from_profile(prof, dims)
    for (r, flat), k in zip(singles, rank_tuple):
        if r != k or not flat or k <= 0:
            return False
    return True


def certificate_blind_weight(table, d, w_by_party, achievable_map):
    """Try to certify blindness of a rational linear support functional using
    the ambient-box sandwich and an explicit achievable coordinate-box witness.
    """
    maxval, per_party_ks = ambient_support_max((d, d, d, d), w_by_party)
    witness = None
    for kt in product(*per_party_ks):
        if kt in achievable_map:
            witness = kt
            break
    return {
        "ambient_max": maxval,
        "maximising_vertex_tuples": [list(t) for t in product(*per_party_ks)],
        "certified_achievable_witness": list(witness) if witness is not None else None,
        "certified_blind": witness is not None,
    }


def weight_grid(d):
    """Declared finite grid of per-party rational weight vectors on sorted
    simplex coordinates.  Each pattern is a length-d tuple of ints."""
    pats = []
    if d == 4:
        pats = [
            (1, 0, 0, 0),    # max at k=1
            (0, 1, 0, 0),    # max at k=2
            (0, 0, 1, 1),    # max at k=3
            (0, 0, 0, 1),    # max at k=4
            (-1, 0, 0, 0),   # max at k=4
            (1, 0, 0, 1),    # max at k=1
            (1, 1, 0, 0),    # tie k=1,2
            (-1, -1, -1, -1),  # constant
        ]
    elif d == 8:
        pats = [
            (1,) + (0,) * 7,
            (0, 1) + (0,) * 6,
            (0, 0, 1) + (0,) * 5,
            (0,) * 7 + (1,),
            (-1,) + (0,) * 7,
            (1,) + (0,) * 6 + (1,),
            (1, 1) + (0,) * 6,
            (-1,) * 8,
        ]
    else:
        for k in range(1, d + 1):
            v = [0] * d
            v[k - 1] = 1
            pats.append(tuple(v))
        pats.append(tuple([-1] * d))
    return pats
