"""Independent stdlib-only verifier for Necessary Fabric Stage 4."""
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


def _pomdp_step(st, action, p: Fraction):
    orig, cur1, sensor = st
    if action == "noop": return {st: Fraction(1)}
    if action == "set1": return {(orig, 1, sensor): Fraction(1)}
    if action == "clear1": return {(orig, 0, sensor): Fraction(1)}
    if action == "probe":
        if p == 0: return {(orig, cur1, orig): Fraction(1)}
        if p == 1: return {(orig, cur1, 1 - orig): Fraction(1)}
        return {(orig, cur1, orig): Fraction(1) - p, (orig, cur1, 1 - orig): p}
    raise ValueError(action)


def _pomdp_value(horizon: int, p: Fraction, pre_memory: bool = False) -> Fraction:
    actions = ("clear1", "noop", "probe", "set1")
    memo = {}
    def norm(b):
        total = sum(b.values(), Fraction(0))
        return tuple(sorted((s, v / total) for s, v in b.items() if v > 0))
    def val(b, h):
        key = (b, h)
        if key in memo: return memo[key]
        if h == 0:
            v = sum((prob for s, prob in b if s[1] == s[0]), Fraction(0))
            memo[key] = v; return v
        best = None
        for a in actions:
            joint = {}
            for s, prob in b:
                for nxt, q in _pomdp_step(s, a, p).items():
                    joint[nxt] = joint.get(nxt, Fraction(0)) + prob * q
            groups = {}
            for nxt, prob in joint.items():
                if prob > 0:
                    groups.setdefault(nxt[2], {})[nxt] = prob
            ev = Fraction(0)
            for sub in groups.values():
                mass = sum(sub.values(), Fraction(0))
                ev += mass * val(norm(sub), h - 1)
            if best is None or ev > best:
                best = ev
        memo[key] = best if best is not None else Fraction(0)
        return memo[key]
    if not pre_memory:
        b = norm({(0, 0, 0): Fraction(1, 2), (1, 0, 0): Fraction(1, 2)})
        return val(b, horizon)
    total = Fraction(0)
    for orig in (0, 1):
        b = norm({(orig, 0, 0): Fraction(1)})
        total += Fraction(1, 2) * val(b, horizon)
    return total


def _bfs_graph(n: int, adj: List[List[int]], s: int):
    dist = [None] * n; dist[s] = 0; q = deque([s])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if dist[v] is None:
                dist[v] = dist[u] + 1; q.append(v)
    return dist


def _fabric_law_expected():
    ecc2 = 0; checks = 0; violations = 0; max_delta = 0
    for n in (2, 3, 4):
        edges = [(u, v) for u in range(n) for v in range(n) if u != v]
        for mask in range(1 << len(edges)):
            adj = [[] for _ in range(n)]
            for i, (u, v) in enumerate(edges):
                if (mask >> i) & 1: adj[u].append(v)
            for s in range(n):
                d0 = _bfs_graph(n, adj, s)
                if any(x is None for x in d0): continue
                if max(d0) <= 2:
                    ecc2 += 1
                    for t in range(n):
                        if t == s: continue
                        checks += 1
                        adj2 = [row[:] for row in adj]
                        if t not in adj2[s]: adj2[s].append(t)
                        d1 = _bfs_graph(n, adj2, s)
                        delta = sum(d0) - sum(d1)
                        max_delta = max(max_delta, delta)
                        if delta > 1: violations += 1
    return {"eccentricity_le_2_source_cases": ecc2, "source_target_checks": checks, "violation_count": violations, "max_observed_delta": max_delta}


