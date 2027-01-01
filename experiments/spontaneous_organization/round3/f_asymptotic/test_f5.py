"""pytest unit tests for Round 3 F5 (linear budding + threshold branching)."""
from __future__ import annotations

from fractions import Fraction

import pytest
import sympy as sp

import f5_core as fc


def main_params() -> fc.BudParams:
    return fc.BudParams(Fraction(4, 5), Fraction(10), Fraction(5), Fraction(1), Fraction(1), Fraction(1))


def test_states_and_transitions_valid():
    for N in range(1, 8):
        st = fc.states(N)
        assert all(a >= 0 and b >= 0 and a + 2 * b <= N for a, b in st)
        for s in st:
            for t, r in fc.lumped_transitions(N, s, main_params()):
                assert t in st
                assert r >= 0
                a, b = s
                A = a + b
                # active count cannot change by more than 2 in one event
                assert abs(fc.active_count(t) - A) <= 2


def test_drift_equals_N_times_ode_exactly():
    p = main_params()
    for N in (5, 6):
        for s in fc.states(N):
            dl = fc.drift_lumped(N, s, p)
            do = fc.drift_ode_times_N_exact(N, s, p)
            assert dl == do


def test_threshold_symbolic_identity_and_beta_zero():
    p = fc.BudParams(Fraction(4, 5), Fraction(0), Fraction(5), Fraction(1), Fraction(1), Fraction(1, 2))
    assert fc.invasion_threshold(p) == p.delta_A
    # symbolic determinant vanishes at threshold
    lam, beta, gamma, omega, dA, dB = sp.symbols("lam beta gamma omega dA dB", positive=True)
    x, z = sp.symbols("x z")
    A = x + z
    F = 1 - x - 2 * z
    xp = lam * A * F - beta * x * F - dA * x + (2 * gamma + omega) * z + 2 * lam * A * z
    zp = beta * x * F - (gamma + omega + dB) * z - lam * A * z
    J0 = sp.Matrix([[sp.diff(xp, x), sp.diff(xp, z)],
                    [sp.diff(zp, x), sp.diff(zp, z)]]).subs({x: 0, z: 0})
    q = gamma + omega + dB
    th = (dA * q + beta * (dB - gamma)) / (beta + q)
    assert sp.simplify(J0.det().subs(lam, th)) == 0
    assert sp.simplify((th - dA) - beta * (dB - gamma - dA) / (beta + q)) == 0
    assert sp.simplify(th.subs(dB, dA + gamma) - dA) == 0


def test_neutral_control_total_active_fixed_cp():
    # delta_B = delta_A, gamma = omega = 0: A=a+b is exactly fixed CP
    p = fc.BudParams(Fraction(4, 5), Fraction(10), Fraction(0), Fraction(0), Fraction(1), Fraction(1))
    for N in (5, 6):
        E = fc.expected_times_exact(N, p)
        cp = fc.fixed_cp_expected_times_exact(N, p.lam / p.delta_A)
        for s, val in E.items():
            assert val == cp[fc.active_count(s)] / p.delta_A


def test_beta_zero_reduces_to_fixed_cp():
    p = fc.BudParams(Fraction(4, 5), Fraction(0), Fraction(5), Fraction(1), Fraction(1), Fraction(1, 2))
    N = 6
    E = fc.expected_times_exact(N, p)
    cp = fc.fixed_cp_expected_times_exact(N, p.lam / p.delta_A)
    for a in range(N + 1):
        assert E[(a, 0)] == cp[a] / p.delta_A


def test_micro_lumpability_and_exact_E_equality():
    p = main_params()
    for N in (4, 5):
        lc = fc.micro_lumpability_check(N, p)
        assert lc["lumpable"] and lc["covers_all_lumped_states"]
    init = (frozenset(), frozenset({0}))
    assert fc.micro_expected_time_exact(4, p, init) == fc.expected_times_exact(4, p)[(1, 0)]


def test_zero_baseline_exact_equilibrium_and_stability():
    p = fc.BudParams(Fraction(0), Fraction(10), Fraction(5), Fraction(0), Fraction(1), Fraction(1))
    x, z = Fraction(17, 30), Fraction(17, 120)
    assert fc.ode_rhs_exact(x, z, p) == (0, 0)
    trace, det = fc.stability_signs(x, z, p)
    assert trace < 0 and det > 0
    assert fc.invasion_threshold(p) == Fraction(-17, 8)


