"""Round-18 Wave-8 lane `round18_ca_intrinsic2` (claim prefix ``R18CI2-``).

Exact GF(2) cyclic-polynomial machinery for the intrinsic (layout-invariant)
cellular-spacetime cost calculus: two range coordinates ``R_circ`` (untwisted
tensor-orbit minimum) and ``R_tw`` (boundary-shift twisted minimum, equal to
the committed ``R18CAA`` ``R^*``), the relabeling-robust bound ``Lambda``,
the dilation functor ``phi_M``, exact interval lengths, streaming span and
exact GF(2) cut ranks for sampled spectrum certificates.

Discipline (AST-checked by the lane runner):

* central arithmetic is Python ``int`` bit masks, ``math.gcd`` and exact
  integer arithmetic only -- **no** floating point, **no** random/RNG module,
  **no** wall clock, **no** third-party import, **no** sibling-lane import;
* bounded scans certify only their declared caps; every all-``n`` statement is
  proved analytically in ``notes.md``;
* all conventions are declared in ``data/results.json["conventions"]``.

Ring conventions (identical to the committed Round-18 CA texts, cited only as
prose): ``R_n = GF(2)[S]/(S^n - 1) = GF(2)[S]/(S^n + 1)``; mask bit ``e`` is
the coefficient of ``S^e``; the circulant matrix ``P`` of mask ``p`` has
``P[i][j] = p[(j - i) mod n]``, i.e. ``(P x)_i = sum_e p_e x_{i+e}``.
"""

from math import gcd

# ---------------------------------------------------------------------------
# GF(2) cyclic polynomials  (bit masks mod S^n + 1)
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
    """k-th power in R_n (k >= 0)."""
    r = 1
    for _ in range(k):
        r = pmul(r, a, n)
    return r


def support(a, n):
    return [e for e in range(n) if (a >> e) & 1]


def weight(a):
    return bin(a).count("1")


def shift(a, t, n):
    return rotl(a, t % n, n)


def shift_poly(a, sup, t, n):
    r = 0
    for e in sup:
        r ^= 1 << ((e + t) % n)
    return r


def decimate(a, m, n):
    """Ring endomorphism phi_m(S^e) = S^(m e) for any integer m (mod n)."""
    r = 0
    for e in support(a, n):
        r ^= 1 << ((m * e) % n)
    return r


def units(n):
    return [m for m in range(1, n) if gcd(m, n) == 1]


def reverse(a, n):
    return decimate(a, n - 1, n)


def is_symmetric(a, n):
    return reverse(a, n) == a


def full_mask(n):
    return pmask(n)


# ---------------------------------------------------------------------------
# Polynomial arithmetic in GF(2)[S] (integer masks), units of R_n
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
    """Inverse of a mask in R_n, or None when a is not a unit.

    a is a unit in R_n iff gcd(a, S^n + 1) = 1 in GF(2)[S].
    """
    g, s, _t = _pxgcd(a, (1 << n) | 1)
    if g != 1:
        return None
    return _pdivmod(s, (1 << n) | 1)[1]


def is_unit(a, n):
    return inverse(a, n) is not None


# ---------------------------------------------------------------------------
# Layout (relabeling) coordinates
# ---------------------------------------------------------------------------


def rho(a, n):
    """Layout-fixed signed support radius: max_{e in supp} min(e, n - e).

    Equals the causal dependency radius of the graph tensor T_a in the
    standard layout (mask 1 -> 0).
    """
    if a == 0:
        return 0
    return max(min(e, n - e) for e in support(a, n))


def ell(supp, n):
    """Length (number of cells) of the shortest cyclic interval containing S."""
    S = sorted(set(supp))
    if not S:
        return 0
    if len(S) == 1:
        return 1
    gaps = [(S[(i + 1) % len(S)] - S[i]) % n for i in range(len(S))]
    return n - max(gaps) + 1


def Lambda(a, n):
    """Relabeling-robust lower bound Lambda(p) = ceil((|supp p| - 1)/2)."""
    if a == 0:
        return 0
    return weight(a) // 2


def R_circ(a, n):
    """Untwisted intrinsic range: min_{m in U_n} rho(phi_m(p)).

    This is the exact minimum causal dependency radius over the cell-relabeling
    orbit of the graph tensor T_p (no output shift).
    """
    if a == 0:
        return 0
    return min(rho(decimate(a, m, n), n) for m in units(n))


