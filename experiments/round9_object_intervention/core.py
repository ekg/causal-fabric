"""Controlled boundary interventions for exact finite moving-region transducers.

Scope and conventions
---------------------
This lane builds on the exact finite deterministic Mealy transducers of
``experiments.round9_object_theory`` (moving-frame open-boundary regions of
elementary CA rules; see ``objects.moving_region_transducer``).  All arithmetic
is exact integer/Boolean arithmetic; searches are finite and their caps are
recorded in ``data/results.json``.

Declared intervention semantics
-------------------------------
A region transducer ``T`` exposes input ports ``input_ports`` (one bit each per
step) and output ports ``output_ports``.  Over a declared horizon ``H >= 1`` a
nominal boundary input stream is a word ``u = (u_0, ..., u_{H-1})`` of input
symbols, where symbol ``u`` has port ``i`` equal to ``(u >> i) & 1``.  A policy
specifies, for each step ``t`` and each input port, either "leave the nominal
value" or an override bit.  Equivalently, per step ``t`` it gives a port mask
``mask[t]`` and a value bitmask ``value[t]``; the executed input symbol is

    u'_t = (u_t & (all_bits ^ mask[t])) | (value[t] & mask[t]).

The basic intervention forms are all instances of this single definition:

* ``do(p = v)`` at step ``t``: mask port ``p`` at step ``t`` only, value ``v``;
* ``clamp(p = v)`` over ``[start, end)``: mask port ``p`` to ``v`` at every
  step of the interval;
* ``freeze(p)`` over ``[start, end)``: clamp port ``p`` to the value the port
  has in the declared reference (nominal) word at ``start``;
* ``drive(p, values)`` over the horizon: mask port ``p`` at every step to the
  declared time-varying bit sequence ``values[t]``;
* ``cut(p, value=0)`` over the horizon: a structural cut of the external
  channel, represented behaviorally as a whole-horizon clamp to a declared
  cut default (0 unless declared otherwise).

Consequences that follow from the representation (not independent empirical
claims): ``cut(p, d)`` and ``clamp(p, d)`` over the whole horizon have identical
mask/value arrays and therefore identical boundary behavior for every declared
state and nominal word; ``do(p=v)`` at step ``t`` equals ``clamp(p=v)`` over the
singleton interval ``[t, t+1)``; ``drive(p, [v]*H)`` equals a whole-horizon
clamp; and ``freeze(p)`` on a constant-port nominal word equals the nominal run.
These are checked explicitly and reported separately from behavioral facts.

The output emitted on consuming step ``t`` is ``y_t = lam(q_t, u'_t)`` (Mealy
convention); states ``q_0, ..., q_H`` satisfy ``q_{t+1} = delta(q_t, u'_t)``.
For a declared reference run, the causal effect of a policy on boundary outputs
is the first step ``t`` where ``y'_t != y_t`` (immediate at ``t = 0`` or delayed
for ``t >= 1``).  All verdicts are relative to the declared interface, declared
initial-state set, declared readout and declared horizon.
"""
from __future__ import annotations

import itertools
from collections import deque
from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from experiments.round9_object_theory import cybernetics as cy
from experiments.round9_object_theory import objects as ob
from experiments.round9_object_theory import transducers as tr


# ---------------------------------------------------------------------------
# Policy representation
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class InterventionPolicy:
    """Per-step port override policy over a declared finite horizon.

    ``mask[t]`` has bit ``i`` set iff input port ``i`` is overridden at step
    ``t``; ``value[t]`` gives the forced bit values on those ports.
    """

    name: str
    kind: str
    horizon: int
    mask: Tuple[int, ...]
    value: Tuple[int, ...]
    port: Optional[str] = None
    port_index: Optional[int] = None
    start: Optional[int] = None
    end: Optional[int] = None
    forced: Optional[Tuple[int, ...]] = None
    reference_value: Optional[int] = None


def _build_policy(
    T: tr.Mealy,
    name: str,
    kind: str,
    overrides: Sequence[Dict[int, int]],
    *,
    port: Optional[str] = None,
    port_index: Optional[int] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    forced: Optional[Tuple[int, ...]] = None,
    reference_value: Optional[int] = None,
) -> InterventionPolicy:
    horizon = len(overrides)
    if horizon < 1:
        raise ValueError("horizon >= 1 required")
    if len(overrides) > 0 and not isinstance(overrides[0], dict):
        raise TypeError("overrides must be a sequence of port-index dicts")
    mask: List[int] = []
    value: List[int] = []
    for step, ov in enumerate(overrides):
        m = 0
        v = 0
        for p, bit in sorted(ov.items()):
            if not (0 <= p < T.n_in):
                raise ValueError(f"port index {p} out of range at step {step}")
            if bit not in (0, 1):
                raise ValueError(f"override bit must be 0 or 1, got {bit!r}")
            m |= 1 << p
            v |= int(bit) << p
        mask.append(m)
        value.append(v)
    return InterventionPolicy(
        name=name,
        kind=kind,
        horizon=horizon,
        mask=tuple(mask),
        value=tuple(value),
        port=port,
        port_index=port_index,
        start=start,
        end=end,
        forced=forced,
        reference_value=reference_value,
    )


def identity_policy(T: tr.Mealy, horizon: int, name: str = "identity") -> InterventionPolicy:
    return _build_policy(
        T, name, "identity", [{} for _ in range(horizon)], start=0, end=horizon
    )


def single_step_do_policy(
    T: tr.Mealy,
    horizon: int,
    port_index: int,
    value: int,
    step: int = 0,
    name: Optional[str] = None,
) -> InterventionPolicy:
    if not (0 <= step < horizon):
        raise ValueError("step outside declared horizon")
    overrides: List[Dict[int, int]] = [{} for _ in range(horizon)]
    overrides[step][port_index] = value
    port = T.input_ports[port_index]
    return _build_policy(
        T,
        name or f"do({port}={value})@t={step}",
        "do",
        overrides,
        port=port,
        port_index=port_index,
        start=step,
        end=step + 1,
    )


def multi_step_do_policy(
    T: tr.Mealy,
    horizon: int,
    values_by_port: Dict[int, int],
    step: int = 0,
    name: Optional[str] = None,
) -> InterventionPolicy:
    if not (0 <= step < horizon):
        raise ValueError("step outside declared horizon")
    overrides: List[Dict[int, int]] = [{} for _ in range(horizon)]
    overrides[step] = dict(values_by_port)
    label = ",".join(f"{T.input_ports[p]}={v}" for p, v in sorted(values_by_port.items()))
    return _build_policy(
        T,
        name or f"do({label})@t={step}",
        "multi_do",
        overrides,
        start=step,
        end=step + 1,
    )


def _interval(
    horizon: int, start: int, end: Optional[int]
) -> Tuple[int, int]:
    if end is None:
        end = horizon
    if not (0 <= start < end <= horizon):
        raise ValueError(f"invalid interval [{start}, {end}) for horizon {horizon}")
    return start, end


def clamp_policy(
    T: tr.Mealy,
    horizon: int,
    port_index: int,
    value: int,
    start: int = 0,
    end: Optional[int] = None,
    name: Optional[str] = None,
) -> InterventionPolicy:
    start, end = _interval(horizon, start, end)
    overrides: List[Dict[int, int]] = [{} for _ in range(horizon)]
    for t in range(start, end):
        overrides[t][port_index] = value
    port = T.input_ports[port_index]
    return _build_policy(
        T,
        name or f"clamp({port}={value})[{start},{end})",
        "clamp",
        overrides,
        port=port,
        port_index=port_index,
        start=start,
        end=end,
    )


def freeze_policy(
    T: tr.Mealy,
    horizon: int,
    port_index: int,
    nominal_word: Sequence[int],
    start: int = 0,
    end: Optional[int] = None,
    name: Optional[str] = None,
) -> InterventionPolicy:
    if len(nominal_word) != horizon:
        raise ValueError("nominal_word length must equal horizon")
    start, end = _interval(horizon, start, end)
    port = T.input_ports[port_index]
    ref = (int(nominal_word[start]) >> port_index) & 1
    overrides: List[Dict[int, int]] = [{} for _ in range(horizon)]
    for t in range(start, end):
        overrides[t][port_index] = ref
    return _build_policy(
        T,
        name or f"freeze({port}={ref})[{start},{end})",
        "freeze",
        overrides,
        port=port,
        port_index=port_index,
        start=start,
        end=end,
        reference_value=ref,
    )


def drive_policy(
    T: tr.Mealy,
    horizon: int,
    port_index: int,
    values: Sequence[int],
    name: Optional[str] = None,
) -> InterventionPolicy:
    if len(values) != horizon:
        raise ValueError("values length must equal horizon")
    if any(v not in (0, 1) for v in values):
        raise ValueError("drive values must be bits")
    overrides: List[Dict[int, int]] = [{} for _ in range(horizon)]
    for t in range(horizon):
        overrides[t][port_index] = int(values[t])
    port = T.input_ports[port_index]
    return _build_policy(
        T,
        name or f"drive({port})",
        "drive",
        overrides,
        port=port,
        port_index=port_index,
        start=0,
        end=horizon,
        forced=tuple(int(v) for v in values),
    )


