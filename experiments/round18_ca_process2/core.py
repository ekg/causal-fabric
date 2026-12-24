"""Exact arithmetic and finite certificates for Round-18 lane round18_ca_process2.

All arithmetic is exact: Python integers, GF(2) bit-mask polynomials in
R_n = GF(2)[S]/(S^n + 1), extended Euclid over GF(2)[S], exact GF(2) Gaussian
elimination, exact integer support/radius/window statistics.  There is no
floating point, randomness, wall clock, third-party library or sibling import.
Bounded computations certify only their declared caps; every all-n theorem is
proved analytically in notes.md.
"""

from __future__ import annotations

from math import gcd


# ---------------------------------------------------------------------------
# GF(2) polynomial and cyclic-ring arithmetic (bit e = coefficient of S^e)
# ---------------------------------------------------------------------------


def gf2_deg(a: int) -> int:
    return a.bit_length() - 1


def gf2_poly_mul(a: int, b: int) -> int:
    """Ordinary GF(2)[S] multiplication (no reduction)."""
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
    return r


def gf2_poly_divmod(a: int, b: int):
    """Exact GF(2)[S] Euclidean division; returns (quotient, remainder)."""
    if b == 0:
        raise ZeroDivisionError("division by zero polynomial")
    q = 0
    db = gf2_deg(b)
    while a and gf2_deg(a) >= db:
        sh = gf2_deg(a) - db
        q ^= 1 << sh
        a ^= b << sh
    return q, a


def gf2_poly_mod(a: int, mod: int) -> int:
    return gf2_poly_divmod(a, mod)[1]


def ring_reduce(p: int, n: int) -> int:
    """Reduce a GF(2) polynomial modulo S^n + 1 using S^n = 1."""
    out = 0
    x = p
    while x:
        lsb = x & -x
        e = lsb.bit_length() - 1
        out ^= 1 << (e % n)
        x ^= lsb
    return out


def ring_mul(a: int, b: int, n: int) -> int:
    """Cyclic product in R_n = GF(2)[S]/(S^n + 1)."""
    mask = (1 << n) - 1
    a &= mask
    b &= mask
    if a == 0 or b == 0:
        return 0
    # rotate b for each set bit of a
    out = 0
    x = a
    while x:
        lsb = x & -x
        i = lsb.bit_length() - 1
        if i == 0:
            rot = b
        else:
            rot = ((b << i) | (b >> (n - i))) & mask
        out ^= rot
        x ^= lsb
    return out


def ring_pow(p: int, e: int, n: int) -> int:
    """Exact power in R_n by binary exponentiation."""
    if e < 0:
        raise ValueError("negative exponent")
    res = 1
    base = ring_reduce(p, n)
    while e:
        if e & 1:
            res = ring_mul(res, base, n)
        e >>= 1
        if e:
            base = ring_mul(base, base, n)
    return res


def ring_inv(p: int, n: int):
    """Inverse of p in R_n via extended Euclid, or None if p is not a unit.

    No search over candidate inverses is performed.
    """
    mod = (1 << n) | 1
    a = gf2_poly_mod(p, mod)
    if a == 0:
        return None
    r0, r1 = mod, a
    t0, t1 = 0, 1
    while r1:
        q, r = gf2_poly_divmod(r0, r1)
        r0, r1 = r1, r
        t0, t1 = t1, t0 ^ gf2_poly_mul(q, t1)
    if r0 != 1:
        return None
    _, t = gf2_poly_divmod(t0, mod)
    return t & ((1 << n) - 1)


def is_unit(p: int, n: int) -> bool:
    return ring_inv(p, n) is not None


# ---------------------------------------------------------------------------
# Ring relabelings, support statistics and layout invariants
# ---------------------------------------------------------------------------


def units_mod_n(n: int):
    """The unit group U_n = (Z/n)^* as a sorted list of positive residues."""
    return [m for m in range(1, n) if gcd(m, n) == 1]


def sigma_mask(mask: int, m: int, n: int) -> int:
    """Exponent map e -> m*e mod n (XOR on collisions)."""
    out = 0
    x = mask & ((1 << n) - 1)
    while x:
        lsb = x & -x
        e = lsb.bit_length() - 1
        out ^= 1 << ((m * e) % n)
        x ^= lsb
    return out


def rev_mask(mask: int, n: int) -> int:
    """Exponent map e -> -e mod n."""
    out = 0
    x = mask & ((1 << n) - 1)
    while x:
        lsb = x & -x
        e = lsb.bit_length() - 1
        out ^= 1 << ((-e) % n)
        x ^= lsb
    return out


def tau_mask(mask: int, n: int):
    """Duality involution tau(p) = rev(p^{-1}) for a unit p (None if not unit)."""
    q = ring_inv(mask, n)
    if q is None:
        return None
    return rev_mask(q, n)


def support_list(mask: int, n: int):
    mask &= (1 << n) - 1
    return [e for e in range(n) if (mask >> e) & 1]


def support_size(mask: int, n: int) -> int:
    return support_list(mask, n).__len__()


