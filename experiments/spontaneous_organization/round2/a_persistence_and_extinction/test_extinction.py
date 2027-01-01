"""Exact contract tests for Round-2 Program A1 (finite extinction obstruction)."""
from __future__ import annotations

import json
import sys
from collections import deque
from fractions import Fraction
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import extinction_theory as et  # noqa: E402
from extinction_model import SymmetricModel  # noqa: E402

WORLDS = {
    "K4": (4, "complete", 2),
    "ring_C4": (4, "ring", 2),
    "tree_P4": (4, "path", 2),
}


def load_raw():
    return json.loads((DATA / "raw.json").read_text())


def load_results():
    return json.loads((DATA / "results.json").read_text())


def frac(obj):
    return Fraction(int(obj["numerator"]), int(obj["denominator"]))


def test_independent_spec_matches_round1_c_transitions():
    for name, (n, kind, L) in WORLDS.items():
        model = SymmetricModel(n, kind, L)
        cross = et.cross_check_against_round1_c(model)
        assert cross["action_name_sets_equal"] is True
        assert cross["transition_mismatches"] == 0
        assert cross["all_transitions_match"] is True
        assert cross["state_action_checks"] == model.state_size * len(model.actions)


def test_rank_decay_and_absorbing_hypotheses_exhaustive():
    for name, (n, kind, L) in WORLDS.items():
        model = SymmetricModel(n, kind, L)
        states = list(model.all_states())
        assert len(states) == model.state_size
        zero = model.zero_state
        no_enabled = []
        for s in states:
            rank = model.rank(s)
            en = model.enabled_actions(s)
            de = model.enabled_actions(s, decay_only=True)
            if not en:
                no_enabled.append(s)
            if rank == 0:
                assert s == zero
                assert model.is_extinction(s)
            else:
                assert rank > 0
                assert len(de) >= 1
                assert Fraction(len(de), len(en)) >= Fraction(1, n)  # global min q = 1/n for these n=4 worlds except ring also 1/3
            for k in de:
                ns = model.step(s, model.actions[k])
                assert ns is not None
                assert model.rank(ns) == rank - 1
            for k in en:
                a = model.actions[k]
                if a.is_decay:
                    continue
                ns = model.step(s, model.actions[k])
                assert ns is not None
                assert model.rank(ns) > rank
            word = model.all_decay_word(s)
            assert len(word) == rank
            end = model.run_action_names(s, word)
            assert end == zero
        assert no_enabled == [zero]
        # All states reachable from single seed; rank equals shortest distance to zero.
        forward = et.forward_reachable(model)
        assert len(forward) == model.state_size
        dist = et.exact_shortest_distances_to_extinction(model)
        assert len(dist) == model.state_size
        assert all(dist[s] == model.rank(s) for s in states)
        assert max(dist.values()) == n + L * model.m


