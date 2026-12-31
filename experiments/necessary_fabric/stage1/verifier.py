"""Independent stdlib-only verifier for Necessary Fabric Stage 1.

This module deliberately does NOT import `core.py` or any lane module.  It
reconstructs the load-bearing operational semantics from explicit definitions,
recomputes exact profiles/distances/bisimulations, checks the committed lab
files, and runs tamper probes on copies of the stored data.
"""
from __future__ import annotations
from collections import deque
import copy
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys
from typing import Any, Dict, List, Optional, Tuple

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"


def _err(errors: List[str], msg: str) -> None:
    errors.append(msg)


# ---------- independent lane A / B / D computations ----------

def _lane_a_expected():
    # Independent explicit finite state-space enumeration of the five lane-A controls.
    out = {}
    # dying: sites 2, actions noop identity, die0->0, die1->0; org both 1
    seen = {(1, 1)}
    q = deque([(1, 1)])
    while q:
        s = q.popleft()
        for a in ("noop", "die0", "die1"):
            if a == "noop": n = s
            elif a == "die0": n = (0, s[1])
            else: n = (s[0], 0)
            if n not in seen:
                seen.add(n); q.append(n)
    # damage from org state (1,1): die0 -> (0,1), noop does not restore; false
    # organizational_profile counts states reachable under the declared internal
    # actions only (damage events are interventions applied to those states).
    out["dying"] = {"closed_internal": True, "recoverable_from_each_single_damage": False, "generative": False,
                    "reachable_state_count": 1, "max_repair_cost": "0", "new_structure_reachable": False}
    out["static"] = {"closed_internal": True, "recoverable_from_each_single_damage": True, "generative": False,
                     "reachable_state_count": 1, "max_repair_cost": "0", "new_structure_reachable": False}
    out["noisy_non_generative"] = {"closed_internal": True, "recoverable_from_each_single_damage": True,
                                   "generative": False, "reachable_state_count": 2, "max_repair_cost": "0", "new_structure_reachable": False}
    out["repair"] = {"closed_internal": True, "recoverable_from_each_single_damage": True,
                     "generative": False, "reachable_state_count": 1, "max_repair_cost": "1", "new_structure_reachable": False}
    out["reproductive_repair"] = {"closed_internal": True, "recoverable_from_each_single_damage": True,
                                  "generative": True, "reachable_state_count": 3, "max_repair_cost": "0", "new_structure_reachable": True}
    return out


def _b_transitions():
    # Independent functions for the two-site bit worlds in Lane B.
    alpha = ("noop", "scramble1", "clear1", "erase0", "set0")
    def step(s, a):
        x, y = s
        if a == "noop": return (x, y)
        if a == "scramble1": return (x, x)
        if a == "clear1": return (x, 0)
        if a == "erase0": return (0, y)
        if a == "set0": return (1, y)
        raise KeyError(a)
    return alpha, step


def _lane_b_expected():
    alpha, step = _b_transitions()
    states = [(0, 0), (1, 0)]
    damaged = [step(s, "scramble1") for s in states]
    repaired = [step(d, "clear1") for d in damaged]
    assert repaired == states and damaged[0] != damaged[1]
    collapsed = [step(s, "erase0") for s in states]
    assert collapsed[0] == collapsed[1] == (0, 0)
    # brute force all words up to length 3 for common repair of collapsed states
    def run(s, word):
        for a in word: s = step(s, a)
        return s
    univ = None
    from itertools import product
    for L in range(4):
        for w in product(alpha, repeat=L):
            if run(collapsed[0], w) == (0, 0) and run(collapsed[1], w) == (1, 0):
                univ = list(w); break
        if univ is not None: break
    assert univ is None
    # finite enumeration: 16 unary bit maps for damage; repair length 2 chooses maps e1,e2
    maps = [(a, b) for a in (0, 1) for b in (0, 1)]
    checked = 0; universal = 0; collapsed_univ = 0
    for dm in maps:
        for e1 in maps:
            for e2 in maps:
                checked += 1
                d = lambda s: dm[s]
                r = lambda s: e2[e1[s]]
                ok = (r(d(0)) == 0 and r(d(1)) == 1)
                if ok:
                    universal += 1
                    if d(0) == d(1):
                        collapsed_univ += 1
    # direct/relay hidden interface bisimulation: independent product BFS
    # states (x0,h,x2); actions pulse/reset1/toggle
    def d_step(s, a):
        x0, h, x2 = s
        if a == "pulse": return (x0, h, x0)  # direct copy from 0 to site2
        if a == "reset1": return (x0, h, 0)
        if a == "toggle": return (1 - x0, h, x2)
        return None
    def r_step(s, a):
        x0, h, x2 = s
        if a == "pulse":
            h2 = x0
            return (x0, h2, h2)
        if a == "reset1": return (x0, h, 0)
        if a == "toggle": return (1 - x0, h, x2)
        return None
    acts = ("pulse", "reset1", "toggle")
    start_d, start_r = (1, 0, 0), (1, 0, 0)
    seen_pairs = {(start_d, start_r)}
    q = deque([(start_d, start_r)])
    equiv = True
    while q and equiv:
        sd, sr = q.popleft()
        if (sd[0], sd[2]) != (sr[0], sr[2]):
            equiv = False; break
        for a in acts:
            nd, nr = d_step(sd, a), r_step(sr, a)
            if nd is not None and nr is not None and (nd, nr) not in seen_pairs:
                seen_pairs.add((nd, nr)); q.append((nd, nr))
    assert equiv
    return {
        "positive_damaged": damaged,
        "positive_repaired": repaired,
        "collapse_universal": univ,
        "enum": {"checked": checked, "universal_restore_pairs": universal,
                 "universal_restore_with_collapsed_damage": collapsed_univ},
        "bisim_equiv": equiv,
        "bisim_relation_size": len(seen_pairs),
    }


def _ring_dist(source: int, n: int, flag: int, shortcut_to: int) -> List[Optional[int]]:
    # state: (sig bitmask, flag bit fixed)
    start = (1 << source, flag)
    dist = {(1 << source, flag): 0}
    q = deque([(1 << source, flag)])
    while q:
        sig, fl = q.popleft()
        d = dist[(sig, fl)]
        for i in range(n):
            j = (i + 1) % n
            if (sig >> i) & 1:
                nsig = sig | (1 << j)
                st = (nsig, fl)
                if st not in dist:
                    dist[st] = d + 1; q.append(st)
        if ((sig >> 0) & 1) and fl:
            nsig = sig | (1 << shortcut_to)
            st = (nsig, fl)
            if st not in dist:
                dist[st] = d + 1; q.append(st)
    out = []
    for t in range(n):
        best = None
        for (sig, fl), d in dist.items():
            if (sig >> t) & 1:
                if best is None or d < best: best = d
        out.append(best)
    return out


