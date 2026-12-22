"""Tests for Round 6 lane 8: approximate cascade and feedback error theory."""

from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pytest

from experiments.r5b_approx.model import InputLaw
from experiments.round6_approx_cascade import fixtures as F
from experiments.round6_approx_cascade.model import (
    additive_nested_distance,
    amplification_report,
    closed_loop_interface_law,
    closed_loop_trace_distribution,
    compose_cascade,
    evaluate_candidate_on_law,
    exhaustive_worst_component_errors,
    induced_output_law,
    product_candidate,
    trace_machine,
)
from experiments.round6_approx_cascade.run_all import build_results


@pytest.fixture(scope="module")
def results():
    return build_results()["witnesses"]


def test_memoryless_contraction_scan_and_additive_tight_witness(results):
    scan = results["memoryless_contraction_scan"]
    assert scan["upstream_pairs_checked"] == 1024
    assert scan["exact_downstream_comparisons"] == 4096
    assert scan["exact_violation_total"] == 0
    assert scan["exact_violations"] == {
        "worst_step": 0,
        "worst_trace": 0,
        "expected_hamming": 0,
        "distribution_tv": 0,
    }
    assert scan["approx_downstream_comparisons"] == 16384
    assert scan["approx_pointwise_bound_violations"] == 0
    assert scan["approx_eh_bound_violations"] == 0
    assert scan["approx_tv_bound_violations"] == 0

    tight = results["memoryless_additive_tight_witness"]
    assert tight["tight"] == {
        "worst_trace_additive": True,
        "expected_hamming_additive": True,
        "distribution_tv_additive": True,
    }
    assert tight["component_upstream"] == {
        "worst_step": 1,
        "worst_trace": 1,
        "expected_hamming": Fraction(3, 4),
        "distribution_tv": Fraction(1, 2),
    }
    assert tight["downstream_true_law"] == {
        "worst_step": 1,
        "worst_trace": 1,
        "expected_hamming": Fraction(1, 4),
        "distribution_tv": Fraction(1, 4),
    }
    assert tight["cascade"] == {
        "worst_step": 1,
        "worst_trace": 2,
        "expected_hamming": Fraction(1),
        "distribution_tv": Fraction(3, 4),
    }
    assert tight["upstream_true_traces_by_word"]["00"] == [0, 0]
    assert tight["upstream_true_traces_by_word"]["11"] == [0, 1]
    assert tight["upstream_replacement_traces_by_word"]["11"] == [1, 1]


def test_amplification_report_and_minimality(results):
    reports = results["amplification_tightness"]["amplification_reports_T4"]
    assert reports["wire"]["amplification_constant"] == 1
    assert reports["delay1"]["amplification_constant"] == 1
    assert reports["window_parity_m1"]["amplification_constant"] == 2
    assert reports["window_parity_m2"]["amplification_constant"] == 3
    assert reports["latch"]["amplification_constant"] == 4
    assert tuple(reports["latch"]["influence_by_coordinate"]) == (4, 3, 2, 1)
    assert reports["latch"]["witness"]["distance"] == 4

    mini = results["minimality_scan"]
    assert mini["one_state_binary_machines"]["count"] == 4
    assert mini["one_state_binary_machines"]["max_A_T_all_le_one"] is True
    assert mini["headline"]["no_one_state_amplification_above_one"] is True
    assert mini["headline"]["two_state_reaches_T_each_scanned_T"] is True
    assert mini["headline"]["T4_two_state_machines_with_A_eq_T"] == 28
    for row in mini["one_state_binary_machines"]["rows"]:
        assert row["max_A_T"] <= 1
    for row in mini["two_state_binary_machines"]["rows"]:
        assert row["max_A_T"] == row["T"]
        assert row["machine_count"] == 256


def test_amplification_tightness_table(results):
    amp = results["amplification_tightness"]
    head = amp["headline"]
    assert head["T8_wire_worst_trace"] == 1
    assert head["T8_delay1_worst_trace"] == 1
    assert head["T8_window_m1_worst_trace"] == 2
    assert head["T8_window_m2_worst_trace"] == 3
    assert head["T8_latch_worst_trace"] == 8
    assert head["latch_equals_A_T_all_T"] is True
    assert head["window_m1_constant_two_from_T2"] is True
    assert head["window_m2_equals_min_T_3"] is True
    for row in amp["rows"]:
        T = row["T"]
        assert row["upstream"] == {
            "worst_step": 1,
            "worst_trace": 1,
            "expected_hamming": Fraction(1),
            "distribution_tv": Fraction(1),
        }
        latch = row["downstreams"]["latch"]
        assert latch["A_T"] == T
        assert latch["cascade_worst_trace"] == T
        assert latch["cascade_expected_hamming"] == Fraction(T)
        assert latch["attains_A_T_times_upstream_worst"] is True
        assert row["downstreams"]["wire"]["cascade_worst_trace"] == 1
        assert row["downstreams"]["delay1"]["cascade_worst_trace"] == 1
        assert row["downstreams"]["window_parity_m1"]["cascade_worst_trace"] == min(T, 2)
        assert row["downstreams"]["window_parity_m2"]["cascade_worst_trace"] == min(T, 3)


