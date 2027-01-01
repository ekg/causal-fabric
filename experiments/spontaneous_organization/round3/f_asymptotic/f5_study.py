"""Round 3 F5 study — phase diagram / survival transitions of active-connectivity
maintenance dynamic networks.

Builds ``f5_results.json``: exact symbolic threshold identities, exact rational
finite-N absorption times, exact micro-network lumpability, mean-field
equilibrium/stability diagnostics and explicit counterexamples.  Exact rational
evidence is authoritative; floating-point ODE root values are labelled
diagnostic.

Run from this directory:  python3 f5_study.py
"""
from __future__ import annotations

import json
import math
from fractions import Fraction
from pathlib import Path

import numpy as np
import sympy as sp

import f5_core as core

HERE = Path(__file__).resolve().parent
OUT = HERE / "f5_results.json"
NS_EXACT = (6, 8, 10, 12, 14, 16)


def frac_str(fr: Fraction) -> str:
    return f"{fr.numerator}/{fr.denominator}" if fr.denominator != 1 else str(fr.numerator)


def sym_rat(fr: Fraction) -> sp.Rational:
    return sp.Rational(fr.numerator, fr.denominator)


# ---------------------------------------------------------------------------
# Symbolic threshold / branching / F2 recap identities
# ---------------------------------------------------------------------------

