"""Round-9 lane `renorm-selfsimilar`: H5 scale recurrence, dyadic Frobenius
self-similarity and additive universality classes.

Declared model conventions (inherited from experiments/round9_coord_horizon and
the merged wave-1 renorm lanes):
- ECA rule f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1.
- Affine rule f(l,c,h) = e ^ (a&l) ^ (b&c) ^ (c&h) over GF(2); 16 affine rules.
- Linear part A = a*L + b*I + c*R with propagation rate alpha = a+c in {0,1,2}.
- Operators are declared separately for: infinite line (commuting bilateral
  shifts), periodic ring GF(2)^N (commuting cyclic shifts, wrap collision
  understood mod N), and finite open block GF(2)^w (truncated shifts, which do
  not commute when a=c=1).
- Finite open-block transducer: state x_t in GF(2)^w, boundary input
  u_t=(u_L,u_R), ghost cells x_{t,-1}=u_L, x_{t,w}=u_R, output current-edge
  pair y_t=(x_{t,0},x_{t,w-1}) (w=1: one effective bit), all rows initial set,
  horizon observations t=0..T.
- All arithmetic is exact GF(2) / integer / Fraction.  Bounded exact scans are
  supporting checks, not proofs of asymptotic statements.
"""
from __future__ import annotations

from fractions import Fraction
from typing import Dict, List, Optional, Sequence, Tuple


# ---------------------------------------------------------------------------
# Rule classification
# ---------------------------------------------------------------------------

def rule_bit(rule: int, l: int, c: int, h: int) -> int:
    return (rule >> (4 * l + 2 * c + h)) & 1


def affine_parts(rule: int) -> Optional[Tuple[Tuple[int, int, int], int]]:
    """Return ((a,b,c), e) if rule is affine over GF(2), else None."""
    e = rule_bit(rule, 0, 0, 0)
    a = rule_bit(rule, 1, 0, 0) ^ e
    b = rule_bit(rule, 0, 1, 0) ^ e
    c = rule_bit(rule, 0, 0, 1) ^ e
    for l in (0, 1):
        for cc in (0, 1):
            for h in (0, 1):
                if rule_bit(rule, l, cc, h) != (e ^ (a & l) ^ (b & cc) ^ (c & h)):
                    return None
    return (a, b, c), e


def affine_rules() -> List[Tuple[int, Tuple[int, int, int], int]]:
    out = []
    for rule in range(256):
        parts = affine_parts(rule)
        if parts is not None:
            out.append((rule, parts[0], parts[1]))
    return out


def alpha_of(a: int, c: int) -> int:
    """Propagation rate alpha = a+c (ordinary integer sum)."""
    return a + c


def linear_part_class(a: int, b: int, c: int) -> str:
    if a == 0 and c == 0:
        return "independent_cells"
    if a != c:
        return "one_sided"
    return "two_sided"


def constant_survival_parity(a: int, b: int, c: int) -> int:
    """s = a+b+c mod 2; governs affine-constant transport on line/ring."""
    return (a + b + c) & 1


def effective_constant_after_doubling(a: int, b: int, c: int, e: int, k: int) -> int:
    """Effective affine constant after 2^k steps on a line/ring.

    x_{t+d} = A^d x_t + e * (sum_{j=0}^{d-1} A^j) 1; on line/ring A 1 = s 1.
    For k=0 the constant is e.  For k>=1 the geometric sum is 1 when s=0 and
    0 (mod 2) when s=1.
    """
    if k == 0:
        return e
    return e if constant_survival_parity(a, b, c) == 0 else 0


def rule_of_parts(a: int, b: int, c: int, e: int) -> int:
    for rule, (aa, bb, cc), ee in affine_rules():
        if (aa, bb, cc, ee) == (a, b, c, e):
            return rule
    raise ValueError("not an affine rule")


# ---------------------------------------------------------------------------
# GF(2) row-mask matrix utilities
# ---------------------------------------------------------------------------

def mat_mul_rows(A: Sequence[int], B: Sequence[int]) -> List[int]:
    """Product A*B.  A has p columns (rows are bit masks); B has p rows."""
    out = []
    for mask in A:
        acc = 0
        x = mask
        while x:
            lb = x & -x
            k = lb.bit_length() - 1
            acc ^= B[k]
            x ^= lb
        out.append(acc)
    return out


def mat_identity(n: int) -> List[int]:
    return [1 << i for i in range(n)]


def mat_pow(A: Sequence[int], exponent: int) -> List[int]:
    if exponent < 0:
        raise ValueError("nonnegative exponent required")
    n = len(A)
    result = mat_identity(n)
    base = list(A)
    e = exponent
    while e:
        if e & 1:
            result = mat_mul_rows(result, base)
        base = mat_mul_rows(base, base)
        e >>= 1
    return result


def mat_vec(A: Sequence[int], x: int) -> int:
    """Column-vector action y = A x, with x a bit mask over columns."""
    out = 0
    for i, row in enumerate(A):
        if (row & x).bit_count() & 1:
            out |= 1 << i
    return out


def row_vec_times_mat(v: int, A: Sequence[int]) -> int:
    """Row-vector action v^T A; v is a mask over rows of A."""
    acc = 0
    x = v
    while x:
        lb = x & -x
        k = lb.bit_length() - 1
        acc ^= A[k]
        x ^= lb
    return acc


def gf2_rank_rows(rows: Sequence[int], ncols: int) -> int:
    basis: List[int] = []
    for row in rows:
        x = row
        for b in basis:
            x = min(x, x ^ b)
        if x:
            basis.append(x)
            basis.sort(reverse=True)
    return len(basis)


def rows_equal(A: Sequence[int], B: Sequence[int]) -> bool:
    return list(A) == list(B)


