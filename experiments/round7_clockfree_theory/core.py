"""Round 7 lane 1: clock-free interaction/interface contextual realization.

Exact finite theory; all checks use finite tables and integer arithmetic.

Core objects
------------
``InterfaceProcess``
    A time-invariant, event-driven deterministic transducer: finite state set
    ``S``, nonempty initial set ``S0``, declared local event alphabet
    ``Sigma`` (port-event labels), partial transition ``delta: S x Sigma -> S``.
    There is no global step index in the semantics.  An event absent from
    ``delta(s, .)`` is *blocked* at ``s``; ``En(s) = {e : delta(s,e) defined}``.

``compose``
    Synchronous composition over a finite bus of global events ``E`` with
    partial projection maps ``pi_i: E -> Sigma_i``.  A global event ``e`` is
    enabled at a product state iff every component that projects ``e`` enables
    its local projection; components without a projection stutter.  This is
    associative/commutative up to state relabelling and gives trace
    compositionality: ``Tr(prod) = {w in E* : pi_i(w) in Tr(P_i) for all i}``.

``phase_clock_region`` / ``clock_source``
    Explicit phase clock: the region is time-invariant over tagged events
    ``(t, a, b)`` (phase ``t`` is data carried by the event, not hidden time);
    a separate clock process emits ``("phase", t)`` in order and is charged.

Mealy embedding
---------------
``mealy_to_interface`` embeds a finite deterministic Mealy machine into an
interface process over events ``(a, b)``; on reachable states, ``(a,b)`` is
enabled exactly when ``b = lambda(s,a)``.  ``interface_to_mealy`` inverts this
on open-loop-functional processes.  The embedding preserves state count,
transition-entry count and open-loop behavior, which yields the exact collapse
of the unclocked open-loop interface model to Round-6 time-invariant Mealy
machines (Theorem A) and the recovery theorem for the explicit phase clock
(Theorem B).
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass
from typing import Any, Hashable, Iterable, Mapping, Sequence

from experiments.contextual_theory.model import MealyMachine, validate_machine
from experiments.round6_invariant.core import layered_profile


def ceil_log2(n: int) -> int:
    """Smallest b >= 0 with 2**b >= n (n >= 1)."""
    if n < 1:
        raise ValueError("ceil_log2 expects a positive count")
    return 0 if n == 1 else (n - 1).bit_length()


# ---------------------------------------------------------------------------
# Interface processes
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class InterfaceProcess:
    """Finite time-invariant event-driven deterministic interface process.

    ``ports`` is optional interface metadata: tuples ``(port_name, direction)``
    with direction in ``{"in", "out", "internal"}``.  Event labels in
    ``alphabet`` are opaque finite values (e.g. ``(a, b)`` or ``(t, a, b)``).
    """

    name: str
    states: tuple[Hashable, ...]
    initial: tuple[Hashable, ...]
    alphabet: tuple[Hashable, ...]
    transition: Mapping[tuple[Hashable, Hashable], Hashable]
    ports: tuple[tuple[str, str], ...] = ()


VALID_DIRECTIONS = frozenset({"in", "out", "internal"})


def validate_process(process: InterfaceProcess) -> None:
    if not process.states:
        raise ValueError(f"{process.name}: states must be nonempty")
    if not process.initial:
        raise ValueError(f"{process.name}: initial states must be nonempty")
    states = set(process.states)
    alph = set(process.alphabet)
    if len(states) != len(process.states):
        raise ValueError(f"{process.name}: duplicate states")
    if len(alph) != len(process.alphabet):
        raise ValueError(f"{process.name}: duplicate event labels in alphabet")
    if not set(process.initial) <= states:
        raise ValueError(f"{process.name}: initial states must lie in states")
    for key, target in process.transition.items():
        if not isinstance(key, tuple) or len(key) != 2:
            raise ValueError(f"{process.name}: transition keys must be (state, event)")
        s, e = key
        if s not in states:
            raise ValueError(f"{process.name}: transition state {s!r} not declared")
        if e not in alph:
            raise ValueError(f"{process.name}: transition event {e!r} not in alphabet")
        if target not in states:
            raise ValueError(f"{process.name}: transition target {target!r} not declared")
    port_names: set[str] = set()
    for item in process.ports:
        if not isinstance(item, tuple) or len(item) != 2:
            raise ValueError(f"{process.name}: ports must be (name, direction) pairs")
        pname, direction = item
        if pname in port_names:
            raise ValueError(f"{process.name}: duplicate port {pname!r}")
        if direction not in VALID_DIRECTIONS:
            raise ValueError(f"{process.name}: invalid port direction {direction!r}")
        port_names.add(pname)


def enabled_events(process: InterfaceProcess, state: Hashable) -> tuple[Hashable, ...]:
    """Enabled local events at ``state`` in declared alphabet order."""
    return tuple(e for e in process.alphabet if (state, e) in process.transition)


def enabled_set(process: InterfaceProcess, state: Hashable) -> frozenset[Hashable]:
    return frozenset(enabled_events(process, state))


def blocked_set(process: InterfaceProcess, state: Hashable) -> frozenset[Hashable]:
    return frozenset(process.alphabet) - enabled_set(process, state)


def quiescent_states(process: InterfaceProcess) -> tuple[Hashable, ...]:
    return tuple(s for s in process.states if not enabled_events(process, s))


def used_events(process: InterfaceProcess) -> tuple[Hashable, ...]:
    """Declared events that occur as labels of at least one transition."""
    seen = {e for (_s, e) in process.transition}
    return tuple(e for e in process.alphabet if e in seen)


def initial_override(
    process: InterfaceProcess, initial: Iterable[Hashable] | None
) -> tuple[Hashable, ...]:
    if initial is None:
        return tuple(process.initial)
    init = tuple(initial)
    if not init:
        raise ValueError(f"{process.name}: initial override must be nonempty")
    if not set(init) <= set(process.states):
        raise ValueError(f"{process.name}: initial override outside states")
    return init


# ---------------------------------------------------------------------------
# Reachability, traces, blocking, quiescence
# ---------------------------------------------------------------------------

def reachable_layers(
    process: InterfaceProcess,
    max_len: int,
    initial: Iterable[Hashable] | None = None,
) -> list[frozenset[Hashable]]:
    """Exact-length reachable state sets for words of length 0..max_len.

    Layers are sets of states reachable by at least one event word of exact
    length ``j``.  Repeated states remain in later layers.
    """
    if max_len < 0:
        raise ValueError("max_len must be nonnegative")
    init = frozenset(initial_override(process, initial))
    layers: list[frozenset[Hashable]] = [init]
    for _ in range(max_len):
        nxt: set[Hashable] = set()
        for s in layers[-1]:
            for e in enabled_events(process, s):
                nxt.add(process.transition[(s, e)])
        layers.append(frozenset(nxt))
    return layers


def reachable_states(
    process: InterfaceProcess,
    max_len: int,
    initial: Iterable[Hashable] | None = None,
) -> frozenset[Hashable]:
    return frozenset().union(*reachable_layers(process, max_len, initial))


def trace_pairs(
    process: InterfaceProcess,
    max_len: int,
    initial: Iterable[Hashable] | None = None,
) -> set[tuple[tuple[Hashable, ...], Hashable]]:
    """All exact pairs ``(word, end_state)`` with ``len(word) <= max_len``."""
    if max_len < 0:
        raise ValueError("max_len must be nonnegative")
    init = initial_override(process, initial)
    current: set[tuple[tuple[Hashable, ...], Hashable]] = {
        ((), s) for s in init
    }
    everything: set[tuple[tuple[Hashable, ...], Hashable]] = set(current)
    for _ in range(max_len):
        nxt: set[tuple[tuple[Hashable, ...], Hashable]] = set()
        for word, s in current:
            for e in enabled_events(process, s):
                nxt.add((word + (e,), process.transition[(s, e)]))
        everything |= nxt
        current = nxt
        if not current:
            break
    return everything


def trace_language(
    process: InterfaceProcess,
    max_len: int,
    initial: Iterable[Hashable] | None = None,
) -> set[tuple[Hashable, ...]]:
    """Prefix-closed finite trace language truncated at length max_len."""
    return {word for word, _s in trace_pairs(process, max_len, initial)}


def end_states(
    process: InterfaceProcess,
    word: Sequence[Hashable],
    initial: Iterable[Hashable] | None = None,
) -> frozenset[Hashable]:
    """States reached by an exact word from the initial set (empty if blocked)."""
    current = set(initial_override(process, initial))
    for e in word:
        nxt: set[Hashable] = set()
        for s in current:
            key = (s, e)
            if key in process.transition:
                nxt.add(process.transition[key])
        current = nxt
        if not current:
            break
    return frozenset(current)


def maximal_trace_language(
    process: InterfaceProcess,
    max_len: int,
    initial: Iterable[Hashable] | None = None,
) -> set[tuple[Hashable, ...]]:
    """Traces <= max_len that either end quiescent or hit length max_len.

    A trace is included if it is a trace and (len == max_len or all end states
    are quiescent).  This makes finite runs with bounded horizon explicit.
    """
    pairs = trace_pairs(process, max_len, initial)
    sink: set[tuple[Hashable, ...]] = set()
    for word, s in pairs:
        if len(word) == max_len or not enabled_events(process, s):
            sink.add(word)
    return sink


def is_quiescent_trace(
    process: InterfaceProcess,
    word: Sequence[Hashable],
    initial: Iterable[Hashable] | None = None,
) -> bool:
    ends = end_states(process, word, initial)
    return bool(ends) and all(not enabled_events(process, s) for s in ends)


# ---------------------------------------------------------------------------
# Bus composition, projections, observation, feedback
# ---------------------------------------------------------------------------

def project_trace(
    word: Sequence[Hashable],
    projection: Mapping[Hashable, Hashable],
) -> tuple[Hashable, ...]:
    """Apply a partial event projection, deleting events with no projection."""
    return tuple(projection[e] for e in word if e in projection)


def compose(
    processes: Sequence[InterfaceProcess],
    bus_events: Sequence[Hashable],
    projections: Sequence[Mapping[Hashable, Hashable]],
    name: str | None = None,
    ports: tuple[tuple[str, str], ...] | None = None,
) -> InterfaceProcess:
    """Synchronous bus composition of deterministic interface processes.

    ``projections[i]`` is a partial map from global bus events to local events
    of ``processes[i]``.  A global event with no projection into component ``i``
    leaves that component stuttering (state unchanged, no blocking).  Every
    global event must be projected by at least one component.
    """
    if not processes:
        raise ValueError("compose requires at least one process")
    if len(projections) != len(processes):
        raise ValueError("projections length must match number of processes")
    for p in processes:
        validate_process(p)
    bus = tuple(bus_events)
    if len(set(bus)) != len(bus):
        raise ValueError("duplicate bus events")
    for i, (p, proj) in enumerate(zip(processes, projections)):
        local = set(p.alphabet)
        for e, le in proj.items():
            if e not in bus:
                raise ValueError(f"projection {i} maps undeclared bus event {e!r}")
            if le not in local:
                raise ValueError(
                    f"projection {i} maps to {le!r} not in alphabet of {p.name}"
                )
    for e in bus:
        if not any(e in proj for proj in projections):
            raise ValueError(f"bus event {e!r} is not projected by any component")

    state_vectors = tuple(
        itertools.product(*[tuple(p.states) for p in processes])
    )
    initial_vectors = tuple(
        itertools.product(*[tuple(p.initial) for p in processes])
    )
    transition: dict[tuple[tuple[Hashable, ...], Hashable], tuple[Hashable, ...]] = {}
    for vec in state_vectors:
        for e in bus:
            nxt = list(vec)
            ok = True
            for i, (p, proj) in enumerate(zip(processes, projections)):
                if e in proj:
                    le = proj[e]
                    key = (vec[i], le)
                    if key not in p.transition:
                        ok = False
                        break
                    nxt[i] = p.transition[key]
            if ok:
                transition[(vec, e)] = tuple(nxt)

    if ports is None:
        merged: list[tuple[str, str]] = []
        seen: set[str] = set()
        for p in processes:
            for item in p.ports:
                if item[0] not in seen:
                    seen.add(item[0])
                    merged.append(item)
        ports = tuple(merged)

    result = InterfaceProcess(
        name=name or "||".join(p.name for p in processes),
        states=state_vectors,
        initial=initial_vectors,
        alphabet=bus,
        transition=transition,
        ports=ports,
    )
    validate_process(result)
    return result


def compose_with_identity(
    process: InterfaceProcess,
    name: str | None = None,
) -> InterfaceProcess:
    """One-component bus composition (identity projection)."""
    return compose(
        [process],
        process.alphabet,
        [{e: e for e in process.alphabet}],
        name=name or process.name,
        ports=process.ports,
    )


def observe_trace(
    word: Sequence[Hashable],
    obs_events: Iterable[Hashable] | None = None,
    obs_map: Mapping[Hashable, Hashable | None] | None = None,
) -> tuple[Hashable, ...]:
    """Project an event word to the declared observation."""
    if obs_map is not None:
        out = []
        for e in word:
            if e in obs_map and obs_map[e] is not None:
                out.append(obs_map[e])
        return tuple(out)
    if obs_events is None:
        return tuple(word)
    allowed = set(obs_events)
    return tuple(e for e in word if e in allowed)


def observe_language(
    language: Iterable[tuple[Hashable, ...]],
    obs_events: Iterable[Hashable] | None = None,
    obs_map: Mapping[Hashable, Hashable | None] | None = None,
) -> set[tuple[Hashable, ...]]:
    return {observe_trace(w, obs_events, obs_map) for w in language}


def all_words(events: Sequence[Hashable], max_len: int):
    """Deterministic generator over all words of length <= max_len."""
    for k in range(max_len + 1):
        for word in itertools.product(events, repeat=k):
            yield tuple(word)


def trace_composition_table(
    processes: Sequence[InterfaceProcess],
    bus_events: Sequence[Hashable],
    projections: Sequence[Mapping[Hashable, Hashable]],
    max_len: int,
    name: str | None = None,
) -> dict[str, Any]:
    """Exact check of trace compositionality on a bus up to length max_len."""
    product = compose(processes, bus_events, projections, name=name)
    lhs = trace_language(product, max_len)
    components_traces = [
        trace_language(p, max_len, initial=p.initial) for p in processes
    ]
    rhs: set[tuple[Hashable, ...]] = set()
    for word in all_words(tuple(bus_events), max_len):
        ok = True
        for proj, lang in zip(projections, components_traces):
            if project_trace(word, proj) not in lang:
                ok = False
                break
        if ok:
            rhs.add(word)
    return {
        "product": product,
        "lhs_size": len(lhs),
        "rhs_size": len(rhs),
        "mismatches_lhs_minus_rhs": sorted(lhs - rhs),
        "mismatches_rhs_minus_lhs": sorted(rhs - lhs),
        "equal": lhs == rhs,
    }


def enabled_state_formula(
    processes: Sequence[InterfaceProcess],
    state_vector: tuple[Hashable, ...],
    bus_events: Sequence[Hashable],
    projections: Sequence[Mapping[Hashable, Hashable]],
) -> frozenset[Hashable]:
    """Independent computation of the enabled bus events of a product state."""
    enabled = []
    for e in bus_events:
        ok = True
        for p, proj, s in zip(processes, projections, state_vector):
            if e in proj and (s, proj[e]) not in p.transition:
                ok = False
                break
        if ok:
            enabled.append(e)
    return frozenset(enabled)


# ---------------------------------------------------------------------------
# Cost vector
# ---------------------------------------------------------------------------

def cost_from_layers(
    process: InterfaceProcess,
    layers: Sequence[Iterable[Hashable]],
    horizon: int,
) -> dict[str, Any]:
    """Cost vector from the reachable state sets at global lengths 0..horizon.

    ``state_bits = ceil(log2(|Reach_{<=h}|))`` (persistent state bits).
    ``table_entries`` counts enabled transitions of the process out of states
    reachable at global lengths < h (the entries needed to produce behavior up
    to horizon h; transitions out of layer-h-only states are unconstrained,
    matching Round-6 accounting).  ``declared_alphabet_size`` is the declared
    interface protocol alphabet, while ``used_event_count`` counts events that
    actually label those needed transitions.
    """
    layer_sets = [frozenset(layer) for layer in layers]
    if len(layer_sets) != horizon + 1:
        raise ValueError("layers must have horizon + 1 entries")
    reach_le: set[Hashable] = set().union(*layer_sets) if layer_sets else set()
    reach_lt: set[Hashable] = (
        set().union(*layer_sets[:horizon]) if horizon >= 1 else set()
    )
    entries = 0
    used: set[Hashable] = set()
    for s in reach_lt:
        for e in enabled_events(process, s):
            entries += 1
            used.add(e)
    n_le = len(reach_le)
    return {
        "horizon": horizon,
        "reachable_counts_by_length": [len(layer) for layer in layer_sets],
        "states_le_h": n_le,
        "states_lt_h": len(reach_lt),
        "state_bits": ceil_log2(n_le) if n_le > 0 else 0,
        "table_entries": entries,
        "declared_alphabet_size": len(process.alphabet),
        "used_event_count": len(used),
        "port_count": len(process.ports),
        "total_transition_entries": len(process.transition),
    }


def process_cost(
    process: InterfaceProcess,
    horizon: int,
    initial: Iterable[Hashable] | None = None,
) -> dict[str, Any]:
    layers = reachable_layers(process, horizon, initial)
    return cost_from_layers(process, layers, horizon)


def closed_component_cost(
    processes: Sequence[InterfaceProcess],
    bus_events: Sequence[Hashable],
    projections: Sequence[Mapping[Hashable, Hashable]],
    index: int,
    horizon: int,
    product: InterfaceProcess | None = None,
) -> dict[str, Any]:
    """Cost of one component as actually reachable in the closed bus system.

    One global bus event is one interaction step; horizon counts global events.
    """
    if product is None:
        product = compose(processes, bus_events, projections)
    product_layers = reachable_layers(product, horizon)
    comp_layers = [
        frozenset(vec[index] for vec in layer) for layer in product_layers
    ]
    return cost_from_layers(processes[index], comp_layers, horizon)


# ---------------------------------------------------------------------------
# Mealy <-> interface embedding and open-loop protocol
# ---------------------------------------------------------------------------

def mealy_to_interface(
    machine: MealyMachine,
    name: str | None = None,
) -> InterfaceProcess:
    """Embed Mealy machine into interface process on events ``(a, b)``.

    Declared alphabet is the full protocol event set ``A x B``.  At state ``s``
    the only enabled event with first coordinate ``a`` is
    ``(a, lambda(s, a))``; events ``(a, b') != (a, lambda(s,a))`` are blocked.
    """
    validate_machine(machine)
    events = tuple((a, b) for a in machine.inputs for b in machine.outputs)
    transition: dict[tuple[Hashable, Hashable], Hashable] = {}
    for s in machine.states:
        for a in machine.inputs:
            b = machine.output[(s, a)]
            transition[(s, (a, b))] = machine.transition[(s, a)]
    return InterfaceProcess(
        name=name or f"{machine.name}/interface",
        states=tuple(machine.states),
        initial=tuple(machine.initial),
        alphabet=events,
        transition=transition,
        ports=(("req", "in"), ("resp", "out")),
    )


def interface_to_mealy(
    process: InterfaceProcess,
    name: str | None = None,
    inputs: Sequence[Hashable] | None = None,
    outputs: Sequence[Hashable] | None = None,
) -> MealyMachine:
    """Invert ``mealy_to_interface`` on total functional open-loop processes.

    If ``inputs``/``outputs`` are omitted they are inferred from the event
    labels ``(a, b)`` in declared alphabet order (so output symbols never used
    by any state are not recoverable without an explicit hint).
    """
    validate_process(process)
    inferred_inputs: list[Hashable] = []
    inferred_outputs: list[Hashable] = []
    for e in process.alphabet:
        if not isinstance(e, tuple) or len(e) != 2:
            raise ValueError(f"{process.name}: expected (input, output) events")
        a, b = e
        if a not in inferred_inputs:
            inferred_inputs.append(a)
        if b not in inferred_outputs:
            inferred_outputs.append(b)
    ins = tuple(inputs) if inputs is not None else tuple(inferred_inputs)
    outs = tuple(outputs) if outputs is not None else tuple(inferred_outputs)
    transition: dict[tuple[Hashable, Hashable], Hashable] = {}
    output: dict[tuple[Hashable, Hashable], Hashable] = {}
    for s in process.states:
        for a in ins:
            matches = [
                b
                for b in outs
                if (s, (a, b)) in process.transition
            ]
            if len(matches) != 1:
                raise ValueError(
                    f"{process.name}: state {s!r} input {a!r} has {len(matches)} outputs"
                )
            b = matches[0]
            output[(s, a)] = b
            transition[(s, a)] = process.transition[(s, (a, b))]
    machine = MealyMachine(
        name=name or f"{process.name}/mealy",
        states=tuple(process.states),
        inputs=ins,
        outputs=outs,
        transition=transition,
        output=output,
        initial=tuple(process.initial),
    )
    validate_machine(machine)
    return machine


def required_open_loop_traces(
    machine: MealyMachine,
    source_initial: Hashable,
    horizon: int,
) -> set[tuple[tuple[Hashable, Hashable], ...]]:
    """All required ``(a, b)`` event words of length <= horizon from one initial."""
    validate_machine(machine)
    result: set[tuple[tuple[Hashable, Hashable], ...]] = set()

    def rec(s: Hashable, rem: int, prefix: tuple[tuple[Hashable, Hashable], ...]) -> None:
        result.add(prefix)
        if rem == 0:
            return
        for a in machine.inputs:
            b = machine.output[(s, a)]
            rec(
                machine.transition[(s, a)],
                rem - 1,
                prefix + ((a, b),),
            )

    rec(source_initial, horizon, ())
    return result


def verify_interface_open_loop(
    process: InterfaceProcess,
    source: MealyMachine,
    initial_map: Mapping[Hashable, Hashable],
    horizon: int,
    require_full_protocol_alphabet: bool = True,
) -> dict[str, Any]:
    """Exact verification of an interface realization against a Mealy source.

    Every source initial state ``s0`` must map to ``initial_map[s0]``.  For all
    source input words of length <= horizon, the process must enable exactly
    one ``(a, b)`` event for input ``a`` at every reached state, with ``b``
    equal to the source output, and its successor must continue correctly.
    Extra enabled events with the same ``a`` and a different ``b`` make the
    realization invalid because the open-loop environment enables all events.
    """
    validate_process(process)
    validate_machine(source)
    events_expected = {
        (a, b) for a in source.inputs for b in source.outputs
    }
    if require_full_protocol_alphabet:
        alphabet_ok = set(process.alphabet) == events_expected
    else:
        alphabet_ok = set(process.alphabet) <= events_expected
    memo: dict[tuple[int, Hashable, Hashable], bool] = {}

    def rec(rem: int, s: Hashable, u: Hashable) -> bool:
        if rem == 0:
            return True
        key = (rem, s, u)
        if key in memo:
            return memo[key]
        ok = True
        for a in source.inputs:
            events = [
                (a, b)
                for (aa, b) in process.alphabet
                if aa == a and (u, (aa, b)) in process.transition
            ]
            if len(events) != 1:
                ok = False
                break
            aa, b = events[0]
            if b != source.output[(s, a)]:
                ok = False
                break
            u2 = process.transition[(u, (aa, b))]
            if not rec(rem - 1, source.transition[(s, a)], u2):
                ok = False
                break
        memo[key] = ok
        return ok

    valid = alphabet_ok and all(
        s0 in initial_map and rec(horizon, s0, initial_map[s0])
        for s0 in source.initial
    )
    return {
        "valid": valid,
        "alphabet_ok": alphabet_ok,
        "horizon": horizon,
        "initial_map": {str(k): v for k, v in initial_map.items()},
        "states_checked": len({(k[0], k[1], k[2]) for k in memo}),
    }


def open_loop_env(horizon: int, inputs: Sequence[Hashable]) -> InterfaceProcess:
    """Open-loop driver: at phases 0..T-1 offers every input; then quiescent.

    Local alphabet is the input alphabet ``A``; projection from a bus event
    ``(a, b)`` is ``a`` (the environment chooses the request and does not
    constrain or observe the response; b is constrained by the region).
    """
    if horizon < 0:
        raise ValueError("horizon must be nonnegative")
    ins = tuple(inputs)
    if not ins:
        raise ValueError("inputs must be nonempty")
    states = tuple(range(horizon + 1))
    transition = {
        (t, a): t + 1 for t in range(horizon) for a in ins
    }
    process = InterfaceProcess(
        name=f"open_loop_env_T{horizon}",
        states=states,
        initial=(0,),
        alphabet=ins,
        transition=transition,
        ports=(("req", "out"),),
    )
    validate_process(process)
    return process


def open_loop_bus(
    inputs: Sequence[Hashable],
    outputs: Sequence[Hashable],
) -> tuple[tuple[Hashable, ...], tuple[Mapping[Hashable, Hashable], ...]]:
    """Bus events ``(a,b)`` with projections [region identity, environment a]."""
    events = tuple((a, b) for a in inputs for b in outputs)
    region_proj = {e: e for e in events}
    env_proj = {e: e[0] for e in events}
    return events, (region_proj, env_proj)


def unclocked_open_loop_system(
    source: MealyMachine,
    candidate: MealyMachine,
    horizon: int,
    name: str | None = None,
) -> dict[str, Any]:
    """Compose interface encoding of candidate with the open-loop driver."""
    region = mealy_to_interface(candidate)
    env = open_loop_env(horizon, source.inputs)
    events, (region_proj, env_proj) = open_loop_bus(
        source.inputs, source.outputs
    )
    product = compose(
        [region, env],
        events,
        [region_proj, env_proj],
        name=name or f"open-loop-{candidate.name}-T{horizon}",
        ports=region.ports,
    )
    return {
        "region": region,
        "environment": env,
        "product": product,
        "bus_events": events,
        "projections": (region_proj, env_proj),
    }


# ---------------------------------------------------------------------------
# Explicit phase clock construction and verification
# ---------------------------------------------------------------------------

def clock_source(horizon: int) -> InterfaceProcess:
    """Minimal acyclic phase source: emits ("phase", t) for t=0..T-1 then stops.

    States 0..T, initial 0, transition (t, ("phase", t)) -> t+1 for t < T.
    State T is quiescent.  Cost: T+1 states, ceil(log2(T+1)) bits, T entries,
    T declared phase events, 1 output port.
    """
    if horizon < 1:
        raise ValueError("clock source horizon must be positive")
    phases = tuple(("phase", t) for t in range(horizon))
    transition = {
        (t, ("phase", t)): t + 1 for t in range(horizon)
    }
    process = InterfaceProcess(
        name=f"clock_source_T{horizon}",
        states=tuple(range(horizon + 1)),
        initial=(0,),
        alphabet=phases,
        transition=transition,
        ports=(("phase", "out"),),
    )
    validate_process(process)
    return process


def phase_clock_region(
    source: MealyMachine,
    horizon: int,
    name: str | None = None,
) -> dict[str, Any]:
    """Explicit-phase-clock region encoding the minimal layered realization.

    The region has ``q = max_{t<T} q_t`` states with state ids ``0..q-1``.  At
    phase ``t`` the reachable states are ``0..q_t-1`` (reusing the same state
    universe across layers, which is sound because phase is part of the event
    label).  Enabled event at state ``c`` (meaning layer-``t`` residual class
    ``c``) is ``(t, a, lambda_t(c, a))``; its target is the class id of the
    successor residual at layer ``t+1``.  At ``t = T-1`` the target is class 0
    (the terminal residual class), which is already in ``0..q-1``.

    The region is time-invariant over its event alphabet
    ``Phase_T x A x B``: no hidden time index appears; phase ``t`` is event
    data supplied by the explicitly charged clock source.
    """
    validate_machine(source)
    if horizon < 1:
        raise ValueError("horizon must be positive for a phase clock region")
    profile = layered_profile(source, horizon)
    T = horizon
    classes = profile["classes"]  # classes[t] for t=0..T
    class_of = profile["class_of"]
    q_counts = [len(classes[t]) for t in range(T)]
    q = max(q_counts)
    inputs = tuple(source.inputs)
    outputs = tuple(source.outputs)
    states = tuple(range(q))
    events = tuple(
        (t, a, b) for t in range(T) for a in inputs for b in outputs
    )
    transition: dict[tuple[Hashable, Hashable], Hashable] = {}
    for t in range(T):
        for c, group in enumerate(classes[t]):
            rep = group[0]
            for a in inputs:
                b = source.output[(rep, a)]
                successor = source.transition[(rep, a)]
                next_class = class_of[t + 1][successor]
                transition[(c, (t, a, b))] = next_class
    initial_map = {s0: class_of[0][s0] for s0 in source.initial}
    initial_states = tuple(sorted(set(initial_map.values())))
    process = InterfaceProcess(
        name=name or f"{source.name}/phase-clock-T{T}",
        states=states,
        initial=initial_states,
        alphabet=events,
        transition=transition,
        ports=(("phase", "in"), ("req", "in"), ("resp", "out")),
    )
    validate_process(process)
    return {
        "process": process,
        "initial_map": initial_map,
        "profile": profile,
        "q_t_counts": q_counts,
        "q": q,
    }


def phase_clock_bus_for(
    inputs: Sequence[Hashable],
    outputs: Sequence[Hashable],
    horizon: int,
) -> tuple[
    tuple[Hashable, ...],
    Mapping[Hashable, Hashable],
    Mapping[Hashable, Hashable],
    Mapping[Hashable, Hashable],
]:
    """Bus events ``(t,a,b)`` with projections [region identity, clock, env]."""
    events = tuple(
        (t, a, b) for t in range(horizon) for a in inputs for b in outputs
    )
    region_proj = {e: e for e in events}
    clock_proj = {e: ("phase", e[0]) for e in events}
    env_proj = {e: e[1] for e in events}
    return events, region_proj, clock_proj, env_proj


def verify_phase_clock_region(
    process: InterfaceProcess,
    source: MealyMachine,
    initial_map: Mapping[Hashable, Hashable],
    horizon: int,
) -> dict[str, Any]:
    """Exact validity of a phase-clock region against source for all words <= T."""
    validate_process(process)
    validate_machine(source)
    memo: dict[tuple[int, Hashable, Hashable], bool] = {}

    def rec(rem: int, s: Hashable, u: Hashable, t: int) -> bool:
        if rem == 0:
            return True
        key = (rem, s, u)
        if key in memo:
            return memo[key]
        ok = True
        for a in source.inputs:
            b = source.output[(s, a)]
            event = (t, a, b)
            if (u, event) not in process.transition:
                ok = False
                break
            u2 = process.transition[(u, event)]
            if not rec(rem - 1, source.transition[(s, a)], u2, t + 1):
                ok = False
                break
        memo[key] = ok
        return ok

    valid = all(
        s0 in initial_map and rec(horizon, s0, initial_map[s0], 0)
        for s0 in source.initial
    )
    return {
        "valid": valid,
        "horizon": horizon,
        "states_checked": len(memo),
    }


def phase_clock_system(
    source: MealyMachine,
    horizon: int,
) -> dict[str, Any]:
    """Build region + explicit clock + open-loop driver and verify closed traces."""
    if horizon < 1:
        raise ValueError("horizon must be positive")
    clocked = phase_clock_region(source, horizon)
    region = clocked["process"]
    initial_map = clocked["initial_map"]
    clock = clock_source(horizon)
    env = open_loop_env(horizon, source.inputs)
    events, region_proj, clock_proj, env_proj = phase_clock_bus_for(
        source.inputs, source.outputs, horizon
    )
    product = compose(
        [region, clock, env],
        events,
        [region_proj, clock_proj, env_proj],
        name=f"{source.name}/phase-clock-system-T{horizon}",
        ports=region.ports,
    )
    # Per-source-initial closed-loop trace verification.
    per_initial = []
    all_valid = True
    for s0 in source.initial:
        u0 = initial_map[s0]
        init_vec = ((u0, 0, 0),)
        observed = trace_language(product, horizon, initial=init_vec)
        projected = set()
        phases_ok = True
        for word in observed:
            phase_seq = tuple(e[0] for e in word)
            if phase_seq != tuple(range(len(word))):
                phases_ok = False
            projected.add(tuple((e[1], e[2]) for e in word))
        expected = required_open_loop_traces(source, s0, horizon)
        max_len_quiescent = all(
            not enabled_events(product, s)
            for word, s in trace_pairs(product, horizon, initial=init_vec)
            if len(word) == horizon
        )
        valid = phases_ok and projected == expected and max_len_quiescent
        all_valid = all_valid and valid
        per_initial.append(
            {
                "source_initial": str(s0),
                "initial_vector": list(init_vec[0]),
                "observed_trace_count": len(observed),
                "expected_trace_count": len(expected),
                "phases_ok": phases_ok,
                "quiescent_at_horizon": max_len_quiescent,
                "valid": valid,
            }
        )
    return {
        "region": region,
        "clock": clock,
        "environment": env,
        "product": product,
        "bus_events": events,
        "projections": (region_proj, clock_proj, env_proj),
        "profile": clocked["profile"],
        "initial_map": initial_map,
        "q_t_counts": clocked["q_t_counts"],
        "q": clocked["q"],
        "per_initial": per_initial,
        "valid": all_valid,
    }


def unclocked_system_from_candidate(
    source: MealyMachine,
    candidate: MealyMachine,
    initial_map: Mapping[Hashable, Hashable],
    horizon: int,
) -> dict[str, Any]:
    """Build unclocked interface system from a candidate and verify all traces."""
    system = unclocked_open_loop_system(source, candidate, horizon)
    region = system["region"]
    product = system["product"]
    per_initial = []
    all_valid = True
    for s0 in source.initial:
        u0 = initial_map[s0]
        init_vec = ((u0, 0),)
        observed = trace_language(product, horizon, initial=init_vec)
        expected = required_open_loop_traces(source, s0, horizon)
        quiescent = all(
            not enabled_events(product, s)
            for word, s in trace_pairs(product, horizon, initial=init_vec)
            if len(word) == horizon
        )
        valid = observed == expected and quiescent
        all_valid = all_valid and valid
        per_initial.append(
            {
                "source_initial": str(s0),
                "initial_vector": list(init_vec[0]),
                "observed_trace_count": len(observed),
                "expected_trace_count": len(expected),
                "quiescent_at_horizon": quiescent,
                "valid": valid,
            }
        )
    verification = verify_interface_open_loop(region, source, initial_map, horizon)
    return {
        **system,
        "initial_map": dict(initial_map),
        "verification": verification,
        "per_initial": per_initial,
        "valid": all_valid and verification["valid"],
    }


# ---------------------------------------------------------------------------
# Bounded brute-force searches (exact, bounded)
# ---------------------------------------------------------------------------

def brute_force_min_interface_states(
    source: MealyMachine,
    horizon: int,
    max_states: int,
) -> dict[str, Any]:
    """Bounded exhaustive search over deterministic partial interface processes.

    Processes use protocol alphabet ``A x B`` and states ``0..n-1``.  The first
    source initial maps to state 0 (state labels are symmetric); other source
    initials range over all candidate states.  Every transition slot
    ``(state, (a,b))`` is either undefined or maps to one of the ``n`` states.
    Valid means exact open-loop behavior for every source initial and all words
    of length <= horizon (unique matching event per input; no extra outputs).
    """
    validate_machine(source)
    inputs = tuple(source.inputs)
    outputs = tuple(source.outputs)
    events = tuple((a, b) for a in inputs for b in outputs)
    initials = tuple(source.initial)
    for n in range(1, max_states + 1):
        tested = 0
        # State slots: n * |events|; each has n+1 choices (None or 0..n-1).
        slots = [(s, e) for s in range(n) for e in events]
        options = [None] + list(range(n))
        for choice in itertools.product(options, repeat=len(slots)):
            tested += 1
            transition = {
                slot: target
                for slot, target in zip(slots, choice)
                if target is not None
            }
            candidate = InterfaceProcess(
                name=f"bf-interface-n{n}",
                states=tuple(range(n)),
                initial=(0,),
                alphabet=events,
                transition=transition,
            )
            memo: dict[tuple[int, Hashable, int], bool] = {}

            def rec(rem: int, s: Hashable, u: int) -> bool:
                if rem == 0:
                    return True
                key = (rem, s, u)
                if key in memo:
                    return memo[key]
                ok = True
                for a in inputs:
                    matches = [
                        b
                        for b in outputs
                        if (u, (a, b)) in transition
                    ]
                    if len(matches) != 1:
                        ok = False
                        break
                    b = matches[0]
                    if b != source.output[(s, a)]:
                        ok = False
                        break
                    if not rec(rem - 1, source.transition[(s, a)], transition[(u, (a, b))]):
                        ok = False
                        break
                memo[key] = ok
                return ok

            rest_maps = itertools.product(range(n), repeat=max(0, len(initials) - 1))
            for rest in rest_maps:
                mapping_values = (0,) + tuple(rest)
                initial_map = {s0: u for s0, u in zip(initials, mapping_values)}
                if all(rec(horizon, s0, initial_map[s0]) for s0 in initials):
                    return {
                        "min_states": n,
                        "processes_tested": tested,
                        "initial_map": initial_map,
                        "process": candidate,
                    }
    return {
        "min_states": None,
        "processes_tested": tested if max_states >= 1 else 0,
        "initial_map": None,
        "process": None,
    }


def brute_force_min_phase_region_states(
    source: MealyMachine,
    horizon: int,
    max_states: int,
) -> dict[str, Any]:
    """Bounded exhaustive search for a phase-clocked region of <= max_states.

    Region alphabet is the full tagged protocol ``Phase_T x A x B``.  Validity
    requires: for each source initial (first mapped to state 0 by symmetry,
    others over all states), each input word of length <= horizon, and phase
    ``t = position``, exactly the event ``(t, a, b)`` with ``b`` equal to the
    source output is enabled among the phase-``t`` events for input ``a``.
    Events tagged with other phases cannot fire while the clock is in phase
    ``t`` and do not affect closed-loop traces.  Enumerating all partial
    deterministic tables on the tagged alphabet is finite and bounded here to
    tiny cases (e.g. one state, eight events at T=2, A=2, B=2).
    """
    validate_machine(source)
    if horizon < 1:
        raise ValueError("horizon must be positive")
    inputs = tuple(source.inputs)
    outputs = tuple(source.outputs)
    events = tuple(
        (t, a, b) for t in range(horizon) for a in inputs for b in outputs
    )
    initials = tuple(source.initial)
    for n in range(1, max_states + 1):
        tested = 0
        slots = [(s, e) for s in range(n) for e in events]
        options = [None] + list(range(n))
        for choice in itertools.product(options, repeat=len(slots)):
            tested += 1
            transition = {
                slot: target
                for slot, target in zip(slots, choice)
                if target is not None
            }
            rest_maps = itertools.product(range(n), repeat=max(0, len(initials) - 1))
            for rest in rest_maps:
                mapping_values = (0,) + tuple(rest)
                initial_map = {s0: u for s0, u in zip(initials, mapping_values)}
                memo: dict[tuple[int, Hashable, int], bool] = {}

                def rec(rem: int, s: Hashable, u: int, t: int) -> bool:
                    if rem == 0:
                        return True
                    key = (rem, s, u)
                    if key in memo:
                        return memo[key]
                    ok = True
                    for a in inputs:
                        matches = [
                            b
                            for b in outputs
                            if (u, (t, a, b)) in transition
                        ]
                        if len(matches) != 1:
                            ok = False
                            break
                        b = matches[0]
                        if b != source.output[(s, a)]:
                            ok = False
                            break
                        if not rec(
                            rem - 1,
                            source.transition[(s, a)],
                            transition[(u, (t, a, b))],
                            t + 1,
                        ):
                            ok = False
                            break
                    memo[key] = ok
                    return ok

                if all(rec(horizon, s0, initial_map[s0], 0) for s0 in initials):
                    return {
                        "min_states": n,
                        "processes_tested": tested,
                        "initial_map": initial_map,
                        "process": InterfaceProcess(
                            name=f"bf-phase-region-n{n}",
                            states=tuple(range(n)),
                            initial=tuple(sorted(set(mapping_values))),
                            alphabet=events,
                            transition=transition,
                        ),
                    }
    return {
        "min_states": None,
        "processes_tested": tested if max_states >= 1 else 0,
        "initial_map": None,
        "process": None,
    }


def search_phase_sources(horizon: int, max_states: int) -> dict[str, Any]:
    """Bounded exhaustive path search for a phase source with the exact trace.

    Required clock traces up to length ``T`` are the prefixes of the chain
    ``(t0,), (t0,t1), ..., (t0,...,t_{T-1})``; every length-``T`` trace must
    end quiescent.  A process with exactly this trace language has, along its
    unique path, enabled sets ``{event_t}`` at the state after prefix length
    ``t`` (``t<T``) and ``{}`` at the terminal state.  Therefore all reachable
    states are ``s_0=0, s_1, ..., s_T`` determined by a sequence in
    ``range(n)^T``; any further transitions live on unreachable states and do
    not change the language.  Enumerating these sequences is a complete exact
    case split over processes with ``<= n`` states.
    """
    if horizon < 1:
        raise ValueError("horizon must be positive")
    events = tuple(("phase", t) for t in range(horizon))
    required = {tuple(events[:k]) for k in range(horizon + 1)}
    tested = 0
    for n in range(1, max_states + 1):
        for tail in itertools.product(range(n), repeat=horizon):
            tested += 1
            path = (0,) + tuple(tail)
            transition: dict[tuple[Hashable, Hashable], Hashable] = {}
            for t in range(horizon):
                transition[(path[t], events[t])] = path[t + 1]
            # Terminal state must have no phase event enabled.  If the path
            # revisits a state, the earlier enabled event would remain, so the
            # trace/quiescence check below rejects it.
            candidate = InterfaceProcess(
                name=f"bf-clock-path-n{n}",
                states=tuple(range(n)),
                initial=(0,),
                alphabet=events,
                transition=transition,
            )
            lang = trace_language(candidate, horizon)
            if lang != required:
                continue
            ends = end_states(candidate, tuple(events), initial=(0,))
            if ends and all(not enabled_events(candidate, s) for s in ends):
                return {
                    "min_states": n,
                    "tested": tested,
                    "process": candidate,
                }
    return {"min_states": None, "tested": tested, "process": None}


# ---------------------------------------------------------------------------
# Convenience serialization
# ---------------------------------------------------------------------------

def serialize_process(process: InterfaceProcess) -> dict[str, Any]:
    def js(x: Any) -> Any:
        if isinstance(x, (int, str, bool)) or x is None:
            return x
        return repr(x)

    return {
        "name": process.name,
        "states": [js(s) for s in process.states],
        "initial": [js(s) for s in process.initial],
        "alphabet": [js(e) for e in process.alphabet],
        "ports": [[p, d] for p, d in process.ports],
        "transition": [
            [js(s), js(e), js(t)]
            for (s, e), t in sorted(
                process.transition.items(), key=lambda kv: (repr(kv[0][0]), repr(kv[0][1]))
            )
        ],
    }
