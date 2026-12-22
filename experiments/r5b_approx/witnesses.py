"""Bounded exact witness computations for Round 5B lane 3.

All searches here are deliberately bounded to small explicit classes:
  * stationary candidates k<=2 on binary two-state regions (4 + 256 tables),
  * stationary candidates k<=2 on one-input three-state regions (16 tables),
  * one-state-per-layer layered schedules for horizons up to 6,
  * static T=1 quantizers up to k=3 on M<=4 states.
No unverified asymptotic claim is derived from these finite computations.
"""

from __future__ import annotations

import itertools
from collections import Counter
from fractions import Fraction
from typing import Any, Hashable, Mapping, Sequence

from experiments.contextual_theory.model import (
    MealyMachine,
    product_region,
)

from . import fixtures as F
from .model import (
    Candidate,
    InputLaw,
    LayeredCandidate,
    additive_tuple_distance,
    candidate_signature,
    coupled_trace,
    curve_from_reports,
    delta_acceptance,
    discrete_distance,
    enumerate_stationary_candidates,
    evaluate_candidate,
    evaluate_layered_candidate,
    fixed_word_law,
    full_machine_storage_bits,
    total_variation,
    uniform_iid_law,
    validate_layered_candidate,
)


# ---------------------------------------------------------------------------
# Lightweight exact metrics for bounded scans
# ---------------------------------------------------------------------------


def _fast_metrics(
    region: MealyMachine,
    env: Any,
    candidate: Candidate,
    horizon: int,
    law: InputLaw,
) -> dict[str, Any]:
    """Exact mixture/worst metrics without per-start reporting or BFS costs."""
    pairs = [(s0, q0) for s0 in region.initial for q0 in env.initial]
    words = [w for w, p in law.weights.items() if p > 0]
    worst_trace = 0
    worst_step = 0
    per_pair_tv: list[Fraction] = []
    pair_expected: list[Fraction] = []
    mix_true: Counter[tuple[Any, ...]] = Counter()
    mix_rep: Counter[tuple[Any, ...]] = Counter()
    for s0, q0 in pairs:
        rep_start = candidate.initial_map[s0]
        true_dist: Counter[tuple[Any, ...]] = Counter()
        rep_dist: Counter[tuple[Any, ...]] = Counter()
        exp = Fraction(0)
        for word in words:
            p = law.weights[word]
            true_trace = coupled_trace(region, env, s0, q0, word)
            rep_trace = coupled_trace(candidate.machine, env, rep_start, q0, word)
            dists = [discrete_distance(a, b) for a, b in zip(true_trace, rep_trace)]
            trace_err = sum(dists)
            worst_trace = max(worst_trace, trace_err)
            worst_step = max(worst_step, max(dists) if dists else 0)
            exp += p * trace_err
            true_dist[true_trace] += p
            rep_dist[rep_trace] += p
        per_pair_tv.append(total_variation(true_dist, rep_dist))
        pair_expected.append(exp)
        for trace, p in true_dist.items():
            mix_true[trace] += p / len(pairs)
        for trace, p in rep_dist.items():
            mix_rep[trace] += p / len(pairs)
    n = len(pairs)
    return {
        "worst_trace": worst_trace,
        "worst_step": worst_step,
        "distribution_tv": total_variation(mix_true, mix_rep),
        "distribution_tv_worst_start": max(per_pair_tv),
        "expected_hamming": sum(pair_expected, Fraction(0)) / n,
        "expected_hamming_worst_start": max(pair_expected),
    }


def _one_state_candidate(region: MealyMachine, values: Sequence[Any], name: str | None = None) -> Candidate:
    A = tuple(region.inputs)
    B = tuple(region.outputs)
    lam = dict(zip(A, values))
    machine = MealyMachine(
        name=name or f"one_state_{tuple(values)}",
        states=(0,),
        inputs=A,
        outputs=B,
        transition={(0, a): 0 for a in A},
        output={(0, a): lam[a] for a in A},
        initial=(0,),
    )
    return Candidate(
        name=name or f"one_state_{tuple(values)}",
        machine=machine,
        initial_map={s0: 0 for s0 in region.initial},
    )


# ---------------------------------------------------------------------------
# 1. Parity-accumulator error-vs-cost curves and law/horizon separation
# ---------------------------------------------------------------------------


