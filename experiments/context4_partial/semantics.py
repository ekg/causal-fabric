"""Exact finite semantics for partial-observation / don't-care contextual minimization.

Scope declaration (lane 2, Round 4)
------------------------------------
All objects are finite, deterministic, synchronous, open-loop:
  * Region R is a total Mealy machine with interface inputs A, raw outputs B,
    and a declared nonempty initial set.
  * Context E_PO = (allowed_inputs, observation_map) has one environment state,
    unbounded horizon (all finite nonempty input words may occur), and an
    observation map mu: B -> ObservedLabels U {DC}.  mu(b) = DC means that the
    raw output b is *unobserved*: it imposes no constraint on a replacement.
  * The induced partial contextual specification S(R, E_PO) restricts R to
    states reachable from the initial set under allowed_inputs and replaces each
    output by mu(lambda_R(s, a)).

Three semantically distinct markers appear in the lane:
  * ``DC`` (free don't-care): an entry of a partial specification that imposes
    no constraint at all.  A free output accepts any concrete output; a free
    transition accepts any successor (and imposes no successor-state
    compatibility requirement).
  * ``UNDEF`` (missing transition / undefined output): an observable abort.
    A run stops at the first UNDEF; a replacement must abort at exactly the
    same history (see PartialTransitionMachine).
  * No marker: a specified concrete output or successor state.

Replacement classes and costs are stated with each theorem/algorithm:
  * total deterministic Mealy replacement with arbitrary states (possibly
    non-injective / not a quotient of R's state set);
  * full-interface Mealy congruence quotient of R (Round-3 definition);
  * partition quotient of the induced partial specification.

Cost is the number of replacement states reachable in the coupled product from
the declared initial map under allowed inputs; persistent bits are
ceil(log2(states)) (0 bits for 1 state).
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Any, Callable, Hashable, Mapping, Sequence

# ---------------------------------------------------------------------------
# Markers and numeric helper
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
        return hash(("context4_partial.marker", self.name))


DC = _Marker("DC")
UNDEF = _Marker("UNDEF")
DEFAULT_OBSERVED = _Marker("DEFAULT_OBSERVED")


def ceil_log2(n: int) -> int:
    """Smallest b >= 0 with 2**b >= n (n >= 1)."""
    if n < 1:
        raise ValueError("ceil_log2 expects a positive state count")
    return 0 if n == 1 else (n - 1).bit_length()


def _is_marker(value: Any, marker: _Marker) -> bool:
    return isinstance(value, _Marker) and value == marker


# ---------------------------------------------------------------------------
# Total Mealy region and open-loop partial-observation context
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class MealyMachine:
    """Total deterministic Mealy machine."""

    name: str
    states: tuple[Hashable, ...]
    inputs: tuple[Hashable, ...]
    outputs: tuple[Hashable, ...]
    transition: Mapping[tuple[Hashable, Hashable], Hashable]
    output: Mapping[tuple[Hashable, Hashable], Hashable]
    initial: tuple[Hashable, ...]

    def step(self, state: Hashable, symbol: Hashable) -> tuple[Hashable, Hashable]:
        return self.transition[(state, symbol)], self.output[(state, symbol)]


def validate_machine(machine: MealyMachine) -> None:
    if not machine.states or not machine.inputs or not machine.outputs or not machine.initial:
        raise ValueError(f"{machine.name}: states, inputs, outputs and initial must be nonempty")
    states = set(machine.states)
    inputs = set(machine.inputs)
    outputs = set(machine.outputs)
    if len(states) != len(machine.states) or len(inputs) != len(machine.inputs):
        raise ValueError(f"{machine.name}: duplicate states or inputs")
    if len(outputs) != len(machine.outputs):
        raise ValueError(f"{machine.name}: duplicate outputs")
    if not set(machine.initial) <= states:
        raise ValueError(f"{machine.name}: initial states must be in states")
    for s in machine.states:
        for a in machine.inputs:
            if (s, a) not in machine.transition or (s, a) not in machine.output:
                raise ValueError(f"{machine.name}: missing transition/output for ({s!r},{a!r})")
            if machine.transition[(s, a)] not in states:
                raise ValueError(f"{machine.name}: transition leaves state set")
            if machine.output[(s, a)] not in outputs:
                raise ValueError(f"{machine.name}: output leaves output alphabet")


@dataclass(frozen=True)
class PartialObservationContext:
    """One-state open-loop partial-observation context.

    allowed_inputs is a subset of the region's interface inputs (possibly empty).
    observation_map maps every raw output of the region to an observed label or
    to DC (unobserved/free).
    """

    name: str
    allowed_inputs: tuple[Hashable, ...]
    observation_map: Mapping[Hashable, Any]


def validate_context(region: MealyMachine, ctx: PartialObservationContext) -> None:
    validate_machine(region)
    if not set(ctx.allowed_inputs) <= set(region.inputs):
        raise ValueError(f"{ctx.name}: allowed_inputs leaves region input alphabet")
    if len(set(ctx.allowed_inputs)) != len(ctx.allowed_inputs):
        raise ValueError(f"{ctx.name}: duplicate allowed inputs")
    if set(ctx.observation_map.keys()) != set(region.outputs):
        raise ValueError(f"{ctx.name}: observation_map must be defined on exactly region.outputs")
    for b in region.outputs:
        obs = ctx.observation_map[b]
        if _is_marker(obs, DC) or _is_marker(obs, UNDEF):
            if _is_marker(obs, UNDEF):
                raise ValueError(f"{ctx.name}: observation_map uses UNDEF; use DC for unobserved")
        elif isinstance(obs, _Marker):
            raise ValueError(f"{ctx.name}: unsupported marker in observation_map")


def observed_labels(region: MealyMachine, ctx: PartialObservationContext) -> tuple[Any, ...]:
    """Distinct non-DC observation labels, in first-appearance order."""
    result: list[Any] = []
    for b in region.outputs:
        label = ctx.observation_map[b]
        if not _is_marker(label, DC) and label not in result:
            result.append(label)
    return tuple(result)


def context_is_full_observation(region: MealyMachine, ctx: PartialObservationContext) -> bool:
    """True iff every interface input is allowed and mu is injective with no DC."""
    validate_context(region, ctx)
    if tuple(ctx.allowed_inputs) != tuple(region.inputs):
        return False
    seen: set[Any] = set()
    for b in region.outputs:
        label = ctx.observation_map[b]
        if _is_marker(label, DC) or label in seen:
            return False
        seen.add(label)
    return True


def context_is_empty_observation(region: MealyMachine, ctx: PartialObservationContext) -> bool:
    validate_context(region, ctx)
    return all(_is_marker(ctx.observation_map[b], DC) for b in region.outputs)


# ---------------------------------------------------------------------------
# Don't-care partial Mealy specification (free DC entries)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class DontCareSpec:
    """Incompletely specified Mealy machine under free don't-care semantics.

    For every (s, a):
      * transition[(s, a)] is a state or DC (free successor);
      * output[(s, a)] is a specified output label or DC (free output).
    A total deterministic replacement is compatible iff every specified entry
    observed along every interaction trace from the initial set is matched;
    DC entries impose no constraint (including no successor requirement for a
    DC transition).
    """

    name: str
    states: tuple[Hashable, ...]
    inputs: tuple[Hashable, ...]
    outputs: tuple[Hashable, ...]
    transition: Mapping[tuple[Hashable, Hashable], Any]
    output: Mapping[tuple[Hashable, Hashable], Any]
    initial: tuple[Hashable, ...]


def validate_spec(spec: DontCareSpec) -> None:
    if not spec.states or not spec.initial:
        raise ValueError(f"{spec.name}: states and initial must be nonempty")
    states = set(spec.states)
    inputs = set(spec.inputs)
    if len(states) != len(spec.states) or len(inputs) != len(spec.inputs):
        raise ValueError(f"{spec.name}: duplicate states or inputs")
    if len(set(spec.outputs)) != len(spec.outputs):
        raise ValueError(f"{spec.name}: duplicate output labels")
    if not set(spec.initial) <= states:
        raise ValueError(f"{spec.name}: initial states must be in states")
    labels = set(spec.outputs)
    for s in spec.states:
        for a in spec.inputs:
            if (s, a) not in spec.transition or (s, a) not in spec.output:
                raise ValueError(f"{spec.name}: missing entry for ({s!r},{a!r})")
            t = spec.transition[(s, a)]
            if not _is_marker(t, DC) and t not in states:
                raise ValueError(f"{spec.name}: transition target invalid at ({s!r},{a!r})")
            o = spec.output[(s, a)]
            if not _is_marker(o, DC) and o not in labels:
                raise ValueError(f"{spec.name}: output value invalid at ({s!r},{a!r})")


def reachable_spec_states(spec: DontCareSpec) -> tuple[Hashable, ...]:
    """States reachable from initial under specified transitions only."""
    validate_spec(spec)
    seen = set(spec.initial)
    queue = deque(spec.initial)
    while queue:
        s = queue.popleft()
        for a in spec.inputs:
            t = spec.transition[(s, a)]
            if _is_marker(t, DC):
                continue
            if t not in seen:
                seen.add(t)
                queue.append(t)
    return tuple(s for s in spec.states if s in seen)


def restrict_to_reachable(spec: DontCareSpec) -> DontCareSpec:
    """Restrict spec to states reachable from initial via specified transitions."""
    reach = set(reachable_spec_states(spec))
    states = tuple(s for s in spec.states if s in reach)
    trans = {key: val for key, val in spec.transition.items() if key[0] in reach}
    out = {key: val for key, val in spec.output.items() if key[0] in reach}
    return DontCareSpec(
        name=f"{spec.name}[reachable]",
        states=states,
        inputs=tuple(spec.inputs),
        outputs=tuple(spec.outputs),
        transition=trans,
        output=out,
        initial=tuple(s for s in spec.initial if s in reach),
    )


def induced_spec(region: MealyMachine, ctx: PartialObservationContext) -> DontCareSpec:
    """Build S(R, E_PO): reachable states, allowed inputs, observed outputs."""
    validate_context(region, ctx)
    reach = set(region.initial)
    queue = deque(region.initial)
    while queue:
        s = queue.popleft()
        for a in ctx.allowed_inputs:
            t = region.transition[(s, a)]
            if t not in reach:
                reach.add(t)
                queue.append(t)
    states = tuple(s for s in region.states if s in reach)
    labels = observed_labels(region, ctx)
    trans: dict[tuple[Hashable, Hashable], Any] = {}
    out: dict[tuple[Hashable, Hashable], Any] = {}
    for s in states:
        for a in ctx.allowed_inputs:
            trans[(s, a)] = region.transition[(s, a)]
            obs = ctx.observation_map[region.output[(s, a)]]
            out[(s, a)] = DC if _is_marker(obs, DC) else obs
    spec = DontCareSpec(
        name=f"induced({region.name},{ctx.name})",
        states=states,
        inputs=tuple(ctx.allowed_inputs),
        outputs=labels,
        transition=trans,
        output=out,
        initial=tuple(s for s in region.initial if s in reach),
    )
    validate_spec(spec)
    return spec


# ---------------------------------------------------------------------------
# Compatibility of states in a free-DC specification
# ---------------------------------------------------------------------------


def compatibility_matrix(spec: DontCareSpec) -> dict[tuple[Hashable, Hashable], bool]:
    """Greatest fixed point of Paull-Unger state compatibility.

    p ~ q iff for every input a:
      * specified outputs do not conflict; and
      * if both transitions are specified, their targets are compatible.
    A DC output or DC transition on either side imposes no constraint.
    """
    validate_spec(spec)
    states = list(spec.states)
    comp = {(p, q): True for p in states for q in states}
    changed = True
    while changed:
        changed = False
        for i, p in enumerate(states):
            for q in states[i + 1:]:
                if not comp[(p, q)]:
                    continue
                ok = True
                for a in spec.inputs:
                    op = spec.output[(p, a)]
                    oq = spec.output[(q, a)]
                    if (
                        not _is_marker(op, DC)
                        and not _is_marker(oq, DC)
                        and op != oq
                    ):
                        ok = False
                        break
                    tp = spec.transition[(p, a)]
                    tq = spec.transition[(q, a)]
                    if (
                        not _is_marker(tp, DC)
                        and not _is_marker(tq, DC)
                        and not comp[(tp, tq)]
                    ):
                        ok = False
                        break
                if not ok:
                    comp[(p, q)] = False
                    comp[(q, p)] = False
                    changed = True
    return comp


def incompatibility_witness(
    spec: DontCareSpec, p: Hashable, q: Hashable
) -> tuple[Hashable, ...] | None:
    """Shortest input word exposing a conflict between p and q, or None if compatible.

    The witness is valid under the free-DC semantics: along the word both
    machines have specified outputs/transitions, and the outputs conflict.
    """
    validate_spec(spec)
    if p == q:
        return None
    queue: deque[tuple[tuple[Hashable, Hashable], tuple[Hashable, ...]]] = deque()
    queue.append(((p, q), ()))
    seen = {(p, q)}
    while queue:
        (x, y), word = queue.popleft()
        for a in spec.inputs:
            ox = spec.output[(x, a)]
            oy = spec.output[(y, a)]
            if (
                not _is_marker(ox, DC)
                and not _is_marker(oy, DC)
                and ox != oy
            ):
                return word + (a,)
            tx = spec.transition[(x, a)]
            ty = spec.transition[(y, a)]
            if _is_marker(tx, DC) or _is_marker(ty, DC):
                continue
            pair = (tx, ty)
            if pair not in seen:
                seen.add(pair)
                queue.append((pair, word + (a,)))
    return None


# ---------------------------------------------------------------------------
# Validation of a total replacement against a free-DC spec / context
# ---------------------------------------------------------------------------


def check_spec_replacement(
    spec: DontCareSpec,
    replacement: MealyMachine,
    initial_map: Mapping[Hashable, Hashable],
    observe: Callable[[Hashable], Any] | None = None,
    horizon: int | None = None,
    require_initial: bool = True,
) -> tuple[bool, tuple[Hashable, ...] | None]:
    """Exact simulation check: replacement matches every specified entry of spec.

    ``observe`` maps a replacement output symbol to an observed label or DC
    (default: identity; must map to spec.outputs or DC).  ``initial_map`` maps
    every spec initial state to an initial state of replacement.  When
    ``horizon`` is None all finite words are checked; otherwise words of length
    at most horizon are checked.
    """
    validate_spec(spec)
    validate_machine(replacement)
    if observe is None:
        def observe_identity(value: Hashable) -> Any:
            return value

        observe_fn: Callable[[Hashable], Any] = observe_identity
    else:
        observe_fn = observe
    if horizon is not None and horizon < 0:
        raise ValueError("horizon must be nonnegative or None")
    for a in spec.inputs:
        if a not in replacement.inputs:
            raise ValueError(f"replacement missing input {a!r}")
    for s0 in spec.initial:
        if s0 not in initial_map:
            raise ValueError(f"initial_map missing spec initial state {s0!r}")
        if require_initial and initial_map[s0] not in replacement.initial:
            raise ValueError(f"initial_map target {initial_map[s0]!r} not in replacement.initial")
    if horizon == 0:
        return True, None

    # BFS over (spec_state, replacement_state) pairs; for finite horizons the
    # remaining depth is part of the key.  For unbounded behaviour only finitely
    # many pairs exist, so the traversal terminates.
    pair_bound = len(spec.states) * len(replacement.states) * (1 if horizon is None else horizon + 1)
    queue: deque[tuple[Hashable, Hashable, int, tuple[Hashable, ...]]] = deque()
    seen: set[tuple[Hashable, Hashable, int]] = set()
    for s0 in spec.initial:
        u0 = initial_map[s0]
        state = (s0, u0, 0)
        if state not in seen:
            seen.add(state)
            queue.append((s0, u0, 0, ()))
    while queue:
        s, u, depth, word = queue.popleft()
        if horizon is not None and depth >= horizon:
            continue
        for a in spec.inputs:
            s_out = spec.output[(s, a)]
            if not _is_marker(s_out, DC):
                u_out = observe_fn(replacement.output[(u, a)])
                if _is_marker(u_out, DC) or u_out != s_out:
                    return False, word + (a,)
            s_next = spec.transition[(s, a)]
            if not _is_marker(s_next, DC):
                u_next = replacement.transition[(u, a)]
                nd = depth + 1
                if horizon is None or nd < horizon:
                    key = (s_next, u_next, 0 if horizon is None else nd)
                    if key not in seen:
                        seen.add(key)
                        if len(seen) > pair_bound + len(spec.initial):
                            raise RuntimeError("simulation traversal exceeded finite pair bound")
                        queue.append((s_next, u_next, 0 if horizon is None else nd, word + (a,)))
    return True, None


def check_context_replacement(
    region: MealyMachine,
    ctx: PartialObservationContext,
    replacement: MealyMachine,
    initial_map: Mapping[Hashable, Hashable],
) -> tuple[bool, tuple[Hashable, ...] | None]:
    """Validate a raw total replacement R' in context E_PO."""
    validate_context(region, ctx)
    if tuple(replacement.inputs) != tuple(region.inputs):
        raise ValueError("replacement must share the full interface input alphabet")
    if tuple(replacement.outputs) != tuple(region.outputs):
        raise ValueError("replacement must share the raw output alphabet")
    spec = induced_spec(region, ctx)
    return check_spec_replacement(
        spec,
        replacement,
        initial_map,
        observe=lambda b: ctx.observation_map[b],
        horizon=None,
        require_initial=True,
    )


