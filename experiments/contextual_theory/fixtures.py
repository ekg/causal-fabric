"""Small exact fixtures for contextual transducer theory (lane 1).

The canonical shared fixture is a 4-state affine Mealy region coupled to a
1-state environment that observes one linear parity of its 4-symbol output.
It is deliberately tiny so other lanes can reproduce it from the JSON tables.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Hashable

from .linear import AffineMachine
from .model import Environment, MealyMachine


# ---------------------------------------------------------------------------
# Environment builders
# ---------------------------------------------------------------------------

def empty_environment(
    interface_inputs: tuple[Hashable, ...],
    interface_outputs: tuple[Hashable, ...],
    fixed_input: Hashable,
    external_inputs: tuple[Hashable, ...] = (0,),
    external_outputs: tuple[Hashable, ...] = (0,),
    observation_value: Hashable = 0,
) -> Environment:
    """Environment that observes nothing and emits one fixed interface input."""
    if fixed_input not in interface_inputs:
        raise ValueError("fixed_input must be in interface_inputs")
    q = 0
    return Environment(
        name=f"E_empty_fixed_{fixed_input}",
        states=(q,),
        external_inputs=external_inputs,
        external_outputs=external_outputs,
        interface_inputs=interface_inputs,
        interface_outputs=interface_outputs,
        transition={(q, i, b): q for i in external_inputs for b in interface_outputs},
        interface_output={(q, i): fixed_input for i in external_inputs},
        observation={(q, i, b): observation_value for i in external_inputs for b in interface_outputs},
        initial=(q,),
    )


def full_environment(
    interface_inputs: tuple[Hashable, ...],
    interface_outputs: tuple[Hashable, ...],
) -> Environment:
    """Fully distinguishing context: external input = R input, output = R output."""
    q = 0
    return Environment(
        name="E_full",
        states=(q,),
        external_inputs=tuple(interface_inputs),
        external_outputs=tuple(interface_outputs),
        interface_inputs=tuple(interface_inputs),
        interface_outputs=tuple(interface_outputs),
        transition={(q, i, b): q for i in interface_inputs for b in interface_outputs},
        interface_output={(q, i): i for i in interface_inputs},
        observation={(q, i, b): b for i in interface_inputs for b in interface_outputs},
        initial=(q,),
    )


def fixed_input_observe_environment(
    interface_inputs: tuple[Hashable, ...],
    interface_outputs: tuple[Hashable, ...],
    fixed_input: Hashable,
    external_inputs: tuple[Hashable, ...] = (0,),
) -> Environment:
    """Environment emitting one fixed input and observing the full R output."""
    if fixed_input not in interface_inputs:
        raise ValueError("fixed_input must be in interface_inputs")
    q = 0
    return Environment(
        name=f"E_fixed_{fixed_input}_observe",
        states=(q,),
        external_inputs=external_inputs,
        external_outputs=tuple(interface_outputs),
        interface_inputs=interface_inputs,
        interface_outputs=interface_outputs,
        transition={(q, i, b): q for i in external_inputs for b in interface_outputs},
        interface_output={(q, i): fixed_input for i in external_inputs},
        observation={(q, i, b): b for i in external_inputs for b in interface_outputs},
        initial=(q,),
    )


def observed_environment(
    interface_inputs: tuple[Hashable, ...],
    interface_outputs: tuple[Hashable, ...],
    observation_map: dict[Hashable, Hashable],
    allowed_inputs: tuple[Hashable, ...] | None = None,
) -> Environment:
    """Open-loop 1-state environment: emit allowed input, observe obs_map(b)."""
    allowed = tuple(interface_inputs if allowed_inputs is None else allowed_inputs)
    if not set(allowed) <= set(interface_inputs):
        raise ValueError("allowed_inputs must be in interface_inputs")
    obs_values = tuple(sorted(set(observation_map[b] for b in interface_outputs), key=repr))
    q = 0
    return Environment(
        name="E_observed",
        states=(q,),
        external_inputs=allowed,
        external_outputs=obs_values,
        interface_inputs=interface_inputs,
        interface_outputs=interface_outputs,
        transition={(q, i, b): q for i in allowed for b in interface_outputs},
        interface_output={(q, i): i for i in allowed},
        observation={(q, i, b): observation_map[b] for i in allowed for b in interface_outputs},
        initial=(q,),
    )


def toggle_environment(
    interface_inputs: tuple[Hashable, ...] = (0, 1),
    interface_outputs: tuple[Hashable, ...] = (0, 1),
) -> Environment:
    """2-state environment whose emitted input alternates, independent of b."""
    if tuple(interface_inputs) != (0, 1):
        raise ValueError("toggle_environment expects interface_inputs=(0,1)")
    q0, q1 = 0, 1
    ext_i = (0,)
    return Environment(
        name="E_toggle",
        states=(q0, q1),
        external_inputs=ext_i,
        external_outputs=tuple(interface_outputs),
        interface_inputs=tuple(interface_inputs),
        interface_outputs=tuple(interface_outputs),
        transition={(q, i, b): 1 - q for q in (q0, q1) for i in ext_i for b in interface_outputs},
        interface_output={(q, i): q for q in (q0, q1) for i in ext_i},
        observation={(q, i, b): b for q in (q0, q1) for i in ext_i for b in interface_outputs},
        initial=(q0,),
    )


def parity_feedback_environment(
    interface_inputs: tuple[Hashable, ...] = (0,),
    interface_outputs: tuple[Hashable, ...] = (0, 1),
) -> Environment:
    """Feedback environment that accumulates XOR of R outputs and exposes q.

    Interface input is always 0; q_{t+1} = q_t XOR b_t; external output is q_t
    before the update.  Thus the external trace reveals cumulative output parity
    without directly exposing b_t.
    """
    if tuple(interface_inputs) != (0,) or tuple(interface_outputs) != (0, 1):
        raise ValueError("parity_feedback_environment expects A=(0,), B=(0,1)")
    ext_i = (0,)
    return Environment(
        name="E_parity_feedback",
        states=(0, 1),
        external_inputs=ext_i,
        external_outputs=(0, 1),
        interface_inputs=(0,),
        interface_outputs=(0, 1),
        transition={(q, i, b): q ^ b for q in (0, 1) for i in ext_i for b in (0, 1)},
        interface_output={(q, i): 0 for q in (0, 1) for i in ext_i},
        observation={(q, i, b): q for q in (0, 1) for i in ext_i for b in (0, 1)},
        initial=(0,),
    )


def cross_profile_environment() -> Environment:
    """Finite-horizon environment where cross-q profiles overestimate C_arb.

    From initial q_init, external input i0/i1 emits a=0/a=1 and moves to
    q0/q1 while hiding b after the first step.  At q0 the environment always
    emits 0 and observes b; at q1 it always emits 1 and observes b.
    """
    A = (0, 1)
    B = (0, 1)
    Q = ("qi", "q0", "q1")
    I = ("i0", "i1")
    O = (0, 1)
    omega: dict[tuple[Hashable, Hashable], Hashable] = {}
    eta: dict[tuple[Hashable, Hashable, Hashable], Hashable] = {}
    nu: dict[tuple[Hashable, Hashable, Hashable], Hashable] = {}
    for i in I:
        a = 0 if i == "i0" else 1
        target = "q0" if i == "i0" else "q1"
        omega[("qi", i)] = a
        for b in B:
            eta[("qi", i, b)] = target
            nu[("qi", i, b)] = 0
    for q, a in (("q0", 0), ("q1", 1)):
        for i in I:
            omega[(q, i)] = a
            for b in B:
                eta[(q, i, b)] = q
                nu[(q, i, b)] = b
    return Environment(
        name="E_cross_profile",
        states=Q,
        external_inputs=I,
        external_outputs=O,
        interface_inputs=A,
        interface_outputs=B,
        transition=eta,
        interface_output=omega,
        observation=nu,
        initial=("qi",),
    )


# ---------------------------------------------------------------------------
# Canonical fixture
# ---------------------------------------------------------------------------

def affine_shift_region(name: str = "R_canonical") -> MealyMachine:
    """4-state affine region x' = A x + B a, y = x over GF(2)^2.

    A swaps the two state bits; B adds bit 0 when a=1.
    """
    aff = AffineMachine(
        name=name,
        n=2,
        m=1,
        p=2,
        A=((0, 1), (1, 0)),
        B=((1,), (0,)),
        c=(0, 0),
        C=((1, 0), (0, 1)),
        D=((0,), (0,)),
        d=(0, 0),
        initial=(0,),
    )
    return aff.to_mealy()


def canonical_region() -> MealyMachine:
    return affine_shift_region("R_canonical")


def canonical_environment() -> Environment:
    """1-state environment exposing parity of the two output bits."""
    B = (0, 1, 2, 3)
    obs_map = {0: 0, 1: 1, 2: 1, 3: 0}
    env = observed_environment((0, 1), B, obs_map)
    return Environment(
        name="E_canonical_parity",
        states=env.states,
        external_inputs=env.external_inputs,
        external_outputs=env.external_outputs,
        interface_inputs=env.interface_inputs,
        interface_outputs=env.interface_outputs,
        transition=env.transition,
        interface_output=env.interface_output,
        observation=env.observation,
        initial=env.initial,
    )


def fixture_to_dict(region: MealyMachine, env: Environment) -> dict[str, Any]:
    return {
        "name": "contextual_theory_canonical",
        "region": {
            "name": region.name,
            "states": list(region.states),
            "inputs": list(region.inputs),
            "outputs": list(region.outputs),
            "initial": list(region.initial),
            "transition": [[s, a, region.transition[(s, a)]] for s in region.states for a in region.inputs],
            "output": [[s, a, region.output[(s, a)]] for s in region.states for a in region.inputs],
        },
        "environment": {
            "name": env.name,
            "states": list(env.states),
            "external_inputs": list(env.external_inputs),
            "external_outputs": list(env.external_outputs),
            "interface_inputs": list(env.interface_inputs),
            "interface_outputs": list(env.interface_outputs),
            "initial": list(env.initial),
            "interface_output": [
                [q, i, env.interface_output[(q, i)]] for q in env.states for i in env.external_inputs
            ],
            "transition": [
                [q, i, b, env.transition[(q, i, b)]]
                for q in env.states
                for i in env.external_inputs
                for b in env.interface_outputs
            ],
            "observation": [
                [q, i, b, env.observation[(q, i, b)]]
                for q in env.states
                for i in env.external_inputs
                for b in env.interface_outputs
            ],
        },
    }


def machine_from_dict(data: dict[str, Any]) -> MealyMachine:
    states = tuple(data["states"])
    inputs = tuple(data["inputs"])
    outputs = tuple(data["outputs"])
    transition = {(s, a): nxt for s, a, nxt in data["transition"]}
    output = {(s, a): b for s, a, b in data["output"]}
    return MealyMachine(
        name=data["name"],
        states=states,
        inputs=inputs,
        outputs=outputs,
        transition=transition,
        output=output,
        initial=tuple(data["initial"]),
    )


def environment_from_dict(data: dict[str, Any]) -> Environment:
    states = tuple(data["states"])
    ext_in = tuple(data["external_inputs"])
    ext_out = tuple(data["external_outputs"])
    int_in = tuple(data["interface_inputs"])
    int_out = tuple(data["interface_outputs"])
    omega = {(q, i): a for q, i, a in data["interface_output"]}
    eta = {(q, i, b): qn for q, i, b, qn in data["transition"]}
    nu = {(q, i, b): o for q, i, b, o in data["observation"]}
    return Environment(
        name=data["name"],
        states=states,
        external_inputs=ext_in,
        external_outputs=ext_out,
        interface_inputs=int_in,
        interface_outputs=int_out,
        transition=eta,
        interface_output=omega,
        observation=nu,
        initial=tuple(data["initial"]),
    )


def write_fixture_json(path: Path) -> None:
    data = fixture_to_dict(canonical_region(), canonical_environment())
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def load_fixture_json(path: Path) -> tuple[MealyMachine, Environment]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return machine_from_dict(data["region"]), environment_from_dict(data["environment"])


# ---------------------------------------------------------------------------
# Explicit examples / counterexamples
# ---------------------------------------------------------------------------

def offload_region() -> MealyMachine:
    """2-state affine toggler: x' = x+1, y = 1+x+a (GF(2))."""
    aff = AffineMachine(
        name="R_offload",
        n=1,
        m=1,
        p=1,
        A=((1,),),
        B=((0,),),
        c=(1,),
        C=((1,),),
        D=((1,),),
        d=(1,),
        initial=(0,),
    )
    return aff.to_mealy()