def test_exact_parameters_and_bounds_concrete():
    raw = load_raw()
    results = load_results()
    assert results == raw["summary"]
    expected = {
        "K4": {
            "D": 16, "M": 16,
            "q": Fraction(1, 4),
            "p_general": Fraction(1, 16 ** 16),
            "E_general": 16 * 16 ** 16,
            "p_decay": Fraction(1, 4 ** 16),
            "E_decay": 16 * 4 ** 16,
            "initial_enabled": 4,
            "initial_decay": 1,
            "immediate": Fraction(1, 4),
        },
        "ring_C4": {
            "D": 12, "M": 12,
            "q": Fraction(1, 3),
            "p_general": Fraction(1, 12 ** 12),
            "E_general": 12 * 12 ** 12,
            "p_decay": Fraction(1, 3 ** 12),
            "E_decay": 12 * 3 ** 12,
            "initial_enabled": 3,
            "initial_decay": 1,
            "immediate": Fraction(1, 3),
        },
        "tree_P4": {
            "D": 10, "M": 10,
            "q": Fraction(1, 3),
            "p_general": Fraction(1, 10 ** 10),
            "E_general": 10 * 10 ** 10,
            "p_decay": Fraction(1, 3 ** 10),
            "E_decay": 10 * 3 ** 10,
            "initial_enabled": 2,
            "initial_decay": 1,
            "immediate": Fraction(1, 2),
        },
    }
    for name, exp in expected.items():
        w = raw["concrete_worlds"][name]
        ep = w["exact_parameters"]
        assert ep["D_rank_max"] == exp["D"]
        assert ep["M_max_enabled"] == exp["M"]
        assert frac(ep["min_decay_fraction_q"]) == exp["q"]
        b = w["bounds"]
        assert frac(b["general_accessibility_rank_path"]["p_block"]) == exp["p_general"]
        assert int(b["general_accessibility_rank_path"]["expected_time_upper"]["value"]) == exp["E_general"]
        assert frac(b["decay_fraction_sharpened"]["p_block"]) == exp["p_decay"]
        assert int(b["decay_fraction_sharpened"]["expected_time_upper"]["value"]) == exp["E_decay"]
        # Exact improvement ratio and strict sharpening.
        assert exp["E_general"] / exp["E_decay"] > 1
        assert frac(b["improvement_ratio_general_over_sharpened"]) == Fraction(exp["E_general"], exp["E_decay"])
        ini = w["initial_state"]
        assert ini["enabled_count"] == exp["initial_enabled"]
        assert ini["enabled_decay_count"] == exp["initial_decay"]
        assert frac(ini["immediate_extinction_probability"]) == exp["immediate"]
        assert all(w["checks"].values())
        assert w["round1_c_cross_check"]["all_transitions_match"] is True


def test_exact_survival_at_D_and_2D_with_block_bounds():
    raw = load_raw()
    for name, (n, kind, L) in WORLDS.items():
        model = SymmetricModel(n, kind, L)
        D = n + L * model.m
        rows = et.survival_table(model, [1, D, 2 * D])
        by_h = {row["horizon"]: row for row in rows}
        w = raw["concrete_worlds"][name]
        for h in (D, 2 * D):
            key = "survival_at_D" if h == D else "survival_at_2D"
            assert frac(w["exact_survival_summary"][key]) == frac(by_h[h]["survival_after_h"])
        # exact Fraction inequalities against the proved bounds
        p_dec = frac(w["bounds"]["decay_fraction_sharpened"]["p_block"])
        p_gen = frac(w["bounds"]["general_accessibility_rank_path"]["p_block"])
        surv_D = frac(by_h[D]["survival_after_h"])
        surv_2D = frac(by_h[2 * D]["survival_after_h"])
        assert surv_D <= 1 - p_dec
        assert surv_D <= 1 - p_gen
        assert surv_2D <= (1 - p_dec) ** 2
        assert frac(by_h[D]["absorbed_by_h"]) + surv_D == 1
        assert frac(by_h[2 * D]["absorbed_by_h"]) + surv_2D == 1
    # Also store known small exact values.
    model = SymmetricModel(4, "path", 2)
    rows = {r["horizon"]: r for r in et.survival_table(model, [1, 10, 20])}
    assert frac(rows[1]["survival_after_h"]) == Fraction(1, 2)
    assert frac(rows[10]["survival_after_h"]) == Fraction(27701, 311040)


def test_round1_k3_finite_horizon_reproduced_exactly():
    out = et.verify_k3_round1_finite_horizon()
    assert out["matches_frozen_round1_values"] is True
    expected = {1: Fraction(1, 3), 2: Fraction(1, 3), 3: Fraction(5, 9), 4: Fraction(5, 9)}
    for row in out["recomputed_rows"]:
        assert frac(row["absorbed_by_h"]) == expected[row["horizon"]]


def test_no_decay_counterexample_accessibility_fails():
    raw = load_raw()
    for name, (n, kind, L) in WORLDS.items():
        model = SymmetricModel(n, kind, L)
        out = et.no_decay_counterexample(model)
        assert out["zero_reachable_from_seed"] is False
        assert out["nonextinct_absorbing_state_count"] > 0
        assert out["reachable_from_seed"] < model.state_size
        stored = raw["counterexamples"]["no_decay_accessibility_failure"][name]
        assert stored["zero_reachable_from_seed"] is False
        assert stored["reachable_from_seed"] == out["reachable_from_seed"]


