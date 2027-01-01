"""Lane C team 1: symmetric self-maintaining causal-fabric world.

Finite local-event world in which pathways (active edge registers) and the
active nodes they connect are created and maintained through the operations
they enable, with local decay/unavailability unless maintained.

Design contrasts with the (read-only) Stage-1 adaptive topology-register model:

* No privileged node 0 and no i<j activation orientation.  The supplied
  potential interaction index may be any undirected pair set P (complete,
  ring, path, disconnected); every event rule is S_n-equivariant, every
  potential pair has both conduct directions with the same symmetric rule,
  and ``grow`` is the symmetric XOR boundary rule.
* Supplied potential connectivity P is explicitly separate from generated
  connectivity: E(s) = {pair in P : edge register > 0}.  All edge registers
  start unavailable (0); generated connectivity is the active-register set.
* Local decay/unavailability is explicit: node decay 1->0, edge decay
  k->k-1; an edge at 0 is unavailable.  Maintenance is not free: ``renew``
  (both endpoints active) restores an existing interior pathway to its
  maximum lifetime; ``grow`` (exactly one endpoint active) creates only a
  boundary pathway with lifetime 1; ``conduct`` (active source, inactive
  target, pathway >0) activates the target.  A boundary pathway cannot be
  renewed; it must either enable ``conduct`` (converting the boundary into an
  interior pathway) or locally decay away.
* Circular maintenance closure: active nodes enable ``renew`` that maintains
  the pathway; the pathway enables ``conduct`` that reactivates decayed
  nodes.  No instantaneous cycle or global coordinator is used: every event
  reads a declared local tuple and writes exactly one site.
"""
from __future__ import annotations

import itertools
import sys
from collections import deque
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[4]
AUTONOMY_BASE = ROOT / "experiments" / "autonomous_organization"
for _p in (str(ROOT), str(AUTONOMY_BASE)):
    if _p not in sys.path:
        sys.path.append(_p)

from autonomy_core import AutonomyEvent, AutonomyWorld, apply_event, shortest_to_goal  # noqa: E402

NODE_ALPHABET = (0, 1)


def pairs_for(n: int, kind: str) -> Tuple[Tuple[int, int], ...]:
    if kind == "complete":
        return tuple((i, j) for i in range(n) for j in range(i + 1, n))
    if kind == "ring":
        out = {(i, (i + 1) % n) for i in range(n)}
        return tuple(sorted((min(a, b), max(a, b)) for a, b in out))
    if kind == "path":
        return tuple((i, i + 1) for i in range(n - 1))
    if kind == "two_pairs":
        if n != 4:
            raise ValueError("two_pairs defined for n=4")
        return ((0, 1), (2, 3))
    raise ValueError(kind)


class EdgeIndex:
    def __init__(self, n: int, pairs: Sequence[Tuple[int, int]]):
        self.n = n
        self.pairs = tuple(pairs)
        self.edge_site = {pair: n + k for k, pair in enumerate(self.pairs)}
        self.pair_of_site = {n + k: pair for k, pair in enumerate(self.pairs)}

    def __len__(self) -> int:
        return len(self.pairs)

    def edge(self, i: int, j: int) -> int:
        pair = (min(i, j), max(i, j))
        return self.edge_site[pair]


def pair_label(i: int, j: int) -> str:
    a, b = min(i, j), max(i, j)
    return f"{a}{b}"


def single_seed_state(n: int, pairs: Sequence[Tuple[int, int]], seed: int) -> Tuple[int, ...]:
    total = n + len(pairs)
    state = [0] * total
    state[seed] = 1
    return tuple(state)


def all_inactive_state(n: int, pairs: Sequence[Tuple[int, int]]) -> Tuple[int, ...]:
    return (0,) * (n + len(pairs))


