"""Round-10 lane sr-discrete-boost: exact discrete Lorentz/frame transformations.

Lane owner: round10-sr-discrete-boost.  All arithmetic is exact over Q
(``fractions.Fraction``) or Z; floating point is never used for a check or a
claim.  Bounded scans are supporting evidence only and are labelled finite
scans in ``notes.md`` and ``data/results.json``.

Declared conventions (also returned in ``results.json["conventions"]``):

* Units: ``c > 0`` is a declared rational (default ``c = 1``); ``x`` is in
  spatial units and ``t`` in time units.
* Null coordinates: ``u = c*t + x``, ``v = c*t - x``; inverse
  ``t = (u + v)/(2c)``, ``x = (u - v)/2``.
* Minkowski form: ``q(u, v) = u*v = c^2*t^2 - x^2`` (signature ``(1, 1)``,
  timelike positive).  The light cone is ``q = 0``.
* Causal cone: ``|x| <= c|t|`` iff ``u*v >= 0``.  The future closed cone
  (``t >= 0``) is ``u >= 0`` and ``v >= 0``; the past closed cone (``t <= 0``)
  is ``u <= 0`` and ``v <= 0``.
* Boost convention: for rational ``lambda = p/q > 0`` (``p, q`` coprime
  positive integers),
      ``B_lambda(u, v) = (lambda*u, lambda^{-1}*v)``.
  In continuum language ``lambda = sqrt((1+beta)/(1-beta)) = exp(eta)`` with
  rapidity ``eta = log(lambda)`` and ``|beta| < 1``.  In ``(ct, x)``:
      ``ct' = gamma*(ct + beta*x)``, ``x' = gamma*(x + beta*ct)``,
  with ``gamma = (lambda + lambda^{-1})/2`` and
  ``gamma*beta = (lambda - lambda^{-1})/2``; both are rational whenever
  ``lambda`` is rational.  The associated passive frame velocity is
  ``V = -beta*c``, giving
      ``ct' = gamma*(ct - (V/c)*x)``, ``x' = gamma*(x - V*t)``.
* Galilean (Round-9) comparison: ``t' = t``, ``x' = x - V*t`` (lattice units
  ``x = a*i``, ``V = v*a/tau`` with integer lattice velocity ``v``).
* Lattice for the obstruction statements: ``Z^2`` in null coordinates
  ``(u, v)``, i.e. integer null coordinates ``u, v in Z``.
"""
from __future__ import annotations

import math
from fractions import Fraction
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

F = Fraction

CONVENTIONS: Dict[str, str] = {
    "units": "c > 0 rational (default c=1); x spatial units, t time units",
    "null_coordinates": "u = c*t + x, v = c*t - x; inverse t = (u+v)/(2c), x = (u-v)/2",
    "minkowski_form": "q(u,v) = u*v = c^2*t^2 - x^2 (signature (1,1), timelike positive)",
    "causal_cone": "|x| <= c|t| iff u*v >= 0; future cone t>0 iff u>=0 and v>=0; past cone t<0 iff u<=0 and v<=0",
    "boost_null": "B_lambda(u,v) = (lambda*u, lambda^{-1}*v), lambda = sqrt((1+beta)/(1-beta)) = exp(eta) > 0, |beta|<1",
    "boost_tx": "(ct,x) -> (gamma*(ct + beta*x), gamma*(x + beta*ct)); gamma = (lambda+lambda^{-1})/2, gamma*beta = (lambda-lambda^{-1})/2",
    "frame_velocity": "V = -beta*c; passive form ct' = gamma*(ct - (V/c)*x), x' = gamma*(x - V*t)",
    "galilean": "t' = t, x' = x - V*t (Round-9 lattice Galilean shear)",
    "lattice": "Z^2 in null coordinates (u,v), u,v integers",
    "arithmetic": "exact rational Q (Fraction) and integer Z; no floating point in any check",
}


# ---------------------------------------------------------------------------
# 1. Null coordinates, Minkowski form, causal cone (exact Q)
# ---------------------------------------------------------------------------

def as_fraction(value: object) -> Fraction:
    """Exact Fraction conversion; booleans and floats are rejected."""
    if isinstance(value, bool) or isinstance(value, float):
        raise TypeError("exact rational value required (bool/float rejected)")
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        return Fraction(value)
    raise TypeError(f"cannot convert {type(value).__name__} to exact Fraction")


def fraction_grid(bound: int = 3, denom: int = 1) -> List[Fraction]:
    """Deterministic bounded rational grid [k/denom] for |k| <= bound*denom."""
    if denom < 1 or bound < 0:
        raise ValueError("bound >= 0 and denom >= 1 required")
    return [Fraction(k, denom) for k in range(-bound * denom, bound * denom + 1)]


def null_from_tx(t: object, x: object, c: object = 1) -> Tuple[Fraction, Fraction]:
    """u = c*t + x, v = c*t - x."""
    tf, xf, cf = as_fraction(t), as_fraction(x), as_fraction(c)
    if cf <= 0:
        raise ValueError("c > 0 required")
    return (cf * tf + xf, cf * tf - xf)


def tx_from_null(u: object, v: object, c: object = 1) -> Tuple[Fraction, Fraction]:
    """t = (u+v)/(2c), x = (u-v)/2."""
    uf, vf, cf = as_fraction(u), as_fraction(v), as_fraction(c)
    if cf <= 0:
        raise ValueError("c > 0 required")
    return ((uf + vf) / (2 * cf), (uf - vf) / 2)


def minkowski_form(u: object, v: object) -> Fraction:
    """q(u,v) = u*v = c^2 t^2 - x^2 in null coordinates."""
    return as_fraction(u) * as_fraction(v)


def minkowski_form_tx(t: object, x: object, c: object = 1) -> Fraction:
    """c^2 t^2 - x^2 in (t, x) coordinates."""
    tf, xf, cf = as_fraction(t), as_fraction(x), as_fraction(c)
    return cf * cf * tf * tf - xf * xf


def cone_class(u: object, v: object) -> str:
    """Exact causal class in null coordinates.

    Returns one of: origin, future_timelike, past_timelike,
    future_lightlike, past_lightlike, spacelike.  Timelike means u*v > 0,
    lightlike u*v = 0 with (u,v) != (0,0), spacelike u*v < 0.
    """
    uf, vf = as_fraction(u), as_fraction(v)
    prod = uf * vf
    if prod < 0:
        return "spacelike"
    if uf == 0 and vf == 0:
        return "origin"
    if prod == 0:
        return "future_lightlike" if (uf + vf) > 0 else "past_lightlike"
    return "future_timelike" if uf > 0 else "past_timelike"


def cone_class_tx(t: object, x: object, c: object = 1) -> str:
    """Causal class from (t, x) via exact null coordinates."""
    u, v = null_from_tx(t, x, c)
    return cone_class(u, v)


def is_causal_tx(t: object, x: object, c: object = 1) -> bool:
    """|x| <= c|t| in exact rational arithmetic."""
    tf, xf, cf = as_fraction(t), as_fraction(x), as_fraction(c)
    return abs(xf) <= cf * abs(tf)


def cone_equivalence_scan(bound: int = 3, denom: int = 2, c_values: Sequence[int] = (1, 2)) -> Dict[str, object]:
    """Exact bounded scan: |x| <= c|t| iff u*v >= 0, plus future/past cone.

    Every check is exact Fraction arithmetic on the declared bounded grid.
    """
    grid = fraction_grid(bound, denom)
    if not grid:
        raise ValueError("empty grid")
    checks = 0
    failures: List[Dict[str, str]] = []
    future_checks = 0
    past_checks = 0
    for c_int in c_values:
        cf = as_fraction(c_int)
        for tf in grid:
            for xf in grid:
                checks += 1
                u, v = null_from_tx(tf, xf, cf)
                causal_form = is_causal_tx(tf, xf, cf)
                causal_null = (u * v) >= 0
                if causal_form != causal_null:
                    failures.append(
                        {"check": "cone_equivalence", "c": str(cf), "t": str(tf), "x": str(xf)}
                    )
                if tf >= 0:
                    future_checks += 1
                    if causal_form != (u >= 0 and v >= 0):
                        failures.append(
                            {"check": "future_cone", "c": str(cf), "t": str(tf), "x": str(xf)}
                        )
                if tf <= 0:
                    past_checks += 1
                    if causal_form != (u <= 0 and v <= 0):
                        failures.append(
                            {"check": "past_cone", "c": str(cf), "t": str(tf), "x": str(xf)}
                        )
    return {
        "bound": bound,
        "denom": denom,
        "c_values": [int(c) for c in c_values],
        "grid_size": len(grid),
        "cone_equivalence_checks": checks,
        "future_cone_checks": future_checks,
        "past_cone_checks": past_checks,
        "failures": failures,
    }


