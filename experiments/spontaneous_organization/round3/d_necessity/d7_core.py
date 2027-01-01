#!/usr/bin/env python3
"""D7 core: finite local-event semantics, predicate audit, and removal readings.

Scope
-----
Finite binary state spaces; deterministic partial events, each event reads a
conjunction of declared sites and writes exactly one site; nonnegative integer
costs.  No clock, probability, scheduler, metric, lattice, or physical lift.

The module provides exact finite implementations of:
  * success-predicate audit (readout measurability, candidate independence,
    non-vacuity, label symmetry, generation/non-installation);
  * shortest-path reachability and bounded-horizon adversarial safety;
  * five distinct "remove N" readings:
      - incident ablation  (forbid every event reading or writing support(N)),
      - write ablation     (forbid events writing support(N), keep read events),
      - hard do-clamp      (set support(N) to a constant; keep all events,
                            override writes to N),
      - transient reset    (set support(N) once, then run the original rules),
      - declared replacement (checked by explicit alternate world, not here);
  * minimal supports M and minimal vital cuts V_min on a small role universe;
  * exact public-interface trace comparison.
"""
from __future__ import annotations

import heapq
import itertools
from dataclasses import dataclass, replace
from typing import Callable, Dict, FrozenSet, Iterable, List, Mapping, Optional, Sequence, Set, Tuple

State = Tuple[int, ...]
Contract = Tuple[Tuple[str, int], ...]


def contract(**kwargs: int) -> Contract:
    """Hashable guard/assignment contract from keyword site=value pairs."""
    return tuple(sorted(kwargs.items()))


@dataclass(frozen=True)
class Event:
    """One-site-write deterministic local event."""

    name: str
    guards: Contract
    write_site: str
    write_value: int
    cost: int = 1

    def read_sites(self) -> FrozenSet[str]:
        return frozenset(site for site, _ in self.guards)

    def footprint(self) -> FrozenSet[str]:
        return self.read_sites() | {self.write_site}


@dataclass(frozen=True)
class World:
    """Finite deterministic local-event world."""

    name: str
    sites: Tuple[str, ...]
    events: Tuple[Event, ...]
    initial: State
    clamp: Contract = ()
    label_swaps: Tuple[Tuple[str, str], ...] = ()

    def site_index(self, site: str) -> int:
        return self.sites.index(site)


@dataclass(frozen=True)
class Task:
    """An operational task plus candidate structure and audit metadata."""

    name: str
    world: World
    O: Callable[[State], bool]
    readout: Tuple[str, ...]
    candidate_name: str
    candidate_support: Tuple[str, ...]
    N: Callable[[State], bool]
    initial: State
    mode: str = "reach"  # dynamics: "reach" or "safety"
    claim_scope: str = "maintenance"  # "generation" or "maintenance"
    budget: Optional[int] = None
    horizon: Optional[int] = None
    raw_initial: Optional[State] = None
    disturbances: Tuple[Tuple[str, Contract], ...] = ()


# ---------------------------------------------------------------------------
# Basic state helpers
# ---------------------------------------------------------------------------

def enumerate_states(world: World) -> Tuple[State, ...]:
    """Enumerate the full binary state space (all declared worlds are binary)."""
    return tuple(itertools.product((0, 1), repeat=len(world.sites)))


def get_site(world: World, state: State, site: str) -> int:
    return state[world.site_index(site)]


def project(world: World, state: State, sites: Sequence[str]) -> Tuple[int, ...]:
    return tuple(state[world.site_index(s)] for s in sites)


def assign_state(world: World, state: State, contract_: Contract) -> State:
    out = list(state)
    for site, value in contract_:
        out[world.site_index(site)] = value
    return tuple(out)


def clamp_state(world: World, state: State) -> State:
    return assign_state(world, state, world.clamp)


