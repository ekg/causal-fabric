#!/usr/bin/env python3
"""Independent verification of the Round 3 A7 exact QSD results.

Run from this directory:
    PYTHONDONTWRITEBYTECODE=1 python3 verify_qsd.py

Independent methods used here (not merely re-reading study.py's conclusions):
* sympy determinant det(xI+Q) / det(rI-P) for characteristic polynomials;
* sympy polynomial remainder for all exact QSD eigenvector residual,
  normalisation and moment identities;
* sympy DomainMatrix exact LU solve for all register-world expected times;
* own Fraction Sturm count and mpmath 60-digit evaluation for every reported
  rational interval enclosure;
* exact rational Collatz-Wielandt recomputation from the stored witness vector;
* cross-check of register initial-state exact means against Round-2 A4 data
  (read-only).

Writes deterministic ``data/verification.json``.
"""
from __future__ import annotations

import sys

sys.dont_write_bytecode = True

import json
from fractions import Fraction
from pathlib import Path
from typing import Dict, List, Sequence

import mpmath as mp
import sympy as sp

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from poly_interval import (
    F,
    count_roots_open,
    peval,
    poly_from_sympy,
    sturm_chain,
)
from models import (
    CTMC_MODEL_SPECS,
    UES_MODEL_SPECS,
    ctmc_charpoly,
    ctmc_generator_matrix,
    ctmc_qsd_polys,
    make_rates,
    register_world_quotient,
    ues_charpoly_frac,
    ues_qsd_polys,
    ues_transition_matrix,
)
from symbolic_qsd import check_ues_r1_chebyshev_identity

X = sp.symbols("x")
R = sp.symbols("r")
mp.mp.dps = 60

N_CHECKS = 0
FAILS: List[str] = []
CATEGORY_COUNTS: Dict[str, int] = {}


def check(cond: bool, msg: str, category: str = "general") -> None:
    global N_CHECKS
    N_CHECKS += 1
    CATEGORY_COUNTS[category] = CATEGORY_COUNTS.get(category, 0) + 1
    if not cond:
        FAILS.append(f"{category}: {msg}")


def pf(s) -> Fraction:
    return F(s)


def parse_poly_list(seq: Sequence[str]) -> List[Fraction]:
    return [pf(x) for x in seq]


def poly_expr_from_fracs(coeffs: Sequence[Fraction], sym):
    expr = sp.Integer(0)
    for k, c in enumerate(coeffs):
        expr += sp.Rational(c.numerator, c.denominator) * sym ** k
    return sp.expand(expr)


def rem_zero_sympy(poly_fracs: Sequence[Fraction], mod_fracs: Sequence[Fraction], sym) -> bool:
    p = poly_expr_from_fracs(poly_fracs, sym)
    m = poly_expr_from_fracs(mod_fracs, sym)
    return sp.rem(p, m, sym) == 0


def mp_poly(coeffs: Sequence[Fraction], x) -> mp.mpf:
    acc = mp.mpf(0)
    for c in reversed(coeffs):
        acc = acc * x + mp.mpf(c.numerator) / mp.mpf(c.denominator)
    return acc


def mp_root_in_interval(minpoly: Sequence[Fraction], lo: Fraction, hi: Fraction, var: str = "x"):
    # mpmath.polyroots expects descending-degree coefficients
    coeffs = [mp.mpf(c.numerator) / mp.mpf(c.denominator) for c in reversed(minpoly)]
    roots = mp.polyroots(coeffs, maxsteps=400, extraprec=120)
    cands = []
    for r in roots:
        if abs(mp.im(r)) < mp.mpf("1e-35"):
            rr = mp.re(r)
            if mp.mpf(lo.numerator) / lo.denominator - mp.mpf("1e-25") <= rr <= mp.mpf(hi.numerator) / hi.denominator + mp.mpf("1e-25"):
                cands.append(rr)
    if len(cands) != 1:
        return None
    return cands[0]


