"""Held-out grids, exact ratio summaries, and wall-clock timing collection.

Held-out inputs use ``HELDOUT_SEED = 20250813``, distinct from the Round-7/7B
calibration seed ``20250709``.  Candidate algorithms are exact general
constructions, not fitted to either seed; the split just ensures the listed
instances were not used to define the candidates.  No exponent is fitted and
all ratios are exact finite-instance fractions.
"""

from __future__ import annotations

import time
from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import additive, quotients, rule110
from .core import (
    AFFINE_RULES,
    SLP,
    ceil_log2,
    dyadic_delta,
    dyadic_periodic,
    dyadic_zero,
    fraction_record,
    grammar_metrics,
    lcg_bits,
    slp_from_word,
    slp_left_fold,
    slp_periodic,
)

HELDOUT_SEED = 20250813
CALIBRATION_SEED_REFERENCE = 20250709


# ---------------------------------------------------------------------------
# Additive held-out grid
# ---------------------------------------------------------------------------


def _additive_case(
    slp: SLP,
    rule: int,
    T: int,
    target: int,
    model: str,
    kind: str,
    n: int,
) -> Dict[str, Any]:
    exp = additive.expanded_baseline(slp, rule, T, target, model=model)
    cone = additive.cone_candidate(slp, rule, T, target, model=model)
    dyadic_out: Dict[str, Any] = {"applicable": False, "reject_reason": ""}
    try:
        d = additive.dyadic_candidate(slp, rule, T, target, model=model)
        dyadic_out = {
            "applicable": True,
            "reject_reason": "",
            "output": d["output"],
            "total_ops": d["total_ops"],
            "memory_bits": d["memory_bits"],
            "node_evaluations": d["node_evaluations"],
            "matrix_multiplications": d["matrix_multiplications"],
            "shortcut_zero": d["shortcut_zero"],
        }
    except additive.CandidateRejected as exc:
        dyadic_out["reject_reason"] = exc.reason
    terms_out: Dict[str, Any] = {"applicable": False, "reject_reason": ""}
    try:
        tm = additive.terms_candidate(slp, rule, T, target, model=model)
        terms_out = {
            "applicable": True,
            "reject_reason": "",
            "output": tm["output"],
            "total_ops": tm["total_ops"],
            "memory_bits": tm["memory_bits"],
            "slp_point_queries": tm["counters"]["slp_point_queries"],
            "slp_node_visits": tm["counters"]["slp_node_visits"],
            "support_size": tm["support_size"],
        }
    except additive.CandidateRejected as exc:
        terms_out["reject_reason"] = exc.reason
    return {
        "rule": rule,
        "kind": kind,
        "n": n,
        "T": T,
        "model": model,
        "target": target,
        "output": exp["output"],
        "expanded": {
            "total_ops": exp["total_ops"],
            "memory_bits": exp["memory_bits"],
            "slp_node_visits": exp["counters"]["slp_node_visits"],
            "rule_evals": exp["counters"]["rule_evals"],
        },
        "cone": {
            "output": cone["output"],
            "total_ops": cone["total_ops"],
            "memory_bits": cone["memory_bits"],
            "slp_point_queries": cone["counters"]["slp_point_queries"],
            "slp_node_visits": cone["counters"]["slp_node_visits"],
            "rule_evals": cone["counters"]["rule_evals"],
        },
        "dyadic": dyadic_out,
        "terms": terms_out,
    }


