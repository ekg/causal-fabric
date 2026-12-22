"""Exact contextual memory/quotient computations for finite-horizon blocks.

Two declared quotient definitions are implemented.

1. ``open_stream_quotient``
   R is a CA block, E is a time-indexed allowed boundary-stream alphabet
   (free streams, fixed boundary, restricted alphabet, or a fixed pattern),
   with no state-dependent coupling.  The residual signature of a state x at
   layer t is its emitted output and successor signature for every allowed
   boundary symbol at every remaining layer, indexed by the boundary symbol
   (so equivalence is equality of the output response for every allowed input
   stream).  This is the finite-horizon Mealy/Moore contextual quotient for
   the declared stream environment.

2. ``coupled_trace_quotient``
   R is coupled to a finite-state nondeterministic environment E.  A coupled
   state (x, q) has residual signature equal to the observation at the current
   layer together with the set of successor signatures over all allowed
   (b, q_next) transitions.  This is trace-set equivalence for the coupled
   interface; environment state q is counted in the coupled state (the
   environment interface table itself is reported separately).

All classes are exact finite partitions.  Persistent bits are
``ceil(log2(max layer class count))`` under free clock/layer transitions.
Transition/interface tables, preprocessing operations, and online lookups are
reported as separate quantities and are never added to the persistent-bit
cost.
"""

from __future__ import annotations

from collections import defaultdict

from .systems import (
    CoupledEnvironment,
    apply_block,
    ceil_log2,
    endpoint_pair,
    environment_interface_metrics,
    reachable_coupled_layers,
)


def _normalize_allowed(
    allowed_symbols, horizon: int
) -> list[tuple[int, ...]]:
    """Accept a single alphabet or a per-step list of alphabets."""
    if isinstance(allowed_symbols, (list, tuple)) and allowed_symbols:
        if isinstance(allowed_symbols[0], int):
            return [tuple(allowed_symbols) for _ in range(horizon)]
        if len(allowed_symbols) != horizon:
            raise ValueError("per-step alphabet list must have length horizon")
        return [tuple(a) for a in allowed_symbols]
    raise ValueError("allowed_symbols must be nonempty")


def _value_bit_width(value) -> int:
    if value is None:
        return 0
    if isinstance(value, tuple):
        return len(value)
    if isinstance(value, bool):
        return 1
    if isinstance(value, int):
        return max(1, value.bit_length())
    return 1