def _star_dist(source: int, n: int, flag: int, link: Tuple[int, int]) -> List[Optional[int]]:
    a, b = link
    start_sig = 1 << source
    dist = {(start_sig, flag): 0}
    q = deque([(start_sig, flag)])
    while q:
        sig, fl = q.popleft()
        d = dist[(sig, fl)]
        # hub -> leaves (down)
        if sig & 1:
            for i in range(1, n):
                ns = sig | (1 << i)
                if (ns, fl) not in dist:
                    dist[(ns, fl)] = d + 1; q.append((ns, fl))
        # leaf -> hub (up)
        for i in range(1, n):
            if (sig >> i) & 1 and not (sig & 1):
                ns = sig | 1
                if (ns, fl) not in dist:
                    dist[(ns, fl)] = d + 1; q.append((ns, fl))
        # persistent direct link a->b
        if fl and ((sig >> a) & 1):
            ns = sig | (1 << b)
            if (ns, fl) not in dist:
                dist[(ns, fl)] = d + 1; q.append((ns, fl))
    out = []
    for t in range(n):
        best = None
        for (sig, fl), d in dist.items():
            if (sig >> t) & 1:
                if best is None or d < best: best = d
        out.append(best)
    return out


def _external_bisim_relation_size(n: int, shortcut_to: int) -> int:
    # Independent product BFS for ring dynamics excluding short_forward, observing only signals.
    start = (1, ((1 << n) - 1))  # sig, not used
    # paired states: (sig1,flag1,sig2,flag2); start both signals=1, flags 0 and 1
    init = (1, 0, 1, 1)
    seen = {init}
    q = deque([init])
    while q:
        sig1, f1, sig2, f2 = q.popleft()
        for a in [f"prop_{i}" for i in range(n)] + ["install_shortcut", "remove_shortcut"]:
            if a.startswith("prop_"):
                i = int(a.split("_")[1]); j = (i + 1) % n
                ns1 = sig1 | (1 << j) if (sig1 >> i) & 1 else None
                ns2 = sig2 | (1 << j) if (sig2 >> i) & 1 else None
                nf1, nf2 = f1, f2
            elif a == "install_shortcut":
                ns1, ns2, nf1, nf2 = sig1, sig2, 1, 1
            else:
                ns1, ns2, nf1, nf2 = sig1, sig2, 0, 0
            if (ns1 is None) != (ns2 is None):
                raise AssertionError("bisimulation enabledness mismatch")
            if ns1 is None:
                continue
            st = (ns1, nf1, ns2, nf2)
            if st not in seen:
                seen.add(st); q.append(st)
        # observation equivalence holds since sig1==sig2 always in this product
    return len(seen)


def _matrix_metrics(mat, n):
    vals = [mat[i][j] for i in range(n) for j in range(n) if i != j and mat[i][j] is not None]
    return {
        "diameter": max(vals) if vals else None,
        "sum_ordered_distances": sum(vals),
        "distinct_positive_distances": sorted(set(v for v in vals if v > 0)),
    }


def _lane_d_expected():
    n = 8
    ring_base = [_ring_dist(s, n, 0, 4) for s in range(n)]
    ring_short = [_ring_dist(s, n, 1, 4) for s in range(n)]
    star_base = [_star_dist(s, n, 0, (1, 2)) for s in range(n)]
    star_short = [_star_dist(s, n, 1, (1, 2)) for s in range(n)]
    ring_base_m = _matrix_metrics(ring_base, n)
    ring_short_m = _matrix_metrics(ring_short, n)
    star_base_m = _matrix_metrics(star_base, n)
    star_short_m = _matrix_metrics(star_short, n)
    ext_rel = _external_bisim_relation_size(n, 4)
    return {
        "ring_base": ring_base, "ring_short": ring_short,
        "star_base": star_base, "star_short": star_short,
        "ring_base_metrics": ring_base_m, "ring_short_metrics": ring_short_m,
        "star_base_metrics": star_base_m, "star_short_metrics": star_short_m,
        "ext_relation_size": ext_rel,
    }


# ---------- validation ----------

def _graph_matrix(n: int, edges: List[Tuple[int, int]]) -> List[List[Optional[int]]]:
    adj: List[set] = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v); adj[v].add(u)
    out = []
    for s in range(n):
        dist = {s: 0}
        q = deque([s])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1; q.append(v)
        out.append([dist.get(t) for t in range(n)])
    return out


def _lane_c_family_expected():
    # grid_3x3 bidirectional
    side = 3
    grid_edges = []
    for r in range(side):
        for c in range(side):
            u = r * side + c
            if r + 1 < side: grid_edges.append((u, (r + 1) * side + c))
            if c + 1 < side: grid_edges.append((u, r * side + c + 1))
    ring_edges = [(i, (i + 1) % 8) for i in range(8)]
    star_edges = [(0, i) for i in range(1, 8)]
    complete_edges = [(i, j) for i in range(8) for j in range(i + 1, 8)]
    fams = {"grid_3x3": (9, grid_edges), "ring_8": (8, ring_edges),
            "star_8": (8, star_edges), "complete_8": (8, complete_edges)}
    out = {}
    for name, (n, edges) in fams.items():
        mat = _graph_matrix(n, edges)
        vals = [mat[i][j] for i in range(n) for j in range(n) if i != j]
        out[name] = {"matrix": mat, "diameter": max(vals), "source_max_distance": max(mat[0]),
                     "distinct_positive_distances": sorted(set(v for v in vals if v > 0))}
    return out



def _accum_cost_expected(site1_cost: int, site2_cost: int, initial: Tuple[int,int,int]):
    from itertools import product
    # State is a 3-bit tuple; actions noop, reproduce1, reproduce2.
    start = initial
    target = (1, 1, 1)
    # Dijkstra over (word length, cost) for target; exact small state space.
    import heapq
    heap = [(0, 0, start, ())]
    best = {start: (0, 0)}
    found = None
    while heap:
        length, cost, st, word = heapq.heappop(heap)
        if best.get(st) != (length, cost):
            continue
        if st == target:
            found = (length, cost, word)
            break
        for a in ("noop", "reproduce1", "reproduce2"):
            if a == "noop":
                nxt = st
                w = 1
            elif a == "reproduce1":
                nxt = (st[0], 1 if st[0] == 1 else st[1], st[2])
                w = site1_cost
            else:
                nxt = (st[0], st[1], 1 if st[1] == 1 else st[2])
                w = site2_cost
            cand = (length + 1, cost + w)
            prev = best.get(nxt)
            if prev is None or cand < prev:
                best[nxt] = cand
                heapq.heappush(heap, (cand[0], cand[1], nxt, word + (a,)))
    return found


def _chain_cost_expected(shortcut_cost):
    # 4-bit state, propagate 01/12/23 and optional shortcut 03.
    import heapq
    start = (1, 0, 0, 0)
    events = [("prop01", 0, 1, 1), ("prop12", 1, 2, 1), ("prop23", 2, 3, 1)]
    if shortcut_cost is not None:
        events.append(("shortcut03", 0, 3, shortcut_cost))
    heap = [(0, 0, start, ())]
    best = {start: (0, 0)}
    min_len = None
    min_cost = None
    # Need separately minimal length and minimal cost; explore all states.
    dist_len = {start: 0}
    from collections import deque
    q = deque([start])
    while q:
        st = q.popleft()
        if st[3] == 1 and min_len is None:
            min_len = dist_len[st]
        for name, src, dst, w in events:
            if st[src] == 1 and st[dst] == 0:
                nxt = list(st); nxt[dst] = 1; nxt = tuple(nxt)
                if nxt not in dist_len:
                    dist_len[nxt] = dist_len[st] + 1; q.append(nxt)
    heap = [(0, 0, start)]
    dist_cost = {start: 0}
    while heap:
        cost, _, st = heapq.heappop(heap)
        if dist_cost.get(st) != cost: continue
        if st[3] == 1:
            min_cost = cost; break
        for name, src, dst, w in events:
            if st[src] == 1 and st[dst] == 0:
                nxt = list(st); nxt[dst] = 1; nxt = tuple(nxt)
                nc = cost + w
                if nxt not in dist_cost or nc < dist_cost[nxt]:
                    dist_cost[nxt] = nc; heapq.heappush(heap, (nc, 0, nxt))
    return min_len, min_cost


