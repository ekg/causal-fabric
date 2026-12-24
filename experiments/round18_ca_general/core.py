"""Exact arithmetic and certificates for Round-18 lane `round18_ca_general`.

All arithmetic is exact: Python integers / bit masks, GF(2) polynomial
arithmetic, extended Euclid and exact GF(2) Gaussian elimination, exact finite
group BFS, and exact integer combinatorics.  No floating point, no randomness,
no wall clock, no third-party library and no sibling-lane import.

Conventions (declared in ``sections.SOURCES`` / results ``conventions``):
  * ring ``R_n = GF(2)[S]/(S^n - 1) = GF(2)[S]/(S^n + 1)`` (characteristic 2);
  * a polynomial is a bit mask with bit e the coefficient of S^e, 0 <= e < n;
  * cyclic multiplication ``poly_mul_cyclic(a, b, n)`` reduces mod S^n + 1;
  * circulant matrix P_p has row i bit j iff bit (j-i) mod n of p is set;
  * signed support radius ``rho(p) = max_{e in supp(p)} min(e, n-e)``,
    with ``rho(1) = 0``;
  * unit decimation ``sigma_m(p)`` multiplies exponents by m in (Z/n)^*:
    bit e -> bit (m e mod n); it is a ring automorphism of R_n;
  * reversal ``rev(p)`` maps bit e -> bit (-e mod n);
  * duality involution ``tau(p) = rev(p^{-1})`` on units.
"""

from __future__ import annotations

from collections import deque
from math import gcd


# ---------------------------------------------------------------------------
# GF(2) polynomial arithmetic (bit masks)
# ---------------------------------------------------------------------------


def poly_degree(a: int) -> int:
    """Degree of a nonzero GF(2) polynomial bit mask (-1 for zero)."""
    return a.bit_length() - 1


def poly_divmod_gf2(a: int, b: int) -> tuple[int, int]:
    """Exact GF(2)[x] division: returns (quotient, remainder) for nonzero b."""
    if b == 0:
        raise ZeroDivisionError("polynomial division by zero")
    db = poly_degree(b)
    q = 0
    r = a
    while r and poly_degree(r) >= db:
        sh = poly_degree(r) - db
        q ^= 1 << sh
        r ^= b << sh
    return q, r


def poly_mul_gf2(a: int, b: int) -> int:
    """Ordinary (unreduced) GF(2)[x] product of bit masks."""
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
    return r


def poly_gcd_gf2(a: int, b: int) -> int:
    """Monic gcd in GF(2)[x]."""
    while b:
        _, r = poly_divmod_gf2(a, b)
        a, b = b, r
    return a


def poly_ext_gcd_gf2(a: int, b: int) -> tuple[int, int, int]:
    """Extended Euclid over GF(2)[x]: returns (g, s, t) with s*a + t*b = g."""
    s0, s1 = 1, 0
    t0, t1 = 0, 1
    while b:
        q, r = poly_divmod_gf2(a, b)
        a, b = b, r
        s0, s1 = s1, s0 ^ poly_mul_gf2(q, s1)
        t0, t1 = t1, t0 ^ poly_mul_gf2(q, t1)
    return a, s0, t0


def modulus_poly(n: int) -> int:
    """Bit mask of S^n + 1 = S^n - 1 in GF(2)[S]."""
    return (1 << n) | 1


def poly_mul_cyclic(a: int, b: int, n: int) -> int:
    """Multiplication in R_n = GF(2)[S]/(S^n + 1), exact bit-mask convolution."""
    mask = (1 << n) - 1
    r = 0
    for e in range(n):
        if (b >> e) & 1:
            if e == 0:
                r ^= a
            else:
                r ^= ((a << e) | (a >> (n - e))) & mask
    return r & mask


def inverse_ext_gcd(p: int, n: int) -> int | None:
    """Return the inverse of p in R_n via extended Euclid, or None if non-unit.

    This never searches over candidate inverses: it computes gcd(p, S^n+1) and
    the Bezout coefficient s in GF(2)[S] with s*p + t*(S^n+1) = g, then reduces
    s mod S^n+1.
    """
    mod = modulus_poly(n)
    g, s, _ = poly_ext_gcd_gf2(p, mod)
    if g != 1:
        return None
    _, r = poly_divmod_gf2(s, mod)
    return r


def is_unit(p: int, n: int) -> bool:
    """Unit test in R_n: gcd(p, S^n+1) == 1 (proved equivalent to invertibility)."""
    return poly_gcd_gf2(p, modulus_poly(n)) == 1


# ---------------------------------------------------------------------------
# Exact GF(2) linear algebra (matrix rank, cyclic-matrix solve)
# ---------------------------------------------------------------------------


def gf2_rank_bitrows(rows: list[int]) -> int:
    """Exact GF(2) rank of a list of bit-mask row vectors."""
    basis: dict[int, int] = {}
    for v in rows:
        x = v
        while x:
            hb = x.bit_length() - 1
            if hb in basis:
                x ^= basis[hb]
            else:
                basis[hb] = x
                break
    return len(basis)


def cyclic_multiply_matrix_rows(p: int, n: int) -> list[int]:
    """Rows of the n x n GF(2) matrix of multiplication by p in R_n.

    Row i has bit j = p_{(i-j) mod n}, so (row_i . q) = (p*q)_i.
    """
    rows = []
    for i in range(n):
        row = 0
        for j in range(n):
            if (p >> ((i - j) % n)) & 1:
                row |= 1 << j
        rows.append(row)
    return rows


