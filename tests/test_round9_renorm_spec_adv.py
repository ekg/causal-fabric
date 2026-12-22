"""Tests for the Round-9 adversarial spec/convention audit lane."""
from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path

from experiments.round9_renorm_spec_adv import core

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round9_renorm_spec_adv"


@lru_cache(maxsize=1)
def results():
    return core.build_results()


def test_alpha_classes_and_independent_rank_formula():
    res = results()["additive_rank_audit"]
    assert res["alpha_class_sets"] == {
        "alpha_0": [0, 51, 204, 255],
        "alpha_1": [15, 60, 85, 102, 153, 170, 195, 240],
        "alpha_2": [90, 105, 150, 165],
    }
    assert res["grid"]["checks"] == 1440 and res["grid"]["failures"] == []
    assert res["coordinator_piecewise_agreement"]["checks"] == 1440
    assert res["coordinator_piecewise_agreement"]["failures"] == []
    assert res["extended_grid"]["checks"] == 640
    assert res["extended_grid"]["failures"] == []
    sig = res["signature_validation"]
    assert sig["class_count_checks"] == 144 and sig["class_count_failures"] == []
    assert sig["kernel_pair_checks"] == 1680 and sig["kernel_pair_failures"] == []
    assert res["affine_complement_invariance"]["checks"] == 96
    assert res["affine_complement_invariance"]["failures"] == []
    assert res["b_independence"]["checks"] == 90
    assert res["b_independence"]["failures"] == []

    # Direct edge values.
    assert core.closed_form_rank(1, 1, 1, 0) == 1  # w=1: min(1,2)=1
    assert core.closed_form_rank(1, 1, 4, 0) == 2  # T=0
    assert core.observability_rank(0, 1, 0, 4, 3) == 2  # alpha=0
    assert core.observability_rank(0, 1, 1, 5, 2) == 4  # one-sided T+2
    assert core.observability_rank(1, 0, 1, 5, 2) == 5  # two-sided min(w,6)
    assert core.direct_class_count(90, 3, 1) == 8
    assert core.direct_class_count(102, 2, 0) == 4
    assert core.direct_class_count(0, 4, 0) == 4


def test_edge_case_blocks_and_alternative_conventions():
    res = results()["additive_rank_audit"]
    for key, checks in (
        ("w1_all_rules_T0_to_6", 112),
        ("T0_all_rules_w1_to_6", 96),
        ("alpha0_all_T", 224),
        ("one_sided_w2_to_8", 392),
        ("two_sided_w2_to_8", 196),
    ):
        assert res["edge_cases"][key]["checks"] == checks
        assert res["edge_cases"][key]["failures"] == []

    alt = res["alternative_output_scans"]
    assert alt["next_edge_pair"]["checks"] == 480
    assert alt["next_edge_pair"]["mismatch_count"] == 224
    assert alt["left_edge"]["mismatch_count"] == 320
    assert alt["full_state"]["mismatch_count"] == 184

    bs = res["boundary_scans"]
    assert bs["clamped_dirichlet"]["mismatch_count"] == 192
    witness = bs["clamped_dirichlet"]["exact_witness"]
    assert witness["rule"] == 90 and witness["w"] == 4 and witness["T"] == 1
    assert witness["exact_rank"] == 2 and witness["formula_rank"] == 4
    # Exact explicit witness claimed by the additive lane.
    assert core.observability_rank(1, 0, 1, 4, 1, "current_edge_pair",
                                   "clamped_dirichlet") == 2
    assert bs["ring_declared_grid"]["checks"] == 2816
    assert bs["ring_declared_grid"]["mismatch_count"] == 0
    assert bs["reflecting_declared_grid"]["checks"] == 896
    assert bs["reflecting_declared_grid"]["mismatch_count"] == 0

    # Fixed-background and horizon reachability qualification witnesses.
    fb = res["fixed_background"]
    assert fb["all_rows_quotient_state_count"] == 4
    assert fb["fixed_initial_quotient_state_count"] == 1
    assert fb["differs"] is True
    rq = res["reachability_qualification"]
    assert rq["unbounded_reachable_states"] == [0, 15]
    assert rq["horizon_T0_reachable_states"] == [0]


def test_post_update_and_horizon_semantics():
    res = results()["additive_rank_audit"]
    table = {
        (row["w"], row["T"]): row
        for row in res["post_update_convention_table"]
    }
    assert table[(2, 0)]["additive_next_edge_q"] == 4
    assert table[(2, 0)]["bench_post_edges_q"] == 1
    assert table[(2, 0)]["differ"] is True
    assert table[(3, 1)]["additive_next_edge_q"] == 4
    assert table[(3, 1)]["bench_post_edges_q"] == 2
    assert table[(3, 1)]["differ"] is True
    assert core.post_edges_rank(1, 0, 1, 3, 0) == 0

    hs = res["horizon_semantics"]
    assert hs["checks"] == 144 and hs["failures"] == []
    by_h = {row["frame_h"]: row for row in hs["rule90_w3_table"]}
    assert by_h[1]["frame_q"] == 4 and by_h[1]["additive_T"] == 0
    assert by_h[2]["frame_q"] == 8 and by_h[2]["additive_T"] == 1
    assert core.frame_horizon_class_count(90, 3, 2) == 8


