"""Exact finite asynchronous local-event semantics for lane D (emergent geometry).

No primitive global clock, metric, lattice or physical substrate is assumed.
A world is a finite set of sites, a finite state alphabet and a finite set of
local events.  Each event reads a declared set of sites and, when enabled,
overwrites exactly one site.  Histories are finite event words; event count is
the cost.  Causal distance is dependency-chain depth in the event semantics,
not elapsed global time.

This module is self-contained and intentionally independent of the frozen
autonomous_organization package, while matching its base rule family
(nucleate / grow / role / disrupt) exactly.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from itertools import product
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Set, Tuple

VACANT, RAW, SCAFFOLD, ROLE = 0, 1, 2, 3
ALPHABET = (VACANT, RAW, SCAFFOLD, ROLE)
ALPHABET_SIZE = len(ALPHABET)


@dataclass(frozen=True)
class Event:
    """A local event: read sites, write one site, deterministic partial rule."""

    name: str
    kind: str
    signature: str
    reads: Tuple[int, ...]
    write: int
    rule: Callable[[Tuple[int, ...], int], Optional[int]]
    description: str = ""


@dataclass
class World:
    n: int
    initial: Tuple[int, ...]
    events: Dict[str, Event]
    declared_neighbors: Tuple[Tuple[int, ...], ...]
    topology: str = ""
    description: str = ""

    def __post_init__(self) -> None:
        if len(self.initial) != self.n:
            raise ValueError("initial length mismatch")
        if len(self.declared_neighbors) != self.n:
            raise ValueError("neighbors length mismatch")
        for k, ev in self.events.items():
            if k != ev.name:
                raise ValueError("event key mismatch")
            if not (0 <= ev.write < self.n):
                raise ValueError("write out of range")
            for r in ev.reads:
                if not (0 <= r < self.n):
                    raise ValueError("read out of range")
            if len(set(ev.reads)) != len(ev.reads):
                raise ValueError("duplicate reads")

    def action_names(self) -> Tuple[str, ...]:
        return tuple(sorted(self.events))

    def enabled_actions(self, state: Tuple[int, ...]) -> Tuple[str, ...]:
        out = []
        for name in self.action_names():
            if apply_event(self, state, name) is not None:
                out.append(name)
        return tuple(out)


def apply_event(world: World, state: Tuple[int, ...], event_name: str) -> Optional[Tuple[int, ...]]:
    """Apply event; return None if disabled (no state change is not distinguished)."""
    ev = world.events[event_name]
    reads = tuple(state[i] for i in ev.reads)
    new_val = ev.rule(reads, state[ev.write])
    if new_val is None:
        return None
    out = list(state)
    out[ev.write] = new_val
    return tuple(out)


def run_word(world: World, state: Tuple[int, ...], word: Sequence[str]) -> Tuple[Optional[Tuple[int, ...]], List[int]]:
    """Run a word; return (final state or None, first failing index or -1)."""
    cur: Optional[Tuple[int, ...]] = state
    for idx, a in enumerate(word):
        if cur is None:
            return None, idx
        nxt = apply_event(world, cur, a)
        if nxt is None:
            return None, idx
        cur = nxt
    return cur, -1


def word_is_legal(world: World, state: Tuple[int, ...], word: Sequence[str]) -> bool:
    final, fail = run_word(world, state, word)
    return final is not None and fail == -1


def structure_counts(state: Sequence[int]) -> Dict[str, int]:
    return {
        "vacant": sum(1 for v in state if v == VACANT),
        "raw": sum(1 for v in state if v == RAW),
        "scaffold": sum(1 for v in state if v == SCAFFOLD),
        "role": sum(1 for v in state if v == ROLE),
    }


def goal_predicate(state: Sequence[int], scaffold_goal: int = 3, role_goal: int = 2) -> bool:
    c = structure_counts(state)
    return c["scaffold"] >= scaffold_goal and c["role"] >= role_goal


def shortest_to_goal(
    world: World,
    initial: Tuple[int, ...],
    goal: Callable[[Sequence[int]], bool],
    budget: Optional[int] = None,
    allowed_events: Optional[Iterable[str]] = None,
    max_states: int = 300_000,
) -> Dict[str, Any]:
    """Exact BFS over finite state space.

    Returns reachable, min_events, witness and states_explored.  If budget is
    given, searches only histories of length <= budget (returns unreachable if
    no goal within budget).
    """
    actions = tuple(allowed_events) if allowed_events is not None else world.action_names()
    if goal(initial):
        return {"reachable": True, "min_events": 0, "witness": [], "states_explored": 1}
    parent: Dict[Tuple[int, ...], Tuple[Optional[Tuple[int, ...]], Optional[str]]] = {initial: (None, None)}
    dist: Dict[Tuple[int, ...], int] = {initial: 0}
    q: deque[Tuple[int, ...]] = deque([initial])
    while q:
        st = q.popleft()
        d = dist[st]
        if budget is not None and d >= budget:
            continue
        for a in actions:
            nxt = apply_event(world, st, a)
            if nxt is None or nxt in parent:
                continue
            parent[nxt] = (st, a)
            dist[nxt] = d + 1
            if len(parent) > max_states:
                raise RuntimeError(f"state-space cap {max_states} exceeded")
            if goal(nxt):
                word: List[str] = []
                cur = nxt
                while parent[cur][0] is not None:
                    prev, act = parent[cur]
                    word.append(act)  # type: ignore[arg-type]
                    cur = prev  # type: ignore[assignment]
                return {
                    "reachable": True,
                    "min_events": d + 1,
                    "witness": list(reversed(word)),
                    "states_explored": len(parent),
                }
            q.append(nxt)
    return {"reachable": False, "min_events": None, "witness": None, "states_explored": len(parent)}


def reachable_within(
    world: World,
    initial: Tuple[int, ...],
    budget: int,
    allowed_events: Optional[Iterable[str]] = None,
    max_states: int = 300_000,
) -> Dict[Tuple[int, ...], Tuple[int, Tuple[str, ...]]]:
    """All states reachable with event count <= budget (one minimal word each)."""
    actions = tuple(allowed_events) if allowed_events is not None else world.action_names()
    best: Dict[Tuple[int, ...], Tuple[int, Tuple[str, ...]]] = {initial: (0, ())}
    q: deque[Tuple[int, ...]] = deque([initial])
    while q:
        st = q.popleft()
        d, word = best[st]
        if d >= budget:
            continue
        for a in actions:
            nxt = apply_event(world, st, a)
            if nxt is None:
                continue
            nd = d + 1
            prev = best.get(nxt)
            if prev is None or nd < prev[0] or (nd == prev[0] and len(word) + 1 < len(prev[1])):
                best[nxt] = (nd, word + (a,))
                q.append(nxt)
            if len(best) > max_states:
                raise RuntimeError(f"state-space cap {max_states} exceeded")
    return best


def count_goal_states(world: World, initial: Tuple[int, ...], goal: Callable[[Sequence[int]], bool], budget: int) -> int:
    reach = reachable_within(world, initial, budget)
    return sum(1 for st in reach if goal(st))


def _exhaustive_influence_positions(rule: Callable[[Tuple[int, ...], int], Optional[int]], k: int) -> List[bool]:
    """Exact behavioral influence of each read position on rule output.

    For read positions 0..k-1 plus old value at position k, determine whether
    there exist two local inputs differing only at that position whose rule
    outputs differ, treating None (disabled) as a distinct output.  Rule is
    assumed symmetric in the read positions; this is verified separately by
    comparing full and representative checks in finite worlds.
    """
    if k == 0:
        return []
    if all(False for _ in range(k)):
        pass  # unreachable; explicit below
    influence = [False] * k
    # tables[p][key] = first observed output for the remaining values
    tables: List[Dict[Tuple[int, ...], Optional[int]]] = [dict() for _ in range(k)]
    remaining_unknown = k
    # Enumerate all assignments to reads and old.  Early stop when every
    # position is known to influence (no claim about non-influencing positions
    # is made until enumeration is complete).
    for assignment in product(ALPHABET, repeat=k + 1):
        reads = assignment[:k]
        old = assignment[k]
        out = rule(reads, old)
        for p in range(k):
            if influence[p]:
                continue
            key = assignment[:p] + assignment[p + 1:]
            tab = tables[p]
            if key in tab:
                if tab[key] != out:
                    influence[p] = True
                    remaining_unknown -= 1
            else:
                tab[key] = out
        if remaining_unknown == 0:
            return influence
    return influence


def behavioral_influence_edges(world: World, verify_all_reads: bool = False) -> Tuple[Set[Tuple[int, int]], Dict[str, Any]]:
    """Return directed influence edges (reader -> writer) witnessed behaviorally.

    Uses exhaustive local input enumeration.  All events of the same rule
    signature read only neighbours and use permutation-symmetric predicates,
    so influence is computed once per signature and attached to every read
    position of every event with that signature.  With verify_all_reads=True,
    recomputes each event independently and asserts agreement (used on n=6
    worlds).
    """
    cache: Dict[str, List[bool]] = {}
    edges: Set[Tuple[int, int]] = set()
    per_signature: Dict[str, Any] = {}
    for name in world.action_names():
        ev = world.events[name]
        k = len(ev.reads)
        if verify_all_reads:
            infl = _exhaustive_influence_positions(ev.rule, k)
            if ev.signature in cache:
                assert cache[ev.signature] == infl, f"non-identical behavioral profile for signature {ev.signature}"
            else:
                cache[ev.signature] = infl
        else:
            if ev.signature not in cache:
                cache[ev.signature] = _exhaustive_influence_positions(ev.rule, k)
            infl = cache[ev.signature]
        per_signature[ev.signature] = {
            "read_arity": k,
            "influential_positions": [i for i, b in enumerate(infl) if b],
            "any_influence": any(infl),
        }
        for p, flag in enumerate(infl):
            if flag:
                edges.add((ev.reads[p], ev.write))
    return edges, per_signature


def declared_bidirectional_edges(world: World) -> Set[Tuple[int, int]]:
    edges: Set[Tuple[int, int]] = set()
    for i, nbrs in enumerate(world.declared_neighbors):
        for j in nbrs:
            edges.add((i, j))
            edges.add((j, i))
    return edges


def enumerate_states(world: World) -> List[Tuple[int, ...]]:
    return list(product(ALPHABET, repeat=world.n))
