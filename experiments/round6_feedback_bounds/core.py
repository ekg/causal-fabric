"""Exact finite-horizon models for partial observation and output feedback.

Declared models (all finite, deterministic, exact integer/mask arithmetic)
---------------------------------------------------------------------------
1. Open-loop partial-observation / free-don't-care model, horizon ``T``,
   free layer clock:
   - region ``R = (S, A, B, delta, lambda, S0)`` is a total deterministic
     Mealy machine with nonempty declared initial set ``S0``;
   - per-step observation maps ``mu_t: B -> O_t U {DC}`` for ``t = 0..T-1``,
     where ``DC`` is free don't-care (no constraint on the replacement's
     output at that step) and every non-DC value is an observed label;
   - reachable states at layer ``t`` are ``S_t = delta(S0, A^t)``;
   - the partial observed residual of ``s in S_t`` is the function over
     continuation words ``u in A^(T-t)`` giving the symbol tuple
     ``(mu_{t+j}(lambda(s_j, u_j)))_{j < T-t}``;
   - a layered arbitrary replacement has finite state sets
     ``U_0,...,U_T``, initial map ``rho_0: S0 -> U_0``, transitions
     ``delta_t: U_t x A -> U_{t+1}`` and raw outputs
     ``lambda_t: U_t x A -> B``.  It is valid iff for every ``s0 in S0`` and
     every input word of length ``T`` it matches every non-DC observed symbol.
     Occurrence splitting (the same source state occurring in several
     replacement states) is allowed.  Persistent bits are
     ``ceil(log2(max_t |U_t|))`` over reachable replacement states.

2. Output-feedback model, same horizon and free clock:
   - environment ``E = (Q, omega, Phi, Q0)`` with Moore-style input emission
     ``a_t = omega(q_t)``, raw-interface update ``q_{t+1} = Phi(q_t, b_t)``
     and nonempty declared initial set ``Q0``;
   - coupled (true output-feedback) semantics: a replacement U starts at
     ``rho_0(s0)`` and an environment initial state ``q0 in Q0`` runs with
     ``b_t = lambda^U_t(u_t, a_t)`` (the *replacement's* raw interface output)
     and ``q_{t+1} = Phi(q_t, b_t)``.  Validity requires matching R's observed
     symbol schedule on every ``(s0, q0) in S0 x Q0``;
   - prescribed-trajectory relaxation: inputs/environment states are fixed to
     the trajectories of R x E (environment updated with R's raw output) and
     the replacement only has to match observations along those fixed paths.
     When every mu_t is injective with no DC (full raw-output observation),
     coupled validity and prescribed validity are equivalent (Theorem F1).

All exact arbitrary-replacement computations are bounded to horizons 0,1,2
(open-loop) or 1,2 with declared state-count caps (feedback); no floating
point, randomness, SVD, or asymptotic extrapolation is used.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from typing import Any, Hashable, Iterable, Mapping, Sequence


# ---------------------------------------------------------------------------
# Markers, Mealy region and environment declarations
# ---------------------------------------------------------------------------


class _DCMarker:
    """Singleton marker for a free don't-care observed symbol."""

    __slots__ = ()

    def __repr__(self) -> str:
        return "DC"


DC = _DCMarker()


def ceil_log2(n: int) -> int:
    """Smallest b >= 0 with 2**b >= n (n >= 1)."""
    if n < 1:
        raise ValueError("ceil_log2 expects a positive state count")
    return 0 if n == 1 else (n - 1).bit_length()


@dataclass(frozen=True)
class MealyMachine:
    name: str
    states: tuple[Hashable, ...]
    inputs: tuple[Hashable, ...]
    outputs: tuple[Hashable, ...]
    transition: Mapping[tuple[Hashable, Hashable], Hashable]
    output: Mapping[tuple[Hashable, Hashable], Hashable]
    initial: tuple[Hashable, ...]


def validate_machine(machine: MealyMachine) -> None:
    if not machine.states or not machine.inputs or not machine.outputs or not machine.initial:
        raise ValueError(f"{machine.name}: nonempty states/inputs/outputs/initial required")
    if len(set(machine.states)) != len(machine.states):
        raise ValueError(f"{machine.name}: duplicate states")
    if len(set(machine.inputs)) != len(machine.inputs):
        raise ValueError(f"{machine.name}: duplicate inputs")
    if len(set(machine.outputs)) != len(machine.outputs):
        raise ValueError(f"{machine.name}: duplicate outputs")
    if not set(machine.initial) <= set(machine.states):
        raise ValueError(f"{machine.name}: initial states must be in states")
    states = set(machine.states)
    outputs = set(machine.outputs)
    for s in machine.states:
        for a in machine.inputs:
            if (s, a) not in machine.transition or (s, a) not in machine.output:
                raise ValueError(f"{machine.name}: missing entry ({s!r},{a!r})")
            if machine.transition[(s, a)] not in states:
                raise ValueError(f"{machine.name}: transition leaves states")
            if machine.output[(s, a)] not in outputs:
                raise ValueError(f"{machine.name}: output leaves outputs")


@dataclass(frozen=True)
class FeedbackEnvironment:
    name: str
    states: tuple[Hashable, ...]
    emit: Mapping[Hashable, Hashable]
    update: Mapping[tuple[Hashable, Hashable], Hashable]
    initial: tuple[Hashable, ...]


def validate_environment(
    env: FeedbackEnvironment, inputs: Sequence[Hashable], outputs: Sequence[Hashable]
) -> None:
    if not env.states or not env.initial:
        raise ValueError(f"{env.name}: nonempty states and initial required")
    if len(set(env.states)) != len(env.states):
        raise ValueError(f"{env.name}: duplicate states")
    states = set(env.states)
    input_set = set(inputs)
    output_set = set(outputs)
    if not set(env.initial) <= states:
        raise ValueError(f"{env.name}: initial states must be in states")
    for q in env.states:
        if q not in env.emit or env.emit[q] not in input_set:
            raise ValueError(f"{env.name}: missing/invalid emit for {q!r}")
        for b in outputs:
            if (q, b) not in env.update or env.update[(q, b)] not in states:
                raise ValueError(f"{env.name}: missing/invalid update for ({q!r},{b!r})")


def validate_observation_schedule(
    obs_schedule: Sequence[Mapping[Hashable, Any]],
    outputs: Sequence[Hashable],
    horizon: int,
) -> None:
    if len(obs_schedule) != horizon:
        raise ValueError("observation schedule length must equal horizon")
    output_set = set(outputs)
    for t, mu in enumerate(obs_schedule):
        if set(mu.keys()) != output_set:
            raise ValueError(f"observation map at t={t} must cover exactly outputs")


def full_observation_schedule(machine: MealyMachine, horizon: int) -> tuple[dict, ...]:
    """Identity observation at every step, identifying raw outputs with labels."""
    return tuple({b: b for b in machine.outputs} for _ in range(horizon))


def is_specified(symbol: Any) -> bool:
    return symbol is not DC


def symbols_compatible(x: Any, y: Any) -> bool:
    return x is DC or y is DC or x == y


# ---------------------------------------------------------------------------
# Reachability, literal residual profiles and direct residual rows
# ---------------------------------------------------------------------------


