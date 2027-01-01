"""Contract tests for B3 four-layer geometry separation."""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from b3_core import (  # noqa: E402
    Event,
    World,
    action_cost,
    apply_raw_event,
    active_links,
    effective_geometry,
    graph_distances,
    influence_witness,
    minimal_influence_sets,
    observation_equivalence,
    observation_trace,
    permute_state,
    relabel_world,
    supplied_links,
    word_cost,
)
from b3_worlds import (  # noqa: E402
    W1_STATES,
    W2_STATES,
    W3_STATES,
    W4_ENRICHED_READ_SITES,
    W4_OBSERVER_ACTIONS,
    W4_READ_SITES,
    W5_FULL_READ_SITES,
    W5_OBSERVER_ACTIONS,
    W5_STATE,
    build_all,
    frozen_actions,
)


def replay(world: World, state, J, target, left, right, word) -> bool:
    s_l = list(state)
    s_r = list(state)
    for k, v in left.items():
        s_l[k] = v
    for k, v in right.items():
        s_r[k] = v
    cur_l, cur_r = tuple(s_l), tuple(s_r)
    for label in word:
        cur_l = apply_raw_event(world, cur_l, label)
        cur_r = apply_raw_event(world, cur_r, label)
        if cur_l is None or cur_r is None:
            return False
    return cur_l[target] != cur_r[target]


def test_world_event_locality_and_validation():
    ws = build_all()
    w1 = ws["W1_register_shortcut"]
    # every event reads/writes declared sites and writes at most one site
    for name, ev in w1.events.items():
        assert ev.name == name
        assert 0 <= ev.write < w1.n
        assert all(0 <= r < w1.n for r in ev.reads)
        if ev.reads:
            assert max(ev.reads) < w1.n
    # an enabled event changes at most the declared write site
    st = w1.initial
    for name in w1.events:
        nxt = apply_raw_event(w1, st, name)
        if nxt is not None:
            changed = [i for i in range(w1.n) if nxt[i] != st[i]]
            assert changed in ([], [w1.events[name].write])
    # invalid world construction fails
    try:
        World("bad", 2, (0, 0), {"e": Event("e", (0,), 2, lambda rv, old: 1)})
    except ValueError:
        pass
    else:
        raise AssertionError("out-of-range write site should raise ValueError")


def test_supplied_geometry_state_independent_and_dead_link():
    ws = build_all()
    w1 = ws["W1_register_shortcut"]
    sup = supplied_links(w1)
    assert sup == ((0, 1), (0, 2), (1, 2))
    for st in W1_STATES.values():
        assert supplied_links(w1) == sup
    dead, nolink = ws["dead"], ws["nolink"]
    assert supplied_links(dead) == ((0, 1),)
    assert supplied_links(nolink) == ()
    assert active_links(dead, W5_STATE) == active_links(nolink, W5_STATE) == ()


def test_realized_active_geometry_varies_by_state():
    ws = build_all()
    w1 = ws["W1_register_shortcut"]
    assert active_links(w1, W1_STATES["s_empty"]) == ()
    assert active_links(w1, W1_STATES["s_chain"]) == ((0, 1), (1, 2))
    assert active_links(w1, W1_STATES["s_shortcut"]) == ((0, 1), (0, 2), (1, 2))
    assert active_links(w1, W1_STATES["s_asym"]) == ((0, 1), (0, 2))
    # W2 open and blocked have identical realized active geometry
    w2 = ws["W2_gated_link"]
    assert active_links(w2, W2_STATES["s_open"]) == active_links(w2, W2_STATES["s_blocked"]) == ((0, 1),)
    assert active_links(w2, W2_STATES["s_inactive"]) == ()


def test_effective_can_part_ties_from_realized_geometry():
    ws = build_all()
    w2 = ws["W2_gated_link"]
    open_w = influence_witness(w2, W2_STATES["s_open"], (0,), 1)
    blocked_w = influence_witness(w2, W2_STATES["s_blocked"], (0,), 1)
    inactive_w = influence_witness(w2, W2_STATES["s_inactive"], (0,), 1)
    dead_w = influence_witness(w2, W2_STATES["s_dead"], (0,), 1)
    assert open_w.influence and open_w.min_hops == 1 and open_w.witness_hops == ("prop",)
    assert not blocked_w.influence  # same active link as s_open, gate consumed
    assert inactive_w.influence and inactive_w.min_hops == 2  # active empty yet installable
    assert inactive_w.witness_hops == ("link_on", "prop")
    assert not dead_w.influence
    # frozen schedule removes the link-installation influence
    frz = frozen_actions(w2)
    assert not influence_witness(w2, W2_STATES["s_inactive"], (0,), 1, actions=frz).influence
    # gate = 0 blocks the active link in frozen schedules too
    assert not influence_witness(w2, W2_STATES["s_blocked"], (0,), 1, actions=frz).influence
    # active-hop vs supplied-hop separation at s_chain
    w1 = ws["W1_register_shortcut"]
    st = W1_STATES["s_chain"]
    assert graph_distances(w1.signal_sites, supplied_links(w1))[0][2] == 1
    assert graph_distances(w1.signal_sites, active_links(w1, st))[0][2] == 2
    assert influence_witness(w1, st, (0,), 2, actions=frozen_actions(w1)).min_hops == 2


