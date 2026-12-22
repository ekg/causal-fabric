"""Exact finite fixtures for Round 6 lane 8 (approximate cascade/feedback error)."""

from __future__ import annotations

from typing import Any, Hashable

from experiments.contextual_theory.model import Environment, MealyMachine
from experiments.r5b_approx.model import Candidate


# ---------------------------------------------------------------------------
# Memoryless and one-step components
# ---------------------------------------------------------------------------


def wire01() -> MealyMachine:
    """One-state binary wire: interface output equals interface input."""
    return MealyMachine(
        name="R_wire01",
        states=(0,),
        inputs=(0, 1),
        outputs=(0, 1),
        transition={(0, a): 0 for a in (0, 1)},
        output={(0, a): a for a in (0, 1)},
        initial=(0,),
    )


def not01() -> MealyMachine:
    """One-state binary NOT wire: interface output is 1 XOR interface input."""
    return MealyMachine(
        name="R_not01",
        states=(0,),
        inputs=(0, 1),
        outputs=(0, 1),
        transition={(0, a): 0 for a in (0, 1)},
        output={(0, a): 1 - a for a in (0, 1)},
        initial=(0,),
    )


def const01(value: Hashable) -> MealyMachine:
    """One-state binary constant output machine."""
    return MealyMachine(
        name=f"R_const01_{value!r}",
        states=(0,),
        inputs=(0, 1),
        outputs=(0, 1),
        transition={(0, a): 0 for a in (0, 1)},
        output={(0, a): value for a in (0, 1)},
        initial=(0,),
    )


def const1_on_01() -> MealyMachine:
    """One-state binary machine with constant output 1 on either input."""
    return MealyMachine(
        name="R_const1_on_01",
        states=(0,),
        inputs=(0, 1),
        outputs=(0, 1),
        transition={(0, a): 0 for a in (0, 1)},
        output={(0, a): 1 for a in (0, 1)},
        initial=(0,),
    )


def const0_single_input() -> MealyMachine:
    """One-state machine on unary input 0 with constant output 0."""
    return MealyMachine(
        name="R_const0_unary",
        states=(0,),
        inputs=(0,),
        outputs=(0, 1),
        transition={(0, 0): 0},
        output={(0, 0): 0},
        initial=(0,),
    )


def parity_accumulate() -> MealyMachine:
    """Two-state cumulative parity: y_t = s_t XOR a_t, s_{t+1} = s_t XOR a_t."""
    A = (0, 1)
    B = (0, 1)
    return MealyMachine(
        name="R_parity_accumulate",
        states=(0, 1),
        inputs=A,
        outputs=B,
        transition={(s, a): s ^ a for s in (0, 1) for a in A},
        output={(s, a): s ^ a for s in (0, 1) for a in A},
        initial=(0,),
    )


def parity_map_machine() -> MealyMachine:
    """One-state map output(a)=a: TV-zero replacement of parity_accumulate at T>=2."""
    return MealyMachine(
        name="R_parity_map",
        states=(0,),
        inputs=(0, 1),
        outputs=(0, 1),
        transition={(0, a): 0 for a in (0, 1)},
        output={(0, a): a for a in (0, 1)},
        initial=(0,),
    )


# ---------------------------------------------------------------------------
# Memoryful downstream fixtures
# ---------------------------------------------------------------------------


def delay1() -> MealyMachine:
    """Two-state unit delay: output_t = input_{t-1} (initial previous input 0)."""
    return MealyMachine(
        name="R_delay1",
        states=(0, 1),
        inputs=(0, 1),
        outputs=(0, 1),
        transition={(s, a): a for s in (0, 1) for a in (0, 1)},
        output={(s, a): s for s in (0, 1) for a in (0, 1)},
        initial=(0,),
    )


