#!/usr/bin/env python3
"""D2 exact finite local-event model for minimal self-maintaining causal organizations.

This module is the operational core for Round-2 Program D note
``D2_minimal_self_maintaining.md``.  It deliberately implements a very small,
transparent finite semantics so every predicate can be computed by exhaustive
enumeration and every claim has an exact certificate.

Model
-----
A world ``W`` has a finite ordered list of sites ``0..n-1``, a finite alphabet
per site, and a finite list of events.  An event ``e`` has a read/write
footprint (a tuple of sites) and writes exactly one site ``e.write``.  Its
deterministic partial local rule receives the current values at all sites in
its footprint and returns either ``None`` (disabled) or a new value for
``e.write``.  No global clock, adjacency, metric, scheduler or probability law
is posited.  A finite history is a legal event word; its length is the event
cost, not a physical time.

A state is *role-active* at site ``i`` when its local value lies in
``active_values[i]``.  For a set ``K`` of sites,
``active_set(x)`` is the set of role-active sites.  ``Collect(K)`` is the set
of states with exactly active set ``K``.

Operational predicates on a nonempty site set K
-----------------------------------------------
* ``type_closure(K)``: every role in K has a local event that can produce or
  refresh it using only active roles in K (plus raw values).  Static,
  type-level production support; ignores reachability, order, loss and damage.
* ``leak_free(K)``: from every state in ``Collect(K)``, no enabled event can
  activate a site outside K (chemical-organisation style closure).
* ``regenerative_closure(K)``: from every state in ``Collect(K \\ {r})``, for
  every r in K, there is a finite legal history to ``Collect(K)`` all of whose
  states have active set contained in K.  Every lost single role is
  regenerable from the remaining roles alone.
* ``guarded_local(K)``: no event can create a K-role from a K-local
  assignment (all active sites in the local footprint lie in K) in which no
  K-role is active.  This is the maintenance-local self-enabling guard.
* ``guarded_global(K)``: no event can create a K-role from any local
  assignment in which no K-role is active (roles outside K may be active).
* ``one_shot_repair_core(K)``: for every state in ``Collect(K)`` and every
  reset of one active site of K to raw 0, there is a finite legal history back
  to ``Collect(K)`` (full event family, intermediate states unrestricted).
* ``d_closure(K)``: Team-1-style robust repair closure: the attractor
  ``Attr(K) = {x : x can reach Collect(K)}`` is closed under resetting any
  single active site to raw 0.  This quantifies over damage during repair.
* ``gateway(K, g)``: capability site g is reachable from x0 in the intact
  world, and unreachable after removing K from x0 and deleting all events
  that can create K-roles.

Minimal cores and ablations
---------------------------
A *minimal core* for predicate P is an inclusion-minimal nonempty K with P(K).
Two ablation semantics are kept separate:

* *state ablation* resets sites K in a reference state x_ref to raw 0 and asks
  whether a target state predicate O is still reachable;
* *rule ablation* deletes every event that can create a K-role and asks
  whether any nonempty regenerative core remains.

All predicates are exact Boolean functions on finite state spaces; no floating
point, sampling, or asymptotic claim is used.
"""
from __future__ import annotations

import itertools
from collections import deque
from dataclasses import dataclass
from typing import Callable, Dict, FrozenSet, Iterable, List, Optional, Sequence, Set, Tuple

State = Tuple[int, ...]
Rule = Callable[[Tuple[int, ...]], Optional[int]]


@dataclass(frozen=True)
class Event:
    name: str
    footprint: Tuple[int, ...]
    write: int
    rule: Rule


def _event_analyses(
    event: Event,
    alphabets: Tuple[Tuple[int, ...], ...],
    active_values: Tuple[FrozenSet[int], ...],
) -> Tuple[Tuple[Tuple[int, ...], int, FrozenSet[int], bool], ...]:
    """Enumerate all enabled local assignments of one event.

    Each record is ``(vals, out, active_sites, creation)`` where
    ``active_sites`` are the role-active sites in the local footprint and
    ``creation`` says the write site becomes role-active from a non-active
    old value.
    """
    sites = event.footprint
    if event.write not in sites:
        raise ValueError(f"event {event.name} footprint must include write site")
    out_records = []
    for vals in itertools.product(*(alphabets[i] for i in sites)):
        out = event.rule(vals)
        if out is None:
            continue
        if out not in alphabets[event.write]:
            raise ValueError(
                f"event {event.name} returned {out!r} outside alphabet of site {event.write}"
            )
        active_sites = frozenset(
            site
            for site, value in zip(sites, vals)
            if value in active_values[site]
        )
        creation = (out in active_values[event.write]) and (
            event.write not in active_sites
        )
        out_records.append((tuple(vals), int(out), active_sites, creation))
    return tuple(out_records)


