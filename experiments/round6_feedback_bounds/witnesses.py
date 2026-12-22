"""Named minimal witnesses and exact reports for Round 6 lane 2.

Witnesses
---------
P-W1  ``partial_hidden_output_h1``: two-state region, horizon 1, output 1 hidden
      as DC.  Literal quotient bits = 1 while one-way messages, arbitrary
      replacement, completion OBDD and streaming completion memory are 0 bits.
P-W2  ``partial_chain_three_levels_h2``: four declared initial states, three
      input symbols, horizon 2, raw hidden symbol.  Exact bits satisfy
      one-way messages 1 < arbitrary replacement 2 < literal quotient 3.
FB-W1 ``feedback_partial_hidden_step0``: two-state region with output feedback
      to a two-state environment, initial sets S0={0,1}, Q0={0}, horizon 2,
      observation DC at t=0 and identity at t=1.  Fixed-trajectory prescribed
      replacement bits 0, prescribed table one-way messages 0, literal
      feedback path classes 1, true coupled replacement bits 1.
FB-W2 ``feedback_restriction_h2``: two-state region whose states differ only on
      an input symbol never emitted by the feedback environment, full
      observation, horizon 2.  Open-loop chain bits 1; feedback chain bits 0.
FB-W3 ``feedback_single_region_two_env_h1``: one-state region and two
      environment initial states emitting different inputs, full observation,
      horizon 1.  Feedback literal path classes 1 bit > one-way messages 0 =
      coupled replacement 0 = open-loop contextual replacement 0.

All numeric evidence is exact integer/bitmask arithmetic; no floats, random
seeds, SVD, or asymptotic extrapolation.
"""

from __future__ import annotations

from itertools import combinations, product
from typing import Any, Hashable, Mapping, Sequence

from .core import (
    DC,
    FeedbackEnvironment,
    MealyMachine,
    backward_literal_profile,
    direct_residual_rows,
    exact_arbitrary_replacement,
    feedback_residual_report,
    feedback_trajectory_rows,
    full_observation_schedule,
    one_way_profile,
    rows_compatibility_masks,
    search_feedback_replacement,
    verify_feedback_replacement,
)


# ---------------------------------------------------------------------------
# Serialization helpers (deterministic plain structures)
# ---------------------------------------------------------------------------


def _sorted_items(mapping: Mapping[Any, Any]):
    return sorted(mapping.items(), key=lambda item: repr(item[0]))


def replacement_summary(replacement: Mapping[str, Any] | None) -> dict[str, Any] | None:
    if replacement is None:
        return None
    summary = {
        "state_counts": list(replacement["state_counts"]),
        "persistent_bits": replacement.get("persistent_bits"),
        "initial_map": [
            {"state": state, "u": int(u)}
            for state, u in _sorted_items(replacement["initial_map"])
        ],
        "transition_table": [
            [
                {"u": int(u), "a": a, "next": int(nxt)}
                for (u, a), nxt in _sorted_items(table)
            ]
            for table in replacement["transition_table"]
        ],
        "output_table": [
            [
                {"u": int(u), "a": a, "raw_output": raw}
                for (u, a), raw in _sorted_items(table)
            ]
            for table in replacement["output_table"]
        ],
    }
    if "blocks_layer0" in replacement:
        summary["blocks_layer0"] = [
            [state for state in block] for block in replacement["blocks_layer0"]
        ]
    if "bucket_coloring" in replacement and replacement["bucket_coloring"] is not None:
        summary["bucket_coloring"] = replacement["bucket_coloring"]
    return summary


def verification_summary(verification: Mapping[str, Any] | None) -> dict[str, Any] | None:
    if verification is None:
        return None
    summary = {
        "ok": bool(verification.get("ok")),
        "errors": list(verification.get("errors", [])),
    }
    if "words_checked" in verification:
        summary["words_checked"] = verification["words_checked"]
    if "reachable_state_counts" in verification:
        summary["reachable_state_counts"] = list(verification["reachable_state_counts"])
    if "rollouts" in verification:
        summary["rollout_count"] = len(verification["rollouts"])
        summary["rollouts"] = verification["rollouts"]
    return summary


def _incompatible_pairs(
    machine: MealyMachine,
    schedule: Sequence[Mapping[Hashable, Any]],
    horizon: int,
    layer: int,
) -> list[list[Hashable]]:
    table = direct_residual_rows(machine, schedule, horizon, layer)
    masks = rows_compatibility_masks(table["rows"])
    states = table["states"]
    pairs = []
    for i in range(len(states)):
        for j in range(i + 1, len(states)):
            if not ((masks[i] >> j) & 1):
                pairs.append([states[i], states[j]])
    return pairs


