"""Independent stdlib-only verifier for the autonomous-organization study."""
from __future__ import annotations
from collections import deque
import copy, hashlib, json, sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
VAC, RAW, SCAF, ROLE = 0, 1, 2, 3


def nb(topology: str, n: int = 6) -> List[Tuple[int, ...]]:
    if topology == "path": edges = [(i, i + 1) for i in range(n - 1)]
    elif topology == "cycle": edges = [(i, (i + 1) % n) for i in range(n)]
    elif topology == "star": edges = [(0, i) for i in range(1, n)]
    elif topology == "grid2x3": edges = [(0, 1), (1, 2), (3, 4), (4, 5), (0, 3), (1, 4), (2, 5)]
    else: raise ValueError(topology)
    adj = [set() for _ in range(n)]
    for u, v in edges: adj[u].add(v); adj[v].add(u)
    return [tuple(sorted(a)) for a in adj]


def actions(topology: str, threshold=2, allow_grow=True, role_rule="scaffold_or_role", allow_disrupt=True):
    n = 6
    acts = [f"nucleate_{i}" for i in range(n)]
    if allow_grow: acts += [f"grow_{i}" for i in range(n)]
    acts += [f"role_{i}" for i in range(n)]
    if allow_disrupt: acts += [f"disrupt_{i}" for i in range(n)]
    return acts


def step(topology: str, state: Tuple[int, ...], act: str, threshold=2, allow_grow=True, role_rule="scaffold_or_role", allow_disrupt=True):
    kind, i_s = act.split("_"); i = int(i_s); nbs = nb(topology)[i]; reads = [state[j] for j in nbs]; old = state[i]
    if kind == "nucleate":
        if old == VAC and sum(1 for v in reads if v == RAW) >= threshold: new = SCAF
        else: return None
    elif kind == "grow":
        if old in (VAC, RAW) and any(v == SCAF for v in reads): new = SCAF
        else: return None
    elif kind == "role":
        if role_rule == "scaffold_or_role":
            ok = old in (VAC, RAW) and any(v in (SCAF, ROLE) for v in reads)
        elif role_rule == "scaffold_only":
            ok = old == VAC and any(v == SCAF for v in reads)
        else:
            ok = old in (VAC, RAW) and any(v in (RAW, SCAF, ROLE) for v in reads)
        if not ok: return None
        new = ROLE
    elif kind == "disrupt":
        new = VAC
    else: return None
    out = list(state); out[i] = new; return tuple(out)


def counts(st): return {"raw": st.count(RAW), "scaffold": st.count(SCAF), "role": st.count(ROLE), "vacant": st.count(VAC)}
def goal(st): return counts(st)["scaffold"] >= 3 and counts(st)["role"] >= 2


def bfs_min(topology, init, goal_fn, threshold=2, allow_grow=True, role_rule="scaffold_or_role", budget=None):
    if goal_fn(init): return 0, []
    q = deque([init]); dist = {init: 0}; parent = {init: (None, None)}
    acts = actions(topology, threshold, allow_grow, role_rule)
    while q:
        s = q.popleft(); d = dist[s]
        if budget is not None and d >= budget: continue
        for a in acts:
            ns = step(topology, s, a, threshold, allow_grow, role_rule)
            if ns is None or ns in dist: continue
            parent[ns] = (s, a); dist[ns] = d + 1
            if goal_fn(ns):
                w = []; cur = ns
                while parent[cur][0] is not None:
                    p, ac = parent[cur]; w.append(ac); cur = p
                return d + 1, list(reversed(w))
            q.append(ns)
    return None, None


def reachable_profile(topology, init, budget, threshold=2, allow_grow=True, role_rule="scaffold_or_role"):
    seen = {init}; q = deque([(init, 0)])
    acts = actions(topology, threshold, allow_grow, role_rule)
    while q:
        s, d = q.popleft()
        if d >= budget: continue
        for a in acts:
            ns = step(topology, s, a, threshold, allow_grow, role_rule)
            if ns is not None and ns not in seen:
                seen.add(ns); q.append((ns, d + 1))
    return {
        "budget": budget,
        "reachable_states": len(seen), "goal_reached": any(goal(s) for s in seen),
        "max_scaffold_count": max((counts(s)["scaffold"] for s in seen), default=0),
        "max_role_count": max((counts(s)["role"] for s in seen), default=0),
        "max_organized_sites": max((counts(s)["scaffold"] + counts(s)["role"] for s in seen), default=0),
    }


