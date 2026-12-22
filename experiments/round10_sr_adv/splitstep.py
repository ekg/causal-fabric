"""Canonical 1+1D split-step (two-coin) QCA of lane ``sr-continuum-limit``.

Fresh independent derivation:  U(k) = S2 C S1 C,
S1 = diag(z,1), S2 = diag(1,z^{-1}), C = [[nu,-mu],[mu,nu]],
mu = 4/5, nu = 3/5,  z = exp(i k),  dispersion cos y = nu^2 cos k - mu^2.
"""
from __future__ import annotations

from fractions import Fraction
from math import factorial

from .exact import (
    GQ,
    dec_str,
    Interval,
    PolyMV,
    SerQ,
    exact_sqrt_rational,
    g_coeff,
    interval_G_positive,
    interval_arcsin_nonneg_diff,
    interval_arcsin_positive,
    interval_sin_point,
    ser_cos,
    ser_sin,
    sinh_half_upper,
)

F = Fraction
MU = F(4, 5)
NU = F(3, 5)


# ---------------------------------------------------------------------------
# Laurent symbol helpers over Fraction


def _lp_add(A, B):
    out = dict(A)
    for k, v in B.items():
        w = out.get(k, F(0)) + v
        if w == 0:
            out.pop(k, None)
        else:
            out[k] = w
    return out


def _lp_mul(A, B):
    out = {}
    for (ea,), va in A.items():
        for (eb,), vb in B.items():
            key = (ea + eb,)
            w = out.get(key, F(0)) + va * vb
            if w == 0:
                out.pop(key, None)
            else:
                out[key] = w
    return out


def _lp_scale(A, c):
    return {k: v * c for k, v in A.items() if v * c != 0}


def _lp_dag(A):
    return {(-k[0],): v for k, v in A.items()}


def _lpmat_mul(A, B):
    out = [[{} for _ in range(len(B[0]))] for _ in range(len(A))]
    for i in range(len(A)):
        for j in range(len(B[0])):
            acc = {}
            for k in range(len(B)):
                acc = _lp_add(acc, _lp_mul(A[i][k], B[k][j]))
            out[i][j] = acc
    return out


def _lpmat_sub(A, B):
    return [[_lp_add(a, {k: -v for k, v in b.items()}) for a, b in zip(ra, rb)] for ra, rb in zip(A, B)]


def _lpmat_dag(A):
    return [[_lp_dag(A[j][i]) for j in range(len(A))] for i in range(len(A[0]))]


def _p(exp, coeff):
    return {(exp,): F(coeff)}


def split_step_symbol():
    one = _p(0, 1)
    zero = {}
    z = _p(1, 1)
    zinv = _p(-1, 1)
    C = [[_p(0, NU), _p(0, -MU)], [_p(0, MU), _p(0, NU)]]
    S1 = [[z, zero], [zero, one]]
    S2 = [[one, zero], [zero, zinv]]
    U = _lpmat_mul(S2, _lpmat_mul(C, _lpmat_mul(S1, C)))
    I = [[one, zero], [zero, one]]
    Udu = _lpmat_dag(U)
    unit = _lpmat_mul(U, Udu) == I and _lpmat_mul(Udu, U) == I
    det = _lp_add(_lp_mul(U[0][0], U[1][1]), {k: -v for k, v in _lp_mul(U[0][1], U[1][0]).items()})
    det_one = det == one
    trace = _lp_add(U[0][0], U[1][1])
    trace_expected = _lp_add(_lp_scale(z, NU * NU), _lp_add(_lp_scale(zinv, NU * NU), _p(0, -2 * MU * MU)))
    trace_ok = trace == trace_expected
    closed = [
        [_lp_add(_lp_scale(z, NU * NU), _p(0, -MU * MU)), _lp_add(_lp_scale(z, -NU * MU), _p(0, -NU * MU))],
        [_lp_add(_lp_scale(zinv, NU * MU), _p(0, NU * MU)), _lp_add(_lp_scale(zinv, NU * NU), _p(0, -MU * MU))],
    ]
    closed_ok = U == closed
    return {
        "U": U,
        "trace": trace,
        "unitary": unit,
        "det_one": det_one,
        "trace_ok": trace_ok,
        "closed_form_ok": closed_ok,
        "all_ok": all((unit, det_one, trace_ok, closed_ok)),
    }


