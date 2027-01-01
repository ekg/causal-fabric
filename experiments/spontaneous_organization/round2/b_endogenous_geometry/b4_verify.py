#!/usr/bin/env python3
"""Independent verification of b4_results.json.

Re-implements the B4 local-event semantics, graph predicates, exact
architecture enumeration, n=4 constructive BFS, witness replay, executable
conduct-only operational accessibility BFS (separate from potential/active
graph hop metrics), and full-alphabet prevented/removed control replay from
scratch without importing b4_core.  Prints PASS/FAIL, writes
b4_verification.json, and exits nonzero on any mismatch.
"""
from __future__ import annotations

import hashlib
import json
import sys
from collections import deque
from fractions import Fraction
from itertools import combinations, permutations
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "b4_results.json"

checks = 0
errors: List[str] = []

ALL_KINDS = ("seed", "form", "renew", "decay_edge", "decay_node", "conduct")
CONSTRUCTIVE_KINDS = ("seed", "form", "renew", "conduct")
PHASE_INITIAL = "initial_empty_history"
PHASE_POST = "post_first_event"


def check(cond: bool, msg: str) -> None:
    global checks
    checks += 1
    if not cond:
        errors.append(msg)


def norm(edges):
    return tuple(sorted((u, v) if u < v else (v, u) for u, v in edges))


def edges_for(name: str):
    if name.startswith("ring"):
        n = int(name[4:])
        return n, norm([(i, (i + 1) % n) for i in range(n)])
    if name == "grid2x3":
        idx = lambda r, c: r * 3 + c
        es = []
        for r in range(2):
            for c in range(3):
                if c + 1 < 3:
                    es.append((idx(r, c), idx(r, c + 1)))
                if r + 1 < 2:
                    es.append((idx(r, c), idx(r + 1, c)))
        return 6, norm(es)
    if name.startswith("star"):
        n = int(name[4:])
        return n, norm([(0, i) for i in range(1, n)])
    if name.startswith("complete"):
        n = int(name[8:])
        return n, norm([(i, j) for i in range(n) for j in range(i + 1, n)])
    raise ValueError(name)


def split_action(name: str):
    for pref in ("decay_node_", "decay_edge_"):
        if name.startswith(pref):
            return pref[:-1], name[len(pref):]
    return name.split("_", 1)


def apply_event(
    state,
    name: str,
    n: int,
    edges,
    first_distinction_available: bool = False,
) -> Optional[Tuple[int, ...]]:
    kind, rest = split_action(name)
    vals = list(state)
    E = len(edges)
    if kind in ("seed", "decay_node"):
        i = int(rest)
        if kind == "seed":
            # First-distinction-only: seed requires the empty-history phase and
            # the all-zero initial state (sites and edge lifetimes all zero).
            if not first_distinction_available or any(state):
                return None
            vals[i] = 1
        else:
            if state[i] != 1:
                return None
            vals[i] = 0
    elif kind in ("form", "renew", "decay_edge"):
        u, v = int(rest[0]), int(rest[1])
        k = edges.index((min(u, v), max(u, v)))
        u, v = edges[k]
        life = state[n + k]
        if kind == "form":
            if not (life == 0 and state[u] + state[v] == 1):
                return None
            vals[n + k] = 1
        elif kind == "renew":
            if not (0 < life < 2 and state[u] == 1 and state[v] == 1):
                return None
            vals[n + k] = 2
        else:
            if not (life > 0):
                return None
            vals[n + k] = life - 1
    elif kind == "conduct":
        src_s, dst_s = rest.split("_to_")
        src, dst = int(src_s), int(dst_s)
        k = edges.index((min(src, dst), max(src, dst)))
        if not (state[src] == 1 and state[dst] == 0 and state[n + k] > 0):
            return None
        vals[dst] = 1
    else:
        raise ValueError(name)
    return tuple(vals)


def replay_full(actions: Sequence[str], n: int, edges, start=None, phase=None):
    """Independent replay with explicit history phase.

    A fresh replay (``start=None``) defaults to ``PHASE_INITIAL``; any supplied
    start state is a continuation in ``PHASE_POST`` and never restores
    first-distinction permission merely because it equals all-zero.  An
    explicit ``PHASE_INITIAL`` with a supplied start is rejected.
    """
    zero = (0,) * (n + len(edges))
    if start is None:
        s = zero
        if phase is None:
            start_phase = PHASE_INITIAL
        else:
            if phase not in (PHASE_INITIAL, PHASE_POST):
                raise ValueError(f"unknown history phase {phase!r}")
            start_phase = phase
    else:
        if phase not in (None, PHASE_POST):
            raise ValueError(
                "a supplied start state is a continuation and cannot restore "
                "the initial empty-history phase"
            )
        s = tuple(start)
        start_phase = PHASE_POST
    first_distinction_available = start_phase == PHASE_INITIAL
    if first_distinction_available and s != zero:
        raise ValueError(
            "first_distinction_available=True requires the all-zero initial state"
        )
    phase_now = start_phase
    counts: Dict[str, int] = {}
    for a in actions:
        ns = apply_event(
            s, a, n, edges,
            first_distinction_available=first_distinction_available,
        )
        if ns is None:
            return None, counts, start_phase, phase_now
        # one-site write: exactly one or zero changed, and identify site from action
        changed = [j for j in range(len(s)) if s[j] != ns[j]]
        kind, rest = split_action(a)
        if kind in ("seed", "decay_node"):
            w = int(rest)
        elif kind in ("form", "renew", "decay_edge"):
            u, v = int(rest[0]), int(rest[1])
            w = n + edges.index((min(u, v), max(u, v)))
        else:
            w = int(rest.split("_to_")[1])
        if any(j != w for j in changed):
            return None, counts, start_phase, phase_now
        counts[kind] = counts.get(kind, 0) + 1
        s = ns
        first_distinction_available = False
        phase_now = PHASE_POST
    return s, counts, start_phase, phase_now


def replay(actions: Sequence[str], n: int, edges, start=None, phase=None):
    s, counts, _, _ = replay_full(
        actions, n, edges, start=start, phase=phase
    )
    return s, counts


def active_sites(s, n):
    return [i for i in range(n) if s[i] == 1]


def candidate_event_names(n, edges):
    names = []
    for i in range(n):
        names.append(f"seed_{i}")
        names.append(f"decay_node_{i}")
    for u, v in edges:
        names.append(f"form_{u}{v}")
        names.append(f"renew_{u}{v}")
        names.append(f"decay_edge_{u}{v}")
        names.append(f"conduct_{u}_to_{v}")
        names.append(f"conduct_{v}_to_{u}")
    return names


