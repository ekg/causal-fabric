"""Exact deterministic boundary-process theory for Round 5 lane 3.

Scope
-----
All objects here are finite deterministic Mealy regions, finite partial trace
automata (regular prefix-closed boundary-input languages), and deterministic
Round-4-style environments.  Every cost, distribution, and search result is an
exact integer/rational finite computation (no floating point or SVD).

The module defines:

* ``TraceAutomaton``: a finite partial deterministic generator of a
  prefix-closed boundary-input language ``L(G)``;
* per-time alphabet projection ``A_t(L)`` and its Cartesian product language
  ``P_T(L)`` (the "alphabet abstraction");
* exact trace-restricted validity / minimum layered realization / stationary
  realization and trace-restricted quotients;
* exhaustive exact solvers used on the small lane-3 fixtures (the general
  minimum compatible-cover problem is NP-hard, inherited from Round 4 lane 2);
* coupled emitted-trace and per-time alphabet abstractions for output-dependent
  environments (Round 4 ``Environment``);
* finite product/shuffle language helpers;
* exact rational input-law output-word distributions for the distributional
  scope separation.

The theorem proofs are in ``notes.md``; ``checker.py`` writes deterministic
``results.json``.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from typing import Any, Hashable, Iterable, Mapping, Sequence

from experiments.contextual_theory.model import (
    Environment,
    LayeredTransducer,
    MealyMachine,
    ceil_log2,
    check_stationary_replacement,
    couple,
    minimize_mealy,
    reach_layers,
    validate_layered,
    validate_machine,
)


# ---------------------------------------------------------------------------
# Partial deterministic trace generator
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class TraceAutomaton:
    """Finite partial deterministic generator of boundary-input traces.

    ``transition[(q, a)] = q'`` means a boundary symbol ``a`` may be read in
    state ``q`` and moves to ``q'``.  A finite word ``a_0...a_{k-1}`` is in
    ``L(G)`` iff there exists ``q_0 in initial`` along which every transition
    is defined.  States are not accepting/non-accepting: the language is
    prefix-closed by construction.
    """

    name: str
    states: tuple[Hashable, ...]
    alphabet: tuple[Hashable, ...]
    transition: Mapping[tuple[Hashable, Hashable], Hashable]
    initial: tuple[Hashable, ...]

    def enabled(self, state: Hashable) -> tuple[Hashable, ...]:
        return tuple(a for a in self.alphabet if (state, a) in self.transition)


def validate_trace_automaton(gen: TraceAutomaton) -> None:
    if not gen.states or not gen.alphabet or not gen.initial:
        raise ValueError(f"{gen.name}: states, alphabet and initial must be nonempty")
    states = set(gen.states)
    alphabet = set(gen.alphabet)
    if len(states) != len(gen.states) or len(alphabet) != len(gen.alphabet):
        raise ValueError(f"{gen.name}: duplicate states or alphabet symbols")
    if not set(gen.initial) <= states:
        raise ValueError(f"{gen.name}: initial states must be in states")
    for (q, a), q2 in gen.transition.items():
        if q not in states or a not in alphabet or q2 not in states:
            raise ValueError(f"{gen.name}: invalid transition ({q!r},{a!r})->{q2!r}")


def trace_end_states_by_word(
    gen: TraceAutomaton,
    horizon: int,
) -> dict[tuple[Hashable, ...], frozenset[Hashable]]:
    """All words of length <= horizon and their possible ending states."""
    validate_trace_automaton(gen)
    if horizon < 0:
        raise ValueError("horizon must be nonnegative")
    by_len: dict[tuple[Hashable, ...], frozenset[Hashable]] = {
        (): frozenset(gen.initial)
    }
    frontier: dict[tuple[Hashable, ...], frozenset[Hashable]] = dict(by_len)
    for _ in range(horizon):
        nxt: dict[tuple[Hashable, ...], set[Hashable]] = {}
        for word, qs in frontier.items():
            for q in qs:
                for a in gen.enabled(q):
                    nw = word + (a,)
                    nxt.setdefault(nw, set()).add(gen.transition[(q, a)])
        frontier = {w: frozenset(qs) for w, qs in nxt.items()}
        by_len.update(frontier)
        if not frontier:
            break
    return by_len


def trace_words(gen: TraceAutomaton, horizon: int) -> set[tuple[Hashable, ...]]:
    """Set of allowed boundary words of length <= horizon."""
    return set(trace_end_states_by_word(gen, horizon))


def trace_words_at_depth(
    gen: TraceAutomaton,
    horizon: int,
) -> list[set[tuple[Hashable, ...]]]:
    by_word = trace_end_states_by_word(gen, horizon)
    layers: list[set[tuple[Hashable, ...]]] = [set() for _ in range(horizon + 1)]
    for word in by_word:
        layers[len(word)].add(word)
    return layers


def per_time_alphabets(
    gen: TraceAutomaton,
    horizon: int,
) -> tuple[tuple[Hashable, ...], ...]:
    """A_t(L) = {a : exists u in L of length t with u a in L}, t=0..horizon-1."""
    by_word = trace_end_states_by_word(gen, horizon)
    result: list[tuple[Hashable, ...]] = []
    for t in range(horizon):
        symbols = {
            word[t]
            for word in by_word
            if len(word) > t
        }
        result.append(tuple(a for a in gen.alphabet if a in symbols))
    return tuple(result)


def projection_words(
    gen: TraceAutomaton,
    horizon: int,
) -> set[tuple[Hashable, ...]]:
    """P_T(L) = all words up to T respecting each per-time alphabet A_t(L)."""
    schedule = per_time_alphabets(gen, horizon)
    words: set[tuple[Hashable, ...]] = {()}
    frontier: set[tuple[Hashable, ...]] = {()}
    for t in range(horizon):
        if not schedule[t]:
            break
        nxt = {w + (a,) for w in frontier for a in schedule[t]}
        words.update(nxt)
        frontier = nxt
    return words


def projection_equal(gen: TraceAutomaton, horizon: int) -> bool:
    return trace_words(gen, horizon) == projection_words(gen, horizon)


def alphabet_abstraction_automaton(
    gen: TraceAutomaton,
    horizon: int,
) -> TraceAutomaton:
    """Layer-clocked generator whose language is exactly P_T(L(G))."""
    schedule = per_time_alphabets(gen, horizon)
    states = tuple(range(horizon + 1))
    transition: dict[tuple[Hashable, Hashable], Hashable] = {}
    for t in range(horizon):
        for a in schedule[t]:
            transition[(t, a)] = t + 1
    return TraceAutomaton(
        name=f"{gen.name}/alphabet-abstraction-T{horizon}",
        states=states,
        alphabet=gen.alphabet,
        transition=transition,
        initial=(0,),
    )


# ---------------------------------------------------------------------------
# Minimal generator constructions used by fixtures and exactness checks
# ---------------------------------------------------------------------------


def full_automaton(
    alphabet: Sequence[Hashable],
    name: str = "full",
) -> TraceAutomaton:
    alphabet = tuple(alphabet)
    transition = {(0, a): 0 for a in alphabet}
    return TraceAutomaton(name, (0,), alphabet, transition, (0,))


def constant_stream_automaton(
    alphabet: Sequence[Hashable],
    name: str = "constant-streams",
) -> TraceAutomaton:
    """Language of prefixes of constant streams {a^infinity : a in alphabet}."""
    alphabet = tuple(alphabet)
    start = ("start",)
    states = (start,) + tuple(("const", a) for a in alphabet)
    transition: dict[tuple[Hashable, Hashable], Hashable] = {}
    for a in alphabet:
        c = ("const", a)
        transition[(start, a)] = c
        transition[(c, a)] = c
    return TraceAutomaton(name, states, alphabet, transition, (start,))


def alternating_automaton(
    alphabet: Sequence[Hashable] = (0, 1),
    name: str = "alternating-two-phases",
) -> TraceAutomaton:
    """Prefixes of alternating streams, both phases (for binary alphabet)."""
    alphabet = tuple(alphabet)
    if len(alphabet) != 2:
        raise ValueError("alternating_automaton expects a two-symbol alphabet")
    start = ("start",)
    states = (start,) + tuple(("last", a) for a in alphabet)
    transition: dict[tuple[Hashable, Hashable], Hashable] = {}
    for a in alphabet:
        transition[(start, a)] = ("last", a)
    for a in alphabet:
        b = alphabet[1] if a == alphabet[0] else alphabet[0]
        transition[(("last", a), b)] = ("last", b)
    return TraceAutomaton(name, states, alphabet, transition, (start,))


def periodic_stream_automaton(
    symbols: Sequence[Hashable],
    name: str = "periodic-stream",
) -> TraceAutomaton:
    """Prefixes of the single periodic infinite stream ``symbols``."""
    symbols = tuple(symbols)
    if not symbols:
        raise ValueError("periodic stream must be nonempty")
    alphabet = tuple(dict.fromkeys(symbols))
    period = len(symbols)
    states = tuple(range(period))
    transition = {(t, symbols[t]): (t + 1) % period for t in range(period)}
    return TraceAutomaton(name, states, alphabet, transition, (0,))


def trie_automaton(
    name: str,
    words: Iterable[tuple[Hashable, ...]],
    alphabet: Sequence[Hashable],
) -> TraceAutomaton:
    """Prefix-closed finite language as a trie of prefix states."""
    word_set = set(words)
    if () not in word_set:
        raise ValueError("trie language must contain the empty word")
    alphabet = tuple(alphabet)
    states = tuple(sorted(word_set, key=lambda w: (len(w), repr(w))))
    transition: dict[tuple[Hashable, Hashable], Hashable] = {}
    for w in states:
        for a in alphabet:
            w2 = w + (a,)
            if w2 in word_set:
                transition[(w, a)] = w2
    return TraceAutomaton(name, states, alphabet, transition, ((),))


def all_prefix_closed_languages(
    alphabet: Sequence[Hashable],
    depth: int,
) -> list[frozenset[tuple[Hashable, ...]]]:
    """All prefix-closed sublanguages of alphabet^{<= depth} containing () ."""
    alphabet = tuple(alphabet)
    nonempty: list[tuple[Hashable, ...]] = []
    for length in range(1, depth + 1):
        nonempty.extend(product(alphabet, repeat=length))
    result: list[frozenset[tuple[Hashable, ...]]] = []
    for mask in range(1 << len(nonempty)):
        words = {()}
        for i, w in enumerate(nonempty):
            if mask & (1 << i):
                words.add(w)
        ok = True
        for w in words:
            for k in range(len(w)):
                if w[:k] not in words:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            result.append(frozenset(words))
    return result


def product_automaton(g1: TraceAutomaton, g2: TraceAutomaton) -> TraceAutomaton:
    """Synchronous product over tuple alphabet (a1, a2)."""
    validate_trace_automaton(g1)
    validate_trace_automaton(g2)
    states = tuple((q1, q2) for q1 in g1.states for q2 in g2.states)
    alphabet = tuple((a1, a2) for a1 in g1.alphabet for a2 in g2.alphabet)
    transition: dict[tuple[Hashable, Hashable], Hashable] = {}
    for q1 in g1.states:
        for q2 in g2.states:
            for a1 in g1.enabled(q1):
                for a2 in g2.enabled(q2):
                    transition[((q1, q2), (a1, a2))] = (
                        g1.transition[(q1, a1)],
                        g2.transition[(q2, a2)],
                    )
    initial = tuple((q1, q2) for q1 in g1.initial for q2 in g2.initial)
    return TraceAutomaton(
        f"({g1.name})x({g2.name})",
        states,
        alphabet,
        transition,
        initial,
    )


# ---------------------------------------------------------------------------
# Reachable prefix pairs and exact trace-restricted validity
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class PrefixPairLayer:
    """Reachable (region state, generator state) pairs grouped by word.

    Keys are ``(s0, word)``; the region state after ``word`` from ``s0`` is
    fixed, while a word may end in several generator states when the generator
    has multiple initial states (or later if extended).  ``pairs`` maps each key
    to the reachable ``(region_state, generator_state)`` pairs after that word.
    """

    prefixes: tuple[Mapping[tuple[Hashable, tuple[Hashable, ...]], tuple[tuple[Hashable, Hashable], ...]], ...]
    words_by_depth: tuple[tuple[tuple[Hashable, ...], ...], ...]


def trace_prefix_layers(
    region: MealyMachine,
    gen: TraceAutomaton,
    horizon: int,
) -> PrefixPairLayer:
    validate_machine(region)
    validate_trace_automaton(gen)
    if horizon < 0:
        raise ValueError("horizon must be nonnegative")
    if tuple(gen.alphabet) != tuple(region.inputs):
        raise ValueError("trace generator alphabet must equal region inputs")
    end_states = trace_end_states_by_word(gen, horizon)
    words_by_depth: list[list[tuple[Hashable, ...]]] = [
        [] for _ in range(horizon + 1)
    ]
    for word in end_states:
        words_by_depth[len(word)].append(word)
    for layer in words_by_depth:
        layer.sort(key=repr)
    prefixes: list[dict[tuple[Hashable, tuple[Hashable, ...]], tuple[tuple[Hashable, Hashable], ...]]] = [
        {} for _ in range(horizon + 1)
    ]
    for word, qs in end_states.items():
        t = len(word)
        for s0 in region.initial:
            s = s0
            for a in word:
                s = region.transition[(s, a)]
            prefixes[t][(s0, word)] = tuple((s, q) for q in sorted(qs, key=repr))
    return PrefixPairLayer(
        prefixes=tuple(prefixes),
        words_by_depth=tuple(tuple(layer) for layer in words_by_depth),
    )


def _trace_valid_stationary_fast(
    region: MealyMachine,
    gen: TraceAutomaton,
    replacement: MealyMachine,
    initial_map: Mapping[Hashable, Hashable],
) -> bool:
    """Exact validity of a total stationary replacement on all words in L(G)."""
    for s0 in region.initial:
        if s0 not in initial_map:
            raise ValueError("initial_map must cover region initial states")
        if initial_map[s0] not in replacement.states:
            raise ValueError("initial_map target must be a replacement state")
    seen: set[tuple[Hashable, Hashable, Hashable]] = set()
    queue: deque[tuple[Hashable, Hashable, Hashable]] = deque()
    for s0 in region.initial:
        u0 = initial_map[s0]
        for q0 in gen.initial:
            triple = (s0, q0, u0)
            if triple not in seen:
                seen.add(triple)
                queue.append(triple)
    while queue:
        s, q, u = queue.popleft()
        for a in gen.enabled(q):
            if region.output[(s, a)] != replacement.output[(u, a)]:
                return False
            triple = (
                region.transition[(s, a)],
                gen.transition[(q, a)],
                replacement.transition[(u, a)],
            )
            if triple not in seen:
                seen.add(triple)
                queue.append(triple)
    return True


def trace_restricted_valid_stationary(
    region: MealyMachine,
    gen: TraceAutomaton,
    replacement: MealyMachine,
    initial_map: Mapping[Hashable, Hashable],
) -> tuple[bool, tuple[Hashable, ...] | None]:
    """Exact stationary validity with a shortest counterexample word."""
    for s0 in region.initial:
        if s0 not in initial_map:
            raise ValueError("initial_map must cover region initial states")
        if initial_map[s0] not in replacement.states:
            raise ValueError("initial_map target must be a replacement state")
    seen: set[tuple[Hashable, Hashable, Hashable]] = set()
    queue: deque[tuple[Hashable, Hashable, Hashable, tuple[Hashable, ...]]] = deque()
    for s0 in region.initial:
        u0 = initial_map[s0]
        for q0 in gen.initial:
            triple = (s0, q0, u0)
            if triple not in seen:
                seen.add(triple)
                queue.append((s0, q0, u0, ()))
    while queue:
        s, q, u, word = queue.popleft()
        for a in gen.enabled(q):
            if region.output[(s, a)] != replacement.output[(u, a)]:
                return False, word + (a,)
            triple = (
                region.transition[(s, a)],
                gen.transition[(q, a)],
                replacement.transition[(u, a)],
            )
            if triple not in seen:
                seen.add(triple)
                queue.append((
                    region.transition[(s, a)],
                    gen.transition[(q, a)],
                    replacement.transition[(u, a)],
                    word + (a,),
                ))
    return True, None


def reachable_replacement_states_stationary(
    region: MealyMachine,
    gen: TraceAutomaton,
    replacement: MealyMachine,
    initial_map: Mapping[Hashable, Hashable],
) -> frozenset[Hashable]:
    reached: set[Hashable] = set()
    seen: set[tuple[Hashable, Hashable, Hashable]] = set()
    stack: list[tuple[Hashable, Hashable, Hashable]] = []
    for s0 in region.initial:
        u0 = initial_map[s0]
        for q0 in gen.initial:
            triple = (s0, q0, u0)
            if triple not in seen:
                seen.add(triple)
                stack.append(triple)
    while stack:
        s, q, u = stack.pop()
        reached.add(u)
        for a in gen.enabled(q):
            triple = (
                region.transition[(s, a)],
                gen.transition[(q, a)],
                replacement.transition[(u, a)],
            )
            if triple not in seen:
                seen.add(triple)
                stack.append(triple)
    return frozenset(reached)


def trace_restricted_valid_layered(
    region: MealyMachine,
    gen: TraceAutomaton,
    layered: LayeredTransducer,
    initial_map: Mapping[Hashable, Hashable],
    horizon: int | None = None,
) -> tuple[bool, tuple[Hashable, ...] | None]:
    """Exact layered validity on all words of L(G) of length <= horizon."""
    validate_machine(region)
    validate_trace_automaton(gen)
    validate_layered(layered)
    if tuple(layered.inputs) != tuple(region.inputs) or tuple(layered.outputs) != tuple(region.outputs):
        raise ValueError("layered replacement must share region alphabets/order")
    if tuple(gen.alphabet) != tuple(region.inputs):
        raise ValueError("trace generator alphabet must equal region inputs")
    T = layered.horizon if horizon is None else horizon
    if T < 0 or T > layered.horizon:
        raise ValueError("invalid comparison horizon")
    for s0 in region.initial:
        if s0 not in initial_map:
            raise ValueError("initial_map must cover region initial states")
        if initial_map[s0] not in layered.layers[0]:
            raise ValueError("initial_map must land in layer 0")
    if T == 0:
        return True, None
    queue: deque[tuple[int, Hashable, Hashable, Hashable, tuple[Hashable, ...]]] = deque()
    seen: set[tuple[int, Hashable, Hashable, Hashable]] = set()
    for s0 in region.initial:
        u0 = initial_map[s0]
        for q0 in gen.initial:
            key = (0, s0, q0, u0)
            if key not in seen:
                seen.add(key)
                queue.append((0, s0, q0, u0, ()))
    while queue:
        t, s, q, u, word = queue.popleft()
        if t >= T:
            continue
        for a in gen.enabled(q):
            if region.output[(s, a)] != layered.output[(t, u, a)]:
                return False, word + (a,)
            if t + 1 >= T:
                continue
            key = (
                t + 1,
                region.transition[(s, a)],
                gen.transition[(q, a)],
                layered.transition[(t, u, a)],
            )
            if key not in seen:
                seen.add(key)
                queue.append((
                    t + 1,
                    region.transition[(s, a)],
                    gen.transition[(q, a)],
                    layered.transition[(t, u, a)],
                    word + (a,),
                ))
    return True, None


def layered_reachable_counts_trace(
    region: MealyMachine,
    gen: TraceAutomaton,
    layered: LayeredTransducer,
    initial_map: Mapping[Hashable, Hashable],
    horizon: int | None = None,
) -> tuple[int, ...]:
    """Number of distinct replacement states reachable at each layer under L."""
    T = layered.horizon if horizon is None else horizon
    if T < 0 or T > layered.horizon:
        raise ValueError("invalid horizon")
    current: set[tuple[Hashable, Hashable, Hashable]] = set()
    for s0 in region.initial:
        u0 = initial_map[s0]
        for q0 in gen.initial:
            current.add((s0, q0, u0))
    counts: list[int] = []
    for t in range(T + 1):
        counts.append(len({u for (_, _, u) in current}))
        if t == T:
            break
        nxt: set[tuple[Hashable, Hashable, Hashable]] = set()
        for s, q, u in current:
            for a in gen.enabled(q):
                nxt.add((
                    region.transition[(s, a)],
                    gen.transition[(q, a)],
                    layered.transition[(t, u, a)],
                ))
        current = nxt
    return tuple(counts)


# ---------------------------------------------------------------------------
# Exact search for minimum layered realization on a trace language
# ---------------------------------------------------------------------------


def _canonical_assignments(
    keys: Sequence[tuple[Hashable, tuple[Hashable, ...]]],
    cap: int,
) -> list[dict[tuple[Hashable, tuple[Hashable, ...]], int]]:
    """All assignments of keys to <=cap states, first key fixed to 0."""
    ordered = sorted(keys, key=repr)
    if not ordered:
        return [{}]
    if cap == 1:
        return [{k: 0 for k in ordered}]
    if len(ordered) == 1:
        return [{ordered[0]: 0}]
    result: list[dict[tuple[Hashable, tuple[Hashable, ...]], int]] = []
    for rest in product(range(cap), repeat=len(ordered) - 1):
        assign = {ordered[0]: 0}
        assign.update(zip(ordered[1:], rest))
        result.append(assign)
    return result


@dataclass
class _AssignmentCheck:
    valid: bool
    requirements: dict[tuple[int, int, Hashable], tuple[Hashable, int]]
    conflict: dict[str, Any] | None
    representative: dict[tuple[int, int, Hashable], tuple[Hashable, tuple[Hashable, ...]]]


def _check_layered_assignments(
    region: MealyMachine,
    gen: TraceAutomaton,
    layers: PrefixPairLayer,
    horizon: int,
    assignments: Sequence[Mapping[tuple[Hashable, tuple[Hashable, ...]], int]],
) -> _AssignmentCheck:
    requirements: dict[tuple[int, int, Hashable], tuple[Hashable, int]] = {}
    representative: dict[tuple[int, int, Hashable], tuple[Hashable, tuple[Hashable, ...]]] = {}
    for t in range(horizon):
        for key, sid in assignments[t].items():
            s0, word = key
            for (s, q) in layers.prefixes[t][key]:
                for a in gen.enabled(q):
                    b = region.output[(s, a)]
                    succ_key = (s0, word + (a,))
                    succ_sid = assignments[t + 1].get(succ_key, 0)
                    req_key = (t, sid, a)
                    value = (b, succ_sid)
                    prev = requirements.get(req_key)
                    if prev is not None and prev != value:
                        return _AssignmentCheck(
                            valid=False,
                            requirements=requirements,
                            conflict={
                                "layer": t,
                                "state": sid,
                                "symbol": repr(a),
                                "first_prefix": repr(representative[req_key]),
                                "second_prefix": repr(key),
                                "first_required": [repr(prev[0]), prev[1]],
                                "second_required": [repr(value[0]), value[1]],
                            },
                            representative=representative,
                        )
                    requirements[req_key] = value
                    representative.setdefault(req_key, key)
    return _AssignmentCheck(True, requirements, None, representative)


def _build_layered_machine(
    region: MealyMachine,
    horizon: int,
    cap: int,
    assignments: Sequence[Mapping[tuple[Hashable, tuple[Hashable, ...]], int]],
    requirements: Mapping[tuple[int, int, Hashable], tuple[Hashable, int]],
) -> tuple[LayeredTransducer, dict[Hashable, Hashable]]:
    states_by_layer = tuple(
        tuple(range(cap)) if t < horizon else (0,)
        for t in range(horizon + 1)
    )
    transition: dict[tuple[int, Hashable, Hashable], Hashable] = {}
    output: dict[tuple[int, Hashable, Hashable], Hashable] = {}
    default_output = region.outputs[0]
    for t in range(horizon):
        for u in states_by_layer[t]:
            for a in region.inputs:
                req = requirements.get((t, u, a))
                if req is None:
                    b = default_output
                    succ = 0
                else:
                    b, succ = req
                output[(t, u, a)] = b
                transition[(t, u, a)] = 0 if t == horizon - 1 else succ
    initial_map = {
        s0: assignments[0][(s0, ())]
        for s0 in region.initial
    }
    initial_states = tuple(sorted(set(initial_map.values()), key=repr))
    trans = LayeredTransducer(
        name=f"{region.name}/trace-layered-cap{cap}-T{horizon}",
        inputs=region.inputs,
        outputs=region.outputs,
        layers=states_by_layer,
        transition=transition,
        output=output,
        initial=initial_states,
    )
    validate_layered(trans)
    return trans, initial_map


def exact_layered_minimal_realization(
    region: MealyMachine,
    gen: TraceAutomaton,
    horizon: int,
) -> dict[str, Any]:
    """Exact minimum max-layer-state layered realization valid on L(G)_T.

    Searches cap=1..|region.states| with exhaustive canonical prefix-state
    assignments.  ``min_max_states`` is exact; among valid assignments at that
    cap the minimum table-state sum is reported.  The identity region viewed as
    a layered machine gives the upper bound |region.states|.
    """
    validate_machine(region)
    validate_trace_automaton(gen)
    layers = trace_prefix_layers(region, gen, horizon)
    keys_by_layer = [
        sorted(layers.prefixes[t].keys(), key=repr)
        for t in range(horizon + 1)
    ]
    lower_bound_witness: dict[str, Any] | None = None
    max_cap = len(region.states)
    for cap in range(1, max_cap + 1):
        assignments_by_layer = [
            _canonical_assignments(keys_by_layer[t], cap)
            for t in range(horizon)
        ]
        terminal_assignment = {k: 0 for k in keys_by_layer[horizon]}
        valid_results: list[
            tuple[tuple[int, ...], int, list[dict[tuple[Hashable, tuple[Hashable, ...]], int]], _AssignmentCheck]
        ] = []
        conflict_for_cap: dict[str, Any] | None = None
        # Enumerate layer assignments jointly; terminal layer is a single sink.
        combos: Iterable[tuple[dict[tuple[Hashable, tuple[Hashable, ...]], int], ...]]
        combos = product(*assignments_by_layer) if assignments_by_layer else [()]
        for combo in combos:
            assignments = list(combo) + [terminal_assignment]
            check = _check_layered_assignments(
                region, gen, layers, horizon, assignments
            )
            if not check.valid:
                if cap == 1 and conflict_for_cap is None:
                    conflict_for_cap = check.conflict
                continue
            used = []
            for t in range(horizon):
                used.append(len(set(assignments[t].values())) if assignments[t] else 0)
            used.append(1 if assignments[horizon] else 0)
            max_used = max(used) if used else 0
            valid_results.append((tuple(used), sum(used), assignments, check))
        if valid_results:
            # Max used must equal cap if all smaller caps were infeasible.
            valid_results.sort(key=lambda item: (item[1], repr(item[0])))
            used_counts, table_states, assignments, check = valid_results[0]
            trans, initial_map = _build_layered_machine(
                region, horizon, cap, assignments, check.requirements
            )
            ok, cex = trace_restricted_valid_layered(
                region, gen, trans, initial_map, horizon
            )
            if not ok:
                raise AssertionError(f"constructed layered witness invalid: {cex}")
            reached_counts = layered_reachable_counts_trace(
                region, gen, trans, initial_map, horizon
            )
            max_reached = max(reached_counts) if reached_counts else 0
            return {
                "horizon": horizon,
                "min_max_states": cap,
                "persistent_bits": ceil_log2(cap) if cap > 1 else 0,
                "min_table_states": table_states,
                "assignment_layer_counts": list(used_counts),
                "reachable_layer_counts": list(reached_counts),
                "witness_layers": [list(layer) for layer in trans.layers],
                "witness_transition": {
                    repr(k): repr(v) for k, v in sorted(
                        trans.transition.items(), key=lambda kv: repr(kv[0])
                    )
                },
                "witness_output": {
                    repr(k): repr(v) for k, v in sorted(
                        trans.output.items(), key=lambda kv: repr(kv[0])
                    )
                },
                "initial_map": {repr(k): repr(v) for k, v in initial_map.items()},
                "max_reached_states": max_reached,
                "valid_assignment_count": len(valid_results),
                "lower_bound_witness": lower_bound_witness,
            }
        if cap == 1 and conflict_for_cap is not None:
            lower_bound_witness = conflict_for_cap
    raise AssertionError(
        "identity layered realization should always be valid on a trace language"
    )


# ---------------------------------------------------------------------------
# Exact stationary realization search (small fixtures)
# ---------------------------------------------------------------------------


def _enumerate_machines_with_initial_map(
    region: MealyMachine,
    n: int,
) -> Iterable[tuple[MealyMachine, dict[Hashable, int]]]:
    states = tuple(range(n))
    entries = [(u, a) for u in states for a in region.inputs]
    transition_keys = entries
    output_keys = entries
    # Fix the first declared initial state's image to 0 to remove label
    # symmetry; this is without loss of generality for state relabeling.
    inits = tuple(region.initial)
    if not inits:
        raise ValueError("region must have nonempty initial set")
    for trans_vals in product(states, repeat=len(transition_keys)):
        transition = dict(zip(transition_keys, trans_vals))
        for out_vals in product(region.outputs, repeat=len(output_keys)):
            output = dict(zip(output_keys, out_vals))
            for rest in product(states, repeat=max(0, len(inits) - 1)):
                init_vals = (0,) + rest
                initial_map = dict(zip(inits, init_vals))
                initial_states = tuple(sorted(set(init_vals), key=repr))
                machine = MealyMachine(
                    name=f"{region.name}/trace-stationary-{n}",
                    states=states,
                    inputs=region.inputs,
                    outputs=region.outputs,
                    transition=transition,
                    output=output,
                    initial=initial_states,
                )
                yield machine, initial_map


def exact_stationary_minimal_realization(
    region: MealyMachine,
    gen: TraceAutomaton,
) -> dict[str, Any]:
    """Exact minimum reachable replacement states for stationary trace validity.

    Exhaustively enumerates total n-state Mealy machines for n=1..|S| (all
    fixtures here are 2-state regions); exact for those finite fixtures.
    """
    validate_machine(region)
    validate_trace_automaton(gen)
    upper = len(region.states)
    machines_tested = 0
    for n in range(1, upper + 1):
        for machine, initial_map in _enumerate_machines_with_initial_map(region, n):
            machines_tested += 1
            if not _trace_valid_stationary_fast(region, gen, machine, initial_map):
                continue
            reached = reachable_replacement_states_stationary(
                region, gen, machine, initial_map
            )
            if len(reached) != n:
                # A valid machine using fewer reachable states would have been
                # found at a smaller n; keep it only after the search confirms.
                continue
            ok, cex = trace_restricted_valid_stationary(
                region, gen, machine, initial_map
            )
            if not ok:
                raise AssertionError(f"stationary witness invalid: {cex}")
            return {
                "min_states": n,
                "persistent_bits": ceil_log2(n) if n > 1 else 0,
                "reachable_states": sorted(repr(u) for u in reached),
                "witness_transition": {
                    repr(k): repr(v) for k, v in sorted(
                        machine.transition.items(), key=lambda kv: repr(kv[0])
                    )
                },
                "witness_output": {
                    repr(k): repr(v) for k, v in sorted(
                        machine.output.items(), key=lambda kv: repr(kv[0])
                    )
                },
                "initial_map": {repr(k): repr(v) for k, v in initial_map.items()},
                "machines_tested": machines_tested,
            }
    raise AssertionError("identity region should always be a valid stationary replacement")


# ---------------------------------------------------------------------------
# Reachable pairs and exact trace-restricted quotients of R
# ---------------------------------------------------------------------------


def reachable_pairs_stationary(
    region: MealyMachine,
    gen: TraceAutomaton,
) -> frozenset[tuple[Hashable, Hashable]]:
    seen: set[tuple[Hashable, Hashable]] = set()
    queue: deque[tuple[Hashable, Hashable]] = deque()
    for s0 in region.initial:
        for q0 in gen.initial:
            pair = (s0, q0)
            if pair not in seen:
                seen.add(pair)
                queue.append(pair)
    while queue:
        s, q = queue.popleft()
        for a in gen.enabled(q):
            pair = (region.transition[(s, a)], gen.transition[(q, a)])
            if pair not in seen:
                seen.add(pair)
                queue.append(pair)
    return frozenset(seen)


def set_partitions(items: Sequence[Hashable]) -> list[list[list[Hashable]]]:
    ordered = list(items)
    result: list[list[list[Hashable]]] = []

    def rec(i: int, blocks: list[list[Hashable]]) -> None:
        if i == len(ordered):
            result.append([list(block) for block in blocks])
            return
        x = ordered[i]
        for block in blocks:
            block.append(x)
            rec(i + 1, blocks)
            block.pop()
        blocks.append([x])
        rec(i + 1, blocks)
        blocks.pop()

    rec(0, [])
    return result


def _quotient_machine_from_partition(
    region: MealyMachine,
    block_of: Mapping[Hashable, int],
    requirements: Mapping[tuple[int, Hashable], tuple[Hashable, int]],
    n_blocks: int,
    name: str,
) -> MealyMachine:
    transition: dict[tuple[int, Hashable], int] = {}
    output: dict[tuple[int, Hashable], Hashable] = {}
    default_output = region.outputs[0]
    for block in range(n_blocks):
        for a in region.inputs:
            req = requirements.get((block, a))
            if req is None:
                output[(block, a)] = default_output
                transition[(block, a)] = 0
            else:
                b, succ = req
                output[(block, a)] = b
                transition[(block, a)] = succ
    initial_states = tuple(sorted({block_of[s] for s in region.initial}, key=repr))
    machine = MealyMachine(
        name=name,
        states=tuple(range(n_blocks)),
        inputs=region.inputs,
        outputs=region.outputs,
        transition=transition,
        output=output,
        initial=initial_states,
    )
    validate_machine(machine)
    return machine


def exact_stationary_quotient(
    region: MealyMachine,
    gen: TraceAutomaton,
) -> dict[str, Any]:
    """Exact minimum trace-restricted stationary quotient state count of R."""
    validate_machine(region)
    validate_trace_automaton(gen)
    reaches = reachable_pairs_stationary(region, gen)
    states = sorted({s for s, _ in reaches}, key=repr)
    best: dict[str, Any] | None = None
    for partition in set_partitions(states):
        block_of = {
            s: i
            for i, block in enumerate(partition)
            for s in block
        }
        requirements: dict[tuple[int, Hashable], tuple[Hashable, int]] = {}
        valid = True
        for (s, q) in reaches:
            for a in gen.enabled(q):
                req_key = (block_of[s], a)
                value = (
                    region.output[(s, a)],
                    block_of[region.transition[(s, a)]],
                )
                prev = requirements.get(req_key)
                if prev is not None and prev != value:
                    valid = False
                    break
                requirements[req_key] = value
            if not valid:
                break
        if not valid:
            continue
        n = len(partition)
        candidate = {
            "min_states": n,
            "persistent_bits": ceil_log2(n) if n > 1 else 0,
            "blocks": sorted(
                (sorted((repr(x) for x in block)) for block in partition),
                key=repr,
            ),
            "requirements": {
                repr(k): [repr(v[0]), v[1]] for k, v in sorted(
                    requirements.items(), key=lambda kv: repr(kv[0])
                )
            },
        }
        key = (n, repr(candidate["blocks"]))
        if best is None or key < (best["min_states"], repr(best["blocks"])):
            best = candidate
            best["_requirements_raw"] = requirements
            best["_block_of_raw"] = block_of
    if best is None:
        raise AssertionError("identity quotient is always valid on L")
    # Build and verify the witness quotient machine.
    raw_req = best.pop("_requirements_raw")
    block_of = best.pop("_block_of_raw")
    machine = _quotient_machine_from_partition(
        region,
        block_of,
        raw_req,
        best["min_states"],
        f"{region.name}/trace-stationary-quotient",
    )
    initial_map = {s0: block_of[s0] for s0 in region.initial}
    ok, cex = trace_restricted_valid_stationary(region, gen, machine, initial_map)
    if not ok:
        raise AssertionError(f"stationary quotient witness invalid: {cex}")
    best["reachable_states"] = sorted(
        repr(u) for u in reachable_replacement_states_stationary(
            region, gen, machine, initial_map
        )
    )
    return best


def exact_layered_quotient(
    region: MealyMachine,
    gen: TraceAutomaton,
    horizon: int,
) -> dict[str, Any]:
    """Exact minimum layered trace-restricted quotient (max layer classes)."""
    validate_machine(region)
    validate_trace_automaton(gen)
    layers = trace_prefix_layers(region, gen, horizon)
    if horizon == 0:
        return {
            "min_max_states": 1 if layers.prefixes[0] else 0,
            "persistent_bits": 0,
            "min_table_states": 1 if layers.prefixes[0] else 0,
            "layer_class_counts": [1 if layers.prefixes[0] else 0],
            "blocks_by_layer": [],
        }
    domains: list[list[Hashable]] = []
    for t in range(horizon):
        dom = sorted(
            {
                s
                for pairs in layers.prefixes[t].values()
                for (s, _) in pairs
            },
            key=repr,
        )
        domains.append(dom)
    domain_partitions = [set_partitions(dom) if dom else [[]] for dom in domains]
    # Canonicalize each partition's block order by sorted member reprs.
    for idx, parts in enumerate(domain_partitions):
        normalized = []
        for part in parts:
            blocks = sorted(part, key=lambda block: repr(sorted(repr(x) for x in block)))
            normalized.append(blocks)
        normalized.sort(key=repr)
        domain_partitions[idx] = normalized
    best: dict[str, Any] | None = None
    combos = product(*domain_partitions) if domain_partitions else [()]
    for combo in combos:
        block_maps: list[dict[Hashable, int]] = []
        counts: list[int] = []
        for t in range(horizon):
            blocks = combo[t]
            block_of = {
                s: i
                for i, block in enumerate(blocks)
                for s in block
            }
            block_maps.append(block_of)
            counts.append(len(blocks))
        counts.append(1 if layers.prefixes[horizon] else 0)
        requirements: dict[tuple[int, int, Hashable], tuple[Hashable, int]] = {}
        valid = True
        for t in range(horizon):
            block_of = block_maps[t]
            for key, pairs in layers.prefixes[t].items():
                for (s, q) in pairs:
                    for a in gen.enabled(q):
                        succ_s = region.transition[(s, a)]
                        succ_block = (
                            block_maps[t + 1][succ_s]
                            if t + 1 < horizon
                            else 0
                        )
                        req_key = (t, block_of[s], a)
                        value = (region.output[(s, a)], succ_block)
                        prev = requirements.get(req_key)
                        if prev is not None and prev != value:
                            valid = False
                            break
                        requirements[req_key] = value
                    if not valid:
                        break
                if not valid:
                    break
            if not valid:
                break
        if not valid:
            continue
        max_count = max(counts) if counts else 0
        table_states = sum(counts)
        cand_key = (
            max_count,
            table_states,
            tuple(tuple(tuple(sorted(repr(x) for x in blk)) for blk in blocks)
                  for blocks in combo),
        )
        if best is None or cand_key < best["_sort_key"]:
            # Build layered quotient witness.
            states_by_layer = tuple(
                tuple(range(counts[t])) if t < horizon and counts[t] else (0,)
                for t in range(horizon + 1)
            )
            transition: dict[tuple[int, Hashable, Hashable], Hashable] = {}
            output: dict[tuple[int, Hashable, Hashable], Hashable] = {}
            default_output = region.outputs[0]
            for t in range(horizon):
                n_states = len(combo[t]) if combo[t] else 1
                for u in range(n_states):
                    for a in region.inputs:
                        req = requirements.get((t, u, a))
                        if req is None:
                            b, succ = default_output, 0
                        else:
                            b, succ = req
                        output[(t, u, a)] = b
                        transition[(t, u, a)] = 0 if t == horizon - 1 else succ
            initial_map = {
                s0: block_maps[0][s0]
                for s0 in region.initial
            }
            initial_states = tuple(sorted(set(initial_map.values()), key=repr))
            trans = LayeredTransducer(
                name=f"{region.name}/trace-layered-quotient-T{horizon}",
                inputs=region.inputs,
                outputs=region.outputs,
                layers=states_by_layer,
                transition=transition,
                output=output,
                initial=initial_states,
            )
            validate_layered(trans)
            ok, cex = trace_restricted_valid_layered(
                region, gen, trans, initial_map, horizon
            )
            if not ok:
                raise AssertionError(f"layered quotient witness invalid: {cex}")
            best = {
                "_sort_key": cand_key,
                "min_max_states": max_count,
                "persistent_bits": ceil_log2(max_count) if max_count > 1 else 0,
                "min_table_states": table_states,
                "layer_class_counts": counts,
                "blocks_by_layer": [
                    sorted(
                        (sorted(repr(x) for x in block) for block in blocks),
                        key=repr,
                    )
                    for blocks in combo
                ],
            }
    if best is None:
        raise AssertionError("identity layered quotient is always valid on L")
    best.pop("_sort_key")
    return best


# ---------------------------------------------------------------------------
# Coupled output-dependent environments: emitted traces and schedules
# ---------------------------------------------------------------------------


def coupled_emitted_words(
    region: MealyMachine,
    env: Environment,
    horizon: int,
) -> set[tuple[Hashable, ...]]:
    """Boundary input words emitted along coupled R trajectories up to horizon."""
    validate_machine(region)
    from experiments.contextual_theory.model import validate_environment

    validate_environment(env)
    if tuple(region.inputs) != tuple(env.interface_inputs):
        raise ValueError("region inputs differ from environment interface inputs")
    if tuple(region.outputs) != tuple(env.interface_outputs):
        raise ValueError("region outputs differ from environment interface outputs")
    # Explore words by depth; state set per word of emitted interface inputs.
    frontier: dict[
        tuple[Hashable, ...],
        set[tuple[Hashable, Hashable]],
    ] = {}
    words: set[tuple[Hashable, ...]] = {()}
    start: set[tuple[Hashable, Hashable]] = {
        (s0, q0)
        for s0 in region.initial
        for q0 in env.initial
    }
    frontier[()] = start
    for _ in range(horizon):
        nxt: dict[tuple[Hashable, ...], set[tuple[Hashable, Hashable]]] = {}
        for word, pairs in frontier.items():
            for (s, q) in pairs:
                for i in env.external_inputs:
                    a = env.interface_output[(q, i)]
                    b = region.output[(s, a)]
                    pair = (
                        region.transition[(s, a)],
                        env.transition[(q, i, b)],
                    )
                    nw = word + (a,)
                    nxt.setdefault(nw, set()).add(pair)
                    words.add(nw)
        frontier = nxt
        if not frontier:
            break
    return words


def coupled_per_time_alphabets(
    region: MealyMachine,
    env: Environment,
    horizon: int,
) -> tuple[tuple[Hashable, ...], ...]:
    """Per-time alphabets of boundary inputs emitted by coupled R x E."""
    from experiments.contextual_theory.model import validate_environment

    validate_environment(env)
    prod = couple(region, env)
    layers = reach_layers(prod, horizon)
    result: list[tuple[Hashable, ...]] = []
    for t in range(horizon):
        if t >= len(layers):
            result.append(())
            continue
        symbols: set[Hashable] = set()
        for (s, q) in layers[t]:
            for i in env.external_inputs:
                symbols.add(env.interface_output[(q, i)])
        result.append(tuple(a for a in env.interface_inputs if a in symbols))
    return tuple(result)


def coupled_infinite_reachable_alphabets(
    region: MealyMachine,
    env: Environment,
) -> tuple[Hashable, ...]:
    from experiments.contextual_theory.model import validate_environment

    validate_environment(env)
    prod = couple(region, env)
    reachable = frozenset().union(*reach_layers(prod, None))
    symbols = {
        env.interface_output[(q, i)]
        for (_, q) in reachable
        for i in env.external_inputs
    }
    return tuple(a for a in env.interface_inputs if a in symbols)


def coupled_layered_validity(
    region: MealyMachine,
    env: Environment,
    layered: LayeredTransducer,
    initial_map: Mapping[Hashable, Hashable],
    horizon: int | None = None,
) -> tuple[bool, tuple[Hashable, ...] | None]:
    """Round-4 external-observation validity of a layered replacement in E."""
    from experiments.contextual_theory.model import validate_environment

    validate_environment(env)
    validate_layered(layered)
    if tuple(layered.inputs) != tuple(region.inputs) or tuple(layered.outputs) != tuple(region.outputs):
        raise ValueError("layered replacement must share region alphabets/order")
    T = layered.horizon if horizon is None else horizon
    if T < 0 or T > layered.horizon:
        raise ValueError("invalid horizon")
    for s0 in region.initial:
        if s0 not in initial_map:
            raise ValueError("initial_map must cover region initial states")
        if initial_map[s0] not in layered.initial:
            raise ValueError("initial_map must land in layer-0 initial states")
    if T == 0:
        return True, None

    # Paired trajectories: (t, s_R, q_R, u, q_R') where q_R is the original
    # environment's state and q_R' is the replacement-coupled environment state.
    queue: deque[
        tuple[int, Hashable, Hashable, Hashable, Hashable, tuple[Hashable, ...]]
    ] = deque()
    seen: set[tuple[int, Hashable, Hashable, Hashable, Hashable]] = set()
    for s0 in region.initial:
        u0 = initial_map[s0]
        for q0 in env.initial:
            key = (0, s0, q0, u0, q0)
            if key not in seen:
                seen.add(key)
                queue.append((0, s0, q0, u0, q0, ()))
    while queue:
        t, s, q_r, u, q_p, word = queue.popleft()
        if t >= T:
            continue
        for i in env.external_inputs:
            a_r = env.interface_output[(q_r, i)]
            b_r = region.output[(s, a_r)]
            out_r = env.observation[(q_r, i, b_r)]
            s_next = region.transition[(s, a_r)]
            q_r_next = env.transition[(q_r, i, b_r)]

            a_p = env.interface_output[(q_p, i)]
            b_p = layered.output[(t, u, a_p)]
            out_p = env.observation[(q_p, i, b_p)]
            if out_r != out_p:
                return False, word + (i,)
            if t + 1 >= T:
                continue
            u_next = layered.transition[(t, u, a_p)]
            q_p_next = env.transition[(q_p, i, b_p)]
            key = (t + 1, s_next, q_r_next, u_next, q_p_next)
            if key not in seen:
                seen.add(key)
                queue.append((
                    t + 1,
                    s_next,
                    q_r_next,
                    u_next,
                    q_p_next,
                    word + (i,),
                ))
    return True, None


def coupled_stationary_validity(
    region: MealyMachine,
    env: Environment,
    replacement: MealyMachine,
    initial_map: Mapping[Hashable, Hashable],
    horizon: int | None = None,
) -> tuple[bool, tuple[Hashable, ...] | None]:
    """Round-4 stationary validity via coupled product equivalence."""
    return check_stationary_replacement(
        region, env, replacement, initial_map, horizon=horizon
    )


# ---------------------------------------------------------------------------
# Finite shuffle language helper
# ---------------------------------------------------------------------------


def shuffle_language(
    language1: Iterable[tuple[Hashable, ...]],
    alphabet1: Sequence[Hashable],
    language2: Iterable[tuple[Hashable, ...]],
    alphabet2: Sequence[Hashable],
    horizon: int,
) -> set[tuple[Hashable, ...]]:
    """Finite shuffle of two prefix-closed languages over disjoint alphabets.

    Words have length <= horizon; a word belongs iff its projection onto each
    component alphabet belongs to that component language.
    """
    alphabet1 = tuple(alphabet1)
    alphabet2 = tuple(alphabet2)
    if set(alphabet1) & set(alphabet2):
        raise ValueError("shuffle components must have disjoint alphabets")
    L1 = set(language1)
    L2 = set(language2)
    union = alphabet1 + alphabet2
    result: set[tuple[Hashable, ...]] = set()
    for length in range(horizon + 1):
        for w in product(union, repeat=length):
            proj1 = tuple(a for a in w if a in set(alphabet1))
            proj2 = tuple(a for a in w if a in set(alphabet2))
            if proj1 in L1 and proj2 in L2:
                result.add(w)
    return result


def finite_language_per_time_alphabets(
    words: Iterable[tuple[Hashable, ...]],
    alphabet: Sequence[Hashable],
    horizon: int,
) -> tuple[tuple[Hashable, ...], ...]:
    word_set = set(words)
    result = []
    for t in range(horizon):
        present = {w[t] for w in word_set if len(w) > t}
        result.append(tuple(a for a in alphabet if a in present))
    return tuple(result)


def finite_language_projection(
    words: Iterable[tuple[Hashable, ...]],
    alphabet: Sequence[Hashable],
    horizon: int,
) -> set[tuple[Hashable, ...]]:
    word_set = set(words)
    schedule = finite_language_per_time_alphabets(word_set, alphabet, horizon)
    result: set[tuple[Hashable, ...]] = {()}
    frontier: set[tuple[Hashable, ...]] = {()}
    for t in range(horizon):
        if not schedule[t]:
            break
        nxt = {w + (a,) for w in frontier for a in schedule[t]}
        result.update(nxt)
        frontier = nxt
    return result


# ---------------------------------------------------------------------------
# Exact rational input-law distributions (distributional scope separation)
# ---------------------------------------------------------------------------


def iid_word_distribution(
    alphabet: Sequence[Hashable],
    horizon: int,
    probabilities: Mapping[Hashable, Fraction],
) -> dict[tuple[Hashable, ...], Fraction]:
    alphabet = tuple(alphabet)
    if sum(probabilities.values(), Fraction(0)) != 1:
        raise ValueError("input probabilities must sum to 1")
    if any(p < 0 for p in probabilities.values()):
        raise ValueError("input probabilities must be nonnegative")
    dist: dict[tuple[Hashable, ...], Fraction] = {(): Fraction(1)}
    for _ in range(horizon):
        nxt: dict[tuple[Hashable, ...], Fraction] = {}
        for word, p in dist.items():
            for a in alphabet:
                nxt[word + (a,)] = nxt.get(word + (a,), Fraction(0)) + p * probabilities[a]
        dist = nxt
    return dist


def output_word_distribution(
    region: MealyMachine,
    initial_state: Hashable,
    input_distribution: Mapping[tuple[Hashable, ...], Fraction],
) -> dict[tuple[Hashable, ...], Fraction]:
    result: dict[tuple[Hashable, ...], Fraction] = {}
    for word, prob in input_distribution.items():
        state = initial_state
        out = []
        for a in word:
            out.append(region.output[(state, a)])
            state = region.transition[(state, a)]
        out_word = tuple(out)
        result[out_word] = result.get(out_word, Fraction(0)) + prob
    if sum(result.values(), Fraction(0)) != 1:
        raise AssertionError("output distribution must sum to 1")
    return result


def distributions_equal(
    d1: Mapping[tuple[Hashable, ...], Fraction],
    d2: Mapping[tuple[Hashable, ...], Fraction],
) -> bool:
    keys = set(d1) | set(d2)
    return all(d1.get(k, Fraction(0)) == d2.get(k, Fraction(0)) for k in keys)


def distribution_total_variation(
    d1: Mapping[tuple[Hashable, ...], Fraction],
    d2: Mapping[tuple[Hashable, ...], Fraction],
) -> Fraction:
    keys = set(d1) | set(d2)
    return sum(
        (abs(d1.get(k, Fraction(0)) - d2.get(k, Fraction(0))) for k in keys),
        Fraction(0),
    ) / 2