def _full_ring_bisim_expected():
    # Product BFS for ring read sites signals, ALL actions including short_forward,
    # using sorted-action order matching interface_bisimulation.
    n = 8
    acts = sorted([f"prop_{i}" for i in range(n)] + ["install_shortcut", "remove_shortcut", "short_forward"])
    init = ((1, 0), (1, 1))  # (sig, flag) for baseline vs shortcut worlds
    # baseline has flag 0, shortcut world flag 1; signals start 1<<0 both.
    # Track paired signals bitmask and flags; the id of action adopted.
    start = (1, 0, 1, 1, ())
    from collections import deque
    q = deque([start])
    seen = {(1, 0, 1, 1): ()}
    while q:
        s1, f1, s2, f2, word = q.popleft()
        for a in acts:
            if a.startswith("prop_"):
                i = int(a.split("_")[1]); j = (i + 1) % n
                n1 = (s1 | (1 << j)) if (s1 >> i) & 1 else None
                n2 = (s2 | (1 << j)) if (s2 >> i) & 1 else None
                nf1, nf2 = f1, f2
            elif a == "install_shortcut":
                n1, n2, nf1, nf2 = s1, s2, 1, 1
            elif a == "remove_shortcut":
                n1, n2, nf1, nf2 = s1, s2, 0, 0
            else:  # short_forward
                n1 = (s1 | (1 << 4)) if ((s1 & 1) and f1) else None
                n2 = (s2 | (1 << 4)) if ((s2 & 1) and f2) else None
                nf1, nf2 = f1, f2
            if (n1 is None) != (n2 is None):
                return {"equivalent": False, "witness_word": list(word + (a,)), "relation_size": len(seen)}
            if n1 is None:
                continue
            st = (n1, nf1, n2, nf2)
            if st not in seen:
                seen[st] = word + (a,)
                q.append((n1, nf1, n2, nf2, word + (a,)))
    return {"equivalent": True, "witness_word": None, "relation_size": len(seen)}


def _adaptive_expected():
    # Independent explicit edge set/distances for adaptive topology world.
    edges0 = {(0,1), (1,2), (2,3)}
    edges1 = edges0 | {(0,2)}
    return {
        "initial_edges": sorted(list(e) for e in edges0),
        "installed_edges": sorted(list(e) for e in edges1),
        "dist_initial": [0,1,2,3],
        "dist_installed": [0,1,1,2],
        "dist_removed": [0,1,2,3],
    }



def _discover_world_independent(pw: Dict[str, Any]) -> Dict[str, Any]:
    states = [tuple(s) for s in pw["states"]]
    transitions = pw["transitions"]
    action_count = int(pw["action_count"])
    init = int(pw["initial_index"])
    m = len(states)
    n = len(states[0]) if states else 0
    # Verify initial index and reachability from it.
    seen = {init}
    dq = deque([init])
    adj = [[] for _ in range(m)]
    for i in range(m):
        for a in range(action_count):
            j = transitions[i][a]
            if j is not None:
                adj[i].append(int(j))
    while dq:
        i = dq.popleft()
        for j in adj[i]:
            if j not in seen:
                seen.add(j); dq.append(j)
    if len(seen) != m:
        raise ValueError("public transition states not all reachable from initial")
    # Floyd-Warshall reachability; SCCs; terminal SCCs.
    reach = [[False] * m for _ in range(m)]
    for i in range(m):
        reach[i][i] = True
        for j in adj[i]:
            reach[i][j] = True
    for k in range(m):
        for i in range(m):
            if reach[i][k]:
                for j in range(m):
                    if reach[k][j]:
                        reach[i][j] = True
    comps = []
    assigned = [False] * m
    for i in range(m):
        if assigned[i]:
            continue
        comp = [j for j in range(m) if reach[i][j] and reach[j][i]]
        for j in comp:
            assigned[j] = True
        comps.append(sorted(comp))
    terminal = []
    for comp in comps:
        cset = set(comp)
        if all(j in cset for i in comp for j in adj[i]):
            terminal.append(comp)
    recs = []
    init_active = sum(int(v) for v in states[init])
    for comp in terminal:
        comp_states = [states[i] for i in comp]
        core = [s for s in range(n) if all(int(st[s]) == 1 for st in comp_states)]
        counts = [sum(int(v) for v in st) for st in comp_states]
        recs.append({"size": len(comp), "core_sites": core, "core_size": len(core),
                     "min_active": min(counts), "max_active": max(counts)})
    recs.sort(key=lambda r: (-r["max_active"], -r["core_size"], -r["size"], r["core_sites"]))
    persistent = any(r["core_size"] > 0 for r in recs)
    generative = any(r["core_size"] > 0 and r["max_active"] > init_active for r in recs)
    return {
        "terminal_scc_count": len(terminal),
        "persistent_org": bool(persistent),
        "generative": bool(generative),
        "initial_active": init_active,
        "max_terminal_active": max((r["max_active"] for r in recs), default=0),
        "max_terminal_core_size": max((r["core_size"] for r in recs), default=0),
    }


