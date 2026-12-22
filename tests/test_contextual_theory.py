"""Exact tests for lane 1: finite-state contextual transducer theory."""

from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pytest

from experiments.contextual_theory.checker import run_checks
from experiments.contextual_theory.fixtures import (
    canonical_environment,
    canonical_region,
    cross_profile_environment,
    cross_profile_region,
    empty_environment,
    feedback_parity_region,
    fixture_to_dict,
    fixed_input_observe_environment,
    full_environment,
    load_fixture_json,
    non_subspace_input_affine,
    nonlinear_observation_affine,
    nonlinear_observation_environment,
    offload_affine,
    offload_region,
    parity_feedback_environment,
    restricted_affine_context_example,
    toggle_environment,
)
from experiments.contextual_theory.linear import (
    AffineMachine,
    linear_context_states_equivalence,
)
from experiments.contextual_theory.model import (
    MealyMachine,
    check_layered_equivalence,
    check_layered_replacement_in_environment,
    check_stationary_replacement,
    contextual_profile_classes,
    couple,
    enumerate_mealy_quotients,
    find_environment_refinement,
    find_one_state_replacements,
    layered_cost,
    layered_from_stationary_replacement,
    layered_replacement_coupled_counts,
    layered_residual_realization,
    minimal_quotient_cost,
    minimize_mealy,
    paired_environment_lower_bound,
    product_environment,
    product_region,
    replacement_coupled_state_counts,
    replacement_from_singleton_state_quotient,
    verify_layered_minimality_certificate,
)


@pytest.fixture(scope="module")
def results():
    return run_checks()


def test_canonical_fixture_json_round_trip_and_tables():
    R = canonical_region()
    E = canonical_environment()
    path = ROOT / "experiments" / "contextual_theory" / "fixture.json"
    R2, E2 = load_fixture_json(path)
    assert fixture_to_dict(R, E) == fixture_to_dict(R2, E2)
    assert R.states == (0, 1, 2, 3)
    assert R.inputs == (0, 1)
    assert R.outputs == (0, 1, 2, 3)
    assert E.states == (0,)
    assert E.initial == (0,)
    ordinary = minimize_mealy(R)
    assert (ordinary.state_count, ordinary.bits) == (4, 2)


def test_empty_context_cost_zero_and_full_context_recovers_ordinary_min():
    R = canonical_region()
    A, B = R.inputs, R.outputs
    ordinary = minimize_mealy(R)

    # Empty context observing nothing: 1-state replacement exists, profile is 0 bits.
    E_empty = empty_environment(A, B, 1)
    one = find_one_state_replacements(R, E_empty, horizon=None)
    assert one["exact_zero_bits"]
    assert one["checked"] == len(B) ** len(A)
    profile = contextual_profile_classes(R, E_empty, None)
    assert profile["state_classes"] == 1 and profile["bits"] == 0
    # The canonical full-interface quotient still has 4 reachable states here.
    assert minimal_quotient_cost(R, E_empty, None)["min_bits"] == 2

    # Fully distinguishing context recovers ordinary Mealy minimization exactly.
    E_full = full_environment(A, B)
    one_full = find_one_state_replacements(R, E_full, horizon=None)
    assert not one_full["exact_zero_bits"]
    full_profile = contextual_profile_classes(R, E_full, None)
    assert (full_profile["state_classes"], full_profile["bits"]) == (4, 2)
    assert full_profile["bits"] == ordinary.bits
    product = couple(R, E_full)
    assert minimize_mealy(product, restrict_reachable=True).state_count == ordinary.state_count
    paired = paired_environment_lower_bound(R, E_full, None)
    assert (paired["max_classes"], paired["lower_bound_bits"]) == (4, 2)
    rep, im = replacement_from_singleton_state_quotient(R, E_full)
    ok, cex = check_stationary_replacement(R, E_full, rep, im, horizon=None)
    assert ok, cex
    counts = replacement_coupled_state_counts(R, E_full, rep, im)
    assert counts["persistent_bits"] == ordinary.bits == 2


