"""B1 exact local-event core: matched-cost fixed vs adaptively maintained connectivity.

Scope: finite n=4 sites, binary site activity, binary link registers on the
6 unordered pairs.  Every event writes exactly one site (site or link register).
No clock, metric, lattice, embedding or physical claim is used; costs are
declared positive integers (or exact rationals) and histories are finite words.

This module is deliberately self-contained and uses only the Python standard
library.  All exact quantities are integer/Fraction computations; decimal
renderings are display-only.
"""

from __future__ import annotations

from fractions import Fraction
import heapq
import itertools
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

N = 4
SITES = tuple(range(N))
PAIRS: Tuple[Tuple[int, int], ...] = tuple(itertools.combinations(SITES, 2))
PAIR_INDEX: Dict[Tuple[int, int], int] = {p: k for k, p in enumerate(PAIRS)}
N_PAIRS = len(PAIRS)
ALL_LINKS = tuple(range(N_PAIRS))


def pair_index(i: int, j: int) -> int:
    return PAIR_INDEX[tuple(sorted((i, j)))]


# ---------------------------------------------------------------------------
# Named topologies (sets of unordered pair indices)
# ---------------------------------------------------------------------------

def ring_links() -> frozenset:
    return frozenset(pair_index(i, (i + 1) % N) for i in range(N))


def star_links(centre: int = 0) -> frozenset:
    return frozenset(pair_index(centre, i) for i in range(N) if i != centre)


def path_links() -> frozenset:
    return frozenset(pair_index(i, i + 1) for i in range(N - 1))


def matching_links() -> frozenset:
    return frozenset({pair_index(0, 1), pair_index(2, 3)})


def complete_links() -> frozenset:
    return frozenset(ALL_LINKS)


# ---------------------------------------------------------------------------
# State encoding and graph predicates
# ---------------------------------------------------------------------------

def state_id(xmask: int, rmask: int) -> int:
    return xmask | (rmask << N)


def unpack(state: int) -> Tuple[int, int]:
    return state & ((1 << N) - 1), state >> N


def bits_of(link_set: Iterable[int]) -> int:
    r = 0
    for k in link_set:
        r |= 1 << k
    return r


def popcount(x: int) -> int:
    return bin(x).count("1")


def active_graph_edges(rmask: int) -> List[Tuple[int, int]]:
    return [PAIRS[k] for k in ALL_LINKS if (rmask >> k) & 1]


def distances_from(rmask: int, src: int) -> List[Optional[int]]:
    """Unweighted shortest-path distances in the active link graph on all sites."""
    adj = [[] for _ in range(N)]
    for i, j in active_graph_edges(rmask):
        adj[i].append(j)
        adj[j].append(i)
    dist: List[Optional[int]] = [None] * N
    dist[src] = 0
    queue = [src]
    head = 0
    while head < len(queue):
        u = queue[head]
        head += 1
        for v in adj[u]:
            if dist[v] is None:
                dist[v] = dist[u] + 1
                queue.append(v)
    return dist


def is_connected(rmask: int) -> bool:
    d = distances_from(rmask, 0)
    return all(x is not None for x in d)


def diameter(rmask: int) -> Optional[int]:
    best = 0
    for s in SITES:
        d = distances_from(rmask, s)
        if any(x is None for x in d):
            return None
        best = max(best, max(x for x in d if x is not None))
    return best


def distance_sum(rmask: int) -> Optional[int]:
    total = 0
    for s in SITES:
        d = distances_from(rmask, s)
        if any(x is None for x in d):
            return None
        for t in SITES:
            if s < t:
                total += d[t]  # type: ignore[operator]
    return total


def all_sites_active(xmask: int) -> bool:
    return xmask == (1 << N) - 1


def is_org_common(xmask: int, rmask: int) -> bool:
    """Functional organization: all sites active and active graph diameter <= 2."""
    return all_sites_active(xmask) and diameter(rmask) is not None and diameter(rmask) <= 2


def is_org_fixed_intact(xmask: int, rmask: int, fixed_links: Iterable[int]) -> bool:
    """Strict fixed-connectivity organization: common predicate AND all fixed links active."""
    if not is_org_common(xmask, rmask):
        return False
    need = bits_of(fixed_links)
    return (rmask & need) == need


# ---------------------------------------------------------------------------
# Symmetry: automorphism group of an allowed-pair set and vertex orbits
# ---------------------------------------------------------------------------

def all_site_permutations() -> List[Tuple[int, ...]]:
    return list(itertools.permutations(SITES))


def maps_links(perm: Sequence[int], links: Iterable[int]) -> frozenset:
    out = []
    for k in links:
        i, j = PAIRS[k]
        out.append(pair_index(perm[i], perm[j]))
    return frozenset(out)


def automorphisms(links: Iterable[int]) -> List[Tuple[int, ...]]:
    T = frozenset(links)
    return [p for p in all_site_permutations() if maps_links(p, T) == T]


