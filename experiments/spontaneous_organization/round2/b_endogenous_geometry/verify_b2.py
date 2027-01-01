#!/usr/bin/env python3
"""Independent verifier for the B2 exact geometry-condition probe.

Recomputes structural metrics, Menger identities, horizon BFS and the
writable-damage nucleus study from the saved graph edges and goal states.
Runs tamper probes on copies of the result data.

Usage:
    python3 verify_b2.py
Exit code 0 iff all checks pass and all tamper probes are caught.
"""
from __future__ import annotations

import copy
import json
from collections import deque
from itertools import combinations
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

HERE = Path(__file__).resolve().parent
RES = HERE / "b2_results.json"
OUT = HERE / "b2_verification.json"


# -- small independent graph routines ---------------------------------------

def adj_from_edges(n: int, edges: Sequence[Sequence[int]]) -> List[List[int]]:
    a: List[Set[int]] = [set() for _ in range(n)]
    for u, v in edges:
        a[u].add(v); a[v].add(u)
    return [sorted(x) for x in a]


def bfs_dist(n: int, a: List[List[int]], s: int) -> List[int]:
    d = [n + 1] * n
    d[s] = 0
    q = deque([s])
    while q:
        u = q.popleft()
        for v in a[u]:
            if d[v] > d[u] + 1:
                d[v] = d[u] + 1
                q.append(v)
    return d


def is_connected_without(n: int, a: List[List[int]], removed: Set[int]) -> bool:
    keep = [v for v in range(n) if v not in removed]
    if not keep:
        return False
    seen = {keep[0]}
    q = deque([keep[0]])
    while q:
        u = q.popleft()
        for v in a[u]:
            if v not in removed and v not in seen:
                seen.add(v); q.append(v)
    return len(seen) == len(keep)


def conn_exact(n: int, a: List[List[int]]) -> int:
    if all(len(a[v]) == n - 1 for v in range(n)):
        return n - 1
    for k in range(1, n - 1):
        for S in combinations(range(n), k):
            if not is_connected_without(n, a, set(S)):
                return k
    return n - 1


def balanced_bounds_exact(n: int, a: List[List[int]]) -> Tuple[int, int]:
    m = n // 2
    bv = be = 10 ** 9
    for A in combinations(range(n), m):
        As = set(A)
        B = [v for v in range(n) if v not in As]
        bv = min(bv, sum(1 for v in B if any(u in As for u in a[v])))
        be = min(be, sum(1 for v in A for u in a[v] if u not in As))
    return bv, be


def internal_separator_exact(n: int, a: List[List[int]], s: int, t: int) -> Optional[int]:
    if t in a[s]:
        return None
    others = [v for v in range(n) if v not in (s, t)]
    for k in range(len(others) + 1):
        for X in combinations(others, k):
            Xs = set(X)
            seen = {s}
            q = deque([s])
            while q:
                u = q.popleft()
                for v in a[u]:
                    if (v in (s, t) or v not in Xs) and v not in seen:
                        seen.add(v); q.append(v)
            if t not in seen:
                return k
    return None


def max_disjoint_exact(n: int, a: List[List[int]], s: int, t: int) -> int:
    # unit vertex capacity flow, independently coded
    N = 2 * n
    capacity = [[0] * N for _ in range(N)]
    for v in range(n):
        capacity[2 * v][2 * v + 1] = n if v in (s, t) else 1
    for u in range(n):
        for v in a[u]:
            if u < v:
                capacity[2 * u + 1][2 * v] = n
                capacity[2 * v + 1][2 * u] = n
    src, snk = 2 * s + 1, 2 * t
    total = 0
    while True:
        par = [-1] * N
        par[src] = src
        q = deque([src])
        while q and par[snk] == -1:
            u = q.popleft()
            for v in range(N):
                if par[v] == -1 and capacity[u][v] > 0:
                    par[v] = u; q.append(v)
        if par[snk] == -1:
            return total
        bottleneck = n
        v = snk
        while v != src:
            u = par[v]
            bottleneck = min(bottleneck, capacity[u][v])
            v = u
        v = snk
        while v != src:
            u = par[v]
            capacity[u][v] -= bottleneck
            capacity[v][u] += bottleneck
            v = u
        total += bottleneck