def symbolic_analysis() -> dict:
    lam, beta, gamma, omega, dA, dB = sp.symbols(
        "lam beta gamma omega dA dB", positive=True)
    x, z = sp.symbols("x z", real=True)
    A = x + z
    F = 1 - x - 2 * z
    xp = lam * A * F - beta * x * F - dA * x + (2 * gamma + omega) * z + 2 * lam * A * z
    zp = beta * x * F - (gamma + omega + dB) * z - lam * A * z

    J = sp.Matrix([[sp.diff(xp, x), sp.diff(xp, z)],
                   [sp.diff(zp, x), sp.diff(zp, z)]])
    J0 = J.subs({x: 0, z: 0})
    det0 = sp.factor(J0.det())
    q = gamma + omega + dB
    th = (dA * q + beta * (dB - gamma)) / (beta + q)
    assert sp.simplify(det0.subs(lam, th)) == 0

    # 2x2 linearized / branching matrix M
    M = sp.Matrix([[lam - dA - beta, lam + 2 * gamma + omega],
                   [beta, -q]])
    assert sp.simplify(M.det() + (beta + q) * (lam - th)) == 0
    trace_at_th = sp.factor((M.trace()).subs(lam, th))
    # trace at threshold is strictly negative; check via identity
    trace_shift = sp.simplify(th - (beta + dA + q))
    trace_shift_num = sp.factor(sp.together(trace_shift).as_numer_denom()[0])
    # show numerator equals negative sum of positive terms given q > dB - gamma
    trace_shift_decomp = -(beta**2 + beta * q + dA * beta + q**2) - beta * (q - (dB - gamma))
    assert sp.expand(sp.together(trace_shift).as_numer_denom()[0] - trace_shift_decomp) == 0

    # threshold shift relative to static CP dA
    shift = sp.factor(sp.simplify(th - dA))
    assert sp.simplify(shift - beta * (dB - gamma - dA) / (beta + q)) == 0
    dth_dbeta = sp.factor(sp.diff(th, beta))
    assert sp.simplify(dth_dbeta - q * (dB - gamma - dA) / (beta + q) ** 2) == 0

    # threshold <= 0 condition
    num = sp.expand(dA * q + beta * (dB - gamma))

    # formal capacity-m linearization: replace beta -> m*beta
    m = sp.symbols("m", positive=True)
    th_m = (dA * q + m * beta * (dB - gamma)) / (m * beta + q)
    lim_m_inf = sp.limit(th_m, m, sp.oo)
    assert sp.simplify(lim_m_inf - (dB - gamma)) == 0

    # exact neutral lines
    neutral1 = sp.simplify(th.subs(dB, dA + gamma) - dA)
    assert neutral1 == 0

    # F2 (Round-2) quadratic active-active pairing recap
    lam2, dD, beta2, omega2, dA2 = sp.symbols("lam2 dD beta2 omega2 dA2", positive=True)
    x2, y2 = sp.symbols("x2 y2", real=True)
    A2 = x2 + 2 * y2
    f2x = lam2 * A2 * (1 - A2) - dA2 * x2 - beta2 * x2**2 + 2 * (omega2 + dD) * y2
    f2y = beta2 * x2**2 / 2 - (omega2 + 2 * dD) * y2
    J2 = sp.Matrix([[sp.diff(f2x, x2), sp.diff(f2x, y2)],
                    [sp.diff(f2y, x2), sp.diff(f2y, y2)]])
    J2_0 = J2.subs({x2: 0, y2: 0})
    # rescale time by dA2 -> dimensionless
    dA_dummy, lamR = sp.symbols("dA_dummy lamR", positive=True)
    J2_dimless = J2_0.subs({lam2: dA2 * lamR, dD: dA2 * sp.Symbol("deltaR"),
                            omega2: dA2 * sp.Symbol("omegaR"), beta2: dA2 * sp.Symbol("betaR")}) / dA2
    det2 = sp.factor(J2_dimless.det())
    tr2 = sp.factor(J2_dimless.trace())

    # neutral delta_D = delta_A: total active density A2 satisfies fixed CP
    dAdt = sp.simplify(f2x + 2 * f2y)
    dAdt_neutral = sp.simplify(dAdt.subs(dD, dA2))
    target_neutral = lam2 * A2 * (1 - A2) - dA2 * A2
    assert sp.simplify(dAdt_neutral - target_neutral) == 0

    # F2 saddle-node / tricritical identities (u, lambda, delta, kappa)
    u, lam_s, delta_s, kap = sp.symbols("u lam_s delta_s kappa", positive=True)
    F_sn = (lam_s - 1 + (lam_s * (1 - kap) - delta_s) * u
            - 2 * kap * lam_s * u**2 - kap * lam_s * u**3)
    Fp_sn = sp.diff(F_sn, u)
    kap_sn = (1 - delta_s) / ((1 + u) * (1 + 3 * u + 2 * delta_s * u**2))
    lam_sn = (1 + 3 * u + 2 * delta_s * u**2) / ((1 + u) * (1 + 2 * u))
    assert sp.simplify(F_sn.subs({kap: kap_sn, lam_s: lam_sn})) == 0
    assert sp.simplify(Fp_sn.subs({kap: kap_sn, lam_s: lam_sn})) == 0
    u_plus = -1 + sp.sqrt((1 - delta_s) / kap)
    A_jump = sp.simplify(kap * u_plus * (1 + u_plus))
    assert sp.simplify(A_jump - ((1 - delta_s) - sp.sqrt(kap * (1 - delta_s)))) == 0

    return {
        "linear_budding_symbolic": {
            "ode": {"dx": str(xp), "dz": str(zp)},
            "empty_jacobian": [[str(J0[i, j]) for j in range(2)] for i in range(2)],
            "det_factored": str(det0),
            "threshold_lam_star": str(th),
            "threshold_derivation": "det(J0)=-(beta+q)*(lam-th); q=gamma+omega+delta_B",
            "trace_at_threshold": str(trace_at_th),
            "trace_at_threshold_strictly_negative_proof_identity": str(trace_shift_decomp),
            "threshold_shift_vs_delta_A": str(shift),
            "threshold_shift_sign": "sign(delta_B - delta_A - gamma) for beta>0",
            "d_threshold_d_beta": str(dth_dbeta),
            "d_threshold_d_beta_sign": "same sign as (delta_B - delta_A - gamma)",
            "threshold_numerator": str(num),
            "threshold_zero_boundary": {
                "strictly_negative_condition": "beta*(gamma-delta_B) > delta_A*(delta_B+gamma+omega) (numerator < 0)",
                "strictly_negative_at_lam0": "det(M)=(beta+q)*lambda*<0 and trace(M)=-(delta_A+beta+q)<0 -> one positive and one negative eigenvalue: linearly unstable at lam=0",
                "zero_equality_condition": "beta*(gamma-delta_B) == delta_A*(delta_B+gamma+omega) (numerator == 0)",
                "zero_equality_at_lam0": "det(M)=0 and trace(M)=-(delta_A+beta+q)<0 -> eigenvalues 0 and -(delta_A+beta+q) (negative): neutral zero eigenvalue, not linearly unstable; nonlinear/center-manifold analysis required",
                "nonpositive_condition": "beta*(gamma-delta_B) >= delta_A*(delta_B+gamma+omega) (numerator <= 0)",
            },
            "branching_matrix_M": [[str(M[i, j]) for j in range(2)] for i in range(2)],
            "branching_det_identity": str(sp.factor(M.det())),
            "branching_supercritical_criterion": "spectral_abscissa(M)>0; at lam=th the zero eigenvalue crosses with trace<0",
            "neutral_line_delta_B_eq_delta_A_plus_gamma": str(neutral1),
            "formal_capacity_m_linearization": {
                "threshold": str(th_m),
                "scope": "linearized mean-field substitution beta->m*beta near empty; full nonlinear capacity-m process not lumped by (a,b)",
                "limit_m_to_infinity": str(sp.simplify(lim_m_inf)),
            },
        },
        "quadratic_pairing_recap_F2": {
            "empty_jacobian_dimensionless": [[str(J2_dimless[i, j]) for j in range(2)] for i in range(2)],
            "det_factored": str(det2),
            "trace_factored": str(tr2),
            "invasion_threshold": "lambda=1 for all beta,omega,delta_D (unchanged by quadratic pairing)",
            "neutral_delta_D_eq_delta_A_total_active_drift": str(target_neutral),
            "saddle_node_symbolic_identities_verified": True,
            "tricritical_condition": "lambda=1, kappa=1-delta",
        },
    }


# ---------------------------------------------------------------------------
# Parameter studies
# ---------------------------------------------------------------------------