def heldout_additive_grid() -> Dict[str, Any]:
    """Held-out canonical dyadic + noncanonical/open boundary grids."""
    cases: List[Dict[str, Any]] = []
    mismatches = 0
    counts = {"cases": 0, "dyadic_applicable": 0, "terms_applicable": 0}
    for rule in AFFINE_RULES:
        # Three held-out canonical dyadic grammar kinds at N=8.
        words = {
            "dyadic_lcg8": slp_from_word(lcg_bits(8, HELDOUT_SEED + 97 * rule)),
            "dyadic_delta8": dyadic_delta(3, (3 * rule + 1) % 8),
            "dyadic_periodic8": dyadic_periodic(
                3, ((rule >> 0) & 1, (rule >> 1) & 1)
            ),
        }
        for kind, slp in words.items():
            for T in (0, 2, 5, 6):
                t1 = (7 * rule + 3 * T + 1) % 8
                t2 = (5 * rule + 2 * T) % 8
                for model, targets in (
                    ("ring", (t1, t2)),
                    ("infinite", (t1, t2, -1, 9)),
                ):
                    for target in targets:
                        case = _additive_case(
                            slp, rule, T, target, model, kind, 8
                        )
                        cases.append(case)
                        counts["cases"] += 1
                        if case["dyadic"]["applicable"]:
                            counts["dyadic_applicable"] += 1
                            if case["dyadic"]["output"] != case["output"]:
                                mismatches += 1
                        if case["terms"]["applicable"]:
                            counts["terms_applicable"] += 1
                            if case["terms"]["output"] != case["output"]:
                                mismatches += 1
                        if case["cone"]["output"] != case["output"]:
                            mismatches += 1
    # Boundary/noncanonical/open grid aggregate.
    boundary_cases = 0
    boundary_mismatches = 0
    reject_counts: Dict[str, int] = {}
    boundary_examples: List[Dict[str, Any]] = []
    for rule in AFFINE_RULES:
        grammars: List[Tuple[str, SLP]] = [
            ("balanced_nondyadic12", slp_from_word(lcg_bits(12, HELDOUT_SEED + rule))),
            ("leftfold_pow2_8", slp_left_fold(lcg_bits(8, HELDOUT_SEED + 2 * rule))),
            ("leftfold_odd7", slp_left_fold(lcg_bits(7, HELDOUT_SEED + 3 * rule))),
        ]
        for kind, slp in grammars:
            n = slp.length
            for model in ("ring", "infinite", "open"):
                for T in (0, 1, 3):
                    target = (5 * rule + T + 1) % n
                    try:
                        exp = additive.expanded_baseline(
                            slp, rule, T, target, model=model
                        )
                    except Exception:
                        continue
                    cone = additive.cone_candidate(
                        slp, rule, T, target, model=model
                    )
                    boundary_cases += 1
                    if cone["output"] != exp["output"]:
                        boundary_mismatches += 1
                    try:
                        tm = additive.terms_candidate(
                            slp, rule, T, target, model=model
                        )
                        if tm["output"] != exp["output"]:
                            boundary_mismatches += 1
                    except additive.CandidateRejected as exc:
                        reject_counts[f"terms:{exc.reason}"] = (
                            reject_counts.get(f"terms:{exc.reason}", 0) + 1
                        )
                    try:
                        additive.dyadic_candidate(
                            slp, rule, T, target, model=model
                        )
                    except additive.CandidateRejected as exc:
                        reject_counts[f"dyadic:{exc.reason}"] = (
                            reject_counts.get(f"dyadic:{exc.reason}", 0) + 1
                        )
                    if len(boundary_examples) < 6 and model == "open" and T == 3:
                        try:
                            additive.terms_candidate(
                                slp, rule, T, target, model=model
                            )
                            terms_reason = ""
                        except additive.CandidateRejected as exc:
                            terms_reason = exc.reason
                        try:
                            additive.dyadic_candidate(
                                slp, rule, T, target, model=model
                            )
                            dyadic_reason = ""
                        except additive.CandidateRejected as exc:
                            dyadic_reason = exc.reason
                        boundary_examples.append(
                            {
                                "rule": rule,
                                "kind": kind,
                                "n": n,
                                "model": model,
                                "T": T,
                                "target": target,
                                "expanded_output": exp["output"],
                                "cone_output": cone["output"],
                                "terms_reject_reason": terms_reason,
                                "dyadic_reject_reason": dyadic_reason,
                            }
                        )
    # Selected exact ratio rows.
    selected_specs = [
        (90, "dyadic_lcg8", 5, "ring", None),
        (150, "dyadic_lcg8", 5, "ring", None),
        (15, "dyadic_delta8", 5, "ring", None),
        (204, "dyadic_periodic8", 6, "ring", None),
        (90, "dyadic_lcg8", 5, "infinite", 9),
        (150, "dyadic_lcg8", 5, "infinite", 9),
    ]
    ratio_rows = []
    by_key = {
        (c["rule"], c["kind"], c["T"], c["model"], c["target"]): c for c in cases
    }
    for rule, kind, T, model, target in selected_specs:
        key = (rule, kind, T, model, target)
        if key not in by_key:
            # pick first matching rule/kind/T/model
            match = next(
                (
                    c
                    for c in cases
                    if c["rule"] == rule
                    and c["kind"] == kind
                    and c["T"] == T
                    and c["model"] == model
                ),
                None,
            )
            if match is None:
                continue
            c = match
        else:
            c = by_key[key]
        ratio_rows.append(
            {
                "rule": c["rule"],
                "kind": c["kind"],
                "T": c["T"],
                "model": c["model"],
                "target": c["target"],
                "output": c["output"],
                "expanded_total_ops": c["expanded"]["total_ops"],
                "cone_total_ops": c["cone"]["total_ops"],
                "dyadic_total_ops": c["dyadic"].get("total_ops"),
                "terms_total_ops": c["terms"].get("total_ops"),
                "ratio_dyadic_to_expanded": fraction_record(
                    c["dyadic"]["total_ops"], c["expanded"]["total_ops"]
                )
                if c["dyadic"]["applicable"]
                else None,
                "ratio_terms_to_expanded": fraction_record(
                    c["terms"]["total_ops"], c["expanded"]["total_ops"]
                )
                if c["terms"]["applicable"]
                else None,
                "ratio_dyadic_memory_to_expanded": fraction_record(
                    c["dyadic"]["memory_bits"], c["expanded"]["memory_bits"]
                )
                if c["dyadic"]["applicable"]
                else None,
            }
        )
    return {
        "seed": HELDOUT_SEED,
        "canonical_grid": {
            "counts": counts,
            "mismatches": mismatches,
            "cases": cases,
        },
        "boundary_grid": {
            "cases": boundary_cases,
            "mismatches": boundary_mismatches,
            "reject_counts": reject_counts,
            "examples": boundary_examples,
        },
        "selected_ratio_rows": ratio_rows,
    }