def offload_affine() -> AffineMachine:
    return AffineMachine(
        name="R_offload",
        n=1,
        m=1,
        p=1,
        A=((1,),),
        B=((0,),),
        c=(1,),
        C=((1,),),
        D=((1,),),
        d=(1,),
        initial=(0,),
    )


def feedback_parity_region() -> MealyMachine:
    """2-state region: input a=0, output b=s, next state s'=s XOR 1."""
    return MealyMachine(
        name="R_feedback_parity",
        states=(0, 1),
        inputs=(0,),
        outputs=(0, 1),
        transition={(s, 0): s ^ 1 for s in (0, 1)},
        output={(s, 0): s for s in (0, 1)},
        initial=(0,),
    )


def cross_profile_region() -> MealyMachine:
    """2-state region: lambda(s,a)=s XOR a, delta(s,a)=s XOR a."""
    return MealyMachine(
        name="R_cross_profile",
        states=(0, 1),
        inputs=(0, 1),
        outputs=(0, 1),
        transition={(s, a): s ^ a for s in (0, 1) for a in (0, 1)},
        output={(s, a): s ^ a for s in (0, 1) for a in (0, 1)},
        initial=(0,),
    )


def nonlinear_observation_affine() -> AffineMachine:
    """4-state affine region used to exhibit 3 nonlinear contextual classes."""
    return AffineMachine(
        name="R_nonlinear_obs",
        n=2,
        m=1,
        p=2,
        A=((0, 0), (0, 1)),
        B=((1,), (0,)),
        c=(0, 1),
        C=((1, 0), (0, 1)),
        D=((0,), (0,)),
        d=(0, 0),
        initial=(0,),
    )