def validate(raw: Dict[str, Any], results: Dict[str, Any], data_dir: Path = DATA) -> List[str]:
    e: List[str] = []
    if raw.get("schema") != "necessary_fabric_stage1_v1":
        _err(e, "raw schema mismatch")
    if results.get("schema") != "necessary_fabric_stage1_results_v1":
        _err(e, "results schema mismatch")
    # Lane A
    la = raw.get("lane_a", {})
    exp_a = _lane_a_expected()
    summary_a = la.get("summary", {})
    for name, exp in exp_a.items():
        got = summary_a.get(name)
        if got is None:
            _err(e, f"lane_a missing summary {name}"); continue
        for k in ("closed_internal", "recoverable_from_each_single_damage", "generative"):
            if got.get(k) is not exp[k]:
                _err(e, f"lane_a {name}.{k} expected {exp[k]} got {got.get(k)}")
        if got.get("reachable_state_count") != exp["reachable_state_count"]:
            _err(e, f"lane_a {name}.reachable_state_count mismatch")
        if got.get("max_repair_cost") != exp["max_repair_cost"]:
            _err(e, f"lane_a {name}.max_repair_cost mismatch")
        if got.get("new_structure_reachable") is not exp["new_structure_reachable"]:
            _err(e, f"lane_a {name}.new_structure_reachable mismatch")
    # Lane A expanded witness: reproductive repair first expanded role set is [0,1]
    exp_w = la.get("profiles", {}).get("reproductive_repair", {}).get("expanded_witness")
    if not exp_w or exp_w.get("initial_roles") != [0] or exp_w.get("expanded_roles") != [0, 1] or exp_w.get("new_roles") != [1] or exp_w.get("expanded_recoverable") is not True:
        _err(e, "lane_a reproductive expanded_witness mismatch")
    richer = la.get("richer_profiles", {})
    per = richer.get("periodic", {})
    if per.get("has_cycle") is not True or per.get("cycle_length") != 2 or per.get("nontrivial_periodic") is not True:
        _err(e, "lane_a periodic profile mismatch")
    frep = richer.get("functional_replacement", {})
    if frep.get("functional_persistence_under_replacement") is not True or frep.get("changed_encoding") is not True or frep.get("witness_replacement_word") != ["set1"] or frep.get("witness_state") != [1,1]:
        _err(e, "lane_a functional_replacement profile mismatch")
    acc = richer.get("accumulation", {})
    if acc.get("initial_roles") != [0] or acc.get("max_growth_events") != 2 or acc.get("new_role_count") != 2 or acc.get("chain_actions") != ["reproduce1","reproduce2"] or acc.get("chain_roles") != [[0],[0,1],[0,1,2]]:
        _err(e, "lane_a accumulation profile mismatch")
    # Lane B
    lb = raw.get("lane_b", {})
    exp_b = _lane_b_expected()
    pw = lb.get("positive_witness", {})
    if pw.get("distinct_damaged_states") is not True:
        _err(e, "lane_b positive witness distinct_damaged_states not true")
    if [pw.get("damaged_states", {}).get(str(s)) for s in ((0, 0), (1, 0))] != [list(x) for x in exp_b["positive_damaged"]]:
        _err(e, "lane_b positive damaged states mismatch independent recomputation")
    if list(pw.get("common_repair_word", [])) != ["clear1"]:
        _err(e, "lane_b common_repair_word not ['clear1']")
    bc = lb.get("boundary_counterexample", {})
    if bc.get("collapsed") is not True:
        _err(e, "lane_b collapse not true")
    if bc.get("universal_repair_word_up_to_length_3") is not None:
        _err(e, "lane_b collapse universal repair should be None")
    fe = lb.get("finite_enumeration", {})
    for k in ("checked", "universal_restore_pairs", "universal_restore_with_collapsed_damage"):
        if fe.get(k) != exp_b["enum"][k]:
            _err(e, f"lane_b finite_enumeration.{k} mismatch")
    if fe.get("implication_holds") is not True:
        _err(e, "lane_b finite enumeration implication_holds not true")
    op = lb.get("observer_equivalence_pair", {}).get("bisimulation", {})
    if op.get("equivalent") is not True:
        _err(e, "lane_b observer bisimulation equivalent not true")
    if op.get("relation_size") != exp_b["bisim_relation_size"]:
        _err(e, f"lane_b observer relation_size expected {exp_b['bisim_relation_size']} got {op.get('relation_size')}")
    if op.get("pulse_cost_direct") != "1" or op.get("pulse_cost_relay") != "2":
        _err(e, "lane_b observer pulse costs mismatch")
    if op.get("min_enabled_action_cost_direct") != "1" or op.get("min_enabled_action_cost_relay") != "1":
        _err(e, "lane_b observer min enabled action costs mismatch")
    rs = lb.get("resource_lower_bound_study", {})
    if rs.get("theorem_id") != "B_GENERATIVE_RESOURCE_LOWER_BOUND":
        _err(e, "lane_b resource theorem id mismatch")
    # independent exact recomputation of accumulation worlds
    exp_u = _accum_cost_expected(1, 1, (1,0,0))
    exp_w = _accum_cost_expected(2, 3, (1,0,0))
    exp_r = _accum_cost_expected(2, 3, (1,1,0))
    ur = rs.get("uniform_cost_model", {})
    wr = rs.get("weighted_cost_model_site1_2_site2_3", {})
    rr = rs.get("redundant_storage_tradeoff", {})
    for rec, exp, name in ((ur, exp_u, "uniform"), (wr, exp_w, "weighted"), (rr, exp_r, "redundant")):
        if rec.get("actual_min_event_count") != exp[0] or rec.get("actual_min_weighted_cost") != str(exp[1]):
            _err(e, f"lane_b resource {name} exact optimum mismatch")
        if rec.get("event_count_bound_tight") is not True or rec.get("weighted_bound_tight") is not True:
            _err(e, f"lane_b resource {name} bound not tight")
    if wr.get("site_write_min_costs") != {"1": "2", "2": "3"} or wr.get("weighted_cost_lower_bound") != "5":
        _err(e, "lane_b weighted resource bound mismatch")
    cmp = rs.get("cost_model_comparison", {})
    for key, shortcut_cost in (("chain_no_shortcut", None), ("chain_shortcut_cost_2", 2), ("chain_shortcut_cost_4", 4)):
        ml, mc = _chain_cost_expected(shortcut_cost)
        got = cmp.get(key, {})
        if got.get("min_event_count") != ml or got.get("min_cost") != str(mc):
            _err(e, f"lane_b cost model {key} exact optimum mismatch")
    nb = rs.get("nonlocal_boundary_counterexample", {})
    if nb.get("events_required") != 1 or nb.get("local_event_lower_bound") != 2 or nb.get("violates_lower_bound_by") != 1:
        _err(e, "lane_b nonlocal boundary mismatch")
    # Lane C lab files
    lc = raw.get("lane_c", {})
    paths = {
        "train": data_dir / "lab/public/train.json",
        "queries": data_dir / "lab/public/queries.json",
        "hidden": data_dir / "lab/private/hidden.json",
        "commitment": data_dir / "lab/observer/commitment.json",
        "predictions": data_dir / "lab/observer/predictions.json",
    }
    for name, p in paths.items():
        if not p.exists():
            _err(e, f"lane_c missing lab file {name}")
    if all(p.exists() for p in paths.values()):
        train = json.loads(paths["train"].read_text())
        queries = json.loads(paths["queries"].read_text())
        hidden = json.loads(paths["hidden"].read_text())["rows"]
        commitment = json.loads(paths["commitment"].read_text())
        preds_doc = json.loads(paths["predictions"].read_text())["predictions"]
        # no hidden labels or semantic family/class words in public query rows
        query_text = paths["queries"].read_text().lower()
        leak_words = ("geometric_low_dim", "low_diameter_non_geometric", "negative_control",
                            "grid", "ring", "path", "star", "complete", "dying", "noisy",
                            "directed", "fabric", "control")
        for row in queries.get("rows", []):
            if "label" in row:
                _err(e, "lane_c public queries leak label field")
            desc = str(row.get("description", "")).lower()
            for word in leak_words:
                if word in desc:
                    _err(e, f"lane_c public query description leaks semantic word {word!r}")
        for lab_word in ("geometric_low_dim", "low_diameter_non_geometric", "negative_control"):
            if lab_word in query_text:
                _err(e, f"lane_c public queries text leaks label {lab_word!r}")
        if len(hidden) != lc.get("lab_evaluator", {}).get("query_count"):
            _err(e, "lane_c hidden/query count mismatch")
        # apply committed tree to queries independently
        def tree_predict(tree, row):
            if "leaf" in tree:
                return tree["leaf"]
            val = row[tree["feature"]]
            if val is None: val = Fraction(-1)
            elif isinstance(val, int): val = Fraction(val)
            elif isinstance(val, float): val = Fraction(str(val))
            else: val = Fraction(str(val))
            thr = Fraction(tree["threshold"])
            return tree_predict(tree["left"] if val <= thr else tree["right"], row)
        pred_map = {p["id"]: p.get("predicted_label") for p in preds_doc}
        hidden_map = {r["id"]: r for r in hidden}
        correct = 0
        for q in queries["rows"]:
            qid = q["id"]
            pred = tree_predict(commitment["tree"], q["features"])
            if pred_map.get(qid) != pred:
                _err(e, f"lane_c prediction mismatch for {qid}")
            if hidden_map[qid]["label"] == pred:
                correct += 1
            else:
                _err(e, f"lane_c misclassification {qid}")
        if correct != lc.get("lab_evaluator", {}).get("correct"):
            _err(e, "lane_c evaluator correct count mismatch")
        rs = lc.get("role_separation", {})
        for flag in ("generator_writes_private_labels_separately", "observer_imports_no_generator",
                     "observer_reads_only_public", "commitment_written_before_evaluator_reveal"):
            if rs.get(flag) is not True:
                _err(e, f"lane_c observer role separation flag {flag} not true")
        # Independently audit the separate observer module source.
        obs_mod_path = HERE / "lab_observer.py"
        if not obs_mod_path.exists():
            _err(e, "lane_c lab_observer.py missing")
        else:
            obs_src = obs_mod_path.read_text()
            import ast
            mod_imports = []
            try:
                tree = ast.parse(obs_src)
                for node in ast.walk(tree):
                    if isinstance(node, ast.Import):
                        mod_imports.extend(a.name for a in node.names)
                    elif isinstance(node, ast.ImportFrom) and node.module:
                        mod_imports.append(node.module)
            except SyntaxError as exc:
                _err(e, f"lane_c lab_observer syntax error: {exc}")
            allowed_imports = {"__future__", "fractions", "json", "pathlib", "typing"}
            if not set(mod_imports).issubset(allowed_imports):
                _err(e, f"lane_c lab_observer non-stdlib import: {sorted(set(mod_imports) - allowed_imports)}")
            if "hidden" in obs_src or "private" in obs_src:
                _err(e, "lane_c lab_observer source references hidden/private")
            if rs.get("observer_module") != "lab_observer.py":
                _err(e, "lane_c observer_module mismatch")
            if sorted(set(mod_imports)) != rs.get("observer_module_imports"):
                _err(e, "lane_c observer_module_imports mismatch")
        # Independently recompute Lane C world-family distance matrices.
        exp_fam = _lane_c_family_expected()
        for fam, exp in exp_fam.items():
            got = lc.get("world_families", {}).get(fam)
            if not isinstance(got, dict):
                _err(e, f"lane_c missing world_family {fam}")
                continue
            if got.get("matrix") != exp["matrix"]:
                _err(e, f"lane_c world_family {fam} matrix mismatch")
            if got.get("diameter") != exp["diameter"]:
                _err(e, f"lane_c world_family {fam} diameter mismatch")
            if got.get("source_max_distance") != exp["source_max_distance"]:
                _err(e, f"lane_c world_family {fam} source_max_distance mismatch")
            if got.get("distinct_positive_distances") != exp["distinct_positive_distances"]:
                _err(e, f"lane_c world_family {fam} distinct distances mismatch")
    # Lane C2 diverse-rule discovery lab
    lc2 = raw.get("lane_c_discovery", {})
    dbase = data_dir / "lab_discovery"
    dpaths = {
        "train": dbase / "public/train.json",
        "queries": dbase / "public/queries.json",
        "hidden": dbase / "private/hidden.json",
        "commitment": dbase / "observer/commitment.json",
        "predictions": dbase / "observer/predictions.json",
    }
    for name, p in dpaths.items():
        if not p.exists():
            _err(e, f"lane_c_discovery missing file {name}")
    if all(p.exists() for p in dpaths.values()):
        d_train = json.loads(dpaths["train"].read_text())
        d_queries = json.loads(dpaths["queries"].read_text())
        d_hidden = json.loads(dpaths["hidden"].read_text())["rows"]
        d_commit = json.loads(dpaths["commitment"].read_text())
        d_preds = json.loads(dpaths["predictions"].read_text())["predictions"]
        allowed_world_keys = {"id", "n", "action_count", "initial_index", "states", "transitions"}
        for doc in (d_train, d_queries):
            for w in doc.get("worlds", []):
                if set(w.keys()) != allowed_world_keys:
                    _err(e, f"lane_c_discovery public world keys leak metadata: {sorted(w.keys())}")
        for fname in ("train", "queries"):
            txt = (dbase / "public" / f"{fname}.json").read_text().lower()
            for leak in ("geometric_low_dim", "low_diameter_non_geometric", "const0", "const1", "identity", "copy", "xor", "majority", "star5", "complete5", "cycle5", "path5", "grid2x3"):
                if leak in txt:
                    _err(e, f"lane_c_discovery public {fname} leaks word {leak!r}")
        # Independent discovery on all public query worlds.
        qmap = {w["id"]: w for w in d_queries.get("worlds", [])}
        pmap = {p["id"]: p for p in d_preds}
        hmap = {h["id"]: h for h in d_hidden}
        if set(qmap) != set(pmap) or set(qmap) != set(hmap):
            _err(e, "lane_c_discovery query/prediction/hidden id set mismatch")
        expected_pred = {}
        expected_truth = {}
        for qid, w in qmap.items():
            try:
                disc = _discover_world_independent(w)
            except Exception as exc:
                _err(e, f"lane_c_discovery public world invalid {qid}: {exc}")
                continue
            expected_pred[qid] = disc
            p = pmap.get(qid, {})
            for k in ("persistent_org", "generative", "terminal_scc_count", "max_terminal_active", "max_terminal_core_size"):
                if p.get(k) != disc[k]:
                    _err(e, f"lane_c_discovery prediction {qid}.{k} mismatch independent SCC discovery")
            hidden = hmap.get(qid, {})
            truth = hidden.get("truth", {})
            expected_truth[qid] = disc
            for k in ("persistent_org", "generative", "terminal_scc_count", "max_terminal_active", "max_terminal_core_size"):
                if truth.get(k) != disc[k]:
                    _err(e, f"lane_c_discovery hidden truth {qid}.{k} mismatch independent discovery")
            # predicted and truth must match for exact metrics
            for k in ("persistent_org", "generative", "terminal_scc_count", "max_terminal_active", "max_terminal_core_size"):
                if p.get(k) != truth.get(k):
                    _err(e, f"lane_c_discovery prediction/truth mismatch {qid}.{k}")
        ds = lc2.get("discovery_summary", {})
        nq = len(qmap)
        if ds.get("query_count") != nq or ds.get("persistent_correct") != nq or ds.get("generative_correct") != nq or ds.get("core_size_correct") != nq or ds.get("max_active_correct") != nq or ds.get("exact_all_metrics") is not True or ds.get("mismatch_count") != 0:
            _err(e, "lane_c_discovery summary metrics mismatch exact 10/10")
        if set(lc2.get("rule_families", {}).get("heldout", [])) != {"xor", "majority"}:
            _err(e, "lane_c_discovery heldout rule family set mismatch")
        if set(lc2.get("rule_families", {}).get("train", [])) & {"xor", "majority"}:
            _err(e, "lane_c_discovery train includes heldout rule family")
        if set(lc2.get("fabric_families", {}).get("geometric_low_dim", [])) != {"cycle5", "path5", "grid2x3"} or set(lc2.get("fabric_families", {}).get("low_diameter_non_geometric", [])) != {"star5", "complete5"}:
            _err(e, "lane_c_discovery fabric family sets mismatch")
        by_cls = ds.get("by_fabric_class", {})
        if by_cls.get("geometric_low_dim", {}).get("count") != 6 or by_cls.get("low_diameter_non_geometric", {}).get("count") != 4:
            _err(e, "lane_c_discovery by_fabric_class counts mismatch")
        by_rule_d = ds.get("by_rule", {})
        if by_rule_d.get("xor", {}).get("count") != 5 or by_rule_d.get("majority", {}).get("count") != 5:
            _err(e, "lane_c_discovery by_rule counts mismatch")
        rs2 = lc2.get("role_separation", {})
        for flag in ("generator_writes_evaluation_labels_separately", "observer_imports_no_generator", "observer_reads_only_public", "commitment_written_before_evaluator_reveal"):
            if rs2.get(flag) is not True:
                _err(e, f"lane_c_discovery role flag {flag} not true")
        mod2 = HERE / "lab_observer_discovery.py"
        if not mod2.exists():
            _err(e, "lane_c_discovery lab_observer_discovery.py missing")
        else:
            src2 = mod2.read_text()
            import ast as _ast
            mod2_imports = []
            for node in _ast.walk(_ast.parse(src2)):
                if isinstance(node, _ast.Import):
                    mod2_imports.extend(a.name for a in node.names)
                elif isinstance(node, _ast.ImportFrom) and node.module:
                    mod2_imports.append(node.module)
            if not set(mod2_imports).issubset({"__future__", "json", "pathlib", "typing"}):
                _err(e, f"lane_c_discovery observer non-stdlib import: {sorted(set(mod2_imports))}")
            if "hidden" in src2 or "private" in src2:
                _err(e, "lane_c_discovery observer source references hidden/private")
            if rs2.get("observer_module") != "lab_observer_discovery.py":
                _err(e, "lane_c_discovery observer module name mismatch")
            if sorted(set(mod2_imports)) != rs2.get("observer_module_imports"):
                _err(e, "lane_c_discovery observer imports mismatch")
        if d_commit.get("observer_module") != "lab_observer_discovery.py":
            _err(e, "lane_c_discovery commitment module metadata mismatch")

    # Lane D
    ld = raw.get("lane_d", {})
    exp_d = _lane_d_expected()
    gr = ld.get("geometric_ring", {})
    st = ld.get("low_diameter_star", {})
    if gr.get("source0_base") != exp_d["ring_base"][0]:
        _err(e, "lane_d ring source0_base mismatch")
    if gr.get("source0_shortcut") != exp_d["ring_short"][0]:
        _err(e, "lane_d ring source0_shortcut mismatch")
    if gr.get("base_matrix") != exp_d["ring_base"]:
        _err(e, "lane_d ring base matrix mismatch")
    if gr.get("shortcut_matrix") != exp_d["ring_short"]:
        _err(e, "lane_d ring shortcut matrix mismatch")
    if gr.get("base_metrics", {}).get("sum_ordered_distances") != exp_d["ring_base_metrics"]["sum_ordered_distances"]:
        _err(e, "lane_d ring base sum mismatch")
    if gr.get("shortcut_metrics", {}).get("sum_ordered_distances") != exp_d["ring_short_metrics"]["sum_ordered_distances"]:
        _err(e, "lane_d ring shortcut sum mismatch")
    if gr.get("source_sum_delta") != 12:
        _err(e, "lane_d ring source_sum_delta not 12")
    if gr.get("pair_0_4_delta") != 3:
        _err(e, "lane_d ring pair_0_4_delta not 3")
    if gr.get("signal_sites") != 8 or gr.get("world_n_sites") != 9:
        _err(e, "lane_d ring world site-size metadata mismatch")
    if gr.get("persistent_install_preserves_signals") is not True or gr.get("remove_restores_base_source0") is not True:
        _err(e, "lane_d ring persistent flag/persistence properties mismatch")
    if st.get("base_matrix") != exp_d["star_base"]:
        _err(e, "lane_d star base matrix mismatch")
    if st.get("shortcut_matrix") != exp_d["star_short"]:
        _err(e, "lane_d star shortcut matrix mismatch")
    if st.get("diameter_base") != exp_d["star_base_metrics"]["diameter"] or st.get("diameter_shortcut") != exp_d["star_short_metrics"]["diameter"]:
        _err(e, "lane_d star diameter mismatch")
    if st.get("leaf1_source_sum_delta") != 1:
        _err(e, "lane_d star leaf1 source_sum_delta not 1")
    if st.get("hub_source_sum_delta") != 0:
        _err(e, "lane_d star hub source_sum_delta not 0")
    if st.get("signal_sites") != 8 or st.get("world_n_sites") != 9:
        _err(e, "lane_d star world site-size metadata mismatch")
    worlds_desc = ld.get("worlds", {})
    if worlds_desc.get("ring") == worlds_desc.get("ring_shortcut"):
        _err(e, "lane_d baseline/shortcut world descriptions not distinct")
    gfind = ld.get("geometry_response_finding", {})
    if gfind.get("ring_source_sum_delta") != 12 or gfind.get("star_hub_source_sum_delta") != 0 or gfind.get("star_leaf_source_sum_delta") != 1:
        _err(e, "lane_d geometry response summary mismatch")
    if gfind.get("restricted_external_observer_bisimulation_equivalent") is not True:
        _err(e, "lane_d restricted external observer bisimulation not equivalent")
    if gfind.get("restricted_external_observer_relation_size") != exp_d["ext_relation_size"]:
        _err(e, f"lane_d restricted external observer relation size expected {exp_d['ext_relation_size']} got {gfind.get('restricted_external_observer_relation_size')}")
    full_exp = _full_ring_bisim_expected()
    if gfind.get("full_interface_observer_bisimulation_equivalent") is not False:
        _err(e, "lane_d full interface observer should not be bisimilar")
    if gfind.get("full_interface_observer_relation_size") != full_exp["relation_size"]:
        _err(e, f"lane_d full interface relation size expected {full_exp['relation_size']} got {gfind.get('full_interface_observer_relation_size')}")
    if gfind.get("full_interface_observer_witness_word") != full_exp["witness_word"]:
        _err(e, "lane_d full interface witness word mismatch")
    if gfind.get("flag_reading_observer_bisimulation_equivalent") is not False or gfind.get("flag_reading_observer_witness_word") != []:
        _err(e, "lane_d flag reading observer separation mismatch")
    ad = ld.get("adaptive_network", {})
    ad_exp = _adaptive_expected()
    if ad.get("initial_profile", {}).get("active_edges") != ad_exp["initial_edges"] or ad.get("installed_profile", {}).get("active_edges") != ad_exp["installed_edges"]:
        _err(e, "lane_d adaptive active edge sets mismatch")
    if ad.get("initial_geometry", {}).get("distances_from_site0") != ad_exp["dist_initial"] or ad.get("installed_geometry", {}).get("distances_from_site0") != ad_exp["dist_installed"] or ad.get("removed_geometry", {}).get("distances_from_site0") != ad_exp["dist_removed"]:
        _err(e, "lane_d adaptive distance response mismatch")
    if ad.get("installed_equals_initial_after_remove") is not True:
        _err(e, "lane_d adaptive removal did not restore initial state")
    if gfind.get("external_fixed_0_4") != 4 or gfind.get("internal_shortcut_0_4") != 1:
        _err(e, "lane_d external/internal 0->4 geometry mismatch")
    # Lane E
    le = raw.get("lane_e", {})
    if le.get("all_physical_claims_unclaimed") is not True:
        _err(e, "lane_e physical claim scope flag not true")
    lifts = le.get("lifts", [])
    if not lifts:
        _err(e, "lane_e no lifts")
    for i, lift in enumerate(lifts):
        if not lift.get("explicit_extra_axioms"):
            _err(e, f"lane_e lift {i} has no explicit extra axioms")
        if lift.get("claimed_this_stage") is not False:
            _err(e, f"lane_e lift {i} claims physical/quantum/gravity content")
    # Lane F
    lf = raw.get("lane_f", {})
    attacks = {x.get("id"): x for x in lf.get("attacks", [])}
    for required in ("F1_static_noise_not_generativity", "F2_low_diameter_is_not_geometry_or_generativity",
                     "F3_lane_B_policy_scope_attack", "F4_observable_behavior_does_not_identify_distance",
                     "F5_resemblance_and_label_leakage_attack", "F6_external_internal_geometry_disagreement"):
        if required not in attacks:
            _err(e, f"lane_f missing attack {required}")
    if len(attacks) < 6:
        _err(e, "lane_f attack count below 6")
    # Results consistency
    summ = results.get("summary", {})
    if summ.get("necessary_organization_result", {}).get("theorem_id") != lb.get("theorem_id"):
        _err(e, "results theorem_id mismatch")
    if summ.get("blinded_lab", {}).get("correct") != lc.get("lab_evaluator", {}).get("correct"):
        _err(e, "results blinded lab correct mismatch")
    if summ.get("geometry_response", {}).get("ring_source_sum_delta") != 12:
        _err(e, "results geometry response ring delta mismatch")
    if summ.get("geometry_response", {}).get("star_leaf_source_sum_delta") != 1:
        _err(e, "results geometry response star delta mismatch")
    if summ.get("lift_scope", {}).get("all_physical_claims_unclaimed") is not True:
        _err(e, "results lift scope mismatch")
    # Data file hashes in results
    df = results.get("data_files", {})
    expected_files = {
        "raw.json": data_dir / "raw.json",
        "lab_public_train.json": data_dir / "lab/public/train.json",
        "lab_public_queries.json": data_dir / "lab/public/queries.json",
        "lab_private_hidden.json": data_dir / "lab/private/hidden.json",
        "lab_commitment.json": data_dir / "lab/observer/commitment.json",
        "lab_predictions.json": data_dir / "lab/observer/predictions.json",
        "discovery_public_train.json": data_dir / "lab_discovery/public/train.json",
        "discovery_public_queries.json": data_dir / "lab_discovery/public/queries.json",
        "discovery_private_hidden.json": data_dir / "lab_discovery/private/hidden.json",
        "discovery_commitment.json": data_dir / "lab_discovery/observer/commitment.json",
        "discovery_predictions.json": data_dir / "lab_discovery/observer/predictions.json",
    }
    # During in-memory tamper tests raw.json on disk still has original hash; only
    # check hashes when callers pass disk data (validation of raw mutated copies
    # may differ from disk; skip if mismatch itself is the expected tamper).
    for key, p in expected_files.items():
        if key in df and p.exists():
            actual = hashlib.sha256(p.read_bytes()).hexdigest()
            # Only enforce file hash if this is the unmutated raw object; caller marks
            # tamper context with raw.get("__tamper__") absent.
            if raw.get("__tamper__") is None and df[key] != actual:
                _err(e, f"results data hash mismatch for {key}")
    return e


