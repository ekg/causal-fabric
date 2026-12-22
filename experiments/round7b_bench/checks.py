"""Bounded exact verification batteries for Round-7B lane-9 benchmark."""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Tuple

from . import core as c


def make_profiles(relation_t_cap: int = 5, fold_t_max: int = 5) -> Dict[int, Dict[str, object]]:
    return {
        rule: c.classify_rule(rule, relation_t_cap=relation_t_cap, fold_t_max=fold_t_max)
        for rule in range(256)
    }


def check_rule_classification(
    profiles: Optional[Dict[int, Dict[str, object]]] = None,
    relation_t_cap: int = 5,
    fold_t_max: int = 5,
) -> Dict[str, object]:
    if profiles is None:
        profiles = make_profiles(relation_t_cap, fold_t_max)
    affine = [r for r in range(256) if profiles[r]["is_affine"]]
    linear = [r for r in affine if profiles[r]["is_homogeneous_linear"]]
    affine_offset = [r for r in affine if profiles[r]["is_affine_with_offset"]]
    direct = [r for r in range(256) if profiles[r]["direct"] is not None]
    direct_const = [
        r for r in direct if profiles[r]["direct"]["kind"] == "constant"  # type: ignore[index]
    ]
    direct_single = [
        r for r in direct if profiles[r]["direct"]["kind"] == "single_input"  # type: ignore[index]
    ]
    fold_rules = [r for r in range(256) if profiles[r]["fold"] is not None]
    relation_rules = [r for r in range(256) if profiles[r]["finite_relation"] is not None]
    nonlinear = [r for r in range(256) if not profiles[r]["is_affine"]]
    nonlinear_relation = [r for r in relation_rules if not profiles[r]["is_affine"]]
    nonlinear_fold = [r for r in fold_rules if not profiles[r]["is_affine"]]
    nonlinear_shortcut = [
        r for r in nonlinear if profiles[r]["has_certified_shortcut"]
    ]
    nonlinear_no_shortcut = [
        r for r in nonlinear if not profiles[r]["has_certified_shortcut"]
    ]
    fold_ver = c.verify_fold_windows(fold_t_max)
    relation_window_checks = sum(
        int(profiles[r]["finite_relation"]["windows_checked"])  # type: ignore[index]
        for r in relation_rules
    )
    return {
        "total_rules": 256,
        "affine_rules": affine,
        "homogeneous_linear_rules": linear,
        "affine_offset_rules": affine_offset,
        "direct_rules": direct,
        "direct_constant_rules": direct_const,
        "direct_single_input_rules": direct_single,
        "fold_rules": fold_rules,
        "fold_rule_names": {str(r): profiles[r]["fold"] for r in fold_rules},
        "fold_verification": {
            "t_max": fold_t_max,
            "candidate_rules_at_t1": fold_ver["candidate_rules_at_t1"],
            "total_windows_checked": fold_ver["total_windows_checked"],
            "accepted_rules": [row["rule"] for row in fold_ver["rules"]],
            "failures": fold_ver["failures"],
        },
        "finite_relation_rules": relation_rules,
        "finite_relation_nonlinear_rules": nonlinear_relation,
        "finite_relation_window_checks": relation_window_checks,
        "finite_relation_search_cap_t": relation_t_cap,
        "nonlinear_rules_count": len(nonlinear),
        "nonlinear_with_certified_shortcut_count": len(nonlinear_shortcut),
        "nonlinear_with_certified_shortcut": nonlinear_shortcut,
        "nonlinear_without_certified_shortcut_count": len(nonlinear_no_shortcut),
        "nonlinear_without_certified_shortcut": nonlinear_no_shortcut,
        "fold_search_cap_t": fold_t_max,
    }