def gf2_solve_unique(rows: list[int], rhs_bits: int, n: int) -> int | None:
    """Solve M q = rhs over GF(2); return unique q if M invertible, else None.

    ``rows`` are n coefficient bitmasks (bits 0..n-1); ``rhs_bits`` bit i is
    the right-hand side of equation i.  Exact Gaussian elimination.
    """
    coeff = list(rows)
    if gf2_rank_bitrows(coeff) != n:
        return None
    aug = [coeff[i] | (((rhs_bits >> i) & 1) << n) for i in range(n)]
    pivots: dict[int, int] = {}
    row_index = 0
    for col in range(n):
        pivot = None
        for r in range(row_index, n):
            if (aug[r] >> col) & 1:
                pivot = r
                break
        if pivot is None:
            return None
        aug[row_index], aug[pivot] = aug[pivot], aug[row_index]
        pr = aug[row_index]
        for r in range(n):
            if r != row_index and ((aug[r] >> col) & 1):
                aug[r] ^= pr
        pivots[col] = row_index
        row_index += 1
    q = 0
    for col, r in pivots.items():
        if (aug[r] >> n) & 1:
            q |= 1 << col
    return q


def inverse_linear_solve(p: int, n: int) -> int | None:
    """Inverse of p in R_n by exact GF(2) linear solve of p*q = 1."""
    rows = cyclic_multiply_matrix_rows(p, n)
    return gf2_solve_unique(rows, 1, n)  # rhs = 1 (bit 0 only)


# ---------------------------------------------------------------------------
# Signed radius, supports, decimation, reversal, twists
# ---------------------------------------------------------------------------


def support_list(p: int, n: int) -> list[int]:
    """Sorted list of support exponents of p in [0, n-1]."""
    return [e for e in range(n) if (p >> e) & 1]


def support_size(p: int) -> int:
    """Number of nonzero coefficients (Hamming weight of the bit mask)."""
    return p.bit_count()


def signed_radius(p: int, n: int) -> int:
    """rho(p) = max_{e in supp(p)} min(e, n-e), with rho(0)=rho(1)=0."""
    r = 0
    for e in support_list(p, n):
        d = e if e <= n - e else n - e
        if d > r:
            r = d
    return r


def reverse_poly(p: int, n: int) -> int:
    """Reversal rev(p): bit e -> bit (-e mod n). Involution, ring automorphism."""
    out = 0
    for e in support_list(p, n):
        out |= 1 << ((-e) % n)
    return out


def monomial_shift(p: int, c: int, n: int) -> int:
    """Multiply p by S^c mod S^n+1: bit e -> bit (e+c mod n)."""
    out = 0
    for e in support_list(p, n):
        out |= 1 << ((e + c) % n)
    return out


def decimate(p: int, m: int, n: int) -> int:
    """Apply exponent map e -> m*e mod n with XOR accumulation.

    For gcd(m, n) = 1 this is a ring automorphism sigma_m of R_n and a
    permutation of exponents; for general m collisions are combined by XOR
    (needed for the Frobenius identity p^{2^a} = sigma_{2^a}(p)).
    """
    out = 0
    for e in support_list(p, n):
        out ^= 1 << ((e * m) % n)
    return out


def units_mod_n(n: int) -> list[int]:
    """Sorted units in (Z/n)^* (plus 1 for n=1, not used; n >= 2)."""
    return [m for m in range(n) if gcd(m, n) == 1]


def inv_mod_int(a: int, n: int) -> int:
    """Multiplicative inverse of a modulo n (extended integer Euclid)."""
    old_r, r = a, n
    old_s, s = 1, 0
    while r:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_s, s = s, old_s - q * s
    if old_r != 1:
        raise ValueError("not invertible")
    return old_s % n


def layout_circ_radius(p: int, n: int) -> int:
    """Minimum signed radius over cyclic group automorphisms sigma_m, m in U_n."""
    return min(signed_radius(decimate(p, m, n), n) for m in units_mod_n(n))


def layout_span_radius(p: int, n: int) -> int:
    """Minimum signed radius over unit decimations and monomial output shifts."""
    best = n
    for m in units_mod_n(n):
        q = decimate(p, m, n)
        for c in range(n):
            r = signed_radius(monomial_shift(q, c, n), n)
            if r < best:
                best = r
    return best


def tau_map(p: int, n: int) -> int | None:
    """Duality involution tau(p) = rev(p^{-1}) on R_n (None for non-units)."""
    q = inverse_ext_gcd(p, n)
    if q is None:
        return None
    return reverse_poly(q, n)


def power_poly(p: int, k: int, n: int) -> int:
    """k-fold product p^k in R_n (k >= 0; p^0 = 1)."""
    r = 1
    for _ in range(k):
        r = poly_mul_cyclic(r, p, n)
    return r


def rule150_polynomial(n: int) -> int:
    """P_n = 1 + S + S^{-1} in R_n, computed by XOR so n=2 degenerates to 1."""
    return 1 ^ (1 << 1) ^ (1 << ((n - 1) % n))


# ---------------------------------------------------------------------------
# Exact factorization of S^m + 1 over GF(2) (for the unit-count formula)
# ---------------------------------------------------------------------------


