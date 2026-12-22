"""Exact finite core for clock-free partial-observation/feedback realization.

Round 8 lane C1.  All objects are finite deterministic tables, rational
numbers, or finite nested tuples.  There is no floating point, sampling,
randomness, wall-clock dependence, or asymptotic extrapolation.

Model summary (definitions and proofs in notes.md):

* ``MealyRegion`` is a time-invariant, clock-free finite interaction region:
  a total deterministic Mealy transducer with raw input/output alphabets,
  finite state set, and declared nonempty initial set.  Its interaction with a
  controller is an atomic event ``(u, a, b)``; no layer/time index appears.
* ``Controller`` is a finite delayed or algebraic feedback controller.  It
  reads raw output through ``read_map`` (identity for raw reading, or a
  coarsened map for observation-restricted reading), chooses feedback action
  ``action(q, u, view(b))`` and updates its state by
  ``update(q, u, view(b))``.
* ``Context`` adds an external observation map ``observation: B -> O or
  HIDDEN``.  A closed-loop step at ``(s, q)`` under external input ``u`` has
  solution set of action/output pairs ``(a, b)`` satisfying both
  ``b = lambda(s, a)`` and ``a = gamma(q, u, read(b))``.  The closed loop is
  deterministic exactly on pairs where every solution set is a singleton.
* Profiles cover exact finite horizon, exact stationary, full distributional
  laws, and declared asymptotic functionals.  Cost is a vector, never a
  scalar.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from typing import Any, Dict, FrozenSet, Hashable, Iterable, Mapping, Sequence, Tuple

HIDDEN = "__HIDDEN__"


def ceil_log2(n: int) -> int:
    """Smallest b >= 0 with 2**b >= n (n >= 1)."""
    if n < 1:
        raise ValueError("ceil_log2 expects a positive count")
    return 0 if n == 1 else (n - 1).bit_length()


def canonical_symbol(value: Any) -> tuple[str, str]:
    """Total, comparable, deterministic encoding of an interface symbol."""
    return (type(value).__name__, str(value))


# ---------------------------------------------------------------------------
# Regions
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class MealyRegion:
    """Finite time-invariant total deterministic Mealy region."""

    name: str
    states: tuple[Hashable, ...]
    initial: tuple[Hashable, ...]
    inputs: tuple[Hashable, ...]
    outputs: tuple[Hashable, ...]
    transition: Mapping[tuple[Hashable, Hashable], Hashable]
    output: Mapping[tuple[Hashable, Hashable], Hashable]


def validate_region(region: MealyRegion) -> None:
    if not region.states:
        raise ValueError(f"{region.name}: states must be nonempty")
    if not region.initial:
        raise ValueError(f"{region.name}: initial states must be nonempty")
    if not region.inputs:
        raise ValueError(f"{region.name}: inputs must be nonempty")
    if not region.outputs:
        raise ValueError(f"{region.name}: outputs must be nonempty")
    states, inputs, outputs = set(region.states), set(region.inputs), set(region.outputs)
    if len(states) != len(region.states):
        raise ValueError(f"{region.name}: duplicate states")
    if len(inputs) != len(region.inputs):
        raise ValueError(f"{region.name}: duplicate inputs")
    if len(outputs) != len(region.outputs):
        raise ValueError(f"{region.name}: duplicate outputs")
    if not set(region.initial) <= states:
        raise ValueError(f"{region.name}: initial states must lie in states")
    for s in region.states:
        for a in region.inputs:
            key = (s, a)
            if key not in region.transition or key not in region.output:
                raise ValueError(f"{region.name}: missing table row {key!r}")
            if region.transition[key] not in states:
                raise ValueError(f"{region.name}: transition leaves state set")
            if region.output[key] not in outputs:
                raise ValueError(f"{region.name}: output leaves alphabet")


def region_step(region: MealyRegion, state: Hashable, symbol: Hashable) -> tuple[Hashable, Hashable]:
    return region.transition[(state, symbol)], region.output[(state, symbol)]


# ---------------------------------------------------------------------------
# Controllers, contexts, feedback solution sets
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Controller:
    """Finite feedback controller/environment over external inputs ``U``.

    ``read_map`` maps raw region outputs ``B`` to the values visible to this
    controller.  ``action`` and ``update`` are keyed by ``(q, u, view)``.
    """

    name: str
    states: tuple[Hashable, ...]
    initial: tuple[Hashable, ...]
    external_inputs: tuple[Hashable, ...]
    read_map: Mapping[Hashable, Hashable]
    action: Mapping[tuple[Hashable, Hashable, Hashable], Hashable]
    update: Mapping[tuple[Hashable, Hashable, Hashable], Hashable]


@dataclass(frozen=True)
class Context:
    """Controller plus the declared external observation map on raw outputs."""

    name: str
    controller: Controller
    observation: Mapping[Hashable, Hashable]


def validate_context(region: MealyRegion, ctx: Context) -> None:
    validate_region(region)
    ctrl = ctx.controller
    if not ctrl.states or not ctrl.initial or not ctrl.external_inputs:
        raise ValueError(f"{ctrl.name}: states, initial and external_inputs must be nonempty")
    states = set(ctrl.states)
    ext = set(ctrl.external_inputs)
    if len(states) != len(ctrl.states):
        raise ValueError(f"{ctrl.name}: duplicate states")
    if len(ext) != len(ctrl.external_inputs):
        raise ValueError(f"{ctrl.name}: duplicate external inputs")
    if not set(ctrl.initial) <= states:
        raise ValueError(f"{ctrl.name}: initial states must lie in states")
    if set(ctx.observation.keys()) != set(region.outputs):
        raise ValueError(f"{ctx.name}: observation must be defined on exactly region.outputs")
    if set(ctrl.read_map.keys()) != set(region.outputs):
        raise ValueError(f"{ctrl.name}: read_map must be defined on exactly region.outputs")
    for s in ctrl.states:
        for u in ctrl.external_inputs:
            for b in region.outputs:
                v = ctrl.read_map[b]
                key = (s, u, v)
                if key not in ctrl.action or key not in ctrl.update:
                    raise ValueError(f"{ctrl.name}: missing action/update row {key!r}")
                if ctrl.action[key] not in set(region.inputs):
                    raise ValueError(f"{ctrl.name}: feedback action outside region inputs")
                if ctrl.update[key] not in states:
                    raise ValueError(f"{ctrl.name}: controller update leaves state set")


def solution_set(
    region: MealyRegion,
    ctx: Context,
    s: Hashable,
    q: Hashable,
    u: Hashable,
) -> tuple[tuple[Hashable, Hashable], ...]:
    """All action/raw-output pairs ``(a, b)`` solving the feedback equations.

    ``b = lambda(s, a)`` and ``a = gamma(q, u, read(b))``.  Enumerating over
    ``a`` is complete because ``b`` is a function of ``(s, a)`` in a Mealy
    region.
    """
    ctrl = ctx.controller
    solutions: list[tuple[Hashable, Hashable]] = []
    for a in region.inputs:
        b = region.output[(s, a)]
        v = ctrl.read_map[b]
        if ctrl.action[(q, u, v)] == a:
            solutions.append((a, b))
    return tuple(solutions)


def solution_count_histogram(region: MealyRegion, ctx: Context) -> dict[int, int]:
    """Exact distribution of solution-set sizes over all ``S x Q x U``."""
    validate_context(region, ctx)
    histogram: dict[int, int] = {}
    for s in region.states:
        for q in ctx.controller.states:
            for u in ctx.controller.external_inputs:
                n = len(solution_set(region, ctx, s, q, u))
                histogram[n] = histogram.get(n, 0) + 1
    return dict(sorted(histogram.items()))


def is_strictly_causal(region: MealyRegion, controller: Controller) -> bool:
    """True iff action ignores the controller's output view for every q,u."""
    views = sorted({controller.read_map[b] for b in region.outputs}, key=repr)
    for q in controller.states:
        for u in controller.external_inputs:
            if len({controller.action[(q, u, v)] for v in views}) > 1:
                return False
    return True