class World:
    """Finite local-event world with exact state graph and cached analyses."""

    def __init__(
        self,
        name: str,
        site_names: Sequence[str],
        alphabets: Sequence[Sequence[int]],
        active_values: Sequence[Iterable[int]],
        events: Sequence[Event],
        x0: Sequence[int],
        description: str = "",
    ) -> None:
        self.name = name
        self.site_names = tuple(str(s) for s in site_names)
        self.n = len(self.site_names)
        if len(alphabets) != self.n or len(active_values) != self.n:
            raise ValueError("alphabets/active_values must match site_names")
        self.alphabets = tuple(tuple(int(v) for v in a) for a in alphabets)
        self.alphabet_sets = tuple(frozenset(a) for a in self.alphabets)
        self.active_values = tuple(frozenset(int(v) for v in av) for av in active_values)
        for i in range(self.n):
            if 0 not in self.alphabet_sets[i]:
                raise ValueError("raw value 0 must belong to every alphabet")
            if 0 in self.active_values[i]:
                raise ValueError("raw value 0 must not be role-active")
        self.events = tuple(events)
        event_names = [e.name for e in self.events]
        if len(set(event_names)) != len(event_names):
            raise ValueError("event names must be unique")
        for e in self.events:
            if not (0 <= e.write < self.n):
                raise ValueError(f"event {e.name} write site out of range")
            for s in e.footprint:
                if not (0 <= s < self.n):
                    raise ValueError(f"event {e.name} footprint site out of range")
            if len(set(e.footprint)) != len(e.footprint):
                raise ValueError(f"event {e.name} footprint must not repeat sites")
        self.x0 = tuple(int(v) for v in x0)
        if len(self.x0) != self.n:
            raise ValueError("x0 length mismatch")
        for i, v in enumerate(self.x0):
            if v not in self.alphabet_sets[i]:
                raise ValueError("x0 value outside alphabet")
        self.description = description

        self.states: Tuple[State, ...] = tuple(itertools.product(*self.alphabets))
        self.state_set: FrozenSet[State] = frozenset(self.states)
        self.analyses: Dict[str, Tuple[Tuple[Tuple[int, ...], int, FrozenSet[int], bool], ...]] = {
            e.name: _event_analyses(e, self.alphabets, self.active_values)
            for e in self.events
        }
        self._active_cache: Dict[State, FrozenSet[int]] = {
            s: frozenset(
                i for i, v in enumerate(s) if v in self.active_values[i]
            )
            for s in self.states
        }
        # Forward graph: enabled event transitions to a *different* state.
        self._succ_cache: Dict[State, FrozenSet[State]] = {}
        for s in self.states:
            nxt: Set[State] = set()
            for e in self.events:
                t = self.apply(s, e)
                if t is not None and t != s:
                    nxt.add(t)
            self._succ_cache[s] = frozenset(nxt)
        # Reverse graph for distance-to-target queries.
        self._pred_cache: Dict[State, Set[State]] = {s: set() for s in self.states}
        for s in self.states:
            for t in self._succ_cache[s]:
                self._pred_cache[t].add(s)

    # -- basic state helpers -------------------------------------------------

    def validate_state(self, state: State) -> None:
        if len(state) != self.n:
            raise ValueError("state length mismatch")
        for i, v in enumerate(state):
            if v not in self.alphabet_sets[i]:
                raise ValueError(f"state value outside alphabet at site {i}")

    def active_set(self, state: State) -> FrozenSet[int]:
        return self._active_cache[state]

    def active_count(self, state: State) -> int:
        return len(self._active_cache[state])

    def states_with_active(self, K: Iterable[int]) -> Tuple[State, ...]:
        target = frozenset(int(i) for i in K)
        return tuple(s for s in self.states if self._active_cache[s] == target)

    def all_role_sites(self) -> Tuple[int, ...]:
        return tuple(sorted({i for i in range(self.n)}))

    # -- transitions ---------------------------------------------------------

    def apply(self, state: State, event: Event) -> Optional[State]:
        vals = tuple(state[i] for i in event.footprint)
        out = event.rule(vals)
        if out is None:
            return None
        out = int(out)
        if out not in self.alphabet_sets[event.write]:
            raise ValueError(
                f"event {event.name} returned value outside alphabet at site {event.write}"
            )
        if out == state[event.write]:
            return state
        lst = list(state)
        lst[event.write] = out
        return tuple(lst)

    def enabled_events(self, state: State) -> Tuple[Tuple[Event, State], ...]:
        out: List[Tuple[Event, State]] = []
        for e in self.events:
            t = self.apply(state, e)
            if t is not None:
                out.append((e, t))
        return tuple(out)

    def successors(self, state: State) -> FrozenSet[State]:
        return self._succ_cache[state]

    def reachable_from(self, src: State) -> FrozenSet[State]:
        self.validate_state(src)
        seen: Set[State] = {src}
        q = deque([src])
        while q:
            x = q.popleft()
            for y in self._succ_cache[x]:
                if y not in seen:
                    seen.add(y)
                    q.append(y)
        return frozenset(seen)

    def reverse_distances_to(self, targets: Iterable[State]) -> Dict[State, int]:
        """Exact shortest legal-event distance from every state that reaches targets."""
        target_list = tuple(dict.fromkeys(tuple(t) for t in targets))
        for t in target_list:
            self.validate_state(t)
        dist: Dict[State, int] = {}
        q: deque[State] = deque()
        for t in target_list:
            if t not in dist:
                dist[t] = 0
                q.append(t)
        while q:
            y = q.popleft()
            dy = dist[y]
            for x in self._pred_cache[y]:
                if x not in dist:
                    dist[x] = dy + 1
                    q.append(x)
        return dist

    def shortest_distance(self, src: State, targets: Iterable[State]) -> Optional[int]:
        return self.reverse_distances_to(targets).get(src)

    # -- derived worlds ------------------------------------------------------

    def with_events(self, new_events: Sequence[Event], new_x0: Optional[State] = None) -> "World":
        return World(
            self.name,
            self.site_names,
            self.alphabets,
            tuple(set(av) for av in self.active_values),
            new_events,
            self.x0 if new_x0 is None else new_x0,
            self.description,
        )

    def subset_key(self, K: Iterable[int]) -> str:
        ks = sorted(int(i) for i in K)
        return ",".join(self.site_names[i] for i in ks)

    def state_list(self, states: Iterable[State]) -> List[List[int]]:
        return [list(s) for s in sorted(states)]