def support_pairs(A: Sequence[int]) -> List[List[int]]:
    return [[i, j] for i, row in enumerate(A) for j in range(len(A)) if (row >> j) & 1]


# ---------------------------------------------------------------------------
# Declared operators: ring, open block, naive decimated shift operator
# ---------------------------------------------------------------------------

def ring_matrix(a: int, b: int, c: int, N: int) -> List[int]:
    """Periodic ring GF(2)^N: x'_{i} = a x_{i-1} + b x_i + c x_{i+1} (mod N)."""
    if N < 1:
        raise ValueError("N>=1 required")
    M = [0] * N
    for i in range(N):
        row = 0
        if b:
            row ^= 1 << i
        if a:
            row ^= 1 << ((i - 1) % N)
        if c:
            row ^= 1 << ((i + 1) % N)
        M[i] = row
    return M


def open_matrix(a: int, b: int, c: int, w: int) -> List[int]:
    """Open block GF(2)^w with truncated shifts (no wrap coupling)."""
    if w < 1:
        raise ValueError("w>=1 required")
    M = [0] * w
    for i in range(w):
        row = 0
        if b:
            row ^= 1 << i
        if a and i > 0:
            row ^= 1 << (i - 1)
        if c and i + 1 < w:
            row ^= 1 << (i + 1)
        M[i] = row
    return M


def naive_shift_power_ring(a: int, b: int, c: int, N: int, k: int) -> List[int]:
    """Declared target a S^{-2^k} + b I + c S^{+2^k} on the ring."""
    d = 1 << k
    M = [0] * N
    for i in range(N):
        row = 0
        if b:
            row ^= 1 << i
        if a:
            row ^= 1 << ((i - d) % N)
        if c:
            row ^= 1 << ((i + d) % N)
        M[i] = row
    return M


def naive_shift_power_open(a: int, b: int, c: int, w: int, k: int) -> List[int]:
    """Truncated target a L_w^{2^k} + b I + c R_w^{2^k} on an open block."""
    d = 1 << k
    M = [0] * w
    for i in range(w):
        row = 0
        if b:
            row ^= 1 << i
        if a and i - d >= 0:
            row ^= 1 << (i - d)
        if c and i + d < w:
            row ^= 1 << (i + d)
        M[i] = row
    return M


def decimation_rows(N: int, k: int) -> List[int]:
    """Phi_{N,k}: GF(2)^N -> GF(2)^m, m=N/2^k, site j*d retained (d=2^k)."""
    d = 1 << k
    if N % d != 0:
        raise ValueError("2^k must divide N")
    m = N // d
    return [1 << (j * d) for j in range(m)]


def compress_by_rows(rows: Sequence[int], x: int) -> int:
    """Apply a row-mask map Phi to a state bit mask x."""
    z = 0
    for j, row in enumerate(rows):
        if (row & x).bit_count() & 1:
            z |= 1 << j
    return z


# ---------------------------------------------------------------------------
# Infinite-line Laurent polynomial (exact support convolution over GF(2))
# ---------------------------------------------------------------------------

def laurent_support_for_step(a: int, b: int, c: int) -> Dict[int, int]:
    out: Dict[int, int] = {}
    if a:
        out[-1] = out.get(-1, 0) ^ 1
    if b:
        out[0] = out.get(0, 0) ^ 1
    if c:
        out[1] = out.get(1, 0) ^ 1
    return {d: v for d, v in out.items() if v}


def laurent_mul(P: Dict[int, int], Q: Dict[int, int]) -> Dict[int, int]:
    out: Dict[int, int] = {}
    for d1, v1 in P.items():
        for d2, v2 in Q.items():
            if v1 and v2:
                out[d1 + d2] = out.get(d1 + d2, 0) ^ 1
    return {d: v for d, v in out.items() if v}


def laurent_pow(P: Dict[int, int], exponent: int) -> Dict[int, int]:
    result = {0: 1}
    base = dict(P)
    e = exponent
    while e:
        if e & 1:
            result = laurent_mul(result, base)
        base = laurent_mul(base, base)
        e >>= 1
    return result


# ---------------------------------------------------------------------------
# Open-block finite-horizon observational rank (supporting independent check)
# ---------------------------------------------------------------------------

def observability_rank_open(a: int, b: int, c: int, w: int, T: int) -> int:
    """Exact rank of rows C A^t, t=0..T, current-edge output pair."""
    if w < 1 or T < 0:
        raise ValueError("w>=1 and T>=0 required")
    A = open_matrix(a, b, c, w)
    gens = [1]  # e_0^T
    if w > 1:
        gens.append(1 << (w - 1))
    rows: List[int] = []
    cur = gens
    for t in range(T + 1):
        rows.extend(cur)
        if t < T:
            cur = [row_vec_times_mat(v, A) for v in cur]
    return gf2_rank_rows(rows, w)


def formula_rank(a: int, b: int, c: int, w: int, T: int) -> int:
    """Unified wave-1 rank formula r(w,T)=min(w, alpha*T+2)."""
    if w < 1 or T < 0:
        raise ValueError("w>=1 and T>=0 required")
    return min(w, alpha_of(a, c) * T + 2)


# ---------------------------------------------------------------------------
# Frobenius identity: ring / line exact checks and open-block anomaly
# ---------------------------------------------------------------------------