def cut_policy(
    T: tr.Mealy,
    horizon: int,
    port_index: int,
    value: int = 0,
    name: Optional[str] = None,
) -> InterventionPolicy:
    port = T.input_ports[port_index]
    overrides: List[Dict[int, int]] = [{port_index: value} for _ in range(horizon)]
    return _build_policy(
        T,
        name or f"cut({port}={value})",
        "cut",
        overrides,
        port=port,
        port_index=port_index,
        start=0,
        end=horizon,
    )


def multi_clamp_policy(
    T: tr.Mealy,
    horizon: int,
    values_by_port: Dict[int, int],
    start: int = 0,
    end: Optional[int] = None,
    name: Optional[str] = None,
    kind: str = "multi_clamp",
) -> InterventionPolicy:
    start, end = _interval(horizon, start, end)
    overrides: List[Dict[int, int]] = [
        dict(values_by_port) if start <= t < end else {}
        for t in range(horizon)
    ]
    label = ",".join(f"{T.input_ports[p]}={v}" for p, v in sorted(values_by_port.items()))
    return _build_policy(
        T,
        name or f"{kind}({label})[{start},{end})",
        kind,
        overrides,
        start=start,
        end=end,
    )


def cut_all_policy(
    T: tr.Mealy, horizon: int, value: int = 0, name: Optional[str] = None
) -> InterventionPolicy:
    return multi_clamp_policy(
        T,
        horizon,
        {p: value for p in range(T.n_in)},
        start=0,
        end=horizon,
        name=name or f"cut_all({value})",
        kind="cut_all",
    )


def freeze_all_policy(
    T: tr.Mealy,
    horizon: int,
    nominal_word: Sequence[int],
    start: int = 0,
    end: Optional[int] = None,
    name: Optional[str] = None,
) -> InterventionPolicy:
    if len(nominal_word) != horizon:
        raise ValueError("nominal_word length must equal horizon")
    start, end = _interval(horizon, start, end)
    ref_symbol = int(nominal_word[start])
    overrides: List[Dict[int, int]] = [
        {p: (ref_symbol >> p) & 1 for p in range(T.n_in)}
        if start <= t < end
        else {}
        for t in range(horizon)
    ]
    return _build_policy(
        T,
        name or f"freeze_all[{start},{end})",
        "freeze_all",
        overrides,
        start=start,
        end=end,
        reference_value=ref_symbol,
    )


def symbol_word_policy(
    T: tr.Mealy,
    horizon: int,
    symbols: Sequence[int],
    name: Optional[str] = None,
    kind: str = "drive_symbols",
) -> InterventionPolicy:
    """Force all input ports at each step to a declared input symbol."""
    if len(symbols) != horizon:
        raise ValueError("symbols length must equal horizon")
    all_ports = {p: 0 for p in range(T.n_in)}
    overrides: List[Dict[int, int]] = []
    for s in symbols:
        if not (0 <= int(s) < T.n_inputs):
            raise ValueError("input symbol out of range")
        overrides.append({p: (int(s) >> p) & 1 for p in all_ports})
    return _build_policy(
        T,
        name or "drive_symbols",
        kind,
        overrides,
        start=0,
        end=horizon,
        forced=tuple(int(s) for s in symbols),
    )


def policies_equal(p1: InterventionPolicy, p2: InterventionPolicy) -> bool:
    """Exact behavioral-form policy identity (same horizon and mask/value arrays)."""
    return (
        p1.horizon == p2.horizon
        and p1.mask == p2.mask
        and p1.value == p2.value
    )


def policy_to_dict(T: tr.Mealy, policy: InterventionPolicy) -> Dict[str, Any]:
    steps = []
    for t in range(policy.horizon):
        overrides = {
            T.input_ports[p]: (policy.value[t] >> p) & 1
            for p in range(T.n_in)
            if (policy.mask[t] >> p) & 1
        }
        steps.append({"t": t, "overrides": overrides})
    return {
        "name": policy.name,
        "kind": policy.kind,
        "horizon": policy.horizon,
        "port": policy.port,
        "port_index": policy.port_index,
        "start": policy.start,
        "end": policy.end,
        "forced": list(policy.forced) if policy.forced is not None else None,
        "reference_value": policy.reference_value,
        "mask": list(policy.mask),
        "value": list(policy.value),
        "steps": steps,
    }


# ---------------------------------------------------------------------------
# Execution and causal-effect comparison
# ---------------------------------------------------------------------------

def _validate_word(T: tr.Mealy, word: Sequence[int]) -> Tuple[int, ...]:
    out = tuple(int(u) for u in word)
    for u in out:
        if not (0 <= u < T.n_inputs):
            raise ValueError(f"input symbol {u} outside alphabet 0..{T.n_inputs - 1}")
    return out


def run_policy(
    T: tr.Mealy,
    initial_state: int,
    nominal_word: Sequence[int],
    policy: InterventionPolicy,
) -> Dict[str, Any]:
    """Execute ``T`` under ``policy`` from ``initial_state`` over the horizon."""
    if policy.horizon != len(nominal_word):
        raise ValueError("policy horizon must equal nominal_word length")
    if not (0 <= initial_state < T.n_states):
        raise ValueError("initial_state out of range")
    word = _validate_word(T, nominal_word)
    all_bits = (1 << T.n_in) - 1
    q = initial_state
    states = [q]
    inputs: List[int] = []
    outputs: List[int] = []
    for t in range(policy.horizon):
        u = (word[t] & (all_bits ^ policy.mask[t])) | (
            policy.value[t] & policy.mask[t]
        )
        y = T.lam[q][u]
        q = T.delta[q][u]
        inputs.append(u)
        outputs.append(y)
        states.append(q)
    return {
        "initial_state": initial_state,
        "nominal_word": list(word),
        "intervened_inputs": inputs,
        "states": states,
        "outputs": outputs,
    }


def _first_differing_output_ports(
    T: tr.Mealy, out_a: int, out_b: int
) -> List[str]:
    return [
        T.output_ports[p]
        for p in range(T.n_out)
        if ((out_a >> p) & 1) != ((out_b >> p) & 1)
    ]


def compare_runs(
    T: tr.Mealy, run_a: Dict[str, Any], run_b: Dict[str, Any]
) -> Dict[str, Any]:
    """Exact output- and state-trace comparison of two runs over one horizon."""
    oa = run_a["outputs"]
    ob_ = run_b["outputs"]
    sa = run_a["states"]
    sb = run_b["states"]
    if len(oa) != len(ob_):
        raise ValueError("runs must have equal horizon")
    differing_output_steps = [
        t for t in range(len(oa)) if oa[t] != ob_[t]
    ]
    differing_state_steps = [
        t for t in range(len(sa)) if sa[t] != sb[t]
    ]
    first_out = differing_output_steps[0] if differing_output_steps else None
    first_state = differing_state_steps[0] if differing_state_steps else None
    return {
        "same_outputs": not differing_output_steps,
        "output_differs": bool(differing_output_steps),
        "differing_output_steps": differing_output_steps,
        "first_output_difference_step": first_out,
        "first_differing_output_ports": (
            _first_differing_output_ports(T, oa[first_out], ob_[first_out])
            if first_out is not None
            else []
        ),
        "immediate_output_difference": first_out == 0,
        "delayed_output_difference": any(t >= 1 for t in differing_output_steps),
        "same_states": not differing_state_steps,
        "differing_state_steps": differing_state_steps,
        "first_state_difference_step": first_state,
    }


def policy_effect_experiment(
    T: tr.Mealy,
    initial_state: int,
    nominal_word: Sequence[int],
    policy: InterventionPolicy,
) -> Dict[str, Any]:
    """Baseline/treated/control comparison for one policy on one nominal word.

    The control policy applies the same port mask as ``policy`` but forces the
    nominal bits on the masked ports; exact execution requires its run to equal
    the baseline run.
    """
    horizon = len(nominal_word)
    baseline_policy = identity_policy(T, horizon)
    baseline = run_policy(T, initial_state, nominal_word, baseline_policy)
    treated = run_policy(T, initial_state, nominal_word, policy)
    all_bits = (1 << T.n_in) - 1
    control_overrides: List[Dict[int, int]] = []
    for t in range(horizon):
        ctrl: Dict[int, int] = {}
        u = int(nominal_word[t]) & all_bits
        for p in range(T.n_in):
            if (policy.mask[t] >> p) & 1:
                ctrl[p] = (u >> p) & 1
        control_overrides.append(ctrl)
    control_policy = _build_policy(
        T, "control_noop", "control", control_overrides
    )
    control = run_policy(T, initial_state, nominal_word, control_policy)
    return {
        "policy": policy_to_dict(T, policy),
        "initial_state": initial_state,
        "nominal_word": [int(u) for u in nominal_word],
        "baseline": baseline,
        "treated": treated,
        "control_matches_baseline": (
            control["outputs"] == baseline["outputs"]
            and control["states"] == baseline["states"]
            and control["intervened_inputs"] == baseline["intervened_inputs"]
        ),
        "effect": compare_runs(T, baseline, treated),
    }


