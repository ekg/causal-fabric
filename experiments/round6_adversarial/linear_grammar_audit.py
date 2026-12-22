"""Round-6 lane 10 target 5: additive/linear CA grammar compression audit.

Exact checks on periodic binary rings for all 8 additive elementary rules:
  * Frobenius factorization F^t = product_{k: bit_k(t)=1} F^{2^k}, where each
    factor has the same <=3 taps shifted by 2^k modulo the ring width;
  * all-input equality against direct simulation on bounded grids;
  * exact gate/work accounting, flat-table and unrolled-circuit comparisons;
  * exact single-cell query support for Rule 90 and its decision-tree cost.
"""

from __future__ import annotations

from itertools import product
from typing import Any, Sequence

from .partition_audit import rule_linear_taps, ring_matrix


def additive_rules() -> list[int]:
    rules = []
    for a, b, d in product((0, 1), repeat=3):
        r = 0
        for l, c, h in product((0, 1), repeat=3):
            bit = (a & l) ^ (b & c) ^ (d & h)
            if bit:
                r |= 1 << (4 * l + 2 * c + h)
        rules.append(r)
    return sorted(rules)


def ring_step(rule: int, x: int, w: int) -> int:
    """Apply one radius-1 rule step on the periodic ring of width w."""
    a, b, d = rule_linear_taps(rule)
    y = 0
    for i in range(w):
        bit = 0
        if a:
            bit ^= (x >> ((i - 1) % w)) & 1
        if b:
            bit ^= (x >> i) & 1
        if d:
            bit ^= (x >> ((i + 1) % w)) & 1
        if bit:
            y |= 1 << i
    return y


def factor_shifts(rule: int, w: int, k: int) -> list[int]:
    """Distinct parity-odd shifts (mod w) of F^{2^k}."""
    a, b, d = rule_linear_taps(rule)
    coeff: dict[int, int] = {}
    s = pow(2, k, w) if w > 1 else 0
    for tap, shift in ((a, -s), (b, 0), (d, s)):
        if tap:
            pos = shift % w
            coeff[pos] = coeff.get(pos, 0) ^ 1
    return sorted(pos for pos, c in coeff.items() if c)


def apply_factor(rule: int, x: int, w: int, k: int) -> int:
    shifts = factor_shifts(rule, w, k)
    y = 0
    for i in range(w):
        bit = 0
        for s in shifts:
            bit ^= (x >> ((i + s) % w)) & 1
        if bit:
            y |= 1 << i
    return y


def factorized_apply(rule: int, x: int, w: int, steps: int) -> int:
    y = x
    k = 0
    t = steps
    while t:
        if t & 1:
            y = apply_factor(rule, y, w, k)
        t >>= 1
        k += 1
    return y


def direct_apply(rule: int, x: int, w: int, steps: int) -> int:
    y = x
    for _ in range(steps):
        y = ring_step(rule, y, w)
    return y


def frobenius_equality_audit() -> dict[str, Any]:
    rules = additive_rules()
    checks = 0
    mismatches = []
    widths = (1, 2, 3, 4, 5, 6)
    steps_list = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 15, 16)
    for rule in rules:
        for w in widths:
            for t in steps_list:
                for x in range(1 << w):
                    checks += 1
                    if factorized_apply(rule, x, w, t) != direct_apply(rule, x, w, t):
                        mismatches.append({"rule": rule, "w": w, "t": t, "x": x})
                        break
    return {
        "additive_rules": rules,
        "rules_count": len(rules),
        "widths": list(widths),
        "steps": list(steps_list),
        "all_input_checks": checks,
        "mismatches": mismatches[:5],
        "mismatch_count": len(mismatches),
        "frobenius_identity": (
            "Over GF(2), S commutes with itself and (A+B)^{2^k}=A^{2^k}+B^{2^k}; "
            "for y_i = a x_{i-1} + b x_i + d x_{i+1}, "
            "F^{2^k} has taps at -2^k,0,+2^k mod w with parity collisions."
        ),
        "verified_exact_for_bounded_grid": len(mismatches) == 0,
    }


def _active_taps_count(rule: int, w: int, k: int) -> int:
    return len(factor_shifts(rule, w, k))


