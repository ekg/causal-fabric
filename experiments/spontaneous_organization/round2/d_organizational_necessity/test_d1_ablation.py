"""Exact contract tests for D1 operational ablation experiments.

Run:
    python3 -m pytest -q -p no:cacheprovider \
        experiments/spontaneous_organization/round2/d_organizational_necessity/test_d1_ablation.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import d1_world as W  # noqa: E402

RESULTS_PATH = HERE / "data" / "d1_results.json"


def load_results():
    assert RESULTS_PATH.exists(), "run d1_ablation.py first"
    return json.loads(RESULTS_PATH.read_text())


@pytest.fixture(scope="module")
def env():
    space = W.StateSpace()
    closed = [s for s in space.states if W.closed_collective(s)]
    cc = [s for s in space.states if W.cycle_core(s)]
    d_closed_any = space.reverse_bfs(closed, "constructive")
    d_cc_any = space.reverse_bfs(cc, "constructive")
    closed_by_mask = {
        mk: [s for s in closed if W.active_mask(s) == mk]
        for mk in range(1 << W.N)
    }
    d_closed_mask = {
        mk: space.reverse_bfs(closed_by_mask[mk], "constructive")
        for mk in range(1 << W.N)
    }
    idx = space.index

    def damage(s):
        return [t for _, t in space.damage_successors(s)]

    def sm_same(s):
        if not W.closed_collective(s):
            return False
        mk = W.active_mask(s)
        return all(d_closed_mask[mk][idx[t]] is not None for t in damage(s))

    sm = {s for s in space.states if sm_same(s)}
    return {
        "space": space,
        "idx": idx,
        "closed": closed,
        "cc": cc,
        "d_closed_any": d_closed_any,
        "d_cc_any": d_cc_any,
        "d_closed_mask": d_closed_mask,
        "sm": sm,
        "sm_same": sm_same,
    }


def make_witnesses():
    return {
        "pair": W.make_state([0, 1], {(0, 1): 2}),
        "path3": W.make_state([0, 1, 2], {(0, 1): 2, (1, 2): 2}),
        "cycle3": W.make_state([0, 1, 2], {(0, 1): 2, (1, 2): 2, (0, 2): 2}),
        "tree4": W.make_state([0, 1, 2, 3], {(0, 1): 2, (1, 2): 2, (2, 3): 2}),
        "cycle4": W.make_state([0, 1, 2, 3], {(0, 1): 2, (1, 2): 2, (2, 3): 2, (0, 3): 2}),
    }


def test_world_counts_and_rootless_reachability(env):
    space = env["space"]
    assert len(space.states) == 11664
    assert len(space.pairs) == 6
    assert len(space.actions) == 38
    assert len(env["closed"]) == 716
    assert len(env["cc"]) == 336
    assert len(env["sm"]) == 466
    zero = (0,) * (W.N + space.m)
    assert all(space.apply(zero, a) is None for a in space.constructive)
    reach = space.reachable_from(zero, space.actions)
    assert len(reach) == 11664


def test_equivariance_and_predicate_invariance(env):
    space = env["space"]
    gens = W.adjacent_transposition_generators(W.N)
    checks = 0
    mism = 0
    action_set = set(space.actions)
    for perm in gens:
        amap = {a: W.relabel_action(a, perm) for a in space.actions}
        assert set(amap.values()) == action_set
        for s in space.states:
            rs = W.relabel_state(s, perm)
            for a in space.actions:
                checks += 1
                t = space.apply(s, a)
                rt = space.apply(rs, amap[a])
                if (t is None) != (rt is None):
                    mism += 1
                elif t is not None and W.relabel_state(t, perm) != rt:
                    mism += 1
    assert checks == 1329696 and mism == 0
    for perm in W.all_permutations(W.N):
        for s in space.states:
            rs = W.relabel_state(s, perm)
            assert W.closed_collective(s) == W.closed_collective(rs)
            assert W.cycle_core(s) == W.cycle_core(rs)
            assert W.collective(s) == W.collective(rs)


def test_witness_states_are_closed_self_maintaining(env):
    witnesses = make_witnesses()
    for name, s in witnesses.items():
        assert s in env["space"].index
        assert W.closed_collective(s)
        assert env["sm_same"](s)
    assert W.cycle_core(witnesses["cycle3"])
    assert W.cycle_core(witnesses["cycle4"])
    assert not W.cycle_core(witnesses["path3"])
    assert not W.cycle_core(witnesses["tree4"])


def test_active_necessity_and_predicate_ladder_exact(env):
    space, idx = env["space"], env["idx"]
    w = make_witnesses()
    # Saturated tree bridge removal: no closed goal constructively.
    t = W.ablate_edge(w["tree4"], (0, 1))
    assert env["d_closed_any"][idx[t]] is None
    assert env["d_closed_mask"][W.active_mask(w["tree4"])][idx[t]] is None
    assert space.reverse_bfs([w["tree4"]], "constructive")[idx[t]] is None
    assert not [a for a in space.constructive if space.apply(t, a) is not None]
    # Saturated cycle redundant edge: closed stays, cycle core unreachable.
    t = W.ablate_edge(w["cycle4"], (0, 1))
    assert W.closed_collective(t)
    assert env["sm_same"](t)
    assert env["d_cc_any"][idx[t]] is None
    assert space.reverse_bfs([w["cycle4"]], "constructive")[idx[t]] is None
    # Size-3 cycle: closed stays; cycle core recovered at size 4 in 3 events.
    t = W.ablate_edge(w["cycle3"], (0, 1))
    assert W.closed_collective(t)
    assert env["sm_same"](t)
    assert env["d_cc_any"][idx[t]] == 3
    # Size-3 path bridge: same-support impossible; extension rescues in 3.
    t = W.ablate_edge(w["path3"], (0, 1))
    assert env["d_closed_mask"][W.active_mask(w["path3"])][idx[t]] is None
    assert env["d_closed_any"][idx[t]] == 3
    # Minimal pair edge removal: current support impossible; extension in 3.
    t = W.ablate_edge(w["pair"], (0, 1))
    assert env["d_closed_mask"][W.active_mask(w["pair"])][idx[t]] is None
    assert env["d_closed_any"][idx[t]] == 3
    assert env["d_cc_any"][idx[t]] == 6
    # Exact minimal renew is 1.
    t = W.decrement_edge(w["tree4"], (0, 1))
    assert W.closed_collective(t)
    assert not env["sm_same"](t)
    assert space.reverse_bfs([w["tree4"]], "constructive")[idx[t]] == 1


def test_total_loss_and_single_node_repair(env):
    space, idx = env["space"], env["idx"]
    w = make_witnesses()
    t = W.ablate_node(w["pair"], 0)
    assert space.reverse_bfs([w["pair"]], "constructive")[idx[t]] == 1
    dead = W.ablate_active_support(w["pair"])
    assert not [a for a in space.constructive if space.apply(dead, a) is not None]
    assert env["d_closed_any"][idx[dead]] is None
    # All single-node ablations from closed same-support self-maintaining states
    # restore the exact state in one constructive event.
    count = 0
    for s in env["sm"]:
        for i in W.active_nodes(s):
            count += 1
            u = W.ablate_node(s, i)
            assert any(space.apply(u, a) == s for a in space.constructive)
    assert count == 1808


def test_extension_boundary_exact(env):
    space, idx = env["space"], env["idx"]
    # Recompute extension distances for every mask with a vacancy.
    closed = env["closed"]
    sm = env["sm"]
    ext_closed = {}
    ext_sm = {}
    for mk in range(1 << W.N):
        A = set(W.mask_to_nodes(mk))
        if not A or len(A) == W.N:
            continue
        goals = [g for g in closed if A < set(W.active_nodes(g))]
        goals_sm = [
            g for g in closed if A < set(W.active_nodes(g)) and g in sm
        ]
        ext_closed[mk] = space.reverse_bfs(goals, "constructive")
        ext_sm[mk] = space.reverse_bfs(goals_sm, "constructive")
    vac = [s for s in sm if len(W.active_nodes(s)) < W.N]
    assert len(vac) == 50
    for s in vac:
        mk = W.active_mask(s)
        assert ext_closed[mk][idx[s]] == 2
        assert ext_sm[mk][idx[s]] == 3


def test_minimal_organization_and_association_counts(env):
    space = env["space"]
    sm = env["sm"]
    size2 = [s for s in sm if len(W.active_nodes(s)) == 2]
    assert len(size2) == 6
    for s in size2:
        edges = [
            (space.pairs[k], s[W.N + k])
            for k in range(space.m)
            if s[W.N + k] > 0
        ]
        assert len(edges) == 1 and edges[0][1] == 2
    # Association table counts recomputed.
    def cycle(s):
        A = list(W.active_nodes(s))
        if len(A) < 3:
            return False
        parent = {a: a for a in A}

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for a, b in W.interior_edges(s):
            ra, rb = find(a), find(b)
            if ra == rb:
                return True
            parent[ra] = rb
        return False

    closed = env["closed"]
    assert sum(1 for s in closed if cycle(s) and s in sm) == 432
    assert sum(1 for s in closed if cycle(s) and s not in sm) == 96
    assert sum(1 for s in closed if not cycle(s) and s in sm) == 34
    assert sum(1 for s in closed if not cycle(s) and s not in sm) == 154
    all_renewed = lambda s: all(
        s[W.N + k] == W.L
        for k in range(space.m)
        if s[W.N + k] > 0
    )
    assert sum(1 for s in closed if all_renewed(s) and s in sm) == 60
    assert sum(1 for s in closed if all_renewed(s) and s not in sm) == 0


def test_saved_results_exact_aggregates_and_predicate_ladder():
    res = load_results()
    counts = res["self_maintenance_counts"]
    assert counts["closed_collective_states"] == 716
    assert counts["self_maintaining_same_support"] == 466
    assert counts["self_maintaining_any_goal"] == 508
    assert counts["all_actions_closed_states_self_maintaining_same_support"] == 716
    edge = res["aggregate_ablations"]["active_interior_pathway_removal"]
    assert edge["total_ablations"] == 2094
    assert edge["bridge_saturated_all_closed_unreachable"] == 144
    assert edge["bridge_vacancy_original_support_unreachable_any_closed_reachable"] == 30
    assert edge["nonbridge_immediate_closed"] == 1920
    assert edge["nonbridge_sm_same_support_preserved"] == 1080
    assert edge["nonbridge_sm_same_support_lost"] == 840
    dec = res["aggregate_ablations"]["pathway_lifetime_decrement_2_to_1"]
    assert dec["total_ablations"] == 1134
    assert dec["bridge_saturated_sm_lost"] == 144
    assert dec["nonbridge_sm_preserved"] == 960
    assert res["extension_boundary"]["single_site_ablations_considered_on_vacancy_states"] == 348
    assert res[
        "extension_boundary"
    ]["single_site_ablations_preserving_maintenance_but_destroying_extension"] == 0
    # Predicate ladder snapshot for the two key ablations.
    lad = res["ablation_witnesses"]["cycle3_remove_edge01_redundant"]["ladder"]
    assert lad["closed_immediate"] is True
    assert lad["cycle_core_any_dist"] == 3
    assert lad["cycle_core_same_size_dist"] is None
    assert lad["exact_intact_restore_dist"] is None
    lad = res["ablation_witnesses"]["cycle4_remove_edge01_redundant"]["ladder"]
    assert lad["closed_immediate"] is True
    assert lad["cycle_core_any_dist"] is None
    lad = res["ablation_witnesses"]["tree4_remove_edge01_bridge"]["ladder"]
    assert lad["closed_any_dist"] is None
    assert lad["all_actions_closed_any_dist"] == 1
    # Symmetry snapshot.
    sym = res["world"]["symmetry"]
    assert sym["state_action_checks"] == 1329696
    assert sym["transition_mismatches"] == 0
    assert sym["predicate_mismatches"] == 0
    assert sym["single_nucleation_one_orbit_under_S4"] is True