def _sorted_states(values: Iterable[Hashable]) -> tuple[Hashable, ...]:
    return tuple(sorted(set(values), key=repr))


def reachable_layers(machine: MealyMachine, horizon: int) -> list[tuple[Hashable, ...]]:
    validate_machine(machine)
    if horizon < 0:
        raise ValueError("horizon must be nonnegative")
    layers: list[tuple[Hashable, ...]] = [_sorted_states(machine.initial)]
    for _ in range(horizon):
        nxt = {
            machine.transition[(s, a)]
            for s in layers[-1]
            for a in machine.inputs
        }
        layers.append(_sorted_states(nxt))
    return layers


def backward_literal_profile(
    machine: MealyMachine,
    obs_schedule: Sequence[Mapping[Hashable, Any]],
    horizon: int,
) -> dict[str, Any]:
    """Literal equality classes of partial residual functions, backward induction.

    Two states at layer t have equal literal partial residual functions iff for
    every input symbol the immediate observed symbol (DC included) is equal and
    the successor literal residual functions are equal.  At layer T all states
    have the empty residual, one class.
    """
    validate_machine(machine)
    validate_observation_schedule(obs_schedule, machine.outputs, horizon)
    layers = reachable_layers(machine, horizon)
    class_of: list[dict[Hashable, int]] = [{} for _ in range(horizon + 1)]
    classes: list[list[tuple[Hashable, ...]]] = [[] for _ in range(horizon + 1)]
    signatures: list[dict[Hashable, Any]] = [{} for _ in range(horizon + 1)]

    classes[horizon] = [tuple(layers[horizon])]
    for s in layers[horizon]:
        class_of[horizon][s] = 0
        signatures[horizon][s] = ()

    for t in range(horizon - 1, -1, -1):
        groups: dict[Any, int] = {}
        members: list[list[Hashable]] = []
        for s in layers[t]:
            key = tuple(
                (
                    a,
                    obs_schedule[t][machine.output[(s, a)]],
                    class_of[t + 1][machine.transition[(s, a)]],
                )
                for a in machine.inputs
            )
            signatures[t][s] = key
            if key not in groups:
                groups[key] = len(members)
                members.append([])
            cid = groups[key]
            class_of[t][s] = cid
            members[cid].append(s)
        classes[t] = [tuple(group) for group in members]

    class_counts = [len(group) for group in classes]
    max_classes = max(class_counts) if class_counts else 0
    return {
        "horizon": horizon,
        "reachable_counts": [len(layer) for layer in layers],
        "class_counts": class_counts,
        "max_classes": max_classes,
        "bits": ceil_log2(max_classes) if max_classes > 1 else 0,
        "classes": [[list(group) for group in layer] for layer in classes],
        "class_of": class_of,
        "signatures": signatures,
    }


def direct_residual_rows(
    machine: MealyMachine,
    obs_schedule: Sequence[Mapping[Hashable, Any]],
    horizon: int,
    layer: int,
) -> dict[str, Any]:
    """Directly enumerate partial residual traces at one layer.

    Rows are reachable states at ``layer``; columns are all continuation words
    of length ``horizon - layer``; each entry is the observed symbol tuple.
    """
    validate_machine(machine)
    validate_observation_schedule(obs_schedule, machine.outputs, horizon)
    if not (0 <= layer <= horizon):
        raise ValueError("layer must lie in 0..horizon")
    states = reachable_layers(machine, horizon)[layer]
    remaining = horizon - layer
    words = list(product(machine.inputs, repeat=remaining))

    def simulate(s: Hashable, word: Sequence[Hashable]) -> tuple[Any, ...]:
        out = []
        for j, a in enumerate(word):
            out.append(obs_schedule[layer + j][machine.output[(s, a)]])
            s = machine.transition[(s, a)]
        return tuple(out)

    rows = [tuple(simulate(s, w) for w in words) for s in states]
    return {
        "states": list(states),
        "words": words,
        "rows": rows,
        "distinct_row_count": len(set(rows)),
    }


def rows_compatibility_masks(rows: Sequence[Sequence[tuple[Any, ...]]]) -> list[int]:
    """Bitmask compatibility relation on residual rows.

    Rows are compatible iff no continuation word has a position where both
    rows give specified, different symbols.
    """
    n = len(rows)
    masks = [(1 << i) for i in range(n)]

    def row_compatible(i: int, j: int) -> bool:
        for tr_i, tr_j in zip(rows[i], rows[j]):
            for x, y in zip(tr_i, tr_j):
                if not symbols_compatible(x, y):
                    return False
        return True

    for i in range(n):
        for j in range(i + 1, n):
            if row_compatible(i, j):
                masks[i] |= 1 << j
                masks[j] |= 1 << i
    return masks


# ---------------------------------------------------------------------------
# Exact minimum clique cover / graph coloring
# ---------------------------------------------------------------------------


def exact_clique_cover(compat_masks: Sequence[int]) -> dict[str, Any]:
    """Exact minimum clique cover of an undirected graph given compatibility masks.

    Equivalently exact chromatic number of the incompatibility graph (color
    classes are cliques of the compatibility graph).  DSATUR branch and bound
    with a greedy initial upper bound and deterministic tie-breaking.
    """
    n = len(compat_masks)
    if n == 0:
        return {"number": 0, "coloring": [], "cliques": [], "nodes": 0}
    all_mask = (1 << n) - 1
    incomp = [0] * n
    for i in range(n):
        without_self = all_mask & ~(1 << i)
        incompatible = without_self & ~compat_masks[i]
        incomp[i] = incompatible

    colors = [-1] * n
    # Deterministic greedy upper bound using descending incompatibility degree.
    greedy_order = sorted(range(n), key=lambda v: (-incomp[v].bit_count(), v))
    greedy_colors = [-1] * n
    for v in greedy_order:
        used = {greedy_colors[u] for u in range(n) if greedy_colors[u] >= 0 and (incomp[v] >> u) & 1}
        c = 0
        while c in used:
            c += 1
        greedy_colors[v] = c
    best = [max(greedy_colors) + 1, tuple(greedy_colors), [0]]

    def rec(colored: int, used_colors: int) -> None:
        best[2][0] += 1
        if used_colors >= best[0]:
            return
        if colored == n:
            best[0] = used_colors
            best[1] = tuple(colors)
            return
        # Choose uncolored vertex with maximum saturation, then degree.
        best_v = -1
        best_sat = -1
        best_deg = -1
        for v in range(n):
            if colors[v] != -1:
                continue
            sat_colors = {
                colors[u]
                for u in range(n)
                if colors[u] != -1 and ((incomp[v] >> u) & 1)
            }
            sat = len(sat_colors)
            deg = incomp[v].bit_count()
            if sat > best_sat or (sat == best_sat and deg > best_deg):
                best_sat = sat
                best_deg = deg
                best_v = v
        forbidden = {
            colors[u]
            for u in range(n)
            if colors[u] != -1 and ((incomp[best_v] >> u) & 1)
        }
        for c in range(used_colors + 1):
            if c in forbidden:
                continue
            colors[best_v] = c
            rec(colored + 1, used_colors + (1 if c == used_colors else 0))
            colors[best_v] = -1

    rec(0, 0)
    coloring = list(best[1])
    cliques = [
        [i for i in range(n) if coloring[i] == c]
        for c in range(best[0])
    ]
    return {
        "number": best[0],
        "coloring": coloring,
        "cliques": cliques,
        "nodes": best[2][0],
    }


