"""Independent verification and tamper probes for Lane F results.json.

Deliberately re-implements small finite simulations, exact fractions and
stationary distributions outside f_core/f_study so that stored claims are
checked against an independent computation.  Exits nonzero on failure.
"""
from __future__ import annotations

import copy
import json
import math
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Tuple

import sympy as sp

VAC, RAW, SCAF, ROLE = 0, 1, 2, 3


def _graph_neighbors(graph: str, n: int) -> Tuple[Tuple[int, ...], ...]:
    if graph == "path":
        edges = [(i, i + 1) for i in range(n - 1)]
    elif graph == "cycle":
        edges = [(i, (i + 1) % n) for i in range(n)]
    elif graph == "star":
        edges = [(0, i) for i in range(1, n)]
    elif graph == "complete":
        edges = [(i, j) for i in range(n) for j in range(i + 1, n)]
    elif graph == "grid2x3":
        edges = [(0, 1), (1, 2), (3, 4), (4, 5), (0, 3), (1, 4), (2, 5)]
    else:
        raise ValueError(graph)
    adj = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    return tuple(tuple(sorted(a)) for a in adj)


def _initial(graph: str, n: int) -> Tuple[int, ...]:
    arr = [0] * n
    sites = (1, 2) if graph == "star" else (0, 2)
    for s in sites:
        arr[s] = RAW
    return tuple(arr)


def _enabled_independent(graph: str, state: Tuple[int, ...], theta: int = 2,
                         catalyze: bool = True, role_rule: str = "scaffold_or_role") -> List[Tuple[str, Tuple[int, ...]]]:
    n = len(state)
    neigh = _graph_neighbors(graph, n)
    out: List[Tuple[str, Tuple[int, ...]]] = []
    for i in range(n):
        reads = [state[j] for j in neigh[i]]
        old = state[i]
        # Each rule is an independent local event. Several rules may be enabled
        # on the same site and write the same value; they remain distinct actions.
        if old == VAC and sum(1 for v in reads if v == RAW) >= theta:
            t = list(state); t[i] = SCAF
            out.append((f"nucleate_{i}", tuple(t)))
        if old in (VAC, RAW) and any(v == SCAF for v in reads):
            t = list(state); t[i] = SCAF
            out.append((f"grow_{i}", tuple(t)))
        if role_rule == "scaffold_or_role" and old in (VAC, RAW) and any(v in (SCAF, ROLE) for v in reads):
            t = list(state); t[i] = ROLE
            out.append((f"role_{i}", tuple(t)))
        if role_rule == "scaffold_only" and old == VAC and any(v == SCAF for v in reads):
            t = list(state); t[i] = ROLE
            out.append((f"role_{i}", tuple(t)))
        if catalyze and old == VAC and any(v == ROLE for v in reads):
            t = list(state); t[i] = SCAF
            out.append((f"catalyze_{i}", tuple(t)))
    out.sort(key=lambda p: p[0])
    return out


def _goal_independent(graph: str, state: Tuple[int, ...]) -> bool:
    n = len(state)
    scaf = sum(1 for v in state if v == SCAF)
    role = sum(1 for v in state if v == ROLE)
    if scaf < 3 or role < 2:
        return False
    neigh = _graph_neighbors(graph, n)

    def dfs(path: List[int]) -> bool:
        if len(path) == 4:
            return True
        last = path[-1]
        want = ROLE if state[last] == SCAF else SCAF if state[last] == ROLE else None
        if want is None:
            return False
        for v in neigh[last]:
            if v not in path and state[v] == want and dfs(path + [v]):
                return True
        return False

    return any(state[s] in (SCAF, ROLE) and dfs([s]) for s in range(n))


