"""Bounded exact verification batteries and false-positive probes for lane X3."""

from __future__ import annotations

from typing import Any, Dict, List, Sequence, Tuple

from . import additive, quotients, rule110
from .core import (
    AFFINE_OFFSET_RULES,
    AFFINE_RULES,
    ADDITIVE_RULES,
    CandidateRejected,
    ResourceLimitError,
    SLP,
    affine_accumulation,
    affine_coefficients,
    anf_gate_ops,
    ceil_log2,
    dyadic_delta,
    dyadic_periodic,
    dyadic_zero,
    fraction_record,
    grammar_metrics,
    lcg_bits,
    linear_part_rule,
    polynomial_terms,
    rule_bit,
    slp_delta,
    slp_from_word,
    slp_left_fold,
    slp_periodic,
    slp_zero,
    step_ring,
)


def _check(cond: bool, stats: Dict[str, int]) -> bool:
    stats["checks"] += 1
    if not cond:
        stats["failures"] += 1
    return cond


def _stats() -> Dict[str, int]:
    return {"checks": 0, "failures": 0}


# ---------------------------------------------------------------------------
# Track A verification batteries
# ---------------------------------------------------------------------------


def check_affine_classification() -> Dict[str, Any]:
    stats = _stats()
    affine = []
    for rule in range(256):
        is_affine = True
        for left in (0, 1):
            for center in (0, 1):
                for right in (0, 1):
                    val = rule_bit(rule, left, center, right)
                    e = rule_bit(rule, 0, 0, 0)
                    a = rule_bit(rule, 1, 0, 0) ^ e
                    b = rule_bit(rule, 0, 1, 0) ^ e
                    c = rule_bit(rule, 0, 0, 1) ^ e
                    expected = (a * left) ^ (b * center) ^ (c * right) ^ e
                    if val != expected:
                        is_affine = False
                        break
                if not is_affine:
                    break
            if not is_affine:
                break
        if is_affine:
            affine.append(rule)
        _check(is_affine == (rule in AFFINE_RULES), stats)
    stats["affine_rules_found"] = len(affine)
    stats["affine_list_matches"] = affine == list(AFFINE_RULES)
    _check(affine == list(AFFINE_RULES), stats)
    _check(len(ADDITIVE_RULES) == 8, stats)
    _check(len(AFFINE_OFFSET_RULES) == 8, stats)
    known_terms = {
        0: (),
        60: (0, 1),
        90: (-1, 1),
        102: (-1, 0),
        150: (-1, 0, 1),
        170: (-1,),
        204: (0,),
        240: (1,),
    }
    for rule, terms in known_terms.items():
        _check(polynomial_terms(rule) == terms, stats)
    # Affine accumulation formula vs direct brute difference linear/affine.
    for rule in AFFINE_RULES:
        linear_rule = linear_part_rule(rule)
        e = affine_coefficients(rule)[3]
        if not e:
            continue
        D = polynomial_terms(linear_rule)
        for T in range(8):
            got = affine_accumulation(T, D)
            # Direct scalar iteration on a ring of width 3 uniform row.
            state = 0
            acc = 0
            for _ in range(T):
                # p(S) on all-ones has scalar m; constant adds 1.
                m = len(D) & 1
                acc = (m * acc) ^ 1
            expected = acc if T > 0 else 0
            _check(got == expected, stats)
    return {
        "checks": stats["checks"],
        "failures": stats["failures"],
        "affine_rules": list(AFFINE_RULES),
        "additive_rules": list(ADDITIVE_RULES),
        "affine_offset_rules": list(AFFINE_OFFSET_RULES),
        "known_terms": {str(k): list(v) for k, v in known_terms.items()},
    }