def apply_swap(world: World, state: State, pairs: Sequence[Tuple[str, str]]) -> State:
    out = list(state)
    for a, b in pairs:
        ia, ib = world.site_index(a), world.site_index(b)
        out[ia], out[ib] = out[ib], out[ia]
    return tuple(out)


# ---------------------------------------------------------------------------
# Event execution
# ---------------------------------------------------------------------------

def guard_matches(world: World, state: State, event: Event) -> bool:
    return all(state[world.site_index(s)] == v for s, v in event.guards)


def event_enabled(world: World, state: State, event: Event) -> bool:
    return guard_matches(world, state, event)


def apply_event(world: World, state: State, event: Event) -> State:
    """Apply one event; writes to a clamped site are overridden by its clamp."""
    out = list(state)
    idx = world.site_index(event.write_site)
    clamped = dict(world.clamp)
    if event.write_site in clamped:
        out[idx] = clamped[event.write_site]
    else:
        out[idx] = event.write_value
    return tuple(out)


def events_by_name(world: World) -> Dict[str, Event]:
    return {e.name: e for e in world.events}


# ---------------------------------------------------------------------------
# Variant worlds / readings
# ---------------------------------------------------------------------------

def ablate_incident(world: World, support: Sequence[str]) -> World:
    """Forbid every event whose read set or write site intersects support."""
    K = set(support)
    kept = tuple(e for e in world.events if not (e.footprint() & K))
    return replace(world, name=f"{world.name}|ablate_incident({','.join(support)})", events=kept, clamp=())


def ablate_write(world: World, support: Sequence[str]) -> World:
    """Forbid events writing support; read-only events touching support remain."""
    K = set(support)
    kept = tuple(e for e in world.events if e.write_site not in K)
    return replace(world, name=f"{world.name}|ablate_write({','.join(support)})", events=kept, clamp=())


def with_clamp(world: World, support: Sequence[str], value: int = 0) -> World:
    """Hard do-intervention clamping support sites to value; all events remain."""
    merged = dict(world.clamp)
    for s in support:
        merged[s] = value
    return replace(
        world,
        name=f"{world.name}|do({','.join(support)}={value})",
        clamp=tuple(sorted(merged.items())),
    )


def reset_start(world: World, state: State, support: Sequence[str], value: int = 0) -> State:
    """One-time transient reset of support sites; original world rules remain."""
    return assign_state(world, state, tuple((s, value) for s in support))


# ---------------------------------------------------------------------------
# Exact reachability / shortest paths / safety
# ---------------------------------------------------------------------------

def shortest_path(
    world: World,
    start: State,
    goal: Callable[[State], bool],
    budget: Optional[int] = None,
) -> Tuple[Optional[int], Optional[Tuple[str, ...]]]:
    """Dijkstra over finite state space; returns (min_cost, event-name word)."""
    if goal(start):
        return 0, ()
    counter = itertools.count()
    heap: List[Tuple[int, int, State]] = [(0, next(counter), start)]
    dist: Dict[State, int] = {start: 0}
    parent: Dict[State, Tuple[State, str]] = {}
    while heap:
        cost, _, state = heapq.heappop(heap)
        if cost != dist.get(state):
            continue
        if budget is not None and cost > budget:
            break
        for event in world.events:
            if not event_enabled(world, state, event):
                continue
            nxt = apply_event(world, state, event)
            ncost = cost + event.cost
            if budget is not None and ncost > budget:
                continue
            if ncost < dist.get(nxt, 10**18):
                dist[nxt] = ncost
                parent[nxt] = (state, event.name)
                if goal(nxt):
                    word: List[str] = []
                    cur = nxt
                    while cur != start:
                        prev, name = parent[cur]
                        word.append(name)
                        cur = prev
                    word.reverse()
                    return ncost, tuple(word)
                heapq.heappush(heap, (ncost, next(counter), nxt))
    return None, None


