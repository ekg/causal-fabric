"""Exact approximate contextual minimization: definitions and small computations.

Lane 3, Round 5B.  Everything is finite and exact: tables, integers, and
``fractions.Fraction`` probabilities.  Floating point is never used.

Model (declared scope)
----------------------
* Region ``R`` is a finite deterministic Mealy machine ``MealyMachine`` imported
  from ``experiments.contextual_theory.model`` (states, interface inputs ``X``,
  interface outputs ``Y``, transition ``delta``, output ``lambda``, declared
  nonempty initial set ``S0``).
* Environment ``E`` is a finite deterministic transducer in the same imported
  format: states ``Q``, external inputs ``U``, external observations ``O``,
  interface inputs ``X`` and outputs ``Y``, ``omega: Q x U -> X``,
  ``eta: Q x U x Y -> Q``, ``nu: Q x U x Y -> O``.  One coupled step from
  ``(s, q)`` on external input ``u`` emits interface ``x = omega(q, u)``,
  region output ``y = lambda(s, x)``, external observation ``z = nu(q, u, y)``,
  and moves to ``(delta(s, x), eta(q, u, y))``.
* A **stationary replacement** is a finite deterministic Mealy machine ``R'``
  with the same interface alphabets ``(X, Y)`` plus an **initial map**
  ``iota: S0 -> states(R')``.  The map may depend on the declared source initial
  state, but never on the hidden environment state ``q``.  Coupled runs start
  at ``(s0, q0)`` and ``(iota(s0), q0)`` for every declared pair.
* A **layered replacement** is a finite clocked transducer with one state set
  per layer ``t = 0..T-1`` and initial map into layer 0.  Its persistent cost is
  the maximum per-layer reachable state count (the layer clock is free, as in
  Round 3/4 layered convention); its storage cost includes every layer table,
  so a clocked implementation can trade persistent bits for program table size.
* **Cost units** (never silently mixed):
  - ``persistent_bits`` = ceil(log2(kip)) where kip = number of replacement
    states reachable in the coupled product from all declared initial pairs
    under the external input alphabet.
  - ``table_bits`` = kip * |X| * (ceil(log2 kip) + ceil(log2 |Y|)), counting a
    transition-table entry and an output-table entry for every reachable
    replacement state and every declared interface input.  Fixtures below use
    environments in which every declared input is active, so this equals the
    active-input accounting.
  - ``initial_map_bits_min`` = (|S0|-1) * ceil(log2 kip) (the first initial
    image is fixed by relabeling); ``initial_map_bits_full`` =
    |S0| * ceil(log2 kip); ``quotient_encoder_bits`` = |S| * ceil(log2 kip)
    when the replacement is described as a map from all source states.
  - ``total_storage_bits_*`` = persistent_bits + table_bits + declared encoder
    term.  A primary free-initial convention and charged-initial sensitivities
    are both reported; curves state which one they use.
* **Error regimes** at explicit horizon ``T`` and explicit input law ``P`` over
  words ``U^T`` (plus optional initial prior over declared starts):
  - pointwise worst-case per-step discrepancy ``max_{starts, words, t} d(z, z')``;
  - pointwise worst-case trace error ``max_{starts, words} sum_t d(z_t, z'_t)``
    and its average per step (trace error / T);
  - distributional marginal total variation ``TV(P_R, P_R')`` of external
    output traces, using the declared initial prior (default uniform over the
    declared start pairs; worst-start TV is reported separately);
  - distributional same-input expected trace Hamming error
    ``E_{w~P, starts}[sum_t d(z_t(w), z'_t(w))]`` and its per-step average,
    using the same declared initial prior (worst-start value reported too).
  Default step discrepancy is the discrete metric (0 equal, 1 unequal); the
  parallel-composition calculations pass an additive componentwise metric.
  The chain ``TV <= E_dist_H <= E_pt_trace`` holds for the discrete metric;
  it is checked exhaustively on the declared finite scan in witnesses.py.

All tradeoff curves in this lane are *operational*: minimum exact error over an
explicit finite replacement class at explicit cost.  No asymptotic scaling claim
is made from the finite instances.
"""

from __future__ import annotations

