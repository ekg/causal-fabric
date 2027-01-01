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
    alone is not sufficient: Counterexample 1/2 vs 1/2; event-count and
    site-count ratio constancy omits within-site P_US selection: exact
    Counterexample site branching; constant ratio with early termination mass
    separates raw from normalized sequential weights: exact Counterexample
    early termination; restricted path6 horizon/budget-5 world separates raw
    unrestricted P^raw_UE (1/6) and normalized conditional P^cond_UE (1/3)
    with Q=Z=1/2 and rho=1: Counterexample C14), serialisation collapsing
    classes and trapping on no-op disrupts, non-additive resource updates
    splitting classes, single-site budget deficits with equal total budget but
    unequal viability;
  * selection-information (UE sandwich) accounting for every goal-bearing
    scenario, including all five counterexample worlds, computed from the
    normalized sequential fixed-horizon probabilities q^norm_UE(w)=q_UE(w)/Q_UE
    (I(w)=-log2 q^norm_UE(w), b_min=min 1/q^norm_UE(w)=Q_UE*B^seq_min, where
    B^seq=prod_t |A|); C13 and C14 record why the raw prefix branch product
    alone can exceed N_G while normalized b_min satisfies the bound.

Law conventions (README 1.1, Theorem 1(4), Theorem 3): raw unrestricted
per-word weights are P^raw_UE(w)=prod_t 1/|E_t| and P^raw_US(w)=prod_t
1/(|S_t|*|E_{e_t,t}|) with feasible-slice masses Z_UE, Z_US on H_L^R; Z_L is
the unrestricted raw mass over the feasible horizon-L slice = probability an
unrestricted local-clock run reaches horizon L AND stays within budget at
every prefix (reaches horizon within budget), NOT the bare horizon-reaching
probability and NOT the budgeted completion mass Q_L.  P^cond=P^raw/Z are the
normalized conditional unrestricted laws (conditioning on within-budget
horizon membership).  Raw sequential budgeted weights q_UE(w)=prod_t 1/|A_t|
and q_US(w)=prod_t 1/(|S_A_t|*|A_{e_t,t}|) have budgeted completion masses
Q_UE, Q_US (probability budgeted local selection takes all L steps without
early termination) and normalized sequential fixed-horizon laws q^norm=q/Q.
Z_L and Q_L refer to different laws and different events and need not be
equal (C10: base horizon mass 1, Z=5/6, Q=1; C13: Z=1/3, Q=2/3; C14:
base horizon mass = Z = Q = 1/2).  Exact identities: q_L=P^raw_L*rho_L and
q^norm_L=P^cond_L*rho_L*(Z_L/Q_L); mixing P^cond into the raw identity is
invalid.  Sequential raw selection is local-event/site-clock implementable up
to stopping at horizon/early termination; two distinct global renormalizations
must not be conflated: conditioning budgeted sequential completion by Q
(divide q by Q) versus conditioning unrestricted feasible-slice membership
(within-budget horizon) by Z (divide P^raw by Z).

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
    EARLY_TERMINATION_BUDGET,
    EARLY_TERMINATION_BUDGET_COSTS,
    EARLY_TERMINATION_HORIZON,
    FOUR_EVENT_BUDGET,
    FOUR_EVENT_BUDGET_COSTS,
    FOUR_EVENT_HORIZON,
    LAW_CONVENTIONS,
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
    ScheduledWorld,
    TwoSiteBitWorld,
    class_partition,
    fixed_length_summary,
    law_ratio_terms,
    legal_words,
    legal_words_with_data,
    log2_approx,
    make_affordable_branch_world,
    make_early_termination_budget_world,
    make_enabling_vacuity_world,
    make_four_event_budget_world,
    make_generational_world,
    make_restricted_path6_world,
    make_site_branching_budget_world,
    operational_independent,
    partition_refines,
    terminal_histories,
    trace_class_analysis,
)


def fstr(x: Fraction) -> str:
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def horizon_vs_feasible_mass_record(
    base_recs: Sequence[Tuple[Tuple[str, ...], Tuple[Any, ...], Fraction, Fraction, int]],
    feasible_recs: Sequence[Tuple[Tuple[str, ...], Tuple[Any, ...], Fraction, Fraction, int]],
    budget_recs: Sequence[Tuple[Tuple[str, ...], Tuple[Any, ...], Fraction, Fraction, int]],
) -> Dict[str, Any]:
    """Compact exact distinction: unrestricted horizon mass vs Z_L vs Q_L.

    ``unrestricted_horizon_mass_L`` is the sum of raw unrestricted weights
    over all base-legal length-L words (probability the unrestricted local
    clock reaches the horizon, dropping early dead ends).
    ``feasible_slice_mass_Z_L`` restricts that sum to the feasible horizon-L
    slice H_L^R (reaches horizon L within budget at every prefix).
    ``budgeted_completion_mass_Q_L`` is the sum of budgeted sequential weights
    q_L over H_L^R (probability budgeted local selection can take all L steps
    without early termination).  Z_L and Q_L are different-law, different-event
    quantities and need not agree.
    """
    base_h_ue = sum((r[2] for r in base_recs), Fraction(0))
    base_h_us = sum((r[3] for r in base_recs), Fraction(0))
    z_ue = sum((r[2] for r in feasible_recs), Fraction(0))
    z_us = sum((r[3] for r in feasible_recs), Fraction(0))
    q_ue = sum((r[2] for r in budget_recs), Fraction(0))
    q_us = sum((r[3] for r in budget_recs), Fraction(0))
    return {
        "unrestricted_horizon_mass_UE": fstr(base_h_ue),
        "unrestricted_horizon_mass_US": fstr(base_h_us),
        "feasible_slice_mass_Z_UE": fstr(z_ue),
        "feasible_slice_mass_Z_US": fstr(z_us),
        "budgeted_completion_mass_Q_UE": fstr(q_ue),
        "budgeted_completion_mass_Q_US": fstr(q_us),
        "horizon_mass_differs_from_Z_UE": base_h_ue != z_ue,
        "horizon_mass_differs_from_Z_US": base_h_us != z_us,
        "Q_differs_from_Z_UE": q_ue != z_ue,
        "Q_differs_from_Z_US": q_us != z_us,
    }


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


