"""Exact witnesses and bounded scans for Round 6 lane 8.

Every number returned here is an exact integer or ``Fraction`` computed from
finite tables.  The witness families are:

* memoryless contraction + approximate-memoryless additive scan;
* single-symbol amplification constant A_T and tight cascade families;
* rare-event TV-vs-EH/worst-trace separation (wire vs latch downstream);
* stateful approximate downstream: true-law vs replacement-law failure;
* feedback amplification, masking and joint-observation TV failure;
* parallel/sequential reuse: additivity, TV growth and cancellation;
* bounded minimality scans over all 1- and 2-state binary machines.
"""

from __future__ import annotations

import itertools
from collections import Counter
from fractions import Fraction
from typing import Any, Sequence

from experiments.contextual_theory.model import MealyMachine

from . import fixtures as F
from .model import (
    Candidate,
    InputLaw,
    additive_nested_distance,
    amplification_constant,
    amplification_report,
    closed_loop_interface_law,
    closed_loop_trace_distribution,
    compose_candidate,
    evaluate_candidate_on_law,
    evaluate_closed_loop,
    exhaustive_worst_component_errors,
    identity_candidate,
    induced_output_law,
    product_candidate,
    trace_machine,
    total_variation,
)


def _trace_distribution(traces: Sequence[tuple[Any, ...]]) -> dict[tuple[Any, ...], Fraction]:
    counts = Counter(traces)
    n = len(traces)
    return {trace: Fraction(count, n) for trace, count in counts.items()}


def _metrics_from_trace_pairs(
    pairs: Sequence[tuple[tuple[Any, ...], tuple[Any, ...]]],
) -> dict[str, Any]:
    """Exact discrete-metric metrics for a uniform finite list of trace pairs."""
    n = len(pairs)
    worst_step = 0
    worst_trace = 0
    total_hamming = 0
    true_traces = []
    rep_traces = []
    for true_trace, rep_trace in pairs:
        distances = [0 if a == b else 1 for a, b in zip(true_trace, rep_trace)]
        step = max(distances) if distances else 0
        trace_err = sum(distances)
        worst_step = max(worst_step, step)
        worst_trace = max(worst_trace, trace_err)
        total_hamming += trace_err
        true_traces.append(true_trace)
        rep_traces.append(rep_trace)
    return {
        "worst_step": worst_step,
        "worst_trace": worst_trace,
        "expected_hamming": Fraction(total_hamming, n) if n else Fraction(0),
        "distribution_tv": total_variation(
            _trace_distribution(true_traces), _trace_distribution(rep_traces)
        ),
    }


def _one_state_replacement_map(
    region: MealyMachine,
    out_map: tuple[Any, ...],
    name: str,
) -> Candidate:
    machine = MealyMachine(
        name=name,
        states=(0,),
        inputs=tuple(region.inputs),
        outputs=tuple(region.outputs),
        transition={(0, a): 0 for a in region.inputs},
        output={(0, a): out_map[i] for i, a in enumerate(region.inputs)},
        initial=(0,),
    )
    return Candidate(
        name=name, machine=machine, initial_map={s0: 0 for s0 in region.initial}
    )


# ---------------------------------------------------------------------------
# 1. Memoryless downstream contraction and approximate-memoryless scan
# ---------------------------------------------------------------------------