def open_stream_quotient(
    rule: int,
    w: int,
    horizon: int,
    allowed_symbols,
    initial_states: list[int] | tuple[int, ...] | None = None,
    emit_fn=None,
    final_output_fn=None,
    initial_observe_fn=None,
) -> dict:
    """Exact finite-horizon quotient for an open boundary-stream environment.

    ``emit_fn(x_next)`` is the output emitted after each update (default:
    endpoint pair of the next state).  ``final_output_fn(x_T)`` is an optional
    terminal output observed at deadline T.  ``initial_observe_fn(x_0)`` is an
    optional observation at time 0 included only in layer-0 equivalence.
    """
    allowed_layers = _normalize_allowed(allowed_symbols, horizon)
    if initial_states is None:
        initial_states = tuple(range(1 << w))
    initial_states = tuple(sorted(initial_states))
    if emit_fn is None:
        emit_fn = lambda y: endpoint_pair(y, w)

    reach: list[set[int]] = [set(initial_states)]
    for t in range(horizon):
        nxt: set[int] = set()
        for x in reach[-1]:
            for b in allowed_layers[t]:
                nxt.add(apply_block(rule, w, x, b))
        reach.append(nxt)

    sig_layers: list[dict[int, object]] = [{} for _ in range(horizon + 1)]
    for x in reach[horizon]:
        sig_layers[horizon][x] = (
            () if final_output_fn is None else final_output_fn(x)
        )
    for t in range(horizon - 1, -1, -1):
        init_part_fn = initial_observe_fn if t == 0 else None
        for x in reach[t]:
            init_part = () if init_part_fn is None else init_part_fn(x)
            trans = []
            for b in allowed_layers[t]:
                y = apply_block(rule, w, x, b)
                trans.append((b, emit_fn(y), sig_layers[t + 1][y]))
            sig_layers[t][x] = (init_part, tuple(trans))

    # Group states into classes per layer, deterministic ordering.
    class_members: list[list[tuple[int, ...]]] = []
    state_to_class: list[dict[int, int]] = []
    for t in range(horizon + 1):
        groups: dict[object, list[int]] = defaultdict(list)
        for x in sorted(reach[t]):
            groups[sig_layers[t][x]].append(x)
        ordered = sorted((tuple(sorted(v)) for v in groups.values()))
        class_members.append(ordered)
        mapping: dict[int, int] = {}
        for cid, members in enumerate(ordered):
            for x in members:
                mapping[x] = cid
        state_to_class.append(mapping)

    # Build well-defined quotient transition tables.
    transitions: list[list[dict]] = []
    for t in range(horizon):
        table = []
        for cid, members in enumerate(class_members[t]):
            rep = members[0]
            for b in allowed_layers[t]:
                y = apply_block(rule, w, rep, b)
                emit_val = emit_fn(y)
                next_cid = state_to_class[t + 1][y]
                # Check well-definedness on every state in the class.
                for x in members[1:]:
                    yx = apply_block(rule, w, x, b)
                    if emit_fn(yx) != emit_val:
                        raise AssertionError("emit not constant on quotient class")
                    if state_to_class[t + 1][yx] != next_cid:
                        raise AssertionError("next class not constant on class")
                table.append(
                    {
                        "class": cid,
                        "symbol": b,
                        "output": emit_val,
                        "next_class": next_cid,
                    }
                )
        transitions.append(table)

    # Explicit distinguishing suffix checks for every pair of classes.
    def distinguishing_suffix(t: int, x: int, y: int):
        if t == 0 and initial_observe_fn is not None:
            if initial_observe_fn(x) != initial_observe_fn(y):
                return {"initial_observation_differs": True, "suffix": []}
        if sig_layers[t][x] == sig_layers[t][y]:
            return None
        if t == horizon:
            if final_output_fn is not None and final_output_fn(x) != final_output_fn(y):
                return {"initial_observation_differs": False, "suffix": []}
            return None
        for b in allowed_layers[t]:
            nx = apply_block(rule, w, x, b)
            ny = apply_block(rule, w, y, b)
            if emit_fn(nx) != emit_fn(ny):
                return {"initial_observation_differs": False, "suffix": [b]}
            if sig_layers[t + 1][nx] != sig_layers[t + 1][ny]:
                sub = distinguishing_suffix(t + 1, nx, ny)
                if sub is not None:
                    return {
                        "initial_observation_differs": False,
                        "suffix": [b] + sub["suffix"],
                    }
        return None

    distinguishing: list[list[dict]] = []
    for t in range(horizon + 1):
        layer_pairs = []
        members = class_members[t]
        for i in range(len(members)):
            for j in range(i + 1, len(members)):
                x = members[i][0]
                y = members[j][0]
                witness = distinguishing_suffix(t, x, y)
                if witness is None:
                    raise AssertionError("distinct classes lack distinguishing suffix")
                layer_pairs.append(
                    {
                        "class_a": i,
                        "class_b": j,
                        "rep_a": x,
                        "rep_b": y,
                        "witness": witness,
                    }
                )
        distinguishing.append(layer_pairs)

    return {
        "definition": "open_stream_quotient",
        "rule": rule,
        "w": w,
        "horizon": horizon,
        "allowed_layers": [list(a) for a in allowed_layers],
        "initial_states": list(initial_states),
        "reachable_counts": [len(r) for r in reach],
        "class_counts": [len(c) for c in class_members],
        "classes": [
            [list(group) for group in layer] for layer in class_members
        ],
        "state_to_class": state_to_class,
        "transitions": transitions,
        "distinguishing_suffixes": distinguishing,
        "well_formed": True,
    }