# ---------------------------------------------------------------------------
# Missing transitions: undefined/abort semantics (not free don't-care)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class PartialTransitionMachine:
    """Partial deterministic Mealy machine under observable-abort semantics.

    For each state/input, transition[(s, a)] is either a state or UNDEF.
    If defined, output[(s, a)] is a concrete output symbol.  A run that hits an
    UNDEF entry emits the distinguished outcome ABORT and stops; a replacement
    realising the machine must abort at exactly the same histories and produce
    the same outputs before the abort.  This is *not* free don't-care.
    """

    name: str
    states: tuple[Hashable, ...]
    inputs: tuple[Hashable, ...]
    outputs: tuple[Hashable, ...]
    transition: Mapping[tuple[Hashable, Hashable], Any]
    output: Mapping[tuple[Hashable, Hashable], Any]
    initial: tuple[Hashable, ...]


def validate_partial_machine(machine: PartialTransitionMachine) -> None:
    if not machine.states or not machine.inputs or not machine.outputs or not machine.initial:
        raise ValueError(f"{machine.name}: states, inputs, outputs and initial must be nonempty")
    states = set(machine.states)
    inputs = set(machine.inputs)
    outputs = set(machine.outputs)
    if len(states) != len(machine.states) or len(inputs) != len(machine.inputs):
        raise ValueError(f"{machine.name}: duplicate states or inputs")
    if not set(machine.initial) <= states:
        raise ValueError(f"{machine.name}: initial states must be in states")
    for s in machine.states:
        for a in machine.inputs:
            t = machine.transition.get((s, a), UNDEF)
            if not _is_marker(t, UNDEF):
                if t not in states:
                    raise ValueError(f"{machine.name}: transition leaves state set")
                if (s, a) not in machine.output:
                    raise ValueError(f"{machine.name}: defined transition lacks output")
                if machine.output[(s, a)] not in outputs:
                    raise ValueError(f"{machine.name}: output leaves output alphabet")


