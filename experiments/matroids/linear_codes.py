"""Binary linear subspace codes, flattening ranks, and matroid connectivity.

Conventions
-----------
A binary linear code is a subspace ``C <= GF(2)^n`` given by independent
packed generator rows.  For a bipartition ``U | V`` of coordinates, the
support tensor is ``sum_{c in C} |c_U> |c_V>`` with complex amplitudes all
equal to one (or scaled to ``2^{-k/2}`` for entropy).  Its matrix flattening is
the 0/1 indicator matrix of ``C`` in ``U x V`` coordinates.

The rank over C of this flattening is ``2^(dim proj_U C + dim proj_V C - k)``.
We compute complex/rational ranks with exact ``Fraction`` arithmetic and GF(2)
ranks with packed elimination; the two are kept as distinct objects.
"""

from __future__ import annotations

from fractions import Fraction

from experiments.matroids import gf2


def connectivity(basis, mask, ncols):
    """Matroid connectivity ``lambda(U) = r(U) + r(E\\U) - r(E)``."""
    basis = tuple(basis)
    full = (1 << ncols) - 1
    k = gf2.rank(basis)
    a = gf2.projection_dim(basis, mask)
    b = gf2.projection_dim(basis, full ^ mask)
    return a + b - k


def enumerate_codewords(basis):
    """Enumerate all codewords of a small subspace as packed integers."""
    basis = tuple(basis)
    words = [0]
    for r in basis:
        words += [w ^ r for w in words]
    return words


def rational_rank_int_rows(rows, ncols):
    """Exact rank over Q of a 0/1 matrix whose rows are packed in ``ncols`` bits."""
    rows = [r for r in rows if r]
    if not rows:
        return 0
    mat = [[Fraction((r >> j) & 1) for j in range(ncols)] for r in rows]
    nrows = len(mat)
    r = 0
    for col in range(ncols):
        sel = None
        for i in range(r, nrows):
            if mat[i][col] != 0:
                sel = i
                break
        if sel is None:
            continue
        mat[r], mat[sel] = mat[sel], mat[r]
        pivot = mat[r][col]
        for i in range(r + 1, nrows):
            if mat[i][col] != 0:
                factor = mat[i][col] / pivot
                row_i = mat[i]
                row_r = mat[r]
                for j in range(col, ncols):
                    row_i[j] -= factor * row_r[j]
        r += 1
        if r == nrows:
            break
    return r


def flattening_support_matrix(basis, mask, ncols):
    """Build the exact 0/1 support flattening matrix for a small subspace.

    Returns a dict containing packed row bitsets over sorted ``V`` patterns,
    the ``U``/``V`` pattern lists, projection dimensions, and ``lambda``.
    """
    basis = tuple(basis)
    full = (1 << ncols) - 1
    k = gf2.rank(basis)
    a = gf2.projection_dim(basis, mask)
    b = gf2.projection_dim(basis, full ^ mask)
    lam = a + b - k
    words = enumerate_codewords(basis)
    v_patterns = sorted({w & (full ^ mask) for w in words})
    v_index = {v: i for i, v in enumerate(v_patterns)}
    row_support = {}
    for w in words:
        u = w & mask
        v = w & (full ^ mask)
        row_support.setdefault(u, set()).add(v)
    u_patterns = sorted(row_support)
    packed_rows = []
    for u in u_patterns:
        r = 0
        for v in row_support[u]:
            r |= 1 << v_index[v]
        packed_rows.append(r)
    return {
        "basis": basis,
        "mask": mask,
        "ncols": ncols,
        "k": k,
        "a": a,
        "b": b,
        "lambda": lam,
        "u_patterns": u_patterns,
        "v_patterns": v_patterns,
        "row_support": row_support,
        "packed_rows": packed_rows,
        "num_rows": len(u_patterns),
        "num_u_patterns": len(u_patterns),
        "distinct_rows": len(set(packed_rows)),
        "num_cols": len(v_patterns),
    }


def gram_matrix_int(rows, ncols):
    """Return the dense integer row-Gram matrix (entries are row dot products)."""
    rows = list(rows)
    gram = [[0] * len(rows) for _ in range(len(rows))]
    for i in range(len(rows)):
        for j in range(i, len(rows)):
            common = (rows[i] & rows[j]).bit_count()
            gram[i][j] = common
            gram[j][i] = common
    return gram


def _matmul_int(a, b):
    n = len(a)
    out = [[0] * n for _ in range(n)]
    for i in range(n):
        ai = a[i]
        oi = out[i]
        for k in range(n):
            aik = ai[k]
            if aik:
                bk = b[k]
                for j in range(n):
                    oi[j] += aik * bk[j]
    return out


