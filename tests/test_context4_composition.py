"""Tests for Round-4 lane 6: composition/feedback invariance, obstructions,
additive/trimmed bound revisit, and table-accounting audit.
"""

from __future__ import annotations

import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.context4_composition import checks as c
from experiments.context4_composition import witnesses as w

ROOT = Path(__file__).resolve().parents[1]


def test_minimal_feedback_quotient_obstruction_witness():
    d = w.minimal_quotient_obstruction_witness()
    assert d["region_states"] == 2
    assert d["environment_states"] == 2
    assert d["region_input_alphabet_size"] == 1
    assert d["region_output_alphabet_size"] == 2
    assert d["external_input_alphabet_size"] == 1
    assert d["feedback_is_strictly_causal"] is True
    assert d["feedback_well_defined"] is True
    assert d["quotient_cost_region"] == (2, 1)
    assert d["quotient_blocks_region"] == ((0,), (1,))
    assert d["one_state_valid_replacement_count"] == 1
    assert d["one_state_replacement_valid"] is True
    assert d["arbitrary_cost_region"] == (1, 0)
    assert d["exact_environment_behavior_equal"] is True
    assert d["full_interface_behavior_equal"] is False
    assert d["closed_loop_trace_region"] == (0, 1, 0, 1, 0, 1)
    assert d["closed_loop_trace_one_state"] == (0, 1, 0, 1, 0, 1)
    assert d["closure_machine_trace"] == (0, 1, 0, 1, 0, 1)
    assert d["closure_machine_matches_coupled_trace"] is True
    assert d["closure_reachable_states"] == 2
    assert d["raw_observation_quotient_cost"] == (2, 1)
    assert d["raw_observation_one_state_valid_count"] == 0
    assert d["raw_observation_arbitrary_cost"] == (2, 1)
    assert d["raw_observation_closed_loop_region"] == (1, 0, 1, 0, 1, 0)
    assert d["raw_observation_closed_loop_one_state"] == (1, 1, 1, 1, 1, 1)
    assert d["gap_vanishes_with_raw_observation"] is True


def test_minimal_domain_gap_scan():
    scan = w.minimal_domain_gap_scan()
    assert scan["one_state_region_gap_impossible"] is True
    assert scan["two_state_machines_in_domain"] == 16
    assert scan["one_state_env_checks"] == 64
    assert scan["one_state_env_gap_cases"] == 0
    assert scan["two_state_env_checks"] == 256
    assert scan["two_state_env_gap_cases"] > 0
    assert scan["two_state_feedback_gap_cases"] > 0
    assert scan["two_state_nonconstant_trace_feedback_gap_cases"] > 0
    assert scan["minimal_state_counts"] == {
        "region_states": 2,
        "environment_states": 2,
        "region_inputs": 1,
        "region_outputs": 2,
        "external_inputs": 1,
    }


def test_parity_feedback_scope_audit():
    d = w.parity_feedback_scope_audit()
    assert d["region_states"] == 4
    assert d["replacement_states"] == 2
    assert d["e_congruence_quotient_cost_feedback"] == (2, 1)
    assert d["e_congruence_quotient_cost_replacement"] == (2, 1)
    assert d["full_mealy_quotient_cost"] == (4, 2)
    assert d["one_state_replacement_count"] == 0
    assert d["two_state_replacement_valid"] is True
    assert d["exact_environment_behavior_equal"] is True
    assert d["same_experiment_profile_as_open_loop"] is True
    assert d["open_loop_e_congruence_quotient_cost"] == (2, 1)
    assert d["feedback_is_open_loop"] is False
    assert d["e_congruence_quotient_optimal_in_this_model"] is True
    assert d["round3_full_quotient_gap_exists"] is True


def test_composition_quotient_gap_witness():
    d = w.composition_quotient_gap_witness()
    assert d["component_costs"] == {"r_min": (2, 1), "r2": (2, 1)}
    assert d["composite_product_states"] == 4
    assert d["composite_quotient_cost"] == (4, 2)
    assert d["product_replacement_states"] == 2
    assert d["product_replacement_valid"] is True
    assert d["one_state_composite_replacement_count"] == 0
    assert d["arbitrary_cost_upper_bound"] == (2, 1)
    assert d["gap_persists"] is True
    assert d["component_cost_product"] == 4


def test_observation_difference_witness():
    d = w.observation_difference_witness()
    assert d["coarse_external_behavior_equal"] is True
    assert d["coarse_observed_behavior_equal"] is True
    assert d["raw_external_behavior_equal"] is False
    assert d["feedback_external_behavior_equal"] is False
    assert d["coarse_trace_r0"] == (0,) * 6
    assert d["coarse_trace_r1"] == (0,) * 6
    assert d["raw_trace_r0"] == (0,) * 6
    assert d["raw_trace_r1"] == (1,) * 6
    assert d["feedback_trace_r0"] == (1,) * 6
    assert d["feedback_trace_r1"] == (0, 1, 0, 1, 0, 1)


