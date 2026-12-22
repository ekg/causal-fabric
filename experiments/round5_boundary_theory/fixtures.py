"""Named small fixtures for Round 5 lane 3 boundary-process theory."""

from __future__ import annotations

from typing import Any

from experiments.contextual_theory.model import Environment, MealyMachine

from experiments.round5_boundary_theory import core


def memory_coupling_region() -> MealyMachine:
    """2-state region: state stores previous input; output 1 only on (1,0).

    delta(s,a)=a, lambda(s,a)=1 iff (s,a)=(1,0).  Initial state 0.
    On constant streams 0^inf and 1^inf the output is identically 0, so a
    one-state constant-0 replacement is valid; on all streams the state must
    remember the previous input, requiring two states / one bit.
    """
    transition = {}
    output = {}
    for s in (0, 1):
        for a in (0, 1):
            transition[(s, a)] = a
            output[(s, a)] = 1 if (s, a) == (1, 0) else 0
    return MealyMachine(
        "R_memory_coupling",
        (0, 1),
        (0, 1),
        (0, 1),
        transition,
        output,
        (0,),
    )


def feedback_observer_region() -> MealyMachine:
    """2-state region: delta(s,a)=a, lambda(s,a)=a OR s.

    On constant input streams a^inf from initial state 0 the output equals the
    input at every step (a feedback process that sets next input to current
    output keeps the stream constant).  On arbitrary streams, the state
    remembers whether a 1 was seen, requiring two states / one bit.
    """
    transition = {}
    output = {}
    for s in (0, 1):
        for a in (0, 1):
            transition[(s, a)] = a
            output[(s, a)] = 1 if (a == 1 or s == 1) else 0
    return MealyMachine(
        "R_feedback_observer",
        (0, 1),
        (0, 1),
        (0, 1),
        transition,
        output,
        (0,),
    )


def feedback_self_read_environment(initial: tuple[int, ...] = (0, 1)) -> Environment:
    """Output-dependent boundary process B_fb.

    External input is a singleton tick.  At state q the process emits boundary
    input a=q, observes the region output b as external output, and updates
    q' = b.  Thus the allowed next boundary symbol depends on the region's
    output (feedback).  With Q0={0,1} and R_feedback_observer the coupled
    boundary streams are exactly the two constant streams 0^inf and 1^inf.
    """
    states = (0, 1)
    external_inputs = (0,)
    external_outputs = (0, 1)
    interface_inputs = (0, 1)
    interface_outputs = (0, 1)
    transition = {}
    interface_output = {}
    observation = {}
    for q in states:
        interface_output[(q, 0)] = q
        for b in (0, 1):
            transition[(q, 0, b)] = b
            observation[(q, 0, b)] = b
    return Environment(
        name=f"B_feedback_self_read_init{initial}",
        states=states,
        external_inputs=external_inputs,
        external_outputs=external_outputs,
        interface_inputs=interface_inputs,
        interface_outputs=interface_outputs,
        transition=transition,
        interface_output=interface_output,
        observation=observation,
        initial=tuple(initial),
    )


def fed_back_cycle_region() -> MealyMachine:
    """R_memory_coupling reused for the feedback-ignored trajectory check."""
    return memory_coupling_region()


def swapped_output_region() -> MealyMachine:
    """Two self-loop states with swapped outputs under input.

    State 0 outputs 1-a, state 1 outputs a; both states self-loop on every
    input.  Under i.i.d. fair inputs, both states induce identical uniform
    output-word distributions of every length, but on every deterministic
    input word their output traces differ (complements).
    """
    transition = {}
    output = {}
    for s in (0, 1):
        for a in (0, 1):
            transition[(s, a)] = s
            if s == 0:
                output[(s, a)] = 1 - a
            else:
                output[(s, a)] = a
    return MealyMachine(
        "R_swapped_output",
        (0, 1),
        (0, 1),
        (0, 1),
        transition,
        output,
        (0, 1),
    )


def fixture_descriptions() -> dict[str, Any]:
    """Machine-readable fixture tables for results.json."""
    r_mem = memory_coupling_region()
    r_fb = feedback_observer_region()
    r_law = swapped_output_region()
    b_fb = feedback_self_read_environment((0, 1))

    def table(machine: MealyMachine) -> dict[str, Any]:
        return {
            "states": list(machine.states),
            "inputs": list(machine.inputs),
            "outputs": list(machine.outputs),
            "initial": list(machine.initial),
            "table": {
                f"{s!r},{a!r}": [
                    repr(machine.transition[(s, a)]),
                    repr(machine.output[(s, a)]),
                ]
                for s in machine.states
                for a in machine.inputs
            },
        }

    return {
        "R_memory_coupling": table(r_mem),
        "R_feedback_observer": table(r_fb),
        "R_swapped_output": table(r_law),
        "B_feedback_self_read_init_0_1": {
            "states": list(b_fb.states),
            "external_inputs": list(b_fb.external_inputs),
            "external_outputs": list(b_fb.external_outputs),
            "interface_inputs": list(b_fb.interface_inputs),
            "interface_outputs": list(b_fb.interface_outputs),
            "initial": list(b_fb.initial),
            "omega": {
                f"{q!r},{i!r}": repr(b_fb.interface_output[(q, i)])
                for q in b_fb.states
                for i in b_fb.external_inputs
            },
            "eta": {
                f"{q!r},{i!r},{b!r}": repr(b_fb.transition[(q, i, b)])
                for q in b_fb.states
                for i in b_fb.external_inputs
                for b in b_fb.interface_outputs
            },
            "nu": {
                f"{q!r},{i!r},{b!r}": repr(b_fb.observation[(q, i, b)])
                for q in b_fb.states
                for i in b_fb.external_inputs
                for b in b_fb.interface_outputs
            },
        },
    }


def process_library() -> dict[str, core.TraceAutomaton]:
    """Named finite boundary processes over alphabet {0,1}."""
    return {
        "constant_streams": core.constant_stream_automaton((0, 1), "G_const"),
        "all_streams": core.full_automaton((0, 1), "G_full"),
        "alternating_two_phases": core.alternating_automaton((0, 1), "G_alt"),
        "periodic_alternating_phase0": core.periodic_stream_automaton(
            (0, 1), "G_periodic_01"
        ),
    }
