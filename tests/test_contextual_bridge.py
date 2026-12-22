"""Exact tests for lane 9: cross-model bridge and linear-systems characterization.

All assertions are exact GF(2), integer, or rational rank checks.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.contextual_bridge.counterexamples import (
    extra_observation_feedback_counterexample,
    nonlinear_feedback_counterexample,
    nonlinear_output_counterexample,
    nonsubspace_input_counterexample,
    output_feedback_invariance_report,
    rule110_counterexample,
    state_feedback_counterexample,
)
from experiments.contextual_bridge.fixtures import (
    linear_fixture_report,
    nonlinear_fixture_report,
    static_tensor_fixture_report,
    zero_init_fixture_report,
)
from experiments.contextual_bridge.linear_bridge import (
    backward_context_quotient,
    classical_hankel_matrix,
    compare_linear_quotient_and_rank,
    contextual_hankel_matrix,
    contextual_rank_profile,
    full_observability_rows,
    ordinary_observability_rank,
    reachable_restriction_report,
)
from experiments.contextual_bridge.tensor_bridge import (
    bell_state_local_replacement_counterexample,
    contextual_linear_rank,
    delay_chain_static_vs_memory,
    exhaustive_min_replacement_rank,
    graph_tensor_flattening_matrix,
    unconstrained_replacement_lift,
    w_state_cp_rank_report,
)
from experiments.observability.gf2 import rank
from experiments.observability.linear import LINEAR_RULES, ca_matrix

I3 = [1, 2, 4]


# ---------------------------------------------------------------------------
# Fixtures and linear quotient / rank correspondence
# ---------------------------------------------------------------------------

def test_shared_fixtures_reproduce_from_definitions():
    lin = linear_fixture_report()
    zero = zero_init_fixture_report()
    nonlin = nonlinear_fixture_report()
    static = static_tensor_fixture_report()
    assert lin["matches_expected"] and lin["all_ok"]
    assert zero["matches_expected"] and zero["all_ok"]
    assert nonlin["matches_expected"]
    assert static["matches_expected"]
    assert lin["contextual_ranks"] == [2, 2, 1]
    assert lin["class_counts"] == [4, 4, 2]
    assert lin["persistent_bits"] == 2
    assert zero["contextual_ranks"] == [0, 1, 1]
    assert zero["class_counts"] == [1, 2, 2]
    assert static["r"] == 1
    assert static["r_with_W_killing_output1"] == 0


def test_finite_state_quotient_matches_linear_rank_on_small_models():
    cases = [
        # (A, B, C, T, x0_basis, u_basis, w_rows, observed_times)
        ([0b10, 0b01], [0b01], [0b01], 2, None, None, None, None),
        ([0b10, 0b01], [0b01], [0b01], 2, [], None, None, None),
        ([0], [1], [1], 2, [], None, None, None),
        ([1, 2], [1], [1, 2], 1, [2], None, None, (0, 1)),
        ([1, 2], [1], [1, 2], 1, None, [], [1], (0, 1)),
        ([0, 0], [1], [1, 2], 1, [2], None, None, (0, 1)),
        ([0, 1, 2], [], [1, 2, 4], 2, None, [], None, None),
    ]
    for a, b, c, T, x0, ub, w, obs in cases:
        comp = compare_linear_quotient_and_rank(
            a, b, c, T, x0_basis=x0, u_basis=ub, w_rows=w, observed_times=obs
        )
        assert comp["all_ok"], (a, b, c, T)
        assert comp["quotient"]["class_counts"] == [
            1 << layer["contextual_rank"] for layer in comp["profile"]["layers"]
        ]
        assert comp["quotient"]["persistent_bits"] == comp["profile"]["persistent_bits"]
        assert comp["quotient"]["transitions_well_defined"]
        assert comp["affine_coset_partition"]


def test_all_linear_ca_rules_n3_and_n4_match_linear_profile():
    for n, T, rules in [
        (3, 2, LINEAR_RULES),
        (4, 3, (90, 150, 170, 204)),
    ]:
        for rule in rules:
            a_rows = ca_matrix(rule, n)
            comp = compare_linear_quotient_and_rank(
                a_rows, [], [1], T, x0_basis=None, u_basis=[], observed_times=None
            )
            assert comp["all_ok"], (rule, n, T)
            assert comp["quotient"]["class_counts"] == [
                1 << layer["contextual_rank"] for layer in comp["profile"]["layers"]
            ]


def test_contextual_hankel_rank_equals_rank_profile_at_every_cut():
    cases = [
        ([0b10, 0b01], [0b01], [0b01], 2, [], None, None, None),
        ([0], [1], [1], 2, [], None, None, None),
        ([1, 2], [1], [1, 2], 1, [], None, None, (0, 1)),
        ([1, 2], [1], [1, 2], 1, [2], None, None, (0, 1)),
        ([0b10, 0b01], [0b01], [0b01], 2, None, None, None, None),
    ]
    for a, b, c, T, x0, ub, w, obs in cases:
        prof = contextual_rank_profile(
            a, b, c, T, x0_basis=x0, u_basis=ub, w_rows=w, observed_times=obs
        )
        for t in range(T + 1):
            h = contextual_hankel_matrix(
                a, b, c, T, t_cut=t, x0_basis=x0, u_basis=ub, w_rows=w, observed_times=obs
            )
            assert h["rank"] == prof["layers"][t]["contextual_rank"], (a, t)


def test_classical_hankel_block_matrix_matches_kalman_markov_blocks():
    # Zero initial state, scalar input, C=e0, A swap on 2 bits.
    a_rows = [0b10, 0b01]
    b_cols = [0b01]
    c_rows = [0b01]
    T = 2
    h1 = classical_hankel_matrix(
        a_rows, b_cols, c_rows, T, t_cut=1, observed_times=(0, 1, 2)
    )
    # Rows future y1,y2; cols past u1? t_cut=1: s=0 -> input at j=0.
    # y1 = (A x1)_0 + ... with x1 = B u0 = e0; contribution:
    # C B = 1; C A B = C e1 = 0.  So column is [1, 0].
    assert h1["matrix"] == [[1], [0]]
    assert h1["rank"] == 1
    h2 = classical_hankel_matrix(
        a_rows, b_cols, c_rows, T, t_cut=2, observed_times=(0, 1, 2)
    )
    # Rows y2; cols s=0 (j=1 -> CB) and s=1 (j=0 -> CAB): row [1, 0].
    assert h2["matrix"] == [[1, 0]]
    assert h2["rank"] == 1
    prof = contextual_rank_profile(
        a_rows, b_cols, c_rows, T, x0_basis=[], observed_times=(0, 1, 2)
    )
    assert [layer["contextual_rank"] for layer in prof["layers"]] == [0, 1, 1]


def test_ordinary_observability_rank_and_horizon_conditions():
    a170 = ca_matrix(170, 3)
    c0 = [1]
    assert ordinary_observability_rank(a170, c0) == 3
    for T, expected_ranks in [(0, [1]), (1, [2, 1]), (2, [3, 2, 1])]:
        prof = contextual_rank_profile(
            a170, [], c0, T, u_basis=[], observed_times=None
        )
        assert [layer["contextual_rank"] for layer in prof["layers"]] == expected_ranks
        assert rank(full_observability_rows(a170, c0, T)) == expected_ranks[0]
    # At T = n-1 = 2, layer0 rank equals ordinary observability rank; earlier less.
    prof2 = contextual_rank_profile(a170, [], c0, 2, u_basis=[])
    assert prof2["layers"][0]["contextual_rank"] == ordinary_observability_rank(
        a170, c0
    )
    prof1 = contextual_rank_profile(a170, [], c0, 1, u_basis=[])
    assert prof1["layers"][0]["contextual_rank"] < ordinary_observability_rank(
        a170, c0
    )


def test_all_linear_rules_n3_sensor0_horizon2_equal_ordinary_observability():
    for rule in LINEAR_RULES:
        a_rows = ca_matrix(rule, 3)
        obs_rank = ordinary_observability_rank(a_rows, [1])
        prof = contextual_rank_profile(a_rows, [], [1], 2, u_basis=[])
        assert prof["layers"][0]["contextual_rank"] == obs_rank, rule
        comp = compare_linear_quotient_and_rank(a_rows, [], [1], 2, u_basis=[])
        assert comp["all_ok"]


def test_output_quotient_and_empty_environment_sanity_limits():
    identity = [1, 2]
    # Empty W (observe nothing) must give contextual cost 0.
    empty_w = compare_linear_quotient_and_rank(
        identity, [], identity, 1, w_rows=[], observed_times=(0, 1)
    )
    assert [layer["contextual_rank"] for layer in empty_w["profile"]["layers"]] == [0, 0]
    assert empty_w["profile"]["persistent_bits"] == 0
    assert empty_w["quotient"]["class_counts"] == [1, 1]
    assert empty_w["all_ok"]
    # Empty observed time set also observes nothing.
    empty_times = compare_linear_quotient_and_rank(
        identity, [], identity, 1, observed_times=()
    )
    assert empty_times["profile"]["persistent_bits"] == 0
    assert empty_times["quotient"]["class_counts"] == [1, 1]
    # Full state observation at time 0 recovers all 2^n states / ordinary n bits.
    full = compare_linear_quotient_and_rank(
        identity, [], identity, 1, w_rows=[1, 2], observed_times=(0, 1)
    )
    assert full["quotient"]["class_counts"] == [4, 4]
    assert full["profile"]["persistent_bits"] == 2
    assert full["all_ok"]
    # W selecting only y0 kills the x1 direction: rank 2 -> 1.
    kill = compare_linear_quotient_and_rank(
        identity, [], identity, 1, w_rows=[1], observed_times=(0, 1)
    )
    assert [layer["contextual_rank"] for layer in kill["profile"]["layers"]] == [1, 1]
    assert kill["profile"]["persistent_bits"] == 1


def test_fully_distinguishing_environment_recovers_full_state_minimal_machine():
    for rule in (0, 60, 90, 170, 204):
        a_rows = ca_matrix(rule, 3)
        comp = compare_linear_quotient_and_rank(
            a_rows, [], I3, 2, x0_basis=None, u_basis=[], observed_times=(0, 1, 2)
        )
        # y0 = x0 (C=I) at layer 0 observes every state; class count 2^3 = 8.
        assert comp["quotient"]["class_counts"][0] == 8, rule
        assert comp["profile"]["persistent_bits"] == 3, rule
        assert comp["all_ok"]


# ---------------------------------------------------------------------------
# Reachable-state restriction and allowed input subspace U
# ---------------------------------------------------------------------------

def test_reachable_state_restriction_exact_image_inclusion_condition():
    fail = reachable_restriction_report(
        [1, 2], [1], [1, 2], 1, x0_basis=[2], u_basis=None
    )
    assert fail["full_ranks"] == [1, 2]
    assert fail["reachable_only_ranks"] == [0, 1]
    assert fail["full_persistent_bits"] == 2
    assert fail["reachable_only_persistent_bits"] == 1
    assert fail["restriction_preserves_every_layer"] is False

    ok = reachable_restriction_report(
        [1, 2], [1], [1], 1, x0_basis=[2], u_basis=None
    )
    assert ok["full_ranks"] == [0, 1]
    assert ok["reachable_only_ranks"] == [0, 1]
    assert ok["restriction_preserves_every_layer"] is True
    assert ok["full_persistent_bits"] == ok["reachable_only_persistent_bits"] == 1

    # Layerwise can differ while persistent max coincides.
    full_both = reachable_restriction_report(
        [1, 2], [1, 2], [1, 2], 1, x0_basis=None, u_basis=None
    )
    assert full_both["full_ranks"] == [2, 2]
    assert full_both["reachable_only_ranks"] == [0, 2]
    assert full_both["full_persistent_bits"] == full_both[
        "reachable_only_persistent_bits"
    ] == 2
    assert full_both["restriction_preserves_every_layer"] is False


def test_allowed_input_subspace_U_does_not_change_initial_quotient():
    identity = [1, 2]
    full = contextual_rank_profile(
        identity,
        [1],
        identity,
        1,
        x0_basis=[2],
        u_basis=None,
        observed_times=(0, 1),
    )
    zero = contextual_rank_profile(
        identity,
        [1],
        identity,
        1,
        x0_basis=[2],
        u_basis=[],
        observed_times=(0, 1),
    )
    # Layer 0 residual equivalence is determined by W O_T on X0; input terms cancel.
    assert full["layers"][0]["contextual_rank"] == zero["layers"][0]["contextual_rank"] == 1
    # Reachability and hence memory at later layers / Hankel depend on U.
    assert full["persistent_bits"] == 2
    assert zero["persistent_bits"] == 1
    assert full["layers"][1]["reachable_difference_dim"] == 2
    assert zero["layers"][1]["reachable_difference_dim"] == 1
    h_full = contextual_hankel_matrix(
        identity, [1], identity, 1, 1, x0_basis=[], u_basis=None, observed_times=(0, 1)
    )
    h_zero = contextual_hankel_matrix(
        identity, [1], identity, 1, 1, x0_basis=[], u_basis=[], observed_times=(0, 1)
    )
    assert h_full["rank"] == 1
    assert h_zero["rank"] == 0


def test_allowed_input_subspace_U_changes_fixed_zero_initial_memory():
    identity = [1, 2]
    full = compare_linear_quotient_and_rank(
        identity, [1], [1], 1, x0_basis=[], u_basis=None, observed_times=(0, 1)
    )
    zero = compare_linear_quotient_and_rank(
        identity, [1], [1], 1, x0_basis=[], u_basis=[], observed_times=(0, 1)
    )
    assert full["profile"]["persistent_bits"] == 1
    assert zero["profile"]["persistent_bits"] == 0
    assert full["all_ok"] and zero["all_ok"]
    assert full["quotient"]["class_counts"] == [1, 2]
    assert zero["quotient"]["class_counts"] == [1, 1]


# ---------------------------------------------------------------------------
# Nonlinear and feedback counterexamples
# ---------------------------------------------------------------------------

def test_nonlinear_output_partition_is_non_affine_and_not_power_of_two():
    ce = nonlinear_output_counterexample()
    assert ce["class_counts"] == [3, 3]
    assert ce["classes"][0] == [[0, 2], [1], [3]]
    assert ce["persistent_bits"] == 2
    assert ce["not_power_of_two"] is True
    assert ce["affine_coset_partition"] is False
    assert ce["linear_part_rank"] == 1
    assert ce["transitions_well_defined"] is True


def test_rule110_ca_nonlinear_quotient_non_power_of_two():
    ce = rule110_counterexample()
    assert ce["rule"] == 110
    assert ce["reachable_counts"] == [1, 2, 3]
    assert ce["class_counts"] == [1, 2, 3]
    assert ce["max_class_count"] == 3
    assert ce["persistent_bits"] == 2
    assert ce["not_power_of_two"] is True
    assert ce["linear_observability_profile_is_none"] is True


def test_nonsubspace_input_set_breaks_power_of_two_rank_formula():
    ce = nonsubspace_input_counterexample()
    assert ce["allowed_inputs"] == [0, 1, 2]
    assert ce["actual_class_count_layer1"] == 3
    assert ce["expected_if_subspace_span_rank2"] == 4
    assert ce["not_power_of_two"] is True
    assert ce["persistent_bits"] == 2


def test_output_feedback_using_exact_task_observation_preserves_quotient():
    rep = output_feedback_invariance_report()
    assert rep["open_loop_classes_at_layer0"] == 4
    assert rep["policies_checked"] == 19
    assert rep["all_match_open_loop"] is True
    for r in rep["reports"]:
        assert r["num_classes"] == 4
        assert r["matches_open_loop_partition"] is True


def test_state_feedback_can_merge_open_loop_classes():
    rep = state_feedback_counterexample()
    assert rep["open_loop_layer0_classes"] == 4
    assert rep["open_loop_persistent_bits"] == 2
    assert rep["closed_loop_class_count"] == 2
    assert rep["closed_loop_persistent_bits"] == 1
    assert rep["closed_loop_partition_classes"] == [[0, 2], [1, 3]]
    # Closed-loop dynamics (x0,x1) -> (0,x0) has observability rank 1.
    assert rep["closed_loop_rank_profile"][0] == 1
    assert rep["closed_loop_linear_persistent_bits"] == 1
    assert rep["state_feedback_strictly_smaller"] is True


def test_extra_observation_feedback_can_split_open_loop_classes():
    rep = extra_observation_feedback_counterexample()
    assert rep["open_loop_layer0_classes"] == 2
    assert rep["open_loop_persistent_bits"] == 1
    assert rep["closed_loop_class_count"] == 4
    assert rep["closed_loop_persistent_bits"] == 2
    assert rep["closed_loop_classes"] == [[0], [1], [2], [3]]
    assert rep["closed_loop_strictly_larger"] is True


def test_nonlinear_feedback_yields_non_affine_three_class_partition():
    rep = nonlinear_feedback_counterexample()
    assert rep["num_classes"] == 3
    assert rep["class_counts"] == [2, 1, 1]
    assert rep["closed_loop_classes"] == [[0, 2], [1], [3]]
    assert rep["persistent_bits"] == 2
    assert rep["not_power_of_two"] is True
    assert rep["affine_coset_partition"] is False


# ---------------------------------------------------------------------------
# Static tensor contextual rank and replacements
# ---------------------------------------------------------------------------

def test_static_tensor_flattening_rank_equals_two_to_linear_contextual_rank():
    specs = [
        ([0b10, 0b01], [0b01], [0b01, 0b10]),
        ([0b10, 0b01], [0b01], [0b01]),
        ([0b011, 0b101, 0b110], [0b001, 0b010], [1, 2, 4]),
        ([0, 0], [0b01, 0b10], [1, 2]),
    ]
    for m_rows, u_basis, w_rows in specs:
        flat = graph_tensor_flattening_matrix(m_rows, u_basis, w_rows)
        assert flat["rank_formula_holds"]
        assert flat["rank_over_Q"] == 1 << flat["r"]
        direct = contextual_linear_rank(m_rows, u_basis, w_rows)
        assert direct["r"] == flat["r"]


def test_ca_one_step_graph_tensor_matches_single_final_time_but_not_multitime():
    for rule in LINEAR_RULES:
        a_rows = ca_matrix(rule, 3)
        flat = graph_tensor_flattening_matrix(a_rows, I3, I3)
        assert flat["rank_formula_holds"]
        assert flat["r"] == rank(a_rows)
        single = contextual_rank_profile(
            a_rows,
            [],
            I3,
            1,
            x0_basis=None,
            u_basis=[],
            observed_times=(1,),
        )
        assert single["persistent_bits"] == flat["r"], rule
        multi = contextual_rank_profile(
            a_rows,
            [],
            I3,
            1,
            x0_basis=None,
            u_basis=[],
            observed_times=(0, 1),
        )
        assert multi["persistent_bits"] == 3 == len(I3)
        if rank(a_rows) < 3:
            assert multi["persistent_bits"] > flat["r"], rule
        else:
            assert multi["persistent_bits"] == flat["r"], rule


def test_delay_chain_static_rank_strictly_exceeds_causal_memory():
    for T in (2, 3):
        rep = delay_chain_static_vs_memory(T)
        assert rep["persistent_bits"] == 1
        assert rep["contextual_rank_profile"] == [0] + [1] * T
        assert rep["hankel_ranks"] == [0] + [1] * T
        assert rep["input_output_map_rank"] == T
        assert rep["static_log2_tensor_rank"] == T
        assert rep["static_raw_tensor_rank"] == 1 << T
        assert rep["static_rank_holds"] is True
        assert rep["strict_gap"] is True
        assert rep["memory_le_static_log_rank"] is True


def test_unconstrained_linear_replacement_minimum_rank_equals_contextual_rank():
    specs = [
        ([0b01, 0b10], [0b01], [0b01, 0b10], 2, 2),
        ([0b11, 0b00], [0b01, 0b10], [0b01], 2, 2),
        ([0b10, 0b01], [], [0b01, 0b10], 2, 2),
    ]
    for m_rows, u_basis, w_rows, p, q in specs:
        lift = unconstrained_replacement_lift(m_rows, u_basis, w_rows, p=p)
        exh = exhaustive_min_replacement_rank(m_rows, u_basis, w_rows, p=p, q=q)
        assert lift["equality_on_U_after_W"]
        assert lift["rank_S"] == lift["r"]
        assert lift["attains_lower_bound"]
        assert exh["min_rank"] == lift["r"]
        assert exh["min_rank"] == exh["r"]


def test_product_local_replacement_cannot_attain_rank_on_bell_vector():
    rep = bell_state_local_replacement_counterexample()
    assert rep["r"] == 1
    assert rep["unconstrained_rank"] == 1
    assert rep["unconstrained_attains"] is True
    # Every rank-1/2 product operator maps the entangled vector to 0 or a
    # product vector, not to itself; only rank-4 products satisfy S v = v.
    assert rep["product_replacement_rank_counts"] == {4: 6}
    assert rep["product_min_rank"] == 4
    assert rep["local_rank_obstruction"] is True


def test_w_state_flattening_rank_two_but_tensor_cp_rank_three():
    rep = w_state_cp_rank_report()
    assert rep["flattening_rank"] == 2
    assert rep["rank1_tensors"] == 27
    assert rep["sums_of_1_or_2_rank1"] == 378
    assert rep["representable_with_le_2_terms"] is False
    assert rep["three_term_decomposition_matches"] is True
    assert rep["cp_rank_over_GF2"] == 3


# ---------------------------------------------------------------------------
# Driver output and summary consistency
# ---------------------------------------------------------------------------

def test_driver_results_are_reproducible_and_all_summary_checks_true():
    from experiments.contextual_bridge.run_experiments import main

    result = main()
    assert result["summary"]["linear_finite_quotient_cases"] == 25
    for key, value in result["summary"].items():
        if key == "linear_finite_quotient_cases":
            continue
        assert value is True, key
    results_path = ROOT / "experiments" / "contextual_bridge" / "results.json"
    assert results_path.exists()
    loaded = json.loads(results_path.read_text(encoding="utf-8"))
    assert loaded["summary"] == result["summary"]