def test_adversarial_scheduler_cycle_and_exact_uniform_probability():
    raw = load_raw()
    for name, (n, kind, L) in WORLDS.items():
        model = SymmetricModel(n, kind, L)
        out = et.adversarial_scheduler_cycle(model, pair_index=0)
        assert out["all_events_enabled"] is True
        assert out["two_step_cycle_returns_to_start"] is True
        assert out["ever_extinct"] is False
        # Start has all n nodes active and all m edges at L; enabled are all decays.
        m = model.m
        start_enabled = n + m
        intermediate_enabled = n + m + 1  # renew_p additionally enabled
        expected_p = Fraction(1, start_enabled) * Fraction(1, intermediate_enabled)
        assert frac(out["exact_uniform_probability_of_one_period"]) == expected_p
        stored = raw["counterexamples"]["adversarial_scheduler_cycle"][name]
        assert stored["two_step_cycle_returns_to_start"] is True
        assert stored["ever_extinct"] is False
        assert frac(stored["exact_uniform_probability_of_one_period"]) == expected_p


def test_infinite_state_counterexample_positive_survival():
    out = et.infinite_state_counterexample(max_k=12)
    prod = Fraction(1)
    for k, row in enumerate(out["finite_prefix_rows"]):
        pk = Fraction(1, 2 ** (k + 2))
        prod *= 1 - pk
        assert frac(row["p_k_to_zero"]) == pk
        assert frac(row["survival_first_k_plus_1_steps"]) == prod
    lower = frac(out["finite_weierstrass_lower_bound_at_max_k"])
    assert lower == 1 - sum((Fraction(1, 2 ** (k + 2)) for k in range(13)), Fraction(0))
    assert lower >= Fraction(1, 2)
    assert lower <= prod
    # Exact infinite lower bound is 1/2 > 0, so no almost-sure absorption.
    assert out["extinction_accessible_from_every_state"] is True
    assert "1/2" in out["analytic_lower_bound_at_infinity"]


def test_nonabsorbing_extinction_counterexample():
    out = et.nonabsorbing_extinction_counterexample()
    assert out["extinction_state_absorbing"] is False
    assert "not closed" in out["conclusion"] or "not absorption" in out["conclusion"]


def test_abstract_two_step_markov_bound_is_tight_on_small_chain():
    # Minimal exact illustration of the generic bound:
    # states 0 (extinct), 1 (rank 1), 2 (rank 2); at each nonzero state one
    # progress action to rank-1 and one stay action, each probability 1/2.
    # Here D = 2, M = 2, q = 1/2; P_2(T > 2) = 1/4 = 1 - q^2, and the exact
    # expected time from state 2 is 4 <= D/q^D = 8.
    surv = {0: Fraction(0), 1: Fraction(1), 2: Fraction(1)}
    for _ in range(2):
        surv = {
            0: Fraction(0),
            1: Fraction(1, 2) * surv[0] + Fraction(1, 2) * surv[1],
            2: Fraction(1, 2) * surv[1] + Fraction(1, 2) * surv[2],
        }
    assert surv[1] == Fraction(1, 4)
    assert surv[2] == Fraction(3, 4)
    assert surv[2] <= 1 - Fraction(1, 2) ** 2
    # Exact expected times: E1 = 1 + E1/2 => 2; E2 = 1 + (E1+E2)/2 => 4.
    E1, E2 = Fraction(2), Fraction(4)
    assert E1 == 1 + E1 / 2
    assert E2 == 1 + (E1 + E2) / 2
    assert E2 <= Fraction(2) / Fraction(1, 2) ** 2


def test_lean_ready_statements_file_present_and_names_required_obligations():
    # Lean compilation is deferred to a separate formalization obligation; this
    # file records the exact Lean-ready statements and their proof dependencies.
    path = HERE / "LEAN_READY_STATEMENTS.md"
    assert path.exists()
    text = path.read_text()
    for token in (
        "surv_block_bound",
        "surv_absorbed_limit",
        "model_all_decay_path",
        "model_nonzero_has_decay",
        "not compiled",
    ):
        assert token in text, token