# ---------------------------------------------------------------------------
# Operational predicates
# ---------------------------------------------------------------------------

def type_closure(W: World, K: Iterable[int]) -> bool:
    """Every role in K has a K-local producer/refresher event (static).

    A write counts when it makes the role active from an inactive old value,
    or when the role was already active and the write is a non-decreasing
    refresh (old <= out in the declared integer alphabet).  Pure degradation
    writes (e.g. lifetime 2 -> 1 while both values are role-active) do not
    count as production.
    """
    Kset = frozenset(int(i) for i in K)
    if not Kset:
        return False
    for r in Kset:
        found = False
        for e in W.events:
            if e.write != r:
                continue
            pos = e.footprint.index(e.write)
            for vals, out, active_sites, _creation in W.analyses[e.name]:
                if active_sites <= Kset and out in W.active_values[r]:
                    old = vals[pos]
                    old_active = old in W.active_values[r]
                    if (not old_active) or (out >= old):
                        found = True
                        break
            if found:
                break
        if not found:
            return False
    return True


def leak_free(W: World, K: Iterable[int]) -> bool:
    """No event from an exact-K state activates a site outside K."""
    Kset = frozenset(int(i) for i in K)
    if not Kset:
        return False
    for x in W.states_with_active(Kset):
        for y in W.successors(x):
            if not (W.active_set(y) <= Kset):
                return False
    return True


def regenerative_closure(W: World, K: Iterable[int]) -> bool:
    """Every single lost K-role can be regenerated from K\\{r} inside K."""
    Kset = frozenset(int(i) for i in K)
    if not Kset:
        return False
    allowed_states = frozenset(
        s for s in W.states if W.active_set(s) <= Kset
    )
    targets = frozenset(W.states_with_active(Kset))
    if not targets:
        return False
    for r in Kset:
        for src in W.states_with_active(Kset - {r}):
            # BFS restricted to states whose active set is contained in K.
            seen: Set[State] = {src}
            q = deque([src])
            reached = src in targets
            while q and not reached:
                x = q.popleft()
                for y in W.successors(x):
                    if y in allowed_states and y not in seen:
                        if y in targets:
                            reached = True
                            break
                        seen.add(y)
                        q.append(y)
            if not reached:
                return False
    return True