def safety_violation(
    world: World,
    start: State,
    goal: Callable[[State], bool],
    horizon: int,
) -> Optional[Tuple[str, ...]]:
    """Return a shortest enabled word of length <= horizon reaching not-goal.

    Returns None if every enabled word of length <= horizon preserves goal.
    A failing start state returns the empty word.
    """
    if not goal(start):
        return ()
    frontier: List[Tuple[State, Tuple[str, ...]]] = [(start, ())]
    seen: Set[State] = {start}
    # BFS by word length; seen-pruning is sound for bounded-horizon existence.
    while frontier:
        next_frontier: List[Tuple[State, Tuple[str, ...]]] = []
        for state, word in frontier:
            if len(word) >= horizon:
                continue
            for event in world.events:
                if not event_enabled(world, state, event):
                    continue
                nxt = apply_event(world, state, event)
                nword = word + (event.name,)
                if not goal(nxt):
                    return nword
                if nxt not in seen:
                    seen.add(nxt)
                    next_frontier.append((nxt, nword))
        frontier = next_frontier
    return None


def enabled_event_count(world: World, state: State) -> int:
    return sum(1 for e in world.events if event_enabled(world, state, e))


# ---------------------------------------------------------------------------
# Predicate audit
# ---------------------------------------------------------------------------

def _risk(value: Optional[int]) -> int:
    return 10**12 if value is None else value


