"""Track A red-team: arbitrary-SLP additive/affine prediction claims.

Each entry point returns exact bounded certificates for one family of claims:
baseline additive identities, dyadic fast-path scope, support-vs-query
separation, and boundary/encoding hazards.
"""

from __future__ import annotations

from typing import Any

from . import core


def additive_baseline_audit() -> dict[str, Any]:
    """Independently recompute additive rule sets, ring formula, support blow-up."""
    linear = core.additive_rules()
    affine = core.affine_rules()
    expected_linear = [0, 60, 90, 102, 150, 170, 204, 240]
    expected_affine = [0, 15, 51, 60, 85, 90, 102, 105, 150, 153, 165, 170, 195, 204, 240, 255]

    # Exhaustive ring check: all 8 linear rules, N<=6, T<=8, all input rows.
    ring_checks = 0
    ring_mismatches: list[dict[str, Any]] = []
    for rule in linear:
        for n in range(1, 7):
            for T in range(0, 9):
                coeffs = core.ring_poly(rule, n, T)
                for bits in range(1 << n):
                    row = tuple((bits >> i) & 1 for i in range(n))
                    want = core.evolve_ring(row, rule, T)
                    got = core.apply_ring_coeffs(coeffs, row)
                    ring_checks += 1
                    if want != got:
                        ring_mismatches.append(
                            {"rule": rule, "N": n, "T": T, "row": list(row), "want": list(want), "got": list(got)}
                        )
                        if len(ring_mismatches) >= 5:
                            break

    # Wide-ring support formula for the two-tap rules (= signed binary uniqueness).
    support_rows: list[dict[str, Any]] = []
    support_mismatches: list[dict[str, Any]] = []
    for rule in (60, 90, 102):
        for T in range(0, 13):
            offs = core.frobenius_offsets(rule, T)
            expected = 1 << T.bit_count()
            row = {
                "rule": rule,
                "T": T,
                "binary_bits": max(1, T.bit_length()),
                "support": len(offs),
                "expected_2_pow_popcount": expected,
                "matches": len(offs) == expected,
            }
            support_rows.append(row)
            if not row["matches"]:
                support_mismatches.append(row)
    # Rule 150 (three taps) has collisions and is not 2^popcount.
    rule150_support: list[dict[str, Any]] = []
    for L in range(1, 9):
        T = (1 << L) - 1
        support = len(core.frobenius_offsets(150, T))
        rule150_support.append(
            {
                "L": L,
                "T": T,
                "binary_bits": L,
                "support": support,
                "equals_2_pow_popcount": support == (1 << T.bit_count()),
            }
        )

    # Rule 90 worst-case T=2^L-1 support.
    blowup_rows: list[dict[str, Any]] = []
    for L in range(1, 11):
        T = (1 << L) - 1
        support = len(core.frobenius_offsets(90, T))
        blowup_rows.append(
            {
                "L": L,
                "T": T,
                "binary_bits": L,
                "support": support,
                "equals_T_plus_1": support == T + 1,
                "equals_2_pow_L": support == (1 << L),
            }
        )

    # Ring collisions at width 8, T=8.
    collisions: list[dict[str, Any]] = []
    width, T = 8, 8
    for rule in linear:
        coeffs = core.ring_poly(rule, width, T)
        collisions.append(
            {
                "rule": rule,
                "coeffs": list(coeffs),
                "is_zero_map": len(coeffs) == 0,
                "is_identity_map": coeffs == (0,),
            }
        )

    # Rule 90 minimal nilpotence exponents on power-of-two widths.
    nilpotence: list[dict[str, Any]] = []
    for n in (1, 2, 4, 8, 16):
        exp = None
        for T in range(1, 65):
            if len(core.ring_poly(90, n, T)) == 0:
                exp = T
                break
        nilpotence.append(
            {
                "N": n,
                "min_nilpotence_exponent": exp,
                "F8_zero": len(core.ring_poly(90, n, 8)) == 0,
            }
        )

    # Binary T on a small ring.
    huge_rows: list[dict[str, Any]] = []
    for rule in (90, 150):
        for T in ((1 << 20), (1 << 20) - 1, (1 << 20) + 1):
            coeffs = core.ring_poly(rule, 4, T)
            huge_rows.append(
                {
                    "rule": rule,
                    "T_binary_bits": T.bit_length(),
                    "T_numeric": str(T),
                    "width": 4,
                    "coeffs": list(coeffs),
                    "is_zero_map": len(coeffs) == 0,
                    "is_identity_map": coeffs == (0,),
                }
            )

    return {
        "linear_rules": linear,
        "affine_rules": affine,
        "linear_rules_match_expected": linear == expected_linear,
        "affine_rules_match_expected": affine == expected_affine,
        "ring_formula": {"checks": ring_checks, "mismatches": ring_mismatches},
        "wide_support_rows": support_rows,
        "wide_support_mismatches": support_mismatches,
        "rule150_support": rule150_support,
        "rule90_blowup": blowup_rows,
        "ring_collisions_N8_T8": collisions,
        "rule90_nilpotence": nilpotence,
        "huge_binary_time_ring4": huge_rows,
    }