def test_canonical_parity_context_strictly_below_min_and_quotient():
    R = canonical_region()
    E = canonical_environment()
    R_aff = AffineMachine(
        "R_canonical_affine", 2, 1, 2,
        ((0, 1), (1, 0)), ((1,), (0,)), (0, 0),
        ((1, 0), (0, 1)), ((0,), (0,)), (0, 0), initial=(0,),
    )
    profile = contextual_profile_classes(R, E, None)
    assert profile["state_classes"] == 2
    assert profile["bits"] == 1
    assert {frozenset(c) for c in profile["classes"]} == {frozenset({0, 3}), frozenset({1, 2})}

    paired = paired_environment_lower_bound(R, E, None)
    assert (paired["max_classes"], paired["lower_bound_bits"]) == (2, 1)

    # Explicit valid arbitrary replacement, which is not a quotient of R.
    rep, im = replacement_from_singleton_state_quotient(R, E)
    ok, cex = check_stationary_replacement(R, E, rep, im, horizon=None)
    assert ok, cex
    assert rep.states == (0, 1)
    counts = replacement_coupled_state_counts(R, E, rep, im)
    assert counts["replacement_states_reachable"] == 2
    assert counts["persistent_bits"] == 1

    # Every Mealy homomorphic quotient of R has 4 states reachable in E.
    quot = minimal_quotient_cost(R, E, None)
    assert quot["quotient_count"] == 1
    assert quot["min_reachable_states"] == 4
    assert quot["min_bits"] == 2
    assert find_one_state_replacements(R, E, None)["exact_zero_bits"] is False

    # Exact linear bridge for this particular linear observation: parity = row [1,1].
    lin = linear_context_states_equivalence(R_aff, None, ((1, 1),))
    assert lin["exact_class_count"] == 2
    assert lin["exact_bits"] == 1
    assert lin["linear_rank"] == 1
    assert lin["linear_predicted_bits"] == 1
    assert lin["classes"] == (frozenset({0, 3}), frozenset({1, 2}))

    # Context dependence: the same replacement fails under full observation.
    full = full_environment(R.inputs, R.outputs)
    ok_full, cex_full = check_stationary_replacement(R, full, rep, im, horizon=None)
    assert not ok_full
    assert cex_full is not None


def test_finite_horizon_product_residual_minimality_and_lower_bounds():
    R = canonical_region()
    E = canonical_environment()
    product = couple(R, E)
    rep, im = replacement_from_singleton_state_quotient(R, E)
    for T in (1, 2, 3):
        layered, layer_classes, initial_map = layered_residual_realization(product, T)
        ok, cex = check_layered_equivalence(product, layered, initial_map, T)
        assert ok, cex
        cert = verify_layered_minimality_certificate(product, layered, layer_classes, T)
        counts = [len(layer_classes[t]) for t in range(T + 1)]
        assert cert["layer_class_counts"] == counts
        assert layered_cost(layered, initial_map)["persistent_bits"] == (
            0 if max(counts) <= 1 else (max(counts) - 1).bit_length()
        )
        # Every residual-class pair has a verified distinguishing suffix.
        for sep in cert["separators"]:
            assert sep["output_a"] != sep["output_b"]
            assert 1 <= len(sep["word"]) <= T - sep["layer"]

        # A stationary 2-state replacement gives the matching layered upper bound.
        lrep = layered_from_stationary_replacement(R, rep, T)
        ok_rep, cex_rep = check_layered_replacement_in_environment(R, E, lrep, im, T)
        assert ok_rep, cex_rep
        rep_counts = layered_replacement_coupled_counts(R, E, lrep, im)
        assert rep_counts["persistent_bits"] == ceil_log2_for_test(max(counts))

        # Paired lower bound matches for the 1-state environment.
        paired = paired_environment_lower_bound(R, E, T)
        assert paired["lower_bound_bits"] == ceil_log2_for_test(max(counts))


