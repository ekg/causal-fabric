"""Independent self-checker for Round 3 F5 results (f5_results.json).

Recomputes exact symbolic identities with sympy, independently assembles the
lumped N=6 (and selected N=10) absorption-time systems from the model
definition, and cross-checks every stored exact threshold/equilibrium/control
claim.  Exits 0 on PASS.
"""
from __future__ import annotations

import json
import math
from fractions import Fraction
from pathlib import Path

import sympy as sp

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "f5_results.json"

CHECKS = []
ERRORS = []


def check(name: str, cond: bool, detail: str = "") -> None:
    CHECKS.append(name)
    if not cond:
        ERRORS.append(f"{name}: {detail}")
        print(f"FAIL {name} {detail}")
    else:
        print(f"ok   {name}")


# ---------------------------------------------------------------------------
# Independent exact finite-state assembly (fresh code from model definition)
# ---------------------------------------------------------------------------

def fresh_transitions(N: int, a: int, b: int, lam, beta, gamma, omega, dA, dB):
    A = a + b
    F = N - a - 2 * b
    out = []

    def add(a2, b2, rate):
        if rate:
            out.append(((a2, b2), rate))

    if A > 0 and F > 0:
        add(a + 1, b, lam * Fraction(A * F, N))
    if A > 0 and b > 0:
        add(a + 2, b - 1, lam * Fraction(A * b, N))
    if a > 0 and F > 0:
        add(a - 1, b + 1, beta * Fraction(a * F, N))
    if b > 0:
        add(a + 2, b - 1, gamma * b)
        add(a + 1, b - 1, omega * b)
        add(a, b - 1, dB * b)
    if a > 0:
        add(a - 1, b, dA * a)
    agg = {}
    for s, r in out:
        agg[s] = agg.get(s, Fraction(0)) + r
    return list(agg.items())


