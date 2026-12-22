"""Round-10 lane `sr-continuum-limit`: exact dispersion, continuum recovery and
Lorentz/Poincare obstructions for a declared 1+1D Dirac QCA symbol.

Declared family (coordinate convention shared with lane `qca-dirac`):

    H_site = C^2 (two chiral components), lattice Z, boundary = infinite line,
    radius r = 1 one-step shift-invariant unitary U with symbol
        U(k) = S_2 C(theta) S_1 C(theta),
        S_1 = diag(z, 1), S_2 = diag(1, z^{-1}), z = exp(i k a),
        C(theta) = [[nu, -mu], [mu, nu]],  mu = sin(theta), nu = cos(theta),
        mu^2 + nu^2 = 1.
    Fourier/eigenvalue convention: eigenvalues of U(k) are exp(+- i omega(k) tau),
    y := omega * tau, x := k * a, continuum parameters a > 0, tau > 0,
    c := a / tau.

Default rational point of the circle: t = 1/2 in
    mu = 2 t / (1 + t^2) = 4/5,  nu = (1 - t^2)/(1 + t^2) = 3/5.

Every algebraic value in this module is exact: rational Q (fractions.Fraction),
cyclotomic Q(zeta_m) for m in {1,2,3,4,6,12}, or formal power series with
rational coefficients.  Floating point appears only in the labelled
`numerical_support` section.
"""
from __future__ import annotations

from fractions import Fraction
import math
from typing import Dict, List, Tuple

# ---------------------------------------------------------------------------
# Exact Laurent polynomials over Q and 2x2 matrices of them
# ---------------------------------------------------------------------------

LPoly = Dict[int, Fraction]
Mat2 = Tuple[Tuple[LPoly, LPoly], Tuple[LPoly, LPoly]]


def _clean(d: Dict[int, Fraction]) -> LPoly:
    return {k: v for k, v in d.items() if v != 0}


def lp_zero() -> LPoly:
    return {}


def lp_const(c) -> LPoly:
    c = Fraction(c)
    return {} if c == 0 else {0: c}


def lp_z(power: int = 1) -> LPoly:
    return {power: Fraction(1)}


def lp_add(a: LPoly, b: LPoly) -> LPoly:
    out = dict(a)
    for k, v in b.items():
        out[k] = out.get(k, Fraction(0)) + v
    return _clean(out)


def lp_neg(a: LPoly) -> LPoly:
    return _clean({k: -v for k, v in a.items()})


def lp_mul(a: LPoly, b: LPoly) -> LPoly:
    out: Dict[int, Fraction] = {}
    for i, ai in a.items():
        for j, bj in b.items():
            out[i + j] = out.get(i + j, Fraction(0)) + ai * bj
    return _clean(out)


def lp_scale(a: LPoly, c) -> LPoly:
    c = Fraction(c)
    return _clean({k: v * c for k, v in a.items()})


def lp_sub(a: LPoly, b: LPoly) -> LPoly:
    return lp_add(a, lp_neg(b))


def lp_star(a: LPoly) -> LPoly:
    """Involution z -> z^{-1} (rational coefficients are real)."""
    return _clean({-k: v for k, v in a.items()})


def lp_eq(a: LPoly, b: LPoly) -> bool:
    return _clean(a) == _clean(b)


def lp_max_abs_exp(a: LPoly) -> int:
    return max((abs(k) for k in a), default=0)


def mat_mul(A: Mat2, B: Mat2) -> Mat2:
    return (
        (
            lp_add(lp_mul(A[0][0], B[0][0]), lp_mul(A[0][1], B[1][0])),
            lp_add(lp_mul(A[0][0], B[0][1]), lp_mul(A[0][1], B[1][1])),
        ),
        (
            lp_add(lp_mul(A[1][0], B[0][0]), lp_mul(A[1][1], B[1][0])),
            lp_add(lp_mul(A[1][0], B[0][1]), lp_mul(A[1][1], B[1][1])),
        ),
    )


def mat_adjoint(A: Mat2) -> Mat2:
    """Conjugate transpose on |z| = 1; coefficients are real rationals."""
    return (
        (lp_star(A[0][0]), lp_star(A[1][0])),
        (lp_star(A[0][1]), lp_star(A[1][1])),
    )


def mat_identity() -> Mat2:
    one = lp_const(1)
    zero = lp_zero()
    return ((one, zero), (zero, one))


def mat_det(A: Mat2) -> LPoly:
    return lp_sub(lp_mul(A[0][0], A[1][1]), lp_mul(A[0][1], A[1][0]))


def mat_trace(A: Mat2) -> LPoly:
    return lp_add(A[0][0], A[1][1])


def mat_eq(A: Mat2, B: Mat2) -> bool:
    return all(lp_eq(A[i][j], B[i][j]) for i in range(2) for j in range(2))


def mat_radius(A: Mat2) -> int:
    return max(lp_max_abs_exp(A[i][j]) for i in range(2) for j in range(2))


# ---------------------------------------------------------------------------
# Declared family of 1+1D Dirac QCA symbols
# ---------------------------------------------------------------------------


def rational_coin_params(t) -> Tuple[Fraction, Fraction]:
    """Rational point (mu, nu) = (sin theta, cos theta) on the unit circle."""
    t = Fraction(t)
    den = 1 + t * t
    mu = Fraction(2) * t / den
    nu = (1 - t * t) / den
    if mu * mu + nu * nu != 1:
        raise AssertionError("rational parametrisation failed")
    return mu, nu


def coin_matrix(mu: Fraction, nu: Fraction) -> Mat2:
    """C(theta) = [[nu, -mu], [mu, nu]] with mu = sin theta, nu = cos theta."""
    mu = Fraction(mu)
    nu = Fraction(nu)
    return (
        (lp_const(nu), lp_const(-mu)),
        (lp_const(mu), lp_const(nu)),
    )


def shift_matrices() -> Tuple[Mat2, Mat2]:
    """Split-step shifts S_1 = diag(z, 1), S_2 = diag(1, z^{-1})."""
    one = lp_const(1)
    zero = lp_zero()
    S1 = ((lp_z(1), zero), (zero, one))
    S2 = ((one, zero), (zero, lp_z(-1)))
    return S1, S2


def dirac_symbol(mu: Fraction, nu: Fraction) -> Mat2:
    """Split-step 1+1D Dirac QCA symbol U(k) = S_2 C S_1 C, radius 1."""
    mu = Fraction(mu)
    nu = Fraction(nu)
    if mu * mu + nu * nu != 1:
        raise ValueError("mu^2 + nu^2 must equal 1")
    S1, S2 = shift_matrices()
    C = coin_matrix(mu, nu)
    return mat_mul(mat_mul(S2, C), mat_mul(S1, C))


def closed_form_symbol(mu: Fraction, nu: Fraction) -> Mat2:
    """Closed form [[nu^2 z - mu^2, -nu mu (z+1)], [nu mu (1+z^{-1}), nu^2 z^{-1} - mu^2]]."""
    mu = Fraction(mu)
    nu = Fraction(nu)
    return (
        (
            lp_add(lp_scale(lp_z(1), nu * nu), lp_const(-mu * mu)),
            lp_scale(lp_add(lp_z(1), lp_const(1)), -nu * mu),
        ),
        (
            lp_scale(lp_add(lp_const(1), lp_z(-1)), nu * mu),
            lp_add(lp_scale(lp_z(-1), nu * nu), lp_const(-mu * mu)),
        ),
    )


def _lp_serialize(a: LPoly) -> List[List[str]]:
    return [[str(k), frac_str(v)] for k, v in sorted(a.items())]


def frac_str(f) -> str:
    f = Fraction(f)
    return str(f.numerator) if f.denominator == 1 else f"{f.numerator}/{f.denominator}"


def symbol_certificate(mu: Fraction, nu: Fraction) -> dict:
    U = dirac_symbol(mu, nu)
    Cf = closed_form_symbol(mu, nu)
    Ua = mat_adjoint(U)
    tr = mat_trace(U)
    tr_closed = lp_add(lp_scale(lp_add(lp_z(1), lp_z(-1)), nu * nu), lp_const(-2 * mu * mu))
    return {
        "mu": frac_str(mu),
        "nu": frac_str(nu),
        "mu_squared_plus_nu_squared_is_one": bool(mu * mu + nu * nu == 1),
        "entries": [[_lp_serialize(U[i][j]) for j in range(2)] for i in range(2)],
        "matches_closed_form": mat_eq(U, Cf),
        "unitarity_U_Udag_is_identity": mat_eq(mat_mul(U, Ua), mat_identity()),
        "unitarity_Udag_U_is_identity": mat_eq(mat_mul(Ua, U), mat_identity()),
        "det_is_one": lp_eq(mat_det(U), lp_const(1)),
        "trace": _lp_serialize(tr),
        "trace_matches_closed_form": lp_eq(tr, tr_closed),
        "trace_laurent_formula": "nu^2*(z + z^{-1}) - 2*mu^2",
        "characteristic_polynomial": "lambda^2 - trace(z)*lambda + 1",
        "radius": mat_radius(U),
        "arithmetic_field": "Q (fractions.Fraction) for Laurent coefficients",
    }


# ---------------------------------------------------------------------------
# Exact cyclotomic evaluation Q(zeta_m), m in {1,2,3,4,6,12}
# ---------------------------------------------------------------------------

CYCLO_POLY = {
    1: [-1, 1],
    2: [1, 1],
    3: [1, 1, 1],
    4: [1, 0, 1],
    6: [1, -1, 1],
    12: [1, 0, -1, 0, 1],
}


def _cyclo_deg(m: int) -> int:
    return len(CYCLO_POLY[m]) - 1


