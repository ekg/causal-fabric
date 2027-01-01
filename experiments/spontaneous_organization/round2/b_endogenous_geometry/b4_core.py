#!/usr/bin/env python3
"""B4 rootless local-event geometry-maintenance prototype.

Model declaration
-----------------
Finite worlds on a supplied potential graph G=(V,E) (a declared topology
specialization: ring6, grid2x3, star6, complete6; n=4 calibration graphs ring4,
star4, complete4).  There is no global clock, metric, spatial embedding,
probabilistic law, primality, root site, or physical/quantum/gravity claim.

Sites ``i in V`` carry a binary activity bit ``a_i in {0,1}``.  Each potential
edge ``e={u,v} in E`` carries a pathway-lifetime register ``l_e in {0,1,2}``
(``L=2``).  A state is the tuple ``(a_0,...,a_{n-1}, l_{e_0},...,l_{e_{E-1}})``.

Events (each reads only declared local sites/registers and writes exactly one
site; all costs are the exact integer 1):

* ``seed_i``: enabled only on the empty event history from the all-zero initial
  state (first-distinction-only; all a_i=0 and all l_e=0). Writes a_i:=1.
  This is the homogeneous, rootless external first-distinction channel; all
  seed_i are one rule family under site relabeling.  After any event has
  occurred, every seed action is disabled forever: extinction back to all-zero
  is absorbing and there is no global reseeding after extinction.  Because the
  physical all-zero state cannot by itself distinguish initial empty history
  from post-extinction return, replay/BFS carry an explicit history phase
  (``initial_empty_history`` vs ``post_first_event``) and never infer
  initialization permission from physical state equality.  A replay resumed
  from any supplied state, including an extinct all-zero state, starts in
  ``post_first_event``; state-only evaluation defaults permission to false.
* ``form_e``: enabled when l_e=0 and exactly one endpoint of e is active.
  Writes l_e:=1 (a boundary pathway can only form at an active/inactive edge).
* ``renew_e``: enabled when 0<l_e<2 and both endpoints are active.
  Writes l_e:=2 (interior-pathway renewal).
* ``decay_edge_e``: enabled when l_e>0. Writes l_e:=l_e-1.
* ``decay_node_i``: enabled when a_i=1. Writes a_i:=0.
* ``conduct_e_to_v``: for e={u,v} and v the inactive endpoint with u active and
  l_e>0. Writes a_v:=1 (propagation along an active pathway).

Rootless/no-privileged-site declaration: no event kind, guard, or success
predicate names a root, index order, target shape, or preferred site.  The
initial state is all-zero and is fixed by every graph automorphism.  ``seed``
is the declared external first-distinction-only initialization channel: it is
available uniformly for every site on the empty history at the all-zero
initial state and never again, including after extinction; maintenance and
ablation use the endogenous constructive events ``form, renew, conduct``.
Star center/leaf are different automorphism orbits of the declared topology,
not a rule privilege.

Predicates (all site-relabeling / automorphism invariant):

* ``closed_collective``: at least two active sites; every active pathway has
  both endpoints active (no boundary or orphan pathways); the active sites are
  connected by active pathways.
* ``renewed_collective``: ``closed_collective`` and every active pathway has
  lifetime 2.

Metric layers (kept strictly distinct):

* declared potential graph ``G=(V,E)``: static opportunity edges; its hop
  metrics are structural and are not realized execution;
* realized active-pathway graph ``G_act(s) = {e in E : l_e(s) > 0}``: the
  diameter and unordered-pair distance sum of an architecture are abstract hop
  metrics of this register graph, NOT executable propagation costs;
* realized execution: ``enabled_conduct_actions(s)`` is the exact set of
  currently enabled ``conduct`` actions (active source, inactive target,
  ``l_e>0``), and operational causal accessibility is computed by exact BFS
  over executable conduct-only histories.  Every full-support state (all n
  sites active) has zero enabled conduct events because conduct requires an
  inactive target; no active-graph hop distance is reported as a conduct cost.

The prototype is exact for finite deterministic local-event semantics.  It is
not a stochastic process, asymptotic theorem, or physical geometry claim.
"""
from __future__ import annotations

from collections import Counter, deque
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, permutations
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

L = 2
State = Tuple[int, ...]
Action = Tuple

KINDS = ("seed", "form", "renew", "decay_edge", "decay_node", "conduct")
CONSTRUCTIVE = ("seed", "form", "renew", "conduct")
ENDOGENOUS_CONSTRUCTIVE = ("form", "renew", "conduct")
DAMAGE = ("decay_edge", "decay_node")

BUDGETS = (3, 4, 11, 16, 18, 20, 21, 36)


@dataclass(frozen=True)
class HistoryPhase:
    """Explicit history phase, independent of the physical state tuple.

    The all-zero state occurs both at the declared initial condition and after
    extinction.  First-distinction initialization permission is a property of
    the event history, not of the state: only ``INITIAL_HISTORY_PHASE`` (empty
    event history at the declared all-zero initial condition) permits ``seed``
    events.  After any event the phase is ``POST_FIRST_EVENT_PHASE`` forever,
    even if the physical state later returns to all-zero.
    """

    name: str
    first_distinction_available: bool

    def __post_init__(self) -> None:
        if self.name not in ("initial_empty_history", "post_first_event"):
            raise ValueError(f"unknown history phase {self.name!r}")
        if self.first_distinction_available != (
            self.name == "initial_empty_history"
        ):
            raise ValueError("inconsistent history phase permission")

    @property
    def initial_empty_history(self) -> bool:
        return self.name == "initial_empty_history"


INITIAL_HISTORY_PHASE = HistoryPhase(
    name="initial_empty_history", first_distinction_available=True
)
POST_FIRST_EVENT_PHASE = HistoryPhase(
    name="post_first_event", first_distinction_available=False
)


# ---------------------------------------------------------------------------
# Lexicographic edge-list topologies (declared finite specializations)
# ---------------------------------------------------------------------------

def _norm_edges(edges: Iterable[Tuple[int, int]]) -> Tuple[Tuple[int, int], ...]:
    out = set()
    for u, v in edges:
        if u == v:
            raise ValueError("self-loop")
        if u > v:
            u, v = v, u
        out.add((u, v))
    return tuple(sorted(out))


def ring_edges(n: int) -> Tuple[Tuple[int, int], ...]:
    return _norm_edges([(i, (i + 1) % n) for i in range(n)])


def grid2x3_edges() -> Tuple[Tuple[int, int], ...]:
    idx = lambda r, c: r * 3 + c
    edges: List[Tuple[int, int]] = []
    for r in range(2):
        for c in range(3):
            if c + 1 < 3:
                edges.append((idx(r, c), idx(r, c + 1)))
            if r + 1 < 2:
                edges.append((idx(r, c), idx(r + 1, c)))
    return _norm_edges(edges)


def star_edges(n: int) -> Tuple[Tuple[int, int], ...]:
    return _norm_edges([(0, i) for i in range(1, n)])


def complete_edges(n: int) -> Tuple[Tuple[int, int], ...]:
    return _norm_edges([(i, j) for i in range(n) for j in range(i + 1, n)])


@dataclass(frozen=True)
class Topology:
    name: str
    n: int
    edges: Tuple[Tuple[int, int], ...]

    @property
    def edge_index(self) -> Dict[Tuple[int, int], int]:
        return {e: k for k, e in enumerate(self.edges)}

    @property
    def state_len(self) -> int:
        return self.n + len(self.edges)

    def edge_of(self, u: int, v: int) -> int:
        if u > v:
            u, v = v, u
        return self.edge_index[(u, v)]

    def zero_state(self) -> State:
        return (0,) * self.state_len


TOPOGRAPHIES: Dict[str, Topology] = {
    "ring6": Topology("ring6", 6, ring_edges(6)),
    "grid2x3": Topology("grid2x3", 6, grid2x3_edges()),
    "star6": Topology("star6", 6, star_edges(6)),
    "complete6": Topology("complete6", 6, complete_edges(6)),
}
CALIBRATION_TOPOGRAPHIES: Dict[str, Topology] = {
    "ring4": Topology("ring4", 4, ring_edges(4)),
    "star4": Topology("star4", 4, star_edges(4)),
    "complete4": Topology("complete4", 4, complete_edges(4)),
}


# ---------------------------------------------------------------------------
# State constructors and basic observations
# ---------------------------------------------------------------------------

def sites(state: State, topo: Topology) -> Tuple[int, ...]:
    return tuple(state[: topo.n])


def lifetimes(state: State, topo: Topology) -> Tuple[int, ...]:
    return tuple(state[topo.n :])


def active_sites(state: State, topo: Topology) -> Tuple[int, ...]:
    return tuple(i for i in range(topo.n) if state[i] == 1)


def active_edges(state: State, topo: Topology) -> Tuple[int, ...]:
    return tuple(k for k in range(len(topo.edges)) if state[topo.n + k] > 0)


def edge_lifetime(state: State, topo: Topology, k: int) -> int:
    return state[topo.n + k]


def state_with_architecture(
    topo: Topology,
    active: Sequence[int],
    edge_lifetimes: Dict[int, int],
) -> State:
    """Build a state with active site set and edge lifetime assignments."""
    vals = [0] * topo.state_len
    for i in active:
        vals[i] = 1
    for k, life in edge_lifetimes.items():
        if life not in (0, 1, 2):
            raise ValueError("lifetime out of range")
        vals[topo.n + k] = int(life)
    return tuple(vals)


def architecture_state(
    topo: Topology,
    edge_indices: Sequence[int],
    all_active: bool = True,
    active_sites_explicit: Optional[Sequence[int]] = None,
    renewed: bool = True,
    mixed: Optional[Dict[int, int]] = None,
) -> State:
    """Convenience state whose active pathways are ``edge_indices``."""
    active = (
        list(range(topo.n))
        if all_active
        else list(active_sites_explicit or [])
    )
    if mixed is not None:
        life = dict(mixed)
    else:
        life = {k: (L if renewed else 1) for k in edge_indices}
    return state_with_architecture(topo, active, life)