def check_affine_battery(n: int = 5, t_max: int = 8) -> Dict[str, object]:
    states = [tuple((x >> i) & 1 for i in range(n)) for x in range(1 << n)]
    affine = [r for r in range(256) if c.affine_form(r) is not None]
    comparisons = 0
    failures = 0
    frobenius_checks = 0
    for mask in range(1 << n):
        lhs, _, _ = c._frobenius_square_mask(mask, n)
        rhs, _, _ = c._cyclic_convolve_masks(mask, mask, n)
        frobenius_checks += 1
        if lhs != rhs:
            failures += 1
    for rule in affine:
        has_direct = c.direct_rule_info(rule) is not None
        for row in states:
            grammar = c.SLP1Grammar()
            grammar.from_word_leftfold(row)
            rows = c.brute_rows(rule, row, t_max)
            for t in range(0, t_max + 1):
                for target in range(n):
                    expected = rows[t][target]
                    rec = c.affine_poly_query(grammar, rule, n, t, target)
                    comparisons += 1
                    if rec["output"] != expected:
                        failures += 1
                    if has_direct:
                        rec_d = c.direct_trivial_query(grammar, rule, n, t, target)
                        comparisons += 1
                        if rec_d["output"] != expected:
                            failures += 1
    return {
        "n": n,
        "t_max": t_max,
        "affine_rules": affine,
        "rows_per_rule": len(states),
        "query_comparisons": comparisons,
        "frobenius_identity_checks": frobenius_checks,
        "failures": failures,
    }


def check_cone_battery(
    n: int = 4,
    t_values: Sequence[int] = (0, 1, 2, 3, 5),
) -> Dict[str, object]:
    states = [tuple((x >> i) & 1 for i in range(n)) for x in range(1 << n)]
    comparisons = 0
    failures = 0
    for rule in range(256):
        for row in states:
            grammar = c.SLP1Grammar()
            grammar.from_word_leftfold(row)
            rows = c.brute_rows(rule, row, max(t_values))
            for t in t_values:
                for target in range(n):
                    rec = c.cone_query(grammar, rule, n, t, target)
                    comparisons += 1
                    if rec["output"] != rows[t][target]:
                        failures += 1
    return {
        "n": n,
        "t_values": list(t_values),
        "rules": 256,
        "rows_per_rule": len(states),
        "query_comparisons": comparisons,
        "failures": failures,
    }


def check_relation_battery(
    profiles: Dict[int, Dict[str, object]],
    n: int = 4,
    t_max: int = 10,
) -> Dict[str, object]:
    states = [tuple((x >> i) & 1 for i in range(n)) for x in range(1 << n)]
    relation_rules = [
        r for r in range(256) if profiles[r]["finite_relation"] is not None
    ]
    comparisons = 0
    failures = 0
    for rule in relation_rules:
        relation = profiles[rule]["finite_relation"]
        for row in states:
            grammar = c.SLP1Grammar()
            grammar.from_word_leftfold(row)
            rows = c.brute_rows(rule, row, t_max)
            for t in range(0, t_max + 1):
                for target in range(n):
                    rec = c.finite_relation_query(
                        grammar, rule, n, t, target, relation  # type: ignore[arg-type]
                    )
                    comparisons += 1
                    if rec["output"] != rows[t][target]:
                        failures += 1
    return {
        "n": n,
        "t_max": t_max,
        "relation_rules": relation_rules,
        "rows_per_rule": len(states),
        "query_comparisons": comparisons,
        "failures": failures,
    }


def check_fold_battery(
    profiles: Dict[int, Dict[str, object]],
    n: int = 4,
    t_max: int = 10,
) -> Dict[str, object]:
    states = [tuple((x >> i) & 1 for i in range(n)) for x in range(1 << n)]
    fold_rules = [r for r in range(256) if profiles[r]["fold"] is not None]
    comparisons = 0
    failures = 0
    for rule in fold_rules:
        fold_name = str(profiles[rule]["fold"])
        for row in states:
            grammar = c.SLP1Grammar()
            grammar.from_word_leftfold(row)
            rows = c.brute_rows(rule, row, t_max)
            for t in range(0, t_max + 1):
                for target in range(n):
                    rec = c.fold_query(grammar, rule, n, t, target, fold_name)
                    comparisons += 1
                    if rec["output"] != rows[t][target]:
                        failures += 1
    return {
        "n": n,
        "t_max": t_max,
        "fold_rules": fold_rules,
        "rows_per_rule": len(states),
        "query_comparisons": comparisons,
        "failures": failures,
    }


