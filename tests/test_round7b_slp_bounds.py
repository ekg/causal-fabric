"""Tests for Round-7B lane 5: exact SLP query/evaluation bounds and CA cones."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.round7b_slp_bounds import checks as c
from experiments.round7b_slp_bounds import examples as ex

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round7b_slp_bounds"


def test_window_cover_bounds_and_chain_tightness():
    data = ex.doubling_window_examples(max_g=12, census_max_g=9)
    assert data["max_g"] == 12 and data["census_max_g"] == 9
    rows = {r["g"]: r for r in data["rows"]}
    for g in range(1, 10):
        row = rows[g]
        assert row["expanded_length"] == 2 ** (g - 1)
        assert row["depth"] == g
        assert row["point_all_equal_g"] is True
        assert row["self_similar"] is True
        assert row["sharing_aware_window_record_reads"] == g
        assert row["all_intervals_checked"] == row["expanded_length"] * (row["expanded_length"] + 1) // 2
        assert row["max_cover_matches_bound"] is True
        assert row["max_visits_matches_bound"] is True
        assert row["whole_string_visits"] == 1
        if g >= 3:
            assert row["internal_window_is_tight"] is True
            assert row["prefix_window_is_tight"] is True
            assert row["internal_window_visits"] == 4 * g - 7
            assert row["internal_window_cover"] == 2 * g - 4
            assert row["prefix_window_visits"] == 2 * g - 2
            assert row["prefix_window_cover"] == g - 1
    for g in (10, 11, 12):
        row = rows[12 if g == 12 else g]
        assert row["expanded_length"] == 2 ** (g - 1)
        assert row["depth"] == g
        assert row["self_similar"] is True
        assert row["whole_string_visits"] == 1
        assert row["bounds"]["max_visits"] == 4 * g - 7
        assert row["bounds"]["max_cover"] == 2 * g - 4

    res = c.check_window_cover_battery()
    assert res["failure_count"] == 0
    assert res["words_checked"] == 508
    assert res["intervals_checked"] == 11260
    assert res["chain_intervals_checked"] == 11050


def test_visit_sum_identity_and_named_grammars():
    res = c.check_visit_sum_identity_battery()
    assert res["failure_count"] == 0
    assert res["words_checked"] == 252
    assert res["queries_checked"] == 1284

    rows = {r["name"]: r for r in ex.visit_identity_examples()["rows"]}
    assert all(r["identity_holds"] for r in rows.values())
    d7 = rows["doubling_g7"]
    assert d7["g"] == 7 and d7["N"] == 64 and d7["depth"] == 7
    assert d7["sum_visits"] == 448 == d7["predicted_sum_visits"]
    assert d7["first_prefix_q_census_beats_independent_total_ops"] == 11
    d10 = rows["doubling_g10"]
    assert d10["sum_visits"] == 5120
    assert d10["first_prefix_q_census_beats_independent_total_ops"] == 53
    periodic = rows["periodic_01_32"]
    assert periodic["g"] == 7 and periodic["N"] == 32 and periodic["depth"] == 6
    assert periodic["sum_visits"] == 192
    assert periodic["first_prefix_q_census_beats_independent_total_ops"] == 7
    balanced = rows["balanced_random16"]
    assert balanced["g"] == 13 and balanced["depth"] == 5
    assert balanced["sum_visits"] == 80
    left = rows["left_fold_random16"]
    assert left["g"] == 17 and left["depth"] == 16
    assert left["sum_visits"] == 151  # n(n+3)/2 - 1 for n=16
    assert left["first_prefix_q_census_beats_independent_total_ops"] == 3


def test_exhaustive_small_slp_battery():
    res = c.check_exhaustive_slp_battery(max_g=6, window_max_g=6)
    assert res["failure_count"] == 0
    assert res["grammars_by_g"] == {
        "1": 2,
        "2": 2,
        "3": 8,
        "4": 44,
        "5": 368,
        "6": 4468,
    }
    assert res["total_grammars"] == 4892
    assert res["total_point_queries"] == 42478
    assert res["total_window_intervals"] == 231986


def test_window_strategy_census_and_artifact_witnesses():
    data = ex.window_strategy_examples()
    assert len(data["rows"]) == 25
    assert all(r["matches_expansion"] for r in data["rows"])
    rows = {(r["name"], r["start"], r["length"]): r for r in data["rows"]}
    b1 = rows[("balanced_random16", 0, 1)]
    assert b1["independent_point_total_ops"] == 6
    assert b1["window_occurrence_total_ops"] == 6
    assert b1["window_occurrence_beats_independent"] is False
    b4 = rows[("balanced_random16", 0, 4)]
    assert b4["window_cover_size"] == 1
    assert b4["window_decomp_visits"] == 3
    assert b4["window_occurrence_total_ops"] == 13
    assert b4["window_memoized_total_ops"] == 11
    assert b4["independent_point_total_ops"] == 24
    assert b4["window_occurrence_beats_independent"] is True
    l0 = rows[("left_fold_random16", 0, 4)]
    assert (l0["window_cover_size"], l0["window_decomp_visits"]) == (1, 13)
    assert l0["window_occurrence_total_ops"] == 23
    assert l0["window_memoized_total_ops"] == 21
    assert l0["independent_point_total_ops"] == 65
    l8 = rows[("left_fold_random16", 8, 4)]
    assert (l8["window_cover_size"], l8["window_decomp_visits"]) == (4, 12)
    assert l8["window_occurrence_total_ops"] == 16
    assert l8["window_memoized_total_ops"] == 16
    assert l8["independent_point_total_ops"] == 34
    p32 = rows[("periodic_01_32", 0, 32)]
    assert p32["window_cover_size"] == 1
    assert p32["window_decomp_visits"] == 1
    assert p32["window_occurrence_total_ops"] == 95
    assert p32["window_memoized_total_ops"] == 39
    assert p32["independent_point_total_ops"] == 224

    art = ex.artifact_witness_examples()
    pair = art["same_g_same_N_same_word_pair"]
    assert [r["g"] for r in pair] == [5, 5]
    assert [r["N"] for r in pair] == [4, 4]
    assert pair[0]["word"] == pair[1]["word"] == (0, 0, 0, 1)
    assert [r["depth"] for r in pair] == [3, 4]
    assert [r["max_visits"] for r in pair] == [3, 4]
    assert [r["sum_visits"] for r in pair] == [12, 13]
    shape = {r["label"]: r for r in art["shape_rows"]}
    assert shape["balanced_dyadic"]["g"] == 13
    assert shape["left_fold"]["g"] == 17
    assert shape["balanced_dyadic"]["depth"] == 5
    assert shape["left_fold"]["depth"] == 16
    assert shape["balanced_dyadic"]["max_visits"] == 5
    assert shape["left_fold"]["max_visits"] == 16
    chain = art["chain_canonical_vs_sharing"]
    assert chain["g"] == 9
    assert chain["canonical_cover_visits_internal_window"] == 29 == 4 * 9 - 7
    assert chain["sharing_aware_record_reads"] == 9
    res = c.check_artifact_witnesses()
    assert res["failure_count"] == 0
    assert res["pair_checked"] is True
    assert res["chain_factor_num"] == 29 and res["chain_factor_den"] == 9


def test_batch_cone_formula_and_tradeoffs():
    res = c.check_cone_batch_battery()
    assert res["failure_count"] == 0
    assert res["batch_cases"] == 3360
    assert res["noncontiguous_cases"] == 18

    data = ex.cone_batch_examples()
    assert data["ring_width"] == 32 and data["time"] == 8
    assert data["grammar_g"] == 7 and data["grammar_depth"] == 6
    assert data["first_q_batch_exceeds_explicit"] == 10
    rows = {r["q"]: r for r in data["q_rows"]}
    assert rows[1]["formula_rule_evals"] == 64
    assert rows[1]["formula_base_queries"] == 17
    assert rows[1]["batch_slp_visits"] == 102
    assert rows[1]["batch_total_work"] == 166
    assert rows[8]["formula_rule_evals"] == 120
    assert rows[8]["formula_base_queries"] == 24
    assert rows[8]["saved_rule_evals"] == 392
    assert rows[8]["batch_slp_visits"] == 144
    assert rows[8]["batch_total_work"] == 264
    assert rows[8]["batch_beats_explicit_expand"] is True
    assert rows[16]["formula_rule_evals"] == 184
    assert rows[16]["formula_base_queries"] == 32
    assert rows[16]["saved_rule_evals"] == 840
    assert rows[16]["batch_beats_explicit_expand"] is False
    assert rows[32]["formula_rule_evals"] == 256
    assert rows[32]["saved_rule_evals"] == 1792
    assert rows[1]["explicit_expand_and_simulate_ops"] == 295
    for row in data["q_rows"]:
        assert row["matches_formula"] is True
        assert row["matches_explicit"] is True
        assert row["saved_rule_evals"] == row["independent_rule_evals"] - row[
            "formula_rule_evals"
        ]
    assert all(r["matches_formula"] for r in data["wrap_rows"])


def test_additive_support_nilpotency_and_period():
    res = c.check_additive_support_battery()
    assert res["failure_count"] == 0
    assert res["query_rows_checked"] == 780
    assert res["target_checks"] == 3990

    data = ex.additive_support_examples()
    assert all(r["matches_explicit"] for r in data["rows"])
    ops = {r["N"]: r for r in data["operator_rows"]}
    for N in (2, 4, 8, 16):
        row = ops[N]
        assert row["rule90_matches_nilpotency_formula"] is True
        assert row["rule102_matches_nilpotency_formula"] is True
        assert row["rule150_matches_period_formula"] is True
        assert row["rule90_identity_at_half"] is True
        assert row["rule150_identity_at_period"] is True
    assert ops[2]["rule150_period"] == 1
    assert ops[4]["rule150_period"] == 2
    assert ops[8]["rule150_period"] == 4
    assert ops[16]["rule150_period"] == 8

    table = {
        (r["N"], r["rule"]): [x["support_size"] for x in data["rows"] if x["N"] == r["N"] and x["rule"] == r["rule"]]
        for r in data["rows"]
    }
    assert table[(8, 90)] == [1, 2, 2, 4, 0, 0, 0, 0, 0]
    assert table[(8, 102)] == [1, 2, 2, 4, 2, 4, 4, 8, 0]
    assert table[(8, 150)] == [1, 3, 3, 5, 1, 3, 3, 5, 1]
    assert table[(8, 170)] == [1] * 9
    assert table[(8, 204)] == [1] * 9
    assert table[(16, 90)][8:] == [0] * 9
    assert table[(16, 90)][:8] == [1, 2, 2, 4, 2, 4, 4, 8]
    assert table[(16, 150)][:9] == [1, 3, 3, 5, 3, 9, 5, 11, 1]
    assert table[(16, 102)][16] == 0

    r90 = [r for r in data["rows"] if r["N"] == 8 and r["rule"] == 90 and r["T"] == 4][0]
    assert r90["support_size"] == 0
    assert r90["raw_rule90_terms"] == 2
    assert r90["slp_visits"] == 0
    assert r90["result_bit"] == 0
    assert r90["generic_base_queries"] == 8


def test_bounded_nonlinear_dependency_and_and_or():
    data = ex.nonlinear_dependency_examples()
    rows = {(r["N"], r["rule"], r["T"]): r for r in data["rows"]}
    assert len(rows) == 24
    for N in (6, 8):
        for rule in (128, 254):
            for T in (1, 2, 3):
                row = rows[(N, rule, T)]
                assert row["all_cone_cells_essential"] is True
                assert row["min_essential"] == row["generic_cone_base_queries"]
        for T in (1, 2, 3):
            assert rows[(N, 30, T)]["all_cone_cells_essential"] is True
    w = rows[(8, 110, 3)]
    assert w["generic_cone_base_queries"] == 7
    assert w["min_essential"] == 6
    assert w["all_cone_cells_essential"] is False
    res = c.check_nonlinear_dependency_battery()
    assert res["failure_count"] == 0
    assert res["rule_time_rows"] == 24
    assert res["target_comparisons"] == 168
    assert res["and_or_formula_checks"] == 14592
    assert res["rule110_witness"]["essential_count"] == 6
    assert res["rule110_witness"]["generic_cone_base_queries"] == 7


def test_committed_results_and_manifest_reproduce_exactly():
    manifest = json.loads((LANE / "manifest.json").read_text())
    results_path = LANE / "data" / "results.json"
    raw = results_path.read_bytes()
    assert manifest["results_file"] == "results.json"
    assert manifest["results_bytes"] == len(raw)
    assert manifest["results_sha256"] == hashlib.sha256(raw).hexdigest()
    results = json.loads(raw)
    assert results["lane"] == "round7b_slp_bounds"
    for check_name in (
        "window_cover_battery",
        "visit_sum_identity_battery",
        "exhaustive_slp_battery",
        "cone_batch_battery",
        "additive_support_battery",
        "nonlinear_dependency_battery",
        "artifact_witnesses",
    ):
        assert results["checks"][check_name]["failure_count"] == 0
    assert results["checks"]["exhaustive_slp_battery"]["total_grammars"] == 4892
    assert results["checks"]["cone_batch_battery"]["batch_cases"] == 3360
    assert results["checks"]["additive_support_battery"]["target_checks"] == 3990
    assert results["examples"]["cone_batch"]["first_q_batch_exceeds_explicit"] == 10
    assert manifest["parameters"]["exhaustive_slp_max_g"] == 6
    assert manifest["parameters"]["cone_batch_time"] == 8
