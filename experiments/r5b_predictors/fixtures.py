"""Named exact finite fixtures and context panel for Round 5B lane 1."""

from __future__ import annotations

from typing import Any, Hashable, Mapping

from experiments.context4_partial.semantics import (
    DC,
    MealyMachine,
    PartialObservationContext,
)

# ---------------------------------------------------------------------------
# Context panel over binary interface A = B = {0, 1}
# ---------------------------------------------------------------------------


def binary_context(
    name: str,
    allowed_inputs: tuple[int, ...],
    observation_map: Mapping[Hashable, Any],
) -> PartialObservationContext:
    return PartialObservationContext(
        name=name,
        allowed_inputs=allowed_inputs,
        observation_map=dict(observation_map),
    )


def binary_context_panel() -> tuple[PartialObservationContext, ...]:
    """Deterministic declared context panel for the exhaustive small domain."""
    return (
        binary_context("E_full", (0, 1), {0: 0, 1: 1}),
        binary_context("E_fixed0", (0,), {0: 0, 1: 1}),
        binary_context("E_dc1_all", (0, 1), {0: 0, 1: DC}),
        binary_context("E_const_all", (0, 1), {0: 0, 1: 0}),
        binary_context("E_dc_all", (0, 1), {0: DC, 1: DC}),
        binary_context("E_fixed0_dc1", (0,), {0: 0, 1: DC}),
    )


# ---------------------------------------------------------------------------
# Distributional vs pointwise witness (Round 4 lane 1 fixtures)
# ---------------------------------------------------------------------------


def r_not_a() -> MealyMachine:
    """One state: outputs 1 on input 0 and 0 on input 1."""
    return MealyMachine(
        name="R_not_a",
        states=(0,),
        inputs=(0, 1),
        outputs=(0, 1),
        transition={(0, 0): 0, (0, 1): 0},
        output={(0, 0): 1, (0, 1): 0},
        initial=(0,),
    )


def r_parity_accumulate() -> MealyMachine:
    """Two states: y_t = s_t XOR a_t, s_{t+1} = s_t XOR a_t."""
    return MealyMachine(
        name="R_parity_accumulate",
        states=(0, 1),
        inputs=(0, 1),
        outputs=(0, 1),
        transition={(s, a): s ^ a for s in (0, 1) for a in (0, 1)},
        output={(s, a): s ^ a for s in (0, 1) for a in (0, 1)},
        initial=(0,),
    )


# ---------------------------------------------------------------------------
# Quotient-relative witness pair (Round 4 lane 1)
# ---------------------------------------------------------------------------


def coarse_parity_context() -> PartialObservationContext:
    return PartialObservationContext(
        name="E_parity_coarse",
        allowed_inputs=(0,),
        observation_map={0: 0, 1: 1, 2: 0, 3: 1},
    )


def r_parity2() -> MealyMachine:
    return MealyMachine(
        name="R_parity2",
        states=(0, 1),
        inputs=(0,),
        outputs=(0, 1, 2, 3),
        transition={(0, 0): 1, (1, 0): 0},
        output={(0, 0): 0, (1, 0): 1},
        initial=(0,),
    )


def r_parity4() -> MealyMachine:
    return MealyMachine(
        name="R_parity4",
        states=(0, 1, 2, 3),
        inputs=(0,),
        outputs=(0, 1, 2, 3),
        transition={(0, 0): 1, (1, 0): 2, (2, 0): 3, (3, 0): 0},
        output={(s, 0): s for s in (0, 1, 2, 3)},
        initial=(0,),
    )


# ---------------------------------------------------------------------------
# Free-DC non-partition witness S3 (Round 4 lane 2)
# ---------------------------------------------------------------------------


def r_s3() -> MealyMachine:
    return MealyMachine(
        name="R_s3",
        states=(0, 1, 2),
        inputs=("a",),
        outputs=(0, 1, 2),
        transition={(0, "a"): 0, (1, "a"): 2, (2, "a"): 1},
        output={(0, "a"): 2, (1, "a"): 0, (2, "a"): 1},
        initial=(0, 1),
    )


def e_s3() -> PartialObservationContext:
    return PartialObservationContext(
        name="E_s3",
        allowed_inputs=("a",),
        observation_map={0: 0, 1: 1, 2: DC},
    )


# ---------------------------------------------------------------------------
# Delay family: fixed-horizon indistinguishable, unbounded cost
# ---------------------------------------------------------------------------


def delay_region(k: int) -> MealyMachine:
    """Outputs 0 for the first k-1 steps, then 1 forever; k states."""
    if k < 1:
        raise ValueError("delay length k must be >= 1")
    states = tuple(range(k))
    trans = {}
    out = {}
    for s in states:
        for a in (0, 1):
            if s < k - 1:
                trans[(s, a)] = s + 1
                out[(s, a)] = 0
            else:
                trans[(s, a)] = s
                out[(s, a)] = 1
    return MealyMachine(
        name=f"R_delay_k{k}",
        states=states,
        inputs=(0, 1),
        outputs=(0, 1),
        transition=trans,
        output=out,
        initial=(0,),
    )
