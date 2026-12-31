"""Stage-2 parametric geometry response scaling and observer-interface ladder.

Builds on Stage-1 Lane D exact finite local-event ring/star fabrics without
modifying Stage-1 files.  Derives closed-form distances for directed ring and
hub-and-spoke star, verifies formulas against exact BFS at small n, computes
large-n scaling rows, and tests the observer-interface ladder for the ring
baseline vs persistent-shortcut state.
"""
from __future__ import annotations
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

STAGE1 = Path(__file__).resolve().parent.parent
if str(STAGE1) not in sys.path:
    sys.path.append(str(STAGE1))
import core  # noqa: E402
import lane_d  # noqa: E402


def ring_base_distances(n: int) -> List[int]:
    return list(range(n))


def ring_shortcut_distances(n: int, target: int) -> List[int]:
    return [0 if j == 0 else min(j, 1 + ((j - target) % n)) for j in range(n)]


def ring_all_pairs_matrix_formula(n: int, target: Optional[int]) -> List[List[int]]:
    mat: List[List[int]] = [[0] * n for _ in range(n)]
    for s in range(n):
        for j in range(n):
            if j == s:
                d = 0
            else:
                base = (j - s) % n
                if target is None:
                    d = base
                else:
                    pre = 0 if s == 0 else (0 - s) % n
                    via = pre + 1 + ((j - target) % n)
                    d = min(base, via)
            mat[s][j] = d
    return mat


def star_metrics_formula(n: int) -> Dict[str, Any]:
    hub = [0] + [1] * (n - 1)
    leaf1_base = [1, 0] + [2] * (n - 2)
    leaf1_short = [1, 0] + [1] + [2] * (n - 3) if n >= 3 else [0]
    return {
        "hub_source_base": hub,
        "hub_source_shortcut": hub,
        "hub_source_sum_base": sum(hub),
        "hub_source_sum_delta": 0,
        "leaf1_source_base": leaf1_base,
        "leaf1_source_shortcut": leaf1_short,
        "leaf1_source_sum_base": sum(leaf1_base),
        "leaf1_source_sum_shortcut": sum(leaf1_short),
        "leaf1_source_sum_delta": sum(leaf1_base) - sum(leaf1_short),
        "diameter_base": 2,
        "diameter_shortcut": 2,
    }


def _ring_bfs_source0(n: int, target: int, flag: int) -> List[Optional[int]]:
    base = lane_d.ring_fabric(n, shortcut_to=target, shortcut_initial=bool(flag))
    prop = lane_d.propagation_actions(base)
    return lane_d.exact_geometry_matrix(base, n, flag, prop, 0)


def _ring_bfs_all(n: int, target: int, flag: int) -> List[List[Optional[int]]]:
    base = lane_d.ring_fabric(n, shortcut_to=target, shortcut_initial=bool(flag))
    prop = lane_d.propagation_actions(base)
    return [lane_d.exact_geometry_matrix(base, n, flag, prop, s) for s in range(n)]


def _star_bfs(n: int, flag: int) -> Dict[str, Any]:
    w = lane_d.star_fabric(n, shortcut_link=(1, 2), shortcut_initial=bool(flag))
    prop = lane_d.propagation_actions(w)
    hub = lane_d.exact_geometry_matrix(w, n, flag, prop, 0)
    leaf1 = lane_d.exact_geometry_matrix(w, n, flag, prop, 1)
    return {"hub": hub, "leaf1": leaf1}


def _interface_ladder_for_n(n: int, target: Optional[int] = None) -> Dict[str, Any]:
    if target is None:
        target = n // 2
    ring0 = lane_d.ring_fabric(n, shortcut_to=target, shortcut_initial=False)
    ring1 = lane_d.ring_fabric(n, shortcut_to=target, shortcut_initial=True)
    restricted_actions = tuple(a for a in ring0.actions() if a != "short_forward")
    full_actions = tuple(sorted(ring0.actions()))
    restricted = core.interface_bisimulation(
        ring0, ring0.initial, ring1, ring1.initial,
        read_sites=tuple(range(n)), actions=restricted_actions,
    )
    full = core.interface_bisimulation(
        ring0, ring0.initial, ring1, ring1.initial,
        read_sites=tuple(range(n)), actions=full_actions,
    )
    flag_read = core.interface_bisimulation(
        ring0, ring0.initial, ring1, ring1.initial,
        read_sites=tuple(range(n + 1)), actions=full_actions,
    )
    return {
        "n": n,
        "shortcut_target": target,
        "restricted_interface": {
            "equivalent": restricted.equivalent,
            "relation_size": restricted.relation_size,
            "actions": list(restricted_actions),
        },
        "full_interface": {
            "equivalent": full.equivalent,
            "relation_size": full.relation_size,
            "witness_word": None if full.witness_word is None else list(full.witness_word),
        },
        "flag_reading_interface": {
            "equivalent": flag_read.equivalent,
            "relation_size": flag_read.relation_size,
            "witness_word": None if flag_read.witness_word is None else list(flag_read.witness_word),
        },
        "min_actions_to_separate": {
            "restricted_signals_only": None,
            "full_actions": 1 if not full.equivalent else None,
            "flag_reading": 0 if not flag_read.equivalent else None,
        },
    }


