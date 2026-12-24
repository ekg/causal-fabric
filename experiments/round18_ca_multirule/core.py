"""Exact GF(2) cyclic-polynomial and finite-group machinery for lane
``round18_ca_multirule`` (prefix ``R18CMR-``).

Ring conventions (identical to the committed Round-18 CA texts, cited only as
prose): ``R_n = GF(2)[S]/(S^n - 1) = GF(2)[S]/(S^n + 1)``; mask bit ``e`` is
the coefficient of ``S^e``; composition of local rules is polynomial
multiplication; ``P_n = 1 + S + S^{-1}`` is Rule 150; a mask is a unit iff
``gcd(p, S^n + 1) = 1`` and the inverse is given by extended Euclid.

Discipline: only Python ``int`` bit masks, ``math.gcd`` and exact GF(2) linear
algebra.  **No** floats, **no** RNG, **no** wall clock, **no** third-party
import, **no** sibling-lane import (the lane runner performs an AST scan).
"""

from math import gcd

# ---------------------------------------------------------------------------
# GF(2) cyclic polynomials (bit masks modulo S^n + 1)
# ---------------------------------------------------------------------------


def pmask(n):
    return (1 << n) - 1


def rotl(a, s, n):
    """Cyclic left shift of an n-bit mask by s positions."""
    s %= n
    if s == 0:
        return a & pmask(n)
    return ((a << s) | (a >> (n - s))) & pmask(n)


def pmul(a, b, n):
    """Product in R_n = GF(2)[S]/(S^n + 1)."""
    r = 0
    while b:
        lb = b & -b
        r ^= rotl(a, lb.bit_length() - 1, n)
        b ^= lb
    return r


def ppow(a, k, n):
    """k-th power in R_n (binary exponentiation, k >= 0)."""
    r = 1
    base = a & pmask(n)
    while k:
        if k & 1:
            r = pmul(r, base, n)
        base = pmul(base, base, n)
        k >>= 1
    return r


def support(a, n):
    return [e for e in range(n) if (a >> e) & 1]


def weight(a):
    return bin(a).count("1")


def decimate(a, m, n):
    """Ring automorphism phi_m(S^e) = S^(m e) for a unit m mod n."""
    r = 0
    for e in support(a, n):
        r ^= 1 << ((m * e) % n)
    return r


def reverse(a, n):
    """Coefficient reversal rev(S^e) = S^(-e) (an involution/automorphism)."""
    r = 0
    for e in support(a, n):
        r ^= 1 << ((-e) % n)
    return r


def is_symmetric(a, n):
    return reverse(a, n) == a


def units(n):
    return [m for m in range(1, n) if gcd(m, n) == 1]


def Phi(n):
    """Euler phi of n (exact integer)."""
    r = n
    d = 2
    x = n
    while d * d <= x:
        if x % d == 0:
            while x % d == 0:
                x //= d
            r = r // d * (d - 1)
        d += 1
    if x > 1:
        r = r // x * (x - 1)
    return r


def rule150(n):
    """P_n = 1 + S + S^{-1} as an n-bit mask (XOR for duplicate terms)."""
    m = 1
    m ^= 1 << (1 % n)
    m ^= 1 << ((n - 1) % n)
    return m & pmask(n)


# ---------------------------------------------------------------------------
# Polynomial arithmetic in GF(2)[S] (integer masks): units and inverses
# ---------------------------------------------------------------------------


def _pdivmod(a, b):
    q = 0
    db = b.bit_length() - 1
    while a and a.bit_length() - 1 >= db:
        s = a.bit_length() - 1 - db
        q ^= 1 << s
        a ^= b << s
    return q, a


def _pmul_int(a, b):
    r = 0
    while b:
        if b & 1:
            r ^= a
        a <<= 1
        b >>= 1
    return r


def _pxgcd(a, b):
    """Extended Euclid in GF(2)[S]: returns (g, s, t) with s*a + t*b = g."""
    old_r, r = a, b
    old_s, s = 1, 0
    old_t, t = 0, 1
    while r:
        q, rem = _pdivmod(old_r, r)
        old_r, r = r, rem
        old_s, s = s, old_s ^ _pmul_int(q, s)
        old_t, t = t, old_t ^ _pmul_int(q, t)
    return old_r, old_s, old_t


def inverse(a, n):
    """Inverse of a mask in R_n, or None when a is not a unit."""
    g, s, _t = _pxgcd(a, (1 << n) | 1)
    if g != 1:
        return None
    return _pdivmod(s, (1 << n) | 1)[1]


def is_unit(a, n):
    return inverse(a, n) is not None


def tau(a, n):
    """Duality involution tau(p) = rev(p^{-1}) on units; None for non-units."""
    inv = inverse(a, n)
    if inv is None:
        return None
    return reverse(inv, n)


# ---------------------------------------------------------------------------
# Layout coordinates
# ---------------------------------------------------------------------------


def rho(a, n):
    """Signed support radius max_{e in supp} min(e, n-e) (layout-fixed)."""
    if a == 0:
        return 0
    return max(min(e, n - e) for e in support(a, n))