def frobenius_ring_checks() -> Dict[str, object]:
    widths = [2, 3, 4, 5, 6, 7, 8, 9, 12, 16, 17]
    checks = 0
    failures: List[Dict[str, object]] = []
    coefficient_checks = 0
    coefficient_failures: List[Dict[str, object]] = []
    for rule, (a, b, c), e in affine_rules():
        for k in range(0, 8):
            coeff = (a, b, c)
            lifted = (pow(a, 1 << k, 2), pow(b, 1 << k, 2), pow(c, 1 << k, 2))
            coefficient_checks += 1
            if lifted != coeff:
                coefficient_failures.append({"rule": rule, "k": k})
        for N in widths:
            for k in range(0, 5):
                d = 1 << k
                if d > N:
                    continue
                lhs = mat_pow(ring_matrix(a, b, c, N), d)
                rhs = naive_shift_power_ring(a, b, c, N, k)
                checks += 1
                if not rows_equal(lhs, rhs):
                    failures.append({"rule": rule, "N": N, "k": k})
    return {
        "ring_operator_checks": checks,
        "ring_operator_failures": failures,
        "coefficient_checks": coefficient_checks,
        "coefficient_failures": coefficient_failures,
    }


def frobenius_line_checks() -> Dict[str, object]:
    checks = 0
    failures: List[Dict[str, object]] = []
    for rule, (a, b, c), e in affine_rules():
        P = laurent_support_for_step(a, b, c)
        for k in range(0, 7):
            T = 1 << k
            support = laurent_pow(P, T)
            expected: Dict[int, int] = {}
            if a:
                expected[-T] = 1
            if b:
                expected[0] = expected.get(0, 0) ^ 1
            if c:
                expected[T] = expected.get(T, 0) ^ 1
            expected = {d: v for d, v in expected.items() if v}
            checks += 1
            if support != expected:
                failures.append(
                    {"rule": rule, "k": k, "support": sorted(support.items()),
                     "expected": sorted(expected.items())}
                )
    return {"line_support_checks": checks, "line_support_failures": failures}


def open_block_anomaly_scan() -> Dict[str, object]:
    widths = [2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 16]
    zero_checks = 0
    zero_failures: List[Dict[str, object]] = []
    two_sided_checks = 0
    pattern_failures: List[Dict[str, object]] = []
    k1_checks = 0
    k1_failures: List[Dict[str, object]] = []
    witnesses: Dict[str, object] = {}
    for rule, (a, b, c), e in affine_rules():
        alpha = alpha_of(a, c)
        for w in widths:
            for k in range(1, 6):
                d = 1 << k
                if d > w:
                    continue
                lhs = mat_pow(open_matrix(a, b, c, w), d)
                rhs = naive_shift_power_open(a, b, c, w, k)
                delta = [x ^ y for x, y in zip(lhs, rhs)]
                if alpha <= 1:
                    zero_checks += 1
                    if any(delta):
                        zero_failures.append({"rule": rule, "w": w, "k": k,
                                              "support": support_pairs(delta)})
                else:
                    two_sided_checks += 1
                    expected = [0] * w
                    for r in range(d - 1):
                        expected[r] ^= 1 << (d - 2 - r)
                        expected[w - 1 - r] ^= 1 << (w - 1 - (d - 2 - r))
                    if not rows_equal(delta, expected):
                        pattern_failures.append(
                            {"rule": rule, "w": w, "k": k,
                             "support": support_pairs(delta),
                             "expected": support_pairs(expected)}
                        )
                    if k == 1:
                        k1_checks += 1
                        exp_k1 = [0] * w
                        exp_k1[0] ^= 1 << 0
                        exp_k1[w - 1] ^= 1 << (w - 1)
                        if not rows_equal(delta, exp_k1):
                            k1_failures.append({"rule": rule, "w": w,
                                                "support": support_pairs(delta)})
                    if rule == 90 and (w, k) == (4, 1):
                        witnesses["rule90_w4_k1"] = support_pairs(delta)
                    if rule == 90 and (w, k) == (8, 2):
                        witnesses["rule90_w8_k2"] = support_pairs(delta)
                if rule in (170, 204) and (w, k) == (4, 1):
                    witnesses[f"rule{rule}_w4_k1"] = support_pairs(delta)
    return {
        "zero_anomaly_checks": zero_checks,
        "zero_anomaly_failures": zero_failures,
        "two_sided_anomaly_checks": two_sided_checks,
        "two_sided_anomaly_pattern_failures": pattern_failures,
        "two_sided_k1_formula_checks": k1_checks,
        "two_sided_k1_formula_failures": k1_failures,
        "witnesses": witnesses,
    }


def affine_offset_vector(A: Sequence[int], steps: int, e: int) -> int:
    """Return sum_{j=0}^{steps-1} A^j (e*1) as a bit mask."""
    if not e:
        return 0
    w = len(A)
    cur = (1 << w) - 1
    acc = 0
    for _ in range(steps):
        acc ^= cur
        cur = mat_vec(A, cur)
    return acc


def open_block_affine_offset_scan() -> Dict[str, object]:
    widths = [2, 4, 8]
    checks = 0
    mismatches: List[Dict[str, object]] = []
    witness = None
    for rule, (a, b, c), e in affine_rules():
        s = constant_survival_parity(a, b, c)
        ring_uniform = 1 if s == 0 else 0
        for w in widths:
            for k in (1, 2):
                d = 1 << k
                if d > w:
                    continue
                vec = affine_offset_vector(open_matrix(a, b, c, w), d, e)
                expected = ((1 << w) - 1 if ring_uniform else 0) if e else 0
                checks += 1
                if vec != expected:
                    mismatches.append({"rule": rule, "w": w, "k": k,
                                       "open_offset_bits_low_to_high":
                                           [(vec >> i) & 1 for i in range(w)],
                                       "ring_offset_bits_low_to_high":
                                           [(expected >> i) & 1 for i in range(w)]})
                    if rule == 195 and (w, k) == (4, 1):
                        witness = {
                            "rule": 195,
                            "w": 4,
                            "k": 1,
                            "e": e,
                            "s": s,
                            "open_offset_bits_low_to_high":
                                [((vec >> i) & 1) for i in range(w)],
                            "ring_uniform_offset_bits_low_to_high":
                                [((expected >> i) & 1) for i in range(w)],
                        }
    return {
        "checks": checks,
        "mismatch_count": len(mismatches),
        "mismatches": mismatches,
        "witness_rule195_w4_k1": witness,
    }


