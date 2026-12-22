"""Tests for the Round-9 adversarial object-discovery replication lane."""
from __future__ import annotations

import ast
import csv
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round9_object_adv import boundaries as bd
from experiments.round9_object_adv import ca_line as cl
from experiments.round9_object_adv import cyber as cy
from experiments.round9_object_adv import frames as fr
from experiments.round9_object_adv import mealy as ml
from experiments.round9_object_adv import replicate as rep
from experiments.round9_object_adv import run_all as ra

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "experiments/round9_object_adv"
CLAIMS_HEADER = [
    "id", "claim", "status", "evidence", "source", "assumptions",
    "strongest_objection", "owner", "round",
]


@pytest.fixture(scope="module")
def computed():
    return ra.build_results()


def test_independent_implementation_no_target_imports():
    """The lane must not import target lane modules (AST check over owned files)."""
    forbidden_prefixes = (
        "experiments.round9_object_rule184",
        "experiments.round9_object_theory",
        "round9_object_rule184",
        "round9_object_theory",
    )
    own_modules = [
        "mealy.py", "ca_line.py", "frames.py", "boundaries.py", "cyber.py",
        "replicate.py", "run_all.py",
    ]
    for name in own_modules:
        src = (BASE / name).read_text(encoding="utf-8")
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith(forbidden_prefixes), (name, alias.name)
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                assert not mod.startswith(forbidden_prefixes), (name, mod)


def test_rule184_truth_table_and_trajectory():
    truth = cl.truth_table(184)
    assert len(truth) == 8
    expected = {
        (0, 0, 0): 0, (0, 0, 1): 0, (0, 1, 0): 0, (0, 1, 1): 1,
        (1, 0, 0): 1, (1, 0, 1): 1, (1, 1, 0): 0, (1, 1, 1): 1,
    }
    for row in truth:
        tri = (row["l"], row["c"], row["h"])
        assert row["out"] == expected[tri]
        assert row["out"] == cl.traffic_formula(*tri)
    # Repo rule conventions.
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                assert cl.rule_bit(90, l, c, h) == (l ^ h)
                assert cl.rule_bit(102, l, c, h) == (c ^ h)
                assert cl.rule_bit(170, l, c, h) == h
    sim = cl.LineSim(184, [0], 16)
    for t in range(17):
        assert sim.nonzero_positions(t) == [t]
        assert cl.window_word(sim, t, t, 2) == (1, 0)
        assert sim.bit_at(t, t + 2) == 0 and sim.bit_at(t, t + 3) == 0
    assert cl.rule_bit(184, 0, 1, 0) == 0
    assert cl.rule_bit(184, 1, 0, 0) == 1
    assert cl.rule_bit(184, 0, 0, 1) == 0
    assert cl.rule_bit(184, 0, 0, 0) == 0


def test_rule184_discovery_records(computed):
    r = computed["rule184_replication"]["single_car"]
    assert r["discovery_scanned_candidates"] == 710
    assert r["discovery_record_count"] == 10
    assert r["moving_record_count"] == 10
    assert r["static_record_count"] == 0
    assert r["exact_single_one_at_t"] is True
    assert r["distinct_moving_velocities"] == [1]
    assert r["distinct_moving_periods"] == [1]
    assert r["distinct_moving_widths"] == [1, 2, 3, 4]
    expected = set()
    for w in range(1, 5):
        for j in range(w):
            expected.add((0, w, 1, 1, "0" * j + "1" + "0" * (w - 1 - j), (-j,)))
    got = {
        (x["onset"], x["w"], x["v"], x["p"], x["pattern"], tuple(x["anchors"]))
        for x in r["discovery_moving_records"]
    }
    assert got == expected
    assert r["canonical_w2_v1_record"]["pattern"] == "10"
    assert r["canonical_w2_v1_record"]["anchors"] == [0]
    assert r["canonical_w2_v1_localization"]["localized"] is True
    assert r["canonical_w2_v1_localization"]["max_outside"] == 0