def check_rule90_battery(
    n: int = 4,
    t_max: int = 10,
) -> Dict[str, object]:
    states = [tuple((x >> i) & 1 for i in range(n)) for x in range(1 << n)]
    comparisons = 0
    failures = 0
    for row in states:
        grammar = c.SLP1Grammar()
        grammar.from_word_leftfold(row)
        rows = c.brute_rows(90, row, t_max)
        for t in range(0, t_max + 1):
            for target in range(n):
                expected = rows[t][target]
                for rec in (
                    c.rule90_lucas_query(grammar, n, t, target),
                    c.affine_poly_query(grammar, 90, n, t, target),
                    c.cone_query(grammar, 90, n, t, target),
                ):
                    comparisons += 1
                    if rec["output"] != expected:
                        failures += 1
    # Exact ring cancellation witness for N=16, T=8: A^8 = 0 on the ring.
    g16 = c.build_grammar("alt_balanced", 16)
    ring_cancel = c.affine_poly_query(g16, 90, 16, 8, 7)
    for t in (8, 15, 16):
        rec = c.affine_poly_query(g16, 90, 16, t, 7)
        if rec["support_weight"] != 0:
            failures += 1
    return {
        "n": n,
        "t_max": t_max,
        "rows_checked": len(states),
        "query_comparisons": comparisons,
        "ring_n16_t8": {
            "support_weight": ring_cancel["support_weight"],
            "output": ring_cancel["output"],
            "slp_point_queries": ring_cancel["slp_point_queries"],
            "offset_const": ring_cancel["offset_const"],
        },
        "ring_n16_weights_zero_t8_15_16": ring_cancel["support_weight"] == 0,
        "failures": failures,
    }


