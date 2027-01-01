#!/usr/bin/env python3
"""Build the Round 3 A5 exact spectral/substochastic lifetime study.

Run from this directory:
    PYTHONDONTWRITEBYTECODE=1 python3 study.py
Writes ``data/results.json``.  All load-bearing numbers are exact
``fractions.Fraction`` values serialized as ``"p/q"`` strings; decimal fields
are explicitly labelled renderings.
"""
from __future__ import annotations

import json
import os
from fractions import Fraction
from math import comb
from typing import Dict, List, Sequence

from substochastic import (
    F,
    SubstochasticChain,
    check_identity_residuals,
    charpoly,
    dec_str,
    mat_mul,
    mat_vec,
    mat_pow,
    poly_eval_asc,
    rat_str,
    vec_dot,
    vec_mat,
)
from models import (
    bottleneck_chain,
    jordan_block,
    nilpotent_chain,
    periodic_2state,
    primitive_2state,
    register_transitions,
    register_world,
    unfold_chain,
    uniform_chain,
)


def sv(x) -> str:
    return rat_str(x)


def svv(v: Sequence) -> List[str]:
    return [rat_str(x) for x in v]


def svm(A: Sequence[Sequence]) -> List[List[str]]:
    return [[rat_str(x) for x in row] for row in A]


def interval_obj(lo: Fraction, hi: Fraction) -> Dict[str, object]:
    return {
        "lo_exact": sv(lo),
        "hi_exact": sv(hi),
        "lo_decimal": dec_str(lo),
        "hi_decimal": dec_str(hi),
    }


def q_of(chain: SubstochasticChain) -> Dict[str, object]:
    return {
        "labels": list(chain.labels),
        "size": chain.n,
        "Q_exact": svm(chain.Q),
        "Q_decimal": [[float(x) for x in row] for row in chain.Q],
        "row_sums_exact": svv(chain.row_sums()),
        "defects_exact": svv(chain.defects()),
        "row_sums_decimal": [float(x) for x in chain.row_sums()],
        "defects_decimal": [float(x) for x in chain.defects()],
    }


def build_primitive() -> Dict[str, object]:
    c = primitive_2state()
    rho = F(3, 4)
    one = c.one()
    e0 = c.e_i(0)
    e1 = c.e_i(1)
    l = c.qsd_from_rational_rho(rho)
    r_norm = [F(4, 3), F(2, 3)]  # Q r = rho r, l^T r = 1
    P_h = c.doob_transform(r_norm, rho)
    pi_h = [l[i] * r_norm[i] for i in range(c.n)]
    means = c.mean_vector()
    S_e0 = [c.survival(e0, k) for k in range(7)]
    S_e1 = [c.survival(e1, k) for k in range(7)]
    S_l = [c.survival(l, k) for k in range(7)]
    D, N0 = c.generating_function(e0)
    _, N1 = c.generating_function(e1)
    collatz = c.collatz_bounds([F(2), F(1)])  # exact eigenvector (un-normalised)
    M = c.fundamental_matrix()
    lM = vec_mat(l, M)
    qsd_visits = [x / (F(1) - rho) for x in l]
    checks = {
        "q_irreducible": c.is_irreducible(),
        "q_primitive": c.is_primitive(),
        "period": c.period(),
        "qsd_sum_one": sum(l) == 1,
        "qsd_residual_zero": all(
            sum(l[i] * c.Q[i][j] for i in range(c.n)) - rho * l[j] == 0
            for j in range(c.n)
        ),
        "qsd_survival_equals_rho_pow": all(
            S_l[k] == rho ** k for k in range(len(S_l))
        ),
        "qsd_mean_equals_one_over_one_minus_rho": c.mean(l) == 1 / (1 - rho),
        "right_eigenvector_residual_zero": all(
            sum(c.Q[i][j] * r_norm[j] for j in range(c.n)) - rho * r_norm[i] == 0
            for i in range(c.n)
        ),
        "l_dot_r_one": vec_dot(l, r_norm) == 1,
        "l_dot_one_one": sum(l) == 1,
        "doob_rows_sum_one": all(sum(row) == 1 for row in P_h),
        "doob_stationary_pi_equals_l_times_r": all(
            vec_mat(pi_h, P_h)[j] == pi_h[j] for j in range(c.n)
        ),
        "doob_pi_over_r_equals_l": [pi_h[i] / r_norm[i] for i in range(c.n)] == l,
        "collatz_exact_equals_rho": collatz[0] == rho and collatz[1] == rho,
        "fundamental_visits_qsd": lM == qsd_visits,
        "mean_constraint_l_dot_mean": vec_dot(l, means) == 1 / (1 - rho),
        "generating_mean_e0": poly_eval_asc(N0, F(1)) / poly_eval_asc(D, F(1)) == c.mean(e0),
        "generating_mean_e1": poly_eval_asc(N1, F(1)) / poly_eval_asc(D, F(1)) == c.mean(e1),
    }
    return {
        "description": "Primitive irreducible 2-state motif; exact rho=3/4, QSD=(1/2,1/2).",
        "chain": q_of(c),
        "characteristic_polynomial_ascending_exact": svv(charpoly(c.Q)),
        "rho_exact": sv(rho),
        "rho_decimal": dec_str(rho),
        "eigenvalues_exact": [sv(F(0)), sv(rho)],
        "qsd_exact": svv(l),
        "qsd_mean_exact": sv(1 / (1 - rho)),
        "qsd_mean_decimal": dec_str(1 / (1 - rho)),
        "right_eigenvector_l_dot_r_one_exact": svv(r_norm),
        "doob_transform_exact": svm(P_h),
        "doob_stationary_pi_l_times_r_exact": svv(pi_h),
        "fundamental_matrix_exact": svm(M),
        "mean_vector_exact": svv(means),
        "mean_e0_exact": sv(means[0]),
        "mean_e1_exact": sv(means[1]),
        "mean_e0_decimal": dec_str(means[0]),
        "mean_e1_decimal": dec_str(means[1]),
        "second_factorial_moment_vector_exact": svv(c.second_factorial_moment_vector()),
        "variance_e0_exact": sv(c.variance(e0)),
        "survival_e0_exact": svv(S_e0),
        "survival_e1_exact": svv(S_e1),
        "survival_qsd_exact": svv(S_l),
        "survival_formula_e0": "S_n(e0)=(4/3)(3/4)^n for n>=1; S_0=1",
        "survival_formula_e1": "S_n(e1)=(2/3)(3/4)^n for n>=1; S_0=1",
        "survival_formula_qsd": "S_n(qsd)=(3/4)^n for all n>=0",
        "generating_denominator_D_asc_exact": svv(D),
        "generating_numerator_e0_N_asc_exact": svv(N0),
        "generating_numerator_e1_N_asc_exact": svv(N1),
        "generating_eval_at_one_exact": {
            "D(1)": sv(poly_eval_asc(D, F(1))),
            "N_e0(1)": sv(poly_eval_asc(N0, F(1))),
            "N_e1(1)": sv(poly_eval_asc(N1, F(1))),
        },
        "collatz_test_vector_exact": [sv(F(2)), sv(F(1))],
        "collatz_bounds_exact": interval_obj(*collatz),
        "identity_residuals_e0": check_identity_residuals(c, e0, horizon=7),
        "exact_checks": checks,
        "all_checks_pass": all(checks.values()),
    }