def dyadic_scope_audit() -> dict[str, Any]:
    """Exact witnesses for the canonical-dyadic preconditions and SLP accounting."""
    # Smallest non-dyadic SLP (g=3, N=3).
    witness_small = core.SLP(
        [
            core.SLPRule("bit", bit=1),
            core.SLPRule("cat", left=0, right=0),
            core.SLPRule("cat", left=1, right=0),
        ]
    )
    # Non-dyadic shape even for N=4 = 2^2 (g=5).
    witness_pow2_len = core.SLP(
        [
            core.SLPRule("bit", bit=0),
            core.SLPRule("bit", bit=1),
            core.SLPRule("cat", left=1, right=0),
            core.SLPRule("cat", left=2, right=0),
            core.SLPRule("cat", left=3, right=1),
        ]
    )
    witness_pow2_checks = []
    expanded = witness_pow2_len.expand()
    for rule in (90, 150, 110):
        for T in range(0, 5):
            got = core.evolve_ring(expanded, rule, T)
            direct = core.evolve_ring(tuple(witness_pow2_len.access(i)[0] for i in range(4)), rule, T)
            witness_pow2_checks.append(
                {"rule": rule, "T": T, "matches": got == direct, "expanded": list(expanded)}
            )

    # Balanced builder respects the dyadic predicate for power-of-two lengths.
    dyadic_true = 0
    dyadic_false_nonpow2 = 0
    length_rows: list[dict[str, Any]] = []
    for n in range(2, 9):
        words = 1 << n
        seen_true = 0
        seen_false = 0
        for bits in range(words):
            word = tuple((bits >> i) & 1 for i in range(n))
            slp = core.SLP.balanced_from_bits(word)
            scope = slp.dyadic_scope()
            if n in (2, 4, 8):
                if scope["dyadic"]:
                    seen_true += 1
                else:
                    seen_false += 1
            else:
                if not scope["dyadic"]:
                    seen_false += 1
                else:
                    seen_true += 1
        if n in (2, 4, 8):
            dyadic_true += seen_true
        else:
            dyadic_false_nonpow2 += seen_false
        length_rows.append(
            {"length": n, "sampled": words, "dyadic_true": seen_true, "dyadic_false": seen_false}
        )

    # Program-bit accounting on doubling chains.
    bit_rows: list[dict[str, Any]] = []
    for g in range(1, 11):
        slp = core.SLP.doubling_chain(g, bit=0)
        pb = slp.program_bits()
        bit_rows.append(
            {
                "g": g,
                "length": slp.length,
                "max_length_2_pow_g_minus_1": 1 << (g - 1),
                "is_tight_length": slp.length == (1 << (g - 1)),
                "program_bits": pb["program_bits"],
                "program_bits_exceeds_g": pb["program_bits"] > g,
                "access_visits": slp.access(slp.length - 1)[1],
            }
        )
    # Free-terminal convention off-by-one and unused-symbol non-tightness.
    free_terminal_off_by_one = {
        "g_rules_without_terminals": 8,
        "max_length_condition": 1 << 8,
        "canonical_max_length": 1 << 7,
        "factor": 2,
    }
    unused = core.SLP(
        [
            core.SLPRule("bit", bit=1),
            core.SLPRule("bit", bit=0),
            core.SLPRule("cat", left=0, right=1),
            core.SLPRule("cat", left=0, right=0),
            core.SLPRule("cat", left=0, right=0),
            core.SLPRule("cat", left=0, right=0),
            core.SLPRule("cat", left=0, right=0),
            core.SLPRule("cat", left=0, right=0),
        ],
        root=2,
    )
    unused_audit = {
        "total_symbols": unused.nodes,
        "reachable_symbols": len(unused.reachable()),
        "length": unused.length,
        "bound_from_total_g": 1 << 6,
        "tight": unused.length == (1 << 6),
    }

    # Large doubling chain access without expansion.
    chain = core.SLP.doubling_chain(20, bit=1)
    chain_audit = {
        "g": 20,
        "length": chain.length,
        "first_query_visits": chain.access(0)[1],
        "last_query_visits": chain.access(chain.length - 1)[1],
        "expansion_refused": False,
    }
    try:
        chain.expand()
    except ValueError:
        chain_audit["expansion_refused"] = True

    return {
        "smallest_nondyadic": {
            "nodes": witness_small.nodes,
            "length": witness_small.length,
            "expanded": list(witness_small.expand()),
            "scope": witness_small.dyadic_scope(),
        },
        "unbalanced_power_of_two_length": {
            "nodes": witness_pow2_len.nodes,
            "length": witness_pow2_len.length,
            "expanded": list(expanded),
            "scope": witness_pow2_len.dyadic_scope(),
            "prediction_checks": witness_pow2_checks,
        },
        "balanced_builder_scope": {
            "length_rows": length_rows,
            "dyadic_true_count": dyadic_true,
            "dyadic_false_nonpow2_count": dyadic_false_nonpow2,
        },
        "program_bits_rows": bit_rows,
        "free_terminal_off_by_one": free_terminal_off_by_one,
        "unused_symbol_audit": unused_audit,
        "large_doubling_chain": chain_audit,
    }