def nonlinear_observation_environment() -> Environment:
    # observe 1 iff output == 3, else 0 (truth-table of AND of both output bits)
    obs_map = {0: 0, 1: 0, 2: 0, 3: 1}
    return observed_environment((0, 1), (0, 1, 2, 3), obs_map)


def non_subspace_input_affine() -> AffineMachine:
    """4-state affine region whose allowed single input reaches only 3 states."""
    return AffineMachine(
        name="R_non_subspace",
        n=2,
        m=1,
        p=2,
        A=((0, 0), (0, 1)),
        B=((0,), (1,)),
        c=(1, 0),
        C=((1, 0), (0, 1)),
        D=((0,), (0,)),
        d=(0, 0),
        initial=(0,),
    )


def restricted_affine_context_example() -> AffineMachine:
    """Affine region where ordinary observability rank counts unreachable states.

    Transition maps every state to state 2 (c=(0,1), A=B=0), output=y=x.
    Restricted to allowed input {0}, only states {0,2} are reachable; exact
    contextual bits are 1 while the uncontextual observability rank is 2.
    """
    return AffineMachine(
        name="R_restricted",
        n=2,
        m=1,
        p=2,
        A=((0, 0), (0, 0)),
        B=((0,), (0,)),
        c=(0, 1),
        C=((1, 0), (0, 1)),
        D=((0,), (0,)),
        d=(0, 0),
        initial=(0,),
    )
