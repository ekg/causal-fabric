"""Exact arithmetic and finite local-event semantics for Lane F (statistical/asymptotic).

This module is self-contained (stdlib + optional sympy used only in f_study).
It declares explicitly the two specializations studied by this lane:

1. A deterministic local-event world (generational nucleation / growth / role /
   catalysis / optional disturbance) on finite graphs, with one-site writes and
   exact rational/word counting.
2. A continuous-time contact-process family (declared graph interaction
   structure) with optional spontaneous nucleation and exact rational Markov
   chain computations.

No global clock, metric, lattice, or supplied structure is assumed beyond the
explicitly named finite graph and the explicitly named local rules.
"""
from __future__ import annotations

from dataclasses import dataclass
from collections import defaultdict
from fractions import Fraction
from itertools import product
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

VAC, RAW, SCAF, ROLE = 0, 1, 2, 3


# ---------------------------------------------------------------------------
# Graph families (declared finite interaction structure)
# ---------------------------------------------------------------------------

def neighbors_from_edges(n: int, edges: Sequence[Tuple[int, int]]) -> Tuple[Tuple[int, ...], ...]:
    adj = [set() for _ in range(n)]
    for u, v in edges:
        if u == v:
            continue
        adj[u].add(v)
        adj[v].add(u)
    return tuple(tuple(sorted(a)) for a in adj)


def graph_edges(graph: str, n: int) -> List[Tuple[int, int]]:
    if graph == "path":
        return [(i, i + 1) for i in range(n - 1)]
    if graph == "cycle":
        return [(i, (i + 1) % n) for i in range(n)]
    if graph == "star":
        return [(0, i) for i in range(1, n)]
    if graph == "complete":
        return [(i, j) for i in range(n) for j in range(i + 1, n)]
    if graph == "grid2x3":
        if n != 6:
            raise ValueError("grid2x3 requires n=6")
        return [(0, 1), (1, 2), (3, 4), (4, 5), (0, 3), (1, 4), (2, 5)]
    raise ValueError(f"unknown graph {graph}")


def neighbors_of(graph: str, n: int) -> Tuple[Tuple[int, ...], ...]:
    return neighbors_from_edges(n, graph_edges(graph, n))


# ---------------------------------------------------------------------------
# Deterministic local-event world
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class LocalEvent:
    name: str
    site: int
    kind: str  # nucleate | grow | role | catalyze | disrupt


@dataclass
class World:
    graph: str
    n: int
    initial: Tuple[int, ...]
    neighbors: Tuple[Tuple[int, ...], ...]
    theta: int = 2
    allow_catalyze: bool = True
    allow_grow: bool = True
    role_rule: str = "scaffold_or_role"
    events: Tuple[LocalEvent, ...] = ()

    @property
    def actions(self) -> Tuple[str, ...]:
        return tuple(ev.name for ev in self.events)


def default_raw_sites(graph: str, n: int, raw_sites: Optional[Sequence[int]] = None) -> Tuple[int, ...]:
    if raw_sites is not None:
        return tuple(raw_sites)
    if graph == "star":
        return (1, 2)
    if graph == "complete":
        return (0, 2)
    return (0, 2)


def build_world(
    graph: str,
    n: int,
    theta: int = 2,
    allow_catalyze: bool = True,
    allow_grow: bool = True,
    role_rule: str = "scaffold_or_role",
    raw_sites: Optional[Sequence[int]] = None,
    allow_disrupt: bool = False,
) -> World:
    """Build a deterministic local-event world matching the Stage-1 calibration rules.

    Rules (one-site writes; each event reads the site's graph neighbors):
      nucleate_i : VAC -> SCAF if >= theta raw neighbors
      grow_i     : VAC or RAW -> SCAF if an adjacent SCAF exists
      role_i     : VAC or RAW -> ROLE if an adjacent SCAF/ROLE exists
                   (or strictly adjacent SCAF for role_rule == 'scaffold_only')
      catalyze_i : VAC -> SCAF if an adjacent ROLE exists
      disrupt_i  : non-VAC -> VAC (optional; used in disturbance analysis)
    """
    if graph == "grid2x3":
        n = 6
    neigh = neighbors_of(graph, n)
    raw = default_raw_sites(graph, n, raw_sites)
    arr = [VAC] * n
    for r in raw:
        arr[r] = RAW
    initial = tuple(arr)
    events: List[LocalEvent] = []
    for i in range(n):
        events.append(LocalEvent(f"nucleate_{i}", i, "nucleate"))
        if allow_grow:
            events.append(LocalEvent(f"grow_{i}", i, "grow"))
        if role_rule in ("scaffold_or_role", "scaffold_only"):
            events.append(LocalEvent(f"role_{i}", i, "role"))
        else:
            raise ValueError(role_rule)
        if allow_catalyze:
            events.append(LocalEvent(f"catalyze_{i}", i, "catalyze"))
        if allow_disrupt:
            events.append(LocalEvent(f"disrupt_{i}", i, "disrupt"))
    return World(graph, n, initial, neigh, theta, allow_catalyze, allow_grow, role_rule, tuple(events))


