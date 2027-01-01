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
        # first-distinction-only: seeds only at initial empty-history phase;
        # ongoing phase at all-zero enables nothing
        assert core.enabled_actions(topo.zero_state(), topo) == []
        initial = core.enabled_actions(
            topo.zero_state(), topo, first_distinction_available=True
        )
        assert sorted(a[1] for a in initial) == list(range(topo.n))
        assert all(a[0] == "seed" for a in initial)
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
        for idx, s in enumerate(states):
            phase = (
                core.INITIAL_HISTORY_PHASE
                if idx == 0
                else core.POST_FIRST_EVENT_PHASE
            )
            first_phase = phase.first_distinction_available
            for a in core.enabled_actions(
                s, topo, first_distinction_available=first_phase
            ):
                ns = core.apply_action(
                    s, a, topo, first_distinction_available=first_phase
                )
                assert ns is not None
                changed = [j for j in range(topo.state_len) if ns[j] != s[j]]
                # only the declared write site can change
                assert all(j == core.action_write_site(a, topo) for j in changed)
                pushed = core.state_with_architecture(topo, list(core.active_sites(s, topo)), {})
                assert pushed[0] in (0, 1)
                checked += 1
        assert checked > 0


def test_first_distinction_only_no_reseeding_after_extinction(topologies):
    for name, topo in topologies.items():
        zero = topo.zero_state()
        e = topo.edge_of(0, 1)
        assert topo.edges[e] == (0, 1)
        # Seeds are permitted for any site only in the initial empty-history phase.
        initial = core.enabled_actions(
            zero, topo, first_distinction_available=True
        )
        assert initial == [("seed", i) for i in range(topo.n)]
        for i in range(topo.n):
            assert core.apply_action(
                zero, ("seed", i), topo, first_distinction_available=True
            ) is not None
            assert core.apply_action(zero, ("seed", i), topo) is None
        # first_distinction_available on a non-initial state is rejected
        after_seed = core.replay_history(topo, [("seed", 0)])["final"]
        with pytest.raises(ValueError):
            core.enabled_actions(after_seed, topo, first_distinction_available=True)

        # Auditor-reproduced word is rejected at seed_1 on every topology.
        forbidden = [
            ("seed", 0),
            ("form", e),
            ("decay_node", 0),
            ("seed", 1),
            ("conduct", e, 0),
            ("renew", e),
        ]
        with pytest.raises(ValueError, match="seed_1.*step 3"):
            core.replay_history(topo, forbidden)

        # Prefix: all sites inactive but one positive pathway lifetime.
        prefix = [("seed", 0), ("form", e), ("decay_node", 0)]
        prefix_state = core.replay_history(topo, prefix)["final"]
        assert core.active_sites(prefix_state, topo) == ()
        assert prefix_state[topo.n + e] == 1
        prefix_enabled = core.enabled_actions(prefix_state, topo)
        assert all(a[0] != "seed" for a in prefix_enabled)
        assert ("seed", 1) not in prefix_enabled
        assert core.apply_action(prefix_state, ("seed", 1), topo) is None
        assert prefix_enabled == [("decay_edge", e)]

        # Full extinction back to physical all-zero: no action and no reseed.
        full_ext_state = core.replay_history(
            topo, prefix + [("decay_edge", e)]
        )["final"]
        assert full_ext_state == zero
        assert core.enabled_actions(full_ext_state, topo) == []
        assert core.apply_action(full_ext_state, ("seed", 1), topo) is None
        with pytest.raises(ValueError, match="seed_1.*step 4"):
            core.replay_history(
                topo, prefix + [("decay_edge", e), ("seed", 1)]
            )

        # Resuming replay from an extinct all-zero state must NOT restore
        # first-distinction permission: a supplied state is a continuation in
        # post_first_event phase even when its tuple equals all-zero.
        with pytest.raises(
            ValueError,
            match="seed_1.*step 0.*history_phase=post_first_event",
        ):
            core.replay_history(topo, [("seed", 1)], state=full_ext_state)
        with pytest.raises(
            ValueError,
            match="seed_1.*step 0.*history_phase=post_first_event",
        ):
            core.replay_history(topo, [("seed", 1)], state=zero)
        fresh_empty = core.replay_history(topo, [])
        assert fresh_empty["history_phase_at_start"] == "initial_empty_history"
        assert fresh_empty["history_phase_at_end"] == "initial_empty_history"
        assert fresh_empty["first_distinction_available_at_end"] is True
        resumed_empty = core.replay_history(topo, [], state=full_ext_state)
        assert resumed_empty["final"] == zero
        assert resumed_empty["history_phase_at_start"] == "post_first_event"
        assert resumed_empty["history_phase_at_end"] == "post_first_event"
        assert resumed_empty["first_distinction_available_at_end"] is False
        # A supplied state cannot be labeled as the initial empty-history phase.
        with pytest.raises(ValueError, match="cannot restore"):
            core.replay_history(
                topo, [], state=zero, phase=core.INITIAL_HISTORY_PHASE
            )
        with pytest.raises(ValueError, match="seed_1.*step 0"):
            core.replay_history(
                topo,
                [("seed", 1)],
                state=zero,
                phase=core.POST_FIRST_EVENT_PHASE,
            )

        # Physical all-zero reached by seed-decay without any pathway also
        # cannot reseed: the empty-history phase was consumed by seed_0.
        seed_decay = [("seed", 0), ("decay_node", 0)]
        physical_zero = core.replay_history(topo, seed_decay)["final"]
        assert physical_zero == zero
        assert core.enabled_actions(zero, topo) == []
        with pytest.raises(ValueError, match="seed_1.*step 2"):
            core.replay_history(topo, seed_decay + [("seed", 1)])
        with pytest.raises(
            ValueError,
            match="seed_1.*step 0.*history_phase=post_first_event",
        ):
            core.replay_history(topo, [("seed", 1)], state=physical_zero)

        # Once a site is active, further seeds are disabled as well.
        single = core.replay_history(topo, [("seed", 0)])["final"]
        assert all(
            a[0] != "seed" for a in core.enabled_actions(single, topo)
        )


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
        res = core.equivariance_checks(
            topo,
            samples,
            auts,
            sample_phases=[core.INITIAL_HISTORY_PHASE]
            + [core.POST_FIRST_EVENT_PHASE for _ in samples[1:]],
        )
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
        assert "CONSTRUCTIVE" in cal["alphabet_scope"]
        assert cal["full_event_alphabet"] == list(core.KINDS)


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
            # full-support state has zero enabled conduct events
            assert core.enabled_conduct_actions(rep["final"], topo) == []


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
    assert all(
        r["diameter_metric_layer"]
        == "realized_active_pathway_graph_hop_metric_not_executable_cost"
        for r in b16.values()
    )
    assert all(r["full_support_enabled_conduct_event_count"] == 0 for r in b16.values())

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
        on = pt["accessibility_with_pathway"]
        off = pt["accessibility_without_pathway"]
        assert on["enabled_conduct_event_count_at_state"] == 1
        assert on["minimum_conduct_events"] == 1
        assert on["witness_actions"] == [pt["conduct_action"]]
        assert on["requires_conduct_event"] is True
        assert on["active_pathway_graph_hop_distance"] == 1
        assert on["potential_graph_hop_distance"] == 1
        assert off["enabled_conduct_event_count_at_state"] == 0
        assert off["minimum_conduct_events"] is None
        assert off["active_pathway_graph_hop_distance"] is None
        assert off["potential_graph_hop_distance"] == 1
        assert pt["conduct_enabled_after_decay"] is False
        decay = pt["accessibility_after_decay"]
        assert decay["enabled_conduct_event_count_at_state"] == 0
        assert decay["minimum_conduct_events"] is None
        assert decay["active_pathway_graph_hop_distance"] is None
        # Both-active pair states have ZERO enabled conduct events; the graph
        # hop of 1 is abstract, not an executable propagation cost.
        assert pt["pair_lifetime1_can_renew"] is True
        assert pt["renewed_pair_after_one_decay_closed"] is True
        assert pt["unrenewed_pair_after_one_decay_closed"] is False
        for acc in (
            pt["pair_lifetime1_accessibility"],
            pt["pair_renewed_lifetime2_accessibility"],
            pt["renewed_pair_after_one_decay_accessibility"],
        ):
            assert acc["enabled_conduct_event_count_at_state"] == 0
            assert acc["minimum_conduct_events"] == 0
            assert acc["requires_conduct_event"] is False
            assert acc["witness_actions"] == []
            assert acc["active_pathway_graph_hop_distance"] == 1
            assert acc["potential_graph_hop_distance"] == 1
        # After the pathway is gone, both endpoints active but no active
        # pathway: zero enabled conducts and no operational access.
        lost = pt["unrenewed_pair_after_one_decay_accessibility"]
        assert lost["enabled_conduct_event_count_at_state"] == 0
        assert lost["minimum_conduct_events"] is None
        assert lost["active_pathway_graph_hop_distance"] is None
        assert lost["potential_graph_hop_distance"] == 1
        # Explicit executable continuation: deactivate target then conduct.
        intact_deact = pt["pair_lifetime1_after_target_deactivated_accessibility"]
        assert intact_deact["enabled_conduct_event_count_at_state"] == 1
        assert intact_deact["minimum_conduct_events"] == 1
        assert intact_deact["witness_actions"] == [pt["conduct_action"]]
        renewed_deact = pt["pair_renewed_after_target_deactivated_accessibility"]
        assert renewed_deact["enabled_conduct_event_count_at_state"] == 1
        assert renewed_deact["minimum_conduct_events"] == 1
        assert renewed_deact["witness_actions"] == [pt["conduct_action"]]
        unrenewed_deact = pt["unrenewed_after_target_deactivated_accessibility"]
        assert unrenewed_deact["enabled_conduct_event_count_at_state"] == 0
        assert unrenewed_deact["minimum_conduct_events"] is None
        assert pt["all_edges_toggle_verified"] is True