# ---------------------------------------------------------------------------
# P-W1: two-state hidden output at horizon 1
# ---------------------------------------------------------------------------


def partial_hidden_output_h1_model() -> tuple[MealyMachine, tuple[dict[Hashable, Any], ...]]:
    machine = MealyMachine(
        name="R_hidden_output_h1",
        states=(0, 1),
        inputs=("a",),
        outputs=(0, 1),
        transition={(0, "a"): 0, (1, "a"): 1},
        output={(0, "a"): 1, (1, "a"): 0},
        initial=(0, 1),
    )
    schedule = ({0: 0, 1: DC},)
    return machine, schedule


def partial_hidden_output_h1_report() -> dict[str, Any]:
    machine, schedule = partial_hidden_output_h1_model()
    literal = backward_literal_profile(machine, schedule, 1)
    one_way = one_way_profile(machine, schedule, 1)
    arb = exact_arbitrary_replacement(machine, schedule, 1)
    full_schedule = full_observation_schedule(machine, 1)
    full_literal = backward_literal_profile(machine, full_schedule, 1)
    full_one_way = one_way_profile(machine, full_schedule, 1)
    full_arb = exact_arbitrary_replacement(machine, full_schedule, 1)

    initial_set_rows = []
    for subset in ((0,), (1,), (0, 1)):
        variant = MealyMachine(
            name=f"{machine.name}_init{subset}",
            states=machine.states,
            inputs=machine.inputs,
            outputs=machine.outputs,
            transition=machine.transition,
            output=machine.output,
            initial=subset,
        )
        variant_literal = backward_literal_profile(variant, schedule, 1)
        variant_one_way = one_way_profile(variant, schedule, 1)
        variant_arb = exact_arbitrary_replacement(variant, schedule, 1)
        initial_set_rows.append(
            {
                "S0": list(subset),
                "literal_profile": variant_literal["class_counts"],
                "literal_bits": variant_literal["bits"],
                "one_way_bits": variant_one_way["persistent_bits"],
                "one_way_messages": [x["compatibility_messages"] for x in variant_one_way["per_layer"]],
                "C_arb_profile": variant_arb["best_profile"],
                "C_arb_bits": variant_arb["persistent_bits"],
                "replacement_verifies": variant_arb["verification"]["ok"],
            }
        )

    return {
        "name": "P-W1_partial_hidden_output_h1",
        "declared_model": {
            "states": [0, 1],
            "inputs": ["a"],
            "outputs": [0, 1],
            "transition": "self-loop on every input",
            "output": "state 0 emits raw 1 (hidden DC); state 1 emits raw 0 (observed 0)",
            "S0": [0, 1],
            "horizon": 1,
            "observation_schedule": "mu_0(0)=0, mu_0(1)=DC",
        },
        "literal_quotient": {
            "class_counts": literal["class_counts"],
            "classes": literal["classes"],
            "max_classes": literal["max_classes"],
            "bits": literal["bits"],
        },
        "one_way_messages": {
            "per_layer_messages": [x["compatibility_messages"] for x in one_way["per_layer"]],
            "max_messages": one_way["max_messages"],
            "bits": one_way["persistent_bits"],
        },
        "arbitrary_replacement": {
            "profile": arb["best_profile"],
            "min_max": arb["min_max"],
            "persistent_bits": arb["persistent_bits"],
            "completion_obdd": arb["completion_obdd"],
            "replacement": replacement_summary(arb["replacement"]),
            "verification": verification_summary(arb["verification"]),
        },
        "streaming_completion_memory_bits": arb["persistent_bits"],
        "completion_obdd_bits": arb["completion_obdd"]["bits"],
        "literal_partial_obdd_bits": literal["bits"],
        "total_observation_comparison": {
            "literal_profile": full_literal["class_counts"],
            "literal_bits": full_literal["bits"],
            "one_way_messages": [x["compatibility_messages"] for x in full_one_way["per_layer"]],
            "one_way_bits": full_one_way["persistent_bits"],
            "C_arb_profile": full_arb["best_profile"],
            "C_arb_bits": full_arb["persistent_bits"],
            "chain_equal": bool(
                full_literal["bits"] == full_one_way["persistent_bits"] == full_arb["persistent_bits"] == 1
            ),
        },
        "initial_set_sensitivity": initial_set_rows,
    }


# ---------------------------------------------------------------------------
# P-W2: strict three-level chain at horizon 2
# ---------------------------------------------------------------------------