def heldout_huge_additive() -> Dict[str, Any]:
    """Held-out delta and periodic rows at expansion-impossible sizes."""
    delta_cases: List[Dict[str, Any]] = []
    mismatches = 0
    for rule in AFFINE_RULES:
        for H in (16, 32, 64):
            N = 1 << H
            pos = (13 * rule + 7) % N
            slp = dyadic_delta(H, pos)
            T_values = [(1 << (H - 1)) - 1, (1 << (H - 1)) | 1]
            for T in T_values:
                for model, targets in (
                    ("ring", (pos, (pos + 3 * H) % N)),
                    ("infinite", (pos, -1, N + 1)),
                ):
                    for target in targets:
                        dy = additive.dyadic_candidate(
                            slp, rule, T, target, model=model
                        )
                        df = additive.delta_formula_candidate(
                            rule,
                            T,
                            target,
                            model=model,
                            N=N if model == "ring" else None,
                            seed_pos=pos,
                            slp=slp,
                        )
                        if dy["output"] != df["output"]:
                            mismatches += 1
                        declared_expansion_evals = N * T
                        delta_cases.append(
                            {
                                "rule": rule,
                                "H": H,
                                "T_bits": T.bit_length(),
                                "T": T,
                                "model": model,
                                "target": target,
                                "pos": pos,
                                "output": dy["output"],
                                "dyadic_total_ops": dy["total_ops"],
                                "dyadic_memory_bits": dy["memory_bits"],
                                "dyadic_node_evaluations": dy["node_evaluations"],
                                "dyadic_matrix_multiplications": dy[
                                    "matrix_multiplications"
                                ],
                                "delta_formula_total_ops": df["total_ops"],
                                "delta_formula_bit_levels": df["bit_levels"],
                                "declared_expansion_rule_evals": declared_expansion_evals,
                                "ratio_dyadic_to_declared_expansion_rule_evals": fraction_record(
                                    dy["total_ops"], declared_expansion_evals
                                ),
                            }
                        )
    periodic_cases: List[Dict[str, Any]] = []
    periodic_mismatches = 0
    for rule in AFFINE_RULES:
        for H in (16, 32):
            N = 1 << H
            for pattern in ((1, 0), (1, 0, 1, 1)):
                p = len(pattern)
                slp = dyadic_periodic(H, pattern)
                T = (1 << (H - 1)) - 1
                for target in (0, p - 1, p):
                    dy = additive.dyadic_candidate(
                        slp, rule, T, target, model="ring"
                    )
                    pe = additive.periodic_candidate(
                        pattern, rule, T, target, N=N, slp=slp
                    )
                    if dy["output"] != pe["output"]:
                        periodic_mismatches += 1
                    periodic_cases.append(
                        {
                            "rule": rule,
                            "H": H,
                            "pattern": list(pattern),
                            "T_bits": T.bit_length(),
                            "T": T,
                            "target": target,
                            "output": dy["output"],
                            "dyadic_total_ops": dy["total_ops"],
                            "periodic_total_ops": pe["total_ops"],
                            "periodic_matrix_multiplications": pe[
                                "matrix_multiplications"
                            ],
                            "declared_expansion_rule_evals": N * T,
                            "ratio_periodic_to_dyadic_ops": fraction_record(
                                pe["total_ops"], dy["total_ops"]
                            ),
                        }
                    )
    return {
        "delta": {
            "count": len(delta_cases),
            "mismatches": mismatches,
            "cases": delta_cases,
        },
        "periodic": {
            "count": len(periodic_cases),
            "mismatches": periodic_mismatches,
            "cases": periodic_cases,
        },
    }