def parity_curves() -> dict[str, Any]:
    region = F.parity_accumulate()
    env = F.full_env(region.inputs, region.outputs)
    horizons = (2, 3)
    uniform_reports: dict[str, Any] = {}
    candidate_tables: dict[str, Any] = {}
    law_reports: dict[str, Any] = {}
    identity = F.identity_candidate(region)

    for T in horizons:
        uniform = uniform_iid_law(env.external_inputs, T)
        reports: list[dict[str, Any]] = []
        for k in (1, 2):
            for cand in enumerate_stationary_candidates(region, k):
                reports.append(evaluate_candidate(region, env, cand, T, uniform))
        identity_report = evaluate_candidate(region, env, identity, T, uniform)
        reports.append(identity_report)
        uniform_reports[f"T{T}"] = {
            "reports_count": len(reports),
            "curve_worst_trace_by_persistent_bits": _jsonable_curve(
                curve_from_reports(
                    reports,
                    lambda r: r["worst_trace"],
                    lambda r: r["costs"]["persistent_bits"],
                )
            ),
            "curve_tv_by_persistent_bits": _jsonable_curve(
                curve_from_reports(
                    reports,
                    lambda r: r["distribution_tv"],
                    lambda r: r["costs"]["persistent_bits"],
                )
            ),
            "curve_expected_hamming_by_persistent_bits": _jsonable_curve(
                curve_from_reports(
                    reports,
                    lambda r: r["expected_hamming"],
                    lambda r: r["costs"]["persistent_bits"],
                )
            ),
            "curve_worst_trace_by_total_storage_free_initial": _jsonable_curve(
                curve_from_reports(
                    reports,
                    lambda r: r["worst_trace"],
                    lambda r: r["costs"]["total_storage_bits_free_initial"],
                )
            ),
            "identity_costs": identity_report["costs"],
            "identity_reachability": identity_report["reachability"],
            "delta_table": {
                str(delta): {
                    report["candidate"]: delta_acceptance(report, delta)
                    for report in reports
                    if report["reachability"]["replacement_states_reachable"] == 1
                    or report["candidate"] == identity.name
                }
                for delta in (Fraction(0), Fraction(1, 4), Fraction(1, 2), Fraction(3, 4), Fraction(1))
            },
        }
        # Full one-state candidate table under the uniform law.
        rows = {}
        for values in itertools.product(region.outputs, repeat=len(region.inputs)):
            cand = _one_state_candidate(region, values)
            report = evaluate_candidate(region, env, cand, T, uniform)
            rows[cand.name] = {
                "values": values,
                "worst_step": report["worst_step"],
                "worst_trace": report["worst_trace"],
                "worst_trace_rate": str(report["worst_trace_rate"]),
                "distribution_tv": str(report["distribution_tv"]),
                "expected_hamming": str(report["expected_hamming"]),
                "expected_hamming_rate": str(report["expected_hamming_rate"]),
                "k_reach": report["reachability"]["replacement_states_reachable"],
                "costs": report["costs"],
            }
        candidate_tables[f"T{T}_uniform"] = rows

        # Law independence checks on explicit words.
        law_rows = {}
        laws = [
            uniform_iid_law(env.external_inputs, T),
            fixed_word_law((0,) * T, name=f"fixed_zero_T{T}"),
            fixed_word_law(tuple(i % 2 for i in range(T)), name=f"fixed_alternating_T{T}"),
        ]
        for law in laws:
            one_state = {}
            for values in itertools.product(region.outputs, repeat=len(region.inputs)):
                cand = _one_state_candidate(region, values)
                report = evaluate_candidate(region, env, cand, T, law)
                one_state[cand.name] = {
                    "worst_trace": report["worst_trace"],
                    "distribution_tv": str(report["distribution_tv"]),
                    "expected_hamming": str(report["expected_hamming"]),
                }
            law_rows[law.name] = one_state
        law_reports[f"T{T}"] = law_rows

    # Headline witness facts.
    uniform_T2_rows = candidate_tables["T2_uniform"]
    map_a = uniform_T2_rows["one_state_(0, 1)"]
    const0 = uniform_T2_rows["one_state_(0, 0)"]
    map_not = uniform_T2_rows["one_state_(1, 0)"]
    return {
        "region": "R_parity_accumulate",
        "environment": "E_full (singleton, external inputs {0,1}, raw output observation)",
        "uniform_reports": uniform_reports,
        "one_state_tables": candidate_tables,
        "law_reports": law_reports,
        "headline": {
            "T2_uniform_zero_tv_at_zero_bits": map_a["distribution_tv"] == "0",
            "T2_uniform_zero_bits_pointwise_worst_trace": map_a["worst_trace"],
            "T2_uniform_expected_hamming_at_zero_bits": map_a["expected_hamming"],
            "T2_exact_pointwise_requires_persistent_bits": 1,
            "T2_exact_identity_total_storage_free_initial": uniform_reports["T2"]["identity_costs"][
                "total_storage_bits_free_initial"
            ],
            "T2_fixed_zero_exact_pointwise_at_zero_bits": law_reports["T2"]["fixed_zero_T2"][
                "one_state_(0, 0)"
            ]["worst_trace"]
            == 0,
            "T2_fixed_alternating_exact_pointwise_at_zero_bits": law_reports["T2"][
                "fixed_alternating_T2"
            ]["one_state_(0, 1)"]["worst_trace"]
            == 0,
            "T3_uniform_zero_tv_at_zero_bits": candidate_tables["T3_uniform"]["one_state_(0, 1)"][
                "distribution_tv"
            ]
            == "0",
            "T2_tv_vs_expected_ordering_reversal": {
                "candidate_low_tv": "one_state_(1, 0)",
                "candidate_low_expected_hamming": "one_state_(0, 0)",
                "low_tv_value": map_not["distribution_tv"],
                "high_tv_value": const0["distribution_tv"],
                "low_tv_expected_hamming": map_not["expected_hamming"],
                "high_tv_expected_hamming": const0["expected_hamming"],
                "reversed": (
                    Fraction(map_not["distribution_tv"]) < Fraction(const0["distribution_tv"])
                    and Fraction(map_not["expected_hamming"]) > Fraction(const0["expected_hamming"])
                ),
            },
            "law_dependence": {
                "map_(1,0)_T2_uniform_tv": uniform_T2_rows["one_state_(1, 0)"][
                    "distribution_tv"
                ],
                "map_(1,0)_T2_fixed_zero_tv": law_reports["T2"]["fixed_zero_T2"][
                    "one_state_(1, 0)"
                ]["distribution_tv"],
                "map_(0,0)_T2_uniform_tv": uniform_T2_rows["one_state_(0, 0)"][
                    "distribution_tv"
                ],
                "map_(0,0)_T2_fixed_zero_tv": law_reports["T2"]["fixed_zero_T2"][
                    "one_state_(0, 0)"
                ]["distribution_tv"],
            },
        },
    }


# ---------------------------------------------------------------------------
# 2. Toggle: finite-horizon exactness, stationary vs layered storage reversal
# ---------------------------------------------------------------------------


def layered_schedule_candidates(
    region: MealyMachine,
    horizon: int,
    outputs: Sequence[Hashable],
) -> list[LayeredCandidate]:
    """All one-state-per-layer layered candidates with a fixed output schedule."""
    x = region.inputs[0]
    result: list[LayeredCandidate] = []
    for schedule in itertools.product(outputs, repeat=horizon):
        result.append(
            LayeredCandidate(
                name="layered_" + "".join(map(repr, schedule)),
                horizon=horizon,
                inputs=tuple(region.inputs),
                outputs=tuple(region.outputs),
                layer_states=tuple((0,) for _ in range(horizon)),
                output=tuple({(0, x): schedule[t]} for t in range(horizon)),
                transition=tuple(
                    {(0, x): 0} if t + 1 < horizon else {}
                    for t in range(horizon)
                ),
                initial_map={s0: 0 for s0 in region.initial},
            )
        )
    return result