def guarded_local(W: World, K: Iterable[int]) -> bool:
    """No K-local blank assignment creates a K-role."""
    Kset = frozenset(int(i) for i in K)
    if not Kset:
        return False
    for e in W.events:
        if e.write not in Kset:
            continue
        for _vals, _out, active_sites, creation in W.analyses[e.name]:
            if creation and active_sites <= Kset and not active_sites:
                return False
    return True


def guarded_global(W: World, K: Iterable[int]) -> bool:
    """No assignment with zero active K-roles creates a K-role."""
    Kset = frozenset(int(i) for i in K)
    if not Kset:
        return False
    for e in W.events:
        if e.write not in Kset:
            continue
        for _vals, _out, active_sites, creation in W.analyses[e.name]:
            if creation and not (active_sites & Kset):
                return False
    return True


# ---------------------------------------------------------------------------
# Repair, D-closure, gateway
# ---------------------------------------------------------------------------

def reset_site(state: State, site: int) -> State:
    lst = list(state)
    lst[site] = 0
    return tuple(lst)


def reset_sites(state: State, K: Iterable[int]) -> State:
    lst = list(state)
    for i in K:
        lst[int(i)] = 0
    return tuple(lst)


def repair_analysis(
    W: World,
    target_states: Iterable[State],
    damage_sites: Iterable[int],
    damage_mode: str = "active_single_site",
) -> Dict[str, object]:
    """Exact one-shot repair costs from every target state after a damage.

    ``damage_mode == 'active_single_site'`` resets one currently active site
    (among ``damage_sites``) to raw 0.  Start states are exactly the declared
    target states.  Repair paths may use any events and any intermediate
    states.
    """
    targets = tuple(sorted(set(tuple(s) for s in target_states)))
    if not targets:
        return {
            "ok": False,
            "n_cases": 0,
            "worst_cost": None,
            "min_cost": None,
            "n_unrecoverable": 0,
            "first_failure": None,
            "cost_histogram": {},
        }
    dist = W.reverse_distances_to(targets)
    costs: List[int] = []
    failures: List[Dict[str, object]] = []
    for x in targets:
        active = W.active_set(x)
        for i in sorted(int(j) for j in damage_sites):
            if i not in active:
                continue
            y = reset_site(x, i)
            c = dist.get(y)
            if c is None:
                failures.append(
                    {
                        "from": list(x),
                        "damage_site": i,
                        "damage_site_name": W.site_names[i],
                        "to": list(y),
                    }
                )
            else:
                costs.append(int(c))
    hist: Dict[str, int] = {}
    for c in costs:
        hist[str(c)] = hist.get(str(c), 0) + 1
    return {
        "ok": len(failures) == 0,
        "n_cases": len(costs) + len(failures),
        "worst_cost": None if failures else (max(costs) if costs else 0),
        "min_cost": None if failures else (min(costs) if costs else 0),
        "n_unrecoverable": len(failures),
        "first_failure": failures[0] if failures else None,
        "cost_histogram": dict(sorted(hist.items(), key=lambda kv: int(kv[0]))),
    }


def one_shot_repair_core(W: World, K: Iterable[int]) -> Dict[str, object]:
    Kset = frozenset(int(i) for i in K)
    targets = W.states_with_active(Kset)
    return repair_analysis(W, targets, sorted(Kset))


def d_closure_analysis(W: World, K: Iterable[int]) -> Dict[str, object]:
    """Is Attr(K) closed under resetting any single active site?"""
    Kset = frozenset(int(i) for i in K)
    targets = W.states_with_active(Kset)
    dist = W.reverse_distances_to(targets)
    attr = frozenset(dist)
    failure: Optional[Dict[str, object]] = None
    for x in sorted(attr):
        for i in sorted(W.active_set(x)):
            y = reset_site(x, i)
            if y not in attr:
                failure = {
                    "from": list(x),
                    "damage_site": i,
                    "damage_site_name": W.site_names[i],
                    "to": list(y),
                }
                break
        if failure is not None:
            break
    return {
        "attr_size": len(attr),
        "closed": failure is None,
        "x0_can_reach_core": W.x0 in attr,
        "failure_witness": failure,
    }


def rule_ablation(W: World, K: Iterable[int]) -> World:
    """Delete every event that can create a K-role from an inactive value."""
    Kset = frozenset(int(i) for i in K)
    kept: List[Event] = []
    for e in W.events:
        removes = False
        if e.write in Kset:
            for _vals, _out, _active_sites, creation in W.analyses[e.name]:
                if creation:
                    removes = True
                    break
        if not removes:
            kept.append(e)
    return W.with_events(kept)


