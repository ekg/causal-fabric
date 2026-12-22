"""Small exact finite-state fixtures for Round 4 lane 1 (response-equality collapse).

All objects are deterministic finite Mealy machines/environments, so every
claim computed from them is exact.
"""

from __future__ import annotations

from typing import Hashable

from experiments.contextual_theory.model import Environment, MealyMachine


# ---------------------------------------------------------------------------
# Environments
# ---------------------------------------------------------------------------

def empty_fixed0_env() -> Environment:
    """One-state environment: emits interface input 0; observes a constant."""
    I = (0,)
    A = (0, 1)
    B = (0, 1)
    q = 0
    return Environment(
        name="E_empty_fixed0",
        states=(q,),
        external_inputs=I,
        external_outputs=(0,),
        interface_inputs=A,
        interface_outputs=B,
        transition={(q, i, b): q for i in I for b in B},
        interface_output={(q, i): 0 for i in I},
        observation={(q, i, b): 0 for i in I for b in B},
        initial=(q,),
    )


def full_env() -> Environment:
    """Fully distinguishing singleton context: external input=interface input, output=b."""
    A = (0, 1)
    B = (0, 1)
    q = 0
    return Environment(
        name="E_full",
        states=(q,),
        external_inputs=A,
        external_outputs=B,
        interface_inputs=A,
        interface_outputs=B,
        transition={(q, i, b): q for i in A for b in B},
        interface_output={(q, i): i for i in A},
        observation={(q, i, b): b for i in A for b in B},
        initial=(q,),
    )


def phase_mask_env() -> Environment:
    """Two-phase environment: observes b on even steps, ignores b on odd steps."""
    Q = (0, 1)
    I = (0, 1)
    A = (0, 1)
    B = (0, 1)
    return Environment(
        name="E_phase_mask",
        states=Q,
        external_inputs=I,
        external_outputs=(0, 1),
        interface_inputs=A,
        interface_outputs=B,
        transition={(q, i, b): 1 - q for q in Q for i in I for b in B},
        interface_output={(q, i): i for q in Q for i in I},
        observation={
            (0, i, b): b for i in I for b in B
        } | {
            (1, i, b): 0 for i in I for b in B
        },
        initial=(0,),
    )


def parity_coarse_single_env() -> Environment:
    """Singleton open-loop context with fixed input 0 and parity output observation."""
    q = 0
    I = (0,)
    A = (0,)
    B = (0, 1, 2, 3)
    O = (0, 1)
    return Environment(
        name="E_parity_coarse_single",
        states=(q,),
        external_inputs=I,
        external_outputs=O,
        interface_inputs=A,
        interface_outputs=B,
        transition={(q, i, b): q for i in I for b in B},
        interface_output={(q, i): 0 for i in I},
        observation={(q, i, b): b % 2 for i in I for b in B},
        initial=(q,),
    )


def multi_init_env() -> Environment:
    """Two possible hidden environment initial states q0/q1 and one external input.

    From q0 the interface receives a=0 and b is observed; from q1 it receives
    a=1 and b is observed.  Both q states are declared initial.
    """
    Q = ("q0", "q1")
    I = (0,)
    A = (0, 1)
    B = (0, 1)
    return Environment(
        name="E_multi_init",
        states=Q,
        external_inputs=I,
        external_outputs=(0, 1),
        interface_inputs=A,
        interface_outputs=B,
        transition={(q, i, b): q for q in Q for i in I for b in B},
        interface_output={("q0", 0): 0, ("q1", 0): 1},
        observation={(q, i, b): b for q in Q for i in I for b in B},
        initial=Q,
    )


# ---------------------------------------------------------------------------
# Regions
# ---------------------------------------------------------------------------

def const0_1state() -> MealyMachine:
    A = (0, 1)
    B = (0, 1)
    return MealyMachine(
        name="R_const0_1state",
        states=(0,),
        inputs=A,
        outputs=B,
        transition={(0, a): 0 for a in A},
        output={(0, a): 0 for a in A},
        initial=(0,),
    )


