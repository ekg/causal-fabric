#!/usr/bin/env python3
"""Pytest contract for Round 2 E3 results."""
from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from e3_core import (  # noqa: E402
    AFFORDABLE_BRANCH_BUDGET,
    AFFORDABLE_BRANCH_COSTS,
    AFFORDABLE_BRANCH_HORIZON,
    EARLY_TERMINATION_BUDGET,
    EARLY_TERMINATION_BUDGET_COSTS,
    EARLY_TERMINATION_HORIZON,
    FOUR_EVENT_BUDGET,
    FOUR_EVENT_BUDGET_COSTS,
    FOUR_EVENT_HORIZON,
    RESTRICTED_PATH6_ACTIONS,
    RESTRICTED_PATH6_BUDGET,
    RESTRICTED_PATH6_HORIZON,
    SITE_BRANCHING_BUDGET,
    SITE_BRANCHING_BUDGET_COSTS,
    SITE_BRANCHING_HORIZON,
    GlobalBudgetWorld,
    LocalBudgetWorld,
    LocalWorld,
    PrioritySerialWorld,
    TwoSiteBitWorld,
    class_partition,
    fixed_length_summary,
    law_ratio_terms,
    legal_words_with_data,
    make_affordable_branch_world,
    make_early_termination_budget_world,
    make_enabling_vacuity_world,
    make_four_event_budget_world,
    make_generational_world,
    make_restricted_path6_world,
    make_site_branching_budget_world,
    operational_independent,
    partition_refines,
    trace_class_analysis,
)

RESULTS = json.loads((HERE / "data" / "e3_results.json").read_text())


def restrict(base: LocalWorld, actions):
    return LocalWorld(base.n, base.initial, {a: base.events[a] for a in actions}, base.goal_fn)


def test_baseline_growth_exact_numbers():
    bg = RESULTS["baseline_growth_calibration"]
    exp = {
        ("path", "L5"): (80, 10, 32, 4, "1/8", "1/8", "1/8", "1/8"),
        ("path", "L6"): (160, 35, 32, 7, "7/32", "7/32", "7/32", "7/32"),
        ("cycle", "L5"): (256, 26, 80, 9, "13/128", "13/128", "13/128", "9/80"),
        ("cycle", "L6"): (624, 212, 56, 19, "11/32", "11/32", "53/156", "19/56"),
    }
    for (g, L), (w, gl, c, gc, pue, pus, puh, puc) in exp.items():
        tr = bg[g][L]["traces"]["operational"]
        assert tr["legal_word_count"] == w
        assert tr["goal_word_count"] == gl
        assert tr["trace_class_count"] == c
        assert tr["goal_trace_class_count"] == gc
        assert tr["P_UE_goal"] == pue
        assert tr["P_US_goal"] == pus
        assert tr["P_UH_goal"] == puh
        assert tr["P_UC_goal"] == puc


def test_causal_class_relation_dependence_cycle6_L6():
    tr = RESULTS["baseline_growth_calibration"]["cycle"]["L6"]["traces"]
    assert tr["operational"]["trace_class_count"] == 56
    assert tr["footprint"]["trace_class_count"] == 184
    assert tr["operational"]["P_UC_goal"] == "19/56"
    assert tr["footprint"]["P_UC_goal"] == "63/184"
    assert tr["operational"]["class_size_histogram"] == {
        "5": 16, "10": 4, "11": 12, "14": 2, "15": 8, "16": 14,
    }
    assert tr["footprint"]["class_size_histogram"] == {"1": 64, "4": 80, "6": 40}
    ref = RESULTS["cross_checks"]["refinement_footprint_refines_operational"]["cycle_growth_L6"]
    assert ref["footprint_refines_operational"] is True
    assert ref["operational_refines_footprint"] is False
    assert tr["operational"]["static_indep_failures"] == 0
    assert tr["operational"]["contextual_commutations_operational_not_footprint"] == 512


def test_operational_diamond_and_unsound_global_relation():
    sb0 = make_enabling_vacuity_world()
    assert not operational_independent(sb0, sb0.initial, "a", "b")
    rec = RESULTS["abstract_negative_cases"]["SB0_enabling_vacuity"]
    assert rec["ab_legal"] is True and rec["ba_legal"] is False
    assert rec["co_enabled_states_for_ab"] == []
    assert rec["naive_global_relation_marks_ab_independent_vacuously"] is True
    assert rec["operational_trace_class_count_length2"] == 1
    assert rec["shared_core_reference"]["trace_class_count_length_2"] == 1


def test_local_budget1_is_vacuous_on_disruption_free_growth():
    for g in ("path", "cycle"):
        for L in ("L5", "L6"):
            assert RESULTS["local_site_budget_model"][g][f"growth_{L}"][
                "identical_to_unconstrained_summary"
            ] is True
            assert RESULTS["local_site_budget_model"][g][f"growth_{L}"][
                "identical_to_unconstrained_operational_class_count"
            ] is True


