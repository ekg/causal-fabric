"""Exact arithmetic core for the Round-20 CA repair lane ``round20_ca_repair``.

Every computation uses Python integers, GF(2) bit-mask polynomials in
``R_n = GF(2)[S]/(S^n + 1)`` and exact finite-group enumeration.  No floating
point, no randomness, no wall clock, no third-party package and no sibling-lane
import.
"""

from __future__ import annotations

from math import gcd


# ---------------------------------------------------------------------------
# GF(2) cyclic ring arithmetic (bit e = coefficient of S^e)
# ---------------------------------------------------------------------------


def mask(offsets, n):
    """Bit mask of ``offsets`` reduced modulo ``n``."""
    out = 0
    for e in offsets:
        out ^= 1 << (e % n)
    return out


def weight(p):
    return p.bit_count()


def support_list(p, n):
    return [e for e in range(n) if (p >> e) & 1]


def poly_mul_plain_gf2(a, b):
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
    return r


def poly_deg(a):
    return a.bit_length() - 1


def poly_divmod_gf2(a, b):
    if b == 0:
        raise ZeroDivisionError("polynomial division by zero")
    q = 0
    db = poly_deg(b)
    while a and poly_deg(a) >= db:
        sh = poly_deg(a) - db
        q ^= 1 << sh
        a ^= b << sh
    return q, a


def poly_gcd_gf2(a, b):
    while b:
        a, b = b, poly_divmod_gf2(a, b)[1]
    return a


def poly_mod_gf2(a, b):
    return poly_divmod_gf2(a, b)[1]


def poly_mul_gf2(a, b, n):
    """Cyclic convolution in ``GF(2)[S]/(S^n + 1)``."""
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
        if (a >> n) & 1:
            a ^= (1 << n) | 1
    return r & ((1 << n) - 1)


def poly_pow_gf2(a, k, n):
    r = 1
    while k:
        if k & 1:
            r = poly_mul_gf2(r, a, n)
        k >>= 1
        if k:
            a = poly_mul_gf2(a, a, n)
    return r


def poly_inv_gf2(p, n):
    """Inverse of ``p`` modulo ``S^n + 1`` by extended Euclid over GF(2)."""
    mod = (1 << n) | 1
    r0, r1 = mod, p
    t0, t1 = 0, 1
    while r1:
        q, r = poly_divmod_gf2(r0, r1)
        r0, r1 = r1, r
        t0, t1 = t1, t0 ^ poly_mul_plain_gf2(q, t1)
    if r0 != 1:
        raise ValueError("non-unit polynomial")
    return poly_mod_gf2(t0, mod)


def is_unit(p, n):
    return poly_gcd_gf2(p, (1 << n) | 1) == 1


def rev(p, n):
    """Ring involution ``S -> S^{-1}``."""
    return mask([-e for e in support_list(p, n)], n)


def tau(p, n):
    """Duality involution ``tau(p) = rev(p^{-1})`` (unit ``p``)."""
    return rev(poly_inv_gf2(p, n), n)


# ---------------------------------------------------------------------------
# Rule 150, orders, supports and layout coordinates
# ---------------------------------------------------------------------------


def rule150(n):
    """``P_n = 1 + S + S^{-1}`` in ``R_n`` (``n >= 4``)."""
    return mask([0, 1, n - 1], n)


def rule150_inverse(n):
    """Closed-form inverse ``Q_n`` for ``3`` not dividing ``n``, else ``None``."""
    if n < 4 or n % 3 == 0:
        return None
    r = n % 3
    return mask([e for e in range(n) if e % 3 in (0, r)], n)


def signed_radius(p, n):
    supp = support_list(p, n)
    if not supp:
        return 0
    return max(min(e, n - e) for e in supp)


def cyclic_span(p, n):
    """Number of cells in the shortest cyclic interval containing ``supp(p)``."""
    supp = support_list(p, n)
    k = len(supp)
    if k == 0:
        return 0
    if k == 1:
        return 1
    gaps = [supp[i + 1] - supp[i] for i in range(k - 1)]
    gaps.append(supp[0] + n - supp[-1])
    return n - max(gaps) + 1


def units_mod(n):
    return [m for m in range(1, n) if gcd(m, n) == 1]


def decimation(p, m, n):
    out = 0
    for e in support_list(p, n):
        out ^= 1 << ((m * e) % n)
    return out


def R_circ(p, n):
    return min(signed_radius(decimation(p, m, n), n) for m in units_mod(n))


def R_tw(p, n):
    return min(cyclic_span(decimation(p, m, n), n) // 2
               for m in units_mod(n))


# ---------------------------------------------------------------------------
# Group G_n = <S, P_n>, canonical forms and word metric D1
# ---------------------------------------------------------------------------


def order_of_poly(p, n, cap=100000):
    if p == 1:
        return 1
    x = 1
    for k in range(1, cap + 1):
        x = poly_mul_gf2(x, p, n)
        if x == 1:
            return k
    return None


def order_rule150(n, cap=100000):
    return order_of_poly(rule150(n), n, cap=cap)


def radius_one_nonzero_masks(n):
    """The seven nonzero masks supported in ``{0, 1, n-1}`` (three for n=2)."""
    offs = sorted({0, 1 % n, (n - 1) % n})
    out = []
    for bits in range(1, 1 << len(offs)):
        p = 0
        for i, e in enumerate(offs):
            if (bits >> i) & 1:
                p ^= 1 << e
        out.append(p)
    return sorted(set(out))


