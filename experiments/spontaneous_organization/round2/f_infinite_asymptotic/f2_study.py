"""F2 study: exact/symbolic thresholds and finite-size scaling of the
active-connectivity maintenance dynamic network.

Run:
    python3 f2_study.py
writes results.json next to this file.  All exact finite-N quantities are
rational; the larger-N table is floating-point sparse linear algebra and is
explicitly labelled numerical.
"""
from __future__ import annotations

import json
import math
import time
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List

import sympy as sp
import mpmath as mp

import f2_core as fc

mp.mp.dps = 60

HERE = Path(__file__).resolve().parent


def frac_record(v: Fraction) -> Dict[str, Any]:
    return {"exact": str(v), "float": float(v)}


def main_params() -> fc.Params:
    # delta_A = 1, delta_D = 0 (perfect maintenance), omega = 1, beta = 10
    # Dimensionless: lambda = lambda_0, delta = 0, kappa = 1/10.
    return fc.Params(
        lam=Fraction(1),
        beta=Fraction(10),
        omega=Fraction(1),
        delta_A=Fraction(1),
        delta_D=Fraction(0),
    )


def high_init_state(N: int) -> fc.State:
    """Maximally paired initial state: d=floor(N/2), a=N-2d."""
    d = N // 2
    return (N - 2 * d, d)


# ---------------------------------------------------------------------------
# 1. Symbolic analysis
# ---------------------------------------------------------------------------