def vertex_orbits(links: Iterable[int]) -> List[Tuple[int, ...]]:
    T = frozenset(links)
    aut = automorphisms(T)
    seen = set()
    orbits = []
    for v in SITES:
        if v in seen:
            continue
        orb = tuple(sorted({p[v] for p in aut}))
        for u in orb:
            seen.add(u)
        orbits.append(orb)
    return sorted(orbits)


def is_vertex_transitive(links: Iterable[int]) -> bool:
    return len(vertex_orbits(links)) == 1


def canonical_state_key(xmask: int, rmask: int, links: Iterable[int]) -> Tuple[int, int]:
    """Lexicographically least image of (xmask, rmask) under Aut(allowed links)."""
    aut = automorphisms(links)
    best: Optional[Tuple[int, int]] = None
    for p in aut:
        nx = 0
        for i in SITES:
            if (xmask >> i) & 1:
                nx |= 1 << p[i]
        nr = 0
        for k in ALL_LINKS:
            if (rmask >> k) & 1:
                i, j = PAIRS[k]
                nr |= 1 << pair_index(p[i], p[j])
        key = (nx, nr)
        if best is None or key < best:
            best = key
    assert best is not None
    return best


def canonical_state_id(xmask: int, rmask: int, links: Iterable[int]) -> int:
    nx, nr = canonical_state_key(xmask, rmask, links)
    return state_id(nx, nr)


# ---------------------------------------------------------------------------
# World and local events
# ---------------------------------------------------------------------------

class World:
    """A finite local-event world.

    Parameters
    ----------
    name:
        Human-readable label.
    allowed_links:
        Set of pair indices that may ever be formed (fixed topology T, or all
        6 pairs for the adaptive world).
    fixed_links:
        If not None, the declared fixed topology whose links must all be active
        for the strict fixed-intact organization predicate.
    target:
        'common' (functional O_common) or 'fixed_intact' (O_common AND all
        fixed_links active).
    max_active_links:
        Optional cap on simultaneously active link registers (matched active-link
        budget).  If None, up to all 6 registers may be active.
    """

    def __init__(self, name: str, allowed_links: Iterable[int],
                 fixed_links: Optional[Iterable[int]] = None,
                 target: str = "common",
                 max_active_links: Optional[int] = None,
                 adaptive: bool = False):
        self.name = name
        self.allowed_links = frozenset(allowed_links)
        self.fixed_links = None if fixed_links is None else frozenset(fixed_links)
        self.target = target
        self.max_active_links = max_active_links
        self.adaptive = adaptive

    def is_org(self, xmask: int, rmask: int) -> bool:
        if self.target == "common":
            return is_org_common(xmask, rmask)
        if self.target == "fixed_intact":
            assert self.fixed_links is not None
            return is_org_fixed_intact(xmask, rmask, self.fixed_links)
        raise ValueError(self.target)

    def rootless(self) -> bool:
        return is_vertex_transitive(self.allowed_links)

    def __repr__(self) -> str:
        return (f"World({self.name!r}, allowed={sorted(self.allowed_links)}, "
                f"target={self.target!r}, cap={self.max_active_links})")


# Cost tuple order: (nucleate, form, propagate, damage, break_link)
Costs = Tuple[int, int, int, int, int]


def enabled_events(state: int, world: World, costs: Costs,
                   constructive_only: bool = False) -> List[Tuple[str, int, int]]:
    """Return list of (event_name, kind_index, next_state).

    kind_index order: 0=nucleate, 1=form, 2=propagate, 3=damage, 4=break_link.
    Every event writes exactly one site: a site bit or one link register bit.
    """
    xmask, rmask = unpack(state)
    out: List[Tuple[str, int, int]] = []

    # nucleate(i): write site i active from vacant
    for i in SITES:
        if not ((xmask >> i) & 1):
            out.append((f"nuc{i}", 0, state_id(xmask | (1 << i), rmask)))

    # form(k): write link register k active if at least one endpoint is active
    for k in sorted(world.allowed_links):
        if (rmask >> k) & 1:
            continue
        i, j = PAIRS[k]
        if not (((xmask >> i) & 1) or ((xmask >> j) & 1)):
            continue
        if world.max_active_links is not None and popcount(rmask) >= world.max_active_links:
            continue
        out.append((f"form{i}{j}", 1, state_id(xmask, rmask | (1 << k))))

    # propagate(i->j): write vacant site j active across active link k
    for k in sorted(world.allowed_links):
        if not ((rmask >> k) & 1):
            continue
        i, j = PAIRS[k]
        if ((xmask >> i) & 1) and not ((xmask >> j) & 1):
            out.append((f"prop{i}->{j}", 2, state_id(xmask | (1 << j), rmask)))
        if ((xmask >> j) & 1) and not ((xmask >> i) & 1):
            out.append((f"prop{j}->{i}", 2, state_id(xmask | (1 << i), rmask)))

    if constructive_only:
        return out

    # damage(i): write site i vacant (only that site; no multi-site write)
    for i in SITES:
        if (xmask >> i) & 1:
            out.append((f"dmg{i}", 3, state_id(xmask & ~(1 << i), rmask)))

    # break(k): write link register k off (only that register)
    for k in sorted(world.allowed_links):
        if (rmask >> k) & 1:
            out.append((f"brk{PAIRS[k][0]}{PAIRS[k][1]}", 4,
                        state_id(xmask, rmask & ~(1 << k))))
    return out