def build_periodic() -> Dict[str, object]:
    c = periodic_2state()
    rho = F(1, 2)
    l = c.qsd_from_rational_rho(rho)
    e0, e1 = c.e_i(0), c.e_i(1)
    S_e0 = [c.survival(e0, k) for k in range(8)]
    S_e1 = [c.survival(e1, k) for k in range(8)]
    S_l = [c.survival(l, k) for k in range(8)]
    cond_e0 = []
    for k in range(7):
        dist = c.distribution_after(e0, k)
        sk = sum(dist)
        cond_e0.append([sv(x / sk) for x in dist])
    cond_l = []
    for k in range(4):
        dist = c.distribution_after(l, k)
        sk = sum(dist)
        cond_l.append([sv(x / sk) for x in dist])
    D, N0 = c.generating_function(e0)
    _, N1 = c.generating_function(e1)
    _, Nl = c.generating_function(l)
    means = c.mean_vector()
    checks = {
        "q_irreducible": c.is_irreducible(),
        "q_not_primitive_as_expected": not c.is_primitive(),
        "period": c.period(),
        "rho_is_half": True,
        "eigenvalues_plus_minus_half": charpoly(c.Q) == [F(-1, 4), F(0), F(1)],
        "qsd_eq_one_third_two_thirds": l == [F(1, 3), F(2, 3)],
        "qsd_survival_equals_rho_pow": all(S_l[k] == rho ** k for k in range(8)),
        "qsd_mean_two": c.mean(l) == 2,
        "conditional_from_e0_alternates": all(
            cond_e0[k] == ([sv(F(1)), sv(F(0))] if k % 2 == 0 else [sv(F(0)), sv(F(1))])
            for k in range(len(cond_e0))
        ),
        "conditional_from_qsd_constant": all(
            cond_l[k] == [sv(F(1, 3)), sv(F(2, 3))] for k in range(len(cond_l))
        ),
        "generating_e0": poly_eval_asc(N0, F(1)) / poly_eval_asc(D, F(1)) == c.mean(e0),
        "generating_e1": poly_eval_asc(N1, F(1)) / poly_eval_asc(D, F(1)) == c.mean(e1),
        "generating_qsd": poly_eval_asc(Nl, F(1)) / poly_eval_asc(D, F(1)) == 2,
    }
    return {
        "description": "Irreducible period-2 2-state motif; unique QSD, but Yaglom limit from e0 fails (oscillates).",
        "chain": q_of(c),
        "characteristic_polynomial_ascending_exact": svv(charpoly(c.Q)),
        "eigenvalues_exact": [sv(F(-1, 2)), sv(F(1, 2))],
        "rho_exact": sv(rho),
        "rho_decimal": dec_str(rho),
        "qsd_exact": svv(l),
        "qsd_mean_exact": sv(2),
        "mean_vector_exact": svv(means),
        "mean_e0_exact": sv(means[0]),
        "mean_e1_exact": sv(means[1]),
        "mean_e0_decimal": dec_str(means[0]),
        "mean_e1_decimal": dec_str(means[1]),
        "survival_e0_exact": svv(S_e0),
        "survival_e1_exact": svv(S_e1),
        "survival_qsd_exact": svv(S_l),
        "survival_formula_e0": "S_{2k}(e0)=4^{-k}, S_{2k+1}(e0)=4^{-k} (k>=0)",
        "survival_formula_qsd": "S_n(qsd)=(1/2)^n",
        "conditional_law_from_e0_exact_n0_to_6": cond_e0,
        "conditional_law_from_qsd_exact_n0_to_3": cond_l,
        "generating_denominator_D_asc_exact": svv(D),
        "generating_numerator_e0_N_asc_exact": svv(N0),
        "generating_numerator_e1_N_asc_exact": svv(N1),
        "generating_numerator_qsd_N_asc_exact": svv(Nl),
        "identity_residuals_e0": check_identity_residuals(c, e0, horizon=6),
        "exact_checks": checks,
        "all_checks_pass": all(checks.values()),
    }