def test_local_budget1_full_actions_raises_goal_probability():
    lb = RESULTS["local_site_budget_model"]
    exp = {
        ("path", "L5"): ("1/1260", "5/1376", "1/11664", "4/115", 2752, 10, 115),
        ("path", "L6"): ("19/7560", "31/1592", "169/349920", "11/94", 4776, 93, 94),
        ("cycle", "L5"): ("13/10584", "13/1720", "13/58320", "1/23", 3440, 26, 207),
        ("cycle", "L6"): ("37/6048", "91/1888", "481/349920", "14/93", 7552, 364, 186),
    }
    for (g, L), (pue, puh, pus, puc, w, gl, c) in exp.items():
        s = lb[g][f"full_{L}"]["summary"]
        tr = lb[g][f"full_{L}"]["traces"]["operational"]
        assert (s["P_UE_goal"], s["P_UH_goal"], s["P_US_goal"], tr["P_UC_goal"]) == (
            pue, puh, pus, puc,
        )
        assert (s["legal_word_count"], s["goal_word_count"], tr["trace_class_count"]) == (
            w, gl, c,
        )
        assert lb[g][f"full_{L}"]["comparison_to_unconstrained"][
            "goal_probability_increased_under_LB1"
        ] is True


def test_global_additive_budget_preserves_partition():
    ind = RESULTS["cross_checks"]["individual_checks"]
    for g in ("path", "cycle"):
        assert ind[f"{g}_global_additive_budget_growth_L6"]["partition_equals_unconstrained"] is True
        assert ind[f"{g}_global_additive_budget_full_L5"]["partition_equals_unconstrained"] is True
        assert ind[f"{g}_global_additive_budget_full_L5"]["P_UC_equals_unconstrained"] is True
    # Direct small verification: additive two-site resource retains the size-2 class.
    tr = trace_class_analysis(TwoSiteBitWorld("additive"), 2, "operational")
    assert tr["trace_class_count"] == 1 and tr["class_size_histogram"] == {2: 1}


def test_counterexample_1_6_vs_1_5_additive_budget_does_not_restrict_selection_laws():
    ce = RESULTS["additive_budget_law_restriction_counterexample"]
    assert ce["name"] == "Counterexample 1/6 vs 1/5"
    assert ce["event_costs"] == {"a": 1, "b": 1, "c": 2, "d": 2}
    assert ce["budget"] == 3 and ce["horizon"] == 2
    b = ce["budgeted_sequential"]
    f = ce["feasible_slice"]
    cmp = ce["comparison"]
    assert b["target_probability_P_UE"] == "1/6"
    assert b["target_probability_P_US"] == "1/6"
    assert b["target_probability_P_UH"] == "1/5"
    assert b["target_probability_P_UC"] == "1/5"
    assert f["conditioned_target_probability_P_UE"] == "1/5"
    assert f["conditioned_target_probability_P_US"] == "1/5"
    assert f["conditioned_target_probability_P_UH"] == "1/5"
    assert f["conditioned_target_probability_P_UC"] == "1/5"
    assert cmp["budgeted_P_UE_equals_conditioned_unrestricted_P_UE"] is False
    assert cmp["budgeted_P_US_equals_conditioned_unrestricted_P_US"] is False
    assert cmp["budgeted_P_UH_equals_conditioned_unrestricted_P_UH"] is True
    assert cmp["budgeted_P_UC_equals_conditioned_unrestricted_P_UC"] is True
    assert cmp["budgeted_P_UE_minus_conditioned_unrestricted_P_UE"] == "-1/30"
    wm = ce["word_weight_mechanism"]
    assert wm["cheap_first_budgeted_weight"] == ["1/12"]
    assert wm["expensive_first_budgeted_weight"] == ["1/8"]
    assert wm["conditioned_unrestricted_weight_values"] == ["1/10"]
    w = GlobalBudgetWorld(
        make_four_event_budget_world(),
        FOUR_EVENT_BUDGET,
        FOUR_EVENT_BUDGET_COSTS,
    )
    summary = fixed_length_summary(w, FOUR_EVENT_HORIZON)
    assert summary["legal_word_count"] == 10
    assert summary["goal_word_count"] == 2
    assert summary["P_UE_goal"] == "1/6"
    assert summary["P_US_goal"] == "1/6"
    assert summary["P_UH_goal"] == "1/5"


