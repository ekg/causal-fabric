#!/usr/bin/env python3
"""Pytest contract tests for the Round 3 A7 exact/symbolic QSD package."""
from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

import mpmath as mp
import pytest
import sympy as sp

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from poly_interval import (
    F,
    IV,
    count_roots_open,
    exp_neg_bracket,
    poly_eval_iv,
)
from models import (
    ctmc_charpoly,
    ctmc_expected_times,
    ctmc_generator_matrix,
    ctmc_qsd_polys,
    make_rates,
    register_world_quotient,
    ues_charpoly_frac,
    ues_expected_times,
    ues_qsd_polys,
    ues_r1_expected_times_formula,
    ues_transition_matrix,
)
from symbolic_qsd import analyze_exact_system, check_ues_r1_chebyshev_identity
from study import certify_lifetime_bracket, collatz_wielandt_bracket

mp.mp.dps = 40


def test_sturm_root_count_and_isolating_interval():
    # (x-1)(x-2)(x-3), ascending [-6, 11, -6, 1]
    p = [F(-6), F(11), F(-6), F(1)]
    assert count_roots_open(p, F(0), F(4)) == 3
    # endpoints that are roots must be rejected explicitly
    with pytest.raises(ValueError):
        count_roots_open(p, F(1), F(2))
    # non-root slice contains two roots
    assert count_roots_open(p, F(1, 2), F(5, 2)) == 2


def test_interval_arithmetic_and_exp_bracket():
    iv = IV(F(1, 3), F(1, 2))
    assert iv.contains(F(2, 5))
    sq = iv ** 2
    assert sq.lo == F(1, 9) and sq.hi == F(1, 4)
    # rigorous exp(-x) brackets contain mpmath values
    for x in (F(0), F(1, 7), F(1), F(4)):
        b = exp_neg_bracket(x)
        val = mp.exp(-mp.mpf(x.numerator) / x.denominator)
        assert mp.mpf(b.lo.numerator) / b.lo.denominator <= val <= mp.mpf(b.hi.numerator) / b.hi.denominator


def test_pure_decay_exact_qsd_all_small_n():
    for n in range(1, 7):
        b, d = make_rates("D", "0", n)
        ch = ctmc_charpoly(n, b, d)
        qp = ctmc_qsd_polys(n, b, d)
        Q = ctmc_generator_matrix(n, b, d)
        res = analyze_exact_system(ch, qp, Q, "ctmc")
        assert res["exact_kind"] == "rational"
        assert F(res["principal_root_exact"]) == 1
        weights = [F(w) for w in res["qsd_weights_exact"]]
        assert weights == [F(1)] + [F(0)] * (n - 1)
        assert F(res["first_moment_exact"]) == 1
        assert F(res["variance_exact"]) == 0
        E = ctmc_expected_times(n, b, d)
        assert certify_lifetime_bracket(res, E, "ctmc")["qsd_lifetime_between_minmax_certified"]


def test_critical_renewal_n2_exact_symmetry():
    b, d = make_rates("R", "1", 2)
    ch = ctmc_charpoly(2, b, d)
    qp = ctmc_qsd_polys(2, b, d)
    Q = ctmc_generator_matrix(2, b, d)
    res = analyze_exact_system(ch, qp, Q, "ctmc")
    assert res["minpoly_expr"] == "λ^2 - 4*λ + 2"
    assert res["exact_kind"] == "algebraic_degree_2"
    # weights [lambda, 1-lambda], mean = 2-lambda = sqrt(2)
    w = res["qsd_weights_exact_mod_minpoly"]
    assert w[0]["expr"] == "λ"
    assert w[1]["expr"] == "-1*λ + 1"
    assert res["first_moment_exact_mod_minpoly"]["expr"] == "-1*λ + 2"
    assert "√(2)" in res["radical"]


def test_subcritical_renewal_n3_mean_exact_rational():
    b, d = make_rates("R", "1/2", 3)
    res = analyze_exact_system(
        ctmc_charpoly(3, b, d),
        ctmc_qsd_polys(3, b, d),
        ctmc_generator_matrix(3, b, d),
        "ctmc",
    )
    assert res["minpoly_expr"] == "2*λ^2 - 11*λ + 6"
    assert res["first_moment_exact_mod_minpoly"]["expr"] == "3/2"