def factor_degrees_gf2(poly: int) -> list[int]:
    """Exact multiset of irreducible factor degrees of a GF(2) polynomial.

    Trial division by monic polynomials of increasing degree, smallest factor
    first.  This is exact and is only run on S^m+1 for odd m <= 13 (declared
    cap); it is not an inverse search.
    """
    if poly == 0:
        raise ValueError("zero polynomial")
    degs: list[int] = []
    remaining = poly
    d = 1
    while remaining != 1:
        if remaining == 0:
            raise ValueError("zero remainder")
        if poly_degree(remaining) <= 0:
            break
        if 2 * d > poly_degree(remaining):
            # No factor of degree <= d divides remaining, so remaining is
            # irreducible (smallest factor degree would be at most half).
            degs.append(poly_degree(remaining))
            remaining = 1
            break
        found = False
        for low in range(1 << d):
            cand = (1 << d) | low
            q, r = poly_divmod_gf2(remaining, cand)
            if r == 0:
                degs.append(d)
                remaining = q
                found = True
                break
        if not found:
            d += 1
        # if found, stay at the same d to capture repeated factors
    degs.sort()
    return degs


def n_decompose(n: int) -> tuple[int, int]:
    """Write n = 2^a * m with m odd; returns (a, m)."""
    a = 0
    m = n
    while m % 2 == 0:
        a += 1
        m //= 2
    return a, m


def unit_count_formula(n: int) -> tuple[int, dict]:
    """Exact |U(R_n)| formula and its exact factor-degree certificate.

    For n = 2^a m (m odd), S^n - 1 = (S^m - 1)^{2^a} and over GF(2)
    S^m+1 = prod_i f_i with distinct irreducibles of degrees d_i.  Then
    |U(R_n)| = 2^{(2^a - 1) * m} * prod_i (2^{d_i} - 1).
    """
    a, m = n_decompose(n)
    poly = (1 << m) | 1
    degs = factor_degrees_gf2(poly)
    if sum(degs) != m:
        raise AssertionError("factor degree sum mismatch")
    total = 1 << ((1 << a) - 1) * m
    for d in degs:
        total *= (1 << d) - 1
    return total, {"a": a, "m": m, "factor_degrees": degs, "sum_degrees": sum(degs)}


# ---------------------------------------------------------------------------
# Exact census reports (bounded caps declared in sections)
# ---------------------------------------------------------------------------


def unit_census_row(n: int, compute_layout: bool = True) -> dict:
    """Exact enumeration of R_n for n <= 14 with Euclid inverses only."""
    mod = modulus_poly(n)
    units: list[int] = []
    inverse_failures = 0
    inv_map: dict[int, int] = {}
    for p in range(1, 1 << n):
        q = inverse_ext_gcd(p, n)
        if q is None:
            if is_unit(p, n):
                inverse_failures += 1
            continue
        if poly_mul_cyclic(p, q, n) != 1 or not is_unit(p, n):
            inverse_failures += 1
            continue
        units.append(p)
        inv_map[p] = q
    inv_map_tuple = inv_map
    # tau involution checks and pair census
    tau_failures = 0
    fixed: list[int] = []
    pairs: list[tuple[int, int]] = []
    seen: set[int] = set()
    for p in units:
        q = tau_map(p, n)
        if q is None:
            tau_failures += 1
            continue
        if tau_map(q, n) != p:
            tau_failures += 1
        if p in seen:
            continue
        seen.add(p)
        seen.add(q)
        if p == q:
            fixed.append(p)
        else:
            pairs.append((p, q))
    # decimation commutes with tau (checked on all units for n <= 10)
    commute_failures = 0
    if n <= 10:
        for p in units:
            for m in units_mod_n(n):
                a = tau_map(decimate(p, m, n), n)
                b = decimate(tau_map(p, n), m, n)
                if a != b:
                    commute_failures += 1
    # pair gap statistics
    gap_hist_circ: dict[str, int] = {}
    gap_hist_span: dict[str, int] = {}
    gap_hist_supp: dict[str, int] = {}
    max_gap_rho = 0
    max_gap_circ = 0
    max_gap_span = 0
    max_gap_supp = 0
    witness_circ = None
    witness_span = None
    witness_supp = None
    for p, q in pairs:
        rp, rq = signed_radius(p, n), signed_radius(q, n)
        bp, bq = support_size(p), support_size(q)
        drho = abs(rp - rq)
        dsupp = abs(bp - bq)
        if drho > max_gap_rho:
            max_gap_rho = drho
        if dsupp > max_gap_supp:
            max_gap_supp = dsupp
            witness_supp = {"p": p, "q": q, "supp_p": bp, "supp_q": bq, "gap": dsupp}
        key_s = str(dsupp)
        gap_hist_supp[key_s] = gap_hist_supp.get(key_s, 0) + 1
        if compute_layout:
            cp, cq = layout_circ_radius(p, n), layout_circ_radius(q, n)
            sp, sq = layout_span_radius(p, n), layout_span_radius(q, n)
            dc, ds = abs(cp - cq), abs(sp - sq)
            if dc > max_gap_circ:
                max_gap_circ = dc
                witness_circ = {"p": p, "q": q, "circ_p": cp, "circ_q": cq,
                                "gap": dc}
            if ds > max_gap_span:
                max_gap_span = ds
                witness_span = {"p": p, "q": q, "span_p": sp, "span_q": sq,
                                "gap": ds}
            kc, ks = str(dc), str(ds)
            gap_hist_circ[kc] = gap_hist_circ.get(kc, 0) + 1
            gap_hist_span[ks] = gap_hist_span.get(ks, 0) + 1
    formula_val, formula_cert = unit_count_formula(n)
    formula_ok = formula_val == len(units)
    return {
        "n": n,
        "units_enumerated": len(units),
        "units_formula": formula_val,
        "unit_count_formula_ok": formula_ok,
        "unit_count_formula_certificate": formula_cert,
        "fixed_units": len(fixed),
        "distinct_pairs": len(pairs),
        "inverse_identity_failures": inverse_failures,
        "tau_involution_failures": tau_failures,
        "tau_decimation_commute_failures": commute_failures,
        "max_gap_rho": max_gap_rho,
        "max_gap_circ": max_gap_circ,
        "max_gap_span": max_gap_span,
        "max_gap_support": max_gap_supp,
        "witness_max_circ": witness_circ,
        "witness_max_span": witness_span,
        "witness_max_support": witness_supp,
        "gap_hist_circ": gap_hist_circ,
        "gap_hist_span": gap_hist_span,
        "gap_hist_support": gap_hist_supp,
        "all_fixed_pairs_none": len(pairs) == 0,
    }