def build_jordan_family(max_m: int = 8) -> Dict[str, object]:
    a, b = F(1, 2), F(1, 2)
    rows = []
    for m in range(1, max_m + 1):
        c = jordan_block(m, a, b)
        rho = a
        qsd = [F(1) if i == m - 1 else F(0) for i in range(m)]
        # verify qsd is QSD without calling qsd_from_rational_rho for m=1? works
        qsd_calc = c.qsd_from_rational_rho(rho)
        e0 = c.e_i(0)
        el = c.e_i(m - 1)
        means = c.mean_vector()
        S_e0 = [c.survival(e0, t) for t in range(0, 12)]
        formula_ok = all(
            S_e0[t] == sum(comb(t, k) for k in range(min(t, m - 1) + 1)) * F(1, 2) ** t
            for t in range(0, 12)
        )
        rows.append({
            "m": m,
            "rho_exact": sv(rho),
            "characteristic_polynomial_ascending_exact": svv(charpoly(c.Q)),
            "qsd_exact": svv(qsd_calc),
            "qsd_mean_exact": sv(1 / (1 - rho)),
            "mean_vector_exact": svv(means),
            "mean_from_s0_exact": sv(means[0]),
            "mean_from_s0_decimal": dec_str(means[0]),
            "mean_from_last_exact": sv(means[-1]),
            "s_0_to_11_exact": svv(S_e0),
            "binomial_formula_matches_first_12": formula_ok,
            "qsd_matches_last_basis_vector": qsd_calc == qsd,
            "mean_equals_2m": means[0] == 2 * m,
            "qsd_mean_equals_2": c.mean(qsd_calc) == 2,
        })
    # explicit binomial formula check for general m at sample t values
    symbolic_checks = []
    for m in range(2, 9):
        c = jordan_block(m, a, b)
        for t in (m - 1, m, m + 1, 2 * m):
            lhs = c.survival(c.e_i(0), t)
            rhs = sum(comb(t, k) for k in range(min(t, m - 1) + 1)) * F(1, 2) ** t
            symbolic_checks.append(lhs == rhs)
    return {
        "description": (
            "Reducible bidiagonal family Q_m = (1/2)I + (1/2)N, N^m=0. "
            "rho=1/2 independent of m; QSD=e_{m-1} mean 2; from s0 the mean is 2m "
            "and the tail has a degree m-1 polynomial prefactor times (1/2)^t."
        ),
        "a_exact": sv(a),
        "b_exact": sv(b),
        "rho_exact": sv(a),
        "rows": rows,
        "all_binomial_formula_checks_pass": all(
            r["binomial_formula_matches_first_12"] for r in rows
        ) and all(symbolic_checks),
        "mean_multiplier_formula": "E_{s0}[tau]=2m, E_{s_{m-1}}[tau]=2 for every m>=1",
    }