import itertools
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from typing import Any, Callable, Hashable, Iterable, Mapping, Sequence

from experiments.contextual_theory.model import (
    Environment,
    MealyMachine,
    ceil_log2,
    validate_environment,
    validate_machine,
)

DistanceFn = Callable[[Any, Any], int]


def discrete_distance(a: Any, b: Any) -> int:
    return 0 if a == b else 1


def additive_tuple_distance(a: Any, b: Any) -> int:
    if len(a) != len(b):
        raise ValueError("tuple output arity mismatch")
    return sum(discrete_distance(x, y) for x, y in zip(a, b))


# ---------------------------------------------------------------------------
# Candidates and cost accounting
# ---------------------------------------------------------------------------


@dataclass
class Candidate:
    """A stationary deterministic replacement plus its declared initial map."""

    name: str
    machine: MealyMachine
    initial_map: Mapping[Hashable, Hashable]


def candidate_signature(candidate: Candidate) -> tuple[Any, ...]:
    machine = candidate.machine
    table = tuple(
        sorted(
            (repr(s), repr(a), repr(machine.transition[(s, a)]), repr(machine.output[(s, a)]))
            for s in machine.states
            for a in machine.inputs
        )
    )
    init = tuple(sorted((repr(k), repr(v)) for k, v in candidate.initial_map.items()))
    return (table, init)


def validate_candidate(region: MealyMachine, candidate: Candidate) -> None:
    validate_machine(region)
    validate_machine(candidate.machine)
    if tuple(candidate.machine.inputs) != tuple(region.inputs):
        raise ValueError(f"{candidate.name}: replacement input alphabet differs from region")
    if tuple(candidate.machine.outputs) != tuple(region.outputs):
        raise ValueError(f"{candidate.name}: replacement output alphabet differs from region")
    for s0 in region.initial:
        if s0 not in candidate.initial_map:
            raise ValueError(f"{candidate.name}: initial_map missing source initial {s0!r}")
        target = candidate.initial_map[s0]
        if target not in candidate.machine.states:
            raise ValueError(f"{candidate.name}: initial_map target not a replacement state")


def storage_costs(
    k_reach: int,
    interface_input_count: int,
    output_alphabet_size: int,
    initial_set_size: int,
    source_state_count: int | None = None,
) -> dict[str, Any]:
    """Declared storage components for a stationary replacement."""
    if k_reach < 1:
        raise ValueError("k_reach must be positive")
    persistent_bits = ceil_log2(k_reach)
    output_bits = ceil_log2(output_alphabet_size)
    table_bits = k_reach * interface_input_count * (persistent_bits + output_bits)
    initial_map_bits_min = (initial_set_size - 1) * persistent_bits
    initial_map_bits_full = initial_set_size * persistent_bits
    quotient_encoder_bits = (
        None if source_state_count is None else source_state_count * persistent_bits
    )
    return {
        "k_reach": k_reach,
        "persistent_bits": persistent_bits,
        "table_bits": table_bits,
        "initial_map_bits_min": initial_map_bits_min,
        "initial_map_bits_full": initial_map_bits_full,
        "quotient_encoder_bits": quotient_encoder_bits,
        "total_storage_bits_free_initial": persistent_bits + table_bits,
        "total_storage_bits_charged_initial_min": (
            persistent_bits + table_bits + initial_map_bits_min
        ),
        "total_storage_bits_charged_initial_full": (
            persistent_bits + table_bits + initial_map_bits_full
        ),
        "total_storage_bits_quotient_encoder": (
            None
            if quotient_encoder_bits is None
            else persistent_bits + table_bits + quotient_encoder_bits
        ),
    }


def full_machine_storage_bits(machine: MealyMachine) -> dict[str, Any]:
    """Storage for keeping the original machine as a full lookup table."""
    n = len(machine.states)
    pbits = ceil_log2(n)
    table = n * len(machine.inputs) * (pbits + ceil_log2(len(machine.outputs)))
    return {
        "states": n,
        "persistent_bits": pbits,
        "table_bits": table,
        "total_storage_bits": pbits + table,
    }