def one_way_profile(
    machine: MealyMachine,
    obs_schedule: Sequence[Mapping[Hashable, Any]],
    horizon: int,
) -> dict[str, Any]:
    """One-way deterministic communication messages for the partial residual table.

    Alice holds a reachable state at layer t and sends one fixed-length message;
    Bob holds a continuation word and outputs a total trace consistent with all
    rows sharing the message.  Minimum messages at layer t = minimum clique
    cover of the row compatibility graph.
    """
    validate_machine(machine)
    validate_observation_schedule(obs_schedule, machine.outputs, horizon)
    per_layer = []
    for t in range(horizon + 1):
        table = direct_residual_rows(machine, obs_schedule, horizon, t)
        masks = rows_compatibility_masks(table["rows"])
        cover = exact_clique_cover(masks)
        messages = cover["number"]
        per_layer.append(
            {
                "t": t,
                "literal_distinct_rows": table["distinct_row_count"],
                "compatibility_messages": messages,
                "bits": ceil_log2(messages) if messages > 1 else 0,
                "coloring": cover["coloring"],
                "message_blocks": cover["cliques"],
            }
        )
    max_messages = max(item["compatibility_messages"] for item in per_layer)
    return {
        "per_layer": per_layer,
        "max_messages": max_messages,
        "persistent_bits": ceil_log2(max_messages) if max_messages > 1 else 0,
    }


# ---------------------------------------------------------------------------
# Exact arbitrary layered replacement solver, open-loop partial observation
# ---------------------------------------------------------------------------


def set_partitions(n: int) -> Iterable[tuple[int, ...]]:
    """All restricted-growth-string partitions of {0,...,n-1}."""
    if n == 0:
        yield ()
        return
    part = [0] * n

    def rec(i: int, max_color: int):
        if i == n:
            yield tuple(part)
            return
        for c in range(max_color + 1):
            part[i] = c
            yield from rec(i + 1, max(max_color, c + 1))

    yield from rec(0, 0)


def _label_preimage(
    obs_schedule_t: Mapping[Hashable, Any], outputs: Sequence[Hashable]
) -> dict[Any, Hashable]:
    preimage: dict[Any, Hashable] = {}
    for b in outputs:
        label = obs_schedule_t[b]
        if label is not DC and label not in preimage:
            preimage[label] = b
    return preimage


def _compatible_set(indices: Sequence[int], masks: Sequence[int]) -> bool:
    for idx in range(len(indices)):
        i = indices[idx]
        for jdx in range(idx + 1, len(indices)):
            j = indices[jdx]
            if not ((masks[i] >> j) & 1):
                return False
    return True


def _block_output_choice(
    block: Sequence[int],
    states: Sequence[Hashable],
    a: Hashable,
    machine: MealyMachine,
    mu_t: Mapping[Hashable, Any],
    preimage: Mapping[Any, Hashable],
) -> dict[str, Any]:
    labels = []
    for idx in block:
        symbol = mu_t[machine.output[(states[idx], a)]]
        if symbol is not DC:
            labels.append(symbol)
    distinct = set(labels)
    if len(distinct) > 1:
        return {"ok": False, "conflict": sorted(distinct, key=repr)}
    if distinct:
        label = next(iter(distinct))
        return {"ok": True, "raw": preimage[label], "label": label}
    return {"ok": True, "raw": machine.outputs[0], "label": DC}


def verify_layered_replacement(
    machine: MealyMachine,
    obs_schedule: Sequence[Mapping[Hashable, Any]],
    horizon: int,
    replacement: Mapping[str, Any],
) -> dict[str, Any]:
    """Exhaustive rollout verification over all initial states and input words."""
    validate_machine(machine)
    validate_observation_schedule(obs_schedule, machine.outputs, horizon)
    state_counts = replacement["state_counts"]
    if len(state_counts) != horizon + 1:
        return {"ok": False, "errors": ["bad state_counts length"]}
    initial_map = replacement["initial_map"]
    transition_table = replacement["transition_table"]
    output_table = replacement["output_table"]
    errors: list[str] = []
    words_checked = 0
    reachable: list[set[int]] = [set() for _ in range(horizon + 1)]
    if len(transition_table) != horizon or len(output_table) != horizon:
        return {"ok": False, "errors": ["bad table lengths"]}
    for s0 in machine.initial:
        if s0 not in initial_map:
            errors.append(f"missing initial map for {s0!r}")
            continue
        u0 = initial_map[s0]
        if not (0 <= int(u0) < state_counts[0]):
            errors.append(f"initial map target {u0!r} out of range")
            continue
        for word in product(machine.inputs, repeat=horizon):
            words_checked += 1
            s = s0
            u = int(u0)
            reachable[0].add(u)
            for t, a in enumerate(word):
                key = (u, a)
                if key not in output_table[t] or key not in transition_table[t]:
                    errors.append(f"missing table entry {key!r} at t={t}")
                    break
                raw_u = output_table[t][key]
                spec = obs_schedule[t][machine.output[(s, a)]]
                got = obs_schedule[t][raw_u]
                if spec is not DC and got != spec:
                    errors.append(
                        f"s0={s0!r} word={word!r} t={t}: got {got!r} != spec {spec!r}"
                    )
                    break
                s = machine.transition[(s, a)]
                u = int(transition_table[t][key])
                if not (0 <= u < state_counts[t + 1]):
                    errors.append(f"transition target {u} out of range at t={t}")
                    break
                reachable[t + 1].add(u)
        if len(errors) >= 8:
            break
    return {
        "ok": not errors,
        "errors": errors[:8],
        "words_checked": words_checked,
        "reachable_state_counts": [len(S) for S in reachable],
    }


def completion_obdd_profile(
    replacement: Mapping[str, Any],
    machine_inputs: Sequence[Hashable],
    obs_schedule: Sequence[Mapping[Hashable, Any]],
    horizon: int,
) -> dict[str, Any]:
    """Reduced time-ordered OBDD width profile of the replacement's completion.

    States are the reachable replacement states under all input words; two
    states at layer t are equivalent iff their observed residual traces are
    equal (backward signature with immediate observed symbol and successor
    class).
    """
    state_counts = replacement["state_counts"]
    initial = sorted({int(v) for v in replacement["initial_map"].values()})
    output_table = replacement["output_table"]
    transition_table = replacement["transition_table"]

    reachable: list[set[int]] = [set(initial)]
    for t in range(horizon):
        nxt: set[int] = set()
        for u in reachable[t]:
            for a in machine_inputs:
                nxt.add(int(transition_table[t][(u, a)]))
        reachable.append(nxt)

    class_of: list[dict[int, int]] = [{} for _ in range(horizon + 1)]
    classes: list[list[int]] = [[] for _ in range(horizon + 1)]
    classes[horizon] = sorted(reachable[horizon])
    for u in classes[horizon]:
        class_of[horizon][u] = 0
    for t in range(horizon - 1, -1, -1):
        groups: dict[Any, int] = {}
        members: list[list[int]] = []
        for u in sorted(reachable[t]):
            key = tuple(
                (
                    a,
                    obs_schedule[t][output_table[t][(u, a)]],
                    class_of[t + 1][int(transition_table[t][(u, a)])],
                )
                for a in machine_inputs
            )
            if key not in groups:
                groups[key] = len(members)
                members.append([])
            cid = groups[key]
            class_of[t][u] = cid
            members[cid].append(u)
        classes[t] = members
    class_counts = [len(members) for members in classes]
    max_classes = max(class_counts) if class_counts else 0
    return {
        "reachable_counts": [len(S) for S in reachable],
        "class_counts": class_counts,
        "max_classes": max_classes,
        "bits": ceil_log2(max_classes) if max_classes > 1 else 0,
    }