# ---------------------------------------------------------------------------
# Exact sensor extraction under do-interventions
# ---------------------------------------------------------------------------

def _symbol_with_port(
    n_in: int, port_index: int, port_bit: int, other_bits: int
) -> int:
    """Build input symbol with port ``port_index`` = ``port_bit`` and other bits
    taken in ascending port order from ``other_bits``."""
    u = 0
    k = 0
    for i in range(n_in):
        if i == port_index:
            bit = port_bit
        else:
            bit = (other_bits >> k) & 1
            k += 1
        u |= int(bit) << i
    return u


def _trace_with_word(T: tr.Mealy, q: int, word: Sequence[int]) -> Dict[str, Any]:
    s = q
    states = [s]
    outputs: List[int] = []
    for u in word:
        outputs.append(T.lam[s][u])
        s = T.delta[s][u]
        states.append(s)
    return {"states": states, "outputs": outputs}


def _find_delayed_sensor(
    T: tr.Mealy, q: int, u0: int, u1: int
) -> Tuple[Optional[Dict[str, Any]], int]:
    """BFS in the state-pair product after do(p=0) and do(p=1) at step 0."""
    a, b = T.delta[q][u0], T.delta[q][u1]
    if a == b:
        return None, 0
    U = T.n_inputs
    seen = {(a, b)}
    queue: deque = deque([(a, b, ())])
    enqueued = 1
    while queue:
        x, y, word = queue.popleft()
        for v in range(U):
            if T.lam[x][v] != T.lam[y][v]:
                cont = word + (v,)
                return {
                    "continuation": list(cont),
                    "state_after_do0": a,
                    "state_after_do1": b,
                }, enqueued
        for v in range(U):
            nx, ny = T.delta[x][v], T.delta[y][v]
            if (nx, ny) not in seen:
                seen.add((nx, ny))
                enqueued += 1
                queue.append((nx, ny, word + (v,)))
    return None, enqueued


def sensor_intervention_channels(
    T: tr.Mealy, initial: Optional[Sequence[int]] = None
) -> Dict[str, Any]:
    """Exact sensor extraction framed as single-step do(p=0) vs do(p=1).

    Input port ``p`` is a sensor for the declared initial set ``S`` iff there
    exist ``q in S``, other input bits fixed at one step, and a finite common
    continuation forcing word such that the output traces differ.  The search
    over the finite state-pair product is exact (no horizon cap); the reported
    witness includes the exact forcing word and both output traces.
    """
    S = tuple(T.initial if initial is None else sorted(set(initial)))
    U = T.n_inputs
    report: Dict[str, Any] = {}
    for p in range(T.n_in):
        found: Optional[Dict[str, Any]] = None
        starting_pairs_checked = 0
        bfs_pairs_enqueued = 0
        for q in S:
            for other in range(1 << (T.n_in - 1)):
                u0 = _symbol_with_port(T.n_in, p, 0, other)
                u1 = _symbol_with_port(T.n_in, p, 1, other)
                starting_pairs_checked += 1
                y0, y1 = T.lam[q][u0], T.lam[q][u1]
                if y0 != y1:
                    found = {
                        "initial_state": q,
                        "port": T.input_ports[p],
                        "u_do0": u0,
                        "u_do1": u1,
                        "other_bits": other,
                        "continuation": [],
                        "differing_step": 0,
                        "immediate": True,
                        "delayed": False,
                        "outputs_do0": [y0],
                        "outputs_do1": [y1],
                        "states_do0": [q, T.delta[q][u0]],
                        "states_do1": [q, T.delta[q][u1]],
                    }
                    break
                res, enq = _find_delayed_sensor(T, q, u0, u1)
                bfs_pairs_enqueued += enq
                if res is not None:
                    word0 = (u0,) + tuple(res["continuation"])
                    word1 = (u1,) + tuple(res["continuation"])
                    tr0 = _trace_with_word(T, q, word0)
                    tr1 = _trace_with_word(T, q, word1)
                    differing = [
                        t
                        for t in range(len(tr0["outputs"]))
                        if tr0["outputs"][t] != tr1["outputs"][t]
                    ]
                    found = {
                        "initial_state": q,
                        "port": T.input_ports[p],
                        "u_do0": u0,
                        "u_do1": u1,
                        "other_bits": other,
                        "continuation": list(res["continuation"]),
                        "differing_step": differing[0],
                        "immediate": False,
                        "delayed": True,
                        "outputs_do0": tr0["outputs"],
                        "outputs_do1": tr1["outputs"],
                        "states_do0": tr0["states"],
                        "states_do1": tr1["states"],
                    }
                    break
            if found is not None:
                break
        report[T.input_ports[p]] = {
            "port": T.input_ports[p],
            "port_index": p,
            "is_sensor": found is not None,
            "witness": found,
            "starting_pairs_checked_until_witness": starting_pairs_checked,
            "bfs_pair_states_enqueued_until_witness": bfs_pairs_enqueued,
        }
    return report


def finite_horizon_sensor_scan(
    T: tr.Mealy,
    horizon: int,
    initial: Optional[Sequence[int]] = None,
) -> Dict[str, Any]:
    """Exhaustive finite-horizon do-intervention sensor scan.

    For every declared initial state, every fixed assignment of the other input
    ports, and every nominal continuation word of length ``horizon - 1``,
    compare the baseline run (port bit 0 at step 0) with the treated run
    ``do(p=1)`` at step 0.  The experiment count is exactly
    ``|S| * 2**(n_in - 1) * (2**n_in)**(horizon - 1)`` per port.
    """
    if horizon < 1:
        raise ValueError("horizon >= 1 required")
    S = tuple(T.initial if initial is None else sorted(set(initial)))
    U = T.n_inputs
    continuations = list(itertools.product(range(U), repeat=horizon - 1))
    per_port_counts: Dict[str, int] = {}
    per_port_effects: Dict[str, int] = {}
    ports: Dict[str, Any] = {}
    identity = identity_policy(T, horizon)
    for p in range(T.n_in):
        count = 0
        effect_count = 0
        witness: Optional[Dict[str, Any]] = None
        examples: List[Dict[str, Any]] = []
        do_policy = single_step_do_policy(
            T, horizon, p, 1, step=0,
            name=f"do({T.input_ports[p]}=1)@t=0",
        )
        for q in S:
            for other in range(1 << (T.n_in - 1)):
                u0 = _symbol_with_port(T.n_in, p, 0, other)
                for cont in continuations:
                    nominal = (u0,) + cont
                    baseline = run_policy(T, q, nominal, identity)
                    treated = run_policy(T, q, nominal, do_policy)
                    effect = compare_runs(T, baseline, treated)
                    count += 1
                    if effect["output_differs"]:
                        effect_count += 1
                        rec = {
                            "initial_state": q,
                            "other_bits": other,
                            "nominal_word": list(nominal),
                            "nominal_u0": u0,
                            "continuation": list(cont),
                            "baseline_outputs": baseline["outputs"],
                            "treated_outputs": treated["outputs"],
                            "baseline_states": baseline["states"],
                            "treated_states": treated["states"],
                            "first_output_difference_step": effect[
                                "first_output_difference_step"
                            ],
                        }
                        if witness is None:
                            witness = rec
                        if len(examples) < 2:
                            examples.append(rec)
        per_port_counts[T.input_ports[p]] = count
        per_port_effects[T.input_ports[p]] = effect_count
        ports[T.input_ports[p]] = {
            "port": T.input_ports[p],
            "port_index": p,
            "experiments": count,
            "effect_experiments": effect_count,
            "sensor_within_horizon": effect_count > 0,
            "witness": witness,
            "witness_examples": examples,
        }
    expected_per_port = len(S) * (1 << (T.n_in - 1)) * (U ** (horizon - 1))
    return {
        "horizon": horizon,
        "initial_states": list(S),
        "n_inputs": U,
        "n_input_ports": T.n_in,
        "expected_experiments_per_port": expected_per_port,
        "total_experiments": sum(per_port_counts.values()),
        "ports": ports,
        "all_ports_sensors_within_horizon": all(
            info["sensor_within_horizon"] for info in ports.values()
        ),
    }


def sensor_horizon_ladder(
    T: tr.Mealy,
    horizons: Sequence[int],
    initial: Optional[Sequence[int]] = None,
) -> Dict[str, Any]:
    """Finite-horizon sensor scan for each declared horizon (exact counts)."""
    records = []
    for h in horizons:
        scan = finite_horizon_sensor_scan(T, h, initial=initial)
        records.append(
            {
                "horizon": h,
                "total_experiments": scan["total_experiments"],
                "effect_experiments_by_port": {
                    k: v["effect_experiments"] for k, v in scan["ports"].items()
                },
                "sensor_by_port": {
                    k: v["sensor_within_horizon"] for k, v in scan["ports"].items()
                },
                "all_ports_sensors": scan["all_ports_sensors_within_horizon"],
            }
        )
    return {"horizons": list(horizons), "records": records}


