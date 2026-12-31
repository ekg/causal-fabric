"""Independent stdlib-only verifier for Autonomous Organization Dialectic Stage 1.

This module imports NO project modules.  It re-implements the two finite
local-event rule families from their operational definitions and recomputes
exact BFS values (intact/prevented/removed/first-role/repair, equal-cost
retained/removed/no-op intervention controls, rule variants, representation
relabelling, scale schedules, star role-scaffold adjacency path obstruction,
grid2x3 no-catalyze control, condensation organize-on-raw legality, and
cross-family invariants) before comparing them against ``data/raw.json`` and
``data/results.json``.  It also applies >=25 tamper probes across >=6
categories (including the auditor-rework fields) and rejects every one.
"""
from __future__ import annotations

from collections import deque
import copy
import functools
import hashlib
import json
import sys
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"

RAW_SCHEMA = "autonomous_dialectic_stage1_v1"
RESULTS_SCHEMA = "autonomous_dialectic_stage1_results_v1"
GRAPHS = ("path", "cycle", "star", "grid2x3")
LEAN_THEOREMS = [
    "first_writer_necessity",
    "autonomous_accumulation_lower_bound",
    "combined_structure_growth_lower_bound",
]
EXPECTED_RAW_SHA256 = "6fcff0f7b94e1404fa3bf9900f21077d098db37c9a88cacf8171f631125ca116"

# Exact operational rule summaries asserted against raw.rule_summary.
GEN_RULE_SUMMARY = (
    "nucleate raw-pair-2 -> scaffold; grow scaffold neighbor -> scaffold; "
    "role scaffold/role neighbor -> role; catalyze role neighbor -> scaffold "
    "(new generation); disrupt -> vacant; one-site local writes only, no "
    "supplied structure."
)
CON_RULE_SUMMARY = (
    "gather 0 -> 2 if >=2 raw neighbors; condense 2 -> 3 if >=2 raw neighbors; "
    "grow_catalyst 0/1/2 -> 3 if adjacent catalyst; organize 0/1/2 -> 4 if "
    "adjacent catalyst or role (raw 1 permitted); disrupt -> 0; one-site local "
    "writes only."
)
STAR_WITNESS_WORD = ["nucleate_0", "grow_1", "disrupt_0", "role_0", "catalyze_3"]
GRID_NO_CATALYZE_WITNESS = ["nucleate_1", "grow_0", "grow_3", "role_2", "role_4"]
ORGANIZE_ALLOWED_OLD_STATES = [0, 1, 2]
ORGANIZE_RAW_WITNESS_WORD = ["gather_1", "condense_1", "organize_0"]
ORGANIZE_RAW_WITNESS_FINAL_STATE = [4, 3, 1, 0, 0, 0]
ORGANIZE_RAW_SCALE_ROWS = 141

# Generational family values.
VAC, RAW, SCAF, ROLE = 0, 1, 2, 3
GEN_GOAL = "scaffold>=3, role>=2, simple alternating SCAFFOLD-ROLE-SCAFFOLD-ROLE chain length4"
GEN_COUNTEREXAMPLES = [
    "star_topology_blocks_alternating_chain",
    "no_catalyze_costs_extra_disrupt",
    "no_grow_substitutable_by_catalyze",
    "role_scaffold_only_still_reaches_goal",
    "L6_n8_refutes_L_plus_1",
    "L8_n9_refutes_L_plus_1_and_capacity",
    "L4_n5_refutes_n_ge_L_plus_2_capacity",
]
GEN_SCALE_STUDY = "generational_organization_scale_schedules"
GEN_SCALE_MIN_FORMULA = "max(L,5)"
GEN_SCALE_CAPACITY_FORMULA = "n >= max(L,5)"
GEN_SCALE_KEYS = {
    "study",
    "principle",
    "min_events_formula",
    "capacity_formula",
    "rows",
    "checks_total",
    "all_schedules_optimal",
    "exact_n6_L4_check",
    "exact_n6_L6_check",
    "counterexamples",
}
GEN_SCALE_ROW_KEYS = {
    "graph",
    "n",
    "chain_length",
    "events",
    "event_count",
    "expected_min_events",
    "capacity_n_ge_max_L_5",
    "achieved",
    "achieved_counts",
    "chain",
    "final_state",
    "schedule_optimal",
}
GEN_EXACT_CHECK_KEYS = {
    "graph",
    "n",
    "chain_length",
    "reachable",
    "min_events",
    "witness",
    "expected_min_events",
    "matches",
}
GEN_SCALE_CE_KEYS = {
    "name",
    "graphs",
    "n",
    "chain_length",
    "events",
    "event_count",
    "expected_min_events",
    "old_formula_min_events",
    "old_capacity_n_ge_L_plus_2",
    "achieved_by_graph",
    "achieved",
    "lesson",
}
GEN_SCALE_CE_GRAPH_KEYS = {"achieved", "achieved_counts", "chain", "final_state"}
GEN_RAW_KEYS = {
    "study",
    "goal",
    "rule_summary",
    "by_graph",
    "rule_variants_path6",
    "representation_variant",
    "scale",
    "counterexamples",
    "scope",
    "star_role_scaffold_adjacency_witness",
    "intact_no_catalyze_grid",
}
CON_SCALE_KEYS = {
    "principle",
    "rows",
    "checks_total",
    "all_schedules_optimal",
    "exact_n6_bfs_checks",
    "exact_n6_all_match",
}
CON_RAW_KEYS = {
    "study",
    "rule_summary",
    "by_graph",
    "rule_variants_path6",
    "scale",
    "counterexamples",
    "scope",
    "organize_allowed_old_states",
}
RAW_KEYS = {
    "schema",
    "generational_organization",
    "resource_condensation",
    "cross_family",
}
CROSS_KEYS = {
    "study",
    "family_A_role_catalyzed_generations",
    "family_B_resource_condensation",
    "equal_cost_control",
    "shared_principles",
    "tensions_resolved_scoped",
    "scope",
}
CROSS_FA_KEYS = {
    "rule_family",
    "goal",
    "path_intact_min_events",
    "path_removed_total_min",
    "path_prevented_reachable",
    "first_role_intact",
    "first_role_removed_total",
    "star_alternating_goal_reachable",
    "star_count_only_min",
    "scale_formula",
    "scale_checks",
    "scale_all_optimal",
    "representation_invariant",
}
CROSS_FB_KEYS = {
    "rule_family",
    "path_intact_min_events",
    "path_removed_total_min",
    "path_prevented_reachable",
    "first_catalyst_intact",
    "first_role_intact",
    "first_role_removed_total",
    "all_topologies_intact_cost6",
    "all_topologies_prevented_unreachable",
    "all_topologies_removed_total9",
    "scale_formula",
    "scale_checks",
    "scale_all_optimal",
}
RESULTS_KEYS = {"schema", "summary", "data_files"}
SUMMARY_KEYS = {
    "study",
    "generational_organization",
    "resource_condensation",
    "cross_family",
    "lean_theorems",
    "scope",
}
GEN_SUMMARY_SCALE_KEYS = {
    "principle",
    "min_events_formula",
    "capacity_formula",
    "checks_total",
    "all_schedules_optimal",
    "exact_n6_L4_min_events",
    "exact_n6_L4_matches",
    "exact_n6_L6_min_events",
    "exact_n6_L6_matches",
}
CON_SUMMARY_SCALE_KEYS = {
    "checks_total",
    "all_schedules_optimal",
    "exact_n6_all_match",
}
STEP_KEYS = {"step", "event", "state"}
BFS_RESULT_KEYS = {"reachable", "min_events", "witness", "states_explored"}
STAR_WITNESS_KEYS = {
    "all_events_enabled",
    "alternating_chain_length3",
    "alternating_chain_length4",
    "alternating_goal_reached",
    "final_counts",
    "final_state",
    "graph",
    "lesson",
    "newly_catalyzed_scaffold_sites",
    "role_adjacent_newly_catalyzed_scaffold",
    "role_scaffold_adjacency",
    "role_scaffold_adjacent",
    "role_sites",
    "scaffold_sites",
    "star_has_4_vertex_simple_path",
    "star_max_simple_path_vertices",
    "steps",
    "study",
    "valid_word",
    "word",
}
GRID_NO_CATALYZE_KEYS = {
    "allow_catalyze",
    "catalyze_events_in_witness",
    "events_all_enabled",
    "final_adjacency_without_catalysis",
    "final_alternating_chain",
    "final_counts",
    "final_goal",
    "final_state",
    "goal_reachable",
    "graph",
    "lesson",
    "min_events",
    "study",
    "witness",
}
ECC_GOAL_SUCCESS_KEYS = {"retained", "removed"}
ECC_RETAINED_KEYS = {
    "all_events_enabled",
    "formed_state_after_forming_prefix",
    "goal_success_at_matched_budget",
    "idle_disrupt_noop",
    "post_prefix_goal",
    "post_prefix_goal_min",
    "post_state",
    "prefix",
    "prefix_cost",
    "steps",
    "total_min_from_start",
}
ECC_REMOVED_KEYS = {
    "all_events_enabled",
    "goal_success_at_matched_budget",
    "post_equals_initial",
    "post_prefix_goal",
    "post_prefix_goal_min",
    "post_state",
    "prefix",
    "prefix_cost",
    "steps",
    "total_min_from_start",
}
ECC_NOOP_KEYS = {
    "all_events_enabled",
    "matches_removed_total",
    "post_equals_initial",
    "post_prefix_goal",
    "post_prefix_goal_min",
    "post_state",
    "prefix",
    "prefix_cost",
    "steps",
    "total_min_from_start",
}
ECC_KEYS = {
    "equal_prefix_cost",
    "goal_success_at_matched_budget",
    "idle_site",
    "idle_site_initial_vacant",
    "lesson",
    "matched_equal_prefix_budget",
    "noop_equals_removed_total",
    "noop_initial_control",
    "noop_total_min",
    "removed",
    "removed_post_goal_min",
    "removed_total_min",
    "retained",
    "retained_post_goal_min",
    "retained_total_min",
}
ECC_COMPACT_KEYS = {
    "matched_equal_prefix_budget",
    "noop_equals_removed_total",
    "noop_prefix",
    "noop_total_min",
    "prefix_cost",
    "removed_goal_success_at_matched_budget",
    "removed_post_goal_min",
    "removed_prefix",
    "removed_total_min",
    "retained_goal_success_at_matched_budget",
    "retained_post_goal_min",
    "retained_prefix",
    "retained_total_min",
}
GEN_BY_GRAPH_KEYS = {
    "all_single_site_recoverable",
    "budget",
    "causal_enablement",
    "count_only_goal",
    "equal_cost_control",
    "goal",
    "graph",
    "initial",
    "intact",
    "max_repair_cost",
    "prevented",
    "recovery",
    "removed",
    "seed",
}
CON_BY_GRAPH_KEYS = {
    "all_single_site_recoverable",
    "budget",
    "causal_enablement",
    "equal_cost_control",
    "goal",
    "graph",
    "initial",
    "intact",
    "max_repair_cost",
    "prevented",
    "recovery",
    "removed",
    "seed",
}
CROSS_ECC_KEYS = {
    "family_A_role_catalyzed_generations",
    "family_B_resource_condensation",
    "idle_site",
    "lesson",
}
CROSS_ECC_A_KEYS = {
    "lesson",
    "matched_equal_prefix_budget",
    "noop_equals_removed_total",
    "noop_prefix",
    "noop_total_min",
    "path_cycle_grid_consistent",
    "per_graph",
    "prefix_cost",
    "removed_goal_success_at_matched_budget",
    "removed_post_goal_min",
    "removed_prefix",
    "removed_total_min",
    "retained_goal_success_at_matched_budget",
    "retained_post_goal_min",
    "retained_prefix",
    "retained_total_min",
    "star_matched_equal_prefix_budget",
    "star_note",
}
CROSS_ECC_B_KEYS = {
    "all_four_graphs_consistent",
    "lesson",
    "matched_equal_prefix_budget",
    "noop_equals_removed_total",
    "noop_prefix",
    "noop_total_min",
    "per_graph",
    "prefix_cost",
    "removed_goal_success_at_matched_budget",
    "removed_post_goal_min",
    "removed_prefix",
    "removed_total_min",
    "retained_goal_success_at_matched_budget",
    "retained_post_goal_min",
    "retained_prefix",
    "retained_total_min",
}
CROSS_ECC_PER_GRAPH_KEYS = {
    "equal_prefix_cost",
    "idle_site",
    "lesson",
    "matched_equal_prefix_budget",
    "noop_equals_removed_total",
    "noop_post_equals_initial",
    "noop_prefix",
    "noop_total_min",
    "prefix_cost",
    "removed_goal_success_at_matched_budget",
    "removed_post_equals_initial",
    "removed_post_goal_min",
    "removed_post_state",
    "removed_prefix",
    "removed_total_min",
    "retained_goal_success_at_matched_budget",
    "retained_idle_disrupt_noop",
    "retained_post_goal_min",
    "retained_post_state",
    "retained_prefix",
    "retained_total_min",
}

# Resource-condensation family values.
CVAC, CRAW, CDOUBLE, CCAT, CROLE = 0, 1, 2, 3, 4
CON_GOAL = "catalyst>=3 and role>=2"
CON_COUNTEREXAMPLES = [
    "threshold_exceeds_local_degree",
    "single_raw_seeds_under_threshold1",
    "no_catalyst_growth_stops_goal",
    "no_role_rule_blocks_product",
]

CROSS_STUDY = "cross_family_synthesis_autonomous_cumulative_organization"
TENSIONS_KEYS = [
    "autonomous_vs_supplied",
    "cumulative_not_isolated",
    "intact_prevented_removed",
    "physical_lifts",
    "rules_topology_representation_scale",
    "universal_necessity",
]
SHARED_PRINCIPLES_COUNT = 9


# ---------------------------------------------------------------------------
# Independent local-event models
# ---------------------------------------------------------------------------

def adjacency(graph: str, n: int = 6) -> Tuple[Tuple[int, ...], ...]:
    if graph == "path":
        edges = [(i, i + 1) for i in range(n - 1)]
    elif graph == "cycle":
        edges = [(i, (i + 1) % n) for i in range(n)]
    elif graph == "star":
        edges = [(0, i) for i in range(1, n)]
    elif graph == "grid2x3":
        edges = [(0, 1), (1, 2), (3, 4), (4, 5), (0, 3), (1, 4), (2, 5)]
    else:
        raise ValueError(graph)
    adj = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    return tuple(tuple(sorted(a)) for a in adj)


def gen_actions(n: int, allow_catalyze: bool = True, allow_grow: bool = True) -> Tuple[str, ...]:
    acts: List[str] = []
    for i in range(n):
        acts.append(f"nucleate_{i}")
        if allow_grow:
            acts.append(f"grow_{i}")
        acts.append(f"role_{i}")
        if allow_catalyze:
            acts.append(f"catalyze_{i}")
        acts.append(f"disrupt_{i}")
    return tuple(sorted(acts))


def gen_step(
    state: Tuple[int, ...],
    act: str,
    graph: str = "path",
    n: int = 6,
    allow_catalyze: bool = True,
    allow_grow: bool = True,
    role_rule: str = "scaffold_or_role",
) -> Optional[Tuple[int, ...]]:
    adj = adjacency(graph, n)
    kind, i_s = act.split("_")
    i = int(i_s)
    reads = [state[j] for j in adj[i]]
    old = state[i]
    if kind == "nucleate":
        if old == VAC and sum(1 for v in reads if v == RAW) >= 2:
            new = SCAF
        else:
            return None
    elif kind == "grow":
        if not allow_grow:
            return None
        if old in (VAC, RAW) and any(v == SCAF for v in reads):
            new = SCAF
        else:
            return None
    elif kind == "role":
        if role_rule == "scaffold_or_role":
            ok = old in (VAC, RAW) and any(v in (SCAF, ROLE) for v in reads)
        elif role_rule == "scaffold_only":
            ok = old == VAC and any(v == SCAF for v in reads)
        else:
            raise ValueError(role_rule)
        if not ok:
            return None
        new = ROLE
    elif kind == "catalyze":
        if not allow_catalyze:
            return None
        if old == VAC and any(v == ROLE for v in reads):
            new = SCAF
        else:
            return None
    elif kind == "disrupt":
        new = VAC
    else:
        return None
    out = list(state)
    out[i] = new
    return tuple(out)


def gen_counts(state: Tuple[int, ...]) -> Dict[str, int]:
    return {
        "raw": state.count(RAW),
        "scaffold": state.count(SCAF),
        "role": state.count(ROLE),
        "vacant": state.count(VAC),
    }