def exact_arbitrary_replacement_h1(
    machine: MealyMachine,
    obs_schedule: Sequence[Mapping[Hashable, Any]],
) -> dict[str, Any]:
    validate_machine(machine)
    validate_observation_schedule(obs_schedule, machine.outputs, 1)
    layers = reachable_layers(machine, 1)
    S0, S1 = list(layers[0]), list(layers[1])
    table0 = direct_residual_rows(machine, obs_schedule, 1, 0)
    masks0 = rows_compatibility_masks(table0["rows"])
    cover = exact_clique_cover(masks0)
    k0 = cover["number"]
    blocks = cover["cliques"]
    pre0 = _label_preimage(obs_schedule[0], machine.outputs)
    O0: dict[tuple[int, Hashable], Hashable] = {}
    for c, block in enumerate(blocks):
        for a in machine.inputs:
            choice = _block_output_choice(block, S0, a, machine, obs_schedule[0], pre0)
            if not choice["ok"]:
                raise RuntimeError(f"h1 block conflict: {choice}")
            O0[(c, a)] = choice["raw"]
    T0 = {(c, a): 0 for c in range(k0) for a in machine.inputs}
    replacement = {
        "class_counts": [k0, 1],
        "state_counts": [k0, 1],
        "persistent_bits": ceil_log2(max(k0, 1)),
        "initial_map": {S0[i]: int(cover["coloring"][i]) for i in range(len(S0))},
        "transition_table": [T0],
        "output_table": [O0],
        "blocks_layer0": [[S0[i] for i in block] for block in blocks],
        "bucket_coloring": None,
    }
    verification = verify_layered_replacement(machine, obs_schedule, 1, replacement)
    completion = completion_obdd_profile(replacement, machine.inputs, obs_schedule, 1)
    return {
        "horizon": 1,
        "best_profile": [k0, 1],
        "min_max": max(k0, 1),
        "persistent_bits": replacement["persistent_bits"],
        "replacement": replacement,
        "verification": verification,
        "completion_obdd": completion,
        "candidates_checked": 1,
    }


def _h2_solver_state(
    machine: MealyMachine,
    obs_schedule: Sequence[Mapping[Hashable, Any]],
) -> dict[str, Any]:
    validate_machine(machine)
    validate_observation_schedule(obs_schedule, machine.outputs, 2)
    layers = reachable_layers(machine, 2)
    S0, S1, S2 = [list(layer) for layer in layers]
    table0 = direct_residual_rows(machine, obs_schedule, 2, 0)
    table1 = direct_residual_rows(machine, obs_schedule, 2, 1)
    masks0 = rows_compatibility_masks(table0["rows"])
    masks1 = rows_compatibility_masks(table1["rows"])
    idx1 = {s: i for i, s in enumerate(S1)}
    succ1 = {
        (S0[i], a): idx1[machine.transition[(S0[i], a)]]
        for i in range(len(S0))
        for a in machine.inputs
    }
    return {
        "layers": layers,
        "S0": S0,
        "S1": S1,
        "S2": S2,
        "masks0": masks0,
        "masks1": masks1,
        "succ1": succ1,
        "table0": table0,
        "table1": table1,
    }


def exact_arbitrary_replacement_h2(
    machine: MealyMachine,
    obs_schedule: Sequence[Mapping[Hashable, Any]],
) -> dict[str, Any]:
    """Exact minimum arbitrary layered replacement for horizon 2.

    Enumerates all partitions of S0 into compatible classes; for each block and
    input the successor set must be a clique at layer 1.  Transition buckets
    (block, input) are colored with the exact chromatic number of the bucket
    incompatibility graph (occurrence splitting allows the same source state in
    several layer-1 replacement states).  Minimizes the lexicographic cost
    (max profile, sum profile, profile).  The terminal layer has one state.
    """
    data = _h2_solver_state(machine, obs_schedule)
    S0, S1 = data["S0"], data["S1"]
    masks0, masks1 = data["masks0"], data["masks1"]
    succ1 = data["succ1"]
    n0 = len(S0)
    inputs = machine.inputs
    pre0 = _label_preimage(obs_schedule[0], machine.outputs)
    pre1 = _label_preimage(obs_schedule[1], machine.outputs)

    best: dict[str, Any] | None = None
    best_cost: tuple | None = None
    candidates_checked = 0
    for part in set_partitions(n0):
        candidates_checked += 1
        k0 = max(part) + 1
        blocks = [[i for i in range(n0) if part[i] == c] for c in range(k0)]
        if not all(_compatible_set(block, masks0) for block in blocks):
            continue
        buckets: list[dict[str, Any]] = []
        valid = True
        for c, block in enumerate(blocks):
            for a in inputs:
                succ_set = tuple(sorted({succ1[(S0[i], a)] for i in block}))
                if not _compatible_set(succ_set, masks1):
                    valid = False
                    break
                buckets.append({"block": c, "input": a, "successors": succ_set})
            if not valid:
                break
        if not valid:
            continue
        nb = len(buckets)
        bucket_compat = [1 << i for i in range(nb)]
        for i in range(nb):
            for j in range(i + 1, nb):
                union = tuple(sorted(set(buckets[i]["successors"]) | set(buckets[j]["successors"])))
                if _compatible_set(union, masks1):
                    bucket_compat[i] |= 1 << j
                    bucket_compat[j] |= 1 << i
        cover = exact_clique_cover(bucket_compat)
        k1 = cover["number"]
        profile = (k0, k1, 1)
        cost = (max(profile), sum(profile), profile)
        if best_cost is None or cost < best_cost:
            best_cost = cost
            best = {
                "partition": part,
                "blocks": blocks,
                "buckets": buckets,
                "bucket_cover": cover,
                "profile": profile,
            }
    if best is None:
        raise RuntimeError("no valid h2 arbitrary replacement found")

    part = best["partition"]
    blocks = best["blocks"]
    buckets = best["buckets"]
    bucket_coloring = best["bucket_cover"]["coloring"]
    k0, k1, _ = best["profile"]
    T0 = {}
    O0 = {}
    for c, block in enumerate(blocks):
        for a in inputs:
            choice = _block_output_choice(block, S0, a, machine, obs_schedule[0], pre0)
            if not choice["ok"]:
                raise RuntimeError(f"h2 layer0 conflict: {choice}")
            O0[(c, a)] = choice["raw"]
    for bi, bucket in enumerate(buckets):
        T0[(bucket["block"], bucket["input"])] = int(bucket_coloring[bi])
    T1 = {(col, a): 0 for col in range(k1) for a in inputs}
    # Layer-1 output choices: union of successor states of buckets in each color.
    color_sources: dict[int, set[int]] = {col: set() for col in range(k1)}
    for bi, bucket in enumerate(buckets):
        col = int(bucket_coloring[bi])
        color_sources[col].update(bucket["successors"])
    O1 = {}
    for col in range(k1):
        sources = sorted(color_sources[col])
        # Pairwise bucket compatibility + internal cliques => joint clique,
        # hence no symbol conflict inside a color class.
        for a in inputs:
            labels = []
            for idx in sources:
                symbol = obs_schedule[1][machine.output[(S1[idx], a)]]
                if symbol is not DC:
                    labels.append(symbol)
            distinct = set(labels)
            if len(distinct) > 1:
                raise RuntimeError(f"h2 layer1 color conflict: {sorted(distinct, key=repr)}")
            if distinct:
                O1[(col, a)] = pre1[next(iter(distinct))]
            else:
                O1[(col, a)] = machine.outputs[0]
    replacement = {
        "class_counts": [k0, k1, 1],
        "state_counts": [k0, k1, 1],
        "persistent_bits": ceil_log2(max(k0, k1, 1)),
        "initial_map": {S0[i]: int(part[i]) for i in range(n0)},
        "transition_table": [T0, T1],
        "output_table": [O0, O1],
        "blocks_layer0": [[S0[i] for i in block] for block in blocks],
        "bucket_coloring": [
            {
                "block": bucket["block"],
                "input": bucket["input"],
                "successor_states": [S1[idx] for idx in bucket["successors"]],
                "color": int(bucket_coloring[bi]),
            }
            for bi, bucket in enumerate(buckets)
        ],
    }
    verification = verify_layered_replacement(machine, obs_schedule, 2, replacement)
    completion = completion_obdd_profile(replacement, inputs, obs_schedule, 2)
    return {
        "horizon": 2,
        "best_profile": [k0, k1, 1],
        "min_max": max(k0, k1, 1),
        "persistent_bits": replacement["persistent_bits"],
        "best_cost": [best_cost[0], best_cost[1], list(best_cost[2])],
        "replacement": replacement,
        "verification": verification,
        "completion_obdd": completion,
        "candidates_checked": candidates_checked,
    }


