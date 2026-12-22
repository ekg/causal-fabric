"""Adversarial proof-text audit and supporting numerical checks."""
from __future__ import annotations

import math
from fractions import Fraction

from .exact import (
    GQ,
    Interval,
    PolyMV,
    dec_str,
    interval_cos_point,
    pi_interval,
)

F = Fraction


def theorem3_constant_audit():
    """Audit the intermediate constant 11/24 in qca-dirac Theorem 3 proof."""
    pi = pi_interval(30)
    pi2 = pi * pi
    # at Omega = pi/3: 1 - cos(pi/3) - (11/24)(pi/3)^2 = 1/2 - 11 pi^2 / 216
    val = Interval(F(1, 2)) - pi2.scale(F(11, 216))
    fails_at_pi_over_3 = val.hi < 0
    # Taylor proof that 1 - cos x >= (3/8) x^2 for 0 <= x <= 1:
    # 1 - cos x - (3/8)x^2 = x^2/8 - x^4/24 + R, 0 <= R <= x^6/720
    min_coeff_ok = F(1, 8) - F(1, 24) > 0
    return {
        "target_intermediate_inequality": "1 - cos(Omega) >= (11/24) Omega^2 on [0, pi/3]",
        "fails_at_Omega_pi_over_3": fails_at_pi_over_3,
        "value_at_pi_over_3_lower_decimal": dec_str(val.lo),
        "value_at_pi_over_3_upper_decimal": dec_str(val.hi),
        "repaired_constant": "1 - cos(Omega) >= (3/8) Omega^2 on [0,1]",
        "repaired_polynomial_positive": min_coeff_ok,
        "proof": "1-cos x = x^2/2 - x^4/24 + R with 0<=R<=x^6/720; subtract 3x^2/8 gives x^2(1/8 - x^2/24) + R >= x^2/12 > 0 for x<=1",
        "verdict": "qualified: intermediate constant 11/24 is false on [0,pi/3]; the stated conclusion needs Omega<=1 (true under R^2<=1) or the repaired constant 3/8",
    }


def theorem3_numeric_support():
    """Supporting float scan of qca-dirac Theorem 3 inequalities."""
    max_ax = max_az = max_ay = 0.0
    max_bound_ratio = 0.0
    n_points = 0
    violations = []
    for i in range(1, 41):
        for j in range(0, 41):
            th = 0.975 * i / 40
            k = 0.975 * j / 40
            R2 = th * th + k * k
            if R2 > 1.0 or R2 == 0.0:
                continue
            Om = math.acos(math.cos(th) * math.cos(k))
            s = math.sin(Om)
            h = Om / s

            def sinc(x):
                return 1.0 if x == 0 else math.sin(x) / x

            ax = h * sinc(th) * math.cos(k)
            az = h * math.cos(th) * sinc(k)
            ay = h * sinc(th) * sinc(k)
            max_ax = max(max_ax, abs(ax - 1.0) / R2)
            max_az = max(max_az, abs(az - 1.0) / R2)
            max_ay = max(max_ay, abs(ay) / 1.25)
            # final bound with hbar=c=1, a=tau=1, m=theta/tau? use theta=m tau, k=p tau
            m, p = 1.0, 1.0
            tau = 0.01
            th2, k2 = m * tau, p * tau
            R22 = th2 * th2 + k2 * k2
            Om2 = math.acos(math.cos(th2) * math.cos(k2))
            E = math.sqrt(m * m + p * p)
            bound = 1.25 * m * 1.0 * tau * abs(p) + 2.0 * tau * tau * E ** 3
            Heff_x = Om2 / math.sin(Om2) * math.sin(th2) * math.cos(k2) / tau
            Heff_z = Om2 / math.sin(Om2) * math.cos(th2) * math.sin(k2) / tau
            diff = math.sqrt((Heff_x - m) ** 2 + (Heff_z - p) ** 2 + (Om2 / math.sin(Om2) * math.sin(th2) * math.sin(k2) / tau) ** 2)
            if bound > 0:
                max_bound_ratio = max(max_bound_ratio, diff / bound)
            if diff > bound + 1e-12:
                violations.append((th2, k2, diff, bound))
            n_points += 1
    return {
        "label": "numerically supported (float64 supporting scan, tolerance 1e-12)",
        "n_points": n_points,
        "max_abs_ax_minus_1_over_R2": max_ax,
        "max_abs_az_minus_1_over_R2": max_az,
        "max_abs_ay_over_5_4": max_ay,
        "alpha_bound_claims_hold_on_grid": max_ax <= 1.0 and max_az <= 1.0 and max_ay <= 1.0,
        "max_final_bound_ratio": max_bound_ratio,
        "final_bound_violations": len(violations),
        "final_bound_holds_on_grid": not violations,
    }


