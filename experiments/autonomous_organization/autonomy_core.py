"""Exact finite asynchronous local-event semantics for autonomous organization.

No primitive global clock, metric, lattice or supplied structure-installation
action is assumed.  Events read declared local sites and write exactly one site;
histories are finite words of local events with exact event-count cost.
"""
from __future__ import annotations
from collections import deque
from dataclasses import dataclass, field
from heapq import heappop, heappush
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple


@dataclass(frozen=True)
class AutonomyEvent:
    name: str
    reads: Tuple[int, ...]
    write: int
    rule: Callable[[Tuple[Any, ...], Any], Any]
    description: str = ""


@dataclass
class AutonomyWorld:
    n: int
    initial: Tuple[Any, ...]
    events: Dict[str, AutonomyEvent]
    neighbors: Tuple[Tuple[int, ...], ...]
    description: str = ""

    def __post_init__(self) -> None:
        if len(self.initial) != self.n:
            raise ValueError("initial length mismatch")
        if len(self.neighbors) != self.n:
            raise ValueError("neighbors length mismatch")
        for k, ev in self.events.items():
            if k != ev.name:
                raise ValueError("event key mismatch")
            if not (0 <= ev.write < self.n):
                raise ValueError("write out of range")
            for r in ev.reads:
                if not (0 <= r < self.n):
                    raise ValueError("read out of range")

    def actions(self) -> Tuple[str, ...]:
        return tuple(sorted(self.events))


def apply_event(world: AutonomyWorld, state: Tuple[Any, ...], event_name: str) -> Optional[Tuple[Any, ...]]:
    ev = world.events[event_name]
    new_val = ev.rule(tuple(state[i] for i in ev.reads), state[ev.write])
    if new_val is None:
        return None
    out = list(state); out[ev.write] = new_val
    return tuple(out)


def run_word(world: AutonomyWorld, state: Tuple[Any, ...], word: Sequence[str]) -> Optional[Tuple[Any, ...]]:
    cur: Optional[Tuple[Any, ...]] = state
    for a in word:
        if cur is None:
            return None
        cur = apply_event(world, cur, a)
    return cur


def shortest_to_goal(
    world: AutonomyWorld,
    init: Tuple[Any, ...],
    goal: Callable[[Tuple[Any, ...]], bool],
    max_budget: Optional[int] = None,
    actions: Optional[Sequence[str]] = None,
    max_states: int = 200000,
) -> Dict[str, Any]:
    """Exact BFS over finite state space; returns minimal event count and witness."""
    acts = tuple(actions) if actions is not None else world.actions()
    if goal(init):
        return {"reachable": True, "min_events": 0, "witness": [], "states_explored": 1}
    q = deque([init])
    parent: Dict[Tuple[Any, ...], Tuple[Optional[Tuple[Any, ...]], Optional[str]]] = {init: (None, None)}
    dist: Dict[Tuple[Any, ...], int] = {init: 0}
    while q:
        st = q.popleft()
        d = dist[st]
        if max_budget is not None and d >= max_budget:
            continue
        for a in acts:
            nxt = apply_event(world, st, a)
            if nxt is None or nxt in parent:
                continue
            parent[nxt] = (st, a)
            dist[nxt] = d + 1
            if len(parent) > max_states:
                raise RuntimeError("state-space cap exceeded")
            if goal(nxt):
                word: List[str] = []
                cur = nxt
                while parent[cur][0] is not None:
                    prev, act = parent[cur]
                    word.append(act)  # type: ignore[arg-type]
                    cur = prev  # type: ignore[assignment]
                return {"reachable": True, "min_events": d + 1, "witness": list(reversed(word)), "states_explored": len(parent)}
            q.append(nxt)
    return {"reachable": False, "min_events": None, "witness": None, "states_explored": len(parent)}


def reachable_within(world: AutonomyWorld, init: Tuple[Any, ...], budget: int, actions: Optional[Sequence[str]] = None) -> Dict[Tuple[Any, ...], Tuple[int, Tuple[str, ...]]]:
    """All states reachable with event count <= budget (minimal word per state)."""
    acts = tuple(actions) if actions is not None else world.actions()
    best: Dict[Tuple[Any, ...], Tuple[int, Tuple[str, ...]]] = {init: (0, ())}
    q = deque([init])
    while q:
        st = q.popleft()
        d, word = best[st]
        if d >= budget:
            continue
        for a in acts:
            nxt = apply_event(world, st, a)
            if nxt is None:
                continue
            nd = d + 1
            prev = best.get(nxt)
            if prev is None or (nd, len(word) + 1, word + (a,)) < (prev[0], len(prev[1]), prev[1]):
                best[nxt] = (nd, word + (a,))
                q.append(nxt)
    return best


def state_structure_counts(state: Tuple[int, ...], scaffold: int = 2, role: int = 3, raw: int = 1) -> Dict[str, int]:
    return {
        "raw": sum(1 for v in state if v == raw),
        "scaffold": sum(1 for v in state if v == scaffold),
        "role": sum(1 for v in state if v == role),
        "vacant": sum(1 for v in state if v == 0),
    }
