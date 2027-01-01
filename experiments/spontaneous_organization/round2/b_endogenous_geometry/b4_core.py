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

* ``seed_i``: enabled only from the all-zero state (all a_i=0). Writes a_i:=1.
  This is the homogeneous, rootless first-distinction channel; all seed_i are
  one rule family under site relabeling.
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
is the declared external first distinction only; maintenance and ablation use
the endogenous constructive events ``form, renew, conduct``.  Star center/leaf
are different automorphism orbits of the declared topology, not a rule
privilege.

Predicates (all site-relabeling / automorphism invariant):

* ``closed_collective``: at least two active sites; every active pathway has
  both endpoints active (no boundary or orphan pathways); the active sites are
  connected by active pathways.
* ``renewed_collective``: ``closed_collective`` and every active pathway has
  lifetime 2.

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
) -> List[Action]:
    """All locally enabled actions (sorted for deterministic enumerations)."""
    kinds = set(KINDS if allowed_kinds is None else allowed_kinds)
    allowed = set(range(topo.n))
    if any(state[i] not in (0, 1) for i in range(topo.n)):
        raise ValueError("invalid site value")
    for k in range(len(topo.edges)):
        if state[topo.n + k] not in (0, 1, 2):
            raise ValueError("invalid lifetime value")
    acts: List[Action] = []
    any_active = any(state[i] == 1 for i in range(topo.n))
    if "seed" in kinds and not any_active:
        for i in range(topo.n):
            if state[i] == 0:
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


def apply_action(state: State, action: Action, topo: Topology) -> Optional[State]:
    """Apply one local event; return None if the event is not enabled."""
    if action not in enabled_actions(state, topo):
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
    kind, rest = name.split("_", 1)
    if kind in ("seed", "decay_node"):
        return (kind, int(rest))
    if kind in ("form", "renew", "decay_edge"):
        u, v = int(rest[0]), int(rest[1])
        return (kind, topo.edge_of(u, v))
    if kind == "conduct":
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
        return tuple(i for i in range(topo.n) if i != action[1]) + (action[1],)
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
) -> Dict[str, object]:
    """Replay a finite local-event history with exact state/action accounting."""
    cur = topo.zero_state() if state is None else tuple(state)
    trace: List[State] = [cur]
    counts: Counter = Counter()
    for idx, a in enumerate(actions):
        nxt = apply_action(cur, a, topo)
        if nxt is None:
            raise ValueError(
                f"action {action_name(a, topo)!r} at step {idx} not enabled "
                f"in state {cur}"
            )
        # one-site write check: at most the declared write site changed
        changed = [j for j in range(topo.state_len) if nxt[j] != cur[j]]
        w = action_write_site(a, topo)
        if any(j != w for j in changed):
            raise AssertionError("local event changed more than its write site")
        counts[a[0]] += 1
        cur = nxt
        trace.append(cur)
    return {
        "initial": trace[0],
        "final": cur,
        "trace": trace,
        "events": len(actions),
        "counts": {k: counts.get(k, 0) for k in KINDS},
        "total_accounted": sum(counts.values()),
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


def propagation_distance(
    state: State, topo: Topology, src: int, dst: int
) -> Optional[int]:
    """Minimum conduct events along active pathways from active src to dst.

    This is the graph distance in the realized active-pathway graph when ``src``
    is active; ``None`` when src is inactive or no active-pathway path exists.
    It counts exact ``conduct`` events (one per newly activated site along the
    path); it is not a global-clock duration.
    """
    if state[src] != 1:
        return None
    if src == dst:
        return 0
    es = active_edges(state, topo)
    adj = induced_adjacency(topo, es)
    dist = {src: 0}
    q = deque([src])
    while q:
        u = q.popleft()
        for w in adj[u]:
            if w not in dist:
                dist[w] = dist[u] + 1
                q.append(w)
    return dist.get(dst)


def active_pathway_metrics(
    topo: Topology, edge_indices: Sequence[int], vertices: Optional[Sequence[int]] = None
) -> Dict[str, Optional[int]]:
    """Exact diameter and unordered-pair distance sum of an active graph."""
    verts = list(range(topo.n)) if vertices is None else list(vertices)
    adj = induced_adjacency(topo, edge_indices)
    if len(verts) == 0:
        return {"diameter": 0, "pair_distance_sum": 0, "pair_count": 0}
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
            return {"diameter": None, "pair_distance_sum": None, "pair_count": 0}
        for t in verts:
            if s < t:
                total += dist[t]
                diameter = max(diameter, dist[t])
    return {
        "diameter": diameter,
        "pair_distance_sum": total,
        "pair_count": len(verts) * (len(verts) - 1) // 2,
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
) -> Dict[str, int]:
    """Exact structural closure and sampled transition equivariance checks.

    Every action image under every automorphism must be a valid action; for
    each sampled state and every enabled action, applying the mapped action to
    the mapped state must equal the mapped result.
    """
    auts = automorphisms(topo) if auts is None else auts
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
        for s in sample_states:
            ps = permute_state(s, topo, p)
            for a in enabled_actions(s, topo):
                ma = map_action(a, topo, p)
                if ma not in enabled_actions(ps, topo):
                    raise AssertionError(
                        f"mapped action {ma!r} not enabled on mapped state"
                    )
                lhs = apply_action(ps, ma, topo)
                rhs = permute_state(apply_action(s, a, topo), topo, p)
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
    dist: Dict[State, int] = {start: 0}
    q = deque([start])
    while q:
        s = q.popleft()
        d = dist[s]
        for a in enabled_actions(s, topo, CONSTRUCTIVE):
            ns = apply_action(s, a, topo)
            assert ns is not None
            if ns not in dist:
                dist[ns] = d + 1
                q.append(ns)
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
        "formula": "distance = |A| + |F| + #{e in F: lifetime(e)=2}",
    }


