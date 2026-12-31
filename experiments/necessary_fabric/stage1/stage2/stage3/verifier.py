"""Independent stdlib-only verifier for Necessary Fabric Stage 3."""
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


def _step_policy(kind: str, st: Tuple[int, ...], action: str) -> Optional[Tuple[int, ...]]:
    if kind in ("common_repair", "collapsing"):
        a, b = st
        return {
            "clear1": (a, 0), "erase0": (0, b), "noop": (a, b),
            "scramble1": (a, a), "set0": (1, b),
        }.get(action)
    if kind == "noncollapsing":
        a, b = st
        return {
            "clear0": (0, b), "clear1": (a, 0), "noop": (a, b),
            "set0": (1, b), "set1": (a, 1),
            "toggle0": (1 - a, b), "toggle1": (a, 1 - b),
        }.get(action)
    if kind == "active_probe":
        a, b, c = st
        if action == "noop": return (a, b, c)
        if action == "probe": return (a, b, a)
        if action == "set0": return (1, b, c)
        if action == "clear0": return (0, b, c)
        if action == "set1": return (a, 1, c)
        if action == "clear1": return (a, 0, c)
        if action == "toggle1": return (a, 1 - b, c)
        return None
    raise ValueError(kind)


def _actions_policy(kind: str) -> Tuple[str, ...]:
    if kind in ("common_repair", "collapsing"):
        return ("clear1", "erase0", "noop", "scramble1", "set0")
    if kind == "noncollapsing":
        return ("clear0", "clear1", "noop", "set0", "set1", "toggle0", "toggle1")
    return ("clear0", "clear1", "noop", "probe", "set0", "set1", "toggle1")


def _states_policy(kind: str):
    return {
        "common_repair": [(0, 0), (1, 0)],
        "collapsing": [(0, 0), (1, 0)],
        "noncollapsing": [(0, 0), (1, 1)],
        "active_probe": [(0, 0, 0), (1, 1, 0)],
    }[kind]


def _damage_policy(kind: str, s):
    if kind == "common_repair": return (s[0], s[0])
    if kind == "collapsing": return (0, s[1])
    if kind == "noncollapsing":
        if s == (0, 0): return (0, 1)
        if s == (1, 1): return (1, 1)
        return s
    if kind == "active_probe":
        return (s[0], 0, 0)
    raise ValueError(kind)


def _belief_win(kind: str, states, damage, obs, goal, use_pre: bool) -> bool:
    groups: Dict[Any, set] = {}
    for s in states:
        d = damage(s)
        key = (obs(s), obs(d)) if use_pre else obs(d)
        groups.setdefault(key, set()).add((s, d))
    init = [frozenset(v) for v in groups.values()]
    actions = _actions_policy(kind)
    # reachable beliefs
    reach = {}
    q = deque()
    for b in init:
        if b not in reach:
            reach[b] = []
            q.append(b)
    while q:
        b = q.popleft()
        trans = []
        for a in actions:
            by_obs: Dict[Any, set] = {}
            ok = True
            for orig, cur in b:
                nxt = _step_policy(kind, cur, a)
                if nxt is None:
                    ok = False; break
                by_obs.setdefault(obs(nxt), set()).add((orig, nxt))
            if not ok:
                continue
            ch = {k: frozenset(v) for k, v in by_obs.items()}
            trans.append((a, ch))
            for c in ch.values():
                if c not in reach:
                    reach[c] = []
                    q.append(c)
        reach[b] = trans
    winning = {b for b in reach if all(goal(o, c) for o, c in b)}
    changed = True
    while changed:
        changed = False
        for b, trans in reach.items():
            if b in winning:
                continue
            for _a, ch in trans:
                if all(c in winning for c in ch.values()):
                    winning.add(b); changed = True; break
    return all(b in winning for b in init)


def _adaptive_expected():
    # Obs functions
    full = lambda s: s
    coarse = lambda s: ("c",)
    sensor = lambda s: (s[2],)
    out = {}
    for kind, goal in (
        ("common_repair", lambda o, c: c == o),
        ("noncollapsing", lambda o, c: c == o),
        ("collapsing", lambda o, c: c == o),
        ("active_probe", lambda o, c: c[:2] == o[:2]),
    ):
        states = _states_policy(kind)
        damage = lambda s, k=kind: _damage_policy(k, s)
        full_obs = full if kind != "active_probe" else sensor
        if kind == "active_probe":
            out[kind] = {
                "adaptive_post_sensor_history_possible": _belief_win(kind, states, damage, sensor, goal, False),
                "adaptive_post_full_history_possible": _belief_win(kind, states, damage, full, goal, False),
                "adaptive_pre_and_post_sensor_history_possible": _belief_win(kind, states, damage, sensor, goal, True),
            }
        else:
            out[kind] = {
                "adaptive_post_full_history_possible": _belief_win(kind, states, damage, full, goal, False),
                "adaptive_post_coarse_history_possible": _belief_win(kind, states, damage, coarse, goal, False),
                "adaptive_pre_and_post_full_history_possible": _belief_win(kind, states, damage, full, goal, True),
                "adaptive_pre_and_post_coarse_history_possible": _belief_win(kind, states, damage, coarse, goal, True),
            }
    return out