# ---------------------------------------------------------------------------
# Rule-110 held-out grid
# ---------------------------------------------------------------------------


def heldout_rule110_grid() -> Dict[str, Any]:
    rows: List[Dict[str, Any]] = []
    exact_mismatches = 0
    truncated_mismatches = 0
    truncated_trials = 0
    for idx, n in enumerate((16, 24, 32)):
        row = lcg_bits(n, HELDOUT_SEED + 401 * (idx + 1))
        for T in (1, 2, 3, 4, 5):
            target = (11 * idx + 5 * T + 2) % n
            exp = rule110.expanded_ring_row(row, 110, T, target)
            exact = rule110.gadget_window_candidate(
                row, T, target, T, model="ring"
            )
            if exact["output"] != exp["output"]:
                exact_mismatches += 1
            trunc = rule110.gadget_window_candidate(
                row, T, target, max(0, T - 1), model="ring"
            )
            truncated_trials += 1
            if trunc["output"] != exp["output"]:
                truncated_mismatches += 1
            if len(rows) < 15:
                rows.append(
                    {
                        "n": n,
                        "T": T,
                        "target": target,
                        "output": exp["output"],
                        "expanded_rule_evals": exp["counters"]["rule_evals"],
                        "expanded_total_ops": exp["total_ops"],
                        "exact_window_width": exact["effective_width"],
                        "exact_window_rule_evals": exact["counters"]["rule_evals"],
                        "exact_window_total_ops": exact["total_ops"],
                        "ratio_exact_window_to_expanded_ops": fraction_record(
                            exact["total_ops"], exp["total_ops"]
                        ),
                        "truncated_W": max(0, T - 1),
                        "truncated_total_ops": trunc["total_ops"],
                        "truncated_match": trunc["output"] == exp["output"],
                    }
                )
    return {
        "rows": rows,
        "exact_window_mismatches": exact_mismatches,
        "truncated_trials": truncated_trials,
        "truncated_mismatches": truncated_mismatches,
        "false_positive_note": (
            "Truncated windows can match on degenerate/periodic rows even "
            "when they fail on held-out generic rows."
        ),
    }


def grammar_fixtures() -> Dict[str, Any]:
    rows = []
    for n, kind in [
        (8, "balanced"),
        (8, "leftfold"),
        (12, "balanced"),
        (16, "balanced"),
        (24, "balanced"),
    ]:
        word = lcg_bits(n, HELDOUT_SEED + n)
        slp = slp_from_word(word) if kind == "balanced" else slp_left_fold(word)
        rows.append(
            {
                "n": n,
                "kind": kind,
                **grammar_metrics(slp),
            }
        )
    return {"rows": rows}


# ---------------------------------------------------------------------------
# Quotient held-out grid
# ---------------------------------------------------------------------------


def _next_lcg(state: int) -> int:
    return (1103515245 * state + 12345) & 0x7FFFFFFF