def toggle_unusedport() -> MealyMachine:
    """a=0 toggles states with output 0; unused a=1 reveals the state."""
    A = (0, 1)
    B = (0, 1)
    transition: dict[tuple[Hashable, Hashable], Hashable] = {}
    output: dict[tuple[Hashable, Hashable], Hashable] = {}
    for s in (0, 1):
        transition[(s, 0)] = 1 - s
        output[(s, 0)] = 0
        transition[(s, 1)] = s
        output[(s, 1)] = s
    return MealyMachine(
        name="R_toggle_unusedport",
        states=(0, 1),
        inputs=A,
        outputs=B,
        transition=transition,
        output=output,
        initial=(0,),
    )


def toggle_visible() -> MealyMachine:
    """Toggles state every step regardless of input, outputting the state."""
    A = (0, 1)
    B = (0, 1)
    transition = {(s, a): 1 - s for s in (0, 1) for a in A}
    output = {(s, a): s for s in (0, 1) for a in A}
    return MealyMachine(
        name="R_toggle_visible",
        states=(0, 1),
        inputs=A,
        outputs=B,
        transition=transition,
        output=output,
        initial=(0,),
    )


def parity2() -> MealyMachine:
    """2-cycle with full outputs 0,1 (parities 0,1), fixed input 0."""
    return MealyMachine(
        name="R_parity2",
        states=(0, 1),
        inputs=(0,),
        outputs=(0, 1, 2, 3),
        transition={(0, 0): 1, (1, 0): 0},
        output={(0, 0): 0, (1, 0): 1},
        initial=(0,),
    )


def parity4() -> MealyMachine:
    """4-cycle with full outputs 0,1,2,3; parity observation matches parity2."""
    return MealyMachine(
        name="R_parity4",
        states=(0, 1, 2, 3),
        inputs=(0,),
        outputs=(0, 1, 2, 3),
        transition={(0, 0): 1, (1, 0): 2, (2, 0): 3, (3, 0): 0},
        output={(0, 0): 0, (1, 0): 1, (2, 0): 2, (3, 0): 3},
        initial=(0,),
    )


def two_consts() -> MealyMachine:
    """Two self-loops with constant outputs 0 and 1; declared initial is {0}."""
    A = (0, 1)
    B = (0, 1)
    return MealyMachine(
        name="R_two_consts",
        states=(0, 1),
        inputs=A,
        outputs=B,
        transition={(s, a): s for s in (0, 1) for a in A},
        output={(s, a): s for s in (0, 1) for a in A},
        initial=(0,),
    )


def delayed_switch() -> MealyMachine:
    """Under a=0 stays in state 0 (all outputs 0); under a=1 goes 0->1 (out 0 then 1)."""
    A = (0, 1)
    B = (0, 1)
    return MealyMachine(
        name="R_delayed_switch",
        states=(0, 1),
        inputs=A,
        outputs=B,
        transition={
            (0, 0): 0, (0, 1): 1,
            (1, 0): 1, (1, 1): 1,
        },
        output={
            (0, 0): 0, (0, 1): 0,
            (1, 0): 1, (1, 1): 1,
        },
        initial=(0,),
    )


def delay2_region() -> MealyMachine:
    """Outputs 0,0,1,1,... regardless of input (3-state delay)."""
    A = (0, 1)
    B = (0, 1)
    return MealyMachine(
        name="R_delay2",
        states=(0, 1, 2),
        inputs=A,
        outputs=B,
        transition={(s, a): (1 if s == 0 else 2) for s in (0, 1, 2) for a in A},
        output={(s, a): (0 if s in (0, 1) else 1) for s in (0, 1, 2) for a in A},
        initial=(0,),
    )


def not_a_region() -> MealyMachine:
    """One state outputting 1 on input 0 and 0 on input 1."""
    return MealyMachine(
        name="R_not_a",
        states=(0,),
        inputs=(0, 1),
        outputs=(0, 1),
        transition={(0, 0): 0, (0, 1): 0},
        output={(0, 0): 1, (0, 1): 0},
        initial=(0,),
    )


def parity_accumulate() -> MealyMachine:
    """Two-state cumulative-parity machine: y_t=s_t XOR a_t and s_{t+1}=s_t XOR a_t."""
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


def with_initial(region: MealyMachine, initial: tuple[Hashable, ...], name_suffix: str) -> MealyMachine:
    """Copy a region with a different declared initial set."""
    return MealyMachine(
        name=f"{region.name}_{name_suffix}",
        states=region.states,
        inputs=region.inputs,
        outputs=region.outputs,
        transition=region.transition,
        output=region.output,
        initial=initial,
    )
