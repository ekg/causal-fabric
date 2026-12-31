"""Independent stdlib-only verifier for Necessary Fabric Stage 2.

Recomputes policy-class classification by exact product-state BFS, ring/star
formulas and independent small-n bitmask BFS, and observer-interface product
bisimulations without importing policy_classes, fabric_scaling, core or lane
modules.  Also runs tamper probes on copies of stored data.
"""
from __future__ import annotations
from collections import deque
import copy
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys
from typing import Any, Dict, List, Optional, Sequence, Tuple

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"


def _step(kind: str, st: Tuple[int, int], action: str) -> Optional[Tuple[int, int]]:
    a, b = st
    if kind == "common_repair" or kind == "collapsing":
        if action == "noop": return (a, b)
        if action == "scramble1": return (a, a)
        if action == "clear1": return (a, 0)
        if action == "erase0": return (0, b)
        if action == "set0": return (1, b)
        return None
    if kind == "noncollapsing":
        if action == "noop": return (a, b)
        if action == "toggle0": return (1 - a, b)
        if action == "toggle1": return (a, 1 - b)
        if action == "set0": return (1, b)
        if action == "clear0": return (0, b)
        if action == "set1": return (a, 1)
        if action == "clear1": return (a, 0)
        return None
    raise ValueError(kind)


def _actions(kind: str) -> Tuple[str, ...]:
    if kind in ("common_repair", "collapsing"):
        return ("clear1", "erase0", "noop", "scramble1", "set0")
    return ("clear0", "clear1", "noop", "set0", "set1", "toggle0", "toggle1")


def _damage(kind: str, s: Tuple[int, int]) -> Tuple[int, int]:
    if kind == "common_repair":
        return (s[0], s[0])
    if kind == "collapsing":
        return (0, s[1])
    if kind == "noncollapsing":
        if s == (0, 0): return (0, 1)
        if s == (1, 1): return (1, 1)
        return s
    raise ValueError(kind)


def _states(kind: str) -> List[Tuple[int, int]]:
    if kind == "common_repair": return [(0, 0), (1, 0)]
    if kind == "noncollapsing": return [(0, 0), (1, 1)]
    if kind == "collapsing": return [(0, 0), (1, 0)]
    raise ValueError(kind)


def _group_word_possible(kind: str, group: Sequence[Tuple[int, int]]) -> Tuple[bool, Optional[List[str]]]:
    start = tuple(_damage(kind, s) for s in group)
    goal = tuple(group)
    if start == goal:
        return True, []
    q = deque([start])
    parent = {start: (None, None)}
    acts = _actions(kind)
    while q:
        cur = q.popleft()
        for a in acts:
            nxt_list = []
            ok = True
            for st in cur:
                ns = _step(kind, st, a)
                if ns is None:
                    ok = False; break
                nxt_list.append(ns)
            if not ok: continue
            nxt = tuple(nxt_list)
            if nxt in parent: continue
            parent[nxt] = (cur, a)
            if nxt == goal:
                word = []
                node = nxt
                while parent[node][0] is not None:
                    prev, act = parent[node]
                    word.append(act)
                    node = prev
                return True, list(reversed(word))
            q.append(nxt)
    return False, None


def _policy_expected():
    out = {}
    for kind in ("common_repair", "noncollapsing", "collapsing"):
        states = _states(kind)
        damaged = [_damage(kind, s) for s in states]
        cw_possible, cw = _group_word_possible(kind, states)
        # group functions
        def group_possible(key_fn):
            groups: Dict[Any, List[Tuple[int, int]]] = {}
            for s in states:
                d = _damage(kind, s)
                groups.setdefault(key_fn(s, d), []).append(s)
            return all(_group_word_possible(kind, g)[0] for g in groups.values())
        out[kind] = {
            "common_word_possible": cw_possible,
            "common_word": cw,
            "state_feedback_possible": group_possible(lambda s, d: d),
            "observer_full_possible": group_possible(lambda s, d: ("full", d)),
            "observer_site0_possible": group_possible(lambda s, d: ("site0", d[0])),
            "observer_coarse_possible": group_possible(lambda s, d: ("coarse",)),
            "hidden_label_possible": group_possible(lambda s, d: ("label", d, s)),
        }
    return out


# Indices: bit mask of active sites + flag.
def _ring_dist_formula(n: int, k: int, flag: int) -> List[int]:
    if flag == 0:
        return list(range(n))
    return [0 if j == 0 else min(j, 1 + ((j - k) % n)) for j in range(n)]