def alternating_chain(
    state: Tuple[int, ...], nbs: Tuple[Tuple[int, ...], ...], length: int = 4
) -> Optional[List[int]]:
    def dfs(path: List[int]) -> Optional[List[int]]:
        if len(path) == length:
            return path[:]
        last = path[-1]
        want = ROLE if state[last] == SCAF else (SCAF if state[last] == ROLE else None)
        if want is None:
            return None
        for v in nbs[last]:
            if v in path or state[v] != want:
                continue
            r = dfs(path + [v])
            if r is not None:
                return r
        return None

    for start in range(len(state)):
        if state[start] in (SCAF, ROLE):
            r = dfs([start])
            if r is not None:
                return r
    return None


def longest_simple_path_vertices(nbs: Tuple[Tuple[int, ...], ...]) -> int:
    """Exhaustive longest simple path length in vertices (small finite graphs)."""
    best = 0

    def dfs(v: int, visited: set, length: int) -> None:
        nonlocal best
        if length > best:
            best = length
        for w in nbs[v]:
            if w not in visited:
                visited.add(w)
                dfs(w, visited, length + 1)
                visited.remove(w)

    for start in range(len(nbs)):
        dfs(start, {start}, 1)
    return best


def gen_goal(state: Tuple[int, ...], graph: str = "path", n: int = 6, chain_len: int = 4) -> bool:
    c = gen_counts(state)
    if not (c["scaffold"] >= 3 and c["role"] >= 2):
        return False
    return alternating_chain(state, adjacency(graph, n), chain_len) is not None


def gen_count_goal(state: Tuple[int, ...]) -> bool:
    c = gen_counts(state)
    return c["scaffold"] >= 3 and c["role"] >= 2


def gen_initial(graph: str) -> Tuple[Tuple[int, ...], Tuple[int, ...], int]:
    n = 6
    if graph == "star":
        ini = [0] * n
        ini[1] = RAW
        ini[2] = RAW
        prev = [0] * n
        prev[2] = RAW
        seed = 0
    else:
        ini = [0] * n
        ini[0] = RAW
        ini[2] = RAW
        prev = [0] * n
        prev[2] = RAW
        seed = 1
    return tuple(ini), tuple(prev), seed


def con_actions(n: int, allow_grow: bool = True, allow_organize: bool = True) -> Tuple[str, ...]:
    acts: List[str] = []
    for i in range(n):
        acts.append(f"gather_{i}")
        acts.append(f"condense_{i}")
        if allow_grow:
            acts.append(f"grow_catalyst_{i}")
        if allow_organize:
            acts.append(f"organize_{i}")
        acts.append(f"disrupt_{i}")
    return tuple(sorted(acts))


def con_step(
    state: Tuple[int, ...],
    act: str,
    graph: str = "path",
    n: int = 6,
    gather_threshold: int = 2,
    condense_threshold: int = 2,
    allow_grow: bool = True,
    allow_organize: bool = True,
) -> Optional[Tuple[int, ...]]:
    adj = adjacency(graph, n)
    kind, i_s = act.rsplit("_", 1)
    i = int(i_s)
    reads = [state[j] for j in adj[i]]
    old = state[i]
    if kind == "gather":
        if old == CVAC and sum(1 for v in reads if v == CRAW) >= gather_threshold:
            new = CDOUBLE
        else:
            return None
    elif kind == "condense":
        if old == CDOUBLE and sum(1 for v in reads if v == CRAW) >= condense_threshold:
            new = CCAT
        else:
            return None
    elif kind == "grow_catalyst":
        if not allow_grow:
            return None
        if old in (CVAC, CRAW, CDOUBLE) and any(v == CCAT for v in reads):
            new = CCAT
        else:
            return None
    elif kind == "organize":
        if not allow_organize:
            return None
        if old in (CVAC, CRAW, CDOUBLE) and any(v in (CCAT, CROLE) for v in reads):
            new = CROLE
        else:
            return None
    elif kind == "disrupt":
        new = CVAC
    else:
        return None
    out = list(state)
    out[i] = new
    return tuple(out)


def con_counts(state: Tuple[int, ...]) -> Dict[str, int]:
    return {
        "raw": state.count(CRAW),
        "double": state.count(CDOUBLE),
        "catalyst": state.count(CCAT),
        "role": state.count(CROLE),
        "vacant": state.count(CVAC),
    }


def con_goal(state: Tuple[int, ...]) -> bool:
    c = con_counts(state)
    return c["catalyst"] >= 3 and c["role"] >= 2


def con_initial(graph: str) -> Tuple[Tuple[int, ...], Tuple[int, ...], int]:
    n = 6
    if graph == "star":
        ini = [0] * n
        ini[1] = CRAW
        ini[2] = CRAW
        prev = [0] * n
        prev[2] = CRAW
        seed = 0
    else:
        ini = [0] * n
        ini[0] = CRAW
        ini[2] = CRAW
        prev = [0] * n
        prev[2] = CRAW
        seed = 1
    return tuple(ini), tuple(prev), seed


# ---------------------------------------------------------------------------
# Exact BFS / reachability helpers (same semantics as finite local-event search)
# ---------------------------------------------------------------------------

def _bfs(
    step: Callable[[Tuple[int, ...], str], Optional[Tuple[int, ...]]],
    actions: Sequence[str],
    init: Tuple[int, ...],
    goal: Callable[[Tuple[int, ...]], bool],
    max_budget: Optional[int] = None,
) -> Dict[str, Any]:
    if goal(init):
        return {"reachable": True, "min_events": 0, "witness": [], "states_explored": 1}
    q = deque([init])
    parent: Dict[Tuple[int, ...], Tuple[Optional[Tuple[int, ...]], Optional[str]]] = {init: (None, None)}
    dist = {init: 0}
    while q:
        st = q.popleft()
        d = dist[st]
        if max_budget is not None and d >= max_budget:
            continue
        for a in actions:
            nxt = step(st, a)
            if nxt is None or nxt in parent:
                continue
            parent[nxt] = (st, a)
            dist[nxt] = d + 1
            if goal(nxt):
                word: List[str] = []
                cur = nxt
                while parent[cur][0] is not None:
                    prev, act = parent[cur]
                    word.append(act)  # type: ignore[arg-type]
                    cur = prev  # type: ignore[assignment]
                return {
                    "reachable": True,
                    "min_events": d + 1,
                    "witness": list(reversed(word)),
                    "states_explored": len(parent),
                }
            q.append(nxt)
    return {
        "reachable": False,
        "min_events": None,
        "witness": None,
        "states_explored": len(parent),
    }


def _reachable_states(
    step: Callable[[Tuple[int, ...], str], Optional[Tuple[int, ...]]],
    actions: Sequence[str],
    init: Tuple[int, ...],
    budget: int,
) -> set:
    seen = {init}
    q = deque([(init, 0)])
    while q:
        st, d = q.popleft()
        if d >= budget:
            continue
        for a in actions:
            nxt = step(st, a)
            if nxt is not None and nxt not in seen:
                seen.add(nxt)
                q.append((nxt, d + 1))
    return seen


def _run_prefix(
    step: Callable[[Tuple[int, ...], str], Optional[Tuple[int, ...]]],
    initial: Tuple[int, ...],
    prefix: Sequence[str],
) -> Tuple[Optional[Tuple[int, ...]], bool, List[Dict[str, Any]]]:
    """Execute a prefix; return (final_state, all_enabled, steps)."""
    cur: Optional[Tuple[int, ...]] = initial
    steps: List[Dict[str, Any]] = [{"step": 0, "event": None, "state": list(cur)}]
    all_enabled = True
    for k, act in enumerate(prefix, 1):
        nxt = step(cur, act) if cur is not None else None
        if nxt is None:
            all_enabled = False
            cur = None
            break
        cur = nxt
        steps.append({"step": k, "event": act, "state": list(cur)})
    return cur, all_enabled, steps


def _goal_within(
    step: Callable[[Tuple[int, ...], str], Optional[Tuple[int, ...]]],
    actions: Sequence[str],
    state: Optional[Tuple[int, ...]],
    budget: Optional[int],
    goal: Callable[[Tuple[int, ...]], bool],
) -> bool:
    if state is None or budget is None or budget < 0:
        return False
    return any(goal(x) for x in _reachable_states(step, actions, state, budget))


def _equal_cost_control(
    step: Callable[[Tuple[int, ...], str], Optional[Tuple[int, ...]]],
    actions: Sequence[str],
    initial: Tuple[int, ...],
    goal: Callable[[Tuple[int, ...]], bool],
    retained_prefix: Sequence[str],
    formed_prefix: Sequence[str],
    removed_prefix: Sequence[str],
    noop_prefix: Sequence[str],
    idle_site: int = 5,
) -> Dict[str, Any]:
    """Independently recompute the equal-cost retained/removed/no-op control."""
    empty = {
        "reachable": False,
        "min_events": None,
        "witness": None,
        "states_explored": 0,
    }

    def _total(prefix_cost: int, res: Dict[str, Any]) -> Optional[int]:
        return None if res["min_events"] is None else prefix_cost + res["min_events"]

    retained_state, retained_enabled, retained_steps = _run_prefix(
        step, initial, retained_prefix
    )
    formed_state, formed_enabled, _ = _run_prefix(step, initial, formed_prefix)
    removed_state, removed_enabled, removed_steps = _run_prefix(
        step, initial, removed_prefix
    )
    noop_state, noop_enabled, noop_steps = _run_prefix(step, initial, noop_prefix)

    retained_goal = (
        _bfs(step, actions, retained_state, goal)
        if retained_state is not None
        else dict(empty)
    )
    removed_goal = (
        _bfs(step, actions, removed_state, goal)
        if removed_state is not None
        else dict(empty)
    )
    noop_goal = (
        _bfs(step, actions, noop_state, goal)
        if noop_state is not None
        else dict(empty)
    )
    retained_total = _total(len(retained_prefix), retained_goal)
    removed_total = _total(len(removed_prefix), removed_goal)
    noop_total = _total(len(noop_prefix), noop_goal)
    matched_budget = retained_total if retained_goal["reachable"] else None
    if matched_budget is not None:
        retained_success = _goal_within(
            step, actions, retained_state, matched_budget - len(retained_prefix), goal
        )
        removed_success = _goal_within(
            step, actions, removed_state, matched_budget - len(removed_prefix), goal
        )
    else:
        retained_success = False
        removed_success = False
    idle_noop = bool(
        retained_enabled and formed_enabled and retained_state == formed_state
    )
    noop_matches_removed = noop_total == removed_total
    removed_post_eq_initial = removed_state == tuple(initial)
    noop_post_eq_initial = noop_state == tuple(initial)
    return {
        "idle_site": idle_site,
        "idle_site_initial_vacant": initial[idle_site] == VAC if idle_site < len(initial) else None,
        "retained": {
            "prefix": list(retained_prefix),
            "prefix_cost": len(retained_prefix),
            "steps": retained_steps,
            "all_events_enabled": retained_enabled,
            "idle_disrupt_noop": idle_noop,
            "formed_state_after_forming_prefix": (
                list(formed_state) if formed_state is not None else None
            ),
            "post_state": list(retained_state) if retained_state is not None else None,
            "post_prefix_goal": dict(retained_goal),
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
            "post_prefix_goal": dict(removed_goal),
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
            "post_prefix_goal": dict(noop_goal),
            "post_prefix_goal_min": noop_goal["min_events"],
            "total_min_from_start": noop_total,
            "matches_removed_total": noop_matches_removed,
        },
        "noop_total_min": noop_total,
        "noop_equals_removed_total": noop_matches_removed,
    }


def _recovery(
    step: Callable[[Tuple[int, ...], str], Optional[Tuple[int, ...]]],
    actions: Sequence[str],
    init: Tuple[int, ...],
    witness: Optional[List[str]],
    goal: Callable[[Tuple[int, ...]], bool],
    n: int,
    structure_values: Iterable[int],
) -> List[Dict[str, Any]]:
    if witness is None:
        return []
    final = init
    for a in witness:
        nxt = step(final, a)
        if nxt is None:
            raise RuntimeError(f"disabled witness action {a}")
        final = nxt
    rec: List[Dict[str, Any]] = []
    allowed = set(structure_values)
    for i in range(n):
        if final[i] in allowed:
            dmg = step(final, f"disrupt_{i}")
            rep = _bfs(step, actions, dmg, goal)
            rec.append(
                {
                    "site": i,
                    "value": final[i],
                    "recoverable": rep["reachable"],
                    "min_repair_events": rep["min_events"],
                    "repair_witness": rep["witness"],
                }
            )
    return rec


def _gen_trace(
    step: Callable[[Tuple[int, ...], str], Optional[Tuple[int, ...]]],
    init: Tuple[int, ...],
    witness: List[str],
    goal: Callable[[Tuple[int, ...]], bool],
    nbs: Tuple[Tuple[int, ...], ...],
) -> Dict[str, Any]:
    st = init
    steps = [
        {
            "step": 0,
            "event": None,
            "state": list(st),
            **gen_counts(st),
            "chain": alternating_chain(st, nbs),
        }
    ]
    organized = [gen_counts(st)["scaffold"] + gen_counts(st)["role"]]
    for k, a in enumerate(witness, 1):
        nxt = step(st, a)
        if nxt is None:
            raise RuntimeError(f"disabled witness action {a}")
        st = nxt
        c = gen_counts(st)
        organized.append(c["scaffold"] + c["role"])
        steps.append(
            {
                "step": k,
                "event": a,
                "state": list(st),
                **c,
                "chain": alternating_chain(st, nbs),
            }
        )
    return {
        "steps": steps,
        "organized_counts": organized,
        "strictly_cumulative": all(
            organized[i + 1] == organized[i] + 1 for i in range(len(organized) - 1)
        ),
        "final_goal": goal(st),
    }


def _con_trace(
    step: Callable[[Tuple[int, ...], str], Optional[Tuple[int, ...]]],
    init: Tuple[int, ...],
    witness: List[str],
    goal: Callable[[Tuple[int, ...]], bool],
) -> Dict[str, Any]:
    st = init
    steps = [{"step": 0, "event": None, "state": list(st), **con_counts(st)}]
    for k, a in enumerate(witness, 1):
        nxt = step(st, a)
        if nxt is None:
            raise RuntimeError(f"disabled witness action {a}")
        st = nxt
        steps.append({"step": k, "event": a, "state": list(st), **con_counts(st)})
    return {"steps": steps, "final_goal": goal(st)}


# ---------------------------------------------------------------------------
# Independent expected structures
# ---------------------------------------------------------------------------

def _gen_schedule(L: int) -> List[str]:
    """Explicit local schedule for even alternating chain length L >= 4."""
    if L == 4:
        return ["nucleate_1", "role_2", "catalyze_3", "role_4", "grow_0"]
    if L < 6 or L % 2 != 0:
        raise ValueError("scale study supports even chain lengths L>=4")
    return ["nucleate_1", "role_0", "role_2"] + [
        ("catalyze_" if site % 2 == 1 else "role_") + str(site)
        for site in range(3, L)
    ]


def _gen_eval_schedule(graph: str, n: int, L: int, word: Sequence[str]) -> Dict[str, Any]:
    state: Optional[Tuple[int, ...]] = tuple(
        RAW if i in (0, 2) else VAC for i in range(n)
    )
    ok = True
    for act in word:
        nxt = gen_step(state, act, graph, n)
        if nxt is None:
            ok = False
            break
        state = nxt
    c = gen_counts(state)
    chain = alternating_chain(state, adjacency(graph, n), L)
    return {
        "achieved": bool(
            ok and chain is not None and c["scaffold"] >= 3 and c["role"] >= 2
        ),
        "achieved_counts": {"scaffold": c["scaffold"], "role": c["role"]},
        "chain": chain,
        "final_state": list(state),
    }


def _gen_scale_counterexample(
    name: str, n: int, L: int, old_formula_min: int
) -> Dict[str, Any]:
    word = _gen_schedule(L)
    by_graph = {
        g: _gen_eval_schedule(g, n, L, word) for g in ("path", "cycle")
    }
    return {
        "name": name,
        "graphs": ["path", "cycle"],
        "n": n,
        "chain_length": L,
        "events": word,
        "event_count": len(word),
        "expected_min_events": max(L, 5),
        "old_formula_min_events": old_formula_min,
        "old_capacity_n_ge_L_plus_2": n >= L + 2,
        "achieved_by_graph": by_graph,
        "achieved": all(v["achieved"] for v in by_graph.values()),
    }