# ---------------------------------------------------------------------------
# Local-event semantics: enabled actions, apply, locality, names
# ---------------------------------------------------------------------------

def enabled_actions(
    state: State,
    topo: Topology,
    allowed_kinds: Optional[Sequence[str]] = None,
    first_distinction_available: bool = False,
) -> List[Action]:
    """All locally enabled actions under the declared first-distinction rule.

    ``seed_i`` actions are the external first-distinction channel and are
    enabled only when ``first_distinction_available`` is explicitly true on
    the all-zero initial state.  The flag is an explicit history-phase
    declaration supplied by replay/BFS nodes; it is never inferred from state
    equality.  After any event the phase is false forever, so extinction back
    to all-zero cannot reseed.  State-only callers default to false.
    """
    kinds = set(KINDS if allowed_kinds is None else allowed_kinds)
    if any(state[i] not in (0, 1) for i in range(topo.n)):
        raise ValueError("invalid site value")
    for k in range(len(topo.edges)):
        if state[topo.n + k] not in (0, 1, 2):
            raise ValueError("invalid lifetime value")
    acts: List[Action] = []
    if "seed" in kinds and first_distinction_available:
        if tuple(state) != topo.zero_state():
            raise ValueError(
                "first_distinction_available=True requires the all-zero initial state"
            )
        for i in range(topo.n):
            acts.append(("seed", i))
    if "form" in kinds:
        for k, (u, v) in enumerate(topo.edges):
            if state[topo.n + k] == 0 and state[u] + state[v] == 1:
                acts.append(("form", k))
    if "renew" in kinds:
        for k, (u, v) in enumerate(topo.edges):
            if 0 < state[topo.n + k] < L and state[u] == 1 and state[v] == 1:
                acts.append(("renew", k))
    if "decay_edge" in kinds:
        for k in range(len(topo.edges)):
            if state[topo.n + k] > 0:
                acts.append(("decay_edge", k))
    if "decay_node" in kinds:
        for i in range(topo.n):
            if state[i] == 1:
                acts.append(("decay_node", i))
    if "conduct" in kinds:
        for k, (u, v) in enumerate(topo.edges):
            if state[topo.n + k] > 0:
                if state[u] == 1 and state[v] == 0:
                    acts.append(("conduct", k, v))
                if state[v] == 1 and state[u] == 0:
                    acts.append(("conduct", k, u))
    return sorted(acts)


def apply_action(
    state: State,
    action: Action,
    topo: Topology,
    first_distinction_available: bool = False,
) -> Optional[State]:
    """Apply one local event; return None if the event is not enabled."""
    if action not in enabled_actions(
        state, topo, first_distinction_available=first_distinction_available
    ):
        return None
    vals = list(state)
    kind = action[0]
    if kind == "seed":
        vals[action[1]] = 1
    elif kind == "form":
        vals[topo.n + action[1]] = 1
    elif kind == "renew":
        vals[topo.n + action[1]] = 2
    elif kind == "decay_edge":
        vals[topo.n + action[1]] -= 1
    elif kind == "decay_node":
        vals[action[1]] = 0
    elif kind == "conduct":
        vals[action[2]] = 1
    else:
        raise ValueError(f"unknown action {action!r}")
    return tuple(vals)


def action_name(action: Action, topo: Topology) -> str:
    kind = action[0]
    if kind in ("seed", "decay_node"):
        return f"{kind}_{action[1]}"
    if kind in ("form", "renew", "decay_edge"):
        u, v = topo.edges[action[1]]
        return f"{kind}_{u}{v}"
    if kind == "conduct":
        u, v = topo.edges[action[1]]
        target = action[2]
        src = v if target == u else u
        return f"conduct_{src}_to_{target}"
    raise ValueError(kind)


def parse_action_name(name: str, topo: Topology) -> Action:
    if name.startswith("seed_"):
        return ("seed", int(name[len("seed_"):]))
    if name.startswith("decay_node_"):
        return ("decay_node", int(name[len("decay_node_"):]))
    if name.startswith("decay_edge_"):
        rest = name[len("decay_edge_"):]
        if len(rest) != 2:
            raise ValueError(name)
        u, v = int(rest[0]), int(rest[1])
        return ("decay_edge", topo.edge_of(u, v))
    if name.startswith("form_"):
        rest = name[len("form_"):]
        if len(rest) != 2:
            raise ValueError(name)
        u, v = int(rest[0]), int(rest[1])
        return ("form", topo.edge_of(u, v))
    if name.startswith("renew_"):
        rest = name[len("renew_"):]
        if len(rest) != 2:
            raise ValueError(name)
        u, v = int(rest[0]), int(rest[1])
        return ("renew", topo.edge_of(u, v))
    if name.startswith("conduct_"):
        rest = name[len("conduct_"):]
        src_s, dst_s = rest.split("_to_")
        src, dst = int(src_s), int(dst_s)
        return ("conduct", topo.edge_of(src, dst), dst)
    raise ValueError(name)


def action_write_site(action: Action, topo: Topology) -> int:
    kind = action[0]
    if kind in ("seed", "decay_node"):
        return action[1]
    if kind in ("form", "renew", "decay_edge"):
        return topo.n + action[1]
    if kind == "conduct":
        return action[2]
    raise ValueError(kind)


def action_read_sites(action: Action, topo: Topology) -> Tuple[int, ...]:
    kind = action[0]
    if kind == "seed":
        # The first-distinction channel is conditioned on the declared
        # all-zero initial state (and empty-history phase) as a whole.
        return tuple(range(topo.state_len))
    if kind in ("form", "renew"):
        u, v = topo.edges[action[1]]
        return (topo.n + action[1], u, v)
    if kind == "decay_edge":
        return (topo.n + action[1],)
    if kind == "decay_node":
        return (action[1],)
    if kind == "conduct":
        u, v = topo.edges[action[1]]
        src = v if action[2] == u else u
        return (topo.n + action[1], src, action[2])
    raise ValueError(kind)


def action_kind_counts(actions: Sequence[Action]) -> Dict[str, int]:
    c = Counter(a[0] for a in actions)
    return {k: c.get(k, 0) for k in KINDS if c.get(k, 0)}


def replay_history(
    topo: Topology,
    actions: Sequence[Action],
    state: Optional[State] = None,
    phase: Optional[HistoryPhase] = None,
) -> Dict[str, object]:
    """Replay a finite local-event history with exact state/action accounting.

    History-phase rule (explicit, never inferred from physical state equality):

    * A fresh replay from the declared initial condition is ``state=None``;
      with no explicit ``phase`` it starts in ``INITIAL_HISTORY_PHASE`` (empty
      event history, all-zero state, first-distinction permission available).
    * A replay resumed from a supplied ``state`` starts in
      ``POST_FIRST_EVENT_PHASE`` by default.  A supplied state that happens to
      equal the all-zero tuple (e.g. extinction or seed-decay) does not restore
      initialization permission.
    * Passing ``INITIAL_HISTORY_PHASE`` together with a supplied ``state`` is
      rejected: a continuation cannot claim the empty initial history.
    * After any event the phase becomes ``POST_FIRST_EVENT_PHASE`` and never
      returns, even if the physical state later returns to all-zero.
    """
    if phase is None:
        start_phase = (
            INITIAL_HISTORY_PHASE if state is None else POST_FIRST_EVENT_PHASE
        )
    else:
        if not isinstance(phase, HistoryPhase):
            raise TypeError("phase must be a HistoryPhase")
        start_phase = phase
    if state is None:
        cur = topo.zero_state()
    else:
        cur = tuple(state)
        if start_phase.initial_empty_history:
            raise ValueError(
                "a supplied start state is a continuation and cannot restore "
                "the initial empty-history first-distinction phase"
            )
    if start_phase.first_distinction_available and cur != topo.zero_state():
        raise ValueError(
            "first_distinction_available=True requires the all-zero initial state"
        )
    phase_now = start_phase
    trace: List[State] = [cur]
    counts: Counter = Counter()
    for idx, a in enumerate(actions):
        nxt = apply_action(
            cur,
            a,
            topo,
            first_distinction_available=phase_now.first_distinction_available,
        )
        if nxt is None:
            raise ValueError(
                f"action {action_name(a, topo)!r} at step {idx} not enabled "
                f"in state {cur} (history_phase={phase_now.name}, "
                f"first_distinction_available="
                f"{phase_now.first_distinction_available})"
            )
        # one-site write check: at most the declared write site changed
        changed = [j for j in range(topo.state_len) if nxt[j] != cur[j]]
        w = action_write_site(a, topo)
        if any(j != w for j in changed):
            raise AssertionError("local event changed more than its write site")
        counts[a[0]] += 1
        cur = nxt
        phase_now = POST_FIRST_EVENT_PHASE
        trace.append(cur)
    return {
        "initial": trace[0],
        "final": cur,
        "trace": trace,
        "events": len(actions),
        "counts": {k: counts.get(k, 0) for k in KINDS},
        "total_accounted": sum(counts.values()),
        "history_phase_at_start": start_phase.name,
        "first_distinction_available_at_start": (
            start_phase.first_distinction_available
        ),
        "history_phase_at_end": phase_now.name,
        "first_distinction_available_at_end": (
            phase_now.first_distinction_available
        ),
    }


# ---------------------------------------------------------------------------
# Graph predicates and propagation measures
# ---------------------------------------------------------------------------

def induced_adjacency(topo: Topology, edge_indices: Sequence[int]) -> Dict[int, List[int]]:
    adj: Dict[int, List[int]] = {i: [] for i in range(topo.n)}
    for k in edge_indices:
        u, v = topo.edges[k]
        adj[u].append(v)
        adj[v].append(u)
    return adj


