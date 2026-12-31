"""Stage-1 dialogue study C: adaptive topology-register autonomous network.

Explicit finite local-event world with NO supplied edges or graph topology:
- node-activity sites 0..n-1 (binary: 0 inactive, 1 active);
- one edge-register site per unordered pair {i,j}, i<j (binary: 0 off, 1 on),
  initially all off;
- initial state has only node 0 active (all other nodes inactive, all edge
  registers off).

Uniform one-site-write local events (only one site is written per event):
- ``bond_{i}{j}`` (i<j): reads node i, node j and old edge register e_{ij};
  if node i is active, node j is inactive and e_{ij} is off, writes e_{ij}=1
  (autonomous edge formation);
- ``activate_{i}{j}`` (i<j): reads node i and edge e_{ij}; if node i is active
  and e_{ij} is on, writes node j=1 (propagation along a formed edge);
- ``disrupt_edge_{i}{j}``: writes e_{ij}=0;
- ``disrupt_node_{i}``: writes node i=0.

Goal: all n nodes active, at least n-1 active edges, and the active-edge graph
(undirected connectivity over active edge registers) is connected and spanning
all n nodes.

The edge registers are topology-register sites, not site-colour states: forming
an edge changes which node-activation events are causally enabled.  Before any
edge is formed no node other than node 0 is activatable; each persistent newly
formed edge enables activation of a new node.  This is structurally distinct
from the site-colour scaffold/catalyst/role baselines.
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
        "lesson": (
            "Edge registers are topology-register sites altering causal "
            "accessibility: at the initial state and in every state reachable "
            "without any bond event, no activate event is enabled and at most node "
            "0 is active; each persistent bond event forms an edge that enables "
            "activation of a previously inactive node."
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


def _path_ordered_actions(world: AutonomyWorld, n: int) -> List[str]:
    """Action order that prioritizes the explicit path-chain schedule in BFS."""
    path_actions: List[str] = []
    for i in range(n - 1):
        path_actions.extend([f"bond_{i}{i + 1}", f"activate_{i}{i + 1}"])
    rest = [a for a in world.actions() if a not in path_actions]
    return path_actions + rest


def build_study() -> Dict[str, Any]:
    n = DEFAULT_N
    world = build_world(n)
    goal_fn = lambda st: goal(st, n)
    pair_map = edge_register_map(n)
    ordered_actions = _path_ordered_actions(world, n)

    optimal = shortest_to_goal(
        world, world.initial, goal_fn, actions=ordered_actions
    )
    path_witness_state, path_witness_enabled, path_witness_steps = _run_prefix(
        world, world.initial, PATH_WITNESS
    )
    path_witness_summary = (
        _state_summary(path_witness_state, n) if path_witness_state is not None else None
    )
    trace = growth_trace(world, PATH_WITNESS, n)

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
                f"vs intact {optimal['min_events']}."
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
                "boundary of this rule family (not a supplied topology); initial node 0 "
                "is required for these scale schedules."
            ),
        },
    ]

    return {
        "study": "adaptive_topology_register_autonomous_network",
        "rule_summary": (
            "Binary node-activity sites 0..n-1 and binary edge-register sites for "
            "pairs i<j (initial all off; no supplied active topology). bond_{ij} "
            "reads node i,node j,edge e_ij: if node i active, node j inactive and "
            "e_ij off -> e_ij=on; activate_{ij} reads node i,edge e_ij: if node i "
            "active and e_ij on -> node j active; disrupt_edge_{ij} -> 0; "
            "disrupt_node_i -> 0. Uniform one-site local writes only."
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
            **{k: v for k, v in _state_summary(world.initial, n).items() if k != "state"},
        },
        "intact": {
            "optimal": optimal,
            "path_witness": list(PATH_WITNESS),
            "path_witness_cost": len(PATH_WITNESS),
            "path_witness_all_events_enabled": path_witness_enabled,
            "path_witness_steps": path_witness_steps,
            "path_witness_final": path_witness_summary,
            "growth_trace": trace,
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
            "post_state": list(removed_state) if removed_state is not None else None,
            "post_equals_initial": removed_state == world.initial,
            "remaining_goal": removed_remaining,
            "total_min": removed_total,
        },
        "equal_cost_control": equal_cost,
        "causal_accessibility": accessibility,
        "rule_variants": variants,
        "scale": scale,
        "counterexamples": counterexamples,
        "scope": (
            "Finite deterministic binary node-activity + edge-register local-event "
            "world with declared i<j bond orientation; exact BFS for n=4 and n=5, "
            "explicit path-chain schedules and one-site-write lower bound for "
            "n=4..7; no physical/quantum/gravity claim."
        ),
    }


if __name__ == "__main__":
    import json

    study = build_study()
    print(
        json.dumps(
            {
                "intact_min": study["intact"]["optimal"]["min_events"],
                "path_witness_cost": study["intact"]["path_witness_cost"],
                "removed_total": study["removed"]["total_min"],
                "equal_cost": {
                    "retained_total": study["equal_cost_control"]["retained_total_min"],
                    "removed_total": study["equal_cost_control"]["removed_total_min"],
                    "matched_budget": study["equal_cost_control"]["matched_equal_prefix_budget"],
                },
                "scale_checks": study["scale"]["checks_total"],
                "all_schedules_optimal": study["scale"]["all_schedules_optimal"],
            },
            indent=2,
            sort_keys=True,
        )
    )