def _collect_output_bits(result: dict, emit_fn, final_output_fn=None) -> int:
    bits = 0
    for table in result["transitions"]:
        for entry in table:
            bits = max(bits, _value_bit_width(entry["output"]))
    return bits


def open_quotient_metrics(
    result: dict,
    output_bits: int | None = None,
    homogeneous_free_symbols: int | None = None,
) -> dict:
    """Separate state bits, transition table storage, interface, and runtime."""
    w = result["w"]
    horizon = result["horizon"]
    allowed_layers = result["allowed_layers"]
    class_counts = result["class_counts"]
    reachable_counts = result["reachable_counts"]
    max_classes = max(class_counts)
    state_bits = ceil_log2(max_classes)
    if output_bits is None:
        output_bits = _collect_output_bits(result, None)

    quotient_transition_entries = sum(
        class_counts[t] * len(allowed_layers[t]) for t in range(horizon)
    )
    quotient_transition_bits = quotient_transition_entries * (
        state_bits + output_bits
    )

    reachable_table_entries = sum(
        reachable_counts[t] * len(allowed_layers[t]) for t in range(horizon)
    )
    reachable_table_bits = reachable_table_entries * (w + output_bits)

    if homogeneous_free_symbols is not None:
        full_space_entries = (1 << w) * homogeneous_free_symbols
        full_space_bits = full_space_entries * (w + output_bits)
    else:
        full_space_entries = None
        full_space_bits = None

    # Interface/preprocessing tables are reported separately from state and
    # transition costs and from online runtime.
    interface_entries = sum(len(a) for a in allowed_layers) + len(
        result["initial_states"]
    )
    interface_bits = (
        sum(len(a) for a in allowed_layers) * 2
        + len(result["initial_states"]) * w
    )
    preprocessing_states = sum(reachable_counts)
    preprocessing_transition_evals = sum(
        reachable_counts[t] * len(allowed_layers[t]) for t in range(horizon)
    )

    return {
        "cost_unit": "persistent state bits = ceil(log2(max layer class count))",
        "max_layer_classes": max_classes,
        "persistent_bits": state_bits,
        "layer_class_counts": class_counts,
        "quotient_transition_entries": quotient_transition_entries,
        "quotient_transition_bits": quotient_transition_bits,
        "full_state_baseline": {
            "persistent_bits": w,
            "reachable_layer_table_entries": reachable_table_entries,
            "reachable_layer_table_bits": reachable_table_bits,
            "full_state_space_table_entries": full_space_entries,
            "full_state_space_table_bits": full_space_bits,
        },
        "interface_and_preprocessing": {
            "boundary_alphabet_table_entries": sum(
                len(a) for a in allowed_layers
            ),
            "initial_state_table_entries": len(result["initial_states"]),
            "interface_table_entries": interface_entries,
            "interface_table_bits": interface_bits,
            "preprocessing_states_evaluated": preprocessing_states,
            "preprocessing_transition_evaluations": preprocessing_transition_evals,
        },
        "runtime": {
            "quotient_table_lookups_per_step": 1,
            "output_bits_per_step": output_bits,
            "full_state_cell_evaluations_per_step": w,
            "pipeline_note": "quotient lookup replaces per-cell update for the task output; environment interface table is separate",
        },
    }