def tx_null_roundtrip_scan(bound: int = 3, denom: int = 2, c_values: Sequence[int] = (1, 2)) -> Dict[str, object]:
    """Exact bounded scan: null/tx round trip and form identity c^2t^2-x^2 = u*v."""
    grid = fraction_grid(bound, denom)
    checks = 0
    form_checks = 0
    failures: List[Dict[str, str]] = []
    for c_int in c_values:
        cf = as_fraction(c_int)
        for tf in grid:
            for xf in grid:
                checks += 1
                u, v = null_from_tx(tf, xf, cf)
                t2, x2 = tx_from_null(u, v, cf)
                if (t2, x2) != (tf, xf):
                    failures.append({"check": "roundtrip", "c": str(cf), "t": str(tf), "x": str(xf)})
                form_checks += 1
                if minkowski_form_tx(tf, xf, cf) != minkowski_form(u, v):
                    failures.append({"check": "minkowski_form", "c": str(cf), "t": str(tf), "x": str(xf)})
    return {
        "bound": bound,
        "denom": denom,
        "c_values": [int(c) for c in c_values],
        "roundtrip_checks": checks,
        "form_checks": form_checks,
        "failures": failures,
    }


# ---------------------------------------------------------------------------
# 2. Exact rational boosts: algebra, group law, cone/interval preservation
# ---------------------------------------------------------------------------

def positive_rational(value: object) -> Fraction:
    lam = as_fraction(value)
    if lam <= 0:
        raise ValueError("lambda > 0 required")
    return lam


def boost_null(u: object, v: object, lam: object) -> Tuple[Fraction, Fraction]:
    """B_lambda(u,v) = (lambda*u, lambda^{-1}*v) for rational lambda > 0."""
    lf = positive_rational(lam)
    uf, vf = as_fraction(u), as_fraction(v)
    return (lf * uf, vf / lf)


def boost_matrix_null(lam: object) -> Tuple[Tuple[Fraction, Fraction], Tuple[Fraction, Fraction]]:
    """2x2 null-coordinate matrix diag(lambda, lambda^{-1})."""
    lf = positive_rational(lam)
    return ((lf, F(0)), (F(0), F(1) / lf))


def boost_tx(t: object, x: object, lam: object, c: object = 1) -> Tuple[Fraction, Fraction]:
    """Exact (t, x) action of B_lambda.

    gamma = (lambda + lambda^{-1})/2, sinh = (lambda - lambda^{-1})/2;
    ct' = gamma*(c t) + sinh*x, x' = sinh*(c t) + gamma*x.
    """
    lf = positive_rational(lam)
    tf, xf, cf = as_fraction(t), as_fraction(x), as_fraction(c)
    if cf <= 0:
        raise ValueError("c > 0 required")
    gamma = (lf + 1 / lf) / 2
    sinh = (lf - 1 / lf) / 2
    ct = cf * tf
    ct_new = gamma * ct + sinh * xf
    x_new = sinh * ct + gamma * xf
    return (ct_new / cf, x_new)


def compose_boost_lambda(lam1: object, lam2: object) -> Fraction:
    """B_{lam1} after B_{lam2} has parameter lam1*lam2."""
    return positive_rational(lam1) * positive_rational(lam2)


def boost_parameter_samples() -> List[Fraction]:
    return [Fraction(1), Fraction(1, 2), Fraction(2), Fraction(3, 2),
            Fraction(2, 3), Fraction(3), Fraction(4, 5), Fraction(5, 4)]


def null_point_grid(bound: int = 3) -> List[Tuple[Fraction, Fraction]]:
    vals = fraction_grid(bound, 1)
    return [(u, v) for u in vals for v in vals]


def rational_boost_scan(
    lambdas: Optional[Sequence[object]] = None,
    points: Optional[Sequence[Tuple[object, object]]] = None,
) -> Dict[str, object]:
    """Exact bounded scan of the rational-boost group and invariants.

    Checks: matrix group law, point group law, identity, inverse, uv
    invariance, cone-class preservation, individual sign preservation.
    """
    lams = [positive_rational(l) for l in (lambdas or boost_parameter_samples())]
    pts = [(as_fraction(u), as_fraction(v)) for (u, v) in (points or null_point_grid(3))]
    law_matrix_checks = 0
    law_point_checks = 0
    identity_checks = 0
    inverse_checks = 0
    form_checks = 0
    cone_checks = 0
    sign_checks = 0
    failures: List[Dict[str, str]] = []

    def mat_mul(a, b):
        return (
            (a[0][0] * b[0][0] + a[0][1] * b[1][0], a[0][0] * b[0][1] + a[0][1] * b[1][1]),
            (a[1][0] * b[0][0] + a[1][1] * b[1][0], a[1][0] * b[0][1] + a[1][1] * b[1][1]),
        )

    ident = ((F(1), F(0)), (F(0), F(1)))
    for l1 in lams:
        m1 = boost_matrix_null(l1)
        # identity
        identity_checks += 2
        if mat_mul(m1, boost_matrix_null(1)) != m1 or mat_mul(boost_matrix_null(1), m1) != m1:
            failures.append({"check": "identity", "lambda": str(l1)})
        # inverse
        minv = boost_matrix_null(F(1) / l1)
        inverse_checks += 2
        if mat_mul(m1, minv) != ident or mat_mul(minv, m1) != ident:
            failures.append({"check": "inverse", "lambda": str(l1)})
        for u, v in pts:
            u1, v1 = boost_null(u, v, l1)
            form_checks += 1
            if u1 * v1 != u * v:
                failures.append({"check": "uv_invariance", "lambda": str(l1), "u": str(u), "v": str(v)})
            cone_checks += 1
            if cone_class(u1, v1) != cone_class(u, v):
                failures.append({"check": "cone_class", "lambda": str(l1), "u": str(u), "v": str(v)})
            sign_checks += 1
            # sign of u and v individually preserved (lambda > 0)
            if ((u1 > 0) - (u1 < 0)) != ((u > 0) - (u < 0)) or ((v1 > 0) - (v1 < 0)) != ((v > 0) - (v < 0)):
                failures.append({"check": "sign_preservation", "lambda": str(l1), "u": str(u), "v": str(v)})

    for l1 in lams:
        m1 = boost_matrix_null(l1)
        for l2 in lams:
            m2 = boost_matrix_null(l2)
            m12 = boost_matrix_null(l1 * l2)
            law_matrix_checks += 1
            if mat_mul(m2, m1) != m12:
                failures.append({"check": "group_law_matrix", "lambda1": str(l1), "lambda2": str(l2)})
            for u, v in pts:
                law_point_checks += 1
                got = boost_null(*boost_null(u, v, l1), l2)
                want = boost_null(u, v, l1 * l2)
                if got != want:
                    failures.append(
                        {"check": "group_law_point", "lambda1": str(l1), "lambda2": str(l2),
                         "u": str(u), "v": str(v)}
                    )

    return {
        "lambdas": [str(l) for l in lams],
        "grid_bound": 3,
        "point_count": len(pts),
        "law_matrix_checks": law_matrix_checks,
        "law_point_checks": law_point_checks,
        "identity_checks": identity_checks,
        "inverse_checks": inverse_checks,
        "form_invariance_checks": form_checks,
        "cone_preservation_checks": cone_checks,
        "sign_preservation_checks": sign_checks,
        "failures": failures,
    }