def partial_chain_three_levels_h2_model() -> tuple[MealyMachine, tuple[dict[Hashable, Any], ...]]:
    hidden = "h"
    states = ("p1", "p2", "q1", "q2", "a1", "b1", "a2", "b2", "a3", "b3")
    inputs = (0, 1, 2)
    outputs = (0, 1, hidden)
    transition: dict[tuple[Hashable, Hashable], Hashable] = {}
    output: dict[tuple[Hashable, Hashable], Hashable] = {}
    for state in states:
        for a in inputs:
            transition[(state, a)] = state
    for p in ("p1", "p2"):
        for a in inputs:
            output[(p, a)] = 0
    for q in ("q1", "q2"):
        for a in inputs:
            output[(q, a)] = 1
    transition[("p1", 0)] = "a1"
    transition[("p2", 0)] = "b2"
    transition[("p1", 1)] = "a2"
    transition[("p2", 1)] = "b3"
    transition[("p1", 2)] = "a3"
    transition[("p2", 2)] = "b1"
    for q in ("q1", "q2"):
        for a in inputs:
            transition[(q, a)] = "a1"
    layer1_outputs = {
        "a1": {0: 0},
        "b1": {0: 1},
        "a2": {1: 0},
        "b2": {1: 1},
        "a3": {2: 0},
        "b3": {2: 1},
    }
    for state, spec in layer1_outputs.items():
        for a in inputs:
            output[(state, a)] = spec.get(a, hidden)
    machine = MealyMachine(
        name="R_chain_three_levels_h2",
        states=states,
        inputs=inputs,
        outputs=outputs,
        transition=transition,
        output=output,
        initial=("p1", "p2", "q1", "q2"),
    )
    schedule = ({0: 0, 1: 1, hidden: DC}, {0: 0, 1: 1, hidden: DC})
    return machine, schedule


def partial_chain_three_levels_h2_report() -> dict[str, Any]:
    machine, schedule = partial_chain_three_levels_h2_model()
    literal = backward_literal_profile(machine, schedule, 2)
    direct_counts = [
        direct_residual_rows(machine, schedule, 2, layer)["distinct_row_count"]
        for layer in range(3)
    ]
    one_way = one_way_profile(machine, schedule, 2)
    arb = exact_arbitrary_replacement(machine, schedule, 2)
    layer1_conflicts = _incompatible_pairs(machine, schedule, 2, 1)

    initial_set_rows = []
    base_states = ("p1", "p2", "q1", "q2")
    for size in range(1, len(base_states) + 1):
        for subset in combinations(base_states, size):
            variant = MealyMachine(
                name=f"{machine.name}_init_{'_'.join(subset)}",
                states=machine.states,
                inputs=machine.inputs,
                outputs=machine.outputs,
                transition=machine.transition,
                output=machine.output,
                initial=tuple(subset),
            )
            v_literal = backward_literal_profile(variant, schedule, 2)
            v_one_way = one_way_profile(variant, schedule, 2)
            v_arb = exact_arbitrary_replacement(variant, schedule, 2)
            initial_set_rows.append(
                {
                    "S0": list(subset),
                    "literal_profile": v_literal["class_counts"],
                    "literal_bits": v_literal["bits"],
                    "one_way_messages": [
                        x["compatibility_messages"] for x in v_one_way["per_layer"]
                    ],
                    "one_way_bits": v_one_way["persistent_bits"],
                    "C_arb_profile": v_arb["best_profile"],
                    "C_arb_bits": v_arb["persistent_bits"],
                    "replacement_verifies": v_arb["verification"]["ok"],
                }
            )

    return {
        "name": "P-W2_partial_chain_three_levels_h2",
        "declared_model": {
            "S0": ["p1", "p2", "q1", "q2"],
            "inputs": [0, 1, 2],
            "raw_outputs": [0, 1, "h"],
            "horizon": 2,
            "observation_schedule": "mu_0: 0->0,1->1,h->DC; mu_1: same",
            "layer0_logic": (
                "p1,p2 output 0; q1,q2 output 1; p1/p2 route inputs 0,1,2 to "
                "(a1,b2),(a2,b3),(a3,b1); q1,q2 route all inputs to a1"
            ),
            "layer1_logic": (
                "a_i specifies 0 on input i and h elsewhere; b_i specifies 1 on "
                "input i and h elsewhere"
            ),
        },
        "literal_quotient": {
            "class_counts": literal["class_counts"],
            "direct_distinct_row_counts": direct_counts,
            "direct_matches_backward": direct_counts == literal["class_counts"],
            "classes": literal["classes"],
            "max_classes": literal["max_classes"],
            "bits": literal["bits"],
        },
        "one_way_messages": {
            "per_layer_messages": [
                x["compatibility_messages"] for x in one_way["per_layer"]
            ],
            "per_layer_bit_costs": [x["bits"] for x in one_way["per_layer"]],
            "per_layer_blocks": [x["message_blocks"] for x in one_way["per_layer"]],
            "max_messages": one_way["max_messages"],
            "bits": one_way["persistent_bits"],
        },
        "arbitrary_replacement": {
            "profile": arb["best_profile"],
            "min_max": arb["min_max"],
            "persistent_bits": arb["persistent_bits"],
            "best_cost": arb["best_cost"],
            "candidates_checked_partitions": arb["candidates_checked"],
            "completion_obdd": arb["completion_obdd"],
            "replacement": replacement_summary(arb["replacement"]),
            "verification": verification_summary(arb["verification"]),
        },
        "streaming_completion_memory_bits": arb["persistent_bits"],
        "completion_obdd_bits": arb["completion_obdd"]["bits"],
        "literal_partial_obdd_bits": literal["bits"],
        "layer1_incompatible_pairs": layer1_conflicts,
        "strict_chain_bits": {
            "one_way_messages": one_way["persistent_bits"],
            "arbitrary_replacement": arb["persistent_bits"],
            "literal_quotient": literal["bits"],
            "strict_ordering": bool(
                one_way["persistent_bits"]
                < arb["persistent_bits"]
                < literal["bits"]
                == 3
            ),
        },
        "initial_set_sensitivity": initial_set_rows,
    }