def environment_active_inputs(env: Environment) -> tuple[Any, ...]:
    """Interface inputs emitted by any environment state reachable under any output."""
    seen = set(env.initial)
    frontier = set(env.initial)
    while frontier:
        nxt = set()
        for q in frontier:
            for u in env.external_inputs:
                for y in env.interface_outputs:
                    qn = env.transition[(q, u, y)]
                    if qn not in seen:
                        seen.add(qn)
                        nxt.add(qn)
        frontier = nxt
    inputs: list[Any] = []
    for q in sorted(seen, key=repr):
        for u in env.external_inputs:
            x = env.interface_output[(q, u)]
            if x not in inputs:
                inputs.append(x)
    return tuple(inputs)


# ---------------------------------------------------------------------------
# Exact coupled simulation and reachability
# ---------------------------------------------------------------------------


def coupled_trace(
    machine: MealyMachine,
    env: Environment,
    s0: Hashable,
    q0: Hashable,
    word: Sequence[Hashable],
) -> tuple[Any, ...]:
    state = s0
    q = q0
    out: list[Any] = []
    for u in word:
        if u not in env.external_inputs:
            raise ValueError(f"external input {u!r} not in environment alphabet")
        x = env.interface_output[(q, u)]
        y = machine.output[(state, x)]
        out.append(env.observation[(q, u, y)])
        state = machine.transition[(state, x)]
        q = env.transition[(q, u, y)]
    return tuple(out)


def coupled_reachable_replacement_states(
    region: MealyMachine,
    env: Environment,
    candidate: Candidate,
) -> dict[str, Any]:
    """Replacement states reachable in the coupled product from declared starts."""
    validate_candidate(region, candidate)
    machine = candidate.machine
    starts = {
        (candidate.initial_map[s0], q0)
        for s0 in region.initial
        for q0 in env.initial
    }
    seen = set(starts)
    frontier = list(starts)
    while frontier:
        u_rep, q = frontier.pop()
        for u in env.external_inputs:
            x = env.interface_output[(q, u)]
            y = machine.output[(u_rep, x)]
            qn = env.transition[(q, u, y)]
            un = machine.transition[(u_rep, x)]
            pair = (un, qn)
            if pair not in seen:
                seen.add(pair)
                frontier.append(pair)
    rep_states = {u for (u, _) in seen}
    env_states = {q for (_, q) in seen}
    return {
        "replacement_states_reachable": len(rep_states),
        "product_states_reachable": len(seen),
        "environment_states_reachable": len(env_states),
    }


# ---------------------------------------------------------------------------
# Input laws and initial priors
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class InputLaw:
    """Explicit rational probability distribution over finite external words."""

    name: str
    weights: Mapping[tuple[Any, ...], Fraction]

    def __post_init__(self) -> None:
        if not self.weights:
            raise ValueError(f"{self.name}: empty law")
        total = sum(self.weights.values(), Fraction(0))
        if total != 1:
            raise ValueError(f"{self.name}: law weights sum to {total}, not 1")
        for word, p in self.weights.items():
            if p < 0:
                raise ValueError(f"{self.name}: negative probability")

    def horizon(self) -> int | None:
        lengths = {len(w) for w in self.weights}
        return lengths.pop() if len(lengths) == 1 else None

    def support(self) -> tuple[tuple[tuple[Any, ...], Fraction], ...]:
        return tuple((w, self.weights[w]) for w in sorted(self.weights, key=repr))


def uniform_iid_law(
    alphabet: Sequence[Hashable],
    horizon: int,
    name: str | None = None,
) -> InputLaw:
    if horizon < 0:
        raise ValueError("horizon must be nonnegative")
    if not alphabet:
        raise ValueError("alphabet must be nonempty")
    if horizon == 0:
        label = name or "uniform_iid_T0"
        return InputLaw(label, {(): Fraction(1)})
    denom = len(alphabet) ** horizon
    p = Fraction(1, denom)
    weights = {word: p for word in itertools.product(alphabet, repeat=horizon)}
    label = name or f"uniform_iid_T{horizon}"
    return InputLaw(label, weights)