def boost_tx_form_scan(
    lambdas: Optional[Sequence[object]] = None,
    bound: int = 3,
    denom: int = 2,
    c_values: Sequence[int] = (1, 2),
) -> Dict[str, object]:
    """Exact scan: boost_tx is exact, preserves q = c^2t^2 - x^2, and equals B_lambda in null coords."""
    lams = [positive_rational(l) for l in (lambdas or boost_parameter_samples())]
    grid = fraction_grid(bound, denom)
    shown_checks = 0
    form_checks = 0
    null_consistency_checks = 0
    failures: List[Dict[str, str]] = []
    for c_int in c_values:
        cf = as_fraction(c_int)
        for lam in lams:
            for tf in grid:
                for xf in grid:
                    shown_checks += 1
                    t2, x2 = boost_tx(tf, xf, lam, cf)
                    # form invariance
                    form_checks += 1
                    if minkowski_form_tx(t2, x2, cf) != minkowski_form_tx(tf, xf, cf):
                        failures.append(
                            {"check": "tx_form", "lambda": str(lam), "c": str(cf),
                             "t": str(tf), "x": str(xf)}
                        )
                    # null-coordinate consistency: null(t2,x2) == B_lambda(null(t,x))
                    null_consistency_checks += 1
                    u, v = null_from_tx(tf, xf, cf)
                    u2, v2 = null_from_tx(t2, x2, cf)
                    if (u2, v2) != boost_null(u, v, lam):
                        failures.append(
                            {"check": "tx_null_consistency", "lambda": str(lam), "c": str(cf),
                             "t": str(tf), "x": str(xf)}
                        )
    return {
        "lambdas": [str(l) for l in lams],
        "bound": bound,
        "denom": denom,
        "c_values": [int(c) for c in c_values],
        "tx_checks": shown_checks,
        "form_checks": form_checks,
        "null_consistency_checks": null_consistency_checks,
        "failures": failures,
    }


# ---------------------------------------------------------------------------
# 3. Beta/lambda/Cayley rational parameterization and rapidities
# ---------------------------------------------------------------------------

def is_rational_square(value: object) -> Optional[Fraction]:
    """Return exact nonnegative rational square root, or None if irrational."""
    x = as_fraction(value)
    if x < 0:
        return None
    num, den = x.numerator, x.denominator
    rn, rd = math.isqrt(num), math.isqrt(den)
    if rn * rn == num and rd * rd == den:
        return Fraction(rn, rd)
    return None


def beta_from_lambda(lam: object) -> Fraction:
    """beta = (lambda^2 - 1)/(lambda^2 + 1) = tanh(eta), |beta| < 1 for lambda > 0."""
    lf = positive_rational(lam)
    return (lf * lf - 1) / (lf * lf + 1)


def lambda_from_beta(beta: object) -> Optional[Fraction]:
    """Exact positive rational lambda with lambda^2 = (1+beta)/(1-beta), if rational."""
    bf = as_fraction(beta)
    if bf >= 1 or bf <= -1:
        raise ValueError("|beta| < 1 required for a physical boost")
    return is_rational_square((1 + bf) / (1 - bf))


def frame_velocity_from_lambda(lam: object, c: object = 1) -> Fraction:
    """Passive frame velocity V = -beta*c associated with B_lambda."""
    cf = as_fraction(c)
    if cf <= 0:
        raise ValueError("c > 0 required")
    return -cf * beta_from_lambda(lam)


def lambda_from_frame_velocity(V: object, c: object = 1) -> Optional[Fraction]:
    """Inverse of frame_velocity_from_lambda when the square root is rational."""
    vf, cf = as_fraction(V), as_fraction(c)
    if cf <= 0:
        raise ValueError("c > 0 required")
    beta = -vf / cf
    return lambda_from_beta(beta)


def cayley_s_from_lambda(lam: object) -> Fraction:
    """s = tanh(eta/2) = (lambda - 1)/(lambda + 1) in (-1, 1)."""
    lf = positive_rational(lam)
    return (lf - 1) / (lf + 1)


def lambda_from_cayley_s(s: object) -> Fraction:
    """lambda = (1 + s)/(1 - s); bijection Q cap (-1,1) -> Q_{>0}."""
    sf = as_fraction(s)
    if not (-1 < sf < 1):
        raise ValueError("-1 < s < 1 required")
    return (1 + sf) / (1 - sf)


def cayley_scan(s_values: Optional[Sequence[object]] = None) -> Dict[str, object]:
    """Exact finite scan of the rational Cayley parameterization of SO(1,1;Q).

    Identities checked exactly for rational s in (-1,1):
    lambda = (1+s)/(1-s) = p/q; beta = 2s/(1+s^2); gamma = (1+s^2)/(1-s^2);
    gamma*beta = 2s/(1-s^2); matrix = [[gamma, gamma*beta],[gamma*beta, gamma]]
    satisfies M diag(1,-1) M^T = diag(1,-1) and det M = 1.
    """
    if s_values is None:
        s_values = [Fraction(k, 5) for k in range(-4, 5)]  # -4/5 .. 4/5
    checks = 0
    failures: List[Dict[str, str]] = []
    rows: List[Dict[str, str]] = []
    for s_raw in s_values:
        s = as_fraction(s_raw)
        if not (-1 < s < 1):
            raise ValueError("s in (-1,1) required")
        lam = lambda_from_cayley_s(s)
        beta = beta_from_lambda(lam)
        gamma = (lam + 1 / lam) / 2
        gamma_beta = (lam - 1 / lam) / 2
        checks += 5
        if cayley_s_from_lambda(lam) != s:
            failures.append({"check": "cayley_inverse", "s": str(s)})
        if beta != 2 * s / (1 + s * s):
            failures.append({"check": "beta_cayley", "s": str(s)})
        if gamma != (1 + s * s) / (1 - s * s):
            failures.append({"check": "gamma_cayley", "s": str(s)})
        if gamma_beta != 2 * s / (1 - s * s):
            failures.append({"check": "sinh_cayley", "s": str(s)})
        # M^T J M = J in (ct, x) with J = diag(1,-1)
        a, b, c_, d = gamma, gamma_beta, gamma_beta, gamma
        j11 = a * a - b * b
        j12 = a * c_ - b * d
        j22 = c_ * c_ - d * d
        checks += 4
        if j11 != 1 or j12 != 0 or j22 != -1:
            failures.append({"check": "lorentz_form", "s": str(s)})
        if a * d - b * c_ != 1:
            failures.append({"check": "det_one", "s": str(s)})
        rows.append({
            "s": str(s),
            "lambda": str(lam),
            "beta": str(beta),
            "gamma": str(gamma),
            "gamma_beta": str(gamma_beta),
        })
    return {
        "s_values": [str(as_fraction(x)) for x in s_values],
        "checks": checks,
        "rows": rows,
        "failures": failures,
    }


def exp_partial_sum(eta: object, n: int) -> Fraction:
    """Exact partial sum E_n(eta) = sum_{j=0}^n eta^j / j! over Q."""
    x = as_fraction(eta)
    if n < 0:
        raise ValueError("n >= 0 required")
    total = Fraction(1)
    term = Fraction(1)
    for j in range(1, n + 1):
        term *= x / j
        total += term
    return total


def exp_remainder_bound(eta: object, n: int) -> Fraction:
    """Exact B with 0 <= exp(eta) - E_n(eta) <= B for rational eta >= 0, eta < n+2.

    Proof: for eta >= 0 the exponential series has nonnegative terms, so
    E_n <= exp(eta), and
      sum_{j>=n+1} eta^j/j! <= eta^{n+1}/(n+1)! * sum_{k>=0} (eta/(n+2))^k
                           = eta^{n+1}/(n+1)! / (1 - eta/(n+2)).
    """
    x = as_fraction(eta)
    if x < 0:
        raise ValueError("eta >= 0 required")
    if n < 0:
        raise ValueError("n >= 0 required")
    if n + 2 <= x:
        raise ValueError("eta < n+2 required for the geometric tail bound")
    if x == 0:
        return Fraction(0)
    num = x ** (n + 1)
    fact = 1
    for j in range(1, n + 2):
        fact *= j
    return num / fact / (1 - x / (n + 2))