def enabled_event_names(
    state, n, edges, first_distinction_available: bool = False
):
    return [
        name
        for name in candidate_event_names(n, edges)
        if apply_event(
            state, name, n, edges,
            first_distinction_available=first_distinction_available,
        ) is not None
    ]


def potential_hop(n, edges, src, dst):
    if src == dst:
        return 0
    adj = {i: [] for i in range(n)}
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    dist = {src: 0}
    q = deque([src])
    while q:
        u = q.popleft()
        for w in adj[u]:
            if w not in dist:
                dist[w] = dist[u] + 1
                q.append(w)
    return dist.get(dst)


def active_hop(state, n, edges, src, dst):
    if src == dst:
        return 0
    adj = {i: [] for i in range(n)}
    for k, (u, v) in enumerate(edges):
        if state[n + k] > 0:
            adj[u].append(v)
            adj[v].append(u)
    dist = {src: 0}
    q = deque([src])
    while q:
        u = q.popleft()
        for w in adj[u]:
            if w not in dist:
                dist[w] = dist[u] + 1
                q.append(w)
    return dist.get(dst)


def active_causal_closure(state, n, edges, src, active_set):
    if src not in active_set:
        return set()
    adj = {i: [] for i in range(n)}
    for k, (u, v) in enumerate(edges):
        if state[n + k] > 0:
            adj[u].append(v)
            adj[v].append(u)
    seen = {src}
    stack = [src]
    while stack:
        u = stack.pop()
        for w in adj[u]:
            if w in active_set and w not in seen:
                seen.add(w)
                stack.append(w)
    return seen


def op_access(state, n, edges, src, dst):
    """Independent exact BFS over executable conduct-only histories."""
    enabled_start = [
        name for name in enabled_event_names(state, n, edges)
        if name.startswith("conduct_")
    ]
    out = {
        "enabled_conduct_event_count_at_state": len(enabled_start),
        "enabled_conduct_actions_at_state": sorted(enabled_start),
        "minimum_conduct_events": None,
        "requires_conduct_event": None,
        "witness_actions": [],
        "active_pathway_graph_hop_distance": active_hop(state, n, edges, src, dst),
        "potential_graph_hop_distance": potential_hop(n, edges, src, dst),
    }
    if state[src] != 1:
        return out
    active0 = frozenset(active_sites(state, n))
    closure0 = active_causal_closure(state, n, edges, src, active0)
    if dst in closure0:
        out["minimum_conduct_events"] = 0
        out["requires_conduct_event"] = False
        return out
    seen = {active0}
    q = deque([(active0, [])])
    while q:
        aset, witness = q.popleft()
        base = tuple(1 if i in aset else 0 for i in range(n)) + tuple(state[n:])
        closure = active_causal_closure(base, n, edges, src, aset)
        for k, (u, v) in enumerate(edges):
            if state[n + k] == 0:
                continue
            if u in closure and v not in aset:
                target = v
                name = f"conduct_{u}_to_{v}"
            elif v in closure and u not in aset:
                target = u
                name = f"conduct_{v}_to_{u}"
            else:
                continue
            if apply_event(base, name, n, edges) is None:
                continue
            naset = aset | {target}
            if naset in seen:
                continue
            seen.add(naset)
            nw = witness + [name]
            nbase = tuple(1 if i in naset else 0 for i in range(n)) + tuple(state[n:])
            nclosure = active_causal_closure(nbase, n, edges, src, naset)
            if dst in nclosure:
                out["minimum_conduct_events"] = len(nw)
                out["requires_conduct_event"] = True
                out["witness_actions"] = nw
                return out
            q.append((naset, nw))
    return out


def active_edges(s, n, edges):
    return [k for k in range(len(edges)) if s[n + k] > 0]


def connected_spanning(n, edges, es):
    adj = {i: [] for i in range(n)}
    for k in es:
        u, v = edges[k]
        adj[u].append(v)
        adj[v].append(u)
    seen = {0}
    st = [0]
    while st:
        u = st.pop()
        for w in adj[u]:
            if w not in seen:
                seen.add(w)
                st.append(w)
    return len(seen) == n


def closed(s, n, edges):
    A = active_sites(s, n)
    if len(A) < 2:
        return False
    es = active_edges(s, n, edges)
    for k in es:
        u, v = edges[k]
        if s[u] != 1 or s[v] != 1:
            return False
    # connectivity on A
    adj = {i: [] for i in A}
    for k in es:
        u, v = edges[k]
        adj[u].append(v)
        adj[v].append(u)
    seen = {A[0]}
    st = [A[0]]
    while st:
        u = st.pop()
        for w in adj[u]:
            if w not in seen:
                seen.add(w)
                st.append(w)
    return len(seen) == len(A)


def renewed(s, n, edges):
    if not closed(s, n, edges):
        return False
    return all(s[n + k] in (0, 2) for k in range(len(edges)))


def metrics_and_bridges(n, edges, es):
    adj = {i: [] for i in range(n)}
    for k in es:
        u, v = edges[k]
        adj[u].append(v)
        adj[v].append(u)
    total = 0
    diam = 0
    for s in range(n):
        d = {s: 0}
        q = deque([s])
        while q:
            u = q.popleft()
            for w in adj[u]:
                if w not in d:
                    d[w] = d[u] + 1
                    q.append(w)
        if len(d) != n:
            return None
        for t in range(n):
            if s < t:
                total += d[t]
                diam = max(diam, d[t])
    bridges = 0
    for k in es:
        rest = tuple(x for x in es if x != k)
        if not connected_spanning(n, edges, rest):
            bridges += 1
    return diam, total, bridges


def architecture_records(n, edges):
    E = len(edges)
    recs = []
    for k in range(n - 1, E + 1):
        for es in combinations(range(E), k):
            if not connected_spanning(n, edges, es):
                continue
            d = metrics_and_bridges(n, edges, es)
            recs.append((es, k, d[0], d[1], d[2]))
    return recs


def aut_count(n, edges):
    eset = set(edges)
    cnt = 0
    for p in permutations(range(n)):
        ok = True
        for u, v in edges:
            a, b = p[u], p[v]
            if a > b:
                a, b = b, a
            if (a, b) not in eset:
                ok = False
                break
        if ok:
            cnt += 1
    return cnt