def fresh_states(N: int):
    return [(a, b) for a in range(N + 1) for b in range((N - a) // 2 + 1)]


def fresh_E1(N: int, lam, beta, gamma, omega, dA, dB) -> Fraction:
    states = [s for s in fresh_states(N) if s != (0, 0)]
    idx = {s: i for i, s in enumerate(states)}
    m = len(states)
    A = [[Fraction(0)] * m for _ in range(m)]
    rhs = [Fraction(1)] * m
    for s in states:
        i = idx[s]
        diag = Fraction(0)
        for t, r in fresh_transitions(N, *s, lam, beta, gamma, omega, dA, dB):
            diag += r
            if t != (0, 0):
                A[i][idx[t]] -= r
        A[i][i] += diag
    # fresh Gaussian elimination over Q
    aug = [A[i] + [rhs[i]] for i in range(m)]
    for c in range(m):
        p = next(r for r in range(c, m) if aug[r][c] != 0)
        if p != c:
            aug[c], aug[p] = aug[p], aug[c]
        inv = Fraction(1) / aug[c][c]
        aug[c] = [v * inv for v in aug[c]]
        for r in range(m):
            if r != c and aug[r][c] != 0:
                f = aug[r][c]
                aug[r] = [aug[r][k] - f * aug[c][k] for k in range(m + 1)]
    return aug[idx[(1, 0)]][m]


def fresh_cp_E1(N: int, c: Fraction) -> Fraction:
    D = [Fraction(0)] * (N + 1)
    D[N] = Fraction(1, N)
    for k in range(N - 1, 0, -1):
        D[k] = Fraction(1, k) + (c / N) * (N - k) * D[k + 1]
    E = [Fraction(0)] * (N + 1)
    for k in range(1, N + 1):
        E[k] = E[k - 1] + D[k]
    return E[1]


def frac(s: str) -> Fraction:
    if "/" in s:
        n, d = s.split("/")
        return Fraction(int(n), int(d))
    return Fraction(int(s))


# ---------------------------------------------------------------------------
# Independent symbolic checks
# ---------------------------------------------------------------------------

def symbolic_checks(r: dict) -> None:
    lam, beta, gamma, omega, dA, dB = sp.symbols(
        "lam beta gamma omega dA dB", positive=True)
    x, z = sp.symbols("x z")
    A = x + z
    F = 1 - x - 2 * z
    xp = lam * A * F - beta * x * F - dA * x + (2 * gamma + omega) * z + 2 * lam * A * z
    zp = beta * x * F - (gamma + omega + dB) * z - lam * A * z
    J = sp.Matrix([[sp.diff(xp, x), sp.diff(xp, z)],
                   [sp.diff(zp, x), sp.diff(zp, z)]])
    J0 = J.subs({x: 0, z: 0})
    q = gamma + omega + dB
    th = (dA * q + beta * (dB - gamma)) / (beta + q)
    check("sym_empty_det_vanishes_at_threshold", sp.simplify(J0.det().subs(lam, th)) == 0)
    check("sym_det_factor_identity", sp.simplify(J0.det() + (beta + q) * (lam - th)) == 0)
    shift = beta * (dB - gamma - dA) / (beta + q)
    check("sym_threshold_shift_identity", sp.simplify(th - dA - shift) == 0)
    check("sym_neutral_line_identity", sp.simplify(th.subs(dB, dA + gamma) - dA) == 0)
    dth = q * (dB - gamma - dA) / (beta + q) ** 2
    check("sym_threshold_beta_derivative", sp.simplify(sp.diff(th, beta) - dth) == 0)
    # trace at threshold strictly negative through explicit identity
    ident = -(beta**2 + beta * q + dA * beta + q**2) - beta * (q - (dB - gamma))
    num_shift = sp.expand(sp.together(th - (beta + dA + q)).as_numer_denom()[0])
    check("sym_trace_at_threshold_negative_identity",
          sp.simplify(num_shift - ident) == 0)

    # F2 quadratic pairing recap independent check
    l2, d2, b2, o2, a2 = sp.symbols("l2 d2 b2 o2 a2", positive=True)
    x2, y2 = sp.symbols("x2 y2")
    A2 = x2 + 2 * y2
    fx = l2 * A2 * (1 - A2) - a2 * x2 - b2 * x2**2 + 2 * (o2 + d2) * y2
    fy = b2 * x2**2 / 2 - (o2 + 2 * d2) * y2
    J2 = sp.Matrix([[sp.diff(fx, x2), sp.diff(fx, y2)],
                    [sp.diff(fy, x2), sp.diff(fy, y2)]]).subs({x2: 0, y2: 0})
    check("sym_F2_threshold_lambda_eq_a2",
          sp.simplify(J2.det() - (a2 - l2) * (o2 + 2 * d2)) == 0)
    dAdt = sp.simplify(fx + 2 * fy)
    check("sym_F2_neutral_deltaD_eq_deltaA",
          sp.simplify(dAdt.subs(d2, a2) - (l2 * A2 * (1 - A2) - a2 * A2)) == 0)

    # numeric rational spot-checks of threshold formula vs determinant
    for vals in [
        {lam: sp.Rational(0), beta: sp.Rational(10), gamma: sp.Rational(5), omega: sp.Rational(0), dA: sp.Rational(1), dB: sp.Rational(1)},
        {lam: sp.Rational(4, 5), beta: sp.Rational(10), gamma: sp.Rational(0), omega: sp.Rational(0), dA: sp.Rational(1), dB: sp.Rational(1, 2)},
        {lam: sp.Rational(2), beta: sp.Rational(10), gamma: sp.Rational(1), omega: sp.Rational(0), dA: sp.Rational(1), dB: sp.Rational(5)},
    ]:
        thv = (vals[dA] * (vals[gamma] + vals[omega] + vals[dB])
               + vals[beta] * (vals[dB] - vals[gamma])) / (
               vals[beta] + vals[gamma] + vals[omega] + vals[dB])
        detv = J0.det().subs({lam: thv, **{k: v for k, v in vals.items() if k != lam}})
        check(f"num_det_zero_at_threshold_{vals[lam]}", sp.simplify(detv) == 0)


def main() -> None:
    r = json.loads(RESULTS.read_text())

    symbolic_checks(r)

    # parameter study exact thresholds and fresh finite-N recomputation
    studies = r["parameter_studies"]
    for name, rec in studies.items():
        pe = {k: frac(v) for k, v in rec["params_exact"].items()}
        q = pe["gamma"] + pe["omega"] + pe["delta_B"]
        th = (pe["delta_A"] * q + pe["beta"] * (pe["delta_B"] - pe["gamma"])) / (
            pe["beta"] + q)
        check(f"threshold_exact_{name}", frac(rec["lambda_star_exact"]) == th,
              f"{rec['lambda_star_exact']} vs {th}")
        e1_fresh = fresh_E1(6, pe["lam"], pe["beta"], pe["gamma"], pe["omega"], pe["delta_A"], pe["delta_B"])
        check(f"fresh_E1_N6_{name}",
              e1_fresh == frac(rec["exact_finite_N_table"]["6"]["E1_exact"]),
              f"fresh {e1_fresh} vs stored {rec['exact_finite_N_table']['6']['E1_exact']}")
        # fixed-CP comparison table consistency
        cp = fresh_cp_E1(6, pe["lam"] / pe["delta_A"]) / pe["delta_A"]
        check(f"fresh_CP_N6_{name}",
              cp == frac(rec["exact_finite_N_table"]["6"]["fixed_cp_E1_exact"]))

    # extra fresh N=10 for one non-neutral and one neutral set
    for name in ("zero_baseline_survival", "neutral_fixed_cp_beta_positive"):
        rec = studies[name]
        pe = {k: frac(v) for k, v in rec["params_exact"].items()}
        e10 = fresh_E1(10, pe["lam"], pe["beta"], pe["gamma"], pe["omega"], pe["delta_A"], pe["delta_B"])
        check(f"fresh_E1_N10_{name}",
              e10 == frac(rec["exact_finite_N_table"]["10"]["E1_exact"]))

    # neutral lines / controls
    check("neutral_fixed_cp_all_exact_equal",
          r["structural_checks"]["neutral_control"]["all_exact_equal"] is True)
    check("neutral_fixed_cp_mismatches_zero",
          all(c["mismatches"] == 0 for c in r["structural_checks"]["neutral_control"]["checks"]))
    check("beta_zero_reduction_exact",
          r["structural_checks"]["beta_zero_reduction"]["all_exact_equal"] is True)
    check("neutral_line_gamma_lambda_star_1",
          frac(studies["neutral_line_gamma_positive"]["lambda_star_exact"]) == 1)
    check("neutral_fixed_cp_lambda_star_1",
          frac(studies["neutral_fixed_cp_beta_positive"]["lambda_star_exact"]) == 1)

    # micro checks
    mv = r["structural_checks"]["micro_verification"]
    check("micro_lumpability_all",
          all(c["lumpable"] and c["covers_all_lumped_states"] for c in mv["lumpability_checks"]))
    check("micro_exact_E_equals_lumped", mv["micro_exact_E1_N4"]["equal"] is True)
    check("drift_identity_exact",
          r["structural_checks"]["drift_identity"]["exact_equality"] is True
          and r["structural_checks"]["drift_identity"]["max_abs_difference"] == "0")
    check("absorption_all_states", r["structural_checks"]["absorption"]["all_pass"] is True)
    scan = r["structural_checks"]["linear_equilibrium_uniqueness_scan"]
    check("linear_scan_max_one_admissible_equilibrium",
          scan["max_admissible_positive_equilibria"] <= 1
          and scan["multiplicity_examples"] == [],
          str(scan))

    # zero baseline exact rational equilibrium recomputation
    z = studies["zero_baseline_survival"]
    pe = {k: frac(v) for k, v in z["params_exact"].items()}
    x0 = frac(z["exact_equilibrium"]["x"])
    z0 = frac(z["exact_equilibrium"]["z"])
    A = x0 + z0
    F = 1 - x0 - 2 * z0
    dx = pe["lam"] * A * F + 2 * pe["lam"] * A * z0 - pe["beta"] * x0 * F - pe["delta_A"] * x0 + (2 * pe["gamma"] + pe["omega"]) * z0
    dz = pe["beta"] * x0 * F - pe["lam"] * A * z0 - (pe["gamma"] + pe["omega"] + pe["delta_B"]) * z0
    check("zero_baseline_eq_residual", dx == 0 and dz == 0, f"dx={dx} dz={dz}")
    check("zero_baseline_eq_stable_signs",
          frac(z["exact_equilibrium"]["jacobian_trace_exact"]) < 0
          and frac(z["exact_equilibrium"]["jacobian_det_exact"]) > 0)

    # harmful feedback counterexample
    h = studies["harmful_feedback_raises_threshold"]
    check("harmful_lambda_star_23_8", frac(h["lambda_star_exact"]) == Fraction(23, 8))
    check("harmful_empty_stable", h["empty_state_stable"] is True)
    check("harmful_no_positive_equilibrium", len(h["ode_equilibria_diagnostic"]) == 0)
    n6 = h["exact_finite_N_table"]["6"]
    n16 = h["exact_finite_N_table"]["16"]
    check("harmful_bud_E1_decreasing_N6_to_N16",
          n6["E1_float"] > n16["E1_float"])
    check("harmful_fixed_cp_E1_increasing_N6_to_N16",
          n6["fixed_cp_E1_float"] < n16["fixed_cp_E1_float"])

    # zero-baseline E1 grows dramatically vs fixed CP=1
    zb = studies["zero_baseline_survival"]
    check("zero_baseline_fixed_cp_E1_is_1",
          zb["exact_finite_N_table"]["16"]["fixed_cp_E1_exact"] == "1")
    check("zero_baseline_bud_E1_growth",
          zb["exact_finite_N_table"]["16"]["E1_float"] > 100 * zb["exact_finite_N_table"]["6"]["E1_float"])

    # parameter study diagnostic consistency: positive imaginary parts zero
    for name, rec in studies.items():
        ok = True
        for eq in rec["ode_equilibria_diagnostic"]:
            if any(abs(v) > 1e-6 for v in eq["eigenvalues_imag"]):
                ok = False
        check(f"equilibria_real_eigs_{name}", ok)

    print(f"\nCHECKS {len(CHECKS)} ERRORS {len(ERRORS)}")
    if ERRORS:
        print("\n".join(ERRORS))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