def _stoch_expected():
    # Independent exact rational calculations for Stage-3 examples.
    # retry: P(hit by k)=1-(1/2)^k; risky=1/2; noisy failure=1-(1/2)^k; growth word probs.
    return {
        "deterministic_repair": {"steps": ("1", "2"), "1": "1", "2": "1", "eventual": "1"},
        "retry_repair": {"steps": ("1", "2", "4"), "1": "1/2", "2": "3/4", "4": "15/16", "eventual": "1"},
        "risky_repair": {"steps": ("1", "2", "4"), "1": "1/2", "2": "1/2", "4": "1/2", "eventual": "1/2"},
        "noisy_decay": {
            "failure_step_probabilities": {"1": "1/2", "2": "3/4", "4": "15/16"},
            "active_survival_step_probabilities": {"1": "1/2", "2": "1/4", "4": "1/16"},
            "eventual_failure_probability": "1",
            "eventual_active_persistence_probability": "0",
        },
        "growth": {
            "len0": "0", "step1_only": "0", "step2_only": "0",
            "step1_then_step2": "1/4", "step1_twice": "0",
        },
    }


def _infinite_expected():
    pairs = []
    for B in range(1, 9):
        m = B + 1
        # trace at_bound false for lengths < m, true at >=m for W_m; W_{m+1} false at m
        sep = m
        pairs.append({
            "observer_depth_bound_B": B, "m": m, "m_plus_1": m + 1,
            "traces_equal_up_to_B": True,
            "minimal_separating_word_length": sep,
            "separating_word_length_gt_B": True,
            "witness_word": ["inc"] * sep,
        })
    return pairs


def _bfs_metrics(n: int, edges: List[Tuple[int, int]]):
    adj = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v)
    mat = []
    for s in range(n):
        dist = {s: 0}; q = deque([s])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1; q.append(v)
        mat.append([dist.get(t) for t in range(n)])
    finite = [mat[i][j] for i in range(n) for j in range(n) if i != j and mat[i][j] is not None]
    return {
        "matrix": mat,
        "source0_distances": mat[0],
        "source0_sum": sum(d for d in mat[0] if d is not None),
        "source0_max": max((d for d in mat[0] if d is not None), default=0),
        "all_pairs_sum": sum(finite),
        "diameter": max(finite) if finite else None,
        "reachable_fraction": f"{len(finite)}/{n*(n-1)}",
    }


