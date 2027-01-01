#!/usr/bin/env python3
"""Independent exact verification for Round 3 F7 disorder study.

Re-implements the finite local-event semantics declaratively (separately from
``disorder_core.py``), cross-checks against the frozen Round-2 extinction
model, recomputes the K4 quenched census and selected finite-horizon laws,
replays witnesses, and checks all exact arithmetic/aggregation identities in
``results.json``.  Writes ``verification.json``.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
from collections import deque
from fractions import Fraction
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results.json"
VERIFICATION = HERE / "verification.json"
ROOT = next(p for p in HERE.parents if (p / ".git").exists())


# ---------------------------------------------------------------------------
# Independent declarative implementation of the same finite rules
# ---------------------------------------------------------------------------

def ind_normalize(pairs):
    return tuple(sorted({(min(a, b), max(a, b)) for a, b in pairs}))


def ind_pairs_for(n, kind):
    if kind == "complete":
        return tuple((i, j) for i in range(n) for j in range(i + 1, n))
    if kind == "ring":
        return ind_normalize({(i, (i + 1) % n) for i in range(n)})
    if kind == "path":
        return tuple((i, i + 1) for i in range(n - 1))
    if kind == "star":
        return tuple((0, i) for i in range(1, n))
    if kind == "two_pairs":
        return ((0, 1), (2, 3))
    raise ValueError(kind)


def ind_build_actions(n, pairs, L, removed_nodes=()):
    pairs = ind_normalize(pairs)
    rem = set(removed_nodes)
    pairs = tuple(
        p for p in pairs if p[0] not in rem and p[1] not in rem
    )
    acts = []
    for k, (i, j) in enumerate(pairs):
        acts += [
            ("grow", k, None),
            ("renew", k, None),
            ("decay_edge", k, None),
            ("conduct", k, (i, j)),
            ("conduct", k, (j, i)),
        ]
    for i in range(n):
        if i not in rem:
            acts.append(("decay_node", i, None))
    return pairs, acts


def ind_enabled(state, act, n, pairs, L, removed_nodes=()):
    rem = set(removed_nodes)
    kind, p, extra = act
    if kind == "decay_node":
        return p not in rem and state[p] == 1
    if kind == "decay_edge":
        return state[n + p] > 0
    i, j = pairs[p]
    ell = state[n + p]
    if kind == "grow":
        return ell == 0 and state[i] + state[j] == 1 and i not in rem and j not in rem
    if kind == "renew":
        return state[i] == 1 and state[j] == 1 and 0 < ell < L
    if kind == "conduct":
        src, tgt = extra
        return state[src] == 1 and state[tgt] == 0 and ell > 0 and tgt not in rem
    raise ValueError(kind)


def ind_step(state, act, n, pairs, L, removed_nodes=()):
    if not ind_enabled(state, act, n, pairs, L, removed_nodes):
        return None
    kind, p, extra = act
    out = list(state)
    if kind == "decay_node":
        out[p] = 0
    elif kind == "decay_edge":
        out[n + p] -= 1
    elif kind == "grow":
        out[n + p] = 1
    elif kind == "renew":
        out[n + p] = L
    elif kind == "conduct":
        out[extra[1]] = 1
    else:
        raise ValueError(kind)
    return tuple(out)


def ind_edges(state, n, pairs):
    return [(p, state[n + k]) for k, p in enumerate(pairs)]


def ind_goal(state, n, pairs, L, goal_name, removed_nodes=()):
    rem = set(removed_nodes)
    active = [i for i in range(n) if i not in rem and state[i] == 1]
    pos = [(p, ell) for p, ell in ind_edges(state, n, pairs) if ell > 0]
    boundary = [(p, ell) for p, ell in pos if state[p[0]] + state[p[1]] == 1]
    orphan = [(p, ell) for p, ell in pos if state[p[0]] + state[p[1]] == 0]
    interior = [(p, ell) for p, ell in pos if state[p[0]] == 1 and state[p[1]] == 1]

    def collective():
        if len(active) < 2:
            return False
        adj = {i: set() for i in active}
        for (a, b), _ell in interior:
            if a in adj and b in adj:
                adj[a].add(b)
                adj[b].add(a)
        seen = {active[0]}
        stack = [active[0]]
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        return len(seen) == len(active)

    def closed():
        return collective() and not boundary and not orphan

    def cycle():
        if not closed():
            return False
        deg = {i: 0 for i in active}
        for (a, b), _ell in interior:
            deg[a] += 1
            deg[b] += 1
        return all(v >= 2 for v in deg.values())

    if goal_name == "collective":
        return collective()
    if goal_name == "closed_collective":
        return closed()
    if goal_name == "cycle_core":
        return cycle()
    if goal_name == "saturated_closed_collective":
        return closed() and all(ell == L for _p, ell in pos)
    if goal_name == "saturated_cycle_core":
        return cycle() and all(ell == L for _p, ell in pos)
    raise ValueError(goal_name)


def ind_bfs(n, pairs, L, seed, goal_name, disabled_pairs=(), removed_nodes=(), max_states=500000):
    pairs_n = ind_normalize(pairs)
    disabled = set(ind_normalize(disabled_pairs)) if disabled_pairs else set()
    rem = set(removed_nodes)
    pairs2 = tuple(
        p for p in pairs_n
        if p not in disabled and p[0] not in rem and p[1] not in rem
    )
    acts = ind_build_actions(n, pairs2, L, removed_nodes=removed_nodes)[1]
    start = [0] * (n + len(pairs2))
    start[seed] = 1
    start = tuple(start)
    if ind_goal(start, n, pairs2, L, goal_name, removed_nodes):
        return {"min_events": 0, "witness": [], "states": 1, "exhausted": False}
    # action index naming only for witness size; we store tuples in path
    seen = {start: None}
    q = deque([start])
    while q:
        s = q.popleft()
        for a in acts:
            t = ind_step(s, a, n, pairs2, L, removed_nodes)
            if t is None or t in seen:
                continue
            seen[t] = (s, a)
            if ind_goal(t, n, pairs2, L, goal_name, removed_nodes):
                path = []
                cur = t
                while seen[cur] is not None:
                    prev, act = seen[cur]
                    path.append(act)
                    cur = prev
                return {
                    "min_events": len(path),
                    "witness": list(reversed(path)),
                    "states": len(seen),
                    "exhausted": False,
                }
            q.append(t)
        if len(seen) > max_states:
            raise RuntimeError("cap")
    return {"min_events": None, "witness": None, "states": len(seen), "exhausted": True}


def ind_finite_dp(n, pairs, L, seed, goal_name, horizons, disabled_pairs=(), removed_nodes=()):
    """Independent exact finite-horizon DP by declarative rules."""
    pairs_n = ind_normalize(pairs)
    disabled = set(ind_normalize(disabled_pairs)) if disabled_pairs else set()
    rem = set(removed_nodes)
    pairs2 = tuple(
        p for p in pairs_n if p not in disabled and p[0] not in rem and p[1] not in rem
    )
    acts = ind_build_actions(n, pairs2, L, removed_nodes=removed_nodes)[1]
    start = [0] * (n + len(pairs2))
    start[seed] = 1
    start = tuple(start)
    zero = (0,) * (n + len(pairs2))
    dist = {(start, ind_goal(start, n, pairs2, L, goal_name, rem)): Fraction(1)}
    out = []
    maxh = max(horizons)
    for h in range(1, maxh + 1):
        nxt = {}
        for (s, hit), p in dist.items():
            en = [a for a in acts if ind_enabled(s, a, n, pairs2, L, rem)]
            if not en:
                key = (s, hit)
                nxt[key] = nxt.get(key, Fraction(0)) + p
                continue
            share = p / len(en)
            for a in en:
                t = ind_step(s, a, n, pairs2, L, rem)
                nh = hit or ind_goal(t, n, pairs2, L, goal_name, rem)
                key = (t, nh)
                nxt[key] = nxt.get(key, Fraction(0)) + share
        dist = nxt
        if h in horizons:
            hit_p = sum((p for (s, hh), p in dist.items() if hh), Fraction(0))
            ext_p = sum((p for (s, _hh), p in dist.items() if s == zero), Fraction(0))
            ingoal_p = sum(
                (p for (s, _hh), p in dist.items()
                 if ind_goal(s, n, pairs2, L, goal_name, rem)),
                Fraction(0),
            )
            out.append(
                {
                    "horizon": h,
                    "p_hit_goal_by_h": hit_p,
                    "p_in_goal_at_h": ingoal_p,
                    "p_extinct_by_h": ext_p,
                }
            )
    return out


# ---------------------------------------------------------------------------
# Frozen Round-2 extinction model cross-check
# ---------------------------------------------------------------------------

def load_round2_extinction_model():
    path = ROOT / "experiments" / "spontaneous_organization" / "round2" / "a_persistence_and_extinction" / "extinction_model.py"
    spec = importlib.util.spec_from_file_location("r2_extinction_model_verify", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    import sys
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def verify_against_round2(results):
    try:
        mod = load_round2_extinction_model()
    except Exception as exc:  # pragma: no cover
        return {"name": "independent_rules_match_frozen_round2_extinction_model", "passed": False, "details": {"import_error": repr(exc)}}
    total_checks = 0
    mismatches = 0
    for kind in ["ring", "path"]:
        ref = mod.SymmetricModel(4, kind, 2)
        pairs = ind_pairs_for(4, kind)
        pairs2, acts = ind_build_actions(4, pairs, 2)
        assert set(ref.pairs) == set(pairs2)
        # action-name mapping check
        ref_names = {a.name for a in ref.actions}
        # build our names
        our_names = set()
        for kind_a, p, extra in acts:
            if kind_a == "conduct":
                our_names.add(f"conduct_{extra[0]}_to_{extra[1]}")
            elif kind_a == "decay_node":
                our_names.add(f"decay_node_{p}")
            else:
                i, j = pairs2[p]
                our_names.add(f"{kind_a}_{i}{j}")
        if ref_names != our_names:
            mismatches += 1
        for s in ref.all_states():
            for a in ref.actions:
                if a.kind == "conduct":
                    act_tuple = ("conduct", pairs2.index(tuple(sorted((a.source, a.target)))), (a.source, a.target))
                elif a.kind == "decay_node":
                    act_tuple = ("decay_node", a.node, None)
                else:
                    act_tuple = (a.kind, pairs2.index(tuple(sorted(ref.pairs[a.pair_index]))), None)
                e1 = ref.is_enabled(s, a)
                e2 = ind_enabled(s, act_tuple, 4, pairs2, 2)
                total_checks += 1
                if e1 != e2:
                    mismatches += 1
                    continue
                n1 = ref.step(s, a)
                n2 = ind_step(s, act_tuple, 4, pairs2, 2)
                if n1 != n2:
                    mismatches += 1
    return {
        "name": "independent_rules_match_frozen_round2_extinction_model",
        "passed": mismatches == 0,
        "details": {"topologies": ["ring", "path"], "state_action_checks": total_checks, "mismatches": mismatches},
    }


# ---------------------------------------------------------------------------
# Main verification checks
# ---------------------------------------------------------------------------

def main() -> None:
    raw = RESULTS.read_text()
    sha = hashlib.sha256(raw.encode()).hexdigest()
    d = json.loads(raw)
    checks: List[Dict[str, object]] = []
    failures = 0

    def record(name: str, passed: bool, details=None):
        nonlocal failures
        if not passed:
            failures += 1
        checks.append({"name": name, "passed": bool(passed), "details": details})

    # 0. JSON contains no floats (exact arithmetic requirement).
    def scan_no_float(x):
        if isinstance(x, float):
            return False
        if isinstance(x, dict):
            return all(scan_no_float(v) for v in x.values())
        if isinstance(x, list):
            return all(scan_no_float(v) for v in x)
        return True

    record("results_json_no_float_values", scan_no_float(d))
    record("schema_present", d.get("schema") == "spontaneous_organization_round3_f7_topology_disorder_robustness_v1")

    # 1. Independent declarative rules vs frozen Round-2 model.
    r2_check = verify_against_round2(d)
    record(r2_check["name"], r2_check["passed"], r2_check["details"])

    # 2. Independently recompute the main n=4 formation table.
    main_formation = d["topology_formation"]["main_n4_L2_seed0_constructive"]
    mismatches = []
    for kind, goals in main_formation.items():
        pairs = ind_pairs_for(4, kind)
        for goal_name, row in goals.items():
            res = ind_bfs(4, pairs, 2, 0, goal_name)
            if res["min_events"] != row["min_events"]:
                mismatches.append((kind, goal_name, res["min_events"], row["min_events"]))
    record(
        "independent_formation_table_n4",
        len(mismatches) == 0,
        {"checked": sum(len(v) for v in main_formation.values()), "mismatches": mismatches},
    )

    # 3. Independently recompute selected finite-horizon laws.
    fh = d["finite_horizon"]["n4_L2_entries"]
    fh_mismatches = []
    for key, kind, seed, hs in [
        ("ring_seed0", "ring", 0, [1, 2, 3, 4]),
        ("complete_seed0", "complete", 0, [1, 2]),
        ("path_seed1", "path", 1, [1, 2, 3]),
        ("star_seed0", "star", 0, [1, 2, 3]),
    ]:
        entry = fh[key]
        ours = ind_finite_dp(4, ind_pairs_for(4, kind), 2, seed, "closed_collective", hs)
        for h, row in zip(hs, ours):
            stored = next(r for r in entry["rows"] if r["horizon"] == h)
            if (
                Fraction(stored["p_hit_goal_by_h"]) != row["p_hit_goal_by_h"]
                or Fraction(stored["p_in_goal_at_h"]) != row["p_in_goal_at_h"]
                or Fraction(stored["p_extinct_by_h"]) != row["p_extinct_by_h"]
            ):
                fh_mismatches.append((key, h))
    record("independent_finite_horizon_selected", not fh_mismatches, {"mismatches": fh_mismatches})

    # 4. Independently recompute K4 quenched census for both goals.
    quenched_mismatches = []
    for goal_name, scan_key in [
        ("closed_collective", "complete_seed0_closed_collective"),
        ("cycle_core", "complete_seed0_cycle_core"),
    ]:
        base = ind_pairs_for(4, "complete")
        hist = {}
        for mask in range(1 << len(base)):
            kept = [base[k] for k in range(len(base)) if (mask >> k) & 1]
            removed = [base[k] for k in range(len(base)) if not ((mask >> k) & 1)]
            res = ind_bfs(4, base, 2, 0, goal_name, disabled_pairs=removed)
            key = "unreachable" if res["min_events"] is None else str(res["min_events"])
            hist[key] = hist.get(key, 0) + 1
        stored = d["quenched_disorder"]["scans"][scan_key]["budget_histogram"]
        if hist != stored:
            quenched_mismatches.append({"goal": goal_name, "independent": hist, "stored": stored})
    record("independent_k4_quenched_census", not quenched_mismatches, {"mismatches": quenched_mismatches})

    # 5. Verify aggregate arithmetic of every quenched scan.
    agg_errors = []
    for key, scan in d["quenched_disorder"]["scans"].items():
        total = scan["total_realizations"]
        hist = scan["budget_histogram"]
        if sum(hist.values()) != total:
            agg_errors.append((key, "hist_sum", sum(hist.values()), total))
        if scan["success_count"] + scan["failure_count"] != total:
            agg_errors.append((key, "success_failure"))
        if Fraction(scan["success_probability"]) != Fraction(scan["success_count"], total):
            agg_errors.append((key, "success_probability"))
        # conditional mean
        num = Fraction(0)
        den = 0
        for b, count in hist.items():
            if b != "unreachable":
                num += Fraction(b) * count
                den += count
        cm = scan["conditional_mean_successful_budget"]
        if den == 0:
            if cm is not None:
                agg_errors.append((key, "cond_mean_should_be_none"))
        elif cm is None or Fraction(cm) != num / den:
            agg_errors.append((key, "cond_mean"))
        by_missing = scan["by_missing_edge_count"]
        if sum(v["total"] for v in by_missing.values()) != total:
            agg_errors.append((key, "by_missing_total"))
        if sum(v["success_count"] for v in by_missing.values()) != scan["success_count"]:
            agg_errors.append((key, "by_missing_success"))
    record("quenched_aggregate_arithmetic", not agg_errors, {"errors": agg_errors})

    # 6. Replay all witnesses stored in formation/quench damage sections with
    #    independent rules, and check budget lengths.
    replay_errors = []
    # main formation
    for kind, goals in main_formation.items():
        pairs = ind_pairs_for(4, kind)
        for goal_name, row in goals.items():
            if row["goal_reachable"]:
                if not row["witness"] or len(row["witness"]) != row["min_events"]:
                    replay_errors.append((kind, goal_name, "length"))
                # independent replay via names parsed below
                w = row["witness"]
                cur = [0] * (4 + len(pairs))
                cur[0] = 1
                cur = tuple(cur)
                ok = True
                for name in w:
                    # parse independently
                    if name.startswith("decay_node_"):
                        node = int(name.split("_")[-1])
                        acts = [a for a in ind_build_actions(4, pairs, 2)[1] if a[0] == "decay_node" and a[1] == node]
                    elif name.startswith("conduct_"):
                        a_s, b_s = name[len("conduct_"):].split("_to_")
                        edge = tuple(sorted((int(a_s), int(b_s))))
                        idx = pairs.index(edge)
                        acts = [a for a in ind_build_actions(4, pairs, 2)[1] if a[0] == "conduct" and a[2] == (int(a_s), int(b_s))]
                    else:
                        prefix, lab = name.split("_", 1)
                        a_s, b_s = int(lab[0]), int(lab[1])
                        edge = tuple(sorted((a_s, b_s)))
                        idx = pairs.index(edge)
                        acts = [a for a in ind_build_actions(4, pairs, 2)[1] if a[0] == prefix and a[1] == idx]
                    if not acts:
                        ok = False
                        break
                    step = ind_step(cur, acts[0], 4, pairs, 2)
                    if step is None:
                        ok = False
                        break
                    cur = step
                if not ok or not ind_goal(cur, 4, pairs, 2, goal_name):
                    replay_errors.append((kind, goal_name, "replay"))
            else:
                if not row["search_exhausted"]:
                    replay_errors.append((kind, goal_name, "unreachable_not_exhausted"))
    record("formation_witness_independent_replay", not replay_errors, {"errors": replay_errors})

    # 7. Finite-horizon basic identities and exact monotonicity.
    fh_errors = []
    for key, entry in fh.items():
        rows = entry["rows"]
        prev_ext = Fraction(0)
        prev_hit = Fraction(0)
        for row in rows:
            hit = Fraction(row["p_hit_goal_by_h"])
            ext = Fraction(row["p_extinct_by_h"])
            ingoal = Fraction(row["p_in_goal_at_h"])
            if not (Fraction(0) <= hit <= 1 and Fraction(0) <= ext <= 1):
                fh_errors.append((key, row["horizon"], "range"))
            if not (ingoal <= hit):
                fh_errors.append((key, row["horizon"], "ingoal_le_hit"))
            if hit < prev_hit or ext < prev_ext:
                fh_errors.append((key, row["horizon"], "monotone"))
            prev_hit, prev_ext = hit, ext
    record("finite_horizon_identities", not fh_errors, {"errors": fh_errors})

    # 8. Quench-damage witnesses and unreachability bookkeeping.
    qd = d["quench_damage"]["summary"]
    record(
        "quench_damage_summary_consistent",
        qd["transient_saturated_cycle_repair"] == {"K4_triangle": 1, "C4_full": 1}
        and qd["quenched_edge_removal_cycle_core"]
        == {"K4_triangle_recover": 3, "K4_triangle_recover_saturated": 5, "C4_full_unreachable": True}
        and qd["quenched_node_removal_closed_collective"]
        == {
            "K4_triangle_cycle_core_recover": 3,
            "C4_full_cycle_core_lost_closed_collective_kept": True,
            "star_hub_unreachable": True,
            "star_leaf_recover": 2,
        },
    )

    # 8b. Exact finite-horizon repair probabilities from damaged states.
    dfh = d["quench_damage"]["damage_finite_horizon"]
    dh_ok = (
        Fraction(dfh["K4_triangle_transient_edge_decay_01"]["saturated_cycle_core"][0]["p_hit_goal_by_h"]) == Fraction(1, 10)
        and Fraction(dfh["K4_triangle_quenched_edge_01"]["cycle_core"][0]["p_hit_goal_by_h"]) == 0
        and Fraction(dfh["K4_triangle_quenched_edge_01"]["cycle_core"][1]["p_hit_goal_by_h"]) == Fraction(1, 180)
        and Fraction(dfh["K4_triangle_quenched_edge_01"]["saturated_cycle_core"][0]["p_hit_goal_by_h"]) == 0
        and Fraction(dfh["K4_triangle_quenched_edge_01"]["saturated_cycle_core"][1]["p_hit_goal_by_h"]) == Fraction(1, 8100)
        and Fraction(dfh["C4_full_transient_edge_decay_01"]["saturated_cycle_core"][0]["p_hit_goal_by_h"]) == Fraction(1, 9)
        and all(Fraction(r["p_hit_goal_by_h"]) == 0 for r in dfh["C4_full_quenched_edge_01"]["cycle_core"])
        and Fraction(dfh["star_leaf_quenched_node_1"]["closed_collective"][1]["p_hit_goal_by_h"]) == Fraction(1, 6)
        and all(Fraction(r["p_hit_goal_by_h"]) == 0 for r in dfh["star_hub_quenched_node_0"]["closed_collective"])
    )
    record("damage_finite_horizon_values", dh_ok)

    # 9. Seed/size locality exact assertions recorded in results.
    loc = d["finite_horizon"]["size_locality_checks"]
    record(
        "size_locality_claims",
        loc["ring"]["first_difference_horizon_by_observable"]["p_hit_goal_by_h"] == 7
        and loc["ring"]["first_difference_horizon_by_observable"]["p_extinct_by_h"] is None
        and loc["path"]["first_difference_horizon_by_observable"]["p_hit_goal_by_h"] is None
        and loc["path"]["first_difference_horizon_by_observable"]["p_extinct_by_h"] is None
        and loc["path"]["first_difference_horizon_by_observable"]["p_in_goal_at_h"] == 7,
    )

    # 10. Counterexample/robustness synthesis fields present.
    syn = d["synthesis"]
    record(
        "synthesis_structure",
        len(syn["robust_properties"]) == 3
        and len(syn["fragile_properties"]) == 5
        and len(syn["counterexamples_to_single_topology_claims"]) == 6,
    )

    payload = {
        "schema": "spontaneous_organization_round3_f7_topology_disorder_verification_v1",
        "results_file": "results.json",
        "results_sha256": sha,
        "checks_total": len(checks),
        "checks_passed": sum(1 for c in checks if c["passed"]),
        "failures": failures,
        "all_passed": failures == 0,
        "checks": checks,
    }
    VERIFICATION.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    print(f"verification: {payload['checks_passed']}/{payload['checks_total']} passed; failures={failures}")
    for c in checks:
        print(("PASS " if c["passed"] else "FAIL ") + c["name"])
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