def flat_spectrum_check(flattening):
    """Exact flat-spectrum certificate for a linear-code support flattening.

    Checks ``(M^T M)^2 = 2^(k-lambda) M^T M`` and that the trace is ``2^k``.
    Since ``M^T M`` is symmetric positive semidefinite with integer entries,
    this certifies that every nonzero singular value squared of the
    unnormalised matrix equals ``2^(k-lambda)``; after normalising amplitudes
    by ``2^{-k/2}`` every squared Schmidt coefficient is ``2^{-lambda}``.
    """
    rows = flattening["packed_rows"]
    ncols = flattening["num_cols"]
    k = flattening["k"]
    lam = flattening["lambda"]
    if not rows:
        return False
    gram = gram_matrix_int(rows, ncols)
    scale = 1 << (k - lam)
    sq = _matmul_int(gram, gram)
    n = len(gram)
    if any(sq[i][j] != scale * gram[i][j] for i in range(n) for j in range(n)):
        return False
    trace = sum(gram[i][i] for i in range(n))
    return trace == (1 << k)


def coset_grouping_check(flattening):
    """Verify the coset-grouping proof on a small support flattening.

    Returns a dict with row/column coset counts, the reduced block matrix, and
    the checks that it is a scaled permutation matrix.  Raises AssertionError
    on any convention mismatch.
    """
    basis = flattening["basis"]
    mask = flattening["mask"]
    ncols = flattening["ncols"]
    full = (1 << ncols) - 1
    vmask = full ^ mask
    k = flattening["k"]
    a = flattening["a"]
    b = flattening["b"]
    lam = flattening["lambda"]
    words = enumerate_codewords(basis)

    k_u = sorted({w & mask for w in words if (w & vmask) == 0})
    k_v = sorted({w & vmask for w in words if (w & mask) == 0})
    k_u_set = set(k_u)
    k_v_set = set(k_v)
    assert len(k_u) == 1 << (k - b)
    assert len(k_v) == 1 << (k - a)

    # Coset representatives for U and V using the lexicographically smallest member.
    def cosets(values, subgroup_set):
        remaining = set(values)
        classes = []
        while remaining:
            rep = min(remaining)
            orbit = sorted(rep ^ h for h in subgroup_set)
            classes.append(orbit)
            for x in orbit:
                remaining.discard(x)
        return classes

    u_values = sorted({w & mask for w in words})
    v_values = sorted({w & vmask for w in words})
    u_classes = cosets(u_values, k_u_set)
    v_classes = cosets(v_values, k_v_set)
    assert len(u_classes) == len(v_classes) == (1 << lam)

    word_set = set(words)
    block_size = len(k_u) * len(k_v)
    reduced = []
    for uc in u_classes:
        row_blocks = []
        for vc in v_classes:
            count = 0
            for u in uc:
                for v in vc:
                    if (u | v) in word_set:
                        count += 1
            assert count in (0, block_size)
            row_blocks.append(count)
        reduced.append(row_blocks)
    # Divided by block_size, reduced must be a permutation matrix.
    perm = [[x // block_size for x in row] for row in reduced]
    assert all(sum(row) == 1 for row in perm)
    assert all(sum(perm[i][j] for i in range(len(perm))) == 1 for j in range(len(perm)))
    assert len(u_classes) == 1 << lam
    assert len(v_classes) == 1 << lam
    assert flattening["distinct_rows"] == 1 << lam
    assert gf2.rank(flattening["packed_rows"]) == 1 << lam
    assert rational_rank_int_rows(flattening["packed_rows"], flattening["num_cols"]) == 1 << lam
    return {
        "row_coset_count": len(u_classes),
        "col_coset_count": len(v_classes),
        "block_size": block_size,
        "reduced_permutation_matrix": perm,
        "k_u_size": len(k_u),
        "k_v_size": len(k_v),
    }


def graph_code_basis(F_rows, N):
    """Basis of the graph code ``C_F = {(x, F x)} <= GF(2)^{2N}``.

    ``F_rows[i]`` is the packed row of ``F`` giving output bit
    ``y_i = sum_j F[i,j] x_j``.  Coordinates are ordered ``(x_0..x_{N-1},
    y_0..y_{N-1})``.  The returned basis is canonical RREF.
    """
    F_rows = list(F_rows)
    rows = []
    for j in range(N):
        # Column j of F becomes the y-component of the codeword for x = e_j.
        ycol = 0
        for i in range(N):
            if (F_rows[i] >> j) & 1:
                ycol |= 1 << i
        rows.append((1 << j) | (ycol << N))
    return gf2.rref_basis(rows)


def graph_observation_rows(F_rows, N):
    """The 2N linear observation rows of the stacked matrix ``[I_N; F]``.

    Ground element ``i`` (0<=i<N) is input coordinate ``x_i`` and element
    ``N+i`` is output observation ``y_i = (F x)_i``.  The rank of any subset
    of these rows equals the projection dimension of the graph code onto the
    corresponding coordinates.
    """
    F_rows = list(F_rows)
    return [1 << i for i in range(N)] + [r & ((1 << N) - 1) for r in F_rows]
