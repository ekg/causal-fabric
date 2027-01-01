#!/usr/bin/env python3
"""Exact finite local-event semantics for Round 3 Program D, D6.

D6 separates three operationally different notions on finite deterministic
one-site-write worlds without a global clock:

  * repair closure RC(A): after any declared single-site damage from the
    all-A-active profile, the profile is reachable again using events internal
    to A;
  * maintenance depth MD(A): SCC-condensation height of the operational
    repair-necessity relation u -> v (u in A\\{v} is necessary for repairing
    v), defined when RC(A) holds;
  * self-enabling depth SED(A; x0): SCC-condensation height of the operational
    generation-necessity relation u -> v (v is reachable from origin x0 in
    W|_A, but not in W|_{A\\{u}}), defined when the all-A profile is
    reachable from x0.

No adjacency, metric, lattice, scheduler, probability law or global time is
assumed.  Every quantity is an exact finite Boolean/integer BFS quantity.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Callable, Dict, FrozenSet, Iterable, List, Optional, Sequence, Set, Tuple

State = Tuple[int, ...]


@dataclass(frozen=True)
class Event:
    """One-site-write partial deterministic local event."""

    name: str
    footprint: Tuple[int, ...]
    write: int
    rule: Callable[[Tuple[int, ...]], Optional[int]]

    def output(self, state: State) -> Optional[int]:
        return self.rule(tuple(state[i] for i in self.footprint))


class World:
    """Finite one-site-write local-event world.

    Local alphabet is {0, ..., base-1}; value 1 is the unique role-active
    value, value 0 is the raw/inactive value.  ``damage_value`` is the value
    written by a single-site damage operation (0 for the binary monotone
    repair class of D3, 2 for the three-valued D6 families).
    """

    def __init__(
        self,
        name: str,
        n: int,
        base: int,
        events: Sequence[Event],
        damage_value: int,
        x0: Optional[Sequence[int]] = None,
    ) -> None:
        if base < 2 or damage_value not in range(base) or damage_value == 1:
            raise ValueError("base must be >=2 and damage_value must be inactive")
        self.name = name
        self.n = n
        self.base = base
        self.events = tuple(events)
        self.damage_value = damage_value
        self.x0 = tuple(x0) if x0 is not None else (0,) * n
        if len(self.x0) != n:
            raise ValueError("x0 length mismatch")
        names = [e.name for e in self.events]
        if len(set(names)) != len(names):
            raise ValueError("event names must be unique")
        for e in self.events:
            if not (0 <= e.write < n):
                raise ValueError(f"write out of range in {e.name}")
            if len(set(e.footprint)) != len(e.footprint):
                raise ValueError(f"repeated footprint site in {e.name}")
            if e.write not in e.footprint:
                raise ValueError(f"write site absent from footprint in {e.name}")
            for u in e.footprint:
                if not (0 <= u < n):
                    raise ValueError(f"footprint out of range in {e.name}")

    # -- state helpers -------------------------------------------------------

    def collect(self, mask: int) -> State:
        """All-A-active profile for site mask A (outside sites raw 0)."""
        return tuple(1 if (mask >> i) & 1 else 0 for i in range(self.n))

    def origin_on(self, mask: int, x0: Optional[Sequence[int]] = None) -> State:
        origin = self.x0 if x0 is None else tuple(x0)
        return tuple(origin[i] if (mask >> i) & 1 else 0 for i in range(self.n))

    def events_in(self, mask: int, forbidden: Optional[int] = None) -> Tuple[Event, ...]:
        out = []
        for e in self.events:
            if not ((mask >> e.write) & 1):
                continue
            if any(not ((mask >> u) & 1) for u in e.footprint):
                continue
            if forbidden is not None and forbidden in e.footprint:
                continue
            out.append(e)
        return tuple(out)

    def apply(self, state: State, event: Event) -> Optional[State]:
        out = event.output(state)
        if out is None:
            return None
        if out not in range(self.base):
            raise ValueError(f"event {event.name} wrote value outside alphabet")
        y = list(state)
        y[event.write] = out
        return tuple(y)

    def damage(self, state: State, v: int) -> State:
        if state[v] != 1:
            raise ValueError("single-site damage applies only to an active site")
        y = list(state)
        y[v] = self.damage_value
        return tuple(y)

    def active_set(self, state: State) -> FrozenSet[int]:
        return frozenset(i for i in range(self.n) if state[i] == 1)

    # -- bounded reachability ------------------------------------------------

    def can_reach(
        self,
        mask: int,
        start: State,
        target: State,
        forbidden: Optional[int] = None,
    ) -> Tuple[bool, int]:
        """Shortest legal event-word length from start to target in W|_A."""
        events = self.events_in(mask, forbidden=forbidden)
        if start == target:
            return True, 0
        seen: Dict[State, int] = {start: 0}
        dq = deque([start])
        while dq:
            x = dq.popleft()
            d = seen[x]
            for e in events:
                y = self.apply(x, e)
                if y is None or y == x or y in seen:
                    continue
                if y == target:
                    return True, d + 1
                seen[y] = d + 1
                dq.append(y)
        return False, -1

    def reachable_states(
        self,
        mask: int,
        start: State,
        forbidden: Optional[int] = None,
    ) -> Set[State]:
        events = self.events_in(mask, forbidden=forbidden)
        seen = {start}
        dq = deque([start])
        while dq:
            x = dq.popleft()
            for e in events:
                y = self.apply(x, e)
                if y is None or y in seen:
                    continue
                seen.add(y)
                dq.append(y)
        return seen

    def reachable_active_sites(
        self,
        mask: int,
        x0: Optional[Sequence[int]] = None,
    ) -> FrozenSet[int]:
        start = self.origin_on(mask, x0)
        states = self.reachable_states(mask, start)
        out: Set[int] = set()
        for x in states:
            for i in range(self.n):
                if (mask >> i) & 1 and x[i] == 1:
                    out.add(i)
        return frozenset(out)

    # -- repair closure, maintenance depth -----------------------------------

    def rc(self, mask: int) -> bool:
        """One-shot single-site repair closure of profile A=mask."""
        if mask == 0:
            return False
        target = self.collect(mask)
        for v in range(self.n):
            if not ((mask >> v) & 1):
                continue
            start = self.damage(target, v)
            ok, _ = self.can_reach(mask, start, target)
            if not ok:
                return False
        return True

    def repair_lengths(self, mask: int) -> Optional[Dict[int, int]]:
        if not self.rc(mask):
            return None
        target = self.collect(mask)
        out = {}
        for v in range(self.n):
            if (mask >> v) & 1:
                ok, d = self.can_reach(mask, self.damage(target, v), target)
                assert ok
                out[v] = d
        return out

    def maintenance_necessity(self, mask: int, v: int) -> Tuple[int, ...]:
        """Operational sites u in A\\{v} without which damage to v is not repairable."""
        if not self.rc(mask):
            raise ValueError("maintenance necessity requires RC(A)")
        target = self.collect(mask)
        start = self.damage(target, v)
        out = []
        for u in range(self.n):
            if u == v or not ((mask >> u) & 1):
                continue
            ok, _ = self.can_reach(mask, start, target, forbidden=u)
            if not ok:
                out.append(u)
        return tuple(out)

    def md(self, mask: int) -> Optional[int]:
        if not self.rc(mask):
            return None
        nodes = [i for i in range(self.n) if (mask >> i) & 1]
        edges = []
        for v in nodes:
            for u in self.maintenance_necessity(mask, v):
                edges.append((u, v))
        return condensation_height(nodes, edges)[0]

    # -- generation, self-enabling depth -------------------------------------

    def generatable(self, mask: int, x0: Optional[Sequence[int]] = None) -> bool:
        if mask == 0:
            return False
        start = self.origin_on(mask, x0)
        target = self.collect(mask)
        ok, _ = self.can_reach(mask, start, target)
        return ok

    def generation_necessity(
        self, mask: int, x0: Optional[Sequence[int]] = None
    ) -> Optional[Dict[int, Tuple[int, ...]]]:
        """SNec(v) = {u in A\\{v}: v unreachable in W|_{A\\{u}} from x0}.

        Returns None unless the all-A profile is reachable from x0 in W|_A.
        """
        if not self.generatable(mask, x0):
            return None
        nodes = [i for i in range(self.n) if (mask >> i) & 1]
        out: Dict[int, Tuple[int, ...]] = {}
        for v in nodes:
            needed = []
            for u in nodes:
                if u == v:
                    continue
                active = self.reachable_active_sites(mask & ~(1 << u), x0)
                if v not in active:
                    needed.append(u)
            out[v] = tuple(needed)
        return out

    def sed(self, mask: int, x0: Optional[Sequence[int]] = None) -> Optional[int]:
        snec = self.generation_necessity(mask, x0)
        if snec is None:
            return None
        nodes = [i for i in range(self.n) if (mask >> i) & 1]
        edges = [(u, v) for v, us in snec.items() for u in us]
        return condensation_height(nodes, edges)[0]

    def gateway(self, mask: int, x0: Optional[Sequence[int]], u: int, v: int) -> bool:
        snec = self.generation_necessity(mask, x0)
        if snec is None:
            return False
        return u in snec.get(v, ())

    # -- shortest generation words -------------------------------------------

    def shortest_generation_info(
        self, mask: int, x0: Optional[Sequence[int]] = None
    ) -> Tuple[int, int]:
        """Return (shortest length, number of shortest legal event sequences)."""
        start = self.origin_on(mask, x0)
        target = self.collect(mask)
        events = self.events_in(mask)
        dist: Dict[State, int] = {start: 0}
        ways: Dict[State, int] = {start: 1}
        dq = deque([start])
        while dq:
            x = dq.popleft()
            if x == target:
                continue
            for e in events:
                y = self.apply(x, e)
                if y is None or y == x:
                    continue
                nd = dist[x] + 1
                if y not in dist:
                    dist[y] = nd
                    ways[y] = ways[x]
                    dq.append(y)
                elif dist[y] == nd:
                    ways[y] += ways[x]
        if target not in dist:
            return -1, 0
        return dist[target], ways[target]


# ---------------------------------------------------------------------------
# Graph condensation height
# ---------------------------------------------------------------------------

def condensation_height(
    nodes: Sequence[int], edges: Iterable[Tuple[int, int]]
) -> Tuple[int, List[Tuple[int, ...]]]:
    """Longest directed path (in edges) in the SCC condensation of a digraph."""
    nodes = sorted(set(nodes))
    idx = {v: i for i, v in enumerate(nodes)}
    n = len(nodes)
    adj: List[Set[int]] = [set() for _ in range(n)]
    radj: List[Set[int]] = [set() for _ in range(n)]
    for u, v in edges:
        if u == v or u not in idx or v not in idx:
            continue
        iu, iv = idx[u], idx[v]
        adj[iu].add(iv)
        radj[iv].add(iu)

    # Kosaraju, deterministic order.
    seen = [False] * n
    order: List[int] = []
    for s in range(n):
        if seen[s]:
            continue
        stack: List[Tuple[int, Iterable[int]]] = [(s, iter(sorted(adj[s])))]
        seen[s] = True
        while stack:
            v, it = stack[-1]
            advanced = False
            for w in it:
                if not seen[w]:
                    seen[w] = True
                    stack.append((w, iter(sorted(adj[w]))))
                    advanced = True
                    break
            if not advanced:
                order.append(v)
                stack.pop()

    comp = [-1] * n
    comps: List[Tuple[int, ...]] = []
    cid = 0
    for s in reversed(order):
        if comp[s] != -1:
            continue
        members: List[int] = []
        stack = [s]
        comp[s] = cid
        while stack:
            v = stack.pop()
            members.append(v)
            for w in sorted(radj[v]):
                if comp[w] == -1:
                    comp[w] = cid
                    stack.append(w)
        comps.append(tuple(sorted(nodes[i] for i in members)))
        cid += 1

    dag: List[Set[int]] = [set() for _ in range(cid)]
    for iu in range(n):
        for iv in adj[iu]:
            if comp[iu] != comp[iv]:
                dag[comp[iu]].add(comp[iv])
    indeg = [0] * cid
    for u in range(cid):
        for v in dag[u]:
            indeg[v] += 1
    dq = deque([c for c in range(cid) if indeg[c] == 0])
    topo: List[int] = []
    while dq:
        c = dq.popleft()
        topo.append(c)
        for v in sorted(dag[c]):
            indeg[v] -= 1
            if indeg[v] == 0:
                dq.append(v)
    dp = [0] * cid
    for c in topo:
        for v in dag[c]:
            if dp[c] + 1 > dp[v]:
                dp[v] = dp[c] + 1
    height = max(dp) if dp else 0
    return height, comps


# ---------------------------------------------------------------------------
# Minimal cores and exact subset searches
# ---------------------------------------------------------------------------

def minimal_rc_cores(world: World, universe: Optional[int] = None) -> List[int]:
    """Inclusion-minimal nonempty site masks with RC true."""
    if universe is None:
        universe = (1 << world.n) - 1
    rc_masks = []
    sub = universe
    while sub:
        if world.rc(sub):
            rc_masks.append(sub)
        sub = (sub - 1) & universe
    minimal = []
    for m in rc_masks:
        is_min = True
        for other in rc_masks:
            if other != m and (other & m) == other:
                is_min = False
                break
        if is_min:
            minimal.append(m)
    return sorted(minimal)


def mask_sites(mask: int) -> Tuple[int, ...]:
    out = []
    i = 0
    while (1 << i) <= mask:
        if (mask >> i) & 1:
            out.append(i)
        i += 1
    return tuple(out)


def all_nonempty_masks(n: int) -> List[int]:
    return list(range(1, 1 << n))
