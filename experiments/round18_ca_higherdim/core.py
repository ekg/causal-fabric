"""Exact ``d``-dimensional algebra for the Round-18 lane ``round18_ca_higherdim``.

Everything here is exact integer / GF(2) bit-mask arithmetic.  No floats, no
randomness, no clock, no third-party import, no sibling-lane import.

Conventions (declared in ``sections.section_conventions`` and ``notes.md``):

* ``d >= 2`` dimensional torus ``Z_{n_1} x ... x Z_{n_d}``, ``N = prod n_i``
  cells, coordinates written ``(i_1, ..., i_d)`` with indices modulo ``n_t``;
* mixed-radix bit index ``flat(c) = sum_t c_t * stride_t`` with
  ``stride_t = prod_{j>t} n_j`` (the last axis is the fastest), so for ``d = 2``
  the index is ``i*n + j`` exactly as in ``round18_ca_2d``;
* ring ``R_{n_1..n_d} = GF(2)[S_1..S_d]/(S_1^{n_1}+1, ..., S_d^{n_d}+1)``; bit
  ``flat(c)`` of a mask is the coefficient of ``prod_t S_t^{c_t}``;
* transfer matrix ``P_p``: ``(P_p x)_c = sum_{a in supp p} x_{c+a}`` (indices
  modulo the sides), so row ``c`` of ``P_p`` has bit ``c+a`` set for every
  ``a in supp p``;
* product is the group-ring product (GF(2) convolution on ``Z_{n_1} x ...``),
  and ``R_{n_1..n_d} = R_{n_1} (x) ... (x) R_{n_d}`` over ``GF(2)``.
"""


# ---------------------------------------------------------------------------
# generic helpers
# ---------------------------------------------------------------------------


def support(a):
    """Sorted list of set bit positions of the mask ``a``."""
    out = []
    k = 0
    x = a
    while x:
        if x & 1:
            out.append(k)
        x >>= 1
        k += 1
    return out


def weight(a):
    """Number of set bits (Hamming weight) of the mask ``a``."""
    return a.bit_count()


# ---------------------------------------------------------------------------
# GF(2) linear algebra
# ---------------------------------------------------------------------------


def rank_gf2(rows):
    """Rank over GF(2) of a list of bit-mask row vectors."""
    piv = {}
    r = 0
    for row in rows:
        x = row
        while x:
            hb = x.bit_length() - 1
            if hb in piv:
                x ^= piv[hb]
            else:
                piv[hb] = x
                r += 1
                break
    return r


def row_basis_gf2(rows):
    """GF(2) row basis (list of bit masks) of a list of bit-mask vectors."""
    piv = {}
    for row in rows:
        x = row
        while x:
            hb = x.bit_length() - 1
            if hb in piv:
                x ^= piv[hb]
            else:
                piv[hb] = x
                break
    return [piv[k] for k in sorted(piv, reverse=True)]


def solve_linear_gf2(rows, rhs, ncols):
    """Solve ``rows . x = rhs`` over GF(2); return the mask ``x`` or ``None``.

    ``rows`` is a list of bit-mask equations over ``ncols`` unknowns (bits
    ``0..ncols-1``); ``rhs`` bit ``i`` is the right-hand side of equation
    ``i``.  Free variables are set to ``0``.  The solution is verified.
    """
    full = (1 << ncols) - 1
    aug = []
    for i, row in enumerate(rows):
        aug.append(row | (((rhs >> i) & 1) << ncols))
    piv = {}
    for cur in aug:
        body = cur & full
        while body:
            hb = body.bit_length() - 1
            if hb in piv:
                cur ^= piv[hb]
                body = cur & full
            else:
                piv[hb] = cur
                break
        else:
            if (cur >> ncols) & 1:
                return None
    x = 0
    for hb in sorted(piv):
        cur = piv[hb]
        body = cur & full
        b = (cur >> ncols) & 1
        rest = body & ~(1 << hb)
        val = b ^ ((rest & x).bit_count() & 1)
        if val:
            x |= 1 << hb
    for i, row in enumerate(rows):
        if ((row & x).bit_count() & 1) != ((rhs >> i) & 1):
            return None
    return x


