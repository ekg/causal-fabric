"""Tests for Round 5B lane 3: approximate contextual minimization."""

from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pytest

from experiments.r5b_approx import fixtures as F
from experiments.r5b_approx.model import (
    LayeredCandidate,
    evaluate_candidate,
    evaluate_layered_candidate,
    fixed_word_law,
    uniform_iid_law,
    validate_layered_candidate,
)
from experiments.r5b_approx.run_all import build_results
from experiments.r5b_approx.witnesses import layered_schedule_candidates


@pytest.fixture(scope="module")
def results():
    return build_results()["witnesses"]


def test_layered_candidate_convention_regression():
    """Fixed-length transition convention: entry t maps to layer t+1, last empty."""
    region = F.toggler_autonomous()
    env = F.fixed_input_env(0, region.outputs)
    cands = layered_schedule_candidates(region, 3, region.outputs)
    assert len(cands) == 8
    for cand in cands:
        assert len(cand.transition) == cand.horizon
        assert cand.transition[-1] == {}
        validate_layered_candidate(region, cand)

    bad_length = LayeredCandidate(
        name="bad_length",
        horizon=3,
        inputs=region.inputs,
        outputs=region.outputs,
        layer_states=((0,), (0,), (0,)),
        output=({(0, 0): 0}, {(0, 0): 1}, {(0, 0): 0}),
        transition=({(0, 0): 0}, {(0, 0): 0}),  # wrong length 2
        initial_map={0: 0},
    )
    with pytest.raises(ValueError, match="transition table count"):
        validate_layered_candidate(region, bad_length)

    bad_last = LayeredCandidate(
        name="bad_last",
        horizon=3,
        inputs=region.inputs,
        outputs=region.outputs,
        layer_states=((0,), (0,), (0,)),
        output=({(0, 0): 0}, {(0, 0): 1}, {(0, 0): 0}),
        transition=({(0, 0): 0}, {(0, 0): 0}, {(0, 0): 0}),
        initial_map={0: 0},
    )
    with pytest.raises(ValueError, match="last-layer transition"):
        validate_layered_candidate(region, bad_last)

    exact = [c for c in cands if c.name == "layered_010"]
    assert len(exact) == 1
    report = evaluate_layered_candidate(
        region,
        env,
        exact[0],
        fixed_word_law((0, 0, 0)),
    )
    assert report["worst_trace"] == 0
    assert report["costs"]["persistent_bits"] == 0
    assert report["costs"]["table_bits"] == 3


def test_parity_tv_zero_at_zero_bits_but_pointwise_needs_one_bit(results):
    parity = results["parity_curves"]
    headline = parity["headline"]
    assert headline["T2_uniform_zero_tv_at_zero_bits"] is True
    assert headline["T2_uniform_zero_bits_pointwise_worst_trace"] == 1
    assert headline["T2_uniform_expected_hamming_at_zero_bits"] == "1/2"
    assert headline["T2_exact_pointwise_requires_persistent_bits"] == 1
    assert headline["T3_uniform_zero_tv_at_zero_bits"] is True
    # Curve by persistent bits: TV reaches 0 at 0 bits; worst trace needs 1 bit.
    curve_worst = parity["uniform_reports"]["T2"]["curve_worst_trace_by_persistent_bits"]
    assert [(e["cost"], e["error"]) for e in curve_worst] == [(0, 1), (1, 0)]
    curve_tv = parity["uniform_reports"]["T2"]["curve_tv_by_persistent_bits"]
    assert [(e["cost"], e["error"]) for e in curve_tv] == [(0, "0"), (1, "0")]
    curve_eh = parity["uniform_reports"]["T2"][
        "curve_expected_hamming_by_persistent_bits"
    ]
    assert [(e["cost"], e["error"]) for e in curve_eh] == [(0, "1/2"), (1, "0")]


def test_parity_law_dependence_and_ordering_reversal(results):
    parity = results["parity_curves"]
    headline = parity["headline"]
    assert headline["T2_fixed_zero_exact_pointwise_at_zero_bits"] is True
    assert headline["T2_fixed_alternating_exact_pointwise_at_zero_bits"] is True
    law = headline["law_dependence"]
    assert law["map_(1,0)_T2_uniform_tv"] == "0"
    assert law["map_(1,0)_T2_fixed_zero_tv"] == "1"
    assert law["map_(0,0)_T2_uniform_tv"] == "3/4"
    assert law["map_(0,0)_T2_fixed_zero_tv"] == "0"
    rev = headline["T2_tv_vs_expected_ordering_reversal"]
    assert rev["reversed"] is True
    assert Fraction(rev["low_tv_value"]) < Fraction(rev["high_tv_value"])
    assert Fraction(rev["low_tv_expected_hamming"]) > Fraction(
        rev["high_tv_expected_hamming"]
    )