# ---------------------------------------------------------------------------
# H5 weak: rank profile, dyadic doubling defect, scaled normalized profile
# ---------------------------------------------------------------------------

def rank_formula_scan() -> Dict[str, object]:
    checks = 0
    failures: List[Dict[str, object]] = []
    for rule, (a, b, c), e in affine_rules():
        for w in range(1, 9):
            for T in range(0, 7):
                exact = observability_rank_open(a, b, c, w, T)
                expected = formula_rank(a, b, c, w, T)
                checks += 1
                if exact != expected:
                    failures.append({"rule": rule, "w": w, "T": T,
                                     "exact": exact, "formula": expected})
    return {"checks": checks, "failures": failures}


def doubling_defect_formula(a: int, b: int, c: int, w: int, T: int) -> int:
    """Exact defect r(w,T) - r(2w,2T)/2 in {0,1}."""
    return formula_rank(a, b, c, w, T) - formula_rank(a, b, c, 2 * w, 2 * T) // 2


def doubling_defect_scan() -> Dict[str, object]:
    widths = [1, 2, 3, 4, 5, 6, 8]
    horizons = [0, 1, 2, 3, 4]
    checks = 0
    failures: List[Dict[str, object]] = []
    direct_rank_checks = 0
    direct_rank_failures: List[Dict[str, object]] = []
    formula_vs_predicate_failures: List[Dict[str, object]] = []
    defect0 = None
    defect1 = None
    for rule, (a, b, c), e in affine_rules():
        alpha = alpha_of(a, c)
        for w in widths:
            for T in horizons:
                r1 = formula_rank(a, b, c, w, T)
                r2 = formula_rank(a, b, c, 2 * w, 2 * T)
                defect = r1 - r2 // 2
                predicted = 1 if w >= alpha * T + 2 else 0
                checks += 1
                if defect not in (0, 1):
                    failures.append({"rule": rule, "w": w, "T": T,
                                     "defect": defect})
                if defect != predicted:
                    formula_vs_predicate_failures.append(
                        {"rule": rule, "w": w, "T": T, "defect": defect,
                         "predicted": predicted}
                    )
                direct_rank_checks += 2
                d1 = observability_rank_open(a, b, c, w, T)
                d2 = observability_rank_open(a, b, c, 2 * w, 2 * T)
                if (d1, d2) != (r1, r2):
                    direct_rank_failures.append(
                        {"rule": rule, "w": w, "T": T,
                         "direct": [d1, d2], "formula": [r1, r2]}
                    )
                if rule == 90 and (w, T) == (4, 1) and defect1 is None:
                    defect1 = {
                        "rule": 90, "w": w, "T": T,
                        "r_w_T": r1, "r_2w_2T": r2,
                        "defect": defect,
                        "normalized_w": r1, "normalized_2w_num": r2,
                        "normalized_2w_den": 2 * w,
                        "normalized_gap_is_one_over_w": True,
                    }
                if rule == 90 and (w, T) == (2, 1) and defect0 is None:
                    defect0 = {
                        "rule": 90, "w": w, "T": T,
                        "r_w_T": r1, "r_2w_2T": r2,
                        "defect": defect,
                    }
                # exact normalized-profile defect identity
                if Fraction(r1, w) - Fraction(r2, 2 * w) != Fraction(defect, w):
                    formula_vs_predicate_failures.append(
                        {"rule": rule, "w": w, "T": T,
                         "kind": "normalized_identity"}
                    )
    return {
        "checks": checks,
        "failures": failures,
        "formula_vs_predicate_failures": formula_vs_predicate_failures,
        "direct_rank_checks": direct_rank_checks,
        "direct_rank_failures": direct_rank_failures,
        "defect_0_witness": defect0,
        "defect_1_witness": defect1,
        "defect_predicate": "defect=1 iff w>=alpha*T+2; normalized gap=defect/w",
    }


def scaled_profile_tables() -> Dict[str, object]:
    rules = {"0": 204, "1": 102, "2": 90}
    parts = {}
    for rule in rules.values():
        p = affine_parts(rule)
        assert p is not None
        (a, b, c), e = p
        parts[rule] = (a, b, c)
    rhos = [(1, 4), (1, 2), (1, 1), (2, 1)]
    tables: Dict[str, object] = {}
    for rn, rd in rhos:
        rho = Fraction(rn, rd)
        table = {}
        for alpha_key, rule in rules.items():
            a, b, c = parts[rule]
            alpha = alpha_of(a, c)
            limit = min(Fraction(1), Fraction(alpha) * rho)
            rows = []
            for k in range(0, 11):
                w = 1 << k
                T = (rn * w) // rd  # floor(rho*w)
                r = formula_rank(a, b, c, w, T)
                profile = Fraction(r, w)
                gap = abs(profile - limit)
                rows.append(
                    {
                        "k": k,
                        "w": w,
                        "T": T,
                        "rank": r,
                        "normalized_num": profile.numerator,
                        "normalized_den": profile.denominator,
                        "limit_num": limit.numerator,
                        "limit_den": limit.denominator,
                        "gap_num": gap.numerator,
                        "gap_den": gap.denominator,
                    }
                )
            table[alpha_key] = rows
        tables[f"{rn}/{rd}"] = {
            "rho_num": rn,
            "rho_den": rd,
            "by_alpha": table,
        }
    return tables