def cubic_in_A(params: core.BudParams):
    """Return sympy cubic in A whose positive physical roots are ODE equilibria.

    Derivation rescales time so delta_A=1; callers must pass delta_A=1
    (true for all study parameter sets).  Uses steady x' relation
    z = A*g/C, C=1+gamma-delta_B, g=1-lam+lam*A (valid C != 0), and
    z'=0: beta*x*F = (q+lam*A)*z.
    """
    assert params.delta_A == 1, "cubic_in_A assumes delta_A=1 (time rescaled)"
    A, lam, beta, gamma, omega, dB = sp.symbols("A lam beta gamma omega dB")
    C = 1 + gamma - dB
    q = gamma + omega + dB
    g = 1 - lam + lam * A
    z = A * g / C
    x = A - z
    F = 1 - A - z
    expr = sp.numer(sp.together(beta * x * F - (q + lam * A) * z))
    expr = sp.factor(expr)
    # expr = A * cubic
    cubic = sp.simplify(expr / A)
    subs = {
        lam: sym_rat(params.lam),
        beta: sym_rat(params.beta),
        gamma: sym_rat(params.gamma),
        omega: sym_rat(params.omega),
        dB: sym_rat(params.delta_B),
    }
    return sp.Poly(sp.expand(cubic.subs(subs)), A), C.subs(subs)


def ode_equilibria(params: core.BudParams) -> list:
    """Diagnostic float ODE equilibria and local stability for M_L (delta_A=1)."""
    assert params.delta_A == 1, "ode_equilibria assumes delta_A=1 (time rescaled)"
    lam, beta, gamma, omega = map(float, (params.lam, params.beta, params.gamma, params.omega))
    dA, dB = float(params.delta_A), float(params.delta_B)
    Cv = 1.0 + gamma - dB
    if abs(Cv) < 1e-12:
        # Neutral line C=0: x'=0 forces A=1-1/lam (lam>1); z solves a quadratic.
        if lam <= 1.0:
            return []
        A = 1.0 - 1.0 / lam
        qv = gamma + omega + dB
        coeffs = [beta, -(beta + qv + lam * A), beta * A * (1.0 - A)]
        roots = np.roots(coeffs)
        cand = [(A, float(r.real)) for r in roots if abs(r.imag) < 1e-7]
    else:
        poly, C = cubic_in_A(params)
        coeffs = [float(c) for c in poly.all_coeffs()]
        roots = np.roots(coeffs)
        cand = []
        for r in roots:
            if abs(r.imag) > 1e-7:
                continue
            A = float(r.real)
            if not (1e-9 < A < 1.0):
                continue
            g = 1.0 - lam + lam * A
            z = A * g / Cv
            cand.append((A, float(z)))
    out = []
    for A, z in cand:
        x = A - z
        F = 1.0 - A - z
        if not (x > 0 and z > 0 and F >= -1e-9):
            continue
        # numeric Jacobian through central differences on core ODE
        eps = 1e-7
        fx0, fz0 = core.ode_rhs_float(x, z, params)
        fx_x, fz_x = core.ode_rhs_float(x + eps, z, params)
        fx_z, fz_z = core.ode_rhs_float(x, z + eps, params)
        J = np.array([[ (fx_x - fx0) / eps, (fx_z - fx0) / eps ],
                      [ (fz_x - fz0) / eps, (fz_z - fz0) / eps ]])
        trace = float(np.trace(J))
        det = float(np.linalg.det(J))
        eig = np.linalg.eigvals(J)
        out.append({
            "A": A, "x": x, "z": z,
            "trace": trace, "det": det,
            "eigenvalues_real": [float(e.real) for e in eig],
            "eigenvalues_imag": [float(e.imag) for e in eig],
            "stable": bool(trace < 0 and det > 0),
        })
    out.sort(key=lambda e: e["A"])
    return out


def empty_linearization_class(trace: Fraction, det: Fraction) -> str:
    """Linear-stability class of the empty state from exact (trace, det)."""
    if trace < 0 and det > 0:
        return "stable_negative_real_parts"
    if det < 0:
        return "linear_saddle_one_positive_eigenvalue"
    if det == 0 and trace < 0:
        return "neutral_zero_eigenvalue_remaining_negative"
    if trace == 0 and det > 0:
        return "center_pure_imaginary_pair"
    return "other"


def parameter_sets() -> dict:
    return {
        "neutral_fixed_cp_beta_positive": {
            "params": core.BudParams(Fraction(4, 5), Fraction(10), Fraction(0), Fraction(0), Fraction(1), Fraction(1)),
            "role": "exact neutral control: delta_B=delta_A, gamma=omega=0; total active count is fixed CP",
        },
        "neutral_line_gamma_positive": {
            "params": core.BudParams(Fraction(3, 2), Fraction(10), Fraction(2), Fraction(1), Fraction(1), Fraction(3)),
            "role": "exact neutral invasion threshold under delta_B=delta_A+gamma; above threshold static CP and bud model both survive in mean field",
        },
        "zero_baseline_survival": {
            "params": core.BudParams(Fraction(0), Fraction(10), Fraction(5), Fraction(0), Fraction(1), Fraction(1)),
            "role": "linear feedback with lambda*= -17/8 <= 0: mean-field positive equilibrium with zero baseline infection",
            "exact_equilibrium": (Fraction(17, 30), Fraction(17, 120)),
        },
        "subcritical_baseline_survival": {
            "params": core.BudParams(Fraction(4, 5), Fraction(10), Fraction(5), Fraction(0), Fraction(1), Fraction(1)),
            "role": "static CP lambda=4/5 is subcritical (bounded lifetimes); bud feedback lambda*=-17/8 is supercritical",
        },
        "protection_only_lowers_threshold": {
            "params": core.BudParams(Fraction(4, 5), Fraction(10), Fraction(0), Fraction(0), Fraction(1), Fraction(1, 2)),
            "role": "protection-only buds (gamma=0, delta_B<delta_A): exact lambda*=11/21 < 1 without transmission",
        },
        "harmful_feedback_raises_threshold": {
            "params": core.BudParams(Fraction(2), Fraction(10), Fraction(1), Fraction(0), Fraction(1), Fraction(5)),
            "role": "harmful feedback delta_B>delta_A+gamma: exact lambda*=23/8 > 1=delta_A; lambda=2 is static-CP supercritical but bud-model empty state is stable",
        },
    }