# ---------------------------------------------------------------------------
# Feedback witnesses
# ---------------------------------------------------------------------------


def feedback_partial_hidden_step0_canonical_replacement() -> dict[str, Any]:
    """One-bit coupled replacement valid for every environment initial subset.

    U0 has two states distinguishing region state s0 and emits raw output
    b0=s0 at t=0; the environment delay sets a1=s0; U1 has one state emitting
    observed output equal to the current input a1.
    """
    return {
        "state_counts": [2, 1, 1],
        "initial_map": {0: 0, 1: 1},
        "transition_table": [
            {(0, 0): 0, (0, 1): 0, (1, 0): 0, (1, 1): 0},
            {(0, 0): 0, (0, 1): 0},
        ],
        "output_table": [
            {(0, 0): 0, (0, 1): 0, (1, 0): 1, (1, 1): 1},
            {(0, 0): 0, (0, 1): 1},
        ],
        "class_counts": [2, 1, 1],
        "persistent_bits": 1,
    }


def feedback_partial_hidden_step0_model() -> tuple[
    MealyMachine, FeedbackEnvironment, tuple[dict[Hashable, Any], ...]
]:
    machine = MealyMachine(
        name="R_feedback_hidden_step0",
        states=(0, 1),
        inputs=(0, 1),
        outputs=(0, 1),
        transition={(s, a): s for s in (0, 1) for a in (0, 1)},
        output={(s, a): s for s in (0, 1) for a in (0, 1)},
        initial=(0, 1),
    )
    env = FeedbackEnvironment(
        name="E_feedback_delay",
        states=(0, 1),
        emit={0: 0, 1: 1},
        update={(q, b): b for q in (0, 1) for b in (0, 1)},
        initial=(0,),
    )
    schedule = ({0: DC, 1: DC}, {0: 0, 1: 1})
    return machine, env, schedule


def _feedback_residual_summary(report: Mapping[str, Any]) -> dict[str, Any]:
    per_layer = []
    for layer in report["per_layer"]:
        per_layer.append(
            {
                "t": layer["t"],
                "pair_count": layer["pair_count"],
                "literal_distinct_functions": layer["literal_distinct_functions"],
                "compatibility_messages": layer["compatibility_messages"],
                "bits_literal": layer["bits_literal"],
                "bits_messages": layer["bits_messages"],
                "rows": [
                    {
                        "pair": list(row["pair"]),
                        "input_word": list(row["input_word"]),
                        "observed": list(row["observed"]),
                    }
                    for row in layer["rows"]
                ],
                "message_blocks": [list(block) for block in layer["message_blocks"]],
            }
        )
    return {
        "reachable_pair_counts": report["reachable_pair_counts"],
        "initial_pairs": [list(pair) for pair in report["initial_pairs"]],
        "per_layer": per_layer,
        "max_literal_classes": report["max_literal_classes"],
        "literal_bits": report["literal_bits"],
        "max_compatibility_messages": report["max_compatibility_messages"],
        "one_way_bits": report["one_way_bits"],
    }