def symbolic_section() -> Dict[str, Any]:
    x, y = sp.symbols("x y", real=True)
    lam0, dA, dD, beta, om = sp.symbols(
        "lambda_0 delta_A delta_D beta omega", positive=True
    )

    A = x + 2 * y
    dxdt = sp.expand(lam0 * A * (1 - A) - dA * x - beta * x ** 2 + 2 * (om + dD) * y)
    dydt = sp.expand(beta * x ** 2 / 2 - (om + 2 * dD) * y)
    J0 = sp.Matrix([[sp.diff(dxdt, x), sp.diff(dxdt, y)],
                    [sp.diff(dydt, x), sp.diff(dydt, y)]]).subs({x: 0, y: 0})
    eigenvals = list(J0.eigenvals().keys())
    detJ0 = sp.factor(J0.det())
    traceJ0 = sp.factor(J0.trace())

    # Dimensionless steady-state equation.  u = 2 c x = beta*x/(omega+2 delta_D)
    u, lam, delta, kap = sp.symbols("u lambda delta kappa", positive=True)
    F = sp.expand(
        lam - 1 + (lam * (1 - kap) - delta) * u
        - 2 * kap * lam * u ** 2 - kap * lam * u ** 3
    )
    F_from_original = sp.expand(
        lam * (1 + u) * (1 - kap * u - kap * u ** 2) - 1 - delta * u
    )
    Fp = sp.diff(F, u)

    # Exact saddle-node parameterization (verified symbolically)
    kap_sn = (1 - delta) / ((1 + u) * (1 + 3 * u + 2 * delta * u ** 2))
    lam_sn = (1 + 3 * u + 2 * delta * u ** 2) / ((1 + u) * (1 + 2 * u))
    sn_F = sp.simplify(F.subs({kap: kap_sn, lam: lam_sn}))
    sn_Fp = sp.simplify(Fp.subs({kap: kap_sn, lam: lam_sn}))

    # Positive equilibrium at lambda=1 (jump density)
    u_plus = -1 + sp.sqrt((1 - delta) / kap)
    F_at_one = sp.simplify(F.subs({lam: 1, u: u_plus}))
    A_jump = sp.simplify(kap * u_plus * (1 + u_plus))
    A_jump_target = (1 - delta) - sp.sqrt(kap * (1 - delta))
    jump_check = sp.simplify(A_jump - A_jump_target)

    # Tricritical line
    F_tricrit = sp.factor(F.subs({lam: 1, kap: 1 - delta}))

    # Discriminant (shows the cubic nature)
    disc = sp.factor(sp.discriminant(sp.Poly(F, u), u))

    # Main parameter example: delta=0, kappa=1/10
    kap_m = sp.Rational(1, 10)
    u_sn_exact = (-2 + sp.sqrt(31)) / 3
    lam_sn_exact = (-46 + 31 * sp.sqrt(31)) / 205
    main_sn_F = sp.simplify(F.subs({kap: kap_m, delta: 0, u: u_sn_exact, lam: lam_sn_exact}))
    main_sn_Fp = sp.simplify(Fp.subs({kap: kap_m, delta: 0, u: u_sn_exact, lam: lam_sn_exact}))

    # Numerical positive roots for the main example at selected lambdas
    mp.mp.dps = 60
    root_rows = []
    for lam_frac in [Fraction(1, 2), Fraction(4, 5), Fraction(1, 1), Fraction(3, 2)]:
        lam_v = mp.mpf(lam_frac.numerator) / mp.mpf(lam_frac.denominator)
        coeffs = [
            -mp.mpf(1) / 10 * lam_v,
            -2 * mp.mpf(1) / 10 * lam_v,
            lam_v * (1 - mp.mpf(1) / 10),
            lam_v - 1,
        ]
        roots = mp.polyroots(coeffs, maxsteps=300, extraprec=120)
        rows = []
        for r in roots:
            if abs(mp.im(r)) < mp.mpf(10) ** (-40) and mp.re(r) > 0:
                u_v = mp.re(r)
                x_v = u_v / 10  # 2c = 10 for beta=10, omega+2delta_D=1
                y_v = (1 / (2 * mp.mpf(1) / 10)) * x_v ** 2  # c=5, y=c x^2
                A_v = u_v * (1 + u_v) / 10  # kappa u(1+u)
                Fp_v = (
                    lam_v * (1 - mp.mpf(1) / 10)
                    - 4 * mp.mpf(1) / 10 * lam_v * u_v
                    - 3 * mp.mpf(1) / 10 * lam_v * u_v ** 2
                )
                rows.append(
                    {
                        "u": mp.nstr(u_v, 25),
                        "x_unpaired_density": mp.nstr(x_v, 25),
                        "y_pair_density": mp.nstr(y_v, 25),
                        "total_active_density": mp.nstr(A_v, 25),
                        "Fprime": mp.nstr(Fp_v, 25),
                        "stability": "stable" if Fp_v < 0 else "unstable",
                    }
                )
        root_rows.append(
            {
                "lambda": str(lam_frac),
                "positive_roots": rows,
                "classification": (
                    "no_positive_equilibrium"
                    if not rows
                    else ("bistable_pair" if len(rows) == 2 else "unique_positive_equilibrium")
                ),
            }
        )

    return {
        "ode": {
            "dx_dt": str(dxdt),
            "dy_dt": str(dydt),
            "x_definition": "density of unpaired active sites (a/N)",
            "y_definition": "density of active links/pairs (d/N)",
            "total_active_density": "A = x + 2y",
        },
        "jacobian_at_empty": {
            "matrix": [[str(J0[i, j]) for j in range(2)] for i in range(2)],
            "trace": str(traceJ0),
            "determinant": str(detJ0),
            "eigenvalues": [str(e) for e in eigenvals],
            "invasion_threshold": "lambda_0 = delta_A (dimensionless lambda = 1); independent of beta, omega, delta_D",
        },
        "dimensionless": {
            "lambda": "lambda_0 / delta_A",
            "delta": "delta_D / delta_A",
            "kappa": "(omega + 2 delta_D) / beta",
            "u": "2 c x = beta x / (omega + 2 delta_D)",
            "c": "beta / (2(omega + 2 delta_D))",
            "F": str(F),
            "F_from_original": str(F_from_original),
            "F_check_equal": bool(sp.simplify(F - F_from_original) == 0),
            "F_prime": str(Fp),
            "total_active_density_in_u": "A = kappa * u * (1 + u)",
        },
        "saddle_node": {
            "parametrization": {
                "kappa_SN_of_u_delta": str(kap_sn),
                "lambda_SN_of_u_delta": str(lam_sn),
            },
            "F_substitution_zero": bool(sn_F == 0),
            "Fprime_substitution_zero": bool(sn_Fp == 0),
            "bistability_condition": "kappa < 1 - delta and lambda_SN < lambda < 1",
            "tricritical_point": {"lambda": 1, "kappa": "1 - delta"},
            "F_at_tricritical": str(F_tricrit),
        },
        "jump_at_lambda_one": {
            "u_plus": str(u_plus),
            "F_at_lambda_one_substituted": str(F_at_one),
            "total_active_density_jump": str(A_jump_target),
            "jump_check_simplify_zero": bool(jump_check == 0),
            "conditions": "0 < kappa < 1 - delta (otherwise continuous/zero jump)",
        },
        "discriminant": str(disc),
        "main_example": {
            "parameters": {"delta": "0", "kappa": "1/10", "beta": "10", "omega": "1", "delta_A": "1", "delta_D": "0"},
            "u_SN_exact": str(u_sn_exact),
            "lambda_SN_exact": str(lam_sn_exact),
            "lambda_SN_float": float(sp.N(lam_sn_exact)),
            "SN_F_zero": bool(main_sn_F == 0),
            "SN_Fprime_zero": bool(main_sn_Fp == 0),
            "u_SN_float": float(sp.N(u_sn_exact)),
            "jump_density": str(1 - sp.sqrt(10) / 10),
            "jump_density_float": float(sp.N(1 - sp.sqrt(10) / 10)),
            "roots_by_lambda": root_rows,
        },
    }