def exact_arbitrary_replacement(
    machine: MealyMachine,
    obs_schedule: Sequence[Mapping[Hashable, Any]],
    horizon: int,
) -> dict[str, Any]:
    if horizon == 0:
        replacement = {
            "class_counts": [1],
            "state_counts": [1],
            "persistent_bits": 0,
            "initial_map": {s: 0 for s in machine.initial},
            "transition_table": [],
            "output_table": [],
            "blocks_layer0": [list(machine.initial)],
            "bucket_coloring": None,
        }
        verification = verify_layered_replacement(machine, obs_schedule, 0, replacement)
        completion = completion_obdd_profile(replacement, machine.inputs, obs_schedule, 0)
        return {
            "horizon": 0,
            "best_profile": [1],
            "min_max": 1,
            "persistent_bits": 0,
            "replacement": replacement,
            "verification": verification,
            "completion_obdd": completion,
            "candidates_checked": 1,
        }
    if horizon == 1:
        return exact_arbitrary_replacement_h1(machine, obs_schedule)
    if horizon == 2:
        return exact_arbitrary_replacement_h2(machine, obs_schedule)
    raise NotImplementedError("exact arbitrary replacement solver is bounded to horizon <= 2")


# ---------------------------------------------------------------------------
# Output-feedback coupled product, residual paths and replacement search
# ---------------------------------------------------------------------------


def feedback_trajectory_rows(
    machine: MealyMachine,
    env: FeedbackEnvironment,
    obs_schedule: Sequence[Mapping[Hashable, Any]],
    horizon: int,
) -> dict[str, Any]:
    """Coupled R x E trajectories and per-layer residual path rows.

    The environment update in these trajectories uses R's raw output (this is
    the prescribed-trajectory table; under full observation it equals the
    coupled table by Theorem F1).  Each row is the pair (future input word,
    future observed symbol tuple) from a reachable coupled pair (s, q) at layer
    t.
    """
    validate_machine(machine)
    validate_environment(env, machine.inputs, machine.outputs)
    validate_observation_schedule(obs_schedule, machine.outputs, horizon)

    initial_pairs = list(product(machine.initial, env.initial))
    trajectories = []
    reachable_pairs: list[set[tuple[Hashable, Hashable]]] = [
        set() for _ in range(horizon + 1)
    ]
    for s0, q0 in initial_pairs:
        s, q = s0, q0
        inputs_hist: list[Hashable] = []
        outputs_hist: list[Hashable] = []
        obs_hist: list[Any] = []
        pairs: list[tuple[Hashable, Hashable]] = [(s, q)]
        reachable_pairs[0].add((s, q))
        for t in range(horizon):
            a = env.emit[q]
            b = machine.output[(s, a)]
            obs = obs_schedule[t][b]
            inputs_hist.append(a)
            outputs_hist.append(b)
            obs_hist.append(obs)
            s = machine.transition[(s, a)]
            q = env.update[(q, b)]
            pairs.append((s, q))
            reachable_pairs[t + 1].add((s, q))
        trajectories.append(
            {
                "initial_state": s0,
                "initial_env": q0,
                "pairs": pairs,
                "inputs": inputs_hist,
                "raw_outputs": outputs_hist,
                "observations": obs_hist,
            }
        )

    per_layer = []
    for t in range(horizon + 1):
        pairs = sorted(reachable_pairs[t], key=repr)
        remaining = horizon - t
        rows = []
        for s, q in pairs:
            w = []
            y = []
            ss, qq = s, q
            for j in range(remaining):
                a = env.emit[qq]
                b = machine.output[(ss, a)]
                w.append(a)
                y.append(obs_schedule[t + j][b])
                ss = machine.transition[(ss, a)]
                qq = env.update[(qq, b)]
            rows.append({"pair": (s, q), "input_word": tuple(w), "observed": tuple(y)})
        per_layer.append({"t": t, "pairs": pairs, "rows": rows})
    return {
        "initial_pairs": initial_pairs,
        "trajectories": trajectories,
        "reachable_pair_counts": [len(S) for S in reachable_pairs],
        "per_layer": per_layer,
    }


def feedback_row_partial_function(
    row: Mapping[str, Any],
    inputs: Sequence[Hashable],
    remaining: int,
) -> tuple[tuple[Any, ...], ...]:
    """Partial constraint function of a prescribed feedback path row.

    For every continuation word u of length ``remaining``, the row constrains
    the output symbols along the common prefix of u and the row's input word,
    and is DC elsewhere.
    """
    w = row["input_word"]
    y = row["observed"]
    func = []
    for u in product(inputs, repeat=remaining):
        prefix = 0
        while prefix < remaining and prefix < len(w) and u[prefix] == w[prefix]:
            prefix += 1
        trace = []
        for j in range(remaining):
            trace.append(y[j] if j < prefix else DC)
        func.append(tuple(trace))
    return tuple(func)