def is_observation_respecting(region: MealyRegion, ctx: Context) -> bool:
    """True iff action/update are constant on ``observation``-equivalence classes.

    This is the exact condition used by the feedback-congruence theorem: a
    controller may read raw outputs iff every raw distinction it uses is also
    present in the declared external observation.  When ``observation`` is
    injective on ``B`` (full observation) every controller respects it.
    """
    ctrl = ctx.controller
    outputs = tuple(region.outputs)
    for i, b1 in enumerate(outputs):
        for b2 in outputs[i + 1 :]:
            if ctx.observation[b1] != ctx.observation[b2]:
                continue
            v1 = ctrl.read_map[b1]
            v2 = ctrl.read_map[b2]
            for q in ctrl.states:
                for u in ctrl.external_inputs:
                    k1 = (q, u, v1)
                    k2 = (q, u, v2)
                    if ctrl.action[k1] != ctrl.action[k2]:
                        return False
                    if ctrl.update[k1] != ctrl.update[k2]:
                        return False
    return True


def feedback_well_defined_globally(region: MealyRegion, ctx: Context) -> bool:
    """True iff every ``(s, q, u)`` has exactly one feedback solution."""
    validate_context(region, ctx)
    return all(
        len(solution_set(region, ctx, s, q, u)) == 1
        for s in region.states
        for q in ctx.controller.states
        for u in ctx.controller.external_inputs
    )


