#!/usr/bin/env python3
"""Pytest contract tests for Round 3 A5 spectral lifetime study."""
from __future__ import annotations

import json
import os
from fractions import Fraction
from math import comb

import pytest

from substochastic import F, mat_pow, poly_eval_asc, vec_dot
from models import (
    bottleneck_chain,
    jordan_block,
    nilpotent_chain,
    periodic_2state,
    primitive_2state,
    register_world,
    unfold_chain,
    uniform_chain,
)

HERE = os.path.dirname(os.path.abspath(__file__))


def test_primitive_identities_and_qsd():
    c = primitive_2state()
    rho = F(3, 4)
    l = [F(1, 2), F(1, 2)]
    assert c.is_primitive()
    assert c.qsd_from_rational_rho(rho) == l
    assert c.survival(l, 0) == 1
    for n in range(8):
        assert c.survival(l, n) == rho ** n
    assert c.mean(l) == F(4)
    assert c.mean_vector() == [F(5), F(3)]
    assert c.variance(c.e_i(0)) == F(12)
    # Doob transform and stationary law
    rvec = [F(4, 3), F(2, 3)]
    P = c.doob_transform(rvec, rho)
    pi = [l[i] * rvec[i] for i in range(2)]
    assert all(sum(row) == 1 for row in P)
    assert [sum(pi[i] * P[i][j] for i in range(2)) for j in range(2)] == pi
    assert [pi[i] / rvec[i] for i in range(2)] == l
    # exact mean identity via generating function
    D, N = c.generating_function(c.e_i(0))
    assert poly_eval_asc(N, F(1)) / poly_eval_asc(D, F(1)) == F(5)
    assert [x for x in N] == [F(1), F(1, 4)]
    assert D == [F(1), F(-3, 4)]


def test_collatz_and_mstep_bounds():
    c = primitive_2state()
    lo, hi = c.collatz_bounds([F(2), F(1)])
    assert lo == hi == F(3, 4)
    # row-defect special case is valid but loose for primitive motif
    lo2, hi2 = c.collatz_bounds([F(1), F(1)])
    assert lo2 <= F(3, 4) <= hi2
    # m-step lifetime bounds bracket the exact mean
    mean = c.mean(c.e_i(0))
    lo_m, hi_m = c.survival_bracket_mean(c.e_i(0), 4)
    assert lo_m <= mean <= hi_m
    c_m, C_m = c.m_step_row_bounds(4)
    assert F(0) < c_m <= C_m < F(1)
    assert c_m <= F(3, 4) ** 4 <= C_m


def test_periodic_no_yaglom_but_qsd_exact():
    c = periodic_2state()
    rho = F(1, 2)
    l = [F(1, 3), F(2, 3)]
    assert c.is_irreducible() and not c.is_primitive()
    assert c.period() == 2
    assert c.qsd_from_rational_rho(rho) == l
    for n in range(6):
        # QSD survival is pure rho^n even though periodic
        assert c.survival(l, n) == rho ** n
        # conditional law from e0 alternates between pure states
        dist = c.distribution_after(c.e_i(0), n)
        s = sum(dist)
        cond = [x / s for x in dist]
        expected = [F(1), F(0)] if n % 2 == 0 else [F(0), F(1)]
        assert cond == expected
    assert c.mean_vector() == [F(8, 3), F(5, 3)]
    assert c.mean(l) == F(2)


def test_jordan_polynomial_tail_and_mean_multiplier():
    for m in range(1, 8):
        c = jordan_block(m)
        e0 = c.e_i(0)
        if m >= 2:
            assert c.is_irreducible() is False
        # rho stays 1/2 for every m; QSD is last state
        assert c.qsd_from_rational_rho(F(1, 2)) == [F(1) if i == m - 1 else F(0) for i in range(m)]
        assert c.mean_vector() == [F(2 * (m - i)) for i in range(m)]
        assert c.mean(e0) == F(2 * m)
        assert c.mean(c.e_i(m - 1)) == F(2)
        for t in range(0, 12):
            lhs = c.survival(e0, t)
            rhs = F(1, 2) ** t * sum(comb(t, k) for k in range(min(t, m - 1) + 1))
            assert lhs == rhs


def test_nilpotent_rho_zero_long_lifetime():
    for m in range(1, 8):
        c = nilpotent_chain(m)
        assert c.row_sums()[-1] == F(0)
        assert all(x == F(1) for x in c.row_sums()[:-1])
        # Q^m = 0, all eigenvalues 0, but deterministic lifetime m from s0
        assert mat_pow(c.Q, m) == [[F(0)] * m for _ in range(m)]
        assert c.mean(c.e_i(0)) == F(m)
        assert c.mean(c.e_i(m - 1)) == F(1)
        assert c.mean_vector() == [F(m - i) for i in range(m)]
        for t in range(0, m + 2):
            assert c.survival(c.e_i(0), t) == (F(1) if t < m else F(0))


