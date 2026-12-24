"""Exact arithmetic core for the Round-19 lane ``round19_ca_recovery``.

Only Python integers, GF(2) bit masks, exact integer matrices and
``fractions.Fraction`` are used.  No floating point, no randomness, no wall
clock, no third-party package and no sibling-lane import.
"""

from __future__ import annotations

from fractions import Fraction
from math import comb, gcd

# ---------------------------------------------------------------------------
# GF(2) polynomial arithmetic modulo S^n + 1 (= S^n - 1 over GF(2))
# ---------------------------------------------------------------------------


def mask(offsets, n):
    """Bit mask of the offsets reduced modulo n."""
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
    """Cyclic convolution in GF(2)[S]/(S^n + 1)."""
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
    """Inverse of p modulo S^n + 1 by extended Euclid over GF(2)."""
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


def signed_radius(p, n):
    """Circular support radius max_{e in supp} min(e, n-e); 0 for empty/one."""
    supp = support_list(p, n)
    if not supp:
        return 0
    return max(min(e, n - e) for e in supp)


def cyclic_span(p, n):
    """Number of sites in the shortest cyclic arc containing supp(p)."""
    supp = support_list(p, n)
    k = len(supp)
    if k == 0:
        return 0
    if k == 1:
        return 1
    gaps = [supp[i + 1] - supp[i] for i in range(k - 1)]
    gaps.append(supp[0] + n - supp[-1])
    return n - max(gaps) + 1


def decimation(p, m, n):
    """phi_m: S^e |-> S^{m e mod n}."""
    out = 0
    for e in support_list(p, n):
        out ^= 1 << ((m * e) % n)
    return out


def units_mod(n):
    return [m for m in range(1, n) if gcd(m, n) == 1]


def orbit_radii(p, n):
    """All decimation radii (m, rho(phi_m p))."""
    return [(m, signed_radius(decimation(p, m, n), n)) for m in units_mod(n)]


def R_circ(p, n):
    """Untwisted Aff-orbit minimum dependency radius."""
    return min(r for _, r in orbit_radii(p, n))


