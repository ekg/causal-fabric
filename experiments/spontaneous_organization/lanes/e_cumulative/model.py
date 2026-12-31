"""Exact finite generator for the Lane-E cumulative-organization prototype.

Declared specialisation (not a target-universe assumption): a finite path of
``n`` sites, each holding ``0`` (raw) or one of ``K`` declared module types
``1..K``.  Constructive events are local one- or two-site rewrites; disruption
is a separate intervention.  No global clock, probability or observer is built
into the generator.  Observer abstractions and evaluators live in
``observers.py``; controls live in ``controls.py``.

Modes
-----
cumulative
    seed: raw -> 1 anywhere; lift_t: raw target adjacent to type t -> t+1
    (catalyst persists).  No copy event in the pure ladder.
cumulative_copy
    cumulative plus copy_t: raw target adjacent to type t -> t.
replication
    seed plus copy_t only; no lift.  From raw only type 1 is reachable.
differentiation
    independent seed_t: raw -> t for every t=1..K; no cross-type enabling.
retention_ablation
    seed plus burn_lift_t: raw target adjacent to type t -> t+1 and the
    catalyst site -> raw (catalyst consumed).  Same type/rule counts as
    cumulative, different retention structure.

All constructive events strictly increase the sum of site labels, so the
constructive reachability graph is a finite DAG.  Disruption is never part of
constructive reachability; it is used only by explicit recovery measures.
"""
from __future__ import annotations

from collections import defaultdict, deque
from fractions import Fraction
from typing import Callable, Dict, Iterable, List, NamedTuple, Optional, Sequence, Set, Tuple

RAW = 0
MODES = (
    "cumulative",
    "cumulative_copy",
    "replication",
    "differentiation",
    "retention_ablation",
)


class Event(NamedTuple):
    """One enabled event instance; ``state`` is the successor state."""

    kind: str
    target: int
    written: int
    neighbor: Optional[int]
    state: Tuple[int, ...]
    source_type: int


def neighbors(i: int, n: int) -> List[int]:
    """Declared path interaction neighbourhood."""
    return [j for j in (i - 1, i + 1) if 0 <= j < n]


def path_edges(n: int) -> List[Tuple[int, int]]:
    return [(i, i + 1) for i in range(n - 1)]


def rule_table(K: int) -> List[Dict[str, object]]:
    """Machine-readable rule table (independent of a particular state)."""
    rows: List[Dict[str, object]] = [
        {
            "kind": "seed",
            "modes": ["cumulative", "cumulative_copy", "replication", "retention_ablation"],
            "precondition": "target is raw",
            "write": "target := 1",
        },
        {
            "kind": "lift",
            "modes": ["cumulative", "cumulative_copy"],
            "precondition": "target is raw and a path neighbour holds t, 1 <= t < K",
            "write": "target := t+1; catalyst unchanged",
        },
        {
            "kind": "copy",
            "modes": ["cumulative_copy", "replication"],
            "precondition": "target is raw and a path neighbour holds t, 1 <= t <= K",
            "write": "target := t; catalyst unchanged",
        },
        {
            "kind": "seed_type",
            "modes": ["differentiation"],
            "precondition": "target is raw",
            "write": "target := t for any t in 1..K",
        },
        {
            "kind": "burn_lift",
            "modes": ["retention_ablation"],
            "precondition": "target is raw and a path neighbour holds t, 1 <= t < K",
            "write": "target := t+1 and neighbour := 0 (catalyst consumed)",
        },
        {
            "kind": "disrupt",
            "modes": list(MODES),
            "precondition": "site non-raw",
            "write": "site := 0 (disturbance; excluded from constructive reachability)",
        },
    ]
    return rows