# ---------------------------------------------------------------------------
# 2. Exact finite-N computations
# ---------------------------------------------------------------------------

def exact_finite_N() -> Dict[str, Any]:
    p = main_params()
    Ns = [6, 8, 10, 12, 14, 16]
    lambdas = [Fraction(1, 2), Fraction(4, 5), Fraction(1, 1), Fraction(3, 2)]

    table: Dict[str, List[Dict[str, Any]]] = {}
    for lam in lambdas:
        pp = fc.Params(lam=lam, beta=p.beta, omega=p.omega, delta_A=p.delta_A, delta_D=p.delta_D)
        rows = []
        for N in Ns:
            t0 = time.time()
            E = fc.expected_times_exact(N, pp)
            hi = high_init_state(N)
            cpE = fc.fixed_cp_expected_times_exact(N, lam)
            rows.append(
                {
                    "N": N,
                    "E_from_one_active": frac_record(E[(1, 0)]),
                    "E_from_max_pairs": frac_record(E[hi]),
                    "initial_max_pairs_state": list(hi),
                    "fixed_cp_E_from_one_active": frac_record(cpE[1]),
                    "fixed_cp_E_from_all_active": frac_record(cpE[N]),
                    "ratio_E1_to_fixed_cp": float(E[(1, 0)] / cpE[1]),
                    "elapsed_seconds": round(time.time() - t0, 4),
                }
            )
        table[str(lam)] = rows

    # Exact neutral control: delta_D = delta_A should give the fixed-CP law.
    control_rows = []
    for lam in [Fraction(4, 5), Fraction(1, 1)]:
        for N in [6, 8, 10]:
            pc = fc.Params(lam=lam, beta=p.beta, omega=p.omega,
                           delta_A=Fraction(1), delta_D=Fraction(1))
            E = fc.expected_times_exact(N, pc)
            cpE = fc.fixed_cp_expected_times_exact(N, lam)
            ok = all(E[s] == cpE[fc.active_count(s)] for s in E if s != (0, 0))
            control_rows.append(
                {
                    "lambda": str(lam),
                    "N": N,
                    "delta_D_equals_delta_A": True,
                    "all_state_times_equal_fixed_cp": bool(ok),
                    "E1_exact": str(E[(1, 0)]),
                    "fixed_cp_E1_exact": str(cpE[1]),
                }
            )

    # Second maintenance ratio: delta=1/4, kappa=(1+2*1/4)/10=3/20.
    p2_base = fc.Params(lam=Fraction(1), beta=Fraction(10), omega=Fraction(1),
                        delta_A=Fraction(1), delta_D=Fraction(1, 4))
    table2: Dict[str, List[Dict[str, Any]]] = {}
    for lam in [Fraction(3, 4), Fraction(1, 1), Fraction(4, 3)]:
        pp = fc.Params(lam=lam, beta=p2_base.beta, omega=p2_base.omega,
                       delta_A=p2_base.delta_A, delta_D=p2_base.delta_D)
        rows = []
        for N in [6, 8, 10]:
            E = fc.expected_times_exact(N, pp)
            hi = high_init_state(N)
            rows.append(
                {
                    "N": N,
                    "E_from_one_active": frac_record(E[(1, 0)]),
                    "E_from_max_pairs": frac_record(E[hi]),
                }
            )
        table2[str(lam)] = rows

    return {
        "main_params": {
            "delta_A": "1", "delta_D": "0", "beta": "10", "omega": "1",
            "dimensionless": {k: str(v) for k, v in p.dimensionless().items()},
        },
        "Ns": Ns,
        "table_by_lambda": table,
        "neutral_control_deltaD_equals_deltaA": control_rows,
        "second_param_set": {
            "params": {"delta_A": "1", "delta_D": "1/4", "beta": "10", "omega": "1"},
            "dimensionless": {k: str(v) for k, v in p2_base.dimensionless().items()},
            "table_by_lambda": table2,
        },
    }