def moore(delta: int, d: int) -> int:
    if delta == 1:
        return 2
    if delta == 2:
        return 2 * d + 1
    return 1 + delta * sum((delta - 1) ** i for i in range(d))


# -- independent nucleus damage recomputation -------------------------------

def nucleus_recompute(w: Dict[str, Any], nbrs: List[List[int]]) -> Tuple[bool, List[str]]:
    errs: List[str] = []
    n = w["n"]
    goal_state = w["nucleus_writable_damage"].get("goal_state")
    if goal_state is None:
        return False, ["missing goal_state in nucleus writable damage record"]

    def goal(st: Sequence[int]) -> bool:
        return sum(1 for v in st if v == 2) >= 3 and sum(1 for v in st if v == 3) >= 2

    def step(st: Sequence[int], kind: str, i: int) -> Optional[Tuple[int, ...]]:
        old = st[i]
        reads = [st[j] for j in nbrs[i]]
        if kind == "nucleate":
            if old == 0 and sum(1 for v in reads if v == 1) >= 2:
                out = list(st); out[i] = 2; return tuple(out)
        elif kind == "grow":
            if old in (0, 1) and any(v == 2 for v in reads):
                out = list(st); out[i] = 2; return tuple(out)
        elif kind == "role":
            if old in (0, 1) and any(v in (2, 3) for v in reads):
                out = list(st); out[i] = 3; return tuple(out)
        return None

    def min_cost(st: Tuple[int, ...]) -> Optional[int]:
        if goal(st):
            return 0
        seen = {st}
        q = deque([(st, 0)])
        while q:
            cur, d = q.popleft()
            for i in range(n):
                for kind in ("nucleate", "grow", "role"):
                    nxt = step(cur, kind, i)
                    if nxt is None or nxt in seen:
                        continue
                    if goal(nxt):
                        return d + 1
                    seen.add(nxt)
                    q.append((nxt, d + 1))
        return None

    organized = w["nucleus_writable_damage"]["organized_sites"]
    summary = w["nucleus_writable_damage"]["by_damage_size"]
    all_rows_ok = True
    for size in range(1, len(organized) + 1):
        rec = summary.get(str(size))
        if rec is None:
            errs.append(f"missing damage size {size}")
            continue
        rec_costs = []
        rec_unrec = []
        for D in combinations(organized, size):
            st = list(goal_state)
            for i in D:
                st[i] = 0
            c = min_cost(tuple(st))
            if c is None:
                rec_unrec.append(list(D))
            else:
                rec_costs.append(c)
        expected_unrec = sorted([sorted(x) for x in rec_unrec])
        got_unrec = sorted([sorted(x) for x in rec["unrecoverable_sets"]])
        if expected_unrec != got_unrec:
            errs.append(f"size {size}: unrecoverable sets differ")
            all_rows_ok = False
        if rec["recoverable"] != len(rec_costs) or rec["unrecoverable"] != len(rec_unrec):
            errs.append(f"size {size}: counts differ")
            all_rows_ok = False
        if rec_costs and (rec["min_repair_cost_min"] != min(rec_costs)
                          or rec["min_repair_cost_max"] != max(rec_costs)):
            errs.append(f"size {size}: cost range differs")
            all_rows_ok = False
        if rec_costs and any(c != size for c in rec_costs):
            errs.append(f"size {size}: some recoverable cost != |D|")
            all_rows_ok = False
    return all_rows_ok and not errs, errs


# -- main verification -------------------------------------------------------