def _star_witness_expected() -> Dict[str, Any]:
    """Independently simulate the star6 role-scaffold adjacency witness."""
    ini, _, _ = gen_initial("star")
    nbs = adjacency("star", 6)
    step = lambda st, a: gen_step(st, a, "star", 6)
    final, enabled, steps = _run_prefix(step, ini, STAR_WITNESS_WORD)
    roles = [i for i, v in enumerate(final) if v == ROLE] if final is not None else []
    scaffolds = [i for i, v in enumerate(final) if v == SCAF] if final is not None else []
    adjacency_map = (
        {str(r): [s for s in nbs[r] if final[s] == SCAF] for r in roles}
        if final is not None
        else {}
    )
    catalyzed_sites = [
        int(a.rsplit("_", 1)[1]) for a in STAR_WITNESS_WORD if a.startswith("catalyze_")
    ]
    catalyzed_in_final = [
        s for s in catalyzed_sites if final is not None and final[s] == SCAF
    ]
    role_adj_new = bool(
        final is not None
        and any(
            s in adjacency_map.get(str(r), [])
            for r in roles
            for s in catalyzed_in_final
        )
    )
    chain3 = alternating_chain(final, nbs, 3) if final is not None else None
    chain4 = alternating_chain(final, nbs, 4) if final is not None else None
    max_path = longest_simple_path_vertices(nbs)
    return {
        "study": "star_role_scaffold_adjacency_witness",
        "graph": "star6",
        "word": list(STAR_WITNESS_WORD),
        "valid_word": bool(enabled),
        "all_events_enabled": bool(enabled),
        "steps": steps,
        "final_state": list(final) if final is not None else None,
        "final_counts": gen_counts(final) if final is not None else None,
        "role_sites": roles,
        "scaffold_sites": scaffolds,
        "role_scaffold_adjacency": adjacency_map,
        "role_scaffold_adjacent": bool(adjacency_map),
        "newly_catalyzed_scaffold_sites": catalyzed_in_final,
        "role_adjacent_newly_catalyzed_scaffold": role_adj_new,
        "alternating_chain_length3": chain3,
        "alternating_chain_length4": chain4,
        "star_max_simple_path_vertices": max_path,
        "star_has_4_vertex_simple_path": max_path >= 4,
        "alternating_goal_reached": bool(
            final is not None and gen_goal(final, "star", 6, 4)
        ),
    }


def _grid_no_catalyze_expected() -> Dict[str, Any]:
    """Independently recompute the grid2x3 alternating-chain reachability with
    the catalyze rule disabled."""
    ini, _, _ = gen_initial("grid2x3")
    acts = gen_actions(6, allow_catalyze=False)
    step = lambda st, a: gen_step(st, a, "grid2x3", 6, allow_catalyze=False)
    goal = lambda st: gen_goal(st, "grid2x3", 6, 4)
    res = _bfs(step, acts, ini, goal)
    witness = res["witness"] or []
    final: Optional[Tuple[int, ...]] = ini
    for a in witness:
        nxt = step(final, a) if final is not None else None
        if nxt is None:
            final = None
            break
        final = nxt
    chain = (
        alternating_chain(final, adjacency("grid2x3", 6), 4)
        if final is not None
        else None
    )
    catalyze_events = sum(1 for a in witness if a.startswith("catalyze_"))
    return {
        "study": "grid2x3_no_catalyze_control",
        "graph": "grid2x3",
        "allow_catalyze": False,
        "goal_reachable": res["reachable"],
        "min_events": res["min_events"],
        "witness": res["witness"],
        "events_all_enabled": final is not None,
        "catalyze_events_in_witness": catalyze_events,
        "final_state": list(final) if final is not None else None,
        "final_counts": gen_counts(final) if final is not None else None,
        "final_alternating_chain": chain,
        "final_goal": bool(final is not None and goal(final)),
        "final_adjacency_without_catalysis": bool(
            chain is not None and catalyze_events == 0
        ),
    }


_EC_OUTCOME_FIELDS = (
    "prefix_cost",
    "retained_post_goal_min",
    "removed_post_goal_min",
    "retained_total_min",
    "removed_total_min",
    "matched_equal_prefix_budget",
    "retained_goal_success_at_matched_budget",
    "removed_goal_success_at_matched_budget",
    "noop_total_min",
    "noop_equals_removed_total",
)
_EC_FIELDS = (
    "retained_prefix",
    "removed_prefix",
    "noop_prefix",
    "prefix_cost",
    "retained_post_goal_min",
    "removed_post_goal_min",
    "retained_total_min",
    "removed_total_min",
    "matched_equal_prefix_budget",
    "retained_goal_success_at_matched_budget",
    "removed_goal_success_at_matched_budget",
    "noop_total_min",
    "noop_equals_removed_total",
)


def _ec_summary(ec: Dict[str, Any]) -> Dict[str, Any]:
    """Cross-family per-graph equal-cost summary (lesson prose excluded)."""
    return {
        "idle_site": ec["idle_site"],
        "retained_prefix": ec["retained"]["prefix"],
        "removed_prefix": ec["removed"]["prefix"],
        "noop_prefix": ec["noop_initial_control"]["prefix"],
        "prefix_cost": ec["retained"]["prefix_cost"],
        "equal_prefix_cost": ec["equal_prefix_cost"],
        "retained_post_state": ec["retained"]["post_state"],
        "removed_post_state": ec["removed"]["post_state"],
        "retained_idle_disrupt_noop": ec["retained"]["idle_disrupt_noop"],
        "removed_post_equals_initial": ec["removed"]["post_equals_initial"],
        "retained_post_goal_min": ec["retained_post_goal_min"],
        "removed_post_goal_min": ec["removed_post_goal_min"],
        "retained_total_min": ec["retained_total_min"],
        "removed_total_min": ec["removed_total_min"],
        "matched_equal_prefix_budget": ec["matched_equal_prefix_budget"],
        "retained_goal_success_at_matched_budget": ec[
            "goal_success_at_matched_budget"
        ]["retained"],
        "removed_goal_success_at_matched_budget": ec[
            "goal_success_at_matched_budget"
        ]["removed"],
        "noop_post_equals_initial": ec["noop_initial_control"]["post_equals_initial"],
        "noop_total_min": ec["noop_total_min"],
        "noop_equals_removed_total": ec["noop_equals_removed_total"],
    }


def _ec_key(summary: Dict[str, Any]) -> tuple:
    return tuple(summary[k] for k in _EC_OUTCOME_FIELDS)


def _ec_compact(ec: Dict[str, Any]) -> Dict[str, Any]:
    """Results-summary compact equal-cost control (run_all._ec_compact)."""
    return {
        "retained_prefix": ec["retained"]["prefix"],
        "removed_prefix": ec["removed"]["prefix"],
        "noop_prefix": ec["noop_initial_control"]["prefix"],
        "prefix_cost": ec["retained"]["prefix_cost"],
        "retained_post_goal_min": ec["retained_post_goal_min"],
        "removed_post_goal_min": ec["removed_post_goal_min"],
        "retained_total_min": ec["retained_total_min"],
        "removed_total_min": ec["removed_total_min"],
        "matched_equal_prefix_budget": ec["matched_equal_prefix_budget"],
        "retained_goal_success_at_matched_budget": ec[
            "goal_success_at_matched_budget"
        ]["retained"],
        "removed_goal_success_at_matched_budget": ec[
            "goal_success_at_matched_budget"
        ]["removed"],
        "noop_total_min": ec["noop_total_min"],
        "noop_equals_removed_total": ec["noop_equals_removed_total"],
    }


@functools.lru_cache(maxsize=1)
def _con_scale_rows() -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], int]:
    """Independently recompute condensation scale rows, exact BFS checks, and
    the count of schedules whose organize event acts on a raw (old state 1) site."""
    scale_rows: List[Dict[str, Any]] = []
    organize_on_raw_rows = 0
    for graph in ("path", "cycle", "star"):
        for n in (6, 8, 10, 12):
            if graph == "star":
                ini_n = [0] * n
                ini_n[1] = CRAW
                ini_n[2] = CRAW
            else:
                ini_n = [0] * n
                ini_n[0] = CRAW
                ini_n[2] = CRAW
            for k in range(1, min(4, n - 1) + 1):
                for r in range(0, min(3, n - k) + 1):
                    if graph == "star":
                        cat_leaves = ([1] + list(range(3, n)))[: k - 1]
                        role_candidates = [
                            i for i in range(1, n) if i not in cat_leaves
                        ]
                        word = (
                            ["gather_0", "condense_0"]
                            + [f"grow_catalyst_{i}" for i in cat_leaves]
                            + [f"organize_{i}" for i in role_candidates[:r]]
                        )
                    else:
                        word = ["gather_1", "condense_1"] + [
                            f"grow_catalyst_{i}" for i in range(2, k + 1)
                        ]
                        candidates = [0] + list(range(k + 1, n))
                        word += [f"organize_{i}" for i in candidates[:r]]
                    st = tuple(ini_n)
                    ok = True
                    used_raw_organize = False
                    for act in word:
                        if act.startswith("organize_"):
                            i = int(act.rsplit("_", 1)[1])
                            if st[i] == CRAW:
                                used_raw_organize = True
                        nxt = con_step(st, act, graph, n)
                        if nxt is None:
                            ok = False
                            break
                        st = nxt
                    cc = con_counts(st)
                    expected = k + r + 1
                    if ok and used_raw_organize:
                        organize_on_raw_rows += 1
                    scale_rows.append(
                        {
                            "graph": graph,
                            "n": n,
                            "target_catalyst": k,
                            "target_role": r,
                            "events": word,
                            "event_count": len(word),
                            "expected_lower_bound_k_plus_r_plus_1": expected,
                            "achieved_counts": {
                                "catalyst": cc["catalyst"],
                                "role": cc["role"],
                            },
                            "schedule_optimal": ok
                            and cc["catalyst"] == k
                            and cc["role"] == r
                            and len(word) == expected,
                            "capacity_k_plus_r_le_n": k + r <= n,
                        }
                    )
    ini6, _, _ = con_initial("path")
    acts6 = con_actions(6)
    step6 = lambda st, a: con_step(st, a, "path", 6)
    exact: List[Dict[str, Any]] = []
    for k, r in ((1, 0), (2, 0), (2, 1), (3, 1), (3, 2)):
        go = lambda s, kk=k, rr=r: (
            con_counts(s)["catalyst"] >= kk and con_counts(s)["role"] >= rr
        )
        res = _bfs(step6, acts6, ini6, go)
        exact.append(
            {
                "k": k,
                "r": r,
                "min_events": res["min_events"],
                "expected_k_plus_r_plus_1": k + r + 1,
                "matches": res["min_events"] == k + r + 1,
                "witness": res["witness"],
            }
        )
    return scale_rows, exact, organize_on_raw_rows


def _organize_raw_expected() -> Dict[str, Any]:
    """Independently verify condensation organize accepts old state RAW=1."""
    ini, _, _ = con_initial("path")
    step = lambda st, a: con_step(st, a, "path", 6)
    st: Optional[Tuple[int, ...]] = ini
    old_at_organize: List[int] = []
    enabled = True
    for a in ORGANIZE_RAW_WITNESS_WORD:
        if st is None:
            enabled = False
            break
        if a.startswith("organize_"):
            i = int(a.rsplit("_", 1)[1])
            old_at_organize.append(st[i])
        nxt = step(st, a)
        if nxt is None:
            enabled = False
            st = None
            break
        st = nxt

    def strict_step(
        state: Tuple[int, ...], act: str
    ) -> Optional[Tuple[int, ...]]:
        if act.startswith("organize_"):
            i = int(act.rsplit("_", 1)[1])
            if state[i] == CRAW:
                return None
        return step(state, act)

    st_strict: Optional[Tuple[int, ...]] = ini
    strict_enabled = True
    for a in ORGANIZE_RAW_WITNESS_WORD:
        if st_strict is None:
            strict_enabled = False
            break
        nxt_s = strict_step(st_strict, a)
        if nxt_s is None:
            strict_enabled = False
            break
        st_strict = nxt_s
    rows, _exact, organize_on_raw_rows = _con_scale_rows()
    return {
        "allowed_old_states": list(ORGANIZE_ALLOWED_OLD_STATES),
        "witness_word": list(ORGANIZE_RAW_WITNESS_WORD),
        "witness_old_states_at_organize": old_at_organize,
        "witness_enabled": enabled,
        "witness_final_state": list(st) if st is not None else None,
        "witness_expected_final_state": list(ORGANIZE_RAW_WITNESS_FINAL_STATE),
        "witness_enabled_if_raw_forbidden": strict_enabled,
        "scale_rows_total": len(rows),
        "scale_rows_using_organize_on_raw": organize_on_raw_rows,
        "expected_scale_rows_using_organize_on_raw": ORGANIZE_RAW_SCALE_ROWS,
    }