def apply_location(world: World, state: Tuple[int, ...], ev: LocalEvent) -> Optional[Tuple[int, ...]]:
    """Return next state or None if the event guard is false."""
    i = ev.site
    old = state[i]
    nb = world.neighbors[i]
    reads = [state[j] for j in nb]
    if ev.kind == "nucleate":
        new = SCAF if (old == VAC and sum(1 for v in reads if v == RAW) >= world.theta) else None
    elif ev.kind == "grow":
        new = SCAF if (old in (VAC, RAW) and any(v == SCAF for v in reads)) else None
    elif ev.kind == "role":
        if world.role_rule == "scaffold_or_role":
            new = ROLE if (old in (VAC, RAW) and any(v in (SCAF, ROLE) for v in reads)) else None
        else:
            new = ROLE if (old == VAC and any(v == SCAF for v in reads)) else None
    elif ev.kind == "catalyze":
        new = SCAF if (old == VAC and any(v == ROLE for v in reads)) else None
    elif ev.kind == "disrupt":
        new = VAC if old != VAC else None
    else:
        raise ValueError(ev.kind)
    if new is None:
        return None
    out = list(state)
    out[i] = new
    return tuple(out)


def apply_named(world: World, state: Tuple[int, ...], name: str) -> Optional[Tuple[int, ...]]:
    for ev in world.events:
        if ev.name == name:
            return apply_location(world, state, ev)
    raise KeyError(name)


def enabled_actions(world: World, state: Tuple[int, ...]) -> List[Tuple[str, Tuple[int, ...]]]:
    out: List[Tuple[str, Tuple[int, ...]]] = []
    for ev in world.events:
        nxt = apply_location(world, state, ev)
        if nxt is not None and nxt != state:
            out.append((ev.name, nxt))
    out.sort(key=lambda t: t[0])
    return out


# ---------------------------------------------------------------------------
# Goals
# ---------------------------------------------------------------------------

def structure_counts(state: Tuple[int, ...]) -> Dict[str, int]:
    return {
        "raw": sum(1 for v in state if v == RAW),
        "scaffold": sum(1 for v in state if v == SCAF),
        "role": sum(1 for v in state if v == ROLE),
        "vacant": sum(1 for v in state if v == VAC),
    }


def alternating_chain(state: Tuple[int, ...], neighbors: Tuple[Tuple[int, ...], ...],
                      length: int = 4) -> Optional[List[int]]:
    """Simple path of distinct vertices whose states alternate SCAF, ROLE, ..."""
    n = len(state)

    def dfs(path: List[int]) -> Optional[List[int]]:
        if len(path) == length:
            return path[:]
        last = path[-1]
        if state[last] == SCAF:
            want = ROLE
        elif state[last] == ROLE:
            want = SCAF
        else:
            return None
        for v in neighbors[last]:
            if v in path or state[v] != want:
                continue
            r = dfs(path + [v])
            if r is not None:
                return r
        return None

    for start in range(n):
        if state[start] in (SCAF, ROLE):
            r = dfs([start])
            if r is not None:
                return r
    return None


def generational_goal(state: Tuple[int, ...], neighbors: Tuple[Tuple[int, ...], ...],
                      chain_len: int = 4, scaffold_goal: int = 3,
                      role_goal: int = 2) -> bool:
    c = structure_counts(state)
    return (c["scaffold"] >= scaffold_goal and c["role"] >= role_goal
            and alternating_chain(state, neighbors, chain_len) is not None)


def counts_goal(state: Tuple[int, ...], scaffold_goal: int = 1, role_goal: int = 1) -> bool:
    c = structure_counts(state)
    return c["scaffold"] >= scaffold_goal and c["role"] >= role_goal


def longest_simple_path_len(neighbors: Tuple[Tuple[int, ...], ...]) -> int:
    n = len(neighbors)
    best = 0

    def dfs(v: int, visited: set, length: int) -> None:
        nonlocal best
        if length > best:
            best = length
        for w in neighbors[v]:
            if w not in visited:
                visited.add(w)
                dfs(w, visited, length + 1)
                visited.remove(w)

    for start in range(n):
        dfs(start, {start}, 1)
    return best


# ---------------------------------------------------------------------------
# Exact word counting and endogenous choice laws
# ---------------------------------------------------------------------------

def word_counts(world: World, L: int, goal_fn) -> Dict[str, object]:
    """Exact counts of fully enabled words of length L, and goal words.

    A word of length L is a sequence of L enabled actions; it stops if no
    non-disrupt action is enabled before length L.  Goal is evaluated at the
    endpoint of the length-L word.
    """
    dp: Dict[Tuple[int, ...], int] = {world.initial: 1}
    for _ in range(L):
        nd: Dict[Tuple[int, ...], int] = defaultdict(int)
        for st, cnt in dp.items():
            for _a, nxt in enabled_actions(world, st):
                nd[nxt] += cnt
        dp = nd
    total = sum(dp.values())
    goal = sum(cnt for st, cnt in dp.items() if goal_fn(st))
    return {
        "L": L,
        "total": int(total),
        "goal": int(goal),
        "goal_fraction": Fraction(goal, total) if total else None,
        "endpoint_counts": dp,
    }


