"""Exact tests for Round 5B lane 5: contextual lower-bound hierarchy."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.r5b_lower_bounds.core import (
    boolean_hierarchy_row,
    contextual_profile,
    direct_residual_row_counts,
    equality_matrix,
    exhaustive_3x3_hierarchy_scan,
    full_pattern_partition_number,
    index_matrix,
    one_way_dcc_report,
    arbitrary_replacement_report,
    obdd_width_profile,
    rectangle_partition_number,
    streaming_memory_report,
    two_way_protocol_bounds,
)
from experiments.r5b_lower_bounds.linear_bounds import linear_hierarchy_report
from experiments.r5b_lower_bounds.partial_bounds import partial_separation_report
from experiments.r5b_lower_bounds.run_all import build_results
from experiments.r5b_lower_bounds.witnesses import (
    equality_machine,
    exhaustive_small_mealy_identity_scan,
    index_machine,
    named_communication_witnesses,
    open_loop_witness_report,
    shift_register_machine,
)


def _bits(q: int) -> int:
    return 0 if q <= 1 else (q - 1).bit_length()


def test_named_open_loop_identity_chain_and_separators():
    expected = [
        (equality_machine(3), 1, [3, 1], 2),
        (index_machine(2), 1, [4, 1], 2),
        (index_machine(3), 1, [8, 1], 3),
        (index_machine(4), 1, [16, 1], 4),
        (shift_register_machine(2), 3, [1, 2, 4, 1], 2),
    ]
    for machine, horizon, class_counts, bits in expected:
        profile = contextual_profile(machine, horizon)
        assert profile["class_counts"] == class_counts
        assert profile["persistent_bits"] == bits
        assert profile["transitions_well_defined"]
        assert direct_residual_row_counts(machine, horizon) == class_counts

        one_way = one_way_dcc_report(machine, horizon)
        assert one_way["persistent_bits"] == bits
        assert one_way["matches_contextual"]
        assert [item["bits"] for item in one_way["per_layer"]] == [
            _bits(c) for c in class_counts
        ]

        arb = arbitrary_replacement_report(machine, horizon)
        assert arb["counts_equal"] and arb["bits_equal"]
        assert arb["layered_residual_bits"] == bits

        obdd = obdd_width_profile(machine, horizon)
        assert obdd["width_profile"] == class_counts
        assert obdd["width_bits"] == bits
        assert obdd["matches_contextual"] and obdd["well_defined"]

        streaming = streaming_memory_report(machine, horizon)
        assert streaming["persistent_bits"] == bits
        assert streaming["layer_state_lower_bounds"] == class_counts

    expected_machine, horizon, _, _ = expected[0]
    report = open_loop_witness_report(
        expected_machine, horizon, include_separators=True
    )
    assert report["identity_chain_ok"]
    assert report["layer0_separators"]["all_separated"]
    assert report["layer0_separators"]["pair_count"] == 3


def test_exhaustive_small_mealy_identity_scan():
    scan = exhaustive_small_mealy_identity_scan()
    assert scan["total_checks"] == 768 + 216
    assert scan["total_failures"] == 0
    assert [family["machine_count"] for family in scan["families"]] == [768, 216]
    assert all(family["failure_count"] == 0 for family in scan["families"])


def test_exhaustive_3x3_boolean_hierarchy_scan():
    scan = exhaustive_3x3_hierarchy_scan()
    assert scan["total"] == 512
    assert scan["all_rank_bounds_le_Q"]
    assert scan["all_fooling_bounds_le_Q"]
    relations = scan["relations"]
    assert relations["rank_bound_gt_Q"] == 0
    assert relations["fooling_bound_gt_Q"] == 0
    assert relations["rank_bound_lt_Q"] > 0
    assert relations["fooling_bound_lt_Q"] > 0
    assert relations["partition_bound_gt_Q"] > 0
    assert relations["partition_bound_lt_Q"] == 0
    assert sum(scan["Q_histogram"].values()) == 512
    assert sum(scan["partition_histogram"].values()) == 512


def test_equality3_partition_and_two_way_exceed_contextual_bits():
    row = boolean_hierarchy_row(equality_matrix(3), include_partition_witness=True)
    assert row["distinct_rows_q"] == 3
    assert row["contextual_bits_Q"] == 2
    assert row["sign_rank"] == 3
    assert row["rank_bound_bits"] == 2
    assert row["max_fooling_size"] == 3
    assert row["fooling_bound_bits"] == 2
    assert row["rectangle_partition_number"] == 6
    assert row["rectangle_partition_bound_bits"] == 3
    assert row["partition_vs_Q"] == "+"

    matrix = equality_matrix(3)
    cells = set()
    for rect in row["partition"]["witness"]:
        vals = {
            matrix[i][j]
            for i in rect["rows"]
            for j in rect["cols"]
        }
        assert len(vals) == 1
        assert next(iter(vals)) == rect["value"]
        for i in rect["rows"]:
            for j in rect["cols"]:
                assert (i, j) not in cells
                cells.add((i, j))
    assert cells == {(i, j) for i in range(3) for j in range(3)}

    protocol = two_way_protocol_bounds("equality", 3)
    assert protocol["one_way_Alice_to_Bob_bits"] == 2
    assert protocol["two_way_upper_bits"] == 3
    assert protocol["two_way_partition_lower_bits"] == 3
    assert protocol["two_way_exact_bits"] == 3
    assert protocol["two_way_exact_bits"] > row["contextual_bits_Q"]


def test_index_family_hierarchy_and_two_way_less_than_contextual():
    for k in (2, 3, 4):
        row = boolean_hierarchy_row(index_matrix(k))
        assert row["distinct_rows_q"] == 1 << k
        assert row["contextual_bits_Q"] == k
        assert row["sign_rank"] == k
        assert row["rank_bound_bits"] == _bits(k)
        assert row["max_fooling_size"] == k
        assert row["fooling_bound_bits"] == _bits(k)
        assert row["rectangle_partition_number"] == 2 * k
        assert row["rectangle_partition_bound_bits"] == _bits(2 * k)

        certificate = full_pattern_partition_number(k)
        assert certificate["partition_number"] == 2 * k
        assert len(certificate["lower_bound_certificate"]) == 2 * k
        covered = set()
        for rect in certificate["explicit_rectangles"]:
            for x in rect["rows"]:
                for j in rect["cols"]:
                    assert (x, j) not in covered
                    covered.add((x, j))
        assert len(covered) == (1 << k) * k

        protocol = two_way_protocol_bounds("index", k)
        assert protocol["one_way_Alice_to_Bob_bits"] == k
        assert protocol["two_way_upper_bits"] == _bits(k) + 1
        assert protocol["two_way_partition_lower_bits"] == _bits(2 * k)
        assert protocol["two_way_exact_bits"] == _bits(k) + 1

    row4 = boolean_hierarchy_row(index_matrix(4))
    protocol4 = two_way_protocol_bounds("index", 4)
    assert row4["contextual_bits_Q"] == 4
    assert row4["rank_bound_bits"] == 2
    assert row4["fooling_bound_bits"] == 2
    assert row4["rectangle_partition_bound_bits"] == 3
    assert row4["rank_vs_Q"] == "-"
    assert row4["fooling_vs_Q"] == "-"
    assert row4["partition_vs_Q"] == "-"
    assert protocol4["two_way_exact_bits"] == 3
    assert protocol4["two_way_exact_bits"] < row4["contextual_bits_Q"]


def test_linear_hankel_equals_contextual_quotient_and_observability_is_upper_bound():
    report = linear_hierarchy_report()
    assert report["all_cases_all_ok"]
    assert report["all_hankel_equal_contextual"]

    fixture = report["canonical_swap_full_X0"]
    assert fixture["contextual_ranks"] == [2, 2, 1]
    assert fixture["class_counts"] == [4, 4, 2]
    assert fixture["persistent_bits"] == 2
    assert fixture["hankel_ranks"] == [2, 2, 1]
    assert fixture["observability_equals_contextual_bits"]
    assert fixture["class_counts"] == [
        1 << r for r in fixture["contextual_ranks"]
    ]

    zero_init = report["canonical_swap_zero_X0"]
    assert zero_init["contextual_ranks"] == [0, 1, 1]
    assert zero_init["persistent_bits"] == 1
    assert zero_init["hankel_ranks"] == [0, 1, 1]
    assert zero_init["ordinary_observability_rank"] == 2
    assert not zero_init["observability_equals_contextual_bits"]
    assert zero_init["observability_ge_contextual_bits"]

    strict = report["output_quotient_strict"]
    assert strict["contextual_ranks"] == [1, 1]
    assert strict["persistent_bits"] == 1
    assert strict["ordinary_observability_rank"] == 2
    assert strict["persistent_bits"] < strict["ordinary_observability_rank"]

    for T, bits in (("0", 1), ("1", 2), ("2", 3)):
        case = report["rule170_horizons"][T]
        assert case["persistent_bits"] == bits
        assert case["ordinary_observability_rank"] == 3
        assert case["observability_ge_contextual_bits"]
        assert case["observability_equals_contextual_bits"] == (T == "2")
        assert case["hankel_equals_contextual_ranks"]

    for rule, case in report["linear_rules_n3_sensor0_T2"].items():
        assert case["all_ok"]
        assert case["hankel_equals_contextual_ranks"]
        assert case["contextual_ranks"][0] == case["ordinary_observability_rank"]
        assert case["persistent_bits"] == case["ordinary_observability_rank"]


def test_static_tensor_log_rank_is_upper_bound_not_lower_bound():
    report = linear_hierarchy_report()
    delay = report["delay_chain_static_vs_memory"]
    for T, expected_static_log, expected_raw in (("2", 2, 4), ("3", 3, 8)):
        case = delay[T]
        assert case["persistent_bits"] == 1
        assert case["static_log2_tensor_rank"] == expected_static_log
        assert case["static_raw_tensor_rank"] == expected_raw
        assert case["memory_le_static_log_rank"]
        assert case["strict_gap"]
        assert case["hankel_ranks"] == case["contextual_rank_profile"]

    single_vs_two = report["ca_single_final_vs_two_time"]
    singular_rules = {0, 60, 90, 102, 150}
    for rule, case in single_vs_two.items():
        assert case["single_final_time_bits"] == case["matrix_rank_A"]
        assert case["static_log2_rank_equals_single_final_bits"]
        if int(rule) in singular_rules:
            assert case["two_time_bits"] == 3
            assert case["multitime_strictly_exceeds_static_log_rank"]
            assert case["matrix_rank_A"] < 3
        else:
            assert case["two_time_bits"] == 3
            assert not case["multitime_strictly_exceeds_static_log_rank"]
            assert case["matrix_rank_A"] == 3


def test_partial_separations_arbitrary_bits_below_quotient_bits():
    report = partial_separation_report()
    assert report["all_strict_separations"]
    hidden = report["two_state_hidden_output"]
    assert hidden["min_closed_cover_bits"] == 0
    assert hidden["min_quotient_of_region_bits"] == 1
    assert hidden["context_replacement_ok"]
    assert hidden["context_replacement_reachable_states"] == 1

    s3 = report["three_state_nonpartition_S3"]
    assert s3["min_closed_cover_states"] == 2
    assert s3["min_closed_cover_bits"] == 1
    assert s3["min_partition_quotient_states"] == 3
    assert s3["min_partition_quotient_bits"] == 2
    assert s3["min_quotient_of_region_states"] == 3
    assert s3["min_quotient_of_region_bits"] == 2
    assert s3["context_replacement_ok"]
    assert s3["context_replacement_reachable_states"] == 2
    assert s3["strict_cover_beats_partition"]

    rule6 = report["rule6_coupled_ring"]
    assert rule6["reachable_state_counts"] == [4, 4, 4]
    assert rule6["quotient_class_counts"] == [4, 3, 2]
    assert rule6["quotient_bits"] == 2
    assert rule6["coupled_replacement_class_counts"] == [2, 2, 2]
    assert rule6["coupled_replacement_bits"] == 1
    assert rule6["coupled_replacement_valid"]


def test_results_manifest_and_reproducible_build():
    lane_dir = ROOT / "experiments" / "r5b_lower_bounds"
    results_path = lane_dir / "results.json"
    manifest_path = lane_dir / "manifest.json"
    text = results_path.read_text()
    manifest = json.loads(manifest_path.read_text())
    assert manifest["results_sha256"] == hashlib.sha256(text.encode("utf-8")).hexdigest()
    built = json.dumps(build_results(), indent=2, sort_keys=True) + "\n"
    assert built == text
    assert json.loads(text)["named_communication_witnesses"]["equality_3"][
        "persistent_bits"
    ] == 2