# ---------------------------------------------------------------------------
# Actuator / state-controlled output extraction under forcing
# ---------------------------------------------------------------------------

def _output_bit_at(T: tr.Mealy, q: int, u: int, port_index: int) -> int:
    return (T.lam[q][u] >> port_index) & 1


def _output_bit_trace(
    T: tr.Mealy, q: int, word: Sequence[int], port_index: int
) -> List[int]:
    s = q
    out: List[int] = []
    for u in word:
        out.append((T.lam[s][u] >> port_index) & 1)
        s = T.delta[s][u]
    return out


def actuator_intervention_report(
    T: tr.Mealy,
    horizon: int,
    initial: Optional[Sequence[int]] = None,
    background_symbol: int = 0,
) -> Dict[str, Any]:
    """Exact output-port classification and state-control under boundary forcing.

    * immediate ``depends_on_state``: exists q, q' in S and one-step input u
      with differing output bit;
    * immediate ``depends_on_input``: exists q in S and u, u' with differing
      output bit;
    * immediate classification: state_controlled / feedthrough / constant;
    * horizon forcing state control: exists q, q' in S and a common forcing word
      of length H whose output-bit traces differ at some step;
    * holding under cut/clamped background: which constant output-bit sequences
      (in particular all-0 and all-1) are realizable from some declared state
      when all boundary ports are held at ``background_symbol``.
    """
    if horizon < 1:
        raise ValueError("horizon >= 1 required")
    S = tuple(T.initial if initial is None else sorted(set(initial)))
    U = T.n_inputs
    words = list(itertools.product(range(U), repeat=horizon))
    background_word = (background_symbol,) * horizon
    report: Dict[str, Any] = {}
    for p in range(T.n_out):
        state_witness = None
        for q in S:
            for q2 in S:
                for u in range(U):
                    if _output_bit_at(T, q, u, p) != _output_bit_at(T, q2, u, p):
                        state_witness = {
                            "q": q,
                            "q_prime": q2,
                            "u": u,
                            "bits": [
                                _output_bit_at(T, q, u, p),
                                _output_bit_at(T, q2, u, p),
                            ],
                        }
                        break
                if state_witness is not None:
                    break
            if state_witness is not None:
                break
        input_witness = None
        for q in S:
            for u in range(U):
                for u2 in range(U):
                    if _output_bit_at(T, q, u, p) != _output_bit_at(T, q, u2, p):
                        input_witness = {
                            "q": q,
                            "u": u,
                            "u_prime": u2,
                            "bits": [
                                _output_bit_at(T, q, u, p),
                                _output_bit_at(T, q, u2, p),
                            ],
                        }
                        break
                if input_witness is not None:
                    break
            if input_witness is not None:
                break
        dep_state = state_witness is not None
        dep_input = input_witness is not None
        if dep_state:
            classification = "state_controlled"
        elif dep_input:
            classification = "feedthrough"
        else:
            classification = "constant"

        forcing_witness = None
        words_with_state_control = 0
        for word in words:
            traces = {
                q: tuple(_output_bit_trace(T, q, word, p)) for q in S
            }
            distinct = set(traces.values())
            if len(distinct) > 1:
                words_with_state_control += 1
                if forcing_witness is None:
                    for i, q in enumerate(S):
                        for q2 in S[i + 1:]:
                            if traces[q] != traces[q2]:
                                first = next(
                                    t
                                    for t in range(horizon)
                                    if traces[q][t] != traces[q2][t]
                                )
                                forcing_witness = {
                                    "q": q,
                                    "q_prime": q2,
                                    "forcing_word": list(word),
                                    "bit_trace_q": list(traces[q]),
                                    "bit_trace_q_prime": list(traces[q2]),
                                    "first_difference_step": first,
                                }
                                break
                        if forcing_witness is not None:
                            break
        bg_traces = {
            q: tuple(_output_bit_trace(T, q, background_word, p)) for q in S
        }
        achievable_bg_sequences = sorted(
            {tuple(seq) for seq in bg_traces.values()}
        )
        holdable_values = [
            v
            for v in (0, 1)
            if tuple([v] * horizon) in achievable_bg_sequences
        ]
        achievable_step0_bits = sorted(
            {
                _output_bit_at(T, q, u, p)
                for q in S
                for u in range(U)
            }
        )
        achievable_bg_step0_bits = sorted(
            {
                _output_bit_at(T, q, background_symbol, p)
                for q in S
            }
        )
        report[T.output_ports[p]] = {
            "port": T.output_ports[p],
            "port_index": p,
            "classification": classification,
            "is_state_controlled_immediate": dep_state,
            "depends_on_state_immediate": dep_state,
            "depends_on_input_immediate": dep_input,
            "state_witness_immediate": state_witness,
            "input_witness_immediate": input_witness,
            "horizon": horizon,
            "forcing_words_checked": len(words),
            "forcing_words_with_state_control": words_with_state_control,
            "state_control_under_forcing_within_horizon": forcing_witness is not None,
            "forcing_witness": forcing_witness,
            "background_symbol": background_symbol,
            "background_word": list(background_word),
            "background_traces_by_state": {
                str(q): list(seq) for q, seq in sorted(bg_traces.items())
            },
            "achievable_background_sequences_at_port": [
                list(seq) for seq in achievable_bg_sequences
            ],
            "holdable_values_under_background": holdable_values,
            "achievable_bits_step0_all_inputs": achievable_step0_bits,
            "achievable_bits_step0_under_background": achievable_bg_step0_bits,
        }
    return {
        "horizon": horizon,
        "initial_states": list(S),
        "background_symbol": background_symbol,
        "n_output_ports": T.n_out,
        "n_input_ports": T.n_in,
        "forcing_words_per_port": len(words),
        "ports": report,
    }


# ---------------------------------------------------------------------------
# Residual memory beyond immediate I/O under forcing
# ---------------------------------------------------------------------------

def _memory_witness(
    T: tr.Mealy, q: int, q2: int, word: Sequence[int]
) -> Dict[str, Any]:
    tr0 = _trace_with_word(T, q, word)
    tr1 = _trace_with_word(T, q2, word)
    differing = [
        t for t in range(len(tr0["outputs"])) if tr0["outputs"][t] != tr1["outputs"][t]
    ]
    return {
        "q": q,
        "q_prime": q2,
        "same_immediate_io_signature": True,
        "forcing_word": list(word),
        "required_horizon": len(word),
        "outputs_a": tr0["outputs"],
        "outputs_b": tr1["outputs"],
        "states_a": tr0["states"],
        "states_b": tr1["states"],
        "first_output_difference_step": differing[0] if differing else None,
    }


def residual_memory_report(
    T: tr.Mealy,
    horizon: int,
    initial: Optional[Sequence[int]] = None,
) -> Dict[str, Any]:
    """Exact residual-memory extraction beyond immediate I/O.

    Two states share a one-step input->output signature when
    ``lam(q, u) == lam(q', u)`` for every input symbol ``u``.  Residual memory
    beyond immediate I/O exists at horizon ``h`` iff the depth-``h`` behavioral
    partition strictly refines the immediate-signature partition; the witness
    gives a forcing word shared by ``q`` and ``q'`` with differing output
    traces up to the first differing step.
    """
    if horizon < 1:
        raise ValueError("horizon >= 1 required")
    S = tuple(T.initial if initial is None else sorted(set(initial)))
    U = T.n_inputs
    io_sigs = [tuple(T.lam[q][u] for u in range(U)) for q in range(T.n_states)]
    q_io = len(set(io_sigs))
    q_by_horizon = []
    for h in range(1, horizon + 1):
        part, _ = tr.partition_at_depth(T, h)
        q_by_horizon.append({"horizon": h, "q": tr.num_classes(part)})
    part_inf, rounds = tr.eventual_partition(T)
    q_inf = tr.num_classes(part_inf)

    candidates: List[Dict[str, Any]] = []
    witness_eventual: Optional[Dict[str, Any]] = None
    for i, q in enumerate(S):
        for q2 in S[i + 1:]:
            if io_sigs[q] != io_sigs[q2]:
                continue
            if part_inf[q] == part_inf[q2]:
                continue
            d = tr.distinguishing_word(T, q, q2)
            if not d["distinguishable"]:
                continue
            word = tuple(int(u) for u in d["word"])
            rec = {
                "q": q,
                "q_prime": q2,
                "shortest_distinguishing_word": list(word),
                "shortest_length": len(word),
            }
            candidates.append(rec)
            if witness_eventual is None:
                witness_eventual = _memory_witness(T, q, q2, word)
    candidates.sort(
        key=lambda r: (r["shortest_length"], r["q"], r["q_prime"], r["shortest_distinguishing_word"])
    )
    within = [r for r in candidates if r["shortest_length"] <= horizon]
    witness_within = None
    if within:
        r = within[0]
        witness_within = _memory_witness(
            T, r["q"], r["q_prime"], r["shortest_distinguishing_word"]
        )
    q_h = q_by_horizon[-1]["q"]
    return {
        "horizon": horizon,
        "initial_states": list(S),
        "q_io_signature_classes": q_io,
        "q_by_horizon": q_by_horizon,
        "q_eventual": q_inf,
        "refinement_rounds_eventual": rounds,
        "memory_beyond_io_eventually": q_inf > q_io,
        "memory_beyond_io_within_horizon": q_h > q_io,
        "excess_memory_bits_eventual": tr.ceil_log2(q_inf) - tr.ceil_log2(q_io),
        "excess_memory_bits_within_horizon": tr.ceil_log2(q_h) - tr.ceil_log2(q_io),
        "candidate_collision_pairs": len(candidates),
        "pairs_distinguished_within_horizon": len(within),
        "min_required_horizon": (
            candidates[0]["shortest_length"] if candidates else None
        ),
        "witness_eventual": witness_eventual,
        "witness_within_horizon": witness_within,
        "immediate_io_signatures": {
            str(q): list(io_sigs[q]) for q in range(T.n_states)
        },
    }


