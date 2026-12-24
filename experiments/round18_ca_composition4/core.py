"""Exact GF(2) algebra for the Round-18 Wave-15 lane
``round18_ca_composition4``.

Everything here is exact integer / GF(2) bit-mask arithmetic.  No floats, no
randomness, no clock, no third-party import, no sibling-lane import.

Declared conventions (mirrored in ``sections.section_conventions`` and
``notes.md``):

* periodic ring ``R_n = GF(2)[S]/(S^n + 1)``; bit ``e`` of a mask is the
  coefficient of ``S^e``;
* transfer polynomial / circulant ``P_p`` with
  ``(P_p x)_i = sum_{e in supp p} x_{i+e}``; rule composition is ring
  multiplication ``p * q`` in ``R_n``;
* Rule 150 ``P_n = 1 + S + S^{-1}`` and its inverse ``Q_n = P_n^{-1}`` when
  ``3`` does not divide ``n``;
* two-dimensional torus ring ``R_{m,n} = GF(2)[S,T]/(S^m+1, T^n+1)`` with bit
  ``i*n + j`` the coefficient of ``S^i T^j``;
* layout decimation ``phi_m(S^e) = S^{m e mod n}`` for ``m`` a unit mod ``n``,
  translation ``S^t`` and the radius conventions declared in the lane notes.
"""

from collections import deque
from math import gcd


# ---------------------------------------------------------------------------
# generic mask helpers
# ---------------------------------------------------------------------------


def support(a):
    """Sorted list of set bit positions of ``a``."""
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
    """Hamming weight of the mask ``a``."""
    return a.bit_count()


# ---------------------------------------------------------------------------
# univariate GF(2)[S] arithmetic
# ---------------------------------------------------------------------------


def poly_mul_bits(a, b):
    """Product of two GF(2) polynomials represented as bit masks."""
    res = 0
    x = a
    y = b
    while y:
        if y & 1:
            res ^= x
        x <<= 1
        y >>= 1
    return res


def poly_mod_bits(a, n):
    """Remainder of ``a`` modulo ``S^n + 1`` (bit mask)."""
    mod = (1 << n) | 1
    while a.bit_length() - 1 >= n:
        a ^= mod << (a.bit_length() - 1 - n)
    return a


def poly_inv(a, n):
    """Inverse of ``a`` in ``R_n = GF(2)[S]/(S^n+1)`` or ``None``.

    Uses the extended Euclidean algorithm over GF(2)[S]; no search over
    candidate inverses.
    """
    mod = (1 << n) | 1
    r0, r1 = mod, a
    s0, s1 = 0, 1
    while r1:
        q = 0
        while r0 and r0.bit_length() >= r1.bit_length():
            sh = r0.bit_length() - r1.bit_length()
            q ^= 1 << sh
            r0 ^= r1 << sh
        r0, r1 = r1, r0
        s0, s1 = s1, s0 ^ poly_mul_bits(q, s1)
    if r0 != 1:
        return None
    return poly_mod_bits(s0, n)


def is_unit(a, n):
    """``True`` iff ``a`` is a unit of ``R_n``."""
    return poly_inv(a, n) is not None


def p_mul(a, b, n):
    """Product of two masks in ``R_n = GF(2)[S]/(S^n+1)``."""
    res = 0
    for i in support(a):
        for j in support(b):
            res ^= 1 << ((i + j) % n)
    return res


def p_shift(a, t, n):
    """Translate the support of ``a`` by ``t`` (multiply by ``S^t``)."""
    res = 0
    for e in support(a):
        res ^= 1 << ((e + t) % n)
    return res


def p_phi(a, m, n):
    """Decimation ``S^e -> S^{m e mod n}`` of the mask ``a``."""
    res = 0
    for e in support(a):
        res ^= 1 << ((m * e) % n)
    return res


def units_mod_n(n):
    """List of units in ``Z_n``."""
    return [m for m in range(1, n) if gcd(m, n) == 1]


def all_units_in_ring(n):
    """All unit masks of ``R_n`` (exact extended-Euclid test per mask)."""
    out = []
    for a in range(1, 1 << n):
        if poly_inv(a, n) is not None:
            out.append(a)
    return out


# ---------------------------------------------------------------------------
# radii, intervals and intrinsic coordinates
# ---------------------------------------------------------------------------


