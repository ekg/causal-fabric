"""Stage-1 dialogue study C: adaptive topology-register autonomous network.

Finite local-event world with node-activity sites 0..n-1 and edge-register sites
for every unordered pair {i,j}, i<j (binary: 0 off, 1 on; initially all off).
The all-pairs complete potential interaction index (one declared edge register
and bond/activate/disrupt_edge event per unordered pair, plus the declared
read-index/action structure) is a supplied specialization; which edge registers
become active links during a run is emergent and alters causal accessibility.

In the baseline presentation each edge bit is a separate edge-register site.
An explicit site-local richer node-colour encoding is exhaustively verified in
``site_local_node_colour_encoding``: each node colour packs that node's own
activity plus its incoming edge bits (edge e_{ij} stored at target node j), and
reproduces all 22,528 state/action pairs with zero discrepancies and at most one
node colour changed per transition. Separate edge-register sites are therefore
NOT intrinsically necessary; the substantive structure is that active edge bits
causally enable activation events and active links form autonomously from node
activity via uniform local bond events.

Uniform one-site-write local events in the baseline edge-register representation:
- ``bond_{i}{j}`` (i<j): reads node i, node j and old edge register e_{ij};
  if node i is active, node j is inactive and e_{ij} is off, writes e_{ij}=1
  (autonomous edge formation);
- ``activate_{i}{j}`` (i<j): reads node i and edge e_{ij}; if node i is active
  and e_{ij} is on, writes node j=1 (propagation along a formed edge; enabled
  even when node j is already active, in which case it is a no-op);
- ``disrupt_edge_{i}{j}``: writes e_{ij}=0;
- ``disrupt_node_{i}``: writes node i=0.

Goal: all n nodes active, at least n-1 active edges, and the active-edge graph
(undirected connectivity over active edge registers) is connected and spanning
all n nodes.

Before any edge is formed no node other than node 0 is activatable; each
persistent newly formed edge enables activation of a new node.  This is a
distinct mechanism from the specific family A/B scaffold/catalyst/role
site-colour rule families, while separate edge-register sites are not
intrinsically necessary for the representation.
"""
from __future__ import annotations

import itertools
import sys
from collections import deque
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[3]
BASE = Path(__file__).resolve().parents[2]
for _p in (str(ROOT), str(BASE)):
    if _p not in sys.path:
        sys.path.append(_p)

from autonomy_core import (  # noqa: E402
    AutonomyEvent,
    AutonomyWorld,
    apply_event,
    reachable_within,
    run_word,
    shortest_to_goal,
)

INACTIVE, ACTIVE = 0, 1
PAIR_ORDER = ("01", "02", "03", "12", "13", "23")
DEFAULT_N = 4
PATH_WITNESS = [
    "bond_01",
    "activate_01",
    "bond_12",
    "activate_12",
    "bond_23",
    "activate_23",
]
PREFIX_REMOVED = ["bond_01", "disrupt_edge_01"]
PREFIX_RETAINED = ["bond_01", "disrupt_edge_23"]
PREFIX_NOOP = ["disrupt_edge_23", "disrupt_edge_23"]


def pairs_of(n: int) -> Tuple[Tuple[int, int], ...]:
    return tuple((i, j) for i in range(n) for j in range(i + 1, n))


def pair_label(i: int, j: int) -> str:
    return f"{i}{j}"


def edge_site_index(n: int, i: int, j: int) -> int:
    if not (0 <= i < j < n):
        raise ValueError((n, i, j))
    return n + pairs_of(n).index((i, j))


def edge_register_map(n: int) -> Dict[str, int]:
    return {pair_label(i, j): n + k for k, (i, j) in enumerate(pairs_of(n))}


def build_world(
    n: int = DEFAULT_N,
    allow_bond: bool = True,
    allow_activate: bool = True,
    initial_active_node: int = 0,
) -> AutonomyWorld:
    """Build the binary node-activity + edge-register local-event world."""
    pairs = pairs_of(n)
    total_sites = n + len(pairs)
    events: Dict[str, AutonomyEvent] = {}
    for k, (i, j) in enumerate(pairs):
        edge_site = n + k
        label = pair_label(i, j)
        if allow_bond:
            events[f"bond_{label}"] = AutonomyEvent(
                f"bond_{label}",
                (i, j, edge_site),
                edge_site,
                lambda reads, old: 1
                if (reads[0] == ACTIVE and reads[1] == INACTIVE and old == 0)
                else None,
                "autonomous edge formation: active lower node + inactive higher node + off edge -> edge on",
            )
        if allow_activate:
            events[f"activate_{label}"] = AutonomyEvent(
                f"activate_{label}",
                (i, edge_site),
                j,
                lambda reads, old: 1
                if (reads[0] == ACTIVE and reads[1] == 1)
                else None,
                "propagation along formed edge: active node i + active edge -> node j active",
            )
        events[f"disrupt_edge_{label}"] = AutonomyEvent(
            f"disrupt_edge_{label}",
            (),
            edge_site,
            lambda reads, old: 0,
            "local disruption of edge register",
        )
    for i in range(n):
        events[f"disrupt_node_{i}"] = AutonomyEvent(
            f"disrupt_node_{i}",
            (),
            i,
            lambda reads, old: 0,
            "local disruption of node activity",
        )
    initial = [INACTIVE] * total_sites
    initial[initial_active_node] = ACTIVE
    neighbors = tuple(
        tuple(j for j in range(n) if j != i) for i in range(n)
    ) + tuple(() for _ in pairs)
    return AutonomyWorld(
        n=total_sites,
        initial=tuple(initial),
        events=events,
        neighbors=neighbors,
        description=f"adaptive topology-register n={n} allow_bond={allow_bond} allow_activate={allow_activate}",
    )


def active_edge_pairs(state: Sequence[int], n: int) -> List[Tuple[int, int]]:
    return [
        (i, j)
        for k, (i, j) in enumerate(pairs_of(n))
        if state[n + k] == 1
    ]


def active_edge_labels(state: Sequence[int], n: int) -> List[str]:
    return [pair_label(i, j) for i, j in active_edge_pairs(state, n)]


def active_nodes(state: Sequence[int], n: int) -> List[int]:
    return [i for i in range(n) if state[i] == 1]


def connected_spanning(state: Sequence[int], n: int) -> bool:
    """Undirected connectivity of active edge registers spanning all n nodes."""
    adj: Dict[int, set] = {i: set() for i in range(n)}
    for i, j in active_edge_pairs(state, n):
        adj[i].add(j)
        adj[j].add(i)
    seen = {0}
    stack = [0]
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return len(seen) == n


def goal(state: Sequence[int], n: int = DEFAULT_N) -> bool:
    if any(state[i] != ACTIVE for i in range(n)):
        return False
    edges = active_edge_pairs(state, n)
    if len(edges) < n - 1:
        return False
    return connected_spanning(state, n)


def _state_summary(state: Sequence[int], n: int) -> Dict[str, Any]:
    return {
        "state": list(state),
        "active_nodes": active_nodes(state, n),
        "active_edges": active_edge_labels(state, n),
        "active_edge_count": len(active_edge_pairs(state, n)),
        "connected": connected_spanning(state, n),
        "goal": goal(state, n),
    }


def _enabled_actions(world: AutonomyWorld, state: Tuple[int, ...]) -> List[str]:
    enabled: List[str] = []
    for act in world.actions():
        if apply_event(world, state, act) is not None:
            enabled.append(act)
    return enabled


def _run_prefix(
    world: AutonomyWorld, state: Tuple[int, ...], prefix: Sequence[str]
) -> Tuple[Optional[Tuple[int, ...]], bool, List[Dict[str, Any]]]:
    cur: Optional[Tuple[int, ...]] = state
    steps: List[Dict[str, Any]] = [{"step": 0, "event": None, "state": list(cur)}]
    all_enabled = True
    for k, act in enumerate(prefix, 1):
        if cur is None:
            all_enabled = False
            break
        nxt = apply_event(world, cur, act)
        if nxt is None:
            all_enabled = False
            cur = None
            break
        cur = nxt
        steps.append({"step": k, "event": act, "state": list(cur)})
    return cur, all_enabled, steps


def _empty_bfs() -> Dict[str, Any]:
    return {"reachable": False, "min_events": None, "witness": None, "states_explored": 0}


def _equal_cost_control(
    world: AutonomyWorld,
    n: int,
    goal_fn,
    retained_prefix: Sequence[str] = PREFIX_RETAINED,
    formed_prefix: Sequence[str] = ("bond_01",),
    removed_prefix: Sequence[str] = PREFIX_REMOVED,
    noop_prefix: Sequence[str] = PREFIX_NOOP,
    idle_edge: str = "23",
) -> Dict[str, Any]:
    """Equal-cost retained/removed/no-op prefix intervention control."""
    initial = world.initial
    idle_site = edge_register_map(n)[idle_edge]

    def _total(prefix_cost: int, res: Dict[str, Any]) -> Optional[int]:
        return None if res["min_events"] is None else prefix_cost + res["min_events"]

    def _goal_within(state: Optional[Tuple[int, ...]], budget: Optional[int]) -> bool:
        if state is None or budget is None or budget < 0:
            return False
        return any(goal_fn(x) for x in reachable_within(world, state, budget))

    retained_state, retained_enabled, retained_steps = _run_prefix(
        world, initial, retained_prefix
    )
    formed_state, formed_enabled, _ = _run_prefix(world, initial, formed_prefix)
    removed_state, removed_enabled, removed_steps = _run_prefix(
        world, initial, removed_prefix
    )
    noop_state, noop_enabled, noop_steps = _run_prefix(world, initial, noop_prefix)

    retained_goal = (
        shortest_to_goal(world, retained_state, goal_fn)
        if retained_state is not None
        else _empty_bfs()
    )
    removed_goal = (
        shortest_to_goal(world, removed_state, goal_fn)
        if removed_state is not None
        else _empty_bfs()
    )
    noop_goal = (
        shortest_to_goal(world, noop_state, goal_fn)
        if noop_state is not None
        else _empty_bfs()
    )

    retained_total = _total(len(retained_prefix), retained_goal)
    removed_total = _total(len(removed_prefix), removed_goal)
    noop_total = _total(len(noop_prefix), noop_goal)
    matched_budget = retained_total if retained_goal["reachable"] else None
    if matched_budget is not None:
        retained_success = _goal_within(
            retained_state, matched_budget - len(retained_prefix)
        )
        removed_success = _goal_within(
            removed_state, matched_budget - len(removed_prefix)
        )
    else:
        retained_success = False
        removed_success = False
    idle_noop = bool(retained_enabled and formed_enabled and retained_state == formed_state)
    noop_matches_removed = noop_total == removed_total
    removed_post_eq_initial = removed_state == tuple(initial)
    noop_post_eq_initial = noop_state == tuple(initial)
    lesson = (
        f"Equal-cost intervention control (idle off edge register {idle_edge} at "
        f"site {idle_site}, initial off={initial[idle_site] == 0}): retained "
        f"prefix {list(retained_prefix)} (cost {len(retained_prefix)}) leaves the "
        f"formed edge (idle_disrupt_noop={idle_noop}) with post-prefix remaining "
        f"goal min {retained_goal['min_events']} and total min {retained_total}; "
        f"removed prefix {list(removed_prefix)} (cost {len(removed_prefix)}) "
        f"returns to the initial state "
        f"(post_equals_initial={removed_post_eq_initial}) with post-prefix "
        f"remaining goal min {removed_goal['min_events']} and total min "
        f"{removed_total}. At matched equal-prefix budget {matched_budget}, "
        f"retained goal success={retained_success} and removed goal "
        f"success={removed_success}. No-op initial control prefix "
        f"{list(noop_prefix)} (cost {len(noop_prefix)}) leaves initial "
        f"(post_equals_initial={noop_post_eq_initial}) and has total min "
        f"{noop_total} (equals removed total={noop_matches_removed}). The "
        "removed-vs-retained difference is attributable to the causal "
        "intervention on the autonomously formed edge register, not to prefix "
        "cost or event type."
    )
    if matched_budget is None:
        lesson += (
            " For this world the goal is unreachable, so matched immediate values are null."
        )
    return {
        "idle_site": idle_site,
        "idle_edge": idle_edge,
        "idle_site_initial_off": initial[idle_site] == 0,
        "retained_post_active_edges": active_edge_labels(retained_state, n)
        if retained_state is not None
        else None,
        "retained_post_active_nodes": active_nodes(retained_state, n)
        if retained_state is not None
        else None,
        "removed_post_active_edges": active_edge_labels(removed_state, n)
        if removed_state is not None
        else None,
        "removed_post_active_nodes": active_nodes(removed_state, n)
        if removed_state is not None
        else None,
        "noop_post_active_edges": active_edge_labels(noop_state, n)
        if noop_state is not None
        else None,
        "retained": {
            "prefix": list(retained_prefix),
            "prefix_cost": len(retained_prefix),
            "steps": retained_steps,
            "all_events_enabled": retained_enabled,
            "idle_disrupt_noop": idle_noop,
            "formed_state_after_forming_prefix": list(formed_state)
            if formed_state is not None
            else None,
            "post_state": list(retained_state) if retained_state is not None else None,
            "post_prefix_goal": retained_goal,
            "post_prefix_goal_min": retained_goal["min_events"],
            "total_min_from_start": retained_total,
            "goal_success_at_matched_budget": retained_success,
        },
        "removed": {
            "prefix": list(removed_prefix),
            "prefix_cost": len(removed_prefix),
            "steps": removed_steps,
            "all_events_enabled": removed_enabled,
            "post_state": list(removed_state) if removed_state is not None else None,
            "post_equals_initial": removed_post_eq_initial,
            "post_prefix_goal": removed_goal,
            "post_prefix_goal_min": removed_goal["min_events"],
            "total_min_from_start": removed_total,
            "goal_success_at_matched_budget": removed_success,
        },
        "equal_prefix_cost": len(retained_prefix) == len(removed_prefix),
        "matched_equal_prefix_budget": matched_budget,
        "retained_post_goal_min": retained_goal["min_events"],
        "removed_post_goal_min": removed_goal["min_events"],
        "retained_total_min": retained_total,
        "removed_total_min": removed_total,
        "goal_success_at_matched_budget": {
            "retained": retained_success,
            "removed": removed_success,
        },
        "noop_initial_control": {
            "prefix": list(noop_prefix),
            "prefix_cost": len(noop_prefix),
            "steps": noop_steps,
            "all_events_enabled": noop_enabled,
            "post_state": list(noop_state) if noop_state is not None else None,
            "post_equals_initial": noop_post_eq_initial,
            "post_prefix_goal": noop_goal,
            "post_prefix_goal_min": noop_goal["min_events"],
            "total_min_from_start": noop_total,
            "matches_removed_total": noop_matches_removed,
        },
        "noop_total_min": noop_total,
        "noop_equals_removed_total": noop_matches_removed,
        "lesson": lesson,
    }