def check_slp_shape_table() -> Dict[str, Any]:
    stats = _stats()
    rows = []
    for n, kind in [
        (1, "balanced"),
        (2, "balanced"),
        (4, "balanced"),
        (5, "balanced"),
        (7, "leftfold"),
        (8, "balanced"),
        (8, "leftfold"),
        (12, "balanced"),
        (16, "balanced"),
    ]:
        word = lcg_bits(n, 20250813 + n)
        slp = slp_from_word(word) if kind == "balanced" else slp_left_fold(word)
        metrics = grammar_metrics(slp)
        canonical = slp.is_canonical_dyadic()
        root_pow2 = n > 0 and (n & (n - 1)) == 0
        row = {
            "n": n,
            "kind": kind,
            "metrics": metrics,
            "canonical_dyadic": canonical,
            "root_length_power_of_two": root_pow2,
        }
        rows.append(row)
        _check(metrics["derivation_node_visits"] == 2 * n - 1, stats)
        bits = slp.program_bits()
        _check(bits["reachable_nodes"] == bits["total_nodes"], stats)
        if n > 1 and (n & (n - 1)) == 0:
            if kind == "balanced":
                _check(canonical, stats)
            else:
                _check(not canonical, stats)
        if kind == "leftfold" and n > 1:
            _check(not canonical, stats)
            _check(metrics["depth_nodes"] == n, stats)
    # Skew grammar with power-of-two root length but non-dyadic split.
    word = lcg_bits(8, 20250813)
    skew = SLP()
    left = slp_from_word(word[:5])
    right = slp_from_word(word[5:])

    def clone(src: SLP, u: int, cache: Dict[int, int]) -> int:
        if u in cache:
            return cache[u]
        node = src.nodes[u]
        out = skew.bit(node.bit) if node.op == "bit" else skew.cat(
            clone(src, node.left, cache), clone(src, node.right, cache)
        )
        cache[u] = out
        return out

    lroot = clone(left, left.root, {})
    rroot = clone(right, right.root, {})
    skew.root = skew.cat(lroot, rroot)
    skew_metrics = grammar_metrics(skew)
    skew_root_pow2 = skew.length == 8
    skew_canonical = skew.is_canonical_dyadic()
    _check(skew_root_pow2 and not skew_canonical, stats)
    _check(additive.naive_root_power2_dyadic_screen(skew), stats)
    try:
        additive.dyadic_candidate(skew, 90, 3, 2, model="ring")
        skew_rejected = False
        skew_reason = ""
    except CandidateRejected as exc:
        skew_rejected = True
        skew_reason = exc.reason
    _check(skew_rejected and skew_reason == "canonical_dyadic_grammar_required", stats)
    exp = additive.expanded_baseline(skew, 90, 3, 2, model="ring")
    terms = additive.terms_candidate(skew, 90, 3, 2, model="ring")
    _check(exp["output"] == terms["output"], stats)
    return {
        "checks": stats["checks"],
        "failures": stats["failures"],
        "rows": rows,
        "skew_power2_root_grammar": {
            "n": 8,
            "split_lengths": [5, 3],
            "metrics": skew_metrics,
            "root_length_power_of_two": skew_root_pow2,
            "canonical_dyadic": skew_canonical,
            "naive_screen_accepts": additive.naive_root_power2_dyadic_screen(skew),
            "dyadic_rejected_reason": skew_reason,
            "terms_matches_expanded": exp["output"] == terms["output"],
        },
    }