def reachable_withheld(zero, n, edges, withheld, budget):
    withheld = set(withheld)
    start_node = (zero, True)
    node_dist = {start_node: 0}
    q = deque([start_node])
    withheld_obs = 0
    states_with = 0
    while q:
        s, first_phase = q.popleft()
        d = node_dist[(s, first_phase)]
        full = enabled_event_names(
            s, n, edges, first_distinction_available=first_phase
        )
        wh = [a for a in full if split_action(a)[0] in withheld]
        withheld_obs += len(wh)
        if wh:
            states_with += 1
        if d >= budget:
            continue
        for a in full:
            if split_action(a)[0] in withheld:
                continue
            ns = apply_event(
                s, a, n, edges,
                first_distinction_available=first_phase,
            )
            node = (ns, False)
            if ns is not None and node not in node_dist:
                node_dist[node] = d + 1
                q.append(node)
    unique_states = {s for s, _ in node_dist}
    extinct_after = any(s == zero and not first_phase for s, first_phase in node_dist)
    return (
        unique_states,
        len(node_dist),
        extinct_after,
        withheld_obs,
        states_with,
    )


def verify() -> None:
    data = json.loads(RESULTS.read_text())
    check(data["model"]["event_alphabet"] == list(ALL_KINDS),
          "model: full declared event alphabet")
    check(
        "first_distinction_rule" in data["model"]
        and "no global reseeding after extinction"
        in data["model"]["first_distinction_rule"]
        and "explicit history phase"
        in data["model"]["first_distinction_rule"]
        and "supplied state" in data["model"]["first_distinction_rule"],
        "model: first-distinction-only no-reseeding rule declared",
    )
    check(
        "history_phase_tracking" in data["model"]
        and "initial_empty_history" in data["model"]["history_phase_tracking"]
        and "post_first_event" in data["model"]["history_phase_tracking"]
        and "never restore" in data["model"]["history_phase_tracking"],
        "model: explicit history-phase tracking declared",
    )
    check(
        "empty event history" in data["model"]["event_kinds"]["seed"],
        "model: seed event description is first-distinction-only",
    )
    check("metric_layers" in data["model"]
          and "realized_execution" in data["model"]["metric_layers"],
          "model: metric layers declared")
    topo_reports = data["topology_reports"]
    all_records = {}
    for name, rep in topo_reports.items():
        n, edges = edges_for(name)
        inv = data["topologies"][name]
        check(inv["n"] == n, f"{name}: n")
        check(inv["potential_edge_count"] == len(edges), f"{name}: edge count")
        check(inv.get("potential_metric_layer")
              == "declared_potential_graph_hop_metric_not_realized_execution",
              f"{name}: potential metric layer label")
        recs = architecture_records(n, edges)
        all_records[name] = recs
        # topology invariants from full graph
        d, total, br = metrics_and_bridges(n, edges, tuple(range(len(edges))))
        check(inv["potential_diameter"] == d, f"{name}: potential diameter")
        check(inv["potential_pair_distance_sum"] == total, f"{name}: potential pair sum")
        check(inv["potential_bridges"] == br, f"{name}: potential bridges")
        check(inv["automorphism_count"] == aut_count(n, edges), f"{name}: automorphism count")

        # budget table recomputation
        for B in (3, 4, 11, 16, 18, 20, 21, 36):
            for mode in ("closed", "renewed"):
                r = rep["budget_table"][str(B)][mode]
                maxe = B - n if mode == "closed" else (B - n) // 2
                sel = [x for x in recs if x[1] <= maxe]
                if not sel:
                    check(r["architecture_count"] == 0, f"{name} B{B} {mode}: empty")
                    continue
                check(r["architecture_count"] == len(sel), f"{name} B{B} {mode}: count")
                check(r["min_diameter"] == min(x[2] for x in sel), f"{name} B{B} {mode}: min diam")
                check(r["max_diameter"] == max(x[2] for x in sel), f"{name} B{B} {mode}: max diam")
                check(r["min_pair_distance_sum"] == min(x[3] for x in sel), f"{name} B{B} {mode}: min pair")
                check(r["max_pair_distance_sum"] == max(x[3] for x in sel), f"{name} B{B} {mode}: max pair")
                check(r["bridge_free_architecture_count"] == sum(1 for x in sel if x[4] == 0),
                      f"{name} B{B} {mode}: bridge free")
                check(r["diameter_le_2_count"] == sum(1 for x in sel if x[2] <= 2),
                      f"{name} B{B} {mode}: diam<=2")
                check(r["max_edges"] == max(x[1] for x in sel), f"{name} B{B} {mode}: max edges")
                check(r["full_potential_architecture_included"] == any(x[1] == len(edges) for x in sel),
                      f"{name} B{B} {mode}: full potential")
                check(r["diameter_metric_layer"]
                      == "realized_active_pathway_graph_hop_metric_not_executable_cost",
                      f"{name} B{B} {mode}: diameter metric layer")
                check(r["full_support_enabled_conduct_event_count"] == 0,
                      f"{name} B{B} {mode}: full-support zero conducts")

        # witness replay: orbit witnesses
        for ow in rep["orbit_witnesses"]:
            s, counts = replay(ow["history_actions"], n, edges)
            check(s is not None, f"{name}: orbit witness replay")
            if s:
                check(closed(s, n, edges) and renewed(s, n, edges), f"{name}: orbit final predicates")
                check(len(ow["history_actions"]) == ow["full_events"], f"{name}: orbit full events")
                check(counts.get("seed", 0) == 1 and counts.get("form", 0) == ow["tree_edge_count"]
                      and counts.get("renew", 0) == ow["tree_edge_count"]
                      and counts.get("conduct", 0) == n - 1, f"{name}: orbit accounting")
                check(ow["final_enabled_conduct_event_count"] == 0,
                      f"{name}: orbit final zero conducts")
        # full potential witness
        fw = rep["full_potential_witness"]
        s, counts = replay(fw["history_actions"], n, edges)
        check(s is not None and closed(s, n, edges) and renewed(s, n, edges),
              f"{name}: full potential final")
        check(len(fw["history_actions"]) == n + 2 * len(edges) == fw["full_events"],
              f"{name}: full potential cost")
        check(fw["final_enabled_conduct_event_count"] == 0,
              f"{name}: full potential zero conducts")
        # matched budget witness records and histories
        for B in ("16", "20"):
            kw = rep["key_matched_budget_witnesses"][B]
            sel = [x for x in recs if x[1] <= (int(B) - n) // 2]
            check(kw["renewed_architecture_count"] == len(sel), f"{name} B{B}: key count")
            check(kw["min_diameter"] == min(x[2] for x in sel), f"{name} B{B}: key min diam")
            both = [x for x in sel if x[2] <= 2 and x[4] == 0]
            check(kw["diameter_le2_and_bridge_free_count"] == len(both), f"{name} B{B}: both count")
            for key in ("min_diameter_witness", "best_bridge_free_witness",
                        "diameter_le2_and_bridge_free_witness"):
                w = kw.get(key)
                if w is None:
                    continue
                s, counts = replay(w["history_actions"], n, edges)
                check(s is not None and closed(s, n, edges) and renewed(s, n, edges),
                      f"{name} B{B} {key}: replay")
                check(len(w["history_actions"]) == n + 2 * len(w["edge_indices"]) == w["full_events"],
                      f"{name} B{B} {key}: cost")
                check(w["diameter"] == metrics_and_bridges(n, edges, tuple(w["edge_indices"]))[0],
                      f"{name} B{B} {key}: diameter")
                check(w["bridge_count"] == metrics_and_bridges(n, edges, tuple(w["edge_indices"]))[2],
                      f"{name} B{B} {key}: bridges")
                check(w["diameter_metric_layer"]
                      == "realized_active_pathway_graph_hop_metric_not_executable_cost",
                      f"{name} B{B} {key}: diameter layer")
                check(w["final_enabled_conduct_event_count"] == 0,
                      f"{name} B{B} {key}: zero final conducts")

        # propagation toggle witness: separate graph hops from executable conducts
        def compare_acc(acc, st, src, dst, tag):
            exp = op_access(st, n, edges, src, dst)
            for key in (
                "enabled_conduct_event_count_at_state",
                "minimum_conduct_events",
                "requires_conduct_event",
                "active_pathway_graph_hop_distance",
                "potential_graph_hop_distance",
            ):
                check(acc[key] == exp[key], f"{name}: {tag} {key}")
            check(
                sorted(acc["enabled_conduct_actions_at_state"])
                == exp["enabled_conduct_actions_at_state"],
                f"{name}: {tag} enabled conduct list",
            )
            check(acc["witness_actions"] == exp["witness_actions"],
                  f"{name}: {tag} witness")
            if exp["minimum_conduct_events"]:
                cur = st
                for a in acc["witness_actions"]:
                    nxt = apply_event(cur, a, n, edges)
                    check(nxt is not None, f"{name}: {tag} witness action enabled")
                    if nxt is None:
                        break
                    cur = nxt
                check(cur[dst] == 1, f"{name}: {tag} witness activates dst")

        pt = rep["propagation_toggle"]
        u, v = pt["witness_edge"]
        on_s = tuple(pt["state_with_pathway"])
        off_s = tuple(pt["state_without_pathway"])
        decay_s = tuple(pt["after_decay_state"])
        check(apply_event(on_s, pt["conduct_action"], n, edges) is not None,
              f"{name}: conduct enabled with pathway")
        check(apply_event(off_s, pt["conduct_action"], n, edges) is None,
              f"{name}: conduct disabled without pathway")
        check(pt["conduct_enabled_with_pathway"] is True, f"{name}: on flag")
        check(pt["conduct_enabled_without_pathway"] is False, f"{name}: off flag")
        check(pt["conduct_enabled_after_decay"] is False, f"{name}: decay flag")
        compare_acc(pt["accessibility_with_pathway"], on_s, u, v, "on acc")
        compare_acc(pt["accessibility_without_pathway"], off_s, u, v, "off acc")
        compare_acc(pt["accessibility_after_decay"], decay_s, u, v, "decay acc")
        pair_l1 = tuple(pt["pair_lifetime1_state"])
        pair_l2 = tuple(pt["pair_lifetime1_renewed_state"])
        pair_l1_decay = tuple(pt["unrenewed_pair_after_one_decay"])
        pair_l2_decay = tuple(pt["renewed_pair_after_one_decay"])
        compare_acc(pt["pair_lifetime1_accessibility"], pair_l1, u, v, "pair l1 acc")
        compare_acc(pt["pair_renewed_lifetime2_accessibility"], pair_l2, u, v, "pair l2 acc")
        compare_acc(
            pt["renewed_pair_after_one_decay_accessibility"],
            pair_l2_decay, u, v, "pair l2 decay acc",
        )
        compare_acc(
            pt["unrenewed_pair_after_one_decay_accessibility"],
            pair_l1_decay, u, v, "pair l1 decay acc",
        )
        check(pt["pair_lifetime1_can_renew"] is True, f"{name}: pair can renew")
        check(pt["renewed_pair_after_one_decay_closed"] is True,
              f"{name}: renewed survives one decay")
        check(pt["unrenewed_pair_after_one_decay_closed"] is False,
              f"{name}: unrenewed loses pathway")
        for tag, state_key, acc_key in (
            ("intact deact", "pair_lifetime1_after_target_deactivated_state",
             "pair_lifetime1_after_target_deactivated_accessibility"),
            ("renewed deact", "pair_renewed_after_target_deactivated_state",
             "pair_renewed_after_target_deactivated_accessibility"),
            ("unrenewed deact", "unrenewed_after_target_deactivated_state",
             "unrenewed_after_target_deactivated_accessibility"),
        ):
            dst_state = tuple(pt[state_key])
            compare_acc(pt[acc_key], dst_state, u, v, tag)
        check(pt["all_edges_toggle_verified"] is True, f"{name}: all edges toggle")
        independent_toggle_ok = True
        for kk, (ea, eb) in enumerate(edges):
            for src, dst in ((ea, eb), (eb, ea)):
                s_on = [0] * (n + len(edges)); s_on[src] = 1; s_on[n + kk] = 1
                s_off = [0] * (n + len(edges)); s_off[src] = 1; s_off[n + kk] = 0
                a_on = op_access(tuple(s_on), n, edges, src, dst)
                a_off = op_access(tuple(s_off), n, edges, src, dst)
                if not (
                    a_on["enabled_conduct_event_count_at_state"] == 1
                    and a_on["minimum_conduct_events"] == 1
                    and a_on["witness_actions"] == [f"conduct_{src}_to_{dst}"]
                    and a_on["active_pathway_graph_hop_distance"] == 1
                    and a_off["enabled_conduct_event_count_at_state"] == 0
                    and a_off["minimum_conduct_events"] is None
                    and a_off["active_pathway_graph_hop_distance"] is None
                    and a_on["potential_graph_hop_distance"] == 1
                    and a_off["potential_graph_hop_distance"] == 1
                ):
                    independent_toggle_ok = False
        check(independent_toggle_ok, f"{name}: independent all-edges toggle")

        # prevented controls: full alphabet, counterfactual withheld histories
        pc = rep["prevented_controls"]
        zero = (0,) * (n + len(edges))
        check(pc["event_alphabet"] == list(ALL_KINDS), f"{name}: prevented full alphabet")
        full_zero = enabled_event_names(
            zero, n, edges, first_distinction_available=True
        )
        check(len(enabled_event_names(zero, n, edges)) == 0,
              f"{name}: ongoing-phase all-zero enables nothing")
        zero_counts = {k: 0 for k in ALL_KINDS}
        for a in full_zero:
            zero_counts[split_action(a)[0]] += 1
        zero_pos = {k: c for k, c in zero_counts.items() if c > 0}
        fz = pc["full_alphabet_at_zero"]
        check(fz["enabled_action_count"] == len(full_zero), f"{name}: zero enabled total")
        check(fz["enabled_counts_by_kind"] == zero_pos, f"{name}: zero enabled counts")
        check(fz["enabled_seed_count"] == zero_counts["seed"] == n,
              f"{name}: zero seed count n")
        check(fz["enabled_non_seed_count"] == 0, f"{name}: zero non-seed count")
        check(fz["enabled_kinds_with_positive_count"] == ["seed"],
              f"{name}: zero enabled kinds")
        sa = pc["single_active_full_alphabet"]
        check(len(sa["per_site"]) == n, f"{name}: single active per-site count")
        form_counts = []
        for i, rec in enumerate(sa["per_site"]):
            single = [0] * (n + len(edges)); single[i] = 1
            single = tuple(single)
            names = enabled_event_names(single, n, edges)
            by_kind = {k: 0 for k in ALL_KINDS}
            for a in names:
                by_kind[split_action(a)[0]] += 1
            pos = {k: c for k, c in by_kind.items() if c > 0}
            check(rec["site"] == i, f"{name}: single active site index {i}")
            check(tuple(rec["state"]) == single, f"{name}: single active state {i}")
            check(rec["enabled_action_count"] == len(names),
                  f"{name}: single active enabled total {i}")
            check(rec["enabled_counts_by_kind"] == pos,
                  f"{name}: single active enabled counts {i}")
            deg = sum(1 for a, b in edges if a == i or b == i)
            check(by_kind["form"] == deg, f"{name}: form count degree {i}")
            check(by_kind["decay_node"] == 1, f"{name}: decay_node count {i}")
            check(by_kind["conduct"] == 0, f"{name}: conduct count {i}")
            form_counts.append(by_kind["form"])
        check(sa["form_enabled_count_by_site"] == form_counts,
              f"{name}: form counts by site")
        check(sa["decay_node_enabled_count_by_site"] == [1] * n,
              f"{name}: decay_node counts")
        check(sa["conduct_enabled_count_by_site"] == [0] * n,
              f"{name}: conduct counts")
        check(sa["min_form_enabled_count"] == min(form_counts)
              and sa["max_form_enabled_count"] == max(form_counts),
              f"{name}: form count min/max")
        check(sa["formation_is_enabled_under_full_alphabet"] is True,
              f"{name}: formation available full alphabet")
        check(sa["enabled_kinds_with_positive_count"] == ["decay_node", "form"],
              f"{name}: single-active enabled kinds")
        for hc_key, withheld in (
            ("no_seed_history_class", ("seed",)),
            ("no_formation_history_class", ("form", "renew")),
        ):
            hc = pc[hc_key]
            dist, phase_nodes, extinct_after, wobs, wstates = reachable_withheld(
                zero, n, edges, withheld, pc["budget"]
            )
            check(hc["withheld_kinds"] == list(withheld), f"{name}: {hc_key} kinds")
            check(hc["reachable_states_within_budget"] == len(dist),
                  f"{name}: {hc_key} reachable")
            check(hc["reachable_history_phase_nodes_within_budget"] == phase_nodes,
                  f"{name}: {hc_key} phase nodes")
            check(hc["extinct_all_zero_after_first_distinction_reachable"]
                  == extinct_after,
                  f"{name}: {hc_key} extinct phase reachable")
            check(hc["closed_states"] == sum(1 for s in dist if closed(s, n, edges)),
                  f"{name}: {hc_key} closed")
            check(hc["renewed_states"] == sum(1 for s in dist if renewed(s, n, edges)),
                  f"{name}: {hc_key} renewed")
            check(hc["max_active_sites"]
                  == max(len(active_sites(s, n)) for s in dist),
                  f"{name}: {hc_key} max active")
            check(hc["full_alphabet_withheld_kinds_enabled_action_count_observed"] == wobs,
                  f"{name}: {hc_key} withheld observed")
            check(hc["full_alphabet_states_with_withheld_kinds_enabled"] == wstates,
                  f"{name}: {hc_key} withheld states")
            check(hc["withheld_kinds_were_enabled_under_full_alphabet"] == (wobs > 0),
                  f"{name}: {hc_key} withheld enabled flag")
            check(hc["reachable_state_count_matches_n_plus_one"] == (len(dist) == n + 1),
                  f"{name}: {hc_key} n+1 flag")
        # first-distinction-only probe: auditor word rejected, no reseeding
        pr = pc["first_distinction_only_probe"]
        eu, ev = edges[0]
        check((eu, ev) == (0, 1), f"{name}: probe edge is 0-1")
        expected_forbidden = [
            f"seed_{eu}",
            f"form_{eu}{ev}",
            f"decay_node_{eu}",
            f"seed_{ev}",
            f"conduct_{ev}_to_{eu}",
            f"renew_{eu}{ev}",
        ]
        check(pr["forbidden_word"] == expected_forbidden,
              f"{name}: probe forbidden word exact")
        check(pr["seed_1_enabled_at_initial_all_zero"] is True,
              f"{name}: probe seed_1 enabled initially")
        check(pr["seed_1_enabled_after_seed_form_decay"] is False,
              f"{name}: probe seed_1 disabled after prefix")
        check(pr["forbidden_word_replay_accepted"] is False,
              f"{name}: probe auditor word rejected")
        check(pr["forbidden_word_first_disabled_step_index"] == 3,
              f"{name}: probe failure step seed_1")
        check(pr["forbidden_word_first_disabled_action"] == f"seed_{ev}",
              f"{name}: probe failure action seed_1")
        prefix_names = expected_forbidden[:3]
        prefix_state, _ = replay(prefix_names, n, edges)
        check(prefix_state is not None
              and tuple(pr["post_seed_form_decay_prefix_state"])
              == prefix_state,
              f"{name}: probe prefix replays exactly")
        check(pr["post_seed_form_decay_prefix_actions"] == prefix_names,
              f"{name}: probe prefix names")
        independent_post = sorted(enabled_event_names(prefix_state, n, edges))
        check(pr["full_alphabet_enabled_actions_after_seed_form_decay"]
              == independent_post,
              f"{name}: probe post-prefix enabled actions exact")
        check(all(not a.startswith("seed_") for a in independent_post),
              f"{name}: no seed enabled after prefix")
        full_ext_names = expected_forbidden[:3] + [f"decay_edge_{eu}{ev}"]
        extinct_state, _ = replay(full_ext_names, n, edges)
        check(extinct_state == zero
              and tuple(pr["full_extinction_state"]) == zero,
              f"{name}: probe full extinction reaches all-zero")
        independent_extinct = sorted(enabled_event_names(extinct_state, n, edges))
        check(pr["full_alphabet_enabled_actions_after_full_extinction"]
              == independent_extinct == [],
              f"{name}: probe extinct all-zero enables nothing")
        check(pr["seed_1_enabled_after_full_extinction"] is False,
              f"{name}: probe seed_1 disabled after full extinction")
        zero_after_names = [f"seed_{eu}", f"decay_node_{eu}"]
        physical_zero, _ = replay(zero_after_names, n, edges)
        check(physical_zero == zero,
              f"{name}: probe seed-decay reaches physical all-zero")
        check(pr["physical_all_zero_after_seed_decay_is_absorbing"] is True,
              f"{name}: probe physical all-zero absorbing")
        check(pr["full_alphabet_enabled_actions_at_physical_all_zero_after_first_distinction"]
              == sorted(enabled_event_names(physical_zero, n, edges)) == [],
              f"{name}: probe no enabled actions at extinct zero")
        check(pr["seed_1_enabled_at_physical_all_zero_after_first_distinction"]
              is False,
              f"{name}: probe no seed at extinct physical zero")
        forbidden_replay_state, _ = replay(expected_forbidden, n, edges)
        check(forbidden_replay_state is None,
              f"{name}: independent auditor word replay rejected")
        # explicit history-phase resumption probe: supplied extinct all-zero
        # state is post_first_event and cannot seed
        rp = pr["resume_from_supplied_all_zero_probe"]
        fresh_zero, _, fresh_start_phase, fresh_end_phase = replay_full(
            [], n, edges
        )
        check(fresh_zero == zero and fresh_start_phase == PHASE_INITIAL
              and fresh_end_phase == PHASE_INITIAL,
              f"{name}: fresh empty replay initial phase")
        check(
            rp["fresh_empty_history_replay_phase_at_start"] == PHASE_INITIAL
            and rp["fresh_empty_history_replay_phase_at_end"] == PHASE_INITIAL
            and rp[
                "fresh_empty_history_replay_first_distinction_available_at_end"
            ] is True,
            f"{name}: data fresh empty replay phase/permission",
        )
        resumed_zero, _, resumed_start_phase, resumed_end_phase = replay_full(
            [], n, edges, start=extinct_state
        )
        check(resumed_zero == zero and resumed_start_phase == PHASE_POST
              and resumed_end_phase == PHASE_POST,
              f"{name}: resumed extinct-zero empty replay post phase")
        check(
            rp[
                "resumed_extinct_all_zero_empty_history_phase_at_start"
            ] == PHASE_POST
            and rp[
                "resumed_extinct_all_zero_empty_history_phase_at_end"
            ] == PHASE_POST
            and rp[
                "resumed_extinct_all_zero_empty_history_first_distinction_available_at_end"
            ] is False,
            f"{name}: data resumed extinct-zero empty replay phase/permission",
        )
        check(
            rp[
                "resumed_physical_all_zero_after_seed_decay_phase_at_end"
            ] == PHASE_POST,
            f"{name}: data seed-decay zero empty replay post phase",
        )
        resume_extinct, _ = replay(
            [f"seed_{ev}"], n, edges, start=extinct_state
        )
        check(
            resume_extinct is None
            and rp["resume_from_extinct_all_zero_seed_1_accepted"] is False,
            f"{name}: resumed extinct-zero seed_1 rejected",
        )
        resume_phys, _ = replay(
            [f"seed_{ev}"], n, edges, start=physical_zero
        )
        check(
            resume_phys is None
            and rp[
                "resume_from_physical_all_zero_after_seed_decay_seed_1_accepted"
            ] is False,
            f"{name}: resumed seed-decay all-zero seed_1 rejected",
        )
        resume_direct, _ = replay([f"seed_{ev}"], n, edges, start=zero)
        check(
            resume_direct is None
            and rp[
                "resume_from_directly_supplied_zero_state_seed_1_accepted"
            ] is False,
            f"{name}: directly supplied zero seed_1 rejected",
        )
        try:
            replay_full([], n, edges, start=zero, phase=PHASE_INITIAL)
            verifier_explicit_rejected = False
        except ValueError:
            verifier_explicit_rejected = True
        check(
            verifier_explicit_rejected
            and rp[
                "explicit_initial_phase_with_supplied_state_rejected"
            ] is True
            and rp["supplied_state_cannot_restore_initial_phase"] is True,
            f"{name}: supplied state cannot restore initial phase flags",
        )
        for rlabel in (
            "extinct_all_zero",
            "physical_all_zero_after_seed_decay",
            "supplied_zero_state",
        ):
            ratt = rp["resume_attempts"][rlabel]
            check(
                ratt["accepted"] is False
                and isinstance(ratt["error"], str)
                and f"seed_{ev}" in ratt["error"]
                and "first_distinction_available=False" in ratt["error"]
                and ratt["final_state_if_accepted"] is None,
                f"{name}: resume attempt {rlabel} rejected with post phase",
            )
        ipw = pc["intact_full_alphabet_pair_witness"]
        s_pair, pair_counts = replay(ipw["actions"], n, edges)
        check(s_pair is not None and closed(s_pair, n, edges)
              and renewed(s_pair, n, edges), f"{name}: intact pair replays")
        check(len(ipw["actions"]) == 4 == ipw["events"], f"{name}: intact pair cost")
        check(ipw["action_counts"].get("seed", 0) == 1
              and ipw["action_counts"].get("form", 0) == 1
              and ipw["action_counts"].get("conduct", 0) == 1
              and ipw["action_counts"].get("renew", 0) == 1,
              f"{name}: intact pair action counts")
        check(ipw["final_enabled_conduct_event_count"] == 0,
              f"{name}: intact pair zero conducts")

        # removal/renewal aggregate controls
        rc = rep["removal_and_renewal_controls"]
        sel = [x for x in recs if x[1] <= (20 - n) // 2]
        edge_cases = sum(x[1] for x in sel)
        bridge_cases = sum(x[4] for x in sel)
        E = len(edges)
        indep_decrement = 0
        indep_constructive_restore = 0
        indep_all4 = 0
        for rec in sel:
            F = list(rec[0])
            Fset = set(F)
            base = tuple([1] * n + [2 if kk in Fset else 0 for kk in range(E)])
            for kk in F:
                eu, ev = edges[kk]
                # one decrement 2->1 repaired by one renew
                d1 = apply_event(base, f"decay_edge_{eu}{ev}", n, edges)
                if (d1 is not None
                        and apply_event(d1, f"renew_{eu}{ev}", n, edges) == base
                        and closed(d1, n, edges)):
                    indep_decrement += 1
                rem = tuple([1] * n + [
                    0 if x == kk else (2 if x in Fset else 0)
                    for x in range(E)
                ])
                # constructive edge-write actions form/renew disabled at l=0
                if (apply_event(rem, f"form_{eu}{ev}", n, edges) is not None
                        or apply_event(rem, f"renew_{eu}{ev}", n, edges) is not None):
                    indep_constructive_restore += 1
                seq = [
                    f"decay_node_{eu}",
                    f"form_{eu}{ev}",
                    f"conduct_{ev}_to_{eu}",
                    f"renew_{eu}{ev}",
                ]
                cur = rem
                ok = True
                for a in seq:
                    cur = apply_event(cur, a, n, edges)
                    if cur is None:
                        ok = False
                        break
                if ok and cur == base:
                    indep_all4 += 1
        check(indep_decrement == rc["decrement_repairable_by_one_renew_cases"] == edge_cases,
              f"{name}: independent decrement repair count")
        check(indep_constructive_restore
              == rc["removal_constructive_exact_restore_cases"] == 0,
              f"{name}: independent constructive restoration count")
        check(indep_all4 == rc["removal_all_actions_exact_cost4_witness_cases"] == edge_cases,
              f"{name}: independent all-actions cost4 replay count")
        check(rc["event_alphabet"] == list(ALL_KINDS), f"{name}: removal full alphabet")
        check(rc["constructive_diagnostic_alphabet"] == list(CONSTRUCTIVE_KINDS),
              f"{name}: removal constructive diagnostic alphabet")
        check(rc["removal_all_actions_alphabet"] == list(ALL_KINDS),
              f"{name}: removal all-actions alphabet")
        check(rc["renewed_architectures_considered"] == len(sel), f"{name}: rem arch count")
        check(rc["full_support_architectures_checked_for_zero_conduct"] == len(sel),
              f"{name}: rem zero-conduct checked")
        check(rc["full_support_enabled_conduct_event_count"] == 0,
              f"{name}: rem zero-conduct count")
        check(rc["edge_cases"] == edge_cases, f"{name}: rem edge cases")
        check(rc["bridge_cases"] == bridge_cases, f"{name}: rem bridge cases")
        check(rc["nonbridge_cases"] == edge_cases - bridge_cases, f"{name}: rem nonbridge cases")
        check(rc["bridge_removal_closed_false_cases"] == bridge_cases, f"{name}: rem bridge closed")
        check(rc["nonbridge_removal_closed_true_cases"] == edge_cases - bridge_cases,
              f"{name}: rem nonbridge closed")
        check(rc["decrement_repairable_by_one_renew_cases"] == edge_cases,
              f"{name}: rem decrement repair")
        check(rc["removal_constructive_exact_restore_cases"] == 0, f"{name}: rem constructive impossible")
        check(rc["removal_all_actions_exact_cost4_witness_cases"] == edge_cases,
              f"{name}: rem all-actions cost4")
        pw = rc["pair_witness"]
        pu, pv = pw["edge"]
        pk = edges.index((min(pu, pv), max(pu, pv)))
        s0, _ = replay(pw["build_history"], n, edges)
        check(s0 is not None and closed(s0, n, edges) and renewed(s0, n, edges),
              f"{name}: pair intact")
        check(pw["intact_closed"] and pw["intact_renewed"], f"{name}: pair intact flags")
        check(not any(nm.startswith("conduct_") for nm in enabled_event_names(s0, n, edges)),
              f"{name}: pair intact zero enabled conducts")
        acc0 = op_access(s0, n, edges, pu, pv)
        check(pw["intact_enabled_conduct_event_count"]
              == acc0["enabled_conduct_event_count_at_state"] == 0,
              f"{name}: pair intact enabled conduct count")
        check(pw["intact_operational_min_conduct_events"] == acc0["minimum_conduct_events"],
              f"{name}: pair intact min conducts")
        check(pw["intact_operational_witness_actions"] == acc0["witness_actions"],
              f"{name}: pair intact witness")
        check(pw["intact_requires_conduct_event"] == acc0["requires_conduct_event"],
              f"{name}: pair intact requires flag")
        check(pw["intact_already_active_target"] is True,
              f"{name}: pair intact already active")
        check(pw["intact_active_pathway_graph_hop_distance"]
              == acc0["active_pathway_graph_hop_distance"] == 1,
              f"{name}: pair intact active hop")
        check(pw["intact_potential_graph_hop_distance"]
              == acc0["potential_graph_hop_distance"] == 1,
              f"{name}: pair intact potential hop")
        removed = list(s0)
        removed[n + pk] = 0
        removed = tuple(removed)
        check(not closed(removed, n, edges), f"{name}: pair removed closed false")
        check(pw["removed_closed"] is False, f"{name}: pair removed closed flag")
        check(not any(nm.startswith("conduct_") for nm in enabled_event_names(removed, n, edges)),
              f"{name}: pair removed zero enabled conducts")
        accr = op_access(removed, n, edges, pu, pv)
        check(pw["removed_enabled_conduct_event_count"]
              == accr["enabled_conduct_event_count_at_state"] == 0,
              f"{name}: pair removed enabled count")
        check(pw["removed_operational_min_conduct_events"]
              == accr["minimum_conduct_events"],
              f"{name}: pair removed min conducts")
        check(pw["removed_operational_witness_actions"] == accr["witness_actions"],
              f"{name}: pair removed witness")
        check(pw["removed_requires_conduct_event"] == accr["requires_conduct_event"],
              f"{name}: pair removed requires flag")
        check(pw["removed_active_pathway_graph_hop_distance"]
              == accr["active_pathway_graph_hop_distance"],
              f"{name}: pair removed active hop")
        check(pw["removed_potential_graph_hop_distance"]
              == accr["potential_graph_hop_distance"] == 1,
              f"{name}: pair removed potential hop")
        check(pw["removed_constructive_edge_write_actions"] == 0,
              f"{name}: pair removed constructive edge writes")

        intact_deact = apply_event(s0, f"decay_node_{pv}", n, edges)
        check(intact_deact is not None, f"{name}: deactivate intact target")
        check(tuple(pw["intact_after_target_deactivation"]["state"]) == intact_deact,
              f"{name}: intact deact state")
        acdi = op_access(intact_deact, n, edges, pu, pv)
        di = pw["intact_after_target_deactivation"]
        check(di["enabled_conduct_event_count"]
              == acdi["enabled_conduct_event_count_at_state"] == 1,
              f"{name}: intact deact enabled count")
        check(di["operational_min_conduct_events"]
              == acdi["minimum_conduct_events"] == 1,
              f"{name}: intact deact min conducts")
        check(di["witness_actions"] == acdi["witness_actions"]
              == [f"conduct_{pu}_to_{pv}"],
              f"{name}: intact deact witness")
        check(di["active_pathway_graph_hop_distance"]
              == acdi["active_pathway_graph_hop_distance"] == 1,
              f"{name}: intact deact active hop")
        check(di["potential_graph_hop_distance"]
              == acdi["potential_graph_hop_distance"] == 1,
              f"{name}: intact deact potential hop")
        removed_deact = apply_event(removed, f"decay_node_{pv}", n, edges)
        check(removed_deact is not None, f"{name}: deactivate removed target")
        check(tuple(pw["removed_after_target_deactivation"]["state"]) == removed_deact,
              f"{name}: removed deact state")
        acdr = op_access(removed_deact, n, edges, pu, pv)
        dr = pw["removed_after_target_deactivation"]
        check(dr["enabled_conduct_event_count"]
              == acdr["enabled_conduct_event_count_at_state"] == 0,
              f"{name}: removed deact enabled count")
        check(dr["operational_min_conduct_events"]
              == acdr["minimum_conduct_events"],
              f"{name}: removed deact min conducts")
        check(dr["witness_actions"] == acdr["witness_actions"],
              f"{name}: removed deact witness")
        check(dr["active_pathway_graph_hop_distance"]
              == acdr["active_pathway_graph_hop_distance"],
              f"{name}: removed deact active hop")
        check(dr["potential_graph_hop_distance"]
              == acdr["potential_graph_hop_distance"] == 1,
              f"{name}: removed deact potential hop")
        s1, counts = replay(pw["removed_all_actions_repair_history"], n, edges, start=removed)
        check(s1 == tuple(s0), f"{name}: pair repair exact")
        check(len(pw["removed_all_actions_repair_history"]) == 4, f"{name}: pair repair cost4")

        # symmetry sample counts / predicate invariances verified structurally
        sc = rep["symmetry_checks"]
        check(sc["automorphisms"] == aut_count(n, edges), f"{name}: symmetry aut count")
        check(sc["schema_closure_checks"] > 0 and sc["transition_equivariance_checks"] > 0,
              f"{name}: symmetry checks nonempty")

    # n=4 calibration independent BFS
    for cname in ("ring4", "star4", "complete4"):
        n, edges = edges_for(cname)
        E = len(edges)
        start = (0,) * (n + E)
        node_dist = {(start, True): 0}
        dist = {start: 0}
        q = deque([(start, True)])
        # independent constructive action enumeration with empty-history phase
        while q:
            s, first_phase = q.popleft()
            d = node_dist[(s, first_phase)]
            acts = []
            if first_phase:
                assert not any(s)
                acts += [("seed", i) for i in range(n)]
            for k, (u, v) in enumerate(edges):
                if s[n + k] == 0 and s[u] + s[v] == 1:
                    acts.append(("form", k))
                if 0 < s[n + k] < 2 and s[u] == s[v] == 1:
                    acts.append(("renew", k))
                if s[n + k] > 0:
                    if s[u] == 1 and s[v] == 0:
                        acts.append(("conduct", k, v))
                    if s[v] == 1 and s[u] == 0:
                        acts.append(("conduct", k, u))
            for a in acts:
                vals = list(s)
                if a[0] == "seed":
                    vals[a[1]] = 1
                elif a[0] == "form":
                    vals[n + a[1]] = 1
                elif a[0] == "renew":
                    vals[n + a[1]] = 2
                elif a[0] == "conduct":
                    vals[a[2]] = 1
                ns = tuple(vals)
                node = (ns, False)
                if node not in node_dist:
                    node_dist[node] = d + 1
                    q.append(node)
                    if ns not in dist or d + 1 < dist[ns]:
                        dist[ns] = d + 1
        cal = data["calibration_n4_constructive_bfs"][cname]
        check(cal["reachable_constructive_states"] == len(dist), f"{cname}: BFS count")
        closed_d = [d for s, d in dist.items() if closed(s, n, edges)]
        renewed_d = [d for s, d in dist.items() if renewed(s, n, edges)]
        full_c = [d for s, d in dist.items() if closed(s, n, edges) and len(active_sites(s, n)) == n]
        full_r = [d for s, d in dist.items() if renewed(s, n, edges) and len(active_sites(s, n)) == n]
        check(cal["min_closed_collective_events"] == min(closed_d), f"{cname}: min closed")
        check(cal["min_renewed_collective_events"] == min(renewed_d), f"{cname}: min renewed")
        check(cal["min_full_support_closed_events"] == min(full_c), f"{cname}: full closed")
        check(cal["min_full_support_renewed_events"] == min(full_r), f"{cname}: full renewed")
        mism = 0
        for s, d in dist.items():
            if not closed(s, n, edges):
                continue
            F = active_edges(s, n, edges)
            R = sum(1 for k in F if s[n + k] == 2)
            if d != len(active_sites(s, n)) + len(F) + R:
                mism += 1
        check(cal["formula_mismatch_count"] == mism == 0, f"{cname}: formula mismatches")
        check("CONSTRUCTIVE" in cal["alphabet_scope"],
              f"{cname}: constructive alphabet scope label")
        check(cal["full_event_alphabet"] == list(ALL_KINDS),
              f"{cname}: full event alphabet declared")


def main() -> None:
    verify()
    summary = {
        "ok": len(errors) == 0,
        "checks": checks,
        "errors": errors,
        "results_sha256": hashlib.sha256(RESULTS.read_bytes()).hexdigest(),
        "method": (
            "independent local-event semantics with explicit empty-history "
            "history-phase permission (supplied all-zero resume is post-first-event), "
            "executable conduct-only BFS accessibility, full-alphabet prevented "
            "and removed control replay, exact architecture enumeration, "
            "n=4 constructive BFS"
        ),
    }
    out = HERE / "b4_verification.json"
    out.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    if errors:
        print(f"FAIL {len(errors)} errors out of {checks} checks")
        for e in errors[:30]:
            print("  -", e)
        sys.exit(1)
    print(f"PASS {checks} independent checks, 0 errors")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