def expected_topology(topology: str):
    n = 6
    if topology == "star":
        ini = tuple(RAW if i in (1, 2) else 0 for i in range(n)); prev = tuple(RAW if i == 2 else 0 for i in range(n)); seed = 0
    else:
        ini = tuple(RAW if i in (0, 2) else 0 for i in range(n)); prev = tuple(RAW if i == 2 else 0 for i in range(n)); seed = 1
    intact_min, witness = bfs_min(topology, ini, goal)
    prev_min, _ = bfs_min(topology, prev, goal)
    pre_acts = [f"nucleate_{seed}", f"disrupt_{seed}"]
    mid = step(topology, ini, pre_acts[0]); post = step(topology, mid, pre_acts[1]) if mid is not None else None
    rem_min, _ = bfs_min(topology, post, goal)
    rem_budget = reachable_profile(topology, post, 3)
    first_role_intact, _ = bfs_min(topology, ini, lambda s: counts(s)["role"] >= 1)
    first_role_prev, _ = bfs_min(topology, prev, lambda s: counts(s)["role"] >= 1)
    first_role_post, _ = bfs_min(topology, post, lambda s: counts(s)["role"] >= 1)
    # final witness state and single-site recovery
    cur = ini
    for a in witness: cur = step(topology, cur, a)
    final = cur
    recovery = []
    for i in range(6):
        if final[i] in (SCAF, ROLE):
            dmg = step(topology, final, f"disrupt_{i}")
            rmin, _ = bfs_min(topology, dmg, goal)
            recovery.append((i, rmin))
    return {
        "intact_min": intact_min, "witness": witness, "prevented_min": prev_min,
        "post_equals_initial": post == ini, "removed_total": None if rem_min is None else len(pre_acts) + rem_min,
        "removed_within3": rem_budget,
        "first_role_intact": first_role_intact, "first_role_prevented": first_role_prev,
        "first_role_removed_total": None if first_role_post is None else len(pre_acts) + first_role_post,
        "single_site_recovery": recovery,
    }


