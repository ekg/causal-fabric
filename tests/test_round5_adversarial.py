"""Tests for Round-5 lane-8 adversarial replication certificates."""

from __future__ import annotations

import json
from pathlib import Path

from experiments.round5_adversarial import (
    amortized_audit,
    boundary_audit,
    core,
    hierarchy_audit,
    run_all,
)

ROOT = Path(__file__).resolve().parents[1] / "experiments" / "round5_adversarial"


def test_threshold_arithmetic_matches_bruteforce():
    grid = amortized_audit.threshold_grid_audit(limit=5)
    assert grid["mismatches"] == 0
    assert grid["checked"] == 6 ** 4
    # exact tie boundary: 12 + n*1 vs 8 + n*2 => tie at n=4, A wins from n=5
    assert amortized_audit.first_strict_a_win(12, 1, 8, 2) == 5
    assert amortized_audit.first_strict_a_win(12, 1, 16, 2) == 1
    assert amortized_audit.first_strict_a_win(56, 2, 8, 2) is None


def test_independent_amortized_examples_and_accounting_variants():
    examples = {(e["rule"], e["final_mode"]): e for e in amortized_audit.independent_examples()}
    r90 = examples[(90, "parity")]
    assert r90["quotient_profile"] == [2, 2]
    t = r90["thresholds"]
    assert t["baseline_storage"]["n_star_strict_a_win"] == 5
    assert t["baseline_storage"]["n_star_strict_a_win"] == t["baseline_storage"]["bruteforce_n_star"]
    # charging an explicit rule truth table flips to immediate win
    assert t["full_rule_truth_table_charged"]["n_star_strict_a_win"] == 1
    # charging the encoder per copy removes the amortized advantage entirely
    assert t["encoder_per_copy_not_shared"]["n_star_strict_a_win"] is None
    # weighting runtime operations (full OTF does w cell evals/step) moves n*
    assert t["runtime_ops_weight_1"]["n_star_strict_a_win"] == 3
    # equal-state-bits context: storage-only never wins, runtime ops make it win
    r90full = examples[(90, "full")]
    assert r90full["quotient_profile"] == [4, 4]
    assert r90full["thresholds"]["baseline_storage"]["n_star_strict_a_win"] is None
    assert r90full["thresholds"]["runtime_ops_weight_1"]["n_star_strict_a_win"] == 49


def test_lane2_audit_summary_if_recorded():
    path = ROOT / "lane2_audit.json"
    if not path.exists():
        return
    data = json.loads(path.read_text())
    assert data["held_out_rows"] == 272
    c = data["comparisons"]["task_machine_anf_circuit_vs_full_state_on_the_fly"]
    assert c["baseline_a_wins"] == 166
    assert c["runtime_weight1_win_to_loss"] == 80
    c2 = data["comparisons"]["task_machine_shared_tables_vs_full_state_on_the_fly"]
    assert c2["baseline_no_a_win"] == 106
    assert c2["runtime_weight1_loss_to_win"] == 106
    assert c2["runtime_weight1_nstar_changed"] == 150
    assert data["full_rule_truth_table_charge"]["task_machine_anf_circuit"]["changed_rows"] == 166


