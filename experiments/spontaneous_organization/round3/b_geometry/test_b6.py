"""Contract tests for the Round-3 B6 geometry necessity bounds lane.

Run from this directory:  python3 -m pytest -q test_b6.py
"""
from __future__ import annotations

import json
import os
from fractions import Fraction

import pytest

import b6_core as C

HERE = os.path.dirname(os.path.abspath(__file__))


def test_graph_world_invariants():
    expected = {
        "path8": (7, 1),
        "cycle8": (4, 2),
        "grid2x4": (4, 2),
        "star8": (2, 1),
        "complete8": (1, 7),
        "cube_Q3": (3, 3),
        "wagner_M8": (2, 3),
    }
    for name, (n, edges) in C.world_specs8().items():
        assert C.diameter(n, edges) == expected[name][0], name
        assert C.vertex_connectivity(n, edges) == expected[name][1], name


def test_frontier_monotonicity_and_witnesses():
    for name, (n, edges) in C.world_specs8().items():
        fr = C.diameter_register_frontier(n, edges)
        by_e = {int(k): v for k, v in fr["by_edges"].items()}
        es = sorted(by_e)
        # more realized registers can never force a larger minimum diameter
        assert all(by_e[es[i]] >= by_e[es[i + 1]] for i in range(len(es) - 1)), name
        by_d_le = {int(k): v for k, v in fr.get("by_diameter_le", {}).items()}
        ds = sorted(by_d_le)
        assert all(by_d_le[ds[i]] >= by_d_le[ds[i + 1]] for i in range(len(ds) - 1)), name
        if "witness_by_edges" in fr:
            for e_str, w in fr["witness_by_edges"].items():
                w = [tuple(sorted(x)) for x in w]
                assert len(w) == int(e_str)
                assert all(x in [tuple(sorted(y)) for y in edges] for x in w)
                assert C.diameter(n, w) == by_e[int(e_str)]
    # these bounded-degree geometric worlds have supplied diameter > 2, so they
    # cannot realize diameter 2 at any register budget.  This is not a blanket
    # bounded-degree exclusion: wagner_M8 is degree 3 and realizes diameter 2
    # at all 12 registers (Moore bound M_{3,2}=10 >= 8 permits it).
    for name in ("path8", "cycle8", "grid2x4", "cube_Q3"):
        fr = C.diameter_register_frontier(*C.world_specs8()[name])
        assert 2 not in {int(k) for k in fr["by_diameter"]}, name
    n_w, w_edges = C.world_specs8()["wagner_M8"]
    max_deg_w = max(sum(1 for e in w_edges if v in e) for v in range(n_w))
    assert max_deg_w == 3, max_deg_w
    assert C.diameter(n_w, w_edges) == 2
    fr_w = C.diameter_register_frontier(n_w, w_edges)
    assert fr_w["by_diameter"]["2"] == 12
    assert fr_w["by_diameter_le"]["2"] == 12