def test_rare_event_tv_vs_eh_wire_latch(results):
    rare = results["rare_event_tv_eh"]
    assert rare["headline"]["tv_preserved_all_T"] is True
    assert rare["headline"]["latch_eh_equals_pT"] is True
    for row in rare["rows"]:
        T = row["T"]
        assert row["upstream"] == {
            "worst_step": 1,
            "worst_trace": 1,
            "expected_hamming": Fraction(1, 2),
            "distribution_tv": Fraction(1, 2),
        }
        wire = row["downstreams"]["wire"]
        assert wire["cascade_worst_trace"] == 1
        assert wire["cascade_expected_hamming"] == Fraction(1, 2)
        assert wire["cascade_distribution_tv"] == Fraction(1, 2)
        latch = row["downstreams"]["latch"]
        assert latch["cascade_worst_trace"] == T
        assert latch["cascade_expected_hamming"] == Fraction(T, 2)
        assert latch["cascade_distribution_tv"] == Fraction(1, 2)
    traces = rare["T4_traces"]
    assert traces["wire"]["true_trace_on_w0"] == [0, 0, 0, 0]
    assert traces["wire"]["replacement_trace_on_w0"] == [1, 0, 0, 0]
    assert traces["latch"]["true_trace_on_w0"] == [0, 0, 0, 0]
    assert traces["latch"]["replacement_trace_on_w0"] == [1, 1, 1, 1]


def test_true_law_stateful_approximate_downstream_failure(results):
    tls = results["true_law_stateful_failure"]
    head = tls["headline"]
    assert head["first_T_true_law_bound_violated"] == 3
    assert head["T8_true_law_bound"] == 1
    assert head["T8_replacement_law_bound"] == 7
    assert head["T8_replacement_law_bound_tight"] is True
    assert head["all_replacement_law_bounds_tight"] is True
    assert head["T8_tv_bound_holds"] is True
    for row in tls["rows"]:
        T = row["T"]
        assert row["A_T"] == 1
        assert row["upstream_worst_trace"] == 1
        assert row["downstream_true_law"]["worst_trace"] == 0
        assert row["downstream_true_law"]["distribution_tv"] == 0
        assert row["downstream_replacement_law"]["worst_trace"] == max(0, T - 2)
        assert row["cascade"]["worst_trace"] == T - 1
        assert row["cascade"]["expected_hamming"] == Fraction(T - 1)
        assert row["cascade"]["distribution_tv"] == Fraction(1)
        assert row["bound_with_replacement_law_downstream"] == T - 1
        assert row["replacement_law_bound_tight"] is True
        assert row["true_law_bound_violated"] == (T >= 3)
        assert row["tv_bound_holds"] is True


def test_feedback_latch_amplification_masking_and_conditioning(results):
    fb = results["feedback_amplification"]
    head = fb["headline"]
    assert head["T8_component_on_true_path_worst_trace"] == 1
    assert head["T8_closed_latch_worst_trace"] == 8
    assert head["T8_closed_mask_worst_trace"] == 0
    assert head["T8_open_loop_worst_trace"] == 8
    assert head["amplification_starts_at_T2"] is True
    assert head["closed_latch_equals_T_all_T"] is True
    assert head["component_on_true_path_equals_one_all_T"] is True
    for row in fb["rows"]:
        T = row["T"]
        assert row["component_on_true_interface_law"] == {
            "worst_step": 1,
            "worst_trace": 1,
            "expected_hamming": Fraction(1),
            "distribution_tv": Fraction(1),
        }
        assert row["closed_loop_latch_env"] == {
            "worst_step": 1,
            "worst_trace": T,
            "expected_hamming": Fraction(T),
            "distribution_tv": Fraction(1),
        }
        assert row["closed_loop_mask_env"]["worst_trace"] == 0
        assert row["closed_loop_mask_env"]["expected_hamming"] == 0
        assert row["component_on_mask_interface_law"]["worst_trace"] == 0
        assert row["open_loop_worst_component"]["worst_trace"] == T
        assert row["open_loop_worst_component"]["worst_word"] == [0] * T
        assert row["open_loop_worst_component"]["sup_law_tv"] == Fraction(1)
    assert fb["rows"][0]["closed_loop_latch_env"]["worst_trace"] == 1
    assert fb["rows"][1]["closed_loop_latch_env"]["worst_trace"] == 2
    assert fb["rows"][7]["true_latch_interface_words"] == [[0] + [1] * 7]

    raw_search = results["feedback_raw_y_bounded_search"]
    assert raw_search["component_pairs"] == 12
    assert raw_search["environments"] == 729
    assert raw_search["horizons"] == [2, 3]
    assert raw_search["found_count"] == 0
    assert raw_search["found_positive_closed_tv_with_zero_component_tv"] == []