def enabled_events(
    state: Sequence[int], n: int, K: int, mode: str
) -> List[Event]:
    """All constructive event instances enabled at ``state``.

    Event order is deterministic (target ascending, then rule family, then
    neighbour).  Distinct neighbours of the same type count as distinct event
    instances even when they yield the same successor state.
    """
    if mode not in MODES:
        raise ValueError(f"unknown mode {mode!r}")
    x = list(state)
    out: List[Event] = []

    if mode in ("cumulative", "cumulative_copy", "replication", "retention_ablation"):
        for i in range(n):
            if x[i] == RAW:
                y = x.copy()
                y[i] = 1
                out.append(Event("seed", i, 1, None, tuple(y), 0))

    if mode == "differentiation":
        for i in range(n):
            if x[i] == RAW:
                for t in range(1, K + 1):
                    y = x.copy()
                    y[i] = t
                    out.append(Event("seed_type", i, t, None, tuple(y), 0))

    if mode in ("cumulative_copy", "replication"):
        for i in range(n):
            if x[i] == RAW:
                for j in neighbors(i, n):
                    t = x[j]
                    if t > 0:
                        y = x.copy()
                        y[i] = t
                        out.append(Event("copy", i, t, j, tuple(y), t))

    if mode in ("cumulative", "cumulative_copy"):
        for i in range(n):
            if x[i] == RAW:
                for j in neighbors(i, n):
                    t = x[j]
                    if 1 <= t < K:
                        y = x.copy()
                        y[i] = t + 1
                        out.append(Event("lift", i, t + 1, j, tuple(y), t))

    if mode == "retention_ablation":
        for i in range(n):
            if x[i] == RAW:
                for j in neighbors(i, n):
                    t = x[j]
                    if 1 <= t < K:
                        y = x.copy()
                        y[i] = t + 1
                        y[j] = RAW
                        out.append(Event("burn_lift", i, t + 1, j, tuple(y), t))

    return out


def disruption_events(state: Sequence[int]) -> List[Event]:
    """Single-site disturbance events; kept out of constructive reachability."""
    x = list(state)
    out: List[Event] = []
    for i, v in enumerate(x):
        if v != RAW:
            y = x.copy()
            y[i] = RAW
            out.append(Event("disrupt", i, RAW, None, tuple(y), v))
    return out


def all_events(state: Sequence[int], n: int, K: int, mode: str) -> List[Event]:
    return enabled_events(state, n, K, mode) + disruption_events(state)


def successor_states(
    state: Sequence[int], n: int, K: int, mode: str
) -> List[Tuple[int, ...]]:
    seen: Set[Tuple[int, ...]] = set()
    out: List[Tuple[int, ...]] = []
    for ev in enabled_events(state, n, K, mode):
        if ev.state not in seen:
            seen.add(ev.state)
            out.append(ev.state)
    return out


def bfs(
    start: Tuple[int, ...],
    n: int,
    K: int,
    mode: str,
    max_depth: Optional[int] = None,
    with_parents: bool = False,
):
    """Exact breadth-first construction distances from ``start``.

    With ``with_parents=True`` returns ``(dist, parent_event)`` where
    ``parent_event[state] = (parent_state, Event)`` for the discovering edge.
    """
    dist: Dict[Tuple[int, ...], int] = {start: 0}
    parents: Dict[Tuple[int, ...], Tuple[Tuple[int, ...], Event]] = {}
    q: deque[Tuple[int, ...]] = deque([start])
    while q:
        u = q.popleft()
        du = dist[u]
        if max_depth is not None and du >= max_depth:
            continue
        for ev in enabled_events(u, n, K, mode):
            v = ev.state
            if v not in dist:
                dist[v] = du + 1
                parents[v] = (u, ev)
                q.append(v)
    if with_parents:
        return dist, parents
    return dist


def shortest_to_predicate(
    start: Tuple[int, ...],
    predicate: Callable[[Tuple[int, ...]], bool],
    n: int,
    K: int,
    mode: str,
) -> Tuple[Optional[int], Optional[Tuple[int, ...]], List[Event]]:
    """Return (distance, witness state, event path) to first satisfying state."""
    dist, parents = bfs(start, n, K, mode, with_parents=True)
    candidates = sorted(
        ((dd, s) for s, dd in dist.items() if predicate(s)), key=lambda t: (t[0], t[1])
    )
    if not candidates:
        return None, None, []
    dd, goal = candidates[0]
    path: List[Event] = []
    cur = goal
    while cur != start:
        prev, ev = parents[cur]
        path.append(ev)
        cur = prev
    path.reverse()
    return dd, goal, path


