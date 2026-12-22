"""Tests for Round-8 lane A2: exact arbitrary-SLP additive/affine algorithms."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.round7_slp_algorithms import core as r7
from experiments.round8_additive_algos import checks as ch
from experiments.round8_additive_algos import core as c
from experiments.round8_additive_algos import examples as ex

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round8_additive_algos"

_CHECKS_CACHE = None


def _checks():
    global _CHECKS_CACHE
    if _CHECKS_CACHE is None:
        _CHECKS_CACHE = ch.collect_checks()
    return _CHECKS_CACHE


def test_automatic_carry_coefficients_and_rule150_all_ones_formula():
    # Standalone two-state carry DP matches Round-7 scalar coefficients.
    for rule in r7.ADDITIVE_RULES:
        D = r7.polynomial_terms(rule)
        for T in (0, 1, 2, 3, 5, 15, 31):
            for x in range(-T - 2, T + 3):
                assert c.carry_coefficient_infinite(D, T, x) == (
                    r7.coefficient_power_additive(rule, T, x, modulus=None)
                )
    for N in (1, 2, 4, 8, 16):
        for rule in r7.ADDITIVE_RULES:
            D = r7.polynomial_terms(rule)
            for T in (0, 1, 2, 3, 5, 17):
                for x in range(N):
                    assert c.carry_coefficient_ring_dyadic(D, T, x, N) == (
                        r7.coefficient_power_additive(rule, T, x, modulus=N)
                    )
    # Rule 150 all-ones support theorem, including the mod-3 exclusion phase.
    for L in range(1, 8):
        T = (1 << L) - 1
        for x in range(-T, T + 1):
            assert r7.coefficient_power_additive(150, T, x, modulus=None) == (
                c.rule150_all_ones_support_formula(L, x)
            )
    # Infinite-line 2-kernel sizes at T = 2^L - 1 are small (O(L)).
    expected = {
        60: [3, 4, 5, 6, 7],
        90: [5, 6, 7, 8, 9],
        102: [4, 6, 8, 10, 12],
        150: [5, 7, 10, 13, 16],
    }
    for rule, sizes in expected.items():
        for idx, size in enumerate(sizes, start=1):
            res = c.two_kernel_closure_infinite(rule, (1 << idx) - 1, cap=50000)
            assert res["capped"] is False
            assert res["kernel_size"] == size
    # Fanout check: the full automatic battery has 0 failures.
    res = ch.check_automatic_coefficients()
    assert res["checks"] == 4524
    assert res["failures"] == 0


def test_offset_dp_exact_small_battery_counts_zero_failures():
    checks = _checks()
    expected = {
        "automatic_coefficients": 4524,
        "offset_dp_small": 58240,
        "all_ones_shortcut": 9974,
        "offset_dp_huge": 183,
        "counterexamples": 226,
        "kernel_representations": 1745,
    }
    for name, count in expected.items():
        assert checks[name]["checks"] == count
        assert checks[name]["failures"] == 0
    assert checks["total"]["checks"] == 74892
    assert checks["total"]["failures"] == 0


def test_offset_dp_fresh_small_arbitrary_grammars():
    # Fresh cases not relying only on the committed aggregate.
    word = (1, 0, 1, 1, 0, 0, 1)
    builders = [
        r7.slp_from_word(word),
        r7.slp_left_fold(word),
        c.periodic_slp(word, len(word)),
        c.periodic_slp(word, len(word), splits=(2, 5)),
    ]
    for slp in builders:
        for rule in (60, 90, 102, 150, 105, 153, 165, 195):
            for T in (0, 1, 2, 3, 7):
                for target in (0, 3, 6, 9, -2):
                    got = c.predict_offset_dp(
                        slp, rule, T, target, model="infinite"
                    )["bit"]
                    want = r7.predict_slp_terms(
                        slp,
                        rule,
                        T,
                        target,
                        model="infinite",
                        max_terms=200000,
                    )["bit"]
                    assert got == want
    # Dyadic ring model on a canonical and an unbalanced grammar.
    word8 = (1, 1, 0, 1, 0, 0, 1, 0)
    for slp in (
        r7.canonical_dyadic_from_word(word8),
        r7.slp_from_word(word8),
        r7.slp_left_fold(word8),
    ):
        for rule in (60, 90, 150, 255):
            for T in (0, 1, 3, 5, 17):
                for target in (0, 3, 7, -1):
                    got = c.predict_offset_dp(
                        slp, rule, T, target, model="ring"
                    )["bit"]
                    want = r7.predict_slp_terms(
                        slp,
                        rule,
                        T,
                        target,
                        model="ring",
                        max_terms=200000,
                    )["bit"]
                    assert got == want


def test_all_ones_time_shortcut_is_o_g_and_matches_huge_dyadic_baseline():
    word = (1, 0, 1, 1, 0, 1, 0)
    padded = word + (0,) * (16 - len(word))
    dslp = r7.canonical_dyadic_from_word(padded)
    left = r7.slp_left_fold(word)
    L = 100
    T = (1 << L) - 1
    for rule in (60, 90, 102, 150, 195, 165, 153, 105):
        for target in (-3, 0, 3, 6, 9):
            want = r7.predict_dyadic(
                dslp, rule, T, target, model="infinite"
            )["bit"]
            got = c.predict_all_ones_T(left, rule, L, target)
            assert got["bit"] == want
            # One or two canonical interval covers; visits <= O(g), never O(N).
            assert got["range_visits"] <= 4 * len(r7.reachable_node_ids(left))
            assert got["range_cover_nodes"] <= got["range_visits"]
    # Affine complement constant is included for both T=1 and huge T.
    assert c.predict_all_ones_T(left, 105, 1, 0)["affine_constant"] == 1
    assert c.predict_all_ones_T(left, 105, L, 0)["affine_constant"] == 1
    # Unsupported rules / models raise explicitly.
    try:
        c.predict_all_ones_T(left, 30, 3, 0)
        raise AssertionError("non-affine rule should fail")
    except c.NotAffineRuleError:
        pass
    try:
        c.predict_all_ones_T(left, 204, 3, 0)
        raise AssertionError("rule 204 is not in the all-ones shortcut set")
    except c.UnsupportedRuleError:
        pass
    try:
        c.predict_all_ones_T(left, 90, 3, 0, model="ring")
        raise AssertionError("ring model should be rejected")
    except c.ModelError:
        pass


def test_offset_dp_state_blowup_and_canonical_dyadic_recompression_blowup():
    # Separator families: exact state formulas vs grammar size.
    for rich in (False, True):
        for k in range(1, 7):
            info = c.separator_family_slp(k, rich)
            slp = info["slp"]
            N = info["length"]
            T = (1 << (2 * k + 1)) - 1
            dp = c.predict_offset_dp(slp, 150, T, 123 % N, model="infinite")
            fast = c.predict_all_ones_T(slp, 150, 2 * k + 1, 123 % N)
            assert dp["bit"] == fast["bit"]
            expected_states = (
                (1 << (k + 2)) - 1 if not rich else 5 * (1 << k) - 3
            )
            assert dp["memo_states"] == expected_states
            assert dp["max_states_one_node"] == (1 << k)
            assert dp["memo_states"] > info["grammar_nodes_reachable"]
            if k >= 3:
                assert dp["memo_states"] > 2 * info["grammar_nodes_reachable"]
            assert fast["range_visits"] <= 4 * info["grammar_nodes_reachable"]
            assert c.offset_table_upper_bound(slp)["full_table_entries"] >= (
                (1 << (2 * k + 1))
            )
    # Sparse family canonical-dyadic level-k lower bound L+1 and growth.
    for k in range(1, 7):
        info = c.separator_family_slp(k, False)
        word = r7.slp_expand(info["slp"], max_len=1 << 14)
        stats = c.canonical_dyadic_stats_from_word(word)
        level_k = next(
            row["distinct_blocks"]
            for row in stats["levels"]
            if row["level"] == k
        )
        assert level_k == (1 << k) + 1
        assert stats["distinct_dyadic_nodes"] > info["grammar_nodes_reachable"]
        if k >= 3:
            assert stats["distinct_dyadic_nodes"] > 2 * info["grammar_nodes_reachable"]
    # The rich macro block v = T_k . 1 is primitive for the tested range.
    for k in range(1, 7):
        assert ch._minimal_period(c.thue_morse_word(k) + (1,)) == (1 << k) + 1


def test_unaligned_padded_family_canonical_vs_offset_and_huge_T():
    huge_T = (1 << 70) + (1 << 40) + 12345
    for k in (3, 4, 5):
        info = c.unaligned_padded_periodic_family(k)
        slp = info["slp"]
        N = slp.length
        assert N == (1 << info["H"])
        word = r7.slp_expand(slp, max_len=1 << 12)
        dslp, stats = c.canonical_dyadic_slp_from_word(word)
        for model in ("infinite", "ring"):
            for rule in (90, 150):
                off = c.predict_offset_dp(slp, rule, huge_T, 3 % N, model=model)
                fast = r7.predict_dyadic(dslp, rule, huge_T, 3 % N, model=model)
                assert off["bit"] == fast["bit"]
                if off["shortcut_zero"]:
                    assert off["memo_states"] == 0
                else:
                    assert off["memo_states"] >= stats["distinct_dyadic_nodes"]
    # k=4 pinned resource structure: canonical recompression is tiny while the
    # supplied unbalanced grammar demands 4 residues for one shared node.
    info = c.unaligned_padded_periodic_family(4)
    slp = info["slp"]
    word = r7.slp_expand(slp, max_len=1 << 12)
    dslp, stats = c.canonical_dyadic_slp_from_word(word)
    off = c.predict_offset_dp(slp, 150, huge_T, 3, model="ring")
    fast = r7.predict_dyadic(dslp, 150, huge_T, 3, model="ring")
    assert off["bit"] == fast["bit"]
    assert stats["distinct_dyadic_nodes"] == info["grammar_nodes_reachable"] == 17
    assert off["memo_states"] == 25
    assert off["max_states_one_node"] == 4


def test_huge_canonical_dyadic_rows_agree_and_ratio_shapes():
    # Fresh H=64 delta query vs Round-7 fast path and closed form.
    H = 64
    N = 1 << H
    seed = 123456789
    T = (1 << 63) + (1 << 32) + 7
    slp = r7.dyadic_delta(H, seed)
    nodes = len(r7.reachable_node_ids(slp))
    for rule in (90, 150):
        for target in (seed, (seed + T) % N, 0):
            off = c.predict_offset_dp(slp, rule, T, target, model="ring")
            fast = r7.predict_dyadic(slp, rule, T, target, model="ring")
            form = r7.predict_delta_formula(
                rule, T, target, model="ring", N=N, seed_pos=seed
            )
            assert off["bit"] == fast["bit"] == form["bit"]
            assert off["memo_states"] == nodes
            assert off["root_carry1_zero"] is True
    # H=128 committed row shape: program bits << explicit bits.
    data = ex.collect_examples()
    rows = data["large_canonical_comparison_rows"]
    huge = [r for r in rows if r["H"] == 128]
    assert huge
    for row in huge:
        assert row["agrees"] is True
        assert row["grammar_nodes"] <= 2 * 128 + 3
        assert row["program_bits"] < 20000
        assert row["explicit_row_bits"] == 1 << 128
        assert row["states_to_grammar_nodes"]["exact"] == "1/1"
    # Periodic rule-90 ring row uses the exact high-time-bit zero shortcut.
    huge_T = (1 << 70) + (1 << 40) + 12345
    periodic = [
        r
        for r in rows
        if r["kind"] == "dyadic_periodic_ring" and r["rule"] == 90
    ]
    assert periodic
    for row in periodic:
        expected_shortcut = (huge_T >> row["H"]) != 0
        assert row["dyadic_shortcut_zero"] == expected_shortcut
        if expected_shortcut:
            assert row["offset_memo_states"] == 0


def test_non_dyadic_ring_kernel_obstruction_and_candidate_counterexamples():
    # Dyadic vs odd-prime 2-kernel rank contrast.
    dy16 = c.two_kernel_closure_periodic(
        c.ring_polynomial_vector(90, 1, 16), 16
    )
    odd19 = c.two_kernel_closure_periodic(
        c.ring_polynomial_vector(90, 1, 19), 19
    )
    assert dy16["capped"] is False and dy16["span_rank"] <= 7
    assert odd19["capped"] is False and odd19["span_rank"] == 18
    # Padded-dyadic candidate mismatch witness on N=3 ring.
    slp = r7.slp_from_word((1, 0, 0))
    cand = c.predict_ring_via_dyadic_padding(slp, 60, 3, 0)["bit"]
    true = r7.predict_slp_terms(slp, 60, 3, 0, model="ring")["bit"]
    assert cand == 1 and true == 0
    # Naive height-only recurrence mismatch witness.
    slp3 = r7.slp_from_word((1, 1, 0))
    cand2 = c.predict_naive_height_dp(slp3, 90, 0, 2, model="infinite")["bit"]
    true2 = r7.predict_slp_terms(
        slp3, 90, 0, 2, model="infinite"
    )["bit"]
    assert cand2 == 1 and true2 == 0
    # The naive recurrence is exact on canonical dyadic grammars.
    cdy = r7.canonical_dyadic_from_word((1, 0, 1, 1, 0, 0, 1, 0))
    for rule in (60, 90, 150):
        for T in (0, 1, 3, 5):
            for i in (0, 3, 7):
                assert (
                    c.predict_naive_height_dp(cdy, rule, T, i, model="ring")[
                        "bit"
                    ]
                    == r7.predict_dyadic(cdy, rule, T, i, model="ring")["bit"]
                )
    # Candidate comparison counts from the committed battery.
    details = _checks()["counterexamples"]["details"]
    assert details["padded_ring_candidate"]["comparisons"] == 672
    assert details["padded_ring_candidate"]["mismatches"] == 172
    assert details["naive_height_candidate"]["comparisons"] == 1024
    assert details["naive_height_candidate"]["mismatches"] == 224


def test_caps_and_model_errors_are_explicit():
    info = c.separator_family_slp(5, rich=False)
    try:
        c.predict_offset_dp(
            info["slp"], 150, 7, 0, model="infinite", max_states=10
        )
        raise AssertionError("state cap not enforced")
    except c.ResourceLimitError:
        pass
    try:
        c.predict_offset_dp(
            info["slp"],
            150,
            7,
            0,
            model="infinite",
            max_matrix_multiplications=2,
        )
        raise AssertionError("matrix multiplication cap not enforced")
    except c.ResourceLimitError:
        pass
    try:
        c.predict_offset_dp(r7.slp_from_word((1, 0, 1)), 90, 1, 0, model="ring")
        raise AssertionError("non-dyadic ring should be rejected")
    except c.ModelError:
        pass
    try:
        c.canonical_dyadic_stats_from_word(
            c.separator_family_word(8, False), max_padded_length=1000
        )
        raise AssertionError("padded length cap not enforced")
    except c.ResourceLimitError:
        pass
    try:
        c.predict_offset_dp(r7.slp_from_word((1, 0, 1)), 30, 1, 0)
        raise AssertionError("non-affine rule should fail")
    except c.NotAffineRuleError:
        pass


def test_committed_results_and_manifest_reproduce_exactly():
    manifest = json.loads((LANE / "manifest.json").read_text())
    results_path = LANE / "data" / "results.json"
    raw = results_path.read_bytes()
    assert manifest["results_file"] == "results.json"
    assert manifest["results_bytes"] == len(raw)
    assert manifest["results_sha256"] == hashlib.sha256(raw).hexdigest()
    for name, want in manifest["source_files"].items():
        got = hashlib.sha256((LANE / name).read_bytes()).hexdigest()
        assert got == want
    results = json.loads(raw)
    assert results["lane"] == "round8_additive_algos"
    assert results["checks"]["total"]["checks"] == 74892
    assert results["checks"]["total"]["failures"] == 0
    for name, block in results["checks"].items():
        if name == "total":
            continue
        assert block["failures"] == 0
    data = results["examples"]
    assert all(r["agrees"] for r in data["special_T_huge_rows"])
    assert all(r["agrees"] for r in data["offset_state_growth_rows"])
    assert all(r["agrees"] for r in data["term_baseline_rows"])
    assert all(r["ring_agrees"] and r["infinite_agrees"] for r in data["unaligned_padded_rows"])
    assert all(r["agrees"] for r in data["large_canonical_comparison_rows"])
    assert not any(r["capped"] for r in data["ring_kernel_contrast_rows"])
    assert all(
        w["mismatch"]
        for w in data["counterexample_witness_rows"]["padded_dyadic_ring_witnesses"]
    )
    assert all(
        w["mismatch"]
        for w in data["counterexample_witness_rows"]["naive_height_dp_witnesses"]
    )
    # Ratio shape checks (exact fractions stored as integer pairs).
    for row in data["offset_state_growth_rows"]:
        assert row["states_to_grammar_nodes"]["numerator"] > 0
        assert row["states_to_grammar_nodes"]["denominator"] > 0
        assert row["all_ones_shortcut_visits"] <= 4 * row["grammar_nodes"]
    for row in data["dyadic_recompression_rows"]:
        assert row["dyadic_nodes_to_grammar_nodes"]["numerator"] > row[
            "grammar_nodes"
        ]
        assert row["level_k_distinct_blocks"] >= row[
            "provable_level_k_lower_bound"
        ]
    sparse8 = [
        r
        for r in data["dyadic_recompression_rows"]
        if not r["rich"] and r["k"] == 8
    ][0]
    assert sparse8["grammar_nodes"] == 19
    assert sparse8["level_k_distinct_blocks"] == 257
    assert sparse8["dyadic_nodes"] == 784
    # Manifest parameters pin the bounded scopes.
    assert manifest["parameters"]["separator_max_k_checks"] == 8
    assert manifest["parameters"]["large_canonical_max_height"] == 128
