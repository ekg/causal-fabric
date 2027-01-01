#!/usr/bin/env python3
"""D7 exact contract tests (pytest). No files are written."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import d7_core as C  # noqa: E402
import d7_study as S  # noqa: E402


def test_core_generation_is_tautology_free_and_dynamically_necessary():
    r = S.build_results()
    a = r["audits"]["core_generation"]
    assert a["predicate_tautology_free"] is True
    assert a["spontaneous_generation_eligible"] is True
    assert a["O_coextensive_N_full_space"] is False
    assert a["O_implies_N_full_space"] is False
    assert a["reachable_O_entails_N"] is True  # dynamically, not definitionally
    v = r["verdicts"]["core_generation"]
    assert v["readings"]["intact"]["cost"] == 3
    assert v["readings"]["ablate_incident"]["cost"] is None
    assert v["readings"]["do_support_0"]["cost"] is None
    assert v["readings"]["transient_reset_0"]["cost"] == 3  # identity on N-free start
    assert v["necessary"]["ablate_incident"] is True
    assert v["necessary"]["do_support_0"] is True


def test_definitional_core_is_rejected_by_predicate_audit():
    r = S.build_results()
    a = r["audits"]["definitional_core"]
    assert a["predicate_tautology_free"] is False
    assert a["candidate_internal"] is False
    assert a["O_coextensive_N_full_space"] is True
    assert a["O_implies_N_full_space"] is True
    assert set(a["predicate_violations"]) == {
        "candidate_support_overlaps_readout",
        "predicate_entails_candidate_on_full_state_space",
        "predicate_coextensive_with_candidate",
    }


def test_inert_decoy_has_schedule_correlation_but_no_reading_verdict():
    r = S.build_results()
    a = r["audits"]["decoy_passenger"]
    assert a["predicate_tautology_free"] is True
    assert a["spontaneous_generation_eligible"] is True
    v = r["verdicts"]["decoy_passenger"]
    assert all(x is False for x in v["necessary"].values())
    dc = r["decoy_schedule_correlation"]
    assert dc["chosen_terminal_O"] is True and dc["chosen_terminal_D"] is True
    assert dc["short_terminal_O"] is True and dc["short_terminal_D"] is False


def test_redundant_pair_duality_and_budget_relative_necessity():
    r = S.build_results()
    msd = r["minimal_support_duality"]
    assert msd["B1"]["M_minimal_supports"] == [["y1"]]
    assert msd["B1"]["V_min_minimal_cuts"] == [["y1"]]
    assert msd["B1"]["support_intersection"] == ["y1"]
    assert msd["B2"]["M_minimal_supports"] == [["y1"], ["y2"]]
    assert msd["B2"]["V_min_minimal_cuts"] == [["y1", "y2"]]
    assert msd["B2"]["support_intersection"] == []
    assert msd["B1"]["duality_holds"] and msd["B2"]["duality_holds"]
    assert r["verdicts"]["repair_y1_b1"]["necessary"]["ablate_incident"] is True
    assert r["verdicts"]["repair_y1_b2"]["necessary"]["ablate_incident"] is False
    assert r["verdicts"]["repair_y2_b2"]["necessary"]["ablate_incident"] is False


def test_conjunctive_and_exact_predicates_fail_audit_and_reverse_ablation_order():
    r = S.build_results()
    for name in ("repair_conj_y1", "repair_exact_state"):
        a = r["audits"][name]
        assert a["predicate_tautology_free"] is False
        assert a["O_implies_N_full_space"] is True
        assert "predicate_not_readout_measurable" in a["predicate_violations"]
    ex = r["exact_state_predicate_verdict_B2"]
    assert ex["readings"]["ablate_incident"]["cost"] == 2
    assert ex["readings"]["do_support_0"]["cost"] is None
    assert ex["necessary"]["ablate_incident"] is False
    assert ex["necessary"]["do_support_0"] is True
    # This reversal is possible because O_exact is not readout-measurable on
    # R=(t,) and suppresses candidate support; the settlement order lemma
    # therefore does not apply.
    assert ex["ordering_confirmed"]["cost_do0_le_incident"] is False


def test_ablation_vs_intervention_backup_world():
    r = S.build_results()
    v = r["verdicts"]["backup_maintenance"]
    assert v["readings"]["intact"]["cost"] == 1
    assert v["readings"]["ablate_incident"]["cost"] is None
    assert v["readings"]["ablate_write"]["cost"] == 1
    assert v["readings"]["do_support_0"]["cost"] == 1
    assert v["readings"]["do_support_0"]["word"] == ["backup"]
    assert v["readings"]["transient_reset_0"]["cost"] == 1
    assert v["necessary"]["ablate_incident"] is True
    assert v["necessary"]["ablate_write"] is False
    assert v["necessary"]["do_support_0"] is False
    assert v["necessary"]["transient_reset_0"] is False


def test_regen_reset_separates_do0_and_reset_by_budget():
    r = S.build_results()
    v1 = r["verdicts"]["regen_maintenance_b1"]
    v2 = r["verdicts"]["regen_maintenance_b2"]
    assert v1["readings"]["do_support_0"]["cost"] is None
    assert v2["readings"]["do_support_0"]["cost"] is None
    assert v2["readings"]["transient_reset_0"]["cost"] == 2
    assert len(v2["readings"]["transient_reset_0"]["word"]) == 2
    assert v2["readings"]["transient_reset_0"]["word"][-1] == "produce_o"
    assert v2["readings"]["transient_reset_0"]["word"][0] in {"build_n", "regrow_n"}
    assert v1["necessary"]["transient_reset_0"] is True
    assert v2["necessary"]["transient_reset_0"] is False
    assert v2["necessary"]["ablate_incident"] is True
    assert v2["necessary"]["do_support_0"] is True


def test_safety_mode_reverses_ablation_and_intervention():
    r = S.build_results()
    v = r["verdicts"]["safety_inhibitor"]
    assert v["readings"]["intact"]["safe"] is True
    assert v["readings"]["ablate_incident"]["safe"] is True
    assert v["readings"]["ablate_write"]["safe"] is True
    assert v["readings"]["do_support_0"]["safe"] is False
    assert v["readings"]["do_support_0"]["violation_word"] == ["corrupt"]
    assert v["readings"]["transient_reset_0"]["safe"] is False
    assert v["necessary"]["ablate_incident"] is False
    assert v["necessary"]["do_support_0"] is True
    assert v["necessary"]["transient_reset_0"] is True
    # Non-vacuity of the ablated safe world: tick/untick remain enabled and cycle.
    W = S.build_worlds()["W_safety"]
    ab = C.ablate_incident(W, ("n",))
    reach = C.reachable_states(ab, (1, 1, 0))
    assert reach == {(1, 1, 0), (1, 1, 1)}
    assert all(C.enabled_event_count(ab, s) >= 1 for s in reach)


def test_exhaustive_monotonicity_order_and_incomparable_write_readings():
    m = C.exhaustive_monotonicity_check()
    assert m["violations_of_order"] == 0
    sc = m["strict_counts"]
    assert sc["reset_lt_do0"] > 0
    assert sc["do0_lt_incident"] > 0
    assert sc["write_lt_incident"] > 0
    # write-ablation and hard do0 are incomparable in the finite family.
    assert sc["write_lt_do0"] > 0
    assert sc["do0_lt_write"] > 0


def test_named_label_dependent_and_vacuous_predicates_rejected():
    r = S.build_results()
    n = r["audits"]["named_predicate"]
    assert n["label_swap_invariant"] is False
    assert n["predicate_tautology_free"] is False
    assert "predicate_label_dependent" in n["predicate_violations"]
    v = r["audits"]["vacuous_predicate"]
    assert v["O_universal_full_space"] is True
    assert v["reaction_dead_in_reachable_O"] is True
    assert v["predicate_tautology_free"] is False
    assert "predicate_vacuous_on_full_state_space" in v["predicate_violations"]


def test_replacement_rescue_with_matched_boundary_cost():
    r = S.build_results()
    rr = r["replacement_rescue"]
    assert rr["boundary_cost_matched"] is True
    assert rr["original_min_cost_to_sig"] == 3
    assert rr["replacement_min_cost_to_sig"] == 3
    assert rr["original_min_cost_to_O"] == 4
    assert rr["replacement_min_cost_to_O"] == 4
    assert rr["original_incident_ablation_necessary"] is True
    assert rr["original_do0_necessary"] is True
    assert rr["replacement_rescues_O_within_B4"] is True
    v = r["verdicts"]["single_module_generation"]
    assert v["necessary"]["ablate_incident"] is True
    assert v["necessary"]["do_support_0"] is True


def test_replacement_fragility_despite_passive_trace_equivalence():
    r = S.build_results()
    rf = r["replacement_fragility"]
    assert rf["passive_public_trace_equivalence_good_vs_bad"]["equivalent"] is True
    assert rf["passive_public_trace_equivalence_good_vs_bad"]["words_checked"] == 31
    assert rf["good_damage_repair_cost"] == 2
    assert rf["good_damage_repair_word"] == ["renew1", "repair_o"]
    assert rf["bad_damage_repair_cost"] is None
    assert rf["copy_damage_repair_cost"] == 2
    assert rf["passive_equivalence_does_not_preserve_fault_profile"] is True


def test_build_results_expected_contract_passes():
    r = S.build_results()
    S.verify_expected(r)
    assert r["scope"]["tasks"] == 16
    assert r["exhaustive_monotonicity"]["violations_of_order"] == 0