def memoryless_contraction_scan() -> dict[str, Any]:
    """Exhaustive scan over all 256 two-state binary base machines vs 4 one-state maps.

    External alphabet {0,1}, horizon T=2, uniform iid law.  For each upstream
    pair (2-state base + one-state replacement) we test:
      * the four binary memoryless exact downstream maps g: all four cascade
        metrics are <= the corresponding upstream metrics;
      * all 16 pairs (g,g') of binary memoryless true/approximate downstream
        maps: the pointwise bound
            d(g(y_t), g'(y'_t)) <= d(y_t,y'_t) + d(g(y_t), g'(y_t)),
        the worst-trace/EH bound with downstream same-input error on the true
        input law, and the TV bound TV_C <= TV_1 + TV_2(Q_true) hold.
    """
    A, B = (0, 1), (0, 1)
    cells = [(s, a) for s in (0, 1) for a in A]
    words = list(itertools.product(A, repeat=2))
    maps = [(0, 0), (0, 1), (1, 0), (1, 1)]  # output tuple indexed by input 0,1

    exact_violations = {
        "worst_step": 0,
        "worst_trace": 0,
        "expected_hamming": 0,
        "distribution_tv": 0,
    }
    exact_tight = {
        "worst_step": 0,
        "worst_trace": 0,
        "expected_hamming": 0,
        "distribution_tv": 0,
    }
    approx_pointwise_violations = 0
    approx_eh_violations = 0
    approx_tv_violations = 0
    approx_trace_bound_tight = 0
    pairs_checked = 0
    exact_comparisons = 0
    approx_comparisons = 0

    for trans_vals in itertools.product((0, 1), repeat=4):
        for out_vals in itertools.product(B, repeat=4):
            base = MealyMachine(
                name=f"scan_base_{trans_vals}_{out_vals}",
                states=(0, 1),
                inputs=A,
                outputs=B,
                transition={cells[k]: trans_vals[k] for k in range(4)},
                output={cells[k]: out_vals[k] for k in range(4)},
                initial=(0,),
            )
            true_traces_by_word = {
                word: trace_machine(base, 0, word) for word in words
            }
            for rep_map in maps:
                pairs_checked += 1
                rep_traces_by_word = {
                    word: tuple(rep_map[symbol] for symbol in word) for word in words
                }
                upstream_pairs = [
                    (true_traces_by_word[w], rep_traces_by_word[w]) for w in words
                ]
                upstream_metrics = _metrics_from_trace_pairs(upstream_pairs)

                for g in maps:
                    exact_comparisons += 1
                    cascade_pairs = [
                        (
                            tuple(g[y] for y in true_traces_by_word[w]),
                            tuple(g[y] for y in rep_traces_by_word[w]),
                        )
                        for w in words
                    ]
                    cascade_metrics = _metrics_from_trace_pairs(cascade_pairs)
                    for key in exact_violations:
                        if cascade_metrics[key] > upstream_metrics[key]:
                            exact_violations[key] += 1
                        if cascade_metrics[key] == upstream_metrics[key]:
                            exact_tight[key] += 1

                true_y_dist = _trace_distribution(
                    [true_traces_by_word[w] for w in words]
                )
                for g in maps:
                    for gp in maps:
                        approx_comparisons += 1
                        # Pointwise and aggregate true-law bounds.
                        eh_cascade_sum = 0
                        eh_up_sum = 0
                        same_input_sum = 0
                        wt_cascade = 0
                        wt_up = 0
                        true_z_list = []
                        rep_z_list = []
                        true_y_g_list = []
                        true_y_gp_list = []
                        for w in words:
                            y = true_traces_by_word[w]
                            yp = rep_traces_by_word[w]
                            z = tuple(g[symbol] for symbol in y)
                            zp = tuple(gp[symbol] for symbol in yp)
                            true_z_list.append(z)
                            rep_z_list.append(zp)
                            true_y_g_list.append(tuple(g[symbol] for symbol in y))
                            true_y_gp_list.append(tuple(gp[symbol] for symbol in y))
                            mismatch = sum(0 if a == b else 1 for a, b in zip(y, yp))
                            same_input = sum(
                                0 if g[symbol] == gp[symbol] else 1
                                for symbol in y
                            )
                            cascade_err = sum(
                                0 if a == b else 1 for a, b in zip(z, zp)
                            )
                            if cascade_err > mismatch + same_input:
                                approx_pointwise_violations += 1
                            if cascade_err == mismatch + same_input:
                                approx_trace_bound_tight += 1
                            eh_cascade_sum += cascade_err
                            eh_up_sum += mismatch
                            same_input_sum += same_input
                            wt_cascade = max(wt_cascade, cascade_err)
                            wt_up = max(wt_up, mismatch)
                        if eh_cascade_sum > eh_up_sum + same_input_sum:
                            approx_eh_violations += 1
                        cascade_tv = total_variation(
                            _trace_distribution(true_z_list),
                            _trace_distribution(rep_z_list),
                        )
                        downstream_tv_true = total_variation(
                            _trace_distribution(true_y_g_list),
                            _trace_distribution(true_y_gp_list),
                        )
                        if cascade_tv > upstream_metrics[
                            "distribution_tv"
                        ] + downstream_tv_true:
                            approx_tv_violations += 1

    return {
        "domain": (
            "all 256 two-state binary Mealy machines initial (0,) x 4 one-state "
            "binary replacement maps; external alphabet {0,1}, horizon T=2, "
            "uniform iid law; downstream memoryless maps {00,01,10,11}"
        ),
        "upstream_pairs_checked": pairs_checked,
        "exact_downstream_comparisons": exact_comparisons,
        "exact_violations": exact_violations,
        "exact_violation_total": sum(exact_violations.values()),
        "exact_tight_counts": exact_tight,
        "approx_downstream_comparisons": approx_comparisons,
        "approx_pointwise_bound_violations": approx_pointwise_violations,
        "approx_eh_bound_violations": approx_eh_violations,
        "approx_tv_bound_violations": approx_tv_violations,
        "approx_trace_bound_tight_word_count": approx_trace_bound_tight,
    }


def memoryless_additive_tight_witness() -> dict[str, Any]:
    """Binary T=2 witness where memoryless exact-downstream bounds are tight.

    Upstream base: 2-state machine with transitions (0,0)->0,(0,1)->1,(1,0)->0,
    (1,1)->0 and outputs 0,0,0,1; replacement: one-state identity map.
    Downstream base: one-state constant-0 map; replacement: one-state identity.
    Under the uniform iid law on {0,1}^2, all three true-law bounds
    WT_C <= WT_1+WT_2, EH_C <= EH_1+EH_2, TV_C <= TV_1+TV_2 are exact equalities.
    """
    cells = [(0, 0), (0, 1), (1, 0), (1, 1)]
    up_base = MealyMachine(
        name="R_scan_tight_base",
        states=(0, 1),
        inputs=(0, 1),
        outputs=(0, 1),
        transition={cells[k]: (0, 1, 0, 0)[k] for k in range(4)},
        output={cells[k]: (0, 0, 0, 1)[k] for k in range(4)},
        initial=(0,),
    )
    up_cand = F.candidate_for(
        up_base,
        F.wire01(),
        name="up_identity_map",
        initial_map={0: 0},
    )
    down_base = F.const01(0)
    down_cand = F.candidate_for(
        down_base,
        F.wire01(),
        name="down_identity_for_const0",
        initial_map={0: 0},
    )
    T = 2
    law = InputLaw(
        name="uniform_iid_T2",
        weights={
            word: Fraction(1, 4)
            for word in itertools.product((0, 1), repeat=T)
        },
    )
    up_report = evaluate_candidate_on_law(up_base, up_cand, T, law)
    Q_true = induced_output_law(up_base, T, law, name="tight_Q_true")
    Q_repl = induced_output_law(
        up_base, T, law, name="tight_Q_repl", replacement=up_cand
    )
    down_true = evaluate_candidate_on_law(down_base, down_cand, T, Q_true)
    down_repl = evaluate_candidate_on_law(down_base, down_cand, T, Q_repl)
    comp_base, comp_cand = compose_candidate(
        up_base, up_cand, down_base, down_cand, name="tight_memoryless"
    )
    cascade = evaluate_candidate_on_law(comp_base, comp_cand, T, law)
    return {
        "T": T,
        "upstream_true_traces_by_word": {
            "".join(map(str, w)): list(trace_machine(up_base, 0, w))
            for w in itertools.product((0, 1), repeat=T)
        },
        "upstream_replacement_traces_by_word": {
            "".join(map(str, w)): list(
                trace_machine(up_cand.machine, 0, w)
            )
            for w in itertools.product((0, 1), repeat=T)
        },
        "Q_true_support": [list(w) for w in Q_true.weights],
        "Q_repl_support": [list(w) for w in Q_repl.weights],
        "component_upstream": {
            "worst_step": up_report["worst_step"],
            "worst_trace": up_report["worst_trace"],
            "expected_hamming": up_report["expected_hamming"],
            "distribution_tv": up_report["distribution_tv"],
        },
        "downstream_true_law": {
            "worst_step": down_true["worst_step"],
            "worst_trace": down_true["worst_trace"],
            "expected_hamming": down_true["expected_hamming"],
            "distribution_tv": down_true["distribution_tv"],
        },
        "downstream_replacement_law": {
            "worst_step": down_repl["worst_step"],
            "worst_trace": down_repl["worst_trace"],
            "expected_hamming": down_repl["expected_hamming"],
            "distribution_tv": down_repl["distribution_tv"],
        },
        "cascade": {
            "worst_step": cascade["worst_step"],
            "worst_trace": cascade["worst_trace"],
            "expected_hamming": cascade["expected_hamming"],
            "distribution_tv": cascade["distribution_tv"],
        },
        "tight": {
            "worst_trace_additive": cascade["worst_trace"]
            == up_report["worst_trace"] + down_true["worst_trace"],
            "expected_hamming_additive": cascade["expected_hamming"]
            == up_report["expected_hamming"] + down_true["expected_hamming"],
            "distribution_tv_additive": cascade["distribution_tv"]
            == up_report["distribution_tv"] + down_true["distribution_tv"],
        },
    }