def rho(a, n):
    """Fixed-layout signed circular radius of a mask."""
    if a == 0:
        return None
    return max(min(e, n - e) for e in support(a))


def ell(a, n):
    """Length of the shortest cyclic interval containing ``supp(a)``."""
    s = sorted(support(a))
    if not s:
        return 0
    w = len(s)
    if w == 1:
        return 1
    gaps = [(s[(i + 1) % w] - s[i]) % n for i in range(w)]
    return n - max(gaps) + 1


def r_tw_detail(a, n):
    """``(R_tw(a), argmin decimations)``; ``R_tw = min_m ell(phi_m a)//2``."""
    best = None
    arg = []
    for m in units_mod_n(n):
        val = ell(p_phi(a, m, n), n) // 2
        if best is None or val < best:
            best = val
            arg = [m]
        elif val == best:
            arg.append(m)
    return best, arg


def r_circ_detail(a, n):
    """``(R_circ(a), argmin decimations)``; ``R_circ = min_m rho(phi_m a)``."""
    best = None
    arg = []
    for m in units_mod_n(n):
        val = rho(p_phi(a, m, n), n)
        if best is None or val < best:
            best = val
            arg = [m]
        elif val == best:
            arg.append(m)
    return best, arg


def r_tw(a, n):
    return r_tw_detail(a, n)[0]


def r_circ(a, n):
    return r_circ_detail(a, n)[0]


def lam(a):
    """Relabeling-robust support lower bound ``weight(a)//2``."""
    return weight(a) // 2


def abs_n(s, n):
    """Circular norm of an integer ``s`` modulo ``n``."""
    s %= n
    return min(s, n - s)


def span_signed(a, n):
    """Model-T causal span of the signed support in ``(-n/2, n/2]``."""
    vals = []
    for e in support(a):
        if 2 * e > n:
            e -= n
        vals.append(e)
    return max(0, max(vals)) - min(vals)


def sigma_star(a, n):
    """``min`` over decimations and translations of the signed span."""
    best = None
    arg = None
    for m in units_mod_n(n):
        b = p_phi(a, m, n)
        for t in range(n):
            val = span_signed(p_shift(b, t, n), n)
            if best is None or val < best:
                best = val
                arg = (m, t)
    return best, arg


# ---------------------------------------------------------------------------
# Rule 150 and the radius-one reachable subgroup G_n = <S, P_n>
# ---------------------------------------------------------------------------


def rule150(n):
    """Centred Rule-150 mask ``1 + S + S^{-1}`` in ``R_n``."""
    return (1 << 0) | (1 << 1) | (1 << (n - 1))


def rule150_inverse(n):
    """``P_n^{-1}`` or ``None`` (exact extended Euclid)."""
    return poly_inv(rule150(n), n)


def order_p(n, cap=None):
    """Multiplicative order of ``P_n`` in ``R_n`` (``None`` if above cap)."""
    p = rule150(n)
    cur = 1
    limit = cap if cap is not None else (1 << n)
    for k in range(1, limit + 1):
        cur = p_mul(cur, p, n)
        if cur == 1:
            return k
    return None


def p_pow(a, k, n):
    """Exact ``a^k`` in ``R_n`` by repeated multiplication."""
    res = 1
    base = a
    e = k
    while e:
        if e & 1:
            res = p_mul(res, base, n)
        base = p_mul(base, base, n)
        e >>= 1
    return res


def group_g(n, order=None):
    """Canonical-form table of ``G_n = <S, P_n>``.

    Returns ``(elems, d_n)`` where ``elems`` maps the mask ``S^s P_n^j``
    (``0 <= s < n``, ``0 <= j < d_n``) to ``(s, j)``.  For ``3 | n``,
    ``P_n`` is not a unit and ``G_n = <S>`` has ``d_n = 1``.
    """
    if n % 3 == 0:
        elems = {}
        for s in range(n):
            elems[1 << s] = (s, 0)
        return elems, 1
    d = order_p(n) if order is None else order
    if d is None:
        raise ValueError("order of P_n exceeds declared cap")
    pn = rule150(n)
    powers = [1]
    cur = 1
    for _ in range(1, d):
        cur = p_mul(cur, pn, n)
        powers.append(cur)
    elems = {}
    for s in range(n):
        sh = 1 << s
        for j in range(d):
            elems[p_mul(sh, powers[j], n)] = (s, j)
    return elems, d