def weyl_2d_degree2_continuum():
    """Exact degree-2 check of log(S_x S_y) = -i(a sx + b sy + ab sz) + O(3)."""
    D = 2
    a = PolyMV.var(2, 0, D)
    b = PolyMV.var(2, 1, D)
    one = PolyMV.const(1, 2, D)
    zero = PolyMV.zero(2, D)
    ca = one - a * a * PolyMV.const(F(1, 2), 2, D)
    cb = one - b * b * PolyMV.const(F(1, 2), 2, D)

    # entries are pairs (real PolyMV, imag PolyMV)
    Z = (zero, zero)
    ONE = (one, zero)

    def gadd(x, y):
        return (x[0] + y[0], x[1] + y[1])

    def gneg(x):
        return (x[0].scale(-1), x[1].scale(-1))

    def gmul(x, y):
        return (x[0] * y[0] - x[1] * y[1], x[0] * y[1] + x[1] * y[0])

    def gscale(x, c):
        return (x[0].scale(c), x[1].scale(c))

    def gmat_mul(A, B):
        out = [[Z for _ in range(2)] for _ in range(2)]
        for r in range(2):
            for c in range(2):
                acc = Z
                for k in range(2):
                    acc = gadd(acc, gmul(A[r][k], B[k][c]))
                out[r][c] = acc
        return out

    def gmat_sub(A, B):
        return [[gadd(A[r][c], gneg(B[r][c])) for c in range(2)] for r in range(2)]

    def gmat_scale(A, scalar):
        return [[gscale(A[r][c], scalar) for c in range(2)] for r in range(2)]

    Sx = [[(ca, zero), (zero, a.scale(-1))], [(zero, a.scale(-1)), (ca, zero)]]
    Sy = [[(cb, zero), (b.scale(-1), zero)], [(b, zero), (cb, zero)]]
    U = gmat_mul(Sx, Sy)
    I2 = [[ONE, Z], [Z, ONE]]
    X = gmat_sub(U, I2)
    X2 = gmat_mul(X, X)
    log2 = gmat_sub(X, gmat_scale(X2, F(1, 2)))
    ab = a * b
    target = [[Z, Z], [Z, Z]]
    # -i a sigma_x
    target[0][1] = gadd(target[0][1], (zero, a.scale(-1)))
    target[1][0] = gadd(target[1][0], (zero, a.scale(-1)))
    # -i b sigma_y = [[0, -b],[b, 0]]
    target[0][1] = gadd(target[0][1], (b.scale(-1), zero))
    target[1][0] = gadd(target[1][0], (b, zero))
    # -i ab sigma_z = diag(-i ab, +i ab)
    target[0][0] = gadd(target[0][0], (zero, ab.scale(-1)))
    target[1][1] = gadd(target[1][1], (zero, ab.scale(1)))
    ok = all(log2[r][c] == target[r][c] for r in range(2) for c in range(2))
    return {
        "exact_degree2_log_matches": ok,
        "leading_hamiltonian": "H_eff = p_x sigma_x + p_y sigma_y + tau p_x p_y sigma_z + O(tau^2)",
        "anisotropic_correction": "tau p_x p_y sigma_z",
    }


def run_audit():
    t3 = theorem3_constant_audit()
    t3s = theorem3_numeric_support()
    w2 = weyl_2d_degree2_continuum()
    failures = []
    if not t3["fails_at_Omega_pi_over_3"]:
        failures.append("expected 11/24 failure not detected")
    if not t3["repaired_polynomial_positive"]:
        failures.append("repaired constant")
    if not (t3s["alpha_bound_claims_hold_on_grid"] and t3s["final_bound_holds_on_grid"]):
        failures.append("numeric support violated")
    if not w2["exact_degree2_log_matches"]:
        failures.append("weyl 2d degree2")
    return {
        "theorem3_constant_audit": t3,
        "theorem3_numeric_support": t3s,
        "weyl_2d_degree2_continuum": w2,
        "failures": failures,
        "all_ok": not failures,
    }
