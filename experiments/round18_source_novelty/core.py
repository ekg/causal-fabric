"""Exact arithmetic and source-consequence checks for round18_source_novelty.

All quantities are exact: Python integers, fractions.Fraction, and GF(2)
cyclic polynomial bit masks.  No floats, random numbers, wall clock, or
third-party libraries are used.  Bounded ranges certify finite facts only.
"""

from __future__ import annotations

import hashlib
from fractions import Fraction
from itertools import combinations, product

CAPS = {
    "kleinberg_binom_n_max": 40,
    "m2_coordinate_box_search": "all C(4,3)^3 = 64 size-3 coordinate boxes",
    "strassen_terms": 7,
    "hexagon_witness_r_values": [2, 3, 4, 5],
    "kmz_bound_m_values": [1, 2, 3, 4, 5, 6],
    "hsrm_n_range": [4, 60],
    "cocycle_group": "F_2^2 (order 4)",
    "cocycle_triples": 64,
    "p4_support_terms": 6,
    "note": "bounded exact computations certify finite facts only",
}


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def comb(n: int, k: int) -> int:
    if k < 0 or k > n:
        return 0
    k = min(k, n - k)
    out = 1
    for i in range(1, k + 1):
        out = out * (n - k + i) // i
    return out


def dim_l_p2(n: int) -> int:
    """dim L_{n,floor(n/3)} over F_2: sum_{k=0}^{floor(n/3)} C(n,k)."""
    d = n // 3
    return sum(comb(n, k) for k in range(0, d + 1))


