"""Round 7B lane 3: clock/phase information-cost theory for contextual Mealy regions.

This lane quantifies the bit cost of phase/clock information across declared
models built on the Round-3/5/6 open-loop deterministic Mealy model:

* ``free_clock``: the replacement program may depend on the layer index ``t``
  (the Round-3/5 layered model); persistent state is ``q = max_t q_t`` and
  persistent bits are ``b_free = ceil(log2 q)``.  The phase index is free.
* ``time_invariant`` (phase in state): one Mealy program with no clock symbol;
  persistent state is ``N_T`` and bits are ``b_stat = ceil(log2 N_T)``.  Phase
  is encoded in the machine state.
* ``clock_port(P)``: the environment delivers a periodic clock symbol
  ``c_t = t mod P`` on a declared clock port with alphabet size ``P``; the
  replacement is one Mealy machine over ``C x A`` valid on that schedule.
  Persistent state is ``N_T^{(P)}`` and bits are ``b_clock(P) =
  ceil(log2 N_T^{(P)})``.  The retained clock symbol itself is charged as
  ``ceil(log2 P)`` interface bits per delivered symbol (separately from state).

All computations are exact finite tables and integer arithmetic.  There is no
floating point, sampling, randomness, asymptotic extrapolation, or physical
energy claim: bits in internal state, bits on a clock port, and program table
entries are distinct accounting units with no asserted exchange rate.
"""

from __future__ import annotations

import itertools
from typing import Any, Hashable, Mapping, Sequence

from experiments.contextual_theory.model import (
    MealyMachine,
    ceil_log2,
    validate_machine,
)
from experiments.round6_invariant.core import (
    layered_profile,
    reachable_layers,
)


# ---------------------------------------------------------------------------
# Clock schedules and clocked situation diagram
# ---------------------------------------------------------------------------

def periodic_schedule(period: int, horizon: int) -> tuple[int, ...]:
    """Periodic clock schedule ``c_t = t mod period`` for ``t = 0..horizon-1``."""
    if period < 1:
        raise ValueError("period must be positive")
    if horizon < 0:
        raise ValueError("horizon must be nonnegative")
    return tuple(t % period for t in range(horizon))


def clocked_inputs(
    clock_symbols: Sequence[Hashable],
    inputs: Sequence[Hashable],
) -> tuple[tuple[Hashable, Hashable], ...]:
    """Combined clock-input alphabet ``C x A`` in deterministic order."""
    return tuple((c, a) for c in clock_symbols for a in inputs)


def _clock_index_map(schedule: Sequence[Hashable]) -> tuple[tuple[Hashable, ...], dict[Hashable, int]]:
    seen: list[Hashable] = []
    index: dict[Hashable, int] = {}
    for c in schedule:
        if c not in index:
            index[c] = len(seen)
            seen.append(c)
    return tuple(seen), index