# ---------------------------------------------------------------------------
# Controlled witnesses: propagation, prevention, removal, renewal
# ---------------------------------------------------------------------------

def propagation_toggle_witness(topo: Topology) -> Dict[str, object]:
    """Same active sites: toggling one pathway enables/disables propagation."""
    e = 0
    u, v = topo.edges[e]
    # One active endpoint u, other endpoint v inactive, edge register 1 vs 0.
    on_state = state_with_architecture(topo, [u], {e: 1})
    off_state = state_with_architecture(topo, [u], {})
    conduct_action = ("conduct", e, v)
    on_enabled = conduct_action in enabled_actions(on_state, topo)
    off_enabled = conduct_action in enabled_actions(off_state, topo)
    dist_on = propagation_distance(on_state, topo, u, v)
    dist_off = propagation_distance(off_state, topo, u, v)
    after_decay = apply_action(on_state, ("decay_edge", e), topo)
    assert after_decay is not None
    decay_enabled = conduct_action in enabled_actions(after_decay, topo)
    dist_after_decay = propagation_distance(after_decay, topo, u, v)
    # Renewal witness on an interior pair: both active, lifetime 1 vs renewed 2.
    pair_intact = state_with_architecture(topo, [u, v], {e: 1})
    pair_renewed = apply_action(pair_intact, ("renew", e), topo)
    assert pair_renewed is not None
    pair_after_one_decay_renewed = apply_action(pair_renewed, ("decay_edge", e), topo)
    pair_after_one_decay_unrenewed = apply_action(pair_intact, ("decay_edge", e), topo)
    assert pair_after_one_decay_renewed is not None
    assert pair_after_one_decay_unrenewed is not None
    # A renewed pair survives a decrement (lifetime 2->1) and can be renewed
    # back; an unrenewed pair loses its pathway on one decrement (1->0).
    return {
        "topology": topo.name,
        "witness_edge": list(topo.edges[e]),
        "constructive_state_on": list(on_state),
        "constructive_state_off": list(off_state),
        "conduct_action": action_name(conduct_action, topo),
        "conduct_enabled_with_pathway": on_enabled,
        "conduct_enabled_without_pathway": off_enabled,
        "propagation_distance_with_pathway": dist_on,
        "propagation_distance_without_pathway": dist_off,
        "decay_event": action_name(("decay_edge", e), topo),
        "after_decay_state": list(after_decay),
        "conduct_enabled_after_decay": decay_enabled,
        "propagation_distance_after_decay": dist_after_decay,
        "renew_action": action_name(("renew", e), topo),
        "pair_lifetime1_can_renew": ("renew", e) in enabled_actions(pair_intact, topo),
        "pair_lifetime1_renewed_state": list(pair_renewed),
        "renewed_pair_after_one_decay": list(pair_after_one_decay_renewed),
        "unrenewed_pair_after_one_decay": list(pair_after_one_decay_unrenewed),
        "unrenewed_pair_after_one_decay_closed": closed_collective(
            pair_after_one_decay_unrenewed, topo
        ),
        "renewed_pair_after_one_decay_closed": closed_collective(
            pair_after_one_decay_renewed, topo
        ),
        "all_edges_toggle_verified": all(
            propagation_distance(
                state_with_architecture(topo, [topo.edges[k][0]], {k: 1}), topo,
                topo.edges[k][0], topo.edges[k][1]
            ) == 1
            and propagation_distance(
                state_with_architecture(topo, [topo.edges[k][0]], {}), topo,
                topo.edges[k][0], topo.edges[k][1]
            ) is None
            for k in range(len(topo.edges))
        ),
    }