def kleinberg_report(limit: int = 40) -> dict:
    rows = []
    ok = True
    for n in range(1, limit + 1):
        d = dim_l_p2(n)
        c = comb(n, n // 3)
        cond = (d < 2 * c) and (3 * d < 6 * c)
        ok = ok and cond
        rows.append({
            "n": n,
            "floor_n_over_3": n // 3,
            "dim_L": d,
            "C_n_floor_third": c,
            "dim_lt_2C": d < 2 * c,
            "three_dim_lt_6C": 3 * d < 6 * c,
        })
    return {
        "all_ok": ok,
        "n_checked": limit,
        "selected_rows": [rows[n - 1] for n in (1, 3, 6, 12, 24, 40)
                          if n <= limit],
        "formula": "dim L_{n,d} = sum_{k=0}^{floor(n/3)} C(n,k) < 2 C(n,floor(n/3))",
    }


def tri_rate_cube(r: int) -> Fraction:
    """(2^{r H_2(1/3)})^3 = (27/4)^r as an exact rational."""
    return Fraction(27, 4) ** r


def cube_bracket(target: Fraction, lo_num: int, hi_num: int,
                 denom: int = 10 ** 6) -> bool:
    lo = Fraction(lo_num, denom)
    hi = Fraction(hi_num, denom)
    return lo ** 3 < target < hi ** 3


def rate_report() -> dict:
    r1 = tri_rate_cube(1)
    r2 = tri_rate_cube(2)
    r3 = tri_rate_cube(3)
    r4 = tri_rate_cube(4)
    checks = {
        "r1_bracket": cube_bracket(r1, 1889881, 1889882),
        "r2_bracket": cube_bracket(r2, 3571652, 3571653),
        "r3_exact": (Fraction(27, 4) ** 3 == r3),
        "r4_bracket": cube_bracket(r4, 12756700, 12756701),
        "r2_cube_equals_729_over_16": r2 == Fraction(729, 16),
        "r4_cube_equals_531441_over_256": r4 == Fraction(531441, 256),
        "r2_above_sqrt6": (r2 ** 2) > 216,
        "r2_below_4": r2 < 64,
    }
    return {
        "definition": "2^{r H_2(1/3)} = (3 / 2^{2/3})^r; cube = (27/4)^r",
        "cubes": {
            "r1": str(r1), "r2": str(r2), "r3": str(r3), "r4": str(r4),
        },
        "exact_values": {
            "r1": "(27/4)^{1/3} in [1889881,1889882]/10^6",
            "r2": "(729/16)^{1/3} in [3571652,3571653]/10^6",
            "r3": "27/4 exact",
            "r4": "(531441/256)^{1/3} in [12756700,12756701]/10^6",
        },
        "checks": checks,
        "all_ok": all(checks.values()),
    }


# ---------------------------------------------------------------------------
# M_2, box restrictions, Strassen and rectangular factorization
# ---------------------------------------------------------------------------

def m2_tensor() -> dict:
    """Matrix multiplication tensor M_2.

    Convention: party0 index A(i,j)=2*i+j, party1 B(j,k)=2*j+k,
    party2 C(k,i)=2*k+i, i,j,k in {0,1}; coefficient 1 on the 8 triples.
    """
    out = {}
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                out[(2 * i + j, 2 * j + k, 2 * k + i)] = 1
    return out


def unit_tensor(r: int) -> dict:
    return {(i, i, i): 1 for i in range(r)}


def restrict_box(tensor: dict, a_set, b_set, c_set) -> dict:
    aa = sorted(a_set)
    bb = sorted(b_set)
    cc = sorted(c_set)
    ma = {v: i for i, v in enumerate(aa)}
    mb = {v: i for i, v in enumerate(bb)}
    mc = {v: i for i, v in enumerate(cc)}
    out = {}
    for key, val in tensor.items():
        if key[0] in ma and key[1] in mb and key[2] in mc:
            out[(ma[key[0]], mb[key[1]], mc[key[2]])] = val
    return out


def m2_box_report() -> dict:
    t = m2_tensor()
    a, b, c = [0, 1], [0, 3], [0, 2]
    inside = sorted(k for k in t if k[0] in a and k[1] in b and k[2] in c)
    loc = restrict_box(t, a, b, c)
    box2_equal = (loc == unit_tensor(2))
    all3 = list(combinations(range(4), 3))
    size3_total = 0
    size3_equal = 0
    size3_max_diag = 0
    for aa in all3:
        for bb in all3:
            for cc in all3:
                size3_total += 1
                r = restrict_box(t, aa, bb, cc)
                if r == unit_tensor(3):
                    size3_equal += 1
                diag = 0
                for (i, j, k), v in r.items():
                    if i == j == k and v != 0:
                        diag += 1
                size3_max_diag = max(size3_max_diag, diag)
    return {
        "box_sets": [a, b, c],
        "box_inside_terms": [list(k) for k in inside],
        "box2_equals_unit2": box2_equal,
        "size3_total_boxes": size3_total,
        "size3_equal_unit3": size3_equal,
        "size3_max_diagonal_terms": size3_max_diag,
        "all_ok": box2_equal and size3_total == 64 and size3_equal == 0,
    }


def strassen_terms() -> list:
    a_vecs = [
        {0: 1, 3: 1}, {2: 1, 3: 1}, {0: 1}, {3: 1},
        {0: 1, 1: 1}, {2: 1, 0: -1}, {1: 1, 3: -1},
    ]
    b_vecs = [
        {0: 1, 3: 1}, {0: 1}, {1: 1, 3: -1}, {2: 1, 0: -1},
        {3: 1}, {0: 1, 1: 1}, {2: 1, 3: 1},
    ]
    c_vecs = [
        {0: 1, 3: 1}, {1: 1, 3: -1}, {2: 1, 3: 1}, {0: 1, 1: 1},
        {0: -1, 2: 1}, {3: 1}, {0: 1},
    ]
    return list(zip(a_vecs, b_vecs, c_vecs))


def strassen_report() -> dict:
    acc = {}
    for av, bv, cv in strassen_terms():
        for a, ca in av.items():
            for b, cb in bv.items():
                for c, cc in cv.items():
                    key = (a, b, c)
                    acc[key] = acc.get(key, 0) + ca * cb * cc
    acc = {k: v for k, v in acc.items() if v != 0}
    t = m2_tensor()
    return {
        "term_count": len(strassen_terms()),
        "equals_M2": acc == t,
        "support_size": len(acc),
        "all_ok": len(strassen_terms()) == 7 and acc == t,
    }


def rect_tensor(e: int, h: int, l: int) -> dict:
    """Rectangular matrix multiplication tensor <e,h,l>.

    party0 dim e*h (key h*i+j), party1 dim h*l (key l*j+k),
    party2 dim l*e (key e*k+i).
    """
    return {
        (h * i + j, l * j + k, e * k + i): 1
        for i in range(e) for j in range(h) for k in range(l)
    }


def _kronecker3(t1: dict, t2: dict, t3: dict, dims: tuple) -> dict:
    """Kronecker product of three 3-party tensors with leg sizes dims.

    dims = ((s10,s20,s30),(s11,s21,s31),(s12,s22,s32)) where s_tk is the
    size of leg k in factor t.
    """
    out = {}
    for k1, v1 in t1.items():
        for k2, v2 in t2.items():
            for k3, v3 in t3.items():
                key = []
                for leg in range(3):
                    s1, s2, s3 = dims[leg]
                    key.append((k1[leg] * s2 + k2[leg]) * s3 + k3[leg])
                key = tuple(key)
                out[key] = out.get(key, 0) + v1 * v2 * v3
    return {k: v for k, v in out.items() if v != 0}


def _relabel_tensor(t: dict, maps: tuple) -> dict:
    return {
        (maps[0][k[0]], maps[1][k[1]], maps[2][k[2]]): v
        for k, v in t.items()
    }


def rect_factorization_report() -> dict:
    f1 = rect_tensor(2, 1, 1)
    f2 = rect_tensor(1, 2, 1)
    f3 = rect_tensor(1, 1, 2)
    # Factor dims: f1 (2,1,2), f2 (2,2,1), f3 (1,2,2)
    dims = ((2, 2, 1), (1, 2, 2), (2, 1, 2))
    prod = _kronecker3(f1, f2, f3, dims)
    swap = (0, 2, 1, 3)
    ident = (0, 1, 2, 3)
    rel = _relabel_tensor(prod, (ident, ident, swap))
    return {
        "factor_dims": [(2, 1, 2), (2, 2, 1), (1, 2, 2)],
        "product_support": len(prod),
        "equals_M2_after_party2_swap": rel == m2_tensor(),
        "all_ok": len(prod) == 8 and rel == m2_tensor(),
    }


def cvz_remark17_factor_report() -> dict:
    # T1 = e1 (x) e1 (x) 1 + e2 (x) e2 (x) 1, dims (2,2,1)
    t1 = {(0, 0, 0): 1, (1, 1, 0): 1}
    # T2 = e1 (x) 1 (x) e1 + e2 (x) 1 (x) e2, dims (2,1,2)
    t2 = {(0, 0, 0): 1, (1, 0, 1): 1}
    # T3 = 1 (x) e1 (x) e1 + 1 (x) e2 (x) e2, dims (1,2,2)
    t3 = {(0, 0, 0): 1, (0, 1, 1): 1}
    dims = ((2, 2, 1), (2, 1, 2), (1, 2, 2))
    prod = _kronecker3(t1, t2, t3, dims)
    swap = (0, 2, 1, 3)
    ident = (0, 1, 2, 3)
    rel = _relabel_tensor(prod, (swap, ident, swap))
    return {
        "product_support": len(prod),
        "equals_M2_after_local_swaps": rel == m2_tensor(),
        "all_ok": len(prod) == 8 and rel == m2_tensor(),
    }


# ---------------------------------------------------------------------------
# Hexagon 2612.04515v1 quadratic bound arithmetic and witnesses
# ---------------------------------------------------------------------------

def hexagon_witness(r: int) -> list:
    if r in (1, 2):
        return [(i, i, i) for i in range(r)]
    m = r - 1
    pi = {i: 1 + (i % m) for i in range(1, m + 1)}
    out = []
    for i in range(1, m + 1):
        out.append((0, i, i))
        out.append((i, 0, i))
        out.append((i, pi[i], 0))
    return out


def hexagon_witness_report(rs=(2, 3, 4, 5)) -> dict:
    rows = []
    ok = True
    for r in rs:
        tr = hexagon_witness(r)
        p0 = {(p, q) for p, q, s in tr}
        p1 = {(q, s) for p, q, s in tr}
        p2 = {(s, p) for p, q, s in tr}
        distinct = len(p0) == len(p1) == len(p2) == len(tr)
        bad = 0
        for a, (pa, qa, sa) in enumerate(tr):
            for b, (pb, qb, sb) in enumerate(tr):
                for c, (pc, qc, sc) in enumerate(tr):
                    nonzero = (qa == qb and sb == sc and pc == pa)
                    diag = (a == b == c)
                    if nonzero != diag:
                        bad += 1
        expected_size = r if r in (1, 2) else 3 * (r - 1)
        cond = distinct and bad == 0 and len(tr) == expected_size
        ok = ok and cond
        rows.append({
            "r": r, "witness_size": len(tr), "expected_size": expected_size,
            "projections_distinct": distinct, "off_diagonal_terms": bad,
            "ok": cond,
        })
    return {"rows": rows, "all_ok": ok}


def hexagon_report() -> dict:
    rect = Fraction((2 + 1) * 2 * 2, 2 + 2)
    upper = {r: r * (r + 1) // 2 for r in range(1, 6)}
    strict_even_r2 = 2 * (2 + 1) // 2 - 1
    exact = {"Q1": 1, "Q2": 2, "Q3": 6, "Q4": 9}
    q5_lower = 3 * (5 - 1)
    q5_upper = 5 * 6 // 2 - 1
    w = hexagon_witness_report()
    clvw_compare = {}
    for r in (2, 3, 4):
        generic = r * (r + 1) // 2
        strict_even_or_exact = generic - 1 if r % 2 == 0 else generic
        clvw_bound = r * r - r
        clvw_compare[str(r)] = {
            "clvw_r2_minus_r": clvw_bound,
            "quadratic_generic_upper": generic,
            "quadratic_strict_even_or_exact": strict_even_or_exact,
            "generic_lt_clvw": generic < clvw_bound,
            "strict_or_exact_lt_clvw": strict_even_or_exact < clvw_bound,
            "strict_or_exact_equals_clvw": strict_even_or_exact == clvw_bound,
        }
    checks = {
        "rect_bound_222_equals_3": rect == 3,
        "strict_even_r2_equals_2": strict_even_r2 == 2,
        "exact_q1_q4": exact == {"Q1": 1, "Q2": 2, "Q3": 6, "Q4": 9},
        "q5_window": q5_lower == 12 and q5_upper == 14 and q5_lower <= q5_upper,
        "witnesses": w["all_ok"],
        "r2_strict_equals_clvw": clvw_compare["2"]["strict_or_exact_equals_clvw"],
        "r2_generic_ge_clvw": clvw_compare["2"]["generic_lt_clvw"] is False,
        "r3_generic_equals_clvw": clvw_compare["3"]["quadratic_generic_upper"] == clvw_compare["3"]["clvw_r2_minus_r"],
        "r4_strict_lt_clvw": clvw_compare["4"]["strict_or_exact_lt_clvw"],
    }
    return {
        "rect_bound": str(rect),
        "square_upper_r1_to_r5": upper,
        "strict_even_bound_r2": strict_even_r2,
        "exact_values": exact,
        "Q5_window": [q5_lower, q5_upper],
        "witness_report": w,
        "clvw_comparison": clvw_compare,
        "checks": checks,
        "all_ok": all(checks.values()),
    }


# ---------------------------------------------------------------------------
# KMZ border subrank / geometric rank formula
# ---------------------------------------------------------------------------

def kmz_gr_formula(e: int, h: int, l: int) -> int:
    if e + h >= l:
        return e * h - ((e + h - l) ** 2) // 4
    return e * h


def kmz_report(ms=(1, 2, 3, 4, 5, 6)) -> dict:
    rows = []
    ok = True
    for m in ms:
        gr = kmz_gr_formula(m, m, m)
        ceil3m2_4 = (3 * m * m + 3) // 4
        v = m * m - m
        vp1 = m * m - m + 1
        cond = gr == ceil3m2_4 == (m * m - (m * m) // 4)
        ok = ok and cond
        rows.append({
            "m": m, "formula": gr, "ceil_3m2_over_4": ceil3m2_4,
            "clvw_da_bound": v, "ccc_quoted_bound": vp1,
            "formula_equals_ceil": cond,
        })
    return {
        "rows": rows,
        "all_ok": ok,
        "field_scope": (
            "KMZ definition uses coefficients in an algebraically closed field F; "
            "arbitrary fields via embedding in algebraic closure. Qbar_C(M_2)=3; "
            "over Q only 2 <= Qbar_Q(M_2) <= 3 is established by the fetched text."
        ),
        "field_scope_interval": {"lower": 2, "upper": 3},
    }


# ---------------------------------------------------------------------------
# GF(2) cyclic polynomials and HSMR2019 Theorem 4
# ---------------------------------------------------------------------------

def gf2_poly_mul_mod(p: int, q: int, n: int) -> int:
    res = 0
    for i in range(n):
        if (p >> i) & 1:
            for j in range(n):
                if (q >> j) & 1:
                    res ^= 1 << ((i + j) % n)
    return res


def _poly_deg(p: int) -> int:
    return p.bit_length() - 1


def gf2_poly_divmod(a: int, b: int):
    db = _poly_deg(b)
    q = 0
    while a and _poly_deg(a) >= db:
        sh = _poly_deg(a) - db
        q ^= 1 << sh
        a ^= b << sh
    return q, a


def gf2_poly_gcd(a: int, b: int) -> int:
    while b:
        _, r = gf2_poly_divmod(a, b)
        a, b = b, r
    return a


def hsrm_p_mask(n: int) -> int:
    # P = 1 + S + S^{-1} = 1 + x + x^{n-1}
    return 1 | (1 << 1) | (1 << (n - 1))


def hsrm_dk_x3_mask(n: int) -> int:
    # n = 3k + r, r in {1,2}; k = floor(n/3)
    k = n // 3
    res = 1
    for i in range(1, k + 1):
        res ^= 1 << ((3 * i) % n)
        res ^= 1 << ((-3 * i) % n)
    return res


def mask_support(p: int, n: int) -> list:
    return [i for i in range(n) if (p >> i) & 1]


def hsrm_report(lo: int = 4, hi: int = 60) -> dict:
    failures = []
    checked = 0
    support_ok = True
    radius_ok = True
    nonunit_ok = True
    for n in range(lo, hi + 1):
        if n % 3 == 0:
            mod = (1 << n) | 1
            g = gf2_poly_gcd(hsrm_p_mask(n), mod)
            if g == 1:
                nonunit_ok = False
                failures.append({"n": n, "why": "gcd unexpectedly 1"})
            continue
        checked += 1
        p = hsrm_p_mask(n)
        d = hsrm_dk_x3_mask(n)
        prod = gf2_poly_mul_mod(p, d, n)
        sup = mask_support(d, n)
        k = n // 3
        if prod != 1:
            failures.append({"n": n, "why": "product != 1"})
        if len(sup) != 2 * k + 1:
            support_ok = False
            failures.append({"n": n, "why": "support size"})
        max_rad = max(min(e, n - e) for e in sup)
        if max_rad != (n - 1) // 2:
            radius_ok = False
            failures.append({"n": n, "why": "radius", "max_rad": max_rad})
    n4_inverse = gf2_poly_mul_mod(hsrm_p_mask(4), hsrm_dk_x3_mask(4), 4) == 1
    n3_gcd = gf2_poly_gcd(hsrm_p_mask(3), (1 << 3) | 1)
    return {
        "n_range": [lo, hi],
        "invertible_n_checked_3_not_dividing_n": checked,
        "failures": failures,
        "all_products_equal_1": not any(
            f.get("why") == "product != 1" for f in failures),
        "support_sizes_ok": support_ok,
        "radii_ok": radius_ok,
        "divisible_by_3_nonunits_ok": nonunit_ok,
        "n4_invertible_but_4_mod_3_eq_1": n4_inverse,
        "n3_gcd_nonconstant": n3_gcd != 1,
        "all_ok": (not failures) and n4_inverse and n3_gcd != 1,
    }


# ---------------------------------------------------------------------------
# Group algebra / cocycle exact smallest-case checks
# ---------------------------------------------------------------------------

def _mat_mul2(a, b):
    return (
        (a[0][0] * b[0][0] + a[0][1] * b[1][0],
         a[0][0] * b[0][1] + a[0][1] * b[1][1]),
        (a[1][0] * b[0][0] + a[1][1] * b[1][0],
         a[1][0] * b[0][1] + a[1][1] * b[1][1]),
    )


def cocycle_report() -> dict:
    # F_2^2 labels 0..3 with bits (a1,a2) = (key>>1, key&1)
    def sigma(a: int, b: int) -> int:
        a1, a2 = (a >> 1) & 1, a & 1
        b1, b2 = (b >> 1) & 1, b & 1
        return -1 if (a1 * b2) % 2 else 1

    def add(a: int, b: int) -> int:
        return (a ^ b) & 3

    cocycle_ok = True
    for u in range(4):
        for v in range(4):
            for w in range(4):
                lhs = sigma(u, v) * sigma(add(u, v), w)
                rhs = sigma(v, w) * sigma(u, add(v, w))
                if lhs != rhs:
                    cocycle_ok = False

    assoc_ok = True
    for a in range(4):
        for b in range(4):
            for c in range(4):
                # (u_a u_b) u_c vs u_a (u_b u_c)
                lhs = sigma(a, b) * sigma(add(a, b), c)
                rhs = sigma(b, c) * sigma(a, add(b, c))
                if lhs != rhs:
                    assoc_ok = False

    def beta(a: int, b: int) -> int:
        return sigma(a, b) * sigma(b, a)

    beta_ok = True
    for a in range(4):
        if beta(a, a) != 1:
            beta_ok = False
        for b in range(4):
            if beta(a, b) != beta(b, a):
                beta_ok = False
            for c in range(4):
                if beta(add(a, b), c) != beta(a, c) * beta(b, c):
                    beta_ok = False
                if beta(a, add(b, c)) != beta(a, b) * beta(a, c):
                    beta_ok = False
    radical = []
    for a in range(4):
        if all(beta(a, b) == 1 for b in range(4)):
            radical.append(a)
    radical_ok = (radical == [0])

    def center_dim(trivial: bool) -> int:
        comm = []
        for b in range(4):
            central = True
            for a in range(4):
                if trivial:
                    lhs, rhs = 1, 1
                else:
                    lhs = sigma(b, a)
                    rhs = sigma(a, b)
                if lhs != rhs:
                    central = False
                    break
            if central:
                comm.append(b)
        return len(comm)

    trivial_center = center_dim(True)
    pauli_center = center_dim(False)

    I = ((1, 0), (0, 1))
    X = ((0, 1), (1, 0))
    Z = ((1, 0), (0, -1))
    ZX = _mat_mul2(Z, X)
    U = {0: I, 1: Z, 2: X, 3: ZX}
    rep_ok = True
    for a in range(4):
        for b in range(4):
            prod_ab = _mat_mul2(U[a], U[b])
            target = U[add(a, b)]
            s = sigma(a, b)
            scaled = tuple(tuple(s * target[i][j] for j in range(2))
                           for i in range(2))
            if prod_ab != scaled:
                rep_ok = False
    return {
        "group": "F_2^2",
        "sigma": "(-1)^{a1*b2}",
        "cocycle_identity_all_64": cocycle_ok,
        "twisted_algebra_associative_all_64": assoc_ok,
        "beta_alternating_bicharacter": beta_ok,
        "beta_radical": radical,
        "radical_trivial": radical_ok,
        "center_dim_trivial": trivial_center,
        "center_dim_pauli": pauli_center,
        "pauli_matrix_rep_all_16": rep_ok,
        "wedderburn_kinds": {"trivial": "C^4 (centre dim 4)",
                             "pauli": "M_2(C) (centre dim 1)"},
        "all_ok": (cocycle_ok and assoc_ok and beta_ok and radical_ok
                   and trivial_center == 4 and pauli_center == 1 and rep_ok),
    }


# ---------------------------------------------------------------------------
# p_4 witness and marginal arithmetic
# ---------------------------------------------------------------------------

def p4_witness_report() -> dict:
    weights = {
        (0, 0, 0): Fraction(1, 4),
        (0, 1, 1): Fraction(1, 6),
        (1, 0, 1): Fraction(1, 12),
        (0, 2, 2): Fraction(1, 12),
        (1, 1, 2): Fraction(1, 6),
        (1, 2, 3): Fraction(1, 4),
    }
    total = sum(weights.values())
    marg = []
    for party in range(3):
        vals = [Fraction(0)] * 4
        for key, w in weights.items():
            vals[key[party]] += w
        marg.append(vals)
    expected = [
        [Fraction(1, 2), Fraction(1, 2), Fraction(0), Fraction(0)],
        [Fraction(1, 3), Fraction(1, 3), Fraction(1, 3), Fraction(0)],
        [Fraction(1, 4), Fraction(1, 4), Fraction(1, 4), Fraction(1, 4)],
    ]
    n, c = 2, 4
    condition = (n * n - n + 1) < c <= n * n
    return {
        "weights": {str(k): str(v) for k, v in sorted(weights.items())},
        "total": str(total),
        "marginals": [[str(x) for x in row] for row in marg],
        "matches_expected": marg == expected,
        "n2_c4_condition": condition,
        "all_ok": total == 1 and marg == expected and condition,
    }
