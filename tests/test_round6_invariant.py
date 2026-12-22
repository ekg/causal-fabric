"""Exact tests for Round 6 lane 1: time-invariant vs free-clock replacement."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.contextual_theory.model import MealyMachine, ceil_log2, layered_residual_realization
from experiments.r5b_lower_bounds.core import contextual_profile
from experiments.round6_invariant.core import (
    brute_force_min_stationary_states,
    check_max_layer_congruence,
    independent_residual_row_check,
    layered_profile,
    minimum_stationary_states,
    reachable_layers,
    scan_three_state_one_input,
    scan_two_state_machines,
    verify_stationary_replacement,
)
from experiments.round6_invariant.witnesses import (
    bit_equal_state_gap_witness,
    branch_hidden_phase,
    chain_family,
    product_phase_family,
    single_input_three_state_witness,
    split_residual_q_achieved,
    toggle_two_phase,
    witness_report,
)

LANE_DIR = ROOT / "experiments" / "round6_invariant"


def _one_state_constant(output_symbol=0):
    return MealyMachine(
        name="one_state",
        states=(0,),
        inputs=(0,),
        outputs=(0, 1),
        transition={(0, 0): 0},
        output={(0, 0): output_symbol},
        initial=(0,),
    )


def test_layered_profile_matches_round3_and_round5_profiles():
    cases = [
        (toggle_two_phase(), 2),
        (toggle_two_phase(), 3),
        (branch_hidden_phase(), 2),
        (single_input_three_state_witness(), 2),
        (split_residual_q_achieved(), 3),
        (chain_family(4), 4),
        (product_phase_family(2, 2), 2),
        (_one_state_constant(0), 2),
    ]
    for machine, horizon in cases:
        profile = layered_profile(machine, horizon)
        assert profile["transitions_well_defined"]
        assert profile["class_counts"] == independent_residual_row_check(machine, horizon)
        round5 = contextual_profile(machine, horizon)
        assert profile["class_counts"] == round5["class_counts"]
        assert profile["persistent_bits"] == round5["persistent_bits"]
        _, layer_classes, _ = layered_residual_realization(machine, horizon)
        counts_round3 = [len(layer_classes[t]) for t in range(horizon + 1)]
        assert profile["class_counts"] == counts_round3


def test_bounds_and_stationary_solver_witness_construction():
    cases = [
        (toggle_two_phase(), 2),
        (branch_hidden_phase(), 2),
        (branch_hidden_phase(), 3),
        (single_input_three_state_witness(), 2),
        (split_residual_q_achieved(), 3),
        (bit_equal_state_gap_witness(), 2),
        (chain_family(5), 5),
        (product_phase_family(2, 2), 2),
        (product_phase_family(2, 3), 2),
    ]
    for machine, horizon in cases:
        report = minimum_stationary_states(machine, horizon, return_witness=True)
        q = report["max_classes"]
        n = report["min_stationary_states"]
        assert report["bounds_ok"]
        assert q <= n <= report["layered_nonterminal_nodes"]
        assert n <= horizon * q
        assert n <= report["source_reachable_states"]
        assert report["congruence_ok"]
        assert report["verification"]["valid"]
        assert report["verification"]["reachable_state_count"] == n
        # The source machine itself is always a valid time-invariant replacement.
        identity_map = {s: s for s in machine.initial}
        source_check = verify_stationary_replacement(machine, machine, identity_map, horizon)
        assert source_check["valid"]
        assert n <= source_check["reachable_state_count"]
        layers = reachable_layers(machine, horizon)
        assert source_check["reachable_state_count"] == len(set().union(*map(set, layers)))


def test_minimal_bit_gap_zero_to_one_and_minimality():
    machine = toggle_two_phase()
    report_t1 = minimum_stationary_states(machine, 1)
    assert report_t1["class_counts"] == [1, 1]
    assert report_t1["min_stationary_states"] == report_t1["max_classes"] == 1
    assert report_t1["bit_gap"] == 0

    report = minimum_stationary_states(machine, 2, return_witness=True)
    assert report["class_counts"] == [1, 1, 1]
    assert report["max_classes"] == 1
    assert report["free_bits"] == 0
    assert report["min_stationary_states"] == 2
    assert report["stationary_bits"] == 1
    assert report["bit_gap"] == 1
    assert report["state_gap"] == 1
    assert report["layered_nonterminal_nodes"] == 2
    assert report["verification"]["valid"]
    assert check_max_layer_congruence(machine, 2)["achievable"] is False

    # No one-state valid stationary replacement.
    bf = brute_force_min_stationary_states(machine, 2, max_states=1)
    assert bf["min_states"] is None
    # One-state sources never separate (constant output vector every layer).
    one = minimum_stationary_states(_one_state_constant(0), 3)
    assert one["bit_gap"] == 0 and one["state_gap"] == 0

    strict = minimum_stationary_states(machine, 3, return_witness=True)
    assert strict["max_classes"] == 1
    assert strict["min_stationary_states"] == 2
    assert strict["layered_nonterminal_nodes"] == 3
    # Strict sandwich q < N_T < total layered residual nodes.
    assert 1 < strict["min_stationary_states"] < strict["layered_nonterminal_nodes"]


def test_minimal_bit_gap_one_to_two_and_minimality():
    for machine in (branch_hidden_phase(), single_input_three_state_witness()):
        report = minimum_stationary_states(machine, 2, return_witness=True)
        assert report["max_classes"] == 2
        assert report["free_bits"] == 1
        assert report["min_stationary_states"] == 3
        assert report["stationary_bits"] == 2
        assert report["bit_gap"] == 1
        assert report["state_gap"] == 1
        assert report["verification"]["valid"]
        assert check_max_layer_congruence(machine, 2)["achievable"] is False
        bf = brute_force_min_stationary_states(machine, 2, max_states=2)
        assert bf["min_states"] is None

    branch = branch_hidden_phase()
    strict = minimum_stationary_states(branch, 3, return_witness=True)
    assert strict["class_counts"] == [1, 2, 2, 1]
    assert strict["max_classes"] == 2
    assert strict["min_stationary_states"] == 3
    assert strict["layered_nonterminal_nodes"] == 5
    assert 2 < strict["min_stationary_states"] < strict["layered_nonterminal_nodes"]
    assert check_max_layer_congruence(branch, 3)["achievable"] is False


def test_state_optimality_versus_bit_optimality():
    split = split_residual_q_achieved()
    report = minimum_stationary_states(split, 3, return_witness=True)
    assert report["class_counts"] == [3, 3, 2, 1]
    assert report["max_classes"] == 3
    assert report["min_stationary_states"] == 3
    assert report["state_gap"] == 0 and report["bit_gap"] == 0
    assert report["verification"]["valid"]
    assert check_max_layer_congruence(split, 3)["achievable"] is True

    # Same layer-2 residual class (states 0 and 1, both depth-1 output 0)
    # is split across two stationary blocks in the q-block partition.
    profile = layered_profile(split, 3)
    assert profile["class_of"][2][0] == profile["class_of"][2][1]
    colors = {
        (t, s): report["partition"][i]
        for i, (t, s) in enumerate(report["vertices"])
    }
    assert colors[(2, 0)] != colors[(2, 1)]

    equal_bits = bit_equal_state_gap_witness()
    eb = minimum_stationary_states(equal_bits, 2, return_witness=True)
    assert eb["class_counts"] == [3, 2, 1]
    assert eb["max_classes"] == 3
    assert eb["min_stationary_states"] == 4
    assert eb["free_bits"] == eb["stationary_bits"] == 2
    assert eb["state_gap"] == 1 and eb["bit_gap"] == 0
    assert ceil_log2(4) == ceil_log2(3)
    assert check_max_layer_congruence(equal_bits, 2)["achievable"] is False
    assert brute_force_min_stationary_states(equal_bits, 2, max_states=3)["min_states"] is None


def test_chain_and_product_families_tight_bounds():
    for T in (1, 2, 3, 4, 5, 8, 9, 16):
        machine = chain_family(T)
        report = minimum_stationary_states(machine, T)
        assert report["class_counts"] == [1] * (T + 1)
        assert report["max_classes"] == 1 and report["free_bits"] == 0
        assert report["min_stationary_states"] == T
        assert report["layered_nonterminal_nodes"] == T
        assert report["stationary_bits"] == ceil_log2(T)
        assert report["bit_gap"] == ceil_log2(T)
        assert report["source_reachable_states"] == T

    for T, q in ((2, 2), (2, 3), (3, 2)):
        machine = product_phase_family(T, q)
        report = minimum_stationary_states(machine, T)
        assert report["class_counts"] == [q] * T + [1]
        assert report["max_classes"] == q
        assert report["free_bits"] == ceil_log2(q)
        assert report["min_stationary_states"] == T * q
        assert report["layered_nonterminal_nodes"] == T * q
        assert report["stationary_bits"] == ceil_log2(T * q)
        assert report["bit_gap"] == ceil_log2(T * q) - ceil_log2(q)
        assert report["source_reachable_states"] == T * q


def test_t1_no_gap_exhaustive():
    scan = scan_two_state_machines(1)
    assert scan["machines"] == 768
    assert all(v == 0 for v in scan["violations"].values())
    assert scan["max_bit_gap"] == 0
    assert scan["max_state_gap"] == 0
    assert scan["mapping_checked"] == 768 and scan["mapping_skipped"] == 0
    for key in scan["distribution_q_N_bits"]:
        q = int(key.split(",")[0].split("=")[1])
        n = int(key.split(",")[1].split("=")[1])
        assert q == n


def test_exhaustive_two_state_scans():
    for horizon, expected in (
        (2, {"q=1,N=1,b_free=0,b_stat=0": 288, "q=1,N=2,b_free=0,b_stat=1": 96, "q=2,N=2,b_free=1,b_stat=1": 384}),
        (3, {"q=1,N=1,b_free=0,b_stat=0": 288, "q=1,N=2,b_free=0,b_stat=1": 48, "q=2,N=2,b_free=1,b_stat=1": 432}),
    ):
        scan = scan_two_state_machines(horizon)
        assert scan["machines"] == 768
        assert scan["violations"] == {
            "lower": 0,
            "upper": 0,
            "layered_total": 0,
            "source_upper": 0,
            "congruence": 0,
            "mapping_criterion": 0,
            "brute_force": 0,
            "profile_row_mismatch": 0,
        }
        assert scan["mapping_checked"] == 768 and scan["mapping_skipped"] == 0
        assert scan["distribution_q_N_bits"] == expected
        assert scan["max_bit_gap"] == 1
        assert scan["max_state_gap"] == 1


def test_exhaustive_three_state_one_input_scan():
    scan = scan_three_state_one_input(2)
    assert scan["machines"] == 1512
    assert scan["violations"] == {
        "lower": 0,
        "upper": 0,
        "layered_total": 0,
        "source_upper": 0,
        "congruence": 0,
        "brute_force": 0,
        "profile_row_mismatch": 0,
    }
    assert scan["distribution_q_N_bits"] == {
        "q=1,N=1,b_free=0,b_stat=0": 720,
        "q=1,N=2,b_free=0,b_stat=1": 234,
        "q=2,N=2,b_free=1,b_stat=1": 414,
        "q=2,N=3,b_free=1,b_stat=2": 72,
        "q=3,N=3,b_free=2,b_stat=2": 72,
    }
    assert scan["max_bit_gap"] == 1 and scan["max_state_gap"] == 1


def test_committed_results_and_manifest_checks():
    results = json.loads((LANE_DIR / "results.json").read_text())
    manifest = json.loads((LANE_DIR / "manifest.json").read_text())
    digest = hashlib.sha256((LANE_DIR / "results.json").read_bytes()).hexdigest()
    assert manifest["results_sha256"] == digest
    for name, expected in manifest["source_sha256"].items():
        actual = hashlib.sha256((LANE_DIR / name).read_bytes()).hexdigest()
        assert actual == expected
    assert results["checks"]["all_scan_bounds_and_profile_checks_passed"] is True
    assert results["checks"]["mapping_criterion_matches_solver_on_two_state_scans"] is True
    assert results["checks"]["brute_force_matches_solver_on_small_scans"] is True
    assert results["checks"]["witnesses_match_expected_N"] is True
    assert results["checks"]["witness_bounds_and_congruence_ok"] is True
    assert results["checks"]["witnesses_valid"] is True
    assert results["checks"]["witness_brute_force_ok"] is True
    assert results["checks"]["witness_mapping_matches_solver"] is True
    scan = results["scans"]["three_state_2in_2out_S0_singleton"]["T2"]
    assert scan["machines"] == 46656
    assert all(v == 0 for v in scan["violations"].values())
    assert scan["distribution_q_N_bits"]["q=2,N=3,b_free=1,b_stat=2"] == 3888


def test_witness_report_all_checks():
    report = witness_report()
    for case in report["cases"]:
        assert case["matches_expected_N"]
        assert case["bounds_ok"] and case["congruence_ok"]
        assert case["verification"]["valid"]
        assert case["mapping_criterion"]["achievable"] == (case["N"] == case["q"])
        if "brute_force" in case:
            assert case["brute_force"]["verified"]