def audit_task(task: Task) -> Dict[str, object]:
    """Exact finite audit of predicate tautology, vacuity, and generation."""
    W = task.world
    states = enumerate_states(W)
    R = set(task.readout)
    C = set(task.candidate_support)
    readout_idx = [W.site_index(s) for s in task.readout]

    # A1: O depends only on declared readout.
    fibers: Dict[Tuple[int, ...], Set[bool]] = {}
    for s in states:
        key = tuple(s[i] for i in readout_idx)
        fibers.setdefault(key, set()).add(bool(task.O(s)))
    readout_measurable = all(len(v) == 1 for v in fibers.values())

    # A2: truth-table relation of O and N over the full declared state space.
    O_vals = [bool(task.O(s)) for s in states]
    N_vals = [bool(task.N(s)) for s in states]
    candidate_internal = len(C & R) == 0
    O_universal = all(O_vals)
    O_empty = all(not v for v in O_vals)
    O_implies_N_full = all((not o) or n for o, n in zip(O_vals, N_vals))
    N_implies_O_full = all((not n) or o for o, n in zip(O_vals, N_vals))
    coextensive_full = all(o == n for o, n in zip(O_vals, N_vals))

    # A3: label symmetry (declared swaps).
    label_swap_invariant = True
    label_swap_witness: Optional[Tuple[State, State]] = None
    if W.label_swaps:
        for s in states:
            t = apply_swap(W, s, W.label_swaps)
            if bool(task.O(s)) != bool(task.O(t)):
                label_swap_invariant = False
                label_swap_witness = (s, t)
                break

    # Reachability from raw initial (if provided).
    reach: Set[State] = set()
    raw_cost: Optional[int] = None
    raw_word: Optional[Tuple[str, ...]] = None
    if task.raw_initial is not None:
        reach = reachable_states(W, task.raw_initial)
        raw_cost, raw_word = shortest_path(W, task.raw_initial, task.O)
    reachable_O = any(task.O(s) for s in reach) if reach else None
    reachable_notO = any(not task.O(s) for s in reach) if reach else None
    reachable_O_without_N = any(task.O(s) and not task.N(s) for s in reach) if reach else None
    reachable_O_with_N = any(task.O(s) and task.N(s) for s in reach) if reach else None
    N_reachable_from_raw = any(task.N(s) for s in reach) if reach else None

    raw_O = bool(task.O(task.raw_initial)) if task.raw_initial is not None else None
    raw_N = bool(task.N(task.raw_initial)) if task.raw_initial is not None else None

    # Target-region dynamics: enabled events in O-states.
    O_states_reach = [s for s in reach if task.O(s)] if reach else [s for s in states if task.O(s)]
    enabled_counts = [enabled_event_count(W, s) for s in O_states_reach]
    min_enabled_in_O = min(enabled_counts) if enabled_counts else 0
    reaction_dead_O = bool(O_states_reach) and all(c == 0 for c in enabled_counts)

    # Trivial installer: an event writing a candidate site with no guards.
    trivial_N_installer = any(
        e.write_site in C and len(e.guards) == 0 for e in W.events
    )

    # Disturbance / do-nothing failure.
    disturbance_checks = []
    for dname, dc in task.disturbances:
        damaged = assign_state(W, task.initial, dc)
        disturbance_checks.append({
            "name": dname,
            "damaged_state": list(damaged),
            "O_before": bool(task.O(task.initial)),
            "O_after": bool(task.O(damaged)),
            "do_nothing_fails": bool(task.O(task.initial)) and not bool(task.O(damaged)),
        })
    do_nothing_fails = any(d["do_nothing_fails"] for d in disturbance_checks)
    if task.raw_initial is not None and not raw_O:
        do_nothing_fails = True

    # Predicate-only violations (candidate supplied is a generation flag).
    violations: List[str] = []
    if not readout_measurable:
        violations.append("predicate_not_readout_measurable")
    if not candidate_internal:
        violations.append("candidate_support_overlaps_readout")
    if O_universal or O_empty:
        violations.append("predicate_vacuous_on_full_state_space")
    if O_implies_N_full:
        violations.append("predicate_entails_candidate_on_full_state_space")
    if coextensive_full:
        violations.append("predicate_coextensive_with_candidate")
    if not label_swap_invariant:
        violations.append("predicate_label_dependent")
    if reaction_dead_O:
        violations.append("reaction_dead_in_target_region")
    if trivial_N_installer:
        violations.append("trivial_candidate_installer_event")

    predicate_tautology_free = not violations

    supplied_candidate = bool(task.N(task.initial))
    generation_flags: List[str] = []
    if task.claim_scope == "generation":
        if task.raw_initial is None:
            generation_flags.append("no_raw_initial_declared")
        else:
            if raw_N:
                generation_flags.append("candidate_already_true_at_raw_start")
            if raw_O:
                generation_flags.append("predicate_already_true_at_raw_start")
            if not N_reachable_from_raw:
                generation_flags.append("candidate_not_reachable_from_raw_by_rules")
            if not reachable_O:
                generation_flags.append("predicate_not_reachable_from_raw")
    spontaneous_generation_eligible = (
        predicate_tautology_free
        and task.claim_scope == "generation"
        and not generation_flags
    )

    return {
        "task": task.name,
        "world": W.name,
        "mode": task.mode,
        "claim_scope": task.claim_scope,
        "candidate": task.candidate_name,
        "candidate_support": list(task.candidate_support),
        "readout": list(task.readout),
        "predicate_tautology_free": predicate_tautology_free,
        "predicate_violations": violations,
        "readout_measurable": readout_measurable,
        "readout_fibers": len(fibers),
        "candidate_internal": candidate_internal,
        "O_implies_N_full_space": O_implies_N_full,
        "N_implies_O_full_space": N_implies_O_full,
        "O_coextensive_N_full_space": coextensive_full,
        "O_universal_full_space": O_universal,
        "O_empty_full_space": O_empty,
        "label_swap_invariant": label_swap_invariant,
        "label_swap_witness": None if label_swap_witness is None else [list(label_swap_witness[0]), list(label_swap_witness[1])],
        "reachable_O_from_raw": reachable_O,
        "reachable_notO_from_raw": reachable_notO,
        "reachable_O_without_N": reachable_O_without_N,
        "reachable_O_with_N": reachable_O_with_N,
        "reachable_O_entails_N": (
            None if reachable_O is None else bool(reachable_O) and not bool(reachable_O_without_N)
        ),
        "N_reachable_from_raw": N_reachable_from_raw,
        "raw_initial": None if task.raw_initial is None else list(task.raw_initial),
        "raw_initial_O": raw_O,
        "raw_initial_N": raw_N,
        "min_cost_raw_to_O": raw_cost,
        "min_cost_word_raw_to_O": None if raw_word is None else list(raw_word),
        "min_enabled_events_in_reachable_O": min_enabled_in_O,
        "reaction_dead_in_reachable_O": reaction_dead_O,
        "trivial_N_installer": trivial_N_installer,
        "supplied_candidate_at_task_start": supplied_candidate,
        "disturbance_checks": disturbance_checks,
        "do_nothing_fails": bool(do_nothing_fails),
        "generation_flags": generation_flags,
        "spontaneous_generation_eligible": spontaneous_generation_eligible,
    }