def _ring_dist_bfs(n: int, k: int, flag: int, source: int) -> List[Optional[int]]:
    start = (1 << source, flag)
    dist = {start: 0}
    q = deque([start])
    while q:
        sig, fl = q.popleft()
        d = dist[(sig, fl)]
        for i in range(n):
            if (sig >> i) & 1:
                j = (i + 1) % n
                st = (sig | (1 << j), fl)
                if st not in dist:
                    dist[st] = d + 1; q.append(st)
        if flag and (sig & 1):
            st = (sig | (1 << k), fl)
            if st not in dist:
                dist[st] = d + 1; q.append(st)
    out = []
    for t in range(n):
        best = None
        for (sig, _), d in dist.items():
            if (sig >> t) & 1 and (best is None or d < best):
                best = d
        out.append(best)
    return out


def _star_dist_bfs(n: int, flag: int, source: int) -> List[Optional[int]]:
    start_sig = 1 << source
    dist = {(start_sig, flag): 0}
    q = deque([(start_sig, flag)])
    while q:
        sig, fl = q.popleft()
        d = dist[(sig, fl)]
        if sig & 1:
            for i in range(1, n):
                st = (sig | (1 << i), fl)
                if st not in dist:
                    dist[st] = d + 1; q.append(st)
        for i in range(1, n):
            if (sig >> i) & 1 and not (sig & 1):
                st = (sig | 1, fl)
                if st not in dist:
                    dist[st] = d + 1; q.append(st)
        if fl and ((sig >> 1) & 1):
            st = (sig | (1 << 2), fl)
            if st not in dist:
                dist[st] = d + 1; q.append(st)
    out = []
    for t in range(n):
        best = None
        for (sig, _), d in dist.items():
            if (sig >> t) & 1 and (best is None or d < best):
                best = d
        out.append(best)
    return out


def _interface_expected(n: int, target: int):
    acts_all = sorted([f"prop_{i}" for i in range(n)] + ["install_shortcut", "remove_shortcut", "short_forward"])
    acts_restricted = [a for a in acts_all if a != "short_forward"]

    def run(acts: List[str], read_flag: bool):
        # pair state: sig1, f1, sig2, f2; baseline flag0 vs shortcut flag1
        init = (1, 0, 1, 1)
        seen = {init}
        q = deque([(init, ())])
        while q:
            (s1, f1, s2, f2), word = q.popleft()
            # enabledness mismatch / witness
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
                else:
                    n1 = (s1 | (1 << target)) if ((s1 & 1) and f1) else None
                    n2 = (s2 | (1 << target)) if ((s2 & 1) and f2) else None
                    nf1, nf2 = f1, f2
                if (n1 is None) != (n2 is None):
                    return {"equivalent": False, "relation_size": len(seen), "witness_word": list(word + (a,))}
                if n1 is None:
                    continue
                if read_flag and f1 != f2:
                    return {"equivalent": False, "relation_size": len(seen), "witness_word": list(word)}
                st = (n1, nf1, n2, nf2)
                if st not in seen:
                    seen.add(st)
                    q.append((st, word + (a,)))
        return {"equivalent": True, "relation_size": len(seen), "witness_word": None}

    restricted = run(acts_restricted, False)
    full = run(acts_all, False)
    flag = run(acts_all, True)
    return {
        "restricted_interface": restricted,
        "full_interface": full,
        "flag_reading_interface": flag,
        "min_actions_to_separate": {
            "restricted_signals_only": None if restricted["equivalent"] else len(restricted["witness_word"]),
            "full_actions": None if full["equivalent"] else len(full["witness_word"]),
            "flag_reading": None if flag["equivalent"] else len(flag["witness_word"]),
        },
    }