def ell_cyclic(S, n):
    """Number of cells of the shortest cyclic interval containing S."""
    S = sorted(set(S))
    if not S:
        return 0
    if len(S) == 1:
        return 1
    gaps = [(S[(i + 1) % len(S)] - S[i]) % n for i in range(len(S))]
    return n - max(gaps) + 1


def Lambda(a, n):
    """Relabeling-robust lower bound ceil((|supp a| - 1)/2) = weight//2."""
    if a == 0:
        return 0
    return weight(a) // 2


def R_circ(a, n):
    """Untwisted tensor-orbit intrinsic range min_m rho(phi_m(a))."""
    if a == 0:
        return 0
    return min(rho(decimate(a, m, n), n) for m in units(n))


def R_tw(a, n):
    """Boundary-shift twisted intrinsic range min_m ell(m supp a)//2."""
    if a == 0:
        return 0
    return min(ell_cyclic(support(decimate(a, m, n), n), n) // 2
               for m in units(n))


# ---------------------------------------------------------------------------
# Unit order, reachable group G_n, exact word metric
# ---------------------------------------------------------------------------


def order_p(n):
    """Multiplicative order of Rule 150 in R_n, or None if P_n is not a unit."""
    p = rule150(n)
    if inverse(p, n) is None:
        return None
    d = 1
    x = p
    while x != 1:
        x = pmul(x, p, n)
        d += 1
    return d


def unit_radius_library(n):
    """All nonzero masks supported in {0, 1, n-1} (radius-one rules).

    For n >= 3 this is the 7 nonzero masks; for n = 2 only 3 distinct masks.
    """
    offs = sorted(set([0, 1 % n, (n - 1) % n]))
    lib = []
    k = len(offs)
    for mask in range(1 << k):
        v = 0
        for i in range(k):
            if (mask >> i) & 1:
                v |= 1 << offs[i]
        if v != 0:
            lib.append(v)
    return sorted(set(lib))


def radius_one_unit_library(n):
    """Radius-one masks that are units of R_n."""
    return [g for g in unit_radius_library(n) if is_unit(g, n)]


def build_G(n):
    """Exact reachable group G_n of units generated by radius-one unit masks.

    Returns a dict with:
      ``d``          order of P_n (None when 3 | n),
      ``G``          mask -> exact minimal word length D1,
      ``canonical``  mask -> (s, j) with mask = S^s P_n^j (unique),
      ``all_ok``     canonical form covers G without collisions.
    """
    p = rule150(n)
    if n % 3 == 0:
        G = {}
        canonical = {}
        for s in range(n):
            m = 1 << s
            G[m] = min(s, n - s)
            canonical[m] = (s, 0)
        return {"d": None, "G": G, "canonical": canonical,
                "all_ok": len(G) == n}
    d = order_p(n)
    Pp = [1]
    for _ in range(1, d):
        Pp.append(pmul(Pp[-1], p, n))
    G = {}
    canonical = {}
    all_ok = True
    for s in range(n):
        Ss = 1 << s
        for j in range(d):
            m = pmul(Ss, Pp[j], n)
            if m in canonical:
                all_ok = False
                break
            canonical[m] = (s, j)
            G[m] = j + min(s, n - s)
        if not all_ok:
            break
    if all_ok and len(G) != n * d:
        all_ok = False
    return {"d": d, "G": G, "canonical": canonical, "all_ok": all_ok}


def bfs_word_metric(n):
    """Exact BFS word metric in G_n using the unit radius-one masks."""
    gens = radius_one_unit_library(n)
    dist = {1: 0}
    queue = [1]
    head = 0
    while head < len(queue):
        a = queue[head]
        head += 1
        da = dist[a] + 1
        for g in gens:
            b = pmul(a, g, n)
            if b not in dist:
                dist[b] = da
                queue.append(b)
    return dist


def D1_of(mask, G):
    """Radius-one word length from a precomputed ``build_G`` dict, or None."""
    return G["G"].get(mask)


def d1_formula(s, j, n):
    """Closed-form D1(S^s P_n^j) = j + min(s, n-s)."""
    return j + min(s, n - s)


def canonical_coords(mask, G):
    return G["canonical"].get(mask)


# ---------------------------------------------------------------------------
# Exact GF(2) cut ranks (exhaustive lambda-profile certificates)
# ---------------------------------------------------------------------------


def graph_columns(p, n):
    """Columns of the graph-code generator [I | P] (2n columns in F_2^n).

    Leg order (x_0..x_{n-1}, y_0..y_{n-1}); x_j = e_j; y_j is column j of the
    circulant matrix P, i.e. (y_j)_i = p[(j - i) mod n].
    """
    cols = [1 << j for j in range(n)]
    for j in range(n):
        col = 0
        for i in range(n):
            if (p >> ((j - i) % n)) & 1:
                col |= 1 << i
        cols.append(col)
    return cols


def _insert(basis, v):
    """Insert v into a canonical reduced GF(2) basis (tuple, descending)."""
    x = v
    for b in basis:
        if x ^ b < x:
            x ^= b
    if x == 0:
        return basis
    out = []
    for b in basis:
        if b ^ x < b:
            b = b ^ x
        out.append(b)
    out.append(x)
    out.sort(reverse=True)
    return tuple(out)