def shortest_to_type(
    start: Tuple[int, ...], target_type: int, n: int, K: int, mode: str
):
    return shortest_to_predicate(
        start, lambda s: target_type in s, n, K, mode
    )


def simultaneous_cost(types: Iterable[int], n: int, K: int, mode: str):
    wanted = set(types)
    s0 = (RAW,) * n
    return shortest_to_predicate(s0, lambda s: wanted <= set(s), n, K, mode)


def primitive_outcomes(n: int, K: int, mode: str) -> Set[int]:
    """Outcome values writable by a single event from all-raw (no organisation)."""
    s0 = (RAW,) * n
    return {ev.written for ev in enabled_events(s0, n, K, mode) if ev.written != RAW}


def effect_values(
    state: Tuple[int, ...], n: int, K: int, mode: str
) -> Set[int]:
    """All non-raw values writable by one enabled constructive event from state."""
    return {ev.written for ev in enabled_events(state, n, K, mode) if ev.written != RAW}


def present_types(state: Sequence[int]) -> Set[int]:
    return {v for v in state if v != RAW}


def novel_outcomes(
    state: Tuple[int, ...], n: int, K: int, mode: str
) -> Set[int]:
    """Effect values neither already present nor primitive from all-raw.

    This is the observer-relative finite analogue of a qualitatively new
    one-step transformation outcome: producing an outcome outside the
    primitive menu and outside the current repertoire.
    """
    return effect_values(state, n, K, mode) - present_types(state) - primitive_outcomes(n, K, mode)


def chain_state(depth: int, n: int) -> Tuple[int, ...]:
    """Canonical accumulated chain 1,2,...,depth, then raw sites."""
    if depth < 0 or depth > n:
        raise ValueError("depth must lie in 0..n")
    return tuple(range(1, depth + 1)) + (RAW,) * (n - depth)


def copies_state(k: int, n: int) -> Tuple[int, ...]:
    """Matched-count control: k copies of type 1, same token count/cost."""
    if k < 0 or k > n:
        raise ValueError("k must lie in 0..n")
    return (1,) * k + (RAW,) * (n - k)


def full_states_reachable(n: int, K: int, mode: str) -> Dict[str, object]:
    s0 = (RAW,) * n
    dist = bfs(s0, n, K, mode)
    full = [s for s in dist if all(v != RAW for v in s)]
    terminal = [s for s in dist if not enabled_events(s, n, K, mode)]
    return {
        "reachable_states": len(dist),
        "reachable_full_states": len(full),
        "terminal_constructive_states": len(terminal),
        "terminal_equals_full": set(full) == set(terminal),
        "max_filled": max((sum(v != RAW for v in s) for s in dist), default=0),
        "max_distinct_types": max(
            (len(present_types(s)) for s in dist), default=0
        ),
        "max_effect_size": max(
            (len(effect_values(s, n, K, mode)) for s in dist), default=0
        ),
    }


def recovery_rows(
    state: Tuple[int, ...], n: int, K: int, mode: str
) -> List[Dict[str, object]]:
    """Exact single-site disruption recovery costs (additional events).

    For each occupied site: disrupt that site once, then compute shortest
    constructive distance to (a) the exact original state and (b) any state
    containing all type values present in the original state.  Zero disruption
    cost is not included; the result is the constructive repair cost.
    """
    rows: List[Dict[str, object]] = []
    original_types = present_types(state)
    for i, v in enumerate(state):
        if v == RAW:
            continue
        disrupted = list(state)
        disrupted[i] = RAW
        disrupted_t = tuple(disrupted)
        dist = bfs(disrupted_t, n, K, mode)
        exact = dist.get(state)
        typeset = None
        for s, dd in sorted(dist.items(), key=lambda t: (t[1], t[0])):
            if original_types <= present_types(s):
                typeset = dd
                break
        rows.append(
            {
                "site": i,
                "lost_type": v,
                "repair_exact": exact,
                "repair_typeset": typeset,
            }
        )
    return rows