def test_algebraic_feedback_pathologies_and_delay_repair():
    d = w.algebraic_feedback_witness()
    assert d["identity_region_with_identity_feedback"]["solution_sizes"] == [2]
    assert d["identity_region_with_identity_feedback"]["initial_solution_set"] == (
        (0, 0),
        (1, 1),
    )
    assert d["identity_region_with_negation_feedback"]["solution_sizes"] == [0]
    assert d["identity_region_with_negation_feedback"]["initial_solution_set"] == ()
    assert d["negation_region_with_identity_feedback"]["solution_sizes"] == [0]
    assert d["negation_region_with_negation_feedback"]["solution_sizes"] == [2]
    assert d["negation_region_with_negation_feedback"]["initial_solution_set"] == (
        (0, 1),
        (1, 0),
    )
    assert d["constant_zero_region_with_identity_feedback"]["solution_sizes"] == [1]
    assert d["constant_zero_region_with_identity_feedback"]["initial_solution_set"] == (
        (0, 0),
    )
    assert d["constant_zero_region_with_identity_feedback"]["well_defined"] is True
    assert d["identity_region_with_delayed_negation"]["well_defined"] is True
    assert d["negation_region_with_delayed_negation"]["well_defined"] is True
    delayed = d["delayed_causal_controller"]
    assert delayed["strictly_causal"] is True
    assert delayed["delayed_negation_strictly_causal"] is True
    assert delayed["identity_well_defined"] is True
    assert delayed["negation_well_defined"] is True
    assert d["possible_traces_nonunique_identity"]["(0,)"] == [(0,), (1,)]
    assert len(d["possible_traces_nonunique_identity"]["(0, 0)"]) == 4
    assert d["possible_traces_empty_identity_negation"]["(0,)"] == []
    assert d["pure_delay_identity_traces"]["(0, 0, 0, 0)"] == [(1, 0, 1, 0)]
    assert d["pure_delay_negation_traces"]["(0, 0, 0, 0)"] == [(0, 0, 0, 0)]
    assert d["delay_repairs_ill_defined"][
        "identity_negation_feedback_well_defined_with_delay"
    ]
    assert d["delay_repairs_ill_defined"][
        "identity_negation_feedback_no_solution_without_delay"
    ]

    scan = c.algebraic_pathology_scan()
    assert scan["region_controller_pairs"] == 16
    assert scan["solution_size_histogram"] == {"0": 2, "1": 12, "2": 2}
    assert scan["empty_solution_pairs"] == 2
    assert scan["multiple_solution_pairs"] == 2


def test_preservation_checks_exact():
    p = c.preservation_checks()
    assert p["behavior_equal_pairs_exhaustive"] == 1512
    assert p["parallel_checks"] == 12096
    assert p["parallel_failures"] == 0
    assert p["cascade_checks"] == 12096
    assert p["cascade_failures"] == 0
    assert p["delayed_feedback_checks"] == 6048
    assert p["delayed_feedback_failures"] == 0
    assert p["quotient_cost_checks"] == 6048
    assert p["quotient_cost_failures"] == 0
    assert p["unique_feedback_closure_checks"] == 6048
    assert p["unique_feedback_defined_pair_checks"] > 0
    assert p["unique_feedback_closure_failures"] == 0
    assert p["relational_trace_family_checks"] == 6048
    assert p["relational_trace_family_failures"] == 0


def test_cost_invariance_checks():
    r = c.cost_invariance_check(n_envs=4)
    assert r["machines_checked"] == 256
    assert r["behavior_equal_pairs"] == 1512
    assert r["environments_checked"] == 4
    assert r["environment_restricted_behavior_checks"] == 6048
    assert r["environment_restricted_behavior_failures"] == 0
    assert r["quotient_cost_checks"] == 6048
    assert r["quotient_cost_mismatches"] == 0
    assert r["arbitrary_cost_checks"] == 6048
    assert r["arbitrary_cost_mismatches"] == 0


def test_rectangular_trim_bound_check():
    r = c.rectangular_trim_bound_check(trials=100)
    assert r["trials"] == 100
    assert r["bound_failures"] == 0
    assert r["full_context_bound_checks"] == 100
    assert r["full_context_bound_failures"] == 0
    assert r["strict_inequality_cases"] > 0
    assert r["rect_cheaper_than_full_context_cases"] > 0


def test_additive_bound_revisit():
    d = w.additive_bound_revisit()
    assert d["component_costs"] == {"r1": (2, 1), "r2": (3, 2)}
    assert d["composite_cost"] == (6, 3)
    assert d["state_count_sum"] == 5
    assert d["state_count_product"] == 6
    assert d["additive_state_count_refuted"] is True
    assert d["bit_bound_holds"] is True
    assert d["minimality"]["two_by_two_state_max"] == 4
    assert d["minimality"]["two_by_two_state_sum"] == 4


