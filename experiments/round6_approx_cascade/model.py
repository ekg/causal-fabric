"""Exact finite definitions and evaluators for approximate cascade/feedback error.

Round 6, lane 8.  All objects are finite deterministic Mealy machines /
transducers and all computations use exact integer tables and
``fractions.Fraction``.  No floating point or sampling is used.

Objects kept distinct
---------------------
* Open-loop component: deterministic Mealy machine ``R`` on interface
  ``X -> Y`` with a replacement ``R'`` of the same alphabets and an initial map
  ``iota: S0 -> states(R')`` (the Round-5B ``Candidate`` convention).
* Cascade ``C = R2 o R1``: ``R1`` maps external ``X`` to internal ``Y`` and
  ``R2`` maps ``Y`` to external ``Z``.  True and replacement composites are
  built from matched component initial maps; same-external-word coupling gives
  pointwise trace errors.
* Feedback loop ``(R, E)``: the Round-3/4 transducer convention from
  ``experiments.contextual_theory.model.Environment``; ``E`` emits interface
  inputs, reads interface outputs and emits an external observation (which may
  depend on its own state, the external input and the component output).
* Error vector of a component/replacement under horizon ``T`` and input law
  ``Q`` over ``X^T``: worst per-step discrepancy, worst trace Hamming distance
  (and rate), trace total variation ``TV``, same-input expected trace Hamming
  distance (and rate).  Open-loop component errors are evaluated by
  ``evaluate_candidate_on_law``; closed-loop errors use the Round-5B
  ``evaluate_candidate`` wrapper ``evaluate_closed_loop`` so the exact
  conventions stay aligned.

The key derived quantity is the horizon-``T`` single-symbol perturbation
amplification constant of a downstream machine ``M``:

    A_T(M) = max_{u,v in X^T, d_H(u,v)=1} d_H(out_M(s0,u), out_M(s0,v)).

``amplification_constant`` computes it exactly by finite enumeration for the
declared small T.  The theorems and tight witnesses are in ``witnesses.py`` and
``notes.md``.
"""

from __future__ import annotations

import itertools
from collections import Counter
from fractions import Fraction
from typing import Any, Callable, Hashable, Mapping, Sequence

from experiments.contextual_theory.model import (
    Environment,
    MealyMachine,
    validate_environment,
    validate_machine,
)
from experiments.r5b_approx.model import (
    Candidate,
    InputLaw,
    discrete_distance,
    evaluate_candidate as evaluate_closed_loop,
    storage_costs,
    total_variation,
    validate_candidate,
)

DistanceFn = Callable[[Any, Any], int]


def additive_nested_distance(a: Any, b: Any) -> int:
    """Recursive additive metric: tuples sum component discrete distances."""
    if isinstance(a, tuple) and isinstance(b, tuple):
        if len(a) != len(b):
            raise ValueError("tuple output arity mismatch")
        return sum(additive_nested_distance(x, y) for x, y in zip(a, b))
    return discrete_distance(a, b)


# ---------------------------------------------------------------------------
# Open-loop machine traces and candidate evaluation on an input law
# ---------------------------------------------------------------------------


def trace_machine(
    machine: MealyMachine,
    start: Hashable,
    word: Sequence[Hashable],
) -> tuple[Any, ...]:
    """Output trace of a deterministic Mealy machine from ``start`` on ``word``."""
    state = start
    out: list[Any] = []
    for symbol in word:
        out.append(machine.output[(state, symbol)])
        state = machine.transition[(state, symbol)]
    return tuple(out)


def _validate_law_for_machine(
    law: InputLaw,
    machine: MealyMachine,
    horizon: int,
) -> None:
    for word in law.weights:
        if len(word) != horizon:
            raise ValueError(
                f"{law.name}: word length {len(word)} does not match horizon {horizon}"
            )
        for symbol in word:
            if symbol not in machine.inputs:
                raise ValueError(
                    f"{law.name}: symbol {symbol!r} outside machine input alphabet"
                )


