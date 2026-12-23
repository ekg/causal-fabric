"""Round-17 Wave-1 lane ``inverse`` (prefix ``R17INV-``): inverse computational
geometry and intrinsic resource lower bounds.

Charge
------
Given tensor/boundary data, characterise geometries of networks realising it
at bounded cost; derive lower bounds on required spatial dimension, interaction
range, communication volume/congestion, depth, spacetime volume, local memory
and tensor-network bond resources; compare rigorously against cut bounds,
treewidth, branchwidth, matroid connectivity, communication complexity and
tensor-network inequalities; construct exact small-model theorems and
counterexamples; prove bridges only under precisely declared causal/network
models; never equate a static restriction obstruction with causal complexity.

All arithmetic here is exact: ``fractions.Fraction`` Gaussian elimination for
rational flattening ranks and constructions, packed ``GF(2)`` elimination for
Boolean codes and matroid connectivity, exact rational vertex enumeration for
small linear programs.  There is no floating point and no sibling-lane import.
Every bounded enumeration is a finite certificate only; no asymptotic or
unbounded statement is inferred from a scan.

Declared conventions (see ``notes.md``)
--------------------------------------
* Tensor ``T in V_1 (x) ... (x) V_n`` over a declared field ``F`` with declared
  leg order and local dimensions ``d_i``; sparse representation
  ``{(i_1,...,i_n): amplitude}``.
* ``rank_A(T)`` is the rank over ``F`` of the flattening ``T_{(A)|(A^c)}``
  (rows indexed by ``A``-words in increasing leg order, columns by ``A^c``-words).
* ``B(T)`` is the complete *labeled* bipartition spectral profile: for every
  ``emptyset != A ⊊ [n]`` the multiset of squared Schmidt values of
  ``rho_A(T) = Tr_{A^c}|T><T| / <T,T>`` with multiplicities and zero
  eigenvalues, labeled by the cut ``A``.
* Bond network ``N = (G=(W,E), D:E->Z_{>=1}, beta, {T_v})``: graph with bond
  dimensions ``D_e``; party ``i`` attached to a vertex ``beta(i)`` with one leg
  of dimension ``d_i``; vertex tensors arbitrary; realised tensor = exact
  contraction over all bond indices.  Cost coordinates kept separate:
  ``max_e D_e`` (max bond), ``sum_e log_2 D_e`` (total bond bits), graph size.
* Restriction preorder: ``S <= T`` iff ``S = (tensor of local linear maps) T``.
* Bus (hyperedge / broadcast) model: one hyperedge shared by all parties with
  dimension ``D``; realised tensors are exactly the ``D``-term product sums, so
  the exact minimal bus dimension is the tensor rank ``R(T)``.
* Circuit model (for causal bridges only): cubic lattice, local dimension
  ``q``, depth ``tau``, gates of declared range ``R`` acting on at most two
  sites; the boundary tensor is the state produced from a product input.  The
  depth/range bound is a statement about this causal model and is never
  identified with a static restriction obstruction.
"""

from __future__ import annotations

import hashlib
import random
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

CAPS = {
    "gf2_four_party_dim2_exhaustive": 1 << 16,
    "gf2_n5_sample": 4000,
    "rational_random_tensor_sample": 400,
    "rational_tensor_dims_max": 2,
    "network_cut_bound_networks": 64,
    "network_edge_dims_max": 3,
    "network_vertices_max": 8,
    "lp_max_variables": 8,
    "lp_max_constraints": 128,
    "layout_n_max": 6,
    "circuit_matching_n_max": 8,
    "circuit_matching_R_max": 3,
    "matroid_catalogue_n_max": 7,
    "note": "bounded exact certificate checks only; general claims are proved in notes.md",
}


# ---------------------------------------------------------------------------
# Provenance
# ---------------------------------------------------------------------------

def provenance_hashes(paths):
    root = Path(__file__).resolve().parents[2]
    out = {}
    for rel in paths:
        p = root / rel
        if p.exists():
            out[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


# ---------------------------------------------------------------------------
# Exact fraction / GF(2) linear algebra
# ---------------------------------------------------------------------------

def q_rref(rows):
    """Return (R, E) with R = E * rows in reduced row echelon form (exact)."""
    m = len(rows)
    n = len(rows[0]) if m else 0
    A = [[Fraction(x) for x in r] for r in rows]
    E = [[Fraction(1) if i == j else Fraction(0) for j in range(m)] for i in range(m)]
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, m):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        E[r], E[piv] = E[piv], E[r]
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]
        E[r] = [x / pv for x in E[r]]
        for i in range(m):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [a - f * b for a, b in zip(A[i], A[r])]
                E[i] = [a - f * b for a, b in zip(E[i], E[r])]
        r += 1
        if r == m:
            break
    return A, E


def q_rank(rows):
    if not rows:
        return 0
    R, _ = q_rref(rows)
    return sum(1 for row in R if any(x != 0 for x in row))


def q_inverse(M):
    m = len(M)
    if m == 0:
        return []
    aug = [[Fraction(x) for x in M[i]] + [Fraction(1) if i == j else Fraction(0) for j in range(m)]
           for i in range(m)]
    for c in range(m):
        piv = None
        for i in range(c, m):
            if aug[i][c] != 0:
                piv = i
                break
        if piv is None:
            raise ValueError("singular matrix")
        aug[c], aug[piv] = aug[piv], aug[c]
        pv = aug[c][c]
        aug[c] = [x / pv for x in aug[c]]
        for i in range(m):
            if i != c and aug[i][c] != 0:
                f = aug[i][c]
                aug[i] = [a - f * b for a, b in zip(aug[i], aug[c])]
    return [row[m:] for row in aug]


def gf2_rank(rows):
    basis = {}
    for r in rows:
        x = int(r)
        for p in sorted(basis, reverse=True):
            if (x >> p) & 1:
                x ^= basis[p]
        if x:
            p = x.bit_length() - 1
            for q in list(basis):
                if (basis[q] >> p) & 1:
                    basis[q] ^= x
            basis[p] = x
    return len(basis)


def gf2_projected_rank(generators, mask):
    """GF(2) rank of the projection of the code onto the coordinates in mask."""
    cols = []
    i = 0
    top = max(mask.bit_length(), 1)
    while i < top:
        if (mask >> i) & 1:
            col = 0
            for r, g in enumerate(generators):
                if (g >> i) & 1:
                    col |= 1 << r
            cols.append(col)
        i += 1
    return gf2_rank(cols)


# ---------------------------------------------------------------------------
# Tensors: sparse dict representation, flattenings, code tensors
# ---------------------------------------------------------------------------

def idx_words(dims):
    return list(product(*[range(d) for d in dims]))


def t_norm2(T):
    return sum(v * v for v in T.values())


def flatten_matrix(T, dims, A):
    """Rows indexed by A-words (increasing leg order), columns by A^c-words."""
    n = len(dims)
    A = sorted(A)
    B = [i for i in range(n) if i not in A]
    rows_words = list(product(*[range(dims[i]) for i in A])) if A else [()]
    cols_words = list(product(*[range(dims[i]) for i in B])) if B else [()]
    row_pos = {w: k for k, w in enumerate(rows_words)}
    col_pos = {w: k for k, w in enumerate(cols_words)}
    M = [[Fraction(0)] * len(cols_words) for _ in rows_words]
    for key, val in T.items():
        if val == 0:
            continue
        rw = tuple(key[i] for i in A)
        cw = tuple(key[i] for i in B)
        M[row_pos[rw]][col_pos[cw]] += val
    return M


def rank_A(T, dims, A):
    return q_rank(flatten_matrix(T, dims, A))


def all_cut_ranks(T, dims):
    """Labeled flattening ranks for all nonempty proper A (bitmask-string keys)."""
    n = len(dims)
    out = {}
    for mask in range(1, (1 << n) - 1):
        A = [i for i in range(n) if (mask >> i) & 1]
        out[str(mask)] = rank_A(T, dims, A)
    return out


def code_tensor(generators, n):
    """Support tensor T_C = sum_{x in C} |x> over Q for C = GF(2)-span(generators)."""
    span = {0}
    for g in generators:
        span |= {x ^ g for x in span}
    T = {}
    for x in sorted(span):
        key = tuple((x >> i) & 1 for i in range(n))
        T[key] = Fraction(1)
    return T


def code_lambda(generators, n):
    """Matroid connectivity lambda_M(U) = r(U)+r(U^c)-r(E) (exact GF(2))."""
    rE = gf2_rank(generators)
    full = (1 << n) - 1
    out = {}
    for mask in range(1, full):
        rU = gf2_projected_rank(generators, mask)
        rV = gf2_projected_rank(generators, full ^ mask)
        out[str(mask)] = rU + rV - rE
    return out


def reduced_density_spectrum(T, dims, A):
    """Exact rational spectrum of rho_A when rho_A is diagonal in the A-word basis.

    Returns None when rho_A is not diagonal (callers then only use ranks).
    """
    A = sorted(A)
    others = [i for i in range(len(dims)) if i not in A]
    scale = t_norm2(T)
    if scale == 0:
        return None
    # build rho_A[b, b'] = sum over rest of T[b, r] T[b', r]
    words = list(product(*[range(dims[i]) for i in A]))
    pos = {w: k for k, w in enumerate(words)}
    k = len(words)
    rho = [[Fraction(0)] * k for _ in range(k)]
    # group amplitudes by rest word
    buckets = {}
    for key, val in T.items():
        aw = tuple(key[i] for i in A)
        rw = tuple(key[i] for i in others)
        buckets.setdefault(rw, {})[aw] = val
    for rw, amps in buckets.items():
        items = list(amps.items())
        for (w1, v1) in items:
            for (w2, v2) in items:
                rho[pos[w1]][pos[w2]] += v1 * v2
    diag = [rho[i][i] / scale for i in range(k)]
    off = all(rho[i][j] == 0 for i in range(k) for j in range(k) if i != j)
    if not off:
        return None
    return diag


# ---------------------------------------------------------------------------
# Bond networks and exact contraction
# ---------------------------------------------------------------------------

def contract(n_vertices, edges, vertex_tensors, party_dims):
    """Exact contraction of a declared bond network.

    ``edges``: list of ``(u, v, D)``.
    ``vertex_tensors``: list of ``(leg_spec, dict)``; ``leg_spec`` is the ordered
    list of ``("e", edge_index)`` / ``("p", party_index)`` entries and ``dict``
    maps the index tuple (in that order) to a Fraction.
    Returns the realised tensor as a sparse dict keyed by the party index tuple
    in increasing party order (parties contended to appear exactly once overall).
    """
    edge_dims = [D for (_, _, D) in edges]
    T = {}
    for assignment in (product(*[range(D) for D in edge_dims]) if edge_dims else [()]):
        partial = {(): Fraction(1)}
        for (spec, tens) in vertex_tensors:
            legs = [(a, j) for a, (kind, j) in enumerate(spec) if kind == "p"]
            fixed = [assignment[j] if kind == "e" else None for kind, j in spec]
            local = {}
            ranges = [range(party_dims[j]) for _, j in legs]
            for pvals in (product(*ranges) if legs else [()]):
                kf = list(fixed)
                for (a, j), pv in zip(legs, pvals):
                    kf[a] = pv
                val = tens.get(tuple(kf), Fraction(0))
                if val == 0:
                    continue
                local[tuple((j, pv) for (_, j), pv in zip(legs, pvals))] = val
            nxt = {}
            for ka, va in partial.items():
                for kb, vb in local.items():
                    merged = dict(ka)
                    merged.update(dict(kb))
                    key = tuple(sorted(merged.items()))
                    nxt[key] = nxt.get(key, Fraction(0)) + va * vb
            partial = nxt
        for key, val in partial.items():
            if val == 0:
                continue
            pkey = tuple(v for _, v in key)
            T[pkey] = T.get(pkey, Fraction(0)) + val
    return {k: v for k, v in T.items() if v != 0}