def enumerate_words(world: World, L: int, goal_fn) -> List[Tuple[Tuple[str, ...], Tuple[int, ...], bool]]:
    """Explicit enumeration of all enabled words (use only for small L/n)."""
    out: List[Tuple[Tuple[str, ...], Tuple[int, ...], bool]] = []

    def rec(st: Tuple[int, ...], word: List[str]) -> None:
        if len(word) == L:
            out.append((tuple(word), st, bool(goal_fn(st))))
            return
        for a, nxt in enabled_actions(world, st):
            rec(nxt, word + [a])

    rec(world.initial, [])
    return out


def choice_probabilities(world: World, L: int, goal_fn) -> Dict[str, Optional[Fraction]]:
    """Exact goal probability under three endogenous laws, with terminal absorption.

    - word: uniform over fully enabled length-L words (conditioned on L steps).
    - event_uniform: at every state choose uniformly among enabled actions; if
      none, stay (terminal absorbing).
    - site_uniform: choose uniformly among sites with >=1 enabled action, then
      uniformly among enabled actions at that site; terminal absorbing.
    Goal is monotone under non-disrupt events, so "goal by time L" equals
    "goal at time L" for these laws.
    """
    wc = word_counts(world, L, goal_fn)
    pe: Dict[Tuple[int, ...], Fraction] = {world.initial: Fraction(1)}
    ps: Dict[Tuple[int, ...], Fraction] = {world.initial: Fraction(1)}
    for _ in range(L):
        nde: Dict[Tuple[int, ...], Fraction] = defaultdict(Fraction)
        nds: Dict[Tuple[int, ...], Fraction] = defaultdict(Fraction)
        for st, p in pe.items():
            en = enabled_actions(world, st)
            if not en:
                nde[st] += p
                continue
            q = p * Fraction(1, len(en))
            for _a, nxt in en:
                nde[nxt] += q
        for st, p in ps.items():
            en = enabled_actions(world, st)
            if not en:
                nds[st] += p
                continue
            bysite: Dict[int, List[Tuple[int, ...]]] = defaultdict(list)
            for a, nxt in en:
                site = int(a.split("_")[1])
                bysite[site].append(nxt)
            S = len(bysite)
            for lst in bysite.values():
                q = p * Fraction(1, S) * Fraction(1, len(lst))
                for nxt in lst:
                    nds[nxt] += q
        pe, ps = nde, nds
    event_prob = sum(p for st, p in pe.items() if goal_fn(st))
    site_prob = sum(p for st, p in ps.items() if goal_fn(st))
    return {
        "word": wc["goal_fraction"],
        "event_uniform": event_prob,
        "site_uniform": site_prob,
    }


# ---------------------------------------------------------------------------
# Exact rational linear algebra (Gaussian elimination)
# ---------------------------------------------------------------------------

def solve_linear(A: List[List[Fraction]], b: List[Fraction]) -> List[Fraction]:
    """Exact solution of A x = b over Q (unique solution assumed)."""
    n = len(A)
    M = [list(A[i]) + [b[i]] for i in range(n)]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if M[r][col] != 0:
                piv = r
                break
        if piv is None:
            raise ValueError("singular linear system")
        M[col], M[piv] = M[piv], M[col]
        pv = M[col][col]
        M[col] = [x / pv for x in M[col]]
        for r in range(n):
            if r != col and M[r][col] != 0:
                f = M[r][col]
                M[r] = [M[r][k] - f * M[col][k] for k in range(n + 1)]
    return [M[i][n] for i in range(n)]


# ---------------------------------------------------------------------------
# Reachability helpers
# ---------------------------------------------------------------------------

def reachable_states(world: World) -> set:
    seen = {world.initial}
    from collections import deque
    q = deque([world.initial])
    acts = world.actions
    while q:
        st = q.popleft()
        for a in acts:
            nxt = apply_named(world, st, a)
            if nxt is not None and nxt not in seen:
                seen.add(nxt)
                q.append(nxt)
    return seen


def min_goal_events(world: World, goal_fn, max_states: int = 200000) -> Tuple[Optional[int], int]:
    """BFS minimal event count to goal; returns (distance or None, states seen)."""
    from collections import deque
    if goal_fn(world.initial):
        return 0, 1
    q = deque([world.initial])
    dist = {world.initial: 0}
    while q:
        st = q.popleft()
        for _a, nxt in enabled_actions(world, st):
            if nxt in dist:
                continue
            dist[nxt] = dist[st] + 1
            if goal_fn(nxt):
                return dist[nxt], len(dist)
            if len(dist) > max_states:
                return None, len(dist)
            q.append(nxt)
    return None, len(dist)