def build_world(
    n: int = 4,
    kind: str = "complete",
    L: int = 2,
    allow_grow: bool = True,
    grow_mode: str = "xor",
    allow_conduct: bool = True,
    allow_renew: bool = True,
    allow_node_decay: bool = True,
    allow_edge_decay: bool = True,
    initial: Optional[Tuple[int, ...]] = None,
    seed: int = 0,
) -> AutonomyWorld:
    """Build the symmetric symmetric-boundary / decay-maintenance world."""
    pairs = pairs_for(n, kind)
    idx = EdgeIndex(n, pairs)
    events: Dict[str, AutonomyEvent] = {}

    for i, j in pairs:
        es = idx.edge_site[(i, j)]
        label = pair_label(i, j)

        def grow_rule(reads: Tuple[int, ...], old: int, mode: str = grow_mode) -> Optional[int]:
            if not allow_grow:
                return None
            ai, aj, e = int(reads[0]), int(reads[1]), int(old)
            if e != 0:
                return None
            active = ai + aj
            if mode == "xor":
                cond = active == 1
            elif mode == "both":
                cond = active == 2
            elif mode == "at_least_one":
                cond = active >= 1
            else:
                raise ValueError(mode)
            return 1 if cond else None

        events[f"grow_{label}"] = AutonomyEvent(
            f"grow_{label}",
            (i, j, es),
            es,
            grow_rule,
            "symmetric boundary pathway creation: XOR active endpoints + edge absent -> lifetime 1",
        )

        def conduct_rule(reads: Tuple[int, ...], old: int) -> Optional[int]:
            if not allow_conduct:
                return None
            source, target, e = int(reads[0]), int(reads[1]), int(reads[2])
            if source == 1 and target == 0 and e > 0:
                return 1
            return None

        for a, b in ((i, j), (j, i)):
            events[f"conduct_{a}_to_{b}"] = AutonomyEvent(
                f"conduct_{a}_to_{b}",
                (a, b, es),
                b,
                conduct_rule,
                "pathway-enabled activation: active source + inactive target + active pathway -> target active",
            )

        def renew_rule(reads: Tuple[int, ...], old: int) -> Optional[int]:
            if not allow_renew:
                return None
            ai, aj, e = int(reads[0]), int(reads[1]), int(old)
            if ai == 1 and aj == 1 and 1 <= e < L:
                return L
            return None

        events[f"renew_{label}"] = AutonomyEvent(
            f"renew_{label}",
            (i, j, es),
            es,
            renew_rule,
            "interior-pathway maintenance by its active endpoints: both active + 0<lifetime<L -> L",
        )

        def decay_edge_rule(reads: Tuple[int, ...], old: int) -> Optional[int]:
            if not allow_edge_decay:
                return None
            return int(old) - 1 if int(old) > 0 else None

        events[f"decay_edge_{label}"] = AutonomyEvent(
            f"decay_edge_{label}",
            (es,),
            es,
            decay_edge_rule,
            "local edge decay/unavailability: lifetime k>0 -> k-1",
        )

    for i in range(n):
        def decay_node_rule(reads: Tuple[int, ...], old: int) -> Optional[int]:
            if not allow_node_decay:
                return None
            return 0 if int(old) == 1 else None

        events[f"decay_node_{i}"] = AutonomyEvent(
            f"decay_node_{i}",
            (i,),
            i,
            decay_node_rule,
            "local node decay: active -> inactive",
        )

    if initial is None:
        initial = single_seed_state(n, pairs, seed)
    neighbors: List[Tuple[int, ...]] = []
    for i in range(n):
        adj = []
        for a, b in pairs:
            if a == i:
                adj.append(b)
            elif b == i:
                adj.append(a)
        neighbors.append(tuple(sorted(adj)))
    for _ in pairs:
        neighbors.append(())
    world = AutonomyWorld(
        n=n + len(pairs),
        initial=tuple(initial),
        events=events,
        neighbors=tuple(neighbors),
        description=(
            f"symmetric self-maintaining fabric n={n} potential={kind} L={L} "
            f"allow_grow={allow_grow} grow_mode={grow_mode} allow_conduct={allow_conduct} "
            f"allow_renew={allow_renew} allow_node_decay={allow_node_decay} "
            f"allow_edge_decay={allow_edge_decay}"
        ),
    )
    # Explicit non-transition metadata (never used by event rules).
    world._n_nodes = n  # type: ignore[attr-defined]
    world._pairs = pairs  # type: ignore[attr-defined]
    world.L = L  # type: ignore[attr-defined]
    world.potential_kind = kind  # type: ignore[attr-defined]
    return world


def state_layout(world: AutonomyWorld) -> Tuple[int, Tuple[Tuple[int, int], ...]]:
    return world._n_nodes, world._pairs  # type: ignore[attr-defined]


def active_nodes(state: Sequence[int], n: int) -> Tuple[int, ...]:
    return tuple(i for i in range(n) if state[i] == 1)


def edge_map(state: Sequence[int], n: int, pairs: Sequence[Tuple[int, int]]) -> Dict[Tuple[int, int], int]:
    return {pair: int(state[n + k]) for k, pair in enumerate(pairs)}


def active_edges(state: Sequence[int], n: int, pairs: Sequence[Tuple[int, int]]) -> Tuple[Tuple[int, int], ...]:
    return tuple(p for p, v in edge_map(state, n, pairs).items() if v > 0)


def boundary_edges(state: Sequence[int], n: int, pairs: Sequence[Tuple[int, int]]) -> Tuple[Tuple[int, int], ...]:
    out = []
    for p, v in edge_map(state, n, pairs).items():
        if v > 0 and state[p[0]] + state[p[1]] == 1:
            out.append(p)
    return tuple(out)


def orphan_edges(state: Sequence[int], n: int, pairs: Sequence[Tuple[int, int]]) -> Tuple[Tuple[int, int], ...]:
    out = []
    for p, v in edge_map(state, n, pairs).items():
        if v > 0 and state[p[0]] + state[p[1]] == 0:
            out.append(p)
    return tuple(out)


def interior_edges(state: Sequence[int], n: int, pairs: Sequence[Tuple[int, int]]) -> Tuple[Tuple[int, int], ...]:
    out = []
    for p, v in edge_map(state, n, pairs).items():
        if v > 0 and state[p[0]] == 1 and state[p[1]] == 1:
            out.append(p)
    return tuple(out)


def _connected_on(nodes: Sequence[int], edges: Sequence[Tuple[int, int]]) -> bool:
    nodes = list(nodes)
    if not nodes:
        return False
    if len(nodes) == 1:
        return True
    adj: Dict[int, set] = {i: set() for i in nodes}
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    seen = {nodes[0]}
    stack = [nodes[0]]
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return len(seen) == len(nodes)


def collective(state: Sequence[int], n: int, pairs: Sequence[Tuple[int, int]]) -> bool:
    """At least two active nodes connected by active interior pathways."""
    A = active_nodes(state, n)
    return len(A) >= 2 and _connected_on(A, interior_edges(state, n, pairs))