# ---------------------------------------------------------------------------
# 2. Amplification constant and tight cascade table
# ---------------------------------------------------------------------------


def amplification_tightness_table() -> dict[str, Any]:
    """Upstream error 1 through memoryless, delay, window-parity and latch downstreams."""
    up_base = F.const0_single_input()
    up_cand = F.candidate_for(
        up_base,
        F.init1_then_zero_machine(),
        name="up_init1_then_zero",
        initial_map={0: 0},
    )
    downstreams = [
        ("wire", F.wire01(), "memoryless exact"),
        ("delay1", F.delay1(), "unit delay"),
        ("window_parity_m1", F.window_parity(1), "window m=1"),
        ("window_parity_m2", F.window_parity(2), "window m=2"),
        ("latch", F.latch_immediate01(), "unbounded-memory immediate latch"),
    ]
    rows = []
    for T in range(2, 9):
        external_law = InputLaw(
            name=f"unary_zero_T{T}", weights={(0,) * T: Fraction(1)}
        )
        up_report = evaluate_candidate_on_law(up_base, up_cand, T, external_law)
        row: dict[str, Any] = {
            "T": T,
            "upstream": {
                "worst_step": up_report["worst_step"],
                "worst_trace": up_report["worst_trace"],
                "expected_hamming": up_report["expected_hamming"],
                "distribution_tv": up_report["distribution_tv"],
            },
            "downstreams": {},
        }
        for label, down_base, kind in downstreams:
            down_cand = identity_candidate(down_base, name=f"identity_{label}")
            comp_base, comp_cand = compose_candidate(
                up_base, up_cand, down_base, down_cand, name=f"cascade_{label}_T{T}"
            )
            cascade_report = evaluate_candidate_on_law(
                comp_base, comp_cand, T, external_law
            )
            A_T = amplification_constant(down_base, T)
            row["downstreams"][label] = {
                "kind": kind,
                "A_T": A_T,
                "cascade_worst_step": cascade_report["worst_step"],
                "cascade_worst_trace": cascade_report["worst_trace"],
                "cascade_expected_hamming": cascade_report["expected_hamming"],
                "cascade_distribution_tv": cascade_report["distribution_tv"],
                "attains_A_T_times_upstream_worst": (
                    cascade_report["worst_trace"]
                    == A_T * up_report["worst_trace"]
                ),
            }
        rows.append(row)

    # Exact A_T report for a small horizon to expose influence coordinates.
    A_report = {
        label: amplification_report(down_base, 4)
        for label, down_base, _ in downstreams
    }
    return {
        "upstream_machines": {
            "base": "R_const0_unary (1 state, output 0)",
            "replacement": "R_init1_then_zero (2 states, outputs 1,0,0,...)",
        },
        "rows": rows,
        "amplification_reports_T4": A_report,
        "headline": {
            "T8_wire_worst_trace": rows[-1]["downstreams"]["wire"]["cascade_worst_trace"],
            "T8_delay1_worst_trace": rows[-1]["downstreams"]["delay1"]["cascade_worst_trace"],
            "T8_window_m1_worst_trace": rows[-1]["downstreams"]["window_parity_m1"]["cascade_worst_trace"],
            "T8_window_m2_worst_trace": rows[-1]["downstreams"]["window_parity_m2"]["cascade_worst_trace"],
            "T8_latch_worst_trace": rows[-1]["downstreams"]["latch"]["cascade_worst_trace"],
            "latch_equals_A_T_all_T": all(
                row["downstreams"]["latch"]["attains_A_T_times_upstream_worst"]
                for row in rows
            ),
            "window_m1_constant_two_from_T2": all(
                row["downstreams"]["window_parity_m1"]["cascade_worst_trace"] == 2
                for row in rows
            ),
            "window_m2_equals_min_T_3": all(
                row["downstreams"]["window_parity_m2"]["cascade_worst_trace"]
                == min(row["T"], 3)
                for row in rows
            ),
        },
    }


# ---------------------------------------------------------------------------
# 3. Rare-event TV vs EH / worst-trace separation
# ---------------------------------------------------------------------------