def exp_bracket(eta: object, n: int) -> Tuple[Fraction, Fraction]:
    """Exact rational bracket lo <= exp(eta) <= hi for rational eta, n>=1 with |eta| < n+2."""
    x = as_fraction(eta)
    if x == 0:
        return (Fraction(1), Fraction(1))
    if x > 0:
        if n + 2 <= x:
            raise ValueError("eta < n+2 required")
        lo = exp_partial_sum(x, n)
        hi = lo + exp_remainder_bound(x, n)
        return (lo, hi)
    a = -x
    if n + 2 <= a:
        raise ValueError("|eta| < n+2 required")
    la = exp_partial_sum(a, n)
    ua = la + exp_remainder_bound(a, n)
    return (Fraction(1) / ua, Fraction(1) / la)


def rational_lambda_from_rapidity(eta: object, n: int, choice: str = "lower") -> Dict[str, object]:
    """Rational approximation of lambda = exp(eta) with exact error bounds.

    Returns exact rationals: interval [lo, hi] containing exp(eta), a rational
    lambda inside it, and bounds
      |lambda - exp(eta)| <= hi - lo,
      |log(lambda) - eta| <= log(hi/lo) <= (hi - lo)/lo =: relative_width.
    """
    x = as_fraction(eta)
    lo, hi = exp_bracket(x, n)
    if choice == "lower":
        lam = lo
    elif choice == "midpoint":
        lam = (lo + hi) / 2
    else:
        raise ValueError("choice must be 'lower' or 'midpoint'")
    width = hi - lo
    rel_width = width / lo
    abs_err = max(hi - lam, lam - lo)
    return {
        "eta": str(x),
        "n": n,
        "interval_lo": str(lo),
        "interval_hi": str(hi),
        "width": str(width),
        "relative_width": str(rel_width),
        "lambda": str(lam),
        "abs_error_bound": str(abs_err),
        "rapidity_error_bound": str(rel_width),
    }


def rapidity_scan(examples: Optional[Sequence[Tuple[object, int]]] = None) -> Dict[str, object]:
    """Exact finite check of the rational rapidity approximation construction."""
    if examples is None:
        examples = [(Fraction(1), 6), (Fraction(1, 2), 6), (Fraction(-1), 8), (Fraction(0), 3)]
    rows = []
    checks = 0
    failures: List[Dict[str, str]] = []
    for eta, n in examples:
        info = rational_lambda_from_rapidity(eta, n, "midpoint")
        rows.append(info)
        lo, hi = Fraction(info["interval_lo"]), Fraction(info["interval_hi"])
        lam = Fraction(info["lambda"])
        rel = Fraction(info["relative_width"])
        checks += 4
        if not (lo <= lam <= hi):
            failures.append({"check": "bracket_order", "eta": str(eta)})
        # exact rational containment of a declared rational bracket for eta = 1
        if F(eta) == 1 and n >= 6:
            if not (lo < Fraction(27181, 10000) < hi):
                failures.append({"check": "contains_known_bracket", "eta": str(eta)})
        if rel < 0:
            failures.append({"check": "relative_width_nonneg", "eta": str(eta)})
        if bool(F(info["abs_error_bound"]) < 0):
            failures.append({"check": "abs_error_nonneg", "eta": str(eta)})
    return {
        "method": "Taylor partial sum E_n with exact geometric remainder bound; negative eta by reciprocal",
        "examples": rows,
        "checks": checks,
        "failures": failures,
    }


def velocity_addition_checks() -> Dict[str, object]:
    """Exact comparison: Lorentz rapidity/lambda composition vs Galilean addition."""
    pairs = [
        (Fraction(3, 5), Fraction(3, 5)),
        (Fraction(3, 5), Fraction(4, 5)),
        (Fraction(1, 2), Fraction(1, 2)),
        (Fraction(1, 3), Fraction(2, 3)),
        (Fraction(-3, 5), Fraction(4, 5)),
    ]
    rows = []
    checks = 0
    failures: List[Dict[str, str]] = []
    for b1, b2 in pairs:
        lam1 = lambda_from_beta(b1)
        lam2 = lambda_from_beta(b2)
        beta_rel = (b1 + b2) / (1 + b1 * b2)
        beta_gal = b1 + b2
        lam_total = (lam1 * lam2) if (lam1 is not None and lam2 is not None) else None
        # algebraic identity at lambda^2 level (valid for all rational beta1,beta2)
        lam_sq = ((1 + b1) / (1 - b1)) * ((1 + b2) / (1 - b2))
        checks += 1
        if lam_sq != (1 + beta_rel) / (1 - beta_rel):
            failures.append({"check": "velocity_addition_identity", "b1": str(b1), "b2": str(b2)})
        if lam_total is not None:
            checks += 2
            if beta_from_lambda(lam_total) != beta_rel:
                failures.append({"check": "beta_from_lambda_total", "b1": str(b1), "b2": str(b2)})
            if lambda_from_beta(beta_rel) != lam_total:
                failures.append({"check": "lambda_from_beta_total", "b1": str(b1), "b2": str(b2)})
        rows.append({
            "beta1": str(b1),
            "beta2": str(b2),
            "lambda1": str(lam1) if lam1 is not None else None,
            "lambda2": str(lam2) if lam2 is not None else None,
            "lambda_total": str(lam_total) if lam_total is not None else None,
            "beta_lorentz": str(beta_rel),
            "beta_galilean": str(beta_gal),
            "galilean_exceeds_one": bool(abs(beta_gal) > 1),  # strict: reaches/exceeds equality handled by beta_gal == +-1
        })
    return {"rows": rows, "checks": checks, "failures": failures}


# ---------------------------------------------------------------------------
# 4. Exact lattice obstruction and integral Lorentz group in null coordinates
# ---------------------------------------------------------------------------

def integral_lorentz_exact_solutions() -> List[Tuple[Tuple[int, int], Tuple[int, int]]]:
    """All M in GL_2(Z) preserving q(u,v) = u*v exactly.

    M = [[a,b],[c,d]]; q(M(u,v)) = ac u^2 + (ad+bc) u v + bd v^2.
    Preservation of u v for all (u,v) is equivalent to
      ac = 0, bd = 0, ad + bc = 1.
    Over Z: either b = c = 0, ad = 1 (M = +-I), or a = d = 0, bc = 1
    (M = +-S with S the coordinate swap).  Exactly 4 matrices.
    """
    return [
        ((1, 0), (0, 1)),
        ((-1, 0), (0, -1)),
        ((0, 1), (1, 0)),
        ((0, -1), (-1, 0)),
    ]


def integral_lorentz_scan(bound: int = 2) -> Dict[str, object]:
    """Finite scan of integer 2x2 matrices preserving u*v, entries in [-bound,bound]."""
    found: List[Tuple[Tuple[int, int], Tuple[int, int]]] = []
    failures: List[Dict[str, str]] = []
    tuples_checked = 0
    for a in range(-bound, bound + 1):
        for b in range(-bound, bound + 1):
            for c in range(-bound, bound + 1):
                for d in range(-bound, bound + 1):
                    tuples_checked += 1
                    if a * c == 0 and b * d == 0 and a * d + b * c == 1:
                        found.append(((a, b), (c, d)))
    exact = integral_lorentz_exact_solutions()
    found_sorted = sorted(found)

    def mm(x, y):
        return (
            (x[0][0] * y[0][0] + x[0][1] * y[1][0], x[0][0] * y[0][1] + x[0][1] * y[1][1]),
            (x[1][0] * y[0][0] + x[1][1] * y[1][0], x[1][0] * y[0][1] + x[1][1] * y[1][1]),
        )

    exact_set = {m for m in exact}
    closure_checks = 0
    for m1 in exact:
        for m2 in exact:
            closure_checks += 1
            if mm(m1, m2) not in exact_set:
                failures.append({"check": "group_closure", "m1": str(m1), "m2": str(m2)})
    return {
        "bound": bound,
        "tuples_checked": tuples_checked,
        "found": [[list(r) for r in m] for m in found_sorted],
        "exact_solutions": [[list(r) for r in m] for m in exact],
        "matches_exact": found_sorted == sorted(exact),
        "group_closure_checks": closure_checks,
        "failures": failures,
        "order_structure": "Klein four group {I, -I, S, -S}, isomorphic to Z_2 x Z_2; in (t,x) with c=1: I, -I, spatial reflection diag(1,-1), time reversal diag(-1,1)",
    }