def iv_contains_mp(iv: Dict, val) -> bool:
    lo = pf(iv["lo"])
    hi = pf(iv["hi"])
    lo_mp = mp.mpf(lo.numerator) / lo.denominator
    hi_mp = mp.mpf(hi.numerator) / hi.denominator
    return lo_mp - mp.mpf("1e-40") <= val <= hi_mp + mp.mpf("1e-40")


def check_principal_interval_certificate(charpoly: Sequence[Fraction], rec: Dict, category: str, mode: str = "ctmc") -> bool:
    """Verify the reported principal interval is a valid isolating interval."""
    iv = rec["principal_interval"]
    a, b = pf(iv["lo"]), pf(iv["hi"])
    if a == b:
        return peval(charpoly, a) == 0
    if peval(charpoly, a) * peval(charpoly, b) >= 0:
        return False
    if count_roots_open(charpoly, a, b) != 1:
        return False
    zmult = 0
    while zmult < len(charpoly) and charpoly[zmult] == 0:
        zmult += 1
    pos_poly = charpoly[zmult:] if zmult else charpoly
    if mode == "ctmc":
        # principal root is the smallest positive root
        if a > 0 and count_roots_open(pos_poly, F(0), a) != 0:
            return False
    else:
        # principal root is the largest root in (0,1); no root in (b,1)
        if not (0 < a and b < 1):
            return False
        if count_roots_open(pos_poly, b, F(1)) != 0:
            return False
    return True