def heldout_quotient_grid() -> Dict[str, Any]:
    obs_kinds = ("full", "parity", "left", "hidden", "coarse_dc")
    alphabet_kinds = ("full4", "restricted2")
    rows: List[Dict[str, Any]] = []
    replay_checks = 0
    mismatches = 0
    ti_bit_gt_layered = 0
    ti_class_gt_max_layered = 0
    ti_memory_lt_retain = 0
    reversal_examples: List[Dict[str, Any]] = []
    state = HELDOUT_SEED
    for case_id in range(32):
        state = _next_lcg(state)
        rule = state % 256
        state = _next_lcg(state)
        w = 2 + (state % 3)  # 2,3,4
        state = _next_lcg(state)
        h = 1 + (state % 3)  # 1,2,3
        state = _next_lcg(state)
        obs_kind = obs_kinds[state % len(obs_kinds)]
        state = _next_lcg(state)
        alpha_kind = alphabet_kinds[state % len(alphabet_kinds)]
        alphabet = (
            quotients.ALL_BOUNDARY
            if alpha_kind == "full4"
            else quotients.RESTRICTED_BOUNDARY
        )
        spec = quotients.default_spec(
            f"heldout_{case_id}", rule, w, obs_kind, alphabet
        )
        layered = quotients.layered_quotient(spec, h)
        ti = quotients.time_invariant_quotient(spec, verification_horizon=min(h, 2))
        base = quotients.retain_all_bits_baseline(spec, h)
        lin = quotients.linear_baselines(spec, h, mode="ring")
        lin_zero = quotients.linear_baselines(spec, h, mode="zero_input")
        clock = quotients.phase_clock_costs(layered["class_counts"], h)
        replay_checks += layered["replay_checks"] + ti["replay_checks"]
        mismatches += (
            layered["replay_mismatches"]
            + layered["transition_errors"]
            + layered["output_errors"]
            + ti["replay_mismatches"]
            + ti["transition_errors"]
            + ti["output_errors"]
            + ti["distinguish_failures"]
        )
        if ti["persistent_bits"] > layered["persistent_bits_free_clock"]:
            ti_bit_gt_layered += 1
        if ti["class_count"] > layered["max_class_count"]:
            ti_class_gt_max_layered += 1
        if ti["realization_memory_bits"] < base["realization_memory_bits"]:
            ti_memory_lt_retain += 1
        row = {
            "case_id": case_id,
            "rule": rule,
            "w": w,
            "h": h,
            "obs_kind": obs_kind,
            "alphabet_kind": alpha_kind,
            "layered_class_counts": layered["class_counts"],
            "layered_max_classes": layered["max_class_count"],
            "layered_persistent_bits": layered["persistent_bits_free_clock"],
            "time_invariant_classes": ti["class_count"],
            "time_invariant_bits": ti["persistent_bits"],
            "refinement_iterations": ti["refinement_iterations"],
            "max_distinguishing_word_length": ti[
                "max_distinguishing_word_length"
            ],
            "layered_transition_entries": layered["transition_entries"],
            "time_invariant_transition_entries": ti["transition_entries"],
            "layered_memory_bits": layered["realization_memory_bits"],
            "time_invariant_memory_bits": ti["realization_memory_bits"],
            "retain_all_memory_bits": base["realization_memory_bits"],
            "ratio_time_invariant_to_retain_memory": fraction_record(
                ti["realization_memory_bits"], base["realization_memory_bits"]
            ),
            "ratio_layered_to_retain_memory": fraction_record(
                layered["realization_memory_bits"], base["realization_memory_bits"]
            ),
            "clock_costs": {
                "free_clock_bits": clock["free_clock_persistent_bits"],
                "acyclic_clock_states": clock["acyclic_clock_states"],
                "acyclic_clock_bits": clock["acyclic_clock_bits"],
                "cyclic_clock_bits": clock["cyclic_clock_bits"],
                "internal_phase_states": clock["internal_phase_state_count"],
                "internal_phase_bits": clock["internal_phase_persistent_bits"],
            },
            "linear_rank_ring": lin.get("linear_observability_rank")
            if lin.get("applicable")
            else None,
            "time_cut_rank_ring": lin.get("time_cut_state_rank")
            if lin.get("applicable")
            else None,
            "linear_rank_zero_input": lin_zero.get("linear_observability_rank")
            if lin_zero.get("applicable")
            else None,
            "replay_mismatches": layered["replay_mismatches"]
            + ti["replay_mismatches"],
            "transition_errors": layered["transition_errors"]
            + ti["transition_errors"],
        }
        rows.append(row)
        if (
            row["time_invariant_bits"] > row["layered_persistent_bits"]
            or row["time_invariant_memory_bits"] > row["retain_all_memory_bits"]
        ) and len(reversal_examples) < 8:
            reversal_examples.append(
                {
                    "case_id": case_id,
                    "rule": rule,
                    "w": w,
                    "h": h,
                    "obs_kind": obs_kind,
                    "layered_bits": row["layered_persistent_bits"],
                    "time_invariant_bits": row["time_invariant_bits"],
                    "time_invariant_memory": row["time_invariant_memory_bits"],
                    "retain_all_memory": row["retain_all_memory_bits"],
                }
            )
    # Selected feedback held-out cases (from grid entries where obs is not full).
    feedback_rows = []
    feedback_mismatches = 0
    for row in rows[:8]:
        spec = quotients.default_spec(
            f"fb_{row['case_id']}",
            row["rule"],
            row["w"],
            row["obs_kind"],
            quotients.ALL_BOUNDARY
            if row["alphabet_kind"] == "full4"
            else quotients.RESTRICTED_BOUNDARY,
        )
        obs_fb = quotients.feedback_analysis(spec, min(row["h"], 2), "observed")
        raw_fb = quotients.feedback_analysis(spec, min(row["h"], 2), "raw")
        feedback_mismatches += (
            obs_fb["region_replay"]["replay_mismatches"]
            + obs_fb["refined_replay"]["replay_mismatches"]
            + raw_fb["refined_replay"]["replay_mismatches"]
        )
        feedback_rows.append(
            {
                "case_id": row["case_id"],
                "rule": row["rule"],
                "w": row["w"],
                "h": row["h"],
                "obs_kind": row["obs_kind"],
                "observed_well_defined": obs_fb["well_defined_under_feedback"],
                "observed_region_classes": obs_fb["region_quotient_classes"],
                "raw_well_defined": raw_fb["well_defined_under_feedback"],
                "raw_region_classes": raw_fb["region_quotient_classes"],
                "raw_refined_classes": raw_fb["refined_quotient_classes"],
                "raw_joint_minimal_classes": raw_fb["joint_minimal_classes"],
                "raw_ambiguity_witness": raw_fb["region_well_defined"]["witness"],
            }
        )
    return {
        "seed": HELDOUT_SEED,
        "case_count": len(rows),
        "replay_checks": replay_checks,
        "mismatches": mismatches,
        "time_invariant_bits_gt_layered_cases": ti_bit_gt_layered,
        "time_invariant_classes_gt_max_layered_cases": ti_class_gt_max_layered,
        "time_invariant_memory_lt_retain_cases": ti_memory_lt_retain,
        "reversal_examples": reversal_examples,
        "cases": rows,
        "feedback_rows": feedback_rows,
        "feedback_mismatches": feedback_mismatches,
    }