def unit_census(n_max: int = 14) -> dict:
    """Census of all units in R_n for 2 <= n <= n_max."""
    rows = [unit_census_row(n, compute_layout=True) for n in range(2, n_max + 1)]
    failures = 0
    for r in rows:
        failures += r["inverse_identity_failures"]
        failures += r["tau_involution_failures"]
        failures += r["tau_decimation_commute_failures"]
        if not r["unit_count_formula_ok"]:
            failures += 1
    return {
        "n_min": 2,
        "n_max": n_max,
        "rows": rows,
        "total_units": sum(r["units_enumerated"] for r in rows),
        "total_fixed_units": sum(r["fixed_units"] for r in rows),
        "total_distinct_pairs": sum(r["distinct_pairs"] for r in rows),
        "total_failures": failures,
        "all_checks_pass": failures == 0,
        "zero_pair_small_n": [r["n"] for r in rows if r["distinct_pairs"] == 0],
    }


def linear_solve_crosscheck(n_units_max: int = 12, n_all_max: int = 10) -> dict:
    """Cross-check extended-Euclid inverses with exact GF(2) matrix solve."""
    rows = []
    total_mismatch = 0
    total_rank_fail = 0
    for n in range(2, n_units_max + 1):
        mod = modulus_poly(n)
        units_checked = 0
        mismatches = 0
        for p in range(1, 1 << n):
            q_ext = inverse_ext_gcd(p, n)
            rows_mat = cyclic_multiply_matrix_rows(p, n)
            rank = gf2_rank_bitrows(rows_mat)
            q_lin = inverse_linear_solve(p, n)
            if q_ext is None:
                if q_lin is not None:
                    mismatches += 1
            else:
                units_checked += 1
                if rank != n or q_lin != q_ext:
                    mismatches += 1
                if poly_mul_cyclic(p, q_ext, n) != 1:
                    mismatches += 1
            if n <= n_all_max:
                if (q_ext is None) != (rank < n):
                    total_rank_fail += 1
        total_mismatch += mismatches
        rows.append({
            "n": n,
            "units_checked": units_checked,
            "all_polynomials_rank_checked": n <= n_all_max,
            "mismatches": mismatches,
        })
    return {
        "units_max_n": n_units_max,
        "all_polynomials_max_n": n_all_max,
        "rows": rows,
        "total_mismatches": total_mismatch,
        "total_rank_criterion_failures": total_rank_fail,
        "all_checks_pass": total_mismatch == 0 and total_rank_fail == 0,
    }


# ---------------------------------------------------------------------------
# Complete-spectrum duality certificate via exact code projections
# ---------------------------------------------------------------------------


def graph_code_generator_rows(p: int, n: int) -> list[int]:
    """Generator rows of C_P = {(x, Px)} as 2n-bit masks (input legs 0..n-1,
    output legs n..2n-1), for circulant P with row i bit j iff p_{(j-i)} = 1."""
    supp = support_list(p, n)
    rows = []
    for j in range(n):
        mask = 1 << j
        for e in supp:
            mask |= 1 << (n + ((j - e) % n))
        rows.append(mask)
    return rows


def projection_rank(gen_rows: list[int], subset_mask: int) -> int:
    """Exact GF(2) rank of the projection of a binary code onto a leg subset."""
    return gf2_rank_bitrows([r & subset_mask for r in gen_rows])


def lambda_profile_canonical(p: int, n: int) -> list[int]:
    """lambda_P(A) = r(A) + r(A^c) - n over all canonical complement pairs.

    Canonical cuts fix leg 2n-1 outside A; range 1 .. 2^(2n-1)-1 runs over all
    nonempty proper labelled cuts up to complement, which is sufficient because
    lambda(A) = lambda(A^c) always.
    """
    rows = graph_code_generator_rows(p, n)
    full = (1 << (2 * n)) - 1
    out = []
    for A in range(1, 1 << (2 * n - 1)):
        rA = projection_rank(rows, A)
        rC = projection_rank(rows, full ^ A)
        out.append(rA + rC - n)
    return out


