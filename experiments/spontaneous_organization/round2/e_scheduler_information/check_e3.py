#!/usr/bin/env python3
"""Independent exact checks for E3 results (not an audit loop).

Recomputes fixed-horizon laws by state-distribution dynamic programming (not
word enumeration), recomputes causal-class counts by literal closure (not
union-find) on the feasible calibration worlds, and verifies exact rational
identities, refinement claims and counterexample witnesses recorded in
``data/e3_results.json``.  It also independently verifies the distinction
between the bare unrestricted horizon-reaching mass, the feasible-slice
unrestricted mass Z_L (reaches horizon L within budget at every prefix), and
the budgeted sequential completion mass Q_L (C10-C14).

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
    AFFORDABLE_BRANCH_BUDGET,
    AFFORDABLE_BRANCH_COSTS,
    AFFORDABLE_BRANCH_HORIZON,
    EARLY_TERMINATION_BUDGET,
    EARLY_TERMINATION_BUDGET_COSTS,
    EARLY_TERMINATION_HORIZON,
    FOUR_EVENT_BUDGET,
    FOUR_EVENT_BUDGET_COSTS,
    FOUR_EVENT_HORIZON,
    RESTRICTED_PATH6_ACTIONS,
    RESTRICTED_PATH6_BUDGET,
    RESTRICTED_PATH6_HORIZON,
    SITE_BRANCHING_BUDGET,
    SITE_BRANCHING_BUDGET_COSTS,
    SITE_BRANCHING_HORIZON,
    GlobalBudgetWorld,
    LocalBudgetWorld,
    LocalWorld,
    PrioritySerialWorld,
    TwoSiteBitWorld,
    make_affordable_branch_world,
    make_early_termination_budget_world,
    make_enabling_vacuity_world,
    make_four_event_budget_world,
    make_generational_world,
    make_restricted_path6_world,
    make_site_branching_budget_world,
)


def restrict_world(base: LocalWorld, actions: Sequence[str]) -> LocalWorld:
    return LocalWorld(base.n, base.initial, {a: base.events[a] for a in actions}, base.goal_fn)


def dp_fixed_horizon(world: Any, length: int) -> Dict[str, Any]:
    """Exact state-distribution DP for fixed-horizon UE/US/UH laws.

    Mass that terminates before the horizon (no enabled event at some prefix
    of length < L) is dropped from the length-L completion distribution; the
    surviving mass is the budgeted sequential completion mass ``Q_UE`` or
    ``Q_US`` (probability budgeted selection takes all L steps without early
    termination), which is distinct from the feasible-slice unrestricted mass
    ``Z_UE``/``Z_US``.  The raw
    sequential subprobability masses (``q_UE``/``q_US`` over goal/hit words)
    are returned in ``*_raw`` fields; ``P_UE_*``/``P_US_*`` fields are the
    normalized sequential fixed-horizon laws ``q/Q`` (independent of word
    enumeration).  These are *sequential* objects; the raw unrestricted weights
    ``P^raw`` and the normalized conditional unrestricted law
    ``P^cond = P^raw/Z`` are recomputed by literal enumeration of the
    unrestricted base world in the counterexample checks.
    """
    start = world.initial
    g0 = bool(world.goal(start))
    # counts of legal words per (state, ever-hit)
    counts: Dict[Tuple[Any, bool], int] = {(start, g0): 1}
    dist_ue: Dict[Tuple[Any, bool], Fraction] = {(start, g0): Fraction(1)}
    dist_us: Dict[Tuple[Any, bool], Fraction] = {(start, g0): Fraction(1)}
    terminated_ue = Fraction(0)
    terminated_us = Fraction(0)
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
                terminated_ue += mass
                continue
            share = mass / len(en)
            for a in en:
                nxt = world.apply(state, a)
                assert nxt is not None
                nue[(nxt, hit or bool(world.goal(nxt)))] += share
        for (state, hit), mass in dist_us.items():
            en = world.enabled(state)
            if not en:
                terminated_us += mass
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
    q_ue = sum(dist_ue.values(), Fraction(0))
    q_us = sum(dist_us.values(), Fraction(0))
    raw_ue_goal = sum(
        (m for (st, _h), m in dist_ue.items() if world.goal(st)), Fraction(0)
    )
    raw_ue_hit = sum((m for (_st, h), m in dist_ue.items() if h), Fraction(0))
    raw_us_goal = sum(
        (m for (st, _h), m in dist_us.items() if world.goal(st)), Fraction(0)
    )
    raw_us_hit = sum((m for (_st, h), m in dist_us.items() if h), Fraction(0))
    return {
        "length": length,
        "legal_word_count": total_words,
        "goal_word_count": goal_words,
        "goal_hit_word_count": hit_words,
        "P_UH_goal": (
            Fraction(goal_words, total_words) if total_words else Fraction(0)
        ),
        "P_UH_hit": (
            Fraction(hit_words, total_words) if total_words else Fraction(0)
        ),
        "completion_mass_Q_UE": q_ue,
        "completion_mass_Q_US": q_us,
        "terminated_mass_UE": terminated_ue,
        "terminated_mass_US": terminated_us,
        "P_UE_goal_raw": raw_ue_goal,
        "P_UE_hit_raw": raw_ue_hit,
        "P_US_goal_raw": raw_us_goal,
        "P_US_hit_raw": raw_us_hit,
        "P_UE_goal": raw_ue_goal / q_ue if q_ue else Fraction(0),
        "P_UE_hit": raw_ue_hit / q_ue if q_ue else Fraction(0),
        "P_US_goal": raw_us_goal / q_us if q_us else Fraction(0),
        "P_US_hit": raw_us_hit / q_us if q_us else Fraction(0),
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


def literal_trace_class_members(
    world: Any, length: int
) -> List[List[Tuple[str, ...]]]:
    """Independent literal swap-closure returning member words per class."""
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
    out: List[List[Tuple[str, ...]]] = []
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
        out.append([words[j] for j in sorted(comp)])
    return out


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

    def check_hv_witness(
        label: str,
        base_h_ue: Fraction,
        base_h_us: Fraction,
        z_ue: Fraction,
        z_us: Fraction,
        q_ue: Fraction,
        q_us: Fraction,
    ) -> None:
        """Verify recorded horizon/Z/Q distinction against recomputation."""
        rec = R["horizon_vs_feasible_mass_distinction"]["witnesses"][label]
        check(
            frac(rec["unrestricted_horizon_mass_UE"]) == base_h_ue
            and frac(rec["unrestricted_horizon_mass_US"]) == base_h_us
            and frac(rec["feasible_slice_mass_Z_UE"]) == z_ue
            and frac(rec["feasible_slice_mass_Z_US"]) == z_us
            and frac(rec["budgeted_completion_mass_Q_UE"]) == q_ue
            and frac(rec["budgeted_completion_mass_Q_US"]) == q_us
            and rec["horizon_mass_differs_from_Z_UE"] == (base_h_ue != z_ue)
            and rec["horizon_mass_differs_from_Z_US"] == (base_h_us != z_us)
            and rec["Q_differs_from_Z_UE"] == (q_ue != z_ue)
            and rec["Q_differs_from_Z_US"] == (q_us != z_us),
            f"{label}: recorded horizon/Z/Q mass distinction matches recomputation",
        )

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
            "P_UE_goal_raw",
            "P_US_goal_raw",
            "P_UE_hit_raw",
            "P_US_hit_raw",
            "completion_mass_Q_UE",
            "completion_mass_Q_US",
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
    expected_intervals = {
        "path_growth_L6": (Fraction(1, 64), Fraction(35, 64)),
        "cycle_growth_L6": (Fraction(1, 512), Fraction(53, 128)),
        "path_full_L6": (Fraction(1, 250880), Fraction(45, 50176)),
        "cycle_full_L6": (Fraction(1, 490000), Fraction(353, 245000)),
        "path_LB1_full_L6": (Fraction(1, 20160), Fraction(31, 6720)),
        "cycle_LB1_full_L6": (Fraction(1, 20160), Fraction(13, 720)),
        "path_priority_growth_L6": (Fraction(1, 32), Fraction(7, 32)),
        "cycle_priority_growth_L6": (Fraction(1, 32), Fraction(7, 16)),
    }
    for label, row in R["selection_accounting"].items():
        check(
            row["selection_law"] == "normalized_fixed_horizon_q_norm_UE",
            f"{label}: selection law is normalized sequential fixed-horizon q^norm_UE",
        )
        if row.get("goal_reachable"):
            p = frac(row["P_UE_goal"])
            b = Fraction(row["min_goal_branch_product"])
            raw_b = Fraction(row["raw_min_prefix_branch_product"])
            q = frac(row["completion_mass_Q_UE"])
            neff = frac(row["N_eff_exact"])
            raw_times_p = frac(row["raw_prefix_product_times_p"])
            n_g = int(row["goal_word_count"])
            lo = Fraction(1, 1) / b
            hi = Fraction(n_g, 1) / b
            expected_ok = True
            if label in expected_intervals:
                expected_ok = (lo, hi) == expected_intervals[label]
            check(b == q * raw_b, f"{label}: normalized b_min == Q_UE * raw B_min")
            check(frac(row["b_min"]) == b and frac(row["max_goal_word_probability_P_UE"]) == Fraction(1, 1) / b,
                  f"{label}: b_min and max normalized goal probability reciprocals")
            check(neff == p * b, f"{label}: N_eff == p*b_min exact")
            check(
                lo <= p <= hi and 1 <= neff <= n_g and expected_ok,
                f"{label}: 1/b_min <= P_UE <= N_G/b_min and 1 <= N_eff <= N_G",
            )
            check(raw_times_p == p * raw_b
                  and bool(row["raw_prefix_product_upper_bound_holds_exact"])
                  == (raw_times_p <= n_g),
                  f"{label}: raw prefix product diagnostic exact")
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

    # --- Counterexample 1/6 vs 1/5: additive budget does NOT restrict P_UE/P_US ---
    ce = R["additive_budget_law_restriction_counterexample"]
    check(ce["name"] == "Counterexample 1/6 vs 1/5",
          "counterexample name matches Counterexample 1/6 vs 1/5")
    check(ce["event_costs"] == {"a": 1, "b": 1, "c": 2, "d": 2},
          "counterexample 1/6 vs 1/5 event costs are 1,1,2,2")
    check(ce["budget"] == 3 and ce["horizon"] == 2,
          "counterexample 1/6 vs 1/5 has budget 3 and horizon 2")
    ce_base = make_four_event_budget_world()
    ce_budgeted = GlobalBudgetWorld(
        ce_base, FOUR_EVENT_BUDGET, FOUR_EVENT_BUDGET_COSTS
    )
    ce_dp = dp_fixed_horizon(ce_budgeted, FOUR_EVENT_HORIZON)
    check(ce_dp["legal_word_count"] == 10,
          "counterexample 1/6 vs 1/5 budgeted legal words 10")
    check(ce_dp["goal_word_count"] == 2,
          "counterexample 1/6 vs 1/5 budgeted target words 2")
    check(ce_dp["P_UE_goal"] == Fraction(1, 6),
          "counterexample 1/6 vs 1/5 budgeted P_UE = 1/6")
    check(ce_dp["P_US_goal"] == Fraction(1, 6),
          "counterexample 1/6 vs 1/5 budgeted P_US = 1/6")
    check(ce_dp["P_UH_goal"] == Fraction(1, 5),
          "counterexample 1/6 vs 1/5 budgeted P_UH = 1/5")

    # Independent literal enumeration of the unrestricted feasible slice.
    ce_words = literal_word_list(ce_base, FOUR_EVENT_HORIZON)

    def ce_word_cost(word: Tuple[str, ...]) -> int:
        return sum(FOUR_EVENT_BUDGET_COSTS[a] for a in word)

    def ce_endpoint(word: Tuple[str, ...]) -> Any:
        st = ce_base.initial
        for a in word:
            st = ce_base.apply(st, a)
            assert st is not None
        return st

    def ce_word_prob(word: Tuple[str, ...], site_uniform: bool) -> Fraction:
        st = ce_base.initial
        p = Fraction(1)
        for a in word:
            en = ce_base.enabled(st)
            if site_uniform:
                by_site: Dict[int, List[str]] = defaultdict(list)
                for e in en:
                    by_site[ce_base.site(e)].append(e)
                site = ce_base.site(a)
                p *= Fraction(1, len(by_site) * len(by_site[site]))
            else:
                p *= Fraction(1, len(en))
            st = ce_base.apply(st, a)
            assert st is not None
        return p

    ce_feasible = [w for w in ce_words if ce_word_cost(w) <= FOUR_EVENT_BUDGET]
    ce_target_feasible = [w for w in ce_feasible if ce_base.goal(ce_endpoint(w))]
    ce_feasible_pue_mass = sum(
        (ce_word_prob(w, False) for w in ce_feasible), Fraction(0)
    )
    ce_feasible_pus_mass = sum(
        (ce_word_prob(w, True) for w in ce_feasible), Fraction(0)
    )
    ce_cond_pue = (
        sum((ce_word_prob(w, False) for w in ce_target_feasible), Fraction(0))
        / ce_feasible_pue_mass
    )
    ce_cond_pus = (
        sum((ce_word_prob(w, True) for w in ce_target_feasible), Fraction(0))
        / ce_feasible_pus_mass
    )
    ce_cond_puh = Fraction(len(ce_target_feasible), len(ce_feasible))
    check(len(ce_words) == 12 and len(ce_feasible) == 10,
          "counterexample 1/6 vs 1/5 12 unrestricted / 10 feasible words")
    check(len(ce_target_feasible) == 2,
          "counterexample 1/6 vs 1/5 2 feasible target words")
    check(ce_feasible_pue_mass == Fraction(5, 6),
          "counterexample 1/6 vs 1/5 feasible UE mass 5/6")
    check(ce_cond_pue == Fraction(1, 5),
          "counterexample 1/6 vs 1/5 conditioned unrestricted P_UE = 1/5")
    check(ce_cond_pus == Fraction(1, 5),
          "counterexample 1/6 vs 1/5 conditioned unrestricted P_US = 1/5")
    check(ce_cond_puh == Fraction(1, 5),
          "counterexample 1/6 vs 1/5 conditioned unrestricted P_UH = 1/5")
    check(ce_cond_pue != ce_dp["P_UE_goal"],
          "counterexample 1/6 vs 1/5 budgeted P_UE differs from conditioned")
    check(ce_cond_pus != ce_dp["P_US_goal"],
          "counterexample 1/6 vs 1/5 budgeted P_US differs from conditioned")
    ce_base_horizon_ue = sum(
        (ce_word_prob(w, False) for w in ce_words), Fraction(0)
    )
    ce_base_horizon_us = sum(
        (ce_word_prob(w, True) for w in ce_words), Fraction(0)
    )
    check(ce_base_horizon_ue == Fraction(1)
          and ce_base_horizon_us == Fraction(1),
          "C10 unrestricted base reaches horizon L=2 on every branch: raw horizon mass 1")
    check(ce_base_horizon_ue != ce_feasible_pue_mass
          and ce_dp["completion_mass_Q_UE"] == Fraction(1)
          and ce_dp["completion_mass_Q_US"] == Fraction(1)
          and ce_dp["completion_mass_Q_UE"] != ce_feasible_pue_mass
          and ce_dp["completion_mass_Q_US"] != ce_feasible_pus_mass,
          "C10 horizon mass 1 (reaches L on every branch) differs from "
          "feasible-slice Z=5/6; budgeted Q=1 differs from Z")
    check_hv_witness(
        "C10",
        ce_base_horizon_ue,
        ce_base_horizon_us,
        ce_feasible_pue_mass,
        ce_feasible_pus_mass,
        ce_dp["completion_mass_Q_UE"],
        ce_dp["completion_mass_Q_US"],
    )

    # Literal trace-class feasibility split (cost is class invariant).
    ce_base_classes = literal_trace_class_members(ce_base, FOUR_EVENT_HORIZON)
    ce_class_costs_invariant = True
    ce_feasible_classes = 0
    ce_goal_feasible_classes = 0
    for members in ce_base_classes:
        if len({ce_word_cost(w) for w in members}) != 1:
            ce_class_costs_invariant = False
        if ce_word_cost(members[0]) <= FOUR_EVENT_BUDGET:
            ce_feasible_classes += 1
            if ce_base.goal(ce_endpoint(members[0])):
                ce_goal_feasible_classes += 1
    ce_budget_classes = literal_trace_class_members(
        ce_budgeted, FOUR_EVENT_HORIZON
    )
    check(len(ce_base_classes) == 6 and ce_class_costs_invariant,
          "counterexample 1/6 vs 1/5 base has 6 classes with invariant cost")
    check(ce_feasible_classes == 5 and ce_goal_feasible_classes == 1,
          "counterexample 1/6 vs 1/5 feasible slice has 5 classes, 1 target class")
    check(len(ce_budget_classes) == 5,
          "counterexample 1/6 vs 1/5 budgeted literal class count 5")
    ce_cond_puc = Fraction(ce_goal_feasible_classes, ce_feasible_classes)
    check(ce_cond_puc == Fraction(1, 5),
          "counterexample 1/6 vs 1/5 conditioned unrestricted P_UC = 1/5")
    check(ce_cond_puh == ce_cond_puc and ce_cond_puh == ce_dp["P_UH_goal"],
          "counterexample 1/6 vs 1/5 P_UH/P_UC restrictions coincide at 1/5")

    # Recorded fields agree with independent recomputation.
    ce_b = ce["budgeted_sequential"]
    ce_f = ce["feasible_slice"]
    ce_cmp = ce["comparison"]
    check(frac(ce_b["target_probability_P_UE"]) == ce_dp["P_UE_goal"] == Fraction(1, 6),
          "counterexample 1/6 vs 1/5 recorded budgeted P_UE = 1/6")
    check(frac(ce_b["target_probability_P_US"]) == ce_dp["P_US_goal"] == Fraction(1, 6),
          "counterexample 1/6 vs 1/5 recorded budgeted P_US = 1/6")
    check(frac(ce_b["target_probability_P_UH"]) == Fraction(1, 5),
          "counterexample 1/6 vs 1/5 recorded budgeted P_UH = 1/5")
    check(frac(ce_b["target_probability_P_UC"]) == ce_cond_puc == Fraction(1, 5),
          "counterexample 1/6 vs 1/5 recorded budgeted P_UC = 1/5")
    check(frac(ce_f["conditioned_target_probability_P_UE"]) == ce_cond_pue == Fraction(1, 5),
          "counterexample 1/6 vs 1/5 recorded conditioned P_UE = 1/5")
    check(frac(ce_f["conditioned_target_probability_P_US"]) == ce_cond_pus == Fraction(1, 5),
          "counterexample 1/6 vs 1/5 recorded conditioned P_US = 1/5")
    check(frac(ce_f["conditioned_target_probability_P_UH"]) == ce_cond_puh == Fraction(1, 5),
          "counterexample 1/6 vs 1/5 recorded conditioned P_UH = 1/5")
    check(frac(ce_f["conditioned_target_probability_P_UC"]) == ce_cond_puc == Fraction(1, 5),
          "counterexample 1/6 vs 1/5 recorded conditioned P_UC = 1/5")
    check(ce_cmp["budgeted_P_UE_equals_conditioned_unrestricted_P_UE"] is False,
          "counterexample 1/6 vs 1/5 flags P_UE restriction false")
    check(ce_cmp["budgeted_P_US_equals_conditioned_unrestricted_P_US"] is False,
          "counterexample 1/6 vs 1/5 flags P_US restriction false")
    check(ce_cmp["budgeted_P_UH_equals_conditioned_unrestricted_P_UH"] is True,
          "counterexample 1/6 vs 1/5 flags P_UH restriction true")
    check(ce_cmp["budgeted_P_UC_equals_conditioned_unrestricted_P_UC"] is True,
          "counterexample 1/6 vs 1/5 flags P_UC restriction true")
    check(ce_cmp["budgeted_P_UE_minus_conditioned_unrestricted_P_UE"] == "-1/30",
          "counterexample 1/6 vs 1/5 difference equals -1/30")
    wm = ce["word_weight_mechanism"]
    check(wm["cheap_first_budgeted_weight"] == ["1/12"]
          and wm["expensive_first_budgeted_weight"] == ["1/8"],
          "counterexample 1/6 vs 1/5 per-word budgeted weights 1/12 vs 1/8")
    check(wm["conditioned_unrestricted_weight_values"] == ["1/10"],
          "counterexample 1/6 vs 1/5 conditioned per-word weight 1/10")
    check(wm["budgeted_word_weights_P_UE"].get("ab") == "1/12"
          and wm["budgeted_word_weights_P_UE"].get("ca") == "1/8"
          and wm["conditioned_unrestricted_word_weights_P_UE"].get("ca") == "1/10",
          "counterexample 1/6 vs 1/5 word weight examples "
          "ab=1/12 ca=1/8 vs conditioned ca=1/10")
    check(ce["unrestricted"]["target_probability_P_UE"] == "1/6"
          and ce["unrestricted"]["target_probability_P_UH"] == "1/6",
          "counterexample 1/6 vs 1/5 unrestricted target appears 1/6")
    ce_rd = ce["ratio_diagnostics"]
    check(ce_rd["rho_UE_by_word"].get("ab") == "1"
          and ce_rd["rho_UE_by_word"].get("ca") == "3/2"
          and ce_rd["rho_US_by_word"].get("ab") == "1"
          and ce_rd["rho_US_by_word"].get("ca") == "3/2",
          "counterexample 1/6 vs 1/5 rho_UE/rho_US 1 on cheap-first, 3/2 on expensive-first")
    check(ce_rd["rho_UE_values"] == ["1", "3/2"]
          and ce_rd["rho_US_values"] == ["1", "3/2"]
          and ce_rd["Q_UE"] == "1" and ce_rd["Q_US"] == "1"
          and ce_rd["Z_UE"] == "5/6" and ce_rd["Z_US"] == "5/6",
          "counterexample 1/6 vs 1/5 nonconstant rho, Q=1, Z=5/6")

    # --- Counterexample 1/2 vs 1/2: affordable-set change is not sufficient ---
    ce2 = R["affordable_set_change_law_equality_counterexample"]
    check(ce2["name"] == "Counterexample 1/2 vs 1/2",
          "counterexample 1/2 vs 1/2 name matches")
    check(ce2["event_costs"] == {"a": 1, "b": 1, "c": 1, "d": 2},
          "counterexample 1/2 vs 1/2 event costs are 1,1,1,2")
    check(ce2["budget"] == 2 and ce2["horizon"] == 2,
          "counterexample 1/2 vs 1/2 has budget 2 and horizon 2")
    ce2_base = make_affordable_branch_world()
    ce2_budgeted = GlobalBudgetWorld(
        ce2_base, AFFORDABLE_BRANCH_BUDGET, AFFORDABLE_BRANCH_COSTS
    )
    ce2_base_dp = dp_fixed_horizon(ce2_base, AFFORDABLE_BRANCH_HORIZON)
    ce2_budget_dp = dp_fixed_horizon(ce2_budgeted, AFFORDABLE_BRANCH_HORIZON)
    check(ce2_base_dp["legal_word_count"] == 4
          and ce2_base_dp["goal_word_count"] == 2,
          "counterexample 1/2 vs 1/2 unrestricted 4 words / 2 target words")
    check(ce2_budget_dp["legal_word_count"] == 2
          and ce2_budget_dp["goal_word_count"] == 2,
          "counterexample 1/2 vs 1/2 budgeted 2 words / 2 target words")
    check(ce2_base_dp["P_UE_goal"] == Fraction(1, 2),
          "counterexample 1/2 vs 1/2 unrestricted goal probability 1/2")
    check(ce2_budget_dp["P_UE_goal"] == Fraction(1)
          and ce2_budget_dp["P_US_goal"] == Fraction(1),
          "counterexample 1/2 vs 1/2 budgeted goal probability 1")

    def ce2_word_prob(world: Any, word: Tuple[str, ...], site_uniform: bool) -> Fraction:
        st = world.initial
        p = Fraction(1)
        for a in word:
            en = world.enabled(st)
            if site_uniform:
                by_site: Dict[int, List[str]] = defaultdict(list)
                for e in en:
                    by_site[world.site(e)].append(e)
                site = world.site(a)
                p *= Fraction(1, len(by_site) * len(by_site[site]))
            else:
                p *= Fraction(1, len(en))
            st = world.apply(st, a)
            assert st is not None
        return p

    ce2_base_words = literal_word_list(ce2_base, AFFORDABLE_BRANCH_HORIZON)
    ce2_base_word_set = {"".join(w) for w in ce2_base_words}
    check(ce2_base_word_set == {"ac", "ad", "bc", "bd"},
          "counterexample 1/2 vs 1/2 unrestricted literal words ac,ad,bc,bd")
    ce2_base_word_weights = {
        "".join(w): ce2_word_prob(ce2_base, w, False) for w in ce2_base_words
    }
    check(all(v == Fraction(1, 4) for v in ce2_base_word_weights.values()),
          "counterexample 1/2 vs 1/2 unrestricted per-word P_UE all 1/4")
    ce2_budget_words = literal_word_list(ce2_budgeted, AFFORDABLE_BRANCH_HORIZON)
    ce2_budget_word_set = {"".join(w) for w in ce2_budget_words}
    check(ce2_budget_word_set == {"ac", "bc"},
          "counterexample 1/2 vs 1/2 budgeted literal words ac,bc")
    ce2_budget_word_weights = {
        "".join(w): ce2_word_prob(ce2_budgeted, w, False)
        for w in ce2_budget_words
    }
    ce2_budget_word_weights_us = {
        "".join(w): ce2_word_prob(ce2_budgeted, w, True)
        for w in ce2_budget_words
    }
    check(ce2_budget_word_weights == {"ac": Fraction(1, 2), "bc": Fraction(1, 2)},
          "counterexample 1/2 vs 1/2 budgeted per-word P_UE ac=bc=1/2")
    check(ce2_budget_word_weights_us == {"ac": Fraction(1, 2), "bc": Fraction(1, 2)},
          "counterexample 1/2 vs 1/2 budgeted per-word P_US ac=bc=1/2")
    ce2_cost = lambda w: sum(AFFORDABLE_BRANCH_COSTS[a] for a in w)
    ce2_feasible_words = [
        w for w in ce2_base_words if ce2_cost(w) <= AFFORDABLE_BRANCH_BUDGET
    ]
    ce2_feasible_set = {"".join(w) for w in ce2_feasible_words}
    check(ce2_feasible_set == {"ac", "bc"},
          "counterexample 1/2 vs 1/2 feasible slice ac,bc")
    ce2_mass = sum(
        (ce2_word_prob(ce2_base, w, False) for w in ce2_feasible_words), Fraction(0)
    )
    ce2_cond_weights = {
        "".join(w): ce2_word_prob(ce2_base, w, False) / ce2_mass
        for w in ce2_feasible_words
    }
    check(ce2_mass == Fraction(1, 2),
          "counterexample 1/2 vs 1/2 feasible unrestricted mass 1/2")
    check(ce2_cond_weights == {"ac": Fraction(1, 2), "bc": Fraction(1, 2)},
          "counterexample 1/2 vs 1/2 conditioned per-word P_UE ac=bc=1/2")
    ce2_base_horizon_ue = sum(ce2_base_word_weights.values(), Fraction(0))
    ce2_base_horizon_us = sum(
        (ce2_word_prob(ce2_base, w, True) for w in ce2_base_words), Fraction(0)
    )
    ce2_z_us = sum(
        (ce2_word_prob(ce2_base, w, True) for w in ce2_feasible_words),
        Fraction(0),
    )
    check(ce2_base_horizon_ue == Fraction(1)
          and ce2_base_horizon_us == Fraction(1),
          "C11 unrestricted base reaches horizon L=2 on every branch: raw horizon mass 1")
    check(ce2_base_horizon_ue != ce2_mass
          and ce2_budget_dp["completion_mass_Q_UE"] == Fraction(1)
          and ce2_budget_dp["completion_mass_Q_US"] == Fraction(1)
          and ce2_budget_dp["completion_mass_Q_UE"] != ce2_mass
          and ce2_budget_dp["completion_mass_Q_US"] != ce2_z_us,
          "C11 horizon mass 1 differs from feasible-slice Z=1/2; "
          "budgeted Q=1 differs from Z")
    check_hv_witness(
        "C11",
        ce2_base_horizon_ue,
        ce2_base_horizon_us,
        ce2_mass,
        ce2_z_us,
        ce2_budget_dp["completion_mass_Q_UE"],
        ce2_budget_dp["completion_mass_Q_US"],
    )
    ce2_branch_states = {
        root: (
            ce2_base.apply(ce2_base.initial, root),
            ce2_budgeted.apply(ce2_budgeted.initial, root),
        )
        for root in ("a", "b")
    }
    for root, (bs, bud) in ce2_branch_states.items():
        check(bs is not None and bud is not None,
              f"counterexample 1/2 vs 1/2 {root} legal")
        check(list(ce2_base.enabled(bs)) == ["c", "d"]
              and list(ce2_budgeted.enabled(bud)) == ["c"],
              f"counterexample 1/2 vs 1/2 branch {root} removes one continuation d")
        check(bud[1] == 1,
              f"counterexample 1/2 vs 1/2 branch {root} remaining budget 1")
    # Recorded fields agree with independent recomputation.
    check(ce2["unrestricted"]["word_weights_P_UE"] == {
        "ac": "1/4", "ad": "1/4", "bc": "1/4", "bd": "1/4"
    }, "counterexample 1/2 vs 1/2 recorded unrestricted weights")
    check(ce2["budgeted_sequential"]["word_weights_P_UE"] == {
        "ac": "1/2", "bc": "1/2"
    }, "counterexample 1/2 vs 1/2 recorded budgeted weights")
    check(ce2["feasible_slice"]["conditioned_word_weights_P_UE"] == {
        "ac": "1/2", "bc": "1/2"
    }, "counterexample 1/2 vs 1/2 recorded conditioned weights")
    ce2_cmp = ce2["comparison"]
    check(ce2_cmp["affordable_set_changed_on_every_branch"] is True,
          "counterexample 1/2 vs 1/2 affordable set changed on every branch")
    check(ce2_cmp["budgeted_P_UE_equals_conditioned_unrestricted_P_UE"] is True,
          "counterexample 1/2 vs 1/2 budgeted equals conditioned P_UE")
    check(ce2_cmp["budgeted_word_weights_equal_conditioned_word_weights"] is True,
          "counterexample 1/2 vs 1/2 recorded word weights equal")
    check(ce2_cmp["TV_budgeted_vs_conditioned_word_law"] == "0",
          "counterexample 1/2 vs 1/2 TV budgeted vs conditioned is 0")
    check(ce2_cmp["feasible_unrestricted_mass_Z_R"] == "1/2",
          "counterexample 1/2 vs 1/2 Z_R recorded 1/2")
    check(ce2_cmp["renormalisation_ratios_rho_word"] == {"ac": "2", "bc": "2"},
          "counterexample 1/2 vs 1/2 rho constant 2")
    ce2_rd = ce2["ratio_diagnostics"]
    check(ce2_rd["rho_UE_by_word"] == {"ac": "2", "bc": "2"}
          and ce2_rd["rho_US_by_word"] == {"ac": "2", "bc": "2"}
          and ce2_rd["rho_UE_constant"] is True
          and ce2_rd["rho_US_constant"] is True,
          "counterexample 1/2 vs 1/2 recorded rho_UE/rho_US constant 2")
    check(ce2_rd["Q_UE"] == "1" and ce2_rd["Q_US"] == "1"
          and ce2_rd["Z_UE"] == "1/2" and ce2_rd["Z_US"] == "1/2"
          and ce2_rd["rho_equals_reciprocal_Z_UE"] is True,
          "counterexample 1/2 vs 1/2 Q=1, Z=1/2, rho=1/Z=2")
    check(ce["comparison"]["budgeted_P_UE_equals_conditioned_unrestricted_P_UE"] is False
          and ce2_cmp["budgeted_P_UE_equals_conditioned_unrestricted_P_UE"] is True,
          "counterexample contrast: 1/6 vs 1/5 differs; 1/2 vs 1/2 agrees "
          "despite affordable-set change")

    # --- Counterexample site branching: P_US within-site selection ---
    def verify_word_prob(
        world: Any, word: Tuple[str, ...], site_uniform: bool
    ) -> Fraction:
        st = world.initial
        p = Fraction(1)
        for a in word:
            en = world.enabled(st)
            if a not in en:
                raise AssertionError(f"word not legal: {word}")
            if site_uniform:
                by_site: Dict[int, List[str]] = defaultdict(list)
                for e in en:
                    by_site[world.site(e)].append(e)
                site = world.site(a)
                p *= Fraction(1, len(by_site) * len(by_site[site]))
            else:
                p *= Fraction(1, len(en))
            st = world.apply(st, a)
            assert st is not None
        return p

    def verify_ratio_terms(
        word: Tuple[str, ...], base_world: Any, budgeted_world: Any
    ) -> Tuple[Fraction, Fraction, Fraction, Fraction]:
        bs = base_world.initial
        rs = budgeted_world.initial
        rho_ue = Fraction(1)
        rho_site = Fraction(1)
        rho_within = Fraction(1)
        for a in word:
            ben = base_world.enabled(bs)
            aen = budgeted_world.enabled(rs)
            b_by: Dict[int, List[str]] = defaultdict(list)
            for e in ben:
                b_by[base_world.site(e)].append(e)
            a_by: Dict[int, List[str]] = defaultdict(list)
            for e in aen:
                a_by[budgeted_world.site(e)].append(e)
            site = base_world.site(a)
            rho_ue *= Fraction(len(ben), len(aen))
            rho_site *= Fraction(len(b_by), len(a_by))
            rho_within *= Fraction(len(b_by[site]), len(a_by[site]))
            bs = base_world.apply(bs, a)
            rs = budgeted_world.apply(rs, a)
            assert bs is not None and rs is not None
        return rho_ue, rho_site, rho_within, rho_site * rho_within

    ce3 = R["site_branching_law_ratio_counterexample"]
    check(ce3["name"].startswith("Counterexample site branching"),
          "counterexample site branching name matches")
    check(ce3["event_costs"] == {"a": 1, "b": 2, "c": 1},
          "counterexample site branching costs are 1,2,1")
    check(ce3["budget"] == 1 and ce3["horizon"] == 1,
          "counterexample site branching budget 1 horizon 1")
    ce3_base = make_site_branching_budget_world()
    ce3_budgeted = GlobalBudgetWorld(
        ce3_base, SITE_BRANCHING_BUDGET, SITE_BRANCHING_BUDGET_COSTS
    )
    ce3_base_words = literal_word_list(ce3_base, SITE_BRANCHING_HORIZON)
    ce3_budget_words = literal_word_list(ce3_budgeted, SITE_BRANCHING_HORIZON)
    check({"".join(w) for w in ce3_base_words} == {"a", "b", "c"},
          "counterexample site branching literal base words a,b,c")
    check({"".join(w) for w in ce3_budget_words} == {"a", "c"},
          "counterexample site branching literal budget words a,c")
    ce3_bpue = {
        "".join(w): verify_word_prob(ce3_base, w, False)
        for w in ce3_base_words
    }
    ce3_bpus = {
        "".join(w): verify_word_prob(ce3_base, w, True)
        for w in ce3_base_words
    }
    ce3_rpue = {
        "".join(w): verify_word_prob(ce3_budgeted, w, False)
        for w in ce3_budget_words
    }
    ce3_rpus = {
        "".join(w): verify_word_prob(ce3_budgeted, w, True)
        for w in ce3_budget_words
    }
    check(ce3_bpue == {
        "a": Fraction(1, 3), "b": Fraction(1, 3), "c": Fraction(1, 3)
    }, "counterexample site branching unrestricted P_UE 1/3 each")
    check(ce3_bpus == {
        "a": Fraction(1, 4), "b": Fraction(1, 4), "c": Fraction(1, 2)
    }, "counterexample site branching unrestricted P_US 1/4,1/4,1/2")
    check(ce3_rpue == {"a": Fraction(1, 2), "c": Fraction(1, 2)}
          and ce3_rpus == {"a": Fraction(1, 2), "c": Fraction(1, 2)},
          "counterexample site branching budgeted P_UE=P_US a=c=1/2")
    ce3_feasible = [
        w for w in ce3_base_words
        if sum(SITE_BRANCHING_BUDGET_COSTS[a] for a in w)
        <= SITE_BRANCHING_BUDGET
    ]
    check({"".join(w) for w in ce3_feasible} == {"a", "c"},
          "counterexample site branching feasible slice a,c")
    ce3_z_ue = sum((verify_word_prob(ce3_base, w, False) for w in ce3_feasible), Fraction(0))
    ce3_z_us = sum((verify_word_prob(ce3_base, w, True) for w in ce3_feasible), Fraction(0))
    check(ce3_z_ue == Fraction(2, 3) and ce3_z_us == Fraction(3, 4),
          "counterexample site branching Z_UE=2/3, Z_US=3/4")
    ce3_cond_pue = {
        "".join(w): verify_word_prob(ce3_base, w, False) / ce3_z_ue
        for w in ce3_feasible
    }
    ce3_cond_pus = {
        "".join(w): verify_word_prob(ce3_base, w, True) / ce3_z_us
        for w in ce3_feasible
    }
    check(ce3_cond_pue == {"a": Fraction(1, 2), "c": Fraction(1, 2)},
          "counterexample site branching conditioned P_UE 1/2,1/2")
    check(ce3_cond_pus == {"a": Fraction(1, 3), "c": Fraction(2, 3)},
          "counterexample site branching conditioned P_US 1/3,2/3")
    ce3_base_horizon_ue = sum(ce3_bpue.values(), Fraction(0))
    ce3_base_horizon_us = sum(ce3_bpus.values(), Fraction(0))
    ce3_q_ue = sum(ce3_rpue.values(), Fraction(0))
    ce3_q_us = sum(ce3_rpus.values(), Fraction(0))
    check(ce3_base_horizon_ue == Fraction(1)
          and ce3_base_horizon_us == Fraction(1),
          "C12 unrestricted base reaches horizon L=1 on every branch: raw horizon mass 1")
    check(ce3_base_horizon_ue != ce3_z_ue
          and ce3_base_horizon_us != ce3_z_us
          and ce3_q_ue == Fraction(1) and ce3_q_us == Fraction(1)
          and ce3_q_ue != ce3_z_ue and ce3_q_us != ce3_z_us,
          "C12 horizon mass 1 and budgeted Q=1 differ from feasible-slice "
          "Z_UE=2/3, Z_US=3/4")
    check_hv_witness(
        "C12",
        ce3_base_horizon_ue,
        ce3_base_horizon_us,
        ce3_z_ue,
        ce3_z_us,
        ce3_q_ue,
        ce3_q_us,
    )
    ce3_ratios = {
        "".join(w): verify_ratio_terms(w, ce3_base, ce3_budgeted)
        for w in ce3_budget_words
    }
    check(all(t[0] == Fraction(3, 2) for t in ce3_ratios.values()),
          "counterexample site branching rho_UE constant 3/2")
    check(all(t[1] == Fraction(1) for t in ce3_ratios.values()),
          "counterexample site branching rho_site constant 1")
    check({t[2] for t in ce3_ratios.values()} == {Fraction(1), Fraction(2)}
          and ce3_ratios["a"][3] == Fraction(2)
          and ce3_ratios["c"][3] == Fraction(1),
          "counterexample site branching rho_within/rho_US differ (a=2, c=1)")
    check(ce3["feasible_slice"]["conditioned_word_weights_P_US"] == {
        "a": "1/3", "c": "2/3"
    }, "counterexample site branching recorded conditioned P_US weights")
    check(ce3["budgeted_sequential"]["raw_word_weights_P_US"] == {
        "a": "1/2", "c": "1/2"
    }, "counterexample site branching recorded budgeted P_US weights")
    check(ce3["ratio_diagnostics"]["rho_US_by_word"] == {
        "a": "2", "c": "1"
    }, "counterexample site branching recorded rho_US by word")
    check(ce3["comparison"]["raw_P_UE_equals_conditioned"] is True
          and ce3["comparison"]["raw_P_US_equals_conditioned"] is False
          and ce3["comparison"]["normalized_P_US_equals_conditioned"] is False,
          "counterexample site branching P_UE agrees, P_US differs")

    # --- Counterexample early termination: constant rho, Q<1 raw gap ---
    ce4 = R["early_termination_mass_counterexample"]
    check(ce4["name"].startswith("Counterexample early termination"),
          "counterexample early termination name matches")
    check(ce4["event_costs"] == {"a": 1, "b": 1, "c": 2},
          "counterexample early termination costs are 1,1,2")
    check(ce4["budget"] == 2 and ce4["horizon"] == 2,
          "counterexample early termination budget 2 horizon 2")
    ce4_base = make_early_termination_budget_world()
    ce4_budgeted = GlobalBudgetWorld(
        ce4_base, EARLY_TERMINATION_BUDGET, EARLY_TERMINATION_BUDGET_COSTS
    )
    ce4_base_words = literal_word_list(ce4_base, EARLY_TERMINATION_HORIZON)
    ce4_budget_words = literal_word_list(ce4_budgeted, EARLY_TERMINATION_HORIZON)
    check({"".join(w) for w in ce4_base_words}
          == {"ab", "ac", "ba", "bc", "ca", "cb"},
          "counterexample early termination literal base words six pairs")
    check({"".join(w) for w in ce4_budget_words} == {"ab", "ba"},
          "counterexample early termination literal budget words ab,ba")
    ce4_bpue = {
        "".join(w): verify_word_prob(ce4_base, w, False)
        for w in ce4_base_words
    }
    ce4_bpus = {
        "".join(w): verify_word_prob(ce4_base, w, True)
        for w in ce4_base_words
    }
    ce4_rpue = {
        "".join(w): verify_word_prob(ce4_budgeted, w, False)
        for w in ce4_budget_words
    }
    ce4_rpus = {
        "".join(w): verify_word_prob(ce4_budgeted, w, True)
        for w in ce4_budget_words
    }
    check(all(v == Fraction(1, 6) for v in ce4_bpue.values())
          and ce4_bpue == ce4_bpus,
          "counterexample early termination unrestricted P_UE=P_US=1/6 each")
    check(ce4_rpue == {"ab": Fraction(1, 3), "ba": Fraction(1, 3)}
          and ce4_rpus == {"ab": Fraction(1, 3), "ba": Fraction(1, 3)},
          "counterexample early termination raw budgeted weights 1/3 each")
    ce4_feasible = [
        w for w in ce4_base_words
        if sum(EARLY_TERMINATION_BUDGET_COSTS[a] for a in w)
        <= EARLY_TERMINATION_BUDGET
    ]
    check({"".join(w) for w in ce4_feasible} == {"ab", "ba"},
          "counterexample early termination feasible slice ab,ba")
    ce4_z_ue = sum((verify_word_prob(ce4_base, w, False) for w in ce4_feasible), Fraction(0))
    ce4_z_us = sum((verify_word_prob(ce4_base, w, True) for w in ce4_feasible), Fraction(0))
    check(ce4_z_ue == Fraction(1, 3) and ce4_z_us == Fraction(1, 3),
          "counterexample early termination Z_UE=Z_US=1/3")
    ce4_cond_pue = {
        "".join(w): verify_word_prob(ce4_base, w, False) / ce4_z_ue
        for w in ce4_feasible
    }
    ce4_cond_pus = {
        "".join(w): verify_word_prob(ce4_base, w, True) / ce4_z_us
        for w in ce4_feasible
    }
    check(ce4_cond_pue == {"ab": Fraction(1, 2), "ba": Fraction(1, 2)}
          and ce4_cond_pus == {"ab": Fraction(1, 2), "ba": Fraction(1, 2)},
          "counterexample early termination conditioned weights 1/2 each")
    ce4_q_ue = sum(ce4_rpue.values(), Fraction(0))
    ce4_q_us = sum(ce4_rpus.values(), Fraction(0))
    check(ce4_q_ue == Fraction(2, 3) and ce4_q_us == Fraction(2, 3),
          "counterexample early termination completion mass Q=2/3")
    ce4_base_horizon_ue = sum(ce4_bpue.values(), Fraction(0))
    ce4_base_horizon_us = sum(ce4_bpus.values(), Fraction(0))
    check(ce4_base_horizon_ue == Fraction(1)
          and ce4_base_horizon_us == Fraction(1),
          "C13 unrestricted base reaches horizon L=2 on every branch: raw horizon mass 1")
    check(ce4_q_ue != ce4_z_ue and ce4_q_us != ce4_z_us
          and ce4_z_ue == Fraction(1, 3) and ce4_q_ue == Fraction(2, 3)
          and ce4_base_horizon_ue != ce4_z_ue,
          "C13 horizon mass 1 and budgeted Q=2/3 differ from feasible-slice Z=1/3")
    check_hv_witness(
        "C13",
        ce4_base_horizon_ue,
        ce4_base_horizon_us,
        ce4_z_ue,
        ce4_z_us,
        ce4_q_ue,
        ce4_q_us,
    )
    ce4_norm_pue = {k: v / ce4_q_ue for k, v in ce4_rpue.items()}
    check(ce4_norm_pue == {"ab": Fraction(1, 2), "ba": Fraction(1, 2)}
          and ce4_norm_pue == ce4_cond_pue,
          "counterexample early termination normalized P_UE equals conditioned")
    ce4_goal_norm = [ce4_norm_pue[k] for k in ("ab", "ba")]
    ce4_p_norm = sum(ce4_goal_norm, Fraction(0))
    ce4_bmin_norm = min(Fraction(1, 1) / x for x in ce4_goal_norm)
    ce4_raw_bmin = 3
    ce4_raw_prod_p = ce4_p_norm * ce4_raw_bmin
    check(ce4_p_norm == Fraction(1) and ce4_bmin_norm == Fraction(2),
          "C13 normalized selection p=1 and b_min=min 1/P_UE(w)=2")
    check(ce4_raw_prod_p == Fraction(3) and ce4_raw_prod_p > 2,
          "C13 raw prefix branch product p*B_min=3>N_G=2 (raw certificate fails)")
    ce4_dp = dp_fixed_horizon(ce4_budgeted, EARLY_TERMINATION_HORIZON)
    check(ce4_dp["completion_mass_Q_UE"] == Fraction(2, 3)
          and ce4_dp["completion_mass_Q_US"] == Fraction(2, 3),
          "C13 DP completion mass Q_UE=Q_US=2/3")
    check(ce4_dp["P_UE_goal_raw"] == Fraction(2, 3)
          and ce4_dp["P_US_goal_raw"] == Fraction(2, 3),
          "C13 DP raw goal mass 2/3")
    check(ce4_dp["P_UE_goal"] == Fraction(1)
          and ce4_dp["P_US_goal"] == Fraction(1),
          "C13 DP normalized fixed-horizon P_UE=P_US goal probability 1")
    verify_summary(
        "ce_early_termination_budgeted",
        ce4_budgeted,
        EARLY_TERMINATION_HORIZON,
        ce4["summary"],
    )
    ce4_row = R["selection_accounting"]["counterexample_early_termination_budgeted"]
    check(ce4_row["P_UE_goal"] == "1"
          and frac(ce4_row["min_goal_branch_product"]) == Fraction(2)
          and ce4_row["raw_min_prefix_branch_product"] == 3
          and ce4_row["raw_prefix_product_times_p"] == "3"
          and ce4_row["raw_prefix_product_upper_bound_holds_exact"] is False
          and ce4_row["N_eff_exact"] == "2"
          and ce4_row["sandwich_holds_exact"] is True,
          "C13 selection accounting uses normalized b_min=2 and holds; raw product=3 flagged")
    check(ce4["selection_accounting"] == ce4_row,
          "C13 embedded selection accounting matches selection table row")
    ce4_ratios = {
        "".join(w): verify_ratio_terms(w, ce4_base, ce4_budgeted)
        for w in ce4_budget_words
    }
    check(all(t == (Fraction(2), Fraction(2), Fraction(1), Fraction(2))
              for t in ce4_ratios.values()),
          "counterexample early termination rho_UE=rho_site=rho_US=2, rho_within=1")
    ce4_after_c = ce4_budgeted.apply(ce4_budgeted.initial, "c")
    check(ce4_after_c is not None and ce4_after_c[1] == 0
          and ce4_budgeted.enabled(ce4_after_c) == (),
          "counterexample early termination c exhausts budget and terminates")
    ce4_base_after_c = ce4_base.apply(ce4_base.initial, "c")
    check(ce4_base_after_c is not None
          and ce4_base.enabled(ce4_base_after_c) == ("a", "b"),
          "counterexample early termination base world still enables a,b after c")
    check(Fraction(1) - ce4_q_ue == Fraction(1, 3),
          "counterexample early termination lost mass 1/3")
    check(ce4["budgeted_sequential"]["raw_word_weights_P_UE"] == {
        "ab": "1/3", "ba": "1/3"
    }, "counterexample early termination recorded raw weights 1/3")
    check(ce4["feasible_slice"]["conditioned_word_weights_P_UE"] == {
        "ab": "1/2", "ba": "1/2"
    }, "counterexample early termination recorded conditioned weights 1/2")
    check(ce4["budgeted_sequential"]["completion_mass_Q_P_UE"] == "2/3"
          and ce4["budgeted_sequential"]["completion_mass_Q_P_US"] == "2/3",
          "counterexample early termination recorded Q=2/3")
    check(ce4["ratio_diagnostics"]["rho_UE_by_word"] == {"ab": "2", "ba": "2"}
          and ce4["ratio_diagnostics"]["rho_US_by_word"] == {"ab": "2", "ba": "2"}
          and ce4["ratio_diagnostics"]["rho_equals_reciprocal_Z_UE"] is False,
          "counterexample early termination recorded constant rho 2 != 1/Z=3")
    check(ce4["comparison"]["raw_P_UE_equals_conditioned"] is False
          and ce4["comparison"]["normalized_P_UE_equals_conditioned"] is True,
          "counterexample early termination raw differs, normalized agrees")
    # Named raw and normalized identities for C13 (P^raw=1/6, Z=1/3,
    # q_raw=1/3, Q=2/3, rho=2, P^cond=1/2, q_norm=1/2).
    check(
        ce4_rpue["ab"] == Fraction(1, 6) * Fraction(2)
        and ce4_cond_pue["ab"] == Fraction(1, 2)
        and Fraction(1, 2)
        == ce4_cond_pue["ab"] * Fraction(2) * (ce4_z_ue / ce4_q_ue),
        "C13 raw identity q=P^raw*rho and normalized identity "
        "q_norm=P^cond*rho*(Z/Q) hold",
    )

    # --- Counterexample restricted path6 horizon/budget 5 (C14): raw vs
    # normalized definitions ---
    r6 = R["restricted_path6_budget5_counterexample"]
    check(r6["declared_restriction"]["action_subset"]
          == list(RESTRICTED_PATH6_ACTIONS),
          "C14 restricted path6 action subset recorded")
    check(r6["declared_restriction"]["horizon"] == RESTRICTED_PATH6_HORIZON
          and r6["declared_restriction"]["budget"] == RESTRICTED_PATH6_BUDGET,
          "C14 restricted path6 horizon 5 budget 5")
    r6_base = make_restricted_path6_world()
    r6_budgeted = GlobalBudgetWorld(r6_base, RESTRICTED_PATH6_BUDGET)
    r6_base_words = literal_word_list(r6_base, RESTRICTED_PATH6_HORIZON)
    r6_budget_words = literal_word_list(
        r6_budgeted, RESTRICTED_PATH6_HORIZON
    )
    r6_base_keys = sorted("".join(w) for w in r6_base_words)
    r6_budget_keys = sorted("".join(w) for w in r6_budget_words)
    check(len(r6_base_words) == 4 and r6_budget_keys == r6_base_keys,
          "C14 restricted path6 four legal length-5 words in both worlds")
    r6_praw_ue = {
        "".join(w): verify_word_prob(r6_base, w, False)
        for w in r6_base_words
    }
    r6_praw_us = {
        "".join(w): verify_word_prob(r6_base, w, True)
        for w in r6_base_words
    }
    r6_qraw_ue = {
        "".join(w): verify_word_prob(r6_budgeted, w, False)
        for w in r6_budget_words
    }
    r6_qraw_us = {
        "".join(w): verify_word_prob(r6_budgeted, w, True)
        for w in r6_budget_words
    }
    check(set(r6_praw_ue.values()) == {Fraction(1, 6), Fraction(1, 12)},
          "C14 unrestricted raw UE weights 1/6 and 1/12")
    check(r6_qraw_ue == r6_praw_ue and r6_qraw_us == r6_praw_us,
          "C14 budget 5 non-binding: raw sequential equals raw unrestricted")
    r6_z_ue = sum(r6_praw_ue.values(), Fraction(0))
    r6_z_us = sum(r6_praw_us.values(), Fraction(0))
    r6_q_ue = sum(r6_qraw_ue.values(), Fraction(0))
    r6_q_us = sum(r6_qraw_us.values(), Fraction(0))
    check(r6_z_ue == Fraction(1, 2) and r6_z_us == Fraction(1, 2)
          and r6_q_ue == Fraction(1, 2) and r6_q_us == Fraction(1, 2),
          "C14 Z_UE=Z_US=Q_UE=Q_US=1/2")
    r6_base_horizon_ue = sum(r6_praw_ue.values(), Fraction(0))
    r6_base_horizon_us = sum(r6_praw_us.values(), Fraction(0))
    check(r6_base_horizon_ue == Fraction(1, 2)
          and r6_base_horizon_us == Fraction(1, 2),
          "C14 unrestricted base reaches horizon L=5 with raw mass 1/2 (dead ends)")
    check(r6_base_horizon_ue == r6_z_ue == r6_q_ue
          and r6_base_horizon_us == r6_z_us == r6_q_us,
          "C14 control: horizon mass = Z = Q = 1/2 (budget never binds)")
    check_hv_witness(
        "C14",
        r6_base_horizon_ue,
        r6_base_horizon_us,
        r6_z_ue,
        r6_z_us,
        r6_q_ue,
        r6_q_us,
    )
    r6_goal_count = 0
    for w in r6_base_words:
        st = r6_base.initial
        for a in w:
            st = r6_base.apply(st, a)
            assert st is not None
        if r6_base.goal(st):
            r6_goal_count += 1
    check(r6_goal_count == 4,
          "C14 all four complete words are goal words (literal check)")
    r6_cond_ue = {k: v / r6_z_ue for k, v in r6_praw_ue.items()}
    r6_cond_us = {k: v / r6_z_us for k, v in r6_praw_us.items()}
    r6_norm_ue = {k: v / r6_q_ue for k, v in r6_qraw_ue.items()}
    r6_norm_us = {k: v / r6_q_us for k, v in r6_qraw_us.items()}
    check(set(r6_cond_ue.values()) == {Fraction(1, 3), Fraction(1, 6)}
          and r6_norm_ue == r6_cond_ue
          and r6_norm_us == r6_cond_us,
          "C14 conditioned and normalized weights (1/3,1/6) coincide")
    r6_ratios = {
        "".join(w): verify_ratio_terms(w, r6_base, r6_budgeted)
        for w in r6_budget_words
    }
    check(all(t == (Fraction(1), Fraction(1), Fraction(1), Fraction(1))
              for t in r6_ratios.values()),
          "C14 rho_UE=rho_site=rho_within=rho_US=1 on every feasible word")
    r6_raw_ident_ok = all(
        r6_qraw_ue[k] == r6_praw_ue[k] * r6_ratios[k][0]
        and r6_qraw_us[k] == r6_praw_us[k] * r6_ratios[k][3]
        for k in r6_budget_keys
    )
    r6_norm_ident_ok = all(
        r6_norm_ue[k]
        == r6_cond_ue[k] * r6_ratios[k][0] * (r6_z_ue / r6_q_ue)
        and r6_norm_us[k]
        == r6_cond_us[k] * r6_ratios[k][3] * (r6_z_us / r6_q_us)
        for k in r6_budget_keys
    )
    check(r6_raw_ident_ok,
          "C14 raw identity q_raw=P^raw*rho holds on every feasible word")
    check(r6_norm_ident_ok,
          "C14 normalized identity q_norm=P^cond*rho*(Z/Q) holds on every "
          "feasible word")
    r6_witness = [k for k in r6_budget_keys
                  if r6_praw_ue[k] == Fraction(1, 6)][0]
    r6_mixed_holds = (
        r6_qraw_ue[r6_witness]
        == r6_cond_ue[r6_witness] * r6_ratios[r6_witness][0]
    )
    check(
        r6_qraw_ue[r6_witness] == Fraction(1, 6)
        and r6_cond_ue[r6_witness] == Fraction(1, 3)
        and r6_ratios[r6_witness][0] == Fraction(1)
        and r6_mixed_holds is False,
        "C14 witness word: raw q=1/6, normalized P^cond=1/3, rho=1, "
        "mixed q=P^cond*rho false",
    )
    # Independent dead-end prefix enumeration and mass accounting.
    r6_dead = []

    def r6_dfs_dead(state, prefix, m_ue, m_us):
        en = r6_base.enabled(state)
        if not en:
            if len(prefix) < RESTRICTED_PATH6_HORIZON:
                r6_dead.append((prefix, m_ue, m_us))
            return
        if len(prefix) == RESTRICTED_PATH6_HORIZON:
            return
        check_bud = r6_budgeted.enabled(
            (state, RESTRICTED_PATH6_BUDGET - len(prefix))
        )
        if list(check_bud) != list(en):
            raise AssertionError("C14 budget bound before horizon")
        by_site = defaultdict(list)
        for e in en:
            by_site[r6_base.site(e)].append(e)
        for a in en:
            nxt = r6_base.apply(state, a)
            assert nxt is not None
            site = r6_base.site(a)
            r6_dfs_dead(
                nxt,
                prefix + (a,),
                m_ue * Fraction(1, len(en)),
                m_us * Fraction(1, len(by_site) * len(by_site[site])),
            )

    r6_dfs_dead(r6_base.initial, (), Fraction(1), Fraction(1))
    check(len(r6_dead) == 2,
          "C14 two dead-end prefixes before horizon 5")
    check(sum((x[1] for x in r6_dead), Fraction(0)) == Fraction(1, 2)
          and sum((x[2] for x in r6_dead), Fraction(0)) == Fraction(1, 2),
          "C14 dead-end UE and US mass each 1/2")
    check({("".join(p), str(m)) for p, m, _u in r6_dead}
          == {
              ("nucleate_1grow_0grow_2", "1/6"),
              ("nucleate_1grow_2grow_0", "1/3"),
          },
          "C14 dead-end UE prefix masses 1/6 and 1/3")
    r6_dp = dp_fixed_horizon(r6_budgeted, RESTRICTED_PATH6_HORIZON)
    check(r6_dp["legal_word_count"] == 4
          and r6_dp["goal_word_count"] == 4
          and r6_dp["completion_mass_Q_UE"] == Fraction(1, 2)
          and r6_dp["completion_mass_Q_US"] == Fraction(1, 2)
          and r6_dp["P_UE_goal_raw"] == Fraction(1, 2)
          and r6_dp["P_US_goal_raw"] == Fraction(1, 2)
          and r6_dp["P_UE_goal"] == Fraction(1)
          and r6_dp["P_US_goal"] == Fraction(1),
          "C14 DP summary: four goal words, Q=1/2, raw goal 1/2, "
          "normalized goal 1")
    verify_summary(
        "ce_restricted_path6_budget5",
        r6_budgeted,
        RESTRICTED_PATH6_HORIZON,
        r6["summary"],
    )
    r6_row = R["selection_accounting"]["restricted_path6_budget5_horizon5"]
    check(r6_row["P_UE_goal"] == "1"
          and r6_row["min_goal_branch_product"] == "3"
          and r6_row["raw_min_prefix_branch_product"] == 6
          and r6_row["raw_prefix_product_times_p"] == "6"
          and r6_row["raw_prefix_product_upper_bound_holds_exact"] is False
          and r6_row["N_eff_exact"] == "3"
          and r6_row["goal_word_count"] == 4
          and r6_row["sandwich_holds_exact"] is True,
          "C14 selection accounting: normalized b_min=3 holds with N_eff=3<=4; "
          "raw prefix product p*6=6>4 flagged false")
    check(r6["selection_accounting"] == r6_row,
          "C14 embedded selection accounting matches selection table row")
    # Recorded fields agree with independent recomputation.
    check(r6["unrestricted"]["P_UE_raw_by_word"]
          == {k: str(v) for k, v in r6_praw_ue.items()}
          and r6["unrestricted"]["P_US_raw_by_word"]
          == {k: str(v) for k, v in r6_praw_us.items()}
          and r6["unrestricted"]["P_UE_cond_by_word"]
          == {k: str(v) for k, v in r6_cond_ue.items()}
          and r6["unrestricted"]["P_US_cond_by_word"]
          == {k: str(v) for k, v in r6_cond_us.items()},
          "C14 recorded unrestricted raw/conditioned weights match")
    check(r6["budgeted_sequential"]["q_UE_raw_by_word"]
          == {k: str(v) for k, v in r6_qraw_ue.items()}
          and r6["budgeted_sequential"]["q_US_raw_by_word"]
          == {k: str(v) for k, v in r6_qraw_us.items()}
          and r6["budgeted_sequential"]["q_UE_norm_by_word"]
          == {k: str(v) for k, v in r6_norm_ue.items()}
          and r6["budgeted_sequential"]["q_US_norm_by_word"]
          == {k: str(v) for k, v in r6_norm_us.items()}
          and r6["budgeted_sequential"]["Q_UE"] == "1/2"
          and r6["budgeted_sequential"]["Q_US"] == "1/2",
          "C14 recorded sequential raw/normalized weights and Q match")
    r6_rd = r6["ratio_diagnostics"]
    check(all(v == "1" for v in r6_rd["rho_UE_by_word"].values())
          and all(v == "1" for v in r6_rd["rho_US_by_word"].values())
          and r6_rd["Z_UE"] == "1/2" and r6_rd["Z_US"] == "1/2"
          and r6_rd["Q_UE"] == "1/2" and r6_rd["Q_US"] == "1/2"
          and r6_rd["raw_identity_holds_by_word"] is True
          and r6_rd["normalized_identity_holds_by_word"] is True,
          "C14 recorded ratios rho=1, Z=Q=1/2, both identities flagged true")
    iw = r6_rd["identity_witness"]
    check(iw["P_UE_raw"] == "1/6" and iw["P_UE_cond"] == "1/3"
          and iw["q_UE_raw"] == "1/6" and iw["q_UE_norm"] == "1/3"
          and iw["rho_UE"] == "1"
          and iw["mixed_identity_q_raw_equals_P_cond_rho_UE"] is False,
          "C14 recorded identity witness raw 1/6 vs normalized 1/3, rho 1, "
          "mixed identity false")
    check(r6["comparison"]["raw_q_UE_equals_P_UE_cond"] is False
          and r6["comparison"]["normalized_q_UE_equals_P_UE_cond"] is True
          and r6["comparison"]["raw_q_US_equals_P_US_cond"] is False
          and r6["comparison"]["normalized_q_US_equals_P_US_cond"] is True,
          "C14 raw differs from conditioned while normalized equals conditioned")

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