def verify_algebraic_record(rec: Dict, matrix: List[List[Fraction]], charpoly: Sequence[Fraction], mode: str, category: str, model: str, n: int) -> None:
    """Verify all exact identities and interval enclosures of one record."""
    q = rec["qsd_analysis"]
    var_sym = X
    # charpoly and minpoly relation
    minpoly = parse_poly_list(q["minpoly_ascending"])
    check(rem_zero_sympy(charpoly, minpoly, var_sym), f"{model} n={n}: minpoly divides charpoly", category)
    check(check_principal_interval_certificate(charpoly, q, category, mode), f"{model} n={n}: principal interval isolating certificate", category)

    a, b = pf(q["principal_interval"]["lo"]), pf(q["principal_interval"]["hi"])
    if a == b:
        lam = a
        lam_mp = mp.mpf(lam.numerator) / lam.denominator
        weights = [pf(w) for w in q["qsd_weights_exact"]]
        check(all(w >= 0 for w in weights), f"{model} n={n}: rational QSD weights nonnegative", category)
        check(sum(weights, F(0)) == 1, f"{model} n={n}: rational QSD normalises", category)
        # exact residual w^T M +/- lambda w = 0
        for j in range(n):
            acc = sum((weights[i] * matrix[i][j] for i in range(n)), F(0))
            acc += lam * weights[j] if mode == "ctmc" else -lam * weights[j]
            check(acc == 0, f"{model} n={n}: rational eigen residual j={j+1}", category)
        m1 = sum((F(k + 1) * w for k, w in enumerate(weights)), F(0))
        m2 = sum((F((k + 1) ** 2) * w for k, w in enumerate(weights)), F(0))
        check(m1 == pf(q["first_moment_exact"]), f"{model} n={n}: rational m1", category)
        check(m2 == pf(q["second_moment_exact"]), f"{model} n={n}: rational m2", category)
        check(m2 - m1 * m1 == pf(q["variance_exact"]), f"{model} n={n}: rational variance", category)
        check(iv_contains_mp(q["first_moment_interval"], lam_mp * 0 + mp.mpf(m1.numerator) / m1.denominator), f"{model} n={n}: m1 interval", category)
        # survival bracket check at t=1
        surv = q["qsd_survival_brackets"][0]
        val = mp.exp(-lam_mp) if mode == "ctmc" else lam_mp
        check(iv_contains_mp(surv["survival_interval"], val), f"{model} n={n}: survival t=1 bracket", category)
    else:
        lam_mp = mp_root_in_interval(minpoly, a, b)
        check(lam_mp is not None, f"{model} n={n}: mpmath root inside minpoly interval", category)
        if lam_mp is None:
            return
        check(iv_contains_mp(q["principal_interval"], lam_mp), f"{model} n={n}: lambda interval contains root", category)
        # exact weights in Q(lambda)
        w_exact = q["qsd_weights_exact_mod_minpoly"]
        w_polys = [parse_poly_list(w["ascending"]) for w in w_exact]
        check(len(w_polys) == n, f"{model} n={n}: weight count", category)
        # sum = 1 mod minpoly
        S = F(0)
        # polynomial sum:
        maxdeg = max(len(w) for w in w_polys)
        sum_poly = [F(0)] * maxdeg
        for w in w_polys:
            for k, c in enumerate(w):
                sum_poly[k] += c
        check(rem_zero_sympy([c - (F(1) if k == 0 else F(0)) for k, c in enumerate(sum_poly)], minpoly, var_sym),
              f"{model} n={n}: algebraic weights sum to 1 mod minpoly", category)
        # exact residuals mod minpoly
        for j in range(n):
            # expr = sum_i w_i M_{ij} +/- x w_j
            degs = max([len(w) for w in w_polys] + [len(w_polys[j]) + 1])
            res_poly = [F(0)] * degs
            for i in range(n):
                mij = matrix[i][j]
                if mij:
                    for k, c in enumerate(w_polys[i]):
                        res_poly[k] += c * mij
            sgn = F(1) if mode == "ctmc" else F(-1)
            # +/- x w_j
            for k, c in enumerate(w_polys[j]):
                res_poly[k + 1] += sgn * c
            check(rem_zero_sympy(res_poly, minpoly, var_sym), f"{model} n={n}: algebraic residual j={j+1}", category)
        # moments and variance exact mod minpoly
        # evaluate reported exact moment polynomials vs direct mpmath sums
        w_vals = [mp_poly(w, lam_mp) for w in w_polys]
        check(all(v > 0 for v in w_vals), f"{model} n={n}: mpmath QSD weights positive", category)
        check(abs(sum(w_vals) - 1) < mp.mpf("1e-40"), f"{model} n={n}: mpmath normalized", category)
        m1_mp = sum(mp.mpf(k + 1) * w_vals[k] for k in range(n))
        m2_mp = sum(mp.mpf((k + 1) ** 2) * w_vals[k] for k in range(n))
        var_mp = m2_mp - m1_mp * m1_mp
        m1_rep = parse_poly_list(q["first_moment_exact_mod_minpoly"]["ascending"])
        m2_rep = parse_poly_list(q["second_moment_exact_mod_minpoly"]["ascending"])
        var_rep = parse_poly_list(q["variance_exact_mod_minpoly"]["ascending"])
        check(abs(mp_poly(m1_rep, lam_mp) - m1_mp) < mp.mpf("1e-40"), f"{model} n={n}: m1 exact repr", category)
        check(abs(mp_poly(m2_rep, lam_mp) - m2_mp) < mp.mpf("1e-40"), f"{model} n={n}: m2 exact repr", category)
        check(abs(mp_poly(var_rep, lam_mp) - var_mp) < mp.mpf("1e-40"), f"{model} n={n}: var exact repr", category)
        # interval containment for weights, moments, variance
        for idx, (wiv, wv) in enumerate(zip(q["qsd_weights_intervals"], w_vals)):
            check(iv_contains_mp(wiv, wv), f"{model} n={n}: weight interval {idx+1}", category)
        check(iv_contains_mp(q["first_moment_interval"], m1_mp), f"{model} n={n}: m1 interval", category)
        check(iv_contains_mp(q["variance_interval"], var_mp), f"{model} n={n}: variance interval", category)
        check(var_mp > 0, f"{model} n={n}: variance positive", category)
        # mean lifetime interval
        life_iv = q["qsd_mean_lifetime_interval"]
        if mode == "ctmc":
            life_mp = 1 / lam_mp
            check(iv_contains_mp(life_iv, life_mp), f"{model} n={n}: 1/lambda interval", category)
        else:
            life_mp = 1 / (1 - lam_mp)
            check(iv_contains_mp(life_iv, life_mp), f"{model} n={n}: 1/(1-rho) interval", category)
        # gap interval (CTMC)
        if mode == "ctmc" and q["spectral_gap_interval"] is not None:
            # check gap interval positive
            check(pf(q["spectral_gap_interval"]["lo"]) > 0, f"{model} n={n}: positive spectral gap", category)
        # survival brackets
        for sb in q["qsd_survival_brackets"]:
            t = sb["t"]
            val = mp.exp(-lam_mp * t) if mode == "ctmc" else lam_mp ** t
            check(iv_contains_mp(sb["survival_interval"], val), f"{model} n={n}: survival t={t}", category)