def test_counterexample_1_2_vs_1_2_affordable_set_change_not_sufficient():
    ce = RESULTS["affordable_set_change_law_equality_counterexample"]
    assert ce["name"] == "Counterexample 1/2 vs 1/2"
    assert ce["event_costs"] == {"a": 1, "b": 1, "c": 1, "d": 2}
    assert ce["budget"] == 2 and ce["horizon"] == 2
    assert ce["branch_affordability"]["a"]["unrestricted_enabled"] == ["c", "d"]
    assert ce["branch_affordability"]["a"]["budgeted_affordable_enabled"] == ["c"]
    assert ce["branch_affordability"]["a"]["removed_continuations"] == ["d"]
    assert ce["branch_affordability"]["b"]["unrestricted_enabled"] == ["c", "d"]
    assert ce["branch_affordability"]["b"]["budgeted_affordable_enabled"] == ["c"]
    assert ce["branch_affordability"]["b"]["removed_continuations"] == ["d"]
    assert ce["unrestricted"]["word_weights_P_UE"] == {
        "ac": "1/4", "ad": "1/4", "bc": "1/4", "bd": "1/4"
    }
    assert ce["budgeted_sequential"]["word_weights_P_UE"] == {
        "ac": "1/2", "bc": "1/2"
    }
    assert ce["feasible_slice"]["conditioned_word_weights_P_UE"] == {
        "ac": "1/2", "bc": "1/2"
    }
    assert ce["comparison"]["affordable_set_changed_on_every_branch"] is True
    assert ce["comparison"]["budgeted_P_UE_equals_conditioned_unrestricted_P_UE"] is True
    assert ce["comparison"]["TV_budgeted_vs_conditioned_word_law"] == "0"
    assert ce["comparison"]["feasible_unrestricted_mass_Z_R"] == "1/2"
    assert ce["comparison"]["renormalisation_ratios_rho_word"] == {
        "ac": "2", "bc": "2"
    }
    assert ce["ratio_diagnostics"]["rho_UE_by_word"] == {"ac": "2", "bc": "2"}
    assert ce["ratio_diagnostics"]["rho_US_by_word"] == {"ac": "2", "bc": "2"}
    assert ce["ratio_diagnostics"]["Q_UE"] == "1"
    assert ce["ratio_diagnostics"]["Q_US"] == "1"
    # Direct recomputation.
    base = make_affordable_branch_world()
    budgeted = GlobalBudgetWorld(
        base, AFFORDABLE_BRANCH_BUDGET, AFFORDABLE_BRANCH_COSTS
    )
    base_recs = legal_words_with_data(base, AFFORDABLE_BRANCH_HORIZON)
    budget_recs = legal_words_with_data(budgeted, AFFORDABLE_BRANCH_HORIZON)
    assert { "".join(w): str(p) for w, _s, p, _u, _r in base_recs } == {
        "ac": "1/4", "ad": "1/4", "bc": "1/4", "bd": "1/4"
    }
    assert { "".join(w): str(p) for w, _s, p, _u, _r in budget_recs } == {
        "ac": "1/2", "bc": "1/2"
    }
    base_summary = fixed_length_summary(base, AFFORDABLE_BRANCH_HORIZON)
    budget_summary = fixed_length_summary(budgeted, AFFORDABLE_BRANCH_HORIZON)
    assert base_summary["legal_word_count"] == 4
    assert base_summary["goal_word_count"] == 2
    assert budget_summary["legal_word_count"] == 2
    assert budget_summary["goal_word_count"] == 2
    assert budget_summary["P_UE_goal"] == "1"
    # Existing 1/6 vs 1/5 contrast is preserved.
    ce15 = RESULTS["additive_budget_law_restriction_counterexample"]
    assert ce15["budgeted_sequential"]["target_probability_P_UE"] == "1/6"
    assert ce15["feasible_slice"]["conditioned_target_probability_P_UE"] == "1/5"
    assert ce15["comparison"][
        "budgeted_P_UE_equals_conditioned_unrestricted_P_UE"
    ] is False


def test_counterexample_site_branching_omits_within_site_selection():
    ce = RESULTS["site_branching_law_ratio_counterexample"]
    assert ce["name"].startswith("Counterexample site branching")
    assert ce["event_costs"] == {"a": 1, "b": 2, "c": 1}
    assert ce["budget"] == 1 and ce["horizon"] == 1
    assert ce["unrestricted"]["word_weights_P_UE"] == {
        "a": "1/3", "b": "1/3", "c": "1/3"
    }
    assert ce["unrestricted"]["word_weights_P_US"] == {
        "a": "1/4", "b": "1/4", "c": "1/2"
    }
    assert ce["feasible_slice"]["conditioned_word_weights_P_US"] == {
        "a": "1/3", "c": "2/3"
    }
    assert ce["feasible_slice"]["conditioned_word_weights_P_UE"] == {
        "a": "1/2", "c": "1/2"
    }
    assert ce["budgeted_sequential"]["raw_word_weights_P_US"] == {
        "a": "1/2", "c": "1/2"
    }
    assert ce["ratio_diagnostics"]["rho_UE_by_word"] == {
        "a": "3/2", "c": "3/2"
    }
    assert ce["ratio_diagnostics"]["rho_site_by_word"] == {
        "a": "1", "c": "1"
    }
    assert ce["ratio_diagnostics"]["rho_within_by_word"] == {
        "a": "2", "c": "1"
    }
    assert ce["ratio_diagnostics"]["rho_US_by_word"] == {
        "a": "2", "c": "1"
    }
    assert ce["comparison"]["raw_P_UE_equals_conditioned"] is True
    assert ce["comparison"]["raw_P_US_equals_conditioned"] is False
    assert ce["comparison"]["normalized_P_US_equals_conditioned"] is False
    assert ce["comparison"]["TV_raw_P_US_vs_conditioned"] == "1/6"

    base = make_site_branching_budget_world()
    budgeted = GlobalBudgetWorld(
        base, SITE_BRANCHING_BUDGET, SITE_BRANCHING_BUDGET_COSTS
    )
    base_recs = legal_words_with_data(base, SITE_BRANCHING_HORIZON)
    budget_recs = legal_words_with_data(budgeted, SITE_BRANCHING_HORIZON)
    assert {"".join(w): str(pu) for w, _s, pu, _ps, _pr in base_recs} == {
        "a": "1/3", "b": "1/3", "c": "1/3"
    }
    assert {"".join(w): str(ps) for w, _s, _pu, ps, _pr in base_recs} == {
        "a": "1/4", "b": "1/4", "c": "1/2"
    }
    assert {"".join(w): str(ps) for w, _s, _pu, ps, _pr in budget_recs} == {
        "a": "1/2", "c": "1/2"
    }
    ra = law_ratio_terms(base, budgeted, ("a",))
    rc = law_ratio_terms(base, budgeted, ("c",))
    assert ra["rho_UE"] == Fraction(3, 2) and rc["rho_UE"] == Fraction(3, 2)
    assert ra["rho_site"] == Fraction(1) and rc["rho_site"] == Fraction(1)
    assert ra["rho_within"] == Fraction(2) and rc["rho_within"] == Fraction(1)
    assert ra["rho_US"] == Fraction(2) and rc["rho_US"] == Fraction(1)
    assert ra["q_UE_raw"] == Fraction(1, 2) and ra["q_US_raw"] == Fraction(1, 2)
    summary = fixed_length_summary(budgeted, SITE_BRANCHING_HORIZON)
    assert summary["P_UE_goal"] == "1/2" and summary["P_US_goal"] == "1/2"