def apply_event(state: int, world: World, costs: Costs, event_name: str) -> int:
    for name, _kind, nxt in enabled_events(state, world, costs):
        if name == event_name:
            return nxt
    raise ValueError(f"event {event_name!r} not enabled in state {state}")


# ---------------------------------------------------------------------------
# Exact shortest paths (Dijkstra)
# ---------------------------------------------------------------------------

def dijkstra(world: World, costs: Costs, start: int,
             goal, max_states: int = 200000,
             constructive_only: bool = False) -> Tuple[Optional[int], Optional[List[Tuple[str, int]]]]:
    """Exact minimum additive cost from start to any goal state.

    Returns (min_cost, word) where word is a list of (event_name, event_cost),
    or (None, None) if unreachable.
    """
    dist: Dict[int, int] = {start: 0}
    prev: Dict[int, Tuple[int, str, int]] = {}
    pq: List[Tuple[int, int]] = [(0, start)]
    while pq:
        d, s = heapq.heappop(pq)
        if d != dist.get(s):
            continue
        xm, rm = unpack(s)
        if goal(xm, rm):
            word: List[Tuple[str, int]] = []
            cur = s
            while cur in prev:
                p, name, ecost = prev[cur]
                word.append((name, ecost))
                cur = p
            word.reverse()
            return d, word
        if len(dist) > max_states:
            raise RuntimeError("state limit exceeded")
        for name, kind, nxt in enabled_events(s, world, costs, constructive_only):
            nd = d + costs[kind]
            if nd < dist.get(nxt, 10**18):
                dist[nxt] = nd
                prev[nxt] = (s, name, costs[kind])
                heapq.heappush(pq, (nd, nxt))
    return None, None


def reachable_states(world: World, costs: Costs, start: int = 0,
                     constructive_only: bool = False) -> Set[int]:
    seen = {start}
    stack = [start]
    while stack:
        s = stack.pop()
        for _name, _kind, nxt in enabled_events(s, world, costs, constructive_only):
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return seen


# ---------------------------------------------------------------------------
# Damage bursts (words of one-site-write events)
# ---------------------------------------------------------------------------

def site_loss_burst(state: int, site: int, world: World) -> Tuple[int, List[str]]:
    """Word: damage site, then break every incident active link (each writes one site)."""
    xmask, rmask = unpack(state)
    word = []
    if not ((xmask >> site) & 1):
        return state, word
    xmask &= ~(1 << site)
    word.append(f"dmg{site}")
    new_r = rmask
    for k in sorted(world.allowed_links):
        if (new_r >> k) & 1:
            i, j = PAIRS[k]
            if site in (i, j):
                new_r &= ~(1 << k)
                word.append(f"brk{i}{j}")
    return state_id(xmask, new_r), word


def link_loss_event(state: int, k: int) -> Tuple[int, List[str]]:
    xmask, rmask = unpack(state)
    if not ((rmask >> k) & 1):
        return state, []
    i, j = PAIRS[k]
    return state_id(xmask, rmask & ~(1 << k)), [f"brk{i}{j}"]


# ---------------------------------------------------------------------------
# Canonical topologies and organization states
# ---------------------------------------------------------------------------

def canonical_adaptive_topologies() -> Dict[str, frozenset]:
    """Minimal/dense O_common topologies on 4 active sites."""
    ring = ring_links()
    tri_pendant = frozenset({pair_index(0, 3), pair_index(1, 2),
                             pair_index(1, 3), pair_index(2, 3)})
    k4_minus_01 = frozenset(set(ALL_LINKS) - {pair_index(0, 1)})
    return {
        "star3": star_links(0),
        "ring4": ring,
        "tri_pendant4": tri_pendant,
        "k4_minus1": k4_minus_01,
        "k4_full6": complete_links(),
    }


def org_state_for_links(links: Iterable[int], all_active: bool = True) -> int:
    xmask = (1 << N) - 1 if all_active else 0
    return state_id(xmask, bits_of(links))


def canonical_fixed_state(world: World, all_active: bool = True) -> int:
    assert world.fixed_links is not None
    return org_state_for_links(world.fixed_links, all_active=all_active)


# ---------------------------------------------------------------------------
# Round-cost accounting (declared maintenance + all-pairs communication)
# ---------------------------------------------------------------------------

def round_cost(rmask: int, maintenance_cost: int, communication_cost: int) -> Optional[int]:
    """Declared per-round accounting: |E|*c_m + S(G)*c_c.

    S(G) = sum_{i<j} d_G(i,j) in the realized active-link graph on 4 sites.
    This is a declared accounting observable, not a primitive clock; S(G) is
    exactly the number of link-traversal relay events for one per-pair message
    wave in a sequential relay semantics.
    """
    S = distance_sum(rmask)
    if S is None:
        return None
    return popcount(rmask) * maintenance_cost + S * communication_cost