def validate(raw: Dict[str, Any], results: Dict[str, Any], data_dir: Path = DATA) -> List[str]:
    e = []
    if raw.get("schema") != "autonomous_organization_v1": e.append("raw schema mismatch")
    if results.get("schema") != "autonomous_organization_results_v1": e.append("results schema mismatch")
    st = raw.get("study", {})
    tc = st.get("topology_comparison", {})
    by_t = tc.get("by_topology", {})
    for topo in ("path", "cycle", "star", "grid2x3"):
        exp = expected_topology(topo)
        got = by_t.get(topo)
        if not got:
            e.append(f"missing topology {topo}"); continue
        if got.get("intact", {}).get("optimal", {}).get("min_events") != exp["intact_min"] or got.get("intact", {}).get("optimal", {}).get("witness") != exp["witness"]:
            e.append(f"topology {topo} intact/witness mismatch")
        if exp["intact_min"] != 5:
            e.append(f"expected intact min 5 for {topo}")
        if got.get("prevented", {}).get("optimal", {}).get("reachable") is not False or exp["prevented_min"] is not None:
            e.append(f"topology {topo} prevented mismatch")
        if got.get("removed", {}).get("post_equals_intact_initial") is not True or not exp["post_equals_initial"]:
            e.append(f"topology {topo} post removal mismatch")
        if got.get("removed", {}).get("total_min_events_from_start") != exp["removed_total"] or exp["removed_total"] != 7:
            e.append(f"topology {topo} removed total mismatch")
        if got.get("removed", {}).get("at_matched_budget_remaining") != exp["removed_within3"]:
            e.append(f"topology {topo} removed budget profile mismatch")
        if got.get("intact", {}).get("at_budget", {}).get("goal_reached") is not True:
            e.append(f"topology {topo} intact budget5 goal mismatch")
        if got.get("prevented", {}).get("at_budget", {}).get("goal_reached") is not False:
            e.append(f"topology {topo} prevented budget5 goal mismatch")
        if got.get("removed", {}).get("at_matched_budget_remaining", {}).get("goal_reached") is not False:
            e.append(f"topology {topo} removed budget5 goal mismatch")
        ce = got.get("causal_enablement", {})
        if ce.get("first_role_intact", {}).get("min_events") != exp["first_role_intact"] or ce.get("first_role_intact", {}).get("min_events") != 2:
            e.append(f"topology {topo} first role intact mismatch")
        if ce.get("first_role_prevented", {}).get("reachable") is not False or exp["first_role_prevented"] is not None:
            e.append(f"topology {topo} first role prevented mismatch")
        if ce.get("first_role_removed_total_min") != exp["first_role_removed_total"] or exp["first_role_removed_total"] != 4:
            e.append(f"topology {topo} first role removed mismatch")
        rec = got.get("intact", {}).get("single_site_recovery", [])
        exp_rec = exp["single_site_recovery"]
        if len(rec) != len(exp_rec) or any(r.get("site") != s or r.get("min_repair_events") != m or r.get("recoverable") is not True for r, (s, m) in zip(rec, exp_rec)):
            e.append(f"topology {topo} recovery profile mismatch")
        trace = got.get("intact", {}).get("growth_trace", {})
        if trace.get("strictly_cumulative") is not True or trace.get("final_goal") is not True:
            e.append(f"topology {topo} growth trace mismatch")
        if [x.get("scaffold", 0) + x.get("role", 0) for x in trace.get("steps", [])] != list(range(len(trace.get("steps", [])))):
            e.append(f"topology {topo} growth trace not strictly +1 sequence")
    inv = tc.get("invariance_summary", {})
    expected_inv = {
        "all_intact_optimal_cost_5": True, "all_prevented_goal_unreachable": True,
        "all_removed_post_equals_initial": True, "all_removed_total_min_7": True,
        "all_at_budget5_intact_goal_true": True, "all_at_budget5_prevented_goal_false": True,
        "all_at_budget5_removed_goal_false": True, "all_first_role_intact_equal": True,
        "first_role_intact_value": 2, "all_prevented_role_unreachable": True,
        "all_removed_first_role_total_equal": True, "removed_first_role_total_value": 4,
        "all_single_site_goal_damages_recoverable_cost_1": True,
    }
    for k, v in expected_inv.items():
        if inv.get(k) != v: e.append(f"invariance {k} mismatch")
    # Rule variants expected independent BFS
    rv = st.get("rule_variants_path6_and_grid", {})
    path_ini = tuple(RAW if i in (0, 2) else 0 for i in range(6))
    path_prev = tuple(RAW if i == 2 else 0 for i in range(6))
    exp_rule = {
        "path_threshold1_prevented": ("goal", *bfs_min("path", path_prev, goal, threshold=1)),
        "path_threshold1_intact": ("goal", *bfs_min("path", path_ini, goal, threshold=1)),
        "path_threshold3_intact": ("goal", *bfs_min("path", path_ini, goal, threshold=3)),
        "grid_threshold3_intact_three_raw": ("goal", *bfs_min("grid2x3", tuple(RAW if i in (0, 2, 4) else 0 for i in range(6)), goal, threshold=3)),
        "grid_threshold3_prevented": ("goal", *bfs_min("grid2x3", path_prev, goal, threshold=3)),
        "path_no_grow_intact": ("goal", *bfs_min("path", path_ini, goal, allow_grow=False)),
        "path_role_scaffold_only_intact": ("goal", *bfs_min("path", path_ini, goal, role_rule="scaffold_only")),
    }
    for name, (_, m, w) in exp_rule.items():
        got = rv.get(name, {})
        if m is None:
            if got.get("goal_reachable") is not False: e.append(f"rule {name} expected unreachable")
        else:
            if got.get("goal_reachable") is not True or got.get("goal_min_events") != m:
                e.append(f"rule {name} expected {m} goal_min_events mismatch")
    d_raw_prev = bfs_min("path", path_prev, lambda s: counts(s)["role"] >= 1, role_rule="direct_raw")
    if rv.get("path_role_direct_raw_prevented", {}).get("first_role", {}).get("min_events") != d_raw_prev[0] or d_raw_prev[0] != 1:
        e.append("direct_raw prevented first role mismatch")
    if rv.get("path_role_direct_raw_intact", {}).get("first_role", {}).get("min_events") != 1:
        e.append("direct_raw intact first role mismatch")
    # Representation invariant
    rep = st.get("representation_variant", {})
    if rep.get("canonical_min_events") != 5 or rep.get("symbolic_min_events") != 5 or rep.get("witnesses_equal") is not True or rep.get("representation_invariant_min_cost") is not True:
        e.append("representation variant mismatch")
    # Scale
    sc = st.get("scale_study", {})
    if sc.get("checks_total") != 189 or sc.get("all_schedules_optimal") is not True or sc.get("exact_n6_all_match") is not True:
        e.append("scale study summary mismatch")
    for c in sc.get("exact_n6_bfs_checks", []):
        k, r = c["k"], c["r"]
        m, _ = bfs_min("path", path_ini, lambda s, kk=k, rr=r: counts(s)["scaffold"] >= kk and counts(s)["role"] >= rr)
        if c.get("min_events") != m or m != k + r:
            e.append(f"scale exact check k={k},r={r} mismatch")
    # Results summary consistency + hash
    rs = results.get("summary", {})
    if rs.get("topology_invariance") != inv: e.append("results topology invariance mismatch")
    if rs.get("representation_variant") != rep: e.append("results representation mismatch")
    if rs.get("counterexamples") != st.get("counterexamples"): e.append("results counterexamples mismatch")
    rp = data_dir / "raw.json"
    if rp.exists():
        actual = hashlib.sha256(rp.read_bytes()).hexdigest()
        if results.get("data_files", {}).get("raw.json") != actual: e.append("results raw hash mismatch")
    return e