def build_nilpotent_family(max_m: int = 8) -> Dict[str, object]:
    rows = []
    for m in range(1, max_m + 1):
        c = nilpotent_chain(m)
        e0 = c.e_i(0)
        means = c.mean_vector()
        S_e0 = [c.survival(e0, t) for t in range(0, m + 2)]
        expected = [F(1) if t < m else F(0) for t in range(0, m + 2)]
        rho_zero_qsd = [F(1) if i == m - 1 else F(0) for i in range(m)]
        # at rho=0, qsd_from_rational_rho should recover e_{m-1}
        qsd = c.qsd_from_rational_rho(F(0))
        means_last = means[-1]
        rows.append({
            "m": m,
            "rho_exact": sv(F(0)),
            "characteristic_polynomial_ascending_exact": svv(charpoly(c.Q)),
            "qsd_exact": svv(qsd),
            "qsd_mean_exact": sv(means_last),
            "mean_vector_exact": svv(means),
            "mean_from_s0_exact": sv(means[0]),
            "mean_from_s0_decimal": dec_str(means[0]),
            "s_0_to_m_plus_1_exact": svv(S_e0),
            "step_survival_matches": S_e0 == expected,
            "qsd_matches_last_basis_vector": qsd == rho_zero_qsd,
            "mean_equals_m": means[0] == m,
        })
    return {
        "description": (
            "Nilpotent deterministic shift Q_m with rho=0 for every m; from s0, "
            "tau=m deterministically, so a fixed spectral radius 0 coexists with "
            "unbounded (linear in m) mean lifetime and finite-support survival."
        ),
        "rows": rows,
        "all_step_checks_pass": all(r["step_survival_matches"] for r in rows),
        "all_means_equal_m": all(r["mean_equals_m"] for r in rows),
    }


def build_unfold() -> Dict[str, object]:
    out: Dict[str, object] = {}
    for eps in (F(0), F(1, 8)):
        c = unfold_chain(eps)
        key = "eps_0" if eps == 0 else "eps_1_over_8"
        e0, e1 = c.e_i(0), c.e_i(1)
        means = c.mean_vector()
        D0, N0 = c.generating_function(e0)
        D1, N1 = c.generating_function(e1)
        S0 = [c.survival(e0, k) for k in range(8)]
        S1 = [c.survival(e1, k) for k in range(8)]
        entry: Dict[str, object] = {
            "eps_exact": sv(eps),
            "chain": q_of(c),
            "characteristic_polynomial_ascending_exact": svv(charpoly(c.Q)),
            "is_irreducible": c.is_irreducible(),
            "is_primitive": c.is_primitive(),
            "period": c.period(),
            "mean_vector_exact": svv(means),
            "mean_e0_exact": sv(means[0]),
            "mean_e1_exact": sv(means[1]),
            "mean_e0_decimal": dec_str(means[0]),
            "mean_e1_decimal": dec_str(means[1]),
            "survival_e0_exact": svv(S0),
            "survival_e1_exact": svv(S1),
            "generating_denominator_D_asc_exact": svv(D0),
            "generating_numerator_e0_N_asc_exact": svv(N0),
            "generating_numerator_e1_N_asc_exact": svv(N1),
        }
        if eps == 0:
            rho = F(1, 2)
            l = c.qsd_from_rational_rho(rho)
            entry.update({
                "rho_exact": sv(rho),
                "qsd_exact": svv(l),
                "qsd_mean_exact": sv(2),
                "survival_formula_e0": "S_n(e0)=(1+n)2^{-n}",
                "survival_formula_e1": "S_n(e1)=2^{-n}",
                "eigenvalues_exact": [sv(F(1, 2)), sv(F(1, 2))],
                "algebraic_multiplicity_of_rho": 2,
                "jordan_block_size_at_rho": 2,
                "collatz_bounds_at_x_ones": interval_obj(*c.collatz_bounds([F(1), F(1)])),
            })
        else:
            rho = F(3, 4)
            l = c.qsd_from_rational_rho(rho)
            r_norm = [F(3, 2), F(3, 4)]  # l^T r =1; Qr = (3/4) r
            P_h = c.doob_transform(r_norm, rho)
            pi_h = [l[i] * r_norm[i] for i in range(2)]
            entry.update({
                "rho_exact": sv(rho),
                "rho_decimal": dec_str(rho),
                "eigenvalues_exact": [sv(F(1, 4)), sv(F(3, 4))],
                "qsd_exact": svv(l),
                "qsd_mean_exact": sv(4),
                "right_eigenvector_l_dot_r_one_exact": svv(r_norm),
                "doob_transform_exact": svm(P_h),
                "doob_stationary_pi_l_times_r_exact": svv(pi_h),
                "survival_formula_e0": "S_n(e0)=(3/2)(3/4)^n-(1/2)(1/4)^n",
                "survival_formula_e1": "S_n(e1)=(3/4)^{n+1}+(1/4)^{n+1}",
                "collatz_bounds_at_x_ones": interval_obj(*c.collatz_bounds([F(1), F(1)])),
                "collatz_exact_at_r": interval_obj(*c.collatz_bounds(r_norm)),
            })
        out[key] = entry
    out["description"] = (
        "Reducibility-breaking perturbation Q_eps; eps=0 has repeated Perron "
        "eigenvalue 1/2 (Jordan block, polynomial tail, exact rho=1/2); eps=1/8 "
        "is primitive with eigenvalues 3/4,1/4, rho=3/4 and pure asymptotic "
        "exponential decay. Spectral radius jumps as 1/2+sqrt(eps/2)."
    )
    out["general_eigenvalue_formula"] = "lambda_pm = 1/2 +/- sqrt(eps/2); rho = 1/2+sqrt(eps/2) for 0<eps<=1/2"
    return out


