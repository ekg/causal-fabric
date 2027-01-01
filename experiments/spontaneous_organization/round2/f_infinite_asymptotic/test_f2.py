"""Unit tests for the F2 active-connectivity maintenance model (pytest)."""
from __future__ import annotations

from fractions import Fraction

import pytest
import sympy as sp

import f2_core as fc


def main_params() -> fc.Params:
    return fc.Params(Fraction(1), Fraction(10), Fraction(1), Fraction(1), Fraction(0))


def test_states_and_transitions_valid():
    for N in range(1, 8):
        states = fc.states(N)
        assert len(states) == sum(N - 2 * d + 1 for d in range(N // 2 + 1))
        assert all(a + 2 * d <= N and a >= 0 and d >= 0 for a, d in states)
        for s in states:
            assert s in states
            for t, r in fc.lumped_transitions(N, s, main_params()):
                assert t in states
                assert r >= 0


def test_beta_zero_reduces_to_fixed_contact_process():
    for N in (4, 5, 6):
        p = fc.Params(Fraction(4, 5), Fraction(0), Fraction(1), Fraction(1), Fraction(0))
        E = fc.expected_times_exact(N, p)
        cp = fc.fixed_cp_expected_times_exact(N, Fraction(4, 5))
        # beta=0: only d=0 states are reachable from the no-link initial class
        for a in range(N + 1):
            assert E[(a, 0)] == cp[a]


def test_neutral_pairing_deltaD_equals_deltaA():
    for N in (4, 5):
        p = fc.Params(Fraction(4, 5), Fraction(10), Fraction(1), Fraction(1), Fraction(1))
        E = fc.expected_times_exact(N, p)
        cp = fc.fixed_cp_expected_times_exact(N, Fraction(4, 5))
        for s, val in E.items():
            assert val == cp[fc.active_count(s)]


def test_micro_lumpability_and_exact_E1_equality():
    p = main_params()
    for N in (4, 5):
        lc = fc.micro_lumpability_check(N, p)
        assert lc["lumpable"] and lc["covers_all_lumped_states"]
        mE = fc.micro_expected_time_exact(N, p, (frozenset(), frozenset({0})))
        lE = fc.expected_times_exact(N, p)[(1, 0)]
        assert mE == lE


def test_drift_relation_exact():
    p = main_params()
    for N in (4, 5, 6):
        for s in fc.states(N):
            dl = fc.drift_lumped(N, s, p)
            do = fc.drift_ode_exact_from_finite(N, s, p)
            a, d = s
            assert dl[0] - do[0] == p.beta * a / N
            assert dl[1] - do[1] == -p.beta * a / (2 * N)


def test_symbolic_saddle_node_and_jump_density():
    u, lam, delta, kap = sp.symbols("u lam delta kappa", positive=True)
    F = sp.expand(
        lam - 1 + (lam * (1 - kap) - delta) * u
        - 2 * kap * lam * u ** 2 - kap * lam * u ** 3
    )
    Fp = sp.diff(F, u)
    kap_sn = (1 - delta) / ((1 + u) * (1 + 3 * u + 2 * delta * u ** 2))
    lam_sn = (1 + 3 * u + 2 * delta * u ** 2) / ((1 + u) * (1 + 2 * u))
    assert sp.simplify(F.subs({kap: kap_sn, lam: lam_sn})) == 0
    assert sp.simplify(Fp.subs({kap: kap_sn, lam: lam_sn})) == 0
    u_plus = -1 + sp.sqrt((1 - delta) / kap)
    A_jump = sp.simplify(kap * u_plus * (1 + u_plus))
    assert sp.simplify(A_jump - ((1 - delta) - sp.sqrt(kap * (1 - delta)))) == 0


def test_bistability_example_values():
    # Main parameters: kappa=1/10, delta=0; lambda_SN exact value
    lam_sn = (-46 + 31 * sp.sqrt(31)) / 205
    assert 0.6175 < float(lam_sn) < 0.6176
    # At lambda=1, jump density A=1-sqrt(1/10)
    A_jump = 1 - sp.sqrt(sp.Rational(1, 10))
    assert 0.6837 < float(A_jump) < 0.6838
    # Exact finite-N: bistable lambda=4/5 has E1 bigger than fixed CP at N=8
    p = fc.Params(Fraction(4, 5), Fraction(10), Fraction(1), Fraction(1), Fraction(0))
    E = fc.expected_times_exact(8, p)
    cp = fc.fixed_cp_expected_times_exact(8, Fraction(4, 5))
    assert E[(1, 0)] > 2 * cp[1]
    assert E[(1, 0)] > 0


def test_exact_E1_positive_and_fractional():
    p = main_params()
    E = fc.expected_times_exact(6, p)
    assert isinstance(E[(1, 0)], Fraction)
    assert E[(1, 0)] > 0
    assert E[(0, 0)] == 0


def test_all_states_reach_empty():
    p = main_params()
    for N in (4, 5, 6):
        all_states = fc.states(N)
        for start in all_states:
            seen = {start}
            stack = [start]
            while stack:
                s = stack.pop()
                for t, r in fc.lumped_transitions(N, s, p):
                    if r > 0 and t not in seen:
                        seen.add(t)
                        stack.append(t)
            assert (0, 0) in seen