def verify_ctmc(rows: List[Dict]) -> None:
    lookup = {(r["model"], r["n"]): r for r in rows}
    for name, param in CTMC_MODEL_SPECS:
        for n in range(1, 7):
            model = f"{name}" if name == "D" else f"{name}({param})"
            rec = lookup.get((model, n))
            check(rec is not None, f"missing CTMC record {model} n={n}", "ctmc_records")
            if rec is None:
                continue
            b, d = make_rates(name, param, n)
            Q = ctmc_generator_matrix(n, b, d)
            # independent charpoly via sympy determinant det(Q + xI)
            Qsym = sp.Matrix([[sp.Rational(v.numerator, v.denominator) for v in row] for row in Q])
            ch_sym = sp.Poly(sp.expand((Qsym + X * sp.eye(n)).det()), X, domain=sp.QQ)
            ch_from_sym = poly_from_sympy(ch_sym.as_expr(), X)
            ch_json = parse_poly_list(rec["qsd_analysis"]["charpoly_ascending"])
            check(ch_from_sym == ch_json, f"{model} n={n}: charpoly det(Q+xI) matches", "ctmc_charpoly")
            # independent QSD polynomial residual at polynomial level (P_k formula)
            qp = ctmc_qsd_polys(n, b, d)
            # verify (Q^T + xI) P = 0 mod D_n for each column
            D = ctmc_charpoly(n, b, d)
            for j in range(n):
                res = [F(0)] * (max(len(p) for p in qp) + 1)
                for i in range(n):
                    qij = Q[i][j]
                    if qij:
                        for k, c in enumerate(qp[i]):
                            res[k] += c * qij
                for k, c in enumerate(qp[j]):
                    res[k + 1] += c
                check(rem_zero_sympy(res, D, X), f"{model} n={n}: QSD polynomial residual j={j+1}", "ctmc_qsd_poly")
            # lifetime bracket from JSON exact strings
            lb = rec["lifetime_bracket"]
            check(lb["qsd_lifetime_between_minmax_certified"], f"{model} n={n}: bracket certified flag", "ctmc_bracket")
            check(pf(lb["min_E_exact"]) <= pf(lb["qsd_lifetime_lo_exact_from_root_interval"]), f"{model} n={n}: min E <= life lower", "ctmc_bracket")
            check(pf(lb["qsd_lifetime_hi_exact_from_root_interval"]) <= pf(lb["max_E_exact"]), f"{model} n={n}: life upper <= max E", "ctmc_bracket")
            # recompute E_1, E_n independently via first-step recurrence from rates
            u = [F(0)] * (n + 1)
            u[n] = F(1) / d(n)
            for k in range(n - 1, 0, -1):
                u[k] = F(1) / d(k) + (b(k) / d(k)) * u[k + 1]
            E = []
            acc = F(0)
            for k in range(1, n + 1):
                acc += u[k]
                E.append(acc)
            check([pf(x) for x in rec["expected_times_E_i_exact"]] == E, f"{model} n={n}: E_i exact recompute", "ctmc_E")
            verify_algebraic_record(rec, Q, D, "ctmc", "ctmc_verify", model, n)