def test_rule184_certificate_and_hashes(computed):
    cert = computed["rule184_replication"]["certificate"]["region"]
    assert cert["window"] == {"w": 2, "v": 1, "anchor": 0}
    assert cert["input_offsets"] == [2, 3]
    assert cert["spacetime_cell_count"] == 34
    assert cert["window_words"] == ["10"] * 17
    assert cert["boundary_input_stream"] == ["00"] * 16
    assert cert["boundary_output_stream"] == ["10"] * 16
    assert cert["spacetime_sha256"] == (
        "6160a7d70b9e5d90655a1b75f3aca00742258941e209b094d84adac89a070fcb"
    )
    assert cert["window_word_sha256"] == (
        "bc9c687782e01710176f842327db2e1d42e1a90fd535e302cae22757cdbe11aa"
    )
    assert cert["boundary_input_sha256"] == (
        "d4e2c284281c3c8ab11cc3c0b5742cb70299c15656dd767a27bf7942b83e1a4f"
    )
    assert cert["boundary_output_sha256"] == (
        "a8b9dd7f292ea1a75d04913152c7dacd5541293b15dca5ca57c61b138fbee69a"
    )
    # Independent serialization recomputation.
    lines = ["rule=184;w=2;v=1;anchor=0;T=16"]
    for t in range(17):
        for j in range(2):
            i = t + j
            bit = 1 if j == 0 else 0
            lines.append(f"{i},{t},{bit}")
    text = "\n".join(lines) + "\n"
    assert hashlib.sha256(text.encode()).hexdigest() == cert["spacetime_sha256"]
    assert computed["rule184_replication"]["certificate"][
        "long_horizon_word_constant"
    ] is True
    assert computed["rule184_replication"]["certificate"][
        "long_horizon_input_constant"
    ] is True
    table = {
        row["v"]: row
        for row in computed["rule184_replication"]["certificate"]
        ["velocity_refutation_table"]
    }
    assert table[1]["matches"] is True
    for v in (-2, -1, 0, 2):
        assert table[v]["matches"] is False
        assert table[v]["matches_expected_true_speed"] is True
    assert table[0]["word_t1_at_anchor_plus_v"] == "01"
    assert table[2]["word_t1_at_anchor_plus_v"] == "00"


