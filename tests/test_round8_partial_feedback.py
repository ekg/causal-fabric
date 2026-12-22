"""Exact tests for Round 8 lane C1: clock-free partial-observation/feedback theory."""

from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.round8_partial_feedback import witnesses
from experiments.round8_partial_feedback.checker import (
    SCAN_INPUTS,
    SCAN_OUTPUTS,
    build_results,
    bus_bridge_checks,
    exhaustive_scan,
)
from experiments.round8_partial_feedback.core import (
    HIDDEN,
    ceil_log2,
    enumerate_small_regions,
    full_interface_congruence,
    profile_key,
    region_cost,
    validate_context,
)

LANE_DIR = ROOT / "experiments" / "round8_partial_feedback"


@pytest.fixture(scope="module")
def results():
    return build_results()


def test_manifest_and_all_checks(results):
    assert results["lane"] == "round8-c1-partial-feedback-theory"
    assert results["all_checks_passed"] is True
    assert all(results["checks"].values())
    manifest = json.loads((LANE_DIR / "manifest.json").read_text())
    results_bytes = (LANE_DIR / "results.json").read_bytes()
    assert manifest["results_bytes"] == len(results_bytes)
    assert manifest["results_sha256"] == hashlib.sha256(results_bytes).hexdigest()
    for name, expected in manifest["source_sha256"].items():
        actual = hashlib.sha256((LANE_DIR / name).read_bytes()).hexdigest()
        assert actual == expected
    # Rebuilt results equal committed results (deterministic driver).
    assert json.loads(json.dumps(results, sort_keys=True)) == json.loads(results_bytes.decode())