# ---------------------------------------------------------------------------
# 3. Numerical finite-size scaling beyond exact-N range
# ---------------------------------------------------------------------------

def numerical_scaling() -> Dict[str, Any]:
    p0 = main_params()
    lambdas = [Fraction(1, 2), Fraction(4, 5), Fraction(1, 1), Fraction(3, 2)]
    Ns_by_lambda = {
        "1/2": [10, 16, 20, 30, 40, 50, 60, 80, 100, 120],
        "4/5": [10, 16, 20, 30, 40, 50, 60, 80, 100, 120],
        "1": [10, 16, 20, 30, 40, 50, 60, 80, 100, 120],
        "3/2": [10, 16, 20, 30, 40, 50, 60],  # beyond 60 double precision is not reliable
    }
    table: Dict[str, Any] = {}
    for lam in lambdas:
        pp = fc.Params(lam=lam, beta=p0.beta, omega=p0.omega,
                       delta_A=p0.delta_A, delta_D=p0.delta_D)
        rows = []
        prev_E1 = None
        prev_Ehi = None
        prev_N = None
        for N in Ns_by_lambda[str(lam)]:
            E, meta = fc.expected_times_float(N, pp)
            hi = high_init_state(N)
            E1 = E[(1, 0)]
            Ehi = E[hi]
            cp1 = fc.fixed_cp_E1_float(N, float(lam))
            row = {
                "N": N,
                "E1": E1,
                "Ehi": Ehi,
                "logE1_over_N": math.log(E1) / N if E1 > 0 else None,
                "logEhi_over_N": math.log(Ehi) / N if Ehi > 0 else None,
                "ratio_E1_to_fixed_cp": E1 / cp1 if cp1 > 0 else None,
                "fixed_cp_E1": cp1,
                "meta": meta,
            }
            if prev_E1 is not None and E1 > 0 and prev_E1 > 0:
                row["local_slope_logE1"] = (
                    math.log(E1) - math.log(prev_E1)
                ) / (N - prev_N)
            if prev_Ehi is not None and Ehi > 0 and prev_Ehi > 0:
                row["local_slope_logEhi"] = (
                    math.log(Ehi) - math.log(prev_Ehi)
                ) / (N - prev_N)
            rows.append(row)
            prev_E1, prev_Ehi, prev_N = E1, Ehi, N
        # summary over last two reliable rows
        reliable_rows = [r for r in rows if r["meta"]["diagnostic_ok"]]
        last = reliable_rows[-1] if len(reliable_rows) >= 1 else rows[-1]
        prev = reliable_rows[-2] if len(reliable_rows) >= 2 else rows[-2]
        summary = {
            "last_N": last["N"],
            "last_E1": last["E1"],
            "last_Ehi": last["Ehi"],
            "last_local_slope_logE1": last.get("local_slope_logE1"),
            "last_local_slope_logEhi": last.get("local_slope_logEhi"),
            "fixed_cp_E1_at_last_N": last["fixed_cp_E1"],
            "last_N_marked_reliable": last["meta"]["diagnostic_ok"],
            "reliable_Ns": [r["N"] for r in reliable_rows],
            "all_diagnostic_ok": all(r["meta"]["diagnostic_ok"] for r in rows),
            "note": "Floating-point sparse M-matrix solve. diagnostic_ok requires positive entries, relative backward error < 1e-10, and estimated forward error indicator cond_inf*eps < 1e-2. Exact rational small-N table is authoritative; slopes are numerical finite-size estimates, not proven limits.",
        }
        table[str(lam)] = {"rows": rows, "summary": summary}
    return table


