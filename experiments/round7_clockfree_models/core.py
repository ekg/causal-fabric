"""Round 7 lane 2: exact finite clock-free interactive transducer models.

Three model classes are compared on the same finite-horizon region behavior.

1. Clock-free interface transducer (no clock)
---------------------------------------------
A region is a finite deterministic interactive transducer

    M = (S, A, C, B, delta, lambda, S0, Q)

with finite nonempty state set ``S``, data-input alphabet ``A``, clock-input
alphabet ``C``, output alphabet ``B``, initial states ``S0 != empty``, and a
declared quiescent subset ``Q <= S``.

* Inputs are events ``(a, c) in A x C``; outputs are ``b in B``.
* ``delta: S x A x C -> S`` and ``lambda: S x A x C -> B`` are total.
* **No clock** means ``C`` is the singleton dummy alphabet ``(0,)`` (or is
  absent); its information content is zero.
* **Explicit clock port** means ``|C| >= 2`` and the environment supplies a
  declared clock word ``c_0 c_1 ... c_{T-1} in C^T``, one clock symbol per
  interaction.  Validity is trace equality against the source region on the
  declared clock word and every data word of length ``<= T``.
* **Quiescence semantics:** a state ``s`` is *quiescent* if it is absorbing
  and input-insensitive: ``delta(s,a,c)=s`` and ``lambda(s,a,c)`` is the same
  symbol for every ``(a,c) in A x C``.  Once a run enters a quiescent state,
  further events (data or clock) are blocked: the state never changes and the
  output stream is constant.  Declared ``Q`` must be a subset of these
  intrinsic quiescent states.

2. Explicit-clock interface transducer
--------------------------------------
Same object, with a declared clock alphabet ``C`` and clock word.  Program
entries are charged only on *used keys* ``(state, data_input, clock_symbol)``
exercised by reachable situations at layers ``t < T`` under the declared clock
word and all data inputs (used-entry convention), and separately as the full
table ``|Reach| * |A| * |C|`` (full-table convention).  Clock-port cost is
reported as alphabet size ``|C|``, per-symbol info ``ceil(log2 |C|)`` bits,
and horizon stream info ``T * ceil(log2 |C|)`` bits, never silently set to 0.

3. Free-clock / layered baseline
--------------------------------
The Round-3/5 layered transducer: layer-dependent state sets and
transition/output tables with a free layer index ``t``.  Its exact minimum
per-layer residual class counts are ``q_t``; free persistent bits are
``ceil(log2(max_t q_t))`` and layered table entries are
``sum_{t<T} q_t * |A|`` with zero charged clock information.

Cost conventions
----------------
For a machine and declared clock word of length ``T``:

* ``reach``: states reachable from ``initial`` by words of length ``<= T``
  under the declared clock word and all data inputs (Round-6 convention);
* ``state_bits = ceil(log2 |reach|)``;
* ``used_entries``: distinct ``(state, a, c_t)`` keys for reachable states at
  layers ``t < T``, all ``a in A``;
* ``program_bits = used_entries * (ceil(log2 |reach|) + ceil(log2 |B|))``;
* ``full_table_entries = |reach| * |A| * |C|`` (separate convention);
* clock-port fields as above; no scalar total is asserted as canonical.

All computations are exact finite tables / integer arithmetic.  No floating
point, randomness, sampling or wall-clock timing enters any decision.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from typing import Any, Hashable, Iterable, Mapping, Sequence

from experiments.contextual_theory.model import (
    LayeredTransducer,
    MealyMachine,
    ceil_log2,
    layered_residual_realization,
    reach_layers,
    validate_machine,
)


# ---------------------------------------------------------------------------
# Interface transducer
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class InterfaceTransducer:
    """Finite deterministic interactive transducer with optional clock port.

    transition[(s, a, c)] = s' and output[(s, a, c)] = b.
    ``clock_inputs`` is a singleton dummy ``(0,)`` for the no-clock model.
    ``quiescent`` is a declared subset of intrinsic quiescent states.
    """

    name: str
    states: tuple[Hashable, ...]
    data_inputs: tuple[Hashable, ...]
    clock_inputs: tuple[Hashable, ...]
    outputs: tuple[Hashable, ...]
    transition: Mapping[tuple[Hashable, Hashable, Hashable], Hashable]
    output: Mapping[tuple[Hashable, Hashable, Hashable], Hashable]
    initial: tuple[Hashable, ...]
    quiescent: tuple[Hashable, ...] = ()

    @property
    def has_clock(self) -> bool:
        return len(self.clock_inputs) > 1


def validate_interface(machine: InterfaceTransducer) -> None:
    if (
        not machine.states
        or not machine.data_inputs
        or not machine.clock_inputs
        or not machine.outputs
        or not machine.initial
    ):
        raise ValueError(f"{machine.name}: alphabets, states and initial must be nonempty")
    states = set(machine.states)
    data = set(machine.data_inputs)
    clocks = set(machine.clock_inputs)
    outs = set(machine.outputs)
    if len(states) != len(machine.states) or len(data) != len(machine.data_inputs):
        raise ValueError(f"{machine.name}: duplicate states or data inputs")
    if len(clocks) != len(machine.clock_inputs):
        raise ValueError(f"{machine.name}: duplicate clock inputs")
    if not set(machine.initial) <= states:
        raise ValueError(f"{machine.name}: initial states must be in states")
    if not set(machine.quiescent) <= states:
        raise ValueError(f"{machine.name}: quiescent states must be in states")
    for s in machine.states:
        for a in machine.data_inputs:
            for c in machine.clock_inputs:
                key = (s, a, c)
                if key not in machine.transition or key not in machine.output:
                    raise ValueError(f"{machine.name}: missing transition/output for {key!r}")
                if machine.transition[key] not in states:
                    raise ValueError(f"{machine.name}: transition leaves state set")
                if machine.output[key] not in outs:
                    raise ValueError(f"{machine.name}: output leaves output alphabet")
    # Declared quiescent states must satisfy the blocking/quiescence semantics.
    stable = quiescent_states(machine)
    for q in machine.quiescent:
        if q not in stable:
            raise ValueError(f"{machine.name}: declared quiescent state {q!r} is not stable")


def make_interface_transducer(
    name: str,
    states: Sequence[Hashable],
    data_inputs: Sequence[Hashable],
    clock_inputs: Sequence[Hashable],
    outputs: Sequence[Hashable],
    transition: Mapping[tuple[Hashable, Hashable, Hashable], Hashable],
    output: Mapping[tuple[Hashable, Hashable, Hashable], Hashable],
    initial: Sequence[Hashable],
    quiescent: Sequence[Hashable] = (),
) -> InterfaceTransducer:
    machine = InterfaceTransducer(
        name=name,
        states=tuple(states),
        data_inputs=tuple(data_inputs),
        clock_inputs=tuple(clock_inputs),
        outputs=tuple(outputs),
        transition=dict(transition),
        output=dict(output),
        initial=tuple(initial),
        quiescent=tuple(quiescent),
    )
    validate_interface(machine)
    return machine


def from_mealy(machine: MealyMachine, name: str | None = None) -> InterfaceTransducer:
    """View a clock-free Mealy machine as a no-clock interface transducer."""
    validate_machine(machine)
    transition = {}
    output = {}
    for s in machine.states:
        for a in machine.inputs:
            transition[(s, a, 0)] = machine.transition[(s, a)]
            output[(s, a, 0)] = machine.output[(s, a)]
    result = make_interface_transducer(
        name=name or machine.name,
        states=machine.states,
        data_inputs=machine.inputs,
        clock_inputs=(0,),
        outputs=machine.outputs,
        transition=transition,
        output=output,
        initial=machine.initial,
    )
    # Return with intrinsic quiescent states declared.
    return InterfaceTransducer(
        name=result.name,
        states=result.states,
        data_inputs=result.data_inputs,
        clock_inputs=result.clock_inputs,
        outputs=result.outputs,
        transition=result.transition,
        output=result.output,
        initial=result.initial,
        quiescent=tuple(sorted(quiescent_states(result), key=repr)),
    )


def to_mealy(machine: InterfaceTransducer, name: str | None = None) -> MealyMachine:
    """Flatten (data, clock) pairs into a Mealy input alphabet."""
    validate_interface(machine)
    inputs = tuple((a, c) for a in machine.data_inputs for c in machine.clock_inputs)
    transition = {}
    output = {}
    for s in machine.states:
        for a, c in inputs:
            transition[(s, (a, c))] = machine.transition[(s, a, c)]
            output[(s, (a, c))] = machine.output[(s, a, c)]
    result = MealyMachine(
        name=name or machine.name,
        states=machine.states,
        inputs=inputs,
        outputs=machine.outputs,
        transition=transition,
        output=output,
        initial=machine.initial,
    )
    validate_machine(result)
    return result


def quiescent_states(machine: InterfaceTransducer) -> tuple[Hashable, ...]:
    """Intrinsic quiescent states: absorbing and output constant over all events."""
    result = []
    for s in machine.states:
        values = {
            machine.output[(s, a, c)]
            for a in machine.data_inputs
            for c in machine.clock_inputs
        }
        if len(values) != 1:
            continue
        if all(
            machine.transition[(s, a, c)] == s
            for a in machine.data_inputs
            for c in machine.clock_inputs
        ):
            result.append(s)
    return tuple(result)


def quiescent_value(machine: InterfaceTransducer, state: Hashable) -> Hashable | None:
    if state not in quiescent_states(machine):
        return None
    a = machine.data_inputs[0]
    c = machine.clock_inputs[0]
    return machine.output[(state, a, c)]


# ---------------------------------------------------------------------------
# Clock words and clock-protocol cost
# ---------------------------------------------------------------------------

def constant_clock_word(horizon: int) -> tuple[int, ...]:
    return tuple(0 for _ in range(horizon))


def phase_clock_word(horizon: int) -> tuple[int, ...]:
    """Distinct phase symbol per layer (the canonical layered recovery word)."""
    return tuple(range(horizon))


def canonical_clock_word(word: Sequence[Hashable]) -> tuple[int, ...]:
    """Rename clock symbols by first occurrence (restricted-growth normal form)."""
    mapping: dict[Hashable, int] = {}
    out: list[int] = []
    for symbol in word:
        if symbol not in mapping:
            mapping[symbol] = len(mapping)
        out.append(mapping[symbol])
    return tuple(out)


def restricted_growth_words(horizon: int) -> list[tuple[int, ...]]:
    """All clock words of length horizon up to symbol renaming, canonical order."""
    if horizon < 0:
        raise ValueError("horizon must be nonnegative")
    if horizon == 0:
        return [()]
    words: list[tuple[int, ...]] = [()]
    for position in range(horizon):
        nxt: list[tuple[int, ...]] = []
        for word in words:
            if position == 0:
                choices = range(1)
            else:
                choices = range(max(word) + 2)
            for symbol in choices:
                nxt.append(word + (symbol,))
        words = nxt
    return words


def clock_port_report(
    clock_word: Sequence[Hashable],
    clock_alphabet: Sequence[Hashable],
) -> dict[str, Any]:
    horizon = len(clock_word)
    size = len(clock_alphabet)
    symbol_bits = ceil_log2(size) if size > 1 else 0
    phase_bits = ceil_log2(horizon) if horizon > 1 else 0
    return {
        "clock_alphabet_size": size,
        "clock_symbol_info_bits": symbol_bits,
        "clock_stream_info_bits": horizon * symbol_bits,
        "clock_word": list(clock_word),
        "effective_symbols_used": len(set(clock_word)),
        "phase_generator": {
            "states": max(horizon, 1),
            "state_bits": phase_bits,
            "program_entries": max(horizon, 1),
            "program_bits": max(horizon, 1)
            * (phase_bits + symbol_bits),
        },
    }


# ---------------------------------------------------------------------------
# Reachability, trace verification and cost under a declared clock word
# ---------------------------------------------------------------------------

def reachable_layers_protocol(
    machine: InterfaceTransducer,
    clock_word: Sequence[Hashable],
    horizon: int | None = None,
    initial_override: Iterable[Hashable] | None = None,
) -> list[tuple[Hashable, ...]]:
    """Reachable state sets at layers t=0..T under a fixed clock word."""
    validate_interface(machine)
    T = len(clock_word) if horizon is None else horizon
    if T < 0 or T > len(clock_word):
        raise ValueError("invalid horizon for clock word")
    layers: list[tuple[Hashable, ...]] = [
        tuple(sorted(set(machine.initial if initial_override is None else initial_override), key=repr))
    ]
    for t in range(T):
        c = clock_word[t]
        if c not in machine.clock_inputs:
            raise ValueError(f"clock symbol {c!r} not in clock_inputs")
        nxt = {
            machine.transition[(s, a, c)]
            for s in layers[-1]
            for a in machine.data_inputs
        }
        layers.append(tuple(sorted(nxt, key=repr)))
    return layers


def cost_report(
    machine: InterfaceTransducer,
    clock_word: Sequence[Hashable],
    horizon: int | None = None,
) -> dict[str, Any]:
    """Exact state/program/clock cost vector under a declared clock word."""
    validate_interface(machine)
    T = len(clock_word) if horizon is None else horizon
    layers = reachable_layers_protocol(machine, clock_word, T)
    reachable = set().union(*[set(layer) for layer in layers]) if layers else set()
    used_keys: set[tuple[Hashable, Hashable, Hashable]] = set()
    for t in range(T):
        c = clock_word[t]
        for u in layers[t]:
            for a in machine.data_inputs:
                used_keys.add((u, a, c))
    state_count = len(reachable)
    state_bits = ceil_log2(state_count) if state_count > 1 else 0
    output_bits = ceil_log2(len(machine.outputs)) if len(machine.outputs) > 1 else 0
    entries = len(used_keys)
    program_bits = entries * (state_bits + output_bits)
    full_entries = state_count * len(machine.data_inputs) * len(machine.clock_inputs)
    port = clock_port_report(clock_word, machine.clock_inputs)
    return {
        "reachable_layers": [list(layer) for layer in layers],
        "reachable_counts": [len(layer) for layer in layers],
        "reachable_states": state_count,
        "state_bits": state_bits,
        "used_program_entries": entries,
        "program_bits": program_bits,
        "full_table_entries": full_entries,
        "full_table_program_bits": full_entries * (state_bits + output_bits),
        "clock": port,
        "quiescent_states": [repr(s) for s in quiescent_states(machine)],
    }


def verify_clocked_equivalence(
    source: InterfaceTransducer,
    candidate: InterfaceTransducer,
    initial_map: Mapping[Hashable, Hashable],
    clock_word: Sequence[Hashable],
    horizon: int | None = None,
) -> dict[str, Any]:
    """Exact trace equality under a declared clock word and all data words <= T.

    ``source`` must be a no-clock source (dummy singleton clock) and
    ``candidate`` may use the declared clock symbols of ``clock_word``.
    """
    validate_interface(source)
    validate_interface(candidate)
    if len(source.clock_inputs) != 1:
        raise ValueError("source must be a no-clock transducer")
    T = len(clock_word) if horizon is None else horizon
    if T > len(clock_word):
        raise ValueError("horizon exceeds clock word")
    source_clock = source.clock_inputs[0]
    if tuple(source.data_inputs) != tuple(candidate.data_inputs):
        raise ValueError("data input alphabets differ")
    if tuple(source.outputs) != tuple(candidate.outputs):
        raise ValueError("output alphabets differ")
    if not set(source.initial) <= set(initial_map):
        raise ValueError("initial map must cover source initial states")
    for symbol in clock_word[:T]:
        if symbol not in candidate.clock_inputs:
            raise ValueError(f"clock symbol {symbol!r} not in candidate clock_inputs")

    memo: dict[tuple[int, Hashable, Hashable], bool] = {}

    def rec(t: int, s: Hashable, u: Hashable) -> bool:
        if t == T:
            return True
        key = (t, s, u)
        if key in memo:
            return memo[key]
        c = clock_word[t]
        ok = True
        for a in source.data_inputs:
            if source.output[(s, a, source_clock)] != candidate.output[(u, a, c)]:
                ok = False
                break
            if not rec(
                t + 1,
                source.transition[(s, a, source_clock)],
                candidate.transition[(u, a, c)],
            ):
                ok = False
                break
        memo[key] = ok
        return ok

    valid = all(rec(0, s0, initial_map[s0]) for s0 in source.initial)
    reach = reachable_layers_protocol(
        candidate, clock_word, T, initial_override=initial_map.values()
    )
    reachable_states = set().union(*[set(layer) for layer in reach]) if reach else set()
    return {
        "valid": valid,
        "initial_map": {repr(k): v for k, v in initial_map.items()},
        "reachable_state_count": len(reachable_states),
        "horizon": T,
    }


def simulate_protocol_trace(
    source: InterfaceTransducer,
    state: Hashable,
    clock_word: Sequence[Hashable],
    data_word: Sequence[Hashable],
    start: int = 0,
) -> tuple[Hashable, ...]:
    """Direct output trace of a no-clock source on a data word."""
    if len(source.clock_inputs) != 1:
        raise ValueError("source must be a no-clock transducer")
    c = source.clock_inputs[0]
    x = state
    trace = []
    for i, a in enumerate(data_word):
        trace.append(source.output[(x, a, c)])
        x = source.transition[(x, a, c)]
    return tuple(trace)


# ---------------------------------------------------------------------------
# Layered / free-clock baseline
# ---------------------------------------------------------------------------

def layered_baseline_report(
    mealy: MealyMachine,
    horizon: int,
) -> dict[str, Any]:
    """Exact free-clock layered baseline cost for a clock-free Mealy source."""
    validate_machine(mealy)
    trans, layer_classes, init_map = layered_residual_realization(mealy, horizon)
    class_counts = [len(layer_classes[t]) for t in range(horizon + 1)]
    nonterminal = class_counts[:horizon]
    q = max(class_counts) if class_counts else 0
    b_free = ceil_log2(q) if q > 1 else 0
    a_size = len(mealy.inputs)
    b_size = len(mealy.outputs)
    output_bits = ceil_log2(b_size) if b_size > 1 else 0
    entries = sum(class_counts[t] * a_size for t in range(horizon))
    per_layer_bits = sum(
        class_counts[t]
        * a_size
        * ((ceil_log2(class_counts[t]) if class_counts[t] > 1 else 0) + output_bits)
        for t in range(horizon)
    )
    return {
        "horizon": horizon,
        "class_counts": class_counts,
        "nonterminal_class_counts": nonterminal,
        "max_classes": q,
        "persistent_bits": b_free,
        "layered_table_states": sum(nonterminal),
        "layered_program_entries": entries,
        "layered_program_bits_uniform": entries * (b_free + output_bits),
        "layered_program_bits_per_layer": per_layer_bits,
        "free_clock_info_bits": 0,
        "hidden_phase_symbol_bits_if_charged": ceil_log2(horizon) if horizon > 1 else 0,
        "hidden_phase_stream_bits_if_charged": horizon * (ceil_log2(horizon) if horizon > 1 else 0),
        "transducer": trans,
        "layer_classes": layer_classes,
        "initial_map": init_map,
    }


# ---------------------------------------------------------------------------
# Exact clocked minimization (situation partition)
# ---------------------------------------------------------------------------

def _digest_symbol(x: Any) -> Any:
    return x if isinstance(x, (int, str, bool, tuple)) else repr(x)


def source_situations(source: InterfaceTransducer, horizon: int) -> dict[str, Any]:
    """Reachable situations (t, s), immediate output vectors and successors."""
    validate_interface(source)
    if len(source.clock_inputs) != 1:
        raise ValueError("source_situations expects a no-clock source")
    if horizon < 0:
        raise ValueError("horizon must be nonnegative")
    c = source.clock_inputs[0]
    layers = reachable_layers_protocol(source, (c,) * horizon, horizon)
    vertices: list[tuple[int, Hashable]] = []
    index: dict[tuple[int, Hashable], int] = {}
    for t in range(horizon):
        for s in layers[t]:
            index[(t, s)] = len(vertices)
            vertices.append((t, s))
    outputs = []
    successors = []
    for t, s in vertices:
        outputs.append(tuple(source.output[(s, a, c)] for a in source.data_inputs))
        if t == horizon - 1:
            successors.append(tuple(-1 for _ in source.data_inputs))
        else:
            successors.append(
                tuple(
                    index[(t + 1, source.transition[(s, a, c)])]
                    for a in source.data_inputs
                )
            )
    return {
        "horizon": horizon,
        "layers": layers,
        "vertices": vertices,
        "vertex_index": index,
        "outputs": outputs,
        "successors": successors,
        "situation_clocks": None,
    }


def _uf_find(parent: list[int], x: int) -> int:
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


def _clone_partition_state(state: dict[str, Any]) -> dict[str, Any]:
    return {
        "color": state["color"].copy(),
        "parent": state["parent"].copy(),
        "group_color": state["group_color"].copy(),
        "block_obs": {b: dict(v) for b, v in state["block_obs"].items()},
        "block_targets": {b: dict(v) for b, v in state["block_targets"].items()},
    }


def _assign_vertex(
    state: dict[str, Any],
    v: int,
    block: int,
    n_inputs: int,
    outputs: Sequence[tuple[Hashable, ...]],
    successors: Sequence[tuple[int, ...]],
    clocks: Sequence[Hashable],
    lower_bound_entries: int,
) -> tuple[bool, int]:
    """Try assigning situation v to block; return (ok, entries_delta)."""
    color = state["color"]
    parent = state["parent"]
    group_color = state["group_color"]
    block_obs = state["block_obs"]
    block_targets = state["block_targets"]

    root_v = _uf_find(parent, v)
    forced = group_color[root_v]
    if forced != -1 and forced != block:
        return False, 0
    c = clocks[v]
    obs_for_block = block_obs.setdefault(block, {})
    if c in obs_for_block and obs_for_block[c] != outputs[v]:
        return False, 0
    delta_entries = 0
    if c not in obs_for_block:
        obs_for_block[c] = outputs[v]
        delta_entries = n_inputs
    color[v] = block
    group_color[root_v] = block

    targets_for_block = block_targets.setdefault(block, {})
    for ai in range(n_inputs):
        target = successors[v][ai]
        if target == -1:
            continue
        key = (c, ai)
        rep = targets_for_block.get(key)
        if rep is None:
            targets_for_block[key] = target
            continue
        rt = _uf_find(parent, target)
        rr = _uf_find(parent, rep)
        if rt == rr:
            continue
        ct = group_color[rt]
        cr = group_color[rr]
        if ct != -1 and cr != -1 and ct != cr:
            return False, 0
        parent[rr] = rt
        group_color[rt] = ct if ct != -1 else cr
    return True, delta_entries


def clock_entries_lower_bound(
    class_counts: Sequence[int],
    horizon: int,
    clock_word: Sequence[Hashable],
    n_inputs: int,
) -> int:
    """Lower bound |A| * sum over clock symbols c of max_{t:c_t=c} q_t."""
    per_symbol: dict[Hashable, int] = {}
    for t in range(horizon):
        c = clock_word[t]
        q_t = class_counts[t] if t < len(class_counts) else 1
        per_symbol[c] = max(per_symbol.get(c, 0), q_t)
    return n_inputs * sum(per_symbol.values())


def solve_clocked_partition(
    outputs: Sequence[tuple[Hashable, ...]],
    successors: Sequence[tuple[int, ...]],
    n_inputs: int,
    situation_clocks: Sequence[Hashable],
    max_blocks: int,
    *,
    optimize_entries: bool = False,
    entry_lower_bound: int = 0,
    max_nodes: int = 2_000_000,
) -> dict[str, Any]:
    """Exact bounded partition search for a clocked replacement.

    Situations may share a block only when they have the same clock symbol and
    compatible output vector and compatible non-wildcard successors for that
    clock symbol.  Situations with different clock symbols never conflict,
    because they query different table keys (state, input, clock).

    Returns ``found``, ``color``, ``blocks_used``, ``entries``, node count,
    and ``complete`` (False if the node budget stopped the search).
    """
    m = len(outputs)
    if m == 0:
        return {
            "found": True,
            "color": [],
            "blocks_used": 0,
            "entries": 0,
            "nodes": 0,
            "complete": True,
        }
    if max_blocks < 1:
        return {
            "found": False,
            "color": None,
            "blocks_used": None,
            "entries": None,
            "nodes": 0,
            "complete": True,
        }
    init_state = {
        "color": [-1] * m,
        "parent": list(range(m)),
        "group_color": [-1] * m,
        "block_obs": {},
        "block_targets": {},
    }
    node_count = 0
    complete = True
    best: dict[str, Any] | None = None

    def dfs(pos: int, blocks_used: int, entries: int, state: dict[str, Any]) -> None:
        nonlocal node_count, complete, best
        node_count += 1
        if node_count > max_nodes:
            complete = False
            return
        if complete is False:
            return
        if best is not None:
            if not optimize_entries:
                return
            if entries >= best["entries"] and entries > entry_lower_bound:
                return
        if pos == m:
            result = {
                "found": True,
                "color": state["color"].copy(),
                "blocks_used": blocks_used,
                "entries": entries,
                "nodes": node_count,
                "complete": complete,
            }
            if best is None or result["entries"] < best["entries"]:
                best = result
            return
        if best is not None and not optimize_entries:
            return
        v = pos
        root_v = _uf_find(state["parent"], v)
        forced = state["group_color"][root_v]
        if forced != -1:
            candidates = [forced]
        else:
            candidates = list(range(blocks_used))
            if blocks_used < max_blocks:
                candidates.append(blocks_used)
        for block in candidates:
            if block >= max_blocks:
                continue
            new_state = _clone_partition_state(state)
            ok, delta = _assign_vertex(
                new_state,
                v,
                block,
                n_inputs,
                outputs,
                successors,
                situation_clocks,
                entry_lower_bound,
            )
            if not ok:
                continue
            new_entries = entries + delta
            if (
                optimize_entries
                and best is not None
                and new_entries >= best["entries"]
                and new_entries > entry_lower_bound
            ):
                continue
            new_used = blocks_used if block < blocks_used else blocks_used + 1
            dfs(pos + 1, new_used, new_entries, new_state)
            if not complete:
                return
            if best is not None and not optimize_entries:
                return
            if (
                optimize_entries
                and best is not None
                and best["entries"] <= entry_lower_bound
            ):
                return

    dfs(0, 0, 0, init_state)
    if best is not None:
        return best
    return {
        "found": False,
        "color": None,
        "blocks_used": None,
        "entries": None,
        "nodes": node_count,
        "complete": complete,
    }


def build_clocked_machine(
    source: InterfaceTransducer,
    horizon: int,
    clock_word: Sequence[Hashable],
    dag: Mapping[str, Any],
    coloring: Sequence[int],
    clock_inputs: Sequence[Hashable],
    name: str | None = None,
) -> tuple[InterfaceTransducer, dict[Hashable, Hashable]]:
    """Materialize a total clocked transducer from a situation coloring."""
    validate_interface(source)
    if len(source.clock_inputs) != 1:
        raise ValueError("source must be a no-clock transducer")
    clock_inputs = tuple(clock_inputs)
    vertices = dag["vertices"]
    outputs = dag["outputs"]
    successors = dag["successors"]
    if horizon == 0:
        out_symbol = source.outputs[0]
        transition = {
            (0, a, c): 0
            for a in source.data_inputs
            for c in clock_inputs
        }
        output = {
            (0, a, c): out_symbol
            for a in source.data_inputs
            for c in clock_inputs
        }
        machine = make_interface_transducer(
            name=name or f"{source.name}/clocked-min-{horizon}",
            states=(0,),
            data_inputs=source.data_inputs,
            clock_inputs=clock_inputs,
            outputs=source.outputs,
            transition=transition,
            output=output,
            initial=(0,),
            quiescent=(0,),
        )
        return machine, {s: 0 for s in source.initial}

    used_blocks = sorted(set(coloring))
    renumber = {b: i for i, b in enumerate(used_blocks)}
    K = len(used_blocks)
    members: dict[tuple[int, Hashable], list[int]] = {}
    for v_idx, old_block in enumerate(coloring):
        t = vertices[v_idx][0]
        c = clock_word[t]
        members.setdefault((renumber[old_block], c), []).append(v_idx)

    # Tables are defined for all reachable-state/input/clock slots; unused
    # slots get a deterministic self-loop and first output symbol.
    transition: dict[tuple[int, Hashable, Hashable], int] = {}
    output: dict[tuple[int, Hashable, Hashable], Hashable] = {}
    for b in range(K):
        for a in source.data_inputs:
            for c in clock_inputs:
                transition[(b, a, c)] = b
                output[(b, a, c)] = source.outputs[0]

    for (b, c), v_list in members.items():
        rep_v = v_list[0]
        ov = outputs[rep_v]
        for ai, a in enumerate(source.data_inputs):
            output[(b, a, c)] = ov[ai]
            target_blocks = {
                renumber[coloring[successors[v_idx][ai]]]
                for v_idx in v_list
                if successors[v_idx][ai] != -1
            }
            if len(target_blocks) > 1:
                raise AssertionError("clocked partition is not transition-consistent")
            transition[(b, a, c)] = next(iter(target_blocks)) if target_blocks else b

    initial_map: dict[Hashable, Hashable] = {}
    for s0 in source.initial:
        v = dag["vertex_index"][(0, s0)]
        initial_map[s0] = renumber[coloring[v]]
    initial_states = tuple(sorted(set(initial_map.values()), key=repr))
    machine = make_interface_transducer(
        name=name or f"{source.name}/clocked-min-{horizon}",
        states=tuple(range(K)),
        data_inputs=source.data_inputs,
        clock_inputs=clock_inputs,
        outputs=source.outputs,
        transition=transition,
        output=output,
        initial=initial_states,
    )
    return machine, initial_map


def minimize_clocked(
    source: InterfaceTransducer,
    horizon: int,
    clock_word: Sequence[Hashable],
    *,
    clock_alphabet: Sequence[Hashable] | None = None,
    optimize_entries: bool = True,
    max_nodes: int = 2_000_000,
    verify: bool = True,
) -> dict[str, Any]:
    """Exact minimal clocked replacement for a no-clock source and clock word."""
    validate_interface(source)
    if len(source.clock_inputs) != 1:
        raise ValueError("source must be a no-clock transducer")
    if horizon < 0 or len(clock_word) != horizon:
        raise ValueError("clock_word length must equal horizon")
    if clock_alphabet is None:
        used = tuple(sorted(set(clock_word), key=repr))
        clock_inputs = used if used else (0,)
    else:
        clock_inputs = tuple(clock_alphabet)
    for symbol in clock_word:
        if symbol not in clock_inputs:
            raise ValueError("clock word symbol outside declared clock alphabet")
    # Baseline per-layer residual profile from the independent Round-3 code.
    mealy = to_mealy(source, name=f"{source.name}/mealy")
    layered = layered_baseline_report(mealy, horizon)
    class_counts = layered["class_counts"]
    dag = source_situations(source, horizon)
    if horizon == 0:
        machine, initial_map = build_clocked_machine(
            source,
            0,
            clock_word,
            dag,
            [],
            clock_inputs,
            name=f"{source.name}/clocked-min-0",
        )
        cost = cost_report(machine, clock_word, 0)
        return {
            "horizon": 0,
            "clock_word": list(clock_word),
            "clock_inputs": list(clock_inputs),
            "layered": layered,
            "class_counts": class_counts,
            "min_state_count": 1,
            "state_bits": 0,
            "used_program_entries": 0,
            "program_bits": 0,
            "full_table_entries": cost["full_table_entries"],
            "full_table_program_bits": cost["full_table_program_bits"],
            "clock": cost["clock"],
            "entries_lower_bound": 0,
            "entries_lower_bound_met": True,
            "states_lower_bound": 1,
            "state_lower_bound_met": True,
            "search_complete": True,
            "search_nodes": 0,
            "machine": machine,
            "initial_map": initial_map,
            "verification": verify_clocked_equivalence(
                source, machine, initial_map, clock_word, 0
            ),
            "cost": cost,
            "coloring": [],
            "vertices": [],
        }

    q = layered["max_classes"]
    n_inputs = len(source.data_inputs)
    situation_clocks = [clock_word[t] for (t, s) in dag["vertices"]]
    entries_lb = clock_entries_lower_bound(class_counts, horizon, clock_word, n_inputs)
    layered_entries = layered["layered_program_entries"]
    # Upper bound: use a distinct block per situation (always feasible).
    upper_blocks = len(dag["vertices"])
    min_blocks = None
    block_search_nodes = 0
    search_complete = True
    best_entries = None
    best_color = None
    for K in range(max(q, 1), upper_blocks + 1):
        found = solve_clocked_partition(
            dag["outputs"],
            dag["successors"],
            n_inputs,
            situation_clocks,
            K,
            optimize_entries=False,
            max_nodes=max_nodes,
        )
        block_search_nodes += found["nodes"]
        if not found["complete"]:
            search_complete = False
            break
        if found["found"]:
            min_blocks = found["blocks_used"]
            break
    if min_blocks is None:
        raise AssertionError("clocked partition search failed to find a solution")
    entry_search = solve_clocked_partition(
        dag["outputs"],
        dag["successors"],
        n_inputs,
        situation_clocks,
        min_blocks,
        optimize_entries=True,
        entry_lower_bound=entries_lb,
        max_nodes=max_nodes,
    )
    block_search_nodes += entry_search["nodes"]
    if not entry_search["complete"]:
        search_complete = False
    if entry_search["found"]:
        best_entries = entry_search["entries"]
        best_color = entry_search["color"]
    else:
        # Fall back to the feasibility coloring's entry count.
        feasible = solve_clocked_partition(
            dag["outputs"],
            dag["successors"],
            n_inputs,
            situation_clocks,
            min_blocks,
            optimize_entries=False,
            max_nodes=max_nodes,
        )
        best_color = feasible["color"]
        pairs = {
            (best_color[v], situation_clocks[v])
            for v in range(len(best_color))
        }
        best_entries = n_inputs * len(pairs)

    machine, initial_map = build_clocked_machine(
        source,
        horizon,
        clock_word,
        dag,
        best_color,
        clock_inputs,
        name=f"{source.name}/clocked-{'-'.join(map(str, clock_word))}",
    )
    verification = None
    if verify:
        verification = verify_clocked_equivalence(
            source, machine, initial_map, clock_word, horizon
        )
        if not verification["valid"]:
            raise AssertionError("constructed clocked machine failed trace verification")
    cost = cost_report(machine, clock_word, horizon)
    return {
        "horizon": horizon,
        "clock_word": list(clock_word),
        "clock_inputs": list(clock_inputs),
        "layered": layered,
        "class_counts": class_counts,
        "states_lower_bound": q,
        "entries_lower_bound": entries_lb,
        "min_state_count": min_blocks,
        "state_bits": cost["state_bits"],
        "used_program_entries": cost["used_program_entries"],
        "program_bits": cost["program_bits"],
        "full_table_entries": cost["full_table_entries"],
        "full_table_program_bits": cost["full_table_program_bits"],
        "clock": cost["clock"],
        "search_nodes": block_search_nodes,
        "search_complete": search_complete,
        "entries_lower_bound_met": best_entries == entries_lb,
        "state_lower_bound_met": min_blocks == q,
        "machine": machine,
        "initial_map": initial_map,
        "verification": verification,
        "cost": cost,
        "coloring": list(best_color),
        "vertices": list(dag["vertices"]),
    }


# ---------------------------------------------------------------------------
# Independent bounded brute force for clocked machines
# ---------------------------------------------------------------------------

def brute_force_min_clocked(
    source: InterfaceTransducer,
    horizon: int,
    clock_word: Sequence[Hashable],
    max_states: int,
    max_machines: int = 300_000,
) -> dict[str, Any]:
    """Bounded exhaustive enumeration of all labeled clocked candidates.

    Only total machines with at most ``max_states`` states over the declared
    clock alphabet and source data/output alphabets are enumerated.  Candidate
    state labels are symmetric, so the first source initial state is mapped to
    candidate state 0 without loss of generality.  Returns the first (minimum)
    state count with a valid candidate and the minimum used-entry count found
    at that state count, or ``bounded`` if the enumeration cap is exceeded.
    """
    validate_interface(source)
    if len(source.clock_inputs) != 1:
        raise ValueError("source must be a no-clock transducer")
    clock_inputs = tuple(sorted(set(clock_word), key=repr))
    data_inputs = tuple(source.data_inputs)
    outputs = tuple(source.outputs)
    source_clock = source.clock_inputs[0]
    initials = tuple(source.initial)
    if horizon == 0:
        return {"min_states": 1, "min_entries": 0, "machines_tested": 1, "bounded": False}

    # Enumerate per n separately so machine counts and entries are exact per n.
    tested_total = 0
    for n in range(1, max_states + 1):
        n_slots = [
            (s, a, c)
            for s in range(n)
            for a in data_inputs
            for c in clock_inputs
        ]
        transition_choices = n ** len(n_slots)
        output_choices = len(outputs) ** len(n_slots)
        # Upper bound on candidates for this n (times initial mappings).
        if len(initials) == 1:
            map_rest = [()]
        else:
            map_rest = list(product(range(n), repeat=len(initials) - 1))
        total_here = transition_choices * output_choices * len(map_rest)
        if tested_total + total_here > max_machines:
            return {
                "min_states": None,
                "min_entries": None,
                "machines_tested": tested_total,
                "bounded": True,
                "bound_cap": max_machines,
            }

        best_entries = None
        for trans_tuple in product(range(n), repeat=len(n_slots)):
            transition = {slot: trans_tuple[i] for i, slot in enumerate(n_slots)}
            for out_tuple in product(range(len(outputs)), repeat=len(n_slots)):
                output = {slot: outputs[out_tuple[i]] for i, slot in enumerate(n_slots)}
                for rest in map_rest:
                    initial_map = {initials[0]: 0}
                    for s0, u in zip(initials[1:], rest):
                        initial_map[s0] = u
                    tested_total += 1
                    memo: dict[tuple[int, Hashable, int], bool] = {}

                    def rec(t: int, s: Hashable, u: int) -> bool:
                        if t == horizon:
                            return True
                        key = (t, s, u)
                        if key in memo:
                            return memo[key]
                        c = clock_word[t]
                        ok = True
                        for a in data_inputs:
                            if source.output[(s, a, source_clock)] != output[(u, a, c)]:
                                ok = False
                                break
                            if not rec(
                                t + 1,
                                source.transition[(s, a, source_clock)],
                                transition[(u, a, c)],
                            ):
                                ok = False
                                break
                        memo[key] = ok
                        return ok

                    if not all(rec(0, s0, initial_map[s0]) for s0 in initials):
                        continue
                    # Count reachable states and used entries under the protocol.
                    current = set(initial_map.values())
                    reachable = set(current)
                    used: set[tuple[int, Hashable, Hashable]] = set()
                    for t in range(horizon):
                        c = clock_word[t]
                        for u in current:
                            for a in data_inputs:
                                used.add((u, a, c))
                        current = {
                            transition[(u, a, c)]
                            for u in current
                            for a in data_inputs
                        }
                        reachable |= current
                    entries = len(used)
                    if best_entries is None or entries < best_entries:
                        best_entries = entries
        if best_entries is not None:
            return {
                "min_states": n,
                "min_entries": best_entries,
                "machines_tested": tested_total,
                "bounded": False,
            }
    return {
        "min_states": None,
        "min_entries": None,
        "machines_tested": tested_total,
        "bounded": False,
    }


# ---------------------------------------------------------------------------
# Composition, feedback and quiescence semantics
# ---------------------------------------------------------------------------

def cascade(left: InterfaceTransducer, right: InterfaceTransducer) -> InterfaceTransducer:
    """Sequential composition: left outputs feed right data inputs.

    Both components share the outer clock port: on outer event ``(a, c)``,
    left emits ``b`` and right reads ``(b, c)`` in the same interaction.
    """
    validate_interface(left)
    validate_interface(right)
    if tuple(left.outputs) != tuple(right.data_inputs):
        raise ValueError("left outputs must equal right data inputs")
    if tuple(left.clock_inputs) != tuple(right.clock_inputs):
        raise ValueError("cascade requires a shared clock alphabet")
    states = tuple((s, q) for s in left.states for q in right.states)
    transition = {}
    output = {}
    for s in left.states:
        for q in right.states:
            for a in left.data_inputs:
                for c in left.clock_inputs:
                    b = left.output[(s, a, c)]
                    s_next = left.transition[(s, a, c)]
                    o = right.output[(q, b, c)]
                    q_next = right.transition[(q, b, c)]
                    transition[((s, q), a, c)] = (s_next, q_next)
                    output[((s, q), a, c)] = o
    initial = tuple((s, q) for s in left.initial for q in right.initial)
    machine = make_interface_transducer(
        name=f"({left.name}>>{right.name})",
        states=states,
        data_inputs=left.data_inputs,
        clock_inputs=left.clock_inputs,
        outputs=right.outputs,
        transition=transition,
        output=output,
        initial=initial,
    )
    return machine


def environment_quiescent_states(
    env: "InteractionEnvironment",
) -> tuple[Hashable, ...]:
    result = []
    for q in env.states:
        emits = {env.emit[(q, i)] for i in env.external_inputs}
        if len(emits) != 1:
            continue
        obs_values = {
            env.observation[(q, i, b)]
            for i in env.external_inputs
            for b in env.region_outputs
        }
        if len(obs_values) != 1:
            continue
        stable = all(
            env.transition[(q, i, b)] == q
            for i in env.external_inputs
            for b in env.region_outputs
        )
        if stable:
            result.append(q)
    return tuple(result)


@dataclass(frozen=True)
class InteractionEnvironment:
    """Deterministic environment protocol around a region transducer.

    On external input ``i``, the environment emits event ``(a, c)`` to the
    region, reads the region output ``b``, emits external observation ``o``
    and updates its state.
    """

    name: str
    states: tuple[Hashable, ...]
    external_inputs: tuple[Hashable, ...]
    external_outputs: tuple[Hashable, ...]
    region_data_inputs: tuple[Hashable, ...]
    region_clock_inputs: tuple[Hashable, ...]
    region_outputs: tuple[Hashable, ...]
    emit: Mapping[tuple[Hashable, Hashable], tuple[Hashable, Hashable]]
    transition: Mapping[tuple[Hashable, Hashable, Hashable], Hashable]
    observation: Mapping[tuple[Hashable, Hashable, Hashable], Hashable]
    initial: tuple[Hashable, ...]
    quiescent: tuple[Hashable, ...] = ()


def validate_environment(env: InteractionEnvironment) -> None:
    if (
        not env.states
        or not env.external_inputs
        or not env.external_outputs
        or not env.region_data_inputs
        or not env.region_clock_inputs
        or not env.region_outputs
        or not env.initial
    ):
        raise ValueError(f"{env.name}: all fields must be nonempty")
    qs = set(env.states)
    if len(qs) != len(env.states) or not set(env.initial) <= qs:
        raise ValueError(f"{env.name}: bad states/initial")
    for q in env.states:
        for i in env.external_inputs:
            if (q, i) not in env.emit:
                raise ValueError(f"{env.name}: missing emit for {(q, i)!r}")
            a, c = env.emit[(q, i)]
            if a not in env.region_data_inputs or c not in env.region_clock_inputs:
                raise ValueError(f"{env.name}: emit outside region alphabet")
            for b in env.region_outputs:
                if (q, i, b) not in env.transition or (q, i, b) not in env.observation:
                    raise ValueError(f"{env.name}: missing transition/observation")
                if env.transition[(q, i, b)] not in qs:
                    raise ValueError(f"{env.name}: transition leaves state set")
                if env.observation[(q, i, b)] not in env.external_outputs:
                    raise ValueError(f"{env.name}: observation leaves output alphabet")


def feedback(
    region: InterfaceTransducer,
    env: InteractionEnvironment,
) -> InterfaceTransducer:
    """Close the loop: region output feeds environment update, observations out."""
    validate_interface(region)
    validate_environment(env)
    if tuple(region.data_inputs) != tuple(env.region_data_inputs):
        raise ValueError("region data inputs differ from environment")
    if tuple(region.clock_inputs) != tuple(env.region_clock_inputs):
        raise ValueError("region clock inputs differ from environment")
    if tuple(region.outputs) != tuple(env.region_outputs):
        raise ValueError("region outputs differ from environment")
    states = tuple((s, q) for s in region.states for q in env.states)
    dummy_c = 0
    transition = {}
    output = {}
    for s in region.states:
        for q in env.states:
            for i in env.external_inputs:
                a, c = env.emit[(q, i)]
                b = region.output[(s, a, c)]
                transition[((s, q), i, dummy_c)] = (
                    region.transition[(s, a, c)],
                    env.transition[(q, i, b)],
                )
                output[((s, q), i, dummy_c)] = env.observation[(q, i, b)]
    initial = tuple((s, q) for s in region.initial for q in env.initial)
    coupled = make_interface_transducer(
        name=f"{region.name}||{env.name}",
        states=states,
        data_inputs=env.external_inputs,
        clock_inputs=(dummy_c,),
        outputs=env.external_outputs,
        transition=transition,
        output=output,
        initial=initial,
    )
    coupled_quiescent = set(quiescent_states(coupled))
    declared = []
    env_q = set(environment_quiescent_states(env))
    for s in region.states:
        for q in env.states:
            if s in set(quiescent_states(region)) and q in env_q:
                if (s, q) in coupled_quiescent:
                    declared.append((s, q))
    return InterfaceTransducer(
        name=coupled.name,
        states=coupled.states,
        data_inputs=coupled.data_inputs,
        clock_inputs=coupled.clock_inputs,
        outputs=coupled.outputs,
        transition=coupled.transition,
        output=coupled.output,
        initial=coupled.initial,
        quiescent=tuple(declared),
    )


def verify_feedback_trace(
    region: InterfaceTransducer,
    env: InteractionEnvironment,
    external_word: Sequence[Hashable],
    *,
    initial_pair: tuple[Hashable, Hashable] | None = None,
) -> dict[str, Any]:
    """Independent step-by-step closed-loop trace of region coupled to env."""
    validate_interface(region)
    validate_environment(env)
    if initial_pair is None:
        pairs = [(s, q) for s in region.initial for q in env.initial]
    else:
        pairs = [initial_pair]
    traces = []
    for s0, q0 in pairs:
        s, q = s0, q0
        trace = []
        quiescent_seen = None
        for i in external_word:
            a, c = env.emit[(q, i)]
            b = region.output[(s, a, c)]
            o = env.observation[(q, i, b)]
            trace.append(o)
            if s in set(quiescent_states(region)) and q in set(environment_quiescent_states(env)):
                if quiescent_seen is None:
                    quiescent_seen = len(trace) - 1
            s = region.transition[(s, a, c)]
            q = env.transition[(q, i, b)]
        traces.append(
            {
                "initial": [repr(s0), repr(q0)],
                "trace": [repr(o) for o in trace],
                "joint_quiescent_first_index": quiescent_seen,
            }
        )
    return {"traces": traces}


def check_composition_traces(
    left: InterfaceTransducer,
    right: InterfaceTransducer,
    clock_word: Sequence[Hashable],
    horizon: int,
) -> dict[str, Any]:
    """Direct trace cross-check of cascade against sequential simulation."""
    comp = cascade(left, right)
    mismatches = 0
    checks = 0
    if len(left.data_inputs) ** horizon > 20_000:
        raise ValueError("trace check enumeration too large; use bounded horizon")
    for s0 in left.initial:
        for q0 in right.initial:
            for word in product(left.data_inputs, repeat=horizon):
                s, q = s0, q0
                expected = []
                for t, a in enumerate(word):
                    c = clock_word[t]
                    b = left.output[(s, a, c)]
                    expected.append(right.output[(q, b, c)])
                    s = left.transition[(s, a, c)]
                    q = right.transition[(q, b, c)]
                u = (s0, q0)
                actual = []
                for t, a in enumerate(word):
                    c = clock_word[t]
                    actual.append(comp.output[(u, a, c)])
                    u = comp.transition[(u, a, c)]
                checks += 1
                if tuple(expected) != tuple(actual):
                    mismatches += 1
    quiescent_left = set(quiescent_states(left))
    quiescent_right = set(quiescent_states(right))
    comp_quiescent = set(quiescent_states(comp))
    preservation_ok = all(
        (s, q) in comp_quiescent
        for s in quiescent_left
        for q in quiescent_right
    )
    return {
        "checks": checks,
        "mismatches": mismatches,
        "quiescent_left_count": len(quiescent_left),
        "quiescent_right_count": len(quiescent_right),
        "cascade_quiescent_count": len(comp_quiescent),
        "quiescent_preserved": preservation_ok,
        "cascade_states": len(comp.states),
        "bounded": True,
    }


# ---------------------------------------------------------------------------
# Direct constructive recovery of layered behavior with an explicit phase clock
# ---------------------------------------------------------------------------

def recover_layered_with_phase_clock(
    mealy: MealyMachine,
    horizon: int,
    *,
    name: str | None = None,
) -> dict[str, Any]:
    """Construct the explicit phase-clock expansion of a layered transducer.

    Uses the Round-3 minimal layered residual realization with layer-t class
    count q_t and common state labels 0..q-1 (q = max_t q_t).  At interaction
    t the environment supplies clock symbol t; state label c < q_t reads the
    layer-t transition/output row.  Used table entries are exactly
    sum_{t<T} q_t |A|; the full table over all q states and T clock symbols
    has q |A| T entries.  Traces are checked exactly against ``mealy``.
    """
    validate_machine(mealy)
    if horizon < 0:
        raise ValueError("horizon must be nonnegative")
    source = from_mealy(mealy, name=f"{mealy.name}/source")
    layered, layer_classes, init_map_layered = layered_residual_realization(
        mealy, horizon
    )
    class_counts = [len(layer_classes[t]) for t in range(horizon + 1)]
    q = max(class_counts) if class_counts else 1
    q = max(q, 1)
    clock_word = phase_clock_word(horizon) if horizon > 0 else ()
    clock_inputs = tuple(range(horizon)) if horizon > 0 else (0,)
    states = tuple(range(q))
    transition: dict[tuple[int, Hashable, Hashable], int] = {}
    output: dict[tuple[int, Hashable, Hashable], Hashable] = {}
    for b in states:
        for a in mealy.inputs:
            for c in clock_inputs:
                transition[(b, a, c)] = b
                output[(b, a, c)] = mealy.outputs[0]
    for t in range(horizon):
        c = clock_word[t]
        for cid in range(class_counts[t]):
            for a in mealy.inputs:
                output[(cid, a, c)] = layered.output[(t, cid, a)]
                next_cid = layered.transition[(t, cid, a)]
                if t + 1 < horizon:
                    transition[(cid, a, c)] = next_cid
                else:
                    # Terminal layer has no remaining output constraint.
                    transition[(cid, a, c)] = cid
    initial_map = {s0: init_map_layered[s0] for s0 in mealy.initial}
    initial_states = tuple(sorted(set(initial_map.values()), key=repr))
    machine = make_interface_transducer(
        name=name or f"{mealy.name}/phase-clock-recovery-{horizon}",
        states=states,
        data_inputs=mealy.inputs,
        clock_inputs=clock_inputs,
        outputs=mealy.outputs,
        transition=transition,
        output=output,
        initial=initial_states,
    )
    verification = verify_clocked_equivalence(
        source, machine, initial_map, clock_word, horizon
    )
    if not verification["valid"]:
        raise AssertionError("phase-clock recovery failed trace verification")
    cost = cost_report(machine, clock_word, horizon)
    return {
        "horizon": horizon,
        "machine": machine,
        "initial_map": initial_map,
        "verification": verification,
        "cost": cost,
        "class_counts": class_counts,
        "max_classes": q,
        "state_bits": cost["state_bits"],
        "used_program_entries": cost["used_program_entries"],
        "layered_program_entries": sum(
            class_counts[t] * len(mealy.inputs) for t in range(horizon)
        ),
        "recovery_state_equals_q": cost["reachable_states"] == q,
        "recovery_entries_equal_layered": cost["used_program_entries"]
        == sum(class_counts[t] * len(mealy.inputs) for t in range(horizon)),
    }


def clockfree_to_mealy(
    machine: InterfaceTransducer,
    name: str | None = None,
) -> MealyMachine:
    """Convert a no-clock interface transducer to a Mealy machine on data inputs."""
    validate_interface(machine)
    if len(machine.clock_inputs) != 1:
        raise ValueError("clockfree_to_mealy expects a singleton dummy clock")
    c = machine.clock_inputs[0]
    mealy = MealyMachine(
        name=name or machine.name,
        states=machine.states,
        inputs=machine.data_inputs,
        outputs=machine.outputs,
        transition={
            (s, a): machine.transition[(s, a, c)]
            for s in machine.states
            for a in machine.data_inputs
        },
        output={
            (s, a): machine.output[(s, a, c)]
            for s in machine.states
            for a in machine.data_inputs
        },
        initial=machine.initial,
    )
    validate_machine(mealy)
    return mealy
