#!/usr/bin/env python3
"""W11-B exact finite lab: local repair architecture (stdlib only, exact integers).

No floats, randomness, wall-clock, or external imports. Writes results.json.
"""
from __future__ import annotations
import itertools
import json
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results.json"


def edges_to_adj(n, edges):
    adj = {i: set() for i in range(n)}
    for a, b in edges:
        if a == b:
            raise ValueError("self-loop")
        adj[a].add(b); adj[b].add(a)
    return adj


def bfs_dist(n, adj, src, removed_edges=frozenset(), removed_vertices=frozenset()):
    if src in removed_vertices:
        return {src: 0} if False else {}
    dist = {src: 0}
    q = deque([src])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v in removed_vertices:
                continue
            if (min(u, v), max(u, v)) in removed_edges:
                continue
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def components(n, adj, removed_edges=frozenset(), removed_vertices=frozenset()):
    seen = set()
    comps = []
    for s in range(n):
        if s in removed_vertices or s in seen:
            continue
        d = bfs_dist(n, adj, s, removed_edges, removed_vertices)
        c = sorted(d)
        seen.update(c)
        comps.append(c)
    return comps


def diameter(n, adj, removed_edges=frozenset(), removed_vertices=frozenset()):
    comps = components(n, adj, removed_edges, removed_vertices)
    best = 0
    for c in comps:
        for s in c:
            d = bfs_dist(n, adj, s, removed_edges, removed_vertices)
            best = max(best, max(d.values()))
    return best


def connected(n, adj, removed_edges=frozenset(), removed_vertices=frozenset()):
    return len(components(n, adj, removed_edges, removed_vertices)) <= 1


def edge_connectivity(n, edges):
    if n <= 1:
        return 0
    for k in range(0, len(edges) + 1):
        for F in itertools.combinations(edges, k):
            if not connected(n, edges_to_adj(n, edges), frozenset((min(a,b),max(a,b)) for a,b in F)):
                return k
    return len(edges)


def vertex_connectivity(n, edges):
    if n <= 2:
        return max(0, n - 1)
    adj = edges_to_adj(n, edges)
    for k in range(0, n):
        for U in itertools.combinations(range(n), k):
            if not connected(n, adj, frozenset(), frozenset(U)):
                return k
        if n - k <= 1:
            return k
    return n - 1


def girth(n, adj):
    # exact shortest cycle: BFS from every root while forbidding immediate reversal;
    # a non-tree edge between same/adjacent BFS layers closes a cycle.
    best = None
    for root in range(n):
        dist = {root: 0}
        parent = {root: None}
        q = deque([root])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1; parent[v] = u; q.append(v)
                elif parent[u] != v:
                    cand = dist[u] + dist[v] + 1
                    if best is None or cand < best:
                        best = cand
    return best


def graph_summary(name, n, edges):
    adj = edges_to_adj(n, edges)
    degs = [len(adj[i]) for i in range(n)]
    balls = {}
    for r in range(0, n):
        sizes = []
        for v in range(n):
            d = bfs_dist(n, adj, v)
            sizes.append(sum(1 for x in d.values() if x <= r))
        balls[str(r)] = {"min": min(sizes), "max": max(sizes), "all": sorted(set(sizes))}
    return {
        "name": name, "n": n, "m": len(edges),
        "degrees": sorted(degs), "max_degree": max(degs), "min_degree": min(degs),
        "connected": connected(n, adj),
        "diameter": diameter(n, adj),
        "edge_connectivity": edge_connectivity(n, edges),
        "vertex_connectivity": vertex_connectivity(n, edges),
        "girth": girth(n, adj),
        "ball_min_max_by_radius": balls,
    }


def local_copy_repair(n, adj, seeds, damaged, radius=1, removed_edges=frozenset()):
    """Catalytic copy rule: any dead site within graph distance <= radius of a p-token
    becomes p. Returns (restored_all, rounds, final_state), deterministic parallel
    saturation. The asynchronous closure is the same because the rule is monotone."""
    state = set(seeds) - set(damaged)
    rounds = 0
    while True:
        # graph-distance <= radius ball in G - removed_edges, computed by BFS depth
        add = set()
        for v in range(n):
            if v in state:
                continue
            for s in state:
                d = bfs_dist(n, adj, s, removed_edges)
                if v in d and d[v] <= radius:
                    add.add(v); break
        if not add:
            break
        state |= add
        rounds += 1
    return len(state) == n, rounds, sorted(state)