def test_counterexample_early_termination_separates_raw_and_normalized():
    ce = RESULTS["early_termination_mass_counterexample"]
    assert ce["name"].startswith("Counterexample early termination")
    assert ce["event_costs"] == {"a": 1, "b": 1, "c": 2}
    assert ce["budget"] == 2 and ce["horizon"] == 2
    assert ce["feasible_slice"]["conditioned_word_weights_P_UE"] == {
        "ab": "1/2", "ba": "1/2"
    }
    assert ce["budgeted_sequential"]["raw_word_weights_P_UE"] == {
        "ab": "1/3", "ba": "1/3"
    }
    assert ce["budgeted_sequential"]["normalized_word_weights_P_UE"] == {
        "ab": "1/2", "ba": "1/2"
    }
    assert ce["budgeted_sequential"]["completion_mass_Q_P_UE"] == "2/3"
    assert ce["ratio_diagnostics"]["rho_UE_by_word"] == {"ab": "2", "ba": "2"}
    assert ce["ratio_diagnostics"]["rho_US_by_word"] == {"ab": "2", "ba": "2"}
    assert ce["ratio_diagnostics"]["rho_equals_reciprocal_Z_UE"] is False
    assert ce["comparison"]["raw_P_UE_equals_conditioned"] is False
    assert ce["comparison"]["normalized_P_UE_equals_conditioned"] is True
    assert ce["comparison"]["TV_raw_P_UE_vs_conditioned"] == "1/6"
    assert ce["comparison"]["TV_normalized_P_UE_vs_conditioned"] == "0"

    base = make_early_termination_budget_world()
    budgeted = GlobalBudgetWorld(
        base, EARLY_TERMINATION_BUDGET, EARLY_TERMINATION_BUDGET_COSTS
    )
    base_recs = legal_words_with_data(base, EARLY_TERMINATION_HORIZON)
    budget_recs = legal_words_with_data(budgeted, EARLY_TERMINATION_HORIZON)
    assert len(base_recs) == 6 and len(budget_recs) == 2
    assert { "".join(w): str(pu) for w, _s, pu, _ps, _pr in base_recs } == {
        "ab": "1/6", "ac": "1/6", "ba": "1/6",
        "bc": "1/6", "ca": "1/6", "cb": "1/6",
    }
    budget_weights = {
        "".join(w): ps for w, _s, _pu, ps, _pr in budget_recs
    }
    assert budget_weights == {"ab": Fraction(1, 3), "ba": Fraction(1, 3)}
    assert sum(budget_weights.values(), Fraction(0)) == Fraction(2, 3)
    assert Fraction(1) - sum(budget_weights.values(), Fraction(0)) == Fraction(1, 3)
    r = law_ratio_terms(base, budgeted, ("a", "b"))
    assert r["rho_UE"] == Fraction(2) and r["rho_site"] == Fraction(2)
    assert r["rho_within"] == Fraction(1) and r["rho_US"] == Fraction(2)
    after_c = budgeted.apply(budgeted.initial, "c")
    assert after_c is not None and after_c[1] == 0
    assert budgeted.enabled(after_c) == ()
    summary = fixed_length_summary(budgeted, EARLY_TERMINATION_HORIZON)
    assert summary["legal_word_count"] == 2
    assert summary["goal_word_count"] == 2
    # Fixed-horizon goal probability is normalized by completion mass Q;
    # raw sub-probability mass remains available separately.
    assert summary["P_UE_goal"] == "1"
    assert summary["P_UE_goal_raw"] == "2/3"
    assert summary["completion_mass_Q_UE"] == "2/3"
    assert summary["min_goal_branch_product"] == 3
    assert summary["normalized_goal_b_min"] == "2"
    assert summary["max_goal_word_probability_P_UE"] == "1/2"
    assert abs(summary["min_goal_self_information_bits_approx"] - 1.0) < 1e-12
    # Normalized selection sandwich uses b_min=min 1/P_UE(w)=2, not raw B=3.
    sel = RESULTS["selection_accounting"]["counterexample_early_termination_budgeted"]
    assert sel["P_UE_goal"] == "1"
    assert sel["min_goal_branch_product"] == "2" and sel["b_min"] == "2"
    assert sel["raw_min_prefix_branch_product"] == 3
    assert sel["raw_prefix_product_times_p"] == "3"
    assert sel["raw_prefix_product_upper_bound_holds_exact"] is False
    assert sel["N_eff_exact"] == "2" and sel["goal_word_count"] == 2
    assert sel["sandwich_holds_exact"] is True
    assert sel == ce["selection_accounting"]
    t13 = law_ratio_terms(
        base,
        budgeted,
        ("a", "b"),
        Z_UE=Fraction(1, 3),
        Z_US=Fraction(1, 3),
        Q_UE=Fraction(2, 3),
        Q_US=Fraction(2, 3),
    )
    assert t13["P_UE_raw"] == Fraction(1, 6)
    assert t13["P_UE_cond"] == Fraction(1, 2)
    assert t13["q_UE_raw"] == Fraction(1, 3)
    assert t13["q_UE_norm"] == Fraction(1, 2)
    assert t13["rho_UE"] == Fraction(2) and t13["rho_US"] == Fraction(2)
    assert t13["raw_identity_holds"] is True
    assert t13["normalized_identity_holds"] is True
    assert t13["q_UE_raw"] == t13["P_UE_raw"] * t13["rho_UE"]
    assert t13["q_UE_norm"] == (
        t13["P_UE_cond"] * t13["rho_UE"] * Fraction(1, 3) / Fraction(2, 3)
    )
    assert t13["mixed_identity_q_raw_equals_P_cond_rho_UE"] is False