def reachable_machine_states(
    machine: MealyMachine,
    starts: Sequence[Hashable],
) -> frozenset[Hashable]:
    """States reachable from ``starts`` under every declared input symbol."""
    seen = set(starts)
    frontier = list(starts)
    while frontier:
        state = frontier.pop()
        for symbol in machine.inputs:
            nxt = machine.transition[(state, symbol)]
            if nxt not in seen:
                seen.add(nxt)
                frontier.append(nxt)
    return frozenset(seen)


def evaluate_candidate_on_law(
    region: MealyMachine,
    candidate: Candidate,
    horizon: int,
    law: InputLaw,
    output_distance: DistanceFn | None = None,
    initial_prior: Mapping[Hashable, Fraction] | None = None,
) -> dict[str, Any]:
    """Exact error vector of a stationary replacement under an input law.

    The law is over words in ``region.inputs^horizon``.  For multiple declared
    initial states the default prior is uniform over ``region.initial``; the
    replacement starts at ``candidate.initial_map[s0]`` paired with ``s0``.
    """
    validate_machine(region)
    validate_candidate(region, candidate)
    if horizon < 0:
        raise ValueError("horizon must be nonnegative")
    _validate_law_for_machine(law, region, horizon)
    distance = discrete_distance if output_distance is None else output_distance

    initial_states = tuple(region.initial)
    if initial_prior is None:
        prior = {s0: Fraction(1, len(initial_states)) for s0 in initial_states}
    else:
        if set(initial_prior) != set(initial_states):
            raise ValueError("initial_prior must cover exactly region.initial")
        if sum(initial_prior.values(), Fraction(0)) != 1:
            raise ValueError("initial_prior weights must sum to 1")
        prior = dict(initial_prior)

    words = [word for word, p in law.weights.items() if p > 0]
    worst_step = 0
    worst_trace = 0
    mixture_eh = Fraction(0)
    true_mix: Counter[tuple[Any, ...]] = Counter()
    rep_mix: Counter[tuple[Any, ...]] = Counter()
    per_start: list[dict[str, Any]] = []
    any_trace_difference = False

    for s0 in initial_states:
        rep_start = candidate.initial_map[s0]
        pair_true: Counter[tuple[Any, ...]] = Counter()
        pair_rep: Counter[tuple[Any, ...]] = Counter()
        pair_eh = Fraction(0)
        pair_worst_step = 0
        pair_worst_trace = 0
        for word in words:
            p = law.weights[word]
            true_trace = trace_machine(region, s0, word)
            rep_trace = trace_machine(candidate.machine, rep_start, word)
            step_distances = [distance(a, b) for a, b in zip(true_trace, rep_trace)]
            trace_error = sum(step_distances)
            step_error = max(step_distances) if step_distances else 0
            if trace_error != 0:
                any_trace_difference = True
            pair_worst_step = max(pair_worst_step, step_error)
            pair_worst_trace = max(pair_worst_trace, trace_error)
            pair_true[true_trace] += p
            pair_rep[rep_trace] += p
            pair_eh += p * trace_error
        pair_tv = total_variation(pair_true, pair_rep)
        weight = prior[s0]
        for trace, p in pair_true.items():
            true_mix[trace] += weight * p
        for trace, p in pair_rep.items():
            rep_mix[trace] += weight * p
        mixture_eh += weight * pair_eh
        per_start.append(
            {
                "source_initial": s0,
                "replacement_initial": rep_start,
                "weight": weight,
                "worst_step": pair_worst_step,
                "worst_trace": pair_worst_trace,
                "expected_hamming": pair_eh,
                "distribution_tv": pair_tv,
            }
        )
        worst_step = max(worst_step, pair_worst_step)
        worst_trace = max(worst_trace, pair_worst_trace)

    mixture_tv = total_variation(true_mix, rep_mix)
    rep_starts = tuple(candidate.initial_map[s0] for s0 in initial_states)
    k_reach = len(reachable_machine_states(candidate.machine, rep_starts))
    costs = storage_costs(
        k_reach,
        len(candidate.machine.inputs),
        len(candidate.machine.outputs),
        len(initial_states),
        len(region.states),
    )
    return {
        "candidate": candidate.name,
        "horizon": horizon,
        "law": law.name,
        "worst_step": worst_step,
        "worst_trace": worst_trace,
        "worst_trace_rate": (
            Fraction(0) if horizon == 0 else Fraction(worst_trace, horizon)
        ),
        "expected_hamming": mixture_eh,
        "expected_hamming_rate": (
            Fraction(0) if horizon == 0 else mixture_eh / horizon
        ),
        "distribution_tv": mixture_tv,
        "distribution_tv_worst_start": max(
            (p["distribution_tv"] for p in per_start), default=Fraction(0)
        ),
        "expected_hamming_worst_start": max(
            (p["expected_hamming"] for p in per_start), default=Fraction(0)
        ),
        "per_start": per_start,
        "reachability": {
            "replacement_states_reachable": k_reach,
            "source_initial_count": len(initial_states),
        },
        "costs": costs,
        "any_trace_difference": any_trace_difference,
    }