def _mutations():
    muts = []
    def add(cat, desc, fn): muts.append((cat, desc, fn))
    def setpath(path, value):
        def f(r, res):
            cur = r
            for p in path[:-1]: cur = cur[p]
            cur[path[-1]] = value
        return f
    add("autonomy_topology", "break path intact cost", setpath(["study", "topology_comparison", "by_topology", "path", "intact", "optimal", "min_events"], 4))
    add("autonomy_topology", "break path witness", setpath(["study", "topology_comparison", "by_topology", "path", "intact", "optimal", "witness"], ["nucleate_1"]))
    add("autonomy_topology", "break path prevented flag", setpath(["study", "topology_comparison", "by_topology", "path", "prevented", "optimal", "reachable"], True))
    add("autonomy_topology", "break path removed total", setpath(["study", "topology_comparison", "by_topology", "path", "removed", "total_min_events_from_start"], 6))
    add("autonomy_topology", "break path post equals", setpath(["study", "topology_comparison", "by_topology", "path", "removed", "post_equals_intact_initial"], False))
    add("autonomy_topology", "break path first role", setpath(["study", "topology_comparison", "by_topology", "path", "causal_enablement", "first_role_intact", "min_events"], 3))
    add("autonomy_topology", "break path recovery cost", setpath(["study", "topology_comparison", "by_topology", "path", "intact", "single_site_recovery", 0, "min_repair_events"], 2))
    add("autonomy_topology", "break path budget profile", setpath(["study", "topology_comparison", "by_topology", "path", "removed", "at_matched_budget_remaining", "goal_reached"], True))
    add("autonomy_topology", "break cycle first role rem", setpath(["study", "topology_comparison", "by_topology", "cycle", "causal_enablement", "first_role_removed_total_min"], 5))
    add("autonomy_topology", "break star growth strict", setpath(["study", "topology_comparison", "by_topology", "star", "intact", "growth_trace", "strictly_cumulative"], False))
    add("autonomy_topology", "break grid intact cost", setpath(["study", "topology_comparison", "by_topology", "grid2x3", "intact", "optimal", "min_events"], 6))
    add("autonomy_topology", "break invariance flag", setpath(["study", "topology_comparison", "invariance_summary", "all_intact_optimal_cost_5"], False))
    add("autonomy_topology", "break first role constant", setpath(["study", "topology_comparison", "invariance_summary", "first_role_intact_value"], 3))
    add("autonomy_rules", "break threshold1 prevented goal", setpath(["study", "rule_variants_path6_and_grid", "path_threshold1_prevented", "goal_reachable"], False))
    add("autonomy_rules", "break threshold3 path goal", setpath(["study", "rule_variants_path6_and_grid", "path_threshold3_intact", "goal_reachable"], True))
    add("autonomy_rules", "break grid threshold3 goal", setpath(["study", "rule_variants_path6_and_grid", "grid_threshold3_intact_three_raw", "goal_reachable"], False))
    add("autonomy_rules", "break no grow goal", setpath(["study", "rule_variants_path6_and_grid", "path_no_grow_intact", "goal_reachable"], True))
    add("autonomy_rules", "break scaffold only cost", setpath(["study", "rule_variants_path6_and_grid", "path_role_scaffold_only_intact", "goal_min_events"], 5))
    add("autonomy_rules", "break direct raw prevented role", setpath(["study", "rule_variants_path6_and_grid", "path_role_direct_raw_prevented", "first_role", "min_events"], 2))
    add("autonomy_rules", "break direct raw intact role", setpath(["study", "rule_variants_path6_and_grid", "path_role_direct_raw_intact", "first_role", "min_events"], 2))
    add("autonomy_representation", "break symbolic cost", setpath(["study", "representation_variant", "symbolic_min_events"], 6))
    add("autonomy_representation", "break representation flag", setpath(["study", "representation_variant", "representation_invariant_min_cost"], False))
    add("autonomy_representation", "break witnesses_equal", setpath(["study", "representation_variant", "witnesses_equal"], False))
    add("autonomy_scale", "break scale checks total", setpath(["study", "scale_study", "checks_total"], 188))
    add("autonomy_scale", "break scale all optimal", setpath(["study", "scale_study", "all_schedules_optimal"], False))
    add("autonomy_scale", "break exact n6 match", setpath(["study", "scale_study", "exact_n6_all_match"], False))
    add("autonomy_scale", "break scale exact row", setpath(["study", "scale_study", "exact_n6_bfs_checks", 2, "min_events"], 4))
    add("results", "break results invariance", lambda r, res: res["summary"].__setitem__("topology_invariance", {}))
    add("results", "break results representation", lambda r, res: res["summary"].__setitem__("representation_variant", {}))
    add("results", "break results hash", lambda r, res: res["data_files"].__setitem__("raw.json", "0"*64))
    return muts