def biased_iid_law(
    symbol_weights: Mapping[Hashable, Fraction],
    horizon: int,
    name: str | None = None,
) -> InputLaw:
    weights: dict[tuple[Any, ...], Fraction] = {(): Fraction(1)}
    alphabet = tuple(symbol_weights.keys())
    for _ in range(horizon):
        new_weights: dict[tuple[Any, ...], Fraction] = {}
        for prefix, p in weights.items():
            for symbol in alphabet:
                new_weights[prefix + (symbol,)] = p * symbol_weights[symbol]
        weights = new_weights
    if sum(weights.values(), Fraction(0)) != 1:
        raise ValueError("symbol_weights must sum to 1")
    label = name or f"biased_iid_T{horizon}"
    return InputLaw(label, weights)


def fixed_word_law(word: Sequence[Hashable], name: str | None = None) -> InputLaw:
    w = tuple(word)
    label = name or f"fixed_word_{w!r}"
    return InputLaw(label, {w: Fraction(1)})


def default_initial_prior(
    region: MealyMachine,
    env: Environment,
) -> dict[tuple[Hashable, Hashable], Fraction]:
    pairs = [(s0, q0) for s0 in region.initial for q0 in env.initial]
    p = Fraction(1, len(pairs))
    return {pair: p for pair in pairs}


def uniform_state_prior(
    states: Sequence[Hashable],
) -> dict[Hashable, Fraction]:
    p = Fraction(1, len(states))
    return {s: p for s in states}


# ---------------------------------------------------------------------------
# Evaluation of one candidate
# ---------------------------------------------------------------------------


def _validate_law_for_env(law: InputLaw, env: Environment, horizon: int) -> None:
    for word in law.weights:
        if len(word) != horizon:
            raise ValueError(
                f"law horizon mismatch: word length {len(word)} vs horizon {horizon}"
            )
        for u in word:
            if u not in env.external_inputs:
                raise ValueError(f"law uses external input {u!r} outside environment alphabet")


def _trace_distribution(
    trace_counts: Mapping[tuple[Any, ...], Fraction],
) -> dict[tuple[Any, ...], Fraction]:
    return {trace: p for trace, p in trace_counts.items() if p != 0}


def total_variation(
    dist1: Mapping[Any, Fraction],
    dist2: Mapping[Any, Fraction],
) -> Fraction:
    keys = set(dist1) | set(dist2)
    return sum(
        (abs(dist1.get(k, Fraction(0)) - dist2.get(k, Fraction(0))) for k in keys),
        Fraction(0),
    ) / 2