def test_operational_accessibility_uses_active_closure(topologies):
    # u active, middle inactive, target active, with two active pathways:
    # one executable conduct into the middle brings the already-active target
    # into the causal closure at cost 1 (not abstract graph distance 2).
    for name, topo in topologies.items():
        # find a length-2 potential path u-w-v with distinct endpoints
        u = w = v = None
        adj = {i: [] for i in range(topo.n)}
        for k, (a, b) in enumerate(topo.edges):
            adj[a].append((b, k))
            adj[b].append((a, k))
        for a in range(topo.n):
            for b, k1 in adj[a]:
                for c, k2 in adj[b]:
                    if c != a:
                        u, w, v, e1, e2 = a, b, c, k1, k2
                        break
                if u is not None:
                    break
            if u is not None:
                break
        assert u is not None
        state = core.state_with_architecture(topo, [u, v], {e1: 1, e2: 1})
        acc = core.operational_accessibility(state, topo, u, v)
        # Two conducts are enabled in the state (u->w and v->w); the source-u
        # execution uses the u->w branch, activating w once and bringing the
        # already-active target v into u's causal closure at cost 1.
        assert acc["enabled_conduct_event_count_at_state"] == 2
        assert acc["minimum_conduct_events"] == 1
        assert acc["witness_actions"] == [
            core.action_name(("conduct", e1, w), topo)
        ]
        assert acc["active_pathway_graph_hop_distance"] == 2
        assert acc["potential_graph_hop_distance"] in (1, 2)