def _expected_gen() -> Dict[str, Any]:
    by_graph: Dict[str, Any] = {}
    budget = 5
    for graph in GRAPHS:
        n = 6
        nbs = adjacency(graph, n)
        acts = gen_actions(n)
        ini, prev, seed = gen_initial(graph)
        step = lambda st, a, g=graph: gen_step(st, a, g, n)
        goal = lambda st, g=graph: gen_goal(st, g, n, 4)
        res = _bfs(step, acts, ini, goal)
        trace = _gen_trace(step, ini, res["witness"], goal, nbs) if res["reachable"] else None
        prev_res = _bfs(step, acts, prev, goal)
        prefix = [f"nucleate_{seed}", f"disrupt_{seed}"]
        mid = step(ini, prefix[0])
        post = step(mid, prefix[1]) if mid is not None else None
        rem_res = _bfs(step, acts, post, goal)
        rw = _reachable_states(step, acts, post, max(0, budget - len(prefix)))
        at_budget = {
            "goal_reached": any(goal(st) for st in rw),
            "max_scaffold": max((gen_counts(st)["scaffold"] for st in rw), default=0),
            "max_role": max((gen_counts(st)["role"] for st in rw), default=0),
            "states": len(rw),
        }
        count_res = _bfs(step, acts, ini, gen_count_goal)
        first_sc = _bfs(step, acts, ini, lambda st: gen_counts(st)["scaffold"] >= 1)
        first_role = _bfs(step, acts, ini, lambda st: gen_counts(st)["role"] >= 1)
        first_prev_role = _bfs(step, acts, prev, lambda st: gen_counts(st)["role"] >= 1)
        first_post_role = _bfs(step, acts, post, lambda st: gen_counts(st)["role"] >= 1)
        ce = {
            "first_scaffold_intact": dict(first_sc),
            "first_role_intact": dict(first_role),
            "first_role_prevented": dict(first_prev_role),
            "first_role_removed_post": dict(first_post_role),
            "first_role_removed_total": (
                None
                if first_post_role["min_events"] is None
                else len(prefix) + first_post_role["min_events"]
            ),
        }
        recovery = _recovery(step, acts, ini, res["witness"], goal, n, (SCAF, ROLE))
        by_graph[graph] = {
            "graph": graph,
            "initial": list(ini),
            "seed": seed,
            "goal": GEN_GOAL,
            "budget": budget,
            "intact": {"optimal": dict(res), "growth_trace": trace},
            "prevented": {"optimal": dict(prev_res)},
            "removed": {
                "prefix": prefix,
                "prefix_cost": len(prefix),
                "post_equals_initial": post == ini,
                "remaining_goal": dict(rem_res),
                "total_min": (
                    None if rem_res["min_events"] is None else len(prefix) + rem_res["min_events"]
                ),
                "at_matched_budget": at_budget,
            },
            "count_only_goal": {"optimal": dict(count_res)},
            "equal_cost_control": _equal_cost_control(
                step,
                acts,
                ini,
                goal,
                retained_prefix=[f"nucleate_{seed}", "disrupt_5"],
                formed_prefix=[f"nucleate_{seed}"],
                removed_prefix=prefix,
                noop_prefix=["disrupt_5", "disrupt_5"],
                idle_site=5,
            ),
            "causal_enablement": ce,
            "recovery": recovery,
            "all_single_site_recoverable": bool(recovery)
            and all(r["recoverable"] for r in recovery),
            "max_repair_cost": max(
                (
                    r["min_repair_events"]
                    for r in recovery
                    if r["min_repair_events"] is not None
                ),
                default=None,
            ),
        }

    # Rule variants on path6.
    ini, _, _ = gen_initial("path")
    rule_variants: Dict[str, Any] = {}
    for label, kw in (
        ("intact_no_catalyze", {"allow_catalyze": False}),
        ("intact_no_grow", {"allow_grow": False}),
        ("intact_role_scaffold_only", {"role_rule": "scaffold_only"}),
    ):
        acts = gen_actions(
            6,
            allow_catalyze=kw.get("allow_catalyze", True),
            allow_grow=kw.get("allow_grow", True),
        )
        step = lambda st, a, params=kw: gen_step(st, a, "path", 6, **params)
        r = _bfs(step, acts, ini, lambda st: gen_goal(st, "path", 6, 4))
        rule_variants[label] = {
            "goal_reachable": r["reachable"],
            "min_events": r["min_events"],
            "witness": r["witness"],
        }
    acts = gen_actions(6, allow_catalyze=False)
    step_nc = lambda st, a: gen_step(st, a, "path", 6, allow_catalyze=False)
    rc = _bfs(step_nc, acts, ini, gen_count_goal)
    rule_variants["intact_no_catalyze_count_only"] = {
        "goal_reachable": rc["reachable"],
        "min_events": rc["min_events"],
        "witness": rc["witness"],
    }

    # Representation relabelling.
    fwd = {VAC: "vacant", RAW: "raw", SCAF: "scaffold", ROLE: "role"}
    inv = {v: k for k, v in fwd.items()}

    def sym_step(st: Tuple[str, ...], a: str) -> Optional[Tuple[str, ...]]:
        ns = gen_step(tuple(inv[x] for x in st), a, "path", 6)
        if ns is None:
            return None
        return tuple(fwd[x] for x in ns)

    def sym_goal(st: Tuple[str, ...]) -> bool:
        return gen_goal(tuple(inv[x] for x in st), "path", 6, 4)

    canonical = _bfs(
        lambda st, a: gen_step(st, a, "path", 6),
        gen_actions(6),
        ini,
        lambda st: gen_goal(st, "path", 6, 4),
    )
    init_sym = tuple(fwd[v] for v in ini)
    symbolic = _bfs(sym_step, gen_actions(6), init_sym, sym_goal)
    representation_variant = {
        "canonical_min_events": canonical["min_events"],
        "symbolic_min_events": symbolic["min_events"],
        "witnesses_equal": canonical["witness"] == symbolic["witness"],
        "representation_invariant": (
            canonical["min_events"] == symbolic["min_events"]
            and canonical["witness"] == symbolic["witness"]
        ),
        "witness": canonical["witness"],
    }

    # Scale rows and corrected max(L,5) event / n>=max(L,5) capacity checks.
    scale_rows: List[Dict[str, Any]] = []
    for graph in ("path", "cycle"):
        for n in (5, 6, 8, 10, 12):
            for L in (4, 6, 8):
                expected = max(L, 5)
                if n < expected:
                    continue
                word = _gen_schedule(L)
                res = _gen_eval_schedule(graph, n, L, word)
                scale_rows.append(
                    {
                        "graph": graph,
                        "n": n,
                        "chain_length": L,
                        "events": word,
                        "event_count": len(word),
                        "expected_min_events": expected,
                        "capacity_n_ge_max_L_5": n >= expected,
                        "achieved": res["achieved"],
                        "achieved_counts": res["achieved_counts"],
                        "chain": res["chain"],
                        "final_state": res["final_state"],
                        "schedule_optimal": bool(
                            res["achieved"] and len(word) == expected
                        ),
                    }
                )

    init6 = tuple(by_graph["path"]["initial"])
    acts6 = gen_actions(6)
    step6 = lambda st, a: gen_step(st, a, "path", 6)
    exact_checks: Dict[int, Dict[str, Any]] = {}
    for L in (4, 6):
        bfs = _bfs(
            step6, acts6, init6, lambda st, L=L: gen_goal(st, "path", 6, L)
        )
        expected = max(L, 5)
        exact_checks[L] = {
            "graph": "path",
            "n": 6,
            "chain_length": L,
            "reachable": bfs["reachable"],
            "min_events": bfs["min_events"],
            "witness": bfs["witness"],
            "expected_min_events": expected,
            "matches": bool(bfs["reachable"] and bfs["min_events"] == expected),
        }

    scale_counterexamples = [
        _gen_scale_counterexample("L6_n8_refutes_L_plus_1", 8, 6, 7),
        _gen_scale_counterexample(
            "L8_n9_refutes_L_plus_1_and_capacity", 9, 8, 9
        ),
        _gen_scale_counterexample(
            "L4_n5_refutes_n_ge_L_plus_2_capacity", 5, 4, 5
        ),
    ]
    scale = {
        "study": GEN_SCALE_STUDY,
        "min_events_formula": GEN_SCALE_MIN_FORMULA,
        "capacity_formula": GEN_SCALE_CAPACITY_FORMULA,
        "rows": scale_rows,
        "checks_total": len(scale_rows),
        "all_schedules_optimal": all(r["schedule_optimal"] for r in scale_rows),
        "exact_n6_L4_check": exact_checks[4],
        "exact_n6_L6_check": exact_checks[6],
        "counterexamples": scale_counterexamples,
    }
    return {
        "study": "role_catalyzed_generational_cumulative_organization",
        "goal": GEN_GOAL,
        "rule_summary": GEN_RULE_SUMMARY,
        "by_graph": by_graph,
        "rule_variants_path6": rule_variants,
        "star_role_scaffold_adjacency_witness": _star_witness_expected(),
        "intact_no_catalyze_grid": _grid_no_catalyze_expected(),
        "representation_variant": representation_variant,
        "scale": scale,
    }


def _expected_con() -> Dict[str, Any]:
    by_graph: Dict[str, Any] = {}
    budget = 7
    for graph in GRAPHS:
        n = 6
        acts = con_actions(n)
        ini, prev, seed = con_initial(graph)
        step = lambda st, a, g=graph: con_step(st, a, g, n)
        goal = con_goal
        res = _bfs(step, acts, ini, goal)
        trace = _con_trace(step, ini, res["witness"], goal)
        prev_res = _bfs(step, acts, prev, goal)
        prefix = [f"gather_{seed}", f"condense_{seed}", f"disrupt_{seed}"]
        st = ini
        for a in prefix:
            nxt = step(st, a)
            if nxt is None:
                raise RuntimeError(f"disabled removed prefix action {a}")
            st = nxt
        post = st
        rem_res = _bfs(step, acts, post, goal)
        rw = _reachable_states(step, acts, post, max(0, budget - len(prefix)))
        at_budget = {
            "goal_reached": any(goal(s) for s in rw),
            "max_catalyst": max((con_counts(s)["catalyst"] for s in rw), default=0),
            "max_role": max((con_counts(s)["role"] for s in rw), default=0),
            "states": len(rw),
        }
        first_cat = _bfs(step, acts, ini, lambda s: con_counts(s)["catalyst"] >= 1)
        first_role = _bfs(step, acts, ini, lambda s: con_counts(s)["role"] >= 1)
        first_prev_role = _bfs(step, acts, prev, lambda s: con_counts(s)["role"] >= 1)
        first_post_role = _bfs(step, acts, post, lambda s: con_counts(s)["role"] >= 1)
        ce = {
            "first_catalyst_intact": dict(first_cat),
            "first_role_intact": dict(first_role),
            "first_role_prevented": dict(first_prev_role),
            "first_role_removed_post": dict(first_post_role),
            "first_role_removed_total": (
                None
                if first_post_role["min_events"] is None
                else len(prefix) + first_post_role["min_events"]
            ),
        }
        recovery = _recovery(step, acts, ini, res["witness"], goal, n, (CCAT, CROLE))
        by_graph[graph] = {
            "graph": graph,
            "initial": list(ini),
            "seed": seed,
            "budget": budget,
            "goal": CON_GOAL,
            "intact": {"optimal": dict(res), "growth_trace": trace},
            "prevented": {"optimal": dict(prev_res)},
            "removed": {
                "prefix": prefix,
                "prefix_cost": len(prefix),
                "post_equals_initial": post == ini,
                "remaining_goal": dict(rem_res),
                "total_min": (
                    None if rem_res["min_events"] is None else len(prefix) + rem_res["min_events"]
                ),
                "at_matched_budget": at_budget,
            },
            "causal_enablement": ce,
            "equal_cost_control": _equal_cost_control(
                step,
                acts,
                ini,
                goal,
                retained_prefix=[f"gather_{seed}", f"condense_{seed}", "disrupt_5"],
                formed_prefix=[f"gather_{seed}", f"condense_{seed}"],
                removed_prefix=prefix,
                noop_prefix=["disrupt_5", "disrupt_5", "disrupt_5"],
                idle_site=5,
            ),
            "recovery": recovery,
            "all_single_site_recoverable": bool(recovery)
            and all(r["recoverable"] for r in recovery),
            "max_repair_cost": max(
                (
                    r["min_repair_events"]
                    for r in recovery
                    if r["min_repair_events"] is not None
                ),
                default=None,
            ),
        }

    # Rule variants on path6.
    ini, prev, _ = con_initial("path")
    rule_variants: Dict[str, Any] = {}
    specs = (
        (
            "path_threshold1_prevented",
            prev,
            {"gather_threshold": 1, "condense_threshold": 1},
        ),
        ("path_threshold3_intact", ini, {"condense_threshold": 3}),
        ("path_no_grow_intact", ini, {"allow_grow": False}),
        ("path_no_organize_intact", ini, {"allow_organize": False}),
    )
    for label, init0, kw in specs:
        acts = con_actions(
            6,
            allow_grow=kw.get("allow_grow", True),
            allow_organize=kw.get("allow_organize", True),
        )
        step = lambda st, a, params=kw: con_step(st, a, "path", 6, **params)
        r = _bfs(step, acts, init0, con_goal)
        rule_variants[label] = {
            "goal_reachable": r["reachable"],
            "min_events": r["min_events"],
            "witness": r["witness"],
        }

    # Scale rows.
    scale_rows: List[Dict[str, Any]] = []
    for graph in ("path", "cycle", "star"):
        for n in (6, 8, 10, 12):
            if graph == "star":
                ini_n = [0] * n
                ini_n[1] = CRAW
                ini_n[2] = CRAW
            else:
                ini_n = [0] * n
                ini_n[0] = CRAW
                ini_n[2] = CRAW
            for k in range(1, min(4, n - 1) + 1):
                for r in range(0, min(3, n - k) + 1):
                    if graph == "star":
                        cat_leaves = ([1] + list(range(3, n)))[: k - 1]
                        role_candidates = [i for i in range(1, n) if i not in cat_leaves]
                        word = (
                            ["gather_0", "condense_0"]
                            + [f"grow_catalyst_{i}" for i in cat_leaves]
                            + [f"organize_{i}" for i in role_candidates[:r]]
                        )
                    else:
                        word = ["gather_1", "condense_1"] + [
                            f"grow_catalyst_{i}" for i in range(2, k + 1)
                        ]
                        candidates = [0] + list(range(k + 1, n))
                        word += [f"organize_{i}" for i in candidates[:r]]
                    st = tuple(ini_n)
                    ok = True
                    for a in word:
                        nxt = con_step(st, a, graph, n)
                        if nxt is None:
                            ok = False
                            break
                        st = nxt
                    cc = con_counts(st)
                    expected = k + r + 1
                    scale_rows.append(
                        {
                            "graph": graph,
                            "n": n,
                            "target_catalyst": k,
                            "target_role": r,
                            "events": word,
                            "event_count": len(word),
                            "expected_lower_bound_k_plus_r_plus_1": expected,
                            "achieved_counts": {
                                "catalyst": cc["catalyst"],
                                "role": cc["role"],
                            },
                            "schedule_optimal": ok
                            and cc["catalyst"] == k
                            and cc["role"] == r
                            and len(word) == expected,
                            "capacity_k_plus_r_le_n": k + r <= n,
                        }
                    )

    # Exact n6 BFS checks for selected (k, r).
    ini6, _, _ = con_initial("path")
    acts6 = con_actions(6)
    step6 = lambda st, a: con_step(st, a, "path", 6)
    exact: List[Dict[str, Any]] = []
    for k, r in ((1, 0), (2, 0), (2, 1), (3, 1), (3, 2)):
        go = lambda s, kk=k, rr=r: (
            con_counts(s)["catalyst"] >= kk and con_counts(s)["role"] >= rr
        )
        res = _bfs(step6, acts6, ini6, go)
        exact.append(
            {
                "k": k,
                "r": r,
                "min_events": res["min_events"],
                "expected_k_plus_r_plus_1": k + r + 1,
                "matches": res["min_events"] == k + r + 1,
                "witness": res["witness"],
            }
        )
    scale = {
        "rows": scale_rows,
        "checks_total": len(scale_rows),
        "all_schedules_optimal": all(x["schedule_optimal"] for x in scale_rows),
        "exact_n6_bfs_checks": exact,
        "exact_n6_all_match": all(x["matches"] for x in exact),
    }
    return {
        "study": "local_resource_condensation_cumulative_catalysts",
        "rule_summary": CON_RULE_SUMMARY,
        "organize_allowed_old_states": list(ORGANIZE_ALLOWED_OLD_STATES),
        "by_graph": by_graph,
        "rule_variants_path6": rule_variants,
        "scale": scale,
    }


def _expected_cross(gen_exp: Dict[str, Any], con_exp: Dict[str, Any]) -> Dict[str, Any]:
    gb = gen_exp["by_graph"]
    cb = con_exp["by_graph"]
    fa = {
        "path_intact_min_events": gb["path"]["intact"]["optimal"]["min_events"],
        "path_removed_total_min": gb["path"]["removed"]["total_min"],
        "path_prevented_reachable": gb["path"]["prevented"]["optimal"]["reachable"],
        "first_role_intact": gb["path"]["causal_enablement"]["first_role_intact"]["min_events"],
        "first_role_removed_total": gb["path"]["causal_enablement"]["first_role_removed_total"],
        "star_alternating_goal_reachable": gb["star"]["intact"]["optimal"]["reachable"],
        "star_count_only_min": gb["star"]["count_only_goal"]["optimal"]["min_events"],
        "scale_checks": gen_exp["scale"]["checks_total"],
        "scale_all_optimal": gen_exp["scale"]["all_schedules_optimal"],
        "representation_invariant": gen_exp["representation_variant"]["representation_invariant"],
    }
    fb = {
        "path_intact_min_events": cb["path"]["intact"]["optimal"]["min_events"],
        "path_removed_total_min": cb["path"]["removed"]["total_min"],
        "path_prevented_reachable": cb["path"]["prevented"]["optimal"]["reachable"],
        "first_catalyst_intact": cb["path"]["causal_enablement"]["first_catalyst_intact"]["min_events"],
        "first_role_intact": cb["path"]["causal_enablement"]["first_role_intact"]["min_events"],
        "first_role_removed_total": cb["path"]["causal_enablement"]["first_role_removed_total"],
        "all_topologies_intact_cost6": all(
            cb[g]["intact"]["optimal"]["min_events"] == 6 for g in GRAPHS
        ),
        "all_topologies_prevented_unreachable": all(
            cb[g]["prevented"]["optimal"]["reachable"] is False for g in GRAPHS
        ),
        "all_topologies_removed_total9": all(
            cb[g]["removed"]["total_min"] == 9 for g in GRAPHS
        ),
        "scale_checks": con_exp["scale"]["checks_total"],
        "scale_all_optimal": con_exp["scale"]["all_schedules_optimal"],
    }
    g_ec = {
        graph: _ec_summary(gen_exp["by_graph"][graph]["equal_cost_control"])
        for graph in GRAPHS
    }
    c_ec = {
        graph: _ec_summary(con_exp["by_graph"][graph]["equal_cost_control"])
        for graph in GRAPHS
    }
    g_path = g_ec["path"]
    c_path = c_ec["path"]
    g_consistent = all(
        _ec_key(g_ec[graph]) == _ec_key(g_path)
        for graph in ("path", "cycle", "grid2x3")
    )
    c_consistent = all(_ec_key(c_ec[graph]) == _ec_key(c_path) for graph in GRAPHS)
    equal_cost_control = {
        "idle_site": 5,
        "family_A_role_catalyzed_generations": {
            **{k: g_path[k] for k in _EC_FIELDS},
            "path_cycle_grid_consistent": g_consistent,
            "star_matched_equal_prefix_budget": g_ec["star"][
                "matched_equal_prefix_budget"
            ],
            "per_graph": g_ec,
        },
        "family_B_resource_condensation": {
            **{k: c_path[k] for k in _EC_FIELDS},
            "all_four_graphs_consistent": c_consistent,
            "per_graph": c_ec,
        },
    }
    return {
        "study": CROSS_STUDY,
        "family_A_role_catalyzed_generations": fa,
        "family_B_resource_condensation": fb,
        "equal_cost_control": equal_cost_control,
    }