def random_constructive_schedule(
    n: int,
    K: int,
    mode: str = "cumulative",
    weight: str = "event_instances",
) -> Dict[str, object]:
    """Exact terminal distribution under uniform random constructive play.

    Every constructive event strictly increases the sum of site labels, so the
    constructive graph is a DAG and exact probability propagation by increasing
    sum is well defined.  ``weight='event_instances'`` chooses uniformly among
    enabled event instances; ``weight='successor_states'`` chooses uniformly
    among distinct enabled successor states.
    """
    s0 = (RAW,) * n
    events_by_state: Dict[Tuple[int, ...], List[Event]] = {}
    prob: Dict[Tuple[int, ...], Fraction] = defaultdict(Fraction, {s0: Fraction(1)})
    terminal: Dict[Tuple[int, ...], Fraction] = defaultdict(Fraction)

    # Discover all reachable states first.
    dist = bfs(s0, n, K, mode)
    for s in dist:
        events_by_state[s] = enabled_events(s, n, K, mode)

    for s in sorted(dist, key=lambda t: (sum(t), t)):
        p = prob.get(s, Fraction(0))
        if p == 0:
            continue
        evs = events_by_state[s]
        if not evs:
            terminal[s] += p
            continue
        if weight == "event_instances":
            share = p / len(evs)
            for ev in evs:
                prob[ev.state] += share
        elif weight == "successor_states":
            by_next = {ev.state for ev in evs}
            share = p / len(by_next)
            for y in by_next:
                prob[y] += share
        else:
            raise ValueError("weight must be event_instances or successor_states")

    # Any probability left in non-terminal states is impossible after DAG sweep;
    # keep an explicit check for the caller.
    residual = sum(
        p
        for s, p in prob.items()
        if p != 0 and events_by_state[s]
    )
    terminal_total = sum(terminal.values(), Fraction(0))

    level_dist: Dict[int, Fraction] = defaultdict(Fraction)
    for s, p in terminal.items():
        level_dist[max(s) if any(s) else 0] += p

    return {
        "n": n,
        "K": K,
        "mode": mode,
        "weight": weight,
        "num_reachable_states": len(dist),
        "num_terminal_states": len(terminal),
        "terminal_total_probability": str(terminal_total),
        "residual_nonterminal_probability": str(residual),
        "expected_max_level": float(
            sum((max(s) if any(s) else 0) * p for s, p in terminal.items())
        ),
        "prob_max_level": {str(k): str(v) for k, v in sorted(level_dist.items())},
        "prob_contains_K": str(
            sum((p for s, p in terminal.items() if K in s), Fraction(0))
        ),
        "prob_all_type_1": str(terminal.get((1,) * n, Fraction(0))),
        "terminal_all_full": all(all(v != RAW for v in s) for s in terminal),
    }


def scale_state_space_bound(n: int, K: int) -> Dict[str, int]:
    """Trivial finite-state ceiling: any fixed finite world is bounded."""
    return {
        "n_sites": n,
        "K_types": K,
        "raw_plus_types": K + 1,
        "state_space_size": (K + 1) ** n,
        "max_effect_outcome_types": K,
        "max_distinct_present_types": min(n, K),
    }


def mode_summary(n: int, K: int) -> Dict[str, object]:
    """Compact reachability/terminal summary for every mode."""
    out: Dict[str, object] = {}
    for mode in MODES:
        row = full_states_reachable(n, K, mode)
        row["primitive_outcomes"] = sorted(primitive_outcomes(n, K, mode))
        row["state_space"] = (K + 1) ** n
        out[mode] = row
    return out