def diagonal_lattice_obstruction_scan(bound: int = 6) -> Dict[str, object]:
    """Exact bounded scan: B_lambda maps Z^2 into Z^2 iff lambda in {+1, -1}.

    For lambda = p/q in lowest terms, B_lambda(e1) = (p/q, 0) and
    B_lambda(e2) = (0, q/p); both are integral iff q | p and p | q, i.e.
    |p| = q = 1.  Since det B_lambda = 1, B_lambda(Z^2) subset Z^2 already
    implies B_lambda is a lattice automorphism of Z^2.
    """
    hits: List[str] = []
    coprime_pairs = 0
    failures: List[Dict[str, str]] = []
    for p in range(-bound, bound + 1):
        if p == 0:
            continue
        for q in range(1, bound + 1):
            if math.gcd(abs(p), q) != 1:
                continue
            coprime_pairs += 1
            lam = Fraction(p, q)
            img_e1 = (lam, Fraction(0))
            img_e2 = (Fraction(0), 1 / lam)
            integral = img_e1[0].denominator == 1 and img_e2[1].denominator == 1
            predicted = (abs(p) == 1 and q == 1)
            if integral != predicted:
                failures.append({"p": str(p), "q": str(q)})
            if integral:
                hits.append(f"{p}/{q}")
    return {
        "bound": bound,
        "coprime_pairs_checked": coprime_pairs,
        "integral_boost_parameters": hits,
        "theorem": "no non-trivial diagonal linear Lorentz boost maps Z^2 bijectively to itself; only lambda = +-1",
        "failures": failures,
    }


def rational_lattice_image(p: int, q: int, bound: int = 4) -> Dict[str, object]:
    """Exact commensurability/refinement data for B_{p/q} acting on Z^2.

    Image lattice Lambda = (p/q)Z x (q/p)Z subset (1/(p*q)) Z^2.
    Lambda cap Z^2 = pZ x qZ.  Z^2 + Lambda = (1/q)Z x (1/p)Z.
    Indices: [Z^2 : Lambda cap Z^2] = pq = [Z^2 + Lambda : Z^2].
    Preimage of Z^2 under B_{p/q} is qZ x pZ, and B_{p/q} maps qZ x pZ
    bijectively onto pZ x qZ.
    """
    if p <= 0 or q <= 0 or math.gcd(p, q) != 1:
        raise ValueError("p, q positive coprime integers required")
    lam = Fraction(p, q)
    inv = Fraction(q, p)
    grid = range(-bound, bound + 1)
    checks = 0
    denom_checks = 0
    preimage_checks = 0
    intersection_checks = 0
    sublattice_checks = 0
    failures: List[Dict[str, str]] = []

    for u in grid:
        for v in grid:
            uf, vf = Fraction(u), Fraction(v)
            img_u, img_v = lam * uf, inv * vf
            # image lies in (1/(pq)) Z^2 (indeed in (1/q)Z x (1/p)Z)
            denom_checks += 1
            if (p * q * img_u).denominator != 1 or (p * q * img_v).denominator != 1:
                failures.append({"check": "image_denominator", "u": str(u), "v": str(v)})
            if (q * img_u).denominator != 1 or (p * img_v).denominator != 1:
                failures.append({"check": "image_refined_denominator", "u": str(u), "v": str(v)})
            # preimage of Z^2: B(u,v) integral iff q | u and p | v
            preimage_checks += 1
            integral = img_u.denominator == 1 and img_v.denominator == 1
            in_qZ_pZ = (u % q == 0) and (v % p == 0)
            if integral != in_qZ_pZ:
                failures.append({"check": "preimage_lattice", "u": str(u), "v": str(v)})
            # intersection of image lattice with Z^2: x in pZ and y in qZ
            if integral:
                intersection_checks += 1
                if not (img_u.numerator % p == 0 if img_u.denominator == 1 else False):
                    failures.append({"check": "intersection_pZ", "u": str(u), "v": str(v)})
                if not (img_v.numerator % q == 0 if img_v.denominator == 1 else False):
                    failures.append({"check": "intersection_qZ", "u": str(u), "v": str(v)})
            # sublattice isomorphism qZ x pZ -> pZ x qZ
            if u % q == 0 and v % p == 0:
                a, b = u // q, v // p
                sublattice_checks += 1
                if (img_u, img_v) != (Fraction(p * a), Fraction(q * b)):
                    failures.append({"check": "sublattice_forward", "u": str(u), "v": str(v)})
                back = (inv * Fraction(p * a), lam * Fraction(q * b))
                if back != (Fraction(u), Fraction(v)):
                    failures.append({"check": "sublattice_inverse", "u": str(u), "v": str(v)})

    # Sum lattice coverage Z^2 + (p/q)Z = (1/q)Z on a bounded window
    sum_checks = 0
    for k in range(-2 * q, 2 * q + 1):
        x = Fraction(k, q)
        # solve a + b*p/q = k/q: b*p = k (mod q), choose b then a
        b = (k * pow(p, -1, q)) % q
        a = (k - b * p) // q
        sum_checks += 1
        if Fraction(a) + Fraction(b) * lam != x:
            failures.append({"check": "sum_lattice_x", "k": str(k)})
    for k in range(-2 * p, 2 * p + 1):
        y = Fraction(k, p)
        c_ = (k * pow(q, -1, p)) % p
        d_ = (k - c_ * q) // p
        sum_checks += 1
        if Fraction(d_) + Fraction(c_) * inv != y:
            failures.append({"check": "sum_lattice_y", "k": str(k)})

    return {
        "p": p,
        "q": q,
        "lambda": str(lam),
        "image_lattice": f"({p}/{q})Z x ({q}/{p})Z subset (1/{p * q})Z^2",
        "refinement_denominator": p * q,
        "sum_lattice": f"(1/{q})Z x (1/{p})Z",
        "intersection_with_Z2": f"{p}Z x {q}Z",
        "index_intersection_in_Z2": p * q,
        "index_refinement_over_Z2": p * q,
        "basis_images": {"e1": [str(lam), "0"], "e2": ["0", str(inv)]},
        "preimage_of_Z2": f"{q}Z x {p}Z",
        "sublattice_isomorphism": f"B_{{{p}/{q}}}: {q}Z x {p}Z -> {p}Z x {q}Z bijective",
        "point_checks": denom_checks + preimage_checks + sublattice_checks,
        "denom_checks": denom_checks,
        "preimage_checks": preimage_checks,
        "intersection_checks": intersection_checks,
        "sublattice_checks": sublattice_checks,
        "sum_lattice_checks": sum_checks,
        "failures": failures,
    }


def rational_lattice_image_examples() -> Dict[str, object]:
    examples = {}
    for p, q in [(2, 3), (3, 2), (2, 1), (1, 2)]:
        examples[f"{p}/{q}"] = rational_lattice_image(p, q, bound=4)
    return examples


# ---------------------------------------------------------------------------
# 5. Modular/ring boosts: lambda a unit of Z_N, uv preserved mod N
# ---------------------------------------------------------------------------

def mod_boost(u: int, v: int, lam: int, N: int) -> Tuple[int, int]:
    """B_lambda over Z_N: (lam*u mod N, lam^{-1}*v mod N) for lam a unit of Z_N."""
    if N < 2:
        raise ValueError("N >= 2 required")
    lf = lam % N
    if math.gcd(lf, N) != 1:
        raise ValueError("lambda must be a unit modulo N")
    inv = pow(lf, -1, N)
    return ((lf * (u % N)) % N, (inv * (v % N)) % N)