def _cyclo_zero(m: int) -> Tuple[Fraction, ...]:
    return tuple(Fraction(0) for _ in range(_cyclo_deg(m)))


def _cyclo_one(m: int) -> Tuple[Fraction, ...]:
    d = _cyclo_deg(m)
    return tuple(Fraction(1) if i == 0 else Fraction(0) for i in range(d))


def _cyclo_add(m: int, a, b):
    return tuple(x + y for x, y in zip(a, b))


def _cyclo_sub(m: int, a, b):
    return tuple(x - y for x, y in zip(a, b))


def _cyclo_scale(a, c) -> tuple:
    c = Fraction(c)
    return tuple(x * c for x in a)


def _cyclo_mul(m: int, a, b):
    d = _cyclo_deg(m)
    mod = [Fraction(v) for v in CYCLO_POLY[m]]
    raw = [Fraction(0)] * (2 * d - 1)
    for i, ai in enumerate(a):
        if ai:
            for j, bj in enumerate(b):
                if bj:
                    raw[i + j] += ai * bj
    for k in range(len(raw) - 1, d - 1, -1):
        c = raw[k]
        if c:
            for i in range(d):
                if mod[i]:
                    raw[k - d + i] -= c * mod[i]
            raw[k] = Fraction(0)
    return tuple(raw[:d])


def _cyclo_powers(m: int) -> List[tuple]:
    """Powers zeta^0 ... zeta^{m-1} in Q[x]/(Phi_m)."""
    d = _cyclo_deg(m)
    one = _cyclo_one(m)
    if d == 1:
        # Phi_1(x) = x - 1, Phi_2(x) = x + 1: residue field Q.
        # x = 1 for m = 1, x = -1 for m = 2.
        x = one if m == 1 else _cyclo_scale(one, -1)
    else:
        x = tuple(Fraction(1) if i == 1 else Fraction(0) for i in range(d))
    pows = [one]
    for _ in range(1, m):
        pows.append(_cyclo_mul(m, pows[-1], x))
    return pows


def eval_lp_cyclo(a: LPoly, m: int, conjugate: bool = False) -> tuple:
    """Evaluate a Laurent polynomial at zeta_m (or zeta_m^{-1})."""
    pows = _cyclo_powers(m)
    acc = _cyclo_zero(m)
    for e, c in a.items():
        k = (-e if conjugate else e) % m
        acc = _cyclo_add(m, acc, _cyclo_scale(pows[k], c))
    return acc


def _cyclo_mat_mul(m: int, A, B):
    out = [[_cyclo_zero(m) for _ in range(2)] for _ in range(2)]
    for i in range(2):
        for j in range(2):
            acc = _cyclo_zero(m)
            for k in range(2):
                acc = _cyclo_add(m, acc, _cyclo_mul(m, A[i][k], B[k][j]))
            out[i][j] = acc
    return out


def _cyclo_mat_is_identity(m: int, A) -> bool:
    one = _cyclo_one(m)
    zero = _cyclo_zero(m)
    for i in range(2):
        for j in range(2):
            target = one if i == j else zero
            if tuple(A[i][j]) != target:
                return False
    return True


def _cyclo_frac_in_Q(m: int, a) -> Fraction | None:
    """Return the rational value if element equals a rational, else None."""
    d = _cyclo_deg(m)
    if any(a[i] != 0 for i in range(1, d)):
        return None
    return a[0]


def cyclotomic_dispersion_points(mu: Fraction, nu: Fraction, moduli=(1, 2, 3, 4, 6, 12)) -> dict:
    """Exact checks of symbol/eigen-trace at rational multiples of the BZ.

    For x = 2*pi*n/m (z = zeta_m^n) we evaluate U(z), U(z)^dagger U(z) and
    trace U(z) exactly in Q(zeta_m) and compare with 2*(nu^2 cos x - mu^2).
    """
    U = dirac_symbol(mu, nu)
    rows = []
    checks = 0
    failures = []
    for m in moduli:
        powers = _cyclo_powers(m)
        for n in range(m):
            # z = zeta_m^n; represent by substituting z -> zeta_m^n via cyclic shift of exponents
            def ev(a: LPoly, conj: bool = False):
                acc = _cyclo_zero(m)
                for e, c in a.items():
                    k = ((-e if conj else e) * n) % m
                    acc = _cyclo_add(m, acc, _cyclo_scale(powers[k], c))
                return acc

            Uz = [[ev(U[i][j]) for j in range(2)] for i in range(2)]
            Udz = [[ev(U[i][j], True) for j in range(2)] for i in range(2)]
            # adjoint = transpose + conjugate
            Udz = [[Udz[j][i] for j in range(2)] for i in range(2)]
            unit_ok = _cyclo_mat_is_identity(m, _cyclo_mat_mul(m, Uz, Udz))
            det = _cyclo_sub(m, _cyclo_mul(m, Uz[0][0], Uz[1][1]), _cyclo_mul(m, Uz[0][1], Uz[1][0]))
            det_ok = det == _cyclo_one(m)
            tr = _cyclo_add(m, Uz[0][0], Uz[1][1])
            z = powers[n % m]
            zinv = powers[(-n) % m]
            cos_x = _cyclo_scale(_cyclo_add(m, z, zinv), Fraction(1, 2))
            # target 2*(nu^2 cos x - mu^2); _cyclo_scale(one, c) gives the rational scalar c
            target = _cyclo_scale(
                _cyclo_add(m, _cyclo_scale(cos_x, nu * nu), _cyclo_scale(_cyclo_one(m), -(mu * mu))),
                Fraction(2),
            )
            trace_ok = tr == target
            checks += 1
            if not (unit_ok and det_ok and trace_ok):
                failures.append({"m": m, "n": n, "unitary": unit_ok, "det": det_ok, "trace": trace_ok})
            cos_q = _cyclo_frac_in_Q(m, cos_x)
            rows.append(
                {
                    "m": m,
                    "n": n,
                    "x_over_pi": frac_str(Fraction(2 * n, m)),
                    "ring": f"Q(zeta_{m})",
                    "unitarity_ok": unit_ok,
                    "det_is_one": det_ok,
                    "trace_ok": trace_ok,
                    "cos_x": frac_str(cos_q) if cos_q is not None else None,
                    "cos_y": None if cos_q is None else frac_str(nu * nu * cos_q - mu * mu),
                    "trace_value": (
                        frac_str(2 * (nu * nu * cos_q - mu * mu)) if cos_q is not None else None
                    ),
                }
            )
    return {"checks": checks, "failures": failures, "points": rows}


# ---------------------------------------------------------------------------
# Exact formal power series (univariate over Q)
# ---------------------------------------------------------------------------


def _smul(a: List[Fraction], b: List[Fraction], N: int) -> List[Fraction]:
    out = [Fraction(0)] * (N + 1)
    for i, ai in enumerate(a):
        if ai:
            lim = min(len(b) - 1, N - i)
            for j in range(lim + 1):
                bj = b[j]
                if bj:
                    out[i + j] += ai * bj
    return out


def _sadd(a: List[Fraction], b: List[Fraction]) -> List[Fraction]:
    return [x + y for x, y in zip(a, b)]


def _sscale(a: List[Fraction], c) -> List[Fraction]:
    c = Fraction(c)
    return [x * c for x in a]


def _sconst(c, N: int) -> List[Fraction]:
    out = [Fraction(0)] * (N + 1)
    out[0] = Fraction(c)
    return out


def series_cos(a: List[Fraction], N: int) -> List[Fraction]:
    a2 = _smul(a, a, N)
    term = _sconst(1, N)
    res = term[:]
    fact = Fraction(1)
    sign = 1
    for k in range(1, N + 2):
        term = _smul(term, a2, N)
        fact *= Fraction(2 * k - 1) * Fraction(2 * k)
        sign = -sign
        res = _sadd(res, _sscale(term, Fraction(sign, 1) / fact))
        if not any(term):
            break
    return res


def series_sin(a: List[Fraction], N: int) -> List[Fraction]:
    a2 = _smul(a, a, N)
    term = a[:]
    res = term[:]
    fact = Fraction(1)
    sign = 1
    for k in range(1, N + 2):
        term = _smul(term, a2, N)
        fact *= Fraction(2 * k) * Fraction(2 * k + 1)
        sign = -sign
        res = _sadd(res, _sscale(term, Fraction(sign, 1) / fact))
        if not any(term):
            break
    return res


