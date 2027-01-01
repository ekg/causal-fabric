#!/usr/bin/env python3
"""Round 2 Program E3: resource-constrained endogenous scheduling and causal classes.

Generates ``data/e3_results.json`` with exact rational/integer results for:
  * Stage-1 path6/cycle6 calibration under uniform enabled events (P_UE),
    enabled sites (P_US), legal histories (P_UH) and operational causal
    classes (P_UC);
  * the sound operational-diamond trace quotient vs the coarser declared
    static-footprint quotient;
  * three resource-constrained endogenous scheduler models:
      - local per-site activation budgets (one-site-write preserving),
      - a shared additive event budget (order-independent cost; weighted
        costs in the Counterexample 1/6 vs 1/5 audit world),
      - a serialised single-active-site priority scheduler;
  * negative cases: budget 1 vacuous on disruption-free growth, resource
    constraints raising goal probability, shared additive budgets preserving
    operational classes/P_UC on the feasible slice (but NOT preserving P_UE/P_US
    by restriction: exact Counterexample 1/6 vs 1/5; affordability-set change
    alone is not sufficient: Counterexample 1/2 vs 1/2), serialisation collapsing
    classes and trapping on no-op disrupts, non-additive resource updates
    splitting classes, single-site budget deficits with equal total budget but
    unequal viability;
  * selection-information (UE sandwich) accounting for every goal-bearing
    scenario.

All numeric values are exact strings/integers; floats appear only in fields
whose name ends with ``_bits_approx``.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from collections import defaultdict, deque
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from e3_core import (  # noqa: E402
    VAC,
    RAW,
    SCAF,
    ROLE,
    AFFORDABLE_BRANCH_BUDGET,
    AFFORDABLE_BRANCH_COSTS,
    AFFORDABLE_BRANCH_HORIZON,
    FOUR_EVENT_BUDGET,
    FOUR_EVENT_BUDGET_COSTS,
    FOUR_EVENT_HORIZON,
    GlobalBudgetWorld,
    LocalBudgetWorld,
    LocalWorld,
    PrioritySerialWorld,
    ScheduledWorld,
    TwoSiteBitWorld,
    class_partition,
    fixed_length_summary,
    legal_words,
    legal_words_with_data,
    log2_approx,
    make_affordable_branch_world,
    make_enabling_vacuity_world,
    make_four_event_budget_world,
    make_generational_world,
    operational_independent,
    partition_refines,
    terminal_histories,
    trace_class_analysis,
)


def fstr(x: Fraction) -> str:
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def restrict_world(base: LocalWorld, actions: Sequence[str]) -> LocalWorld:
    return LocalWorld(
        base.n,
        base.initial,
        {a: base.events[a] for a in actions},
        base.goal_fn,
        description=f"{base.description} restricted to {len(actions)} actions",
    )


def compact_trace(tr: Dict[str, Any]) -> Dict[str, Any]:
    """Strip member word lists from a trace record for compact JSON."""
    out = {k: v for k, v in tr.items() if k != "class_records"}
    out["class_records_sample"] = tr["class_records"][:3]
    return out


def partition_digest(world: ScheduledWorld, length: int, mode: str) -> Dict[str, Any]:
    labels = class_partition(world, length, mode)
    classes: Dict[int, List[Tuple[str, ...]]] = defaultdict(list)
    for w, lab in labels.items():
        classes[lab].append(w)
    canonical = sorted(tuple(sorted(v)) for v in classes.values())
    digest = hashlib.sha256(repr(canonical).encode("utf-8")).hexdigest()
    return {"mode": mode, "length": length, "class_count": len(classes), "sha256": digest}


def bfs_goal_and_reach(
    world: ScheduledWorld, max_states: int = 200_000
) -> Dict[str, Any]:
    """Exact BFS: minimum events to a goal state, and total reachable states."""
    start = world.initial
    dist = {start: 0}
    q = deque([start])
    min_goal: Optional[int] = 0 if world.goal(start) else None
    while q:
        s = q.popleft()
        d = dist[s]
        if len(dist) > max_states:
            raise RuntimeError("BFS state cap exceeded")
        for a in world.actions():
            nxt = world.apply(s, a)
            if nxt is None or nxt in dist:
                continue
            dist[nxt] = d + 1
            if min_goal is None and world.goal(nxt):
                min_goal = d + 1
            q.append(nxt)
    return {
        "min_events_to_goal": min_goal,
        "goal_reachable": min_goal is not None,
        "reachable_state_count": len(dist),
        "initial_enabled_count": len(world.enabled(start)),
    }


def selection_accounting(summary: Dict[str, Any], trace: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Exact UE selection-information sandwich for one finite scenario."""
    p_ue = Fraction(summary["P_UE_goal"])
    p_uh = Fraction(summary["P_UH_goal"])
    p_us = Fraction(summary["P_US_goal"])
    n_goal = int(summary["goal_word_count"])
    b_min = summary.get("min_goal_branch_product")
    out: Dict[str, Any] = {
        "P_UH_goal": fstr(p_uh),
        "P_UE_goal": fstr(p_ue),
        "P_US_goal": fstr(p_us),
        "goal_word_count": n_goal,
    }
    if trace is not None:
        out["P_UC_goal"] = trace["P_UC_goal"]
    if n_goal == 0 or b_min is None:
        out.update(
            {
                "goal_reachable": False,
                "min_goal_branch_product": None,
                "N_eff_exact": "0",
                "selection_information_bits_approx": None,
                "min_plan_information_bits_approx": None,
                "sandwich_holds_exact": True,
            }
        )
        return out
    n_eff = p_ue * Fraction(b_min)
    out.update(
        {
            "goal_reachable": True,
            "min_goal_branch_product": int(b_min),
            "exact_lower_product_times_p": fstr(n_eff),
            "N_eff_exact": fstr(n_eff),
            "lower_bound_holds_exact": n_eff >= 1,
            "upper_bound_holds_exact": n_eff <= n_goal,
            "sandwich_holds_exact": (n_eff >= 1 and n_eff <= n_goal),
            "selection_information_bits_approx": log2_approx(Fraction(1, p_ue)),
            "min_plan_information_bits_approx": log2_approx(Fraction(b_min)),
            "gap_to_upper_bound_bits_approx": log2_approx(Fraction(n_goal, p_ue) / Fraction(b_min)),
        }
    )
    for law, p in (("UH", p_uh), ("US", p_us)):
        out[f"I_sel_{law}_bits_approx"] = (
            log2_approx(Fraction(1, p)) if p > 0 else None
        )
    if trace is not None:
        p_uc = Fraction(trace["P_UC_goal"])
        out["I_sel_UC_bits_approx"] = (
            log2_approx(Fraction(1, p_uc)) if p_uc > 0 else None
        )
    out["I_sel_UE_bits_approx"] = out["selection_information_bits_approx"]
    return out


def trace_pair(
    world: ScheduledWorld, length: int, modes: Sequence[str] = ("operational", "footprint")
) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for mode in modes:
        tr = trace_class_analysis(world, length, mode)
        out[mode] = compact_trace(tr)
    return out


def refinement_check(
    world: ScheduledWorld, length: int, modes: Sequence[str] = ("operational", "footprint")
) -> Optional[Dict[str, Any]]:
    if "operational" not in modes or "footprint" not in modes:
        return None
    op = class_partition(world, length, "operational")
    fp = class_partition(world, length, "footprint")
    return {
        "word_count": len(op),
        "footprint_refines_operational": partition_refines(fp, op),
        "operational_refines_footprint": partition_refines(op, fp),
        "footprint_classes": len(set(fp.values())),
        "operational_classes": len(set(op.values())),
    }