def toggle_stationary_layered_curves() -> dict[str, Any]:
    region = F.toggler_autonomous()
    env = F.fixed_input_env(0, region.outputs, external_inputs=(0,), name="E_fixed0_toggle")
    full_storage = full_machine_storage_bits(region)
    rows = []
    reversal = None
    for T in range(1, 7):
        law = fixed_word_law((0,) * T)
        stationary_best: dict[int, dict[str, Any]] = {}
        all_stationary_reports = []
        for k in (1, 2):
            for cand in enumerate_stationary_candidates(region, k):
                report = evaluate_candidate(region, env, cand, T, law)
                all_stationary_reports.append(report)
                k_reach = report["reachability"]["replacement_states_reachable"]
                key = (report["worst_trace"], report["expected_hamming"], report["candidate"])
                if k_reach not in stationary_best or key < (
                    stationary_best[k_reach]["worst_trace"],
                    stationary_best[k_reach]["expected_hamming"],
                    stationary_best[k_reach]["candidate"],
                ):
                    stationary_best[k_reach] = report
        layered_reports = []
        for cand in layered_schedule_candidates(region, T, region.outputs):
            validate_layered_candidate(region, cand)
            layered_reports.append(evaluate_layered_candidate(region, env, cand, law))
        best_layered = min(
            layered_reports,
            key=lambda r: (r["worst_trace"], r["expected_hamming"], r["candidate"]),
        )
        exact_reports = [r for r in all_stationary_reports if r["worst_trace"] == 0]
        stationary_exact = min(
            exact_reports,
            key=lambda r: (
                r["costs"]["persistent_bits"],
                r["costs"]["total_storage_bits_free_initial"],
                r["candidate"],
            ),
        ) if exact_reports else None
        row = {
            "T": T,
            "stationary_by_reachable_states": {
                str(k): {
                    "worst_trace": r["worst_trace"],
                    "expected_hamming": str(r["expected_hamming"]),
                    "distribution_tv": str(r["distribution_tv"]),
                    "persistent_bits": r["costs"]["persistent_bits"],
                    "table_bits": r["costs"]["table_bits"],
                    "total_storage_free_initial": r["costs"]["total_storage_bits_free_initial"],
                    "candidate": r["candidate"],
                }
                for k, r in sorted(stationary_best.items())
            },
            "stationary_exact_storage": None
            if stationary_exact is None
            else {
                "persistent_bits": stationary_exact["costs"]["persistent_bits"],
                "table_bits": stationary_exact["costs"]["table_bits"],
                "total_storage_free_initial": stationary_exact["costs"][
                    "total_storage_bits_free_initial"
                ],
                "candidate": stationary_exact["candidate"],
            },
            "layered_exact": {
                "worst_trace": best_layered["worst_trace"],
                "expected_hamming": str(best_layered["expected_hamming"]),
                "persistent_bits": best_layered["costs"]["persistent_bits"],
                "table_bits": best_layered["costs"]["table_bits"],
                "total_storage_free_initial": best_layered["costs"][
                    "total_storage_bits_free_initial"
                ],
                "layer_counts": list(best_layered["costs"]["layer_reachable_counts"]),
                "candidate": best_layered["candidate"],
            },
        }
        row["zero_bit_stationary_exact_exists"] = (
            1 in stationary_best and stationary_best[1]["worst_trace"] == 0
        )
        rows.append(row)
        # Check reversal between persistent bits and total storage at equal error 0.
        sp = stationary_exact["costs"]["persistent_bits"]
        st = stationary_exact["costs"]["total_storage_bits_free_initial"]
        lp = best_layered["costs"]["persistent_bits"]
        lt = best_layered["costs"]["total_storage_bits_free_initial"]
        if lp < sp and lt > st and reversal is None:
            reversal = {
                "T": T,
                "layered_persistent_bits": lp,
                "stationary_persistent_bits": sp,
                "layered_total_storage": lt,
                "stationary_total_storage": st,
                "both_worst_trace_zero": (
                    best_layered["worst_trace"] == 0 and stationary_exact["worst_trace"] == 0
                ),
            }
    return {
        "region": "R_toggler_autonomous",
        "environment": "E_fixed0 (singleton, external input 0, fixed interface input 0, raw output)",
        "full_machine_storage": full_storage,
        "rows": rows,
        "headline": {
            "stationary_zero_bit_exact_T1": rows[0].get("zero_bit_stationary_exact_exists"),
            "stationary_zero_bit_exact_T2": rows[1]["stationary_by_reachable_states"]["1"][
                "worst_trace"
            ]
            == 0,
            "persistent_vs_total_storage_reversal": reversal,
        },
    }


# ---------------------------------------------------------------------------
# 3. Initial-ensemble accounting: state bits vs charged total storage
# ---------------------------------------------------------------------------


def _cycle4_accounting_candidate(k: int, mapping: Sequence[int], outputs: Sequence[int], name: str) -> Candidate:
    states = tuple(range(k))
    A = (0,)
    outs = tuple(range(4))
    machine = MealyMachine(
        name=name,
        states=states,
        inputs=A,
        outputs=outs,
        transition={(s, 0): s for s in states},
        output={(s, 0): outputs[s] for s in states},
        initial=(0,),
    )
    return Candidate(
        name=name,
        machine=machine,
        initial_map={s0: mapping[s0] for s0 in (0, 1, 2, 3)},
    )