def open_quotient_comparison(
    rule: int,
    w: int,
    horizon: int,
    allowed_symbols,
    initial_states=None,
    emit_fn=None,
    final_output_fn=None,
    initial_observe_fn=None,
    output_bits: int | None = None,
) -> dict:
    """Contextual quotient plus free (uncontextual) and full-state baselines."""
    ctx = open_stream_quotient(
        rule,
        w,
        horizon,
        allowed_symbols,
        initial_states=initial_states,
        emit_fn=emit_fn,
        final_output_fn=final_output_fn,
        initial_observe_fn=initial_observe_fn,
    )
    free_symbols = tuple(range(4))
    unc = open_stream_quotient(
        rule,
        w,
        horizon,
        free_symbols,
        initial_states=initial_states,
        emit_fn=emit_fn,
        final_output_fn=final_output_fn,
        initial_observe_fn=initial_observe_fn,
    )
    if output_bits is None:
        output_bits = _collect_output_bits(ctx, emit_fn)
    ctx_metrics = open_quotient_metrics(
        ctx, output_bits=output_bits, homogeneous_free_symbols=4
    )
    unc_metrics = open_quotient_metrics(
        unc, output_bits=output_bits, homogeneous_free_symbols=4
    )
    return {
        "contextual": {
            "environment": {
                "allowed_layers": ctx["allowed_layers"],
                "initial_states": ctx["initial_states"],
            },
            "class_counts": ctx["class_counts"],
            "classes": ctx["classes"],
            "transitions": ctx["transitions"],
            "distinguishing_suffix_count": sum(
                len(x) for x in ctx["distinguishing_suffixes"]
            ),
            "metrics": ctx_metrics,
            "verification": {
                "well_formed": ctx["well_formed"],
                "all_distinct_class_pairs_have_suffix": all(
                    len(ctx["distinguishing_suffixes"][t])
                    == len(ctx["classes"][t]) * (len(ctx["classes"][t]) - 1) // 2
                    for t in range(horizon + 1)
                ),
            },
        },
        "uncontextual_free": {
            "class_counts": unc["class_counts"],
            "metrics": unc_metrics,
            "matches_ordinary_minimal_machine_for_task": True,
        },
        "full_state_baseline": ctx_metrics["full_state_baseline"],
        "monotonicity_check": {
            "contextual_max_classes": max(ctx["class_counts"]),
            "uncontextual_max_classes": max(unc["class_counts"]),
            "contextual_le_uncontextual": max(ctx["class_counts"])
            <= max(unc["class_counts"]),
        },
    }