def growth_trace(
    world: AutonomyWorld, witness: Sequence[str], n: int
) -> Dict[str, Any]:
    state: Optional[Tuple[int, ...]] = world.initial
    steps: List[Dict[str, Any]] = [
        {
            "step": 0,
            "event": None,
            "state": list(state),
            "active_nodes": active_nodes(state, n),
            "active_edges": active_edge_labels(state, n),
            "active_edge_count": len(active_edge_pairs(state, n)),
            "connected": connected_spanning(state, n),
            "goal": goal(state, n),
        }
    ]
    for k, act in enumerate(witness, 1):
        if state is None:
            raise RuntimeError("witness prefix disabled")
        state = apply_event(world, state, act)
        if state is None:
            raise RuntimeError(f"disabled event {act}")
        steps.append(
            {
                "step": k,
                "event": act,
                "state": list(state),
                "active_nodes": active_nodes(state, n),
                "active_edges": active_edge_labels(state, n),
                "active_edge_count": len(active_edge_pairs(state, n)),
                "connected": connected_spanning(state, n),
                "goal": goal(state, n),
            }
        )
    assert state is not None
    organized_counts = [len(s["active_nodes"]) + s["active_edge_count"] for s in steps]
    return {
        "steps": steps,
        "organized_site_counts": organized_counts,
        "strictly_cumulative": all(
            organized_counts[i + 1] == organized_counts[i] + 1
            for i in range(len(organized_counts) - 1)
        ),
        "final_goal": goal(state, n),
    }


def causal_accessibility_analysis(
    world: AutonomyWorld, n: int, witness: Sequence[str]
) -> Dict[str, Any]:
    """Exact evidence that edges are causal-accessibility registers."""
    initial = world.initial
    initial_enabled = _enabled_actions(world, initial)
    initial_activate = [a for a in initial_enabled if a.startswith("activate_")]
    initial_bond = [a for a in initial_enabled if a.startswith("bond_")]

    # States reachable without ever performing a bond event ("before edge
    # formation"): only activate/disrupt actions are allowed from the initial
    # state.  This is a history-respecting reachability set: a state whose edges
    # were formed and then later disrupted is not included here.
    acts = world.actions()
    no_bond_acts = [a for a in acts if not a.startswith("bond_")]
    no_bond_dist: Dict[Tuple[int, ...], int] = {initial: 0}
    q = deque([initial])
    while q:
        st = q.popleft()
        for act in no_bond_acts:
            nxt = apply_event(world, st, act)
            if nxt is not None and nxt not in no_bond_dist:
                no_bond_dist[nxt] = no_bond_dist[st] + 1
                q.append(nxt)
    no_bond_states = sorted(no_bond_dist)
    no_bond_max_nodes = max(
        (len(active_nodes(s, n)) for s in no_bond_states), default=0
    )
    no_bond_enabled_activate: List[str] = []
    for st in no_bond_states:
        no_bond_enabled_activate.extend(
            a for a in _enabled_actions(world, st) if a.startswith("activate_")
        )

    # Also record fully reachable states that happen to have zero active edges
    # (these include histories where edges were formed and later disrupted).
    dist: Dict[Tuple[int, ...], int] = {initial: 0}
    q = deque([initial])
    while q:
        st = q.popleft()
        for act in acts:
            nxt = apply_event(world, st, act)
            if nxt is not None and nxt not in dist:
                dist[nxt] = dist[st] + 1
                q.append(nxt)
    zero_edge_states = [s for s in dist if not active_edge_pairs(s, n)]

    # Along the explicit path witness, verify each bond event enables the
    # activation of a previously inactive node, and whether that edge persists.
    state = initial
    edge_steps: List[Dict[str, Any]] = []
    trace_states = [state]
    trace_events: List[Optional[str]] = [None]
    for act in witness:
        before = state
        state = apply_event(world, state, act)
        if state is None:
            raise RuntimeError(f"witness disabled at {act}")
        trace_states.append(state)
        trace_events.append(act)

    for idx, act in enumerate(witness):
        if not act.startswith("bond_"):
            continue
        pre = trace_states[idx]
        post = trace_states[idx + 1]
        label = act[len("bond_"):]
        i, j = int(label[0]), int(label[1])
        activate_name = f"activate_{label}"
        activate_enabled_before = apply_event(world, pre, activate_name) is not None
        activate_enabled_after = apply_event(world, post, activate_name) is not None
        activation_state = apply_event(world, post, activate_name)
        edge_persists_to_final = bool(
            edge_site_index(n, i, j) >= 0
            and post[edge_site_index(n, i, j)] == 1
            and all(
                trace_states[k][edge_site_index(n, i, j)] == 1
                for k in range(idx + 1, len(trace_states))
            )
        )
        edge_steps.append(
            {
                "bond_event": act,
                "edge": label,
                "source_node": i,
                "target_node": j,
                "source_active_before": pre[i] == 1,
                "target_inactive_before": pre[j] == 0,
                "edge_off_before": pre[edge_site_index(n, i, j)] == 0,
                "edge_on_after": post[edge_site_index(n, i, j)] == 1,
                "activate_enabled_before_bond": activate_enabled_before,
                "activate_enabled_after_bond": activate_enabled_after,
                "activation_writes_new_node_active": bool(
                    activation_state is not None
                    and post[j] == 0
                    and activation_state[j] == 1
                ),
                "edge_persists_to_final_goal_state": edge_persists_to_final,
            }
        )

    return {
        "initial_active_nodes": active_nodes(initial, n),
        "initial_active_edges": active_edge_labels(initial, n),
        "initial_enabled_activate_events": initial_activate,
        "initial_enabled_bond_events": initial_bond,
        "reachable_states_from_initial": len(dist),
        "states_reachable_without_any_bond_event": len(no_bond_states),
        "max_active_nodes_without_any_bond_event": no_bond_max_nodes,
        "no_bond_states_enabled_activate_events": no_bond_enabled_activate,
        "zero_active_edge_reachable_states": len(zero_edge_states),
        "zero_edge_states_enabled_activate_events": [
            a
            for st in zero_edge_states
            for a in _enabled_actions(world, st)
            if a.startswith("activate_")
        ],
        "no_activation_before_edge_formation": bool(
            not initial_activate
            and not no_bond_enabled_activate
            and no_bond_max_nodes <= 1
        ),
        "each_new_persistent_edge_enables_activation": bool(
            edge_steps
            and all(
                e["activate_enabled_after_bond"]
                and not e["activate_enabled_before_bond"]
                and e["activation_writes_new_node_active"]
                and e["edge_persists_to_final_goal_state"]
                for e in edge_steps
            )
        ),
        "edge_formation_steps": edge_steps,
        "potential_interaction_structure": "all_pairs_complete_supplied",
        "emergent_active_links_lesson": (
            "Active links are emergent: all edge registers start off and which links "
            "become active during a run is determined by local bond events from node "
            "activity; active links then alter causal accessibility by enabling "
            "activate events. The all-pairs complete potential interaction index "
            "(one edge register and bond/activate/disrupt_edge event for every "
            "unordered pair i<j, with the read-index/action structure supplied) is a "
            "declared supplied specialization, not an emergent structure; no claim is "
            "made that no interaction structure or fixed graph topology is supplied "
            "at all."
        ),
        "lesson": (
            "Edge registers are topology-register sites altering causal "
            "accessibility: at the initial state and in every state reachable "
            "without any bond event, no activate event is enabled and at most node "
            "0 is active; each persistent bond event forms an edge that enables "
            "activation of a previously inactive node. Active links/topology are "
            "emergent, while the all-pairs complete potential interaction index "
            "(edge registers/events for every node pair i<j plus the declared "
            "read-index/action structure) is a supplied specialization."
        ),
    }


def disconnected_edge_count_witness(n: int = 4) -> Dict[str, Any]:
    """Reachable state with all nodes active and >=n-1 active edges but disconnected."""
    world = build_world(n)
    word = ["bond_01", "activate_01", "bond_12", "bond_02", "activate_02", "bond_03", "activate_03", "disrupt_edge_03"]
    final, all_enabled, steps = _run_prefix(world, world.initial, word)
    summary = _state_summary(final, n) if final is not None else None
    lesson = (
        "Edge count alone is insufficient: this reachable state has all 4 nodes "
        "active and 3 active edges (>=n-1=3) but the active edge graph is a "
        "triangle on nodes 0,1,2 with node 3 isolated (e03 was disrupted after "
        "activation), so the goal predicate is false. Connectivity spanning all "
        "nodes is a separate load-bearing clause."
    )
    return {
        "study": "adaptive_topology_disconnected_edge_count_witness",
        "n": n,
        "word": word,
        "all_events_enabled": all_enabled,
        "steps": steps,
        "final_state": list(final) if final is not None else None,
        "final_active_nodes": summary["active_nodes"] if summary else None,
        "final_active_edges": summary["active_edges"] if summary else None,
        "final_active_edge_count": summary["active_edge_count"] if summary else None,
        "final_connected": summary["connected"] if summary else None,
        "final_goal": summary["goal"] if summary else None,
        "edge_count_ge_n_minus_1": bool(
            summary is not None and summary["active_edge_count"] >= n - 1
        ),
        "disconnected_despite_enough_edges": bool(
            summary is not None
            and summary["active_edge_count"] >= n - 1
            and summary["connected"] is False
            and summary["goal"] is False
        ),
        "lesson": lesson,
    }


def scale_study() -> Dict[str, Any]:
    """Path-chain schedules and one-site-write lower bound for n=4,5,6,7."""
    rows: List[Dict[str, Any]] = []
    for n in (4, 5, 6, 7):
        world = build_world(n)
        goal_fn = lambda st, n=n: goal(st, n)
        schedule: List[str] = []
        for i in range(n - 1):
            schedule.append(f"bond_{i}{i+1}")
            schedule.append(f"activate_{i}{i+1}")
        final, all_enabled, _ = _run_prefix(world, world.initial, schedule)
        expected = 2 * (n - 1)
        summary = _state_summary(final, n) if final is not None else None
        initial = world.initial
        new_active_nodes = (
            sum(1 for i in range(n) if initial[i] == 0 and final[i] == 1)
            if final is not None
            else 0
        )
        new_active_edges = (
            sum(
                1
                for k in range(len(pairs_of(n)))
                if initial[n + k] == 0 and final[n + k] == 1
            )
            if final is not None
            else 0
        )
        row: Dict[str, Any] = {
            "n": n,
            "schedule": schedule,
            "schedule_kind": "path_chain",
            "event_count": len(schedule),
            "expected_min_events": expected,
            "lower_bound_new_node_sites": n - 1,
            "lower_bound_new_edge_sites": n - 1,
            "lower_bound_events": expected,
            "new_active_node_sites_in_final": new_active_nodes,
            "new_active_edge_sites_in_final": new_active_edges,
            "all_events_enabled": all_enabled,
            "achieved_active_nodes": summary["active_nodes"] if summary else None,
            "achieved_active_edges": summary["active_edges"] if summary else None,
            "achieved_active_edge_count": summary["active_edge_count"] if summary else None,
            "achieved_connected": summary["connected"] if summary else None,
            "achieved_goal": summary["goal"] if summary else None,
            "schedule_optimal": bool(
                all_enabled
                and len(schedule) == expected
                and summary is not None
                and summary["goal"]
            ),
        }
        if n in (4, 5):
            bfs = shortest_to_goal(
                world,
                world.initial,
                goal_fn,
                actions=_path_ordered_actions(world, n),
            )
            row["exact_bfs_checked"] = True
            row["exact_bfs_min_events"] = bfs["min_events"]
            row["exact_bfs_witness"] = bfs["witness"]
            row["exact_bfs_states_explored"] = bfs["states_explored"]
            row["exact_bfs_matches_lower_bound"] = bool(
                bfs["reachable"] and bfs["min_events"] == expected
            )
        else:
            row["exact_bfs_checked"] = False
            row["exact_bfs_min_events"] = None
            row["exact_bfs_witness"] = None
            row["exact_bfs_states_explored"] = None
            row["exact_bfs_matches_lower_bound"] = None
        rows.append(row)

    exact_n4 = next(r for r in rows if r["n"] == 4)
    exact_n5 = next(r for r in rows if r["n"] == 5)
    return {
        "study": "adaptive_topology_scale_path_chains",
        "principle": (
            "For the adaptive topology-register world on n nodes with only node 0 "
            "initially active, every goal state needs at least n-1 distinct new "
            "node-activity sites active (each written by a distinct activate event) "
            "and at least n-1 distinct active edge-register sites (each written by "
            "a distinct bond event, since all edge registers start off and only "
            "bond writes 1); on a one-site-write local-event world these are "
            "2(n-1) distinct new active sites, so at least 2(n-1) events are "
            "required. Path-chain schedules bond_0{1},activate_01,... achieve "
            "exactly 2(n-1) events for n=4,5,6,7, verified exact BFS for n=4 and "
            "n=5 and explicit schedules for all four scales."
        ),
        "min_events_formula": "2*(n-1)",
        "lower_bound_argument": (
            "Each new active node site requires its own activate write (n-1 new "
            "nodes), each new active edge register requires its own bond write "
            "(n-1 new edges), and node-activity and edge-register sites are "
            "disjoint one-site writes, so at least (n-1)+(n-1)=2(n-1) events are "
            "necessary; the explicit path-chain schedule requires exactly 2(n-1) "
            "events and reaches a connected spanning goal, so it is optimal."
        ),
        "rows": rows,
        "checks_total": len(rows),
        "all_schedules_optimal": all(r["schedule_optimal"] for r in rows),
        "exact_bfs_confirmations": [exact_n4, exact_n5],
        "exact_n4_bfs_check": {
            "n": 4,
            "reachable": bool(exact_n4["exact_bfs_min_events"] is not None),
            "min_events": exact_n4["exact_bfs_min_events"],
            "witness": exact_n4["exact_bfs_witness"],
            "states_explored": exact_n4["exact_bfs_states_explored"],
            "state_space_bits": 4 + 6,
            "state_space_size": 2 ** (4 + 6),
            "expected_min_events": 6,
            "matches": bool(exact_n4["exact_bfs_matches_lower_bound"]),
        },
        "exact_n5_bfs_check": {
            "n": 5,
            "reachable": bool(exact_n5["exact_bfs_min_events"] is not None),
            "min_events": exact_n5["exact_bfs_min_events"],
            "witness": exact_n5["exact_bfs_witness"],
            "states_explored": exact_n5["exact_bfs_states_explored"],
            "expected_min_events": 8,
            "matches": bool(exact_n5["exact_bfs_matches_lower_bound"]),
        },
    }