def evaluate_candidate(
    region: MealyMachine,
    env: Environment,
    candidate: Candidate,
    horizon: int,
    law: InputLaw,
    output_distance: DistanceFn | None = None,
    initial_prior: Mapping[tuple[Hashable, Hashable], Fraction] | None = None,
) -> dict[str, Any]:
    """Exact pointwise and distributional error of one stationary replacement."""
    validate_candidate(region, candidate)
    validate_environment(env)
    if horizon < 0:
        raise ValueError("horizon must be nonnegative")
    _validate_law_for_env(law, env, horizon)
    distance = discrete_distance if output_distance is None else output_distance

    pairs = [(s0, q0) for s0 in region.initial for q0 in env.initial]
    if initial_prior is None:
        prior = default_initial_prior(region, env)
    else:
        if set(initial_prior) != set(pairs):
            raise ValueError("initial_prior must cover exactly the declared start pairs")
        if sum(initial_prior.values(), Fraction(0)) != 1:
            raise ValueError("initial_prior weights must sum to 1")
        prior = dict(initial_prior)

    words = [word for word, p in law.weights.items() if p > 0]

    worst_step = 0
    worst_trace = 0
    per_pair: list[dict[str, Any]] = []
    mixture_true: Counter[tuple[Any, ...]] = Counter()
    mixture_rep: Counter[tuple[Any, ...]] = Counter()
    mixture_expected_hamming = Fraction(0)

    for s0, q0 in pairs:
        rep_initial = candidate.initial_map[s0]
        pair_true: Counter[tuple[Any, ...]] = Counter()
        pair_rep: Counter[tuple[Any, ...]] = Counter()
        pair_expected = Fraction(0)
        pair_worst_step = 0
        pair_worst_trace = 0
        for word in words:
            p = law.weights[word]
            true_trace = coupled_trace(region, env, s0, q0, word)
            rep_trace = coupled_trace(candidate.machine, env, rep_initial, q0, word)
            step_distances = [
                distance(a, b) for a, b in zip(true_trace, rep_trace)
            ]
            trace_error = sum(step_distances)
            step_error = max(step_distances) if step_distances else 0
            pair_worst_step = max(pair_worst_step, step_error)
            pair_worst_trace = max(pair_worst_trace, trace_error)
            pair_true[true_trace] += p
            pair_rep[rep_trace] += p
            pair_expected += p * trace_error
        pair_tv = total_variation(pair_true, pair_rep)
        pair_weight = prior[(s0, q0)]
        for trace, p in pair_true.items():
            mixture_true[trace] += pair_weight * p
        for trace, p in pair_rep.items():
            mixture_rep[trace] += pair_weight * p
        mixture_expected_hamming += pair_weight * pair_expected
        per_pair.append(
            {
                "start": (s0, q0),
                "weight": pair_weight,
                "worst_step": pair_worst_step,
                "worst_trace": pair_worst_trace,
                "tv": pair_tv,
                "expected_hamming": pair_expected,
                "true_support": len(pair_true),
                "replacement_support": len(pair_rep),
                "distribution_tv_mixture": pair_tv,
            }
        )
        worst_step = max(worst_step, pair_worst_step)
        worst_trace = max(worst_trace, pair_worst_trace)

    mixture_tv = total_variation(
        _trace_distribution(mixture_true),
        _trace_distribution(mixture_rep),
    )
    reach = coupled_reachable_replacement_states(region, env, candidate)
    k_reach = reach["replacement_states_reachable"]
    costs = storage_costs(
        k_reach,
        len(candidate.machine.inputs),
        len(candidate.machine.outputs),
        len(region.initial),
        len(region.states),
    )
    return {
        "candidate": candidate.name,
        "horizon": horizon,
        "law": law.name,
        "expected_hamming": mixture_expected_hamming,
        "expected_hamming_rate": (
            Fraction(0) if horizon == 0 else mixture_expected_hamming / horizon
        ),
        "worst_step": worst_step,
        "worst_trace": worst_trace,
        "worst_trace_rate": (
            Fraction(0) if horizon == 0 else Fraction(worst_trace, horizon)
        ),
        "distribution_tv": mixture_tv,
        "distribution_tv_worst_start": max((p["tv"] for p in per_pair), default=Fraction(0)),
        "expected_hamming_worst_start": max(
            (p["expected_hamming"] for p in per_pair), default=Fraction(0)
        ),
        "per_pair": per_pair,
        "reachability": reach,
        "costs": costs,
        "signature": candidate_signature(candidate),
    }


# ---------------------------------------------------------------------------
# Candidate enumeration: arbitrary stationary replacements
# ---------------------------------------------------------------------------


def candidate_machine_name(prefix: str, k: int, trans_tuple: Sequence[Any], out_tuple: Sequence[Any]) -> str:
    return f"{prefix}_k{k}_{trans_tuple}_{out_tuple}"


def enumerate_stationary_candidates(
    region: MealyMachine,
    k: int,
    fix_first_initial: bool = True,
) -> list[Candidate]:
    """All nominal k-state stationary replacements with declared initial maps.

    The first declared source initial state is mapped to replacement state 0
    when ``fix_first_initial`` is true.  Every machine with fewer or equal
    reachable states has an isomorphic relabeled copy satisfying this, so
    fixing it loses no behavior class while removing label symmetry.
    """
    validate_machine(region)
    if k < 1:
        raise ValueError("k must be >= 1")
    states = tuple(range(k))
    inputs = tuple(region.inputs)
    outputs = tuple(region.outputs)
    cells = [(s, a) for s in states for a in inputs]
    trans_tables = itertools.product(states, repeat=len(cells))
    out_tables = itertools.product(outputs, repeat=len(cells))
    out_list = list(out_tables)
    initial_states = region.initial
    if fix_first_initial:
        first = initial_states[0]
        remaining = initial_states[1:]
        init_options = [
            {first: 0, **dict(zip(remaining, values))}
            for values in itertools.product(states, repeat=len(remaining))
        ]
    else:
        init_options = [
            dict(zip(initial_states, values))
            for values in itertools.product(states, repeat=len(initial_states))
        ]

    candidates: list[Candidate] = []
    for trans_vals in trans_tables:
        trans = {cells[i]: trans_vals[i] for i in range(len(cells))}
        for out_vals in out_list:
            out = {cells[i]: out_vals[i] for i in range(len(cells))}
            machine = MealyMachine(
                name=f"{region.name}_cand_k{k}_{trans_vals}_{out_vals}",
                states=states,
                inputs=inputs,
                outputs=outputs,
                transition=trans,
                output=out,
                initial=(0,),
            )
            for init_map in init_options:
                name = (
                    f"k{k}_t{''.join(map(str, trans_vals))}_"
                    f"o{''.join(map(repr, out_vals))}_i{''.join(map(str, init_map.values()))}"
                )
                candidates.append(
                    Candidate(name=name, machine=machine, initial_map=init_map)
                )
    return candidates