def test_feedback_symmetric_tv_observation_failure(results):
    ftv = results["feedback_tv_observation_failure"]
    head = ftv["headline"]
    assert head["component_tv_under_induced_law_all_zero"] is True
    assert head["closed_observation_tv_all_one"] is True
    assert head["closed_raw_y_tv_all_zero"] is True
    assert head["T2_component_tv"] == Fraction(0)
    assert head["T2_closed_observation_tv"] == Fraction(1)
    assert head["T2_closed_raw_y_tv"] == Fraction(0)
    for row in ftv["rows"]:
        T = row["T"]
        assert row["induced_interface_law_support_size"] == 2**T
        assert row["component_under_induced_interface_law"] == {
            "worst_step": 1,
            "worst_trace": T,
            "expected_hamming": Fraction(T),
            "distribution_tv": Fraction(0),
        }
        assert row["closed_loop_observation"] == {
            "worst_step": 1,
            "worst_trace": T,
            "expected_hamming": Fraction(T),
            "distribution_tv": Fraction(1),
        }
        assert row["closed_loop_raw_y_tv"] == Fraction(0)
        assert row["raw_y_true_support_size"] == 2**T
        assert row["raw_y_replacement_support_size"] == 2**T


def test_parallel_reuse_additivity_tv_growth_and_storage(results):
    par = results["parallel_reuse"]
    head = par["headline"]
    assert head["parity_component_tv"] == Fraction(0)
    assert head["parity_m2_worst_trace"] == 2
    assert head["parity_m2_expected_hamming"] == Fraction(1)
    assert head["parity_m2_tv"] == Fraction(0)
    assert head["parity_m2_exact_persistent_bits"] == 2
    assert head["parity_m2_approx_persistent_bits"] == 0
    assert head["not_m3_tv"] == Fraction(0)
    assert head["not_m3_eh"] == Fraction(6)
    assert head["not_m3_worst_trace"] == 6
    assert head["const0_tv_growth"] == ["1/2", "3/4", "7/8"]
    assert head["const0_tv_formula_matches"] is True
    assert head["const0_eh_formula_matches"] is True
    assert head["const0_tv_subadditive"] is True

    parity = par["parity_module"]
    assert parity["component_report_T2"] == {
        "worst_step": 1,
        "worst_trace": 1,
        "expected_hamming": Fraction(1, 2),
        "distribution_tv": Fraction(0),
    }
    rows = {row["m"]: row for row in parity["parallel_rows"]}
    assert rows[1]["approx"]["worst_trace"] == 1
    assert rows[1]["approx"]["expected_hamming"] == Fraction(1, 2)
    assert rows[2]["approx"]["worst_trace"] == 2
    assert rows[2]["approx"]["expected_hamming"] == Fraction(1)
    assert rows[2]["exact"]["persistent_bits"] == 2
    assert rows[2]["approx"]["replacement_persistent_bits"] == 0
    assert rows[1]["exact"]["table_bits"] == 8
    assert rows[1]["approx"]["replacement_table_bits"] == 2

    for row in par["not_parallel_rows"]:
        m = row["m"]
        assert row["distribution_tv"] == Fraction(0)
        assert row["expected_hamming"] == Fraction(2 * m)
        assert row["worst_trace"] == 2 * m
        assert row["worst_step"] == m
    for row in par["const0_parallel_rows"]:
        m = row["m"]
        assert row["distribution_tv"] == Fraction(1) - Fraction(1, 2**m)
        assert row["expected_hamming"] == Fraction(m, 2)
        assert row["worst_trace"] == m


def test_sequential_reuse_cancellation(results):
    seq = results["sequential_reuse_cancellation"]
    assert seq["component_vector_T1_biased"] == {
        "worst_step": 1,
        "worst_trace": 1,
        "expected_hamming": Fraction(1),
        "distribution_tv": Fraction(1, 2),
    }
    assert seq["headline"]["even_stages_exact"] is True
    assert seq["headline"]["odd_stages_match_component"] is True
    assert seq["headline"]["m2_error"] == 0
    assert seq["headline"]["m1_tv"] == Fraction(1, 2)
    assert seq["headline"]["m2_tv"] == Fraction(0)
    rows = {row["stages"]: row for row in seq["rows"]}
    assert rows[2]["worst_trace"] == 0
    assert rows[2]["distribution_tv"] == Fraction(0)
    assert rows[4]["worst_trace"] == 0
    assert rows[1]["worst_trace"] == 1
    assert rows[3]["worst_trace"] == 1