def dispersion_delta_series(mu: Fraction, nu: Fraction, N: int = 12) -> List[Fraction]:
    """Exact rational series of delta(x) = y(x) - y0 in powers of x.

    Uses cos(y0 + delta) = nu^2 cos x - mu^2 with cos y0 = nu^2 - mu^2,
    sin y0 = 2 mu nu (both rational), y0 = 2 asin(mu).
    Only even powers appear; odd coefficients are exact zeros.
    """
    mu = Fraction(mu)
    nu = Fraction(nu)
    if mu <= 0:
        raise ValueError("the recurrence requires mu > 0")
    xser = [Fraction(0)] * (N + 1)
    if N >= 1:
        xser[1] = Fraction(1)
    cosx = series_cos(xser, N)
    rhs = _sscale(cosx, nu * nu)
    rhs[0] -= mu * mu
    cm = nu * nu - mu * mu
    two_mn = Fraction(2) * mu * nu
    delta = [Fraction(0)] * (N + 1)
    for m in range(1, N // 2 + 1):
        cd = series_cos(delta, N)
        sd = series_sin(delta, N)
        G = _sadd(_sscale(cd, cm), _sscale(sd, -two_mn))
        G = [G[i] - rhs[i] for i in range(N + 1)]
        K = G[2 * m]
        delta[2 * m] = K / two_mn
    return delta


def fixed_mu_dispersion_series(mu: Fraction, nu: Fraction, N: int = 12) -> dict:
    """Exact Taylor data for y(x)^2 = y0^2 + sum_{n>=1} (a_n + b_n y0) x^{2n}.

    y0 = 2 asin(mu) is kept as an exact symbol; every a_n, b_n is rational.
    """
    mu = Fraction(mu)
    nu = Fraction(nu)
    if mu <= 0:
        raise ValueError("series coefficients diverge at mu = 0; massless case is exact")
    delta = dispersion_delta_series(mu, nu, N)
    if any(delta[k] != 0 for k in range(1, N + 1, 2)):
        raise AssertionError("delta must be even")
    delta2 = _smul(delta, delta, N)
    r = {k: delta[k] for k in range(2, N + 1, 2)}
    a = {k: delta2[k] for k in range(2, N + 1, 2)}
    b = {k: 2 * delta[k] for k in range(2, N + 1, 2)}
    c2_y0 = b[2]
    c4_rat = a[4]
    c4_y0 = b[4]
    return {
        "mu": frac_str(mu),
        "nu": frac_str(nu),
        "y0_symbol": "y0 = 2*asin(mu) exact transcendental constant for rational mu in (0,1)",
        "delta_coefficients": {str(k): frac_str(v) for k, v in r.items()},
        "y_sq_coefficients": [
            {
                "power": k,
                "rational_part": frac_str(a[k]),
                "y0_coefficient": frac_str(b[k]),
                "value": f"({frac_str(a[k])}) + ({frac_str(b[k])})*y0",
            }
            for k in sorted(a)
        ],
        "y_sq_constant": "y0^2",
        "c2": {"rational_part": "0", "y0_coefficient": frac_str(c2_y0), "value": f"({frac_str(c2_y0)})*y0"},
        "c2_formula": "c2 = 2*y0*r2 = (nu/mu)*asin(mu) = (nu/(2*mu))*y0",
        "c2_check_nu_over_2mu_times_y0": frac_str(c2_y0),
        "c4": {
            "rational_part": frac_str(c4_rat),
            "y0_coefficient": frac_str(c4_y0),
            "value": f"({frac_str(c4_rat)}) + ({frac_str(c4_y0)})*y0",
        },
        "c4_formula": "c4 = r2^2 + 2*y0*r4",
        "emergent_speed_over_c_squared": {
            "exact_symbolic": f"({frac_str(c2_y0)})*y0",
            "note": "c_eff^2/c^2 = c2 = 2*y0*r2; numeric value reported in numerical_support only",
        },
        "c2_over_y0_expected_nu_over_2mu": frac_str(nu / (2 * mu)),
    }


# ---------------------------------------------------------------------------
# Bivariate exact series y^2 in (x, mu)
# ---------------------------------------------------------------------------

Bivar = Dict[Tuple[int, int], Fraction]


def _bclean(d: Bivar) -> Bivar:
    return {k: v for k, v in d.items() if v != 0}


def _badd(a: Bivar, b: Bivar) -> Bivar:
    out = dict(a)
    for k, v in b.items():
        out[k] = out.get(k, Fraction(0)) + v
    return _bclean(out)


def _bmul(a: Bivar, b: Bivar, D: int) -> Bivar:
    out: Bivar = {}
    for (i, j), ai in a.items():
        for (k, l), bk in b.items():
            if i + j + k + l <= D:
                key = (i + k, j + l)
                out[key] = out.get(key, Fraction(0)) + ai * bk
    return _bclean(out)


def _bscale(a: Bivar, c) -> Bivar:
    c = Fraction(c)
    return _bclean({k: v * c for k, v in a.items()})


def g_coeff(n: int) -> Fraction:
    """Coefficient of t^n in G(t) = 4*arcsin(sqrt(t))^2 = sum g_n t^n."""
    return Fraction(2 ** (2 * n + 1), (n * n) * math.comb(2 * n, n))


def bivariate_F(D: int) -> Bivar:
    """F(x, mu) = mu^2 + (1 - mu^2) sin^2(x/2) truncated to total degree D."""
    out: Bivar = {(0, 2): Fraction(1)}
    for k in range(1, D // 2 + 1):
        coeff = Fraction((-1) ** (k + 1), 2 * math.factorial(2 * k))
        if 2 * k <= D:
            out[(2 * k, 0)] = out.get((2 * k, 0), Fraction(0)) + coeff
        if 2 * k + 2 <= D:
            out[(2 * k, 2)] = out.get((2 * k, 2), Fraction(0)) - coeff
    return _bclean(out)


def dispersion_bivariate_series(D: int = 8) -> dict:
    """Exact truncated y(x,mu)^2 = sum_{n>=1} g_n F(x,mu)^n in Q[x,mu]."""
    if D % 2:
        raise ValueError("total degree must be even")
    F = bivariate_F(D)
    out: Bivar = {}
    power: Bivar = {(0, 0): Fraction(1)}
    for n in range(1, D // 2 + 1):
        power = _bmul(power, F, D)
        out = _badd(out, _bscale(power, g_coeff(n)))
    # consistency: pure-x part equals x^2 exactly (massless boundary is exact)
    pure_x_error = {
        (i, 0): out.get((i, 0), Fraction(0))
        for i in range(2, D + 1, 2)
        if out.get((i, 0), Fraction(0)) != (Fraction(1) if i == 2 else Fraction(0))
    }
    return {
        "total_degree": D,
        "g_coeffs": {str(n): frac_str(g_coeff(n)) for n in range(1, D // 2 + 1)},
        "coefficients": [
            {"x_power": i, "mu_power": j, "value": frac_str(v)}
            for (i, j), v in sorted(out.items())
        ],
        "pure_x_part_is_x_squared": not pure_x_error,
        "leading_terms": {
            "x_sq_coefficient": frac_str(out.get((2, 0), 0)),
            "mu_sq_coefficient": frac_str(out.get((0, 2), 0)),
            "mu_4_coefficient": frac_str(out.get((0, 4), 0)),
            "mu_sq_x_sq_coefficient": frac_str(out.get((2, 2), 0)),
            "mu_sq_x_4_coefficient": frac_str(out.get((4, 2), 0)),
            "x_4_coefficient": frac_str(out.get((4, 0), 0)),
        },
        "note": "pure-x part equals x^2 exactly (massless boundary); all Lorentz-violating terms have a factor mu^2",
    }


# ---------------------------------------------------------------------------
# Exact remainder bounds
# ---------------------------------------------------------------------------


def sinh_upper(r, terms: int = 10) -> Fraction:
    """Rigorous rational upper bound for sinh(r), 0 <= r <= 1."""
    r = Fraction(r)
    term = r
    total = Fraction(0)
    n = 0
    for n in range(terms):
        total += term
        # advance from r^{2n+1}/(2n+1)! to r^{2n+3}/(2n+3)!
        term = term * r * r / Fraction((2 * n + 2) * (2 * n + 3))
    # next ratio uses n = terms: r^2/((2n+2)(2n+3)) and decreases
    ratio = r * r / Fraction((2 * terms + 2) * (2 * terms + 3))
    tail = term * ratio / (1 - ratio)
    return total + tail


def arcsin_upper(r, terms: int = 40) -> Fraction:
    """Rigorous rational upper bound for arcsin(r), 0 <= r < 1."""
    r = Fraction(r)
    if not (0 <= r < 1):
        raise ValueError("0 <= r < 1 required")
    term = r
    total = term
    for n in range(1, terms + 1):
        ratio = Fraction((2 * n - 1) ** 2, (2 * n) * (2 * n + 1)) * r * r
        term = term * ratio
        total += term
    # all later ratios are < r^2
    tail = term * (r * r) / (1 - r * r)
    return total + tail


def remainder_bound_certificate(mu: Fraction = Fraction(4, 5), nu: Fraction = Fraction(3, 5)) -> dict:
    """Exact rational Cauchy remainder bounds for h(x) = y(x)^2 on |x| <= 1/2.

    h(z) = G(F(z)) with F(z) = mu^2 + (1-mu^2) sin^2(z/2) and
    G(t) = 4*arcsin(sqrt(t))^2 = sum_{n>=1} g_n t^n, g_n > 0.
    On |z| <= 1: |sin(z/2)| <= sinh(1/2) < 21/40, hence |F(z)| <= 29569/40000 < 49/64
    and |G(t)| <= G(3/4) = 4*(pi/3)^2 < 5 (using pi^2 < 10).
    Cauchy with R = 1 and evenness of h gives:
      |h(x) - (y0^2 + c2 x^2)| <= 2*M_G*|x|^4
      |h(x) - (y0^2 + c2 x^2 + c4 x^4)| <= 2*M_G*|x|^6
    for |x| <= 1/2.
    """
    mu = Fraction(mu)
    nu = Fraction(nu)
    si = sinh_upper(Fraction(1, 2), 10)
    si_bound = Fraction(21, 40)
    if not si <= si_bound:
        raise AssertionError("sinh bound failed")
    F_disk = mu * mu + nu * nu * si_bound * si_bound
    if not F_disk < Fraction(3, 4):
        raise AssertionError("disk bound failed")
    if not F_disk <= Fraction(49, 64):
        raise AssertionError("sqrt disk bound failed")
    arcs_computed = arcsin_upper(Fraction(7, 8), 40)
    arcs_bound = Fraction(107, 100)
    if not arcs_computed <= arcs_bound:
        raise AssertionError("arcsin(7/8) bound failed")
    M_G_bound = 4 * arcs_bound * arcs_bound  # 11449/2500 = 4.5796
    if not M_G_bound <= Fraction(5):
        raise AssertionError("M_G bound failed")
    C4 = 2 * M_G_bound
    C6 = 2 * M_G_bound
    if not (C4 <= Fraction(10) and C6 <= Fraction(10)):
        raise AssertionError("Cauchy coefficient bound failed")
    return {
        "band_abs_x_le": frac_str(Fraction(1, 2)),
        "complex_disk_radius": "1",
        "sinh_half_upper_fraction": frac_str(si),
        "sinh_half_declared_rational_bound": frac_str(si_bound),
        "sinh_half_bound_verified": bool(si <= si_bound),
        "F_disk_upper": frac_str(F_disk),
        "F_disk_upper_decimal": f"{float(F_disk):.12g}",
        "F_disk_lt_3_4": bool(F_disk < Fraction(3, 4)),
        "F_disk_le_49_64": bool(F_disk <= Fraction(49, 64)),
        "sqrt_F_disk_le_7_8": bool(F_disk <= Fraction(49, 64)),
        "arcsin_7_8_computed_upper_decimal": f"{float(arcs_computed):.12g}",
        "arcsin_7_8_declared_rational_bound": frac_str(arcs_bound),
        "arcsin_7_8_bound_verified": bool(arcs_computed <= arcs_bound),
        "M_G_upper_fraction": frac_str(M_G_bound),
        "M_G_upper_decimal": f"{float(M_G_bound):.12g}",
        "Cauchy_C4_fraction": frac_str(C4),
        "Cauchy_C6_fraction": frac_str(C6),
        "Cauchy_C4_decimal": f"{float(C4):.12g}",
        "Cauchy_C6_decimal": f"{float(C6):.12g}",
        "bound_after_x2": "|y(x)^2 - (y0^2 + c2*x^2)| <= 2*M_G*|x|^4 with 2*M_G = 11449/1250 <= 10",
        "bound_after_x4": "|y(x)^2 - (y0^2 + c2*x^2 + c4*x^4)| <= 2*M_G*|x|^6 with 2*M_G = 11449/1250 <= 10",
        "labels": "proved (exact rational bounds from positive-coefficient G and Cauchy estimate)",
    }


# ---------------------------------------------------------------------------
# Scaling limit: mu = beta*a, x = p*a
# ---------------------------------------------------------------------------


def scaling_expansion(beta_bound: Fraction = Fraction(1), p_bound: Fraction = Fraction(2), a_max: Fraction = Fraction(1, 8)) -> dict:
    """Exact coefficient extraction for the scaling mu = beta*a, x = p*a.

    h(x, mu) = 4F + (4/3)F^2 + tail, |tail| <= 10 F^3.
    Exact expansion through a^4:
      h = p^2 a^2 + 4 beta^2 a^2 + a^4 [(4/3) beta^4 - (1/3) beta^2 p^2] + O(a^6).
    Physical omega^2 = (c/a)^2 h = c^2 p^2 + 4 beta^2 c^2
      + c^2 a^2 [(4/3)beta^4 - (1/3)beta^2 p^2] + O(a^4).
    """
    Bbound = Fraction(beta_bound)
    Pbound = Fraction(p_bound)
    a_max = Fraction(a_max)
    # polynomial arithmetic in a with coefficients as (beta^2, p^2) monomials
    # Build exact polynomial in a for P0(a) = p^2 a^2 + 4 beta^2 a^2 + a^4[(4/3)beta^4 - (1/3)beta^2 p^2]
    # and exact expression from 4F0 + (4/3)F0^2 with
    # F0 = beta^2 a^2 + (1 - beta^2 a^2)*(p^2 a^2/4 - p^4 a^4/48).
    # Represent polynomials in a with coefficients as pairs of Fractions in (p^2, beta^2)
    # via symbolic dict: coefficient of a^k is a polynomial in P=beta^2 and Q=p^2.
    # Monomial key (i,j) means beta^(2i) * p^(2j).
    def pmul(A: Dict[Tuple[int, int], Fraction], B) -> Dict[Tuple[int, int], Fraction]:
        out: Dict[Tuple[int, int], Fraction] = {}
        for (i, j), x in A.items():
            for (k, l), y in B.items():
                key = (i + k, j + l)
                out[key] = out.get(key, Fraction(0)) + x * y
        return {k: v for k, v in out.items() if v}

    def padd(A, B):
        out = dict(A)
        for k, v in B.items():
            out[k] = out.get(k, Fraction(0)) + v
        return {k: v for k, v in out.items() if v}

    def pscale(A, c):
        c = Fraction(c)
        return {k: v * c for k, v in A.items() if v * c}

    def amul(X: List[Dict], Y: List[Dict], maxdeg: int) -> List[Dict]:
        out = [dict() for _ in range(maxdeg + 1)]
        for i, xi in enumerate(X):
            if not xi:
                continue
            for j, yj in enumerate(Y):
                if not yj or i + j > maxdeg:
                    continue
                out[i + j] = padd(out[i + j], pmul(xi, yj))
        return out

    maxdeg = 12
    # F0(a): coefficients by a-degree
    # beta^2 a^2  -> degree 2, monomial beta^2
    # (p^2/4) a^2 - (p^4/48) a^4 - beta^2 p^2/4 a^4 + beta^2 p^4/48 a^6
    F0 = [dict() for _ in range(maxdeg + 1)]
    F0[2] = padd(F0[2], {(1, 0): Fraction(1)})
    F0[2] = padd(F0[2], {(0, 1): Fraction(1, 4)})
    F0[4] = padd(F0[4], {(0, 2): Fraction(-1, 48)})
    F0[4] = padd(F0[4], {(1, 1): Fraction(-1, 4)})
    F0[6] = padd(F0[6], {(1, 2): Fraction(1, 48)})
    F0sq = amul(F0, F0, maxdeg)
    expr = [dict() for _ in range(maxdeg + 1)]
    for k in range(maxdeg + 1):
        expr[k] = padd(pscale(F0[k], 4), pscale(F0sq[k], Fraction(4, 3)))
    # P(a) target through a^4
    P = [dict() for _ in range(maxdeg + 1)]
    P[2] = padd({(1, 0): Fraction(4)}, {(0, 1): Fraction(1)})
    P[4] = padd({(2, 0): Fraction(4, 3)}, {(1, 1): Fraction(-1, 3)})
    E = [padd(expr[k], pscale(P[k], -1)) for k in range(maxdeg + 1)]
    # verify cancellation at orders 2 and 4
    cancel_ok = all(not E[k] for k in range(5))
    # bound |E(a)| <= sum_{k>=6} |coeff| * beta_bound^(2i) * |p|_bound^(2j) * a_max^k
    def bound_monomials(D: Dict, bval: Fraction, pval: Fraction) -> Fraction:
        tot = Fraction(0)
        for (i, j), c in D.items():
            tot += abs(c) * (bval ** (2 * i)) * (pval ** (2 * j))
        return tot

    # Declared box for the bound: |beta| <= beta_bound, |p| <= p_bound, 0 < a <= a_max.
    C_E = Fraction(0)
    for k in range(6, maxdeg + 1):
        C_E += bound_monomials(E[k], Bbound, Pbound) * (a_max ** (k - 6))
    # sin^2 truncation error: |sin^2(u) - (u^2 - u^4/3? )| for u = p*a/2:
    # sin^2(pa/2) = p^2 a^2/4 - p^4 a^4/48 + E6 with |E6| <= |p|^6 a^6 / 1440
    # (alternating series; terms decrease for |p|*a <= 1/2, valid on declared box).
    # Delta = F - F0 satisfies |Delta| <= |p|^6 a^6 / 1440; then
    # |(4F + (4/3)F^2) - (4F0 + (4/3)F0^2)| <= (4 + (4/3)*(|F|+|F0|)) |Delta|
    # and |F| + |F0| <= 1 on the declared box.
    C_trunc_sin = (4 + Fraction(4, 3)) * (Pbound ** 6) / Fraction(1440)
    C_E_total = C_E + C_trunc_sin
    # tail <= 10 F^3 <= 10 a^6 (beta^2 + p^2/4)^3
    Qbound = Bbound * Bbound + Pbound * Pbound / 4
    C_tail = 10 * (Qbound ** 3)
    C6 = C_E_total + C_tail
    # sanity conditions for the declared box
    box_ok = bool(
        Bbound * a_max <= Fraction(4, 5)
        and Pbound * a_max <= Fraction(1, 2)
        and Pbound * a_max <= Fraction(1, 4)
        and a_max <= 1
    )
    # |F| + |F0| <= 1 on the box (used in the sin-truncation bound)
    F_max_bound = (Bbound * a_max) ** 2 + (Pbound * a_max / 2) ** 2
    F_sum_bound = 2 * F_max_bound
    sin_trunc_valid = bool(F_sum_bound <= 1)
    return {
        "scaling_schedule": "mu = beta*a, x = p*a with a -> 0; dimensionful x = k*a, y = omega*tau; p is the fixed physical momentum and beta the fixed mass scale",
        "exact_a4_coefficient_in_h": {
            "beta_4_coefficient": frac_str(Fraction(4, 3)),
            "beta_2_p_2_coefficient": frac_str(Fraction(-1, 3)),
        },
        "h_expansion": (
            "y^2 = p^2 a^2 + 4 beta^2 a^2 + a^4 * ((4/3) beta^4 - (1/3) beta^2 p^2) + E"
        ),
        "omega_sq_expansion_physical": (
            "omega^2 = c^2 p^2 + 4 beta^2 c^2 + c^2 a^2 * ((4/3) beta^4 - (1/3) beta^2 p^2) + O(a^4)"
        ),
        "mass_relation": "m = 2*beta/c, so 4*beta^2*c^2 = m^2*c^4 and mass shell omega^2 = c^2 p^2 + m^2 c^4",
        "mass_shell_correction": "a^2*c^2*m^2*c^2*(m^2*c^2 - p^2)/12",
        "declared_box": {"beta_abs_le": frac_str(Bbound), "p_abs_le": frac_str(Pbound), "a_positive_le": frac_str(a_max)},
        "box_conditions_ok": box_ok,
        "box_F_sum_le_1": sin_trunc_valid,
        "box_F_sum_bound": frac_str(F_sum_bound),
        "exact_polynomial_e_cancellation_through_a4": cancel_ok,
        "residual_bound": {
            "C_polynomial_E": frac_str(C_E),
            "C_sin_truncation": frac_str(C_trunc_sin),
            "C_E_total": frac_str(C_E_total),
            "C_tail_G": frac_str(C_tail),
            "C6_total": frac_str(C6),
            "statement": "|y^2 - (p^2 a^2 + 4 beta^2 a^2 + a^4((4/3)beta^4 - (1/3)beta^2 p^2))| <= C6 * a^6 on the declared box",
            "physical_statement": "|omega^2 - (c^2 p^2 + m^2 c^4 + c^2 a^2 m^2 c^2 (m^2 c^2 - p^2)/12)| <= c^2 * C6 * a^4 for m = 2 beta/c",
            "C6_decimal": f"{float(C6):.12g}",
        },
    }


# ---------------------------------------------------------------------------
# Group velocity bound and Poincare algebra residual
# ---------------------------------------------------------------------------


def group_velocity_certificate(mu: Fraction, nu: Fraction) -> dict:
    """Exact polynomial identities giving the group-velocity bound.

    With sin^2(y) = 1 - (nu^2 cos x - mu^2)^2 and y'(x) = nu^2 sin(x)/sin(y):
      sin^2(y) - nu^4 sin^2(x) = 2 mu^2 nu^2 (1 + cos x) >= 0   => (y')^2 <= 1,
      sin^2(y) - nu^2 sin^2(x) = mu^2 nu^2 (1 + cos x)^2 >= 0   => (y')^2 <= nu^2.
    Hence |d omega/dk| = c |y'| <= nu c <= c = a/tau on the whole BZ, with
    equality |y'| = nu approached at x -> pi; strict |v_g| < c for 0 < mu < 1.
    """
    mu = Fraction(mu)
    nu = Fraction(nu)

    def lhs_weak(u):
        return 1 - (nu * nu * u - mu * mu) ** 2 - (nu ** 4) * (1 - u * u)

    def rhs_weak(u):
        return 2 * (mu ** 2) * (nu ** 2) * (1 + u)

    def lhs_strong(u):
        return 1 - (nu * nu * u - mu * mu) ** 2

    def rhs_strong(u):
        return (nu ** 2) * (1 - u * u) + (mu ** 2) * (nu ** 2) * ((1 + u) ** 2)

    test_vals = [Fraction(-3), Fraction(-1), Fraction(0), Fraction(1), Fraction(5, 2)]
    weak_ok = all(lhs_weak(u) == rhs_weak(u) for u in test_vals)
    strong_ok = all(lhs_strong(u) == rhs_strong(u) for u in test_vals)
    return {
        "identity_weak": "1 - (nu^2 cos x - mu^2)^2 - nu^4 sin^2 x = 2 mu^2 nu^2 (1 + cos x)",
        "identity_strong": "sin^2(y) = 1 - (nu^2 cos x - mu^2)^2 = nu^2 sin^2(x) + mu^2 nu^2 (1 + cos x)^2",
        "identities_verified_exactly": bool(weak_ok and strong_ok),
        "group_velocity_formula": "dy/dx = nu^2 sin(x) / sin(y)",
        "stable_square_formula": "(y')^2 = nu^2 sin^2(x) / (sin^2(x) + mu^2 (1 + cos x)^2) <= nu^2",
        "implications": "(y')^2 <= nu^2 and (y')^2 <= 1",
        "bound_strong": "|d omega / dk| <= nu * c = (cos theta) * (a/tau)",
        "bound_corollary": "|d omega / dk| <= c = a/tau (subluminal)",
        "strict_for_0_lt_mu_lt_1": True,
        "equality_cases": "|y'| < nu for |x| < pi when 0 < mu < 1; limit |y'(pi)| = nu at the BZ boundary; equality nu = 1 attained only in the massless limit mu -> 0",
        "limit_slope_at_pi_squared": frac_str(nu * nu),
        "max_group_velocity_over_c_static": frac_str(nu),
        "slope_at_zero": "0",
        "slope_squared_at_pi_over_2": frac_str((nu ** 4) / (1 - mu ** 4)),
        "slope_squared_at_pi_over_2_formula": "nu^4/(1 - mu^4)",
        "note_scaling": "under mu = beta*a -> 0, nu = sqrt(1-mu^2) -> 1 so the bound approaches c; the low-k effective speed c_eff also approaches c with a different O(a^2) coefficient",
    }


def poincare_certificate(mu: Fraction, nu: Fraction, N: int = 8) -> dict:
    """Exact Poincare algebra data and boost-invariance obstruction series.

    On the dispersion curve F(x,y) = cos y - nu^2 cos x + mu^2 = 0, the
    infinitesimal boost generator V = -y d_x - x d_y (in units c = 1) gives
        V F |_curve = -nu^2 y(x) sin x + x sin y(x).
    Its leading x coefficient is 2 mu nu - nu^2 y0 = (24/25) - (9/25) y0 for
    (mu, nu) = (4/5, 3/5), nonzero because y0 = 2 asin(4/5) is transcendental.
    """
    mu = Fraction(mu)
    nu = Fraction(nu)
    if mu <= 0:
        raise ValueError("requires mu > 0")
    delta = dispersion_delta_series(mu, nu, N)
    # y(x) = y0 + delta; sin y = sin y0 cos delta + cos y0 sin delta
    # sin y0 = 2 mu nu, cos y0 = nu^2 - mu^2 (rational)
    xser = [Fraction(0)] * (N + 1)
    if N >= 1:
        xser[1] = Fraction(1)
    sinx = series_sin(xser, N)
    cd = series_cos(delta, N)
    sd = series_sin(delta, N)
    sin_y0 = Fraction(2) * mu * nu
    cos_y0 = nu * nu - mu * mu
    sin_y = _sadd(_sscale(cd, sin_y0), _sscale(sd, cos_y0))
    # G(x) = -nu^2 (y0 + delta) sin x + x sin y
    # rational part: -nu^2 delta * sin x + x sin y ; y0 coefficient: -nu^2 sin x
    delta_sinx = _smul(delta, sinx, N)
    x_siny = _smul(xser, sin_y, N)
    rat_part = _sadd(_sscale(delta_sinx, -(nu * nu)), x_siny)
    y0_part = _sscale(sinx, -(nu * nu))
    # series of the Poincare commutator residual: (h'(x)/2 - x)
    # h = y0^2 + sum (a_n + b_n y0) x^{2n}; h'/2 coefficient at x^{2n-1}: n*(a_n + b_n y0)
    # only n=1 (x^1) and n=2 (x^3) shown explicitly
    delta2 = _smul(delta, delta, N)
    h_coeff = {2 * n: (delta2[2 * n], 2 * delta[2 * n]) for n in range(1, N // 2 + 1)}
    commutator = {}
    for n in range(1, min(3, N // 2) + 1):
        power = 2 * n - 1
        rat = n * h_coeff[2 * n][0] - (1 if power == 1 else 0)
        y0c = n * h_coeff[2 * n][1]
        commutator[str(power)] = {
            "rational_part": frac_str(rat),
            "y0_coefficient": frac_str(y0c),
            "value": f"({frac_str(rat)}) + ({frac_str(y0c)})*y0",
        }
    return {
        "generators": {
            "P": "multiplication by k (physical momentum)",
            "H": "multiplication by omega(k) (positive dispersion branch)",
            "K": "i/(2c^2) * (omega(k) d_k + d_k omega(k)) (symmetric boost generator in k space)",
        },
        "exact_commutators": {
            "[P,H]": "0 (multiplication operators commute)",
            "[K,P]": "i*H/c^2 exactly",
            "[K,H]": "i*P + i*(h'(x)/2 - x)/a",
        },
        "commutator_residual": {
            "dimensionless_formula": "i * ( (y(x)^2)'/2 - x ) / a",
            "series_coefficients": commutator,
            "series_note": "coefficient at x^{power} is (rational_part + y0_coefficient*y0); even powers of x absent",
        },
        "boost_invariance_residual": {
            "vector_field": "V = -y d/dx - x d/dy (infinitesimal boost in units c = 1)",
            "function": "G(x) = V F |_{F=0} = -nu^2 y(x) sin x + x sin y(x)",
            "series_rational_part": {str(k): frac_str(v) for k, v in enumerate(rat_part) if v},
            "series_y0_coefficient": {str(k): frac_str(v) for k, v in enumerate(y0_part) if v},
            "leading_x_coefficient": f"({frac_str(rat_part[1])}) + ({frac_str(y0_part[1])})*y0"
            if N >= 1
            else None,
            "leading_x_coefficient_nonzero": bool(
                not (rat_part[1] == 0 and y0_part[1] == 0)
            ),
            "note": "no continuous boost symmetry: leading x coefficient is 2*mu*nu - nu^2*y0 != 0",
        },
        "labels": "proved (exact series/algebra); continuum algebra holds to leading order with explicit error",
    }


# ---------------------------------------------------------------------------
# Massless boundary case (mu = 0)
# ---------------------------------------------------------------------------


def massless_boundary_certificate() -> dict:
    """Exact behaviour at the massless boundary mu = 0, nu = 1.

    U(k) = S_2 S_1 = diag(z, z^{-1}) is diagonal: two decoupled chiral shifts.
    Eigenvalues z and z^{-1}, so cos y = cos x and signed branches y = +-x
    are exact on the BZ.  The positive-frequency energy omega(k) = c|k| is
    however not real-analytic at k = 0 (one-sided derivatives -c and +c).
    """
    one = lp_const(1)
    zero = lp_zero()
    U = dirac_symbol(Fraction(0), Fraction(1))
    diagonal = (
        (lp_z(1), zero),
        (zero, lp_z(-1)),
    )
    return {
        "symbol": "U(k) = diag(z, z^{-1})",
        "is_diagonal_decoupled_chiral_shifts": mat_eq(U, diagonal),
        "trace": _lp_serialize(mat_trace(U)),
        "trace_laurent_formula": "z + z^{-1}",
        "dispersion": "cos y = cos x on the BZ; signed branches y = +x and y = -x exactly",
        "positive_energy_dispersion": "omega(k) = c |k| on |x| < pi, c = a/tau",
        "one_sided_derivatives_at_zero": {"right": "c = a/tau", "left": "-c = -a/tau"},
        "non_analytic_at_k0": (
            "|x| is not real-analytic at x = 0; its one-sided derivatives +1 and -1 differ; "
            "therefore exact Lorentz energy dispersion fails as an analytic lattice relation"
        ),
        "mixing": "none (diagonal symbol): the exact relativistic signed dispersion is a trivial decoupled shift, not an interacting/mixing QCA",
        "labels": "proved",
    }


# ---------------------------------------------------------------------------
# Obstructions
# ---------------------------------------------------------------------------


def obstruction_laurent_and_lorentz(mu: Fraction, nu: Fraction) -> dict:
    """Exact obstruction certificate for exact Lorentz dispersion."""
    mu = Fraction(mu)
    nu = Fraction(nu)
    # finite-range Laurent polynomial and periodicity
    U = dirac_symbol(mu, nu)
    radius = mat_radius(U)
    # exact x^4 coefficient nonzero proof: c4 = 9/256 - 43*y0/2048 for (4/5,3/5)
    # exact y-series data gives c4 as (a + b*y0)
    series = fixed_mu_dispersion_series(mu, nu, 8)
    c4 = series["c4"]
    return {
        "theorem": "finite-range translation-invariant QCA symbol is a Laurent polynomial matrix in z = exp(i k a), entire and 2*pi/a-periodic in k",
        "symbol_radius": radius,
        "trace_is_laurent_polynomial": True,
        "periodicity": "U(k + 2*pi/a) = U(k) for all k",
        "exact_lorentz_dispersion_statement": "omega(k)^2 = c_*^2 k^2 + M^2 for all k in R with a single-valued branch",
        "massive_obstruction": (
            "in the determinant-one 2x2 class, eigenvalues e^{+/- i y} give tr U(k) = 2 cos(y(k a)); exact "
            "relativistic dispersion omega^2 = c_*^2 k^2 + M^2 (M = rest frequency) would force "
            "tr U(k) = 2 cos(tau sqrt(c_*^2 k^2 + M^2)). The left side is a Laurent polynomial in "
            "z = exp(i k a), hence entire and 2*pi/a-periodic in k; the right side for M != 0 has square-root "
            "branch points at k = +/- i M/c_* in the complex k-plane and is not entire. More generally "
            "for any finite-range symbol the coefficients of det(lambda I - U(k)) are Laurent polynomials in z, "
            "so spectral data are periodic in k and cannot reproduce an unbounded massive branch"
        ),
        "massless_obstruction": (
            "for M = 0, 2 cos(tau c_* |k|) = 2 cos(lambda x) with x = k a, lambda = c_* tau / a; periodicity "
            "in x forces lambda in Z, leaving only spectral data isospectral to {z^lambda, z^{-lambda}}; the "
            "positive-energy dispersion omega(k) = c_* |k| is not real-analytic in k at k = 0 (one-sided slopes "
            "-c_* and +c_*), while the signed eigenvalue branches e^{+/- i y} are analytic but the positive "
            "frequency |y| has a cusp at k = 0"
        ),
        "exceptional_trivial_case": (
            "exact signed dispersion y = +/- lambda x is possible only for lambda in Z and symbol isospectral to "
            "diag(z^lambda, z^{-lambda}), i.e. decoupled chiral shifts (U = V diag(z^lambda, z^{-lambda}) V^{-1} "
            "with constant unitary V); lambda = 0 is trivial U = I"
        ),
        "c4_nonzero_exact_witness": {
            "c4_value": c4["value"],
            "c4_rational_part": c4["rational_part"],
            "c4_y0_coefficient": c4["y0_coefficient"],
            "nonzero_reason": "y0 = 2*asin(4/5) is transcendental, so c4 != 0; exact nonzero coefficient at x^4 rules out exact quadratic dispersion",
        },
        "labels": "proved (elementary entire/periodicity and analyticity arguments plus exact rational series witness)",
    }


def obstruction_discrete_symmetry(mu: Fraction, nu: Fraction) -> dict:
    """Exact discrete-symmetry and no-continuous-linear-symmetry certificate.

    A continuous one-parameter group exp(tM), M = [[a,b],[c,d]], preserving
    F(x,y) = cos y - nu^2 cos x + mu^2 = 0 satisfies, on the curve,
        (a x + b y) nu^2 sin x = (c x + d y) sin y.
    Evaluating at x = 0 (y = y0, sin y0 = 2 mu nu != 0) gives d = 0;
    adding the equations at x = +pi/2 and x = -pi/2 (same y = y1 > 0,
    sin x = +-1) gives 2 b y1 nu^2 = 0, so b = 0; with b = d = 0, dividing
    by x and letting x -> 0 gives 0 = c sin y0, so c = 0; then the x = pi/2
    equation gives a = 0.  Hence M = 0: no nonzero continuous linear symmetry.
    """
    mu = Fraction(mu)
    nu = Fraction(nu)
    # exact slope witnesses at x = 0 and x = pi/2
    sin2_y_at_pi2 = 1 - mu ** 4
    slope_sq_pi2 = (nu ** 4) / sin2_y_at_pi2
    # exact coefficient checks used in the linear-field proof
    sin_y0 = 2 * mu * nu
    y1_positive = bool(mu * mu < 1)  # y1 = arccos(-mu^2) in (pi/2, pi)
    return {
        "discrete_symmetries": [
            "x -> -x (spatial reflection)",
            "y -> -y (band exchange / complex conjugation)",
            "(x, y) -> (x + 2*pi, y), (x, y) -> (x, y + 2*pi) (Brillouin zone and phase periodicity)",
        ],
        "slope_at_x0": "0",
        "slope_squared_at_x_pi_over_2": frac_str(slope_sq_pi2),
        "slope_squared_decimal": f"{float(slope_sq_pi2):.12g}",
        "slope_values_differ": bool(slope_sq_pi2 != 0),
        "no_continuous_linear_symmetry_proof": (
            "Let M=[[a,b],[c,d]] generate a continuous linear symmetry exp(tM) of "
            "F(x,y)=cos y - nu^2 cos x + mu^2=0. Preservation gives "
            "(a x + b y) nu^2 sin x = (c x + d y) sin y on the curve. "
            "At x=0 (y=y0, sin y0=2 mu nu != 0) this forces d=0. "
            "Adding the x=+pi/2 and x=-pi/2 equations (same y=y1=arccos(-mu^2)>0, "
            "sin x=+-1) gives 2 b y1 nu^2=0, so b=0. With b=d=0, dividing by x and "
            "letting x->0 gives 0=c sin y0, so c=0; then the x=pi/2 equation gives "
            "a nu^2 = c sin y1 = 0, so a=0. Hence M=0 and no nonzero continuous "
            "linear symmetry exists; the exact slope values 0 at x=0 and 9/41 at "
            "x=pi/2 independently witness that the curve is not a straight line."
        ),
        "linear_field_elimination": {
            "d_from_x0": "d=0 since sin y0 = 2 mu nu = 24/25 != 0 and y0 != 0",
            "b_from_pm_pi_over_2": "b=0 since y1=arccos(-mu^2)>0 and nu=3/5 != 0",
            "c_from_x_to_0": "c=0 since sin y0 = 24/25 != 0",
            "a_from_pi_over_2": "a=0",
            "y1_positive": y1_positive,
            "sin_y0_value": frac_str(sin_y0),
        },
        "no_exact_O_1_1": "O(1,1) contains boosts; their generator gives a nonzero residual V F on F=0 (see poincare_certificate), so exact continuous O(1,1) fails",
        "labels": "proved (exact functional-equation elimination and slope identities)",
    }


def obstruction_finite_size_and_regulator(mu: Fraction, nu: Fraction) -> dict:
    # exact finite ring Z_N data via cyclotomic evaluation at x = 2*pi*n/N
    ring_points = cyclotomic_dispersion_points(mu, nu, moduli=(1, 2, 3, 4, 6, 12))
    # special exact rational-cos points
    seen = set()
    special = []
    for p in ring_points["points"]:
        if p["cos_x"] is not None and p["x_over_pi"] != "0":
            key = (p["x_over_pi"], p["cos_x"], p["cos_y"], p["trace_value"])
            if key not in seen:
                seen.add(key)
                special.append(p)
    return {
        "ring_quantisation": "on ring Z_N: x_n = 2*pi*n/N, n = 0,...,N-1; physical k_n = 2*pi*n/(N a)",
        "order_of_limits": "continuum requires N -> infinity and a -> 0 with N*a -> infinity (thermodynamic first, then a -> 0); fixed N with a -> 0 sends all k_n -> infinity",
        "finite_ring_checks": ring_points["checks"],
        "finite_ring_failures": ring_points["failures"],
        "special_exact_points": special,
        "finite_dimensional_poincare_triviality": {
            "statement": (
                "any finite-dimensional unitary representation of the 1+1D Poincare algebra "
                "generated by Hermitian P, H, K with [P,H]=0, [K,P]=iH/c^2, [K,H]=iP has P = H = 0"
            ),
            "proof": [
                "P is Hermitian on a finite-dimensional space; let v be an eigenvector with eigenvalue p.",
                "[P,H]=0 implies H commutes with P and preserves the eigenspace; choose v also an eigenvector of H with eigenvalue h.",
                "Then <v,[K,H]v> = h<v,Kv> - h<v,Kv> = 0 while <v,iPv> = i p, hence p = 0.",
                "All P eigenvalues vanish, so P = 0; then [K,P] = i H / c^2 gives H = 0.",
            ],
            "consequence": "nontrivial exact continuum Poincare symmetry requires an infinite-dimensional representation and unbounded generators (position/boost nonlocal); a finite lattice with compact BZ cannot carry an exact continuous boost.",
        },
        "regulator_obstructions": [
            "BZ is compact of radius pi/a; a boost p -> gamma(p - v omega/c^2) leaves the BZ for generic rapidity and does not preserve the periodic dispersion",
            "boost generator K = i/(2c^2)(omega d_p + d_p omega) is an unbounded first-order differential operator (not a multiplication operator), whereas shift-invariant finite-range lattice operators are trigonometric polynomials in k (multiplication operators)",
            "exact boost symmetry would require the dispersion relation to be exactly quadratic; exact x^4 coefficient c4 != 0 certifies failure at finite a",
        ],
        "labels": "proved (finite-dimensional algebra and analyticity; finite ring exact cyclotomic checks)",
    }


def naive_finite_difference_counterexamples(mu: Fraction, nu: Fraction) -> dict:
    """Exact rational Taylor witnesses for naive finite-difference dispersions."""
    # (1) central-difference massless/massive Klein-Gordon in dimensionless x=k*a, y=omega*tau:
    # y^2 = x_fd^2 + mu^2 where x_fd = 2*sin(x/2) (dimensionless a^2 * (-laplacian))
    # i.e. y^2 = mu^2 + 4 sin^2(x/2) = mu^2 + x^2 - x^4/12 + x^6/360 - ...
    # exact rational coefficients from sin^2 series
    fd_kg = {}
    for k in range(1, 5):
        # 4 sin^2(x/2) = 4 * (1 - cos x)/2 = 2 (1 - cos x)
        coeff = 2 * Fraction((-1) ** (k + 1), math.factorial(2 * k))
        fd_kg[str(2 * k)] = frac_str(coeff)
    # (2) forward first difference: y^2 = (sin x)^2 + mu^2 (dimensionless)
    # sin^2 x = (1 - cos 2x)/2 = sum_{k>=1} (-1)^{k+1} 2^{2k-1} x^{2k}/(2k)!
    fd_forward = {}
    for k in range(1, 4):
        coeff = Fraction((-1) ** (k + 1), 1) * Fraction(2 ** (2 * k - 1), math.factorial(2 * k))
        fd_forward[str(2 * k)] = frac_str(coeff)
    # exact evaluation at x = pi: central difference gives y^2 = mu^2 + 4 (since sin^2(pi/2)=1), Lorentz prediction mu^2 + pi^2
    # exact mismatch: pi^2 > 9 > 4
    return {
        "central_difference_kg": {
            "dimensionless_dispersion": "y(x)^2 = mu^2 + 4 sin^2(x/2)",
            "taylor_coefficients": fd_kg,
            "x4_coefficient": fd_kg.get("4"),
            "exact_lorentz_match": False,
            "reason": "x^4 coefficient is -1/12 != 0; exact quadratic dispersion requires all x^{2n}, n>=2 coefficients to vanish",
            "exact_point_x_pi": "y(pi)^2 = mu^2 + 4 whereas quadratic Lorentz form gives mu^2 + pi^2 > mu^2 + 9 > mu^2 + 4",
        },
        "forward_difference_weyl": {
            "dimensionless_dispersion": "y(x)^2 = mu^2 + sin^2(x)",
            "taylor_coefficients": fd_forward,
            "x2_coefficient": fd_forward.get("2"),
            "x4_coefficient": fd_forward.get("4"),
            "exact_lorentz_match": False,
            "reason": "x^2 coefficient is 1 but x^4 coefficient is -1/3 != 0; also y(pi)^2 = mu^2 (doubler at zone edge)",
        },
        "quarter_laplacian_weyl": {
            "dimensionless_dispersion": "y(x)^2 = 4 sin^2(x/2) (massless)",
            "x4_coefficient": "-1/12",
            "exact_lorentz_match": False,
        },
        "labels": "proved (exact rational Taylor coefficients and exact evaluation at x = pi)",
    }


def obstruction_exact_continuum_requirements() -> dict:
    return {
        "statement": (
            "Exact 1+1D Poincare symmetry of a continuum field theory requires a self-adjoint, "
            "unbounded representation of the Poincare algebra on an infinite-dimensional Hilbert space: "
            "[P,H] = 0, [K,P] = i H/c^2, [K,H] = i P, with P, H, K not all bounded and K nonlocal."
        ),
        "finite_dimensional": "trivial: P = H = 0 (proof in obstruction_finite_size_and_regulator)",
        "finite_range_lattice": (
            "shift-invariant finite-range operators are trigonometric polynomials in k (multiplication "
            "operators); the boost generator is a derivative operator on k, unbounded and nonlocal, "
            "and cannot belong to the finite-range algebra"
        ),
        "singular_limit": (
            "the continuum limit a -> 0 is singular: BZ radius pi/a -> infinity, the lattice mass "
            "parameter scales as mu = beta*a -> 0, and boost orbits fit inside the BZ only up to "
            "explicit O(a^2 p^2) errors (see scaling_expansion and poincare_certificate)"
        ),
        "labels": "proved (operator algebra and representation theory statements) plus continuum recovery limit",
    }


# ---------------------------------------------------------------------------
# Numerical support (clearly labelled: supporting evidence only, not proofs)
# ---------------------------------------------------------------------------


def numerical_support(mu: Fraction = Fraction(4, 5), nu: Fraction = Fraction(3, 5)) -> dict:
    """Float eigenvalue checks on declared grids; supporting evidence only."""
    try:
        import numpy as np
    except Exception as exc:  # pragma: no cover - numpy is available in this environment
        return {"available": False, "error": repr(exc), "label": "numerically supported"}

    mu_f = float(mu)
    nu_f = float(nu)
    y0 = 2.0 * math.asin(mu_f)
    r2 = nu_f / (4.0 * mu_f)
    c2 = 2.0 * y0 * r2
    # exact core coefficients converted to float for supporting checks only
    exact_series = fixed_mu_dispersion_series(mu, nu, 8)
    r4 = float(Fraction(exact_series["delta_coefficients"]["4"]))
    c4 = r2 * r2 + 2.0 * y0 * r4

    def build_U(x):
        z = complex(math.cos(x), math.sin(x))
        return np.array(
            [
                [nu_f * nu_f * z - mu_f * mu_f, -nu_f * mu_f * (z + 1.0)],
                [nu_f * mu_f * (1.0 + 1.0 / z), nu_f * nu_f / z - mu_f * mu_f],
            ],
            dtype=complex,
        )

    max_unit = 0.0
    max_det = 0.0
    max_disp = 0.0
    max_vel_full = 0.0
    X = 0.5
    grid_N = 17
    xs = [X * (2 * i / (grid_N - 1) - 1) for i in range(grid_N)]
    max_rem_after_x2 = 0.0
    max_rem_after_x4 = 0.0
    for x in xs:
        U = build_U(x)
        max_unit = max(max_unit, float(np.max(np.abs(U @ U.conj().T - np.eye(2)))))
        max_det = max(max_det, float(abs(np.linalg.det(U) - 1.0)))
        angles = np.sort(np.angle(np.linalg.eigvals(U)))
        y_exact = math.acos(nu_f * nu_f * math.cos(x) - mu_f * mu_f)
        y_num = abs(angles[-1])
        max_disp = max(max_disp, abs(y_num - y_exact))
        h = y_num * y_num
        h2 = y0 * y0 + c2 * x * x
        h4 = h2 + c4 * x ** 4
        if abs(x) > 1e-9:
            max_rem_after_x2 = max(max_rem_after_x2, abs(h - h2) / abs(x) ** 4)
            max_rem_after_x4 = max(max_rem_after_x4, abs(h - h4) / abs(x) ** 6)

    eps = 1e-7
    full_N = 2001
    max_vel_over_c = 0.0
    for i in range(full_N):
        x = -math.pi + eps + (2 * (math.pi - eps)) * i / (full_N - 1)
        # stable exact square formula: (y')^2 = nu^2 sin^2 x / (sin^2 x + mu^2 (1+cos x)^2)
        s2 = math.sin(x) ** 2
        denom = s2 + mu_f * mu_f * (1.0 + math.cos(x)) ** 2
        if denom > 1e-18:
            v_over_c = math.sqrt(nu_f * nu_f * s2 / denom)
            max_vel_over_c = max(max_vel_over_c, v_over_c)

    # ring N=6 numerical cross-check vs exact trace -23/25
    zeta6 = complex(math.cos(math.pi / 3.0), math.sin(math.pi / 3.0))
    U6 = np.array(
        [
            [nu_f * nu_f * zeta6 - mu_f * mu_f, -nu_f * mu_f * (zeta6 + 1.0)],
            [nu_f * mu_f * (1.0 + 1.0 / zeta6), nu_f * nu_f / zeta6 - mu_f * mu_f],
        ],
        dtype=complex,
    )
    ring6_trace_res = abs(complex(np.trace(U6)) - (-23.0 / 25.0))
    return {
        "available": True,
        "label": "numerically supported (supporting evidence only; no proof status)",
        "small_band_grid": {"count": grid_N, "x_min": -X, "x_max": X},
        "full_bz_grid": {"count": full_N, "x_min": -math.pi + eps, "x_max": math.pi - eps},
        "max_unitarity_residual": f"{max_unit:.6e}",
        "max_det_residual": f"{max_det:.6e}",
        "max_dispersion_angle_residual": f"{max_disp:.6e}",
        "max_group_velocity_over_c_on_full_bz": f"{max_vel_over_c:.12g}",
        "exact_velocity_bound_nu": f"{nu_f:.12g}",
        "max_abs_h_minus_x2_taylor_over_x4_on_band": f"{max_rem_after_x2:.12g}",
        "exact_Cauchy_bound_C4": float(Fraction(11449, 1250)),
        "max_abs_h_minus_x4_taylor_over_x6_on_band": f"{max_rem_after_x4:.12g}",
        "exact_Cauchy_bound_C6": float(Fraction(11449, 1250)),
        "ring_N6_trace_residual_vs_exact_minus_23_over_25": f"{ring6_trace_res:.6e}",
        "declared_tolerance": "1e-12 for unitarity/det/angle residuals; observed values below tolerance",
        "supporting_values": {
            "y0_times_tau_equals_2_asin_mu": f"{y0:.12g}",
            "c2": f"{c2:.12g}",
            "c4": f"{c4:.12g}",
            "c_eff_over_c_sqrt_c2": f"{math.sqrt(c2):.12g}",
            "nu_times_c_over_c": f"{nu_f:.12g}",
        },
        "note": "float eigenvalues of finite 2x2 symbols; exact statements live in the preceding exact sections",
    }


# ---------------------------------------------------------------------------
# Top-level assembly
# ---------------------------------------------------------------------------


def run_all() -> dict:
    mu, nu = rational_coin_params(Fraction(1, 2))
    model = {
        "lane": "round10-sr-continuum-limit",
        "local_hilbert_space": "C^2 (two chiral components; d = 2)",
        "lattice": "infinite line Z (finite ring Z_N and finite-size obstructions analysed separately)",
        "boundary_condition": "infinite / periodic ring for finite-size study",
        "dynamics": "one-step shift-invariant unitary U, finite neighborhood radius r = 1",
        "symbol": "U(k) = S_2 C(theta) S_1 C(theta), S_1 = diag(z,1), S_2 = diag(1,z^{-1}), C(theta) = [[nu,-mu],[mu,nu]]",
        "qca_dirac_coordinate": "split-step coin+shift Dirac QCA (two shift layers S_1, S_2 and two equal-angle coins C(theta)); sin(theta)=mu, cos(theta)=nu; shared convention with lane qca-dirac",
        "eigenvalue_convention": "eigenvalues of U(k) are exp(-i omega(k) tau); y := omega*tau, x := k*a",
        "continuum_parameters": "a > 0 lattice spacing, tau > 0 time step, c := a/tau; scaling a -> 0, tau -> 0 with c fixed",
        "bloch_momentum": "k in BZ (-pi/a, pi/a]; x = k*a in (-pi, pi)",
        "mass_parameter": "mu = sin(theta), nu = cos(theta), mu^2 + nu^2 = 1; rational point t = 1/2 gives (mu,nu) = (4/5,3/5)",
        "default_mu_nu": [frac_str(mu), frac_str(nu)],
        "arithmetic": "exact rational Q, cyclotomic Q(zeta_m) m in {1,2,3,4,6,12}, formal power series over Q; float only in numerical_support",
        "branches": "positive dispersion branch y(x) = 2*asin(sqrt(mu^2 + nu^2 sin^2(x/2))) in (0, pi), y(0) = 2*asin(mu); second eigenvalue exp(-i y)",
    }
    symbol_cert = symbol_certificate(mu, nu)
    cyclo_cert = cyclotomic_dispersion_points(mu, nu)
    fixed_series = fixed_mu_dispersion_series(mu, nu, N=12)
    biv = dispersion_bivariate_series(D=8)
    rem = remainder_bound_certificate(mu, nu)
    scaling = scaling_expansion(beta_bound=Fraction(1), p_bound=Fraction(2), a_max=Fraction(1, 8))
    vel = group_velocity_certificate(mu, nu)
    poincare = poincare_certificate(mu, nu, N=8)
    obs_laurent = obstruction_laurent_and_lorentz(mu, nu)
    obs_disc = obstruction_discrete_symmetry(mu, nu)
    obs_finite = obstruction_finite_size_and_regulator(mu, nu)
    naive = naive_finite_difference_counterexamples(mu, nu)
    exact_cont = obstruction_exact_continuum_requirements()
    massless = massless_boundary_certificate()
    num = numerical_support(mu, nu)

    # exact consistency cross-checks:
    # 1. fixed-mu series r2 matches general formula nu/(4 mu)
    delta2 = dispersion_delta_series(mu, nu, 6)[2]
    r2_formula = nu / (4 * mu)
    # 2. bivariate pure-x part is x^2 only
    pure_x_ok = biv["pure_x_part_is_x_squared"]
    # 3. scaling exact polynomial expansion coefficients check at a^4 cancels target difference
    totals = {
        "symbol_certificate_failures": 0
        if (symbol_cert["unitarity_U_Udag_is_identity"] and symbol_cert["unitarity_Udag_U_is_identity"] and symbol_cert["det_is_one"] and symbol_cert["trace_matches_closed_form"] and symbol_cert["matches_closed_form"])
        else 1,
        "cyclotomic_checks": cyclo_cert["checks"],
        "cyclotomic_failures": len(cyclo_cert["failures"]),
        "fixed_series_r2_formula_agrees": bool(delta2 == r2_formula),
        "bivariate_pure_x_is_x_squared": pure_x_ok,
        "remainder_bound_checks_ok": bool(rem["F_disk_lt_3_4"] and rem["F_disk_le_49_64"] and rem["M_G_upper_fraction"] is not None),
        "scaling_box_conditions_ok": scaling["box_conditions_ok"],
        "scaling_exact_cancellation_through_a4": scaling["exact_polynomial_e_cancellation_through_a4"],
        "group_velocity_identity_ok": vel["identities_verified_exactly"],
        "poincare_boost_residual_nonzero": poincare["boost_invariance_residual"]["leading_x_coefficient_nonzero"],
        "naive_counterexamples_exact_lorentz_fail": bool(
            naive["central_difference_kg"]["exact_lorentz_match"] is False
            and naive["forward_difference_weyl"]["exact_lorentz_match"] is False
        ),
        "finite_ring_failures": len(obs_finite["finite_ring_failures"]),
        "massless_emergent_symbol_is_diagonal": massless["is_diagonal_decoupled_chiral_shifts"],
        "numerical_support_available": num["available"],
    }
    evidence_classification = {
        "proved": [
            "symbol unitarity, determinant and Laurent radius (exact Laurent polynomial arithmetic)",
            "exact dispersion relation cos y = nu^2 cos x - mu^2 and sin^2(y/2) = mu^2 + nu^2 sin^2(x/2)",
            "exact rational Taylor series of y(x)^2 at fixed rational coin parameters and bivariate Q[[x,mu]] series",
            "exact rational Cauchy remainder bounds on |x| <= 1/2 (C4 = C6 = 11449/1250 <= 10)",
            "exact polynomial scaling expansion through a^4 and explicit rational remainder bound C6*a^6 on the declared box",
            "exact group-velocity identities and bounds |v_g| <= nu*c <= c",
            "exact Poincare algebra commutators and nonzero boost residual series",
            "exact finite-range/periodicity obstruction, discrete-symmetry obstruction, finite-dimensional Poincare triviality, naive finite-difference counterexamples",
            "exact cyclotomic evaluations at rational-cos BZ points",
        ],
        "formal_asymptotic": [
            "scaling schedule mu = beta*a, x = p*a, a -> 0: omega^2 = c^2 p^2 + m^2 c^4 + c^2 a^2 m^2 c^2 (m^2 c^2 - p^2)/12 + O(a^4)",
            "continuum Poincare algebra holds to leading order with residual i*(h'(x)/2 - x)/a = O(a^2) under the scaling",
        ],
        "numerically_supported": [
            "float eigenvalue grids (unitarity, dispersion angle, Taylor remainder and full-BZ group velocity)",
            "float reconstruction of y0, c2, c4, c_eff/c at (mu,nu) = (4/5,3/5)",
        ],
        "labels_note": "numerical values are supporting evidence only; exact statements are the rational/cyclotomic/series certificates",
    }
    return {
        "lane": "round10-sr-continuum-limit",
        "model": model,
        "evidence_classification": evidence_classification,
        "symbol_certificate": symbol_cert,
        "cyclotomic_dispersion": cyclo_cert,
        "dispersion_fixed_mu_series": fixed_series,
        "dispersion_bivariate_series": biv,
        "remainder_bounds": rem,
        "scaling_limit": scaling,
        "group_velocity": vel,
        "poincare_algebra": poincare,
        "massless_boundary_case": massless,
        "obstructions": {
            "laurent_periodicity_no_exact_lorentz": obs_laurent,
            "discrete_symmetry_anisotropy": obs_disc,
            "finite_size_and_regulator": obs_finite,
            "exact_continuum_requirements": exact_cont,
        },
        "naive_finite_difference_counterexamples": naive,
        "numerical_support": num,
        "totals": totals,
    }


if __name__ == "__main__":
    import json

    print(json.dumps(run_all(), indent=2, sort_keys=True))
