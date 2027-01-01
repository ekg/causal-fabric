"""Run the B3 four-layer geometry separation study and write exact results.

Outputs data/results.json containing:
* formal layer definitions and protocol conventions;
* supplied/realized/effective layer measurements for all suite worlds/states;
* exact observer-equivalence protocols, traces, minimal distinguishing words;
* counterexamples where the four layers diverge;
* schedule-alphabet and process-measure sensitivity checks;
* representation-relabeling invariance checks.

All computations are exact finite state-space BFS/Dijkstra over integer costs;
there are no floating point quantities and no global clock or metric.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from b3_core import (
    World,
    action_cost,
    active_links,
    effective_geometry,
    equivalence_classes,
    graph_distances,
    influence_witness,
    matrix_to_lists,
    minimal_influence_sets,
    observation_equivalence,
    observation_trace,
    permute_state,
    relabel_world,
    supplied_links,
)
from b3_worlds import (
    W1_STATES,
    W2_STATES,
    W3_STATES,
    W4_ENRICHED_READ_SITES,
    W4_OBSERVER_ACTIONS,
    W4_READ_SITES,
    W5_FULL_READ_SITES,
    W5_OBSERVER_ACTIONS,
    W5_SIGNAL_READ_SITES,
    W5_STATE,
    build_all,
    frozen_actions,
)

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"


def jsonable(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {str(k): jsonable(obj[k]) for k in sorted(obj.keys(), key=lambda x: str(x))}
    if isinstance(obj, (list, tuple)):
        return [jsonable(x) for x in obj]
    if isinstance(obj, set):
        return [jsonable(x) for x in sorted(obj, key=str)]
    return obj


def finite_offdiag_pairs(matrix: Dict[int, Dict[int, Optional[int]]], sites: Sequence[int]) -> List[List[int]]:
    out = []
    for u in sites:
        for v in sites:
            if u != v and matrix[u][v] is not None:
                out.append([u, v])
    return out


def effective_summary(world: World, state, actions: Optional[Sequence[str]] = None) -> Dict[str, Any]:
    return effective_geometry(world, state, actions=actions)


def state_layer_report(world: World, state, frozen: Optional[Sequence[str]] = None) -> Dict[str, Any]:
    sites = list(world.signal_sites)
    sup = supplied_links(world)
    act = active_links(world, state)
    sup_dist = graph_distances(sites, sup)
    act_dist = graph_distances(sites, act)
    report = {
        "state": list(state),
        "supplied_links": [list(p) for p in sup],
        "active_links": [list(p) for p in act],
        "supplied_distance_hops": matrix_to_lists(sup_dist, sites),
        "active_distance_hops": matrix_to_lists(act_dist, sites),
        "supplied_reachable_pairs": finite_offdiag_pairs(sup_dist, sites),
        "active_reachable_pairs": finite_offdiag_pairs(act_dist, sites),
        "effective_unrestricted": effective_summary(world, state),
    }
    if frozen is not None:
        report["effective_frozen"] = effective_summary(world, state, actions=frozen)
    else:
        report["effective_frozen"] = None
    return report


def pair_effective(world: World, state, u: int, v: int, actions: Optional[Sequence[str]] = None) -> Dict[str, Any]:
    w = influence_witness(world, state, (u,), v, actions=actions)
    return {
        "influence": w.influence,
        "min_hops": w.min_hops,
        "witness_hops": list(w.witness_hops) if w.witness_hops else None,
        "min_cost": w.min_cost,
        "witness_cost": list(w.witness_cost) if w.witness_cost else None,
    }


def recovery_profile(
    candidates: Sequence[Tuple[World, Any, str]],
    read_sites: Sequence[int],
    actions: Sequence[str],
    features: Dict[str, Any],
) -> Dict[str, Any]:
    """Exact P-equivalence classes and feature recovery on a candidate class."""
    classes = equivalence_classes(candidates, read_sites, actions)
    by_label = {label: (world, state) for world, state, label in candidates}
    feature_report: Dict[str, Any] = {}
    for fname, fn in features.items():
        gaps: List[Dict[str, Any]] = []
        for cls in classes:
            vals = [fn(*by_label[label]) for label in cls]
            sigs = [json.dumps(jsonable(v), sort_keys=True) for v in vals]
            if len(set(sigs)) > 1:
                distinct = []
                seen = set()
                for v, sig in zip(vals, sigs):
                    if sig not in seen:
                        seen.add(sig)
                        distinct.append(jsonable(v))
                gaps.append({
                    "class": cls,
                    "num_distinct_values": len(set(sigs)),
                    "distinct_values": distinct,
                })
        feature_report[fname] = {
            "recoverable_on_candidate_class": len(gaps) == 0,
            "num_equivalence_classes": len(classes),
            "nonconstant_classes": gaps,
        }
    return {
        "read_sites": list(read_sites),
        "actions": list(actions),
        "equivalence_classes": classes,
        "features": feature_report,
    }


def ce1_supplied_vs_realized(W1: World) -> Dict[str, Any]:
    sup = supplied_links(W1)
    states = {}
    for sname in ("s_empty", "s_chain", "s_shortcut", "s_asym"):
        st = W1_STATES[sname]
        act = active_links(W1, st)
        sup_d = graph_distances(W1.signal_sites, sup)
        act_d = graph_distances(W1.signal_sites, act)
        frz = frozen_actions(W1)
        states[sname] = {
            "state": list(st),
            "supplied_links": [list(p) for p in sup],
            "active_links": [list(p) for p in act],
            "supplied_distance_0_2": sup_d[0][2],
            "active_distance_0_2": act_d[0][2],
            "active_reachable_pairs": finite_offdiag_pairs(act_d, W1.signal_sites),
            "effective_unrestricted_0_2": pair_effective(W1, st, 0, 2),
            "effective_frozen_0_2": pair_effective(W1, st, 0, 2, actions=frz),
        }
    assert states["s_empty"]["active_links"] == []
    assert states["s_chain"]["active_links"] == [[0, 1], [1, 2]]
    assert states["s_chain"]["supplied_distance_0_2"] == 1
    assert states["s_chain"]["active_distance_0_2"] == 2
    assert states["s_chain"]["effective_frozen_0_2"]["min_hops"] == 2
    assert states["s_empty"]["effective_frozen_0_2"]["influence"] is False
    assert states["s_empty"]["effective_unrestricted_0_2"]["min_hops"] == 2
    return {
        "world": W1.name,
        "supplied_geometry_constant_across_states": [list(p) for p in sup],
        "states": states,
        "finding": (
            "Supplied links are constant (3 links, direct 0->2 distance 1) while "
            "realized active links range from 0 (s_empty) to 2 (s_chain); in "
            "s_chain the active-hop distance 0->2 is 2 although the supplied "
            "direct potential link exists. Frozen-topology effective geometry "
            "equals the active reachable profile (empty at s_empty), while "
            "unrestricted schedules can install a link and reach d_eff_hops=2 "
            "from s_empty."
        ),
    }


def ce2_realized_vs_effective(W2: World) -> Dict[str, Any]:
    frz = frozen_actions(W2)
    states = {}
    for sname in ("s_open", "s_blocked", "s_inactive", "s_dead"):
        st = W2_STATES[sname]
        act = active_links(W2, st)
        states[sname] = {
            "state": list(st),
            "active_links": [list(p) for p in act],
            "effective_unrestricted_0_1": pair_effective(W2, st, 0, 1),
            "effective_frozen_0_1": pair_effective(W2, st, 0, 1, actions=frz),
            "minimal_influence_sets_target_1_unrestricted": [
                {
                    "J": list(w.J),
                    "min_hops": w.min_hops,
                    "witness_hops": list(w.witness_hops) if w.witness_hops else None,
                    "min_cost": w.min_cost,
                    "witness_cost": list(w.witness_cost) if w.witness_cost else None,
                }
                for w in minimal_influence_sets(W2, st, 1)
            ],
        }
    assert states["s_open"]["active_links"] == states["s_blocked"]["active_links"] == [[0, 1]]
    assert states["s_open"]["effective_unrestricted_0_1"]["min_hops"] == 1
    assert states["s_blocked"]["effective_unrestricted_0_1"]["influence"] is False
    assert states["s_blocked"]["effective_frozen_0_1"]["influence"] is False
    assert states["s_inactive"]["active_links"] == []
    assert states["s_inactive"]["effective_unrestricted_0_1"]["min_hops"] == 2
    assert states["s_dead"]["effective_unrestricted_0_1"]["influence"] is False
    # active differs while effective pairwise geometry is equal (both empty)
    assert states["s_blocked"]["active_links"] != states["s_dead"]["active_links"]
    assert (states["s_blocked"]["effective_unrestricted_0_1"]["influence"]
            == states["s_dead"]["effective_unrestricted_0_1"]["influence"] is False)
    return {
        "world": W2.name,
        "states": states,
        "blocked_vs_dead": {
            "active_links_differ": states["s_blocked"]["active_links"] != states["s_dead"]["active_links"],
            "active_links_blocked": states["s_blocked"]["active_links"],
            "active_links_dead": states["s_dead"]["active_links"],
            "effective_pairwise_influence_equal_empty": (
                not states["s_blocked"]["effective_unrestricted_0_1"]["influence"]
                and not states["s_dead"]["effective_unrestricted_0_1"]["influence"]
            ),
        },
        "finding": (
            "s_open and s_blocked have identical realized active geometry {0->1} "
            "but effective d_eff(0,1) is 1 vs infinite because the nonrenewable "
            "gate is 1 vs 0. s_blocked and s_dead have different realized active "
            "geometry ({0->1} vs empty) but identical effective pairwise geometry "
            "(no influence at all). s_inactive has empty realized active geometry "
            "yet unrestricted effective d_eff(0,1)=2 (install link then propagate), "
            "while frozen-topology effective geometry is empty."
        ),
    }


def ce3_joint_hyperedge(W3: World) -> Dict[str, Any]:
    st = W3_STATES["s_and"]
    ef = effective_geometry(W3, st)
    act = active_links(W3, st)
    assert ef["pairwise_links"] == []
    assert ef["joint_only_targets"] == [2]
    hyper = ef["minimal_influence_sets"]["2"]
    assert len(hyper) == 1 and hyper[0]["J"] == [0, 1]
    return {
        "world": W3.name,
        "active_links": [list(p) for p in act],
        "supplied_links": [list(p) for p in supplied_links(W3)],
        "effective_pairwise_links": ef["pairwise_links"],
        "effective_distance_hops": ef["distance_hops"],
        "effective_minimal_influence_sets": ef["minimal_influence_sets"],
        "joint_only_targets": ef["joint_only_targets"],
        "finding": (
            "Both supplied and realized active geometry contain the two pairwise "
            "links 0->2 and 1->2, but the pairwise effective influence graph is "
            "empty. The minimal influence set for site 2 is the joint set {0,1} "
            "(cost/hops 1, witness ['merge']). A pairwise graph projection of "
            "effective causal geometry loses this joint mechanism."
        ),
    }


def ce4_effective_vs_observer(ws: Dict[str, World]) -> Dict[str, Any]:
    direct, relay = ws["direct"], ws["relay"]
    sdir, srel = direct.initial, relay.initial
    eq_signal = observation_equivalence(direct, sdir, relay, srel, W4_READ_SITES, W4_OBSERVER_ACTIONS)
    eq_enriched = observation_equivalence(direct, sdir, relay, srel, W4_ENRICHED_READ_SITES, W4_OBSERVER_ACTIONS)
    assert eq_signal.equivalent and not eq_enriched.equivalent and eq_enriched.minimal_depth == 1
    eff_dir = effective_geometry(direct, sdir)
    eff_rel = effective_geometry(relay, srel)
    trace_after_pulse_dir = observation_trace(direct, sdir, ("pulse",), W4_ENRICHED_READ_SITES)
    trace_after_pulse_rel = observation_trace(relay, srel, ("pulse",), W4_ENRICHED_READ_SITES)
    features = {
        "supplied_links": lambda w, s: [list(p) for p in supplied_links(w)],
        "active_links": lambda w, s: [list(p) for p in active_links(w, s)],
        "effective_hop_distance_matrix": lambda w, s: matrix_to_lists(effective_geometry(w, s)["distance_hops"], list(w.signal_sites)),
        "pulse_action_realization_cost": lambda w, s: action_cost(w, "pulse"),
    }
    candidates = [(direct, sdir, "direct"), (relay, srel, "relay")]
    profile_signal = recovery_profile(candidates, W4_READ_SITES, W4_OBSERVER_ACTIONS, features)
    profile_enriched = recovery_profile(candidates, W4_ENRICHED_READ_SITES, W4_OBSERVER_ACTIONS, features)
    assert not profile_signal["features"]["supplied_links"]["recoverable_on_candidate_class"]
    assert not profile_signal["features"]["effective_hop_distance_matrix"]["recoverable_on_candidate_class"]
    assert profile_enriched["features"]["supplied_links"]["recoverable_on_candidate_class"]
    assert profile_enriched["features"]["effective_hop_distance_matrix"]["recoverable_on_candidate_class"]
    return {
        "worlds": [direct.name, relay.name],
        "observer_protocol": {
            "read_sites": list(W4_READ_SITES),
            "actions": list(W4_OBSERVER_ACTIONS),
            "trace_convention": "initial projection, projection after each successful macro-action, terminal disabled marker",
        },
        "supplied_links": {
            "direct": [list(p) for p in supplied_links(direct)],
            "relay": [list(p) for p in supplied_links(relay)],
        },
        "realized_active_links": {
            "direct": [list(p) for p in active_links(direct, sdir)],
            "relay": [list(p) for p in active_links(relay, srel)],
        },
        "effective_unrestricted": {
            "direct_distance_hops": eff_dir["distance_hops"],
            "relay_distance_hops": eff_rel["distance_hops"],
            "direct_distance_cost": eff_dir["distance_cost"],
            "relay_distance_cost": eff_rel["distance_cost"],
            "direct_minimal_influence_sets": eff_dir["minimal_influence_sets"],
            "relay_minimal_influence_sets": eff_rel["minimal_influence_sets"],
        },
        "observer_equivalence_signal_interface": {
            "equivalent_all_words": eq_signal.equivalent,
            "relation_size": eq_signal.relation_size,
            "scope": eq_signal.scope,
        },
        "action_realization_costs": {
            "pulse": {"direct": action_cost(direct, "pulse"), "relay": action_cost(relay, "pulse")},
            "reset1": {"direct": action_cost(direct, "reset1"), "relay": action_cost(relay, "reset1")},
            "toggle": {"direct": action_cost(direct, "toggle"), "relay": action_cost(relay, "toggle")},
        },
        "enriched_observer_protocol": {
            "read_sites": list(W4_ENRICHED_READ_SITES),
            "actions": list(W4_OBSERVER_ACTIONS),
            "equivalent_all_words": eq_enriched.equivalent,
            "witness_word": list(eq_enriched.witness_word) if eq_enriched.witness_word is not None else None,
            "minimal_depth": eq_enriched.minimal_depth,
            "left_trace": [list(x) for x in (eq_enriched.left_trace or ())],
            "right_trace": [list(x) for x in (eq_enriched.right_trace or ())],
            "trace_after_pulse_left": [list(x) for x in trace_after_pulse_dir],
            "trace_after_pulse_right": [list(x) for x in trace_after_pulse_rel],
        },
        "recovery_profile_signal_interface": profile_signal,
        "recovery_profile_enriched_interface": profile_enriched,
        "finding": (
            "Two worlds with different supplied geometry, different realized "
            "active geometry, different internal effective causal distance "
            "d_eff(0,2)=1 vs 2, and different macro-action realization costs "
            "have identical observation traces on read sites {0,2} under "
            "protocol actions {pulse,reset1,toggle} for every finite word "
            "(exact relation size 4). Reading the hidden buffer site 1 separates "
            "them at word ['pulse'] (depth 1); the signal-interface observer "
            "cannot recover any of the tested geometric/cost features on this "
            "candidate pair."
        ),
    }


def ce5_supplied_vs_observer(ws: Dict[str, World]) -> Dict[str, Any]:
    dead, nolink = ws["dead"], ws["nolink"]
    st = W5_STATE
    eq_signal = observation_equivalence(dead, st, nolink, st, W5_SIGNAL_READ_SITES, W5_OBSERVER_ACTIONS)
    eq_full = observation_equivalence(dead, st, nolink, st, W5_FULL_READ_SITES, W5_OBSERVER_ACTIONS)
    assert eq_signal.equivalent and eq_full.equivalent
    eff_dead = effective_geometry(dead, st)
    eff_nolink = effective_geometry(nolink, st)
    features = {
        "supplied_links": lambda w, s: [list(p) for p in supplied_links(w)],
        "active_links": lambda w, s: [list(p) for p in active_links(w, s)],
        "effective_pairwise_links": lambda w, s: effective_geometry(w, s)["pairwise_links"],
    }
    candidates = [(dead, st, "dead_link"), (nolink, st, "no_link")]
    profile_full = recovery_profile(candidates, W5_FULL_READ_SITES, W5_OBSERVER_ACTIONS, features)
    assert not profile_full["features"]["supplied_links"]["recoverable_on_candidate_class"]
    assert profile_full["features"]["active_links"]["recoverable_on_candidate_class"]
    assert profile_full["features"]["effective_pairwise_links"]["recoverable_on_candidate_class"]
    assert supplied_links(dead) == ((0, 1),)
    assert supplied_links(nolink) == ()
    assert active_links(dead, st) == active_links(nolink, st) == ()
    assert eff_dead["pairwise_links"] == eff_nolink["pairwise_links"] == []
    return {
        "worlds": [dead.name, nolink.name],
        "initial_state": list(st),
        "supplied_links": {"dead_link": [list(p) for p in supplied_links(dead)], "no_link": []},
        "active_links": {"dead_link": [], "no_link": []},
        "effective_pairwise_links": {"dead_link": eff_dead["pairwise_links"], "no_link": eff_nolink["pairwise_links"]},
        "observer_protocol": {
            "actions": list(W5_OBSERVER_ACTIONS),
            "signal_read_sites": list(W5_SIGNAL_READ_SITES),
            "full_read_sites": list(W5_FULL_READ_SITES),
        },
        "observation_equivalence": {
            "signal_reads": {"equivalent_all_words": eq_signal.equivalent, "relation_size": eq_signal.relation_size},
            "full_reads": {"equivalent_all_words": eq_full.equivalent, "relation_size": eq_full.relation_size},
        },
        "recovery_profile_full_reads": profile_full,
        "finding": (
            "W_dead_link declares supplied potential link 0->1 but its gate is "
            "permanently 0 and no event can activate it; W_no_link declares no "
            "link. Supplied geometry differs, while realized and effective "
            "geometries coincide (empty) and full-site observer traces coincide "
            "for every finite word (relation size 2), even with all four sites "
            "read and all four action labels attemptable. Supplied potential "
            "geometry is not observer-recoverable from behavior alone."
        ),
    }


def ce6_observer_protocol_boundaries(W2: World) -> Dict[str, Any]:
    s_open, s_block = W2_STATES["s_open"], W2_STATES["s_blocked"]
    s_inact, s_dead = W2_STATES["s_inactive"], W2_STATES["s_dead"]
    acts_restricted = ("pulse0", "clear0", "prop", "consume")
    acts_plus = ("pulse0", "clear0", "prop", "consume", "link_on")
    acts_all = ("pulse0", "clear0", "prop", "consume", "link_on", "link_off")
    reads = (1,)
    eq_restricted = observation_equivalence(W2, s_inact, W2, s_block, reads, acts_restricted)
    eq_plus_full = observation_equivalence(W2, s_inact, W2, s_block, reads, acts_plus)
    eq_plus_d1 = observation_equivalence(W2, s_inact, W2, s_block, reads, acts_plus, max_depth=1)
    eq_plus_d2 = observation_equivalence(W2, s_inact, W2, s_block, reads, acts_plus, max_depth=2)
    eq_open_block = observation_equivalence(W2, s_open, W2, s_block, reads, acts_all)
    eq_register_read = observation_equivalence(W2, s_block, W2, s_dead, (2,), ())
    assert eq_restricted.equivalent
    assert not eq_plus_full.equivalent and eq_plus_full.minimal_depth == 2
    assert eq_plus_d1.equivalent and not eq_plus_d2.equivalent
    assert not eq_open_block.equivalent and eq_open_block.minimal_depth == 1
    assert (not eq_register_read.equivalent) and eq_register_read.minimal_depth == 0
    trace_open_prop = observation_trace(W2, s_open, ("prop",), reads)
    trace_block_prop = observation_trace(W2, s_block, ("prop",), reads)
    features = {
        "supplied_links": lambda w, s: [list(p) for p in supplied_links(w)],
        "active_links": lambda w, s: [list(p) for p in active_links(w, s)],
        "effective_hop_distance_matrix_unrestricted": lambda w, s: matrix_to_lists(effective_geometry(w, s)["distance_hops"], list(w.signal_sites)),
        "effective_hop_distance_matrix_frozen": lambda w, s: matrix_to_lists(effective_geometry(w, s, actions=frozen_actions(w))["distance_hops"], list(w.signal_sites)),
    }
    candidates = [
        (W2, s_open, "s_open"),
        (W2, s_block, "s_blocked"),
        (W2, s_inact, "s_inactive"),
        (W2, s_dead, "s_dead"),
    ]
    profile_restricted = recovery_profile(candidates, reads, acts_restricted, features)
    profile_plus = recovery_profile(candidates, reads, acts_plus, features)
    assert not profile_restricted["features"]["active_links"]["recoverable_on_candidate_class"]
    assert not profile_restricted["features"]["effective_hop_distance_matrix_unrestricted"]["recoverable_on_candidate_class"]
    assert not profile_plus["features"]["active_links"]["recoverable_on_candidate_class"]
    assert profile_plus["features"]["effective_hop_distance_matrix_unrestricted"]["recoverable_on_candidate_class"]
    return {
        "world": W2.name,
        "read_sites": list(reads),
        "protocol_restricted": {
            "actions": list(acts_restricted),
            "inactive_vs_blocked_all_words_equivalent": eq_restricted.equivalent,
            "relation_size": eq_restricted.relation_size,
        },
        "protocol_plus_link_on": {
            "actions": list(acts_plus),
            "inactive_vs_blocked_all_words_equivalent": eq_plus_full.equivalent,
            "witness_word": list(eq_plus_full.witness_word) if eq_plus_full.witness_word is not None else None,
            "minimal_depth": eq_plus_full.minimal_depth,
            "depth_1_equivalent": eq_plus_d1.equivalent,
            "depth_1_relation_size": eq_plus_d1.relation_size,
            "depth_2_equivalent": eq_plus_d2.equivalent,
            "depth_2_witness_word": list(eq_plus_d2.witness_word) if eq_plus_d2.witness_word is not None else None,
        },
        "open_vs_blocked_all_actions": {
            "actions": list(acts_all),
            "equivalent": eq_open_block.equivalent,
            "witness_word": list(eq_open_block.witness_word) if eq_open_block.witness_word is not None else None,
            "minimal_depth": eq_open_block.minimal_depth,
            "trace_open_after_prop": [list(x) for x in trace_open_prop],
            "trace_blocked_after_prop": [list(x) for x in trace_block_prop],
        },
        "register_read_check_blocked_vs_dead": {
            "read_sites": [2],
            "actions": [],
            "equivalent": eq_register_read.equivalent,
            "minimal_depth": eq_register_read.minimal_depth,
            "left_initial_observation": list(eq_register_read.left_trace[0][1]) if eq_register_read.left_trace else None,
            "right_initial_observation": list(eq_register_read.right_trace[0][1]) if eq_register_read.right_trace else None,
            "active_links_blocked": [list(p) for p in active_links(W2, s_block)],
            "active_links_dead": [list(p) for p in active_links(W2, s_dead)],
            "effective_pairwise_links_blocked": effective_geometry(W2, s_block)["pairwise_links"],
            "effective_pairwise_links_dead": effective_geometry(W2, s_dead)["pairwise_links"],
        },
        "recovery_profile_restricted": profile_restricted,
        "recovery_profile_plus_link_on": profile_plus,
        "finding": (
            "Under the restricted observer alphabet {pulse0,clear0,prop,consume} "
            "at read site 1, states s_inactive and s_blocked are trace-equivalent "
            "for all finite words (relation size 4) although their active link sets "
            "and unrestricted effective distances differ (finite 2 vs infinite). "
            "Adding the link-installation action separates them at minimal depth "
            "2 with witness ['link_on','prop']; depth-1 traces remain equal. For "
            "s_open vs s_blocked, attempting 'prop' separates at depth 1 because "
            "the disabled marker is part of the observation trace even though the "
            "observed value at site 1 before/after is 0 in both cases. Reading the "
            "topology register site 2 with no actions distinguishes s_blocked from "
            "s_dead at depth 0 although their effective pairwise geometry is "
            "identical (both empty), so observer-recoverable geometry is neither "
            "a coarsening nor a refinement of effective causal geometry in general."
        ),
    }


def ce7_schedule_protocol_sensitivity(W1: World) -> Dict[str, Any]:
    frz = frozen_actions(W1)
    s_asym = W1_STATES["s_asym"]
    s_empty = W1_STATES["s_empty"]
    act_asym = active_links(W1, s_asym)
    ef_asym_u = effective_geometry(W1, s_asym)
    ef_asym_f = effective_geometry(W1, s_asym, actions=frz)
    ef_empty_u = effective_geometry(W1, s_empty)
    ef_empty_f = effective_geometry(W1, s_empty, actions=frz)
    assert ef_asym_u["pairwise_links"] == [[0, 1], [0, 2], [1, 2]]
    assert ef_asym_f["pairwise_links"] == [[0, 1], [0, 2]]
    assert ef_asym_f["distance_hops"][1][2] is None
    assert ef_asym_u["distance_hops"][1][2] == 2
    assert ef_empty_u["pairwise_links"] == [[0, 1], [0, 2], [1, 2]]
    assert ef_empty_f["pairwise_links"] == []
    return {
        "world": W1.name,
        "state": list(s_asym),
        "active_links": [list(p) for p in act_asym],
        "unrestricted_actions": sorted(W1.events),
        "frozen_actions": list(frz),
        "unrestricted_effective_pairwise_links": ef_asym_u["pairwise_links"],
        "frozen_effective_pairwise_links": ef_asym_f["pairwise_links"],
        "unrestricted_effective_hops_1_2": ef_asym_u["distance_hops"][1][2],
        "frozen_effective_hops_1_2": None,
        "empty_state_unrestricted_pairwise_links": ef_empty_u["pairwise_links"],
        "empty_state_frozen_pairwise_links": ef_empty_f["pairwise_links"],
        "finding": (
            "Effective causal geometry depends on the declared schedule protocol: "
            "at s_asym the realized active links are only {0->1,0->2}, so frozen "
            "schedules yield pairwise effective links {0->1,0->2}, while allowing "
            "link-installation events makes 1->2 effectively accessible in 2 hops "
            "(witness ['link12_on','prop12']) and yields all three pairwise links. "
            "At s_empty unrestricted schedules reach all three forward pairs in 2 "
            "hops while frozen schedules yield no effective access."
        ),
    }


def ce8_cost_vs_hop_measure(W1: World) -> Dict[str, Any]:
    st = W1_STATES["s_shortcut"]
    act = active_links(W1, st)
    ef = effective_geometry(W1, st)
    act_dist = graph_distances(W1.signal_sites, act)
    assert act_dist[0][2] == 1
    assert ef["distance_hops"][0][2] == 1
    assert ef["distance_cost"][0][2] == 2
    return {
        "world": W1.name,
        "state": list(st),
        "active_links": [list(p) for p in act],
        "active_hop_distance_0_2": act_dist[0][2],
        "effective_hop_distance_0_2": ef["distance_hops"][0][2],
        "effective_cost_distance_0_2": ef["distance_cost"][0][2],
        "witness_min_hops_0_2": ef["witness_hops"]["0->2"],
        "witness_min_cost_0_2": ef["witness_cost"]["0->2"],
        "event_costs": {"prop01": 1, "prop12": 1, "prop02": 3},
        "finding": (
            "At s_shortcut the realized active direct link 0->2 makes active hop "
            "distance 1; the effective hop distance is 1 via the expensive direct "
            "event prop02 (cost 3), while the effective cost distance is 2 via "
            "the chain prop01;prop12 (cost 2). Effective causal geometry therefore "
            "depends on the declared additive process measure, not only on reachability."
        ),
    }


def ce9_representation_invariance(W1: World) -> Dict[str, Any]:
    perm = (1, 0, 2, 4, 3, 5)  # swap signals 0<->1 and registers r01<->r12
    W1r = relabel_world(W1, perm)
    sup1 = set(supplied_links(W1))
    sup_map = {(perm[u], perm[v]) for u, v in sup1}
    assert sup_map == set(supplied_links(W1r))
    all_ok = True
    per_state = {}
    frz1 = frozen_actions(W1)
    frzr = frozen_actions(W1r)
    for sname, st in W1_STATES.items():
        st_r = permute_state(st, perm)
        act1 = set(active_links(W1, st))
        act_map = {(perm[u], perm[v]) for u, v in act1}
        act_ok = act_map == set(active_links(W1r, st_r))
        hop_ok = True
        cost_ok = True
        hyper_ok = True
        for actions1, actionsr, tag in ((None, None, "unrestricted"), (frz1, frzr, "frozen")):
            ef1 = effective_geometry(W1, st, actions=actions1)
            efr = effective_geometry(W1r, st_r, actions=actionsr)
            for u in W1.signal_sites:
                for v in W1.signal_sites:
                    hop_ok &= ef1["distance_hops"][u][v] == efr["distance_hops"][perm[u]][perm[v]]
                    cost_ok &= ef1["distance_cost"][u][v] == efr["distance_cost"][perm[u]][perm[v]]
            sig1 = set()
            sigr = set()
            for target, edges in ef1["minimal_influence_sets"].items():
                for e in edges:
                    sig1.add((tuple(perm[x] for x in e["J"]), perm[int(target)], e["min_hops"], e["min_cost"]))
            for target, edges in efr["minimal_influence_sets"].items():
                for e in edges:
                    sigr.add((tuple(e["J"]), int(target), e["min_hops"], e["min_cost"]))
            hyper_ok &= sig1 == sigr
        state_ok = act_ok and hop_ok and cost_ok and hyper_ok
        all_ok &= state_ok
        per_state[sname] = {
            "state": list(st),
            "mapped_state": list(st_r),
            "active_links_mapped": sorted([list(p) for p in act_map]),
            "active_links_relabeled": [list(p) for p in active_links(W1r, st_r)],
            "active_links_conjugate": act_ok,
            "effective_hop_distances_conjugate": hop_ok,
            "effective_cost_distances_conjugate": cost_ok,
            "minimal_influence_sets_conjugate": hyper_ok,
        }
    assert all_ok
    return {
        "world": W1.name,
        "site_permutation_old_to_new": list(perm),
        "relabeled_world": W1r.name,
        "supplied_links_original": [list(p) for p in supplied_links(W1)],
        "supplied_links_mapped": sorted([list(p) for p in sup_map]),
        "supplied_links_relabeled": [list(p) for p in supplied_links(W1r)],
        "all_state_layer_metrics_conjugate": all_ok,
        "per_state": per_state,
        "finding": (
            "Under a site permutation swapping signals 0<->1 and registers "
            "r01<->r12, supplied links, realized active links, unrestricted and "
            "frozen effective hop/cost distance matrices, and inclusion-minimal "
            "influence hyperedges with costs all transform conjugately (exact "
            "boolean checks all true). These layer metrics are invariant under "
            "site representation relabeling."
        ),
    }


def main() -> None:
    ws = build_all()
    W1, W2, W3 = ws["W1_register_shortcut"], ws["W2_gated_link"], ws["W3_joint_mechanism"]
    direct, relay, dead, nolink = ws["direct"], ws["relay"], ws["dead"], ws["nolink"]

    results: Dict[str, Any] = {
        "study": "B3 supplied / realized / effective / observer-recoverable geometry separation",
        "scope": (
            "Finite deterministic asynchronous local-event worlds with binary sites, "
            "one-site writes, exact integer event costs. No global clock, lattice, "
            "metric, dimension or physical curvature is assumed. Supplied potential "
            "links are declared metadata over signal sites; no physical/quantum/"
            "gravity claim is made."
        ),
        "definitions": {
            "local_event_world": (
                "W=(sites, finite alphabets, initial state, named local events). "
                "Each event reads a declared tuple of sites and writes exactly one "
                "site via a deterministic partial rule; a word is a finite event "
                "sequence; cost is declared integer event cost."
            ),
            "L1_supplied_potential_geometry": (
                "G_sup(W) = declared state-independent directed link set over signal "
                "sites (fallback: read->write support projection of events whose "
                "write is a signal site). Links may have topology-register sites; "
                "declaration can include links never active or never activatable."
            ),
            "L2_realized_active_geometry": (
                "G_act(W,s) = { (u,v) in G_sup : register(u,v) nonzero } (all G_sup "
                "links if no register is declared). Measured by active edge set, "
                "active reachability and directed hop distances."
            ),
            "L3_effective_causal_geometry": (
                "For schedule alphabet A (raw events) and target v, J subset of "
                "signal sites not containing v is an influence set at s iff two "
                "states agreeing outside J (registers fixed at s) and a common "
                "finite word w in A* executable from both yield different final "
                "v-values. Inclusion-minimal influence sets form the effective "
                "causal hypergeometry; minimal event count gives d_eff_hops and "
                "minimal declared event cost gives d_eff_cost. Singleton minimal "
                "sets give the pairwise influence graph. This is a local-event "
                "surgical-intervention notion (Pearl 2010, Definition 6, eq. 29)."
            ),
            "L4_observer_recoverable_geometry": (
                "An observation protocol P=(R_obs, A_obs, optional depth cap) maps "
                "a state and action word to the trace [initial read projection, "
                "projection after each successful action, terminal ('disabled', "
                "action) marker retaining prior observations]. Two candidates are "
                "P-equivalent iff traces coincide for all finite words; exact "
                "finite product BFS computes the full relation or a minimal "
                "distinguishing word/depth. A geometry feature f is P-recoverable "
                "at a candidate in class C iff f is constant on its P-equivalence "
                "class within C; recovery profiles report nonconstant classes."
            ),
            "intervention_and_observation_protocols": (
                "Surgical interventions assign values to declared signal sites; "
                "effective geometry quantifies over common executable schedule "
                "words and may restrict A (e.g. frozen schedules exclude events "
                "writing topology registers). Observation protocols restrict read "
                "sites and observer action labels (protocol macros expanded on "
                "application, observation recorded after the macro completes)."
            ),
        },
        "worlds": {
            "W1_register_shortcut": {
                "description": W1.description,
                "n": W1.n,
                "signal_sites": list(W1.signal_sites),
                "event_costs": {k: W1.events[k].cost for k in sorted(W1.events)},
                "frozen_actions": list(frozen_actions(W1)),
                "states": {name: state_layer_report(W1, st, frozen_actions(W1)) for name, st in W1_STATES.items()},
            },
            "W2_gated_link": {
                "description": W2.description,
                "n": W2.n,
                "signal_sites": list(W2.signal_sites),
                "event_costs": {k: W2.events[k].cost for k in sorted(W2.events)},
                "frozen_actions": list(frozen_actions(W2)),
                "states": {name: state_layer_report(W2, st, frozen_actions(W2)) for name, st in W2_STATES.items()},
            },
            "W3_joint_mechanism": {
                "description": W3.description,
                "n": W3.n,
                "signal_sites": list(W3.signal_sites),
                "event_costs": {k: W3.events[k].cost for k in sorted(W3.events)},
                "frozen_actions": list(frozen_actions(W3)),
                "states": {name: state_layer_report(W3, st, frozen_actions(W3)) for name, st in W3_STATES.items()},
            },
            "W4_direct": {
                "description": direct.description,
                "n": direct.n,
                "signal_sites": list(direct.signal_sites),
                "event_costs": {k: direct.events[k].cost for k in sorted(direct.events)},
                "protocols": {k: list(v) for k, v in sorted(direct.protocols.items())},
                "states": {"initial": state_layer_report(direct, direct.initial, None)},
            },
            "W4_relay": {
                "description": relay.description,
                "n": relay.n,
                "signal_sites": list(relay.signal_sites),
                "event_costs": {k: relay.events[k].cost for k in sorted(relay.events)},
                "protocols": {k: list(v) for k, v in sorted(relay.protocols.items())},
                "states": {"initial": state_layer_report(relay, relay.initial, None)},
            },
            "W5_dead_link": {
                "description": dead.description,
                "n": dead.n,
                "signal_sites": list(dead.signal_sites),
                "event_costs": {k: dead.events[k].cost for k in sorted(dead.events)},
                "frozen_actions": list(frozen_actions(dead)),
                "states": {"initial": state_layer_report(dead, W5_STATE, frozen_actions(dead))},
            },
            "W5_no_link": {
                "description": nolink.description,
                "n": nolink.n,
                "signal_sites": list(nolink.signal_sites),
                "event_costs": {k: nolink.events[k].cost for k in sorted(nolink.events)},
                "states": {"initial": state_layer_report(nolink, W5_STATE, None)},
            },
        },
        "counterexamples": {
            "CE1_supplied_vs_realized": ce1_supplied_vs_realized(W1),
            "CE2_realized_vs_effective": ce2_realized_vs_effective(W2),
            "CE3_effective_hypergraph_joint_only": ce3_joint_hyperedge(W3),
            "CE4_effective_vs_observer_direct_relay": ce4_effective_vs_observer(ws),
            "CE5_supplied_vs_observer_dead_link": ce5_supplied_vs_observer(ws),
            "CE6_observer_protocol_boundaries_gated_link": ce6_observer_protocol_boundaries(W2),
            "CE7_schedule_protocol_sensitivity": ce7_schedule_protocol_sensitivity(W1),
            "CE8_cost_vs_hop_process_measure": ce8_cost_vs_hop_measure(W1),
            "CE9_representation_relabeling_invariance": ce9_representation_invariance(W1),
        },
    }

    summary = {
        "num_worlds": 7,
        "num_state_layer_reports": sum(len(v["states"]) for v in results["worlds"].values()),
        "counterexample_ids": list(results["counterexamples"]),
        "key_exact_facts": {
            "W1_supplied_links": 3,
            "W1_s_empty_active_links": len(active_links(W1, W1_STATES["s_empty"])),
            "W1_s_chain_active_hops_0_2": graph_distances(W1.signal_sites, active_links(W1, W1_STATES["s_chain"]))[0][2],
            "W2_open_vs_blocked_active_links_equal": active_links(W2, W2_STATES["s_open"]) == active_links(W2, W2_STATES["s_blocked"]),
            "W2_open_eff_hops_0_1": pair_effective(W2, W2_STATES["s_open"], 0, 1)["min_hops"],
            "W2_blocked_eff_hops_0_1": pair_effective(W2, W2_STATES["s_blocked"], 0, 1)["min_hops"],
            "W3_pairwise_effective_links": effective_geometry(W3, W3_STATES["s_and"])["pairwise_links"],
            "W3_minimal_influence_sets_target2": effective_geometry(W3, W3_STATES["s_and"])["minimal_influence_sets"]["2"],
            "W4_signal_equivalence_relation_size": observation_equivalence(direct, direct.initial, relay, relay.initial, W4_READ_SITES, W4_OBSERVER_ACTIONS).relation_size,
            "W4_direct_eff_hops_0_2": pair_effective(direct, direct.initial, 0, 2)["min_hops"],
            "W4_relay_eff_hops_0_2": pair_effective(relay, relay.initial, 0, 2)["min_hops"],
            "W5_full_observer_equivalence": observation_equivalence(dead, W5_STATE, nolink, W5_STATE, W5_FULL_READ_SITES, W5_OBSERVER_ACTIONS).equivalent,
        },
    }
    results["summary"] = summary

    DATA.mkdir(parents=True, exist_ok=True)
    out_path = DATA / "results.json"
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(jsonable(results), f, indent=2, sort_keys=True)
        f.write("\n")
    print(f"wrote {out_path} ({out_path.stat().st_size} bytes)")
    print(json.dumps(jsonable(summary), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