def kernel_basis_gf2(rows, ncols):
    """Basis (list of masks) of ``{x : rows . x = 0}`` over GF(2)."""
    piv = {}
    for cur in rows:
        body = cur
        while body:
            hb = body.bit_length() - 1
            if hb in piv:
                body ^= piv[hb]
            else:
                piv[hb] = body
                break
    pivots = sorted(piv)
    free = [j for j in range(ncols) if j not in piv]
    basis = []
    for f in free:
        vec = 1 << f
        for hb in pivots:
            rest = piv[hb] & ~(1 << hb)
            if (rest & vec).bit_count() & 1:
                vec |= 1 << hb
            else:
                vec &= ~(1 << hb)
        basis.append(vec)
    for vec in basis:
        for row in rows:
            if (row & vec).bit_count() & 1:
                raise AssertionError("kernel basis vector is not in kernel")
    return basis


def enumerate_span(basis):
    """All ``2^{len(basis)}`` elements of the span of ``basis`` (as a set)."""
    out = {0}
    for vec in basis:
        out |= {v ^ vec for v in out}
    return out


# ---------------------------------------------------------------------------
# d-dimensional torus indexing (mixed radix, last axis fastest)
# ---------------------------------------------------------------------------


def ncells(sides):
    """``N = prod_i n_i``."""
    N = 1
    for n in sides:
        N *= n
    return N


def strides_of(sides):
    """``stride_t = prod_{j>t} n_j``."""
    d = len(sides)
    st = [1] * d
    for i in range(d - 2, -1, -1):
        st[i] = st[i + 1] * sides[i + 1]
    return st


_COORD_CACHE = {}