def exhaustive_worst_component_errors(
    region: MealyMachine,
    candidate: Candidate,
    horizon: int,
    output_distance: DistanceFn | None = None,
) -> dict[str, Any]:
    """Worst per-step/trace discrepancy over all interface words of length T."""
    validate_machine(region)
    validate_candidate(region, candidate)
    distance = discrete_distance if output_distance is None else output_distance
    worst_step = 0
    worst_trace = 0
    worst_word: tuple[Any, ...] | None = None
    worst_start: Hashable | None = None
    any_trace_difference = False
    for s0 in region.initial:
        rep_start = candidate.initial_map[s0]
        for word in itertools.product(region.inputs, repeat=horizon):
            true_trace = trace_machine(region, s0, word)
            rep_trace = trace_machine(candidate.machine, rep_start, word)
            distances = [distance(a, b) for a, b in zip(true_trace, rep_trace)]
            trace_error = sum(distances)
            step_error = max(distances) if distances else 0
            if trace_error != 0:
                any_trace_difference = True
            if trace_error > worst_trace:
                worst_trace = trace_error
                worst_word = word
                worst_start = s0
            worst_step = max(worst_step, step_error)
    return {
        "horizon": horizon,
        "worst_step": worst_step,
        "worst_trace": worst_trace,
        "worst_word": worst_word,
        "worst_start": worst_start,
        "any_trace_difference": any_trace_difference,
        # A deterministic pair has worst-case TV 1 over arbitrary laws iff
        # there is at least one word where the output traces differ.
        "sup_law_tv": Fraction(1) if any_trace_difference else Fraction(0),
    }


# ---------------------------------------------------------------------------
# Induced input laws and cascade composition
# ---------------------------------------------------------------------------


def induced_output_law(
    machine: MealyMachine,
    horizon: int,
    external_law: InputLaw,
    name: str | None = None,
    initial_prior: Mapping[Hashable, Fraction] | None = None,
    replacement: Candidate | None = None,
) -> InputLaw:
    """Law of the output trace of ``machine`` (or a replacement) under ``external_law``."""
    validate_machine(machine)
    if replacement is not None:
        validate_candidate(machine, replacement)
    _validate_law_for_machine(external_law, machine, horizon)
    starts = tuple(machine.initial)
    if initial_prior is None:
        prior = {s0: Fraction(1, len(starts)) for s0 in starts}
    else:
        if set(initial_prior) != set(starts):
            raise ValueError("initial_prior must cover exactly machine.initial")
        if sum(initial_prior.values(), Fraction(0)) != 1:
            raise ValueError("initial_prior weights must sum to 1")
        prior = dict(initial_prior)

    weights: dict[tuple[Any, ...], Fraction] = {}
    for s0 in starts:
        source_start = s0 if replacement is None else replacement.initial_map[s0]
        run_machine = machine if replacement is None else replacement.machine
        for word, p in external_law.weights.items():
            if p == 0:
                continue
            out = trace_machine(run_machine, source_start, word)
            weights[out] = weights.get(out, Fraction(0)) + prior[s0] * p
    label = name or f"induced_output_T{horizon}"
    return InputLaw(label, weights)