def test_boundary_fixture_witnesses_and_scope():
    fx = boundary_audit.fixture_audit(h=3)
    assert fx["per_time_alphabets_equal"] is True
    obs = fx["feedback_observer"]
    # nonconstant restricted output (0^h and 1^h), memoryless valid, full needs 1 bit
    assert obs["const_output_values"] == [0, 1]
    assert obs["const_response_sequences"] == [(0, 0, 0), (1, 1, 1)]
    assert obs["memoryless_layered_valid_const"]["valid"] is True
    assert obs["memoryless_layered_valid_full"]["valid"] is False
    assert obs["min_persistent_bits_const"] == 0
    assert obs["min_persistent_bits_full"] == 1
    assert obs["one_state_stationary_valid_const"] == [{0: 0, 1: 1}]
    assert obs["one_state_stationary_valid_full"] == []
    # weaker memory-coupling witness has constant 0 output on constant streams
    mc = fx["memory_coupling"]
    assert mc["const_output_values"] == [0]
    assert mc["min_persistent_bits_const"] == 0
    assert mc["min_persistent_bits_full"] == 1
    # coupled output-dependent feedback: all environment initial states checked
    fb = fx["feedback_self_read"]
    assert fb["streams_are_constant_pair"] is True
    assert fb["all_environment_initial_states_checked"] is True
    assert fb["coupled_stream_count"] == 2
    assert fb["memoryless_output_equals_input_valid"] is True
    # scope caveat: adding region initial state 1 breaks the 0-bit conclusion
    all_init = fx["feedback_self_read_all_region_init"]
    assert all_init["streams_are_constant_pair"] is False
    assert all_init["memoryless_output_equals_input_valid"] is False
    # distributional separation
    sw = fx["swapped_output"]
    assert sw["pointwise_response_equal"] is False
    assert sw["pointwise_hamming_differing_words"] == 8
    assert sw["uniform_output_distributions_equal"] is True
    assert sw["all_output_counts_equal_1"] is True


def test_boundary_monotonicity_and_ca_language_example():
    mono = boundary_audit.monotonicity_audit(h=2)
    assert mono["machines"] == 768
    assert mono["monotonicity_checks"] == 2304
    assert mono["monotonicity_violations"] == 0
    assert mono["abstraction_checks"] == 3072
    assert mono["abstraction_violations"] == 0
    ca = boundary_audit.ca_language_example()
    assert ca["same_per_time_alphabets"] is True
    assert ca["languages_differ"] is True
    for info in ca["exterior_rules"].values():
        assert info["all_global_initial_checked"] is True
        assert info["global_initial_count"] == 16
        assert info["exterior_state_count"] == 4


def test_hierarchy_exact_equality_composition_and_accounting():
    eq = hierarchy_audit.equality_audit()
    assert eq["mismatches"] == 0
    assert eq["checks"] >= 1152
    series = hierarchy_audit.series_composition_audit()
    assert series["mismatches"] == 0
    assert series["checks"] == 960
    cone = hierarchy_audit.cone_query_audit()
    assert cone["mismatches"] == 0
    assert cone["cone_formula_mismatches"] == 0
    sweep = hierarchy_audit.accounting_sweep()
    by_w = {row["w"]: row for row in sweep}
    # small width: DAG program is larger than the explicit flat table
    assert by_w[3]["slp_exceeds_flat"] is True
    assert by_w[4]["slp_explicit_wiring_exceeds_flat"] is True
    assert by_w[6]["slp_explicit_wiring_exceeds_flat"] is False
    assert by_w[8]["flat_over_slp"] > 10.0
    # DAG vs unrolled circuit is a bounded small-factor gain, not exponential
    assert max(row["unrolled_over_slp"] for row in sweep) < 4.0


def test_stored_results_and_external_spot_checks_are_consistent():
    stored = json.loads((ROOT / "results.json").read_text())
    run_all.validate(stored)
    ext = json.loads((ROOT / "external_spot_checks.json").read_text())
    for name, info in ext["sources"].items():
        assert info["sha256"] is not None and len(info["sha256"]) == 64
        assert "path" in info
    checks = ext["checks"]
    assert checks["lane1_threshold_grid"]["mismatches_vs_bruteforce"] == 0
    l2 = checks["lane2_held_out_storage_vs_runtime_ops"]
    assert l2["task_anf_vs_full_otf"]["runtime_weight1_win_to_loss"] == 80
    assert l2["task_shared_tables_vs_full_otf"]["runtime_weight1_loss_to_win"] == 106
    assert checks["lane6_hierarchical_spot_checks"]["ring_errors"] == 0
    assert checks["lane6_hierarchical_spot_checks"]["open_errors"] == 0