def closed_collective(state: Sequence[int], n: int, pairs: Sequence[Tuple[int, int]]) -> bool:
    """Collective with no active boundary or orphan pathway (closed support)."""
    return (
        collective(state, n, pairs)
        and not boundary_edges(state, n, pairs)
        and not orphan_edges(state, n, pairs)
    )


def cycle_core(state: Sequence[int], n: int, pairs: Sequence[Tuple[int, int]]) -> bool:
    """Closed collective in which every active node has interior degree >= 2."""
    if not closed_collective(state, n, pairs):
        return False
    deg = {i: 0 for i in active_nodes(state, n)}
    for a, b in interior_edges(state, n, pairs):
        deg[a] += 1
        deg[b] += 1
    return all(v >= 2 for v in deg.values())


def classify_damage(name: str) -> str:
    if name.startswith("decay_node_"):
        return "node_decay"
    if name.startswith("decay_edge_"):
        return "edge_decay"
    return "other"


def constructive_actions(world: AutonomyWorld) -> Tuple[str, ...]:
    return tuple(sorted(a for a in world.actions() if not a.startswith("decay_")))


def all_actions(world: AutonomyWorld) -> Tuple[str, ...]:
    return world.actions()


def all_states(world: AutonomyWorld, n: int, pairs: Sequence[Tuple[int, int]], L: int) -> List[Tuple[int, ...]]:
    out: List[Tuple[int, ...]] = []
    node_vals = list(itertools.product(NODE_ALPHABET, repeat=n))
    edge_vals = list(itertools.product(range(L + 1), repeat=len(pairs)))
    for a in node_vals:
        for e in edge_vals:
            out.append(tuple(a) + tuple(e))
    return out


def enumerate_goal_states(
    world: AutonomyWorld, goal_fn, L: int
) -> List[Tuple[int, ...]]:
    n, pairs = state_layout(world)
    return [s for s in all_states(world, n, pairs, L) if goal_fn(s)]


def reverse_bfs_distances(
    world: AutonomyWorld,
    goal_states: Iterable[Tuple[int, ...]],
    actions: Optional[Sequence[str]] = None,
) -> Dict[Tuple[int, ...], int]:
    """Exact minimal event count to any goal state via reverse BFS."""
    acts = tuple(actions) if actions is not None else world.actions()
    n, pairs = state_layout(world)
    L = world.L  # type: ignore[attr-defined]
    states = all_states(world, n, pairs, L)
    rev: Dict[Tuple[int, ...], set] = {}
    for st in states:
        for a in acts:
            nxt = apply_event(world, st, a)
            if nxt is not None and nxt != st:
                rev.setdefault(nxt, set()).add(st)
    dist: Dict[Tuple[int, ...], int] = {}
    q: deque = deque()
    for g in goal_states:
        if g not in dist:
            dist[g] = 0
            q.append(g)
    while q:
        st = q.popleft()
        nd = dist[st] + 1
        for prev in rev.get(st, ()):
            if prev not in dist:
                dist[prev] = nd
                q.append(prev)
    return dist


def make_predicates(n: int, pairs: Sequence[Tuple[int, int]]):
    return {
        "collective": lambda s: collective(s, n, pairs),
        "closed_collective": lambda s: closed_collective(s, n, pairs),
        "cycle_core": lambda s: cycle_core(s, n, pairs),
    }


def reachable_states(
    world: AutonomyWorld, start: Tuple[int, ...], actions: Optional[Sequence[str]] = None
) -> Dict[Tuple[int, ...], int]:
    acts = tuple(actions) if actions is not None else world.actions()
    dist: Dict[Tuple[int, ...], int] = {start: 0}
    q = deque([start])
    while q:
        st = q.popleft()
        d = dist[st]
        for a in acts:
            nxt = apply_event(world, st, a)
            if nxt is not None and nxt not in dist:
                dist[nxt] = d + 1
                q.append(nxt)
    return dist


def reachable_goal_summary(
    world: AutonomyWorld, start: Tuple[int, ...], goal_fn, actions: Optional[Sequence[str]] = None
) -> Dict[str, Any]:
    dist = reachable_states(world, start, actions)
    goal_states = [s for s, d in dist.items() if goal_fn(s)]
    best_d = min((dist[s] for s in goal_states), default=None)
    # BFS order in dist is insertion order; reconstruct a witness with a fresh BFS
    witness = None
    if best_d is not None:
        res = shortest_to_goal(world, start, goal_fn, actions=actions)
        witness = res["witness"]
        best_d = res["min_events"]
    return {
        "reachable_states": len(dist),
        "reachable_goal_states": len(goal_states),
        "min_events": best_d,
        "witness": witness,
    }