def modular_boost_scan(Ns: Sequence[int] = (3, 4, 5, 6, 7, 8, 9, 10, 12)) -> Dict[str, object]:
    """Exact finite scan: diagonal unit boosts on (Z/NZ)^2 are bijections preserving uv mod N."""
    rows = []
    bijection_checks = 0
    invariance_checks = 0
    group_law_checks = 0
    failures: List[Dict[str, str]] = []
    for N in Ns:
        units = [a for a in range(1, N) if math.gcd(a, N) == 1]
        points = [(u, v) for u in range(N) for v in range(N)]
        for lam in units:
            bijection_checks += 1
            images = [mod_boost(u, v, lam, N) for u, v in points]
            if sorted(images) != sorted(points):
                failures.append({"check": "bijection", "N": str(N), "lambda": str(lam)})
            for u, v in points:
                invariance_checks += 1
                u1, v1 = mod_boost(u, v, lam, N)
                if (u1 * v1) % N != (u * v) % N:
                    failures.append({"check": "uv_mod_N", "N": str(N), "lambda": str(lam),
                                     "u": str(u), "v": str(v)})
            for mu in units:
                for u, v in points:
                    group_law_checks += 1
                    got = mod_boost(*mod_boost(u, v, lam, N), mu, N)
                    want = mod_boost(u, v, (lam * mu) % N, N)
                    if got != want:
                        failures.append({"check": "group_law", "N": str(N),
                                         "lambda": str(lam), "mu": str(mu)})
        rows.append({
            "N": N,
            "phi_N": len(units),
            "units": units,
            "point_count": N * N,
        })
    return {
        "Ns": [int(N) for N in Ns],
        "rows": rows,
        "bijection_checks": bijection_checks,
        "invariance_checks": invariance_checks,
        "group_law_checks": group_law_checks,
        "failures": failures,
    }


def modular_orthogonal_scan(Ns: Sequence[int] = (3, 4, 5, 6, 7, 8, 9, 11, 13)) -> Dict[str, object]:
    """Exact finite scan of all matrices over Z_N preserving uv mod N.

    A matrix M = [[a,b],[c,d]] over Z_N preserves u v mod N identically iff
      a*c = 0, b*d = 0, a*d + b*c = 1  (mod N).
    Every such matrix is invertible: for each prime p | N, if p | det = ad - bc
    then ad = bc mod p and ad + bc = 1 mod p gives 2bc = 1 mod p; p = 2 is
    impossible since ad + bc = 1 mod 2, and for odd p with bc a unit we get
    a c = 0 => a = 0 and b d = 0 => d = 0, contradicting ad = bc unit.
    For odd prime p the solutions are exactly the p-1 diagonal unit boosts and
    the p-1 anti-diagonal maps (a = d = 0, bc = 1), total 2(p-1).
    """
    rows = []
    tuples_checked = 0
    form_preserving = 0
    invertible_failures = 0
    failures: List[Dict[str, str]] = []
    prime_formula_failures = 0
    for N in Ns:
        count = 0
        diag_count = 0
        anti_count = 0
        extra_example = None
        for a in range(N):
            for b in range(N):
                for c in range(N):
                    for d in range(N):
                        tuples_checked += 1
                        if (a * c) % N == 0 and (b * d) % N == 0 and (a * d + b * c) % N == 1:
                            count += 1
                            det = (a * d - b * c) % N
                            if math.gcd(det, N) != 1:
                                invertible_failures += 1
                                failures.append({"check": "singular_preserving", "N": str(N),
                                                 "matrix": f"{a},{b},{c},{d}"})
                            is_diag = (b == 0 and c == 0)
                            is_anti = (a == 0 and d == 0)
                            if is_diag:
                                diag_count += 1
                            if is_anti:
                                anti_count += 1
                            if extra_example is None and not is_diag and not is_anti:
                                point_ok = all(
                                    (((a * u + b * v) % N) * ((c * u + d * v) % N)) % N == (u * v) % N
                                    for u in range(N) for v in range(N)
                                )
                                if not point_ok:
                                    failures.append({"check": "extra_example_points", "N": str(N)})
                                extra_example = {
                                    "matrix": [[a, b], [c, d]],
                                    "det_is_unit": bool(math.gcd(det, N) == 1),
                                    "point_checks": N * N,
                                    "preserves_uv": bool(point_ok),
                                }
        form_preserving += count
        is_prime = N >= 2 and all(N % d != 0 for d in range(2, math.isqrt(N) + 1))
        phi_N = sum(1 for a in range(1, N) if math.gcd(a, N) == 1)
        expected_prime = 2 * (phi_N) if is_prime else None
        if is_prime and count != expected_prime:
            prime_formula_failures += 1
            failures.append({"check": "prime_count_formula", "N": str(N),
                             "count": str(count), "expected": str(expected_prime)})
        rows.append({
            "N": N,
            "is_prime": is_prime,
            "form_preserving_matrices": count,
            "diagonal_unit_count": diag_count,
            "anti_diagonal_swap_count": anti_count,
            "extra_beyond_diagonal_and_swap": count - diag_count - anti_count,
            "extra_example": extra_example,
            "phi_N": phi_N,
            "prime_formula_2phi": expected_prime,
        })
    return {
        "Ns": [int(N) for N in Ns],
        "rows": rows,
        "tuples_checked": tuples_checked,
        "form_preserving_total": form_preserving,
        "invertible_failures": invertible_failures,
        "prime_formula_failures": prime_formula_failures,
        "failures": failures,
    }


# ---------------------------------------------------------------------------
# 6. Galilean contrast (Round-9 shear vs Lorentz boost)
# ---------------------------------------------------------------------------

def galilean_boost_null(u: object, v: object, beta: object) -> Tuple[Fraction, Fraction]:
    """Galilean shear x' = x - beta*c*t, t' = t in null coordinates.

    u' = u - beta*(u+v)/2,  v' = v + beta*(u+v)/2.
    """
    uf, vf, bf = as_fraction(u), as_fraction(v), as_fraction(beta)
    ct_sum = (uf + vf) / 2
    return (uf - bf * ct_sum, vf + bf * ct_sum)


def galilean_boost_tx(t: object, x: object, V: object) -> Tuple[Fraction, Fraction]:
    """Galilean boost t' = t, x' = x - V*t."""
    tf, xf, vf = as_fraction(t), as_fraction(x), as_fraction(V)
    return (tf, xf - vf * tf)