def cycle4_initial_ensemble_accounting() -> dict[str, Any]:
    region = F.cycle4(initial=(0, 1, 2, 3))
    env = F.fixed_input_env(0, region.outputs, external_inputs=(0,), name="E_fixed0_cycle4")
    law = fixed_word_law((0,))
    full_storage = full_machine_storage_bits(region)
    rows = {}

    # k=1 and k=2: exhaustive over the small declared candidate spaces.
    for k in (1, 2):
        best = None
        checked = 0
        for cand in enumerate_stationary_candidates(region, k):
            report = evaluate_candidate(region, env, cand, 1, law)
            checked += 1
            key = (
                report["expected_hamming"],
                report["worst_trace"],
                report["distribution_tv"],
                report["candidate"],
            )
            if best is None or key < (
                best["expected_hamming"],
                best["worst_trace"],
                best["distribution_tv"],
                best["candidate"],
            ):
                best = report
        rows[f"k{k}"] = {
            "enumeration": "exhaustive_stationary_candidates",
            "checked": checked,
            "worst_trace": best["worst_trace"],
            "expected_hamming": str(best["expected_hamming"]),
            "distribution_tv": str(best["distribution_tv"]),
            "costs": best["costs"],
            "candidate": best["candidate"],
        }

    # k=3: explicit optimal witness plus exact cardinality lower bound.
    cand3 = _cycle4_accounting_candidate(3, (0, 1, 2, 0), (0, 1, 2), "cycle4_k3_optimal")
    rep3 = evaluate_candidate(region, env, cand3, 1, law)
    rows["k3"] = {
        "enumeration": "explicit_optimal_witness_plus_support_lower_bound",
        "worst_trace": rep3["worst_trace"],
        "expected_hamming": str(rep3["expected_hamming"]),
        "distribution_tv": str(rep3["distribution_tv"]),
        "lower_bound_argument": (
            "At T=1 the four declared initial states emit four distinct raw outputs. "
            "Any replacement with <=3 reachable states emits at most 3 distinct outputs "
            "from the four initial starts, so at least one start mismatches: worst_trace>=1 "
            "and expected Hamming>=1/4. The witness attains both."
        ),
        "costs": rep3["costs"],
        "candidate": rep3["candidate"],
    }

    # k=4: identity exact.
    identity = F.identity_candidate(region)
    rep4 = evaluate_candidate(region, env, identity, 1, law)
    rows["k4"] = {
        "enumeration": "identity_exact",
        "worst_trace": rep4["worst_trace"],
        "expected_hamming": str(rep4["expected_hamming"]),
        "distribution_tv": str(rep4["distribution_tv"]),
        "costs": rep4["costs"],
        "candidate": rep4["candidate"],
    }

    k3_costs = rows["k3"]["costs"]
    headline = {
        "full_machine_storage_bits": full_storage["total_storage_bits"],
        "full_persistent_bits": full_storage["persistent_bits"],
        "k3_persistent_bits": k3_costs["persistent_bits"],
        "k3_free_initial_total": k3_costs["total_storage_bits_free_initial"],
        "k3_charged_initial_min_total": k3_costs["total_storage_bits_charged_initial_min"],
        "k3_charged_initial_full_total": k3_costs["total_storage_bits_charged_initial_full"],
        "state_bits_vs_full_tie": k3_costs["persistent_bits"] == full_storage["persistent_bits"],
        "free_total_k3_beats_full": k3_costs["total_storage_bits_free_initial"]
        < full_storage["total_storage_bits"],
        "charged_total_k3_loses_to_full": k3_costs[
            "total_storage_bits_charged_initial_min"
        ]
        > full_storage["total_storage_bits"],
    }
    return {
        "region": "R_cycle4 initial=(0,1,2,3)",
        "environment": "E_fixed0_cycle4",
        "horizon": 1,
        "law": "fixed word (0)",
        "initial_prior": "uniform over four declared initial states",
        "rows": rows,
        "headline": headline,
    }


# ---------------------------------------------------------------------------
# 4. Exhaustive scan: pointwise vs distributional separation (2-state domain)
# ---------------------------------------------------------------------------


def minimal_pointwise_distributional_scan() -> dict[str, Any]:
    regions = F.enumerate_two_state_regions()
    env_inputs = (0, 1)
    env_outputs = (0, 1)
    results: dict[str, Any] = {}
    first_witness: dict[str, Any] | None = None
    first_reversal: dict[str, Any] | None = None
    first_tv_worst_reversal: dict[str, Any] | None = None
    inequality_violations = 0
    reports_checked = 0

    for T in (1, 2):
        law = uniform_iid_law(env_inputs, T)
        counts = {
            "regions": len(regions),
            "one_state_candidates": 0,
            "regions_with_0bit_pointwise_exact": 0,
            "regions_with_0bit_tv_zero_mixture": 0,
            "regions_with_0bit_tv_zero_worst_start": 0,
            "regions_with_tv_zero_mixture_but_no_pointwise_exact": 0,
            "regions_with_tv_zero_worst_start_but_no_pointwise_exact": 0,
            "regions_with_tv_vs_expected_ordering_reversal": 0,
            "regions_with_tv_vs_worst_ordering_reversal": 0,
            "separations_by_initial_set": {},
            "pointwise_zero_bit_by_initial_set": {},
        }
        for region in regions:
            env = F.full_env(env_inputs, env_outputs)
            cand_metrics: dict[tuple[Any, ...], dict[str, Any]] = {}
            for values in itertools.product(env_outputs, repeat=len(env_inputs)):
                cand = _one_state_candidate(region, values)
                metrics = _fast_metrics(region, env, cand, T, law)
                cand_metrics[values] = metrics
                counts["one_state_candidates"] += 1
                reports_checked += 1
                tv = metrics["distribution_tv"]
                eh = metrics["expected_hamming"]
                wt = metrics["worst_trace"]
                ws = metrics["worst_step"]
                if not (tv <= eh <= wt) or ws > wt:
                    inequality_violations += 1
                if eh == 0 and wt != 0:
                    inequality_violations += 1
                if wt == 0 and (tv != 0 or eh != 0):
                    inequality_violations += 1
            has_pointwise = any(m["worst_trace"] == 0 for m in cand_metrics.values())
            has_tv_mix = any(m["distribution_tv"] == 0 for m in cand_metrics.values())
            has_tv_worst = any(
                m["distribution_tv_worst_start"] == 0 for m in cand_metrics.values()
            )
            init_key = repr(region.initial)
            if has_pointwise:
                counts["regions_with_0bit_pointwise_exact"] += 1
                counts["pointwise_zero_bit_by_initial_set"][init_key] = (
                    counts["pointwise_zero_bit_by_initial_set"].get(init_key, 0) + 1
                )
            if has_tv_mix:
                counts["regions_with_0bit_tv_zero_mixture"] += 1
            if has_tv_worst:
                counts["regions_with_0bit_tv_zero_worst_start"] += 1
            if has_tv_mix and not has_pointwise:
                counts["regions_with_tv_zero_mixture_but_no_pointwise_exact"] += 1
                counts["separations_by_initial_set"][init_key] = (
                    counts["separations_by_initial_set"].get(init_key, 0) + 1
                )
                if first_witness is None:
                    first_witness = {
                        "T": T,
                        "region": {
                            "states": list(region.states),
                            "transition": {repr(k): v for k, v in region.transition.items()},
                            "output": {repr(k): v for k, v in region.output.items()},
                            "initial": list(region.initial),
                        },
                        "candidates": {
                            str(vals): {
                                "worst_trace": m["worst_trace"],
                                "distribution_tv": str(m["distribution_tv"]),
                                "distribution_tv_worst_start": str(
                                    m["distribution_tv_worst_start"]
                                ),
                                "expected_hamming": str(m["expected_hamming"]),
                                "worst_step": m["worst_step"],
                            }
                            for vals, m in sorted(cand_metrics.items())
                        },
                    }
            if has_tv_worst and not has_pointwise:
                counts["regions_with_tv_zero_worst_start_but_no_pointwise_exact"] += 1
            # Ordering reversals between TV and expected Hamming / worst trace.
            vals_list = list(cand_metrics.items())
            rev_expected = False
            rev_worst = False
            for i in range(len(vals_list)):
                for j in range(len(vals_list)):
                    v1, m1 = vals_list[i]
                    v2, m2 = vals_list[j]
                    if m1["distribution_tv"] < m2["distribution_tv"] and m1["expected_hamming"] > m2["expected_hamming"]:
                        rev_expected = True
                        if first_reversal is None:
                            first_reversal = {
                                "T": T,
                                "type": "tv_vs_expected_hamming",
                                "low_tv_candidate": v1,
                                "high_tv_candidate": v2,
                                "metrics_low_tv": {
                                    "tv": str(m1["distribution_tv"]),
                                    "expected_hamming": str(m1["expected_hamming"]),
                                    "worst_trace": m1["worst_trace"],
                                },
                                "metrics_high_tv": {
                                    "tv": str(m2["distribution_tv"]),
                                    "expected_hamming": str(m2["expected_hamming"]),
                                    "worst_trace": m2["worst_trace"],
                                },
                            }
                    if m1["distribution_tv"] < m2["distribution_tv"] and m1["worst_trace"] > m2["worst_trace"]:
                        rev_worst = True
                        if first_tv_worst_reversal is None:
                            first_tv_worst_reversal = {
                                "T": T,
                                "type": "tv_vs_worst_trace",
                                "low_tv_candidate": v1,
                                "high_tv_candidate": v2,
                                "metrics_low_tv": {
                                    "tv": str(m1["distribution_tv"]),
                                    "expected_hamming": str(m1["expected_hamming"]),
                                    "worst_trace": m1["worst_trace"],
                                },
                                "metrics_high_tv": {
                                    "tv": str(m2["distribution_tv"]),
                                    "expected_hamming": str(m2["expected_hamming"]),
                                    "worst_trace": m2["worst_trace"],
                                },
                            }
            if rev_expected:
                counts["regions_with_tv_vs_expected_ordering_reversal"] += 1
            if rev_worst:
                counts["regions_with_tv_vs_worst_ordering_reversal"] += 1
        results[f"T{T}"] = counts

    return {
        "domain": (
            "all 768 two-state deterministic Mealy regions on A=B={0,1} and all three "
            "nonempty initial sets, E_full, all four one-state replacements, uniform iid input law"
        ),
        "initial_prior": "uniform over declared start pairs for mixture TV/expected Hamming",
        "results": results,
        "first_strict_witness": first_witness,
        "first_ordering_reversal": first_reversal,
        "first_tv_vs_worst_reversal": first_tv_worst_reversal,
        "inequality_check": {
            "reports_checked": reports_checked,
            "violations": inequality_violations,
        },
    }


