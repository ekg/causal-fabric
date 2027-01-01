#!/usr/bin/env python3
"""D1 exact finite world: rootless symmetric generated-pathway world.

Declaration / scope
-------------------
Four interchangeable sites ``V = {0,1,2,3}`` carry a binary activity bit.
Every unordered pair carries a lifetime register ``l_ij in {0,1,2}``.
The complete pair set is a supplied *interaction opportunity* (a well-mixed,
non-geometric, low-diameter supply), not generated connectivity.  Generated
connectivity is ``E(s) = {ij : l_ij > 0}`` and starts empty.  All events are
local one-site writes, ``S_4``-equivariant, and use no site index, root, or
target shape.  The initial state is the all-inactive, all-zero state, fixed by
all site permutations.  A symmetric unguarded ``nucleate_i`` event is the
declared external first distinction (all ``nucleate_i`` are one ``S_4`` orbit);
it is disabled in maintenance, extension and ablation computations.

No primitive clock, metric, lattice, dimension, probability distribution,
physical/quantum/gravity lift or evolutionary selection claim is made.  The
two-sort representation (activity sites and pair registers) is a declared
specialization; see D1_README.md.
"""
from __future__ import annotations

import itertools
from collections import deque
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

State = Tuple[int, ...]
Action = Tuple

N = 4
L = 2
PAIRS: Tuple[Tuple[int, int], ...] = tuple(
    (i, j) for i in range(N) for j in range(i + 1, N)
)
PAIR_INDEX: Dict[Tuple[int, int], int] = {p: k for k, p in enumerate(PAIRS)}
EDGE_COUNT = len(PAIRS)


# ---------------------------------------------------------------------------
# States and structural predicates
# ---------------------------------------------------------------------------

def pair_key(i: int, j: int) -> Tuple[int, int]:
    return (i, j) if i < j else (j, i)


def edge_lifetime(state: State, pair: Tuple[int, int], n: int = N) -> int:
    return int(state[n + PAIR_INDEX[pair_key(*pair)]])


def active_nodes(state: State, n: int = N) -> Tuple[int, ...]:
    return tuple(i for i in range(n) if state[i] == 1)


def active_edges(state: State, n: int = N) -> Tuple[Tuple[int, int], ...]:
    return tuple(
        PAIRS[k] for k in range(len(PAIRS)) if state[n + k] > 0
    )


def interior_edges(state: State, n: int = N) -> Tuple[Tuple[int, int], ...]:
    A = set(active_nodes(state, n))
    return tuple(p for p in active_edges(state, n) if p[0] in A and p[1] in A)


def boundary_edges(state: State, n: int = N) -> Tuple[Tuple[int, int], ...]:
    A = set(active_nodes(state, n))
    return tuple(p for p in active_edges(state, n) if (p[0] in A) ^ (p[1] in A))


def orphan_edges(state: State, n: int = N) -> Tuple[Tuple[int, int], ...]:
    A = set(active_nodes(state, n))
    return tuple(p for p in active_edges(state, n) if p[0] not in A and p[1] not in A)


def connected_on(A: Sequence[int], I: Sequence[Tuple[int, int]]) -> bool:
    """Connectivity of the graph ``(A, I)``; false for |A| < 2."""
    A = list(A)
    if len(A) < 2:
        return False
    adj: Dict[int, set] = {a: set() for a in A}
    for a, b in I:
        if a in adj and b in adj:
            adj[a].add(b)
            adj[b].add(a)
    seen = {A[0]}
    stack = [A[0]]
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return len(seen) == len(A)


def collective(state: State, n: int = N) -> bool:
    """At least two active sites connected by active interior pathways."""
    A = active_nodes(state, n)
    return len(A) >= 2 and connected_on(A, interior_edges(state, n))


def closed_collective(state: State, n: int = N) -> bool:
    """Symmetric base commitment: active collective with no boundary/orphan edge."""
    return (
        collective(state, n)
        and not boundary_edges(state, n)
        and not orphan_edges(state, n)
    )