def test_rule184_transducer_quotients_and_costs(computed):
    ts = computed["rule184_replication"]["transducers"]
    canon = ts["canonical_w2_v1_10"]
    assert canon["reachable_states"] == ["01", "10", "11"]
    assert canon["minimal_states"] == 3
    assert canon["cost"] == {
        "q_minimal_states": 3,
        "state_bits": 2,
        "input_bits_per_step": 2,
        "output_bits_per_step": 2,
        "interface_bits_per_step": 4,
        "transition_entries": 12,
        "program_bits_table_encoding": 48,
        "clock_bits_declared": 0,
        "initial_state_bits": 2,
        "full_window_retained_bits": 2,
    }
    tbl = canon["reachable_transition_table"]
    assert tbl["10"] == {"00": "10", "01": "10", "10": "10", "11": "11"}
    assert tbl["01"] == {"00": "01", "01": "01", "10": "10", "11": "11"}
    assert tbl["11"] == tbl["01"]
    assert ts["canonical_w2_v1_10_leading"]["minimal_states"] == 2
    assert ts["canonical_w2_v1_10_leading"]["cost"]["output_bits_per_step"] == 1
    assert ts["canonical_w2_v1_10_trailing"]["minimal_states"] == 3
    assert ts["narrow_w1_v1_1"]["cost"]["q_minimal_states"] == 2
    assert ts["narrow_w1_v1_1"]["cost"]["transition_entries"] == 8
    assert ts["wide_w3_v1_100"]["reachable_state_count"] == 6
    assert ts["wide_w3_v1_100"]["minimal_states"] == 6
    assert ts["wide_w3_v1_100"]["cost"]["transition_entries"] == 24
    assert ts["wide_w4_v1_1000"]["reachable_state_count"] == 10
    assert ts["wide_w4_v1_1000"]["minimal_states"] == 10
    assert ts["wide_w4_v1_1000"]["cost"]["transition_entries"] == 40
    assert ts["anchored_leading_w2_v1_01"]["cost"] == canon["cost"]
    assert ts["static_w2_v0_10"]["input_offsets"] == [-1, 2]
    assert ts["static_w2_v0_10"]["reachable_state_count"] == 4
    assert ts["static_w2_v0_10"]["cost"]["transition_entries"] == 16
    assert ts["wrong_speed_w2_v2_10"]["input_offsets"] == [2, 3, 4]
    assert ts["wrong_speed_w2_v2_10"]["reachable_state_count"] == 4
    assert ts["wrong_speed_w2_v2_10"]["cost"]["transition_entries"] == 32
    assert ts["wrong_speed_w2_vm1_10"]["input_offsets"] == [-2, -1]
    assert ts["wrong_speed_w2_vm1_10"]["reachable_states"] == ["00", "01", "10"]
    assert cl.window_interface(1, 1)["input_offsets"] == [1, 2]
    assert cl.window_interface(2, 0)["input_offsets"] == [-1, 2]
    # All-states / readout variants.
    av = computed["rule184_replication"]["all_states_variants"]
    assert av["all_states_w2_v1_window_word"]["minimal_states"] == 4
    assert "00" not in canon["reachable_states"]
    assert "00" in av["all_states_w2_v1_window_word"]["reachable_states"]
    assert av["all_states_w3_v1_window_word"]["minimal_states"] == 8
    assert av["all_states_w3_v1_edge_pair"]["minimal_states"] == 7
    assert av["reachable_w3_v1_edge_pair"]["minimal_states"] == 5


def test_rule184_sensors_actuators_memory(computed):
    sensors = computed["rule184_replication"]["sensors"]["full_word_readout"]
    assert sensors["max_distinct_next_states"] == 3
    assert sensors["min_input_symbols_needed"] == 3
    assert sensors["min_input_bits_needed"] == 2
    assert sensors["interface_is_minimal"] is True
    assert sensors["per_state"]["10"]["min_input_bits_for_state"] == 1
    assert sensors["per_state"]["01"]["min_input_bits_for_state"] == 2
    assert sensors["per_state"]["11"]["min_input_bits_for_state"] == 2
    assert all(all(v["bit_sensitive"]) for v in sensors["per_state"].values())
    canon = computed["rule184_replication"]["transducers"]["canonical_w2_v1_10"]
    assert canon["reachable_readout_values"] == 3
    assert canon["state_controlled_output"] is True
    assert canon["output_change_inputs_from_state"] == {
        "01": ["10", "11"],
        "10": ["11"],
        "11": ["00", "01", "10"],
    }
    assert canon["residual_memory_bits"] == 2
    leading = computed["rule184_replication"]["transducers"][
        "canonical_w2_v1_10_leading"
    ]
    assert any(m == ["01", "11"] for m in leading["minimal_class_members"].values())


