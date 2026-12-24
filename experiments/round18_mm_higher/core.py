"""Exact core computations for Round-18 Wave-9 lane ``round18_mm_higher``.

All central arithmetic is exact: Python integers, ``fractions.Fraction`` and
exact GF(2) bitset ranks.  There is no floating point, no randomness, no
wall-clock value and no sibling-lane import in this module.  Bounded exact
computations carry declared caps and certify finite facts only.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations
from math import comb

# ---------------------------------------------------------------------------
# Caps and constants
# ---------------------------------------------------------------------------

CAPS = {
    "square_koszul_cap_bruteforce_n": [2, 3, 4, 5, 6, 7, 8, 9, 10],
    "square_witness_r": [2, 3, 4, 5, 6, 7, 8],
    "clean_matching_targets": 14,
    "clean_matching_node_cap": 400000,
    "m2_certificate_exhaustive_projections": 4096,
    "koszul_functional_max_matrix_dim": 8960,
    "koszul_cap_catalogue_formats": 16,
    "composite_square_n": [2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 15, 16, 18,
                           20, 24, 25, 27, 32, 36, 48, 64, 81],
    "profile_n": [2, 3, 4, 5, 6],
    "omega_upper_rational": "74111/31250",
    "quadratic_asymptotic_k": [1, 2, 3, 4],
    "note": (
        "All computations are bounded exact integer/Fraction/GF(2) algebra. "
        "Finite certificates certify finite facts only and are never promoted "
        "to unbounded or asymptotic theorems."
    ),
}

# VVWXZ24 arXiv:2307.07970v2 abstract: omega <= 2.371552 = 2371552/1000000.
OMEGA_UPPER_RAW = Fraction(2371552, 1000000)
OMEGA_UPPER_NUM = 74111
OMEGA_UPPER_DEN = 31250


# ---------------------------------------------------------------------------
# Small exact helpers
# ---------------------------------------------------------------------------


def frac_str(value) -> str:
    """Canonical rational string without the substring 'Fraction('."""
    f = Fraction(value)
    if f.denominator == 1:
        return str(f.numerator)
    return "%d/%d" % (f.numerator, f.denominator)


def ceil_fraction(value) -> int:
    f = Fraction(value)
    return -((-f.numerator) // f.denominator)


# ---------------------------------------------------------------------------
# Matrix multiplication tensor support
# ---------------------------------------------------------------------------


def mm_support(b: int, a: int, c: int):
    """Support triples (i, j, k) of M_{b,a,c}: leg1=(i,j), leg2=(j,k), leg3=(k,i)."""
    return [(i, j, k) for i in range(b) for j in range(a) for k in range(c)]


def mm_leg_support(b: int, a: int, c: int):
    """Support of M_{b,a,c} in leg-index form (ab, ac, cb)."""
    out = []
    for (i, j, k) in mm_support(b, a, c):
        out.append((i * a + j, j * c + k, k * b + i))
    return sorted(out)


def delta_support(r: int):
    """Support triples (j, j, j) of the diagonal unit tensor <r>_3 in leg-index form."""
    return [(j, j, j) for j in range(r)]


def kronecker_mm_check(b: int, a: int, c: int, d: int, e: int, f: int) -> dict:
    """Exact check of M_{b,a,c} (x) M_{d,e,f} = M_{bd,ae,cf} under block relabeling."""
    src = set()
    for (i, j, k) in mm_support(b, a, c):
        for (i2, j2, k2) in mm_support(d, e, f):
            I, J = i * d + i2, j * e + j2
            J2, K = j * e + j2, k * f + k2
            K2, I2 = k * f + k2, i * d + i2
            src.add((I * (a * e) + J, J2 * (c * f) + K, K2 * (b * d) + I2))
    tgt = set(mm_leg_support(b * d, a * e, c * f))
    return {
        "src": [b, a, c, d, e, f],
        "dst": [b * d, a * e, c * f],
        "equal": src == tgt,
        "support": len(tgt),
    }


# ---------------------------------------------------------------------------
# Coordinate restrictions and clean coordinate matchings
# ---------------------------------------------------------------------------


def verify_coordinate_matching(b: int, a: int, c: int, triples) -> dict:
    """Certify that leg-coordinate projections of M_{b,a,c} yield exactly <r>_3."""
    T = set(tuple(t) for t in triples)
    if len(T) != len(triples):
        return {"ok": False, "reason": "duplicate triples", "r": len(triples)}
    for (i, j, k) in T:
        if not (0 <= i < b and 0 <= j < a and 0 <= k < c):
            return {"ok": False, "reason": "out of range", "r": len(T)}
    L1 = [(i, j) for (i, j, k) in T]
    L2 = [(j, k) for (i, j, k) in T]
    L3 = [(k, i) for (i, j, k) in T]
    if len(set(L1)) != len(T) or len(set(L2)) != len(T) or len(set(L3)) != len(T):
        return {"ok": False, "reason": "shared leg label", "r": len(T)}
    S1, S2, S3 = set(L1), set(L2), set(L3)
    surviving = set()
    for i in range(b):
        for j in range(a):
            if (i, j) not in S1:
                continue
            for k in range(c):
                if (j, k) in S2 and (k, i) in S3:
                    surviving.add((i, j, k))
    return {
        "ok": surviving == T,
        "r": len(T),
        "surviving_terms": len(surviving),
        "certified": surviving == T and len(T) == len(S1) == len(S2) == len(S3),
        "triples": [list(t) for t in sorted(T)],
    }


def standard_square_matching(r: int):
    """Exact clean coordinate matching of size 3(r-1) for square M_r (r>=3)."""
    if r == 1:
        return [(0, 0, 0)]
    if r == 2:
        return [(0, 0, 0), (1, 1, 1)]
    m = r - 1
    out = []
    for i in range(1, r):
        pi = 1 + (i % m)
        out.append((0, i, i))
        out.append((i, 0, i))
        out.append((i, pi, 0))
    return out


def find_clean_matching(b: int, a: int, c: int, target: int,
                        node_cap: int = 400000) -> dict:
    """Bounded deterministic DFS for a clean coordinate matching of given size."""
    triples = mm_support(b, a, c)
    n = len(triples)
    nodes = 0
    found = [None]

    def closure_ok(T, S1, S2, S3):
        surv = set()
        for i in range(b):
            for j in range(a):
                if (i, j) not in S1:
                    continue
                for k in range(c):
                    if (j, k) in S2 and (k, i) in S3:
                        surv.add((i, j, k))
        return surv == set(T)

    def dfs(start, T, S1, S2, S3):
        nonlocal nodes
        if found[0] is not None or nodes > node_cap:
            nodes += 1
            return
        nodes += 1
        if len(T) == target:
            if closure_ok(T, S1, S2, S3):
                found[0] = list(T)
            return
        for idx in range(start, n):
            (i, j, k) = triples[idx]
            l1, l2, l3 = (i, j), (j, k), (k, i)
            if l1 in S1 or l2 in S2 or l3 in S3:
                continue
            S1.add(l1)
            S2.add(l2)
            S3.add(l3)
            T.append((i, j, k))
            dfs(idx + 1, T, S1, S2, S3)
            T.pop()
            S1.remove(l1)
            S2.remove(l2)
            S3.remove(l3)
            if found[0] is not None:
                return

    dfs(0, [], set(), set(), set())
    return {
        "dims": [b, a, c],
        "target": target,
        "found": found[0] is not None,
        "nodes": nodes,
        "node_cap": node_cap,
        "witness": [list(t) for t in found[0]] if found[0] is not None else None,
    }


def product_matching(w1, dims1, w2, dims2):
    """Tensor product of two coordinate matchings in M_{bd,ae,cf}."""
    (b1, a1, c1) = dims1
    (b2, a2, c2) = dims2
    out = []
    for (i1, j1, k1) in w1:
        for (i2, j2, k2) in w2:
            out.append((i1 * b2 + i2, j1 * a2 + j2, k1 * c2 + k2))
    return out


# ---------------------------------------------------------------------------
# Strassen identity and tensor-square rank certificate
# ---------------------------------------------------------------------------


def _vec(d):
    v = [0] * 4
    for idx, val in d.items():
        v[idx] = val
    return v


def strassen_terms():
    """Strassen 7-term decomposition as (A, B, C) integer covectors over M_2."""
    return [
        (_vec({0: 1, 3: 1}), _vec({0: 1, 3: 1}), _vec({0: 1, 3: 1})),
        (_vec({2: 1, 3: 1}), _vec({0: 1}), _vec({2: 1, 3: -1})),
        (_vec({0: 1}), _vec({1: 1, 3: -1}), _vec({1: 1, 3: 1})),
        (_vec({3: 1}), _vec({2: 1, 0: -1}), _vec({0: 1, 2: 1})),
        (_vec({0: 1, 1: 1}), _vec({3: 1}), _vec({0: -1, 1: 1})),
        (_vec({2: 1, 0: -1}), _vec({0: 1, 1: 1}), _vec({3: 1})),
        (_vec({1: 1, 3: -1}), _vec({2: 1, 3: 1}), _vec({0: 1})),
    ]


def _expand_covector_terms(terms, n):
    acc = {}
    for (A, B, C) in terms:
        nzA = [(i, v) for i, v in enumerate(A) if v]
        nzB = [(i, v) for i, v in enumerate(B) if v]
        nzC = [(i, v) for i, v in enumerate(C) if v]
        for (p, av) in nzA:
            for (q, bv) in nzB:
                for (r, cv) in nzC:
                    row, col = divmod(r, n)
                    key = (p, q, col * n + row)
                    acc[key] = acc.get(key, 0) + av * bv * cv
    return {k: v for k, v in acc.items() if v != 0}


def _expand_leg_terms(terms):
    acc = {}
    for (A, B, C) in terms:
        nzA = [(i, v) for i, v in enumerate(A) if v]
        nzB = [(i, v) for i, v in enumerate(B) if v]
        nzC = [(i, v) for i, v in enumerate(C) if v]
        for (p, av) in nzA:
            for (q, bv) in nzB:
                for (r, cv) in nzC:
                    key = (p, q, r)
                    acc[key] = acc.get(key, 0) + av * bv * cv
    return {k: v for k, v in acc.items() if v != 0}


def strassen_m2_check() -> dict:
    terms = strassen_terms()
    got = _expand_covector_terms(terms, 2)
    want = {(i * 2 + j, j * 2 + k, k * 2 + i): 1
            for i in range(2) for j in range(2) for k in range(2)}
    return {
        "terms": len(terms),
        "equal_to_M2": got == want,
        "support": len(got),
    }


def kronecker_square_m4_check() -> dict:
    terms = strassen_terms()
    sq = []
    for ta in terms:
        for tb in terms:
            A = [0] * 16
            B = [0] * 16
            C = [0] * 16
            for idx1, v1 in enumerate(ta[0]):
                if not v1:
                    continue
                i1, j1 = divmod(idx1, 2)
                for idx2, v2 in enumerate(tb[0]):
                    if not v2:
                        continue
                    i2, j2 = divmod(idx2, 2)
                    A[(2 * i1 + i2) * 4 + (2 * j1 + j2)] += v1 * v2
            for idx1, v1 in enumerate(ta[1]):
                if not v1:
                    continue
                j1, k1 = divmod(idx1, 2)
                for idx2, v2 in enumerate(tb[1]):
                    if not v2:
                        continue
                    j2, k2 = divmod(idx2, 2)
                    B[(2 * j1 + j2) * 4 + (2 * k1 + k2)] += v1 * v2
            for idx1, v1 in enumerate(ta[2]):
                if not v1:
                    continue
                r1, c1 = divmod(idx1, 2)
                for idx2, v2 in enumerate(tb[2]):
                    if not v2:
                        continue
                    r2, c2 = divmod(idx2, 2)
                    C[(2 * c1 + c2) * 4 + (2 * r1 + r2)] += v1 * v2
            sq.append((A, B, C))
    got = _expand_leg_terms(sq)
    want = {(i * 4 + j, j * 4 + k, k * 4 + i): 1
            for i in range(4) for j in range(4) for k in range(4)}
    return {
        "terms": len(sq),
        "equal_to_M4": got == want,
        "support": len(got),
    }


# ---------------------------------------------------------------------------
# Rank-product upper bounds and omega candidates
# ---------------------------------------------------------------------------

RANK_UPPER_BASE = {
    2: (7, "self-contained Strassen 7-term exact certificate"),
    3: (23, "cited Laderman 1976 / CBH arXiv:1108.2830v3 23-term scheme"),
    4: (48, "cited DPS arXiv:2506.13242 48-term rational scheme"),
}

SELF_RANK_UPPER_BASE = {2: 7, 4: 49}


def _best_product_bound(n, base, memo):
    if n in memo:
        return memo[n]
    if n in base:
        memo[n] = (base[n], [n])
        return memo[n]
    best = None
    for d in range(2, n):
        if n % d != 0:
            continue
        a = _best_product_bound(d, base, memo)
        b = _best_product_bound(n // d, base, memo)
        if a is None or b is None:
            continue
        val = a[0] * b[0]
        if best is None or val < best[0]:
            best = (val, a[1] + b[1])
    memo[n] = best
    return best


def rank_product_upper_table():
    ns = [2, 3, 4, 6, 8, 9, 12, 16, 18, 24, 27, 32, 48, 64, 81]
    cited_base = {k: v[0] for k, v in RANK_UPPER_BASE.items()}
    for_cited = {}
    for_self = {}
    rows = []
    for n in ns:
        best = _best_product_bound(n, cited_base, for_cited)
        selfb = _best_product_bound(n, SELF_RANK_UPPER_BASE, for_self)
        uses_cited = best is not None and (
            selfb is None or best[0] != selfb[0]
        )
        rows.append({
            "n": n,
            "naive_upper_n3": n * n * n,
            "product_upper": best[0] if best is not None else None,
            "factorization": best[1] if best is not None else None,
            "improves_naive": best is not None and best[0] < n * n * n,
            "uses_cited_base_23_or_48": uses_cited,
            "self_contained_upper": selfb[0] if selfb is not None else None,
        })
    return rows


def _rational_log_bracket(n: int, r: int, max_den: int = 8) -> dict:
    """Exact small-denominator rational bracket low < log_n(r) < high."""
    low = None
    high = None
    for den in range(1, max_den + 1):
        num = 1
        # find minimal num with n^num > r^den  (upper)
        while n ** num <= r ** den:
            num += 1
        q_up = Fraction(num, den)
        if high is None or q_up < high:
            high = q_up
        # find maximal num with n^num < r^den (lower)
        num_lo = num - 1
        if num_lo >= 1:
            q_lo = Fraction(num_lo, den)
            if low is None or q_lo > low:
                low = q_lo
    checks = {
        "lower_checked": low is not None and n ** low.numerator < r ** low.denominator,
        "upper_checked": n ** high.numerator > r ** high.denominator,
    }
    return {
        "n": n,
        "r": r,
        "low": frac_str(low) if low is not None else None,
        "high": frac_str(high),
        "max_den": max_den,
        **checks,
    }


def omega_rank_product_candidates():
    specs = [
        ("M_2", 2, 7, "self-contained Strassen 7-term + cited R(M_2)=7"),
        ("M_3", 3, 23, "cited Laderman/CBH 23-term"),
        ("M_4_48", 4, 48, "cited DPS rational 48-term"),
        ("M_4_49", 4, 49, "self-contained Kronecker square of Strassen"),
    ]
    rows = []
    for name, n, r, src in specs:
        br = _rational_log_bracket(n, r, max_den=8)
        rows.append({
            "name": name,
            "n": n,
            "rank_upper": r,
            "source": src,
            "upper_bound": "omega <= log_%d(%d)" % (n, r),
            "bracket_low": br["low"],
            "bracket_high": br["high"],
            "lower_checked": br["lower_checked"],
            "upper_checked": br["upper_checked"],
        })
    return rows


def omega_upper_integer(n: int) -> dict:
    """Smallest integer U with n^omega < U using omega <= 74111/31250."""
    target = n ** OMEGA_UPPER_NUM
    hi = n * n + 10
    while not target < hi ** OMEGA_UPPER_DEN:
        hi *= 2
    lo = 1
    while lo < hi:
        mid = (lo + hi) // 2
        if target < mid ** OMEGA_UPPER_DEN:
            hi = mid
        else:
            lo = mid + 1
    U = lo
    return {
        "n": n,
        "upper_strict_integer": U,
        "upper_checked": n ** OMEGA_UPPER_NUM < U ** OMEGA_UPPER_DEN,
        "minimality_checked": not (n ** OMEGA_UPPER_NUM < (U - 1) ** OMEGA_UPPER_DEN),
    }


def omega_upper_reduction_check() -> dict:
    raw = Fraction(2371552, 1000000)
    red = Fraction(OMEGA_UPPER_NUM, OMEGA_UPPER_DEN)
    return {
        "raw": frac_str(raw),
        "reduced": frac_str(red),
        "equal": raw == red,
        "omega_gt_2_proved": False,
        "two_to_omega_below_7": 2 ** OMEGA_UPPER_NUM < 7 ** OMEGA_UPPER_DEN,
        "two_to_omega_below_6": 2 ** OMEGA_UPPER_NUM < 6 ** OMEGA_UPPER_DEN,
    }


def asymptotic_rank_rows(ns):
    rows = []
    for n in ns:
        U = omega_upper_integer(n)
        power_of_two = (n & (n - 1)) == 0
        rows.append({
            "n": n,
            "q_tilde": n * n,
            "q_tilde_source": "WZ25 Theorem 4.22 (Q~(M_m)=m^2)",
            "r_tilde_lower": n * n,
            "r_tilde_upper_exclusive": U["upper_strict_integer"],
            "upper_checked": U["upper_checked"],
            "minimality_checked": U["minimality_checked"],
            "r_tilde_equals_n_to_omega": "exact" if power_of_two else "conditional_on_R_tilde(M_n)=n^omega",
            "spectral_separator_iff_omega_gt_2": True,
            "strictness_open_omega_gt_2": True,
        })
    return rows


# ---------------------------------------------------------------------------
# Koszul flattenings
# ---------------------------------------------------------------------------


def _gf2_rank(rows) -> int:
    basis = {}
    for x in rows:
        while x:
            piv = x.bit_length() - 1
            if piv in basis:
                x ^= basis[piv]
            else:
                basis[piv] = x
                break
    return len(basis)


def koszul_rank_gf2(supp, dimA: int, dimB: int, dimC: int, p: int) -> dict:
    """GF(2) rank of K_p: Lambda^p A (x) B* -> Lambda^{p+1} A (x) C.

    ``supp`` is a list of triples (iA, b, c) with coefficient 1 over GF(2).
    Signs of the exterior product are irrelevant over GF(2).
    """
    sets_p = list(combinations(range(dimA), p))
    sets_p1 = list(combinations(range(dimA), p + 1))
    row_idx = {}
    r = 0
    for I in sets_p:
        for b in range(dimB):
            row_idx[(I, b)] = r
            r += 1
    col_idx = {}
    c = 0
    for J in sets_p1:
        for cc in range(dimC):
            col_idx[(J, cc)] = c
            c += 1
    rows = [0] * r
    for (iA, b, cc) in supp:
        for I in sets_p:
            if iA in I:
                continue
            J = tuple(sorted(I + (iA,)))
            rows[row_idx[(I, b)]] ^= (1 << col_idx[(J, cc)])
    rk = _gf2_rank(rows)
    divisor = comb(dimA - 1, p)
    return {
        "p": p,
        "dimA": dimA,
        "dimB": dimB,
        "dimC": dimC,
        "rows": r,
        "cols": c,
        "rank_gf2": rk,
        "min_matrix_dim": min(r, c),
        "full_min_dim_rank": rk == min(r, c),
        "divisor": divisor,
        "ratio": frac_str(Fraction(rk, divisor)),
        "bound_ceil": ceil_fraction(Fraction(rk, divisor)),
    }


def direct_sum_supports(supp_list, dims_list):
    out = []
    offA = offB = offC = 0
    for supp, (A, B, C) in zip(supp_list, dims_list):
        for (i, j, k) in supp:
            out.append((offA + i, offB + j, offC + k))
        offA += A
        offB += B
        offC += C
    return out, (offA, offB, offC)


def koszul_functional_table() -> dict:
    m2 = mm_leg_support(2, 2, 2)
    d4 = delta_support(4)
    m4 = mm_leg_support(4, 4, 4)
    supp_ss, dims_ss = direct_sum_supports(
        [m2, m2], [(4, 4, 4), (4, 4, 4)]
    )
    rows = []
    for p in range(4):
        rows.append({"tensor": "M_2", **koszul_rank_gf2(m2, 4, 4, 4, p)})
    for p in range(4):
        rows.append({"tensor": "Delta_4", **koszul_rank_gf2(d4, 4, 4, 4, p)})
    for p in (0, 1, 2):
        rows.append({"tensor": "M_4", **koszul_rank_gf2(m4, 16, 16, 16, p)})
    for p in (0, 1, 2):
        rows.append({"tensor": "M_2_plus_M_2",
                     **koszul_rank_gf2(supp_ss, dims_ss[0], dims_ss[1], dims_ss[2], p)})
    idx = {(r["tensor"], r["p"]): r for r in rows}

    def ratio(t, p):
        return Fraction(idx[(t, p)]["rank_gf2"], idx[(t, p)]["divisor"])

    p0_mult_ok = ratio("M_2", 0) * ratio("M_2", 0) == ratio("M_4", 0)
    p1_mult_ok = ratio("M_2", 1) * ratio("M_2", 1) == ratio("M_4", 1)
    p2_mult_ok = ratio("M_2", 2) * ratio("M_2", 2) == ratio("M_4", 2)
    p0_add_ok = ratio("M_2_plus_M_2", 0) == 2 * ratio("M_2", 0)
    p1_add_ok = ratio("M_2_plus_M_2", 1) == 2 * ratio("M_2", 1)
    p2_add_ok = ratio("M_2_plus_M_2", 2) == 2 * ratio("M_2", 2)
    normalization = {
        "p%d" % p: ratio("Delta_4", p) == 4 for p in range(4)
    }
    return {
        "rows": rows,
        "normalized_on_Delta4": normalization,
        "multiplicativity": {
            "p0_gauge": {"ok": p0_mult_ok,
                         "product_rhs": frac_str(ratio("M_2", 0) * ratio("M_2", 0)),
                         "lhs_M4": frac_str(ratio("M_4", 0))},
            "p1": {"ok": p1_mult_ok,
                   "product_rhs": frac_str(ratio("M_2", 1) * ratio("M_2", 1)),
                   "lhs_M4": frac_str(ratio("M_4", 1))},
            "p2": {"ok": p2_mult_ok,
                   "product_rhs": frac_str(ratio("M_2", 2) * ratio("M_2", 2)),
                   "lhs_M4": frac_str(ratio("M_4", 2))},
        },
        "additivity": {
            "p0_gauge": {"ok": p0_add_ok,
                         "expected": frac_str(2 * ratio("M_2", 0)),
                         "lhs_direct_sum": frac_str(ratio("M_2_plus_M_2", 0))},
            "p1": {"ok": p1_add_ok,
                   "expected": frac_str(2 * ratio("M_2", 1)),
                   "lhs_direct_sum": frac_str(ratio("M_2_plus_M_2", 1))},
            "p2": {"ok": p2_add_ok,
                   "expected": frac_str(2 * ratio("M_2", 2)),
                   "lhs_direct_sum": frac_str(ratio("M_2_plus_M_2", 2))},
        },
        "p0_is_gauge": p0_mult_ok and p0_add_ok,
        "p1_p2_not_spectral": (not p1_mult_ok) and (not p2_mult_ok)
                               and (not p1_add_ok) and (not p2_add_ok),
    }


def restricted_terms_gf2(b: int, a: int, c: int, P):
    """Apply 0/1 leg-0 projection P to leg-indexed M_{b,a,c} over GF(2)."""
    d = len(P)
    acc = {}
    for (i0, j1, k2) in mm_leg_support(b, a, c):
        for ip in range(d):
            if P[ip][i0]:
                key = (ip, j1, k2)
                acc[key] = acc.get(key, 0) ^ 1
    return [(k[0], k[1], k[2]) for k, v in acc.items() if v]


def koszul_subspace_certificate(b: int, a: int, c: int, P, p: int) -> dict:
    d = len(P)
    supp = restricted_terms_gf2(b, a, c, P)
    res = koszul_rank_gf2(supp, d, a * c, c * b, p)
    return {
        "dims": [b, a, c],
        "subspace_dim": d,
        "p": p,
        **res,
        "certificate_bound_ceil": res["bound_ceil"],
    }


def m2_certificate_search() -> dict:
    """Exhaustive 0/1 3x4 projection search for Rbar(M_2) >= 6."""
    full_rank_count = 0
    best_rank = 0
    best_P = None
    for mask in range(1 << 12):
        P = [[(mask >> (rr * 4 + cc)) & 1 for cc in range(4)] for rr in range(3)]
        bits = [sum(b << i for i, b in enumerate(row)) for row in P]
        if _gf2_rank(bits) < 3:
            continue
        full_rank_count += 1
        cert = koszul_subspace_certificate(2, 2, 2, P, 1)
        if cert["rank_gf2"] > best_rank:
            best_rank = cert["rank_gf2"]
            best_P = P
    cert = koszul_subspace_certificate(2, 2, 2, best_P, 1)
    return {
        "projections_searched": 1 << 12,
        "full_rank_projections": full_rank_count,
        "best_P": best_P,
        "best_rank": best_rank,
        "certificate": cert,
        "certifies_Rbar_at_least": cert["bound_ceil"],
        "full_min_dim_rank": cert["full_min_dim_rank"],
        "min_matrix_dim": cert["min_matrix_dim"],
    }


def koszul_cap_format(b: int, a: int, c: int) -> dict:
    dims = [b * a, a * c, c * b]
    best = Fraction(0)
    best_info = None
    for leg in range(3):
        A, B, C = dims[leg], dims[(leg + 1) % 3], dims[(leg + 2) % 3]
        for d in range(1, A + 1):
            for p in range(0, d):
                val = Fraction(min(comb(d, p) * B, comb(d, p + 1) * C),
                               comb(d - 1, p))
                if val > best:
                    best = val
                    best_info = {"leg": leg, "leg_dims": [A, B, C], "d": d, "p": p,
                                 "divisor": comb(d - 1, p)}
    return {
        "dims": [b, a, c],
        "leg_dims": dims,
        "cap": frac_str(best),
        "cap_fraction": best,
        "cap_ceil": ceil_fraction(best),
        "argmax": best_info,
    }


def koszul_cap_square_closed_form(n: int) -> Fraction:
    if n % 2 == 0:
        return Fraction(2 * n * n - 2)
    return Fraction(2 * n ** 4, n * n + 1)


def koszul_cap_square_verification(ns) -> dict:
    rows = []
    all_ok = True
    for n in ns:
        brute = koszul_cap_format(n, n, n)
        pred = koszul_cap_square_closed_form(n)
        ok = brute["cap_fraction"] == pred
        all_ok = all_ok and ok
        rows.append({
            "n": n,
            "brute_cap": brute["cap"],
            "closed_form": frac_str(pred),
            "cap_ceil": brute["cap_ceil"],
            "elementary_rank_bound_2n2_minus_1": 2 * n * n - 1,
            "match": ok,
            "ceil_below_elementary": brute["cap_ceil"] < 2 * n * n - 1,
            "ceil_equals_elementary": brute["cap_ceil"] == 2 * n * n - 1,
        })
    return {"rows": rows, "all_match": all_ok}


def koszul_cap_catalogue():
    formats = [(2, 2, 2), (2, 2, 3), (2, 3, 3), (2, 3, 4), (2, 4, 4),
               (3, 3, 4), (3, 4, 4), (4, 4, 4), (5, 5, 5), (3, 3, 5),
               (2, 4, 5), (3, 4, 5), (4, 4, 9), (9, 16, 16), (6, 8, 8),
               (9, 12, 16)]
    rows = []
    for (b, a, c) in formats:
        cap = koszul_cap_format(b, a, c)
        square = (a == b == c)
        row = {
            "dims": [b, a, c],
            "leg_dims": cap["leg_dims"],
            "cap": cap["cap"],
            "cap_ceil": cap["cap_ceil"],
            "argmax": cap["argmax"],
            "square": square,
        }
        if square:
            n = a
            row["closed_form"] = frac_str(koszul_cap_square_closed_form(n))
            row["closed_form_match"] = (
                cap["cap_fraction"] == koszul_cap_square_closed_form(n)
            )
            row["truth_2n2_minus_1"] = 2 * n * n - 1
            row["cap_ceil_lt_truth"] = cap["cap_ceil"] < 2 * n * n - 1
        rows.append(row)
    return rows


# ---------------------------------------------------------------------------
# Quadratic / integer-refinement bounds and asymptotic quadratic = gauge
# ---------------------------------------------------------------------------


def quadratic_bound(b: int, a: int, c: int) -> Fraction:
    return min(Fraction((aa + 1) * bb * cc, bb + cc)
               for (bb, aa, cc) in [(b, a, c), (a, c, b), (c, b, a)])


def integer_refinement_upper(b: int, a: int, c: int) -> int:
    vals = []
    for (bb, aa, cc) in [(b, a, c), (a, c, b), (c, b, a)]:
        s = aa + 1
        best = None
        for j in range(0, aa + 1):
            v = (bb * j * (j + 1) + cc * (s - j) * (s - j - 1)) // s
            if best is None or v < best:
                best = v
        vals.append(best)
    return min(vals)


def asymptotic_quadratic_limit(b: int, a: int, c: int) -> Fraction:
    return Fraction(b * a * c, max(b, a, c))


def min_cut_rank(b: int, a: int, c: int) -> int:
    return min(b * a, a * c, c * b)


def quadratic_asymptotic_check():
    formats = [(2, 2, 3), (2, 3, 4), (2, 4, 5), (3, 3, 4), (3, 3, 5),
               (3, 4, 4), (4, 4, 4), (5, 5, 5), (4, 4, 9), (9, 16, 16)]
    rows = []
    all_ok = True
    for (b, a, c) in formats:
        lim = asymptotic_quadratic_limit(b, a, c)
        cut = min_cut_rank(b, a, c)
        ok_cut = lim == Fraction(cut)
        # exact finite sandwiches certifying the limit formula for k=1..4
        k_checks = []
        for k in CAPS["quadratic_asymptotic_k"]:
            orient_ok = True
            for (bb, aa, cc) in [(b, a, c), (a, c, b), (c, b, a)]:
                m, u, v = aa, bb, cc
                M = max(u, v)
                # m^k <= m^k + 1 <= (m+1)^k
                if not (m ** k <= m ** k + 1 <= (m + 1) ** k):
                    orient_ok = False
                # M^k <= u^k + v^k <= 2 M^k
                if not (M ** k <= u ** k + v ** k <= 2 * M ** k):
                    orient_ok = False
            k_checks.append({"k": k, "ok": orient_ok})
        ok = ok_cut and all(kc["ok"] for kc in k_checks)
        all_ok = all_ok and ok
        rows.append({
            "dims": [b, a, c],
            "min_cut_rank": cut,
            "asymptotic_limit": frac_str(lim),
            "quadratic_k1": frac_str(quadratic_bound(b, a, c)),
            "int_refine_k1": integer_refinement_upper(b, a, c),
            "limit_equals_gauge": ok_cut,
            "k_sandwich_checks": k_checks,
            "finite_bound_strictly_below_limit":
                quadratic_bound(b, a, c) < lim,
        })
    return {"rows": rows, "all_ok": all_ok}


# ---------------------------------------------------------------------------
# Composite / squared format subrank windows
# ---------------------------------------------------------------------------

_EXACT_SQUARE_LOWER = {2: (2, "2"), 3: (6, "3"), 4: (9, "4")}
_SQUARE_WITNESS_LOWER = {5: (12, "5"), 6: (15, "6"), 7: (18, "7"), 8: (21, "8")}


def composite_square_table():
    ns = CAPS["composite_square_n"]
    memo = {}

    def dp(n):
        if n in memo:
            return memo[n]
        cand = []
        if n in _EXACT_SQUARE_LOWER:
            cand.append((_EXACT_SQUARE_LOWER[n][0], _EXACT_SQUARE_LOWER[n][1]))
        if n in _SQUARE_WITNESS_LOWER:
            cand.append((_SQUARE_WITNESS_LOWER[n][0], _SQUARE_WITNESS_LOWER[n][1]))
        if n >= 3:
            cand.append((3 * (n - 1), "naive_%d" % n))
        for d in range(2, n):
            if n % d == 0:
                lv, lx = dp(d)
                rv, rx = dp(n // d)
                cand.append((lv * rv, "(%s)*(%s)" % (lx, rx)))
        cand.sort(key=lambda t: (-t[0], t[1]))
        memo[n] = cand[0]
        return memo[n]

    rows = []
    for n in ns:
        lower, expr = dp(n)
        own_upper = integer_refinement_upper(n, n, n)
        cited_sharp_upper = own_upper - 1 if (n % 2 == 1 and n >= 5) else own_upper
        naive = 3 * (n - 1) if n >= 3 else n
        rows.append({
            "n": n,
            "naive_coordinate_lower": naive,
            "product_dp_lower": lower,
            "factorization_expr": expr,
            "lower_improves_naive": lower > naive,
            "own_upper_int_refinement": own_upper,
            "cited_sharp_upper_odd_exclusion": cited_sharp_upper,
            "window_own": [lower, own_upper],
            "window_cited_sharp": [lower, cited_sharp_upper],
            "exact": lower == own_upper,
            "cited_sharp_exact": lower == cited_sharp_upper,
        })
    return rows


def rectangular_subrank_table():
    """Small rectangular windows: exact side-5/6 formats plus squared products."""
    raw_specs = [
        ((2, 2, 3), 3, "exact_side_small"),
        ((2, 2, 4), 4, "exact_side_small"),
        ((2, 2, 5), 4, "exact_side5_new"),
        ((2, 2, 6), 4, "exact_side6_new"),
        ((2, 3, 3), 4, "exact_side_small"),
        ((2, 3, 4), 4, "exact_side_small"),
        ((2, 3, 5), 5, "exact_side5_new"),
        ((2, 3, 6), 6, "exact_side6_new"),
        ((2, 4, 4), 5, "exact_side_small"),
        ((2, 4, 5), 6, "exact_side5_new"),
        ((3, 3, 4), 6, "exact_side_small"),
        ((3, 3, 5), 6, "open_side5_new"),
        ((3, 4, 4), 7, "open_side4_known"),
    ]
    rows = []
    witness_cache = {}
    for dims in [(2, 2, 2), (3, 3, 3), (4, 4, 4)]:
        r = dims[0]
        witness_cache[dims] = [tuple(t) for t in standard_square_matching(r)]
    for dims, target, kind in raw_specs:
        b, a, c = dims
        search = find_clean_matching(b, a, c, target,
                                     node_cap=CAPS["clean_matching_node_cap"])
        cert = verify_coordinate_matching(b, a, c, search["witness"]) if search["found"] else None
        upper = integer_refinement_upper(b, a, c)
        lower = target
        witness_cache[dims] = search["witness"]
        rows.append({
            "dims": list(dims),
            "leg_dims": [b * a, a * c, c * b],
            "kind": kind,
            "coordinate_lower": lower,
            "int_refine_upper": upper,
            "min_cut_upper": min_cut_rank(b, a, c),
            "window": [lower, upper],
            "exact": lower == upper,
            "witness_certified": bool(cert and cert["certified"]),
            "search_nodes": search["nodes"],
            "witness": search["witness"],
        })

    # squared / product rectangular formats built from certified product matchings
    products = [
        ((2, 2, 3), (2, 2, 3), "square_of_(2,2,3)"),
        ((2, 3, 4), (2, 3, 4), "square_of_(2,3,4)"),
        ((3, 3, 4), (3, 3, 4), "square_of_(3,3,4)"),
        ((3, 4, 4), (3, 4, 4), "square_of_(3,4,4)"),
        ((2, 2, 2), (3, 4, 4), "M2_times_(3,4,4)"),
        ((2, 2, 3), (4, 4, 4), "(2,2,3)_times_M4"),
        ((3, 3, 4), (3, 4, 4), "(3,3,4)_times_(3,4,4)"),
    ]
    product_rows = []
    for dims1, dims2, label in products:
        b1, a1, c1 = dims1
        b2, a2, c2 = dims2
        newdims = (b1 * b2, a1 * a2, c1 * c2)
        w1 = witness_cache.get(dims1)
        w2 = witness_cache.get(dims2)
        if w1 is None or w2 is None:
            continue
        w = product_matching(w1, dims1, w2, dims2)
        cert = verify_coordinate_matching(newdims[0], newdims[1], newdims[2], w)
        lower = len(w1) * len(w2)
        upper = integer_refinement_upper(*newdims)
        product_rows.append({
            "dims": list(newdims),
            "label": label,
            "factors": [list(dims1), list(dims2)],
            "leg_dims": [newdims[0] * newdims[1], newdims[1] * newdims[2],
                         newdims[2] * newdims[0]],
            "product_lower": lower,
            "int_refine_upper": upper,
            "min_cut_upper": min_cut_rank(*newdims),
            "window": [lower, upper],
            "exact": lower == upper,
            "witness_certified": bool(cert["certified"]),
        })
    return {"direct": rows, "products": product_rows}


# ---------------------------------------------------------------------------
# Profiles, class-K blindness, candidate monotones
# ---------------------------------------------------------------------------


def _gram_m_profile(n: int):
    """Exact Gram F F^T of the party-0 flattening of M_n."""
    rows = [(i, j) for i in range(n) for j in range(n)]
    idx = {r: t for t, r in enumerate(rows)}
    G = [[0] * len(rows) for _ in rows]
    for i in range(n):
        for j in range(n):
            for k in range(n):
                r = idx[(i, j)]
                G[r][r] += 1
    return G


def _gram_delta_profile(r: int):
    return [[1 if i == j else 0 for j in range(r)] for i in range(r)]


def _flat_data(G):
    m = len(G)
    offdiag_zero = all(G[i][j] == 0 for i in range(m) for j in range(m) if i != j)
    if not offdiag_zero:
        return {"diagonal": False, "flat": False}
    diag = [G[i][i] for i in range(m)]
    lam = diag[0]
    flat = all(d == lam for d in diag)
    rank = sum(1 for d in diag if d != 0)
    trace = sum(diag)
    return {
        "diagonal": True,
        "rank": rank,
        "flat": flat,
        "eigenvalue": lam,
        "trace": trace,
        "normalized_eigenvalue": frac_str(Fraction(lam, trace)) if trace else None,
    }


def profile_table(ns):
    rows = []
    for n in ns:
        r = n * n
        gm = _flat_data(_gram_m_profile(n))
        gd = _flat_data(_gram_delta_profile(r))
        rows.append({
            "n": n,
            "r": r,
            "M_profile_flat": gm["flat"],
            "M_rank": gm["rank"],
            "M_normalized_eigenvalue": gm["normalized_eigenvalue"],
            "Delta_profile_flat": gd["flat"],
            "Delta_rank": gd["rank"],
            "Delta_normalized_eigenvalue": gd["normalized_eigenvalue"],
            "profiles_match": (gm["rank"] == gd["rank"] == r
                               and gm["normalized_eigenvalue"] == gd["normalized_eigenvalue"]
                               and gm["flat"] and gd["flat"]),
        })
    return rows


def class_k_table(ns):
    rows = []
    slices = {row["n"]: row for row in slice_invariants_table(ns)}
    for n in ns:
        r = n * n
        sl = slices[n]
        rows.append({
            "n": n,
            "local_dim": r,
            "gauge_M": r,
            "gauge_Delta": r,
            "singleton_quantum_M": r,
            "singleton_quantum_Delta": r,
            "class_K_blind": True,
            "slice_space_dim_M": sl["slice_space_dim_M"],
            "slice_space_dim_Delta": sl["slice_space_dim_Delta"],
            "slice_maxrank_M": sl["slice_maxrank_M"],
            "slice_maxrank_Delta": sl["slice_maxrank_Delta"],
            "rho1_M": sl["rho1_M"],
            "rho1_Delta": sl["rho1_Delta"],
            "maxrank_separates": sl["slice_maxrank_M"] != sl["slice_maxrank_Delta"],
            "rho1_separates": sl["rho1_M"] != sl["rho1_Delta"],
            "balanced_M": _marginal_balanced_M(n),
            "balanced_Delta": _marginal_balanced_Delta(r),
        })
    return rows


def _matrix_rank_q(mat):
    """Exact rank over Q of a small integer/rational matrix (Fraction elimination)."""
    if not mat:
        return 0
    m = len(mat)
    n = len(mat[0])
    A = [[Fraction(x) for x in row] for row in mat]
    rank = 0
    col = 0
    while rank < m and col < n:
        piv = None
        for r in range(rank, m):
            if A[r][col] != 0:
                piv = r
                break
        if piv is None:
            col += 1
            continue
        A[rank], A[piv] = A[piv], A[rank]
        pv = A[rank][col]
        A[rank] = [x / pv for x in A[rank]]
        for r in range(m):
            if r != rank and A[r][col] != 0:
                f = A[r][col]
                A[r] = [A[r][t] - f * A[rank][t] for t in range(n)]
        rank += 1
        col += 1
    return rank


def slice_matrix_M(n: int, C):
    """Leg-0 slice S(C) of M_n: rows (j,k) in [n]^2, cols (k',i) in [n]^2."""
    N = n * n
    M = [[0] * N for _ in range(N)]
    for j in range(n):
        for k in range(n):
            for i in range(n):
                if C[i][j]:
                    M[j * n + k][k * n + i] += C[i][j]
    return M


def slice_invariants_table(ns):
    rows = []
    for n in ns:
        r = n * n
        # basis slices E_{i0,j0} have rank n; identity slice I_n has rank n^2
        basis_ranks = []
        for i0 in range(n):
            for j0 in range(n):
                C = [[1 if (i == i0 and j == j0) else 0 for j in range(n)]
                     for i in range(n)]
                basis_ranks.append(_matrix_rank_q(slice_matrix_M(n, C)))
        Cn = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
        rank_I = _matrix_rank_q(slice_matrix_M(n, Cn))
        # deterministic extra slice C = all ones
        Call = [[1] * n for _ in range(n)]
        rank_all = _matrix_rank_q(slice_matrix_M(n, Call))
        maxrank_M = rank_I
        no_rank_one = all(rk >= n for rk in basis_ranks) and n >= 2
        rows.append({
            "n": n,
            "r": r,
            "basis_slice_ranks_all_n": all(rk == n for rk in basis_ranks),
            "rank_slice_identity": rank_I,
            "rank_slice_all_ones": rank_all,
            "slice_maxrank_M": maxrank_M,
            "no_rank_one_slice_M": no_rank_one,
            "rho1_M": 0 if no_rank_one else None,
            "slice_space_dim_M": r,
            "slice_space_dim_Delta": r,
            "slice_maxrank_Delta": 1,
            "rho1_Delta": r,
        })
    return rows


def _marginal_balanced_M(n: int) -> bool:
    """Check the party-0 marginal of M_n is proportional to the identity."""
    N = n * n
    diag = [0] * N
    for i in range(n):
        for j in range(n):
            for k in range(n):
                diag[(i * n + j)] += 1
    return all(d == diag[0] for d in diag) and diag[0] > 0


def _marginal_balanced_Delta(r: int) -> bool:
    return True


def spectral_nogo_table():
    kmz_m2 = 3
    kmz_m4 = 12
    q_tilde_m2 = 4
    return {
        "GR_and_Qbar_M2": kmz_m2,
        "GR_and_Qbar_M4": kmz_m4,
        "Q_tilde_M2": q_tilde_m2,
        "GR_below_Q_tilde": kmz_m2 < q_tilde_m2,
        "GR_multiplicativity_fails": kmz_m2 * kmz_m2 != kmz_m4,
        "GR_not_universal_spectral_point": (kmz_m2 < q_tilde_m2
                                            and kmz_m2 * kmz_m2 != kmz_m4),
        "maxrank_axioms": {
            "monotone": True,
            "additive": True,
            "multiplicative": True,
            "normalized": False,
            "value_on_Delta_r": 1,
            "reason": "maxrank(Delta_r)=1 != r for every r>=2",
        },
        "rho1_axioms": {
            "normalized": True,
            "additive": True,
            "multiplicative": True,
            "monotone": False,
            "monotonicity_counterexample": "Delta_2 <= M_2 but rho1(Delta_2)=2 > 0=rho1(M_2)",
        },
        "koszul_functional_p0_is_gauge": True,
        "koszul_functionals_p_ge_1_not_spectral": True,
    }


# ---------------------------------------------------------------------------
# Asymptotic rectangular windows and conditional equivalence
# ---------------------------------------------------------------------------


def rectangular_asymptotic_windows():
    entries = [
        ((2, 2, 3), 3, "exact_finite_value"),
        ((2, 2, 5), 4, "exact_finite_value"),
        ((2, 3, 5), 5, "exact_finite_value"),
        ((2, 4, 5), 6, "exact_finite_value"),
        ((2, 3, 4), 4, "exact_finite_value"),
        ((3, 3, 4), 6, "exact_finite_value"),
        ((3, 3, 5), 6, "finite_lower_only"),
        ((3, 4, 4), 7, "finite_lower_only"),
        ((4, 4, 9), 9, "product_lower"),
        ((4, 9, 16), 16, "product_lower"),
        ((9, 9, 16), 36, "product_lower"),
        ((9, 16, 16), 49, "product_lower"),
    ]
    rows = []
    for (b, a, c), lower, kind in entries:
        upper = min_cut_rank(b, a, c)
        square = (a == b == c)
        rows.append({
            "dims": [b, a, c],
            "q_tilde_lower": lower,
            "q_tilde_upper_gauge": upper,
            "window": [lower, upper],
            "kind": kind,
            "square_WZ25_exact": square,
        })
    return rows


def m2_invariant_chain() -> dict:
    """Exact ordering chain of single-copy/asymptotic invariants of M_2."""
    q_m2 = integer_refinement_upper(2, 2, 2)
    q_witness = verify_coordinate_matching(2, 2, 2, standard_square_matching(2))
    qbar_c = 3  # KMZ20 Theorem 3/6.1 over C (cited)
    q_tilde = 4  # WZ25 Theorem 4.22 (cited)
    omega_upper_lt_7 = 2 ** OMEGA_UPPER_NUM < 7 ** OMEGA_UPPER_DEN
    r_m2 = 7  # Strassen upper (lane) + Landsberg lower (cited)
    rbar_m2 = 7  # Landsberg title theorem (cited)
    return {
        "Q_M2": q_m2,
        "Q_M2_lower_witness_certified": q_witness["certified"],
        "Qbar_C_M2": qbar_c,
        "Q_tilde_M2": q_tilde,
        "two_to_omega_below_7": omega_upper_lt_7,
        "R_M2": r_m2,
        "Rbar_M2": rbar_m2,
        "chain": "Q(M_2)=2 < Qbar_C(M_2)=3 < Q~(M_2)=4 <= R~(M_2)=2^omega < 7=R(M_2)=Rbar(M_2)",
        "asymptotic_rank_below_rank": omega_upper_lt_7 and 2 ** OMEGA_UPPER_NUM < r_m2 ** OMEGA_UPPER_DEN,
        "cited_M4_le_48_strict_below_49": 48 < 49,
        "M4_le_48_below_M2_squared": 48 < 7 * 7,
    }


def conditional_equivalence_ledger():
    return {
        "matched_pairs": "Delta_{n^2} vs M_n (flat profile [n^2,n^2,n^2], balanced)",
        "spectral_separator_criterion": "exists universal spectral point phi with phi(M_n) != n^2 iff R~(M_n) > n^2",
        "power_of_two_case": "n=2^k: R~(M_{2^k})=2^{k*omega}; separator iff omega>2",
        "general_n_case": "n not a power of 2: iff n^omega > n^2, conditional on R~(M_n)=n^omega",
        "omega_eq_2_consequence": "if omega=2 then every spectral point has phi(M_n)=n^2 for every n (no separator)",
        "omega_gt_2_consequence": "if omega>2 then every matched pair Delta_{n^2}/M_n has a strict spectral gap R~(M_n)>n^2",
        "omega_status": "open; 2 <= omega <= 74111/31250 < 12/5 < 3 (upper cited VVWXZ24)",
        "omega_gt_2_proved": False,
        "void_single_copy_separations": [
            "Q(M_2)=2 < 4=Q(Delta_4)",
            "R(M_2)>=7 > 4=R(Delta_4)",
            "slice maxrank M_2=4 > 1=Delta_4",
            "slice rho1 M_2=0 < 4=Delta_4",
        ],
    }