# ---------------------------------------------------------------------------
# Reachability, closed-loop determinism, initial states
# ---------------------------------------------------------------------------

def initial_pairs(region: MealyRegion, ctx: Context) -> tuple[tuple[Hashable, Hashable], ...]:
    return tuple(
        (s0, q0) for s0 in region.initial for q0 in ctx.controller.initial
    )


def reachable_report(
    region: MealyRegion,
    ctx: Context,
    horizon: int | None = None,
) -> dict[str, Any]:
    """BFS of product states reachable through unique-solution steps.

    If a visited pair has a non-singleton solution set for some external
    input, that obstruction is recorded and that transition is not followed.
    ``well_defined_on_reachable`` is true iff no visited pair has any
    obstruction for any external input.  With ``horizon`` finite, only layers
    ``0..horizon`` are explored; otherwise the BFS is exhaustive.
    """
    validate_context(region, ctx)
    ctrl = ctx.controller
    starts = initial_pairs(region, ctx)
    obstructions: list[dict[str, Any]] = []
    used_input_rows: set[tuple[Hashable, Hashable]] = set()
    if horizon is None:
        start_tuple = tuple(dict.fromkeys(starts))
        seen = set(start_tuple)
        controller_seen = {q for _s, q in start_tuple}
        queue = deque(start_tuple)
        while queue:
            s, q = queue.popleft()
            for u in ctrl.external_inputs:
                sols = solution_set(region, ctx, s, q, u)
                if len(sols) != 1:
                    obstructions.append(
                        {
                            "state": (s, q),
                            "external_input": u,
                            "solution_count": len(sols),
                            "depth": None,
                        }
                    )
                    continue
                a, b = sols[0]
                s_next = region.transition[(s, a)]
                q_next = ctrl.update[(q, u, ctrl.read_map[b])]
                used_input_rows.add((s, a))
                controller_seen.add(q_next)
                pair = (s_next, q_next)
                if pair not in seen:
                    seen.add(pair)
                    queue.append(pair)
        layers = [tuple(seen)]
    else:
        layers = [tuple(dict.fromkeys(starts))]
        controller_seen = {q for _s, q in layers[0]}
        for depth in range(horizon):
            next_states: list[tuple[Hashable, Hashable]] = []
            for s, q in layers[depth]:
                for u in ctrl.external_inputs:
                    sols = solution_set(region, ctx, s, q, u)
                    if len(sols) != 1:
                        obstructions.append(
                            {
                                "state": (s, q),
                                "external_input": u,
                                "solution_count": len(sols),
                                "depth": depth,
                            }
                        )
                        continue
                    a, b = sols[0]
                    s_next = region.transition[(s, a)]
                    q_next = ctrl.update[(q, u, ctrl.read_map[b])]
                    used_input_rows.add((s, a))
                    controller_seen.add(q_next)
                    next_states.append((s_next, q_next))
            layers.append(tuple(dict.fromkeys(next_states)))
    all_pairs = [pair for layer in layers for pair in layer]
    region_states = set(s for s, _q in all_pairs)
    return {
        "layers": tuple(layers),
        "reachable_pairs": tuple(dict.fromkeys(all_pairs)),
        "reachable_region_states": frozenset(region_states),
        "reachable_controller_states": frozenset(controller_seen),
        "obstructions": tuple(obstructions),
        "well_defined_on_reachable": len(obstructions) == 0,
        "used_input_rows": frozenset(used_input_rows),
    }