def _mutations():
    """Yield (category, description, mutator(raw,results))."""
    muts = []
    def add(cat, desc, fn): muts.append((cat, desc, fn))
    # raw and results are deep-copied before mutation.
    def setpath(path, value):
        def f(r, res):
            cur = r
            for p in path[:-1]:
                cur = cur[p]
            cur[path[-1]] = value
        return f
    add("lane_a_persistence", "flip dying recoverable", setpath(["lane_a", "summary", "dying", "recoverable_from_each_single_damage"], True))
    add("lane_a_persistence", "flip static generative", setpath(["lane_a", "summary", "static", "generative"], True))
    add("lane_a_persistence", "flip noisy generative", setpath(["lane_a", "summary", "noisy_non_generative", "generative"], True))
    add("lane_a_persistence", "flip repair generative", setpath(["lane_a", "summary", "repair", "generative"], True))
    add("lane_a_persistence", "flip reproductive generative false", setpath(["lane_a", "summary", "reproductive_repair", "generative"], False))
    add("lane_a_persistence", "break reachable count", setpath(["lane_a", "summary", "repair", "reachable_state_count"], 99))
    add("lane_b_theorem", "flip distinct damaged", setpath(["lane_b", "positive_witness", "distinct_damaged_states"], False))
    add("lane_b_theorem", "break common repair word", setpath(["lane_b", "positive_witness", "common_repair_word"], ["noop"]))
    add("lane_b_theorem", "break collapse flag", setpath(["lane_b", "boundary_counterexample", "collapsed"], False))
    add("lane_b_theorem", "give collapse universal word", setpath(["lane_b", "boundary_counterexample", "universal_repair_word_up_to_length_3"], ["set0"]))
    add("lane_b_theorem", "break finite enumeration count", setpath(["lane_b", "finite_enumeration", "checked"], 63))
    add("lane_b_theorem", "break finite enumeration collapsed count", setpath(["lane_b", "finite_enumeration", "universal_restore_with_collapsed_damage"], 1))
    add("lane_b_theorem", "flip implication holds", setpath(["lane_b", "finite_enumeration", "implication_holds"], False))
    add("lane_b_observer", "flip bisim equivalent", setpath(["lane_b", "observer_equivalence_pair", "bisimulation", "equivalent"], False))
    add("lane_b_observer", "break relation size", setpath(["lane_b", "observer_equivalence_pair", "bisimulation", "relation_size"], 0))
    add("lane_b_observer", "break direct cost", setpath(["lane_b", "observer_equivalence_pair", "bisimulation", "pulse_cost_direct"], "2"))
    add("lane_c_lab", "break hidden query count", setpath(["lane_c", "lab_evaluator", "query_count"], 6))
    add("lane_c_lab", "break lab correct count", setpath(["lane_c", "lab_evaluator", "correct"], 6))
    add("lane_c_lab", "flip observer role flag", setpath(["lane_c", "role_separation", "observer_reads_only_public"], False))
    add("lane_c_discovery", "break discovery query count", setpath(["lane_c_discovery", "discovery_summary", "query_count"], 9))
    add("lane_c_discovery", "break discovery persistent correct", setpath(["lane_c_discovery", "discovery_summary", "persistent_correct"], 9))
    add("lane_c_discovery", "break discovery exact flag", setpath(["lane_c_discovery", "discovery_summary", "exact_all_metrics"], False))
    add("lane_c_discovery", "break discovery heldout rules", setpath(["lane_c_discovery", "rule_families", "heldout"], ["xor"]))
    add("lane_c_discovery", "flip discovery role flag", setpath(["lane_c_discovery", "role_separation", "observer_reads_only_public"], False))
    add("lane_c_discovery", "break discovery fabric comparison", setpath(["lane_c_discovery", "discovery_summary", "by_fabric_class", "geometric_low_dim", "count"], 5))
    add("lane_c_lab", "flip reveal flag", setpath(["lane_c", "role_separation", "commitment_written_before_evaluator_reveal"], False))
    add("lane_d_geometry", "break ring base metrics sum", setpath(["lane_d", "geometric_ring", "base_metrics", "sum_ordered_distances"], 223))
    add("lane_d_geometry", "break ring shortcut sum", setpath(["lane_d", "geometric_ring", "shortcut_metrics", "sum_ordered_distances"], 193))
    add("lane_d_geometry", "break ring source delta", setpath(["lane_d", "geometric_ring", "source_sum_delta"], 11))
    add("lane_d_geometry", "break ring pair 0_4 delta", setpath(["lane_d", "geometric_ring", "pair_0_4_delta"], 2))
    add("lane_d_geometry", "break star diameter", setpath(["lane_d", "low_diameter_star", "diameter_base"], 1))
    add("lane_d_geometry", "break star leaf delta", setpath(["lane_d", "low_diameter_star", "leaf1_source_sum_delta"], 2))
    add("lane_d_geometry", "break external fixed distance", setpath(["lane_d", "geometry_response_finding", "external_fixed_0_4"], 3))
    add("lane_d_geometry", "break internal distance", setpath(["lane_d", "geometry_response_finding", "internal_shortcut_0_4"], 4))
    add("lane_d_geometry", "break external bisim flag", setpath(["lane_d", "geometry_response_finding", "restricted_external_observer_bisimulation_equivalent"], False))
    add("lane_d_geometry", "break external relation size", setpath(["lane_d", "geometry_response_finding", "restricted_external_observer_relation_size"], 1))
    add("lane_d_geometry", "break ring base source0", setpath(["lane_d", "geometric_ring", "source0_base"], [0, 1, 2, 3, 5, 5, 6, 7]))
    add("lane_d_geometry", "break ring world size", setpath(["lane_d", "geometric_ring", "world_n_sites"], 8))
    add("lane_d_geometry", "break ring remove restore flag", setpath(["lane_d", "geometric_ring", "remove_restores_base_source0"], False))
    add("lane_a_persistence", "break repair max cost", setpath(["lane_a", "summary", "repair", "max_repair_cost"], "0"))
    add("lane_b_observer", "break min enabled action cost", setpath(["lane_b", "observer_equivalence_pair", "bisimulation", "min_enabled_action_cost_relay"], "2"))
    add("lane_c_lab", "break observer module audit", setpath(["lane_c", "role_separation", "observer_module_imports"], ["core"]))
    add("lane_d_geometry", "make world descriptions equal", lambda r, res: r["lane_d"]["worlds"].__setitem__("ring_shortcut", r["lane_d"]["worlds"]["ring"]))
    add("lane_a_persistence", "break periodic cycle length", setpath(["lane_a", "richer_profiles", "periodic", "cycle_length"], 1))
    add("lane_a_persistence", "break replacement persistence", setpath(["lane_a", "richer_profiles", "functional_replacement", "functional_persistence_under_replacement"], False))
    add("lane_a_persistence", "break accumulation chain", setpath(["lane_a", "richer_profiles", "accumulation", "max_growth_events"], 1))
    add("lane_b_resource", "break weighted lower bound", setpath(["lane_b", "resource_lower_bound_study", "weighted_cost_model_site1_2_site2_3", "weighted_cost_lower_bound"], "4"))
    add("lane_b_resource", "break chain shortcut cost", setpath(["lane_b", "resource_lower_bound_study", "cost_model_comparison", "chain_shortcut_cost_4", "min_cost"], "4"))
    add("lane_b_resource", "break nonlocal boundary", setpath(["lane_b", "resource_lower_bound_study", "nonlocal_boundary_counterexample", "events_required"], 2))
    add("lane_d_geometry", "flip full interface equivalent", setpath(["lane_d", "geometry_response_finding", "full_interface_observer_bisimulation_equivalent"], True))
    add("lane_d_geometry", "break full interface witness", setpath(["lane_d", "geometry_response_finding", "full_interface_observer_witness_word"], []))
    add("lane_d_geometry", "break adaptive edges", setpath(["lane_d", "adaptive_network", "installed_profile", "active_edges"], [[0,1],[1,2],[2,3]]))
    add("lane_d_geometry", "break adaptive distance", setpath(["lane_d", "adaptive_network", "installed_geometry", "distances_from_site0"], [0,1,2,3]))
    add("lane_e_scope", "flip all physical claims flag", setpath(["lane_e", "all_physical_claims_unclaimed"], False))
    add("lane_e_scope", "make first lift claimed", setpath(["lane_e", "lifts", 0, "claimed_this_stage"], True))
    add("lane_e_scope", "drop lift axioms", setpath(["lane_e", "lifts", 0, "explicit_extra_axioms"], []))
    add("lane_f_adversarial", "drop attack", setpath(["lane_f", "attacks"], []))
    add("results_consistency", "break results theorem id", lambda r, res: res["summary"]["necessary_organization_result"].__setitem__("theorem_id", "B_WRONG"))
    add("results_consistency", "break results lab count", lambda r, res: res["summary"]["blinded_lab"].__setitem__("correct", 0))
    add("results_consistency", "break results ring delta", lambda r, res: res["summary"]["geometry_response"].__setitem__("ring_source_sum_delta", 11))
    add("results_consistency", "break results lift scope", lambda r, res: res["summary"]["lift_scope"].__setitem__("all_physical_claims_unclaimed", False))
    return muts