def compose_cascade(
    up: MealyMachine,
    down: MealyMachine,
    name: str | None = None,
) -> MealyMachine:
    """Exact composite Mealy machine ``down o up`` (upstream output -> downstream input)."""
    validate_machine(up)
    validate_machine(down)
    if tuple(up.outputs) != tuple(down.inputs):
        raise ValueError(
            f"cascade alphabet mismatch: up.outputs={up.outputs!r} vs down.inputs={down.inputs!r}"
        )
    states = tuple((s1, s2) for s1 in up.states for s2 in down.states)
    inputs = tuple(up.inputs)
    outputs = tuple(down.outputs)
    transition: dict[tuple[Any, Any], Any] = {}
    output: dict[tuple[Any, Any], Any] = {}
    for s1 in up.states:
        for s2 in down.states:
            for x in up.inputs:
                y = up.output[(s1, x)]
                transition[((s1, s2), x)] = (
                    up.transition[(s1, x)],
                    down.transition[(s2, y)],
                )
                output[((s1, s2), x)] = down.output[(s2, y)]
    initial = tuple((s1, s2) for s1 in up.initial for s2 in down.initial)
    machine = MealyMachine(
        name=name or f"{down.name}_after_{up.name}",
        states=states,
        inputs=inputs,
        outputs=outputs,
        transition=transition,
        output=output,
        initial=initial,
    )
    validate_machine(machine)
    return machine


def compose_candidate(
    up_base: MealyMachine,
    up_cand: Candidate,
    down_base: MealyMachine,
    down_cand: Candidate,
    name: str,
) -> tuple[MealyMachine, Candidate]:
    """Return the true cascade machine and the matched composite replacement."""
    validate_candidate(up_base, up_cand)
    validate_candidate(down_base, down_cand)
    if tuple(up_base.outputs) != tuple(down_base.inputs):
        raise ValueError("cascade component alphabets do not match")
    if tuple(up_cand.machine.outputs) != tuple(down_cand.machine.inputs):
        raise ValueError("cascade replacement alphabets do not match")
    composite_base = compose_cascade(up_base, down_base, name=f"{name}_base")
    composite_rep_machine = compose_cascade(
        up_cand.machine, down_cand.machine, name=f"{name}_rep_machine"
    )
    initial_map: dict[Any, Any] = {}
    for s1 in up_base.initial:
        for s2 in down_base.initial:
            initial_map[(s1, s2)] = (
                up_cand.initial_map[s1],
                down_cand.initial_map[s2],
            )
    composite_cand = Candidate(
        name=f"{name}_candidate",
        machine=composite_rep_machine,
        initial_map=initial_map,
    )
    validate_candidate(composite_base, composite_cand)
    return composite_base, composite_cand


# ---------------------------------------------------------------------------
# Exact single-symbol perturbation amplification constant A_T
# ---------------------------------------------------------------------------


def amplification_constant(
    machine: MealyMachine,
    horizon: int,
    initial_states: Sequence[Hashable] | None = None,
) -> int:
    """Max output-trace Hamming distance between input words differing at one step."""
    validate_machine(machine)
    if horizon < 1:
        raise ValueError("horizon must be >= 1 for amplification_constant")
    starts = tuple(machine.initial if initial_states is None else initial_states)
    best = 0
    for start in starts:
        words = list(itertools.product(machine.inputs, repeat=horizon))
        traces = {
            word: trace_machine(machine, start, word) for word in words
        }
        for word in words:
            base_trace = traces[word]
            for j in range(horizon):
                for alt in machine.inputs:
                    if alt == word[j]:
                        continue
                    neighbor = word[:j] + (alt,) + word[j + 1 :]
                    distance = sum(
                        discrete_distance(a, b)
                        for a, b in zip(base_trace, traces[neighbor])
                    )
                    if distance > best:
                        best = distance
    return best