def observed_trace_for_word(
    region: MealyRegion,
    ctx: Context,
    s0: Hashable,
    q0: Hashable,
    word: Sequence[Hashable],
) -> tuple[str, tuple[Hashable, ...]]:
    """Closed-loop observed trace for one external word (deterministic path)."""
    ctrl = ctx.controller
    s, q = s0, q0
    observed: list[Hashable] = []
    for u in word:
        sols = solution_set(region, ctx, s, q, u)
        if not sols:
            return "blocked", tuple(observed)
        if len(sols) > 1:
            return "nondeterministic", tuple(observed)
        a, b = sols[0]
        observed.append(ctx.observation[b])
        s = region.transition[(s, a)]
        q = ctrl.update[(q, u, ctrl.read_map[b])]
    return "ok", tuple(observed)


# ---------------------------------------------------------------------------
# Response profiles: exact finite horizon and exact stationary
# ---------------------------------------------------------------------------

def _encode_tree_key(value: Any) -> Any:
    if isinstance(value, tuple):
        return tuple(_encode_tree_key(v) for v in value)
    return canonical_symbol(value)


def finite_horizon_root_key(
    region: MealyRegion,
    ctx: Context,
    s: Hashable,
    q: Hashable,
    depth: int,
    memo: dict[tuple[Hashable, Hashable, int], Any] | None = None,
) -> Any:
    """Exact set-valued observed response tree of depth ``depth``.

    Each node is a tuple with one entry per external input in declared order.
    For each input, the entry is the sorted set of ``(observed symbol,
    successor tree)`` pairs over all feedback solutions; an empty solution set
    yields the distinguished ``("blocked",)`` entry.
    """
    if depth < 0:
        raise ValueError("depth must be nonnegative")
    if memo is None:
        memo = {}
    key = (s, q, depth)
    if key in memo:
        return memo[key]
    if depth == 0:
        result: Any = ("leaf",)
        memo[key] = result
        return result
    ctrl = ctx.controller
    node = []
    for u in ctrl.external_inputs:
        sols = solution_set(region, ctx, s, q, u)
        if not sols:
            node.append((("blocked",),))
            continue
        outcomes = []
        for a, b in sols:
            s_next = region.transition[(s, a)]
            q_next = ctrl.update[(q, u, ctrl.read_map[b])]
            child = finite_horizon_root_key(region, ctx, s_next, q_next, depth - 1, memo)
            outcomes.append(
                (
                    canonical_symbol(ctx.observation[b]),
                    child,
                )
            )
        unique = tuple(dict.fromkeys(outcomes))
        node.append(tuple(sorted(unique, key=repr)))
    result = tuple(node)
    memo[key] = result
    return result