# ---------------------------------------------------------------------------
# Layered replacements
# ---------------------------------------------------------------------------


@dataclass
class LayeredCandidate:
    """Explicit clocked replacement with one state set per layer 0..T-1.

    ``output[t][(state, x)]`` is the emitted raw interface output at layer t.
    ``transition`` is a tuple of length ``horizon``; entry ``t`` maps to states
    in layer ``t+1`` and the last entry is the empty mapping because the final
    layer only emits and stops.  This fixed-length convention is validated by
    ``validate_layered_candidate`` and exercised by the layered regression test.
    """

    name: str
    horizon: int
    inputs: tuple[Hashable, ...]
    outputs: tuple[Hashable, ...]
    layer_states: tuple[tuple[Hashable, ...], ...]
    output: tuple[Mapping[tuple[Hashable, Hashable], Hashable], ...]
    transition: tuple[Mapping[tuple[Hashable, Hashable], Hashable], ...]
    initial_map: Mapping[Hashable, Hashable]


def validate_layered_candidate(region: MealyMachine, candidate: LayeredCandidate) -> None:
    if candidate.horizon < 1:
        raise ValueError("layered candidate horizon must be >= 1")
    if tuple(candidate.inputs) != tuple(region.inputs):
        raise ValueError("layered candidate input alphabet mismatch")
    if tuple(candidate.outputs) != tuple(region.outputs):
        raise ValueError("layered candidate output alphabet mismatch")
    if len(candidate.layer_states) != candidate.horizon:
        raise ValueError("layered candidate layer count mismatch")
    if len(candidate.output) != candidate.horizon:
        raise ValueError("layered candidate output table count mismatch")
    if len(candidate.transition) != candidate.horizon:
        raise ValueError("layered candidate transition table count mismatch")
    for s0 in region.initial:
        if s0 not in candidate.initial_map:
            raise ValueError("layered initial_map missing source initial")
        if candidate.initial_map[s0] not in candidate.layer_states[0]:
            raise ValueError("layered initial_map target outside layer 0")
    for t in range(candidate.horizon):
        states_t = set(candidate.layer_states[t])
        for state in states_t:
            for x in candidate.inputs:
                if (state, x) not in candidate.output[t]:
                    raise ValueError(f"layered missing output at layer {t}")
                if candidate.output[t][(state, x)] not in candidate.outputs:
                    raise ValueError("layered output leaves alphabet")
                if t + 1 < candidate.horizon:
                    if (state, x) not in candidate.transition[t]:
                        raise ValueError(f"layered missing transition at layer {t}")
                    if candidate.transition[t][(state, x)] not in candidate.layer_states[t + 1]:
                        raise ValueError("layered transition leaves next layer")
    if candidate.transition[candidate.horizon - 1]:
        raise ValueError("layered last-layer transition table must be empty")