def amplification_report(
    machine: MealyMachine,
    horizon: int,
    initial_states: Sequence[Hashable] | None = None,
) -> dict[str, Any]:
    """A_T plus an attaining pair of input words and their output traces."""
    validate_machine(machine)
    if horizon < 1:
        raise ValueError("horizon must be >= 1")
    starts = tuple(machine.initial if initial_states is None else initial_states)
    best = 0
    witness: dict[str, Any] | None = None
    influence = [0] * horizon
    for start in starts:
        words = list(itertools.product(machine.inputs, repeat=horizon))
        traces = {word: trace_machine(machine, start, word) for word in words}
        for word in words:
            base_trace = traces[word]
            for j in range(horizon):
                for alt in machine.inputs:
                    if alt == word[j]:
                        continue
                    neighbor = word[:j] + (alt,) + word[j + 1 :]
                    distance = sum(
                        discrete_distance(a, b)
                        for a, b in zip(base_trace, traces[neighbor])
                    )
                    if distance > influence[j]:
                        influence[j] = distance
                    if distance > best:
                        best = distance
                        witness = {
                            "initial_state": start,
                            "word": word,
                            "neighbor": neighbor,
                            "coordinate": j,
                            "trace": base_trace,
                            "neighbor_trace": traces[neighbor],
                            "distance": distance,
                        }
    return {
        "horizon": horizon,
        "amplification_constant": best,
        "influence_by_coordinate": tuple(influence),
        "witness": witness,
    }


# ---------------------------------------------------------------------------
# Product / reuse helpers
# ---------------------------------------------------------------------------


def product_machine(
    machines: Sequence[MealyMachine],
    name: str,
) -> MealyMachine:
    """Synchronous product of machines with flat tuple alphabets and additive metric."""
    if not machines:
        raise ValueError("product_machine requires at least one machine")
    for machine in machines:
        validate_machine(machine)
    states = tuple(itertools.product(*(m.states for m in machines)))
    inputs = tuple(itertools.product(*(m.inputs for m in machines)))
    outputs = tuple(itertools.product(*(m.outputs for m in machines)))
    transition: dict[tuple[Any, Any], Any] = {}
    output: dict[tuple[Any, Any], Any] = {}
    for state_tuple in states:
        for input_tuple in inputs:
            transition[(state_tuple, input_tuple)] = tuple(
                m.transition[(s, a)]
                for m, s, a in zip(machines, state_tuple, input_tuple)
            )
            output[(state_tuple, input_tuple)] = tuple(
                m.output[(s, a)]
                for m, s, a in zip(machines, state_tuple, input_tuple)
            )
    initial = tuple(itertools.product(*(m.initial for m in machines)))
    result = MealyMachine(
        name=name,
        states=states,
        inputs=inputs,
        outputs=outputs,
        transition=transition,
        output=output,
        initial=initial,
    )
    validate_machine(result)
    return result


def product_candidate(
    base_machines: Sequence[MealyMachine],
    candidates: Sequence[Candidate],
    name: str,
) -> tuple[MealyMachine, Candidate]:
    """Product base machine and product replacement with matched initial map."""
    if len(base_machines) != len(candidates):
        raise ValueError("base_machines and candidates length mismatch")
    for base, cand in zip(base_machines, candidates):
        validate_candidate(base, cand)
    base_product = product_machine(base_machines, name=f"{name}_base")
    rep_product_machine = product_machine(
        [cand.machine for cand in candidates], name=f"{name}_rep_machine"
    )
    initial_map: dict[Any, Any] = {}
    for source_tuple in itertools.product(*(b.initial for b in base_machines)):
        initial_map[source_tuple] = tuple(
            cand.initial_map[s0]
            for cand, s0 in zip(candidates, source_tuple)
        )
    rep_candidate = Candidate(
        name=f"{name}_candidate",
        machine=rep_product_machine,
        initial_map=initial_map,
    )
    validate_candidate(base_product, rep_candidate)
    return base_product, rep_candidate


def identity_candidate(region: MealyMachine, name: str | None = None) -> Candidate:
    """The exact region as a Candidate (zero error)."""
    return Candidate(
        name=name or f"identity_{region.name}",
        machine=MealyMachine(
            name=f"{region.name}_identity",
            states=tuple(region.states),
            inputs=tuple(region.inputs),
            outputs=tuple(region.outputs),
            transition=dict(region.transition),
            output=dict(region.output),
            initial=(region.initial[0],),
        ),
        initial_map={s0: s0 for s0 in region.initial},
    )