# ---------------------------------------------------------------------------
# 5. Lumping (state-aggregation) baseline and strict gap scan
# ---------------------------------------------------------------------------


def lumped_candidates(region: MealyMachine, k: int) -> list[Candidate]:
    """Approximate state-aggregation replacements with representative tables."""
    states = tuple(region.states)
    if k < 1 or k > len(states):
        raise ValueError("lumping requires 1 <= k <= |states|")
    candidates: dict[tuple[Any, ...], Candidate] = {}
    if k == 1:
        for rep in states:
            machine = MealyMachine(
                name=f"lump_k1_rep{rep!r}",
                states=(0,),
                inputs=tuple(region.inputs),
                outputs=tuple(region.outputs),
                transition={(0, a): 0 for a in region.inputs},
                output={(0, a): region.output[(rep, a)] for a in region.inputs},
                initial=(0,),
            )
            cand = Candidate(
                name=machine.name,
                machine=machine,
                initial_map={s0: 0 for s0 in region.initial},
            )
            candidates[candidate_signature(cand)] = cand
        return list(candidates.values())

    for block_vals in itertools.product(range(k), repeat=len(states)):
        if len(set(block_vals)) != k:
            continue
        block_of = dict(zip(states, block_vals))
        blocks: dict[int, list[Hashable]] = {b: [] for b in range(k)}
        for s, b in block_of.items():
            blocks[b].append(s)
        for reps in itertools.product(*[blocks[b] for b in range(k)]):
            trans: dict[tuple[Hashable, Hashable], Hashable] = {}
            outs: dict[tuple[Hashable, Hashable], Hashable] = {}
            for b in range(k):
                rep = reps[b]
                for a in region.inputs:
                    outs[(b, a)] = region.output[(rep, a)]
                    trans[(b, a)] = block_of[region.transition[(rep, a)]]
            machine = MealyMachine(
                name=f"lump_k{k}_{block_vals}_reps{reps}",
                states=tuple(range(k)),
                inputs=tuple(region.inputs),
                outputs=tuple(region.outputs),
                transition=trans,
                output=outs,
                initial=(0,),
            )
            cand = Candidate(
                name=machine.name,
                machine=machine,
                initial_map={s0: block_of[s0] for s0 in region.initial},
            )
            candidates[candidate_signature(cand)] = cand
    return list(candidates.values())