def _expected_summary(
    gen_exp: Dict[str, Any], con_exp: Dict[str, Any], cross_exp: Dict[str, Any]
) -> Dict[str, Any]:
    gen_by: Dict[str, Any] = {}
    for g in GRAPHS:
        row = gen_exp["by_graph"][g]
        opt = row["intact"]["optimal"]
        ce = row["causal_enablement"]
        gen_by[g] = {
            "intact_reachable": opt["reachable"],
            "intact_min_events": opt["min_events"],
            "intact_witness": opt["witness"],
            "prevented_reachable": row["prevented"]["optimal"]["reachable"],
            "removed_post_equals_initial": row["removed"]["post_equals_initial"],
            "removed_total_min": row["removed"]["total_min"],
            "first_scaffold_intact": ce["first_scaffold_intact"]["min_events"],
            "first_role_intact": ce["first_role_intact"]["min_events"],
            "first_role_prevented_reachable": ce["first_role_prevented"]["reachable"],
            "first_role_removed_total": ce["first_role_removed_total"],
            "all_single_site_recoverable": row["all_single_site_recoverable"],
            "max_repair_cost": row["max_repair_cost"],
            "matched_budget_goal_reached": row["removed"]["at_matched_budget"]["goal_reached"],
            "equal_cost_control": _ec_compact(row["equal_cost_control"]),
        }
    gen_rv = {
        label: {"goal_reachable": v["goal_reachable"], "min_events": v["min_events"]}
        for label, v in gen_exp["rule_variants_path6"].items()
    }
    rep = gen_exp["representation_variant"]
    gen_summary = {
        "goal": GEN_GOAL,
        "by_graph": gen_by,
        "star_role_scaffold_adjacency_witness": gen_exp[
            "star_role_scaffold_adjacency_witness"
        ],
        "intact_no_catalyze_grid": gen_exp["intact_no_catalyze_grid"],
        "rule_variants": gen_rv,
        "representation_invariant": rep["representation_invariant"],
        "representation_canonical_min_events": rep["canonical_min_events"],
        "representation_symbolic_min_events": rep["symbolic_min_events"],
        "representation_witnesses_equal": rep["witnesses_equal"],
        "scale": {
            "min_events_formula": GEN_SCALE_MIN_FORMULA,
            "capacity_formula": GEN_SCALE_CAPACITY_FORMULA,
            "checks_total": gen_exp["scale"]["checks_total"],
            "all_schedules_optimal": gen_exp["scale"]["all_schedules_optimal"],
            "exact_n6_L4_min_events": gen_exp["scale"]["exact_n6_L4_check"]["min_events"],
            "exact_n6_L4_matches": gen_exp["scale"]["exact_n6_L4_check"]["matches"],
            "exact_n6_L6_min_events": gen_exp["scale"]["exact_n6_L6_check"]["min_events"],
            "exact_n6_L6_matches": gen_exp["scale"]["exact_n6_L6_check"]["matches"],
        },
        "counterexample_names": list(GEN_COUNTEREXAMPLES),
    }
    con_by: Dict[str, Any] = {}
    for g in GRAPHS:
        row = con_exp["by_graph"][g]
        opt = row["intact"]["optimal"]
        ce = row["causal_enablement"]
        con_by[g] = {
            "intact_reachable": opt["reachable"],
            "intact_min_events": opt["min_events"],
            "intact_witness": opt["witness"],
            "prevented_reachable": row["prevented"]["optimal"]["reachable"],
            "removed_post_equals_initial": row["removed"]["post_equals_initial"],
            "removed_total_min": row["removed"]["total_min"],
            "first_catalyst_intact": ce["first_catalyst_intact"]["min_events"],
            "first_role_intact": ce["first_role_intact"]["min_events"],
            "first_role_prevented_reachable": ce["first_role_prevented"]["reachable"],
            "first_role_removed_total": ce["first_role_removed_total"],
            "all_single_site_recoverable": row["all_single_site_recoverable"],
            "max_repair_cost": row["max_repair_cost"],
            "matched_budget_goal_reached": row["removed"]["at_matched_budget"]["goal_reached"],
            "equal_cost_control": _ec_compact(row["equal_cost_control"]),
        }
    con_rv = {
        label: {"goal_reachable": v["goal_reachable"], "min_events": v["min_events"]}
        for label, v in con_exp["rule_variants_path6"].items()
    }
    con_summary = {
        "rule_summary": CON_RULE_SUMMARY,
        "organize_allowed_old_states": list(ORGANIZE_ALLOWED_OLD_STATES),
        "by_graph": con_by,
        "rule_variants": con_rv,
        "scale": {
            "checks_total": con_exp["scale"]["checks_total"],
            "all_schedules_optimal": con_exp["scale"]["all_schedules_optimal"],
            "exact_n6_all_match": con_exp["scale"]["exact_n6_all_match"],
        },
        "counterexample_names": list(CON_COUNTEREXAMPLES),
    }
    fa = cross_exp["family_A_role_catalyzed_generations"]
    fb = cross_exp["family_B_resource_condensation"]
    cross_summary = {
        "study": CROSS_STUDY,
        "family_A_invariants": dict(fa),
        "family_B_invariants": dict(fb),
        "equal_cost_control": cross_exp["equal_cost_control"],
        "shared_principles_count": SHARED_PRINCIPLES_COUNT,
        "tensions_keys": list(TENSIONS_KEYS),
    }
    return {
        "study": "autonomous_organization_dialectic_stage1",
        "generational_organization": gen_summary,
        "resource_condensation": con_summary,
        "cross_family": cross_summary,
        "lean_theorems": list(LEAN_THEOREMS),
    }


@functools.lru_cache(maxsize=1)
def _expected() -> Dict[str, Any]:
    gen_exp = _expected_gen()
    con_exp = _expected_con()
    cross_exp = _expected_cross(gen_exp, con_exp)
    return {
        "gen": gen_exp,
        "con": con_exp,
        "cross": cross_exp,
        "summary": _expected_summary(gen_exp, con_exp, cross_exp),
        "organize_raw": _organize_raw_expected(),
    }


def organize_raw_facts() -> Dict[str, Any]:
    """Public independent recomputation of condensation organize-on-raw facts."""
    return copy.deepcopy(_expected()["organize_raw"])


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------

def _subset(expected: Any, actual: Any, path: str, err: List[str]) -> None:
    if isinstance(expected, dict):
        if not isinstance(actual, dict):
            err.append(f"{path}: expected dict got {type(actual).__name__}")
            return
        for k, v in expected.items():
            if k not in actual:
                err.append(f"{path}.{k}: missing")
                continue
            _subset(v, actual[k], f"{path}.{k}", err)
    elif isinstance(expected, list):
        if not isinstance(actual, list):
            err.append(f"{path}: expected list got {type(actual).__name__}")
            return
        if len(actual) != len(expected):
            err.append(f"{path}: expected list length {len(expected)} got {len(actual)}")
            return
        for i, (e, a) in enumerate(zip(expected, actual)):
            _subset(e, a, f"{path}[{i}]", err)
    else:
        if type(expected) is not type(actual) or expected != actual:
            err.append(f"{path}: expected {expected!r} got {actual!r}")


