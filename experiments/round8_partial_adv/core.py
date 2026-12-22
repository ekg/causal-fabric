"""Round 8 lane C4: fresh adversarial checkers for clock-free partial observation
and feedback realization claims.

Independent finite semantics.  Nothing here imports Round 6/7 solver code;
prior lanes are only compared by values copied into fixtures.

Objects
-------
InterfaceProcess
    Finite time-invariant partial deterministic event transducer:
    ``states``, nonempty ``initial``, declared ``alphabet`` and
    ``transition[(state, event)] -> state``.  No global time index.

Bus / product
    ``compose(processes, events, projections)`` where ``events`` is the finite
    global alphabet and ``projections[i][e]`` is the local event of component i
    participating in global event ``e`` (missing key = component stutters).

Observation
    ``observation`` maps a raw event label to an observable label or the
    sentinel ``HIDDEN``.  Observed trace language is the projection of the raw
    trace language (at most ``horizon`` raw global events unless explicitly
    noted otherwise).

Cost
    Reachable state count union over layers ``0..h``, ceil-log2 bits, enabled
    transition entries out of layers ``0..h-1``.  All exact integers.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from typing import Any, Hashable, Iterable, Mapping, Sequence

HIDDEN = object()


def ceil_log2(n: int) -> int:
    if n < 1:
        raise ValueError("ceil_log2 expects positive count")
    return 0 if n == 1 else (n - 1).bit_length()


@dataclass(frozen=True)
class InterfaceProcess:
    name: str
    states: tuple[Hashable, ...]
    initial: tuple[Hashable, ...]
    alphabet: tuple[Hashable, ...]
    transition: Mapping[tuple[Hashable, Hashable], Hashable]

    def validate(self) -> None:
        ss = set(self.states)
        aa = set(self.alphabet)
        if not ss or len(ss) != len(self.states):
            raise ValueError(f"{self.name}: bad states")
        if not self.initial or not set(self.initial) <= ss:
            raise ValueError(f"{self.name}: bad initial set")
        if len(aa) != len(self.alphabet):
            raise ValueError(f"{self.name}: duplicate alphabet labels")
        for (s, e), t in self.transition.items():
            if s not in ss or e not in aa or t not in ss:
                raise ValueError(f"{self.name}: bad transition {(s, e, t)!r}")

    def enabled(self, state: Hashable) -> tuple[Hashable, ...]:
        return tuple(e for e in self.alphabet if (state, e) in self.transition)


def project_word(word: Sequence[Hashable], obs: Mapping[Hashable, Any]) -> tuple[Any, ...]:
    return tuple(obs[e] for e in word if obs[e] is not HIDDEN)


def trace_pairs(
    proc: InterfaceProcess,
    horizon: int,
    initial: Iterable[Hashable] | None = None,
) -> set[tuple[tuple[Hashable, ...], Hashable]]:
    """All (word, end_state) with word length <= horizon from declared initial."""
    if horizon < 0:
        raise ValueError("horizon must be >= 0")
    init = tuple(proc.initial if initial is None else initial)
    proc.validate()
    layer: set[tuple[tuple[Hashable, ...], Hashable]] = {((), s) for s in init}
    out = set(layer)
    for _ in range(horizon):
        nxt: set[tuple[tuple[Hashable, ...], Hashable]] = set()
        for word, s in layer:
            for e in proc.enabled(s):
                w2 = word + (e,)
                s2 = proc.transition[(s, e)]
                if (w2, s2) not in out:
                    nxt.add((w2, s2))
        out |= nxt
        layer = nxt
        if not layer:
            break
    return out


def trace_language(
    proc: InterfaceProcess,
    horizon: int,
    initial: Iterable[Hashable] | None = None,
) -> set[tuple[Hashable, ...]]:
    return {w for w, _s in trace_pairs(proc, horizon, initial)}


def observed_language(
    proc: InterfaceProcess,
    horizon: int,
    obs: Mapping[Hashable, Any],
    initial: Iterable[Hashable] | None = None,
) -> set[tuple[Any, ...]]:
    """Projection of all raw traces of length <= horizon."""
    return {
        project_word(w, obs)
        for w in trace_language(proc, horizon, initial)
    }


def reachable_layers(
    proc: InterfaceProcess,
    horizon: int,
    initial: Iterable[Hashable] | None = None,
) -> list[set[Hashable]]:
    init = set(proc.initial if initial is None else initial)
    layers: list[set[Hashable]] = [init]
    for _ in range(horizon):
        nxt: set[Hashable] = set()
        for s in layers[-1]:
            for e in proc.enabled(s):
                nxt.add(proc.transition[(s, e)])
        layers.append(nxt)
    return layers


def state_cost_profile(
    proc: InterfaceProcess,
    horizon: int,
    initial: Iterable[Hashable] | None = None,
) -> dict[str, Any]:
    """Reachable union state count/bits and enabled entries out of layers <h."""
    layers = reachable_layers(proc, horizon, initial)
    union = set().union(*layers)
    entries = 0
    for layer in layers[:horizon]:
        for s in layer:
            entries += len(proc.enabled(s))
    return {
        "states": len(union),
        "bits": ceil_log2(len(union)),
        "entries": entries,
        "layer_sizes": [len(x) for x in layers],
    }


# ---------------------------------------------------------------------------
# Bus composition (feedback is shared-event cyclic bus composition)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Bus:
    events: tuple[Hashable, ...]
    # projections[i][e] = local event for component i, or absent if stuttering
    projections: tuple[Mapping[Hashable, Hashable], ...]


def compose(processes: Sequence[InterfaceProcess], bus: Bus) -> InterfaceProcess:
    for p in processes:
        p.validate()
    if len(processes) != len(bus.projections):
        raise ValueError("bus projection arity mismatch")
    for e in bus.events:
        if not any(e in proj for proj in bus.projections):
            raise ValueError(f"global event {e!r} projected to no component")
    states = tuple(product(*(p.states for p in processes)))
    initial = tuple(product(*(p.initial for p in processes)))
    trans: dict[tuple[tuple, Hashable], tuple] = {}
    for vec in states:
        for e in bus.events:
            target = list(vec)
            enabled = True
            for i, p in enumerate(processes):
                proj = bus.projections[i]
                if e in proj:
                    le = proj[e]
                    if (vec[i], le) not in p.transition:
                        enabled = False
                        break
                    target[i] = p.transition[(vec[i], le)]
            if enabled:
                trans[(vec, e)] = tuple(target)
    return InterfaceProcess(
        name="(" + " x ".join(p.name for p in processes) + ")",
        states=states,
        initial=initial,
        alphabet=bus.events,
        transition=trans,
    )


def product_trace_formula(
    processes: Sequence[InterfaceProcess],
    bus: Bus,
    horizon: int,
) -> set[tuple[Hashable, ...]]:
    """Independent RHS: global words length <= h whose projections are local traces."""
    # local trace languages length <= horizon (projection length <= global length)
    locals_ = [trace_language(p, horizon) for p in processes]
    out = set()
    for length in range(horizon + 1):
        for w in product(bus.events, repeat=length):
            ok = True
            for i, proj in enumerate(bus.projections):
                local_word = tuple(proj[e] for e in w if e in proj)
                if local_word not in locals_[i]:
                    ok = False
                    break
            if ok:
                out.add(w)
    return out
