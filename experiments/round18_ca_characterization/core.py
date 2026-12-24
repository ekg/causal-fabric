"""Exact arithmetic core for lane ``round18_ca_characterization``.

All arithmetic is exact Python ``int`` / bit masks / ``fractions.Fraction``.
No floating point, no randomness, no clock, no third-party or sibling import.
"""

from fractions import Fraction
from math import gcd

# ---------------------------------------------------------------------------
# GF(2) cyclic polynomials: R_n = GF(2)[S]/(S^n + 1)
# ---------------------------------------------------------------------------


def pmask(n):
    return (1 << n) - 1


def rotl(a, s, n):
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


def decimate(a, m, n):
    """Ring endomorphism phi_m(S^e) = S^(m*e mod n)."""
    r = 0
    for e in support(a, n):
        r ^= 1 << ((m * e) % n)
    return r


def reverse(a, n):
    return decimate(a, n - 1, n)


def is_symmetric(a, n):
    return reverse(a, n) == a


def units(n):
    return [m for m in range(1, n) if gcd(m, n) == 1]


def full_mask(n):
    return pmask(n)


# ---------------------------------------------------------------------------
# GF(2)[S] univariate polynomial arithmetic and units of R_n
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
        lb = b & -b
        r ^= a << (lb.bit_length() - 1)
        b ^= lb
    return r


def _pegcd(a, b):
    """Extended Euclid in GF(2)[S]; returns (g, s, t) with s*a + t*b = g."""
    s0, s1 = 1, 0
    t0, t1 = 0, 1
    while b:
        q, r = _pdivmod(a, b)
        a, b = b, r
        s0, s1 = s1, s0 ^ _pmul_int(q, s1)
        t0, t1 = t1, t0 ^ _pmul_int(q, t1)
    return a, s0, t0


def reduce_mod(a, n):
    """Reduce a polynomial modulo S^n + 1 (S^n = 1 in GF(2))."""
    r = 0
    while a:
        lb = a & -a
        e = lb.bit_length() - 1
        r ^= 1 << (e % n)
        a ^= lb
    return r


def inverse(a, n):
    """Return the inverse of a in R_n, or None if a is not a unit."""
    mod = (1 << n) | 1  # S^n + 1
    g, s, _ = _pegcd(a, mod)
    if g != 1:
        return None
    return reduce_mod(s, n)


def gcd_poly(a, b):
    while b:
        _, r = _pdivmod(a, b)
        a, b = b, r
    return a


# ---------------------------------------------------------------------------
# Cyclic support geometry and intrinsic coordinates
# ---------------------------------------------------------------------------


def rho(a, n):
    s = support(a, n)
    if not s:
        return 0
    return max(min(e, n - e) for e in s)


def ell(a, n):
    """Length of the shortest cyclic interval containing supp(a)."""
    s = sorted(support(a, n))
    if not s:
        return 0
    if len(s) == n:
        return n
    gaps = []
    for i in range(len(s)):
        nxt = s[(i + 1) % len(s)]
        if i + 1 == len(s):
            nxt += n
        gaps.append(nxt - s[i])
    return n - max(gaps) + 1


def Lambda(a, n):
    return weight(a) // 2


def R_circ(a, n):
    return min(rho(decimate(a, m, n), n) for m in units(n))


