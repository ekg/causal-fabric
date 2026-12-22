"""Exact finite-state partial-observation / feedback models (Round 8 lane C2).

Declared model
--------------
A *region* is a finite deterministic machine with two output channels:

    R = (S, A, B, delta, iface, obs, S0, terminal)

* ``S`` finite nonempty state set, ``A`` finite nonempty data-input alphabet.
* ``delta(s, a)`` is the next state.
* ``iface(s, a) in B`` is the raw *interface output* sent to the environment.
* ``obs(s, a) in O union {DC}`` is the declared *observation* seen by the
  external specification.  ``DC`` is a free don't-care: a specification
  observation ``DC`` accepts any replacement observation (Round-4 free-DC
  semantics).  A concrete specification observation must be matched exactly.
* ``terminal(s) in O union {DC}`` is an optional terminal state observation
  used at a finite horizon (``None`` means ``DC`` for every state).
* ``S0`` nonempty initial states.

A *feedback environment* is a finite deterministic Mealy protocol

    E = (Q, Q0, I, emit, update)

with nonempty ``Q``, ``Q0``, external input alphabet ``I`` and
``emit(q, i) in A``, ``update(q, i, b) in Q``.  The set of region inputs the
environment can emit from state ``q`` is ``Allow(q) = {emit(q,i): i in I}``;
this can depend on ``q`` and is the declared **state-dependent environment
semantics**.  On external symbol ``i`` the synchronous step is

    a  = emit(q, i)                  # environment selects region input
    b  = iface(s, a)                 # region raw interface output
    o  = obs(s, a)                   # region declared observation
    s' = delta(s, a)
    q' = update(q, i, b)             # feedback reads raw interface output

A replacement is coupled to the same environment.  It is *valid at horizon T*
iff for every region initial state ``s0 in S0``, every environment initial
state ``q0 in Q0`` and every external word ``i_0 ... i_{T-1} in I^T``, the
declared observation sequence of the replacement coupled to ``E`` from the
mapped initial state is compatible with the specification sequence (concrete
specification labels must match; ``DC`` imposes no constraint), including the
terminal observation at layer ``T``.  An unbounded replacement is valid iff
the same holds for every finite external word.

Replacement classes
-------------------
* ``StationaryReplacement``: time-invariant machine (clock-free).
* ``LayeredReplacement``: free-clock layered machine with per-layer state sets
  and tables (Round-4 finite-horizon class).
* ``ClockedReplacement``: time-invariant machine whose input includes a clock
  symbol from a declared clock alphabet and clock word (Round-7 explicit clock
  port class).

All tables, checks, reachability and costs are exact finite integer/table
computations.  No floating point, sampling, randomness or wall-clock timing
enters any decision.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from typing import Any, Hashable, Iterable, Mapping, Sequence

from experiments.contextual_ca import core as ca_core


# ---------------------------------------------------------------------------
# Markers and small helpers
# ---------------------------------------------------------------------------


class _Marker:
    __slots__ = ("name",)

    def __init__(self, name: str) -> None:
        self.name = name

    def __repr__(self) -> str:
        return self.name

    def __eq__(self, other: object) -> bool:
        return isinstance(other, _Marker) and self.name == other.name

    def __hash__(self) -> int:
        return hash(("round8_partial_models.marker", self.name))


DC = _Marker("DC")


def is_dc(value: Any) -> bool:
    return isinstance(value, _Marker) and value == DC


def ceil_log2(n: int) -> int:
    """Smallest b >= 0 with 2**b >= n (n >= 1)."""
    if n < 1:
        raise ValueError("ceil_log2 expects a positive count")
    return 0 if n == 1 else (n - 1).bit_length()


def compatible(spec_obs: Any, repl_obs: Any) -> bool:
    """Free-DC compatibility: concrete spec labels must match exactly."""
    if is_dc(spec_obs):
        return True
    if is_dc(repl_obs):
        return False
    return spec_obs == repl_obs


def _validate_label(value: Any, observations: tuple, name: str) -> None:
    if is_dc(value):
        return
    if value not in observations:
        raise ValueError(f"{name}: observation label {value!r} not declared")


# ---------------------------------------------------------------------------
# Region and feedback environment
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Region:
    """Finite deterministic region with interface and declared observation."""

    name: str
    states: tuple[Hashable, ...]
    inputs: tuple[Hashable, ...]
    iface_outputs: tuple[Hashable, ...]
    observations: tuple[Hashable, ...]
    transition: Mapping[tuple[Hashable, Hashable], Hashable]
    iface: Mapping[tuple[Hashable, Hashable], Hashable]
    obs: Mapping[tuple[Hashable, Hashable], Any]
    initial: tuple[Hashable, ...]
    terminal: Mapping[Hashable, Any] | None = None

    def step(self, state: Hashable, symbol: Hashable) -> tuple[Hashable, Hashable, Any]:
        key = (state, symbol)
        return self.transition[key], self.iface[key], self.obs[key]

    def terminal_obs(self, state: Hashable) -> Any:
        if self.terminal is None:
            return DC
        return self.terminal[state]


def validate_region(region: Region) -> None:
    if (
        not region.states
        or not region.inputs
        or not region.iface_outputs
        or not region.initial
    ):
        raise ValueError(f"{region.name}: states, inputs, iface_outputs and initial must be nonempty")
    states = set(region.states)
    inputs = set(region.inputs)
    ifaces = set(region.iface_outputs)
    if len(states) != len(region.states) or len(inputs) != len(region.inputs):
        raise ValueError(f"{region.name}: duplicate states or inputs")
    if len(ifaces) != len(region.iface_outputs) or len(set(region.observations)) != len(region.observations):
        raise ValueError(f"{region.name}: duplicate iface outputs or observations")
    if not set(region.initial) <= states:
        raise ValueError(f"{region.name}: initial states must be in states")
    for s in region.states:
        for a in region.inputs:
            key = (s, a)
            if key not in region.transition or key not in region.iface or key not in region.obs:
                raise ValueError(f"{region.name}: missing entry for {key!r}")
            if region.transition[key] not in states:
                raise ValueError(f"{region.name}: transition leaves state set")
            if region.iface[key] not in ifaces:
                raise ValueError(f"{region.name}: iface output not declared")
            _validate_label(region.obs[key], region.observations, region.name)
    if region.terminal is not None:
        if set(region.terminal.keys()) != states:
            raise ValueError(f"{region.name}: terminal map must be defined on exactly the state set")
        for s in region.states:
            _validate_label(region.terminal[s], region.observations, region.name)


@dataclass(frozen=True)
class FeedbackEnv:
    """Deterministic feedback environment with state-dependent input emission."""

    name: str
    states: tuple[Hashable, ...]
    initial: tuple[Hashable, ...]
    external_inputs: tuple[Hashable, ...]
    emit: Mapping[tuple[Hashable, Hashable], Hashable]
    update: Mapping[tuple[Hashable, Hashable, Hashable], Hashable]

    def allowed_inputs(self, state: Hashable) -> tuple[Hashable, ...]:
        values = sorted(set(self.emit[(state, i)] for i in self.external_inputs))
        return tuple(values)


def validate_env(env: FeedbackEnv, region: Region) -> None:
    if not env.states or not env.initial or not env.external_inputs:
        raise ValueError(f"{env.name}: states, initial and external_inputs must be nonempty")
    qs = set(env.states)
    if len(qs) != len(env.states) or len(set(env.external_inputs)) != len(env.external_inputs):
        raise ValueError(f"{env.name}: duplicate states or external inputs")
    if not set(env.initial) <= qs:
        raise ValueError(f"{env.name}: initial states must be in states")
    for q in env.states:
        for i in env.external_inputs:
            if (q, i) not in env.emit:
                raise ValueError(f"{env.name}: missing emit for {(q, i)!r}")
            if env.emit[(q, i)] not in set(region.inputs):
                raise ValueError(f"{env.name}: emit leaves region input alphabet")
            for b in region.iface_outputs:
                key = (q, i, b)
                if key not in env.update:
                    raise ValueError(f"{env.name}: missing update for {key!r}")
                if env.update[key] not in qs:
                    raise ValueError(f"{env.name}: update leaves state set")


def env_allowed_input_report(env: FeedbackEnv) -> dict[Any, tuple[Any, ...]]:
    return {repr(q): env.allowed_inputs(q) for q in env.states}


# ---------------------------------------------------------------------------
# Replacement classes
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class StationaryReplacement:
    """Clock-free time-invariant replacement with an explicit initial map."""

    name: str
    states: tuple[Hashable, ...]
    inputs: tuple[Hashable, ...]
    iface_outputs: tuple[Hashable, ...]
    observations: tuple[Hashable, ...]
    transition: Mapping[tuple[Hashable, Hashable], Hashable]
    iface: Mapping[tuple[Hashable, Hashable], Hashable]
    obs: Mapping[tuple[Hashable, Hashable], Any]
    terminal: Mapping[Hashable, Any]
    initial_map: Mapping[Hashable, Hashable]


@dataclass(frozen=True)
class LayeredReplacement:
    """Free-clock layered replacement with per-layer state sets and tables."""

    name: str
    state_sets: tuple[tuple[Hashable, ...], ...]
    transition: tuple[Mapping[tuple[Hashable, Hashable], Hashable], ...]
    iface: tuple[Mapping[tuple[Hashable, Hashable], Hashable], ...]
    obs: tuple[Mapping[tuple[Hashable, Hashable], Any], ...]
    terminal: Mapping[Hashable, Any]
    initial_map: Mapping[Hashable, Hashable]


@dataclass(frozen=True)
class ClockedReplacement:
    """Time-invariant replacement with a declared explicit clock port."""

    name: str
    states: tuple[Hashable, ...]
    clock_alphabet: tuple[Hashable, ...]
    clock_word: tuple[Hashable, ...]
    transition: Mapping[tuple[Hashable, Hashable, Hashable], Hashable]
    iface: Mapping[tuple[Hashable, Hashable, Hashable], Hashable]
    obs: Mapping[tuple[Hashable, Hashable, Hashable], Any]
    terminal: Mapping[Hashable, Any]
    initial_map: Mapping[Hashable, Hashable]


def _validate_replacement_labels(
    value: Any, observations: tuple, name: str
) -> None:
    _validate_label(value, observations, name)


def validate_layered_replacement(
    region: Region, repl: LayeredReplacement, horizon: int
) -> None:
    if len(repl.state_sets) != horizon + 1:
        raise ValueError(f"{repl.name}: state_sets length must be horizon+1")
    if len(repl.transition) != horizon or len(repl.iface) != horizon or len(repl.obs) != horizon:
        raise ValueError(f"{repl.name}: table sequences must have length horizon")
    for t, states in enumerate(repl.state_sets):
        if not states:
            raise ValueError(f"{repl.name}: empty state set at layer {t}")
        if len(set(states)) != len(states):
            raise ValueError(f"{repl.name}: duplicate states at layer {t}")
    if set(repl.initial_map.keys()) != set(region.initial):
        raise ValueError(f"{repl.name}: initial_map must cover exactly region initial states")
    for s0, u0 in repl.initial_map.items():
        if u0 not in set(repl.state_sets[0]):
            raise ValueError(f"{repl.name}: initial_map target outside layer 0")
    for t in range(horizon):
        states = set(repl.state_sets[t])
        next_states = set(repl.state_sets[t + 1])
        for u in states:
            for a in region.inputs:
                key = (u, a)
                if key not in repl.transition[t] or key not in repl.iface[t] or key not in repl.obs[t]:
                    raise ValueError(f"{repl.name}: missing layer-{t} entry for {key!r}")
                if repl.transition[t][key] not in next_states:
                    raise ValueError(f"{repl.name}: transition leaves layer states")
                if repl.iface[t][key] not in set(region.iface_outputs):
                    raise ValueError(f"{repl.name}: iface output not declared")
                _validate_replacement_labels(repl.obs[t][key], region.observations, repl.name)
    if set(repl.terminal.keys()) != set(repl.state_sets[horizon]):
        raise ValueError(f"{repl.name}: terminal map must cover terminal state set")
    for u, label in repl.terminal.items():
        _validate_replacement_labels(label, region.observations, repl.name)


def validate_stationary_replacement(region: Region, repl: StationaryReplacement) -> None:
    if tuple(repl.inputs) != tuple(region.inputs):
        raise ValueError(f"{repl.name}: input alphabet differs from region")
    if tuple(repl.iface_outputs) != tuple(region.iface_outputs):
        raise ValueError(f"{repl.name}: iface alphabet differs from region")
    if not repl.states or len(set(repl.states)) != len(repl.states):
        raise ValueError(f"{repl.name}: bad states")
    if set(repl.initial_map.keys()) != set(region.initial):
        raise ValueError(f"{repl.name}: initial_map must cover exactly region initial states")
    states = set(repl.states)
    for s0, u0 in repl.initial_map.items():
        if u0 not in states:
            raise ValueError(f"{repl.name}: initial_map target outside states")
    for u in repl.states:
        for a in repl.inputs:
            key = (u, a)
            if key not in repl.transition or key not in repl.iface or key not in repl.obs:
                raise ValueError(f"{repl.name}: missing entry for {key!r}")
            if repl.transition[key] not in states:
                raise ValueError(f"{repl.name}: transition leaves state set")
            if repl.iface[key] not in set(region.iface_outputs):
                raise ValueError(f"{repl.name}: iface output not declared")
            _validate_replacement_labels(repl.obs[key], region.observations, repl.name)
    if set(repl.terminal.keys()) != states:
        raise ValueError(f"{repl.name}: terminal map must cover state set")
    for u, label in repl.terminal.items():
        _validate_replacement_labels(label, region.observations, repl.name)


def validate_clocked_replacement(
    region: Region, repl: ClockedReplacement, horizon: int
) -> None:
    if len(repl.clock_word) != horizon:
        raise ValueError(f"{repl.name}: clock_word length must equal horizon")
    if not repl.states or len(set(repl.states)) != len(repl.states):
        raise ValueError(f"{repl.name}: bad states")
    if not repl.clock_alphabet or set(repl.clock_word) - set(repl.clock_alphabet):
        raise ValueError(f"{repl.name}: bad clock alphabet/word")
    if set(repl.initial_map.keys()) != set(region.initial):
        raise ValueError(f"{repl.name}: initial_map must cover exactly region initial states")
    states = set(repl.states)
    for s0, u0 in repl.initial_map.items():
        if u0 not in states:
            raise ValueError(f"{repl.name}: initial_map target outside states")
    for u in repl.states:
        for a in region.inputs:
            for c in repl.clock_alphabet:
                key = (u, a, c)
                if key not in repl.transition or key not in repl.iface or key not in repl.obs:
                    raise ValueError(f"{repl.name}: missing entry for {key!r}")
                if repl.transition[key] not in states:
                    raise ValueError(f"{repl.name}: transition leaves state set")
                if repl.iface[key] not in set(region.iface_outputs):
                    raise ValueError(f"{repl.name}: iface output not declared")
                _validate_replacement_labels(repl.obs[key], region.observations, repl.name)
    if set(repl.terminal.keys()) != states:
        raise ValueError(f"{repl.name}: terminal map must cover state set")
    for u, label in repl.terminal.items():
        _validate_replacement_labels(label, region.observations, repl.name)


def replacement_step(
    repl: Any,
    layer: int,
    state: Hashable,
    symbol: Hashable,
) -> tuple[Hashable, Hashable, Any]:
    """Return (next_state, interface_output, observation) for one layer step."""
    if isinstance(repl, StationaryReplacement):
        key = (state, symbol)
        return repl.transition[key], repl.iface[key], repl.obs[key]
    if isinstance(repl, LayeredReplacement):
        key = (state, symbol)
        return (
            repl.transition[layer][key],
            repl.iface[layer][key],
            repl.obs[layer][key],
        )
    if isinstance(repl, ClockedReplacement):
        clock = repl.clock_word[layer]
        key = (state, symbol, clock)
        return repl.transition[key], repl.iface[key], repl.obs[key]
    raise TypeError(f"unknown replacement type {type(repl)!r}")


def replacement_terminal(repl: Any, state: Hashable) -> Any:
    return repl.terminal[state]


# ---------------------------------------------------------------------------
# Exact coupled simulation
# ---------------------------------------------------------------------------


def coupled_spec_trace(
    region: Region,
    env: FeedbackEnv,
    external_word: Sequence[Hashable],
    s0: Hashable,
    q0: Hashable,
) -> dict[str, Any]:
    """Exact closed-loop specification rollout on one external word."""
    validate_region(region)
    validate_env(env, region)
    s, q = s0, q0
    states = [s]
    env_states = [q]
    inputs: list[Hashable] = []
    ifaces: list[Hashable] = []
    observations: list[Any] = []
    for i in external_word:
        a = env.emit[(q, i)]
        b = region.iface[(s, a)]
        o = region.obs[(s, a)]
        inputs.append(a)
        ifaces.append(b)
        observations.append(o)
        s = region.transition[(s, a)]
        q = env.update[(q, i, b)]
        states.append(s)
        env_states.append(q)
    return {
        "initial": [s0, q0],
        "word": tuple(external_word),
        "states": tuple(states),
        "env_states": tuple(env_states),
        "inputs": tuple(inputs),
        "iface_outputs": tuple(ifaces),
        "observations": tuple(observations),
        "terminal": region.terminal_obs(s),
    }


def coupled_replacement_trace(
    repl: Any,
    env: FeedbackEnv,
    external_word: Sequence[Hashable],
    u0: Hashable,
    q0: Hashable,
    *,
    horizon: int | None = None,
) -> dict[str, Any]:
    """Exact closed-loop replacement rollout on one external word."""
    if horizon is not None and len(external_word) != horizon:
        raise ValueError("external word length must equal horizon")
    if isinstance(repl, LayeredReplacement):
        if horizon is None:
            horizon = len(external_word)
        if len(repl.state_sets) != horizon + 1:
            raise ValueError("layered replacement horizon mismatch")
    u, q = u0, q0
    states = [u]
    env_states = [q]
    inputs: list[Hashable] = []
    ifaces: list[Hashable] = []
    observations: list[Any] = []
    for t, i in enumerate(external_word):
        a = env.emit[(q, i)]
        u2, b, o = replacement_step(repl, t, u, a)
        inputs.append(a)
        ifaces.append(b)
        observations.append(o)
        q = env.update[(q, i, b)]
        u = u2
        states.append(u)
        env_states.append(q)
    return {
        "initial": [u0, q0],
        "word": tuple(external_word),
        "states": tuple(states),
        "env_states": tuple(env_states),
        "inputs": tuple(inputs),
        "iface_outputs": tuple(ifaces),
        "observations": tuple(observations),
        "terminal": replacement_terminal(repl, u),
    }


def check_coupled_validity(
    region: Region,
    env: FeedbackEnv,
    repl: Any,
    horizon: int | None = None,
    *,
    max_checks: int | None = 2_000_000,
) -> dict[str, Any]:
    """Exact validity check of a replacement in a feedback context.

    ``horizon`` finite: enumerate every initial pair and every external word of
    length ``horizon`` (exact).  ``horizon=None``: explore the finite coupled
    product reachable from all initial pairs and check all finite words by
    cycle-safe BFS.  Mismatches report the shortest BFS / first enumerated
    witness.
    """
    validate_region(region)
    validate_env(env, region)
    if isinstance(repl, StationaryReplacement):
        validate_stationary_replacement(region, repl)
        initial_map = repl.initial_map
    elif isinstance(repl, LayeredReplacement):
        if horizon is None:
            raise ValueError("layered replacement validity requires a finite horizon")
        validate_layered_replacement(region, repl, horizon)
        initial_map = repl.initial_map
    elif isinstance(repl, ClockedReplacement):
        if horizon is None:
            raise ValueError("clocked replacement validity requires a finite horizon")
        validate_clocked_replacement(region, repl, horizon)
        initial_map = repl.initial_map
    else:
        raise TypeError(f"unknown replacement type {type(repl)!r}")

    checks = 0
    mismatches = 0
    first_mismatch = None

    if horizon is None:
        # Unbounded exact product BFS over (s, q_spec, u, q_repl).
        seen: set[tuple[Hashable, Hashable, Hashable, Hashable]] = set()
        queue: deque[tuple[Any, Any, Any, Any, tuple[Any, ...]]] = deque()
        for s0 in region.initial:
            u0 = initial_map[s0]
            for q0 in env.initial:
                state = (s0, q0, u0, q0)
                if state not in seen:
                    seen.add(state)
                    queue.append((s0, q0, u0, q0, ()))
        while queue:
            s, q, u, qr, word = queue.popleft()
            for i in env.external_inputs:
                checks += 1
                if max_checks is not None and checks > max_checks:
                    raise RuntimeError("check_coupled_validity exceeded max_checks")
                a_spec = env.emit[(q, i)]
                b_spec = region.iface[(s, a_spec)]
                o_spec = region.obs[(s, a_spec)]
                s2 = region.transition[(s, a_spec)]
                q2 = env.update[(q, i, b_spec)]
                a_repl = env.emit[(qr, i)]
                u2, b_repl, o_repl = replacement_step(repl, len(word), u, a_repl)
                qr2 = env.update[(qr, i, b_repl)]
                if not compatible(o_spec, o_repl):
                    mismatches += 1
                    if first_mismatch is None:
                        first_mismatch = {
                            "word": word + (i,),
                            "layer": len(word),
                            "spec_state": repr(s),
                            "spec_env_state": repr(q),
                            "spec_input": repr(a_spec),
                            "spec_obs": repr(o_spec),
                            "repl_state": repr(u),
                            "repl_env_state": repr(qr),
                            "repl_input": repr(a_repl),
                            "repl_obs": repr(o_repl),
                        }
                nxt = (s2, q2, u2, qr2)
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append((s2, q2, u2, qr2, word + (i,)))
        return {
            "valid": mismatches == 0,
            "checks": checks,
            "mismatches": mismatches,
            "first_mismatch": first_mismatch,
            "bounded": False,
            "horizon": None,
            "product_states": len(seen),
        }

    # Finite horizon enumeration of all external words length horizon.
    if horizon < 0:
        raise ValueError("horizon must be nonnegative")
    words = list(product(tuple(env.external_inputs), repeat=horizon))
    for s0 in region.initial:
        u0 = initial_map[s0]
        for q0 in env.initial:
            for word in words:
                checks += 1
                if max_checks is not None and checks > max_checks:
                    raise RuntimeError("check_coupled_validity exceeded max_checks")
                spec = coupled_spec_trace(region, env, word, s0, q0)
                repl_trace = coupled_replacement_trace(
                    repl, env, word, u0, q0, horizon=horizon
                )
                for t, (o_spec, o_repl) in enumerate(
                    zip(spec["observations"], repl_trace["observations"])
                ):
                    if not compatible(o_spec, o_repl):
                        mismatches += 1
                        if first_mismatch is None:
                            first_mismatch = {
                                "word": word,
                                "layer": t,
                                "initial_spec": [repr(s0), repr(q0)],
                                "initial_repl": [repr(u0), repr(q0)],
                                "spec_states": [repr(x) for x in spec["states"]],
                                "repl_states": [repr(x) for x in repl_trace["states"]],
                                "spec_obs": [repr(x) for x in spec["observations"]],
                                "repl_obs": [repr(x) for x in repl_trace["observations"]],
                            }
                        break
                else:
                    if not compatible(spec["terminal"], repl_trace["terminal"]):
                        mismatches += 1
                        if first_mismatch is None:
                            first_mismatch = {
                                "word": word,
                                "layer": horizon,
                                "initial_spec": [repr(s0), repr(q0)],
                                "initial_repl": [repr(u0), repr(q0)],
                                "spec_terminal": repr(spec["terminal"]),
                                "repl_terminal": repr(repl_trace["terminal"]),
                            }
    return {
        "valid": mismatches == 0,
        "checks": checks,
        "mismatches": mismatches,
        "first_mismatch": first_mismatch,
        "bounded": True,
        "horizon": horizon,
    }


def check_candidate_exists_obs(
    region: Region,
    env: FeedbackEnv,
    transition: Mapping[tuple[Hashable, Hashable], Hashable],
    iface: Mapping[tuple[Hashable, Hashable], Hashable],
    initial_map: Mapping[Hashable, Hashable],
    horizon: int | None = None,
    *,
    max_states: int | None = 10_000_000,
) -> dict[str, Any]:
    """Check whether some observation table makes a (transition, iface) candidate valid.

    Because replacement observations do not drive the environment, the
    observation label of an exercised entry ``(u, a)`` can be assigned after
    the fact: all concrete specification labels seen on occurrences of that
    entry must agree (DC accepts anything).  At a finite horizon, the terminal
    label of state ``u`` must agree across all terminal occurrences.  This is
    an exact existence check for a free-DC replacement.
    """
    validate_region(region)
    validate_env(env, region)
    if set(initial_map.keys()) != set(region.initial):
        raise ValueError("initial_map must cover region initial states")
    req: dict[tuple[Hashable, Hashable], Any] = {}
    term_req: dict[Hashable, Any] = {}
    reachable_states: set[Hashable] = set()
    exercised: set[tuple[Hashable, Hashable]] = set()
    conflict = None

    def note_obs(key: tuple[Hashable, Hashable], spec_obs: Any, witness: Any) -> bool:
        nonlocal conflict
        exercised.add(key)
        if is_dc(spec_obs):
            return True
        if key in req:
            if req[key] != spec_obs:
                conflict = {
                    "kind": "observation_conflict",
                    "entry": [repr(key[0]), repr(key[1])],
                    "existing": repr(req[key]),
                    "new": repr(spec_obs),
                    "witness": witness,
                }
                return False
        else:
            req[key] = spec_obs
        return True

    if horizon is None:
        seen: set[tuple[Hashable, Hashable, Hashable, Hashable]] = set()
        queue: deque[tuple[Any, Any, Any, Any, tuple[Any, ...]]] = deque()
        for s0 in region.initial:
            u0 = initial_map[s0]
            for q0 in env.initial:
                state = (s0, q0, u0, q0)
                if state not in seen:
                    seen.add(state)
                    queue.append((s0, q0, u0, q0, ()))
        while queue:
            s, q, u, qr, word = queue.popleft()
            reachable_states.add(u)
            for i in env.external_inputs:
                a_spec = env.emit[(q, i)]
                b_spec = region.iface[(s, a_spec)]
                o_spec = region.obs[(s, a_spec)]
                s2 = region.transition[(s, a_spec)]
                q2 = env.update[(q, i, b_spec)]
                a_repl = env.emit[(qr, i)]
                key = (u, a_repl)
                if key not in transition or key not in iface:
                    conflict = {
                        "kind": "missing_entry",
                        "entry": [repr(u), repr(a_repl)],
                        "witness": word + (i,),
                    }
                    return {
                        "valid": False,
                        "conflict": conflict,
                        "req_obs": req,
                        "term_req": term_req,
                        "reachable_states": tuple(sorted(reachable_states, key=repr)),
                        "exercised_entries": tuple(sorted(exercised, key=repr)),
                        "bounded": False,
                        "horizon": None,
                    }
                if not note_obs(key, o_spec, word + (i,)):
                    return {
                        "valid": False,
                        "conflict": conflict,
                        "req_obs": req,
                        "term_req": term_req,
                        "reachable_states": tuple(sorted(reachable_states, key=repr)),
                        "exercised_entries": tuple(sorted(exercised, key=repr)),
                        "bounded": False,
                        "horizon": None,
                    }
                b_repl = iface[key]
                u2 = transition[key]
                qr2 = env.update[(qr, i, b_repl)]
                nxt = (s2, q2, u2, qr2)
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append((s2, q2, u2, qr2, word + (i,)))
        return {
            "valid": True,
            "conflict": None,
            "req_obs": req,
            "term_req": term_req,
            "reachable_states": tuple(sorted(reachable_states, key=repr)),
            "exercised_entries": tuple(sorted(exercised, key=repr)),
            "bounded": False,
            "horizon": None,
            "product_states": len(seen),
        }

    words = list(product(tuple(env.external_inputs), repeat=horizon))
    for s0 in region.initial:
        u0 = initial_map[s0]
        for q0 in env.initial:
            for word in words:
                s, q, u, qr = s0, q0, u0, q0
                for t, i in enumerate(word):
                    reachable_states.add(u)
                    a_spec = env.emit[(q, i)]
                    b_spec = region.iface[(s, a_spec)]
                    o_spec = region.obs[(s, a_spec)]
                    s = region.transition[(s, a_spec)]
                    q = env.update[(q, i, b_spec)]
                    a_repl = env.emit[(qr, i)]
                    key = (u, a_repl)
                    if key not in transition or key not in iface:
                        conflict = {
                            "kind": "missing_entry",
                            "entry": [repr(u), repr(a_repl)],
                            "witness": list(word[:t]) + [i],
                        }
                        return {
                            "valid": False,
                            "conflict": conflict,
                            "req_obs": req,
                            "term_req": term_req,
                            "reachable_states": tuple(sorted(reachable_states, key=repr)),
                            "exercised_entries": tuple(sorted(exercised, key=repr)),
                            "bounded": True,
                            "horizon": horizon,
                        }
                    if not note_obs(key, o_spec, list(word[:t]) + [i]):
                        return {
                            "valid": False,
                            "conflict": conflict,
                            "req_obs": req,
                            "term_req": term_req,
                            "reachable_states": tuple(sorted(reachable_states, key=repr)),
                            "exercised_entries": tuple(sorted(exercised, key=repr)),
                            "bounded": True,
                            "horizon": horizon,
                        }
                    b_repl = iface[key]
                    u = transition[key]
                    qr = env.update[(qr, i, b_repl)]
                reachable_states.add(u)
                term_spec = region.terminal_obs(s)
                if not is_dc(term_spec):
                    if u in term_req and term_req[u] != term_spec:
                        conflict = {
                            "kind": "terminal_conflict",
                            "state": repr(u),
                            "existing": repr(term_req[u]),
                            "new": repr(term_spec),
                            "witness": list(word),
                        }
                        return {
                            "valid": False,
                            "conflict": conflict,
                            "req_obs": req,
                            "term_req": term_req,
                            "reachable_states": tuple(sorted(reachable_states, key=repr)),
                            "exercised_entries": tuple(sorted(exercised, key=repr)),
                            "bounded": True,
                            "horizon": horizon,
                        }
                    term_req[u] = term_spec
    return {
        "valid": True,
        "conflict": None,
        "req_obs": req,
        "term_req": term_req,
        "reachable_states": tuple(sorted(reachable_states, key=repr)),
        "exercised_entries": tuple(sorted(exercised, key=repr)),
        "bounded": True,
        "horizon": horizon,
    }


# ---------------------------------------------------------------------------
# Trajectory collation / exercised-state summary
# ---------------------------------------------------------------------------


def collate_spec_paths(
    region: Region,
    env: FeedbackEnv,
    horizon: int,
    *,
    max_paths: int = 200_000,
) -> list[dict[str, Any]]:
    """Enumerate every specification trajectory up to a finite horizon."""
    validate_region(region)
    validate_env(env, region)
    if horizon < 0:
        raise ValueError("horizon must be nonnegative")
    words = list(product(tuple(env.external_inputs), repeat=horizon))
    total = len(words) * len(region.initial) * len(env.initial)
    if total > max_paths:
        raise ValueError(f"trajectory enumeration too large: {total} > {max_paths}")
    paths: list[dict[str, Any]] = []
    for s0 in region.initial:
        for q0 in env.initial:
            for word in words:
                trace = coupled_spec_trace(region, env, word, s0, q0)
                trace["s0"] = s0
                trace["q0"] = q0
                paths.append(trace)
    return paths


def summarize_paths(paths: Sequence[Mapping[str, Any]], horizon: int) -> dict[str, Any]:
    """Exact layer-wise exercised states, transitions and observations."""
    states_by_layer: list[set] = [set() for _ in range(horizon + 1)]
    transitions_by_layer: list[set] = [set() for _ in range(horizon)]
    obs_by_layer: list[dict[tuple[Any, Any], Any]] = [{} for _ in range(horizon)]
    exercised_inputs: list[dict[Any, set]] = [{} for _ in range(horizon + 1)]
    iface_by_layer: list[dict[tuple[Any, Any], Any]] = [{} for _ in range(horizon)]
    terminal_labels: dict[Any, Any] = {}
    for path in paths:
        for t, s in enumerate(path["states"]):
            states_by_layer[t].add(s)
        for t in range(horizon):
            s = path["states"][t]
            a = path["inputs"][t]
            s2 = path["states"][t + 1]
            transitions_by_layer[t].add((s, a, s2))
            obs_by_layer[t][(s, a)] = path["observations"][t]
            iface_by_layer[t][(s, a)] = path["iface_outputs"][t]
            exercised_inputs[t].setdefault(s, set()).add(a)
        s_last = path["states"][horizon]
        terminal_labels[s_last] = path["terminal"]
        exercised_inputs[horizon].setdefault(s_last, set())
    return {
        "states_by_layer": [tuple(sorted(s, key=repr)) for s in states_by_layer],
        "transitions_by_layer": [set(s) for s in transitions_by_layer],
        "obs_by_layer": obs_by_layer,
        "iface_by_layer": iface_by_layer,
        "exercised_inputs": exercised_inputs,
        "terminal_labels": terminal_labels,
        "path_count": len(paths),
    }


def spec_exercised_pairs_unbounded(
    region: Region, env: FeedbackEnv, *, max_states: int = 1_000_000
) -> dict[str, Any]:
    """BFS over (s, q) reachable specification coupled states (unbounded)."""
    validate_region(region)
    validate_env(env, region)
    seen: set[tuple[Any, Any]] = set()
    queue: deque[tuple[Any, Any]] = deque()
    for s0 in region.initial:
        for q0 in env.initial:
            if (s0, q0) not in seen:
                seen.add((s0, q0))
                queue.append((s0, q0))
    exercised_pairs: set[tuple[Any, Any]] = set()
    while queue:
        s, q = queue.popleft()
        for i in env.external_inputs:
            a = env.emit[(q, i)]
            if (s, a) not in exercised_pairs:
                exercised_pairs.add((s, a))
            b = region.iface[(s, a)]
            s2 = region.transition[(s, a)]
            q2 = env.update[(q, i, b)]
            if (s2, q2) not in seen:
                seen.add((s2, q2))
                if len(seen) > max_states:
                    raise RuntimeError("unbounded coupled state space too large")
                queue.append((s2, q2))
    return {
        "reachable_region_states": tuple(sorted({s for s, _ in seen}, key=repr)),
        "reachable_coupled_states": tuple(sorted((repr(s), repr(q)) for s, q in seen)),
        "exercised_pairs": exercised_pairs,
        "coupled_state_count": len(seen),
    }


# ---------------------------------------------------------------------------
# Exact coupled replacement rollouts and cost accounting
# ---------------------------------------------------------------------------


def replacement_rollout_table(
    region: Region,
    env: FeedbackEnv,
    repl: Any,
    horizon: int,
) -> list[dict[str, Any]]:
    """Exact side-by-side rollouts for every initial pair and external word."""
    if isinstance(repl, StationaryReplacement):
        validate_stationary_replacement(region, repl)
        initial_map = repl.initial_map
    elif isinstance(repl, LayeredReplacement):
        validate_layered_replacement(region, repl, horizon)
        initial_map = repl.initial_map
    elif isinstance(repl, ClockedReplacement):
        validate_clocked_replacement(region, repl, horizon)
        initial_map = repl.initial_map
    else:
        raise TypeError(f"unknown replacement type {type(repl)!r}")
    rows = []
    for s0 in region.initial:
        u0 = initial_map[s0]
        for q0 in env.initial:
            for word in product(tuple(env.external_inputs), repeat=horizon):
                spec = coupled_spec_trace(region, env, word, s0, q0)
                rep = coupled_replacement_trace(repl, env, word, u0, q0, horizon=horizon)
                ok = all(
                    compatible(a, b)
                    for a, b in zip(spec["observations"], rep["observations"])
                ) and compatible(spec["terminal"], rep["terminal"])
                rows.append(
                    {
                        "s0": repr(s0),
                        "u0": repr(u0),
                        "q0": repr(q0),
                        "word": [repr(x) for x in word],
                        "spec_states": [repr(x) for x in spec["states"]],
                        "repl_states": [repr(x) for x in rep["states"]],
                        "spec_env_states": [repr(x) for x in spec["env_states"]],
                        "repl_env_states": [repr(x) for x in rep["env_states"]],
                        "spec_inputs": [repr(x) for x in spec["inputs"]],
                        "repl_inputs": [repr(x) for x in rep["inputs"]],
                        "spec_iface": [repr(x) for x in spec["iface_outputs"]],
                        "repl_iface": [repr(x) for x in rep["iface_outputs"]],
                        "spec_obs": [repr(x) for x in spec["observations"]],
                        "repl_obs": [repr(x) for x in rep["observations"]],
                        "spec_terminal": repr(spec["terminal"]),
                        "repl_terminal": repr(rep["terminal"]),
                        "compatible": ok,
                    }
                )
    return rows


def replacement_cost_report(
    region: Region,
    env: FeedbackEnv,
    repl: Any,
    horizon: int | None,
) -> dict[str, Any]:
    """Exact reachability / entry / bit accounting for a replacement.

    All components are reported separately; no weighted total is declared
    canonical.  ``used_entries`` are exercised keys in the coupled product,
    ``full_entries`` are full Cartesian table keys on declared states.
    """
    if isinstance(repl, StationaryReplacement):
        validate_stationary_replacement(region, repl)
        kind = "stationary"
        state_sets = (repl.states,)
        initial_map = repl.initial_map
        clock_alphabet = None
        clock_word = None
    elif isinstance(repl, LayeredReplacement):
        if horizon is None:
            raise ValueError("layered cost requires a finite horizon")
        validate_layered_replacement(region, repl, horizon)
        kind = "layered"
        state_sets = repl.state_sets
        initial_map = repl.initial_map
        clock_alphabet = None
        clock_word = None
    elif isinstance(repl, ClockedReplacement):
        if horizon is None:
            raise ValueError("clocked cost requires a finite horizon")
        validate_clocked_replacement(region, repl, horizon)
        kind = "clocked"
        state_sets = (repl.states,)
        initial_map = repl.initial_map
        clock_alphabet = repl.clock_alphabet
        clock_word = repl.clock_word
    else:
        raise TypeError(f"unknown replacement type {type(repl)!r}")

    if kind == "layered":
        n_layers = len(state_sets)
        used_layer_count = len(state_sets) - 1
    else:
        n_layers = (horizon + 1) if horizon is not None else 1
        used_layer_count = horizon if horizon is not None else 0
    reached_by_layer: list[set] = [set() for _ in range(n_layers)]
    used: set[tuple[Any, Any]] = set()
    used_by_layer: list[set[tuple[Any, Any]]] = [set() for _ in range(used_layer_count)]
    terminal_reached: set[Any] = set()

    if horizon is None:
        # For stationary replacements only.
        seen: set[tuple[Any, Any]] = set()
        queue: deque[tuple[Any, Any]] = deque()
        for s0 in region.initial:
            u0 = initial_map[s0]
            for q0 in env.initial:
                if (u0, q0) not in seen:
                    seen.add((u0, q0))
                    queue.append((u0, q0))
        while queue:
            u, qr = queue.popleft()
            reached_by_layer[0].add(u)
            for i in env.external_inputs:
                a = env.emit[(qr, i)]
                key = (u, a)
                used.add(key)
                u2, b, _ = replacement_step(repl, 0, u, a)
                qr2 = env.update[(qr, i, b)]
                if (u2, qr2) not in seen:
                    seen.add((u2, qr2))
                    queue.append((u2, qr2))
        terminal_reached = set(reached_by_layer[0])
    else:
        words = list(product(tuple(env.external_inputs), repeat=horizon))
        for s0 in region.initial:
            u0 = initial_map[s0]
            for q0 in env.initial:
                for word in words:
                    u, qr = u0, q0
                    for t, i in enumerate(word):
                        reached_by_layer[t].add(u)
                        a = env.emit[(qr, i)]
                        if kind == "clocked":
                            key = (u, a, repl.clock_word[t])
                        else:
                            key = (u, a)
                        used.add(key)
                        used_by_layer[t].add(key)
                        u2, b, _ = replacement_step(repl, t, u, a)
                        qr = env.update[(qr, i, b)]
                        u = u2
                    reached_by_layer[-1].add(u)
                    terminal_reached.add(u)

    reachable_union = set().union(*reached_by_layer) if reached_by_layer else set()
    profile = [len(s) for s in reached_by_layer] if kind == "layered" else [len(reachable_union)]
    max_reach = max(profile) if profile else 1
    state_bits = ceil_log2(max_reach) if max_reach >= 1 else 0
    iface_bits = ceil_log2(len(region.iface_outputs))
    obs_values = list(region.observations)
    # An observation entry may need DC as an extra symbol only when DC is
    # realizable in the model; the declared encoding uses the observations
    # tuple plus DC when any spec observation is DC.
    has_dc = any(is_dc(region.obs[(s, a)]) for s in region.states for a in region.inputs)
    obs_symbol_count = len(obs_values) + (1 if has_dc else 0)
    obs_bits = ceil_log2(obs_symbol_count) if obs_symbol_count > 0 else 0
    entry_bits = state_bits + iface_bits + obs_bits

    if kind == "layered":
        effective_entries = sum(len(keys) for keys in used_by_layer)
    else:
        effective_entries = len(used)
    if kind == "layered":
        full_entries = sum(
            len(state_sets[t]) * len(region.inputs) for t in range(horizon)
        )
        clock_stream_bits = 0
        clock_symbol_bits = 0
    elif kind == "stationary":
        full_entries = len(repl.states) * len(region.inputs)
        clock_stream_bits = 0
        clock_symbol_bits = 0
    else:
        tlen = horizon or 0
        full_entries = len(repl.states) * len(region.inputs) * len(repl.clock_alphabet)
        clock_symbol_bits = ceil_log2(len(repl.clock_alphabet))
        clock_stream_bits = tlen * clock_symbol_bits

    return {
        "kind": kind,
        "declared_state_sizes": [len(s) for s in state_sets],
        "reachable_states_by_layer": [
            sorted((repr(x) for x in s)) for s in reached_by_layer
        ],
        "reachable_state_profile": profile,
        "max_reachable_states": max_reach,
        "persistent_bits": state_bits,
        "used_entries": sorted(
            (
                {
                    "layer": t,
                    "state": repr(k[0]),
                    "input": repr(k[1]),
                    **({"clock": repr(k[2])} if len(k) > 2 else {}),
                }
                for t, keys in enumerate(used_by_layer)
                for k in keys
            )
            if kind == "layered"
            else (
                {
                    "state": repr(k[0]),
                    "input": repr(k[1]),
                    **({"clock": repr(k[2])} if len(k) > 2 else {}),
                }
                for k in used
            ),
            key=lambda x: (x.get("layer", 0), x["state"], x["input"], x.get("clock", "")),
        ),
        "used_entry_count": effective_entries,
        "used_entries_by_layer": [len(keys) for keys in used_by_layer] if used_layer_count else None,
        "full_table_entries": full_entries,
        "terminal_reachable_states": sorted((repr(x) for x in terminal_reached)),
        "state_bits": state_bits,
        "iface_bits": iface_bits,
        "obs_bits": obs_bits,
        "used_program_bits": effective_entries * entry_bits,
        "full_table_program_bits": full_entries * entry_bits,
        "clock_alphabet_size": len(clock_alphabet) if clock_alphabet is not None else None,
        "clock_symbol_info_bits": clock_symbol_bits,
        "clock_stream_info_bits": clock_stream_bits,
        "clock_word": list(clock_word) if clock_word is not None else None,
        "charged_free_clock": kind == "layered",
        "note": (
            "layered class charges zero clock information by definition; "
            "clocked class separately charges clock_stream_info_bits; "
            "used entries and full Cartesian entries are reported separately"
        ),
    }


# ---------------------------------------------------------------------------
# CA region and exact ring/state-dependent environment builders
# ---------------------------------------------------------------------------


def build_open_ca_region(
    rule: int,
    w: int,
    trace_mode: str = "pair",
    terminal_mode: str = "none",
    *,
    name: str | None = None,
) -> Region:
    """Width-w CA block as a Region with state-dependent trace observation."""
    states = tuple(range(1 << w))
    inputs = (0, 1, 2, 3)
    iface_values = tuple(sorted(ca_core.endpoint_pair_code(x, w) for x in states))
    trace_labels = sorted({ca_core.trace_label(x, w, trace_mode) for x in states})
    term_labels = sorted({ca_core.final_label(x, w, terminal_mode) for x in states})
    observations = tuple(sorted(set(trace_labels) | set(term_labels)))
    transition = {}
    iface = {}
    obs = {}
    for x in states:
        for a in inputs:
            transition[(x, a)] = ca_core.block_step(rule, w, x, a)
            iface[(x, a)] = ca_core.endpoint_pair_code(x, w)
            obs[(x, a)] = ca_core.trace_label(x, w, trace_mode)
    terminal = {x: ca_core.final_label(x, w, terminal_mode) for x in states}
    region = Region(
        name=name or f"ca_r{rule}_w{w}_trace_{trace_mode}_term_{terminal_mode}",
        states=states,
        inputs=inputs,
        iface_outputs=iface_values,
        observations=observations,
        transition=transition,
        iface=iface,
        obs=obs,
        initial=states,
        terminal=terminal,
    )
    validate_region(region)
    return region


def build_ring_env(
    rule: int,
    w: int,
    N: int,
    pos: int = 0,
    initial_mode: str = "all",
    *,
    name: str | None = None,
) -> FeedbackEnv:
    """Exact state-dependent feedback environment for a width-w block in a ring.

    The environment state is the exterior cell configuration (N-w bits).
    External input alphabet is a singleton dummy (autonomous ring).  The
    emitted region input is the boundary pair ``2*L+R`` computed from the
    exterior state; ``update`` advances the exterior cells using the block's
    emitted endpoint-pair interface output.  This matches the Round-4
    homogeneous ring coupling (``context4_ca_partial``::verify_coupled_ring_replacement).
    """
    if N <= w:
        raise ValueError("ring requires at least one exterior cell")
    n_ext = N - w
    ext_positions = [((pos + w + k) % N) for k in range(n_ext)]
    ext_index = {p: k for k, p in enumerate(ext_positions)}
    q_states = tuple(range(1 << n_ext))
    if initial_mode == "all":
        q_initial = q_states
    elif initial_mode in ("ext_zero", "zero"):
        q_initial = (0,)
    else:
        raise ValueError(f"unknown initial_mode {initial_mode!r}")

    def ext_bits(q: int) -> list[int]:
        bits = [0] * N
        for k, p in enumerate(ext_positions):
            bits[p] = (q >> k) & 1
        return bits

    emit: dict[tuple[int, int], int] = {}
    update: dict[tuple[int, int, int], int] = {}
    for q in q_states:
        bits = ext_bits(q)
        L = bits[(pos - 1) % N]
        R = bits[(pos + w) % N]
        emit[(q, 0)] = (L << 1) | R
        for b in range(4):
            placed = list(bits)
            # Place block endpoint outputs; interior block cells are cleared
            # (width <= 2 has no interior).
            for p in range(pos, pos + w):
                placed[p % N] = 0
            placed[pos % N] = (b >> 1) & 1
            placed[(pos + w - 1) % N] = b & 1
            nq = 0
            for k, p in enumerate(ext_positions):
                left = placed[(p - 1) % N]
                center = placed[p]
                right = placed[(p + 1) % N]
                y = ca_core.rule_bit(rule, left, center, right)
                nq |= y << k
            update[(q, 0, b)] = nq
    env = FeedbackEnv(
        name=name or f"ring_r{rule}_w{w}_N{N}_pos{pos}_{initial_mode}",
        states=q_states,
        initial=q_initial,
        external_inputs=(0,),
        emit=emit,
        update=update,
    )
    # Validate against a matching region's alphabets if desired by caller.
    return env


def build_open_loop_env(
    allowed_inputs: Sequence[Hashable],
    iface_outputs: Sequence[Hashable],
    region_inputs: Sequence[Hashable],
    *,
    name: str = "open_loop",
) -> FeedbackEnv:
    """One-state open-loop environment emitting a fixed allowed input set."""
    allowed = tuple(sorted(set(allowed_inputs), key=repr))
    if not allowed:
        raise ValueError("open-loop environment needs at least one allowed input")
    if not set(allowed) <= set(region_inputs):
        raise ValueError("allowed_inputs leaves region input alphabet")
    emit = {(0, i): i for i in allowed}
    update = {
        (0, i, b): 0
        for i in allowed
        for b in iface_outputs
    }
    return FeedbackEnv(
        name=name,
        states=(0,),
        initial=(0,),
        external_inputs=allowed,
        emit=emit,
        update=update,
    )


def make_open_loop_env(
    region: Region,
    allowed_inputs: Sequence[Hashable] | None = None,
    *,
    name: str = "open_loop",
) -> FeedbackEnv:
    """One-state environment emitting exactly the declared region input subset."""
    allowed = (
        tuple(sorted(set(allowed_inputs), key=repr))
        if allowed_inputs is not None
        else tuple(region.inputs)
    )
    if not allowed:
        raise ValueError("open-loop environment needs at least one allowed input")
    if not set(allowed) <= set(region.inputs):
        raise ValueError("allowed_inputs leaves region input alphabet")
    emit = {(0, i): i for i in allowed}
    update = {
        (0, i, b): 0
        for i in allowed
        for b in region.iface_outputs
    }
    env = FeedbackEnv(
        name=name,
        states=(0,),
        initial=(0,),
        external_inputs=allowed,
        emit=emit,
        update=update,
    )
    validate_env(env, region)
    return env


def mealy_to_region(
    machine: Any,
    observation_map: Mapping[Any, Any] | None = None,
    *,
    name: str | None = None,
    initial: Sequence[Any] | None = None,
) -> Region:
    """View an existing Mealy machine as a Region with iface=raw output.

    ``observation_map`` maps each raw output to a concrete label or ``DC``
    (default identity).  Region inputs equal machine.inputs; iface outputs are
    the raw output alphabet.
    """
    outputs = tuple(machine.outputs)
    if observation_map is None:
        observations = tuple(outputs)
        obs = dict(machine.output)
    else:
        observations = tuple(
            sorted(
                {
                    observation_map[b]
                    for b in outputs
                    if not is_dc(observation_map[b])
                },
                key=repr,
            )
        )
        obs = {k: observation_map[v] for k, v in machine.output.items()}
    region = Region(
        name=name or getattr(machine, "name", "mealy"),
        states=tuple(machine.states),
        inputs=tuple(machine.inputs),
        iface_outputs=outputs,
        observations=observations,
        transition=dict(machine.transition),
        iface=dict(machine.output),
        obs=obs,
        initial=tuple(initial) if initial is not None else tuple(machine.initial),
        terminal={s: DC for s in machine.states},
    )
    validate_region(region)
    return region