def test_harmful_feedback_exact_threshold_and_empty_stability():
    p = fc.BudParams(Fraction(2), Fraction(10), Fraction(1), Fraction(0), Fraction(1), Fraction(5))
    assert fc.invasion_threshold(p) == Fraction(23, 8)
    M = fc.branching_matrix(p)
    trace = M[0][0] + M[1][1]
    det = M[0][0] * M[1][1] - M[0][1] * M[1][0]
    assert trace < 0 and det > 0  # empty state locally stable at lam=2
    trace0, det0 = fc.stability_signs(Fraction(0), Fraction(0), p)
    assert trace0 == trace and det0 == det


def test_threshold_equality_witness_neutral_zero_eigenvalue():
    p = fc.BudParams(Fraction(0), Fraction(3), Fraction(2), Fraction(0), Fraction(1), Fraction(1))
    assert fc.invasion_threshold(p) == 0
    assert p.beta * (p.gamma - p.delta_B) == p.delta_A * (p.delta_B + p.gamma + p.omega) == 3
    M = fc.branching_matrix(p)
    J0 = fc.jacobian_at(Fraction(0), Fraction(0), p)
    assert M == J0 == fc.empty_state_jacobian(p)
    assert M == [[Fraction(-4), Fraction(4)], [Fraction(3), Fraction(-3)]]
    trace, det = fc.stability_signs(Fraction(0), Fraction(0), p)
    assert trace == -7 and det == 0
    eigs = fc.exact_2x2_eigenvalues(M)
    assert set(eigs) == {Fraction(0), Fraction(-7)}
    assert max(eigs) == 0  # neutral zero eigenvalue, no positive eigenvalue
    assert not (trace < 0 and det > 0)  # not linearly asymptotically stable
    v0 = (Fraction(1), Fraction(1))
    mv0 = tuple(M[i][0] * v0[0] + M[i][1] * v0[1] for i in range(2))
    assert mv0 == (Fraction(0), Fraction(0))


def test_strictly_negative_threshold_is_saddle_at_lam0():
    p = fc.BudParams(Fraction(0), Fraction(10), Fraction(5), Fraction(0), Fraction(1), Fraction(1))
    assert fc.invasion_threshold(p) == Fraction(-17, 8)
    assert fc.empty_state_jacobian(p) == fc.branching_matrix(p)
    trace, det = fc.stability_signs(Fraction(0), Fraction(0), p)
    assert trace < 0 and det < 0  # one positive and one negative eigenvalue


def test_protection_only_threshold_formula():
    p = fc.BudParams(Fraction(4, 5), Fraction(10), Fraction(0), Fraction(0), Fraction(1), Fraction(1, 2))
    assert fc.invasion_threshold(p) == Fraction(11, 21)
    assert fc.invasion_threshold(p) < p.delta_A


def test_F2_quadratic_pairing_threshold_invariance_symbolic():
    lam, beta, omega, dD, dA = sp.symbols("lam beta omega dD dA", positive=True)
    x, y = sp.symbols("x y")
    A = x + 2 * y
    fx = lam * A * (1 - A) - dA * x - beta * x**2 + 2 * (omega + dD) * y
    fy = beta * x**2 / 2 - (omega + 2 * dD) * y
    J0 = sp.Matrix([[sp.diff(fx, x), sp.diff(fx, y)],
                    [sp.diff(fy, x), sp.diff(fy, y)]]).subs({x: 0, y: 0})
    assert sp.simplify(J0[1, 0]) == 0
    assert sp.simplify(J0.det() - (dA - lam) * (omega + 2 * dD)) == 0
    # neutral delta_D = delta_A: total active drift is fixed CP
    assert sp.simplify((fx + 2 * fy).subs(dD, dA) - (lam * A * (1 - A) - dA * A)) == 0


def test_all_states_reach_empty_and_exact_finite_fraction():
    p = main_params()
    for N in (4, 5):
        for start in fc.states(N):
            seen = {start}
            stack = [start]
            while stack:
                s = stack.pop()
                for t, r in fc.lumped_transitions(N, s, p):
                    if r > 0 and t not in seen:
                        seen.add(t)
                        stack.append(t)
            assert (0, 0) in seen
    e1 = fc.expected_times_exact(6, p)[(1, 0)]
    assert isinstance(e1, Fraction) and e1 > 0