def _partition_refine_mealy(
    outputs_by_input: Mapping[tuple[int, int], Any],
    transitions: Mapping[tuple[int, int], int],
    num_states: int,
    num_inputs: int,
) -> list[int]:
    """Stable Mealy bisimulation partition as canonical integer colors."""
    colors = [0] * num_states
    initial_signatures = [
        tuple(canonical_symbol(outputs_by_input[(i, k)]) for k in range(num_inputs))
        for i in range(num_states)
    ]
    # Canonicalize initial signatures into color ids.
    unique_init = sorted(set(initial_signatures), key=repr)
    color_of_sig = {sig: idx for idx, sig in enumerate(unique_init)}
    colors = [color_of_sig[sig] for sig in initial_signatures]
    while True:
        signatures = [
            (
                initial_signatures[i],
                tuple(colors[transitions[(i, k)]] for k in range(num_inputs)),
            )
            for i in range(num_states)
        ]
        unique_sigs = sorted(set(signatures), key=repr)
        sig_to_color = {sig: idx for idx, sig in enumerate(unique_sigs)}
        new_colors = [sig_to_color[sig] for sig in signatures]
        # The refinement is monotone; an unchanged class count means the
        # partition is stable (only color labels might have been renamed).
        if len(unique_sigs) == len(set(colors)):
            return new_colors
        colors = new_colors


def canonical_rooted_mealy_key(
    num_states: int,
    root: int,
    num_inputs: int,
    observed_output: Mapping[tuple[int, int], Any],
    next_state: Mapping[tuple[int, int], int],
) -> Any:
    """Canonical rooted deterministic Mealy behavior key (exact bisimulation).

    Colors are minimized, then canonicalized by deterministic root-first BFS
    over inputs in declared order.  Equal keys iff rooted infinite observed
    behavior is equal.
    """
    colors = _partition_refine_mealy(observed_output, next_state, num_states, num_inputs)
    root_color = colors[root]
    # Representative transition/output per color class (well-defined by refinement).
    representative: dict[int, int] = {}
    for i, c in enumerate(colors):
        representative.setdefault(c, i)
    # Canonical BFS relabeling from root.
    relabel: dict[int, int] = {root_color: 0}
    order = [root_color]
    edges = []
    idx = 0
    while idx < len(order):
        c = order[idx]
        rep = representative[c]
        for k in range(num_inputs):
            out = canonical_symbol(observed_output[(rep, k)])
            tgt_color = colors[next_state[(rep, k)]]
            if tgt_color not in relabel:
                relabel[tgt_color] = len(order)
                order.append(tgt_color)
            edges.append((idx, k, out, relabel[tgt_color]))
        idx += 1
    return (len(order), tuple(edges))


def stationary_root_key(
    region: MealyRegion,
    ctx: Context,
    s0: Hashable,
    q0: Hashable,
) -> Any:
    """Exact infinite-horizon observed closed-loop behavior key.

    Requires every pair reachable from ``(s0, q0)`` through unique-solution
    steps to have a unique solution for every external input.  Otherwise
    returns a distinguished marker; ill-defined feedback has no deterministic
    stationary behavior and is handled by set-valued profiles separately.
    """
    ctrl = ctx.controller
    pairs: list[tuple[Hashable, Hashable]] = [(s0, q0)]
    index = {(s0, q0): 0}
    queue = deque([(s0, q0)])
    outputs: dict[tuple[int, int], Any] = {}
    transitions: dict[tuple[int, int], int] = {}
    while queue:
        s, q = queue.popleft()
        i = index[(s, q)]
        for k, u in enumerate(ctrl.external_inputs):
            sols = solution_set(region, ctx, s, q, u)
            if len(sols) != 1:
                return ("undefined_feedback", len(sols), canonical_symbol(s), canonical_symbol(q))
            a, b = sols[0]
            s_next = region.transition[(s, a)]
            q_next = ctrl.update[(q, u, ctrl.read_map[b])]
            outputs[(i, k)] = ctx.observation[b]
            pair = (s_next, q_next)
            if pair not in index:
                index[pair] = len(pairs)
                pairs.append(pair)
                queue.append(pair)
            transitions[(i, k)] = index[pair]
    return canonical_rooted_mealy_key(
        len(pairs), 0, len(ctrl.external_inputs), outputs, transitions
    )