def validate(raw: Dict[str, Any], results: Dict[str, Any], data_dir: Path = DATA) -> List[str]:
    e = []
    if raw.get("schema") != "necessary_fabric_stage4_v1": e.append("raw schema mismatch")
    if results.get("schema") != "necessary_fabric_stage4_results_v1": e.append("results schema mismatch")
    # POMDP
    pom = raw.get("stochastic_pomdp", {})
    for label, p in (("deterministic_probe", Fraction(0)), ("noisy_probe_p1_4", Fraction(1, 4)), ("noisy_probe_p1_2", Fraction(1, 2))):
        w = pom.get("worlds", {}).get(label, {})
        rows = w.get("horizon_values", [])
        if [r.get("horizon") for r in rows] != [0, 1, 2, 3, 4]:
            e.append(f"pomdp {label} horizon list mismatch")
            continue
        for H in range(5):
            exp = _pomdp_value(H, p)
            if rows[H].get("optimal_success_probability") != str(exp):
                e.append(f"pomdp {label} H{H} expected {exp} got {rows[H].get('optimal_success_probability')}")
    pre = pom.get("pre_memory_comparison_p1_4", [])
    if [r.get("horizon") for r in pre] != [2, 3, 4]:
        e.append("pomdp pre-memory rows mismatch")
    else:
        for r in pre:
            H = r["horizon"]
            no = _pomdp_value(H, Fraction(1, 4), False)
            yes = _pomdp_value(H, Fraction(1, 4), True)
            if r.get("no_pre_memory_success") != str(no) or r.get("with_pre_memory_success") != str(yes):
                e.append(f"pomdp pre-memory H{H} mismatch")
            if r.get("pre_memory_strictly_better") is not (yes > no):
                e.append(f"pomdp pre-memory strict flag H{H} mismatch")
    # Infinite site repair rows
    isu = raw.get("infinite_site_uniformity", {})
    rows = isu.get("line_repair_rows", [])
    if [r.get("n") for r in rows] != list(range(2, 13)):
        e.append("infinite_site n range mismatch")
    for r in rows:
        n = r["n"]
        if r.get("min_repair_events") != n - 1 or r.get("formula_n_minus_1") is not True:
            e.append(f"infinite_site n={n} magnitude mismatch")
        word = r.get("min_repair_word") or []
        if len(word) != n - 1 or word != list(range(n - 1)):
            e.append(f"infinite_site n={n} witness word mismatch")
    if "no single finite uniform repair budget" not in isu.get("no_uniform_budget_statement", "").lower():
        e.append("infinite_site statement missing no-uniform-budget claim")
    # Fabric response law exhaustive counts
    frl = raw.get("fabric_response_law", {})
    ex = frl.get("exhaustive_small_graphs", {})
    exp_ex = _fabric_law_expected()
    for k, v in exp_ex.items():
        if ex.get(k) != v:
            e.append(f"fabric law {k} expected {v} got {ex.get(k)}")
    if ex.get("violations") != []:
        e.append("fabric law violations nonempty")
    cx = frl.get("eccentricity_gt_2_counterexamples", {})
    if cx.get("ring6_shortcut_0_to_3", {}).get("source_sum_delta") != 6 or cx.get("ring8_shortcut_0_to_4", {}).get("source_sum_delta") != 12 or cx.get("path6_shortcut_0_to_5", {}).get("source_sum_delta") != 4:
        e.append("fabric law counterexample delta mismatch")
    # Results consistency + hash
    s = results.get("summary", {})
    if s.get("pomdp_horizon_values") != {k: v["horizon_values"] for k, v in pom.get("worlds", {}).items()}:
        e.append("results pomdp summary mismatch")
    if s.get("infinite_site_rows") != rows:
        e.append("results infinite site summary mismatch")
    if s.get("fabric_law_exhaustive") != ex:
        e.append("results fabric law summary mismatch")
    rp = data_dir / "raw.json"
    if rp.exists():
        actual = hashlib.sha256(rp.read_bytes()).hexdigest()
        if results.get("data_files", {}).get("raw.json") != actual:
            e.append("results raw hash mismatch")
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
    add("pomdp", "break det H2", setpath(["stochastic_pomdp", "worlds", "deterministic_probe", "horizon_values", 2, "optimal_success_probability"], "1/2"))
    add("pomdp", "break noisy p1/4 H2", setpath(["stochastic_pomdp", "worlds", "noisy_probe_p1_4", "horizon_values", 2, "optimal_success_probability"], "1/2"))
    add("pomdp", "break noisy p1/4 H4", setpath(["stochastic_pomdp", "worlds", "noisy_probe_p1_4", "horizon_values", 4, "optimal_success_probability"], "3/4"))
    add("pomdp", "break noisy p1/2 H3", setpath(["stochastic_pomdp", "worlds", "noisy_probe_p1_2", "horizon_values", 3, "optimal_success_probability"], "3/4"))
    add("pomdp", "break pre-memory H2", setpath(["stochastic_pomdp", "pre_memory_comparison_p1_4", 0, "with_pre_memory_success"], "3/4"))
    add("pomdp", "break pre-memory strict flag", setpath(["stochastic_pomdp", "pre_memory_comparison_p1_4", 1, "pre_memory_strictly_better"], False))
    add("pomdp", "break pre-memory no value", setpath(["stochastic_pomdp", "pre_memory_comparison_p1_4", 2, "no_pre_memory_success"], "3/4"))
    add("infinite_site", "break n5 cost", setpath(["infinite_site_uniformity", "line_repair_rows", 3, "min_repair_events"], 3))
    add("infinite_site", "break formula flag", setpath(["infinite_site_uniformity", "line_repair_rows", 4, "formula_n_minus_1"], False))
    add("infinite_site", "break witness word", setpath(["infinite_site_uniformity", "line_repair_rows", 2, "min_repair_word"], [0, 0]))
    add("infinite_site", "break statement", setpath(["infinite_site_uniformity", "no_uniform_budget_statement"], "uniform budget exists"))
    add("fabric_law", "break ecc2 count", setpath(["fabric_response_law", "exhaustive_small_graphs", "eccentricity_le_2_source_cases"], 8291))
    add("fabric_law", "break check count", setpath(["fabric_response_law", "exhaustive_small_graphs", "source_target_checks"], 24771))
    add("fabric_law", "break max delta", setpath(["fabric_response_law", "exhaustive_small_graphs", "max_observed_delta"], 2))
    add("fabric_law", "insert violation", setpath(["fabric_response_law", "exhaustive_small_graphs", "violations"], [{"n": 4}]))
    add("fabric_law", "break ring6 delta", setpath(["fabric_response_law", "eccentricity_gt_2_counterexamples", "ring6_shortcut_0_to_3", "source_sum_delta"], 5))
    add("fabric_law", "break ring8 delta", setpath(["fabric_response_law", "eccentricity_gt_2_counterexamples", "ring8_shortcut_0_to_4", "source_sum_delta"], 11))
    add("fabric_law", "break path6 delta", setpath(["fabric_response_law", "eccentricity_gt_2_counterexamples", "path6_shortcut_0_to_5", "source_sum_delta"], 3))
    add("results", "break results pomdp", lambda r, res: res["summary"].__setitem__("pomdp_horizon_values", {}))
    add("results", "break results infinite", lambda r, res: res["summary"].__setitem__("infinite_site_rows", []))
    add("results", "break results fabric", lambda r, res: res["summary"].__setitem__("fabric_law_exhaustive", {}))
    add("results", "break results hash", lambda r, res: res["data_files"].__setitem__("raw.json", "0"*64))
    return muts


def tamper_test(raw: Dict[str, Any], results: Dict[str, Any], data_dir: Path):
    failures = []; cats = set(); probes = 0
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
        print(json.dumps({"status": "FAIL", "errors": ["missing data"], "tamper_probes": 0, "tamper_categories": []}))
        return 1
    raw = json.loads(rp.read_text()); res = json.loads(resp.read_text())
    errors = validate(raw, res, DATA)
    probes, cats, failures = tamper_test(raw, res, DATA)
    report = {
        "status": "PASS" if (not errors and not failures) else "FAIL",
        "checks": ["pomdp_independent_belief_dp", "infinite_site_rows", "fabric_response_exhaustive_graphs", "results_consistency", "data_hash"],
        "errors": errors,
        "tamper_probes": probes,
        "tamper_categories": cats,
        "tamper_failures": failures,
        "tamper_coverage_minima": {"total": 20, "categories": 4},
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