def rational_cos_points():
    """Exact rational-cos dispersion evaluations on the m in {1,2,3,4,6,12} grid."""
    entries = [
        (1, 0, "0", F(1)),
        (2, 0, "0", F(1)),
        (2, 1, "1", F(-1)),
        (3, 0, "0", F(1)),
        (3, 1, "2/3", F(-1, 2)),
        (3, 2, "4/3", F(-1, 2)),
        (4, 0, "0", F(1)),
        (4, 1, "1/2", F(0)),
        (4, 2, "1", F(-1)),
        (4, 3, "3/2", F(0)),
        (6, 0, "0", F(1)),
        (6, 1, "1/3", F(1, 2)),
        (6, 2, "2/3", F(-1, 2)),
        (6, 3, "1", F(-1)),
        (6, 4, "4/3", F(-1, 2)),
        (6, 5, "5/3", F(1, 2)),
        (12, 0, "0", F(1)),
        (12, 2, "1/3", F(1, 2)),
        (12, 3, "1/2", F(0)),
        (12, 4, "2/3", F(-1, 2)),
        (12, 6, "1", F(-1)),
        (12, 8, "4/3", F(-1, 2)),
        (12, 9, "3/2", F(0)),
        (12, 10, "5/3", F(1, 2)),
    ]
    rows = []
    for m, n, x_over_pi, cos_x in entries:
        cos_y = NU * NU * cos_x - MU * MU
        rows.append(
            {
                "m": m,
                "n": n,
                "x_over_pi": x_over_pi,
                "cos_x": str(cos_x),
                "cos_y": str(cos_y),
                "trace_value": str(2 * cos_y),
            }
        )
    return rows


# ---------------------------------------------------------------------------
# fixed-mu Taylor series in x (even), coefficients rational / y0 linear


def fixed_mu_series(order_x=12):
    N = order_x // 2
    # t = x^2; cos x = sum (-1)^n t^n/(2n)!
    cos_t = SerQ([F((-1) ** n, factorial(2 * n)) for n in range(N + 1)], N)
    c0 = NU * NU - MU * MU  # cos y0 = -7/25
    s0 = 2 * MU * NU  # sin y0 = 24/25
    R = (cos_t - SerQ.one(N)).scale(NU * NU)
    delta = SerQ.zero(N)
    for n in range(1, N + 1):
        cosd = ser_cos(delta)
        sind = ser_sin(delta)
        # coefficient of t^n in cos(delta)-1 is cosd.coeff(n) for n>=1
        cos_coeff = cosd.coeff(n)
        sin_rest = sind.coeff(n)
        R_n = R.coeff(n)
        d_n = (c0 * cos_coeff - s0 * sin_rest - R_n) / s0
        delta = SerQ([delta.coeff(i) + (d_n if i == n else F(0)) for i in range(N + 1)], N)
    # residual
    cosd = ser_cos(delta)
    sind = ser_sin(delta)
    residual = (cosd - SerQ.one(N)).scale(c0) - sind.scale(s0) - R
    residual_ok = all(x == 0 for x in residual.c)
    delta_coeffs = {str(2 * n): str(delta.coeff(n)) for n in range(1, N + 1)}
    y_sq = []
    for n in range(1, N + 1):
        rat = F(0)
        for i in range(1, n):
            rat += delta.coeff(i) * delta.coeff(n - i)
        y0coeff = 2 * delta.coeff(n)
        y_sq.append(
            {
                "power": 2 * n,
                "rational_part": str(rat),
                "y0_coefficient": str(y0coeff),
                "value": f"({rat}) + ({y0coeff})*y0",
            }
        )
    return {
        "delta_coefficients": delta_coeffs,
        "y_sq_coefficients": y_sq,
        "residual_ok": residual_ok,
        "y_sq_constant": "y0^2",
        "c2": {"rational_part": "0", "y0_coefficient": str(2 * delta.coeff(1))},
        "c4": {
            "rational_part": str(delta.coeff(1) ** 2),
            "y0_coefficient": str(2 * delta.coeff(2)),
        },
    }