def layered_coupled_trace(
    env: Environment,
    candidate: LayeredCandidate,
    s0: Hashable,
    q0: Hashable,
    word: Sequence[Hashable],
) -> tuple[Any, ...]:
    state = candidate.initial_map[s0]
    q = q0
    out: list[Any] = []
    for t, u in enumerate(word):
        if t >= candidate.horizon:
            raise ValueError("word exceeds layered horizon")
        x = env.interface_output[(q, u)]
        y = candidate.output[t][(state, x)]
        out.append(env.observation[(q, u, y)])
        if t + 1 < candidate.horizon:
            state = candidate.transition[t][(state, x)]
            q = env.transition[(q, u, y)]
        else:
            q = env.transition[(q, u, y)]
    return tuple(out)


def layered_costs(
    region: MealyMachine,
    env: Environment,
    candidate: LayeredCandidate,
) -> dict[str, Any]:
    """Persistent bits = max reachable layer states; storage includes layer tables."""
    validate_layered_candidate(region, candidate)
    # Reachable replacement states per layer in the coupled product.
    starts = {
        (0, candidate.initial_map[s0], q0)
        for s0 in region.initial
        for q0 in env.initial
    }
    seen = set(starts)
    frontier = list(starts)
    reach_rep: list[set[Hashable]] = [set() for _ in range(candidate.horizon)]
    reach_q: list[set[Hashable]] = [set() for _ in range(candidate.horizon)]
    while frontier:
        t, state, q = frontier.pop()
        reach_rep[t].add(state)
        reach_q[t].add(q)
        if t + 1 >= candidate.horizon:
            continue
        for u in env.external_inputs:
            x = env.interface_output[(q, u)]
            y = candidate.output[t][(state, x)]
            qn = env.transition[(q, u, y)]
            sn = candidate.transition[t][(state, x)]
            item = (t + 1, sn, qn)
            if item not in seen:
                seen.add(item)
                frontier.append(item)
    layer_counts = tuple(len(s) for s in reach_rep)
    max_states = max(layer_counts)
    persistent_bits = ceil_log2(max_states)
    output_bits = ceil_log2(len(candidate.outputs))
    table_bits = 0
    for t in range(candidate.horizon):
        k_t = layer_counts[t]
        if k_t == 0:
            continue
        if t + 1 < candidate.horizon:
            k_next = layer_counts[t + 1]
            next_bits = ceil_log2(k_next) if k_next > 1 else 0
            table_bits += k_t * len(candidate.inputs) * (next_bits + output_bits)
        else:
            table_bits += k_t * len(candidate.inputs) * output_bits
    initial_map_bits_min = (len(region.initial) - 1) * persistent_bits
    initial_map_bits_full = len(region.initial) * persistent_bits
    return {
        "layer_reachable_counts": layer_counts,
        "persistent_bits": persistent_bits,
        "table_bits": table_bits,
        "initial_map_bits_min": initial_map_bits_min,
        "initial_map_bits_full": initial_map_bits_full,
        "total_storage_bits_free_initial": persistent_bits + table_bits,
        "total_storage_bits_charged_initial_min": (
            persistent_bits + table_bits + initial_map_bits_min
        ),
        "total_storage_bits_charged_initial_full": (
            persistent_bits + table_bits + initial_map_bits_full
        ),
        "horizon": candidate.horizon,
    }


def evaluate_layered_candidate(
    region: MealyMachine,
    env: Environment,
    candidate: LayeredCandidate,
    law: InputLaw,
    output_distance: DistanceFn | None = None,
) -> dict[str, Any]:
    validate_layered_candidate(region, candidate)
    validate_environment(env)
    _validate_law_for_env(law, env, candidate.horizon)
    distance = discrete_distance if output_distance is None else output_distance
    pairs = [(s0, q0) for s0 in region.initial for q0 in env.initial]
    words = [w for w, p in law.weights.items() if p > 0]
    worst_step = 0
    worst_trace = 0
    expected = Fraction(0)
    pair_tv: dict[str, Fraction] = {}
    for s0, q0 in pairs:
        true_dist: Counter[tuple[Any, ...]] = Counter()
        rep_dist: Counter[tuple[Any, ...]] = Counter()
        pair_expected = Fraction(0)
        for word in words:
            p = law.weights[word]
            true_trace = coupled_trace(region, env, s0, q0, word)
            rep_trace = layered_coupled_trace(
                env=env, candidate=candidate, s0=s0, q0=q0, word=word
            )
            dists = [distance(a, b) for a, b in zip(true_trace, rep_trace)]
            trace_err = sum(dists)
            step_err = max(dists) if dists else 0
            worst_step = max(worst_step, step_err)
            worst_trace = max(worst_trace, trace_err)
            expected += p * trace_err
            pair_expected += p * trace_err
            true_dist[true_trace] += p
            rep_dist[rep_trace] += p
        pair_tv[repr((s0, q0))] = total_variation(true_dist, rep_dist)
    return {
        "candidate": candidate.name,
        "horizon": candidate.horizon,
        "law": law.name,
        "worst_step": worst_step,
        "worst_trace": worst_trace,
        "expected_hamming": expected / len(pairs),
        "distribution_tv_per_pair": pair_tv,
        "costs": layered_costs(region, env, candidate),
    }


