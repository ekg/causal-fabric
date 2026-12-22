"""Tests for lane 5: contextual composition, feedback and ordering reversals."""

from __future__ import annotations

import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.contextual_composition import witnesses as w
from experiments.contextual_composition.machines import (
    coarsest_congruence,
    contextual_cost,
    coupled_trace,
    experiment_profile,
    profile_refines,
    quotient_traces_match,
)

ROOT = Path(__file__).resolve().parents[1]


def test_sanity_limits_empty_and_fully_distinguishing_environments():
    result = w.sanity_limits_check()
    assert result["machines_checked"] == 256
    assert result["empty_env_failures"] == 0
    assert result["full_env_failures"] == 0
    # direct check on one machine
    m = w.reversal_machine_a()
    assert contextual_cost(m, w.empty_env((0, 1), (0, 1))) == (1, 0)
    assert contextual_cost(m, w.fully_distinguishing_env((0, 1), (0, 1))) == (2, 1)


def test_quotient_validation_and_congruence_minimality():
    q = w.quotient_validation_check()
    assert q["checks"] == 80
    assert q["trace_failures"] == 0
    c = w.congruence_minimality_check()
    assert c["minimality_failures"] == 0


def test_profile_invariance_and_monotonicity_under_refinement():
    inv = w.profile_invariance_certificate()
    assert inv["machines_checked"] == 256
    assert inv["same_profile_count"] == 256
    assert inv["cost_mismatches"] == 0
    assert inv["profile_invariance_holds"]

    mono = w.monotonicity_profile_check()
    assert mono["machine_env_pairs_checked"] == 6400
    assert mono["comparable_refinement_pairs"] > 0
    assert mono["monotonicity_failures"] == 0

    proj = w.feedback_projection_monotonicity_check()
    assert proj["checks"] == 10240
    assert proj["monotonicity_failures"] == 0


def test_minimal_ordering_reversal_witness_and_exhaustive_search():
    e0, e1 = w.reversal_environments()
    a = w.reversal_machine_a()
    b = w.reversal_machine_b()
    # reversal in state counts and in persistent bits
    assert contextual_cost(a, e0) == (1, 0)
    assert contextual_cost(a, e1) == (2, 1)
    assert contextual_cost(b, e0) == (2, 1)
    assert contextual_cost(b, e1) == (1, 0)
    assert contextual_cost(a, e0)[0] < contextual_cost(b, e0)[0]
    assert contextual_cost(a, e1)[0] > contextual_cost(b, e1)[0]
    # environments are minimal: one state, one external symbol, open-loop
    assert e0.is_open_loop((0, 1)) and e1.is_open_loop((0, 1))
    assert len(e0.states) == 1 and len(e0.ext_inputs) == 1
    assert experiment_profile(a, e0) == ((0, (0, 1)),)
    assert experiment_profile(a, e1) == ((1, (0, 1)),)

    search = w.minimal_reversal_search()
    assert search["machine_count"] == 256
    assert search["pair_count"] == 32640
    assert search["strict_reversal_pairs"] == 2304
    assert search["cost_distribution"] == {
        "1,1": 144,
        "1,2": 48,
        "2,1": 48,
        "2,2": 16,
    }


def test_feedback_raising_and_cheaper_witnesses():
    raise_w = w.feedback_raising_witness()
    assert raise_w["projection_open_loop"] is True
    assert raise_w["feedback_open_loop"] is False
    assert raise_w["projection_cost"] == (1, 0)
    assert raise_w["feedback_cost"] == (2, 1)
    assert raise_w["raising"] is True
    assert raise_w["profile_refines"] is True

    r, e_proj, e_fb = w.feedback_raising_components()
    # actual closed-loop traces: projection is constant, feedback reveals state
    assert coupled_trace(r, e_proj, 0, 0, (0, 0, 0, 0, 0, 0)) == (0, 0, 0, 0, 0, 0)
    assert coupled_trace(r, e_fb, 0, 0, (0, 0, 0, 0, 0, 0)) == (0, 0, 0, 1, 0, 1)
    assert quotient_traces_match(r, e_proj, 4)
    assert quotient_traces_match(r, e_fb, 4)

    cheap_w = w.feedback_cheaper_witness()
    assert cheap_w["open_loop_is_open"] is True
    assert cheap_w["feedback_is_open"] is False
    assert cheap_w["open_loop_cost"] == (4, 2)
    assert cheap_w["feedback_cost"] == (2, 1)
    assert cheap_w["feedback_cheaper"] is True
    assert cheap_w["quotient_traces_match_open"]
    assert cheap_w["quotient_traces_match_feedback"]