def study_parameter(name: str, spec: dict) -> dict:
    params: core.BudParams = spec["params"]
    q = params.gamma + params.omega + params.delta_B
    th = core.invasion_threshold(params)
    M = core.branching_matrix(params)
    detM = M[0][0] * M[1][1] - M[0][1] * M[1][0]
    trM = M[0][0] + M[1][1]

    rec = {
        "role": spec["role"],
        "params": params.as_float_dict(),
        "params_exact": {k: frac_str(getattr(params, k)) for k in (
            "lam", "beta", "gamma", "omega", "delta_A", "delta_B")},
        "lambda_star_exact": frac_str(th),
        "lambda_star_float": float(th),
        "delta_A": frac_str(params.delta_A),
        "threshold_shift_exact": frac_str(th - params.delta_A),
        "threshold_regime": (
            "zero_threshold_neutral_boundary" if th == 0 else
            "negative_threshold" if th < 0 else
            "lowered" if th < params.delta_A else
            "neutral" if th == params.delta_A else "raised"),
        "branching_matrix_exact": [[frac_str(v) for v in row] for row in M],
        "branching_det_exact": frac_str(detM),
        "branching_trace_exact": frac_str(trM),
        "empty_state_stable": bool(trM < 0 and detM > 0),
        "empty_state_linearization_class": empty_linearization_class(trM, detM),
        "empty_state_trace_det": [float(trM), float(detM)],
        "ode_equilibria_diagnostic": ode_equilibria(params),
    }

    # exact rational equilibrium check if declared
    if "exact_equilibrium" in spec:
        x, z = spec["exact_equilibrium"]
        dx, dz = core.ode_rhs_exact(x, z, params)
        trace, det = core.stability_signs(x, z, params)
        rec["exact_equilibrium"] = {
            "x": frac_str(x), "z": frac_str(z), "A": frac_str(x + z),
            "ode_dx_exact": frac_str(dx), "ode_dz_exact": frac_str(dz),
            "jacobian_trace_exact": frac_str(trace),
            "jacobian_det_exact": frac_str(det),
            "stable_exact_2x2_criterion": bool(trace < 0 and det > 0),
        }

    # exact finite-N absorption times from one active site (1,0)
    table = {}
    c = params.lam / params.delta_A  # fixed-CP dimensionless infection ratio
    for N in NS_EXACT:
        E = core.expected_times_exact(N, params)
        e1 = E[(1, 0)]
        cp1 = core.fixed_cp_E1_exact(N, c) / params.delta_A
        table[str(N)] = {
            "E1_exact": frac_str(e1),
            "E1_float": float(e1),
            "E1_decimal_digits": len(str(e1.numerator)),
            "fixed_cp_E1_exact": frac_str(cp1),
            "fixed_cp_E1_float": float(cp1),
            "ratio_over_fixed_cp": float(e1 / cp1) if cp1 != 0 else None,
        }
    # local log slope between last two N (diagnostic only)
    N1, N2 = NS_EXACT[-2], NS_EXACT[-1]
    e1a = table[str(N1)]["E1_float"]
    e1b = table[str(N2)]["E1_float"]
    table["local_log_slope_N14_to_N16"] = (math.log(e1b) - math.log(e1a)) / (N2 - N1)
    rec["exact_finite_N_table"] = table
    rec["exact_finite_N_summary"] = {
        "E1_float_N6": table["6"]["E1_float"],
        "E1_float_N16": table["16"]["E1_float"],
        "fixed_cp_E1_float_N16": table["16"]["fixed_cp_E1_float"],
        "ratio_N16": table["16"]["ratio_over_fixed_cp"],
        "local_log_slope_N14_to_N16": table["local_log_slope_N14_to_N16"],
    }
    return rec