def normalized_profile_limit_checks() -> Dict[str, object]:
    """Check exact finite-scale formula r(w,rho*w)/w = min(1,alpha*rho+2/w)."""
    rhos = [(1, 4), (1, 2), (1, 1), (2, 1)]
    checks = 0
    failures: List[Dict[str, object]] = []
    for rule, (a, b, c), e in affine_rules():
        alpha = alpha_of(a, c)
        for rn, rd in rhos:
            rho = Fraction(rn, rd)
            for k in range(0, 11):
                w = 1 << k
                if (rn * w) % rd != 0:
                    continue
                T = (rn * w) // rd
                r = formula_rank(a, b, c, w, T)
                expected = min(Fraction(1), rho * alpha + Fraction(2, w))
                checks += 1
                if Fraction(r, w) != expected:
                    failures.append(
                        {"rule": rule, "rho": [rn, rd], "k": k,
                         "got": [Fraction(r, w).numerator,
                                 Fraction(r, w).denominator],
                         "expected": [expected.numerator, expected.denominator]}
                    )
    return {"checks": checks, "failures": failures}


# ---------------------------------------------------------------------------
# H5 strong: ring decimation factor certificate and state dimensions
# ---------------------------------------------------------------------------

def ring_decimation_operator_scan() -> Dict[str, object]:
    widths = [2, 3, 4, 5, 6, 8, 9, 12, 16]
    checks = 0
    failures: List[Dict[str, object]] = []
    for rule, (a, b, c), e in affine_rules():
        for N in widths:
            for k in range(0, 5):
                d = 1 << k
                if d > N or N % d != 0:
                    continue
                m = N // d
                P = decimation_rows(N, k)
                A_N_d = mat_pow(ring_matrix(a, b, c, N), d)
                lhs = mat_mul_rows(P, A_N_d)  # (m x N)
                rhs = mat_mul_rows(ring_matrix(a, b, c, m), P)  # (m x N)
                checks += 1
                if not rows_equal(lhs, rhs):
                    failures.append({"rule": rule, "N": N, "k": k})
    return {"checks": checks, "failures": failures}


def ring_decimation_transition_factor_scan() -> Dict[str, object]:
    """Exact finite transition-table factor certificate on small rings."""
    widths = [2, 4, 6, 8]
    state_checks = 0
    failures: List[Dict[str, object]] = []
    fiber_checks = 0
    fiber_failures: List[Dict[str, object]] = []
    offset_checks = 0
    offset_failures: List[Dict[str, object]] = []
    naive_e_state_mismatches = 0
    naive_e_cases = 0
    naive_e_witness = None
    case_records: List[Dict[str, object]] = []
    for rule, (a, b, c), e in affine_rules():
        for N in widths:
            for k in range(1, 4):
                d = 1 << k
                if d > N or N % d != 0:
                    continue
                m = N // d
                P = decimation_rows(N, k)
                A_N = ring_matrix(a, b, c, N)
                A_N_d = mat_pow(A_N, d)
                A_m = ring_matrix(a, b, c, m)
                e_eff = effective_constant_after_doubling(a, b, c, e, k)
                offset_actual = affine_offset_vector(A_N, d, e)
                expected_offset = ((1 << N) - 1) if e_eff else 0
                offset_checks += 1
                if offset_actual != expected_offset:
                    offset_failures.append(
                        {"rule": rule, "N": N, "k": k,
                         "actual": offset_actual, "expected": expected_offset}
                    )
                # fiber surjectivity check on Phi
                fiber_counts: Dict[int, int] = {}
                for x in range(1 << N):
                    z = compress_by_rows(P, x)
                    fiber_counts[z] = fiber_counts.get(z, 0) + 1
                fiber_checks += 1
                if len(fiber_counts) != (1 << m) or set(fiber_counts.values()) != {
                    1 << (N - m)
                }:
                    fiber_failures.append({"rule": rule, "N": N, "k": k})
                all_ones_m = (1 << m) - 1
                naive_e_mismatch_this_case = 0
                for x in range(1 << N):
                    z = compress_by_rows(P, x)
                    y = mat_vec(A_N_d, x) ^ offset_actual
                    lhs = compress_by_rows(P, y)
                    rhs = mat_vec(A_m, z) ^ (all_ones_m if e_eff else 0)
                    state_checks += 1
                    if lhs != rhs:
                        failures.append({"rule": rule, "N": N, "k": k, "x": x})
                    # naive claim: affine constant unchanged across scales
                    rhs_naive = mat_vec(A_m, z) ^ (all_ones_m if e else 0)
                    if lhs != rhs_naive:
                        naive_e_mismatch_this_case += 1
                        naive_e_state_mismatches += 1
                        if rule == 15 and (N, k) == (4, 1) and naive_e_witness is None:
                            naive_e_witness = {
                                "rule": 15, "N": N, "k": k, "x": x,
                                "actual_decimated_state": lhs,
                                "same_constant_prediction": rhs_naive,
                                "effective_constant": e_eff,
                            }
                if naive_e_mismatch_this_case:
                    naive_e_cases += 1
                case_records.append(
                    {"rule": rule, "N": N, "k": k, "m": m,
                     "e_effective": e_eff,
                     "fiber_size": 1 << (N - m)}
                )
    return {
        "machine_definition": "Moore machine on GF(2)^N with next state T_N(x)=A_N x+e1 and decimated output Phi_{N,k}(x); decimated width-m machine has next state T_m^{e'}(z)=A_m z+e'1 and output z.  Enumerating every x checks the quotient transition table and output compatibility on all states.",
        "state_checks": state_checks,
        "failures": failures,
        "fiber_checks": fiber_checks,
        "fiber_failures": fiber_failures,
        "offset_checks": offset_checks,
        "offset_failures": offset_failures,
        "naive_e_state_mismatches": naive_e_state_mismatches,
        "naive_e_cases_with_mismatch": naive_e_cases,
        "naive_e_witness": naive_e_witness,
        "case_records": case_records,
    }