def test_rule184_adversarial_witnesses(computed):
    adv = computed["rule184_replication"]["adversarial"]
    assert adv["static_far_ahead_zero_signal"]["all_window_words_zero"] is True
    assert adv["static_behind_zero_signal"]["all_window_words_zero"] is True
    assert adv["static_on_path_transient"]["words"] == [
        "10", "01", "00", "00", "00", "00", "00",
    ]
    assert adv["static_on_path_transient"]["periodic_from_t0"] is False
    assert adv["wrong_speed_v2"]["words"] == ["10"] + ["00"] * 6
    assert adv["wrong_speed_v2"]["periodic_from_t0"] is False
    assert adv["wrong_speed_v2"]["has_10_in_discovery"] is False
    assert adv["wrong_speed_vm1"]["periodic_from_t0"] is False
    assert adv["sensor_trigger_witness"]["matches_transition"] is True
    inter = adv["interaction_cases"]
    assert (inter["adjacent_pair_11"]["raw_record_count"],) == (43,)
    assert len(inter["adjacent_pair_11"]["records_minimal_onset"]) == 15
    assert inter["adjacent_pair_11"]["onset0_moving_count"] == 4
    assert inter["adjacent_pair_11"]["static_record_count"] == 0
    assert inter["two_cars_gap_101"]["raw_record_count"] == 52
    assert len(inter["two_cars_gap_101"]["records_minimal_onset"]) == 13
    assert inter["two_cars_gap_101"]["onset0_moving_count"] == 13
    assert inter["sensor_trigger_1011"]["raw_record_count"] == 39
    assert len(inter["sensor_trigger_1011"]["records_minimal_onset"]) == 21
    assert inter["sensor_trigger_1011"]["onset0_moving_count"] == 4
    assert all(v["static_record_count"] == 0 for v in inter.values())
    assert computed["rule184_replication"]["static_decay"]["zero_input_sequence"] == [
        "10", "01", "00", "00", "00",
    ]

    controls = computed["rule184_replication"]["controls"]
    assert controls["rule184_empty_seed"]["record_count"] == 0
    assert controls["rule0_single_car_seed"]["raw_record_count"] == 0
    r204 = controls["rule204_single_car_seed"]
    assert r204["raw_record_count"] == 20
    assert r204["collapsed_record_count"] == 10
    assert r204["collapsed_moving_velocities"] == []
    assert r204["localized_moving_count"] == 0
    assert r204["localized_static_count"] == 10
    r170 = controls["rule170_single_car_seed"]
    assert r170["raw_record_count"] == 20
    assert r170["collapsed_record_count"] == 10
    assert r170["collapsed_moving_velocities"] == [-1]
    assert r170["localized_moving_count"] == 10
    r90 = controls["rule90_single_car_seed"]
    assert r90["raw_record_count"] == 48
    assert r90["collapsed_record_count"] == 34
    assert r90["collapsed_moving_velocities"] == [-1, 1]
    assert r90["localized_record_count"] == 0
    assert r90["nonlocalized_record_count"] == 34
    hole = controls["rule184_all_ones_bg_single_hole"]
    assert hole["hole_velocity"] == -1
    assert hole["hole_positions_by_t"] == [[-t] for t in range(9)]
    assert hole["record_count"] == 3
    assert hole["moving_velocities"] == [-1]
    assert hole["static_records"] == []