def lumping_gap_scan() -> dict[str, Any]:
    # 2-state domain, k=1, exhaustive.
    env_inputs = (0, 1)
    env_outputs = (0, 1)
    env = F.full_env(env_inputs, env_outputs)
    law_T2 = uniform_iid_law(env_inputs, 2)
    counts_2 = {
        "regions": 0,
        "arbitrary_strict_better_worst": 0,
        "arbitrary_strict_better_expected": 0,
        "arbitrary_strict_better_tv": 0,
        "containment_violations": 0,
    }
    witness_2: dict[str, Any] | None = None
    for region in F.enumerate_two_state_regions():
        counts_2["regions"] += 1
        arbitrary = [_one_state_candidate(region, values) for values in itertools.product(env_outputs, repeat=len(env_inputs))]
        lumped = lumped_candidates(region, 1)
        arb_metrics = [_fast_metrics(region, env, c, 2, law_T2) for c in arbitrary]
        lump_metrics = [_fast_metrics(region, env, c, 2, law_T2) for c in lumped]
        for key in ("worst_trace", "expected_hamming", "distribution_tv"):
            if min(m[key] for m in arb_metrics) > min(m[key] for m in lump_metrics):
                counts_2["containment_violations"] += 1
        better_worst = min(m["worst_trace"] for m in arb_metrics) < min(
            m["worst_trace"] for m in lump_metrics
        )
        better_exp = min(m["expected_hamming"] for m in arb_metrics) < min(
            m["expected_hamming"] for m in lump_metrics
        )
        better_tv = min(m["distribution_tv"] for m in arb_metrics) < min(
            m["distribution_tv"] for m in lump_metrics
        )
        if better_worst:
            counts_2["arbitrary_strict_better_worst"] += 1
        if better_exp:
            counts_2["arbitrary_strict_better_expected"] += 1
        if better_tv:
            counts_2["arbitrary_strict_better_tv"] += 1
        if better_worst and witness_2 is None:
            witness_2 = {
                "region": {
                    "transition": {repr(k): v for k, v in region.transition.items()},
                    "output": {repr(k): v for k, v in region.output.items()},
                    "initial": list(region.initial),
                },
                "T": 2,
                "law": "uniform_iid_T2",
                "arbitrary_min_worst": min(m["worst_trace"] for m in arb_metrics),
                "lumped_min_worst": min(m["worst_trace"] for m in lump_metrics),
                "arbitrary_min_expected": str(min(m["expected_hamming"] for m in arb_metrics)),
                "lumped_min_expected": str(min(m["expected_hamming"] for m in lump_metrics)),
                "arbitrary_min_tv": str(min(m["distribution_tv"] for m in arb_metrics)),
                "lumped_min_tv": str(min(m["distribution_tv"] for m in lump_metrics)),
            }

    # 3-state one-input domain, k=2, deterministic T=2 law.
    env3 = F.fixed_input_env(0, (0, 1), external_inputs=(0,), name="E_fixed0_3state")
    law3 = fixed_word_law((0, 0), name="fixed_zero_T2")
    counts_3 = {
        "regions": 0,
        "arbitrary_candidates_per_region_nominal": 0,
        "arbitrary_strict_better_worst": 0,
        "arbitrary_strict_better_expected": 0,
        "containment_violations": 0,
    }
    witness_3: dict[str, Any] | None = None
    for region in F.enumerate_three_state_one_input_regions():
        counts_3["regions"] += 1
        arbitrary = enumerate_stationary_candidates(region, 2)
        counts_3["arbitrary_candidates_per_region_nominal"] = max(
            counts_3["arbitrary_candidates_per_region_nominal"], len(arbitrary)
        )
        lumped = lumped_candidates(region, 2)
        arb_metrics = [_fast_metrics(region, env3, c, 2, law3) for c in arbitrary]
        lump_metrics = [_fast_metrics(region, env3, c, 2, law3) for c in lumped]
        for key in ("worst_trace", "expected_hamming"):
            if min(m[key] for m in arb_metrics) > min(m[key] for m in lump_metrics):
                counts_3["containment_violations"] += 1
        better_worst = min(m["worst_trace"] for m in arb_metrics) < min(
            m["worst_trace"] for m in lump_metrics
        )
        better_exp = min(m["expected_hamming"] for m in arb_metrics) < min(
            m["expected_hamming"] for m in lump_metrics
        )
        if better_worst:
            counts_3["arbitrary_strict_better_worst"] += 1
        if better_exp:
            counts_3["arbitrary_strict_better_expected"] += 1
        if better_worst and witness_3 is None:
            witness_3 = {
                "region": {
                    "transition": {repr(k): v for k, v in region.transition.items()},
                    "output": {repr(k): v for k, v in region.output.items()},
                    "initial": list(region.initial),
                },
                "T": 2,
                "law": "fixed_zero_T2",
                "arbitrary_min_worst": min(m["worst_trace"] for m in arb_metrics),
                "lumped_min_worst": min(m["worst_trace"] for m in lump_metrics),
                "arbitrary_min_expected": str(min(m["expected_hamming"] for m in arb_metrics)),
                "lumped_min_expected": str(min(m["expected_hamming"] for m in lump_metrics)),
            }

    return {
        "two_state_k1": {"counts": counts_2, "first_strict_witness": witness_2},
        "three_state_one_input_k2": {"counts": counts_3, "first_strict_witness": witness_3},
        "containment_claim": (
            "Every lumped replacement is a valid stationary replacement, so the "
            "arbitrary-class minimum error never exceeds the lumped minimum for any regime. "
            "The scans report 0 containment violations."
        ),
    }


# ---------------------------------------------------------------------------
# 6. Cascade composition: error amplification counterexample
# ---------------------------------------------------------------------------


def _cascade_machine(region1: MealyMachine, region2: MealyMachine, name: str) -> MealyMachine:
    if tuple(region1.outputs) != tuple(region2.inputs):
        raise ValueError("cascade requires exact interface output/input tuple match")
    states = tuple((s1, s2) for s1 in region1.states for s2 in region2.states)
    trans: dict[tuple[Hashable, Hashable], Hashable] = {}
    outs: dict[tuple[Hashable, Hashable], Hashable] = {}
    for s1, s2 in states:
        for x in region1.inputs:
            a = region1.output[(s1, x)]
            trans[((s1, s2), x)] = (
                region1.transition[(s1, x)],
                region2.transition[(s2, a)],
            )
            outs[((s1, s2), x)] = region2.output[(s2, a)]
    initial = tuple(
        (s1, s2) for s1 in region1.initial for s2 in region2.initial
    )
    return MealyMachine(
        name=name,
        states=states,
        inputs=tuple(region1.inputs),
        outputs=tuple(region2.outputs),
        transition=trans,
        output=outs,
        initial=initial,
    )


def _candidate_cascade(cand1: Candidate, cand2: Candidate, name: str) -> Candidate:
    machine = _cascade_machine(cand1.machine, cand2.machine, name)
    initial_map = {}
    for s1 in cand1.initial_map:
        for s2 in cand2.initial_map:
            initial_map[(s1, s2)] = (
                cand1.initial_map[s1],
                cand2.initial_map[s2],
            )
    return Candidate(name=name, machine=machine, initial_map=initial_map)