def test_w1_and_open_zero_conventions():
    res = results()["additive_rank_audit"]
    assert res["w1_output_convention_equivalence"]["checks"] == 48
    assert res["w1_output_convention_equivalence"]["failures"] == []
    assert res["open_zero_vs_open_port_rank"]["checks"] == 480
    assert res["open_zero_vs_open_port_rank"]["failures"] == []
    assert core.direct_class_count(0, 1, 0, output_fn=core.one_bit_w1_output) == 2


def test_compose_minimize_criterion_and_product_qualification():
    res = results()["compose_minimize_audit"]
    assert res["grid"]["checks"] == 6144 and res["grid"]["failures"] == []
    assert res["horizon_grid"]["checks"] == 2880
    assert res["horizon_grid"]["failures"] == []
    w = res["exact_witnesses"]
    r90 = w["rule90_w4_4_T1"]
    assert (r90["beta"], r90["local_product_state_bits"],
            r90["global_minimized_state_bits"], r90["compression_bits"],
            r90["strict_compression"]) == (4, 8, 4, 4, True)
    r102 = w["rule102_w2_2_T0"]
    assert (r102["beta"], r102["compression_bits"],
            r102["strict_compression"]) == (2, 2, True)
    assert w["rule90_w2_2_T2"]["strict_compression"] is False
    assert w["rule90_w4_4_T3"]["strict_compression"] is False
    assert w["rule90_w4_4_T3"]["beta"] == w["rule90_w4_4_T3"]["w"] == 8

    pv = res["product_vs_global"]
    assert pv["checks"] == 4 and pv["failures"] == []
    witness = {row["rule"]: row for row in pv["witnesses"]}
    r = witness[90]
    assert r["local_q"] == [8, 8]
    assert r["product_state_bits"] == 6 and r["global_state_bits"] == 4
    assert r["distinct_raw_global_behaviors"] == 16
    assert r["product_behaves_as_global_after_minimization"] is True


def test_temporal_blocking_and_cost_table():
    res = results()["temporal_blocking_audit"]
    assert res["rank_invariance_scan"]["checks"] == 768
    assert res["rank_invariance_scan"]["failures"] == []
    dw = res["dropped_intrablock_output_witness"]
    assert dw["rule"] == 102 and dw["w"] == 4 and dw["tau"] == 2
    assert dw["full_output_rank"] == 4
    assert dw["block_boundary_only_rank"] == 3
    rows = {row["tau"]: row for row in res["blocking_cost_table_rule90_w8_L8"]}
    assert rows[1]["q"] == 256 and rows[1]["rank"] == 8
    assert rows[2]["table_entries"] == 4096
    assert rows[2]["program_bits_table"] == 32768
    assert rows[2]["interface_bits_per_block"] == 8
    assert rows[2]["program_bits_local"] == 14
    assert rows[2]["clock_bits_explicit"] == 1
    assert rows[8]["table_entries"] == 256 * (4 ** 8)
    assert rows[8]["clock_bits_explicit"] == 3