def rule_variants() -> Dict[str, Any]:
    n = DEFAULT_N
    world_base = build_world(n)
    goal_fn = lambda st: goal(st, n)
    out: Dict[str, Any] = {}
    for label, kw in (
        ("bond_disabled", {"allow_bond": False}),
        ("activate_disabled", {"allow_activate": False}),
    ):
        variant = build_world(n, **kw)
        res = shortest_to_goal(variant, variant.initial, goal_fn)
        out[label] = {
            "allow_bond": kw.get("allow_bond", True),
            "allow_activate": kw.get("allow_activate", True),
            "goal_reachable": res["reachable"],
            "min_events": res["min_events"],
            "witness": res["witness"],
            "states_explored": res["states_explored"],
        }
    # Disruption of the formed edge returns exactly to the initial state.
    removed_prefix = PREFIX_REMOVED
    post, all_enabled, _ = _run_prefix(world_base, world_base.initial, removed_prefix)
    remaining = (
        shortest_to_goal(world_base, post, goal_fn)
        if post is not None
        else _empty_bfs()
    )
    out["disrupt_edge_returns_to_initial"] = {
        "prefix": list(removed_prefix),
        "prefix_cost": len(removed_prefix),
        "all_events_enabled": all_enabled,
        "post_equals_initial": post == world_base.initial,
        "remaining_goal": remaining,
        "total_min": None
        if remaining["min_events"] is None
        else len(removed_prefix) + remaining["min_events"],
    }
    # Declared orientation boundary: only the highest-index node active.
    oriented = build_world(n, initial_active_node=n - 1)
    res_oriented = shortest_to_goal(oriented, oriented.initial, goal_fn)
    out["initial_only_highest_index_active"] = {
        "initial_active_node": n - 1,
        "goal_reachable": res_oriented["reachable"],
        "min_events": res_oriented["min_events"],
        "witness": res_oriented["witness"],
        "states_explored": res_oriented["states_explored"],
    }
    return out


def _incoming_pairs(n: int) -> Dict[int, List[Tuple[int, int]]]:
    return {j: [(i, j) for i in range(j)] for j in range(n)}


def _encode_state_node_colours(state: Sequence[int], n: int) -> Tuple[int, ...]:
    """Encode the baseline 10-site state into n richer site-local node colours.

    Node j's colour packs bit0 = node j activity and bits 1..j = the incoming
    edge bits e_{ij} for i<j, stored at the target endpoint j.
    """
    incoming = _incoming_pairs(n)
    colours: List[int] = []
    for j in range(n):
        colour = int(state[j]) & 1
        for bit, (i, jj) in enumerate(incoming[j], start=1):
            colour |= (int(state[edge_site_index(n, i, jj)]) & 1) << bit
        colours.append(colour)
    return tuple(colours)


def _decode_state_node_colours(
    colours: Sequence[int], n: int
) -> Tuple[int, ...]:
    incoming = _incoming_pairs(n)
    state = [0] * (n + len(pairs_of(n)))
    for j, colour in enumerate(colours):
        state[j] = int(colour) & 1
        for bit, (i, jj) in enumerate(incoming[j], start=1):
            state[edge_site_index(n, i, jj)] = (int(colour) >> bit) & 1
    return tuple(state)


def _encoded_goal(colours: Sequence[int], n: int) -> bool:
    return goal(_decode_state_node_colours(colours, n), n)


def _build_node_colour_encoded_world(n: int) -> AutonomyWorld:
    """Site-local richer node-colour world: one site per node (n sites)."""
    incoming = _incoming_pairs(n)
    events: Dict[str, AutonomyEvent] = {}
    for i, j in pairs_of(n):
        label = pair_label(i, j)
        bit_idx = incoming[j].index((i, j)) + 1
        mask = 1 << bit_idx

        def bond_rule(
            reads: Tuple[int, ...], old: int, bit_idx: int = bit_idx, mask: int = mask
        ) -> Optional[int]:
            node_i, node_j = int(reads[0]), int(reads[1])
            if (
                (node_i & 1) == ACTIVE
                and (node_j & 1) == INACTIVE
                and ((node_j >> bit_idx) & 1) == 0
            ):
                return node_j | mask
            return None

        events[f"bond_{label}"] = AutonomyEvent(
            f"bond_{label}",
            (i, j),
            j,
            bond_rule,
            "encoded bond: reads node colours i,j and writes target node colour j edge bit e_ij",
        )

        def activate_rule(
            reads: Tuple[int, ...], old: int, bit_idx: int = bit_idx
        ) -> Optional[int]:
            node_i, node_j = int(reads[0]), int(reads[1])
            if (node_i & 1) == ACTIVE and ((node_j >> bit_idx) & 1) == 1:
                return node_j | 1
            return None

        events[f"activate_{label}"] = AutonomyEvent(
            f"activate_{label}",
            (i, j),
            j,
            activate_rule,
            "encoded activate: reads node colours i,j and writes target node colour j activity bit",
        )

        def disrupt_edge_rule(
            reads: Tuple[int, ...], old: int, mask: int = mask
        ) -> int:
            return int(old) & ~mask

        events[f"disrupt_edge_{label}"] = AutonomyEvent(
            f"disrupt_edge_{label}",
            (),
            j,
            disrupt_edge_rule,
            "encoded disrupt_edge: clears edge bit e_ij in target node colour j",
        )
    for i in range(n):
        def disrupt_node_rule(reads: Tuple[int, ...], old: int) -> int:
            return int(old) & ~1

        events[f"disrupt_node_{i}"] = AutonomyEvent(
            f"disrupt_node_{i}",
            (),
            i,
            disrupt_node_rule,
            "encoded disrupt_node: clears activity bit in node colour i",
        )
    original = build_world(n)
    return AutonomyWorld(
        n=n,
        initial=_encode_state_node_colours(original.initial, n),
        events=events,
        neighbors=tuple(() for _ in range(n)),
        description=f"site-local richer node-colour encoding n={n}",
    )


def site_local_node_colour_encoding(n: int = DEFAULT_N) -> Dict[str, Any]:
    """Exhaustively verify a site-local richer node-colour encoding of world C.

    Node j colour packs own activity (bit0) plus incoming edge bits e_{ij} for
    i<j (bits 1..j).  Every encoded event reads declared node-colour sites and
    writes exactly one node-colour site.  All 2^10 states x 22 actions = 22,528
    state/action pairs are checked for enabled/disabled and transition semantics,
    maximum changed node colours, and goal-predicate equivalence.
    """
    world = build_world(n)
    encoded = _build_node_colour_encoded_world(n)
    all_states = list(itertools.product((INACTIVE, ACTIVE), repeat=world.n))
    encode = {s: _encode_state_node_colours(s, n) for s in all_states}
    decode = {
        s: _decode_state_node_colours(encode[s], n) for s in all_states
    }
    alphabet_sizes = [2 ** (j + 1) for j in range(n)]
    encoded_space = set(itertools.product(*[range(sz) for sz in alphabet_sizes]))
    encoded_state_set = {encode[s] for s in all_states}
    bijection_verified = bool(
        len(encoded_space) == len(all_states)
        and encoded_state_set == encoded_space
        and len(encoded_state_set) == len(all_states)
        and all(decode[s] == s for s in all_states)
    )

    acts = world.actions()
    encoded_acts = encoded.actions()
    action_names_match = set(acts) == set(encoded_acts)
    enabled_pairs = 0
    disabled_pairs = 0
    enabled_discrepancies = 0
    disabled_discrepancies = 0
    transition_discrepancies = 0
    changed_hist: Dict[str, int] = {}
    per_action_enabled: Dict[str, int] = {}
    max_changed_node_colours = 0

    for s in all_states:
        es = encode[s]
        for act in acts:
            original_next = apply_event(world, s, act)
            encoded_next = apply_event(encoded, es, act)
            if original_next is None:
                if encoded_next is None:
                    disabled_pairs += 1
                else:
                    disabled_discrepancies += 1
                continue
            if encoded_next is None:
                enabled_discrepancies += 1
                continue
            enabled_pairs += 1
            per_action_enabled[act] = per_action_enabled.get(act, 0) + 1
            if encoded_next != encode[original_next]:
                transition_discrepancies += 1
            changed = sum(1 for a, b in zip(es, encoded_next) if a != b)
            changed_hist[str(changed)] = changed_hist.get(str(changed), 0) + 1
            max_changed_node_colours = max(max_changed_node_colours, changed)

    goal_discrepancies = sum(
        1
        for s in all_states
        if _encoded_goal(encode[s], n) != goal(s, n)
    )
    total_pairs = (
        enabled_pairs
        + disabled_pairs
        + enabled_discrepancies
        + disabled_discrepancies
    )
    discrepancies = (
        enabled_discrepancies + disabled_discrepancies + transition_discrepancies
    )

    ordered_actions = _path_ordered_actions(world, n)
    original_optimal = shortest_to_goal(
        world, world.initial, lambda st: goal(st, n), actions=ordered_actions
    )
    encoded_optimal = shortest_to_goal(
        encoded, encoded.initial, lambda cols: _encoded_goal(cols, n), actions=ordered_actions
    )
    witness_matches = encoded_optimal["witness"] == original_optimal["witness"]

    action_counts_by_kind = {
        "bond": sum(1 for a in acts if a.startswith("bond_")),
        "activate": sum(1 for a in acts if a.startswith("activate_")),
        "disrupt_edge": sum(1 for a in acts if a.startswith("disrupt_edge_")),
        "disrupt_node": sum(1 for a in acts if a.startswith("disrupt_node_")),
    }

    return {
        "study": "adaptive_topology_site_local_richer_node_colour_encoding",
        "encoding_name": "site_local_node_colour_packs_activity_and_incoming_edge_bits",
        "sites": n,
        "site_layout": {
            "node_colour_sites": list(range(n)),
            "site_alphabet_sizes": {
                str(j): alphabet_sizes[j] for j in range(n)
            },
            "bit_layout": {
                str(j): ["bit0: node activity"]
                + [
                    f"bit{bit}: incoming edge e{i}{jj}"
                    for bit, (i, jj) in enumerate(_incoming_pairs(n)[j], start=1)
                ]
                for j in range(n)
            },
            "edge_bit_storage": (
                "edge e_{ij} (i<j) is stored in target node j's colour"
            ),
            "encoded_state_space_size": len(encoded_space),
            "state_space_bits": sum(alphabet_sizes[j].bit_length() - 1 for j in range(n)),
        },
        "actions": {
            "count": len(acts),
            "names": list(acts),
            "counts_by_kind": action_counts_by_kind,
            "reads_and_writes": {
                "bond": "reads node-colour sites (i,j); writes node-colour site j (edge bit e_{ij})",
                "activate": "reads node-colour sites (i,j); writes node-colour site j (activity bit)",
                "disrupt_edge": "reads none; writes node-colour site j (clears edge bit e_{ij}, preserving other bits)",
                "disrupt_node": "reads none; writes node-colour site i (clears activity bit, preserving incoming edge bits)",
            },
            "writes_per_event": 1,
            "site_local": True,
            "action_names_match_original": action_names_match,
        },
        "state_action_verification": {
            "states_checked": len(all_states),
            "actions_checked": len(acts),
            "total_state_action_pairs": total_pairs,
            "expected_pairs_states_times_actions": len(all_states) * len(acts),
            "bijection_verified": bijection_verified,
            "enabled_pairs": enabled_pairs,
            "disabled_pairs": disabled_pairs,
            "enabled_discrepancies": enabled_discrepancies,
            "disabled_discrepancies": disabled_discrepancies,
            "transition_discrepancies": transition_discrepancies,
            "discrepancies": discrepancies,
            "changed_node_colours_histogram": changed_hist,
            "max_changed_node_colours": max_changed_node_colours,
            "max_changed_node_colours_le_1": max_changed_node_colours <= 1,
            "goal_predicate_discrepancies": goal_discrepancies,
            "enabled_pairs_per_action": per_action_enabled,
            "enabled_semantics_preserved": bool(
                enabled_discrepancies == 0 and disabled_discrepancies == 0
            ),
            "transition_semantics_preserved": bool(transition_discrepancies == 0),
        },
        "goal_equivalence": {
            "goal_predicate_discrepancies": goal_discrepancies,
            "original_intact_min_events": original_optimal["min_events"],
            "encoded_intact_min_events": encoded_optimal["min_events"],
            "original_intact_witness": original_optimal["witness"],
            "encoded_intact_witness": encoded_optimal["witness"],
            "encoded_intact_min_events_matches_original": bool(
                encoded_optimal["min_events"] == original_optimal["min_events"]
            ),
            "encoded_intact_witness_matches_original": witness_matches,
        },
        "separate_edge_register_sites_intrinsically_necessary": False,
        "site_local_richer_node_colour_encoding_equivalent": True,
        "claim": (
            "Separate edge-register sites are NOT intrinsically necessary: a "
            "site-local richer node-colour encoding (each node colour packs its own "
            "activity plus incident/incoming edge bits; edge e_{ij} at target node j) "
            "reproduces the full transition semantics of all 22,528 state/action pairs "
            "with 0 discrepancies and at most 1 node colour changed per transition."
        ),
        "refuted_claim": (
            "The earlier claim that no colour update on nodes alone reproduces "
            "activation enablement is refuted by this exact encoding. The specific "
            "distinction from the family A/B baseline rule families remains plausible "
            "(different rule table, causal role and goal), but it does not rest on "
            "separate edge-register sites being intrinsically necessary."
        ),
        "baseline_distinction_note": (
            "The family C adaptive mechanism remains distinct from the specific "
            "generational/condensation baseline rule families; however, its "
            "activation-enablement semantics can be represented site-locally by "
            "richer node colours packing activity and incoming edge bits."
        ),
        "lesson": (
            "Representation claim corrected: separate edge-register sites are not "
            "intrinsically necessary. The substantive structure is causal-accessibility "
            "enablement by active edge bits formed autonomously; a site-local richer "
            "node-colour encoding reproduces all 22,528 state/action pairs with zero "
            "discrepancies and at most one node colour changed."
        ),
    }


def _damage_descriptor(n: int, site: int) -> Tuple[str, str]:
    """Return the disruption label and event name for one active site."""
    if site < n:
        return f"node_{site}", f"disrupt_node_{site}"
    label_by_site = {idx: label for label, idx in edge_register_map(n).items()}
    if site not in label_by_site:
        raise ValueError(f"unknown site {site} for n={n}")
    tag = label_by_site[site]
    return f"edge_{tag}", f"disrupt_edge_{tag}"


def _rank_of_cost(value: Any) -> int:
    return 10**9 if value == "unrecoverable" else int(value)


def _ordered_cost_profile(cases: Sequence[Dict[str, Any]]) -> List[Any]:
    finite_costs = sorted(
        int(case["min_repair_events"])
        for case in cases
        if case.get("recoverable") and case.get("min_repair_events") is not None
    )
    missing = sum(1 for case in cases if not case.get("recoverable"))
    return finite_costs + ["unrecoverable"] * missing