def test_trimmed_bound_revisit():
    d = w.trimmed_bound_revisit()
    assert d["open_loop_environment"] is True
    assert d["composite_conservative_cost"] == (3, 2)
    assert d["trimmed_component_costs"] == {"r1": (2, 1), "r2": (1, 0)}
    assert d["trimmed_product_bound"] == 2
    assert d["trimmed_bound_fails_conservative"] is True
    assert d["rectangular_trim_component_costs"] == {"r1": (2, 1), "r2": (2, 1)}
    assert d["rectangular_trim_product_bound"] == 4
    assert d["rectangular_trim_bound_holds"] is True
    assert d["conservative_reachable_states"] == ((0, 0), (1, 0), (1, 1))
    assert d["actual_coupled_product_states"] == (((0, 0), 0), ((1, 0), 1))
    assert d["actual_coupled_region_states"] == ((0, 0), (1, 0))
    assert d["actual_coupled_trace_prefix"] == (0,) * 8
    assert d["one_state_composite_replacement_count"] == 1
    assert d["operational_arbitrary_cost"] == (1, 0)
    assert d["operational_bound_failure_vanishes"] is True


def test_table_accounting_audit():
    d = w.table_accounting_audit()
    small = d["small_flip_witness"]
    assert small["region_states"] == 4
    assert small["quotient_cost"] == (3, 2)
    assert small["quotient_blocks"] == ((2, 3), (1,), (0,))
    acc = small["accounting"]
    assert acc["full_table_bits"] == 12
    assert acc["full_total_bits"] == 14
    assert acc["quotient_runtime_bits"] == 11
    assert acc["state_encoder_interface_bits"] == 8
    assert acc["quotient_total_bits"] == 19
    assert small["runtime_looks_cheaper_than_full_table"] is True
    assert small["flip_after_encoder"] is True
    assert small["identity_accounting"]["quotient_total_bits"] == 14
    assert small["identity_matches_full_only_with_register"] is True

    r6 = d["r6_revisit"]
    assert r6["coarse_context_cost"] == (2, 1)
    assert r6["glued_context_cost"] == (5, 3)
    assert r6["lane5_full_table_bits_no_register"] == 60
    assert r6["consistent_full_total_bits_with_register"] == 63
    assert r6["coarse_no_map"]["quotient_total_bits"] == 19
    assert r6["coarse_with_map"]["external_interface_map_bits"] == 4
    assert r6["coarse_with_map"]["quotient_total_bits"] == 23
    assert r6["glued_no_map"]["quotient_runtime_bits"] == 53
    assert r6["glued_no_map"]["state_encoder_interface_bits"] == 18
    assert r6["glued_no_map"]["quotient_total_bits"] == 71
    assert r6["glued_with_map"]["external_interface_map_bits"] == 8
    assert r6["glued_with_map"]["quotient_total_bits"] == 79
    assert r6["coarse_cheaper_no_map"] is True
    assert r6["coarse_cheaper_with_map"] is True
    assert r6["glued_more_expensive_no_map"] is True
    assert r6["glued_more_expensive_with_map"] is True
    assert r6["verdicts_unchanged_under_consistent_register"] is True


def test_results_artifact_and_claims_ledger():
    path = ROOT / "experiments" / "context4_composition" / "data" / "results.json"
    data = json.loads(path.read_text())
    assert data["minimal_quotient_obstruction"]["quotient_cost_region"] == [2, 1]
    assert data["minimal_quotient_obstruction"]["arbitrary_cost_region"] == [1, 0]
    assert data["minimal_quotient_obstruction"]["exact_environment_behavior_equal"] is True
    assert data["preservation_checks"]["parallel_failures"] == 0
    assert data["preservation_checks"]["cascade_failures"] == 0
    assert data["preservation_checks"]["relational_trace_family_failures"] == 0
    assert data["cost_invariance_checks"]["quotient_cost_mismatches"] == 0
    assert data["cost_invariance_checks"]["arbitrary_cost_mismatches"] == 0
    assert data["rectangular_trim_bound_check"]["bound_failures"] == 0
    assert data["trimmed_bound_revisit"]["operational_arbitrary_cost"] == [1, 0]
    assert data["table_accounting_audit"]["small_flip_witness"]["quotient_cost"] == [3, 2]

    claims_path = ROOT / "experiments" / "context4_composition" / "claims.tsv"
    lines = [line for line in claims_path.read_text().splitlines() if line.strip()]
    assert lines[0].startswith("id\tclaim\tstatus\tevidence")
    ids = {line.split("\t")[0] for line in lines[1:]}
    assert len(ids) >= 14
    assert "L6-C1" in ids and "L6-C14" in ids
    statuses = {line.split("\t")[2] for line in lines[1:]}
    assert statuses <= {
        "proved",
        "independently reproduced",
        "numerically supported",
        "conjectural",
        "refuted",
    }