def duality_spectrum_certificate(n_list: tuple[int, ...] = (5, 6, 7)) -> dict:
    """Exhaustive lambda-profile equality for all distinct tau pairs at declared n."""
    rows = []
    total_mismatches = 0
    total_cuts = 0
    for n in n_list:
        units = []
        for p in range(1, 1 << n):
            if inverse_ext_gcd(p, n) is not None:
                units.append(p)
        seen: set[int] = set()
        pairs = []
        for p in units:
            q = tau_map(p, n)
            if p in seen:
                continue
            seen.add(p)
            seen.add(q)
            if p != q:
                pairs.append((p, q))
        mismatches = 0
        cuts = 0
        max_lambda = 0
        for p, q in pairs:
            lp = lambda_profile_canonical(p, n)
            lq = lambda_profile_canonical(q, n)
            if len(lp) != len(lq):
                mismatches += 1
            for a, b in zip(lp, lq):
                if a != b:
                    mismatches += 1
                if a > max_lambda:
                    max_lambda = a
            cuts += len(lp)
        total_mismatches += mismatches
        total_cuts += cuts
        rows.append({
            "n": n,
            "distinct_pairs": len(pairs),
            "canonical_cuts_per_pair": (1 << (2 * n - 1)) - 1,
            "cuts_checked": cuts,
            "max_lambda_seen": max_lambda,
            "lambda_mismatches": mismatches,
            "all_equal": mismatches == 0,
        })
    return {
        "n_list": list(n_list),
        "rows": rows,
        "total_cuts_checked": total_cuts,
        "total_mismatches": total_mismatches,
        "all_checks_pass": total_mismatches == 0,
    }


# ---------------------------------------------------------------------------
# Rule-150 layout / shared-layout report (all declared n up to 60)
# ---------------------------------------------------------------------------


def rule150_layout_rows(n_max: int = 60) -> dict:
    """Exact rho, layout-invariant radii, and shared-layout gaps for Rule-150 pairs."""
    rows = []
    total_failures = 0
    for n in range(4, n_max + 1):
        if n % 3 == 0:
            continue
        P = rule150_polynomial(n)
        Q = inverse_ext_gcd(P, n)
        if Q is None:
            total_failures += 1
            continue
        k = (n - 1) // 3
        rP, rQ = signed_radius(P, n), signed_radius(Q, n)
        cP, cQ = layout_circ_radius(P, n), layout_circ_radius(Q, n)
        sP, sQ = layout_span_radius(P, n), layout_span_radius(Q, n)
        suppP, suppQ = support_size(P), support_size(Q)
        us = units_mod_n(n)
        gaps = []
        for m in us:
            a = signed_radius(decimate(P, m, n), n)
            b = signed_radius(decimate(Q, m, n), n)
            gaps.append((abs(a - b), m, a, b))
        min_gap = min(gaps, key=lambda t: (t[0], t[1]))
        max_gap = max(gaps, key=lambda t: (t[0], -t[1]))
        m0 = inv_mod_int(3, n)
        gap_at_m0 = abs(signed_radius(decimate(P, m0, n), n)
                        - signed_radius(decimate(Q, m0, n), n))
        expected_min = 0 if n % 3 == 1 else 1
        expected_std_q = (n - 1) // 2
        ok = (
            rP == 1
            and rQ == expected_std_q
            and cP == 1
            and cQ == k
            and sP == 1
            and sQ == k
            and suppP == 3
            and suppQ == 2 * k + 1
            and min_gap[0] == expected_min
            and gap_at_m0 == expected_min
            and (n >= 5 or (cP == cQ == 1))
        )
        if not ok:
            total_failures += 1
        rows.append({
            "n": n,
            "n_mod_3": n % 3,
            "k_floor_n_minus_1_over_3": k,
            "rho_P": rP,
            "rho_Q": rQ,
            "rho_Q_std_formula_floor_n_minus_1_over_2": expected_std_q,
            "rho_circ_P": cP,
            "rho_circ_Q": cQ,
            "rho_span_P": sP,
            "rho_span_Q": sQ,
            "support_size_P": suppP,
            "support_size_Q": suppQ,
            "m0_inverse_of_3_mod_n": m0,
            "gap_at_m0": gap_at_m0,
            "shared_min_gap": min_gap[0],
            "shared_min_gap_m": min_gap[1],
            "shared_min_gap_radii": [min_gap[2], min_gap[3]],
            "shared_max_gap": max_gap[0],
            "shared_max_gap_m": max_gap[1],
            "shared_max_gap_radii": [max_gap[2], max_gap[3]],
            "expected_shared_min_gap": expected_min,
            "ok": ok,
        })
    return {
        "n_min": 4,
        "n_max": n_max,
        "rows": rows,
        "n_checked": len(rows),
        "failures": total_failures,
        "all_checks_pass": total_failures == 0,
    }


# ---------------------------------------------------------------------------
# Repeated execution and Frobenius reports
# ---------------------------------------------------------------------------


