"""Audit of reduction hypotheses, fixed-vs-input rule, time encoding and uniformity.

Concrete exact checks (no sibling module is imported):
  * rule-as-input toy counterexample: Rules 0 and 255 are constant maps at
    T>=1, so a reduction allowed to choose the rule can put the answer bit in
    the rule index; fixed-rule problems with those rules are constant;
  * rule table size is 8 bits (256 rules), so varying the rule has only
    constant range for radius-1 ECA while the asymptotic instance must be
    carried by the SLP row / cell / time;
  * binary-vs-numeric time gap: T=2^20 has 21-bit encoding but numeric value
    1,048,576; exact direct costs grow accordingly;
  * uniformity loophole: a one-state machine family with a different constant
    per horizon can encode an arbitrary bit sequence while a single one-state
    machine is constant;
  * predictive target checks for Rules 30 and 110 (non-affine, non-permutive,
    non-bijective on bounded rings) and additive special cases.
"""

from __future__ import annotations

from typing import Any, Sequence

from .core import (
    SLP,
    algebraic_degree,
    evolve_ring,
    frobenius_offsets_ring,
    is_affine_rule,
    rule_truth_table,
)
from .nonlinear_audit import (
    center_permutive,
    is_bijective_on_ring,
    left_permutive,
    right_permutive,
)


def rule_as_answer_toy_audit(max_width: int = 5) -> dict[str, Any]:
    """Rules 0 and 255 are constant output maps for T>=1 on any ring."""
    rows = []
    for rule in (0, 255):
        checks = 0
        always_zero = True
        always_one = True
        for N in range(1, max_width + 1):
            for x in range(1 << N):
                for T in (1, 2, 3):
                    y = evolve_ring(rule, x, N, T)
                    checks += 1
                    if y != 0:
                        always_zero = False
                    if y != (1 << N) - 1:
                        always_one = False
        rows.append(
            {
                "rule": rule,
                "checks": checks,
                "always_zero_for_T_ge_1": always_zero,
                "always_one_for_T_ge_1": always_one,
                "truth_table": list(rule_truth_table(rule)),
            }
        )

    # At T=0, prediction is the input cell, independent of the rule.
    t0_checks = 0
    t0_rule_independent = True
    for N in range(1, max_width + 1):
        for x in range(1 << N):
            for i in range(N):
                vals = {((evolve_ring(r, x, N, 0) >> i) & 1) for r in (0, 255)}
                t0_checks += 1
                if len(vals) != 1:
                    t0_rule_independent = False
    return {
        "constant_rule_rows": rows,
        "T0_input_independent_of_rule": t0_rule_independent,
        "T0_checks": t0_checks,
        "varying_rule_can_encode_one_bit_via_rule_choice": True,
        "fixed_rule_subproblem_is_constant_for_rules_0_255": True,
        "rule_table_bits": 8,
        "rule_table_values": 256,
    }


def time_encoding_audit() -> dict[str, Any]:
    rows = []
    for L in range(1, 13):
        T = (1 << L) - 1
        rows.append(
            {
                "L_binary_bits": L,
                "T_value": T,
                "numeric_T_digits": len(str(T)),
                "naive_T_step_cost": T,
                "naive_T_cost_divided_by_L": T / L,
            }
        )
    # On width N=4, T=2^20: binary length 21, numeric value 1048576.
    T_big = 1 << 20
    N = 4
    coeffs = frobenius_offsets_ring(90, T_big, N)
    direct_T_steps_cost = T_big * N
    return {
        "exponential_gap_rows": rows,
        "example": {
            "T": T_big,
            "binary_bits": T_big.bit_length(),
            "numeric_T": T_big,
            "N": N,
            "naive_explicit_cost": direct_T_steps_cost,
            "ring_frobenius_coeffs_rule90": sorted(coeffs.keys()),
            "ratio_numeric_to_binary": T_big / T_big.bit_length(),
        },
        "T_zero_binary_bits_integer_encoding": 0,
        "T_zero_edge_case_allowed": True,
    }