def circular_radius(mask: int, n: int) -> int:
    """rho(p) = max_{e in supp(p)} min(e, n-e); 0 for the identity mask 1."""
    r = 0
    for e in support_list(mask, n):
        d = e if e <= n - e else n - e
        if d > r:
            r = d
    return r


def _canonical_argmin(rows):
    """Given list of (value, arg), return (min_value, smallest arg among ties)."""
    best_v = None
    best_a = None
    for v, a in rows:
        if best_v is None or v < best_v or (v == best_v and a < best_a):
            best_v, best_a = v, a
    return best_v, best_a


def rho_circ(mask: int, n: int):
    """Layout-minimised circular radius rho^circ and its smallest attaining m."""
    vals = []
    for m in units_mod_n(n):
        vals.append((circular_radius(sigma_mask(mask, m, n), n), m))
    return _canonical_argmin(vals)


def signed_rep(e: int, n: int) -> int:
    """Signed representative in (-n/2, n/2]; n/2 maps to +n/2 when n is even."""
    e %= n
    if n % 2 == 0:
        return e if e <= n // 2 else e - n
    return e if e <= (n - 1) // 2 else e - n


def signed_window(mask: int, n: int) -> int:
    """W(p) = max(0, b) - a for signed support interval [a, b]."""
    supp = support_list(mask, n)
    if not supp:
        return 0
    reps = [signed_rep(e, n) for e in supp]
    a = min(reps)
    b = max(reps)
    return max(0, b) - a


def span_circ(mask: int, n: int):
    """Layout-minimised signed streaming window span^circ and attaining m."""
    vals = []
    for m in units_mod_n(n):
        vals.append((signed_window(sigma_mask(mask, m, n), n), m))
    return _canonical_argmin(vals)


def streaming_states(mask: int, n: int) -> int:
    """Rule-intrinsic sliding-window state count 2^{W(p)} for a linear rule."""
    return 1 << signed_window(mask, n)


# ---------------------------------------------------------------------------
# Explicit masks used by the generalized (2h+1)-cyclic family
# ---------------------------------------------------------------------------


def ball_mask(h: int, n: int) -> int:
    """B_h = sum_{a=-h}^{h} S^a in R_n (XOR on colliding exponents)."""
    out = 0
    for a in range(-h, h + 1):
        out ^= 1 << (a % n)
    return out


def dk_mask(d: int, k: int, n: int) -> int:
    """D_k(S^d) = sum_{i=-k}^{k} S^{d i} in R_n (XOR on collisions)."""
    out = 0
    for i in range(-k, k + 1):
        out ^= 1 << ((d * i) % n)
    return out


def expected_family_inverse(h: int, k: int, n: int) -> int:
    return dk_mask(2 * h + 1, k, n)


def family_n_values(h: int, k: int):
    """The two declared congruence classes n = d k + h and n = d k + h + 1."""
    d = 2 * h + 1
    return (d * k + h, d * k + h + 1)


# ---------------------------------------------------------------------------
# Exact GF(2) graph-code connectivity lambda for matched-spectrum certificates
# ---------------------------------------------------------------------------


def gf2_rank(rows) -> int:
    basis = {}
    rank = 0
    for r in rows:
        x = r
        while x:
            b = x.bit_length() - 1
            if b in basis:
                x ^= basis[b]
            else:
                basis[b] = x
                rank += 1
                break
    return rank


def graph_code_rows(mask: int, n: int):
    """Basis of C_p = {(x, P_p x)} as 2n-bit integers (x_0..x_{n-1}, y_0..y_{n-1})."""
    rows = []
    for i in range(n):
        y = 0
        for j in range(n):
            if (mask >> ((j - i) % n)) & 1:
                y |= 1 << j
        rows.append((1 << i) | (y << n))
    return rows


def graph_lambda(rows, n: int, subset_bits: int) -> int:
    """lambda_C(A) = r_C(A) + r_C(A^c) - n for the graph code dimension n."""
    full = (1 << (2 * n)) - 1
    a = subset_bits & full
    r_a = gf2_rank([row & a for row in rows])
    r_ac = gf2_rank([row & (full ^ a) for row in rows])
    return r_a + r_ac - n


def exhaustive_lambda_compare(mask1: int, mask2: int, n: int) -> dict:
    """Compare labelled lambda on all canonical (complement-paired) leg cuts.

    Canonical cuts are nonempty subsets of the 2n legs not containing leg 0
    (their complement contains leg 0); there are 2^(2n-1)-1 of them.
    """
    rows1 = graph_code_rows(mask1, n)
    rows2 = graph_code_rows(mask2, n)
    cuts = 0
    mismatches = 0
    max_lam = 0
    first_mismatch = None
    max_bits = 2 * n
    for a in range(2, 1 << max_bits, 2):  # even integers: bit0 = 0; skip 0
        l1 = graph_lambda(rows1, n, a)
        l2 = graph_lambda(rows2, n, a)
        cuts += 1
        if l1 > max_lam:
            max_lam = l1
        if l1 != l2:
            mismatches += 1
            if first_mismatch is None:
                first_mismatch = {"cut_bits": a, "lambda_1": l1, "lambda_2": l2}
    return {
        "n": n,
        "canonical_cuts": cuts,
        "max_lambda": max_lam,
        "mismatches": mismatches,
        "first_mismatch": first_mismatch,
    }