def test_effective_geometry_is_hypergraph_not_only_pairwise_graph():
    ws = build_all()
    w3 = ws["W3_joint_mechanism"]
    st = W3_STATES["s_and"]
    ef = effective_geometry(w3, st)
    assert active_links(w3, st) == ((0, 2), (1, 2))
    assert ef["pairwise_links"] == []
    assert ef["joint_only_targets"] == [2]
    hyper = ef["minimal_influence_sets"]["2"]
    assert [h["J"] for h in hyper] == [[0, 1]]
    assert hyper[0]["min_hops"] == 1 and hyper[0]["min_cost"] == 1
    assert hyper[0]["witness_hops"] == ["merge"]
    # both singleton interventions fail independently
    assert not influence_witness(w3, st, (0,), 2).influence
    assert not influence_witness(w3, st, (1,), 2).influence
    # joint intervention with assignments (0,0) vs (1,1) replays
    w = minimal_influence_sets(w3, st, 2)[0]
    assert w.J == (0, 1)
    assert replay(w3, st, w.J, 2, {0: 0, 1: 0}, {0: 1, 1: 1}, ["merge"])


def test_cost_and_hop_effective_measures_can_disagree():
    ws = build_all()
    w1 = ws["W1_register_shortcut"]
    st = W1_STATES["s_shortcut"]
    assert active_links(w1, st) == ((0, 1), (0, 2), (1, 2))
    ef = effective_geometry(w1, st)
    assert ef["distance_hops"][0][2] == 1
    assert ef["distance_cost"][0][2] == 2
    assert ef["witness_hops"]["0->2"] == ["prop02"]
    assert ef["witness_cost"]["0->2"] == ["prop01", "prop12"]
    assert word_cost(w1, ef["witness_hops"]["0->2"]) == 3
    assert word_cost(w1, ef["witness_cost"]["0->2"]) == 2


def test_schedule_protocol_changes_effective_geometry():
    ws = build_all()
    w1 = ws["W1_register_shortcut"]
    st = W1_STATES["s_asym"]
    frz = frozen_actions(w1)
    ef_u = effective_geometry(w1, st)
    ef_f = effective_geometry(w1, st, actions=frz)
    assert active_links(w1, st) == ((0, 1), (0, 2))
    assert ef_u["pairwise_links"] == [[0, 1], [0, 2], [1, 2]]
    assert ef_f["pairwise_links"] == [[0, 1], [0, 2]]
    assert ef_u["distance_hops"][1][2] == 2
    assert ef_f["distance_hops"][1][2] is None
    assert ef_u["witness_hops"]["1->2"] == ["link12_on", "prop12"]
    # empty state: unrestricted can install links, frozen cannot propagate
    st_empty = W1_STATES["s_empty"]
    assert effective_geometry(w1, st_empty)["pairwise_links"] == [[0, 1], [0, 2], [1, 2]]
    assert effective_geometry(w1, st_empty, actions=frz)["pairwise_links"] == []


def test_direct_vs_relay_observer_equivalence_and_effective_difference():
    ws = build_all()
    d, r = ws["direct"], ws["relay"]
    eq = observation_equivalence(d, d.initial, r, r.initial, W4_READ_SITES, W4_OBSERVER_ACTIONS)
    assert eq.equivalent and eq.scope == "all_words" and eq.relation_size == 4
    assert supplied_links(d) == ((0, 2),)
    assert supplied_links(r) == ((0, 1), (1, 2))
    dw = influence_witness(d, d.initial, (0,), 2)
    rw = influence_witness(r, r.initial, (0,), 2)
    assert dw.min_hops == 1 and dw.witness_hops == ("d_prop",)
    assert rw.min_hops == 2 and rw.witness_hops == ("r_copy01", "r_copy12")
    assert action_cost(d, "pulse") == 2 and action_cost(r, "pulse") == 3
    assert action_cost(d, "toggle") == action_cost(r, "toggle") == 1
    # reading the hidden helper separates at the first action
    eq_enriched = observation_equivalence(d, d.initial, r, r.initial, W4_ENRICHED_READ_SITES, W4_OBSERVER_ACTIONS)
    assert not eq_enriched.equivalent
    assert eq_enriched.minimal_depth == 1
    assert eq_enriched.witness_word == ("pulse",)
    assert eq_enriched.left_trace == (("obs", (0, 0, 0)), ("obs", (1, 0, 1)))
    assert eq_enriched.right_trace == (("obs", (0, 0, 0)), ("obs", (1, 1, 1)))


