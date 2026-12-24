"""Exact algebra for the Round-18 Wave-10 lane ``round18_ca_2d``.

Everything here is exact integer / GF(2) bit-mask arithmetic.  No floats, no
randomness, no clock, no third-party import, no sibling-lane import.

Conventions (declared in ``sections.section_conventions`` and ``notes.md``):

* one-dimensional ring ``R_n = GF(2)[S]/(S^n+1)``; bit ``e`` of a mask is the
  coefficient of ``S^e``;
* two-dimensional torus ring ``R_{m,n} = GF(2)[S,T]/(S^m+1, T^n+1)``; bit
  ``i*n + j`` of a mask is the coefficient of ``S^i T^j`` (cell ``(i, j)``);
* transfer matrix ``P_p``: ``(P_p x)_(i,j) = sum_{(a,b) in supp p} x_(i+a, j+b)``
  (all indices modulo the torus side lengths), so row ``(i,j)`` of ``P_p`` has
  bit ``(i+a, j+b)`` set for every ``(a,b) in supp p``;
* polynomial product is the group-ring product (GF(2) convolution reduced
  modulo the torus relations), and ``R_{m,n} = R_m (x) R_n`` over ``GF(2)``.
"""

from math import gcd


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


def solve_linear_gf2(rows, rhs, ncols):
    """Solve ``rows . x = rhs`` over GF(2); return the mask ``x`` or ``None``.

    ``rows`` is a list of bit-mask equations over ``ncols`` unknowns (bits
    ``0..ncols-1``), ``rhs`` is a bit mask whose bit ``i`` is the right-hand
    side of equation ``i``.  Free variables are set to ``0``.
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
    # exact verification of the basis
    for vec in basis:
        for row in rows:
            if (row & vec).bit_count() & 1:
                raise AssertionError("kernel basis vector is not in kernel")
    return basis


# ---------------------------------------------------------------------------
# one-dimensional cyclic ring R_n = GF(2)[S]/(S^n+1)
# ---------------------------------------------------------------------------


def pmul(a, b, n):
    """Product in ``R_n`` (GF(2) cyclic convolution)."""
    out = 0
    for e in support(a):
        for f in support(b):
            out ^= 1 << ((e + f) % n)
    return out


def ppow(a, k, n):
    """``k``-th power in ``R_n`` (``k >= 0``, ``0``-th power is ``1``)."""
    out = 1
    for _ in range(k):
        out = pmul(out, a, n)
    return out


def pdec(a, m, n):
    """Decimation ``phi_m``: ``S^e -> S^(m e)`` (a ring endomorphism)."""
    out = 0
    for e in support(a):
        out ^= 1 << ((m * e) % n)
    return out


def prev(a, n):
    """Reversal ``S^e -> S^(-e)`` (automorphism, transpose of the circulant)."""
    out = 0
    for e in support(a):
        out ^= 1 << ((-e) % n)
    return out


def rho1(a, n):
    """Layout-fixed causal dependency radius in ``R_n``: ``max_e min(e, n-e)``."""
    return max((min(e, n - e) for e in support(a)), default=0)


def interval_length(a, n):
    """Number of cells of the shortest cyclic interval containing ``supp a``."""
    if a == 0:
        return 0
    pts = sorted(set(support(a)))
    if len(pts) == len(range(n)):
        return n
    gaps = []
    for idx in range(len(pts)):
        nxt = pts[(idx + 1) % len(pts)]
        gap = (nxt - pts[idx]) % n
        gaps.append(gap)
    maxgap = max(gaps)
    return n - maxgap + 1


def pmul_matrix(a, n):
    """Rows of the matrix of multiplication by ``a`` in ``R_n``."""
    return [pmul(a, 1 << k, n) for k in range(n)]


def pis_unit(a, n):
    """True iff ``a`` is a unit of ``R_n``."""
    return rank_gf2(pmul_matrix(a, n)) == n


def pinv(a, n):
    """Inverse of ``a`` in ``R_n``, or ``None`` if ``a`` is not a unit."""
    cols = [pmul(a, 1 << j, n) for j in range(n)]
    rows = []
    for k in range(n):
        row = 0
        for j in range(n):
            if (cols[j] >> k) & 1:
                row |= 1 << j
        rows.append(row)
    x = solve_linear_gf2(rows, 1, n)
    if x is None:
        return None
    if pmul(a, x, n) != 1:
        return None
    return x


def rule150_centered(n):
    """``P_n = 1 + S + S^(-1)`` in ``R_n`` (mask with bits ``0, 1, n-1``)."""
    return 1 ^ (1 << 1) ^ (1 << ((n - 1) % n))


def unit_census(n):
    """All masks ``a`` in ``1..2^n-1`` that are units of ``R_n`` (small n)."""
    return [a for a in range(1, 1 << n) if pis_unit(a, n)]


# ---------------------------------------------------------------------------
# two-dimensional torus ring R_{m,n} = GF(2)[S,T]/(S^m+1, T^n+1)
# ---------------------------------------------------------------------------


def bmul(a, b, m, n):
    """Product in ``R_{m,n}`` (GF(2) convolution on ``Z_m x Z_n``)."""
    out = 0
    for k in support(a):
        i, j = divmod(k, n)
        for l in support(b):
            p, q = divmod(l, n)
            out ^= 1 << (((i + p) % m) * n + ((j + q) % n))
    return out


def bpow(a, k, m, n):
    """``k``-th power in ``R_{m,n}``."""
    out = 1
    for _ in range(k):
        out = bmul(out, a, m, n)
    return out


def bmul_matrix(a, m, n):
    """Rows of the matrix of multiplication by ``a`` in ``R_{m,n}``.

    Row ``k = i*n + j`` is the mask ``a * S^i T^j``, i.e. the image of the
    basis cell ``(i, j)``; equivalently row ``(i,j)`` of the transfer matrix
    ``P_a`` has bit ``(i+p, j+q)`` set for every ``(p,q) in supp a``.
    """
    out = []
    for k in range(m * n):
        i, j = divmod(k, n)
        row = 0
        for l in support(a):
            p, q = divmod(l, n)
            row ^= 1 << (((i + p) % m) * n + ((j + q) % n))
        out.append(row)
    return out


def bis_unit(a, m, n):
    """True iff ``a`` is a unit of ``R_{m,n}``."""
    return rank_gf2(bmul_matrix(a, m, n)) == m * n


def binv(a, m, n):
    """Inverse of ``a`` in ``R_{m,n}``, or ``None`` if not a unit."""
    N = m * n
    cols = bmul_matrix(a, m, n)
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
    if bmul(a, x, m, n) != 1:
        return None
    return x


def brev(a, m, n):
    """Reversal ``S^i T^j -> S^(-i) T^(-j)``; transpose of the circulant."""
    out = 0
    for k in support(a):
        i, j = divmod(k, n)
        out ^= 1 << (((-i) % m) * n + ((-j) % n))
    return out


def bdec(a, c, d, m, n):
    """Decimation automorphism ``S^i T^j -> S^(c i) T^(d j)`` (units ``c, d``)."""
    out = 0
    for k in support(a):
        i, j = divmod(k, n)
        out ^= 1 << (((c * i) % m) * n + ((d * j) % n))
    return out


def rho_rows(a, m, n):
    """Row causal dependency radius: ``max_{(i,j) in supp a} min(i, m-i)``."""
    return max((min(k // n, m - (k // n)) for k in support(a)), default=0)


def rho_cols(a, m, n):
    """Column causal dependency radius: ``max min(j, n-j)``."""
    return max((min(k % n, n - (k % n)) for k in support(a)), default=0)


def rho_iso(a, m, n):
    """Isotropic (square-layer) causal dependency radius ``max(rho_rows, rho_cols)``."""
    return max(rho_rows(a, m, n), rho_cols(a, m, n))


def bounding_volume(a, m, n):
    """``(2*rho_rows+1) * (2*rho_cols+1)`` for the mask ``a``."""
    return (2 * rho_rows(a, m, n) + 1) * (2 * rho_cols(a, m, n) + 1)


def row_proj(a, m, n):
    """Coarsening homomorphism ``rho_row: R_{m,n} -> R_m``, ``T -> 1``.

    The coefficient of ``S^i`` is the XOR over the whole row ``j in Z_n``
    (a ring homomorphism, not an OR-projection).
    """
    out = 0
    for k in support(a):
        i, _j = divmod(k, n)
        out ^= 1 << i
    return out


def col_proj(a, m, n):
    """Coarsening homomorphism ``R_{m,n} -> R_n``, ``S -> 1``."""
    out = 0
    for k in support(a):
        _i, j = divmod(k, n)
        out ^= 1 << j
    return out


def lift_row(q, m, n):
    """Lifting ``psi: R_m -> R_{m,n}``, ``S^e -> S^e`` (support in row 0)."""
    out = 0
    for e in support(q):
        out ^= 1 << (e * n)
    return out


def lift_col(r, m, n):
    """Lifting ``R_n -> R_{m,n}``, ``T^f -> T^f`` (support in column 0)."""
    out = 0
    for f in support(r):
        out ^= 1 << f
    return out


def product_rule(q, r, m, n):
    """Tensor-product mask ``q(S) r(T)`` in ``R_{m,n}``."""
    out = 0
    for i in support(q):
        for j in support(r):
            out ^= 1 << (i * n + j)
    return out


def diagonal_lift(q, d, a, b, m, n):
    """Dilation lift ``psi_iota: R_d -> R_{m,n}`` for ``iota(e) = (a e, b e)``.

    Well defined (a GF(2)-algebra homomorphism) whenever ``m | d*a`` and
    ``n | d*b``.
    """
    out = 0
    for e in support(q):
        out ^= 1 << (((a * e) % m) * n + ((b * e) % n))
    return out


# ---------------------------------------------------------------------------
# automorphism group of the torus group Z_m x Z_n
# ---------------------------------------------------------------------------


def automorphisms(m, n):
    """All group automorphisms of ``Z_m x Z_n`` as tuples ``(A, B, C, D)``.

    ``(A, B, C, D)`` denotes the homomorphism
    ``phi(i, j) = (A i + C j mod m, B i + D j mod n)``.
    Enumerated exactly by well-definedness (``n | m B``, ``m | n C``) plus
    injectivity (only ``(0,0)`` maps to ``(0,0)``).
    """
    out = []
    for A in range(m):
        for B in range(n):
            if (m * B) % n:
                continue
            for C in range(m):
                if (n * C) % m:
                    continue
                for D in range(n):
                    ok = True
                    for i in range(m):
                        for j in range(n):
                            if i == 0 and j == 0:
                                continue
                            if (i * A + j * C) % m == 0 and (i * B + j * D) % n == 0:
                                ok = False
                                break
                        if not ok:
                            break
                    if ok:
                        out.append((A, B, C, D))
    return out


def apply_aut(a, M, m, n):
    """Image of the mask ``a`` under the torus automorphism ``M``."""
    A, B, C, D = M
    out = 0
    for k in support(a):
        i, j = divmod(k, n)
        out ^= 1 << (((i * A + j * C) % m) * n + ((i * B + j * D) % n))
    return out


def aut_radii_profile(a, m, n, autos=None):
    """Layout-invariant (Aut-minimised) radius coordinates of the mask ``a``.

    Returns a dict with the minimum over ``Aut(Z_m x Z_n)`` of ``rho_rows``,
    ``rho_cols``, the isotropic radius and the rectangle volume, all exact.
    """
    if autos is None:
        autos = automorphisms(m, n)
    r1 = None
    r2 = None
    iso = None
    vol = None
    for M in autos:
        img = apply_aut(a, M, m, n)
        x1 = rho_rows(img, m, n)
        x2 = rho_cols(img, m, n)
        r1 = x1 if r1 is None or x1 < r1 else r1
        r2 = x2 if r2 is None or x2 < r2 else r2
        y = max(x1, x2)
        iso = y if iso is None or y < iso else iso
        v = (2 * x1 + 1) * (2 * x2 + 1)
        vol = v if vol is None or v < vol else vol
    return {
        "R_aut_row": r1,
        "R_aut_col": r2,
        "R_aut_iso": iso,
        "Vol_aut": vol,
        "weight": weight(a),
    }


# ---------------------------------------------------------------------------
# graph code C_P = {(x, P x)} on 2N labelled legs and exact cut invariants
# ---------------------------------------------------------------------------

LH = "x"   # leg name prefix for input legs
RH = "y"   # leg name prefix for output legs


def code_rows(a, m, n):
    """Rows of the graph code ``C_P = {(x, P x) : x in F_2^N}``.

    Row ``i`` (``0 <= i < N``) is the bit mask over the ``2N`` labelled legs
    ``x_0..x_{N-1}, y_0..y_{N-1}`` recording which coordinates of ``(x, Px)``
    depend on ``x_i``: leg ``x_i`` itself plus every ``y_k`` with
    ``P[k][i] = 1``.
    """
    N = m * n
    rows = []
    for i in range(N):
        row = 1 << i
        for k in support(a):
            p, q = divmod(k, n)
            ii, jj = divmod(i, n)
            # (Px)_(ii,jj) = sum_{(p,q) in supp a} x_{(ii+p, jj+q)}
            r, c = (ii + p) % m, (jj + q) % n
            row |= 1 << (N + r * n + c)
        rows.append(row)
    return rows


def code_rank_rows(rows, legmask):
    """``r_C(A)`` from precomputed code rows."""
    return rank_gf2([row & legmask for row in rows])


def code_rank(a, m, n, legmask):
    """``r_C(A) = dim proj_A(C)`` for ``C = C_{P_a}`` and leg subset ``A``."""
    return code_rank_rows(code_rows(a, m, n), legmask)


def code_lambda_rows(rows, N, legmask):
    """Matroid connectivity from precomputed code rows (code dimension ``N``)."""
    full = (1 << (2 * N)) - 1
    return (code_rank_rows(rows, legmask)
            + code_rank_rows(rows, full ^ legmask) - N)


def code_lambda(a, m, n, legmask):
    """Matroid connectivity ``lambda_C(A) = r(A) + r(A^c) - r(E)``."""
    N = m * n
    return code_lambda_rows(code_rows(a, m, n), N, legmask)


def leg_mask(sides, N):
    """Leg-subset mask from a sorted list of leg indices in ``0..2N-1``."""
    out = 0
    for k in sides:
        out |= 1 << k
    return out


def small_side_cuts(N, max_side):
    """All labeled cuts ``A`` with ``min(|A|, 2N-|A|) <= max_side``.

    Both members of every complement pair are included, since the labeled-cut
    statement quantifies over all nonempty proper subsets.
    """
    full = (1 << (2 * N)) - 1
    reps = small_side_reps(N, max_side)
    seen = set()
    out = []
    for A in reps:
        for B in (A, full ^ A):
            if B and B != full and B not in seen:
                seen.add(B)
                out.append(B)
    out.sort()
    return out


def small_side_reps(N, max_side):
    """Labeled cuts of side ``<= max_side`` (one representative per pair)."""
    from itertools import combinations
    out = []
    for s in range(1, max_side + 1):
        for combo in combinations(range(2 * N), s):
            out.append(leg_mask(combo, N))
    return out


# ---------------------------------------------------------------------------
# exact integer Gram matrices and characteristic polynomials
# ---------------------------------------------------------------------------


def gram_subspace(a, m, n, legmask):
    """Subspace ``L_A = {v in F_2^A : (v, 0) in C_P}`` as an explicit set.

    Returned as ``(members, dim)`` where ``members`` is the sorted list of the
    ``2^dim`` bit masks over the ``|A|`` legs of ``A`` in increasing leg order;
    ``dim = N - r_C(A^c)`` with ``N = m*n``.
    """
    N = m * n
    full = (1 << (2 * N)) - 1
    compl = full ^ legmask
    legs_in = [k for k in range(2 * N) if (legmask >> k) & 1]
    # X0 = {x : x_j = 0 for x-legs j in A^c, (Px)_k = 0 for y-legs k in A^c}
    rows_accept = []
    rhs = []
    for k in range(2 * N):
        if (compl >> k) & 1:
            if k < N:
                rows_accept.append(1 << k)      # x_k = 0
                rhs.append(0)
            else:
                # row (k-N) of P: coefficients over the x-legs
                prows = bmul_matrix(a, m, n)
                rows_accept.append(prows[k - N])
                rhs.append(0)
    basis = kernel_basis_gf2(rows_accept, N)
    # image of X0 under x -> (x|_A, (Px)|_A)
    prows = bmul_matrix(a, m, n)
    members = []
    for bits in range(1 << len(basis)):
        x = 0
        for t, vec in enumerate(basis):
            if (bits >> t) & 1:
                x ^= vec
        px = 0
        for k in range(N):
            if (prows[k] & x).bit_count() & 1:
                px |= 1 << k
        val = 0
        for t, leg in enumerate(legs_in):
            if leg < N:
                bit = (x >> leg) & 1
            else:
                bit = (px >> (leg - N)) & 1
            if bit:
                val |= 1 << t
        members.append(val)
    members = sorted(set(members))
    if len(members) != (1 << len(basis)):
        raise AssertionError("K_{A^c} image is not injective")
    return members, len(basis)


def cut_subspaces(a, m, n, legmask):
    """Exact subspaces of a labeled cut.

    Returns ``(P_set, L_set, rA, dimL)`` where, in bit masks over the ``|A|``
    legs of ``A`` in increasing leg order:

    * ``P_set`` is ``proj_A(C_P)`` (the projection subspace), size ``2^{r(A)}``;
    * ``L_set`` is ``L_A = {v in F_2^A : (v, 0) in C_P}``, size ``2^{N-r(A^c)}``.
    """
    N = m * n
    legs_in = [k for k in range(2 * N) if (legmask >> k) & 1]
    rows = code_rows(a, m, n)
    # projected generator rows in A-coordinates
    proj_rows = []
    for row in rows:
        v = 0
        for t, leg in enumerate(legs_in):
            if (row >> leg) & 1:
                v |= 1 << t
        if v:
            proj_rows.append(v)
    basis = _row_basis(proj_rows)
    rA = len(basis)
    P_set = _enumerate_span(basis)
    members, dimL = gram_subspace(a, m, n, legmask)
    L_set = set(members)
    if len(P_set) != (1 << rA) or len(L_set) != (1 << dimL):
        raise AssertionError("subspace enumeration size mismatch")
    if not L_set.issubset(P_set):
        raise AssertionError("L_A is not contained in proj_A(C)")
    return P_set, L_set, rA, dimL


def _row_basis(rows):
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


def _enumerate_span(basis):
    """All ``2^{len(basis)}`` elements of the span of ``basis`` (as a set)."""
    out = {0}
    for vec in basis:
        out |= {v ^ vec for v in out}
    return out


def gram_matrix(a, m, n, legmask):
    """Exact integer Gram matrix ``M_A M_A^T`` of the equal-superposition tensor.

    Rows and columns are indexed by the ``2^|A|`` configurations of the leg
    subset ``A`` (legs in increasing index order).  Entry ``(u, v)`` equals
    ``2^{N - r(A)}`` when ``u, v in proj_A(C_P)`` and ``u xor v in L_A``, and
    ``0`` otherwise (``N = dim C_P = m*n``).
    """
    N = m * n
    P_set, L_set, rA, dimL = cut_subspaces(a, m, n, legmask)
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

    Faddeev-LeVerrier over ``Z``; returns the coefficient list
    ``[c_0, c_1, ..., c_n]`` of ``det(x I - A) = sum c_k x^k``.
    """
    n = len(A)
    if n == 0:
        return [1]
    # M_0 = I, c_n = 1; standard Faddeev-LeVerrier recursion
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
        M = [[AM[i][j] + (c if i == j else 0) for j in range(n)] for i in range(n)]
    # verify with a direct trace identity check: sum of roots
    return coeffs