# ---------------------------------------------------------------------------
# Reachability and safety reading verdicts
# ---------------------------------------------------------------------------

def reachable_states(world: World, start: State) -> Set[State]:
    seen = {start}
    stack = [start]
    while stack:
        s = stack.pop()
        for e in world.events:
            if event_enabled(world, s, e):
                t = apply_event(world, s, e)
                if t not in seen:
                    seen.add(t)
                    stack.append(t)
    return seen


def _cost_entry(cost: Optional[int], word: Optional[Tuple[str, ...]], budget: int) -> Dict[str, object]:
    return {
        "cost": cost,
        "within_budget": cost is not None and cost <= budget,
        "word": None if word is None else list(word),
    }


def reach_reading_verdicts(
    world: World,
    start: State,
    goal: Callable[[State], bool],
    support: Sequence[str],
    budget: int,
) -> Dict[str, object]:
    """Exact verdicts for the five finite removal readings under reachability."""
    intact_cost, intact_word = shortest_path(world, start, goal)

    inc_w = ablate_incident(world, support)
    inc_cost, inc_word = shortest_path(inc_w, start, goal)

    wr_w = ablate_write(world, support)
    wr_cost, wr_word = shortest_path(wr_w, start, goal)

    do0_w = with_clamp(world, support, 0)
    do0_start = assign_state(world, start, tuple((s, 0) for s in support))
    do0_cost, do0_word = shortest_path(do0_w, do0_start, goal)

    do1_w = with_clamp(world, support, 1)
    do1_start = assign_state(world, start, tuple((s, 1) for s in support))
    do1_cost, do1_word = shortest_path(do1_w, do1_start, goal)

    reset0_start = reset_start(world, start, support, 0)
    reset_cost, reset_word = shortest_path(world, reset0_start, goal)

    intact_ok = intact_cost is not None and intact_cost <= budget
    readings = {
        "intact": _cost_entry(intact_cost, intact_word, budget),
        "ablate_incident": _cost_entry(inc_cost, inc_word, budget),
        "ablate_write": _cost_entry(wr_cost, wr_word, budget),
        "do_support_0": _cost_entry(do0_cost, do0_word, budget),
        "do_support_1": _cost_entry(do1_cost, do1_word, budget),
        "transient_reset_0": _cost_entry(reset_cost, reset_word, budget),
    }
    necessary = {
        key: bool(intact_ok and not readings[key]["within_budget"])
        for key in ("ablate_incident", "ablate_write", "do_support_0", "do_support_1", "transient_reset_0")
    }
    return {
        "mode": "reach",
        "budget": budget,
        "support": list(support),
        "start": list(start),
        "readings": readings,
        "necessary": necessary,
        "ordering_confirmed": {
            "cost_reset_le_do0": _risk(reset_cost) <= _risk(do0_cost),
            "cost_do0_le_incident": _risk(do0_cost) <= _risk(inc_cost),
            "cost_write_le_incident": _risk(wr_cost) <= _risk(inc_cost),
        },
    }