def profile_key(region: MealyRegion, ctx: Context, horizon: int | None) -> Any:
    """Unindexed context response profile.

    For each declared region initial state ``s0``, form the vector of rooted
    keys over controller initial states ``q0``.  The profile is the set of
    these vectors, encoded as a sorted tuple; duplicates are collapsed.
    """
    validate_context(region, ctx)
    ctrl = ctx.controller
    vectors = []
    for s0 in region.initial:
        vector = []
        for q0 in ctrl.initial:
            if horizon is None:
                k = stationary_root_key(region, ctx, s0, q0)
            else:
                k = finite_horizon_root_key(region, ctx, s0, q0, horizon)
            vector.append(k)
        vectors.append(tuple(vector))
    unique = sorted(set(vectors), key=repr)
    return tuple(unique)


# ---------------------------------------------------------------------------
# Cost vector and accounting
# ---------------------------------------------------------------------------

def region_cost(
    region: MealyRegion,
    ctx: Context,
    horizon: int | None = None,
) -> dict[str, Any]:
    """Exact cost vector for a region realized in context ``ctx``.

    Units are declared separately:
      * ``reachable_states`` / ``persistent_bits``: distinct region states
        reached in the closed loop through unique-solution steps;
      * ``program_entries``: ``reachable_states * |A|`` Mealy table rows;
      * ``used_transition_entries``: distinct ``(s, a)`` rows actually taken;
      * controller states/bits/table rows and observation/read-map rows are
        charged separately as context/interface costs.
    """
    report = reachable_report(region, ctx, horizon)
    n_states = len(report["reachable_region_states"])
    ctrl = ctx.controller
    n_controller = len(report["reachable_controller_states"])
    read_values = len({ctrl.read_map[b] for b in region.outputs})
    return {
        "mode": "stationary" if horizon is None else f"horizon_{horizon}",
        "well_defined_on_reachable": report["well_defined_on_reachable"],
        "obstruction_count": len(report["obstructions"]),
        "reachable_states": n_states,
        "persistent_bits": ceil_log2(n_states),
        "program_entries": n_states * len(region.inputs),
        "used_transition_entries": len(report["used_input_rows"]),
        "declared_states": len(region.states),
        "declared_program_entries": len(region.states) * len(region.inputs),
        "initial_entries": len(region.initial),
        "controller_reachable_states": n_controller,
        "controller_persistent_bits": ceil_log2(n_controller),
        "controller_table_entries": n_controller
        * len(ctrl.external_inputs)
        * read_values,
        "controller_declared_states": len(ctrl.states),
        "controller_declared_table_entries": len(ctrl.states)
        * len(ctrl.external_inputs)
        * read_values,
        "observation_map_entries": len(ctx.observation),
        "read_map_entries": len(ctrl.read_map),
        "read_values": read_values,
        "hidden_outputs": sum(1 for b in region.outputs if ctx.observation[b] == HIDDEN),
        "interface_events": len(region.inputs)
        + len(region.outputs)
        + len(ctrl.external_inputs),
    }


def vector_le(a: Mapping[str, Any], b: Mapping[str, Any], keys: Sequence[str]) -> bool:
    return all(a[k] <= b[k] for k in keys)


# ---------------------------------------------------------------------------
# Distributional and asymptotic functionals
# ---------------------------------------------------------------------------

def iid_words(inputs: Sequence[Hashable], length: int, weights: Mapping[Hashable, Fraction]):
    """Yield ``(word, probability)`` for all input words of exact length."""
    for word in product(inputs, repeat=length):
        prob = Fraction(1)
        for u in word:
            prob *= weights[u]
        yield word, prob


def output_word_law(
    region: MealyRegion,
    ctx: Context,
    s0: Hashable,
    q0: Hashable,
    length: int,
    weights: Mapping[Hashable, Fraction],
    joint_with_input: bool = False,
) -> dict[Any, Fraction]:
    """Exact observed output-word law (or joint input/output law) of length ``length``."""
    ctrl = ctx.controller
    if set(weights.keys()) != set(ctrl.external_inputs):
        raise ValueError("weights must be defined on exactly external inputs")
    if sum(weights.values()) != 1:
        raise ValueError("weights must sum to 1")
    law: dict[Any, Fraction] = {}
    for word, prob in iid_words(ctrl.external_inputs, length, weights):
        status, observed = observed_trace_for_word(region, ctx, s0, q0, word)
        if status != "ok":
            raise ValueError("distributional law requires deterministic feedback path")
        key: Any = (word, observed) if joint_with_input else observed
        law[key] = law.get(key, Fraction(0)) + prob
    return law