def R_tw(a, n):
    return min(ell(decimate(a, m, n), n) // 2 for m in units(n))


def emin_R_circ(a, n):
    """Argmin decimations for R_circ."""
    vals = [(rho(decimate(a, m, n), n), m) for m in units(n)]
    best = min(v for v, _ in vals)
    return best, [m for v, m in vals if v == best]


def emin_R_tw(a, n):
    vals = [(ell(decimate(a, m, n), n) // 2, m) for m in units(n)]
    best = min(v for v, _ in vals)
    return best, [m for v, m in vals if v == best]


def signed_rep(e, n):
    """Representative in (-n/2, n/2] (e <= n/2 kept positive)."""
    if 2 * e <= n:
        return e
    return e - n


def signed_span(a, n):
    s = support(a, n)
    if not s:
        return 0
    r = [signed_rep(e, n) for e in s]
    return max(r) - min(r)


def q_min_linear(a, n):
    """Streaming state count 2^{signed span} for a GF(2)-linear rule mask."""
    return 1 << signed_span(a, n)


def q_circ_linear(a, n):
    """Decimation-minimised streaming state count 2^{min_m signed_span}."""
    sp = min(signed_span(decimate(a, m, n), n) for m in units(n))
    return 1 << sp


def sigma_star(a, n):
    """min over m in U_n and translations t of signed span."""
    best = None
    for m in units(n):
        b = decimate(a, m, n)
        for t in range(n):
            sp = signed_span(shift(b, t, n), n)
            if best is None or sp < best:
                best = sp
    return best


def tau(a, n):
    """Dual transform tau(p) = rev(p^{-1}) (None if p is not a unit)."""
    inv = inverse(a, n)
    if inv is None:
        return None
    return reverse(inv, n)


def support_decimation_orbit(a, n):
    return frozenset(decimate(a, m, n) for m in units(n))


def support_affine_orbit(a, n):
    out = set()
    for m in units(n):
        b = decimate(a, m, n)
        for t in range(n):
            out.add(shift(b, t, n))
    return frozenset(out)


# ---------------------------------------------------------------------------
# GF(2) ranks, graph codes and exact cut-rank lambda
# ---------------------------------------------------------------------------


def rank_gf2(rows):
    """Rank over GF(2) of a list of int bit vectors."""
    basis = {}
    for x in rows:
        while x:
            p = x.bit_length() - 1
            if p in basis:
                x ^= basis[p]
            else:
                basis[p] = x
                break
    return len(basis)


def graph_code_generators(a, n):
    """Basis of C_P = {(x, P x)} as 2n-bit vectors (input bits 0..n-1)."""
    p = a
    gens = []
    for i in range(n):
        out = 0
        for j in range(n):
            if (p >> ((i - j) % n)) & 1:
                out |= 1 << j
        gens.append((1 << i) | (out << n))
    return gens


def graph_code_codewords(a, n):
    gens = graph_code_generators(a, n)
    words = [0]
    for g in gens:
        words += [w ^ g for w in words]
    return words


def cut_rank(a, n, subset_mask):
    """r_C(A) = dim proj_A(C_P) over GF(2)."""
    gens = graph_code_generators(a, n)
    proj = [g & subset_mask for g in gens]
    return rank_gf2(proj)


def lambda_cut(a, n, subset_mask):
    N = n
    full = (1 << (2 * n)) - 1
    rA = cut_rank(a, n, subset_mask)
    rAc = cut_rank(a, n, full ^ subset_mask)
    return rA + rAc - N


# ---------------------------------------------------------------------------
# Exact rational partial-transpose rank for graph tensors
# ---------------------------------------------------------------------------


def pt_rank_graph(a, n, subset_mask):
    """Exact rank over Q of the partial transpose of |T><T| on leg subset B.

    The nonzero entries of |T><T| are (x,y) with x,y in C_P; partial transpose
    on B sends entry (x,y) to (x',y') with B-parts swapped.  Entries are 0/1
    up to the common factor 2^{-n}, so the rank over Q equals the rank of the
    resulting 0/1 matrix.
    """
    words = graph_code_codewords(a, n)
    full = (1 << (2 * n)) - 1
    notB = full ^ subset_mask
    rows = {}
    for x in words:
        xb = x & subset_mask
        xnb = x & notB
        for y in words:
            yb = y & subset_mask
            ynb = y & notB
            xp = xnb | yb
            yp = ynb | xb
            rows.setdefault(xp, set()).add(yp)
    pivots = {}
    for r, cols in rows.items():
        row = {c: Fraction(1) for c in cols}
        while row:
            c = min(row)
            f = row[c]
            if c in pivots:
                prow = pivots[c]
                for cc, val in prow.items():
                    nv = row.get(cc, Fraction(0)) - f * val
                    if nv:
                        row[cc] = nv
                    elif cc in row:
                        del row[cc]
            else:
                inv = Fraction(1, 1) / f
                pivots[c] = {cc: val * inv for cc, val in row.items()}
                break
    return len(pivots)


# ---------------------------------------------------------------------------
# d-dimensional / 2D product masks and layout orbit minima
# ---------------------------------------------------------------------------


def product_mask_2d(p, m, q, n):
    """Support of p(S) q(T) as a set of (i,j)."""
    return {(i, j) for i in support(p, m) for j in support(q, n)}


def rho_2d(supp, m, n):
    if not supp:
        return (0, 0)
    rr = max(min(i, m - i) for i, _ in supp)
    rc = max(min(j, n - j) for _, j in supp)
    return (rr, rc)


def box_volume(rhos):
    v = 1
    for r in rhos:
        v *= 2 * r + 1
    return v


def axis_omega(rhos, N):
    """Layered communication-volume minimum for product masks in fixed layout."""
    k = sum(1 for r in rhos if r >= 1)
    return N * (2 * sum(rhos) + k)


def aut_2d(m, n):
    """Exact Aut(Z_m x Z_n) as matrices (A,B,C,D): (i,j)->(Ai+Bj mod m, Ci+Dj mod n)."""
    mats = []
    Bs = [b for b in range(m) if (b * n) % m == 0]
    Cs = [c for c in range(n) if (c * m) % n == 0]
    pts = [(i, j) for i in range(m) for j in range(n)]
    for A in range(m):
        for B in Bs:
            for C in Cs:
                for D in range(n):
                    imgs = set()
                    ok = True
                    for i, j in pts:
                        im = ((A * i + B * j) % m, (C * i + D * j) % n)
                        if im in imgs:
                            ok = False
                            break
                        imgs.add(im)
                    if ok:
                        mats.append((A, B, C, D))
    return mats


def apply_aut_2d(supp, mat, m, n):
    A, B, C, D = mat
    return {((A * i + B * j) % m, (C * i + D * j) % n) for i, j in supp}


def vol_aut_2d(supp, m, n, mats=None):
    if mats is None:
        mats = aut_2d(m, n)
    best = None
    for mat in mats:
        rr, rc = rho_2d(apply_aut_2d(supp, mat, m, n), m, n)
        v = (2 * rr + 1) * (2 * rc + 1)
        if best is None or v < best:
            best = v
    return best


# ---------------------------------------------------------------------------
# Exact Myhill-Nerode state counts for binary local rules on a window
# ---------------------------------------------------------------------------


def rule_table(offsets, F):
    """Build truth table for rule f(x)=F(bits in offsets order).

    Bit index convention: first offset is the MSB; last offset the LSB.
    """
    W = len(offsets) - 1
    tt = 0
    for idx in range(1 << (W + 1)):
        bits = [(idx >> (W - i)) & 1 for i in range(W + 1)]
        if F(bits):
            tt |= 1 << idx
    return tt


def rule_eval(tt, bits):
    """Evaluate truth table at list bits (first = MSB)."""
    idx = 0
    for b in bits:
        idx = (idx << 1) | (b & 1)
    return (tt >> idx) & 1


def q_delay(tt, a, b, d):
    """Exact Myhill-Nerode class count q_f(d) for reduced rule on [a,b]."""
    W = b - a
    L = d - a
    if L < W:
        raise ValueError("delay below causal minimum")
    if L == 0:
        return 1
    nstates = 1 << L
    maskL = nstates - 1

    def out(w, v):
        seq = [((w >> (L - 1 - j)) & 1) for j in range(L)] + [v]
        window = seq[: W + 1]
        return rule_eval(tt, window)

    # Moore refinement on the de Bruijn Mealy machine
    cls = [0] * nstates
    # initial classes by output vector on v=0,1
    sigs = {}
    for w in range(nstates):
        s = (out(w, 0), out(w, 1))
        if s not in sigs:
            sigs[s] = len(sigs)
        cls[w] = sigs[s]
    while True:
        new_sigs = {}
        new_cls = [0] * nstates
        for w in range(nstates):
            s = (cls[w], cls[((w << 1) & maskL)], cls[((w << 1) | 1) & maskL])
            if s not in new_sigs:
                new_sigs[s] = len(new_sigs)
            new_cls[w] = new_sigs[s]
        if len(new_sigs) == len(set(cls)):
            return len(new_sigs)
        cls = new_cls


def profile_q(tt, a, b):
    """Exact suffix-profile signature count at d0=max(0,b)."""
    W = b - a
    d0 = max(0, b)
    L = d0 - a
    nstates = 1 << L
    sigs = set()
    for w in range(nstates):
        bits = [((w >> (L - 1 - j)) & 1) for j in range(L)]
        # cofactor profiles for suffix lengths r = min(W,L) down to 1
        comps = []
        for r in range(min(W, L), 0, -1):
            alpha = bits[L - r:]
            prof = []
            for u in range(1 << (W + 1 - r)):
                ub = [((u >> (W - r - j)) & 1) for j in range(W + 1 - r)]
                prof.append(rule_eval(tt, alpha + ub))
            comps.append(tuple(prof))
        # present-window bits when L > W
        if L > W:
            for s in range(L - W):
                comps.append(rule_eval(tt, bits[s:s + W + 1]))
        sigs.add(tuple(comps))
    return len(sigs)


def q_min_rule(tt, a, b):
    d0 = max(0, b)
    return q_delay(tt, a, b, d0)