# ---------------------------------------------------------------------------
# Exact unit census (bounded finite certificate)
# ---------------------------------------------------------------------------


def unit_census(n_max: int) -> dict:
    """Exact census of all polynomials 1..2^n-1 for 2 <= n <= n_max.

    Inverses are always computed by extended Euclid, never by candidate search.
    """
    per_n = []
    totals = {
        "units": 0,
        "fixed_units": 0,
        "distinct_pairs": 0,
        "monomial_units": 0,
        "nonmonomial_units": 0,
        "inverse_product_failures": 0,
        "tau_involution_failures": 0,
    }
    nonmonomial_min_product = None
    support_product_below_n = []
    equal_support_nonmonomial_pairs = []
    layout_tie_examples = []
    distinct_nonfixed_layout_ties = []
    layout_reversal_examples = []
    for n in range(2, n_max + 1):
        rows_n = {
            "n": n,
            "polynomials_tested": (1 << n) - 1,
            "units": 0,
            "fixed_by_tau": 0,
            "distinct_pairs": 0,
            "unit_count_mod_n": len(units_mod_n(n)),
            "product_failures": 0,
            "tau_involution_failures": 0,
        }
        units = []
        for p in range(1, 1 << n):
            q = ring_inv(p, n)
            if q is None:
                continue
            rows_n["units"] += 1
            totals["units"] += 1
            if ring_mul(p, q, n) != 1:
                rows_n["product_failures"] += 1
                totals["inverse_product_failures"] += 1
            t = rev_mask(q, n)
            tt = tau_mask(t, n)
            if tt != p:
                rows_n["tau_involution_failures"] += 1
                totals["tau_involution_failures"] += 1
            units.append((p, q))
            sp = support_size(p, n)
            sq = support_size(q, n)
            if sp == 1 and sq == 1:
                totals["monomial_units"] += 1
                continue
            totals["nonmonomial_units"] += 1
            prod = sp * sq
            if nonmonomial_min_product is None or prod < nonmonomial_min_product["product"]:
                nonmonomial_min_product = {
                    "n": n, "p": p, "q": q,
                    "support_p": sp, "support_q": sq, "product": prod,
                }
            if prod < n:
                existing = sum(1 for e in support_product_below_n if e["n"] == n)
                if existing < 2:
                    support_product_below_n.append(
                        {"n": n, "p": p, "q": q,
                         "support_p": sp, "support_q": sq, "product": prod}
                    )
            if sp == sq:
                equal_support_nonmonomial_pairs.append(
                    {"n": n, "p": p, "q": q, "support": sp}
                )
        fixed = 0
        distinct_pairs = 0
        for p, q in units:
            t = rev_mask(q, n)  # tau(p) = rev(p^{-1})
            if t == p:
                fixed += 1
            elif p < t:
                distinct_pairs += 1
            # layout tie / reversal examples (nonmonomial only)
            sp = support_size(p, n)
            st = support_size(t, n)
            if sp == 1 and st == 1:
                continue
            rcp = rho_circ(p, n)[0]
            rct = rho_circ(t, n)[0]
            if rcp == rct and len(layout_tie_examples) < 12:
                layout_tie_examples.append(
                    {"n": n, "p": p, "tau_p": t, "rho_circ_p": rcp, "rho_circ_tau": rct}
                )
            if (t != p and sp == st and rcp == rct
                    and len(distinct_nonfixed_layout_ties) < 12):
                distinct_nonfixed_layout_ties.append(
                    {"n": n, "p": p, "tau_p": t,
                     "support_p": sp, "support_tau": st,
                     "rho_circ_p": rcp, "rho_circ_tau": rct}
                )
            if rcp < rct and len(layout_reversal_examples) < 6 and p < t:
                layout_reversal_examples.append(
                    {"n": n, "p": p, "tau_p": t, "rho_circ_p": rcp, "rho_circ_tau": rct}
                )
        rows_n["fixed_by_tau"] = fixed
        rows_n["distinct_pairs"] = distinct_pairs
        totals["fixed_units"] += fixed
        totals["distinct_pairs"] += distinct_pairs
        per_n.append(rows_n)
    # Trim equal-support examples to first few per n
    trimmed_equal = equal_support_nonmonomial_pairs[:24]
    return {
        "n_max": n_max,
        "rows": per_n,
        "totals": totals,
        "nonmonomial_min_support_product": nonmonomial_min_product,
        "support_product_below_n_examples": support_product_below_n,
        "equal_support_nonmonomial_examples": trimmed_equal,
        "equal_support_nonmonomial_count": len(equal_support_nonmonomial_pairs),
        "layout_tie_examples": layout_tie_examples,
        "distinct_nonfixed_layout_tie_examples": distinct_nonfixed_layout_ties,
        "layout_reversal_examples": layout_reversal_examples,
    }