def condition_all_components_seeded(n, adj, seeds_surviving, removed_edges=frozenset()):
    comps = components(n, adj, removed_edges)
    for c in comps:
        if not any(v in seeds_surviving for v in c):
            return False
    return True


def repairs_exact(n, adj, seeds, damaged, removed_edges=frozenset()):
    surv = set(seeds) - set(damaged)
    return condition_all_components_seeded(n, adj, surv, removed_edges)


def fault_scan_edge(n, edges, seeds, f):
    adj = edges_to_adj(n, edges)
    ok = 0; total = 0; failed = []
    for k in range(f + 1):
        for F in itertools.combinations(edges, k):
            Fs = frozenset((min(a,b), max(a,b)) for a,b in F)
            total += 1
            if condition_all_components_seeded(n, adj, set(seeds), Fs):
                ok += 1
            elif len(failed) < 3:
                failed.append([list(e) for e in F])
    return {"total": total, "ok": ok, "failed": total - ok, "example_failures": failed}


def seed_erasure_scan(n, adj, seeds, f):
    ok = 0; total = 0
    for k in range(f + 1):
        for D in itertools.combinations(sorted(seeds), k):
            total += 1
            if condition_all_components_seeded(n, adj, set(seeds) - set(D)):
                ok += 1
    return {"total": total, "ok": ok, "failed": total - ok}


def repair_horizon_from_seeds(n, adj, seeds, damaged, radius=1, removed_edges=frozenset()):
    ok, rounds, _ = local_copy_repair(n, adj, seeds, damaged, radius, removed_edges)
    # exact causal depth = max over vertices of min hop distance to surviving seed
    surv = set(seeds) - set(damaged)
    if not ok:
        return None
    worst = 0
    for v in range(n):
        ds = [bfs_dist(n, adj, s, removed_edges).get(v) for s in surv]
        ds = [x for x in ds if x is not None]
        worst = max(worst, min(ds))
    return {"ok": ok, "parallel_rounds": rounds, "max_hop_depth": worst}


def transversal_number(sets):
    universe = sorted(set().union(*[set(s) for s in sets])) if sets else []
    for k in range(0, len(universe) + 1):
        for T in itertools.combinations(universe, k):
            T = set(T)
            if all(T & set(A) for A in sets):
                return k
    return len(universe) + 1


def monotone_closure(initial, producer_rules):
    S = set(initial)
    changed = True
    while changed:
        changed = False
        for A, y in producer_rules:
            if set(A) <= S and y not in S:
                S.add(y); changed = True
    return S


def consuming_reachability(initial, rules):
    # state is tuple of token labels (sorted); rules are (tuple(inputs), tuple(outputs))
    seen = {tuple(sorted(initial))}
    q = deque([tuple(sorted(initial))])
    while q:
        st = q.popleft()
        counts = {}
        for x in st:
            counts[x] = counts.get(x, 0) + 1
        for I, O in rules:
            need = {}
            for x in I:
                need[x] = need.get(x, 0) + 1
            if all(counts.get(x, 0) >= c for x, c in need.items()):
                rest = list(st)
                for x in I:
                    rest.remove(x)
                nxt = tuple(sorted(rest + list(O)))
                if nxt not in seen:
                    seen.add(nxt); q.append(nxt)
    return sorted(seen)


