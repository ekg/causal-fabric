"""Tests for lane 8, Experiment D (replacement under composition)."""

from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.composition import coarse_grain as cg
from experiments.composition import exact_tensor as et
from experiments.composition import witness_search as ws


ROOT = Path(__file__).resolve().parents[1]


def test_seed_checks_still_pass():
    result = subprocess.run(
        [sys.executable, str(ROOT / "seed.py")],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "All seed checks passed." in result.stdout


def test_calibration_graph_summary_and_g():
    rows = ws.calibration_graph_table()
    assert rows["90"]["party_cut_summary"] == rows["102"]["party_cut_summary"]
    assert rows["90"]["party_cut_summary"] == rows["170"]["party_cut_summary"]
    for rule in ("90", "102", "170"):
        for sig in rows[rule]["party_cut_summary"]:
            assert sig["rank"] == 4
            assert sig["norm2"] == 8
            assert sig["gram_charpoly"] == ["1", "-8", "24", "-32", "16"]
        assert rows[rule]["s_bits"] == [2, 2, 2]
    assert rows["90"]["g"] == 2
    assert rows["102"]["g"] == 0
    assert rows["170"]["g"] == 0


def test_support4_frame_witness_and_interface_map():
    frame = ws.local_frame_witness()
    assert frame["summary_T1"] == frame["summary_T2"]
    assert frame["local_map_scaled_equality"] is True
    for sig in frame["summary_T1"]:
        assert sig["rank"] == 2
        assert sig["norm2"] == 4
        assert sig["gram_charpoly"] == ["1", "-4", "3"]

    parity_cmp = ws.gluing_comparison(
        frame["amplitudes_T1"], frame["amplitudes_T2"], "parity"
    )
    assert parity_cmp["A"]["same"] and parity_cmp["B"]["same"]
    assert parity_cmp["D"]["same"] is False
    assert parity_cmp["D"]["T1"]["gram_charpoly"] == ["1", "-8", "12"]
    assert parity_cmp["D"]["T2"]["gram_charpoly"] == ["1", "-8", "16"]
    assert parity_cmp["AD"]["same"] is False

    copy_cmp = ws.gluing_comparison(
        frame["amplitudes_T1"], frame["amplitudes_T2"], "copy"
    )
    assert all(row["same"] for row in copy_cmp.values())

    correction = ws.interface_map_correction()
    assert correction["corrected_composite_equals_local_A_image"] is True
    assert correction["corrected_C_matrix"] == [
        [Fraction(1, 2), Fraction(1, 2)],
        [Fraction(-1, 2), Fraction(1, 2)],
    ]


def test_minimal_slocc_collision_search():
    groups = ws.group_collisions((0, 1, 2))
    assert len(groups) == 745
    assert sum(1 for members in groups.values() if len(members) > 1) == 744
    best = ws.minimal_slocc_collision(groups)
    key, amps_a, amps_b, sig, type_a, type_b = best
    assert key[0] == 10  # total support 5 + 5
    assert key[1] == 12  # total L1 amplitude 6 + 6
    assert key[2] == 2
    assert {type_a, type_b} == {"W", "GHZ"}
    pair = {amps_a, amps_b}
    assert pair == {(0, 0, 1, 1, 1, 1, 0, 2), (0, 1, 1, 0, 1, 0, 2, 1)}
    assert et.tangle_raw_amplitudes((0, 0, 1, 1, 1, 1, 0, 2)) == 0
    assert et.tangle_raw_amplitudes((0, 1, 1, 0, 1, 0, 2, 1)) == 32
    assert et.tangle_normalized_amplitudes((0, 0, 1, 1, 1, 1, 0, 2)) == Fraction(0)
    assert et.tangle_normalized_amplitudes((0, 1, 1, 0, 1, 0, 2, 1)) == Fraction(1, 2)
    assert et.slocc_class3_amplitudes((0, 0, 1, 1, 1, 1, 0, 2)) == "W"
    assert et.slocc_class3_amplitudes((0, 1, 1, 0, 1, 0, 2, 1)) == "GHZ"
    assert ws.summary_table((0, 0, 1, 1, 1, 1, 0, 2)) == ws.summary_table(
        (0, 1, 1, 0, 1, 0, 2, 1)
    )


def test_nonlu_witness_gluing_and_boundary_control():
    t1 = (0, 0, 1, 1, 1, 1, 0, 2)
    t2 = (0, 1, 1, 0, 1, 0, 2, 1)
    parity = ws.gluing_comparison(t1, t2, "parity")
    for cut in ("A", "B", "D", "E", "AB"):
        assert parity[cut]["same"] is True
    assert parity["AD"]["same"] is False
    assert parity["AD"]["T1"]["rank"] == 3
    assert parity["AD"]["T2"]["rank"] == 4
    assert parity["AD"]["T1"]["gram_charpoly"] == ["1", "-16", "64", "-64", "0"]
    assert parity["AD"]["T2"]["gram_charpoly"] == ["1", "-16", "56", "-64", "16"]
    copy = ws.gluing_comparison(t1, t2, "copy")
    assert all(row["same"] for row in copy.values())


def test_rule90_exact_quotient_and_cost_accounting():
    quotients = cg.collect_ring_quotients(90, steps=1, observable="parity")
    by_c = {}
    for q in quotients:
        by_c[q["classes"]] = by_c.get(q["classes"], 0) + 1
    assert by_c == {2: 1, 3: 7, 4: 13, 5: 19, 6: 13, 7: 6}
    parity_q = [q for q in quotients if q["classes"] == 2][0]
    assert parity_q["partition"] == (0, 1, 1, 0, 1, 0, 0, 1)
    assert parity_q["g_map"] == (0, 0)
    assert parity_q["h_map"] == (0, 1)
    for x, fx in enumerate(parity_q["f_map"]):
        assert parity_q["partition"][fx] == parity_q["g_map"][parity_q["partition"][x]]
    cost2 = parity_q["cost"]
    assert cost2["quotient_state_bits"] == 1
    assert cost2["full_table_bits"] == 32
    assert cost2["quotient_total_bits"] == 12
    assert cost2["g_table_bits"] == 2
    assert cost2["encoder_p_bits"] == 8
    assert cost2["decoder_h_bits"] == 2
    assert cost2["cheaper_total_bits"] is True
    c5 = [q for q in quotients if q["classes"] == 5][0]
    cost5 = c5["cost"]
    assert cost5["quotient_state_bits"] == 3
    assert cost5["quotient_total_bits"] == 44
    assert cost5["full_table_bits"] == 32
    assert cost5["cheaper_total_bits"] is False
    assert cost5["cheaper_state_bits"] is False


def test_ring_all_rules_selected_exact_counts():
    rules = [0, 30, 45, 54, 60, 90, 102, 105, 110, 150, 165, 170, 184, 195, 204, 240, 255]
    results = cg.search_ring_all_rules(rules=rules, steps=(1, 2))
    assert results["90:1"]["parity"]["proper_exact_count"] == 59
    assert results["90:1"]["parity"]["minimum_image_size"] == 2
    assert results["90:2"] == results["90:1"]
    assert results["45:1"]["parity"]["minimum_image_size"] == 4
    assert results["30:1"]["parity"]["counts_by_image_size"] == {
        "4": 1,
        "5": 3,
        "6": 4,
        "7": 3,
    }
    assert results["90:1"]["site0"]["proper_exact_count"] == 8
    assert results["30:1"]["site0"]["proper_exact_count"] == 1
    assert results["30:1"]["site0"]["minimum_image_size"] == 7
    assert results["204:1"]["parity"]["proper_exact_count"] == 224


def test_open_block_interface_exhaustive_selected():
    expected = {
        90: {"traces+final": (0, None), "traces": (0, None), "final": (15, 4)},
        0: {"traces+final": (15, 4), "traces": (15, 4), "final": (4138, 2)},
        18: {"traces+final": (1, 7), "traces": (1, 7), "final": (1, 7)},
        204: {"traces+final": (0, None), "traces": (15, 4), "final": (0, None)},
        255: {"traces+final": (15, 4), "traces": (15, 4), "final": (4138, 2)},
        30: {"traces+final": (0, None), "traces": (0, None), "final": (0, None)},
        45: {"traces+final": (0, None), "traces": (0, None), "final": (0, None)},
        110: {"traces+final": (0, None), "traces": (0, None), "final": (0, None)},
    }
    for rule, variants in expected.items():
        for variant, (count, min_c) in variants.items():
            good = cg.search_block_quotients(rule, w=3, h=1, variant=variant)
            assert len(good) == count, (rule, variant, len(good), count)
            assert min((cg.image_size(p) for p in good), default=None) == min_c
    # Explicit failure witness for the c=2 ring parity quotient in rule 90.
    behavior, streams = cg.open_block_behavior(90, w=3, h=1)
    # x=0 (000) and x=6 (110 in little-endian -> bits (0,1,1)) are both even parity.
    assert cg.observable_tuple("parity")[0] == cg.observable_tuple("parity")[6] == 0
    # Find the (L,R) stream index (0,0).
    ui = streams.index(((0, 0),))
    rec0 = behavior[(0, ui)]
    rec6 = behavior[(6, ui)]
    assert (rec0["traces_l"], rec0["traces_r"]) != (rec6["traces_l"], rec6["traces_r"])


def test_approximate_observable_reports():
    r45 = cg.approximate_observable_report(45, "parity", max_horizon=8)
    assert r45["pointwise_exact_relation"] is False
    assert r45["one_step_error_count"] == 2
    assert r45["g_map"] == {"0": 0, "1": 1}
    assert [row["error_count"] for row in r45["rows"]] == [2, 0, 2, 0, 2, 0, 2, 0]
    assert all(row["tv_distance"] == Fraction(0) for row in r45["rows"])
    assert all(row["error_fraction"] in (Fraction(2, 8), Fraction(0)) for row in r45["rows"])

    r30 = cg.approximate_observable_report(30, "parity", max_horizon=8)
    assert r30["one_step_error_count"] == 2
    assert [row["error_count"] for row in r30["rows"]] == [2, 5, 8, 8, 8, 8, 8, 8]
    assert [row["tv_distance"] for row in r30["rows"][:3]] == [
        Fraction(1, 4),
        Fraction(5, 8),
        Fraction(1),
    ]

    r110 = cg.approximate_observable_report(110, "parity", max_horizon=8)
    assert r110["one_step_error_count"] == 1
    assert [row["error_count"] for row in r110["rows"]] == [1, 1, 4, 4, 4, 4, 4, 4]
    assert [row["tv_distance"] for row in r110["rows"][:3]] == [
        Fraction(1, 8),
        Fraction(1, 8),
        Fraction(1, 2),
    ]

    r90 = cg.approximate_observable_report(90, "parity", max_horizon=8)
    assert r90["pointwise_exact_relation"] is True
    assert r90["one_step_error_count"] == 0
    assert all(row["error_count"] == 0 and row["tv_distance"] == 0 for row in r90["rows"])


def test_all_rules_exhaustive_coverage_counts():
    ring = cg.search_ring_all_rules()
    assert len(ring) == 512  # 256 rules x k in {1,2}
    for k in (1, 2):
        for rule in range(256):
            assert ring[f"{rule}:{k}"]["parity"]["proper_exact_count"] > 0
    assert ring["90:1"]["parity"]["counts_by_image_size"] == {
        "2": 1,
        "3": 7,
        "4": 13,
        "5": 19,
        "6": 13,
        "7": 6,
    }
    block = cg.search_block_all_rules()
    for variant, expected_rules in (("traces+final", 42), ("traces", 54), ("final", 164)):
        count = sum(
            1
            for rule in range(256)
            if block[variant][str(rule)]["proper_exact_count"] > 0
        )
        assert count == expected_rules, (variant, count)
    assert block["traces+final"]["90"]["proper_exact_count"] == 0
    assert block["traces"]["90"]["proper_exact_count"] == 0
    assert block["final"]["90"]["proper_exact_count"] == 15
    assert block["final"]["90"]["minimum_image_size"] == 4


def test_generated_data_file_has_key_certificates():
    data_path = ROOT / "experiments/composition/data/results.json"
    assert data_path.exists()
    data = json.loads(data_path.read_text())
    assert data["parameters"]["ring_partitions_enumerated"] == 4140
    assert data["witness_search"]["minimal_slocc_collision"]["summary_equal"] is True
    assert data["witness_search"]["frame_witness"]["interface_map_correction"][
        "corrected_composite_equals_local_A_image"
    ] is True
    assert data["ring_exact"]["rule90_examples"]["parity_quotient_c2"]["cost"][
        "cheaper_total_bits"
    ] is True
    assert data["ring_exact"]["rule90_examples"]["sample_c5"]["cost"][
        "cheaper_total_bits"
    ] is False
    assert data["block_interface"]["selected"]["90"]["traces+final"][
        "proper_exact_count"
    ] == 0
    assert data["approximate"]["parity_reports"]["45"]["pointwise_exact_relation"] is False
    assert data["approximate"]["rule45_parity_horizons_1_32"]["tv_distances"] == ["0"] * 32