def cycle_core(state: State, n: int = N) -> bool:
    """Stricter predicate: closed collective with interior degree >= 2 everywhere."""
    if not closed_collective(state, n):
        return False
    A = active_nodes(state, n)
    I = interior_edges(state, n)
    deg = {a: 0 for a in A}
    for a, b in I:
        deg[a] += 1
        deg[b] += 1
    return all(v >= 2 for v in deg.values())


def active_mask(state: State, n: int = N) -> int:
    m = 0
    for i in range(n):
        if state[i] == 1:
            m |= 1 << i
    return m


def mask_to_nodes(mask: int, n: int = N) -> Tuple[int, ...]:
    return tuple(i for i in range(n) if (mask >> i) & 1)


def mask_to_state(mask: int, edge_lifetimes: Sequence[int], n: int = N) -> State:
    assert len(edge_lifetimes) == len(PAIRS)
    return tuple(1 if (mask >> i) & 1 else 0 for i in range(n)) + tuple(edge_lifetimes)


def make_state(
    active: Sequence[int],
    edges: Dict[Tuple[int, int], int],
    n: int = N,
    L: int = L,
) -> State:
    lifetimes = [0] * len(PAIRS)
    for p, v in edges.items():
        assert 0 <= v <= L, (p, v)
        lifetimes[PAIR_INDEX[pair_key(*p)]] = int(v)
    return mask_to_state(
        sum(1 << i for i in active), lifetimes, n
    )


def all_states(n: int = N, L: int = L) -> List[State]:
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    return [
        tuple(nodes) + tuple(edges)
        for nodes in itertools.product((0, 1), repeat=n)
        for edges in itertools.product(range(L + 1), repeat=len(pairs))
    ]


# ---------------------------------------------------------------------------
# Actions and transition semantics
# ---------------------------------------------------------------------------

def all_actions(n: int = N, L: int = L) -> List[Action]:
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    pidx = {p: k for k, p in enumerate(pairs)}
    acts: List[Action] = []
    for k in range(len(pairs)):
        acts.append(("grow", k))
        acts.append(("renew", k))
        acts.append(("decay_edge", k))
    for i, j in pairs:
        _ = pidx[(i, j)]
        acts.append(("conduct", pidx[(i, j)], j))
        acts.append(("conduct", pidx[(i, j)], i))
    for i in range(n):
        acts.append(("decay_node", i))
        acts.append(("nucleate", i))
    return acts


CONSTRUCTIVE_KINDS = ("grow", "conduct", "renew")
DECAY_KINDS = ("decay_node", "decay_edge")


def is_constructive(action: Action) -> bool:
    return action[0] in CONSTRUCTIVE_KINDS


def is_decay(action: Action) -> bool:
    return action[0] in DECAY_KINDS


def action_name(action: Action, n: int = N) -> str:
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    kind = action[0]
    if kind in ("nucleate", "decay_node"):
        i = action[1]
        prefix = "nucleate" if kind == "nucleate" else "decay_node"
        return f"{prefix}_{i}"
    if kind in ("grow", "renew", "decay_edge"):
        i, j = pairs[action[1]]
        prefix = {"grow": "grow", "renew": "renew", "decay_edge": "decay_edge"}[kind]
        return f"{prefix}_{i}{j}"
    if kind == "conduct":
        edge_idx, target = action[1], action[2]
        i, j = pairs[edge_idx]
        source = j if target == i else i
        return f"conduct_{source}_to_{target}"
    raise ValueError(f"unknown action {action!r}")


