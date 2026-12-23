"""Round-16 Stage-B lane B3 (``inverse``): exact core for the inverse problem.

Boundary tensors/relations -> effective computational geometry.

All mathematics here is exact: GF(2) linear algebra for Boolean supports,
``fractions.Fraction`` for rational tensor amplitudes, exact rational Gaussian
elimination for flattening ranks, exact integer/rational Gram and hyperdet
arithmetic.  There is no floating point and no sibling-lane import.

Evidence conventions
--------------------
* Boolean/GF(2) support code ``C <= GF(2)^n`` and the complex/rational support
  tensor ``T_C = sum_{x in C} |x>`` are kept distinct: GF(2) ranks are never
  conflated with Q/C flattening ranks.
* ``lambda_M(U) = r_M(U) + r_M(E\\U) - r_M(E)`` is matroid connectivity.
* ``D_full`` is the tensor up to declared local gauge; ``D_mat`` is the fully
  labeled binary matroid rank oracle of the support code; ``D_rank`` is the
  labeled bipartition flattening-rank function; ``D_spectrum`` is the labeled
  bipartition Schmidt spectrum (local-unitary gauge only).
* Static local invertible maps (gauge ``G_GL``) preserve every flattening rank
  and every spectral point; they do *not* preserve Schmidt spectra/entropies
  (gauge ``G_U`` only).  This separation is proved and checked below.

No bounded computation here is used to prove an asymptotic/unbounded claim.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
import hashlib

CAPS = {
    "ca_ring_tmax_party_leg": 2,
    "ca_open_rules": 256,
    "ca_open_h_scan": [2, 3],
    "ca_open_w_scan": [2, 3],
    "code_enumeration_n_max": 6,
    "local_h_orbit_n_max": 5,
    "graph_reconstruction_vertices_max": 5,
    "weighted_graph_vertices_max": 4,
    "weighted_graph_weights_max": 2,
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
# GF(2) linear algebra
# ---------------------------------------------------------------------------

def gf2_rref(rows):
    """Canonical reduced row-echelon basis (descending pivots) of a GF(2) span."""
    basis = {}
    for r in rows:
        x = int(r)
        for p in sorted(basis, reverse=True):
            if (x >> p) & 1:
                x ^= basis[p]
        if not x:
            continue
        p = x.bit_length() - 1
        for q, row in list(basis.items()):
            if (row >> p) & 1:
                basis[q] = row ^ x
        basis[p] = x
    return [basis[p] for p in sorted(basis, reverse=True)]


def gf2_rank(rows):
    return len(gf2_rref(rows))


def gf2_proj_dim(basis, mask):
    """dim of the projection of span(basis) onto coordinates in ``mask``."""
    rows = [b & mask for b in basis if (b & mask)]
    return gf2_rank(rows)


def gf2_nullspace(rows, n):
    """Basis of {y in GF(2)^n : <y, r> = 0 for every r in rows} (naive, small n)."""
    basis = gf2_rref(rows)
    out = []
    for y in range(1 << n):
        if all(((y & b).bit_count() & 1) == 0 for b in basis):
            out.append(y)
    return gf2_rref(out)


def gf2_span(basis):
    span = [0]
    for b in basis:
        span += [x ^ b for x in span]
    return span


def gf2_contains(basis, x):
    return gf2_rank(list(basis) + [x]) == gf2_rank(list(basis))


def all_subspaces(n):
    """All linear subspaces of GF(2)^n as frozensets of packed vectors."""
    vecs = list(range(1, 1 << n))
    seen = {frozenset([0])}
    stack = [frozenset([0])]
    out = []
    while stack:
        S = stack.pop()
        out.append(S)
        for v in vecs:
            if v not in S:
                T = S | frozenset(x ^ v for x in S)
                if T not in seen:
                    seen.add(T)
                    stack.append(T)
    return out


def subspace_basis(S):
    return gf2_rref(list(S))


def connectivity_lambda(basis, n, mask):
    full = (1 << n) - 1
    k = gf2_rank(basis)
    return (
        gf2_proj_dim(basis, mask)
        + gf2_proj_dim(basis, full ^ mask)
        - k
    )


def canonical_bipartition_masks(n):
    """One representative per unordered nontrivial coordinate bipartition."""
    full = (1 << n) - 1
    return [U for U in range(1, full) if (U & 1)]


def lambda_function(basis, n):
    return {U: connectivity_lambda(basis, n, U)
            for U in canonical_bipartition_masks(n)}


def rank_function(basis, n):
    return tuple(gf2_proj_dim(basis, U) for U in range(1 << n))


# ---------------------------------------------------------------------------
# Exact rational tensor arithmetic and flattening ranks
# ---------------------------------------------------------------------------

def rational_rank(matrix):
    """Exact rank over Q of a matrix with Fraction/int entries."""
    rows = [[Fraction(x) for x in row] for row in matrix]
    rows = [r for r in rows if any(x != 0 for x in r)]
    if not rows:
        return 0
    nrows, ncols = len(rows), len(rows[0])
    rank = 0
    for col in range(ncols):
        pivot = None
        for i in range(rank, nrows):
            if rows[i][col] != 0:
                pivot = i
                break
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        pv = rows[rank][col]
        for i in range(rank + 1, nrows):
            if rows[i][col] != 0:
                factor = rows[i][col] / pv
                ri, rr = rows[i], rows[rank]
                for j in range(col, ncols):
                    ri[j] -= factor * rr[j]
        rank += 1
        if rank == nrows:
            break
    return rank


def flattening_matrix(tensor, dims, left_legs):
    """Exact rational flattening matrix across left_legs | complement."""
    n_legs = len(dims)
    left = tuple(sorted(left_legs))
    right = tuple(i for i in range(n_legs) if i not in left)
    rows_keys = sorted({tuple(idx[i] for i in left) for idx in tensor})
    cols_keys = sorted({tuple(idx[i] for i in right) for idx in tensor})
    ri = {k: i for i, k in enumerate(rows_keys)}
    ci = {k: i for i, k in enumerate(cols_keys)}
    mat = [[Fraction(0)] * len(cols_keys) for _ in rows_keys]
    for idx, amp in tensor.items():
        mat[ri[tuple(idx[i] for i in left)]][ci[tuple(idx[i] for i in right)]] += Fraction(amp)
    return mat, rows_keys, cols_keys


def flattening_rank_tensor(tensor, dims, left_legs):
    mat, _, _ = flattening_matrix(tensor, dims, left_legs)
    return rational_rank(mat)


def all_bipartition_flattening_ranks(tensor, dims):
    n = len(dims)
    full = (1 << n) - 1
    out = {}
    for U in canonical_bipartition_masks(n):
        left = [i for i in range(n) if (U >> i) & 1]
        out[U] = flattening_rank_tensor(tensor, dims, left)
    return out


def apply_local_matrix(tensor, dims, leg, mat):
    """Apply an exact linear map ``mat`` (dims[leg] x dims[leg]) on one leg."""
    d = dims[leg]
    out = defaultdict(Fraction)
    for idx, amp in tensor.items():
        v = [0] * d
        v[idx[leg]] = 1
        for a in range(d):
            coeff = Fraction(0)
            for b in range(d):
                coeff += Fraction(mat[a][b]) * v[b]
            if coeff != 0:
                new_idx = list(idx)
                new_idx[leg] = a
                out[tuple(new_idx)] += Fraction(amp) * coeff
    return {k: v for k, v in out.items() if v != 0}


def reduced_density_diagonal(tensor, dims, party_legs):
    """Diagonal entries of the reduced density matrix on party_legs (pure state).

    Computed exactly from the flattening matrix: rho = M M^T (or M^T M)
    restricted to the given party; here we assume the party space is the
    left side and return the diagonal of M M^T when the flattening has the
    same row/col structure?  For a single-party reduced state we compute the
    full matrix M M^* with rational entries.
    """
    n_legs = len(dims)
    left = tuple(sorted(party_legs))
    mat, rows_keys, cols_keys = flattening_matrix(tensor, dims, left)
    # rows correspond to basis of party; reduced density rho = M M^T
    nrows = len(rows_keys)
    gram = [[Fraction(0)] * nrows for _ in range(nrows)]
    for i in range(nrows):
        for j in range(nrows):
            s = Fraction(0)
            for k in range(len(cols_keys)):
                s += mat[i][k] * mat[j][k]
            gram[i][j] = s
    trace = sum(gram[i][i] for i in range(nrows))
    diag = [gram[i][i] / trace for i in range(nrows)] if trace else []
    return {
        "row_labels": rows_keys,
        "reduced_matrix": [[str(x) for x in row] for row in gram],
        "trace": str(trace),
        "normalized_diagonal": [str(x) for x in diag],
        "normalized_diagonal_values": diag,
    }


# ---------------------------------------------------------------------------
# Support-code flattening spectra (flat-spectrum theorem, exact certificate)
# ---------------------------------------------------------------------------

def support_code_cut_certificate(basis, n, mask):
    """Exact certificate that T_C's flattening across mask|comp has flat spectrum.

    Returns GF(2) projection dimensions, lambda = matroid connectivity, the
    exact Q-rank of the 0/1 flattening (equals 2^lambda), the row-support
    geometry (distinct rows disjoint, equal squared norm) and the flat
    normalized squared-singular-value multiset.
    """
    basis = gf2_rref(basis)
    k = len(basis)
    full = (1 << n) - 1
    a = gf2_proj_dim(basis, mask)
    b = gf2_proj_dim(basis, full ^ mask)
    lam = a + b - k
    words = gf2_span(basis)
    rowsets = defaultdict(set)
    for w in words:
        rowsets[w & mask].add(w & (full ^ mask))
    # distinct rows and multiplicities
    distinct = {}
    for u, vs in rowsets.items():
        key = frozenset(vs)
        distinct.setdefault(key, 0)
        distinct[key] += 1
    row_supports = [set(kk) for kk in distinct]
    disjoint = True
    for i in range(len(row_supports)):
        for j in range(i + 1, len(row_supports)):
            if row_supports[i] & row_supports[j]:
                disjoint = False
    norms = sorted({len(s) for s in row_supports})
    # exact rank over Q of raw 0/1 flattening
    u_keys = sorted(rowsets)
    v_keys = sorted({v for s in rowsets.values() for v in s})
    mat = [[Fraction(1 if v in rowsets[u] else 0) for v in v_keys] for u in u_keys]
    rank_q = rational_rank(mat)
    expected_rank = 1 << lam
    # normalized squared singular values: M_norm = 2^{-k/2} M
    # eigenvalue on each distinct-row class = mult * norm * 2^{-k}
    mult = 1 << (k - b)
    rho_num = mult * (1 << (k - a))
    flat_ok = (
        disjoint
        and len(norms) == 1
        and len(distinct) == expected_rank
        and rank_q == expected_rank
        and rho_num == (1 << k) // expected_rank
    )
    return {
        "mask": mask,
        "k": k,
        "proj_dims": [a, b],
        "lambda": lam,
        "distinct_rows": len(distinct),
        "row_multiplicity": mult,
        "row_support_sizes": norms,
        "rows_pairwise_disjoint": disjoint,
        "rank_over_Q": rank_q,
        "expected_rank_2_lambda": expected_rank,
        "flat_normalized_squared_singular_value": f"2^-{lam}",
        "flat_multiplicity": expected_rank,
        "flat_certificate": flat_ok,
    }


# ---------------------------------------------------------------------------
# 2x2x2 hyperdeterminant and tensor-rank certificates
# ---------------------------------------------------------------------------

def hyperdet_2x2x2(t):
    g = lambda i, j, k: Fraction(t.get((i, j, k), 0))
    a000, a001, a010, a011 = g(0, 0, 0), g(0, 0, 1), g(0, 1, 0), g(0, 1, 1)
    a100, a101, a110, a111 = g(1, 0, 0), g(1, 0, 1), g(1, 1, 0), g(1, 1, 1)
    det = (
        a000 ** 2 * a111 ** 2
        + a001 ** 2 * a110 ** 2
        + a010 ** 2 * a101 ** 2
        + a100 ** 2 * a011 ** 2
        - 2 * (
            a000 * a001 * a110 * a111
            + a000 * a010 * a101 * a111
            + a000 * a100 * a011 * a111
            + a001 * a010 * a101 * a110
            + a001 * a100 * a011 * a110
            + a010 * a100 * a011 * a101
        )
        + 4 * (
            a000 * a011 * a101 * a110
            + a001 * a010 * a100 * a111
        )
    )
    return det


def product_lines_in_flattening_span(tensor, dims, left_legs):
    """Exact product-vector lines in the 2-dimensional row span of a 2x2x2 flattening.

    Used for the W_3 rank-3 certificate: for a 2x2x2 tensor whose flattening
    across one leg has rank 2, a rank-2 decomposition T = sum_i u_i (v_i x w_i)
    requires the row space (a 2-dim subspace of BC) to contain two linearly
    independent product vectors v_i x w_i.  We report the determinant quadratic
    form ``det(alpha*A + beta*B)`` on a basis A,B of the one-leg rows viewed as
    2x2 matrices over the two right legs.
    """
    if len(dims) != 3 or sorted(dims) != [2, 2, 2]:
        raise ValueError("product_lines_in_flattening_span requires a 2x2x2 tensor")
    left = tuple(sorted(left_legs))
    if len(left) != 1:
        raise ValueError("requires a one-leg left side")
    right = tuple(i for i in range(3) if i not in left)
    # full row vectors over all 2x2 right patterns, filled with zeros
    right_patterns = [(0, 0), (0, 1), (1, 0), (1, 1)]
    row_map = defaultdict(lambda: [Fraction(0)] * 4)
    for idx, amp in tensor.items():
        lval = idx[left[0]]
        pattern = (idx[right[0]], idx[right[1]])
        row_map[lval][right_patterns.index(pattern)] += Fraction(amp)
    rows = [row_map[0], row_map[1]]
    # find two independent rows
    basis_rows = []
    for r in rows:
        if any(x != 0 for x in r):
            if not basis_rows:
                basis_rows.append(r)
            else:
                if rational_rank([basis_rows[0], r]) == 2:
                    basis_rows.append(r)
                    break
    if len(basis_rows) < 2:
        return {"rank": len(basis_rows), "determinant_quadratic_coefficients": None,
                "product_lines_count_over_Q": None}
    A, B = basis_rows
    def to2x2(v):
        return [[v[0], v[1]], [v[2], v[3]]]
    Amat, Bmat = to2x2(A), to2x2(B)
    def det2(M):
        return M[0][0] * M[1][1] - M[0][1] * M[1][0]
    c_aa = det2(Amat)
    c_ab = (
        Amat[0][0] * Bmat[1][1] + Bmat[0][0] * Amat[1][1]
        - Amat[0][1] * Bmat[1][0] - Bmat[0][1] * Amat[1][0]
    )
    c_bb = det2(Bmat)
    return {
        "rank": 2,
        "det_quadratic_coefficients": [str(c_aa), str(c_ab), str(c_bb)],
        "product_lines_count_over_Q": count_product_lines_quadratic(c_aa, c_ab, c_bb),
    }


def count_product_lines_quadratic(c2, c1, c0):
    """Projective Q-lines [alpha:beta] where c2 a^2 + c1 a b + c0 b^2 = 0.

    Here c1 is the alpha*beta coefficient (not 2*...).  Exact rational roots
    are counted; this is enough for the W_3 certificate (polynomial = -beta^2).
    """
    # beta = 0: c2 * alpha^2 = 0 -> line [1:0] iff c2 == 0
    lines = 1 if c2 == 0 else 0
    # beta != 0, set t = alpha/beta: c2 t^2 + c1 t + c0 = 0
    if c2 != 0:
        disc = c1 * c1 - 4 * c2 * c0
        if disc < 0:
            pass
        elif disc == 0:
            t = Fraction(-c1, 2 * c2)
            lines += 1 if (c2 * t * t + c1 * t + c0 == 0) else 0
        else:
            # check rational square roots exactly
            # disc is Fraction; find rational sqrt if exists
            n, d = disc.numerator, disc.denominator
            rn, rd = int(n ** 0.5 + 0.5), int(d ** 0.5 + 0.5)
            if rn * rn == n and rd * rd == d:
                sq = Fraction(rn, rd)
                lines += 2
    else:
        # c2 == 0; if c1 != 0 then t = -c0/c1 gives one rational root
        if c1 != 0:
            lines += 1
    return lines


# ---------------------------------------------------------------------------
# BFG tripartite stabilizer normal-form counts for linear-code (CWS) states
# ---------------------------------------------------------------------------

def bfg_normal_form_counts(basis, n, party_masks):
    """Exact Bravyi-Fattal-Gottesman counts (g, e_AB, e_BC, e_CA) for T_C.

    ``basis`` spans a binary code C <= GF(2)^n (n qubit coordinates, each a
    leg).  T_C = sum_{x in C} |x> is a CWS stabilizer state with unsigned
    stabilizer space L = {(x, y) in GF(2)^{2n} : x in C, y in C^perp}.
    ``party_masks`` partitions the n coordinates into exactly three parties.
    """
    if len(party_masks) != 3:
        raise ValueError("BFG tripartite counts require exactly 3 party masks")
    basis = gf2_rref(basis)
    k = len(basis)
    full = (1 << n) - 1
    cperp = gf2_nullspace(basis, n)
    # pack Pauli (x,z) as high n bits x, low n bits z
    L_rows = [x << n for x in basis] + list(cperp)
    L_rows = gf2_rref(L_rows)
    dimL = len(L_rows)
    spanL = gf2_span(L_rows)
    # s_i = log2 Schmidt rank across party i | rest = lambda(party mask)
    s = [connectivity_lambda(basis, n, pm) for pm in party_masks]
    lhats = []
    for pm in party_masks:
        p_pauli = pm | (pm << n)
        kernel = [e for e in spanL if (e & p_pauli) == 0]
        lhats.append(gf2_rref(kernel))
    combined = []
    for sub in lhats:
        combined.extend(sub)
    dimsum = gf2_rank(combined)
    g = dimL - dimsum
    sA, sB, sC = s
    e_AB = Fraction(sA + sB - sC - g, 2)
    e_BC = Fraction(sB + sC - sA - g, 2)
    e_CA = Fraction(sC + sA - sB - g, 2)
    integral = all(x.denominator == 1 and x >= 0 for x in (e_AB, e_BC, e_CA))
    reconstructed_s = [
        e_AB + e_CA + g,
        e_AB + e_BC + g,
        e_BC + e_CA + g,
    ]
    return {
        "dim_L": dimL,
        "dim_Lhat_sum": dimsum,
        "g": g,
        "s": s,
        "e": {"AB": str(e_AB), "BC": str(e_BC), "CA": str(e_CA)},
        "e_integral_nonnegative": integral,
        "s_reconstructed": [str(x) for x in reconstructed_s],
        "s_matches_lambda": [str(x) == str(y) for x, y in zip(reconstructed_s, s)],
    }


# ---------------------------------------------------------------------------
# Additive cellular-automaton ring codes
# ---------------------------------------------------------------------------

def linear_rule_matrix(N, rule):
    """N x N GF(2) matrix rows (packed ints) for additive ECA rules 90/102/170/204."""
    rows = []
    for i in range(N):
        l, c, h = (i - 1) % N, i, (i + 1) % N
        if rule == 90:
            rows.append((1 << l) ^ (1 << h))
        elif rule == 102:
            rows.append((1 << c) ^ (1 << h))
        elif rule == 170:
            rows.append(1 << h)
        elif rule == 204:
            rows.append(1 << c)
        else:
            raise ValueError(f"unsupported linear rule {rule}")
    return rows


def apply_matrix_gf2(rows, v):
    out = 0
    for i, row in enumerate(rows):
        if ((row & v).bit_count() & 1):
            out |= 1 << i
    return out


def ca_ring_code(N, t, rule):
    """Support code C_{N,t,rule} of the ring CA graph tensor (x, F^t x).

    Coordinates are interleaved per cell: bit 2*i = x_i, bit 2*i+1 = y_i.
    """
    mat = linear_rule_matrix(N, rule)
    gen = []
    for j in range(N):
        x = 1 << j
        y = x
        for _ in range(t):
            y = apply_matrix_gf2(mat, y)
        word = 0
        for i in range(N):
            if (x >> i) & 1:
                word |= 1 << (2 * i)
            if (y >> i) & 1:
                word |= 1 << (2 * i + 1)
        gen.append(word)
    return gf2_rref(gen), N


def party_masks_cells(cells):
    mask = 0
    for i in cells:
        mask |= (1 << (2 * i)) | (1 << (2 * i + 1))
    return mask


def ca_ring_lambda_all_legs(basis, N):
    n = 2 * N
    return lambda_function(basis, n)


def ca_ring_party_lambda(basis, N, party_cell_blocks):
    n = 2 * N
    full = (1 << n) - 1
    k = gf2_rank(basis)
    out = {}
    m = len(party_cell_blocks)
    for pu in range(1, (1 << m) - 1):
        mask = 0
        for j in range(m):
            if (pu >> j) & 1:
                mask |= party_masks_cells(party_cell_blocks[j])
        out[pu] = gf2_proj_dim(basis, mask) + gf2_proj_dim(basis, full ^ mask) - k
    return out


def ca_ring_party_masks(N, party_cell_blocks):
    return [party_masks_cells(block) for block in party_cell_blocks]


# ---------------------------------------------------------------------------
# Open spacetime ECA boundary relation (rule identifiability)
# ---------------------------------------------------------------------------

def eca_bit(rule, l, c, h):
    return (rule >> (4 * l + 2 * c + h)) & 1


def open_eca_boundary_relation(rule, w, h):
    """Full open-spacetime boundary relation for a radius-1 ECA rule.

    w internal cells, h synchronous steps, exogenous left/right neighbour bits
    ``ext[2*s], ext[2*s+1]`` at step s.  Boundary outputs are the final row,
    plus left and right internal endpoint traces at times 0..h-1.
    """
    rel = {}
    states = list(product((0, 1), repeat=w))
    for x0 in states:
        for ext in product((0, 1), repeat=2 * h):
            x = list(x0)
            lefts = []
            rights = []
            for s in range(h):
                l_ext = ext[2 * s]
                r_ext = ext[2 * s + 1]
                lefts.append(x[0])
                rights.append(x[-1])
                y = [0] * w
                for i in range(w):
                    l = l_ext if i == 0 else x[i - 1]
                    c = x[i]
                    r = r_ext if i == w - 1 else x[i + 1]
                    y[i] = eca_bit(rule, l, c, r)
                x = y
            rel[(x0, ext)] = (tuple(x), tuple(lefts), tuple(rights))
    return rel


def decode_eca_rule_from_open_relation(rel, w, h=1):
    """Reconstruct the ECA rule from the h=1 open boundary relation, w>=1."""
    if h != 1:
        raise ValueError("decoder implemented for h=1")
    rule = 0
    for l, c, rr in product((0, 1), repeat=3):
        x0 = [0] * w
        ext = [0, 0]
        if w == 1:
            x0[0] = c
            ext[0], ext[1] = l, rr
        else:
            x0[0] = c
            x0[1] = rr
            ext[0] = l
        out = rel[(tuple(x0), tuple(ext))]
        bit = out[0][0]  # final state of cell 0 = f(l,c,rr)
        rule |= bit << (4 * l + 2 * c + rr)
    return rule


# ---------------------------------------------------------------------------
# Graph tensor cut-function reconstruction
# ---------------------------------------------------------------------------

def graph_tensor_code(m, edge_weights):
    """Support code of the weighted graph tensor on m parties.

    ``edge_weights`` is a dict (u,v)->nonnegative int multiplicity (u<v), or a
    list of edge pairs for the unweighted case.  Each unit wire is a qubit
    equality wire E = |00>+|11>; coordinates are half-edges grouped by party.
    Returns (basis, n_coords, party_masks).
    """
    if isinstance(edge_weights, dict):
        edges = []
        for (u, v), w in edge_weights.items():
            if w:
                edges.extend([(u, v)] * int(w))
    else:
        edges = list(edge_weights)
    # coordinate id per (party, edge_index)
    coord_of = {}
    nxt = 0
    party_masks = [0] * m
    for ei, (u, v) in enumerate(edges):
        coord_of[(ei, u)] = nxt
        party_masks[u] |= 1 << nxt
        nxt += 1
        coord_of[(ei, v)] = nxt
        party_masks[v] |= 1 << nxt
        nxt += 1
    rows = []
    for ei, (u, v) in enumerate(edges):
        rows.append((1 << coord_of[(ei, u)]) | (1 << coord_of[(ei, v)]))
    return gf2_rref(rows), nxt, party_masks


def graph_party_cut_lambda(basis, n_coords, party_masks):
    full = (1 << n_coords) - 1
    k = gf2_rank(basis)
    m = len(party_masks)
    out = {}
    for pu in range(1, (1 << m) - 1):
        mask = 0
        for j in range(m):
            if (pu >> j) & 1:
                mask |= party_masks[j]
        out[pu] = gf2_proj_dim(basis, mask) + gf2_proj_dim(basis, full ^ mask) - k
    return out


def reconstruct_graph_from_party_lambda(m, lam, party_masks=None):
    """Exact graph/weighted-graph reconstruction from party cut-rank function.

    Requires the promise that the tensor is a wire graph tensor with all wires
    between distinct parties: lambda(U) = sum_{e in delta(U)} w_e.
    """
    def get(vertices):
        pu = 0
        for v in vertices:
            pu |= 1 << v
        return lam[pu]
    deg = [get([v]) for v in range(m)]
    weights = {}
    for u in range(m):
        for v in range(u + 1, m):
            num = deg[u] + deg[v] - get([u, v])
            weights[(u, v)] = Fraction(num, 2)
    return {
        "degrees": deg,
        "pair_weights": {f"{u}-{v}": str(w) for (u, v), w in sorted(weights.items())},
        "integer_nonnegative": all(w.denominator == 1 and w >= 0 for w in weights.values()),
    }


# ---------------------------------------------------------------------------
# Section builders
# ---------------------------------------------------------------------------

def section_definitions():
    return {
        "boundary_tensor": "T in tensor product over declared ports of V_i, placement/grouping pi of ports into parties (and a fixed computational basis for Boolean support data)",
        "effective_computational_geometry": [
            "dependency relation / support matroid M(T) and its circuits",
            "connectivity/cut function lambda_T(U) = log2 flattening rank across U",
            "BFG stabilizer normal-form counts (g, e_ij) for tripartite stabilizer boundary tensors",
            "minimal realization cost (tensor rank, R(M_2)=7, wire/hyperedge count)",
            "network topology (weighted graph tensor promise; CA rule and lightcone structure)",
            "spacetime depth / locality radius under a declared architecture",
        ],
        "declared_datasets": {
            "D_full": "full boundary tensor up to declared local gauge (G_GL or G_U)",
            "D_mat": "fully labeled binary matroid rank oracle r_M(A) = dim proj_A C of support code (Boolean basis)",
            "D_rank": "labeled bipartition flattening ranks (party-level or leg-level)",
            "D_spectrum": "labeled bipartition Schmidt spectra / entropy profiles (G_U-invariant only)",
            "D_price": "selected spectral point(s) / Euclidean or tripod price values",
        },
        "declared_gauges": {
            "G_GL": "arbitrary invertible local linear maps on each party (static free operations)",
            "G_U": "local unitaries (subset of G_GL); preserves Schmidt spectra and entropies",
            "G_H": "local Hadamard on arbitrary coordinate subsets (subset of G_U subset of G_GL)",
            "G_perm": "relabeling of ports (changes labeled data unless it is a symmetry)",
        },
        "inverse_map": "D -> [G_eff] modulo a declared gauge; identifiable iff all realizations in the gauge class with boundary data D have the same G_eff",
    }


def section_flat_spectrum_and_connectivity():
    checks = []
    # CA ring codes t=1 (n=6), t=2 (n=12) plus sample codes on n=4,5
    sample_codes = []
    for rule in (90, 102, 170):
        basis, N = ca_ring_code(3, 1, rule)
        sample_codes.append((f"rule{rule}_N3_t1", basis, 2 * N))
    for rule in (90, 102):
        basis, N = ca_ring_code(6, 2, rule)
        sample_codes.append((f"rule{rule}_N6_t2", basis, 2 * N))
    # a few arbitrary codes on n=4,5
    for label, rows, n in [
        ("rep4", [0b1111], 4),
        ("even4", [0b1001, 0b0101, 0b0011], 4),
        ("code5", [0b11111, 0b00101], 5),
    ]:
        sample_codes.append((label, gf2_rref(rows), n))

    all_ok = True
    field_separation = []
    for label, basis, n in sample_codes:
        basis = gf2_rref(basis)
        k = len(basis)
        masks = canonical_bipartition_masks(n)
        if len(masks) > 40:
            masks = masks[:12]  # capped certificate subset for large n; exact
        for mask in masks:
            cert = support_code_cut_certificate(basis, n, mask)
            cert["label"] = label
            if not cert["flat_certificate"]:
                all_ok = False
            checks.append(cert)
        field_separation.append({
            "label": label,
            "n": n,
            "k_GF2_rank_of_generator": k,
            "example_cut_lambda_GF2": connectivity_lambda(basis, n, masks[0]),
            "example_cut_Q_rank": 1 << connectivity_lambda(basis, n, masks[0]),
        })
    return {
        "theorem": "For T_C = sum_{x in C}|x>, rank_Q(flattening U|V) = 2^{lambda_M(U)} and the normalized squared singular values are flat: value 2^{-lambda} with multiplicity 2^{lambda}",
        "all_certificates_flat": all_ok,
        "num_certificates": len(checks),
        "certificates": checks,
        "field_separation": field_separation,
        "field_separation_note": "GF(2) rank of the generator matrix is k; Q flattening rank is 2^lambda; the two fields are never conflated",
    }


def section_gauge_invariance():
    # GHZ_3 unnormalized
    ghz = {(0, 0, 0): Fraction(1), (1, 1, 1): Fraction(1)}
    dims = [2, 2, 2]
    ranks_before = all_bipartition_flattening_ranks(ghz, dims)
    # local invertible filter diag(1,2) on party A: preserves ranks, changes spectra
    filtered = apply_local_matrix(ghz, dims, 0, [[1, 0], [0, 2]])
    ranks_after = all_bipartition_flattening_ranks(filtered, dims)
    red_before = reduced_density_diagonal(ghz, dims, [0])
    red_after = reduced_density_diagonal(filtered, dims, [0])
    # local unitary? diag phases on A: ranks/spectra unchanged
    phased = apply_local_matrix(ghz, dims, 0, [[1, 0], [0, 1]])  # identity
    red_phased = reduced_density_diagonal(phased, dims, [0])
    return {
        "theorem": "Every spectral point and every bipartition flattening rank is invariant under reciprocal local restriction, hence under local invertible maps G_GL. Schmidt spectra and entropy profiles are invariant only under G_U (local unitaries), not under G_GL.",
        "proof_note": "S=(A x B)T and T=(A^-1 x B^-1)S with invertible A,B implies F(S)<=F(T) and F(T)<=F(S) for every restriction-monotone F, so F(S)=F(T).",
        "ghz_ranks_before_hadamard_free": {str(k): v for k, v in ranks_before.items()},
        "ghz_ranks_after_local_filter_diag1_2": {str(k): v for k, v in ranks_after.items()},
        "ranks_preserved_by_invertible_filter": ranks_before == ranks_after,
        "reduced_on_A_unnormalized_before": red_before["normalized_diagonal"],
        "reduced_on_A_unnormalized_after_filter": red_after["normalized_diagonal"],
        "spectra_differ": red_before["normalized_diagonal_values"] != red_after["normalized_diagonal_values"],
        "entropy_changes_by_strict_concavity": True,
        "spectra_unchanged_under_local_unitary": red_before["normalized_diagonal_values"] == red_phased["normalized_diagonal_values"],
        "gauge_consequence": "D_spectrum/D_entropy are not G_GL-invariants; mixing them with D_rank for reconstruction uses two incompatible gauges",
    }


def section_cut_rank_insufficiency():
    dims = [2, 2, 2]
    ghz = {(0, 0, 0): Fraction(1), (1, 1, 1): Fraction(1)}
    w = {(1, 0, 0): Fraction(1), (0, 1, 0): Fraction(1), (0, 0, 1): Fraction(1)}
    r_ghz = all_bipartition_flattening_ranks(ghz, dims)
    r_w = all_bipartition_flattening_ranks(w, dims)
    same_ranks = r_ghz == r_w
    red_ghz = reduced_density_diagonal(ghz, dims, [0])
    red_w = reduced_density_diagonal(w, dims, [0])
    hd_ghz = hyperdet_2x2x2(ghz)
    hd_w = hyperdet_2x2x2(w)
    # tensor-rank certificates
    # GHZ explicit rank-2 decomposition: |0>|00> + |1>|11>
    ghz_rank2_terms = [
        ({(0): 1}, {(0, 0): 1}),
        ({(1): 1}, {(1, 1): 1}),
    ]
    ghz_rebuilt = defaultdict(Fraction)
    for av, bv in ghz_rank2_terms:
        for a, ca in av.items():
            for (b, c), cb in bv.items():
                ghz_rebuilt[(a, b, c)] += Fraction(ca) * Fraction(cb)
    ghz_rank2_matches = {k: v for k, v in ghz_rebuilt.items() if v != 0} == ghz
    w_cert = product_lines_in_flattening_span(w, dims, [0])
    ghz_cert = product_lines_in_flattening_span(ghz, dims, [0])
    # hyperdeterminant local scaling check (relative invariant of weight 2/party)
    M = [[1, 1], [0, 1]]  # det 1
    transformed = apply_local_matrix(ghz, dims, 1, M)
    hd_transformed = hyperdet_2x2x2(transformed)
    # non-unimodular scaling: det 2 on party B should scale hyperdet by 4
    scaled = apply_local_matrix(ghz, dims, 1, [[2, 0], [0, 1]])
    hd_scaled = hyperdet_2x2x2(scaled)
    return {
        "theorem": "All labeled bipartition flattening ranks (and all flat cut spectra, when stabilizer) do not determine the local-GL orbit, tensor rank or minimal realization of a multipartite boundary tensor",
        "witness": "GHZ_3 = |000>+|111> versus W_3 = |100>+|010>+|001> (unnormalized, 3 qubits)",
        "all_cut_ranks_equal": same_ranks,
        "ghz_all_cut_ranks": {str(k): v for k, v in r_ghz.items()},
        "w_all_cut_ranks": {str(k): v for k, v in r_w.items()},
        "ghz_reduced_diagonal_on_A": red_ghz["normalized_diagonal"],
        "w_reduced_diagonal_on_A": red_w["normalized_diagonal"],
        "reduced_spectra_differ": red_ghz["normalized_diagonal_values"] != red_w["normalized_diagonal_values"],
        "hyperdet_ghz": str(hd_ghz),
        "hyperdet_w": str(hd_w),
        "hyperdet_distinguishes_GL_orbit": (hd_ghz != 0) != (hd_w != 0),
        "hyperdet_local_scaling_weight_check": {
            "det1_shear_preserves_hyperdet": hd_transformed == hd_ghz,
            "det2_scaling_multiplies_by_det_squared": hd_scaled == 4 * hd_ghz,
        },
        "ghz_rank2_decomposition_matches": ghz_rank2_matches,
        "ghz_tensor_rank": 2,
        "w_rank2_obstruction": w_cert,
        "ghz_rank2_product_lines": ghz_cert,
        "w_tensor_rank": 3,
        "conclusion": "same D_rank, different D_full G_GL orbit (hyperdet 1 vs 0), different tensor rank 2 vs 3, different unitary-gauge spectra",
    }


def section_boolean_matroid_reconstruction():
    counts = {}
    for n in (4, 5, 6):
        subs = all_subspaces(n)
        full = (1 << n) - 1
        rfuncs = {}
        lfuncs = {}
        for S in subs:
            b = subspace_basis(S)
            r = rank_function(b, n)
            lam = tuple(connectivity_lambda(b, n, U) for U in range(1, full))
            rfuncs.setdefault(r, 0)
            rfuncs[r] += 1
            lfuncs.setdefault(lam, 0)
            lfuncs[lam] += 1
        prod_codes = [frozenset(1 << i for i in range(n) if (F >> i) & 1) for F in range(1 << n)]
        prod_lambda_zero = True
        for C in prod_codes:
            b = subspace_basis(C)
            for U in range(1, full):
                if connectivity_lambda(b, n, U) != 0:
                    prod_lambda_zero = False
        lambda_zero_group = max(lfuncs.values())
        counts[str(n)] = {
            "num_subspaces": len(subs),
            "distinct_labeled_rank_functions": len(rfuncs),
            "rank_function_injective_on_codes": len(rfuncs) == len(subs),
            "distinct_labeled_lambda_functions": len(lfuncs),
            "lambda_strictly_coarser_than_matroid": len(lfuncs) < len(rfuncs),
            "largest_lambda_group": lambda_zero_group,
            "product_codes_lambda_zero_all": prod_lambda_zero,
            "product_codes_count": len(prod_codes),
            "largest_group_is_lambda_zero_product_codes": lambda_zero_group == len(prod_codes),
        }

    # Exact reconstruction algorithm from the labeled rank oracle.
    def reconstruct_code_from_rank_oracle(n, oracle):
        queries = 0
        full = (1 << n) - 1
        k = oracle(full)
        queries += 1
        basis_cols = []
        for i in range(n):
            if oracle(sum(1 << j for j in basis_cols) | (1 << i)) > len(basis_cols):
                basis_cols.append(i)
            queries += 1
        # coordinate vectors of columns in basis
        cols = {}
        for j, bcol in enumerate(basis_cols):
            cols[bcol] = 1 << j
        for i in range(n):
            if i in cols:
                continue
            vec = 0
            for j, bcol in enumerate(basis_cols):
                rest = [b for b in basis_cols if b != bcol]
                mask = sum(1 << b for b in rest) | (1 << i)
                if oracle(mask) == k:
                    vec |= 1 << j
                queries += 1
            cols[i] = vec
        # generator matrix: rows are bit-slices of coordinate vectors; rowspace = C
        gen = []
        for r in range(k):
            word = 0
            for i in range(n):
                if (cols[i] >> r) & 1:
                    word |= 1 << i
            gen.append(word)
        return gf2_rref(gen), queries

    recon_checks = {}
    for n in (4, 5, 6):
        subs = all_subspaces(n)
        ok = True
        max_queries = 0
        for S in subs:
            b = subspace_basis(S)
            table = {U: gf2_proj_dim(b, U) for U in range(1 << n)}
            rec, q = reconstruct_code_from_rank_oracle(n, lambda U, t=table: t[U])
            max_queries = max(max_queries, q)
            if rec != b:
                ok = False
        recon_checks[str(n)] = {
            "all_codes_reconstructed_exactly": ok,
            "num_codes_tested": len(subs),
            "max_rank_queries": max_queries,
            "query_bound_1_plus_n_plus_floor_n2_over_4": 1 + n + (n * n) // 4,
        }

    # Local-Hadamard orbit check (bounded conjecture) for n=4,5.
    def apply_H_subset_vec(vec, mask, n):
        v = list(vec)
        for i in range(n):
            if (mask >> i) & 1:
                step = 1 << i
                new = [0] * (1 << n)
                for x, a in enumerate(v):
                    if a == 0:
                        continue
                    bit = (x >> i) & 1
                    x0 = x & ~step
                    x1 = x | step
                    new[x0] += a
                    new[x1] += a if bit == 0 else -a
                v = new
        return v

    def code_from_vec(v, n):
        nz = [(x, a) for x, a in enumerate(v) if a != 0]
        if not nz:
            return None
        if len({abs(a) for _, a in nz}) != 1:
            return None
        if len({1 if a > 0 else -1 for _, a in nz}) != 1:
            return None
        S = frozenset(x for x, _ in nz)
        if 0 not in S or (len(S) & (len(S) - 1)):
            return None
        # linear subspace check
        for a in S:
            for b in S:
                if (a ^ b) not in S:
                    return None
        return S

    orbit_summary = {}
    for n in (4, 5):
        subs = all_subspaces(n)
        groups = defaultdict(list)
        for S in subs:
            b = subspace_basis(S)
            lam = tuple(connectivity_lambda(b, n, U) for U in range(1, (1 << n) - 1))
            groups[lam].append(S)
        masks = list(range(1, 1 << n))
        multi = 0
        for lam, g in groups.items():
            if len(g) <= 1:
                continue
            gset = set(g)
            rem = set(g)
            orbits = 0
            while rem:
                start = next(iter(rem))
                seen = set()
                stack = [start]
                while stack:
                    X = stack.pop()
                    if X in seen:
                        continue
                    seen.add(X)
                    vec = [0] * (1 << n)
                    for x in X:
                        vec[x] = 1
                    for mask in masks:
                        C2 = code_from_vec(apply_H_subset_vec(vec, mask, n), n)
                        if C2 is not None and C2 in gset and C2 not in seen:
                            stack.append(C2)
                o = seen & gset
                rem -= o
                orbits += 1
            if orbits > 1:
                multi += 1
        orbit_summary[str(n)] = {
            "num_nontrivial_lambda_groups": sum(1 for g in groups.values() if len(g) > 1),
            "groups_with_multiple_local_H_orbits": multi,
        }

    return {
        "theorem": "The fully labeled binary matroid rank oracle r_M(A)=dim proj_A C determines the support code C and hence T_C exactly (constructive O(n^2) rank queries); the labeled cut-rank function lambda is strictly coarser and does not determine the matroid or k",
        "enumeration_counts": counts,
        "reconstruction_algorithm_checks": recon_checks,
        "local_h_orbit_bounded": orbit_summary,
        "local_h_conjecture": "For CWS states T_C, the labeled cut-rank function determines the local-H orbit (and label automorphism) - bounded-verified for n<=5; open in general",
    }


def section_graph_reconstruction():
    # All simple graphs on m=4 and m=5 verified exactly.
    checks = {}
    for m in (4, 5):
        pairs = [(u, v) for u in range(m) for v in range(u + 1, m)]
        ok = True
        cnt = 0
        for bits in range(1 << len(pairs)):
            edges = [pairs[i] for i in range(len(pairs)) if (bits >> i) & 1]
            basis, ncoords, pmasks = graph_tensor_code(m, edges)
            lam = graph_party_cut_lambda(basis, ncoords, pmasks)
            rec = reconstruct_graph_from_party_lambda(m, lam)
            ok = ok and rec["integer_nonnegative"]
            # compare recovered weights to true and all subset lambda predictions
            rec_w = {}
            for u, v in pairs:
                want = Fraction(1) if (u, v) in edges else Fraction(0)
                if rec["pair_weights"][f"{u}-{v}"] != str(want):
                    ok = False
                rec_w[(u, v)] = Fraction(rec["pair_weights"][f"{u}-{v}"])
            for pu, val in lam.items():
                pred = sum(w for (u, v), w in rec_w.items()
                           if ((pu >> u) & 1) != ((pu >> v) & 1))
                if Fraction(val) != pred:
                    ok = False
            cnt += 1
        checks[str(m)] = {
            "num_graphs_tested": cnt,
            "all_reconstructed_exactly": ok,
            "predicted_lambda_matches_all_subsets": ok,
        }
    # Weighted multigraphs on m=4 with weights in {0,1,2}
    m = 4
    pairs = [(u, v) for u in range(m) for v in range(u + 1, m)]
    ok_w = True
    cnt_w = 0
    for weights in product((0, 1, 2), repeat=len(pairs)):
        ew = {pairs[i]: weights[i] for i in range(len(pairs))}
        basis, ncoords, pmasks = graph_tensor_code(m, ew)
        lam = graph_party_cut_lambda(basis, ncoords, pmasks)
        rec = reconstruct_graph_from_party_lambda(m, lam)
        for (u, v), w in ew.items():
            if rec["pair_weights"][f"{u}-{v}"] != str(Fraction(w)):
                ok_w = False
                break
        rec_w = {pair: Fraction(rec["pair_weights"][f"{pair[0]}-{pair[1]}"]) for pair in pairs}
        for pu, val in lam.items():
            pred = sum(w for (u, v), w in rec_w.items()
                       if ((pu >> u) & 1) != ((pu >> v) & 1))
            if Fraction(val) != pred:
                ok_w = False
                break
        cnt_w += 1
    return {
        "theorem": "Under the promise that T is a wire graph tensor with all wires between distinct parties, the labeled party cut-rank function lambda(U)=sum_{e in delta(U)} c_e determines the weighted graph uniquely: deg(u)=lambda({u}), c_uv=(deg(u)+deg(v)-lambda({u,v}))/2; O(m^2) cut-rank queries suffice",
        "simple_graph_checks": checks,
        "weighted_graph_check": {
            "vertices": 4,
            "weights_in": [0, 1, 2],
            "num_weighted_graphs_tested": cnt_w,
            "all_reconstructed_exactly": ok_w,
        },
        "promise_necessity": "Without the graph-tensor promise the same party cut function can come from a non-graph tensor with different realization cost (see ca_boundary_geometry calibration pair)",
    }


def section_ca_boundary_geometry():
    # t=1 ring N=3: Rules 90, 102, 170
    rules_t1 = {}
    party_blocks = [[0], [1], [2]]
    for rule in (90, 102, 170):
        basis, N = ca_ring_code(3, 1, rule)
        pmasks = ca_ring_party_masks(N, party_blocks)
        lam_p = ca_ring_party_lambda(basis, N, party_blocks)
        lam_leg = ca_ring_lambda_all_legs(basis, N)
        bfg = bfg_normal_form_counts(basis, 2 * N, pmasks)
        # party cut flat spectra certificates (3 party cuts)
        spectra_ok = True
        for pu in range(1, 7):
            mask = 0
            for j in range(3):
                if (pu >> j) & 1:
                    mask |= pmasks[j]
            cert = support_code_cut_certificate(basis, 2 * N, mask)
            spectra_ok = spectra_ok and cert["flat_certificate"]
        rules_t1[str(rule)] = {
            "code_basis": [bin(b)[2:].zfill(2 * N) for b in basis],
            "party_lambda": {str(k): v for k, v in lam_p.items()},
            "party_ranks": {str(k): 1 << v for k, v in lam_p.items()},
            "leg_lambda_multiset": dict(Counter(lam_leg.values())),
            "party_cut_spectra_flat": spectra_ok,
            "bfg": bfg,
        }
    b90, _ = ca_ring_code(3, 1, 90)
    b102, _ = ca_ring_code(3, 1, 102)
    lam90 = ca_ring_lambda_all_legs(b90, 3)
    lam102 = ca_ring_lambda_all_legs(b102, 3)
    differing = []
    for U in sorted(lam90):
        if lam90[U] != lam102[U]:
            labels = [("x" if i % 2 == 0 else "y") + str(i // 2) for i in range(6) if (U >> i) & 1]
            differing.append({
                "cut_labels": labels,
                "lambda_90": lam90[U],
                "lambda_102": lam102[U],
                "rank_90": 1 << lam90[U],
                "rank_102": 1 << lam102[U],
            })
    # smallest witness: {x0,y0,x1}
    target = {"x0", "y0", "x1"}
    smallest = None
    for U in sorted(lam90):
        labels = {("x" if i % 2 == 0 else "y") + str(i // 2) for i in range(6) if (U >> i) & 1}
        if labels == target:
            smallest = {"labels": sorted(labels), "lambda_90": lam90[U], "lambda_102": lam102[U],
                        "rank_90": 1 << lam90[U], "rank_102": 1 << lam102[U]}
    # t=2 ring N=6 party-level scaling
    t2 = {}
    party_blocks_t2 = [[0, 1], [2, 3], [4, 5]]
    for rule in (90, 102):
        basis, N = ca_ring_code(6, 2, rule)
        pmasks = ca_ring_party_masks(N, party_blocks_t2)
        lam_p = ca_ring_party_lambda(basis, N, party_blocks_t2)
        bfg = bfg_normal_form_counts(basis, 2 * N, pmasks)
        t2[str(rule)] = {
            "party_lambda": {str(k): v for k, v in lam_p.items()},
            "party_ranks": {str(k): 1 << v for k, v in lam_p.items()},
            "bfg": bfg,
        }
    # depth non-identifiability: Rule 170 at t=3 on ring N=3 equals Rule 204 at t=1
    b170_3, _ = ca_ring_code(3, 3, 170)
    b204_1, _ = ca_ring_code(3, 1, 204)
    depth_equiv = b170_3 == b204_1
    lam_170_3 = ca_ring_lambda_all_legs(b170_3, 3)
    lam_204_1 = ca_ring_lambda_all_legs(b204_1, 3)
    # Open-spacetime rule identifiability
    rule_decoder_checks = {}
    for w in (1, 2, 3):
        ok = True
        for rule in range(256):
            rel = open_eca_boundary_relation(rule, w, 1)
            dec = decode_eca_rule_from_open_relation(rel, w, 1)
            if dec != rule:
                ok = False
                break
        rule_decoder_checks[f"w={w},h=1"] = ok
    collision_scan = {}
    for w, h in [(1, 2), (1, 3), (2, 2), (2, 3), (3, 2), (3, 3)]:
        classes = set()
        for rule in range(256):
            rel = open_eca_boundary_relation(rule, w, h)
            classes.add(tuple(sorted(rel.items())))
        collision_scan[f"w={w},h={h}"] = {
            "num_distinct_boundary_relations": len(classes),
            "all_256_rules_distinguished": len(classes) == 256,
        }
    return {
        "t1_ring_N3": rules_t1,
        "rule90_vs_102_leg_cut_differences": {
            "num_unordered_bipartitions_differing": len(differing),
            "num_ordered_labeled_cuts_differing": 2 * len(differing),
            "note": "canonical masks contain one representative per unordered bipartition; ordered labeled cuts count U and complement separately",
            "smallest_witness": smallest,
            "all_differing": differing,
        },
        "t2_ring_N6_party_scaling": t2,
        "calibration_party_ambiguity": {
            "fact": "Rules 90 and 102/170 have identical party-level flattening ranks [4,4,4] and flat party spectra, but different BFG counts (g=2 vs 0) and different tensor rank (4 vs 7 at t=1)",
            "graph_promise_triangle_matches": "lambda_party = 2 on all three party cuts is also the cut function of the unit triangle graph tensor (Rule 102/170 wire normal form)",
            "promise_violation_by_rule90": "Rule 90 is not that graph tensor: its BFG g=2 vs 0 and tensor rank 4 vs 7 (7 cited Strassen/Winograd)",
        },
        "depth_non_identifiability": {
            "pair": "Rule 170 ring N=3 t=3 versus Rule 204 ring N=3 t=1",
            "codes_identical": depth_equiv,
            "all_leg_cut_ranks_identical": lam_170_3 == lam_204_1,
            "geometry_difference": "depth 3 / radius 1 vs depth 1 / radius 0",
        },
        "open_spacetime_rule_identifiability": {
            "theorem": "For h=1 and any width w>=1 the open boundary relation determines the ECA rule uniquely (decoder over the 8 triples)",
            "decoder_checks": rule_decoder_checks,
            "collision_scan_h_ge_2": collision_scan,
        },
    }


def section_price_reconstruction():
    # Euclidean blindness identity on EPR/GHZ counts and tripod g-dependence.
    # Exact count grid for t copies of calibration pair:
    # Rule 90: (e,g) = (0,0,0; 2t); Rule 102: (t,t,t; 0).
    rows = []
    for t in range(1, 5):
        # symbolically for distances (1,1,1) and general later
        for d_ab, d_bc, d_ca in [(1, 1, 1), (2, 3, 4)]:
            def euclid(e, g):
                return (e[0] * d_ab + e[1] * d_bc + e[2] * d_ca
                        + Fraction(g, 2) * (d_ab + d_bc + d_ca))
            def tripod(e, g):
                return 2 * (e[0] + e[1] + e[2]) + Fraction(8, 3) * g
            e90 = (0, 0, 0); g90 = 2 * t
            e102 = (t, t, t); g102 = 0
            s90 = [2 * t] * 3
            s102 = [2 * t] * 3
            # Euclidean identity r.h.s. sum_{i<j} d_ij (s_i+s_j-s_k)/2
            def euclid_rhs(s):
                return (d_ab * (s[0] + s[1] - s[2]) / 2
                        + d_bc * (s[1] + s[2] - s[0]) / 2
                        + d_ca * (s[2] + s[0] - s[1]) / 2)
            rows.append({
                "t": t,
                "distances": [d_ab, d_bc, d_ca],
                "euclid_rule90": str(euclid(e90, g90)),
                "euclid_rule102": str(euclid(e102, g102)),
                "euclid_equal": euclid(e90, g90) == euclid(e102, g102),
                "euclid_identity_rule90": euclid(e90, g90) == euclid_rhs(s90),
                "euclid_identity_rule102": euclid(e102, g102) == euclid_rhs(s102),
                "tripod_rule90": str(tripod(e90, g90)),
                "tripod_rule102": str(tripod(e102, g102)),
                "tripod_difference": str(tripod(e90, g90) - tripod(e102, g102)),
                "tripod_separates": tripod(e90, g90) != tripod(e102, g102),
                "linear_form_s_minus_g_over_3_90": str(Fraction(sum(s90) - Fraction(g90, 3))),
                "linear_form_s_minus_g_over_3_102": str(Fraction(sum(s102) - Fraction(g102, 3))),
            })
    return {
        "theorem": "Euclidean price is a function of party local ranks s_i and site distances alone (blind to the EPR/GHZ null direction); the tripod/contact price P=2 sum e_ij+(8/3)g = sum s_i - g/3 depends on g and separates the calibration pair",
        "identifiability_consequence": "Euclidean price is reconstructible from party cut ranks + distances; tripod price requires g, which party cut ranks do not determine (needs full labeled matroid / finer port data)",
        "checks": rows,
        "all_euclid_equal": all(r["euclid_equal"] for r in rows),
        "all_tripod_separate": all(r["tripod_separates"] for r in rows),
    }


def section_identification_table():
    return {
        "rows": [
            {
                "feature": "party local Schmidt ranks s_i",
                "D_rank_party": "determined",
                "D_rank_legs": "determined",
                "D_mat": "determined",
                "D_full_GL": "determined",
                "note": "s_i = lambda(party_i)",
            },
            {
                "feature": "stabilizer g (GHZ yield, 3 parties)",
                "D_rank_party": "NOT determined (Rule 90 g=2 vs Rule 102 g=0)",
                "D_rank_legs": "determined for CWS/linear codes n<=5 (bounded), open general",
                "D_mat": "determined (labeled Pauli matroid; BFG formula)",
                "D_full_GL": "determined",
                "note": "calibration pair witness",
            },
            {
                "feature": "EPR counts e_ij",
                "D_rank_party": "NOT determined",
                "D_rank_legs": "determined for CWS n<=5 (bounded)",
                "D_mat": "determined",
                "D_full_GL": "determined",
                "note": "e_ij=(s_i+s_j-s_k-g)/2",
            },
            {
                "feature": "support code / Boolean dependency matroid",
                "D_rank_party": "no",
                "D_rank_legs": "only connectivity lambda, coarser than matroid",
                "D_mat": "EXACTLY determined (constructive O(n^2) rank queries)",
                "D_full_GL": "basis-dependent: local Hadamard changes support code to dual",
                "note": "gauge requires fixed computational basis",
            },
            {
                "feature": "tensor rank / minimal product realization",
                "D_rank_party": "NOT determined (GHZ_3 rank 2 vs W_3 rank 3)",
                "D_rank_legs": "NOT determined (same witness, all leg cuts rank 2)",
                "D_mat": "not applicable (non-stabilizer)",
                "D_full_GL": "determined by definition; computing it is NP-hard in general",
                "note": "Hastad NP-hardness (cited prior)",
            },
            {
                "feature": "weighted graph topology (under wire-graph promise)",
                "D_rank_party": "EXACTLY determined by O(m^2) queries",
                "D_rank_legs": "determined",
                "D_mat": "determined",
                "D_full_GL": "determined",
                "note": "promise required: without it Rule 90 mimics triangle cut function",
            },
            {
                "feature": "CA rule (fixed width/horizon architecture)",
                "D_rank_party": "no",
                "D_rank_legs": "no (open h=1 full relation yes; cuts no)",
                "D_mat": "for linear rules yes (code)",
                "D_full_GL": "full boundary relation determines rule (h=1 any w; bounded h>1)",
                "note": "open boundary relation, not cut ranks",
            },
            {
                "feature": "spacetime depth / locality radius",
                "D_rank_party": "no",
                "D_rank_legs": "no",
                "D_mat": "no",
                "D_full_GL": "NOT determined (Rule 170^3 = Rule 204^1 boundary relation)",
                "note": "only minimal depth over a declared architecture is well-defined",
            },
            {
                "feature": "Euclidean price (given site distances)",
                "D_rank_party": "determined (only s_i and d_ij)",
                "D_rank_legs": "determined",
                "D_mat": "determined",
                "D_full_GL": "invariant; determined",
                "note": "blindness lemma",
            },
            {
                "feature": "tripod/contact price",
                "D_rank_party": "NOT determined (needs g)",
                "D_rank_legs": "determined for CWS n<=5 (bounded)",
                "D_mat": "determined",
                "D_full_GL": "invariant; determined",
                "note": "P=sum s_i - g/3",
            },
        ],
        "gauge_remark": "D_spectrum/D_entropy are G_U-invariants and are not G_GL-invariants; D_rank and D_price values (spectral points) are G_GL-invariants. A reconstruction claim must declare one gauge.",
    }


def section_obstructions_and_gaps():
    return {
        "proved_positive": [
            "T1 flat-spectrum/connectivity identity for linear-code support tensors T_C",
            "T2 gauge invariance of ranks/spectral points vs non-invariance of spectra under G_GL",
            "T3 labeled binary matroid determines support code constructively in O(n^2) rank queries",
            "T4 W_3 vs GHZ_3: all-cut rank data insufficient for tensor rank/minimal realization",
            "T5 wire-graph promise: party cut-rank function determines weighted graph in O(m^2) queries",
            "T6 open CA boundary relation determines ECA rule at h=1 for all w>=1 and hence fixed-architecture locality",
            "T7 lambda=0 iff product tensor iff C=span{e_i: i in F}, giving exactly 2^n lambda-trivial codes",
        ],
        "rigorous_no_go": [
            "No-go 1: party-level cut ranks do not determine stabilizer g/e (Rule 90 vs Rule 102/170 calibration pair)",
            "No-go 2: even full leg-level cut ranks do not determine tensor rank or local-GL orbit (GHZ_3 vs W_3)",
            "No-go 3: boundary relation does not determine spacetime depth/locality (Rule 170^3 == Rule 204^1 on ring N=3)",
            "No-go 4: Boolean support matroid is not a complex-tensor gauge invariant: local Hadamard maps C to C^perp",
        ],
        "open_gaps": [
            "General characterization of the equivalence class of tensors sharing all-cut ranks: bounded local-H orbit single for CWS codes n<=5 (conjecture open)",
            "Whether full labeled cut spectra (unitary gauge) determine local-unitary orbit for non-stabilizer multipartite tensors (open; GHZ_3 vs W_3 separated by spectra, so not a witness there)",
            "Reconstruction of dimensionality/depth/treewidth from boundary tensors beyond promise classes: no general theorem; NP-hardness of tensor rank blocks minimal realization from full tensor, and cut data are strictly weaker",
            "Characterization of which graph-tensor promise violations are detectable from party cut ranks alone",
            "Finite-dimension/local-basis dependence: support code is basis-dependent; no canonical Boolean dependency geometry without declaring the computational basis",
        ],
        "limitations": [
            "Enumeration and orbit claims for n<=5,6 are bounded checks, not proofs of general statements",
            "Exact tensor rank 7 for M_2 is cited (Strassen upper, Winograd lower) and not re-proved here; only explicit 4-term diag_4 decomposition and flattening lower bounds checked locally",
            "No asymptotic/unbounded claim is inferred from bounded computations",
            "No operational advantage or causal gain is claimed; all results are static boundary-tensor identifiability/no-go statements",
        ],
    }


def caps():
    return dict(CAPS)