def _count_words(graph: str, n: int, L: int, goal_fn=None, **kw) -> Tuple[int, int]:
    ini = _initial(graph, n)
    total = 0
    goal = 0

    def rec(st: Tuple[int, ...], d: int) -> None:
        nonlocal total, goal
        if d == L:
            total += 1
            if goal_fn is not None and goal_fn(st):
                goal += 1
            return
        for _a, nxt in _enabled_independent(graph, st, **kw):
            rec(nxt, d + 1)

    rec(ini, 0)
    return total, goal


def _solve_frac(A: List[List[Fraction]], b: List[Fraction]) -> List[Fraction]:
    n = len(A)
    M = [list(A[i]) + [b[i]] for i in range(n)]
    for col in range(n):
        piv = next((r for r in range(col, n) if M[r][col] != 0), None)
        if piv is None:
            raise ValueError("singular")
        M[col], M[piv] = M[piv], M[col]
        pv = M[col][col]
        M[col] = [x / pv for x in M[col]]
        for r in range(n):
            if r != col and M[r][col] != 0:
                f = M[r][col]
                M[r] = [M[r][k] - f * M[col][k] for k in range(n + 1)]
    return [M[i][n] for i in range(n)]


def _star_expect_N(N: int, lam: Fraction) -> Fraction:
    states = [(o, j) for o in (0, 1) for j in range(N + 1) if (o, j) != (0, 0)]
    idx = {s: i for i, s in enumerate(states)}
    A = [[Fraction(0)] * len(states) for _ in states]
    b = [Fraction(1)] * len(states)
    for (o, j), i in idx.items():
        trans = []
        if o == 1:
            if j < N:
                trans.append(((1, j + 1), lam * (N - j)))
            if j > 0:
                trans.append(((1, j - 1), Fraction(j)))
            trans.append(((0, j), Fraction(1)))
        else:
            if j > 0:
                trans.append(((0, j - 1), Fraction(j)))
            trans.append(((1, j), lam * j))
        rate = sum(r for _t, r in trans)
        A[i][i] += rate
        for t, r in trans:
            if t != (0, 0):
                A[i][idx[t]] -= r
    return _solve_frac(A, b)[idx[(1, 0)]]


def _complete_E1(lam: Fraction, n: int) -> Fraction:
    D = [Fraction(0)] * (n + 1)
    D[n] = Fraction(1, n)
    for k in range(n - 1, 0, -1):
        D[k] = Fraction(1, k) + lam * (n - k) * D[k + 1]
    return D[1]


def _check_path4_contact_E_all_lam2() -> Fraction:
    n = 4
    lam = Fraction(2)
    states = [tuple(bits) for bits in __import__("itertools").product((0, 1), repeat=n) if any(bits)]
    idx = {s: i for i, s in enumerate(states)}
    edges = [(0, 1), (1, 2), (2, 3)]
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    A = [[Fraction(0)] * len(states) for _ in states]
    b = [Fraction(1)] * len(states)
    for s, i in idx.items():
        diag = Fraction(0)
        for x in range(n):
            if s[x]:
                diag += 1
                t = list(s)
                t[x] = 0
                t = tuple(t)
                if any(t):
                    A[i][idx[t]] -= 1
        for x in range(n):
            if not s[x]:
                c = sum(1 for y in adj[x] if s[y])
                if c:
                    r = lam * c
                    diag += r
                    t = list(s)
                    t[x] = 1
                    t = tuple(t)
                    A[i][idx[t]] -= r
        A[i][i] += diag
    x = _solve_frac(A, b)
    return x[idx[tuple([1] * n)]]


def _frac(s: Any) -> Fraction:
    if isinstance(s, dict) and "fraction" in s:
        return Fraction(s["fraction"])
    return Fraction(str(s))


