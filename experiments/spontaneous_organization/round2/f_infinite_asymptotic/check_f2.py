"""Self-checker for the F2 active-connectivity study.

Verifies results.json against the declared model, symbolic identities, exact
rational finite-N values, exact micro-network lumpability, fixed-CP controls,
finite-N drift relation, and numerical reliability flags.

Run:
    python3 check_f2.py [--json]
Exit status 0 iff all checks pass.
"""
from __future__ import annotations

import json
import math
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Tuple

import sympy as sp

import f2_core as fc

HERE = Path(__file__).resolve().parent


def frac(s: str) -> Fraction:
    return Fraction(s)


class Checker:
    def __init__(self, results: Dict[str, Any]):
        self.r = results
        self.checks: List[Dict[str, Any]] = []

    def add(self, name: str, ok: bool, detail: str = "") -> None:
        self.checks.append({"name": name, "passed": bool(ok), "detail": detail})

    # ------------------------------------------------------------------
    def check_schema(self) -> None:
        required = [
            "schema", "program", "model", "symbolic", "exact_finite_N",
            "numerical_finite_size_scaling", "fixed_contact_process_comparison",
            "micro_lumpability_and_drift",
        ]
        self.add("schema_keys", all(k in self.r for k in required),
                 f"missing={[k for k in required if k not in self.r]}")

    def check_symbolic(self) -> None:
        s = self.r["symbolic"]
        u = sp.Symbol("u", positive=True)
        lam = sp.Symbol("lambda", positive=True)
        delta = sp.Symbol("delta", positive=True)
        kappa = sp.Symbol("kappa", positive=True)
        sym_map = {
            sp.Symbol("u"): u,
            sp.Symbol("lambda"): lam,
            sp.Symbol("delta"): delta,
            sp.Symbol("kappa"): kappa,
        }
        F = sp.expand(
            lam - 1 + (lam * (1 - kappa) - delta) * u
            - 2 * kappa * lam * u ** 2 - kappa * lam * u ** 3
        )
        Fp = sp.diff(F, u)
        # Parse saddle-node formulas from results and retarget to our symbols
        kap_sn = sp.sympify(s["saddle_node"]["parametrization"]["kappa_SN_of_u_delta"]).subs(sym_map)
        lam_sn = sp.sympify(s["saddle_node"]["parametrization"]["lambda_SN_of_u_delta"]).subs(sym_map)
        Fsub = sp.simplify(sp.together(F.subs({kappa: kap_sn, lam: lam_sn})))
        Fpsub = sp.simplify(sp.together(Fp.subs({kappa: kap_sn, lam: lam_sn})))
        self.add("saddle_node_F_zero", Fsub == 0, str(Fsub))
        self.add("saddle_node_Fprime_zero", Fpsub == 0, str(Fpsub))
        # Jump density identity
        A_jump = sp.sympify(s["jump_at_lambda_one"]["total_active_density_jump"]).subs(sym_map)
        target = (1 - delta) - sp.sqrt(kappa * (1 - delta))
        self.add("jump_density_identity",
                 sp.simplify(sp.expand(A_jump - target)) == 0,
                 f"{A_jump} vs {target}")
        # Tricritical factor
        Ft = sp.factor(F.subs({lam: 1, kappa: 1 - delta}))
        self.add("tricritical_F_factor", sp.simplify(Ft - u ** 2 * (delta - 1) * (u + 2)) == 0,
                 str(Ft))
        # Jacobian determinant / eigenvalues (retarget to same positive symbols)
        J = s["jacobian_at_empty"]
        lam0 = sp.Symbol("lambda_0", positive=True)
        dA = sp.Symbol("delta_A", positive=True)
        dD = sp.Symbol("delta_D", positive=True)
        om = sp.Symbol("omega", positive=True)
        jmap = {
            sp.Symbol("lambda_0"): lam0,
            sp.Symbol("delta_A"): dA,
            sp.Symbol("delta_D"): dD,
            sp.Symbol("omega"): om,
        }
        det = sp.sympify(J["determinant"]).subs(jmap)
        self.add("jacobian_det_formula",
                 sp.simplify(det - (dA - lam0) * (2 * dD + om)) == 0, str(det))
        self.add("invasion_threshold_claim",
                 "lambda_0 = delta_A" in J["invasion_threshold"], J["invasion_threshold"])
        # Main exact saddle node
        me = s["main_example"]
        u_sn = sp.sympify(me["u_SN_exact"])
        lam_ex = sp.sympify(me["lambda_SN_exact"])
        kapm = sp.Rational(1, 10)
        self.add("main_SN_satisfies_F",
                 sp.simplify(F.subs({kappa: kapm, delta: 0, u: u_sn, lam: lam_ex})) == 0)
        self.add("main_SN_satisfies_Fprime",
                 sp.simplify(Fp.subs({kappa: kapm, delta: 0, u: u_sn, lam: lam_ex})) == 0)
        self.add("main_SN_float", abs(float(sp.N(lam_ex)) - me["lambda_SN_float"]) < 1e-12,
                 f"{float(sp.N(lam_ex))} vs {me['lambda_SN_float']}")

    def check_exact_finite_N(self) -> None:
        main = self.r["exact_finite_N"]["main_params"]
        self.add("main_dimensionless",
                 main["dimensionless"] == {"lambda": "1", "delta": "0", "kappa": "1/10"},
                 str(main["dimensionless"]))
        p0 = fc.Params(Fraction(1), Fraction(10), Fraction(1), Fraction(1), Fraction(0))
        lambdas = ["1/2", "4/5", "1", "3/2"]
        all_match = True
        mismatch = None
        for lam_s in lambdas:
            lam = Fraction(lam_s)
            pp = fc.Params(lam, p0.beta, p0.omega, p0.delta_A, p0.delta_D)
            for row in self.r["exact_finite_N"]["table_by_lambda"][lam_s]:
                N = row["N"]
                E = fc.expected_times_exact(N, pp)
                hi = (N - 2 * (N // 2), N // 2)
                cpE = fc.fixed_cp_expected_times_exact(N, lam)
                checks = [
                    frac(row["E_from_one_active"]["exact"]) == E[(1, 0)],
                    frac(row["E_from_max_pairs"]["exact"]) == E[hi],
                    frac(row["fixed_cp_E_from_one_active"]["exact"]) == cpE[1],
                    abs(row["E_from_one_active"]["float"] - float(E[(1, 0)])) < 1e-12,
                ]
                if not all(checks):
                    all_match = False
                    mismatch = (lam_s, N, checks)
                    break
            if not all_match:
                break
        self.add("exact_table_recomputed", all_match, str(mismatch))

        # neutral control stored and recomputed
        ctrl = self.r["exact_finite_N"]["neutral_control_deltaD_equals_deltaA"]
        ctrl_ok = True
        for row in ctrl:
            lam = Fraction(row["lambda"])
            N = row["N"]
            pc = fc.Params(lam, p0.beta, p0.omega, Fraction(1), Fraction(1))
            E = fc.expected_times_exact(N, pc)
            cpE = fc.fixed_cp_expected_times_exact(N, lam)
            ctrl_ok &= bool(row["all_state_times_equal_fixed_cp"])
            ctrl_ok &= all(E[s] == cpE[fc.active_count(s)] for s in E)
            ctrl_ok &= frac(row["E1_exact"]) == E[(1, 0)]
        self.add("neutral_control_exact", ctrl_ok)

        # second parameter set positivity and structure
        t2 = self.r["exact_finite_N"]["second_param_set"]["table_by_lambda"]
        ok2 = True
        for lam_s, rows in t2.items():
            for row in rows:
                e1 = frac(row["E_from_one_active"]["exact"])
                eh = frac(row["E_from_max_pairs"]["exact"])
                ok2 &= e1 > 0 and eh > 0 and eh >= e1
        self.add("second_param_set_positive_ordered", ok2)

    def check_micro_and_drift(self) -> None:
        p = fc.Params(Fraction(1), Fraction(10), Fraction(1), Fraction(1), Fraction(0))
        for N in (4, 5):
            lc = fc.micro_lumpability_check(N, p)
            self.add(f"micro_lumpable_N{N}", lc["lumpable"],
                     f"micro_states={lc['micro_state_count']}")
            mE = fc.micro_expected_time_exact(N, p, (frozenset(), frozenset({0})))
            lE = fc.expected_times_exact(N, p)[(1, 0)]
            self.add(f"micro_equals_lumped_E1_N{N}", mE == lE, f"{mE} vs {lE}")
        # Stored records
        md = self.r["micro_lumpability_and_drift"]
        self.add("stored_lumpability_claims",
                 md["lumpability_N4"]["lumpable"] and md["lumpability_N5"]["lumpable"])
        self.add("stored_micro_E1_claims",
                 md["micro_vs_lumped_E1_N4"]["equal"] and md["micro_vs_lumped_E1_N5"]["equal"])
        # Drift relation exact for all states of small N
        drift_ok = True
        detail = ""
        for N in (6, 8, 10):
            for st in fc.states(N):
                dl = fc.drift_lumped(N, st, p)
                do = fc.drift_ode_exact_from_finite(N, st, p)
                a, d = st
                if dl[0] - do[0] != p.beta * a / N:
                    drift_ok = False
                    detail = f"state {st}"
                    break
                if dl[1] - do[1] != -p.beta * a / (2 * N):
                    drift_ok = False
                    detail = f"state {st}"
                    break
            if not drift_ok:
                break
        self.add("finite_N_drift_ODE_relation_exact", drift_ok, detail)

    def check_numerical(self) -> None:
        num = self.r["numerical_finite_size_scaling"]
        all_ok = True
        detail = ""
        for lam_s, sec in num.items():
            rows = sec["rows"]
            summary = sec["summary"]
            # all rows marked reliable must satisfy positivity/bounds
            for row in rows:
                m = row["meta"]
                if m["diagnostic_ok"]:
                    if not (row["E1"] > 0 and row["Ehi"] > 0):
                        all_ok = False
                        detail = f"{lam_s} N{row['N']} nonpositive"
                        break
                    if not (m["relative_backward_error"] < 1e-10 and
                            m["forward_error_indicator"] < 1e-2):
                        all_ok = False
                        detail = f"{lam_s} N{row['N']} flags"
                        break
            if not all_ok:
                break
            reliable = [row["N"] for row in rows if row["meta"]["diagnostic_ok"]]
            if summary["reliable_Ns"] != reliable:
                all_ok = False
                detail = f"{lam_s} reliable list mismatch"
                break
            if summary["last_N"] != reliable[-1]:
                all_ok = False
                detail = f"{lam_s} last_N not last reliable"
                break
        self.add("numerical_flags_consistent", all_ok, detail)

        # Overlap exact vs float at N=10 and N=16 for main parameters
        overlap_ok = True
        detail = ""
        p0 = fc.Params(Fraction(1), Fraction(10), Fraction(1), Fraction(1), Fraction(0))
        exact_by_lam = self.r["exact_finite_N"]["table_by_lambda"]
        for lam_s, sec in num.items():
            lam = Fraction(lam_s)
            pp = fc.Params(lam, p0.beta, p0.omega, p0.delta_A, p0.delta_D)
            for row in sec["rows"]:
                N = row["N"]
                if N in (10, 16):
                    ex = [x for x in exact_by_lam[lam_s] if x["N"] == N]
                    if ex:
                        e_exact = ex[0]["E_from_one_active"]["float"]
                        if abs(row["E1"] - e_exact) / e_exact > 1e-6:
                            overlap_ok = False
                            detail = f"{lam_s} N{N}: {row['E1']} vs {e_exact}"
                            break
            if not overlap_ok:
                break
        self.add("float_matches_exact_overlap", overlap_ok, detail)

    def check_scaling_claims(self) -> None:
        t = self.r["exact_finite_N"]["table_by_lambda"]
        # lambda=1/2 E1 decreases, others increase (N=6 to N=16)
        vals = {lam: {row["N"]: row["E_from_one_active"]["float"] for row in rows}
                for lam, rows in t.items()}
        self.add("lambda_half_E1_decreases",
                 vals["1/2"][16] < vals["1/2"][6],
                 f"{vals['1/2'][6]} -> {vals['1/2'][16]}")
        for lam in ["4/5", "1", "3/2"]:
            self.add(f"lambda_{lam}_E1_increases",
                     vals[lam][16] > vals[lam][6],
                     f"{vals[lam][6]} -> {vals[lam][16]}")
        # Bistable lambda=4/5 has longer lifetime than fixed CP at N=16
        row = [x for x in t["4/5"] if x["N"] == 16][0]
        self.add("bistable_E1_exceeds_fixed_cp_N16",
                 row["E_from_one_active"]["float"] > 4 * row["fixed_cp_E_from_one_active"]["float"],
                 f"ratio={row['ratio_E1_to_fixed_cp']}")
        # At critical lambda=1 feedback E1 exceeds fixed CP strongly at N=16
        rowc = [x for x in t["1"] if x["N"] == 16][0]
        self.add("critical_E1_exceeds_fixed_cp_N16",
                 rowc["E_from_one_active"]["float"] > 10 * rowc["fixed_cp_E_from_one_active"]["float"],
                 f"ratio={rowc['ratio_E1_to_fixed_cp']}")
        # fixed CP subcritical limits are approached from below at N=120 (sanity)
        lim = self.r["fixed_contact_process_comparison"]["limits"]
        self.add("fixed_cp_subcritical_limit_ordering",
                 lim["1/2"]["E1_at_N_120"] < lim["1/2"]["subcritical_limit_minus_log1mc_over_c"]
                 and lim["4/5"]["E1_at_N_120"] < lim["4/5"]["subcritical_limit_minus_log1mc_over_c"])
        self.add("fixed_cp_critical_log_slope_near_half",
                 abs(lim["1"]["critical_E_vs_logN_linear_fit"]["slope"] - 0.5) < 0.05,
                 str(lim["1"]["critical_E_vs_logN_linear_fit"]["slope"]))

    def run(self) -> List[Dict[str, Any]]:
        self.check_schema()
        self.check_symbolic()
        self.check_exact_finite_N()
        self.check_micro_and_drift()
        self.check_numerical()
        self.check_scaling_claims()
        return self.checks


def main() -> None:
    results = json.loads((HERE / "results.json").read_text())
    ch = Checker(results).run()
    failures = [c for c in ch if not c["passed"]]
    if "--json" in sys.argv:
        print(json.dumps({"checks": ch, "n_checks": len(ch),
                          "n_failures": len(failures)}, indent=2))
    else:
        for c in ch:
            print(("PASS" if c["passed"] else "FAIL"), c["name"], c["detail"])
        print(f"\n{len(ch) - len(failures)}/{len(ch)} checks passed")
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