def apply_action(
    state: State, action: Action, n: int = N, L: int = L
) -> Optional[State]:
    """Return successor state or ``None`` if the event is disabled."""
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    pidx = {p: k for k, p in enumerate(pairs)}
    m = len(pairs)
    kind = action[0]
    if kind == "nucleate":
        i = action[1]
        if state[i] != 0:
            return None
        out = list(state)
        out[i] = 1
        return tuple(out)
    if kind == "decay_node":
        i = action[1]
        if state[i] != 1:
            return None
        out = list(state)
        out[i] = 0
        return tuple(out)
    if kind == "decay_edge":
        k = action[1]
        if state[n + k] <= 0:
            return None
        out = list(state)
        out[n + k] -= 1
        return tuple(out)
    if kind == "grow":
        k = action[1]
        i, j = pairs[k]
        if state[n + k] != 0 or state[i] + state[j] != 1:
            return None
        out = list(state)
        out[n + k] = 1
        return tuple(out)
    if kind == "renew":
        k = action[1]
        i, j = pairs[k]
        if not (state[i] == 1 and state[j] == 1 and 0 < state[n + k] < L):
            return None
        out = list(state)
        out[n + k] = L
        return tuple(out)
    if kind == "conduct":
        k, target = action[1], action[2]
        i, j = pairs[k]
        source = j if target == i else i
        if not (state[source] == 1 and state[target] == 0 and state[n + k] > 0):
            return None
        out = list(state)
        out[target] = 1
        return tuple(out)
    raise ValueError(f"unknown action {action!r}")


# ---------------------------------------------------------------------------
# Symmetry / relabeling
# ---------------------------------------------------------------------------

def all_permutations(n: int = N) -> List[Tuple[int, ...]]:
    return [tuple(p) for p in itertools.permutations(range(n))]


def adjacent_transposition_generators(n: int = N) -> List[Tuple[int, ...]]:
    gens = []
    for k in range(n - 1):
        p = list(range(n))
        p[k], p[k + 1] = p[k + 1], p[k]
        gens.append(tuple(p))
    return gens


def relabel_state(state: State, perm: Sequence[int]) -> State:
    """``perm`` maps old site index -> new site index."""
    n = len(perm)
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    pidx = {p: k for k, p in enumerate(pairs)}
    out = [0] * (n + len(pairs))
    for i in range(n):
        out[perm[i]] = state[i]
    for k, (i, j) in enumerate(pairs):
        a, b = sorted((perm[i], perm[j]))
        out[n + pidx[(a, b)]] = state[n + k]
    return tuple(out)


def relabel_action(action: Action, perm: Sequence[int]) -> Action:
    n = len(perm)
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    pidx = {p: k for k, p in enumerate(pairs)}
    kind = action[0]
    if kind in ("nucleate", "decay_node"):
        return (kind, perm[action[1]])
    if kind in ("grow", "renew", "decay_edge"):
        i, j = pairs[action[1]]
        a, b = sorted((perm[i], perm[j]))
        return (kind, pidx[(a, b)])
    if kind == "conduct":
        i, j = pairs[action[1]]
        a, b = sorted((perm[i], perm[j]))
        return (kind, pidx[(a, b)], perm[action[2]])
    raise ValueError(f"unknown action {action!r}")


def state_summary(state: State, n: int = N) -> Dict[str, object]:
    return {
        "state": list(state),
        "active_nodes": list(active_nodes(state, n)),
        "active_mask": active_mask(state, n),
        "active_edges": [list(p) for p in active_edges(state, n)],
        "interior_edges": [list(p) for p in interior_edges(state, n)],
        "boundary_edges": [list(p) for p in boundary_edges(state, n)],
        "orphan_edges": [list(p) for p in orphan_edges(state, n)],
        "collective": collective(state, n),
        "closed_collective": closed_collective(state, n),
        "cycle_core": cycle_core(state, n),
    }


# ---------------------------------------------------------------------------
# Exact finite state-space helper
# ---------------------------------------------------------------------------