def d1_word(p, elems, d, n):
    """Radius-one word-metric length of ``p in G_n`` via its canonical form.

    The formula ``D1(S^s P^j) = j + min(s, n-s)`` is proved analytically in
    the lane notes; this computes it from the exact canonical table.
    """
    if p not in elems:
        return None
    s, j = elems[p]
    return j + abs_n(s, n)


def bfs_radius_one(n, max_states=200000):
    """Exact BFS word metric in the radius-one unit library of ``R_n``.

    Generators are the unit masks supported in ``{0,1,n-1}``:
    ``{1, S, S^{-1}}`` plus ``P_n`` when ``3`` does not divide ``n``.
    Returns a dict ``mask -> distance`` for the reachable subgroup.
    """
    gens = [1, 1 << 1, 1 << (n - 1)]
    if n % 3 != 0:
        gens.append(rule150(n))
    dist = {1: 0}
    dq = deque([1])
    while dq:
        x = dq.popleft()
        for g in gens:
            y = p_mul(x, g, n)
            if y not in dist:
                dist[y] = dist[x] + 1
                if len(dist) > max_states:
                    raise ValueError("radius-one BFS exceeds declared cap")
                dq.append(y)
    return dist


def rev_mask(a, n):
    """Reflection ``S -> S^{-1}`` of a mask."""
    res = 0
    for e in support(a):
        res ^= 1 << ((-e) % n)
    return res


def tau_map(a, n):
    """Duality involution ``tau(a) = rev(a^{-1})`` on units."""
    q = poly_inv(a, n)
    if q is None:
        return None
    return rev_mask(q, n)


# ---------------------------------------------------------------------------
# two-dimensional torus helpers
# ---------------------------------------------------------------------------


def product_mask(q, r, m, n):
    """Product rule mask ``q(S) r(T)`` in ``R_{m,n}`` (bit ``i*n + j``)."""
    out = 0
    for i in support(q):
        for j in support(r):
            out ^= 1 << ((i % m) * n + (j % n))
    return out


def b_support(a, m, n):
    """Support of a 2D mask as ``(i, j)`` pairs."""
    return [(k // n, k % n) for k in support(a)]


def rho_rows(a, m, n):
    if a == 0:
        return None
    return max(min(i, m - i) for i, _ in b_support(a, m, n))


def rho_cols(a, m, n):
    if a == 0:
        return None
    return max(min(j, n - j) for _, j in b_support(a, m, n))


def b_mul(a, b, m, n):
    """Group-ring product on ``Z_m x Z_n`` (exact GF(2) convolution)."""
    out = 0
    for i, j in b_support(a, m, n):
        for k, l in b_support(b, m, n):
            out ^= 1 << (((i + k) % m) * n + ((j + l) % n))
    return out


def b_decimate_row(a, u, m, n):
    """Row-coordinate decimation ``i -> u i mod m`` (``u`` a unit mod ``m``)."""
    out = 0
    for i, j in b_support(a, m, n):
        out ^= 1 << (((u * i) % m) * n + j)
    return out


def b_decimate_col(a, v, m, n):
    """Column-coordinate decimation ``j -> v j mod n``."""
    out = 0
    for i, j in b_support(a, m, n):
        out ^= 1 << (i * n + ((v * j) % n))
    return out


def b_diagonal_decimate(a, u, v, m, n):
    """Torus automorphism ``(i, j) -> (u i mod m, v j mod n)``."""
    out = 0
    for i, j in b_support(a, m, n):
        out ^= 1 << (((u * i) % m) * n + ((v * j) % n))
    return out


def omega_product_min(a, m, n):
    """Exact ``Omega_min`` of a product rule with both radii >= 1.

    ``N * (2 rho_rows + 2 rho_cols + 2)`` (R18CA2D-02(iv), re-proved in the
    lane notes as the two-layer axis-split formula).
    """
    r = rho_rows(a, m, n)
    c = rho_cols(a, m, n)
    if r is None or c is None or r < 1 or c < 1:
        return None
    return m * n * (2 * r + 2 * c + 2)


def is_symmetric_2d(a, m, n):
    """Check ``(i, j) in supp a <=> (-i, -j) in supp a``."""
    sup = set(b_support(a, m, n))
    for i, j in b_support(a, m, n):
        if (((-i) % m), ((-j) % n)) not in sup:
            return False
    return True