def all_coords(sides):
    """Coordinates of every flat index ``0..N-1`` (cached per ``sides``)."""
    key = tuple(sides)
    hit = _COORD_CACHE.get(key)
    if hit is not None:
        return hit
    st = strides_of(sides)
    N = ncells(sides)
    d = len(sides)
    out = []
    for k in range(N):
        out.append(tuple((k // st[i]) % sides[i] for i in range(d)))
    _COORD_CACHE[key] = out
    return out


def flat(coord, sides):
    """Mixed-radix flat index of the coordinate tuple ``coord``."""
    st = strides_of(sides)
    return sum(coord[i] * st[i] for i in range(len(sides)))


def coords(k, sides):
    """Inverse of :func:`flat`."""
    return all_coords(sides)[k]


def dsupport(a, sides):
    """Sorted list of coordinate tuples in ``supp a``."""
    cs = all_coords(sides)
    return [cs[k] for k in support(a)]


def mask_from_coords(cs, sides):
    """Mask whose support is the given coordinate tuples (XOR-reduced)."""
    out = 0
    st = strides_of(sides)
    d = len(sides)
    for c in cs:
        f = 0
        for i in range(d):
            f += (c[i] % sides[i]) * st[i]
        out ^= 1 << f
    return out


# ---------------------------------------------------------------------------
# d-dimensional ring R_{n_1..n_d}
# ---------------------------------------------------------------------------


def dmul(a, b, sides):
    """Product in ``R_{n_1..n_d}`` (GF(2) convolution on the torus group)."""
    if a == 0 or b == 0:
        return 0
    cs = all_coords(sides)
    st = strides_of(sides)
    d = len(sides)
    out = 0
    for k in support(a):
        ca = cs[k]
        for l in support(b):
            cb = cs[l]
            f = 0
            for i in range(d):
                f += ((ca[i] + cb[i]) % sides[i]) * st[i]
            out ^= 1 << f
    return out


def dpow(a, k, sides):
    """``k``-th power in ``R_{n_1..n_d}`` (``0``-th power is ``1``)."""
    out = 1
    for _ in range(k):
        out = dmul(out, a, sides)
    return out


def dmul_matrix(a, sides):
    """Rows of the matrix of multiplication by ``a`` in ``R_{n_1..n_d}``.

    Row ``k`` is the mask ``a * S^k`` (the image of the basis cell ``k``),
    i.e. row ``c`` of ``P_a`` has bit ``c + p`` set for every ``p in supp a``.
    """
    N = ncells(sides)
    return [dmul(a, 1 << k, sides) for k in range(N)]


def drule_matrix(a, sides):
    """Transfer matrix ``P_a`` as a list of ``N`` integer rows (bit masks)."""
    cs = all_coords(sides)
    st = strides_of(sides)
    d = len(sides)
    supp = [cs[k] for k in support(a)]
    rows = []
    for k in range(N):
        c = cs[k]
        row = 0
        for p in supp:
            f = 0
            for i in range(d):
                f += ((c[i] + p[i]) % sides[i]) * st[i]
            row ^= 1 << f
        rows.append(row)
    return rows


def dis_unit(a, sides):
    """True iff ``a`` is a unit of ``R_{n_1..n_d}``."""
    return rank_gf2(dmul_matrix(a, sides)) == ncells(sides)


def dinv(a, sides):
    """Inverse of ``a`` in ``R_{n_1..n_d}``, or ``None`` if not a unit."""
    N = ncells(sides)
    cols = dmul_matrix(a, sides)
    rows = []
    for k in range(N):
        row = 0
        for j in range(N):
            if (cols[j] >> k) & 1:
                row |= 1 << j
        rows.append(row)
    x = solve_linear_gf2(rows, 1, N)
    if x is None:
        return None
    if dmul(a, x, sides) != 1:
        return None
    return x


def drev(a, sides):
    """Reversal ``prod S_t^{i_t} -> prod S_t^{-i_t}`` (transpose of ``P_a``)."""
    out = 0
    cs = all_coords(sides)
    st = strides_of(sides)
    d = len(sides)
    for k in support(a):
        c = cs[k]
        f = 0
        for i in range(d):
            f += ((-c[i]) % sides[i]) * st[i]
        out ^= 1 << f
    return out


def ddec(a, m, sides):
    """Decimation endomorphism ``prod S_t^{i_t} -> prod S_t^{m i_t}``.

    In characteristic 2 this is the Frobenius map ``x -> x^m`` when ``m = 2^a``.
    """
    out = 0
    cs = all_coords(sides)
    st = strides_of(sides)
    d = len(sides)
    for k in support(a):
        c = cs[k]
        f = 0
        for i in range(d):
            f += ((m * c[i]) % sides[i]) * st[i]
        out ^= 1 << f
    return out


# ---------------------------------------------------------------------------
# radii, boxes, coordinates
# ---------------------------------------------------------------------------


def rho_axis(a, sides, axis):
    """Causal dependency radius along ``axis`` in the current layout."""
    n = sides[axis]
    cs = all_coords(sides)
    best = 0
    for k in support(a):
        c = cs[k][axis]
        r = c if c <= n - c else n - c
        if r > best:
            best = r
    return best


def rhos(a, sides):
    """Tuple ``(rho_1, ..., rho_d)`` of per-axis causal dependency radii."""
    return tuple(rho_axis(a, sides, ax) for ax in range(len(sides)))


def box_radius_volume(radii):
    """``prod_i (2 r_i + 1)``: the size of the ``d``-dimensional box."""
    v = 1
    for r in radii:
        v *= 2 * r + 1
    return v


def box_mask(radii, sides):
    """Mask of the full box ``{c : min(c_i, n_i - c_i) <= r_i}``."""
    cs = all_coords(sides)
    st = strides_of(sides)
    d = len(sides)
    out = 0
    for k in range(ncells(sides)):
        c = cs[k]
        ok = True
        for i in range(d):
            r = c[i] if c[i] <= sides[i] - c[i] else sides[i] - c[i]
            if r > radii[i]:
                ok = False
                break
        if ok:
            f = sum(c[i] * st[i] for i in range(d))
            out ^= 1 << f
    return out


def box_cells(radii, sides):
    """Sorted flat indices of the box ``{c : dist_i(c_i, 0) <= r_i}``."""
    return support(box_mask(radii, sides))


def axis_volume(radii):
    """Communication volume of one layer: ``prod_i (2 r_i + 1)``."""
    return box_radius_volume(radii)


def positive_radius_count(radii):
    """``k = #{i : r_i >= 1}``."""
    return sum(1 for r in radii if r >= 1)


def volume_lower_bound(radii):
    """``2 sum_i r_i + k`` with ``k = #{i : r_i >= 1}`` (see notes Theorem 2)."""
    return 2 * sum(radii) + positive_radius_count(radii)


def axis_layer_volume_bound(radii):
    """``1 + 2 sum_i r_i``: the single-layer elementary lower bound."""
    return 1 + 2 * sum(radii)


# ---------------------------------------------------------------------------
# one-dimensional helpers (for the axis factors)
# ---------------------------------------------------------------------------


def rule150_centered(n):
    """``P_n = 1 + S + S^{-1}`` in ``R_n`` (bits ``0, 1, n-1``)."""
    return 1 ^ (1 << 1) ^ (1 << ((n - 1) % n))


def rule150_box(n, r=1):
    """Mask of the radius-``r`` box around ``0`` in ``R_n`` (distinct cells)."""
    m = 0
    for e in range(n):
        if min(e, n - e) <= r:
            m ^= 1 << e
    return m


def pmul(a, b, n):
    """Product in the 1D cyclic ring ``R_n``."""
    return dmul(a, b, (n,))


def pinv(a, n):
    """Inverse of ``a`` in ``R_n``, or ``None``."""
    return dinv(a, (n,))


def pis_unit(a, n):
    """True iff ``a`` is a unit of ``R_n``."""
    return dis_unit(a, (n,))


def pweight_interval(n, r):
    """Weight of the radius-``r`` box in ``R_n`` (distinct cells)."""
    return weight(rule150_box(n, r))


def prod_inverse_1d(n):
    """``P_n^{-1}`` for the Rule-150 rule (``None`` iff ``3 | n``)."""
    return pinv(rule150_centered(n), n)


# ---------------------------------------------------------------------------
# product rules, axis layers, projections, lifts
# ---------------------------------------------------------------------------


def product_rule(factors, sides):
    """Tensor-product mask ``prod_i q_i(S_i)`` in ``R_{n_1..n_d}``.

    ``factors[i]`` is a 1D mask over ``sides[i]``.  The support is the full
    cartesian product of the factor supports.
    """
    cs = [[]]
    for ax, q in enumerate(factors):
        supp = [e % sides[ax] for e in support(q)]
        cs = [base + [e] for base in cs for e in supp]
    return mask_from_coords([tuple(c) for c in cs], sides)


def axis_layer_rule(q, axis, d, sides):
    """Rule that applies the 1D mask ``q`` along ``axis`` and identity else."""
    factors = []
    for i in range(d):
        factors.append(q if i == axis else 1)
    return product_rule(factors, sides)


def coarsen(a, sides, target, hom):
    """Coarsening GF(2)-algebra homomorphism induced by a group homomorphism.

    ``hom`` is a list of ``d`` target-side residues ``h_t`` defining
    ``phi(c) = sum_t c_t h_t mod target`` on the torus group
    ``Z_{n_1} x ... x Z_{n_d} -> Z_{target}``.  The coefficient of ``S^e`` is
    the XOR of the coefficients of ``a`` over the fibre ``phi^{-1}(e)``.
    """
    out = 0
    cs = all_coords(sides)
    for k in support(a):
        c = cs[k]
        e = sum(c[t] * hom[t] for t in range(len(sides))) % target
        out ^= 1 << e
    return out


def axis_projection(a, sides, axis):
    """``R_{n_1..n_d} -> R_{n_axis}``: sum coefficients over the other axes."""
    hom = [0] * len(sides)
    hom[axis] = 1
    return coarsen(a, sides, sides[axis], hom)


def dilation_lift(q, steps, sides):
    """Dilation lift ``psi_iota(S^e) = prod_t S_t^{steps_t e}``.

    Well defined (a GF(2)-algebra homomorphism) iff ``sides[t] | m_0 * steps_t``
    for a common source length ``m_0`` (checked at the call site).
    """
    out = 0
    for e in support(q):
        out ^= 1 << flat(tuple((steps[t] * e) % sides[t]
                               for t in range(len(sides))), sides)
    return out


# ---------------------------------------------------------------------------
# automorphism group of Z_{n_1} x ... x Z_{n_d}
# ---------------------------------------------------------------------------


def automorphisms(sides, expect_max=None):
    """All group automorphisms of the torus group, as tuples of generator images.

    ``phi[j]`` is the coordinate tuple of the image of the ``j``-th generator.
    Enumerated exactly by well-definedness (``n_j * phi[j] = 0`` in the target
    group for each generator ``j``) plus bijectivity (the ``N`` element images
    are all distinct; finite ``N -> N``).
    """
    d = len(sides)
    N = ncells(sides)
    cs = all_coords(sides)
    # G = Z_{n_1} x ... x Z_{n_d} = <e_1> x ... x <e_d> with ord(e_j) = n_j, so
    # an assignment of images ``g_j = phi(e_j)`` extends to a group
    # homomorphism iff ``n_j * g_j = 0`` in G for every j (i.e. n_j * g_j[t]
    # = 0 mod n_t for every target axis t); the map is an automorphism iff it
    # is bijective (finite group of size N).
    if expect_max is not None and N ** d > expect_max:
        raise AssertionError("automorphism enumeration cap exceeded")
    admissible = []
    for j in range(d):
        admissible.append([k for k in range(N)
                           if all((sides[j] * cs[k][t]) % sides[t] == 0
                                  for t in range(d))])
    out = []
    st = strides_of(sides)
    for idx_tuple in _tuples_of_lists(admissible):
        gen = [cs[i] for i in idx_tuple]
        seen = set()
        good = True
        for k in range(N):
            c = cs[k]
            v = [0] * d
            for j in range(d):
                cj = c[j]
                if cj:
                    g = gen[j]
                    for t in range(d):
                        v[t] += cj * g[t]
            f = 0
            for t in range(d):
                f += (v[t] % sides[t]) * st[t]
            if f in seen:
                good = False
                break
            seen.add(f)
        if good and len(seen) == N:
            out.append(tuple(gen))
    return out


def _tuples(rng, d):
    """Cartesian power ``rng^d`` as tuples (exact, no itertools import)."""
    out = [()]
    for _ in range(d):
        out = [t + (v,) for t in out for v in rng]
    return out


def _tuples_of_lists(lists):
    """Cartesian product of a list of iterables as tuples (exact)."""
    out = [()]
    for lst in lists:
        out = [t + (v,) for t in out for v in lst]
    return out


def apply_aut(a, phi, sides):
    """Image of the mask ``a`` under the torus automorphism ``phi``."""
    d = len(sides)
    st = strides_of(sides)
    cs = all_coords(sides)
    out = 0
    for k in support(a):
        c = cs[k]
        v = [0] * d
        for j in range(d):
            cj = c[j]
            if cj:
                g = phi[j]
                for t in range(d):
                    v[t] += cj * g[t]
        f = 0
        for t in range(d):
            f += (v[t] % sides[t]) * st[t]
        out ^= 1 << f
    return out


def aut_radii_profile(a, sides, autos):
    """Layout-invariant (Aut-minimised) radius coordinates of the mask ``a``.

    Returns minima over ``Aut(Z_{n_1} x ... x Z_{n_d})`` of the per-axis
    radii, the radius sum, the box volume, the summed-per-axis-minimum
    reference, and the weight.
    """
    per_axis_min = None
    best_sum = None
    best_sum_multi = None
    best_vol = None
    for phi in autos:
        img = apply_aut(a, phi, sides)
        r = rhos(img, sides)
        s = sum(r)
        v = box_radius_volume(r)
        if best_sum is None or s < best_sum:
            best_sum = s
            best_sum_multi = r
        if best_vol is None or v < best_vol:
            best_vol = v
        if per_axis_min is None:
            per_axis_min = list(r)
        else:
            per_axis_min = [min(per_axis_min[i], r[i])
                            for i in range(len(sides))]
    return {
        "radii_min_sum": best_sum_multi,
        "sum_min": best_sum,
        "Vol_aut": best_vol,
        "per_axis_min": per_axis_min,
        "sum_of_per_axis_min": sum(per_axis_min),
        "weight": weight(a),
    }


# ---------------------------------------------------------------------------
# graph code C_P = {(x, P x)} on 2N labelled legs and exact cut invariants
# ---------------------------------------------------------------------------


def code_rows(a, sides):
    """Rows of the graph code ``C_P = {(x, P x) : x in F_2^N}``.

    Row ``i`` is the bit mask over the ``2N`` labelled legs
    ``x_0..x_{N-1}, y_0..y_{N-1}`` recording which coordinates of ``(x, Px)``
    depend on ``x_i``: leg ``x_i`` itself plus every ``y_k`` with
    ``P[k][i] = 1``, i.e. ``k = i + p`` for ``p in supp a``.
    """
    N = ncells(sides)
    cs = all_coords(sides)
    st = strides_of(sides)
    d = len(sides)
    supp = [cs[k] for k in support(a)]
    rows = []
    for i in range(N):
        c = cs[i]
        row = 1 << i
        for p in supp:
            f = 0
            for t in range(d):
                f += ((c[t] + p[t]) % sides[t]) * st[t]
            row ^= 1 << (N + f)
        rows.append(row)
    return rows


def code_rank_rows(rows, legmask):
    """``r_C(A) = dim proj_A(C)`` from precomputed code rows."""
    return rank_gf2([row & legmask for row in rows])


def code_lambda_rows(rows, N, legmask):
    """Matroid connectivity ``lambda_C(A) = r(A) + r(A^c) - dim C``."""
    full = (1 << (2 * N)) - 1
    return (code_rank_rows(rows, legmask)
            + code_rank_rows(rows, full ^ legmask) - N)


def leg_mask(sides_list):
    """Leg-subset mask from a list of leg indices in ``0..2N-1``."""
    out = 0
    for k in sorted(sides_list):
        out |= 1 << k
    return out


def small_side_reps(N, max_side):
    """Labeled cuts with ``|A| <= max_side`` (one representative per pair)."""
    out = []
    for s in range(1, max_side + 1):
        for combo in _combinations(range(2 * N), s):
            out.append(leg_mask(combo))
    return out


def _combinations(seq, k):
    """``k``-subsets of ``seq`` as tuples (exact, no itertools import)."""
    seq = list(seq)
    n = len(seq)
    if k == 0:
        return [()]
    if k > n:
        return []
    out = []
    stack = [(0, ())]
    while stack:
        start, cur = stack.pop()
        if len(cur) == k:
            out.append(cur)
            continue
        for i in range(start, n):
            stack.append((i + 1, cur + (seq[i],)))
    return out


def all_cut_masks(N):
    """All nonempty proper labeled cuts (both members of every pair)."""
    full = (1 << (2 * N)) - 1
    out = []
    for A in range(1, full):
        out.append(A)
    return out


# ---------------------------------------------------------------------------
# exact integer Gram matrices and characteristic polynomials
# ---------------------------------------------------------------------------


def cut_subspaces(a, sides, legmask):
    """Exact subspaces of a labeled cut.

    Returns ``(P_set, L_set, rA, dimL)`` in bit masks over the ``|A|`` legs of
    ``A`` in increasing leg order, with ``P_set = proj_A(C_P)`` and
    ``L_set = L_A = {v in F_2^A : (v, 0) in C_P}``.
    """
    N = ncells(sides)
    full = (1 << (2 * N)) - 1
    compl = full ^ legmask
    legs_in = [k for k in range(2 * N) if (legmask >> k) & 1]
    rows = code_rows(a, sides)
    proj_rows = []
    for row in rows:
        v = 0
        for t, leg in enumerate(legs_in):
            if (row >> leg) & 1:
                v |= 1 << t
        if v:
            proj_rows.append(v)
    basis = row_basis_gf2(proj_rows)
    rA = len(basis)
    P_set = enumerate_span(basis)
    # L_A: {(x|_A, (Px)|_A) : x in X0} with X0 = {x : x_j = 0 for x-legs in
    # A^c and (Px)_k = 0 for y-legs in A^c}
    prows = dmul_matrix(a, sides)
    accept = []
    for k in range(2 * N):
        if (compl >> k) & 1:
            if k < N:
                accept.append(1 << k)
            else:
                accept.append(prows[k - N])
    kb = kernel_basis_gf2(accept, N)
    members = set()
    for x in enumerate_span(kb):
        px = 0
        for k in range(N):
            if (prows[k] & x).bit_count() & 1:
                px |= 1 << k
        val = 0
        for t, leg in enumerate(legs_in):
            bit = ((x >> leg) & 1) if leg < N else ((px >> (leg - N)) & 1)
            if bit:
                val |= 1 << t
        members.add(val)
    if len(members) != (1 << len(kb)):
        raise AssertionError("K_{A^c} image is not injective")
    L_set = members
    dimL = len(kb)
    if not L_set.issubset(P_set):
        raise AssertionError("L_A is not contained in proj_A(C)")
    return P_set, L_set, rA, dimL


def gram_matrix(a, sides, legmask):
    """Exact integer Gram matrix ``M_A M_A^T`` of the equal-superposition tensor.

    Entry ``(u, v)`` equals ``2^{N - r(A)}`` when ``u, v in proj_A(C_P)`` and
    ``u xor v in L_A``, and ``0`` otherwise.
    """
    N = ncells(sides)
    P_set, L_set, rA, dimL = cut_subspaces(a, sides, legmask)
    size = 1 << legmask.bit_count()
    if size > 16:
        raise AssertionError("Gram spot matrices are restricted to |A| <= 4")
    value = 1 << (N - rA)
    G = []
    for u in range(size):
        row = []
        for v in range(size):
            ok = (u in P_set) and (v in P_set) and ((u ^ v) in L_set)
            row.append(value if ok else 0)
        G.append(row)
    return G, dimL, size


def charpoly_int(A):
    """Exact integer characteristic polynomial of a square integer matrix.

    Faddeev-LeVerrier over ``Z``; coefficient list ``[c_0, ..., c_n]`` of
    ``det(x I - A) = sum c_k x^k``.
    """
    n = len(A)
    if n == 0:
        return [1]

    def matmul(X, Y):
        nn = len(X)
        return [[sum(X[i][k] * Y[k][j] for k in range(nn))
                 for j in range(nn)] for i in range(nn)]

    M = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    coeffs = [0] * (n + 1)
    coeffs[n] = 1
    for k in range(1, n + 1):
        AM = matmul(A, M)
        c = -sum(AM[i][i] for i in range(n)) // k
        coeffs[n - k] = c
        M = [[AM[i][j] + (c if i == j else 0) for j in range(n)]
             for i in range(n)]
    return coeffs


def flat_charpoly_ok(coeffs, size, lam, N):
    """Exact check of the predicted flat Gram characteristic polynomial.

    Predicts ``det(xI - G) = x^(size - 2^lam) * (x - 2^(N-lam))^(2^lam)``.
    """
    e = 1 << lam
    if size < e:
        return False
    r = 1 << (N - lam)
    poly = [0] * (size - e) + [1]
    for _ in range(e):
        new = [0] * (len(poly) + 1)
        for k, c in enumerate(poly):
            new[k + 1] += c
            new[k] -= c * r
        poly = new
    return poly == coeffs