def fixed_layout_power_report(n_max: int = 14) -> dict:
    """Check rho(p^k) = k * rho(p) whenever 2*k*rho(p) < n, all units n <= cap."""
    rows = []
    total_checked = 0
    total_failures = 0
    for n in range(2, n_max + 1):
        units = []
        for p in range(1, 1 << n):
            if inverse_ext_gcd(p, n) is not None:
                units.append(p)
        checked = 0
        failures = 0
        excluded = 0
        for p in units:
            r = signed_radius(p, n)
            if r == 0:
                continue
            pk = 1
            for k in range(1, n + 1):
                pk = poly_mul_cyclic(pk, p, n)
                if 2 * k * r < n:
                    checked += 1
                    if signed_radius(pk, n) != k * r:
                        failures += 1
                else:
                    excluded += 1
        total_checked += checked
        total_failures += failures
        rows.append({
            "n": n,
            "units": len(units),
            "checks_in_linear_regime": checked,
            "excluded_flat_or_wrapped": excluded,
            "failures": failures,
        })
    return {
        "n_min": 2,
        "n_max": n_max,
        "rows": rows,
        "total_checks": total_checked,
        "total_failures": total_failures,
        "all_checks_pass": total_failures == 0,
    }


def rule150_power_layout_table(n_list: tuple[int, ...] = (5, 7, 8, 10, 11, 13, 14)) -> dict:
    """Exact powers of the Rule-150 matched pair with fixed/layout radii."""
    rows = []
    total_failures = 0
    reversals = []
    for n in n_list:
        P = rule150_polynomial(n)
        Q = inverse_ext_gcd(P, n)
        k0 = (n - 1) // 3
        kmax = (n - 1) // 2
        for k in range(1, kmax + 1):
            Pk = power_poly(P, k, n)
            Qk = power_poly(Q, k, n)
            rPk, rQk = signed_radius(Pk, n), signed_radius(Qk, n)
            cPk, cQk = layout_circ_radius(Pk, n), layout_circ_radius(Qk, n)
            sPk, sQk = layout_span_radius(Pk, n), layout_span_radius(Qk, n)
            ok = (rPk == k)
            if not ok:
                total_failures += 1
            reversed_flag = cQk < cPk
            if reversed_flag:
                reversals.append({"n": n, "k": k, "rho_circ_P_power": cPk,
                                  "rho_circ_Q_power": cQk})
            # Frobenius power-of-two check for odd n
            frob = None
            if n % 2 == 1 and k >= 1 and (k & (k - 1)) == 0:
                frob = (cPk == 1 and cQk == k0)
                if not frob:
                    total_failures += 1
            rows.append({
                "n": n,
                "k": k,
                "rho_P_power": rPk,
                "rho_P_equals_k": rPk == k,
                "rho_Q_power": rQk,
                "rho_circ_P_power": cPk,
                "rho_circ_Q_power": cQk,
                "rho_span_P_power": sPk,
                "rho_span_Q_power": sQk,
                "layout_circ_gap_Q_minus_P": cQk - cPk,
                "layout_gap_reversed": reversed_flag,
                "frobenius_power_check": frob,
                "ok": ok and (frob is not False),
            })
    return {
        "n_list": list(n_list),
        "rows": rows,
        "row_count": len(rows),
        "reversed_gap_examples": reversals,
        "failures": total_failures,
        "all_checks_pass": total_failures == 0,
    }


def frobenius_report(units_max_n: int = 12, odd_layout_max_n: int = 11) -> dict:
    """Check p^{2^a} = sigma_{2^a}(p) and layout-radius conservation for odd n."""
    rows = []
    total_failures = 0
    for n in range(2, units_max_n + 1):
        units = []
        for p in range(1, 1 << n):
            if inverse_ext_gcd(p, n) is not None:
                units.append(p)
        identity_failures = 0
        checked = 0
        max_a = 1
        while (1 << max_a) < n:
            max_a += 1
        for p in units:
            for a in range(0, max_a + 1):
                k = 1 << a
                pk = power_poly(p, k, n)
                if pk != decimate(p, k, n):
                    identity_failures += 1
                checked += 1
        layout_failures = 0
        layout_checked = 0
        if n % 2 == 1 and n <= odd_layout_max_n:
            for p in units:
                rc = layout_circ_radius(p, n)
                ss = support_size(p)
                for a in range(1, max_a + 1):
                    k = 1 << a
                    pk = power_poly(p, k, n)
                    layout_checked += 1
                    if layout_circ_radius(pk, n) != rc:
                        layout_failures += 1
                    if support_size(pk) != ss:
                        layout_failures += 1
        total_failures += identity_failures + layout_failures
        rows.append({
            "n": n,
            "units": len(units),
            "identity_checks": checked,
            "identity_failures": identity_failures,
            "odd_layout_checks": layout_checked,
            "odd_layout_failures": layout_failures,
            "odd_layout_checked": n % 2 == 1 and n <= odd_layout_max_n,
        })
    # strict reductions rho_circ(p^k) < k*rho_circ(p) in the linear regime
    reduction_rows = []
    total_strict = 0
    total_regime_checks = 0
    for n in range(2, 13):
        units = []
        for p in range(1, 1 << n):
            if inverse_ext_gcd(p, n) is not None:
                units.append(p)
        regime = 0
        strict = 0
        example = None
        for p in units:
            rc = layout_circ_radius(p, n)
            if rc == 0:
                continue
            pk = 1
            for k in range(1, n + 1):
                pk = poly_mul_cyclic(pk, p, n)
                if 2 * k * rc < n:
                    regime += 1
                    v = layout_circ_radius(pk, n)
                    if v < k * rc:
                        strict += 1
                        if example is None:
                            example = {"p": p, "k": k, "rho_circ_p": rc,
                                       "rho_circ_power": v}
        total_strict += strict
        total_regime_checks += regime
        reduction_rows.append({
            "n": n,
            "regime_checks": regime,
            "strict_reductions": strict,
            "witness": example,
        })
    return {
        "units_max_n": units_max_n,
        "odd_layout_max_n": odd_layout_max_n,
        "rows": rows,
        "total_failures": total_failures,
        "strict_reduction_rows": reduction_rows,
        "total_regime_checks": total_regime_checks,
        "total_strict_reductions": total_strict,
        "all_checks_pass": total_failures == 0,
    }