def test_prevented_controls_full_alphabet(topologies):
    for name, topo in topologies.items():
        pc = core.prevented_controls(topo, budget=20)
        assert pc["event_alphabet"] == list(core.KINDS)
        fz = pc["full_alphabet_at_zero"]
        assert fz["enabled_action_count"] == topo.n
        assert fz["enabled_counts_by_kind"] == {"seed": topo.n}
        assert fz["enabled_seed_count"] == topo.n
        assert fz["enabled_non_seed_count"] == 0
        assert fz["enabled_kinds_with_positive_count"] == ["seed"]
        sa = pc["single_active_full_alphabet"]
        deg = []
        for i in range(topo.n):
            deg.append(sum(1 for a, b in topo.edges if a == i or b == i))
        assert sa["form_enabled_count_by_site"] == deg
        assert sa["decay_node_enabled_count_by_site"] == [1] * topo.n
        assert sa["conduct_enabled_count_by_site"] == [0] * topo.n
        assert sa["formation_is_enabled_under_full_alphabet"] is True
        assert sa["enabled_kinds_with_positive_count"] == ["decay_node", "form"]
        ns = pc["no_seed_history_class"]
        assert ns["withheld_kinds"] == ["seed"]
        assert ns["reachable_states_within_budget"] == 1
        assert ns["reachable_history_phase_nodes_within_budget"] == 1
        assert ns["extinct_all_zero_after_first_distinction_reachable"] is False
        assert ns["closed_states"] == 0 and ns["renewed_states"] == 0
        assert ns["max_active_sites"] == 0
        assert ns["withheld_kinds_were_enabled_under_full_alphabet"] is True
        assert ns["full_alphabet_withheld_kinds_enabled_action_count_observed"] == topo.n
        nf = pc["no_formation_history_class"]
        assert nf["withheld_kinds"] == ["form", "renew"]
        assert nf["reachable_states_within_budget"] == topo.n + 1
        assert nf["reachable_history_phase_nodes_within_budget"] == topo.n + 2
        assert nf["extinct_all_zero_after_first_distinction_reachable"] is True
        assert nf["closed_states"] == 0 and nf["renewed_states"] == 0
        assert nf["max_active_sites"] == 1
        assert nf["withheld_kinds_were_enabled_under_full_alphabet"] is True
        assert nf["full_alphabet_states_with_withheld_kinds_enabled"] == topo.n
        assert (
            nf["full_alphabet_withheld_kinds_enabled_action_count_observed"]
            == 2 * len(topo.edges)
        )
        pr = pc["first_distinction_only_probe"]
        assert pr["forbidden_word"] == [
            "seed_0",
            "form_01",
            "decay_node_0",
            "seed_1",
            "conduct_1_to_0",
            "renew_01",
        ]
        # action-name roundtrip and direct replayed-word rejection
        for nm in pr["forbidden_word"]:
            assert core.action_name(core.parse_action_name(nm, topo), topo) == nm
        parsed_word = [
            core.parse_action_name(nm, topo) for nm in pr["forbidden_word"]
        ]
        with pytest.raises(ValueError, match="seed_1.*step 3"):
            core.replay_history(topo, parsed_word)
        assert pr["seed_1_enabled_at_initial_all_zero"] is True
        assert pr["seed_1_enabled_after_seed_form_decay"] is False
        assert pr["forbidden_word_replay_accepted"] is False
        assert pr["forbidden_word_first_disabled_step_index"] == 3
        assert pr["forbidden_word_first_disabled_action"] == "seed_1"
        assert pr["full_alphabet_enabled_actions_after_seed_form_decay"] == [
            "decay_edge_01"
        ]
        assert pr["full_extinction_state"] == list(topo.zero_state())
        assert (
            pr["full_alphabet_enabled_actions_after_full_extinction"] == []
        )
        assert pr["seed_1_enabled_after_full_extinction"] is False
        assert pr["physical_all_zero_after_seed_decay_is_absorbing"] is True
        assert (
            pr[
                "full_alphabet_enabled_actions_at_physical_all_zero_after_first_distinction"
            ]
            == []
        )
        assert (
            pr["seed_1_enabled_at_physical_all_zero_after_first_distinction"]
            is False
        )
        rp = pr["resume_from_supplied_all_zero_probe"]
        assert (
            rp["fresh_empty_history_replay_phase_at_start"]
            == "initial_empty_history"
        )
        assert (
            rp["fresh_empty_history_replay_phase_at_end"]
            == "initial_empty_history"
        )
        assert (
            rp["fresh_empty_history_replay_first_distinction_available_at_end"]
            is True
        )
        assert (
            rp["resumed_extinct_all_zero_empty_history_phase_at_start"]
            == "post_first_event"
        )
        assert (
            rp["resumed_extinct_all_zero_empty_history_phase_at_end"]
            == "post_first_event"
        )
        assert (
            rp[
                "resumed_extinct_all_zero_empty_history_first_distinction_available_at_end"
            ]
            is False
        )
        assert (
            rp["resumed_physical_all_zero_after_seed_decay_phase_at_end"]
            == "post_first_event"
        )
        assert rp["resume_from_extinct_all_zero_seed_1_accepted"] is False
        assert (
            rp["resume_from_physical_all_zero_after_seed_decay_seed_1_accepted"]
            is False
        )
        assert (
            rp["resume_from_directly_supplied_zero_state_seed_1_accepted"]
            is False
        )
        assert (
            rp["explicit_initial_phase_with_supplied_state_rejected"] is True
        )
        assert rp["supplied_state_cannot_restore_initial_phase"] is True
        for rlabel in (
            "extinct_all_zero",
            "physical_all_zero_after_seed_decay",
            "supplied_zero_state",
        ):
            ratt = rp["resume_attempts"][rlabel]
            assert ratt["accepted"] is False
            assert "seed_1" in ratt["error"]
            assert "post_first_event" in ratt["error"]
            assert "first_distinction_available=False" in ratt["error"]
        ipw = pc["intact_full_alphabet_pair_witness"]
        assert ipw["events"] == 4
        assert ipw["final_closed_collective"] is True
        assert ipw["final_renewed_collective"] is True
        assert ipw["final_enabled_conduct_event_count"] == 0