def total_variation(law_a: Mapping[Any, Fraction], law_b: Mapping[Any, Fraction]) -> Fraction:
    keys = set(law_a) | set(law_b)
    return sum((abs(law_a.get(k, Fraction(0)) - law_b.get(k, Fraction(0))) for k in keys), Fraction(0)) / 2


def periodic_trace_report(
    region: MealyRegion,
    ctx: Context,
    s0: Hashable,
    q0: Hashable,
    input_period: Sequence[Hashable],
) -> dict[str, Any]:
    """Exact eventual cycle report for repeated periodic external input.

    Returns the finite prefix, the cycle's observed outputs, the eventual
    constant symbol (or None), and exact long-run observed frequencies.
    """
    if not input_period:
        raise ValueError("input_period must be nonempty")
    ctrl = ctx.controller
    seen: dict[tuple[Hashable, Hashable, int], int] = {}
    outputs: list[Hashable] = []
    s, q = s0, q0
    phase = 0
    t = 0
    while (s, q, phase) not in seen:
        seen[(s, q, phase)] = t
        u = input_period[phase]
        sols = solution_set(region, ctx, s, q, u)
        if len(sols) != 1:
            raise ValueError("periodic trace requires a unique deterministic solution")
        a, b = sols[0]
        outputs.append(ctx.observation[b])
        s = region.transition[(s, a)]
        q = ctrl.update[(q, u, ctrl.read_map[b])]
        phase = (phase + 1) % len(input_period)
        t += 1
    start = seen[(s, q, phase)]
    prefix = tuple(outputs[:start])
    cycle = tuple(outputs[start:])
    freq: dict[Hashable, Fraction] = {}
    for sym in cycle:
        freq[sym] = freq.get(sym, Fraction(0)) + Fraction(1, len(cycle))
    eventual_constant = cycle[0] if len(set(cycle)) == 1 else None
    return {
        "prefix": prefix,
        "cycle": cycle,
        "eventual_constant": eventual_constant,
        "frequencies": dict(freq),
    }


# ---------------------------------------------------------------------------
# Source quotients
# ---------------------------------------------------------------------------

def full_interface_congruence(region: MealyRegion) -> dict[str, Any]:
    """Exact full raw-interface Mealy congruence partition on all states."""
    validate_region(region)
    n = len(region.states)
    idx = {s: i for i, s in enumerate(region.states)}
    a_idx = {a: k for k, a in enumerate(region.inputs)}
    outputs = {
        (i, k): region.output[(s, a)]
        for i, s in enumerate(region.states)
        for k, a in enumerate(region.inputs)
    }
    transitions = {
        (i, k): idx[region.transition[(s, a)]]
        for i, s in enumerate(region.states)
        for k, a in enumerate(region.inputs)
    }
    colors = _partition_refine_mealy(outputs, transitions, n, len(region.inputs))
    return {
        "class_of": {s: colors[i] for i, s in enumerate(region.states)},
        "num_classes": len(set(colors)),
        "raw_state_index": idx,
        "input_index": a_idx,
    }