# ---------------------------------------------------------------------------
# Persistent modes and environmental dependence
# ---------------------------------------------------------------------------

def persistent_mode_states(
    T: tr.Mealy, background_symbol: int = 0, zero_output: int = 0
) -> Dict[str, Any]:
    """Raw states lying in periodic quotient classes with nonzero output.

    The behavioral quotient is the exact eventual partition of ``T``.  Periodic
    classes are quotient states on cycles under constant background symbol
    ``background_symbol``; mode states are raw states in classes whose output
    under the background differs from ``zero_output``.
    """
    part, _ = tr.eventual_partition(T)
    Tq = tr.quotient_machine(T, part)
    cyc = tr.periodic_classes(Tq, background_symbol)
    nonzero_classes = [
        c for c in cyc if Tq.lam[c][background_symbol] != zero_output
    ]
    mode_raw = sorted(
        q for q in range(T.n_states) if part[q] in set(nonzero_classes)
    )
    return {
        "background_symbol": background_symbol,
        "zero_output": zero_output,
        "periodic_classes": list(cyc),
        "nonzero_periodic_classes": nonzero_classes,
        "nontrivial_persistent_mode": bool(nonzero_classes),
        "mode_states": mode_raw,
        "eventual_partition": list(part),
        "q_eventual": Tq.n_states,
    }


def environment_intervention_report(
    T: tr.Mealy,
    mode_states: Sequence[int],
    background_symbol: int = 0,
    horizon: int = 3,
) -> Dict[str, Any]:
    """Exact environmental-dependence test relative to a declared mode set A.

    Boundary interventions are evaluated from every ``q in A``; the declared
    background input symbol is constant ``background_symbol``.  Reported:
    background invariance (one step and horizon H), single-port flip effects,
    and the minimum Hamming-weight boundary intervention (one step and impulse
    followed by background for the rest of the horizon) that moves some mode
    state outside ``A``.
    """
    if not (0 <= background_symbol < T.n_inputs):
        raise ValueError("background_symbol out of range")
    if horizon < 1:
        raise ValueError("horizon >= 1 required")
    U = T.n_inputs
    A = sorted(set(int(q) for q in mode_states))
    A_set = set(A)
    empty = not A

    # Background invariance.
    one_step_violations = [
        {"q": q, "next_state": T.delta[q][background_symbol]}
        for q in A
        if T.delta[q][background_symbol] not in A_set
    ]
    horizon_violation = None
    for q in A:
        s = q
        for t in range(1, horizon + 1):
            s = T.delta[s][background_symbol]
            if s not in A_set:
                horizon_violation = {
                    "q": q,
                    "exit_step": t,
                    "exit_state": s,
                }
                break
        if horizon_violation is not None:
            break

    single_port: Dict[str, Any] = {}
    for p in range(T.n_in):
        u = background_symbol ^ (1 << p)
        w1 = None
        for q in A:
            nxt = T.delta[q][u]
            if nxt not in A_set:
                w1 = {"q": q, "u": u, "next_state": nxt}
                break
        wh = None
        for q in A:
            s = q
            for t in range(1, horizon + 1):
                u_t = u if t == 1 else background_symbol
                s = T.delta[s][u_t]
                if s not in A_set:
                    wh = {"q": q, "u": u, "exit_step": t, "exit_state": s}
                    break
            if wh is not None:
                break
        single_port[T.input_ports[p]] = {
            "port": T.input_ports[p],
            "port_index": p,
            "flip_input_symbol": u,
            "is_essential_one_step": w1 is not None,
            "is_essential_horizon": wh is not None,
            "one_step_witness": w1,
            "horizon_witness": wh,
        }

    # Minimum Hamming-weight joint intervention from the background.
    min_one = None
    min_horizon = None
    if not empty:
        for u in range(U):
            d = (u ^ background_symbol).bit_count()
            for q in A:
                if T.delta[q][u] not in A_set:
                    cand = {
                        "q": q,
                        "u": u,
                        "next_state": T.delta[q][u],
                        "hamming_distance": d,
                        "changed_ports": [
                            T.input_ports[p]
                            for p in range(T.n_in)
                            if ((u ^ background_symbol) >> p) & 1
                        ],
                    }
                    if min_one is None or (
                        cand["hamming_distance"], cand["q"], cand["u"]
                    ) < (min_one["hamming_distance"], min_one["q"], min_one["u"]):
                        min_one = cand
        for u in range(U):
            d = (u ^ background_symbol).bit_count()
            for q in A:
                s = q
                for t in range(1, horizon + 1):
                    u_t = u if t == 1 else background_symbol
                    s = T.delta[s][u_t]
                    if s not in A_set:
                        cand = {
                            "q": q,
                            "u": u,
                            "exit_step": t,
                            "exit_state": s,
                            "hamming_distance": d,
                            "changed_ports": [
                                T.input_ports[p]
                                for p in range(T.n_in)
                                if ((u ^ background_symbol) >> p) & 1
                            ],
                        }
                        if min_horizon is None or (
                            cand["hamming_distance"],
                            cand["q"],
                            cand["u"],
                            cand["exit_step"],
                        ) < (
                            min_horizon["hamming_distance"],
                            min_horizon["q"],
                            min_horizon["u"],
                            min_horizon["exit_step"],
                        ):
                            min_horizon = cand
                        break

    # Cut-all-to-zero intervention: whole-horizon clamp of every port to 0.
    cut_all_pol = cut_all_policy(T, horizon, value=0)
    cut_exits = []
    for q in A:
        run = run_policy(T, q, [background_symbol] * horizon, cut_all_pol)
        for t in range(1, horizon + 1):
            if run["states"][t] not in A_set:
                cut_exits.append(
                    {"q": q, "exit_step": t, "exit_state": run["states"][t]}
                )
                break
    mode_persistent = (not empty) and (horizon_violation is None)
    environment_dependence_found = mode_persistent and (min_one is not None)
    return {
        "background_symbol": background_symbol,
        "horizon": horizon,
        "mode_states": A,
        "mode_set_size": len(A),
        "empty_mode_set": empty,
        "background_invariant_one_step": not one_step_violations,
        "background_one_step_violations": one_step_violations,
        "background_invariant_horizon": horizon_violation is None,
        "background_horizon_violation": horizon_violation,
        "single_port_tests": single_port,
        "single_port_essential_one_step": [
            name
            for name, info in single_port.items()
            if info["is_essential_one_step"]
        ],
        "single_port_essential_horizon": [
            name
            for name, info in single_port.items()
            if info["is_essential_horizon"]
        ],
        "min_disrupting_hamming_distance_one_step": (
            min_one["hamming_distance"] if min_one else None
        ),
        "min_disrupting_witness_one_step": min_one,
        "min_disrupting_hamming_distance_horizon": (
            min_horizon["hamming_distance"] if min_horizon else None
        ),
        "min_disrupting_witness_horizon": min_horizon,
        "cut_all_default_zero_exits_mode": cut_exits,
        "cut_all_default_zero_preserves_mode": not cut_exits,
        "mode_persistent_under_background": mode_persistent,
        "environmental_dependence_found": environment_dependence_found,
    }


# ---------------------------------------------------------------------------
# Declared protocol table and policy-identity checks
# ---------------------------------------------------------------------------

def _mode_membership_trace(
    T: tr.Mealy,
    states: Sequence[int],
    mode_states: Sequence[int],
    partition: Optional[Sequence[int]] = None,
) -> Dict[str, Any]:
    A = set(int(q) for q in mode_states)
    in_mode = [s in A for s in states]
    first_exit = next(
        (t for t in range(1, len(states)) if not in_mode[t]), None
    )
    rec: Dict[str, Any] = {
        "in_mode_trace": in_mode,
        "first_exit_step": first_exit,
        "final_in_mode": in_mode[-1],
    }
    if partition is not None:
        classes = [int(partition[s]) for s in states]
        rec["quotient_class_trace"] = classes
        first_class_change = next(
            (t for t in range(1, len(classes)) if classes[t] != classes[0]), None
        )
        rec["first_class_change_step"] = first_class_change
        rec["returns_to_initial_class"] = any(
            classes[t] == classes[0] for t in range(1, len(classes))
        )
        rec["final_class"] = classes[-1]
    return rec