def is_connected_on(topo: Topology, vertices: Sequence[int], edge_indices: Sequence[int]) -> bool:
    verts = list(vertices)
    if not verts:
        return False
    vset = set(verts)
    adj = induced_adjacency(topo, edge_indices)
    seen = {verts[0]}
    stack = [verts[0]]
    while stack:
        u = stack.pop()
        for w in adj[u]:
            if w in vset and w not in seen:
                seen.add(w)
                stack.append(w)
    return len(seen) == len(verts)


def connected_spanning(topo: Topology, edge_indices: Sequence[int]) -> bool:
    return is_connected_on(topo, tuple(range(topo.n)), edge_indices)


def closed_collective(state: State, topo: Topology) -> bool:
    A = active_sites(state, topo)
    if len(A) < 2:
        return False
    es = active_edges(state, topo)
    for k in es:
        u, v = topo.edges[k]
        if state[u] != 1 or state[v] != 1:
            return False
    return is_connected_on(topo, A, es)


def renewed_collective(state: State, topo: Topology) -> bool:
    if not closed_collective(state, topo):
        return False
    return all(state[topo.n + k] in (0, L) for k in range(len(topo.edges)))


def predicate_profile(state: State, topo: Topology) -> Dict[str, object]:
    return {
        "closed_collective": closed_collective(state, topo),
        "renewed_collective": renewed_collective(state, topo),
        "active_sites": list(active_sites(state, topo)),
        "active_edges": [list(topo.edges[k]) for k in active_edges(state, topo)],
        "all_sites_active": len(active_sites(state, topo)) == topo.n,
    }


def enabled_conduct_actions(state: State, topo: Topology) -> List[Action]:
    """Exact list of conduct actions currently enabled in ``state``.

    Conduct requires an active source endpoint, an inactive target endpoint and
    a positive pathway lifetime.  In particular, any state with all sites
    active has zero enabled conduct actions, even when the active-pathway graph
    is richly connected.
    """
    return [a for a in enabled_actions(state, topo) if a[0] == "conduct"]


def potential_graph_distance(
    topo: Topology, src: int, dst: int
) -> Optional[int]:
    """Hop distance in the declared potential graph (structural opportunity)."""
    if src == dst:
        return 0
    adj = {i: [] for i in range(topo.n)}
    for u, v in topo.edges:
        adj[u].append(v)
        adj[v].append(u)
    dist = {src: 0}
    q = deque([src])
    while q:
        u = q.popleft()
        for w in adj[u]:
            if w not in dist:
                dist[w] = dist[u] + 1
                q.append(w)
    return dist.get(dst)


def active_pathway_graph_distance(
    state: State, topo: Topology, src: int, dst: int
) -> Optional[int]:
    """Abstract hop distance in the realized active-pathway register graph.

    This is a graph metric on ``{e : l_e > 0}``.  It ignores site activity and
    conduct guards, so it is NOT an executable propagation cost; use
    :func:`operational_accessibility` for executable conduct histories.
    """
    if src == dst:
        return 0
    adj = induced_adjacency(topo, active_edges(state, topo))
    dist = {src: 0}
    q = deque([src])
    while q:
        u = q.popleft()
        for w in adj[u]:
            if w not in dist:
                dist[w] = dist[u] + 1
                q.append(w)
    return dist.get(dst)


def _state_with_active_set(
    base_state: State, topo: Topology, active_set: frozenset
) -> State:
    vals = list(base_state)
    for i in range(topo.n):
        vals[i] = 1 if i in active_set else 0
    return tuple(vals)


def _active_causal_closure(
    base_state: State, topo: Topology, src: int, active_set: frozenset
) -> frozenset:
    """Active sites reachable from ``src`` through active vertices/edges.

    Traversal uses only realized active pathways (``l_e > 0``) and only
    currently active intermediate sites; inactive intermediate sites require
    an executable conduct event before they can carry the closure further.
    """
    if src not in active_set:
        return frozenset()
    adj = induced_adjacency(topo, active_edges(base_state, topo))
    seen = {src}
    stack = [src]
    while stack:
        u = stack.pop()
        for w in adj[u]:
            if w in active_set and w not in seen:
                seen.add(w)
                stack.append(w)
    return frozenset(seen)


def operational_accessibility(
    state: State, topo: Topology, src: int, dst: int
) -> Dict[str, object]:
    """Exact executable conduct-only accessibility from active ``src`` to ``dst``.

    Computes, by exact BFS over conduct-only executable histories, the minimum
    number of enabled ``conduct`` events needed to bring ``dst`` into the
    causal closure of ``src`` (closure through active pathways and currently
    active intermediate sites).  Reported fields separate layers:

    * ``enabled_conduct_event_count_at_state`` / ``enabled_conduct_actions_at_state``:
      exact conduct events enabled in the starting state (honest zero where
      none are enabled, e.g. full-support states);
    * ``minimum_conduct_events``: ``0`` if ``dst`` is already in the initial
      causal closure (no propagation event required), a positive integer with
      an executable ``witness_actions`` history, or ``None`` if no executable
      conduct-only history reaches ``dst``;
    * ``active_pathway_graph_hop_distance`` and ``potential_graph_hop_distance``:
      abstract hop metrics reported for contrast, never equated with the
      executable conduct cost.
    """
    enabled_start = enabled_conduct_actions(state, topo)
    out: Dict[str, object] = {
        "src": src,
        "dst": dst,
        "src_active": state[src] == 1,
        "dst_already_active": state[dst] == 1,
        "enabled_conduct_event_count_at_state": len(enabled_start),
        "enabled_conduct_actions_at_state": [
            action_name(a, topo) for a in enabled_start
        ],
        "potential_graph_hop_distance": potential_graph_distance(topo, src, dst),
        "active_pathway_graph_hop_distance": active_pathway_graph_distance(
            state, topo, src, dst
        ),
        "metric_scope": (
            "operational = exact BFS over executable conduct-only histories; "
            "active pathway graph hop is an abstract register-graph metric"
        ),
    }
    if state[src] != 1:
        out.update(
            {
                "minimum_conduct_events": None,
                "requires_conduct_event": None,
                "witness_actions": [],
                "initial_causal_closure": [],
                "reason": "source_inactive",
            }
        )
        return out

    active0 = frozenset(active_sites(state, topo))
    closure0 = _active_causal_closure(state, topo, src, active0)
    if dst in closure0:
        out.update(
            {
                "minimum_conduct_events": 0,
                "requires_conduct_event": False,
                "witness_actions": [],
                "initial_causal_closure": sorted(closure0),
                "final_causal_closure": sorted(closure0),
                "reason": "dest_in_initial_causal_closure_no_conduct_required",
            }
        )
        return out

    seen = {active0}
    queue = deque([(active0, [])])
    while queue:
        aset, witness = queue.popleft()
        base = _state_with_active_set(state, topo, aset)
        closure = _active_causal_closure(base, topo, src, aset)
        for k, (u, v) in enumerate(topo.edges):
            if state[topo.n + k] == 0:
                continue
            if u in closure and v not in aset:
                target = v
            elif v in closure and u not in aset:
                target = u
            else:
                continue
            action = ("conduct", k, target)
            if action not in enabled_actions(base, topo):
                raise AssertionError("constructed conduct action is not enabled")
            naset = aset | {target}
            if naset in seen:
                continue
            seen.add(naset)
            nwitness = witness + [action]
            nbase = _state_with_active_set(state, topo, naset)
            nclosure = _active_causal_closure(nbase, topo, src, naset)
            if dst in nclosure:
                # certify the witness by sequential replay from the original state
                cur = tuple(state)
                for wa in nwitness:
                    nxt = apply_action(cur, wa, topo)
                    if nxt is None:
                        raise AssertionError("operational witness replay disabled")
                    cur = nxt
                if cur[dst] != 1:
                    raise AssertionError("operational witness did not activate dst")
                out.update(
                    {
                        "minimum_conduct_events": len(nwitness),
                        "requires_conduct_event": True,
                        "witness_actions": [
                            action_name(a, topo) for a in nwitness
                        ],
                        "initial_causal_closure": sorted(closure0),
                        "final_causal_closure": sorted(nclosure),
                        "reason": "executable_conduct_sequence",
                    }
                )
                return out
            queue.append((naset, nwitness))

    out.update(
        {
            "minimum_conduct_events": None,
            "requires_conduct_event": None,
            "witness_actions": [],
            "initial_causal_closure": sorted(closure0),
            "reason": "no_executable_conduct_history_reaches_destination",
        }
    )
    return out


def active_pathway_metrics(
    topo: Topology, edge_indices: Sequence[int], vertices: Optional[Sequence[int]] = None
) -> Dict[str, object]:
    """Exact diameter and pair distance sum of an active-pathway register graph.

    These are abstract hop metrics of ``{e : l_e>0}`` (architecture structure);
    they are not executable conduct costs.  Full-support states have zero
    enabled conduct events regardless of these graph values.
    """
    verts = list(range(topo.n)) if vertices is None else list(vertices)
    adj = induced_adjacency(topo, edge_indices)
    if len(verts) == 0:
        return {
            "diameter": 0,
            "pair_distance_sum": 0,
            "pair_count": 0,
            "metric_layer": "realized_active_pathway_graph_hop_metric",
        }
    total = 0
    diameter = 0
    for s in verts:
        dist = {s: 0}
        q = deque([s])
        while q:
            u = q.popleft()
            for w in adj[u]:
                if w in set(verts) and w not in dist:
                    dist[w] = dist[u] + 1
                    q.append(w)
        if len(dist) != len(verts):
            return {
                "diameter": None,
                "pair_distance_sum": None,
                "pair_count": 0,
                "metric_layer": "realized_active_pathway_graph_hop_metric",
            }
        for t in verts:
            if s < t:
                total += dist[t]
                diameter = max(diameter, dist[t])
    return {
        "diameter": diameter,
        "pair_distance_sum": total,
        "pair_count": len(verts) * (len(verts) - 1) // 2,
        "metric_layer": "realized_active_pathway_graph_hop_metric",
    }