def rank_int(A):
    """Exact rank over ``Q`` of an integer matrix (fraction-free Gaussian)."""
    if not A:
        return 0
    M = [row[:] for row in A]
    rows = len(M)
    cols = len(M[0])
    r = 0
    for c in range(cols):
        if r >= rows:
            break
        piv = None
        for i in range(r, rows):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        for i in range(r + 1, rows):
            if M[i][c] != 0:
                f = M[i][c]
                for j in range(c, cols):
                    M[i][j] = M[i][j] * pv - M[r][j] * f
                g = 0
                for j in range(c, cols):
                    g = gcd(g, abs(M[i][j]))
                if g > 1:
                    for j in range(c, cols):
                        M[i][j] //= g
        r += 1
    return r


def flat_charpoly_ok(coeffs, size, lam, N):
    """Exact check of the predicted flat Gram characteristic polynomial.

    Predicts ``det(xI - G) = x^(size - 2^lam) * (x - 2^(N-lam))^(2^lam)``.
    ``coeffs`` is the ascending coefficient list of ``det(xI - G)``.
    """
    e = 1 << lam
    if size < e:
        return False
    r = 1 << (N - lam)
    poly = [0] * (size - e) + [1]          # x^(size-e)
    # multiply by (x - r)^e
    for _ in range(e):
        new = [0] * (len(poly) + 1)
        for k, c in enumerate(poly):
            new[k + 1] += c
            new[k] -= c * r
        poly = new
    return poly == coeffs