def intervention_protocol_table(
    T: tr.Mealy,
    initial_state: int,
    nominal_word: Sequence[int],
    mode_states: Sequence[int],
    background_symbol: int = 0,
    name_prefix: str = "",
) -> Dict[str, Any]:
    """Named do/clamp/freeze/drive/cut protocols on one declared baseline run."""
    horizon = len(nominal_word)
    all_bits = (1 << T.n_in) - 1
    bg_symbol = int(nominal_word[0] & all_bits)
    if any((int(u) & all_bits) != bg_symbol for u in nominal_word):
        raise ValueError("protocol table expects a constant nominal word")
    part, _ = tr.eventual_partition(T)
    baseline = run_policy(T, initial_state, nominal_word, identity_policy(T, horizon))
    policies: List[InterventionPolicy] = [identity_policy(T, horizon)]
    # Single-port single-step do to the flipped bit.
    for p in range(T.n_in):
        flip = 1 - ((bg_symbol >> p) & 1)
        policies.append(
            single_step_do_policy(T, horizon, p, flip, step=0)
        )
    # Joint single-step do of all ports.
    joint_flip = {p: 1 - ((bg_symbol >> p) & 1) for p in range(T.n_in)}
    policies.append(
        multi_step_do_policy(T, horizon, joint_flip, step=0, name="do(all_flip)@t=0")
    )
    # Single-port whole-horizon clamps to flipped value.
    for p in range(T.n_in):
        flip = 1 - ((bg_symbol >> p) & 1)
        policies.append(clamp_policy(T, horizon, p, flip, 0, horizon))
    # Whole-horizon clamp of all ports to flipped values.
    policies.append(
        multi_clamp_policy(
            T, horizon, joint_flip, 0, horizon, name="clamp(all_flip)",
            kind="multi_clamp",
        )
    )
    # Freeze all ports at the nominal baseline symbol (no-op on constant word).
    policies.append(freeze_all_policy(T, horizon, nominal_word, 0, horizon))
    # Cut all ports to default 0.
    policies.append(cut_all_policy(T, horizon, value=0))
    # Drive all ports with a declared pulse word (joint flip then background).
    pulse_symbols = [((bg_symbol ^ all_bits))] + [bg_symbol] * (horizon - 1)
    policies.append(
        symbol_word_policy(
            T, horizon, pulse_symbols, name="drive(pulse_then_background)"
        )
    )

    records: List[Dict[str, Any]] = []
    control_ok = True
    for pol in policies:
        treated = run_policy(T, initial_state, nominal_word, pol)
        effect = compare_runs(T, baseline, treated)
        # No-op control: same mask, nominal bits.
        ctrl_overrides: List[Dict[int, int]] = []
        for t in range(horizon):
            ctrl: Dict[int, int] = {}
            u = int(nominal_word[t]) & all_bits
            for p in range(T.n_in):
                if (pol.mask[t] >> p) & 1:
                    ctrl[p] = (u >> p) & 1
            ctrl_overrides.append(ctrl)
        ctrl_pol = _build_policy(T, "control_noop", "control", ctrl_overrides)
        ctrl = run_policy(T, initial_state, nominal_word, ctrl_pol)
        ctrl_match = (
            ctrl["outputs"] == baseline["outputs"]
            and ctrl["states"] == baseline["states"]
            and ctrl["intervened_inputs"] == baseline["intervened_inputs"]
        )
        control_ok = control_ok and ctrl_match
        mem = _mode_membership_trace(T, treated["states"], mode_states, part)
        records.append(
            {
                "policy": policy_to_dict(T, pol),
                "intervened_inputs": treated["intervened_inputs"],
                "states": treated["states"],
                "outputs": treated["outputs"],
                "effect_vs_baseline": effect,
                "control_matches_baseline": ctrl_match,
                "mode_trace": mem,
            }
        )
    return {
        "name_prefix": name_prefix,
        "initial_state": initial_state,
        "nominal_word": [int(u) for u in nominal_word],
        "baseline": {
            "states": baseline["states"],
            "outputs": baseline["outputs"],
            "mode_trace": _mode_membership_trace(
                T, baseline["states"], mode_states, part
            ),
        },
        "protocol_count": len(records),
        "all_controls_match_baseline": control_ok,
        "protocols": records,
    }


def time_resolved_do_all(
    T: tr.Mealy,
    initial_state: int,
    nominal_word: Sequence[int],
    values_by_port: Dict[int, int],
    mode_states: Sequence[int],
) -> Dict[str, Any]:
    """Apply a joint single-step do at each step tau in the horizon."""
    horizon = len(nominal_word)
    baseline = run_policy(T, initial_state, nominal_word, identity_policy(T, horizon))
    part, _ = tr.eventual_partition(T)
    records = []
    for tau in range(horizon):
        pol = multi_step_do_policy(
            T, horizon, values_by_port, step=tau, name=f"do(all_flip)@t={tau}"
        )
        treated = run_policy(T, initial_state, nominal_word, pol)
        records.append(
            {
                "tau": tau,
                "policy": policy_to_dict(T, pol),
                "states": treated["states"],
                "outputs": treated["outputs"],
                "effect_vs_baseline": compare_runs(T, baseline, treated),
                "mode_trace": _mode_membership_trace(
                    T, treated["states"], mode_states, part
                ),
            }
        )
    return {
        "initial_state": initial_state,
        "nominal_word": [int(u) for u in nominal_word],
        "records": records,
    }


def intervention_semantics_identity_checks(
    T: tr.Mealy,
    horizon: int,
    nominal_word: Sequence[int],
    initial: Optional[Sequence[int]] = None,
) -> Dict[str, Any]:
    """Exact finite checks of the semantic reductions of do/clamp/freeze/cut/drive.

    All checks are exact equalities of executed boundary behavior (and of
    mask/value arrays where the identity is structural).  Reported counts are
    number of (state, nominal word, port) compared runs.
    """
    if len(nominal_word) != horizon:
        raise ValueError("nominal_word length must equal horizon")
    S = tuple(T.initial if initial is None else sorted(set(initial)))
    U = T.n_inputs
    all_words = list(itertools.product(range(U), repeat=horizon))
    cut_clamp_checks = 0
    cut_clamp_mismatches = 0
    do_clamp_checks = 0
    do_clamp_mismatches = 0
    drive_clamp_checks = 0
    drive_clamp_mismatches = 0
    freeze_identity_checks = 0
    freeze_identity_mismatches = 0
    for p in range(T.n_in):
        for value in (0, 1):
            p_cut = cut_policy(T, horizon, p, value)
            p_clamp = clamp_policy(T, horizon, p, value, 0, horizon)
            if not policies_equal(p_cut, p_clamp):
                cut_clamp_mismatches += 1
            for q in S:
                for w in all_words:
                    cut_clamp_checks += 1
                    r1 = run_policy(T, q, w, p_cut)
                    r2 = run_policy(T, q, w, p_clamp)
                    if r1["outputs"] != r2["outputs"] or r1["states"] != r2["states"]:
                        cut_clamp_mismatches += 1
            # do over singleton equals clamp over singleton.
            for tau in range(horizon):
                p_do = single_step_do_policy(T, horizon, p, value, step=tau)
                p_cl = clamp_policy(T, horizon, p, value, tau, tau + 1)
                do_clamp_checks += 1
                if not policies_equal(p_do, p_cl):
                    do_clamp_mismatches += 1
            # constant drive equals whole-horizon clamp.
            p_drive = drive_policy(T, horizon, p, [value] * horizon)
            drive_clamp_checks += 1
            if not policies_equal(p_drive, p_clamp):
                drive_clamp_mismatches += 1
        # freeze at the nominal start bit on this constant word equals identity.
        p_freeze = freeze_policy(T, horizon, p, nominal_word, 0, horizon)
        p_identity = identity_policy(T, horizon)
        for q in S:
            freeze_identity_checks += 1
            r1 = run_policy(T, q, nominal_word, p_freeze)
            r2 = run_policy(T, q, nominal_word, p_identity)
            if r1["outputs"] != r2["outputs"] or r1["states"] != r2["states"]:
                freeze_identity_mismatches += 1
    return {
        "horizon": horizon,
        "states_checked": len(S),
        "nominal_words_checked": len(all_words),
        "cut_vs_clamp_runs_checked": cut_clamp_checks,
        "cut_vs_clamp_mismatches": cut_clamp_mismatches,
        "do_vs_singleton_clamp_policy_checks": do_clamp_checks,
        "do_vs_singleton_clamp_mismatches": do_clamp_mismatches,
        "constant_drive_vs_clamp_policy_checks": drive_clamp_checks,
        "constant_drive_vs_clamp_mismatches": drive_clamp_mismatches,
        "freeze_on_constant_nominal_vs_identity_checks": freeze_identity_checks,
        "freeze_on_constant_nominal_vs_identity_mismatches": freeze_identity_mismatches,
    }