def partial_reachable_states(machine: PartialTransitionMachine) -> tuple[Hashable, ...]:
    validate_partial_machine(machine)
    seen = set(machine.initial)
    queue = deque(machine.initial)
    while queue:
        s = queue.popleft()
        for a in machine.inputs:
            t = machine.transition.get((s, a), UNDEF)
            if not _is_marker(t, UNDEF) and t not in seen:
                seen.add(t)
                queue.append(t)
    return tuple(s for s in machine.states if s in seen)


def undefined_equivalence_classes(
    machine: PartialTransitionMachine,
    restrict_reachable: bool = True,
) -> dict[str, Any]:
    """Coarsest exact equivalence of a partial machine under abort semantics.

    States p, q are equivalent iff for every finite input word the definedness
    pattern and the outputs before any abort coincide.  Computed by finite
    partition refinement, yielding the unique minimal quotient (up to
    isomorphism) on the reachable part.
    """
    validate_partial_machine(machine)
    states = (
        partial_reachable_states(machine)
        if restrict_reachable
        else tuple(machine.states)
    )
    cls = {s: 0 for s in states}
    while True:
        signatures: dict[Hashable, tuple[Any, ...]] = {}
        for s in states:
            entries = []
            for a in machine.inputs:
                t = machine.transition.get((s, a), UNDEF)
                if _is_marker(t, UNDEF):
                    entries.append(("UNDEF",))
                else:
                    entries.append(("DEF", machine.output[(s, a)], cls[t]))
            signatures[s] = tuple(entries)
        unique: dict[tuple[Any, ...], int] = {}
        new_cls: dict[Hashable, int] = {}
        for s in states:
            sig = signatures[s]
            if sig not in unique:
                unique[sig] = len(unique)
            new_cls[s] = unique[sig]
        if len(set(new_cls.values())) == len(set(cls.values())) and all(
            (new_cls[s] == new_cls[t]) == (cls[s] == cls[t])
            for s in states
            for t in states
        ):
            cls = new_cls
            break
        cls = new_cls
    counts: dict[int, list[Hashable]] = {}
    for s in states:
        counts.setdefault(cls[s], []).append(s)
    n = len(counts)
    # Build the unique minimal quotient partial machine.
    rep_of = {c: members[0] for c, members in counts.items()}
    trans: dict[tuple[int, Hashable], Any] = {}
    out: dict[tuple[int, Hashable], Any] = {}
    for c in sorted(counts):
        rep = rep_of[c]
        for a in machine.inputs:
            t = machine.transition.get((rep, a), UNDEF)
            if _is_marker(t, UNDEF):
                trans[(c, a)] = UNDEF
            else:
                trans[(c, a)] = cls[t]
                out[(c, a)] = machine.output[(rep, a)]
    quotient = PartialTransitionMachine(
        name=f"{machine.name}/minimal",
        states=tuple(sorted(counts)),
        inputs=tuple(machine.inputs),
        outputs=tuple(machine.outputs),
        transition=trans,
        output=out,
        initial=tuple(sorted({cls[s] for s in machine.initial if s in cls})),
    )
    validate_partial_machine(quotient)
    return {
        "class_count": n,
        "classes": {c: tuple(members) for c, members in sorted(counts.items())},
        "class_of": dict(cls),
        "persistent_bits": ceil_log2(n),
        "quotient": quotient,
    }