def full_interface_quotient(region: MealyRegion) -> MealyRegion:
    """Minimal full-interface quotient machine of ``region``."""
    info = full_interface_congruence(region)
    class_of = info["class_of"]
    classes = sorted(set(class_of.values()))
    representative = {}
    for s in region.states:
        representative.setdefault(class_of[s], s)
    transition = {}
    output = {}
    for c in classes:
        rep = representative[c]
        for a in region.inputs:
            b = region.output[(rep, a)]
            nxt = class_of[region.transition[(rep, a)]]
            # Verify congruence well-definedness explicitly.
            for s in region.states:
                if class_of[s] == c:
                    if region.output[(s, a)] != b or class_of[region.transition[(s, a)]] != nxt:
                        raise AssertionError("invalid Mealy congruence partition")
            output[(c, a)] = b
            transition[(c, a)] = nxt
    initial = tuple(dict.fromkeys(class_of[s] for s in region.initial))
    return MealyRegion(
        name=f"{region.name}_full_quotient",
        states=tuple(classes),
        initial=initial,
        inputs=region.inputs,
        outputs=region.outputs,
        transition=transition,
        output=output,
    )


def quotient_cost_vector(
    region: MealyRegion,
    ctx: Context,
    horizon: int | None = None,
) -> dict[str, Any]:
    quotient = full_interface_quotient(region)
    cost = region_cost(quotient, ctx, horizon)
    cost["quotient_total_classes"] = len(quotient.states)
    return cost


# ---------------------------------------------------------------------------
# Enumeration and brute-force replacement search (bounded domains only)
# ---------------------------------------------------------------------------

def enumerate_singleton_initial_regions(
    name_prefix: str,
    num_states: int,
    inputs: Sequence[Hashable],
    outputs: Sequence[Hashable],
    initial_states: Iterable[Hashable] | None = None,
) -> list[MealyRegion]:
    """All total Mealy regions with states ``0..num_states-1`` and singleton initial."""
    states = tuple(range(num_states))
    inputs = tuple(inputs)
    outputs = tuple(outputs)
    initial_choices = tuple(initial_states) if initial_states is not None else states
    rows = [(s, a) for s in states for a in inputs]
    transitions_all = list(product(states, repeat=len(rows)))
    outputs_all = list(product(outputs, repeat=len(rows)))
    regions: list[MealyRegion] = []
    counter = 0
    for init in initial_choices:
        for trans_vals in transitions_all:
            transition = {row: val for row, val in zip(rows, trans_vals)}
            for out_vals in outputs_all:
                output = {row: val for row, val in zip(rows, out_vals)}
                regions.append(
                    MealyRegion(
                        name=f"{name_prefix}_{counter}",
                        states=states,
                        initial=(init,),
                        inputs=inputs,
                        outputs=outputs,
                        transition=transition,
                        output=output,
                    )
                )
                counter += 1
    return regions


def enumerate_small_regions(
    inputs: Sequence[Hashable],
    outputs: Sequence[Hashable],
    max_states: int = 2,
) -> list[MealyRegion]:
    """Sorted catalogue of all singleton-initial regions with 1..max_states states."""
    catalogue: list[MealyRegion] = []
    for n in range(1, max_states + 1):
        catalogue.extend(
            enumerate_singleton_initial_regions(
                f"r{n}", n, inputs, outputs
            )
        )
    return catalogue


def candidate_min_cost(
    source: MealyRegion,
    ctx: Context,
    horizon: int | None,
    candidates: Sequence[MealyRegion],
) -> dict[str, Any]:
    """Brute-force minimal replacement cost among ``candidates`` matching profile.

    Validity is the exact equality of context profiles (unindexed vector
    profile).  For singleton-initial candidates and source, one candidate
    initial state realizes the source vector; cost counts region states
    reachable in the closed loop from that initial state.
    """
    source_profile = profile_key(source, ctx, horizon)
    valid_indices = [
        i
        for i, cand in enumerate(candidates)
        if profile_key(cand, ctx, horizon) == source_profile
    ]
    costs = []
    for i in valid_indices:
        c = region_cost(candidates[i], ctx, horizon)
        if c["well_defined_on_reachable"]:
            costs.append((c["reachable_states"], c["persistent_bits"], i))
    if not costs:
        raise ValueError("no valid candidate found (source should be included)")
    best = min(costs)
    return {
        "min_states": best[0],
        "min_bits": best[1],
        "best_candidate_index": best[2],
        "valid_candidate_count": len(valid_indices),
        "well_defined_valid_cost_count": len(costs),
    }