# ---------------------------------------------------------------------------
# Identifiability: boundary interventions and toy machines
# ---------------------------------------------------------------------------

def _toy_policies_single_input(horizon: int) -> List[InterventionPolicy]:
    """All identity/do(0)/do(1) per-step policies for a one-input transducer."""
    choices: List[Optional[int]] = [None, 0, 1]
    out: List[InterventionPolicy] = []
    for idx, combo in enumerate(itertools.product(choices, repeat=horizon)):
        overrides: List[Dict[int, int]] = []
        for bit in combo:
            overrides.append({} if bit is None else {0: int(bit)})
        out.append(
            _build_policy(
                tr.make_mealy(
                    1, ("a",), ("y",), [[0, 0]], [[0, 0]], (0,)
                ),
                f"toy_policy_{idx}",
                "toy_mixed",
                overrides,
                start=0,
                end=horizon,
            )
        )
    return out


def _trace_sets_under_policy(
    T: tr.Mealy,
    policy: InterventionPolicy,
    nominal_symbol: int = 0,
) -> List[Tuple[int, ...]]:
    word = (nominal_symbol,) * policy.horizon
    return sorted(
        {tuple(run_policy(T, q, word, policy)["outputs"]) for q in T.initial}
    )


def toy_identifiability_report(horizon: int = 3) -> Dict[str, Any]:
    """Boundary-intervention equivalence of behaviorally equal toy machines.

    Enumerates all ``3**horizon`` identity/do(0)/do(1) per-step policies for a
    one-input transducer.  Shows: (i) feedthrough and a two-state hidden tracker
    (state'=a, y=a) have identical boundary output traces under every policy
    while only the tracker's raw state stores the input; (ii) an inert gauge
    counter doubles raw states with identical boundary intervention traces;
    (iii) state relabeling keeps traces equal.
    """
    feed = cy.feedthrough_machine()
    tracker = cy.hidden_tracker_machine()
    latch = cy.latch_accumulator_machine()
    latch_gauge = cy.gauge_expansion(latch, 2)
    latch_rel = cy.relabel_machine(latch, [1, 0])
    policies = _toy_policies_single_input(horizon)

    def compare_pair(T1: tr.Mealy, T2: tr.Mealy) -> Dict[str, Any]:
        equal_count = 0
        mismatch = None
        for pol in policies:
            s1 = _trace_sets_under_policy(T1, pol)
            s2 = _trace_sets_under_policy(T2, pol)
            if s1 == s2:
                equal_count += 1
            elif mismatch is None:
                mismatch = {
                    "policy": policy_to_dict(T1, pol),
                    "traces_1": [list(x) for x in s1],
                    "traces_2": [list(x) for x in s2],
                }
        return {
            "policies_checked": len(policies),
            "policy_trace_set_matches": equal_count,
            "all_match": equal_count == len(policies),
            "first_mismatch": mismatch,
        }

    def tracks_input(T: tr.Mealy) -> bool:
        if T.n_in != 1 or T.n_states <= 1:
            return False
        return all(T.delta[q][u] == u for q in range(T.n_states) for u in (0, 1))

    feed_profile = tr.cost_profile(feed)
    tracker_profile = tr.cost_profile(tracker)
    latch_profile = tr.cost_profile(latch)
    gauge_profile = tr.cost_profile(latch_gauge)
    relabel_profile = tr.cost_profile(latch_rel)
    toy_sensor_actuator_memory = {}
    for name, T in (
        ("feedthrough", feed),
        ("hidden_tracker", tracker),
        ("latch_accumulator", latch),
        ("delay2_memory", cy.delay2_memory_machine()),
        ("latch_gauge_x2", latch_gauge),
        ("latch_relabel", latch_rel),
    ):
        sensors = sensor_intervention_channels(T)
        actuators = actuator_intervention_report(T, horizon=horizon)
        memory = residual_memory_report(T, horizon=horizon)
        toy_sensor_actuator_memory[name] = {
            "raw_states": T.n_states,
            "profile_q": tr.cost_profile(T)["q"],
            "sensor_ports": [
                k for k, v in sensors.items() if v["is_sensor"]
            ],
            "actuator_classification": {
                k: v["classification"] for k, v in actuators["ports"].items()
            },
            "memory_beyond_io_eventually": memory["memory_beyond_io_eventually"],
            "memory_beyond_io_within_horizon": memory[
                "memory_beyond_io_within_horizon"
            ],
            "q_io": memory["q_io_signature_classes"],
            "q_eventual": memory["q_eventual"],
            "witness_eventual": memory["witness_eventual"],
        }

    return {
        "horizon": horizon,
        "policy_count": len(policies),
        "feedthrough_vs_hidden_tracker": {
            **compare_pair(feed, tracker),
            "behavioral_equivalent_set_mode": tr.behavioral_equivalent(
                feed, tracker, mode="set"
            ),
            "feedthrough_raw_states": feed.n_states,
            "hidden_tracker_raw_states": tracker.n_states,
            "feedthrough_tracks_input_state": tracks_input(feed),
            "hidden_tracker_tracks_input_state": tracks_input(tracker),
            "feedthrough_profile_q": feed_profile["q"],
            "hidden_tracker_profile_q": tracker_profile["q"],
        },
        "latch_vs_gauge_expansion": {
            **compare_pair(latch, latch_gauge),
            "behavioral_equivalent_set_mode": tr.behavioral_equivalent(
                latch, latch_gauge, mode="set"
            ),
            "latch_raw_states": latch.n_states,
            "gauge_raw_states": latch_gauge.n_states,
            "latch_profile_q": latch_profile["q"],
            "gauge_profile_q": gauge_profile["q"],
        },
        "latch_vs_state_relabel": {
            **compare_pair(latch, latch_rel),
            "behavioral_equivalent_indexed_mode": tr.behavioral_equivalent(
                latch, latch_rel, mode="indexed"
            ),
            "latch_raw_states": latch.n_states,
            "relabel_raw_states": latch_rel.n_states,
            "latch_profile_q": latch_profile["q"],
            "relabel_profile_q": relabel_profile["q"],
        },
        "toy_machine_verdicts": toy_sensor_actuator_memory,
    }


# ---------------------------------------------------------------------------
# Region summary and main battery
# ---------------------------------------------------------------------------

def region_configuration(
    name: str,
    rule: int,
    width: int,
    speed: int,
    horizon: int,
    background_symbol: int = 0,
    mode_states_override: Optional[Sequence[int]] = None,
    initial_state_override: Optional[int] = None,
    run_protocols: bool = True,
) -> Dict[str, Any]:
    """Full intervention/cybernetic report for one declared moving-frame region."""
    T = ob.moving_region_transducer(rule, width, speed)
    profile = tr.cost_profile(T)
    pers = persistent_mode_states(T, background_symbol=background_symbol)
    if mode_states_override is not None:
        mode_states = sorted(set(int(q) for q in mode_states_override))
        mode_source = "override"
    else:
        mode_states = list(pers["mode_states"])
        mode_source = "persistent_nonzero_quotient_classes"
    initial_state = (
        int(initial_state_override)
        if initial_state_override is not None
        else (mode_states[0] if mode_states else 0)
    )
    nominal_word = [background_symbol] * horizon
    sensors_exact = sensor_intervention_channels(T)
    horizon_ladder = sensor_horizon_ladder(T, (1, 2, 3) if horizon >= 3 else (1, horizon))
    sensors_horizon = finite_horizon_sensor_scan(T, horizon)
    actuators = actuator_intervention_report(
        T, horizon=horizon, background_symbol=background_symbol
    )
    memory = residual_memory_report(T, horizon=horizon)
    env = environment_intervention_report(
        T,
        mode_states=mode_states,
        background_symbol=background_symbol,
        horizon=horizon,
    )
    out: Dict[str, Any] = {
        "name": name,
        "rule": rule,
        "width": width,
        "speed": speed,
        "input_ports": list(T.input_ports),
        "output_ports": list(T.output_ports),
        "input_offsets": list(ob.external_relative_positions(width, speed)),
        "profile": profile,
        "persistent": pers,
        "mode_states_used": mode_states,
        "mode_source": mode_source,
        "initial_state_used": initial_state,
        "background_symbol": background_symbol,
        "horizon": horizon,
        "sensors_exact_eventual": sensors_exact,
        "sensor_horizon_ladder": horizon_ladder,
        "sensors_finite_horizon": sensors_horizon,
        "actuators": actuators,
        "memory": memory,
        "environment": env,
        "semantics_identity_checks": intervention_semantics_identity_checks(
            T, horizon, nominal_word
        ),
    }
    if run_protocols:
        out["protocol_table"] = intervention_protocol_table(
            T,
            initial_state=initial_state,
            nominal_word=nominal_word,
            mode_states=mode_states,
            background_symbol=background_symbol,
            name_prefix=name,
        )
        joint_flip = {
            p: 1 - ((background_symbol >> p) & 1) for p in range(T.n_in)
        }
        out["time_resolved_joint_flip"] = time_resolved_do_all(
            T,
            initial_state=initial_state,
            nominal_word=nominal_word,
            values_by_port=joint_flip,
            mode_states=mode_states,
        )
        per_port_time = {}
        for p in range(T.n_in):
            flip = 1 - ((background_symbol >> p) & 1)
            per_port_time[T.input_ports[p]] = time_resolved_do_all(
                T,
                initial_state=initial_state,
                nominal_word=nominal_word,
                values_by_port={p: flip},
                mode_states=mode_states,
            )
        out["time_resolved_single_port_flip"] = per_port_time
    return out