def main() -> None:
    t_start = time.time()
    results: Dict[str, Any] = {
        "schema": "spontaneous_organization_round2_E3_resource_constrained_scheduling_v1",
        "generated_by": "experiments/spontaneous_organization/round2/e_scheduler_information/run_study.py",
        "exactness": "all load-bearing quantities are exact integers/Fraction strings; floats only in *_bits_approx fields",
        "calibration_scope": "path6/cycle6 Stage-1 supplied-topology worlds; calibration only, not spontaneous-organization discovery evidence",
    }

    base: Dict[str, LocalWorld] = {}
    growth: Dict[str, LocalWorld] = {}
    full: Dict[str, LocalWorld] = {}
    for graph in ("path", "cycle"):
        b = make_generational_world(graph)
        base[graph] = b
        growth[graph] = restrict_world(
            b, [a for a in b.actions() if not a.startswith("disrupt_")]
        )
        full[graph] = b

    results["worlds"] = {
        graph: {
            "description": base[graph].description,
            "initial_state": list(base[graph].initial),
            "n_sites": 6,
            "all_actions": len(base[graph].actions()),
            "disruption_free_actions": len(growth[graph].actions()),
            "goal": "scaffold>=3, role>=2, simple alternating SCAFFOLD-ROLE-SCAFFOLD-ROLE chain length 4",
            "goal_initial": base[graph].goal(base[graph].initial),
        }
        for graph in ("path", "cycle")
    }

    selection_rows: Dict[str, Any] = {}
    cross_checks: Dict[str, Any] = {}
    partitions: Dict[str, Any] = {}
    hit_mixed: Dict[str, int] = {}

    # ------------------------------------------------------------------
    # A. Disruption-free baselines (calibration reproduction)
    # ------------------------------------------------------------------
    baseline_growth: Dict[str, Any] = {}
    for graph in ("path", "cycle"):
        baseline_growth[graph] = {}
        for L in (5, 6):
            w = growth[graph]
            trs = trace_pair(w, L)
            summary = fixed_length_summary(w, L)
            label = f"{graph}_growth_L{L}"
            refinement = refinement_check(w, L)
            partitions[label] = partition_digest(w, L, "operational")
            hit_mixed[label] = trs["operational"]["classes_with_mixed_ever_hit_status"]
            baseline_growth[graph][f"L{L}"] = {
                "summary": summary,
                "traces": trs,
                "refinement": refinement,
                "selection_accounting": selection_accounting(
                    summary, trs["operational"]
                ),
            }
            selection_rows[label] = baseline_growth[graph][f"L{L}"][
                "selection_accounting"
            ]
    results["baseline_growth_calibration"] = baseline_growth

    # ------------------------------------------------------------------
    # B. Unconstrained full actions at fixed horizon (global budget B=L)
    # ------------------------------------------------------------------
    baseline_full: Dict[str, Any] = {}
    for graph in ("path", "cycle"):
        baseline_full[graph] = {}
        for L in (5, 6):
            w = full[graph]
            summary = fixed_length_summary(w, L)
            modes = ("operational", "footprint") if L == 5 else ("operational",)
            trs = trace_pair(w, L, modes)
            label = f"{graph}_full_L{L}"
            refinement = refinement_check(w, L, modes) if L == 5 else None
            partitions[label] = partition_digest(w, L, "operational")
            hit_mixed[label] = trs["operational"]["classes_with_mixed_ever_hit_status"]
            baseline_full[graph][f"L{L}"] = {
                "summary": summary,
                "traces": trs,
                "refinement": refinement,
                "selection_accounting": selection_accounting(
                    summary, trs["operational"]
                ),
            }
            selection_rows[label] = baseline_full[graph][f"L{L}"][
                "selection_accounting"
            ]
    results["baseline_full_actions_fixed_horizon"] = baseline_full

    # ------------------------------------------------------------------
    # C. Local per-site activation budgets (1,...,1)
    # ------------------------------------------------------------------
    local_budget: Dict[str, Any] = {}
    for graph in ("path", "cycle"):
        local_budget[graph] = {}
        # Disruption-free: budget 1 is vacuous (every site written at most once)
        w_g = growth[graph]
        lb_g = LocalBudgetWorld(w_g, (1,) * 6)
        for L in (5, 6):
            trs_g = trace_pair(lb_g, L)
            summary_g = fixed_length_summary(lb_g, L)
            base_summary = baseline_growth[graph][f"L{L}"]["summary"]
            same_summary = all(
                summary_g[k] == base_summary[k]
                for k in (
                    "legal_word_count",
                    "goal_word_count",
                    "P_UH_goal",
                    "P_UE_goal",
                    "P_US_goal",
                )
            )
            same_classes = (
                trs_g["operational"]["trace_class_count"]
                == baseline_growth[graph][f"L{L}"]["traces"]["operational"][
                    "trace_class_count"
                ]
            )
            local_budget[graph][f"growth_L{L}"] = {
                "budget_vector": [1] * 6,
                "summary": summary_g,
                "traces": trs_g,
                "identical_to_unconstrained_summary": same_summary,
                "identical_to_unconstrained_operational_class_count": same_classes,
                "selection_accounting": selection_accounting(
                    summary_g, trs_g["operational"]
                ),
            }
            label = f"{graph}_LB1_growth_L{L}"
            selection_rows[label] = local_budget[graph][f"growth_L{L}"][
                "selection_accounting"
            ]
            hit_mixed[label] = trs_g["operational"][
                "classes_with_mixed_ever_hit_status"
            ]
        cross_checks[f"{graph}_local_budget1_growth_unchanged"] = {
            f"L{L}": local_budget[graph][f"growth_L{L}"][
                "identical_to_unconstrained_summary"
            ]
            and local_budget[graph][f"growth_L{L}"][
                "identical_to_unconstrained_operational_class_count"
            ]
            for L in (5, 6)
        }

        # Full actions with per-site budget 1 (binds: sites cannot be rewritten)
        w_f = full[graph]
        lb_f = LocalBudgetWorld(w_f, (1,) * 6)
        for L in (5, 6):
            summary_f = fixed_length_summary(lb_f, L)
            trs_f = trace_pair(lb_f, L)
            refinement = refinement_check(lb_f, L)
            label = f"{graph}_LB1_full_L{L}"
            local_budget[graph][f"full_L{L}"] = {
                "budget_vector": [1] * 6,
                "summary": summary_f,
                "traces": trs_f,
                "refinement": refinement,
                "selection_accounting": selection_accounting(
                    summary_f, trs_f["operational"]
                ),
            }
            selection_rows[label] = local_budget[graph][f"full_L{L}"][
                "selection_accounting"
            ]
            hit_mixed[label] = trs_f["operational"][
                "classes_with_mixed_ever_hit_status"
            ]
            # Compare against unconstrained full-action same horizon
            base_sum = baseline_full[graph][f"L{L}"]["summary"]
            local_budget[graph][f"full_L{L}"]["comparison_to_unconstrained"] = {
                "P_UE_goal_ratio_LB1_over_unconstrained": fstr(
                    Fraction(summary_f["P_UE_goal"])
                    / Fraction(base_sum["P_UE_goal"])
                ),
                "P_UH_goal_ratio_LB1_over_unconstrained": fstr(
                    Fraction(summary_f["P_UH_goal"])
                    / Fraction(base_sum["P_UH_goal"])
                ),
                "P_US_goal_ratio_LB1_over_unconstrained": fstr(
                    Fraction(summary_f["P_US_goal"])
                    / Fraction(base_sum["P_US_goal"])
                ),
                "goal_probability_increased_under_LB1": (
                    Fraction(summary_f["P_UE_goal"]) > Fraction(base_sum["P_UE_goal"])
                    and Fraction(summary_f["P_UH_goal"]) > Fraction(base_sum["P_UH_goal"])
                ),
            }

        # Terminal histories under local budget 1 with all actions
        lb_terms = terminal_histories(lb_f, max_length=6)
        term_len_hist: Dict[str, int] = {}
        for _w, _st in lb_terms:
            key = str(len(_w))
            term_len_hist[key] = term_len_hist.get(key, 0) + 1
        local_budget[graph]["full_terminal_histories"] = {
            "terminal_history_count": len(lb_terms),
            "goal_terminal_count": sum(1 for _w, st in lb_terms if lb_f.goal(st)),
            "length_histogram": dict(sorted(term_len_hist.items(), key=lambda kv: int(kv[0]))),
            "all_terminal_histories_length6": set(term_len_hist) == {"6"},
            "terminal_count_equals_L6_legal_words": len(lb_terms)
            == local_budget[graph]["full_L6"]["summary"]["legal_word_count"],
        }

        # Single-site zero-budget viability profile (growth-only)
        profile = []
        for site in range(6):
            budgets = [1] * 6
            budgets[site] = 0
            lbz = LocalBudgetWorld(w_g, tuple(budgets))
            reach = bfs_goal_and_reach(lbz)
            profile.append(
                {
                    "zero_budget_site": site,
                    "budgets": budgets,
                    "total_budget": sum(budgets),
                    **reach,
                }
            )
        local_budget[graph]["zero_site_budget_profile_growth"] = profile
        local_budget[graph]["zero_site_uniform_total_budget"] = {
            "all_total_budgets_equal": len({p["total_budget"] for p in profile}) == 1,
            "fatal_sites": [
                p["zero_budget_site"] for p in profile if not p["goal_reachable"]
            ],
            "viable_sites": [
                p["zero_budget_site"] for p in profile if p["goal_reachable"]
            ],
            "viable_min_events": sorted(
                {
                    p["min_events_to_goal"]
                    for p in profile
                    if p["goal_reachable"]
                }
            ),
        }
    results["local_site_budget_model"] = local_budget

    # ------------------------------------------------------------------
    # D. Shared additive global event budget
    # ------------------------------------------------------------------
    global_budget: Dict[str, Any] = {}
    for graph in ("path", "cycle"):
        global_budget[graph] = {}
        # Growth-only, budget 6 (equals terminal length 6)
        w_g = growth[graph]
        gb6 = GlobalBudgetWorld(w_g, 6)
        tr6 = trace_class_analysis(gb6, 6, "operational")
        summary6 = fixed_length_summary(gb6, 6)
        base6 = baseline_growth[graph]["L6"]["summary"]
        base_tr6 = baseline_growth[graph]["L6"]["traces"]["operational"]
        digest_base6 = partition_digest(w_g, 6, "operational")
        digest_gb6 = partition_digest(gb6, 6, "operational")
        global_budget[graph]["growth_L6_budget6"] = {
            "summary": summary6,
            "trace_operational": compact_trace(tr6),
            "partition_digest": digest_gb6,
            "summary_equals_unconstrained": all(
                summary6[k] == base6[k]
                for k in ("legal_word_count", "goal_word_count", "P_UE_goal", "P_UH_goal", "P_US_goal")
            ),
            "operational_partition_equals_unconstrained": digest_gb6 == digest_base6,
            "P_UC_equals_unconstrained": tr6["P_UC_goal"] == base_tr6["P_UC_goal"],
        }
        cross_checks[f"{graph}_global_additive_budget_growth_L6"] = {
            "summary_equals_unconstrained": global_budget[graph][
                "growth_L6_budget6"
            ]["summary_equals_unconstrained"],
            "partition_equals_unconstrained": global_budget[graph][
                "growth_L6_budget6"
            ]["operational_partition_equals_unconstrained"],
            "P_UC_equals_unconstrained": global_budget[graph]["growth_L6_budget6"][
                "P_UC_equals_unconstrained"
            ],
        }
        # Full actions, budget 5 (trace) and budget 6 (summary)
        w_f = full[graph]
        gb5 = GlobalBudgetWorld(w_f, 5)
        summary5 = fixed_length_summary(gb5, 5)
        tr5 = trace_class_analysis(gb5, 5, "operational")
        base5 = baseline_full[graph]["L5"]["summary"]
        base_tr5 = baseline_full[graph]["L5"]["traces"]["operational"]
        digest_base5 = partitions[f"{graph}_full_L5"]
        digest_gb5 = partition_digest(gb5, 5, "operational")
        gb6f = GlobalBudgetWorld(w_f, 6)
        summary6f = fixed_length_summary(gb6f, 6)
        base6f = baseline_full[graph]["L6"]["summary"]
        global_budget[graph]["full_L5_budget5"] = {
            "summary": summary5,
            "trace_operational": compact_trace(tr5),
            "partition_digest": digest_gb5,
            "summary_equals_unconstrained": all(
                summary5[k] == base5[k]
                for k in ("legal_word_count", "goal_word_count", "P_UE_goal", "P_UH_goal", "P_US_goal")
            ),
            "partition_equals_unconstrained": digest_gb5 == digest_base5,
            "P_UC_equals_unconstrained": tr5["P_UC_goal"] == base_tr5["P_UC_goal"],
        }
        global_budget[graph]["full_L6_budget6_summary"] = {
            "summary": summary6f,
            "summary_equals_unconstrained": all(
                summary6f[k] == base6f[k]
                for k in ("legal_word_count", "goal_word_count", "P_UE_goal", "P_UH_goal", "P_US_goal")
            ),
        }
        cross_checks[f"{graph}_global_additive_budget_full_L5"] = {
            "summary_equals_unconstrained": global_budget[graph]["full_L5_budget5"][
                "summary_equals_unconstrained"
            ],
            "partition_equals_unconstrained": global_budget[graph][
                "full_L5_budget5"
            ]["partition_equals_unconstrained"],
            "P_UC_equals_unconstrained": global_budget[graph]["full_L5_budget5"][
                "P_UC_equals_unconstrained"
            ],
        }
    results["global_additive_budget_model"] = global_budget

    # ------------------------------------------------------------------
    # D2. Counterexample 1/6 vs 1/5: additive budget does not restrict
    # fixed-horizon P_UE/P_US to the feasible slice by conditioning.
    # ------------------------------------------------------------------
    ce_base = make_four_event_budget_world()
    ce_costs = dict(FOUR_EVENT_BUDGET_COSTS)
    ce_budget = FOUR_EVENT_BUDGET
    ce_horizon = FOUR_EVENT_HORIZON
    ce_budgeted_world = GlobalBudgetWorld(ce_base, ce_budget, ce_costs)
    ce_base_recs = legal_words_with_data(ce_base, ce_horizon)
    ce_budget_recs = legal_words_with_data(ce_budgeted_world, ce_horizon)

    def ce_word_cost(word: Tuple[str, ...]) -> int:
        return sum(ce_costs[a] for a in word)

    def ce_goal_state(states: Tuple[Any, ...]) -> bool:
        return ce_base.goal(states[-1])

    ce_feasible_recs = [
        r for r in ce_base_recs if ce_word_cost(r[0]) <= ce_budget
    ]
    ce_feasible_words = [r[0] for r in ce_feasible_recs]
    ce_target_feasible_recs = [
        r for r in ce_feasible_recs if ce_goal_state(r[1])
    ]
    ce_unrestricted_pue_all = sum(
        (r[2] for r in ce_base_recs if ce_goal_state(r[1])), Fraction(0)
    )
    ce_unrestricted_pus_all = sum(
        (r[3] for r in ce_base_recs if ce_goal_state(r[1])), Fraction(0)
    )
    ce_feasible_pue_mass = sum((r[2] for r in ce_feasible_recs), Fraction(0))
    ce_feasible_pus_mass = sum((r[3] for r in ce_feasible_recs), Fraction(0))
    ce_cond_pue_target = (
        sum((r[2] for r in ce_target_feasible_recs), Fraction(0))
        / ce_feasible_pue_mass
    )
    ce_cond_pus_target = (
        sum((r[3] for r in ce_target_feasible_recs), Fraction(0))
        / ce_feasible_pus_mass
    )
    ce_cond_puh_target = Fraction(
        len(ce_target_feasible_recs), len(ce_feasible_recs)
    )
    # Additive cost is trace/class invariant; group base words into operational
    # classes and split them into feasible/infeasible classes.
    ce_base_partition = class_partition(ce_base, ce_horizon, "operational")
    ce_classes: Dict[int, List[Tuple[str, ...]]] = defaultdict(list)
    for w, lab in ce_base_partition.items():
        ce_classes[lab].append(w)
    ce_feasible_class_labels: List[int] = []
    ce_goal_feasible_class_labels: List[int] = []
    for lab, ws in ce_classes.items():
        class_costs = {ce_word_cost(w) for w in ws}
        if len(class_costs) != 1:
            raise AssertionError("additive cost is not invariant on a trace class")
        if next(iter(class_costs)) <= ce_budget:
            ce_feasible_class_labels.append(lab)
            end = ce_base.initial
            for a in ws[0]:
                end = ce_base.apply(end, a)
                assert end is not None
            if ce_base.goal(end):
                ce_goal_feasible_class_labels.append(lab)
    ce_cond_puc_target = Fraction(
        len(ce_goal_feasible_class_labels), len(ce_feasible_class_labels)
    )
    ce_budget_summary = fixed_length_summary(ce_budgeted_world, ce_horizon)
    ce_budget_trace = trace_class_analysis(
        ce_budgeted_world, ce_horizon, "operational"
    )
    ce_base_trace = trace_class_analysis(ce_base, ce_horizon, "operational")
    ce_budget_word_set = {r[0] for r in ce_budget_recs}
    if ce_budget_word_set != set(ce_feasible_words):
        raise AssertionError("resource-legal words differ from feasible slice")
    ce_budget_weights_by_word = {
        "".join(w): fstr(pu) for w, _st, pu, _ps, _pr in ce_budget_recs
    }
    ce_cond_weights_by_word = {
        "".join(r[0]): fstr(r[2] / ce_feasible_pue_mass)
        for r in ce_feasible_recs
    }
    ce_cheap_first_weights = sorted(
        {
            ce_budget_weights_by_word["".join(w)]
            for w in ce_feasible_words
            if w[0] in ("a", "b")
        }
    )
    ce_expensive_first_weights = sorted(
        {
            ce_budget_weights_by_word["".join(w)]
            for w in ce_feasible_words
            if w[0] in ("c", "d")
        }
    )
    ce_cond_weight_values = sorted(
        {v for v in ce_cond_weights_by_word.values()}
    )
    if ce_unrestricted_pue_all != Fraction(1, 6):
        raise AssertionError("unrestricted target P_UE should be 1/6")
    if ce_cond_pue_target != Fraction(1, 5):
        raise AssertionError("conditioned unrestricted target P_UE should be 1/5")
    if ce_budget_summary["P_UE_goal"] != "1/6":
        raise AssertionError("budgeted target P_UE should be 1/6")
    if ce_budget_summary["P_US_goal"] != "1/6":
        raise AssertionError("budgeted target P_US should be 1/6")
    if ce_budget_summary["P_UH_goal"] != "1/5":
        raise AssertionError("budgeted target P_UH should be 1/5")
    if ce_budget_trace["P_UC_goal"] != "1/5":
        raise AssertionError("budgeted target P_UC should be 1/5")
    results["additive_budget_law_restriction_counterexample"] = {
        "id": "counterexample_1_6_vs_1_5_additive_budget_law_restriction",
        "name": "Counterexample 1/6 vs 1/5",
        "statement": (
            "Sequential additive-budget selection does not restrict fixed-horizon "
            "P_UE/P_US to the unrestricted law conditioned on the feasible slice: "
            "Counterexample 1/6 vs 1/5."
        ),
        "event_costs": dict(ce_costs),
        "budget": ce_budget,
        "horizon": ce_horizon,
        "target": "both cheap sites 0 and 1 active (events a and b)",
        "unrestricted": {
            "legal_word_count": len(ce_base_recs),
            "target_word_count": sum(
                1 for r in ce_base_recs if ce_goal_state(r[1])
            ),
            "target_probability_P_UE": fstr(ce_unrestricted_pue_all),
            "target_probability_P_US": fstr(ce_unrestricted_pus_all),
            "target_probability_P_UH": ce_base_trace["P_UH_goal"],
            "target_probability_P_UC": ce_base_trace["P_UC_goal"],
            "trace_class_count": ce_base_trace["trace_class_count"],
            "target_trace_class_count": ce_base_trace["goal_trace_class_count"],
        },
        "feasible_slice": {
            "feasible_word_count": len(ce_feasible_recs),
            "feasible_target_word_count": len(ce_target_feasible_recs),
            "unrestricted_P_UE_mass_on_feasible_slice": fstr(
                ce_feasible_pue_mass
            ),
            "unrestricted_P_US_mass_on_feasible_slice": fstr(
                ce_feasible_pus_mass
            ),
            "feasible_trace_class_count": len(ce_feasible_class_labels),
            "feasible_target_trace_class_count": len(
                ce_goal_feasible_class_labels
            ),
            "conditioned_target_probability_P_UE": fstr(ce_cond_pue_target),
            "conditioned_target_probability_P_US": fstr(ce_cond_pus_target),
            "conditioned_target_probability_P_UH": fstr(ce_cond_puh_target),
            "conditioned_target_probability_P_UC": fstr(ce_cond_puc_target),
        },
        "budgeted_sequential": {
            "legal_word_count": ce_budget_summary["legal_word_count"],
            "target_word_count": ce_budget_summary["goal_word_count"],
            "target_probability_P_UE": ce_budget_summary["P_UE_goal"],
            "target_probability_P_US": ce_budget_summary["P_US_goal"],
            "target_probability_P_UH": ce_budget_summary["P_UH_goal"],
            "target_probability_P_UC": ce_budget_trace["P_UC_goal"],
            "trace_class_count": ce_budget_trace["trace_class_count"],
            "target_trace_class_count": ce_budget_trace[
                "goal_trace_class_count"
            ],
            "summary": ce_budget_summary,
            "trace_operational": compact_trace(ce_budget_trace),
        },
        "comparison": {
            "budgeted_P_UE_minus_conditioned_unrestricted_P_UE": fstr(
                Fraction(ce_budget_summary["P_UE_goal"])
                - ce_cond_pue_target
            ),
            "budgeted_P_UE_equals_conditioned_unrestricted_P_UE": (
                ce_budget_summary["P_UE_goal"] == fstr(ce_cond_pue_target)
            ),
            "budgeted_P_US_equals_conditioned_unrestricted_P_US": (
                ce_budget_summary["P_US_goal"] == fstr(ce_cond_pus_target)
            ),
            "budgeted_P_UH_equals_conditioned_unrestricted_P_UH": (
                ce_budget_summary["P_UH_goal"] == fstr(ce_cond_puh_target)
            ),
            "budgeted_P_UC_equals_conditioned_unrestricted_P_UC": (
                ce_budget_trace["P_UC_goal"] == fstr(ce_cond_puc_target)
            ),
        },
        "word_weight_mechanism": {
            "budgeted_word_weights_P_UE": ce_budget_weights_by_word,
            "conditioned_unrestricted_word_weights_P_UE": ce_cond_weights_by_word,
            "cheap_first_budgeted_weight": ce_cheap_first_weights,
            "expensive_first_budgeted_weight": ce_expensive_first_weights,
            "conditioned_unrestricted_weight_values": ce_cond_weight_values,
            "explanation": (
                "After an expensive first event (cost 2), remaining budget 1 "
                "leaves exactly the two cheap events affordable, so the "
                "sequential law re-normalises over 2 rather than 3 enabled "
                "events: expensive-first feasible words get 1/4*1/2=1/8 while "
                "cheap-first words get 1/4*1/3=1/12. Conditioning the "
                "unrestricted law on the feasible slice would give every "
                "feasible word (1/12)/(5/6)=1/10 instead."
            ),
        },
    }

    # ------------------------------------------------------------------
    # D3. Counterexample 1/2 vs 1/2: a change in the affordable set is not
    # sufficient to change the conditioned scheduling law.  Four actions
    # a,b (mutually exclusive root) and c,d (continuations); costs 1,1,1,2;
    # budget 2; horizon 2.  Affordability removes d from each branch (after a
    # or b only c is affordable), yet budgeted and conditioned laws both put
    # probability 1/2 on each remaining word ac, bc.
    # ------------------------------------------------------------------
    ce2_base = make_affordable_branch_world()
    ce2_costs = dict(AFFORDABLE_BRANCH_COSTS)
    ce2_budget = AFFORDABLE_BRANCH_BUDGET
    ce2_horizon = AFFORDABLE_BRANCH_HORIZON
    ce2_budgeted = GlobalBudgetWorld(ce2_base, ce2_budget, ce2_costs)
    ce2_base_recs = legal_words_with_data(ce2_base, ce2_horizon)
    ce2_budget_recs = legal_words_with_data(ce2_budgeted, ce2_horizon)

    def ce2_word_cost(word: Tuple[str, ...]) -> int:
        return sum(ce2_costs[a] for a in word)

    def ce2_goal_state(states: Tuple[Any, ...]) -> bool:
        return ce2_base.goal(states[-1])

    def ce2_budget_goal_state(states: Tuple[Any, ...]) -> bool:
        return ce2_budgeted.goal(states[-1])

    ce2_feasible_recs = [
        r for r in ce2_base_recs if ce2_word_cost(r[0]) <= ce2_budget
    ]
    ce2_feasible_words = [r[0] for r in ce2_feasible_recs]
    ce2_budget_words = [r[0] for r in ce2_budget_recs]
    if {tuple(w) for w in ce2_budget_words} != {tuple(w) for w in ce2_feasible_words}:
        raise AssertionError("resource-legal words differ from feasible slice")
    ce2_unrestricted_word_weights = {
        "".join(w): fstr(pu) for w, _st, pu, _ps, _pr in ce2_base_recs
    }
    ce2_budget_word_weights = {
        "".join(w): fstr(pu) for w, _st, pu, _ps, _pr in ce2_budget_recs
    }
    ce2_feasible_pue_mass = sum(
        (r[2] for r in ce2_feasible_recs), Fraction(0)
    )
    ce2_cond_word_weights = {
        "".join(r[0]): fstr(r[2] / ce2_feasible_pue_mass)
        for r in ce2_feasible_recs
    }
    ce2_budget_pue = sum(
        (r[2] for r in ce2_budget_recs if ce2_budget_goal_state(r[1])), Fraction(0)
    )
    ce2_cond_pue = sum(
        (r[2] for r in ce2_feasible_recs if ce2_goal_state(r[1])), Fraction(0)
    ) / ce2_feasible_pue_mass
    ce2_budget_summary = fixed_length_summary(ce2_budgeted, ce2_horizon)
    ce2_base_summary = fixed_length_summary(ce2_base, ce2_horizon)
    ce2_tv = sum(
        (
            abs(Fraction(ce2_budget_word_weights[w]) - Fraction(ce2_cond_word_weights[w]))
            for w in ce2_cond_word_weights
        ),
        Fraction(0),
    ) / 2
    ce2_branch_enabled: Dict[str, Any] = {}
    for root in ("a", "b"):
        base_state = ce2_base.apply(ce2_base.initial, root)
        budget_state = ce2_budgeted.apply(ce2_budgeted.initial, root)
        if base_state is None or budget_state is None:
            raise AssertionError("root action must be legal in both worlds")
        base_enabled = list(ce2_base.enabled(base_state))
        budget_enabled = list(ce2_budgeted.enabled(budget_state))
        if base_enabled != ["c", "d"] or budget_enabled != ["c"]:
            raise AssertionError("branch affordability pattern mismatch")
        remaining = budget_state[1]
        ce2_branch_enabled[root] = {
            "remaining_budget": remaining,
            "unrestricted_enabled": base_enabled,
            "budgeted_affordable_enabled": budget_enabled,
            "removed_continuations": sorted(set(base_enabled) - set(budget_enabled)),
            "affordable_set_changed": set(base_enabled) != set(budget_enabled),
        }
    if ce2_budget_word_weights != {"ac": "1/2", "bc": "1/2"}:
        raise AssertionError("budgeted 1/2 vs 1/2 weights mismatch")
    if ce2_cond_word_weights != {"ac": "1/2", "bc": "1/2"}:
        raise AssertionError("conditioned 1/2 vs 1/2 weights mismatch")
    if ce2_unrestricted_word_weights != {
        "ac": "1/4",
        "ad": "1/4",
        "bc": "1/4",
        "bd": "1/4",
    }:
        raise AssertionError("unrestricted 1/4 weights mismatch")
    if ce2_budget_summary["P_UE_goal"] != "1" or ce2_cond_pue != Fraction(1):
        raise AssertionError("conditional and budgeted scalar goal probabilities should both be 1")
    if ce2_tv != Fraction(0):
        raise AssertionError("budgeted and conditioned laws should coincide exactly")
    results["affordable_set_change_law_equality_counterexample"] = {
        "id": "counterexample_1_2_vs_1_2_affordable_set_change_not_sufficient",
        "name": "Counterexample 1/2 vs 1/2",
        "statement": (
            "A change in the affordable enabled set along feasible prefixes is "
            "necessary for a discrepancy but not sufficient to make the "
            "sequential budgeted P_UE/P_US differ from the unrestricted law "
            "conditioned on the feasible slice: Counterexample 1/2 vs 1/2."
        ),
        "event_costs": dict(ce2_costs),
        "budget": ce2_budget,
        "horizon": ce2_horizon,
        "goal": "site 1 active (continuation c fired); per-word law is load-bearing",
        "unrestricted": {
            "legal_word_count": ce2_base_summary["legal_word_count"],
            "word_weights_P_UE": ce2_unrestricted_word_weights,
            "word_weights_P_US": {
                "".join(w): fstr(ps)
                for w, _st, _pu, ps, _pr in ce2_base_recs
            },
            "goal_probability_P_UE": ce2_base_summary["P_UE_goal"],
        },
        "feasible_slice": {
            "feasible_word_count": len(ce2_feasible_recs),
            "feasible_words": ["".join(w) for w in ce2_feasible_words],
            "unrestricted_P_UE_mass_on_feasible_slice": fstr(ce2_feasible_pue_mass),
            "conditioned_word_weights_P_UE": ce2_cond_word_weights,
            "conditioned_goal_probability_P_UE": fstr(ce2_cond_pue),
        },
        "budgeted_sequential": {
            "legal_word_count": ce2_budget_summary["legal_word_count"],
            "word_weights_P_UE": ce2_budget_word_weights,
            "word_weights_P_US": {
                "".join(w): fstr(ps)
                for w, _st, _pu, ps, _pr in ce2_budget_recs
            },
            "goal_probability_P_UE": ce2_budget_summary["P_UE_goal"],
            "goal_probability_P_US": ce2_budget_summary["P_US_goal"],
            "goal_probability_P_UH": ce2_budget_summary["P_UH_goal"],
        },
        "branch_affordability": {
            root: ce2_branch_enabled[root] for root in ("a", "b")
        },
        "comparison": {
            "affordable_set_changed_on_every_branch": all(
                ce2_branch_enabled[root]["affordable_set_changed"]
                for root in ("a", "b")
            ),
            "budgeted_P_UE_equals_conditioned_unrestricted_P_UE": (
                ce2_budget_pue == ce2_cond_pue
            ),
            "budgeted_word_weights_equal_conditioned_word_weights": (
                ce2_budget_word_weights == ce2_cond_word_weights
            ),
            "TV_budgeted_vs_conditioned_word_law": fstr(ce2_tv),
            "renormalisation_ratios_rho_word": {
                "ac": "2",
                "bc": "2",
            },
            "feasible_unrestricted_mass_Z_R": fstr(ce2_feasible_pue_mass),
        },
        "qualification": (
            "For a feasible word w, budgeted P_UE(w) = prod_t 1/|A(s_t,r_t)| "
            "and conditioned unrestricted P_UE(w) = (prod_t 1/|E(s_t)|)/Z_R, "
            "so equality for every feasible word holds iff the ratio "
            "rho(w) = prod_t |E(s_t)|/|A(s_t,r_t)| is constant over feasible "
            "words (and then equals 1/Z_R). An affordable-set change makes "
            "rho(w)>1 on some word but can still be constant: here rho(ac)=" 
            "rho(bc)=2 and Z_R=1/2, so both laws assign 1/2 to ac and bc. "
            "Counterexample 1/6 vs 1/5 has nonconstant rho (1 vs 3/2), which "
            "is why its conditioned law differs."
        ),
    }

    # ------------------------------------------------------------------
    # E. Serialised single-active-site priority scheduler
    # ------------------------------------------------------------------
    priority: Dict[str, Any] = {}
    for graph in ("path", "cycle"):
        priority[graph] = {}
        w_g = growth[graph]
        ps_g = PrioritySerialWorld(base[graph], [a for a in base[graph].actions() if not a.startswith("disrupt_")])
        for L in (5, 6):
            summary = fixed_length_summary(ps_g, L)
            trs = trace_pair(ps_g, L)
            label = f"{graph}_priority_growth_L{L}"
            priority[graph][f"growth_L{L}"] = {
                "summary": summary,
                "traces": trs,
                "selection_accounting": selection_accounting(
                    summary, trs["operational"]
                ),
            }
            selection_rows[label] = priority[graph][f"growth_L{L}"][
                "selection_accounting"
            ]
            hit_mixed[label] = trs["operational"][
                "classes_with_mixed_ever_hit_status"
            ]
        # Full actions: initial active site is 0 with disrupt_0 always enabled -> trap
        ps_f = PrioritySerialWorld(base[graph], list(base[graph].actions()))
        trap_steps = []
        st = ps_f.initial
        for step in range(4):
            en = ps_f.enabled(st)
            trap_steps.append(
                {
                    "step": step,
                    "state": list(st),
                    "active_site": ps_f.active_site(st),
                    "enabled_actions": list(en),
                    "goal": ps_f.goal(st),
                }
            )
            if not en:
                break
            st = ps_f.apply(st, en[0])
        summary_f5 = fixed_length_summary(ps_f, 5)
        summary_f6 = fixed_length_summary(ps_f, 6)
        tr_f6 = trace_class_analysis(ps_f, 6, "operational")
        priority[graph]["full_actions"] = {
            "trap_trace": trap_steps,
            "growth_actions_initial_enabled": list(ps_g.enabled(ps_g.initial)),
            "full_L5_summary": summary_f5,
            "full_L6_summary": summary_f6,
            "full_L6_trace_operational": compact_trace(tr_f6),
        }
        cross_checks[f"{graph}_priority_serial_trap"] = {
            "full_actions_goal_legal_words_L5": summary_f5["goal_word_count"],
            "full_actions_goal_legal_words_L6": summary_f6["goal_word_count"],
            "full_actions_legal_words_L6": summary_f6["legal_word_count"],
            "full_L6_class_count": tr_f6["trace_class_count"],
            "growth_L6_class_sizes_all_singleton": (
                priority[graph]["growth_L6"]["traces"]["operational"][
                    "class_size_histogram"
                ]
                == {1: priority[graph]["growth_L6"]["traces"]["operational"]["legal_word_count"]}
            ),
        }
    results["priority_serial_model"] = priority

    # ------------------------------------------------------------------
    # F. Abstract negative cases (SB0 enabling vacuity; non-additive resource)
    # ------------------------------------------------------------------
    abstract: Dict[str, Any] = {}
    sb0 = make_enabling_vacuity_world()
    sb0_l2 = legal_words(sb0, 2)
    # Naive global relation: commute at every co-enabled reachable state.
    reach = []
    q = deque([sb0.initial])
    seen = {sb0.initial}
    while q:
        s = q.popleft()
        reach.append(s)
        for a in sb0.actions():
            nxt = sb0.apply(s, a)
            if nxt is not None and nxt not in seen:
                seen.add(nxt)
                q.append(nxt)
    co_enabled = [
        s
        for s in reach
        if "a" in sb0.enabled(s) and "b" in sb0.enabled(s)
    ]
    sb0_tr = trace_class_analysis(sb0, 2, "operational")
    abstract["SB0_enabling_vacuity"] = {
        "initial_state": list(sb0.initial),
        "reachable_states": [list(s) for s in reach],
        "legal_length2_words": [list(w) for w, _ in sb0_l2],
        "ab_legal": ("a", "b") in {w for w, _ in sb0_l2},
        "ba_legal": ("b", "a") in {w for w, _ in sb0_l2},
        "co_enabled_states_for_ab": [list(s) for s in co_enabled],
        "naive_global_relation_marks_ab_independent_vacuously": len(co_enabled) == 0,
        "local_operational_independence_at_0": operational_independent(
            sb0, sb0.initial, "a", "b"
        ),
        "operational_trace_class_count_length2": sb0_tr["trace_class_count"],
        "shared_core_reference": {
            "ab_legal": True,
            "ba_legal": False,
            "naive_global_relation_vacuous_pair": ["a", "b"],
            "local_independence_at_0": False,
            "trace_class_count_length_2": 1,
        },
    }

    two_site: Dict[str, Any] = {}
    for res in (None, "additive", "nonadditive"):
        w2 = TwoSiteBitWorld(res)
        recs = legal_words_with_data(w2, 2)
        tr2 = trace_class_analysis(w2, 2, "operational")
        two_site["no_resource" if res is None else res] = {
            "legal_length2_words": [list(w) for w, _st, _pu, _ps, _pr in recs],
            "endpoints": [repr(st[-1]) for _w, st, _pu, _ps, _pr in recs],
            "operational_trace_class_count": tr2["trace_class_count"],
            "class_size_histogram": tr2["class_size_histogram"],
            "operational_diamond_swap_checks": tr2["operational_diamond_swap_checks"],
            "P_UC_goal": tr2["P_UC_goal"],
            "P_UH_goal": tr2["P_UH_goal"],
            "P_UE_goal": tr2["P_UE_goal"],
        }
    abstract["two_site_bit_resource_dynamics"] = two_site
    results["abstract_negative_cases"] = abstract

    # Shared-benchmark crosswalk (read-only public reference values from
    # experiments/spontaneous_organization/round2/common/verification_core.py)
    p5 = baseline_growth["path"]["L5"]["summary"]
    p6 = baseline_growth["path"]["L6"]["summary"]
    c5 = baseline_growth["cycle"]["L5"]["summary"]
    c6 = baseline_growth["cycle"]["L6"]["summary"]
    path_min = bfs_goal_and_reach(growth["path"])["min_events_to_goal"]
    cycle_min = bfs_goal_and_reach(growth["cycle"])["min_events_to_goal"]
    path_term = terminal_histories(growth["path"], max_length=10)
    cycle_term = terminal_histories(growth["cycle"], max_length=10)
    sb1_actual = {
        "path6_min_events_to_goal": path_min,
        "path6_L5_goal_over_legal_words": f"{p5['goal_word_count']}/{p5['legal_word_count']}",
        "path6_L5_uniform_enabled_event_goal_probability": p5["P_UE_goal"],
        "path6_L6_goal_over_legal_words": f"{p6['goal_word_count']}/{p6['legal_word_count']}",
        "path6_L6_uniform_enabled_event_goal_probability": p6["P_UE_goal"],
        "path6_L6_terminal_words": len(path_term),
        "cycle6_min_events_to_goal": cycle_min,
        "cycle6_L5_goal_over_legal_words": f"{c5['goal_word_count']}/{c5['legal_word_count']}",
        "cycle6_L5_uniform_enabled_event_goal_probability": c5["P_UE_goal"],
        "cycle6_L6_word_uniform_goal_probability": c6["P_UH_goal"],
        "cycle6_L6_uniform_enabled_event_goal_probability": c6["P_UE_goal"],
    }
    sb1_reference = {
        "path6_min_events_to_goal": 5,
        "path6_L5_goal_over_legal_words": "10/80",
        "path6_L5_uniform_enabled_event_goal_probability": "1/8",
        "path6_L6_goal_over_legal_words": "35/160",
        "path6_L6_uniform_enabled_event_goal_probability": "7/32",
        "path6_L6_terminal_words": 160,
        "cycle6_min_events_to_goal": 5,
        "cycle6_L5_goal_over_legal_words": "26/256",
        "cycle6_L5_uniform_enabled_event_goal_probability": "13/128",
        "cycle6_L6_word_uniform_goal_probability": "53/156",
        "cycle6_L6_uniform_enabled_event_goal_probability": "11/32",
    }
    results["shared_benchmark_crosswalk"] = {
        "SB0_enabling_vacuity": {
            "reference": abstract["SB0_enabling_vacuity"]["shared_core_reference"],
            "computed": {
                "ab_legal": abstract["SB0_enabling_vacuity"]["ab_legal"],
                "ba_legal": abstract["SB0_enabling_vacuity"]["ba_legal"],
                "naive_global_relation_vacuous_pair": ["a", "b"],
                "local_independence_at_0": abstract["SB0_enabling_vacuity"]["local_operational_independence_at_0"],
                "trace_class_count_length_2": abstract["SB0_enabling_vacuity"]["operational_trace_class_count_length2"],
            },
            "all_reference_fields_matched": all(
                abstract["SB0_enabling_vacuity"]["shared_core_reference"][k] == v
                for k, v in {
                    "ab_legal": abstract["SB0_enabling_vacuity"]["ab_legal"],
                    "ba_legal": abstract["SB0_enabling_vacuity"]["ba_legal"],
                    "naive_global_relation_vacuous_pair": ["a", "b"],
                    "local_independence_at_0": abstract["SB0_enabling_vacuity"]["local_operational_independence_at_0"],
                    "trace_class_count_length_2": abstract["SB0_enabling_vacuity"]["operational_trace_class_count_length2"],
                }.items()
            ),
        },
        "SB1_stage1_path6_cycle6": {
            "reference": sb1_reference,
            "computed": sb1_actual,
            "all_reference_fields_matched": sb1_actual == sb1_reference,
        },
        "note": "SB4_h1_two_role_turnover is in the shared lane-E benchmark subset but is outside this E3 resource-scheduling prototype scope and was not recomputed here.",
    }

    # ------------------------------------------------------------------
    # G. Cross-checks, theorem checks, negative-case register
    # ------------------------------------------------------------------
    # refinement checks for every scenario where both trace modes were computed
    refinement_summary: Dict[str, Any] = {}
    for graph in ("path", "cycle"):
        for L in (5, 6):
            key = f"{graph}_growth_L{L}"
            refinement_summary[key] = baseline_growth[graph][f"L{L}"]["refinement"]
            key2 = f"{graph}_LB1_full_L{L}"
            refinement_summary[key2] = local_budget[graph][f"full_L{L}"][
                "refinement"
            ]
    for graph in ("path", "cycle"):
        refinement_summary[f"{graph}_full_L5"] = baseline_full[graph]["L5"][
            "refinement"
        ]

    # all static-independence adjacent pairs verified operational, 0 failures
    static_indep_failures = {}
    static_indep_verified = {}
    contextual = {}
    for graph in ("path", "cycle"):
        tr = baseline_growth[graph]["L6"]["traces"]["operational"]
        static_indep_failures[f"{graph}_growth_L6"] = tr["static_indep_failures"]
        static_indep_verified[f"{graph}_growth_L6"] = tr[
            "static_indep_verified_operational"
        ]
        contextual[f"{graph}_growth_L6"] = tr[
            "contextual_commutations_operational_not_footprint"
        ]
        tr = baseline_growth[graph]["L5"]["traces"]["operational"]
        static_indep_failures[f"{graph}_growth_L5"] = tr["static_indep_failures"]
        static_indep_verified[f"{graph}_growth_L5"] = tr[
            "static_indep_verified_operational"
        ]
        contextual[f"{graph}_growth_L5"] = tr[
            "contextual_commutations_operational_not_footprint"
        ]
        tr = baseline_full[graph]["L5"]["traces"]["operational"]
        static_indep_failures[f"{graph}_full_L5"] = tr["static_indep_failures"]
        static_indep_verified[f"{graph}_full_L5"] = tr[
            "static_indep_verified_operational"
        ]
        contextual[f"{graph}_full_L5"] = tr[
            "contextual_commutations_operational_not_footprint"
        ]

    # global budget equality checks
    global_checks = {}
    for graph in ("path", "cycle"):
        global_checks[graph] = {
            "growth_L6": cross_checks[f"{graph}_global_additive_budget_growth_L6"],
            "full_L5": cross_checks[f"{graph}_global_additive_budget_full_L5"],
            "full_L6_summary": global_budget[graph]["full_L6_budget6_summary"],
        }

    results["cross_checks"] = {
        "refinement_footprint_refines_operational": refinement_summary,
        "static_independence_verified_operational": static_indep_verified,
        "static_independence_failures": static_indep_failures,
        "contextual_commutations_operational_not_footprint": contextual,
        "global_additive_budget_equalities": global_checks,
        "hit_mixed_ever_hit_class_counts": hit_mixed,
        "individual_checks": dict(cross_checks),
        "notes": {
            "static_independence_relation": (
                "static read/write footprint independence (write(a)!=write(b), "
                "write(a) not in reads(b), write(b) not in reads(a)); every "
                "adjacent statically independent pair occurring in a legal word "
                "was checked to be an operational diamond (0 failures)."
            ),
            "operational_relation": (
                "two adjacent event occurrences are independent iff both orders "
                "are defined at the actual prefix state and reach the same state; "
                "classes are the transitive closure of adjacent operational "
                "diamonds over legal fixed-length words."
            ),
            "ever_hit_mixed_warning": (
                "operational causal classes preserve endpoint and final goal, but "
                "not ever-hit status; classes_with_mixed_ever_hit_status counts "
                "classes whose linearizations differ on whether some prefix "
                "reached the goal (full-action L6 only listed scenarios)."
            ),
            "additive_budget_scope": (
                "Global-budget calibration scenarios have unit cost and budget "
                "equal to the fixed horizon, so every fixed-length word is "
                "feasible; their equal summaries/partitions confirm operational "
                "class and P_UC preservation but do not test heterogeneous-cost "
                "restriction of P_UE/P_US. Counterexample 1/6 vs 1/5 in "
                "additive_budget_law_restriction_counterexample refutes the "
                "general restriction claim; P_UE/P_US are not restrictions, "
                "while P_UH/P_UC are conditioned restrictions on the feasible "
                "slice. An affordable-set change is necessary for a P_UE/P_US "
                "discrepancy but not sufficient: Counterexample 1/2 vs 1/2 in "
                "affordable_set_change_law_equality_counterexample has "
                "affordability change (d removed from each branch) while "
                "rho(w)=2 is constant on the feasible words, so both laws assign "
                "1/2 to ac and bc. Equality holds iff rho(w)="
                "prod_t |E_t|/|A_t| is constant over feasible words."
            ),
        },
    }

    results["selection_accounting"] = selection_rows

    # Negative/positive thesis checks (exact witnesses)
    results["claims_witnesses"] = {
        "theorem_additive_budget_preserves_operational_classes": {
            "qualified_claim": (
                "On the feasible slice, additive order-independent costs preserve "
                "operational causal classes, endpoints and remaining budget, and "
                "P_UH/P_UC equal the unrestricted laws conditioned on that slice. "
                "P_UE/P_US are NOT preserved by restriction in general: see "
                "Counterexample 1/6 vs 1/5. An affordable-set change is "
                "necessary but not sufficient for a discrepancy; equality holds "
                "iff rho(w)=prod_t |E_t|/|A_t| is constant over feasible words, "
                "as in Counterexample 1/2 vs 1/2. Round3Lean formalises only the "
                "narrower feasibility/endpoint/cost/remaining-budget quotient "
                "core."
            ),
            "evidence": [
                "cycle_growth_L6_budget6: partition digest equal, P_UC equal",
                "path_full_L5_budget5: partition digest equal, P_UC equal",
                "two_site_bit_resource_dynamics.additive: one class of size 2 equal to no_resource",
            ],
            "exact_checks": {
                "cycle_growth_L6": cross_checks.get(
                    "cycle_global_additive_budget_growth_L6"
                ),
                "path_full_L5": cross_checks.get(
                    "path_global_additive_budget_full_L5"
                ),
                "two_site_additive_class_count": two_site["additive"][
                    "operational_trace_class_count"
                ],
                "no_resource_class_count": two_site["no_resource"][
                    "operational_trace_class_count"
                ],
            },
        },
        "counterexample_1_6_vs_1_5_additive_budget_does_not_restrict_selection_laws": {
            "name": "Counterexample 1/6 vs 1/5",
            "budgeted_P_UE_target": results[
                "additive_budget_law_restriction_counterexample"
            ]["budgeted_sequential"]["target_probability_P_UE"],
            "conditioned_unrestricted_P_UE_target": results[
                "additive_budget_law_restriction_counterexample"
            ]["feasible_slice"]["conditioned_target_probability_P_UE"],
            "budgeted_P_US_target": results[
                "additive_budget_law_restriction_counterexample"
            ]["budgeted_sequential"]["target_probability_P_US"],
            "conditioned_unrestricted_P_US_target": results[
                "additive_budget_law_restriction_counterexample"
            ]["feasible_slice"]["conditioned_target_probability_P_US"],
            "budgeted_P_UH_equals_conditioned": results[
                "additive_budget_law_restriction_counterexample"
            ]["comparison"][
                "budgeted_P_UH_equals_conditioned_unrestricted_P_UH"
            ],
            "budgeted_P_UC_equals_conditioned": results[
                "additive_budget_law_restriction_counterexample"
            ]["comparison"][
                "budgeted_P_UC_equals_conditioned_unrestricted_P_UC"
            ],
            "counterexample_statement": (
                "Counterexample 1/6 vs 1/5: sequential budgeted P_UE=1/6 != "
                "1/5=unrestricted P_UE conditioned on feasible slice."
            ),
        },
        "counterexample_1_2_vs_1_2_affordable_set_change_not_sufficient": {
            "name": "Counterexample 1/2 vs 1/2",
            "affordable_set_changed_on_every_branch": results[
                "affordable_set_change_law_equality_counterexample"
            ]["comparison"]["affordable_set_changed_on_every_branch"],
            "budgeted_word_weights_P_UE": results[
                "affordable_set_change_law_equality_counterexample"
            ]["budgeted_sequential"]["word_weights_P_UE"],
            "conditioned_word_weights_P_UE": results[
                "affordable_set_change_law_equality_counterexample"
            ]["feasible_slice"]["conditioned_word_weights_P_UE"],
            "budgeted_P_UE_equals_conditioned_unrestricted_P_UE": results[
                "affordable_set_change_law_equality_counterexample"
            ]["comparison"][
                "budgeted_P_UE_equals_conditioned_unrestricted_P_UE"
            ],
            "TV_budgeted_vs_conditioned_word_law": results[
                "affordable_set_change_law_equality_counterexample"
            ]["comparison"]["TV_budgeted_vs_conditioned_word_law"],
            "counterexample_statement": (
                "Counterexample 1/2 vs 1/2: affordability removes d from each "
                "branch yet budgeted and conditioned laws both assign 1/2 each "
                "to ac and bc; affordable-set change is not sufficient."
            ),
        },
        "counterexample_nonadditive_resource_splits_class": {
            "no_resource": two_site["no_resource"],
            "nonadditive": two_site["nonadditive"],
        },
        "counterexample_serialisation_collapses_classes_and_traps": {
            "path": cross_checks.get("path_priority_serial_trap"),
            "cycle": cross_checks.get("cycle_priority_serial_trap"),
            "priority_growth_L6": {
                graph: priority[graph]["growth_L6"]["traces"]["operational"][
                    "class_size_histogram"
                ]
                for graph in ("path", "cycle")
            },
        },
        "counterexample_local_budget_raises_goal_probability": {
            graph: {
                f"L{L}": local_budget[graph][f"full_L{L}"][
                    "comparison_to_unconstrained"
                ]
                for L in (5, 6)
            }
            for graph in ("path", "cycle")
        },
        "negative_control_local_budget1_vacuous_on_disruption_free_growth": {
            graph: cross_checks[f"{graph}_local_budget1_growth_unchanged"]
            for graph in ("path", "cycle")
        },
        "counterexample_total_budget_not_sufficient": {
            graph: local_budget[graph]["zero_site_uniform_total_budget"]
            for graph in ("path", "cycle")
        },
        "counterexample_class_count_relation_dependent": {
            "cycle_growth_L6_operational_vs_footprint": {
                "operational": baseline_growth["cycle"]["L6"]["traces"][
                    "operational"
                ],
                "footprint": baseline_growth["cycle"]["L6"]["traces"]["footprint"],
                "refinement": baseline_growth["cycle"]["L6"]["refinement"],
            },
            "path_full_L5_operational_vs_footprint": {
                "operational_classes": baseline_full["path"]["L5"]["traces"][
                    "operational"
                ]["trace_class_count"],
                "footprint_classes": baseline_full["path"]["L5"]["traces"][
                    "footprint"
                ]["trace_class_count"],
                "P_UC_operational": baseline_full["path"]["L5"]["traces"][
                    "operational"
                ]["P_UC_goal"],
                "P_UC_footprint": baseline_full["path"]["L5"]["traces"][
                    "footprint"
                ]["P_UC_goal"],
            },
        },
    }

    results["runtime_seconds_approx"] = round(time.time() - t_start, 2)
    out_path = HERE / "data" / "e3_results.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(results, indent=2, sort_keys=False) + "\n")
    print(f"wrote {out_path} ({out_path.stat().st_size} bytes) in {results['runtime_seconds_approx']}s")

    # concise console summary
    for graph in ("path", "cycle"):
        print(f"== {graph} ==")
        for L in (5, 6):
            tr = baseline_growth[graph][f"L{L}"]["traces"]["operational"]
            print(
                f" growth L{L}: words={tr['legal_word_count']} goal={tr['goal_word_count']} "
                f"classes={tr['trace_class_count']} goalclasses={tr['goal_trace_class_count']} "
                f"P_UE={tr['P_UE_goal']} P_US={tr['P_US_goal']} P_UH={tr['P_UH_goal']} P_UC={tr['P_UC_goal']}"
            )
        for L in (5, 6):
            s = baseline_full[graph][f"L{L}"]["summary"]
            tr = baseline_full[graph][f"L{L}"]["traces"]["operational"]
            print(
                f" full L{L}: words={s['legal_word_count']} goal={s['goal_word_count']} "
                f"P_UE={s['P_UE_goal']} P_US={s['P_US_goal']} P_UH={s['P_UH_goal']} "
                f"classes={tr['trace_class_count']} P_UC={tr['P_UC_goal']} "
                f"hit_mixed={tr['classes_with_mixed_ever_hit_status']}"
            )
        for L in (5, 6):
            s = local_budget[graph][f"full_L{L}"]["summary"]
            tr = local_budget[graph][f"full_L{L}"]["traces"]["operational"]
            print(
                f" LB1 full L{L}: words={s['legal_word_count']} goal={s['goal_word_count']} "
                f"P_UE={s['P_UE_goal']} P_US={s['P_US_goal']} P_UH={s['P_UH_goal']} "
                f"classes={tr['trace_class_count']} P_UC={tr['P_UC_goal']}"
            )
        print(" zero-site fatal:", local_budget[graph]["zero_site_uniform_total_budget"]["fatal_sites"])
        print(" priority growth L6:", priority[graph]["growth_L6"]["summary"])
        print(" global checks:", cross_checks[f"{graph}_global_additive_budget_growth_L6"], cross_checks[f"{graph}_global_additive_budget_full_L5"])
    print("abstract two-site:", {k: v["operational_trace_class_count"] for k, v in two_site.items()})


if __name__ == "__main__":
    main()