def damage_analysis(
    world: AutonomyWorld,
    start_states: Sequence[Tuple[int, ...]],
    goal_fn,
    constructive_only: bool = True,
) -> Dict[str, Any]:
    """Exact all-reachable goal-state single-active-site-decay repair analysis.

    For every goal state reachable from ``start_states`` under all actions and
    every local decay event whose site is active in that goal state, compute
    the exact minimum number of repair events (constructive actions only when
    ``constructive_only`` else all actions) to any goal state via reverse BFS.
    """
    acts = constructive_actions(world) if constructive_only else world.actions()
    goal_states = enumerate_goal_states(world, goal_fn, world.L)  # type: ignore[attr-defined]
    dist = reverse_bfs_distances(world, goal_states, acts)
    reachable: Dict[Tuple[int, ...], int] = {}
    for start in start_states:
        for st, d in reachable_states(world, start).items():
            if st not in reachable or d < reachable[st]:
                reachable[st] = d
    reach_goal = sorted(s for s in reachable if goal_fn(s))
    total = 0
    hist: Dict[str, int] = {}
    by_type: Dict[str, Dict[str, int]] = {}
    cases: List[Dict[str, Any]] = []
    for g in reach_goal:
        n, pairs = state_layout(world)
        events: List[Tuple[str, Tuple[int, ...]]] = []
        for i in active_nodes(g, n):
            name = f"decay_node_{i}"
            if name in world.events:
                damaged = apply_event(world, g, name)
                if damaged is not None:
                    events.append((name, damaged))
        for p, v in edge_map(g, n, pairs).items():
            if v > 0:
                name = f"decay_edge_{pair_label(*p)}"
                if name in world.events:
                    damaged = apply_event(world, g, name)
                    if damaged is not None:
                        events.append((name, damaged))
        for name, damaged in events:
            total += 1
            d = dist.get(damaged)
            key = "unrecoverable" if d is None else str(d)
            hist[key] = hist.get(key, 0) + 1
            kind = classify_damage(name)
            bt = by_type.setdefault(kind, {})
            bt[key] = bt.get(key, 0) + 1
            if d is not None and d > 1:
                cases.append(
                    {
                        "goal_state": list(g),
                        "damage_event": name,
                        "damaged_state": list(damaged),
                        "repair_min": d,
                    }
                )
    return {
        "definition": (
            "All reachable goal states under all actions; for each active node or "
            "active edge site, apply its local decay event; exact minimum number "
            f"of {'constructive (non-decay) ' if constructive_only else 'any '}"
            "repair events to any goal state by reverse BFS over the full finite "
            "state space (unrecoverable if no such word)."
        ),
        "repair_action_set": list(acts),
        "reachable_states_from_starts": len(reachable),
        "reachable_goal_states": len(reach_goal),
        "full_state_space_size": 2 ** state_layout(world)[0] * (world.L + 1) ** len(state_layout(world)[1]),  # type: ignore[attr-defined]
        "total_cases": total,
        "cost_histogram": {k: hist[k] for k in sorted(hist)},
        "by_damage_type": {k: {kk: vv[kk] for kk in sorted(vv)} for k, vv in sorted(by_type.items())},
        "unrecoverable_cases": hist.get("unrecoverable", 0),
        "cost_gt1_examples": cases[:10],
        "all_cost_le_1": all(
            k in ("0", "1") for k in hist
        ) if total else False,
    }


# ---------------------------------------------------------------------------
# Symmetry, relabeling and comparison analyses
# ---------------------------------------------------------------------------

def _relabel_pair_label(label: str, perm: Dict[int, int]) -> str:
    a, b = int(label[0]), int(label[1])
    x, y = sorted((perm[a], perm[b]))
    return f"{x}{y}"


def relabel_event_name(name: str, perm: Dict[int, int]) -> str:
    if name.startswith("decay_node_"):
        i = int(name[len("decay_node_"):])
        return f"decay_node_{perm[i]}"
    if name.startswith("conduct_"):
        rest = name[len("conduct_"):]
        a_s, b_s = rest.split("_to_")
        return f"conduct_{perm[int(a_s)]}_to_{perm[int(b_s)]}"
    for prefix in ("grow_", "renew_", "decay_edge_"):
        if name.startswith(prefix):
            return prefix + _relabel_pair_label(name[len(prefix):], perm)
    raise ValueError(name)


def relabel_state(
    state: Sequence[int], perm: Dict[int, int], n: int, pairs: Sequence[Tuple[int, int]]
) -> Tuple[int, ...]:
    out = [0] * (n + len(pairs))
    for i in range(n):
        out[perm[i]] = int(state[i])
    site = {(a, b): n + k for k, (a, b) in enumerate(pairs)}
    for k, (a, b) in enumerate(pairs):
        x, y = sorted((perm[a], perm[b]))
        out[site[(x, y)]] = int(state[n + k])
    return tuple(out)


def check_equivariance(
    world: AutonomyWorld, permutations: Sequence[Dict[int, int]]
) -> Dict[str, Any]:
    """Exact check that relabeling states/events commutes with every transition."""
    n, pairs = state_layout(world)
    L = world.L  # type: ignore[attr-defined]
    acts = set(world.actions())
    states = all_states(world, n, pairs, L)
    rows = []
    total_checks = 0
    mismatches = 0
    for perm in permutations:
        mapped = {a: relabel_event_name(a, perm) for a in acts}
        set_closed = set(mapped.values()) == acts
        state_relabel = {s: relabel_state(s, perm, n, pairs) for s in states}
        perm_mismatch = 0
        for s in states:
            ps = state_relabel[s]
            for a in acts:
                total_checks += 1
                nxt = apply_event(world, s, a)
                pnxt = apply_event(world, ps, mapped[a])
                if (nxt is None) != (pnxt is None):
                    perm_mismatch += 1
                    continue
                if nxt is not None and state_relabel[nxt] != pnxt:
                    perm_mismatch += 1
        mismatches += perm_mismatch
        rows.append(
            {
                "permutation": {str(k): v for k, v in sorted(perm.items())},
                "event_set_closed": set_closed,
                "state_action_checks": len(states) * len(acts),
                "mismatches": perm_mismatch,
            }
        )
    return {
        "definition": (
            "For each checked site permutation pi, relabeling state and event name "
            "commutes with every enabled transition on the full finite state space; "
            "event set is closed under pi; no index is privileged."
        ),
        "permutations_checked": len(permutations),
        "total_state_action_checks": total_checks,
        "mismatches": mismatches,
        "all_permutations_equivariant": mismatches == 0
        and all(r["event_set_closed"] for r in rows)
        and len(permutations) > 0,
        "rows": rows,
    }