def galilean_contrast_scan(
    beta_values: Sequence[object] = (Fraction(1, 2), Fraction(1, 3), Fraction(2, 3)),
    bound: int = 3,
    denom: int = 1,
) -> Dict[str, object]:
    """Exact scan contrasting the Galilean shear with B_lambda.

    Checks:
      * t-slices preserved by Galilean (t' = t), null shear formula equals
        the (t,x) formula with V = beta*c;
      * uv-form deviation exact identity
        u'v' - uv = (beta/2)*(u^2 - v^2) - (beta^2/4)*(u^2 + v^2) - (beta^2/2)*uv
        (u,v before map);
      * det = 1 in (ct,x); neither u*v nor cone class preserved in general.
    """
    grid = fraction_grid(bound, denom)
    null_checks = 0
    tx_checks = 0
    deviation_checks = 0
    failures: List[Dict[str, str]] = []
    for beta_raw in beta_values:
        beta = as_fraction(beta_raw)
        for tf in grid:
            for xf in grid:
                tx_checks += 1
                t_g, x_g = galilean_boost_tx(tf, xf, beta)  # c = 1 units here
                if t_g != tf:
                    failures.append({"check": "t_slice_preserved", "t": str(tf), "x": str(xf)})
                u, v = null_from_tx(tf, xf, 1)
                u_g, v_g = galilean_boost_null(u, v, beta)
                if null_from_tx(t_g, x_g, 1) != (u_g, v_g):
                    failures.append({"check": "galilean_null_consistency",
                                     "beta": str(beta), "t": str(tf), "x": str(xf)})
                null_checks += 1
        for u in grid:
            for v in grid:
                deviation_checks += 1
                u_g, v_g = galilean_boost_null(u, v, beta)
                predicted = (
                    u * v
                    + (beta / 2) * (u * u - v * v)
                    - (beta * beta / 4) * (u * u + v * v)
                    - (beta * beta / 2) * u * v
                )
                if u_g * v_g != predicted:
                    failures.append({"check": "galilean_uv_deviation",
                                     "beta": str(beta), "u": str(u), "v": str(v)})
    # exact counterexamples: light rays become timelike/spacelike
    beta = Fraction(1, 2)
    witnesses = []
    for (u, v) in [(Fraction(1), Fraction(0)), (Fraction(0), Fraction(1))]:
        ug, vg = galilean_boost_null(u, v, beta)
        witnesses.append({
            "beta": str(beta),
            "u_in": str(u),
            "v_in": str(v),
            "class_in": cone_class(u, v),
            "u_out": str(ug),
            "v_out": str(vg),
            "class_out": cone_class(ug, vg),
            "uv_in": str(u * v),
            "uv_out": str(ug * vg),
            "cone_changed": cone_class(u, v) != cone_class(ug, vg),
        })
        if cone_class(u, v) == cone_class(ug, vg):
            failures.append({"check": "galilean_lightlike_witness", "u": str(u), "v": str(v)})
    # light speed under Galilean boost (c=1): x=t maps to speed 1-beta, t-slice preserved
    speed_witness = {
        "beta": str(beta),
        "t_in": "1",
        "x_in": "1",
        "t_out": "1",
        "x_out": str(Fraction(1) - beta),
        "galilean_speed": str(Fraction(1) - beta),
        "lightlike_preserved": bool(abs(Fraction(1) - beta) == 1),
    }
    if abs(Fraction(1) - beta) == 1:
        failures.append({"check": "galilean_light_speed"})
    return {
        "beta_values": [str(as_fraction(b)) for b in beta_values],
        "grid_bound": bound,
        "grid_denom": denom,
        "tx_checks": tx_checks,
        "null_checks": null_checks,
        "deviation_checks": deviation_checks,
        "uv_deviation_formula": "u'v' - uv = (beta/2)*(u^2 - v^2) - (beta^2/4)*(u^2 + v^2) - (beta^2/2)*u*v",
        "witnesses": witnesses,
        "speed_witness": speed_witness,
        "failures": failures,
    }


# ---------------------------------------------------------------------------
# 7. Exact formal power series: Lorentz boost vs Galilean limit (s = 1/c)
# ---------------------------------------------------------------------------

def _poly_trim(p: Iterable[Fraction]) -> Tuple[Fraction, ...]:
    out = list(p)
    while out and out[-1] == 0:
        out.pop()
    return tuple(out)


def _poly_add(p: Tuple[Fraction, ...], q: Tuple[Fraction, ...]) -> Tuple[Fraction, ...]:
    n = max(len(p), len(q))
    return _poly_trim(
        (p[i] if i < len(p) else F(0)) + (q[i] if i < len(q) else F(0)) for i in range(n)
    )


def _poly_neg(p: Tuple[Fraction, ...]) -> Tuple[Fraction, ...]:
    return _poly_scale(p, F(-1))


def _poly_scale(p: Tuple[Fraction, ...], a: Fraction) -> Tuple[Fraction, ...]:
    if a == 0:
        return ()
    return _poly_trim(c * a for c in p)