def test_kappa_register_lower_bound():
    for name, (n, edges) in C.world_specs8().items():
        for kappa in (2, 3):
            val = C.min_edges_for_vertex_connectivity(n, edges, kappa)
            if val is not None:
                assert val >= (kappa * n + 1) // 2 - 1  # ceil(kappa*n/2) tolerates int floor
                assert val >= -(-(kappa * n) // 2)
        if C.vertex_connectivity(n, edges) < 2:
            assert C.min_edges_for_vertex_connectivity(n, edges, 2) is None, name
    assert C.min_edges_for_vertex_connectivity(8, C.world_specs8()["complete8"][1], 2) == 8
    assert C.min_edges_for_vertex_connectivity(8, C.world_specs8()["complete8"][1], 3) == 12
    assert C.min_edges_for_vertex_connectivity(6, C.world_specs6()["cycle6"][1], 2) == 6
    assert C.min_edges_for_vertex_connectivity(6, C.world_specs6()["path6"][1], 2) is None
    # constructive complete-graph witnesses attain the degree-sum bound
    cyc8 = [(i, (i + 1) % 8) for i in range(8)]
    wag = cyc8 + [(i, i + 4) for i in range(4)]
    assert C.vertex_connectivity(8, cyc8) == 2 and len(cyc8) == 8
    assert C.vertex_connectivity(8, wag) == 3 and len(wag) == 12
    complete6 = [(i, j) for i in range(6) for j in range(i + 1, 6)]
    assert C.min_edges_for_vertex_connectivity(6, complete6, 2) == 6
    assert C.min_edges_for_vertex_connectivity(6, complete6, 3) == 9
    k33 = C.world_specs6()["K3,3"][1]
    assert C.vertex_connectivity(6, k33) == 3 and len(k33) == 9


def test_kappa1_connectivity_price_is_n_minus_1():
    """k=0 (kappa=1) exact price is n-1 (spanning tree), not ceil(n/2).

    complete8 needs 7 connectivity registers, not ceil(1*8/2)=4; the
    complete_graph_witnesses records address kappa>=2 only (C5/C6/C8 etc)
    and do not contradict n-1 for kappa=1.
    """
    for name in ("complete8", "cycle8"):
        n, edges = C.world_specs8()[name]
        val = C.min_edges_for_vertex_connectivity(n, edges, 1)
        assert val == n - 1 == 7, (name, val)
        assert val != (n + 1) // 2, (name, val)  # not ceil(8/2)=4
    n8, edges8 = C.world_specs8()["complete8"]
    assert C.min_edges_for_vertex_connectivity(n8, edges8, 2) == 8
    assert C.min_edges_for_vertex_connectivity(n8, edges8, 3) == 12
    # K5/K6/K8: complete_graph_witnesses cover kappa=2,3; kappa=1 is n-1
    for n, expected in ((5, 4), (6, 5), (8, 7)):
        complete = [(i, j) for i in range(n) for j in range(i + 1, n)]
        val = C.min_edges_for_vertex_connectivity(n, complete, 1)
        assert val == expected == n - 1, (n, val)
        assert expected != (n + 1) // 2
    with open(os.path.join(HERE, "data", "results.json")) as fh:
        R = json.load(fh)
    witness_kappas = [int(k.split("_kappa_ge_")[1])
                      for k in R["complete_graph_witnesses"]]
    assert len(witness_kappas) == 6 and all(k >= 2 for k in witness_kappas)


def test_endogenous_formation_identity():
    for specs in (C.world_specs6(), C.world_specs5()):
        for name, (n, edges) in specs.items():
            w = C.EndogenousWorld(name, n, edges)
            b = w.bfs_from_initial()
            assert b["min_formation_cost"] == 2 * (n - 1), name
            assert b["n_goal_states_at_min"] == C.spanning_tree_count(n, edges), name
            word = b["witness_word"]
            assert sum(1 for e in word if e.startswith("install:")) == n - 1
            assert sum(1 for e in word if e.startswith("prop:")) == n - 1
            # replay the witness
            st = (1, 0)
            for ev in word:
                st = w.apply(st, ev)
                assert st is not None
            assert w.is_goal(st)


def test_repair_on_canonical_tree_realization_and_loss_boundary():
    """Repair values for the canonical spanning-tree realization (e=n-1).

    This tests the tree special case only; the general same-cost break-repair
    distinction is tested by test_writable_break_counterexample_same_cost.
    """
    INF = 10 ** 9
    for specs in (C.world_specs6(), C.world_specs5()):
        for name, (n, edges) in specs.items():
            w = C.EndogenousWorld(name, n, edges)
            mdst = C.min_diameter_spanning_tree(n, edges)
            goal = w.canonical_goal(mdst["witness"])
            tab = w.repair_cost_table()
            assert tab[goal] == 0
            # single kill: exactly 1 event, any world, any site
            for v in range(n):
                assert tab[w.apply(goal, f"kill:{v}")] == 1, name
            # break a realized tree register: exactly 1 event
            tree_idx = [i for i in range(w.r) if (goal[1] >> i) & 1]
            assert len(tree_idx) == n - 1
            for i in tree_idx:
                assert tab[w.apply(goal, f"break:{i}")] == 1, name
            # break all realized registers: need n-1 reinstalls
            st = goal
            for i in tree_idx:
                st = w.apply(st, f"break:{i}")
            assert tab[st] == n - 1, name
            # kill all: no live enabler, unreachable
            st = goal
            for v in range(n):
                st = w.apply(st, f"kill:{v}")
            assert tab[st] >= INF and not w.is_goal(st), name


def test_layer_separation():
    ws = C.build_direct_relay_worlds()
    D, R = ws["direct"], ws["relay"]
    eq = C.observation_equivalence(D, D.initial, R, R.initial, (0, 2),
                                   ("pulse", "reset1", "toggle"))
    assert eq["equivalent"] is True
    assert eq["relation_size"] == 6
    enr = C.observation_equivalence(D, D.initial, R, R.initial, (0, 1, 2),
                                    ("pulse", "reset1", "toggle"))
    assert enr["equivalent"] is False
    assert enr["witness_word"] == ["pulse"]
    # resource differences across the observer-equivalent pair
    assert len(D.link_registers) == 1 and len(R.link_registers) == 2
    assert C.action_cost(D, "pulse") == 3 and C.action_cost(R, "pulse") == 5
    # executable propagation distance (0-1 BFS over install/propagation events)
    exD = C.oworld_executable_propagation_distance(D, 0, 2)
    exR = C.oworld_executable_propagation_distance(R, 0, 2)
    assert exD["executable_propagation_events"] == 1
    assert exR["executable_propagation_events"] == 2
    assert exD["potential_hop_distance"] == 1 and exR["potential_hop_distance"] == 2
    # same realized path geometry in six supplied worlds with distinct diameters
    struct8 = {}
    for name, (n, edges) in C.world_specs8().items():
        hp = None
        # reuse the study's Hamiltonian-path helper via direct search
        nbrs = C.adjacency(n, edges)
        for start in range(n):
            path = [start]
            used = {start}

            def rec(x):
                if len(path) == n:
                    return True
                for y in nbrs[x]:
                    if y not in used:
                        used.add(y)
                        path.append(y)
                        if rec(y):
                            return True
                        path.pop()
                        used.remove(y)
                return False

            if rec(start):
                hp = tuple(path)
                break
        if hp is not None:
            struct8[name] = (C.diameter(n, edges), C.vertex_connectivity(n, edges))
    assert set(struct8) == {"path8", "cycle8", "grid2x4", "complete8", "cube_Q3", "wagner_M8"}
    assert len({v[0] for v in struct8.values()}) == 5  # supplied diameters 7,4,4,1,3,2


def test_writable_break_counterexample_same_cost():
    """Same construction cost (9 events), same register count (5), repair 0 vs 1."""
    cx = C.writable_break_counterexample_complete5()
    assert cx["world"] == "complete5" and cx["break_edge"] == [3, 4]
    assert cx["same_register_count"] == 5
    assert cx["same_construction_cost_events"] == 9
    assert cx["repair_event_values"] == [0, 1]
    nets = cx["networks"]
    assert set(nets) == {"edge34_on_cycle", "edge34_bridge"}
    # independent replay of the BFS distances and words in core
    n, edges = C.world_specs5()["complete5"]
    w = C.EndogenousWorld("complete5", n, edges)
    for name, rec in nets.items():
        assert rec["register_count"] == 5
        assert rec["min_construction_events_from_one_seed"] == 9
        assert rec["goal_satisfied"] is True
        st = (1, 0)
        word = rec["formation_witness_word"]
        assert len(word) == 9
        for ev in word:
            st = w.apply(st, ev)
            assert st is not None
        assert w.is_goal(st)
    assert nets["edge34_on_cycle"]["edge34_is_bridge"] is False
    assert nets["edge34_bridge"]["edge34_is_bridge"] is True
    assert nets["edge34_on_cycle"]["goal_satisfied_after_break34"] is True
    assert nets["edge34_on_cycle"]["repair_events_after_break34"] == 0
    assert nets["edge34_bridge"]["goal_satisfied_after_break34"] is False
    assert nets["edge34_bridge"]["repair_events_after_break34"] == 1


def test_executable_propagation_distance_and_dead_supplied_link():
    ws = C.build_direct_relay_worlds()
    D, R = ws["direct"], ws["relay"]
    lr = dict(R.link_registers)
    lr[(0, 2)] = 5
    dead = C.OWorld(
        name="relay_plus_dead_supplied", n=6, initial=R.initial + (0,),
        events=dict(R.events), protocols=R.protocols, signal_sites=R.signal_sites,
        potential_links=R.potential_links + ((0, 2),), link_registers=lr,
    )
    exD = C.oworld_executable_propagation_distance(D, 0, 2)
    exR = C.oworld_executable_propagation_distance(R, 0, 2)
    exDead = C.oworld_executable_propagation_distance(dead, 0, 2)
    assert exD["executable_propagation_events"] == 1
    assert exR["executable_propagation_events"] == 2
    assert exDead["executable_propagation_events"] == 2
    assert exD["potential_hop_distance"] == 1
    assert exR["potential_hop_distance"] == 2
    assert exDead["potential_hop_distance"] == 1  # supplied dead link shortens schema hop only
    # replay the executable witness words from one live seed at src=0
    for w, rep in ((D, exD), (R, exR), (dead, exDead)):
        st = tuple(rep["start_state"])
        props = set(rep["propagation_event_names"])
        assert sum(1 for nm in rep["witness_events"] if nm in props) == rep["executable_propagation_events"]
        for nm in rep["witness_events"]:
            st = C.apply_raw_event(w, st, nm)
            assert st is not None
        assert st[2] == 1


def test_observer_propagation_requires_active_registers():
    ws = C.build_direct_relay_worlds()
    D, R = ws["direct"], ws["relay"]
    # direct: d_prop needs link register site 3 active and live enabler site 0
    assert C.apply_raw_event(D, (1, 0, 0, 0), "d_prop") is None
    assert C.apply_raw_event(D, (1, 0, 0, 1), "d_prop") == (1, 0, 1, 1)
    assert C.apply_raw_event(D, (0, 0, 1, 1), "d_prop") is None  # register active, enabler dead
    # relay: r_copy01 needs register site 3 and live site 0; r_copy12 needs site 4 and live site 1
    assert C.apply_raw_event(R, (1, 0, 0, 0, 0), "r_copy01") is None
    assert C.apply_raw_event(R, (1, 0, 0, 1, 0), "r_copy01") == (1, 1, 0, 1, 0)
    assert C.apply_raw_event(R, (0, 1, 0, 1, 0), "r_copy01") is None
    assert C.apply_raw_event(R, (1, 1, 0, 1, 0), "r_copy12") is None
    assert C.apply_raw_event(R, (1, 1, 0, 1, 1), "r_copy12") == (1, 1, 1, 1, 1)
    assert C.apply_raw_event(R, (1, 0, 0, 1, 1), "r_copy12") is None
    # install events require at least one live endpoint
    assert C.apply_raw_event(D, D.initial, "d_install") is None
    assert C.apply_raw_event(D, (1, 0, 0, 0), "d_install") == (1, 0, 0, 1)
    assert C.apply_raw_event(R, R.initial, "r_install_a") is None
    assert C.apply_raw_event(R, (0, 1, 0, 0, 0), "r_install_a") == (0, 1, 0, 1, 0)
    # pulse remains enabled and reaches the same visible outcome sites
    assert C.apply_action(D, D.initial, "pulse") == (1, 0, 1, 1)
    assert C.apply_action(R, R.initial, "pulse") == (1, 1, 1, 1, 1)


def test_direct_relay_reachable_support_and_computed_maintenance():
    ws = C.build_direct_relay_worlds()
    D, R = ws["direct"], ws["relay"]
    Dsum = C.observer_world_summary(D)
    Rsum = C.observer_world_summary(R)
    assert Dsum["all_live_reachable"] is False
    assert Rsum["all_live_reachable"] is True
    assert Dsum["sites_written_by_some_event"] == [0, 2, 3]
    assert Rsum["sites_written_by_some_event"] == [0, 1, 2, 3, 4]
    assert Dsum["max_reachable_live_bits"] == 3
    assert Rsum["max_reachable_live_bits"] == 5
    dmax = tuple(Dsum["max_reachable_live_state_witness"])
    rmax = tuple(Rsum["max_reachable_live_state_witness"])
    assert dmax == (1, 0, 1, 1)
    assert rmax == (1, 1, 1, 1, 1)
    dmax_cycle = C.interleaved_reset_cycle_report(D, dmax)
    rmax_cycle = C.interleaved_reset_cycle_report(R, rmax)
    assert dmax_cycle["exact_interleaved_cycle_writes"] == 3
    assert rmax_cycle["exact_interleaved_cycle_writes"] == 5
    assert set(dmax_cycle["single_reset_repair_costs"].values()) == {1}
    assert set(rmax_cycle["single_reset_repair_costs"].values()) == {1}
    # direct all-live state is unreachable: no all-live maintenance claim exists
    dall_cycle = C.interleaved_reset_cycle_report(D, tuple(Dsum["all_live_state"]))
    assert dall_cycle["target_reachable_from_initial"] is False
    assert dall_cycle["exact_interleaved_cycle_writes"] is None
    assert dall_cycle["single_reset_repair_costs"]["1"] is None
    # relay all-live state is reachable and its computed interleaved cycle is 5
    rall_cycle = C.interleaved_reset_cycle_report(R, tuple(Rsum["all_live_state"]))
    assert rall_cycle["target_reachable_from_initial"] is True
    assert rall_cycle["exact_interleaved_cycle_writes"] == 5


def test_penultimate_direction_p_1_16():
    p = Fraction(1, 16)
    assert C.capacity_k(p) == 15
    d15 = C.expected_drift(15, p)
    d20 = C.expected_drift(20, p)
    assert d15[14] == C.interior_drift_formula(14, p) > 0
    assert d20[19] == C.interior_drift_formula(19, p) < 0
    assert all(d15[k] > 0 for k in range(1, 15))
    assert not all(d20[k] > 0 for k in range(1, 20))
    # more registers (larger M) lower the tolerable decay probability
    assert 15 <= C.capacity_k(p) + 1 < 20


def test_stochastic_chain_exact():
    p = Fraction(1, 10)
    M = 15
    trans = C.chain_transitions(M, p)
    for k in range(1, M + 1):
        pr = sum(pr for k2, pr in trans[k])
        assert pr == 1
    t = C.expected_absorption_times(M, p)
    assert t[0] == 0
    assert all(x > 0 for x in t[1:])
    # exact drift identity: interior vs full-occupancy boundary
    dr = C.expected_drift(M, p)
    for k in range(1, M):
        assert dr[k] == 1 - p * k - p ** k
        assert dr[k] == C.interior_drift_formula(k, p)
    assert dr[M] == 1 - p * M - p ** M - (1 - p) ** M
    assert dr[M] == C.top_drift_formula(M, p)
    # full occupancy is always strictly negative: D(M) <= -p**M < 0
    assert dr[M] < 0 and dr[M] <= -(p ** M)
    # exact difference formula: interior k <= M-2 vs boundary k = M-1
    for k in range(1, M - 1):
        assert dr[k] - dr[k + 1] == p - p ** k * (1 - p)
        assert dr[k] - dr[k + 1] == C.drift_difference_formula(k, M, p)
    assert dr[M - 1] - dr[M] == p - p ** (M - 1) * (1 - p) + (1 - p) ** M
    assert dr[M - 1] - dr[M] == C.drift_difference_formula(M - 1, M, p)
    # both difference forms are strictly positive for 0<p<1
    assert all(dr[k] - dr[k + 1] > 0 for k in range(1, M))
    # full occupancy is never a positive-drift state for any tested (M,p)
    for M2 in (1, 2, 5, 9, 15):
        for p2 in (Fraction(1, 4), Fraction(1, 6), Fraction(1, 10), Fraction(1, 20)):
            d2 = C.expected_drift(M2, p2)
            assert d2[M2] < 0 and d2[M2] <= -(p2 ** M2)
            assert d2[M2] == C.top_drift_formula(M2, p2)
    # k_cap(p) exact: largest k >= 1 with p*k + p**k < 1 (0 if none)
    kcap = C.capacity_k(p)
    assert kcap == 9
    assert C.capacity_k(Fraction(1, 4)) == 3
    assert C.capacity_k(Fraction(1, 6)) == 5
    assert C.capacity_k(Fraction(1, 20)) == 19
    assert C.capacity_k(Fraction(1, 2)) == 0
    # all non-full states positive iff M <= k_cap + 1, i.e.
    # (M-1)*p + p**(M-1) < 1; full state is negative in both boundary cases
    M_star = kcap + 1
    d_star = C.expected_drift(M_star, p)
    assert all(d_star[k] > 0 for k in range(1, M_star))
    assert d_star[M_star] < 0
    d_over = C.expected_drift(M_star + 1, p)
    assert d_over[M_star] <= 0
    assert d_over[M_star + 1] < 0
    # threshold factor: 1/M passes, 1/(M-1) fails by one capacity step;
    # exact (M-1)p + p**(M-1) evaluation matches penultimate drift and k_cap
    for M2 in (15, 16, 20, 36):
        p_lo, p_hi = Fraction(1, M2), Fraction(1, M2 - 1)
        assert C.capacity_k(p_lo) == M2 - 1
        assert C.capacity_k(p_hi) == M2 - 2
        assert (M2 - 1) * p_lo + p_lo ** (M2 - 1) < 1
        assert (M2 - 1) * p_hi + p_hi ** (M2 - 1) > 1
        for p_check in (p_lo, p_hi):
            dr_check = C.expected_drift(M2, p_check)
            assert dr_check[M2 - 1] == C.interior_drift_formula(M2 - 1, p_check)
            assert ((M2 - 1) * p_check + p_check ** (M2 - 1) < 1) == (dr_check[M2 - 1] > 0)
    # lifetimes strictly increasing in M but saturating above capacity
    e15 = C.expected_absorption_times(15, p)[15]
    e19 = C.expected_absorption_times(19, p)[19]
    e21 = C.expected_absorption_times(21, p)[21]
    assert e15 < e19 < e21
    assert float(e21) / float(e19) - 1 < 1e-4  # plateau above capacity


def test_complete5_damaged_constructive_vs_realized_distance():
    """Unique-live-source complete5 damaged P5: realized 4, frozen 4, constructive 2."""
    cd = C.complete5_damaged_constructive_distance()
    assert cd["world"] == "complete5"
    assert cd["unique_live_source"] is True
    assert cd["damaged_state_live_sites"] == [0]
    assert cd["realized_graph_distance_0_to_4"] == 4
    assert cd["graph_distance_from_live_source_set_to_4"] == 4
    assert cd["frozen_register_prop_distance_0_to_4"] == 4
    assert cd["frozen_register_prop_equals_source_specific_graph_distance"] is True
    assert cd["executable_constructive_distance_0_to_4"] == 2
    assert cd["executable_constructive_changes_distance_via_install_shortcut"] is True
    assert cd["executable_constructive_witness_word"] == ["install:3", "prop:3:4"]
    assert cd["frozen_register_witness_word"] == [
        "prop:0:1", "prop:4:2", "prop:7:3", "prop:9:4"]
    assert cd["realized_edges"] == [[0, 1], [1, 2], [2, 3], [3, 4]]
    n, edges = C.world_specs5()["complete5"]
    w = C.EndogenousWorld("complete5", n, edges)
    # reachable from the one-seed initial state via formation + damage
    st = (1, 0)
    for ev in cd["reachable_from_initial_witness"]:
        st = w.apply(st, ev)
        assert st is not None
    live_expected = sum((1 << i) for i, b in enumerate(cd["damaged_state_live_bits"]) if b)
    assert st == (live_expected, cd["damaged_state_register_mask"])
    assert live_expected == 1  # only site 0 live
    assert C.live_source_set(w, st) == [0]
    # constructive witness installs first, then propagates
    assert w.apply(st, "prop:3:4") is None
    assert w.apply(st, "prop:9:4") is None  # live enabler site 3 is dead here
    st2 = w.apply(st, "install:3")
    assert st2 is not None
    st3 = w.apply(st2, "prop:3:4")
    assert st3 is not None and ((st3[0] >> 4) & 1) == 1
    # frozen prop-only witness does NOT need an install, but is long because
    # the live source set is the singleton {0}
    stf = st
    for ev in cd["frozen_register_witness_word"]:
        stf = w.apply(stf, ev)
        assert stf is not None
    assert ((stf[0] >> 4) & 1) == 1


def test_live_source_set_counterexample_on_realized_path():
    """Reachable complete5 path with live sites {0,3}: graph d(0,4)=4 but prop cost 1."""
    ls = C.complete5_live_source_set_counterexample()
    assert ls["world"] == "complete5"
    assert ls["damage_word_from_goal"] == ["break:3", "kill:1", "kill:2", "kill:4"]
    assert ls["damaged_state_live_bits"] == [1, 0, 0, 1, 0]
    assert ls["damaged_state_live_sites"] == [0, 3]
    assert ls["realized_edges"] == [[0, 1], [1, 2], [2, 3], [3, 4]]
    assert ls["realized_graph_distance_0_to_4"] == 4
    assert ls["graph_distance_from_live_source_set_to_4"] == 1
    assert ls["nearest_live_source_for_target_4"] == 3
    assert ls["frozen_register_prop_distance_live_set_to_4"] == 1
    assert ls["frozen_register_witness_word"] == ["prop:9:4"]
    assert ls["executable_constructive_distance_live_set_to_4"] == 1
    assert ls["executable_constructive_witness_word"] == ["prop:9:4"]
    assert ls["frozen_registers_alone_sufficient_for_source_specific_equality"] is False
    n, edges = C.world_specs5()["complete5"]
    w = C.EndogenousWorld("complete5", n, edges)
    # reachable from one seed via the 9-event formation + break:3, kill:1,2,4
    st = (1, 0)
    for ev in ls["reachable_from_initial_witness"]:
        st = w.apply(st, ev)
        assert st is not None
    assert st == ((1 << 0) | (1 << 3), ls["damaged_state_register_mask"])
    assert C.live_source_set(w, st) == [0, 3]
    assert C.live_source_min_graph_distance(w, st, 4) == 1
    # site 4 is dead; prop:9:4 is enabled by live site 3 and already-installed
    # register 9 (edge (3,4)) with registers frozen: one propagation suffices.
    assert ((st[0] >> 4) & 1) == 0
    nxt = w.apply(st, "prop:9:4")
    assert nxt is not None and ((nxt[0] >> 4) & 1) == 1


def test_reset_recovery_exact_vs_predicate_five_site_cycle():
    """Five-site cycle: ten live bits, exact restoration 10, O recovery 9."""
    n, edges = C.world_specs5()["cycle5"]
    w = C.EndogenousWorld("cycle5", n, edges)
    full_edges = C.norm_edges(n, [(i, (i + 1) % n) for i in range(n)])
    tree_edges = C.norm_edges(n, [(0, 1), (1, 2), (2, 3), (3, 4)])
    full_target = (w.full_live, w.reg_mask(full_edges))
    tree_target = (w.full_live, w.reg_mask(tree_edges))
    full = C.reset_recovery_report(w, full_target)
    tree = C.reset_recovery_report(w, tree_target)
    # full five-site cycle (e=5): exact restoration n+e=10; predicate recovery 9
    assert full["n_initially_live_bits"] == 10
    assert full["target_register_count"] == 5
    assert full["exact_restoration_lower_bound"] == 10
    assert full["predicate_recovery_lower_bound"] == 9
    assert full["exact_restoration_writes"] == 10
    assert full["predicate_recovery_writes"] == 9
    assert full["exact_restoration_matches_lower_bound"] is True
    assert full["predicate_recovery_matches_lower_bound"] is True
    # spanning tree (e=n-1): the two coincide at 2n-1=9
    assert tree["n_initially_live_bits"] == 9
    assert tree["exact_restoration_lower_bound"] == 9
    assert tree["predicate_recovery_lower_bound"] == 9
    assert tree["exact_restoration_writes"] == 9
    assert tree["predicate_recovery_writes"] == 9

    def replay(target, actions):
        st = target
        for act in actions:
            if act.startswith("reset:signal:"):
                i = int(act.split(":")[2])
                assert (st[0] >> i) & 1
                st = (st[0] & ~(1 << i), st[1])
                assert st[0] != 0  # maintain a live signal enabler
            elif act.startswith("reset:register:"):
                i = int(act.split(":")[2])
                assert (st[1] >> i) & 1
                st = (st[0], st[1] & ~(1 << i))
            else:
                nxt = w.apply(st, act)
                assert nxt is not None
                st = nxt
        return st

    expected_resets = ({f"reset:signal:{i}" for i in range(n)}
                       | {f"reset:register:{i}" for i in range(w.r)})
    for kind, goal in (("exact_restoration", lambda s: s == full_target),
                       ("predicate_recovery", w.is_goal)):
        acts = full[f"{kind}_witness_actions"]
        st_end = replay(full_target, acts)
        assert goal(st_end)
        assert sum(1 for a in acts if not a.startswith("reset:")) == full[f"{kind}_writes"]
        assert {a for a in acts if a.startswith("reset:")} == expected_resets
        if kind == "predicate_recovery":
            # O holds at the end but the five-register cycle state is not restored
            assert st_end != full_target
            assert bin(st_end[1]).count("1") == 4  # one spanning-tree register short


def test_results_and_verification_consistency():
    rpath = os.path.join(HERE, "data", "results.json")
    vpath = os.path.join(HERE, "data", "verification.json")
    with open(rpath) as fh:
        R = json.load(fh)
    with open(vpath) as fh:
        V = json.load(fh)
    assert V["ok"] is True
    assert V["n_errors"] == 0
    assert V["n_caught"] == V["n_tamper"]
    h = R["headline"]
    assert "geometry_idle_writable_damage" not in h
    assert h["formation_identity"]["n6_min_formation"] == {
        "K3,3": 10, "cycle6": 10, "grid2x3": 10, "path6": 10, "star6": 10}
    wdb = h["writable_damage_boundary"]
    assert wdb["kill_costs_geometry_invariant"]["n6_single_kill_costs"] == {
        k: [1] for k in wdb["kill_costs_geometry_invariant"]["n6_single_kill_costs"]}
    assert wdb["complete5_same_cost_break_counterexample"]["repair_event_values"] == [0, 1]
    assert h["diameter_register_frontier_brief"]["wagner_M8"]["min_registers_diameter_le_2"] == 12
    assert h["diameter_register_frontier_brief"]["grid2x4"]["min_registers_diameter_le_2"] is None
    # Moore scope: wagner_M8 is degree 3 with diameter 2; the supplied diameter>2
    # bounded-degree worlds cannot realize diameter 2 at any budget.
    assert R["structural8"]["wagner_M8"]["max_degree"] == 3
    assert R["structural8"]["wagner_M8"]["diameter"] == 2
    assert R["structural8"]["wagner_M8"]["min_registers_for_diameter_le_2"] == 12
    for nm in ("path8", "cycle8", "grid2x4", "cube_Q3"):
        assert R["structural8"][nm]["max_degree"] <= 3
        assert R["structural8"][nm]["min_registers_for_diameter_le_2"] is None
    assert h["fault_tolerance_registers"]["complete8"]["min_edges_kappa_ge_3"] == 12
    assert h["layer_separation_brief"]["direct_vs_relay_equivalent"] is True
    assert h["layer_separation_brief"]["direct_vs_relay_relation_size"] == 6
    assert h["layer_separation_brief"]["direct_executable_propagation_distance_0_to_2"] == 1
    assert h["layer_separation_brief"]["relay_executable_propagation_distance_0_to_2"] == 2
    assert h["layer_separation_brief"]["direct_potential_hop_distance_0_to_2"] == 1
    assert h["layer_separation_brief"]["relay_potential_hop_distance_0_to_2"] == 2
    assert h["layer_separation_brief"]["dead_supplied_potential_hop_distance_0_to_2"] == 1
    assert h["layer_separation_brief"]["dead_supplied_executable_propagation_distance_0_to_2"] == 2
    dvr = R["layer_separation"]["direct_vs_relay"]
    assert dvr["direct"]["all_live_reachable"] is False
    assert dvr["relay"]["all_live_reachable"] is True
    assert dvr["direct"]["maintenance_writes_per_cycle_all_live"] is None
    assert dvr["relay"]["maintenance_writes_per_cycle_all_live"] == 5
    assert dvr["direct"]["maintenance_writes_per_cycle_max_reachable_live_support"] == 3
    assert dvr["relay"]["maintenance_writes_per_cycle_max_reachable_live_support"] == 5
    assert dvr["direct"]["max_reachable_live_bits"] == 3
    assert dvr["relay"]["max_reachable_live_bits"] == 5
    assert dvr["direct"]["executable_propagation_distance_0_to_2"] == 1
    assert dvr["relay"]["executable_propagation_distance_0_to_2"] == 2
    dead = R["layer_separation"]["supplied_dead_link_unobservable"]
    assert dead["relay_potential_hop_distance_0_to_2"] == 2
    assert dead["dead_supplied_potential_hop_distance_0_to_2"] == 1
    assert dead["relay_executable_propagation_distance_0_to_2"] == 2
    assert dead["dead_supplied_executable_propagation_distance_0_to_2"] == 2
    cx = R["writable_damage_break_counterexample"]
    assert cx["same_construction_cost_events"] == 9
    assert cx["repair_event_values"] == [0, 1]
    assert cx["networks"]["edge34_on_cycle"]["repair_events_after_break34"] == 0
    assert cx["networks"]["edge34_bridge"]["repair_events_after_break34"] == 1
    ex = R["stochastic"]["penultimate_direction_example_p_1_16"]
    assert ex["k_cap"] == 15
    assert ex["M_15_tree_e7"]["penultimate_drift_positive"] is True
    assert ex["M_20_wagner_e12"]["penultimate_drift_positive"] is False
    assert ex["more_registers_lowers_tolerable_p"] is True
    # stored n=8 threshold formulas must use p**(M-1), including M=36 -> p**35
    th = R["stochastic"]["interior_positive_thresholds_n8"]
    for label, M in (("tree_e7", 15), ("kappa2_e8", 16),
                     ("diam2_wagner_e12", 20), ("complete_diam1_e28", 36)):
        assert th[label]["M"] == M
        assert th[label]["exact_condition_all_nonfull_positive"] == (
            f"({M - 1})*p + p**{M - 1} < 1")
    assert R["headline"]["maintenance_identity"]["n8_minimum_writes_per_cycle"] == 15
    mi = R["headline"]["maintenance_identity"]
    assert mi["cycle5_initially_live_bits"] == 10
    assert mi["cycle5_exact_restoration_writes"] == 10
    assert mi["cycle5_predicate_recovery_writes"] == 9
    assert mi["cycle5_exact_restoration_lower_bound"] == 10
    assert mi["cycle5_predicate_recovery_lower_bound"] == 9
    cd = R["constructive_distance_vs_realized_distance"]
    assert cd["realized_graph_distance_0_to_4"] == 4
    assert cd["frozen_register_prop_distance_0_to_4"] == 4
    assert cd["executable_constructive_distance_0_to_4"] == 2
    assert cd["executable_constructive_witness_word"] == ["install:3", "prop:3:4"]
    assert cd["unique_live_source"] is True
    assert cd["frozen_register_prop_equals_source_specific_graph_distance"] is True
    assert cd["executable_constructive_changes_distance_via_install_shortcut"] is True
    assert "min_{u in L(s)} d_H(u,v)" in cd["effective_distance_definition"]
    ls = cd["live_source_set_counterexample"]
    assert ls["damaged_state_live_sites"] == [0, 3]
    assert ls["realized_graph_distance_0_to_4"] == 4
    assert ls["graph_distance_from_live_source_set_to_4"] == 1
    assert ls["frozen_register_prop_distance_live_set_to_4"] == 1
    assert ls["executable_constructive_distance_live_set_to_4"] == 1
    assert ls["executable_constructive_witness_word"] == ["prop:9:4"]
    assert ls["frozen_registers_alone_sufficient_for_source_specific_equality"] is False
    rc = R["reset_recovery_costs"]["cycle5_full_cycle_realization"]
    assert rc["n_initially_live_bits"] == 10
    assert rc["exact_restoration_writes"] == 10
    assert rc["predicate_recovery_writes"] == 9
    rc_tree = R["reset_recovery_costs"]["cycle5_spanning_tree_realization"]
    assert rc_tree["exact_restoration_writes"] == 9
    assert rc_tree["predicate_recovery_writes"] == 9
    cdb = R["headline"]["constructive_distance_brief"]
    assert cdb["realized_graph_distance_0_to_4"] == 4
    assert cdb["frozen_register_prop_distance_0_to_4"] == 4
    assert cdb["executable_constructive_distance_0_to_4"] == 2
    assert cdb["executable_constructive_witness_word"] == ["install:3", "prop:3:4"]
    assert cdb["unique_live_source"] is True
    assert cdb["frozen_register_prop_equals_source_specific_graph_distance"] is True
    assert cdb["executable_constructive_changes_distance_via_install_shortcut"] is True
    lcb = cdb["live_source_set_counterexample"]
    assert lcb["live_sites"] == [0, 3]
    assert lcb["realized_graph_distance_0_to_4"] == 4
    assert lcb["frozen_register_prop_distance_live_set_to_4"] == 1
    assert lcb["executable_constructive_distance_live_set_to_4"] == 1
    assert lcb["executable_constructive_witness_word"] == ["prop:9:4"]
    assert lcb["frozen_registers_alone_sufficient_for_source_specific_equality"] is False
    assert "min_{u in L(s)}" in cdb["scope"]