def bridges_in(topo: Topology, edge_indices: Sequence[int]) -> List[int]:
    """Edge indices whose removal disconnects the spanning graph."""
    es = list(edge_indices)
    if not connected_spanning(topo, es):
        raise ValueError("bridge count requires a connected spanning graph")
    out = []
    for k in es:
        rest = [x for x in es if x != k]
        if not connected_spanning(topo, rest):
            out.append(k)
    return out


# ---------------------------------------------------------------------------
# Rootlessness: automorphism group, state/action mapping, equivariance
# ---------------------------------------------------------------------------

def automorphisms(topo: Topology) -> Tuple[Tuple[int, ...], ...]:
    """All graph automorphisms of the declared topology, as image tuples."""
    eset = set(topo.edges)
    out = []
    for p in permutations(range(topo.n)):
        ok = True
        for u, v in topo.edges:
            a, b = p[u], p[v]
            if a > b:
                a, b = b, a
            if (a, b) not in eset:
                ok = False
                break
        if ok:
            out.append(tuple(p))
    return tuple(out)


def vertex_orbits(topo: Topology, auts: Optional[Sequence[Sequence[int]]] = None) -> List[List[int]]:
    auts = automorphisms(topo) if auts is None else auts
    remaining = set(range(topo.n))
    orbits: List[List[int]] = []
    while remaining:
        v = min(remaining)
        orb = sorted({p[v] for p in auts})
        orbits.append(orb)
        remaining -= set(orb)
    return orbits


def permute_state(state: State, topo: Topology, perm: Sequence[int]) -> State:
    """Relabel sites by image perm[i]; edge registers follow their endpoints."""
    vals = [0] * topo.state_len
    for i in range(topo.n):
        vals[perm[i]] = state[i]
    eidx = topo.edge_index
    for k, (u, v) in enumerate(topo.edges):
        a, b = perm[u], perm[v]
        if a > b:
            a, b = b, a
        vals[topo.n + eidx[(a, b)]] = state[topo.n + k]
    return tuple(vals)


def map_action(action: Action, topo: Topology, perm: Sequence[int]) -> Action:
    kind = action[0]
    if kind in ("seed", "decay_node"):
        return (kind, perm[action[1]])
    if kind in ("form", "renew", "decay_edge"):
        u, v = topo.edges[action[1]]
        a, b = perm[u], perm[v]
        if a > b:
            a, b = b, a
        return (kind, topo.edge_index[(a, b)])
    if kind == "conduct":
        u, v = topo.edges[action[1]]
        target = action[2]
        src = v if target == u else u
        return ("conduct", topo.edge_index[tuple(sorted((perm[u], perm[v])))], perm[action[2]])
    raise ValueError(kind)


def equivariance_checks(
    topo: Topology,
    sample_states: Sequence[State],
    auts: Optional[Sequence[Sequence[int]]] = None,
    sample_phases: Optional[Sequence[HistoryPhase]] = None,
) -> Dict[str, int]:
    """Exact structural closure and sampled transition equivariance checks.

    Every action image under every automorphism must be a valid action; for
    each sampled state and every enabled action, applying the mapped action to
    the mapped state must equal the mapped result.  ``sample_phases`` supplies
    the explicit history phase for each sample; if omitted, every sample is
    evaluated in ``POST_FIRST_EVENT_PHASE`` (no physical state, including
    all-zero, is assumed to carry first-distinction permission).
    """
    auts = automorphisms(topo) if auts is None else auts
    if sample_phases is None:
        sample_phases = [POST_FIRST_EVENT_PHASE] * len(sample_states)
    if len(sample_phases) != len(sample_states):
        raise ValueError("sample_phases must align with sample_states")
    all_actions = set()
    # collect one action per legal site/edge/direction independent of state
    for i in range(topo.n):
        all_actions.add(("seed", i))
        all_actions.add(("decay_node", i))
    for k, (u, v) in enumerate(topo.edges):
        all_actions.add(("form", k))
        all_actions.add(("renew", k))
        all_actions.add(("decay_edge", k))
        all_actions.add(("conduct", k, u))
        all_actions.add(("conduct", k, v))
    closure_checks = 0
    transition_checks = 0
    for p in auts:
        for a in all_actions:
            ma = map_action(a, topo, p)
            if ma not in all_actions:
                raise AssertionError(f"mapped action {ma!r} not in action schema")
            closure_checks += 1
        for s, phase in zip(sample_states, sample_phases):
            ps = permute_state(s, topo, p)
            first_phase = phase.first_distinction_available
            for a in enabled_actions(
                s, topo, first_distinction_available=first_phase
            ):
                ma = map_action(a, topo, p)
                if ma not in enabled_actions(
                    ps, topo, first_distinction_available=first_phase
                ):
                    raise AssertionError(
                        f"mapped action {ma!r} not enabled on mapped state"
                    )
                lhs = apply_action(
                    ps, ma, topo, first_distinction_available=first_phase
                )
                rhs = permute_state(
                    apply_action(s, a, topo, first_distinction_available=first_phase),
                    topo,
                    p,
                )
                if lhs != rhs:
                    raise AssertionError("transition equivariance failed")
                transition_checks += 1
    return {
        "automorphisms": len(auts),
        "schema_closure_checks": closure_checks,
        "transition_equivariance_checks": transition_checks,
    }


def predicate_invariance_check(
    topo: Topology, states: Sequence[State], auts: Optional[Sequence[Sequence[int]]] = None
) -> int:
    auts = automorphisms(topo) if auts is None else auts
    checks = 0
    for s in states:
        c = closed_collective(s, topo)
        r = renewed_collective(s, topo)
        for p in auts:
            ps = permute_state(s, topo, p)
            if closed_collective(ps, topo) != c or renewed_collective(ps, topo) != r:
                raise AssertionError("predicate not automorphism-invariant")
            checks += 2
    return checks


# ---------------------------------------------------------------------------
# Topology invariants
# ---------------------------------------------------------------------------

def topology_invariants(topo: Topology) -> Dict[str, object]:
    all_e = tuple(range(len(topo.edges)))
    metrics = active_pathway_metrics(topo, all_e)
    auts = automorphisms(topo)
    deg = {i: 0 for i in range(topo.n)}
    for u, v in topo.edges:
        deg[u] += 1
        deg[v] += 1
    orbits = vertex_orbits(topo, auts)
    return {
        "name": topo.name,
        "n": topo.n,
        "edges": [list(e) for e in topo.edges],
        "potential_edge_count": len(topo.edges),
        "degree_sequence": sorted(deg.values(), reverse=True),
        "potential_diameter": metrics["diameter"],
        "potential_pair_distance_sum": metrics["pair_distance_sum"],
        "potential_pair_count": metrics["pair_count"],
        "potential_metric_layer": (
            "declared_potential_graph_hop_metric_not_realized_execution"
        ),
        "potential_bridges": len(bridges_in(topo, all_e)),
        "automorphism_count": len(auts),
        "vertex_orbits": orbits,
        "vertex_orbit_sizes": [len(o) for o in orbits],
        "full_potential_closed_cost": topo.n + len(topo.edges),
        "full_potential_renewed_cost": topo.n + 2 * len(topo.edges),
        "state_space_size_full_labeled": (2 ** topo.n) * (3 ** len(topo.edges)),
    }


# ---------------------------------------------------------------------------
# Exact architecture enumeration and budget comparison
# ---------------------------------------------------------------------------

class ArchitectureCache:
    """All connected spanning edge subsets with exact metrics, per topology."""

    def __init__(self, topo: Topology):
        self.topo = topo
        self.records: List[Dict[str, object]] = []
        E = len(topo.edges)
        for k in range(topo.n - 1, E + 1):
            for es in combinations(range(E), k):
                if not connected_spanning(topo, es):
                    continue
                metrics = active_pathway_metrics(topo, es)
                br = bridges_in(topo, es)
                self.records.append(
                    {
                        "edges": tuple(es),
                        "edge_count": k,
                        "diameter": metrics["diameter"],
                        "pair_distance_sum": metrics["pair_distance_sum"],
                        "pair_count": metrics["pair_count"],
                        "bridges": tuple(br),
                        "bridge_count": len(br),
                    }
                )
        self.by_budget_cache: Dict[Tuple[int, str], Dict[str, object]] = {}

    def report(self, budget: int, mode: str) -> Dict[str, object]:
        key = (budget, mode)
        if key in self.by_budget_cache:
            return self.by_budget_cache[key]
        n = self.topo.n
        if mode == "closed":
            max_edges = budget - n
        elif mode == "renewed":
            max_edges = (budget - n) // 2
        else:
            raise ValueError(mode)
        sel = [r for r in self.records if r["edge_count"] <= max_edges]
        if not sel:
            out = {
                "budget": budget,
                "mode": mode,
                "max_edges_allowed": max_edges,
                "architecture_count": 0,
                "reachable_full_support": False,
            }
            self.by_budget_cache[key] = out
            return out
        counts = Counter(r["edge_count"] for r in sel)
        diam_hist = Counter(r["diameter"] for r in sel)
        total_edges = sum(r["edge_count"] for r in sel)
        total_bridges = sum(r["bridge_count"] for r in sel)
        bridge_free = sum(1 for r in sel if r["bridge_count"] == 0)
        diam_le2 = sum(1 for r in sel if r["diameter"] <= 2)
        diam_le3 = sum(1 for r in sel if r["diameter"] <= 3)
        min_pair = min(r["pair_distance_sum"] for r in sel)
        max_pair = max(r["pair_distance_sum"] for r in sel)
        full_pot = len(self.topo.edges)
        out = {
            "budget": budget,
            "mode": mode,
            "max_edges_allowed": max_edges,
            "reachable_full_support": True,
            "architecture_count": len(sel),
            "edge_count_histogram": {str(k): counts[k] for k in sorted(counts)},
            "min_edges": min(counts),
            "max_edges": max(counts),
            "min_diameter": min(r["diameter"] for r in sel),
            "max_diameter": max(r["diameter"] for r in sel),
            "diameter_histogram": {str(k): diam_hist[k] for k in sorted(diam_hist)},
            "diameter_le_2_count": diam_le2,
            "diameter_le_3_count": diam_le3,
            "min_pair_distance_sum": min_pair,
            "max_pair_distance_sum": max_pair,
            "pair_count_per_architecture": sel[0]["pair_count"],
            "min_mean_pair_distance_fraction": str(
                Fraction(min_pair, sel[0]["pair_count"])
            ),
            "bridge_free_architecture_count": bridge_free,
            "total_active_edges_over_architectures": total_edges,
            "total_bridge_cases": total_bridges,
            "total_nonbridge_cases": total_edges - total_bridges,
            "full_potential_architecture_included": any(
                r["edge_count"] == full_pot for r in sel
            ),
            "full_potential_edge_count": full_pot,
            "diameter_metric_layer": (
                "realized_active_pathway_graph_hop_metric_not_executable_cost"
            ),
            "full_support_enabled_conduct_event_count": 0,
        }
        self.by_budget_cache[key] = out
        return out

    def architectures_at_budget(
        self, budget: int, mode: str, predicate=None
    ) -> List[Dict[str, object]]:
        n = self.topo.n
        max_edges = budget - n if mode == "closed" else (budget - n) // 2
        sel = [r for r in self.records if r["edge_count"] <= max_edges]
        if predicate is not None:
            sel = [r for r in sel if predicate(r)]
        return sel