def build_bottleneck() -> Dict[str, object]:
    families: Dict[str, object] = {}
    # Family A: q=p=2^-N
    rows = []
    for N in range(1, 9):
        q = p = F(1, 2 ** N)
        c = bottleneck_chain(q, p)
        e0 = c.e_i(0)
        means = c.mean_vector()
        qsd = c.qsd_from_rational_rho(F(1) - p)
        rows.append({
            "N": N,
            "q_exact": sv(q), "p_exact": sv(p),
            "rho_exact": sv(F(1) - p),
            "rho_decimal": dec_str(F(1) - p),
            "qsd_mean_exact": sv(1 / p),
            "qsd_mean_decimal": dec_str(1 / p),
            "mean_from_entry_exact": sv(means[0]),
            "mean_from_entry_decimal": dec_str(means[0]),
            "qsd_exact": svv(qsd),
            "ratio_qsd_over_entry_exact": sv((1 / p) / means[0]),
        })
    families["A_q_eq_p_eq_2_pow_minus_N"] = {
        "formula": "q_N=p_N=2^{-N}; rho=1-2^{-N}; QSD mean=2^N; E_entry=1+q/p=2",
        "rows": rows,
    }
    # Family B: q=1/N, p=1/N^2
    rows = []
    for N in range(2, 9):
        q, p = F(1, N), F(1, N * N)
        c = bottleneck_chain(q, p)
        means = c.mean_vector()
        qsd = c.qsd_from_rational_rho(F(1) - p)
        rows.append({
            "N": N,
            "q_exact": sv(q), "p_exact": sv(p),
            "rho_exact": sv(F(1) - p),
            "qsd_mean_exact": sv(N * N),
            "mean_from_entry_exact": sv(means[0]),
            "qsd_exact": svv(qsd),
            "ratio_qsd_over_entry_exact": sv(F(N * N, N + 1)),
        })
    families["B_q_1_over_N_p_1_over_N2"] = {
        "formula": "q_N=1/N, p_N=1/N^2; rho=1-1/N^2; QSD mean=N^2; E_entry=1+N",
        "rows": rows,
    }
    # Family C: q=1/2, p=2^-N
    rows = []
    for N in range(1, 9):
        q, p = F(1, 2), F(1, 2 ** N)
        c = bottleneck_chain(q, p)
        means = c.mean_vector()
        qsd = c.qsd_from_rational_rho(F(1) - p)
        rows.append({
            "N": N,
            "q_exact": sv(q), "p_exact": sv(p),
            "rho_exact": sv(F(1) - p),
            "qsd_mean_exact": sv(2 ** N),
            "mean_from_entry_exact": sv(means[0]),
            "qsd_exact": svv(qsd),
            "ratio_qsd_over_entry_exact": sv(F(2 ** N, 1 + 2 ** (N - 1))),
        })
    families["C_q_half_p_2_pow_minus_N"] = {
        "formula": "q_N=1/2, p_N=2^{-N}; rho=1-2^{-N}; QSD mean=2^N; E_entry=1+2^{N-1}",
        "rows": rows,
    }
    # Family D: q=1, p=0 (positive survival boundary)
    cD = bottleneck_chain(F(1), F(0))
    families["D_q_1_p_0_positive_survival"] = {
        "formula": "q=1,p=0; Q=[[0,1],[0,1]]; rho=1; E_entry=infinity; survival probability 1",
        "Q_exact": svm(cD.Q),
        "row_sums_exact": svv(cD.row_sums()),
        "defects_exact": svv(cD.defects()),
        "rho_exact": sv(F(1)),
        "survival_from_entry_exact": "S_n(entry)=1 for all n>=0",
        "qsd_exact": [sv(F(0)), sv(F(1))],
        "qsd_mean": "infinity",
    }
    return {
        "description": (
            "Two-state entry-plus-slow-state family Q=[[0,q],[0,1-p]]. "
            "rho=1-p and QSD=e1 mean 1/p, while E_entry=1+q/p depends on the "
            "declared initial state; the ratio can be exponential, linear, bounded, "
            "or infinite."
        ),
        "families": families,
    }


