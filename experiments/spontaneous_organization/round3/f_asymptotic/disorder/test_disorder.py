"""Pytest checks for Round 3 F7 topology/disorder exact study."""
from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path

import pytest

from disorder_core import (
    SelfMaintenanceWorld,
    pairs_for,
    quenched_subgraph_scan,
    witness_ok,
)

HERE = Path(__file__).resolve().parent


def test_pair_generators_and_quench_filtering():
    assert pairs_for(4, "complete") == (
        (0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)
    )
    assert len(pairs_for(4, "ring")) == 4
    assert len(pairs_for(5, "star")) == 4
    w = SelfMaintenanceWorld(4, pairs_for(4, "complete"), L=2, disabled_pairs=[(0, 1)])
    assert (0, 1) not in w.pairs
    assert w.m == 5
    wn = SelfMaintenanceWorld(4, pairs_for(4, "star"), L=2, removed_nodes=[0])
    assert wn.m == 0
    with pytest.raises(ValueError):
        wn.seed_state(0)


def test_event_locality_and_absorbing_state():
    w = SelfMaintenanceWorld(4, pairs_for(4, "ring"), L=2)
    st = w.seed_state(0)
    assert w.enabled_actions(st) == tuple(
        sorted(w.enabled_actions(st), key=w.action_name)
    )
    assert all(w.rank(w.step(st, a)) != w.rank(st) for a in w.enabled_actions(st))
    zero = w.empty_state()
    assert w.enabled_actions(zero) == ()
    assert w.rank(zero) == 0
    # Every non-extinct reachable state has at least one enabled decay event.
    for s in [st, w.step(st, w.action_by_name("grow_01"))]:
        assert s is not None
        assert any(a[0].startswith("decay") for a in w.enabled_actions(s))


def test_formation_budgets_across_topologies():
    expected_cycle = {"complete": 5, "ring": 7, "path": None, "star": None, "two_pairs": None}
    expected_sat_cycle = {"complete": 8, "ring": 11, "path": None, "star": None, "two_pairs": None}
    for kind in ["complete", "ring", "path", "star", "two_pairs"]:
        w = SelfMaintenanceWorld(4, pairs_for(4, kind), L=2)
        st = w.seed_state(0)
        assert w.bfs_min_events(st, w.closed_collective, "constructive")["min_events"] == 2
        assert w.bfs_min_events(st, w.saturated_closed_collective, "constructive")["min_events"] == 3
        cyc = w.bfs_min_events(st, w.cycle_core, "constructive")
        assert cyc["min_events"] == expected_cycle[kind]
        if cyc["min_events"] is not None:
            assert witness_ok(w, st, w.cycle_core, cyc["witness"])
        else:
            assert cyc["search_exhausted"] is True
        sat = w.bfs_min_events(st, w.saturated_cycle_core, "constructive")
        assert sat["min_events"] == expected_sat_cycle[kind]


def test_finite_horizon_exact_small_values():
    w = SelfMaintenanceWorld(4, pairs_for(4, "complete"), L=2)
    st = w.seed_state(0)
    rows = w.finite_horizon_laws(st, w.closed_collective, [1, 2, 6])
    r1, r2, r6 = rows
    assert r1["p_extinct_by_h"] == Fraction(1, 4)
    assert r1["p_hit_goal_by_h"] == 0
    assert r2["p_hit_goal_by_h"] == Fraction(3, 20)
    assert r2["p_extinct_by_h"] == Fraction(1, 4)
    assert r6["p_extinct_by_h"] == Fraction(353, 640)
    assert r6["p_hit_goal_by_h"] == Fraction(1131721, 4536000)


def test_finite_budget_size_locality_exact():
    for kind in ["ring", "path"]:
        m4 = SelfMaintenanceWorld(4, pairs_for(4, kind), L=2)
        m5 = SelfMaintenanceWorld(5, pairs_for(5, kind), L=2)
        r4 = m4.finite_horizon_laws(m4.seed_state(0), m4.closed_collective, [6, 7])
        r5 = m5.finite_horizon_laws(m5.seed_state(0), m5.closed_collective, [6, 7])
        # ring identical through h6, separates at h7
        if kind == "ring":
            assert r4[0]["p_hit_goal_by_h"] == r5[0]["p_hit_goal_by_h"]
            assert r4[1]["p_hit_goal_by_h"] != r5[1]["p_hit_goal_by_h"]
        else:
            assert r4[0]["p_hit_goal_by_h"] == r5[0]["p_hit_goal_by_h"]
            assert r4[1]["p_hit_goal_by_h"] == r5[1]["p_hit_goal_by_h"]