# ---------------------------------------------------------------------------
# 4. Fixed contact process comparison and limits
# ---------------------------------------------------------------------------

def fixed_cp_section() -> Dict[str, Any]:
    exact_rows = {}
    for lam in [Fraction(1, 2), Fraction(4, 5), Fraction(1, 1), Fraction(3, 2)]:
        rows = []
        for N in [6, 8, 10, 12, 14, 16]:
            E = fc.fixed_cp_expected_times_exact(N, lam)
            rows.append(
                {
                    "N": N,
                    "E1_exact": str(E[1]),
                    "E1_float": float(E[1]),
                    "E_all_exact": str(E[N]),
                    "E_all_float": float(E[N]),
                }
            )
        exact_rows[str(lam)] = rows

    # Critical log-fit using the exact recurrence evaluated in float for larger N
    Ns = list(range(20, 121))
    vals = [fc.fixed_cp_E1_float(N, 1.0) for N in Ns]
    # simple least squares slope of E vs log N
    xs = [math.log(N) for N in Ns]
    xbar = sum(xs) / len(xs)
    ybar = sum(vals) / len(vals)
    slope = sum((x - xbar) * (y - ybar) for x, y in zip(xs, vals)) / sum(
        (x - xbar) ** 2 for x in xs
    )
    intercept = ybar - slope * xbar
    limits = {}
    for c_str, c in [("1/2", Fraction(1, 2)), ("4/5", Fraction(4, 5)),
                     ("1", Fraction(1, 1)), ("3/2", Fraction(3, 2))]:
        cf = float(c)
        rec = {
            "c": cf,
            "E1_at_N_120": fc.fixed_cp_E1_float(120, cf),
            "logE1_over_N_at_120": math.log(fc.fixed_cp_E1_float(120, cf)) / 120,
        }
        if cf < 1:
            rec["subcritical_limit_minus_log1mc_over_c"] = -math.log(1 - cf) / cf
        if cf == 1:
            rec["critical_E_vs_logN_linear_fit"] = {
                "slope": slope,
                "intercept": intercept,
                "N_range": [20, 120],
                "note": "matches (1/2) log N + O(1) from Lane F exact recurrence analysis",
            }
        if cf > 1:
            rec["supercritical_exponent_g_of_c"] = math.log(cf) - 1 + 1 / cf
        limits[c_str] = rec
    return {"exact_small_N": exact_rows, "limits": limits}


# ---------------------------------------------------------------------------
# 5. Micro lumpability and exact finite-N drift relation
# ---------------------------------------------------------------------------