def test_dead_supplied_link_is_operationally_unrecoverable():
    ws = build_all()
    dead, nolink = ws["dead"], ws["nolink"]
    for reads in (W5_FULL_READ_SITES, (0, 1)):
        eq = observation_equivalence(dead, W5_STATE, nolink, W5_STATE, reads, W5_OBSERVER_ACTIONS)
        assert eq.equivalent and eq.scope == "all_words"
    assert supplied_links(dead) != supplied_links(nolink)
    assert effective_geometry(dead, W5_STATE)["pairwise_links"] == []
    assert effective_geometry(nolink, W5_STATE)["pairwise_links"] == []
    # the observer can distinguish neither supplied nor active nor effective here
    features = {
        "supplied": lambda w: supplied_links(w),
        "active": lambda w: active_links(w, W5_STATE),
        "effective": lambda w: tuple(tuple(p) for p in effective_geometry(w, W5_STATE)["pairwise_links"]),
    }
    assert features["supplied"](dead) != features["supplied"](nolink)
    assert features["active"](dead) == features["active"](nolink)
    assert features["effective"](dead) == features["effective"](nolink)


def test_observer_alphabet_and_depth_boundaries():
    ws = build_all()
    w2 = ws["W2_gated_link"]
    s_open, s_block = W2_STATES["s_open"], W2_STATES["s_blocked"]
    s_inact, s_dead = W2_STATES["s_inactive"], W2_STATES["s_dead"]
    reads = (1,)
    acts_r = ("pulse0", "clear0", "prop", "consume")
    acts_p = ("pulse0", "clear0", "prop", "consume", "link_on")
    acts_all = ("pulse0", "clear0", "prop", "consume", "link_on", "link_off")
    eq_r = observation_equivalence(w2, s_inact, w2, s_block, reads, acts_r)
    assert eq_r.equivalent and eq_r.relation_size == 4
    assert not observation_equivalence(w2, s_inact, w2, s_block, reads, acts_p).equivalent
    eq_d1 = observation_equivalence(w2, s_inact, w2, s_block, reads, acts_p, max_depth=1)
    eq_d2 = observation_equivalence(w2, s_inact, w2, s_block, reads, acts_p, max_depth=2)
    assert eq_d1.equivalent and not eq_d2.equivalent
    assert eq_d2.minimal_depth == 2 and eq_d2.witness_word == ("link_on", "prop")
    eq_ob = observation_equivalence(w2, s_open, w2, s_block, reads, acts_all)
    assert not eq_ob.equivalent and eq_ob.minimal_depth == 1 and eq_ob.witness_word == ("prop",)
    assert observation_trace(w2, s_open, ("prop",), reads) == (("obs", (0,)), ("obs", (0,)))
    assert observation_trace(w2, s_block, ("prop",), reads) == (("obs", (0,)), ("disabled", "prop"))
    # effective distances behind the observer boundary
    assert influence_witness(w2, s_inact, (0,), 1).min_hops == 2
    assert not influence_witness(w2, s_block, (0,), 1).influence
    assert influence_witness(w2, s_dead, (0,), 1).min_hops is None
    # reading the topology register separates active-different/effective-equal states
    eq_reg = observation_equivalence(w2, s_block, w2, s_dead, (2,), ())
    assert not eq_reg.equivalent and eq_reg.minimal_depth == 0
    assert effective_geometry(w2, s_block)["pairwise_links"] == []
    assert effective_geometry(w2, s_dead)["pairwise_links"] == []


def test_representation_relabeling_invariance():
    ws = build_all()
    w1 = ws["W1_register_shortcut"]
    perm = (1, 0, 2, 4, 3, 5)
    w1r = relabel_world(w1, perm)
    assert set(supplied_links(w1r)) == {(perm[u], perm[v]) for u, v in supplied_links(w1)}
    for st in W1_STATES.values():
        st_r = permute_state(st, perm)
        assert set(active_links(w1r, st_r)) == {(perm[u], perm[v]) for u, v in active_links(w1, st)}
        ef = effective_geometry(w1, st)
        efr = effective_geometry(w1r, st_r)
        for u in w1.signal_sites:
            for v in w1.signal_sites:
                assert ef["distance_hops"][u][v] == efr["distance_hops"][perm[u]][perm[v]]
                assert ef["distance_cost"][u][v] == efr["distance_cost"][perm[u]][perm[v]]