def ring_state_dimension_sequence() -> Dict[str, object]:
    N = 16
    records = []
    checks = 0
    failures: List[Dict[str, object]] = []
    for rule, (a, b, c), e in affine_rules():
        for k in range(0, 5):
            d = 1 << k
            m = N // d
            A_N_d = mat_pow(ring_matrix(a, b, c, N), d)
            rank_time_doubled = gf2_rank_rows(A_N_d, N)
            rank_decimated = gf2_rank_rows(ring_matrix(a, b, c, m), m)
            checks += 1
            if rank_time_doubled != d * rank_decimated:
                failures.append({"rule": rule, "k": k,
                                 "rank_time_doubled": rank_time_doubled,
                                 "d_times_rank_decimated": d * rank_decimated})
            records.append(
                {"rule": rule, "k": k, "decimated_width": m,
                 "decimated_state_count": 1 << m,
                 "rank_time_doubled": rank_time_doubled,
                 "rank_decimated": rank_decimated}
            )
    return {
        "checks": checks,
        "failures": failures,
        "decimated_widths_N16": [16, 8, 4, 2, 1],
        "state_counts_N16": [1 << 16, 1 << 8, 1 << 4, 1 << 2, 1 << 1],
        "records": records,
    }


# ---------------------------------------------------------------------------
# Within-alpha distinctions: b, e, orientation (exact finite table invariants)
# ---------------------------------------------------------------------------

def ring_affine_table_stats(a: int, b: int, c: int, e: int, N: int) -> Dict[str, object]:
    A = ring_matrix(a, b, c, N)
    const = ((1 << N) - 1) if e else 0
    transitions = [mat_vec(A, x) ^ const for x in range(1 << N)]
    indeg = [0] * (1 << N)
    for y in transitions:
        indeg[y] += 1
    fixed = sum(1 for x in range(1 << N) if transitions[x] == x)
    seen = [False] * (1 << N)
    cycle_counts: Dict[int, int] = {}
    for x in range(1 << N):
        if seen[x]:
            continue
        path: Dict[int, int] = {}
        cur = x
        idx = 0
        while cur not in path and not seen[cur]:
            path[cur] = idx
            idx += 1
            cur = transitions[cur]
        if cur in path:
            length = idx - path[cur]
            cycle_counts[length] = cycle_counts.get(length, 0) + 1
        for node in path:
            seen[node] = True
    return {
        "rank": gf2_rank_rows(A, N),
        "image_size": sum(1 for v in indeg if v > 0),
        "indegree_zero_count": sum(1 for v in indeg if v == 0),
        "fixed_points": fixed,
        "cycle_counts": [[k, cycle_counts[k]] for k in sorted(cycle_counts)],
    }


def within_alpha_evidence() -> Dict[str, object]:
    stats: Dict[str, object] = {}
    for rule, (a, b, c), e in affine_rules():
        stats[str(rule)] = {
            f"N{N}": ring_affine_table_stats(a, b, c, e, N) for N in (3, 4)
        }
    b_witnesses = {
        "alpha0_b0_vs_b1": {
            "rule_b0": 0, "rule_b1": 204, "N": 3,
            "b0": stats["0"]["N3"], "b1": stats["204"]["N3"],
        },
        "alpha1_b0_vs_b1": {
            "rule_b0": 170, "rule_b1": 102, "N": 4,
            "b0": stats["170"]["N4"], "b1": stats["102"]["N4"],
        },
        "alpha2_b0_vs_b1": {
            "rule_b0": 90, "rule_b1": 150, "N": 4,
            "b0": stats["90"]["N4"], "b1": stats["150"]["N4"],
        },
    }
    e_witnesses = {
        "alpha0_e0_vs_e1": {
            "rule_e0": 204, "rule_e1": 51, "N": 3,
            "e0": stats["204"]["N3"], "e1": stats["51"]["N3"],
        },
        "alpha1_e0_vs_e1": {
            "rule_e0": 170, "rule_e1": 85, "N": 3,
            "e0": stats["170"]["N3"], "e1": stats["85"]["N3"],
        },
        "alpha2_e0_vs_e1": {
            "rule_e0": 150, "rule_e1": 105, "N": 3,
            "e0": stats["150"]["N3"], "e1": stats["105"]["N3"],
        },
    }
    # reflection symmetry (a,c) <-> (c,a): J A J = A'
    pairs = [(60, 102), (240, 170), (15, 85), (195, 153)]
    refl_checks = 0
    refl_failures: List[Dict[str, object]] = []
    for N in (3, 4, 5, 8):
        J = [1 << (N - 1 - i) for i in range(N)]
        for r1, r2 in pairs:
            p1 = affine_parts(r1)
            p2 = affine_parts(r2)
            assert p1 is not None and p2 is not None
            (a1, b1, c1), e1 = p1
            (a2, b2, c2), e2 = p2
            A1 = ring_matrix(a1, b1, c1, N)
            A2 = ring_matrix(a2, b2, c2, N)
            lhs = mat_mul_rows(mat_mul_rows(J, A1), J)
            refl_checks += 1
            if not rows_equal(lhs, A2) or e1 != e2:
                refl_failures.append({"pair": [r1, r2], "N": N})
    # decimation subtypes by effective affine constant after time doubling
    subtype_map = []
    for rule, (a, b, c), e in affine_rules():
        s = constant_survival_parity(a, b, c)
        e2 = effective_constant_after_doubling(a, b, c, e, 1)
        subtype_map.append(
            {
                "rule": rule,
                "alpha": alpha_of(a, c),
                "a": a, "b": b, "c": c, "e": e, "s": s,
                "e_after_2step": e2,
                "rule_after_2step": rule_of_parts(a, b, c, e2),
            }
        )
    return {
        "ring_table_stats_N3_N4": stats,
        "b_witnesses": b_witnesses,
        "e_witnesses": e_witnesses,
        "reflection_checks": refl_checks,
        "reflection_failures": refl_failures,
        "decimation_subtypes": subtype_map,
    }