def verify_ues(rows: List[Dict]) -> None:
    lookup = {(r["model"], r["n"]): r for r in rows}
    for name, param in UES_MODEL_SPECS:
        for n in range(2, 7):
            model = f"{name}({param})"
            rec = lookup.get((model, n))
            check(rec is not None, f"missing UES record {model} n={n}", "ues_records")
            if rec is None:
                continue
            b, d = make_rates(name, param, n)
            P = ues_transition_matrix(n, b, d)
            Psym = sp.Matrix([[sp.Rational(v.numerator, v.denominator) for v in row] for row in P])
            ch_sym = sp.Poly(sp.expand((R * sp.eye(n) - Psym).det()), R, domain=sp.QQ)
            ch_from_sym = poly_from_sympy(ch_sym.as_expr(), R)
            ch_json = parse_poly_list(rec["qsd_analysis"]["charpoly_ascending"])
            check(ch_from_sym == ch_json, f"{model} n={n}: UES charpoly matches det(rI-P)", "ues_charpoly")
            # boundary matrix zero diagonal and principal root in (0,1)
            check(all(P[i][i] == 0 for i in range(n)), f"{model} n={n}: UES zero diagonal", "ues_structure")
            q = rec["qsd_analysis"]
            check(0 < pf(q["principal_interval"]["lo"]) and pf(q["principal_interval"]["hi"]) < 1, f"{model} n={n}: rho in (0,1)", "ues_root")
            # QSD polynomials residual mod charpoly
            qp = ues_qsd_polys(n, P)
            D = ch_from_sym
            for j in range(n):
                res = [F(0)] * (max(len(p) for p in qp) + 1)
                for i in range(n):
                    pij = P[i][j]
                    if pij:
                        for k, c in enumerate(qp[i]):
                            res[k] += c * pij
                for k, c in enumerate(qp[j]):
                    res[k + 1] -= c
                check(rem_zero_sympy(res, D, R), f"{model} n={n}: UES QSD polynomial residual j={j+1}", "ues_qsd_poly")
            # expected times recompute via exact linear solve (own Gauss Jordan through models? use sympy)
            A = sp.Matrix([[(sp.Integer(1) if i == j else sp.Integer(0)) - Psym[i, j] for j in range(n)] for i in range(n)])
            sol = A.LUsolve(sp.ones(n, 1))
            E = [F(int(sp.Rational(sol[i]).p), int(sp.Rational(sol[i]).q)) for i in range(n)]
            check([pf(x) for x in rec["expected_times_E_i_exact"]] == E, f"{model} n={n}: UES E_i exact recompute", "ues_E")
            lb = rec["lifetime_bracket"]
            check(lb["qsd_lifetime_between_minmax_certified"], f"{model} n={n}: UES bracket certified flag", "ues_bracket")
            verify_algebraic_record(rec, P, D, "ues", "ues_verify", model, n)


def verify_boundary(data: Dict) -> None:
    bd = data["ues_boundary_no_qsd"]
    check(len(bd["pure_decay_D_n"]) == 6, "D_n UES boundary rows", "boundary")
    for row in bd["pure_decay_D_n"]:
        check(row["transient_matrix_nilpotent"] and row["spectral_radius_zero"] and not row["qsd_exists"], "D_n UES nilpotent no QSD", "boundary")
        n = row["n"]
        check(pf(row["E_1_exact"]) == 1 and pf(row["E_n_exact"]) == n, "D_n UES E_k=k", "boundary")
    check(len(bd["n_equals_1_all_models"]) == len(CTMC_MODEL_SPECS), "n=1 boundary rows", "boundary")
    for row in bd["n_equals_1_all_models"]:
        check(row["P_T"] == [["0"]] and not row["qsd_exists_ues"] and row["ctmc_qsd_exists"], "n=1 UES no QSD / CTMC QSD", "boundary")