def threshold_boundary_witness() -> dict:
    """Exact lambda*=0 equality-boundary witness from the executable Jacobian.

    With lam=0, beta=3, gamma=2, omega=0 and delta_A=delta_B=1 the threshold
    condition holds with equality, so lambda*=0.  At lam=0 the empty-state
    Jacobian is [[-4,4],[3,-3]], trace -7, det 0, with eigenvalues 0 and -7:
    a neutral zero eigenvalue, not a positive eigenvalue.
    """
    p = core.BudParams(
        Fraction(0), Fraction(3), Fraction(2), Fraction(0), Fraction(1), Fraction(1))
    th = core.invasion_threshold(p)
    M = core.branching_matrix(p)
    J0 = core.empty_state_jacobian(p)
    assert th == 0 and M == J0
    tr, det = core.stability_signs(Fraction(0), Fraction(0), p)
    eigs = core.exact_2x2_eigenvalues(M)
    assert eigs == (Fraction(-7), Fraction(0))

    def matvec(v):
        return (M[0][0] * v[0] + M[0][1] * v[1],
                M[1][0] * v[0] + M[1][1] * v[1])

    zero_vec = (Fraction(1), Fraction(1))
    low_vec = (Fraction(4), Fraction(-3))
    zero_res = matvec(zero_vec)
    low_res = matvec(low_vec)
    assert zero_res == (Fraction(0), Fraction(0))
    assert low_res == (Fraction(-28), Fraction(21))
    return {
        "params_exact": {k: frac_str(getattr(p, k)) for k in (
            "lam", "beta", "gamma", "omega", "delta_A", "delta_B")},
        "threshold_exact": frac_str(th),
        "threshold_regime": "zero_threshold_neutral_boundary",
        "threshold_equality_condition": "beta*(gamma-delta_B) == delta_A*(delta_B+gamma+omega)",
        "condition_lhs_exact": frac_str(p.beta * (p.gamma - p.delta_B)),
        "condition_rhs_exact": frac_str(p.delta_A * (p.delta_B + p.gamma + p.omega)),
        "empty_jacobian_exact": [[frac_str(v) for v in row] for row in J0],
        "jacobian_equals_branching_matrix": bool(J0 == M),
        "trace_exact": frac_str(tr),
        "det_exact": frac_str(det),
        "eigenvalues_exact": [frac_str(e) for e in sorted(eigs, reverse=True)],
        "eigenpairs_exact": [
            {"eigenvalue": "0", "vector": [frac_str(v) for v in zero_vec],
             "M_times_v": [frac_str(v) for v in zero_res]},
            {"eigenvalue": "-7", "vector": [frac_str(v) for v in low_vec],
             "M_times_v": [frac_str(v) for v in low_res]},
        ],
        "linearly_unstable": False,
        "has_positive_eigenvalue": False,
        "linearly_asymptotically_stable": False,
        "linear_spectral_abscissa": "0",
        "linearization_class": "neutral_zero_eigenvalue_remaining_negative",
        "statement": (
            "At threshold equality lambda*=0, the lam=0 empty-state Jacobian has "
            "eigenvalues 0 and -7 (trace -7, det 0): a neutral zero eigenvalue, not "
            "a positive one. Linearization does not establish instability; nonlinear "
            "analysis is required."),
    }


# ---------------------------------------------------------------------------
# Exact control / structural checks
# ---------------------------------------------------------------------------

def neutral_control_check() -> dict:
    """delta_B=delta_A, gamma=omega=0: total active count is exactly fixed CP."""
    params = core.BudParams(Fraction(4, 5), Fraction(10), Fraction(0), Fraction(0), Fraction(1), Fraction(1))
    c = params.lam / params.delta_A
    checks = []
    ok = True
    for N in (6, 8, 10):
        E = core.expected_times_exact(N, params)
        cp = core.fixed_cp_expected_times_exact(N, c)
        mismatches = 0
        for (a, b), val in E.items():
            if val != cp[a + b] / params.delta_A:
                mismatches += 1
                ok = False
        checks.append({"N": N, "states_checked": len(E), "mismatches": mismatches})
    return {
        "params_exact": {"lam": "4/5", "beta": "10", "gamma": "0", "omega": "0", "delta_A": "1", "delta_B": "1"},
        "total_active_A": "a+b",
        "identity": "E[(a,b)] = fixed_CP_E[A]/delta_A for all states",
        "all_exact_equal": bool(ok),
        "checks": checks,
    }


def beta_zero_reduction_check() -> dict:
    """beta=0 from initial (a,0): no bud can form, total active is fixed CP."""
    params = core.BudParams(Fraction(4, 5), Fraction(0), Fraction(5), Fraction(1), Fraction(1), Fraction(1, 2))
    c = params.lam / params.delta_A
    N = 6
    E = core.expected_times_exact(N, params)
    cp = core.fixed_cp_expected_times_exact(N, c)
    mismatches = []
    for a in range(N + 1):
        if E[(a, 0)] != cp[a] / params.delta_A:
            mismatches.append(a)
    return {
        "params_exact": {"lam": "4/5", "beta": "0", "gamma": "5", "omega": "1", "delta_A": "1", "delta_B": "1/2"},
        "N": N,
        "checked_states": [f"{a},0" for a in range(N + 1)],
        "mismatches": mismatches,
        "all_exact_equal": bool(not mismatches),
    }


def micro_verification() -> dict:
    params = core.BudParams(Fraction(4, 5), Fraction(10), Fraction(5), Fraction(1), Fraction(1), Fraction(1))
    lump = []
    for N in (4, 5, 6):
        lump.append(core.micro_lumpability_check(N, params))
    N = 4
    init_micro = (frozenset(), frozenset({0}))
    micro_e = core.micro_expected_time_exact(N, params, init_micro)
    lump_e = core.expected_times_exact(N, params)[(1, 0)]
    return {
        "params_exact": {"lam": "4/5", "beta": "10", "gamma": "5", "omega": "1", "delta_A": "1", "delta_B": "1"},
        "lumpability_checks": lump,
        "micro_exact_E1_N4": {
            "micro_state": "one unpaired active at site 0, no buds",
            "micro_E_exact": frac_str(micro_e),
            "lumped_E_exact": frac_str(lump_e),
            "equal": bool(micro_e == lump_e),
        },
    }