def test_object_theory_moving_frames_economy(computed):
    mf = computed["object_theory_replication"]["moving_frame"]
    closed = mf["rule184_width2_closed_form"]
    assert closed["pairs_checked"] == 16
    assert closed["mismatches"] == []
    assert closed["input_ports"] == ["ext_2", "ext_3"]

    portraits = {(p["width"], p["speed"]): p for p in mf["rule184_portraits"]}
    expected = {
        (1, 1): (2, 1, 2, 1, 8, 10, True),
        (1, 0): (2, 1, 2, 1, 8, 10, False),
        (2, 1): (4, 2, 2, 2, 16, 40, True),
        (3, 1): (7, 3, 2, 2, 28, 98, True),
        (3, 0): (8, 3, 2, 2, 32, 112, False),
        (4, 1): (12, 4, 2, 2, 48, 216, True),
    }
    for key, want in expected.items():
        p = portraits[key]["profile"]
        got = (
            p["q"], p["state_bits"], p["input_bits_per_step"],
            p["output_bits_per_step"], p["transition_entries"],
            p["program_bits"],
        )
        assert got == want[:6], (key, got)
        assert portraits[key]["persistent"]["nontrivial_persistent_mode"] is want[6]

    fps = mf["frame_persistence_summary"]
    assert fps["triples_scanned"] == 2304
    assert fps["nontrivial_persistent_counts_by_frame"] == {
        "width=1,speed=-1": 192, "width=1,speed=0": 192, "width=1,speed=1": 192,
        "width=2,speed=-1": 192, "width=2,speed=0": 216, "width=2,speed=1": 192,
        "width=3,speed=-1": 192, "width=3,speed=0": 212, "width=3,speed=1": 192,
    }
    assert fps["rules_x_widths"] == {
        "moving_only": 108, "fixed_only": 56,
        "both_moving_and_fixed": 564, "neither": 40,
    }
    assert fps["rule184_width1_speeds"] == {"-1": False, "0": False, "1": True}

    e = computed["object_theory_replication"]["economy_comparison"][
        "rule184_ring6_h3_worldline"
    ]
    assert e["obs_stream_count"] == 8
    assert len(e["candidates"]) == 13
    assert e["rejected_count"] == 59
    assert e["all_observable_streams_match"] is True
    assert e["pareto_labels"] == ["microscopic_row", "a=0,w=1,v=1"]
    assert e["microscopic_row"]["profile"] == {
        "q": 8, "state_bits": 3, "clock_bits": 2, "input_bits_per_step": 0,
        "output_bits_per_step": 1, "transition_entries": 14, "program_bits": 56,
    }
    assert e["microscopic_row"]["q_by_layer"] == [8, 4, 2]
    w1 = next(
        c for c in e["candidates"] if c["frame"] == {"a": 0, "width": 1, "speed": 1}
    )
    assert w1["profile"] == {
        "q": 2, "state_bits": 1, "clock_bits": 2, "input_bits_per_step": 2,
        "output_bits_per_step": 1, "transition_entries": 24, "program_bits": 30,
    }
    assert w1["q_by_layer"] == [2, 2, 2]
    gauge = mf["translation_gauge_check"]
    assert gauge["all_shifted_profiles_equal"] is True
    assert len(gauge["shift_checks"]) == 5
    assert all(c["profile_equal_to_base"] for c in gauge["shift_checks"])