def selection_accounting(
    summary: Dict[str, Any],
    trace: Optional[Dict[str, Any]] = None,
    world: Optional[ScheduledWorld] = None,
    length: Optional[int] = None,
) -> Dict[str, Any]:
    """Exact normalized sequential fixed-horizon UE selection-information sandwich.

    On the feasible legal length-L words H_L^R let q_UE(w)=prod_t 1/|A_t| be
    the raw sequential subprobability weight, Q_UE=sum_w q_UE(w) the completion
    mass, and q^norm_UE(w)=q_UE(w)/Q_UE the normalized sequential fixed-horizon
    law (this is the value reported in the ``P_UE_goal`` field of summaries and
    tables; requires Q_UE>0).  With I_UE(w)=-log2 q^norm_UE(w)=
    log2(Q_UE*B^seq_UE(w)), G_R the goal words, N_G=|G_R|,
    p=q^norm_UE(G_R)>0, and
        b_min = min_{w in G_R} 2^{I_UE(w)} = 1/max_{w in G_R} q^norm_UE(w)
              = Q_UE * min_{w in G_R} B^seq_UE(w),
    the exact certificate is 1 <= p*b_min <= N_G.  If Q_UE=1 this reduces to
    the raw sequential prefix branch-product certificate; when Q_UE<1 (C13,
    C14) the raw prefix product alone can violate the upper bound and is
    reported separately.
    """
    p_ue = Fraction(summary["P_UE_goal"])
    p_uh = Fraction(summary["P_UH_goal"])
    p_us = Fraction(summary["P_US_goal"])
    n_goal = int(summary["goal_word_count"])
    q_ue = Fraction(summary["completion_mass_Q_UE"])
    raw_b_min = summary.get("min_goal_branch_product")
    raw_b_min_frac = (
        Fraction(raw_b_min) if raw_b_min is not None else None
    )
    # Recompute from the normalized goal-word probabilities whenever the world
    # and horizon are supplied; this is the load-bearing consistency check.
    b_min: Optional[Fraction]
    if world is not None and length is not None:
        recs = legal_words_with_data(world, length)
        q_re = sum((pu for _w, _st, pu, _ps, _pr in recs), Fraction(0))
        if q_re != q_ue:
            raise AssertionError("selection_accounting: completion mass mismatch")
        goal_recs = [
            (w, st, pu, pr)
            for w, st, pu, _ps, pr in recs
            if world.goal(st[-1])
        ]
        if len(goal_recs) != n_goal:
            raise AssertionError("selection_accounting: goal word count mismatch")
        normalized_probs = (
            [pu / q_re for _w, _st, pu, _pr in goal_recs] if q_re > 0 else []
        )
        p_re = sum(normalized_probs, Fraction(0))
        if p_re != p_ue:
            raise AssertionError(
                "selection_accounting: normalized goal probability mismatch"
            )
        computed_raw_b_min = (
            min((pr for _w, _st, _pu, pr in goal_recs), default=None)
            if goal_recs
            else None
        )
        if computed_raw_b_min != raw_b_min:
            raise AssertionError(
                "selection_accounting: raw branch product mismatch"
            )
        b_min = (
            min((Fraction(1, 1) / x for x in normalized_probs), default=None)
            if normalized_probs
            else None
        )
    else:
        b_min = (
            q_ue * raw_b_min_frac
            if raw_b_min_frac is not None and q_ue > 0
            else None
        )
    summary_norm_b = summary.get("normalized_goal_b_min")
    if summary_norm_b is not None and b_min is not None:
        if Fraction(summary_norm_b) != b_min:
            raise AssertionError(
                "selection_accounting: normalized b_min disagrees with summary"
            )
    out: Dict[str, Any] = {
        "selection_law": "normalized_fixed_horizon_q_norm_UE",
        "P_UH_goal": fstr(p_uh),
        "P_UE_goal": fstr(p_ue),
        "P_US_goal": fstr(p_us),
        "goal_word_count": n_goal,
        "N_G": n_goal,
        "completion_mass_Q_UE": fstr(q_ue),
        "normalized_b_min_equals_Q_times_raw": (
            b_min == q_ue * raw_b_min_frac
            if b_min is not None and raw_b_min_frac is not None
            else False
        ),
    }
    if trace is not None:
        out["P_UC_goal"] = trace["P_UC_goal"]
    if n_goal == 0 or b_min is None:
        out.update(
            {
                "goal_reachable": False,
                "min_goal_branch_product": None,
                "b_min": None,
                "raw_min_prefix_branch_product": (
                    int(raw_b_min_frac) if raw_b_min_frac is not None else None
                ),
                "raw_prefix_product_times_p": "0",
                "raw_prefix_product_upper_bound_holds_exact": True,
                "N_eff_exact": "0",
                "selection_information_bits_approx": None,
                "min_plan_information_bits_approx": None,
                "sandwich_holds_exact": True,
            }
        )
        return out
    assert raw_b_min_frac is not None
    n_eff = p_ue * b_min
    raw_times_p = p_ue * raw_b_min_frac
    out.update(
        {
            "goal_reachable": True,
            "min_goal_branch_product": fstr(b_min),
            "b_min": fstr(b_min),
            "b_min_definition": (
                "min_{w in G} 1/q^norm_UE(w) = Q_UE * min_{w in G} B^seq_UE(w), "
                "where q^norm_UE=q_UE/Q_UE is the normalized sequential law"
            ),
            "max_goal_word_probability_P_UE": fstr(Fraction(1, 1) / b_min),
            "raw_min_prefix_branch_product": int(raw_b_min_frac),
            "raw_prefix_product_times_p": fstr(raw_times_p),
            "raw_prefix_product_upper_bound_holds_exact": (
                raw_times_p <= n_goal
            ),
            "exact_lower_product_times_p": fstr(n_eff),
            "N_eff_exact": fstr(n_eff),
            "lower_bound_holds_exact": n_eff >= 1,
            "upper_bound_holds_exact": n_eff <= n_goal,
            "sandwich_holds_exact": (n_eff >= 1 and n_eff <= n_goal),
            "selection_information_bits_approx": log2_approx(Fraction(1, p_ue)),
            "min_plan_information_bits_approx": log2_approx(b_min),
            "min_goal_self_information_bits_approx": log2_approx(b_min),
            "gap_to_upper_bound_bits_approx": log2_approx(
                Fraction(n_goal, p_ue) / b_min
            ),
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
        "calibration_scope": "path6/cycle6 Stage-1 supplied-topology worlds (plus the declared restricted path6 counterexample world); calibration only, not spontaneous-organization discovery evidence",
        "law_conventions": dict(LAW_CONVENTIONS),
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
                    summary, trs["operational"], w, L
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
                    summary, trs["operational"], w, L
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
                    summary_g, trs_g["operational"], lb_g, L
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
                    summary_f, trs_f["operational"], lb_f, L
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
    ce_selection = selection_accounting(
        ce_budget_summary, ce_budget_trace, ce_budgeted_world, ce_horizon
    )
    if not ce_selection["sandwich_holds_exact"]:
        raise AssertionError("counterexample 1/6 vs 1/5 selection sandwich failed")
    selection_rows["counterexample_1_6_vs_1_5_budgeted"] = ce_selection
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
    ce_q_ue = sum((r[2] for r in ce_budget_recs), Fraction(0))
    ce_q_us = sum((r[3] for r in ce_budget_recs), Fraction(0))
    ce_ratio_by_word = {
        "".join(r[0]): law_ratio_terms(
            ce_base,
            ce_budgeted_world,
            r[0],
            Z_UE=ce_feasible_pue_mass,
            Z_US=ce_feasible_pus_mass,
            Q_UE=ce_q_ue,
            Q_US=ce_q_us,
        )
        for r in ce_feasible_recs
    }
    if ce_q_ue != Fraction(1) or ce_q_us != Fraction(1):
        raise AssertionError("counterexample 1/6 vs 1/5 completion mass should be 1")
    if {t["rho_UE"] for t in ce_ratio_by_word.values()} != {
        Fraction(1), Fraction(3, 2)
    }:
        raise AssertionError("counterexample 1/6 vs 1/5 rho_UE values should be 1,3/2")
    if {t["rho_US"] for t in ce_ratio_by_word.values()} != {
        Fraction(1), Fraction(3, 2)
    }:
        raise AssertionError("counterexample 1/6 vs 1/5 rho_US values should be 1,3/2")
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
        "selection_accounting": ce_selection,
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
        "ratio_diagnostics": {
            "rho_UE_by_word": {
                w: fstr(t["rho_UE"]) for w, t in ce_ratio_by_word.items()
            },
            "rho_site_by_word": {
                w: fstr(t["rho_site"]) for w, t in ce_ratio_by_word.items()
            },
            "rho_within_by_word": {
                w: fstr(t["rho_within"]) for w, t in ce_ratio_by_word.items()
            },
            "rho_US_by_word": {
                w: fstr(t["rho_US"]) for w, t in ce_ratio_by_word.items()
            },
            "rho_UE_values": sorted(
                {fstr(t["rho_UE"]) for t in ce_ratio_by_word.values()},
                key=Fraction,
            ),
            "rho_US_values": sorted(
                {fstr(t["rho_US"]) for t in ce_ratio_by_word.values()},
                key=Fraction,
            ),
            "rho_UE_constant": False,
            "rho_US_constant": False,
            "Z_UE": fstr(ce_feasible_pue_mass),
            "Z_US": fstr(ce_feasible_pus_mass),
            "Q_UE": fstr(ce_q_ue),
            "Q_US": fstr(ce_q_us),
            "reciprocal_Z_UE": fstr(Fraction(1) / ce_feasible_pue_mass),
            "reciprocal_Z_US": fstr(Fraction(1) / ce_feasible_pus_mass),
            "rho_equals_reciprocal_Z_UE": False,
            "rho_US_equals_reciprocal_Z_US": False,
            "raw_UE_equals_conditioned": False,
            "raw_US_equals_conditioned": False,
            "normalized_UE_equals_conditioned": False,
            "normalized_US_equals_conditioned": False,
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
    ce2_ratio_by_word = {
        "".join(r[0]): law_ratio_terms(
            ce2_base,
            ce2_budgeted,
            r[0],
            Z_UE=ce2_feasible_pue_mass,
            Z_US=sum((x[3] for x in ce2_feasible_recs), Fraction(0)),
            Q_UE=sum((x[2] for x in ce2_budget_recs), Fraction(0)),
            Q_US=sum((x[3] for x in ce2_budget_recs), Fraction(0)),
        )
        for r in ce2_budget_recs
    }
    ce2_q_ue = sum((r[2] for r in ce2_budget_recs), Fraction(0))
    ce2_q_us = sum((r[3] for r in ce2_budget_recs), Fraction(0))
    if ce2_q_ue != Fraction(1) or ce2_q_us != Fraction(1):
        raise AssertionError("counterexample 1/2 vs 1/2 completion mass should be 1")
    if {t["rho_UE"] for t in ce2_ratio_by_word.values()} != {Fraction(2)}:
        raise AssertionError("counterexample 1/2 vs 1/2 rho_UE should be constant 2")
    if {t["rho_US"] for t in ce2_ratio_by_word.values()} != {Fraction(2)}:
        raise AssertionError("counterexample 1/2 vs 1/2 rho_US should be constant 2")
    ce2_selection = selection_accounting(
        ce2_budget_summary, None, ce2_budgeted, ce2_horizon
    )
    if not ce2_selection["sandwich_holds_exact"]:
        raise AssertionError("counterexample 1/2 vs 1/2 selection sandwich failed")
    selection_rows["counterexample_1_2_vs_1_2_budgeted"] = ce2_selection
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
        "selection_accounting": ce2_selection,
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
        "ratio_diagnostics": {
            "rho_UE_by_word": {
                w: fstr(t["rho_UE"]) for w, t in ce2_ratio_by_word.items()
            },
            "rho_site_by_word": {
                w: fstr(t["rho_site"]) for w, t in ce2_ratio_by_word.items()
            },
            "rho_within_by_word": {
                w: fstr(t["rho_within"]) for w, t in ce2_ratio_by_word.items()
            },
            "rho_US_by_word": {
                w: fstr(t["rho_US"]) for w, t in ce2_ratio_by_word.items()
            },
            "rho_UE_constant": True,
            "rho_US_constant": True,
            "Z_UE": fstr(ce2_feasible_pue_mass),
            "Z_US": "1/2",
            "Q_UE": fstr(ce2_q_ue),
            "Q_US": fstr(ce2_q_us),
            "reciprocal_Z_UE": fstr(Fraction(1) / ce2_feasible_pue_mass),
            "reciprocal_Z_US": "2",
            "rho_equals_reciprocal_Z_UE": True,
            "rho_US_equals_reciprocal_Z_US": True,
            "raw_UE_equals_conditioned": True,
            "raw_US_equals_conditioned": True,
            "normalized_UE_equals_conditioned": True,
            "normalized_US_equals_conditioned": True,
        },
        "qualification": (
            "Exact identities under the named conventions: for a feasible word "
            "w, raw sequential q_UE(w)=prod_t 1/|A(s_t,r_t)|="
            "P^raw_UE(w)*rho_UE(w) with rho_UE(w)=prod_t "
            "|E(s_t)|/|A(s_t,r_t)| (and q_US=P^raw_US*rho_US); "
            "normalized sequential q^norm_L=q_L/Q_L satisfies "
            "q^norm_L=P^cond_L*rho_L*(Z_L/Q_L). Raw sequential weights equal "
            "conditioned weights P^cond(w)=P^raw(w)/Z_R iff rho(w)=1/Z_R on the "
            "feasible slice (so completion mass Q_R=1); normalized fixed-horizon "
            "weights q(w)/Q_R equal conditioned weights iff rho(w) is constant "
            "over feasible words (then the constant is Q_R/Z_R, not necessarily "
            "1/Z_R). Here rho_UE=rho_US=2 is constant, Q_UE=Q_US=1 and "
            "Z_R=1/2, so raw and normalized budgeted laws both assign 1/2 to "
            "ac and bc. Counterexample 1/6 vs 1/5 has nonconstant rho_UE="
            "rho_US (1 vs 3/2), Q=1, and differs; Counterexample site "
            "branching has constant rho_UE and rho_site but nonconstant "
            "rho_US; Counterexample early termination has constant rho but "
            "Q=2/3<1, separating raw from normalized equality."
        ),
    }

    # ------------------------------------------------------------------
    # D4. Counterexample site branching: constant event-count and site-count
    # ratios omit within-site P_US selection.  Two events a (cost 1), b
    # (cost 2) at site 0 and one event c (cost 1) at site 1; budget 1,
    # horizon 1; goal = a fired.  Feasible words {a,c}; rho_UE=3/2 and
    # rho_site=1 are constant, but rho_US differs (2 on a, 1 on c).
    # ------------------------------------------------------------------
    ce3_base = make_site_branching_budget_world()
    ce3_costs = dict(SITE_BRANCHING_BUDGET_COSTS)
    ce3_budget = SITE_BRANCHING_BUDGET
    ce3_horizon = SITE_BRANCHING_HORIZON
    ce3_budgeted = GlobalBudgetWorld(ce3_base, ce3_budget, ce3_costs)
    ce3_base_recs = legal_words_with_data(ce3_base, ce3_horizon)
    ce3_budget_recs = legal_words_with_data(ce3_budgeted, ce3_horizon)

    def ce3_word_cost(word: Tuple[str, ...]) -> int:
        return sum(ce3_costs[a] for a in word)

    def ce3_base_goal(states: Tuple[Any, ...]) -> bool:
        return ce3_base.goal(states[-1])

    def ce3_budget_goal(states: Tuple[Any, ...]) -> bool:
        return ce3_budgeted.goal(states[-1])

    ce3_feasible_recs = [
        r for r in ce3_base_recs if ce3_word_cost(r[0]) <= ce3_budget
    ]
    ce3_feasible_words = [r[0] for r in ce3_feasible_recs]
    ce3_budget_words = [r[0] for r in ce3_budget_recs]
    if {tuple(w) for w in ce3_budget_words} != {
        tuple(w) for w in ce3_feasible_words
    }:
        raise AssertionError(
            "site-branching: resource-legal words differ from feasible slice"
        )
    ce3_feasible_keys = sorted("".join(w) for w in ce3_feasible_words)
    ce3_base_pue_by_word = {
        "".join(w): pu for w, _st, pu, _ps, _pr in ce3_base_recs
    }
    ce3_base_pus_by_word = {
        "".join(w): ps for w, _st, _pu, ps, _pr in ce3_base_recs
    }
    ce3_budget_pue_by_word = {
        "".join(w): pu for w, _st, pu, _ps, _pr in ce3_budget_recs
    }
    ce3_budget_pus_by_word = {
        "".join(w): ps for w, _st, _pu, ps, _pr in ce3_budget_recs
    }
    ce3_z_ue = sum((r[2] for r in ce3_feasible_recs), Fraction(0))
    ce3_z_us = sum((r[3] for r in ce3_feasible_recs), Fraction(0))
    ce3_cond_pue_by_word = {
        k: ce3_base_pue_by_word[k] / ce3_z_ue for k in ce3_feasible_keys
    }
    ce3_cond_pus_by_word = {
        k: ce3_base_pus_by_word[k] / ce3_z_us for k in ce3_feasible_keys
    }
    ce3_q_ue = sum((r[2] for r in ce3_budget_recs), Fraction(0))
    ce3_q_us = sum((r[3] for r in ce3_budget_recs), Fraction(0))
    ce3_budget_summary = fixed_length_summary(ce3_budgeted, ce3_horizon)
    ce3_selection = selection_accounting(
        ce3_budget_summary, None, ce3_budgeted, ce3_horizon
    )
    if not ce3_selection["sandwich_holds_exact"]:
        raise AssertionError("counterexample site branching selection sandwich failed")
    selection_rows["counterexample_site_branching_budgeted"] = ce3_selection
    ce3_norm_pue_by_word = {
        k: ce3_budget_pue_by_word[k] / ce3_q_ue for k in ce3_feasible_keys
    }
    ce3_norm_pus_by_word = {
        k: ce3_budget_pus_by_word[k] / ce3_q_us for k in ce3_feasible_keys
    }
    ce3_ratio_by_word = {
        "".join(w): law_ratio_terms(
            ce3_base,
            ce3_budgeted,
            w,
            Z_UE=ce3_z_ue,
            Z_US=ce3_z_us,
            Q_UE=ce3_q_ue,
            Q_US=ce3_q_us,
        )
        for w in ce3_budget_words
    }
    ce3_rho_ue_values = {
        t["rho_UE"] for t in ce3_ratio_by_word.values()
    }
    ce3_rho_site_values = {
        t["rho_site"] for t in ce3_ratio_by_word.values()
    }
    ce3_rho_within_values = {
        t["rho_within"] for t in ce3_ratio_by_word.values()
    }
    ce3_rho_us_values = {
        t["rho_US"] for t in ce3_ratio_by_word.values()
    }
    ce3_unrestricted_goal_word_count = sum(
        1 for r in ce3_base_recs if ce3_base_goal(r[1])
    )
    ce3_unrestricted_goal_pue = sum(
        (r[2] for r in ce3_base_recs if ce3_base_goal(r[1])), Fraction(0)
    )
    ce3_unrestricted_goal_pus = sum(
        (r[3] for r in ce3_base_recs if ce3_base_goal(r[1])), Fraction(0)
    )
    ce3_cond_goal_pue = sum(
        (r[2] for r in ce3_feasible_recs if ce3_base_goal(r[1])), Fraction(0)
    ) / ce3_z_ue
    ce3_cond_goal_pus = sum(
        (r[3] for r in ce3_feasible_recs if ce3_base_goal(r[1])), Fraction(0)
    ) / ce3_z_us
    ce3_budget_goal_pue_raw = sum(
        (r[2] for r in ce3_budget_recs if ce3_budget_goal(r[1])), Fraction(0)
    )
    ce3_budget_goal_pus_raw = sum(
        (r[3] for r in ce3_budget_recs if ce3_budget_goal(r[1])), Fraction(0)
    )
    ce3_budget_goal_pue_norm = ce3_budget_goal_pue_raw / ce3_q_ue
    ce3_budget_goal_pus_norm = ce3_budget_goal_pus_raw / ce3_q_us
    ce3_tv_raw_pus = sum(
        (
            abs(ce3_budget_pus_by_word[k] - ce3_cond_pus_by_word[k])
            for k in ce3_feasible_keys
        ),
        Fraction(0),
    ) / 2
    ce3_tv_norm_pus = sum(
        (
            abs(ce3_norm_pus_by_word[k] - ce3_cond_pus_by_word[k])
            for k in ce3_feasible_keys
        ),
        Fraction(0),
    ) / 2

    if set(ce3_base_pue_by_word) != {"a", "b", "c"}:
        raise AssertionError("site-branching: unexpected base words")
    if ce3_base_pue_by_word != {
        "a": Fraction(1, 3),
        "b": Fraction(1, 3),
        "c": Fraction(1, 3),
    }:
        raise AssertionError("site-branching: base P_UE weights mismatch")
    if ce3_base_pus_by_word != {
        "a": Fraction(1, 4),
        "b": Fraction(1, 4),
        "c": Fraction(1, 2),
    }:
        raise AssertionError("site-branching: base P_US weights mismatch")
    if ce3_feasible_keys != ["a", "c"]:
        raise AssertionError("site-branching: feasible slice should be a,c")
    if ce3_z_ue != Fraction(2, 3) or ce3_z_us != Fraction(3, 4):
        raise AssertionError("site-branching: feasible masses mismatch")
    if ce3_cond_pue_by_word != {"a": Fraction(1, 2), "c": Fraction(1, 2)}:
        raise AssertionError("site-branching: conditioned P_UE mismatch")
    if ce3_cond_pus_by_word != {"a": Fraction(1, 3), "c": Fraction(2, 3)}:
        raise AssertionError("site-branching: conditioned P_US mismatch")
    if ce3_budget_pue_by_word != {"a": Fraction(1, 2), "c": Fraction(1, 2)}:
        raise AssertionError("site-branching: budgeted P_UE mismatch")
    if ce3_budget_pus_by_word != {"a": Fraction(1, 2), "c": Fraction(1, 2)}:
        raise AssertionError("site-branching: budgeted P_US mismatch")
    if ce3_q_ue != Fraction(1) or ce3_q_us != Fraction(1):
        raise AssertionError("site-branching: completion mass should be 1")
    if ce3_rho_ue_values != {Fraction(3, 2)}:
        raise AssertionError("site-branching: rho_UE should be constant 3/2")
    if ce3_rho_site_values != {Fraction(1)}:
        raise AssertionError("site-branching: rho_site should be constant 1")
    if ce3_rho_within_values != {Fraction(1), Fraction(2)}:
        raise AssertionError("site-branching: rho_within should be 1 and 2")
    if ce3_rho_us_values != {Fraction(1), Fraction(2)}:
        raise AssertionError("site-branching: rho_US should be 1 and 2")
    ce3_raw_ue_eq = all(
        ce3_budget_pue_by_word[k] == ce3_base_pue_by_word[k] / ce3_z_ue
        for k in ce3_feasible_keys
    )
    ce3_raw_us_eq = all(
        ce3_budget_pus_by_word[k] == ce3_base_pus_by_word[k] / ce3_z_us
        for k in ce3_feasible_keys
    )
    ce3_norm_ue_eq = all(
        ce3_norm_pue_by_word[k] == ce3_cond_pue_by_word[k]
        for k in ce3_feasible_keys
    )
    ce3_norm_us_eq = all(
        ce3_norm_pus_by_word[k] == ce3_cond_pus_by_word[k]
        for k in ce3_feasible_keys
    )
    if not (ce3_raw_ue_eq and ce3_norm_ue_eq):
        raise AssertionError("site-branching: P_UE should agree")
    if not (not ce3_raw_us_eq and not ce3_norm_us_eq):
        raise AssertionError("site-branching: P_US should differ")
    if (
        ce3_unrestricted_goal_word_count != 1
        or ce3_unrestricted_goal_pue != Fraction(1, 3)
        or ce3_unrestricted_goal_pus != Fraction(1, 4)
        or ce3_cond_goal_pue != Fraction(1, 2)
        or ce3_cond_goal_pus != Fraction(1, 3)
        or ce3_budget_goal_pue_raw != Fraction(1, 2)
        or ce3_budget_goal_pus_raw != Fraction(1, 2)
        or ce3_budget_goal_pue_norm != Fraction(1, 2)
        or ce3_budget_goal_pus_norm != Fraction(1, 2)
    ):
        raise AssertionError("site-branching: goal probabilities mismatch")
    if ce3_tv_raw_pus != Fraction(1, 6) or ce3_tv_norm_pus != Fraction(1, 6):
        raise AssertionError("site-branching: P_US TV should be 1/6")

    results["site_branching_law_ratio_counterexample"] = {
        "id": "counterexample_site_branching_ratio_omits_within_site_selection",
        "name": (
            "Counterexample site branching (P_UE 1/2=1/2; P_US 1/2 vs 1/3,2/3)"
        ),
        "statement": (
            "A constant event-count ratio rho_UE and a constant site-count "
            "ratio rho_site do not imply P_US equals the conditioned "
            "unrestricted law: the within-site factor depends on the chosen "
            "site. On feasible words {a,c}, budgeted P_US gives (1/2,1/2) "
            "while conditioned P_US gives (1/3,2/3); P_UE agrees at (1/2,1/2)."
        ),
        "event_costs": dict(ce3_costs),
        "budget": ce3_budget,
        "horizon": ce3_horizon,
        "goal": "site 0 active via a (site 0 value 1)",
        "selection_accounting": ce3_selection,
        "unrestricted": {
            "legal_word_count": len(ce3_base_recs),
            "goal_word_count": ce3_unrestricted_goal_word_count,
            "word_weights_P_UE": {
                k: fstr(v) for k, v in ce3_base_pue_by_word.items()
            },
            "word_weights_P_US": {
                k: fstr(v) for k, v in ce3_base_pus_by_word.items()
            },
            "goal_probability_P_UE": fstr(ce3_unrestricted_goal_pue),
            "goal_probability_P_US": fstr(ce3_unrestricted_goal_pus),
        },
        "feasible_slice": {
            "feasible_word_count": len(ce3_feasible_recs),
            "feasible_words": ce3_feasible_keys,
            "unrestricted_P_UE_mass_Z": fstr(ce3_z_ue),
            "unrestricted_P_US_mass_Z": fstr(ce3_z_us),
            "conditioned_word_weights_P_UE": {
                k: fstr(v) for k, v in ce3_cond_pue_by_word.items()
            },
            "conditioned_word_weights_P_US": {
                k: fstr(v) for k, v in ce3_cond_pus_by_word.items()
            },
            "conditioned_goal_probability_P_UE": fstr(ce3_cond_goal_pue),
            "conditioned_goal_probability_P_US": fstr(ce3_cond_goal_pus),
        },
        "budgeted_sequential": {
            "legal_word_count": len(ce3_budget_recs),
            "raw_word_weights_P_UE": {
                k: fstr(v) for k, v in ce3_budget_pue_by_word.items()
            },
            "raw_word_weights_P_US": {
                k: fstr(v) for k, v in ce3_budget_pus_by_word.items()
            },
            "completion_mass_Q_P_UE": fstr(ce3_q_ue),
            "completion_mass_Q_P_US": fstr(ce3_q_us),
            "normalized_word_weights_P_UE": {
                k: fstr(v) for k, v in ce3_norm_pue_by_word.items()
            },
            "normalized_word_weights_P_US": {
                k: fstr(v) for k, v in ce3_norm_pus_by_word.items()
            },
            "goal_probability_raw_P_UE": fstr(ce3_budget_goal_pue_raw),
            "goal_probability_raw_P_US": fstr(ce3_budget_goal_pus_raw),
            "goal_probability_normalized_P_UE": fstr(ce3_budget_goal_pue_norm),
            "goal_probability_normalized_P_US": fstr(ce3_budget_goal_pus_norm),
        },
        "ratio_diagnostics": {
            "rho_UE_by_word": {
                k: fstr(t["rho_UE"]) for k, t in ce3_ratio_by_word.items()
            },
            "rho_site_by_word": {
                k: fstr(t["rho_site"]) for k, t in ce3_ratio_by_word.items()
            },
            "rho_within_by_word": {
                k: fstr(t["rho_within"]) for k, t in ce3_ratio_by_word.items()
            },
            "rho_US_by_word": {
                k: fstr(t["rho_US"]) for k, t in ce3_ratio_by_word.items()
            },
            "rho_UE_constant": True,
            "rho_site_constant": True,
            "rho_within_constant": False,
            "rho_US_constant": False,
            "Z_UE": fstr(ce3_z_ue),
            "Z_US": fstr(ce3_z_us),
            "Q_UE": fstr(ce3_q_ue),
            "Q_US": fstr(ce3_q_us),
            "reciprocal_Z_UE": fstr(Fraction(1) / ce3_z_ue),
            "reciprocal_Z_US": fstr(Fraction(1) / ce3_z_us),
            "rho_equals_reciprocal_Z_UE": (
                ce3_rho_ue_values == {Fraction(1) / ce3_z_ue}
            ),
            "rho_US_equals_reciprocal_Z_US": (
                ce3_rho_us_values == {Fraction(1) / ce3_z_us}
            ),
        },
        "comparison": {
            "raw_P_UE_equals_conditioned": ce3_raw_ue_eq,
            "raw_P_US_equals_conditioned": ce3_raw_us_eq,
            "normalized_P_UE_equals_conditioned": ce3_norm_ue_eq,
            "normalized_P_US_equals_conditioned": ce3_norm_us_eq,
            "TV_raw_P_US_vs_conditioned": fstr(ce3_tv_raw_pus),
            "TV_normalized_P_US_vs_conditioned": fstr(ce3_tv_norm_pus),
            "site_count_and_event_count_ratios_constant_but_P_US_differs": (
                True
            ),
        },
        "explanation": (
            "At the single prefix: |E|=3, |A|=2 so rho_UE=3/2; enabled "
            "sites S={0,1}=S_A so rho_site=1. For word a (site 0), "
            "|E_0|=2 and |A_0|=1 so rho_within(a)=2; for c (site 1), "
            "|E_1|=|A_1|=1 so rho_within(c)=1. Thus rho_US=2 on a and 1 "
            "on c, and q_US(a)=P_US(a)*2=1/4*2=1/2, "
            "q_US(c)=P_US(c)*1=1/2, whereas conditioning gives "
            "(1/4)/(3/4)=1/3 and (1/2)/(3/4)=2/3. P_UE has constant "
            "rho_UE=3/2=1/Z_UE (Z_UE=2/3) and Q_UE=1, so it agrees."
        ),
    }

    # ------------------------------------------------------------------
    # D5. Counterexample early termination: constant rho does not give raw
    # equality when the sequential product loses probability mass before
    # the horizon.  Three independent one-shot events a,b (cost 1), c
    # (cost 2); budget 2, horizon 2; goal = both cheap sites active.
    # Feasible words {ab,ba}: rho_UE=rho_US=2 constant, Z=1/3, raw weights
    # (1/3,1/3), Q=2/3, conditioned and normalized weights (1/2,1/2).
    # ------------------------------------------------------------------
    ce4_base = make_early_termination_budget_world()
    ce4_costs = dict(EARLY_TERMINATION_BUDGET_COSTS)
    ce4_budget = EARLY_TERMINATION_BUDGET
    ce4_horizon = EARLY_TERMINATION_HORIZON
    ce4_budgeted = GlobalBudgetWorld(ce4_base, ce4_budget, ce4_costs)
    ce4_base_recs = legal_words_with_data(ce4_base, ce4_horizon)
    ce4_budget_recs = legal_words_with_data(ce4_budgeted, ce4_horizon)

    def ce4_word_cost(word: Tuple[str, ...]) -> int:
        return sum(ce4_costs[a] for a in word)

    def ce4_base_goal(states: Tuple[Any, ...]) -> bool:
        return ce4_base.goal(states[-1])

    def ce4_budget_goal(states: Tuple[Any, ...]) -> bool:
        return ce4_budgeted.goal(states[-1])

    ce4_feasible_recs = [
        r for r in ce4_base_recs if ce4_word_cost(r[0]) <= ce4_budget
    ]
    ce4_feasible_words = [r[0] for r in ce4_feasible_recs]
    ce4_budget_words = [r[0] for r in ce4_budget_recs]
    if {tuple(w) for w in ce4_budget_words} != {
        tuple(w) for w in ce4_feasible_words
    }:
        raise AssertionError(
            "early-termination: resource-legal words differ from feasible slice"
        )
    ce4_feasible_keys = sorted("".join(w) for w in ce4_feasible_words)
    ce4_base_pue_by_word = {
        "".join(w): pu for w, _st, pu, _ps, _pr in ce4_base_recs
    }
    ce4_base_pus_by_word = {
        "".join(w): ps for w, _st, _pu, ps, _pr in ce4_base_recs
    }
    ce4_budget_pue_by_word = {
        "".join(w): pu for w, _st, pu, _ps, _pr in ce4_budget_recs
    }
    ce4_budget_pus_by_word = {
        "".join(w): ps for w, _st, _pu, ps, _pr in ce4_budget_recs
    }
    ce4_z_ue = sum((r[2] for r in ce4_feasible_recs), Fraction(0))
    ce4_z_us = sum((r[3] for r in ce4_feasible_recs), Fraction(0))
    ce4_cond_pue_by_word = {
        k: ce4_base_pue_by_word[k] / ce4_z_ue for k in ce4_feasible_keys
    }
    ce4_cond_pus_by_word = {
        k: ce4_base_pus_by_word[k] / ce4_z_us for k in ce4_feasible_keys
    }
    ce4_q_ue = sum((r[2] for r in ce4_budget_recs), Fraction(0))
    ce4_q_us = sum((r[3] for r in ce4_budget_recs), Fraction(0))
    ce4_budget_summary = fixed_length_summary(ce4_budgeted, ce4_horizon)
    ce4_selection = selection_accounting(
        ce4_budget_summary, None, ce4_budgeted, ce4_horizon
    )
    if ce4_selection["P_UE_goal"] != "1":
        raise AssertionError("C13 normalized selection p should be 1")
    if ce4_selection["min_goal_branch_product"] != "2":
        raise AssertionError("C13 normalized selection b_min should be 2")
    if ce4_selection["raw_min_prefix_branch_product"] != 3:
        raise AssertionError("C13 raw min prefix branch product should be 3")
    if ce4_selection["raw_prefix_product_times_p"] != "3":
        raise AssertionError("C13 raw product times p should be 3")
    if ce4_selection["raw_prefix_product_upper_bound_holds_exact"] is not False:
        raise AssertionError("C13 raw branch-product upper bound should fail")
    if not ce4_selection["sandwich_holds_exact"]:
        raise AssertionError("C13 normalized selection sandwich failed")
    selection_rows["counterexample_early_termination_budgeted"] = ce4_selection
    ce4_norm_pue_by_word = {
        k: ce4_budget_pue_by_word[k] / ce4_q_ue for k in ce4_feasible_keys
    }
    ce4_norm_pus_by_word = {
        k: ce4_budget_pus_by_word[k] / ce4_q_us for k in ce4_feasible_keys
    }
    ce4_ratio_by_word = {
        "".join(w): law_ratio_terms(
            ce4_base,
            ce4_budgeted,
            w,
            Z_UE=ce4_z_ue,
            Z_US=ce4_z_us,
            Q_UE=ce4_q_ue,
            Q_US=ce4_q_us,
        )
        for w in ce4_budget_words
    }
    ce4_rho_ue_values = {
        t["rho_UE"] for t in ce4_ratio_by_word.values()
    }
    ce4_rho_site_values = {
        t["rho_site"] for t in ce4_ratio_by_word.values()
    }
    ce4_rho_within_values = {
        t["rho_within"] for t in ce4_ratio_by_word.values()
    }
    ce4_rho_us_values = {
        t["rho_US"] for t in ce4_ratio_by_word.values()
    }
    ce4_unrestricted_goal_word_count = sum(
        1 for r in ce4_base_recs if ce4_base_goal(r[1])
    )
    ce4_unrestricted_goal_pue = sum(
        (r[2] for r in ce4_base_recs if ce4_base_goal(r[1])), Fraction(0)
    )
    ce4_unrestricted_goal_pus = sum(
        (r[3] for r in ce4_base_recs if ce4_base_goal(r[1])), Fraction(0)
    )
    ce4_cond_goal_pue = sum(
        (r[2] for r in ce4_feasible_recs if ce4_base_goal(r[1])), Fraction(0)
    ) / ce4_z_ue
    ce4_cond_goal_pus = sum(
        (r[3] for r in ce4_feasible_recs if ce4_base_goal(r[1])), Fraction(0)
    ) / ce4_z_us
    ce4_budget_goal_pue_raw = sum(
        (r[2] for r in ce4_budget_recs if ce4_budget_goal(r[1])), Fraction(0)
    )
    ce4_budget_goal_pus_raw = sum(
        (r[3] for r in ce4_budget_recs if ce4_budget_goal(r[1])), Fraction(0)
    )
    ce4_budget_goal_pue_norm = ce4_budget_goal_pue_raw / ce4_q_ue
    ce4_budget_goal_pus_norm = ce4_budget_goal_pus_raw / ce4_q_us
    ce4_tv_raw_pue = sum(
        (
            abs(ce4_budget_pue_by_word[k] - ce4_cond_pue_by_word[k])
            for k in ce4_feasible_keys
        ),
        Fraction(0),
    ) / 2
    ce4_tv_norm_pue = sum(
        (
            abs(ce4_norm_pue_by_word[k] - ce4_cond_pue_by_word[k])
            for k in ce4_feasible_keys
        ),
        Fraction(0),
    ) / 2
    ce4_after_c = ce4_budgeted.apply(ce4_budgeted.initial, "c")
    if ce4_after_c is None:
        raise AssertionError("early-termination: c must be affordable initially")
    if ce4_after_c[1] != 0:
        raise AssertionError("early-termination: c should exhaust budget")
    if ce4_budgeted.enabled(ce4_after_c) != ():
        raise AssertionError("early-termination: no affordable event should remain")
    ce4_base_after_c = ce4_base.apply(ce4_base.initial, "c")
    if ce4_base_after_c is None or ce4_base.enabled(ce4_base_after_c) != ("a", "b"):
        raise AssertionError("early-termination: base world still enables a,b after c")
    if len(ce4_budgeted.enabled(ce4_budgeted.initial)) != 3:
        raise AssertionError("early-termination: all three events affordable initially")
    ce4_early_termination_mass = Fraction(1, 3)
    if 1 - ce4_q_ue != ce4_early_termination_mass:
        raise AssertionError("early-termination: P_UE loss mass should be 1/3")
    if 1 - ce4_q_us != ce4_early_termination_mass:
        raise AssertionError("early-termination: P_US loss mass should be 1/3")

    if set(ce4_base_pue_by_word) != {"ab", "ac", "ba", "bc", "ca", "cb"}:
        raise AssertionError("early-termination: unexpected base words")
    if set(ce4_base_pue_by_word.values()) != {Fraction(1, 6)}:
        raise AssertionError("early-termination: base P_UE should be 1/6 each")
    if ce4_base_pus_by_word != ce4_base_pue_by_word:
        raise AssertionError("early-termination: base P_US should equal P_UE")
    if ce4_feasible_keys != ["ab", "ba"]:
        raise AssertionError("early-termination: feasible slice should be ab,ba")
    if ce4_z_ue != Fraction(1, 3) or ce4_z_us != Fraction(1, 3):
        raise AssertionError("early-termination: Z should be 1/3")
    if ce4_cond_pue_by_word != {
        "ab": Fraction(1, 2), "ba": Fraction(1, 2)
    } or ce4_cond_pus_by_word != {
        "ab": Fraction(1, 2), "ba": Fraction(1, 2)
    }:
        raise AssertionError("early-termination: conditioned weights should be 1/2")
    if ce4_budget_pue_by_word != {
        "ab": Fraction(1, 3), "ba": Fraction(1, 3)
    } or ce4_budget_pus_by_word != {
        "ab": Fraction(1, 3), "ba": Fraction(1, 3)
    }:
        raise AssertionError("early-termination: raw weights should be 1/3")
    if ce4_q_ue != Fraction(2, 3) or ce4_q_us != Fraction(2, 3):
        raise AssertionError("early-termination: Q should be 2/3")
    if ce4_norm_pue_by_word != {
        "ab": Fraction(1, 2), "ba": Fraction(1, 2)
    } or ce4_norm_pus_by_word != {
        "ab": Fraction(1, 2), "ba": Fraction(1, 2)
    }:
        raise AssertionError("early-termination: normalized weights should be 1/2")
    if ce4_rho_ue_values != {Fraction(2)}:
        raise AssertionError("early-termination: rho_UE should be constant 2")
    if ce4_rho_site_values != {Fraction(2)}:
        raise AssertionError("early-termination: rho_site should be constant 2")
    if ce4_rho_within_values != {Fraction(1)}:
        raise AssertionError("early-termination: rho_within should be constant 1")
    if ce4_rho_us_values != {Fraction(2)}:
        raise AssertionError("early-termination: rho_US should be constant 2")
    ce4_raw_ue_eq = all(
        ce4_budget_pue_by_word[k] == ce4_base_pue_by_word[k] / ce4_z_ue
        for k in ce4_feasible_keys
    )
    ce4_raw_us_eq = all(
        ce4_budget_pus_by_word[k] == ce4_base_pus_by_word[k] / ce4_z_us
        for k in ce4_feasible_keys
    )
    ce4_norm_ue_eq = all(
        ce4_norm_pue_by_word[k] == ce4_cond_pue_by_word[k]
        for k in ce4_feasible_keys
    )
    ce4_norm_us_eq = all(
        ce4_norm_pus_by_word[k] == ce4_cond_pus_by_word[k]
        for k in ce4_feasible_keys
    )
    if ce4_raw_ue_eq or ce4_raw_us_eq:
        raise AssertionError("early-termination: raw weights should differ")
    if not (ce4_norm_ue_eq and ce4_norm_us_eq):
        raise AssertionError("early-termination: normalized weights should agree")
    if (
        ce4_unrestricted_goal_word_count != 2
        or ce4_unrestricted_goal_pue != Fraction(1, 3)
        or ce4_unrestricted_goal_pus != Fraction(1, 3)
        or ce4_cond_goal_pue != Fraction(1)
        or ce4_cond_goal_pus != Fraction(1)
        or ce4_budget_goal_pue_raw != Fraction(2, 3)
        or ce4_budget_goal_pus_raw != Fraction(2, 3)
        or ce4_budget_goal_pue_norm != Fraction(1)
        or ce4_budget_goal_pus_norm != Fraction(1)
    ):
        raise AssertionError("early-termination: goal probabilities mismatch")
    if ce4_tv_raw_pue != Fraction(1, 6) or ce4_tv_norm_pue != Fraction(0):
        raise AssertionError("early-termination: TV values should be 1/6 and 0")

    results["early_termination_mass_counterexample"] = {
        "id": (
            "counterexample_early_termination_mass_constant_rho_not_sufficient_raw"
        ),
        "name": (
            "Counterexample early termination (raw 1/3 vs 1/2; rho=2 constant, "
            "Q=2/3, Z=1/3)"
        ),
        "statement": (
            "On feasible words {ab,ba}, the event-count ratio rho_UE=2 and "
            "P_US ratio rho_US=2 are constant and Z_R=1/3, but sequential raw "
            "P_UE=P_US weights are (1/3,1/3) while conditioned unrestricted "
            "weights are (1/2,1/2): c first exhausts the budget and terminates "
            "at length 1 with mass 1/3, so completion mass Q_R=2/3 and the "
            "constant rho is Q_R/Z_R=2, not 1/Z_R=3. Normalizing by Q_R gives "
            "(1/2,1/2), which equals conditioned; raw equality also requires "
            "Q_R=1."
        ),
        "event_costs": dict(ce4_costs),
        "budget": ce4_budget,
        "horizon": ce4_horizon,
        "goal": "both cheap events a and b fired (sites 0 and 1 active)",
        "summary": ce4_budget_summary,
        "selection_accounting": ce4_selection,
        "unrestricted": {
            "legal_word_count": len(ce4_base_recs),
            "goal_word_count": ce4_unrestricted_goal_word_count,
            "word_weights_P_UE": {
                k: fstr(v) for k, v in ce4_base_pue_by_word.items()
            },
            "word_weights_P_US": {
                k: fstr(v) for k, v in ce4_base_pus_by_word.items()
            },
            "goal_probability_P_UE": fstr(ce4_unrestricted_goal_pue),
            "goal_probability_P_US": fstr(ce4_unrestricted_goal_pus),
        },
        "feasible_slice": {
            "feasible_word_count": len(ce4_feasible_recs),
            "feasible_words": ce4_feasible_keys,
            "unrestricted_P_UE_mass_Z": fstr(ce4_z_ue),
            "unrestricted_P_US_mass_Z": fstr(ce4_z_us),
            "conditioned_word_weights_P_UE": {
                k: fstr(v) for k, v in ce4_cond_pue_by_word.items()
            },
            "conditioned_word_weights_P_US": {
                k: fstr(v) for k, v in ce4_cond_pus_by_word.items()
            },
            "conditioned_goal_probability_P_UE": fstr(ce4_cond_goal_pue),
            "conditioned_goal_probability_P_US": fstr(ce4_cond_goal_pus),
        },
        "budgeted_sequential": {
            "legal_word_count": len(ce4_budget_recs),
            "raw_word_weights_P_UE": {
                k: fstr(v) for k, v in ce4_budget_pue_by_word.items()
            },
            "raw_word_weights_P_US": {
                k: fstr(v) for k, v in ce4_budget_pus_by_word.items()
            },
            "completion_mass_Q_P_UE": fstr(ce4_q_ue),
            "completion_mass_Q_P_US": fstr(ce4_q_us),
            "normalized_word_weights_P_UE": {
                k: fstr(v) for k, v in ce4_norm_pue_by_word.items()
            },
            "normalized_word_weights_P_US": {
                k: fstr(v) for k, v in ce4_norm_pus_by_word.items()
            },
            "goal_probability_raw_P_UE": fstr(ce4_budget_goal_pue_raw),
            "goal_probability_raw_P_US": fstr(ce4_budget_goal_pus_raw),
            "goal_probability_normalized_P_UE": fstr(ce4_budget_goal_pue_norm),
            "goal_probability_normalized_P_US": fstr(ce4_budget_goal_pus_norm),
            "early_termination": {
                "prefix": "c",
                "remaining_budget": ce4_after_c[1],
                "unrestricted_enabled_after_prefix": list(
                    ce4_base.enabled(ce4_base_after_c)
                ),
                "budgeted_affordable_enabled_after_prefix": list(
                    ce4_budgeted.enabled(ce4_after_c)
                ),
                "termination_mass_P_UE": fstr(ce4_early_termination_mass),
                "termination_mass_P_US": fstr(ce4_early_termination_mass),
                "reason": (
                    "c costs 2 and leaves budget 0; a and b remain enabled "
                    "in the unrestricted world but are unaffordable, so the "
                    "sequential process terminates at length 1 with mass 1/3."
                ),
            },
        },
        "ratio_diagnostics": {
            "rho_UE_by_word": {
                k: fstr(t["rho_UE"]) for k, t in ce4_ratio_by_word.items()
            },
            "rho_site_by_word": {
                k: fstr(t["rho_site"]) for k, t in ce4_ratio_by_word.items()
            },
            "rho_within_by_word": {
                k: fstr(t["rho_within"]) for k, t in ce4_ratio_by_word.items()
            },
            "rho_US_by_word": {
                k: fstr(t["rho_US"]) for k, t in ce4_ratio_by_word.items()
            },
            "rho_UE_constant": True,
            "rho_site_constant": True,
            "rho_within_constant": True,
            "rho_US_constant": True,
            "Z_UE": fstr(ce4_z_ue),
            "Z_US": fstr(ce4_z_us),
            "Q_UE": fstr(ce4_q_ue),
            "Q_US": fstr(ce4_q_us),
            "reciprocal_Z_UE": fstr(Fraction(1) / ce4_z_ue),
            "reciprocal_Z_US": fstr(Fraction(1) / ce4_z_us),
            "rho_equals_reciprocal_Z_UE": (
                ce4_rho_ue_values == {Fraction(1) / ce4_z_ue}
            ),
            "rho_equals_reciprocal_Z_US": (
                ce4_rho_us_values == {Fraction(1) / ce4_z_us}
            ),
            "Q_equals_one": False,
        },
        "comparison": {
            "raw_P_UE_equals_conditioned": ce4_raw_ue_eq,
            "raw_P_US_equals_conditioned": ce4_raw_us_eq,
            "normalized_P_UE_equals_conditioned": ce4_norm_ue_eq,
            "normalized_P_US_equals_conditioned": ce4_norm_us_eq,
            "TV_raw_P_UE_vs_conditioned": fstr(ce4_tv_raw_pue),
            "TV_normalized_P_UE_vs_conditioned": fstr(ce4_tv_norm_pue),
            "rho_constant_but_raw_differs_due_to_Q_lt_1": True,
        },
        "explanation": (
            "At prefix 0, |E|=|A|=3 (factor 1); after a (or b), remaining "
            "budget 1 leaves E={b,c} but A={b} (factor 2), so rho_UE=2 on "
            "ab and ba; each site has one event so rho_site=2, rho_within=1, "
            "rho_US=2. Raw q_UE(ab)=1/3*1=1/3 and q_UE(ba)=1/3 sum to "
            "Q_R=2/3, while Z_R=2*(1/6)=1/3 and 1/Z_R=3. Constant rho=2 "
            "equals Q_R/Z_R, not 1/Z_R. Dividing by Q_R gives 1/2 each, "
            "matching the conditioned unrestricted weights."
        ),
    }

    # ------------------------------------------------------------------
    # D6. Counterexample restricted path6 horizon/budget 5 (C14): named raw
    # vs normalized conventions.  Declared restriction of the path6
    # growth-only world to {catalyze_3, grow_0, grow_2, nucleate_1, role_2,
    # role_4}, horizon 5, unit budget 5.  Dead-end prefixes make the base
    # horizon mass 1/2 and give budgeted completion mass Q=1/2 and
    # feasible-slice unrestricted mass Z=1/2 (Q=Z because budget never binds);
    # the budget never binds before horizon 5, so A_t=E_t on every
    # feasible prefix, rho=1, raw UE weights {1/6,1/12}, normalized and
    # conditioned weights {1/3,1/6}; a 1/6 word exposes the mixed identity
    # q_raw=P^cond*rho as 1/6 != 1/3 while the named raw and normalized
    # identities hold.
    # ------------------------------------------------------------------
    r6_base = make_restricted_path6_world()
    r6_budget = RESTRICTED_PATH6_BUDGET
    r6_horizon = RESTRICTED_PATH6_HORIZON
    r6_budgeted = GlobalBudgetWorld(r6_base, r6_budget)
    r6_base_recs = legal_words_with_data(r6_base, r6_horizon)
    r6_budget_recs = legal_words_with_data(r6_budgeted, r6_horizon)

    def r6_key(word: Tuple[str, ...]) -> str:
        return "".join(word)

    r6_base_pue_by_word = {
        r6_key(w): pu for w, _st, pu, _ps, _pr in r6_base_recs
    }
    r6_base_pus_by_word = {
        r6_key(w): ps for w, _st, _pu, ps, _pr in r6_base_recs
    }
    r6_budget_pue_by_word = {
        r6_key(w): pu for w, _st, pu, _ps, _pr in r6_budget_recs
    }
    r6_budget_pus_by_word = {
        r6_key(w): ps for w, _st, _pu, ps, _pr in r6_budget_recs
    }
    r6_base_keys = sorted(r6_base_pue_by_word)
    r6_budget_keys = sorted(r6_budget_pue_by_word)
    if r6_base_keys != r6_budget_keys:
        raise AssertionError(
            "restricted path6: budgeted words differ from restricted base words"
        )
    r6_z_ue = sum((r[2] for r in r6_base_recs), Fraction(0))
    r6_z_us = sum((r[3] for r in r6_base_recs), Fraction(0))
    r6_q_ue = sum((r[2] for r in r6_budget_recs), Fraction(0))
    r6_q_us = sum((r[3] for r in r6_budget_recs), Fraction(0))
    if (
        r6_z_ue != Fraction(1, 2)
        or r6_z_us != Fraction(1, 2)
        or r6_q_ue != Fraction(1, 2)
        or r6_q_us != Fraction(1, 2)
    ):
        raise AssertionError(
            "restricted path6: Z_UE=Z_US=Q_UE=Q_US should be 1/2"
        )
    r6_goal_word_count = sum(
        1 for r in r6_base_recs if r6_base.goal(r[1][-1])
    )
    if len(r6_base_recs) != 4 or r6_goal_word_count != 4:
        raise AssertionError(
            "restricted path6: expected 4 complete words, all goal words"
        )
    r6_cond_pue_by_word = {
        k: r6_base_pue_by_word[k] / r6_z_ue for k in r6_base_keys
    }
    r6_cond_pus_by_word = {
        k: r6_base_pus_by_word[k] / r6_z_us for k in r6_base_keys
    }
    r6_norm_pue_by_word = {
        k: r6_budget_pue_by_word[k] / r6_q_ue for k in r6_base_keys
    }
    r6_norm_pus_by_word = {
        k: r6_budget_pus_by_word[k] / r6_q_us for k in r6_base_keys
    }
    if set(r6_base_pue_by_word.values()) != {
        Fraction(1, 6), Fraction(1, 12)
    }:
        raise AssertionError(
            "restricted path6: raw UE weights should be 1/6 and 1/12"
        )
    if r6_base_pue_by_word != r6_budget_pue_by_word or r6_base_pus_by_word != r6_budget_pus_by_word:
        raise AssertionError(
            "restricted path6: budget 5 should not bind before horizon 5"
        )
    if r6_cond_pue_by_word != r6_norm_pue_by_word or r6_cond_pus_by_word != r6_norm_pus_by_word:
        raise AssertionError(
            "restricted path6: normalized and conditioned laws should coincide"
        )

    r6_ratio_by_word = {
        r6_key(w): law_ratio_terms(
            r6_base,
            r6_budgeted,
            w,
            Z_UE=r6_z_ue,
            Z_US=r6_z_us,
            Q_UE=r6_q_ue,
            Q_US=r6_q_us,
        )
        for w, _st, _pu, _ps, _pr in r6_budget_recs
    }
    if not all(
        t["rho_UE"] == Fraction(1)
        and t["rho_site"] == Fraction(1)
        and t["rho_within"] == Fraction(1)
        and t["rho_US"] == Fraction(1)
        and t["raw_identity_holds"]
        and t["normalized_identity_holds"]
        for t in r6_ratio_by_word.values()
    ):
        raise AssertionError(
            "restricted path6: rho should be 1 and both named identities hold"
        )
    r6_witness_words = [
        k for k in r6_base_keys if r6_base_pue_by_word[k] == Fraction(1, 6)
    ]
    if len(r6_witness_words) != 2:
        raise AssertionError("restricted path6: expected two raw-1/6 UE words")
    r6_witness_word = r6_witness_words[0]
    r6_witness_terms = r6_ratio_by_word[r6_witness_word]
    if not (
        r6_witness_terms["P_UE_raw"] == Fraction(1, 6)
        and r6_witness_terms["P_UE_cond"] == Fraction(1, 3)
        and r6_witness_terms["q_UE_raw"] == Fraction(1, 6)
        and r6_witness_terms["q_UE_norm"] == Fraction(1, 3)
        and r6_witness_terms["rho_UE"] == Fraction(1)
        and r6_witness_terms["mixed_identity_q_raw_equals_P_cond_rho_UE"]
        is False
    ):
        raise AssertionError(
            "restricted path6: witness word values should be raw 1/6, "
            "conditional 1/3, rho 1, mixed identity false"
        )

    r6_dead_ends: List[Dict[str, Any]] = []

    def r6_collect_dead(
        state: Any,
        prefix: Tuple[str, ...],
        mass_ue: Fraction,
        mass_us: Fraction,
    ) -> None:
        en_base = r6_base.enabled(state)
        budget_state = (state, r6_budget - len(prefix))
        en_budget = r6_budgeted.enabled(budget_state)
        if not en_base:
            if len(prefix) < r6_horizon:
                r6_dead_ends.append(
                    {
                        "prefix": list(prefix),
                        "prefix_key": r6_key(prefix),
                        "length": len(prefix),
                        "state": list(state),
                        "raw_UE_mass": fstr(mass_ue),
                        "raw_US_mass": fstr(mass_us),
                        "reason": (
                            "no enabled event in the restricted action subset "
                            "(dead end; no unaffordable event at an enabled "
                            "state)"
                        ),
                    }
                )
            return
        if len(prefix) == r6_horizon:
            return
        if list(en_budget) != list(en_base):
            raise AssertionError(
                "restricted path6: budget should not bind before horizon"
            )
        by_site: Dict[int, List[str]] = defaultdict(list)
        for e in en_base:
            by_site[r6_base.site(e)].append(e)
        for a in en_base:
            nxt = r6_base.apply(state, a)
            if nxt is None:
                raise AssertionError("restricted path6: enabled event failed")
            site = r6_base.site(a)
            r6_collect_dead(
                nxt,
                prefix + (a,),
                mass_ue * Fraction(1, len(en_base)),
                mass_us * Fraction(1, len(by_site) * len(by_site[site])),
            )

    r6_collect_dead(r6_base.initial, (), Fraction(1), Fraction(1))
    if len(r6_dead_ends) != 2:
        raise AssertionError("restricted path6: expected exactly two dead-end prefixes")
    if sum((Fraction(d["raw_UE_mass"]) for d in r6_dead_ends), Fraction(0)) != Fraction(1, 2):
        raise AssertionError("restricted path6: dead-end UE mass should be 1/2")
    if sum((Fraction(d["raw_US_mass"]) for d in r6_dead_ends), Fraction(0)) != Fraction(1, 2):
        raise AssertionError("restricted path6: dead-end US mass should be 1/2")

    r6_summary = fixed_length_summary(r6_budgeted, r6_horizon)
    if not (
        r6_summary["legal_word_count"] == 4
        and r6_summary["goal_word_count"] == 4
        and r6_summary["completion_mass_Q_UE"] == "1/2"
        and r6_summary["completion_mass_Q_US"] == "1/2"
        and r6_summary["P_UE_goal_raw"] == "1/2"
        and r6_summary["P_US_goal_raw"] == "1/2"
        and r6_summary["P_UE_goal"] == "1"
        and r6_summary["P_US_goal"] == "1"
        and r6_summary["min_goal_branch_product"] == 6
        and r6_summary["normalized_goal_b_min"] == "3"
    ):
        raise AssertionError("restricted path6: summary values mismatch")
    r6_selection = selection_accounting(
        r6_summary, None, r6_budgeted, r6_horizon
    )
    if not (
        r6_selection["P_UE_goal"] == "1"
        and r6_selection["min_goal_branch_product"] == "3"
        and r6_selection["raw_min_prefix_branch_product"] == 6
        and r6_selection["raw_prefix_product_times_p"] == "6"
        and r6_selection["raw_prefix_product_upper_bound_holds_exact"] is False
        and r6_selection["N_eff_exact"] == "3"
        and r6_selection["goal_word_count"] == 4
        and r6_selection["sandwich_holds_exact"] is True
    ):
        raise AssertionError("restricted path6: selection accounting mismatch")
    selection_rows["restricted_path6_budget5_horizon5"] = r6_selection

    r6_unrestricted_goal_pue_raw = sum(
        (r[2] for r in r6_base_recs if r6_base.goal(r[1][-1])), Fraction(0)
    )
    r6_unrestricted_goal_pus_raw = sum(
        (r[3] for r in r6_base_recs if r6_base.goal(r[1][-1])), Fraction(0)
    )
    r6_budget_goal_pue_raw = sum(
        (r[2] for r in r6_budget_recs if r6_budgeted.goal(r[1][-1])),
        Fraction(0),
    )
    r6_budget_goal_pus_raw = sum(
        (r[3] for r in r6_budget_recs if r6_budgeted.goal(r[1][-1])),
        Fraction(0),
    )
    r6_cond_goal_pue = r6_unrestricted_goal_pue_raw / r6_z_ue
    r6_cond_goal_pus = r6_unrestricted_goal_pus_raw / r6_z_us
    r6_budget_goal_pue_norm = r6_budget_goal_pue_raw / r6_q_ue
    r6_budget_goal_pus_norm = r6_budget_goal_pus_raw / r6_q_us
    r6_tv_raw_ue = sum(
        (
            abs(r6_budget_pue_by_word[k] - r6_cond_pue_by_word[k])
            for k in r6_base_keys
        ),
        Fraction(0),
    ) / 2
    r6_tv_norm_ue = sum(
        (
            abs(r6_norm_pue_by_word[k] - r6_cond_pue_by_word[k])
            for k in r6_base_keys
        ),
        Fraction(0),
    ) / 2
    r6_tv_raw_us = sum(
        (
            abs(r6_budget_pus_by_word[k] - r6_cond_pus_by_word[k])
            for k in r6_base_keys
        ),
        Fraction(0),
    ) / 2
    r6_tv_norm_us = sum(
        (
            abs(r6_norm_pus_by_word[k] - r6_cond_pus_by_word[k])
            for k in r6_base_keys
        ),
        Fraction(0),
    ) / 2
    if not (
        r6_cond_goal_pue == Fraction(1)
        and r6_cond_goal_pus == Fraction(1)
        and r6_budget_goal_pue_norm == Fraction(1)
        and r6_budget_goal_pus_norm == Fraction(1)
        and r6_budget_goal_pue_raw == Fraction(1, 2)
        and r6_budget_goal_pus_raw == Fraction(1, 2)
        and r6_tv_raw_ue == Fraction(1, 4)
        and r6_tv_norm_ue == Fraction(0)
        and r6_tv_raw_us == Fraction(1, 4)
        and r6_tv_norm_us == Fraction(0)
    ):
        raise AssertionError(
            "restricted path6: goal masses or TV values mismatch"
        )

    results["restricted_path6_budget5_counterexample"] = {
        "id": (
            "counterexample_restricted_path6_budget5_raw_vs_normalized_definitions"
        ),
        "name": (
            "Counterexample C14 restricted path6 horizon/budget 5 "
            "(Q=Z=1/2, raw UE 1/6, normalized/conditioned 1/3, rho=1)"
        ),
        "statement": (
            "The restricted path6 world with action subset "
            "{catalyze_3, grow_0, grow_2, nucleate_1, role_2, role_4} at "
            "horizon 5 and unit additive budget 5 has completion mass "
            "Q_UE=Q_US=1/2 from dead-end prefixes (the budget never binds). "
            "Raw unrestricted UE weights are (1/6,1/6,1/12,1/12), so the "
            "conditioned and normalized sequential UE weights are "
            "(1/3,1/3,1/6,1/6); rho_UE=rho_site=rho_within=rho_US=1 on every "
            "feasible word. The named raw identity is "
            "q_UE_raw=P^raw_UE*rho_UE (1/6=1/6*1) and the named normalized "
            "identity is q_UE_norm=P^cond_UE*rho_UE*(Z_UE/Q_UE) "
            "(1/3=1/3*1*(1/2)/(1/2)); mixing the normalized conditional "
            "P^cond_UE=1/3 into the raw identity would falsely assert "
            "1/6=(1/3)*1."
        ),
        "declared_restriction": {
            "base_world": (
                "Stage-1 path6 intact generational world restricted to the "
                "declared action subset"
            ),
            "unrestricted_reference": (
                "the same restricted action-subset world without the "
                "additive budget"
            ),
            "action_subset": list(RESTRICTED_PATH6_ACTIONS),
            "events_removed": "all disrupt actions and all other growth/role/catalyze/nucleate actions",
            "horizon": r6_horizon,
            "budget": r6_budget,
            "event_costs": "unit cost 1 for every action",
            "budget_binds_before_horizon": False,
            "supplied_calibration_restriction_only": True,
        },
        "summary": r6_summary,
        "selection_accounting": r6_selection,
        "unrestricted": {
            "legal_word_count": len(r6_base_recs),
            "goal_word_count": r6_goal_word_count,
            "legal_words": r6_base_keys,
            "P_UE_raw_by_word": {
                k: fstr(v) for k, v in r6_base_pue_by_word.items()
            },
            "P_US_raw_by_word": {
                k: fstr(v) for k, v in r6_base_pus_by_word.items()
            },
            "Z_UE": fstr(r6_z_ue),
            "Z_US": fstr(r6_z_us),
            "P_UE_cond_by_word": {
                k: fstr(v) for k, v in r6_cond_pue_by_word.items()
            },
            "P_US_cond_by_word": {
                k: fstr(v) for k, v in r6_cond_pus_by_word.items()
            },
            "goal_probability_P_UE_raw": fstr(r6_unrestricted_goal_pue_raw),
            "goal_probability_P_US_raw": fstr(r6_unrestricted_goal_pus_raw),
            "goal_probability_P_UE_cond": fstr(r6_cond_goal_pue),
            "goal_probability_P_US_cond": fstr(r6_cond_goal_pus),
        },
        "budgeted_sequential": {
            "legal_word_count": len(r6_budget_recs),
            "goal_word_count": r6_summary["goal_word_count"],
            "q_UE_raw_by_word": {
                k: fstr(v) for k, v in r6_budget_pue_by_word.items()
            },
            "q_US_raw_by_word": {
                k: fstr(v) for k, v in r6_budget_pus_by_word.items()
            },
            "Q_UE": fstr(r6_q_ue),
            "Q_US": fstr(r6_q_us),
            "q_UE_norm_by_word": {
                k: fstr(v) for k, v in r6_norm_pue_by_word.items()
            },
            "q_US_norm_by_word": {
                k: fstr(v) for k, v in r6_norm_pus_by_word.items()
            },
            "goal_probability_q_UE_raw": fstr(r6_budget_goal_pue_raw),
            "goal_probability_q_US_raw": fstr(r6_budget_goal_pus_raw),
            "goal_probability_q_UE_norm": fstr(r6_budget_goal_pue_norm),
            "goal_probability_q_US_norm": fstr(r6_budget_goal_pus_norm),
            "dead_end_prefixes": r6_dead_ends,
            "early_termination_mass_UE": fstr(1 - r6_q_ue),
            "early_termination_mass_US": fstr(1 - r6_q_us),
            "termination_reason": (
                "dead-end prefix states with no enabled event in the "
                "restricted action subset; the unit budget 5 is never "
                "exhausted before horizon 5"
            ),
        },
        "ratio_diagnostics": {
            "rho_UE_by_word": {
                k: fstr(t["rho_UE"]) for k, t in r6_ratio_by_word.items()
            },
            "rho_site_by_word": {
                k: fstr(t["rho_site"]) for k, t in r6_ratio_by_word.items()
            },
            "rho_within_by_word": {
                k: fstr(t["rho_within"]) for k, t in r6_ratio_by_word.items()
            },
            "rho_US_by_word": {
                k: fstr(t["rho_US"]) for k, t in r6_ratio_by_word.items()
            },
            "rho_UE_constant": True,
            "rho_site_constant": True,
            "rho_within_constant": True,
            "rho_US_constant": True,
            "Z_UE": fstr(r6_z_ue),
            "Z_US": fstr(r6_z_us),
            "Q_UE": fstr(r6_q_ue),
            "Q_US": fstr(r6_q_us),
            "Q_equals_Z": True,
            "Q_equals_one": False,
            "raw_identity_holds_by_word": True,
            "normalized_identity_holds_by_word": True,
            "identity_witness": {
                "word": r6_witness_word,
                "P_UE_raw": fstr(r6_witness_terms["P_UE_raw"]),
                "P_UE_cond": fstr(r6_witness_terms["P_UE_cond"]),
                "q_UE_raw": fstr(r6_witness_terms["q_UE_raw"]),
                "q_UE_norm": fstr(r6_witness_terms["q_UE_norm"]),
                "rho_UE": fstr(r6_witness_terms["rho_UE"]),
                "Z_UE": fstr(r6_z_ue),
                "Q_UE": fstr(r6_q_ue),
                "raw_identity": (
                    "q_UE_raw = P^raw_UE * rho_UE = 1/6 * 1 = 1/6"
                ),
                "normalized_identity": (
                    "q_UE_norm = P^cond_UE * rho_UE * (Z_UE/Q_UE) "
                    "= 1/3 * 1 * (1/2)/(1/2) = 1/3"
                ),
                "mixed_identity_q_raw_equals_P_cond_rho_UE": r6_witness_terms[
                    "mixed_identity_q_raw_equals_P_cond_rho_UE"
                ],
                "mixed_identity_value_if_normalized_used": "1/3",
            },
        },
        "comparison": {
            "raw_q_UE_equals_P_UE_cond": False,
            "raw_q_US_equals_P_US_cond": False,
            "normalized_q_UE_equals_P_UE_cond": True,
            "normalized_q_US_equals_P_US_cond": True,
            "TV_raw_q_UE_vs_P_UE_cond": fstr(r6_tv_raw_ue),
            "TV_normalized_q_UE_vs_P_UE_cond": fstr(r6_tv_norm_ue),
            "TV_raw_q_US_vs_P_US_cond": fstr(r6_tv_raw_us),
            "TV_normalized_q_US_vs_P_US_cond": fstr(r6_tv_norm_us),
            "rho_constant_one_with_Q_equals_Z_half": True,
            "raw_differs_from_conditioned_because_Z_lt_1_not_Q_lt_Z": True,
        },
        "explanation": (
            "The retained action subset makes the tree at depth 1 branch "
            "three ways (grow_0, grow_2, role_2); grow_0 then grow_2 and "
            "grow_2 then grow_0 reach (2,2,2,0,0,0), where no retained "
            "action is enabled, terminating with raw UE masses 1/6 and 1/3 "
            "(total 1/2). Every length-5 word costs 5, so the budget 5 never "
            "binds: A_t=E_t on every feasible prefix and rho=1. Thus "
            "P^raw_UE=q_UE in {1/6, 1/12}, Z_UE=Q_UE=1/2, conditioned and "
            "normalized weights are {1/3, 1/6}. For the 1/6 UE word, "
            "q_UE_raw=P^raw_UE*rho_UE=1/6 and "
            "q_UE_norm=P^cond_UE*rho_UE*(Z_UE/Q_UE)=1/3, while the mixed "
            "reading q_UE_raw=P^cond_UE*rho_UE would give 1/6=1/3. The P_US "
            "weights differ (1/4,1/8,1/16,1/16) but obey the same identities "
            "with Z_US=Q_US=1/2 and rho_US=1."
        ),
    }

    # Compact executable witnesses for the distinction between reaching the
    # horizon, reaching the horizon within budget (Z_L), and budgeted
    # sequential completion (Q_L).  Z_L is the unrestricted raw mass on the
    # feasible horizon slice H_L^R, not the bare horizon-reaching probability;
    # Z_L and Q_L refer to different laws and events and need not be equal.
    results["horizon_vs_feasible_mass_distinction"] = {
        "definition": (
            "unrestricted_horizon_mass_L = sum over all base-legal length-L "
            "words of P^raw_L(w) (probability the unrestricted local-clock run "
            "reaches horizon L, early dead ends dropped); "
            "feasible_slice_mass_Z_L = sum over H_L^R of P^raw_L(w) "
            "(probability it reaches horizon L within budget at every prefix); "
            "budgeted_completion_mass_Q_L = sum over H_L^R of q_L(w) "
            "(probability budgeted sequential selection takes all L steps "
            "without early termination). Z_L is not the bare horizon mass and "
            "Z_L need not equal Q_L."
        ),
        "witnesses": {
            "C10": {
                "world": "four_event_budget_1_6_vs_1_5",
                "horizon": FOUR_EVENT_HORIZON,
                "budget": FOUR_EVENT_BUDGET,
                **horizon_vs_feasible_mass_record(
                    ce_base_recs, ce_feasible_recs, ce_budget_recs
                ),
            },
            "C11": {
                "world": "affordable_branch_1_2_vs_1_2",
                "horizon": AFFORDABLE_BRANCH_HORIZON,
                "budget": AFFORDABLE_BRANCH_BUDGET,
                **horizon_vs_feasible_mass_record(
                    ce2_base_recs, ce2_feasible_recs, ce2_budget_recs
                ),
            },
            "C12": {
                "world": "site_branching_within_site_selection",
                "horizon": SITE_BRANCHING_HORIZON,
                "budget": SITE_BRANCHING_BUDGET,
                **horizon_vs_feasible_mass_record(
                    ce3_base_recs, ce3_feasible_recs, ce3_budget_recs
                ),
            },
            "C13": {
                "world": "early_termination_mass",
                "horizon": EARLY_TERMINATION_HORIZON,
                "budget": EARLY_TERMINATION_BUDGET,
                **horizon_vs_feasible_mass_record(
                    ce4_base_recs, ce4_feasible_recs, ce4_budget_recs
                ),
            },
            "C14": {
                "world": "restricted_path6_budget5_horizon5",
                "horizon": RESTRICTED_PATH6_HORIZON,
                "budget": RESTRICTED_PATH6_BUDGET,
                **horizon_vs_feasible_mass_record(
                    r6_base_recs, r6_base_recs, r6_budget_recs
                ),
            },
        },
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
                    summary, trs["operational"], ps_g, L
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
                "slice. Law conventions (corrected): raw unrestricted per-word "
                "weights P^raw_UE(w)=prod_t 1/|E_t| and P^raw_US(w)="
                "prod_t 1/(|S_t|*|E_{e_t,t}|) have feasible-slice unrestricted "
                "masses Z_UE=sum P^raw_UE, Z_US=sum P^raw_US on H_L^R; Z_L is "
                "the probability an unrestricted local-clock run reaches "
                "horizon L AND stays within budget at every prefix (not the "
                "bare horizon-reaching probability and not the budgeted "
                "completion mass Q_L); P^cond=P^raw/Z are the normalized "
                "conditional unrestricted laws. Raw sequential "
                "subprobability weights q_UE(w)=prod_t 1/|A_t| and q_US(w)="
                "prod_t 1/(|S_A_t|*|A_{e_t,t}|) have budgeted completion masses "
                "Q_UE, Q_US (probability budgeted selection takes all L steps "
                "without early termination); Z_L and Q_L need not agree "
                "(C10: base horizon mass 1, Z=5/6, Q=1; C11: Z=1/2, Q=1; C12: "
                "Z_UE=2/3, Z_US=3/4, Q=1; C13: Z=1/3, Q=2/3; C14: Z=Q=1/2); "
                "q^norm=q/Q is the normalized sequential fixed-horizon law. "
                "Ratio products: rho_UE=prod_t |E_t|/|A_t|, rho_site="
                "prod_t |S_t|/|S_A_t|, rho_within=prod_t |E_{e_t,t}|/"
                "|A_{e_t,t}|, rho_US=rho_site*rho_within. Exact identities: "
                "q_UE=P^raw_UE*rho_UE, q_US=P^raw_US*rho_US; "
                "q^norm_L=P^cond_L*rho_L*(Z_L/Q_L). Raw sequential equals "
                "conditioned unrestricted (q_L=P^cond_L) iff rho_L=1/Z_L on "
                "the feasible slice (which implies Q_L=1); raw sequential "
                "equals raw unrestricted (q_L=P^raw_L) iff rho_L=1 (then "
                "Q_L=Z_L); normalized sequential equals conditioned unrestricted "
                "iff rho_L is constant over feasible words (constant Q_L/Z_L, "
                "not necessarily 1/Z_L). Constant event-count ratio does not "
                "imply constant P_US ratio: Counterexample site branching has "
                "rho_UE=3/2 and rho_site=1 constant while rho_US is 2 vs 1 "
                "and P_US is (1/2,1/2) vs conditioned (1/3,2/3). Constant rho "
                "with Q<1 leaves raw weights unequal but normalized weights "
                "equal: Counterexample early termination has rho=2 constant, "
                "Z=1/3, Q=2/3; raw weights (1/3,1/3) vs conditioned "
                "(1/2,1/2), normalized (1/2,1/2). Counterexample 1/2 vs 1/2 "
                "has rho_UE=rho_US=2, Q=1, Z=1/2, so raw and normalized laws "
                "both assign 1/2 to ac and bc; an affordable-set change is not "
                "sufficient. Counterexample 1/6 vs 1/5 has nonconstant rho "
                "(1 vs 3/2), Q=1, and differs. Counterexample restricted path6 "
                "budget 5 has Z=Q=1/2 and rho=1 constant: raw UE 1/6, "
                "conditioned/normalized 1/3; the named identities hold while "
                "the mixed reading q_raw=P^cond*rho fails (1/6 != 1/3)."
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
                "Counterexample 1/6 vs 1/5. Exact identities under the named "
                "raw/normalized conventions: raw unrestricted weights "
                "P^raw_UE(w)=prod_t 1/|E_t|, P^raw_US(w)=prod_t "
                "1/(|S_t|*|E_{e_t,t}|) with feasible-slice unrestricted "
                "masses Z_UE,Z_US (probability unrestricted run reaches "
                "horizon L within budget; Z_L=1 iff every unrestricted branch "
                "reaches horizon L and stays resource-feasible through L; "
                "distinct from the budgeted completion mass Q_L); raw sequential "
                "weights q_UE(w)=prod_t 1/|A_t|, q_US(w)=prod_t "
                "1/(|S_A_t|*|A_{e_t,t}|) with budgeted completion masses "
                "Q_UE,Q_US (probability budgeted selection takes all L steps "
                "without early termination); Z_L and Q_L need not agree (C10: "
                "base horizon mass 1, Z=5/6, Q=1; C13: Z=1/3, Q=2/3; C14: "
                "Z=Q=1/2); normalized conditional laws P^cond=P^raw/Z and "
                "q^norm=q/Q. With "
                "rho_UE(w)=prod_t |E_t|/|A_t| and rho_US(w)=rho_site(w)*"
                "rho_within(w), rho_site=prod_t |S_t|/|S_A_t|, "
                "rho_within=prod_t |E_{e_t,t}|/|A_{e_t,t}|: "
                "q_L(w)=P^raw_L(w)*rho_L(w) and "
                "q^norm_L(w)=P^cond_L(w)*rho_L(w)*(Z_L/Q_L). Raw sequential "
                "equals conditioned unrestricted (q_L=P^cond_L) iff "
                "rho_L=1/Z_L on the feasible slice (hence Q_L=1); raw "
                "sequential equals raw unrestricted (q_L=P^raw_L) iff rho_L=1; "
                "normalized sequential equals conditioned unrestricted iff the "
                "relevant rho_L is constant (constant Q_L/Z_L). Counterexample "
                "site branching has constant rho_UE=3/2 and rho_site=1 but "
                "nonconstant rho_US (2 vs 1), so P_US differs while P_UE "
                "agrees; Counterexample early termination has constant rho=2 "
                "with Q=2/3<1, so raw weights differ while normalized weights "
                "agree; Counterexample 1/2 vs 1/2 has rho=2 constant, Q=1 and "
                "agrees; Counterexample 1/6 vs 1/5 has nonconstant rho and "
                "differs; Counterexample restricted path6 budget 5 has "
                "Q=Z=1/2, rho=1 constant, raw UE 1/6 and conditioned/normalized "
                "1/3, so the raw and normalized identities hold while the mixed "
                "reading q_raw=P^cond*rho fails. Round3Lean formalises only "
                "the narrower feasibility/endpoint/cost/remaining-budget "
                "quotient core."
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
        "counterexample_site_branching_ratio_omits_within_site_selection": {
            "name": results["site_branching_law_ratio_counterexample"]["name"],
            "rho_UE_by_word": results[
                "site_branching_law_ratio_counterexample"
            ]["ratio_diagnostics"]["rho_UE_by_word"],
            "rho_site_by_word": results[
                "site_branching_law_ratio_counterexample"
            ]["ratio_diagnostics"]["rho_site_by_word"],
            "rho_within_by_word": results[
                "site_branching_law_ratio_counterexample"
            ]["ratio_diagnostics"]["rho_within_by_word"],
            "rho_US_by_word": results[
                "site_branching_law_ratio_counterexample"
            ]["ratio_diagnostics"]["rho_US_by_word"],
            "conditioned_word_weights_P_US": results[
                "site_branching_law_ratio_counterexample"
            ]["feasible_slice"]["conditioned_word_weights_P_US"],
            "budgeted_raw_word_weights_P_US": results[
                "site_branching_law_ratio_counterexample"
            ]["budgeted_sequential"]["raw_word_weights_P_US"],
            "raw_P_UE_equals_conditioned": results[
                "site_branching_law_ratio_counterexample"
            ]["comparison"]["raw_P_UE_equals_conditioned"],
            "raw_P_US_equals_conditioned": results[
                "site_branching_law_ratio_counterexample"
            ]["comparison"]["raw_P_US_equals_conditioned"],
        },
        "counterexample_early_termination_mass_constant_rho_not_sufficient_raw": {
            "name": results["early_termination_mass_counterexample"]["name"],
            "rho_UE_by_word": results[
                "early_termination_mass_counterexample"
            ]["ratio_diagnostics"]["rho_UE_by_word"],
            "rho_US_by_word": results[
                "early_termination_mass_counterexample"
            ]["ratio_diagnostics"]["rho_US_by_word"],
            "completion_mass_Q_P_UE": results[
                "early_termination_mass_counterexample"
            ]["budgeted_sequential"]["completion_mass_Q_P_UE"],
            "raw_word_weights_P_UE": results[
                "early_termination_mass_counterexample"
            ]["budgeted_sequential"]["raw_word_weights_P_UE"],
            "normalized_word_weights_P_UE": results[
                "early_termination_mass_counterexample"
            ]["budgeted_sequential"]["normalized_word_weights_P_UE"],
            "conditioned_word_weights_P_UE": results[
                "early_termination_mass_counterexample"
            ]["feasible_slice"]["conditioned_word_weights_P_UE"],
            "raw_P_UE_equals_conditioned": results[
                "early_termination_mass_counterexample"
            ]["comparison"]["raw_P_UE_equals_conditioned"],
            "normalized_P_UE_equals_conditioned": results[
                "early_termination_mass_counterexample"
            ]["comparison"]["normalized_P_UE_equals_conditioned"],
            "counterexample_statement": results[
                "early_termination_mass_counterexample"
            ]["statement"],
        },
        "counterexample_restricted_path6_budget5_raw_vs_normalized": {
            "name": results["restricted_path6_budget5_counterexample"]["name"],
            "action_subset": results["restricted_path6_budget5_counterexample"][
                "declared_restriction"
            ]["action_subset"],
            "horizon": results["restricted_path6_budget5_counterexample"][
                "declared_restriction"
            ]["horizon"],
            "budget": results["restricted_path6_budget5_counterexample"][
                "declared_restriction"
            ]["budget"],
            "Z_UE": results["restricted_path6_budget5_counterexample"][
                "ratio_diagnostics"
            ]["Z_UE"],
            "Q_UE": results["restricted_path6_budget5_counterexample"][
                "ratio_diagnostics"
            ]["Q_UE"],
            "rho_UE_by_word": results[
                "restricted_path6_budget5_counterexample"
            ]["ratio_diagnostics"]["rho_UE_by_word"],
            "identity_witness": results[
                "restricted_path6_budget5_counterexample"
            ]["ratio_diagnostics"]["identity_witness"],
            "raw_identity_holds_by_word": results[
                "restricted_path6_budget5_counterexample"
            ]["ratio_diagnostics"]["raw_identity_holds_by_word"],
            "normalized_identity_holds_by_word": results[
                "restricted_path6_budget5_counterexample"
            ]["ratio_diagnostics"]["normalized_identity_holds_by_word"],
            "raw_q_UE_equals_P_UE_cond": results[
                "restricted_path6_budget5_counterexample"
            ]["comparison"]["raw_q_UE_equals_P_UE_cond"],
            "normalized_q_UE_equals_P_UE_cond": results[
                "restricted_path6_budget5_counterexample"
            ]["comparison"]["normalized_q_UE_equals_P_UE_cond"],
            "counterexample_statement": results[
                "restricted_path6_budget5_counterexample"
            ]["statement"],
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