def validate(raw: Dict[str, Any], results: Dict[str, Any], data_dir: Path = DATA) -> List[str]:
    e: List[str] = []
    if raw.get("schema") != "necessary_fabric_stage2_v1":
        e.append("raw schema mismatch")
    if results.get("schema") != "necessary_fabric_stage2_results_v1":
        e.append("results schema mismatch")
    # Policy classes
    pol = raw.get("policy_classes", {})
    exp_pol = _policy_expected()
    for kind, exp in exp_pol.items():
        w = pol.get("worlds", {}).get(kind)
        if not isinstance(w, dict):
            e.append(f"missing policy world {kind}"); continue
        comp = w.get("comparison", {})
        for key in ("common_word_possible", "state_feedback_possible", "observer_full_possible",
                    "observer_site0_possible", "observer_coarse_possible", "hidden_label_possible"):
            if comp.get(key) != exp[key]:
                e.append(f"policy {kind}.{key} expected {exp[key]} got {comp.get(key)}")
        if w.get("common_open_loop", {}).get("repair_word") != exp["common_word"]:
            e.append(f"policy {kind} common word witness mismatch")
        if w.get("states") != [list(s) for s in _states(kind)]:
            e.append(f"policy {kind} states mismatch")
        if w.get("damaged_states") != [list(_damage(kind, s)) for s in _states(kind)]:
            e.append(f"policy {kind} damaged states mismatch")
    if pol.get("lean_theorem") != "state_feedback_policy_retains_distinction":
        e.append("policy lean theorem id mismatch")
    # Fabric scaling formulas and BFS verification
    fab = raw.get("fabric_scaling", {})
    ring_rows = {int(r["n"]): r for r in fab.get("ring_scaling", [])}
    star_rows = {int(r["n"]): r for r in fab.get("star_scaling", [])}
    for n in (4, 6, 8, 10, 12, 16, 32, 64):
        if n not in ring_rows:
            e.append(f"ring row missing n={n}"); continue
        r = ring_rows[n]; k = n // 2
        base = _ring_dist_formula(n, k, 0)
        short = _ring_dist_formula(n, k, 1)
        if r.get("base_source0") != base or r.get("shortcut_source0") != short:
            e.append(f"ring n={n} source0 formula mismatch")
        if r.get("source_sum_base") != sum(base) or r.get("source_sum_shortcut") != sum(short) or r.get("source_sum_delta") != sum(base) - sum(short):
            e.append(f"ring n={n} source sums mismatch")
        # independent all-pairs formula O(n^2)
        ab = as_ = 0
        for s in range(n):
            for j in range(n):
                if j == s: continue
                base_d = (j - s) % n
                pre = 0 if s == 0 else (-s) % n
                via = pre + 1 + ((j - k) % n)
                short_d = min(base_d, via)
                ab += base_d; as_ += short_d
        if r.get("all_pairs_sum_base") != ab or r.get("all_pairs_sum_shortcut") != as_ or r.get("all_pairs_sum_delta") != ab - as_:
            e.append(f"ring n={n} all-pairs formula mismatch")
        if n in (4, 6, 8, 10):
            if _ring_dist_bfs(n, k, 0, 0) != base or _ring_dist_bfs(n, k, 1, 0) != short:
                e.append(f"ring n={n} independent BFS mismatch formula")
            if r.get("bfs_source0_matches_formula") is not True:
                e.append(f"ring n={n} bfs_source0 flag not true")
        if n in (4, 6, 8):
            all_b = [_ring_dist_bfs(n, k, 0, s) for s in range(n)]
            all_s = [_ring_dist_bfs(n, k, 1, s) for s in range(n)]
            if all_b != _ring_all_formula(n, None) or all_s != _ring_all_formula(n, k):
                e.append(f"ring n={n} independent all-pairs BFS mismatch formula")
            if r.get("bfs_all_pairs_matches_formula") is not True:
                e.append(f"ring n={n} bfs_all flag not true")
        if n not in star_rows:
            e.append(f"star row missing n={n}"); continue
        sm = star_rows[n]
        hub = [0] + [1] * (n - 1)
        leaf_base = [1, 0] + [2] * (n - 2)
        leaf_short = [1, 0] + ([1] + [2] * (n - 3) if n >= 3 else [0])
        if sm.get("hub_source_base") != hub or sm.get("leaf1_source_base") != leaf_base or sm.get("leaf1_source_shortcut") != leaf_short:
            e.append(f"star n={n} distance formula mismatch")
        if sm.get("hub_source_sum_delta") != 0 or sm.get("leaf1_source_sum_delta") != 1 or sm.get("diameter_base") != 2 or sm.get("diameter_shortcut") != 2:
            e.append(f"star n={n} summary mismatch")
        if n in (4, 6, 8, 10):
            if _star_dist_bfs(n, 0, 0) != hub or _star_dist_bfs(n, 0, 1) != leaf_base:
                e.append(f"star n={n} independent BFS base mismatch")
            if _star_dist_bfs(n, 1, 0) != hub or _star_dist_bfs(n, 1, 1) != leaf_short:
                e.append(f"star n={n} independent BFS shortcut mismatch")
            if sm.get("bfs_matches_formula") is not True:
                e.append(f"star n={n} bfs flag not true")
    # Interface ladder
    iface_rows = {int(r["n"]): r for r in fab.get("interface_ladder", [])}
    for n in (4, 6, 8):
        if n not in iface_rows:
            e.append(f"interface row missing n={n}"); continue
        exp = _interface_expected(n, n // 2)
        got = iface_rows[n]
        for key in ("restricted_interface", "full_interface", "flag_reading_interface"):
            g = got.get(key, {})
            for sub in ("equivalent", "relation_size", "witness_word"):
                if g.get(sub) != exp[key].get(sub):
                    e.append(f"interface n={n} {key}.{sub} mismatch expected {exp[key].get(sub)} got {g.get(sub)}")
        if got.get("min_actions_to_separate") != exp["min_actions_to_separate"]:
            e.append(f"interface n={n} min_actions mismatch")
    # Asymptotic scope and results consistency
    scope = fab.get("asymptotic_scope", {})
    for key in ("all_n_resource_lower_bound", "parametric_finite_families", "infinite_state_or_history", "disposition"):
        if not isinstance(scope.get(key), str) or not scope[key].strip():
            e.append(f"asymptotic_scope missing {key}")
    if "partial" not in str(scope.get("disposition", "")).lower() or "scoped" not in str(scope.get("disposition", "")).lower():
        e.append("asymptotic_scope disposition must be explicit partial/scoped resolution")
    summ = results.get("summary", {})
    if summ.get("policy_class_summary") != pol.get("policy_class_summary"):
        e.append("results policy summary mismatch")
    if summ.get("ring_n8", {}).get("source_sum_delta") != 12 or summ.get("star_n8", {}).get("leaf1_source_sum_delta") != 1:
        e.append("results scaling summary mismatch")
    if summ.get("interface_ladder_n8", {}).get("full_interface", {}).get("witness_word") != ["short_forward"]:
        e.append("results interface summary mismatch")
    # Data hash
    df = results.get("data_files", {})
    raw_path = data_dir / "raw.json"
    if raw_path.exists() and raw.get("__tamper__") is None:
        actual = hashlib.sha256(raw_path.read_bytes()).hexdigest()
        if df.get("raw.json") != actual:
            e.append("results raw.json hash mismatch")
    return e


def _ring_all_formula(n: int, target: Optional[int]):
    # Local helper used only in validation loop sanity check
    out = []
    for s in range(n):
        row = []
        for j in range(n):
            if j == s:
                row.append(0)
            else:
                base = (j - s) % n
                if target is None:
                    row.append(base)
                else:
                    pre = 0 if s == 0 else (-s) % n
                    row.append(min(base, pre + 1 + ((j - target) % n)))
        out.append(row)
    return out


def _mutations():
    muts = []
    def add(cat, desc, fn): muts.append((cat, desc, fn))
    def setpath(path, value):
        def f(r, res):
            cur = r
            for p in path[:-1]:
                cur = cur[p]
            cur[path[-1]] = value
        return f
    add("policy_classes", "flip common repair possible", setpath(["policy_classes", "worlds", "common_repair", "comparison", "common_word_possible"], False))
    add("policy_classes", "flip noncollapsing common word", setpath(["policy_classes", "worlds", "noncollapsing", "comparison", "common_word_possible"], True))
    add("policy_classes", "flip noncollapsing feedback", setpath(["policy_classes", "worlds", "noncollapsing", "comparison", "state_feedback_possible"], False))
    add("policy_classes", "flip noncollapsing coarse", setpath(["policy_classes", "worlds", "noncollapsing", "comparison", "observer_coarse_possible"], True))
    add("policy_classes", "flip collapsing feedback", setpath(["policy_classes", "worlds", "collapsing", "comparison", "state_feedback_possible"], True))
    add("policy_classes", "flip collapsing hidden label", setpath(["policy_classes", "worlds", "collapsing", "comparison", "hidden_label_possible"], False))
    add("policy_classes", "break common word witness", setpath(["policy_classes", "worlds", "common_repair", "common_open_loop", "repair_word"], ["noop"]))
    add("policy_classes", "break policy lean id", setpath(["policy_classes", "lean_theorem"], "wrong"))
    add("policy_ring_scaling", "break ring n8 delta", setpath(["fabric_scaling", "ring_scaling", 2, "source_sum_delta"], 11))
    add("policy_ring_scaling", "break ring n64 delta", setpath(["fabric_scaling", "ring_scaling", 7, "source_sum_delta"], 991))
    add("policy_ring_scaling", "break ring n8 shortcut distance", setpath(["fabric_scaling", "ring_scaling", 2, "shortcut_source0"], [0,1,2,3,5,5,6,7]))
    add("policy_ring_scaling", "break ring allpairs delta", setpath(["fabric_scaling", "ring_scaling", 2, "all_pairs_sum_delta"], 29))
    add("policy_ring_scaling", "flip ring bfs flag", setpath(["fabric_scaling", "ring_scaling", 2, "bfs_source0_matches_formula"], False))
    add("policy_ring_scaling", "flip ring all pairs bfs", setpath(["fabric_scaling", "ring_scaling", 2, "bfs_all_pairs_matches_formula"], False))
    add("policy_star_scaling", "break star hub delta", setpath(["fabric_scaling", "star_scaling", 2, "hub_source_sum_delta"], 1))
    add("policy_star_scaling", "break star leaf delta", setpath(["fabric_scaling", "star_scaling", 2, "leaf1_source_sum_delta"], 2))
    add("policy_star_scaling", "break star leaf base", setpath(["fabric_scaling", "star_scaling", 2, "leaf1_source_base"], [1,0,2,2,2,2,2,2,0]))
    add("policy_star_scaling", "break star diameter", setpath(["fabric_scaling", "star_scaling", 2, "diameter_shortcut"], 1))
    add("policy_star_scaling", "flip star bfs flag", setpath(["fabric_scaling", "star_scaling", 2, "bfs_matches_formula"], False))
    add("policy_interface", "flip restricted equivalent", setpath(["fabric_scaling", "interface_ladder", 2, "restricted_interface", "equivalent"], False))
    add("policy_interface", "break restricted relation size", setpath(["fabric_scaling", "interface_ladder", 2, "restricted_interface", "relation_size"], 23))
    add("policy_interface", "flip full equivalent", setpath(["fabric_scaling", "interface_ladder", 2, "full_interface", "equivalent"], True))
    add("policy_interface", "break full witness", setpath(["fabric_scaling", "interface_ladder", 2, "full_interface", "witness_word"], []))
    add("policy_interface", "break min actions", setpath(["fabric_scaling", "interface_ladder", 2, "min_actions_to_separate", "flag_reading"], 1))
    add("policy_interface", "flip flag read", setpath(["fabric_scaling", "interface_ladder", 2, "flag_reading_interface", "equivalent"], True))
    add("policy_asymptotic", "break all-n scope", setpath(["fabric_scaling", "asymptotic_scope", "all_n_resource_lower_bound"], ""))
    add("policy_asymptotic", "break infinite scope", setpath(["fabric_scaling", "asymptotic_scope", "infinite_state_or_history"], ""))
    add("policy_asymptotic", "break disposition", setpath(["fabric_scaling", "asymptotic_scope", "disposition"], "resolved"))
    add("policy_results", "break results ring delta", lambda r, res: res["summary"].__setitem__("ring_n8", {"source_sum_delta": 0}))
    add("policy_results", "break results interface witness", lambda r, res: res["summary"]["interface_ladder_n8"]["full_interface"].__setitem__("witness_word", []))
    return muts


def tamper_test(raw: Dict[str, Any], results: Dict[str, Any], data_dir: Path) -> Tuple[int, List[str], List[str]]:
    failures = []
    cats = set()
    probes = 0
    for cat, desc, fn in _mutations():
        r = copy.deepcopy(raw); res = copy.deepcopy(results)
        r["__tamper__"] = True
        fn(r, res)
        errs = validate(r, res, data_dir)
        probes += 1
        cats.add(cat)
        if not errs:
            failures.append(f"{cat}: {desc}")
    return probes, sorted(cats), failures


def main() -> int:
    raw_path = DATA / "raw.json"
    res_path = DATA / "results.json"
    if not raw_path.exists() or not res_path.exists():
        print(json.dumps({"status": "FAIL", "errors": ["missing data"], "tamper_probes": 0, "tamper_categories": []}))
        return 1
    raw = json.loads(raw_path.read_text())
    results = json.loads(res_path.read_text())
    errors = validate(raw, results, DATA)
    probes, cats, failures = tamper_test(raw, results, DATA)
    report = {
        "status": "PASS" if (not errors and not failures) else "FAIL",
        "checks": ["policy_classes_independent_product_bfs", "ring_star_formula_and_bfs", "interface_ladder_product_bfs", "asymptotic_scope", "results_consistency"],
        "errors": errors,
        "tamper_probes": probes,
        "tamper_categories": cats,
        "tamper_failures": failures,
        "tamper_coverage_minima": {"total": 25, "categories": 5},
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
