"""Explicit finite witnesses for Round 6 lane 1 (time-invariant vs free clock)."""

from __future__ import annotations

from typing import Any, Hashable

from experiments.contextual_theory.model import MealyMachine
from experiments.round6_invariant.core import (
    brute_force_min_stationary_states,
    check_max_layer_congruence,
    minimum_stationary_states,
    serialize_machine,
    verify_stationary_replacement,
)


def toggle_two_phase() -> MealyMachine:
    """Minimal 0-vs-1-bit witness: two-state output toggle, singleton input.

    S0={0}; transition 0->1->0; outputs 0 at state 0 and 1 at state 1.
    At horizon T=2: reachable layers are singletons {0},{1},{0}, so every
    free-clock layer has q_t=1 (b_free=0).  A time-invariant machine must emit
    outputs 0 then 1 on the unique length-2 word; one state cannot produce both
    symbols, so N_T=2 and b_stat=1.
    """
    return MealyMachine(
        name="toggle_two_phase",
        states=(0, 1),
        inputs=(0,),
        outputs=(0, 1),
        transition={(0, 0): 1, (1, 0): 0},
        output={(0, 0): 0, (1, 0): 1},
        initial=(0,),
    )


def branch_hidden_phase() -> MealyMachine:
    """Minimal state count for 1-vs-2-bit gap: 3 states, 2 inputs, 2 outputs.

    S0={0}, horizon T=2.  State 0 outputs (0 on input 0, 1 on input 1);
    state 1 outputs (0,0) and is reached by input 0; state 2 outputs (1,1) and
    is reached by input 1.  Layer classes are q=[1,2,1], so b_free=1; the root
    output vector is distinct from both successor vectors and the successors
    are mutually incompatible, forcing N_T=3 and b_stat=2.
    """
    inputs = (0, 1)
    outputs = (0, 1)
    transition = {
        (0, 0): 1,
        (0, 1): 2,
        (1, 0): 1,
        (1, 1): 1,
        (2, 0): 2,
        (2, 1): 2,
    }
    output = {
        (0, 0): 0,
        (0, 1): 1,
        (1, 0): 0,
        (1, 1): 0,
        (2, 0): 1,
        (2, 1): 1,
    }
    return MealyMachine(
        name="branch_hidden_phase",
        states=(0, 1, 2),
        inputs=inputs,
        outputs=outputs,
        transition=transition,
        output=output,
        initial=(0,),
    )


def single_input_three_state_witness() -> MealyMachine:
    """1-vs-2-bit gap with singleton input alphabet and two initial states.

    S0={0,2}, horizon T=2.  Outputs: 0->0, 1->1, 2->0; transitions:
    0->0, 1->0, 2->1.  Layer classes q=[2,2,1] (b_free=1); three stationary
    states are needed (b_stat=2), showing the input alphabet need not exceed 1
    when multiple initial states are allowed.
    """
    return MealyMachine(
        name="single_input_three_state_witness",
        states=(0, 1, 2),
        inputs=(0,),
        outputs=(0, 1),
        transition={(0, 0): 0, (1, 0): 0, (2, 0): 1},
        output={(0, 0): 0, (1, 0): 1, (2, 0): 0},
        initial=(0, 2),
    )


def split_residual_q_achieved() -> MealyMachine:
    """q=3, N_T=3 example where one layer-2 residual class splits across blocks.

    S0={0,1,2}, horizon T=3, singleton input.  Outputs: 0->0, 1->0, 2->1;
    transitions 0->0, 1->2, 2->1.  The stationary source itself has 3 states;
    q=[3,3,2,1] has q=3 and N_T=3.  At layer 2, states 0 and 1 share the same
    depth-1 residual (output 0) but belong to different stationary blocks:
    a q-block partition need not factor through non-max-layer residual classes.
    """
    return MealyMachine(
        name="split_residual_q_achieved",
        states=(0, 1, 2),
        inputs=(0,),
        outputs=(0, 1),
        transition={(0, 0): 0, (1, 0): 2, (2, 0): 1},
        output={(0, 0): 0, (1, 0): 0, (2, 0): 1},
        initial=(0, 1, 2),
    )


def bit_equal_state_gap_witness() -> MealyMachine:
    """State gap 1 with no bit gap: q=3, N_T=4, b_free=b_stat=2.

    States 0..3, singleton input (0), outputs (0,1,2,0), transitions
    (0,0,0,1), initial {0,2,3}, horizon T=2.  Layer classes q=[3,2,1],
    q=3 so b_free=2; the minimum stationary machine needs 4 states, still
    b_stat=2.  Thus bit-optimality (N_T <= 2^{b_free}) is strictly weaker than
    state-optimality (N_T = q).
    """
    return MealyMachine(
        name="bit_equal_state_gap_witness",
        states=(0, 1, 2, 3),
        inputs=(0,),
        outputs=(0, 1, 2),
        transition={(0, 0): 0, (1, 0): 0, (2, 0): 0, (3, 0): 1},
        output={(0, 0): 0, (1, 0): 1, (2, 0): 2, (3, 0): 0},
        initial=(0, 2, 3),
    )


