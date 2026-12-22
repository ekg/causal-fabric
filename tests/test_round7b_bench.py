"""Tests for Round-7B lane 9: exact ECA compressed-query benchmark."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.round7b_bench import checks
from experiments.round7b_bench import core as c
from experiments.round7b_bench import examples as ex

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round7b_bench"

_PROFILE_CACHE = None


def _profiles():
    global _PROFILE_CACHE
    if _PROFILE_CACHE is None:
        _PROFILE_CACHE = checks.make_profiles(
            relation_t_cap=ex.RELATION_T_CAP, fold_t_max=ex.FOLD_T_MAX
        )
    return _PROFILE_CACHE


def _committed_results():
    return json.loads((LANE / "data/results.json").read_text())


def test_committed_results_and_manifest_reproduce_exactly():
    results_path = LANE / "data/results.json"
    manifest = json.loads((LANE / "manifest.json").read_text())
    digest = hashlib.sha256(results_path.read_bytes()).hexdigest()
    assert digest == manifest["results_sha256"]
    assert results_path.stat().st_size == manifest["results_bytes"]
    results = json.loads(results_path.read_text())
    assert results["lane"] == "round7b_bench"
    assert results["benchmark"]["case_count"] == 1440
    assert results["benchmark"]["output_mismatch_count"] == 0
    assert results["benchmark"]["algorithm_case_counts"] == {
        "affine_poly_query": 640,
        "cone_query": 1440,
        "direct_trivial_query": 320,
        "expanded_simulation": 1440,
        "finite_relation_query": 640,
        "fold_query": 240,
        "rule90_lucas_query": 40,
    }
    # Every committed bounded check reports zero failures.
    for name in (
        "affine_battery",
        "cone_battery",
        "relation_battery",
        "fold_battery",
        "rule90_battery",
        "counter_formulas",
    ):
        assert results["checks"][name]["failures"] == 0, name
    # Grammar table and selected classification recompute against committed rows.
    committed_grammars = {
        (row["size"], row["grammar_type"]): row for row in results["grammars"]["rows"]
    }
    for n in (16, 32):
        for gt in c.GRAMMAR_TYPES:
            fresh = c.grammar_metrics(gt, n, ex.LCG_SEED)
            assert fresh == committed_grammars[(n, gt)]
    committed_profiles = {row["rule"]: row for row in results["classification_rows"]}
    profiles = _profiles()
    fresh_profiles = {row["rule"]: row for row in ex.compact_profiles(profiles)}
    for rule in ex.SELECTED_RULES:
        assert fresh_profiles[rule] == committed_profiles[rule]
    # A canonical benchmark case recomputes exactly.
    case = next(
        row
        for row in results["benchmark"]["cases"]
        if row["rule"] == 90
        and row["n"] == 32
        and row["grammar_type"] == "alt_balanced"
        and row["t"] == 8
    )
    grammar = c.build_grammar("alt_balanced", 32, ex.LCG_SEED)
    profile = profiles[90]
    for name, committed in case["algorithms"].items():
        fresh = c.run_algorithm(name, grammar, profile, 32, 8, case["target"])
        assert c.compact_algorithm_record(fresh) == committed
    assert case["best_compressed_algorithm"] == "rule90_lucas_query"
    assert case["best_compressed_total_ops"] == 17
    assert case["expanded_total_ops"] == 1888


def test_slp_grammar_size_table_and_expansion():
    table = ex.grammar_table()
    assert table["sizes"] == [16, 32, 64, 128, 256]
    assert table["first_size_program_bits_below_explicit"] == {
        "alt_balanced": 128,
        "seed_balanced": 256,
        "lcg_balanced": None,
        "lcg_leftfold": None,
        "all_zero_balanced": 64,
        "all_one_balanced": 64,
    }
    rows = {(row["size"], row["grammar_type"]): row for row in table["rows"]}
    assert rows[(16, "alt_balanced")]["node_count"] == 6
    assert rows[(16, "alt_balanced")]["depth_nodes"] == 5
    assert rows[(16, "alt_balanced")]["program_bits"] == 46
    assert rows[(16, "lcg_leftfold")]["node_count"] == 17
    assert rows[(16, "lcg_leftfold")]["depth_nodes"] == 16
    assert rows[(16, "lcg_leftfold")]["program_bits"] == 196
    assert rows[(64, "all_zero_balanced")]["program_bits"] == 61
    assert rows[(128, "alt_balanced")]["program_bits"] == 88
    assert rows[(128, "alt_balanced")]["explicit_bits"] == 128
    assert rows[(256, "seed_balanced")]["program_bits"] == 200
    assert rows[(256, "lcg_balanced")]["program_bits"] == 1350
    assert rows[(256, "lcg_leftfold")]["program_bits"] == 5124
    for key, row in rows.items():
        assert row["all_nodes_reachable"] is True
        n = row["size"]
        assert row["derivation_node_visits"] == 2 * n - 1
        assert row["expanded_length"] == n
        assert row["node_count"] == row["reachable_node_count"]
    # Same LCG word, different grammar shape: identical expansion, different cost.
    g_bal = c.build_grammar("lcg_balanced", 16, ex.LCG_SEED)
    g_left = c.build_grammar("lcg_leftfold", 16, ex.LCG_SEED)
    row_bal, stats_bal = g_bal.expand_with_counts()
    row_left, stats_left = g_left.expand_with_counts()
    assert row_bal == row_left == c.lcg_bits(16, ex.LCG_SEED)
    assert g_bal.depth_nodes() == 5
    assert g_left.depth_nodes() == 16
    assert stats_bal["slp_node_visits"] == stats_left["slp_node_visits"] == 31
    bit_bal, visits_bal = g_bal.point_query(7)
    bit_left, visits_left = g_left.point_query(7)
    assert bit_bal == bit_left
    assert visits_bal < visits_left
    assert g_bal.program_bits()["program_bits"] < g_left.program_bits()["program_bits"]


def test_rule_classification_exact_and_window_certificates():
    profiles = _profiles()
    summary = checks.check_rule_classification(
        profiles,
        relation_t_cap=ex.RELATION_T_CAP,
        fold_t_max=ex.FOLD_T_MAX,
    )
    assert summary["affine_rules"] == [0, 15, 51, 60, 85, 90, 102, 105, 150, 153, 165, 170, 195, 204, 240, 255]
    assert summary["homogeneous_linear_rules"] == [0, 60, 90, 102, 150, 170, 204, 240]
    assert summary["affine_offset_rules"] == [15, 51, 85, 105, 153, 165, 195, 255]
    assert summary["direct_rules"] == [0, 15, 51, 85, 170, 204, 240, 255]
    assert summary["direct_constant_rules"] == [0, 255]
    assert summary["direct_single_input_rules"] == [15, 51, 85, 170, 204, 240]
    assert summary["fold_rules"] == [128, 136, 192, 238, 252, 254]
    assert summary["fold_rule_names"] == {
        "128": "and_all",
        "136": "and_right",
        "192": "and_left",
        "238": "or_right",
        "252": "or_left",
        "254": "or_all",
    }
    assert summary["fold_verification"]["total_windows_checked"] == 16368
    assert summary["fold_verification"]["failures"] == 0
    assert summary["nonlinear_rules_count"] == 240
    assert summary["finite_relation_search_cap_t"] == 5
    assert len(summary["finite_relation_rules"]) == 72
    assert len(summary["finite_relation_nonlinear_rules"]) == 64
    assert summary["nonlinear_with_certified_shortcut_count"] == 70
    assert summary["nonlinear_without_certified_shortcut_count"] == 170
    assert summary["finite_relation_window_checks"] == 8568
    assert 30 in summary["nonlinear_without_certified_shortcut"]
    assert 110 in summary["nonlinear_without_certified_shortcut"]
    assert 128 in summary["nonlinear_with_certified_shortcut"]
    assert 4 in summary["nonlinear_with_certified_shortcut"]
    # Independent spot checks of exhaustive window identities.
    assert c.verify_relation_windows(4, 2, 1, 0)["ok"] is True
    assert c.verify_relation_windows(2, 2, 1, 1)["ok"] is True
    assert c.verify_relation_windows(19, 4, 2, 0)["ok"] is True
    assert c.verify_relation_windows(30, 4, 2, 0)["ok"] is False
    fold_check = c.verify_fold_windows_for_rule(136, 5)
    assert fold_check is not None and fold_check["fold"] == "and_right"
    assert c.verify_fold_windows_for_rule(30, 5) is None


def test_query_algorithms_exact_outputs_and_counter_formulas():
    profiles = _profiles()
    # Small all-target grid using brute simulation as ground truth.
    grammars = {
        "alt_balanced": c.build_grammar("alt_balanced", 16, ex.LCG_SEED),
        "seed_balanced": c.build_grammar("seed_balanced", 16, ex.LCG_SEED),
        "lcg_leftfold": c.build_grammar("lcg_leftfold", 16, ex.LCG_SEED),
    }
    comparisons = 0
    expected_comparisons = 0
    for rule in ex.SELECTED_RULES:
        expected_comparisons += len(c.applicable_algorithms(profiles[rule])) * len(grammars) * 5 * 3
    for gt, grammar in grammars.items():
        row, _ = grammar.expand_with_counts()
        for rule in ex.SELECTED_RULES:
            profile = profiles[rule]
            rows = c.brute_rows(rule, row, 16)
            for t in (0, 1, 4, 8, 16):
                for target in (0, 7, 15):
                    expected = rows[t][target]
                    for name in c.applicable_algorithms(profile):
                        rec = c.run_algorithm(name, grammar, profile, 16, t, target)
                        comparisons += 1
                        assert rec["output"] == expected, (rule, gt, t, target, name)
    assert comparisons == expected_comparisons
    # Exact counter identities on representative cases.
    alt32 = c.build_grammar("alt_balanced", 32, ex.LCG_SEED)
    for t in range(0, 9):
        rec = c.cone_query(alt32, 30, 32, t, 13)
        assert rec["rule_evals"] == sum(min(32, 2 * r + 1) for r in range(t))
        assert rec["slp_point_queries"] == min(32, 2 * t + 1)
    exp = c.expanded_simulation_query(alt32, 30, 32, 8, 13)
    assert exp["rule_evals"] == 256
    assert exp["slp_node_visits"] == 63
    assert exp["expansion_leaf_writes"] == 32
    assert exp["memory"]["algorithm_state_bits"] == 64
    fold = c.fold_query(alt32, 136, 32, 8, 13, "and_right")
    assert fold["window_length"] == 9
    assert fold["slp_point_queries"] == 9
    assert fold["fold_ops"] == 8
    rel = c.finite_relation_query(
        alt32, 4, 32, 8, 13, profiles[4]["finite_relation"]
    )
    assert rel["reduced_time"] == 1
    alt32_row, _ = alt32.expand_with_counts()
    assert rel["output"] == c.brute_ring_value(4, alt32_row, 8, 13)
    lucas = c.rule90_lucas_query(alt32, 32, 8, 13)
    assert lucas["terms_enumerated"] == 2
    assert lucas["odd_positions"] == 2
    aff = c.affine_poly_query(alt32, 90, 32, 8, 13)
    assert aff["rule_evals"] == 0
    assert aff["support_weight"] == 2
    assert aff["output"] == lucas["output"]
    # Exact small battery subsets with zero failures.
    assert checks.check_affine_battery(4, 5)["failures"] == 0
    assert checks.check_cone_battery(3, (0, 1, 2, 3, 4))["failures"] == 0
    assert checks.check_relation_battery(profiles, 3, 6)["failures"] == 0
    assert checks.check_fold_battery(profiles, 4, 6)["failures"] == 0
    assert checks.check_rule90_battery(4, 6)["failures"] == 0
    counters = checks.check_counter_formulas()
    assert counters["failures"] == 0
    assert counters["rule90_checks"][8]["odd_positions"] == 0
    assert counters["rule90_checks"][8]["parity_cancelled_terms"] == 2
    # Committed full battery counts are larger and zero-failure.
    committed = _committed_results()["checks"]
    assert committed["affine_battery"]["query_comparisons"] == 34560
    assert committed["cone_battery"]["query_comparisons"] == 81920
    assert committed["relation_battery"]["query_comparisons"] == 50688
    assert committed["fold_battery"]["query_comparisons"] == 4224
    assert committed["rule90_battery"]["query_comparisons"] == 2112
    assert committed["rule90_battery"]["ring_n16_t8"]["support_weight"] == 0


def test_false_positives_reversals_and_claims_ledger():
    results = _committed_results()
    fp = results["false_positives"]
    assert fp["naive_homogeneous_linearity"]["affine_offset_false_positive_count"] == 8
    assert fp["naive_homogeneous_linearity"]["affine_offset_false_positives"] == [
        15, 51, 85, 105, 153, 165, 195, 255
    ]
    # Ring-collapse false positives: rule 30 and 110 vanish on N=3 at T=3.
    for entry in fp["small_ring_collapse"]:
        assert entry["n3_all_8_states_zero_at_t3"] is True
        assert entry["has_infinite_line_relation"] is False
        assert entry["has_fold"] is False
        assert entry["n6_nonzero_at_t3_witness"] is not None
    # Recompute the ring-collapse witness independently.
    states = [tuple((x >> i) & 1 for i in range(3)) for x in range(8)]
    for rule in (30, 110):
        assert all(c.brute_ring_value(rule, st, 3, 0) == 0 for st in states)
        assert all(c.brute_rows(rule, st, 3)[3] == (0, 0, 0) for st in states)
    assert fp["small_ring_relation_false_positives"]["n"] == 4
    assert fp["small_ring_relation_false_positives"]["false_positive_count"] == 138
    assert fp["small_ring_relation_false_positives"]["nonlinear_false_positive_count"] == 134
    assert "110" in fp["small_ring_relation_false_positives"]["selected_witnesses"]
    assert results["checks"]["ring_relation_n3"]["false_positive_count"] == 178
    assert results["checks"]["ring_relation_n3"]["nonlinear_false_positive_count"] == 170
    assert results["checks"]["ring_relation_n4"]["false_positive_count"] == 138
    assert results["checks"]["ring_relation_n4"]["nonlinear_false_positive_count"] == 134
    emp = fp["empirical_cone_threshold"]
    assert emp["candidate_count_all_rules"] == 256
    assert emp["nonlinear_false_positive_count"] == 170
    assert emp["nonlinear_true_positive_count"] == 70
    sep = fp["fixture_best_algorithm_separation"]
    # Exact cross-multiplication: structural max ratio < nonshortcut min ratio.
    assert (
        sep["max_certified_shortcut_ratio"]["num"]
        * sep["min_nonshortcut_ratio"]["den"]
        < sep["min_nonshortcut_ratio"]["num"]
        * sep["max_certified_shortcut_ratio"]["den"]
    )
    assert fp["uniform_row_witness"]["rules_with_zero_output_on_all_zero_row"] == 128
    # Grammar-shape reversals: generic cone wins on balanced but loses on
    # left-fold at N=16, T=16 for the listed rules; best compressed portolio
    # never loses in this finite selected grid.
    rev = results["reversal_summary"]
    assert rev["generic_cone_reversal_count"] == 8
    assert rev["best_compressed_loses_count"] == 0
    assert {row["rule"] for row in rev["generic_cone_reversals"]} == {
        15, 51, 60, 85, 90, 102, 136, 192
    }
    assert all(row["t"] == 16 and row["n"] == 16 for row in rev["generic_cone_reversals"])
    # Claims ledger parses and has required columns.
    with (LANE / "claims.tsv").open(newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        rows = list(reader)
        assert reader.fieldnames == [
            "id", "claim", "status", "evidence", "source", "assumptions",
            "strongest_objection", "owner", "round",
        ]
    assert len(rows) >= 8
    assert all(row["id"] and row["claim"] and row["status"] for row in rows)
    assert all(row["owner"] == "lane9" and row["round"] == "7B" for row in rows)
    assert len({row["id"] for row in rows}) == len(rows)
    notes = (LANE / "notes.md").read_text()
    assert "Lane 9" in notes and "Round 7B" in notes
    assert "170" in notes and "70" in notes