def permutation_generators(n: int) -> List[Dict[int, int]]:
    """Adjacent transpositions generate S_n."""
    out: List[Dict[int, int]] = []
    for k in range(n - 1):
        perm = {i: i for i in range(n)}
        perm[k], perm[k + 1] = k + 1, k
        out.append(perm)
    return out


def all_permutations(n: int) -> List[Dict[int, int]]:
    return [dict(zip(range(n), p)) for p in itertools.permutations(range(n))]


def run_prefix_checked(
    world: AutonomyWorld, start: Tuple[int, ...], prefix: Sequence[str]
) -> Dict[str, Any]:
    cur: Optional[Tuple[int, ...]] = tuple(start)
    steps = []
    all_enabled = True
    for a in prefix:
        if cur is None:
            all_enabled = False
            break
        nxt = apply_event(world, cur, a)
        if nxt is None:
            all_enabled = False
            cur = None
            break
        cur = nxt
        steps.append({"event": a, "state": list(cur)})
    return {"prefix": list(prefix), "all_enabled": all_enabled, "post_state": list(cur) if cur is not None else None, "steps": steps}


def state_summary(state: Sequence[int], n: int, pairs: Sequence[Tuple[int, int]]) -> Dict[str, Any]:
    e = edge_map(state, n, pairs)
    return {
        "active_nodes": list(active_nodes(state, n)),
        "active_edges": [pair_label(*p) for p, v in e.items() if v > 0],
        "edge_lifetimes": {pair_label(*p): v for p, v in e.items()},
        "boundary_edges": [pair_label(*p) for p in boundary_edges(state, n, pairs)],
        "orphan_edges": [pair_label(*p) for p in orphan_edges(state, n, pairs)],
        "interior_edges": [pair_label(*p) for p in interior_edges(state, n, pairs)],
        "collective": collective(state, n, pairs),
        "closed_collective": closed_collective(state, n, pairs),
        "cycle_core": cycle_core(state, n, pairs),
    }


def constructive_shortest(
    world: AutonomyWorld, start: Tuple[int, ...], goal_fn, include_decay: bool = False
) -> Dict[str, Any]:
    acts = world.actions() if include_decay else constructive_actions(world)
    return shortest_to_goal(world, start, goal_fn, actions=acts, max_states=300000)


def equal_cost_prefix_control(
    world: AutonomyWorld,
    start: Tuple[int, ...],
    goal_fn,
    retained_prefix: Sequence[str],
    altered_prefix: Sequence[str],
    matched_total_budget: int,
) -> Dict[str, Any]:
    """Exact equal-prefix-cost retained-vs-altered control."""
    r = run_prefix_checked(world, start, retained_prefix)
    d = run_prefix_checked(world, start, altered_prefix)
    n, pairs = state_layout(world)
    r_post = tuple(r["post_state"]) if r["post_state"] is not None else None
    d_post = tuple(d["post_state"]) if d["post_state"] is not None else None
    r_res = constructive_shortest(world, r_post, goal_fn) if r_post is not None else None
    d_res = constructive_shortest(world, d_post, goal_fn) if d_post is not None else None
    r_min = None if r_res is None else r_res["min_events"]
    d_min = None if d_res is None else d_res["min_events"]
    r_total = None if r_min is None else len(retained_prefix) + r_min
    d_total = None if d_min is None else len(altered_prefix) + d_min
    remaining = matched_total_budget - len(retained_prefix)
    return {
        "definition": (
            "Two prefixes of equal event cost from identical initial state; retained "
            "prefix creates/uses the pathway, altered prefix spends the same events to "
            "locally decay/remove it. Exact constructive distance to goal from each "
            "post-prefix state; success at matched total budget = prefix cost + "
            "remaining constructive events <= matched budget."
        ),
        "equal_prefix_cost": len(retained_prefix) == len(altered_prefix),
        "prefix_cost": len(retained_prefix),
        "matched_total_budget": matched_total_budget,
        "retained": {
            **{k: r[k] for k in ("prefix", "all_enabled")},
            "post_state": r["post_state"],
            "post_summary": state_summary(r_post, n, pairs) if r_post is not None else None,
            "constructive_min_to_goal": r_min,
            "constructive_witness": None if r_res is None else r_res["witness"],
            "total_min_from_start": r_total,
            "success_at_matched_budget": bool(
                r_min is not None and r_min <= remaining
            ),
        },
        "altered": {
            **{k: d[k] for k in ("prefix", "all_enabled")},
            "post_state": d["post_state"],
            "post_summary": state_summary(d_post, n, pairs) if d_post is not None else None,
            "constructive_min_to_goal": d_min,
            "constructive_witness": None if d_res is None else d_res["witness"],
            "total_min_from_start": d_total,
            "success_at_matched_budget": bool(
                d_min is not None and d_min <= remaining
            ),
        },
        "retained_post_goal": bool(r_post is not None and goal_fn(r_post)),
        "altered_post_goal": bool(d_post is not None and goal_fn(d_post)),
    }