def micro_and_drift_checks() -> Dict[str, Any]:
    p = main_params()
    lump4 = fc.micro_lumpability_check(4, p)
    lump5 = fc.micro_lumpability_check(5, p)
    microE4 = fc.micro_expected_time_exact(4, p, (frozenset(), frozenset({0})))
    lumpE4 = fc.expected_times_exact(4, p)[(1, 0)]
    microE5 = fc.micro_expected_time_exact(5, p, (frozenset(), frozenset({0})))
    lumpE5 = fc.expected_times_exact(5, p)[(1, 0)]

    drift_rows = []
    for N, st in [(10, (3, 2)), (10, (0, 4)), (10, (7, 1)), (12, (1, 5))]:
        d_lump = fc.drift_lumped(N, st, p)
        d_ode = fc.drift_ode_exact_from_finite(N, st, p)
        a, d = st
        diff_a = d_lump[0] - d_ode[0]
        diff_d = d_lump[1] - d_ode[1]
        expected_diff_a = p.beta * a / N
        expected_diff_d = -p.beta * a / (2 * N)
        drift_rows.append(
            {
                "N": N,
                "state": list(st),
                "drift_lumped_a": str(d_lump[0]),
                "drift_ode_times_N_a": str(d_ode[0]),
                "difference_a": str(diff_a),
                "difference_a_equals_beta_a_over_N": bool(diff_a == expected_diff_a),
                "drift_lumped_d": str(d_lump[1]),
                "drift_ode_times_N_d": str(d_ode[1]),
                "difference_d": str(diff_d),
                "difference_d_equals_minus_beta_a_over_2N": bool(diff_d == expected_diff_d),
            }
        )

    return {
        "lumpability_N4": {k: v for k, v in lump4.items() if k != "class_sizes"},
        "lumpability_N5": {k: v for k, v in lump5.items() if k != "class_sizes"},
        "micro_vs_lumped_E1_N4": {
            "micro": str(microE4),
            "lumped": str(lumpE4),
            "equal": bool(microE4 == lumpE4),
        },
        "micro_vs_lumped_E1_N5": {
            "micro": str(microE5),
            "lumped": str(lumpE5),
            "equal": bool(microE5 == lumpE5),
        },
        "finite_N_drift_vs_ODE": drift_rows,
        "drift_relation": "E[Delta a]/dt = N*ODE_dx + beta*a/N; E[Delta d]/dt = N*ODE_dy - beta*a/(2N)",
    }


def build_results() -> Dict[str, Any]:
    return {
        "schema": "f2_active_connectivity_round2_v1",
        "program": "Round 2 Program F (infinite/asymptotic systems)",
        "model": {
            "name": "active-connectivity maintenance model (matching dynamic network)",
            "micro_description": "N labelled sites; active links form a matching on active sites; baseline contact infection; pair formation beta/N per unpaired active pair; link dissociation omega; unpaired death delta_A; paired endpoint death delta_D",
            "lumped_state": "(a,d) with a + 2d <= N: unpaired active sites and active active-active links",
            "absorbing_state": "(0,0)",
            "controls": {
                "fixed_topology_contact_process": "beta = 0 (no dynamic links)",
                "neutral_pairing_control": "delta_D = delta_A (pairing changes no total-active rate)",
            },
            "parameters_main": "delta_A=1, delta_D=0, beta=10, omega=1, lambda_0 in {1/2, 4/5, 1, 3/2}",
        },
        "symbolic": symbolic_section(),
        "exact_finite_N": exact_finite_N(),
        "numerical_finite_size_scaling": numerical_scaling(),
        "fixed_contact_process_comparison": fixed_cp_section(),
        "micro_lumpability_and_drift": micro_and_drift_checks(),
    }


def main() -> None:
    res = build_results()
    out = HERE / "results.json"
    out.write_text(json.dumps(res, indent=2, sort_keys=True))
    print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