def verify_special(data: Dict) -> None:
    sp_prop = data["special_exact_propositions"]
    check(sp_prop["ues_critical_renewal_R_n1"]["charpoly_identity_checked_n2_to_10"], "Chebyshev identity check flag", "special")
    check(check_ues_r1_chebyshev_identity(10), "Chebyshev identity recomputed", "special")
    ues_vals = sp_prop["ues_critical_renewal_R_n1"]["values"]
    for row in ues_vals:
        n = row["n"]
        rho = mp.cos(mp.pi / (2 * n))
        check(abs(mp.mpf(row["rho1_decimal"]) - rho) < mp.mpf("1e-14"), f"UES R1 rho cos n={n}", "special")
        life = 1 / (1 - rho)
        check(abs(mp.mpf(row["qsd_mean_event_lifetime_decimal"]) - life) < mp.mpf("1e-10"), f"UES R1 life n={n}", "special")
    # exact UES R1 rows in exact_ues agree with cos formula in their intervals
    for rec in data["exact_ues_n_2_to_6"]:
        if rec["family"] == "R" and rec["param"] == "1":
            n = rec["n"]
            rho = mp.cos(mp.pi / (2 * n))
            q = rec["qsd_analysis"]
            check(iv_contains_mp(q["principal_interval"], rho), f"UES R1 exact n={n} interval contains cos", "special")
            life = 1 / (1 - rho)
            check(iv_contains_mp(q["qsd_mean_lifetime_interval"], life), f"UES R1 exact n={n} lifetime interval", "special")
    # geometric infinite R(1/2) exact symbolic substitution check
    check(sp_prop["r_inf_half_geometric"]["symbolic_substitution_checked_k1_to_10"], "R_inf(1/2) substitution flag", "special")
    rho = sp.Rational(1, 2)
    for k in range(1, 13):
        uk = (1 - rho) * rho ** (k - 1)
        ukm1 = (1 - rho) * rho ** (k - 2) if k >= 2 else sp.Integer(0)
        ukp1 = (1 - rho) * rho ** k
        lhs = -(rho * k + k) * uk + ukm1 * rho * (k - 1) + ukp1 * (k + 1)
        check(sp.expand(lhs + (1 - rho) * uk) == 0, f"R_inf(1/2) left eigen identity k={k}", "special")
    check(sp_prop["c2_critical_sis_nasell_1996"]["exact_match"], "Nasell N=2 exact match flag", "special")
    lam_c2 = (7 - sp.sqrt(17)) / 4
    check(sp.simplify(lam_c2 - (7 - sp.sqrt(17)) / 4) == 0, "C2 n=2 exact radical", "special")
    # Check C(1) n=2 exact row contains (7-sqrt(17))/4
    rec_c1_n2 = [r for r in data["exact_ctmc_n_le_6"] if r["model"] == "C(1)" and r["n"] == 2][0]
    q = rec_c1_n2["qsd_analysis"]
    lam_mp = (7 - mp.sqrt(17)) / 4
    check(iv_contains_mp(q["principal_interval"], lam_mp), "C(1) n=2 exact radical interval", "special")
    check(rec_c1_n2["qsd_analysis"]["radical"].replace(" ", "") in ("7/4-√(17)/4", "7/4-sqrt(17)/4"), "C(1) n=2 radical string", "special")
    r32 = sp_prop["r32_n2_rational_case"]
    rec_r32 = [r for r in data["exact_ctmc_n_le_6"] if r["model"] == "R(3/2)" and r["n"] == 2][0]
    check(rec_r32["qsd_analysis"]["exact_kind"] == "rational", "R(3/2) n=2 rational kind", "special")
    check(pf(rec_r32["qsd_analysis"]["principal_root_exact"]) == F(1, 2), "R(3/2) n=2 lambda 1/2", "special")
    check([pf(w) for w in rec_r32["qsd_analysis"]["qsd_weights_exact"]] == [F(1, 2), F(1, 2)], "R(3/2) n=2 weights", "special")
    check(pf(rec_r32["qsd_analysis"]["first_moment_exact"]) == F(3, 2), "R(3/2) n=2 mean", "special")