def cascade_amplification_witness() -> dict[str, Any]:
    r1 = F.pulse_then_zero()
    r2 = F.latch()
    composite = _cascade_machine(r1, r2, "R_pulse_then_latch")
    env = F.full_env(composite.inputs, composite.outputs)
    cand_r1 = F.const_zero_candidate(r1, name="R1_const0")
    cand_r2 = F.identity_candidate(r2, name="R2_identity")
    composite_candidate = _candidate_cascade(cand_r1, cand_r2, "R1_const0_then_R2_identity")

    # Same component-error vector, memoryless downstream wire contrast.
    wire_r2 = F.wire()
    composite_wire = _cascade_machine(r1, wire_r2, "R_pulse_then_wire")
    env_wire = F.full_env(composite_wire.inputs, composite_wire.outputs)
    cand_wire = F.identity_candidate(wire_r2, name="R2_wire_identity")
    composite_wire_candidate = _candidate_cascade(
        cand_r1, cand_wire, "R1_const0_then_R2_wire_identity"
    )

    rows = []
    for T in range(2, 9):
        law = fixed_word_law((0,) * T, name=f"fixed_zero_T{T}")
        component_report = evaluate_candidate(r1, env, cand_r1, T, law)
        comp_latch_report = evaluate_candidate(composite, env, composite_candidate, T, law)
        comp_wire_report = evaluate_candidate(
            composite_wire, env_wire, composite_wire_candidate, T, law
        )
        true_trace = coupled_trace(composite, env, (0, 0), 0, (0,) * T)
        rep_trace = coupled_trace(
            composite_candidate.machine, env, composite_candidate.initial_map[(0, 0)], 0, (0,) * T
        )
        true_wire_trace = coupled_trace(composite_wire, env_wire, (0, 0), 0, (0,) * T)
        rows.append(
            {
                "T": T,
                "R1_component_worst_trace": component_report["worst_trace"],
                "R2_component_worst_trace": 0,
                "latch_cascade_true_trace": list(true_trace),
                "latch_cascade_replacement_trace": list(rep_trace),
                "latch_cascade_worst_trace": comp_latch_report["worst_trace"],
                "latch_cascade_expected_hamming": str(comp_latch_report["expected_hamming"]),
                "latch_cascade_tv": str(comp_latch_report["distribution_tv"]),
                "memoryless_wire_cascade_true_trace": list(true_wire_trace),
                "memoryless_wire_cascade_worst_trace": comp_wire_report["worst_trace"],
            }
        )
    return {
        "components": {
            "R1": "R_pulse_then_zero (outputs 0,1,0,0,... under input 0)",
            "R1_replacement": "R1_const0 (one state, output 0)",
            "R2_memory": "R_latch (interface symbol 1 sets absorbing state 1, output 1)",
            "R2_memoryless": "R_wire (output equals interface input)",
        },
        "row_interpretation": (
            "R1' has worst-case trace error 1 (only the pulse at step 2 is lost). "
            "With the exact latch downstream, the missing pulse is latched: output error "
            "is T-1 after the pulse. With an exact memoryless wire downstream, the same "
            "R1 error stays 1. Component error vectors are identical, so no bound depending "
            "only on component worst-case errors can bound cascade error."
        ),
        "rows": rows,
        "headline": {
            "T2_R1_error": rows[0]["R1_component_worst_trace"],
            "T2_latch_cascade_error": rows[0]["latch_cascade_worst_trace"],
            "T8_latch_cascade_error": rows[-1]["latch_cascade_worst_trace"],
            "T8_wire_cascade_error": rows[-1]["memoryless_wire_cascade_worst_trace"],
            "amplification_grows_with_horizon": (
                rows[-1]["latch_cascade_worst_trace"] > rows[0]["latch_cascade_worst_trace"]
            ),
        },
    }


# ---------------------------------------------------------------------------
# 7. Parallel composition and reuse: exact additive error
# ---------------------------------------------------------------------------


def parallel_reuse_accumulation() -> dict[str, Any]:
    module = F.parity_accumulate()
    rows = []
    for m in (1, 2):
        region = module
        for _ in range(m - 1):
            region = product_region(region, module)
        env = F.full_env(tuple(region.inputs), tuple(region.outputs))
        T = 2
        law = uniform_iid_law(env.external_inputs, T)
        # Replacement for each copy: one-state output(a)=a (TV-optimal, EH=(T-1)/2).
        if m == 1:
            values = (0, 1)
            output_map = {(0, a): a for a in region.inputs}
            const_outputs = {(0, a): 0 for a in region.inputs}
        else:
            output_map = {(0, x): x for x in region.inputs}
            const_outputs = {(0, x): tuple(0 for _ in x) for x in region.inputs}
        rep_machine = MealyMachine(
            name=f"parity_product_m{m}_map_identity",
            states=(0,),
            inputs=tuple(region.inputs),
            outputs=tuple(region.outputs),
            transition={(0, x): 0 for x in region.inputs},
            output=output_map,
            initial=(0,),
        )
        rep_cand = Candidate(
            name=rep_machine.name,
            machine=rep_machine,
            initial_map={s0: 0 for s0 in region.initial},
        )
        const_machine = MealyMachine(
            name=f"parity_product_m{m}_const_zero",
            states=(0,),
            inputs=tuple(region.inputs),
            outputs=tuple(region.outputs),
            transition={(0, x): 0 for x in region.inputs},
            output=const_outputs,
            initial=(0,),
        )
        const_cand = Candidate(
            name=const_machine.name,
            machine=const_machine,
            initial_map={s0: 0 for s0 in region.initial},
        )
        map_report = evaluate_candidate(
            region,
            env,
            rep_cand,
            T,
            law,
            output_distance=additive_tuple_distance if m > 1 else None,
        )
        const_report = evaluate_candidate(
            region,
            env,
            const_cand,
            T,
            law,
            output_distance=additive_tuple_distance if m > 1 else None,
        )
        rows.append(
            {
                "m": m,
                "T": T,
                "true_region_states": len(region.states),
                "map_candidate": {
                    "worst_trace": map_report["worst_trace"],
                    "expected_hamming": str(map_report["expected_hamming"]),
                    "distribution_tv": str(map_report["distribution_tv"]),
                    "k_reach": map_report["reachability"]["replacement_states_reachable"],
                    "persistent_bits": map_report["costs"]["persistent_bits"],
                    "table_bits": map_report["costs"]["table_bits"],
                },
                "const_zero_candidate": {
                    "worst_trace": const_report["worst_trace"],
                    "expected_hamming": str(const_report["expected_hamming"]),
                    "distribution_tv": str(const_report["distribution_tv"]),
                    "k_reach": const_report["reachability"]["replacement_states_reachable"],
                    "persistent_bits": const_report["costs"]["persistent_bits"],
                    "table_bits": const_report["costs"]["table_bits"],
                },
                "reuse_storage_accounting": {
                    "independent_exact_persistent_bits": m,
                    "independent_approx_persistent_bits": 0,
                    "shared_exact_program_table_bits_once": 4,
                    "shared_approx_program_table_bits_once": 2,
                    "note": (
                        "Error and persistent-bit savings scale linearly in m; "
                        "a shared compiled program table is paid once, while state "
                        "registers multiply with independent copies."
                    ),
                },
            }
        )
    return {
        "module": "R_parity_accumulate (two states, TV-optimal one-state replacement output(a)=a)",
        "metric": "componentwise additive Hamming on product output tuples",
        "rows": rows,
        "headline": {
            "m2_map_worst_trace": rows[1]["map_candidate"]["worst_trace"],
            "m2_map_expected_hamming": rows[1]["map_candidate"]["expected_hamming"],
            "m2_map_tv": rows[1]["map_candidate"]["distribution_tv"],
            "linear_scaling_observed": (
                rows[1]["map_candidate"]["worst_trace"]
                == 2 * rows[0]["map_candidate"]["worst_trace"]
                and Fraction(rows[1]["map_candidate"]["expected_hamming"])
                == 2 * Fraction(rows[0]["map_candidate"]["expected_hamming"])
            ),
        },
    }