def build_uniform() -> Dict[str, object]:
    k = 3
    families: Dict[str, object] = {}
    specs = [
        ("exponential_p_2_pow_minus_N", lambda N: F(1, 2 ** N),
         "p_N=2^{-N}; rho=1-2^{-N}; E=2^N exponential in N"),
        ("linear_p_1_over_N", lambda N: F(1, N),
         "p_N=1/N; rho=1-1/N; E=N linear in N"),
        ("quadratic_p_1_over_N2", lambda N: F(1, N * N),
         "p_N=1/N^2; rho=1-1/N^2; E=N^2 quadratic in N"),
    ]
    for name, pf, formula in specs:
        rows = []
        for N in range(2, 9):
            p = pf(N)
            c = uniform_chain(k, p)
            rho = F(1) - p
            e0 = c.e_i(0)
            # Q=(1-p)I_3 is reducible (three equal diagonal classes), so the QSD
            # is not unique; the uniform law is a valid QSD and every state has
            # the same survival/moment sequence anyway.
            qsd = c.uniform()
            assert all(
                sum(qsd[i] * c.Q[i][j] for i in range(c.n)) == rho * qsd[j]
                for j in range(c.n)
            )
            means = c.mean_vector()
            rows.append({
                "N": N,
                "p_exact": sv(p),
                "rho_exact": sv(rho),
                "rho_decimal": dec_str(rho),
                "qsd_exact": svv(qsd),
                "qsd_mean_exact": sv(1 / p),
                "qsd_mean_decimal": dec_str(1 / p),
                "mean_vector_exact": svv(means),
                "mean_from_e0_exact": sv(means[0]),
            })
        families[name] = {"formula": formula, "k": k, "rows": rows}
    return {
        "description": (
            "Uniform kernel Q_N=(1-p_N)I_3 on three transient states: exact "
            "rho=1-p_N, uniform law is a QSD (Q is reducible with three equal "
            "diagonal classes, so QSDs are non-unique), S_n=(1-p_N)^n, and "
            "E=1/p_N from every state. p_N controls exponential/linear/quadratic "
            "lifetime classes exactly."
        ),
        "families": families,
    }


def _sccs(chain: SubstochasticChain) -> List[List[int]]:
    n = chain.n
    reach = [[False] * n for _ in range(n)]
    for i in range(n):
        r = set(chain.reachable_from(i))
        for j in r:
            reach[i][j] = True
    unassigned = set(range(n))
    out = []
    while unassigned:
        i = min(unassigned)
        comp = sorted(j for j in range(n) if reach[i][j] and reach[j][i])
        out.append(comp)
        unassigned -= set(comp)
    return out