def _open_loop_summary(
    machine: MealyMachine,
    schedule: Sequence[Mapping[Hashable, Any]],
    horizon: int,
) -> dict[str, Any]:
    literal = backward_literal_profile(machine, schedule, horizon)
    one_way = one_way_profile(machine, schedule, horizon)
    arb = exact_arbitrary_replacement(machine, schedule, horizon)
    return {
        "literal_profile": literal["class_counts"],
        "literal_bits": literal["bits"],
        "one_way_messages": [
            x["compatibility_messages"] for x in one_way["per_layer"]
        ],
        "one_way_bits": one_way["persistent_bits"],
        "C_arb_profile": arb["best_profile"],
        "C_arb_bits": arb["persistent_bits"],
        "replacement_verifies": arb["verification"]["ok"],
    }


def feedback_partial_hidden_step0_report() -> dict[str, Any]:
    machine, env, schedule = feedback_partial_hidden_step0_model()
    open_loop = _open_loop_summary(machine, schedule, 2)
    prescribed_max1 = search_feedback_replacement(
        machine, env, schedule, 2, "prescribed", max_states=1
    )
    prescribed_max2 = search_feedback_replacement(
        machine, env, schedule, 2, "prescribed", max_states=2
    )
    coupled_max1 = search_feedback_replacement(
        machine, env, schedule, 2, "coupled", max_states=1
    )
    coupled_max2 = search_feedback_replacement(
        machine, env, schedule, 2, "coupled", max_states=2
    )
    feedback_table = feedback_residual_report(machine, env, schedule, 2)

    canonical_replacement = feedback_partial_hidden_step0_canonical_replacement()
    canonical_verifications = {}
    for q0_subset in ((0,), (1,), (0, 1)):
        env_variant = FeedbackEnvironment(
            name=f"{env.name}_canonical_Q{q0_subset}",
            states=env.states,
            emit=env.emit,
            update=env.update,
            initial=q0_subset,
        )
        canonical_verifications[f"Q0={list(q0_subset)}"] = verify_feedback_replacement(
            machine, env_variant, schedule, 2, canonical_replacement, "coupled"
        )

    # Initial-set sensitivity: S0 subsets and environment initial subsets.
    coupled_zero_exists: dict[tuple, bool] = {}
    prescribed_zero_exists: dict[tuple, bool] = {}
    initial_set_rows = []
    for s0_subset in ((0,), (1,), (0, 1)):
        variant_machine = MealyMachine(
            name=f"{machine.name}_S{s0_subset}",
            states=machine.states,
            inputs=machine.inputs,
            outputs=machine.outputs,
            transition=machine.transition,
            output=machine.output,
            initial=s0_subset,
        )
        variant_open = backward_literal_profile(variant_machine, schedule, 2)
        variant_open_one_way = one_way_profile(variant_machine, schedule, 2)
        variant_open_arb = exact_arbitrary_replacement(variant_machine, schedule, 2)
        for q0_subset in ((0,), (1,), (0, 1)):
            variant_env = FeedbackEnvironment(
                name=f"{env.name}_Q{q0_subset}",
                states=env.states,
                emit=env.emit,
                update=env.update,
                initial=q0_subset,
            )
            key = (s0_subset, q0_subset)
            feedback_row = feedback_residual_report(
                variant_machine, variant_env, schedule, 2
            )
            c1 = search_feedback_replacement(
                variant_machine, variant_env, schedule, 2, "coupled", max_states=1
            )
            p1 = search_feedback_replacement(
                variant_machine, variant_env, schedule, 2, "prescribed", max_states=1
            )
            coupled_zero_exists[key] = c1["persistent_bits"] == 0
            prescribed_zero_exists[key] = p1["persistent_bits"] == 0
            initial_set_rows.append(
                {
                    "S0": list(s0_subset),
                    "Q0": list(q0_subset),
                    "open_loop_literal_bits": variant_open["bits"],
                    "open_loop_one_way_bits": variant_open_one_way["persistent_bits"],
                    "open_loop_C_arb_bits": variant_open_arb["persistent_bits"],
                    "feedback_literal_bits": feedback_row["literal_bits"],
                    "feedback_one_way_bits": feedback_row["one_way_bits"],
                    "prescribed_zero_bit_replacement_exists": prescribed_zero_exists[key],
                    "coupled_zero_bit_replacement_exists": coupled_zero_exists[key],
                    "prescribed_bits_exact": 0 if prescribed_zero_exists[key] else None,
                    "coupled_bits_exact": (
                        0
                        if coupled_zero_exists[key]
                        else 1
                        if len(s0_subset) == 2
                        else None
                    ),
                    "prescribed_max1_profile": p1["best_profile"],
                    "coupled_max1_profile": c1["best_profile"],
                }
            )

    # Observation-schedule sensitivity for S0={0,1}, Q0={0}.
    schedule_variants = {
        "DC_then_identity": ({0: DC, 1: DC}, {0: 0, 1: 1}),
        "identity_both": ({0: 0, 1: 1}, {0: 0, 1: 1}),
        "DC_both": ({0: DC, 1: DC}, {0: DC, 1: DC}),
        "identity_then_DC": ({0: 0, 1: 1}, {0: DC, 1: DC}),
    }
    schedule_rows = []
    for name, variant_schedule in schedule_variants.items():
        open_summary = _open_loop_summary(machine, variant_schedule, 2)
        fb_row = feedback_residual_report(machine, env, variant_schedule, 2)
        c2 = search_feedback_replacement(
            machine, env, variant_schedule, 2, "coupled", max_states=2
        )
        p2 = search_feedback_replacement(
            machine, env, variant_schedule, 2, "prescribed", max_states=2
        )
        schedule_rows.append(
            {
                "schedule": name,
                "open_loop_literal_bits": open_summary["literal_bits"],
                "open_loop_one_way_bits": open_summary["one_way_bits"],
                "open_loop_C_arb_bits": open_summary["C_arb_bits"],
                "feedback_literal_bits": fb_row["literal_bits"],
                "feedback_one_way_bits": fb_row["one_way_bits"],
                "prescribed_C_arb_bits": p2["persistent_bits"],
                "coupled_C_arb_bits": c2["persistent_bits"],
                "full_observation_equivalence_holds": (
                    p2["persistent_bits"] == c2["persistent_bits"]
                    if name == "identity_both"
                    else None
                ),
            }
        )

    return {
        "name": "FB-W1_feedback_partial_hidden_step0",
        "declared_model": {
            "region": {
                "states": [0, 1],
                "inputs": [0, 1],
                "outputs": [0, 1],
                "transition": "self-loop",
                "output": "lambda(s,a)=s",
                "S0": [0, 1],
            },
            "environment": {
                "states": [0, 1],
                "emit": "omega(q)=q",
                "update": "Phi(q,b)=b (depends on the raw interface output b)",
                "Q0": [0],
            },
            "horizon": 2,
            "observation_schedule": "mu_0(b)=DC for all b; mu_1(b)=b",
            "both_region_and_environment_initial_sets_stated": True,
        },
        "open_loop_reference": open_loop,
        "feedback_residual_table": _feedback_residual_summary(feedback_table),
        "prescribed_search": {
            "max_states_1": {
                "best_profile": prescribed_max1["best_profile"],
                "persistent_bits": prescribed_max1["persistent_bits"],
                "valid_candidates": prescribed_max1["valid_candidates"],
                "candidates_checked": prescribed_max1["candidates_checked"],
                "replacement": replacement_summary(prescribed_max1["replacement"]),
                "verification": verification_summary(prescribed_max1["verification"]),
            },
            "max_states_2": {
                "best_profile": prescribed_max2["best_profile"],
                "persistent_bits": prescribed_max2["persistent_bits"],
                "valid_candidates": prescribed_max2["valid_candidates"],
                "candidates_checked": prescribed_max2["candidates_checked"],
            },
        },
        "coupled_search": {
            "max_states_1": {
                "best_profile": coupled_max1["best_profile"],
                "persistent_bits": coupled_max1["persistent_bits"],
                "valid_candidates": coupled_max1["valid_candidates"],
                "candidates_checked": coupled_max1["candidates_checked"],
            },
            "canonical_one_bit_replacement": {
                "replacement": replacement_summary(canonical_replacement),
                "verification_by_Q0": {
                    key: verification_summary(value)
                    for key, value in canonical_verifications.items()
                },
            },
            "max_states_2": {
                "best_profile": coupled_max2["best_profile"],
                "persistent_bits": coupled_max2["persistent_bits"],
                "valid_candidates": coupled_max2["valid_candidates"],
                "candidates_checked": coupled_max2["candidates_checked"],
                "replacement": replacement_summary(coupled_max2["replacement"]),
                "verification": verification_summary(coupled_max2["verification"]),
            },
        },
        "strict_feedback_separations": {
            "feedback_literal_bits": feedback_table["literal_bits"],
            "feedback_one_way_bits": feedback_table["one_way_bits"],
            "prescribed_C_arb_bits": prescribed_max1["persistent_bits"],
            "coupled_C_arb_bits": coupled_max2["persistent_bits"],
            "one_way_prescribed_below_coupled_C_arb": bool(
                feedback_table["one_way_bits"] < coupled_max2["persistent_bits"]
            ),
            "prescribed_C_arb_below_coupled_C_arb": bool(
                prescribed_max1["persistent_bits"] < coupled_max2["persistent_bits"]
            ),
        },
        "initial_set_sensitivity": initial_set_rows,
        "observation_schedule_sensitivity": schedule_rows,
    }