def check_dyadic_battery() -> Dict[str, Any]:
    stats = _stats()
    import itertools

    for rule in AFFINE_RULES:
        # Exhaustive all rows for N=1,2,4.
        for H in (0, 1, 2):
            N = 1 << H
            for bits in itertools.product((0, 1), repeat=N):
                slp = slp_from_word(bits)
                for T in (0, 1, 2, 3, 5, 6):
                    targets = list(range(N)) + [(-1) % N, N % N]
                    # ring all cells
                    for target in range(N):
                        exp = additive.expanded_baseline(slp, rule, T, target, model="ring")
                        dy = additive.dyadic_candidate(slp, rule, T, target, model="ring")
                        tm = additive.terms_candidate(slp, rule, T, target, model="ring")
                        _check(
                            exp["output"] == dy["output"] == tm["output"], stats
                        )
                    # infinite boundary targets
                    for target in (-2, -1, 0, N // 2, N - 1, N, N + 1):
                        exp = additive.expanded_baseline(
                            slp, rule, T, target, model="infinite"
                        )
                        dy = additive.dyadic_candidate(
                            slp, rule, T, target, model="infinite"
                        )
                        tm = additive.terms_candidate(
                            slp, rule, T, target, model="infinite"
                        )
                        _check(
                            exp["output"] == dy["output"] == tm["output"], stats
                        )
        # Selected H=3 rows (N=8) from held-out seed.
        for seed_off in (1, 2, 3):
            row = lcg_bits(8, 20250813 + seed_off)
            slp = slp_from_word(row)
            for T in (0, 2, 5, 6, 9):
                for target in (0, 3, 7):
                    exp = additive.expanded_baseline(slp, rule, T, target, model="ring")
                    dy = additive.dyadic_candidate(slp, rule, T, target, model="ring")
                    tm = additive.terms_candidate(slp, rule, T, target, model="ring")
                    _check(exp["output"] == dy["output"] == tm["output"], stats)
                for target in (-1, 8, 9):
                    exp = additive.expanded_baseline(
                        slp, rule, T, target, model="infinite"
                    )
                    dy = additive.dyadic_candidate(
                        slp, rule, T, target, model="infinite"
                    )
                    tm = additive.terms_candidate(
                        slp, rule, T, target, model="infinite"
                    )
                    _check(exp["output"] == dy["output"] == tm["output"], stats)
    return {"checks": stats["checks"], "failures": stats["failures"]}


def check_terms_battery() -> Dict[str, Any]:
    stats = _stats()
    for rule in AFFINE_RULES:
        for n in range(1, 8):
            word = lcg_bits(n, 20250813 + 17 * n + rule)
            for kind in ("balanced", "leftfold"):
                slp = slp_from_word(word) if kind == "balanced" else slp_left_fold(word)
                for T in (0, 1, 2, 3, 5):
                    for target in range(n):
                        exp = additive.expanded_baseline(slp, rule, T, target, model="ring")
                        tm = additive.terms_candidate(slp, rule, T, target, model="ring")
                        cn = additive.cone_candidate(slp, rule, T, target, model="ring")
                        _check(exp["output"] == tm["output"] == cn["output"], stats)
                    for target in (-2, -1, n, n + 2):
                        exp = additive.expanded_baseline(
                            slp, rule, T, target, model="infinite"
                        )
                        tm = additive.terms_candidate(
                            slp, rule, T, target, model="infinite"
                        )
                        cn = additive.cone_candidate(
                            slp, rule, T, target, model="infinite"
                        )
                        _check(exp["output"] == tm["output"] == cn["output"], stats)
    return {"checks": stats["checks"], "failures": stats["failures"]}


def check_periodic_battery() -> Dict[str, Any]:
    stats = _stats()
    import itertools

    patterns: List[Tuple[int, ...]] = []
    for p in (1, 2, 3):
        patterns.extend(itertools.product((0, 1), repeat=p))
    patterns.extend([(1, 0, 1, 1), (0, 1, 1, 1), (1, 1, 0, 0), (0, 0, 1, 0)])
    for rule in AFFINE_RULES:
        for pattern in patterns:
            p = len(pattern)
            for repeats in (1, 2, 3, 4, 7):
                N = p * repeats
                row = pattern * repeats
                for T in (0, 1, 2, 3, 7, 12):
                    out = additive.periodic_candidate(pattern, rule, T, T % p, N)
                    expected = list(row)
                    for _ in range(T):
                        expected = list(step_ring(expected, rule))
                    for target in range(p):
                        got = additive.periodic_candidate(
                            pattern, rule, T, target, N
                        )["output"]
                        _check(got == expected[target % p], stats)
    return {"checks": stats["checks"], "failures": stats["failures"]}


def check_delta_battery() -> Dict[str, Any]:
    stats = _stats()
    for rule in AFFINE_RULES:
        for H in (0, 1, 2, 3):
            N = 1 << H
            for pos in range(N):
                slp = dyadic_delta(H, pos)
                for T in (0, 1, 2, 3, 5, 7):
                    for target in range(-2, N + 2):
                        eq = additive.delta_formula_candidate(
                            rule,
                            T,
                            target,
                            model="ring",
                            N=N,
                            seed_pos=pos,
                            slp=slp,
                        )
                        dy = additive.dyadic_candidate(
                            slp, rule, T, target, model="ring"
                        )
                        _check(eq["output"] == dy["output"], stats)
                    for target in (-3, -1, 0, N - 1, N, N + 2):
                        eq = additive.delta_formula_candidate(
                            rule,
                            T,
                            target,
                            model="infinite",
                            seed_pos=pos,
                            slp=slp,
                        )
                        dy = additive.dyadic_candidate(
                            slp, rule, T, target, model="infinite"
                        )
                        _check(eq["output"] == dy["output"], stats)
    return {"checks": stats["checks"], "failures": stats["failures"]}


def check_open_boundary_battery() -> Dict[str, Any]:
    stats = _stats()
    witnesses = {
        "open_vs_infinite": None,
        "ring_vs_infinite": None,
    }
    separation_counts = {"open_vs_infinite": 0, "ring_vs_infinite": 0}
    for rule in AFFINE_RULES:
        for n in range(1, 7):
            word = lcg_bits(n, 20250813 + 31 * n + rule)
            slp = slp_from_word(word)
            for T in range(0, 5):
                for target in range(-2, n + 2):
                    exp_open = additive.expanded_baseline(
                        slp, rule, T, target, model="open"
                    )
                    cone_open = additive.cone_candidate(
                        slp, rule, T, target, model="open"
                    )
                    _check(exp_open["output"] == cone_open["output"], stats)
                    exp_inf = additive.expanded_baseline(
                        slp, rule, T, target, model="infinite"
                    )
                    if exp_open["output"] != exp_inf["output"]:
                        separation_counts["open_vs_infinite"] += 1
                        if witnesses["open_vs_infinite"] is None:
                            witnesses["open_vs_infinite"] = {
                                "rule": rule,
                                "n": n,
                                "row": list(word),
                                "T": T,
                                "target": target,
                                "open": exp_open["output"],
                                "infinite": exp_inf["output"],
                            }
                    exp_ring = additive.expanded_baseline(
                        slp, rule, T, target, model="ring"
                    )
                    if exp_ring["output"] != exp_inf["output"]:
                        separation_counts["ring_vs_infinite"] += 1
                        if witnesses["ring_vs_infinite"] is None:
                            witnesses["ring_vs_infinite"] = {
                                "rule": rule,
                                "n": n,
                                "row": list(word),
                                "T": T,
                                "target": target,
                                "ring": exp_ring["output"],
                                "infinite": exp_inf["output"],
                            }
    return {
        "checks": stats["checks"],
        "failures": stats["failures"],
        "separation_counts": separation_counts,
        "witnesses": witnesses,
        "naive_boundary_mismatches": {
            "open_equals_infinite": separation_counts["open_vs_infinite"],
            "ring_equals_infinite": separation_counts["ring_vs_infinite"],
        },
    }


def check_additive_false_positive_probes() -> Dict[str, Any]:
    stats = _stats()
    probes: Dict[str, Any] = {}
    # 1. Homogeneous-linearity-only screen misclassifies affine-offset rules.
    misclassified = [
        r for r in AFFINE_RULES if not additive.naive_homogeneous_linearity_filter(r)
    ]
    probes["homogeneous_filter"] = {
        "misclassified_rules": misclassified,
        "count": len(misclassified),
        "expected": list(AFFINE_OFFSET_RULES),
    }
    _check(misclassified == list(AFFINE_OFFSET_RULES), stats)
    # 2. Offset-drop candidate mismatches on held-out rows.
    offset_mismatches = 0
    offset_witness = None
    for rule in AFFINE_OFFSET_RULES:
        for n in (4, 8):
            slp = slp_from_word(lcg_bits(n, 20250813 + n))
            for T in (1, 2, 3, 5):
                for target in (0, n // 2, n - 1):
                    exp = additive.expanded_baseline(slp, rule, T, target, model="ring")
                    naive = additive.naive_offset_drop_candidate(
                        slp, rule, T, target, model="ring"
                    )
                    good = additive.terms_candidate(slp, rule, T, target, model="ring")
                    _check(exp["output"] == good["output"], stats)
                    if naive["output"] != exp["output"]:
                        offset_mismatches += 1
                        if offset_witness is None:
                            offset_witness = {
                                "rule": rule,
                                "n": n,
                                "T": T,
                                "target": target,
                                "expected": exp["output"],
                                "offset_drop_got": naive["output"],
                            }
    probes["offset_drop"] = {
        "mismatches": offset_mismatches,
        "witness": offset_witness,
    }
    _check(offset_mismatches > 0, stats)
    # 3. Cap enforcement on Frobenius terms.
    slp = slp_from_word(lcg_bits(7, 20250813))
    capped = False
    cap_reason = ""
    try:
        additive.terms_candidate(slp, 150, 7, 1, model="ring", max_updates=5)
    except ResourceLimitError as exc:
        capped = True
        cap_reason = str(exc)
    probes["terms_cap"] = {"cap_hit": capped, "detail": cap_reason}
    _check(capped, stats)
    # 4. Unsupported-domain rejections.
    noncanonical = slp_left_fold(lcg_bits(8, 20250813))
    rejections = {}
    for name, fn in [
        ("dyadic_noncanonical", lambda: additive.dyadic_candidate(noncanonical, 90, 3, 2, "ring")),
        ("dyadic_nonaffine", lambda: additive.dyadic_candidate(slp_from_word(lcg_bits(4, 1)), 110, 2, 1, "ring")),
        ("dyadic_open", lambda: additive.dyadic_candidate(slp_from_word(lcg_bits(4, 1)), 90, 2, 1, "open")),
        ("terms_open", lambda: additive.terms_candidate(slp_from_word(lcg_bits(4, 1)), 90, 2, 1, "open")),
        ("periodic_nonmultiple", lambda: additive.periodic_candidate((1, 0), 90, 3, 1, 5)),
        ("delta_nondyadic_ring", lambda: additive.delta_formula_candidate(90, 3, 1, "ring", N=5)),
    ]:
        try:
            fn()
            rejections[name] = ""
        except CandidateRejected as exc:
            rejections[name] = exc.reason
    probes["rejections"] = rejections
    _check(rejections["dyadic_noncanonical"] == "canonical_dyadic_grammar_required", stats)
    _check(rejections["dyadic_nonaffine"] == "non_affine_rule", stats)
    _check(rejections["dyadic_open"] == "unsupported_model", stats)
    _check(rejections["terms_open"] == "unsupported_model", stats)
    _check(rejections["periodic_nonmultiple"] == "period_not_divisor", stats)
    _check(rejections["delta_nondyadic_ring"] == "dyadic_ring_required", stats)
    # 5. Periodic formula applied without divisibility / to nonperiodic row.
    p_mismatch = 0
    p_witness = None
    for rule in AFFINE_RULES:
        for n in (5, 7, 9):
            row = lcg_bits(n, 20250813 + n)
            pattern = row[:2]
            slp = slp_from_word(row)
            for T in (1, 2, 3):
                target = n // 2
                exp = additive.expanded_baseline(slp, rule, T, target, model="ring")
                # Negative control: apply the period-2 formula to the row anyway.
                wrong = additive.periodic_candidate(pattern, rule, T, target % 2, N=2)["output"]
                if wrong != exp["output"]:
                    p_mismatch += 1
                    if p_witness is None:
                        p_witness = {
                            "rule": rule,
                            "n": n,
                            "T": T,
                            "target": target,
                            "expected": exp["output"],
                            "period2_formula_got": wrong,
                        }
    probes["periodic_ignore_divisibility"] = {
        "mismatches": p_mismatch,
        "witness": p_witness,
    }
    _check(p_mismatch > 0, stats)
    return {"checks": stats["checks"], "failures": stats["failures"], "probes": probes}


# ---------------------------------------------------------------------------
# Track B verification batteries
# ---------------------------------------------------------------------------


def check_rule110_periodic_battery() -> Dict[str, Any]:
    stats = _stats()
    import itertools

    cell_checks = 0
    for p in (1, 2, 3, 4):
        for pattern in itertools.product((0, 1), repeat=p):
            for repeats in (1, 2, 3, 4):
                N = p * repeats
                if N > 24:
                    continue
                for T in (0, 1, 2, 3, 4):
                    res = rule110.periodic_block_verify(pattern, repeats, T)
                    _check(res["matches"], stats)
                    cell_checks += N
    return {
        "checks": stats["checks"],
        "failures": stats["failures"],
        "cell_comparisons": cell_checks,
        "full_patterns_p": 4,
    }


def check_rule110_window_and_seed_battery() -> Dict[str, Any]:
    stats = _stats()
    # Bounded gadget-window grid on held-out LCG rows.
    exact_mismatches = 0
    truncated_mismatches = 0
    truncated_trials = 0
    periodic_row_false_positives = 0
    periodic_row_trials = 0
    window_rows = []
    for idx, n in enumerate((16, 24, 32)):
        row = lcg_bits(n, 20250813 + 101 * idx)
        for T in (1, 2, 3, 4):
            target = (7 * idx + 3 * T + 1) % n
            exp = rule110.expanded_ring_row(row, 110, T, target)
            for W in (T, T + 1):
                got = rule110.gadget_window_candidate(
                    row, T, target, W, model="ring"
                )
                _check(got["output"] == exp["output"], stats)
                if got["output"] != exp["output"]:
                    exact_mismatches += 1
            if T >= 1:
                got_trunc = rule110.gadget_window_candidate(
                    row, T, target, T - 1, model="ring"
                )
                truncated_trials += 1
                if got_trunc["output"] != exp["output"]:
                    truncated_mismatches += 1
                if len(window_rows) < 8:
                    window_rows.append(
                        {
                            "n": n,
                            "T": T,
                            "target": target,
                            "expanded_ops": exp["total_ops"],
                            "exact_window_W": T,
                            "exact_window_ops": rule110.gadget_window_candidate(
                                row, T, target, T, model="ring"
                            )["total_ops"],
                            "truncated_W": T - 1,
                            "truncated_ops": got_trunc["total_ops"],
                            "truncated_match": got_trunc["output"] == exp["output"],
                            "expanded_output": exp["output"],
                        }
                    )
    # Periodic row: truncated window may match (false positive mechanism).
    for pattern in ((1, 0, 1, 1), (0, 1, 1, 1), (1, 1, 0, 1), (1, 1, 1, 0)):
        for repeats in (4, 8):
            row = pattern * repeats
            n = len(row)
            for T in (2, 3, 4):
                target = 3
                exp = rule110.expanded_ring_row(row, 110, T, target)
                got_trunc = rule110.gadget_window_candidate(
                    row, T, target, T - 1, model="ring", boundary_mode="background", background=pattern
                )
                periodic_row_trials += 1
                if got_trunc["output"] == exp["output"]:
                    periodic_row_false_positives += 1
    # Seed + periodic background: background-only candidate mismatch count.
    bg_mismatches = 0
    bg_trials = 0
    bg_witness = None
    for pattern in ((1, 0, 1, 1), (0, 1, 1, 1)):
        for repeats in (4, 6):
            N = len(pattern) * repeats
            for seed_pos in (0, 3, N // 2):
                for seed_bits in ((1,), (1, 0, 1), (0, 1, 1)):
                    row = rule110.seed_plus_background_row(
                        pattern, N, seed_pos, seed_bits
                    )
                    for T in (1, 2, 3, 4):
                        for target in (seed_pos, (seed_pos + 1) % N, 0):
                            exp = rule110.expanded_ring_row(row, 110, T, target)
                            naive = rule110.background_only_candidate(
                                pattern, N, T, target
                            )
                            bg_trials += 1
                            if naive["output"] != exp["output"]:
                                bg_mismatches += 1
                                if bg_witness is None:
                                    bg_witness = {
                                        "pattern": list(pattern),
                                        "N": N,
                                        "seed_pos": seed_pos,
                                        "seed_bits": list(seed_bits),
                                        "T": T,
                                        "target": target,
                                        "expected": exp["output"],
                                        "background_only_got": naive["output"],
                                    }
    return {
        "checks": stats["checks"],
        "failures": stats["failures"],
        "window": {
            "exact_mismatches": exact_mismatches,
            "truncated_trials": truncated_trials,
            "truncated_mismatches": truncated_mismatches,
            "periodic_row_false_positives": periodic_row_false_positives,
            "periodic_row_trials": periodic_row_trials,
            "rows": window_rows,
        },
        "seed_background": {
            "trials": bg_trials,
            "background_only_mismatches": bg_mismatches,
            "witness": bg_witness,
        },
    }


def check_rule110_block_codebooks() -> Dict[str, Any]:
    stats = _stats()
    searches = {}
    for L, cap in ((2, None), (3, None), (4, 4)):
        res = rule110.search_block_codebooks(L, max_subset_size=cap)
        searches[str(L)] = res
        _check(res["macro_mismatch_count"] == 0, stats)
        if cap is None:
            _check(res["closed_nontrivial_count"] >= 1, stats)
    partial2 = rule110.block_partial_screen_false_positives(2)
    partial3 = rule110.block_partial_screen_false_positives(3)
    one2 = rule110.block_one_step_screen_false_positives(2)
    one3 = rule110.block_one_step_screen_false_positives(3)
    _check(partial2["false_positives_under_full_closure"] > 0, stats)
    _check(partial3["false_positives_under_full_closure"] > 0, stats)
    ethers = rule110.search_periodic_backgrounds(110, max_p=6, max_t=6)
    _check(ethers["nonzero_periodic_count"] > 0, stats)
    return {
        "checks": stats["checks"],
        "failures": stats["failures"],
        "searches": searches,
        "partial_screen_false_positives": {"L2": partial2, "L3": partial3},
        "one_step_screen_false_positives": {"L2": one2, "L3": one3},
        "periodic_backgrounds": ethers,
    }


def check_rule110_slp_battery() -> Dict[str, Any]:
    stats = _stats()
    rows = []
    for n in (8, 12, 16):
        word = lcg_bits(n, 20250813 + 211 * n)
        for kind in ("balanced", "leftfold"):
            slp = slp_from_word(word) if kind == "balanced" else slp_left_fold(word)
            for T in (1, 2, 3, 4):
                target = (3 * T + 1) % n
                exp = rule110.r110_expanded_slp(slp, T, target, model="ring")
                cone = rule110.r110_slp_cone(slp, T, target, model="ring")
                _check(exp["output"] == cone["output"], stats)
                if len(rows) < 12:
                    rows.append(
                        {
                            "n": n,
                            "kind": kind,
                            "T": T,
                            "target": target,
                            "node_count": slp.program_bits()["reachable_nodes"],
                            "depth_nodes": slp.depth_nodes(),
                            "expanded": {
                                "output": exp["output"],
                                "total_ops": exp["total_ops"],
                                "slp_node_visits": exp["counters"]["slp_node_visits"],
                                "memory_bits": exp["memory_bits"],
                            },
                            "cone": {
                                "output": cone["output"],
                                "total_ops": cone["total_ops"],
                                "slp_node_visits": cone["counters"]["slp_node_visits"],
                                "slp_point_queries": cone["counters"]["slp_point_queries"],
                                "rule_evals": cone["counters"]["rule_evals"],
                                "memory_bits": cone["memory_bits"],
                            },
                            "ratio_cone_to_expanded": fraction_record(
                                cone["total_ops"], exp["total_ops"]
                            ),
                        }
                    )
    return {"checks": stats["checks"], "failures": stats["failures"], "rows": rows}


# ---------------------------------------------------------------------------
# Track C verification batteries
# ---------------------------------------------------------------------------


def check_quotient_small_battery() -> Dict[str, Any]:
    stats = _stats()
    obs_kinds = ("full", "parity", "hidden", "coarse_dc")
    class_gaps = 0
    for rule in range(256):
        for obs_kind in obs_kinds:
            spec = quotients.default_spec("s", rule, 2, obs_kind)
            layered = quotients.layered_quotient(spec, 1)
            ti = quotients.time_invariant_quotient(spec, verification_horizon=1)
            rec = quotients.explicit_clock_recovery(layered, spec)
            _check(layered["transition_errors"] == 0, stats)
            _check(layered["output_errors"] == 0, stats)
            _check(layered["replay_mismatches"] == 0, stats)
            _check(ti["transition_errors"] == 0, stats)
            _check(ti["output_errors"] == 0, stats)
            _check(ti["distinguish_failures"] == 0, stats)
            _check(ti["replay_mismatches"] == 0, stats)
            _check(rec["mismatches"] == 0, stats)
            _check(ti["class_count"] <= spec.n_states, stats)
            if ti["persistent_bits"] > layered["persistent_bits_free_clock"]:
                class_gaps += 1
    return {
        "checks": stats["checks"],
        "failures": stats["failures"],
        "rules_checked": 256,
        "obs_kinds": list(obs_kinds),
        "w": 2,
        "h": 1,
        "time_invariant_bit_gt_layered_bit_cases": class_gaps,
    }


def check_quotient_clock_and_linear() -> Dict[str, Any]:
    stats = _stats()
    clock_table = []
    for h in range(1, 9):
        costs = quotients.phase_clock_costs([2] * (h + 1), h)
        clock_table.append({"h": h, **costs})
        _check(costs["acyclic_clock_states"] == h + 1, stats)
        _check(costs["cyclic_clock_states"] == h, stats)
    convention_diffs = [
        row["h"]
        for row in clock_table
        if row["acyclic_clock_bits"] != row["cyclic_clock_bits"]
    ]
    _check(convention_diffs == [1, 2, 4, 8], stats)
    rank_vs_exact = []
    for rule in AFFINE_RULES:
        for obs_kind in ("full", "parity", "left", "coarse_dc"):
            spec = quotients.default_spec("s", rule, 3, obs_kind)
            ti = quotients.time_invariant_quotient(spec, verification_horizon=2)
            lin_zero = quotients.linear_baselines(spec, 2, mode="zero_input")
            lin_ring = quotients.linear_baselines(spec, 2, mode="ring")
            _check(lin_zero["applicable"] and lin_ring["applicable"], stats)
            _check(lin_zero["linear_observability_rank"] <= spec.w, stats)
            _check(lin_ring["linear_observability_rank"] <= spec.w, stats)
            _check(lin_ring["time_cut_state_rank"] <= spec.w, stats)
            if lin_ring["linear_observability_rank"] != ti["persistent_bits"]:
                rank_vs_exact.append(
                    {
                        "rule": rule,
                        "obs_kind": obs_kind,
                        "exact_bits": ti["persistent_bits"],
                        "linear_observability_rank_ring": lin_ring[
                            "linear_observability_rank"
                        ],
                        "time_cut_state_rank_ring": lin_ring["time_cut_state_rank"],
                    }
                )
    # Query-cache baseline sample.
    spec = quotients.default_spec("s", 110, 3, "parity")
    cache = quotients.query_cache_baseline(spec, ((0, 0), (0, 1), (1, 0)))
    _check(cache["distinct_state_epoch_entries"] > 0, stats)
    return {
        "checks": stats["checks"],
        "failures": stats["failures"],
        "clock_convention_table": clock_table,
        "clock_bit_convention_diff_h": convention_diffs,
        "rank_vs_exact_mismatch_cases": len(rank_vs_exact),
        "rank_vs_exact_sample": rank_vs_exact[:12],
        "query_cache_sample": cache,
    }


def check_quotient_feedback_battery() -> Dict[str, Any]:
    stats = _stats()
    rules = list(AFFINE_RULES) + [30, 110, 128, 136, 192, 238, 252, 254]
    obs_kinds = ("full", "parity", "left", "hidden", "coarse_dc")
    observed_total = 0
    observed_bad = 0
    raw_total = 0
    raw_ambiguous = 0
    refined_bad = 0
    raw_observed_replay_bad = 0
    witnesses = []
    for rule in rules:
        for obs_kind in obs_kinds:
            spec = quotients.default_spec("s", rule, 3, obs_kind)
            obs_fa = quotients.feedback_analysis(spec, 2, "observed")
            observed_total += 1
            _check(obs_fa["well_defined_under_feedback"], stats)
            _check(obs_fa["refined_well_defined"]["well_defined"], stats)
            if not obs_fa["well_defined_under_feedback"]:
                observed_bad += 1
            raw_fa = quotients.feedback_analysis(spec, 2, "raw")
            raw_total += 1
            _check(raw_fa["refined_well_defined"]["well_defined"], stats)
            _check(raw_fa["refined_replay"]["replay_mismatches"] == 0, stats)
            if not raw_fa["region_well_defined"]["well_defined"]:
                raw_ambiguous += 1
                if len(witnesses) < 6:
                    witnesses.append(
                        {
                            "rule": rule,
                            "obs_kind": obs_kind,
                            "region_classes": raw_fa["region_quotient_classes"],
                            "refined_classes": raw_fa["refined_quotient_classes"],
                            "ambiguity_witness": raw_fa["region_well_defined"]["witness"],
                            "joint_minimal_classes": raw_fa["joint_minimal_classes"],
                        }
                    )
            if not raw_fa["refined_well_defined"]["well_defined"]:
                refined_bad += 1
            if raw_fa["region_replay"]["replay_mismatches"] > 0:
                raw_observed_replay_bad += 1
    _check(raw_ambiguous > 0, stats)
    _check(refined_bad == 0, stats)
    # Horizon false-positive scan (all 256 rules, w=3).
    fp_cases = 0
    fp_pairs = 0
    fp_witness = None
    for rule in range(256):
        for obs_kind in ("full", "parity", "left", "hidden", "coarse_dc"):
            spec = quotients.default_spec("s", rule, 3, obs_kind)
            res = quotients.horizon_screen_false_positive(spec)
            if res["false_positive_pairs"] > 0:
                fp_cases += 1
                fp_pairs += res["false_positive_pairs"]
                if fp_witness is None:
                    fp_witness = {"rule": rule, "obs_kind": obs_kind, **res}
    _check(fp_cases > 0, stats)
    # Don't-care merge negative control.
    dc_rows = []
    for rule in (0, 90, 110, 204):
        spec = quotients.default_spec("s", rule, 3, "coarse_dc")
        row = quotients.donotcare_merge_false_positive(spec, 2)
        dc_rows.append(row)
        _check(row["output_mismatches"] > 0, stats)
    return {
        "checks": stats["checks"],
        "failures": stats["failures"],
        "feedback_scan": {
            "rules_checked": len(rules),
            "observed_cases": observed_total,
            "observed_well_defined_failures": observed_bad,
            "raw_cases": raw_total,
            "raw_well_defined_failures": raw_ambiguous,
            "raw_refined_well_defined_failures": refined_bad,
            "raw_observed_replay_mismatch_cases": raw_observed_replay_bad,
            "witnesses": witnesses,
        },
        "horizon_screen_false_positives": {
            "cases_with_false_positive_pairs": fp_cases,
            "total_false_positive_pairs": fp_pairs,
            "witness": fp_witness,
        },
        "donotcare_merge": dc_rows,
    }


def collect_checks() -> Dict[str, Any]:
    """Run all bounded exact batteries and aggregate check/failure totals."""
    batteries = {
        "affine_classification": check_affine_classification(),
        "slp_shape_table": check_slp_shape_table(),
        "dyadic_battery": check_dyadic_battery(),
        "terms_battery": check_terms_battery(),
        "periodic_battery": check_periodic_battery(),
        "delta_battery": check_delta_battery(),
        "open_boundary_battery": check_open_boundary_battery(),
        "additive_false_positive_probes": check_additive_false_positive_probes(),
        "rule110_periodic_battery": check_rule110_periodic_battery(),
        "rule110_window_and_seed_battery": check_rule110_window_and_seed_battery(),
        "rule110_block_codebooks": check_rule110_block_codebooks(),
        "rule110_slp_battery": check_rule110_slp_battery(),
        "quotient_small_battery": check_quotient_small_battery(),
        "quotient_clock_and_linear": check_quotient_clock_and_linear(),
        "quotient_feedback_battery": check_quotient_feedback_battery(),
    }
    total_checks = sum(int(b["checks"]) for b in batteries.values())
    total_failures = sum(int(b["failures"]) for b in batteries.values())
    return {
        "batteries": batteries,
        "total_checks": total_checks,
        "total_failures": total_failures,
    }
