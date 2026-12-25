"""Tests for Round-23 Shannon-surviving operational separation lane."""
from __future__ import annotations
from fractions import Fraction
from experiments.round23_separation import core, sections


def test_instance_and_operation_mapping():
    r = sections.check_instance_definition()
    assert r["passed"]
    assert len(core.INTERFERENCE) == 11
    assert core.SIDE_INFO[1] == set(range(1, 12)) - {1, 4, 5}
    assert core.INTERFERENCE[11] == {4, 6}


def test_shannon_witness_exact():
    r = sections.check_shannon_relaxation()
    assert r["passed"], r
    assert r["shannon_vector"]["normalized_H_Y"] == "5/2"
    assert r["shannon_vector"]["raw_witness_values_sample"]["h(Y)"] == 25
    assert r["shannon_vector"]["source_independence"]
    assert r["shannon_vector"]["submodularity"]
    assert r["shannon_vector"]["submod_checks"] == 8386560
    assert r["T_profile"]["ok"]


def test_zhang_yeung_exact_certificate():
    r = sections.check_non_shannon_certificate()
    assert r["passed"], r
    cert = r["certificate"]
    assert cert["target"] == cert["final_expression"]
    assert cert["normalized_bound"] == "28/11"
    assert cert["gap_over_shannon"] == "1/22"
    assert cert["intrinsic_inequalities"]["zhang_yeung"] == 2
    assert all(Fraction(v) >= 0 for v in cert["final_ineq_weights"].values())


def test_operational_clique_code_and_bounds():
    r = sections.check_operational_code_and_asymptotics()
    assert r["passed"], r
    code = r["code"]
    assert code["states_checked"] == 2048
    assert code["broadcast_classes"] == 8
    assert code["uniform_fiber_sizes"] == [256]
    bounds = r["bounds"]
    assert bounds["operational_lower_bound"] == "28/11"
    assert bounds["operational_explicit_upper_bound"] == "3"
    assert bounds["shannon_relaxation_value"] == "5/2"
    assert bounds["gap_lower_minus_shannon"] == "1/22"