def check_undefined_equivalence(
    spec: PartialTransitionMachine,
    replacement: PartialTransitionMachine,
    initial_map: Mapping[Hashable, Hashable],
    horizon: int | None = None,
    require_initial: bool = True,
) -> tuple[bool, tuple[Hashable, ...] | None]:
    """Check exact definedness+output equivalence under abort semantics."""
    validate_partial_machine(spec)
    validate_partial_machine(replacement)
    if horizon is not None and horizon < 0:
        raise ValueError("horizon must be nonnegative or None")
    for a in spec.inputs:
        if a not in replacement.inputs:
            raise ValueError(f"replacement missing input {a!r}")
    for s0 in spec.initial:
        if s0 not in initial_map:
            raise ValueError(f"initial_map missing {s0!r}")
        if require_initial and initial_map[s0] not in replacement.initial:
            raise ValueError("initial_map target not in replacement.initial")
    if horizon == 0:
        return True, None
    pair_bound = len(spec.states) * len(replacement.states) * (1 if horizon is None else horizon + 1)
    queue: deque[tuple[Hashable, Hashable, int, tuple[Hashable, ...]]] = deque()
    seen: set[tuple[Hashable, Hashable, int]] = set()
    for s0 in spec.initial:
        u0 = initial_map[s0]
        key = (s0, u0, 0)
        if key not in seen:
            seen.add(key)
            queue.append((s0, u0, 0, ()))
    while queue:
        s, u, depth, word = queue.popleft()
        if horizon is not None and depth >= horizon:
            continue
        for a in spec.inputs:
            ts = spec.transition.get((s, a), UNDEF)
            tu = replacement.transition.get((u, a), UNDEF)
            s_undef = _is_marker(ts, UNDEF)
            u_undef = _is_marker(tu, UNDEF)
            if s_undef != u_undef:
                return False, word + (a,)
            if s_undef:
                continue
            if spec.output[(s, a)] != replacement.output[(u, a)]:
                return False, word + (a,)
            nd = depth + 1
            if horizon is None or nd < horizon:
                key = (ts, tu, 0 if horizon is None else nd)
                if key not in seen:
                    seen.add(key)
                    if len(seen) > pair_bound + len(spec.initial):
                        raise RuntimeError("undefined simulation exceeded finite pair bound")
                    queue.append((ts, tu, 0 if horizon is None else nd, word + (a,)))
    return True, None