def test_removed_pathway_and_repair_accounting(topologies):
    for name, topo in topologies.items():
        rc = core.removal_and_renewal_controls(topo, budget=20)
        assert rc["event_alphabet"] == list(core.KINDS)
        assert rc["removal_all_actions_alphabet"] == list(core.KINDS)
        assert rc["full_support_enabled_conduct_event_count"] == 0
        assert (
            rc["full_support_architectures_checked_for_zero_conduct"]
            == rc["renewed_architectures_considered"]
        )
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
        # Corrected intact-pair metric: both endpoints active => zero enabled
        # conduct events; min conduct count 0 (already in causal closure),
        # while abstract active-graph hop is 1.
        assert pw["intact_enabled_conduct_event_count"] == 0
        assert pw["intact_operational_min_conduct_events"] == 0
        assert pw["intact_operational_witness_actions"] == []
        assert pw["intact_requires_conduct_event"] is False
        assert pw["intact_active_pathway_graph_hop_distance"] == 1
        assert pw["intact_potential_graph_hop_distance"] == 1
        assert pw["removed_closed"] is False
        assert pw["removed_enabled_conduct_event_count"] == 0
        assert pw["removed_operational_min_conduct_events"] is None
        assert pw["removed_active_pathway_graph_hop_distance"] is None
        assert pw["removed_potential_graph_hop_distance"] == 1
        assert pw["removed_constructive_edge_write_actions"] == 0
        # Executable propagation continuation (same full alphabet):
        deact_intact = pw["intact_after_target_deactivation"]
        assert deact_intact["enabled_conduct_event_count"] == 1
        assert deact_intact["operational_min_conduct_events"] == 1
        assert deact_intact["witness_actions"] == [
            core.action_name(("conduct", 0, 1), topo)
        ]
        deact_removed = pw["removed_after_target_deactivation"]
        assert deact_removed["enabled_conduct_event_count"] == 0
        assert deact_removed["operational_min_conduct_events"] is None
        assert deact_removed["witness_actions"] == []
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


