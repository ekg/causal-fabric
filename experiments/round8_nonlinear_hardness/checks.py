"""Exact finite verification batteries for Round-8 lane B3.

All checks are exact integer/boolean computations with explicit finite caps.
Self-checks validate the implemented constructions on small instances; the
general statements and hypotheses live in ``notes.md`` and ``theorems.py``.
"""

from __future__ import annotations

from typing import Dict, List, Sequence, Tuple

from experiments.round7b_hardness import ca_core as ca
from experiments.round7b_hardness import circuits as cc
from experiments.round7b_hardness import compressed_word as cw
from experiments.round7b_hardness import slp as slp_mod

from . import block_ca as bc
from . import reductions as rd


def _check(cond: bool, stats: Dict[str, int]) -> bool:
    stats["checks"] += 1
    if not cond:
        stats["failures"] += 1
    return bool(cond)


def _all_rows(q: int, n: int) -> List[Tuple[int, ...]]:
    if n == 0:
        return []
    rows: List[Tuple[int, ...]] = [()]
    for _ in range(n):
        rows = [row + (symbol,) for row in rows for symbol in range(q)]
    return rows


# ---------------------------------------------------------------------------
# Rule counts, table sizes and nonlinearity
# ---------------------------------------------------------------------------


def check_model_separation_battery() -> Dict[str, object]:
    stats = {"checks": 0, "failures": 0}
    rows = rd.size_transfer_rows()
    for row in rows:
        q = int(row["q"])
        b = int(row["block_width"])
        qblock = int(row["block_alphabet"])
        _check(b == bc.required_block_width(q), stats)
        _check(qblock == 1 << b, stats)
        _check(row["qary_table_entries"] == q ** 3, stats)
        _check(row["block_table_entries"] == qblock ** 3, stats)
        _check(row["block_bits_le_8_b_q3"] is True, stats)
        _check(row["qary_bits_le_block_bits"] is True, stats)
        _check(row["encoding_identity_valid"] is True, stats)
        if q <= 8:
            _check(
                row["qary_rule_count"] == q ** (q ** 3),
                stats,
            )
            _check(
                row["block_rule_count"] == qblock ** (qblock ** 3),
                stats,
            )
            _check(
                row["block_rules_exceed_eca_256"]
                == (qblock ** (qblock ** 3) > 256),
                stats,
            )

    count_rows = rd.block_rule_count_rows()
    rule_count_by_width = {int(r["block_width"]): int(r["rule_count"]) for r in count_rows}
    _check(rd.binary_radius_one_rule_count() == 256, stats)
    _check(rule_count_by_width[1] == 256, stats)
    _check(rule_count_by_width[2] == 2 ** 128, stats)
    _check(rule_count_by_width[3] == 2 ** 1536, stats)
    _check(rule_count_by_width[2] > 256, stats)
    _check(rule_count_by_width[3] > 256, stats)
    _check(bc.qary_rule_count(3) == 3 ** 27, stats)
    _check(bc.qary_rule_count(4) == 4 ** 64 == 2 ** 128, stats)
    _check(bc.qary_rule_count(4) == bc.block_rule_count(2), stats)
    _check(bc.direct_block_simulation_rule_bound(3) == 3 ** 12, stats)
    _check(bc.direct_block_simulation_rule_bound(4) == 4 ** 16, stats)
    direct_bound_rows: List[Dict[str, object]] = []
    for q in (3, 4, 5, 8):
        total = bc.qary_rule_count(q)
        bound = bc.direct_block_simulation_rule_bound(q)
        direct_bound_rows.append(
            {
                "q": q,
                "total_rules": total,
                "direct_simulation_upper_bound": bound,
                "signatures": 4 * q,
                "exponent_gap_q3_minus_4q": q ** 3 - 4 * q,
                "bound_strictly_smaller": bool(bound < total),
                "all_rules_directly_simulable": bool(bound >= total),
            }
        )
        _check(bound < total, stats)
        _check(q ** 3 - 4 * q > 0, stats)
        _check(
            direct_bound_rows[-1]["bound_strictly_smaller"] is True, stats
        )
    _check(bc.qary_rule_count(3) > 256, stats)
    _check(bc.required_block_width(2) == 1, stats)
    _check(bc.required_block_width(3) == 2, stats)
    _check(bc.required_block_width(4) == 2, stats)
    _check(bc.required_block_width(5) == 3, stats)
    _check(bc.required_block_width(8) == 3, stats)
    _check(bc.required_block_width(9) == 4, stats)

    # Exact ANF degrees for canonical elementary rules on 3 bits.
    anf_rows: List[Dict[str, object]] = []
    for rule in (0, 30, 90, 110, 150, 255):
        # Variable mask order: l bit0, c bit1, r bit2.
        tt = [0] * 8
        for l in range(2):
            for c in range(2):
                for r in range(2):
                    tt[l | (c << 1) | (r << 2)] = ca.binary_rule_output(
                        rule, l, c, r
                    )
        degree = bc.anf_degree(tt, 3)
        nonlinear = bc.qary_rule_is_nonlinear_on_codes(
            2, 1, lambda l, c, r, rule=rule: ca.binary_rule_output(rule, l, c, r)
        )
        anf_rows.append(
            {
                "rule": rule,
                "truth_table_lcr_order": [
                    ca.binary_rule_output(rule, l, c, r)
                    for l in range(2)
                    for c in range(2)
                    for r in range(2)
                ],
                "anf_degree": degree,
                "nonlinear": bool(nonlinear),
            }
        )
        _check(degree == bc.anf_degree(tt, 3), stats)
        _check(nonlinear == (degree >= 2), stats)
    by_rule = {int(r["rule"]): r for r in anf_rows}
    _check(by_rule[0]["anf_degree"] == 0, stats)
    _check(by_rule[30]["anf_degree"] == 2, stats)
    _check(by_rule[90]["anf_degree"] == 1, stats)
    _check(by_rule[110]["anf_degree"] == 3, stats)
    _check(by_rule[150]["anf_degree"] == 1, stats)
    _check(by_rule[255]["anf_degree"] == 0, stats)
    _check(by_rule[30]["nonlinear"] is True, stats)
    _check(by_rule[110]["nonlinear"] is True, stats)
    _check(by_rule[90]["nonlinear"] is False, stats)

    return {
        "checks": stats["checks"],
        "failures": stats["failures"],
        "size_transfer_rows": rows,
        "direct_bound_rows": direct_bound_rows,
        "block_rule_count_rows": count_rows,
        "binary_rule_count": 256,
        "anf_rows": anf_rows,
    }