def rare_event_tv_eh_separation() -> dict[str, Any]:
    """Upstream difference only on a rare word: TV preserved, EH/WT amplified by latch."""
    up_base = F.wire01()
    up_cand = F.candidate_for(
        up_base,
        F.first_one_then_wire_machine(),
        name="up_first_one_then_wire",
        initial_map={0: 0},
    )
    rows = []
    for T in range(1, 7):
        w0 = (0,) * T
        w1 = (1,) + (0,) * (T - 1)
        law = InputLaw(
            name=f"rare_pair_T{T}",
            weights={w0: Fraction(1, 2), w1: Fraction(1, 2)},
        )
        up_report = evaluate_candidate_on_law(up_base, up_cand, T, law)
        row: dict[str, Any] = {
            "T": T,
            "law_support": [list(w0), list(w1)],
            "upstream": {
                "worst_step": up_report["worst_step"],
                "worst_trace": up_report["worst_trace"],
                "expected_hamming": up_report["expected_hamming"],
                "distribution_tv": up_report["distribution_tv"],
            },
            "downstreams": {},
        }
        for label, down_base in (("wire", F.wire01()), ("latch", F.latch_immediate01())):
            down_cand = identity_candidate(down_base, name=f"identity_{label}")
            comp_base, comp_cand = compose_candidate(
                up_base, up_cand, down_base, down_cand, name=f"rare_{label}_T{T}"
            )
            cascade_report = evaluate_candidate_on_law(
                comp_base, comp_cand, T, law
            )
            row["downstreams"][label] = {
                "cascade_worst_step": cascade_report["worst_step"],
                "cascade_worst_trace": cascade_report["worst_trace"],
                "cascade_expected_hamming": cascade_report["expected_hamming"],
                "cascade_distribution_tv": cascade_report["distribution_tv"],
            }
        rows.append(row)

    # Trace witnesses at T=4.
    T = 4
    w0, w1 = (0,) * T, (1, 0, 0, 0)
    law = InputLaw("rare_pair_T4", {w0: Fraction(1, 2), w1: Fraction(1, 2)})
    trace_rows = {}
    for label, down_base in (("wire", F.wire01()), ("latch", F.latch_immediate01())):
        down_cand = identity_candidate(down_base)
        comp_base, comp_cand = compose_candidate(
            up_base, up_cand, down_base, down_cand, name=f"rare_trace_{label}"
        )
        true_trace = trace_machine(comp_base, comp_base.initial[0], w0)
        rep_trace = trace_machine(
            comp_cand.machine, comp_cand.initial_map[comp_base.initial[0]], w0
        )
        trace_rows[label] = {
            "true_trace_on_w0": list(true_trace),
            "replacement_trace_on_w0": list(rep_trace),
        }
    return {
        "rows": rows,
        "T4_traces": trace_rows,
        "headline": {
            "upstream_T6": {
                "worst_step": rows[-1]["upstream"]["worst_step"],
                "worst_trace": rows[-1]["upstream"]["worst_trace"],
                "expected_hamming": rows[-1]["upstream"]["expected_hamming"],
                "distribution_tv": rows[-1]["upstream"]["distribution_tv"],
            },
            "wire_T6": rows[-1]["downstreams"]["wire"],
            "latch_T6": rows[-1]["downstreams"]["latch"],
            "tv_preserved_all_T": all(
                row["downstreams"]["latch"]["cascade_distribution_tv"]
                == row["upstream"]["distribution_tv"]
                == Fraction(1, 2)
                for row in rows
            ),
            "latch_eh_equals_pT": all(
                row["downstreams"]["latch"]["cascade_expected_hamming"]
                == Fraction(row["T"], 2)
                for row in rows
            ),
        },
    }


# ---------------------------------------------------------------------------
# 4. Stateful approximate downstream: true-law failure vs replacement-law bound
# ---------------------------------------------------------------------------


def true_law_stateful_failure() -> dict[str, Any]:
    """Delay downstream vs latch replacement: true-law error misses replacement-law error."""
    up_base = F.const0_single_input()
    up_cand = F.candidate_for(
        up_base,
        F.init1_then_zero_machine(),
        name="up_init1_then_zero",
        initial_map={0: 0},
    )
    down_base = F.delay1()
    down_cand = F.candidate_for(
        down_base,
        F.latch01(),
        name="down_latch_for_delay",
        initial_map={0: 0},
    )
    rows = []
    for T in range(2, 9):
        external_law = InputLaw(
            name=f"unary_zero_T{T}", weights={(0,) * T: Fraction(1)}
        )
        up_report = evaluate_candidate_on_law(up_base, up_cand, T, external_law)
        Q_true = induced_output_law(
            up_base, T, external_law, name=f"Q_true_T{T}"
        )
        Q_repl = induced_output_law(
            up_base,
            T,
            external_law,
            name=f"Q_repl_T{T}",
            replacement=up_cand,
        )
        down_true = evaluate_candidate_on_law(
            down_base, down_cand, T, Q_true
        )
        down_repl = evaluate_candidate_on_law(
            down_base, down_cand, T, Q_repl
        )
        comp_base, comp_cand = compose_candidate(
            up_base, up_cand, down_base, down_cand, name=f"delay_latch_T{T}"
        )
        cascade = evaluate_candidate_on_law(
            comp_base, comp_cand, T, external_law
        )
        A_T = amplification_constant(down_base, T)
        actual = cascade["worst_trace"]
        true_law_bound = A_T * up_report["worst_trace"] + down_true["worst_trace"]
        repl_law_bound = A_T * up_report["worst_trace"] + down_repl["worst_trace"]
        rows.append(
            {
                "T": T,
                "A_T": A_T,
                "upstream_worst_trace": up_report["worst_trace"],
                "downstream_true_law": {
                    "worst_step": down_true["worst_step"],
                    "worst_trace": down_true["worst_trace"],
                    "expected_hamming": down_true["expected_hamming"],
                    "distribution_tv": down_true["distribution_tv"],
                },
                "downstream_replacement_law": {
                    "worst_step": down_repl["worst_step"],
                    "worst_trace": down_repl["worst_trace"],
                    "expected_hamming": down_repl["expected_hamming"],
                    "distribution_tv": down_repl["distribution_tv"],
                },
                "true_Q": [list(w) for w in Q_true.weights],
                "replacement_Q": [list(w) for w in Q_repl.weights],
                "cascade": {
                    "worst_step": cascade["worst_step"],
                    "worst_trace": cascade["worst_trace"],
                    "expected_hamming": cascade["expected_hamming"],
                    "distribution_tv": cascade["distribution_tv"],
                },
                "bound_with_true_law_downstream": true_law_bound,
                "bound_with_replacement_law_downstream": repl_law_bound,
                "true_law_bound_violated": actual > true_law_bound,
                "replacement_law_bound_tight": actual == repl_law_bound,
                "tv_bound_holds": cascade["distribution_tv"]
                <= up_report["distribution_tv"]
                + down_true["distribution_tv"],
            }
        )
    return {
        "machines": {
            "upstream_base": "R_const0_unary (1 state)",
            "upstream_replacement": "R_init1_then_zero (2 states)",
            "downstream_base": "R_delay1 (2 states)",
            "downstream_replacement": "R_latch01 (2 states)",
        },
        "rows": rows,
        "headline": {
            "first_T_true_law_bound_violated": next(
                (row["T"] for row in rows if row["true_law_bound_violated"]), None
            ),
            "T8_cascade": rows[-1]["cascade"],
            "T8_true_law_bound": rows[-1]["bound_with_true_law_downstream"],
            "T8_replacement_law_bound": rows[-1]["bound_with_replacement_law_downstream"],
            "T8_replacement_law_bound_tight": rows[-1]["replacement_law_bound_tight"],
            "T8_tv_bound_holds": rows[-1]["tv_bound_holds"],
            "all_replacement_law_bounds_tight": all(
                row["replacement_law_bound_tight"] for row in rows
            ),
        },
    }