def uniform_enabled_horizon_probability(
    world: AutonomyWorld,
    start: Tuple[int, ...],
    goal_fn,
    horizons: Sequence[int],
) -> Dict[str, Any]:
    """Exact rational probability of visiting goal within h uniform enabled events.

    At each state, every enabled action is chosen with equal probability.  If
    no action is enabled the state is absorbing.  Exact arithmetic with
    ``fractions.Fraction``; horizon-bounded only (no asymptotic claim).
    """
    from fractions import Fraction

    all_inactive = tuple([0] * world.n)
    # distribution over (state, hit_flag)
    dist: Dict[Tuple[Tuple[int, ...], bool], Fraction] = {(tuple(start), bool(goal_fn(start))): Fraction(1)}
    out_rows = []
    max_h = max(horizons)
    for step in range(1, max_h + 1):
        nxt_dist: Dict[Tuple[Tuple[int, ...], bool], Fraction] = {}
        for (st, hit), p in dist.items():
            enabled = [a for a in world.actions() if apply_event(world, st, a) is not None]
            if not enabled:
                nxt_dist[(st, hit)] = nxt_dist.get((st, hit), Fraction(0)) + p
                continue
            share = p / len(enabled)
            for a in enabled:
                ns = apply_event(world, st, a)
                assert ns is not None
                nh = hit or bool(goal_fn(ns))
                nxt_dist[(ns, nh)] = nxt_dist.get((ns, nh), Fraction(0)) + share
        dist = nxt_dist
        if step in horizons:
            hit_prob = sum((p for (st, h), p in dist.items() if h), Fraction(0))
            dead_prob = sum((p for (st, h), p in dist.items() if st == all_inactive), Fraction(0))
            out_rows.append(
                {
                    "horizon": step,
                    "hit_goal_at_or_before_h": {
                        "numerator": hit_prob.numerator,
                        "denominator": hit_prob.denominator,
                        "decimal": float(hit_prob),
                    },
                    "at_all_inactive_state_at_h": {
                        "numerator": dead_prob.numerator,
                        "denominator": dead_prob.denominator,
                        "decimal": float(dead_prob),
                    },
                    "distribution_support_size": len(dist),
                }
            )
    return {
        "definition": (
            "Finite-horizon Markov chain under uniform choice among enabled events; "
            "exact reduced Fraction probabilities; no claim about infinite horizon."
        ),
        "horizons": list(horizons),
        "rows": out_rows,
    }


def repair_from_state(
    world: AutonomyWorld, state: Tuple[int, ...], goal_fn
) -> Dict[str, Any]:
    r = constructive_shortest(world, state, goal_fn)
    f = constructive_shortest(world, state, goal_fn, include_decay=True)
    return {
        "state": list(state),
        "constructive_min": r["min_events"],
        "constructive_witness": r["witness"],
        "constructive_states_explored": r["states_explored"],
        "all_actions_min": f["min_events"],
        "all_actions_witness": f["witness"],
    }


def make_state(
    n: int,
    pairs: Sequence[Tuple[int, int]],
    active_nodes_list: Sequence[int],
    edge_lifetimes: Dict[Tuple[int, int], int],
) -> Tuple[int, ...]:
    st = [0] * (n + len(pairs))
    for i in active_nodes_list:
        st[i] = 1
    for k, (a, b) in enumerate(pairs):
        p = (min(a, b), max(a, b))
        st[n + k] = int(edge_lifetimes.get(p, 0))
    return tuple(st)


def exact_restoration_analysis(
    world: AutonomyWorld, state: Tuple[int, ...], goal_fn
) -> Dict[str, Any]:
    """Every single active-site decay: can constructive events restore exactly ``state``?"""
    n, pairs = state_layout(world)
    events = [f"decay_node_{i}" for i in active_nodes(state, n)]
    events += [
        f"decay_edge_{pair_label(*p)}"
        for p, v in edge_map(state, n, pairs).items()
        if v > 0
    ]
    cases = []
    exact_restored = 0
    to_goal = 0
    for name in events:
        damaged = apply_event(world, state, name)
        assert damaged is not None
        exact = constructive_shortest(world, damaged, lambda s, t=state: s == t)
        goal = constructive_shortest(world, damaged, goal_fn)
        ex_d = exact["min_events"]
        g_d = goal["min_events"]
        if ex_d is not None:
            exact_restored += 1
        if g_d is not None:
            to_goal += 1
        cases.append(
            {
                "damage_event": name,
                "exact_restore_min": ex_d,
                "exact_restore_witness": exact["witness"],
                "goal_min": g_d,
                "goal_witness": goal["witness"],
            }
        )
    return {
        "state": list(state),
        "state_summary": state_summary(state, n, pairs),
        "total_cases": len(events),
        "exact_restore_cases": exact_restored,
        "goal_reachable_cases": to_goal,
        "cases": cases,
    }