# ---------------------------------------------------------------------------
# Exact construction histories and cost accounting
# ---------------------------------------------------------------------------

def build_architecture_history(
    topo: Topology,
    edge_indices: Sequence[int],
    seed: int = 0,
    renew: bool = True,
) -> Tuple[List[Action], Dict[str, object]]:
    """Construct exact local-event history for a connected spanning edge set.

    Order vertices by BFS on ``edge_indices`` from ``seed``.  Before activating
    each new vertex, form every edge from it to the already active set; then
    conduct along its parent edge.  This realizes any connected spanning
    architecture at exact cost ``n + |F|`` (closed) or ``n + 2|F|`` (renewed).
    """
    es = list(edge_indices)
    if not connected_spanning(topo, es):
        raise ValueError("architecture must be connected spanning")
    e_to_adj: Dict[int, List[Tuple[int, int]]] = {i: [] for i in range(topo.n)}
    eset = set(es)
    for k in es:
        u, v = topo.edges[k]
        e_to_adj[u].append((v, k))
        e_to_adj[v].append((u, k))
    for i in e_to_adj:
        e_to_adj[i].sort()

    parent: Dict[int, Tuple[int, int]] = {}
    order: List[int] = []
    seen = {seed}
    q = deque([seed])
    while q:
        u = q.popleft()
        for v, k in e_to_adj[u]:
            if v not in seen:
                seen.add(v)
                parent[v] = (u, k)
                order.append(v)
                q.append(v)
    if len(seen) != topo.n:
        raise AssertionError("BFS did not span")

    actions: List[Action] = [("seed", seed)]
    cur_active = {seed}
    formed = set()
    for v in order:
        # Form every F-edge from v to the already active set before v activates.
        for u, k in sorted(e_to_adj[v]):
            if u in cur_active and k not in formed:
                actions.append(("form", k))
                formed.add(k)
        parent_u, parent_k = parent[v]
        actions.append(("conduct", parent_k, v))
        cur_active.add(v)
    if formed != eset:
        raise AssertionError("not all F edges formed")
    growth_actions = list(actions)
    growth_cost = len(growth_actions)
    if renew:
        for k in es:
            actions.append(("renew", k))
    full_cost = len(actions)
    return actions, {
        "seed": seed,
        "edge_count": len(es),
        "growth_events": growth_cost,
        "full_events": full_cost,
        "renewed_events": full_cost - growth_cost,
        "actions": [action_name(a, topo) for a in actions],
    }


def full_potential_history(topo: Topology, seed: int = 0) -> Tuple[List[Action], Dict[str, object]]:
    return build_architecture_history(
        topo, tuple(range(len(topo.edges))), seed=seed, renew=True
    )


# ---------------------------------------------------------------------------
# Exact BFS calibration on n=4 constructive worlds
# ---------------------------------------------------------------------------

def bfs_constructive_calibration(topo: Topology) -> Dict[str, object]:
    """Exhaustive constructive BFS from all-zero on a small calibration graph.

    Verifies exact minimum distances and the formula
    ``distance = |A| + |F| + |{e in F : l_e=2}|`` on every reachable clean
    closed-collective state.
    """
    start = topo.zero_state()
    node_dist: Dict[Tuple[State, HistoryPhase], int] = {
        (start, INITIAL_HISTORY_PHASE): 0
    }
    dist: Dict[State, int] = {start: 0}
    q = deque([(start, INITIAL_HISTORY_PHASE)])
    while q:
        s, phase = q.popleft()
        d = node_dist[(s, phase)]
        first_phase = phase.first_distinction_available
        for a in enabled_actions(
            s, topo, CONSTRUCTIVE, first_distinction_available=first_phase
        ):
            ns = apply_action(
                s, a, topo, first_distinction_available=first_phase
            )
            assert ns is not None
            node = (ns, POST_FIRST_EVENT_PHASE)
            if node not in node_dist:
                node_dist[node] = d + 1
                q.append(node)
                if ns not in dist or d + 1 < dist[ns]:
                    dist[ns] = d + 1
    closed_d = [d for s, d in dist.items() if closed_collective(s, topo)]
    renewed_d = [d for s, d in dist.items() if renewed_collective(s, topo)]
    full_closed = [
        d for s, d in dist.items()
        if closed_collective(s, topo) and len(active_sites(s, topo)) == topo.n
    ]
    full_renewed = [
        d for s, d in dist.items()
        if renewed_collective(s, topo) and len(active_sites(s, topo)) == topo.n
    ]
    mismatches = []
    clean_checks = 0
    for s, d in dist.items():
        if not closed_collective(s, topo):
            continue
        F = active_edges(s, topo)
        R = sum(1 for k in F if s[topo.n + k] == 2)
        formula = len(active_sites(s, topo)) + len(F) + R
        clean_checks += 1
        if d != formula:
            mismatches.append(
                {"state": list(s), "bfs_distance": d, "formula": formula}
            )
    all_edges = tuple(range(len(topo.edges)))
    sup_closed = topo.n + len(topo.edges)
    sup_renewed = topo.n + 2 * len(topo.edges)
    return {
        "topology": topo.name,
        "n": topo.n,
        "edge_count": len(topo.edges),
        "state_space_size_full_labeled": (2 ** topo.n) * (3 ** len(topo.edges)),
        "reachable_constructive_states": len(dist),
        "min_closed_collective_events": min(closed_d),
        "min_renewed_collective_events": min(renewed_d),
        "min_full_support_closed_events": min(full_closed),
        "min_full_support_renewed_events": min(full_renewed),
        "min_full_potential_closed_events": sup_closed,
        "min_full_potential_renewed_events": sup_renewed,
        "formula_clean_state_checks": clean_checks,
        "formula_mismatch_count": len(mismatches),
        "formula_mismatches": mismatches[:10],
        "formula": "constructive_distance = |A| + |F| + #{e in F: lifetime(e)=2}",
        "alphabet_scope": (
            "CONSTRUCTIVE subset only (seed, form, renew, conduct); "
            "NOT the full KINDS control alphabet"
        ),
        "full_event_alphabet": list(KINDS),
    }


# ---------------------------------------------------------------------------
# Controlled witnesses: propagation, prevention, removal, renewal
# ---------------------------------------------------------------------------