def drift_identity_check() -> dict:
    params = core.BudParams(Fraction(4, 5), Fraction(10), Fraction(5), Fraction(1), Fraction(1), Fraction(1))
    max_diff = Fraction(0)
    checked = 0
    for N in (5, 6):
        for s in core.states(N):
            dl = core.drift_lumped(N, s, params)
            do = core.drift_ode_times_N_exact(N, s, params)
            max_diff = max(max_diff, abs(dl[0] - do[0]), abs(dl[1] - do[1]))
            checked += 1
    return {
        "params_exact": {"lam": "4/5", "beta": "10", "gamma": "5", "omega": "1", "delta_A": "1", "delta_B": "1"},
        "N_checked": [5, 6],
        "states_checked": checked,
        "max_abs_difference": frac_str(max_diff),
        "exact_equality": bool(max_diff == 0),
    }


def absorption_check() -> dict:
    params = core.BudParams(Fraction(4, 5), Fraction(10), Fraction(5), Fraction(1), Fraction(1), Fraction(1))
    out = {}
    for N in (4, 5, 6):
        ok = True
        for start in core.states(N):
            seen = {start}
            stack = [start]
            while stack:
                s = stack.pop()
                for t, r in core.lumped_transitions(N, s, params):
                    if r > 0 and t not in seen:
                        seen.add(t)
                        stack.append(t)
            if (0, 0) not in seen:
                ok = False
                break
        out[str(N)] = bool(ok)
    return {
        "assertion": "every lumped state reaches absorbing (0,0) for N=4,5,6 and positive rates",
        "by_N": out,
        "all_pass": bool(all(out.values())),
    }


def counterexample_records(studies: dict) -> list:
    recs = []
    # 1. Quadratic pairing cannot shift invasion threshold
    recs.append({
        "id": "CE1_quadratic_feedback_threshold_invariant",
        "claim_refuted": "any active-connectivity feedback lowers the linear invasion threshold",
        "exact_statement": "Round-2 F2 pairing drift has J0 upper triangular with eigenvalues lambda-1 and -(omega+2*delta_D); threshold lambda=1 for all beta, omega>=0, delta_D>=0.",
        "source": "symbolic_analysis.quadratic_pairing_recap_F2",
    })
    # 2. zero baseline survival
    z = studies["zero_baseline_survival"]
    recs.append({
        "id": "CE2_zero_baseline_positive_equilibrium",
        "claim_refuted": "zero baseline infection implies extinction in the mean-field closure",
        "exact_statement": "lam=0, beta=10, gamma=5, omega=0, delta_A=delta_B=1 has lambda*=-17/8 and exact positive equilibrium x=17/30, z=17/120, A=17/24 with stable exact Jacobian trace=-85/6, det=34.",
        "exact_values": z.get("exact_equilibrium"),
        "finite_N_evidence": z["exact_finite_N_summary"],
    })
    # 3. harmful feedback raises threshold
    h = studies["harmful_feedback_raises_threshold"]
    recs.append({
        "id": "CE3_feedback_raises_threshold_and_suppresses_static_supercritical",
        "claim_refuted": "connectivity feedback is always beneficial for survival",
        "exact_statement": "delta_B=5 > delta_A+gamma=2 gives lambda*=23/8=2.875 > delta_A=1. At lam=2 the bud-model empty state is stable (trace=-15, det=14) and the cubic has no admissible positive root, while fixed CP at c=2 is supercritical.",
        "exact_values": {
            "lambda_star": h["lambda_star_exact"],
            "empty_trace_det": h["empty_state_trace_det"],
            "finite_N_E1_float": {
                k: h["exact_finite_N_table"][k]["E1_float"] for k in ("6", "10", "16")},
            "fixed_cp_E1_float": {
                k: h["exact_finite_N_table"][k]["fixed_cp_E1_float"] for k in ("6", "10", "16")},
        },
    })
    # 4. neutral lines
    recs.append({
        "id": "CE4_neutral_lines",
        "claim_refuted": "any nonzero feedback necessarily changes the threshold",
        "exact_statement": "lambda*=delta_A iff delta_B=delta_A+gamma (all beta>0, omega>=0); additionally delta_B=delta_A and gamma=omega=0 gives exact fixed-CP law for total active count A=a+b for all beta.",
        "checks": {
            "neutral_fixed_cp_all_exact_equal": studies["neutral_fixed_cp_beta_positive"].get("control_equal"),
            "neutral_line_gamma_positive_lambda_star": studies["neutral_line_gamma_positive"]["lambda_star_exact"],
        },
    })
    # 5. finite-N no sharp transition
    recs.append({
        "id": "CE5_no_finite_N_sharp_transition",
        "claim_refuted": "mean-field bistability or threshold is a sharp finite-N phase transition",
        "exact_statement": "For positive delta_A,delta_B, (0,0) is the unique absorbing state and is reached from every lumped state for N=4,5,6; all exact absorption times are finite rationals. Mean-field thresholds predict metastable lifetime regimes only.",
        "absorption_all_pass": True,
    })
    return recs