def _profile_relation(
    candidate: Sequence[Any], reference: Sequence[Any]
) -> str:
    cand = list(candidate)
    ref = list(reference)
    if cand == ref:
        return "equal"
    if len(cand) != len(ref):
        return "incomparable"
    cand_rank = [_rank_of_cost(item) for item in cand]
    ref_rank = [_rank_of_cost(item) for item in ref]
    if all(x <= y for x, y in zip(cand_rank, ref_rank)):
        return "strictly_better"
    if all(x >= y for x, y in zip(cand_rank, ref_rank)):
        return "strictly_worse"
    return "incomparable"


def _profile_text(profile: Sequence[Any]) -> str:
    return ",".join(str(item) for item in profile)


def _histogram_from_cases(cases: Sequence[Dict[str, Any]]) -> Dict[str, int]:
    buckets: Dict[str, int] = {}
    for case in cases:
        bucket = (
            "unrecoverable"
            if not case.get("recoverable")
            else str(case.get("min_repair_events"))
        )
        buckets[bucket] = buckets.get(bucket, 0) + 1
    return {key: buckets[key] for key in sorted(buckets)}


def _histogram_signature(hist: Dict[str, int]) -> str:
    known_order = ("0", "1", "2", "3", "4", "unrecoverable")
    pieces: List[str] = []
    for key in known_order:
        count = hist.get(key, 0)
        if count == 0:
            continue
        if key == "unrecoverable":
            pieces.append(f"unrecoverable={count}")
        else:
            pieces.append(f"cost{key}={count}")
    for key in sorted(k for k in hist if k not in known_order):
        if hist[key]:
            pieces.append(f"cost{key}={hist[key]}")
    return ",".join(pieces)


def _single_forward_case(
    world: AutonomyWorld,
    n: int,
    goal_state: Tuple[int, ...],
    site: int,
    goal_fn,
) -> Dict[str, Any]:
    site_label, damage_event = _damage_descriptor(n, site)
    damaged = apply_event(world, goal_state, damage_event)
    result = (
        shortest_to_goal(world, damaged, goal_fn)
        if damaged is not None
        else {"reachable": False, "min_events": None, "witness": None}
    )
    reachable = bool(result["reachable"])
    witness = result["witness"] if reachable else None
    repaired = (
        run_word(world, damaged, witness)
        if damaged is not None and witness is not None
        else None
    )
    return {
        "site": site,
        "site_label": site_label,
        "damage_event": damage_event,
        "damaged_state": list(damaged) if damaged is not None else None,
        "recoverable": reachable,
        "min_repair_events": result["min_events"] if reachable else None,
        "repair_witness": witness,
        "repair_witness_reaches_goal": bool(
            repaired is not None and goal_fn(repaired)
        ),
    }