# ---------------------------------------------------------------------------
# 5. Feedback: amplification, masking, conditioning, and TV observation failure
# ---------------------------------------------------------------------------


def feedback_amplification_witness() -> dict[str, Any]:
    """Environment latch turns one same-input component error into T closed-loop errors."""
    region = F.const1_on_01()
    cand = F.wire01_candidate(region)
    latch_env = F.feedback_latch_env()
    mask_env = F.feedback_mask_env()
    rows = []
    for T in range(1, 9):
        external_law = InputLaw(
            name=f"unary_zero_T{T}", weights={(0,) * T: Fraction(1)}
        )
        closed_latch = evaluate_closed_loop(
            region, latch_env, cand, T, external_law
        )
        closed_mask = evaluate_closed_loop(
            region, mask_env, cand, T, external_law
        )
        true_interface_law = closed_loop_interface_law(
            region,
            latch_env,
            T,
            external_law,
            name=f"true_feedback_interface_T{T}",
        )
        component_on_true_path = evaluate_candidate_on_law(
            region, cand, T, true_interface_law
        )
        mask_interface_law = closed_loop_interface_law(
            region,
            mask_env,
            T,
            external_law,
            name=f"mask_feedback_interface_T{T}",
        )
        component_on_mask_path = evaluate_candidate_on_law(
            region, cand, T, mask_interface_law
        )
        open_loop_worst = exhaustive_worst_component_errors(region, cand, T)
        rows.append(
            {
                "T": T,
                "true_latch_interface_words": [
                    list(w) for w in true_interface_law.weights
                ],
                "component_on_true_interface_law": {
                    "worst_step": component_on_true_path["worst_step"],
                    "worst_trace": component_on_true_path["worst_trace"],
                    "expected_hamming": component_on_true_path["expected_hamming"],
                    "distribution_tv": component_on_true_path["distribution_tv"],
                },
                "closed_loop_latch_env": {
                    "worst_step": closed_latch["worst_step"],
                    "worst_trace": closed_latch["worst_trace"],
                    "expected_hamming": closed_latch["expected_hamming"],
                    "distribution_tv": closed_latch["distribution_tv"],
                },
                "component_on_mask_interface_law": {
                    "worst_step": component_on_mask_path["worst_step"],
                    "worst_trace": component_on_mask_path["worst_trace"],
                    "expected_hamming": component_on_mask_path["expected_hamming"],
                    "distribution_tv": component_on_mask_path["distribution_tv"],
                },
                "closed_loop_mask_env": {
                    "worst_step": closed_mask["worst_step"],
                    "worst_trace": closed_mask["worst_trace"],
                    "expected_hamming": closed_mask["expected_hamming"],
                    "distribution_tv": closed_mask["distribution_tv"],
                },
                "open_loop_worst_component": {
                    "worst_step": open_loop_worst["worst_step"],
                    "worst_trace": open_loop_worst["worst_trace"],
                    "worst_word": None
                    if open_loop_worst["worst_word"] is None
                    else list(open_loop_worst["worst_word"]),
                    "sup_law_tv": open_loop_worst["sup_law_tv"],
                },
            }
        )
    return {
        "machines": {
            "region": "R_const1_on_01 (1 state, output 1)",
            "replacement": "R_wire01 (1 state, output = input)",
            "feedback_latch_env": "2 states; omega(q)=q, eta=OR latch, nu=eta",
            "feedback_mask_env": "1 state; omega=1 always, nu=y",
        },
        "rows": rows,
        "headline": {
            "T8_component_on_true_path_worst_trace": rows[-1][
                "component_on_true_interface_law"
            ]["worst_trace"],
            "T8_closed_latch_worst_trace": rows[-1]["closed_loop_latch_env"][
                "worst_trace"
            ],
            "T8_closed_mask_worst_trace": rows[-1]["closed_loop_mask_env"][
                "worst_trace"
            ],
            "T8_open_loop_worst_trace": rows[-1]["open_loop_worst_component"][
                "worst_trace"
            ],
            "T1_closed_latch_worst_trace": rows[0]["closed_loop_latch_env"][
                "worst_trace"
            ],
            "amplification_starts_at_T2": (
                rows[0]["closed_loop_latch_env"]["worst_trace"]
                == rows[0]["component_on_true_interface_law"]["worst_trace"]
                and rows[1]["closed_loop_latch_env"]["worst_trace"]
                > rows[1]["component_on_true_interface_law"]["worst_trace"]
            ),
            "closed_latch_equals_T_all_T": all(
                row["closed_loop_latch_env"]["worst_trace"] == row["T"]
                and row["closed_loop_latch_env"]["expected_hamming"] == row["T"]
                for row in rows
            ),
            "component_on_true_path_equals_one_all_T": all(
                row["component_on_true_interface_law"]["worst_trace"] == 1
                and row["component_on_true_interface_law"]["expected_hamming"] == 1
                for row in rows
            ),
        },
    }