def check_counter_formulas() -> Dict[str, object]:
    failures = 0
    cone_rows = []
    for t in range(0, 9):
        grammar = c.build_grammar("alt_balanced", 32)
        rec = c.cone_query(grammar, 30, 32, t, 13)
        expected_evals = sum(min(32, 2 * r + 1) for r in range(t))
        expected_queries = min(32, 2 * t + 1)
        positions = sorted({(13 + off) % 32 for off in range(-t, t + 1)})
        expected_visits = sum(grammar.point_query(p)[1] for p in positions)
        ok = (
            rec["rule_evals"] == expected_evals
            and rec["slp_point_queries"] == expected_queries
            and rec["slp_node_visits"] == expected_visits
        )
        if not ok:
            failures += 1
        cone_rows.append(
            {
                "t": t,
                "rule_evals": rec["rule_evals"],
                "expected_rule_evals": expected_evals,
                "slp_point_queries": rec["slp_point_queries"],
                "expected_base_queries": expected_queries,
                "slp_node_visits": rec["slp_node_visits"],
                "expected_visits": expected_visits,
                "ok": ok,
            }
        )
    wrap_rows = []
    for t in (1, 4, 6, 8, 12):
        grammar = c.build_grammar("alt_balanced", 8)
        rec = c.cone_query(grammar, 30, 8, t, 5)
        expected_evals = sum(min(8, 2 * r + 1) for r in range(t))
        expected_queries = min(8, 2 * t + 1)
        positions = sorted({(5 + off) % 8 for off in range(-t, t + 1)})
        expected_visits = sum(grammar.point_query(p)[1] for p in positions)
        ok = (
            rec["rule_evals"] == expected_evals
            and rec["slp_point_queries"] == expected_queries
            and rec["slp_node_visits"] == expected_visits
        )
        if not ok:
            failures += 1
        wrap_rows.append(
            {
                "t": t,
                "rule_evals": rec["rule_evals"],
                "expected_rule_evals": expected_evals,
                "slp_point_queries": rec["slp_point_queries"],
                "expected_base_queries": expected_queries,
                "slp_node_visits": rec["slp_node_visits"],
                "expected_visits": expected_visits,
                "ok": ok,
            }
        )
    expanded_checks = []
    for grammar_type in ("alt_balanced", "lcg_leftfold"):
        grammar = c.build_grammar(grammar_type, 16)
        rec = c.expanded_simulation_query(grammar, 30, 16, 4, 7)
        ok = (
            rec["rule_evals"] == 64
            and rec["slp_node_visits"] == 31
            and rec["expansion_leaf_writes"] == 16
            and rec["expansion_concat_visits"] == 15
        )
        if not ok:
            failures += 1
        expanded_checks.append(
            {
                "grammar_type": grammar_type,
                "rule_evals": rec["rule_evals"],
                "slp_node_visits": rec["slp_node_visits"],
                "leaf_writes": rec["expansion_leaf_writes"],
                "concat_visits": rec["expansion_concat_visits"],
                "ok": ok,
            }
        )
    fold_checks = []
    for rule, name in (
        (128, "and_all"),
        (136, "and_right"),
        (192, "and_left"),
        (238, "or_right"),
        (252, "or_left"),
        (254, "or_all"),
    ):
        grammar = c.build_grammar("alt_balanced", 16)
        for t in (0, 1, 4):
            rec = c.fold_query(grammar, rule, 16, t, 7, name)
            window_len = 2 * t + 1 if name.endswith("_all") else t + 1
            expected_queries = min(16, window_len)
            ok = (
                rec["window_length"] == window_len
                and rec["slp_point_queries"] == expected_queries
                and rec["fold_ops"] == max(0, expected_queries - 1)
            )
            if not ok:
                failures += 1
            fold_checks.append(
                {
                    "rule": rule,
                    "fold": name,
                    "t": t,
                    "window_length": rec["window_length"],
                    "slp_point_queries": rec["slp_point_queries"],
                    "expected_queries": expected_queries,
                    "fold_ops": rec["fold_ops"],
                    "ok": ok,
                }
            )
    # Affine offset constant case checks for all affine rules.
    offset_checks = []
    for rule in [r for r in range(256) if c.affine_form(r) is not None]:
        form = c.affine_form(rule)
        assert form is not None
        a, b, cr, d = form
        eps = (a ^ b ^ cr) & 1
        grammar = c.build_grammar("alt_balanced", 16)
        for t in (0, 1, 2, 4, 5):
            rec = c.affine_poly_query(grammar, rule, 16, t, 7)
            expected_const = 0 if (t == 0 or d == 0) else (d if eps == 0 else (d if (t & 1) else 0))
            ok = (
                rec["offset_const"] == expected_const
                and rec["support_weight"] == rec["result_mask"].bit_count()
                and rec["slp_point_queries"] == rec["support_weight"]
            )
            if not ok:
                failures += 1
            offset_checks.append(
                {
                    "rule": rule,
                    "t": t,
                    "offset_const": rec["offset_const"],
                    "expected_offset_const": expected_const,
                    "support_weight": rec["support_weight"],
                    "slp_point_queries": rec["slp_point_queries"],
                    "ok": ok,
                }
            )
    rule90_checks = []
    grammar = c.build_grammar("alt_balanced", 16)
    for t in range(0, 13):
        rec = c.rule90_lucas_query(grammar, 16, t, 7)
        expected_terms = 1 << t.bit_count()
        ok = (
            rec["terms_enumerated"] == expected_terms
            and rec["odd_positions"] + rec["parity_cancelled_terms"] == expected_terms
            and rec["output"] == c.affine_poly_query(grammar, 90, 16, t, 7)["output"]
        )
        if not ok:
            failures += 1
        rule90_checks.append(
            {
                "t": t,
                "terms_enumerated": rec["terms_enumerated"],
                "expected_terms": expected_terms,
                "odd_positions": rec["odd_positions"],
                "parity_cancelled_terms": rec["parity_cancelled_terms"],
                "ok": ok,
            }
        )
    return {
        "cone_rows": cone_rows,
        "wrap_rows": wrap_rows,
        "expanded_checks": expanded_checks,
        "fold_checks": fold_checks,
        "affine_offset_checks": offset_checks,
        "rule90_checks": rule90_checks,
        "failures": failures,
    }