def burst_analysis(
    world: AutonomyWorld, state: Tuple[int, ...], goal_fn, max_k: int = 8
) -> Dict[str, Any]:
    """Apply distinct-site single decays of size k simultaneously; exact repair."""
    n, pairs = state_layout(world)
    site_events: List[Tuple[str, str]] = []
    for i in active_nodes(state, n):
        site_events.append((f"node_{i}", f"decay_node_{i}"))
    for p, v in edge_map(state, n, pairs).items():
        if v > 0:
            site_events.append((f"edge_{pair_label(*p)}", f"decay_edge_{pair_label(*p)}"))
    # reverse distances for exact target goal
    goal_states = enumerate_goal_states(world, goal_fn, world.L)  # type: ignore[attr-defined]
    dist = reverse_bfs_distances(world, goal_states, constructive_actions(world))
    rows = []
    for k in range(1, min(max_k, len(site_events)) + 1):
        total = 0
        rec = 0
        unrec = 0
        cost_hist: Dict[str, int] = {}
        unrec_examples: List[Any] = []
        for combo in itertools.combinations(site_events, k):
            st = state
            for _, ev in combo:
                st2 = apply_event(world, st, ev)
                assert st2 is not None
                st = st2
            total += 1
            d = dist.get(st)
            if d is None:
                unrec += 1
                if len(unrec_examples) < 2:
                    unrec_examples.append([ev for _, ev in combo])
            else:
                rec += 1
                key = str(d)
                cost_hist[key] = cost_hist.get(key, 0) + 1
        rows.append(
            {
                "k": k,
                "cases": total,
                "recoverable": rec,
                "unrecoverable": unrec,
                "cost_histogram": {k2: cost_hist[k2] for k2 in sorted(cost_hist)},
                "unrecoverable_examples": unrec_examples,
            }
        )
    return {
        "definition": (
            "For each subset of k distinct active sites (nodes and active edges), "
            "apply their local decay events simultaneously; exact constructive "
            "distance to any goal state via reverse BFS."
        ),
        "active_sites": [name for name, _ in site_events],
        "rows": rows,
    }


def repeated_edge_decay_check(
    world: AutonomyWorld, state: Tuple[int, ...], pair: Tuple[int, int], goal_fn
) -> Dict[str, Any]:
    """Apply repeated local decay to one edge until unavailable; exact repair."""
    name = f"decay_edge_{pair_label(*pair)}"
    cur = state
    n, pairs = state_layout(world)
    L = world.L  # type: ignore[attr-defined]
    target_probe = L + 1
    steps = []
    for k in range(1, target_probe + 1):
        nxt = apply_event(world, cur, name)
        if nxt is None:
            break
        cur = nxt
        res = constructive_shortest(world, cur, goal_fn)
        steps.append(
            {
                "decays": k,
                "state": list(cur),
                "summary": state_summary(cur, n, pairs),
                "constructive_min_to_goal": res["min_events"],
                "witness": res["witness"],
            }
        )
    return {"edge": pair_label(*pair), "steps": steps}


def rule_ablation_study(n: int = 4, kind: str = "complete", L: int = 2) -> Dict[str, Any]:
    variants = [
        ("base", {}),
        ("no_grow", {"allow_grow": False}),
        ("no_conduct", {"allow_conduct": False}),
        ("no_renew", {"allow_renew": False}),
        ("grow_both_active", {"grow_mode": "both"}),
        ("no_node_decay", {"allow_node_decay": False}),
        ("no_edge_decay", {"allow_edge_decay": False}),
        ("no_decay", {"allow_node_decay": False, "allow_edge_decay": False}),
    ]
    out = {}
    for label, kw in variants:
        w = build_world(n=n, kind=kind, L=L, **kw)
        nn, pairs = state_layout(w)
        goal = lambda s, nn=nn, pairs=pairs: closed_collective(s, nn, pairs)
        reach = reachable_goal_summary(w, w.initial, goal)
        dmg = damage_analysis(w, [w.initial], goal, constructive_only=True)
        out[label] = {
            "params": kw,
            "actions": len(w.actions()),
            "constructive_actions": len(constructive_actions(w)),
            "reachable_states": reach["reachable_states"],
            "reachable_goal_states": reach["reachable_goal_states"],
            "min_events_to_goal": reach["min_events"],
            "witness": reach["witness"],
            "single_damage_cases": dmg["total_cases"],
            "damage_cost_histogram": dmg["cost_histogram"],
            "damage_unrecoverable": dmg["unrecoverable_cases"],
        }
    return {
        "definition": (
            "One rule condition changed at a time; same n, supplied potential P, "
            "initial single seed, L, event budget and constructive repair protocol."
        ),
        "n": n,
        "potential": kind,
        "L": L,
        "variants": out,
    }