def test_independent_verifier_replay_no_permission_restore(topologies):
    import b4_verify

    for name, topo in topologies.items():
        zero = topo.zero_state()
        # Verifier: fresh empty replay is initial phase; supplied zero is post.
        s0, _, sp0, ep0 = b4_verify.replay_full([], topo.n, topo.edges)
        assert s0 == zero
        assert sp0 == "initial_empty_history"
        assert ep0 == "initial_empty_history"
        s1, _, sp1, ep1 = b4_verify.replay_full(
            [], topo.n, topo.edges, start=zero
        )
        assert s1 == zero
        assert sp1 == "post_first_event"
        assert ep1 == "post_first_event"
        # Resuming from a supplied extinct all-zero state cannot seed.
        seeded, _ = b4_verify.replay(
            ["seed_1"], topo.n, topo.edges, start=zero
        )
        assert seeded is None
        with pytest.raises(ValueError, match="cannot restore"):
            b4_verify.replay_full(
                [],
                topo.n,
                topo.edges,
                start=zero,
                phase="initial_empty_history",
            )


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
    assert data["model"]["event_alphabet"] == list(core.KINDS)
    assert "first_distinction_rule" in data["model"]
    assert "no global reseeding after extinction" in data["model"][
        "first_distinction_rule"
    ]
    assert "explicit history phase" in data["model"]["first_distinction_rule"]
    assert "history_phase_tracking" in data["model"]
    for rep in data["topology_reports"].values():
        pr = rep["prevented_controls"]["first_distinction_only_probe"]
        assert pr["forbidden_word_replay_accepted"] is False
        assert pr["forbidden_word_first_disabled_action"] == "seed_1"
        rp = pr["resume_from_supplied_all_zero_probe"]
        assert rp["resume_from_extinct_all_zero_seed_1_accepted"] is False
        assert (
            rp["resumed_extinct_all_zero_empty_history_phase_at_start"]
            == "post_first_event"
        )
    verification = HERE / "b4_verification.json"
    if verification.exists():
        import hashlib

        vdata = json.loads(verification.read_text())
        assert vdata["ok"] is True
        assert vdata["errors"] == []
        assert vdata["results_sha256"] == hashlib.sha256(results.read_bytes()).hexdigest()