def program_accounting(rule: int, w: int, t: int) -> dict[str, Any]:
    """Exact XOR gate counts for one t-step map (full vector output)."""
    bits = [k for k in range(t.bit_length()) if (t >> k) & 1]
    factor_taps = [_active_taps_count(rule, w, k) for k in bits]
    # Gates to compute each output cell as XOR of taps cells: taps-1 two-input
    # XOR gates; taps=0 means zero map and 0 gates; taps=1 copy/no gate.
    factor_gates = sum(w * max(0, taps - 1) for taps in factor_taps)
    step_taps = _active_taps_count(rule, w, 0) if t else 0
    # Direct unrolled circuit: t copies of the one-step layer.  For step=0
    # factor above equals original rule taps only when 2^0=1; for even widths
    # repeated step layer may also simplify but unrolled normally does not
    # expand powers.
    unrolled_gates = t * w * max(0, _active_taps_count(rule, w, 0) - 1)
    flat_table_bits = w * (1 << w)  # one output bit per (input, output cell)
    program_bits_estimate = (
        8  # rule id
        + t.bit_length()  # repeat/time count (binary)
        + max(1, (w - 1).bit_length()) * max(1, len(bits))  # shift fields
        + factor_gates  # XOR gates, wire references not charged here
    )
    return {
        "rule": rule,
        "w": w,
        "t": t,
        "set_bit_positions": bits,
        "factor_taps": factor_taps,
        "factor_xor_gates": factor_gates,
        "unrolled_xor_gates": unrolled_gates,
        "unrolled_over_factor": (
            None if factor_gates == 0 else unrolled_gates / factor_gates
        ),
        "flat_table_bits": flat_table_bits,
        "program_bits_estimate_excluding_wires": program_bits_estimate,
        "flat_over_program": flat_table_bits / program_bits_estimate,
        "note": (
            "Program estimate charges rule id, time count, shift fields and "
            "XOR gates only; explicit wire indices/fanout and interpreter "
            "rules are not included, so ratios are optimistic for the DAG."
        ),
    }


def accounting_audit() -> dict[str, Any]:
    rows = []
    for rule, w, t in [
        (90, 4, 3),
        (90, 8, 2),
        (90, 8, 8),
        (90, 8, 16),
        (90, 16, 2),
        (90, 16, 16),
        (90, 16, 255),
        (102, 8, 8),
        (150, 8, 8),
        (170, 8, 8),
    ]:
        rows.append(program_accounting(rule, w, t))
    # Query costs for Rule 90 one output cell from raw input: row support.
    query_rows = []
    for w, t in [(5, 1), (5, 2), (5, 3), (7, 3), (7, 7), (8, 8), (9, 4), (9, 8)]:
        row_masks = []
        for j in range(w):
            # target output cell j; start row e_j and propagate through factors
            row = 1 << j
            for k in range(t.bit_length()):
                if (t >> k) & 1:
                    new_row = 0
                    for s in factor_shifts(90, w, k):
                        # rotate row left by s modulo w
                        rot = 0
                        for i in range(w):
                            if (row >> i) & 1:
                                rot |= 1 << ((i + s) % w)
                        new_row ^= rot
                    row = new_row
            row_masks.append(row)
        weights = [m.bit_count() for m in row_masks]
        query_rows.append(
            {
                "w": w,
                "t": t,
                "row_weights": weights,
                "max_row_weight": max(weights),
                "min_row_weight": min(weights),
                "single_cell_decision_tree_queries_max": max(weights),
                "full_vector_factor_gates": program_accounting(90, w, t)[
                    "factor_xor_gates"
                ],
            }
        )
    return {
        "accounting_rows": rows,
        "rule90_query_rows": query_rows,
        "observations": [
            "Rule 90^2^k is a single 2-tap factor: O(w) XOR gates vs unrolled "
            "w*2^k (exponential in log t ratio for powers of two).",
            "Rule 90^t with t=2^k-1 has k=log2(t+1) factors: O(w log t) vs "
            "unrolled O(w t); compression in t is logarithmic, not exponential "
            "for arbitrary t.",
            "Against a flat truth table w*2^w bits the factorized DAG is "
            "exponentially smaller once w is large and t moderate, but a flat "
            "table answers a query in O(1); this is circuit-vs-truth-table "
            "succinctness, not an improvement over direct O(w t) simulation "
            "for small t.",
        ],
    }


def linear_grammar_audit() -> dict[str, Any]:
    return {
        "frobenius_equality": frobenius_equality_audit(),
        "accounting": accounting_audit(),
        "scope_caveats": [
            "Only the 8 additive rules (linear over GF(2)) satisfy exact "
            "Frobenius factorization; nonlinear Rule 110 has no such identity.",
            "The factorization compresses the t-step map for arbitrary initial "
            "state; it is not a compression of arbitrary spacetime diagrams "
            "((w,t) program bits still depend on w and popcount(t)).",
            "Gate count excludes wire references, fanout/rewiring program "
            "bits, input boundary handling, and interpreter/runtime overhead.",
            "On rings with even width or symmetric taps, shifts can coincide "
            "and cancel; the parity-coefficient code handles this.",
        ],
    }