def ceil_log2_for_test(n: int) -> int:
    return 0 if n <= 1 else (n - 1).bit_length()


def test_finite_horizon_full_context_recovers_ordinary_truncated_residuals():
    R = canonical_region()
    E = full_environment(R.inputs, R.outputs)
    product = couple(R, E)
    for T in (1, 2, 3):
        layered, layer_classes, initial_map = layered_residual_realization(product, T)
        ok, cex = check_layered_equivalence(product, layered, initial_map, T)
        assert ok, cex
        profile = contextual_profile_classes(R, E, T)
        assert profile["layer_class_counts"] == [len(layer_classes[t]) for t in range(T + 1)]
        assert profile["bits"] == ceil_log2_for_test(max(len(layer_classes[t]) for t in range(T + 1)))


def test_cross_profile_state_residuals_overestimate_arbitrary_replacement():
    R = cross_profile_region()
    E = cross_profile_environment()
    one2 = find_one_state_replacements(R, E, horizon=2)
    assert one2["exact_zero_bits"]
    assert one2["valid_output_maps"] == [{0: 0, 1: 0}]
    profile2 = contextual_profile_classes(R, E, 2)
    assert profile2["layer_class_counts"] == [1, 2, 1]
    assert profile2["bits"] == 1
    paired2 = paired_environment_lower_bound(R, E, 2)
    assert paired2["per_layer_max"] == [1, 1, 1]
    assert paired2["lower_bound_bits"] == 0
    product = couple(R, E)
    layered, layer_classes, initial_map = layered_residual_realization(product, 2)
    ok, cex = check_layered_equivalence(product, layered, initial_map, 2)
    assert ok, cex
    assert [len(layer_classes[t]) for t in range(3)] == [1, 1, 1]
    assert layered_cost(layered, initial_map)["persistent_bits"] == 0
    # At horizon 3 the 1-state output 0 replacement no longer matches.
    assert find_one_state_replacements(R, E, horizon=3)["exact_zero_bits"] is False


def test_toggle_environment_offloads_region_state_and_beats_all_linear_baselines():
    R = offload_region()
    aff = offload_affine()
    E = toggle_environment(R.inputs, R.outputs)
    one = find_one_state_replacements(R, E, horizon=None)
    assert one["exact_zero_bits"]
    assert one["valid_output_maps"] == [{0: 1, 1: 1}]
    assert minimize_mealy(R).bits == 1
    assert aff.ordinary_observability_rank() == 1
    assert minimal_quotient_cost(R, E, None)["min_bits"] == 1
    profile = contextual_profile_classes(R, E, None)
    assert profile["state_classes"] == 2 and profile["bits"] == 1
    paired = paired_environment_lower_bound(R, E, None)
    assert paired["lower_bound_bits"] == 0
    assert minimize_mealy(couple(R, E), restrict_reachable=True).state_count == 1

    # The 1-state replacement is only valid in this context, not in full observation.
    one_machine = MealyMachine(
        "one_state", states=(0,), inputs=R.inputs, outputs=R.outputs,
        transition={(0, 0): 0, (0, 1): 0}, output={(0, 0): 1, (0, 1): 1}, initial=(0,),
    )
    assert check_stationary_replacement(R, E, one_machine, {0: 0}, horizon=None)[0]
    full = full_environment(R.inputs, R.outputs)
    assert not check_stationary_replacement(R, full, one_machine, {0: 0}, horizon=None)[0]


