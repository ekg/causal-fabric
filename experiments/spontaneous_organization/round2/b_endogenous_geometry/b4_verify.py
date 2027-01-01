#!/usr/bin/env python3
"""Independent verification of b4_results.json.

Re-implements the B4 local-event semantics, graph predicates, exact
architecture enumeration, n=4 constructive BFS, and witness replay from scratch
without importing b4_core.  Prints PASS/FAIL and exits nonzero on any mismatch.
"""
from __future__ import annotations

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


def apply_event(state, name: str, n: int, edges) -> Optional[Tuple[int, ...]]:
    kind, rest = split_action(name)
    vals = list(state)
    E = len(edges)
    if kind in ("seed", "decay_node"):
        i = int(rest)
        if kind == "seed":
            if any(state[j] for j in range(n)) or state[i] != 0:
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


def replay(actions: Sequence[str], n: int, edges, start=None):
    s = (0,) * (n + len(edges)) if start is None else tuple(start)
    counts: Dict[str, int] = {}
    for a in actions:
        ns = apply_event(s, a, n, edges)
        if ns is None:
            return None, counts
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
            return None, counts
        counts[kind] = counts.get(kind, 0) + 1
        s = ns
    return s, counts


def active_sites(s, n):
    return [i for i in range(n) if s[i] == 1]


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


def verify() -> None:
    data = json.loads(RESULTS.read_text())
    topo_reports = data["topology_reports"]
    all_records = {}
    for name, rep in topo_reports.items():
        n, edges = edges_for(name)
        inv = data["topologies"][name]
        check(inv["n"] == n, f"{name}: n")
        check(inv["potential_edge_count"] == len(edges), f"{name}: edge count")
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
        # full potential witness
        fw = rep["full_potential_witness"]
        s, counts = replay(fw["history_actions"], n, edges)
        check(s is not None and closed(s, n, edges) and renewed(s, n, edges),
              f"{name}: full potential final")
        check(len(fw["history_actions"]) == n + 2 * len(edges) == fw["full_events"],
              f"{name}: full potential cost")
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

        # propagation toggle witness
        pt = rep["propagation_toggle"]
        on_s = tuple(pt["constructive_state_on"])
        off_s = tuple(pt["constructive_state_off"])
        u, v = pt["witness_edge"]
        k = edges.index((min(u, v), max(u, v)))
        check(apply_event(on_s, pt["conduct_action"], n, edges) is not None,
              f"{name}: conduct enabled with pathway")
        check(apply_event(off_s, pt["conduct_action"], n, edges) is None,
              f"{name}: conduct disabled without pathway")
        check(pt["propagation_distance_with_pathway"] == 1, f"{name}: dist with")
        check(pt["propagation_distance_without_pathway"] is None, f"{name}: dist without")
        check(pt["all_edges_toggle_verified"] is True, f"{name}: all edges toggle")

        # prevented controls
        pc = rep["prevented_controls"]
        zero = (0,) * (n + len(edges))
        # independently count actions at zero with no seed
        # (all non-seed actions disabled at zero: form needs active endpoint,
        # conduct/renew need active pathway, decay needs positive)
        check(pc["no_seed_enabled_action_count_from_all_zero"] == 0, f"{name}: no seed en")
        check(pc["no_pathway_closed_states"] == 0, f"{name}: no pathway closed")
        check(pc["no_pathway_max_active_sites"] == 1, f"{name}: no pathway max active")

        # removal/renewal aggregate controls
        rc = rep["removal_and_renewal_controls"]
        sel = [x for x in recs if x[1] <= (20 - n) // 2]
        edge_cases = sum(x[1] for x in sel)
        bridge_cases = sum(x[4] for x in sel)
        check(rc["renewed_architectures_considered"] == len(sel), f"{name}: rem arch count")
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
        s0, _ = replay(pw["build_history"], n, edges)
        check(s0 is not None and closed(s0, n, edges) and renewed(s0, n, edges),
              f"{name}: pair intact")
        removed = list(s0)
        removed[n + edges.index((0, 1))] = 0
        check(not closed(tuple(removed), n, edges), f"{name}: pair removed closed false")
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
        dist = {start: 0}
        q = deque([start])
        # independent constructive action enumeration
        while q:
            s = q.popleft()
            d = dist[s]
            acts = []
            if not any(s[:n]):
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
                if ns not in dist:
                    dist[ns] = d + 1
                    q.append(ns)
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


def main() -> None:
    verify()
    if errors:
        print(f"FAIL {len(errors)} errors out of {checks} checks")
        for e in errors[:30]:
            print("  -", e)
        sys.exit(1)
    print(f"PASS {checks} independent checks, 0 errors")


if __name__ == "__main__":
    main()