def feedback_residual_report(
    machine: MealyMachine,
    env: FeedbackEnvironment,
    obs_schedule: Sequence[Mapping[Hashable, Any]],
    horizon: int,
) -> dict[str, Any]:
    """Literal path-residual classes and compatibility clique cover per layer."""
    rows_data = feedback_trajectory_rows(machine, env, obs_schedule, horizon)
    per_layer = []
    for t in range(horizon + 1):
        if t == horizon:
            per_layer.append(
                {
                    "t": t,
                    "pair_count": len(rows_data["per_layer"][t]["rows"]),
                    "literal_distinct_functions": 1 if rows_data["per_layer"][t]["rows"] else 0,
                    "compatibility_messages": 1 if rows_data["per_layer"][t]["rows"] else 0,
                    "bits_literal": 0,
                    "bits_messages": 0,
                    "rows": rows_data["per_layer"][t]["rows"],
                    "coloring": [0] * len(rows_data["per_layer"][t]["rows"]),
                    "message_blocks": [list(range(len(rows_data["per_layer"][t]["rows"])))],
                }
            )
            continue
        remaining = horizon - t
        rows = rows_data["per_layer"][t]["rows"]
        functions = [
            feedback_row_partial_function(row, machine.inputs, remaining)
            for row in rows
        ]
        distinct_literal = len(set(functions))
        masks = rows_compatibility_masks(functions)
        cover = exact_clique_cover(masks)
        messages = cover["number"]
        per_layer.append(
            {
                "t": t,
                "pair_count": len(rows),
                "literal_distinct_functions": distinct_literal,
                "compatibility_messages": messages,
                "bits_literal": ceil_log2(distinct_literal) if distinct_literal > 1 else 0,
                "bits_messages": ceil_log2(messages) if messages > 1 else 0,
                "rows": rows,
                "coloring": cover["coloring"],
                "message_blocks": cover["cliques"],
            }
        )
    max_literal = max(item["literal_distinct_functions"] for item in per_layer)
    max_messages = max(item["compatibility_messages"] for item in per_layer)
    return {
        "horizon": horizon,
        "reachable_pair_counts": rows_data["reachable_pair_counts"],
        "initial_pairs": rows_data["initial_pairs"],
        "trajectories": rows_data["trajectories"],
        "per_layer": per_layer,
        "max_literal_classes": max_literal,
        "literal_bits": ceil_log2(max_literal) if max_literal > 1 else 0,
        "max_compatibility_messages": max_messages,
        "one_way_bits": ceil_log2(max_messages) if max_messages > 1 else 0,
    }


def verify_feedback_replacement(
    machine: MealyMachine,
    env: FeedbackEnvironment,
    obs_schedule: Sequence[Mapping[Hashable, Any]],
    horizon: int,
    replacement: Mapping[str, Any],
    mode: str,
) -> dict[str, Any]:
    """Exact rollout verification in coupled or prescribed feedback semantics."""
    if mode not in ("coupled", "prescribed"):
        raise ValueError("mode must be 'coupled' or 'prescribed'")
    validate_machine(machine)
    validate_environment(env, machine.inputs, machine.outputs)
    validate_observation_schedule(obs_schedule, machine.outputs, horizon)
    state_counts = replacement["state_counts"]
    initial_map = replacement["initial_map"]
    transition_table = replacement["transition_table"]
    output_table = replacement["output_table"]
    errors: list[str] = []
    reachable: list[set[int]] = [set() for _ in range(horizon + 1)]
    rollouts = []
    if len(state_counts) != horizon + 1:
        return {"ok": False, "errors": ["bad state_counts length"], "rollouts": []}
    for s0, q0 in product(machine.initial, env.initial):
        if s0 not in initial_map:
            errors.append(f"missing initial map for {s0!r}")
            continue
        u = int(initial_map[s0])
        s, q = s0, q0
        us = []
        inputs_hist = []
        obs_hist = []
        ok = True
        for t in range(horizon):
            us.append(u)
            reachable[t].add(u)
            a = env.emit[q]
            key = (u, a)
            if key not in output_table[t] or key not in transition_table[t]:
                errors.append(f"({s0!r},{q0!r}) t={t}: missing entry {key!r}")
                ok = False
                break
            b_u = output_table[t][key]
            b_r = machine.output[(s, a)]
            spec = obs_schedule[t][b_r]
            got = obs_schedule[t][b_u]
            if spec is not DC and got != spec:
                errors.append(
                    f"({s0!r},{q0!r}) t={t} input={a!r}: got {got!r} != spec {spec!r}"
                )
                ok = False
                break
            inputs_hist.append(a)
            obs_hist.append(got)
            s = machine.transition[(s, a)]
            env_feedback = b_u if mode == "coupled" else b_r
            q = env.update[(q, env_feedback)]
            u = int(transition_table[t][key])
            if not (0 <= u < state_counts[t + 1]):
                errors.append(f"transition target {u} out of range at t={t}")
                ok = False
                break
        if ok:
            reachable[horizon].add(u)
            us.append(u)
            rollouts.append(
                {
                    "initial_state": s0,
                    "initial_env": q0,
                    "replacement_states": us,
                    "inputs": inputs_hist,
                    "observed": obs_hist,
                }
            )
        if len(errors) >= 8:
            break
    return {
        "ok": not errors,
        "errors": errors[:8],
        "rollouts": rollouts,
        "reachable_state_counts": [len(S) for S in reachable],
    }