def R_tw(p, n):
    """Boundary-shift twisted minimum range = min_m cyclic_span(phi_m p)//2."""
    return min(cyclic_span(decimation(p, m, n), n) // 2 for m in units_mod(n))


# ---------------------------------------------------------------------------
# Rule 150 and cyclic inverses
# ---------------------------------------------------------------------------


def rule150_p(n):
    """P_n = 1 + S + S^{-1} in R_n (n >= 3)."""
    return mask([0, 1, n - 1], n)


def predicted_inverse_support_mask(n):
    """Closed-form Q_n support: residues 0 and n mod 3 in [0, n-1]."""
    if n < 4 or n % 3 == 0:
        raise ValueError("n >= 4 and 3 not dividing n required")
    r = n % 3
    return mask([e for e in range(n) if e % 3 in (0, r)], n)


def rule150_q_closed(n):
    """Q_n = D_k(S^3) = 1 + sum_{i=1}^k (S^{3i}+S^{-3i}); n = 3k + r."""
    return predicted_inverse_support_mask(n)


def order_of_poly(p, n, cap=2000000):
    """Exact multiplicative order of a unit, or None if above cap."""
    if p == 1:
        return 1
    x = 1
    for k in range(1, cap + 1):
        x = poly_mul_gf2(x, p, n)
        if x == 1:
            return k
    return None


def order_rule150(n, cap=2000000):
    return order_of_poly(rule150_p(n), n, cap=cap)


# ---------------------------------------------------------------------------
# Exact GF(2) ranks, graph-code cuts and flattening spots
# ---------------------------------------------------------------------------


def rank_gf2(rows):
    basis = {}
    rank = 0
    for r in rows:
        while r:
            piv = r.bit_length() - 1
            if piv in basis:
                r ^= basis[piv]
            else:
                basis[piv] = r
                rank += 1
                break
    return rank


def rank_fraction(mat):
    """Exact rank over Q of an integer matrix (list of lists)."""
    if not mat:
        return 0
    rows = [[Fraction(x) for x in row] for row in mat]
    nr, nc = len(rows), len(rows[0])
    rank = 0
    for c in range(nc):
        piv = None
        for r in range(rank, nr):
            if rows[r][c] != 0:
                piv = r
                break
        if piv is None:
            continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        pv = rows[rank][c]
        rows[rank] = [x / pv for x in rows[rank]]
        for r in range(nr):
            if r != rank and rows[r][c] != 0:
                f = rows[r][c]
                rows[r] = [a - f * b for a, b in zip(rows[r], rows[rank])]
        rank += 1
        if rank == nr:
            break
    return rank


def graph_generator_rows(p, n):
    """Generator rows of C_p = {(x, p*x)} inside F_2^{2n}."""
    supp = support_list(p, n)
    rows = []
    for j in range(n):
        out = 0
        for e in supp:
            out ^= 1 << ((j + e) % n)
        rows.append((1 << j) | (out << n))
    return rows


def graph_code_lambda(p, n, cut_mask):
    """lambda_C(A) = r_C(A) + r_C(A^c) - n for the graph code of p."""
    full = (1 << (2 * n)) - 1
    cols = cut_mask
    comp = full ^ cut_mask
    rows = graph_generator_rows(p, n)
    rA = rank_gf2([r & cols for r in rows])
    rAc = rank_gf2([r & comp for r in rows])
    return rA + rAc - n


def lambda_all_cuts_match(p, q, n):
    """Exhaustively compare lambda_p(A)=lambda_q(A) on all proper nonempty cuts."""
    full = (1 << (2 * n)) - 1
    mismatches = 0
    count = 0
    for A in range(1, full):
        count += 1
        if graph_code_lambda(p, n, A) != graph_code_lambda(q, n, A):
            mismatches += 1
    return {"cuts": count, "mismatches": mismatches}


def graph_tensor_bits(p, n, x):
    """L(x) = (x, p*x) as a 2n-bit integer for the graph tensor of p."""
    # direct linear application: output i = parity over e in supp of x_{i-e}
    y = 0
    for i in range(n):
        bit = 0
        for e in support_list(p, n):
            bit ^= (x >> ((i - e) % n)) & 1
        y |= bit << i
    return x | (y << n)


def flattening_gram_spot(p, n, cut_mask):
    """Exact M M^T on the smaller cut side and verify the flat Gram identity.

    Returns dict with ng (matrix size), rank_q, flat_identity_ok, lambda.
    """
    full = (1 << (2 * n)) - 1
    comp = full ^ cut_mask
    if cut_mask.bit_count() <= comp.bit_count():
        small, large = cut_mask, comp
    else:
        small, large = comp, cut_mask
    # index bits of a masked value into 0..2^k-1
    small_pos = [i for i in range(2 * n) if (small >> i) & 1]
    large_pos = [i for i in range(2 * n) if (large >> i) & 1]
    col_rows = {}
    for x in range(1 << n):
        lb = graph_tensor_bits(p, n, x)
        sv = 0
        for b, pos in enumerate(small_pos):
            sv |= ((lb >> pos) & 1) << b
        lv = 0
        for b, pos in enumerate(large_pos):
            lv |= ((lb >> pos) & 1) << b
        col_rows.setdefault(lv, set()).add(sv)
    ng = 1 << len(small_pos)
    G = [[0] * ng for _ in range(ng)]
    for cols in col_rows.values():
        for a in cols:
            for b in cols:
                G[a][b] += 1
    lam = graph_code_lambda(p, n, cut_mask)
    factor = 1 << (n - lam)
    ok = True
    for a in range(ng):
        for b in range(ng):
            s = 0
            for c in range(ng):
                s += G[a][c] * G[c][b]
            if s != factor * G[a][b]:
                ok = False
    return {
        "size": ng,
        "rank_q": rank_fraction(G),
        "expected_rank": 1 << lam,
        "flat_identity_ok": ok,
        "lambda": lam,
    }


# ---------------------------------------------------------------------------
# Local rules, Myhill-Nerode transducers and the suffix-profile formula
# ---------------------------------------------------------------------------


def f_eval(a, b, tt, z):
    """Evaluate rule (a,b,tt) on tuple z of length W+1, z0 at offset a."""
    W = b - a
    idx = 0
    for j in range(W + 1):
        idx = (idx << 1) | (z[j] & 1)
    return (tt >> idx) & 1


def rule_truth_table(a, b, fn):
    W = b - a
    tt = 0
    for idx in range(1 << (W + 1)):
        z = [((idx >> (W - j)) & 1) for j in range(W + 1)]
        if fn(z):
            tt |= 1 << idx
    return tt


def eca_tt(rule):
    """Standard Wolfram ECA rule table on offsets [-1,1]."""
    return rule & 0xFF


def profile_classes(a, b, tt):
    """Number of suffix-profile signatures of Theorem R18CNL4-02."""
    W = b - a
    d0 = max(0, b)
    L = d0 - a
    sigs = set()
    for w in range(1 << L):
        wb = [(w >> (L - 1 - i)) & 1 for i in range(L)]
        sig = []
        for s in range(0, L - W):
            sig.append(f_eval(a, b, tt, wb[s:s + W + 1]))
        for r in range(min(W, L), 0, -1):
            suffix = wb[L - r:]
            prof = []
            for u in range(1 << (W + 1 - r)):
                ub = [(u >> (W - r - j)) & 1 for j in range(W + 1 - r)]
                prof.append(f_eval(a, b, tt, suffix + ub))
            sig.append(tuple(prof))
        sigs.add(tuple(sig))
    return len(sigs)


def mealy_q(a, b, tt, d):
    """Myhill-Nerode state count of the canonical delay-d Mealy machine."""
    W = b - a
    if d < max(0, b):
        raise ValueError("delay below causality threshold")
    L = d - a
    nstates = 1 << L
    maskL = nstates - 1
    states = list(range(nstates))

    def bits(w):
        return [(w >> (L - 1 - i)) & 1 for i in range(L)]

    out = {}
    nxt = {}
    for w in states:
        wb = bits(w)
        for v in (0, 1):
            seq = wb + [v]
            out[(w, v)] = f_eval(a, b, tt, seq[:W + 1])
            nxt[(w, v)] = ((w << 1) | v) & maskL
    blocks = {w: 0 for w in states}
    while True:
        sigs = {}
        new_blocks = {}
        for w in states:
            s = (out[(w, 0)], out[(w, 1)],
                 blocks[nxt[(w, 0)]], blocks[nxt[(w, 1)]])
            if s not in sigs:
                sigs[s] = len(sigs)
            new_blocks[w] = sigs[s]
        if len(set(new_blocks.values())) == len(set(blocks.values())):
            return len(set(new_blocks.values()))
        blocks = new_blocks


def canonical_rule_tt(W, F):
    """Truth table of a weight-symmetric rule f(z)=F(sum z)."""
    def fn(z):
        return F(sum(z))
    return rule_truth_table(0, W, fn)


def threshold_F(W, theta):
    def F(k):
        return 1 if k >= theta else 0
    return F


def threshold_formula(W, theta):
    return comb_safe(W, theta - 2) + comb_safe(W, theta - 1) + comb_safe(W, theta)


def comb_safe(n, k):
    if k < 0 or k > n:
        return 0
    return comb(n, k)


def class_a_single_point_tt(W, pattern):
    """Truth table of f(z)=z_W xor [z_0..z_{W-1}=pattern]."""
    def fn(z):
        hit = 1
        for j in range(W):
            bit = pattern[j]
            hit &= 1 if z[j] == bit else 0
        return z[W] ^ hit
    return rule_truth_table(0, W, fn)


# ---------------------------------------------------------------------------
# d-dimensional product boxes and axis factorization
# ---------------------------------------------------------------------------


def box_volume(u):
    v = 1
    for x in u:
        v *= (2 * x + 1)
    return v


def dp_layered_min_cost(d, R):
    """Exact min of Omega/N = sum_s prod_i(2u_{s,i}+1) covering radii R.

    Layers are full product boxes u_s >= 0 (not all zero) with
    sum_s u_{s,i} >= R_i.
    """
    R = tuple(R)
    memo = {tuple([0] * d): 0}

    def rec(a):
        if a in memo:
            return memo[a]
        best = None
        # enumerate nonzero u <= a
        ranges = [range(0, x + 1) for x in a]
        import itertools
        for u in itertools.product(*ranges):
            if all(x == 0 for x in u):
                continue
            b = tuple(a[i] - u[i] for i in range(d))
            c = box_volume(u) + rec(b)
            if best is None or c < best:
                best = c
        memo[a] = best
        return best

    # acyclic recursion by total sum decreasing
    return rec(R)


def dp_min_cost_by_depth(d, m):
    """Minimum Omega/N for m full box layers to cover radius 1 in every axis.

    For target radii all 1, an optimal layer uses u in {0,1}^d; its volume is
    3^{popcount(u)}.  DP over covered subsets.
    """
    size = 1 << d
    costs = [3 ** bin(s).count("1") for s in range(size)]
    INF = 10 ** 18
    dp = [INF] * size
    dp[0] = 0
    for _ in range(m):
        ndp = [INF] * size
        for covered in range(size):
            if dp[covered] >= INF:
                continue
            for s in range(1, size):
                nc = covered | s
                val = dp[covered] + costs[s]
                if val < ndp[nc]:
                    ndp[nc] = val
        dp = ndp
    return dp[size - 1]


def product_mask_weights(polys, ns):
    """Exact support size of a product mask on prod_i Z_{n_i}.

    polys[i], ns[i] are 1D bit masks / moduli.  Expansion over tuples with
    XOR cancellation is exact.
    """
    d = len(ns)
    supp_lists = [support_list(p, n) for p, n in zip(polys, ns)]

    def rec(i):
        if i == d:
            return {(): 1}
        rest = rec(i + 1)
        out = {}
        for e in supp_lists[i]:
            for tup, coeff in rest.items():
                key = (e,) + tup
                out[key] = out.get(key, 0) ^ coeff
        return {k: v for k, v in out.items() if v}

    return len(rec(0))
