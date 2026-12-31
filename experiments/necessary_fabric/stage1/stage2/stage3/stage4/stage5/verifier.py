"""Independent stdlib-only verifier for Necessary Fabric Stage 5."""
from __future__ import annotations
from collections import deque
import copy
from fractions import Fraction
import hashlib, json, math, sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"


def _majority(n: int, p: Fraction) -> Fraction:
    if n % 2 == 0: raise ValueError
    if p == Fraction(1, 2): return Fraction(1, 2)
    if p > Fraction(1, 2): p = 1 - p
    m = n // 2
    return sum((Fraction(math.comb(n, k)) * p**k * (1-p)**(n-k) for k in range(m + 1)), Fraction(0))


def _two_probe(p: Fraction) -> Fraction:
    if p == Fraction(1, 2): return Fraction(1, 2)
    if p > Fraction(1, 2): p = 1 - p
    return 1 - p


def _bfs(n: int, edges, mask: int, src: int):
    adj = [[] for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        if (mask >> i) & 1: adj[u].append(v)
    dist = [None] * n; dist[src] = 0; q = deque([src])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if dist[v] is None:
                dist[v] = dist[u] + 1; q.append(v)
    return dist


def _formula_new(ds, dt):
    cand = None if dt is None else 1 + dt
    if ds is None: return cand
    if cand is None: return ds
    return min(ds, cand)


def _shortcut_expected():
    total_st = 0; total_v = 0; violations = 0; max_delta = 0; witness = None
    for n in (2, 3, 4):
        edges = [(u, v) for u in range(n) for v in range(n) if u != v]
        for mask in range(1 << len(edges)):
            dist = [_bfs(n, edges, mask, s) for s in range(n)]
            for s in range(n):
                for t in range(n):
                    if t == s: continue
                    idx = edges.index((s, t)); actual = _bfs(n, edges, mask | (1 << idx), s)
                    for v in range(n):
                        total_v += 1
                        if actual[v] != _formula_new(dist[s][v], dist[t][v]): violations += 1
                    total_st += 1
                    delta = 0
                    for v in range(n):
                        if dist[s][v] is None: continue
                        nd = _formula_new(dist[s][v], dist[t][v])
                        if nd is not None: delta += dist[s][v] - nd
                    if delta > max_delta:
                        max_delta = delta; witness = {"n": n, "mask": mask, "source": s, "target": t, "delta": delta}
    return {"source_target_checks": total_st, "vertex_distance_checks": total_v, "violation_count": violations, "max_delta_n_le_4": max_delta, "max_delta_witness": witness}


def validate(raw: Dict[str, Any], results: Dict[str, Any], data_dir: Path = DATA) -> List[str]:
    e = []
    if raw.get("schema") != "necessary_fabric_stage5_v1": e.append("raw schema mismatch")
    if results.get("schema") != "necessary_fabric_stage5_results_v1": e.append("results schema mismatch")
    ih = raw.get("infinite_horizon_pomdp", {})
    p = Fraction(1, 4)
    pe = ih.get("plateau_explanation", {})
    if pe.get("one_probe_then_repair_success") != str(1 - p) or pe.get("two_probe_bayes_then_repair_success") != str(_two_probe(p)) or pe.get("three_probe_majority_then_repair_success") != str(_majority(3, p)):
        e.append("pomdp plateau values mismatch")
    if pe.get("one_probe_then_repair_success") != "3/4" or pe.get("two_probe_bayes_then_repair_success") != "3/4" or pe.get("three_probe_majority_then_repair_success") != "27/32":
        e.append("pomdp plateau expected 3/4,3/4,27/32 mismatch")
    rows = ih.get("majority_probe_values_p1_4", [])
    expected_odds = [1, 3, 5, 7, 9, 11, 15]
    if [r.get("probe_count") for r in rows] != expected_odds:
        e.append("pomdp majority probe count list mismatch")
    for r in rows:
        n = r["probe_count"]
        if r.get("success_probability") != str(_majority(n, p)) or r.get("failure_probability") != str(1 - _majority(n, p)):
            e.append(f"pomdp majority n={n} mismatch")
    lim = ih.get("majority_limit", {}).get("infinite_horizon_supremum", {})
    if lim != {"p1_4": "1", "p1_2": "1/2", "p3_4": "1", "p0": "1"}:
        e.append("pomdp infinite horizon supremum mismatch")
    prem = ih.get("pre_memory_infinite", {})
    if prem.get("with_pre_memory") != {"p1_4": "1", "p1_2": "1"} or prem.get("without_pre_memory_limit") != {"p1_4": "1", "p1_2": "1/2"}:
        e.append("pomdp pre-memory infinite mismatch")
    # Shortcut formula
    sf = raw.get("shortcut_response_formula", {})
    ex = sf.get("exhaustive_checks", {})
    exp = _shortcut_expected()
    for k, v in exp.items():
        if ex.get(k) != v:
            e.append(f"shortcut formula {k} expected {v} got {ex.get(k)}")
    if ex.get("violations") != []:
        e.append("shortcut violations nonempty")
    st = sf.get("structured_families", {})
    for name, delta in (("ring6_0_3", 6), ("ring8_0_4", 12), ("path6_0_5", 4), ("star6_1_2", 1)):
        if st.get(name, {}).get("delta") != delta or st.get(name, {}).get("formula_matches") is not True:
            e.append(f"shortcut structured {name} mismatch")
    # Infinite site
    isl = raw.get("infinite_site_limit", {})
    rows = isl.get("finite_line_rows", [])
    if [r.get("n") for r in rows] != list(range(1, 15)):
        e.append("infinite site n range mismatch")
    for r in rows:
        if r.get("min_events_to_far_role") != r["n"] - 1 or r.get("formula") is not True:
            e.append(f"infinite site row n={r.get('n')} mismatch")
    sym = isl.get("infinite_limit", {}).get("symbolic_properties", {})
    for k in ("each_target_reachable", "no_single_finite_word_activates_all", "no_uniform_finite_budget", "infinite_history_scope"):
        if not str(sym.get(k, "")).strip():
            e.append(f"infinite site missing symbolic property {k}")
    # Results consistency + hash
    rs = results.get("summary", {})
    if rs.get("plateau") != ih.get("plateau_explanation"):
        e.append("results plateau mismatch")
    if rs.get("majority_p1_4") != rows if False else False:
        pass
    if rs.get("majority_p1_4") != ih.get("majority_probe_values_p1_4"):
        e.append("results majority mismatch")
    if rs.get("shortcut_exhaustive") != sf.get("exhaustive_checks"):
        e.append("results shortcut exhaustive mismatch")
    if rs.get("infinite_site_symbolic") != isl.get("infinite_limit"):
        e.append("results infinite site mismatch")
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
    add("pomdp_infinite", "break plateau one probe", setpath(["infinite_horizon_pomdp", "plateau_explanation", "one_probe_then_repair_success"], "13/16"))
    add("pomdp_infinite", "break plateau two probe", setpath(["infinite_horizon_pomdp", "plateau_explanation", "two_probe_bayes_then_repair_success"], "13/16"))
    add("pomdp_infinite", "break plateau three probe", setpath(["infinite_horizon_pomdp", "plateau_explanation", "three_probe_majority_then_repair_success"], "3/4"))
    add("pomdp_infinite", "break majority n5", setpath(["infinite_horizon_pomdp", "majority_probe_values_p1_4", 2, "success_probability"], "3/4"))
    add("pomdp_infinite", "break majority n15 failure", setpath(["infinite_horizon_pomdp", "majority_probe_values_p1_4", 6, "failure_probability"], "1/4"))
    add("pomdp_infinite", "break p1/2 limit", setpath(["infinite_horizon_pomdp", "majority_limit", "infinite_horizon_supremum", "p1_2"], "1"))
    add("pomdp_infinite", "break pre memory p1/2", setpath(["infinite_horizon_pomdp", "pre_memory_infinite", "without_pre_memory_limit", "p1_2"], "1"))
    add("pomdp_infinite", "break pre memory with", setpath(["infinite_horizon_pomdp", "pre_memory_infinite", "with_pre_memory", "p1_2"], "1/2"))
    add("shortcut_formula", "break source-target count", setpath(["shortcut_response_formula", "exhaustive_checks", "source_target_checks"], 49543))
    add("shortcut_formula", "break vertex check count", setpath(["shortcut_response_formula", "exhaustive_checks", "vertex_distance_checks"], 197775))
    add("shortcut_formula", "break max delta", setpath(["shortcut_response_formula", "exhaustive_checks", "max_delta_n_le_4"], 1))
    add("shortcut_formula", "insert violation", setpath(["shortcut_response_formula", "exhaustive_checks", "violations"], [{"n": 4}]))
    add("shortcut_formula", "break ring6 structured", setpath(["shortcut_response_formula", "structured_families", "ring6_0_3", "delta"], 5))
    add("shortcut_formula", "break ring8 formula match", setpath(["shortcut_response_formula", "structured_families", "ring8_0_4", "formula_matches"], False))
    add("shortcut_formula", "break path6 structured", setpath(["shortcut_response_formula", "structured_families", "path6_0_5", "delta"], 3))
    add("shortcut_formula", "break star6 structured", setpath(["shortcut_response_formula", "structured_families", "star6_1_2", "delta"], 0))
    add("infinite_site", "break n5 cost", setpath(["infinite_site_limit", "finite_line_rows", 4, "min_events_to_far_role"], 3))
    add("infinite_site", "break n10 cost", setpath(["infinite_site_limit", "finite_line_rows", 9, "min_events_to_far_role"], 8))
    add("infinite_site", "break formula flag", setpath(["infinite_site_limit", "finite_line_rows", 3, "formula"], False))
    add("infinite_site", "break symbolic target reach", setpath(["infinite_site_limit", "infinite_limit", "symbolic_properties", "each_target_reachable"], ""))
    add("infinite_site", "break symbolic no uniform", setpath(["infinite_site_limit", "infinite_limit", "symbolic_properties", "no_uniform_finite_budget"], ""))
    add("infinite_site", "break symbolic all sites", setpath(["infinite_site_limit", "infinite_limit", "symbolic_properties", "no_single_finite_word_activates_all"], ""))
    add("results", "break results majority", lambda r, res: res["summary"].__setitem__("majority_p1_4", []))
    add("results", "break results shortcut", lambda r, res: res["summary"].__setitem__("shortcut_exhaustive", {}))
    add("results", "break results infinite", lambda r, res: res["summary"].__setitem__("infinite_site_symbolic", {}))
    add("results", "break results hash", lambda r, res: res["data_files"].__setitem__("raw.json", "0"*64))
    return muts


def tamper_test(raw, results, data_dir):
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
        print(json.dumps({"status": "FAIL", "errors": ["missing data"], "tamper_probes": 0, "tamper_categories": []})); return 1
    raw = json.loads(rp.read_text()); res = json.loads(resp.read_text())
    errors = validate(raw, res, DATA)
    probes, cats, failures = tamper_test(raw, res, DATA)
    report = {"status": "PASS" if (not errors and not failures) else "FAIL",
              "checks": ["pomdp_plateau_majority_limits", "shortcut_formula_exhaustive", "infinite_site_symbolic", "results_consistency", "data_hash"],
              "errors": errors, "tamper_probes": probes, "tamper_categories": cats,
              "tamper_failures": failures, "tamper_coverage_minima": {"total": 20, "categories": 4}}
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__": raise SystemExit(main())