def feedback_tv_observation_failure() -> dict[str, Any]:
    """Symmetric feedback: component open-loop TV=0 under induced law, closed observation TV=1."""
    region = F.wire01()
    cand = F.not01_candidate(region)
    env = F.feedback_symmetric_env()
    rows = []
    for T in range(1, 4):
        external_law = InputLaw(
            name=f"uniform_iid_U01_T{T}",
            weights={
                word: Fraction(1, 2**T)
                for word in itertools.product((0, 1), repeat=T)
            },
        )
        induced_x = closed_loop_interface_law(
            region,
            env,
            T,
            external_law,
            name=f"induced_x_T{T}",
        )
        component = evaluate_candidate_on_law(region, cand, T, induced_x)
        closed = evaluate_closed_loop(region, env, cand, T, external_law)
        true_y_dist = closed_loop_trace_distribution(
            region, env, T, external_law, trace_kind="y"
        )
        rep_y_dist = closed_loop_trace_distribution(
            region, env, T, external_law, trace_kind="y", replacement=cand
        )
        raw_y_tv = total_variation(true_y_dist, rep_y_dist)
        rows.append(
            {
                "T": T,
                "induced_interface_law_support_size": len(induced_x.weights),
                "component_under_induced_interface_law": {
                    "worst_step": component["worst_step"],
                    "worst_trace": component["worst_trace"],
                    "expected_hamming": component["expected_hamming"],
                    "distribution_tv": component["distribution_tv"],
                },
                "closed_loop_observation": {
                    "worst_step": closed["worst_step"],
                    "worst_trace": closed["worst_trace"],
                    "expected_hamming": closed["expected_hamming"],
                    "distribution_tv": closed["distribution_tv"],
                },
                "closed_loop_raw_y_tv": raw_y_tv,
                "raw_y_true_support_size": len(true_y_dist),
                "raw_y_replacement_support_size": len(rep_y_dist),
            }
        )
    return {
        "machines": {
            "region": "R_wire01 (identity, 1 state)",
            "replacement": "R_not01 (1-state NOT)",
            "environment": "E_feedback_symmetric (2 states; x=u XOR q, q'=y, z=1[y==x])",
        },
        "rows": rows,
        "headline": {
            "component_tv_under_induced_law_all_zero": all(
                row["component_under_induced_interface_law"]["distribution_tv"] == 0
                for row in rows
            ),
            "closed_observation_tv_all_one": all(
                row["closed_loop_observation"]["distribution_tv"] == 1
                for row in rows
            ),
            "closed_raw_y_tv_all_zero": all(
                row["closed_loop_raw_y_tv"] == 0 for row in rows
            ),
            "T2_component_tv": rows[1]["component_under_induced_interface_law"][
                "distribution_tv"
            ],
            "T2_closed_observation_tv": rows[1]["closed_loop_observation"][
                "distribution_tv"
            ],
            "T2_closed_raw_y_tv": rows[1]["closed_loop_raw_y_tv"],
        },
    }


def feedback_raw_y_bounded_search() -> dict[str, Any]:
    """Bounded negative: raw-y closed-loop TV with memoryless components.

    Domain: memoryless binary-output components g,g' on ternary interface
    alphabet X={0,1,2} with the same output marginal under uniform inputs
    (12 ordered unequal pairs); two-state environment q in {0,1} with
    eta(q,u,y)=y (memory of previous output), omega(q,u) arbitrary map
    {0,1} x X -> X (all 3^6 = 729 maps), initial q=0, T in {2,3}, uniform
    iid external words U in X^T.  Recorded negative: no environment/pair has
    component open-loop TV=0 under the true induced interface law while the
    closed-loop raw output trace TV is positive.
    """
    X = (0, 1, 2)
    Y = (0, 1)
    funcs = [tuple(f) for f in itertools.product(Y, repeat=3)]
    pairs = []
    for g in funcs:
        for gp in funcs:
            if g == gp:
                continue
            marg_g = _trace_distribution([(g[x],) for x in X])
            marg_gp = _trace_distribution([(gp[x],) for x in X])
            if marg_g == marg_gp:
                pairs.append((g, gp))
    found = []
    for T in (2, 3):
        words = list(itertools.product(X, repeat=T))
        for omega_vals in itertools.product(X, repeat=6):
            omega = [omega_vals[:3], omega_vals[3:]]
            for g, gp in pairs:
                true_x = []
                true_y = []
                rep_y = []
                for word in words:
                    q = 0
                    xs = []
                    ys = []
                    qp = 0
                    yps = []
                    for u in word:
                        x = omega[q][u]
                        y = g[x]
                        xs.append(x)
                        ys.append(y)
                        q = y
                        xp = omega[qp][u]
                        yp = gp[xp]
                        yps.append(yp)
                        qp = yp
                    true_x.append(tuple(xs))
                    true_y.append(tuple(ys))
                    rep_y.append(tuple(yps))
                true_y_g = [tuple(g[x] for x in xs) for xs in true_x]
                true_y_gp = [tuple(gp[x] for x in xs) for xs in true_x]
                component_tv = total_variation(
                    _trace_distribution(true_y_g),
                    _trace_distribution(true_y_gp),
                )
                if component_tv != 0:
                    continue
                closed_tv = total_variation(
                    _trace_distribution(true_y), _trace_distribution(rep_y)
                )
                if closed_tv > 0:
                    found.append(
                        {
                            "T": T,
                            "omega": [list(omega[0]), list(omega[1])],
                            "g": list(g),
                            "gp": list(gp),
                            "component_tv": component_tv,
                            "closed_raw_y_tv": closed_tv,
                        }
                    )
                    break
            if found:
                break
        if found:
            break
    return {
        "domain": (
            "memoryless ternary->binary component pairs with same uniform "
            "marginal (12 pairs) x all 729 environments omega:{0,1}x{0,1,2}->{0,1,2} "
            "with q'=y, uniform external words in {0,1,2}^T, T=2,3"
        ),
        "component_pairs": len(pairs),
        "environments": 729,
        "horizons": [2, 3],
        "found_positive_closed_tv_with_zero_component_tv": found,
        "found_count": len(found),
    }


# ---------------------------------------------------------------------------
# 6. Reuse: parallel additivity, TV growth, and sequential cancellation
# ---------------------------------------------------------------------------


def _product_base_and_candidate_for_copies(
    module: MealyMachine,
    cand: Candidate,
    m: int,
    name: str,
) -> tuple[MealyMachine, Candidate]:
    return product_candidate([module] * m, [cand] * m, name=name)