def latch01() -> MealyMachine:
    """Two-state delayed latch: input 1 sets absorbing state 1; output = state.

    The output is the state before the transition, so a first-step input pulse
    appears from step 2 onward (this is the delayed-latch convention used by the
    replacement-law tightness witness).
    """
    return MealyMachine(
        name="R_latch01",
        states=(0, 1),
        inputs=(0, 1),
        outputs=(0, 1),
        transition={
            (s, a): (1 if (s == 1 or a == 1) else 0)
            for s in (0, 1)
            for a in (0, 1)
        },
        output={(s, a): s for s in (0, 1) for a in (0, 1)},
        initial=(0,),
    )


def latch_immediate01() -> MealyMachine:
    """Two-state immediate latch: input 1 sets absorbing state 1 and emits 1 at once.

    Transition is OR-latch; output is state OR input.  A single first-step
    input change flips every output symbol, so A_T = T for every T >= 1.
    """
    transition = {
        (s, a): (1 if (s == 1 or a == 1) else 0)
        for s in (0, 1)
        for a in (0, 1)
    }
    return MealyMachine(
        name="R_latch_immediate01",
        states=(0, 1),
        inputs=(0, 1),
        outputs=(0, 1),
        transition=transition,
        output=dict(transition),
        initial=(0,),
    )


def window_parity(m: int) -> MealyMachine:
    """Moving parity over the last m+1 inputs (state stores last m inputs).

    States are ``m``-bit tuples (initial all-zero tuple).  On input ``a`` at
    state ``(b_1,...,b_m)`` output is ``a XOR b_1 XOR ... XOR b_m`` and the
    next state shifts left appending ``a``.  Thus a single input coordinate
    influences at most ``m+1`` output positions.
    """
    if m < 1:
        raise ValueError("m must be >= 1")
    import itertools

    states = tuple(itertools.product((0, 1), repeat=m))
    init_state = (0,) * m
    transition: dict[tuple[Any, Any], Any] = {}
    output: dict[tuple[Any, Any], Any] = {}
    for state in states:
        for a in (0, 1):
            parity = a
            for bit in state:
                parity ^= bit
            output[(state, a)] = parity
            transition[(state, a)] = state[1:] + (a,)
    return MealyMachine(
        name=f"R_window_parity_m{m}",
        states=states,
        inputs=(0, 1),
        outputs=(0, 1),
        transition=transition,
        output=output,
        initial=(init_state,),
    )


# ---------------------------------------------------------------------------
# Replacement machines (used inside Candidates relative to a base region)
# ---------------------------------------------------------------------------


def init1_then_zero_machine() -> MealyMachine:
    """Two-state machine: output 1 on first input, then output 0 forever.

    Replacement for ``const0_single_input``: on the unary fixed word it emits
    ``1,0,0,...`` while the base machine emits ``0,0,0,...``.
    """
    return MealyMachine(
        name="R_init1_then_zero",
        states=(0, 1),
        inputs=(0,),
        outputs=(0, 1),
        transition={(0, 0): 1, (1, 0): 1},
        output={(0, 0): 1, (1, 0): 0},
        initial=(0,),
    )


def first_one_then_wire_machine() -> MealyMachine:
    """Two-state machine: first output is 1, then output follows the input.

    On ``w_0 = 0^T`` it differs from ``wire01`` at the first symbol only; on
    ``w_1 = 10^{T-1}`` it agrees with the wire on every symbol.
    """
    transition: dict[tuple[Any, Any], Any] = {}
    output: dict[tuple[Any, Any], Any] = {}
    for a in (0, 1):
        output[(0, a)] = 1
        transition[(0, a)] = 1
        output[(1, a)] = a
        transition[(1, a)] = 1
    return MealyMachine(
        name="R_first_one_then_wire",
        states=(0, 1),
        inputs=(0, 1),
        outputs=(0, 1),
        transition=transition,
        output=output,
        initial=(0,),
    )