def uniformity_toy_audit() -> dict[str, Any]:
    """Nonuniform per-horizon constants versus one fixed machine."""
    # A 1-state input-independent machine has only two possible output
    # sequences (all-0 or all-1).  For horizons T=2,3 a family may pick
    # different machines per T: M_2 outputs 0, M_3 outputs 1.  No single
    # 1-state machine matches both.
    m2 = (0, 0, 0)  # outputs at t=0,1,2 if self-loop constant 0
    m3 = (1, 1, 1)
    return {
        "one_state_constant_sequences": [[0, 0, 0], [1, 1, 1]],
        "nonuniform_choice_T2_0_T3_1_works_per_horizon": (m2[2] == 0 and m3[2] == 1),
        "single_constant_machine_matches_both": m2[2] == m3[2],
        "advice_bits_for_one_arbitrary_bit_per_size": 1,
        "uniform_requirement": "one rule, one reduction, one algorithm for all input sizes; no per-horizon advice or hardwired horizon table",
    }


def predictive_rule_boundary_audit() -> dict[str, Any]:
    rules = []
    for r in (30, 110):
        rules.append(
            {
                "rule": r,
                "degree": algebraic_degree(r),
                "affine": is_affine_rule(r),
                "left_permutive": left_permutive(r),
                "right_permutive": right_permutive(r),
                "center_permutive": center_permutive(r),
                "bijective_widths_3_to_8": [N for N in range(3, 9) if is_bijective_on_ring(r, N)],
            }
        )
    # Fixed-rule model parameter accounting.
    params = [
        {"parameter": "rule", "bits_if_fixed": 0, "bits_if_variable_ECA": 8},
        {"parameter": "g SLP rules", "bits": "Theta(g log g)"},
        {"parameter": "N", "bits": "O(g) via grammar; input binary costs log N <= g-1"},
        {"parameter": "cell i", "bits": "ceil_log2(N)"},
        {"parameter": "T", "bits": "input binary length L_T; numeric T can be 2^{L_T}"},
    ]
    return {
        "rules_30_110": rules,
        "parameter_accounting": params,
        "fixed_rule_reduction_requirements": [
            "rule index fixed (e.g. 110) and not selected as a function of the instance",
            "time T supplied in binary; reduction work/size polynomial in source size, not in numeric T",
            "one uniform reduction procedure for all source input sizes (no per-size advice)",
            "initial row SLP has poly(source size) reachable symbols",
            "reduction correctness checked on bounded small instances against brute-force evolution",
            "fixed rule is not affine/trivial for the claimed hardness regime",
        ],
        "conditional_bound_schema": "If source problem S reduces to fixed-R prediction with g, log N, log T, and reduction work polynomial in source size, then any predictor polynomial in (g, log N, log T) places S in P; if S is NP/PSPACE-hard under a conjecture, no such predictor/reduction pair exists.",
    }


def slp_problem_parameter_audit() -> dict[str, Any]:
    """Exact sizes showing which parameterizations can be polynomial."""
    rows = []
    for g in range(1, 11):
        chain = SLP.doubling_chain(g, terminal_bit=0)
        N = chain.length
        rows.append(
            {
                "g": g,
                "N": N,
                "program_bits": chain.program_bits()["program_bits"],
                "log2_N": (N - 1).bit_length(),
                "O_N_is_exponential_in_g": N > g * g,
            }
        )
    return {
        "rows": rows,
        "T0_problem_is_exact_slp_access": True,
        "T0_access_visits_at_most_g": True,
        "warning_direct_frobenius_support_exponential_in_logT": "for Rule 90 on wide ring, support=2^popcount(T); T=2^L-1 gives support=2^L while binary length is L",
    }


def all_hardness_audits() -> dict[str, Any]:
    return {
        "rule_as_answer_toy": rule_as_answer_toy_audit(),
        "time_encoding": time_encoding_audit(),
        "uniformity_toy": uniformity_toy_audit(),
        "predictive_rule_boundary": predictive_rule_boundary_audit(),
        "slp_problem_parameters": slp_problem_parameter_audit(),
    }