def feedback_restriction_h2_model() -> tuple[
    MealyMachine, FeedbackEnvironment, tuple[dict[Hashable, Any], ...]
]:
    machine = MealyMachine(
        name="R_feedback_restriction_h2",
        states=(0, 1),
        inputs=("a", "b"),
        outputs=(0, 1),
        transition={(s, x): s for s in (0, 1) for x in ("a", "b")},
        output={(0, "a"): 0, (1, "a"): 0, (0, "b"): 0, (1, "b"): 1},
        initial=(0, 1),
    )
    env = FeedbackEnvironment(
        name="E_constant_a",
        states=("q",),
        emit={"q": "a"},
        update={("q", 0): "q", ("q", 1): "q"},
        initial=("q",),
    )
    schedule = full_observation_schedule(machine, 2)
    return machine, env, schedule


def feedback_restriction_h2_report() -> dict[str, Any]:
    machine, env, schedule = feedback_restriction_h2_model()
    open_loop = _open_loop_summary(machine, schedule, 2)
    feedback_table = feedback_residual_report(machine, env, schedule, 2)
    coupled_max1 = search_feedback_replacement(
        machine, env, schedule, 2, "coupled", max_states=1
    )
    prescribed_max1 = search_feedback_replacement(
        machine, env, schedule, 2, "prescribed", max_states=1
    )

    initial_set_rows = []
    for subset in ((0,), (1,), (0, 1)):
        variant = MealyMachine(
            name=f"{machine.name}_S{subset}",
            states=machine.states,
            inputs=machine.inputs,
            outputs=machine.outputs,
            transition=machine.transition,
            output=machine.output,
            initial=subset,
        )
        variant_open = backward_literal_profile(variant, schedule, 2)
        variant_open_one_way = one_way_profile(variant, schedule, 2)
        variant_open_arb = exact_arbitrary_replacement(variant, schedule, 2)
        variant_fb = feedback_residual_report(variant, env, schedule, 2)
        c1 = search_feedback_replacement(
            variant, env, schedule, 2, "coupled", max_states=1
        )
        initial_set_rows.append(
            {
                "S0": list(subset),
                "open_loop_literal_profile": variant_open["class_counts"],
                "open_loop_literal_bits": variant_open["bits"],
                "open_loop_one_way_bits": variant_open_one_way["persistent_bits"],
                "open_loop_C_arb_profile": variant_open_arb["best_profile"],
                "open_loop_C_arb_bits": variant_open_arb["persistent_bits"],
                "feedback_literal_bits": variant_fb["literal_bits"],
                "feedback_one_way_bits": variant_fb["one_way_bits"],
                "coupled_max1_profile": c1["best_profile"],
                "coupled_bits_for_max1": c1["persistent_bits"],
            }
        )

    return {
        "name": "FB-W2_feedback_restriction_h2",
        "declared_model": {
            "region": {
                "states": [0, 1],
                "inputs": ["a", "b"],
                "outputs": [0, 1],
                "transition": "self-loop",
                "output": "lambda(0,a)=0, lambda(1,a)=0, lambda(0,b)=0, lambda(1,b)=1",
                "S0": [0, 1],
            },
            "environment": {
                "states": ["q"],
                "emit": "omega(q)=a",
                "update": "Phi(q,b)=q (ignores raw output)",
                "Q0": ["q"],
            },
            "horizon": 2,
            "observation_schedule": "full identity at t=0 and t=1",
        },
        "open_loop_chain": open_loop,
        "feedback_residual_table": _feedback_residual_summary(feedback_table),
        "coupled_search_max1": {
            "best_profile": coupled_max1["best_profile"],
            "persistent_bits": coupled_max1["persistent_bits"],
            "valid_candidates": coupled_max1["valid_candidates"],
            "candidates_checked": coupled_max1["candidates_checked"],
            "replacement": replacement_summary(coupled_max1["replacement"]),
            "verification": verification_summary(coupled_max1["verification"]),
        },
        "prescribed_search_max1": {
            "best_profile": prescribed_max1["best_profile"],
            "persistent_bits": prescribed_max1["persistent_bits"],
            "valid_candidates": prescribed_max1["valid_candidates"],
            "candidates_checked": prescribed_max1["candidates_checked"],
        },
        "strict_feedback_restriction": {
            "open_loop_chain_bits": open_loop["C_arb_bits"],
            "feedback_chain_bits": feedback_table["one_way_bits"],
            "feedback_C_arb_bits": coupled_max1["persistent_bits"],
            "feedback_strictly_below_open_loop": bool(
                coupled_max1["persistent_bits"] < open_loop["C_arb_bits"]
            ),
            "full_observation_coupled_equals_prescribed": bool(
                coupled_max1["persistent_bits"] == prescribed_max1["persistent_bits"]
            ),
        },
        "initial_set_sensitivity": initial_set_rows,
    }