def parallel_reuse_witness() -> dict[str, Any]:
    """Parallel copies: error additivity, TV subadditivity/growth, and TV=0 vs EH linear."""
    # A. Parity-accumulator module (2 states -> 1 state TV-zero map), T=2 uniform.
    module = F.parity_accumulate()
    cand = F.parity_map_candidate(module)
    T = 2
    parity_rows = []
    for m in (1, 2):
        base_product, cand_product = _product_base_and_candidate_for_copies(
            module, cand, m, name=f"parity_parallel_m{m}"
        )
        external_law = InputLaw(
            name=f"uniform_iid_product_T{T}",
            weights={
                word: Fraction(1, len(base_product.inputs) ** T)
                for word in itertools.product(base_product.inputs, repeat=T)
            },
        )
        report = evaluate_candidate_on_law(
            base_product,
            cand_product,
            T,
            external_law,
            output_distance=additive_nested_distance,
        )
        exact_candidate = identity_candidate(base_product)
        exact_report = evaluate_candidate_on_law(
            base_product,
            exact_candidate,
            T,
            external_law,
            output_distance=additive_nested_distance,
        )
        parity_rows.append(
            {
                "m": m,
                "T": T,
                "approx": {
                    "worst_step": report["worst_step"],
                    "worst_trace": report["worst_trace"],
                    "expected_hamming": report["expected_hamming"],
                    "distribution_tv": report["distribution_tv"],
                    "replacement_persistent_bits": report["costs"][
                        "persistent_bits"
                    ],
                    "replacement_table_bits": report["costs"]["table_bits"],
                },
                "exact": {
                    "reachable_states": exact_report["reachability"][
                        "replacement_states_reachable"
                    ],
                    "persistent_bits": exact_report["costs"]["persistent_bits"],
                    "table_bits": exact_report["costs"]["table_bits"],
                },
            }
        )
    component_report = evaluate_candidate_on_law(
        module,
        cand,
        T,
        InputLaw(
            name="uniform_iid_component_T2",
            weights={
                word: Fraction(1, 4)
                for word in itertools.product((0, 1), repeat=2)
            },
        ),
    )

    # B. NOT wires in parallel: TV=0 while EH and worst trace grow linearly with m.
    wire = F.wire01()
    not_cand = F.not01_candidate(wire)
    not_rows = []
    for m in (1, 2, 3):
        base_product, cand_product = _product_base_and_candidate_for_copies(
            wire, not_cand, m, name=f"not_parallel_m{m}"
        )
        external_law = InputLaw(
            name=f"uniform_iid_not_product_T2",
            weights={
                word: Fraction(1, len(base_product.inputs) ** 2)
                for word in itertools.product(base_product.inputs, repeat=2)
            },
        )
        report = evaluate_candidate_on_law(
            base_product,
            cand_product,
            2,
            external_law,
            output_distance=additive_nested_distance,
        )
        not_rows.append(
            {
                "m": m,
                "worst_step": report["worst_step"],
                "worst_trace": report["worst_trace"],
                "expected_hamming": report["expected_hamming"],
                "distribution_tv": report["distribution_tv"],
            }
        )

    # C. Constant-0 vs wire in parallel at T=1: TV grows as 1-2^{-m}, EH=m/2.
    const_cand = F.const01_candidate(wire, 0)
    const_rows = []
    for m in (1, 2, 3):
        base_product, cand_product = _product_base_and_candidate_for_copies(
            wire, const_cand, m, name=f"const0_parallel_m{m}"
        )
        external_law = InputLaw(
            name="uniform_iid_T1",
            weights={
                (symbol,): Fraction(1, len(base_product.inputs))
                for symbol in base_product.inputs
            },
        )
        report = evaluate_candidate_on_law(
            base_product,
            cand_product,
            1,
            external_law,
            output_distance=additive_nested_distance,
        )
        const_rows.append(
            {
                "m": m,
                "worst_step": report["worst_step"],
                "worst_trace": report["worst_trace"],
                "expected_hamming": report["expected_hamming"],
                "distribution_tv": report["distribution_tv"],
                "formula_tv": Fraction(1) - Fraction(1, 2**m),
                "formula_eh": Fraction(m, 2),
            }
        )

    return {
        "parity_module": {
            "component_report_T2": {
                "worst_step": component_report["worst_step"],
                "worst_trace": component_report["worst_trace"],
                "expected_hamming": component_report["expected_hamming"],
                "distribution_tv": component_report["distribution_tv"],
            },
            "parallel_rows": parity_rows,
            "shared_program_note": (
                "Standalone module table accounting: exact 2-state module has "
                f"{parity_rows[0]['exact']['table_bits']} table bits and "
                f"{parity_rows[0]['exact']['persistent_bits']} persistent state bit; "
                "approximate 1-state map has "
                f"{parity_rows[0]['approx']['replacement_table_bits']} table bits and "
                f"{parity_rows[0]['approx']['replacement_persistent_bits']} persistent bits. "
                "Shared compiled program is paid once; state registers multiply."
            ),
        },
        "not_parallel_rows": not_rows,
        "const0_parallel_rows": const_rows,
        "headline": {
            "parity_component_tv": component_report["distribution_tv"],
            "parity_m2_worst_trace": parity_rows[-1]["approx"]["worst_trace"],
            "parity_m2_expected_hamming": parity_rows[-1]["approx"][
                "expected_hamming"
            ],
            "parity_m2_tv": parity_rows[-1]["approx"]["distribution_tv"],
            "parity_m2_exact_persistent_bits": parity_rows[-1]["exact"][
                "persistent_bits"
            ],
            "parity_m2_approx_persistent_bits": parity_rows[-1]["approx"][
                "replacement_persistent_bits"
            ],
            "not_m3_tv": not_rows[-1]["distribution_tv"],
            "not_m3_eh": not_rows[-1]["expected_hamming"],
            "not_m3_worst_trace": not_rows[-1]["worst_trace"],
            "const0_tv_growth": [str(row["distribution_tv"]) for row in const_rows],
            "const0_tv_formula_matches": all(
                row["distribution_tv"] == row["formula_tv"] for row in const_rows
            ),
            "const0_eh_formula_matches": all(
                row["expected_hamming"] == row["formula_eh"] for row in const_rows
            ),
            "const0_tv_subadditive": all(
                row["distribution_tv"] <= row["m"] * Fraction(1, 2)
                for row in const_rows
            ),
        },
    }