def propagation_toggle_witness(topo: Topology) -> Dict[str, object]:
    """Matched one-pathway toggling with executable conduct accessibility.

    Scenario 1: one active endpoint ``u`` and one inactive target ``v``.  An
    active pathway (``l_e>0``) enables the exact conduct action ``u->v`` and
    yields minimum conduct count 1 with an executable witness; ``l_e=0`` gives
    zero enabled conducts and operational distance ``None`` (the potential
    graph hop remains 1 throughout).

    Scenario 2: both endpoints active.  Every such state has ZERO enabled
    conduct actions; operational accessibility to the already-active target is
    0 (already in the active causal closure) when the pathway is active and
    ``None`` when it is absent.  To exhibit a positive executable propagation
    difference, an explicit one-event ``decay_node`` deactivates the target
    under the same full alphabet: the renewed/intact pathway then enables one
    conduct witness, while the zero-lifetime pathway enables none.
    """
    e = 0
    u, v = topo.edges[e]
    conduct_action = ("conduct", e, v)
    on_state = state_with_architecture(topo, [u], {e: 1})
    off_state = state_with_architecture(topo, [u], {})
    on_acc = operational_accessibility(on_state, topo, u, v)
    off_acc = operational_accessibility(off_state, topo, u, v)
    after_decay = apply_action(on_state, ("decay_edge", e), topo)
    assert after_decay is not None
    decay_acc = operational_accessibility(after_decay, topo, u, v)

    # Both endpoints active: zero enabled conduct events; renewal controls the
    # pathway's lifetime survival (2 decrements vs 1) under the full alphabet.
    pair_intact = state_with_architecture(topo, [u, v], {e: 1})
    pair_renewed = apply_action(pair_intact, ("renew", e), topo)
    assert pair_renewed is not None
    pair_after_one_decay_renewed = apply_action(pair_renewed, ("decay_edge", e), topo)
    pair_after_one_decay_unrenewed = apply_action(pair_intact, ("decay_edge", e), topo)
    assert pair_after_one_decay_renewed is not None
    assert pair_after_one_decay_unrenewed is not None
    pair_intact_acc = operational_accessibility(pair_intact, topo, u, v)
    pair_renewed_acc = operational_accessibility(pair_renewed, topo, u, v)
    pair_after_one_decay_renewed_acc = operational_accessibility(
        pair_after_one_decay_renewed, topo, u, v
    )
    pair_after_one_decay_unrenewed_acc = operational_accessibility(
        pair_after_one_decay_unrenewed, topo, u, v
    )

    # Matched executable-propagation continuation: deactivate target v first
    # (same single full-alphabet event), then inspect enabled conducts.
    pair_intact_target_deactivated = apply_action(pair_intact, ("decay_node", v), topo)
    pair_renewed_target_deactivated = apply_action(pair_renewed, ("decay_node", v), topo)
    unrenewed_target_deactivated = apply_action(
        pair_after_one_decay_unrenewed, ("decay_node", v), topo
    )
    assert pair_intact_target_deactivated is not None
    assert pair_renewed_target_deactivated is not None
    assert unrenewed_target_deactivated is not None
    intact_deact_acc = operational_accessibility(
        pair_intact_target_deactivated, topo, u, v
    )
    renewed_deact_acc = operational_accessibility(
        pair_renewed_target_deactivated, topo, u, v
    )
    unrenewed_deact_acc = operational_accessibility(
        unrenewed_target_deactivated, topo, u, v
    )

    def direction_ok(k: int, src: int, dst: int) -> bool:
        s_on = state_with_architecture(topo, [src], {k: 1})
        s_off = state_with_architecture(topo, [src], {})
        a_on = operational_accessibility(s_on, topo, src, dst)
        a_off = operational_accessibility(s_off, topo, src, dst)
        return (
            a_on["enabled_conduct_event_count_at_state"] == 1
            and a_on["minimum_conduct_events"] == 1
            and a_on["witness_actions"]
            == [action_name(("conduct", k, dst), topo)]
            and a_on["active_pathway_graph_hop_distance"] == 1
            and a_off["enabled_conduct_event_count_at_state"] == 0
            and a_off["minimum_conduct_events"] is None
            and a_off["active_pathway_graph_hop_distance"] is None
            and a_on["potential_graph_hop_distance"] == 1
            and a_off["potential_graph_hop_distance"] == 1
        )

    return {
        "topology": topo.name,
        "witness_edge": list(topo.edges[e]),
        "state_with_pathway": list(on_state),
        "state_without_pathway": list(off_state),
        "conduct_action": action_name(conduct_action, topo),
        "conduct_enabled_with_pathway": conduct_action in enabled_actions(on_state, topo),
        "conduct_enabled_without_pathway": conduct_action in enabled_actions(off_state, topo),
        "accessibility_with_pathway": on_acc,
        "accessibility_without_pathway": off_acc,
        "decay_event": action_name(("decay_edge", e), topo),
        "after_decay_state": list(after_decay),
        "conduct_enabled_after_decay": conduct_action in enabled_actions(after_decay, topo),
        "accessibility_after_decay": decay_acc,
        "renew_action": action_name(("renew", e), topo),
        "pair_lifetime1_can_renew": ("renew", e) in enabled_actions(pair_intact, topo),
        "pair_lifetime1_state": list(pair_intact),
        "pair_lifetime1_renewed_state": list(pair_renewed),
        "renewed_pair_after_one_decay": list(pair_after_one_decay_renewed),
        "unrenewed_pair_after_one_decay": list(pair_after_one_decay_unrenewed),
        "unrenewed_pair_after_one_decay_closed": closed_collective(
            pair_after_one_decay_unrenewed, topo
        ),
        "renewed_pair_after_one_decay_closed": closed_collective(
            pair_after_one_decay_renewed, topo
        ),
        "pair_lifetime1_accessibility": pair_intact_acc,
        "pair_renewed_lifetime2_accessibility": pair_renewed_acc,
        "renewed_pair_after_one_decay_accessibility": pair_after_one_decay_renewed_acc,
        "unrenewed_pair_after_one_decay_accessibility": pair_after_one_decay_unrenewed_acc,
        "pair_lifetime1_after_target_deactivated_state": list(
            pair_intact_target_deactivated
        ),
        "pair_lifetime1_after_target_deactivated_accessibility": intact_deact_acc,
        "pair_renewed_after_target_deactivated_state": list(
            pair_renewed_target_deactivated
        ),
        "pair_renewed_after_target_deactivated_accessibility": renewed_deact_acc,
        "unrenewed_after_target_deactivated_state": list(
            unrenewed_target_deactivated
        ),
        "unrenewed_after_target_deactivated_accessibility": unrenewed_deact_acc,
        "all_edges_toggle_verified": all(
            direction_ok(k, topo.edges[k][0], topo.edges[k][1])
            and direction_ok(k, topo.edges[k][1], topo.edges[k][0])
            for k in range(len(topo.edges))
        ),
    }