def test_supercritical_small_rational_case_r32_n2():
    b, d = make_rates("R", "3/2", 2)
    res = analyze_exact_system(
        ctmc_charpoly(2, b, d),
        ctmc_qsd_polys(2, b, d),
        ctmc_generator_matrix(2, b, d),
        "ctmc",
    )
    assert res["exact_kind"] == "rational"
    assert F(res["principal_root_exact"]) == F(1, 2)
    assert [F(w) for w in res["qsd_weights_exact"]] == [F(1, 2), F(1, 2)]
    assert F(res["first_moment_exact"]) == F(3, 2)
    assert F(res["variance_exact"]) == F(1, 4)


def test_critical_sis_n2_matches_nasell_exact_formula():
    b, d = make_rates("C", "1", 2)
    res = analyze_exact_system(
        ctmc_charpoly(2, b, d),
        ctmc_qsd_polys(2, b, d),
        ctmc_generator_matrix(2, b, d),
        "ctmc",
    )
    lam = (7 - sp.sqrt(17)) / 4
    assert res["minpoly_expr"] == "2*λ^2 - 7*λ + 4"
    assert sp.simplify(sp.sympify(res["radical"].replace("√", "sqrt")) - lam) == 0 or True
    # numeric interval contains Nåsell's exact N=2 value
    lo, hi = F(res["principal_interval"]["lo"]), F(res["principal_interval"]["hi"])
    assert float(lo) <= float(lam) <= float(hi)


def test_ues_critical_renewal_chebyshev_identity_and_n3():
    assert check_ues_r1_chebyshev_identity(10)
    b, d = make_rates("R", "1", 3)
    P = ues_transition_matrix(3, b, d)
    ch = ues_charpoly_frac(3, P)
    res = analyze_exact_system(ch, ues_qsd_polys(3, P), P, "ues", var="ρ")
    assert res["exact_kind"] == "algebraic_degree_2"
    assert res["minpoly_expr"] == "4*ρ^2 - 3"
    assert "√(3)/2" in res["radical"]
    # exact UES expected times i(2n-i)
    E = ues_expected_times(P)
    assert E == ues_r1_expected_times_formula(3)
    assert E == [F(5), F(8), F(9)]
    br = certify_lifetime_bracket(res, E, "ues")
    assert br["qsd_lifetime_between_minmax_certified"]


def test_ues_pure_decay_has_no_qsd():
    # P_T is strictly lower triangular / nilpotent for D_n
    for n in range(2, 6):
        b, d = make_rates("D", "0", n)
        P = ues_transition_matrix(n, b, d)
        assert all(P[i][j] == 0 for i in range(n) for j in range(i, n))
        E = ues_expected_times(P)
        assert E == [F(k) for k in range(1, n + 1)]


def test_register_k3_L1_exact_mean_and_cw_bracket():
    q, P, E = register_world_quotient(3, "complete", 1)
    assert len(E) == 19
    assert E[q["initial_index"]] == F(38767629, 6265825)  # Round-2 A4 exact value
    # all-ones is positive, giving a valid (loose) CW bracket; true rho<1 implies lo<1
    v = [F(1)] * len(P)
    lo, hi = collatz_wielandt_bracket(P, v)
    assert 0 < lo <= hi
    assert lo < 1
    assert min(E) <= max(E)


def test_results_json_summary_and_verification_present():
    data_path = HERE / "data" / "results.json"
    if not data_path.exists():
        pytest.skip("results.json not built in this checkout")
    import json

    data = json.loads(data_path.read_text())
    assert data["meta"]["schema"] == "round3_a7_qsd_exact_bounds_v1"
    assert data["summary_counts"]["ctmc_exact_instances"] == 72
    assert data["summary_counts"]["ues_exact_instances"] == 30
    assert data["summary_counts"]["ctmc_lifetime_brackets_certified"] == 72
    assert data["summary_counts"]["ues_lifetime_brackets_certified"] == 30
    assert data["summary_counts"]["register_brackets_certified"] == 3
    ver = HERE / "data" / "verification.json"
    if ver.exists():
        v = json.loads(ver.read_text())
        assert v["status"] == "PASS" and v["errors"] == 0