def candidate_for(
    region: MealyMachine,
    machine: MealyMachine,
    name: str | None = None,
    initial_map: dict[Hashable, Hashable] | None = None,
) -> Candidate:
    """Build a Candidate for ``region`` with initial map defaulting to rank 0."""
    if initial_map is None:
        initial_map = {s0: machine.initial[0] for s0 in region.initial}
    if name is None:
        name = f"{region.name}_by_{machine.name}"
    return Candidate(name=name, machine=machine, initial_map=initial_map)


def const01_candidate(region: MealyMachine, value: Hashable) -> Candidate:
    return candidate_for(
        region,
        const01(value),
        name=f"const_{value!r}_{region.name}",
        initial_map={s0: 0 for s0 in region.initial},
    )


def wire01_candidate(region: MealyMachine) -> Candidate:
    return candidate_for(
        region,
        wire01(),
        name=f"wire_by_{region.name}",
        initial_map={s0: 0 for s0 in region.initial},
    )


def not01_candidate(region: MealyMachine) -> Candidate:
    return candidate_for(
        region,
        not01(),
        name=f"not_by_{region.name}",
        initial_map={s0: 0 for s0 in region.initial},
    )


def parity_map_candidate(region: MealyMachine) -> Candidate:
    return candidate_for(
        region,
        parity_map_machine(),
        name=f"parity_map_by_{region.name}",
        initial_map={s0: 0 for s0 in region.initial},
    )


# ---------------------------------------------------------------------------
# Feedback environments
# ---------------------------------------------------------------------------


def feedback_latch_env() -> Environment:
    """Two-state environment that latches on component output 1.

    Q={0,1}, U={0}, X={0,1}, Y={0,1}, O={0,1}, initial q=0.
    omega(q,u)=q; eta(q,u,y)=1 iff q=1 or y=1; nu(q,u,y)=eta(q,u,y).
    Thus external observation is the post-update latch state.
    """
    eta = {
        (q, u, y): (1 if (q == 1 or y == 1) else 0)
        for q in (0, 1)
        for u in (0,)
        for y in (0, 1)
    }
    return Environment(
        name="E_feedback_latch",
        states=(0, 1),
        external_inputs=(0,),
        external_outputs=(0, 1),
        interface_inputs=(0, 1),
        interface_outputs=(0, 1),
        transition=eta,
        interface_output={(q, u): q for q in (0, 1) for u in (0,)},
        observation=eta,
        initial=(0,),
    )


def feedback_mask_env() -> Environment:
    """One-state environment that always emits interface input 1 and observes y."""
    return Environment(
        name="E_feedback_mask",
        states=(0,),
        external_inputs=(0,),
        external_outputs=(0, 1),
        interface_inputs=(0, 1),
        interface_outputs=(0, 1),
        transition={(0, 0, y): 0 for y in (0, 1)},
        interface_output={(0, 0): 1},
        observation={(0, 0, y): y for y in (0, 1)},
        initial=(0,),
    )


def feedback_symmetric_env() -> Environment:
    """Two-state symmetric feedback environment with joint input-output observation.

    Q={0,1}, U={0,1}, X={0,1}, Y={0,1}, O={0,1}, initial q=0.
    omega(q,u)=u XOR q; eta(q,u,y)=y; nu(q,u,y)=1 iff y == (u XOR q).
    """
    return Environment(
        name="E_feedback_symmetric",
        states=(0, 1),
        external_inputs=(0, 1),
        external_outputs=(0, 1),
        interface_inputs=(0, 1),
        interface_outputs=(0, 1),
        transition={
            (q, u, y): y for q in (0, 1) for u in (0, 1) for y in (0, 1)
        },
        interface_output={(q, u): u ^ q for q in (0, 1) for u in (0, 1)},
        observation={
            (q, u, y): (1 if y == (u ^ q) else 0)
            for q in (0, 1)
            for u in (0, 1)
            for y in (0, 1)
        },
        initial=(0,),
    )