def support_vs_query_audit() -> dict[str, Any]:
    """Periodic SLP rows have huge Frobenius support yet easy exact queries."""
    rules = (90, 150, 170, 110)
    collapse_checks = 0
    collapse_mismatches: list[dict[str, Any]] = []
    for rule in rules:
        for p in range(1, 5):
            for bits in range(1 << p):
                block = tuple((bits >> i) & 1 for i in range(p))
                for m in range(1, 5):
                    wide = core.repeat_row(block, m)
                    for T in range(0, 7):
                        want = core.evolve_ring(wide, rule, T)
                        fast = core.repeat_row(core.evolve_ring(block, rule, T), m)
                        collapse_checks += 1
                        if want != fast:
                            collapse_mismatches.append(
                                {"rule": rule, "p": p, "block": list(block), "m": m, "T": T}
                            )

    # Explicit periodic-block SLP witness with huge support and easy query.
    block = (1, 0, 1)
    doublings = 6
    slp = core.SLP.periodic_block_repeat(block, doublings)
    T = (1 << 6) - 1  # 63; wide support for Rule 90 is 64
    wide = slp.expand()
    query_rows: list[dict[str, Any]] = []
    for rule in (90, 150):
        want_all = core.evolve_ring(wide, rule, T)
        pre, per = core.ring_cycle_stats(block, rule)
        fast_all = tuple(
            core.repeat_row(core.evolve_ring(block, rule, pre + (T - pre) % per if T >= pre else T), 1 << doublings)
        )
        support = len(core.frobenius_offsets(rule, T))
        for index in (0, 1, 2, 95, 191):
            query_rows.append(
                {
                    "rule": rule,
                    "T": T,
                    "index": index,
                    "want": want_all[index],
                    "fast_periodic": core.cycle_reduce(block, rule, T, index),
                    "matches": want_all[index] == core.cycle_reduce(block, rule, T, index),
                    "wide_support": support,
                }
            )
        query_rows.append(
            {
                "rule": rule,
                "T": T,
                "all_cells_match_periodic_reduction": want_all == fast_all,
                "preperiod": pre,
                "period": per,
                "wide_support": support,
            }
        )

    # Constant row witness: all-ones doubling chain, Rule 90, T=2^6-1.
    const_slp = core.SLP.doubling_chain(7, bit=1)
    const_row = const_slp.expand()
    const_output = core.evolve_ring(const_row, 90, T)
    constant_witness = {
        "g": const_slp.nodes,
        "N": const_slp.length,
        "T": T,
        "T_binary_bits": T.bit_length(),
        "wide_support_rule90": len(core.frobenius_offsets(90, T)),
        "direct_output_all_zero": all(b == 0 for b in const_output),
        "query_zero_across_T": all(
            core.evolve_ring(core.SLP.doubling_chain(7, bit=1).expand(), 90, t)[0] == 0
            for t in (1, 2, 3, 7, 15, 31, 63)
        ),
    }

    return {
        "periodic_collapse": {
            "rules": list(rules),
            "checks": collapse_checks,
            "mismatches": collapse_mismatches[:10],
            "mismatch_count": len(collapse_mismatches),
        },
        "periodic_slp_witness": {
            "block": list(block),
            "doublings": doublings,
            "g": slp.nodes,
            "N": slp.length,
            "program_bits": slp.program_bits(),
            "T": T,
            "T_binary_bits": T.bit_length(),
            "queries": query_rows,
        },
        "constant_row_witness": constant_witness,
    }