def test_object_theory_extraction_identifiability(computed):
    sec = computed["object_theory_replication"]["sensor_actuator_memory_environment"]
    ca = sec["ca_objects"]
    assert set(ca["rule184_w1_v1"]["sensors"]) == {"ext_1", "ext_2"}
    assert all(s["is_sensor"] for s in ca["rule184_w1_v1"]["sensors"].values())
    assert ca["rule184_w1_v1"]["environment"]["min_disrupting_hamming_distance"] == 1
    assert ca["rule184_w1_v1"]["environment"]["single_port_essential_ports"] == ["ext_1"]
    w2 = ca["rule184_w2_v1"]
    assert w2["profile"]["q"] == 4
    assert w2["memory"]["memory_beyond_io"] is False
    assert w2["environment"]["background_preserves_mode"] is True
    assert w2["environment"]["single_port_essential_ports"] == []
    assert w2["environment"]["min_disrupting_hamming_distance"] == 2
    assert w2["environment"]["min_disrupting_witness"]["changed_ports"] == [
        "ext_2", "ext_3",
    ]
    w3 = ca["rule184_w3_v1"]
    assert w3["memory"]["q_io_signature_classes"] == 4
    assert w3["memory"]["q_eventual"] == 7
    assert w3["memory"]["memory_beyond_io"] is True
    assert w3["memory"]["excess_memory_bits"] == 1
    r204 = ca["rule204_w1_v0"]
    assert all(not s["is_sensor"] for s in r204["sensors"].values())
    assert r204["environment"]["min_disrupting_hamming_distance"] is None
    wit = sec["width3_edge_memory_witness"]
    assert wit["same_current_edges"] is True
    assert wit["distinguishing"]["word"] == [0, 0]
    assert wit["distinguishing"]["outputs_a"] == [1, 1]
    assert wit["distinguishing"]["outputs_b"] == [1, 0]
    toys = sec["toy_machines"]
    assert toys["feedthrough"]["actuators"]["y"]["classification"] == "feedthrough"
    assert toys["hidden_tracker"]["actuators"]["y"]["classification"] == "feedthrough"
    assert toys["feedthrough"]["memory"]["memory_beyond_io"] is False
    assert toys["delay2_memory"]["memory"]["q_io_signature_classes"] == 2
    assert toys["delay2_memory"]["memory"]["q_eventual"] == 4
    assert toys["delay2_memory"]["memory"]["excess_memory_bits"] == 1
    assert toys["latch_accumulator"]["sensors"]["a"]["witness"]["differ_step"] == 1

    ident = computed["object_theory_replication"]["identifiability_and_controls"]
    idr = ident["identifiability"]
    assert idr["gauge"]["behavioral_equal_set_latch_vs_expansion"] is True
    assert idr["gauge"]["behavioral_equal_indexed_latch_vs_relabel"] is True
    assert idr["gauge"]["minimal_profiles_all_equal"] is True
    assert idr["gauge"]["latch_raw_states"] == 2
    assert idr["gauge"]["gauge_expansion_raw_states"] == 4
    assert idr["agency_limit"]["behavioral_equal_feedthrough_vs_hidden_tracker"] is True
    assert idr["agency_limit"]["behavioral_verdicts_equal"] is True
    assert idr["agency_limit"]["feedthrough_reachable_raw_states"] == 1
    assert idr["agency_limit"]["hidden_tracker_reachable_raw_states"] == 2
    assert idr["hidden_memory_positive_control"]["memory"]["q_eventual"] == 8
    assert idr["hidden_memory_positive_control"]["memory"]["excess_memory_bits"] == 2
    triv = ident["trivial_vs_object_identical_cost"]
    assert triv["profiles_equal"] is True
    assert triv["persistence_status_differs"] is True
    assert triv["object"]["persistent"]["nontrivial_persistent_mode"] is True
    assert triv["trivial"]["persistent"]["nontrivial_persistent_mode"] is False
    coll = ident["profile_collision_scan"]
    assert coll["transducers_scanned"] == 2304
    assert coll["distinct_profiles"] == 6
    assert coll["equal_profile_unordered_pairs"] == 726148
    assert coll["equal_profile_pairs_differing_persistence"] == 254000
    assert coll["profile_groups_with_differing_persistence"] == 6


