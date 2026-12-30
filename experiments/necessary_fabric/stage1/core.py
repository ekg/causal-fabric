"""Exact finite asynchronous local-event worlds for the Necessary Fabric program.

Nothing here assumes a global clock, foliation, spatial lattice, metric, dimension
or fixed graph topology.  A world is a finite collection of sites whose values
change only through named local events.  Histories are finite words of events;
event count (or an explicit rational weight) is a cost, not a time coordinate.

The module is pure standard-library Python and uses exact tuples / ints.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from fractions import Fraction
import heapq
from typing import Any, Callable, Dict, FrozenSet, Iterable, List, Optional, Sequence, Tuple


State = Tuple[Any, ...]


@dataclass(frozen=True)
class Event:
    """A local event.

    ``reads`` is the ordered tuple of sites read by the event.  The write site's
    old value is also supplied to ``rule`` (a local event may depend on the site
    it updates).  ``rule(read_values, old_write_value)`` returns the new value of
    the write site, or None if the event is disabled in that state.  Thus an
    event changes at most one site and reads only the listed sites plus its write
    site; locality is structural, not an assumption about a pre-existing geometry.
    """
    name: str
    reads: Tuple[int, ...]
    write: int
    rule: Callable[[Tuple[Any, ...], Any], Any]
    cost: Fraction = Fraction(1)
    description: str = ""


@dataclass
class World:
    n: int
    initial: State
    events: Dict[str, Event]
    site_names: Tuple[str, ...] = ()
    protocols: Dict[str, Tuple[str, ...]] = field(default_factory=dict)
    description: str = ""
    action_overhead: Fraction = Fraction(0)

    def __post_init__(self) -> None:
        if len(self.initial) != self.n:
            raise ValueError("initial state length must equal n")
        if not self.site_names:
            self.site_names = tuple(f"s{i}" for i in range(self.n))
        for name, ev in self.events.items():
            if ev.name != name:
                raise ValueError(f"event key {name!r} != event name {ev.name!r}")
            if not (0 <= ev.write < self.n):
                raise ValueError("write site out of range")
            for r in ev.reads:
                if not (0 <= r < self.n):
                    raise ValueError("read site out of range")

    def actions(self) -> Tuple[str, ...]:
        """Observer-facing action labels: protocols plus advertised raw events.

        Raw events are actions unless a protocol shares that label (protocols are
        macro interventions).  Internal raw events can still be performed by a
        world's own asynchronous scheduling; the observer action interface lists
        all labels the observer may issue.  For exactness this framework evaluates
        deterministic action words (and compares all words for equivalence).
        """
        labels = set(self.events) | set(self.protocols)
        return tuple(sorted(labels))


def _copy_update(state: State, idx: int, value: Any) -> State:
    out = list(state)
    out[idx] = value
    return tuple(out)


def apply_event(world: World, state: State, event_name: str) -> Optional[State]:
    """Apply one raw local event; return None exactly when disabled."""
    ev = world.events[event_name]
    read_vals = tuple(state[i] for i in ev.reads)
    new_val = ev.rule(read_vals, state[ev.write])
    if new_val is None:
        return None
    return _copy_update(state, ev.write, new_val)


def expand_action(world: World, action: str) -> Tuple[str, ...]:
    if action in world.protocols:
        return world.protocols[action]
    if action in world.events:
        return (action,)
    raise KeyError(f"unknown action {action!r} in world {world.description!r}")


def apply_action(world: World, state: State, action: str) -> Optional[State]:
    """Apply an observer action, expanding a declared macro protocol if any."""
    cur: Optional[State] = state
    for ev_name in expand_action(world, action):
        if cur is None:
            return None
        cur = apply_event(world, cur, ev_name)
    return cur


def run_actions(world: World, state: State, actions: Sequence[str]) -> Optional[State]:
    cur: Optional[State] = state
    for a in actions:
        if cur is None:
            return None
        cur = apply_action(world, cur, a)
    return cur


def expand_actions_to_events(world: World, actions: Sequence[str]) -> Tuple[str, ...]:
    out: List[str] = []
    for a in actions:
        out.extend(expand_action(world, a))
    return tuple(out)


def event_cost(world: World, event_name: str) -> Fraction:
    return world.events[event_name].cost


def realization_cost(world: World, actions: Sequence[str]) -> Fraction:
    total = Fraction(0)
    for a in actions:
        if a in world.protocols:
            total += sum((event_cost(world, e) for e in world.protocols[a]), Fraction(0)) + world.action_overhead
        else:
            total += event_cost(world, a) + world.action_overhead
    return total


def shortest_event_paths(
    world: World,
    init: State,
    actions: Optional[Sequence[str]] = None,
    max_steps: Optional[int] = None,
    max_states: int = 100000,
) -> Dict[State, Tuple[Tuple[str, ...], Fraction]]:
    """Exact Dijkstra over finite state space using event-realization cost.

    Returns a map state -> (minimal action word, minimal rational cost).  No
    global clock or scheduling order is used: a path is a finite sequence of
    local-event/protocol actions.  If ``actions`` is None all advertised actions
    of the world are available.
    """
    acts = tuple(actions) if actions is not None else world.actions()
    start = (init, Fraction(0), ())
    # heap entries: cost, length, counter, state, word
    heap: List[Tuple[Fraction, int, int, State, Tuple[str, ...]]] = [(Fraction(0), 0, 0, init, ())]
    best: Dict[State, Tuple[Tuple[str, ...], Fraction]] = {init: ((), Fraction(0))}
    counter = 1
    while heap:
        cost, length, _, st, word = heapq.heappop(heap)
        if best.get(st) != (word, cost):
            continue
        if max_steps is not None and length >= max_steps:
            continue
        for a in acts:
            nxt = apply_action(world, st, a)
            if nxt is None:
                continue
            ncost = cost + realization_cost(world, (a,))
            nword = word + (a,)
            prev = best.get(nxt)
            if prev is None or ncost < prev[1] or (ncost == prev[1] and (len(nword), nword) < (len(prev[0]), prev[0])):
                best[nxt] = (nword, ncost)
                heapq.heappush(heap, (ncost, length + 1, counter, nxt, nword))
                counter += 1
                if len(best) > max_states:
                    raise RuntimeError("state space exceeded max_states")
    return best


def reachable_states(
    world: World,
    init: State,
    actions: Optional[Sequence[str]] = None,
    max_steps: Optional[int] = None,
) -> Dict[State, Tuple[Tuple[str, ...], Fraction]]:
    return shortest_event_paths(world, init, actions=actions, max_steps=max_steps)


def observation_projection(state: State, read_sites: Sequence[int]) -> Tuple[Any, ...]:
    return tuple(state[i] for i in read_sites)


def observation_trace(
    world: World,
    init: State,
    actions: Sequence[str],
    read_sites: Sequence[int],
) -> Tuple[Tuple[str, Any], ...]:
    """Deterministic observation trace for an action word.

    The trace records the initial read projection and the projection after every
    successful action; an attempted disabled action is recorded as a terminal
    ``disabled`` marker.  This is a behavior, not a state description.
    """
    st: Optional[State] = init
    trace: List[Tuple[str, Any]] = [("obs", observation_projection(init, read_sites))]
    for a in actions:
        st = apply_action(world, st, a) if st is not None else None
        if st is None:
            trace.append(("disabled", a))
            break
        trace.append(("obs", observation_projection(st, read_sites)))
    return tuple(trace)


@dataclass
class InterfaceEquivalence:
    equivalent: bool
    read_sites: Tuple[int, ...]
    actions: Tuple[str, ...]
    relation_size: int
    witness_word: Optional[Tuple[str, ...]] = None
    witness_trace_1: Optional[Tuple[Tuple[str, Any], ...]] = None
    witness_trace_2: Optional[Tuple[Tuple[str, Any], ...]] = None
    min_realization_cost_1: Optional[Fraction] = None
    min_realization_cost_2: Optional[Fraction] = None


def interface_bisimulation(
    w1: World,
    c1: State,
    w2: World,
    c2: State,
    read_sites: Sequence[int],
    actions: Optional[Sequence[str]] = None,
) -> InterfaceEquivalence:
    """Exact finite bisimulation for all finite action words.

    Two worlds are equivalent relative to ``read_sites`` and allowed ``actions``
    iff observations and enabledness agree for every finite word.  This computes
    the reachable product relation; if it is closed under every action and all
    paired states have equal observed projections, the relation is an exact
    bisimulation certificate (not merely a bounded trace test).
    """
    acts = tuple(sorted(set(actions))) if actions is not None else tuple(sorted(set(w1.actions()) | set(w2.actions())))
    for a in acts:
        if a not in w1.actions() or a not in w2.actions():
            # An action advertised by only one world is observable as disabled in
            # the other; keep it and let the product check record the mismatch.
            pass
    start = (c1, c2, ())
    q = deque([start])
    seen = {(c1, c2): ()}
    witness = None
    while q and witness is None:
        s1, s2, word = q.popleft()
        p1 = observation_projection(s1, read_sites)
        p2 = observation_projection(s2, read_sites)
        if p1 != p2:
            witness = (word, observation_trace(w1, c1, word, read_sites), observation_trace(w2, c2, word, read_sites))
            break
        for a in acts:
            n1 = apply_action(w1, s1, a) if a in w1.actions() else None
            n2 = apply_action(w2, s2, a) if a in w2.actions() else None
            if (n1 is None) != (n2 is None):
                nw = word + (a,)
                witness = (nw, observation_trace(w1, c1, nw, read_sites), observation_trace(w2, c2, nw, read_sites))
                break
            if n1 is not None and n2 is not None and (n1, n2) not in seen:
                seen[(n1, n2)] = word + (a,)
                q.append((n1, n2, word + (a,)))
    if witness is not None:
        return InterfaceEquivalence(
            equivalent=False,
            read_sites=tuple(read_sites),
            actions=acts,
            relation_size=len(seen),
            witness_word=witness[0],
            witness_trace_1=witness[1],
            witness_trace_2=witness[2],
        )
    # Realization costs of one-step protocols, as an explicit cost-layer datum.
    c1_cost = min((realization_cost(w1, (a,)) for a in acts if a in w1.actions() and apply_action(w1, c1, a) is not None), default=None)
    c2_cost = min((realization_cost(w2, (a,)) for a in acts if a in w2.actions() and apply_action(w2, c2, a) is not None), default=None)
    return InterfaceEquivalence(
        equivalent=True,
        read_sites=tuple(read_sites),
        actions=acts,
        relation_size=len(seen),
        min_realization_cost_1=c1_cost,
        min_realization_cost_2=c2_cost,
    )


def roles_for_action(state: State, active_sites: Sequence[int]) -> FrozenSet[int]:
    return frozenset(i for i in active_sites if bool(state[i]))


def _shortest_to_predicate(
    world: World,
    init: State,
    allowed_actions: Sequence[str],
    goal: Callable[[State], bool],
    budget: Optional[Fraction],
) -> Optional[Tuple[Tuple[str, ...], Fraction, State]]:
    """Shortest action word (cost, length tie-break) to a state satisfying goal."""
    heap: List[Tuple[Fraction, int, int, State, Tuple[str, ...]]] = [(Fraction(0), 0, 0, init, ())]
    best: Dict[State, Tuple[Tuple[str, ...], Fraction]] = {init: ((), Fraction(0))}
    counter = 1
    while heap:
        cost, length, _, st, word = heapq.heappop(heap)
        if best.get(st) != (word, cost):
            continue
        if goal(st):
            return word, cost, st
        if budget is not None and cost >= budget:
            continue
        for a in allowed_actions:
            nxt = apply_action(world, st, a)
            if nxt is None:
                continue
            ncost = cost + realization_cost(world, (a,))
            if budget is not None and ncost > budget:
                continue
            nword = word + (a,)
            prev = best.get(nxt)
            if prev is None or ncost < prev[1] or (ncost == prev[1] and (len(nword), nword) < (len(prev[0]), prev[0])):
                best[nxt] = (nword, ncost)
                heapq.heappush(heap, (ncost, length + 1, counter, nxt, nword))
                counter += 1
    return None


def organizational_profile(
    world: World,
    init: State,
    active_sites: Sequence[int],
    org_predicate: Callable[[State], bool],
    damage_events: Sequence[str],
    repair_actions: Sequence[str],
    repair_budget: Optional[Fraction],
    internal_actions: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    """Exact operational persistence / repair / generativity profile.

    Definitions (all relative to this explicit world and predicates):
    - ``closed_internal``: every state reachable from ``init`` using only the
      declared internal actions satisfies ``org_predicate``.
    - ``recoverable_from_each_single_damage``: for every reachable state
      satisfying the predicate and every damage event applicable there, a repair
      sequence of cost <= budget reaches a state satisfying the predicate.
    - ``generative``: a reachable state has a strictly larger active-site role set
      than initially, and every applicable single damage from that expanded state
      has a repair sequence (cost <= budget) returning to a state whose role set
      contains the expanded role set.  This distinguishes reproduction/expansion
      from mere persistence or noise.
    """
    acts = tuple(internal_actions) if internal_actions is not None else world.actions()
    reach = reachable_states(world, init, actions=acts)
    initial_roles = roles_for_action(init, active_sites)
    internal_reach = reachable_states(world, init, actions=internal_actions) if internal_actions is not None else reach
    closed_internal = all(org_predicate(s) for s in internal_reach)
    damage_records: List[Dict[str, Any]] = []
    all_recoverable = True
    max_repair_cost = Fraction(0)
    for st, (path, _cost) in sorted(reach.items(), key=lambda kv: (len(kv[1][0]), kv[1][0], repr(kv[0]))):
        if not org_predicate(st):
            continue
        for de in damage_events:
            if de not in world.actions():
                raise KeyError(f"damage event {de!r} not in world")
            dmg = apply_action(world, st, de)
            if dmg is None:
                continue
            res = _shortest_to_predicate(world, dmg, tuple(repair_actions), org_predicate, repair_budget)
            if res is None:
                all_recoverable = False
                damage_records.append({
                    "pre_state": list(st), "damage": de, "damaged_state": list(dmg),
                    "recoverable": False, "repair_word": None, "repair_cost": None,
                    "path_to_pre": list(path),
                })
            else:
                rword, rcost, rstate = res
                max_repair_cost = max(max_repair_cost, rcost)
                damage_records.append({
                    "pre_state": list(st), "damage": de, "damaged_state": list(dmg),
                    "recoverable": True, "repair_word": list(rword), "repair_cost": str(rcost),
                    "repaired_state": list(rstate), "path_to_pre": list(path),
                })

    # Generativity / expanded-role repair.
    expanded_witness: Optional[Dict[str, Any]] = None
    generative = False
    expanded_states = [(s, p) for s, (p, _) in reach.items() if initial_roles < roles_for_action(s, active_sites)]
    for st, path in sorted(expanded_states, key=lambda x: (len(x[1]), x[1], repr(x[0]))):
        goal_roles = roles_for_action(st, active_sites)
        ok = True
        damages: List[Dict[str, Any]] = []
        for de in damage_events:
            dmg = apply_action(world, st, de)
            if dmg is None:
                continue
            res = _shortest_to_predicate(
                world, dmg, tuple(repair_actions),
                lambda s, gr=goal_roles: gr.issubset(roles_for_action(s, active_sites)),
                repair_budget,
            )
            if res is None:
                ok = False
                damages.append({"damage": de, "recoverable_to_expanded_roles": False})
            else:
                damages.append({"damage": de, "recoverable_to_expanded_roles": True,
                                "repair_word": list(res[0]), "repair_cost": str(res[1])})
        rec = {
            "expanded_state": list(st), "path": list(path),
            "initial_roles": sorted(initial_roles), "expanded_roles": sorted(goal_roles),
            "new_roles": sorted(goal_roles - initial_roles),
            "damage_repairs": damages, "expanded_recoverable": ok,
        }
        if expanded_witness is None:
            expanded_witness = rec
        if ok:
            generative = True
            expanded_witness = rec
            break

    finite_states = sorted(repr(s) for s in reach)
    return {
        "world": world.description,
        "n_sites": world.n,
        "initial_state": list(init),
        "initial_roles": sorted(initial_roles),
        "reachable_state_count": len(reach),
        "reachable_states": finite_states,
        "closed_internal": closed_internal,
        "recoverable_from_each_single_damage": all_recoverable,
        "max_repair_cost": str(max_repair_cost),
        "damage_records": damage_records,
        "new_structure_reachable": expanded_witness is not None,
        "generative": generative,
        "expanded_witness": expanded_witness,
        "definition_note": (
            "Exact finite-action semantics: reachable states via finite event/protocol words; "
            "event count is an explicit cost, not global time."
        ),
    }