def R_tw(a, n):
    """Twisted intrinsic range: min_{m in U_n, t in Z_n} rho(S^t phi_m(p)).

    Equals min_{m in U_n} ell(m*supp(p))//2 and equals the committed
    ``R18CAA`` ``R^*``.  Allowance of the boundary shift S^t is an extra
    twist (not a tensor relabeling); see notes.md section 1.
    """
    if a == 0:
        return 0
    return min(ell(support(decimate(a, m, n), n), n) // 2 for m in units(n))


def R_star_tw(a, n):
    return R_tw(a, n)


def ell_star(a, n):
    """min_{m in U_n} ell(m*supp a)."""
    if a == 0:
        return 0
    return min(ell(support(decimate(a, m, n), n), n) for m in units(n))


def signed_support(a, n):
    """Signed support with representatives in (-n/2, n/2] (antipode -> +n/2)."""
    out = []
    for e in support(a, n):
        out.append(e if e <= n // 2 else e - n)
    return out


def span_causal(a, n):
    """Model-T causal span max(0, max signed) - min signed of a fixed layout."""
    s = signed_support(a, n)
    if not s:
        return 0
    return max(0, max(s)) - min(s)


def sigma_star(a, n):
    """Intrinsic causal span sigma^*(p) = min over Aff(Z_n) (m, t) relabelings.

    Layout-invariant minimal streaming-transducer span of the committed
    ``R18CAA`` calculus; certified equal to ell^*(p) - 1 for units n <= 10.
    """
    if a == 0:
        return 0
    best = None
    for m in units(n):
        d = decimate(a, m, n)
        sup = support(d, n)
        for t in range(n):
            v = span_causal(shift_poly(d, sup, t, n), n)
            if best is None or v < best:
                best = v
    return best


def states_intrinsic(a, n):
    """Intrinsic minimal streaming state count 2^{sigma^*(p)}."""
    return 1 << sigma_star(a, n)


# ---------------------------------------------------------------------------
# Dilation / divisor helpers
# ---------------------------------------------------------------------------


def divisors(n):
    out = []
    for d in range(1, n + 1):
        if n % d == 0:
            out.append(d)
    return out


def valuation(n, p):
    """p-adic valuation of n (n >= 1, p prime)."""
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v


def three_coprime_part(n):
    """d_max = n / 3^{v_3(n)}: largest divisor of n not divisible by 3."""
    return n // (3 ** valuation(n, 3))


def dilate(a, M, n):
    """Dilation phi_M acting on a mask already read in R_n (M | n allowed)."""
    return decimate(a, M, n)


def dilate_from(a_d, d, n):
    """Lift mask a_d in R_d to R_n (d | n, M = n/d)."""
    M = n // d
    r = 0
    for e in support(a_d, d):
        r ^= 1 << ((M * e) % n)
    return r


# ---------------------------------------------------------------------------
# Exact GF(2) cut ranks (sampled spectrum certificates)
# ---------------------------------------------------------------------------


def graph_columns(p, n):
    """Columns of the graph-code generator [I | P] on 2n labeled legs."""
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


def lam_at(p, n, A):
    cols = graph_columns(p, n)
    b1 = ()
    for i in range(2 * n):
        if (A >> i) & 1:
            b1 = _insert(b1, cols[i])
    b2 = ()
    for i in range(2 * n):
        if not ((A >> i) & 1):
            b2 = _insert(b2, cols[i])
    return len(b1) + len(b2) - n


def lam_small_cuts(p, n, sides=(1, 2)):
    """lambda_p on all cuts A with |A| <= max(sides), lexicographic."""
    cols = graph_columns(p, n)
    N = 2 * n
    cuts = []
    for k in sides:
        stack = [(0, 0, 0)]
        while stack:
            start, chosen, mask = stack.pop()
            if chosen == k:
                cuts.append(mask)
                continue
            for i in range(N - (k - chosen), start - 1, -1):
                stack.append((i + 1, chosen + 1, mask | (1 << i)))
        cuts.sort()
    out = {}
    for A in cuts:
        b1 = ()
        for i in range(N):
            if (A >> i) & 1:
                b1 = _insert(b1, cols[i])
        b2 = ()
        for i in range(N):
            if not ((A >> i) & 1):
                b2 = _insert(b2, cols[i])
        out[A] = len(b1) + len(b2) - n
    return out


# ---------------------------------------------------------------------------
# Exact enumeration helpers (deterministic, cap-bounded)
# ---------------------------------------------------------------------------


def masks_exact_rho(n, R):
    """All masks of exact signed radius rho = R (support inside [-R, R]).

    Enumerates subsets of the signed ball [-R, R] containing at least one of
    the two extreme cells +R or -R (mod n), so every returned mask has rho
    exactly R.  Deterministic integer enumeration.
    """
    exps = sorted({e % n for e in range(-R, R + 1)})
    m = len(exps)
    ext = {R % n, (n - R) % n}
    out = []
    for s in range(1, 1 << m):
        a = 0
        for i in range(m):
            if (s >> i) & 1:
                a |= 1 << exps[i]
        if (a & sum(1 << e for e in ext)) == 0:
            continue
        if rho(a, n) != R:
            continue
        out.append(a)
    return out


def intrinsic_min_pair_sum(n, R_cap, coord="circ"):
    """Exact min over non-monomial inverse pairs of coord(p) + coord(q).

    ``coord`` is ``"circ"`` (R_circ), ``"tw"`` (R_tw) or ``"rho"`` (layout
    fixed rho; its global pair minimum equals min Sigma^* over all inverse
    pairs).  The search processes masks by exact increasing rho level and
    stops once the best sum S satisfies S <= 2*R: any pair with smaller sum
    has smaller factor cost <= S/2 <= R, and every mask of factor cost <= R is
    represented (up to decimation, and translation for ``tw``) among the
    enumerated masks of rho <= R.  Deterministic; bounded by R_cap.
    """
    if coord == "circ":
        fn = R_circ
    elif coord == "tw":
        fn = R_tw
    elif coord == "rho":
        fn = rho
    else:
        raise ValueError(coord)
    best = None
    witness = None
    for R in range(1, R_cap + 1):
        for a in masks_exact_rho(n, R):
            if weight(a) < 3:
                continue
            q = inverse(a, n)
            if q is None:
                continue
            fa = fn(a, n)
            fq = fn(q, n)
            s = fa + fq
            if best is None or s < best:
                best = s
                witness = {"p": a, "q": q, "cost_p": fa, "cost_q": fq}
        if best is not None and best <= 2 * R:
            break
    return best, witness


def common_uncertainty_min(n, R_cap):
    """Exact min over non-monomial inverse pairs of rho(p) + rho(q).

    This equals min over pairs of Sigma^*(p, q) = min_m (rho_m(p)+rho_m(q))
    because (phi_m(p), phi_m(q)) ranges over all inverse pairs as (p, q) does.
    """
    return intrinsic_min_pair_sum(n, R_cap, coord="rho")