# ---------------------------------------------------------------------------
# Refutations / concrete counterexamples
# ---------------------------------------------------------------------------

def refutation_witnesses() -> List[Dict[str, object]]:
    out: List[Dict[str, object]] = []

    # RF1: naive Frobenius identity on finite open block fails for two-sided rules
    A = mat_pow(open_matrix(1, 0, 1, 4), 2)
    naive = naive_shift_power_open(1, 0, 1, 4, 1)
    delta = [x ^ y for x, y in zip(A, naive)]
    out.append(
        {
            "id": "RF1",
            "status": "refuted",
            "statement": "A_w^{2^k} = a L_w^{2^k}+b I+c R_w^{2^k} holds on every finite open block.",
            "witness": {
                "rule": 90, "a": 1, "b": 0, "c": 1, "w": 4, "k": 1,
                "anomaly_support": support_pairs(delta),
                "anomaly_independent_of_b_and_e": True,
            },
            "qualification": "Holds for alpha<=1 open blocks; fails for two-sided alpha=2.",
        }
    )

    # RF2: affine constant e preserved under dyadic time doubling
    technique = effective_constant_after_doubling(1, 0, 0, 1, 1)
    out.append(
        {
            "id": "RF2",
            "status": "refuted",
            "statement": "The affine constant e is preserved under dyadic time doubling on a ring/line.",
            "witness": {
                "rule": 15, "a": 1, "b": 0, "c": 0, "e": 1, "s": 1, "k": 1,
                "effective_constant_after_2steps": technique,
                "image_rule": rule_of_parts(1, 0, 0, technique),
                "expected_image_rule_if_preserved": 15,
            },
            "qualification": "e persists iff s=a+b+c is 0 mod 2; for s=1, e cancels for every k>=1.",
        }
    )

    # RF3: exact dyadic rank-profile invariance
    r_4_1 = formula_rank(1, 0, 1, 4, 1)
    r_8_2 = formula_rank(1, 0, 1, 8, 2)
    out.append(
        {
            "id": "RF3",
            "status": "refuted",
            "statement": "The rank profile is exactly invariant under dyadic scaling: r(2w,2T)=2 r(w,T).",
            "witness": {
                "rule": 90, "w": 4, "T": 1,
                "r_w_T": r_4_1,
                "two_times_r_w_T": 2 * r_4_1,
                "r_2w_2T": r_8_2,
                "defect": r_4_1 - r_8_2 // 2,
            },
            "qualification": "Defect is 0 or 1 bit and is 1 iff w>=alpha*T+2; normalized profile is asymptotic only.",
        }
    )

    # RF4: strong dynamics recurrence for finite open-block boundary transducer
    P = decimation_rows(4, 1)
    retained_sites = [0, 2]
    right_port = 3
    out.append(
        {
            "id": "RF4",
            "status": "refuted",
            "statement": "The time-doubled/decimated effective dynamics is the same rule on the decimated lattice for the finite open-block boundary transducer.",
            "witness": {
                "rule": 90, "w": 4, "k": 1, "d": 2,
                "anomaly_support": support_pairs(delta),
                "decimated_sites": retained_sites,
                "right_boundary_port": right_port,
                "right_port_retained": right_port in retained_sites,
            },
            "qualification": "For ring/line commuting shifts the exact factor identity holds; for open blocks boundary terms and port placement break it.",
        }
    )

    # RF5: within-alpha dynamical equivalence
    w = within_alpha_evidence()
    b1 = w["b_witnesses"]["alpha1_b0_vs_b1"]
    e2 = w["e_witnesses"]["alpha2_e0_vs_e1"]
    out.append(
        {
            "id": "RF5",
            "status": "refuted",
            "statement": "All rules in one alpha class have isomorphic transition tables (same dynamics up to state relabeling).",
            "witness": {
                "b_witness_rule170_vs_102_ringN4": b1,
                "e_witness_rule150_vs_105_ringN3": e2,
            },
            "qualification": "Rank profile depends only on alpha; b and e change the transition table.",
        }
    )

    # RF6: decimated ring class preservation without small-ring caveat
    A2 = ring_matrix(1, 0, 1, 2)
    A3 = ring_matrix(1, 0, 1, 3)
    out.append(
        {
            "id": "RF6",
            "status": "refuted",
            "statement": "Decimating a two-sided ring to any decimated width preserves its nondegenerate operator class.",
            "witness": {
                "rule": 90,
                "ring_width_2_matrix": A2,
                "ring_width_2_rank": gf2_rank_rows(A2, 2),
                "ring_width_3_rank": gf2_rank_rows(A3, 3),
                "explanation": "At width 1 or 2 the left and right neighbours coincide, so a S^{-1}+c S^{+1} collapses (Rule 90 becomes the zero map at width 2).",
            },
            "qualification": "Same formal rule (a,b,c) is preserved, but the operator class requires decimated ring width m>=3 to avoid neighbour collision.",
        }
    )
    return out


# ---------------------------------------------------------------------------
# Top-level deterministic runner
# ---------------------------------------------------------------------------

