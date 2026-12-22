"""Exact finite fixtures for Round 5B lane 3 (approximate contextual minimization)."""

from __future__ import annotations

import itertools
from typing import Any, Hashable

from experiments.contextual_theory.model import Environment, MealyMachine

from .model import Candidate


# ---------------------------------------------------------------------------
# Environments
# ---------------------------------------------------------------------------


def full_env(inputs: tuple[Hashable, ...], outputs: tuple[Hashable, ...]) -> Environment:
    """Singleton open-loop environment exposing every interface input and output."""
    q = 0
    return Environment(
        name=f"E_full_{inputs}_{outputs}",
        states=(q,),
        external_inputs=tuple(inputs),
        external_outputs=tuple(outputs),
        interface_inputs=tuple(inputs),
        interface_outputs=tuple(outputs),
        transition={(q, u, y): q for u in inputs for y in outputs},
        interface_output={(q, u): u for u in inputs},
        observation={(q, u, y): y for u in inputs for y in outputs},
        initial=(q,),
    )


def fixed_input_env(
    interface_input: Hashable,
    outputs: tuple[Hashable, ...],
    external_inputs: tuple[Hashable, ...] = (0,),
    name: str | None = None,
) -> Environment:
    """Singleton environment emitting one fixed interface input and observing raw output."""
    q = 0
    return Environment(
        name=name or f"E_fixed_{interface_input!r}",
        states=(q,),
        external_inputs=tuple(external_inputs),
        external_outputs=tuple(outputs),
        interface_inputs=(interface_input,),
        interface_outputs=tuple(outputs),
        transition={(q, u, y): q for u in external_inputs for y in outputs},
        interface_output={(q, u): interface_input for u in external_inputs},
        observation={(q, u, y): y for u in external_inputs for y in outputs},
        initial=(q,),
    )


# ---------------------------------------------------------------------------
# Regions
# ---------------------------------------------------------------------------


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


def toggler_autonomous() -> MealyMachine:
    """Two-state autonomous toggler, output = current state, fixed interface input 0."""
    return MealyMachine(
        name="R_toggler_autonomous",
        states=(0, 1),
        inputs=(0,),
        outputs=(0, 1),
        transition={(s, 0): 1 - s for s in (0, 1)},
        output={(s, 0): s for s in (0, 1)},
        initial=(0,),
    )


def pulse_then_zero() -> MealyMachine:
    """Three-state region with deterministic output sequence 0,1,0,0,0,... under input 0."""
    return MealyMachine(
        name="R_pulse_then_zero",
        states=(0, 1, 2),
        inputs=(0,),
        outputs=(0, 1),
        transition={(0, 0): 1, (1, 0): 2, (2, 0): 2},
        output={(0, 0): 0, (1, 0): 1, (2, 0): 0},
        initial=(0,),
    )


