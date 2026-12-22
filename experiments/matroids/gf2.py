"""Packed GF(2) linear algebra for subspace and matroid computations.

Vectors are Python integers: bit ``i`` is coordinate ``i``.  All arithmetic
here is exact over GF(2).  No numerical tolerances are used.
"""

from __future__ import annotations


def echelon_basis(rows):
    """Return an independent basis (not necessarily reduced) spanning ``rows``."""
    pivots = {}
    for row in rows:
        x = row
        while x:
            p = x.bit_length() - 1
            if p in pivots:
                x ^= pivots[p]
            else:
                pivots[p] = x
                break
    return tuple(pivots[p] for p in sorted(pivots, reverse=True))


def rank(rows):
    """Rank of a list of packed GF(2) row vectors."""
    return len(echelon_basis(rows))


def rref_basis(rows):
    """Canonical reduced row-echelon basis (pivots descending highest-bit order).

    Two rowspaces are equal iff their canonical tuples are equal.
    """
    pivots = {}
    for row in rows:
        x = row
        # Reduce x against every existing pivot row (descending pivot order).
        for p in sorted(pivots.keys(), reverse=True):
            if (x >> p) & 1:
                x ^= pivots[p]
        if not x:
            continue
        new_p = x.bit_length() - 1
        # Eliminate the new pivot from every existing row.
        for q in list(pivots.keys()):
            if (pivots[q] >> new_p) & 1:
                pivots[q] ^= x
        pivots[new_p] = x
    return tuple(pivots[p] for p in sorted(pivots, reverse=True))


def nullspace(rows, ncols):
    """Basis of ``{x in GF(2)^ncols : r . x = 0 for every packed row r}``.

    ``rows`` are packed over the first ``ncols`` coordinate bits.  The returned
    vectors are packed coefficient vectors of length ``ncols``.
    """
    mat = [r for r in rows if r]
    pivots = []
    r = 0
    m = len(mat)
    for col in range(ncols):
        sel = None
        for i in range(r, m):
            if (mat[i] >> col) & 1:
                sel = i
                break
        if sel is None:
            continue
        mat[r], mat[sel] = mat[sel], mat[r]
        for i in range(m):
            if i != r and ((mat[i] >> col) & 1):
                mat[i] ^= mat[r]
        pivots.append(col)
        r += 1
        if r == m:
            break
    mat = mat[:r]
    pivot_set = set(pivots)
    out = []
    for free in range(ncols):
        if free in pivot_set:
            continue
        v = 1 << free
        for j, p in enumerate(pivots):
            if (mat[j] >> free) & 1:
                v |= 1 << p
        out.append(v)
    return out


def subspace_sum_basis(*bases):
    """An independent basis of the sum of supplied subspaces."""
    rows = []
    for b in bases:
        rows.extend(b)
    return echelon_basis(rows)


def subspace_intersection_basis(basis_a, basis_b):
    """An independent basis of the intersection of two rowspaces."""
    basis_a = tuple(basis_a)
    basis_b = tuple(basis_b)
    da, db = len(basis_a), len(basis_b)
    if da == 0 or db == 0:
        return ()
    all_or = 0
    for r in basis_a:
        all_or |= r
    for r in basis_b:
        all_or |= r
    if all_or == 0:
        return ()
    width = all_or.bit_length()
    eqs = []
    for c in range(width):
        eq = 0
        for i, r in enumerate(basis_a):
            if (r >> c) & 1:
                eq |= 1 << i
        for j, r in enumerate(basis_b):
            if (r >> c) & 1:
                eq |= 1 << (da + j)
        if eq:
            eqs.append(eq)
    coeff_basis = nullspace(eqs, da + db)
    mask_a = (1 << da) - 1
    out = []
    for coeff in coeff_basis:
        alpha = coeff & mask_a
        v = 0
        x = alpha
        while x:
            lsb = x & -x
            i = lsb.bit_length() - 1
            v ^= basis_a[i]
            x ^= lsb
        out.append(v)
    return echelon_basis(out)


def kernel_on_coords(basis, zero_mask):
    """Basis of elements of rowspace ``basis`` that are zero on ``zero_mask``.

    Returns ambient packed vectors (subspace of the rowspace), not coefficient
    vectors.  The input ``basis`` must be independent so that the map from
    coefficient vectors to ambient vectors is injective.
    """
    basis = tuple(basis)
    d = len(basis)
    if d == 0:
        return ()
    eqs = []
    m = zero_mask
    while m:
        lsb = m & -m
        coord = lsb.bit_length() - 1
        coeff = 0
        for i, row in enumerate(basis):
            if (row >> coord) & 1:
                coeff |= 1 << i
        if coeff:
            eqs.append(coeff)
        m ^= lsb
    if not eqs:
        return echelon_basis(basis)
    out = []
    for coeff in nullspace(eqs, d):
        v = 0
        x = coeff
        while x:
            lsb = x & -x
            i = lsb.bit_length() - 1
            v ^= basis[i]
            x ^= lsb
        out.append(v)
    return echelon_basis(out)


def projection_dim(basis, mask):
    """Dimension of the projection of a subspace onto coordinates in ``mask``."""
    return rank([r & mask for r in basis])


def rank_oracle_from_basis(basis, ground_size):
    """Return the labeled matroid rank function ``r(S) = dim proj_S(rowspace)``.

    ``S`` is a bitmask over ``ground_size`` coordinates.
    """
    basis = tuple(basis)

    def oracle(mask):
        return rank([r & mask for r in basis])

    return oracle


def reconstruct_from_rank_oracle(rank_func, ground_size):
    """Reconstruct a GF(2) representation from a full labeled rank oracle.

    For a binary matroid a labeled rank function determines the represented
    rowspace up to row operations, and over GF(2) with fixed labels row
    operations do not change the rowspace.  Returns a canonical basis of that
    rowspace in GF(2)^ground_size.
    """
    basis_elems = []
    current_rank = 0
    mask_basis = 0
    for e in range(ground_size):
        new_mask = mask_basis | (1 << e)
        new_rank = rank_func(new_mask)
        if new_rank > current_rank:
            basis_elems.append(e)
            mask_basis = new_mask
            current_rank = new_rank
    n = current_rank
    basis_index = {e: i for i, e in enumerate(basis_elems)}
    columns = {}
    for e, i in basis_index.items():
        columns[e] = 1 << i
    for e in range(ground_size):
        if e in basis_index:
            continue
        col = 0
        for b, i in basis_index.items():
            candidate = (mask_basis ^ (1 << b)) | (1 << e)
            if rank_func(candidate) == n:
                col |= 1 << i
        columns[e] = col
    rows = []
    for i in range(n):
        row = 0
        for e in range(ground_size):
            if (columns[e] >> i) & 1:
                row |= 1 << e
        rows.append(row)
    return rref_basis(rows)