def test_object_theory_natural_boundaries(computed):
    nb = computed["object_theory_replication"]["natural_boundaries"]
    assert nb["rules_scanned"] == 256
    assert nb["clock_bits_global"] == 2
    assert nb["rules_nontrivial_strict_improvement"] == 0
    assert nb["rules_single_block_optimal"] == 256
    assert nb["rules_nontrivial_beats_no_boundary"] == 0
    assert nb["rules_nontrivial_sum_state_bits_below_no_boundary"] == 0
    assert nb["rules_multi_cut_beats_best_single_cut"] == 0
    assert nb["best_single_cut_position_distribution"] == {"0": 249, "3": 7}
    assert nb["rules_cut3_only"] == [3, 16, 64, 136, 140, 191, 239]
    assert nb["rules_boundary_finest_not_global"] == [3, 16, 64, 136, 140, 191, 239]
    assert nb["rules_boundary_fixed_points_differ_list"] == [
        3, 16, 64, 136, 140, 191, 239,
    ]
    assert nb["rules_coarsest_finest_fixed_points_differ"] == 0
    assert nb["rules_boundary_fixed_points_differ"] == 7
    sample = nb["sample_rules"]["184"]
    assert sample["global_min_combined"] == 5
    assert sample["single_block_combined"] == 5
    assert sample["minimizer_cuts"] == [[]]
    assert sample["best_single_cut_combined"] == 7
    assert sample["best_single_cut_cuts"] == [[0], [1], [2], [3]]
    assert sample["stabilize_from_finest_path"] == [
        {"combined": 13, "cuts": [0, 1, 2, 3]},
        {"combined": 11, "cuts": [0, 1, 2]},
        {"combined": 9, "cuts": [0, 1]},
        {"combined": 7, "cuts": [0]},
        {"combined": 5, "cuts": []},
    ]
    sample204 = nb["sample_rules"]["204"]
    assert sample204["global_min_combined"] == 2
    assert sample204["best_single_cut_combined"] == 5
    assert sample204["best_single_cut_cuts"] == [[0], [3]]
    sens = nb["sensitivity_checks"]
    assert sens["profiles_checked"] == 4096
    assert sens["nontrivial_profiles_checked"] == 3840
    assert sens["p5_hypothesis_violations"] == 0
    assert sens["nontrivial_beats_single_on_sum_state_bits"] == 0
    assert sens["nontrivial_beats_single_on_sum_transition_entries"] == 0
    assert sens["nontrivial_beats_single_on_sum_program_bits"] == 1275
    assert len(sens["rules_with_program_bits_split_preference"]) == 155
    assert sens["first_program_bits_split_witness"]["rule"] == 5
    assert sens["first_program_bits_split_witness"]["cuts"] == [1]
    assert sens["first_program_bits_split_witness"]["nontrivial_sum_program_bits"] == 208
    assert sens["first_program_bits_split_witness"]["single_block_program_bits"] == 336
    w184 = sens["first_program_bits_split_witness_rule184"]
    assert w184["cuts"] == [0, 1]
    assert w184["nontrivial_sum_program_bits"] == 192
    assert w184["single_block_program_bits"] == 203
    assert w184["nontrivial_combined"] == 9
    assert w184["single_block_combined"] == 5


def test_adversarial_suite_passes(computed):
    tests = computed["adversarial_tests"]
    assert len(tests) == 11
    for t in tests:
        assert t["passed"] is True, (t["id"], t["observed"])
    by_id = {t["id"]: t["observed"] for t in tests}
    mirror = by_id["ADV-01-mirror-rule-sign-symmetry"]
    assert mirror["positions_are_minus_t"] is True
    assert mirror["moving_record_count"] == 10
    assert mirror["moving_velocities"] == [-1]
    assert mirror["static_record_count"] == 0
    shifted = by_id["ADV-02-shifted-seed-translational-covariance"]
    assert shifted["anchors_shift_match"] is True
    assert shifted["words_constant_10"] is True
    caps = by_id["ADV-03-scan-caps-are-declared-and-derived"]
    assert caps["w5_record_count"] == 5
    assert caps["v7_scanned_candidates"] == 994
    assert caps["v7_record_count"] == 10
    assert caps["p5_record_count"] == 10
    negatives = by_id["ADV-04-chaotic-and-dense-negatives"]
    assert negatives["rule90_localized_records"] == 0
    assert negatives["rule30_localized_records"] == 0
    assert negatives["dense_rule184_localized_records"] == 0
    conv = by_id["ADV-06-initial-state-set-and-readout-convention"]
    assert conv["w2_reachable_window_word_q"] == 3
    assert conv["w2_all_states_window_word_q"] == 4
    assert conv["w3_all_states_edge_pair_q"] == 7
    assert conv["w3_all_states_edge_pair_q"] == conv["object_theory_w3_portrait_q"]
    assert conv["w3_reachable_window_word_q"] == 6
    assert conv["w3_reachable_edge_pair_q"] == 5