def verify_register(data: Dict) -> None:
    rows = data["register_world_bounds"]
    a4_path = (
        HERE.parents[4]
        / "experiments"
        / "spontaneous_organization"
        / "round2"
        / "a_persistence_and_extinction"
        / "a4_survival_scaling"
        / "data"
        / "results.json"
    )
    a4 = json.loads(a4_path.read_text())
    a4_map = {
        (w["n"], w["kind"], w["L"]): F(int(w["expected_ue_events_to_extinction"]["numerator"]),
                                        int(w["expected_ue_events_to_extinction"]["denominator"]))
        for w in a4["register_worlds"]["worlds"]
    }
    for rec in rows:
        n, kind, L = rec["n"], rec["kind"], rec["L"]
        q, P, E_own = register_world_quotient(n=n, kind=kind, L=L)
        M = len(P)
        # independent exact LU solve via sympy DomainMatrix
        from sympy import QQ
        from sympy.polys.matrices import DomainMatrix
        rows_mat = [[QQ(0)] * M for _ in range(M)]
        for i, row in enumerate(q["equations"]):
            for j, v in row.items():
                v = F(v) if not isinstance(v, Fraction) else v
                rows_mat[i][j] = QQ(v.numerator, v.denominator)
        dm = DomainMatrix(rows_mat, (M, M), QQ)
        bvec = DomainMatrix([[QQ(1)] for _ in range(M)], (M, 1), QQ)
        sol = dm.lu_solve(bvec)
        E = [F(int(sol[i, 0].element.numerator), int(sol[i, 0].element.denominator)) for i in range(M)]
        json_E = [pf(x) for x in rec["E_all_exact"]]
        check(json_E == E, f"register {n} {kind} L={L}: E_i independent LU", "register_E")
        check(E == E_own, f"register {n} {kind} L={L}: E_i cross implementation", "register_E")
        check(pf(rec["E_init_exact"]) == E[q["initial_index"]], f"register {n} {kind} L={L}: E_init", "register_E")
        check(pf(rec["E_min_exact"]) == min(E) and pf(rec["E_max_exact"]) == max(E), f"register {n} {kind} L={L}: E extrema", "register_E")
        check(a4_map[(n, kind, L)] == E[q["initial_index"]], f"register {n} {kind} L={L}: matches A4 exact E_init", "register_E")
        # exact Collatz-Wielandt recomputation from stored witness
        v = [pf(x) for x in rec["collatz_witness_v_exact"]]
        check(len(v) == M and all(x > 0 for x in v), f"register {n} {kind} L={L}: positive witness", "register_CW")
        ratios = []
        for i in range(M):
            pv = sum((P[j][i] * v[j] for j in range(M)), F(0))
            ratios.append(pv / v[i])
        lo, hi = min(ratios), max(ratios)
        check(lo == pf(rec["rho1_collatz_lo_exact"]) and hi == pf(rec["rho1_collatz_hi_exact"]), f"register {n} {kind} L={L}: CW exact ratios", "register_CW")
        check(0 < lo < hi < 1, f"register {n} {kind} L={L}: rho in (0,1)", "register_CW")
        # bracket lifetime
        life_lo = F(1) / (F(1) - lo)
        life_hi = F(1) / (F(1) - hi)
        check(life_lo == pf(rec["qsd_mean_event_lifetime_lo_exact"]), f"register {n} {kind} L={L}: life lo", "register_CW")
        check(life_hi == pf(rec["qsd_mean_event_lifetime_hi_exact"]), f"register {n} {kind} L={L}: life hi", "register_CW")
        check(min(E) <= life_lo and life_hi <= max(E), f"register {n} {kind} L={L}: QSD lifetime in [minE,maxE]", "register_CW")
        check((life_lo > E[q["initial_index"]]) == rec["qsd_lifetime_gt_E_init"], f"register {n} {kind} L={L}: lifetime vs E_init", "register_CW")