# ---------------------------------------------------------------------------
# Block-CA / q-ary exact encoding
# ---------------------------------------------------------------------------


def _rule_add(q: int):
    return lambda l, c, r: (l + 2 * c + 3 * r) % q


def _rule_mul(q: int):
    return lambda l, c, r: (l * c + r * r + c + 1) % q


def _rule_bitwise_binary(binary_rule: int, b: int):
    def fn(l: int, c: int, r: int) -> int:
        out = 0
        for j in range(b):
            lj = (l >> j) & 1
            cj = (c >> j) & 1
            rj = (r >> j) & 1
            out |= ca.binary_rule_output(binary_rule, lj, cj, rj) << j
        return out

    return fn


def check_block_encoding_battery() -> Dict[str, object]:
    stats = {"checks": 0, "failures": 0}
    rows: List[Dict[str, object]] = []

    # (a) q=2, b=1: all 256 elementary rules are exact block rules.
    for rule in range(256):
        fn = lambda l, c, r, rule=rule: ca.binary_rule_output(rule, l, c, r)
        btable = bc.qary_to_block_table(2, 1, fn)
        for l in range(2):
            for c in range(2):
                for r in range(2):
                    _check(
                        btable[(l * 2 + c) * 2 + r]
                        == ca.binary_rule_output(rule, l, c, r),
                        stats,
                    )
    rows.append(
        {
            "case": "q2_all_rules_table_conversion",
            "rules": 256,
            "triples_per_rule": 8,
        }
    )

    # (b) trajectory equality for all 256 rules on q=2 rings N=1..3, steps 0..2.
    trajectory_counts: List[Dict[str, object]] = []
    for q, rules, widths, steps_range in (
        (
            2,
            [
                (
                    f"rule_{rule}",
                    lambda l, c, r, rule=rule: ca.binary_rule_output(rule, l, c, r),
                )
                for rule in range(256)
            ],
            (1, 2, 3),
            range(0, 3),
        ),
        (
            3,
            [("add", _rule_add(3)), ("mul", _rule_mul(3))],
            (1, 2, 3),
            range(0, 4),
        ),
        (
            4,
            [
                ("add", _rule_add(4)),
                ("mul", _rule_mul(4)),
                ("bitwise_rule30", _rule_bitwise_binary(30, 2)),
            ],
            (1, 2, 3),
            range(0, 4),
        ),
        (
            5,
            [("add", _rule_add(5)), ("mul", _rule_mul(5))],
            (1, 2),
            range(0, 4),
        ),
        (
            8,
            [
                ("add", _rule_add(8)),
                ("mul", _rule_mul(8)),
                ("bitwise_rule30", _rule_bitwise_binary(30, 3)),
            ],
            (1, 2),
            range(0, 4),
        ),
    ):
        b = bc.required_block_width(q)
        before = stats["checks"]
        ring_rows = 0
        for name, rule in rules:
            block_rule = bc.qary_to_block_rule_fn(q, b, rule)
            for n in widths:
                for row in _all_rows(q, n):
                    ring_rows += 1
                    for steps in steps_range:
                        qary_out = ca.simulate_qary_ring(row, q, rule, steps)
                        block_out = bc.simulate_block_ring(
                            row, b, block_rule, steps
                        )
                        _check(qary_out == block_out, stats)
        trajectory_counts.append(
            {
                "q": q,
                "block_width": b,
                "rules": len(rules),
                "widths": list(widths),
                "steps": list(steps_range),
                "checks": stats["checks"] - before,
                "rows_visited": ring_rows,
            }
        )
    rows.append(
        {
            "case": "trajectory_equality",
            "by_q": trajectory_counts,
        }
    )

    # (c) selected q=3,4,5,8 rule-table conversions on all block triples.
    for q in (3, 4, 5, 8):
        b = bc.required_block_width(q)
        qblock = 1 << b
        rules = [_rule_add(q), _rule_mul(q)]
        if q in (4, 8):
            rules.append(_rule_bitwise_binary(30, b))
        before = stats["checks"]
        for rule in rules:
            btable = bc.qary_to_block_table(q, b, rule)
            fn = bc.qary_to_block_rule_fn(q, b, rule)
            for l in range(qblock):
                for c in range(qblock):
                    for r in range(qblock):
                        _check(
                            btable[(l * qblock + c) * qblock + r]
                            == fn(l, c, r),
                            stats,
                        )
        rows.append(
            {
                "case": "selected_table_conversion",
                "q": q,
                "block_width": b,
                "rules": len(rules),
                "triples_per_rule": qblock ** 3,
                "checks": stats["checks"] - before,
            }
        )

    # (d) flattening / regrouping inverse and reverse exact conversion q=2^b.
    flat_counts: List[Dict[str, object]] = []
    for q, rule in (
        (4, _rule_mul(4)),
        (8, _rule_bitwise_binary(30, 3)),
    ):
        b = bc.required_block_width(q)
        before = stats["checks"]
        for n in (1, 2, 3):
            for row in _all_rows(q, n):
                bits = bc.encode_blocks_to_bits(row, b)
                _check(len(bits) == n * b, stats)
                _check(bc.decode_bits_to_blocks(bits, b) == row, stats)
        # q == 2^b reverse exactness: block table == q-ary table.
        btable = bc.qary_to_block_table(q, b, rule)
        qtable = bc.block_to_qary_table(b, btable)
        _check(qtable == btable, stats)
        rev = bc.block_to_qary_rule_fn(q, b, bc.block_table_rule_fn(q, btable))
        for row in _all_rows(q, 2):
            _check(
                ca.simulate_qary_ring(row, q, rule, 2)
                == bc.simulate_block_ring(row, b, btable, 2),
                stats,
            )
            _check(
                ca.simulate_qary_ring(row, q, rev, 2)
                == ca.simulate_qary_ring(row, q, rule, 2),
                stats,
            )
        flat_counts.append(
            {
                "q": q,
                "block_width": b,
                "checks": stats["checks"] - before,
            }
        )
    rows.append({"case": "flat_and_reverse", "by_q": flat_counts})

    return {
        "checks": stats["checks"],
        "failures": stats["failures"],
        "rows": rows,
    }