# ---------------------------------------------------------------------------
# Wall-clock timings (machine-dependent, excluded from deterministic manifest)
# ---------------------------------------------------------------------------


def collect_timings() -> Dict[str, Any]:
    def bench(fn, repeats: int = 3) -> Dict[str, Any]:
        times = []
        result = None
        for _ in range(repeats):
            t0 = time.perf_counter()
            result = fn()
            times.append(time.perf_counter() - t0)
        times_sorted = sorted(times)
        return {
            "repeats": repeats,
            "min_seconds": round(times_sorted[0], 6),
            "median_seconds": round(times_sorted[len(times_sorted) // 2], 6),
            "max_seconds": round(times_sorted[-1], 6),
            "result_summary": result,
        }

    def _huge_dyadic() -> Dict[str, Any]:
        slp = dyadic_delta(64, 3)
        T = (1 << 63) - 1
        res = additive.dyadic_candidate(slp, 90, T, 5, model="ring")
        return {"total_ops": res["total_ops"], "memory_bits": res["memory_bits"]}

    def _terms_small() -> Dict[str, Any]:
        slp = slp_from_word(lcg_bits(12, HELDOUT_SEED))
        res = additive.terms_candidate(slp, 150, 5, 4, model="ring")
        return {"total_ops": res["total_ops"], "support_size": res["support_size"]}

    def _block_search() -> Dict[str, Any]:
        res = rule110.search_block_codebooks(4, max_subset_size=3)
        return {
            "subsets_checked": res["subsets_checked"],
            "precompute_rule_evals": res["precompute_rule_evals"],
        }

    def _quotient_case() -> Dict[str, Any]:
        spec = quotients.default_spec("t", 110, 4, "parity")
        ti = quotients.time_invariant_quotient(spec, verification_horizon=2)
        return {"classes": ti["class_count"], "build_total_ops": ti["build_total_ops"]}

    return {
        "note": (
            "Wall-clock measurements are machine-dependent, collected separately, "
            "and deliberately excluded from the deterministic manifest."
        ),
        "commands": {
            "huge_dyadic_H64_rule90_63bitT": bench(_huge_dyadic, 5),
            "terms_small_N12_rule150_T5": bench(_terms_small, 20),
            "rule110_block_codebook_search_L4_size3": bench(_block_search, 2),
            "quotient_w4_h2_parity_rule110": bench(_quotient_case, 20),
        },
    }