def test_parity_delta_regimes_separate_at_delta_zero(results):
    parity = results["parity_curves"]
    delta0 = parity["uniform_reports"]["T2"]["delta_table"]["0"]
    map_a = delta0["k1_t00_o01_i0"]
    identity = delta0["identity_R_parity_accumulate"]
    assert map_a["distributional_tv_le_delta"] is True
    assert map_a["distributional_expected_rate_le_delta"] is False
    assert map_a["pointwise_step_le_delta"] is False
    assert map_a["pointwise_worst_rate_le_delta"] is False
    assert map_a["exact_pointwise"] is False
    assert all(identity.values())
    delta_half = parity["uniform_reports"]["T2"]["delta_table"]["1/2"]
    map_a_half = delta_half["k1_t00_o01_i0"]
    assert map_a_half["pointwise_worst_rate_le_delta"] is True
    assert map_a_half["pointwise_step_le_delta"] is False


def test_toggle_horizon_exactness_and_persistent_vs_total_storage_reversal(results):
    toggle = results["toggle_stationary_layered"]
    rows = {row["T"]: row for row in toggle["rows"]}
    assert rows[1]["stationary_exact_storage"]["persistent_bits"] == 0
    assert rows[1]["stationary_exact_storage"]["total_storage_free_initial"] == 1
    assert rows[1]["zero_bit_stationary_exact_exists"] is True
    assert rows[2]["stationary_exact_storage"]["persistent_bits"] == 1
    assert rows[2]["stationary_exact_storage"]["total_storage_free_initial"] == 5
    assert rows[2]["stationary_by_reachable_states"]["1"]["worst_trace"] == 1
    assert rows[2]["zero_bit_stationary_exact_exists"] is False
    r6 = rows[6]["stationary_by_reachable_states"]["1"]
    assert r6["worst_trace"] == 3  # floor(T/2) for the one-state stationary best
    rev = toggle["headline"]["persistent_vs_total_storage_reversal"]
    assert rev == {
        "T": 6,
        "both_worst_trace_zero": True,
        "layered_persistent_bits": 0,
        "layered_total_storage": 6,
        "stationary_persistent_bits": 1,
        "stationary_total_storage": 5,
    }


def test_cycle4_state_bits_tie_but_charged_total_storage_loses_to_full(results):
    cycle = results["cycle4_initial_ensemble_accounting"]
    rows = cycle["rows"]
    assert rows["k1"]["worst_trace"] == 1
    assert rows["k1"]["expected_hamming"] == "3/4"
    assert rows["k2"]["expected_hamming"] == "1/2"
    assert rows["k3"]["worst_trace"] == 1
    assert rows["k3"]["expected_hamming"] == "1/4"
    assert rows["k3"]["distribution_tv"] == "1/4"
    assert rows["k4"]["worst_trace"] == 0
    h = cycle["headline"]
    assert h["full_machine_storage_bits"] == 18
    assert h["full_persistent_bits"] == 2
    assert h["k3_persistent_bits"] == 2
    assert h["state_bits_vs_full_tie"] is True
    assert h["k3_free_initial_total"] == 14
    assert h["k3_charged_initial_min_total"] == 20
    assert h["k3_charged_initial_full_total"] == 22
    assert h["free_total_k3_beats_full"] is True
    assert h["charged_total_k3_loses_to_full"] is True


def test_exhaustive_pointwise_distributional_scan(results):
    scan = results["minimal_pointwise_distributional_scan"]
    assert scan["inequality_check"]["reports_checked"] == 6144
    assert scan["inequality_check"]["violations"] == 0
    t1 = scan["results"]["T1"]
    t2 = scan["results"]["T2"]
    assert t1["regions_with_tv_zero_mixture_but_no_pointwise_exact"] == 64
    assert t1["separations_by_initial_set"] == {"(0, 1)": 64}
    assert t2["regions_with_tv_zero_mixture_but_no_pointwise_exact"] > 0
    assert t2["separations_by_initial_set"]["(0,)"] == 24
    assert t2["separations_by_initial_set"]["(1,)"] == 24
    assert scan["first_strict_witness"] is not None
    assert scan["first_strict_witness"]["T"] == 1
    assert scan["first_ordering_reversal"] is not None
    assert scan["first_ordering_reversal"]["type"] == "tv_vs_expected_hamming"
    assert scan["first_tv_vs_worst_reversal"] is not None
    assert scan["first_tv_vs_worst_reversal"]["T"] == 2


