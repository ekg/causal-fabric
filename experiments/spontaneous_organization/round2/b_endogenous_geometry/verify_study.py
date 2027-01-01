"""Independent verifier for the B3 four-layer geometry separation study.

This file re-implements the local-event semantics, graph distances, effective
pair searches (multi-state Dijkstra over common executable words), minimal
influence sets, and observer product-BFS trace equivalence from scratch.  It
then recomputes every state-layer report and every observer/relabeling
counterexample in data/results.json and replays all recorded witnesses.

Run: python3 verify_study.py
Exit 0 iff all checks pass.
"""
from __future__ import annotations

import json
from collections import deque
from heapq import heappop, heappush
from itertools import combinations, product
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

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
from b3_core import relabel_world, permute_state

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "data" / "results.json"

CHECKS = 0
ERRORS: List[str] = []


def check(cond: bool, msg: str) -> None:
    global CHECKS
    CHECKS += 1
    if not cond:
        ERRORS.append(msg)


def load_results() -> Dict[str, Any]:
    with RESULTS.open("r", encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# Independent local-event semantics
# ---------------------------------------------------------------------------

def indep_raw_apply(world, state: Tuple[Any, ...], event_name: str) -> Optional[Tuple[Any, ...]]:
    ev = world.events.get(event_name)
    if ev is None:
        return None
    read_vals = tuple(state[i] for i in ev.reads)
    new_val = ev.rule(read_vals, state[ev.write])
    if new_val is None:
        return None
    out = list(state)
    out[ev.write] = new_val
    # locality check: only the write site changed
    changed = [i for i in range(len(state)) if out[i] != state[i]]
    if changed and changed != [ev.write]:
        raise AssertionError(f"event {event_name} changed sites {changed}, expected {ev.write}")
    return tuple(out)


def indep_apply_action(world, state: Tuple[Any, ...], label: str) -> Optional[Tuple[Any, ...]]:
    if label in world.protocols:
        seq = world.protocols[label]
    elif label in world.events:
        seq = (label,)
    else:
        return None
    cur: Optional[Tuple[Any, ...]] = state
    for ev_name in seq:
        if cur is None:
            return None
        cur = indep_raw_apply(world, cur, ev_name)
    return cur


def indep_action_cost(world, label: str) -> Optional[int]:
    if label in world.protocols:
        seq = world.protocols[label]
    elif label in world.events:
        seq = (label,)
    else:
        return None
    return sum(world.events[e].cost for e in seq)


def indep_word_cost(world, word: Sequence[str]) -> Optional[int]:
    total = 0
    for label in word:
        c = indep_action_cost(world, label)
        if c is None:
            return None
        total += c
    return total


def indep_obs(state: Tuple[Any, ...], read_sites: Sequence[int]) -> Tuple[Any, ...]:
    return tuple(state[i] for i in read_sites)


def indep_trace(world, state: Tuple[Any, ...], word: Sequence[str], read_sites: Sequence[int]):
    trace = [("obs", indep_obs(state, read_sites))]
    st: Optional[Tuple[Any, ...]] = state
    for label in word:
        if st is None:
            break
        nxt = indep_apply_action(world, st, label)
        if nxt is None:
            trace.append(("disabled", label))
            break
        st = nxt
        trace.append(("obs", indep_obs(st, read_sites)))
    return tuple(trace)


def indep_obs_equiv(w1, s1, w2, s2, read_sites, actions, max_depth: Optional[int] = None):
    """Independent product BFS; returns (eq, depth, witness_word, relation_size)."""
    acts = tuple(sorted(actions))
    o1, o2 = indep_obs(s1, read_sites), indep_obs(s2, read_sites)
    if o1 != o2:
        return False, 0, (), 0
    start = (s1, s2)
    q = deque([(start, ())])
    seen = {start}
    while q:
        (a_st, b_st), word = q.popleft()
        if max_depth is not None and len(word) >= max_depth:
            continue
        for label in acts:
            na = indep_apply_action(w1, a_st, label)
            nb = indep_apply_action(w2, b_st, label)
            if (na is None) != (nb is None):
                return False, len(word) + 1, word + (label,), len(seen)
            if na is None and nb is None:
                continue
            if indep_obs(na, read_sites) != indep_obs(nb, read_sites):
                return False, len(word) + 1, word + (label,), len(seen)
            pair = (na, nb)
            if pair not in seen:
                seen.add(pair)
                q.append((pair, word + (label,)))
    return True, None, None, len(seen)


def indep_supplied(world) -> Tuple[Tuple[int, int], ...]:
    return tuple(sorted(world.potential_links or ()))


def indep_active(world, state) -> Tuple[Tuple[int, int], ...]:
    out = []
    for u, v in indep_supplied(world):
        reg = world.link_registers.get((u, v))
        if reg is None or state[reg] != 0:
            out.append((u, v))
    return tuple(sorted(out))


def indep_graph_distances(sites, links):
    sites = list(sites)
    adj = {s: set() for s in sites}
    for u, v in links:
        if u in adj and v in adj and u != v:
            adj[u].add(v)
    result = {}
    for src in sites:
        dist = {s: None for s in sites}
        dist[src] = 0
        q = deque([src])
        while q:
            u = q.popleft()
            for w in sorted(adj[u]):
                if dist[w] is None:
                    dist[w] = dist[u] + 1
                    q.append(w)
        result[src] = dist
    return result


def indep_pair_search(world, s_left, s_right, target, actions, metric: str):
    """Independent Dijkstra over common executable words; returns (primary, word)."""
    if s_left[target] != s_right[target]:
        return 0, ()
    best = {(s_left, s_right): (0, 0, ())}
    heap = [(0, 0, (), (s_left, s_right))]
    while heap:
        primary, length, word, pair = heappop(heap)
        if best.get(pair) != (primary, length, word):
            continue
        a_st, b_st = pair
        if a_st[target] != b_st[target]:
            return primary, word
        for label in sorted(actions):
            na = indep_raw_apply(world, a_st, label)
            nb = indep_raw_apply(world, b_st, label)
            if na is None or nb is None:
                continue
            npair = (na, nb)
            nword = word + (label,)
            if metric == "hops":
                nprimary = length + 1
            elif metric == "cost":
                nprimary = primary + world.events[label].cost
            else:
                raise ValueError(metric)
            key = (nprimary, length + 1, nword)
            if npair not in best or key < best[npair]:
                best[npair] = key
                heappush(heap, (nprimary, length + 1, nword, npair))
    return None, None


def indep_variant_state(world, base, assignment: Dict[int, Any]):
    out = list(base)
    for site, val in assignment.items():
        out[site] = val
    return tuple(out)


def indep_influence(world, state, J: Tuple[int, ...], target: int, actions: Sequence[str]):  # type: ignore[no-redef]
    dom_lists = [world.domains[site] for site in J]
    assignments = [dict(zip(J, vals)) for vals in product(*dom_lists)]
    best_h: Optional[Tuple[int, Tuple[str, ...]]] = None
    best_c: Optional[Tuple[int, Tuple[str, ...]]] = None
    pair_h: Optional[Tuple[Dict[int, Any], Dict[int, Any]]] = None
    pair_c: Optional[Tuple[Dict[int, Any], Dict[int, Any]]] = None
    for a_idx, b_idx in combinations(range(len(assignments)), 2):
        left_assignment = assignments[a_idx]
        right_assignment = assignments[b_idx]
        s_l = indep_variant_state(world, state, left_assignment)
        s_r = indep_variant_state(world, state, right_assignment)
        ph, wh = indep_pair_search(world, s_l, s_r, target, actions, "hops")
        if ph is None:
            continue
        pc, wc = indep_pair_search(world, s_l, s_r, target, actions, "cost")
        assert wh is not None and wc is not None
        cand_h = (ph, tuple(wh))
        cand_c = (pc, tuple(wc))
        if best_h is None or cand_h < best_h:
            best_h = cand_h
            pair_h = (left_assignment, right_assignment)
        if best_c is None or cand_c < best_c:
            best_c = cand_c
            pair_c = (left_assignment, right_assignment)
    if best_h is None:
        return None
    assert best_c is not None and pair_h is not None and pair_c is not None
    return {
        "influence": True,
        "min_hops": best_h[0],
        "witness_hops": best_h[1],
        "min_cost": best_c[0],
        "witness_cost": best_c[1],
        "left_hops": pair_h[0],
        "right_hops": pair_h[1],
        "left_cost": pair_c[0],
        "right_cost": pair_c[1],
    }


def indep_minimal_influence_sets(world, state, target, actions):
    signals = list(world.signal_sites)
    cands = [s for s in signals if s != target]
    kept = []
    kept_sets: List[Tuple[int, ...]] = []
    for k in range(1, len(cands) + 1):
        for J in combinations(cands, k):
            if any(set(prev) <= set(J) for prev in kept_sets):
                continue
            res = indep_influence(world, state, J, target, actions)
            if res is not None:
                kept.append((J, res))
                kept_sets.append(J)
    return kept


def word_cost(world, word: Sequence[str]) -> Optional[int]:
    return indep_word_cost(world, word)


def replay_witness(
    world,
    state,
    J: Sequence[int],
    target: int,
    left_assignment: Dict[int, Any],
    right_assignment: Dict[int, Any],
    word: Sequence[str],
) -> bool:
    """Replay an intervention witness and check locality/executability/difference."""
    label = f"{world.name} J={J} target={target} word={word}"
    jset = set(int(x) for x in J)
    left = {int(k): int(v) for k, v in left_assignment.items()}
    right = {int(k): int(v) for k, v in right_assignment.items()}
    if set(left) - jset or set(right) - jset:
        return False
    # both assignment variants must agree outside J and differ somewhere inside
    s_l = indep_variant_state(world, state, left)
    s_r = indep_variant_state(world, state, right)
    for i in range(world.n):
        if i not in jset and s_l[i] != s_r[i]:
            return False
    if s_l == s_r:
        return False
    cur_l: Optional[Tuple[Any, ...]] = s_l
    cur_r: Optional[Tuple[Any, ...]] = s_r
    for action in word:
        if cur_l is None or cur_r is None:
            return False
        cur_l = indep_raw_apply(world, cur_l, action)
        cur_r = indep_raw_apply(world, cur_r, action)
        if cur_l is None or cur_r is None:
            return False
    if cur_l is None or cur_r is None:
        return False
    return cur_l[target] != cur_r[target]


def assignment_from_json(obj: Dict[str, Any]) -> Dict[int, Any]:
    return {int(k): v for k, v in obj.items()}


def verify_state_reports(ws: Dict[str, Any], results: Dict[str, Any]) -> None:
    lookup = {
        "W1_register_shortcut": ws["W1_register_shortcut"],
        "W2_gated_link": ws["W2_gated_link"],
        "W3_joint_mechanism": ws["W3_joint_mechanism"],
        "W4_direct": ws["direct"],
        "W4_relay": ws["relay"],
        "W5_dead_link": ws["dead"],
        "W5_no_link": ws["nolink"],
    }
    for wname, wrep in results["worlds"].items():
        world = lookup[wname]
        sites = list(world.signal_sites)
        sup = indep_supplied(world)
        sup_d = indep_graph_distances(sites, sup)
        for sname, srep in wrep["states"].items():
            state = tuple(srep["state"])
            act = indep_active(world, state)
            act_d = indep_graph_distances(sites, act)
            check(sorted(tuple(p) for p in srep["supplied_links"]) == list(sup),
                  f"{wname}/{sname}: supplied links mismatch")
            check(sorted(tuple(p) for p in srep["active_links"]) == list(act),
                  f"{wname}/{sname}: active links mismatch")
            for i, u in enumerate(sites):
                for j, v in enumerate(sites):
                    check(srep["supplied_distance_hops"][i][j] == sup_d[u][v],
                          f"{wname}/{sname}: supplied distance mismatch {u}->{v}")
                    check(srep["active_distance_hops"][i][j] == act_d[u][v],
                          f"{wname}/{sname}: active distance mismatch {u}->{v}")
            for tag in ("effective_unrestricted", "effective_frozen"):
                eff = srep.get(tag)
                if eff is None:
                    check(wname in ("W4_direct", "W4_relay", "W5_no_link"),
                          f"{wname}/{sname}: unexpected missing {tag}")
                    continue
                actions = list(eff["actions"])
                for a in actions:
                    check(a in world.events, f"{wname}/{sname}: effective action {a} not raw event")
                # Pairwise distances and witnesses
                computed_pair_links = []
                for u in sites:
                    for v in sites:
                        if u == v:
                            continue
                        res = indep_influence(world, state, (u,), v, actions)
                        hop_saved = eff["distance_hops"][str(u)][str(v)]
                        cost_saved = eff["distance_cost"][str(u)][str(v)]
                        if res is None:
                            check(hop_saved is None and cost_saved is None,
                                  f"{wname}/{sname}/{tag}: expected unreachable {u}->{v}")
                        else:
                            computed_pair_links.append([u, v])
                            check(hop_saved == res["min_hops"],
                                  f"{wname}/{sname}/{tag}: min_hops mismatch {u}->{v}: {hop_saved} vs {res['min_hops']}")
                            check(cost_saved == res["min_cost"],
                                  f"{wname}/{sname}/{tag}: min_cost mismatch {u}->{v}: {cost_saved} vs {res['min_cost']}")
                            wkey = f"{u}->{v}"
                            saved_h = eff["witness_hops"].get(wkey)
                            saved_c = eff["witness_cost"].get(wkey)
                            check(saved_h == list(res["witness_hops"]),
                                  f"{wname}/{sname}/{tag}: witness_hops mismatch {wkey}")
                            check(saved_c == list(res["witness_cost"]),
                                  f"{wname}/{sname}/{tag}: witness_cost mismatch {wkey}")
                            if saved_h is not None:
                                check(len(saved_h) == res["min_hops"],
                                      f"{wname}/{sname}/{tag}: saved hop witness length != min_hops {wkey}")
                                check(replay_witness(world, state, (u,), v, res["left_hops"], res["right_hops"], saved_h),
                                      f"{wname}/{sname}/{tag}: witness_hops replay failed {wkey}")
                            if saved_c is not None:
                                check(word_cost(world, saved_c) == res["min_cost"],
                                      f"{wname}/{sname}/{tag}: saved cost witness cost != min_cost {wkey}")
                                check(replay_witness(world, state, (u,), v, res["left_cost"], res["right_cost"], saved_c),
                                      f"{wname}/{sname}/{tag}: witness_cost replay failed {wkey}")
                check(sorted(computed_pair_links) == sorted(eff["pairwise_links"]),
                      f"{wname}/{sname}/{tag}: pairwise links mismatch")
                # Minimal influence sets for every target
                for v in sites:
                    saved_sets = eff["minimal_influence_sets"].get(str(v), [])
                    computed = indep_minimal_influence_sets(world, state, v, actions)
                    comp_sig = sorted(
                        (tuple(J), res["min_hops"], res["min_cost"]) for J, res in computed
                    )
                    saved_sig = sorted(
                        (tuple(e["J"]), e["min_hops"], e["min_cost"]) for e in saved_sets
                    )
                    check(saved_sig == comp_sig,
                          f"{wname}/{sname}/{tag}: minimal influence sets mismatch target {v}: {saved_sig} vs {comp_sig}")
                    for e, (J, res) in zip(
                        sorted(saved_sets, key=lambda x: (tuple(x["J"]), x["min_hops"], x["min_cost"])),
                        sorted(computed, key=lambda x: (tuple(x[0]), x[1]["min_hops"], x[1]["min_cost"])),
                    ):
                        if tuple(e["J"]) != tuple(J):
                            check(False, f"{wname}/{sname}/{tag}: hyperedge order mismatch")
                            continue
                        if e["witness_hops"] is not None:
                            left_h = assignment_from_json(e["intervention_left_hops"])
                            right_h = assignment_from_json(e["intervention_right_hops"])
                            check(len(e["witness_hops"]) == res["min_hops"],
                                  f"{wname}/{sname}/{tag}: hyperedge hop witness length mismatch target {v}")
                            check(replay_witness(world, state, J, v, left_h, right_h, e["witness_hops"]),
                                  f"{wname}/{sname}/{tag}: hyperedge hop witness replay failed target {v}")
                        if e["witness_cost"] is not None:
                            left_c = assignment_from_json(e["intervention_left_cost"])
                            right_c = assignment_from_json(e["intervention_right_cost"])
                            check(word_cost(world, e["witness_cost"]) == res["min_cost"],
                                  f"{wname}/{sname}/{tag}: hyperedge cost witness cost mismatch target {v}")
                            check(replay_witness(world, state, J, v, left_c, right_c, e["witness_cost"]),
                                  f"{wname}/{sname}/{tag}: hyperedge cost witness replay failed target {v}")


def verify_observer_counterexamples(ws: Dict[str, Any], results: Dict[str, Any]) -> None:
    c = results["counterexamples"]
    direct, relay = ws["direct"], ws["relay"]
    dead, nolink = ws["dead"], ws["nolink"]
    W2 = ws["W2_gated_link"]

    # CE4: direct vs relay
    ce4 = c["CE4_effective_vs_observer_direct_relay"]
    eq, depth, wit, rel = indep_obs_equiv(direct, direct.initial, relay, relay.initial, W4_READ_SITES, W4_OBSERVER_ACTIONS)
    check(eq and wit is None, "CE4: signal observer equivalence expected true")
    check(rel == ce4["observer_equivalence_signal_interface"]["relation_size"] == 4,
          f"CE4: relation size mismatch {rel} vs {ce4['observer_equivalence_signal_interface']['relation_size']}")
    eq2, depth2, wit2, rel2 = indep_obs_equiv(direct, direct.initial, relay, relay.initial, W4_ENRICHED_READ_SITES, W4_OBSERVER_ACTIONS)
    check(not eq2 and depth2 == 1 and wit2 == ("pulse",),
          f"CE4: enriched observer expected depth1 pulse, got eq={eq2} depth={depth2} wit={wit2}")
    check(ce4["enriched_observer_protocol"]["minimal_depth"] == 1
          and ce4["enriched_observer_protocol"]["witness_word"] == ["pulse"], "CE4: saved enriched witness mismatch")
    for w, name in ((direct, "direct"), (relay, "relay")):
        res = indep_influence(w, w.initial, (0,), 2, list(w.events))
        saved = ce4["effective_unrestricted"][f"{name}_distance_hops"]["0"]["2"]
        check(res is not None and res["min_hops"] == saved, f"CE4: {name} effective hop 0->2 mismatch")
    check(ce4["action_realization_costs"]["pulse"] == {"direct": 2, "relay": 3},
          "CE4: pulse realization costs mismatch")
    # witness replay for direct/relay d_eff(0,2)
    for w, name in ((direct, "direct"), (relay, "relay")):
        res = indep_influence(w, w.initial, (0,), 2, list(w.events))
        assert res is not None
        check(replay_witness(w, w.initial, (0,), 2, res["left_hops"], res["right_hops"], res["witness_hops"]),
              f"CE4: {name} effective witness replay failed")

    # CE5: dead supplied link
    ce5 = c["CE5_supplied_vs_observer_dead_link"]
    for reads, key in ((W5_FULL_READ_SITES, "full_reads"), (W5_SIGNAL_READ_SITES, "signal_reads")):
        eq, _, wit, rel = indep_obs_equiv(dead, W5_STATE, nolink, W5_STATE, reads, W5_OBSERVER_ACTIONS)
        check(eq and wit is None, f"CE5: {key} expected equivalent")
        check(rel == ce5["observation_equivalence"][key]["relation_size"],
              f"CE5: {key} relation size mismatch {rel}")
    check(indep_supplied(dead) == ((0, 1),) and indep_supplied(nolink) == (),
          "CE5: supplied links unexpected")
    check(indep_active(dead, W5_STATE) == () and indep_active(nolink, W5_STATE) == (),
          "CE5: active links expected empty")
    check(indep_influence(dead, W5_STATE, (0,), 1, list(dead.events)) is None
          and indep_influence(nolink, W5_STATE, (0,), 1, list(nolink.events)) is None,
          "CE5: effective influence expected absent")

    # CE6: gated-link observer protocol boundaries
    ce6 = c["CE6_observer_protocol_boundaries_gated_link"]
    reads = (1,)
    acts_r = ("pulse0", "clear0", "prop", "consume")
    acts_p = ("pulse0", "clear0", "prop", "consume", "link_on")
    acts_all = ("pulse0", "clear0", "prop", "consume", "link_on", "link_off")
    s_open, s_block = W2_STATES["s_open"], W2_STATES["s_blocked"]
    s_inact, s_dead = W2_STATES["s_inactive"], W2_STATES["s_dead"]
    eqr, _, _, relr = indep_obs_equiv(W2, s_inact, W2, s_block, reads, acts_r)
    check(eqr and relr == ce6["protocol_restricted"]["relation_size"] == 4,
          f"CE6: restricted equivalence/relation mismatch eq={eqr} rel={relr}")
    eqp, depthp, witp, _ = indep_obs_equiv(W2, s_inact, W2, s_block, reads, acts_p)
    check(not eqp and depthp == 2 and witp == ("link_on", "prop"),
          f"CE6: plus expected depth2 ['link_on','prop'], got eq={eqp} depth={depthp} wit={witp}")
    eqd1, _, _, _ = indep_obs_equiv(W2, s_inact, W2, s_block, reads, acts_p, max_depth=1)
    eqd2, depthd2, witd2, _ = indep_obs_equiv(W2, s_inact, W2, s_block, reads, acts_p, max_depth=2)
    check(eqd1 and not eqd2 and depthd2 == 2 and witd2 == ("link_on", "prop"),
          "CE6: depth-capped checks mismatch")
    eqo, deptho, wito, _ = indep_obs_equiv(W2, s_open, W2, s_block, reads, acts_all)
    check(not eqo and deptho == 1 and wito == ("prop",),
          f"CE6: open vs blocked expected depth1 prop, got eq={eqo} depth={deptho} wit={wito}")
    t_open = indep_trace(W2, s_open, ("prop",), reads)
    t_block = indep_trace(W2, s_block, ("prop",), reads)
    check(t_open != t_block, "CE6: open/blocked prop traces expected different")
    check(ce6["open_vs_blocked_all_actions"]["trace_open_after_prop"] == [
        ["obs", [0]], ["obs", [0]]], "CE6: saved open trace mismatch")
    check(ce6["open_vs_blocked_all_actions"]["trace_blocked_after_prop"] == [
        ["obs", [0]], ["disabled", "prop"]], "CE6: saved blocked trace mismatch")
    eqreg, depthreg, witreg, _ = indep_obs_equiv(W2, s_block, W2, s_dead, (2,), ())
    check(not eqreg and depthreg == 0 and witreg == (),
          f"CE6: register-read blocked vs dead expected depth0 mismatch, got eq={eqreg} depth={depthreg}")
    regsaved = ce6["register_read_check_blocked_vs_dead"]
    check(regsaved["equivalent"] is False and regsaved["minimal_depth"] == 0
          and regsaved["left_initial_observation"] == [1]
          and regsaved["right_initial_observation"] == [0],
          "CE6: saved register-read check mismatch")
    check(indep_active(W2, s_block) != indep_active(W2, s_dead), "CE6: blocked/dead active expected different")
    check(indep_influence(W2, s_block, (0,), 1, list(W2.events)) is None
          and indep_influence(W2, s_dead, (0,), 1, list(W2.events)) is None,
          "CE6: blocked/dead effective pairwise expected both absent")
    # effective distances behind the boundary
    check(indep_influence(W2, s_inact, (0,), 1, list(W2.events))["min_hops"] == 2,
          "CE6: s_inactive effective hops expected 2")
    check(indep_influence(W2, s_block, (0,), 1, list(W2.events)) is None,
          "CE6: s_blocked effective influence expected none")
    # recovery classes independently
    for acts, key in ((acts_r, "recovery_profile_restricted"), (acts_p, "recovery_profile_plus_link_on")):
        cands = [("s_open", s_open), ("s_blocked", s_block), ("s_inactive", s_inact), ("s_dead", s_dead)]
        classes = []
        remaining = list(cands)
        while remaining:
            lbl0, st0 = remaining[0]
            cls = [lbl0]
            rest = []
            for lbl1, st1 in remaining[1:]:
                e, _, _, _ = indep_obs_equiv(W2, st0, W2, st1, reads, acts)
                if e:
                    cls.append(lbl1)
                else:
                    rest.append((lbl1, st1))
            classes.append(sorted(cls))
            remaining = rest
        saved_classes = sorted([sorted(cl) for cl in ce6[key]["equivalence_classes"]])
        check(sorted(classes) == saved_classes,
              f"CE6: {key} classes mismatch {classes} vs {saved_classes}")

    # CE7/CE8 quick numeric checks
    W1 = ws["W1_register_shortcut"]
    ce7 = c["CE7_schedule_protocol_sensitivity"]
    frz = list(frozen_actions(W1))
    ef_u = {}
    ef_f = {}
    for u in W1.signal_sites:
        for v in W1.signal_sites:
            if u == v:
                continue
            ru = indep_influence(W1, W1_STATES["s_asym"], (u,), v, list(W1.events))
            rf = indep_influence(W1, W1_STATES["s_asym"], (u,), v, frz)
            ef_u[(u, v)] = None if ru is None else ru["min_hops"]
            ef_f[(u, v)] = None if rf is None else rf["min_hops"]
    check(ef_u[(1, 2)] == 2 and ef_f[(1, 2)] is None, "CE7: 1->2 schedule sensitivity mismatch")
    check(ce7["unrestricted_effective_hops_1_2"] == 2 and ce7["frozen_effective_hops_1_2"] is None,
          "CE7: saved 1->2 values mismatch")
    ce8 = c["CE8_cost_vs_hop_process_measure"]
    st_short = W1_STATES["s_shortcut"]
    ru = indep_influence(W1, st_short, (0,), 2, list(W1.events))
    check(ru is not None and ru["min_hops"] == 1 and ru["min_cost"] == 2,
          "CE8: W1 s_shortcut hop/cost mismatch")
    check(ce8["effective_hop_distance_0_2"] == 1 and ce8["effective_cost_distance_0_2"] == 2,
          "CE8: saved hop/cost mismatch")
    check(replay_witness(W1, st_short, (0,), 2, ru["left_hops"], ru["right_hops"], ru["witness_hops"]),
          "CE8: hop witness replay failed")
    check(replay_witness(W1, st_short, (0,), 2, ru["left_cost"], ru["right_cost"], ru["witness_cost"]),
          "CE8: cost witness replay failed")


def verify_relabeling(ws: Dict[str, Any], results: Dict[str, Any]) -> None:
    ce9 = results["counterexamples"]["CE9_representation_relabeling_invariance"]
    W1 = ws["W1_register_shortcut"]
    perm = tuple(ce9["site_permutation_old_to_new"])
    W1r = relabel_world(W1, perm)
    check(sorted(indep_supplied(W1r)) == sorted((perm[u], perm[v]) for u, v in indep_supplied(W1)),
          "CE9: supplied links not conjugate")
    frz1 = list(frozen_actions(W1))
    frzr = list(frozen_actions(W1r))
    for sname, st in W1_STATES.items():
        st_r = permute_state(st, perm)
        check(tuple(ce9["per_state"][sname]["mapped_state"]) == st_r,
              f"CE9: mapped state mismatch {sname}")
        act1 = {(perm[u], perm[v]) for u, v in indep_active(W1, st)}
        actr = set(indep_active(W1r, st_r))
        check(act1 == actr, f"CE9: active links not conjugate {sname}")
        for actions1, actionsr, tag in ((list(W1.events), list(W1r.events), "unrestricted"),
                                        (frz1, frzr, "frozen")):
            for u in W1.signal_sites:
                for v in W1.signal_sites:
                    if u == v:
                        continue
                    r1 = indep_influence(W1, st, (u,), v, actions1)
                    rr = indep_influence(W1r, st_r, (perm[u],), perm[v], actionsr)
                    h1 = None if r1 is None else r1["min_hops"]
                    hr = None if rr is None else rr["min_hops"]
                    c1 = None if r1 is None else r1["min_cost"]
                    cr = None if rr is None else rr["min_cost"]
                    check(h1 == hr, f"CE9: {sname}/{tag} hop conjugate mismatch {u}->{v}: {h1} vs {hr}")
                    check(c1 == cr, f"CE9: {sname}/{tag} cost conjugate mismatch {u}->{v}: {c1} vs {cr}")
    check(ce9["all_state_layer_metrics_conjugate"] is True, "CE9: saved invariance flag false")


def verify_summary(ws: Dict[str, Any], results: Dict[str, Any]) -> None:
    summary = results["summary"]
    W1 = ws["W1_register_shortcut"]
    W2 = ws["W2_gated_link"]
    W3 = ws["W3_joint_mechanism"]
    direct, relay, dead, nolink = ws["direct"], ws["relay"], ws["dead"], ws["nolink"]
    k = summary["key_exact_facts"]
    check(summary["num_worlds"] == 7, "summary num_worlds mismatch")
    check(summary["num_state_layer_reports"] == 13, "summary report count mismatch")
    check(k["W1_supplied_links"] == 3, "summary W1 supplied links mismatch")
    check(k["W1_s_empty_active_links"] == 0, "summary W1 empty active mismatch")
    check(k["W1_s_chain_active_hops_0_2"] == 2, "summary W1 chain hop mismatch")
    check(k["W2_open_vs_blocked_active_links_equal"] is True, "summary W2 active equality mismatch")
    check(k["W2_open_eff_hops_0_1"] == 1, "summary W2 open eff mismatch")
    check(k["W2_blocked_eff_hops_0_1"] is None, "summary W2 blocked eff mismatch")
    check(k["W3_pairwise_effective_links"] == [], "summary W3 pairwise mismatch")
    check(len(k["W3_minimal_influence_sets_target2"]) == 1
          and k["W3_minimal_influence_sets_target2"][0]["J"] == [0, 1],
          "summary W3 hyperedge mismatch")
    eq, _, _, rel = indep_obs_equiv(direct, direct.initial, relay, relay.initial, W4_READ_SITES, W4_OBSERVER_ACTIONS)
    check(eq and k["W4_signal_equivalence_relation_size"] == rel == 4,
          "summary W4 relation size mismatch")
    check(k["W4_direct_eff_hops_0_2"] == 1 and k["W4_relay_eff_hops_0_2"] == 2,
          "summary W4 effective hop mismatch")
    eq5, _, _, _ = indep_obs_equiv(dead, W5_STATE, nolink, W5_STATE, W5_FULL_READ_SITES, W5_OBSERVER_ACTIONS)
    check(eq5 and k["W5_full_observer_equivalence"] is True, "summary W5 equivalence mismatch")


def main() -> int:
    results = load_results()
    ws = build_all()
    verify_state_reports(ws, results)
    verify_observer_counterexamples(ws, results)
    verify_relabeling(ws, results)
    verify_summary(ws, results)
    if ERRORS:
        print(f"FAIL {len(ERRORS)} errors out of {CHECKS} checks")
        for e in ERRORS[:30]:
            print(" -", e)
        return 1
    print(f"PASS {CHECKS} independent checks, 0 errors")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
