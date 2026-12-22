"""Tests for Round-7 lane 5: exact SLP random access and affine ECA prediction."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.round7_slp_algorithms import checks as ch
from experiments.round7_slp_algorithms import core as c
from experiments.round7_slp_algorithms import examples as ex

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round7_slp_algorithms"

_CHECKS_CACHE = None


def _checks():
    global _CHECKS_CACHE
    if _CHECKS_CACHE is None:
        _CHECKS_CACHE = ch.collect_checks()
    return _CHECKS_CACHE


def test_rule_classification_and_polynomial_terms():
    res = ch.check_rule_classification()
    assert res["checks"] == 394
    assert res["failures"] == 0
    assert list(c.ADDITIVE_RULES) == [0, 60, 90, 102, 150, 170, 204, 240]
    assert list(c.AFFINE_RULES) == [
        0, 15, 51, 60, 85, 90, 102, 105, 150, 153, 165, 170, 195, 204, 240, 255
    ]
    assert list(c.AFFINE_NONLINEAR_RULES) == [15, 51, 85, 105, 153, 165, 195, 255]
    assert c.polynomial_terms(90) == (-1, 1)
    assert c.polynomial_terms(150) == (-1, 0, 1)
    assert c.polynomial_terms(60) == (0, 1)
    assert c.polynomial_terms(102) == (-1, 0)
    assert c.polynomial_terms(170) == (-1,)
    assert c.polynomial_terms(204) == (0,)
    assert c.polynomial_terms(240) == (1,)
    assert c.linear_part_rule(255) == 0
    assert c.linear_part_rule(15) == 240
    assert c.linear_part_rule(195) == 60
    assert c.affine_accumulation(0, ()) == 0
    assert c.affine_accumulation(1, ()) == 1
    assert c.affine_accumulation(5, ()) == 1
    assert c.affine_accumulation(1, (-1, 1)) == 1
    assert c.affine_accumulation(2, (-1, 1)) == 1
    assert c.affine_accumulation(1, (-1, 0, 1)) == 1
    assert c.affine_accumulation(2, (-1, 0, 1)) == 0
    assert c.affine_accumulation(3, (-1, 0, 1)) == 1


def test_slp_random_access_shapes_bits_and_canonical_detection():
    res = ch.check_slp_random_access()
    assert res["checks"] == 1301
    assert res["failures"] == 0
    # Specific shape comparison fixtures from examples.
    rows = {(r["length"], r["grammar"]): r for r in ex.grammar_shape_rows()}
    bal4 = rows[(4, "balanced")]
    left4 = rows[(4, "left_fold")]
    assert bal4["nodes_reachable"] == 5
    assert bal4["depth_nodes"] == 3
    assert bal4["max_query_visits"] == 3
    assert bal4["canonical_dyadic"] is True
    assert bal4["program_bits"] == 36
    assert left4["depth_nodes"] == 4
    assert left4["max_query_visits"] == 4
    assert left4["canonical_dyadic"] is False
    bal5 = rows[(5, "balanced")]
    assert bal5["canonical_dyadic"] is False
    assert bal5["length"] == 5
    delta_last4 = rows[(4, "arbitrary_delta_last")]
    assert delta_last4["canonical_dyadic"] is False
    assert delta_last4["depth_nodes"] == 4
    # Dyadic grammar builders are canonical and have declared program bits.
    g = c.dyadic_delta(8, 3)
    assert c.is_canonical_dyadic(g)
    assert g.length == 256
    bits = c.slp_program_bits(g)
    assert bits["program_bits"] == (
        bits["node_bits"] + bits["root_ref_bits"] + bits["length_header_bits"]
    )
    assert c.slp_expand(g, max_len=1000).index(1) == 3
    # Non-dyadic root length cannot be canonical.
    for n in (3, 5, 6, 7, 9, 12):
        assert not c.is_canonical_dyadic(c.slp_from_word(tuple(range(n))))


def test_exact_bounded_battery_counts_zero_failures():
    checks = _checks()
    assert checks["total"]["checks"] == 251647
    assert checks["total"]["failures"] == 0
    expected = {
        "rule_classification": 394,
        "slp_random_access": 1301,
        "terms_vs_brute": 163968,
        "dyadic_vs_brute": 53504,
        "open_boundary": 18080,
        "term_cancellation_and_caps": 1989,
        "large_formulas": 8701,
        "edge_cases": 3710,
    }
    for name, count in expected.items():
        assert checks[name]["checks"] == count
        assert checks[name]["failures"] == 0


def test_affine_constants_and_open_vs_infinite_boundaries():
    # Affine ring data: compare linear + constant accumulation for a witness.
    word = (1, 0, 0, 1)
    for rule in c.AFFINE_NONLINEAR_RULES:
        linear_rule = c.linear_part_rule(rule)
        for T in (0, 1, 2, 3, 5):
            for i in range(4):
                ring_aff = c.predict_slp_terms(
                    c.canonical_dyadic_from_word(word), rule, T, i, model="ring"
                )
                ring_lin = c.predict_slp_terms(
                    c.canonical_dyadic_from_word(word), linear_rule, T, i, model="ring"
                )
                assert ring_aff["bit"] == (
                    ring_lin["bit"]
                    ^ c.affine_accumulation(T, c.polynomial_terms(linear_rule))
                )
    # The open block with fixed zero boundary differs from the infinite line
    # for additive rules once a cone path can leave and re-enter the block.
    word = (1, 0, 0)
    slp = c.slp_from_word(word)
    differences = 0
    for rule in c.ADDITIVE_RULES:
        for T in (1, 2, 3):
            for i in (0, 2):
                a = c.predict_generic_cone(slp, rule, T, i, model="open")["bit"]
                b = c.predict_generic_cone(slp, rule, T, i, model="infinite")["bit"]
                differences += a != b
    assert differences > 0


def test_large_delta_fast_path_matches_exact_formulas_and_ratios():
    # Run one fresh huge instance not only relying on committed results.
    H = 80
    N = 1 << H
    seed_pos = 123456789
    T = (1 << 78) + (1 << 20) + 7
    slp = c.dyadic_delta(H, seed_pos)
    bits = c.slp_program_bits(slp)
    assert bits["reachable_nodes"] <= 2 * H + 3
    assert bits["program_bits"] < 20000
    assert bits["program_bits"] < N
    for rule in (60, 90, 102, 150, 170, 204, 240):
        for target in (seed_pos, (seed_pos + T) % N, 0, N - 1):
            fast = c.predict_dyadic(slp, rule, T, target, model="ring")
            formula = c.predict_delta_formula(
                rule, T, target, model="ring", N=N, seed_pos=seed_pos
            )
            assert fast["bit"] == formula["bit"]
            assert fast["node_evaluations"] <= bits["reachable_nodes"]
            assert fast["matrix_multiplications"] <= 2 * bits["reachable_nodes"]
            assert fast["transition_build_levels"] == H
            if rule in c.CLOSED_FORM_RULES:
                y = (target - seed_pos) % N
                if y > N // 2:
                    y -= N
                assert formula["bit"] == c.closed_form_elementary_infinite(rule, T, y)
    # Infinite-line canonical query for an out-of-support boundary target.
    fast_inf = c.predict_dyadic(slp, 90, T, seed_pos + T, model="infinite")
    formula_inf = c.predict_delta_formula(
        90, T, seed_pos + T, model="infinite", seed_pos=seed_pos
    )
    assert fast_inf["bit"] == formula_inf["bit"] == 1


def test_large_periodic_formula_fast_path_and_high_ring_bits():
    H = 64
    N = 1 << H
    pattern = (1, 0, 1, 1)
    slp = c.dyadic_periodic_pattern(H, pattern)
    bits = c.slp_program_bits(slp)
    assert c.is_canonical_dyadic(slp)
    assert bits["reachable_nodes"] < 200
    T = (1 << 100) + 123456789
    for rule in (60, 102, 150, 240, 255):
        for target in (0, 1, N - 1, 12345):
            fast = c.predict_dyadic(slp, rule, T, target, model="ring")
            formula = c.periodic_row_formula(pattern, rule, T, target)
            assert fast["bit"] == formula["bit"]
            if len(c.polynomial_terms(rule)) % 2 == 0 and (T >> H) != 0:
                assert fast["shortcut_zero"] is True
                expected_const = (
                    c.affine_accumulation(T, c.polynomial_terms(rule))
                    if c.rule_constant_term(rule)
                    else 0
                )
                assert fast["bit"] == expected_const
    # A non-dyadic ring width cannot use the dyadic fast path.
    non_dyadic = c.slp_periodic(3 * 32, (1, 0, 1))
    assert not c.is_canonical_dyadic(non_dyadic)
    try:
        c.predict_dyadic(non_dyadic, 90, 4, 0, model="ring")
        raise AssertionError("non-dyadic dyadic query should fail")
    except ValueError:
        pass


def test_caps_and_non_affine_rejection_are_explicit():
    # Term support cap is enforced deterministically.
    try:
        c.frobenius_terms((0, 1), (1 << 20) - 1, max_terms=1000)
        raise AssertionError("term cap not enforced")
    except c.ResourceLimitError:
        pass
    # Cone cap is enforced before deep recursion.
    try:
        c.predict_generic_cone(
            c.slp_from_word((1, 0, 1)), 90, 2000, 0, model="ring", max_cells=50
        )
        raise AssertionError("cone cap not enforced")
    except c.ResourceLimitError:
        pass
    # Nonlinear rules are rejected by affine-only algorithms.
    for r in (30, 110, 225, 1, 22):
        try:
            c.predict_dyadic(
                c.canonical_dyadic_from_word((1, 0, 1, 1)), r, 1, 0, model="ring"
            )
            raise AssertionError(f"rule {r} should not be affine")
        except c.NotAffineRuleError:
            pass


def test_examples_agreement_and_ratios_shape():
    data = ex.collect_examples()
    assert all(r["five_methods_agree"] for r in data["expansion_baseline_comparison"])
    assert all(r["agrees"] for r in data["large_delta_formula_rows"])
    assert all(
        r["infinite_line"]["agrees"] for r in data["large_delta_formula_rows"]
    )
    assert all(r["agrees"] for r in data["large_periodic_formula_rows"])
    assert all(r["agrees"] for r in data["non_dyadic_boundary_rows"])
    for row in data["large_delta_formula_rows"]:
        assert row["grammar_program_bits"] < row["expansion_row_bits"]
        assert row["fast_ops_to_expansion_rule_evals"]["numerator"] > 0
        assert row["program_bits_to_expansion_bits"]["denominator"] > 0
    # Genuine large-N/T reversal/compression check: program bits << row bits.
    big = data["large_delta_formula_rows"][-1]
    assert big["height"] == 128
    assert big["grammar_nodes"] <= 2 * 128 + 3
    assert big["grammar_program_bits"] < 20000
    assert big["expansion_row_bits"] == 1 << 128
    assert big["expansion_ring_simulation_rule_evals"] == (1 << 128) * big["time"]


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
    assert results["lane"] == "round7_slp_algorithms"
    assert results["checks"]["total"]["checks"] == 251647
    assert results["checks"]["total"]["failures"] == 0
    for name, block in results["checks"].items():
        if name == "total":
            continue
        assert block["failures"] == 0
    assert results["examples"]["rule_classification"]["affine_count"] == 16
    assert results["examples"]["rule_classification"]["additive_count"] == 8
    assert manifest["parameters"]["affine_rule_count"] == 16
    assert manifest["parameters"]["large_delta_max_height"] == 128
    # Result rows are deterministic under the committed run_all command.
    assert len(results["examples"]["large_delta_formula_rows"]) == 8
    assert len(results["examples"]["large_periodic_formula_rows"]) == 7