def test_cross_lane_reconciliation(computed):
    rec = computed["cross_lane_reconciliation"]
    w2 = rec["w2_v1_rule184"]
    assert w2["rule184_lane_reachable_quotient"] == 3
    assert w2["object_theory_lane_all_states_quotient"] == 4
    assert w2["object_theory_lane_declared_q"] == 4
    assert w2["difference_explained_by_declared_initial_state_set"] is True
    assert w2["transitions_agree_on_reachable_subset"] is True
    assert w2["unreachable_word_in_reachable_model"] is True
    assert w2["unreachable_word_in_all_states_model"] is True
    w3 = rec["w3_v1_rule184"]
    assert w3["rule184_lane_reachable_states"] == 6
    assert w3["rule184_lane_quotient"] == 6
    assert w3["object_theory_lane_all_states_quotient"] == 7
    assert w3["object_theory_machine_reachable_from_100"] == 6
    assert w3["transitions_agree_on_reachable_subset"] is True
    assert rec["interface_offsets"]["match"] is True
    assert rec["readout_convention"]["difference_relevant_for_width_ge_3"] is True


def test_committed_results_and_manifest(computed):
    results_path = BASE / "data/results.json"
    committed = json.loads(results_path.read_text(encoding="utf-8"))
    assert committed == computed
    assert committed["lane"] == "round9_object_adv"
    vs = committed["verification_summary"]
    assert vs["rule184_mismatches"] == 0
    assert vs["theory_mismatches"] == 0
    assert vs["all_cross_check_matches"] is True
    assert vs["all_adversarial_passed"] is True
    assert vs["adversarial_tests_total"] == 11
    assert vs["adversarial_tests_passed"] == 11
    cc = committed["cross_check"]
    rule110_rel = "experiments/round9_object_rule110"
    if (ROOT / rule110_rel).exists():
        assert cc["target_files"]["round9_object_rule110"] == rule110_rel
    else:
        assert cc["target_files"]["round9_object_rule110"] == "absent"
    if cc["target_rule184_results_present"]:
        assert cc["checked_count"] == 504
        assert cc["mismatch_count"] == 0
        assert cc["mismatches"] == []

    manifest = json.loads((BASE / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["lane"] == "round9_object_adv"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == hashlib.sha256(
        results_path.read_bytes()
    ).hexdigest()
    assert sorted(manifest["source_sha256"]) == sorted(ra.SOURCE_FILES)
    for rel, want in manifest["source_sha256"].items():
        got = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
        assert got == want, rel
    assert "tests/test_round9_object_adv.py" in manifest["source_sha256"]


def test_cross_check_against_target_lane_data():
    """If target results exist, every compared field must match this replica."""
    if not rep.RULE184_RESULTS.exists() and not rep.THEORY_RESULTS.exists():
        pytest.skip("target lane results absent in this worktree")
    r = rep.rule184_replication()
    th = rep.object_theory_replication()
    cross = rep.cross_check_targets(r, th)
    assert cross["mismatch_count"] == 0, cross["mismatches"][:5]
    assert cross["all_match"] is True
    if rep.RULE184_RESULTS.exists():
        assert cross["target_rule184_results_present"] is True
    if rep.THEORY_RESULTS.exists():
        assert cross["target_theory_results_present"] is True
    if cross["target_rule184_results_present"] and cross["target_theory_results_present"]:
        assert cross["checked_count"] == 504


def test_claims_ledger_format():
    path = BASE / "claims.tsv"
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        assert reader.fieldnames == CLAIMS_HEADER
        rows = list(reader)
    assert len(rows) == 16
    ids = [r["id"].strip() for r in rows]
    assert len(set(ids)) == len(ids)
    allowed = {
        "proved", "independently reproduced", "numerically supported",
        "conjectural", "refuted",
    }
    for row in rows:
        assert row["status"].strip() in allowed
        assert row["owner"].strip() == "round9-object-adv"
        assert row["round"].strip() == "9"
        assert row["claim"].strip()
        assert row["evidence"].strip()
        assert row["source"].strip()
        assert row["assumptions"].strip()
        assert row["strongest_objection"].strip()
