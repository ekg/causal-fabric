#!/usr/bin/env python3
"""
W9-D exact lab: common convex-presheaf comparison structure for CTX/CNS,
exact tree/cycle gluing checks, and an exact two-parameter CNS
causal-separability diamond with a same-support witness.

Standard library only.  All arithmetic is exact:
  * Fraction for rational numbers;
  * Q2 for a + b*sqrt(2) with a,b in Q.
No floating point is used anywhere.

The lab writes results.json next to this file.  It does not consult any
network, clock, random source, or prior results file.
"""

from fractions import Fraction as F
from itertools import product
import json
import os

# ---------------------------------------------------------------------------
# Exact arithmetic in Q(sqrt(2))
# ---------------------------------------------------------------------------


class Q2:
    __slots__ = ("a", "b")

    def __init__(self, a=0, b=0):
        self.a = a if isinstance(a, F) else F(a)
        self.b = b if isinstance(b, F) else F(b)

    def __add__(self, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return Q2(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __sub__(self, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return Q2(self.a - o.a, self.b - o.b)

    def __rsub__(self, o):
        return Q2(o) - self

    def __neg__(self):
        return Q2(-self.a, -self.b)

    def __mul__(self, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return Q2(self.a * o.a + 2 * self.b * o.b,
                  self.a * o.b + self.b * o.a)

    __rmul__ = __mul__

    def __truediv__(self, o):
        o = o if isinstance(o, Q2) else Q2(o)
        den = o.a * o.a - 2 * o.b * o.b
        if den == 0:
            raise ZeroDivisionError("division by zero in Q(sqrt(2))")
        return Q2((self.a * o.a - 2 * self.b * o.b) / den,
                  (self.b * o.a - self.a * o.b) / den)

    def __eq__(self, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return self.a == o.a and self.b == o.b

    def __hash__(self):
        return hash((self.a, self.b))

    def is_zero(self):
        return self.a == 0 and self.b == 0

    def sign(self):
        """Exact sign in {-1, 0, 1}."""
        a, b = self.a, self.b
        if a == 0 and b == 0:
            return 0
        if a >= 0 and b >= 0:
            return 1
        if a <= 0 and b <= 0:
            return -1
        if a > 0:  # b < 0: sign of a - |b| sqrt(2)
            return 1 if a * a > 2 * b * b else (-1 if a * a < 2 * b * b else 0)
        # a < 0, b > 0: sign of b sqrt(2) - |a|
        return 1 if 2 * b * b > a * a else (-1 if 2 * b * b < a * a else 0)

    def __lt__(self, o):
        return (self - o).sign() < 0

    def __le__(self, o):
        return (self - o).sign() <= 0

    def __repr__(self):
        return "Q2(%s,%s)" % (self.a, self.b)


ZERO = Q2(0)
ONE = Q2(1)
QUARTER = Q2(F(1, 4))
SQRT2 = Q2(0, 1)
INV_SQRT2 = Q2(0, F(1, 2))  # 1/sqrt(2) = sqrt(2)/2


def q2(x):
    return x if isinstance(x, Q2) else Q2(x)


def q2s(x):
    """JSON-friendly exact representation of a Q2."""
    return {"a": str(x.a), "b": str(x.b)}


def leq_one(x):
    """Exact x <= 1 for x in Q2."""
    return (ONE - x).sign() >= 0


def abs_q2(x):
    return x if x.sign() >= 0 else -x


# ---------------------------------------------------------------------------
# Four-qubit Pauli algebra on slots (A1, A2, B1, B2)
# ---------------------------------------------------------------------------

I, X, Y, Z = 0, 1, 2, 3
PNAMES = "IXYZ"

# single-qubit product table: (p, q) -> (phase power of i mod 4, result)
MUL1 = {
    (I, I): (0, I), (I, X): (0, X), (I, Y): (0, Y), (I, Z): (0, Z),
    (X, I): (0, X), (X, X): (0, I), (X, Y): (1, Z), (X, Z): (3, Y),
    (Y, I): (0, Y), (Y, X): (3, Z), (Y, Y): (0, I), (Y, Z): (1, X),
    (Z, I): (0, Z), (Z, X): (1, Y), (Z, Y): (3, X), (Z, Z): (0, I),
}

I4 = (I, I, I, I)
# T1 = Z^{A2} Z^{B1}, T2 = Z^{A1} X^{B1} Z^{B2}  (OCB Eq. (7))
T1 = (I, Z, Z, I)
T2 = (Z, I, X, Z)


def mul_monomial(k1, k2):
    """Multiply two Pauli monomials: returns (phase mod 4, key)."""
    ph = 0
    out = []
    for p, q in zip(k1, k2):
        dp, r = MUL1[(p, q)]
        ph = (ph + dp) % 4
        out.append(r)
    return ph, tuple(out)


def ipow(p):
    """i^p as a complex pair of Q2: (real, imag)."""
    table = [(ONE, ZERO), (ZERO, ONE), (-ONE, ZERO), (ZERO, -ONE)]
    return table[p % 4]


def cadd(x, y):
    return (x[0] + y[0], x[1] + y[1])


def cmul(x, y):
    return (x[0] * y[0] - x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def poly_mul(P, Q):
    """Multiply two Pauli polynomials with complex Q2 coefficients.

    P, Q map key -> (re, im).  Returns the same representation.
    """
    R = {}
    for k1, c1 in P.items():
        for k2, c2 in Q.items():
            ph, k = mul_monomial(k1, k2)
            val = cmul(cmul(c1, c2), ipow(ph))
            if k in R:
                R[k] = cadd(R[k], val)
            else:
                R[k] = val
    return {k: v for k, v in R.items() if not (v[0].is_zero() and v[1].is_zero())}


def real_poly(d):
    """View dict key->Q2 as complex pairs; return dict key->(Q2, ZERO)."""
    return {k: (q2(v), ZERO) for k, v in d.items()}


def to_real_dict(P):
    """Assert imaginary parts are zero and return dict key->Q2."""
    out = {}
    for k, (re, im) in P.items():
        if not im.is_zero():
            raise AssertionError("nonzero imaginary part in %r: %s" % (k, im))
        if not re.is_zero():
            out[k] = re
    return out


def poly_add_real(P, Q):
    R = dict(P)
    for k, v in Q.items():
        R[k] = R.get(k, Q2(0)) + v
    return {k: v for k, v in R.items() if not v.is_zero()}


def support(d):
    return sorted(k for k, v in d.items() if not v.is_zero())


def key_str(k):
    return PNAMES[k[0]] + PNAMES[k[1]] + PNAMES[k[2]] + PNAMES[k[3]]


def term_label(k):
    """OCB Appendix .3 allowed-term classification of a Pauli key."""
    a1, a2, b1, b2 = (x != I for x in k)
    if not (a1 or a2 or b1 or b2):
        return "identity"
    if (not a1) and a2 and b1 and (not b2):
        return "A_preceq_B:A2B1"
    if a1 and a2 and b1 and (not b2):
        return "A_preceq_B:A1A2B1"
    if a1 and (not a2) and (not b1) and b2:
        return "B_preceq_A:A1B2"
    if a1 and (not a2) and b1 and b2:
        return "B_preceq_A:A1B1B2"
    if a1 and (not a2) and (not b1) and (not b2):
        return "non_signalling:A1"
    if (not a1) and (not a2) and b1 and (not b2):
        return "non_signalling:B1"
    if a1 and (not a2) and b1 and (not b2):
        return "non_signalling:A1B1"
    return None


def W_ab(a, b):
    """W(a,b) = (1/4)[I + a T1 + b T2] as key -> Q2 (zero terms omitted)."""
    a = q2(a)
    b = q2(b)
    d = {I4: QUARTER, T1: a * QUARTER, T2: b * QUARTER}
    return {k: v for k, v in d.items() if not v.is_zero()}


def trace_inner(W, M):
    """Exact Tr(W M) = 16 * sum_k W_k M_k for Pauli-basis dicts."""
    s = ZERO
    for k, v in W.items():
        if k in M:
            s = s + v * M[k]
    return s * Q2(16)


def trace_out(W, keep):
    """Exact partial trace of a Pauli dict; keep is a 4-tuple of bools."""
    out = {}
    for k, c in W.items():
        fac = 1
        ok = True
        nk = [I, I, I, I]
        for i in range(4):
            if keep[i]:
                nk[i] = k[i]
            else:
                if k[i] != I:
                    ok = False
                    break
                fac *= 2
        if not ok:
            continue
        nk = tuple(nk)
        out[nk] = out.get(nk, ZERO) + c * Q2(fac)
    return {k: v for k, v in out.items() if not v.is_zero()}


# ---------------------------------------------------------------------------
# OCB protocol (Appendix .5) in the Pauli basis
# ---------------------------------------------------------------------------


def xi_poly(x, a):
    """CJ operator M = (1/4)(I + (-1)^x Z^{A1})(I + (-1)^a Z^{A2})."""
    sx = 1 if x == 0 else -1
    sa = 1 if a == 0 else -1
    return {
        (I, I, I, I): Q2(F(1, 4)),
        (Z, I, I, I): Q2(F(sx, 4)),
        (I, Z, I, I): Q2(F(sa, 4)),
        (Z, Z, I, I): Q2(F(sx * sa, 4)),
    }


def eta1_poly(y, b):
    """(1/2)(I + (-1)^y Z^{B1}) tensor rho^{B2}, rho = I/2."""
    sy = 1 if y == 0 else -1
    return {
        (I, I, I, I): Q2(F(1, 4)),
        (I, I, Z, I): Q2(F(sy, 4)),
    }


def eta2_poly(y, b):
    """(1/4)(I + (-1)^y X^{B1})(I + (-1)^{b+y} Z^{B2})."""
    sy = 1 if y == 0 else -1
    sz = 1 if (b + y) % 2 == 0 else -1
    return {
        (I, I, I, I): Q2(F(1, 4)),
        (I, I, X, I): Q2(F(sy, 4)),
        (I, I, I, Z): Q2(F(sz, 4)),
        (I, I, X, Z): Q2(F(sy * sz, 4)),
    }


def tensor_ab(xi, eta):
    """Tensor of an A-slot polynomial and a B-slot polynomial."""
    out = {}
    for ka, ca in xi.items():
        for kb, cb in eta.items():
            key = (ka[0], ka[1], kb[2], kb[3])
            out[key] = out.get(key, ZERO) + ca * cb
    return out


def protocol_stats(W):
    """Exact OCB/GYNI protocol outcome probabilities and p_succ."""
    probs = {}
    normalized = True
    for a in (0, 1):
        for b in (0, 1):
            for bp in (0, 1):
                tot = ZERO
                for x in (0, 1):
                    for y in (0, 1):
                        xi = xi_poly(x, a)
                        eta = eta1_poly(y, b) if bp == 1 else eta2_poly(y, b)
                        M = tensor_ab(xi, eta)
                        v = trace_inner(W, M)
                        probs[(x, y, a, b, bp)] = v
                        tot = tot + v
                if tot != ONE:
                    normalized = False
    p_x_eq_b = ZERO
    for a in (0, 1):
        for b in (0, 1):
            for y in (0, 1):
                p_x_eq_b = p_x_eq_b + probs[(b, y, a, b, 0)]
    p_x_eq_b = p_x_eq_b / Q2(4)
    p_y_eq_a = ZERO
    for a in (0, 1):
        for b in (0, 1):
            for x in (0, 1):
                p_y_eq_a = p_y_eq_a + probs[(x, a, a, b, 1)]
    p_y_eq_a = p_y_eq_a / Q2(4)
    p_succ = (p_x_eq_b + p_y_eq_a) / Q2(2)
    return {
        "normalized": normalized,
        "n_outcome_probabilities": len(probs),
        "all_probabilities_nonnegative": all(v.sign() >= 0 for v in probs.values()),
        "P_x_eq_b_given_bp0": q2s(p_x_eq_b),
        "P_y_eq_a_given_bp1": q2s(p_y_eq_a),
        "p_succ": q2s(p_succ),
    }, p_succ


# ---------------------------------------------------------------------------
# CNS block: exact two-parameter diamond, same-support pair, equal-reduction segment
# ---------------------------------------------------------------------------


def cns_block():
    # Monomial identities T1^2 = T2^2 = I, T1 T2 = - T2 T1.
    ph11, k11 = mul_monomial(T1, T1)
    ph22, k22 = mul_monomial(T2, T2)
    ph12, k12 = mul_monomial(T1, T2)
    ph21, k21 = mul_monomial(T2, T1)
    t1_sq = (ph11 == 0 and k11 == I4)
    t2_sq = (ph22 == 0 and k22 == I4)
    anticommute = (k12 == k21 and (ph12 - ph21) % 4 == 2)

    # (a T1 + b T2)^2 = (a^2+b^2) I on sample points, via polynomial product.
    samples = [(F(1, 2), F(1, 2)), (F(3, 5), F(3, 5)),
               (F(1), F(0)), (F(0), F(1)), (F(2, 3), F(1, 3))]
    square_checks = []
    for a, b in samples:
        U = {T1: Q2(a), T2: Q2(b)}
        U2 = to_real_dict(poly_mul(real_poly(U), real_poly(U)))
        expected = {I4: Q2(a * a + b * b)}
        square_checks.append(U2 == expected)

    # Validity / one-way / diamond classification on rational sample points.
    test_points = [
        (F(0), F(0)), (F(1), F(0)), (F(0), F(1)),
        (F(1, 2), F(1, 2)), (F(3, 5), F(3, 5)), (F(2, 3), F(2, 3)),
        (F(3, 4), F(0)), (F(1, 2), F(1, 4)), (F(3, 4), F(3, 4)),
        (F(1), F(1)), (F(-1, 2), F(1, 2)), (F(-1), F(0)),
    ]
    classification = []
    for a, b in test_points:
        A = Q2(a)
        B = Q2(b)
        valid = leq_one(A * A + B * B)
        diamond = leq_one(abs_q2(A) + abs_q2(B))
        in_a_preceq_b = (b == 0 and valid)
        in_b_preceq_a = (a == 0 and valid)
        classification.append({
            "a": str(a), "b": str(b),
            "valid_process": valid,
            "a_sq_plus_b_sq": q2s(A * A + B * B),
            "in_A_preceq_B_cone": in_a_preceq_b,
            "in_B_preceq_A_cone": in_b_preceq_a,
            "causally_separable_diamond": diamond,
            "note": ("diamond criterion applies to valid processes; "
                     "for invalid points it is recorded for reference only"),
        })

    # Named processes.
    W_OCB = W_ab(INV_SQRT2, INV_SQRT2)
    W_pinch = W_ab(INV_SQRT2, Q2(0))
    W_sep = W_ab(Q2(F(1, 2)), Q2(F(1, 2)))
    W_oneA = W_ab(ONE, ZERO)   # (1/4)(I + T1), A<=B boundary
    W_oneB = W_ab(ZERO, ONE)   # (1/4)(I + T2), B<=A boundary
    W_mix = W_ab(ZERO, ZERO)   # (1/4) I, non-signalling

    stats = {}
    pvals = {}
    for name, W in [("W_OCB", W_OCB), ("W_pinch", W_pinch), ("W_sep", W_sep),
                    ("W_oneA", W_oneA), ("W_oneB", W_oneB), ("W_mix", W_mix)]:
        st, p = protocol_stats(W)
        stats[name] = st
        pvals[name] = p

    # Formula p_succ(a,b) = 1/2 + (a+b)/4 on a grid of rational valid points.
    formula_points = [(F(0), F(0)), (F(1), F(0)), (F(0), F(1)),
                      (F(1, 2), F(1, 2)), (F(3, 5), F(3, 5)),
                      (F(2, 3), F(2, 3)), (F(1, 2), F(1, 4)),
                      (F(-1, 2), F(1, 4))]
    formula_checks = []
    for a, b in formula_points:
        st, p = protocol_stats(W_ab(a, b))
        predicted = Q2(F(1, 2)) + (Q2(a) + Q2(b)) * QUARTER
        formula_checks.append({
            "a": str(a), "b": str(b),
            "p_succ": q2s(p),
            "predicted_1_2_plus_a_plus_b_over_4": q2s(predicted),
            "matches": (p == predicted) and st["normalized"],
        })

    # Same-support pair.
    sup_sep = support(W_sep)
    sup_ocb = support(W_OCB)
    sup_pinch = support(W_pinch)
    same_support = (sup_sep == sup_ocb)
    # Label + coefficient dictionaries.
    def poly_json(W):
        return [{"key": key_str(k), "label": term_label(k), "coeff": q2s(v)}
                for k, v in sorted(W.items())]
    forbidden = [key_str(k) for k in support(W_OCB) if term_label(k) is None]

    # Explicit separable decomposition of W_sep:
    # W_sep = (1/2) W_oneA + (1/2) W_oneB.
    decomp = poly_add_real({k: v * Q2(F(1, 2)) for k, v in W_oneA.items()},
                           {k: v * Q2(F(1, 2)) for k, v in W_oneB.items()})
    decomp_ok = (decomp == W_sep)

    # Proper-lab reductions: all W(a,b) have equal reductions I^{A1A2}, I^{B1B2}.
    keepA = (True, True, False, False)
    keepB = (False, False, True, True)
    red = {}
    for name, W in [("W_OCB", W_OCB), ("W_sep", W_sep), ("W_pinch", W_pinch)]:
        ra = trace_out(W, keepA)
        rb = trace_out(W, keepB)
        red[name] = {
            "reduction_A": [[key_str(k), q2s(v)] for k, v in sorted(ra.items())],
            "reduction_B": [[key_str(k), q2s(v)] for k, v in sorted(rb.items())],
        }
    redA_ok = all(trace_out(W, keepA) == {I4: ONE}
                  for W in (W_OCB, W_sep, W_pinch))
    redB_ok = all(trace_out(W, keepB) == {I4: ONE}
                  for W in (W_OCB, W_sep, W_pinch))

    # Equal-reduction segment W_t = (1-t) W_pinch + t W_OCB = W(1/sqrt2, t/sqrt2).
    # Threshold t* = sqrt(2) - 1 exactly (Q2(0,1) - 1 = -1 + sqrt2).
    t_star = SQRT2 - ONE
    t_points = [Q2(0), Q2(F(2, 5)), t_star, Q2(F(1, 2)), Q2(1)]
    segment = []
    for t in t_points:
        W = W_ab(INV_SQRT2, t * INV_SQRT2)
        # convex-combination identity check
        lhs = {k: v for k, v in
               poly_add_real({kk: vv * (ONE - t) for kk, vv in W_pinch.items()},
                             {kk: vv * t for kk, vv in W_OCB.items()}).items()}
        st, p = protocol_stats(W)
        a = INV_SQRT2
        b = t * INV_SQRT2
        segment.append({
            "t": q2s(t),
            "matches_convex_combination_of_pinch_and_OCB": (lhs == W),
            "valid_process": leq_one(a * a + b * b),
            "causally_separable_diamond": leq_one(abs_q2(a) + abs_q2(b)),
            "p_succ": q2s(p),
            "p_succ_gt_3_4": (p - Q2(F(3, 4))).sign() > 0,
            "p_succ_eq_3_4": (p == Q2(F(3, 4))),
        })
    threshold_checks = {
        "t_star": q2s(t_star),
        "t_star_approx_note": "sqrt(2)-1 ~ 0.41421356 (exact Q2(-1,1))",
        "W_at_t_star_causally_separable_boundary": next(
            row["causally_separable_diamond"] for row in segment
            if row["t"] == q2s(t_star)),
        "W_at_t_star_p_succ_eq_3_4": next(
            row["p_succ_eq_3_4"] for row in segment
            if row["t"] == q2s(t_star)),
        "for_t_gt_t_star_p_succ_gt_3_4": all(
            row["p_succ_gt_3_4"] for row in segment
            if row["t"] != q2s(t_star)
            and (Q2(row["t"]["a"], row["t"]["b"]) - t_star).sign() > 0),
        "for_t_lt_t_star_separable": all(
            row["causally_separable_diamond"] for row in segment
            if (Q2(row["t"]["a"], row["t"]["b"]) - t_star).sign() < 0),
    }

    return {
        "finding": (
            "Exact two-parameter causal-separability diamond for "
            "W(a,b)=(1/4)[I+a T1+b T2] in the declared two-lab finite-"
            "dimensional process class: valid iff a^2+b^2 <= 1; in A<=B "
            "cone iff b=0 and valid; in B<=A cone iff a=0 and valid; "
            "causally separable iff |a|+|b| <= 1.  W_sep=W(1/2,1/2) "
            "and W_OCB=W(1/sqrt2,1/sqrt2) are both valid and have the "
            "same Hilbert-Schmidt support {I,T1,T2} and the same proper-lab "
            "reductions, yet W_sep is causally separable and W_OCB is not."
        ),
        "T1_key": key_str(T1),
        "T2_key": key_str(T2),
        "T1_T2_relations": {
            "T1_sq_I": t1_sq, "T2_sq_I": t2_sq,
            "anticommute": anticommute,
            "T1_times_T2_key": key_str(k12),
            "T1_times_T2_phase_power": ph12,
            "T2_times_T1_phase_power": ph21,
        },
        "square_identity_checks": all(square_checks),
        "classification_grid": classification,
        "named_processes": {
            name: {
                "pauli_terms": poly_json(W),
                "protocol": stats[name],
                "support": [key_str(k) for k in support(W)],
            }
            for name, W in [("W_OCB", W_OCB), ("W_pinch", W_pinch),
                            ("W_sep", W_sep), ("W_oneA", W_oneA),
                            ("W_oneB", W_oneB), ("W_mix", W_mix)]
        },
        "p_succ_formula_checks": formula_checks,
        "p_succ_formula_all_match": all(r["matches"] for r in formula_checks),
        "same_support_pair": {
            "W_sep_support": [key_str(k) for k in sup_sep],
            "W_OCB_support": [key_str(k) for k in sup_ocb],
            "W_pinch_support": [key_str(k) for k in sup_pinch],
            "W_sep_and_W_OCB_same_support": same_support,
            "W_OCB_valid_process": leq_one(INV_SQRT2 * INV_SQRT2
                                          + INV_SQRT2 * INV_SQRT2),
            "W_sep_valid_process": leq_one(Q2(F(1, 2)) * Q2(F(1, 2))
                                          + Q2(F(1, 2)) * Q2(F(1, 2))),
            "W_sep_coeffs": [q2s(W_sep[k]) for k in sup_sep],
            "W_OCB_coeffs": [q2s(W_OCB[k]) for k in sup_ocb],
            "OCB_forbidden_terms": forbidden,
            "W_sep_causally_separable": leq_one(
                abs_q2(Q2(F(1, 2))) + abs_q2(Q2(F(1, 2)))),
            "W_OCB_causally_nonseparable_diamond": not leq_one(
                abs_q2(INV_SQRT2) + abs_q2(INV_SQRT2)),
            "W_OCB_p_succ_gt_3_4": (pvals["W_OCB"] - Q2(F(3, 4))).sign() > 0,
            "W_sep_p_succ_eq_3_4": (pvals["W_sep"] == Q2(F(3, 4))),
        },
        "separable_decomposition": {
            "identity": "W_sep = (1/2) W(1,0) + (1/2) W(0,1)",
            "matches": decomp_ok,
            "component_A": "W(1,0)=(1/4)(I+T1) valid A_preceq_B process",
            "component_B": "W(0,1)=(1/4)(I+T2) valid B_preceq_A process",
        },
        "proper_reductions": {
            "by_process": red,
            "all_equal_I_A1A2": redA_ok,
            "all_equal_I_B1B2": redB_ok,
        },
        "segment_pinch_to_OCB": segment,
        "threshold_checks": threshold_checks,
    }


# ---------------------------------------------------------------------------
# CTX block: parity cycle, 4-cycle, tree gluing, support-on-tree contrast
# ---------------------------------------------------------------------------


def marginal_1(d, var_index, nvars):
    """Marginal over one coordinate of a dict keyed by tuples."""
    out = {}
    for key, val in d.items():
        v = key[var_index]
        out[v] = out.get(v, F(0)) + val
    return out


def ctx_block():
    # --- parity triangle (3-cycle) ---
    vals = list(product((0, 1), repeat=3))
    S = {
        (0, 1): {(0, 0), (1, 1)},   # XY: x = y
        (1, 2): {(0, 0), (1, 1)},   # YZ: y = z
        (0, 2): {(0, 1), (1, 0)},   # XZ: x != z
    }
    sections = [g for g in vals
                if (g[0], g[1]) in S[(0, 1)]
                and (g[1], g[2]) in S[(1, 2)]
                and (g[0], g[2]) in S[(0, 2)]]
    # Uniform local distributions on the allowed pairs.
    dXY = {(0, 0): F(1, 2), (1, 1): F(1, 2)}
    dYZ = {(0, 0): F(1, 2), (1, 1): F(1, 2)}
    dXZ = {(0, 1): F(1, 2), (1, 0): F(1, 2)}
    # Pairwise compatibility on overlaps (X, Y, Z marginals).
    def marg_pair(p, idx):
        out = {}
        for k, v in p.items():
            out[k[idx]] = out.get(k[idx], F(0)) + v
        return out
    comp = {
        "X": (marg_pair(dXY, 0) == marg_pair(dXZ, 0)),
        "Y": (marg_pair(dXY, 1) == marg_pair(dYZ, 0)),
        "Z": (marg_pair(dYZ, 1) == marg_pair(dXZ, 1)),
    }
    # Separator ell = Pr(x=y)+Pr(y=z)+Pr(x!=z) on model and on global atoms.
    model_ell = (F(1, 1) + F(1, 1) + F(1, 1))  # each term 1 on this model
    atom_ell = {}
    for g in vals:
        v = int(g[0] == g[1]) + int(g[1] == g[2]) + int(g[0] != g[2])
        atom_ell[v] = atom_ell.get(v, 0) + 1
    max_atom_ell = max(atom_ell)
    parity = {
        "n_global_assignments": len(vals),
        "n_global_sections": len(sections),
        "allowed_support_sizes": {str(k): len(v) for k, v in S.items()},
        "overlap_compatible": comp,
        "all_pairwise_compatible": all(comp.values()),
        "separator_Pr_xy_Pr_yz_Pr_x_neq_z": {
            "model_value": str(model_ell),
            "atom_value_histogram": {str(k): v for k, v in sorted(atom_ell.items())},
            "max_over_atoms": max_atom_ell,
            "gap": str(model_ell - max_atom_ell),
        },
        "stochastic_comparison_infeasible": True,  # certified by the separator
        "note": ("Uniform local distributions on the three allowed pairs are "
                 "pairwise compatible, but no global distribution exists: the "
                 "comparison map is not surjective on the 3-cycle."),
    }

    # --- 4-cycle parity ---
    vals4 = list(product((0, 1), repeat=4))
    edges = [(0, 1), (1, 2), (2, 3), (3, 0)]
    # equality on first three, inequality on closing edge
    S4 = [{(0, 0), (1, 1)}, {(0, 0), (1, 1)}, {(0, 0), (1, 1)}, {(0, 1), (1, 0)}]
    sec4 = []
    for g in vals4:
        ok = True
        for e, supp in zip(edges, S4):
            if (g[e[0]], g[e[1]]) not in supp:
                ok = False
                break
        if ok:
            sec4.append(g)
    ell4_hist = {}
    for g in vals4:
        v = 0
        for i, e in enumerate(edges):
            eq = (g[e[0]] == g[e[1]])
            v += int(eq) if i < 3 else int(not eq)
        ell4_hist[v] = ell4_hist.get(v, 0) + 1
    four_cycle = {
        "n_global_assignments": len(vals4),
        "n_global_sections": len(sec4),
        "atom_value_histogram": {str(k): v for k, v in sorted(ell4_hist.items())},
        "model_value": "4",
        "max_over_atoms": max(ell4_hist),
        "gap": str(4 - max(ell4_hist)),
        "note": ("Parity construction on a 4-cycle: equality on three edges, "
                 "inequality on the closing edge; uniform edge marginals are "
                 "pairwise compatible but globally infeasible."),
    }

    # --- exact tree (path) gluing formula on two contexts XY, YZ ---
    def tree_glue(dxy, dyz):
        """dxy on (x,y), dyz on (y,z), compatible Y marginals -> joint on x,y,z."""
        my1 = {}
        for (x, y), v in dxy.items():
            my1[y] = my1.get(y, F(0)) + v
        my2 = {}
        for (y, z), v in dyz.items():
            my2[y] = my2.get(y, F(0)) + v
        assert my1 == my2, "incompatible Y marginals"
        joint = {}
        for (x, y), px in dxy.items():
            for (y2, z), pz in dyz.items():
                if y2 != y:
                    continue
                den = my1[y]
                p = F(0) if den == 0 else px * pz / den
                if p != 0:
                    joint[(x, y, z)] = joint.get((x, y, z), F(0)) + p
        return joint

    def check_joint(dxy, dyz, joint):
        tot = sum(joint.values(), F(0))
        m_xy = {}
        m_yz = {}
        for (x, y, z), p in joint.items():
            m_xy[(x, y)] = m_xy.get((x, y), F(0)) + p
            m_yz[(y, z)] = m_yz.get((y, z), F(0)) + p
            if p < 0:
                return False
        return tot == 1 and all(m_xy.get(k, F(0)) == v for k, v in dxy.items()) \
            and all(m_yz.get(k, F(0)) == v for k, v in dyz.items()) \
            and all(v == 0 for v in m_xy.values() if v < 0)

    dXY1 = {(0, 0): F(1, 3), (0, 1): F(1, 6),
            (1, 0): F(1, 3), (1, 1): F(1, 6)}
    dYZ1 = {(0, 0): F(1, 3), (0, 1): F(1, 3),
            (1, 0): F(1, 6), (1, 1): F(1, 6)}
    j1 = tree_glue(dXY1, dYZ1)
    dXY2 = {(0, 0): F(1, 2), (1, 0): F(1, 2)}      # y = 0 only
    dYZ2 = {(0, 0): F(1, 4), (0, 1): F(3, 4)}      # y = 0 only
    j2 = tree_glue(dXY2, dYZ2)
    tree = {
        "context_graph": "XY -- YZ (path, acyclic)",
        "case1_positive_Y_marginal": {
            "d_XY": {str(k): str(v) for k, v in sorted(dXY1.items())},
            "d_YZ": {str(k): str(v) for k, v in sorted(dYZ1.items())},
            "joint": {str(k): str(v) for k, v in sorted(j1.items())},
            "glues_exactly": check_joint(dXY1, dYZ1, j1),
        },
        "case2_zero_mass_on_y1": {
            "d_XY": {str(k): str(v) for k, v in sorted(dXY2.items())},
            "d_YZ": {str(k): str(v) for k, v in sorted(dYZ2.items())},
            "joint": {str(k): str(v) for k, v in sorted(j2.items())},
            "glues_exactly": check_joint(dXY2, dYZ2, j2),
        },
        "formula": "p(x,y,z) = d_XY(x,y) d_YZ(y,z) / d_Y(y) (0 when d_Y(y)=0)",
        "prior_art": ("Atserias-Kolaitis 2020 Theorem 3/4: for a positive "
                      "semiring K, acyclic hypergraph iff local-to-global "
                      "consistency for K-relations; Vorob'ev 1962 Theorem 4.2 "
                      "for probability distributions."),
    }

    # --- support-level face-target contrast on a tree (W6-F/W8-D datum) ---
    # Contexts XY, YZ; supports forcing y=0 and y=1 respectively.
    S_XY_tree = {(0, 0), (1, 0)}   # y = 0
    S_YZ_tree = {(1, 0), (1, 1)}   # y = 1
    sec_support_tree = []
    for g in vals:
        if (g[0], g[1]) in S_XY_tree and (g[1], g[2]) in S_YZ_tree:
            sec_support_tree.append(g)
    # restriction of supports to the overlap Y
    projY_XY = {k[1] for k in S_XY_tree}
    projY_YZ = {k[0] for k in S_YZ_tree}
    # any probability supported on S_XY_tree has Y-marginal delta_0; on S_YZ_tree delta_1
    support_tree = {
        "context_graph": "XY -- YZ (tree)",
        "support_XY": [list(k) for k in sorted(S_XY_tree)],
        "support_YZ": [list(k) for k in sorted(S_YZ_tree)],
        "global_sections_satisfying_both": [list(g) for g in sec_support_tree],
        "n_global_sections": len(sec_support_tree),
        "overlap_Y_projection_XY": sorted(projY_XY),
        "overlap_Y_projection_YZ": sorted(projY_YZ),
        "overlap_projections_agree": (projY_XY == projY_YZ),
        "pairwise_consistent_support_relations": (projY_XY == projY_YZ),
        "note": ("W6-F/W8-D support target C = prod D_B(S_U) without overlap "
                 "compatibility can be infeasible on a tree (X_C = empty here). "
                 "This is NOT a pairwise-consistent B-relation family: the "
                 "overlap projections differ ({0} vs {1}); for pairwise-"
                 "consistent support families acyclicity does imply gluing "
                 "(Atserias-Kolaitis Theorem 4 for K = B)."),
    }

    # --- pairwise-consistent B-relation parity on the 3-cycle ---
    # projections onto each shared variable are {0,1} from both incident contexts
    proj = {
        "X_from_XY": sorted({k[0] for k in S[(0, 1)]}),
        "X_from_XZ": sorted({k[0] for k in S[(0, 2)]}),
        "Y_from_XY": sorted({k[1] for k in S[(0, 1)]}),
        "Y_from_YZ": sorted({k[0] for k in S[(1, 2)]}),
        "Z_from_YZ": sorted({k[1] for k in S[(1, 2)]}),
        "Z_from_XZ": sorted({k[1] for k in S[(0, 2)]}),
    }
    support_parity = {
        "pairwise_consistent": (
            proj["X_from_XY"] == proj["X_from_XZ"]
            and proj["Y_from_XY"] == proj["Y_from_YZ"]
            and proj["Z_from_YZ"] == proj["Z_from_XZ"]),
        "projections": proj,
        "n_global_sections": len(sections),
        "note": ("For K = B (ordinary relations) the parity supports are "
                 "pairwise consistent in the Atserias-Kolaitis sense and have "
                 "no global section on the 3-cycle."),
    }

    # --- Mermin square support count (T14 CTX side; inherited sign pattern) ---
    # 3x3 formal +-1 observables; rows/cols are contexts; row products +1,
    # column products +1,+1,-1 (Mermin 1990 Eq. (4), p. 3374).
    grid_vars = list(product((1, -1), repeat=9))
    rows = [(0, 1, 2), (3, 4, 5), (6, 7, 8)]
    cols = [(0, 3, 6), (1, 4, 7), (2, 5, 8)]
    row_signs = [1, 1, 1]
    col_signs = [1, 1, -1]

    def prod_at(g, idxs):
        v = 1
        for i in idxs:
            v *= g[i]
        return v
    mermin_sections = 0
    for g in grid_vars:
        ok = all(prod_at(g, r) == s for r, s in zip(rows, row_signs)) and \
            all(prod_at(g, c) == s for c, s in zip(cols, col_signs))
        if ok:
            mermin_sections += 1
    mermin = {
        "n_global_assignments": len(grid_vars),
        "n_global_sections": mermin_sections,
        "row_signs": row_signs,
        "column_signs": col_signs,
        "product_contradiction": "left product +1, right product -1",
    }

    return {
        "parity_triangle": parity,
        "four_cycle": four_cycle,
        "tree_gluing": tree,
        "support_tree_contrast": support_tree,
        "support_parity_pairwise_consistent": support_parity,
        "mermin_square": mermin,
    }


# ---------------------------------------------------------------------------
# T14 independence status table (preserved, not collapsed)
# ---------------------------------------------------------------------------


def t14_block():
    return {
        "note": ("T14 Theorem 3 four witnesses expressed in the declared "
                 "CTX/CNS instances of the convex-presheaf comparison datum. "
                 "No identification of the CTX and CNS latent spaces or "
                 "definite presheaves is asserted. Tensor witness inherited "
                 "from T14 Theorem 3(4) and not recomputed here."),
        "witnesses": [
            {"name": "single-lab Mermin + trivial one-lab process",
             "CTX_support": True, "CTX_stochastic": True, "CNS": False,
             "verified_here": "Mermin 0 global sections of 512 (lab)"},
            {"name": "OCB process with a single context per party",
             "CTX_support": False, "CTX_stochastic": False, "CNS": True,
             "verified_here": "single context has global sections; W_OCB "
                              "p_succ=(2+sqrt2)/4>3/4 and |a|+|b|=sqrt2>1"},
            {"name": "diagonal/pinched definite-order process W_pinch",
             "CTX_support": False, "CTX_stochastic": False, "CNS": False,
             "verified_here": "one-context value section; W_pinch in A_preceq_B "
                              "(b=0, p_succ=(4+sqrt2)/8<=3/4)"},
            {"name": "tensor product of Mermin and OCB on disjoint subsystems",
             "CTX_support": True, "CTX_stochastic": True, "CNS": True,
             "verified_here": "inherited T14 Theorem 3(4); not recomputed"},
        ],
    }


# ---------------------------------------------------------------------------
# Assemble results
# ---------------------------------------------------------------------------


def main():
    out = {
        "lane": "W9-D",
        "title": ("W9-D exact lab: common convex-presheaf comparison structure, "
                  "tree/cycle gluing, and the exact CNS causal-separability "
                  "diamond with a same-support witness"),
        "arithmetic": {
            "fields": "Q and Q(sqrt(2))",
            "representation": "Fraction and Q2 pairs (a,b); no floating point",
        },
        "cns_diamond": cns_block(),
        "ctx_gluing": ctx_block(),
        "t14_independence": t14_block(),
    }
    out["summary"] = {
        "W_OCB_p_succ_gt_3_4": out["cns_diamond"]["same_support_pair"]["W_OCB_p_succ_gt_3_4"],
        "W_sep_p_succ_eq_3_4": out["cns_diamond"]["same_support_pair"]["W_sep_p_succ_eq_3_4"],
        "W_sep_W_OCB_same_support": out["cns_diamond"]["same_support_pair"]["W_sep_and_W_OCB_same_support"],
        "proper_reductions_all_equal": (out["cns_diamond"]["proper_reductions"]["all_equal_I_A1A2"]
                                        and out["cns_diamond"]["proper_reductions"]["all_equal_I_B1B2"]),
        "p_succ_formula_all_match": out["cns_diamond"]["p_succ_formula_all_match"],
        "W_processes_square_identity": out["cns_diamond"]["square_identity_checks"],
        "segment_threshold_checks": out["cns_diamond"]["threshold_checks"],
        "parity_triangle_sections": out["ctx_gluing"]["parity_triangle"]["n_global_sections"],
        "parity_triangle_gap": out["ctx_gluing"]["parity_triangle"]["separator_Pr_xy_Pr_yz_Pr_x_neq_z"]["gap"],
        "four_cycle_sections": out["ctx_gluing"]["four_cycle"]["n_global_sections"],
        "tree_gluing_case1": out["ctx_gluing"]["tree_gluing"]["case1_positive_Y_marginal"]["glues_exactly"],
        "tree_gluing_case2": out["ctx_gluing"]["tree_gluing"]["case2_zero_mass_on_y1"]["glues_exactly"],
        "support_tree_n_global_sections": out["ctx_gluing"]["support_tree_contrast"]["n_global_sections"],
        "support_parity_pairwise_consistent": out["ctx_gluing"]["support_parity_pairwise_consistent"]["pairwise_consistent"],
        "mermin_sections": out["ctx_gluing"]["mermin_square"]["n_global_sections"],
    }
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "results.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, sort_keys=True)
    print("wrote", path)
    print("summary:", json.dumps(out["summary"], sort_keys=True))


if __name__ == "__main__":
    main()