def test_counterexample_restricted_path6_budget5_raw_vs_normalized_definitions():
    r6 = RESULTS["restricted_path6_budget5_counterexample"]
    assert r6["declared_restriction"]["action_subset"] == list(
        RESTRICTED_PATH6_ACTIONS
    )
    assert r6["declared_restriction"]["horizon"] == RESTRICTED_PATH6_HORIZON
    assert r6["declared_restriction"]["budget"] == RESTRICTED_PATH6_BUDGET
    assert r6["declared_restriction"]["budget_binds_before_horizon"] is False
    base = make_restricted_path6_world()
    budgeted = GlobalBudgetWorld(base, RESTRICTED_PATH6_BUDGET)
    base_recs = legal_words_with_data(base, RESTRICTED_PATH6_HORIZON)
    budget_recs = legal_words_with_data(
        budgeted, RESTRICTED_PATH6_HORIZON
    )
    assert len(base_recs) == 4 and len(budget_recs) == 4
    p_ue_raw = {"".join(w): pu for w, _s, pu, _ps, _pr in base_recs}
    p_us_raw = {"".join(w): ps for w, _s, _pu, ps, _pr in base_recs}
    q_ue_raw = {"".join(w): pu for w, _s, pu, _ps, _pr in budget_recs}
    q_us_raw = {"".join(w): ps for w, _s, _pu, ps, _pr in budget_recs}
    assert set(p_ue_raw.values()) == {Fraction(1, 6), Fraction(1, 12)}
    assert q_ue_raw == p_ue_raw and q_us_raw == p_us_raw
    z_ue = sum(p_ue_raw.values(), Fraction(0))
    z_us = sum(p_us_raw.values(), Fraction(0))
    q_ue = sum(q_ue_raw.values(), Fraction(0))
    q_us = sum(q_us_raw.values(), Fraction(0))
    assert z_ue == z_us == q_ue == q_us == Fraction(1, 2)
    cond_ue = {k: v / z_ue for k, v in p_ue_raw.items()}
    cond_us = {k: v / z_us for k, v in p_us_raw.items()}
    norm_ue = {k: v / q_ue for k, v in q_ue_raw.items()}
    norm_us = {k: v / q_us for k, v in q_us_raw.items()}
    assert set(cond_ue.values()) == {Fraction(1, 3), Fraction(1, 6)}
    assert norm_ue == cond_ue and norm_us == cond_us
    # Named raw and normalized identities; mixed reading fails on the 1/6 word.
    witness = None
    for w, _st, _pu, _ps, _pr in budget_recs:
        key = "".join(w)
        t = law_ratio_terms(
            base,
            budgeted,
            w,
            Z_UE=z_ue,
            Z_US=z_us,
            Q_UE=q_ue,
            Q_US=q_us,
        )
        assert t["rho_UE"] == 1 and t["rho_site"] == 1
        assert t["rho_within"] == 1 and t["rho_US"] == 1
        assert t["raw_identity_holds"] is True
        assert t["normalized_identity_holds"] is True
        assert t["P_UE_raw"] == p_ue_raw[key]
        assert t["q_UE_raw"] == q_ue_raw[key]
        assert t["P_UE_cond"] == cond_ue[key]
        assert t["q_UE_norm"] == norm_ue[key]
        assert t["q_UE_raw"] == t["P_UE_raw"] * t["rho_UE"]
        assert t["q_UE_norm"] == t["P_UE_cond"] * t["rho_UE"] * (z_ue / q_ue)
        if p_ue_raw[key] == Fraction(1, 6):
            assert t["P_UE_cond"] == Fraction(1, 3)
            assert t["q_UE_norm"] == Fraction(1, 3)
            assert t["mixed_identity_q_raw_equals_P_cond_rho_UE"] is False
            witness = t
    assert witness is not None
    summary = fixed_length_summary(budgeted, RESTRICTED_PATH6_HORIZON)
    assert summary["legal_word_count"] == 4
    assert summary["goal_word_count"] == 4
    assert summary["completion_mass_Q_UE"] == "1/2"
    assert summary["completion_mass_Q_US"] == "1/2"
    assert summary["P_UE_goal_raw"] == "1/2"
    assert summary["P_US_goal_raw"] == "1/2"
    assert summary["P_UE_goal"] == "1"
    assert summary["P_US_goal"] == "1"
    assert summary["min_goal_branch_product"] == 6
    assert summary["normalized_goal_b_min"] == "3"
    sel = RESULTS["selection_accounting"]["restricted_path6_budget5_horizon5"]
    assert sel["P_UE_goal"] == "1"
    assert sel["min_goal_branch_product"] == "3"
    assert sel["raw_min_prefix_branch_product"] == 6
    assert sel["raw_prefix_product_times_p"] == "6"
    assert sel["raw_prefix_product_upper_bound_holds_exact"] is False
    assert sel["N_eff_exact"] == "3"
    assert sel["goal_word_count"] == 4
    assert sel["sandwich_holds_exact"] is True
    assert r6["selection_accounting"] == sel
    # Recorded data match independent recomputation.
    assert r6["unrestricted"]["P_UE_raw_by_word"] == {
        k: str(v) for k, v in p_ue_raw.items()
    }
    assert r6["unrestricted"]["P_US_raw_by_word"] == {
        k: str(v) for k, v in p_us_raw.items()
    }
    assert r6["unrestricted"]["P_UE_cond_by_word"] == {
        k: str(v) for k, v in cond_ue.items()
    }
    assert r6["budgeted_sequential"]["q_UE_raw_by_word"] == {
        k: str(v) for k, v in q_ue_raw.items()
    }
    assert r6["budgeted_sequential"]["q_UE_norm_by_word"] == {
        k: str(v) for k, v in norm_ue.items()
    }
    assert r6["ratio_diagnostics"]["Z_UE"] == "1/2"
    assert r6["ratio_diagnostics"]["Q_UE"] == "1/2"
    assert r6["ratio_diagnostics"]["raw_identity_holds_by_word"] is True
    assert r6["ratio_diagnostics"]["normalized_identity_holds_by_word"] is True
    assert r6["ratio_diagnostics"]["identity_witness"]["P_UE_raw"] == "1/6"
    assert r6["ratio_diagnostics"]["identity_witness"]["P_UE_cond"] == "1/3"
    assert r6["ratio_diagnostics"]["identity_witness"]["q_UE_raw"] == "1/6"
    assert r6["ratio_diagnostics"]["identity_witness"]["q_UE_norm"] == "1/3"
    assert r6["ratio_diagnostics"]["identity_witness"]["rho_UE"] == "1"
    assert r6["ratio_diagnostics"]["identity_witness"][
        "mixed_identity_q_raw_equals_P_cond_rho_UE"
    ] is False
    assert r6["comparison"]["raw_q_UE_equals_P_UE_cond"] is False
    assert r6["comparison"]["normalized_q_UE_equals_P_UE_cond"] is True
    assert r6["comparison"]["raw_q_US_equals_P_US_cond"] is False
    assert r6["comparison"]["normalized_q_US_equals_P_US_cond"] is True


