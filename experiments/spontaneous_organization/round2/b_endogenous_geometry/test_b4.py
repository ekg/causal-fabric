"""Contract tests for the B4 rootless geometry-maintenance prototype."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import b4_core as core  # noqa: E402


@pytest.fixture(scope="module")
def topologies():
    return core.TOPOGRAPHIES


@pytest.fixture(scope="module")
def caches(topologies):
    return {name: core.ArchitectureCache(t) for name, t in topologies.items()}


def test_topology_declarations_and_no_root():
    expected = {
        "ring6": 6,
        "grid2x3": 7,
        "star6": 5,
        "complete6": 15,
    }
    for name, topo in core.TOPOGRAPHIES.items():
        inv = core.topology_invariants(topo)
        assert inv["n"] == 6
        assert inv["potential_edge_count"] == expected[name]
        assert inv["potential_edge_count"] == len(topo.edges)
        # all-zero initial state is fixed by every automorphism
        for p in core.automorphisms(topo):
            assert core.permute_state(topo.zero_state(), topo, p) == topo.zero_state()
        # no event or predicate names a root/index; schema is uniform
        assert all(a[0] in core.KINDS for a in core.enabled_actions(topo.zero_state(), topo))
    # star center and leaves are distinct topology orbits, not a rule privilege
    star_inv = core.topology_invariants(core.TOPOGRAPHIES["star6"])
    assert star_inv["vertex_orbits"] == [[0], [1, 2, 3, 4, 5]]
    ring_inv = core.topology_invariants(core.TOPOGRAPHIES["ring6"])
    assert ring_inv["vertex_orbits"] == [[0, 1, 2, 3, 4, 5]]


def test_event_locality_one_site_write():
    for topo in core.TOPOGRAPHIES.values():
        states = [topo.zero_state()]
        states += [core.state_with_architecture(topo, [i], {}) for i in range(topo.n)]
        # form and conduct states
        u, v = topo.edges[0]
        states.append(core.state_with_architecture(topo, [u], {0: 1}))
        states.append(core.state_with_architecture(topo, [u, v], {0: 1}))
        checked = 0
        for s in states:
            for a in core.enabled_actions(s, topo):
                ns = core.apply_action(s, a, topo)
                assert ns is not None
                changed = [j for j in range(topo.state_len) if ns[j] != s[j]]
                # only the declared write site can change
                assert all(j == core.action_write_site(a, topo) for j in changed)
                pushed = core.state_with_architecture(topo, list(core.active_sites(s, topo)), {})
                assert pushed[0] in (0, 1)
                checked += 1
        assert checked > 0


def test_automorphism_equivariance_and_predicate_invariance():
    for topo in core.TOPOGRAPHIES.values():
        auts = core.automorphisms(topo)
        assert len(auts) > 0
        # structural closure for every action and automorphism
        all_actions = set()
        for i in range(topo.n):
            all_actions.add(("seed", i))
            all_actions.add(("decay_node", i))
        for k, (u, v) in enumerate(topo.edges):
            all_actions.add(("form", k))
            all_actions.add(("renew", k))
            all_actions.add(("decay_edge", k))
            all_actions.add(("conduct", k, u))
            all_actions.add(("conduct", k, v))
        for p in auts:
            for a in all_actions:
                assert core.map_action(a, topo, p) in all_actions
        # sampled transition and predicate invariance
        u, v = topo.edges[0]
        samples = [
            topo.zero_state(),
            core.state_with_architecture(topo, [0], {}),
            core.state_with_architecture(topo, [u], {0: 1}),
            core.state_with_architecture(topo, [u, v], {0: 2}),
            core.state_with_architecture(topo, list(range(topo.n)), {0: 1}),
        ]
        res = core.equivariance_checks(topo, samples, auts)
        assert res["schema_closure_checks"] == len(auts) * len(all_actions)
        assert res["transition_equivariance_checks"] > 0
        assert core.predicate_invariance_check(topo, samples, auts) > 0


def test_n4_constructive_bfs_formula_exact():
    expected_states = {"ring4": 161, "star4": 71, "complete4": 1489}
    for name, topo in core.CALIBRATION_TOPOGRAPHIES.items():
        cal = core.bfs_constructive_calibration(topo)
        assert cal["reachable_constructive_states"] == expected_states[name]
        assert cal["min_closed_collective_events"] == 3
        assert cal["min_renewed_collective_events"] == 4
        assert cal["min_full_support_closed_events"] == 7
        assert cal["min_full_support_renewed_events"] == 10
        assert cal["formula_mismatch_count"] == 0
        assert cal["formula_clean_state_checks"] > 0
        assert cal["min_full_potential_closed_events"] == cal["n"] + cal["edge_count"]
        assert cal["min_full_potential_renewed_events"] == cal["n"] + 2 * cal["edge_count"]


def test_build_witnesses_and_exact_accounting(topologies):
    for name, topo in topologies.items():
        # every seed orbit can build a renewed spanning tree at exact cost 16
        for orbit in core.vertex_orbits(topo):
            seed = orbit[0]
            actions, info = core.build_architecture_history(
                topo, tuple(range(len(topo.edges))), seed=seed, renew=True
            )
            # full potential uses all E edges; cost 16 + 2*(E- (n-1))? specifically n+2E
            assert info["full_events"] == topo.n + 2 * len(topo.edges)
            rep = core.replay_history(topo, actions)
            assert core.closed_collective(rep["final"], topo)
            assert core.renewed_collective(rep["final"], topo)
            assert rep["events"] == rep["total_accounted"]
            counts = rep["counts"]
            assert counts["seed"] == 1
            assert counts["conduct"] == topo.n - 1
            assert counts["form"] == len(topo.edges)
            assert counts["renew"] == len(topo.edges)
            assert all(c >= 0 for c in counts.values())
            assert counts["decay_edge"] == counts["decay_node"] == 0


def test_spanning_tree_build_cost_16_all_topologies(topologies):
    for name, topo in topologies.items():
        # BFS spanning tree has n-1 edges; build cost n + 2(n-1) = 16.
        adj = {i: [] for i in range(topo.n)}
        for k, (u, v) in enumerate(topo.edges):
            adj[u].append((v, k))
            adj[v].append((u, k))
        seen = {0}
        tree = []
        q = [0]
        while q:
            u = q.pop(0)
            for v, k in sorted(adj[u]):
                if v not in seen:
                    seen.add(v)
                    tree.append(k)
                    q.append(v)
        actions, info = core.build_architecture_history(topo, tuple(sorted(tree)), seed=0, renew=True)
        assert info["full_events"] == 16
        assert info["growth_events"] == 11
        rep = core.replay_history(topo, actions)
        assert core.closed_collective(rep["final"], topo)
        assert core.renewed_collective(rep["final"], topo)


def test_matched_budget_architecture_comparison(caches):
    # Exact key values from exhaustive architecture enumeration.
    b16 = {name: caches[name].report(16, "renewed") for name in caches}
    assert b16["ring6"]["min_diameter"] == 5
    assert b16["grid2x3"]["min_diameter"] == 3
    assert b16["star6"]["min_diameter"] == 2
    assert b16["complete6"]["min_diameter"] == 2
    assert all(r["bridge_free_architecture_count"] == 0 for r in b16.values())
    assert b16["ring6"]["architecture_count"] == 6  # spanning paths only
    assert b16["star6"]["architecture_count"] == 1   # unique star tree

    b20 = {name: caches[name].report(20, "renewed") for name in caches}
    assert b20["ring6"]["max_edges"] == 6
    assert b20["ring6"]["bridge_free_architecture_count"] == 1  # full cycle
    assert b20["grid2x3"]["max_edges"] == 7
    assert b20["grid2x3"]["bridge_free_architecture_count"] == 2
    assert b20["star6"]["bridge_free_architecture_count"] == 0
    assert b20["star6"]["diameter_le_2_count"] == 1
    both = [
        r for r in caches["complete6"].architectures_at_budget(20, "renewed")
        if r["diameter"] <= 2 and r["bridge_count"] == 0
    ]
    assert len(both) == 180
    # full potential renewed costs and inclusion at B=20
    assert b20["ring6"]["full_potential_architecture_included"] is True
    assert b20["grid2x3"]["full_potential_architecture_included"] is True
    assert b20["star6"]["full_potential_architecture_included"] is True
    assert b20["complete6"]["full_potential_architecture_included"] is False


def test_propagation_is_altered_by_active_pathways(topologies):
    for name, topo in topologies.items():
        pt = core.propagation_toggle_witness(topo)
        assert pt["conduct_enabled_with_pathway"] is True
        assert pt["conduct_enabled_without_pathway"] is False
        assert pt["propagation_distance_with_pathway"] == 1
        assert pt["propagation_distance_without_pathway"] is None
        assert pt["conduct_enabled_after_decay"] is False
        assert pt["propagation_distance_after_decay"] is None
        assert pt["pair_lifetime1_can_renew"] is True
        assert pt["renewed_pair_after_one_decay_closed"] is True
        assert pt["unrenewed_pair_after_one_decay_closed"] is False
        assert pt["all_edges_toggle_verified"] is True


def test_prevented_controls(topologies):
    for name, topo in topologies.items():
        pc = core.prevented_controls(topo, budget=20)
        assert pc["no_seed_enabled_action_count_from_all_zero"] == 0
        assert pc["no_seed_closed_states"] == 0
        assert pc["no_pathway_closed_states"] == 0
        assert pc["no_pathway_renewed_states"] == 0
        assert pc["no_pathway_max_active_sites"] == 1
        assert pc["no_pathway_reachable_states_within_budget"] == topo.n + 1
        assert pc["no_pathway_reachable_state_count_matches_n_plus_one"] is True


def test_removed_pathway_and_repair_accounting(topologies):
    for name, topo in topologies.items():
        rc = core.removal_and_renewal_controls(topo, budget=20)
        assert rc["edge_cases"] == rc["decrement_repairable_by_one_renew_cases"]
        assert rc["removal_constructive_exact_restore_cases"] == 0
        assert rc["removal_all_actions_exact_cost4_witness_cases"] == rc["edge_cases"]
        assert rc["removal_all_actions_cost"] == 4
        assert rc["bridge_cases"] + rc["nonbridge_cases"] == rc["edge_cases"]
        assert rc["bridge_removal_closed_false_cases"] == rc["bridge_cases"]
        assert rc["nonbridge_removal_closed_true_cases"] == rc["nonbridge_cases"]
        pw = rc["pair_witness"]
        assert pw["build_events"] == 4
        assert pw["intact_closed"] and pw["intact_renewed"]
        assert pw["intact_propagation_distance"] == 1
        assert pw["removed_closed"] is False
        assert pw["removed_propagation_distance"] is None
        assert pw["removed_constructive_edge_write_actions"] == 0
        assert pw["removed_all_actions_repair_events"] == 4
        assert pw["removed_all_actions_restores_exact"] is True


def test_full_potential_witness_costs(topologies):
    expected = {"ring6": 18, "grid2x3": 20, "star6": 16, "complete6": 36}
    for name, topo in topologies.items():
        actions, info = core.full_potential_history(topo)
        assert info["full_events"] == expected[name]
        rep = core.replay_history(topo, actions)
        assert rep["final"] == core.state_with_architecture(
            topo, list(range(topo.n)), {k: 2 for k in range(len(topo.edges))}
        )
        assert core.closed_collective(rep["final"], topo)
        assert core.renewed_collective(rep["final"], topo)


def test_verify_json_consistency_if_present():
    results = HERE / "b4_results.json"
    if not results.exists():
        pytest.skip("b4_results.json not generated")
    import json

    data = json.loads(results.read_text())
    assert data["study"].startswith("Round 2 B4")
    assert data["matched_budget_comparison"]["16"]["ring6"]["min_diameter"] == 5
    assert data["matched_budget_comparison"]["20"]["complete6"][
        "diameter_le2_and_bridge_free_count"
    ] == 180
    assert data["calibration_n4_constructive_bfs"]["complete4"][
        "formula_mismatch_count"
    ] == 0