def prevented_controls(topo: Topology, budget: int) -> Dict[str, object]:
    """Full-alphabet prevented-first-distinction and prevented-pathway controls.

    Every enabled-action computation uses the declared full alphabet ``KINDS``
    and the declared guards, including the first-distinction-only rule: at the
    initial all-zero state in the empty-history phase all ``seed_i`` are
    enabled; after any event no seed action is enabled, including after
    extinction back to all-zero.  Prevention is represented as a counterfactual
    history class that withholds selected action kinds from execution; the full
    alphabet remains declared and its enabled actions are reported at each
    reachable history-phase state.  No restricted-alphabet model is compared to
    the intact full-alphabet model.
    """
    zero = topo.zero_state()
    full_zero_actions = enabled_actions(
        zero, topo, first_distinction_available=True
    )
    zero_counts = action_kind_counts(full_zero_actions)
    deg = {i: 0 for i in range(topo.n)}
    for u, v in topo.edges:
        deg[u] += 1
        deg[v] += 1

    single_active = []
    for i in range(topo.n):
        s = state_with_architecture(topo, [i], {})
        acts = enabled_actions(s, topo)
        single_active.append(
            {
                "site": i,
                "state": list(s),
                "enabled_action_count": len(acts),
                "enabled_counts_by_kind": action_kind_counts(acts),
            }
        )
    form_counts = [rec["enabled_counts_by_kind"].get("form", 0) for rec in single_active]
    decay_node_counts = [
        rec["enabled_counts_by_kind"].get("decay_node", 0) for rec in single_active
    ]
    conduct_counts = [
        rec["enabled_counts_by_kind"].get("conduct", 0) for rec in single_active
    ]

    def history_class(withheld_kinds: Sequence[str]) -> Dict[str, object]:
        """Exact bounded BFS over explicit (state, HistoryPhase) nodes.

        Only the initial all-zero node has ``INITIAL_HISTORY_PHASE``; every
        successor has ``POST_FIRST_EVENT_PHASE``, so extinction to all-zero is
        revisited as a distinct phase node with no seed action enabled.
        """
        withheld = set(withheld_kinds)
        node_dist: Dict[Tuple[State, HistoryPhase], int] = {
            (zero, INITIAL_HISTORY_PHASE): 0
        }
        q = deque([(zero, INITIAL_HISTORY_PHASE)])
        withheld_enabled_observed = 0
        states_with_withheld_enabled = 0
        while q:
            s, phase = q.popleft()
            d = node_dist[(s, phase)]
            first_phase = phase.first_distinction_available
            full_acts = enabled_actions(
                s, topo, first_distinction_available=first_phase
            )
            wh = [a for a in full_acts if a[0] in withheld]
            withheld_enabled_observed += len(wh)
            if wh:
                states_with_withheld_enabled += 1
            if d >= budget:
                continue
            for a in full_acts:
                if a[0] in withheld:
                    continue
                ns = apply_action(
                    s, a, topo, first_distinction_available=first_phase
                )
                assert ns is not None
                node = (ns, POST_FIRST_EVENT_PHASE)
                if node not in node_dist:
                    node_dist[node] = d + 1
                    q.append(node)
        unique_states = {s for s, _ in node_dist}
        closed_states = [s for s in unique_states if closed_collective(s, topo)]
        renewed_states = [s for s in unique_states if renewed_collective(s, topo)]
        return {
            "withheld_kinds": list(withheld_kinds),
            "reachable_states_within_budget": len(unique_states),
            "reachable_history_phase_nodes_within_budget": len(node_dist),
            "extinct_all_zero_after_first_distinction_reachable": (
                any(
                    s == zero and not phase.initial_empty_history
                    for s, phase in node_dist
                )
            ),
            "closed_states": len(closed_states),
            "renewed_states": len(renewed_states),
            "max_active_sites": max(
                (len(active_sites(s, topo)) for s in unique_states), default=0
            ),
            "full_alphabet_withheld_kinds_enabled_action_count_observed": (
                withheld_enabled_observed
            ),
            "full_alphabet_states_with_withheld_kinds_enabled": (
                states_with_withheld_enabled
            ),
            "withheld_kinds_were_enabled_under_full_alphabet": (
                withheld_enabled_observed > 0
            ),
            "reachable_state_count_matches_n_plus_one": (
                len(unique_states) == topo.n + 1 if budget >= 1 else None
            ),
        }

    no_seed = history_class(("seed",))
    no_formation = history_class(("form", "renew"))

    # Intact full-alphabet reference witness using ordinary rule events only.
    e = 0
    u, v = topo.edges[e]
    intrinsic_pair_actions = [
        ("seed", u),
        ("form", e),
        ("conduct", e, v),
        ("renew", e),
    ]
    intrinsic_pair_rep = replay_history(topo, intrinsic_pair_actions)

    # First-distinction-only regression probe for the auditor-reproduced word
    # seed_0, form_01, decay_node_0, seed_1, conduct_1_to_0, renew_01.
    assert (u, v) == (0, 1), "auditor probe assumes edge 0 is 0-1"
    prefix_actions = [("seed", u), ("form", e), ("decay_node", u)]
    prefix_names = [action_name(a, topo) for a in prefix_actions]
    prefix_rep = replay_history(topo, prefix_actions)
    prefix_state = prefix_rep["final"]
    post_prefix_enabled = enabled_actions(prefix_state, topo)
    post_prefix_enabled_names = [
        action_name(a, topo) for a in post_prefix_enabled
    ]
    forbidden_actions = prefix_actions + [
        ("seed", v),
        ("conduct", e, u),
        ("renew", e),
    ]
    forbidden_names = [action_name(a, topo) for a in forbidden_actions]
    failure_idx: Optional[int] = None
    failure_name: Optional[str] = None
    cur = zero
    mini_phase = INITIAL_HISTORY_PHASE
    for idx, a in enumerate(forbidden_actions):
        nxt = apply_action(
            cur,
            a,
            topo,
            first_distinction_available=mini_phase.first_distinction_available,
        )
        if nxt is None:
            failure_idx = idx
            failure_name = action_name(a, topo)
            break
        cur = nxt
        mini_phase = POST_FIRST_EVENT_PHASE
    forbidden_accepted = failure_idx is None
    try:
        replay_history(topo, forbidden_actions)
        replay_accepted = True
    except ValueError:
        replay_accepted = False
    assert replay_accepted == forbidden_accepted

    full_extinction_actions = prefix_actions + [("decay_edge", e)]
    full_extinction_rep = replay_history(topo, full_extinction_actions)
    full_extinction_state = full_extinction_rep["final"]
    full_extinction_enabled = enabled_actions(full_extinction_state, topo)

    physical_zero_actions = [("seed", u), ("decay_node", u)]
    physical_zero_rep = replay_history(topo, physical_zero_actions)
    physical_zero_state = physical_zero_rep["final"]
    physical_zero_enabled = enabled_actions(physical_zero_state, topo)

    seed_v_name = action_name(("seed", v), topo)

    # Explicit-history-phase resumption probe: a supplied all-zero state after
    # extinction is not the initial empty-history phase.  Fresh empty replay
    # starts in initial_empty_history; a replay resumed from any supplied state
    # (including extinct all-zero) starts in post_first_event and cannot reseed.
    fresh_empty_rep = replay_history(topo, [])
    resume_extinct_empty_rep = replay_history(
        topo, [], state=full_extinction_state
    )
    resume_phys_empty_rep = replay_history(
        topo, [], state=physical_zero_state
    )
    resume_attempts: Dict[str, Dict[str, object]] = {}
    for label, start_state in (
        ("extinct_all_zero", full_extinction_state),
        ("physical_all_zero_after_seed_decay", physical_zero_state),
        ("supplied_zero_state", zero),
    ):
        try:
            rep_attempt = replay_history(
                topo, [("seed", v)], state=start_state
            )
            accepted = True
            err: Optional[str] = None
            final_if_accepted: Optional[List[int]] = list(
                rep_attempt["final"]
            )
            phase_if_accepted: Optional[str] = str(
                rep_attempt["history_phase_at_end"]
            )
        except ValueError as exc:
            accepted = False
            err = str(exc)
            final_if_accepted = None
            phase_if_accepted = None
        resume_attempts[label] = {
            "actions_attempted": [seed_v_name],
            "accepted": accepted,
            "error": err,
            "final_state_if_accepted": final_if_accepted,
            "history_phase_at_end_if_accepted": phase_if_accepted,
        }
    try:
        replay_history(
            topo, [], state=zero, phase=INITIAL_HISTORY_PHASE
        )
        explicit_initial_restore_rejected = False
    except ValueError:
        explicit_initial_restore_rejected = True
    assert explicit_initial_restore_rejected
    resume_from_supplied_all_zero_probe = {
        "rule": (
            "a replay resumed from a supplied state, including an extinct "
            "all-zero state, starts in post_first_event phase; physical state "
            "equality with all-zero never restores first-distinction permission"
        ),
        "fresh_empty_history_replay_phase_at_start": fresh_empty_rep[
            "history_phase_at_start"
        ],
        "fresh_empty_history_replay_phase_at_end": fresh_empty_rep[
            "history_phase_at_end"
        ],
        "fresh_empty_history_replay_first_distinction_available_at_end": (
            fresh_empty_rep["first_distinction_available_at_end"]
        ),
        "resumed_extinct_all_zero_empty_history_phase_at_start": (
            resume_extinct_empty_rep["history_phase_at_start"]
        ),
        "resumed_extinct_all_zero_empty_history_phase_at_end": (
            resume_extinct_empty_rep["history_phase_at_end"]
        ),
        "resumed_extinct_all_zero_empty_history_first_distinction_available_at_end": (
            resume_extinct_empty_rep["first_distinction_available_at_end"]
        ),
        "resumed_physical_all_zero_after_seed_decay_phase_at_end": (
            resume_phys_empty_rep["history_phase_at_end"]
        ),
        "resume_attempts": resume_attempts,
        "resume_from_extinct_all_zero_seed_1_accepted": resume_attempts[
            "extinct_all_zero"
        ]["accepted"],
        "resume_from_physical_all_zero_after_seed_decay_seed_1_accepted": (
            resume_attempts["physical_all_zero_after_seed_decay"]["accepted"]
        ),
        "resume_from_directly_supplied_zero_state_seed_1_accepted": (
            resume_attempts["supplied_zero_state"]["accepted"]
        ),
        "explicit_initial_phase_with_supplied_state_rejected": (
            explicit_initial_restore_rejected
        ),
        "supplied_state_cannot_restore_initial_phase": True,
    }

    first_distinction_probe = {
        "rule": (
            "seed actions for any site enabled only on the empty event history "
            "from the all-zero initial state; after any event all seed "
            "actions are disabled forever (no reseeding after extinction); "
            "resumed replay from a supplied all-zero state starts in "
            "post_first_event phase and cannot restore initialization permission"
        ),
        "edge": [u, v],
        "initial_all_zero_seed_actions": [
            action_name(a, topo) for a in full_zero_actions
        ],
        "seed_1_enabled_at_initial_all_zero": (
            ("seed", v) in full_zero_actions
        ),
        "post_seed_form_decay_prefix_actions": prefix_names,
        "post_seed_form_decay_prefix_state": list(prefix_state),
        "full_alphabet_enabled_actions_after_seed_form_decay": (
            post_prefix_enabled_names
        ),
        "seed_1_enabled_after_seed_form_decay": (
            ("seed", v) in post_prefix_enabled
        ),
        "forbidden_word": forbidden_names,
        "forbidden_word_replay_accepted": forbidden_accepted,
        "forbidden_word_first_disabled_step_index": failure_idx,
        "forbidden_word_first_disabled_action": failure_name,
        "full_extinction_from_prefix_actions": [
            action_name(a, topo) for a in full_extinction_actions
        ],
        "full_extinction_state": list(full_extinction_state),
        "full_alphabet_enabled_actions_after_full_extinction": [
            action_name(a, topo) for a in full_extinction_enabled
        ],
        "seed_1_enabled_after_full_extinction": (
            ("seed", v) in full_extinction_enabled
        ),
        "physical_all_zero_after_seed_decay_actions": [
            action_name(a, topo) for a in physical_zero_actions
        ],
        "physical_all_zero_after_seed_decay_state": list(
            physical_zero_state
        ),
        "physical_all_zero_after_seed_decay_is_absorbing": (
            len(physical_zero_enabled) == 0
        ),
        "full_alphabet_enabled_actions_at_physical_all_zero_after_first_distinction": [
            action_name(a, topo) for a in physical_zero_enabled
        ],
        "seed_1_enabled_at_physical_all_zero_after_first_distinction": (
            ("seed", v) in physical_zero_enabled
        ),
        "seed_1_name": seed_v_name,
        "resume_from_supplied_all_zero_probe": (
            resume_from_supplied_all_zero_probe
        ),
    }

    return {
        "topology": topo.name,
        "budget": budget,
        "event_alphabet": list(KINDS),
        "controlled_alphabet_note": (
            "full KINDS evaluated by guarded enabled_actions in every control; "
            "first-distinction-only seed phase tracked by explicit "
            "HistoryPhase replay/BFS nodes (supplied start states never "
            "restore initial permission); prevented history classes withhold "
            "action kinds from execution rather than removing kinds from the "
            "declared alphabet"
        ),
        "full_alphabet_at_zero": {
            "enabled_action_count": len(full_zero_actions),
            "enabled_counts_by_kind": zero_counts,
            "enabled_seed_count": zero_counts.get("seed", 0),
            "enabled_non_seed_count": len(full_zero_actions)
            - zero_counts.get("seed", 0),
            "enabled_kinds_with_positive_count": sorted(
                k for k, c in zero_counts.items() if c > 0
            ),
            "phase_note": (
                "evaluated on the empty history at the all-zero initial state; "
                "ongoing-phase enabled_actions at all-zero is empty"
            ),
        },
        "first_distinction_only_probe": first_distinction_probe,
        "single_active_full_alphabet": {
            "per_site": single_active,
            "form_enabled_count_by_site": form_counts,
            "decay_node_enabled_count_by_site": decay_node_counts,
            "conduct_enabled_count_by_site": conduct_counts,
            "min_form_enabled_count": min(form_counts) if form_counts else 0,
            "max_form_enabled_count": max(form_counts) if form_counts else 0,
            "formation_is_enabled_under_full_alphabet": any(
                c > 0 for c in form_counts
            ),
            "enabled_kinds_with_positive_count": sorted(
                {
                    k
                    for rec in single_active
                    for k, c in rec["enabled_counts_by_kind"].items()
                    if c > 0
                }
            ),
        },
        "no_seed_history_class": no_seed,
        "no_formation_history_class": no_formation,
        "intact_full_alphabet_pair_witness": {
            "edge": [u, v],
            "actions": [action_name(a, topo) for a in intrinsic_pair_actions],
            "events": intrinsic_pair_rep["events"],
            "action_counts": intrinsic_pair_rep["counts"],
            "final_closed_collective": closed_collective(
                intrinsic_pair_rep["final"], topo
            ),
            "final_renewed_collective": renewed_collective(
                intrinsic_pair_rep["final"], topo
            ),
            "final_enabled_conduct_event_count": len(
                enabled_conduct_actions(intrinsic_pair_rep["final"], topo)
            ),
        },
    }