def tamper_test(raw, results, data_dir):
    probes = 0; cats = set(); failures = []
    for cat, desc, fn in _mutations():
        r = copy.deepcopy(raw); res = copy.deepcopy(results)
        r["__tamper__"] = True
        fn(r, res)
        probes += 1; cats.add(cat)
        if not validate(r, res, data_dir):
            failures.append(f"{cat}: {desc}")
    return probes, sorted(cats), failures


def main() -> int:
    rp = DATA / "raw.json"; resp = DATA / "results.json"
    if not rp.exists() or not resp.exists():
        print(json.dumps({"status": "FAIL", "errors": ["missing data"], "tamper_probes": 0, "tamper_categories": []})); return 1
    raw = json.loads(rp.read_text()); res = json.loads(resp.read_text())
    errors = validate(raw, res, DATA)
    probes, cats, failures = tamper_test(raw, res, DATA)
    report = {"status": "PASS" if (not errors and not failures) else "FAIL",
              "checks": ["topology_independent_bfs", "rule_variants_bfs", "representation_invariance", "scale_formula_lower_bound", "results_consistency", "data_hash"],
              "errors": errors, "tamper_probes": probes, "tamper_categories": cats,
              "tamper_failures": failures, "tamper_coverage_minima": {"total": 25, "categories": 4}}
    print(json.dumps(report, indent=2, sort_keys=True)); return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__": raise SystemExit(main())