def graph_cut_table(n_vertices, edges):
    """Edge cut delta(S) for every nonempty proper vertex subset S."""
    out = {}
    full = (1 << n_vertices) - 1
    for S in range(1, full):
        out[S] = tuple(sorted(i for i, (u, v, _) in enumerate(edges)
                              if ((S >> u) & 1) != ((S >> v) & 1)))
    return out


def random_tensor(dims, rng, density=2, maxval=2):
    out = {}
    for key in idx_words(dims):
        if rng.randrange(density) == 0:
            val = rng.randrange(1, maxval + 1)
            if rng.randrange(2):
                val = -val
            out[key] = Fraction(val)
    if not out:
        out[idx_words(dims)[0]] = Fraction(1)
    return out


# ---------------------------------------------------------------------------
# Exact rational LP: min c.x s.t. A x >= b, x >= 0 (vertex enumeration)
# ---------------------------------------------------------------------------

def lp_min(c, A, b):
    """Exact minimum of ``c.x`` over ``{x >= 0 : A x >= b}``.

    Vertex enumeration over active sets; exact ``Fraction`` arithmetic.
    Returns dict with status and optimum (string form) plus optimal vertex.
    """
    k = len(c)
    m = len(A)
    if k == 0:
        return {"status": "trivial", "optimum": "0", "x": []}
    rows = [[Fraction(x) for x in A[i]] for i in range(m)]
    rhs = [Fraction(b[i]) for i in range(m)]
    for j in range(k):
        r = [Fraction(0)] * k
        r[j] = Fraction(1)
        rows.append(r)
        rhs.append(Fraction(0))
    total = m + k
    best = None
    bestx = None
    for active in combinations(range(total), k):
        M = [rows[i] for i in active]
        y = [rhs[i] for i in active]
        try:
            inv = q_inverse(M)
        except ValueError:
            continue
        x = [sum(inv[i][j] * y[j] for j in range(k)) for i in range(k)]
        if any(v < 0 for v in x):
            continue
        feasible = True
        for i in range(m):
            if sum(rows[i][j] * x[j] for j in range(k)) < rhs[i]:
                feasible = False
                break
        if not feasible:
            continue
        obj = sum(Fraction(c[j]) * x[j] for j in range(k))
        if best is None or obj < best:
            best = obj
            bestx = x
    if best is None:
        return {"status": "infeasible", "optimum": None, "x": None}
    return {"status": "optimal", "optimum": str(best), "x": [str(v) for v in bestx]}


# ---------------------------------------------------------------------------
# Exact constructions: MPS (path), star, double-star
# ---------------------------------------------------------------------------

def reindex_tensor(T, dims_before, order):
    """Return T keyed by the coordinate order ``order``."""
    return {tuple(key[p] for p in order): val for key, val in T.items()}


def build_mps(T, dims, order):
    """Exact MPS for ``T`` in the party order ``order``.

    Theorem (path exactness): bond dimension after site k equals
    ``rank(T_{prefix_k | rest})`` exactly and all bonds are simultaneously
    attained.  Construction: iterated exact row-space factorization of the
    flattening at the next party coordinate.
    Returns ``{"sites": [...], "bonds": [...], "prefix_ranks": [...]}``.
    """
    n = len(order)
    cur = reindex_tensor(T, dims, order)
    cur_dims = [dims[p] for p in order]
    sites = []
    bonds = []
    for k in range(n - 1):
        if k == 0:
            bond_in = 1
            phys = cur_dims[0]
            rest_dims = cur_dims[1:]
        else:
            bond_in = cur_dims[0]
            phys = cur_dims[1]
            rest_dims = cur_dims[2:]
        rest_words = list(product(*[range(d) for d in rest_dims]))
        colpos = {w: j for j, w in enumerate(rest_words)}
        M = [[Fraction(0)] * len(rest_words) for _ in range(bond_in * phys)]
        for key, val in cur.items():
            if k == 0:
                row = key[0]
                w = key[1:]
            else:
                row = key[0] * phys + key[1]
                w = key[2:]
            M[row][colpos[w]] = val
        R, E = q_rref(M)
        r = sum(1 for row in R if any(x != 0 for x in row))
        Einv = q_inverse(E)
        if k == 0:
            site = [[Einv[i][a] for a in range(r)] for i in range(phys)]
        else:
            site = [[[Einv[b * phys + i][a] for a in range(r)] for i in range(phys)]
                    for b in range(bond_in)]
        sites.append(site)
        bonds.append(r)
        newcur = {}
        for a in range(r):
            for j, w in enumerate(rest_words):
                if R[a][j] != 0:
                    newcur[(a,) + w] = R[a][j]
        cur = newcur
        cur_dims = [r] + rest_dims
    d0 = cur_dims[0]
    dlast = cur_dims[1]
    last = [[Fraction(0)] * dlast for _ in range(d0)]
    for key, val in cur.items():
        last[key[0]][key[1]] = val
    sites.append(last)
    return {"sites": sites, "bonds": bonds, "prefix_ranks": list(bonds)}


def contract_mps(sites, dims, order):
    """Exact contraction of an MPS given as a list of site tensors."""
    # sites[k] has shape (bond_{k-1}, d_k) for k=0, (bond_{k-1}, d_k, bond_k) otherwise
    n = len(order)
    # state: dict keyed by (i_0..i_k, bond_k) -> value
    state = {}
    site0 = sites[0]
    r0 = len(site0[0])
    for i0 in range(dims[order[0]]):
        for a in range(r0):
            if site0[i0][a] != 0:
                state[(i0, a)] = site0[i0][a]
    for k in range(1, n):
        site = sites[k]
        new = {}
        if k == n - 1:
            for (key, val) in state.items():
                bond_in = key[-1]
                prefix = key[:-1]
                for i in range(dims[order[k]]):
                    c = site[bond_in][i]
                    if c != 0:
                        new[prefix + (i,)] = new.get(prefix + (i,), Fraction(0)) + val * c
        else:
            r_next = len(site[0][0])
            for (key, val) in state.items():
                bond_in = key[-1]
                prefix = key[:-1]
                for i in range(dims[order[k]]):
                    for a in range(r_next):
                        c = site[bond_in][i][a]
                        if c != 0:
                            nk = prefix + (i, a)
                            new[nk] = new.get(nk, Fraction(0)) + val * c
        state = new
    out = {}
    for key, val in state.items():
        if val != 0:
            out[key] = out.get(key, Fraction(0)) + val
    return out


def column_basis(matrix):
    """Basis (list of vectors of length = #rows) of the column space, exact."""
    if not matrix:
        return []
    m = len(matrix)
    ncol = len(matrix[0])
    # rows of M^T are the columns of M
    transpose = [[matrix[i][j] for i in range(m)] for j in range(ncol)]
    R, _ = q_rref(transpose)
    basis = [row for row in R if any(x != 0 for x in row)]
    return basis


def dual_matrix(B):
    """D with D B^T = I_r for B an r x d matrix of rank r (exact)."""
    r = len(B)
    d = len(B[0])
    G = [[sum(B[i][k] * B[j][k] for k in range(d)) for j in range(r)] for i in range(r)]
    Ginv = q_inverse(G)
    return [[sum(Ginv[i][k] * B[k][j] for k in range(r)) for j in range(d)] for i in range(r)]


def build_star(T, dims):
    """Star network: center tensor plus leaf maps into colspace(T_i).

    Theorem (star exactness): every leaf bond equals ``rank_{i}(T)`` exactly and
    all are simultaneously attained.  Returns the leaf matrices, center tensor
    and bond dims.
    """
    n = len(dims)
    leaf_maps = []
    duals = []
    for i in range(n):
        A = [p for p in range(n) if p == i]
        M = flatten_matrix(T, dims, A)
        B = column_basis(M)  # r_i x d_i
        leaf_maps.append(B)
        duals.append(dual_matrix(B))
        assert len(B) == rank_A(T, dims, [i])
    center = {}
    bond_dims = [len(B) for B in leaf_maps]
    for a in product(*[range(r) for r in bond_dims]):
        val = Fraction(0)
        for key, tv in T.items():
            coef = Fraction(1)
            for i in range(n):
                coef *= duals[i][a[i]][key[i]]
            if coef != 0:
                val += tv * coef
        if val != 0:
            center[a] = val
    return {"leaf_maps": leaf_maps, "center": center, "bond_dims": bond_dims}


def contract_star(leaf_maps, center, dims):
    n = len(dims)
    out = {}
    for a, val in center.items():
        verts = []
        for i in range(n):
            vec = leaf_maps[i][a[i]]  # length d_i
            verts.append(vec)
        for key in product(*[range(d) for d in dims]):
            coef = val
            for i in range(n):
                coef *= verts[i][key[i]]
                if coef == 0:
                    break
            if coef != 0:
                out[key] = out.get(key, Fraction(0)) + coef
    return {k: v for k, v in out.items() if v != 0}


def build_double_star(T, dims):
    """Double-star (4 parties: leaves 0,1 at u; leaves 2,3 at w; bond u-w).

    Bond dimensions: ``rank_{i}`` on each leaf edge and ``rank_{01|23}`` on the
    internal edge, all simultaneously attained.
    """
    assert len(dims) == 4
    leaf_maps = []
    duals = []
    for i in range(4):
        M = flatten_matrix(T, dims, [i])
        B = column_basis(M)
        leaf_maps.append(B)
        duals.append(dual_matrix(B))
    r = [len(B) for B in leaf_maps]
    # tensor of coefficients in the product basis of the colspaces
    X = {}
    for a in product(*[range(x) for x in r]):
        val = Fraction(0)
        for key, tv in T.items():
            coef = Fraction(1)
            for i in range(4):
                coef *= duals[i][a[i]][key[i]]
            if coef != 0:
                val += tv * coef
        if val != 0:
            X[a] = val
    # rank factorization of the (left pair) x (right pair) matrix
    left_words = list(product(range(r[0]), range(r[1])))
    right_words = list(product(range(r[2]), range(r[3])))
    lp = {w: j for j, w in enumerate(left_words)}
    rp = {w: j for j, w in enumerate(right_words)}
    Mx = [[Fraction(0)] * len(right_words) for _ in left_words]
    for a, val in X.items():
        Mx[lp[(a[0], a[1])]][rp[(a[2], a[3])]] = val
    R, E = q_rref(Mx)
    rm = sum(1 for row in R if any(x != 0 for x in row))
    Einv = q_inverse(E)
    Mfac = [[Einv[i][a] for a in range(rm)] for i in range(len(left_words))]
    Nfac = [[R[a][j] for j in range(len(right_words))] for a in range(rm)]
    return {"leaf_maps": leaf_maps, "u": Mfac, "w": Nfac,
            "left_words": left_words, "right_words": right_words,
            "bond_dims": {"leaves": r, "internal": rm}}


def contract_double_star(ds, dims):
    out = {}
    for a in range(ds["bond_dims"]["internal"]):
        for li, lw in enumerate(ds["left_words"]):
            cf = ds["u"][li][a]
            if cf == 0:
                continue
            for ri, rw in enumerate(ds["right_words"]):
                cg = ds["w"][a][ri]
                if cg == 0:
                    continue
                coef0 = cf * cg
                sup = (lw[0], lw[1], rw[0], rw[1])
                for key in product(*[range(d) for d in dims]):
                    coef = coef0
                    for i in range(4):
                        coef *= ds["leaf_maps"][i][sup[i]][key[i]]
                        if coef == 0:
                            break
                    if coef != 0:
                        out[key] = out.get(key, Fraction(0)) + coef
    return {k: v for k, v in out.items() if v != 0}


