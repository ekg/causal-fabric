#!/usr/bin/env python3
"""Independent exact checks for E3 results (not an audit loop).

Recomputes fixed-horizon laws by state-distribution dynamic programming (not
word enumeration), recomputes causal-class counts by literal closure (not
union-find) on the feasible calibration worlds, and verifies exact rational
identities, refinement claims and counterexample witnesses recorded in
``data/e3_results.json``.

Run: python3 check_e3.py [--data path]
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict, deque
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from e3_core import (  # noqa: E402
    GlobalBudgetWorld,
    LocalBudgetWorld,
    LocalWorld,
    PrioritySerialWorld,
    TwoSiteBitWorld,
    make_enabling_vacuity_world,
    make_generational_world,
)


def restrict_world(base: LocalWorld, actions: Sequence[str]) -> LocalWorld:
    return LocalWorld(base.n, base.initial, {a: base.events[a] for a in actions}, base.goal_fn)


def dp_fixed_horizon(world: Any, length: int) -> Dict[str, Any]:
    """Exact state-distribution DP for P_UE, P_US, P_UH (independent of words)."""
    start = world.initial
    g0 = bool(world.goal(start))
    # counts of legal words per (state, ever-hit)
    counts: Dict[Tuple[Any, bool], int] = {(start, g0): 1}
    dist_ue: Dict[Tuple[Any, bool], Fraction] = {(start, g0): Fraction(1)}
    dist_us: Dict[Tuple[Any, bool], Fraction] = {(start, g0): Fraction(1)}
    for _ in range(length):
        ncounts: Dict[Tuple[Any, bool], int] = defaultdict(int)
        nue: Dict[Tuple[Any, bool], Fraction] = defaultdict(Fraction)
        nus: Dict[Tuple[Any, bool], Fraction] = defaultdict(Fraction)
        for (state, hit), c in counts.items():
            en = world.enabled(state)
            for a in en:
                nxt = world.apply(state, a)
                assert nxt is not None
                ncounts[(nxt, hit or bool(world.goal(nxt)))] += c
        for (state, hit), mass in dist_ue.items():
            en = world.enabled(state)
            if not en:
                nue[(state, hit)] += mass
                continue
            share = mass / len(en)
            for a in en:
                nxt = world.apply(state, a)
                assert nxt is not None
                nue[(nxt, hit or bool(world.goal(nxt)))] += share
        for (state, hit), mass in dist_us.items():
            en = world.enabled(state)
            if not en:
                nus[(state, hit)] += mass
                continue
            by_site: Dict[int, List[str]] = defaultdict(list)
            for a in en:
                by_site[world.site(a)].append(a)
            for site, acts in by_site.items():
                for a in acts:
                    nxt = world.apply(state, a)
                    assert nxt is not None
                    nus[(nxt, hit or bool(world.goal(nxt)))] += mass / (
                        len(by_site) * len(acts)
                    )
        counts, dist_ue, dist_us = ncounts, nue, nus
    total_words = sum(counts.values())
    goal_words = sum(c for (st, _h), c in counts.items() if world.goal(st))
    hit_words = sum(c for (_st, h), c in counts.items() if h)
    return {
        "length": length,
        "legal_word_count": total_words,
        "goal_word_count": goal_words,
        "goal_hit_word_count": hit_words,
        "P_UH_goal": Fraction(goal_words, total_words),
        "P_UH_hit": Fraction(hit_words, total_words),
        "P_UE_goal": sum(
            (m for (st, _h), m in dist_ue.items() if world.goal(st)), Fraction(0)
        ),
        "P_UE_hit": sum((m for (_st, h), m in dist_ue.items() if h), Fraction(0)),
        "P_US_goal": sum(
            (m for (st, _h), m in dist_us.items() if world.goal(st)), Fraction(0)
        ),
        "P_US_hit": sum((m for (_st, h), m in dist_us.items() if h), Fraction(0)),
    }


def literal_word_list(world: Any, length: int) -> List[Tuple[str, ...]]:
    out: List[Tuple[str, ...]] = []

    def dfs(state: Any, prefix: Tuple[str, ...]) -> None:
        if len(prefix) == length:
            out.append(prefix)
            return
        for a in world.actions():
            nxt = world.apply(state, a)
            if nxt is not None:
                dfs(nxt, prefix + (a,))

    dfs(world.initial, ())
    return out


def literal_trace_classes(world: Any, length: int) -> Dict[str, Any]:
    """Independent literal swap-closure computation of operational classes."""
    words = literal_word_list(world, length)
    index = {w: i for i, w in enumerate(words)}

    def prefix_states(word: Tuple[str, ...]) -> Tuple[Any, ...]:
        st = world.initial
        states = [st]
        for a in word:
            st = world.apply(st, a)
            assert st is not None
            states.append(st)
        return tuple(states)

    pstates = [prefix_states(w) for w in words]

    def diamond(i: int, k: int) -> bool:
        a, b = words[i][k], words[i][k + 1]
        s = pstates[i][k]
        sa = world.apply(s, a)
        sb = world.apply(s, b)
        if sa is None or sb is None:
            return False
        sab = world.apply(sa, b)
        sba = world.apply(sb, a)
        return sab is not None and sba is not None and sab == sba

    seen = [False] * len(words)
    classes: List[List[int]] = []
    for i in range(len(words)):
        if seen[i]:
            continue
        stack = [i]
        seen[i] = True
        comp = []
        while stack:
            j = stack.pop()
            comp.append(j)
            w = words[j]
            for k in range(length - 1):
                if not diamond(j, k):
                    continue
                sw = w[:k] + (w[k + 1], w[k]) + w[k + 2 :]
                jj = index.get(sw)
                assert jj is not None, "diamond swap missing from legal words"
                if not seen[jj]:
                    seen[jj] = True
                    stack.append(jj)
        classes.append(comp)
    endpoints = {pstates[c[0]][-1] for c in classes}
    assert all(len({pstates[j][-1] for j in c}) == 1 for c in classes)
    return {
        "class_count": len(classes),
        "goal_class_count": sum(
            1 for c in classes if world.goal(pstates[c[0]][-1])
        ),
        "endpoint_count": len(endpoints),
    }


def frac(s: Any) -> Fraction:
    return Fraction(str(s))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(HERE / "data" / "e3_results.json"))
    args = ap.parse_args()
    R = json.loads(Path(args.data).read_text())
    errors: List[str] = []
    checks: List[str] = []

    def check(cond: bool, msg: str) -> None:
        if cond:
            checks.append(msg)
        else:
            errors.append(msg)

    # --- exactness hygiene: only explicitly diagnostic floats ---
    def walk(obj: Any, path: str) -> None:
        if isinstance(obj, dict):
            for k, v in obj.items():
                walk(v, f"{path}.{k}")
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                walk(v, f"{path}[{i}]")
        elif isinstance(obj, float):
            leaf = path.split(".")[-1].split("[")[0]
            if not (leaf.endswith("_approx")):
                errors.append(f"unexpected float at {path}: {obj}")
    walk(R, "$")
    check(not any(e.startswith("unexpected float") for e in errors), "no undocumented floats")

    # --- rebuild worlds ---
    base = {g: make_generational_world(g) for g in ("path", "cycle")}
    growth = {
        g: restrict_world(
            base[g], [a for a in base[g].actions() if not a.startswith("disrupt_")]
        )
        for g in ("path", "cycle")
    }
    full = base

    # --- independent DP verification of every fixed-horizon summary ---
    def verify_summary(label: str, world: Any, length: int, recorded: Dict[str, Any]) -> None:
        dp = dp_fixed_horizon(world, length)
        for key in (
            "legal_word_count",
            "goal_word_count",
            "goal_hit_word_count",
            "P_UH_goal",
            "P_UH_hit",
            "P_UE_goal",
            "P_UE_hit",
            "P_US_goal",
            "P_US_hit",
        ):
            if key in recorded:
                rec = recorded[key]
                got = dp[key]
                exp = f"__frac__{got}" if isinstance(got, Fraction) else got
                ok = (frac(rec) == got) if isinstance(got, Fraction) else (rec == got)
                check(ok, f"{label}.{key}: recorded={rec} recomputed={got}")

    for g in ("path", "cycle"):
        bg = R["baseline_growth_calibration"][g]
        for L in (5, 6):
            verify_summary(f"{g}_growth_L{L}", growth[g], L, bg[f"L{L}"]["summary"])
        bf = R["baseline_full_actions_fixed_horizon"][g]
        for L in (5, 6):
            verify_summary(f"{g}_full_L{L}", full[g], L, bf[f"L{L}"]["summary"])
        lb = R["local_site_budget_model"][g]
        for L in (5, 6):
            verify_summary(
                f"{g}_LB1_full_L{L}", LocalBudgetWorld(full[g], (1,) * 6), L, lb[f"full_L{L}"]["summary"]
            )
            # LB1 growth (same as growth budget 1)
            verify_summary(
                f"{g}_LB1_growth_L{L}", LocalBudgetWorld(growth[g], (1,) * 6), L, lb[f"growth_L{L}"]["summary"]
            )
        # global budget wrappers
        gb = R["global_additive_budget_model"][g]
        verify_summary(
            f"{g}_GB_growth_L6", GlobalBudgetWorld(growth[g], 6), 6, gb["growth_L6_budget6"]["summary"]
        )
        verify_summary(
            f"{g}_GB_full_L5", GlobalBudgetWorld(full[g], 5), 5, gb["full_L5_budget5"]["summary"]
        )
        verify_summary(
            f"{g}_GB_full_L6", GlobalBudgetWorld(full[g], 6), 6, gb["full_L6_budget6_summary"]["summary"]
        )
        # priority growth L5/L6
        pg = PrioritySerialWorld(base[g], [a for a in base[g].actions() if not a.startswith("disrupt_")])
        for L in (5, 6):
            verify_summary(
                f"{g}_priority_growth_L{L}", pg, L, R["priority_serial_model"][g][f"growth_L{L}"]["summary"]
            )
        # priority full trap: goal word count must be 0 and legal words 1
        pf = PrioritySerialWorld(base[g], list(base[g].actions()))
        dpf5 = dp_fixed_horizon(pf, 5)
        check(dpf5["legal_word_count"] == 1 and dpf5["goal_word_count"] == 0,
              f"{g}_priority_full_L5 unique non-goal word")

    # --- independent literal closure check of class counts on feasible worlds ---
    for g in ("path", "cycle"):
        for L in (5, 6):
            lit = literal_trace_classes(growth[g], L)
            rec = R["baseline_growth_calibration"][g][f"L{L}"]["traces"]["operational"]
            check(lit["class_count"] == rec["trace_class_count"],
                  f"{g}_growth_L{L} literal class count {lit['class_count']} == recorded {rec['trace_class_count']}")
            check(lit["goal_class_count"] == rec["goal_trace_class_count"],
                  f"{g}_growth_L{L} literal goal class count")
            check(lit["endpoint_count"] == rec["endpoint_count"],
                  f"{g}_growth_L{L} endpoint count")
            lit_lb = literal_trace_classes(LocalBudgetWorld(full[g], (1,) * 6), L)
            rec_lb = R["local_site_budget_model"][g][f"full_L{L}"]["traces"]["operational"]
            check(lit_lb["class_count"] == rec_lb["trace_class_count"],
                  f"{g}_LB1_full_L{L} literal class count {lit_lb['class_count']} == {rec_lb['trace_class_count']}")
            check(lit_lb["goal_class_count"] == rec_lb["goal_trace_class_count"],
                  f"{g}_LB1_full_L{L} literal goal class count")

    # --- refinement and static-independence checks ---
    ref = R["cross_checks"]["refinement_footprint_refines_operational"]
    check(all(v["footprint_refines_operational"] for v in ref.values()),
          "footprint partition refines operational partition in all recorded scenarios")
    check(all(v == 0 for v in R["cross_checks"]["static_independence_failures"].values()),
          "zero static-footprint independence failures")
    for key, v in R["cross_checks"]["static_independence_verified_operational"].items():
        check(v > 0, f"{key}: positive static-independent pairs verified operational")
    c_cycle6 = R["baseline_growth_calibration"]["cycle"]["L6"]["traces"]
    check(
        c_cycle6["operational"]["trace_class_count"] == 56
        and c_cycle6["footprint"]["trace_class_count"] == 184
        and c_cycle6["operational"]["P_UC_goal"] == "19/56"
        and c_cycle6["footprint"]["P_UC_goal"] == "63/184",
        "cycle6 L6 operational 56 vs footprint 184 exact",
    )

    # --- selection sandwich exactness ---
    for label, row in R["selection_accounting"].items():
        if row.get("goal_reachable"):
            p = frac(row["P_UE_goal"])
            b = Fraction(row["min_goal_branch_product"])
            neff = frac(row["N_eff_exact"])
            check(neff == p * b, f"{label}: N_eff == p*b_min exact")
            check(1 <= neff <= row["goal_word_count"], f"{label}: 1 <= N_eff <= N_G")
            check(bool(row["sandwich_holds_exact"]), f"{label}: sandwich flag true")
        else:
            check(frac(row["P_UE_goal"]) == 0, f"{label}: unreachable goal has p=0")

    # --- global budget invariance checks ---
    ind = R["cross_checks"]["individual_checks"]
    for g in ("path", "cycle"):
        check(ind[f"{g}_global_additive_budget_growth_L6"]["partition_equals_unconstrained"],
              f"{g} additive global budget preserves growth L6 operational partition")
        check(ind[f"{g}_global_additive_budget_full_L5"]["partition_equals_unconstrained"],
              f"{g} additive global budget preserves full L5 operational partition")
        check(ind[f"{g}_global_additive_budget_full_L5"]["P_UC_equals_unconstrained"],
              f"{g} additive global budget preserves full L5 P_UC")

    # --- negative-case exact witnesses ---
    ab = R["abstract_negative_cases"]
    check(ab["SB0_enabling_vacuity"]["ab_legal"] is True and ab["SB0_enabling_vacuity"]["ba_legal"] is False,
          "SB0 ab legal / ba illegal")
    check(ab["SB0_enabling_vacuity"]["co_enabled_states_for_ab"] == [],
          "SB0 events never co-enabled (naive global relation vacuous)")
    check(ab["SB0_enabling_vacuity"]["operational_trace_class_count_length2"] == 1,
          "SB0 operational class count 1")
    ts = ab["two_site_bit_resource_dynamics"]
    check(ts["no_resource"]["operational_trace_class_count"] == 1
          and ts["additive"]["operational_trace_class_count"] == 1
          and ts["nonadditive"]["operational_trace_class_count"] == 2,
          "two-site: additive preserves class (1), non-additive splits (2)")
    for g in ("path", "cycle"):
        z = R["local_site_budget_model"][g]["zero_site_uniform_total_budget"]
        check(z["all_total_budgets_equal"] is True, f"{g}: zero-site budgets all total 5")
        check(len(z["fatal_sites"]) >= 1 and len(z["viable_sites"]) >= 1,
              f"{g}: equal total budget has both fatal and viable zero sites")
        cmp = R["local_site_budget_model"][g]["full_L6"]["comparison_to_unconstrained"]
        check(cmp["goal_probability_increased_under_LB1"] is True,
              f"{g}: LB1 increases both P_UE and P_UH goal probability at L6")
        pt = ind[f"{g}_priority_serial_trap"]
        check(pt["full_actions_goal_legal_words_L6"] == 0 and pt["full_actions_legal_words_L6"] == 1,
              f"{g}: priority serial full-action unique non-goal word")
        check(pt["growth_L6_class_sizes_all_singleton"] is True,
              f"{g}: priority growth L6 operational classes all singleton")
    # hit-mixed warning
    hm = R["cross_checks"]["hit_mixed_ever_hit_class_counts"]
    check(hm["path_full_L6"] > 0 and hm["cycle_full_L6"] > 0,
          "full-action L6 has classes with mixed ever-hit status")
    check(hm["path_LB1_full_L6"] == 0 and hm["cycle_LB1_full_L6"] == 0,
          "LB1 full-action L6 has no mixed ever-hit classes")

    # --- local-budget terminal history checks and benchmark crosswalk ---
    for g in ("path", "cycle"):
        t = R["local_site_budget_model"][g]["full_terminal_histories"]
        check(t["all_terminal_histories_length6"] is True
              and t["terminal_count_equals_L6_legal_words"] is True,
              f"{g}: LB1 full-action terminal histories all length 6 and equal L6 legal words")
        check(t["goal_terminal_count"] == R["local_site_budget_model"][g]["full_L6"]["summary"]["goal_word_count"],
              f"{g}: LB1 full-action terminal goal count equals L6 goal words")
    check(R["shared_benchmark_crosswalk"]["SB0_enabling_vacuity"]["all_reference_fields_matched"] is True,
          "SB0 crosswalk matched")
    check(R["shared_benchmark_crosswalk"]["SB1_stage1_path6_cycle6"]["all_reference_fields_matched"] is True,
          "SB1 path6/cycle6 crosswalk matched")

    # --- baseline reported exact values ---
    expected = {
        ("path", "L5"): ("80", "10", "32", "1/8"),
        ("path", "L6"): ("160", "35", "32", "7/32"),
        ("cycle", "L5"): ("256", "26", "80", "9/80"),
        ("cycle", "L6"): ("624", "212", "56", "19/56"),
    }
    for (g, L), (w, gl, c, puc) in expected.items():
        tr = R["baseline_growth_calibration"][g][L]["traces"]["operational"]
        check(
            str(tr["legal_word_count"]) == w
            and str(tr["goal_word_count"]) == gl
            and str(tr["trace_class_count"]) == c
            and tr["P_UC_goal"] == puc,
            f"{g} growth {L} head-line numbers {w}/{gl}/{c}/{puc}",
        )

    summary = {
        "checks_passed": len(checks),
        "errors": errors,
        "ok": not errors,
    }
    print(json.dumps(summary, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