# ---------------------------------------------------------------------------
# No-go theorem: no direct symbolwise one-step binary-radius-one simulation
# ---------------------------------------------------------------------------


def check_no_go_battery() -> Dict[str, object]:
    stats = {"checks": 0, "failures": 0}
    rows: List[Dict[str, object]] = []

    # Positive boundary q=2, L=1: identity code, every g equals q-ary rule g.
    before = stats["checks"]
    for g in range(256):
        phi = (0, 1)
        for l in range(2):
            for c in range(2):
                for r in range(2):
                    out = bc.center_block_after_binary_step(
                        (l, c, r), phi, 1, g
                    )
                    _check(out == ca.binary_rule_output(g, l, c, r), stats)
    rows.append(
        {
            "case": "q2_positive_boundary",
            "checks": stats["checks"] - before,
            "rules": 256,
        }
    )

    # Exhaustive q=3 and q=4 in L=2 bits: all 24 injective encodings x 256 g.
    for q, width in ((3, 2), (4, 2)):
        encodings = bc.all_injective_code_maps(q, width)
        before = stats["checks"]
        pairs = 0
        failure_witnesses = 0
        invariance_checks = 0
        for g in range(256):
            for phi in encodings:
                pairs += 1
                witness = bc.no_go_witness_for_encoding(q, width, g, phi)
                _check(witness["binary_outputs_equal"], stats)
                _check(witness["expected_blocks_differ"], stats)
                _check(witness["commutation_fails"], stats)
                if witness["commutation_fails"]:
                    failure_witnesses += 1
                l1, l2 = witness["left_pair"]
                # Last-bit collision => identical block output for all c,r.
                for c in range(q):
                    for r in range(q):
                        o1 = bc.center_block_after_binary_step(
                            (l1, c, r), phi, width, g
                        )
                        o2 = bc.center_block_after_binary_step(
                            (l2, c, r), phi, width, g
                        )
                        invariance_checks += 1
                        _check(o1 == o2, stats)
                # First-bit collision => right-neighbour invariance.
                r1, r2 = bc.find_first_bit_collision(phi, width)
                for l in range(q):
                    for c in range(q):
                        o1 = bc.center_block_after_binary_step(
                            (l, c, r1), phi, width, g
                        )
                        o2 = bc.center_block_after_binary_step(
                            (l, c, r2), phi, width, g
                        )
                        invariance_checks += 1
                        _check(o1 == o2, stats)
        rows.append(
            {
                "case": "exhaustive_no_go",
                "q": q,
                "code_width": width,
                "injective_encodings": len(encodings),
                "binary_rules": 256,
                "pairs_checked": pairs,
                "failure_witnesses": failure_witnesses,
                "left_right_invariance_checks": invariance_checks,
                "checks": stats["checks"] - before,
            }
        )

    # L=3 samples for q=5 and q=8 (not all encodings; explicit ones).
    for q, width, encodings in (
        (5, 3, [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0), (0, 2, 4, 1, 3)]),
        (8, 3, [(0, 1, 2, 3, 4, 5, 6, 7), (7, 6, 5, 4, 3, 2, 1, 0)]),
    ):
        before = stats["checks"]
        pairs = 0
        failure_witnesses = 0
        for g in range(256):
            for phi in encodings:
                pairs += 1
                witness = bc.no_go_witness_for_encoding(q, width, g, phi)
                _check(witness["binary_outputs_equal"], stats)
                _check(witness["expected_blocks_differ"], stats)
                _check(witness["commutation_fails"], stats)
                if witness["commutation_fails"]:
                    failure_witnesses += 1
        rows.append(
            {
                "case": "width3_sample_no_go",
                "q": q,
                "code_width": width,
                "encodings": len(encodings),
                "binary_rules": 256,
                "pairs_checked": pairs,
                "failure_witnesses": failure_witnesses,
                "checks": stats["checks"] - before,
            }
        )

    # Canonical identity-code witnesses are nonlinear for q=3 and q=4.
    nonlinear_witness_rows: List[Dict[str, object]] = []
    for q in (3, 4):
        b = bc.required_block_width(q)
        phi = tuple(range(q))
        witness = bc.no_go_witness_for_encoding(q, b, 30, phi)
        rule_fn = witness["witness_rule"]
        degree = bc.qary_rule_max_anf_degree(q, b, rule_fn)
        nonlinear = bc.qary_rule_is_nonlinear_on_codes(q, b, rule_fn)
        _check(witness["commutation_fails"], stats)
        _check(degree >= 2, stats)
        _check(nonlinear is True, stats)
        nonlinear_witness_rows.append(
            {
                "q": q,
                "block_width": b,
                "binary_rule": 30,
                "left_pair": witness["left_pair"],
                "max_anf_degree": degree,
                "nonlinear": bool(nonlinear),
            }
        )

    # One fixed nonlinear q-ary rule (l*c+r mod q) cannot be directly simulated
    # blockwise by ANY of the 256 binary radius-one rules under identity coding.
    fixed_witness_rows: List[Dict[str, object]] = []
    for q in (3, 4):
        b = bc.required_block_width(q)
        phi = tuple(range(q))
        rule_fn = lambda l, c, r, q=q: (l * c + r) % q
        degree = bc.qary_rule_max_anf_degree(q, b, rule_fn)
        nonlinear = bc.qary_rule_is_nonlinear_on_codes(q, b, rule_fn)
        _check(degree >= 2, stats)
        _check(nonlinear is True, stats)
        fail_count = 0
        for g in range(256):
            out0 = bc.center_block_after_binary_step((0, 1, 0), phi, b, g)
            out1 = bc.center_block_after_binary_step((1, 1, 0), phi, b, g)
            expected0 = phi[rule_fn(0, 1, 0)]
            expected1 = phi[rule_fn(1, 1, 0)]
            _check(out0 == out1, stats)
            failed = bool(out0 != expected0 or out1 != expected1)
            _check(failed, stats)
            if failed:
                fail_count += 1
        fixed_witness_rows.append(
            {
                "q": q,
                "block_width": b,
                "rule": "(l*c+r) mod q",
                "left_pair": [0, 1],
                "center": 1,
                "right": 0,
                "expected_blocks": [0, 1],
                "max_anf_degree": degree,
                "nonlinear": bool(nonlinear),
                "binary_rules_failed": fail_count,
            }
        )

    return {
        "checks": stats["checks"],
        "failures": stats["failures"],
        "rows": rows,
        "nonlinear_witness_rows": nonlinear_witness_rows,
        "fixed_witness_rows": fixed_witness_rows,
    }