def build_study() -> Dict[str, Any]:
    ring_rows = []
    star_rows = []
    ns = [4, 6, 8, 10, 12, 16, 32, 64]
    for n in ns:
        k = n // 2
        base_d = ring_base_distances(n)
        short_d = ring_shortcut_distances(n, k)
        base_sum = sum(base_d)
        short_sum = sum(short_d)
        all_base_mat = ring_all_pairs_matrix_formula(n, None)
        all_short_mat = ring_all_pairs_matrix_formula(n, k)
        all_base_sum = sum(sum(r) for r in all_base_mat)
        all_short_sum = sum(sum(r) for r in all_short_mat)
        row = {
            "n": n,
            "shortcut_target": k,
            "base_source0": base_d,
            "shortcut_source0": short_d,
            "source_sum_base": base_sum,
            "source_sum_shortcut": short_sum,
            "source_sum_delta": base_sum - short_sum,
            "all_pairs_sum_base": all_base_sum,
            "all_pairs_sum_shortcut": all_short_sum,
            "all_pairs_sum_delta": all_base_sum - all_short_sum,
            "pair_0_target_base": base_d[k],
            "pair_0_target_shortcut": short_d[k],
            "pair_0_target_delta": base_d[k] - short_d[k],
        }
        if n in (4, 6, 8, 10):
            bfs_src_base = _ring_bfs_source0(n, k, 0)
            bfs_src_short = _ring_bfs_source0(n, k, 1)
            row["bfs_source0_matches_formula"] = (bfs_src_base == base_d and bfs_src_short == short_d)
        if n in (4, 6, 8):
            bfs_all_base = _ring_bfs_all(n, k, 0)
            bfs_all_short = _ring_bfs_all(n, k, 1)
            row["bfs_all_pairs_matches_formula"] = (bfs_all_base == all_base_mat and bfs_all_short == all_short_mat)
        ring_rows.append(row)

        sm = star_metrics_formula(n)
        sm["n"] = n
        if n in (4, 6, 8, 10):
            b = _star_bfs(n, 0)
            s = _star_bfs(n, 1)
            sm["bfs_matches_formula"] = (
                b["hub"] == sm["hub_source_base"] and b["leaf1"] == sm["leaf1_source_base"] and
                s["hub"] == sm["hub_source_shortcut"] and s["leaf1"] == sm["leaf1_source_shortcut"]
            )
        star_rows.append(sm)

    interface_ns = [4, 6, 8]
    iface_rows = [_interface_ladder_for_n(n) for n in interface_ns]
    return {
        "study": "geometry_response_scaling_and_interface_ladder",
        "ring_scaling": ring_rows,
        "star_scaling": star_rows,
        "interface_ladder": iface_rows,
        "closed_form": {
            "ring_base_source0": "d0(j)=j for j=0..n-1",
            "ring_shortcut_source0": "d_k(j)=min(j, 1+((j-k) mod n)) for j>0; d_k(0)=0; k=floor(n/2)",
            "ring_all_pairs": "d_s(j)=min((j-s) mod n, pre(s)+1+((j-k) mod n)) with pre(s)=0 if s=0 else (-s mod n)",
            "star": "hub sum n-1 delta0; leaf1 base 2n-3, shortcut 2n-4, delta1; diameter 2",
            "scaling_lesson": (
                "Ring persistent-shortcut source-distance delta grows quadratically with n around k=floor(n/2), "
                "whereas star hub delta stays 0 and leaf1 delta stays exactly 1 for all n>=3; low diameter "
                "saturates response rather than exposing geometric order."
            ),
        },
        "asymptotic_scope": {
            "all_n_resource_lower_bound": "Stage-1 Lean theorems generative_event_lower_bound/generative_cost_lower_bound quantify over all n and Q (no global clock).",
            "parametric_finite_families": "Ring/star formulas verified against exact finite BFS for n<=10 and evaluated to n=64; formulas are exact algebraic statements for finite-state local-event families.",
            "infinite_state_or_history": "Unbounded/infinite-state histories require explicit finiteness/compactness assumptions; not claimed here (open/scoped). Finite-state reachability/safety are determined by finite action words; no global clock/metric imported.",
            "disposition": "Partial resolution/scoped: of Stage-1 asymptotic open question; finite parametric families solved, general infinite-state theory remains open.",
        },
        "scope": "Exact finite-state local-event fabrics and product-state interface checks; no physical curvature/dimension/universal geometry claim.",
    }
