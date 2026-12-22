"""Round-6 lane 10 target 8: approximate cascade error theory audit.

All error regimes are exact rational/integer computations on small explicit
deterministic cascades and one feedback/state-latch fixture.  Separates:
pointwise worst trace, pointwise per-step, marginal output TV, joint trace TV,
expected Hamming, and feedback amplification.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from typing import Any, Callable, Sequence


def tv_exact(p: dict[tuple, Fraction], q: dict[tuple, Fraction]) -> Fraction:
    keys = set(p) | set(q)
    return Fraction(1, 2) * sum(
        abs(p.get(k, Fraction(0)) - q.get(k, Fraction(0))) for k in keys
    )


def distribution_from_map(
    input_law: dict[int, Fraction], map_seq: Sequence[Callable[[int], int]]
) -> dict[tuple[int, ...], Fraction]:
    dist: dict[tuple[int, ...], Fraction] = {}
    for x0, prob in input_law.items():
        if prob == 0:
            continue
        trace = []
        x = x0
        for f in map_seq:
            x = f(x)
            trace.append(x)
        dist[tuple(trace)] = dist.get(tuple(trace), Fraction(0)) + prob
    return dist


def cascade_metrics(
    alphabet_size: int,
    input_law: dict[int, Fraction],
    exact_maps: Sequence[Callable[[int], int]],
    approx_maps: Sequence[Callable[[int], int]],
) -> dict[str, Any]:
    T = len(exact_maps)
    exact_dist = distribution_from_map(input_law, exact_maps)
    approx_dist = distribution_from_map(input_law, approx_maps)
    # Per-start traces.
    starts = []
    worst_trace = 0
    expected_hamming = Fraction(0)
    per_step_discrepancy = [Fraction(0) for _ in range(T)]
    for x0, prob in input_law.items():
        if prob == 0:
            continue
        ex = []
        ap = []
        x = x0
        y = x0
        for f, g in zip(exact_maps, approx_maps):
            x = f(x)
            y = g(y)
            ex.append(x)
            ap.append(y)
        h = sum(1 for a, b in zip(ex, ap) if a != b)
        worst_trace = max(worst_trace, h)
        expected_hamming += prob * h
        for t in range(T):
            if ex[t] != ap[t]:
                per_step_discrepancy[t] += prob
        starts.append(
            {"x0": x0, "exact": ex, "approx": ap, "hamming": h}
        )
    # Marginal TV at each time and final.
    marginal_tvs = []
    for t in range(T):
        p_t: dict[tuple, Fraction] = {}
        q_t: dict[tuple, Fraction] = {}
        for trace, prob in exact_dist.items():
            p_t[(trace[t],)] = p_t.get((trace[t],), Fraction(0)) + prob
        for trace, prob in approx_dist.items():
            q_t[(trace[t],)] = q_t.get((trace[t],), Fraction(0)) + prob
        marginal_tvs.append(tv_exact(p_t, q_t))
    return {
        "T": T,
        "starts": starts,
        "worst_trace_hamming": worst_trace,
        "expected_hamming": str(expected_hamming),
        "expected_hamming_value": expected_hamming,
        "per_step_discrepancy_probs": [str(x) for x in per_step_discrepancy],
        "marginal_tvs": [str(x) for x in marginal_tvs],
        "final_marginal_tv": str(marginal_tvs[-1]) if marginal_tvs else "0",
        "joint_trace_tv": str(tv_exact(exact_dist, approx_dist)),
    }


def not_identity_fixture() -> dict[str, Any]:
    """Uniform binary input; exact NOT vs identity component, T=1..4."""
    law = {0: Fraction(1, 2), 1: Fraction(1, 2)}
    f = lambda x: 1 - x
    g = lambda x: x
    rows = []
    for T in (1, 2, 3, 4):
        m = cascade_metrics(2, law, [f] * T, [g] * T)
        rows.append(
            {
                "T": T,
                "worst_trace_hamming": m["worst_trace_hamming"],
                "expected_hamming": m["expected_hamming"],
                "marginal_tvs": m["marginal_tvs"],
                "final_marginal_tv": m["final_marginal_tv"],
                "joint_trace_tv": m["joint_trace_tv"],
            }
        )
    return {
        "fixture": "binary_uniform_NOT_vs_identity",
        "rows": rows,
        "component_standalone": {
            "single_step_TV": "0",
            "single_step_expected_hamming": "1",
            "single_step_worst_hamming": 1,
        },
        "findings": [
            "Each component's standalone output-distribution TV is 0 (both map "
            "the uniform law to uniform), yet for T>=2 joint trace TV is 1.",
            "All per-time marginal TVs are 0 while expected Hamming and worst "
            "trace grow as ceil(T/2): marginal/trace TV are different objects.",
            "For even T the final output distribution TV is 0 and the final "
            "bit may even agree (cancellation), while trajectory error remains.",
        ],
    }


def mod_m_fixture(m: int = 5) -> dict[str, Any]:
    """Uniform Z_m input; exact increment vs identity; worst trace precisely T."""
    law = {x: Fraction(1, m) for x in range(m)}
    f = lambda x: (x + 1) % m
    g = lambda x: x
    rows = []
    for T in (1, 2, 3, 4):
        mt = cascade_metrics(m, law, [f] * T, [g] * T)
        rows.append(
            {
                "T": T,
                "worst_trace_hamming": mt["worst_trace_hamming"],
                "expected_hamming": mt["expected_hamming"],
                "marginal_tvs": mt["marginal_tvs"],
                "final_marginal_tv": mt["final_marginal_tv"],
                "joint_trace_tv": mt["joint_trace_tv"],
            }
        )
    return {
        "fixture": "Z5_uniform_increment_vs_identity",
        "rows": rows,
        "tightness": (
            "Every component has worst-case immediate error 1 and TV 0 under "
            "uniform input; the T-cascade has worst trace error T, so T*eps "
            "is a tight worst-case upper bound in this stateless feedforward "
            "fixture, while distributional single-step TV 0 predicts nothing."
        ),
    }


def feedback_latch_fixture() -> dict[str, Any]:
    """Exact stays in state 1 output1; approximate transition flips to 0."""
    # Exact: state 1, output1, self-loop.
    # Approx: states A (output1 -> B on input0), B (output0 -> B).
    rows = []
    for T in (1, 2, 3, 4, 5):
        exact_outputs = [1] * T
        approx_outputs = [1] + [0] * (T - 1)
        hamming = sum(
            1 for a, b in zip(exact_outputs, approx_outputs) if a != b
        )
        rows.append(
            {
                "T": T,
                "exact_outputs": exact_outputs,
                "approx_outputs": approx_outputs,
                "trace_hamming": hamming,
                "per_step_discrepancy": [
                    1 if a != b else 0
                    for a, b in zip(exact_outputs, approx_outputs)
                ],
                "deterministic_trace_tv": "0" if hamming == 0 else "1",
            }
        )
    return {
        "fixture": "feedback_state_latch_one_wrong_transition",
        "rows": rows,
        "component_table_edit_distance": {
            "states": 2,
            "transitions": 2,
            "wrong_transition_entries": 1,
            "t0_outputs_match": True,
        },
        "findings": [
            "One wrong transition entry (immediate output at t=0 agrees on the "
            "reachable initial state) produces T-1 output errors at horizon T.",
            "A component error vector recording only immediate output error "
            "(0 at t=0) or one table edit cannot bound feedback cascade trace "
            "error without a horizon/state-error amplification factor.",
        ],
    }


def domain_reuse_fixture() -> dict[str, Any]:
    """Component error 0 on declared domain {0}, but reused on input 1."""
    # exact identity; approx g(0)=0,g(1)=0.
    f = lambda x: x
    g = lambda x: 0
    rows = []
    for T in (1, 2, 3):
        # Start at 1 (outside declared standalone domain {0}).
        exact = [1] * T
        approx = [0] * T
        rows.append(
            {
                "T": T,
                "exact_outputs": exact,
                "approx_outputs": approx,
                "trace_hamming": T,
            }
        )
    return {
        "fixture": "domain_shift_reuse",
        "declared_standalone_domain": [0],
        "standalone_errors_on_domain": {"TV": "0", "expected": "0", "worst": 0},
        "reused_start": 1,
        "rows": rows,
        "finding": (
            "An error vector certified only on a declared input distribution "
            "or domain does not bound a cascade that presents inputs outside "
            "that domain; the hypothesis must quantify over all inputs/states "
            "reachable in composition."
        ),
    }


def ordering_reversal_fixture() -> dict[str, Any]:
    """Single-step approximations to identity on uniform binary input."""
    law = {0: Fraction(1, 2), 1: Fraction(1, 2)}
    exact = lambda x: x
    approx_not = lambda x: 1 - x
    approx_zero = lambda x: 0
    m_not = cascade_metrics(2, law, [exact], [approx_not])
    m_zero = cascade_metrics(2, law, [exact], [approx_zero])
    return {
        "fixture": "identity_target_uniform_binary",
        "NOT_approx": {
            "TV": m_not["joint_trace_tv"],
            "expected_hamming": m_not["expected_hamming"],
            "worst_hamming": m_not["worst_trace_hamming"],
        },
        "zero_const_approx": {
            "TV": m_zero["joint_trace_tv"],
            "expected_hamming": m_zero["expected_hamming"],
            "worst_hamming": m_zero["worst_trace_hamming"],
        },
        "ordering_reversal": {
            "TV_relation": "NOT (0) < zero-const (1/2)",
            "expected_hamming_relation": "NOT (1) > zero-const (1/2)",
            "worst_relation": "NOT (1) = zero-const (1)",
        },
        "finding": (
            "TV and expected Hamming order approximations differently; neither "
            "bounds the other without normalization or a shared coupling."
        ),
    }


def approx_cascade_audit() -> dict[str, Any]:
    return {
        "not_identity": not_identity_fixture(),
        "mod_m_increment": mod_m_fixture(5),
        "feedback_latch": feedback_latch_fixture(),
        "domain_reuse": domain_reuse_fixture(),
        "ordering_reversal": ordering_reversal_fixture(),
        "characterization": {
            "coupled_run_bound": (
                "Under a common coupling of exact and approximate runs with "
                "identical inputs, let D_t be the indicator of an output "
                "discrepancy at step t.  Then expected Hamming = sum_t E[D_t], "
                "worst trace error = max sum_t D_t, and P(trace differs) <= "
                "E[sum_t D_t]; TV of joint trace laws <= P(trace differs) <= "
                "sum_t E[D_t].  Per-time marginal TV alone is only a lower "
                "bound on disagreement probability and does not control joint "
                "trajectory TV."
            ),
            "feedforward_tight_condition": (
                "For stateless feedforward cascades with worst-case per-step "
                "error eps_i over all inputs, worst trace error <= sum_i eps_i, "
                "tight (Z5 increment vs identity).  Errors can cancel (binary "
                "NOT parity), so the bound is an upper bound, not an identity."
            ),
            "feedback_condition": (
                "With feedback/state reuse, output errors persist when state "
                "trajectories diverge: one wrong transition entry yields T-1 "
                "output errors.  A valid bound needs a state-error contraction/"
                "gain or per-horizon amplification factor; a component error "
                "vector of immediate outputs or TV does not control it."
            ),
            "same_input_requirement": (
                "If component errors are certified only on a standalone input "
                "domain/law, composition changes the input law; the vector "
                "does not bound the composed error unless it is worst-case "
                "over the composed reachable inputs."
            ),
        },
    }