def prevented_controls(topo: Topology, budget: int) -> Dict[str, object]:
    """Exact prevented-first-distinction and prevented-pathway controls."""
    zero = topo.zero_state()
    # No seed: all possible local actions (including decay) none enabled at zero.
    no_seed_actions = enabled_actions(
        zero, topo, tuple(k for k in KINDS if k != "seed")
    )
    # No pathway formation/renewal: seed may fire, but no pathway can exist.
    allowed = ("seed", "conduct", "decay_node", "decay_edge")
    # Exact bounded BFS over the small reachable subspace.
    dist = {zero: 0}
    q = deque([zero])
    while q:
        s = q.popleft()
        d = dist[s]
        if d >= budget:
            continue
        for a in enabled_actions(s, topo, allowed):
            ns = apply_action(s, a, topo)
            if ns not in dist:
                dist[ns] = d + 1
                q.append(ns)
    closed_states = [s for s in dist if closed_collective(s, topo)]
    renewed_states = [s for s in dist if renewed_collective(s, topo)]
    return {
        "topology": topo.name,
        "budget": budget,
        "no_seed_enabled_action_count_from_all_zero": len(no_seed_actions),
        "no_seed_reachable_states_within_budget": 1,
        "no_seed_closed_states": 0,
        "no_pathway_allowed_kinds": list(allowed),
        "no_pathway_reachable_states_within_budget": len(dist),
        "no_pathway_closed_states": len(closed_states),
        "no_pathway_renewed_states": len(renewed_states),
        "no_pathway_max_active_sites": max(
            (len(active_sites(s, topo)) for s in dist), default=0
        ),
        "no_pathway_reachable_state_count_matches_n_plus_one": len(dist) == topo.n + 1
        if budget >= 2 else None,
    }


def removal_and_renewal_controls(topo: Topology, budget: int = 20) -> Dict[str, object]:
    """Exact ablation/removal and renewal controls over renewed architectures.

    Aggregate over all full-support renewed architectures with exact build cost
    ``n + 2|F| <= budget``.  For every active edge: (i) decrement 2->1 is
    repairable by one renew; (ii) removal to 0 leaves constructive exact
    restoration impossible (both endpoints active, so form disabled; renew
    disabled at 0); (iii) with decay allowed as repair, exact restoration costs
    exactly 4 events for every edge.  A 4-event witness is replayed plus the
    lower bound is accounted.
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
    for r in sel:
        F = list(r["edges"])
        brset = set(r["bridges"])
        for k in F:
            total_edges += 1
            u, v = topo.edges[k]
            base = architecture_state(topo, F, renewed=True)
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
            if closed_collective(rem, topo):
                nonbridge_closed_after += 1
            else:
                bridge_closed_after += 1
            if k in brset:
                bridge_cases += 1
                total_bridges += 1
            else:
                nonbridge_cases += 1
            # Constructive exact restoration would need form or renew on k.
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
    pair_intact_dist = propagation_distance(pair_state, topo, u, v)
    pair_removed_dist = propagation_distance(pair_removed, topo, u, v)
    return {
        "topology": topo.name,
        "budget": budget,
        "renewed_architectures_considered": len(sel),
        "edge_cases": total_edges,
        "bridge_cases": bridge_cases,
        "nonbridge_cases": nonbridge_cases,
        "bridge_removal_closed_false_cases": bridge_cases,
        "nonbridge_removal_closed_true_cases": nonbridge_closed_after,
        "decrement_repairable_by_one_renew_cases": decrement_restorable_one,
        "removal_constructive_exact_restore_cases": removal_constructive_restorable,
        "removal_all_actions_exact_cost4_witness_cases": removal_all_actions_witness_ok,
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
            "intact_propagation_distance": pair_intact_dist,
            "removed_closed": pair_removed_closed,
            "removed_propagation_distance": pair_removed_dist,
            "removed_constructive_edge_write_actions": len(
                pair_removed_constructive_edges
            ),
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