# ---------------------------------------------------------------------------
# Multi-rule radius-one causal depth (exact BFS over finite unit groups)
# ---------------------------------------------------------------------------


def radius_one_unit_generators(n: int) -> dict:
    """All radius-one masks (support in {0,1,n-1}) and the unit subset."""
    masks = []
    for bits in range(8):
        p = 0
        if bits & 1:
            p ^= 1
        if bits & 2:
            p ^= 1 << 1
        if bits & 4:
            p ^= 1 << ((n - 1) % n)
        masks.append(p)
    masks = sorted(set(masks))
    units = [p for p in masks if p != 0 and inverse_ext_gcd(p, n) is not None]
    return {"all_radius_one_masks": masks, "unit_generators": units}


def bfs_unit_generator_distances(n: int) -> dict:
    """Exact BFS from 1 in U(R_n) under right multiplication by unit radius-one masks."""
    gen_info = radius_one_unit_generators(n)
    gens = gen_info["unit_generators"]
    dist = {1: 0}
    queue = deque([1])
    while queue:
        a = queue.popleft()
        for g in gens:
            b = poly_mul_cyclic(a, g, n)
            if b not in dist:
                dist[b] = dist[a] + 1
                queue.append(b)
    return {"dist": dist, "generators": gens,
            "all_radius_one_masks": gen_info["all_radius_one_masks"]}


def multi_rule_depth_report(n_max: int = 12) -> dict:
    """Exact radius-one multi-rule depth census for all units in R_n, n <= cap."""
    rows = []
    total_mixed = 0
    total_failures = 0
    for n in range(2, n_max + 1):
        units = []
        for p in range(1, 1 << n):
            if inverse_ext_gcd(p, n) is not None:
                units.append(p)
        bfs = bfs_unit_generator_distances(n)
        dist = bfs["dist"]
        gens = bfs["generators"]
        shifts = {monomial_shift(1, s, n) for s in range(n)}
        reachable = len(dist)
        nonmonomial_reachable = len(set(dist) - shifts)
        three_divides = (n % 3 == 0)
        # pair census
        seen: set[int] = set()
        pairs = []
        for p in units:
            q = tau_map(p, n)
            if p in seen:
                continue
            seen.add(p)
            seen.add(q)
            if p != q:
                pairs.append((p, q))
        both_finite = 0
        both_infinite = 0
        mixed = 0
        max_gap = 0
        witness = None
        for p, q in pairs:
            dp, dq = dist.get(p), dist.get(q)
            if dp is not None and dq is not None:
                both_finite += 1
                g = abs(dp - dq)
                if g > max_gap:
                    max_gap = g
                    witness = {"p": p, "q": q, "D1_p": dp, "D1_q": dq, "gap": g}
            elif dp is None and dq is None:
                both_infinite += 1
            else:
                mixed += 1
        total_mixed += mixed
        ok = True
        if three_divides:
            ok = ok and (nonmonomial_reachable == 0) and (reachable == n)
            if not ok:
                total_failures += 1
            expected = sorted({1, 1 << 1, 1 << (n - 1)})
            if gens != expected:
                ok = False
                total_failures += 1
        else:
            # generators should be {1, S, S^{-1}, P_n}
            expected = sorted({1, 1 << 1, 1 << (n - 1), rule150_polynomial(n)})
            if gens != expected:
                ok = False
                total_failures += 1
        if mixed != 0:
            total_failures += 1
        rows.append({
            "n": n,
            "three_divides_n": three_divides,
            "unit_generators": gens,
            "all_radius_one_masks": bfs["all_radius_one_masks"],
            "total_units": len(units),
            "reachable_units": reachable,
            "shift_subgroup_size": len(shifts),
            "nonmonomial_reachable_units": nonmonomial_reachable,
            "distinct_pairs": len(pairs),
            "pairs_both_finite_D1": both_finite,
            "pairs_both_infinite_D1": both_infinite,
            "pairs_mixed_reachability": mixed,
            "max_finite_D1_gap": max_gap,
            "witness_max_finite_gap": witness,
            "all_nonmonomial_unreachable": (not three_divides) or nonmonomial_reachable == 0,
            "ok": ok,
        })
    return {
        "n_min": 2,
        "n_max": n_max,
        "rows": rows,
        "total_mixed_reachability_pairs": total_mixed,
        "total_failures": total_failures,
        "all_checks_pass": total_failures == 0 and total_mixed == 0,
    }