def test_feedback_parity_environment_strict_monotonicity():
    R = feedback_parity_region()
    E_empty = empty_environment(R.inputs, R.outputs, 0)
    E_fb = parity_feedback_environment()
    witness = find_environment_refinement(E_empty, E_fb)
    assert witness is not None
    assert witness.input_embedding == {0: 0}

    assert find_one_state_replacements(R, E_empty, horizon=None)["exact_zero_bits"]
    assert not find_one_state_replacements(R, E_fb, horizon=None)["exact_zero_bits"]
    # R itself is a valid 2-state replacement for the feedback environment.
    ok, cex = check_stationary_replacement(R, E_fb, R, {0: 0}, horizon=None)
    assert ok, cex
    assert contextual_profile_classes(R, E_fb, None)["bits"] == 1
    assert paired_environment_lower_bound(R, E_fb, None)["lower_bound_bits"] == 1
    # Free-clock finite horizons collapse because the closed loop is a single trajectory.
    for T in (1, 2, 3):
        assert contextual_profile_classes(R, E_fb, T)["bits"] == 0


def test_environment_refinement_order_and_profile_monotonicity_matrix():
    R = canonical_region()
    A, B = R.inputs, R.outputs
    envs = [
        empty_environment(A, B, 0),
        empty_environment(A, B, 1),
        fixed_input_observe_environment(A, B, 0),
        fixed_input_observe_environment(A, B, 1),
        canonical_environment(),
        full_environment(A, B),
    ]
    matrix = [[find_environment_refinement(e1, e2) is not None for e2 in envs] for e1 in envs]
    # empty0 <= fixed0_observe <= full; empty0 <= parity <= full.
    assert matrix[0][2] and matrix[2][5]
    assert matrix[0][4] and matrix[4][5]
    assert matrix[0][5]
    assert not matrix[5][4]  # full is not simulated by the parity environment
    assert all(matrix[i][i] for i in range(len(envs)))

    for horizon in (1, 2, 3, None):
        bits = [contextual_profile_classes(R, e, horizon)["bits"] for e in envs]
        for i in range(len(envs)):
            for j in range(len(envs)):
                if i != j and matrix[i][j]:
                    assert bits[i] <= bits[j], (envs[i].name, envs[j].name, horizon, bits)


def test_nonlinear_observation_produces_non_power_of_two_context_classes():
    aff = nonlinear_observation_affine()
    R = aff.to_mealy()
    E = nonlinear_observation_environment()
    ordinary = minimize_mealy(R)
    assert ordinary.state_count == 4
    assert aff.ordinary_observability_rank() == 2
    profile = contextual_profile_classes(R, E, None)
    assert profile["state_classes"] == 3
    assert profile["bits"] == 2
    assert {frozenset(c) for c in profile["classes"]} == {
        frozenset({0, 1}), frozenset({2}), frozenset({3})
    }
    assert profile["state_classes"] not in (1, 2, 4)
    paired = paired_environment_lower_bound(R, E, None)
    assert paired["lower_bound_states"] == 3
    rep, im = replacement_from_singleton_state_quotient(R, E)
    ok, cex = check_stationary_replacement(R, E, rep, im, horizon=None)
    assert ok, cex
    assert len(rep.states) == 3
    counts = replacement_coupled_state_counts(R, E, rep, im)
    assert counts["replacement_states_reachable"] == 3
    assert counts["persistent_bits"] == 2
    # No affine/linear dimension formula can predict 3 states from 2 state bits.
    assert (1 << aff.ordinary_observability_rank()) == 4
    assert minimal_quotient_cost(R, E, None)["min_reachable_states"] == 4