def latch() -> MealyMachine:
    """Two-state latch driven by interface symbols {0,1}; 1 sets an absorbing output state."""
    A = (0, 1)
    B = (0, 1)
    return MealyMachine(
        name="R_latch",
        states=(0, 1),
        inputs=A,
        outputs=B,
        transition={(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 1},
        output={(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 1},
        initial=(0,),
    )


def wire() -> MealyMachine:
    """One-state identity wire: output equals current interface input."""
    A = (0, 1)
    return MealyMachine(
        name="R_wire",
        states=(0,),
        inputs=A,
        outputs=A,
        transition={(0, a): 0 for a in A},
        output={(0, a): a for a in A},
        initial=(0,),
    )


def cycle4(initial: tuple[Hashable, ...] = (0,)) -> MealyMachine:
    """Four-state cycle on outputs 0,1,2,3 under fixed interface input 0."""
    return MealyMachine(
        name=f"R_cycle4_init{initial}",
        states=(0, 1, 2, 3),
        inputs=(0,),
        outputs=(0, 1, 2, 3),
        transition={(s, 0): (s + 1) % 4 for s in (0, 1, 2, 3)},
        output={(s, 0): s for s in (0, 1, 2, 3)},
        initial=initial,
    )


def cycle3_markov() -> MealyMachine:
    """Three-state cyclic counter: input 1 advances mod 3, output = current state."""
    A = (0, 1)
    return MealyMachine(
        name="R_cycle3_markov",
        states=(0, 1, 2),
        inputs=A,
        outputs=(0, 1, 2),
        transition={(s, a): (s + a) % 3 for s in (0, 1, 2) for a in A},
        output={(s, a): s for s in (0, 1, 2) for a in A},
        initial=(0,),
    )


# ---------------------------------------------------------------------------
# Replacement helpers
# ---------------------------------------------------------------------------


def const_zero_candidate(region: MealyMachine, name: str = "const0") -> Candidate:
    """One-state replacement emitting 0 on every interface input."""
    one = MealyMachine(
        name=name,
        states=(0,),
        inputs=tuple(region.inputs),
        outputs=tuple(region.outputs),
        transition={(0, a): 0 for a in region.inputs},
        output={(0, a): 0 for a in region.inputs},
        initial=(0,),
    )
    return Candidate(
        name=name,
        machine=one,
        initial_map={s0: 0 for s0 in region.initial},
    )


def identity_candidate(region: MealyMachine, name: str | None = None) -> Candidate:
    return Candidate(
        name=name or f"identity_{region.name}",
        machine=MealyMachine(
            name=f"{region.name}_identity",
            states=tuple(region.states),
            inputs=tuple(region.inputs),
            outputs=tuple(region.outputs),
            transition=dict(region.transition),
            output=dict(region.output),
            initial=(region.initial[0],),
        ),
        initial_map={s0: s0 for s0 in region.initial},
    )


def one_state_candidates(region: MealyMachine) -> list[Candidate]:
    """All one-state replacements for a region whose declared initial set is mapped to 0."""
    A = tuple(region.inputs)
    B = tuple(region.outputs)
    result: list[Candidate] = []
    for values in itertools.product(B, repeat=len(A)):
        lam = dict(zip(A, values))
        machine = MealyMachine(
            name=f"one_state_{values}",
            states=(0,),
            inputs=A,
            outputs=B,
            transition={(0, a): 0 for a in A},
            output={(0, a): lam[a] for a in A},
            initial=(0,),
        )
        result.append(
            Candidate(
                name=f"one_state_{values}",
                machine=machine,
                initial_map={s0: 0 for s0 in region.initial},
            )
        )
    return result


def enumerate_two_state_regions() -> list[MealyMachine]:
    """All 768 two-state tables on A=B={0,1} with all three nonempty initial sets."""
    A = (0, 1)
    B = (0, 1)
    cells = [(s, a) for s in (0, 1) for a in A]
    regions: list[MealyMachine] = []
    for next_vals in itertools.product((0, 1), repeat=len(cells)):
        for out_vals in itertools.product(B, repeat=len(cells)):
            trans = {cells[k]: next_vals[k] for k in range(len(cells))}
            outs = {cells[k]: out_vals[k] for k in range(len(cells))}
            for init in ((0,), (1,), (0, 1)):
                regions.append(
                    MealyMachine(
                        name=f"two_state_{next_vals}_{out_vals}_init_{init}",
                        states=(0, 1),
                        inputs=A,
                        outputs=B,
                        transition=trans,
                        output=outs,
                        initial=init,
                    )
                )
    return regions


def enumerate_three_state_one_input_regions() -> list[MealyMachine]:
    """All 216 three-state A=(0,), B=(0,1) tables with initial=(0,)."""
    B = (0, 1)
    cells = [(s, 0) for s in (0, 1, 2)]
    regions: list[MealyMachine] = []
    for next_vals in itertools.product((0, 1, 2), repeat=3):
        for out_vals in itertools.product(B, repeat=3):
            regions.append(
                MealyMachine(
                    name=f"three_state_{next_vals}_{out_vals}",
                    states=(0, 1, 2),
                    inputs=(0,),
                    outputs=B,
                    transition={cells[k]: next_vals[k] for k in range(3)},
                    output={cells[k]: out_vals[k] for k in range(3)},
                    initial=(0,),
                )
            )
    return regions