def ring_relation_scan(
    profiles: Dict[int, Dict[str, object]],
    n: int,
    t_max: int = 4,
) -> Dict[str, object]:
    """For each rule, search F^t = S^d F^s on all ring states (bounded t)."""
    states = [tuple((x >> i) & 1 for i in range(n)) for x in range(1 << n)]
    ring_rules: List[int] = []
    witnesses: Dict[str, Dict[str, object]] = {}
    for rule in range(256):
        rowsets = [c.brute_rows(rule, state, t_max) for state in states]
        found: Optional[Tuple[int, int, int]] = None
        for t in range(1, t_max + 1):
            for s in range(t):
                for d in range(-(t - s), t - s + 1):
                    ok = True
                    for rowset in rowsets:
                        for i in range(n):
                            if rowset[t][i] != rowset[s][(i + d) % n]:
                                ok = False
                                break
                        if not ok:
                            break
                    if ok:
                        found = (t, s, d)
                        break
                if found is not None:
                    break
            if found is not None:
                break
        if found is not None:
            ring_rules.append(rule)
            if rule in (30, 110, 18, 45, 57, 184, 90, 128):
                witnesses[str(rule)] = {"t": found[0], "s": found[1], "d": found[2]}
    infinite_rules = [r for r in range(256) if profiles[r]["finite_relation"] is not None]
    infinite_set = set(infinite_rules)
    false_pos = [r for r in ring_rules if r not in infinite_set]
    nonlinear_false = [r for r in false_pos if not profiles[r]["is_affine"]]
    return {
        "n": n,
        "ring_width": n,
        "states_checked": len(states),
        "t_cap": t_max,
        "ring_relation_rules": ring_rules,
        "ring_relation_count": len(ring_rules),
        "infinite_line_relation_rules": infinite_rules,
        "infinite_line_relation_count": len(infinite_rules),
        "false_positive_rules": false_pos,
        "false_positive_count": len(false_pos),
        "nonlinear_false_positive_count": len(nonlinear_false),
        "selected_witnesses": witnesses,
    }


def grammar_shape_reversal_scan(
    profiles: Dict[int, Dict[str, object]],
    selected_rules: Sequence[int],
    sizes: Sequence[int] = (16, 32),
    times: Sequence[int] = (0, 1, 4, 8, 16),
    targets: Optional[Dict[int, int]] = None,
) -> Dict[str, object]:
    if targets is None:
        targets = {16: 7, 32: 13}
    cone_reversals: List[Dict[str, object]] = []
    best_loses: List[Dict[str, object]] = []
    cases = 0
    for n in sizes:
        target = targets[n]
        g_alt = c.build_grammar("alt_balanced", n)
        g_left = c.build_grammar("lcg_leftfold", n)
        for rule in selected_rules:
            profile = profiles[rule]
            for t in times:
                exp_alt = c.expanded_simulation_query(g_alt, rule, n, t, target)
                exp_left = c.expanded_simulation_query(g_left, rule, n, t, target)
                cone_alt = c.cone_query(g_alt, rule, n, t, target)
                cone_left = c.cone_query(g_left, rule, n, t, target)
                cases += 1
                if (
                    cone_alt["total_ops"] < exp_alt["total_ops"]
                    and cone_left["total_ops"] > exp_left["total_ops"]
                ):
                    cone_reversals.append(
                        {
                            "rule": rule,
                            "n": n,
                            "t": t,
                            "target": target,
                            "cone_alt_ops": cone_alt["total_ops"],
                            "cone_left_ops": cone_left["total_ops"],
                            "expanded_ops": exp_alt["total_ops"],
                        }
                    )
                for name in c.applicable_algorithms(profile):
                    if name == "expanded_simulation":
                        continue
                    rec = c.run_algorithm(name, g_left, profile, n, t, target)
                    if rec["total_ops"] > exp_left["total_ops"]:
                        best_loses.append(
                            {
                                "rule": rule,
                                "n": n,
                                "t": t,
                                "algorithm": name,
                                "ops": rec["total_ops"],
                                "expanded_ops": exp_left["total_ops"],
                            }
                        )
    return {
        "cases_scanned": cases,
        "generic_cone_reversals": cone_reversals,
        "generic_cone_reversal_count": len(cone_reversals),
        "best_compressed_loses_expanded": best_loses,
        "best_compressed_loses_count": len(best_loses),
    }