# ---------------------------------------------------------------------------
# 8. Static ensemble: exact cardinality-constrained quantization bridge
# ---------------------------------------------------------------------------


def _static_quantizer_optimum(
    states: tuple[int, ...],
    prior: Mapping[int, Fraction],
    k: int,
) -> dict[str, Any]:
    outputs = states
    best_value: Fraction | None = None
    best_witness: dict[str, Any] | None = None
    checked = 0
    for init_vals in itertools.product(range(k), repeat=len(states)):
        for out_vals in itertools.product(outputs, repeat=k):
            checked += 1
            value = sum(
                prior[s]
                for s in states
                if out_vals[init_vals[s]] != s
            )
            if best_value is None or value < best_value:
                best_value = value
                best_witness = {
                    "initial_map": dict(zip(states, init_vals)),
                    "output_map": dict(enumerate(out_vals)),
                }
    formula = Fraction(1) - sum(
        sorted(prior.values(), reverse=True)[: min(k, len(prior))]
    )
    return {
        "k": k,
        "bruteforce_candidates": checked,
        "bruteforce_min_expected_hamming": str(best_value),
        "top_k_quantizer_formula": str(formula),
        "matches_formula": best_value == formula,
        "witness": best_witness,
    }


def rate_distortion_static_bridge() -> dict[str, Any]:
    examples = []
    cases = [
        ("M4_uniform", (0, 1, 2, 3), {0: Fraction(1, 4), 1: Fraction(1, 4), 2: Fraction(1, 4), 3: Fraction(1, 4)}, 3),
        ("M4_skewed", (0, 1, 2, 3), {0: Fraction(1, 2), 1: Fraction(1, 4), 2: Fraction(1, 8), 3: Fraction(1, 8)}, 3),
        ("M3_uniform", (0, 1, 2), {0: Fraction(1, 3), 1: Fraction(1, 3), 2: Fraction(1, 3)}, 2),
    ]
    for name, states, prior, max_k in cases:
        rows = [_static_quantizer_optimum(states, prior, k) for k in range(1, max_k + 1)]
        rows.append(
            {
                "k": len(states),
                "bruteforce_candidates": None,
                "bruteforce_min_expected_hamming": "0",
                "top_k_quantizer_formula": "0",
                "matches_formula": True,
                "witness": "identity_k_eq_M",
            }
        )
        examples.append({"name": name, "states": states, "prior": {str(k): str(v) for k, v in prior.items()}, "rows": rows})
    return {
        "model": (
            "static T=1 ensemble: declared initial set S with prior mu; fixed interface "
            "input; environment observes raw state output; replacement has k persistent "
            "states and an initial map plus output map"
        ),
        "theorem_scope": (
            "For any initial map S->[k] and output map [k]->Y, the induced reproduction "
            "has range size <=k, so expected Hamming distortion is at least "
            "1 - (sum of k largest mu(s)-masses). Assigning each of the k largest-mass "
            "states its own state and output attains equality. For Hamming distortion, "
            "any stochastic map to k reproduction symbols can be derandomized pointwise "
            "without increasing expected distortion, so this is also the optimum over "
            "randomized output selection with at most k reachable symbols."
        ),
        "examples": examples,
        "shannon_scope_note": (
            "State bits bound the number of deterministic replacement states/reproduction "
            "symbols, which is cardinality-constrained quantization, not mutual-information "
            "rate. A Shannon rate-distortion channel with I(S;S_hat)<=R may use a larger "
            "reproduction support and achieve lower distortion; H(S_hat)<=log2 k is the "
            "only direct entropy consequence used here and no numerical Shannon bound is claimed."
        ),
    }


# ---------------------------------------------------------------------------
# JSON conversion helpers
# ---------------------------------------------------------------------------


def _jsonable_curve(curve: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    out = []
    for entry in curve:
        e = dict(entry)
        if isinstance(e["error"], Fraction):
            e["error"] = str(e["error"])
        out.append(e)
    return out


def all_witnesses() -> dict[str, Any]:
    """Run all bounded witness computations and return exact JSON-friendly data."""
    return {
        "parity_curves": parity_curves(),
        "toggle_stationary_layered": toggle_stationary_layered_curves(),
        "cycle4_initial_ensemble_accounting": cycle4_initial_ensemble_accounting(),
        "minimal_pointwise_distributional_scan": minimal_pointwise_distributional_scan(),
        "lumping_gap_scan": lumping_gap_scan(),
        "cascade_amplification": cascade_amplification_witness(),
        "parallel_reuse": parallel_reuse_accumulation(),
        "rate_distortion_static_bridge": rate_distortion_static_bridge(),
    }