def verify(data: Dict[str, Any]) -> Dict[str, Any]:
    checks: List[Dict[str, Any]] = []
    errors: List[str] = []

    def record(name: str, ok: bool, detail: str = "") -> None:
        checks.append({"check": name, "ok": bool(ok), "detail": detail})
        if not ok:
            errors.append(f"{name}: {detail}")

    worlds = data.get("worlds", {})
    record("world_count", len(worlds) == 7, f"got {len(worlds)}")

    for name, w in worlds.items():
        n = w["n"]
        a = adj_from_edges(n, w["edges"])
        # degree sequence
        degs = sorted(len(x) for x in a)
        record(f"{name}:degree_sequence", degs == w["degree_sequence"], f"{degs} vs {w['degree_sequence']}")
        D = [bfs_dist(n, a, s) for s in range(n)]
        diam = max(max(row) for row in D)
        record(f"{name}:diameter", diam == w["diameter"], f"{diam} vs {w['diameter']}")
        kappa = conn_exact(n, a)
        record(f"{name}:vertex_connectivity", kappa == w["vertex_connectivity"],
               f"{kappa} vs {w['vertex_connectivity']}")
        bv, be = balanced_bounds_exact(n, a)
        bb = w["balanced_boundaries"]
        record(f"{name}:balanced_boundaries",
               bv == bb["min_vertex_boundary"] and be == bb["min_edge_boundary"],
               f"({bv},{be}) vs ({bb['min_vertex_boundary']},{bb['min_edge_boundary']})")
        M = moore(max(degs), diam)
        record(f"{name}:moore_bound", M == w["moore_bound"] and n <= M,
               f"M={M}, n={n}, stored={w['moore_bound']}")
        # Menger recomputation on nonadjacent pairs
        pairs = w["menger"]["nonadjacent_pairs"]
        recomputed_pairs = []
        for s in range(n):
            for t in range(s + 1, n):
                if t in a[s]:
                    continue
                sep = internal_separator_exact(n, a, s, t)
                disj = max_disjoint_exact(n, a, s, t)
                recomputed_pairs.append((s, t, sep, disj))
        got_pairs = sorted((p["s"], p["t"], p["separator"], p["disjoint_paths"]) for p in pairs)
        record(f"{name}:menger_identity",
               sorted(recomputed_pairs) == got_pairs and all(p[2] == p[3] for p in recomputed_pairs),
               f"{len(recomputed_pairs)} nonadjacent pairs")
        seps = [p[2] for p in recomputed_pairs if p[2] is not None]
        stored_min = w["menger"]["min_separator_over_nonadjacent_pairs"]
        record(f"{name}:min_separator",
               (min(seps) if seps else None) == stored_min,
               f"{min(seps) if seps else None} vs {stored_min}")
        # horizon exact recomputation (all pairs)
        h_ok = True
        h_events = 0
        for s in range(n):
            start = 1 << s
            dist = {start: 0}
            q = deque([start])
            while q:
                mask = q.popleft()
                d = dist[mask]
                for i in range(n):
                    if (mask >> i) & 1:
                        continue
                    if any((mask >> j) & 1 for j in a[i]):
                        nm = mask | (1 << i)
                        if nm not in dist:
                            dist[nm] = d + 1; q.append(nm)
            for t in range(n):
                got = min(d for mask, d in dist.items() if (mask >> t) & 1)
                if got != D[s][t]:
                    h_ok = False
                h_events = max(h_events, got)
        record(f"{name}:horizon_all_pairs_eq_distance",
               h_ok and h_events == diam and w["horizon"]["all_pairs_equal_shortest_path_distance"],
               f"max_events={h_events}, diam={diam}")
        # nucleus writable damage recomputation
        ok, errs = nucleus_recompute(w, a)
        record(f"{name}:nucleus_writable_damage", ok, "; ".join(errs))
        nd = w["nucleus_writable_damage"]
        record(f"{name}:nucleus_unrecoverable_size",
               nd["min_unrecoverable_damage_size"] == 3
               and nd["every_recoverable_cost_equals_damage_size"]
               and nd["unrecoverable_exactly_scaffold_supersets"],
               f"min_unrec={nd['min_unrecoverable_damage_size']}")

    # model-level counterexample relations
    if "star8" in worlds and "wagner_M8" in worlds and "cube_Q3" in worlds:
        record("same_diameter_different_connectivity",
               worlds["star8"]["diameter"] == worlds["wagner_M8"]["diameter"] == 2
               and worlds["star8"]["vertex_connectivity"] != worlds["wagner_M8"]["vertex_connectivity"],
               "star8/wagner_M8 diam=2, kappa 1 vs 3")
        record("same_degree_and_connectivity_different_diameter",
               worlds["cube_Q3"]["degree_sequence"] == worlds["wagner_M8"]["degree_sequence"]
               and worlds["cube_Q3"]["vertex_connectivity"] == worlds["wagner_M8"]["vertex_connectivity"] == 3
               and worlds["cube_Q3"]["diameter"] != worlds["wagner_M8"]["diameter"],
               "cube_Q3/wagner_M8 3-regular kappa=3, diam 3 vs 2")
        record("diameter_not_redundancy",
               worlds["complete8"]["diameter"] == 1 and worlds["complete8"]["vertex_connectivity"] == 7
               and worlds["path8"]["diameter"] == 7 and worlds["path8"]["vertex_connectivity"] == 1,
               "complete8 vs path8")
    return {"ok": not errors, "checks": checks, "errors": errors}