def clock_situation_diagram(
    machine: MealyMachine,
    horizon: int,
    schedule: Sequence[Hashable],
    profile: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Situation diagram for clocked stationary synthesis.

    Vertices are reachable source situations ``(t, s)`` for ``0 <= t < horizon``
    with source state ``s`` reached by exact-length-``t`` words from ``S0``.
    Each vertex carries the clock symbol ``schedule[t]``, the immediate output
    vector ``(lambda(s,a))_{a in A}`` and successors
    ``(t + 1, delta(s,a))`` (``-1`` at the terminal nonterminal layer
    ``t = horizon - 1``).

    A clocked stationary state reused at two situations with *different* clock
    symbols has independent output/transition table entries for those two
    symbols, so those situations never conflict directly.  Conflicts and
    successor-congruence constraints only couple situations carrying the same
    clock symbol.
    """
    validate_machine(machine)
    if horizon < 0:
        raise ValueError("horizon must be nonnegative")
    if len(schedule) != horizon:
        raise ValueError("schedule length must equal horizon")
    if profile is None:
        profile = layered_profile(machine, horizon)
    layers = reachable_layers(machine, horizon)
    clock_symbols, clock_index = _clock_index_map(schedule)
    if horizon == 0:
        return {
            "vertices": [],
            "vertex_index": {},
            "clock_labels": [],
            "clock_symbols": clock_symbols,
            "outputs": [],
            "successors": [],
            "layers": layers,
            "profile": profile,
        }
    vertices: list[tuple[int, Hashable]] = []
    vertex_index: dict[tuple[int, Hashable], int] = {}
    for t in range(horizon):
        for s in layers[t]:
            vertex_index[(t, s)] = len(vertices)
            vertices.append((t, s))
    clock_labels = [clock_index[schedule[t]] for (t, _) in vertices]
    outputs: list[tuple[Hashable, ...]] = []
    successors: list[tuple[int, ...]] = []
    for (t, s) in vertices:
        outputs.append(tuple(machine.output[(s, a)] for a in machine.inputs))
        if t == horizon - 1:
            successors.append(tuple(-1 for _ in machine.inputs))
        else:
            successors.append(
                tuple(
                    vertex_index[(t + 1, machine.transition[(s, a)])]
                    for a in machine.inputs
                )
            )
    return {
        "vertices": vertices,
        "vertex_index": vertex_index,
        "clock_labels": clock_labels,
        "clock_symbols": clock_symbols,
        "outputs": outputs,
        "successors": successors,
        "layers": layers,
        "profile": profile,
    }


# ---------------------------------------------------------------------------
# Exact clocked stationary congruence minimization (bounded backtracking)
# ---------------------------------------------------------------------------

def _uf_find(parent: list[int], x: int) -> int:
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


def _clone_clocked_search_state(state: dict[str, Any]) -> dict[str, Any]:
    return {
        "color": state["color"].copy(),
        "parent": state["parent"].copy(),
        "group_color": state["group_color"].copy(),
        "block_ov": [row.copy() for row in state["block_ov"]],
        "block_rep": [
            [inner.copy() for inner in clock_rows] for clock_rows in state["block_rep"]
        ],
    }


def _try_assign_clocked_vertex(
    state: dict[str, Any],
    v: int,
    block: int,
    clock_label: int,
    n_inputs: int,
    outputs: Sequence[tuple[Hashable, ...]],
    successors: Sequence[tuple[int, ...]],
) -> bool:
    color = state["color"]
    parent = state["parent"]
    group_color = state["group_color"]
    block_ov = state["block_ov"]
    block_rep = state["block_rep"]

    root_v = _uf_find(parent, v)
    forced = group_color[root_v]
    if forced != -1 and forced != block:
        return False
    existing = block_ov[block][clock_label]
    if existing is not None and existing != outputs[v]:
        return False
    block_ov[block][clock_label] = outputs[v]
    color[v] = block
    group_color[root_v] = block

    for ai in range(n_inputs):
        target = successors[v][ai]
        if target == -1:
            continue
        rep = block_rep[block][clock_label][ai]
        if rep == -1:
            block_rep[block][clock_label][ai] = target
            continue
        rt = _uf_find(parent, target)
        rr = _uf_find(parent, rep)
        if rt == rr:
            continue
        ct = group_color[rt]
        cr = group_color[rr]
        if ct != -1 and cr != -1 and ct != cr:
            return False
        parent[rr] = rt
        group_color[rt] = ct if ct != -1 else cr
    return True


def find_clocked_partition(
    clock_labels: Sequence[int],
    outputs: Sequence[tuple[Hashable, ...]],
    successors: Sequence[tuple[int, ...]],
    n_inputs: int,
    n_clock_symbols: int,
    max_blocks: int,
) -> list[int] | None:
    """Exact partition into at most ``max_blocks`` clocked stationary states.

    A block (machine state) may be used at several clock symbols.  For each
    fixed clock symbol ``c`` independently, all block members carrying ``c``
    must have one common immediate output vector, and for each input ``a`` all
    non-wildcard successors of those members must belong to one common block.
    Members carrying different clock symbols use different entries of the
    ``C x A`` table and impose no direct constraint on each other.
    """
    m = len(outputs)
    if m == 0:
        return []
    if max_blocks < 1 or n_clock_symbols < 1:
        return None

    init_state = {
        "color": [-1] * m,
        "parent": list(range(m)),
        "group_color": [-1] * m,
        "block_ov": [[None] * n_clock_symbols for _ in range(max_blocks)],
        "block_rep": [
            [[-1] * n_inputs for _ in range(n_clock_symbols)]
            for _ in range(max_blocks)
        ],
    }

    def dfs(pos: int, blocks_used: int, state: dict[str, Any]) -> list[int] | None:
        if pos == m:
            return state["color"].copy()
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
            new_state = _clone_clocked_search_state(state)
            if not _try_assign_clocked_vertex(
                new_state,
                v,
                block,
                clock_labels[v],
                n_inputs,
                outputs,
                successors,
            ):
                continue
            new_used = blocks_used if block < blocks_used else blocks_used + 1
            result = dfs(pos + 1, new_used, new_state)
            if result is not None:
                return result
        return None

    return dfs(0, 0, init_state)


def check_clocked_partition(
    colors: Sequence[int],
    clock_labels: Sequence[int],
    outputs: Sequence[tuple[Hashable, ...]],
    successors: Sequence[tuple[int, ...]],
    n_inputs: int,
) -> bool:
    """Independent verification of a clocked partition certificate."""
    blocks: dict[int, list[int]] = {}
    for v, b in enumerate(colors):
        blocks.setdefault(b, []).append(v)
    for b, members in blocks.items():
        by_clock: dict[int, list[int]] = {}
        for v in members:
            by_clock.setdefault(clock_labels[v], []).append(v)
        for c_members in by_clock.values():
            ov = outputs[c_members[0]]
            for v in c_members[1:]:
                if outputs[v] != ov:
                    return False
            for ai in range(n_inputs):
                targets = {
                    colors[successors[v][ai]]
                    for v in c_members
                    if successors[v][ai] != -1
                }
                if len(targets) > 1:
                    return False
    return True


# ---------------------------------------------------------------------------
# Construction and exact verification of clocked replacements
# ---------------------------------------------------------------------------

def _construct_clocked_machine(
    source: MealyMachine,
    horizon: int,
    schedule: Sequence[Hashable],
    declared_clock_symbols: Sequence[Hashable],
    colors: Sequence[int],
    diagram: Mapping[str, Any],
    name: str | None = None,
) -> tuple[MealyMachine, dict[Hashable, int]]:
    inputs_c = clocked_inputs(declared_clock_symbols, source.inputs)
    if horizon == 0:
        transition = {(0, sym): 0 for sym in inputs_c}
        output = {(0, sym): source.outputs[0] for sym in inputs_c}
        machine = MealyMachine(
            name=name or f"{source.name}/clocked-min-{horizon}",
            states=(0,),
            inputs=inputs_c,
            outputs=source.outputs,
            transition=transition,
            output=output,
            initial=(0,),
        )
        validate_machine(machine)
        return machine, {s: 0 for s in source.initial}

    vertices = diagram["vertices"]
    outputs = diagram["outputs"]
    successors = diagram["successors"]
    clock_labels = diagram["clock_labels"]
    used_symbols = diagram["clock_symbols"]
    used_symbol_to_index = {c: i for i, c in enumerate(used_symbols)}
    vertex_index = diagram["vertex_index"]

    used_blocks = sorted(set(colors))
    renumber = {b: i for i, b in enumerate(used_blocks)}
    block_members: dict[int, list[int]] = {b: [] for b in used_blocks}
    for v_idx, b in enumerate(colors):
        block_members[b].append(v_idx)

    transition: dict[tuple[int, tuple[Hashable, Hashable]], int] = {}
    output: dict[tuple[int, tuple[Hashable, Hashable]], Hashable] = {}
    for old_b in used_blocks:
        b = renumber[old_b]
        members = block_members[old_b]
        for c in declared_clock_symbols:
            c_idx = used_symbol_to_index.get(c)
            c_members = (
                [v for v in members if clock_labels[v] == c_idx]
                if c_idx is not None
                else []
            )
            for ai, a in enumerate(source.inputs):
                sym = (c, a)
                if not c_members:
                    output[(b, sym)] = source.outputs[0]
                    transition[(b, sym)] = b
                    continue
                output[(b, sym)] = outputs[c_members[0]][ai]
                target_blocks = {
                    colors[successors[v][ai]]
                    for v in c_members
                    if successors[v][ai] != -1
                }
                if len(target_blocks) > 1:
                    raise AssertionError("clocked partition is not transition-consistent")
                transition[(b, sym)] = (
                    renumber[next(iter(target_blocks))] if target_blocks else b
                )

    initial_map = {
        s0: renumber[colors[vertex_index[(0, s0)]]] for s0 in source.initial
    }
    machine = MealyMachine(
        name=name or f"{source.name}/clocked-min-{horizon}",
        states=tuple(range(len(used_blocks))),
        inputs=inputs_c,
        outputs=source.outputs,
        transition=transition,
        output=output,
        initial=tuple(sorted(set(initial_map.values()))),
    )
    validate_machine(machine)
    return machine, initial_map


def verify_clocked_replacement(
    source: MealyMachine,
    candidate: MealyMachine,
    initial_map: Mapping[Hashable, int],
    horizon: int,
    schedule: Sequence[Hashable],
) -> dict[str, Any]:
    """Exact trace equality on all declared initial states and words <= horizon.

    The clock symbol presented at step ``t`` is fixed to ``schedule[t]``; the
    external input ranges over the full source alphabet ``A`` at every step.
    Reachable candidate states are counted under this schedule only, since
    entries for clock symbols absent from the schedule are never consulted.
    """
    validate_machine(source)
    validate_machine(candidate)
    if len(schedule) != horizon:
        raise ValueError("schedule length must equal horizon")
    if tuple(source.outputs) != tuple(candidate.outputs):
        raise ValueError("output alphabets differ")
    input_set = set(candidate.inputs)
    for t in range(horizon):
        for a in source.inputs:
            if (schedule[t], a) not in input_set:
                raise ValueError(f"candidate lacks input ({schedule[t]!r},{a!r})")
    missing_initials = set(source.initial) - set(initial_map)
    if missing_initials:
        raise ValueError(f"initial map missing source states {missing_initials!r}")

    memo: dict[tuple[int, Hashable, int], bool] = {}

    def rec(rem: int, s: Hashable, u: Hashable) -> bool:
        if rem == 0:
            return True
        key = (rem, s, u)
        if key in memo:
            return memo[key]
        c = schedule[horizon - rem]
        ok = True
        for a in source.inputs:
            sym = (c, a)
            if source.output[(s, a)] != candidate.output[(u, sym)]:
                ok = False
                break
            if not rec(rem - 1, source.transition[(s, a)], candidate.transition[(u, sym)]):
                ok = False
                break
        memo[key] = ok
        return ok

    valid = all(rec(horizon, s0, initial_map[s0]) for s0 in source.initial)
    current = set(initial_map.values())
    reachable: set[Hashable] = set(current)
    for t in range(horizon):
        current = {
            candidate.transition[(u, (schedule[t], a))]
            for u in current
            for a in source.inputs
        }
        reachable |= current
    return {
        "valid": valid,
        "initial_map": {str(k): v for k, v in sorted(initial_map.items(), key=lambda kv: repr(kv[0]))},
        "reachable_state_count": len(reachable),
        "reachable_states": sorted(reachable),
    }


def consulted_program_entries(
    source: MealyMachine,
    candidate: MealyMachine,
    initial_map: Mapping[Hashable, int],
    horizon: int,
    schedule: Sequence[Hashable],
) -> dict[str, int]:
    """Count distinct ``(state, clock, input)`` table entries actually consulted.

    ``consulted_entries`` is the cardinality of the set of triples
    ``(u, schedule[t], a)`` encountered for reachable candidate states ``u`` at
    layer ``t`` and all ``a in A``; this is the sparse program size sufficient
    to run the horizon schedule.  ``dense_entries`` is ``|U| * |C| * |A|`` over
    all declared states and declared clock symbols.  ``layer_reachable_counts``
    records the number of distinct candidate states reachable at each layer.
    """
    current = set(initial_map.values())
    consulted_entries: set[tuple[Hashable, Hashable, Hashable]] = set()
    layer_state_counts: list[int] = []
    for t in range(horizon):
        layer_state_counts.append(len(current))
        c = schedule[t]
        for u in current:
            for a in source.inputs:
                consulted_entries.add((u, c, a))
        current = {
            candidate.transition[(u, (c, a))]
            for u in current
            for a in source.inputs
        }
    declared_clock_symbols = {c for (c, _) in candidate.inputs}
    dense = len(candidate.states) * len(declared_clock_symbols) * len(source.inputs)
    return {
        "consulted_entries": len(consulted_entries),
        "dense_entries": dense,
        "layer_reachable_state_counts": layer_state_counts,
    }


# ---------------------------------------------------------------------------
# Exact minimum clocked state count
# ---------------------------------------------------------------------------

def minimum_clocked_states(
    machine: MealyMachine,
    horizon: int,
    period: int,
    return_witness: bool = False,
    certificate: bool = True,
    schedule: Sequence[Hashable] | None = None,
) -> dict[str, Any]:
    """Exact minimum state count ``N_T^{(P)}`` of a valid period-``P`` clocked replacement.

    The declared clock alphabet is ``C = {0,...,P-1}`` (size ``P``); the
    schedule is ``schedule[t] = t mod P`` unless an explicit ``schedule`` of
    clock symbols in ``C`` is supplied.  Persistent state count is the number
    of candidate states reachable under this schedule within horizon ``T``.
    A clocked machine is time-invariant in its program and reads the clock
    symbol as part of its input alphabet ``C x A``.
    """
    validate_machine(machine)
    if horizon < 0:
        raise ValueError("horizon must be nonnegative")
    if period < 1:
        raise ValueError("period must be positive")
    declared_clock_symbols = tuple(range(period))
    if schedule is None:
        schedule = periodic_schedule(period, horizon)
    else:
        schedule = tuple(schedule)
        if len(schedule) != horizon:
            raise ValueError("schedule length must equal horizon")
        if any(c not in set(declared_clock_symbols) for c in schedule):
            raise ValueError("schedule symbols must belong to the clock alphabet 0..period-1")
    profile = layered_profile(machine, horizon)
    q = profile["max_classes"]
    free_bits = profile["persistent_bits"]
    layered_nodes = sum(profile["class_counts"][t] for t in range(horizon))
    clock_port_bits = ceil_log2(period)

    if horizon == 0:
        diagram = clock_situation_diagram(machine, 0, schedule, profile)
        colors: list[int] = []
        n_states = 1
        witness_machine: MealyMachine | None = None
        initial_map: dict[Hashable, int] | None = None
        verification: dict[str, Any] | None = None
        if certificate:
            witness_machine, initial_map = _construct_clocked_machine(
                machine,
                horizon,
                schedule,
                declared_clock_symbols,
                colors,
                diagram,
            )
            verification = verify_clocked_replacement(
                machine, witness_machine, initial_map, horizon, schedule
            )
            if not verification["valid"]:
                raise AssertionError("constructed clocked machine failed validation")
        result: dict[str, Any] = {
            "horizon": horizon,
            "period": period,
            "schedule": [],
            "used_clock_symbols": [],
            "declared_clock_alphabet": list(declared_clock_symbols),
            "class_counts": profile["class_counts"],
            "max_classes": q,
            "free_bits": free_bits,
            "clocked_states": n_states,
            "clocked_bits": ceil_log2(n_states),
            "clock_port_bits": clock_port_bits,
            "total_state_plus_port_bits": ceil_log2(n_states) + clock_port_bits,
            "layered_nonterminal_nodes": layered_nodes,
            "bounds_ok_q_layered": q <= n_states <= max(1, layered_nodes),
            "congruence_ok": True,
        }
        if certificate:
            result["verification"] = verification
        if return_witness:
            result["witness"] = witness_machine
            result["initial_map"] = initial_map or {}
            result["partition"] = list(colors)
            result["vertices"] = list(diagram["vertices"])
        return result

    diagram = clock_situation_diagram(machine, horizon, schedule, profile)
    used_clock_symbols = diagram["clock_symbols"]
    n_used_clocks = len(used_clock_symbols)
    n_inputs = len(machine.inputs)
    # Per-clock output lower bound: a single block has one output vector per
    # clock symbol, so distinct immediate output vectors at the same clock
    # symbol require distinct blocks.
    clock_output_lower = 0
    for clock_idx in range(n_used_clocks):
        distinct_outputs = {
            diagram["outputs"][v]
            for v in range(len(diagram["outputs"]))
            if diagram["clock_labels"][v] == clock_idx
        }
        clock_output_lower = max(clock_output_lower, len(distinct_outputs))
    lower = max(q, clock_output_lower)
    upper = layered_nodes
    min_states: int | None = None
    colors = None
    for n in range(lower, upper + 1):
        found = find_clocked_partition(
            diagram["clock_labels"],
            diagram["outputs"],
            diagram["successors"],
            n_inputs,
            n_used_clocks,
            n,
        )
        if found is not None:
            min_states = max(found) + 1
            colors = found
            break
    if colors is None or min_states is None:
        raise AssertionError("layered-residual partition should always be feasible")
    congruence_ok = check_clocked_partition(
        colors,
        diagram["clock_labels"],
        diagram["outputs"],
        diagram["successors"],
        n_inputs,
    )

    witness_machine = None
    initial_map = None
    verification = None
    program_counts: dict[str, int] | None = None
    if certificate:
        witness_machine, initial_map = _construct_clocked_machine(
            machine,
            horizon,
            schedule,
            declared_clock_symbols,
            colors,
            diagram,
        )
        verification = verify_clocked_replacement(
            machine, witness_machine, initial_map, horizon, schedule
        )
        if not verification["valid"]:
            raise AssertionError("constructed clocked machine failed validation")
        if verification["reachable_state_count"] != min_states:
            raise AssertionError("constructed clocked machine has unreachable states")
        program_counts = consulted_program_entries(
            machine, witness_machine, initial_map, horizon, schedule
        )

    result = {
        "horizon": horizon,
        "period": period,
        "schedule": list(schedule),
        "used_clock_symbols": list(used_clock_symbols),
        "declared_clock_alphabet": list(declared_clock_symbols),
        "class_counts": profile["class_counts"],
        "max_classes": q,
        "free_bits": free_bits,
        "clocked_states": min_states,
        "clocked_bits": ceil_log2(min_states),
        "clock_port_bits": clock_port_bits,
        "total_state_plus_port_bits": ceil_log2(min_states) + clock_port_bits,
        "layered_nonterminal_nodes": layered_nodes,
        "bounds_ok_q_layered": q <= min_states <= layered_nodes,
        "congruence_ok": congruence_ok,
    }
    if certificate and program_counts is not None:
        result["program"] = program_counts
        result["verification"] = verification
    if return_witness:
        result["witness"] = witness_machine
        result["initial_map"] = initial_map or {}
        result["partition"] = list(colors)
        result["vertices"] = list(diagram["vertices"])
        result["clock_labels"] = list(diagram["clock_labels"])
    return result


# ---------------------------------------------------------------------------
# Independent bounded brute force over clocked machines
# ---------------------------------------------------------------------------

def _all_clocked_candidates(
    n_states: int,
    clock_symbols: Sequence[Hashable],
    inputs: Sequence[Hashable],
    outputs: Sequence[Hashable],
):
    symbols = clocked_inputs(clock_symbols, inputs)
    slots = [(s, sym) for s in range(n_states) for sym in symbols]
    for trans_choice in itertools.product(range(n_states), repeat=len(slots)):
        transition = {slot: trans_choice[i] for i, slot in enumerate(slots)}
        for out_choice in itertools.product(range(len(outputs)), repeat=len(slots)):
            output = {slot: outputs[out_choice[i]] for i, slot in enumerate(slots)}
            yield transition, output


def brute_force_min_clocked_states(
    source: MealyMachine,
    horizon: int,
    period: int,
    max_states: int,
    schedule: Sequence[Hashable] | None = None,
    max_machines: int = 200_000,
) -> dict[str, Any]:
    """Bounded exhaustive search over labeled clocked Mealy machines.

    Enumerates all transition/output tables over ``C x A`` for state counts
    ``n = 1..max_states``.  Stops early if more than ``max_machines`` machines
    have been tested (reporting ``truncated=True``).  Source initial states are
    mapped to candidate states with the first initial fixed to state ``0``
    (candidate labels are symmetric).
    """
    validate_machine(source)
    if schedule is None:
        schedule = periodic_schedule(period, horizon)
    clock_symbols = tuple(range(period))
    initials = tuple(source.initial)
    total_tested = 0
    truncated = False
    for n in range(1, max_states + 1):
        for transition, output in _all_clocked_candidates(
            n, clock_symbols, source.inputs, source.outputs
        ):
            if total_tested >= max_machines:
                truncated = True
                return {
                    "min_states": None,
                    "machines_tested": total_tested,
                    "truncated": True,
                }
            total_tested += 1
            rest_mappings = itertools.product(
                range(n), repeat=max(0, len(initials) - 1)
            )
            for rest in rest_mappings:
                mapping_values = (0,) + tuple(rest)
                initial_map = {s0: u for s0, u in zip(initials, mapping_values)}
                memo: dict[tuple[int, Hashable, int], bool] = {}

                def rec(rem: int, s: Hashable, u: int) -> bool:
                    if rem == 0:
                        return True
                    key = (rem, s, u)
                    if key in memo:
                        return memo[key]
                    c = schedule[horizon - rem]
                    ok = True
                    for a in source.inputs:
                        sym = (c, a)
                        if source.output[(s, a)] != output[(u, sym)]:
                            ok = False
                            break
                        if not rec(
                            rem - 1,
                            source.transition[(s, a)],
                            transition[(u, sym)],
                        ):
                            ok = False
                            break
                    memo[key] = ok
                    return ok

                if all(rec(horizon, s0, initial_map[s0]) for s0 in initials):
                    return {
                        "min_states": n,
                        "machines_tested": total_tested,
                        "initial_map": {str(k): v for k, v in initial_map.items()},
                        "truncated": False,
                    }
    return {
        "min_states": None,
        "machines_tested": total_tested,
        "truncated": truncated,
        "initial_map": None,
    }


# ---------------------------------------------------------------------------
# Product regions (shared clock accounting) and small scans
# ---------------------------------------------------------------------------

def product_machine(first: MealyMachine, second: MealyMachine, name: str | None = None) -> MealyMachine:
    """Synchronous Cartesian product of two Mealy regions.

    The product input alphabet is the Cartesian product of the component input
    alphabets; transitions and outputs are componentwise.  Outputs are pairs
    ``(b1, b2)``.  This is the joint region whose phase can be shared when both
    components evolve on the same synchronous step schedule.
    """
    validate_machine(first)
    validate_machine(second)
    inputs = tuple((a1, a2) for a1 in first.inputs for a2 in second.inputs)
    states = tuple((s1, s2) for s1 in first.states for s2 in second.states)
    outputs = tuple((b1, b2) for b1 in first.outputs for b2 in second.outputs)
    transition: dict[tuple[tuple[Hashable, Hashable], tuple[Hashable, Hashable]], tuple[Hashable, Hashable]] = {}
    output: dict[tuple[tuple[Hashable, Hashable], tuple[Hashable, Hashable]], tuple[Hashable, Hashable]] = {}
    for s1 in first.states:
        for s2 in second.states:
            for a1 in first.inputs:
                for a2 in second.inputs:
                    state = (s1, s2)
                    sym = (a1, a2)
                    transition[(state, sym)] = (
                        first.transition[(s1, a1)],
                        second.transition[(s2, a2)],
                    )
                    output[(state, sym)] = (
                        first.output[(s1, a1)],
                        second.output[(s2, a2)],
                    )
    initial = tuple((s1, s2) for s1 in first.initial for s2 in second.initial)
    result = MealyMachine(
        name=name or f"{first.name} x {second.name}",
        states=states,
        inputs=inputs,
        outputs=outputs,
        transition=transition,
        output=output,
        initial=initial,
    )
    validate_machine(result)
    return result


def json_safe(value: Any) -> Any:
    """Recursively convert tuples/Mealy symbols to JSON-compatible values."""
    if isinstance(value, (str, int, bool)) or value is None:
        return value
    if isinstance(value, float):
        return value
    if isinstance(value, dict):
        return {str(k): json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(v) for v in value]
    return repr(value)