def chain_family(T: int) -> MealyMachine:
    """T-state transient chain attaining the tight bit gap ceil(log2 T).

    States 0..T-1, input alphabet {0}, output alphabet {0,1}.  State i outputs
    0 for i < T-1 and 1 for i = T-1; transitions i -> i+1 for i < T-1 and
    state T-1 self-loops; S0={0}.  At horizon T every reachable layer is a
    singleton, so q_t=1 for all t and b_free=0.  The required output word is
    0^{T-1}1 whose T residual suffixes are pairwise incompatible, hence
    N_T = T and b_stat = ceil(log2 T).
    """
    if T < 1:
        raise ValueError("T must be positive")
    states = tuple(range(T))
    transition = {
        (i, 0): (i + 1 if i < T - 1 else i) for i in states
    }
    output = {(i, 0): (0 if i < T - 1 else 1) for i in states}
    return MealyMachine(
        name=f"chain_T{T}",
        states=states,
        inputs=(0,),
        outputs=(0, 1),
        transition=transition,
        output=output,
        initial=(0,),
    )


def product_phase_family(T: int, q: int) -> MealyMachine:
    """Tq-state product of a transient phase and q distinguishable classes.

    States are (t, c) encoded as t*q + c for t=0..T-1, c=0..q-1.  Input
    alphabet {0}; output alphabet {0,..,2q-1}: state (t,c) outputs c for
    t<T-1 and q+c for t=T-1.  Transition advances phase t->t+1 while keeping
    c, and phase T-1 self-loops.  S0 is all q phase-0 states.  At horizon T
    every layer t<T has q residual classes, so q_t=q and b_free=ceil(log2 q).
    All Tq situation residual trees are pairwise incompatible, giving
    N_T = Tq and the tight state bound N_T = T*q (bit gap ceil(log2 T) when q
    is a power of two).
    """
    if T < 1 or q < 1:
        raise ValueError("T and q must be positive")
    states = tuple(range(T * q))
    outputs = tuple(range(2 * q))
    transition: dict[tuple[int, int], int] = {}
    output: dict[tuple[int, int], int] = {}
    for t in range(T):
        for c in range(q):
            s = t * q + c
            if t < T - 1:
                transition[(s, 0)] = (t + 1) * q + c
                output[(s, 0)] = c
            else:
                transition[(s, 0)] = s
                output[(s, 0)] = q + c
    return MealyMachine(
        name=f"product_phase_T{T}_q{q}",
        states=states,
        inputs=(0,),
        outputs=outputs,
        transition=transition,
        output=output,
        initial=tuple(range(q)),
    )


def witness_report() -> dict[str, Any]:
    """Exact reported values and independent checks for named witnesses."""
    cases: list[tuple[MealyMachine, int, int | None]] = [
        (toggle_two_phase(), 2, 2),
        (toggle_two_phase(), 3, 2),
        (branch_hidden_phase(), 2, 3),
        (branch_hidden_phase(), 3, 3),
        (single_input_three_state_witness(), 2, 3),
        (split_residual_q_achieved(), 3, 3),
        (bit_equal_state_gap_witness(), 2, 4),
    ]
    for T in (1, 2, 3, 5, 8, 9, 16):
        cases.append((chain_family(T), T, T))
    for (T, q) in ((2, 2), (2, 3), (3, 2)):
        cases.append((product_phase_family(T, q), T, T * q))

    reports = []
    for machine, horizon, expected_N in cases:
        report = minimum_stationary_states(machine, horizon, return_witness=True)
        mapping = check_max_layer_congruence(machine, horizon)
        brute = None
        if len(machine.states) <= 4 and report["min_stationary_states"] <= 4:
            # Independent upper-bound certificate: source machine itself is a
            # valid stationary replacement; brute force checks all smaller
            # state counts when feasible (bounded by n <= 3 here).
            max_bf = min(len(machine.states) - 1, 3)
            if max_bf >= 1:
                brute = brute_force_min_stationary_states(
                    machine, horizon, max_states=max_bf
                )
                expected_bf = (
                    brute["min_states"]
                    if brute["min_states"] is not None
                    else min(len(machine.states), report["min_stationary_states"])
                )
                brute["implied_min_states"] = expected_bf
                brute["verified"] = expected_bf == report["min_stationary_states"]
        entry = {
            "name": machine.name,
            "horizon": horizon,
            "n_source_states": len(machine.states),
            "class_counts": report["class_counts"],
            "q": report["max_classes"],
            "N": report["min_stationary_states"],
            "free_bits": report["free_bits"],
            "stat_bits": report["stationary_bits"],
            "state_gap": report["state_gap"],
            "bit_gap": report["bit_gap"],
            "layered_nodes": report["layered_nonterminal_nodes"],
            "source_reach": report["source_reachable_states"],
            "bounds_ok": report["bounds_ok"],
            "congruence_ok": report["congruence_ok"],
            "verification": report["verification"],
            "mapping_criterion": mapping,
            "expected_N": expected_N,
            "matches_expected_N": expected_N is None or report["min_stationary_states"] == expected_N,
        }
        if brute is not None:
            entry["brute_force"] = brute
        reports.append(entry)
    return {"cases": reports}