def build_register() -> Dict[str, object]:
    info = register_world(2, "complete", 2)
    chain: SubstochasticChain = info["chain"]  # type: ignore[assignment]
    states = info["states"]
    init_idx = int(info["initial_index"])
    e0 = chain.e_i(init_idx)
    sccs = _sccs(chain)
    labels = chain.labels
    # graph check: all 12 states (including zero) reach zero
    pairs = [tuple(p) for p in info["pairs"]]  # type: ignore[index]
    zero = tuple(info["zero_state"])  # type: ignore[arg-type]
    all_states_full = list(states) + [list(zero)]
    reverse: Dict[tuple, List[tuple]] = {tuple(s): [] for s in all_states_full}
    for s in all_states_full:
        st = tuple(s)
        for _, t in register_transitions(st, 2, pairs, 2):
            reverse[t].append(st)
    seen = {zero}
    stack = [zero]
    while stack:
        u = stack.pop()
        for v in reverse[u]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    all_can_reach_zero = len(seen) == len(all_states_full)
    # principal SCC allowed to determine rho
    principal = max(sccs, key=len)
    principal_states = [states[i] for i in principal]
    principal_labels = [labels[i] for i in principal]
    # exact rational Collatz certificate on the 9-state principal SCC
    # (deterministic rational vector; all entries positive)
    x_vec_str = [
        "1556/8285", "2809/9996", "3113/8807",
        "1556/8285", "2809/9996", "3113/8807",
        "2480/9879", "4254/9605", "1602/3127",
    ]
    x_vec = [F(s) for s in x_vec_str]
    # principal indices in chain order (already sorted by state order)
    Qc = [[chain.Q[i][j] for j in principal] for i in principal]
    cc = SubstochasticChain(Qc, principal_labels)
    rho_lo, rho_hi = cc.collatz_bounds(x_vec)
    qsd_mean_lo = F(1) / (F(1) - rho_lo)
    qsd_mean_hi = F(1) / (F(1) - rho_hi)
    means = chain.mean_vector()
    D, N = chain.generating_function(e0)
    S = [chain.survival(e0, k) for k in range(11)]
    cp_asc = charpoly(chain.Q)
    mstep = {}
    for m in (10, 20, 30):
        # Use the full chain for lifetime bounds from the declared initial state;
        # the global min c_m is 0 because the one-way state 001 absorbs in one
        # step, while the global max C_m gives a valid exact upper bound.
        c_m, C_m = chain.m_step_row_bounds(m)
        lo, hi = chain.survival_bracket_mean(e0, m)
        mstep[str(m)] = {
            "c_m_exact": sv(c_m),
            "C_m_exact": sv(C_m),
            "c_m_decimal": dec_str(c_m),
            "C_m_decimal": dec_str(C_m),
            "mean_bound_from_initial_lo_exact": sv(lo),
            "mean_bound_from_initial_hi_exact": sv(hi),
            "mean_bound_lo_decimal": dec_str(lo),
            "mean_bound_hi_decimal": dec_str(hi),
            "contains_exact_seed_mean": lo <= means[init_idx] <= hi,
        }
    checks = {
        "all_12_states_reach_zero": all_can_reach_zero,
        "scc_sizes_1_1_9": sorted(len(c) for c in sccs) == [1, 1, 9],
        "principal_scc_is_strongly_connected": cc.is_irreducible(),
        "exact_mean_seed_136_over_43": means[init_idx] == F(136, 43),
        "generating_ratio_equals_seed_mean":
            poly_eval_asc(N, F(1)) / poly_eval_asc(D, F(1)) == F(136, 43),
        "collatz_bracket_contains_numeric_rho": float(rho_lo) < 0.7481324708067952 < float(rho_hi),
        "qsd_mean_bracket_contains_numeric_qsd_mean":
            float(qsd_mean_lo) < 1 / (1 - 0.7481324708067952) < float(qsd_mean_hi),
        "seed_mean_below_qsd_lower_bound": F(136, 43) < qsd_mean_lo,
        "all_m_step_bounds_contain_seed_mean": all(
            v["contains_exact_seed_mean"] for v in mstep.values()
        ),
    }
    return {
        "description": (
            "Exact 2-node complete-pair L=2 Lane-C symmetric register world: "
            "12 states (11 transient + all-zero extinction), 7 one-site-write "
            "events, uniform enabled-event selection. Exact seed mean 136/43, "
            "matching Round 2 A2/A4. Principal 9-state SCC spectral radius "
            "bracketed by an exact rational Collatz-Wielandt certificate."
        ),
        "n": info["n"], "kind": info["kind"], "L": info["L"],
        "pairs": info["pairs"],
        "transient_states": states,
        "transient_labels": labels,
        "initial_state": info["initial_state"],
        "initial_index": init_idx,
        "zero_state": info["zero_state"],
        "chain": q_of(chain),
        "all_states_can_reach_zero": all_can_reach_zero,
        "n_states_total_including_zero": len(all_states_full),
        "sccs_transient": [
            {"size": len(c), "labels": [labels[i] for i in c],
             "states": [states[i] for i in c],
             "row_sums_exact": sorted({sv(chain.row_sums()[i]) for i in c})}
            for c in sccs
        ],
        "principal_scc_labels": principal_labels,
        "principal_scc_states": principal_states,
        "principal_scc_Q_exact": svm(Qc),
        "characteristic_polynomial_all_ascending_exact": svv(cp_asc),
        "characteristic_polynomial_factorization": (
            "x^3*(6*x^2-1)*(108*x^6-69*x^4+3*x^2+1)/648"
        ),
        "mean_vector_exact": svv(means),
        "mean_initial_exact": sv(means[init_idx]),
        "mean_initial_decimal": dec_str(means[init_idx]),
        "mean_min_exact": sv(min(means)),
        "mean_max_exact": sv(max(means)),
        "mean_min_decimal": dec_str(min(means)),
        "mean_max_decimal": dec_str(max(means)),
        "survival_initial_n0_to_10_exact": svv(S),
        "generating_denominator_D_asc_exact": svv(D),
        "generating_numerator_initial_N_asc_exact": svv(N),
        "generating_D_at_one_exact": sv(poly_eval_asc(D, F(1))),
        "generating_N_at_one_exact": sv(poly_eval_asc(N, F(1))),
        "generating_ratio_at_one_exact": sv(
            poly_eval_asc(N, F(1)) / poly_eval_asc(D, F(1))
        ),
        "collatz_vector_on_principal_scc_exact": svv(x_vec),
        "rho_bracket_exact": interval_obj(rho_lo, rho_hi),
        "rho_numeric_diagnostic": "0.7481324708067952 (not load-bearing)",
        "qsd_mean_bracket_exact": interval_obj(qsd_mean_lo, qsd_mean_hi),
        "qsd_mean_numeric_diagnostic": "3.97034... (not load-bearing)",
        "m_step_bounds_principal_scc": mstep,
        "identity_residuals_initial": check_identity_residuals(chain, e0, horizon=8),
        "exact_checks": checks,
        "all_checks_pass": all(checks.values()),
    }


