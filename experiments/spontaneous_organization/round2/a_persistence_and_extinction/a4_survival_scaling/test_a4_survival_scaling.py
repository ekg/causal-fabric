#!/usr/bin/env python3
"""Pytest contract tests for Round 2 Program A4 survival-scaling artifacts."""
from __future__ import annotations

import sys

sys.dont_write_bytecode = True

import json
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import models as M  # noqa: E402
import register_model as RM  # noqa: E402
import study  # noqa: E402

DATA = HERE / "data" / "results.json"


def load_results():
    return json.loads(DATA.read_text(encoding="utf-8"))


def test_pure_decay_measure_dependence_and_bounds():
    assert M.harmonic(1) == Fraction(1)
    assert M.harmonic(4) == Fraction(25, 12)
    assert M.pure_decay_expected_from_active(4) == Fraction(25, 12)
    # UES event count is deterministic n, while CTMC is H_n
    r = load_results()
    row = next(x for x in r["pure_decay"]["harmonic_table_n1_20"] if x["n"] == 16)
    assert row["ue_event_lifetime_from_all_active"] == 16
    assert row["H_n"]["numerator"] == "2436559"
    assert row["H_n"]["denominator"] == "720720"


def test_renewal_exact_identities():
    for n in range(1, 10):
        assert M.renewal_expected_from_one(Fraction(1), n) == M.harmonic(n)
        assert M.renewal_expected_from_all(Fraction(1), n) == Fraction(n)
        assert M.renewal_event_steps_from_one(1, n) == 2 * n - 1
    assert M.renewal_expected_from_one(Fraction(2), 4) == Fraction(1, 1) + Fraction(2, 2) + Fraction(4, 3) + Fraction(8, 4) == Fraction(16, 3)
    # subcritical all-active bracket H_n <= E_n <= H_n/(1-rho)
    for n in (4, 8, 12):
        h = M.harmonic(n)
        en = M.renewal_expected_from_all(Fraction(1, 2), n)
        assert h <= en <= 2 * h
    # supercritical simple bracket rho^{n-1}/n <= E_1 <= rho^n/(rho-1)
    for n in (2, 4, 8):
        e1 = M.renewal_expected_from_one(Fraction(2), n)
        assert Fraction(2 ** (n - 1), n) <= e1 <= Fraction(2 ** n, 1)


def test_contact_identities_and_critical_bracket():
    for c in (Fraction(1, 2), Fraction(1), Fraction(3, 2), Fraction(2)):
        for n in range(1, 9):
            assert M.contact_expected_from_one(c, n) == M.contact_expected_from_one_sum(c, n)
    # elementary critical bracket (1/4)ln n <= E_1 <= 1+ln n, evaluated numerically
    import math

    for n in (16, 32, 64):
        u = [0.0] * (n + 1)
        u[n] = 1.0 / n
        for k in range(n - 1, 0, -1):
            u[k] = 1.0 / k + (1.0 - k / n) * u[k + 1]
        e1 = u[1]
        assert 0.25 * math.log(n) - 1e-9 <= e1 <= 1.0 + math.log(n) + 1e-9
    assert M.contact_supercritical_rate(2.0) > 0


def test_basal_repair_polynomial_family():
    for n in range(1, 13):
        assert M.basal_expected_from_one(1, n) == Fraction(n)
        assert M.basal_expected_from_one(2, n) == Fraction(n * (n + 3), 4)
        assert M.basal_expected_from_one(3, n) == Fraction(n * (n * n + 6 * n + 11), 18)
        assert M.basal_expected_from_one(2, n) == M.basal_expected_from_one_recurrence(2, n)
    # m=0 recovers critical renewal H_n, m=1 recovers linear n
    assert M.basal_expected_from_one(1, 8) / (8 ** 1) == Fraction(1, 1)


def test_register_world_absorbing_and_exact_k3_value():
    w = RM.RegisterWorld(3, "complete", 1)
    assert w.enabled_transitions(w.all_zero) == []
    for s in w.all_states():
        if s != w.all_zero:
            assert len(w.enabled_transitions(s)) > 0 or s == w.all_zero
    q, val, residual_ok = study.solve_quotient_exact(w)
    assert residual_ok
    assert q["equivariant_profiles"]
    r = load_results()
    row = next(x for x in r["register_worlds"]["worlds"] if x["n"] == 3 and x["kind"] == "complete" and x["L"] == 1)
    stored = Fraction(int(row["expected_ue_events_to_extinction"]["numerator"]),
                      int(row["expected_ue_events_to_extinction"]["denominator"]))
    assert val == stored
    ok, failing = w.reachable_from_every_state_to_zero()
    assert ok and failing == 0


def test_exact_survival_probabilities_monotone():
    r = load_results()
    for key, rows in r["register_worlds"]["finite_horizon_survival_exact"].items():
        prev = Fraction(2)
        for row in rows:
            p = Fraction(int(row["P_T_gt_h"]["numerator"]), int(row["P_T_gt_h"]["denominator"]))
            assert row["h"] != 0 or p == 1
            assert p <= prev
            assert 0 <= p <= 1
            prev = p


def test_qsd_diagnostic_labelled_numeric_and_residual():
    r = load_results()
    q = r["qsd_numeric_diagnostic"]
    assert q["available"] is True
    assert "numerical" in q["label"].lower()
    for label, rows in q["tables"].items():
        for row in rows:
            assert row["eigen_residual"] <= 1e-6
    assert all(abs(row["lambda1"] - 1.0) < 1e-9 for row in q["tables"]["pure_decay"])


def test_counterexample_register_complete():
    r = load_results()
    ids = {c["id"] for c in r["counterexamples"]}
    assert {
        "CE1_measure_dependence",
        "CE2_tail_vs_lifetime",
        "CE3_initial_condition_scaling",
        "CE4_qsd_vs_single_seed",
        "CE5_basal_repair_changes_class",
        "CE6_finite_metastability_not_infinite_persistence",
    }.issubset(ids)