def feedback_single_region_two_env_h1_model() -> tuple[
    MealyMachine, FeedbackEnvironment, tuple[dict[Hashable, Any], ...]
]:
    machine = MealyMachine(
        name="R_single_region_two_env_h1",
        states=("s",),
        inputs=(0, 1),
        outputs=(0, 1),
        transition={("s", 0): "s", ("s", 1): "s"},
        output={("s", 0): 0, ("s", 1): 1},
        initial=("s",),
    )
    env = FeedbackEnvironment(
        name="E_two_initial_inputs",
        states=(0, 1),
        emit={0: 0, 1: 1},
        update={(q, b): q for q in (0, 1) for b in (0, 1)},
        initial=(0, 1),
    )
    schedule = full_observation_schedule(machine, 1)
    return machine, env, schedule


def feedback_single_region_two_env_h1_report() -> dict[str, Any]:
    machine, env, schedule = feedback_single_region_two_env_h1_model()
    open_loop = _open_loop_summary(machine, schedule, 1)
    feedback_table = feedback_residual_report(machine, env, schedule, 1)
    coupled_max1 = search_feedback_replacement(
        machine, env, schedule, 1, "coupled", max_states=1
    )
    prescribed_max1 = search_feedback_replacement(
        machine, env, schedule, 1, "prescribed", max_states=1
    )
    initial_set_rows = []
    for q0_subset in ((0,), (1,), (0, 1)):
        variant_env = FeedbackEnvironment(
            name=f"{env.name}_Q{q0_subset}",
            states=env.states,
            emit=env.emit,
            update=env.update,
            initial=q0_subset,
        )
        fb = feedback_residual_report(machine, variant_env, schedule, 1)
        c1 = search_feedback_replacement(
            machine, variant_env, schedule, 1, "coupled", max_states=1
        )
        initial_set_rows.append(
            {
                "Q0": list(q0_subset),
                "feedback_literal_bits": fb["literal_bits"],
                "feedback_one_way_bits": fb["one_way_bits"],
                "feedback_literal_functions": [
                    x["literal_distinct_functions"] for x in fb["per_layer"]
                ],
                "coupled_max1_profile": c1["best_profile"],
                "coupled_bits_for_max1": c1["persistent_bits"],
            }
        )
    return {
        "name": "FB-W3_feedback_single_region_two_env_h1",
        "declared_model": {
            "region": {
                "states": ["s"],
                "inputs": [0, 1],
                "outputs": [0, 1],
                "transition": "self-loop",
                "output": "lambda(s,a)=a",
                "S0": ["s"],
            },
            "environment": {
                "states": [0, 1],
                "emit": "omega(q)=q",
                "update": "Phi(q,b)=q (ignores raw output)",
                "Q0": [0, 1],
            },
            "horizon": 1,
            "observation_schedule": "full identity",
        },
        "open_loop_chain": open_loop,
        "feedback_residual_table": _feedback_residual_summary(feedback_table),
        "coupled_search_max1": {
            "best_profile": coupled_max1["best_profile"],
            "persistent_bits": coupled_max1["persistent_bits"],
            "valid_candidates": coupled_max1["valid_candidates"],
            "candidates_checked": coupled_max1["candidates_checked"],
            "replacement": replacement_summary(coupled_max1["replacement"]),
            "verification": verification_summary(coupled_max1["verification"]),
        },
        "prescribed_search_max1": {
            "best_profile": prescribed_max1["best_profile"],
            "persistent_bits": prescribed_max1["persistent_bits"],
            "valid_candidates": prescribed_max1["valid_candidates"],
        },
        "strict_feedback_residual_separation": {
            "open_loop_literal_bits": open_loop["literal_bits"],
            "open_loop_C_arb_bits": open_loop["C_arb_bits"],
            "feedback_literal_bits": feedback_table["literal_bits"],
            "feedback_one_way_bits": feedback_table["one_way_bits"],
            "coupled_C_arb_bits": coupled_max1["persistent_bits"],
            "feedback_literal_above_coupled": bool(
                feedback_table["literal_bits"] > coupled_max1["persistent_bits"]
            ),
            "feedback_literal_above_open_loop": bool(
                feedback_table["literal_bits"] > open_loop["literal_bits"]
            ),
        },
        "initial_set_sensitivity": initial_set_rows,
    }