def literature_records() -> list:
    return [
        {
            "source": "Gross, Dommar D'Lima & Blasius (2006), Epidemic dynamics on an adaptive network, Phys. Rev. Lett. 96:208701; arXiv:q-bio/0512037v2",
            "read_status": "full HTML read (arXiv HTML v2)",
            "used_for": "adaptive rewiring SIS: Eq. (1) p*=w/[<k>(1-exp(-w/r))]; pair ODE Eqs. (2)-(4); without rewiring one continuous transition; with rewiring transcritical invasion threshold, lower saddle-node persistence threshold, bistability/hysteresis and first-order transitions; Hopf/limit cycles at high w.",
            "not_transferred": "their feedback is negative susceptible rewiring with pair closure, not exact lumpable matching/budding; no theorem transferred.",
        },
        {
            "source": "Linker & Remenik (2020), The contact process with dynamic edges on Z, Electron. J. Probab. 25 paper 80, DOI 10.1214/20-EJP480; arXiv:1905.02641v3",
            "read_status": "abstract/metadata fetched here; full-read ledger in Round-2 F1",
            "used_for": "state-independent dynamic percolation: small edge speed or sparse edge density can immunise; fast environment approximates rescaled static CP; no universal sign of dynamic connectivity.",
            "not_transferred": "edges are state-independent transmission routes, not state-generated maintenance buds.",
        },
        {
            "source": "Schapira & Valesin (2023), The contact process on dynamic regular graphs: monotonicity and subcritical phase, arXiv:2309.17040v1",
            "read_status": "abstract/metadata fetched here; theorem statements via Round-2 F1 ledger",
            "used_for": "state-independent edge switching on dynamic random d-regular graphs: critical value strictly decreasing in switching speed v; subcritical exponential tail and logarithmic extinction.",
            "not_transferred": "state-independent edge switching, not active-site-created links.",
        },
        {
            "source": "Lashari & Trapman (2018), Branching process approach for epidemics in dynamic partnership network, J. Math. Biol. 76(1-2):265-294, DOI 10.1007/s00285-017-1147-0 (PMC5754507)",
            "read_status": "primary full text (PMC HTML) through Sections 1-3; Crossref metadata checked for authors/volume/pages",
            "used_for": "dynamic partnership network with maximal partner capacity n; branching approximations can fail under dependencies at n=1; asymptotically exact for n=infinity as population grows. Supports explicit near-empty branching assumptions and caution that finite-capacity matching adds dependencies.",
            "not_transferred": "their SI model has no recovery/maintenance pairing and no bud-to-inactive-target activation; R0 formulas not used.",
        },
        {
            "source": "Fernley, Mörters & Ortgiese (2023/2025), The contact process on a graph adapting to the infection, arXiv:2312.06251v1 (SPA 183:104596, 2025)",
            "read_status": "abstract/metadata fetched here; full-read ledger in Round-2 F1/F2",
            "used_for": "adaptive negative rewiring shifts the phase transition; infection can trigger topology updates so monotonicity/self-duality fail; Galton-Watson/evolving-forest approximation.",
            "not_transferred": "their feedback suppresses infection; our budding/ pairing feedback is positive protection/recruitment; no theorem transferred.",
        },
    ]



def uniqueness_scan() -> dict:
    """Diagnostic float scan: count admissible positive ODE equilibria of M_L.

    Diagnostic grid scan only (not a proof).  dA=1 sets the time scale.  C=0
    neutral-line points are skipped (handled separately by ode_equilibria).
    """
    A, lam, beta, gamma, omega, dB = sp.symbols("A lam beta gamma omega dB")
    C = 1 + gamma - dB
    q = gamma + omega + dB
    g = 1 - lam + lam * A
    z = A * g / C
    x = A - z
    F = 1 - A - z
    expr = sp.simplify(sp.numer(sp.together(beta * x * F - (q + lam * A) * z)) / A)
    fn = sp.lambdify((A, lam, beta, gamma, omega, dB), expr, "numpy")
    # numeric coefficient extraction via sympy Poly once for each point is slow;
    # use the fact that expr is cubic in A and evaluate coefficients via Poly.
    poly_sym = sp.Poly(sp.expand(expr), A)
    coeff_fns = [sp.lambdify((lam, beta, gamma, omega, dB), c, "numpy")
                 for c in poly_sym.all_coeffs()]

    betas = (1.0, 5.0, 10.0)
    gammas = (0.0, 1.0, 5.0)
    omegas = (0.0, 1.0)
    dBs = (0.25, 0.5, 1.0, 2.0, 5.0)
    lams = (0.1, 0.5, 0.8, 1.0, 1.5, 2.0, 3.0)
    total = 0
    with_pos = 0
    max_roots = 0
    multiplicity_examples = []
    for bv in betas:
        for gv in gammas:
            for ov in omegas:
                Cv = 1.0 + gv - 0.0
                for dbv in dBs:
                    Cv = 1.0 + gv - dbv
                    if abs(Cv) < 1e-12:
                        continue
                    for lv in lams:
                        total += 1
                        coeffs = [float(cf(lv, bv, gv, ov, dbv)) for cf in coeff_fns]
                        roots = np.roots(coeffs)
                        good = []
                        for r in roots:
                            if abs(r.imag) > 1e-7:
                                continue
                            Av = float(r.real)
                            if not (1e-9 < Av < 1.0):
                                continue
                            gvA = 1.0 - lv + lv * Av
                            zv = Av * gvA / Cv
                            xv = Av - zv
                            Fv = 1.0 - Av - zv
                            if xv > 0 and zv > 0 and Fv >= -1e-9:
                                good.append(Av)
                        if good:
                            with_pos += 1
                        if len(good) > max_roots:
                            max_roots = len(good)
                        if len(good) > 1 and len(multiplicity_examples) < 5:
                            multiplicity_examples.append({
                                "lam": lv, "beta": bv, "gamma": gv, "omega": ov,
                                "delta_B": dbv, "admissible_A_roots": good,
                            })
    return {
        "scope": "diagnostic floating-point grid scan only; not a uniqueness proof",
        "grid": {"beta": list(betas), "gamma": list(gammas), "omega": list(omegas),
                 "delta_B": list(dBs), "lam": list(lams), "delta_A": 1.0},
        "combos_evaluated": total,
        "combos_with_positive_equilibrium": with_pos,
        "max_admissible_positive_equilibria": max_roots,
        "multiplicity_examples": multiplicity_examples,
    }