# ---------------------------------------------------------------------------
# Explicit reductions: CVP, Wang tiling, compressed word, block-SLP
# ---------------------------------------------------------------------------


def check_reduction_battery() -> Dict[str, object]:
    stats = {"checks": 0, "failures": 0}
    circuit_rows: List[Dict[str, object]] = []
    total_instances = 0
    for name, circuit in rd.small_circuits():
        compiled = cc.circuit_to_tm(circuit)
        b = bc.required_block_width(compiled.q_ca)
        qblock = 1 << b
        nonlinearity_degree = None
        nonlinear = None
        if b <= 5:
            # Compile the local rule and test nonlinearity once per circuit.
            tm = compiled.tm
            rule_fn = lambda l, c, r, tm=tm: ca.tm_ca_step_symbol(tm, l, c, r)
            nonlinearity_degree = bc.qary_rule_max_anf_degree(
                compiled.q_ca, b, rule_fn
            )
            nonlinear = bool(nonlinearity_degree >= 2)
        matches = 0
        input_count = 1 << circuit.n_inputs
        for mask in range(input_count):
            inputs = tuple((mask >> i) & 1 for i in range(circuit.n_inputs))
            res = rd.cvp_to_block_ca(circuit, inputs, compiled=compiled)
            _check(res["all_match"], stats)
            _check(res["qary_rows_equal_block_rows"], stats)
            _check(res["output_bit"] == res["expected_bit"], stats)
            if res["block_table_materialized"]:
                _check(res["materialized_table_matches_rule"], stats)
            if res["all_match"]:
                matches += 1
            total_instances += 1
        circuit_rows.append(
            {
                "name": name,
                "n_inputs": circuit.n_inputs,
                "n_gates": circuit.n_gates,
                "tm_states": compiled.tm.n_states,
                "q_ca": compiled.q_ca,
                "block_width": b,
                "block_alphabet": qblock,
                "block_rule_table_entries": qblock ** 3,
                "block_rule_table_bits": bc.block_table_bits(b),
                "tm_steps": compiled.steps_to_halt,
                "inputs_checked": input_count,
                "all_match_count": matches,
                "local_rule_max_anf_degree": nonlinearity_degree,
                "local_rule_nonlinear": nonlinear,
            }
        )

    # Block Wang tilings through the block-CA trajectory.
    wang_rows: List[Dict[str, object]] = []
    nand = cc.circuit_from_spec(2, [("NAND", 0, 1)])
    nand_compiled = cc.circuit_to_tm(nand)
    for inputs in ((0, 0), (0, 1), (1, 0), (1, 1)):
        res = rd.block_wang_tiling_for_cvp(
            nand, inputs, compiled=nand_compiled
        )
        _check(res["all_match"], stats)
        _check(res["valid"], stats)
        _check(res["bottom_matches_initial_row"], stats)
        _check(res["top_matches_final_row"], stats)
        _check(res["output_bit"] == res["expected"], stats)
        wang_rows.append(
            {
                "inputs": list(inputs),
                "grid_height": res["grid_height"],
                "grid_width": res["grid_width"],
                "valid": res["valid"],
                "output_bit": res["output_bit"],
                "expected": res["expected"],
            }
        )

    # Local-rule nonlinearity for the DFA sweep rules (fixed small alphabets).
    dfa_rule_rows: List[Dict[str, object]] = []
    for name, dfa in rd.small_dfas():
        tm = cw.sweep_tm_for_dfa(dfa)
        q = ca.tm_ca_alphabet_size(tm)
        b = bc.required_block_width(q)
        rule_fn = lambda l, c, r, tm=tm: ca.tm_ca_step_symbol(tm, l, c, r)
        degree = bc.qary_rule_max_anf_degree(q, b, rule_fn)
        nonlinear = bc.qary_rule_is_nonlinear_on_codes(q, b, rule_fn)
        _check(degree >= 2, stats)
        _check(nonlinear is True, stats)
        dfa_rule_rows.append(
            {
                "dfa": name,
                "q_ca": q,
                "block_width": b,
                "max_anf_degree": degree,
                "nonlinear": bool(nonlinear),
            }
        )

    # Compressed-word sweep reductions carried to block CA and binary SLP.
    word_rows: List[Dict[str, object]] = []
    words = [
        [0, 1, 1],
        [1, 0],
        [1, 1, 0, 1],
        [0, 0, 0, 0],
        [1, 1, 1],
        [0, 1, 0, 1, 1],
    ]
    compressed_instances = 0
    for name, dfa in rd.small_dfas():
        for word in words:
            builder = slp_mod.SLPBuilder()
            builder.set_word(word)
            res = rd.compressed_word_to_block_ca(dfa, builder)
            _check(res["all_match"], stats)
            _check(res["qary_rows_equal_block_rows"], stats)
            _check(res["encoded_bit_slp_matches"], stats)
            _check(res["final_state"] == res["expected_state"], stats)
            _check(
                res["target_binary_slp_length"]
                == res["block_width"] * res["target_length"],
                stats,
            )
            if res["block_table_materialized"]:
                _check(res["materialized_table_matches_rule"], stats)
            word_rows.append(
                {
                    "dfa": name,
                    "kind": "explicit_word",
                    "word": word,
                    "source_nodes": res["source_nodes"],
                    "target_nodes": res["target_nodes"],
                    "target_binary_slp_nodes": res["target_binary_slp_nodes"],
                    "q_ca": res["q_ca"],
                    "block_width": res["block_width"],
                    "T": res["T"],
                    "state": res["final_state"],
                    "matches": res["all_match"],
                }
            )
            compressed_instances += 1

    compressed_grammars = [
        ("periodic_01_x4", slp_mod.slp_periodic([0, 1], 4)),
        ("double_1_x8", slp_mod.slp_periodic([1], 8)),
        ("mixed_chain", slp_mod.slp_periodic([0, 1, 1, 0], 2)),
    ]
    for name, dfa in rd.small_dfas():
        for kind, builder in compressed_grammars:
            res = rd.compressed_word_to_block_ca(dfa, builder)
            _check(res["all_match"], stats)
            _check(res["qary_rows_equal_block_rows"], stats)
            _check(res["encoded_bit_slp_matches"], stats)
            _check(res["final_state"] == res["expected_state"], stats)
            _check(
                res["target_binary_slp_length"]
                == res["block_width"] * res["target_length"],
                stats,
            )
            word_rows.append(
                {
                    "dfa": name,
                    "kind": "compressed_grammar",
                    "grammar": kind,
                    "source_nodes": res["source_nodes"],
                    "source_length": res["source_length"],
                    "target_nodes": res["target_nodes"],
                    "target_binary_slp_nodes": res["target_binary_slp_nodes"],
                    "q_ca": res["q_ca"],
                    "block_width": res["block_width"],
                    "T": res["T"],
                    "state": res["final_state"],
                    "matches": res["all_match"],
                }
            )
            compressed_instances += 1

    return {
        "checks": stats["checks"],
        "failures": stats["failures"],
        "circuits": circuit_rows,
        "circuit_instances_checked": total_instances,
        "dfa_rule_nonlinearity": dfa_rule_rows,
        "wang_instances": wang_rows,
        "compressed_word_instances_checked": compressed_instances,
        "compressed_word_rows": word_rows,
    }