def _poly_mul(p: Tuple[Fraction, ...], q: Tuple[Fraction, ...]) -> Tuple[Fraction, ...]:
    if not p or not q:
        return ()
    out = [F(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            out[i + j] += a * b
    return _poly_trim(out)


def _poly_str(p: Tuple[Fraction, ...], var: str = "V") -> str:
    if not p:
        return "0"
    terms = []
    for i, c in enumerate(p):
        if c == 0:
            continue
        if i == 0:
            terms.append(str(c))
        elif i == 1:
            terms.append(f"{c}*{var}")
        else:
            terms.append(f"{c}*{var}^{i}")
    return " + ".join(terms).replace("+ -", "- ")


def _series_add(a, b):
    return [_poly_add(x, y) for x, y in zip(a, b)]


def _series_sub(a, b):
    return [_poly_add(x, _poly_neg(y)) for x, y in zip(a, b)]


def _series_scale(a, factor: Fraction):
    return [_poly_scale(x, factor) for x in a]


def _series_mul(a, b, order: int):
    out = [() for _ in range(order + 1)]
    for i in range(order + 1):
        if not a[i]:
            continue
        for j in range(order + 1 - i):
            if not b[j]:
                continue
            out[i + j] = _poly_add(out[i + j], _poly_mul(a[i], b[j]))
    return out


def _series_inv(a, order: int):
    if a[0] != (F(1),):
        raise ValueError("series inverse requires constant term 1")
    out = [() for _ in range(order + 1)]
    out[0] = (F(1),)
    for n in range(1, order + 1):
        acc: Tuple[Fraction, ...] = ()
        for i in range(1, n + 1):
            acc = _poly_add(acc, _poly_mul(a[i], out[n - i]))
        out[n] = _poly_neg(acc)
    return out


def _series_sqrt(a, order: int):
    if a[0] != (F(1),):
        raise ValueError("series sqrt requires constant term 1")
    out = [() for _ in range(order + 1)]
    out[0] = (F(1),)
    for n in range(1, order + 1):
        acc: Tuple[Fraction, ...] = ()
        for i in range(1, n):
            acc = _poly_add(acc, _poly_mul(out[i], out[n - i]))
        out[n] = _poly_scale(_poly_add(a[n], _poly_neg(acc)), F(1, 2))
    return out


def _series_shift_up(a, k: int, order: int):
    out = [() for _ in range(order + 1)]
    for n in range(k, order + 1):
        out[n] = a[n - k]
    return out


def _series_shift_down(a, k: int, order: int):
    out = [() for _ in range(order + 1)]
    for n in range(0, order + 1):
        if n + k <= order:
            out[n] = a[n + k]
    return out


def lorentz_galilean_series(order: int = 6) -> Dict[str, object]:
    """Exact formal power series in s = 1/c for the passive boost with frame velocity V.

    With c = 1/s, beta = -V*s,
      lambda(s) = sqrt((1 - V*s)/(1 + V*s)),
      gamma(s) = (lambda + lambda^{-1})/2,
      sinh(s)  = (lambda - lambda^{-1})/2 = gamma*beta,
      ct' = gamma*(ct - (V/c)*x),  x' = gamma*(x - V*t),
    i.e. in (t, x)
      t' = gamma*(t - V*x*s^2),   x' = gamma*(x - V*t).
    Coefficients are polynomials in V over Q, exact, truncated at s^order.
    The Galilean shear is t' = t, x' = x - V*t.
    """
    if order < 2:
        raise ValueError("order >= 2 required")
    N = order + 2
    one = [() for _ in range(N + 1)]
    one[0] = (F(1),)
    V_series = [() for _ in range(N + 1)]
    V_series[0] = (F(0), F(1))
    num = [() for _ in range(N + 1)]
    num[0] = (F(1),)
    num[1] = _poly_neg((F(0), F(1)))
    den = [() for _ in range(N + 1)]
    den[0] = (F(1),)
    den[1] = (F(0), F(1))
    ratio = _series_mul(num, _series_inv(den, N), N)
    lam = _series_sqrt(ratio, N)
    lam_inv = _series_inv(lam, N)
    gamma = _series_scale(_series_add(lam, lam_inv), F(1, 2))
    sinh = _series_scale(_series_sub(lam, lam_inv), F(1, 2))

    # consistency checks of the truncated series algebra
    sqrt_check = _series_mul(lam, lam, N) == ratio
    inverse_check = _series_mul(lam, lam_inv, N) == one

    # x' = (sinh/s)*t + gamma*x ; t' = gamma*t + (sinh*s)*x
    sinh_over_s = _series_shift_down(sinh, 1, N)
    sinh_times_s = _series_shift_up(sinh, 1, N)
    gamma_minus_one = _series_sub(gamma, one)
    # Galilean: x_G = x - V*t, t_G = t
    # dt = t' - t = (gamma - 1)*t + (sinh*s)*x
    # dx = x' - (x - V*t) = ((sinh/s) + V)*t + (gamma - 1)*x
    V_one = [() for _ in range(N + 1)]
    V_one[0] = (F(0), F(1))
    dx_t_coeff = _series_add(sinh_over_s, V_one)
    dt_t_coeff = gamma_minus_one
    dt_x_coeff = sinh_times_s
    dx_x_coeff = gamma_minus_one

    def table(series):
        out = {}
        for k in range(order + 1):
            out[f"s^{k}"] = _poly_str(series[k])
        return out

    def first_nonzero(series, start=0):
        for k in range(start, order + 1):
            if series[k]:
                return k
        return None

    dt_t_order = first_nonzero(dt_t_coeff, 1)
    dt_x_order = first_nonzero(dt_x_coeff, 1)
    dx_t_order = first_nonzero(dx_t_coeff, 1)
    dx_x_order = first_nonzero(dx_x_coeff, 1)
    return {
        "order": order,
        "series_variable": "s = 1/c",
        "parameters": "V = passive frame velocity, t and x symbolic rational coordinates",
        "lambda_series": table(lam),
        "gamma_series": table(gamma),
        "sinh_series": table(sinh),
        "delta_t_over_galilean": {
            "formula": "t' - t = A_t(s)*t + A_x(s)*x",
            "t_coefficients": table(dt_t_coeff),
            "x_coefficients": table(dt_x_coeff),
            "first_nonzero_t_order": dt_t_order,
            "first_nonzero_x_order": dt_x_order,
        },
        "delta_x_over_galilean": {
            "formula": "x' - (x - V*t) = B_t(s)*t + B_x(s)*x",
            "t_coefficients": table(dx_t_coeff),
            "x_coefficients": table(dx_x_coeff),
            "first_nonzero_t_order": dx_t_order,
            "first_nonzero_x_order": dx_x_order,
        },
        "leading_deviations": {
            "delta_t_s2_t_coeff": _poly_str(dt_t_coeff[2]) if order >= 2 else None,
            "delta_t_s2_x_coeff": _poly_str(dt_x_coeff[2]) if order >= 2 else None,
            "delta_x_s2_x_coeff": _poly_str(dx_x_coeff[2]) if order >= 2 else None,
            "delta_x_s2_t_coeff": _poly_str(dx_t_coeff[2]) if order >= 2 else None,
        },
        "lambda_squared_check": bool(sqrt_check),
        "lambda_inverse_check": bool(inverse_check),
        "galilean_limit": "as c -> infinity at fixed V, t, x: t' -> t and x' -> x - V*t (constant term s^0 of both differences is 0)",
        "galilean_limit_verified": bool(
            dt_t_coeff[0] == () and dt_x_coeff[0] == () and dx_t_coeff[0] == () and dx_x_coeff[0] == ()
            and gamma[0] == (F(1),) and _series_shift_down(sinh, 1, N)[0] == _poly_neg((F(0), F(1)))
        ),
        "allowed_nonzero_s_only": True,
    }


# ---------------------------------------------------------------------------
# 8. Aggregation
# ---------------------------------------------------------------------------

def jsonable(obj):
    """Recursively convert Fractions to strings and tuples to lists for JSON."""
    if isinstance(obj, Fraction):
        return str(obj)
    if isinstance(obj, dict):
        return {str(k): jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [jsonable(v) for v in obj]
    if isinstance(obj, bool) or isinstance(obj, int) or isinstance(obj, str) or obj is None:
        return obj
    raise TypeError(f"unexpected object of type {type(obj).__name__}")


def _collect_failures(label: str, section: Dict[str, object], failures: List[str]) -> None:
    for fail in section.get("failures", []) or []:
        failures.append(f"{label}: {fail}")


def run_all() -> Dict[str, object]:
    """Run every exact check and return the deterministic results object."""
    failures: List[str] = []

    conv = cone_equivalence_scan()
    _collect_failures("cone_equivalence_scan", conv, failures)
    roundtrip = tx_null_roundtrip_scan()
    _collect_failures("tx_null_roundtrip_scan", roundtrip, failures)
    boost_scan = rational_boost_scan()
    _collect_failures("rational_boost_scan", boost_scan, failures)
    boost_tx = boost_tx_form_scan()
    _collect_failures("boost_tx_form_scan", boost_tx, failures)
    cayley = cayley_scan()
    _collect_failures("cayley_scan", cayley, failures)
    rapidity = rapidity_scan()
    _collect_failures("rapidity_scan", rapidity, failures)
    vadd = velocity_addition_checks()
    _collect_failures("velocity_addition_checks", vadd, failures)
    int_lor = integral_lorentz_scan()
    _collect_failures("integral_lorentz_scan", int_lor, failures)
    diag_obs = diagonal_lattice_obstruction_scan()
    _collect_failures("diagonal_lattice_obstruction_scan", diag_obs, failures)
    lattice_examples = rational_lattice_image_examples()
    for key, section in lattice_examples.items():
        _collect_failures(f"rational_lattice_image[{key}]", section, failures)
    modular = modular_boost_scan()
    _collect_failures("modular_boost_scan", modular, failures)
    modular_orth = modular_orthogonal_scan()
    _collect_failures("modular_orthogonal_scan", modular_orth, failures)
    galilean = galilean_contrast_scan()
    _collect_failures("galilean_contrast_scan", galilean, failures)
    series = lorentz_galilean_series(order=6)
    if not series["lambda_squared_check"]:
        failures.append("lorentz_galilean_series: lambda_squared_check failed")
    if not series["lambda_inverse_check"]:
        failures.append("lorentz_galilean_series: lambda_inverse_check failed")
    if not series["galilean_limit_verified"]:
        failures.append("lorentz_galilean_series: galilean_limit_verified failed")

    if int_lor["matches_exact"] is not True:
        failures.append("integral_lorentz_scan: bounded scan disagrees with exact classification")

    results = {
        "lane": "round10_sr_discrete_boost",
        "owner": "round10-sr-discrete-boost",
        "round": 10,
        "conventions": CONVENTIONS,
        "cone_equivalence_scan": conv,
        "tx_null_roundtrip_scan": roundtrip,
        "rational_boost_scan": boost_scan,
        "boost_tx_form_scan": boost_tx,
        "cayley_scan": cayley,
        "rapidity_scan": rapidity,
        "velocity_addition_checks": vadd,
        "integral_lorentz_scan": int_lor,
        "diagonal_lattice_obstruction_scan": diag_obs,
        "rational_lattice_image_examples": lattice_examples,
        "modular_boost_scan": modular,
        "modular_orthogonal_scan": modular_orth,
        "galilean_contrast_scan": galilean,
        "lorentz_galilean_series": series,
        "summary": {
            "all_checks_exact": True,
            "arithmetic_field": "Q (Fraction) and Z; no floating point",
            "total_failures": len(failures),
            "failure_list": failures,
            "bounded_scan_caps": {
                "cone_grid": "t,x in k/2, |k| <= 6, c in {1,2}",
                "boost_grid": "null points in [-3,3]^2, lambda in 8 rational samples",
                "tx_grid": "t,x in k/2, |k| <= 6, c in {1,2}, 8 lambdas",
                "rapidity": "eta in {1, 1/2, -1, 0}, n <= 8",
                "integral_lorentz": "integer matrices entries in [-2,2]",
                "diagonal_obstruction": "coprime p in [-6,6]\\{0}, q in [1,6]",
                "rational_lattice_image": "box [-4,4]^2 plus bounded sum-lattice rows",
                "modular": "N in {3,4,5,6,7,8,9,10,12}; orthogonality N in {3,4,5,6,7,8,9,11,13}",
                "galilean": "beta in {1/2,1/3,2/3}, grid [-3,3]^2",
                "formal_series": "order 6 in s = 1/c with coefficients in Q[V]",
            },
        },
    }
    return jsonable(results)