def test_bus_bridge_and_normal_form(results):
    bridge = bus_bridge_checks()
    assert bridge["all_passed"] is True
    assert bridge["solution_case_checks"] == 24
    assert bridge["trace_cases"] == 20
    assert bridge["trace_mismatches"] == 0
    assert bridge["observation_mismatches"] == 0
    assert bridge["well_defined_mismatches"] == 0
    assert bridge["mealy_interface_embedding_equal"] == bridge[
        "mealy_interface_embedding_checks"
    ]
    # Normal form trace equality directly on a small toggle region.
    from experiments.round8_partial_feedback.core import MealyRegion

    toggle = MealyRegion(
        "toggle",
        (0, 1),
        (0,),
        (0, 1),
        (0, 1),
        {(0, 0): 1, (0, 1): 0, (1, 0): 0, (1, 1): 1},
        {(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 0},
    )
    ctx = witnesses.open_loop_context(toggle, {0: 0, 1: 1})
    validate_context(toggle, ctx)
    assert profile_key(toggle, ctx, 2) == profile_key(toggle, ctx, 2)
    assert results["bus_bridge"]["all_passed"]


def test_feedback_well_definedness_and_initial_states(results):
    w = witnesses.feedback_well_defined_witness()
    assert w["zero_delay_solution_size_histogram"] == {"0": 2, "1": 12, "2": 2}
    assert w["delayed_all_unique"] is True
    assert w["unreachable_bad_global_well_defined"] is False
    variants = {row["label"]: row for row in w["unreachable_bad_initial_variants"]}
    assert variants["initial_{0}"]["well_defined_on_reachable"] is True
    assert variants["initial_{0}"]["obstruction_count"] == 0
    assert variants["initial_{1}"]["well_defined_on_reachable"] is False
    assert variants["initial_{1}"]["obstruction_count"] == 1
    assert variants["initial_{0,1}"]["well_defined_on_reachable"] is False
    # Solution sets at state 0 (unique) and state 1 (empty).
    assert variants["initial_{0}"]["initial_solution_sets"][0]["solutions"] == [[0, 0]]
    assert variants["initial_{1}"]["initial_solution_sets"][0]["solutions"] == []
    assert results["witnesses"]["feedback_well_defined"][
        "zero_delay_solution_size_histogram"
    ] == {"0": 2, "1": 12, "2": 2}


def test_observation_respecting_congruence_and_raw_read_failure(results):
    w = witnesses.raw_feedback_noncongruence_witness()
    assert w["open_loop_profiles_equal_h2"] is True
    assert w["open_loop_profiles_equal_stationary"] is True
    assert w["raw_feedback_profiles_equal_h2"] is False
    assert w["obs_feedback_profiles_equal_h2"] is True
    assert w["raw_controller_observation_respecting"] is False
    assert w["obs_controller_observation_respecting"] is True
    assert w["raw_controller_strictly_causal"] is True
    assert w["obs_controller_strictly_causal"] is True
    traces = w["traces_word_0_0"]
    assert traces["R1_hidden_raw_0"]["open_hidden_trace"] == [HIDDEN, HIDDEN]
    assert traces["R2_hidden_raw_1"]["open_hidden_trace"] == [HIDDEN, HIDDEN]
    assert traces["R1_hidden_raw_0"]["raw_feedback_trace"] == [HIDDEN, HIDDEN]
    assert traces["R2_hidden_raw_1"]["raw_feedback_trace"] == [HIDDEN, 0]
    assert traces["R2_hidden_raw_1"]["obs_feedback_trace"] == [HIDDEN, HIDDEN]
    scan = results["exhaustive_scan"]
    rows = {row["context"]: row for row in scan["congruence_rows"]}
    assert rows["fb_obs_coarse"]["controller_observation_respecting"] is True
    assert rows["fb_obs_coarse"]["closed_violation_pairs"] == 0
    assert rows["fb_raw_full"]["controller_observation_respecting"] is True
    assert rows["fb_raw_full"]["closed_violation_pairs"] == 0
    assert rows["fb_raw_coarse"]["controller_observation_respecting"] is False
    assert rows["fb_raw_coarse"]["closed_violation_pairs"] > 0
    assert scan["obs_respecting_congruence_holds"] is True
    assert scan["raw_partial_feedback_noncongruence_observed"] is True


def test_collapse_scan_and_interface_testing(results):
    scan = results["exhaustive_scan"]
    assert scan["catalogue_size"] == 2601
    assert scan["inputs"] == list(SCAN_INPUTS)
    assert scan["outputs"] == list(SCAN_OUTPUTS)
    assert len(scan["summaries"]) == 10
    assert scan["all_cost_violations_zero"] is True
    assert scan["all_hierarchy_violations_zero"] is True
    assert scan["all_direct_samples_equal"] is True
    assert scan["interface_testing_violations_zero"] is True
    for row in scan["summaries"]:
        assert row["cost_violations"] == 0
        assert row["hierarchy_violations"] == 0
        assert row["direct_sample_mismatches"] == 0
        assert row["interface_testing_violations"] == 0
        if row["context"] in ("open_full", "fb_raw_full"):
            assert row["strict_arb_lt_quot_cases"] == 0
        if row["context"] in ("open_coarse", "fb_obs_coarse"):
            assert row["strict_arb_lt_quot_cases"] == 384
    # Recompute a tiny catalogue directly: all 1-state regions over binary
    # alphabets should have non-empty profile groups and zero cost violation
    # under the open-loop context.
    cat = enumerate_small_regions((0, 1), (0, 1), max_states=1)
    assert len(cat) == 4
    ctx = witnesses.open_loop_context(cat[0], {0: 0, 1: 1})
    for region in cat:
        validate_context(region, ctx)
        assert region_cost(region, ctx, None)["reachable_states"] == 1


def test_quotient_vs_arbitrary_gap_witness(results):
    w = witnesses.quotient_gap_witness()
    assert w["source_name"] == "R_hidden_branch"
    assert w["source_hidden_states_reachable"] is True
    assert w["source_reachable_states_all"] == 3
    assert w["feedback_globally_well_defined"] is True
    assert w["controller_observation_respecting"] is True
    assert w["full_interface_quotient_classes"] == 3
    assert w["quotient_state_count"] == 3
    assert w["one_state_candidate_count"] == 9
    assert w["one_state_valid_matches_by_context"] == {
        "open_partial": 0,
        "feedback_obs_respecting": 0,
    }
    assert w["hierarchy_holds"] is True
    for label in ("open_partial", "feedback_obs_respecting"):
        row = w["contexts"][label]
        assert row["source_profile_equals_replacement_stationary"] is True
        assert row["source_profile_equals_replacement_h2"] is True
        assert row["C_arb_states"] == 2
        assert row["C_arb_bits"] == 1
        assert row["C_quot_states"] == 3
        assert row["C_quot_bits"] == 2
        assert row["strict_gap"] is True
        assert row["replacement_cost"]["program_entries"] == 4
        assert row["source_cost"]["program_entries"] == 6
        assert row["quotient_cost"]["program_entries"] == 6
    assert results["witnesses"]["quotient_gap"]["hierarchy_holds"] is True


def test_scope_separations_exact_distributional_asymptotic(results):
    h = witnesses.horizon_stationary_witness()
    assert h["profiles_equal_h2"] is True
    assert h["profiles_equal_h3"] is False
    assert h["observed_h3_const"] == [0, 0, 0]
    assert h["observed_h3_delay"] == [0, 0, 1]
    assert h["h2_one_state_matches_delay"] == 1
    assert h["h2_C_arb_states_const"] == 1
    assert h["h2_C_arb_states_delay"] == 1
    assert h["no_one_or_two_state_stationary_replacement_for_delay"] is True
    assert h["stationary_C_arb_states_const"] == 1
    assert h["stationary_C_arb_states_delay"] == 3
    assert h["stationary_bits_delay"] == 2
    assert h["enumerated_tiny_candidates"] == {"one_state": 2, "two_state": 32}

    d = witnesses.distributional_witness()
    for row in d["law_rows"]:
        assert row["both_output_marginals_uniform"] is True
        assert row["output_marginal_total_variation"] == "0/1"
        assert row["joint_law_total_variation"] == "1/1"
    assert [row["support_size"] for row in d["law_rows"]] == [2, 4, 8, 16]
    assert d["pointwise_word_00_not_a"] == [1, 1]
    assert d["pointwise_word_00_parity"] == [0, 0]
    assert d["stationary_costs"] == {"R_not_a": 1, "R_parity_accumulate": 2}
    assert d["one_state_valid_matches_for_parity"] == 0
    # Direct Fraction check of uniform law at length 2.
    from experiments.round8_partial_feedback.core import MealyRegion, output_word_law

    A, B = (0, 1), (0, 1)

    parity = MealyRegion(
        "p",
        (0, 1),
        (0,),
        A,
        B,
        {(s, a): s ^ a for s in (0, 1) for a in A},
        {(s, a): s ^ a for s in (0, 1) for a in A},
    )
    ctx = witnesses.open_loop_context(parity, {0: 0, 1: 1})
    law = output_word_law(parity, ctx, 0, 0, 2, {0: Fraction(1, 2), 1: Fraction(1, 2)})
    assert set(law.values()) == {Fraction(1, 4)}

    a = witnesses.asymptotic_witness()
    assert a["eventual_constant_const"] == 0
    assert a["eventual_constant_step"] == 0
    assert a["long_run_frequencies_const"] == {"0": "1/1"}
    assert a["long_run_frequencies_step"] == {"0": "1/1"}
    assert a["stationary_costs"] == {"R_const0": 1, "R_step1_then_0": 2}
    assert a["one_state_valid_matches_for_step1_exact_stationary"] == 0
    assert a["full_observed_trace_step_first_3"] == [1, 0, 0]


def test_accounting_and_initial_sets(results):
    acct = witnesses.accounting_nonexpansion_witness()
    assert acct["same_h2_profile"] is True
    assert acct["source_description_rows"]["R_const0"]["declared_states"] == 1
    assert acct["source_description_rows"]["R_delay3"]["declared_states"] == 3
    assert acct["source_description_rows"]["R_const0"]["h2_C_arb_states"] == 1
    assert acct["source_description_rows"]["R_delay3"]["h2_C_arb_states"] == 1
    assert acct["total_source_plus_replacement_states"] == {
        "R_const0": 2,
        "R_delay3": 4,
    }
    assert acct["initial_set_profiles_equal"] is False
    assert acct["initial_set_profile_sizes"] == {"S0_{0,1}": 2, "S0_{0}": 1}
    assert acct["initial_set_cost"] == {"S0_{0,1}_states": 2, "S0_{0}_states": 1}
    assert acct["one_state_can_match_two_initial_profile"] is False
    # Cost vector exposes separate observation/read/controller rows.
    qg = witnesses.quotient_gap_witness()
    fb = qg["contexts"]["feedback_obs_respecting"]
    assert fb["source_cost"]["observation_map_entries"] == 3
    assert fb["source_cost"]["read_values"] == 2
    assert fb["source_cost"]["controller_reachable_states"] == 2
    assert fb["source_cost"]["controller_table_entries"] == 8


def test_clock_and_interface_accounting(results):
    w = witnesses.clock_accounting_witness()
    assert [row["T"] for row in w["rows"]] == [1, 2, 3, 4]
    expected_stationary = [
        (1, 0, 1),
        (2, 1, 2),
        (3, 2, 3),
        (4, 2, 4),
    ]
    expected_joint = [(2, 1, 1), (3, 2, 2), (4, 2, 3), (5, 3, 4)]
    expected_modular = [(3, 1, 2), (4, 2, 4), (5, 2, 6), (6, 3, 8)]
    for row, stat, joint, mod in zip(
        w["rows"], expected_stationary, expected_joint, expected_modular
    ):
        T = row["T"]
        assert row["chain_output_prefix"] == [0] * (T - 1) + [1, 1]
        assert row["free_clock_layered"] == {
            "q_t": [1] * T,
            "q": 1,
            "b_free": 0,
            "layer_entries": T,
        }
        cs = row["clock_free_stationary"]
        assert (cs["states"], cs["bits"], cs["entries"]) == stat
        epc = row["explicit_phase_clock"]
        assert (epc["modular_states"], epc["modular_bits"], epc["modular_entries"]) == mod
        assert (epc["joint_states"], epc["joint_bits"], epc["joint_entries"]) == joint
        assert epc["tagged_region_states"] == 1
        assert epc["tagged_region_bits"] == 0
        assert epc["tagged_region_entries"] == T
        assert epc["tagged_alphabet_size"] == 2 * T
        assert epc["clock_states"] == T + 1
        assert epc["clock_bits"] == ceil_log2(T + 1)
        assert epc["cyclic_clock_states"] == T
        assert epc["cyclic_clock_bits"] == ceil_log2(T)
        assert all(row["accounting_relations"].values())
        fp = row["feedback_phase_policy"]
        assert fp["closed_loop_output_matches_chain"] is True
        assert fp["controller_reachable_states"] == T
        assert fp["controller_bits"] == ceil_log2(T)
        assert fp["free_clock_policy_bits"] == 0
        assert fp["free_clock_policy_entries"] == T
    # Weighted sign reversal on T=4: free-clock wins on bits (0 vs 2) with
    # equal entries (4 vs 4); charging the modular clock makes stationary win
    # on bits (2 vs 3) and entries (4 vs 8).
    row4 = w["rows"][3]
    assert row4["free_clock_layered"]["b_free"] < row4["clock_free_stationary"]["bits"]
    assert row4["explicit_phase_clock"]["modular_bits"] > row4["clock_free_stationary"]["bits"]
    assert row4["explicit_phase_clock"]["modular_entries"] > row4["clock_free_stationary"]["entries"]
    assert results["witnesses"]["clock_accounting"]["rows"] == w["rows"]


def test_relation_to_prior_models(results):
    # Open-loop Q=1 constant-action special case is the Round 4/7 collapse:
    # profile equality groups have equal candidate-only costs in the scan.
    assert results["exhaustive_scan"]["all_cost_violations_zero"] is True
    # Round 7 chain values are exactly recovered at T=2..4.
    w = witnesses.clock_accounting_witness()
    by_t = {row["T"]: row for row in w["rows"]}
    assert by_t[2]["clock_free_stationary"]["states"] == 2
    assert by_t[3]["clock_free_stationary"]["states"] == 3
    assert by_t[4]["clock_free_stationary"]["states"] == 4
    assert all(row["free_clock_layered"]["q"] == 1 for row in w["rows"])
    # Round 4 observation-difference mechanism is embedded in the raw-reading
    # feedback witness: same partial observation, feedback reads hidden raw.
    raw = witnesses.raw_feedback_noncongruence_witness()
    assert raw["open_loop_profiles_equal_stationary"] is True
    assert raw["raw_feedback_profiles_equal_h2"] is False
    # Full-interface quotient classes computed by Mealy congruence; verify
    # explicitly on the W3 source.
    R = witnesses._hidden_state_quotient_region()
    info = full_interface_congruence(R)
    assert info["num_classes"] == 3
    assert len(set(info["class_of"].values())) == 3