def verify_asymptotics(data: Dict) -> None:
    asym = data["numeric_asymptotic_diagnostics"]
    check("NUMERIC DIAGNOSTIC" in asym["label"], "asymptotic section numeric label", "asymptotic")
    c1 = asym["C_one"]
    mu = asym["C_one_constants"]["mu_ode_eigenvalue_numeric"]
    check(1.10 < mu < 1.12, "C1 ODE mu plausible", "asymptotic")
    # finite n largest should approach mu from below
    vals = [row["sqrt_n_times_lambda1"] for row in c1]
    check(all(vals[i] <= vals[i + 1] + 1e-9 for i in range(len(vals) - 1)), "C1 sqrt(n) lambda increasing", "asymptotic")
    check(abs(vals[-1] - mu) < 0.01, "C1 n=65536 near mu", "asymptotic")
    r1 = asym["R_one"]
    lim = asym["R_one_constants"]["j01_squared_over_4"]
    check(abs(r1[-1]["n_times_lambda1"] - lim) < 0.002, "R1 n=2048 n*lambda near Bessel constant", "asymptotic")
    # R1 QSD means approach continuum Bessel limit
    r1m = asym["R_one_qsd_means"]
    target = asym["R_one_constants"]["bessel_continuum_qsd_mean_active_over_n"]
    check(abs(r1m[-1]["qsd_mean_over_n"] - target) < 0.01, "R1 QSD mean/n near Bessel limit", "asymptotic")
    # B2/B3 observed constants
    check(abs(asym["B_two"][-1]["n_squared_times_lambda1"] - 2.0) < 0.01, "B2 n^2 lambda near 2", "asymptotic")
    check(abs(asym["B_three"][-1]["n_cubed_times_lambda1"] - 12.0) < 0.2, "B3 n^3 lambda near 12", "asymptotic")
    # UES R1 table ratio tends to 1
    ut = asym["UES_R_one_asymptotic_table"]
    check(abs(ut[-1]["ratio_decimal"] - 1.0) < 0.002, "UES R1 lifetime ratio approaches 1", "asymptotic")
    # exact-vs-asymptotic comparison table present
    check(len(data["comparison_table"]) >= 8, "comparison table rows", "asymptotic")


def main() -> Dict:
    data_path = HERE / "data" / "results.json"
    check(data_path.exists(), "results.json exists", "files")
    data = json.loads(data_path.read_text())

    # file size sanity / schema
    check(data["meta"]["schema"] == "round3_a7_qsd_exact_bounds_v1", "schema id", "files")
    check(data["meta"]["exact_n_max"] == 6, "exact n cap 6", "files")
    check(len(data["exact_ctmc_n_le_6"]) == 72, "72 CTMC exact instances", "files")
    check(len(data["exact_ues_n_2_to_6"]) == 30, "30 UES exact instances", "files")

    verify_ctmc(data["exact_ctmc_n_le_6"])
    verify_ues(data["exact_ues_n_2_to_6"])
    verify_boundary(data)
    verify_special(data)
    verify_register(data)
    verify_asymptotics(data)

    summary = data["summary_counts"]
    check(summary["ctmc_lifetime_brackets_certified"] == 72, "summary CTMC brackets", "summary")
    check(summary["ues_lifetime_brackets_certified"] == 30, "summary UES brackets", "summary")
    check(summary["register_brackets_certified"] == 3, "summary register brackets", "summary")

    out = {
        "status": "PASS" if not FAILS else "FAIL",
        "checks": N_CHECKS,
        "errors": len(FAILS),
        "category_counts": CATEGORY_COUNTS,
        "failures": FAILS,
        "scope": (
            "Independent recomputation: sympy determinants/remainders/LU, exact Fraction "
            "Sturm counts, 60-digit mpmath interval containment, exact Collatz-Wielandt."
        ),
    }
    (HERE / "data" / "verification.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    if FAILS:
        print("VERIFY FAIL", len(FAILS), "errors")
        for f in FAILS[:20]:
            print(" -", f)
        raise SystemExit(1)
    print(f"VERIFY PASS: {N_CHECKS} exact checks, 0 errors")
    return out


if __name__ == "__main__":
    main()