def main():
    graphs = {}
    def add(name, n, edges):
        graphs[name] = (n, [tuple(sorted(e)) for e in edges])

    add("path8", 8, [(i, i+1) for i in range(7)])
    add("cycle8", 8, [(i, (i+1) % 8) for i in range(8)])
    add("star8", 8, [(0, i) for i in range(1, 8)])
    add("cubeQ3", 8, [(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)])
    # Wagner graph / Moebius ladder M8: C8 plus four opposite chords.
    add("wagner8", 8, [(i, (i+1) % 8) for i in range(8)] + [(0,4),(1,5),(2,6),(3,7)])
    add("prism10", 10, [(i,(i+1)%5) for i in range(5)] + [(5+i,5+(i+1)%5) for i in range(5)] + [(i,5+i) for i in range(5)])
    add("petersen10", 10, [(i,(i+1)%5) for i in range(5)] + [(i,5+i) for i in range(5)] + [(5+i,5+(i+2)%5) for i in range(5)])
    add("K44", 8, [(i,4+j) for i in range(4) for j in range(4)])
    # Two K4s joined by one bridge (0 in first, 4 in second).
    k4a = [(i,j) for i in range(4) for j in range(i+1,4)]
    k4b = [(4+i,4+j) for i in range(4) for j in range(i+1,4)]
    add("twoK4_bridge", 8, k4a + k4b + [(0,4)])

    summaries = {name: graph_summary(name, n, edges) for name,(n,edges) in graphs.items()}

    # --- theorem checks: ball/Moore and local one-step certificate transversal ---
    cert_family_A = [{0,1},{1,2},{0,2}]
    cert_family_B = [{0},{1},{2}]
    tauA = transversal_number(cert_family_A)
    tauB = transversal_number(cert_family_B)
    cert_checks = {
        "A_tau": tauA, "A_f1_all_single_faults_ok": all(any(not (set(A) & set(D)) for A in cert_family_A) for D in [{0},{1},{2}]),
        "A_f2_all_pairs_ok": all(any(not (set(A) & set(D)) for A in cert_family_A) for D in itertools.combinations(range(3),2)),
        "A_fail_witness": [0,1],
        "B_tau": tauB,
        "B_f2_all_pairs_ok": all(any(not (set(A) & set(D)) for A in cert_family_B) for D in itertools.combinations(range(3),2)),
        "B_fail_witness_f3": [0,1,2],
    }
    assert tauA == 2 and tauB == 3
    assert cert_checks["A_f1_all_single_faults_ok"] and not cert_checks["A_f2_all_pairs_ok"]
    assert cert_checks["B_f2_all_pairs_ok"]

    # --- exact seed-component repair scans ---
    n8, e8 = graphs["cubeQ3"]; adj8 = edges_to_adj(n8, e8)
    nw, ew = graphs["wagner8"]; adjw = edges_to_adj(nw, ew)
    seed_scans = {}
    for name in ["path8","cycle8","cubeQ3","wagner8","prism10","petersen10","star8","twoK4_bridge"]:
        n, edges = graphs[name]
        adj = edges_to_adj(n, edges)
        # single source at vertex 0, edge faults f=0..3
        runs = {}
        for f in range(0, 4):
            runs[f"edge_f{f}"] = fault_scan_edge(n, edges, {0}, f)
        seed_scans[name] = runs

    # redundant seeds under erasure only: k seeds = {0,...,k-1}, f erasures
    redundancy = {}
    for k in [1,2,3,4]:
        ok1 = seed_erasure_scan(8, adj8, set(range(k)), 0)
        okf = seed_erasure_scan(8, adj8, set(range(k)), min(k, 2))
        redundancy[str(k)] = {"f0": ok1, "f2_or_k": okf}
    # exact required: k=f+1 passes all <=f erasures; k=f fails at f=k
    assert redundancy["1"]["f2_or_k"]["ok"] < redundancy["1"]["f2_or_k"]["total"]
    assert redundancy["3"]["f2_or_k"]["ok"] == redundancy["3"]["f2_or_k"]["total"]

    # --- matched geometric/non-geometric comparisons ---
    def ball_row(name):
        s = summaries[name]
        return {"n": s["n"], "max_degree": s["max_degree"], "diameter": s["diameter"],
                "vertex_connectivity": s["vertex_connectivity"], "edge_connectivity": s["edge_connectivity"],
                "ball_max_r1": s["ball_min_max_by_radius"]["1"]["max"],
                "ball_max_r2": s["ball_min_max_by_radius"]["2"]["max"],
                "ball_max_r3": s["ball_min_max_by_radius"]["3"]["max"] if "3" in s["ball_min_max_by_radius"] else None}

    matched = {
        "cubeQ3_vs_wagner8": {"cubeQ3": ball_row("cubeQ3"), "wagner8": ball_row("wagner8")},
        "prism10_vs_petersen10": {"prism10": ball_row("prism10"), "petersen10": ball_row("petersen10")},
    }
    # single-seed repair horizon, radius 1
    horizons = {}
    for name in ["cubeQ3","wagner8","prism10","petersen10","path8","star8"]:
        n, edges = graphs[name]; adj = edges_to_adj(n, edges)
        horizons[name] = repair_horizon_from_seeds(n, adj, {0}, set(), radius=1)
    # edge-deletion worst diameter for cube vs Wagner (f=1)
    def worst_diam_after_one_edge(name):
        n, edges = graphs[name]; adj = edges_to_adj(n, edges)
        worst = 0; ex = None
        for e in edges:
            F = frozenset({tuple(sorted(e))})
            d = diameter(n, adj, F)
            if d > worst:
                worst = d; ex = list(e)
        return {"worst_diameter_after_1_edge": worst, "witness_edge": ex}
    edge_diam = {"cubeQ3": worst_diam_after_one_edge("cubeQ3"), "wagner8": worst_diam_after_one_edge("wagner8")}

    # --- local repair cone / radius-r propagation ---
    cones = {}
    for name in ["path8","cubeQ3","wagner8"]:
        n, edges = graphs[name]; adj = edges_to_adj(n, edges)
        states = []
        for t in range(0, 5):
            # after at most t sequential local radius-1 copy events from seed 0
            ok, rounds, final = local_copy_repair(n, adj, {0}, set(), radius=1, removed_edges=frozenset())
            d = bfs_dist(n, adj, 0)
            reached = sorted([v for v in range(n) if d.get(v, 10**9) <= t])
            states.append({"t": t, "reached_count": len(reached), "reached": reached})
        cones[name] = states

    # --- general consumptive closure vs reachability boundary ---
    rules_monotone = [(("a",), "b"), (("a",), "c"), (("b","c"), "d")]
    closure = sorted(monotone_closure({"a"}, rules_monotone))
    reach = consuming_reachability(("a",), [(("a",),("b",)), (("a",),("c",)), (("b","c"),("d",))])
    consumption_boundary = {
        "initial": ["a"], "monotone_closure": closure,
        "consuming_reachable_states": [list(s) for s in reach],
        "closure_contains_d": "d" in closure,
        "reachable_contains_d": any("d" in s for s in reach),
    }
    assert consumption_boundary["closure_contains_d"] and not consumption_boundary["reachable_contains_d"]

    # --- cone-volume/Moore tables for bounded degree ---
    moore = {}
    for Delta in [2,3,4]:
        row = {}
        for r in [1,2,3]:
            # 1 + Delta * sum_{i=0}^{r-1} (Delta-1)^i
            val = 1 + Delta * sum((Delta-1)**i for i in range(r))
            row[str(r)] = val
        moore[str(Delta)] = row

    # --- exact summary ---
    all_checks = {}
    all_checks["cube_cubic_3connected_diam3"] = (summaries["cubeQ3"]["max_degree"]==3 and summaries["cubeQ3"]["vertex_connectivity"]==3 and summaries["cubeQ3"]["diameter"]==3)
    all_checks["wagner_cubic_3connected_diam2"] = (summaries["wagner8"]["max_degree"]==3 and summaries["wagner8"]["vertex_connectivity"]==3 and summaries["wagner8"]["diameter"]==2)
    all_checks["star_low_diameter_not_resilient"] = (summaries["star8"]["diameter"]==2 and summaries["star8"]["vertex_connectivity"]==1 and summaries["star8"]["edge_connectivity"]==1)
    all_checks["degree_not_resilience"] = (summaries["twoK4_bridge"]["min_degree"]==3 and summaries["twoK4_bridge"]["edge_connectivity"]==1 and summaries["twoK4_bridge"]["vertex_connectivity"]==1)
    all_checks["cube_wagner_ball_r2_diff"] = (summaries["cubeQ3"]["ball_min_max_by_radius"]["2"]["max"]==7 and summaries["wagner8"]["ball_min_max_by_radius"]["2"]["max"]==8)
    all_checks["single_seed_edge_fault_below_conn_ok"] = all(seed_scans["cubeQ3"][f"edge_f{f}"]["failed"]==0 for f in [0,1,2]) and all(seed_scans["wagner8"][f"edge_f{f}"]["failed"]==0 for f in [0,1,2])
    all_checks["single_seed_edge_fault_f3_fails"] = seed_scans["cubeQ3"]["edge_f3"]["failed"]>0 and seed_scans["wagner8"]["edge_f3"]["failed"]>0
    all_checks["consumption_counterexample"] = consumption_boundary["closure_contains_d"] and not consumption_boundary["reachable_contains_d"]
    all_checks["transversal_checks"] = cert_checks["A_tau"]==2 and cert_checks["B_tau"]==3

    result = {
        "format": "w11b_local_repair_architecture_v1",
        "graphs": summaries,
        "matched": matched,
        "seed_scans": seed_scans,
        "redundancy_scans": redundancy,
        "repair_horizons": horizons,
        "edge_deletion_worst_diameter": edge_diam,
        "repair_cones": cones,
        "transversal": cert_checks,
        "consumption_boundary": consumption_boundary,
        "moore_bounds": moore,
        "checks": all_checks,
        "all_checks_pass": all(all_checks.values()),
    }
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print("wrote", OUT)
    print("checks:", sum(all_checks.values()), "/", len(all_checks))
    if not result["all_checks_pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
