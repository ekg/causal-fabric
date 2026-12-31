"""Independent stdlib-only verifier for Autonomous Organization Dialectic Stage 1.

This module imports NO project modules.  It re-implements the two finite
local-event rule families from their operational definitions and recomputes
exact BFS values (intact/prevented/removed/first-role/repair, rule variants,
representation relabelling, scale schedules, and cross-family invariants)
before comparing them against ``data/raw.json`` and ``data/results.json``.
It also applies >=25 tamper probes across >=5 categories and rejects every one.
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
        "by_graph": by_graph,
        "rule_variants_path6": rule_variants,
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
    return {
        "study": CROSS_STUDY,
        "family_A_role_catalyzed_generations": fa,
        "family_B_resource_condensation": fb,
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
        }
    gen_rv = {
        label: {"goal_reachable": v["goal_reachable"], "min_events": v["min_events"]}
        for label, v in gen_exp["rule_variants_path6"].items()
    }
    rep = gen_exp["representation_variant"]
    gen_summary = {
        "goal": GEN_GOAL,
        "by_graph": gen_by,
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
        }
    con_rv = {
        label: {"goal_reachable": v["goal_reachable"], "min_events": v["min_events"]}
        for label, v in con_exp["rule_variants_path6"].items()
    }
    con_summary = {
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
    }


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
    # Cross-family textual structure and resolved tensions.
    fa = cross_raw.get("family_A_role_catalyzed_generations", {})
    fb = cross_raw.get("family_B_resource_condensation", {})
    if isinstance(fa, dict):
        _check_key_set(fa, CROSS_FA_KEYS, "raw.cross.family_A", err)
        for field in ("rule_family", "goal", "scale_formula"):
            if not _nonempty_str(fa.get(field)):
                err.append(f"raw.cross.family_A.{field}: expected non-empty string")
    else:
        err.append("raw.cross.family_A: expected dict")
    if isinstance(fb, dict):
        _check_key_set(fb, CROSS_FB_KEYS, "raw.cross.family_B", err)
        for field in ("rule_family", "scale_formula"):
            if not _nonempty_str(fb.get(field)):
                err.append(f"raw.cross.family_B.{field}: expected non-empty string")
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
        else:
            err.append("results.summary.resource_condensation: expected dict")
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
            elif data_files.get("raw.json") != actual_hash:
                err.append("results raw hash mismatch")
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
            "condensation_independent_bfs_topology_repair",
            "condensation_rule_scale",
            "cross_family_independent_invariants",
            "results_summary_consistency",
            "raw_hash",
        ],
        "errors": errors,
        "tamper_probes": probes,
        "tamper_categories": cats,
        "tamper_failures": failures,
        "tamper_coverage_minima": {"total": 25, "categories": 5},
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