def _nonempty_str(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _check_counterexamples(actual: Any, expected_names: List[str], path: str, err: List[str]) -> None:
    if not isinstance(actual, list):
        err.append(f"{path}: expected list")
        return
    names: List[Any] = []
    for idx, item in enumerate(actual):
        if not isinstance(item, dict):
            err.append(f"{path}[{idx}]: expected dict")
            names.append(None)
            continue
        names.append(item.get("name"))
        for field in ("name", "evidence", "lesson"):
            if not _nonempty_str(item.get(field)):
                err.append(f"{path}[{idx}].{field}: expected non-empty string")
    if names != expected_names:
        err.append(f"{path}: expected names {expected_names} got {names}")


def _check_preserved_nonempty(err: List[str], label: str, value: Any, value2: Any) -> None:
    if value != value2:
        err.append(f"{label}_mismatch_with_raw")


def _check_key_set(obj: Any, expected: set, path: str, err: List[str]) -> None:
    if not isinstance(obj, dict):
        err.append(f"{path}: expected dict")
        return
    actual = set(obj.keys())
    if actual != expected:
        err.append(
            f"{path} keys mismatch: missing {sorted(expected - actual)} "
            f"extra {sorted(actual - expected)}"
        )


def _check_gen_scale_rows(actual: Any, path: str, err: List[str]) -> None:
    if not isinstance(actual, list):
        err.append(f"{path}: expected list")
        return
    for idx, row in enumerate(actual):
        _check_key_set(row, GEN_SCALE_ROW_KEYS, f"{path}[{idx}]", err)


def _check_scale_counterexamples(actual: Any, path: str, err: List[str]) -> None:
    if not isinstance(actual, list):
        err.append(f"{path}: expected list")
        return
    for idx, item in enumerate(actual):
        if not isinstance(item, dict):
            err.append(f"{path}[{idx}]: expected dict")
            continue
        _check_key_set(item, GEN_SCALE_CE_KEYS, f"{path}[{idx}]", err)
        if not _nonempty_str(item.get("lesson")):
            err.append(f"{path}[{idx}].lesson: expected non-empty string")
        abg = item.get("achieved_by_graph")
        if not isinstance(abg, dict):
            err.append(f"{path}[{idx}].achieved_by_graph: expected dict")
        else:
            if set(abg.keys()) != {"path", "cycle"}:
                err.append(
                    f"{path}[{idx}].achieved_by_graph keys mismatch: {sorted(abg.keys())}"
                )
            for g, val in abg.items():
                _check_key_set(
                    val,
                    GEN_SCALE_CE_GRAPH_KEYS,
                    f"{path}[{idx}].achieved_by_graph.{g}",
                    err,
                )


def _check_step_list(steps: Any, path: str, err: List[str]) -> None:
    if not isinstance(steps, list):
        err.append(f"{path}: expected list")
        return
    for idx, step in enumerate(steps):
        _check_key_set(step, STEP_KEYS, f"{path}[{idx}]", err)


def _check_bfs_result(actual: Any, path: str, err: List[str]) -> None:
    _check_key_set(actual, BFS_RESULT_KEYS, path, err)


def _check_equal_cost_control(actual: Any, path: str, err: List[str]) -> None:
    _check_key_set(actual, ECC_KEYS, path, err)
    if not isinstance(actual, dict):
        return
    if not _nonempty_str(actual.get("lesson")):
        err.append(f"{path}.lesson: expected non-empty string")
    _check_key_set(
        actual.get("goal_success_at_matched_budget"),
        ECC_GOAL_SUCCESS_KEYS,
        f"{path}.goal_success_at_matched_budget",
        err,
    )
    for name, keys in (
        ("retained", ECC_RETAINED_KEYS),
        ("removed", ECC_REMOVED_KEYS),
        ("noop_initial_control", ECC_NOOP_KEYS),
    ):
        sub = actual.get(name)
        _check_key_set(sub, keys, f"{path}.{name}", err)
        if isinstance(sub, dict):
            _check_step_list(sub.get("steps"), f"{path}.{name}.steps", err)
            _check_bfs_result(
                sub.get("post_prefix_goal"), f"{path}.{name}.post_prefix_goal", err
            )


def _check_star_witness(actual: Any, path: str, err: List[str]) -> None:
    _check_key_set(actual, STAR_WITNESS_KEYS, path, err)
    if not isinstance(actual, dict):
        return
    lesson = actual.get("lesson")
    if not _nonempty_str(lesson):
        err.append(f"{path}.lesson: expected non-empty string")
    else:
        for needle in (
            "4-vertex simple path",
            "not because roles cannot neighbor scaffolds",
        ):
            if needle not in lesson:
                err.append(f"{path}.lesson: missing {needle!r}")
    _check_step_list(actual.get("steps"), f"{path}.steps", err)


def _check_grid_no_catalyze(actual: Any, path: str, err: List[str]) -> None:
    _check_key_set(actual, GRID_NO_CATALYZE_KEYS, path, err)
    if not isinstance(actual, dict):
        return
    lesson = actual.get("lesson")
    if not _nonempty_str(lesson):
        err.append(f"{path}.lesson: expected non-empty string")
    else:
        for needle in ("catalyze", "5 events"):
            if needle not in lesson:
                err.append(f"{path}.lesson: missing {needle!r}")


def _check_cross_equal_cost_control(actual: Any, path: str, err: List[str]) -> None:
    _check_key_set(actual, CROSS_ECC_KEYS, path, err)
    if not isinstance(actual, dict):
        return
    if not _nonempty_str(actual.get("lesson")):
        err.append(f"{path}.lesson: expected non-empty string")
    for fam, keys in (
        ("family_A_role_catalyzed_generations", CROSS_ECC_A_KEYS),
        ("family_B_resource_condensation", CROSS_ECC_B_KEYS),
    ):
        sub = actual.get(fam)
        fpath = f"{path}.{fam}"
        _check_key_set(sub, keys, fpath, err)
        if not isinstance(sub, dict):
            continue
        if not _nonempty_str(sub.get("lesson")):
            err.append(f"{fpath}.lesson: expected non-empty string")
        if fam == "family_A_role_catalyzed_generations" and not _nonempty_str(
            sub.get("star_note")
        ):
            err.append(f"{fpath}.star_note: expected non-empty string")
        per = sub.get("per_graph")
        if not isinstance(per, dict):
            err.append(f"{fpath}.per_graph: expected dict")
            continue
        if set(per.keys()) != set(GRAPHS):
            err.append(f"{fpath}.per_graph keys mismatch: {sorted(per.keys())}")
        for graph, row in per.items():
            rpath = f"{fpath}.per_graph.{graph}"
            _check_key_set(row, CROSS_ECC_PER_GRAPH_KEYS, rpath, err)
            if isinstance(row, dict) and not _nonempty_str(row.get("lesson")):
                err.append(f"{rpath}.lesson: expected non-empty string")


def validate(
    raw: Dict[str, Any],
    results: Dict[str, Any],
    data_dir: Path = DATA,
    hash_check: bool = True,
) -> List[str]:
    """Return a list of semantic/consistency errors (empty means valid)."""
    err: List[str] = []
    if not isinstance(raw, dict):
        return ["raw is not a JSON object"]
    if not isinstance(results, dict):
        return ["results is not a JSON object"]
    if raw.get("schema") != RAW_SCHEMA:
        err.append("raw schema mismatch")
    if results.get("schema") != RESULTS_SCHEMA:
        err.append("results schema mismatch")
    for key in ("generational_organization", "resource_condensation", "cross_family"):
        if not isinstance(raw.get(key), dict):
            err.append(f"raw missing section: {key}")
    if err:
        return err
    _check_key_set(raw, RAW_KEYS, "raw", err)
    _check_key_set(results, RESULTS_KEYS, "results", err)

    exp = _expected()
    gen_raw = raw["generational_organization"]
    con_raw = raw["resource_condensation"]
    cross_raw = raw["cross_family"]
    _check_key_set(gen_raw, GEN_RAW_KEYS, "raw.generational_organization", err)
    _check_key_set(con_raw, CON_RAW_KEYS, "raw.resource_condensation", err)
    _check_key_set(cross_raw, CROSS_KEYS, "raw.cross_family", err)

    _subset(exp["gen"], gen_raw, "raw.generational_organization", err)
    _subset(exp["con"], con_raw, "raw.resource_condensation", err)
    _subset(exp["cross"], cross_raw, "raw.cross_family", err)

    # Auditor-rework fields: star adjacency/path witness, grid no-catalyze
    # control, per-graph equal-cost controls, and cross-family equal-cost.
    _check_star_witness(
        gen_raw.get("star_role_scaffold_adjacency_witness"),
        "raw.gen.star_witness",
        err,
    )
    _check_grid_no_catalyze(
        gen_raw.get("intact_no_catalyze_grid"), "raw.gen.grid_nocat", err
    )
    gen_by_raw = gen_raw.get("by_graph")
    if isinstance(gen_by_raw, dict):
        for g in GRAPHS:
            _check_key_set(
                gen_by_raw.get(g), GEN_BY_GRAPH_KEYS, f"raw.gen.by_graph.{g}", err
            )
            if isinstance(gen_by_raw.get(g), dict):
                _check_equal_cost_control(
                    gen_by_raw[g].get("equal_cost_control"),
                    f"raw.gen.by_graph.{g}.equal_cost_control",
                    err,
                )
    con_by_raw = con_raw.get("by_graph")
    if isinstance(con_by_raw, dict):
        for g in GRAPHS:
            _check_key_set(
                con_by_raw.get(g), CON_BY_GRAPH_KEYS, f"raw.con.by_graph.{g}", err
            )
            if isinstance(con_by_raw.get(g), dict):
                _check_equal_cost_control(
                    con_by_raw[g].get("equal_cost_control"),
                    f"raw.con.by_graph.{g}.equal_cost_control",
                    err,
                )
    _check_cross_equal_cost_control(
        cross_raw.get("equal_cost_control"), "raw.cross.equal_cost_control", err
    )

    # Corrected generational scale schema, rows, exact checks and structured
    # counterexamples (max(L,5) events and n>=max(L,5) capacity).
    gen_scale_raw = gen_raw.get("scale")
    if isinstance(gen_scale_raw, dict):
        _check_key_set(gen_scale_raw, GEN_SCALE_KEYS, "raw.gen.scale", err)
        if not _nonempty_str(gen_scale_raw.get("principle")):
            err.append("raw.gen.scale.principle: expected non-empty string")
        _check_gen_scale_rows(
            gen_scale_raw.get("rows"), "raw.gen.scale.rows", err
        )
        for name in ("exact_n6_L4_check", "exact_n6_L6_check"):
            _check_key_set(
                gen_scale_raw.get(name), GEN_EXACT_CHECK_KEYS, f"raw.gen.scale.{name}", err
            )
        _check_scale_counterexamples(
            gen_scale_raw.get("counterexamples"), "raw.gen.scale.counterexamples", err
        )
    else:
        err.append("raw.gen.scale: expected dict")

    con_scale_raw = con_raw.get("scale")
    if isinstance(con_scale_raw, dict):
        _check_key_set(con_scale_raw, CON_SCALE_KEYS, "raw.con.scale", err)
        if not _nonempty_str(con_scale_raw.get("principle")):
            err.append("raw.con.scale.principle: expected non-empty string")
    else:
        err.append("raw.con.scale: expected dict")

    _check_counterexamples(
        gen_raw.get("counterexamples"), GEN_COUNTEREXAMPLES, "raw.gen.counterexamples", err
    )
    _check_counterexamples(
        con_raw.get("counterexamples"), CON_COUNTEREXAMPLES, "raw.con.counterexamples", err
    )
    for label, section in (("gen", gen_raw), ("con", con_raw)):
        if not _nonempty_str(section.get("rule_summary")):
            err.append(f"raw.{label}.rule_summary: expected non-empty string")
        if not _nonempty_str(section.get("scope")):
            err.append(f"raw.{label}.scope: expected non-empty string")
    if gen_raw.get("rule_summary") != GEN_RULE_SUMMARY:
        err.append("raw.gen.rule_summary: does not match operational rule")
    if con_raw.get("rule_summary") != CON_RULE_SUMMARY:
        err.append("raw.con.rule_summary: does not match operational rule")
    allowed_old = con_raw.get("organize_allowed_old_states")
    if allowed_old != list(ORGANIZE_ALLOWED_OLD_STATES):
        err.append(
            "raw.con.organize_allowed_old_states: expected "
            f"{ORGANIZE_ALLOWED_OLD_STATES} got {allowed_old}"
        )
    org = exp["organize_raw"]
    if org["witness_old_states_at_organize"] != [CRAW]:
        err.append(
            "organize_raw witness does not act on old raw state: "
            f"{org['witness_old_states_at_organize']}"
        )
    if not org["witness_enabled"]:
        err.append("organize_raw witness disabled")
    if org["witness_final_state"] != list(ORGANIZE_RAW_WITNESS_FINAL_STATE):
        err.append(
            "organize_raw witness final state mismatch: "
            f"{org['witness_final_state']}"
        )
    if org["witness_enabled_if_raw_forbidden"]:
        err.append("organize_raw witness does not actually depend on raw acceptance")
    if org["scale_rows_using_organize_on_raw"] != ORGANIZE_RAW_SCALE_ROWS:
        err.append(
            "condensation scale rows using organize-on-raw mismatch: "
            f"{org['scale_rows_using_organize_on_raw']} != {ORGANIZE_RAW_SCALE_ROWS}"
        )
    if org["scale_rows_total"] != 189:
        err.append(f"condensation scale rows total: {org['scale_rows_total']} != 189")
    # Cross-family textual structure and resolved tensions.
    fa = cross_raw.get("family_A_role_catalyzed_generations", {})
    fb = cross_raw.get("family_B_resource_condensation", {})
    if isinstance(fa, dict):
        _check_key_set(fa, CROSS_FA_KEYS, "raw.cross.family_A", err)
        for field in ("rule_family", "goal", "scale_formula"):
            if not _nonempty_str(fa.get(field)):
                err.append(f"raw.cross.family_A.{field}: expected non-empty string")
        if fa.get("rule_family") != gen_raw.get("rule_summary"):
            err.append("raw.cross.family_A.rule_family != raw.gen.rule_summary")
        if fa.get("goal") != gen_raw.get("goal"):
            err.append("raw.cross.family_A.goal != raw.gen.goal")
        if isinstance(gen_scale_raw, dict) and fa.get("scale_formula") != gen_scale_raw.get(
            "principle"
        ):
            err.append("raw.cross.family_A.scale_formula != raw.gen.scale.principle")
    else:
        err.append("raw.cross.family_A: expected dict")
    if isinstance(fb, dict):
        _check_key_set(fb, CROSS_FB_KEYS, "raw.cross.family_B", err)
        for field in ("rule_family", "scale_formula"):
            if not _nonempty_str(fb.get(field)):
                err.append(f"raw.cross.family_B.{field}: expected non-empty string")
        if fb.get("rule_family") != con_raw.get("rule_summary"):
            err.append("raw.cross.family_B.rule_family != raw.con.rule_summary")
        if isinstance(con_scale_raw, dict) and fb.get("scale_formula") != con_scale_raw.get(
            "principle"
        ):
            err.append("raw.cross.family_B.scale_formula != raw.con.scale.principle")
    else:
        err.append("raw.cross.family_B: expected dict")
    sp = cross_raw.get("shared_principles")
    if not isinstance(sp, list) or not sp or not all(_nonempty_str(x) for x in sp):
        err.append("raw.cross.shared_principles: expected non-empty list of strings")
    tr = cross_raw.get("tensions_resolved_scoped")
    if not isinstance(tr, dict):
        err.append("raw.cross.tensions_resolved_scoped: expected dict")
    else:
        if sorted(tr.keys()) != TENSIONS_KEYS:
            err.append(
                f"raw.cross.tensions_resolved_scoped keys: expected {TENSIONS_KEYS} got {sorted(tr.keys())}"
            )
        for k, v in tr.items():
            if not _nonempty_str(v):
                err.append(f"raw.cross.tensions_resolved_scoped.{k}: expected non-empty string")
    if not _nonempty_str(cross_raw.get("scope")):
        err.append("raw.cross.scope: expected non-empty string")

    # Results summary and consistency.
    summary = results.get("summary")
    if not isinstance(summary, dict):
        err.append("results.summary: expected dict")
    else:
        _check_key_set(summary, SUMMARY_KEYS, "results.summary", err)
        _subset(exp["summary"], summary, "results.summary", err)
        gen_summary = summary.get("generational_organization")
        if isinstance(gen_summary, dict):
            gen_summary_scale = gen_summary.get("scale")
            _check_key_set(
                gen_summary_scale,
                GEN_SUMMARY_SCALE_KEYS,
                "results.summary.gen.scale",
                err,
            )
            if isinstance(gen_summary_scale, dict):
                if not _nonempty_str(gen_summary_scale.get("principle")):
                    err.append(
                        "results.summary.gen.scale.principle: expected non-empty string"
                    )
                elif isinstance(gen_scale_raw, dict) and gen_summary_scale.get(
                    "principle"
                ) != gen_scale_raw.get("principle"):
                    err.append(
                        "results.summary.gen.scale.principle != raw.gen.scale.principle"
                    )
            if gen_summary.get("star_role_scaffold_adjacency_witness") != gen_raw.get(
                "star_role_scaffold_adjacency_witness"
            ):
                err.append("results.summary.gen.star_witness != raw.gen.star_witness")
            if gen_summary.get("intact_no_catalyze_grid") != gen_raw.get(
                "intact_no_catalyze_grid"
            ):
                err.append("results.summary.gen.grid_nocat != raw.gen.grid_nocat")
        else:
            err.append("results.summary.generational_organization: expected dict")
        con_summary = summary.get("resource_condensation")
        if isinstance(con_summary, dict):
            _check_key_set(
                con_summary.get("scale"),
                CON_SUMMARY_SCALE_KEYS,
                "results.summary.con.scale",
                err,
            )
            if con_summary.get("rule_summary") != con_raw.get("rule_summary"):
                err.append("results.summary.con.rule_summary != raw.con.rule_summary")
            if con_summary.get("organize_allowed_old_states") != con_raw.get(
                "organize_allowed_old_states"
            ):
                err.append(
                    "results.summary.con.organize_allowed_old_states != raw.con"
                )
        else:
            err.append("results.summary.resource_condensation: expected dict")
        cross_summary = summary.get("cross_family")
        if isinstance(cross_summary, dict):
            if cross_summary.get("equal_cost_control") != cross_raw.get(
                "equal_cost_control"
            ):
                err.append(
                    "results.summary.cross.equal_cost_control != raw.cross.equal_cost_control"
                )
        else:
            err.append("results.summary.cross_family: expected dict")
        if not _nonempty_str(summary.get("scope")):
            err.append("results.summary.scope: expected non-empty string")
        elif summary.get("scope") != cross_raw.get("scope"):
            err.append("results.summary.scope != raw.cross_family.scope")

    # Raw file hash check (skipped only for semantic tamper probes).
    if hash_check:
        raw_path = Path(data_dir) / "raw.json"
        if not raw_path.exists():
            err.append("raw.json missing for hash check")
        else:
            actual_hash = hashlib.sha256(raw_path.read_bytes()).hexdigest()
            data_files = results.get("data_files")
            if not isinstance(data_files, dict):
                err.append("results.data_files: expected dict")
            else:
                if data_files.get("raw.json") != actual_hash:
                    err.append("results raw hash mismatch")
                if data_files.get("raw.json") != EXPECTED_RAW_SHA256:
                    err.append("results raw hash != expected new raw sha256")
            if actual_hash != EXPECTED_RAW_SHA256:
                err.append("raw.json file hash != expected new raw sha256")
    return err


# ---------------------------------------------------------------------------
# Tamper probes
# ---------------------------------------------------------------------------

def _set_path(path: Sequence[Any], value: Any) -> Callable[[Dict[str, Any], Dict[str, Any]], None]:
    def fn(raw: Dict[str, Any], res: Dict[str, Any]) -> None:
        cur: Any = raw
        for p in path[:-1]:
            cur = cur[p]
        cur[path[-1]] = value

    return fn


def _set_results(path: Sequence[Any], value: Any) -> Callable[[Dict[str, Any], Dict[str, Any]], None]:
    def fn(raw: Dict[str, Any], res: Dict[str, Any]) -> None:
        cur: Any = res
        for p in path[:-1]:
            cur = cur[p]
        cur[path[-1]] = value

    return fn


def _del_results(path: Sequence[Any]) -> Callable[[Dict[str, Any], Dict[str, Any]], None]:
    def fn(raw: Dict[str, Any], res: Dict[str, Any]) -> None:
        cur: Any = res
        for p in path[:-1]:
            cur = cur[p]
        cur.pop(path[-1], None)

    return fn


def _mutations() -> List[Tuple[str, str, Callable[[Dict[str, Any], Dict[str, Any]], None], bool]]:
    muts: List[Tuple[str, str, Callable[[Dict[str, Any], Dict[str, Any]], None], bool]] = []

    def add(cat: str, desc: str, fn: Callable[[Dict[str, Any], Dict[str, Any]], None], use_hash: bool = False) -> None:
        muts.append((cat, desc, fn, use_hash))

    gp = ["generational_organization", "by_graph"]
    cp = ["resource_condensation", "by_graph"]
    # --- generational topology / BFS ---
    add("generational_topology", "path intact min", _set_path(gp + ["path", "intact", "optimal", "min_events"], 4))
    add("generational_topology", "path intact witness", _set_path(gp + ["path", "intact", "optimal", "witness"], ["nucleate_1"]))
    add("generational_topology", "path intact reachable", _set_path(gp + ["path", "intact", "optimal", "reachable"], False))
    add("generational_topology", "path prevented reachable", _set_path(gp + ["path", "prevented", "optimal", "reachable"], True))
    add("generational_topology", "path removed total", _set_path(gp + ["path", "removed", "total_min"], 6))
    add("generational_topology", "path post equals initial", _set_path(gp + ["path", "removed", "post_equals_initial"], False))
    add("generational_topology", "path remaining goal min", _set_path(gp + ["path", "removed", "remaining_goal", "min_events"], 4))
    add("generational_topology", "path matched budget goal", _set_path(gp + ["path", "removed", "at_matched_budget", "goal_reached"], True))
    add("generational_topology", "path matched budget max scaffold", _set_path(gp + ["path", "removed", "at_matched_budget", "max_scaffold"], 2))
    add("generational_topology", "path matched budget states", _set_path(gp + ["path", "removed", "at_matched_budget", "states"], 27))
    add("generational_topology", "path first scaffold", _set_path(gp + ["path", "causal_enablement", "first_scaffold_intact", "min_events"], 2))
    add("generational_topology", "path first role intact", _set_path(gp + ["path", "causal_enablement", "first_role_intact", "min_events"], 3))
    add("generational_topology", "path first role prevented", _set_path(gp + ["path", "causal_enablement", "first_role_prevented", "reachable"], True))
    add("generational_topology", "path first role removed total", _set_path(gp + ["path", "causal_enablement", "first_role_removed_total"], 5))
    add("generational_topology", "path recovery cost", _set_path(gp + ["path", "recovery", 0, "min_repair_events"], 2))
    add("generational_topology", "path all recoverable", _set_path(gp + ["path", "all_single_site_recoverable"], False))
    add("generational_topology", "path max repair cost", _set_path(gp + ["path", "max_repair_cost"], 2))
    add("generational_topology", "path growth strict", _set_path(gp + ["path", "intact", "growth_trace", "strictly_cumulative"], False))
    add("generational_topology", "path growth trace scaffold", _set_path(gp + ["path", "intact", "growth_trace", "steps", 2, "scaffold"], 9))
    add("generational_topology", "cycle removed total", _set_path(gp + ["cycle", "removed", "total_min"], 8))
    add("generational_topology", "grid intact min", _set_path(gp + ["grid2x3", "intact", "optimal", "min_events"], 6))
    add("generational_topology", "star intact reachable", _set_path(gp + ["star", "intact", "optimal", "reachable"], True))
    add("generational_topology", "star count only min", _set_path(gp + ["star", "count_only_goal", "optimal", "min_events"], 4))
    add("generational_topology", "star all recoverable", _set_path(gp + ["star", "all_single_site_recoverable"], True))
    add("generational_topology", "cycle first role intact", _set_path(gp + ["cycle", "causal_enablement", "first_role_intact", "min_events"], 3))
    add("generational_topology", "grid first role removed total", _set_path(gp + ["grid2x3", "causal_enablement", "first_role_removed_total"], 5))

    # --- generational rule / representation / scale ---
    gr = ["generational_organization", "rule_variants_path6"]
    add("generational_rule_scale", "no_catalyze reachable", _set_path(gr + ["intact_no_catalyze", "goal_reachable"], False))
    add("generational_rule_scale", "no_catalyze min", _set_path(gr + ["intact_no_catalyze", "min_events"], 5))
    add("generational_rule_scale", "no_catalyze witness", _set_path(gr + ["intact_no_catalyze", "witness"], ["nucleate_1"]))
    add("generational_rule_scale", "no_grow reachable", _set_path(gr + ["intact_no_grow", "goal_reachable"], False))
    add("generational_rule_scale", "no_grow min", _set_path(gr + ["intact_no_grow", "min_events"], 4))
    add("generational_rule_scale", "role scaffold only min", _set_path(gr + ["intact_role_scaffold_only", "min_events"], 6))
    add("generational_rule_scale", "no_catalyze count only min", _set_path(gr + ["intact_no_catalyze_count_only", "min_events"], 4))
    grp = ["generational_organization", "representation_variant"]
    add("generational_rule_scale", "representation canonical", _set_path(grp + ["canonical_min_events"], 6))
    add("generational_rule_scale", "representation symbolic", _set_path(grp + ["symbolic_min_events"], 6))
    add("generational_rule_scale", "representation witnesses equal", _set_path(grp + ["witnesses_equal"], False))
    add("generational_rule_scale", "representation invariant", _set_path(grp + ["representation_invariant"], False))
    gs = ["generational_organization", "scale"]
    add("generational_rule_scale", "gen scale total", _set_path(gs + ["checks_total"], 23))
    add("generational_rule_scale", "gen scale total 18", _set_path(gs + ["checks_total"], 18))
    add("generational_rule_scale", "gen scale all optimal", _set_path(gs + ["all_schedules_optimal"], False))
    add("generational_rule_scale", "gen scale min formula", _set_path(gs + ["min_events_formula"], "L+1"))
    add("generational_rule_scale", "gen scale capacity formula", _set_path(gs + ["capacity_formula"], "n >= L+2"))
    add("generational_rule_scale", "gen scale study", _set_path(gs + ["study"], "wrong_scale_study"))
    add("generational_rule_scale", "gen scale principle empty", _set_path(gs + ["principle"], ""))
    add("generational_rule_scale", "gen exact L4 min", _set_path(gs + ["exact_n6_L4_check", "min_events"], 4))
    add("generational_rule_scale", "gen exact L4 matches", _set_path(gs + ["exact_n6_L4_check", "matches"], False))
    add("generational_rule_scale", "gen exact L4 expected", _set_path(gs + ["exact_n6_L4_check", "expected_min_events"], 6))
    add("generational_rule_scale", "gen exact L4 witness", _set_path(gs + ["exact_n6_L4_check", "witness"], []))
    add("generational_rule_scale", "gen exact L6 min", _set_path(gs + ["exact_n6_L6_check", "min_events"], 7))
    add("generational_rule_scale", "gen exact L6 matches", _set_path(gs + ["exact_n6_L6_check", "matches"], False))
    add("generational_rule_scale", "gen exact L6 expected", _set_path(gs + ["exact_n6_L6_check", "expected_min_events"], 7))
    add("generational_rule_scale", "gen scale row achieved", _set_path(gs + ["rows", 0, "achieved"], False))
    add("generational_rule_scale", "gen scale row optimal", _set_path(gs + ["rows", 0, "schedule_optimal"], False))
    add("generational_rule_scale", "gen scale row event count", _set_path(gs + ["rows", 1, "event_count"], 99))
    add("generational_rule_scale", "gen scale row chain length", _set_path(gs + ["rows", 2, "chain_length"], 8))
    add("generational_rule_scale", "gen scale row expected", _set_path(gs + ["rows", 3, "expected_min_events"], 99))
    add("generational_rule_scale", "gen scale row capacity", _set_path(gs + ["rows", 3, "capacity_n_ge_max_L_5"], False))
    add("generational_rule_scale", "gen scale row counts", _set_path(gs + ["rows", 0, "achieved_counts", "scaffold"], 2))
    add("generational_rule_scale", "gen scale row chain", _set_path(gs + ["rows", 0, "chain"], []))
    add("generational_rule_scale", "gen scale row events", _set_path(gs + ["rows", 4, "events"], []))
    add("generational_rule_scale", "gen scale ce n", _set_path(gs + ["counterexamples", 0, "n"], 7))
    add("generational_rule_scale", "gen scale ce old cap", _set_path(gs + ["counterexamples", 1, "old_capacity_n_ge_L_plus_2"], True))
    add("generational_rule_scale", "gen scale ce event count", _set_path(gs + ["counterexamples", 2, "event_count"], 6))
    add("generational_rule_scale", "gen scale ce achieved", _set_path(gs + ["counterexamples", 0, "achieved"], False))
    add("generational_rule_scale", "gen scale ce path achieved", _set_path(gs + ["counterexamples", 0, "achieved_by_graph", "path", "achieved"], False))
    add("generational_rule_scale", "gen scale ce cycle chain", _set_path(gs + ["counterexamples", 0, "achieved_by_graph", "cycle", "chain"], []))
    add("generational_rule_scale", "gen scale ce lesson empty", _set_path(gs + ["counterexamples", 0, "lesson"], ""))
    add("generational_rule_scale", "gen scale ce name", _set_path(gs + ["counterexamples", 0, "name"], "wrong_name"))
    gce = ["generational_organization", "counterexamples"]
    add("generational_rule_scale", "gen counterexamples empty", _set_path(gce, []))
    add("generational_rule_scale", "gen counterexample evidence empty", _set_path(gce + [0, "evidence"], ""))
    add("generational_rule_scale", "gen scale counterexample name", _set_path(gce + [4, "name"], "wrong_name"))

    # --- condensation topology / BFS ---
    for graph in GRAPHS:
        add("condensation_topology", f"{graph} intact min", _set_path(cp + [graph, "intact", "optimal", "min_events"], 5))
        add("condensation_topology", f"{graph} prevented reachable", _set_path(cp + [graph, "prevented", "optimal", "reachable"], True))
        add("condensation_topology", f"{graph} removed total", _set_path(cp + [graph, "removed", "total_min"], 8))
    add("condensation_topology", "path intact witness", _set_path(cp + ["path", "intact", "optimal", "witness"], []))
    add("condensation_topology", "path post equals initial", _set_path(cp + ["path", "removed", "post_equals_initial"], False))
    add("condensation_topology", "star post equals initial", _set_path(cp + ["star", "removed", "post_equals_initial"], False))
    add("condensation_topology", "path matched budget goal", _set_path(cp + ["path", "removed", "at_matched_budget", "goal_reached"], True))
    add("condensation_topology", "path matched budget max catalyst", _set_path(cp + ["path", "removed", "at_matched_budget", "max_catalyst"], 2))
    add("condensation_topology", "path first catalyst", _set_path(cp + ["path", "causal_enablement", "first_catalyst_intact", "min_events"], 3))
    add("condensation_topology", "path first role", _set_path(cp + ["path", "causal_enablement", "first_role_intact", "min_events"], 2))
    add("condensation_topology", "cycle first role prevented", _set_path(cp + ["cycle", "causal_enablement", "first_role_prevented", "reachable"], True))
    add("condensation_topology", "star first role removed total", _set_path(cp + ["star", "causal_enablement", "first_role_removed_total"], 5))
    add("condensation_topology", "grid max repair cost", _set_path(cp + ["grid2x3", "max_repair_cost"], 2))
    add("condensation_topology", "path recovery cost", _set_path(cp + ["path", "recovery", 1, "min_repair_events"], 2))
    add("condensation_topology", "star all recoverable", _set_path(cp + ["star", "all_single_site_recoverable"], False))
    add("condensation_topology", "grid trace final goal", _set_path(cp + ["grid2x3", "intact", "growth_trace", "final_goal"], False))
    add("condensation_topology", "cycle trace catalyst", _set_path(cp + ["cycle", "intact", "growth_trace", "steps", 2, "catalyst"], 2))

    # --- condensation rules / scale ---
    cr = ["resource_condensation", "rule_variants_path6"]
    add("condensation_rule_scale", "threshold1 reachable", _set_path(cr + ["path_threshold1_prevented", "goal_reachable"], False))
    add("condensation_rule_scale", "threshold1 min", _set_path(cr + ["path_threshold1_prevented", "min_events"], 5))
    add("condensation_rule_scale", "threshold1 witness", _set_path(cr + ["path_threshold1_prevented", "witness"], []))
    add("condensation_rule_scale", "threshold3 reachable", _set_path(cr + ["path_threshold3_intact", "goal_reachable"], True))
    add("condensation_rule_scale", "no grow reachable", _set_path(cr + ["path_no_grow_intact", "goal_reachable"], True))
    add("condensation_rule_scale", "no organize reachable", _set_path(cr + ["path_no_organize_intact", "goal_reachable"], True))
    cs = ["resource_condensation", "scale"]
    add("condensation_rule_scale", "con scale total", _set_path(cs + ["checks_total"], 188))
    add("condensation_rule_scale", "con scale all optimal", _set_path(cs + ["all_schedules_optimal"], False))
    add("condensation_rule_scale", "con exact matches", _set_path(cs + ["exact_n6_all_match"], False))
    add("condensation_rule_scale", "con exact row min", _set_path(cs + ["exact_n6_bfs_checks", 0, "min_events"], 3))
    add("condensation_rule_scale", "con exact row matches", _set_path(cs + ["exact_n6_bfs_checks", 2, "matches"], False))
    add("condensation_rule_scale", "con scale row optimal", _set_path(cs + ["rows", 0, "schedule_optimal"], False))
    add("condensation_rule_scale", "con scale row events", _set_path(cs + ["rows", 5, "event_count"], 99))
    add("condensation_rule_scale", "con scale row counts", _set_path(cs + ["rows", 10, "achieved_counts", "catalyst"], 99))
    add("condensation_rule_scale", "con scale row expected", _set_path(cs + ["rows", -1, "expected_lower_bound_k_plus_r_plus_1"], 99))
    add("condensation_rule_scale", "con scale row events list", _set_path(cs + ["rows", 3, "events"], []))
    add("condensation_rule_scale", "con scale principle empty", _set_path(cs + ["principle"], ""))

    # --- cross-family synthesis ---
    fa = ["cross_family", "family_A_role_catalyzed_generations"]
    add("cross_family", "A path intact", _set_path(fa + ["path_intact_min_events"], 4))
    add("cross_family", "A path removed", _set_path(fa + ["path_removed_total_min"], 6))
    add("cross_family", "A path prevented", _set_path(fa + ["path_prevented_reachable"], True))
    add("cross_family", "A first role intact", _set_path(fa + ["first_role_intact"], 3))
    add("cross_family", "A first role removed", _set_path(fa + ["first_role_removed_total"], 5))
    add("cross_family", "A star alternating", _set_path(fa + ["star_alternating_goal_reachable"], True))
    add("cross_family", "A star count only", _set_path(fa + ["star_count_only_min"], 4))
    add("cross_family", "A scale checks", _set_path(fa + ["scale_checks"], 17))
    add("cross_family", "A scale checks 18", _set_path(fa + ["scale_checks"], 18))
    add("cross_family", "A scale optimal", _set_path(fa + ["scale_all_optimal"], False))
    add("cross_family", "A representation invariant", _set_path(fa + ["representation_invariant"], False))
    add("cross_family", "A rule family empty", _set_path(fa + ["rule_family"], ""))
    add("cross_family", "A goal empty", _set_path(fa + ["goal"], ""))
    add("cross_family", "A scale formula empty", _set_path(fa + ["scale_formula"], ""))
    fb = ["cross_family", "family_B_resource_condensation"]
    add("cross_family", "B path intact", _set_path(fb + ["path_intact_min_events"], 5))
    add("cross_family", "B path removed", _set_path(fb + ["path_removed_total_min"], 8))
    add("cross_family", "B path prevented", _set_path(fb + ["path_prevented_reachable"], True))
    add("cross_family", "B first catalyst", _set_path(fb + ["first_catalyst_intact"], 3))
    add("cross_family", "B first role intact", _set_path(fb + ["first_role_intact"], 4))
    add("cross_family", "B first role removed", _set_path(fb + ["first_role_removed_total"], 5))
    add("cross_family", "B all intact", _set_path(fb + ["all_topologies_intact_cost6"], False))
    add("cross_family", "B all prevented", _set_path(fb + ["all_topologies_prevented_unreachable"], False))
    add("cross_family", "B all removed", _set_path(fb + ["all_topologies_removed_total9"], False))
    add("cross_family", "B scale checks", _set_path(fb + ["scale_checks"], 188))
    add("cross_family", "B scale optimal", _set_path(fb + ["scale_all_optimal"], False))
    add("cross_family", "B rule family empty", _set_path(fb + ["rule_family"], ""))
    add("cross_family", "B scale formula empty", _set_path(fb + ["scale_formula"], ""))
    add("cross_family", "shared principles empty", _set_path(["cross_family", "shared_principles"], []))
    add("cross_family", "tensions empty", _set_path(["cross_family", "tensions_resolved_scoped"], {}))
    add("cross_family", "tension value empty", _set_path(["cross_family", "tensions_resolved_scoped", "autonomous_vs_supplied"], ""))
    add("cross_family", "cross scope empty", _set_path(["cross_family", "scope"], ""))
    add("cross_family", "cross study wrong", _set_path(["cross_family", "study"], "wrong_cross_study"))

    # --- results summary consistency ---
    sm = ["summary"]
    add("results", "schema", lambda r, res: res.__setitem__("schema", "wrong_schema"))
    add("results", "study", _set_results(sm + ["study"], "wrong_study"))
    add("results", "gen path intact", _set_results(sm + ["generational_organization", "by_graph", "path", "intact_min_events"], 4))
    add("results", "gen path witness", _set_results(sm + ["generational_organization", "by_graph", "path", "intact_witness"], []))
    add("results", "gen rule no_catalyze", _set_results(sm + ["generational_organization", "rule_variants", "intact_no_catalyze", "min_events"], 5))
    add("results", "gen representation", _set_results(sm + ["generational_organization", "representation_invariant"], False))
    add("results", "gen scale total", _set_results(sm + ["generational_organization", "scale", "checks_total"], 23))
    add("results", "gen scale total 18", _set_results(sm + ["generational_organization", "scale", "checks_total"], 18))
    add("results", "gen scale min formula", _set_results(sm + ["generational_organization", "scale", "min_events_formula"], "L+1"))
    add("results", "gen scale capacity formula", _set_results(sm + ["generational_organization", "scale", "capacity_formula"], "n >= L+2"))
    add("results", "gen scale L4 min", _set_results(sm + ["generational_organization", "scale", "exact_n6_L4_min_events"], 4))
    add("results", "gen scale L6 min", _set_results(sm + ["generational_organization", "scale", "exact_n6_L6_min_events"], 7))
    add("results", "gen scale principle", _set_results(sm + ["generational_organization", "scale", "principle"], ""))
    add("results", "gen counterexamples", _set_results(sm + ["generational_organization", "counterexample_names"], []))
    add("results", "con path intact", _set_results(sm + ["resource_condensation", "by_graph", "path", "intact_min_events"], 5))
    add("results", "con rule threshold3", _set_results(sm + ["resource_condensation", "rule_variants", "path_threshold3_intact", "goal_reachable"], True))
    add("results", "con scale total", _set_results(sm + ["resource_condensation", "scale", "checks_total"], 188))
    add("results", "cross A invariant", _set_results(sm + ["cross_family", "family_A_invariants", "path_intact_min_events"], 4))
    add("results", "cross A first role removed", _set_results(sm + ["cross_family", "family_A_invariants", "first_role_removed_total"], 5))
    add("results", "cross A scale checks", _set_results(sm + ["cross_family", "family_A_invariants", "scale_checks"], 18))
    add("results", "cross B first role removed", _set_results(sm + ["cross_family", "family_B_invariants", "first_role_removed_total"], 5))
    add("results", "cross B invariant", _set_results(sm + ["cross_family", "family_B_invariants", "all_topologies_removed_total9"], False))
    add("results", "lean theorems", _set_results(sm + ["lean_theorems"], []))
    add("results", "summary scope", _set_results(sm + ["scope"], ""))
    add("results", "data files missing", _del_results(["data_files"]))

    # --- raw hash integrity ---
    add("results_hash", "raw hash zero", _set_results(["data_files", "raw.json"], "0" * 64), use_hash=True)
    add("results_hash", "raw hash missing", _del_results(["data_files", "raw.json"]), use_hash=True)
    add(
        "results_hash",
        "stale raw hash",
        _set_results(
            ["data_files", "raw.json"],
            "de53f795b1c01f88bf3aba7ab66b490008f8555d5e0888caf4a72079058c8fc2",
        ),
        use_hash=True,
    )

    # --- auditor-rework fields: star witness, grid no-catalyze, equal-cost
    # controls, condensation organize-on-raw, and cross-family equal-cost ---
    gsw = ["generational_organization", "star_role_scaffold_adjacency_witness"]
    add("auditor_rework", "star witness valid_word", _set_path(gsw + ["valid_word"], False))
    add("auditor_rework", "star witness all enabled", _set_path(gsw + ["all_events_enabled"], False))
    add("auditor_rework", "star witness word", _set_path(gsw + ["word"], ["nucleate_0"]))
    add("auditor_rework", "star witness final state", _set_path(gsw + ["final_state"], [0, 0, 0, 0, 0, 0]))
    add("auditor_rework", "star witness role sites", _set_path(gsw + ["role_sites"], []))
    add("auditor_rework", "star witness scaffold sites", _set_path(gsw + ["scaffold_sites"], [1]))
    add("auditor_rework", "star witness adjacency map", _set_path(gsw + ["role_scaffold_adjacency"], {}))
    add("auditor_rework", "star witness adjacent", _set_path(gsw + ["role_scaffold_adjacent"], False))
    add("auditor_rework", "star witness catalyzed sites", _set_path(gsw + ["newly_catalyzed_scaffold_sites"], []))
    add("auditor_rework", "star witness role adjacent new", _set_path(gsw + ["role_adjacent_newly_catalyzed_scaffold"], False))
    add("auditor_rework", "star witness chain3", _set_path(gsw + ["alternating_chain_length3"], []))
    add("auditor_rework", "star witness chain4", _set_path(gsw + ["alternating_chain_length4"], [1, 0, 3, 2]))
    add("auditor_rework", "star witness max path", _set_path(gsw + ["star_max_simple_path_vertices"], 4))
    add("auditor_rework", "star witness has 4 path", _set_path(gsw + ["star_has_4_vertex_simple_path"], True))
    add("auditor_rework", "star witness goal reached", _set_path(gsw + ["alternating_goal_reached"], True))
    add("auditor_rework", "star witness steps", _set_path(gsw + ["steps"], []))
    add("auditor_rework", "star witness lesson empty", _set_path(gsw + ["lesson"], ""))
    add("auditor_rework", "star witness lesson missing claim", _set_path(gsw + ["lesson"], "no 4-vertex simple path"))
    gg = ["generational_organization", "intact_no_catalyze_grid"]
    add("auditor_rework", "grid nocat reachable", _set_path(gg + ["goal_reachable"], False))
    add("auditor_rework", "grid nocat min", _set_path(gg + ["min_events"], 6))
    add("auditor_rework", "grid nocat witness", _set_path(gg + ["witness"], []))
    add("auditor_rework", "grid nocat allow catalyze", _set_path(gg + ["allow_catalyze"], True))
    add("auditor_rework", "grid nocat events enabled", _set_path(gg + ["events_all_enabled"], False))
    add("auditor_rework", "grid nocat catalyze count", _set_path(gg + ["catalyze_events_in_witness"], 1))
    add("auditor_rework", "grid nocat final state", _set_path(gg + ["final_state"], [1, 0, 1, 0, 0, 0]))
    add("auditor_rework", "grid nocat final chain", _set_path(gg + ["final_alternating_chain"], []))
    add("auditor_rework", "grid nocat final goal", _set_path(gg + ["final_goal"], False))
    add("auditor_rework", "grid nocat adjacency without catalysis", _set_path(gg + ["final_adjacency_without_catalysis"], False))
    add("auditor_rework", "grid nocat lesson empty", _set_path(gg + ["lesson"], ""))
    add("auditor_rework", "grid nocat lesson missing claim", _set_path(gg + ["lesson"], "catalyze only"))
    gep = gp + ["path", "equal_cost_control"]
    add("auditor_rework", "gen path ecc retained post", _set_path(gep + ["retained_post_goal_min"], 3))
    add("auditor_rework", "gen path ecc removed post", _set_path(gep + ["removed_post_goal_min"], 4))
    add("auditor_rework", "gen path ecc retained total", _set_path(gep + ["retained_total_min"], 5))
    add("auditor_rework", "gen path ecc removed total", _set_path(gep + ["removed_total_min"], 6))
    add("auditor_rework", "gen path ecc matched budget", _set_path(gep + ["matched_equal_prefix_budget"], 5))
    add("auditor_rework", "gen path ecc noop total", _set_path(gep + ["noop_total_min"], 8))
    add("auditor_rework", "gen path ecc noop equals removed", _set_path(gep + ["noop_equals_removed_total"], False))
    add("auditor_rework", "gen path ecc retained success", _set_path(gep + ["goal_success_at_matched_budget", "retained"], False))
    add("auditor_rework", "gen path ecc removed success", _set_path(gep + ["goal_success_at_matched_budget", "removed"], True))
    add("auditor_rework", "gen path ecc retained prefix", _set_path(gep + ["retained", "prefix"], ["nucleate_1"]))
    add("auditor_rework", "gen path ecc removed prefix", _set_path(gep + ["removed", "prefix"], ["nucleate_1"]))
    add("auditor_rework", "gen path ecc idle noop", _set_path(gep + ["retained", "idle_disrupt_noop"], False))
    add("auditor_rework", "gen path ecc post equals initial", _set_path(gep + ["removed", "post_equals_initial"], False))
    add("auditor_rework", "gen path ecc lesson empty", _set_path(gep + ["lesson"], ""))
    add("auditor_rework", "gen path ecc retained steps", _set_path(gep + ["retained", "steps"], []))
    add("auditor_rework", "gen path ecc post goal", _set_path(gep + ["retained", "post_prefix_goal", "min_events"], 3))
    add("auditor_rework", "gen path ecc post state", _set_path(gep + ["retained", "post_state"], [1, 0, 1, 0, 0, 0]))
    ges = gp + ["star", "equal_cost_control"]
    add("auditor_rework", "gen star ecc retained post", _set_path(ges + ["retained_post_goal_min"], 3))
    add("auditor_rework", "gen star ecc matched budget", _set_path(ges + ["matched_equal_prefix_budget"], 6))
    add("auditor_rework", "gen star ecc noop total", _set_path(ges + ["noop_total_min"], 0))
    add("auditor_rework", "gen star ecc noop equals removed", _set_path(ges + ["noop_equals_removed_total"], False))
    add("auditor_rework", "gen star ecc retained success", _set_path(ges + ["goal_success_at_matched_budget", "retained"], True))
    add("auditor_rework", "gen grid ecc retained total", _set_path(gp + ["grid2x3", "equal_cost_control", "retained_total_min"], 7))
    add("auditor_rework", "gen cycle ecc removed post", _set_path(gp + ["cycle", "equal_cost_control", "removed_post_goal_min"], 4))
    add("auditor_rework", "gen rule summary wrong", _set_path(["generational_organization", "rule_summary"], "wrong rule summary"))
    cep = cp + ["path", "equal_cost_control"]
    add("auditor_rework", "con path ecc retained post", _set_path(cep + ["retained_post_goal_min"], 3))
    add("auditor_rework", "con path ecc removed post", _set_path(cep + ["removed_post_goal_min"], 5))
    add("auditor_rework", "con path ecc retained total", _set_path(cep + ["retained_total_min"], 6))
    add("auditor_rework", "con path ecc removed total", _set_path(cep + ["removed_total_min"], 8))
    add("auditor_rework", "con path ecc matched budget", _set_path(cep + ["matched_equal_prefix_budget"], 6))
    add("auditor_rework", "con path ecc noop total", _set_path(cep + ["noop_total_min"], 8))
    add("auditor_rework", "con path ecc noop equals removed", _set_path(cep + ["noop_equals_removed_total"], False))
    add("auditor_rework", "con path ecc retained success", _set_path(cep + ["goal_success_at_matched_budget", "retained"], False))
    add("auditor_rework", "con path ecc removed success", _set_path(cep + ["goal_success_at_matched_budget", "removed"], True))
    add("auditor_rework", "con path ecc retained prefix", _set_path(cep + ["retained", "prefix"], ["gather_1"]))
    add("auditor_rework", "con path ecc lesson empty", _set_path(cep + ["lesson"], ""))
    add("auditor_rework", "con star ecc removed total", _set_path(cp + ["star", "equal_cost_control", "removed_total_min"], 8))
    add("auditor_rework", "con grid ecc matched budget", _set_path(cp + ["grid2x3", "equal_cost_control", "matched_equal_prefix_budget"], 6))
    add("auditor_rework", "con rule summary wrong", _set_path(["resource_condensation", "rule_summary"], "wrong rule summary"))
    add("auditor_rework", "con rule summary no raw", _set_path(["resource_condensation", "rule_summary"], CON_RULE_SUMMARY.replace("(raw 1 permitted)", "(raw forbidden)")))
    add("auditor_rework", "con organize allowed old states", _set_path(["resource_condensation", "organize_allowed_old_states"], [0, 2]))
    add("auditor_rework", "con organize allowed missing double", _set_path(["resource_condensation", "organize_allowed_old_states"], [0, 1]))
    add("auditor_rework", "con organize allowed empty", _set_path(["resource_condensation", "organize_allowed_old_states"], []))
    ce = ["cross_family", "equal_cost_control"]
    cea = ce + ["family_A_role_catalyzed_generations"]
    add("auditor_rework", "cross ecc A idle site", _set_path(["cross_family", "equal_cost_control", "idle_site"], 4))
    add("auditor_rework", "cross ecc A retained post", _set_path(cea + ["retained_post_goal_min"], 3))
    add("auditor_rework", "cross ecc A removed post", _set_path(cea + ["removed_post_goal_min"], 4))
    add("auditor_rework", "cross ecc A retained total", _set_path(cea + ["retained_total_min"], 5))
    add("auditor_rework", "cross ecc A removed total", _set_path(cea + ["removed_total_min"], 6))
    add("auditor_rework", "cross ecc A matched budget", _set_path(cea + ["matched_equal_prefix_budget"], 5))
    add("auditor_rework", "cross ecc A noop total", _set_path(cea + ["noop_total_min"], 8))
    add("auditor_rework", "cross ecc A noop equals removed", _set_path(cea + ["noop_equals_removed_total"], False))
    add("auditor_rework", "cross ecc A retained success", _set_path(cea + ["retained_goal_success_at_matched_budget"], False))
    add("auditor_rework", "cross ecc A removed success", _set_path(cea + ["removed_goal_success_at_matched_budget"], True))
    add("auditor_rework", "cross ecc A consistency", _set_path(cea + ["path_cycle_grid_consistent"], False))
    add("auditor_rework", "cross ecc A star matched", _set_path(cea + ["star_matched_equal_prefix_budget"], 6))
    add("auditor_rework", "cross ecc A per path retained", _set_path(cea + ["per_graph", "path", "retained_total_min"], 7))
    add("auditor_rework", "cross ecc A per grid removed", _set_path(cea + ["per_graph", "grid2x3", "removed_total_min"], 8))
    add("auditor_rework", "cross ecc A lesson empty", _set_path(cea + ["lesson"], ""))
    add("auditor_rework", "cross ecc A star note empty", _set_path(cea + ["star_note"], ""))
    add("auditor_rework", "cross ecc A per path lesson", _set_path(cea + ["per_graph", "path", "lesson"], ""))
    ceb = ce + ["family_B_resource_condensation"]
    add("auditor_rework", "cross ecc B retained post", _set_path(ceb + ["retained_post_goal_min"], 3))
    add("auditor_rework", "cross ecc B removed post", _set_path(ceb + ["removed_post_goal_min"], 5))
    add("auditor_rework", "cross ecc B retained total", _set_path(ceb + ["retained_total_min"], 6))
    add("auditor_rework", "cross ecc B removed total", _set_path(ceb + ["removed_total_min"], 8))
    add("auditor_rework", "cross ecc B matched budget", _set_path(ceb + ["matched_equal_prefix_budget"], 6))
    add("auditor_rework", "cross ecc B noop total", _set_path(ceb + ["noop_total_min"], 8))
    add("auditor_rework", "cross ecc B noop equals removed", _set_path(ceb + ["noop_equals_removed_total"], False))
    add("auditor_rework", "cross ecc B retained success", _set_path(ceb + ["retained_goal_success_at_matched_budget"], False))
    add("auditor_rework", "cross ecc B removed success", _set_path(ceb + ["removed_goal_success_at_matched_budget"], True))
    add("auditor_rework", "cross ecc B consistency", _set_path(ceb + ["all_four_graphs_consistent"], False))
    add("auditor_rework", "cross ecc B per star retained", _set_path(ceb + ["per_graph", "star", "retained_total_min"], 8))
    add("auditor_rework", "cross ecc B per path removed", _set_path(ceb + ["per_graph", "path", "removed_total_min"], 8))
    add("auditor_rework", "cross ecc B lesson empty", _set_path(ceb + ["lesson"], ""))
    add("auditor_rework", "cross ecc top lesson empty", _set_path(ce + ["lesson"], ""))
    add("auditor_rework", "cross A rule family mismatch", _set_path(fa + ["rule_family"], "wrong rule family"))
    add("auditor_rework", "cross A goal mismatch", _set_path(fa + ["goal"], "wrong goal"))
    sg = ["summary", "generational_organization"]
    add("auditor_rework", "summary gen star witness valid", _set_results(sg + ["star_role_scaffold_adjacency_witness", "valid_word"], False))
    add("auditor_rework", "summary gen star max path", _set_results(sg + ["star_role_scaffold_adjacency_witness", "star_max_simple_path_vertices"], 4))
    add("auditor_rework", "summary gen grid nocat min", _set_results(sg + ["intact_no_catalyze_grid", "min_events"], 6))
    add("auditor_rework", "summary gen grid nocat witness", _set_results(sg + ["intact_no_catalyze_grid", "witness"], []))
    add("auditor_rework", "summary gen path ecc retained", _set_results(sg + ["by_graph", "path", "equal_cost_control", "retained_total_min"], 7))
    add("auditor_rework", "summary gen path ecc removed", _set_results(sg + ["by_graph", "path", "equal_cost_control", "removed_total_min"], 8))
    add("auditor_rework", "summary gen star ecc matched", _set_results(sg + ["by_graph", "star", "equal_cost_control", "matched_equal_prefix_budget"], 6))
    add("auditor_rework", "summary gen star witness lesson", _set_results(sg + ["star_role_scaffold_adjacency_witness", "lesson"], ""))
    add("auditor_rework", "summary gen grid nocat lesson", _set_results(sg + ["intact_no_catalyze_grid", "lesson"], ""))
    sc = ["summary", "resource_condensation"]
    add("auditor_rework", "summary con rule summary", _set_results(sc + ["rule_summary"], "wrong rule summary"))
    add("auditor_rework", "summary con organize allowed", _set_results(sc + ["organize_allowed_old_states"], [0, 2]))
    add("auditor_rework", "summary con path ecc retained", _set_results(sc + ["by_graph", "path", "equal_cost_control", "retained_total_min"], 8))
    add("auditor_rework", "summary con path ecc removed", _set_results(sc + ["by_graph", "path", "equal_cost_control", "removed_total_min"], 8))
    add("auditor_rework", "summary con star ecc retained", _set_results(sc + ["by_graph", "star", "equal_cost_control", "retained_total_min"], 8))
    sx = ["summary", "cross_family"]
    add("auditor_rework", "summary cross ecc A retained", _set_results(sx + ["equal_cost_control", "family_A_role_catalyzed_generations", "retained_total_min"], 7))
    add("auditor_rework", "summary cross ecc B removed", _set_results(sx + ["equal_cost_control", "family_B_resource_condensation", "removed_total_min"], 8))
    add("auditor_rework", "summary cross ecc A star matched", _set_results(sx + ["equal_cost_control", "family_A_role_catalyzed_generations", "star_matched_equal_prefix_budget"], 6))
    add("auditor_rework", "summary cross ecc B consistency", _set_results(sx + ["equal_cost_control", "family_B_resource_condensation", "all_four_graphs_consistent"], False))
    return muts


def tamper_test(
    raw: Dict[str, Any], results: Dict[str, Any], data_dir: Path = DATA
) -> Tuple[int, List[str], List[str]]:
    probes = 0
    cats: set = set()
    failures: List[str] = []
    for cat, desc, fn, use_hash in _mutations():
        r = copy.deepcopy(raw)
        res = copy.deepcopy(results)
        fn(r, res)
        probes += 1
        cats.add(cat)
        # Raw/summary mutations must be caught semantically (not by hash alone).
        if not validate(r, res, data_dir, hash_check=use_hash):
            failures.append(f"{cat}: {desc}")
    return probes, sorted(cats), failures


def main() -> int:
    raw_path = DATA / "raw.json"
    res_path = DATA / "results.json"
    if not raw_path.exists() or not res_path.exists():
        print(
            json.dumps(
                {
                    "status": "FAIL",
                    "errors": ["missing data files"],
                    "tamper_probes": 0,
                    "tamper_categories": [],
                }
            )
        )
        return 1
    raw = json.loads(raw_path.read_text())
    results = json.loads(res_path.read_text())
    errors = validate(raw, results, DATA, hash_check=True)
    probes, cats, failures = tamper_test(raw, results, DATA)
    report = {
        "status": "PASS" if (not errors and not failures) else "FAIL",
        "checks": [
            "raw_schema",
            "generational_independent_bfs_topology_repair",
            "generational_rule_representation_scale",
            "star_role_scaffold_adjacency_witness_recomputed",
            "grid_no_catalyze_control_recomputed",
            "equal_cost_controls_recomputed",
            "condensation_independent_bfs_topology_repair",
            "condensation_rule_scale",
            "condensation_organize_raw_recomputed",
            "cross_family_direct_keys_and_equal_cost",
            "results_summary_consistency",
            "raw_hash_exact_new_raw",
        ],
        "errors": errors,
        "tamper_probes": probes,
        "tamper_categories": cats,
        "tamper_failures": failures,
        "tamper_coverage_minima": {"total": 25, "categories": 6},
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