def search_feedback_replacement(
    machine: MealyMachine,
    env: FeedbackEnvironment,
    obs_schedule: Sequence[Mapping[Hashable, Any]],
    horizon: int,
    mode: str,
    max_states: int = 2,
) -> dict[str, Any]:
    """Exact exhaustive search over layered replacements with small state counts.

    Bounded to horizons 1 and 2 and declared ``max_states`` per nonterminal
    layer (the terminal layer has one state).  Enumerates every initial map,
    raw output table and transition table for nominal state counts in
    ``1..max_states``; unused nominal states may occur, and the reported profile
    counts states reachable in the union of coupled/prescribed rollouts.
    """
    if mode not in ("coupled", "prescribed"):
        raise ValueError("mode must be 'coupled' or 'prescribed'")
    if horizon not in (1, 2):
        raise NotImplementedError("feedback replacement search is bounded to horizon <= 2")
    validate_machine(machine)
    validate_environment(env, machine.inputs, machine.outputs)
    validate_observation_schedule(obs_schedule, machine.outputs, horizon)

    inputs = machine.inputs
    outputs = machine.outputs
    S0 = list(machine.initial)
    candidates_checked = 0
    valid_count = 0
    best: dict[str, Any] | None = None
    best_cost: tuple | None = None

    def evaluate(candidate: dict[str, Any]) -> None:
        nonlocal candidates_checked, valid_count, best, best_cost
        candidates_checked += 1
        check = verify_feedback_replacement(
            machine, env, obs_schedule, horizon, candidate, mode
        )
        if not check["ok"]:
            return
        valid_count += 1
        profile = list(check["reachable_state_counts"])
        # Terminal layer is forced to one state and is already counted.
        cost = (max(profile), sum(profile), tuple(profile))
        if best_cost is None or cost < best_cost:
            best_cost = cost
            best = {
                "profile": profile,
                "candidate": candidate,
                "verification": check,
            }

    for k0 in range(1, max_states + 1):
        tables0_keys = [(u, a) for u in range(k0) for a in inputs]
        for initial_targets in product(range(k0), repeat=len(S0)):
            initial_map = {S0[i]: int(initial_targets[i]) for i in range(len(S0))}
            for raw0_vals in product(outputs, repeat=len(tables0_keys)):
                O0 = {key: raw0_vals[idx] for idx, key in enumerate(tables0_keys)}
                if horizon == 1:
                    T0 = {key: 0 for key in tables0_keys}
                    candidate = {
                        "state_counts": [k0, 1],
                        "initial_map": dict(initial_map),
                        "transition_table": [T0],
                        "output_table": [O0],
                    }
                    evaluate(candidate)
                    continue
                for k1 in range(1, max_states + 1):
                    tables1_keys = [(u, a) for u in range(k1) for a in inputs]
                    for trans0_vals in product(range(k1), repeat=len(tables0_keys)):
                        T0 = {
                            key: int(trans0_vals[idx])
                            for idx, key in enumerate(tables0_keys)
                        }
                        for raw1_vals in product(outputs, repeat=len(tables1_keys)):
                            O1 = {
                                key: raw1_vals[idx]
                                for idx, key in enumerate(tables1_keys)
                            }
                            T1 = {(u, a): 0 for u in range(k1) for a in inputs}
                            candidate = {
                                "state_counts": [k0, k1, 1],
                                "initial_map": dict(initial_map),
                                "transition_table": [T0, T1],
                                "output_table": [O0, O1],
                            }
                            evaluate(candidate)
    if best is None:
        return {
            "mode": mode,
            "horizon": horizon,
            "max_states_searched": max_states,
            "candidates_checked": candidates_checked,
            "valid_candidates": 0,
            "best_profile": None,
            "persistent_bits": None,
            "replacement": None,
            "verification": None,
        }
    profile = best["profile"]
    candidate = best["candidate"]
    candidate["class_counts"] = profile
    candidate["persistent_bits"] = ceil_log2(max(profile))
    return {
        "mode": mode,
        "horizon": horizon,
        "max_states_searched": max_states,
        "candidates_checked": candidates_checked,
        "valid_candidates": valid_count,
        "best_profile": profile,
        "persistent_bits": ceil_log2(max(profile)),
        "replacement": candidate,
        "verification": best["verification"],
    }


# ---------------------------------------------------------------------------
# Small exhaustive validation scans
# ---------------------------------------------------------------------------


def _all_two_state_one_input_machines():
    states = (0, 1)
    inputs = ("a",)
    outputs = (0, 1)
    edges = [(s, a) for s in states for a in inputs]
    for trans_code in range(1 << len(edges)):
        transition = {edge: (trans_code >> i) & 1 for i, edge in enumerate(edges)}
        for out_code in range(1 << len(edges)):
            output = {edge: (out_code >> i) & 1 for i, edge in enumerate(edges)}
            for initial in ((0,), (1,), (0, 1)):
                yield MealyMachine(
                    name=f"T2_t{trans_code}_o{out_code}_i{initial}",
                    states=states,
                    inputs=inputs,
                    outputs=outputs,
                    transition=transition,
                    output=output,
                    initial=initial,
                )


def _canonical_partial_obs_maps():
    """Partial observation maps from B={0,1} to labels {0,1} U {DC}."""
    return (
        {"name": "id", "map": {0: 0, 1: 1}},
        {"name": "swap", "map": {0: 1, 1: 0}},
        {"name": "const0", "map": {0: 0, 1: 0}},
        {"name": "const1", "map": {0: 1, 1: 1}},
        {"name": "hide0", "map": {0: DC, 1: 1}},
        {"name": "hide1", "map": {0: 0, 1: DC}},
        {"name": "all_dc", "map": {0: DC, 1: DC}},
    )


def partial_observation_scan() -> dict[str, Any]:
    """Exhaustive inequality / equality scan on small open-loop machines.

    Family A: all 48 two-state, one-input, two-output Mealy machines (all
    nonempty initial sets), horizon 2, all 7x7 canonical observation schedules.
    Family B: all 768 two-state, two-input, two-output machines (all nonempty
    initial sets), horizon 1, all 7 observation maps.
    Family C: all 216 three-state, one-input, two-output machines (initial set
    all three states), horizon 2, all 7x7 observation schedules.
    Also checks total-observation schedules (injective maps only) for exact
    equality of literal quotient, compatibility messages and arbitrary
    replacement profiles.
    """
    maps = _canonical_partial_obs_maps()
    injective_names = {"id", "swap"}
    violations: list[dict[str, Any]] = []
    equality_failures: list[dict[str, Any]] = []
    equality_checks = 0
    total_checks = 0
    strict_counts = {"messages_lt_Carb": 0, "Carb_lt_literal": 0}

    def inspect(
        machine: MealyMachine,
        schedule: Sequence[Mapping[Hashable, Any]],
        horizon: int,
        obs_names: Sequence[str],
        per_family: dict[str, Any],
    ) -> None:
        nonlocal equality_checks, total_checks
        total_checks += 1
        per_family["checks"] += 1
        literal = backward_literal_profile(machine, schedule, horizon)
        one_way = one_way_profile(machine, schedule, horizon)
        arb = exact_arbitrary_replacement(machine, schedule, horizon)
        messages_max = one_way["max_messages"]
        min_max = arb["min_max"]
        literal_max = literal["max_classes"]
        if not (messages_max <= min_max <= literal_max):
            record = {
                "machine": machine.name,
                "obs": list(obs_names),
                "messages_max": messages_max,
                "min_max": min_max,
                "literal_max": literal_max,
            }
            violations.append(record)
            per_family["violation_count"] += 1
        if messages_max < min_max:
            strict_counts["messages_lt_Carb"] += 1
            per_family["strict_counts"]["messages_lt_Carb"] += 1
        if min_max < literal_max:
            strict_counts["Carb_lt_literal"] += 1
            per_family["strict_counts"]["Carb_lt_literal"] += 1
        if all(name in injective_names for name in obs_names):
            equality_checks += 1
            if not (
                one_way["max_messages"]
                == min_max
                == literal["max_classes"]
                and arb["best_profile"] == literal["class_counts"]
                and arb["verification"]["ok"]
            ):
                equality_failures.append(
                    {
                        "machine": machine.name,
                        "obs": list(obs_names),
                        "literal": literal["class_counts"],
                        "arb": arb["best_profile"],
                        "messages": [
                            x["compatibility_messages"] for x in one_way["per_layer"]
                        ],
                    }
                )

    def family_summary(name: str, description: str, machines, schedules, horizon: int):
        per_family = {
            "name": name,
            "description": description,
            "machine_count": len(machines),
            "checks": 0,
            "violation_count": 0,
            "strict_counts": {"messages_lt_Carb": 0, "Carb_lt_literal": 0},
        }
        for machine in machines:
            for mu_sequence in schedules:
                schedule = tuple(mu["map"] for mu in mu_sequence)
                obs_names = tuple(mu["name"] for mu in mu_sequence)
                inspect(machine, schedule, horizon, obs_names, per_family)
        return per_family

    family_a_machines = list(_all_two_state_one_input_machines())
    schedules_h2 = [(mu0, mu1) for mu0 in maps for mu1 in maps]
    family_a = family_summary(
        "family_a",
        "all 48 two-state one-input two-output machines (all nonempty initial sets), horizon 2, 7x7 observation schedules",
        family_a_machines,
        schedules_h2,
        2,
    )

    family_b_machines = []
    states = (0, 1)
    inputs = (0, 1)
    outputs = (0, 1)
    edges = [(s, a) for s in states for a in inputs]
    for trans_code in range(1 << len(edges)):
        transition = {edge: (trans_code >> i) & 1 for i, edge in enumerate(edges)}
        for out_code in range(1 << len(edges)):
            output = {edge: (out_code >> i) & 1 for i, edge in enumerate(edges)}
            for initial in ((0,), (1,), (0, 1)):
                family_b_machines.append(
                    MealyMachine(
                        name=f"T2b_t{trans_code}_o{out_code}_i{initial}",
                        states=states,
                        inputs=inputs,
                        outputs=outputs,
                        transition=transition,
                        output=output,
                        initial=initial,
                    )
                )
    schedules_h1 = [(mu,) for mu in maps]
    family_b = family_summary(
        "family_b",
        "all 768 two-state two-input two-output machines, horizon 1, 7 observation maps",
        family_b_machines,
        schedules_h1,
        1,
    )

    family_c_machines = []
    states3 = (0, 1, 2)
    for trans_digits in product(range(3), repeat=3):
        transition = {(s, "a"): trans_digits[s] for s in states3}
        for out_code in range(1 << 3):
            output = {(s, "a"): (out_code >> s) & 1 for s in states3}
            family_c_machines.append(
                MealyMachine(
                    name=f"T3_t{trans_digits}_o{out_code}",
                    states=states3,
                    inputs=("a",),
                    outputs=(0, 1),
                    transition=transition,
                    output=output,
                    initial=states3,
                )
            )
    family_c = family_summary(
        "family_c",
        "all 216 three-state one-input two-output machines (initial set all three states), horizon 2, 7x7 observation schedules",
        family_c_machines,
        schedules_h2,
        2,
    )

    families = [family_a, family_b, family_c]
    return {
        "families": families,
        "total_checks": total_checks,
        "strict_witness_counts": strict_counts,
        "total_observation_equality_checks": equality_checks,
        "total_observation_equality_failures": equality_failures[:10],
        "total_observation_equality_failure_count": len(equality_failures),
        "all_inequalities_hold": len(violations) == 0,
        "all_total_observation_equalities_hold": len(equality_failures) == 0,
        "violations_sample": violations[:10],
    }


