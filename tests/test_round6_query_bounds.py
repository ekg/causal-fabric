"""Tests for Round-6 lane 6: grammar-compressed query bounds."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.round6_query_bounds import checks as c
from experiments.round6_query_bounds import examples as ex

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round6_query_bounds"


def test_slp_expansion_bounds_and_random_access_tightness():
    one = ex.doubling_1d_examples(12)
    two = ex.doubling_2d_examples(12)
    assert all(r["bound_tight"] for r in one["rows"])
    assert all(r["all_cells_visit_g"] for r in one["rows"])
    assert all(r["expansion_matches_all_ones"] for r in one["rows"])
    assert all(r["depth_nodes"] == r["g"] for r in one["rows"])
    assert all(r["node_count"] == r["g"] for r in one["rows"])
    assert all(r["min_query_visits"] == r["g"] for r in one["rows"])
    assert all(r["max_query_visits"] == r["g"] for r in one["rows"])
    last1 = one["rows"][-1]
    assert last1["g"] == 12
    assert last1["expanded_length"] == 2048 == 2 ** 11
    assert last1["program_bits"] == 129
    assert last1["explicit_bits"] == 2048
    assert last1["sum_query_visits"] == 24576

    assert all(r["bound_tight"] for r in two["rows"])
    assert all(r["all_cells_visit_g"] for r in two["rows"])
    assert all(r["expansion_matches_grid"] for r in two["rows"])
    assert all(r["all_one_cells"] for r in two["rows"])
    assert all(r["depth_nodes"] == r["g"] for r in two["rows"])
    last2 = two["rows"][-1]
    assert last2["g"] == 12
    assert last2["height"] == 64 and last2["width"] == 32
    assert last2["expanded_cells"] == 2048 == 2 ** 11
    assert last2["program_bits"] == 130
    assert last2["max_query_visits"] == 12
    assert last2["sum_query_visits"] == 24576
    assert (last2["height"], last2["width"]) == (64, 32)

    bounds = c.check_doubling_bounds()
    assert bounds["failure_count"] == 0
    assert bounds["chain_checks"] == 24
    assert bounds["opposite_answer_cells_checked"] == 127
    # Declared serialization first beats explicit bits at g=7 for both families.
    assert bounds["first_g_program_bits_below_explicit_1d"] == 7
    assert bounds["first_g_program_bits_below_explicit_2d"] == 7


def test_slp_query_and_2d_exact_batteries():
    res = c.check_slp_query_battery()
    assert res["failure_count"] == 0
    assert res["slp1_words_checked"] == 508
    assert res["slp1_queries_checked"] == 3076
    assert res["grids_checked"] == 7
    assert res["slp2_cells_checked"] == 74
    p = ex.periodic_word_examples()
    rows = {r["k"]: r for r in p["rows"]}
    assert rows[9]["node_count"] == 12
    assert rows[9]["expanded_length"] == 1024
    assert rows[9]["depth_nodes"] == 11
    assert rows[9]["max_query_visits"] == 11
    assert rows[9]["expansion_is_01_periodic"] is True
    assert rows[9]["program_bits"] == 121
    assert rows[9]["sum_query_visits"] == 11264
    assert rows[0]["program_bits"] > rows[0]["explicit_bits"]  # small-size overhead


def test_dfa_compressed_evaluation_exact_tradeoff_and_reversal():
    res = c.check_dfa_eval_battery()
    assert res["failure_count"] == 0
    assert res["automata"] == 5
    assert res["state_evaluations_checked"] == 840

    rows = ex.dfa_compressed_eval_examples()["rows"]
    alt_parity = [
        r for r in rows if r["family"] == "alt_01" and r["dfa"] == "parity"
    ]
    alt_mod3 = [
        r for r in rows if r["family"] == "alt_01" and r["dfa"] == "count_ones_mod_3"
    ]
    assert [r["full_map_beats_explicit_time"] for r in alt_parity[:4]] == [
        False,
        False,
        False,
        True,
    ]
    assert alt_parity[2]["slp_full_map_total_lookups"] == 10
    assert alt_parity[2]["explicit_steps"] == 8
    assert alt_parity[3]["slp_full_map_total_lookups"] == 12
    assert alt_parity[3]["explicit_steps"] == 16
    assert all(r["slp_full_map_equals_g_times_s"] for r in rows)
    assert all(r["root_map_all_states_verified"] for r in rows)
    assert all(r["memo_all_states_verified"] for r in rows)
    assert all(r["final_state_agrees"] for r in rows)
    # Larger state count pushes the first full-map win later.
    assert [r["full_map_beats_explicit_time"] for r in alt_mod3[:5]] == [
        False,
        False,
        False,
        False,
        True,
    ]
    assert alt_mod3[3]["slp_full_map_total_lookups"] == 18
    assert alt_mod3[3]["explicit_steps"] == 16
    assert alt_mod3[4]["slp_full_map_total_lookups"] == 21
    assert alt_mod3[4]["explicit_steps"] == 32
    assert alt_parity[-1]["slp_full_map_total_lookups"] == 24
    assert alt_parity[-1]["explicit_steps"] == 1024

    high = ex.dfa_compressed_eval_examples()["high_state_rows"]
    h64 = [r for r in high if r["dfa"] == "count_ones_mod_64" and r["expanded_length"] == 8][0]
    assert h64["node_count"] == 7
    assert h64["slp_full_map_total_lookups"] == 448  # 7 nodes * 64 states
    assert h64["explicit_steps"] == 8
    assert h64["full_map_beats_explicit_time"] is False
    assert h64["slp_full_map_stored_bits"] == 2688  # 448 * 6 bits
    assert h64["slp_memo_entries"] == 14
    assert h64["slp_memo_leaf_transitions"] == 7
    assert h64["root_map_all_states_verified"] is True
    assert h64["verify_scope"] == "all_states"

    win = [r for r in high if r["dfa"] == "count_ones_mod_64" and r["expanded_length"] == 1024][0]
    lose = [r for r in high if r["dfa"] == "count_ones_mod_128"][0]
    assert win["node_count"] == lose["node_count"] == 12
    assert win["slp_full_map_total_lookups"] == 768 < 1024
    assert win["full_map_beats_explicit_time"] is True
    assert lose["slp_full_map_total_lookups"] == 1536 > 1024
    assert lose["full_map_beats_explicit_time"] is False
    assert win["slp_full_map_stored_bits"] == 4608
    assert lose["slp_full_map_stored_bits"] == 10752
    assert lose["root_map_all_states_verified"] is None
    assert lose["root_map_start_state_verified"] is True


def test_obdd_width_residual_and_streaming_lower_bound():
    res = c.check_obdd_residual_battery()
    assert res["failure_count"] == 0
    assert res["cases"] == 20
    assert res["assignments_checked"] == 496
    data = ex.obdd_streaming_examples(8)
    rows = {r["dfa"]: r for r in data["rows"]}
    parity = rows["parity"]
    assert parity["bdd_widths_by_level"] == (1, 2, 2, 2, 2, 2, 2, 2)
    assert parity["residual_counts_by_prefix_length"] == (1, 2, 2, 2, 2, 2, 2, 2, 2)
    assert parity["max_residual_classes"] == 2
    assert parity["streaming_memory_bits_lower_bound"] == 1
    mod5 = rows["count_ones_mod_5"]
    assert mod5["bdd_widths_by_level"] == (1, 2, 3, 4, 5, 4, 3, 2)
    assert mod5["residual_counts_by_prefix_length"] == (1, 2, 3, 4, 5, 5, 4, 3, 2)
    assert mod5["max_residual_classes"] == 5 == mod5["s"]
    assert mod5["streaming_memory_bits_lower_bound"] == 3
    for row in data["rows"]:
        assert row["all_assignments_valid"] is True
        assert row["assignment_count"] == 256
        assert row["bdd_width_le_residual_each_level"] is True
        assert row["max_bdd_width_le_residual"] is True
        assert row["max_residual_le_dfa_states"] is True


def test_ca_spacetime_grammar_compression_and_negative_cases():
    data = ex.ca_spacetime_examples()
    assert data["ring_width"] == 32 and data["horizon"] == 64
    rows = {r["name"]: r for r in data["rows"]}
    assert rows["zero_rule0"]["node_count"] == 12
    assert rows["zero_rule0"]["program_bits"] == 130
    assert rows["rule90_single_seed"]["node_count"] == 47
    assert rows["rule90_single_seed"]["program_bits"] == 655
    assert rows["rule204_identity_pseudorandom"]["node_count"] == 36
    assert rows["rule204_identity_pseudorandom"]["program_bits"] == 501
    assert rows["rule90_pseudorandom"]["program_bits"] == 1946
    # Chaotic rules are not compressed by the dyadic grammar at this size.
    assert rows["rule30_pseudorandom"]["node_count"] == 309
    assert rows["rule30_pseudorandom"]["program_bits"] == 6168 > 2048
    assert rows["rule110_pseudorandom"]["program_bits"] == 4347 > 2048
    for row in data["rows"]:
        assert row["expanded_cells"] == 2048
        assert row["depth_nodes"] == 12
        assert row["max_query_visits"] == 12
        assert row["expansion_matches_simulation"] is True
    assert rows["rule90_single_seed"]["program_bits"] < rows["rule90_single_seed"]["explicit_bits"]
    assert rows["rule30_pseudorandom"]["program_bits"] > rows["rule30_pseudorandom"]["explicit_bits"]


def test_ca_cone_formula_shape_dependence_and_rule90_shortcut():
    res = c.check_ca_cone_battery()
    assert res["failure_count"] == 0
    assert res["cone_cases"] == 576
    assert res["shortcut_cases"] == 448
    data = ex.ca_cone_examples()
    cone_rows = {(r["rule"], r["t"]): r for r in data["cone_rows"]}
    for rule in (30, 90, 110, 150):
        for t in range(1, 9):
            row = cone_rows[(rule, t)]
            assert row["matches_explicit_simulation"] is True
            assert row["rule_evals"] == t * t
            assert row["rule_evals_match_formula"] is True
            assert row["base_queries"] == 2 * t + 1
            assert row["base_queries_match_formula"] is True
            assert row["full_explicit_simulation_rule_evals"] == 32 * t
    t8 = cone_rows[(30, 8)]
    assert t8["rule_evals"] == 64
    assert t8["base_queries"] == 17
    assert t8["slp_visits"] == 102
    assert t8["cone_total_work"] == 166
    assert t8["full_explicit_simulation_rule_evals"] == 256
    assert data["periodic_row_grammar"]["node_count"] == 7

    wrap = {r["t"]: r for r in data["wrap_rows"]}
    assert wrap[5]["rule_evals"] == 24 and wrap[5]["base_queries"] == 8
    assert wrap[6]["rule_evals"] == 32 and wrap[6]["base_queries"] == 8
    assert all(r["rule_evals_match_formula"] for r in data["wrap_rows"])
    assert all(r["base_queries_match_formula"] for r in data["wrap_rows"])
    assert all(r["matches_explicit_simulation"] for r in data["wrap_rows"])

    shape = {(r["grammar"], r["rule"]): r for r in data["grammar_shape_comparison"]}
    bal = shape[("balanced_dyadic", 30)]
    left = shape[("left_fold", 30)]
    assert bal["node_count"] == 13 and bal["depth_nodes"] == 5
    assert left["node_count"] == 17 and left["depth_nodes"] == 16
    assert bal["max_cell_visits"] == 5 and left["max_cell_visits"] == 16
    assert bal["cone_total_work"] == 61
    assert left["cone_total_work"] == 97
    assert bal["matches_explicit_simulation"] and left["matches_explicit_simulation"]

    shortcut = {r["t"]: r for r in data["rule90_shortcut_rows"]}
    assert shortcut[7]["terms"] == 8 == 2 ** shortcut[7]["popcount_t"]
    assert shortcut[7]["shortcut_total_work"] == 55
    assert shortcut[7]["generic_cone_total_work"] == 139
    assert shortcut[8]["terms"] == 2
    assert shortcut[8]["shortcut_total_work"] == 13
    assert shortcut[8]["generic_cone_total_work"] == 166
    for row in data["rule90_shortcut_rows"]:
        assert row["shortcut_matches_generic"] is True
        assert row["matches_explicit_simulation"] is True
    assert data["open_demo"]["node_count"] == 49
    assert data["open_demo"]["program_bits"] == 680
    assert data["open_demo"]["expanded_cells"] == 264
    assert data["open_demo"]["expansion_matches_simulation"] is True


def test_query_class_boundary_table_labels_and_scope():
    table = ex.query_class_boundaries()
    assert len(table) == 8
    assert c.check_boundary_table()["failure_count"] == 0
    classes = {row["query_class"]: row for row in table}
    assert "proved here" in classes["1D SLP point/random access"]["status"]
    assert "cited" in classes["membership in fixed deterministic linear language on SLP word"]["status"]
    assert "PSPACE-complete" in classes["membership in fixed deterministic linear language on SLP word"]["bound"]
    assert "cited" in classes["smallest grammar / 2D SLP size optimization"]["status"]
    assert "2D SLP" in classes["2D SLP cell query / fixed spacetime bitmap"]["query_class"]
    assert "Rule 90" in classes["CA point query at (t,i) from SLP-compressed initial ring row"]["conditions"]


def test_committed_results_and_manifest_reproduce_exactly():
    manifest = json.loads((LANE / "manifest.json").read_text())
    results_path = LANE / "data" / "results.json"
    raw = results_path.read_bytes()
    assert manifest["results_file"] == "results.json"
    assert manifest["results_bytes"] == len(raw)
    assert manifest["results_sha256"] == hashlib.sha256(raw).hexdigest()
    results = json.loads(raw)
    assert results["lane"] == "round6_query_bounds"
    assert results["checks"]["doubling_bounds"]["failure_count"] == 0
    assert results["checks"]["slp_query_battery"]["failure_count"] == 0
    assert results["checks"]["dfa_eval_battery"]["failure_count"] == 0
    assert results["checks"]["obdd_residual_battery"]["failure_count"] == 0
    assert results["checks"]["ca_cone_battery"]["failure_count"] == 0
    assert results["checks"]["boundary_table"]["failure_count"] == 0
    assert manifest["parameters"]["obdd_n"] == 8
    assert manifest["parameters"]["ca_spacetime_horizon"] == 64