def test_unfold_discontinuity():
    c0 = unfold_chain(F(0))
    assert c0.mean_vector() == [F(4), F(2)]
    assert not c0.is_irreducible()
    # polynomial prefactor at repeated Perron eigenvalue 1/2
    for t in range(7):
        assert c0.survival(c0.e_i(0), t) == F(1, 2) ** t * (1 + t)
    c1 = unfold_chain(F(1, 8))
    assert c1.is_primitive()
    assert c1.mean_vector() == [F(16, 3), F(10, 3)]
    assert c1.qsd_from_rational_rho(F(3, 4)) == [F(1, 3), F(2, 3)]
    # exact survival formula with dominant 3/4 and second eigenvalue 1/4
    for t in range(7):
        assert c1.survival(c1.e_i(0), t) == F(3, 2) * F(3, 4) ** t - F(1, 2) * F(1, 4) ** t
        assert c1.survival(c1.e_i(1), t) == F(3, 4) ** (t + 1) + F(1, 4) ** (t + 1)


def test_bottleneck_spectral_vs_entry():
    # exponential QSD timescale but bounded entry lifetime
    q = p = F(1, 2 ** 8)
    c = bottleneck_chain(q, p)
    assert c.mean_vector() == [F(2), F(256)]
    assert c.qsd_from_rational_rho(F(255, 256)) == [F(0), F(1)]
    assert c.qsd_mean_from_rho(F(255, 256)) == F(256)
    # linear QSD timescale, linear entry lifetime with different degree
    c2 = bottleneck_chain(F(1, 8), F(1, 64))
    assert c2.mean_vector() == [F(9), F(64)]
    # positive survival boundary
    cD = bottleneck_chain(F(1), F(0))
    assert cD.row_sums() == [F(1), F(1)]
    assert cD.defects() == [F(0), F(0)]


def test_uniform_scaling_classes():
    for k in (1, 3):
        for N in range(2, 9):
            ce = uniform_chain(k, F(1, 2 ** N))
            assert ce.mean_vector() == [F(2 ** N)] * k
            cl = uniform_chain(k, F(1, N))
            assert cl.mean_vector() == [F(N)] * k
            cq = uniform_chain(k, F(1, N * N))
            assert cq.mean_vector() == [F(N * N)] * k
            # uniform law is a QSD in every case
            nu = ce.uniform()
            rho = F(1) - F(1, 2 ** N)
            assert all(
                sum(nu[i] * ce.Q[i][j] for i in range(k)) == rho * nu[j]
                for j in range(k)
            )


def test_register_world_exact_values():
    info = register_world(2, "complete", 2)
    c = info["chain"]
    init = info["initial_index"]
    assert init == info["labels"].index("100")
    assert c.n == 11
    assert c.mean(c.e_i(init)) == F(136, 43)
    means = c.mean_vector()
    assert min(means) == F(1) and max(means) == F(277, 43)
    # all 12 states reach zero; checked in study, verify reverse graph here
    from models import register_transitions
    pairs = [tuple(p) for p in info["pairs"]]
    zero = tuple(info["zero_state"])
    all_states = [tuple(s) for s in info["states"]] + [zero]
    rev = {s: [] for s in all_states}
    for s in all_states:
        for _, t in register_transitions(s, 2, pairs, 2):
            rev[t].append(s)
    seen = {zero}
    stack = [zero]
    while stack:
        u = stack.pop()
        for v in rev[u]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    assert len(seen) == 12
    # generating function ratio equals exact mean
    D, N = c.generating_function(c.e_i(init))
    assert poly_eval_asc(N, F(1)) / poly_eval_asc(D, F(1)) == F(136, 43)
    assert poly_eval_asc(D, F(1)) == F(215, 648)
    assert poly_eval_asc(N, F(1)) == F(85, 81)


def test_register_collatz_bracket_exact():
    info = register_world(2, "complete", 2)
    c = info["chain"]
    principal = [i for i in range(c.n) if info["labels"][i] not in ("001", "002")]
    Qc = [[c.Q[i][j] for j in principal] for i in principal]
    from substochastic import SubstochasticChain
    cc = SubstochasticChain(Qc)
    xvec = [F(s) for s in [
        "1556/8285", "2809/9996", "3113/8807",
        "1556/8285", "2809/9996", "3113/8807",
        "2480/9879", "4254/9605", "1602/3127",
    ]]
    lo, hi = cc.collatz_bounds(xvec)
    assert lo <= hi
    assert float(hi - lo) < 1e-6
    assert F(136, 43) < F(1) / (F(1) - lo)
    # m-step bounds on full chain bracket the exact mean
    e0 = c.e_i(info["initial_index"])
    lo_m, hi_m = c.survival_bracket_mean(e0, 20)
    assert lo_m <= F(136, 43) <= hi_m
    assert hi_m - F(136, 43) < F(1, 50)


def test_results_json_status_pass():
    path = os.path.join(HERE, "data", "results.json")
    assert os.path.exists(path)
    with open(path) as fh:
        res = json.load(fh)
    assert res["status"] == "pass"
    assert res["primitive_2state"]["all_checks_pass"]
    assert res["periodic_2state"]["all_checks_pass"]
    assert res["jordan_family"]["all_binomial_formula_checks_pass"]
    assert res["nilpotent_family"]["all_step_checks_pass"]
    assert res["register_world"]["all_checks_pass"]
    assert res["meta"]["no_physical_claims"] is True
