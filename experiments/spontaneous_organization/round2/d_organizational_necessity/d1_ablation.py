#!/usr/bin/env python3
"""D1 operational ablation study on the rootless symmetric pathway world.

Run:
    python3 experiments/spontaneous_organization/round2/d_organizational_necessity/d1_ablation.py
    python3 .../d1_ablation.py --check

Writes ``data/d1_results.json`` next to this file.  All computations are exact
finite enumerations / exact BFS over the 11,664-state finite world defined in
``d1_world.py``.  No Monte Carlo, floating-point frontier, infinite/asymptotic,
fair-schedule, or physical/quantum/gravity claim is made.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import d1_world as W  # noqa: E402

DATA_PATH = HERE / "data" / "d1_results.json"


# ---------------------------------------------------------------------------
# Helpers over the world
# ---------------------------------------------------------------------------

def has_cycle_in_interior(state: W.State) -> bool:
    A = list(W.active_nodes(state))
    if len(A) < 3:
        return False
    parent = {a: a for a in A}

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in W.interior_edges(state):
        ra, rb = find(a), find(b)
        if ra == rb:
            return True
        parent[ra] = rb
    return False


def all_active_edges_renewed(state: W.State) -> bool:
    return all(
        state[W.N + k] == W.L
        for k in range(W.EDGE_COUNT)
        if state[W.N + k] > 0
    )


def is_bridge_in_interior(state: W.State, pair: Tuple[int, int]) -> bool:
    A = W.active_nodes(state)
    I = [p for p in W.interior_edges(state) if p != pair]
    return not W.connected_on(A, I)


def phi_from_counts(a: int, b: int, c: int, d: int) -> Optional[float]:
    den = math.sqrt((a + b) * (c + d) * (a + c) * (b + d))
    if den == 0:
        return None
    return round((a * d - b * c) / den, 6)


def frac_str(num: int, den: int) -> Dict[str, object]:
    return {
        "numerator": num,
        "denominator": den,
        "decimal": None if den == 0 else round(num / den, 6),
    }


def summary_with_status(space: W.StateSpace, state: W.State, status: Dict[str, object]) -> Dict[str, object]:
    out = W.state_summary(state)
    out.update(status)
    return out


# ---------------------------------------------------------------------------
# Main study builder
# ---------------------------------------------------------------------------

def build_results() -> Dict[str, object]:
    n, L = W.N, W.L
    space = W.StateSpace(n, L)
    zero = (0,) * (n + space.m)
    assert len(space.states) == 11664
    assert space.m == 6

    # ---- distances and predicate state sets --------------------------------
    closed_states = [s for s in space.states if W.closed_collective(s)]
    cc_states = [s for s in space.states if W.cycle_core(s)]
    collected_states = [s for s in space.states if W.collective(s)]
    assert len(collected_states) == 5700
    assert len(closed_states) == 716
    assert len(cc_states) == 336

    dist_closed_any = space.reverse_bfs(closed_states, "constructive")
    dist_closed_any_all = space.reverse_bfs(closed_states, "all")
    dist_cc_any = space.reverse_bfs(cc_states, "constructive")
    dist_cc_any_all = space.reverse_bfs(cc_states, "all")

    closed_by_mask: Dict[int, List[W.State]] = {
        mk: [s for s in closed_states if W.active_mask(s) == mk]
        for mk in range(1 << n)
    }
    cc_by_mask: Dict[int, List[W.State]] = {
        mk: [s for s in cc_states if W.active_mask(s) == mk]
        for mk in range(1 << n)
    }
    dist_closed_mask = {
        mk: space.reverse_bfs(closed_by_mask[mk], "constructive")
        for mk in range(1 << n)
    }
    dist_closed_mask_all = {
        mk: space.reverse_bfs(closed_by_mask[mk], "all")
        for mk in range(1 << n)
    }
    dist_cc_mask = {
        mk: space.reverse_bfs(cc_by_mask[mk], "constructive")
        for mk in range(1 << n)
    }
    cc_by_size: Dict[int, List[W.State]] = {
        sz: [s for s in cc_states if len(W.active_nodes(s)) == sz]
        for sz in range(n + 1)
    }
    dist_cc_size = {
        sz: space.reverse_bfs(cc_by_size[sz], "constructive")
        for sz in range(n + 1)
    }

    idx = space.index

    # ---- self-maintenance statuses ----------------------------------------
    def sm_same_support(s: W.State, dists=dist_closed_mask) -> bool:
        if not W.closed_collective(s):
            return False
        mk = W.active_mask(s)
        return all(
            dists[mk][idx[t]] is not None
            for _, t in space.damage_successors(s)
        )

    def sm_any_goal(s: W.State, dist=dist_closed_any) -> bool:
        if not W.closed_collective(s):
            return False
        return all(
            dist[idx[t]] is not None
            for _, t in space.damage_successors(s)
        )

    sm_same = [s for s in space.states if sm_same_support(s)]
    sm_any = [s for s in space.states if sm_any_goal(s)]
    sm_same_all = [
        s for s in space.states if sm_same_support(s, dist_closed_mask_all)
    ]
    sm_any_all = [
        s for s in space.states if sm_any_goal(s, dist_closed_any_all)
    ]
    sm_same_set = set(sm_same)
    assert len(sm_same) == 466
    assert len(sm_any) == 508
    assert len(sm_same_all) == 716
    assert len(sm_any_all) == 716
    assert len(closed_states) == 716
    assert sm_same_set.issubset(set(sm_any))
    for s in closed_states:
        assert dist_closed_any[idx[s]] == 0

    # ---- extension distance tables (for masks with vacancy) ---------------
    empty_dist = [None] * len(space.states)
    ext_closed_by_mask: Dict[int, List[Optional[int]]] = {}
    ext_sm_by_mask: Dict[int, List[Optional[int]]] = {}
    for mk in range(1 << n):
        A = set(W.mask_to_nodes(mk))
        if len(A) == 0 or len(A) == n:
            ext_closed_by_mask[mk] = empty_dist
            ext_sm_by_mask[mk] = empty_dist
            continue
        goals_closed = [
            g for g in closed_states if A < set(W.active_nodes(g))
        ]
        ext_closed_by_mask[mk] = space.reverse_bfs(goals_closed, "constructive")
        goals_sm = [
            g
            for g in closed_states
            if A < set(W.active_nodes(g)) and sm_same_support(g)
        ]
        ext_sm_by_mask[mk] = space.reverse_bfs(goals_sm, "constructive")

    def extension_dist(s: W.State, stronger: bool = False) -> Optional[int]:
        mk = W.active_mask(s)
        table = ext_sm_by_mask if stronger else ext_closed_by_mask
        return table[mk][idx[s]]

    # ---- reachability from rootless state ---------------------------------
    reach_all = space.reachable_from(zero, space.actions)
    reach_all_count = len(reach_all)
    assert reach_all_count == len(space.states) == 11664
    enabled_constructive_from_zero = [
        W.action_name(a) for a in space.constructive if space.apply(zero, a) is not None
    ]
    assert enabled_constructive_from_zero == []

    # ---- witness states ----------------------------------------------------
    witness_defs = {
        "pair": ([0, 1], {(0, 1): 2}),
        "path3": ([0, 1, 2], {(0, 1): 2, (1, 2): 2}),
        "cycle3": ([0, 1, 2], {(0, 1): 2, (1, 2): 2, (0, 2): 2}),
        "tree4": ([0, 1, 2, 3], {(0, 1): 2, (1, 2): 2, (2, 3): 2}),
        "cycle4": ([0, 1, 2, 3], {(0, 1): 2, (1, 2): 2, (2, 3): 2, (0, 3): 2}),
    }
    witnesses = {
        name: W.make_state(active, edges) for name, (active, edges) in witness_defs.items()
    }
    for name, s in witnesses.items():
        assert s in reach_all
        assert W.closed_collective(s)
        assert sm_same_support(s), name
        assert sm_any_goal(s), name

    def witness_status(s: W.State) -> Dict[str, object]:
        return {
            "closed_collective": W.closed_collective(s),
            "cycle_core": W.cycle_core(s),
            "self_maintaining_same_support": sm_same_support(s),
            "self_maintaining_any_goal": sm_any_goal(s),
            "all_actions_self_maintaining_same_support": sm_same_support(s, dist_closed_mask_all),
            "all_actions_self_maintaining_any_goal": sm_any_goal(s, dist_closed_any_all),
            "dist_closed_any": dist_closed_any[idx[s]],
            "dist_cycle_core_any": dist_cc_any[idx[s]],
            "extension_to_larger_closed": extension_dist(s, False),
            "extension_to_larger_selfmaint": extension_dist(s, True),
        }

    witness_states_out = {
        name: summary_with_status(space, s, witness_status(s))
        for name, s in witnesses.items()
    }

    # ---- ablation ladder ---------------------------------------------------
    def ablation_ladder(
        intact: W.State,
        ablated: W.State,
        ablated_pair: Optional[Tuple[int, int]] = None,
        ablated_node: Optional[int] = None,
    ) -> Dict[str, object]:
        orig_mk = W.active_mask(intact)
        abl_mk = W.active_mask(ablated)
        orig_size = len(W.active_nodes(intact))
        out: Dict[str, object] = {
            "intact_state": list(intact),
            "ablated_state": list(ablated),
            "intact_active_nodes": list(W.active_nodes(intact)),
            "ablated_active_nodes": list(W.active_nodes(ablated)),
            "ablated_state_summary": W.state_summary(ablated),
            "closed_immediate": W.closed_collective(ablated),
            "cycle_core_immediate": W.cycle_core(ablated),
            "closed_current_mask_dist": dist_closed_mask[abl_mk][idx[ablated]],
            "closed_original_mask_dist": dist_closed_mask[orig_mk][idx[ablated]],
            "closed_any_dist": dist_closed_any[idx[ablated]],
            "cycle_core_current_mask_dist": dist_cc_mask[abl_mk][idx[ablated]],
            "cycle_core_original_mask_dist": dist_cc_mask[orig_mk][idx[ablated]],
            "cycle_core_any_dist": dist_cc_any[idx[ablated]],
            "cycle_core_same_size_dist": dist_cc_size[orig_size][idx[ablated]],
            "self_maintaining_same_support_of_ablated": sm_same_support(ablated),
            "self_maintaining_any_goal_of_ablated": sm_any_goal(ablated),
            "all_actions_closed_any_dist": dist_closed_any_all[idx[ablated]],
            "all_actions_closed_original_mask_dist": dist_closed_mask_all[orig_mk][idx[ablated]],
            "all_actions_cycle_core_any_dist": dist_cc_any_all[idx[ablated]],
            "all_actions_self_maintaining_same_support_of_ablated": sm_same_support(
                ablated, dist_closed_mask_all
            ),
            "all_actions_self_maintaining_any_goal_of_ablated": sm_any_goal(
                ablated, dist_closed_any_all
            ),
        }
        out["exact_intact_restore_dist"] = space.reverse_bfs([intact], "constructive")[idx[ablated]]
        out["all_actions_exact_intact_restore_dist"] = space.reverse_bfs([intact], "all")[idx[ablated]]
        # extension beyond the intact active support (requires strictly more active nodes)
        orig_set = set(W.active_nodes(intact))
        if len(orig_set) < n:
            goals_ext = [g for g in closed_states if orig_set < set(W.active_nodes(g))]
            goals_ext_sm = [
                g for g in closed_states
                if orig_set < set(W.active_nodes(g)) and sm_same_support(g)
            ]
            out["extend_beyond_intact_closed_dist"] = space.reverse_bfs(goals_ext, "constructive")[idx[ablated]]
            out["extend_beyond_intact_selfmaint_dist"] = space.reverse_bfs(goals_ext_sm, "constructive")[idx[ablated]]
        else:
            out["extend_beyond_intact_closed_dist"] = None
            out["extend_beyond_intact_selfmaint_dist"] = None
        if ablated_pair is not None:
            p = W.pair_key(*ablated_pair)
            k = W.PAIR_INDEX[p]
            named_goals = [g for g in closed_states if g[n + k] > 0]
            out["closed_with_ablated_pair_active_dist"] = space.reverse_bfs(named_goals, "constructive")[idx[ablated]]
        if ablated_node is not None:
            named_goals = [
                g for g in closed_states if g[ablated_node] == 1
            ]
            out["closed_with_ablated_node_active_dist"] = space.reverse_bfs(named_goals, "constructive")[idx[ablated]]
        # available constructive actions from the ablated state
        out["enabled_constructive_actions"] = [
            W.action_name(a)
            for a in space.constructive
            if space.apply(ablated, a) is not None
        ]
        out["enabled_constructive_action_count"] = len(out["enabled_constructive_actions"])
        return out

    # ---- ablation witnesses ------------------------------------------------
    ablations: Dict[str, Dict[str, object]] = {}

    def add_ablation(
        aid: str,
        intact_name: str,
        ablated: W.State,
        operation: str,
        cost: int,
        classification: str,
        matched_group: str,
        pair: Optional[Tuple[int, int]] = None,
        node: Optional[int] = None,
        result: Optional[Dict[str, object]] = None,
    ) -> None:
        intact = witnesses[intact_name]
        entry: Dict[str, object] = {
            "id": aid,
            "intact_witness": intact_name,
            "operation": operation,
            "ablation_cost_one_site_writes": cost,
            "classification": classification,
            "matched_control_group": matched_group,
            "ladder": ablation_ladder(intact, ablated, ablated_pair=pair, ablated_node=node)
            if result is None
            else result,
        }
        ablations[aid] = entry

    add_ablation(
        "pair_remove_edge01",
        "pair",
        W.ablate_edge(witnesses["pair"], (0, 1)),
        "set generated interior pathway 01 lifetime 2 -> 0",
        1,
        "active_necessity_for_current_support: closed_original_mask_dist=None; "
        "only functional rescue is extension to a larger collective (closed_any_dist=3)",
        "vacancy_bridge_vs_redundant_edge_removal",
        pair=(0, 1),
    )
    add_ablation(
        "pair_remove_node0",
        "pair",
        W.ablate_node(witnesses["pair"], 0),
        "set active role site 0 -> 0",
        1,
        "single_role_site_not_necessary: exact state and original support restored in 1 event",
        "single_active_node_removal_control",
        node=0,
    )
    add_ablation(
        "pair_remove_all_active_support",
        "pair",
        W.ablate_active_support(witnesses["pair"]),
        "set all active role sites {0,1} -> 0 (whole support)",
        2,
        "total_loss_boundary: guarded constructive events disabled; no closed goal, no extension moduli",
        "support_set_total_loss_control",
    )
    add_ablation(
        "path3_remove_edge01_bridge",
        "path3",
        W.ablate_edge(witnesses["path3"], (0, 1)),
        "set generated interior pathway 01 lifetime 2 -> 0 (bridge)",
        1,
        "active_necessity_for_current_support: closed_original_mask_dist=None; "
        "extension rescues any closed goal in 3 events; cycle_core any is None",
        "vacancy_bridge_vs_redundant_edge_removal",
        pair=(0, 1),
    )
    add_ablation(
        "cycle3_remove_edge01_redundant",
        "cycle3",
        W.ablate_edge(witnesses["cycle3"], (0, 1)),
        "set generated interior pathway 01 lifetime 2 -> 0 (cycle edge)",
        1,
        "incidental_for_closed_collective_and_same_support_maintenance; "
        "predicate_encoded_for_cycle_core_same_size (fixed size None) but "
        "cycle_core is functionally recovered by a 4-cycle in 3 events",
        "vacancy_bridge_vs_redundant_edge_removal",
        pair=(0, 1),
    )
    add_ablation(
        "tree4_remove_edge01_bridge",
        "tree4",
        W.ablate_edge(witnesses["tree4"], (0, 1)),
        "set generated interior pathway 01 lifetime 2 -> 0 (bridge, saturated support)",
        1,
        "active_necessity: no closed goal reachable constructively; no premise vacancy; "
        "extension unavailable because intact state is saturated",
        "saturated_bridge_vs_redundant_edge_removal",
        pair=(0, 1),
    )
    add_ablation(
        "cycle4_remove_edge01_redundant",
        "cycle4",
        W.ablate_edge(witnesses["cycle4"], (0, 1)),
        "set generated interior pathway 01 lifetime 2 -> 0 (cycle edge, saturated support)",
        1,
        "incidental_for_closed_collective_and_same_support_maintenance; "
        "predicate_encoded_for_cycle_core: cycle_core any becomes None constructively",
        "saturated_bridge_vs_redundant_edge_removal",
        pair=(0, 1),
    )
    add_ablation(
        "tree4_decrement_edge01_2_to_1",
        "tree4",
        W.decrement_edge(witnesses["tree4"], (0, 1)),
        "decrement generated interior pathway 01 lifetime 2 -> 1 (bridge)",
        1,
        "renewal_active_necessity: immediate closed predicate remains true and exact "
        "state restores in 1 renew; ablated state loses single-damage self-maintenance "
        "because a frozen lifetime-1 bridge disconnects on edge decay",
        "saturated_bridge_vs_redundant_renewal_decrement",
        pair=(0, 1),
    )
    add_ablation(
        "cycle4_decrement_edge01_2_to_1",
        "cycle4",
        W.decrement_edge(witnesses["cycle4"], (0, 1)),
        "decrement generated interior pathway 01 lifetime 2 -> 1 (cycle edge)",
        1,
        "renewal_incidental: immediate closed and same-support self-maintenance retained; "
        "redundant cycle supplies the backup path",
        "saturated_bridge_vs_redundant_renewal_decrement",
        pair=(0, 1),
    )

    # ---- aggregate edge-removal crosstab ----------------------------------
    edge_agg: Counter = Counter()
    edge_agg_rows: Counter = Counter()
    for s in sm_same:
        mask = W.active_mask(s)
        vac = len(W.active_nodes(s)) < n
        for p in W.interior_edges(s):
            br = is_bridge_in_interior(s, p)
            t = W.ablate_edge(s, p)
            immediate = W.closed_collective(t)
            closed_any = dist_closed_any[idx[t]] is not None
            orig_restore = dist_closed_mask[mask][idx[t]] is not None
            sm_t = sm_same_support(t)
            sm_any_t = sm_any_goal(t)
            key = (br, vac, immediate, closed_any, orig_restore, sm_t, sm_any_t)
            edge_agg[key] += 1
            edge_agg_rows[key] += 1
            # category counters
            if br and not vac:
                assert not immediate and not closed_any and not orig_restore and not sm_t
            if br and vac:
                assert not immediate and closed_any and not orig_restore and not sm_t
            if (not br) and immediate:
                pass
    edge_total = sum(edge_agg.values())
    assert edge_total == 2094
    bridge_rows = [
        dict(
            bridge=k[0],
            vacancy=k[1],
            immediate_closed=k[2],
            closed_any_reachable=k[3],
            original_support_restorable=k[4],
            sm_same_support_after=k[5],
            sm_any_goal_after=k[6],
            count=v,
        )
        for k, v in sorted(edge_agg.items())
    ]
    edge_removal_summary = {
        "scope": "all active interior pathway removals (set register 2/1 -> 0) from the 466 reachable closed same-support self-maintaining states",
        "total_ablations": edge_total,
        "bridge_total": sum(v for k, v in edge_agg.items() if k[0]),
        "bridge_saturated_total": sum(v for k, v in edge_agg.items() if k[0] and not k[1]),
        "bridge_vacancy_total": sum(v for k, v in edge_agg.items() if k[0] and k[1]),
        "bridge_saturated_all_closed_unreachable": sum(
            v for k, v in edge_agg.items() if k[0] and not k[1] and not k[3]
        ),
        "bridge_vacancy_original_support_unreachable_any_closed_reachable": sum(
            v for k, v in edge_agg.items() if k[0] and k[1] and k[3] and not k[4]
        ),
        "nonbridge_total": sum(v for k, v in edge_agg.items() if not k[0]),
        "nonbridge_saturated_total": sum(
            v for k, v in edge_agg.items() if not k[0] and not k[1]
        ),
        "nonbridge_vacancy_total": sum(
            v for k, v in edge_agg.items() if not k[0] and k[1]
        ),
        "nonbridge_immediate_closed": sum(
            v for k, v in edge_agg.items() if not k[0] and k[2]
        ),
        "nonbridge_sm_same_support_preserved": sum(
            v for k, v in edge_agg.items() if not k[0] and k[5]
        ),
        "nonbridge_sm_same_support_lost": sum(
            v for k, v in edge_agg.items() if not k[0] and not k[5]
        ),
        "nonbridge_saturated_sm_same_support_lost": sum(
            v for k, v in edge_agg.items() if not k[0] and not k[1] and not k[5]
        ),
        "nonbridge_vacancy_sm_same_support_lost_any_goal_of_closed_ablated_state_true": sum(
            v for k, v in edge_agg.items() if not k[0] and k[1] and not k[5] and k[6]
        ),
        "crosstab": bridge_rows,
    }
    assert edge_removal_summary["nonbridge_immediate_closed"] == 1920
    assert edge_removal_summary["nonbridge_sm_same_support_preserved"] == 1080
    assert edge_removal_summary["nonbridge_sm_same_support_lost"] == 840
    assert edge_removal_summary["nonbridge_saturated_sm_same_support_lost"] == 768
    assert edge_removal_summary[
        "nonbridge_vacancy_sm_same_support_lost_any_goal_of_closed_ablated_state_true"
    ] == 72
    assert (
        edge_removal_summary["bridge_saturated_all_closed_unreachable"]
        + edge_removal_summary[
            "bridge_vacancy_original_support_unreachable_any_closed_reachable"
        ]
        + edge_removal_summary["nonbridge_total"]
        == edge_removal_summary["total_ablations"]
    )

    # distance distribution for bridge vacancy and nonbridge
    bridge_vac_dists: Counter = Counter()
    for s in sm_same:
        if len(W.active_nodes(s)) >= n:
            continue
        for p in W.interior_edges(s):
            if not is_bridge_in_interior(s, p):
                continue
            t = W.ablate_edge(s, p)
            d = dist_closed_any[idx[t]]
            bridge_vac_dists["None" if d is None else str(d)] += 1
    edge_removal_summary["bridge_vacancy_all_closed_distance_histogram"] = dict(
        sorted(bridge_vac_dists.items())
    )

    # ---- aggregate renewal decrement --------------------------------------
    dec_agg: Counter = Counter()
    for s in sm_same:
        vac = len(W.active_nodes(s)) < n
        for k in range(space.m):
            if s[n + k] != 2:
                continue
            p = space.pairs[k]
            br = is_bridge_in_interior(s, p)
            t = W.decrement_edge(s, p)
            dec_agg[(br, vac, W.closed_collective(t), sm_same_support(t), sm_any_goal(t))] += 1
    dec_total = sum(dec_agg.values())
    assert dec_total == 1134
    dec_rows = [
        dict(
            bridge=k[0],
            vacancy=k[1],
            immediate_closed=k[2],
            sm_same_support_after=k[3],
            sm_any_goal_after=k[4],
            count=v,
        )
        for k, v in sorted(dec_agg.items())
    ]
    renewal_summary = {
        "scope": "all active interior pathway lifetime decrements 2 -> 1 from the 466 states",
        "total_ablations": dec_total,
        "bridge_total": sum(v for k, v in dec_agg.items() if k[0]),
        "bridge_saturated_total": sum(v for k, v in dec_agg.items() if k[0] and not k[1]),
        "bridge_saturated_sm_lost": sum(
            v for k, v in dec_agg.items() if k[0] and not k[1] and not k[3]
        ),
        "bridge_vacancy_sm_same_support_lost_any_goal_retained": sum(
            v for k, v in dec_agg.items() if k[0] and k[1] and not k[3] and k[4]
        ),
        "nonbridge_total": sum(v for k, v in dec_agg.items() if not k[0]),
        "nonbridge_sm_preserved": sum(
            v for k, v in dec_agg.items() if not k[0] and k[3]
        ),
        "immediate_closed_all": sum(v for k, v in dec_agg.items() if k[2]),
        "crosstab": dec_rows,
    }

    # ---- single-node ablation / support-range aggregate -------------------
    node_total = 0
    node_exact1 = 0
    node_orig_restore = 0
    node_summary_counts: Counter = Counter()
    for s in sm_same:
        sz = len(W.active_nodes(s))
        for i in W.active_nodes(s):
            t = W.ablate_node(s, i)
            node_total += 1
            restorers = [
                a for a in space.constructive if space.apply(t, a) == s
            ]
            if restorers:
                node_exact1 += 1
            if dist_closed_mask[W.active_mask(s)][idx[t]] is not None:
                node_orig_restore += 1
            node_summary_counts[sz] += 1
    assert node_total == 1808
    assert node_exact1 == 1808 and node_orig_restore == 1808

    # total-loss support ablation across all sm states
    support_total = 0
    support_dead = 0
    support_cost_hist: Counter = Counter()
    for s in sm_same:
        t = W.ablate_active_support(s)
        support_total += 1
        support_cost_hist[len(W.active_nodes(s))] += 1
        enabled = [a for a in space.constructive if space.apply(t, a) is not None]
        if not enabled and dist_closed_any[idx[t]] is None:
            support_dead += 1
    assert support_total == 466 and support_dead == 466

    node_support_summary = {
        "scope": "all single active-site ablations from the 466 states; plus all-active-support ablations",
        "single_node_ablations_total": node_total,
        "single_node_exact_intact_restore_in_1_event": node_exact1,
        "single_node_original_support_restorable": node_orig_restore,
        "single_node_unrecoverable": node_total - node_orig_restore,
        "single_node_support_size_histogram": {
            str(k): v for k, v in sorted(node_summary_counts.items())
        },
        "all_active_support_ablations_total": support_total,
        "all_active_support_unrecoverable": support_dead,
        "all_active_support_cost_histogram": {
            str(k): v for k, v in sorted(support_cost_hist.items())
        },
        "note": "individual role sites are never necessary; the whole active support set is a unit for guarded repair (T1 total-loss boundary).",
    }

    # ---- extension boundary and selective-destruction check ---------------
    sm_vacancy = [s for s in sm_same if len(W.active_nodes(s)) < n]
    assert len(sm_vacancy) == 50
    ext_closed_hist = Counter()
    ext_sm_hist = Counter()
    ext_none_closed = 0
    ext_none_sm = 0
    for s in sm_vacancy:
        dc = extension_dist(s, False)
        ds = extension_dist(s, True)
        if dc is None:
            ext_none_closed += 1
        else:
            ext_closed_hist[dc] += 1
        if ds is None:
            ext_none_sm += 1
        else:
            ext_sm_hist[ds] += 1
    assert ext_none_closed == 0 and ext_none_sm == 0
    assert ext_closed_hist == Counter({2: 50})
    assert ext_sm_hist == Counter({3: 50})

    # Exhaustive check: from sm states with vacancy, does any single-site
    # ablation preserve maintenance capability (some closed goal reachable) yet
    # destroy extension capability (no larger self-maintaining closed goal)?
    selective_cases = 0
    considered = 0
    sel_by_op: Dict[str, Dict[str, int]] = {
        "interior_pathway_removal": {"considered": 0, "maintenance_preserved": 0, "extension_none": 0, "selective_loss": 0},
        "pathway_lifetime_decrement": {"considered": 0, "maintenance_preserved": 0, "extension_none": 0, "selective_loss": 0},
        "single_node_removal": {"considered": 0, "maintenance_preserved": 0, "extension_none": 0, "selective_loss": 0},
    }

    def check_selective(op: str, t: W.State) -> None:
        nonlocal selective_cases, considered
        considered += 1
        row = sel_by_op[op]
        row["considered"] += 1
        maint = dist_closed_any[idx[t]] is not None
        if maint:
            row["maintenance_preserved"] += 1
        mk_t = W.active_mask(t)
        ext = (
            ext_sm_by_mask[mk_t][idx[t]]
            if mk_t not in (0, (1 << n) - 1)
            else None
        )
        if ext is None:
            row["extension_none"] += 1
        if maint and ext is None:
            selective_cases += 1
            row["selective_loss"] += 1

    for s in sm_vacancy:
        for p in W.interior_edges(s):
            check_selective("interior_pathway_removal", W.ablate_edge(s, p))
        for k in range(space.m):
            if s[n + k] != 2:
                continue
            check_selective(
                "pathway_lifetime_decrement",
                W.decrement_edge(s, space.pairs[k]),
            )
        for i in W.active_nodes(s):
            check_selective("single_node_removal", W.ablate_node(s, i))
    assert selective_cases == 0
    assert considered == sum(v["considered"] for v in sel_by_op.values()) == 348

    # Stronger check: extension beyond the *intact* active support.
    orig_masks = sorted({W.active_mask(s) for s in sm_vacancy})
    ext_beyond_sm: Dict[int, List[Optional[int]]] = {}
    for mk in orig_masks:
        A = set(W.mask_to_nodes(mk))
        goals_sm = [
            g
            for g in closed_states
            if A < set(W.active_nodes(g)) and sm_same_support(g)
        ]
        ext_beyond_sm[mk] = space.reverse_bfs(goals_sm, "constructive")
    sel_beyond: Dict[str, Dict[str, int]] = {
        "interior_pathway_removal": {"considered": 0, "maintenance_preserved": 0, "extension_none": 0, "selective_loss": 0},
        "pathway_lifetime_decrement": {"considered": 0, "maintenance_preserved": 0, "extension_none": 0, "selective_loss": 0},
        "single_node_removal": {"considered": 0, "maintenance_preserved": 0, "extension_none": 0, "selective_loss": 0},
    }
    selective_beyond = 0

    def check_selective_beyond(op: str, omk: int, t: W.State) -> None:
        nonlocal selective_beyond
        row = sel_beyond[op]
        row["considered"] += 1
        maint = dist_closed_any[idx[t]] is not None
        if maint:
            row["maintenance_preserved"] += 1
        ext = ext_beyond_sm[omk][idx[t]]
        if ext is None:
            row["extension_none"] += 1
        if maint and ext is None:
            selective_beyond += 1
            row["selective_loss"] += 1

    for s in sm_vacancy:
        omk = W.active_mask(s)
        for p in W.interior_edges(s):
            check_selective_beyond(
                "interior_pathway_removal", omk, W.ablate_edge(s, p)
            )
        for k in range(space.m):
            if s[n + k] == 2:
                check_selective_beyond(
                    "pathway_lifetime_decrement",
                    omk,
                    W.decrement_edge(s, space.pairs[k]),
                )
        for i in W.active_nodes(s):
            check_selective_beyond(
                "single_node_removal", omk, W.ablate_node(s, i)
            )
    assert selective_beyond == 0
    assert sum(v["considered"] for v in sel_beyond.values()) == 348

    extension_boundary = {
        "scope": "all 466 closed same-support self-maintaining states; 50 have at least one vacant site",
        "states_with_vacancy": len(sm_vacancy),
        "extension_to_larger_closed_distance_histogram": {
            str(k): v for k, v in sorted(ext_closed_hist.items())
        },
        "extension_to_larger_selfmaint_distance_histogram": {
            str(k): v for k, v in sorted(ext_sm_hist.items())
        },
        "extension_none_closed": ext_none_closed,
        "extension_none_selfmaint": ext_none_sm,
        "single_site_ablations_considered_on_vacancy_states": considered,
        "selective_extension_loss_check_by_operation": sel_by_op,
        "single_site_ablations_preserving_maintenance_but_destroying_extension": selective_cases,
        "selective_extension_loss_check_beyond_intact_active_set": sel_beyond,
        "single_site_ablations_preserving_maintenance_but_destroying_extension_beyond_intact": selective_beyond,
        "conclusion": (
            "Every closed same-support self-maintaining state with a vacancy can reach "
            "a larger closed collective in 2 constructive events and a larger "
            "self-maintaining one in 3; among all single-site edge/lifetime/node "
            "ablations from these states, none preserves maintenance while destroying "
            "extension. In this world extension-capability loss is not independent of "
            "maintenance loss; removing the whole active support destroys both."
        ),
    }

    # ---- minimal organization ---------------------------------------------
    sm_sizes = Counter(len(W.active_nodes(s)) for s in sm_same)
    assert sm_sizes[2] == 6
    size2_states = [s for s in sm_same if len(W.active_nodes(s)) == 2]
    shape_check = []
    for s in size2_states:
        A = list(W.active_nodes(s))
        p = W.pair_key(*A)
        edges = [(q, s[n + k]) for k, q in enumerate(space.pairs) if s[n + k] > 0]
        shape_check.append(
            {
                "active_nodes": A,
                "active_edges": [[list(q), v] for q, v in edges],
                "is_exactly_one_renewed_pair": (
                    len(edges) == 1
                    and edges[0][0] == p
                    and edges[0][1] == L
                ),
            }
        )
    assert all(row["is_exactly_one_renewed_pair"] for row in shape_check)

    # shortest construction from one symmetric nucleation (constructive after seed)
    single_nucleations = [
        space.apply(zero, a) for a in space.nucleation
    ]
    assert all(s is not None for s in single_nucleations)
    single_nucleations = [s for s in single_nucleations if s is not None]
    # all single-nucleation states one S4 orbit
    orbits = set()
    for perm in W.all_permutations():
        orbits.add(tuple(sorted(tuple(W.relabel_state(s, perm)) for s in single_nucleations)))
    # orbit size check simpler:
    orbit_from_seed0 = {
        W.relabel_state(single_nucleations[0], perm) for perm in W.all_permutations()
    }
    assert orbit_from_seed0 == set(single_nucleations)
    # BFS from all single nucleation states to sm_same via constructive actions
    multi_source = {s: 0 for s in single_nucleations}
    dq = __import__("collections").deque(single_nucleations)
    while dq:
        u = dq.popleft()
        du = multi_source[u] + 1
        for a in space.constructive:
            t = space.apply(u, a)
            if t is not None and t not in multi_source:
                multi_source[t] = du
                dq.append(t)
    min_after_seed = min(
        multi_source[s] for s in sm_same if s in multi_source
    )
    assert min_after_seed == 3
    seed0 = single_nucleations[0]
    # explicit witness from seed0 to a minimal state
    target = witnesses["pair"]
    d_seed, path_seed, final_seed = space.shortest_witness(
        seed0, lambda g: g == target, space.constructive
    )
    assert d_seed == 3 and final_seed == target
    # shortest from all-zero with all actions (including nucleation) to sm_same
    d0, path0, final0 = space.shortest_witness(
        zero, lambda g: g in sm_same_set, space.actions
    )
    assert d0 == 4 and final0 is not None and final0 in sm_same_set
    minimal_org = {
        "min_active_sites": 2,
        "self_maintaining_states_same_support_by_size": {
            str(k): v for k, v in sorted(sm_sizes.items())
        },
        "size2_states_count": len(size2_states),
        "size2_shape": "one active pair plus its single generated interior pathway at lifetime L=2; unique up to S4",
        "size2_shape_check_all": all(row["is_exactly_one_renewed_pair"] for row in shape_check),
        "size2_shape_rows": shape_check,
        "single_nucleation_states_count": len(single_nucleations),
        "single_nucleation_states_one_S4_orbit": orbit_from_seed0 == set(single_nucleations),
        "min_constructive_events_after_one_nucleation": min_after_seed,
        "witness_after_one_nucleation": path_seed,
        "witness_target": summary_with_status(space, target, witness_status(target)),
        "min_events_from_all_zero_all_actions": d0,
        "witness_from_all_zero": path0,
        "witness_from_all_zero_target": summary_with_status(
            space, final0, witness_status(final0)
        ),
    }

    # ---- association table -------------------------------------------------
    def feature_counts(fn) -> Dict[str, object]:
        tab = Counter()
        for s in space.states:
            tab[(fn(s), s in sm_same_set)] += 1
        a = tab[(True, True)]
        b = tab[(True, False)]
        c = tab[(False, True)]
        d = tab[(False, False)]
        closed_tab = Counter()
        for s in closed_states:
            closed_tab[(fn(s), s in sm_same_set)] += 1
        ca = closed_tab[(True, True)]
        cb = closed_tab[(True, False)]
        cc = closed_tab[(False, True)]
        cd = closed_tab[(False, False)]
        return {
            "reachable_scope": {
                "X_and_self_maint": a,
                "X_not_self_maint": b,
                "notX_and_self_maint": c,
                "notX_not_self_maint": d,
                "p_self_maint_given_X": frac_str(a, a + b),
                "phi": phi_from_counts(a, b, c, d),
            },
            "closed_scope": {
                "total_closed": len(closed_states),
                "X_and_self_maint": ca,
                "X_not_self_maint": cb,
                "notX_and_self_maint": cc,
                "notX_not_self_maint": cd,
                "p_self_maint_given_X": frac_str(ca, ca + cb),
                "phi": phi_from_counts(ca, cb, cc, cd),
            },
        }

    features = {
        "has_cycle_in_interior": has_cycle_in_interior,
        "all_active_edges_renewed_to_L": all_active_edges_renewed,
        "has_interior_edge": lambda s: len(W.interior_edges(s)) > 0,
        "saturated_all_sites_active": lambda s: len(W.active_nodes(s)) == n,
        "pair_01_active": lambda s: s[n + W.PAIR_INDEX[(0, 1)]] > 0,
    }
    association_table = {
        name: feature_counts(fn) for name, fn in features.items()
    }

    # ---- symmetry / rootlessness ------------------------------------------
    gens = W.adjacent_transposition_generators(n)
    total_checks = 0
    mismatches = 0
    event_set_closed = True
    action_set = set(space.actions)
    for perm in gens:
        amap = {a: W.relabel_action(a, perm) for a in space.actions}
        if set(amap.values()) != action_set:
            event_set_closed = False
        for s in space.states:
            rs = W.relabel_state(s, perm)
            for a in space.actions:
                total_checks += 1
                t = space.apply(s, a)
                rt = space.apply(rs, amap[a])
                if (t is None) != (rt is None):
                    mismatches += 1
                elif t is not None and W.relabel_state(t, perm) != rt:
                    mismatches += 1
    assert total_checks == 1329696
    assert mismatches == 0 and event_set_closed

    predicate_mismatches = 0
    all_perms = W.all_permutations(n)
    for perm in all_perms:
        for s in space.states:
            rs = W.relabel_state(s, perm)
            if (
                W.collective(s) != W.collective(rs)
                or W.closed_collective(s) != W.closed_collective(rs)
                or W.cycle_core(s) != W.cycle_core(rs)
            ):
                predicate_mismatches += 1
    assert predicate_mismatches == 0

    # action family orbit counts under S4
    def orbit_count(elements: Sequence, relabel_fn) -> int:
        remaining = set(elements)
        count = 0
        while remaining:
            x = next(iter(remaining))
            orbit = {relabel_fn(x, p) for p in all_perms}
            remaining -= orbit
            count += 1
        return count

    action_families = {
        "grow": [a for a in space.actions if a[0] == "grow"],
        "renew": [a for a in space.actions if a[0] == "renew"],
        "decay_edge": [a for a in space.actions if a[0] == "decay_edge"],
        "conduct": [a for a in space.actions if a[0] == "conduct"],
        "decay_node": [a for a in space.actions if a[0] == "decay_node"],
        "nucleate": [a for a in space.actions if a[0] == "nucleate"],
    }
    family_orbits = {
        name: {
            "size": len(acts),
            "orbit_count": orbit_count(acts, W.relabel_action),
        }
        for name, acts in action_families.items()
    }
    assert all(v["orbit_count"] == 1 for v in family_orbits.values())

    symmetry = {
        "group": "S4 acting on site indices; adjacent transpositions generate S4",
        "generators_checked": len(gens),
        "generator_transpositions": [list(g) for g in gens],
        "state_action_checks": total_checks,
        "transition_mismatches": mismatches,
        "event_family_closed_under_generators": event_set_closed,
        "predicates_relabel_invariant_all_24_perms_checks": 24 * len(space.states),
        "predicate_mismatches": predicate_mismatches,
        "all_24_permutations_count": len(all_perms),
        "site_orbit_count": orbit_count(list(range(n)), lambda x, p: p[x]),
        "pair_orbit_count": orbit_count(
            list(space.pairs),
            lambda pair, p: tuple(sorted((p[pair[0]], p[pair[1]]))),
        ),
        "action_family_orbits": family_orbits,
        "initial_state_fixed_by_all_permutations": all(
            W.relabel_state(zero, p) == zero for p in all_perms
        ),
        "single_nucleation_states": len(single_nucleations),
        "single_nucleation_one_orbit_under_S4": orbit_from_seed0 == set(single_nucleations),
        "rootless_qualification": (
            "No rule, event, or S4-invariant predicate names a root site, index order, "
            "or target shape; all event families are single S4 orbits. The all-zero "
            "initial state is S4-fixed. A symmetric unguarded nucleation channel is a "
            "declared external first distinction (not repair); choices of nucleated "
            "site are one S4 orbit. Two sorts (activity bits and pair registers) and "
            "complete pair interaction opportunity remain declared supplied structure."
        ),
    }

    # ---- matched controls --------------------------------------------------
    def extract_outcome(aid: str) -> Dict[str, object]:
        lad = ablations[aid]["ladder"]
        return {
            "ablation_id": aid,
            "closed_immediate": lad["closed_immediate"],
            "closed_any_dist": lad["closed_any_dist"],
            "closed_original_mask_dist": lad["closed_original_mask_dist"],
            "cycle_core_any_dist": lad["cycle_core_any_dist"],
            "cycle_core_same_size_dist": lad["cycle_core_same_size_dist"],
            "exact_intact_restore_dist": lad["exact_intact_restore_dist"],
            "self_maintaining_same_support_of_ablated": lad[
                "self_maintaining_same_support_of_ablated"
            ],
            "extend_beyond_intact_closed_dist": lad[
                "extend_beyond_intact_closed_dist"
            ],
            "classification": ablations[aid]["classification"],
        }

    matched_controls = {
        "saturated_bridge_vs_redundant_edge_removal": {
            "matched_on": "n=4; all four sites active; pre-ablation lifetime 2 on every active edge; one-site-write ablation of pair 01 2->0; both intact states closed+smmaint; tree4=3 edges, cycle4=4 edges",
            "tree4_bridge": extract_outcome("tree4_remove_edge01_bridge"),
            "cycle4_redundant": extract_outcome("cycle4_remove_edge01_redundant"),
            "contrast": "same operation and active support; bridge ablation destroys closed reachability, redundant cycle-edge ablation leaves same-support self-maintenance intact",
        },
        "vacancy_bridge_vs_redundant_edge_removal": {
            "matched_on": "n=4; active sites {0,1,2}; pre-ablation lifetime 2; one-site-write ablation pair 01 2->0; both intact states closed+smmaint; path3=2 edges, cycle3=3 edges",
            "path3_bridge": extract_outcome("path3_remove_edge01_bridge"),
            "cycle3_redundant": extract_outcome("cycle3_remove_edge01_redundant"),
            "contrast": "bridge ablation destroys same-support maintenance (only extension rescues); redundant cycle-edge ablation leaves same-support maintenance intact; cycle_core fixed-size predicate fails in both but existential cycle_core is recovered at size4 in 3 events only for cycle3",
        },
        "saturated_bridge_vs_redundant_renewal_decrement": {
            "matched_on": "n=4; all four sites active; one-site-write decrement pair 01 2->1; both intact states closed+smmaint; both ablated states closed immediately and exact state restores in 1 renew",
            "tree4_bridge": extract_outcome("tree4_decrement_edge01_2_to_1"),
            "cycle4_redundant": extract_outcome("cycle4_decrement_edge01_2_to_1"),
            "contrast": "bridge renewal is actively necessary for single-damage self-maintenance; redundant renewal is incidental",
        },
        "intact_no_ablation_control": {
            name: witness_status(s) for name, s in witnesses.items()
        },
        "single_node_removal_control": node_support_summary,
        "predicate_ladder_control": {
            "description": "same ablated states scored under closed, same-support, cycle_core, fixed-size cycle_core, exact-state and named-structure predicates",
            "rows": [
                {
                    "ablation_id": aid,
                    "closed_immediate": ablations[aid]["ladder"]["closed_immediate"],
                    "closed_original_mask_dist": ablations[aid]["ladder"]["closed_original_mask_dist"],
                    "closed_any_dist": ablations[aid]["ladder"]["closed_any_dist"],
                    "cycle_core_any_dist": ablations[aid]["ladder"]["cycle_core_any_dist"],
                    "cycle_core_same_size_dist": ablations[aid]["ladder"]["cycle_core_same_size_dist"],
                    "exact_intact_restore_dist": ablations[aid]["ladder"]["exact_intact_restore_dist"],
                    "closed_with_ablated_pair_active_dist": ablations[aid]["ladder"].get(
                        "closed_with_ablated_pair_active_dist"
                    ),
                }
                for aid in (
                    "pair_remove_edge01",
                    "path3_remove_edge01_bridge",
                    "cycle3_remove_edge01_redundant",
                    "tree4_remove_edge01_bridge",
                    "cycle4_remove_edge01_redundant",
                )
            ],
        },
        "all_actions_decay_as_repair_sensitivity": {
            "closed_states_total": len(closed_states),
            "closed_states_self_maintaining_same_support_all_actions": len(sm_same_all),
            "closed_states_self_maintaining_any_goal_all_actions": len(sm_any_all),
            "note": "allowing decay events in repair makes every closed state self-maintaining (decay-as-repair shrinks to a smaller closed collective); constructive-only maintenance is the declared primary protocol and the source of the active-necessity boundaries",
        },
    }

    # ---- assemble result ---------------------------------------------------
    results: Dict[str, object] = {
        "study": "D1 operational ablations on rootless self-maintaining worlds",
        "world": {
            "name": "symmetric_generated_pathway_world",
            "n_sites": n,
            "pair_lifetime_alphabet": [0, 1, L],
            "pairs": [list(p) for p in space.pairs],
            "state_space_size": len(space.states),
            "action_count": len(space.actions),
            "constructive_action_count": len(space.constructive),
            "decay_action_count": len(space.decay),
            "nucleation_action_count": len(space.nucleation),
            "initial_state": list(zero),
            "reachable_from_zero_all_actions": reach_all_count,
            "full_state_space_reached": reach_all_count == len(space.states),
            "enabled_constructive_actions_from_zero": enabled_constructive_from_zero,
            "generated_connectivity": "E(s) = {pair : lifetime register > 0}; all edge registers start at 0; complete pair set is supplied interaction opportunity, not generated connectivity",
            "nucleation_channel": "symmetric unguarded nucleate_i: inactive site -> active; declared external first distinction, excluded from maintenance, extension and ablation",
            "symmetry": symmetry,
        },
        "definitions": {
            "collective": "at least two active sites connected by active interior pathways",
            "closed_collective": "collective with no active boundary (one active endpoint) or orphan (zero active endpoints) pathway",
            "cycle_core": "closed collective in which every active site has interior-pathway degree >= 2",
            "closed_original_mask_dist": "minimum constructive events (grow/conduct/renew only) from ablated state to a closed collective with the intact active-site set",
            "closed_any_dist": "minimum constructive events to any closed collective (possibly larger active set)",
            "cycle_core_any_dist": "minimum constructive events to any cycle_core state",
            "cycle_core_same_size_dist": "minimum constructive events to a cycle_core state with the intact active-site count",
            "exact_intact_restore_dist": "minimum constructive events to the exact intact state",
            "self_maintaining_same_support": "state is closed_collective and every single-site decay (active node decay or positive edge decrement) can constructively reach a closed collective with the same active-site set",
            "self_maintaining_any_goal": "state is closed_collective and every single-site decay can constructively reach some closed collective (possibly a different/larger active set)",
            "extension_to_larger_closed": "minimum constructive events from state to a closed collective with active-site set strictly containing the state's active set",
            "extension_to_larger_selfmaint": "same, target also self_maintaining_same_support",
            "all_actions_sensitivity": "same distances with decay_node/decay_edge allowed in repair (nucleation remains excluded)",
            "ablation_operator": "external one-site write: set a generated interior pathway register to 0, decrement its lifetime 2->1, or set a role site to 0; cost matched across controls in one-site writes",
        },
        "predicate_counts": {
            "collective": len(collected_states),
            "closed_collective": len(closed_states),
            "cycle_core": len(cc_states),
        },
        "self_maintenance_counts": {
            "closed_collective_states": len(closed_states),
            "self_maintaining_same_support": len(sm_same),
            "self_maintaining_any_goal": len(sm_any),
            "all_actions_closed_states_self_maintaining_same_support": len(sm_same_all),
            "all_actions_closed_states_self_maintaining_any_goal": len(sm_any_all),
        },
        "witness_states": witness_states_out,
        "ablation_witnesses": ablations,
        "aggregate_ablations": {
            "active_interior_pathway_removal": edge_removal_summary,
            "pathway_lifetime_decrement_2_to_1": renewal_summary,
            "single_node_and_support_removal": node_support_summary,
        },
        "extension_boundary": extension_boundary,
        "minimal_organization": minimal_org,
        "association_table": association_table,
        "matched_controls": matched_controls,
        "qualifications": [
            "Finite n=4, L=2, two-sort (activity bits, pair lifetime registers) declared specialization; complete pair interaction opportunity is supplied as a well-mixed non-geometric supply.",
            "Rootless means no privileged site/index/root/target shape in rules or predicates and S4-equivariant law; a symmetric unguarded nucleation channel is a declared external first distinction and is excluded from repair.",
            "Necessity verdicts are for constructive-only maintenance (grow/conduct/renew; no decay, no nucleation), as in the Round 1 C-lane constructive protocol; allowing decay as repair makes all 716 closed states self-maintaining.",
            "Success-predicate dependence is explicit: cycle_core, fixed-size, exact-state and named-edge predicates encode requirements that closed_collective does not; active necessity claims use the weak S4-invariant closed predicate and support-preserving reachability.",
            "No asymptotic, fair-schedule, typicality, infinite-family, physical, quantum or gravity claim is made.",
        ],
    }
    return results


def canonical_bytes(obj: object) -> bytes:
    return (json.dumps(obj, indent=2, sort_keys=True) + "\n").encode("utf-8")


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--check",
        action="store_true",
        help="recompute and compare byte-identical JSON with saved results",
    )
    args = ap.parse_args(argv)

    results = build_results()
    payload = canonical_bytes(results)
    digest = hashlib.sha256(payload).hexdigest()

    if args.check:
        if not DATA_PATH.exists():
            print(f"MISSING {DATA_PATH}")
            return 1
        saved = DATA_PATH.read_bytes()
        same = saved == payload
        print(f"saved_sha256={hashlib.sha256(saved).hexdigest()}")
        print(f"recomputed_sha256={digest}")
        print(f"byte_identical={same}")
        return 0 if same else 1

    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    DATA_PATH.write_bytes(payload)
    print(f"wrote {DATA_PATH}")
    print(f"sha256={digest}")
    print(f"states={results['world']['state_space_size']}")
    print(
        "self_maint_same_support="
        f"{results['self_maintenance_counts']['self_maintaining_same_support']}"
    )
    print(
        "edge_ablations="
        f"{results['aggregate_ablations']['active_interior_pathway_removal']['total_ablations']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
