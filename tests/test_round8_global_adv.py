"""Tests for Round-8 lane X1 global adversarial red-team audit."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round8_global_adv import (
    claim_ingest,
    followup_audit,
    matrix,
    run_all,
    target_a_audit,
    target_b_audit,
    target_c_audit,
)

LANE_DIR = Path(__file__).resolve().parents[1] / "experiments" / "round8_global_adv"


# ---------------------------------------------------------------------------
# Track A
# ---------------------------------------------------------------------------


def test_target_a_additive_baseline_and_support_blowup():
    r = target_a_audit.additive_baseline_audit()
    assert r["linear_rules"] == [0, 60, 90, 102, 150, 170, 204, 240]
    assert len(r["affine_rules"]) == 16
    assert r["ring_formula"] == {"checks": 9072, "mismatches": []}
    assert r["wide_support_mismatches"] == []
    blowup = r["rule90_blowup"]
    assert len(blowup) == 10
    assert all(row["equals_T_plus_1"] and row["equals_2_pow_L"] for row in blowup)
    assert blowup[-1]["support"] == 1024 and blowup[-1]["binary_bits"] == 10
    # Rule 150 has collisions and exceeds T+1 at T=63 (85) and T=255 (341).
    assert [row["support"] for row in r["rule150_support"][:6]] == [3, 5, 11, 21, 43, 85]
    assert all(not row["equals_2_pow_popcount"] for row in r["rule150_support"])
    assert r["rule150_support"][7]["support"] == 341
    coll = {row["rule"]: row for row in r["ring_collisions_N8_T8"]}
    for rule in (0, 60, 90, 102):
        assert coll[rule]["is_zero_map"]
    for rule in (150, 170, 204, 240):
        assert coll[rule]["is_identity_map"]
    assert [row["min_nilpotence_exponent"] for row in r["rule90_nilpotence"]] == [1, 1, 2, 4, 8]
    huge = {(row["rule"], row["T_numeric"]): row for row in r["huge_binary_time_ring4"]}
    assert huge[(90, str(1 << 20))]["is_zero_map"]
    assert huge[(150, str(1 << 20))]["is_identity_map"]
    assert huge[(150, str((1 << 20) - 1))]["is_zero_map"] is False


def test_target_a_dyadic_scope_and_slp_accounting():
    r = target_a_audit.dyadic_scope_audit()
    small = r["smallest_nondyadic"]
    assert small["nodes"] == 3 and small["length"] == 3
    assert small["expanded"] == [1, 1, 1]
    assert small["scope"]["dyadic"] is False
    assert small["scope"]["first_unequal_split"] == {"node": 2, "left_length": 2, "right_length": 1}
    pow2 = r["unbalanced_power_of_two_length"]
    assert pow2["length"] == 4 and pow2["nodes"] == 5
    assert pow2["expanded"] == [1, 0, 0, 1]
    assert pow2["scope"]["root_length_power_of_two"] is True
    assert pow2["scope"]["dyadic"] is False
    assert all(c["matches"] for c in pow2["prediction_checks"])
    bb = r["balanced_builder_scope"]
    assert bb["dyadic_true_count"] == 276
    assert bb["dyadic_false_nonpow2_count"] == 232
    assert sum(row["sampled"] for row in bb["length_rows"]) == 508
    assert r["free_terminal_off_by_one"]["max_length_condition"] == 256
    assert r["free_terminal_off_by_one"]["canonical_max_length"] == 128
    assert r["unused_symbol_audit"]["total_symbols"] == 8
    assert r["unused_symbol_audit"]["reachable_symbols"] == 3
    assert r["unused_symbol_audit"]["length"] == 2
    assert r["unused_symbol_audit"]["tight"] is False
    rows = r["program_bits_rows"]
    assert [row["g"] for row in rows] == list(range(1, 11))
    assert all(row["is_tight_length"] and row["access_visits"] == row["g"] for row in rows)
    assert all(row["program_bits_exceeds_g"] for row in rows)
    assert rows[1]["program_bits"] == 10 and rows[7]["program_bits"] == 70
    chain = r["large_doubling_chain"]
    assert chain["g"] == 20 and chain["length"] == (1 << 19)
    assert chain["first_query_visits"] == 20 and chain["last_query_visits"] == 20
    assert chain["expansion_refused"] is True


def test_target_a_support_blowup_does_not_bound_query_cost():
    r = target_a_audit.support_vs_query_audit()
    pc = r["periodic_collapse"]
    assert pc["rules"] == [90, 150, 170, 110]
    assert pc["checks"] == 3360
    assert pc["mismatch_count"] == 0
    w = r["periodic_slp_witness"]
    assert (w["g"], w["N"], w["T"], w["T_binary_bits"]) == (10, 192, 63, 6)
    assert w["program_bits"]["program_bits"] == 98
    qrows = [row for row in w["queries"] if "index" in row]
    assert len(qrows) == 10 and all(row["matches"] for row in qrows)
    assert qrows[0]["wide_support"] == 64
    assert any(row["wide_support"] == 85 for row in qrows)
    agg = [row for row in w["queries"] if "all_cells_match_periodic_reduction" in row]
    assert len(agg) == 2 and all(row["all_cells_match_periodic_reduction"] for row in agg)
    assert agg[0]["preperiod"] == 0 and agg[0]["period"] == 1
    c = r["constant_row_witness"]
    assert (c["g"], c["N"], c["T"], c["wide_support_rule90"]) == (7, 64, 63, 64)
    assert c["direct_output_all_zero"] is True and c["query_zero_across_T"] is True


def test_target_a_boundary_models_and_encoding_traps():
    r = target_a_audit.boundary_encoding_audit()
    ob = r["open_boundary_naive_truncation"]
    assert ob["checks"] == 28560
    assert ob["full_cap_mismatch_count"] == 4602
    assert ob["first_counterexample"] == {
        "rule": 90,
        "N": 2,
        "T": 2,
        "row": [1, 0],
        "want": [1, 0],
        "got": [0, 0],
    }
    bm = r["boundary_model_difference"]
    assert bm["rule15_N1_T2_open"] == [1]
    assert bm["rule15_N1_T2_infinite_line"] == [0]
    assert bm["rule15_open_ne_infinite"] is True
    tb = r["three_boundary_witness_rule90_N2_T2"]
    assert tb["ring"] == [0, 0]
    assert tb["open_fixed_zero"] == [1, 0]
    assert tb["naive_truncated_frobenius"] == [0, 0]
    assert tb["ring_open_differ"] is True
    assert tb["open_infinite_equal"] is False
    te = r["binary_time_encoding"]
    assert te["T_binary_bits"] == 21 and te["unary_T_length"] == 1 << 20
    assert te["rule90_zero"] is True and te["rule150_identity"] is True
    assert te["rule90_width4_coeffs"] == [] and te["rule150_width4_coeffs"] == [0]
    ri = r["rule_as_input_toy"]
    assert ri["rule_table_bits"] == 8 and ri["rule_table_values"] == 256
    assert all(row["constant_for_T_ge_1"] for row in ri["constant_rule_rows"])


# ---------------------------------------------------------------------------
# Track B
# ---------------------------------------------------------------------------


def test_target_b_rule110_basics_orbit_and_ether():
    r = target_b_audit.rule110_basics_audit()
    assert r["truth_table"] == [0, 1, 1, 1, 0, 1, 1, 0]
    assert r["anf"] == [0, 1, 1, 1, 0, 0, 0, 1]
    assert r["degree"] == 3
    assert r["linear"] is False and r["affine"] is False
    assert r["left_permutive"] is False
    assert r["center_permutive"] is False
    assert r["right_permutive"] is False
    assert r["monotone"] is False
    assert r["zero_preserving"] is True and r["one_preserving"] is False
    assert r["orbit_110"] == [110, 124, 137, 193]
    assert r["orbit_30"] == [30, 86, 135, 149]
    assert r["orbits_disjoint"] is True
    assert r["group_rules"] == {"id": 110, "reflect": 124, "complement": 137, "reflect_complement": 193}
    assert r["conjugacy"]["checks"] == 960 and r["conjugacy"]["mismatch_count"] == 0
    e = r["ether"]
    assert (e["rule110_preperiod"], e["rule110_period"]) == (0, 7)
    assert (e["rule30_preperiod"], e["rule30_period"]) == (51, 1428)
    assert e["rule110_shift_one_step"] == 4
    assert e["state_space_bound"] == 16384 and e["both_within_bound"] is True


def test_target_b_periodic_collapse_and_slp_compression():
    r = target_b_audit.periodic_collapse_audit()
    pc = r["periodic_collapse"]
    assert pc["checks"] == 2160 and pc["mismatch_count"] == 0
    cycles = r["rule110_small_period_cycles"]
    assert [row["p"] for row in cycles] == [1, 2, 3, 4, 5, 6]
    assert all(row["within_bound"] for row in cycles)
    assert max(row["max_preperiod_plus_period"] for row in cycles) == 12
    eh = r["ether_huge_T"]
    assert eh["preperiod"] == 0 and eh["period"] == 7
    assert eh["T_binary_bits"] == 41 and eh["matches"] is True
    ps = r["periodic_slp_witness"]
    assert (ps["g"], ps["N"], ps["preperiod"], ps["period"]) == (13, 2048, 2, 1)
    assert ps["T_binary_bits"] == 21 and ps["matches"] is True
    bs = r["block_seed_slp_witness"]
    assert bs["g"] == 22 and bs["N"] == 3076
    assert bs["matches_expected_expansion"] is True
    assert bs["first_access"][1] == 13 and bs["last_access"][1] == 3


def test_target_b_ring_wrap_and_window_lemma():
    r = target_b_audit.boundary_wrap_audit()
    mw = r["minimal_wrap_counterexample"]
    assert mw == {
        "rule": 110,
        "N": 1,
        "T": 1,
        "row": [1],
        "ring": [0],
        "open_fixed_zero": [1],
        "infinite_zero_background": [1],
        "ring_differs": True,
    }
    counts = {(row["N"], row["T"]): row for row in r["ring_vs_boundary_counts"]}
    assert counts[(1, 1)]["ring_vs_line_differences"] == 1
    assert counts[(2, 1)]["ring_vs_line_differences"] == 2
    assert counts[(3, 2)]["ring_vs_line_differences"] == 6
    assert counts[(4, 4)]["ring_vs_line_differences"] == 14
    wl = r["window_lemma_no_wrap"]
    assert wl["checks"] == 3104 and wl["mismatch_count"] == 0


def test_target_b_hardness_model_uniformity_and_documentation_conflicts():
    r = target_b_audit.hardness_model_audit()
    assert r["cone_formula"]["checks"] == 56 and r["cone_formula"]["mismatches"] == []
    rows = {row["T"]: row for row in r["time_encoding_rows"]}
    assert rows["1048576"]["binary_bits"] == 21
    assert rows["1048576"]["unary_length"] == 1 << 20
    mrows = r["model_arithmetic_rows"]
    assert mrows[-1]["g"] == 10 and mrows[-1]["b_T"] == 20
    assert mrows[-1]["max_N"] == "512" and mrows[-1]["max_T"] == "1048576"
    u = r["uniformity_toy"]
    assert u["one_state_possible_traces_len2"] == [[0, 0], [1, 1]]
    assert u["layered_trace_len2"] == [0, 1]
    assert u["one_state_matches_layered"] is False
    assert u["two_layer_one_state_min_stationary_states"] == 2
    assert u["two_layer_one_state_min_stationary_bits"] == 1
    assert all(row["poly_in_n"] for row in r["h1_scaling_arithmetic"])
    assert [part["status"] for part in r["h1_parts_status"]] == [
        "unverified_by_X1",
        "unverified_by_X1",
        "unverified_by_X1",
    ]
    assert r["theorem_L_status"].startswith("implication proved")
    conflicts = r["documentation_conflicts"]
    assert len(conflicts) == 3
    topics = {c["topic"] for c in conflicts}
    assert any("M3" in t or "binary-T" in t for t in topics)
    assert any("H1" in t for t in topics)
    assert any("Clock" in t for t in topics)
    m3 = next(c for c in conflicts if "M3" in c["topic"])
    assert "PSPACE" in m3["audit_status"] or "unsupported" in m3["audit_status"]


def test_target_b_finite_ring_extrapolation_spatial_constancy():
    r = target_b_audit.finite_ring_extrapolation_audit()
    assert r["local_cone_T1_constant_rules"] == [0, 255]
    assert r["local_cone_T2_constant_rules"] == [0, 8, 64, 239, 253, 255]
    assert r["local_T2_count"] == 6
    rows = {row["N"]: row for row in r["ring_T2_rows"]}
    assert [n for n in sorted(rows)] == list(range(2, 9))
    assert rows[3]["rules_count"] == 64
    assert rows[4]["extras_over_local_six"] == [90, 128, 165, 254]
    assert rows[5]["extras_over_local_six"] == [128, 254]
    assert all(rows[n]["rules_count"] == 6 and rows[n]["extras_over_local_six"] == [] for n in (6, 7, 8))
    assert all(rows[n]["missing_from_local_six"] == [] for n in rows)
    assert r["unqualified_six_rule_claim_fails_small_rings"] is True
    assert r["holds_for_N_ge_6"] is True


# ---------------------------------------------------------------------------
# Track C
# ---------------------------------------------------------------------------


def test_target_c_clock_accounting_and_conventions():
    r = target_c_audit.clock_accounting_audit()
    assert [p["min_states"] for p in r["delay_chain_profiles"]] == [1, 1, 3, 3]
    assert [p["min_bits"] for p in r["delay_chain_profiles"]] == [0, 0, 2, 2]
    assert [p["min_states"] for p in r["initial_mode_profiles"]] == [1, 3]
    assert [p["min_bits"] for p in r["initial_mode_profiles"]] == [0, 2]
    assert r["one_state_replacement"]["valid_T2"] is True
    assert r["one_state_replacement"]["valid_T3"] is False
    crow = r["clock_source_rows"]
    assert [row["T"] for row in crow] == list(range(1, 9))
    assert [row["T"] for row in crow if row["bit_discrepancy"]] == [1, 2, 4, 8]
    assert all(row["acyclic_states"] == row["T"] + 1 and row["cyclic_states"] == row["T"] for row in crow)
    assert all(row["distinct_acyclic_enabled_sets"] == row["T"] + 1 for row in crow)
    assert all(
        row["acyclic_endpoint_quiescent"]
        and row["acyclic_trace_language_exact"]
        and row["cyclic_language_up_to_T_exact"]
        and row["holding_language_up_to_T_exact"]
        for row in crow
    )
    bc = r["bit_ceiling"]
    assert bc["discrepancy_pairs_count"] == 36
    assert bc["max_overhead"] == 1
    assert bc["first_discrepancy"] == {
        "q": 3,
        "T": 5,
        "joint_bits": 4,
        "separate_bits": 5,
        "overhead": 1,
    }
    splits = r["product_split_rows"]
    assert [row["min_product_ge_T"] for row in splits] == list(range(1, 9))
    assert [row["min_separate_bits_ge_T"] for row in splits] == [row["one_sided_bits"] for row in splits]
    assert splits[2]["splits_product_below_T"] == 3
    assert len(r["cost_vector_rows"]) == 8


def test_target_c_feedback_ambiguity_and_noncongruence_witnesses():
    r = target_c_audit.feedback_ambiguity_audit()
    hist = r["one_state_boolean_feedback"]["histogram"]
    assert hist == {"0": 2, "1": 12, "2": 2}
    ex = r["one_state_boolean_feedback"]["examples"]
    assert {e["f"] for e in ex["0"]} == {"id", "not"}
    assert all(not e["solutions"] for e in ex["0"])
    assert {e["f"] for e in ex["2"]} == {"id", "not"}
    assert all(len(e["solutions"]) == 2 for e in ex["2"])
    ts = r["two_state_boolean_feedback"]
    assert ts["machine_count"] == 256 and ts["pair_count"] == 65536
    assert ts["well_defined_all_state_pairs"] == 28672
    assert ts["some_state_pair_zero_solutions"] == 24064
    assert ts["some_state_pair_two_solutions"] == 24064
    assert ts["well_defined_from_initial_reachable"] == 40224
    assert ts["initial_reachable_zero_solutions"] == 12672
    assert ts["initial_reachable_two_solutions"] == 12640
    assert ts["max_output_fixed_points"] == 2
    hs = r["handshake"]
    assert hs["instantaneous_fixed_point_count"] == 2
    assert hs["instantaneous_fixed_points"] == [[0, 0], [1, 1]]
    assert hs["asynchronous_deadlock"] is True
    hid = r["hidden_output_feedback"]
    assert hid["open_loop_visible_identical"] is True
    assert hid["closed_loop_visible_traces"] == {"M1_z": [1, 1, 1, 1], "M2_z": [0, 0, 0, 0]}
    assert hid["closed_loop_traces_differ"] is True
    assert all(w["visible_trace"] == [0] * len(w["input_word"]) for w in r["open_loop_visible_words"])
    ir = r["input_restriction_feedback"]
    assert ir["open_loop_outputs_on_a"] == {"M1": [0], "M2": [0]}
    assert ir["traces_differ"] is True and ir["feedback_external_traces"]["M2"] == [0, 1, 1, 1]
    dc = r["free_dc_refinement_feedback"]
    assert dc["open_loop_replacement_compatible"] is True
    assert dc["closed_loop_traces_differ"] is True
    assert dc["closed_loop_observed_traces"]["R"] == ["None", 0, 0, 0]
    assert dc["closed_loop_observed_traces"]["R_prime"] == [1, 1, 1, 1]


def test_target_c_replacement_classes_s3_and_cost_vectors():
    r = target_c_audit.replacement_classes_audit()
    s3 = r["s3"]
    assert s3["compatible_pairs"] == [[0, 0], [0, 1], [0, 2], [1, 1], [2, 2]]
    assert s3["incompatible_pairs"] == [[1, 2]]
    assert s3["min_closed_cover_size"] == 2
    assert s3["min_closed_covers"] == [[[0, 1], [0, 2]]]
    assert s3["min_partition_quotient_size"] == 3
    assert s3["min_full_interface_quotient_size"] == 3
    assert all(not p["congruence"] for p in s3["partition_results"][:-1])
    assert s3["partition_results"][-1]["congruence"] is True
    rep = s3["replacement"]
    assert rep["valid"] is True and rep["reachable_states"] == 2 and rep["persistent_bits"] == 1
    assert rep["checks"] == 10 and rep["failures"] == []
    s3b = r["s3b_feedback"]
    assert s3b["cover_closed_on_both_inputs"] is True
    assert s3b["cover_blocks"] == [[0, 1], [0, 2]]
    assert s3b["from_initial_state_0"]["differ"] is True
    assert s3b["from_initial_state_0"]["R3b_observed_trace"] == ["DC"] * 4
    assert s3b["from_initial_state_0"]["T_observed_trace"] == [0, 1, 0, 1]
    q = r["quiescence_cost_witness"]
    assert q["partial_quiescent"]["entries"] == 0
    assert q["total_silent"]["entries"] == 2
    assert q["partial_quiescent"]["states"] == q["total_silent"]["states"] == 1
    assert q["partial_quiescent"]["bits"] == q["total_silent"]["bits"] == 0
    assert q["observed_trace_language_equal_at_all_finite_horizons"] is True
    assert len(r["chain_cost_vectors"]) == 6
    first = r["chain_cost_vectors"][0]
    assert first["layered_free_clock"] == {"max_q": 1, "bits": 0, "entries": 1}
    assert first["stationary_time_invariant"] == {"states": 1, "bits": 0, "entries": 1}


def test_target_c_partial_observation_quotient_congruence():
    r = target_c_audit.partial_observation_quotients_audit()
    assert r["machine_count"] == 260
    summaries = {row["obs_map"]: row for row in r["observation_summaries"]}
    ident = summaries["identity"]
    assert ident["machines"] == 260
    assert ident["equivalence_classes"] == 148
    assert ident["class_size_histogram"] == {"1": 144, "29": 4}
    assert ident["two_state_machines_reducing_to_one_state_behavior"] == 112
    assert ident["context_count"] == 260
    const = summaries["constant0"]
    assert const["equivalence_classes"] == 1
    assert const["two_state_machines_reducing_to_one_state_behavior"] == 256
    assert const["context_count"] == 18
    cfc = r["causal_feedback_congruence"]
    assert cfc["runs"] == 33782
    assert cfc["mismatch_count"] == 0
    assert cfc["mismatches"] == []


# ---------------------------------------------------------------------------
# Matrix, claims and reproduction
# ---------------------------------------------------------------------------


def test_pass_refute_matrix_fields_and_verdicts():
    results = run_all.build_results()
    mat = results["pass_refute_matrix"]
    assert len(mat) == 50
    ids = [row["id"] for row in mat]
    assert len(ids) == len(set(ids))
    assert all(row["verdict"] in matrix.VERDICTS for row in mat)
    for row in mat:
        for key in (
            "target",
            "claim",
            "verdict",
            "ledger_status",
            "strongest_objection",
            "minimal_witness",
            "evidence",
            "source_ref",
        ):
            assert isinstance(row[key], str) and row[key].strip(), (row["id"], key)
    assert all(row["target"] in {"A", "B", "C", "cross"} for row in mat)
    by_verdict: dict[str, set[str]] = {}
    for row in mat:
        by_verdict.setdefault(row["verdict"], set()).add(row["id"])
    assert by_verdict["pass"] == {
        "X1-A1",
        "X1-A2",
        "X1-A10",
        "X1-A13",
        "X1-B1",
        "X1-B10",
        "X1-B11",
        "X1-C1",
        "X1-C7",
        "X1-C10",
        "X1-C11",
        "X1-C12",
    }
    assert by_verdict["conditional"] == {"X1-A11", "X1-B3", "X1-B12", "X1-X5"}
    assert by_verdict["model-dependent"] == {"X1-A5", "X1-A9", "X1-C2", "X1-C15"}
    assert by_verdict["unverified"] == {"X1-B9", "X1-X1"}
    assert by_verdict["refute"] == {
        "X1-R0",
        "X1-A3",
        "X1-A4",
        "X1-A6",
        "X1-A7",
        "X1-A8",
        "X1-A12",
        "X1-A14",
        "X1-A15",
        "X1-A16",
        "X1-B2",
        "X1-B4",
        "X1-B5",
        "X1-B6",
        "X1-B7",
        "X1-B8",
        "X1-B13",
        "X1-C3",
        "X1-C4",
        "X1-C5",
        "X1-C6",
        "X1-C8",
        "X1-C9",
        "X1-C13",
        "X1-C14",
        "X1-X2",
        "X1-X3",
        "X1-X4",
    }
    assert sum(len(v) for v in by_verdict.values()) == 50


def test_claims_tsv_schema_and_status_labels():
    path = LANE_DIR / "claims.tsv"
    parsed = claim_ingest.parse_claims_tsv(path)
    header = parsed["header"]
    assert header == [
        "id",
        "claim",
        "status",
        "evidence",
        "source",
        "assumptions",
        "strongest_objection",
        "owner",
        "round",
    ]
    assert parsed["row_count"] >= 25
    allowed = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    ids = [row["id"] for row in parsed["rows"]]
    assert len(ids) == len(set(ids))
    for row in parsed["rows"]:
        assert row["status"] in allowed, row["id"]
        assert row["owner"] == "round8-x1-global-adv"
        assert row["round"] == "8"
        for key in ("claim", "evidence", "source", "assumptions", "strongest_objection"):
            assert row[key].strip(), (row["id"], key)


def test_claim_snapshot_reader_and_self_summary():
    own = claim_ingest.self_claims_summary(LANE_DIR)
    assert own["path"] == "experiments/round8_global_adv/claims.tsv"
    assert own["row_count"] >= 25
    assert own["header"][0] == "id"
    assert len(own["claim_ids"]) == own["row_count"]
    snap = claim_ingest.snapshot_round8_claims(LANE_DIR.parents[1])
    paths = {f["path"] for f in snap["files"]}
    assert "experiments/round8_global_adv/claims.tsv" in paths
    own_entries = [f for f in snap["files"] if f["path"] == "experiments/round8_global_adv/claims.tsv"]
    assert len(own_entries) == 1 and own_entries[0]["own_lane"] is True
    assert own_entries[0]["row_count"] == own["row_count"]
    assert snap["file_count"] == len(snap["files"])


def test_followup_a1_independent_theory_audit():
    r = followup_audit.audit_a1_theory()
    assert r["rule102_submask_formula"]["checks"] == 686
    assert r["rule102_submask_formula"]["mismatch_count"] == 0
    assert r["residue_selection_lemma"]["checks"] == 2212
    assert r["residue_selection_lemma"]["mismatch_count"] == 0
    assert r["mask_representations"]["checks"] == 168
    assert r["mask_representations"]["mismatch_count"] == 0
    assert r["mask_representations"]["max_mask_slp_nodes_H_le_3"] == 9
    gd = r["subset_sum_slp_gadget"]
    assert gd["mismatch_count"] == 0
    assert all(row["positions_ok"] and row["residues_ok"] for row in gd["rows"])
    w112 = next(row for row in gd["rows"] if row["weights"] == [1, 1, 2] and row["k"] == 3)
    assert w112["shifts"] == [1, 9, 18]
    assert w112["pads"] == [0, 7, 7]
    assert w112["length"] == 29 and w112["nodes"] == 11
    assert [p["exact_parity"] for p in w112["parities"]] == [1, 0, 0, 0, 1, 0, 0, 0]
    assert all(p["direct"] == p["exact_parity"] for p in w112["parities"])
    circ = r["circuit_linear_system_subset_sum"]
    assert circ["mismatch_count"] == 0
    counts = {row["name"]: (row["sat_count"], row["subset_count"]) for row in circ["rows"]}
    assert counts["NOT"] == (1, 1)
    assert counts["AND"] == (1, 1)
    assert counts["XOR"] == (2, 2)
    e2e = {row["name"]: row for row in r["end_to_end_reduction"]["rows"]}
    assert r["end_to_end_reduction"]["mismatch_count"] == 0
    assert e2e["NOT"]["N"] == 252294 and e2e["NOT"]["g"] == 68
    assert e2e["NOT"]["subset_target"] == "3280" and e2e["NOT"]["L"] == "16384"
    assert e2e["NOT"]["T_binary_bits"] == 19 and e2e["NOT"]["query_parity"] == 1
    assert e2e["NOT"]["positions_scanned"] == 16 and e2e["NOT"]["matches"] is True
    assert e2e["AND"]["matches"] is True and e2e["XOR"]["matches"] is True
    assert e2e["XOR"]["query_parity"] == 0
    assert all(not row["canonical_dyadic"] for row in e2e.values())
    assert r["shift_span_rank"]["checks"] == 14
    assert r["shift_span_rank"]["mismatch_count"] == 0
    assert r["noncanonical_gadget_counterexample"] == {
        "weights": [1, 2],
        "k": 2,
        "L": 4,
        "length": 4,
        "nodes": 3,
    }
    assert r["hard_instances_noncanonical"] is True
    nop = r["no_poly_algorithm_check"]
    assert nop["poly_algorithm_implied_by_a1_or_a3"] is False
    assert nop["mask_slp_alone_solves_two_slp_inner_product"] is False
    assert nop["a1_reduction_produces_non_canonical_slp"] is True
    assert nop["a3_hard_instances_trailing_ones_zero"] is True
    comp = r["comparison_with_a3"]
    assert comp["agreement_on_shared_claim"] is True
    assert comp["contradictions"] == []
    assert comp["a1_rules"] == [102, 60, 195]
    assert comp["a3_rules"] == [60, 90, 102, 195, 165, 153]
    assert "Rule102 residue query T=2^H-L, i=B" in comp["a1_reduction_gadgets"][0]


def test_followup_a3_independent_bounds_reduction():
    r = followup_audit.audit_a3_reduction()
    assert r["rule_identity"]["checks"] == 1290
    assert r["rule_identity"]["mismatch_count"] == 0
    assert r["cnf_gadget"]["checks"] == 7
    assert r["cnf_gadget"]["mismatch_count"] == 0
    assert all(row["no_carries"] and row["target_lt_B"] for row in r["cnf_gadget"]["rows"])
    slp = r["subset_sum_slp"]
    assert slp["query_mismatch_count"] == 0
    assert slp["boundary_mismatch_count"] == 0
    assert all(row["positions_match"] in (True, None) for row in slp["rows"])
    assert all(
        q["boundaries_agree"] in (True, None) for row in slp["rows"] for q in row["queries"]
    )
    # weights [1,2,4,8] finite witness
    row48 = next(x for x in slp["rows"] if x["weights"] == [1, 2, 4, 8])
    assert row48["N"] == 256 and row48["T"] == 240 and row48["nodes"] == 14
    assert all(q["predictions"]["60"] == q["predictions"]["90"] == q["predictions"]["102"] == q["direct_parity"] for q in row48["queries"])
    assert r["guess_verify_upper_bound"] == {"checks": 3, "mismatch_count": 0, "mismatches": []}
    assert r["affine_complements"]["checks"] == 1176
    assert r["affine_complements"]["mismatch_count"] == 0
    gap = r["canonical_dyadic_gap_witness"]
    assert gap["general_slp_nodes"] == 14
    assert gap["distinct_B_blocks"] == 16
    assert gap["aligned_blocks_total_distinct"] == 50
    assert gap["not_canonical_dyadic"] is True
    named = r["named_cnf_end_to_end"]
    assert named["N_binary_bits"] == 37 and named["N_is_power_of_two"] is True
    assert named["slp_nodes"] == 177 and named["target_t_lt_B"] is True
    assert named["cone_inside"] is True and named["T_trailing_ones"] == 0
    assert named["T_popcount"] == 14
    assert named["sat_parity"] == named["subset_sum_parity"] == 0
    assert all(v["bit"] == 0 and v["support"] == 16384 for v in named["predictions"].values())
    n1 = r["named_cnf_parity1"]
    assert n1["sat_parity"] == n1["subset_sum_parity"] == 1
    assert n1["N_binary_bits"] == 37 and n1["cone_inside"] is True
    assert all(v["bit"] == 1 for v in n1["predictions"].values())


def test_followup_b3_block_encoding_no_go_and_claim_gaps():
    r = followup_audit.audit_b3_blockca()
    assert r["block_encoding"]["checks"] == 1002
    assert r["block_encoding"]["mismatch_count"] == 0
    assert r["no_go"]["pairs"] == 12288
    assert r["no_go"]["mismatch_count"] == 0
    mc = r["model_counts"]
    assert mc["eca_256"] == 256
    assert mc["q3_rules"] == 3 ** 27
    assert mc["blockca2_rules"] == 4 ** 64
    assert mc["blockca3_rules"] == 8 ** 512
    assert mc["q3_12_bound"] == 3 ** 12
    assert mc["q4_16_bound"] == 4 ** 16
    assert mc["signature_gap"]["q3"] == 3 ** 27 - 3 ** 12
    assert mc["signature_gap"]["q4"] == 4 ** 64 - 4 ** 16
    assert r["table_sizes"]["checks"] == 11 and r["table_sizes"]["mismatch_count"] == 0
    r30 = r["rule30"]
    assert r30["identity_ok"] is True
    assert r30["left_permutive"] is True and r30["right_permutive"] is False
    assert [row["image_count"] for row in r30["image_counts"]] == [1, 3, 5, 11, 26, 52]
    assert [row["state_count"] for row in r30["image_counts"]] == [2, 4, 8, 16, 32, 64]
    gap = r["claim_gap_audit"]
    assert gap["explicit_circuit_q_values"] == [14, 30, 30, 64, 66]
    assert gap["explicit_block_widths"] == [4, 5, 5, 6, 7]
    assert gap["explicit_rules_are_fixed"] is False
    assert gap["concrete_fixed_utm_rule_materialized"] is False
    assert gap["fixed_block_rule_nonlinearity_proved"] is False
    assert gap["target_b_rule110_resolved"] is False
    assert gap["single_cell_binary_radius_one_resolved"] is False
    assert len(gap["h_utm_bundle"]) == 4


def test_followup_c1_c4_witnesses_and_scope_tensions():
    r = followup_audit.audit_c1_c4()
    w2 = r["w2_raw_feedback"]
    assert w2["matches_expected"] is True
    assert w2["traces"]["R1_raw_feedback"] == ["HIDDEN", "HIDDEN"]
    assert w2["traces"]["R2_raw_feedback"] == ["HIDDEN", "0"]
    assert w2["raw_feedback_separates"] is True
    assert w2["traces"]["R1_obs_respecting_feedback"] == w2["traces"]["R2_obs_respecting_feedback"] == ["HIDDEN", "HIDDEN"]
    w3 = r["w3_quotient_gap"]
    assert w3["one_state_tried"] == 9 and w3["one_state_hits"] == 0
    assert w3["m2_matches_profile"] is True
    assert w3["full_raw_quotient_classes"] == 3
    assert w3["c_arb_states"] == 2 and w3["c_quot_states"] == 3 and w3["strict_gap"] is True
    c4 = r["c4_observed_language_counterexample"]
    assert c4["rp1_obs_h2"] == c4["rp2_obs_h2"] == [[], ["V"]]
    assert c4["open_observed_languages_equal"] is True
    assert c4["product_languages_differ"] is True
    assert c4["rp1_lacks_PV_and_VP"] is True
    assert c4["rp2_has_PV_and_VP"] is True
    assert ["P", "V"] in c4["product_rp2_rq_obs_h2"]
    assert ["V", "P"] in c4["product_rp2_rq_obs_h2"]
    phase = r["c4_phase_observation_dependence"]
    assert phase["full_observation_layered_residual_counts"] == [1, 2, 1]
    assert phase["constant_observation_layered_residual_counts"] == [1, 1, 1]
    assert phase["full_q"] == 2 and phase["constant_q"] == 1
    assert phase["observation_dependent"] is True
    assert len(r["c1_clock_table"]) == 4
    assert r["c1_clock_table"][1] == {
        "T": 2,
        "stationary_states": 2,
        "stationary_bits": 1,
        "stationary_entries": 2,
        "modular_states": 4,
        "modular_bits": 2,
        "modular_entries": 4,
        "joint_states": 3,
        "joint_entries": 2,
        "acyclic_clock_states": 3,
        "acyclic_clock_bits": 2,
        "cyclic_clock_states": 2,
        "cyclic_clock_bits": 1,
    }
    hz = r["c4_horizon_cycle_reuse"]
    assert hz["chain_h2_language"] == hz["one_state_loop_h2_language"] == [[], ["O"], ["O", "O"]]
    assert hz["h2_match"] is True
    assert hz["h3_match"] is False
    assert len(r["c1_c4_contradictions"]) == 6
    topics = {c["topic"] for c in r["c1_c4_contradictions"]}
    assert "partial-observation equality notion" in topics
    assert "phase-clock lower bound q" in topics


def test_run_all_reproduces_committed_results_and_manifest():
    results = run_all.build_results()
    run_all.validate(results)
    assert results["lane"] == "round8_global_adv" and results["round"] == 8
    assert results["scope"]["exact_arithmetic_only"] is True
    committed = json.loads((LANE_DIR / "results.json").read_text())
    assert results == committed
    manifest = json.loads((LANE_DIR / "manifest.json").read_text())
    assert manifest["lane"] == "round8_global_adv" and manifest["round"] == 8
    assert manifest["validation"] == "passed"
    assert manifest["results_sha256"] == hashlib.sha256((LANE_DIR / "results.json").read_bytes()).hexdigest()
    for name, digest in manifest["source_sha256"].items():
        assert digest == hashlib.sha256((LANE_DIR / name).read_bytes()).hexdigest(), name
    assert manifest["source_sha256"].keys() == set(run_all.SOURCE_FILES)