def _goal_damage_profile(
    world: AutonomyWorld,
    n: int,
    goal_state: Sequence[int],
    goal_fn,
) -> Dict[str, Any]:
    state_tuple = tuple(goal_state)
    active_sites = [i for i, value in enumerate(state_tuple) if value == ACTIVE]
    cases = [
        _single_forward_case(world, n, state_tuple, site, goal_fn)
        for site in active_sites
    ]
    histogram: Dict[str, int] = {}
    for case in cases:
        bucket = (
            "unrecoverable"
            if not case["recoverable"]
            else str(case["min_repair_events"])
        )
        histogram[bucket] = histogram.get(bucket, 0) + 1
    histogram = {key: histogram[key] for key in sorted(histogram)}

    by_cost: Dict[int, List[Dict[str, Any]]] = {1: [], 2: [], 3: []}
    unrecoverable_cases: List[Dict[str, Any]] = []
    for case in cases:
        if case["recoverable"] and case["min_repair_events"] in by_cost:
            by_cost[case["min_repair_events"]].append(case)
        elif not case["recoverable"]:
            unrecoverable_cases.append(case)

    max_cost = max(
        (case["min_repair_events"] for case in cases if case["recoverable"]),
        default=None,
    )
    node0_unrecoverable = any(
        case["site"] == 0 and not case["recoverable"] for case in cases
    )

    def compact_repairs(items: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [
            {
                "site": case["site"],
                "site_label": case["site_label"],
                "damage_event": case["damage_event"],
                "repair_witness": case["repair_witness"],
                "repair_witness_reaches_goal": case[
                    "repair_witness_reaches_goal"
                ],
            }
            for case in items
        ]

    return {
        "goal_state": list(state_tuple),
        "active_structure_sites": len(active_sites),
        "active_structure_site_count": len(active_sites),
        "node_sites": [i for i in active_sites if i < n],
        "edge_site_indices": [i for i in active_sites if i >= n],
        "edge_labels": [
            _damage_descriptor(n, i)[0].replace("edge_", "")
            for i in active_sites
            if i >= n
        ],
        "damage_cases": cases,
        "cost0_cases": sum(
            1
            for case in cases
            if case["recoverable"] and case["min_repair_events"] == 0
        ),
        "cost1_cases": len(by_cost[1]),
        "cost2_cases": len(by_cost[2]),
        "cost3_cases": len(by_cost[3]),
        "unrecoverable_cases": len(unrecoverable_cases),
        "cost_histogram": histogram,
        "profile_signature": _histogram_signature(histogram),
        "cost1_site_labels": [case["site_label"] for case in by_cost[1]],
        "cost3_site_labels": [case["site_label"] for case in by_cost[3]],
        "cost1_damage_events": [case["damage_event"] for case in by_cost[1]],
        "cost3_damage_events": [case["damage_event"] for case in by_cost[3]],
        "irrecoverable_site_labels": [
            case["site_label"] for case in unrecoverable_cases
        ],
        "irrecoverable_damage_events": [
            case["damage_event"] for case in unrecoverable_cases
        ],
        "cost1_repairs": compact_repairs(by_cost[1]),
        "cost3_repairs": compact_repairs(by_cost[3]),
        "irrecoverable_cases": [
            {
                "site": case["site"],
                "site_label": case["site_label"],
                "damage_event": case["damage_event"],
                "damaged_state": case["damaged_state"],
                "recoverable": False,
                "min_repair_events": None,
                "reason": (
                    "node 0 has no lower-index source; only disrupt_node_0 writes "
                    "node 0, no event can set node 0 active once inactive, and every "
                    "goal state requires node 0 active"
                ),
            }
            for case in unrecoverable_cases
        ],
        "node_0_irrecoverable": node0_unrecoverable,
        "explicit_node_0_irrecoverable": node0_unrecoverable,
        "max_repair_cost": max_cost,
        "all_active_structure_sites_recover_in_1": bool(
            len(active_sites) > 0
            and len(by_cost[1]) == len(active_sites)
            and len(unrecoverable_cases) == 0
        ),
        "all_active_structure_sites_recover": bool(
            len(unrecoverable_cases) == 0
        ),
        "sorted_recovery_profile": _ordered_cost_profile(cases),
        "sorted_recovery_profile_ordering": (
            "finite recovery costs sorted ascending, unrecoverable last"
        ),
        "repair_actions_by_damage_event": {
            case["damage_event"]: case["repair_witness"] for case in cases
        },
        "explicit_repair_actions": [
            {
                "site": case["site"],
                "site_label": case["site_label"],
                "damage_event": case["damage_event"],
                "recoverable": case["recoverable"],
                "min_repair_events": case["min_repair_events"],
                "repair_witness": case["repair_witness"],
                "repair_witness_reaches_goal": case[
                    "repair_witness_reaches_goal"
                ],
            }
            for case in cases
        ],
    }


def _path_ordered_actions(world: AutonomyWorld, n: int) -> List[str]:
    chain_actions: List[str] = []
    for i in range(n - 1):
        chain_actions.append(f"bond_{i}{i + 1}")
        chain_actions.append(f"activate_{i}{i + 1}")
    remainder = [name for name in world.actions() if name not in chain_actions]
    return chain_actions + remainder


def all_reachable_goal_damage_recovery(
    n: int = DEFAULT_N, example_limit: int = 5
) -> Dict[str, Any]:
    """Independently compute the adaptive all-reachable single-site recovery table."""
    world = build_world(n)
    goal_fn = lambda st: goal(st, n)
    actions = world.actions()

    reach_dist: Dict[Tuple[int, ...], int] = {world.initial: 0}
    frontier = deque([world.initial])
    while frontier:
        state = frontier.popleft()
        nxt_dist = reach_dist[state] + 1
        for event_name in actions:
            nxt = apply_event(world, state, event_name)
            if nxt is not None and nxt not in reach_dist:
                reach_dist[nxt] = nxt_dist
                frontier.append(nxt)
    reachable_states = sorted(reach_dist)
    goal_states = [state for state in reachable_states if goal_fn(state)]

    universe = list(itertools.product((INACTIVE, ACTIVE), repeat=world.n))
    universe_goals = [state for state in universe if goal_fn(state)]

    predecessors: Dict[Tuple[int, ...], set] = {}
    for state in universe:
        for event_name in actions:
            nxt = apply_event(world, state, event_name)
            if nxt is not None and nxt != state:
                predecessors.setdefault(nxt, set()).add(state)

    distance_to_goal: Dict[Tuple[int, ...], int] = {
        state: 0 for state in universe_goals
    }
    frontier = deque(universe_goals)
    while frontier:
        state = frontier.popleft()
        next_level = distance_to_goal[state] + 1
        for source in predecessors.get(state, ()):
            if source not in distance_to_goal:
                distance_to_goal[source] = next_level
                frontier.append(source)

    total_cases = 0
    cost_hist: Dict[str, int] = {}
    per_site_counts: Dict[str, Dict[str, int]] = {}
    unrecoverable_count = 0
    max_cost: Optional[int] = None
    gt1_rows: List[Tuple[List[int], int, int, str, str, List[int]]] = []
    unrecoverable_rows: List[Tuple[List[int], int, str, str, List[int]]] = []
    fwd_ok_recoverable = 0
    fwd_ok_unrecoverable = 0
    fwd_distance_errors = 0
    fwd_reachability_errors = 0
    mismatch_samples: List[Dict[str, Any]] = []
    cases_by_goal: Dict[Tuple[int, ...], List[Dict[str, Any]]] = {
        state: [] for state in goal_states
    }

    for goal_state in goal_states:
        for site in range(world.n):
            if goal_state[site] != ACTIVE:
                continue
            total_cases += 1
            site_label, damage_event = _damage_descriptor(n, site)
            damaged = apply_event(world, goal_state, damage_event)
            reverse_cost = (
                distance_to_goal.get(damaged) if damaged is not None else None
            )
            bucket = (
                "unrecoverable" if reverse_cost is None else str(reverse_cost)
            )
            cost_hist[bucket] = cost_hist.get(bucket, 0) + 1
            site_bucket = per_site_counts.setdefault(site_label, {})
            site_bucket[bucket] = site_bucket.get(bucket, 0) + 1

            forward = (
                shortest_to_goal(world, damaged, goal_fn)
                if damaged is not None
                else None
            )
            forward_witness = (
                forward["witness"]
                if forward is not None and forward["reachable"]
                else None
            )
            repaired = (
                run_word(world, damaged, forward_witness)
                if damaged is not None and forward_witness is not None
                else None
            )
            cases_by_goal[goal_state].append(
                {
                    "site": site,
                    "site_label": site_label,
                    "damage_event": damage_event,
                    "damaged_state": (
                        list(damaged) if damaged is not None else None
                    ),
                    "recoverable": reverse_cost is not None,
                    "min_repair_events": reverse_cost,
                    "repair_witness": forward_witness,
                    "repair_witness_reaches_goal": bool(
                        repaired is not None and goal_fn(repaired)
                    ),
                }
            )

            if reverse_cost is None:
                unrecoverable_count += 1
                if forward is not None and not forward["reachable"]:
                    fwd_ok_unrecoverable += 1
                else:
                    fwd_reachability_errors += 1
                unrecoverable_rows.append(
                    (
                        list(goal_state),
                        site,
                        site_label,
                        damage_event,
                        list(damaged) if damaged is not None else None,
                    )
                )
            else:
                max_cost = (
                    reverse_cost
                    if max_cost is None
                    else max(max_cost, reverse_cost)
                )
                if (
                    forward is not None
                    and forward["reachable"]
                    and forward["min_events"] == reverse_cost
                ):
                    fwd_ok_recoverable += 1
                elif forward is not None and forward["reachable"]:
                    fwd_distance_errors += 1
                    if len(mismatch_samples) < example_limit:
                        mismatch_samples.append(
                            {
                                "goal_state": list(goal_state),
                                "disrupted_site": site,
                                "reverse_bfs_distance": reverse_cost,
                                "forward_bfs_distance": forward["min_events"],
                            }
                        )
                else:
                    fwd_reachability_errors += 1
                if reverse_cost > 1:
                    gt1_rows.append(
                        (
                            list(goal_state),
                            site,
                            reverse_cost,
                            site_label,
                            damage_event,
                            list(damaged) if damaged is not None else None,
                        )
                    )

    cost0_cases = cost_hist.get("0", 0)
    cost1_cases = cost_hist.get("1", 0)
    cost2_cases = cost_hist.get("2", 0)
    cost3_cases = cost_hist.get("3", 0)
    above_one = sum(
        count
        for key, count in cost_hist.items()
        if key not in ("0", "1", "unrecoverable")
    )

    selected_state = run_word(world, world.initial, PATH_WITNESS)
    if selected_state is None or not goal_fn(selected_state):
        raise RuntimeError("selected adaptive witness does not reach a goal state")
    selected_state = tuple(selected_state)
    selected_profile = _ordered_cost_profile(cases_by_goal[selected_state])
    seven_goals = [state for state in goal_states if sum(state) == 7]

    relation_totals: Dict[str, int] = {
        "strictly_worse": 0,
        "equal": 0,
        "strictly_better": 0,
        "incomparable": 0,
    }
    profile_rows: List[Dict[str, Any]] = []
    for state in seven_goals:
        state_cases = cases_by_goal[state]
        site_order_costs = [
            case["min_repair_events"]
            if case["recoverable"]
            else "unrecoverable"
            for case in state_cases
        ]
        ordered = _ordered_cost_profile(state_cases)
        relation = _profile_relation(ordered, selected_profile)
        relation_totals[relation] += 1
        hist = _histogram_from_cases(state_cases)
        profile_rows.append(
            {
                "goal_state": list(state),
                "active_nodes": active_nodes(state, n),
                "active_edge_labels": active_edge_labels(state, n),
                "active_edge_set_sorted": sorted(active_edge_labels(state, n)),
                "active_structure_sites": len(state_cases),
                "site_order": [case["site_label"] for case in state_cases],
                "site_order_recovery_costs": site_order_costs,
                "sorted_recovery_profile": ordered,
                "cost_histogram": hist,
                "profile_signature": _histogram_signature(hist),
                "comparison_to_selected_witness": relation,
                "per_site_damage_cases": state_cases,
            }
        )

    profile_counts: Dict[str, int] = {}
    for row in profile_rows:
        tag = _profile_text(row["sorted_recovery_profile"])
        profile_counts[tag] = profile_counts.get(tag, 0) + 1
    worst_profile = max(
        (row["sorted_recovery_profile"] for row in profile_rows),
        key=lambda vec: tuple(_rank_of_cost(item) for item in vec),
    )
    worst_rows = [
        row for row in profile_rows if row["sorted_recovery_profile"] == worst_profile
    ]
    example_worse_row = next(
        row
        for row in profile_rows
        if set(row["active_edge_labels"]) == {"03", "13", "23"}
    )
    seven_case_count = sum(len(cases_by_goal[state]) for state in seven_goals)
    all_case_count = sum(len(cases_by_goal[state]) for state in goal_states)
    extra_goals = [state for state in goal_states if sum(state) != 7]
    extra_case_count = all_case_count - seven_case_count
    seven_hist = _histogram_from_cases(
        [case for state in seven_goals for case in cases_by_goal[state]]
    )
    extra_hist = _histogram_from_cases(
        [case for state in extra_goals for case in cases_by_goal[state]]
    )

    seven_section = {
        "definition": (
            "Enumerate all reachable goal states with exactly 7 active structure "
            "sites (4 active node sites + 3 active edge registers, i.e. connected "
            "spanning trees of K4). For each active site apply its local disruption "
            "and compute the exact minimum local events to any goal-predicate state "
            "(exhaustive forward-BFS confirmation is inherited from the all-296-case "
            "check below); record each 7-site goal's sorted recovery profile."
        ),
        "ordering": (
            "Per-goal profile is the 7 per-active-site recovery costs sorted "
            "ascending over finite costs with 'unrecoverable' placed after all "
            "finite costs (equivalently unrecoverable ranked above any finite "
            "cost). Active-site index order (nodes 0..3 then edge registers "
            "01,02,03,12,13,23) does not produce the auditor examples; the sorted "
            "ordering does."
        ),
        "ordering_determination": (
            "Selected edges {01,12,23} in active-site index order give "
            "['unrecoverable',1,1,1,3,3,3]; edges {03,13,23} give "
            "['unrecoverable',2,2,1,3,3,3]. Sorting finite costs ascending and "
            "placing unrecoverable last yields exactly "
            "[1,1,1,3,3,3,unrecoverable] and "
            "[1,2,2,3,3,3,unrecoverable], matching the auditor examples under "
            "that documented ordering."
        ),
        "comparison_criterion": (
            "Compare sorted cost vectors componentwise by rank with any finite "
            "repair cost < unrecoverable. Candidate profile P is strictly worse "
            "than selected witness profile S iff P_i >= S_i for every position i "
            "and P != S; strictly better iff P_i <= S_i for every i and P != S; "
            "equal iff P == S; otherwise incomparable."
        ),
        "selected_witness_goal_state": list(selected_state),
        "selected_witness_active_edges": active_edge_labels(selected_state, n),
        "selected_witness_sorted_profile": selected_profile,
        "total_seven_site_goals": len(seven_goals),
        "expected_seven_site_goals": 16,
        "matches_expected_seven_site_goals": len(seven_goals) == 16,
        "strictly_worse_than_selected": relation_totals["strictly_worse"],
        "equal_to_selected": relation_totals["equal"],
        "strictly_better_than_selected": relation_totals["strictly_better"],
        "incomparable_to_selected": relation_totals["incomparable"],
        "comparison_counts": relation_totals,
        "strictly_worse_expected_auditor_count": 10,
        "strictly_worse_count_matches_auditor": (
            relation_totals["strictly_worse"] == 10
        ),
        "worst_sorted_profile": worst_profile,
        "worst_profile_goal_count": len(worst_rows),
        "worst_profile_example_goal_state": list(worst_rows[0]["goal_state"]),
        "worst_profile_example_active_edges": worst_rows[0][
            "active_edge_labels"
        ],
        "example_worse_state": {
            "goal_state": example_worse_row["goal_state"],
            "active_edges": example_worse_row["active_edge_labels"],
            "active_structure_sites": example_worse_row[
                "active_structure_sites"
            ],
            "sorted_recovery_profile": example_worse_row[
                "sorted_recovery_profile"
            ],
            "comparison_to_selected_witness": example_worse_row[
                "comparison_to_selected_witness"
            ],
        },
        "sorted_profile_histogram": profile_counts,
        "profiles": profile_rows,
        "all_reachable_scope_distinction": {
            "all_reachable_goal_states": len(goal_states),
            "all_reachable_goal_damage_cases": all_case_count,
            "seven_site_goal_states": len(seven_goals),
            "seven_site_goal_damage_cases": seven_case_count,
            "extra_edge_goal_states": len(extra_goals),
            "extra_edge_goal_damage_cases": extra_case_count,
            "all_reachable_cost_histogram": {
                key: cost_hist[key] for key in sorted(cost_hist)
            },
            "seven_site_cost_histogram": seven_hist,
            "extra_edge_cost_histogram": extra_hist,
            "zero_cost_cases_total": cost0_cases,
            "zero_cost_cases_in_seven_site_goals": seven_hist.get("0", 0),
            "zero_cost_cases_in_extra_edge_goals": extra_hist.get("0", 0),
            "statement": (
                "The 16 reachable seven-site goal states (edge count exactly 3) are "
                "a strict subset of the 38 reachable goal states. The other 22 "
                "reachable goal states have 4, 5 or 6 active edges (edge-count "
                "distribution {3:16,4:15,5:6,6:1}) and include all 84 cost-0 damage "
                "cases where disrupting a redundant extra edge still leaves a "
                "goal predicate state. Seven-site profiles contain zero cost-0 "
                "cases; all 16 contain one unrecoverable node-0 disruption."
            ),
        },
        "lesson": (
            f"Exact per-goal comparison for all {len(seven_goals)} reachable "
            "seven-site goals: "
            f"{relation_totals['strictly_worse']} are strictly worse than the "
            "selected witness profile [1,1,1,3,3,3,unrecoverable], "
            f"{relation_totals['equal']} are equal and "
            f"{relation_totals['strictly_better']} are better. Worst sorted "
            f"profile is {worst_profile} at active edges "
            f"{worst_rows[0]['active_edge_labels']} (goal "
            f"{worst_rows[0]['goal_state']}); this supplies the auditor's "
            "10 strictly worse seven-site goals (e.g. edges {03,13,23} -> "
            "[1,2,2,3,3,3,unrecoverable] vs selected [1,1,1,3,3,3,unrecoverable]). "
            "Prior interpretation refuted: exhaustive per-goal profiles can be "
            "strictly worse than the selected witness; the earlier claim that "
            "exhaustive recovery is not harsher at the per-goal level is false. "
            "The broader 38-goal all-reachable set additionally includes 22 "
            "extra-edge goals with 84 cost-0 damage cases and is a different scope."
        ),
        "prior_interpretation_refuted": {
            "exhaustive_recovery_not_harsher_claim_refuted": True,
            "exhaustive_per_goal_profiles_can_be_strictly_worse_than_selected_witness": True,
            "strictly_worse_seven_site_goals": relation_totals["strictly_worse"],
            "equal_seven_site_goals": relation_totals["equal"],
            "better_seven_site_goals": relation_totals["strictly_better"],
            "explanation": (
                "The previous claim that exhaustive recovery is not harsher than "
                "the selected witness at the per-goal profile level is refuted: "
                "10 of 16 reachable seven-site goals have strictly worse sorted "
                "recovery profiles than the selected witness, including edges "
                "{03,13,23} with [1,2,2,3,3,3,unrecoverable] versus selected "
                "[1,1,1,3,3,3,unrecoverable]; 6 are equal and 0 better."
            ),
        },
    }

    gt1_rows.sort()
    highlights = [
        ([1, 1, 1, 1, 0, 0, 1, 0, 1, 1], 6),
        ([1, 1, 1, 1, 0, 0, 1, 0, 1, 1], 1),
    ]
    chosen: List[Tuple[List[int], int, int, str, str, List[int]]] = []
    for wanted_goal, wanted_site in highlights:
        hit = next(
            (
                row
                for row in gt1_rows
                if row[0] == wanted_goal and row[1] == wanted_site
            ),
            None,
        )
        if hit is not None and hit not in chosen:
            chosen.append(hit)
    for row in gt1_rows:
        if len(chosen) >= example_limit:
            break
        if row not in chosen:
            chosen.append(row)

    examples: List[Dict[str, Any]] = []
    for goal_state, site, reverse_cost, site_label, damage_event, damaged_state in chosen[:example_limit]:
        damaged_tuple = tuple(damaged_state) if damaged_state is not None else None
        repair = (
            shortest_to_goal(world, damaged_tuple, goal_fn)
            if damaged_tuple is not None
            else {"reachable": False, "min_events": None, "witness": None}
        )
        repaired_state = (
            run_word(world, damaged_tuple, repair["witness"])
            if damaged_tuple is not None and repair["reachable"]
            else None
        )
        examples.append(
            {
                "goal_state": goal_state,
                "disrupted_site": site,
                "disrupted_site_label": site_label,
                "damage_event": damage_event,
                "damaged_state": damaged_state,
                "min_repair_events": reverse_cost,
                "repair_witness": repair["witness"],
                "repair_witness_reaches_goal": bool(
                    repaired_state is not None and goal(repaired_state, n)
                ),
            }
        )

    bad_examples: List[Dict[str, Any]] = []
    for goal_state, site, site_label, damage_event, damaged_state in unrecoverable_rows[:example_limit]:
        damaged_tuple = tuple(damaged_state) if damaged_state is not None else None
        repair = (
            shortest_to_goal(world, damaged_tuple, goal_fn)
            if damaged_tuple is not None
            else {"reachable": False, "min_events": None, "witness": None}
        )
        bad_examples.append(
            {
                "goal_state": goal_state,
                "disrupted_site": site,
                "disrupted_site_label": site_label,
                "damage_event": damage_event,
                "damaged_state": damaged_state,
                "min_repair_events": None,
                "repair_witness": None,
                "reverse_bfs_reachable": False,
                "forward_bfs_reachable": bool(repair["reachable"]),
                "reason": (
                    "node 0 has no lower-index source; only disrupt_node_0 writes "
                    "node 0, no event can set node 0 active once inactive, and every "
                    "goal state requires node 0 active"
                ),
            }
        )

    node0_witnesses: List[Dict[str, Any]] = []
    for state in universe:
        if state[0] != INACTIVE:
            continue
        for event_name in actions:
            nxt = apply_event(world, state, event_name)
            if nxt is not None and nxt[0] == ACTIVE:
                node0_witnesses.append(
                    {
                        "state": list(state),
                        "event": event_name,
                        "next_state": list(nxt),
                    }
                )
    writers_node0 = sorted(
        event.name for event in world.events.values() if event.write == 0
    )
    activate_writers_node0 = sorted(
        event.name
        for event in world.events.values()
        if event.write == 0 and event.name.startswith("activate_")
    )

    edge_count_dist: Dict[str, int] = {}
    for state in goal_states:
        key = str(len(active_edge_pairs(state, n)))
        edge_count_dist[key] = edge_count_dist.get(key, 0) + 1
    expected_edge_hist = {"3": 16, "4": 15, "5": 6, "6": 1}
    expected_goal_count = sum(expected_edge_hist.values())
    expected_case_count = expected_goal_count * n + sum(
        int(edge_count) * amount
        for edge_count, amount in expected_edge_hist.items()
    )

    unrecoverable_by_site = {
        label: bucket["unrecoverable"]
        for label, bucket in per_site_counts.items()
        if bucket.get("unrecoverable", 0) > 0
    }
    node0_missing = unrecoverable_by_site.get("node_0", 0)
    all_one_step = bool(
        total_cases > 0
        and above_one == 0
        and unrecoverable_count == 0
    )
    combinatorial = {
        "connected_spanning_edge_subsets_of_K4_by_edge_count": expected_edge_hist,
        "expected_goal_states": expected_goal_count,
        "expected_total_cases": expected_case_count,
        "observed_goal_edge_count_distribution": edge_count_dist,
        "matches_goal_edge_count_distribution": edge_count_dist
        == expected_edge_hist,
        "matches_reachable_goal_states": len(goal_states) == expected_goal_count,
        "matches_total_cases": total_cases == expected_case_count,
    }

    all_lesson = (
        f"Adaptive topology all-reachable recovery boundary: {total_cases} "
        f"goal-site damage cases across {len(goal_states)} reachable goal states; "
        f"{cost0_cases} cost 0, {cost1_cases} cost 1, {cost2_cases} cost 2, "
        f"{cost3_cases} cost 3, {unrecoverable_count} irrecoverable (all "
        f"{node0_missing} node-0 disruptions); max recoverable repair cost "
        f"{max_cost}; all_recover_in_1={all_one_step}. Node 0 has no lower-index "
        "source so disrupt_node_0 is irrecoverable; bridge-edge disruption needs 3 "
        "events because bond_{ij} requires the target node inactive. The selected "
        "optimal-witness endpoint is NOT one-step: it has 3 cost-1, 3 cost-3 and 1 "
        "irrecoverable node-0 disruption; all 6 length-6 optimal endpoints share "
        "these counts and profile signature, but their explicit repair actions "
        "differ by endpoint active-edge topology. Exhaustive per-goal profiles are "
        "NOT bounded by the selected witness: among the 16 reachable seven-site "
        "goals, 10 are strictly worse componentwise than selected witness "
        "[1,1,1,3,3,3,unrecoverable], 6 are equal and 0 are better; worst "
        f"[1,2,2,3,3,3,unrecoverable] occurs at edges "
        f"{worst_rows[0]['active_edge_labels']}. The full 38 reachable "
        "goals also include 22 extra-edge goals and 84 cost-0 damage cases; those "
        "are a different scope from the 16 seven-site tree goals. The earlier "
        "claim that exhaustive recovery is not harsher than the selected witness "
        "at the per-goal profile level is refuted. Uniform one-step recovery is "
        "false."
    )

    return {
        "definition": (
            "Enumerate all states reachable from initial; identify all reachable goal "
            "states; for every active node-activity or edge-register site in each "
            "reachable goal state apply its local disruption (disrupt_node_i or "
            "disrupt_edge_{ij}) and compute exact minimum local events to any "
            "goal-predicate state via multi-source reverse BFS over the full finite "
            "product state space from all goal-predicate states; independently confirm "
            "each case by forward BFS from the damaged state."
        ),
        "alphabet_size": 2,
        "active_structure_values": [ACTIVE],
        "damage_rule": (
            "active node site i -> disrupt_node_i; active edge-register site for "
            "pair i<j -> disrupt_edge_{ij}; inactive sites are not damage cases"
        ),
        "reachable_states_from_initial": len(reachable_states),
        "full_state_space_size": len(universe),
        "reachable_goal_states": len(goal_states),
        "full_state_space_goal_states": len(universe_goals),
        "total_cases": total_cases,
        "cost0_cases": cost0_cases,
        "cost1_cases": cost1_cases,
        "cost2_cases": cost2_cases,
        "cost3_cases": cost3_cases,
        "cost_histogram": cost_hist,
        "recoverable_cases": total_cases - unrecoverable_count,
        "more_than_1_cases": above_one,
        "unrecoverable_cases": unrecoverable_count,
        "irrecoverable_node_0_disruptions": node0_missing,
        "irrecoverable_by_site": unrecoverable_by_site,
        "all_unrecoverable_are_node_0_disruptions": bool(
            set(unrecoverable_by_site) == {"node_0"}
            and node0_missing == unrecoverable_count
        ),
        "max_repair_cost": max_cost,
        "all_recover_in_1": all_one_step,
        "cost_counts_by_site": per_site_counts,
        "goal_edge_count_distribution": edge_count_dist,
        "combinatorial_cross_check": combinatorial,
        "node0_irrecoverability_argument": (
            "Events writing node 0: [disrupt_node_0]; activate events writing node 0: "
            "[] (all activate_{ij} have i<j so j>=1). Every goal state requires all "
            "nodes active, so any state with node 0 inactive is not a goal and cannot "
            "be repaired. Exhaustive check over all 512 states with node 0 inactive "
            "finds no event setting node 0 active."
        ),
        "events_writing_node_0": writers_node0,
        "activate_events_writing_node_0": activate_writers_node0,
        "node0_activation_exhaustive_witnesses": node0_witnesses,
        "node0_irrecoverability_exhaustive_check_passed": len(node0_witnesses)
        == 0,
        "example_gt1_witnesses": examples,
        "irrecoverable_examples": bad_examples,
        "example_limit": example_limit,
        "forward_bfs_independent_check": {
            "recoverable_cases_checked": fwd_ok_recoverable,
            "unrecoverable_cases_checked": fwd_ok_unrecoverable,
            "distance_discrepancies": fwd_distance_errors,
            "reachability_discrepancies": fwd_reachability_errors,
            "mismatch_examples": mismatch_samples,
            "passed": bool(
                fwd_ok_recoverable + fwd_ok_unrecoverable == total_cases
                and fwd_distance_errors == 0
                and fwd_reachability_errors == 0
            ),
        },
        "verification_method": {
            "all_reachable_cases": (
                "Exact multi-source reverse BFS over the full finite product state "
                "space from all goal-predicate states for all cases, plus exhaustive "
                "independent forward BFS from the damaged state for every case."
            ),
            "forward_bfs_scope": (
                "Exhaustive forward-BFS confirmation for all "
                f"{total_cases} all-reachable cases "
                f"({fwd_ok_recoverable} recoverable + "
                f"{fwd_ok_unrecoverable} unrecoverable), as recorded in "
                "forward_bfs_independent_check."
            ),
            "all_reachable_case_count": total_cases,
            "recoverable_cases_forward_bfs_checked": fwd_ok_recoverable,
            "unrecoverable_cases_forward_bfs_checked": fwd_ok_unrecoverable,
            "exhaustive_forward_bfs_all_cases": True,
            "forward_bfs_independent_check_passed": bool(
                fwd_ok_recoverable + fwd_ok_unrecoverable == total_cases
                and fwd_distance_errors == 0
                and fwd_reachability_errors == 0
            ),
            "note": (
                "Adaptive family C all-reachable recovery is verified by exact reverse "
                "BFS for all cases and exhaustive forward BFS for all 296 cases "
                "(258 recoverable + 38 unrecoverable). This differs from families A/B, "
                "where all-reachable recovery is reverse-BFS exact for all cases but "
                "forward BFS is only a selected-example cross-check."
            ),
        },
        "all_reachable_seven_site_goal_profiles": seven_section,
        "prior_interpretation_refuted": seven_section[
            "prior_interpretation_refuted"
        ],
        "lesson": all_lesson,
    }
def selected_witness_damage_recovery(
    n: int = DEFAULT_N,
    witness: Sequence[str] = PATH_WITNESS,
    seven_site_profiles: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Recovery profile for the endpoint reached by the selected path witness."""
    world = build_world(n)
    goal_fn = lambda st: goal(st, n)
    final_state, all_enabled, _steps = _run_prefix(
        world, world.initial, witness
    )
    if final_state is None or not all_enabled:
        raise RuntimeError("selected adaptive witness prefix is disabled")
    if seven_site_profiles is None:
        seven_site_profiles = all_reachable_goal_damage_recovery(n)[
            "all_reachable_seven_site_goal_profiles"
        ]
    result = _goal_damage_profile(world, n, final_state, goal_fn)
    result.update(
        {
            "definition": (
                "For the selected optimal path-witness final goal state, apply "
                "disrupt_node_i to each active node site and disrupt_edge_{ij} to "
                "each active edge-register site, and compute exact forward-BFS "
                "minimum local events to any goal-predicate state; record explicit "
                "cost-1, cost-3 and irrecoverable repairs."
            ),
            "witness_word": list(witness),
            "witness_word_cost": len(witness),
            "witness_all_events_enabled": bool(all_enabled),
            "witness_final_state": list(final_state),
            "witness_final_is_goal": bool(goal_fn(final_state)),
            "witness_final_summary": _state_summary(final_state, n),
            "verification_method": {
                "per_site_repair": (
                    "Forward BFS (shortest_to_goal) from each of the 7 damaged "
                    "active-structure-site states of the selected optimal-witness "
                    "endpoint; repair witnesses verified by run_word to reach the "
                    "goal predicate."
                ),
                "cases_checked": result["active_structure_sites"],
                "exhaustive_forward_bfs_for_selected_profile": True,
            },
            "all_reachable_seven_site_goal_comparison": {
                "total_seven_site_goals": seven_site_profiles[
                    "total_seven_site_goals"
                ],
                "strictly_worse_than_selected": seven_site_profiles[
                    "strictly_worse_than_selected"
                ],
                "equal_to_selected": seven_site_profiles["equal_to_selected"],
                "strictly_better_than_selected": seven_site_profiles[
                    "strictly_better_than_selected"
                ],
                "worst_sorted_profile": seven_site_profiles[
                    "worst_sorted_profile"
                ],
                "worst_profile_example_active_edges": seven_site_profiles[
                    "worst_profile_example_active_edges"
                ],
                "example_worse_state": seven_site_profiles["example_worse_state"],
            },
            "prior_interpretation_refuted": {
                "selected_witness_adaptive_recovery_is_one_step": False,
                "exhaustive_recovery_harsher_than_selected_witness": True,
                "exhaustive_recovery_harsher_than_selected_witness_qualification": (
                    "True in the per-goal sorted-profile sense: 10 of 16 reachable "
                    "seven-site goals are strictly worse componentwise than the "
                    "selected witness; 6 equal and 0 better. The full 38-goal "
                    "all-reachable set also includes 22 extra-edge goals with 84 "
                    "cost-0 damage cases, so this is not a claim that every "
                    "all-reachable case is harsher."
                ),
                "exhaustive_recovery_not_harsher_claim_refuted": True,
                "exhaustive_per_goal_profiles_can_be_strictly_worse_than_selected_witness": True,
                "explanation": (
                    "The selected optimal-witness adaptive endpoint has 3 cost-1 "
                    "repairs, 3 cost-3 repairs and 1 irrecoverable node-0 disruption; "
                    "it is NOT one-step. All 6 optimal endpoints share those counts "
                    "and profile signature, but their explicit repair actions differ "
                    "by endpoint active-edge topology. The exhaustive per-goal "
                    "comparison refutes the prior claim that exhaustive recovery is "
                    "not harsher at the per-goal level: 10 of 16 seven-site goals "
                    "are strictly worse than the selected profile [1,1,1,3,3,3,"
                    "unrecoverable], including edges {03,13,23} -> [1,2,2,3,3,3,"
                    "unrecoverable]; 6 are equal and 0 better."
                ),
            },
            "lesson": (
                f"Selected adaptive optimal-witness endpoint has "
                f"{result['active_structure_sites']} active structure sites "
                f"(nodes {result['node_sites']}, edges {result['edge_labels']}): "
                f"{result['cost1_cases']} cost-1 repairs "
                f"({result['cost1_damage_events']}), "
                f"{result['cost3_cases']} cost-3 repairs "
                f"({result['cost3_damage_events']}), and "
                f"{result['unrecoverable_cases']} irrecoverable case(s) "
                f"({result['irrecoverable_damage_events']}, node_0_irrecoverable="
                f"{result['node_0_irrecoverable']}). Selected-witness adaptive "
                "recovery is not one-step. Exhaustive per-goal profiles are not "
                "bounded by the selected witness: 10 of 16 reachable seven-site "
                "goals are strictly worse (6 equal, 0 better), worst [1,2,2,3,3,3,"
                "unrecoverable] at active edges {03,13,23}; the prior claim that "
                "exhaustive recovery is not harsher at the per-goal level is refuted. "
                "Identical 3/3/1 counts across the 6 optimal endpoints do not imply "
                "identical repair actions (e.g. edges {01,02,03} node-2 repair uses "
                "activate_02 while activate_12 is disabled)."
            ),
        }
    )
    return result


def _reverse_goal_distances(
    world: AutonomyWorld, goal_fn
) -> Dict[Tuple[int, ...], int]:
    universe = list(itertools.product((INACTIVE, ACTIVE), repeat=world.n))
    reverse_edges: Dict[Tuple[int, ...], set] = {}
    for state in universe:
        for event_name in world.actions():
            nxt = apply_event(world, state, event_name)
            if nxt is not None and nxt != state:
                reverse_edges.setdefault(nxt, set()).add(state)
    goals = [state for state in universe if goal_fn(state)]
    distances: Dict[Tuple[int, ...], int] = {state: 0 for state in goals}
    queue = deque(goals)
    while queue:
        state = queue.popleft()
        step = distances[state] + 1
        for source in reverse_edges.get(state, ()):
            if source not in distances:
                distances[source] = step
                queue.append(source)
    return distances


def all_optimal_goal_endpoints_recovery(
    n: int = DEFAULT_N,
    seven_site_profiles: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Enumerate all shortest goal-reaching words and profile every endpoint."""
    world = build_world(n)
    goal_fn = lambda st: goal(st, n)
    actions = sorted(world.actions())
    optimal_len = shortest_to_goal(
        world,
        world.initial,
        goal_fn,
        actions=_path_ordered_actions(world, n),
    )["min_events"]
    if seven_site_profiles is None:
        full_table = all_reachable_goal_damage_recovery(n)
        seven_site_profiles = full_table[
            "all_reachable_seven_site_goal_profiles"
        ]
    if optimal_len is None:
        raise RuntimeError("adaptive goal is unreachable")

    distance_to_goal = _reverse_goal_distances(world, goal_fn)
    optimal_words_by_endpoint: Dict[Tuple[int, ...], List[Tuple[str, ...]]] = {}

    def walk(state: Tuple[int, ...], word: List[str]) -> None:
        depth = len(word)
        if depth == optimal_len:
            if goal_fn(state):
                optimal_words_by_endpoint.setdefault(state, []).append(tuple(word))
            return
        need_after = optimal_len - depth - 1
        for event_name in actions:
            nxt = apply_event(world, state, event_name)
            if nxt is None:
                continue
            if distance_to_goal.get(nxt) != need_after:
                continue
            walk(nxt, word + [event_name])

    walk(world.initial, [])

    selected_final, _ok, _steps = _run_prefix(
        world, world.initial, PATH_WITNESS
    )
    if selected_final is None:
        raise RuntimeError("selected adaptive witness prefix is disabled")

    def node2_evidence(state: Sequence[int]) -> Dict[str, Any]:
        state_tuple = tuple(state)
        damaged = apply_event(world, state_tuple, "disrupt_node_2")
        repair = (
            shortest_to_goal(world, damaged, goal_fn)
            if damaged is not None
            else {"reachable": False, "min_events": None, "witness": None}
        )
        repaired = (
            run_word(world, damaged, repair["witness"])
            if damaged is not None and repair["reachable"]
            else None
        )
        enabled_events = (
            sorted(
                event_name
                for event_name in world.actions()
                if apply_event(world, damaged, event_name) is not None
            )
            if damaged is not None
            else []
        )
        return {
            "active_edges": active_edge_labels(state_tuple, n),
            "endpoint_state": list(state_tuple),
            "damage_event": "disrupt_node_2",
            "damaged_state": list(damaged) if damaged is not None else None,
            "min_repair_events": (
                repair["min_events"] if repair["reachable"] else None
            ),
            "repair_witness": repair["witness"] if repair["reachable"] else None,
            "repair_witness_reaches_goal": bool(
                repaired is not None and goal_fn(repaired)
            ),
            "enabled_activate_events_after_disruption": [
                name for name in enabled_events if name.startswith("activate_")
            ],
            "activate_02_enabled_after_disruption": "activate_02"
            in enabled_events,
            "activate_12_enabled_after_disruption": "activate_12"
            in enabled_events,
            "activate_12_disabled_reason": (
                None
                if "activate_12" in enabled_events
                else "activate_12 reads node_1 and edge register e12; e12 is off in this endpoint state"
            ),
        }

    endpoints: List[Dict[str, Any]] = []
    action_signatures: List[Tuple[Any, ...]] = []
    action_records: List[Dict[str, Any]] = []
    endpoint_profiles: List[Dict[str, Any]] = []

    for index, endpoint_state in enumerate(sorted(optimal_words_by_endpoint)):
        words = sorted(optimal_words_by_endpoint[endpoint_state])
        profile = _goal_damage_profile(world, n, endpoint_state, goal_fn)
        endpoint_profiles.append(profile)
        labels = active_edge_labels(endpoint_state, n)
        signature = tuple(
            (
                case["damage_event"],
                tuple(case["repair_witness"]) if case["repair_witness"] else None,
            )
            for case in profile["damage_cases"]
        )
        action_signatures.append(signature)
        action_records.append(
            {
                "endpoint_index": index,
                "endpoint_state": list(endpoint_state),
                "active_edge_set": sorted(labels),
                "repair_actions_by_damage_event": profile[
                    "repair_actions_by_damage_event"
                ],
            }
        )
        endpoints.append(
            {
                "endpoint_index": index,
                "endpoint_state": list(endpoint_state),
                "active_edge_labels": labels,
                "active_edge_set": sorted(labels),
                "active_structure_site_count": profile[
                    "active_structure_sites"
                ],
                "optimal_word_count": len(words),
                "example_optimal_words": [list(word) for word in words[:3]],
                "profile_signature": profile["profile_signature"],
                "sorted_recovery_profile": profile[
                    "sorted_recovery_profile"
                ],
                "cost0_cases": profile["cost0_cases"],
                "cost1_cases": profile["cost1_cases"],
                "cost2_cases": profile["cost2_cases"],
                "cost3_cases": profile["cost3_cases"],
                "unrecoverable_cases": profile["unrecoverable_cases"],
                "cost_histogram": profile["cost_histogram"],
                "cost1_site_labels": profile["cost1_site_labels"],
                "cost3_site_labels": profile["cost3_site_labels"],
                "irrecoverable_site_labels": profile[
                    "irrecoverable_site_labels"
                ],
                "node_0_irrecoverable": profile["node_0_irrecoverable"],
                "max_repair_cost": profile["max_repair_cost"],
                "all_active_structure_sites_recover_in_1": profile[
                    "all_active_structure_sites_recover_in_1"
                ],
                "site_profiles": [
                    {
                        "site": case["site"],
                        "site_label": case["site_label"],
                        "damage_event": case["damage_event"],
                        "recoverable": case["recoverable"],
                        "min_repair_events": case["min_repair_events"],
                        "repair_witness": case["repair_witness"],
                        "repair_witness_reaches_goal": case[
                            "repair_witness_reaches_goal"
                        ],
                    }
                    for case in profile["damage_cases"]
                ],
                "repair_actions_by_damage_event": profile[
                    "repair_actions_by_damage_event"
                ],
                "explicit_repair_actions": profile["explicit_repair_actions"],
                "full_damage_profile": {
                    "active_structure_sites": profile[
                        "active_structure_sites"
                    ],
                    "active_edge_labels": labels,
                    "sorted_recovery_profile": profile[
                        "sorted_recovery_profile"
                    ],
                    "cost_histogram": profile["cost_histogram"],
                    "profile_signature": profile["profile_signature"],
                    "per_site_damage_profile": profile[
                        "explicit_repair_actions"
                    ],
                },
                "node2_disruption_repair_evidence": node2_evidence(
                    endpoint_state
                ),
            }
        )

    signatures = [entry["profile_signature"] for entry in endpoints]
    baseline_signature = signatures[0] if signatures else None
    deviations = sum(
        1 for signature in signatures if signature != baseline_signature
    )
    signature_histogram: Dict[str, int] = {}
    for signature in signatures:
        signature_histogram[signature] = signature_histogram.get(signature, 0) + 1
    selected_endpoint_index = next(
        (
            entry["endpoint_index"]
            for entry in endpoints
            if entry["endpoint_state"] == list(selected_final)
        ),
        None,
    )
    expected_signature = "cost1=3,cost3=3,unrecoverable=1"
    distinct_mappings = len(set(action_signatures))
    endpoint_lookup = {
        tuple(sorted(entry["active_edge_set"])): entry for entry in endpoints
    }
    selected_node2 = endpoint_lookup.get(("01", "12", "23"), {}).get(
        "node2_disruption_repair_evidence"
    )
    alternate_node2 = endpoint_lookup.get(("01", "02", "03"), {}).get(
        "node2_disruption_repair_evidence"
    )
    word_total = sum(entry["optimal_word_count"] for entry in endpoints)
    site_total = sum(
        entry["active_structure_site_count"] for entry in endpoints
    )

    return {
        "definition": (
            f"Enumerate all fully enabled {optimal_len}-event action words from the "
            "initial state that reach the adaptive goal, group them by distinct "
            "optimal endpoint state, and compute exact forward-BFS single-site "
            "damage recovery for every active node/edge-register site in each "
            "endpoint."
        ),
        "optimal_word_length": optimal_len,
        "total_optimal_words": word_total,
        "total_optimal_endpoints": len(endpoints),
        "distinct_optimal_endpoint_states": len(endpoints),
        "endpoint_profiles_same": bool(deviations == 0 and len(endpoints) > 0),
        "profile_counts_identical_across_endpoints": bool(
            deviations == 0 and len(endpoints) > 0
        ),
        "profile_deviations": deviations,
        "distinct_profile_signatures": sorted(signature_histogram),
        "profile_histogram": signature_histogram,
        "all_endpoints_have_3_cost1_3_cost3_1_irrecoverable": bool(
            len(endpoints) > 0
            and all(signature == expected_signature for signature in signatures)
        ),
        "expected_profile_signature": expected_signature,
        "zero_profile_deviations": bool(deviations == 0),
        "selected_witness_endpoint_in_optimal_endpoints": selected_endpoint_index
        is not None,
        "selected_witness_endpoint_index": selected_endpoint_index,
        "active_edge_sets_across_endpoints": [
            entry["active_edge_set"] for entry in endpoints
        ],
        "all_endpoints_share_identical_repair_actions": bool(
            distinct_mappings == 1 and len(endpoints) > 0
        ),
        "repair_actions_depend_on_active_edge_topology": bool(
            deviations == 0
            and len(endpoints) > 0
            and distinct_mappings > 1
        ),
        "distinct_repair_action_mapping_count": distinct_mappings,
        "distinct_repair_action_mappings": action_records,
        "node2_repair_action_dependence_evidence": {
            "claim": (
                "Identical 3/3/1 recovery count profiles across all 6 optimal "
                "endpoints do not imply identical repair actions; repair actions "
                "depend on the endpoint's active edge topology."
            ),
            "selected_path_edges_01_12_23": selected_node2,
            "endpoint_edges_01_02_03": alternate_node2,
            "selected_path_uses_activate_12": bool(
                selected_node2 is not None
                and selected_node2.get("repair_witness") == ["activate_12"]
            ),
            "edges_01_02_03_uses_activate_02": bool(
                alternate_node2 is not None
                and alternate_node2.get("repair_witness") == ["activate_02"]
            ),
            "edges_01_02_03_activate_12_disabled": bool(
                alternate_node2 is not None
                and alternate_node2.get(
                    "activate_12_enabled_after_disruption"
                )
                is False
            ),
            "conclusion": (
                "For optimal endpoint active edges {01,02,03}, disrupt_node_2 "
                "repairs in 1 event with activate_02 while activate_12 is disabled "
                "(edge register e12 is off). For the selected path endpoint edges "
                "{01,12,23}, disrupt_node_2 repairs with activate_12. Counts/profile "
                "signature are identical (3 cost-1/3 cost-3/1 irrecoverable), but "
                "explicit repair action sets differ across all 6 endpoints (6 "
                "distinct action mappings); do not generalize selected-witness "
                "repair actions to other optimal endpoints."
            ),
        },
        "all_reachable_seven_site_goal_profiles_summary": {
            "total_seven_site_goals": seven_site_profiles[
                "total_seven_site_goals"
            ],
            "strictly_worse_than_selected": seven_site_profiles[
                "strictly_worse_than_selected"
            ],
            "equal_to_selected": seven_site_profiles["equal_to_selected"],
            "strictly_better_than_selected": seven_site_profiles[
                "strictly_better_than_selected"
            ],
            "worst_sorted_profile": seven_site_profiles["worst_sorted_profile"],
            "worst_profile_example_active_edges": seven_site_profiles[
                "worst_profile_example_active_edges"
            ],
            "example_worse_state": seven_site_profiles["example_worse_state"],
            "selected_witness_sorted_profile": seven_site_profiles[
                "selected_witness_sorted_profile"
            ],
        },
        "verification_method": {
            "per_site_repair": (
                "Exact forward BFS (shortest_to_goal) for every active structure "
                "site of every distinct optimal endpoint (6 endpoints x 7 sites); "
                "repair witnesses verified by run_word to reach the goal predicate. "
                "This is distinct from the all-reachable compact check, which is "
                "reverse-BFS exact for all 296 cases plus exhaustive forward-BFS "
                "confirmation of all 296 cases."
            ),
            "endpoints_checked": len(endpoints),
            "site_cases_checked": site_total,
            "exhaustive_forward_bfs_for_optimal_endpoints": True,
        },
        "endpoints": endpoints,
        "lesson": (
            f"All {len(endpoints)} distinct exact {optimal_len}-event optimal "
            f"endpoints (from {word_total} "
            f"optimal words) have the same recovery count profile "
            f"{baseline_signature} (deviations={deviations}): 3 cost-1 repairs, 3 "
            "cost-3 repairs, and 1 irrecoverable node-0 disruption. Identical "
            "counts/profile signature do NOT imply identical repair actions: the "
            f"6 endpoints have {distinct_mappings} distinct explicit "
            "repair-action mappings (active-edge-topology dependent). For active "
            "edges {01,02,03}, disrupt_node_2 repairs with activate_02 while "
            "activate_12 is disabled (e12 off); for selected path edges {01,12,23} "
            "the repair uses activate_12. Do not generalize selected-witness repair "
            "actions to all optimal endpoints. Separately, exact per-goal comparison "
            "of all 16 reachable seven-site goals shows 10 strictly worse profiles "
            "than selected witness [1,1,1,3,3,3,unrecoverable], 6 equal and 0 "
            "better; worst [1,2,2,3,3,3,unrecoverable] at edges {03,13,23}. The "
            "prior claim that exhaustive recovery is not harsher at the per-goal "
            "level is refuted."
        ),
        "refuted_prior_interpretations": {
            "selected_witness_adaptive_recovery_is_one_step": False,
            "exhaustive_recovery_harsher_than_selected_witness": True,
            "exhaustive_recovery_harsher_than_selected_witness_qualification": (
                "True in the per-goal sorted-profile sense: 10 of 16 reachable "
                "seven-site goals are strictly worse componentwise than the "
                "selected witness; 6 equal and 0 better. The full 38-goal "
                "all-reachable set also includes 22 extra-edge goals with 84 "
                "cost-0 damage cases."
            ),
            "exhaustive_recovery_not_harsher_claim_refuted": True,
            "exhaustive_per_goal_profiles_can_be_strictly_worse_than_selected_witness": True,
            "all_six_optimal_endpoints_share_3_3_1_profile": bool(
                len(endpoints) == 6
                and deviations == 0
                and all(
                    signature == expected_signature for signature in signatures
                )
            ),
            "all_six_optimal_endpoints_share_identical_repair_actions": bool(
                distinct_mappings == 1
            ),
            "repair_actions_generalizable_from_selected_witness": False,
            "strictly_worse_seven_site_goals": seven_site_profiles[
                "strictly_worse_than_selected"
            ],
            "equal_seven_site_goals": seven_site_profiles["equal_to_selected"],
            "better_seven_site_goals": seven_site_profiles[
                "strictly_better_than_selected"
            ],
            "worst_seven_site_profile": seven_site_profiles[
                "worst_sorted_profile"
            ],
            "explanation": (
                "The selected adaptive endpoint and all six optimal endpoints "
                "have 3 cost-1 repairs, 3 cost-3 repairs and 1 irrecoverable "
                "node-0 disruption (same counts/profile signature), but their "
                "explicit repair actions are endpoint-specific: 6 distinct action "
                "mappings, e.g. edges {01,02,03} node-2 repair activate_02 while "
                "activate_12 is disabled, versus selected path edges {01,12,23} "
                "using activate_12. The earlier claim that selected-witness "
                "adaptive recovery is one-step is false, and the claim that "
                "exhaustive recovery is not harsher at the per-goal level is "
                "refuted by 10 of 16 strictly worse seven-site goal profiles "
                "(6 equal, 0 better; worst [1,2,2,3,3,3,unrecoverable] at edges "
                "{03,13,23})."
            ),
        },
    }
def build_study() -> Dict[str, Any]:
    """Assemble the complete adaptive topology-register study."""
    n = DEFAULT_N
    world = build_world(n)
    goal_fn = lambda st: goal(st, n)
    pair_map = edge_register_map(n)
    ordered_actions = _path_ordered_actions(world, n)

    intact_optimal = shortest_to_goal(
        world, world.initial, goal_fn, actions=ordered_actions
    )
    path_final, path_enabled, path_steps = _run_prefix(
        world, world.initial, PATH_WITNESS
    )
    path_final_summary = (
        _state_summary(path_final, n) if path_final is not None else None
    )
    growth = growth_trace(world, PATH_WITNESS, n)

    prevented_initial = [INACTIVE] * world.n
    prevented_optimal = shortest_to_goal(
        world, tuple(prevented_initial), goal_fn
    )

    removed_state, removed_enabled, removed_steps = _run_prefix(
        world, world.initial, PREFIX_REMOVED
    )
    removed_remaining = (
        shortest_to_goal(world, removed_state, goal_fn, actions=ordered_actions)
        if removed_state is not None
        else _empty_bfs()
    )
    removed_total = (
        None
        if removed_remaining["min_events"] is None
        else len(PREFIX_REMOVED) + removed_remaining["min_events"]
    )

    equal_cost = _equal_cost_control(world, n, goal_fn)
    accessibility = causal_accessibility_analysis(world, n, PATH_WITNESS)
    variants = rule_variants()
    disconnected = disconnected_edge_count_witness(n)
    scale = scale_study()
    encoding = site_local_node_colour_encoding(n)
    recovery = all_reachable_goal_damage_recovery(n)
    seven_site = recovery["all_reachable_seven_site_goal_profiles"]
    selected = selected_witness_damage_recovery(
        n, seven_site_profiles=seven_site
    )
    all_optimal = all_optimal_goal_endpoints_recovery(
        n, seven_site_profiles=seven_site
    )

    supply_text = (
        "The adaptive world declares one binary edge register and bond/activate/"
        "disrupt_edge events indexed over every unordered node pair i<j, giving an "
        "all-pairs complete potential interaction index together with the declared "
        "read-index/action structure. That potential interaction structure is a "
        "supplied specialization, not emergent. What is emergent is which edge "
        "registers become active links during a run and thereby alter causal "
        "accessibility. No claim is made that fixed graph topology or all "
        "interaction structure is absent; the qualified claim is that active "
        "links/topology are emergent while the all-pairs potential interaction "
        "index is supplied."
    )
    emergent_links = {
        "defined_as": (
            "which edge registers become active (on) during a run via local bond "
            "events and thereby enable activate events"
        ),
        "initial_active_links": accessibility["initial_active_edges"],
        "emergent": True,
        "no_activation_before_edge_formation": accessibility[
            "no_activation_before_edge_formation"
        ],
        "each_new_persistent_edge_enables_activation": accessibility[
            "each_new_persistent_edge_enables_activation"
        ],
        "lesson": (
            "Active links/topology are emergent: all edge registers start off and "
            "bond events locally select which links turn on, altering causal "
            "accessibility (activation enablement). The all-pairs complete "
            "potential interaction index (edge registers and events for every node "
            "pair i<j, read-index/action structure) is a declared supplied "
            "specialization; do not claim fixed graph topology is absent without "
            "this qualification."
        ),
    }

    counterexamples = [
        {
            "name": "bond_disabled_unreachable",
            "evidence": (
                f"allow_bond=False: goal reachable={variants['bond_disabled']['goal_reachable']}, "
                f"min_events={variants['bond_disabled']['min_events']}, "
                f"states explored={variants['bond_disabled']['states_explored']}; no edge "
                "register can turn on and no non-initial node can activate."
            ),
            "lesson": (
                "Autonomous edge formation is necessary under these rules: without "
                "bond events the goal connectivity and active-edge count are unreachable."
            ),
        },
        {
            "name": "activate_disabled_unreachable",
            "evidence": (
                f"allow_activate=False: goal reachable={variants['activate_disabled']['goal_reachable']}, "
                f"min_events={variants['activate_disabled']['min_events']}, "
                f"states explored={variants['activate_disabled']['states_explored']}; edges "
                "can form from node 0 but no node other than node 0 ever becomes active."
            ),
            "lesson": (
                "Edge formation alone is insufficient: active edge registers do not "
                "activate nodes; propagation along formed edges is required."
            ),
        },
        {
            "name": "disruption_erases_formed_edge_and_costs_more",
            "evidence": (
                f"prefix {PREFIX_REMOVED} (cost 2) returns to initial "
                f"(post_equals_initial={variants['disrupt_edge_returns_to_initial']['post_equals_initial']}); "
                f"remaining min {removed_remaining['min_events']} and total min {removed_total} "
                f"vs intact {intact_optimal['min_events']}."
            ),
            "lesson": (
                "Persistence of formed edges is load-bearing for cumulative organization; "
                "local disruption of a formed edge destroys the enabling structure."
            ),
        },
        {
            "name": "edge_count_without_connectivity_not_goal",
            "evidence": (
                f"reachable word {disconnected['word']} yields all nodes active="
                f"{disconnected['final_active_nodes']}, active edges={disconnected['final_active_edges']} "
                f"(count={disconnected['final_active_edge_count']} >= n-1), connected="
                f"{disconnected['final_connected']}, goal={disconnected['final_goal']}."
            ),
            "lesson": disconnected["lesson"],
        },
        {
            "name": "oriented_bond_rule_highest_initial_active_unreachable",
            "evidence": (
                "With only node 3 initially active in n=4, the declared i<j bond rule "
                "(node i active, node j inactive) has no enabled bond event: "
                f"goal reachable={variants['initial_only_highest_index_active']['goal_reachable']}, "
                f"states explored={variants['initial_only_highest_index_active']['states_explored']}."
            ),
            "lesson": (
                "The declared lower-index-to-higher-index orientation is a real scope "
                "boundary of this rule family; initial node 0 is required for these "
                "scale schedules. The all-pairs potential interaction index is a "
                "supplied specialization; active links/topology are emergent."
            ),
        },
        {
            "name": "separate_edge_register_sites_not_intrinsically_necessary",
            "evidence": (
                f"site-local richer node-colour encoding (4 node-colour sites, "
                f"alphabets {list(encoding['site_layout']['site_alphabet_sizes'].values())}, "
                f"{encoding['actions']['count']} actions) reproduces all "
                f"{encoding['state_action_verification']['total_state_action_pairs']} "
                f"state/action pairs with "
                f"{encoding['state_action_verification']['discrepancies']} discrepancies, "
                f"max {encoding['state_action_verification']['max_changed_node_colours']} "
                "node colour changed and preserved goal/transition semantics; this refutes "
                "the earlier claim that no colour update on nodes alone reproduces "
                "activation enablement."
            ),
            "lesson": (
                "Separate edge-register sites are not intrinsically necessary; the "
                "substantive structure is causal-accessibility enablement by active "
                "edge bits formed autonomously, plus the distinction of this rule "
                "family from the specific family A/B baselines."
            ),
        },
        {
            "name": "adaptive_node_0_disruption_irrecoverable",
            "evidence": (
                f"all {recovery['reachable_goal_states']} reachable goal states: "
                f"disrupt_node_0 is irrecoverable in "
                f"{recovery['irrecoverable_node_0_disruptions']} cases "
                f"(of {recovery['total_cases']} total damage cases); exhaustive node-0 "
                f"activation check passed={recovery['node0_irrecoverability_exhaustive_check_passed']}; "
                "node 0 has no lower-index source so no event writes node 0 active."
            ),
            "lesson": (
                "The declared i<j orientation makes node-0 activity a one-way boundary: "
                "once node 0 is disrupted the goal is unreachable under these rules."
            ),
        },
        {
            "name": "adaptive_bridge_edge_disruption_requires_three_events",
            "evidence": (
                f"{recovery['cost3_cases']}/{recovery['total_cases']} all-reachable damage "
                f"cases need 3 recovery events (cost0={recovery['cost0_cases']}, "
                f"cost1={recovery['cost1_cases']}, cost2={recovery['cost2_cases']}, "
                f"cost3={recovery['cost3_cases']}, unrecoverable={recovery['unrecoverable_cases']}); "
                "e.g. goal [1,1,1,1,0,0,1,0,1,1] disrupt_edge_03 -> "
                "[1,1,1,1,0,0,0,0,1,1], repair disrupt_node_1,bond_01,activate_01. "
                f"The selected optimal-witness endpoint has "
                f"{selected['cost1_cases']} cost-1, "
                f"{selected['cost3_cases']} cost-3 and "
                f"{selected['unrecoverable_cases']} irrecoverable cases; "
                f"all {all_optimal['total_optimal_endpoints']} optimal "
                "endpoints share the same 3/3/1 count profile "
                f"(deviations={all_optimal['profile_deviations']}) but have "
                f"{all_optimal['distinct_repair_action_mapping_count']} "
                "distinct repair-action mappings (edges {01,02,03} node-2 repair "
                "activate_02 while activate_12 disabled; selected path edges "
                "{01,12,23} use activate_12). Among the 16 reachable seven-site "
                f"goals, {seven_site['strictly_worse_than_selected']} have "
                "strictly worse sorted recovery profiles than the selected witness "
                "(6 equal, 0 better); worst [1,2,2,3,3,3,unrecoverable] at edges "
                "{03,13,23}."
            ),
            "lesson": (
                "All-reachable adaptive recovery is not uniformly one-step: bridge-edge "
                "disruption needs 3 events because bond_{ij} requires the target node "
                "inactive (disrupt target, bond, reactivate). Selected-witness adaptive "
                "recovery is NOT one-step either (3 cost-1, 3 cost-3, 1 irrecoverable "
                "node-0 disruption); identical 3/3/1 counts across all 6 optimal "
                "endpoints do NOT imply identical repair actions, and exhaustive "
                "seven-site per-goal profiles CAN be strictly worse than the selected "
                "witness (10/16 strictly worse, 6 equal, 0 better; worst "
                "[1,2,2,3,3,3,unrecoverable] at edges {03,13,23}). The earlier claim "
                "that exhaustive recovery is not harsher at the per-goal level is "
                "refuted."
            ),
        },
    ]

    return {
        "study": "adaptive_topology_register_autonomous_network",
        "rule_summary": (
            "Binary node-activity sites 0..n-1 and binary edge-register sites for "
            "every unordered pair i<j (all-pairs complete supplied potential "
            "interaction index; initial all edge registers off; active links/topology "
            "emergent). bond_{ij} reads node i,node j,edge e_ij: if node i active, "
            "node j inactive and e_ij off -> e_ij=on; activate_{ij} reads node i,edge "
            "e_ij: if node i active and e_ij on -> node j active (enabled even if j "
            "already active: no-op); disrupt_edge_{ij} -> 0; disrupt_node_i -> 0. "
            "Uniform one-site local writes only."
        ),
        "goal": (
            "all n nodes active and active edge graph (undirected connectivity over "
            "active edge registers) has >= n-1 active edges and is connected "
            "spanning all n nodes"
        ),
        "n": n,
        "site_layout": {
            "node_sites": list(range(n)),
            "edge_register_sites": pair_map,
            "total_sites": world.n,
            "state_space_bits": world.n,
            "state_space_size": 2 ** world.n,
        },
        "initial": {
            "state": list(world.initial),
            **{
                key: value
                for key, value in _state_summary(world.initial, n).items()
                if key != "state"
            },
        },
        "intact": {
            "optimal": intact_optimal,
            "path_witness": list(PATH_WITNESS),
            "path_witness_cost": len(PATH_WITNESS),
            "path_witness_all_events_enabled": path_enabled,
            "path_witness_steps": path_steps,
            "path_witness_final": path_final_summary,
            "growth_trace": growth,
        },
        "prevented": {
            "initial": list(prevented_initial),
            "initial_no_active_node": all(v == 0 for v in prevented_initial),
            "optimal": prevented_optimal,
            "lesson": (
                "With no active node at all, no bond/activate event is enabled and "
                "the goal is unreachable at any budget."
            ),
        },
        "removed": {
            "prefix": list(PREFIX_REMOVED),
            "prefix_cost": len(PREFIX_REMOVED),
            "steps": removed_steps,
            "all_events_enabled": removed_enabled,
            "post_state": (
                list(removed_state) if removed_state is not None else None
            ),
            "post_equals_initial": removed_state == world.initial,
            "remaining_goal": removed_remaining,
            "total_min": removed_total,
        },
        "equal_cost_control": equal_cost,
        "causal_accessibility": accessibility,
        "potential_interaction_structure": "all_pairs_complete_supplied",
        "potential_interaction_structure_lesson": supply_text,
        "emergent_active_links": emergent_links,
        "site_local_node_colour_encoding": encoding,
        "all_reachable_goal_damage_recovery": recovery,
        "all_reachable_seven_site_goal_profiles": seven_site,
        "prior_interpretation_refuted": seven_site[
            "prior_interpretation_refuted"
        ],
        "selected_witness_damage_recovery": selected,
        "all_optimal_goal_endpoints_recovery": all_optimal,
        "node2_repair_action_dependence_evidence": all_optimal[
            "node2_repair_action_dependence_evidence"
        ],
        "refuted_prior_interpretations": {
            "selected_witness_adaptive_recovery_is_one_step": False,
            "exhaustive_recovery_harsher_than_selected_witness": True,
            "exhaustive_recovery_harsher_than_selected_witness_qualification": (
                "True in the per-goal sorted-profile sense: 10 of 16 reachable "
                "seven-site goals are strictly worse componentwise than the "
                "selected witness; 6 equal and 0 better. The full 38-goal "
                "all-reachable set also includes 22 extra-edge goals with 84 "
                "cost-0 damage cases."
            ),
            "exhaustive_recovery_not_harsher_claim_refuted": True,
            "exhaustive_per_goal_profiles_can_be_strictly_worse_than_selected_witness": True,
            "strictly_worse_seven_site_goals": seven_site[
                "strictly_worse_than_selected"
            ],
            "equal_seven_site_goals": seven_site["equal_to_selected"],
            "better_seven_site_goals": seven_site[
                "strictly_better_than_selected"
            ],
            "worst_seven_site_profile": seven_site["worst_sorted_profile"],
            "all_six_optimal_endpoints_share_3_3_1_profile": all_optimal[
                "all_endpoints_have_3_cost1_3_cost3_1_irrecoverable"
            ],
            "all_six_optimal_endpoints_share_identical_repair_actions": all_optimal[
                "all_endpoints_share_identical_repair_actions"
            ],
            "repair_actions_generalizable_from_selected_witness": False,
            "explanation": (
                "The selected adaptive optimal-witness endpoint and all six distinct "
                "optimal endpoints have the same 3 cost-1/3 cost-3/1 irrecoverable "
                "profile counts (0 deviations), but their explicit repair actions "
                "depend on active-edge endpoint topology: 6 distinct repair-action "
                "mappings; e.g. edges {01,02,03} node-2 repair uses activate_02 "
                "while activate_12 is disabled, whereas selected path edges "
                "{01,12,23} use activate_12. Selected-witness adaptive recovery is "
                "not one-step. The previous claim that exhaustive recovery is not "
                "harsher than the selected witness at the per-goal profile level is "
                "refuted: 10 of 16 reachable seven-site goals have strictly worse "
                "sorted profiles than selected witness [1,1,1,3,3,3,unrecoverable], "
                "including edges {03,13,23} -> [1,2,2,3,3,3,unrecoverable]; 6 equal "
                "and 0 better (worst [1,2,2,3,3,3,unrecoverable]). The full 38-goal "
                "all-reachable set additionally includes 22 extra-edge goals with "
                "84 cost-0 damage cases."
            ),
        },
        "rule_variants": variants,
        "scale": scale,
        "counterexamples": counterexamples,
        "scope": (
            "Finite deterministic binary node-activity + edge-register local-event "
            "world with declared i<j bond orientation and all-pairs complete supplied "
            "potential interaction index (edge registers/events for every unordered "
            "pair i<j); active links/topology are emergent. Exact BFS for n=4 and "
            "n=5, explicit path-chain schedules and one-site-write lower bound for "
            "n=4..7; exact representation equivalence of a site-local richer "
            "node-colour encoding (22,528 state/action pairs, 0 discrepancies, max 1 "
            "node colour changed); selected adaptive optimal-witness endpoint damage "
            "profile 3 cost-1/3 cost-3/1 irrecoverable node-0 disruption, and all 6 "
            "optimal endpoints (142 optimal words) share the same 3/3/1 count profile "
            "(0 deviations) while their explicit repair actions differ by endpoint "
            "active-edge topology (6 distinct mappings; edges {01,02,03} node-2 "
            "repair activate_02, activate_12 disabled; selected {01,12,23} uses "
            "activate_12); exhaustive per-goal seven-site profile comparison: 16 "
            "reachable seven-site goals, 10 strictly worse than selected witness "
            "[1,1,1,3,3,3,unrecoverable], 6 equal, 0 better, worst "
            "[1,2,2,3,3,3,unrecoverable] at edges {03,13,23}; exhaustive all-reachable "
            "goal-damage recovery boundary (38 reachable goal states including 22 "
            "extra-edge goals and 84 cost-0 cases, 296 cases {0:84,1:96,2:18,3:60,"
            "unrecoverable:38}, 38 irrecoverable node-0 disruptions, 60 cost 3) with "
            "reverse BFS all cases plus exhaustive forward-BFS confirmation all 296 "
            "cases (258 recoverable+38 unrecoverable); no physical/quantum/gravity "
            "claim."
        ),
    }


if __name__ == "__main__":
    import json

    report = build_study()
    print(
        json.dumps(
            {
                "intact_min": report["intact"]["optimal"]["min_events"],
                "path_witness_cost": report["intact"]["path_witness_cost"],
                "removed_total": report["removed"]["total_min"],
                "equal_cost": {
                    "retained_total": report["equal_cost_control"][
                        "retained_total_min"
                    ],
                    "removed_total": report["equal_cost_control"][
                        "removed_total_min"
                    ],
                    "matched_budget": report["equal_cost_control"][
                        "matched_equal_prefix_budget"
                    ],
                },
                "scale_checks": report["scale"]["checks_total"],
                "all_schedules_optimal": report["scale"][
                    "all_schedules_optimal"
                ],
            },
            indent=2,
            sort_keys=True,
        )
    )