def test_lumping_relation_and_bounded_gaps(results):
    lump = results["lumping_gap_scan"]
    c2 = lump["two_state_k1"]["counts"]
    c3 = lump["three_state_one_input_k2"]["counts"]
    assert c2["regions"] == 768
    assert c3["regions"] == 216
    assert c2["containment_violations"] == 0
    assert c3["containment_violations"] == 0
    # Bounded positive for TV, bounded negative for worst/expected in this class.
    assert c2["arbitrary_strict_better_tv"] > 0
    assert c2["arbitrary_strict_better_worst"] == 0
    assert c2["arbitrary_strict_better_expected"] == 0
    assert c3["arbitrary_strict_better_worst"] == 0
    assert c3["arbitrary_strict_better_expected"] == 0


def test_cascade_error_amplification_and_memoryless_contrast(results):
    casc = results["cascade_amplification"]
    rows = {row["T"]: row for row in casc["rows"]}
    for T in range(2, 9):
        assert rows[T]["R1_component_worst_trace"] == 1
        assert rows[T]["R2_component_worst_trace"] == 0
        assert rows[T]["latch_cascade_worst_trace"] == T - 1
        assert rows[T]["memoryless_wire_cascade_worst_trace"] == 1
    assert rows[2]["latch_cascade_true_trace"] == [0, 1]
    assert rows[4]["latch_cascade_true_trace"] == [0, 1, 1, 1]
    assert rows[4]["latch_cascade_replacement_trace"] == [0, 0, 0, 0]
    assert rows[8]["latch_cascade_replacement_trace"] == [0] * 8
    assert casc["headline"]["amplification_grows_with_horizon"] is True


def test_parallel_reuse_error_accumulates_additively(results):
    par = results["parallel_reuse"]
    rows = {row["m"]: row for row in par["rows"]}
    assert rows[1]["map_candidate"]["worst_trace"] == 1
    assert rows[1]["map_candidate"]["expected_hamming"] == "1/2"
    assert rows[1]["map_candidate"]["distribution_tv"] == "0"
    assert rows[2]["map_candidate"]["worst_trace"] == 2
    assert rows[2]["map_candidate"]["expected_hamming"] == "1"
    assert rows[2]["map_candidate"]["distribution_tv"] == "0"
    assert par["headline"]["linear_scaling_observed"] is True
    assert rows[2]["reuse_storage_accounting"]["independent_exact_persistent_bits"] == 2
    assert rows[2]["reuse_storage_accounting"]["independent_approx_persistent_bits"] == 0


def test_rate_distortion_static_quantizer_bridge(results):
    rd = results["rate_distortion_static_bridge"]
    by_name = {ex["name"]: ex for ex in rd["examples"]}
    uniform4 = {row["k"]: row for row in by_name["M4_uniform"]["rows"]}
    assert uniform4[1]["bruteforce_min_expected_hamming"] == "3/4"
    assert uniform4[2]["bruteforce_min_expected_hamming"] == "1/2"
    assert uniform4[3]["bruteforce_min_expected_hamming"] == "1/4"
    skewed = {row["k"]: row for row in by_name["M4_skewed"]["rows"]}
    assert skewed[1]["bruteforce_min_expected_hamming"] == "1/2"
    assert skewed[2]["bruteforce_min_expected_hamming"] == "1/4"
    assert skewed[3]["bruteforce_min_expected_hamming"] == "1/8"
    uniform3 = {row["k"]: row for row in by_name["M3_uniform"]["rows"]}
    assert uniform3[1]["bruteforce_min_expected_hamming"] == "2/3"
    assert uniform3[2]["bruteforce_min_expected_hamming"] == "1/3"
    for ex in rd["examples"]:
        for row in ex["rows"]:
            assert row["matches_formula"] is True


def test_model_input_law_validation_and_exact_report():
    region = F.parity_accumulate()
    env = F.full_env(region.inputs, region.outputs)
    law = uniform_iid_law(env.external_inputs, 1)
    assert sum(law.weights.values(), Fraction(0)) == 1
    report = evaluate_candidate(
        region, env, F.identity_candidate(region), 1, law
    )
    assert report["worst_trace"] == 0
    assert report["worst_step"] == 0
    assert report["distribution_tv"] == 0
    assert report["expected_hamming"] == 0
    with pytest.raises(ValueError):
        evaluate_candidate(region, env, F.identity_candidate(region), 1, fixed_word_law((0, 0)))