def test_quenched_k4_census_exact():
    closed = quenched_subgraph_scan(4, pairs_for(4, "complete"), 2, 0, "closed_collective")
    assert closed["success_count"] == 56
    assert closed["budget_histogram"] == {"2": 56, "unreachable": 8}
    cycle = quenched_subgraph_scan(4, pairs_for(4, "complete"), 2, 0, "cycle_core")
    assert cycle["success_count"] == 25
    assert cycle["budget_histogram"] == {"5": 19, "7": 3, "9": 3, "unreachable": 39}
    assert cycle["conditional_mean_successful_budget"] == Fraction(143, 25)


def test_quenched_c4_fragility_and_seed_dependence():
    c4 = quenched_subgraph_scan(4, pairs_for(4, "ring"), 2, 0, "cycle_core")
    assert c4["success_count"] == 1
    assert c4["budget_histogram"] == {"7": 1, "unreachable": 15}
    path0 = quenched_subgraph_scan(4, pairs_for(4, "path"), 2, 0, "closed_collective")
    assert path0["success_count"] == 4
    star_hub = quenched_subgraph_scan(4, pairs_for(4, "star"), 2, 0, "closed_collective")
    star_leaf = quenched_subgraph_scan(4, pairs_for(4, "star"), 2, 1, "closed_collective")
    assert star_hub["success_count"] == 7
    assert star_leaf["success_count"] == 4


def test_quench_damage_transient_vs_permanent():
    k4 = SelfMaintenanceWorld(4, pairs_for(4, "complete"), L=2)
    org = k4.state_from([0, 1, 2], {(0, 1): 2, (0, 2): 2, (1, 2): 2})
    damaged = k4.step(org, k4.action_by_name("decay_edge_01"))
    assert k4.cycle_core(damaged) and not k4.saturated_cycle_core(damaged)
    assert k4.bfs_min_events(damaged, k4.cycle_core, "all")["min_events"] == 0
    assert k4.bfs_min_events(damaged, k4.saturated_cycle_core, "all")["min_events"] == 1
    k4q = SelfMaintenanceWorld(4, pairs_for(4, "complete"), L=2, disabled_pairs=[(0, 1)])
    qd = k4q.state_from([0, 1, 2], {(0, 2): 2, (1, 2): 2})
    assert not k4q.cycle_core(qd)
    assert k4q.bfs_min_events(qd, k4q.cycle_core, "all")["min_events"] == 3
    assert k4q.bfs_min_events(qd, k4q.saturated_cycle_core, "all")["min_events"] == 5
    c4q = SelfMaintenanceWorld(4, pairs_for(4, "ring"), L=2, disabled_pairs=[(0, 1)])
    c4d = c4q.state_from([0, 1, 2, 3], {(0, 3): 2, (1, 2): 2, (2, 3): 2})
    assert c4q.closed_collective(c4d)
    un = c4q.bfs_min_events(c4d, c4q.cycle_core, "all")
    assert un["min_events"] is None and un["search_exhausted"] is True
    # star hub removal destroys all collective reachability; leaf removal recovers.
    shq = SelfMaintenanceWorld(4, pairs_for(4, "star"), L=2, removed_nodes=[0])
    shd = shq.state_from([1], {})
    assert shq.bfs_min_events(shd, shq.closed_collective, "all")["min_events"] is None
    slq = SelfMaintenanceWorld(4, pairs_for(4, "star"), L=2, removed_nodes=[1])
    sld = slq.state_from([0], {})
    assert slq.bfs_min_events(sld, slq.closed_collective, "all")["min_events"] == 2


def test_results_json_key_identities():
    results = json.loads((HERE / "results.json").read_text())
    assert results["schema"].endswith("_v1")
    assert results["synthesis"]["robust_properties"][0]["id"] == "R1"
    scan = results["quenched_disorder"]["scans"]["complete_seed0_cycle_core"]
    assert scan["budget_histogram"] == {"5": 19, "7": 3, "9": 3, "unreachable": 39}
    assert scan["success_probability"] == "25/64"
    assert results["quenched_disorder"]["full_graph_vs_quenched"]["K4_cycle_core"][
        "conditional_mean_successful_budget"
    ] == "143/25"
    assert results["quench_damage"]["summary"]["transient_saturated_cycle_repair"] == {
        "K4_triangle": 1,
        "C4_full": 1,
    }