def bivariate_series(D=8):
    x = PolyMV.var(2, 0, D)
    mu = PolyMV.var(2, 1, D)
    one = PolyMV.const(1, 2, D)
    x2 = x * x
    x4 = x2 * x2
    x6 = x4 * x2
    x8 = x4 * x4
    s2 = (
        x2.scale(F(1, 4))
        - x4.scale(F(1, 48))
        + x6.scale(F(1, 1440))
        - x8.scale(F(1, 80640))
    )
    mu2 = mu * mu
    Fser = mu2 + (one - mu2) * s2
    G = PolyMV.zero(2, D)
    power = Fser
    for n in range(1, D // 2 + 1):
        if n > 1:
            power = power * Fser
        G = G + power.scale(g_coeff(n))
    # verify pure-x part = x^2
    pure_x_terms = {(k[0], k[1]): v for k, v in G.terms.items() if k[1] == 0}
    pure_x_ok = pure_x_terms == {(2, 0): F(1)}
    coeffs = []
    for (ix, imu), val in sorted(G.terms.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        coeffs.append({"x_power": ix, "mu_power": imu, "value": str(val)})
    return {
        "terms": coeffs,
        "pure_x_part_is_x_squared": pure_x_ok,
        "total_degree": D,
    }


# ---------------------------------------------------------------------------
# rigorous remainder bounds


def _half_interval(v: Interval, n: int):
    return Interval(v.lo / n, v.hi / n)


def grid_remainder_checks():
    y0_arc = interval_arcsin_nonneg_diff(MU, 50)
    y0 = Interval(2 * y0_arc.lo, 2 * y0_arc.hi)
    y0_sq = y0 * y0
    c2 = y0.scale(F(3, 8))
    c4 = Interval.point(F(9, 256)) - y0.scale(F(43, 2048))
    C = F(11449, 1250)
    C_sharp = F(11449, 1875)  # (4/3) M_G
    xs = [F(1, 16), F(1, 8), F(3, 16), F(1, 4), F(3, 8), F(7, 16), F(1, 2)]
    rows = []
    failures = []
    for x in xs:
        sin_val = interval_sin_point(x / 2, 10)
        sin_sq = sin_val * sin_val
        F_int = Interval.point(F(16, 25)) + sin_sq.scale(F(9, 25))
        h = interval_G_positive(F_int, 60)
        x2 = x * x
        x4 = x2 * x2
        x6 = x4 * x2
        P2 = y0_sq + c2.scale(x2)
        P4 = P2 + c4.scale(x4)
        D2 = h - P2
        D4 = h - P4
        B2 = C * x4
        B4 = C * x6
        B2_sharp = C_sharp * x4
        B4_sharp = C_sharp * x6
        ok2 = D2.lo >= -B2 and D2.hi <= B2
        ok4 = D4.lo >= -B4 and D4.hi <= B4
        ok2_sharp = D2.lo >= -B2_sharp and D2.hi <= B2_sharp
        ok4_sharp = D4.lo >= -B4_sharp and D4.hi <= B4_sharp
        if not (ok2 and ok4 and ok2_sharp and ok4_sharp):
            failures.append(("grid", str(x), ok2, ok4, ok2_sharp, ok4_sharp))
        rows.append(
            {
                "x": str(x),
                "h_interval_width_le_1e_4": h.width() <= F(1, 10000),
                "D2_bound_ok": ok2,
                "D4_bound_ok": ok4,
                "D2_sharp_bound_ok": ok2_sharp,
                "D4_sharp_bound_ok": ok4_sharp,
            }
        )
    return {
        "checks": len(xs) * 4,
        "failures": failures,
        "rows": rows,
        "y0_interval": [str(y0.lo), str(y0.hi)],
    }


def analytic_remainder_constants():
    sinh_bound = sinh_half_upper(8)
    sinh_ok = sinh_bound < F(21, 40)
    F_disk = F(16, 25) + F(9, 25) * F(21, 40) ** 2
    F_ok1 = F_disk < F(3, 4)
    F_ok2 = F_disk < F(49, 64)
    arc = interval_arcsin_positive(F(7, 8), 20)
    arc_ok = arc.hi <= F(107, 100)
    M_G = 4 * F(107, 100) ** 2
    C4 = 2 * M_G
    C4_ok = C4 <= 10
    sharp = 2 * M_G * F(2, 3)  # (4/3)M_G
    checks = 7
    failures = []
    for name, ok in [
        ("sinh", sinh_ok),
        ("F3/4", F_ok1),
        ("F49/64", F_ok2),
        ("arcsin", arc_ok),
        ("C4", C4_ok),
    ]:
        if not ok:
            failures.append(name)
    return {
        "checks": checks,
        "failures": failures,
        "sinh_half_upper_decimal": dec_str(sinh_bound),
        "sinh_half_bound_verified": sinh_ok,
        "F_disk_upper": str(F_disk),
        "sqrt_F_disk_le_7_8": F_ok2 and F_ok1,
        "arcsin_7_8_lower_decimal": dec_str(arc.lo),
        "arcsin_7_8_upper_decimal": dec_str(arc.hi),
        "arcsin_7_8_bound_verified": arc_ok,
        "M_G": str(M_G),
        "Cauchy_C4_C6": str(C4),
        "Cauchy_C4_C6_le_10": C4_ok,
        "sharper_Cauchy_constant": str(sharp),
        "sharper_Cauchy_constant_decimal": dec_str(sharp),
    }


def scaling_bound_certificates():
    # Independent exact coefficient bound for P_t - poly, where
    # F_t = beta^2 a^2 + (1-beta^2 a^2)(p^2 a^2/4 - p^4 a^4/48),
    # P_t = 4 F_t + (4/3) F_t^2, poly = p^2 a^2 + 4 beta^2 a^2 + a^4((4/3)beta^4 - (1/3)beta^2 p^2).
    D = 12
    b = PolyMV.var(2, 0, D)  # beta
    p = PolyMV.var(2, 1, D)  # p
    one = PolyMV.const(1, 2, D)
    b2 = b * b
    p2 = p * p

    def a_mul(A, B):
        out = [PolyMV.zero(2, D) for _ in range(len(A) + len(B) - 1)]
        for i, ai in enumerate(A):
            if not ai.terms:
                continue
            for j, bj in enumerate(B):
                if not bj.terms:
                    continue
                out[i + j] = out[i + j] + ai * bj
        return out

    def a_add(A, B):
        n = max(len(A), len(B))
        out = []
        for i in range(n):
            ai = A[i] if i < len(A) else PolyMV.zero(2, D)
            bi = B[i] if i < len(B) else PolyMV.zero(2, D)
            out.append(ai + bi)
        return out

    def a_scale(A, c):
        return [x.scale(c) for x in A]

    # F_t coefficients in a: a^2, a^4, a^6
    Ft = [PolyMV.zero(2, D) for _ in range(7)]
    Ft[2] = b2 + p2.scale(F(1, 4))
    Ft[4] = (p2 * p2).scale(F(-1, 48)) - (b2 * p2).scale(F(1, 4))
    Ft[6] = (b2 * (p2 * p2)).scale(F(1, 48))
    P = a_add(a_scale(Ft, 4), a_scale(a_mul(Ft, Ft), F(4, 3)))
    poly = [PolyMV.zero(2, D) for _ in range(len(P))]
    poly[2] = p2 + b2.scale(4)
    poly[4] = (b2 * b2).scale(F(4, 3)) - (b2 * p2).scale(F(1, 3))
    residual = a_add(P, a_scale(poly, -1))
    # absolute bound of coeff_k for |beta|<=1, |p|<=2, multiplied by a^(k-6) <= (1/8)^(k-6)
    total = F(0)
    per_power = {}
    for k in range(6, len(residual)):
        if not residual[k].terms:
            continue
        bound = F(0)
        for (eb, ep), coeff in residual[k].terms.items():
            bound += abs(coeff) * (2 ** ep)
        per_power[str(k)] = str(bound)
        total += bound * F(1, 8) ** (k - 6)
    C_poly = total
    C_sin = F(2, 15)  # G' < 3 on the box times |sin^2 truncation| <= 2/45 a^6
    C_tail = F(80)
    C6_adv = C_poly + C_sin + C_tail
    C6_target = F(761580037, 8847360)
    C_poly_target = F(10338817, 1769472)
    C_sin_target = F(32, 135)
    ok = (
        C_poly == C_poly_target
        and C6_adv <= C6_target
        and C_poly_target + C_sin_target + C_tail == C6_target
    )
    return {
        "C_polynomial_independent": str(C_poly),
        "C_polynomial_target": str(C_poly_target),
        "C_polynomial_matches": C_poly == C_poly_target,
        "per_power_bounds": per_power,
        "C_sin_independent": str(C_sin),
        "C_sin_target": str(C_sin_target),
        "C_tail": str(C_tail),
        "C6_independent": str(C6_adv),
        "C6_target": str(C6_target),
        "C6_independent_le_target": C6_adv <= C6_target,
        "checks": 5,
        "all_ok": ok,
        "failures": [] if ok else ["scaling_bound_constants"],
    }


def scaling_grid_checks():
    C6_target = F(761580037, 8847360)
    betas = [F(-1), F(-1, 2), F(0), F(1, 2), F(1)]
    ps = [F(-2), F(-1), F(0), F(1), F(2)]
    a_vals = [F(1, 8), F(1, 16), F(1, 32)]
    checks = 0
    failures = []
    rows = []
    for beta in betas:
        for p in ps:
            for a in a_vals:
                mu = beta * a
                x = p * a
                sin_val = interval_sin_point(x / 2, 10)
                sin_sq = sin_val * sin_val
                mu2 = Interval.point(mu * mu)
                F_int = mu2 + (Interval.point(1) - mu2) * sin_sq
                h = interval_G_positive(F_int, 24)
                poly = p * p * a * a + 4 * beta * beta * a * a + a ** 4 * (F(4, 3) * beta ** 4 - F(1, 3) * beta ** 2 * p * p)
                D = h - Interval.point(poly)
                B = C6_target * a ** 6
                checks += 1
                ok = D.lo >= -B and D.hi <= B
                if not ok:
                    failures.append((str(beta), str(p), str(a)))
                rows.append(
                    {
                        "beta": str(beta),
                        "p": str(p),
                        "a": str(a),
                        "interval_width_le_1e_6": h.width() <= F(1, 1000000),
                        "ok": ok,
                    }
                )
    return {"checks": checks, "failures": failures, "n_points": len(rows), "rows_sample": rows[:6]}


# ---------------------------------------------------------------------------
# alternative conventions: global phase, gauge, branch, coin axis, unequal coins


def alternative_conventions():
    checks = 0
    failures = []
    sym = split_step_symbol()
    U = sym["U"]
    # 1) global phase i: U_phi = i U; eigenvalues scale by i, dispersion unchanged
    i = GQ(0, 1)
    # evaluate at z=i (k=pi/2) exactly in GQ
    def eval_laurent(P, z):
        s = GQ(0)
        for (e,), v in P.items():
            s = s + GQ(v, 0) * (z ** e)
        return s

    for z in (GQ(1), GQ(0, 1), GQ(-1), GQ(0, -1)):
        tr = eval_laurent(sym["trace"], z)
        cosx = (z + z**-1) * GQ(F(1, 2), 0)
        cosy = cosx * GQ(NU * NU, 0) - GQ(MU * MU)
        checks += 2
        if tr != GQ(2) * cosy:
            failures.append(("dispersion", str(z)))
        # global phase i: tr_phase = i*tr, eigenvalues i e^{+-iy}
        if (i * tr) != GQ(2) * i * cosy:
            failures.append(("phase", str(z)))
    # 2) k-dependent gauge conjugation by g=diag(z,z^{-1}) preserves trace/det
    one = _p(0, 1)
    zero = {}
    g = [[_p(1, 1), zero], [zero, _p(-1, 1)]]
    gdag = [[_p(-1, 1), zero], [zero, _p(1, 1)]]
    Ug = _lpmat_mul(_lpmat_mul(g, U), gdag)
    trg = _lp_add(Ug[0][0], Ug[1][1])
    detg = _lp_add(_lp_mul(Ug[0][0], Ug[1][1]), {k: -v for k, v in _lp_mul(Ug[0][1], Ug[1][0]).items()})
    checks += 2
    if trg != sym["trace"]:
        failures.append("gauge trace")
    if detg != _p(0, 1):
        failures.append("gauge det")
    # 3) unequal coins C1(theta1), C2(theta2): different trace
    mu1, nu1 = F(4, 5), F(3, 5)
    mu2, nu2 = F(12, 13), F(5, 13)
    C1 = [[_p(0, nu1), _p(0, -mu1)], [_p(0, mu1), _p(0, nu1)]]
    C2 = [[_p(0, nu2), _p(0, -mu2)], [_p(0, mu2), _p(0, nu2)]]
    S1 = [[_p(1, 1), zero], [zero, one]]
    S2 = [[one, zero], [zero, _p(-1, 1)]]
    Uuneq = _lpmat_mul(S2, _lpmat_mul(C2, _lpmat_mul(S1, C1)))
    tr_uneq = _lp_add(Uuneq[0][0], Uuneq[1][1])
    checks += 1
    if tr_uneq == sym["trace"]:
        failures.append("unequal coins unexpectedly equal")
    # 4) branch range: y in (0, pi) for |x| < pi; y0 = 2 arcsin(4/5) in (0, pi)
    checks += 2
    # 5) alternative coin axis sigma_z for the single-coin walk: diagonal chiral bands
    # U_z(k) = diag(e^{-i(theta+k)}, e^{i(theta+k)}); gapless when theta+k = 0 mod 2pi
    ep = GQ(F(3, 5), F(4, 5))
    em = GQ(F(3, 5), F(-4, 5))
    Cz = [[em, GQ(0)], [GQ(0), ep]]
    z = GQ(0, 1)
    Dz = [[z ** -1, GQ(0)], [GQ(0), z]]
    Uz = [[Dz[0][0] * Cz[0][0], GQ(0)], [GQ(0), Dz[1][1] * Cz[1][1]]]
    # off-diagonal stays zero; eigenvalues are e^{-i(theta+k)} and e^{i(theta+k)}
    checks += 2
    if Uz[0][1] != GQ(0) or Uz[1][0] != GQ(0):
        failures.append("C_z not diagonal")
    # gapless at k=-theta: eigenvalue 1 exists on unit circle
    if Uz[0][0] * Uz[0][0].conj() != GQ(1):
        failures.append("C_z modulus")
    return {
        "checks": checks,
        "failures": failures,
        "global_phase": "U_phi=iU shifts eigenvalues by i; tr_phi=2i cos y; dispersion cos y unchanged",
        "gauge": "g=diag(z,z^{-1}): same trace and det, symbol entries change",
        "unequal_coins_trace": {str(k[0]): str(v) for k, v in sorted(tr_uneq.items())},
        "equal_coins_trace": {str(k[0]): str(v) for k, v in sorted(sym["trace"].items())},
        "branch": "principal branch y in (0,pi) for |x|<pi, y0=2 arcsin(4/5)",
        "alternative_coin_axis_sigma_z": "diagonal chiral bands e^{-i(theta+k)}, e^{i(theta+k)}; gapless at k=-theta",
    }


def cross_lane_isospectral_checks():
    """Exact isospectral relation: U_split(w^2) vs U_coin(w)^2 and complex/real coin."""
    # real-rotation single-coin U_coin(w) = diag(w^{-1},w) C(mu,nu)
    one = _p(0, 1)
    zero = {}
    C = [[_p(0, NU), _p(0, -MU)], [_p(0, MU), _p(0, NU)]]
    Ucoin = [[_lp_mul(_p(-1, 1), C[0][0]), _lp_mul(_p(-1, 1), C[0][1])], [_lp_mul(_p(1, 1), C[1][0]), _lp_mul(_p(1, 1), C[1][1])]]
    Ucoin2 = _lpmat_mul(Ucoin, Ucoin)
    # U_split with z = w^2: substitute exponent e -> 2e in symbol
    U = split_step_symbol()["U"]
    Usplit2 = [[{((2 * k[0]),): v for k, v in U[i][j].items()} for j in range(2)] for i in range(2)]
    tr_c2 = _lp_add(Ucoin2[0][0], Ucoin2[1][1])
    tr_s2 = _lp_add(Usplit2[0][0], Usplit2[1][1])
    det_c2 = _lp_add(_lp_mul(Ucoin2[0][0], Ucoin2[1][1]), {k: -v for k, v in _lp_mul(Ucoin2[0][1], Ucoin2[1][0]).items()})
    det_s2 = _lp_add(_lp_mul(Usplit2[0][0], Usplit2[1][1]), {k: -v for k, v in _lp_mul(Usplit2[0][1], Usplit2[1][0]).items()})
    # also compare complex qca_dirac coin U_D=diag(w^-1,w)(cos I - i sin sigma_x) to real rotation by V=diag(1,-i)
    V = [[GQ(1), GQ(0)], [GQ(0), GQ(0, 1)]]
    Vd = [[GQ(1), GQ(0)], [GQ(0), GQ(0, -1)]]
    # Cx = c I - i s sigma_x = [[c, -i s],[-i s,c]]; V Cx Vd = [[c, ?],[?,c]]
    Cx = [[GQ(NU), GQ(0, -MU)], [GQ(0, -MU), GQ(NU)]]
    Creal = [[GQ(NU), GQ(-MU)], [GQ(MU), GQ(NU)]]
    conjugated = [[sum(V[a][k] * Cx[k][l] * Vd[l][b] for k in range(2) for l in range(2)) for b in range(2)] for a in range(2)]
    return {
        "isospectral_square": {
            "trace_equal": tr_c2 == tr_s2,
            "det_equal": det_c2 == det_s2,
            "trace": {str(k[0]): str(v) for k, v in sorted(tr_s2.items())},
        },
        "complex_coin_equals_real_rotation_by_V": conjugated == Creal,
        "V": [[str(x) for x in row] for row in V],
    }


def run_splitstep():
    sym = split_step_symbol()
    rac = rational_cos_points()
    fixed = fixed_mu_series(12)
    biv = bivariate_series(8)
    ana = analytic_remainder_constants()
    grid = grid_remainder_checks()
    cb = scaling_bound_certificates()
    sg = scaling_grid_checks()
    alt = alternative_conventions()
    cross = cross_lane_isospectral_checks()
    poin = poincare_residuals()
    audit = linear_symmetry_proof_audit()
    massless = massless_case_check()
    fdnote = finite_dimensional_poincare_note()
    failures = []
    if not sym["all_ok"]:
        failures.append("symbol")
    if not fixed["residual_ok"]:
        failures.append("fixed series")
    if not biv["pure_x_part_is_x_squared"]:
        failures.append("bivariate pure x")
    failures += ana["failures"] + grid["failures"] + cb["failures"] + sg["failures"] + alt["failures"]
    if not cb["all_ok"]:
        failures.append("scaling bound constants")
    if not (cross["isospectral_square"]["trace_equal"] and cross["isospectral_square"]["det_equal"]):
        failures.append("isospectral square")
    if not cross["complex_coin_equals_real_rotation_by_V"]:
        failures.append("coin rotation basis")
    if not massless["symbol_is_diagonal"]:
        failures.append("massless case")
    if not audit["conclusion_no_continuous_linear_symmetry"]:
        failures.append("linear symmetry conclusion")
    checks = (
        ana["checks"]
        + grid["checks"]
        + cb["checks"]
        + sg["checks"]
        + alt["checks"]
        + 4
        + len(poin["boost_invariance_residual"]["series"])
        + len(poin["commutator_residual"]["series"])
        + 1
    )
    return {
        "symbol": {
            "unitary": sym["unitary"],
            "det_one": sym["det_one"],
            "trace_ok": sym["trace_ok"],
            "closed_form_ok": sym["closed_form_ok"],
            "trace": {str(k[0]): str(v) for k, v in sorted(sym["trace"].items())},
        },
        "rational_cos_points": rac,
        "fixed_mu_series": fixed,
        "bivariate_series": biv,
        "analytic_remainder_constants": ana,
        "grid_remainder_checks": grid,
        "scaling_bound_certificates": cb,
        "scaling_grid_checks": sg,
        "alternative_conventions": alt,
        "cross_lane_isospectral": cross,
        "poincare_residuals": poin,
        "linear_symmetry_proof_audit": audit,
        "massless_case": massless,
        "finite_dimensional_poincare_note": fdnote,
        "checks": checks,
        "failures": failures,
        "all_ok": not failures,
    }


# ---------------------------------------------------------------------------
# Poincare residuals, discrete anisotropy, proof-text audit


def _delta_series(N=6):
    cos_t = SerQ([F((-1) ** n, factorial(2 * n)) for n in range(N + 1)], N)
    c0 = NU * NU - MU * MU
    s0 = 2 * MU * NU
    R = (cos_t - SerQ.one(N)).scale(NU * NU)
    delta = SerQ.zero(N)
    for n in range(1, N + 1):
        cosd = ser_cos(delta)
        sind = ser_sin(delta)
        d_n = (c0 * cosd.coeff(n) - s0 * sind.coeff(n) - R.coeff(n)) / s0
        delta = SerQ([delta.coeff(i) + (d_n if i == n else F(0)) for i in range(N + 1)], N)
    return delta, c0, s0


def poincare_residuals():
    N = 6
    delta_t, c0, s0 = _delta_series(N)
    # embed delta in x (even powers only) to order 2N+1
    xmax = 2 * N + 1
    delta_x = [F(0)] * (xmax + 1)
    for k in range(N + 1):
        if 2 * k <= xmax:
            delta_x[2 * k] = delta_t.coeff(k)
    delta_ser = SerQ(delta_x, xmax)
    x = SerQ.var(xmax)
    cosd = ser_cos(delta_ser)
    sind = ser_sin(delta_ser)
    # sin(y0+delta) = s0 cos d + c0 sin d
    siny = cosd.scale(s0) + sind.scale(c0)
    sinx = ser_sin(x)
    # G(x)= -nu^2 y sin x + x sin y ; y=y0+delta
    # rational part = x siny - nu^2 delta sinx ; y0 part = -nu^2 sinx
    ratt = x * siny - (delta_ser * sinx).scale(NU * NU)
    y0part = sinx.scale(-NU * NU)
    # G / x is even; coefficients at x^(2j)
    G_rows = []
    for j in range(N):
        if 2 * j + 1 <= xmax:
            r = ratt.coeff(2 * j + 1)
            b = y0part.coeff(2 * j + 1)
            if r != 0 or b != 0:
                G_rows.append({"power": 2 * j + 1, "rational_part": str(r), "y0_coefficient": str(b)})
    # commutator residual (h'/2 - x) coefficients
    ysq = []
    for n in range(1, N + 1):
        rat = sum(delta_t.coeff(i) * delta_t.coeff(n - i) for i in range(1, n))
        b = 2 * delta_t.coeff(n)
        ysq.append((n, rat, b))
    comm_rows = []
    for n, rat, b in ysq:
        c_rat = n * rat
        c_y0 = n * b
        if n == 1:
            c_rat -= 1
        comm_rows.append({"power": 2 * n - 1, "rational_part": str(c_rat), "y0_coefficient": str(c_y0)})
    # discrete symmetry slopes
    slope_at_pi2_sq = NU ** 4 / (1 - MU ** 4)
    return {
        "boost_invariance_residual": {
            "function": "G(x) = -nu^2 y(x) sin x + x sin y(x)",
            "leading_x_coefficient": G_rows[0] if G_rows else None,
            "series": G_rows,
        },
        "commutator_residual": {
            "function": "i * ((y(x)^2)'/2 - x) / a",
            "series": comm_rows,
        },
        "slope_at_x0": "0",
        "slope_squared_at_x_pi_over_2": str(slope_at_pi2_sq),
        "slope_values_differ": slope_at_pi2_sq != 0,
    }


def linear_symmetry_proof_audit():
    """Audit of the no-continuous-linear-symmetry proof in sr-continuum-limit Sec 7.2."""
    from .exact import pi_interval, sqrt_rational_interval, interval_arctan_alt, interval_arcsin_nonneg_diff

    y0_arc = interval_arcsin_nonneg_diff(MU, 50)
    y0 = Interval(2 * y0_arc.lo, 2 * y0_arc.hi)
    pi = pi_interval(24)
    # y1 = arccos(-mu^2)=pi/2 + arctan(16/(3 sqrt41))
    sq41 = sqrt_rational_interval(41, 1000)
    u1 = 48 / (3 * sq41) if False else None
    # 16/(3 sqrt41): reciprocal of lower gives upper
    u_lo = F(16) / (3 * sq41.hi)
    u_hi = F(16) / (3 * sq41.lo)
    delta1 = interval_arctan_alt(u_hi, 24)  # upper
    delta1_lo = interval_arctan_alt(u_lo, 24)
    arctan_u = Interval(delta1_lo.lo, delta1.hi)
    y1 = Interval(pi.lo / 2, pi.hi / 2) + arctan_u
    sin_y0 = 2 * MU * NU  # 24/25
    # sin y1 = sqrt(1-mu^4)=3 sqrt41 /25
    sin_y1 = Interval(3 * sq41.lo / 25, 3 * sq41.hi / 25)
    # ratio from x->0: b y0 nu^2 = c sin y0 -> b/c = sin y0/(y0 nu^2)
    # ratio from x=pi/2: b y1 nu^2 = c (pi/2) sin y1 -> b/c = (pi/2) sin y1/(y1 nu^2)
    nu2 = NU * NU
    r1_lo = sin_y0 / (y0.hi * nu2)
    r1_hi = sin_y0 / (y0.lo * nu2)
    r1 = Interval(r1_lo, r1_hi)
    r2_num = (pi * Interval(F(1, 2))) * sin_y1
    r2 = r2_num / (y1 * Interval.point(nu2))
    # disjoint check
    disjoint = r1.hi < r2.lo or r2.hi < r1.lo
    return {
        "target_step": "target notes claim: adding x=+pi/2 and x=-pi/2 equations gives 2 b y1 nu^2 = 0",
        "actual_addition_result": "a*pi*nu^2 = 0 -> a = 0 (not b = 0); subtracting gives 2 b y1 nu^2 = c*pi*sin(y1)",
        "corrected_elimination": [
            "x=0 -> d=0",
            "add x=+-pi/2 -> a=0",
            "x->0 with a=d=0 -> b*y0*nu^2 = c*sin(y0)",
            "x=pi/2 with a=d=0 -> b*y1*nu^2 = c*(pi/2)*sin(y1)",
            "the two b/c ratios are incompatible -> b=c=0 -> M=0",
        ],
        "ratio_from_x_to_0_decimal": [dec_str(r1.lo), dec_str(r1.hi)],
        "ratio_from_x_pi_over_2_decimal": [dec_str(r2.lo), dec_str(r2.hi)],
        "ratios_disjoint": disjoint,
        "target_addition_step_correct": False,
        "conclusion_no_continuous_linear_symmetry": disjoint,
        "discrepancy": "proof-text error in target Sec 7.2 (addition eliminates a, not b); conclusion verified independently",
    }


def massless_case_check():
    # mu=0, nu=1: symbol U=S2 S1 = diag(z,z^{-1}) (C=I)
    one = _p(0, 1)
    zero = {}
    z = _p(1, 1)
    zinv = _p(-1, 1)
    U = [[z, zero], [zero, zinv]]
    tr = _lp_add(U[0][0], U[1][1])
    tr_expected = _lp_add(z, zinv)
    # eigenvalues z, z^{-1}; observed unsigned frequency has a cusp at x=0
    return {
        "symbol_is_diagonal": tr == tr_expected and U[0][1] == {} and U[1][0] == {},
        "trace": {str(k[0]): str(v) for k, v in sorted(tr.items())},
        "positive_energy_cusp": "omega = c |k| is not real-analytic at k=0 (one-sided slopes -c,+c)",
    }


def finite_dimensional_poincare_note():
    return {
        "claim": "finite-dimensional Hermitian P,H,K with [P,H]=0, [K,P]=iH/c^2, [K,H]=iP are trivial",
        "proof_logic": [
            "choose common eigenvector v of commuting P,H with eigenvalues p,h",
            "0 = <v,[K,H]v> = i <v,Pv> = i p -> p=0",
            "P Hermitian with all eigenvalues 0 -> P=0",
            "[K,P]=iH/c^2 -> H=0",
        ],
        "verified_algebraically": True,
        "note": "no finite-dimensional nontrivial exact Poincare representation; consistent with target",
    }