def test_parallel_composition_exactness_and_additive_counterexample():
    tight = w.parallel_tight_witness()
    assert tight["component_costs"] == {"r1": (2, 1), "r2": (2, 1)}
    assert tight["composite_cost"] == (4, 2)
    assert tight["reachable_class_pairs"] == 4
    assert tight["exact_multiplicativity"]

    add = w.parallel_additive_counterexample()
    assert add["component_costs"] == {"r1": (2, 1), "r2": (3, 2)}
    assert add["composite_cost"] == (6, 3)
    assert add["state_count_sum"] == 5
    assert add["state_count_product"] == 6
    assert add["additive_state_count_refuted"] is True
    assert add["bit_bound_holds"] is True

    gap = w.parallel_reachability_gap_witness()
    assert gap["component_costs"] == {"r1": 2, "r2": 2}
    assert gap["component_product"] == 4
    assert gap["composite_cost"] == 3
    assert gap["realized_class_pairs"] == 3
    assert gap["equals_realized_class_pairs"] is True
    assert gap["strictly_below_product"] is True

    checks = w.composition_theorem_checks()
    assert checks["parallel_checks"] == 60
    assert checks["parallel_failures"] == 0
    assert checks["cascade_checks"] == 60
    assert checks["cascade_failures"] == 0
    assert checks["cascade_strict_instances"] > 0


def test_cascade_strict_inequality_and_trimmed_context_failure():
    strict = w.cascade_strict_witness()
    assert strict["component_costs"] == {
        "r1_full_context": (2, 1),
        "r2_full_context": (2, 1),
    }
    assert strict["composite_cost"] == (1, 0)
    assert strict["product_bound"] == 4
    assert strict["strict"] is True
    assert strict["below_max_component"] is True
    assert strict["quotient_traces_match"] is True

    trim = w.cascade_trimmed_failure_witness()
    assert trim["open_loop_environment"] is True
    assert trim["composite_cost"] == (3, 2)
    assert trim["trimmed_component_costs"] == {"r1": (2, 1), "r2": (1, 0)}
    assert trim["trimmed_product_bound"] == 2
    assert trim["trimmed_bound_fails"] is True
    assert trim["full_component_costs"] == {"r1": (2, 1), "r2": (2, 1)}
    assert trim["full_product_bound"] == 4
    assert trim["full_bound_holds"] is True


def test_gluing_interface_and_table_bit_accounting():
    g = w.gluing_interface_witness()
    assert g["coarse_context_cost"] == (2, 1)
    assert g["glued_context_cost"] == (5, 3)
    assert g["coarse_context_blocks"] == ((0, 1, 2), (3, 4, 5))
    assert g["glued_context_blocks"] == ((0, 1), (2,), (3,), (4,), (5,))
    assert g["full_bits"] == 60
    acc = g["accounting"]
    assert acc["coarse_c2_no_map"]["quotient_runtime_bits"] == 13
    assert acc["coarse_c2_no_map"]["state_encoder_interface_bits"] == 6
    assert acc["coarse_c2_no_map"]["quotient_total_bits"] == 19
    assert acc["coarse_c2_with_map"]["external_interface_map_bits"] == 4
    assert acc["coarse_c2_with_map"]["quotient_total_bits"] == 23
    assert acc["glued_c5_no_map"]["quotient_runtime_bits"] == 53
    assert acc["glued_c5_no_map"]["state_encoder_interface_bits"] == 18
    assert acc["glued_c5_no_map"]["quotient_total_bits"] == 71
    assert acc["glued_c5_with_map"]["external_interface_map_bits"] == 8
    assert acc["glued_c5_with_map"]["quotient_total_bits"] == 79
    assert g["coarse_replacement_cheaper_after_interface"] is True
    assert g["glued_raw_runtime_looks_cheaper"] is True
    assert g["glued_replacement_more_expensive_after_encoder"] is True
    assert g["glued_replacement_more_expensive_with_map"] is True
    assert g["quotient_traces_match_coarse"] and g["quotient_traces_match_full"]
    assert g["profile_refinement_coarse_to_full"] is True


def test_bit_rounding_inequality_and_results_artifact():
    br = w.bit_rounding_check()
    assert br["max_n"] == 128
    assert br["violations"] == 0
    assert (3, 5) in [tuple(p) for p in br["strict_examples"]]

    path = ROOT / "experiments" / "contextual_composition" / "data" / "results.json"
    data = json.loads(path.read_text())
    assert data["ordering_reversal"]["search"]["strict_reversal_pairs"] == 2304
    assert data["gluing_interface"]["glued_context_cost"] == [5, 3]
    assert data["cascade_trimmed_failure"]["trimmed_bound_fails"] is True
    assert data["feedback_raising"]["feedback_cost"] == [2, 1]