class StateSpace:
    """Finite state space with exact reverse graphs and BFS distances."""

    def __init__(self, n: int = N, L: int = L):
        self.n = n
        self.L = L
        self.pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
        self.pidx = {p: k for k, p in enumerate(self.pairs)}
        self.m = len(self.pairs)
        self.states = all_states(n, L)
        self.index = {s: i for i, s in enumerate(self.states)}
        self.actions = all_actions(n, L)
        self.constructive = [a for a in self.actions if is_constructive(a)]
        self.decay = [a for a in self.actions if is_decay(a)]
        self.non_nucleation = [a for a in self.actions if a[0] != "nucleate"]
        self.nucleation = [a for a in self.actions if a[0] == "nucleate"]
        self.rev_constructive = self._build_reverse(self.constructive)
        self.rev_all = self._build_reverse(self.non_nucleation)

    def apply(self, state: State, action: Action) -> Optional[State]:
        return apply_action(state, action, self.n, self.L)

    def _build_reverse(self, actions: Sequence[Action]) -> List[List[int]]:
        rev: List[List[int]] = [[] for _ in self.states]
        for si, s in enumerate(self.states):
            for a in actions:
                t = self.apply(s, a)
                if t is None:
                    continue
                ti = self.index[t]
                if ti != si:
                    rev[ti].append(si)
        return rev

    def reverse_bfs(
        self, goals: Iterable[State], actions: str = "constructive"
    ) -> List[Optional[int]]:
        rev = self.rev_constructive if actions == "constructive" else self.rev_all
        dist: List[Optional[int]] = [None] * len(self.states)
        q: deque[int] = deque()
        for g in goals:
            gi = self.index[g]
            if dist[gi] is None:
                dist[gi] = 0
                q.append(gi)
        while q:
            u = q.popleft()
            du = dist[u] + 1  # type: ignore[operator]
            for p in rev[u]:
                if dist[p] is None:
                    dist[p] = du
                    q.append(p)
        return dist

    def damage_successors(self, state: State) -> List[Tuple[Action, State]]:
        out = []
        for a in self.decay:
            t = self.apply(state, a)
            if t is not None:
                out.append((a, t))
        return out

    def reachable_from(
        self, start: State, actions: Sequence[Action]
    ) -> Dict[State, int]:
        dist = {start: 0}
        q: deque[State] = deque([start])
        while q:
            s = q.popleft()
            d = dist[s] + 1
            for a in actions:
                t = self.apply(s, a)
                if t is not None and t not in dist:
                    dist[t] = d
                    q.append(t)
        return dist

    def shortest_witness(
        self,
        start: State,
        goal_fn,
        actions: Sequence[Action],
        max_states: Optional[int] = 50000,
    ):
        """BFS returning ``(distance, action_names, final_state)`` or None."""
        if goal_fn(start):
            return (0, [], start)
        parent: Dict[State, Tuple[Optional[State], Optional[Action]]] = {
            start: (None, None)
        }
        q: deque[State] = deque([start])
        while q:
            u = q.popleft()
            for a in actions:
                t = self.apply(u, a)
                if t is None or t in parent:
                    continue
                parent[t] = (u, a)
                if goal_fn(t):
                    path: List[str] = []
                    cur = t
                    while parent[cur][0] is not None:
                        prev, act = parent[cur]
                        assert act is not None
                        path.append(action_name(act, self.n))
                        cur = prev
                    path.reverse()
                    return (len(path), path, t)
                if max_states is None or len(parent) <= max_states:
                    q.append(t)
        return (None, None, None)


# ---------------------------------------------------------------------------
# Ablation operations (external one-site-write interventions)
# ---------------------------------------------------------------------------

def ablate_edge(state: State, pair: Tuple[int, int], n: int = N) -> State:
    """Set the pair lifetime register to 0 (one-site write)."""
    k = PAIR_INDEX[pair_key(*pair)]
    out = list(state)
    out[n + k] = 0
    return tuple(out)


def decrement_edge(
    state: State, pair: Tuple[int, int], n: int = N
) -> State:
    """Decrement a positive pair lifetime by 1 (one-site write); 2->1 etc."""
    k = PAIR_INDEX[pair_key(*pair)]
    out = list(state)
    if out[n + k] <= 0:
        raise ValueError("edge already absent")
    out[n + k] -= 1
    return tuple(out)


def ablate_node(state: State, site: int) -> State:
    """Set site activity to 0 (one-site write)."""
    out = list(state)
    out[site] = 0
    return tuple(out)


def ablate_active_support(state: State, n: int = N) -> State:
    """Set all active sites to 0 (the whole role support removed)."""
    out = list(state)
    for i in range(n):
        if out[i] == 1:
            out[i] = 0
    return tuple(out)