def check_false_positive_witnesses(
    profiles: Dict[int, Dict[str, object]],
    ring4_scan: Optional[Dict[str, object]] = None,
    selected_rules: Optional[Sequence[int]] = None,
) -> Dict[str, object]:
    # 1. Homogeneous-linearity-only test wrongly flags affine-with-offset rules.
    naive_nonlinear: List[int] = []
    for rule in range(256):
        form = c.affine_form(rule)
        homogeneous_only = (
            form is not None and form[3] == 0
        )
        if not homogeneous_only:
            naive_nonlinear.append(rule)
    offset_false = [
        r for r in naive_nonlinear if c.affine_form(r) is not None
    ]
    # 2. Small-ring collapse witness: rule 30 and 110 become all-zero on N=3.
    ring_collapse = []
    for rule in (30, 110):
        n = 3
        states = [tuple((x >> i) & 1 for i in range(n)) for x in range(1 << n)]
        rows3 = [c.brute_rows(rule, st, 3) for st in states]
        all_zero_at_t3 = all(rows3[s][3] == (0, 0, 0) for s in range(len(states)))
        n6_states = [tuple((x >> i) & 1 for i in range(6)) for x in range(1 << 6)]
        nonzero_witness = None
        for st in n6_states:
            rows6 = c.brute_rows(rule, st, 3)
            if rows6[3] != (0, 0, 0, 0, 0, 0):
                nonzero_witness = {
                    "initial_state": list(st),
                    "t3_state": list(rows6[3]),
                }
                break
        ring_collapse.append(
            {
                "rule": rule,
                "n3_all_8_states_zero_at_t3": all_zero_at_t3,
                "n6_nonzero_at_t3_witness": nonzero_witness,
                "has_infinite_line_relation": profiles[rule]["finite_relation"] is not None,
                "has_fold": profiles[rule]["fold"] is not None,
            }
        )
    # 3. Empirical cone-on-compressed-row heuristic at a small fixture.
    g_fixture = c.build_grammar("alt_balanced", 16)
    fixture_T = 4
    fixture_target = 3
    naive_candidates = []
    fixture_ratios = {}
    for rule in range(256):
        exp = c.expanded_simulation_query(g_fixture, rule, 16, fixture_T, fixture_target)
        cone = c.cone_query(g_fixture, rule, 16, fixture_T, fixture_target)
        ratio_ok = cone["total_ops"] * 2 <= exp["total_ops"]
        if ratio_ok:
            naive_candidates.append(rule)
        if rule in (18, 30, 45, 110, 184, 4, 128, 136, 90):
            fixture_ratios[str(rule)] = {
                "cone_ops": cone["total_ops"],
                "expanded_ops": exp["total_ops"],
                "ratio_num": cone["total_ops"],
                "ratio_den": exp["total_ops"],
            }
    nonlinear_candidates = [r for r in naive_candidates if not profiles[r]["is_affine"]]
    false_positive_candidates = [
        r for r in nonlinear_candidates if not profiles[r]["has_certified_shortcut"]
    ]
    true_positive_candidates = [
        r for r in nonlinear_candidates if profiles[r]["has_certified_shortcut"]
    ]
    # 4. Degenerate uniform-row artifact.
    zero_row_witness = []
    for rule in (30, 110, 18, 45):
        g0 = c.build_grammar("all_zero_balanced", 16)
        rec = c.expanded_simulation_query(g0, rule, 16, 8, 7)
        zero_row_witness.append(
            {
                "rule": rule,
                "output_after_t8": rec["output"],
                "row_is_all_zero_output": rec["output"] == 0,
            }
        )
    zero_fixing_rules = [r for r in range(256) if c.rule_bit(r, 0, 0, 0) == 0]
    # 5. Fixture-specific best-algorithm separation (not a general proof).
    g_sep = c.build_grammar("alt_balanced", 32)
    sep_canonical = {}
    max_structural = (0, 1, None)
    min_nonshortcut = (10**9, 10**9, None)
    for rule in range(256):
        exp = c.expanded_simulation_query(g_sep, rule, 32, 8, 13)
        prof = profiles[rule]
        best_ops = None
        best_name = None
        for name in c.applicable_algorithms(prof):
            if name == "expanded_simulation":
                continue
            rec = c.run_algorithm(name, g_sep, prof, 32, 8, 13)
            if best_ops is None or rec["total_ops"] < best_ops:
                best_ops = rec["total_ops"]
                best_name = name
        assert best_ops is not None and best_name is not None
        pair = (best_ops, exp["total_ops"], best_name)
        if prof["has_certified_shortcut"]:
            if pair[0] * max_structural[1] > max_structural[0] * exp["total_ops"]:
                max_structural = pair
        else:
            if pair[0] * min_nonshortcut[1] < min_nonshortcut[0] * exp["total_ops"]:
                min_nonshortcut = pair
        if rule in (0, 4, 30, 90, 110, 128, 136):
            sep_canonical[str(rule)] = {
                "best_algorithm": best_name,
                "best_ops": best_ops,
                "expanded_ops": exp["total_ops"],
            }
    if ring4_scan is None:
        ring4_scan = ring_relation_scan(profiles, 4)
    return {
        "naive_homogeneous_linearity": {
            "rules_flagged_nonlinear": len(naive_nonlinear),
            "affine_offset_false_positives": offset_false,
            "affine_offset_false_positive_count": len(offset_false),
            "note": "a test checking only a*l xor b*c xor c*h (no constant term) misclassifies these eight affine rules as nonlinear",
        },
        "small_ring_collapse": ring_collapse,
        "small_ring_relation_false_positives": {
            "n": ring4_scan["n"],
            "ring_relation_count": ring4_scan["ring_relation_count"],
            "infinite_line_relation_count": ring4_scan["infinite_line_relation_count"],
            "false_positive_count": ring4_scan["false_positive_count"],
            "nonlinear_false_positive_count": ring4_scan["nonlinear_false_positive_count"],
            "selected_witnesses": ring4_scan["selected_witnesses"],
        },
        "empirical_cone_threshold": {
            "fixture": {"grammar": "alt_balanced", "n": 16, "t": fixture_T, "target": fixture_target, "threshold": "cone_ops*2 <= expanded_ops"},
            "candidate_count_all_rules": len(naive_candidates),
            "nonlinear_candidate_count": len(nonlinear_candidates),
            "nonlinear_false_positive_count": len(false_positive_candidates),
            "nonlinear_false_positive_sample": false_positive_candidates[:20],
            "nonlinear_true_positive_count": len(true_positive_candidates),
            "sample_ratios": fixture_ratios,
        },
        "uniform_row_witness": {
            "rules_with_zero_output_on_all_zero_row": len(zero_fixing_rules),
            "sample": zero_row_witness,
        },
        "fixture_best_algorithm_separation": {
            "fixture": {"grammar": "alt_balanced", "n": 32, "t": 8, "target": 13},
            "max_certified_shortcut_ratio": {
                "num": max_structural[0],
                "den": max_structural[1],
                "algorithm": max_structural[2],
            },
            "min_nonshortcut_ratio": {
                "num": min_nonshortcut[0],
                "den": min_nonshortcut[1],
                "algorithm": min_nonshortcut[2],
            },
            "sample": sep_canonical,
        },
    }