def verify(results: Dict[str, Any]) -> Dict[str, Any]:
    checks: List[Tuple[str, bool, str]] = []

    def add(name: str, ok: bool, detail: str = "") -> None:
        checks.append((name, bool(ok), detail))

    det = results["deterministic_family"]
    con = results["contact_family"]

    # 1. calibration world exact counts via independent enumeration
    p5 = _count_words("path", 6, 5, lambda st: _goal_independent("path", st))
    p6 = _count_words("path", 6, 6, lambda st: _goal_independent("path", st))
    add("path6_L5_80_10", p5 == (80, 10), f"indep={p5}")
    add("path6_L6_160_35", p6 == (160, 35), f"indep={p6}")
    c5 = _count_words("cycle", 6, 5, lambda st: _goal_independent("cycle", st))
    add("cycle6_L5_256_26", c5 == (256, 26), f"indep={c5}")
    s5 = _count_words("star", 6, 5, lambda st: _goal_independent("star", st))
    add("star6_L5_1920_0", s5 == (1920, 0), f"indep={s5}")
    g5 = _count_words("grid2x3", 6, 5, lambda st: _goal_independent("grid2x3", st))
    add("grid2x3_L5_1040_172", g5 == (1040, 172), f"indep={g5}")

    stored_p5 = [r for r in det["baseline_counts_n5_12"]["path_L5"] if r["n"] == 6][0]
    add("stored_path6_L5_matches", stored_p5["total"] == 80 and stored_p5["goal"] == 10, str(stored_p5))
    stored_p6 = [r for r in det["baseline_counts_n5_12"]["path_L6"] if r["n"] == 6][0]
    add("stored_path6_L6_matches", stored_p6["total"] == 160 and stored_p6["goal"] == 35, str(stored_p6))

    # 2. saturation
    sat = det["saturation"]
    add("saturation_path_L5", sat["path_L5"]["observed_stabilization_n"] == 6
        and sat["path_L5"]["stabilized_value"] == {"total": 80, "goal": 10}, str(sat["path_L5"]))
    add("saturation_cycle_L6", sat["cycle_L6"]["observed_stabilization_n"] == 7
        and sat["cycle_L6"]["stabilized_value"] == {"total": 1024, "goal": 204}, str(sat["cycle_L6"]))

    # 3. polynomial evaluations at held-out n
    n_s = sp.symbols("n")
    polys = det["scaling_polynomials"]
    def pexpr(key: str, which: str, nn: int) -> int:
        return int(sp.sympify(polys[key][which]["expr"]).subs(n_s, nn))
    add("poly_star_L5_total_n12", pexpr("star_L5", "total", 12) == 126720, str(pexpr("star_L5", "total", 12)))
    add("poly_star_L5_goal_zero", pexpr("star_L5", "goal", 12) == 0)
    add("poly_complete_L5_n10", pexpr("complete_L5", "total", 10) == 1767360 and pexpr("complete_L5", "goal", 10) == 620256)
    add("poly_complete_L6_n8", pexpr("complete_L6", "total", 8) == 2401920 and pexpr("complete_L6", "goal", 8) == 1461600)
    add("poly_complete_L6_n12", pexpr("complete_L6", "total", 12) == 144506880 and pexpr("complete_L6", "goal", 12) == 80942400)

    # 4. variants and thresholds
    var = det["rule_resource_threshold_variants_path6"]
    add("theta3_inert", var["theta3"]["counts"]["5"]["total"] == 0 and var["theta3"]["counts"]["6"]["total"] == 0)
    add("single_raw_inert", var["single_raw_monomer"]["counts"]["5"]["total"] == 0)
    add("no_catalysis_no_goal", var["no_catalysis"]["counts"]["5"]["goal"] == 0
        and var["no_catalysis"]["counts"]["6"]["goal"] == 0)
    add("scaffold_only_1_17", var["scaffold_only_role"]["counts"]["5"]["total"] == 17
        and var["scaffold_only_role"]["counts"]["5"]["goal"] == 1)
    add("theta1_584_79", var["theta1"]["counts"]["5"]["total"] == 584 and var["theta1"]["counts"]["5"]["goal"] == 79)

    # 5. min events and star topology
    me = det["min_goal_events_n6"]
    add("min_events_path5", me["path"]["min_events"] == 5)
    add("min_events_star_none", me["star"]["min_events"] is None)
    add("star_longest_path_3", all(v == 3 for v in det["star_longest_simple_path_vertices"].values()))

    # 6. terminal statistics
    term = det["path6_L6_terminal"]
    add("path6_L6_all_terminal", term["total"] == 160 and term["terminal_without_disruption"] == 160
        and term["goal"] == 35 and term["all_scaffold"] == 5
        and term["structure_histogram"] == {"scaffold=1,role=5": 5, "scaffold=2,role=4": 25,
                                            "scaffold=3,role=3": 50, "scaffold=4,role=2": 50,
                                            "scaffold=5,role=1": 25, "scaffold=6,role=0": 5}, str(term))
    # every disruption-free n=6 run is terminal at length 6 (independent enumeration)
    all_term = True
    for graph in ("path", "cycle", "star", "grid2x3"):
        ws = []
        ini = _initial(graph, 6)
        def rec6(st, d, _ini=ini, _graph=graph):
            if d == 6:
                ws.append(st)
                return
            for _a, nxt in _enabled_independent(_graph, st):
                rec6(nxt, d + 1)
        rec6(ini, 0)
        if any(_enabled_independent(graph, st) for st in ws):
            all_term = False
    add("n6_all_disruption_free_runs_terminal_at_L6", all_term and
        det["n6_disruption_free_termination"]["cycle"]["terminal_L6"] == 624
        and det["n6_disruption_free_termination"]["grid2x3"]["terminal_L6"] == 2456
        and det["n6_disruption_free_termination"]["star"]["terminal_L6"] == 3840)

    # 7. choice laws
    ch = det["choice_laws"]
    add("choice_path6_L5_all_1_8", all(_frac(ch["path_n6_L5"][k]) == Fraction(1, 8)
                                       for k in ("word", "event_uniform", "site_uniform")))
    add("choice_path6_L6_all_7_32", all(_frac(ch["path_n6_L6"][k]) == Fraction(7, 32)
                                        for k in ("word", "event_uniform", "site_uniform")))
    add("choice_cycle6_L6_distinct", _frac(ch["cycle_n6_L6"]["word"]) == Fraction(53, 156)
        and _frac(ch["cycle_n6_L6"]["event_uniform"]) == Fraction(11, 32)
        and _frac(ch["cycle_n6_L6"]["site_uniform"]) == Fraction(11, 32))
    add("choice_grid_L5_distinct", _frac(ch["grid2x3_n6_L5"]["word"]) == Fraction(43, 260)
        and _frac(ch["grid2x3_n6_L5"]["event_uniform"]) == Fraction(2123, 12960)
        and _frac(ch["grid2x3_n6_L5"]["site_uniform"]) == Fraction(107, 648))
    add("choice_star_zero", _frac(ch["star_n6_L5"]["word"]) == 0)

    # 8. disturbance hitting probabilities
    dist = det["disturbance_path4_reduced_goal"]
    add("disturbance_h1_fraction", _frac(dist["table"]["1"]["h_fraction"]) == Fraction(6139, 23860))
    add("disturbance_h_half_fraction", _frac(dist["table"]["1/2"]["h_fraction"]) == Fraction(3223, 7122))
    vals = [_frac(dist["table"][d]["h_fraction"]) for d in ("1/4", "1/2", "5/8", "3/4", "1", "2", "4")]
    add("disturbance_monotone", all(vals[i] >= vals[i + 1] for i in range(len(vals) - 1)))
    br = dist["half_probability_bracket"]
    add("disturbance_bracket", br["lower_d"] == "1/4" and br["upper_d"] == "1/2"
        and _frac(dist["table"]["1/4"]["h_fraction"]) >= Fraction(1, 2)
        and _frac(dist["table"]["1/2"]["h_fraction"]) < Fraction(1, 2))

    # 9. complete graph extinction times and scaling
    comp = con["complete_extinction_time"]
    e2_n6 = _complete_E1(Fraction(2, 6), 6)
    add("complete_E1_c2_n6_exact", _frac(comp["2"]["rows"][0]["E1_fraction"]) == e2_n6, str(e2_n6))
    row_half = [r for r in comp["1/2"]["rows"] if r["n"] == 40][0]
    lim_half = -math.log(0.5) / 0.5
    add("complete_subcritical_limit", abs(row_half["E1_float"] - lim_half) < 0.05,
        f"{row_half['E1_float']} vs {lim_half}")
    row_c2 = [r for r in comp["2"]["rows"] if r["n"] == 120][0]
    add("complete_supercritical_exponent_trend", abs(row_c2["logE1_over_n"] - (math.log(2) - 0.5)) < 0.02,
        f"{row_c2['logE1_over_n']}")
    crit = con["complete_critical_c1_log_scaling"]
    add("complete_critical_log_growth", all(0.5 < r["E1_over_log_n"] < 1.0 for r in crit)
        and crit[-1]["E1_float"] > crit[0]["E1_float"], str(crit))

    # 10. complete stationary with nucleation
    ex = con["complete_stationary_example"]
    pi = [Fraction(s) for s in ex["pi"]]
    add("stationary_sum_1", sum(pi) == 1, str(sum(pi)))
    add("stationary_org_mass", _frac(ex["mass_k_ge_3"]) == sum(pi[3:]))
    add("stationary_mean", _frac(ex["mean_k"]) == sum(k * p for k, p in enumerate(pi)))
    # recompute pi independently
    n, lam, eps = 6, Fraction(1, 12), Fraction(1, 20)
    w = [Fraction(1)]
    for k in range(1, n + 1):
        w.append(w[-1] * (n - k + 1) * (lam * (k - 1) + eps) / k)
    Z = sum(w)
    pi2 = [x / Z for x in w]
    add("stationary_recomputed", pi2 == pi)

    # 11. nucleation thresholds: positive and monotone in n for c=1/2
    thr = con["complete_nucleation_thresholds"]
    roots_half = [thr[f"c1/2_n{n}"]["positive_root_approx"][0] for n in (6, 8, 10)]
    add("nucleation_threshold_positive_monotone",
        all(0 < r < 2 for r in roots_half) and roots_half[0] < roots_half[1] < roots_half[2],
        str(roots_half))

    # 12. star ladder exact
    add("star_N1_exact_3_2", _star_expect_N(1, Fraction(1)) == Fraction(3, 2))
    e4 = _star_expect_N(4, Fraction(1))
    stored_e4 = [r for r in con["star_exact_lambda1"]["rows"] if r["N"] == 4][0]["E_from_hub_infected"]
    add("star_N4_exact_matches", abs(float(e4) - stored_e4) < 1e-12, f"{float(e4)} vs {stored_e4}")
    rowN10 = con["star_exact_lambda1"]["rows"][-1]
    predicted = 2 * math.log(2) - math.log(3)
    add("star_N10_exponent_near_prediction", abs(rowN10["log_E10_over_N"] - predicted) < 0.05,
        f"{rowN10['log_E10_over_N']} vs {predicted}")

    # 13. path/cycle contact exact
    e4_cp = _check_path4_contact_E_all_lam2()
    stored_cp = _frac(con["path_exact_extinction_times"]["4"]["2"]["E_all_fraction"])
    add("path_n4_lam2_exact", e4_cp == stored_cp, str(e4_cp))
    pe = con["path_exact_extinction_times"]
    add("path_E_increases_with_n_and_lam",
        pe["4"]["2"]["E_all_float"] < pe["5"]["2"]["E_all_float"] < pe["6"]["2"]["E_all_float"]
        < pe["7"]["2"]["E_all_float"]
        and pe["6"]["1/2"]["E_all_float"] < pe["6"]["2"]["E_all_float"])

    # 14. schema / meta sanity
    add("schema", results.get("schema") == "f_statistical_team1_v1")
    add("deterministic_no_randomness", "random" not in json.dumps(results.get("meta", {})).lower()
        or results.get("meta", {}).get("deterministic") is True)

    failed = [{"name": n, "detail": d} for n, ok, d in checks if not ok]
    return {
        "ok": len(failed) == 0,
        "checks_total": len(checks),
        "checks_failed": failed,
        "passed_names": [n for n, ok, _d in checks if ok],
    }