def radius_one_unit_library(n):
    """Radius-one GF(2)-linear unit masks."""
    p = rule150(n)
    gens = [1 << (1 % n), 1 << ((n - 1) % n)]
    if n % 3 != 0:
        gens.append(p)
    return sorted(set(gens))


def d1_bfs(n):
    """Exact BFS word length in the radius-one unit generator library."""
    gens = radius_one_unit_library(n)
    dist = {1: 0}
    frontier = [1]
    depth = 0
    while frontier:
        nxt = []
        depth += 1
        for x in frontier:
            for g in gens:
                y = poly_mul_gf2(x, g, n)
                if y not in dist:
                    dist[y] = depth
                    nxt.append(y)
        frontier = nxt
    return dist


def canonical_group(n, d=None):
    """Dictionary ``mask -> (s, j)`` for canonical forms ``S^s P_n^j``.

    For ``3|n`` the group is the shift group ``<S>`` (``j=0`` only, with
    ``d_n=1`` by convention).
    """
    if n % 3 == 0:
        return {1 << s: (s, 0) for s in range(n)}, 1
    if d is None:
        d = order_rule150(n)
    p = rule150(n)
    powers = [1]
    for _ in range(d - 1):
        powers.append(poly_mul_gf2(powers[-1], p, n))
    table = {}
    for j, pj in enumerate(powers):
        for s in range(n):
            elem = poly_mul_gf2(1 << s, pj, n)
            if elem in table:
                raise ValueError("non-unique canonical form")
            table[elem] = (s, j)
    return table, d


def d1_formula_from_canonical(s, j, n):
    return j + min(s, n - s)


# ---------------------------------------------------------------------------
# Theorem 6.2 support family helpers
# ---------------------------------------------------------------------------


def linear_defect_product_support(k):
    """Expected support of ``P_n * phi_{2k-1}(P_n)`` for ``n = 4k``."""
    n = 4 * k
    return sorted({0, 1, n - 1, (2 * k - 1) % n, (2 * k + 1) % n,
                   (2 * k - 2) % n, (2 * k + 2) % n})


def normalized_decimation(k, u):
    """Normalized representative ``x in [1, k]`` of a unit ``u mod 4k``.

    ``E_u = E_x`` under the symmetries ``u -> -u`` and ``u -> 2k - u``.
    """
    n = 4 * k
    v = u % (2 * k)
    if v == 0:
        return None
    x = min(v, 2 * k - v)
    return x


def E_x_support(k, x):
    """Support of ``phi_x(supp(product))`` for ``n = 4k``."""
    n = 4 * k
    return sorted({0, x, (-x) % n, (2 * k + x) % n, (2 * k - x) % n,
                   (2 * k + 2 * x) % n, (2 * k - 2 * x) % n})


def sorted_gaps(points, n):
    pts = sorted(points)
    gaps = [pts[i + 1] - pts[i] for i in range(len(pts) - 1)]
    gaps.append(pts[0] + n - pts[-1])
    return gaps


def largest_gap(points, n):
    return max(sorted_gaps(points, n))


def gap_formula_for_x(k, x):
    """Piecewise largest-gap formula for ``E_x`` with respect to ``2k/3``."""
    if 3 * x < 2 * k:
        return max(2 * x, 2 * k - 3 * x), "A"
    if 3 * x > 2 * k:
        return max(2 * x, 2 * k - 2 * x), "B"
    # 3x = 2k cannot occur for integer x when 3 does not divide k.
    return max(2 * x, 2 * k - 3 * x), "boundary"


def predicted_R_circ_product(k):
    return k + 1 if k % 2 == 0 else k + 2


def predicted_R_tw_product(k):
    return k + 1 if k % 2 == 0 else k + 2


def predicted_ell_star_product(k):
    R = predicted_R_tw_product(k)
    return 2 * R + 1 if k % 2 == 0 else 2 * R


# ---------------------------------------------------------------------------
# Radius-one deterministic ECA helpers (affine/nonlinear scope)
# ---------------------------------------------------------------------------


def apply_eca_rule(rule, x, n):
    """Apply one radius-one ECA rule to bit-vector ``x`` on ``Z_n``."""
    y = 0
    for i in range(n):
        l = (x >> ((i - 1) % n)) & 1
        c = (x >> i) & 1
        h = (x >> ((i + 1) % n)) & 1
        bit = (rule >> (4 * l + 2 * c + h)) & 1
        y |= bit << i
    return y


def apply_mask_map(p, x, n):
    """Apply the GF(2)-linear transfer with mask ``p`` to bit-vector ``x``."""
    y = 0
    for i in range(n):
        val = 0
        for e in support_list(p, n):
            val ^= (x >> ((i + e) % n)) & 1
        y |= val << i
    return y


def compose_eca(rules, x, n):
    for r in rules:
        x = apply_eca_rule(r, x, n)
    return x


def eca_is_linear(rule):
    """True iff the local truth table is GF(2)-linear (f(0)=0 and additive)."""
    vals = []
    for idx in range(8):
        l, c, h = (idx >> 2) & 1, (idx >> 1) & 1, idx & 1
        vals.append((rule >> (4 * l + 2 * c + h)) & 1)
    if vals[0] != 0:
        return False
    for a in range(8):
        for b in range(8):
            if vals[a ^ b] != (vals[a] ^ vals[b]):
                return False
    return True