def potential_connectivity_study(n: int = 4, L: int = 2) -> Dict[str, Any]:
    kinds = ["complete", "ring", "path", "two_pairs"]
    out = {}
    for kind in kinds:
        w = build_world(n=n, kind=kind, L=L)
        nn, pairs = state_layout(w)
        goal = lambda s, nn=nn, pairs=pairs: closed_collective(s, nn, pairs)
        reach = reachable_goal_summary(w, w.initial, goal)
        dmg = damage_analysis(w, [w.initial], goal, constructive_only=True)
        goals = enumerate_goal_states(w, goal, L)
        max_active_in_goal = max(
            (sum(1 for i in range(nn) if g[i] == 1) for g in goals), default=0
        )
        # Identical damaged state: active nodes {0,1}, no generated edges.
        damaged = make_state(nn, pairs, [0, 1], {})
        rep = repair_from_state(w, damaged, goal)
        out[kind] = {
            "supplied_potential_pairs": [pair_label(*p) for p in pairs],
            "supplied_potential_pair_count": len(pairs),
            "full_state_space_size": 2 ** nn * (L + 1) ** len(pairs),
            "actions": len(w.actions()),
            "reachable_states": reach["reachable_states"],
            "reachable_goal_states": reach["reachable_goal_states"],
            "min_events_to_goal": reach["min_events"],
            "witness": reach["witness"],
            "max_active_nodes_in_any_closed_collective": max_active_in_goal,
            "single_damage_cases": dmg["total_cases"],
            "damage_cost_histogram": dmg["cost_histogram"],
            "damage_unrecoverable": dmg["unrecoverable_cases"],
            "identical_damaged_state_active_01_no_edges": {
                "state": list(damaged),
                "constructive_min": rep["constructive_min"],
                "constructive_witness": rep["constructive_witness"],
                "all_actions_min": rep["all_actions_min"],
                "all_actions_witness": rep["all_actions_witness"],
            },
        }
    return {
        "definition": (
            "Same symmetric local rules, n=4, L=2, single seed, and identical "
            "damaged state (active nodes {0,1}, no generated edge registers); only "
            "the supplied potential pair set differs. Supplied potential pairs and "
            "generated active edges are reported separately."
        ),
        "n": n,
        "L": L,
        "kinds": out,
    }


def seed_symmetry_study(n: int = 4, kind: str = "complete", L: int = 2) -> Dict[str, Any]:
    w0 = build_world(n=n, kind=kind, L=L)
    nn, pairs = state_layout(w0)
    goal = lambda s: closed_collective(s, nn, pairs)
    rows = []
    for seed in range(n):
        w = build_world(n=n, kind=kind, L=L, seed=seed)
        reach = reachable_goal_summary(w, w.initial, goal)
        rows.append(
            {
                "seed": seed,
                "reachable_states": reach["reachable_states"],
                "reachable_goal_states": reach["reachable_goal_states"],
                "min_events_to_goal": reach["min_events"],
                "witness": reach["witness"],
            }
        )
    sig = {
        (r["reachable_states"], r["reachable_goal_states"], r["min_events_to_goal"])
        for r in rows
    }
    # Explicit relabeling isomorphism seed0 -> seed k on a witness.
    iso = []
    for seed in range(n):
        perm = {i: i for i in range(n)}
        perm[0], perm[seed] = seed, 0
        w_seed = build_world(n=n, kind=kind, L=L, seed=seed)
        w0_witness_state = w0.initial
        relabelled = relabel_state(w0_witness_state, perm, nn, pairs)
        iso.append(
            {
                "seed": seed,
                "relabeled_seed0_initial_equals_seed_initial": relabelled == w_seed.initial,
            }
        )
    return {
        "n": n,
        "potential": kind,
        "L": L,
        "rows": rows,
        "all_seed_profiles_identical": len(sig) == 1,
        "relabeling_isomorphism": iso,
        "all_inactive_dead": {
            "state": list(all_inactive_state(nn, pairs)),
            "enabled_actions": [
                a
                for a in w0.actions()
                if apply_event(w0, all_inactive_state(nn, pairs), a) is not None
            ],
            "reachable_goal_min": reachable_goal_summary(
                w0, all_inactive_state(nn, pairs), goal
            )["min_events"],
        },
    }


def lifetime_sensitivity_study() -> Dict[str, Any]:
    out = {}
    for n, kind in ((3, "complete"), (4, "ring")):
        rows = {}
        for L in (1, 2, 3):
            w = build_world(n=n, kind=kind, L=L)
            nn, pairs = state_layout(w)
            goal = lambda s, nn=nn, pairs=pairs: closed_collective(s, nn, pairs)
            reach = reachable_goal_summary(w, w.initial, goal)
            dmg = damage_analysis(w, [w.initial], goal, constructive_only=True)
            rows[str(L)] = {
                "full_state_space_size": 2 ** nn * (L + 1) ** len(pairs),
                "reachable_goal_states": reach["reachable_goal_states"],
                "min_events_to_goal": reach["min_events"],
                "damage_cost_histogram": dmg["cost_histogram"],
                "damage_unrecoverable": dmg["unrecoverable_cases"],
            }
        out[f"n{n}_{kind}"] = rows
    return {
        "definition": (
            "Lifetime threshold L varied with identical rules, symmetry, potential "
            "connectivity, seed and constructive repair; single-damage histograms."
        ),
        "worlds": out,
    }


def graph_automorphisms(n: int, pairs: Sequence[Tuple[int, int]]) -> List[Dict[int, int]]:
    """All site permutations preserving the supplied potential pair set P."""
    pset = {(min(a, b), max(a, b)) for a, b in pairs}
    out: List[Dict[int, int]] = []
    for perm_tuple in itertools.permutations(range(n)):
        perm = {i: perm_tuple[i] for i in range(n)}
        mapped = {
            (min(perm[a], perm[b]), max(perm[a], perm[b])) for a, b in pset
        }
        if mapped == pset:
            out.append(perm)
    return out


def node_orbits(n: int, perms: Sequence[Dict[int, int]]) -> List[List[int]]:
    seen = set()
    orbits: List[List[int]] = []
    for start in range(n):
        if start in seen:
            continue
        orbit = sorted({p[start] for p in perms})
        # closure under all group elements already since perms is a group
        orbits.append(orbit)
        seen.update(orbit)
    return orbits
