"""Named witnesses for Round 7 lane 2: Round-6 machines and small CA blocks.

All sources are exact finite deterministic Mealy machines converted to
no-clock interface transducers (singleton dummy clock alphabet ``(0,)``).
The CA-block convention matches ``experiments.contextual_ca.core``:
state integer bits are cells, boundary code is ``2*L + R``, and the output is
``trace_label`` of the current block before the update.
"""

from __future__ import annotations

from typing import Any, Hashable, Sequence

from experiments.contextual_ca.core import (
    block_step,
    ring_observation,
    ring_step_global,
    trace_label,
)
from experiments.contextual_theory.model import MealyMachine
from experiments.round6_invariant.witnesses import (
    bit_equal_state_gap_witness,
    branch_hidden_phase,
    chain_family,
    product_phase_family,
    single_input_three_state_witness,
    split_residual_q_achieved,
    toggle_two_phase,
)
from experiments.round7_clockfree_models.core import (
    InterfaceTransducer,
    from_mealy,
)


# ---------------------------------------------------------------------------
# Round-6 witnesses
# ---------------------------------------------------------------------------

def round6_toggle_two_phase() -> InterfaceTransducer:
    return from_mealy(toggle_two_phase())


def round6_branch_hidden_phase() -> InterfaceTransducer:
    return from_mealy(branch_hidden_phase())


def round6_single_input_three_state() -> InterfaceTransducer:
    return from_mealy(single_input_three_state_witness())


def round6_split_residual_q_achieved() -> InterfaceTransducer:
    return from_mealy(split_residual_q_achieved())


def round6_bit_equal_state_gap() -> InterfaceTransducer:
    return from_mealy(bit_equal_state_gap_witness())


def round6_chain_family(horizon: int) -> InterfaceTransducer:
    return from_mealy(chain_family(horizon))


def round6_product_phase_family(horizon: int, q: int) -> InterfaceTransducer:
    return from_mealy(product_phase_family(horizon, q))


# ---------------------------------------------------------------------------
# Small CA blocks
# ---------------------------------------------------------------------------

def open_ca_block(
    rule: int,
    width: int,
    observation: str,
    initial: Sequence[int] | None = None,
    *,
    name: str | None = None,
) -> MealyMachine:
    """Open radius-one CA block as a Mealy machine with boundary input."""
    if width < 1:
        raise ValueError("width must be positive")
    states = tuple(range(1 << width))
    inputs = (0, 1, 2, 3)
    output_values = tuple(sorted({trace_label(x, width, observation) for x in states}))
    transition = {
        (x, b): block_step(rule, width, x, b)
        for x in states
        for b in inputs
    }
    output = {
        (x, b): trace_label(x, width, observation)
        for x in states
        for b in inputs
    }
    initials = states if initial is None else tuple(sorted(set(int(x) for x in initial)))
    return MealyMachine(
        name=name or f"ca_open_r{rule}_w{width}_{observation}_init{list(initials)}",
        states=states,
        inputs=inputs,
        outputs=output_values,
        transition=transition,
        output=output,
        initial=initials,
    )


def ring_ca_block(
    rule: int,
    size: int,
    observation: str,
    initial: Sequence[int] | None = None,
    *,
    name: str | None = None,
) -> MealyMachine:
    """Closed periodic ring CA as an input-free Mealy machine."""
    if size < 1:
        raise ValueError("size must be positive")
    states = tuple(range(1 << size))
    positions = set(range(size))
    rules = [rule] * size
    output_values = tuple(
        sorted({ring_observation(x, size, observation) for x in states})
    )
    transition = {
        (x, 0): ring_step_global(x, size, rules, positions)
        for x in states
    }
    output = {
        (x, 0): ring_observation(x, size, observation)
        for x in states
    }
    initials = states if initial is None else tuple(sorted(set(int(x) for x in initial)))
    return MealyMachine(
        name=name or f"ca_ring_r{rule}_N{size}_{observation}_init{list(initials)}",
        states=states,
        inputs=(0,),
        outputs=output_values,
        transition=transition,
        output=output,
        initial=initials,
    )


def open_ca_blocks() -> list[tuple[str, InterfaceTransducer, int, dict[str, Any]]]:
    """Selected small CA block witnesses with interesting model separations."""
    specs = [
        (
            "ca_r51_w1_pair_T2",
            open_ca_block(51, 1, "pair", (0,)),
            2,
            {"rule": 51, "width": 1, "observation": "pair", "initial": [0]},
        ),
        (
            "ca_r51_w1_pair_T3",
            open_ca_block(51, 1, "pair", (0,)),
            3,
            {"rule": 51, "width": 1, "observation": "pair", "initial": [0]},
        ),
        (
            "ca_r255_w1_pair_T2",
            open_ca_block(255, 1, "pair", (0,)),
            2,
            {"rule": 255, "width": 1, "observation": "pair", "initial": [0]},
        ),
        (
            "ca_r0_w1_pair_T2_init1",
            open_ca_block(0, 1, "pair", (1,)),
            2,
            {"rule": 0, "width": 1, "observation": "pair", "initial": [1]},
        ),
        (
            "ca_r249_w2_pair_T3",
            open_ca_block(249, 2, "pair", (0,)),
            3,
            {"rule": 249, "width": 2, "observation": "pair", "initial": [0]},
        ),
        (
            "ca_r255_w2_pair_T3_init01",
            open_ca_block(255, 2, "pair", (0, 1)),
            3,
            {"rule": 255, "width": 2, "observation": "pair", "initial": [0, 1]},
        ),
        (
            "ca_r231_w2_pair_T3",
            open_ca_block(231, 2, "pair", (0,)),
            3,
            {"rule": 231, "width": 2, "observation": "pair", "initial": [0]},
        ),
    ]
    out = []
    for name, mealy, horizon, meta in specs:
        source = from_mealy(mealy, name=name)
        out.append((name, source, horizon, {**meta, "mealy": mealy}))
    return out


def round6_catalog() -> list[tuple[str, InterfaceTransducer, int, dict[str, Any]]]:
    """Selected Round-6 witnesses across the separation regimes."""
    specs: list[tuple[str, InterfaceTransducer, int, dict[str, Any]]] = [
        ("toggle_two_phase_T2", round6_toggle_two_phase(), 2, {}),
        ("toggle_two_phase_T3", round6_toggle_two_phase(), 3, {}),
        ("branch_hidden_phase_T2", round6_branch_hidden_phase(), 2, {}),
        ("branch_hidden_phase_T3", round6_branch_hidden_phase(), 3, {}),
        (
            "single_input_three_state_T2",
            round6_single_input_three_state(),
            2,
            {},
        ),
        (
            "split_residual_q_achieved_T3",
            round6_split_residual_q_achieved(),
            3,
            {},
        ),
        ("bit_equal_state_gap_T2", round6_bit_equal_state_gap(), 2, {}),
    ]
    for T in (2, 3, 4, 5, 8):
        specs.append(
            (
                f"chain_family_T{T}",
                round6_chain_family(T),
                T,
                {"family": "chain", "T": T},
            )
        )
    for T, q in ((2, 2), (2, 3), (3, 2)):
        specs.append(
            (
                f"product_phase_T{T}_q{q}",
                round6_product_phase_family(T, q),
                T,
                {"family": "product_phase", "T": T, "q": q},
            )
        )
    return specs