def test_nonadditive_resource_splits_class():
    tr0 = trace_class_analysis(TwoSiteBitWorld(None), 2, "operational")
    tr1 = trace_class_analysis(TwoSiteBitWorld("additive"), 2, "operational")
    tr2 = trace_class_analysis(TwoSiteBitWorld("nonadditive"), 2, "operational")
    assert tr0["trace_class_count"] == 1
    assert tr1["trace_class_count"] == 1
    assert tr2["trace_class_count"] == 2
    assert tr2["class_size_histogram"] == {1: 2}
    assert tr2["operational_diamond_swap_checks"] == 0
    rec = RESULTS["abstract_negative_cases"]["two_site_bit_resource_dynamics"]
    assert rec["no_resource"]["endpoints"] == ["(1, 1)", "(1, 1)"]
    assert rec["additive"]["endpoints"] == ["((1, 1), 0)", "((1, 1), 0)"]
    assert rec["nonadditive"]["endpoints"] == ["((1, 1), 4)", "((1, 1), 3)"]


def test_priority_serial_collapses_classes_and_traps():
    ps = RESULTS["priority_serial_model"]
    for g in ("path", "cycle"):
        tr = ps[g]["growth_L6"]["traces"]["operational"]
        n = tr["legal_word_count"]
        assert tr["class_size_histogram"] == {"1": n}
        assert tr["trace_class_count"] == n
        assert tr["P_UC_goal"] == tr["P_UH_goal"]
        full = ps[g]["full_actions"]
        assert full["full_L6_summary"]["legal_word_count"] == 1
        assert full["full_L6_summary"]["goal_word_count"] == 0
        assert full["full_L6_trace_operational"]["trace_class_count"] == 1
        assert full["trap_trace"][0]["enabled_actions"] == ["disrupt_0"]
        assert full["trap_trace"][1]["state"] == [0, 0, 1, 0, 0, 0]
    assert ps["path"]["growth_L6"]["summary"]["P_UE_goal"] == "7/32"
    assert ps["cycle"]["growth_L6"]["summary"]["P_UE_goal"] == "11/32"
    assert ps["cycle"]["growth_L6"]["summary"]["P_UH_goal"] == "7/20"
    assert ps["cycle"]["growth_L6"]["traces"]["operational"]["P_UC_goal"] == "7/20"