def safety_reading_verdicts(
    world: World,
    start: State,
    goal: Callable[[State], bool],
    support: Sequence[str],
    horizon: int,
) -> Dict[str, object]:
    """Exact verdicts under adversarial bounded-horizon safety."""
    intact_viol = safety_violation(world, start, goal, horizon)

    inc_w = ablate_incident(world, support)
    inc_viol = safety_violation(inc_w, start, goal, horizon)

    wr_w = ablate_write(world, support)
    wr_viol = safety_violation(wr_w, start, goal, horizon)

    do0_w = with_clamp(world, support, 0)
    do0_start = assign_state(world, start, tuple((s, 0) for s in support))
    do0_viol = safety_violation(do0_w, do0_start, goal, horizon)

    do1_w = with_clamp(world, support, 1)
    do1_start = assign_state(world, start, tuple((s, 1) for s in support))
    do1_viol = safety_violation(do1_w, do1_start, goal, horizon)

    reset0_start = reset_start(world, start, support, 0)
    reset_viol = safety_violation(world, reset0_start, goal, horizon)

    violation_map = {
        "intact": intact_viol,
        "ablate_incident": inc_viol,
        "ablate_write": wr_viol,
        "do_support_0": do0_viol,
        "do_support_1": do1_viol,
        "transient_reset_0": reset_viol,
    }
    intact_safe = intact_viol is None
    readings = {
        k: {"safe": v is None, "violation_word": None if v is None else list(v)}
        for k, v in violation_map.items()
    }
    necessary = {
        key: bool(intact_safe and not readings[key]["safe"])
        for key in ("ablate_incident", "ablate_write", "do_support_0", "do_support_1", "transient_reset_0")
    }
    return {
        "mode": "safety",
        "horizon": horizon,
        "support": list(support),
        "start": list(start),
        "readings": readings,
        "necessary": necessary,
    }


# ---------------------------------------------------------------------------
# Minimal supports M and minimal vital cuts V_min
# ---------------------------------------------------------------------------

def _minimal_sets(sets: Iterable[FrozenSet[str]]) -> Tuple[FrozenSet[str], ...]:
    uniq = sorted(set(sets), key=lambda x: (len(x), tuple(sorted(x))))
    out: List[FrozenSet[str]] = []
    for s in uniq:
        if not any(t <= s for t in out):
            out.append(s)
    return tuple(out)


def minimal_supports_and_cuts(
    world: World,
    start: State,
    goal: Callable[[State], bool],
    universe: Sequence[str],
    budget: int,
) -> Dict[str, object]:
    """Enumerate inclusion-minimal supports M and dual minimal cuts V_min.

    A support S subseteq universe permits exactly the events whose internal
    participants (guard sites or write site within universe) lie in S.  M is
    the inclusion-minimal family of S with cost<=budget.  A is a vital cut iff
    no S in M is disjoint from A; V_min is the inclusion-minimal family of cuts.
    """
    U = tuple(universe)
    Uset = set(U)
    supports: List[FrozenSet[str]] = []
    for r in range(len(U) + 1):
        for combo in itertools.combinations(U, r):
            S = frozenset(combo)
            allowed = tuple(
                e for e in world.events if (e.footprint() & Uset) <= S
            )
            wS = replace(world, events=allowed)
            cost, _ = shortest_path(wS, start, goal, budget=budget)
            if cost is not None and cost <= budget:
                supports.append(S)
    M = _minimal_sets(supports)

    # Direct ablation enumeration: A is a vital cut iff forbidding all events
    # with an internal participant in A leaves goal unreachable within budget.
    direct_cuts: List[FrozenSet[str]] = []
    for r in range(len(U) + 1):
        for combo in itertools.combinations(U, r):
            A = frozenset(combo)
            allowed = tuple(
                e for e in world.events if not (e.footprint() & Uset & A)
            )
            wA = replace(world, events=allowed)
            cost, _ = shortest_path(wA, start, goal, budget=budget)
            if cost is None or cost > budget:
                direct_cuts.append(A)
    V_min = _minimal_sets(direct_cuts)
    V_min_dual = _dual_minimal_cuts(M, Uset)
    intersection = set(U)
    for S in M:
        intersection &= set(S)
    return {
        "universe": list(U),
        "budget": budget,
        "M_minimal_supports": [sorted(S) for S in M],
        "V_min_minimal_cuts": [sorted(A) for A in V_min],
        "V_min_dual_hitting_sets": [sorted(A) for A in V_min_dual],
        "support_intersection": sorted(intersection),
        "duality_holds": set(V_min) == set(V_min_dual),
    }