# ---------------------------------------------------------------------------
# Feedback helpers (Environment convention)
# ---------------------------------------------------------------------------


def coupled_interface_trace(
    region: MealyMachine,
    env: Environment,
    s0: Hashable,
    q0: Hashable,
    word: Sequence[Hashable],
    replacement: Candidate | None = None,
) -> tuple[tuple[Any, ...], tuple[Any, ...], tuple[Any, ...]]:
    """Return ``(interface_x, component_y, external_z)`` traces of a coupled run."""
    validate_machine(region)
    validate_environment(env)
    if replacement is None:
        machine = region
        start = s0
    else:
        validate_candidate(region, replacement)
        machine = replacement.machine
        start = replacement.initial_map[s0]
    state = start
    q = q0
    xs: list[Any] = []
    ys: list[Any] = []
    zs: list[Any] = []
    for u in word:
        x = env.interface_output[(q, u)]
        y = machine.output[(state, x)]
        z = env.observation[(q, u, y)]
        xs.append(x)
        ys.append(y)
        zs.append(z)
        state = machine.transition[(state, x)]
        q = env.transition[(q, u, y)]
    return tuple(xs), tuple(ys), tuple(zs)


def closed_loop_trace_distribution(
    region: MealyMachine,
    env: Environment,
    horizon: int,
    external_law: InputLaw,
    trace_kind: str = "z",
    replacement: Candidate | None = None,
    initial_prior: Mapping[tuple[Hashable, Hashable], Fraction] | None = None,
) -> dict[tuple[Any, ...], Fraction]:
    """Exact distribution of ``x`` / ``y`` / ``z`` trace in a closed loop."""
    if trace_kind not in {"x", "y", "z"}:
        raise ValueError("trace_kind must be 'x', 'y' or 'z'")
    if replacement is not None:
        validate_candidate(region, replacement)
    pairs = tuple((s0, q0) for s0 in region.initial for q0 in env.initial)
    if initial_prior is None:
        prior = {pair: Fraction(1, len(pairs)) for pair in pairs}
    else:
        if set(initial_prior) != set(pairs):
            raise ValueError("initial_prior must cover exactly declared start pairs")
        if sum(initial_prior.values(), Fraction(0)) != 1:
            raise ValueError("initial_prior weights must sum to 1")
        prior = dict(initial_prior)
    dist: dict[tuple[Any, ...], Fraction] = {}
    for (s0, q0) in pairs:
        for word, p in external_law.weights.items():
            if len(word) != horizon:
                raise ValueError("external law horizon mismatch")
            if p == 0:
                continue
            xs, ys, zs = coupled_interface_trace(
                region, env, s0, q0, word, replacement=replacement
            )
            trace = {"x": xs, "y": ys, "z": zs}[trace_kind]
            dist[trace] = dist.get(trace, Fraction(0)) + prior[(s0, q0)] * p
    return dist


def closed_loop_interface_law(
    region: MealyMachine,
    env: Environment,
    horizon: int,
    external_law: InputLaw,
    name: str | None = None,
    replacement: Candidate | None = None,
    initial_prior: Mapping[tuple[Hashable, Hashable], Fraction] | None = None,
) -> InputLaw:
    """Law of the interface input trace induced by the closed loop."""
    dist = closed_loop_trace_distribution(
        region,
        env,
        horizon,
        external_law,
        trace_kind="x",
        replacement=replacement,
        initial_prior=initial_prior,
    )
    return InputLaw(
        name=name or f"closed_loop_interface_T{horizon}",
        weights={word: p for word, p in dist.items() if p != 0},
    )


__all__ = [
    "additive_nested_distance",
    "amplification_constant",
    "amplification_report",
    "closed_loop_interface_law",
    "closed_loop_trace_distribution",
    "compose_candidate",
    "compose_cascade",
    "evaluate_candidate_on_law",
    "evaluate_closed_loop",
    "exhaustive_worst_component_errors",
    "identity_candidate",
    "induced_output_law",
    "product_candidate",
    "product_machine",
    "reachable_machine_states",
    "trace_machine",
]