def run_all() -> Dict[str, Any]:
    """Generate all exact intervention/cybernetic reports in declared caps."""
    horizon = 3
    background_symbol = 0
    # Canonical Rule-184 width-2 speed-+1 particle, its width-1 and width-3
    # alternatives, and negative/control regions.
    configurations = [
        ("rule184_w2_v1_particle", 184, 2, 1, None, None),
        ("rule184_w1_v1_particle", 184, 1, 1, None, None),
        ("rule184_w3_v1_particle", 184, 3, 1, None, None),
        ("rule184_w1_v0_transient", 184, 1, 0, [1], 1),
        ("rule0_w2_v1_inert_control", 0, 2, 1, [1], 1),
        ("rule0_w1_v1_inert_control", 0, 1, 1, [1], 1),
        ("rule204_w1_v0_static_bit", 204, 1, 0, None, None),
    ]
    regions: Dict[str, Any] = {}
    for name, rule, width, speed, mode_override, init_override in configurations:
        regions[name] = region_configuration(
            name=name,
            rule=rule,
            width=width,
            speed=speed,
            horizon=horizon,
            background_symbol=background_symbol,
            mode_states_override=mode_override,
            initial_state_override=init_override,
            run_protocols=True,
        )

    # Single accepting-state comparisons matching the object-theory environment
    # witnesses (state 1 is the leading-edge/particle representative in all
    # three width frames: pattern 10, 1, 100).
    single_class_env = {}
    for tag, rule, width, speed in (
        ("rule184_w1_v1", 184, 1, 1),
        ("rule184_w2_v1", 184, 2, 1),
        ("rule184_w3_v1", 184, 3, 1),
    ):
        T_single = ob.moving_region_transducer(rule, width, speed)
        single_class_env[tag] = environment_intervention_report(
            T_single, mode_states=[1], background_symbol=0, horizon=horizon
        )
    canonical_single_state_env = single_class_env["rule184_w2_v1"]

    # Cost-identical negative-control comparison.
    profile_pairs = []
    for obj_name, ctrl_name in (
        ("rule184_w2_v1_particle", "rule0_w2_v1_inert_control"),
        ("rule184_w1_v1_particle", "rule0_w1_v1_inert_control"),
        ("rule184_w1_v1_particle", "rule184_w1_v0_transient"),
    ):
        po = regions[obj_name]["profile"]
        pc = regions[ctrl_name]["profile"]
        profile_pairs.append(
            {
                "object": obj_name,
                "control": ctrl_name,
                "profiles_equal": tr.compare_profiles(po, pc) == "equal",
                "object_profile_components": {
                    k: po[k]
                    for k in (
                        "q",
                        "state_bits",
                        "clock_bits",
                        "input_bits_per_step",
                        "output_bits_per_step",
                        "transition_entries",
                        "program_bits",
                    )
                },
                "object_nontrivial_persistent_mode": regions[obj_name]["persistent"][
                    "nontrivial_persistent_mode"
                ],
                "control_nontrivial_persistent_mode": regions[ctrl_name]["persistent"][
                    "nontrivial_persistent_mode"
                ],
                "object_sensor_ports": [
                    k
                    for k, v in regions[obj_name]["sensors_exact_eventual"].items()
                    if v["is_sensor"]
                ],
                "control_sensor_ports": [
                    k
                    for k, v in regions[ctrl_name]["sensors_exact_eventual"].items()
                    if v["is_sensor"]
                ],
                "object_memory_beyond_io_eventually": regions[obj_name]["memory"][
                    "memory_beyond_io_eventually"
                ],
                "control_memory_beyond_io_eventually": regions[ctrl_name]["memory"][
                    "memory_beyond_io_eventually"
                ],
            }
        )

    # Cross-region comparison table for quick scanning.
    summary_rows = []
    for name, reg in regions.items():
        summary_rows.append(
            {
                "name": name,
                "rule": reg["rule"],
                "width": reg["width"],
                "speed": reg["speed"],
                "profile": {
                    k: reg["profile"][k]
                    for k in (
                        "q",
                        "state_bits",
                        "input_bits_per_step",
                        "output_bits_per_step",
                        "transition_entries",
                        "program_bits",
                    )
                },
                "nontrivial_persistent_mode": reg["persistent"][
                    "nontrivial_persistent_mode"
                ],
                "mode_states": reg["mode_states_used"],
                "sensor_ports": [
                    k
                    for k, v in reg["sensors_exact_eventual"].items()
                    if v["is_sensor"]
                ],
                "all_ports_sensors_horizon3": reg["sensors_finite_horizon"][
                    "all_ports_sensors_within_horizon"
                ],
                "actuator_classifications": {
                    k: v["classification"]
                    for k, v in reg["actuators"]["ports"].items()
                },
                "memory_beyond_io_eventually": reg["memory"][
                    "memory_beyond_io_eventually"
                ],
                "memory_beyond_io_within_horizon": reg["memory"][
                    "memory_beyond_io_within_horizon"
                ],
                "memory_excess_bits_eventual": reg["memory"][
                    "excess_memory_bits_eventual"
                ],
                "mode_persistent_under_background": reg["environment"][
                    "mode_persistent_under_background"
                ],
                "environmental_dependence_found": reg["environment"][
                    "environmental_dependence_found"
                ],
                "min_disrupting_hamming_distance_one_step": reg["environment"][
                    "min_disrupting_hamming_distance_one_step"
                ],
                "min_disrupting_changed_ports": (
                    reg["environment"]["min_disrupting_witness_one_step"][
                        "changed_ports"
                    ]
                    if reg["environment"]["min_disrupting_witness_one_step"]
                    else None
                ),
            }
        )

    toys = toy_identifiability_report(horizon=horizon)
    semantics_totals: Dict[str, int] = {}
    for reg in regions.values():
        sem = reg["semantics_identity_checks"]
        for key in (
            "cut_vs_clamp_runs_checked",
            "cut_vs_clamp_mismatches",
            "do_vs_singleton_clamp_policy_checks",
            "do_vs_singleton_clamp_mismatches",
            "constant_drive_vs_clamp_policy_checks",
            "constant_drive_vs_clamp_mismatches",
            "freeze_on_constant_nominal_vs_identity_checks",
            "freeze_on_constant_nominal_vs_identity_mismatches",
        ):
            semantics_totals[key] = semantics_totals.get(key, 0) + int(sem[key])
    return {
        "lane": "round9_object_intervention",
        "model": {
            "rule_convention": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "moving_region_transducer": "experiments.round9_object_theory.objects.moving_region_transducer",
            "state": "core row bits; open-boundary input ports = external relative positions; declared readout = state edge pair",
            "intervention_definition": "per-step per-port bit override: u'_t = (u_t & ~mask_t) | (value_t & mask_t)",
            "intervention_forms": ["do", "clamp", "freeze", "drive", "cut"],
            "output_convention": "Mealy output y_t = lam(q_t, u'_t); states q_{t+1} = delta(q_t, u'_t)",
            "cost_vector_components_kept_separate": [
                "q",
                "state_bits",
                "clock_bits",
                "input_bits_per_step",
                "output_bits_per_step",
                "transition_entries",
                "program_bits",
            ],
            "arithmetic": "exact integer / Boolean; no floating point",
        },
        "scope": {
            "horizon": horizon,
            "background_symbol": background_symbol,
            "configurations": [c[0] for c in configurations],
            "sensor_horizon_ladder": (
                [1, 2, 3] if horizon >= 3 else [1, horizon]
            ),
            "toy_policy_horizon": horizon,
            "bounded_searches": {
                "sensor_exact_eventual": "full state-pair product BFS per declared machine (finite, exact)",
                "finite_horizon_sensor_scan": "exhaustive over initial states x others x continuation words per port",
                "actuator_forcing_scan": "exhaustive over all input words of length horizon",
                "protocol_table": "finite named policy battery per region",
            },
            "not_claimed": [
                "asymptotic scaling or absence of objects beyond declared caps",
                "physical/protocol cost or energy from the declared transducer cost tuple",
                "agency from low description length or raw internal state counts",
                "identifiability of internal mechanism beyond declared boundary interventions",
            ],
        },
        "regions": regions,
        "single_class_mode_environment": single_class_env,
        "canonical_single_state_mode_environment": canonical_single_state_env,
        "cost_identical_controls": profile_pairs,
        "summary_rows": summary_rows,
        "semantics_identity_totals": semantics_totals,
        "toy_identifiability": toys,
    }