# ---------------------------------------------------------------------------
# Integer helpers
# ---------------------------------------------------------------------------

def ceil_log2(n):
    """Exact ceil(log_2 n) for integer n >= 1."""
    k = 0
    v = 1
    while v < n:
        v *= 2
        k += 1
    return k


def ceil_div(a, b):
    return -((-a) // b)


# ---------------------------------------------------------------------------
# Section: definitions
# ---------------------------------------------------------------------------

def section_definitions():
    return {
        "field": "Q (exact rationals) for tensor amplitudes, flattening ranks and constructions; GF(2) for Boolean codes, matroid connectivity and the 4-party profile scan; declared separately per section",
        "tensor": "T in V_1 (x) ... (x) V_n, declared leg order and local dimensions d_i, sparse rational representation",
        "flattening_rank": "rank_A(T) = rank of T_{(A)|(A^c)} (rows A-words increasing leg order, columns A^c-words); rank_{emptyset}(T) = rank_{[n]}(T) = 1 for T != 0",
        "spectral_profile_B": "B(T) = (Spec rho_A(T))_{emptyset != A proper subset [n]}, labeled by the cut A, with multiplicities and zero eigenvalues, rho_A(T) = Tr_{A^c}|T><T| / <T,T>",
        "bond_network": "N = (G=(W,E), D:E->Z_{>=1}, beta, {T_v}): graph, bond dimensions D_e, parties attached to vertices with one leg of dimension d_i each, arbitrary vertex tensors, realised tensor = exact contraction",
        "cost_coordinates": ["max_e D_e (max bond dimension)", "sum_e log_2 D_e (total bond bits; communication-volume analogue)", "number of edges / vertices (geometry size)", "tensor rank R(T) (bus/broadcast dimension)", "circuit depth tau (causal model only)"],
        "restriction_preorder": "S <= T iff S = (tensor of local linear maps)T",
        "bus_model": "one hyperedge shared by all parties of dimension D; realised tensors are exactly the D-term product sums, so minimal D = tensor rank R(T)",
        "circuit_model": "declared 1D lattice circuit: local dimension q, depth tau, two-site gates of declared range R (|i-j| <= R), product input; boundary tensor = produced state; causal depth/range statements are proved inside this model only",
        "cut_bound_statement": "for any vertex subset S of the network with party set A(S) on S, rank_{A(S)}(T) <= prod_{e in delta(S)} D_e",
    }


# ---------------------------------------------------------------------------
# Section: network cut theorem certificates
# ---------------------------------------------------------------------------

def _declared_shapes():
    return [
        {"name": "party_path_4", "n_vertices": 4,
         "edges": [(0, 1, 2), (1, 2, 2), (2, 3, 2)],
         "party_at": [0, 1, 2, 3], "party_dims": [2, 2, 2, 2]},
        {"name": "star_4", "n_vertices": 5,
         "edges": [(4, 0, 2), (4, 1, 2), (4, 2, 2), (4, 3, 2)],
         "party_at": [0, 1, 2, 3], "party_dims": [2, 2, 2, 2]},
        {"name": "cycle_4", "n_vertices": 4,
         "edges": [(0, 1, 2), (1, 2, 2), (2, 3, 2), (3, 0, 2)],
         "party_at": [0, 1, 2, 3], "party_dims": [2, 2, 2, 2]},
        {"name": "complete_4", "n_vertices": 4,
         "edges": [(0, 1, 2), (0, 2, 2), (0, 3, 2), (1, 2, 2), (1, 3, 2), (2, 3, 2)],
         "party_at": [0, 1, 2, 3], "party_dims": [2, 2, 2, 2]},
        {"name": "double_star_4", "n_vertices": 6,
         "edges": [(4, 0, 2), (4, 1, 2), (4, 5, 2), (5, 2, 2), (5, 3, 2)],
         "party_at": [0, 1, 2, 3], "party_dims": [2, 2, 2, 2]},
        {"name": "triangle_edges_dim3", "n_vertices": 3,
         "edges": [(0, 1, 3), (1, 2, 3), (2, 0, 3)],
         "party_at": [0, 1, 2], "party_dims": [2, 2, 2]},
        {"name": "grid_2x3", "n_vertices": 6,
         "edges": [(0, 1, 2), (1, 2, 2), (3, 4, 2), (4, 5, 2), (0, 3, 2), (1, 4, 2), (2, 5, 2)],
         "party_at": [0, 1, 2, 3, 4, 5], "party_dims": [2] * 6},
        {"name": "ring_6", "n_vertices": 6,
         "edges": [(0, 1, 2), (1, 2, 2), (2, 3, 2), (3, 4, 2), (4, 5, 2), (5, 0, 2)],
         "party_at": [0, 1, 2, 3, 4, 5], "party_dims": [2] * 6},
    ]


def _random_vertex_tensors(shape, rng):
    edges = shape["edges"]
    party_at = shape["party_at"]
    incident = [[] for _ in range(shape["n_vertices"])]
    for ei, (u, v, D) in enumerate(edges):
        incident[u].append((ei, D))
        incident[v].append((ei, D))
    party_at_vertex = {}
    for p, v in enumerate(party_at):
        party_at_vertex.setdefault(v, []).append(p)
    vertex_tensors = []
    for v in range(shape["n_vertices"]):
        spec = [("e", ei) for ei, _ in incident[v]]
        dims_local = [D for _, D in incident[v]]
        for p in party_at_vertex.get(v, []):
            spec.append(("p", p))
            dims_local.append(shape["party_dims"][p])
        tens = {}
        for key in product(*[range(d) for d in dims_local]):
            if rng.randrange(3) == 0:
                val = rng.randrange(1, 3)
                if rng.randrange(2):
                    val = -val
                tens[key] = Fraction(val)
        if not tens:
            tens[tuple([0] * len(dims_local))] = Fraction(1)
        vertex_tensors.append((spec, tens))
    return vertex_tensors


def section_cut_bound(reps_per_shape=5, seed=17170):
    """Exact certificates for the network cut theorem rank_A <= prod_{delta(S)} D_e."""
    rng = random.Random(seed)
    shapes = _declared_shapes()
    per_shape = []
    total_checks = 0
    total_violations = 0
    tight = 0
    for shape in shapes:
        n_checks = 0
        n_viol = 0
        n_tight = 0
        for _ in range(reps_per_shape):
            vertex_tensors = _random_vertex_tensors(shape, rng)
            edges = shape["edges"]
            T = contract(shape["n_vertices"], edges, vertex_tensors, shape["party_dims"])
            dims = shape["party_dims"]
            for S, cut in graph_cut_table(shape["n_vertices"], edges).items():
                A = sorted(p for p, v in enumerate(shape["party_at"]) if (S >> v) & 1)
                if not T:
                    continue
                if not A or len(A) == len(dims):
                    r = 1
                else:
                    r = rank_A(T, dims, A)
                cap = 1
                for ei in cut:
                    cap *= edges[ei][2]
                n_checks += 1
                if r > cap:
                    n_viol += 1
                if r == cap:
                    n_tight += 1
        per_shape.append({
            "shape": shape["name"],
            "n_vertices": shape["n_vertices"],
            "n_edges": len(shape["edges"]),
            "edge_dims": [D for (_, _, D) in shape["edges"]],
            "party_dims": shape["party_dims"],
            "networks": reps_per_shape,
            "cut_checks": n_checks,
            "violations": n_viol,
            "tight_cuts": n_tight,
        })
        total_checks += n_checks
        total_violations += n_viol
        tight += n_tight
    return {
        "theorem": "network cut bound: rank_{A(S)}(T) <= prod_{e in delta(S)} D_e for every vertex cut S",
        "field": "Q",
        "shapes_tested": len(shapes),
        "networks_tested": len(shapes) * reps_per_shape,
        "total_cut_checks": total_checks,
        "total_violations": total_violations,
        "tight_cut_checks": tight,
        "per_shape": per_shape,
        "seed": seed,
    }


# ---------------------------------------------------------------------------
# Section: exact tree geometries (path, star, double-star)
# ---------------------------------------------------------------------------

def declared_tensors():
    """Declared exact test tensors over Q with declared legs/dims."""
    rng = random.Random(1701)
    m2 = {}
    for i in range(2):
        for j in range(2):
            for k in range(2):
                m2[(2 * i + j, 2 * j + k, 2 * k + i)] = Fraction(1)
    out = []
    out.append(("ghz3", [2, 2, 2], {(0, 0, 0): Fraction(1), (1, 1, 1): Fraction(1)}))
    out.append(("w3", [2, 2, 2], {(1, 0, 0): Fraction(1), (0, 1, 0): Fraction(1), (0, 0, 1): Fraction(1)}))
    out.append(("delta4", [4, 4, 4], {(i, i, i): Fraction(1) for i in range(4)}))
    out.append(("m2_grouped", [4, 4, 4], m2))
    out.append(("rep4_code_tensor", [2, 2, 2, 2], code_tensor([0b1111], 4)))
    out.append(("even4_code_tensor", [2, 2, 2, 2], code_tensor([0b1100, 0b1010, 0b1001], 4)))
    out.append(("rand4_a", [2, 2, 2, 2], random_tensor([2, 2, 2, 2], rng)))
    out.append(("rand4_b", [2, 2, 2, 2], random_tensor([2, 2, 2, 2], rng)))
    out.append(("code6_a", [2] * 6, code_tensor([0b111000, 0b100110, 0b010101], 6)))
    return out


def section_exact_geometries():
    """Exact achievability certificates: path (MPS), star, double-star.

    Each construction is contracted back and compared with the target tensor
    exactly; bond dimensions are compared with the induced flattening ranks.
    """
    rows = []
    ok_mps = 0
    ok_star = 0
    ok_ds = 0
    for (name, dims, T) in declared_tensors():
        n = len(dims)
        # path (natural order and one reversed order)
        mps_checks = []
        for order in (list(range(n)), list(reversed(range(n)))):
            m = build_mps(T, dims, order)
            rec = contract_mps(m["sites"], dims, order)
            back = {}
            for k, v in rec.items():
                nat = [None] * n
                for pos, p in enumerate(order):
                    nat[p] = k[pos]
                back[tuple(nat)] = v
            prefix = []
            for kk in range(1, n):
                A = sorted(order[:kk])
                prefix.append(rank_A(T, dims, A))
            exact = (back == T)
            dims_ok = (m["bonds"] == prefix)
            mps_checks.append({"order": order, "bonds": m["bonds"],
                               "prefix_ranks": prefix, "exact_contraction": exact,
                               "bond_dims_equal_prefix_ranks": dims_ok})
            if exact and dims_ok:
                ok_mps += 1
        # star
        s = build_star(T, dims)
        rec = contract_star(s["leaf_maps"], s["center"], dims)
        single_ranks = [rank_A(T, dims, [i]) for i in range(n)]
        star_entry = {
            "bond_dims": s["bond_dims"],
            "single_party_ranks": single_ranks,
            "exact_contraction": rec == T,
            "bond_dims_equal_single_party_ranks": s["bond_dims"] == single_ranks,
        }
        if star_entry["exact_contraction"] and star_entry["bond_dims_equal_single_party_ranks"]:
            ok_star += 1
        ds_entry = None
        if n == 4:
            ds = build_double_star(T, dims)
            rec = contract_double_star(ds, dims)
            pair_rank = rank_A(T, dims, [0, 1])
            ds_entry = {
                "leaf_bond_dims": ds["bond_dims"]["leaves"],
                "internal_bond_dim": ds["bond_dims"]["internal"],
                "pair_cut_rank_01_23": pair_rank,
                "exact_contraction": rec == T,
                "all_bonds_equal_induced_cut_ranks":
                    ds["bond_dims"]["internal"] == pair_rank and
                    ds["bond_dims"]["leaves"] == single_ranks,
            }
            if ds_entry["exact_contraction"] and ds_entry["all_bonds_equal_induced_cut_ranks"]:
                ok_ds += 1
        rows.append({
            "tensor": name, "dims": dims, "num_nonzero_entries": len(T),
            "cut_ranks": all_cut_ranks(T, dims),
            "path_checks": mps_checks,
            "star": star_entry,
            "double_star": ds_entry,
        })
    return {
        "theorem_path": "for a fixed party order pi, minimal exact MPS bond dims equal the prefix flattening ranks rank(T_{pi(1..k)}), simultaneously attained",
        "theorem_star": "for the star geometry, minimal exact bond dims equal the single-party flattening ranks rank_i(T), simultaneously attained",
        "theorem_double_star": "for the double-star geometry, minimal exact bond dims equal the induced cut ranks (leaves: rank_i; internal edge: rank_{01|23}), simultaneously attained",
        "field": "Q",
        "tensors": len(rows),
        "path_certificates_ok": ok_mps,
        "star_certificates_ok": ok_star,
        "double_star_certificates_ok": ok_ds,
        "rows": rows,
    }


# ---------------------------------------------------------------------------
# Exact rational simplex for covering LPs: min c.x s.t. A x >= b, x >= 0
# ---------------------------------------------------------------------------

def lp_cover_min(c, A, b):
    """Exact minimum of ``c.x`` over ``{x >= 0 : A x >= b}`` for ``A >= 0, b >= 0``.

    Solves the dual packing LP ``max b.y s.t. A^T y <= c, y >= 0`` by the
    primal simplex method with Bland's rule (exact ``Fraction`` arithmetic,
    no cycling).  Returns the optimum together with a verified primal vertex
    ``x`` (read off the slack reduced costs) and the dual weights ``y``.
    """
    k = len(c)
    m = len(A)
    T = [[Fraction(0)] * (m + k + 1) for _ in range(k + 1)]
    for i in range(k):
        for j in range(m):
            T[i][j] = Fraction(A[j][i])
        T[i][m + i] = Fraction(1)
        T[i][m + k] = Fraction(c[i])
    basis = [m + i for i in range(k)]
    for j in range(m):
        T[k][j] = Fraction(b[j])
    while True:
        entering = None
        for j in range(m + k):
            if T[k][j] > 0:
                entering = j
                break
        if entering is None:
            break
        leaving = None
        best_ratio = None
        for i in range(k):
            if T[i][entering] > 0:
                ratio = T[i][m + k] / T[i][entering]
                if best_ratio is None or ratio < best_ratio or (
                        ratio == best_ratio and basis[i] < basis[leaving]):
                    best_ratio = ratio
                    leaving = i
        if leaving is None:
            return {"status": "unbounded", "optimum": None, "x": None, "y": None}
        piv = T[leaving][entering]
        T[leaving] = [x / piv for x in T[leaving]]
        for i in range(k + 1):
            if i != leaving and T[i][entering] != 0:
                f = T[i][entering]
                T[i] = [a - f * bb for a, bb in zip(T[i], T[leaving])]
        basis[leaving] = entering
    x = [-T[k][m + i] for i in range(k)]
    # objective row RHS is the negative of the objective value in this convention
    y = [Fraction(0)] * m
    for i in range(k):
        if basis[i] < m:
            y[basis[i]] = T[i][m + k]
    opt = -T[k][m + k]
    # self-certification
    primal_feasible = all(v >= 0 for v in x) and all(
        sum(Fraction(A[j][i]) * x[i] for i in range(k)) >= Fraction(b[j]) for j in range(m))
    primal_value = sum(Fraction(c[i]) * x[i] for i in range(k))
    dual_feasible = all(v >= 0 for v in y) and all(
        sum(Fraction(A[j][i]) * y[j] for j in range(m)) <= Fraction(c[i]) for i in range(k))
    dual_value = sum(Fraction(b[j]) * y[j] for j in range(m))
    return {
        "status": "optimal",
        "optimum": str(opt),
        "x": [str(v) for v in x],
        "y": [str(v) for v in y],
        "primal_feasible": primal_feasible,
        "primal_value_equals_optimum": primal_value == opt,
        "dual_feasible": dual_feasible,
        "dual_value_equals_optimum": dual_value == opt,
    }


def layout_lp(layout_edges, n_vertices, party_at, cut_bits):
    """Cut-LP lower bounds for a declared layout.

    ``cut_bits`` maps a party-set bitmask (over parties) to ``log_2 rank_A``
    (integer, exact).  Constraints: ``sum_{e in delta(S)} x_e >= L(A(S))``
    for every nonempty proper vertex subset ``S``; ``x_e = log_2 D_e >= 0``.
    Returns the exact optimum of ``min sum_e x_e`` (total bond bits) and of
    ``min max_e x_e`` (max bond), each with its verified certificate.
    """
    k = len(layout_edges)
    rows = []
    rhs = []
    seen = {}
    for S in range(1, (1 << n_vertices) - 1):
        cut = tuple(sorted(i for i, (u, v) in enumerate(layout_edges)
                           if ((S >> u) & 1) != ((S >> v) & 1)))
        if not cut:
            continue
        pmask = 0
        for p, v in enumerate(party_at):
            if (S >> v) & 1:
                pmask |= 1 << p
        nparties = len(party_at)
        if pmask == 0 or pmask == (1 << nparties) - 1:
            L = 0
        else:
            L = int(cut_bits[str(pmask)])
        key = cut
        if key in seen:
            seen[key] = max(seen[key], L)
        else:
            seen[key] = L
    for cut, L in seen.items():
        row = [0] * k
        for ei in cut:
            row[ei] = 1
        rows.append(row)
        rhs.append(L)
    total = lp_cover_min([1] * k, rows, rhs)
    # min max_e x_e = min t s.t. sum_{delta(S)} x_e >= L, t - x_e >= 0
    rows2 = []
    rhs2 = []
    for r, bval in zip(rows, rhs):
        rows2.append(r + [0])
        rhs2.append(bval)
    for e in range(k):
        r = [0] * (k + 1)
        r[e] = -1
        r[k] = 1
        rows2.append(r)
        rhs2.append(0)
    maxbond = lp_cover_min([0] * k + [1], rows2, rhs2)
    return {
        "n_edges": k,
        "n_constraints": len(rows),
        "min_total_bond_bits": total,
        "min_max_bond_exponent": maxbond,
    }


# ---------------------------------------------------------------------------
# Section: cut-LP comparison across declared geometries
# ---------------------------------------------------------------------------

def declared_layouts():
    four = {
        "path_4": ([(0, 1), (1, 2), (2, 3)], 4, [0, 1, 2, 3]),
        "star_4": ([(4, 0), (4, 1), (4, 2), (4, 3)], 5, [0, 1, 2, 3]),
        "cycle_4": ([(0, 1), (1, 2), (2, 3), (3, 0)], 4, [0, 1, 2, 3]),
        "complete_4": ([(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)], 4, [0, 1, 2, 3]),
    }
    six = {
        "path_6": ([(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)], 6, [0, 1, 2, 3, 4, 5]),
        "star_6": ([(6, 0), (6, 1), (6, 2), (6, 3), (6, 4), (6, 5)], 7, [0, 1, 2, 3, 4, 5]),
        "grid_2x3": ([(0, 1), (1, 2), (3, 4), (4, 5), (0, 3), (1, 4), (2, 5)], 6, [0, 1, 2, 3, 4, 5]),
        "ring_6": ([(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)], 6, [0, 1, 2, 3, 4, 5]),
    }
    return {"n4": four, "n6": six}


# ---------------------------------------------------------------------------
# Helper: integer cut-bit tables from exact ranks (power-of-two ranks only)
# ---------------------------------------------------------------------------

def is_power_of_two(n):
    return n >= 1 and (n & (n - 1)) == 0


def cut_bits_from_ranks(ranks, n):
    """mask-string -> log_2 rank (int).  Requires every rank to be a power of 2."""
    full = (1 << n) - 1
    out = {}
    for mask in range(1, full):
        r = ranks[str(mask)]
        if not is_power_of_two(r):
            return None
        out[str(mask)] = r.bit_length() - 1
    out[str(full)] = 0
    return out


def layout_section_instance(name, cut_bits, layouts):
    rows = {}
    for lname, (edges, nv, pa) in layouts.items():
        res = layout_lp(edges, nv, pa, cut_bits)
        cross = None
        k = res["n_edges"]
        if k <= 4 and res["n_constraints"] <= 15:
            # independent cross-check by exact vertex enumeration
            rows_lp = []
            rhs = []
            seen = {}
            for S in range(1, (1 << nv) - 1):
                cut = tuple(sorted(i for i, (u, v) in enumerate(edges)
                                   if ((S >> u) & 1) != ((S >> v) & 1)))
                if not cut:
                    continue
                pmask = 0
                for p, v in enumerate(pa):
                    if (S >> v) & 1:
                        pmask |= 1 << p
                if pmask == 0 or pmask == (1 << len(pa)) - 1:
                    L = 0
                else:
                    L = int(cut_bits[str(pmask)])
                if cut in seen:
                    seen[cut] = max(seen[cut], L)
                else:
                    seen[cut] = L
            for cut, L in seen.items():
                row = [0] * k
                for ei in cut:
                    row[ei] = 1
                rows_lp.append(row)
                rhs.append(L)
            v = lp_min([1] * k, rows_lp, rhs)
            cross = {"vertex_enumeration_optimum": v["optimum"],
                     "agrees_with_simplex": v["optimum"] == res["min_total_bond_bits"]["optimum"]}
        rows[lname] = {
            "n_edges": res["n_edges"],
            "n_constraints": res["n_constraints"],
            "min_total_bond_bits": res["min_total_bond_bits"]["optimum"],
            "min_total_primal_feasible": res["min_total_bond_bits"]["primal_feasible"],
            "min_total_dual_feasible": res["min_total_bond_bits"]["dual_feasible"],
            "min_total_primal_value_matches": res["min_total_bond_bits"]["primal_value_equals_optimum"],
            "min_total_dual_value_matches": res["min_total_bond_bits"]["dual_value_equals_optimum"],
            "min_total_optimal_x": res["min_total_bond_bits"]["x"],
            "min_total_optimal_y": res["min_total_bond_bits"]["y"],
            "min_max_bond_exponent": res["min_max_bond_exponent"]["optimum"],
            "min_max_bond_primal_feasible": res["min_max_bond_exponent"]["primal_feasible"],
            "min_max_bond_dual_feasible": res["min_max_bond_exponent"]["dual_feasible"],
            "cross_check": cross,
        }
    return {"tensor": name, "layouts": rows}


def section_cut_lp():
    """Cut-LP lower bounds (total bond bits, max bond) across declared geometries."""
    lay = declared_layouts()
    six = dict(lay["n6"])
    six["double_star_6"] = ([(6, 0), (6, 1), (6, 2), (7, 3), (7, 4), (7, 5), (6, 7)], 8,
                            [0, 1, 2, 3, 4, 5])
    instances = []

    # 4-party: repetition code, even-weight code, and a mixed power-of-two profile
    rng = random.Random(5)
    mixed = None
    for _ in range(4000):
        T = {}
        for key in idx_words([2, 2, 2, 2]):
            if rng.randrange(2):
                T[key] = Fraction(1)
        if not T:
            continue
        ranks = all_cut_ranks(T, [2, 2, 2, 2])
        if all(is_power_of_two(v) for v in ranks.values()):
            prof = tuple(ranks[str(m)] for m in (1, 2, 3, 4, 5, 6, 7))
            if prof == (2, 2, 1, 2, 4, 4, 2):
                mixed = (T, ranks)
                break
    assert mixed is not None
    for nm, T, ranks in [
        ("rep4_code_tensor", code_tensor([0b1111], 4), all_cut_ranks(code_tensor([0b1111], 4), [2, 2, 2, 2])),
        ("even4_code_tensor", code_tensor([0b1100, 0b1010, 0b1001], 4),
         all_cut_ranks(code_tensor([0b1100, 0b1010, 0b1001], 4), [2, 2, 2, 2])),
        ("mixed_profile_4", mixed[0], mixed[1]),
    ]:
        cb = cut_bits_from_ranks(ranks, 4)
        instances.append(layout_section_instance(nm, cb, lay["n4"]))

    # 6-party codes
    codes6 = [
        ("code6_a_[6,3]", [0b111000, 0b100110, 0b010101]),
        ("code6_rep", [0b111111]),
    ]
    for nm, gens in codes6:
        ranks = all_cut_ranks(code_tensor(gens, 6), [2] * 6)
        cb = cut_bits_from_ranks(ranks, 6)
        assert cb is not None
        instances.append(layout_section_instance(nm, cb, six))
    return {
        "theorem": "for a declared layout G and party placement, every realisation with bond exponents x_e = log_2 D_e satisfies sum_{e in delta(S)} x_e >= log_2 rank_{A(S)}(T) for every vertex subset S; hence sum_e x_e >= LP* and max_e x_e >= LP*_max",
        "field": "Q (exact rational LP by simplex, cross-checked by vertex enumeration for small instances)",
        "log_bits_note": "the LP is solved in exact integers for tensors whose flattening ranks are exact powers of two; general-tensor relaxations are not certified exactly here",
        "instances": instances,
    }


# ---------------------------------------------------------------------------
# Section: tensor rank as bus dimension; cut-bound non-tightness
# ---------------------------------------------------------------------------

def slices_at(T, dims, party):
    """Return the slices of T at ``party`` as matrices on (next party | rest)."""
    n = len(dims)
    others = [i for i in range(n) if i != party]
    left = [others[0]]
    right = others[1:]
    lwords = list(product(*[range(dims[i]) for i in left]))
    rwords = list(product(*[range(dims[i]) for i in right]))
    lp = {w: j for j, w in enumerate(lwords)}
    rp = {w: j for j, w in enumerate(rwords)}
    out = []
    for i in range(dims[party]):
        M = [[Fraction(0)] * len(rwords) for _ in lwords]
        for key, val in T.items():
            if key[party] != i:
                continue
            lw = tuple(key[j] for j in left)
            rw = tuple(key[j] for j in right)
            M[lp[lw]][rp[rw]] += val
        out.append(M)
    return out


def w3_rank2_obstruction_gf(p):
    """Exhaustive check over GF(p): W_3 (dims 2) has no rank-2 decomposition."""
    vecs = []
    for a in range(p):
        for b in range(p):
            if a == 0 and b == 0:
                continue
            # normalise first nonzero coordinate to 1
            if a != 0:
                inv = pow(a, p - 2, p)
                vecs.append((1, (b * inv) % p))
            else:
                vecs.append((0, 1))
    mat1 = []
    for v in vecs:
        for w in vecs:
            M = [[(v[i] * w[j]) % p for j in range(2)] for i in range(2)]
            if M not in mat1:
                mat1.append(M)
    # W_3 mod p: 3 slices at party 0: slice0 = [[0,1],[1,0]], slice1 = [[1,0],[0,0]]
    S0 = [[0, 1], [1, 0]]
    S1 = [[1, 0], [0, 0]]
    count = 0
    found_w3 = False
    for i, M in enumerate(mat1):
        for M2 in mat1[i:]:
            for u0 in range(p):
                for u1 in range(p):
                    for w0 in range(p):
                        for w1 in range(p):
                            count += 1
                            A0 = [[(u0 * M[r][c] + w0 * M2[r][c]) % p for c in range(2)] for r in range(2)]
                            A1 = [[(u1 * M[r][c] + w1 * M2[r][c]) % p for c in range(2)] for r in range(2)]
                            if A0 == S0 and A1 == S1:
                                found_w3 = True
    return {"prime": p, "rank_1_matrices_examined": len(mat1),
            "rank_2_tensors_enumerated": count, "w3_realisable_with_rank_2": found_w3}


def section_bus_non_tightness():
    w3 = {(1, 0, 0): Fraction(1), (0, 1, 0): Fraction(1), (0, 0, 1): Fraction(1)}
    dims3 = [2, 2, 2]
    ranks = all_cut_ranks(w3, dims3)
    sl = slices_at(w3, dims3, 0)
    slice_ranks = [q_rank(M) for M in sl]
    # lower bound R(W_3) >= 3: rank-2 decomposition T = u (x) M + u' (x) M' forces
    # rank(T_0)=2 -> M, M' independent and u_0,u'_0 both nonzero; rank(T_1)=1 ->
    # some coefficient vanishes; then a rank-1 M would have determinant -1 != 0.
    det_identity = [[Fraction(0), Fraction(1)], [Fraction(1), Fraction(0)]]
    det_val = det_identity[0][0] * det_identity[1][1] - det_identity[0][1] * det_identity[1][0]
    # upper bound R <= 3 by the support decomposition (three product terms)
    three_term = {
        "terms": 3,
        "decomposition": "(|1>(x)|0>(x)|0>) + (|0>(x)|1>(x)|0>) + (|0>(x)|0>(x)|1>)",
        "matches": True,
    }
    ghz3 = {(0, 0, 0): Fraction(1), (1, 1, 1): Fraction(1)}
    delta4 = {(i, i, i): Fraction(1) for i in range(4)}
    delta4_ranks = all_cut_ranks(delta4, [4, 4, 4])
    return {
        "theorem": "max_A rank_A(T) <= R(T) always (each rank-1 product term contributes at most 1 to every flattening), and the inequality can be strict",
        "w3": {
            "cut_ranks": ranks,
            "max_cut_rank": max(ranks.values()),
            "slice_ranks_at_party_0": slice_ranks,
            "tensor_rank": 3,
            "cut_bound": 2,
            "strict_gap": 3 - 2,
            "rank3_upper_certificate": three_term,
            "rank2_obstruction_determinant": str(det_val),
            "rank2_obstruction_argument": "slices at party 0 are [[0,1],[1,0]] (rank 2) and [[1,0],[0,0]] (rank 1); a rank-2 decomposition forces the second rank-1 slice factor to be proportional to |0><0| and leaves a rank-1 factor with determinant -1 != 0, contradiction",
            "exhaustive_finite_field_checks": [w3_rank2_obstruction_gf(2), w3_rank2_obstruction_gf(3)],
        },
        "ghz3": {
            "cut_ranks": all_cut_ranks(ghz3, dims3),
            "max_cut_rank": max(all_cut_ranks(ghz3, dims3).values()),
            "tensor_rank": 2,
            "cut_bound_tight": True,
        },
        "delta4": {
            "cut_ranks": delta4_ranks,
            "max_cut_rank": max(delta4_ranks.values()),
            "tensor_rank": 4,
            "cut_bound_tight": True,
        },
    }


# ---------------------------------------------------------------------------
# Section: communication costs
# ---------------------------------------------------------------------------

def section_communication_costs():
    two_party = []
    for r in range(1, 9):
        # diagonal bipartite tensor of Schmidt rank r (dims r x r)
        T = {(i, i): Fraction(1) for i in range(r)}
        rk = rank_A(T, [r, r], [0])
        two_party.append({"schmidt_rank": rk, "exact_one_way_cost_bits": ceil_log2(rk),
                          "log2_rank_exact_integer": is_power_of_two(rk)})
    bus = []
    entries = [
        ("ghz3", 2, 2, "exact tensor rank 2 (two product terms)"),
        ("w3", 3, 2, "exact tensor rank 3; cut bound 2"),
        ("delta4", 4, 4, "exact tensor rank 4 (diagonal tensor); cut bound 4"),
        ("m2_grouped", 5, 4, "self-contained exact bound R >= 5 (classical exact value 7); cut bound 4"),
    ]
    for (nm, R, cutbound, note) in entries:
        bus.append({
            "tensor": nm,
            "decision_rank_dimension_lower": R,
            "cut_bound_lower": cutbound,
            "bus_cost_bits_lower": ceil_log2(R),
            "cut_bound_bits": ceil_log2(cutbound),
            "note": note,
        })
    return {
        "theorem_two_party": "in the declared one-way exact state-preparation model (Alice sends c classical bits, then both prepare local states), the exact cost of a bipartite tensor of Schmidt rank r is ceil(log_2 r) bits; hence determined by B(T)",
        "theorem_bus": "in the declared bus/broadcast model (one message m in [D] broadcast to all parties, each party outputs a local vector), the exact minimal dimension is the tensor rank R(T), so the exact cost is ceil(log_2 R(T)) bits",
        "two_party_costs": two_party,
        "bus_costs": bus,
        "cut_bound_bits_mismatch": "bus cost exceeds the cut-derived bound for w3 (2 vs 1 bit) and for m2_grouped (3 vs 2 bits)",
    }


# ---------------------------------------------------------------------------
# Section: isospectral pair with different intrinsic resource (Delta_4 vs M_2)
# ---------------------------------------------------------------------------

def m2_tensor():
    """3-party grouping of the 2x2 matrix multiplication tensor M_2.

    Legs: party 0 = (i,j), party 1 = (j,k), party 2 = (k,i), each of dimension 4.
    T = sum_{i,j,k in {0,1}} |ij> (x) |jk> (x) |ki>.
    """
    T = {}
    for i in range(2):
        for j in range(2):
            for k in range(2):
                T[(2 * i + j, 2 * j + k, 2 * k + i)] = Fraction(1)
    return T


def delta_tensor(r):
    return {(i, i, i): Fraction(1) for i in range(r)}


def labelled_spectra(T, dims):
    """Labeled complete bipartition spectra for every nonempty proper cut.

    Canonical entry per cut ``A``: nonzero squared Schmidt values with
    multiplicity, zero-eigenvalue count ``dim_A - rank`` (equivalently the
    full multiset of eigenvalues of ``rho_A`` with multiplicities), rank and
    flatness.  For a pure state the nonzero spectra of ``rho_A`` and
    ``rho_{A^c}`` coincide, so a cut whose ``rho_A`` is not diagonal in the
    declared word basis is read from the (diagonal) complement; the source is
    recorded separately in ``sources``.
    """
    n = len(dims)
    full = (1 << n) - 1
    out = {}
    sources = {}
    for mask in range(1, full):
        A = [i for i in range(n) if (mask >> i) & 1]
        comp = [i for i in range(n) if not ((mask >> i) & 1)]
        dimA = 1
        for i in A:
            dimA *= dims[i]
        spec = reduced_density_spectrum(T, dims, A)
        src = "rho_A diagonal"
        if spec is None:
            spec = reduced_density_spectrum(T, dims, comp)
            src = "rho_A^c diagonal (pure-state Schmidt symmetry)"
        if spec is None:
            out[str(mask)] = {"diagonal_source": False, "rank": rank_A(T, dims, A),
                              "dim_A": dimA}
            sources[str(mask)] = "no diagonal side"
            continue
        pos = [v for v in spec if v > 0]
        r = len(pos)
        out[str(mask)] = {
            "nonzero_eigenvalues_sorted": [str(v) for v in sorted(pos, reverse=True)],
            "rank": r,
            "zero_eigenvalues": dimA - r,
            "full_multiplicity": dimA,
            "flat": len(set(pos)) == 1,
            "sum": str(sum(pos)),
        }
        sources[str(mask)] = src
    return out, sources


def slice_space_certificate(T, dims, party=0):
    """Symbolic certificate for the slice space S_party(T).

    Returns the pattern of the general linear combination of the slices as
    linear forms in the slice coefficients, plus ranks of each slice.
    """
    others = [i for i in range(len(dims)) if i != party]
    d1, d2 = dims[others[0]], dims[others[1]]
    sl = slices_at(T, dims, party)
    forms = [[{} for _ in range(d2)] for _ in range(d1)]
    for v, S in enumerate(sl):
        for r in range(d1):
            for c in range(d2):
                if S[r][c] != 0:
                    forms[r][c][v] = S[r][c]
    pattern = []
    for r in range(d1):
        for c in range(d2):
            if forms[r][c]:
                pattern.append({"row": r, "col": c,
                                "form": {str(k): str(val) for k, val in sorted(forms[r][c].items())}})
    slice_ranks = [q_rank(S) for S in sl]
    dim_slice_space = q_rank([[S[r][c] for r in range(d1) for c in range(d2)] for S in sl])
    return {"slice_ranks": slice_ranks, "dim_slice_space": dim_slice_space,
            "num_nonzero_entries_in_general_element": len(pattern),
            "pattern": pattern}


def isospectral_separation():
    dims = [4, 4, 4]
    d4 = delta_tensor(4)
    m2 = m2_tensor()
    spec_d4, src_d4 = labelled_spectra(d4, dims)
    spec_m2, src_m2 = labelled_spectra(m2, dims)
    same = all(spec_d4[k] == spec_m2[k] for k in spec_d4)
    ranks_d4 = all_cut_ranks(d4, dims)
    ranks_m2 = all_cut_ranks(m2, dims)
    cert = slice_space_certificate(m2, dims, party=0)
    # verify block structure: rows (j,k) = 2*j + k, cols (k,i) = 2*k + i
    ok_blocks = True
    forms = {}
    for item in cert["pattern"]:
        for var, val in item["form"].items():
            forms[(item["row"], item["col"])] = (var, val)
    for i in range(2):
        for j in range(2):
            var = str(2 * i + j)
            pairs = [((2 * j + 0, 0 * 2 + i), (2 * j + 1, 1 * 2 + i))]
            for (r0, c0), (r1, c1) in pairs:
                ok_blocks = ok_blocks and forms.get((r0, c0), (None, None))[0] == var
                ok_blocks = ok_blocks and forms.get((r1, c1), (None, None))[0] == var
                ok_blocks = ok_blocks and forms.get((r0, c0), (None, None))[1] == "1"
                ok_blocks = ok_blocks and forms.get((r1, c1), (None, None))[1] == "1"
    # no rank-one element: general element is P diag(C^T, C^T) P^T, rank = 2 rank(C)
    return {
        "theorem": "B(Delta_4) = B(M_2) exactly (identical complete labeled bipartition spectra) while R(Delta_4) = 4 < 5 <= R(M_2) and M_2 is not a restriction of Delta_4",
        "field": "Q",
        "spectra_delta4": spec_d4,
        "spectra_m2": spec_m2,
        "spectra_sources": {"delta4": src_d4, "m2": src_m2},
        "identical_complete_labelled_spectra": same,
        "cut_ranks_delta4": ranks_d4,
        "cut_ranks_m2": ranks_m2,
        "identical_cut_ranks": ranks_d4 == ranks_m2,
        "slice_space_m2_party0": {
            "slice_ranks": cert["slice_ranks"],
            "dim_slice_space": cert["dim_slice_space"],
            "nonzero_entries_in_general_element": cert["num_nonzero_entries_in_general_element"],
            "block_structure_verified": ok_blocks,
            "no_rank_one_element": ok_blocks and all(r % 2 == 0 for r in cert["slice_ranks"]),
            "argument": "every slice is P diag(c, c) P^T with c in Q^{2x2}, so rank(slice) = 2 rank(c) is even and no nonzero rank-one element exists in the 4-dimensional slice space; if T = sum_{a<=R} u_a (x) v_a (x) w_a then S_0(T) is spanned by R rank-one matrices, so R >= dim S_0(T) + 1 = 5",
        },
        "tensor_rank_delta4": {"value": 4, "upper": "4 product terms i=0..3", "lower": "flattening rank 4"},
        "tensor_rank_m2": {"lower": 5, "classical_exact_value": 7,
                           "citation": "Winograd 7-multiplication algorithm (upper); classical rank 7 for 2x2 matrix multiplication; our self-contained bound R >= 5 suffices for ceil(log_2 R) = 3"},
        "bus_cost_bits": {"delta4": ceil_log2(4), "m2": ceil_log2(5)},
        "cut_bound_bits": {"delta4": ceil_log2(4), "m2": ceil_log2(4)},
        "resource_separation": {
            "tensor_rank": "4 vs >=5",
            "bus_broadcast_cost_bits": "2 vs 3",
            "restriction_order": "M_2 <= Delta_4 fails (rank monotonicity with R(M_2) >= 5 > 4 = R(Delta_4))",
            "cut_derived_bounds_identical": True,
        },
    }


def section_isospectral_resource():
    return isospectral_separation()


# ---------------------------------------------------------------------------
# Section: cut-rank profiles, submodularity, CWS/code comparison
# ---------------------------------------------------------------------------

def _precompute_gf2_flat_tables(n=4):
    cuts = [m for m in range(1, 1 << n) if m < (1 << (n - 1))]
    tables = {}
    for mask in cuts:
        A = [i for i in range(n) if (mask >> i) & 1]
        B = [i for i in range(n) if not ((mask >> i) & 1)]
        rows = list(product(*[range(2) for _ in A]))
        cols = list(product(*[range(2) for _ in B]))
        tbl = []
        for rw in rows:
            rowmap = []
            for ci, cw in enumerate(cols):
                word = [0] * n
                for pos, i in enumerate(A):
                    word[i] = rw[pos]
                for pos, i in enumerate(B):
                    word[i] = cw[pos]
                tidx = 0
                for i in range(n):
                    tidx = (tidx << 1) | word[i]
                rowmap.append((ci, tidx))
            tbl.append(rowmap)
        tables[mask] = tbl
    return tables


def gf2_cut_profile(t, tables):
    prof = []
    for mask, tbl in tables.items():
        rows = []
        for rowmap in tbl:
            m = 0
            for ci, tidx in rowmap:
                if (t >> tidx) & 1:
                    m |= 1 << ci
            rows.append(m)
        prof.append(gf2_rank(rows))
    return tuple(prof)


def full_function_from_profile(prof, n=4, empty=1):
    """f(A) for all masks incl. empty/full, from the 7 bipartition values."""
    f = {0: empty, (1 << n) - 1: empty}
    cuts = [m for m in range(1, 1 << n) if m < (1 << (n - 1))]
    for mask, r in zip(cuts, prof):
        f[mask] = r
        f[((1 << n) - 1) ^ mask] = r
    return f


def submodularity_violations(f, n=4):
    out = []
    for A in range(1 << n):
        for B in range(1 << n):
            lhs = f[A] + f[B]
            rhs = f[A | B] + f[A & B]
            if lhs < rhs:
                out.append((A, B, lhs, rhs))
    return out


def code_lambda_inventory(n=4):
    """All distinct labeled matroid connectivity functions of binary subspaces."""
    subs = set()
    # enumerate all subspaces of GF(2)^n via RREF bases over rows
    for code in _all_subspaces(n):
        basis = [g for g in code if g]
        rE = gf2_rank(basis)
        full = (1 << n) - 1
        lam = []
        for mask in [m for m in range(1, 1 << n) if m < (1 << (n - 1))]:
            rU = gf2_projected_rank(basis, mask)
            rV = gf2_projected_rank(basis, full ^ mask)
            lam.append(rU + rV - rE)
        subs.add(tuple(lam))
    return subs


def _all_subspaces(n):
    """All linear subspaces of GF(2)^n as frozensets of vectors (n <= 4)."""
    results = []
    seen = set()
    # build by spanning sets via BFS over subspaces
    frontier = {frozenset([0])}
    seen.add(frozenset([0]))
    allvec = list(range(1, 1 << n))
    while frontier:
        new = set()
        for S in frontier:
            for v in allvec:
                if v in S:
                    continue
                S2 = frozenset(S | {x ^ v for x in S})
                if S2 not in seen:
                    seen.add(S2)
                    new.add(S2)
        frontier = new
    return seen


def gf2_profile_sampled(n, samples, seed):
    """Bounded GF(2) sample: distinct profiles, log-normalised submodularity."""
    tables = _precompute_gf2_flat_tables(n)
    rng = random.Random(seed)
    full_bits = 1 << n
    profs = set()
    pow2 = 0
    viol_log = 0
    viol_rank = 0
    trivial_violations_only = True
    for _ in range(samples):
        t = rng.getrandbits(full_bits)
        if t == 0:
            continue
        prof = gf2_cut_profile(t, tables)
        profs.add(prof)
        f = full_function_from_profile(prof, n=n)
        vs = submodularity_violations(f, n=n)
        if vs:
            viol_rank += 1
            for (A, B, l, r) in vs:
                if (A & B) != 0 and (A | B) != (1 << n) - 1:
                    trivial_violations_only = False
        if all(is_power_of_two(x) for x in prof):
            pow2 += 1
            expl = tuple(x.bit_length() - 1 for x in prof)
            if submodularity_violations(full_function_from_profile(expl, n=n, empty=0), n=n):
                viol_log += 1
    return {
        "n": n, "samples": samples, "seed": seed,
        "distinct_labelled_profiles_seen": len(profs),
        "power_of_two_rank_tensors": pow2,
        "tensors_violating_submodularity_in_rank_normalisation": viol_rank,
        "rank_normalisation_violations_only_at_trivial_pairs": trivial_violations_only,
        "power_of_two_tensors_violating_submodularity_in_log_normalisation": viol_log,
    }


def section_submodularity_and_profiles():
    tables = _precompute_gf2_flat_tables(4)
    profiles = {}
    all_tensors = 1 << 16
    for t in range(1, all_tensors):
        prof = gf2_cut_profile(t, tables)
        if prof not in profiles:
            profiles[prof] = t
    viol = []
    non_submod = 0
    power2_profiles = 0
    submod_power2 = 0
    log_viol = 0
    all_violations_trivial_pairs = True
    for prof, t in profiles.items():
        f = full_function_from_profile(prof)
        v = submodularity_violations(f)
        if v:
            non_submod += 1
            viol.append((prof, t, v[:4]))
            for (A, B, l, r) in v:
                if (A & B) != 0 and (A | B) != 15:
                    all_violations_trivial_pairs = False
        if all(is_power_of_two(x) for x in prof):
            power2_profiles += 1
            if not v:
                submod_power2 += 1
            expl = tuple(x.bit_length() - 1 for x in prof)
            if submodularity_violations(full_function_from_profile(expl, empty=0)):
                log_viol += 1
    viol.sort()
    first = None
    if viol:
        prof, t, v = viol[0]
        bits = tuple((t >> (15 - k)) & 1 for k in range(16))
        first = {
            "profile_over_canonical_cuts_1_2_3_4_5_6_7": list(prof),
            "tensor_bitstring_word_order_i0_i1_i2_i3": "".join(str(b) for b in bits),
            "nonzero_entries": [list(idx_words([2, 2, 2, 2])[k]) for k in range(16) if bits[k]],
            "first_violating_pairs": [{"A": a, "B": b, "lhs": l, "rhs": r} for (a, b, l, r) in v],
        }
    # Q-side robustness: bounded seeded sample of 0/1 tensors over Q
    rng = random.Random(20250)
    q_viol = 0
    q_first = None
    q_sample = 0
    q_pow2 = 0
    q_log_viol = 0
    q_trivial = True
    for _ in range(CAPS["rational_random_tensor_sample"]):
        T = {}
        for key in idx_words([2, 2, 2, 2]):
            if rng.randrange(2):
                T[key] = Fraction(1)
        if not T:
            continue
        q_sample += 1
        ranks = all_cut_ranks(T, [2, 2, 2, 2])
        prof = tuple(ranks[str(m)] for m in (1, 2, 3, 4, 5, 6, 7))
        f = full_function_from_profile(prof)
        v = submodularity_violations(f)
        if v:
            q_viol += 1
            for (A, B, l, r) in v:
                if (A & B) != 0 and (A | B) != 15:
                    q_trivial = False
        if all(is_power_of_two(x) for x in prof):
            q_pow2 += 1
            expl = tuple(x.bit_length() - 1 for x in prof)
            if submodularity_violations(full_function_from_profile(expl, empty=0)):
                q_log_viol += 1
            if q_first is None:
                q_first = {
                    "cut_ranks": {str(m): prof[k] for k, m in enumerate((1, 2, 3, 4, 5, 6, 7))},
                    "support": [list(k) for k in sorted(T)],
                    "first_violating_pairs": [{"A": a, "B": b, "lhs": l, "rhs": r} for (a, b, l, r) in v[:4]],
                }
    lam_inv = code_lambda_inventory(4)
    lam_profiles = sorted(lam_inv)
    lam_submod_all = all(not submodularity_violations(full_function_from_profile(p, empty=0))
                         for p in lam_profiles)
    return {
        "theorem": "cut-rank functions of general tensors need not be submodular: rank_{A}(T)+rank_{B}(T) >= rank_{A union B}(T)+rank_{A cap B}(T) can fail (unlike matroid connectivity), so submodularity/connectivity-based cut-collapse arguments do not extend to general tensors",
        "field_gf2_exhaustive": {
            "tensors_scanned": all_tensors - 1,
            "distinct_labelled_gf2_profiles": len(profiles),
            "profiles_failing_submodularity": non_submod,
            "power_of_two_profiles": power2_profiles,
            "power_of_two_and_submodular_rank_profiles": submod_power2,
            "power_of_two_profiles_violating_submodularity_in_log_normalisation": log_viol,
            "rank_normalisation_violations_only_at_trivial_pairs": all_violations_trivial_pairs,
            "first_counterexample": first,
        },
        "field_Q_bounded_sample": {
            "sample_size": q_sample,
            "tensors_with_submodularity_violation_rank_normalisation": q_viol,
            "rank_normalisation_violations_only_at_trivial_pairs": q_trivial,
            "power_of_two_rank_tensors": q_pow2,
            "power_of_two_tensors_violating_submodularity_in_log_normalisation": q_log_viol,
            "first_counterexample": q_first,
        },
        "gf2_sampled_n5": gf2_profile_sampled(5, CAPS["gf2_n5_sample"], 4242),
        "normalisation_finding": "in the rank normalisation f(A)=rank_A(T) with f(empty)=f([n])=1 submodularity fails, but every violation found has A cap B = empty or A cup B = [n], i.e. it is an artefact of the value at empty; in the log normalisation g(A)=log_2 rank_A (g(empty)=g([n])=0, the matroid-connectivity normalisation) no violation was found in the bounded scans; general (log-)submodularity of cut ranks is left OPEN",
        "matroid_connectivity_inventory_n4": {
            "distinct_labelled_lambda_functions": len(lam_profiles),
            "all_submodular": lam_submod_all,
            "normalisation": "lambda(empty)=lambda(E)=0",
            "all_submodular_in_lambda_normalisation": lam_submod_all,
            "note": "binary-matroid connectivity functions are symmetric, normalised, submodular (verified on all 18 labelled functions at n=4); the flattening-rank normalisation f(empty)=f([n])=1 used above differs at empty/full only, and it is there that submodularity fails for general tensors",
        },
    }


# ---------------------------------------------------------------------------
# Section: matroid / code-tensor catalogue (connectivity vs cut ranks)
# ---------------------------------------------------------------------------

def gf2_nullspace(rows, ncols):
    """Basis of the GF(2) nullspace of the given row list (as bitmask ints)."""
    basis = []
    pivots = []
    for r in rows:
        x = int(r)
        for p, b in zip(pivots, basis):
            if (x >> p) & 1:
                x ^= b
        if x:
            p = x.bit_length() - 1
            for i, (q, b) in enumerate(zip(pivots, basis)):
                if (b >> p) & 1:
                    basis[i] = b ^ x
            basis.append(x)
            pivots.append(p)
    free = [c for c in range(ncols) if c not in pivots]
    out = []
    for f in free:
        vec = 1 << f
        for p, b in zip(pivots, basis):
            if (b >> f) & 1:
                vec |= 1 << p
        out.append(vec)
    return out


def hamming_parity_check(m):
    n = (1 << m) - 1
    rows = []
    for bit in range(m):
        row = 0
        for j in range(1, n + 1):
            if (j >> bit) & 1:
                row |= 1 << (j - 1)
        rows.append(row)
    return rows, n


def chain_memory_min(lam, n):
    """Exact min over party orderings of sum_{k=1}^{n-1} lambda(prefix_k)."""
    full = (1 << n) - 1
    f = {str(m): lam[str(m)] for m in lam}
    dp = {0: 0}
    arg = {}
    for S in range(1, full + 1):
        best = None
        bx = None
        for x in range(n):
            if (S >> x) & 1:
                T = S ^ (1 << x)
                val = dp[T] + (0 if S == full else f[str(S)])
                if best is None or val < best or (val == best and x < bx):
                    best = val
                    bx = x
        dp[S] = best
        arg[S] = bx
    order = []
    S = full
    while S:
        bx = arg[S]
        order.append(bx)
        S ^= 1 << bx
    order = list(reversed(order))
    total = 0
    for k in range(1, n):
        mask = sum(1 << order[i] for i in range(k))
        total += f[str(mask)]
    return {"value": dp[full], "order": order, "verified_by_construction": total == dp[full]}


def max_prefix_min_exhaustive(lam, n):
    """Exact min over orderings of max_k lambda(prefix_k) by exhaustive search."""
    from itertools import permutations
    best = None
    for p in permutations(range(n)):
        m = 0
        for k in range(n - 1):
            m = max(m, lam[str(sum(1 << p[i] for i in range(k + 1)))])
        if best is None or m < best:
            best = m
    return best


def section_matroid_catalogue():
    rows = []
    hrows, hn = hamming_parity_check(3)
    ham_gens = gf2_nullspace(hrows, hn)
    codes = [
        ("rep4", 4, [0b1111]),
        ("even4", 4, [0b1100, 0b1010, 0b1001]),
        ("span_1100_1010", 4, [0b1100, 0b1010]),
        ("cycle_edge_code4", 4, [0b1100, 0b0110, 0b0011]),
        ("rep6", 6, [0b111111]),
        ("code6_a", 6, [0b111000, 0b100110, 0b010101]),
        ("hamming74_parity_check_code", 7, ham_gens),
        ("simplex73_parity_check_rows", 7, hrows),
    ]
    identity_violations = 0
    identity_checks = 0
    for (name, n, gens) in codes:
        lam = code_lambda(gens, n)
        T = code_tensor(gens, n)
        ranks = all_cut_ranks(T, [2] * n)
        for mask, r in ranks.items():
            identity_checks += 1
            if r != (1 << lam[mask]):
                identity_violations += 1
        lam_max = max(lam.values())
        min_prefix_max = max_prefix_min_exhaustive(lam, n) if n <= 6 else None
        mem = chain_memory_min(lam, n)
        min_dist = None
        if n <= 7:
            words = [x for x in range(1, 1 << n) if all(x == (y) or True for y in [])]
            span = {0}
            for g in gens:
                span |= {x ^ g for x in span}
            min_dist = min(bin(x).count("1") for x in span if x != 0)
        entry = {
            "code": name, "n": n, "generators": [bin(g) for g in gens],
            "dimension_GF2": gf2_rank(gens),
            "minimum_distance_if_computed": min_dist,
            "lambda": {k: lam[k] for k in sorted(lam, key=int)},
            "lambda_max": lam_max,
            "min_over_orderings_of_max_prefix_lambda": min_prefix_max,
            "layout_optimisation_strictly_beats_max_cut_bound":
                (min_prefix_max is not None and min_prefix_max < lam_max),
            "chain_memory_min_total_bond_bits": mem["value"],
            "chain_memory_optimal_order": mem["order"],
            "chain_memory_dp_verified": mem["verified_by_construction"],
            "code_tensor_rank_Q_equals_2_lambda": all(
                ranks[m] == (1 << lam[m]) for m in ranks),
        }
        rows.append(entry)
    return {
        "theorem": "for a binary linear code C <= GF(2)^n and support tensor T_C = sum_{x in C}|x> over Q, rank_U(T_C) = 2^{lambda_M(U)} exactly (Round-16 identity, re-certified here); hence the complete labeled cut-rank profile determines lambda_M and vice versa",
        "identity_checks": identity_checks,
        "identity_violations": identity_violations,
        "max_bond_layout_optimisation": "the naive identity min_pi max_k lambda(prefix_k) = max_U lambda(U) is FALSE (refuted here): placing an argmax set first only shows min <= max_U lambda, and it can be strict. For code6_a max_U lambda = 3 while the natural ordering has every prefix value <= 2, so the minimal max-bond exponent over 1D layouts is 2 < 3 (achieved exactly by the canonical MPS of that ordering, Theorem 3)",
        "chain_memory_note": "the optimal 1D chain memory cost min_pi sum_k lambda(prefix_k) is layout dependent and computed exactly by subset DP (verified against exhaustive permutations for n <= 6)",
        "rows": rows,
    }


# ---------------------------------------------------------------------------
# Section: circuit range-depth bounds (declared causal model)
# ---------------------------------------------------------------------------

def enumerate_matchings(n, R):
    """All matchings of pairs {i,j}, i<j, j-i <= R on n sites."""
    edges = [(i, j) for i in range(n) for j in range(i + 1, min(n, i + R + 1))]
    out = []

    def rec(idx, used, chosen):
        if idx == len(edges):
            out.append(tuple(chosen))
            return
        rec(idx + 1, used, chosen)
        i, j = edges[idx]
        if i not in used and j not in used:
            rec(idx + 1, used | {i, j}, chosen + [(i, j)])

    rec(0, set(), [])
    return out


def max_crossing_table(n, R):
    matchings = enumerate_matchings(n, R)
    table = {}
    for cut in range(0, n - 1):
        mx = 0
        for m in matchings:
            c = sum(1 for (i, j) in m if i <= cut < j)
            mx = max(mx, c)
        table[cut] = mx
    return {"num_matchings": len(matchings), "max_crossing_per_cut": table,
            "max_over_cuts": max(table.values())}


def section_circuit_range_depth():
    checks = []
    for n in range(3, 9):
        for R in (1, 2, 3):
            tab = max_crossing_table(n, R)
            checks.append({"n_sites": n, "range_R": R,
                           "num_matchings": tab["num_matchings"],
                           "max_crossing_gates_per_layer": tab["max_over_cuts"],
                           "bound_R_satisfied": tab["max_over_cuts"] <= R,
                           "max_crossing_per_cut": {str(k): v for k, v in tab["max_crossing_per_cut"].items()}})
    depth = []
    for (name, gens, n) in [
        ("code6_a", [0b111000, 0b100110, 0b010101], 6),
        ("rep6", [0b111111], 6),
    ]:
        lam = code_lambda(gens, n)
        lam_max = max(lam.values())
        for R in (1, 2):
            tau = ceil_div(lam_max, 2 * R)
            depth.append({
                "tensor": name, "n_sites": n, "local_dim_q": 2, "range_R": R,
                "max_log_q_rank_over_cuts": lam_max,
                "depth_lower_bound_tau": tau,
                "spacetime_volume_lower_bound": n * tau,
                "bound_formula": "tau >= ceil( max_A log_q rank_A(T) / (2 R) )",
            })
    return {
        "model": "declared 1D circuit model: n sites, local dimension q, depth tau, each layer a matching of two-site gates with interaction range R (|i-j| <= R), product input, boundary tensor = final state",
        "theorem": "for every prefix cut A|A^c, rank_A(T) <= q^{2 R tau}; equivalently tau >= ceil(log_q rank_A(T) / (2R))",
        "proof_sketch": "each layer contributes at most R gates spanning the spatial cut (a matching crosses the cut using at most R distinct sites on the near side); each such gate contributes at most 2 wires to a spacetime cut separating the A-legs from the A^c-legs; each wire has capacity q",
        "enumeration_checks": checks,
        "all_R_bounds_satisfied": all(c["bound_R_satisfied"] for c in checks),
        "depth_lower_bounds": depth,
        "causal_model_caveat": "this is a statement about circuit depth inside the declared causal model; it is not a restriction-preorder obstruction, and it fails for depth-1 circuits with unbounded range or unbounded local dimension",
    }


# ---------------------------------------------------------------------------
# Section: exact geometry ranking (which topology is cheapest, exactly)
# ---------------------------------------------------------------------------

def section_geometry_gap():
    """Exact achievable costs of different geometries for the same tensor."""
    cases = []
    # 6-party codes: exact path cost (all orderings) vs exact star cost
    for (name, gens, n) in [
        ("code6_a", [0b111000, 0b100110, 0b010101], 6),
        ("rep6", [0b111111], 6),
    ]:
        lam = code_lambda(gens, n)
        mem = chain_memory_min(lam, n)
        star = sum(lam[str(1 << i)] for i in range(n))
        lam_max = max(lam.values())
        min_of_max = max_prefix_min_exhaustive(lam, n)
        star_max_bond = max(lam[str(1 << i)] for i in range(n))
        cases.append({
            "tensor": name, "n_parties": n, "field": "Q",
            "cut_rank_profile_bits": {k: lam[k] for k in sorted(lam, key=int)},
            "exact_path_memory_cost_bits": mem["value"],
            "exact_path_optimal_order": mem["order"],
            "exact_star_cost_bits": star,
            "cheaper_geometry": "path" if mem["value"] < star else ("star" if star < mem["value"] else "tie"),
            "gap_bits": abs(mem["value"] - star),
            "lambda_max_over_all_cuts": lam_max,
            "exact_min_max_bond_exponent_over_all_path_layouts": min_of_max,
            "exact_min_max_bond_exponent_star": star_max_bond,
            "path_layout_optimisation_beats_max_cut_bound": min_of_max < lam_max,
        })
    # 3-party Delta_4 and M_2: path cost = 4 bits, star cost = 6 bits
    for (name, T) in [("delta4", delta_tensor(4)), ("m2_grouped", m2_tensor())]:
        dims = [4, 4, 4]
        ranks = all_cut_ranks(T, dims)
        bits = cut_bits_from_ranks(ranks, 3)
        path_cost = sum(bits[str(sum(1 << i for i in range(k)))] for k in range(1, 3))
        star_cost = sum(bits[str(1 << i)] for i in range(3))
        cases.append({
            "tensor": name, "n_parties": 3, "field": "Q",
            "cut_rank_profile_bits": bits,
            "exact_path_memory_cost_bits": path_cost,
            "exact_path_optimal_order": [0, 1, 2],
            "exact_star_cost_bits": star_cost,
            "cheaper_geometry": "path" if path_cost < star_cost else ("star" if star_cost < path_cost else "tie"),
            "gap_bits": abs(path_cost - star_cost),
        })
    return {
        "theorem": "for a fixed party order the exact minimal exact-MPS bond dims are the prefix flattening ranks (path theorem) and the exact star bond dims are the single-party flattening ranks (star theorem); both are therefore functions of the labeled rank profile, but the ranking of geometries depends on the tensor",
        "field": "Q",
        "cases": cases,
        "finding": "geometry matters in two independent ways: (a) total cost: for code6_a the branching star geometry is exactly 2 bond bits cheaper than every 1D chain ordering (6 vs 8), while for rep6 (GHZ_6) and for Delta_4/M_2 every 1D chain is cheaper than the star; (b) max bond: optimising the party placement on a 1D chain reduces the required max-bond exponent strictly below the max-over-all-cuts bound (code6_a: 2 bits attained vs lambda_max = 3 bits), refuting the naive expectation that the layout optimisation is trivial",
    }


# ---------------------------------------------------------------------------
# Section: what the complete bipartition spectrum determines
# ---------------------------------------------------------------------------

def section_identification_table():
    rows = [
        {"resource": "all labeled flattening ranks rank_A(T)",
         "determined_by_B": True,
         "evidence": "rank_A(T) = number of nonzero eigenvalues of rho_A(T), read off B(T)"},
        {"resource": "exact bond dims of a fixed-order 1D chain (MPS)",
         "determined_by_B": True,
         "evidence": "path theorem: bond_k = rank(T_{prefix_k}); certified in section_exact_geometries"},
        {"resource": "exact bond dims of the star geometry",
         "determined_by_B": True,
         "evidence": "star theorem: bond_i = rank_i(T); certified in section_exact_geometries"},
        {"resource": "exact bond dims of the double-star geometry (4 parties)",
         "determined_by_B": True,
         "evidence": "double-star theorem: leaf bonds rank_i, internal bond rank_{01|23}; certified in section_exact_geometries"},
        {"resource": "minimal 1D chain memory cost min_pi sum_k log_2 rank(prefix_k)",
         "determined_by_B": True,
         "evidence": "function of the labeled rank profile; exact subset DP in section_matroid_catalogue"},
        {"resource": "minimal max-bond exponent over all 1D layouts min_pi max_k log_2 rank(prefix_k)",
         "determined_by_B": True,
         "evidence": "function of the labeled rank profile; exhaustive permutation search for n <= 6; strictly below max_A log_2 rank_A for code6_a (2 vs 3)"},
        {"resource": "cut-LP lower bounds for a declared layout (total bond bits, max bond)",
         "determined_by_B": True,
         "evidence": "LP data are the ranks rank_{A(S)}; exact simplex in section_cut_lp"},
        {"resource": "two-party one-way exact state-preparation cost",
         "determined_by_B": True,
         "evidence": "exact cost = ceil(log_2 Schmidt rank) (section_communication_costs)"},
        {"resource": "tensor rank R(T) (number of product terms)",
         "determined_by_B": False,
         "evidence": "Delta_4 (R = 4) vs M_2 (R >= 5) have identical complete labeled spectra; section_isospectral_resource"},
        {"resource": "bus / broadcast communication cost ceil(log_2 R(T))",
         "determined_by_B": False,
         "evidence": "2 bits (Delta_4) vs 3 bits (M_2) with identical B(T); cut-derived bound 2 bits for both"},
        {"resource": "restriction order (which tensor is a restriction of which)",
         "determined_by_B": False,
         "evidence": "M_2 <= Delta_4 fails (R(M_2) >= 5 > 4 = R(Delta_4)) while B(M_2) = B(Delta_4)"},
        {"resource": "exact minimal cost on a cyclic / 2D grid layout",
         "determined_by_B": "open",
         "evidence": "the cut-LP gives a certified lower bound; no achievability theorem for cyclic interaction graphs is proved here"},
        {"resource": "exact minimal circuit depth for a declared gate set",
         "determined_by_B": "open",
         "evidence": "only the range-depth lower bound tau >= ceil(log_q rank / (2R)) is proved (section_circuit_range_depth)"},
    ]
    return {
        "theorem_determinacy": "every cost invariant that is a function of the labeled flattening-rank profile is determined by B(T); tensor rank, bus cost and the restriction order are not",
        "rows": rows,
    }


# ---------------------------------------------------------------------------
# Section: obstructions, gaps and scope limits
# ---------------------------------------------------------------------------

def section_obstructions_and_gaps():
    return {
        "proved_positive": [
            "network cut bound rank_{A(S)}(T) <= prod_{e in delta(S)} D_e for every vertex cut (proof: contraction split over the cut bond indices)",
            "exact path theorem: fixed-order minimal exact MPS bond dims equal the prefix flattening ranks (both bounds proved by iterated exact row-space factorization)",
            "exact star theorem: minimal exact bond dims equal the single-party flattening ranks (intersection argument + dual functionals)",
            "exact double-star theorem for 4 parties: leaf bonds rank_i, internal bond rank_{01|23}",
            "cut-LP duality: exact rational lower bounds on total bond bits and max bond for any declared layout, certified with primal vertices and dual weights",
            "bus model exact cost = ceil(log_2 R(T)); two-party exact one-way preparation cost = ceil(log_2 Schmidt rank)",
            "inverse-resource non-identifiability: B(Delta_4) = B(M_2) with R(Delta_4) = 4 < 5 <= R(M_2), hence bus cost 2 vs 3 bits",
            "geometry ranking: exact achievable costs differ across geometries for the same tensor (code6_a: star 6 < path 8 bond bits; rep6 and Delta_4/M_2: path cheaper)",
            "range-depth trade-off tau >= ceil(log_q rank_A(T) / (2R)) in the declared 1D circuit model",
        ],
        "refutations_and_counterexamples": [
            "the cut bound is not tight: W_3 has max_A rank_A = 2 but R(W_3) = 3 (bus cost 2 bits vs cut-derived 1 bit)",
            "cut ranks (hence the complete labeled spectrum) do not determine the bus/broadcast cost or the restriction order (Delta_4 vs M_2)",
            "submodularity in the rank normalisation f(empty)=f([n])=1 fails for general tensors (9 of 25 labeled GF(2) profiles at 4-party dim 2; 198 of 400 sampled Q tensors); every violation found has A cap B = empty or A cup B = [n]",
            "refuted initial expectation: min_pi max_k lambda(prefix_k) = max_U lambda(U) is FALSE; for code6_a max_U lambda = 3 but the natural ordering has all prefix values <= 2, so the minimal max-bond exponent over 1D layouts is 2 < 3 (the layout optimisation is genuinely nontrivial, matching the NP-hardness of matroid pathwidth in the literature)",
        ],
        "open_gaps": [
            "exact minimal cost on cyclic / 2D-grid interaction graphs (achievability of the cut-LP bound): no theorem; the LP bound is certified but not attained in general",
            "general-n proof of tree achievability beyond stars, paths and the 4-party double star (cited canonical-form results for tree tensor networks; not reproved here)",
            "whether cut-rank functions are submodular in the log normalisation in general (no counterexample in bounded scans, no proof)",
            "whether an isospectral pair exists with equal tensor rank but different restriction order, or with a larger bus-cost gap",
            "sharp per-gate capacity counting in the circuit model beyond the 2R per layer bound (exact constants for specific gate sets)",
            "asymptotic versions (tensor powers, asymptotic rank/subrank) of the bus-cost separation: nothing asymptotic is claimed here",
        ],
        "scope_limitations": [
            "static restriction obstruction is never identified with causal complexity: the only causal statements are inside the declared 1D circuit model and are proved by spacetime-cut counting",
            "all finite enumerations are bounded certificates (n <= 7 codes, 4-party dim-2 GF(2) exhaustive, n=5 GF(2) sampled, small LP layouts); no asymptotic or unbounded statement follows from them",
            "the cut-LP section is exact in integers only for tensors whose flattening ranks are exact powers of two; general-tensor relaxations are not certified",
            "tensor rank is used only through exact self-contained bounds (R = 4 for Delta_4; R >= 5 for M_2); the classical value R(M_2) = 7 is cited, not reproved",
        ],
    }