def removal_and_renewal_controls(topo: Topology, budget: int = 20) -> Dict[str, object]:
    """Exact ablation/removal and renewal controls over renewed architectures.

    Aggregate over all full-support renewed architectures with exact build cost
    ``n + 2|F| <= budget``.  All repair and propagation evaluations use the
    full declared alphabet ``KINDS``; the constructive-only impossibility check
    is an explicitly labeled diagnostic subset, not a matched full-alphabet
    comparison.  For every active edge: (i) decrement 2->1 is repairable by one
    renew; (ii) removal to 0 leaves constructive exact restoration impossible
    (both endpoints active, so form disabled; renew disabled at 0); (iii) with
    decay allowed as repair, exact restoration costs exactly 4 events for every
    edge.  A 4-event witness is replayed plus the lower bound is accounted.
    Every full-support base state has zero enabled conduct events.
    """
    cache = ArchitectureCache(topo)
    sel = cache.architectures_at_budget(budget, "renewed")
    total_edges = 0
    total_bridges = 0
    removal_constructive_restorable = 0
    removal_all_actions_witness_ok = 0
    decrement_restorable_one = 0
    bridge_cases = 0
    nonbridge_cases = 0
    bridge_closed_after = 0
    nonbridge_closed_after = 0
    full_support_zero_conduct_checked = 0
    for r in sel:
        F = list(r["edges"])
        brset = set(r["bridges"])
        base_arch = architecture_state(topo, F, renewed=True)
        if enabled_conduct_actions(base_arch, topo):
            raise AssertionError("full-support state unexpectedly enables conduct")
        full_support_zero_conduct_checked += 1
        for k in F:
            total_edges += 1
            u, v = topo.edges[k]
            base = base_arch
            # Decrement control: lifetime 2 -> 1, one renew restores exactly.
            d1 = apply_action(base, ("decay_edge", k), topo)
            assert d1 is not None
            if ("renew", k) in enabled_actions(d1, topo):
                d2 = apply_action(d1, ("renew", k), topo)
                if d2 == base and closed_collective(d1, topo):
                    decrement_restorable_one += 1
            # Removal control: lifetime 2 -> 0 via two decays (or direct set).
            rem = state_with_architecture(
                topo, list(range(topo.n)),
                {kk: (0 if kk == k else 2) for kk in F},
            )
            if enabled_conduct_actions(rem, topo):
                raise AssertionError("removed full-support state enables conduct")
            if closed_collective(rem, topo):
                nonbridge_closed_after += 1
            else:
                bridge_closed_after += 1
            if k in brset:
                bridge_cases += 1
                total_bridges += 1
            else:
                nonbridge_cases += 1
            # Constructive-only diagnostic: any constructive action writing k?
            on_edge = [
                a for a in enabled_actions(rem, topo, CONSTRUCTIVE)
                if action_write_site(a, topo) == topo.n + k
            ]
            if on_edge:
                removal_constructive_restorable += 1
            # All-actions restoration: decay_node(u), form(k), conduct(v->u), renew(k)
            # (or symmetric endpoint choice).  Exact cost 4; check one endpoint.
            seq = [
                ("decay_node", u),
                ("form", k),
                ("conduct", k, u),
                ("renew", k),
            ]
            try:
                rep = replay_history(topo, seq, state=rem)
                if rep["final"] == base and rep["events"] == 4:
                    removal_all_actions_witness_ok += 1
            except ValueError:
                pass
    # Minimum pair control (2 active sites, one pathway), built at cost 4.
    e = 0
    u, v = topo.edges[e]
    pair_actions = [
        ("seed", u),
        ("form", e),
        ("conduct", e, v),
        ("renew", e),
    ]
    pair_rep = replay_history(topo, pair_actions)
    pair_info = {
        "actions": [action_name(a, topo) for a in pair_actions],
        "full_events": len(pair_actions),
    }
    pair_state = pair_rep["final"]
    pair_removed = state_with_architecture(topo, [u, v], {})
    pair_removed_closed = closed_collective(pair_removed, topo)
    pair_removed_constructive_edges = [
        a for a in enabled_actions(pair_removed, topo, CONSTRUCTIVE)
        if action_write_site(a, topo) == topo.n + e
    ]
    pair_repair = replay_history(
        topo,
        [("decay_node", u), ("form", e), ("conduct", e, u), ("renew", e)],
        state=pair_removed,
    )
    intact_acc = operational_accessibility(pair_state, topo, u, v)
    removed_acc = operational_accessibility(pair_removed, topo, u, v)
    intact_deact = apply_action(pair_state, ("decay_node", v), topo)
    removed_deact = apply_action(pair_removed, ("decay_node", v), topo)
    assert intact_deact is not None
    assert removed_deact is not None
    intact_deact_acc = operational_accessibility(intact_deact, topo, u, v)
    removed_deact_acc = operational_accessibility(removed_deact, topo, u, v)
    return {
        "topology": topo.name,
        "budget": budget,
        "event_alphabet": list(KINDS),
        "constructive_diagnostic_alphabet": list(CONSTRUCTIVE),
        "renewed_architectures_considered": len(sel),
        "full_support_architectures_checked_for_zero_conduct": (
            full_support_zero_conduct_checked
        ),
        "full_support_enabled_conduct_event_count": 0,
        "edge_cases": total_edges,
        "bridge_cases": bridge_cases,
        "nonbridge_cases": nonbridge_cases,
        "bridge_removal_closed_false_cases": bridge_cases,
        "nonbridge_removal_closed_true_cases": nonbridge_closed_after,
        "decrement_repairable_by_one_renew_cases": decrement_restorable_one,
        "removal_constructive_exact_restore_cases": removal_constructive_restorable,
        "removal_constructive_exact_restore_note": (
            "diagnostic restricted to CONSTRUCTIVE subset only; not a matched "
            "full-alphabet comparison"
        ),
        "removal_all_actions_exact_cost4_witness_cases": removal_all_actions_witness_ok,
        "removal_all_actions_alphabet": list(KINDS),
        "removal_all_actions_cost": 4,
        "removal_all_actions_cost_lower_bound": (
            "2 edge-register writes (form 0->1, renew 1->2) + 1 site write to "
            "deactivate an endpoint (form requires exactly one active endpoint) "
            "+ 1 site write to reactivate it = 4 one-site-write events"
        ),
        "pair_witness": {
            "edge": [u, v],
            "build_history": pair_info["actions"],
            "build_events": pair_info["full_events"],
            "intact_closed": closed_collective(pair_state, topo),
            "intact_renewed": renewed_collective(pair_state, topo),
            "intact_enabled_conduct_event_count": intact_acc[
                "enabled_conduct_event_count_at_state"
            ],
            "intact_operational_min_conduct_events": intact_acc[
                "minimum_conduct_events"
            ],
            "intact_operational_witness_actions": intact_acc["witness_actions"],
            "intact_requires_conduct_event": intact_acc["requires_conduct_event"],
            "intact_already_active_target": intact_acc["dst_already_active"],
            "intact_active_pathway_graph_hop_distance": intact_acc[
                "active_pathway_graph_hop_distance"
            ],
            "intact_potential_graph_hop_distance": intact_acc[
                "potential_graph_hop_distance"
            ],
            "intact_metric_note": (
                "both endpoints active in an active-pathway component: zero "
                "enabled conduct events and zero conduct events required; this "
                "is not executable distance 1"
            ),
            "removed_closed": pair_removed_closed,
            "removed_enabled_conduct_event_count": removed_acc[
                "enabled_conduct_event_count_at_state"
            ],
            "removed_operational_min_conduct_events": removed_acc[
                "minimum_conduct_events"
            ],
            "removed_operational_witness_actions": removed_acc["witness_actions"],
            "removed_requires_conduct_event": removed_acc["requires_conduct_event"],
            "removed_already_active_target": removed_acc["dst_already_active"],
            "removed_active_pathway_graph_hop_distance": removed_acc[
                "active_pathway_graph_hop_distance"
            ],
            "removed_potential_graph_hop_distance": removed_acc[
                "potential_graph_hop_distance"
            ],
            "removed_constructive_edge_write_actions": len(
                pair_removed_constructive_edges
            ),
            "intact_after_target_deactivation": {
                "deactivation_action": action_name(("decay_node", v), topo),
                "state": list(intact_deact),
                "enabled_conduct_event_count": intact_deact_acc[
                    "enabled_conduct_event_count_at_state"
                ],
                "operational_min_conduct_events": intact_deact_acc[
                    "minimum_conduct_events"
                ],
                "witness_actions": intact_deact_acc["witness_actions"],
                "active_pathway_graph_hop_distance": intact_deact_acc[
                    "active_pathway_graph_hop_distance"
                ],
                "potential_graph_hop_distance": intact_deact_acc[
                    "potential_graph_hop_distance"
                ],
            },
            "removed_after_target_deactivation": {
                "deactivation_action": action_name(("decay_node", v), topo),
                "state": list(removed_deact),
                "enabled_conduct_event_count": removed_deact_acc[
                    "enabled_conduct_event_count_at_state"
                ],
                "operational_min_conduct_events": removed_deact_acc[
                    "minimum_conduct_events"
                ],
                "witness_actions": removed_deact_acc["witness_actions"],
                "active_pathway_graph_hop_distance": removed_deact_acc[
                    "active_pathway_graph_hop_distance"
                ],
                "potential_graph_hop_distance": removed_deact_acc[
                    "potential_graph_hop_distance"
                ],
            },
            "removed_all_actions_repair_history": [
                action_name(a, topo)
                for a in [
                    ("decay_node", u),
                    ("form", e),
                    ("conduct", e, u),
                    ("renew", e),
                ]
            ],
            "removed_all_actions_repair_events": pair_repair["events"],
            "removed_all_actions_restores_exact": pair_repair["final"] == pair_state,
        },
    }