def tamper_probes(data: Dict[str, Any]) -> List[Dict[str, Any]]:
    probes: List[Dict[str, Any]] = []

    def probe(name: str, mutate) -> None:
        d = copy.deepcopy(data)
        mutate(d)
        r = verify(d)
        probes.append({"probe": name, "caught": not r["ok"]})

    probe("change_path8_diameter", lambda d: d["worlds"]["path8"].__setitem__("diameter", 6))
    probe("change_star8_connectivity", lambda d: d["worlds"]["star8"].__setitem__("vertex_connectivity", 2))
    probe("change_cycle8_edge_boundary",
          lambda d: d["worlds"]["cycle8"]["balanced_boundaries"].__setitem__("min_edge_boundary", 3))
    probe("change_cube_min_separator",
          lambda d: d["worlds"]["cube_Q3"]["menger"].__setitem__("min_separator_over_nonadjacent_pairs", 2))
    probe("change_path8_horizon_flag",
          lambda d: d["worlds"]["path8"]["horizon"].__setitem__("all_pairs_equal_shortest_path_distance", False))
    probe("change_star8_unrecoverable_size",
          lambda d: d["worlds"]["star8"]["nucleus_writable_damage"].__setitem__("min_unrecoverable_damage_size", 2))
    probe("change_moore_bound",
          lambda d: d["worlds"]["wagner_M8"].__setitem__("moore_bound", 99))
    probe("change_damage_count",
          lambda d: d["worlds"]["path8"]["nucleus_writable_damage"]["by_damage_size"]["3"].__setitem__("recoverable", 8))

    # deeper tamper: alter one reported repair cost range
    def deeper(d):
        d["worlds"]["cycle8"]["nucleus_writable_damage"]["by_damage_size"]["2"]["min_repair_cost_min"] = 1
    probe("change_repair_cost", deeper)
    return probes


def main() -> None:
    data = json.loads(RES.read_text())
    result = verify(data)
    probes = tamper_probes(data)
    all_caught = all(p["caught"] for p in probes)
    out = {
        "ok": result["ok"] and all_caught,
        "checks_total": len(result["checks"]),
        "checks_failed": len(result["errors"]),
        "errors": result["errors"],
        "tamper_probes_total": len(probes),
        "tamper_probes_caught": sum(1 for p in probes if p["caught"]),
        "tamper_probes": probes,
        "checks": result["checks"],
    }
    OUT.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(f"checks: {out['checks_total']} total, {out['checks_failed']} failed")
    print(f"tamper probes: {out['tamper_probes_caught']}/{out['tamper_probes_total']} caught")
    print(f"wrote {OUT}")
    if not out["ok"]:
        for e in result["errors"]:
            print("ERROR:", e)
        for p in probes:
            if not p["caught"]:
                print("TAMPER NOT CAUGHT:", p["probe"])
        raise SystemExit(1)


if __name__ == "__main__":
    main()