def test_cost_convention_divergences_exact_witnesses():
    res = results()["cost_convention_audit"]
    r90 = res["rule90_w3_full_quotient"]
    assert r90["additive_style"]["program_bits_implied"] == 112
    assert r90["compose_style"]["program_bits_declared_dense_table"] == 112
    assert r90["bench_style"]["program_bits_table"] == 112
    assert r90["model_style"]["program_bits"] == 160
    assert r90["frame_style"]["program_bits"] == 160
    assert r90["compose_style"]["encoder_table_bits"] == 0
    assert r90["bench_style"]["encoder_table_bits"] == 24
    assert r90["nonlinear_style"]["encoder_table_bits"] == 24

    comp = res["rule90_w8_T1_compressed_quotient"]
    assert comp["compose_style"]["encoder_table_bits"] == 1024
    assert comp["bench_style"]["encoder_table_bits"] == 1024
    assert comp["natural_boundaries_style"]["encoder_bits_noncanonical_map"] == 64
    assert comp["natural_boundaries_style"]["encoder_bits_canonical"] == 0

    q1 = res["q1_one_state_table"]["divergence"]
    assert q1["transition_table_bits_additive_style"] == 4
    assert q1["transition_table_bits_compose_style"] == 0
    assert q1["output_entry_count_moore_vs_mealy"] == [1, 4]

    w1 = res["w1_rule0_T0_output_conventions"]["divergence"]
    assert w1["output_table_bits"]["additive_compose_natural"] == 2
    assert w1["output_table_bits"]["bench_declared_2bit_interface"] == 4
    assert w1["program_totals"]["model_style"] == 24
    assert w1["program_totals"]["frame_style"] == 16

    part = res["partition_state_bits_relation"]
    assert (part["state_bits_sum"], part["state_count_sum"],
            part["ceil_log2_state_count_sum"]) == (4, 8, 3)

    layered = res["layered_max_vs_sum"]
    assert layered["q_levels_by_horizon"] == [4, 16, 64]
    assert layered["model_layered_state_count_max"] == 64
    assert layered["nonlinear_layered_state_count_sum"] == 84
    assert layered["nonlinear_clock_bits"] == 2
    assert layered["model_explicit_phase_generator_state_bits"] == 1

    clocks = {row["T_or_tau"]: row for row in res["clock_convention_table"]}
    assert clocks[1]["model_explicit_phase_generator_bits"] == 0
    assert clocks[1]["compose_explicit_horizon_clock_bits"] == 1
    assert clocks[2]["model_explicit_phase_generator_bits"] == 1
    assert clocks[2]["nonlinear_layered_clock_bits"] == 2
    assert clocks[4]["diverges"] is True

    assert res["external_interface_counting"]["same_field_name_different_value"] is True
    pl = {row["w"]: row for row in res["program_bits_local_encoding"]["rows"]}
    assert pl[8]["horizon_value"] == 14 and pl[8]["compose_value"] == 11
    assert pl[1]["horizon_value"] == 10 and pl[1]["compose_value"] == 8
    bn = res["boundary_model_naming"]
    assert bn["model_lane"]["model_open_input_bits"] == 0
    assert bn["additive_lane"]["additive_open_input_bits"] == 2
    assert bn["rank_agreement_witness"]["open_port_rank"] == 3
    assert bn["rank_agreement_witness"]["open_zero_rank"] == 3


def test_verdict_ledger_and_h020_counterexample():
    res = results()
    ledger = res["verdict_ledger"]
    assert len(ledger) == 30
    counts = res["summary"]["verdict_counts"]
    assert counts == {"consistent": 14, "needs_qualification": 15,
                      "counterexample_found": 1}
    entry = {e["id"]: e for e in ledger}["SADV-25"]
    assert entry["verdict"] == "counterexample_found"
    w = entry["exact_witness"]
    assert w["rule"] == 90 and w["w"] == 8 and w["T_prev"] == 1 and w["T"] == 4
    assert w["r_w_prev_T_prev"] == 4 and w["r_w_T"] == 8
    assert w["two_times_local"] == 8
    assert w["alpha_times_T_minus_2Tprev"] == 4
    assert w["paraphrase_holds"] is False


def test_schema_audit_read_only():
    schema = results()["schema_audit"]
    summary = schema["summary"]
    assert schema["path_convention_ok"] is True
    assert summary["lanes"] == 10
    assert summary["results_sha256_all_match"] is True
    assert summary["source_sha256_all_match"] is True
    assert len(summary["claims_header_ok_lanes"]) == 9
    assert summary["lanes_missing_claims"] == ["round9_coord_horizon"]
    kinds = {(i["lane"], i["kind"]) for i in schema["issues"]}
    assert ("round9_coord_horizon", "missing_claims_tsv") in kinds
    assert ("round9_renorm_model", "manifest_lane_name_mismatch") in kinds
    assert ("round9_renorm_compose", "manifest_lane_name_mismatch") in kinds
    assert ("round9_renorm_additive",
            "owned_files_omitted_from_source_sha256") in kinds
    assert ("round9_renorm_geometry",
            "owned_files_omitted_from_source_sha256") in kinds
    assert ("round9_renorm_bench", "extra_file_hash_map_keys") in kinds
    assert ("multiple", "noncanonical_status_label_in_notes") in kinds
    assert summary["issues"] == 8


def test_cross_lane_values_and_our_manifest_claims():
    res = results()
    cross = res["cross_lane_value_checks"]
    assert cross["summary"]["mismatches"] == 0
    assert cross["summary"]["checks"] >= 100

    # Own manifest and committed results consistency.
    manifest = json.loads((LANE_DIR / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["results_file"] == "data/results.json"
    data_path = LANE_DIR / "data" / "results.json"
    assert hashlib.sha256(data_path.read_bytes()).hexdigest() == manifest["results_sha256"]
    committed = json.loads(data_path.read_text(encoding="utf-8"))
    assert committed == res

    src = manifest["source_sha256"]
    assert "tests/test_round9_renorm_spec_adv.py" in src
    for rel, expected in src.items():
        assert rel.startswith("experiments/") or rel.startswith("tests/")
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == expected

    # Own claims.tsv schema.
    lines = (LANE_DIR / "claims.tsv").read_text(encoding="utf-8").splitlines()
    assert lines[0].split("\t") == core.CLAIMS_HEADER
    assert len(lines) - 1 == 12
    for line in lines[1:]:
        cols = line.split("\t")
        assert len(cols) == 9
        assert cols[2] in core.VALID_STATUSES
        assert cols[7] == "round9-renorm-spec-adv"
        assert cols[8] == "9"