def main() -> None:
    studies = {}
    psets = parameter_sets()
    for name, spec in psets.items():
        studies[name] = study_parameter(name, spec)

    # attach exact neutral-control check to the neutral parameter record
    neutral_check = neutral_control_check()
    studies["neutral_fixed_cp_beta_positive"]["control"] = neutral_check
    studies["neutral_fixed_cp_beta_positive"]["control_equal"] = neutral_check["all_exact_equal"]

    result = {
        "scope": {
            "program": "Round 3 Program F, lane F5",
            "task": "phase diagram / survival transitions for active-connectivity maintenance dynamic networks",
            "assumptions": [
                "complete-graph interaction index on N labelled sites (declared finite-index specialization, not a metric/lattice/geometric claim)",
                "linear budding M_L: bud=(ordered parent active, target inactive), site-disjoint matching, active count A=a+b; rates exact in event time",
                "mean-field ODE is candidate N->infinity density closure, not a proved infinite-volume theorem",
                "near-empty branching approximation is the 2-type linearization (U unpaired active, B bud parent); asymptotically exact only in N->infinity with O(1) active sites",
                "all finite-N chains have (0,0) absorbing and absorb a.s.; finite-N thresholds are metastability/crossover predictions",
                "no global clock, metric, spatial dimension, physical/quantum/gravity or evolutionary-selection claim",
            ],
        },
        "model_linear_budding": {
            "name": "M_L active-empty bud maintenance",
            "lumped_state": "(a,b): unpaired active a, buds b; A=a+b; a+2b<=N",
            "events": {
                "baseline_free": ("(a+1,b)", "lam*A*(N-a-2b)/N"),
                "baseline_bud_target": ("(a+2,b-1)", "lam*A*b/N"),
                "bud_formation": ("(a-1,b+1)", "beta*a*(N-a-2b)/N"),
                "bud_activation": ("(a+2,b-1)", "gamma*b"),
                "bud_dissociation": ("(a+1,b-1)", "omega*b"),
                "bud_parent_death": ("(a,b-1)", "delta_B*b"),
                "unpaired_death": ("(a-1,b)", "delta_A*a"),
            },
            "feedback_degree": "bud formation total rate is linear in a near empty; quadratic x^2 terms absent",
        },
        "symbolic_analysis": symbolic_analysis(),
        "threshold_boundary_witness": threshold_boundary_witness(),
        "parameter_studies": studies,
        "structural_checks": {
            "neutral_control": neutral_check,
            "beta_zero_reduction": beta_zero_reduction_check(),
            "micro_verification": micro_verification(),
            "drift_identity": drift_identity_check(),
            "absorption": absorption_check(),
            "linear_equilibrium_uniqueness_scan": uniqueness_scan(),
        },
        "counterexamples": counterexample_records(studies),
        "literature": literature_records(),
    }
    result["counterexamples"][3]["checks"]["neutral_fixed_cp_all_exact_equal"] = neutral_check["all_exact_equal"]
    result["counterexamples"][4]["absorption_all_pass"] = result["structural_checks"]["absorption"]["all_pass"]

    OUT.write_text(json.dumps(result, indent=2, sort_keys=False) + "\n")
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")
    w = result["threshold_boundary_witness"]
    print(f"threshold boundary witness: lambda*={w['threshold_exact']}, "
          f"eigenvalues={w['eigenvalues_exact']}, class={w['linearization_class']}")
    print("parameter sets:", ", ".join(studies))
    for name, rec in studies.items():
        print(f"  {name}: lambda*={rec['lambda_star_exact']} ({rec['lambda_star_float']:.6g}), "
              f"regime={rec['threshold_regime']}, E1(16)={rec['exact_finite_N_summary']['E1_float_N16']:.6g}, "
              f"CP_E1(16)={rec['exact_finite_N_summary']['fixed_cp_E1_float_N16']:.6g}")


if __name__ == "__main__":
    main()