def test_zero_site_budget_equal_total_but_asymmetric_viability():
    lb = RESULTS["local_site_budget_model"]
    assert lb["path"]["zero_site_uniform_total_budget"] == {
        "all_total_budgets_equal": True,
        "fatal_sites": [1, 2, 3, 4],
        "viable_sites": [0, 5],
        "viable_min_events": [5],
    }
    assert lb["cycle"]["zero_site_uniform_total_budget"] == {
        "all_total_budgets_equal": True,
        "fatal_sites": [1],
        "viable_sites": [0, 2, 3, 4, 5],
        "viable_min_events": [5],
    }
    for g in ("path", "cycle"):
        for row in lb[g]["zero_site_budget_profile_growth"]:
            assert row["total_budget"] == 5
            if row["zero_budget_site"] in lb[g]["zero_site_uniform_total_budget"]["fatal_sites"]:
                assert row["goal_reachable"] is False and row["min_events_to_goal"] is None
            else:
                assert row["goal_reachable"] is True and row["min_events_to_goal"] == 5


def test_selection_sandwich_exact_and_hit_warning():
    expected_intervals = {
        "path_growth_L6": (Fraction(1, 64), Fraction(35, 64)),
        "cycle_growth_L6": (Fraction(1, 512), Fraction(53, 128)),
        "path_full_L6": (Fraction(1, 250880), Fraction(45, 50176)),
        "cycle_full_L6": (Fraction(1, 490000), Fraction(353, 245000)),
        "path_LB1_full_L6": (Fraction(1, 20160), Fraction(31, 6720)),
        "cycle_LB1_full_L6": (Fraction(1, 20160), Fraction(13, 720)),
        "path_priority_growth_L6": (Fraction(1, 32), Fraction(7, 32)),
        "cycle_priority_growth_L6": (Fraction(1, 32), Fraction(7, 16)),
    }
    for label, row in RESULTS["selection_accounting"].items():
        assert row["selection_law"] == "normalized_fixed_horizon_q_norm_UE"
        if row.get("goal_reachable"):
            p = Fraction(row["P_UE_goal"])
            b = Fraction(row["min_goal_branch_product"])
            raw_b = Fraction(row["raw_min_prefix_branch_product"])
            q = Fraction(row["completion_mass_Q_UE"])
            neff = Fraction(row["N_eff_exact"])
            assert b == q * raw_b
            assert Fraction(row["b_min"]) == b
            assert neff == p * b
            lo = Fraction(1, 1) / b
            hi = Fraction(row["goal_word_count"], 1) / b
            assert lo <= p <= hi
            assert Fraction(1) <= neff <= row["goal_word_count"]
            raw_times_p = Fraction(row["raw_prefix_product_times_p"])
            assert raw_times_p == p * raw_b
            assert row["raw_prefix_product_upper_bound_holds_exact"] == (
                raw_times_p <= row["goal_word_count"]
            )
            if label in expected_intervals:
                assert (lo, hi) == expected_intervals[label]
                assert expected_intervals[label][0] <= p <= expected_intervals[label][1]
            assert row["sandwich_holds_exact"] is True
    # C13: raw prefix branch product fails the upper bound; normalized b_min holds.
    c13 = RESULTS["selection_accounting"]["counterexample_early_termination_budgeted"]
    assert c13["P_UE_goal"] == "1"
    assert c13["min_goal_branch_product"] == "2"
    assert c13["raw_min_prefix_branch_product"] == 3
    assert c13["raw_prefix_product_times_p"] == "3"
    assert c13["raw_prefix_product_upper_bound_holds_exact"] is False
    assert c13["N_eff_exact"] == "2" and c13["goal_word_count"] == 2
    assert c13["sandwich_holds_exact"] is True
    assert Fraction(1, 64) <= Fraction(7, 32) <= Fraction(35, 64)
    hm = RESULTS["cross_checks"]["hit_mixed_ever_hit_class_counts"]
    assert hm["path_full_L6"] == 16 and hm["cycle_full_L6"] == 37
    assert hm["path_full_L5"] == 0 and hm["cycle_full_L5"] == 0
    assert hm["path_LB1_full_L6"] == 0 and hm["cycle_LB1_full_L6"] == 0