def dontcare_to_undefined_abort(spec: DontCareSpec) -> PartialTransitionMachine:
    """Interpret DC entries as missing/undefined (abort), not as free completion.

    A DC transition or DC output is mapped to an undefined transition (abort).
    This gives a controlled side-by-side comparison of the two semantics.
    """
    validate_spec(spec)
    trans: dict[tuple[Hashable, Hashable], Any] = {}
    out: dict[tuple[Hashable, Hashable], Any] = {}
    alphabet = spec.outputs if spec.outputs else (DEFAULT_OBSERVED,)
    default_out = alphabet[0]
    for s in spec.states:
        for a in spec.inputs:
            t = spec.transition[(s, a)]
            o = spec.output[(s, a)]
            if _is_marker(t, DC) or _is_marker(o, DC):
                trans[(s, a)] = UNDEF
            else:
                trans[(s, a)] = t
                out[(s, a)] = o
    return PartialTransitionMachine(
        name=f"{spec.name}[undefined]",
        states=tuple(spec.states),
        inputs=tuple(spec.inputs),
        outputs=tuple(alphabet),
        transition=trans,
        output=out,
        initial=tuple(spec.initial),
    )


def undefined_to_dontcare_free(machine: PartialTransitionMachine) -> DontCareSpec:
    """Interpret missing transitions as free DC entries (comparison direction)."""
    validate_partial_machine(machine)
    trans: dict[tuple[Hashable, Hashable], Any] = {}
    out: dict[tuple[Hashable, Hashable], Any] = {}
    for s in machine.states:
        for a in machine.inputs:
            t = machine.transition.get((s, a), UNDEF)
            if _is_marker(t, UNDEF):
                trans[(s, a)] = DC
                out[(s, a)] = DC
            else:
                trans[(s, a)] = t
                out[(s, a)] = machine.output[(s, a)]
    return DontCareSpec(
        name=f"{machine.name}[free]",
        states=tuple(machine.states),
        inputs=tuple(machine.inputs),
        outputs=tuple(machine.outputs),
        transition=trans,
        output=out,
        initial=tuple(machine.initial),
    )