# ---------------------------------------------------------------------------
# Curves and delta predicates
# ---------------------------------------------------------------------------


def curve_from_reports(
    reports: Iterable[dict[str, Any]],
    error_getter: Callable[[dict[str, Any]], Any],
    cost_getter: Callable[[dict[str, Any]], int],
) -> list[dict[str, Any]]:
    """Exact Pareto curve: min error achievable at each cost budget."""
    by_cost: dict[int, list[tuple[Any, dict[str, Any]]]] = {}
    for report in reports:
        cost = int(cost_getter(report))
        err = error_getter(report)
        by_cost.setdefault(cost, []).append((err, report))
    entries: list[dict[str, Any]] = []
    running_best: Any = None
    running_report: dict[str, Any] | None = None
    for cost in sorted(by_cost):
        for err, report in by_cost[cost]:
            if running_best is None or err < running_best:
                running_best = err
                running_report = report
        entries.append(
            {
                "cost": cost,
                "error": running_best,
                "witness": None if running_report is None else running_report["candidate"],
                "witness_k_reach": None if running_report is None else running_report["reachability"]["replacement_states_reachable"],
            }
        )
    return entries


def delta_acceptance(
    report: Mapping[str, Any],
    delta: Fraction,
) -> dict[str, bool]:
    """Four distinct delta-approximation predicates at the report's horizon."""
    horizon = report["horizon"]
    expected_rate = report["expected_hamming_rate"]
    worst_rate = report["worst_trace_rate"]
    local_step = Fraction(report["worst_step"])
    return {
        "pointwise_step_le_delta": local_step <= delta,
        "pointwise_worst_rate_le_delta": worst_rate <= delta,
        "distributional_tv_le_delta": report["distribution_tv"] <= delta,
        "distributional_expected_rate_le_delta": expected_rate <= delta,
        "exact_pointwise": report["worst_trace"] == 0,
    }


# ---------------------------------------------------------------------------
# Exact finite checks for metric inequalities
# ---------------------------------------------------------------------------


def check_error_inequalities(
    candidates_reports: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """Check universal exact inequalities on a list of evaluated reports."""
    violations: list[str] = []
    zeros_expected_not_pointwise = 0
    pointwise_not_zero_distribution = 0
    for report in candidates_reports:
        tv = report["distribution_tv"]
        eh = report["expected_hamming"]
        wt = report["worst_trace"]
        ws = report["worst_step"]
        if not (tv <= eh <= wt):
            violations.append(
                f"{report['candidate']}: TV={tv}, EH={eh}, worst={wt} violates TV<=EH<=worst"
            )
        if not (ws <= wt):
            violations.append(
                f"{report['candidate']}: worst_step={ws} > worst_trace={wt}"
            )
        if eh == 0 and wt != 0:
            zeros_expected_not_pointwise += 1
            violations.append(f"{report['candidate']}: zero expected Hamming but nonzero worst trace")
        if wt == 0 and (tv != 0 or eh != 0):
            pointwise_not_zero_distribution += 1
            violations.append(f"{report['candidate']}: pointwise exact but distributional error nonzero")
    return {
        "reports_checked": len(candidates_reports),
        "violations": violations,
        "violation_count": len(violations),
        "zero_expected_but_not_pointwise": zeros_expected_not_pointwise,
        "pointwise_but_not_zero_distribution": pointwise_not_zero_distribution,
    }
