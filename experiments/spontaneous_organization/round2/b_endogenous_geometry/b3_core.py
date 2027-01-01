"""B3 core: exact four-layer geometry separation for finite local-event worlds.

Layers (all measurable, exact, finite, no global clock/metric/lattice assumed):

1. SUPPLIED POTENTIAL GEOMETRY G_sup(W)
   State-independent declared directed link set over signal (entity) sites.
   Each declared link may have a topology-register site whose value records
   whether that supplied potential link is currently active.  If no explicit
   link declaration is supplied, G_sup is the projection of raw event
   read->write supports onto signal sites.

2. REALIZED ACTIVE GEOMETRY G_act(W, s)
   State-dependent subset of G_sup: links whose declared register has nonzero
   value (or all supplied links when the world has no topology registers).
   Measured by edge set, active reachability and directed hop distances.

3. EFFECTIVE CAUSAL GEOMETRY G_eff(W, s; A)
   Interventionist semantics over a declared schedule alphabet A (raw local
   events).  For a nonempty set J of signal sites not containing a target v,
   J is an *influence set for v at s* iff there are two initial states that
   agree outside J (registers and other sites fixed at s) and a finite common
   schedule word w executable from both such that final v-values differ.
   Minimal influence sets with minimal event-count (hops) and minimal declared
   event-cost give the effective causal hypergeometry; singleton minimal sets
   give the pairwise influence graph and d_eff.  This is the surgical
   intervention notion of Pearl (2010, Def. 6, eq. 29), specialized to local
   event schedules.

4. OBSERVER-RECOVERABLE GEOMETRY
   Relative to an observation protocol P = (reads, actions, optional depth cap)
   with trace semantics: initial read projection, projection after each
   successful action, and a terminal ("disabled", action) marker retaining
   prior observations.  Two candidate world-states are P-equivalent iff all
   finite words in the action alphabet yield identical traces (exact finite
   product BFS).  A geometry feature f is P-recoverable on a candidate class C
   iff f is constant on every P-equivalence class in C; otherwise a witness
   pair plus minimal distinguishing word/depth/cost is reported.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from heapq import heappop, heappush
from itertools import combinations, product
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

State = Tuple[Any, ...]


@dataclass(frozen=True)
class Event:
    """Local event: reads declared sites, writes exactly one site."""
    name: str
    reads: Tuple[int, ...]
    write: int
    rule: Callable[[Tuple[Any, ...], Any], Any]  # (read values, old write value) -> new | None
    cost: int = 1
    description: str = ""


@dataclass
class World:
    """Finite local-event world with optional topology-register declarations."""
    name: str
    n: int
    initial: State
    events: Dict[str, Event]
    signal_sites: Tuple[int, ...] = ()
    protocols: Dict[str, Tuple[str, ...]] = field(default_factory=dict)
    potential_links: Optional[Tuple[Tuple[int, int], ...]] = None
    link_registers: Dict[Tuple[int, int], int] = field(default_factory=dict)
    domains: Optional[Tuple[Tuple[Any, ...], ...]] = None
    description: str = ""

    def __post_init__(self) -> None:
        if self.n < 1 or len(self.initial) != self.n:
            raise ValueError("n/initial length mismatch")
        if not self.signal_sites:
            self.signal_sites = tuple(range(self.n))
        self.signal_sites = tuple(self.signal_sites)
        if len(set(self.signal_sites)) != len(self.signal_sites):
            raise ValueError("signal_sites must be distinct")
        if any(not (0 <= i < self.n) for i in self.signal_sites):
            raise ValueError("signal site out of range")
        if self.domains is None:
            self.domains = tuple((0, 1) for _ in range(self.n))
        if len(self.domains) != self.n:
            raise ValueError("domains length mismatch")
        for i, dom in enumerate(self.domains):
            if len(dom) < 1:
                raise ValueError("empty domain")
            if self.initial[i] not in dom:
                raise ValueError(f"initial value at site {i} not in domain")
        for key, ev in self.events.items():
            if key != ev.name:
                raise ValueError(f"event key {key!r} != event name {ev.name!r}")
            if not (0 <= ev.write < self.n):
                raise ValueError("write site out of range")
            for r in ev.reads:
                if not (0 <= r < self.n):
                    raise ValueError("read site out of range")
            if ev.cost < 0:
                raise ValueError("event cost must be nonnegative")
        for label, expansion in self.protocols.items():
            if not expansion:
                raise ValueError(f"empty protocol {label!r}")
            for ev_name in expansion:
                if ev_name not in self.events:
                    raise ValueError(f"protocol {label!r} references unknown event {ev_name!r}")
        for pair, reg in self.link_registers.items():
            if len(pair) != 2:
                raise ValueError("link pair must have two entries")
            u, v = pair
            if u not in self.signal_sites or v not in self.signal_sites:
                raise ValueError("link endpoints must be signal sites")
            if not (0 <= reg < self.n):
                raise ValueError("register site out of range")
        if self.potential_links is None:
            self.potential_links = _supplied_links_from_event_support(self)
        else:
            self.potential_links = tuple(sorted(set(self.potential_links)))
            for u, v in self.potential_links:
                if u not in self.signal_sites or v not in self.signal_sites:
                    raise ValueError("potential link endpoints must be signal sites")
        for pair in self.link_registers:
            if pair not in self.potential_links:
                raise ValueError("link register declared for non-potential link")

    def action_labels(self) -> Tuple[str, ...]:
        return tuple(sorted(set(self.events) | set(self.protocols)))


def _supplied_links_from_event_support(world: World) -> Tuple[Tuple[int, int], ...]:
    """Fallback supplied potential geometry: read->write pairs on signal sites."""
    signal = set(world.signal_sites)
    links = set()
    for ev in world.events.values():
        if ev.write not in signal:
            continue
        for r in ev.reads:
            if r != ev.write and r in signal:
                links.add((r, ev.write))
    return tuple(sorted(links))


def supplied_links(world: World) -> Tuple[Tuple[int, int], ...]:
    return tuple(sorted(world.potential_links or ()))


def active_links(world: World, state: State) -> Tuple[Tuple[int, int], ...]:
    """Realized active links: supplied links whose register is nonzero."""
    out: List[Tuple[int, int]] = []
    for pair in supplied_links(world):
        reg = world.link_registers.get(pair)
        if reg is None or state[reg] != 0:
            out.append(pair)
    return tuple(out)


def graph_distances(
    sites: Sequence[int],
    links: Iterable[Tuple[int, int]],
) -> Dict[int, Dict[int, Optional[int]]]:
    """Directed hop distances over the given sites; None means unreachable."""
    site_list = list(sites)
    adj: Dict[int, List[int]] = {s: [] for s in site_list}
    for u, v in links:
        if u in adj and v in adj and u != v and v not in adj[u]:
            adj[u].append(v)
    out: Dict[int, Dict[int, Optional[int]]] = {}
    for src in site_list:
        dist: Dict[int, Optional[int]] = {s: None for s in site_list}
        dist[src] = 0
        q: deque[int] = deque([src])
        while q:
            u = q.popleft()
            du = dist[u]
            assert du is not None
            for w in sorted(adj[u]):
                if dist[w] is None:
                    dist[w] = du + 1
                    q.append(w)
        out[src] = dist
    return out


def apply_raw_event(world: World, state: State, event_name: str) -> Optional[State]:
    ev = world.events.get(event_name)
    if ev is None:
        return None
    read_vals = tuple(state[i] for i in ev.reads)
    new_val = ev.rule(read_vals, state[ev.write])
    if new_val is None:
        return None
    out = list(state)
    out[ev.write] = new_val
    return tuple(out)


def expand_action(world: World, label: str) -> Optional[Tuple[str, ...]]:
    """Expand observer protocol label (or raw event) to raw event sequence."""
    if label in world.protocols:
        return world.protocols[label]
    if label in world.events:
        return (label,)
    return None


def apply_action(world: World, state: State, label: str) -> Optional[State]:
    seq = expand_action(world, label)
    if seq is None:
        return None
    cur: Optional[State] = state
    for ev_name in seq:
        if cur is None:
            return None
        cur = apply_raw_event(world, cur, ev_name)
    return cur


def action_cost(world: World, label: str) -> Optional[int]:
    seq = expand_action(world, label)
    if seq is None:
        return None
    return sum(world.events[e].cost for e in seq)


def word_cost(world: World, word: Sequence[str]) -> Optional[int]:
    total = 0
    for label in word:
        c = action_cost(world, label)
        if c is None:
            return None
        total += c
    return total


def observation_projection(state: State, read_sites: Sequence[int]) -> Tuple[Any, ...]:
    return tuple(state[i] for i in read_sites)


def observation_trace(
    world: World,
    state: State,
    word: Sequence[str],
    read_sites: Sequence[int],
) -> Tuple[Tuple[str, Any], ...]:
    """Trace: initial projection, projection after each successful action,
    terminal ('disabled', action) marker if an action is unavailable."""
    st: Optional[State] = state
    trace: List[Tuple[str, Any]] = [("obs", observation_projection(state, read_sites))]
    for label in word:
        if st is None:
            break
        nxt = apply_action(world, st, label)
        if nxt is None:
            trace.append(("disabled", label))
            break
        st = nxt
        trace.append(("obs", observation_projection(st, read_sites)))
    return tuple(trace)


@dataclass
class ObservationEquivalence:
    scope: str  # "all_words" or "up_to_depth"
    depth_cap: Optional[int]
    equivalent: bool
    relation_size: int
    witness_word: Optional[Tuple[str, ...]] = None
    minimal_depth: Optional[int] = None
    left_trace: Optional[Tuple[Tuple[str, Any], ...]] = None
    right_trace: Optional[Tuple[Tuple[str, Any], ...]] = None


def observation_equivalence(
    w1: World,
    s1: State,
    w2: World,
    s2: State,
    read_sites: Sequence[int],
    actions: Optional[Sequence[str]] = None,
    max_depth: Optional[int] = None,
) -> ObservationEquivalence:
    """Exact product-BFS trace equivalence for all finite words (or depth cap).

    The action alphabet is the declared observer alphabet (protocol labels,
    raw event names, or both).  An action missing from one world is treated as
    disabled there (terminal disabled marker).  Equality of enabledness and of
    observed projections on all enabled transitions plus equality of disabled
    cases is exact bisimulation/trace equivalence for these deterministic
    partial systems.
    """
    read_tuple1 = tuple(read_sites)
    read_tuple2 = tuple(read_sites)
    for i in read_tuple1:
        if not (0 <= i < w1.n):
            raise ValueError("read site out of range in world 1")
        if not (0 <= i < w2.n):
            raise ValueError("read site out of range in world 2")
    if actions is None:
        acts = tuple(sorted(set(w1.action_labels()) | set(w2.action_labels())))
    else:
        acts = tuple(sorted(set(actions)))

    obs1 = observation_projection(s1, read_tuple1)
    obs2 = observation_projection(s2, read_tuple2)
    if obs1 != obs2:
        return ObservationEquivalence(
            scope="all_words" if max_depth is None else "up_to_depth",
            depth_cap=max_depth,
            equivalent=False,
            relation_size=0,
            witness_word=(),
            minimal_depth=0,
            left_trace=observation_trace(w1, s1, (), read_tuple1),
            right_trace=observation_trace(w2, s2, (), read_tuple2),
        )

    start = (s1, s2)
    q: deque[Tuple[Tuple[State, State], Tuple[str, ...]]] = deque([(start, ())])
    seen = {start}
    witness: Optional[Tuple[str, ...]] = None
    while q and witness is None:
        (a_state, b_state), word = q.popleft()
        if max_depth is not None and len(word) >= max_depth:
            continue
        for label in acts:
            na = apply_action(w1, a_state, label)
            nb = apply_action(w2, b_state, label)
            if (na is None) != (nb is None):
                witness = word + (label,)
                break
            if na is None and nb is None:
                # Both terminate with the same disabled marker; no continuation.
                continue
            assert na is not None and nb is not None
            if observation_projection(na, read_tuple1) != observation_projection(nb, read_tuple2):
                witness = word + (label,)
                break
            pair = (na, nb)
            if pair not in seen:
                seen.add(pair)
                q.append((pair, word + (label,)))
    if witness is None:
        return ObservationEquivalence(
            scope="all_words" if max_depth is None else "up_to_depth",
            depth_cap=max_depth,
            equivalent=True,
            relation_size=len(seen),
        )
    return ObservationEquivalence(
        scope="all_words" if max_depth is None else "up_to_depth",
        depth_cap=max_depth,
        equivalent=False,
        relation_size=len(seen),
        witness_word=witness,
        minimal_depth=len(witness),
        left_trace=observation_trace(w1, s1, witness, read_tuple1),
        right_trace=observation_trace(w2, s2, witness, read_tuple2),
    )


def equivalence_classes(
    candidates: Sequence[Tuple[World, State, str]],
    read_sites: Sequence[int],
    actions: Sequence[str],
) -> List[List[str]]:
    """Partition labelled candidates into exact all-word observer classes."""
    unassigned = list(range(len(candidates)))
    classes: List[List[str]] = []
    while unassigned:
        i = unassigned[0]
        wi, si, li = candidates[i]
        cls = [li]
        rest = []
        for j in unassigned[1:]:
            wj, sj, lj = candidates[j]
            res = observation_equivalence(wi, si, wj, sj, read_sites, actions)
            if res.equivalent:
                cls.append(lj)
            else:
                rest.append(j)
        classes.append(cls)
        unassigned = rest
    return classes


# ---------------------------------------------------------------------------
# Effective causal geometry (interventionist)
# ---------------------------------------------------------------------------

@dataclass
class InfluenceWitness:
    J: Tuple[int, ...]
    target: int
    influence: bool
    min_hops: Optional[int]
    witness_hops: Optional[Tuple[str, ...]]
    min_cost: Optional[int]
    witness_cost: Optional[Tuple[str, ...]]
    intervention_left_hops: Optional[Dict[int, Any]]
    intervention_right_hops: Optional[Dict[int, Any]]
    intervention_left_cost: Optional[Dict[int, Any]]
    intervention_right_cost: Optional[Dict[int, Any]]


def _variant_state(world: World, base: State, assignment: Dict[int, Any]) -> State:
    out = list(base)
    for site, val in assignment.items():
        if val not in world.domains[site]:
            raise ValueError(f"value {val!r} not in domain of site {site}")
        out[site] = val
    return tuple(out)


def pair_target_search(
    world: World,
    s_left: State,
    s_right: State,
    target: int,
    actions: Sequence[str],
    metric: str = "hops",
) -> Dict[str, Any]:
    """Shortest common action word from two states that separates target values.

    A word is admissible only if every action in it is enabled in both runs
    (same action sequence).  metric='hops' minimises word length; metric='cost'
    minimises declared event cost (tie-break by length, word).
    """
    if s_left[target] != s_right[target]:
        return {"reachable": True, "distance": 0, "word": [], "cost": 0}
    if metric not in ("hops", "cost"):
        raise ValueError("metric must be 'hops' or 'cost'")
    start_pair = (s_left, s_right)
    best: Dict[Tuple[State, State], Tuple[int, int, Tuple[str, ...]]] = {
        start_pair: (0, 0, ())
    }
    heap: List[Tuple[int, int, Tuple[str, ...], Tuple[State, State]]] = [
        (0, 0, (), start_pair)
    ]
    while heap:
        primary, length, word, pair = heappop(heap)
        if best.get(pair) != (primary, length, word):
            continue
        a_state, b_state = pair
        if a_state[target] != b_state[target]:
            return {
                "reachable": True,
                "distance": primary,
                "word": list(word),
                "cost": word_cost(world, word),
            }
        for label in sorted(actions):
            na = apply_raw_event(world, a_state, label)
            nb = apply_raw_event(world, b_state, label)
            if na is None or nb is None:
                continue
            nword = word + (label,)
            if metric == "hops":
                nprimary = length + 1
            else:
                nprimary = primary + world.events[label].cost
            npair = (na, nb)
            key = (nprimary, length + 1, nword)
            prev = best.get(npair)
            if prev is None or key < prev:
                best[npair] = key
                heappush(heap, (nprimary, length + 1, nword, npair))
    return {"reachable": False, "distance": None, "word": None, "cost": None}


def influence_witness(
    world: World,
    state: State,
    J: Sequence[int],
    target: int,
    actions: Optional[Sequence[str]] = None,
) -> InfluenceWitness:
    """Test whether J is an influence set for target and find minimal witnesses."""
    j_tuple = tuple(sorted(J))
    signal = set(world.signal_sites)
    if not j_tuple:
        raise ValueError("intervention set J must be nonempty")
    if target not in signal:
        raise ValueError("target must be a signal site")
    if target in j_tuple:
        raise ValueError("target may not be in J")
    for site in j_tuple:
        if site not in signal:
            raise ValueError("J must be a subset of signal sites")
    acts = tuple(sorted(actions)) if actions is not None else tuple(sorted(world.events))
    for label in acts:
        if label not in world.events:
            raise ValueError("effective schedule actions must be raw events for this study")

    # Enumerate assignments to J (domains are small/finite).
    dom_lists = [tuple(world.domains[site]) for site in j_tuple]
    assignments = [dict(zip(j_tuple, vals)) for vals in product(*dom_lists)]
    best_hops: Optional[Dict[str, Any]] = None
    best_cost: Optional[Dict[str, Any]] = None
    pair_hops: Optional[Tuple[Dict[int, Any], Dict[int, Any]]] = None
    pair_cost: Optional[Tuple[Dict[int, Any], Dict[int, Any]]] = None
    for a_idx, b_idx in combinations(range(len(assignments)), 2):
        a_assignment = assignments[a_idx]
        b_assignment = assignments[b_idx]
        s_left = _variant_state(world, state, a_assignment)
        s_right = _variant_state(world, state, b_assignment)
        res_h = pair_target_search(world, s_left, s_right, target, acts, metric="hops")
        if not res_h["reachable"]:
            continue
        res_c = pair_target_search(world, s_left, s_right, target, acts, metric="cost")
        key_h = (res_h["distance"], tuple(res_h["word"]))
        if best_hops is None or key_h < (best_hops["distance"], tuple(best_hops["word"])):
            best_hops = res_h
            pair_hops = (a_assignment, b_assignment)
        key_c = (res_c["distance"], tuple(res_c["word"]))
        if best_cost is None or key_c < (best_cost["distance"], tuple(best_cost["word"])):
            best_cost = res_c
            pair_cost = (a_assignment, b_assignment)
    if best_hops is None:
        return InfluenceWitness(
            J=j_tuple, target=target, influence=False,
            min_hops=None, witness_hops=None, min_cost=None, witness_cost=None,
            intervention_left_hops=None, intervention_right_hops=None,
            intervention_left_cost=None, intervention_right_cost=None,
        )
    assert best_cost is not None and pair_hops is not None and pair_cost is not None
    return InfluenceWitness(
        J=j_tuple,
        target=target,
        influence=True,
        min_hops=best_hops["distance"],
        witness_hops=tuple(best_hops["word"]),
        min_cost=best_cost["distance"],
        witness_cost=tuple(best_cost["word"]) if best_cost["word"] is not None else None,
        intervention_left_hops=pair_hops[0],
        intervention_right_hops=pair_hops[1],
        intervention_left_cost=pair_cost[0],
        intervention_right_cost=pair_cost[1],
    )


def minimal_influence_sets(
    world: World,
    state: State,
    target: int,
    actions: Optional[Sequence[str]] = None,
) -> List[InfluenceWitness]:
    """Inclusion-minimal intervention sets for target at state."""
    signals = list(world.signal_sites)
    candidates = [s for s in signals if s != target]
    subsets: List[Tuple[int, ...]] = []
    for k in range(1, len(candidates) + 1):
        subsets.extend(combinations(candidates, k))
    kept: List[InfluenceWitness] = []
    kept_sets: List[Tuple[int, ...]] = []
    for J in subsets:
        if any(set(prev) <= set(J) for prev in kept_sets):
            continue
        w = influence_witness(world, state, J, target, actions=actions)
        if w.influence:
            kept.append(w)
            kept_sets.append(J)
    return kept


def effective_geometry(
    world: World,
    state: State,
    actions: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    """Compute pairwise influence distances and minimal influence hyperedges."""
    signals = list(world.signal_sites)
    acts = tuple(sorted(actions)) if actions is not None else tuple(sorted(world.events))
    pairwise_links: List[Tuple[int, int]] = []
    hop_dist: Dict[int, Dict[int, Optional[int]]] = {s: {t: None for t in signals} for s in signals}
    cost_dist: Dict[int, Dict[int, Optional[int]]] = {s: {t: None for t in signals} for s in signals}
    hop_witness: Dict[str, Optional[List[str]]] = {}
    cost_witness: Dict[str, Optional[List[str]]] = {}
    for u in signals:
        hop_dist[u][u] = 0
        cost_dist[u][u] = 0
    for u in signals:
        for v in signals:
            if u == v:
                continue
            w = influence_witness(world, state, (u,), v, actions=acts)
            if w.influence:
                pairwise_links.append((u, v))
                hop_dist[u][v] = w.min_hops
                cost_dist[u][v] = w.min_cost
                hop_witness[f"{u}->{v}"] = list(w.witness_hops) if w.witness_hops else None
                cost_witness[f"{u}->{v}"] = list(w.witness_cost) if w.witness_cost else None
    hyperedges: Dict[int, List[Dict[str, Any]]] = {}
    for v in signals:
        mins = minimal_influence_sets(world, state, v, actions=acts)
        hyperedges[v] = [
            {
                "J": list(w.J),
                "target": w.target,
                "min_hops": w.min_hops,
                "witness_hops": list(w.witness_hops) if w.witness_hops else None,
                "min_cost": w.min_cost,
                "witness_cost": list(w.witness_cost) if w.witness_cost else None,
                "intervention_left_hops": w.intervention_left_hops,
                "intervention_right_hops": w.intervention_right_hops,
                "intervention_left_cost": w.intervention_left_cost,
                "intervention_right_cost": w.intervention_right_cost,
            }
            for w in mins
        ]
    joint_only_targets = [
        v for v in signals
        if hyperedges[v] and all(len(h["J"]) > 1 for h in hyperedges[v])
    ]
    return {
        "actions": list(acts),
        "signal_sites": signals,
        "pairwise_links": [list(p) for p in sorted(pairwise_links)],
        "distance_hops": hop_dist,
        "distance_cost": cost_dist,
        "witness_hops": hop_witness,
        "witness_cost": cost_witness,
        "minimal_influence_sets": {str(k): v for k, v in hyperedges.items()},
        "joint_only_targets": joint_only_targets,
    }


# ---------------------------------------------------------------------------
# Representation relabeling
# ---------------------------------------------------------------------------

def relabel_world(world: World, perm: Sequence[int]) -> World:
    """Return an isomorphic copy under site permutation perm[old] = new."""
    if len(perm) != world.n or sorted(perm) != list(range(world.n)):
        raise ValueError("perm must be a permutation of range(n)")
    p = tuple(perm)
    new_events: Dict[str, Event] = {}
    for name, ev in world.events.items():
        new_events[name] = Event(
            name=name,
            reads=tuple(p[r] for r in ev.reads),
            write=p[ev.write],
            rule=ev.rule,
            cost=ev.cost,
            description=ev.description,
        )
    new_initial = [None] * world.n
    new_domains = [None] * world.n
    for old in range(world.n):
        new_initial[p[old]] = world.initial[old]
        new_domains[p[old]] = world.domains[old]
    new_potential = tuple(sorted((p[u], p[v]) for u, v in (world.potential_links or ())))
    new_regs = {(p[u], p[v]): p[reg] for (u, v), reg in world.link_registers.items()}
    new_signal = tuple(sorted(p[s] for s in world.signal_sites))
    return World(
        name=world.name + "_relabeled",
        n=world.n,
        initial=tuple(new_initial),
        events=new_events,
        signal_sites=new_signal,
        protocols=dict(world.protocols),
        potential_links=new_potential,
        link_registers=new_regs,
        domains=tuple(new_domains),
        description=world.description + " (relabeled)",
    )


def permute_state(state: State, perm: Sequence[int]) -> State:
    """Map a state under site permutation perm[old] = new."""
    out = [None] * len(state)
    for old, val in enumerate(state):
        out[perm[old]] = val
    return tuple(out)


def matrix_to_lists(
    matrix: Dict[int, Dict[int, Optional[int]]],
    sites: Sequence[int],
) -> List[List[Optional[int]]]:
    return [[matrix[s][t] for t in sites] for s in sites]