def boundary_encoding_audit() -> dict[str, Any]:
    """Open/infinite/ring boundary separation and encoding-trap witnesses."""
    # Exact open-boundary vs naive integer-offset truncation at the Round-7 cap.
    linear = core.additive_rules()
    full_count = 0
    full_checks = 0
    first_cap = None
    for n in range(1, 9):
        for T in range(0, 7):
            for rule in linear:
                offs = tuple(core.frobenius_offsets(rule, T))
                for bits in range(1 << n):
                    row = tuple((bits >> i) & 1 for i in range(n))
                    want = core.evolve_open(row, rule, T)
                    got = []
                    for i in range(n):
                        b = 0
                        for off in offs:
                            j = i + off
                            if 0 <= j < n:
                                b ^= row[j]
                        got.append(b)
                    full_checks += 1
                    if tuple(got) != want:
                        full_count += 1
                        if first_cap is None:
                            first_cap = {
                                "rule": rule,
                                "N": n,
                                "T": T,
                                "row": list(row),
                                "want": list(want),
                                "got": got,
                            }

    # Infinite zero-background line vs fixed-zero open block (Rule 15).
    rule15_open = core.evolve_open((0,), 15, 2)
    rule15_line = core.evolve_line_zero((0,), 15, 2)
    # Three-boundary witness for Rule 90 at N=2, T=2, row (1,0).
    ring_out = core.evolve_ring((1, 0), 90, 2)
    open_out = core.evolve_open((1, 0), 90, 2)
    line_out = core.evolve_line_zero((1, 0), 90, 2)
    naive_offs = tuple(core.frobenius_offsets(90, 2))
    naive_out = []
    for i in range(2):
        b = 0
        for off in naive_offs:
            j = i + off
            if 0 <= j < 2:
                b ^= (1, 0)[j]
        naive_out.append(b)

    # Binary T encoding arithmetic and ring evaluation.
    T = 1 << 20
    binary_encoding = {
        "T_binary_bits": T.bit_length(),
        "T_numeric": str(T),
        "unary_T_length": T,
        "ratio_numeric_over_bits": T / T.bit_length(),
        "rule90_width4_coeffs": list(core.ring_poly(90, 4, T)),
        "rule150_width4_coeffs": list(core.ring_poly(150, 4, T)),
        "rule90_zero": len(core.ring_poly(90, 4, T)) == 0,
        "rule150_identity": core.ring_poly(150, 4, T) == (0,),
        "binary_exponentiation_bit_steps": T.bit_length(),
    }

    # Fixed rule vs rule as input: 0/255 constant toy.
    constant_rules = []
    for rule in (0, 255):
        always = True
        for n in range(1, 6):
            for bits in range(1 << n):
                row = tuple((bits >> i) & 1 for i in range(n))
                for t in range(1, 4):
                    out = core.evolve_ring(row, rule, t)
                    if rule == 0 and any(out):
                        always = False
                    if rule == 255 and not all(out):
                        always = False
        constant_rules.append({"rule": rule, "constant_for_T_ge_1": always})
    rule_input = {
        "rule_table_bits": 8,
        "rule_table_values": 256,
        "constant_rule_rows": constant_rules,
        "fixed_rule_lookup_note": "M6 is a finite 256-way lookup over fixed-rule problems",
    }

    return {
        "open_boundary_naive_truncation": {
            "cap_N": 8,
            "cap_T": 6,
            "checks": full_checks,
            "full_cap_mismatch_count": full_count,
            "first_counterexample": first_cap,
            "naive_formula": "sum over integer Frobenius offsets truncated to [0,N) without boundary correction",
        },
        "boundary_model_difference": {
            "rule15_N1_T2_open": list(rule15_open),
            "rule15_N1_T2_infinite_line": list(rule15_line),
            "rule15_open_ne_infinite": rule15_open != rule15_line,
        },
        "three_boundary_witness_rule90_N2_T2": {
            "row": [1, 0],
            "ring": list(ring_out),
            "open_fixed_zero": list(open_out),
            "infinite_zero_background": list(line_out),
            "naive_truncated_frobenius": naive_out,
            "ring_open_differ": ring_out != open_out,
            "open_infinite_equal": open_out == line_out,
            "ring_infinite_equal": ring_out == line_out,
        },
        "binary_time_encoding": binary_encoding,
        "rule_as_input_toy": rule_input,
    }