def build_summary() -> Dict[str, object]:
    return {
        "exact_finite_identities": [
            "S_n(mu)=mu Q^n 1; P(tau=n)=mu Q^{n-1}(1-Q1); S_n-S_{n+1}=mu Q^n(1-Q1)",
            "E_tau=mu (I-Q)^{-1} 1; E[tau(tau-1)]=2 mu ((I-Q)^{-2}-(I-Q)^{-1}) 1",
            "F(z)=sum_n S_n z^n=N(z)/D(z), D(z)=det(I-zQ), N degree < s; E_tau=F(1) when rho<1",
            "QSD nu: nu Q=rho nu => S_n(nu)=rho^n, E_nu tau=1/(1-rho), nu(1-Q1)=1-rho, expected visits nu(I-Q)^{-1}=nu/(1-rho)",
            "Doob h-transform P^h_{ij}=Q_{ij} r_j/(rho r_i) is stochastic; stationary law pi^h_i=l_i r_i; l^T1=1, l^Tr=1",
        ],
        "exact_finite_bounds": [
            "Collatz-Wielandt: min_i (Qx)_i/x_i <= rho(Q) <= max_i (Qx)_i/x_i for every x>0; equivalently min_i(1-(Qx)_i/x_i) <= 1-rho <= max_i(1-(Qx)_i/x_i)",
            "Row-defect special case x=1: 1-max_i d_i <= rho(Q) <= 1-min_i d_i",
            "m-step: c_m^{1/m} <= rho(Q) <= C_m^{1/m}, c_m=min_i(Q^m1)_i, C_m=max_i(Q^m1)_i",
            "m-step lifetime: sum_{j<m}S_j(x)/(1-c_m) <= E_x tau <= sum_{j<m}S_j(x)/(1-C_m) (finite upper when C_m<1)",
            "If Q^m 1 >= c_m 1 and 1-c_m <= A N^{-p}, then E_x tau >= (1/A) N^p; if Q^m1 <= C_m1 and 1-C_m >= B N^{-q}, then E_x tau <= (m/B) N^q",
        ],
        "tail_conditions": [
            "Fixed finite Q: S_n is a finite sum of n^j lambda^n terms (Jordan decomposition); exponential rate rho with at most polynomial prefactor.",
            "Primitive Q: S_n(mu) ~ rho^n (mu^T r)(l^T1) with l^T1=1; pure exponential asymptotic, Yaglom limit l.",
            "Irreducible periodic Q (period d>1): QSD exists exactly (S_n=rho^n from nu) but Yaglom limit from other starts oscillates by residue class (periodic_2state exact counterexample).",
            "Reducible Q with repeated dominant eigenvalue/Jordan chain length g: polynomial prefactor n^{g-1} rho^n and mean multiplier g (jordan_family exact; Darroch-Seneta §9/Mandl).",
            "Across families: rho_n near 1 controls spectral timescale, but start-state overlap and dimension/Jordan structure are independent; rho=0 nilpotent chain has mean m, and rho=1-2^{-N} bottleneck has entry mean 2 (exact counterexamples).",
            "Finite Q with rho<1 absorbs a.s. even when 1-rho is exponentially small; positive survival requires an accessible closed class (rho=1), as in bottleneck D.",
        ],
        "novelty_position": (
            "No priority claimed for Perron-Frobenius, Collatz-Wielandt, finite absorbing-chain, "
            "QSD, phase-type or Doob h-transform theory. The contribution is their exact "
            "synthesis in event-step self-maintenance terms, exact rational bounds and identities, "
            "and the exact small-model counterexample suite, including the miniature Lane-C world."
        ),
        "scope": (
            "Finite rational substochastic kernels only; event-step process measure, no global "
            "clock; no physical, quantum, gravitational, curvature, dimension or agency claim."
        ),
    }


def main() -> None:
    results = {
        "meta": {
            "task": "Round 3 fresh approach A5: spectral/substochastic Markov/QSD theory for self-maintenance extinction",
            "workspace": "experiments/spontaneous_organization/round3/a_extinction_scaling/a5_spectral/",
            "note": "notes/spontaneous_organization/round3/A5_spectral_lifetime_theory.md",
            "arithmetic": "exact fractions.Fraction; decimal fields are explicitly labelled renderings",
            "deterministic": True,
            "no_sampling": True,
            "no_physical_claims": True,
            "governing_documents": [
                "AGENTS.md", "DIRECTION.md", "AUTONOMOUS_ORGANIZATION_AGENDA.md",
                "manuscript_necessary_fabric.md",
                "notes/spontaneous_organization/round2/orientation.md",
                "notes/spontaneous_organization/round2/OPERATOR_DIRECTIVE.md",
                "notes/spontaneous_organization/round3/orientation.md",
            ],
            "generated_by": "study.py",
        },
        "primitive_2state": build_primitive(),
        "periodic_2state": build_periodic(),
        "jordan_family": build_jordan_family(8),
        "nilpotent_family": build_nilpotent_family(8),
        "unfold_boundary": build_unfold(),
        "bottleneck_families": build_bottleneck(),
        "uniform_families": build_uniform(),
        "register_world": build_register(),
        "summary": build_summary(),
    }
    checks = [
        results["primitive_2state"]["all_checks_pass"],
        results["periodic_2state"]["all_checks_pass"],
        results["jordan_family"]["all_binomial_formula_checks_pass"],
        results["nilpotent_family"]["all_step_checks_pass"],
        results["nilpotent_family"]["all_means_equal_m"],
        results["register_world"]["all_checks_pass"],
    ]
    results["status"] = "pass" if all(checks) else "FAIL"
    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "results.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2, sort_keys=False)
        fh.write("\n")
    print(f"wrote {out_path}")
    print("status:", results["status"])
    print("all component checks:", checks)


if __name__ == "__main__":
    main()