def classification() -> Dict[str, object]:
    rules = []
    alpha_classes: Dict[str, List[int]] = {"0": [], "1": [], "2": []}
    for rule, (a, b, c), e in affine_rules():
        alpha = alpha_of(a, c)
        s = constant_survival_parity(a, b, c)
        rules.append(
            {
                "rule": rule, "a": a, "b": b, "c": c, "e": e,
                "alpha": alpha, "s": s,
                "linear_part_class": linear_part_class(a, b, c),
            }
        )
        alpha_classes[str(alpha)].append(rule)
    return {
        "affine_rules": rules,
        "rule_count": len(rules),
        "alpha_classes": alpha_classes,
    }


def run_all() -> Dict[str, object]:
    frob_ring = frobenius_ring_checks()
    frob_line = frobenius_line_checks()
    open_anom = open_block_anomaly_scan()
    open_offset = open_block_affine_offset_scan()
    rank_scan = rank_formula_scan()
    defect_scan = doubling_defect_scan()
    scaled = scaled_profile_tables()
    limit_scan = normalized_profile_limit_checks()
    ring_op = ring_decimation_operator_scan()
    ring_tf = ring_decimation_transition_factor_scan()
    state_dim = ring_state_dimension_sequence()
    within = within_alpha_evidence()
    refs = refutation_witnesses()

    summary = {
        "frobenius_ring_operator_checks": frob_ring["ring_operator_checks"],
        "frobenius_ring_operator_failures": len(frob_ring["ring_operator_failures"]),
        "frobenius_line_support_checks": frob_line["line_support_checks"],
        "frobenius_line_support_failures": len(frob_line["line_support_failures"]),
        "open_zero_anomaly_checks": open_anom["zero_anomaly_checks"],
        "open_zero_anomaly_failures": len(open_anom["zero_anomaly_failures"]),
        "open_two_sided_anomaly_checks": open_anom["two_sided_anomaly_checks"],
        "open_two_sided_anomaly_pattern_failures": len(
            open_anom["two_sided_anomaly_pattern_failures"]
        ),
        "open_two_sided_k1_checks": open_anom["two_sided_k1_formula_checks"],
        "open_two_sided_k1_failures": len(
            open_anom["two_sided_k1_formula_failures"]
        ),
        "open_affine_offset_checks": open_offset["checks"],
        "open_affine_offset_mismatch_count": open_offset["mismatch_count"],
        "rank_formula_checks": rank_scan["checks"],
        "rank_formula_failures": len(rank_scan["failures"]),
        "doubling_defect_checks": defect_scan["checks"],
        "doubling_defect_failures": len(defect_scan["failures"]),
        "doubling_defect_predicate_failures": len(
            defect_scan["formula_vs_predicate_failures"]
        ),
        "doubling_direct_rank_checks": defect_scan["direct_rank_checks"],
        "doubling_direct_rank_failures": len(defect_scan["direct_rank_failures"]),
        "normalized_limit_checks": limit_scan["checks"],
        "normalized_limit_failures": len(limit_scan["failures"]),
        "ring_decimation_operator_checks": ring_op["checks"],
        "ring_decimation_operator_failures": len(ring_op["failures"]),
        "ring_transition_state_checks": ring_tf["state_checks"],
        "ring_transition_failures": len(ring_tf["failures"]),
        "ring_fiber_checks": ring_tf["fiber_checks"],
        "ring_fiber_failures": len(ring_tf["fiber_failures"]),
        "ring_offset_checks": ring_tf["offset_checks"],
        "ring_offset_failures": len(ring_tf["offset_failures"]),
        "ring_naive_e_state_mismatches": ring_tf["naive_e_state_mismatches"],
        "ring_naive_e_cases_with_mismatch": ring_tf["naive_e_cases_with_mismatch"],
        "state_dimension_checks": state_dim["checks"],
        "state_dimension_failures": len(state_dim["failures"]),
        "reflection_checks": within["reflection_checks"],
        "reflection_failures": len(within["reflection_failures"]),
        "refutation_count": len(refs),
    }

    return {
        "lane": "round9_renorm_selfsimilar",
        "model": {
            "rule_convention": "f_R(l,c,h)=(R>>(4*l+2*c+h))&1",
            "affine_rule_count": 16,
            "alpha_partition": "alpha=a+c in {0,1,2}",
            "open_block_interface": "ghost cells x_{t,-1}=u_L, x_{t,w}=u_R; current-edge pair y_t=(x_{t,0},x_{t,w-1}); all rows initial set; horizon t=0..T",
            "arithmetic": "exact GF(2)/integer/Fraction; no sampling or floating point",
            "cost_units_kept_separate": [
                "state_dimension", "state_count", "state_bits=ceil(log2 q)",
                "alphabet_bits", "table_entries", "program_bits",
                "interface_bits_per_step", "clock_bits", "encoder_table_cost",
            ],
            "scalar_cost_used": False,
        },
        "summary": summary,
        "classification": classification(),
        "frobenius": {
            "theorem": "On a GF(2)-algebra with commuting bilateral shifts L,R (LR=RL=I) and a,b,c in GF(2), A=aL+bI+cR satisfies A^{2^k}=a L^{2^k}+b I+c R^{2^k} for all k>=0; in particular coefficients satisfy (a^{2^k},b^{2^k},c^{2^k})=(a,b,c).",
            "ring_checks": frob_ring,
            "line_checks": frob_line,
            "open_block_anomaly": open_anom,
            "open_block_affine_offset": open_offset,
        },
        "h5_weak": {
            "rank_formula_scan": rank_scan,
            "doubling_defect_scan": defect_scan,
            "scaled_profile_tables": scaled,
            "normalized_limit_checks": limit_scan,
        },
        "h5_strong": {
            "ring_decimation_operator": ring_op,
            "ring_decimation_transition_factor": ring_tf,
            "ring_state_dimension_sequence": state_dim,
        },
        "within_alpha": within,
        "refutations": refs,
    }


if __name__ == "__main__":
    import json

    print(json.dumps(run_all(), indent=2, sort_keys=True))