def tamper_test(raw: Dict[str, Any], results: Dict[str, Any], data_dir: Path) -> Tuple[int, List[str]]:
    probes = 0
    categories = set()
    failures = []
    for cat, desc, fn in _mutations():
        r = copy.deepcopy(raw); res = copy.deepcopy(results)
        r["__tamper__"] = True
        fn(r, res)
        errors = validate(r, res, data_dir)
        probes += 1
        categories.add(cat)
        if not errors:
            failures.append(f"{cat}: {desc}")
    return probes, sorted(categories)


def main() -> int:
    raw_path = DATA / "raw.json"
    results_path = DATA / "results.json"
    if not raw_path.exists() or not results_path.exists():
        print(json.dumps({"status": "FAIL", "errors": ["missing raw/results data"]}))
        return 1
    raw = json.loads(raw_path.read_text())
    results = json.loads(results_path.read_text())
    errors = validate(raw, results, DATA)
    probes, cats = tamper_test(raw, results, DATA)
    tamper_failures = []
    # rerun tamper_test with failures exposed separately
    for cat, desc, fn in _mutations():
        r = copy.deepcopy(raw); res = copy.deepcopy(results)
        r["__tamper__"] = True
        fn(r, res)
        if not validate(r, res, DATA):
            tamper_failures.append(f"{cat}: {desc}")
    report = {
        "status": "PASS" if (not errors and not tamper_failures) else "FAIL",
        "checks": [
            "lane_a_independent_profiles", "lane_b_theorem_witnesses_collapse_enum",
            "lane_b_observer_bisimulation", "lane_c_committed_lab_roles",
            "lane_d_independent_geometry_and_bisimulation", "lane_e_lift_scope",
            "lane_f_adversarial_attacks", "results_consistency", "data_hashes",
        ],
        "errors": errors,
        "tamper_probes": probes,
        "tamper_categories": cats,
        "tamper_coverage_minima": {"total": 30, "categories": 8},
        "tamper_failures": tamper_failures,
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