def tamper_probes(results: Dict[str, Any]) -> Dict[str, Any]:
    mutations: List[Tuple[str, Any]] = []

    def mutate(name: str, fn) -> None:
        d = copy.deepcopy(results)
        fn(d)
        mutations.append((name, d))

    mutate("path6_goal", lambda d: d["deterministic_family"]["baseline_counts_n5_12"]["path_L5"][1].__setitem__("goal", 9))
    mutate("path6_L6_total", lambda d: d["deterministic_family"]["baseline_counts_n5_12"]["path_L6"][1].__setitem__("total", 161))
    mutate("star_goal_poly", lambda d: d["deterministic_family"]["scaling_polynomials"]["star_L5"]["goal"].__setitem__("expr", "1"))
    mutate("complete_poly_coeff", lambda d: d["deterministic_family"]["scaling_polynomials"]["complete_L5"]["goal"].__setitem__("expr", "(n-4)*(n-3)*(n-2)*(44*n**2-307*n+616)"))
    mutate("theta3_total", lambda d: d["deterministic_family"]["rule_resource_threshold_variants_path6"]["theta3"]["counts"]["5"].__setitem__("total", 1))
    mutate("scaffold_only_total", lambda d: d["deterministic_family"]["rule_resource_threshold_variants_path6"]["scaffold_only_role"]["counts"]["5"].__setitem__("total", 18))
    mutate("choice_event", lambda d: d["deterministic_family"]["choice_laws"]["cycle_n6_L6"]["event_uniform"].__setitem__("fraction", "1/3"))
    mutate("disturbance_h1", lambda d: d["deterministic_family"]["disturbance_path4_reduced_goal"]["table"]["1"].__setitem__("h_fraction", "6138/23860"))
    mutate("disturbance_bracket", lambda d: d["deterministic_family"]["disturbance_path4_reduced_goal"]["half_probability_bracket"].__setitem__("lower_d", "1/2"))
    mutate("complete_E1_n6", lambda d: d["contact_family"]["complete_extinction_time"]["2"]["rows"][0].__setitem__("E1_fraction", "1/1"))
    mutate("stationary_pi", lambda d: d["contact_family"]["complete_stationary_example"]["pi"].__setitem__(0, "1/2"))
    mutate("star_N4", lambda d: d["contact_family"]["star_exact_lambda1"]["rows"][3].__setitem__("E_from_hub_infected", 3.55))
    mutate("path_n4_cp", lambda d: d["contact_family"]["path_exact_extinction_times"]["4"]["2"].__setitem__("E_all_fraction", "1/1"))
    mutate("min_events", lambda d: d["deterministic_family"]["min_goal_events_n6"]["path"].__setitem__("min_events", 4))
    mutate("star_longest_path", lambda d: d["deterministic_family"]["star_longest_simple_path_vertices"].__setitem__("5", 4))

    rejected = 0
    missed: List[str] = []
    for name, d in mutations:
        res = verify(d)
        if res["ok"]:
            missed.append(name)
        else:
            rejected += 1
    return {"tamper_total": len(mutations), "tamper_rejected": rejected, "tamper_missed": missed}


def main() -> None:
    path = Path(__file__).resolve().parent / "results.json"
    results = json.loads(path.read_text(encoding="utf-8"))
    v = verify(results)
    t = tamper_probes(results)
    out = {"verify": v, "tamper": t,
           "ok": bool(v["ok"] and t["tamper_rejected"] == t["tamper_total"])}
    print(json.dumps(out, indent=2))
    if not out["ok"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