def test_horizon_probability_vs_feasible_slice_mass_and_budgeted_completion():
    # C10: the unrestricted base reaches horizon L=2 on every branch (raw
    # horizon mass 1), yet feasible-slice Z=5/6 and budgeted completion Q=1.
    base10 = make_four_event_budget_world()
    base10_recs = legal_words_with_data(base10, FOUR_EVENT_HORIZON)
    base10_h_ue = sum(
        (pu for _w, _s, pu, _ps, _pr in base10_recs), Fraction(0)
    )
    base10_h_us = sum(
        (ps for _w, _s, _pu, ps, _pr in base10_recs), Fraction(0)
    )
    budget10 = GlobalBudgetWorld(
        base10, FOUR_EVENT_BUDGET, FOUR_EVENT_BUDGET_COSTS
    )
    budget10_recs = legal_words_with_data(budget10, FOUR_EVENT_HORIZON)
    q10_ue = sum(
        (pu for _w, _s, pu, _ps, _pr in budget10_recs), Fraction(0)
    )
    q10_us = sum(
        (ps for _w, _s, _pu, ps, _pr in budget10_recs), Fraction(0)
    )
    feasible10 = [
        r
        for r in base10_recs
        if sum(FOUR_EVENT_BUDGET_COSTS[a] for a in r[0]) <= FOUR_EVENT_BUDGET
    ]
    z10_ue = sum((r[2] for r in feasible10), Fraction(0))
    z10_us = sum((r[3] for r in feasible10), Fraction(0))
    assert base10_h_ue == base10_h_us == Fraction(1)
    assert z10_ue == z10_us == Fraction(5, 6)
    assert q10_ue == q10_us == Fraction(1)
    assert base10_h_ue != z10_ue and q10_ue != z10_ue
    assert len(base10_recs) == 12 and len(feasible10) == 10

    # C13: base horizon mass 1, feasible-slice Z=1/3, budgeted completion Q=2/3.
    base13 = make_early_termination_budget_world()
    base13_recs = legal_words_with_data(base13, EARLY_TERMINATION_HORIZON)
    base13_h_ue = sum(
        (pu for _w, _s, pu, _ps, _pr in base13_recs), Fraction(0)
    )
    base13_h_us = sum(
        (ps for _w, _s, _pu, ps, _pr in base13_recs), Fraction(0)
    )
    budget13 = GlobalBudgetWorld(
        base13, EARLY_TERMINATION_BUDGET, EARLY_TERMINATION_BUDGET_COSTS
    )
    budget13_recs = legal_words_with_data(
        budget13, EARLY_TERMINATION_HORIZON
    )
    q13_ue = sum(
        (pu for _w, _s, pu, _ps, _pr in budget13_recs), Fraction(0)
    )
    q13_us = sum(
        (ps for _w, _s, _pu, ps, _pr in budget13_recs), Fraction(0)
    )
    feasible13 = [
        r
        for r in base13_recs
        if sum(EARLY_TERMINATION_BUDGET_COSTS[a] for a in r[0])
        <= EARLY_TERMINATION_BUDGET
    ]
    z13_ue = sum((r[2] for r in feasible13), Fraction(0))
    z13_us = sum((r[3] for r in feasible13), Fraction(0))
    assert base13_h_ue == base13_h_us == Fraction(1)
    assert z13_ue == z13_us == Fraction(1, 3)
    assert q13_ue == q13_us == Fraction(2, 3)
    assert q13_ue != z13_ue and base13_h_ue != z13_ue
    assert len(base13_recs) == 6 and len(feasible13) == 2

    # C14 boundary control: dead ends reduce the unrestricted horizon mass to
    # 1/2 and budget 5 never binds, so horizon mass = Z = Q = 1/2.
    base14 = make_restricted_path6_world()
    base14_recs = legal_words_with_data(base14, RESTRICTED_PATH6_HORIZON)
    budget14 = GlobalBudgetWorld(base14, RESTRICTED_PATH6_BUDGET)
    budget14_recs = legal_words_with_data(
        budget14, RESTRICTED_PATH6_HORIZON
    )
    base14_h_ue = sum(
        (pu for _w, _s, pu, _ps, _pr in base14_recs), Fraction(0)
    )
    q14_ue = sum(
        (pu for _w, _s, pu, _ps, _pr in budget14_recs), Fraction(0)
    )
    assert base14_h_ue == q14_ue == Fraction(1, 2)

    # Recorded compact witness block agrees with executable recomputation.
    hv = RESULTS["horizon_vs_feasible_mass_distinction"]["witnesses"]
    assert hv["C10"]["unrestricted_horizon_mass_UE"] == str(base10_h_ue)
    assert hv["C10"]["unrestricted_horizon_mass_US"] == str(base10_h_us)
    assert hv["C10"]["feasible_slice_mass_Z_UE"] == str(z10_ue)
    assert hv["C10"]["feasible_slice_mass_Z_US"] == str(z10_us)
    assert hv["C10"]["budgeted_completion_mass_Q_UE"] == str(q10_ue)
    assert hv["C10"]["budgeted_completion_mass_Q_US"] == str(q10_us)
    assert hv["C10"]["horizon_mass_differs_from_Z_UE"] is True
    assert hv["C10"]["Q_differs_from_Z_UE"] is True
    assert hv["C13"]["unrestricted_horizon_mass_UE"] == str(base13_h_ue)
    assert hv["C13"]["feasible_slice_mass_Z_UE"] == str(z13_ue)
    assert hv["C13"]["budgeted_completion_mass_Q_UE"] == str(q13_ue)
    assert hv["C13"]["horizon_mass_differs_from_Z_UE"] is True
    assert hv["C13"]["Q_differs_from_Z_UE"] is True
    assert hv["C14"]["unrestricted_horizon_mass_UE"] == "1/2"
    assert hv["C14"]["horizon_mass_differs_from_Z_UE"] is False
    assert hv["C14"]["Q_differs_from_Z_UE"] is False

    # The law-conventions artifact states the within-budget horizon meaning and
    # distinguishes conditioning on Q from conditioning on Z.
    z_law = RESULTS["law_conventions"]["feasible_slice_mass_Z"]
    assert "reaches horizon L AND stays within budget" in z_law
    assert "not the bare horizon-reaching probability" in z_law
    assert "need not be equal" in z_law
    local_clock = RESULTS["law_conventions"]["local_clock_scope"]
    assert "conditioning on completion/horizon Q or on Z" not in local_clock
    assert "conditioning budgeted sequential completion" in local_clock
    assert "conditioning unrestricted feasible-slice" in local_clock


def test_no_undocumented_float_in_results():
    def walk(obj, path="$"):
        if isinstance(obj, dict):
            for k, v in obj.items():
                walk(v, f"{path}.{k}")
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                walk(v, f"{path}[{i}]")
        elif isinstance(obj, float):
            leaf = path.split(".")[-1].split("[")[0]
            assert leaf.endswith("_approx"), f"undocumented float at {path}"
    walk(RESULTS)