def test_model_composition_validation_and_induced_law_exactness():
    wire = F.wire01()
    not_m = F.not01()
    comp = compose_cascade(wire, not_m, name="not_after_wire")
    assert trace_machine(comp, comp.initial[0], (0, 1, 1)) == (1, 0, 0)
    # NOT after NOT is the identity.
    comp2 = compose_cascade(not_m, not_m, name="double_not")
    assert trace_machine(comp2, comp2.initial[0], (0, 1, 1)) == (0, 1, 1)
    with pytest.raises(ValueError, match="cascade alphabet mismatch"):
        compose_cascade(wire, F.const0_single_input())

    base = F.parity_accumulate()
    cand = F.parity_map_candidate(base)
    law = InputLaw(
        "uniform_T2",
        {
            (0, 0): Fraction(1, 4),
            (0, 1): Fraction(1, 4),
            (1, 0): Fraction(1, 4),
            (1, 1): Fraction(1, 4),
        },
    )
    report = evaluate_candidate_on_law(base, cand, 2, law)
    assert report["worst_trace"] == 1
    assert report["expected_hamming"] == Fraction(1, 2)
    assert report["distribution_tv"] == Fraction(0)
    with pytest.raises(ValueError):
        evaluate_candidate_on_law(base, cand, 1, law)
    bad_law = InputLaw("bad_symbol", {(2, 0): Fraction(1)})
    with pytest.raises(ValueError, match="outside machine input alphabet"):
        evaluate_candidate_on_law(base, cand, 2, bad_law)

    Q = induced_output_law(base, 2, law, name="Q")
    assert sum(Q.weights.values(), Fraction(0)) == 1
    Q_repl = induced_output_law(
        base, 2, law, name="Q_repl", replacement=cand
    )
    assert sum(Q_repl.weights.values(), Fraction(0)) == 1


def test_product_and_feedback_trace_helpers_exact():
    # Product of two NOT wires equals identity componentwise at T=2.
    base_product, cand_product = product_candidate(
        [F.wire01(), F.wire01()],
        [F.not01_candidate(F.wire01()), F.not01_candidate(F.wire01())],
        name="prod2",
    )
    law = InputLaw(
        "uniform_T1",
        {((0, 0),): Fraction(1, 4), ((0, 1),): Fraction(1, 4),
         ((1, 0),): Fraction(1, 4), ((1, 1),): Fraction(1, 4)},
    )
    report = evaluate_candidate_on_law(
        base_product,
        cand_product,
        1,
        law,
        output_distance=additive_nested_distance,
    )
    assert report["worst_trace"] == 2
    assert report["worst_step"] == 2
    assert report["expected_hamming"] == Fraction(2)
    assert report["distribution_tv"] == Fraction(0)

    region = F.const1_on_01()
    cand = F.wire01_candidate(region)
    env = F.feedback_latch_env()
    ext = InputLaw("unary_T3", {(0, 0, 0): Fraction(1)})
    xlaw = closed_loop_interface_law(region, env, 3, ext, name="x_T3")
    assert xlaw.weights == {(0, 1, 1): Fraction(1)}
    worst = exhaustive_worst_component_errors(region, cand, 3)
    assert worst["worst_trace"] == 3
    assert worst["worst_word"] == (0, 0, 0)
    assert worst["sup_law_tv"] == Fraction(1)
    # Symmetric feedback environment: raw y is uniform in both runs, obs differs.
    sym = F.feedback_symmetric_env()
    wire = F.wire01()
    not_cand = F.not01_candidate(wire)
    uniform2 = InputLaw(
        "uniform_T2",
        {(0, 0): Fraction(1, 4), (0, 1): Fraction(1, 4),
         (1, 0): Fraction(1, 4), (1, 1): Fraction(1, 4)},
    )
    true_y = closed_loop_trace_distribution(wire, sym, 2, uniform2, trace_kind="y")
    rep_y = closed_loop_trace_distribution(
        wire, sym, 2, uniform2, trace_kind="y", replacement=not_cand
    )
    assert len(true_y) == 4 and len(rep_y) == 4
    assert all(p == Fraction(1, 4) for p in true_y.values())
    assert all(p == Fraction(1, 4) for p in rep_y.values())
    true_z = closed_loop_trace_distribution(wire, sym, 2, uniform2, trace_kind="z")
    rep_z = closed_loop_trace_distribution(
        wire, sym, 2, uniform2, trace_kind="z", replacement=not_cand
    )
    assert true_z == {(1, 1): Fraction(1)}
    assert rep_z == {(0, 0): Fraction(1)}
    # Amplification report helper returns A_T and witness.
    rep = amplification_report(F.window_parity(1), 3)
    assert rep["amplification_constant"] == 2
    assert rep["witness"]["distance"] == 2