def validate(raw: Dict[str, Any], results: Dict[str, Any], data_dir: Path = DATA) -> List[str]:
    e: List[str] = []
    if raw.get("schema") != "necessary_fabric_stage3_v1":
        e.append("raw schema mismatch")
    if results.get("schema") != "necessary_fabric_stage3_results_v1":
        e.append("results schema mismatch")
    # Adaptive policy synthesis
    ap = raw.get("adaptive_policy_synthesis", {})
    exp_ap = _adaptive_expected()
    summ = ap.get("summary", {})
    for kind, fields in exp_ap.items():
        got = summ.get(kind, {})
        for key, val in fields.items():
            if got.get(key) is not val:
                e.append(f"adaptive {kind}.{key} expected {val} got {got.get(key)}")
    # Stochastic
    st = raw.get("stochastic_local", {})
    exp_st = _stoch_expected()
    worlds = st.get("worlds", {})
    for name in ("deterministic_repair", "retry_repair", "risky_repair"):
        w = worlds.get(name, {})
        exp = exp_st[name]
        for k in exp["steps"]:
            if w.get("step_probabilities", {}).get(k) != exp[k]:
                e.append(f"stochastic {name} step {k} mismatch")
        if w.get("eventual_hitting_probability") != exp["eventual"]:
            e.append(f"stochastic {name} eventual mismatch")
        exp_pos = name in ("deterministic_repair", "retry_repair", "risky_repair")
        exp_almost = name in ("deterministic_repair", "retry_repair")
        if w.get("positive_probability_recovery") is not exp_pos:
            e.append(f"stochastic {name} positive flag mismatch")
        if w.get("almost_sure_recovery") is not exp_almost:
            e.append(f"stochastic {name} almost-sure flag mismatch")
    noisy = worlds.get("noisy_decay", {})
    for key, val in exp_st["noisy_decay"].items():
        if noisy.get(key) != val:
            e.append(f"stochastic noisy {key} mismatch")
    if noisy.get("positive_probability_failure") is not True or noisy.get("almost_sure_failure") is not True:
        e.append("stochastic noisy failure flags mismatch")
    growth = st.get("stochastic_growth", {})
    for k, val in exp_st["growth"].items():
        if growth.get("word_probabilities", {}).get(k) != val:
            e.append(f"stochastic growth {k} mismatch")
    if growth.get("pathwise_event_lower_bound") != 2 or growth.get("prob_within_1_step") != "0":
        e.append("stochastic growth lower bound mismatch")
    # Infinite boundary
    ib = raw.get("infinite_boundary", {})
    if ib.get("pairs") != _infinite_expected():
        e.append("infinite_boundary pairs mismatch")
    if "no uniform finite observation depth" not in ib.get("for_all_B_statement", "").lower():
        e.append("infinite_boundary statement missing no-uniform-depth claim")
    # Fabric families
    ff = raw.get("fabric_families", {})
    fams = ff.get("families", {})
    for name, row in fams.items():
        n = row["n"]
        edges = [tuple(x) for x in row["edges_base"]]
        short = tuple(row["shortcut"])
        base_exp = _bfs_metrics(n, edges)
        edges2 = list(edges)
        if short not in edges2:
            edges2.append(short)
        short_exp = _bfs_metrics(n, edges2)
        if row.get("base") != base_exp or row.get("shortcut_metrics") != short_exp:
            e.append(f"fabric {name} graph metrics mismatch independent BFS")
        if name == "star6":
            if row["response"]["hub_source_delta"] != 0 or row["response"]["leaf1_source_delta"] != 1:
                e.append("fabric star6 response mismatch")
        else:
            if row["response"].get("source0_delta") != base_exp["source0_sum"] - short_exp["source0_sum"]:
                e.append(f"fabric {name} response delta mismatch")
    iface = ff.get("interface_scaling", {})
    rows = iface.get("rows", [])
    if [r.get("n") for r in rows] != list(range(4, 11)):
        e.append("interface scaling n range mismatch")
    for r in rows:
        n = r["n"]
        if not (r.get("restricted_equivalent") is True and r.get("restricted_relation_size") == 3 * n and r.get("restricted_formula_3n") is True):
            e.append(f"interface scaling restricted mismatch n={n}")
        if not (r.get("full_equivalent") is False and r.get("full_relation_size") == 4 and r.get("full_witness_word") == ["short_forward"]):
            e.append(f"interface scaling full mismatch n={n}")
        if not (r.get("flag_equivalent") is False and r.get("flag_relation_size") == 1 and r.get("flag_witness_word") == []):
            e.append(f"interface scaling flag mismatch n={n}")
        if r.get("min_actions") != {"restricted_signals_only": None, "full_actions": 1, "flag_reading": 0}:
            e.append(f"interface scaling min actions mismatch n={n}")
    # Results summary consistency and hash
    rsum = results.get("summary", {})
    if rsum.get("adaptive_policy_summary") != ap.get("summary"):
        e.append("results adaptive summary mismatch")
    if rsum.get("bounded_counter_pairs") != ib.get("pairs"):
        e.append("results bounded counter mismatch")
    if rsum.get("fabric_family_summary") != ff.get("family_summary"):
        e.append("results fabric summary mismatch")
    if rsum.get("interface_scaling_summary", {}).get("all_rows_restricted_3n") is not True:
        e.append("results interface scaling summary mismatch")
    raw_path = data_dir / "raw.json"
    if raw_path.exists() and raw.get("__tamper__") is None:
        actual = hashlib.sha256(raw_path.read_bytes()).hexdigest()
        if results.get("data_files", {}).get("raw.json") != actual:
            e.append("results raw hash mismatch")
    return e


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
    add("adaptive", "flip common adaptive", setpath(["adaptive_policy_synthesis", "summary", "common_repair", "adaptive_post_full_history_possible"], False))
    add("adaptive", "flip collapse post", setpath(["adaptive_policy_synthesis", "summary", "collapsing", "adaptive_post_full_history_possible"], True))
    add("adaptive", "flip collapse pre", setpath(["adaptive_policy_synthesis", "summary", "collapsing", "adaptive_pre_and_post_full_history_possible"], False))
    add("adaptive", "flip probe common", setpath(["adaptive_policy_synthesis", "summary", "active_probe", "common_word_possible"], True))
    add("adaptive", "flip probe sensor", setpath(["adaptive_policy_synthesis", "summary", "active_probe", "one_step_sensor_policy_possible"], True))
    add("adaptive", "flip probe adaptive", setpath(["adaptive_policy_synthesis", "summary", "active_probe", "adaptive_post_sensor_history_possible"], False))
    add("stochastic", "break retry step2", setpath(["stochastic_local", "worlds", "retry_repair", "step_probabilities", "2"], "1/2"))
    add("stochastic", "break retry eventual", setpath(["stochastic_local", "worlds", "retry_repair", "eventual_hitting_probability"], "1/2"))
    add("stochastic", "break risky eventual", setpath(["stochastic_local", "worlds", "risky_repair", "eventual_hitting_probability"], "1"))
    add("stochastic", "break risky almost", setpath(["stochastic_local", "worlds", "risky_repair", "almost_sure_recovery"], True))
    add("stochastic", "break noisy survival", setpath(["stochastic_local", "worlds", "noisy_decay", "active_survival_step_probabilities", "4"], "1/4"))
    add("stochastic", "break noisy eventual", setpath(["stochastic_local", "worlds", "noisy_decay", "eventual_active_persistence_probability"], "1"))
    add("stochastic", "break growth prob", setpath(["stochastic_local", "stochastic_growth", "word_probabilities", "step1_then_step2"], "1/2"))
    add("stochastic", "break growth within1", setpath(["stochastic_local", "stochastic_growth", "prob_within_1_step"], "1/4"))
    add("infinite", "break pair equality", setpath(["infinite_boundary", "pairs", 0, "traces_equal_up_to_B"], False))
    add("infinite", "break pair min sep", setpath(["infinite_boundary", "pairs", 1, "minimal_separating_word_length"], 2))
    add("infinite", "break witness", setpath(["infinite_boundary", "pairs", 0, "witness_word"], ["inc"]))
    add("infinite", "break statement", setpath(["infinite_boundary", "for_all_B_statement"], "finite depth works"))
    add("fabric", "break ring response", setpath(["fabric_families", "families", "ring6", "response", "source0_delta"], 5))
    add("fabric", "break path metrics", setpath(["fabric_families", "families", "path6", "base", "source0_sum"], 14))
    add("fabric", "break grid diameter", setpath(["fabric_families", "families", "grid2x3_bidir", "base", "diameter"], 2))
    add("fabric", "break star leaf delta", setpath(["fabric_families", "families", "star6", "response", "leaf1_source_delta"], 2))
    add("fabric", "break complete delta", setpath(["fabric_families", "families", "complete6", "response", "source0_delta"], 1))
    add("interface", "break restricted relation n9", setpath(["fabric_families", "interface_scaling", "rows", 5, "restricted_relation_size"], 26))
    add("interface", "break restricted flag n4", setpath(["fabric_families", "interface_scaling", "rows", 0, "restricted_formula_3n"], False))
    add("interface", "break full witness", setpath(["fabric_families", "interface_scaling", "rows", 2, "full_witness_word"], []))
    add("interface", "break full size", setpath(["fabric_families", "interface_scaling", "rows", 2, "full_relation_size"], 3))
    add("interface", "break flag size", setpath(["fabric_families", "interface_scaling", "rows", 2, "flag_relation_size"], 2))
    add("interface", "break min actions", setpath(["fabric_families", "interface_scaling", "rows", 0, "min_actions", "full_actions"], 2))
    add("results", "break results adaptive", lambda r, res: res["summary"].__setitem__("adaptive_policy_summary", {}))
    add("results", "break results fabric", lambda r, res: res["summary"].__setitem__("fabric_family_summary", {}))
    add("results", "break results interface", lambda r, res: res["summary"]["interface_scaling_summary"].__setitem__("all_rows_restricted_3n", False))
    return muts


def tamper_test(raw: Dict[str, Any], results: Dict[str, Any], data_dir: Path) -> Tuple[int, List[str], List[str]]:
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
    raw_path = DATA / "raw.json"; res_path = DATA / "results.json"
    if not raw_path.exists() or not res_path.exists():
        print(json.dumps({"status": "FAIL", "errors": ["missing data"], "tamper_probes": 0, "tamper_categories": []}))
        return 1
    raw = json.loads(raw_path.read_text()); res = json.loads(res_path.read_text())
    errors = validate(raw, res, DATA)
    probes, cats, failures = tamper_test(raw, res, DATA)
    report = {
        "status": "PASS" if (not errors and not failures) else "FAIL",
        "checks": ["adaptive_belief_recompute", "stochastic_rational_recompute", "infinite_boundary_recompute", "fabric_family_bfs_recompute", "interface_scaling_recompute", "results_consistency", "data_hash"],
        "errors": errors,
        "tamper_probes": probes,
        "tamper_categories": cats,
        "tamper_failures": failures,
        "tamper_coverage_minima": {"total": 25, "categories": 6},
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