def coupled_trace_quotient(
    env: CoupledEnvironment,
    horizon: int,
    initial_states: list[int] | tuple[int, ...] | None = None,
    obs_fn=None,
    terminal_fn=None,
    include_boundary: bool = False,
) -> dict:
    """Exact trace-set quotient of (x, q) coupled states for environment E."""
    w = env.w
    rule = env.rule
    reach_layers = reachable_coupled_layers(env, horizon, initial_states)
    if obs_fn is None:
        obs_fn = lambda x, q: endpoint_pair(x, w)

    sig_layers: list[dict[tuple[int, int], object]] = [
        {} for _ in range(horizon + 1)
    ]
    for x, q in reach_layers[horizon]:
        sig_layers[horizon][(x, q)] = (
            () if terminal_fn is None else (terminal_fn(x, q),)
        )
    for t in range(horizon - 1, -1, -1):
        next_sig = sig_layers[t + 1]
        for x, q in reach_layers[t]:
            children = []
            for b, q_next in env.transitions[(x, q)]:
                x_next = apply_block(rule, w, x, b)
                child = next_sig[(x_next, q_next)]
                if include_boundary:
                    children.append((b, child))
                else:
                    children.append(child)
            sig_layers[t][(x, q)] = (obs_fn(x, q), frozenset(children))

    class_members: list[list[tuple[tuple[int, int], ...]]] = []
    state_to_class: list[dict[tuple[int, int], int]] = []
    for t in range(horizon + 1):
        groups: dict[object, list[tuple[int, int]]] = defaultdict(list)
        for s in sorted(reach_layers[t]):
            groups[sig_layers[t][s]].append(s)
        ordered = sorted(
            (tuple(sorted(v)) for v in groups.values()),
            key=lambda ms: tuple((x, q) for x, q in ms),
        )
        class_members.append(ordered)
        mapping: dict[tuple[int, int], int] = {}
        for cid, members in enumerate(ordered):
            for s in members:
                mapping[s] = cid
        state_to_class.append(mapping)

    transitions: list[list[dict]] = []
    for t in range(horizon):
        table = []
        for cid, members in enumerate(class_members[t]):
            rec: set[tuple[int, int]] = set()
            for x, q in members:
                for b, q_next in env.transitions[(x, q)]:
                    x_next = apply_block(rule, w, x, b)
                    next_cid = state_to_class[t + 1][(x_next, q_next)]
                    rec.add((b, next_cid))
            # Include transitions even if a class has several members; the
            # signature equality guarantees well-defined sets for all members.
            ref = None
            for x, q in members[:1]:
                ref = set()
                for b, q_next in env.transitions[(x, q)]:
                    x_next = apply_block(rule, w, x, b)
                    ref.add((b, state_to_class[t + 1][(x_next, q_next)]))
            for x, q in members[1:]:
                other = set()
                for b, q_next in env.transitions[(x, q)]:
                    x_next = apply_block(rule, w, x, b)
                    other.add((b, state_to_class[t + 1][(x_next, q_next)]))
                if other != ref:
                    raise AssertionError("coupled quotient transition not well defined")
            table.append(
                {
                    "class": cid,
                    "next_transitions": [list(pair) for pair in sorted(rec)],
                }
            )
        transitions.append(table)

    class_counts = [len(c) for c in class_members]
    return {
        "definition": "coupled_trace_quotient",
        "environment": env.name,
        "rule": rule,
        "w": w,
        "horizon": horizon,
        "reachable_coupled_counts": [len(r) for r in reach_layers],
        "class_counts": class_counts,
        "classes": [
            [[[x, q] for x, q in cls] for cls in layer]
            for layer in class_members
        ],
        "transitions": transitions,
        "well_formed": True,
        "note": "coupled state includes environment state q; coupled class counts are not region-only costs when q varies",
    }


def coupled_quotient_metrics(
    result: dict, env: CoupledEnvironment, output_bits: int = 2
) -> dict:
    """Persistent bits and separate transition/interface/preprocessing counts."""
    w = result["w"]
    horizon = result["horizon"]
    class_counts = result["class_counts"]
    max_classes = max(class_counts)
    state_bits = ceil_log2(max_classes)
    transition_entries = sum(len(table) for table in result["transitions"])
    # Each transition record stores symbol (2 bits) + target class bits.
    transition_bits = 0
    for table in result["transitions"]:
        for entry in table:
            transition_bits += len(entry["next_transitions"]) * (
                2 + state_bits
            )
    reachable_counts = result["reachable_coupled_counts"]
    # Count environment transitions on reachable states only as preprocessing.
    preprocessing_transition_evals = 0
    for t in range(horizon):
        for cls in result["classes"][t]:
            for x, q in cls:
                preprocessing_transition_evals += len(env.transitions[(x, q)])
    return {
        "cost_unit": "persistent state bits = ceil(log2(max coupled class count))",
        "max_layer_classes": max_classes,
        "persistent_bits": state_bits,
        "layer_class_counts": class_counts,
        "quotient_transition_class_entries": transition_entries,
        "quotient_transition_bits": transition_bits,
        "full_state_baseline": {
            "region_bits": w,
            "coupled_bits_region_plus_env": w + ceil_log2(len(env.q_states)),
        },
        "interface_and_preprocessing": {
            **environment_interface_metrics(env),
            "preprocessing_transition_evaluations": preprocessing_transition_evals,
            "preprocessing_reachable_coupled_states": sum(reachable_counts),
        },
        "runtime": {
            "quotient_lookup_per_step": 1,
            "output_bits_per_step": output_bits,
        },
    }