def _dual_minimal_cuts(M: Sequence[FrozenSet[str]], universe: Set[str]) -> Tuple[FrozenSet[str], ...]:
    cuts: List[FrozenSet[str]] = []
    U = tuple(sorted(universe))
    for r in range(len(U) + 1):
        for combo in itertools.combinations(U, r):
            A = frozenset(combo)
            if not any(S.isdisjoint(A) for S in M):
                cuts.append(A)
    return _minimal_sets(cuts)


# ---------------------------------------------------------------------------
# Public-interface trace comparison
# ---------------------------------------------------------------------------

def run_public_word(
    world: World,
    start: State,
    word: Sequence[str],
    readout: Sequence[str],
) -> Tuple[object, ...]:
    """Trace of readout projections and disabled markers for a public word."""
    emap = events_by_name(world)
    state = clamp_state(world, start)
    trace: List[object] = [project(world, state, readout)]
    for action in word:
        e = emap.get(action)
        if e is None or not event_enabled(world, state, e):
            trace.append(("disabled", action))
            break
        state = apply_event(world, state, e)
        trace.append(project(world, state, readout))
    return tuple(trace)


def public_trace_equivalent(
    w1: World,
    s1: State,
    w2: World,
    s2: State,
    readout: Sequence[str],
    public_actions: Sequence[str],
    horizon: int,
) -> Dict[str, object]:
    """Exhaustively compare induced public traces for all words up to horizon."""
    mismatches: List[Dict[str, object]] = []
    words_checked = 0
    for length in range(horizon + 1):
        for word in itertools.product(public_actions, repeat=length):
            words_checked += 1
            t1 = run_public_word(w1, s1, word, readout)
            t2 = run_public_word(w2, s2, word, readout)
            if t1 != t2:
                mismatches.append({"word": list(word), "trace1": t1, "trace2": t2})
    return {
        "equivalent": not mismatches,
        "horizon": horizon,
        "actions": list(public_actions),
        "words_checked": words_checked,
        "first_mismatch": mismatches[0] if mismatches else None,
    }


# ---------------------------------------------------------------------------
# Exhaustive finite monotonicity check of the existential reading order
# ---------------------------------------------------------------------------