def feedback_full_observation_equivalence_scan(max_states: int = 2) -> dict[str, Any]:
    """Check coupled == prescribed validity for all small replacements.

    16 two-state one-input two-output regions (initial set all states) x 16
    two-state environments (object update tables, initial set all states),
    horizon 2, identity observation; every replacement with nominal state
    counts <= max_states per nonterminal layer is tested in both modes.
    """
    regions = []
    states = (0, 1)
    inputs = ("a",)
    outputs = (0, 1)
    edges = [(s, a) for s in states for a in inputs]
    for trans_code in range(1 << len(edges)):
        transition = {edge: (trans_code >> i) & 1 for i, edge in enumerate(edges)}
        for out_code in range(1 << len(edges)):
            output = {edge: (out_code >> i) & 1 for i, edge in enumerate(edges)}
            regions.append(
                MealyMachine(
                    name=f"R2_t{trans_code}_o{out_code}",
                    states=states,
                    inputs=inputs,
                    outputs=outputs,
                    transition=transition,
                    output=output,
                    initial=(0, 1),
                )
            )
    environments = []
    for updates in product(states, repeat=4):
        update = {(q, b): updates[2 * q + b] for q in states for b in outputs}
        environments.append(
            FeedbackEnvironment(
                name=f"E2_{updates}",
                states=states,
                emit={0: "a", 1: "a"},
                update=update,
                initial=(0, 1),
            )
        )

    mismatches = []
    replacements_checked = 0
    pairs_checked = 0
    for region in regions:
        schedule = full_observation_schedule(region, 2)
        for env in environments:
            pairs_checked += 1
            # Compare the validity boolean of every nominal replacement k0,k1<=max.
            # Import-free direct enumeration mirrors search_feedback_replacement.
            for k0 in range(1, max_states + 1):
                keys0 = [(u, a) for u in range(k0) for a in inputs]
                for initial_targets in product(range(k0), repeat=len(region.initial)):
                    initial_map = {
                        region.initial[i]: int(initial_targets[i])
                        for i in range(len(region.initial))
                    }
                    for raw0 in product(outputs, repeat=len(keys0)):
                        O0 = {key: raw0[idx] for idx, key in enumerate(keys0)}
                        for k1 in range(1, max_states + 1):
                            keys1 = [(u, a) for u in range(k1) for a in inputs]
                            for trans0 in product(range(k1), repeat=len(keys0)):
                                T0 = {key: trans0[idx] for idx, key in enumerate(keys0)}
                                for raw1 in product(outputs, repeat=len(keys1)):
                                    O1 = {key: raw1[idx] for idx, key in enumerate(keys1)}
                                    T1 = {(u, a): 0 for u in range(k1) for a in inputs}
                                    candidate = {
                                        "state_counts": [k0, k1, 1],
                                        "initial_map": dict(initial_map),
                                        "transition_table": [T0, T1],
                                        "output_table": [O0, O1],
                                    }
                                    replacements_checked += 1
                                    coupled_ok = verify_feedback_replacement(
                                        region, env, schedule, 2, candidate, "coupled"
                                    )["ok"]
                                    prescribed_ok = verify_feedback_replacement(
                                        region, env, schedule, 2, candidate, "prescribed"
                                    )["ok"]
                                    if coupled_ok != prescribed_ok:
                                        mismatches.append(
                                            {
                                                "region": region.name,
                                                "env": env.name,
                                                "candidate": candidate,
                                                "coupled_ok": coupled_ok,
                                                "prescribed_ok": prescribed_ok,
                                            }
                                        )
                                        if len(mismatches) >= 5:
                                            break
                                if len(mismatches) >= 5:
                                    break
                            if len(mismatches) >= 5:
                                break
                        if len(mismatches) >= 5:
                            break
                    if len(mismatches) >= 5:
                        break
                if len(mismatches) >= 5:
                    break
            if len(mismatches) >= 5:
                break
        if len(mismatches) >= 5:
            break

    return {
        "description": (
            "16 two-state one-input two-output regions x 16 two-state environments, "
            "horizon 2, identity observation, all replacements with nominal "
            f"k0,k1 <= {max_states} tested in coupled and prescribed modes"
        ),
        "region_count": len(regions),
        "environment_count": len(environments),
        "region_environment_pairs_checked": pairs_checked,
        "replacements_checked": replacements_checked,
        "mismatch_count": len(mismatches),
        "mismatches": mismatches[:5],
        "all_equal": len(mismatches) == 0,
    }