def test_linear_context_rank_examples():
    # Canonical parity: exact classes 2 = 2^1.
    aff = AffineMachine(
        "canonical", 2, 1, 2,
        ((0, 1), (1, 0)), ((1,), (0,)), (0, 0),
        ((1, 0), (0, 1)), ((0,), (0,)), (0, 0), initial=(0,),
    )
    parity = linear_context_states_equivalence(aff, None, ((1, 1),))
    assert parity["exact_class_count"] == 2
    assert parity["linear_rank"] == 1
    assert parity["linear_predicted_bits"] == parity["exact_bits"] == 1

    # Non-subspace allowed input reaches 3 states; affine rank predicts 4 states.
    nonsub = linear_context_states_equivalence(non_subspace_input_affine(), [1], None)
    assert nonsub["exact_class_count"] == 3
    assert nonsub["exact_bits"] == 2
    assert nonsub["linear_rank"] == 2
    assert nonsub["linear_predicted_states"] == 4
    assert nonsub["exact_class_count"] != nonsub["linear_predicted_states"]

    # Restricted input: contextual bits 1 while uncontextual observability rank is 2.
    aff_r = restricted_affine_context_example()
    restricted = linear_context_states_equivalence(aff_r, [0], None)
    assert restricted["exact_class_count"] == 2
    assert restricted["exact_bits"] == 1
    assert restricted["linear_rank"] == 1
    assert aff_r.ordinary_observability_rank() == 2


def test_composition_submultiplicativity_exact_product_replacement():
    R1 = canonical_region()
    E1 = canonical_environment()
    R2 = feedback_parity_region()
    E2 = full_environment(R2.inputs, R2.outputs)
    R1p, im1 = replacement_from_singleton_state_quotient(R1, E1)
    R2p = R2
    im2 = {0: 0}
    Rprod = product_region(R1, R2)
    Eprod = product_environment(E1, E2)
    Rrep = product_region(R1p, R2p)
    im = {(s1, s2): (im1[s1], im2[s2]) for s1 in R1.initial for s2 in R2.initial}
    ok, cex = check_stationary_replacement(Rprod, Eprod, Rrep, im, horizon=None)
    assert ok, cex
    counts = replacement_coupled_state_counts(Rprod, Eprod, Rrep, im)
    c1 = contextual_profile_classes(R1, E1, None)
    c2 = contextual_profile_classes(R2, E2, None)
    cp = contextual_profile_classes(Rprod, Eprod, None)
    assert c1["bits"] + c2["bits"] == 2
    assert counts["persistent_bits"] == 2 <= c1["bits"] + c2["bits"]
    assert cp["state_classes"] <= c1["state_classes"] * c2["state_classes"]
    assert paired_environment_lower_bound(Rprod, Eprod, None)["lower_bound_bits"] == 2


def test_distributional_equivalence_is_input_law_dependent_exact_fractions():
    from itertools import product as it_product

    def out(state: int, a: int) -> int:
        if state == 0:
            return 1 if a == 0 else 0
        return 0 if a == 0 else 1

    horizon = 2
    dists = []
    for state in (0, 1):
        dist = {}
        for word in it_product((0, 1), repeat=horizon):
            out_word = tuple(out(state, a) for a in word)
            dist[out_word] = dist.get(out_word, Fraction(0)) + Fraction(1, 2 ** horizon)
        dists.append(dist)
    assert dists[0] == dists[1]  # identical under i.i.d. fair external input
    assert [tuple(out(s, 0) for _ in range(horizon)) for s in (0, 1)] == [(1, 1), (0, 0)]


def test_checker_results_are_complete_and_deterministic(results):
    assert results["schema"] == "contextual_theory_lane1_v1"
    assert results["canonical"]["canonical_parity"]["c_arb_bits_exact"] == 1
    assert results["canonical"]["full"]["c_arb_bits_exact"] == 2
    assert results["counterexamples"]["cross_profile_T2"]["c_arb_bits_exact"] == 0
    assert results["counterexamples"]["toggle_offload"]["c_arb_bits_exact"] == 0
    assert results["counterexamples"]["feedback_strict"]["strict_increase"]
    assert results["counterexamples"]["nonlinear_observation"]["non_power_of_two_classes"]
    assert results["composition"]["product"]["satisfied"]
    assert all(not v for v in results["environments_monotonicity"]["monotonicity_violations"].values())
    # Calling the checker again yields the same deterministic dictionary.
    assert run_checks() == results