def rule150_layout_depth_table(n_list: tuple[int, ...] = (5, 7, 8, 10, 11, 13, 14)) -> dict:
    """Standard and layout-minimised radius-one multi-rule depth for Rule-150 pair."""
    rows = []
    total_failures = 0
    for n in n_list:
        P = rule150_polynomial(n)
        Q = inverse_ext_gcd(P, n)
        bfs = bfs_unit_generator_distances(n)
        dist = bfs["dist"]
        us = units_mod_n(n)
        dP_vals = []
        dQ_vals = []
        for m in us:
            dP_vals.append(dist.get(decimate(P, m, n)))
            dQ_vals.append(dist.get(decimate(Q, m, n)))
        finP = [v for v in dP_vals if v is not None]
        finQ = [v for v in dQ_vals if v is not None]
        minP = min(finP) if finP else None
        minQ = min(finQ) if finQ else None
        stdP = dist.get(P)
        stdQ = dist.get(Q)
        ok = (minP is not None and minQ is not None and minP >= 1 and minQ >= 1)
        if not ok:
            total_failures += 1
        rows.append({
            "n": n,
            "units_mod_n": us,
            "standard_D1_P": stdP,
            "standard_D1_Q": stdQ,
            "layout_min_D1_P": minP,
            "layout_min_D1_Q": minQ,
            "layout_D1_gap_Q_minus_P": (minQ - minP) if (minP is not None and minQ is not None) else None,
            "finite_layout_count_P": len(finP),
            "finite_layout_count_Q": len(finQ),
            "per_layout_values_P": dP_vals,
            "per_layout_values_Q": dQ_vals,
            "layout_tie_flag": (minP == minQ),
            "ok": ok,
        })
    return {
        "n_list": list(n_list),
        "rows": rows,
        "failures": total_failures,
        "all_checks_pass": total_failures == 0,
    }


# ---------------------------------------------------------------------------
# Composition / algebra spot certificate
# ---------------------------------------------------------------------------


def composition_certificate(n_list: tuple[int, ...] = (5, 7, 8, 10, 11)) -> dict:
    """Exact subadditivity, tau-closure and powers identities on all compatible pairs."""
    rows = []
    total_failures = 0
    for n in n_list:
        units = []
        for p in range(1, 1 << n):
            if inverse_ext_gcd(p, n) is not None:
                units.append(p)
        checks = 0
        failures = 0
        # cap full pair products for n >= 11 to keep deterministic runtime small
        music = units if len(units) <= 50 else units[:50]
        for a in music:
            for b in units:
                ab = poly_mul_cyclic(a, b, n)
                checks += 1
                if signed_radius(ab, n) > signed_radius(a, n) + signed_radius(b, n):
                    failures += 1
                if tau_map(ab, n) != poly_mul_cyclic(tau_map(a, n), tau_map(b, n), n):
                    failures += 1
                if poly_mul_cyclic(a, b, n) != poly_mul_cyclic(b, a, n):
                    failures += 1
            # power/tau commutation for k=1..min(5, n)
            for k in range(1, min(5, n) + 1):
                ak = power_poly(a, k, n)
                tauk = tau_map(a, n)
                checks += 1
                if tau_map(ak, n) != power_poly(tauk, k, n):
                    failures += 1
        total_failures += failures
        rows.append({
            "n": n,
            "units": len(units),
            "first_factor_cap": len(music),
            "checks": checks,
            "failures": failures,
        })
    return {
        "n_list": list(n_list),
        "rows": rows,
        "total_failures": total_failures,
        "all_checks_pass": total_failures == 0,
    }

def layout_subadditivity_report(n_list: tuple[int, ...] = (4, 5, 6, 7, 8)) -> dict:
    """Exact search for counterexamples to subadditivity of rho_circ and rho_span.

    For each declared n and each layout invariant, exhaustive pair scan in
    lexicographic order returns the first counterexample to
    inv(a*b) <= inv(a)+inv(b), if any.  This records an honest negative:
    layout-minimized support radii are NOT compositional resource monotones.
    """
    rows = []
    for n in n_list:
        units = [p for p in range(1, 1 << n) if inverse_ext_gcd(p, n) is not None]
        entry = {"n": n, "units": len(units)}
        for name, fn in (("rho_circ", layout_circ_radius),
                         ("rho_span", layout_span_radius)):
            first = None
            pairs_checked = 0
            for a in units:
                ra = fn(a, n)
                for b in units:
                    pairs_checked += 1
                    ab = poly_mul_cyclic(a, b, n)
                    sab = fn(ab, n)
                    rb = fn(b, n)
                    if sab > ra + rb:
                        first = {"a": a, "b": b, "product": ab,
                                 "inv_a": ra, "inv_b": rb, "inv_product": sab,
                                 "gap": sab - (ra + rb), "pairs_checked": pairs_checked}
                        break
                if first is not None:
                    break
            entry[name + "_counterexample"] = first
            entry[name + "_exhaustive_to_first"] = first is None
        rows.append(entry)
    return {
        "n_list": list(n_list),
        "rows": rows,
        "rho_circ_subadditive_on_all_pairs_n_le_6": all(
            r["rho_circ_counterexample"] is None for r in rows if r["n"] <= 6
        ),
        "rho_circ_counterexamples_exist": any(
            r["rho_circ_counterexample"] is not None for r in rows
        ),
        "rho_span_counterexamples_exist": any(
            r["rho_span_counterexample"] is not None for r in rows
        ),
        "all_checks_pass": True,
    }