def lam_profile(p, n):
    """lambda_p(A) = r(A) + r(A^c) - n for every A subset of the 2n legs."""
    cols = graph_columns(p, n)
    N = 2 * n
    size = 1 << N
    basis = [()] * size
    for A in range(1, size):
        lb = A & -A
        i = lb.bit_length() - 1
        basis[A] = _insert(basis[A ^ lb], cols[i])
    out = [0] * size
    full = size - 1
    for A in range(1, full):
        out[A] = len(basis[A]) + len(basis[full ^ A]) - n
    return out


def lam_equality_certificate(p, q, n):
    """Compare lambda_p(A) and lambda_q(A) on all nonempty proper labeled cuts."""
    lp = lam_profile(p, n)
    lq = lam_profile(q, n)
    mism = 0
    cuts = 0
    full = (1 << (2 * n)) - 1
    for A in range(1, full):
        cuts += 1
        if lp[A] != lq[A]:
            mism += 1
    return {"n": n, "mask_p": p, "mask_q": q, "cuts": cuts,
            "mismatches": mism, "all_ok": mism == 0,
            "distinct_tensors": p != q}


# ---------------------------------------------------------------------------
# Full radius-one multiplicative semigroup BFS (all masks, small caps)
# ---------------------------------------------------------------------------


def semigroup_bfs(n):
    """Exact BFS in the multiplicative semigroup generated by the nonzero
    radius-one masks supported in {0, 1, n-1}.

    Returns size, max word length, whether 0 is reachable, and the full
    distance dictionary (mask -> shortest word length).
    """
    lib = unit_radius_library(n)
    dist = {1: 0}
    queue = [1]
    head = 0
    while head < len(queue):
        a = queue[head]
        head += 1
        da = dist[a] + 1
        for g in lib:
            b = pmul(a, g, n)
            if b not in dist:
                dist[b] = da
                queue.append(b)
    return {"dist": dist, "size": len(dist),
            "max_word": max(dist.values()) if dist else 0,
            "zero_reachable": 0 in dist, "library_size": len(lib)}


# ---------------------------------------------------------------------------
# Good decimation set D_n and decimation-reachability helpers
# ---------------------------------------------------------------------------


def good_decimations(n, d=None):
    """D_n = {m in U_n : phi_m(P_n) is in G_n} for 3 not dividing n.

    For odd n every symmetric element of G_n has shift coordinate s = 0, so
    membership is tested in the power table of P_n.  For even n symmetric
    elements of G_n have s in {0, n/2}; both possibilities are tested.
    """
    p = rule150(n)
    if d is None:
        d = order_p(n)
    powers = {1: 0}
    x = 1
    for j in range(1, d):
        x = pmul(x, p, n)
        powers[x] = j
    half = (1 << (n // 2)) if n % 2 == 0 else None
    D = []
    for m in units(n):
        y = decimate(p, m, n)
        ok = y in powers
        if not ok and half is not None:
            ok = pmul(y, half, n) in powers
        if ok:
            D.append(m)
    return D


def two_orbit_mod(n):
    """The set of +-2^a in Z_n (a >= 0), as sorted integers in 1..n-1."""
    out = set()
    x = 1 % n
    for _ in range(2 * n + 2):
        out.add(x)
        out.add((-x) % n)
        x = (2 * x) % n
        if x == 1 % n:
            break
    out.discard(0)
    return sorted(out)


# ---------------------------------------------------------------------------
# Intrinsic layout coordinates for a unit p (needs precomputed G_n)
# ---------------------------------------------------------------------------


def orbit_profile(a, n, G):
    """Exact profile over all decimations m in U_n for one unit mask a.

    Each row: m, mask, rho, ell, reachable (in G_n), D1, shift s, P-exponent j.
    """
    rows = []
    for m in units(n):
        x = decimate(a, m, n)
        r = rho(x, n)
        el = ell_cyclic(support(x, n), n)
        reach = x in G["G"]
        if reach:
            D1v = G["G"][x]
            s, j = G["canonical"][x]
        else:
            D1v = None
            s = None
            j = None
        rows.append({"m": m, "mask": x, "rho": r, "ell": el,
                     "reachable": reach, "D1": D1v, "s": s, "j": j})
    return rows


def intrinsic_coordinates(rows):
    """Aggregate intrinsic coordinates from an ``orbit_profile``."""
    reach = [r for r in rows if r["reachable"]]
    if not reach:
        return None
    R_circ = min(r["rho"] for r in rows)
    R_tw = min(r["ell"] // 2 for r in rows)
    R_circ_G = min(r["rho"] for r in reach)
    D_circ = min(r["D1"] for r in reach)
    D_tw = min(r["j"] for r in reach)
    return {"R_circ": R_circ, "R_tw": R_tw, "R_circ_G": R_circ_G,
            "D_circ": D_circ, "D_tw": D_tw,
            "orbit_reachable": True}
