"""Exact tests for Round 6 lane 2: feedback and partial-observation lower bounds."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.round6_feedback_bounds.core import (
    DC,
    FeedbackEnvironment,
    backward_literal_profile,
    exact_arbitrary_replacement,
    feedback_full_observation_equivalence_scan,
    feedback_residual_report,
    one_way_profile,
    partial_observation_scan,
    search_feedback_replacement,
    verify_feedback_replacement,
)
from experiments.round6_feedback_bounds.run_all import build_results, jsonable
from experiments.round6_feedback_bounds.witnesses import (
    feedback_partial_hidden_step0_canonical_replacement,
    feedback_partial_hidden_step0_model,
    feedback_restriction_h2_model,
    feedback_single_region_two_env_h1_model,
    partial_chain_three_levels_h2_model,
    partial_hidden_output_h1_model,
)

_RESULTS_CACHE: dict | None = None


def _results() -> dict:
    global _RESULTS_CACHE
    if _RESULTS_CACHE is None:
        _RESULTS_CACHE = build_results()
    return _RESULTS_CACHE


def test_partial_observation_scan_inequalities_and_total_observation_equalities():
    scan = partial_observation_scan()
    assert scan["all_inequalities_hold"]
    assert scan["all_total_observation_equalities_hold"]
    assert scan["total_checks"] == 2352 + 5376 + 10584 == 18312
    assert scan["total_observation_equality_checks"] == 2592
    assert scan["total_observation_equality_failure_count"] == 0
    assert scan["strict_witness_counts"]["messages_lt_Carb"] == 0
    assert scan["strict_witness_counts"]["Carb_lt_literal"] == 3564
    families = {item["name"]: item for item in scan["families"]}
    assert families["family_a"]["machine_count"] == 48
    assert families["family_b"]["machine_count"] == 768
    assert families["family_c"]["machine_count"] == 216
    for item in scan["families"]:
        assert item["violation_count"] == 0


def test_partial_hidden_output_h1_witness():
    machine, schedule = partial_hidden_output_h1_model()
    literal = backward_literal_profile(machine, schedule, 1)
    one_way = one_way_profile(machine, schedule, 1)
    arb = exact_arbitrary_replacement(machine, schedule, 1)
    assert literal["class_counts"] == [2, 1]
    assert literal["bits"] == 1
    assert one_way["max_messages"] == 1
    assert one_way["persistent_bits"] == 0
    assert arb["best_profile"] == [1, 1]
    assert arb["persistent_bits"] == 0
    assert arb["completion_obdd"]["class_counts"] == [1, 1]
    assert arb["completion_obdd"]["bits"] == 0
    assert arb["verification"]["ok"]
    assert arb["verification"]["words_checked"] == 2

    report = _results()["partial_observation"]["witness_P_W1"]
    assert report["literal_quotient"]["bits"] == 1
    assert report["one_way_messages"]["bits"] == 0
    assert report["arbitrary_replacement"]["persistent_bits"] == 0
    assert report["streaming_completion_memory_bits"] == 0
    assert report["completion_obdd_bits"] == 0
    assert report["literal_partial_obdd_bits"] == 1
    assert report["total_observation_comparison"]["chain_equal"] is True
    sensitivity = {
        tuple(row["S0"]): (row["literal_bits"], row["one_way_bits"], row["C_arb_bits"])
        for row in report["initial_set_sensitivity"]
    }
    assert sensitivity[(0,)] == (0, 0, 0)
    assert sensitivity[(1,)] == (0, 0, 0)
    assert sensitivity[(0, 1)] == (1, 0, 0)


def test_partial_chain_three_levels_h2_witness():
    machine, schedule = partial_chain_three_levels_h2_model()
    literal = backward_literal_profile(machine, schedule, 2)
    one_way = one_way_profile(machine, schedule, 2)
    arb = exact_arbitrary_replacement(machine, schedule, 2)
    assert literal["class_counts"] == [3, 6, 1]
    assert literal["bits"] == 3
    assert [item["compatibility_messages"] for item in one_way["per_layer"]] == [2, 2, 1]
    assert one_way["persistent_bits"] == 1
    assert arb["best_profile"] == [2, 3, 1]
    assert arb["persistent_bits"] == 2
    assert arb["min_max"] == 3
    assert arb["completion_obdd"]["class_counts"] == [2, 3, 1]
    assert arb["completion_obdd"]["bits"] == 2
    assert arb["verification"]["ok"]
    assert arb["verification"]["words_checked"] == 4 * (3 ** 2)
    assert arb["candidates_checked"] == 15

    report = _results()["partial_observation"]["witness_P_W2"]
    assert report["literal_quotient"]["direct_matches_backward"]
    assert report["strict_chain_bits"]["strict_ordering"] is True
    assert report["strict_chain_bits"]["one_way_messages"] == 1
    assert report["strict_chain_bits"]["arbitrary_replacement"] == 2
    assert report["strict_chain_bits"]["literal_quotient"] == 3
    assert report["layer1_incompatible_pairs"] == [
        ["a1", "b1"],
        ["a2", "b2"],
        ["a3", "b3"],
    ]
    assert report["streaming_completion_memory_bits"] == 2
    assert report["completion_obdd_bits"] == 2
    assert report["literal_partial_obdd_bits"] == 3
    sensitivity = {
        tuple(row["S0"]): (
            row["literal_bits"],
            row["one_way_bits"],
            row["C_arb_bits"],
            row["C_arb_profile"],
        )
        for row in report["initial_set_sensitivity"]
    }
    assert len(sensitivity) == 15
    assert sensitivity[("p1", "p2", "q1", "q2")] == (3, 1, 2, [2, 3, 1])
    assert sensitivity[("p1", "p2")] == (3, 1, 1, [2, 2, 1])
    assert sensitivity[("p1",)] == (2, 0, 0, [1, 1, 1])
    assert sensitivity[("q1",)] == (0, 0, 0, [1, 1, 1])


def test_feedback_full_observation_coupled_equals_prescribed():
    full = feedback_full_observation_equivalence_scan(max_states=2)
    assert full["all_equal"] is True
    assert full["mismatch_count"] == 0
    assert full["region_count"] == 16
    assert full["environment_count"] == 16
    assert full["region_environment_pairs_checked"] == 256
    assert full["replacements_checked"] == 78848
    from_results = _results()["output_feedback"]["full_observation_equivalence_scan"]
    assert from_results["all_equal"] is True
    assert from_results["replacements_checked"] == 78848


def test_feedback_partial_hidden_step0_witness_and_initial_sets():
    machine, env, schedule = feedback_partial_hidden_step0_model()
    feedback = feedback_residual_report(machine, env, schedule, 2)
    assert feedback["reachable_pair_counts"] == [2, 2, 2]
    assert [layer["literal_distinct_functions"] for layer in feedback["per_layer"]] == [2, 2, 1]
    assert feedback["literal_bits"] == 1
    assert [layer["compatibility_messages"] for layer in feedback["per_layer"]] == [1, 1, 1]
    assert feedback["one_way_bits"] == 0

    prescribed1 = search_feedback_replacement(
        machine, env, schedule, 2, "prescribed", max_states=1
    )
    assert prescribed1["best_profile"] == [1, 1, 1]
    assert prescribed1["persistent_bits"] == 0
    assert prescribed1["valid_candidates"] > 0
    coupled1 = search_feedback_replacement(
        machine, env, schedule, 2, "coupled", max_states=1
    )
    assert coupled1["best_profile"] is None
    assert coupled1["valid_candidates"] == 0
    assert coupled1["candidates_checked"] == 16
    coupled2 = search_feedback_replacement(
        machine, env, schedule, 2, "coupled", max_states=2
    )
    assert coupled2["best_profile"] == [2, 1, 1]
    assert coupled2["persistent_bits"] == 1
    assert coupled2["valid_candidates"] > 0

    canonical = feedback_partial_hidden_step0_canonical_replacement()
    for q0_subset in ((0,), (1,), (0, 1)):
        variant_env = FeedbackEnvironment(
            name=f"E_Q{q0_subset}",
            states=env.states,
            emit=env.emit,
            update=env.update,
            initial=q0_subset,
        )
        check = verify_feedback_replacement(
            machine, variant_env, schedule, 2, canonical, "coupled"
        )
        assert check["ok"]
        assert check["reachable_state_counts"] == [2, 1, 1]

    report = _results()["output_feedback"]["witness_FB_W1"]
    assert report["open_loop_reference"]["C_arb_bits"] == 1
    assert report["open_loop_reference"]["literal_bits"] == 1
    assert report["open_loop_reference"]["one_way_bits"] == 1
    strict = report["strict_feedback_separations"]
    assert strict["feedback_literal_bits"] == 1
    assert strict["feedback_one_way_bits"] == 0
    assert strict["prescribed_C_arb_bits"] == 0
    assert strict["coupled_C_arb_bits"] == 1
    assert strict["one_way_prescribed_below_coupled_C_arb"]
    assert strict["prescribed_C_arb_below_coupled_C_arb"]

    sensitivity = {
        (tuple(row["S0"]), tuple(row["Q0"])): row
        for row in report["initial_set_sensitivity"]
    }
    assert sensitivity[((0, 1), (0,))]["coupled_zero_bit_replacement_exists"] is False
    assert sensitivity[((0, 1), (0,))]["coupled_bits_exact"] == 1
    assert sensitivity[((0, 1), (0, 1))]["feedback_literal_bits"] == 2
    assert sensitivity[((0, 1), (0, 1))]["coupled_bits_exact"] == 1
    assert sensitivity[((0,), (0,))]["coupled_bits_exact"] == 0
    assert sensitivity[((1,), (0, 1))]["coupled_bits_exact"] == 0

    schedules = {row["schedule"]: row for row in report["observation_schedule_sensitivity"]}
    assert schedules["DC_then_identity"]["coupled_C_arb_bits"] == 1
    assert schedules["DC_then_identity"]["prescribed_C_arb_bits"] == 0
    assert schedules["identity_both"]["coupled_C_arb_bits"] == 1
    assert schedules["identity_both"]["prescribed_C_arb_bits"] == 1
    assert schedules["identity_both"]["full_observation_equivalence_holds"] is True
    assert schedules["DC_both"]["coupled_C_arb_bits"] == 0
    assert schedules["identity_then_DC"]["coupled_C_arb_bits"] == 1


def test_feedback_restriction_witness():
    machine, env, schedule = feedback_restriction_h2_model()
    open_literal = backward_literal_profile(machine, schedule, 2)
    open_one_way = one_way_profile(machine, schedule, 2)
    open_arb = exact_arbitrary_replacement(machine, schedule, 2)
    assert open_literal["class_counts"] == [2, 2, 1]
    assert open_literal["bits"] == 1
    assert open_one_way["persistent_bits"] == 1
    assert open_arb["best_profile"] == [2, 2, 1]
    assert open_arb["persistent_bits"] == 1

    feedback = feedback_residual_report(machine, env, schedule, 2)
    assert feedback["reachable_pair_counts"] == [2, 2, 2]
    assert [layer["literal_distinct_functions"] for layer in feedback["per_layer"]] == [1, 1, 1]
    assert feedback["literal_bits"] == 0
    assert feedback["one_way_bits"] == 0
    coupled1 = search_feedback_replacement(
        machine, env, schedule, 2, "coupled", max_states=1
    )
    prescribed1 = search_feedback_replacement(
        machine, env, schedule, 2, "prescribed", max_states=1
    )
    assert coupled1["best_profile"] == [1, 1, 1]
    assert coupled1["persistent_bits"] == 0
    assert coupled1["verification"]["ok"]
    assert prescribed1["persistent_bits"] == 0

    report = _results()["output_feedback"]["witness_FB_W2"]
    strict = report["strict_feedback_restriction"]
    assert strict["open_loop_chain_bits"] == 1
    assert strict["feedback_chain_bits"] == 0
    assert strict["feedback_C_arb_bits"] == 0
    assert strict["feedback_strictly_below_open_loop"]
    assert strict["full_observation_coupled_equals_prescribed"]
    sensitivity = {tuple(row["S0"]): row for row in report["initial_set_sensitivity"]}
    assert sensitivity[(0, 1)]["open_loop_C_arb_bits"] == 1
    assert sensitivity[(0, 1)]["coupled_bits_for_max1"] == 0
    assert sensitivity[(0,)]["open_loop_C_arb_bits"] == 0


def test_feedback_single_region_two_environment_witness():
    machine, env, schedule = feedback_single_region_two_env_h1_model()
    open_literal = backward_literal_profile(machine, schedule, 1)
    assert open_literal["class_counts"] == [1, 1]
    assert open_literal["bits"] == 0
    feedback = feedback_residual_report(machine, env, schedule, 1)
    assert feedback["reachable_pair_counts"] == [2, 2]
    assert [layer["literal_distinct_functions"] for layer in feedback["per_layer"]] == [2, 1]
    assert feedback["literal_bits"] == 1
    assert [layer["compatibility_messages"] for layer in feedback["per_layer"]] == [1, 1]
    assert feedback["one_way_bits"] == 0
    coupled1 = search_feedback_replacement(
        machine, env, schedule, 1, "coupled", max_states=1
    )
    assert coupled1["best_profile"] == [1, 1]
    assert coupled1["persistent_bits"] == 0
    assert coupled1["verification"]["ok"]

    report = _results()["output_feedback"]["witness_FB_W3"]
    strict = report["strict_feedback_residual_separation"]
    assert strict["open_loop_literal_bits"] == 0
    assert strict["open_loop_C_arb_bits"] == 0
    assert strict["feedback_literal_bits"] == 1
    assert strict["feedback_one_way_bits"] == 0
    assert strict["coupled_C_arb_bits"] == 0
    assert strict["feedback_literal_above_coupled"]
    assert strict["feedback_literal_above_open_loop"]
    sensitivity = {tuple(row["Q0"]): row for row in report["initial_set_sensitivity"]}
    assert sensitivity[(0, 1)]["feedback_literal_bits"] == 1
    assert sensitivity[(0, 1)]["coupled_bits_for_max1"] == 0
    assert sensitivity[(0,)]["feedback_literal_bits"] == 0


def test_results_manifest_and_reproducible_build():
    lane_dir = ROOT / "experiments" / "round6_feedback_bounds"
    results_path = lane_dir / "results.json"
    manifest_path = lane_dir / "manifest.json"
    text = results_path.read_text()
    manifest = json.loads(manifest_path.read_text())
    assert manifest["results_sha256"] == hashlib.sha256(text.encode("utf-8")).hexdigest()
    built_text = json.dumps(jsonable(_results()), indent=2, sort_keys=True) + "\n"
    assert built_text == text
    assert json.loads(text)["lane"] == "round6-lane2-feedback-bounds"
    source_hashes = {
        name: hashlib.sha256((lane_dir / name).read_bytes()).hexdigest()
        for name in ("core.py", "witnesses.py", "run_all.py")
    }
    assert manifest["source_sha256"] == source_hashes