def gateway_analysis(W: World, K: Iterable[int], capability_site: int) -> Dict[str, object]:
    """Operational gateway: K present -> capability reachable; K ablated -> not."""
    Kset = frozenset(int(i) for i in K)
    intact = any(
        capability_site in W.active_set(s) for s in W.reachable_from(W.x0)
    )
    W_ab = rule_ablation(W, Kset)
    x0_ab = reset_sites(W.x0, Kset)
    ablated = any(
        capability_site in W_ab.active_set(s)
        for s in W_ab.reachable_from(x0_ab)
    )
    return {
        "capability_site": W.site_names[capability_site],
        "intact_reachable": intact,
        "reachable_with_K_ablated": ablated,
        "gateway": bool(intact and not ablated),
    }


# ---------------------------------------------------------------------------
# Minimal sets and ablations
# ---------------------------------------------------------------------------

def minimize_family(sets: Iterable[FrozenSet[int]]) -> List[FrozenSet[int]]:
    """Inclusion-minimal nonempty members of a finite family."""
    uniq = sorted(
        {frozenset(s) for s in sets if len(s) > 0},
        key=lambda s: (len(s), sorted(s)),
    )
    minimal: List[FrozenSet[int]] = []
    for s in uniq:
        if any(m <= s for m in minimal):
            continue
        minimal.append(s)
    return minimal


def all_nonempty_subsets(universe: Sequence[int]) -> List[FrozenSet[int]]:
    out: List[FrozenSet[int]] = []
    universe = list(universe)
    for r in range(1, len(universe) + 1):
        for combo in itertools.combinations(universe, r):
            out.append(frozenset(combo))
    return out


def minimal_cores(W: World, predicate: Callable[[World, FrozenSet[int]], bool], universe: Sequence[int]) -> List[FrozenSet[int]]:
    true_sets = [
        K for K in all_nonempty_subsets(universe) if predicate(W, K)
    ]
    return minimize_family(true_sets)


def minimal_repair_cores(W: World, universe: Sequence[int], require_guard: bool = False) -> List[FrozenSet[int]]:
    true_sets: List[FrozenSet[int]] = []
    for K in all_nonempty_subsets(universe):
        if require_guard and not guarded_local(W, K):
            continue
        if one_shot_repair_core(W, K)["ok"]:
            true_sets.append(K)
    return minimize_family(true_sets)


def minimal_state_ablation_cuts(
    W: World,
    x_ref: State,
    target_predicate: Callable[[State], bool],
    universe: Optional[Sequence[int]] = None,
) -> List[FrozenSet[int]]:
    """Minimal K whose state-ablation from x_ref makes target unreachable."""
    W.validate_state(x_ref)
    if not target_predicate(x_ref):
        raise ValueError("x_ref must satisfy target_predicate")
    V = list(range(W.n)) if universe is None else list(universe)
    cuts: List[FrozenSet[int]] = []
    for K in all_nonempty_subsets(V):
        x = reset_sites(x_ref, K)
        reach = W.reachable_from(x)
        if not any(target_predicate(s) for s in reach):
            cuts.append(K)
    return minimize_family(cuts)


def minimal_rule_ablation_core_cuts(
    W: World,
    universe: Sequence[int],
    target_predicate: Callable[[World, FrozenSet[int]], bool] = regenerative_closure,
) -> List[FrozenSet[int]]:
    """Minimal K whose production-rule ablation leaves no target core."""
    cuts: List[FrozenSet[int]] = []
    for K in all_nonempty_subsets(universe):
        W_ab = rule_ablation(W, K)
        remaining = minimal_cores(W_ab, target_predicate, universe)
        if len(remaining) == 0:
            cuts.append(K)
    return minimize_family(cuts)


def subset_table(W: World, universe: Sequence[int]) -> Dict[str, Dict[str, object]]:
    """Exact truth table for every nonempty site subset (for verification)."""
    table: Dict[str, Dict[str, object]] = {}
    for K in all_nonempty_subsets(universe):
        rep = one_shot_repair_core(W, K)
        dc = d_closure_analysis(W, K)
        table[W.subset_key(K)] = {
            "sites": [W.site_names[i] for i in sorted(K)],
            "type_closure": type_closure(W, K),
            "leak_free": leak_free(W, K),
            "regenerative_closure": regenerative_closure(W, K),
            "guarded_local": guarded_local(W, K),
            "guarded_global": guarded_global(W, K),
            "repair_core_ok": rep["ok"],
            "repair_core_worst_cost": rep["worst_cost"],
            "repair_core_unrecoverable": rep["n_unrecoverable"],
            "d_closure_closed": dc["closed"],
            "d_closure_attr_size": dc["attr_size"],
        }
    return table