def sequential_reuse_cancellation() -> dict[str, Any]:
    """Reusing the same NOT approximation twice cancels: exact on even-depth chains."""
    base_one = F.wire01()
    cand_one = F.not01_candidate(base_one)
    T = 1
    law = InputLaw(
        name="biased_T1",
        weights={(0,): Fraction(1, 4), (1,): Fraction(3, 4)},
    )
    rows = []
    for m in range(1, 5):
        base = base_one
        cand = cand_one
        for _ in range(m - 1):
            base, cand = compose_candidate(
                base,
                cand,
                base_one,
                cand_one,
                name=f"seq_m{m}",
            )
        report = evaluate_candidate_on_law(base, cand, T, law)
        rows.append(
            {
                "stages": m,
                "worst_step": report["worst_step"],
                "worst_trace": report["worst_trace"],
                "expected_hamming": report["expected_hamming"],
                "distribution_tv": report["distribution_tv"],
                "exact_zero_error": report["worst_trace"] == 0,
            }
        )
    return {
        "component_vector_T1_biased": {
            "worst_step": 1,
            "worst_trace": 1,
            "expected_hamming": 1,
            "distribution_tv": Fraction(1, 2),
        },
        "rows": rows,
        "headline": {
            "even_stages_exact": all(
                row["exact_zero_error"]
                for row in rows
                if row["stages"] % 2 == 0
            ),
            "odd_stages_match_component": all(
                row["worst_trace"] == 1
                and row["expected_hamming"] == 1
                and row["distribution_tv"] == Fraction(1, 2)
                for row in rows
                if row["stages"] % 2 == 1
            ),
            "m2_error": rows[1]["worst_trace"],
            "m1_tv": rows[0]["distribution_tv"],
            "m2_tv": rows[1]["distribution_tv"],
        },
    }


# ---------------------------------------------------------------------------
# 7. Bounded minimality scans
# ---------------------------------------------------------------------------


def minimality_scan() -> dict[str, Any]:
    """Enumerate all 1- and 2-state binary machines to locate first amplification."""
    A, B = (0, 1), (0, 1)
    cells = [(s, a) for s in (0, 1) for a in A]

    one_state_maps = list(itertools.product(B, repeat=2))
    one_state_rows = []
    for T in (1, 2, 3, 4):
        max_A = 0
        distribution: Counter[int] = Counter()
        for out_map in one_state_maps:
            machine = MealyMachine(
                name=f"one_state_{out_map}",
                states=(0,),
                inputs=A,
                outputs=B,
                transition={(0, a): 0 for a in A},
                output={(0, a): out_map[i] for i, a in enumerate(A)},
                initial=(0,),
            )
            A_T = amplification_constant(machine, T)
            distribution[A_T] += 1
            max_A = max(max_A, A_T)
        one_state_rows.append(
            {
                "T": T,
                "max_A_T": max_A,
                "distribution": {str(k): v for k, v in sorted(distribution.items())},
            }
        )

    two_state_rows = []
    for T in (1, 2, 3, 4):
        distribution: Counter[int] = Counter()
        max_A = 0
        count_equal_T = 0
        for trans_vals in itertools.product((0, 1), repeat=4):
            for out_vals in itertools.product(B, repeat=4):
                machine = MealyMachine(
                    name="scan_two_state",
                    states=(0, 1),
                    inputs=A,
                    outputs=B,
                    transition={cells[k]: trans_vals[k] for k in range(4)},
                    output={cells[k]: out_vals[k] for k in range(4)},
                    initial=(0,),
                )
                A_T = amplification_constant(machine, T)
                distribution[A_T] += 1
                max_A = max(max_A, A_T)
                if A_T == T:
                    count_equal_T += 1
        two_state_rows.append(
            {
                "T": T,
                "machine_count": 256,
                "max_A_T": max_A,
                "count_A_T_equal_T": count_equal_T,
                "distribution": {str(k): v for k, v in sorted(distribution.items())},
            }
        )

    # Witness state counts.
    up_base = F.const0_single_input()
    up_cand = F.candidate_for(
        up_base,
        F.init1_then_zero_machine(),
        initial_map={0: 0},
    )
    return {
        "one_state_binary_machines": {
            "count": len(one_state_maps),
            "rows": one_state_rows,
            "max_A_T_all_le_one": all(row["max_A_T"] <= 1 for row in one_state_rows),
        },
        "two_state_binary_machines": {
            "rows": two_state_rows,
            "max_A_T_equals_T_all_scanned": all(
                row["max_A_T"] == row["T"] for row in two_state_rows
            ),
        },
        "witness_state_counts": {
            "upstream_base_states": len(up_base.states),
            "upstream_replacement_states": len(up_cand.machine.states),
            "downstream_latch_states": len(F.latch_immediate01().states),
            "feedback_latch_env_states": len(F.feedback_latch_env().states),
            "feedback_mask_env_states": len(F.feedback_mask_env().states),
            "minimal_environment_states_for_state_memory": 2,
        },
        "headline": {
            "no_one_state_amplification_above_one": all(
                row["max_A_T"] <= 1 for row in one_state_rows
            ),
            "two_state_reaches_T_each_scanned_T": all(
                row["max_A_T"] == row["T"] for row in two_state_rows
            ),
            "T4_two_state_machines_with_A_eq_T": two_state_rows[-1][
                "count_A_T_equal_T"
            ],
        },
    }


# ---------------------------------------------------------------------------
# Top-level aggregation
# ---------------------------------------------------------------------------


def all_witnesses() -> dict[str, Any]:
    return {
        "memoryless_contraction_scan": memoryless_contraction_scan(),
        "memoryless_additive_tight_witness": memoryless_additive_tight_witness(),
        "amplification_tightness": amplification_tightness_table(),
        "rare_event_tv_eh": rare_event_tv_eh_separation(),
        "true_law_stateful_failure": true_law_stateful_failure(),
        "feedback_amplification": feedback_amplification_witness(),
        "feedback_tv_observation_failure": feedback_tv_observation_failure(),
        "feedback_raw_y_bounded_search": feedback_raw_y_bounded_search(),
        "parallel_reuse": parallel_reuse_witness(),
        "sequential_reuse_cancellation": sequential_reuse_cancellation(),
        "minimality_scan": minimality_scan(),
    }