# ---------------------------------------------------------------------------
# Seed+padding block SLP (exponential width, polynomial node count)
# ---------------------------------------------------------------------------


def check_block_seed_padding_battery() -> Dict[str, object]:
    stats = {"checks": 0, "failures": 0}
    q = 14  # from the not1 compiled circuit
    b = bc.required_block_width(q)
    qblock = 1 << b
    width = 1 << 30
    seed = [1, 2, 3]
    pad = 0
    block_slp = slp_mod.slp_seed_padding(seed, pad, width)
    _check(slp_mod.slp_length(block_slp) == width, stats)
    _check(block_slp.node_count <= 100, stats)
    _check(all(0 <= s < qblock for s in seed), stats)

    bit_slp = rd.recode_block_slp_to_bits(block_slp, b)
    _check(slp_mod.slp_length(bit_slp) == width * b, stats)
    _check(bit_slp.node_count <= 300, stats)

    def expected_block(pos: int) -> int:
        return seed[pos] if pos < len(seed) else pad

    positions = [0, 1, 2, 3, 4, 5, width // 2, width - 2, width - 1]
    point_rows: List[Dict[str, object]] = []
    for pos in positions:
        expected = expected_block(pos)
        symbol, visited = slp_mod.slp_point_query(block_slp, pos)
        _check(symbol == expected, stats)
        max_bit_visits = 0
        for j in range(b):
            bit, bit_visited = slp_mod.slp_point_query(bit_slp, pos * b + j)
            max_bit_visits = max(max_bit_visits, bit_visited)
            _check(bit == ((expected >> j) & 1), stats)
        point_rows.append(
            {
                "block_pos": pos,
                "block_symbol": symbol,
                "block_query_visits": visited,
                "max_bit_query_visits": max_bit_visits,
            }
        )
    return {
        "checks": stats["checks"],
        "failures": stats["failures"],
        "q": q,
        "block_width": b,
        "width_blocks": width,
        "width_bits": width * b,
        "seed": seed,
        "pad": pad,
        "block_slp_nodes": block_slp.node_count,
        "binary_slp_nodes": bit_slp.node_count,
        "point_rows": point_rows,
    }


# ---------------------------------------------------------------------------
# Rule-30 bounded structural facts (no hardness claim)
# ---------------------------------------------------------------------------


def check_rule30_facts() -> Dict[str, object]:
    stats = {"checks": 0, "failures": 0}
    # Truth-table identity f(l,c,r) = l XOR (c OR r).
    for l in range(2):
        for c in range(2):
            for r in range(2):
                _check(
                    ca.binary_rule_output(30, l, c, r)
                    == (l ^ (c | r)),
                    stats,
                )
    # Left-permutive: for fixed c,r the map l -> f is a bijection.
    for c in range(2):
        for r in range(2):
            values = [
                ca.binary_rule_output(30, l, c, r) for l in range(2)
            ]
            _check(sorted(values) == [0, 1], stats)
    # Not right-permutive: c=1 makes the output independent of r.
    for l in range(2):
        for c in (1,):
            values = {
                ca.binary_rule_output(30, l, c, r) for r in range(2)
            }
            _check(len(values) == 1, stats)
    # Small finite rings N=1..6: record injective/surjective counts.
    ring_rows: List[Dict[str, object]] = []
    for n in range(1, 7):
        rows = _all_rows(2, n)
        images = [ca.simulate_binary_ring(row, 30, 1) for row in rows]
        image_set = set(images)
        ring_rows.append(
            {
                "N": n,
                "states": len(rows),
                "distinct_images": len(image_set),
                "injective": bool(len(image_set) == len(rows)),
                "surjective": bool(len(image_set) == len(rows)),
            }
        )
        _check(
            ring_rows[-1]["injective"] == (len(image_set) == len(rows)), stats
        )
    return {
        "checks": stats["checks"],
        "failures": stats["failures"],
        "left_permutive": True,
        "right_permutive": False,
        "note": (
            "Bounded structural facts only; no Rule-30 hardness reduction or "
            "impossibility theorem is proved or claimed."
        ),
        "finite_rings": ring_rows,
    }


# ---------------------------------------------------------------------------
# Aggregate
# ---------------------------------------------------------------------------


def collect_checks() -> Dict[str, object]:
    model = check_model_separation_battery()
    encoding = check_block_encoding_battery()
    no_go = check_no_go_battery()
    reductions = check_reduction_battery()
    seed_padding = check_block_seed_padding_battery()
    rule30 = check_rule30_facts()
    batteries = {
        "model_separation": model,
        "block_encoding": encoding,
        "no_go": no_go,
        "reductions": reductions,
        "block_seed_padding": seed_padding,
        "rule30_facts": rule30,
    }
    total_checks = sum(int(b["checks"]) for b in batteries.values())
    total_failures = sum(int(b["failures"]) for b in batteries.values())
    return {
        "total_checks": total_checks,
        "total_failures": total_failures,
        "batteries": batteries,
    }