def exhaustive_monotonicity_check() -> Dict[str, object]:
    """Exhaust an explicit tiny family for c_reset <= c_do0 <= c_inc and c_write <= c_inc.

    Family: sites (n,p,o), the 36 non-no-op events among all empty/one-site
    exact guards and one-site binary writes, all event subsets of size 0,1,2,
    all 8 start states, readout-only goal o==1.  Costs are all 1.  This is a verification scaffold for
    the general order lemma in the D7 note, not a substitute for its proof.
    """
    sites = ("n", "p", "o")
    guard_opts: List[Contract] = [()]
    for s in sites:
        for v in (0, 1):
            guard_opts.append(((s, v),))
    events: List[Event] = []
    k = 0
    for gi, g in enumerate(guard_opts):
        for w in sites:
            for wv in (0, 1):
                # Skip vacuous no-op events whose write is already guaranteed by
                # their own single guard (they do not affect any transition).
                if len(g) == 1 and g[0][0] == w and g[0][1] == wv:
                    continue
                events.append(Event(f"e{k}_{gi}_{w}{wv}", g, w, wv, 1))
                k += 1

    goal = lambda st: st[sites.index("o")] == 1
    worlds = 0
    starts_checked = 0
    violations: List[Dict[str, object]] = []
    strict_reset_lt_do0 = 0
    strict_do0_lt_inc = 0
    strict_write_lt_inc = 0
    write_lt_do0 = 0
    do0_lt_write = 0
    write_eq_do0 = 0
    example_reset_lt_do0 = None
    example_do0_lt_inc = None
    example_write_lt_inc = None
    example_write_lt_do0 = None
    example_do0_lt_write = None

    for size in (0, 1, 2):
        for subset in itertools.combinations(events, size):
            for start in itertools.product((0, 1), repeat=3):
                worlds += 1
                starts_checked += 1
                W = World("exh", sites, tuple(subset), start)
                cost_inc, _ = shortest_path(ablate_incident(W, ("n",)), start, goal)
                cost_wr, _ = shortest_path(ablate_write(W, ("n",)), start, goal)
                Wdo = with_clamp(W, ("n",), 0)
                do_start = assign_state(W, start, (("n", 0),))
                cost_do, _ = shortest_path(Wdo, do_start, goal)
                rst_start = assign_state(W, start, (("n", 0),))
                cost_rst, _ = shortest_path(W, rst_start, goal)

                ci, cw, cd, cr = (_risk(x) for x in (cost_inc, cost_wr, cost_do, cost_rst))
                if not (cr <= cd <= ci and cw <= ci):
                    violations.append({
                        "events": [e.name for e in subset],
                        "start": list(start),
                        "cost_inc": cost_inc,
                        "cost_write": cost_wr,
                        "cost_do0": cost_do,
                        "cost_reset": cost_rst,
                    })
                if cr < cd:
                    strict_reset_lt_do0 += 1
                    if example_reset_lt_do0 is None:
                        example_reset_lt_do0 = {
                            "events": [e.name for e in subset],
                            "start": list(start),
                            "cost_reset": cost_rst,
                            "cost_do0": cost_do,
                        }
                if cd < ci:
                    strict_do0_lt_inc += 1
                    if example_do0_lt_inc is None:
                        example_do0_lt_inc = {
                            "events": [e.name for e in subset],
                            "start": list(start),
                            "cost_do0": cost_do,
                            "cost_inc": cost_inc,
                        }
                if cw < ci:
                    strict_write_lt_inc += 1
                    if example_write_lt_inc is None:
                        example_write_lt_inc = {
                            "events": [e.name for e in subset],
                            "start": list(start),
                            "cost_write": cost_wr,
                            "cost_inc": cost_inc,
                        }
                if cw < cd:
                    write_lt_do0 += 1
                    if example_write_lt_do0 is None:
                        example_write_lt_do0 = {
                            "events": [e.name for e in subset],
                            "start": list(start),
                            "cost_write": cost_wr,
                            "cost_do0": cost_do,
                        }
                elif cd < cw:
                    do0_lt_write += 1
                    if example_do0_lt_write is None:
                        example_do0_lt_write = {
                            "events": [e.name for e in subset],
                            "start": list(start),
                            "cost_write": cost_wr,
                            "cost_do0": cost_do,
                        }
                else:
                    write_eq_do0 += 1

    return {
        "sites": list(sites),
        "events_per_world_space": len(events),
        "event_subset_sizes": [0, 1, 2],
        "world_start_pairs": worlds,
        "violations_of_order": len(violations),
        "first_violation": violations[0] if violations else None,
        "strict_counts": {
            "reset_lt_do0": strict_reset_lt_do0,
            "do0_lt_incident": strict_do0_lt_inc,
            "write_lt_incident": strict_write_lt_inc,
            "write_lt_do0": write_lt_do0,
            "do0_lt_write": do0_lt_write,
            "write_eq_do0": write_eq_do0,
        },
        "strict_examples": {
            "reset_lt_do0": example_reset_lt_do0,
            "do0_lt_incident": example_do0_lt_inc,
            "write_lt_incident": example_write_lt_inc,
            "write_lt_do0": example_write_lt_do0,
            "do0_lt_write": example_do0_lt_write,
        },
    }
