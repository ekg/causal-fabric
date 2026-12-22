"""Tests for the Round-9 Rule-54 glider discovery lane."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

from experiments.round9_object_rule54 import core

ROOT = Path(__file__).resolve().parents[1]
LANE = "experiments/round9_object_rule54"
CLAIMS_HEADER = [
    "id", "claim", "status", "evidence", "source", "assumptions",
    "strongest_objection", "owner", "round",
]

RING_SIZE = 64
STEPS = 20
HORIZON = 20
MAX_SPATIAL_PERIOD = 4
MAX_TEMPORAL_PERIOD = 4
MAX_DEFECT_CELLS = 4
MAX_DEFECT_PERIOD = 4
MAX_ABS_DISPLACEMENT = 6
MAX_WINDOW_PERIOD = 4


def _seed_row() -> list[int]:
    row = [0, 0, 0, 1] * (RING_SIZE // 4)
    row[1] = 1
    row[2] = 1
    return row


def _discover(rule: int, rows: list[list[int]]) -> dict:
    return core.discover_objects(
        rule,
        rows,
        max_spatial_period=MAX_SPATIAL_PERIOD,
        max_temporal_period=MAX_TEMPORAL_PERIOD,
        max_defect_cells=MAX_DEFECT_CELLS,
        max_defect_period=MAX_DEFECT_PERIOD,
        max_abs_displacement=MAX_ABS_DISPLACEMENT,
        max_window_period=MAX_WINDOW_PERIOD,
    )


def test_rule54_truth_table_is_boolean_formula_and_background_cycles():
    expected = {
        (0, 0, 0): 0, (0, 0, 1): 1, (0, 1, 0): 1, (0, 1, 1): 0,
        (1, 0, 0): 1, (1, 0, 1): 1, (1, 1, 0): 0, (1, 1, 1): 0,
    }
    for (l, c, h), val in expected.items():
        assert core.rule_bit(54, l, c, h) == val
        assert core.rule54_formula(l, c, h) == val
    # Repo rule conventions from context.md.
    assert core.rule_bit(90, 1, 0, 0) == 1 and core.rule_bit(90, 0, 0, 1) == 1
    assert core.rule_bit(90, 1, 1, 0) == 1 and core.rule_bit(90, 1, 1, 1) == 0
    assert core.rule_bit(102, 0, 1, 0) == 1 and core.rule_bit(102, 0, 0, 1) == 1
    assert core.rule_bit(170, 0, 0, 1) == 1 and core.rule_bit(170, 0, 0, 0) == 0

    cycles = core.enumerate_periodic_background_cycles(54, 4, 4)
    assert len(cycles) == 5
    by_id = {c["cycle_id"]: c for c in cycles}
    assert by_id["s1_p1_0"]["cycle_words"] == ["0"]
    assert by_id["s4_p2_0011"]["cycle_words"] == ["0011", "1100"]
    assert by_id["s4_p2_0110"]["cycle_words"] == ["0110", "1001"]
    assert by_id["s4_p4_0001"]["cycle_words"] == ["0001", "1011", "0100", "1110"]
    assert by_id["s4_p4_0010"]["cycle_words"] == ["0010", "0111", "1000", "1101"]
    for cycle in cycles:
        words = [tuple(int(ch) for ch in w) for w in cycle["cycle_words"]]
        for i, word in enumerate(words):
            assert core.step_periodic_word(54, word) == words[(i + 1) % len(words)]
    assert core.minimal_spatial_period((0, 0, 0, 1)) == 4
    assert core.minimal_spatial_period((0, 1, 0, 1)) == 2


def test_discovery_no_hardcoded_glider():
    row = _seed_row()
    sim = core.simulate_ring(54, row, STEPS)
    disc = _discover(54, sim["rows"])
    assert disc["cycle_count"] == 5
    assert disc["candidate_background_count"] == 13
    assert disc["accepted_bounded_defect_count"] == 1
    assert disc["background_only_count"] == 0
    assert len(disc["objects"]) == 1
    assert len(disc["moving_objects"]) == 1
    assert disc["static_objects"] == []

    # The unique accepted background is the ether 0001 cycle phase 0 with defect 2;
    # every other candidate cycle-phase has max defect >= 30.
    accepted = disc["accepted_bounded_defects"]
    assert len(accepted) == 1
    assert accepted[0]["cycle_id"] == "s4_p4_0001"
    assert accepted[0]["phase"] == 0
    assert accepted[0]["background_t0_word"] == "0001"
    assert accepted[0]["max_defect_cells"] == 2
    assert accepted[0]["total_defect_cells"] == 42
    rejected_max = [
        c["max_defect_cells"]
        for c in disc["candidate_backgrounds"]
        if not c["bounded"]
    ]
    assert min(rejected_max) >= 30

    obj = disc["objects"][0]
    assert obj["defect_sets"] == [[1 + t, 2 + t] for t in range(HORIZON + 1)]
    motion = obj["motion"]
    assert motion["period"] == 1
    assert motion["displacement"] == 1
    assert motion["velocity_num"] == 1 and motion["velocity_den"] == 1
    assert motion["velocity"] == "1"
    assert motion["moving"] is True
    assert motion["shape_offsets_by_phase"] == [[0, 1]]
    assert motion["shapes_consistent"] is True
    assert motion["anchor_at_t0"] == 1

    proposed = obj["proposed_window"]
    assert proposed["w"] == 2
    assert proposed["v"] == 1
    assert proposed["anchor"] == 1
    assert proposed["defect_contained_all_times"] is True
    assert proposed["window_word_period"] == 2
    assert proposed["boundary_input_stream_set"] == ["10"]
    expected_words = ["11" if t % 2 == 0 else "00" for t in range(HORIZON + 1)]
    assert proposed["window_words"] == expected_words


def test_discovery_detects_sign_and_static_and_rejects_negative_controls():
    # Left-moving glider: same algorithm, velocity -1.
    ether_row = [0, 0, 0, 1] * (RING_SIZE // 4)
    left_row = ether_row[:]
    left_row[24] = 1 - left_row[24]
    left_row[25] = 1 - left_row[25]
    left_sim = core.simulate_ring(54, left_row, STEPS)
    left_disc = _discover(54, left_sim["rows"])
    assert len(left_disc["moving_objects"]) == 1
    left_obj = left_disc["moving_objects"][0]
    left_motion = left_obj["motion"]
    assert left_motion["period"] == 1
    assert left_motion["displacement"] == -1
    assert left_motion["velocity"] == "-1"
    assert left_motion["shape_offsets_by_phase"] == [[0, 1]]
    assert left_motion["anchor_at_t0"] == 24
    left_prop = left_obj["proposed_window"]
    assert (left_prop["w"], left_prop["v"], left_prop["anchor"]) == (2, -1, 24)
    assert left_prop["window_word_period"] == 2
    assert left_prop["boundary_input_stream_set"] == ["01"]
    assert left_prop["defect_contained_all_times"] is True

    # Static bound defect: detected as bounded non-moving object with period 4.
    static_row = ether_row[:]
    static_row[1] = 1
    static_row[3] = 0
    static_sim = core.simulate_ring(54, static_row, STEPS)
    static_disc = _discover(54, static_sim["rows"])
    assert len(static_disc["moving_objects"]) == 0
    assert len(static_disc["static_objects"]) == 1
    static_motion = static_disc["static_objects"][0]["motion"]
    assert static_motion["period"] == 4
    assert static_motion["displacement"] == 0
    assert static_motion["velocity"] == "0"
    assert static_motion["moving"] is False
    assert static_motion["shape_offsets_by_phase"] == [
        [0, 2], [0, 2, 3], [0, 2], [-1, 0, 2]
    ]
    assert static_disc["static_objects"][0]["proposed_window"]["window_word_period"] == 4

    # Negative controls: all rejected as objects, including random rows.
    results = core.run_all()
    controls = results["controls"]
    assert results["summary"]["all_controls_rejected_as_objects"] is True
    assert results["summary"]["all_random_controls_rejected"] is True
    assert len(controls) == 13
    for name, rec in controls.items():
        assert rec["accepted_bounded_defect_count"] == 0, name
        assert rec["object_count"] == 0, name
        assert rec["rejected"] is True, name
    assert controls["rule54_all_zero_ring"]["background_only_count"] == 1
    assert controls["rule54_ether_only"]["background_only_count"] == 1
    assert controls["rule54_zero_bg_defect_seed"]["best_candidate_max_defect_cells"] == 30
    assert controls["rule54_0011_background_perturbed"]["best_candidate_max_defect_cells"] == 18
    for rule_value in (54, 90, 110):
        for seed in (101, 102, 103):
            rec = controls[f"random_rule{rule_value}_seed{seed}"]
            assert 32 <= rec["best_candidate_max_defect_cells"] <= 38


def test_moving_region_certificate_exact_hashes():
    row = _seed_row()
    assert core.row_string(row) == (
        "0111000100010001000100010001000100010001000100010001000100010001"
    )
    sim = core.simulate_ring(54, row, STEPS)
    cert = core.moving_region_certificate(54, row, STEPS, 2, 1, 1, HORIZON)
    assert cert["window"] == {"w": 2, "v": 1, "anchor": 1}
    assert cert["input_offsets"] == [2, 3]
    assert cert["spacetime_cell_count"] == 42
    assert cert["window_words"] == ["11" if t % 2 == 0 else "00" for t in range(21)]
    assert cert["window_word_period"] == 2
    assert cert["boundary_input_stream"] == ["10"] * 20
    assert cert["boundary_output_stream"] == ["11" if t % 2 == 0 else "00" for t in range(20)]
    assert cert["boundary_input_stream_set"] == ["10"]

    # Independent serialization of the exact window spacetime cells.
    lines = ["rule=54;N=64;w=2;v=1;anchor=1;T=20"]
    for t in range(21):
        for j in range(2):
            i = (1 + t + j) % 64
            lines.append(f"{i},{t},{int(sim['rows'][t][i])}")
    text = "\n".join(lines) + "\n"
    assert cert["spacetime_sha256"] == hashlib.sha256(text.encode()).hexdigest()
    assert cert["spacetime_sha256"] == (
        "2350cbce7a2668190982e01772c705c90fac00594b0ea2934a136a37a5568eb1"
    )
    word_text = "\n".join(
        f"{t},{'11' if t % 2 == 0 else '00'}" for t in range(21)
    ) + "\n"
    assert cert["window_word_sha256"] == hashlib.sha256(word_text.encode()).hexdigest()
    assert cert["window_word_sha256"] == (
        "61afe0d8025864013457d2c4fdefe832cada65fa882e417bd34d581efcc811bb"
    )
    input_text = "\n".join(f"{t},10" for t in range(20)) + "\n"
    assert cert["boundary_input_sha256"] == hashlib.sha256(input_text.encode()).hexdigest()
    assert cert["boundary_input_sha256"] == (
        "7fbf5e11d80445bba73d504518a3b810b2ea1759a29e6f72bf9e9fe952e8467a"
    )
    output_text = "\n".join(
        f"{t},{'11' if t % 2 == 0 else '00'}" for t in range(20)
    ) + "\n"
    assert cert["boundary_output_sha256"] == hashlib.sha256(output_text.encode()).hexdigest()
    assert cert["boundary_output_sha256"] == (
        "ac7233b4402ccb637d00bb8a8a6c385420800b5713c2814e580e5ea377ea784a"
    )
    ring_lines = ["rule=54;N=64;T=20"]
    for t in range(21):
        ring_lines.append(f"{t},{core.row_string(sim['rows'][t])}")
    ring_text = "\n".join(ring_lines) + "\n"
    assert cert["ring_spacetime_sha256"] == hashlib.sha256(ring_text.encode()).hexdigest()
    assert cert["ring_spacetime_sha256"] == (
        "86abc7ec659f80c1652eaaf3b4ad34f003782e46ec8da834ff58811471477ec1"
    )
    assert cert["initial_row_sha256"] == (
        "89b9a3ac91e12a6de22415e523b929839be8b9c36adbf9757ce637554f335580"
    )

    table = {
        r["v"]: r
        for r in core.defect_velocity_refutation_table(
            [[1, 2], [2, 3]], RING_SIZE, [-2, -1, 0, 1, 2], true_velocity=1
        )
    }
    assert table[1]["matches"] is True
    for v in (-2, -1, 0, 2):
        assert table[v]["matches"] is False
        assert table[v]["matches_expected_true_speed"] is True
    assert table[0]["shifted_D0_by_v"] == [1, 2]
    assert table[2]["shifted_D0_by_v"] == [3, 4]


def test_window_interface_and_transducer_minimization():
    assert core.window_interface(2, 1)["input_offsets"] == [2, 3]
    assert core.window_interface(2, 0)["input_offsets"] == [-1, 2]
    assert core.window_interface(2, 2)["input_offsets"] == [2, 3, 4]
    assert core.window_interface(2, -1)["input_offsets"] == [-2, -1]
    assert core.window_interface(1, 1)["input_offsets"] == [1, 2]
    assert core.window_interface(3, 1)["input_offsets"] == [3, 4]
    assert core.window_interface(4, 1)["input_offsets"] == [4, 5]

    canon = core.build_window_transducer(54, 2, 1, (1, 1))
    assert canon["reachable_states"] == ["00", "01", "10", "11"]
    assert canon["minimal_states"] == 4
    assert canon["reachable_transition_table"] == {
        "00": {"00": "00", "01": "01", "10": "11", "11": "10"},
        "01": {"00": "11", "01": "11", "10": "00", "11": "00"},
        "10": {"00": "10", "01": "11", "10": "11", "11": "10"},
        "11": {"00": "01", "01": "01", "10": "00", "11": "00"},
    }
    assert canon["cost"] == {
        "q_minimal_states": 4,
        "state_bits": 2,
        "input_bits_per_step": 2,
        "output_bits_per_step": 2,
        "interface_bits_per_step": 4,
        "transition_entries": 16,
        "program_bits_table_encoding": 64,
        "clock_bits_declared": 0,
        "initial_state_bits": 2,
        "full_window_retained_bits": 2,
    }

    leading = core.build_window_transducer(54, 2, 1, (1, 1), output_mode="leading_bit")
    assert leading["minimal_states"] == 2
    assert leading["minimal_class_members"] == {"0": ["00", "10"], "1": ["01", "11"]}
    assert leading["cost"]["state_bits"] == 1
    assert leading["cost"]["output_bits_per_step"] == 1
    assert leading["cost"]["interface_bits_per_step"] == 3
    assert leading["cost"]["transition_entries"] == 8
    assert leading["cost"]["program_bits_table_encoding"] == 16
    trailing = core.build_window_transducer(54, 2, 1, (1, 1), output_mode="trailing_bit")
    assert trailing["minimal_states"] == 4
    assert trailing["cost"]["output_bits_per_step"] == 1
    assert trailing["cost"]["transition_entries"] == 16
    assert trailing["cost"]["program_bits_table_encoding"] == 48

    shift0 = core.build_window_transducer(54, 2, 1, (0, 1))
    shift3 = core.build_window_transducer(54, 2, 1, (1, 0))
    assert shift0["cost"] == canon["cost"]
    assert shift3["cost"] == canon["cost"]

    w1 = core.build_window_transducer(54, 1, 1, (1,))
    assert w1["input_offsets"] == [1, 2]
    assert w1["reachable_states"] == ["0", "1"]
    assert w1["cost"]["q_minimal_states"] == 2 and w1["cost"]["transition_entries"] == 8
    w3 = core.build_window_transducer(54, 3, 1, (0, 1, 1))
    assert w3["input_offsets"] == [3, 4]
    assert w3["reachable_state_count"] == 8
    assert w3["cost"]["state_bits"] == 3 and w3["cost"]["transition_entries"] == 32
    w4 = core.build_window_transducer(54, 4, 1, (0, 1, 1, 1))
    assert w4["input_offsets"] == [4, 5]
    assert w4["reachable_state_count"] == 16
    assert w4["cost"]["state_bits"] == 4 and w4["cost"]["transition_entries"] == 64

    static_t = core.build_window_transducer(54, 2, 0, (1, 1))
    assert static_t["input_offsets"] == [-1, 2]
    assert static_t["minimal_states"] == 4 and static_t["cost"]["transition_entries"] == 16
    v2_t = core.build_window_transducer(54, 2, 2, (1, 1))
    assert v2_t["input_offsets"] == [2, 3, 4]
    assert v2_t["cost"]["input_bits_per_step"] == 3
    assert v2_t["reachable_state_count"] == 4 and v2_t["cost"]["transition_entries"] == 32
    vm1_t = core.build_window_transducer(54, 2, -1, (1, 1))
    assert vm1_t["input_offsets"] == [-2, -1]
    assert vm1_t["minimal_states"] == 4 and vm1_t["cost"]["transition_entries"] == 16


def test_sensors_actuators_memory_and_environment():
    canon = core.build_window_transducer(54, 2, 1, (1, 1))
    sensors = core.sensor_analysis(canon)
    assert sensors["max_distinct_next_states"] == 4
    assert sensors["min_input_symbols_needed"] == 4
    assert sensors["min_input_bits_needed"] == 2
    assert sensors["interface_is_minimal"] is True
    per_state = sensors["per_state"]
    assert per_state["00"]["distinct_next_state_count"] == 4
    assert per_state["01"]["distinct_next_state_count"] == 2
    assert per_state["10"]["distinct_next_state_count"] == 2
    assert per_state["11"]["distinct_next_state_count"] == 2
    assert per_state["00"]["bit_sensitive"] == [True, True]
    assert per_state["01"]["bit_sensitive"] == [True, False]
    assert per_state["10"]["bit_sensitive"] == [True, True]
    assert per_state["11"]["bit_sensitive"] == [True, False]
    assert per_state["00"]["witnesses"]["bit_1"] == {
        "input_a": "00", "input_b": "01", "next_a": "00", "next_b": "01"
    }
    assert per_state["10"]["witnesses"]["bit_1"] == {
        "input_a": "00", "input_b": "01", "next_a": "10", "next_b": "11"
    }

    actuators = core.actuator_and_memory_analysis(canon)
    assert actuators["minimal_state_count"] == 4
    assert actuators["reachable_readout_values"] == 4
    assert actuators["residual_memory_bits"] == 2
    assert actuators["output_change_inputs_from_state"] == {
        "00": ["01", "10", "11"],
        "01": ["00", "01", "10", "11"],
        "10": ["01", "10"],
        "11": ["00", "01", "10", "11"],
    }
    leading_t = core.build_window_transducer(54, 2, 1, (1, 1), output_mode="leading_bit")
    leading_mem = core.actuator_and_memory_analysis(leading_t)
    assert leading_mem["residual_memory_bits"] == 1

    cert = core.moving_region_certificate(54, _seed_row(), STEPS, 2, 1, 1, HORIZON)
    on_traj = core.on_trajectory_analysis(
        canon, cert["window_words"], cert["window_word_period"]
    )
    assert on_traj["visited_state_count"] == 2
    assert on_traj["visited_state_bits"] == 1
    assert on_traj["behavioral_state_bits"] == 2
    assert on_traj["observed_window_word_period"] == 2
    assert on_traj["visited_states_are_reachable"] is True

    results = core.run_all()
    env = results["environment"]
    assert env["declared_external_input_offsets"] == [2, 3]
    assert env["input_offsets_nonnegative"] is True
    assert env["actual_boundary_input_stream_set"] == ["10"]
    assert env["actual_boundary_input_stream"] == ["10"] * 20
    orbits = env["constant_input_orbits_from_initial_state"]
    assert orbits["00"]["state_sequence"] == ["11", "01"] * 4
    assert orbits["01"]["state_sequence"] == ["11", "01"] * 4
    assert orbits["10"]["state_sequence"] == ["11", "00"] * 4
    assert orbits["11"]["state_sequence"] == ["11", "00"] + ["10"] * 6
    assert orbits["11"]["tail_constant_last_3"] is True
    zero_bg = env["zero_background_same_perturbation"]
    assert zero_bg["best_candidate_max_defect_cells"] == 30
    assert zero_bg["accepted_bounded_defect_count"] == 0
    assert zero_bg["object_count"] == 0
    assert zero_bg["rejected"] is True
    assert zero_bg["ones_count_by_t"][:6] == [2, 2, 6, 2, 6, 4]
    assert zero_bg["ones_count_by_t"][-2:] == [10, 30]
    assert max(zero_bg["ones_count_by_t"]) == 30


def test_adversarial_frames_windows_speeds():
    results = core.run_all()
    adv = results["adversarial"]

    far = adv["static_far_ahead"]
    assert far["certificate"]["window_words"][:4] == ["00", "10", "01", "11"]
    assert far["minimal_word_period"] == 4
    assert far["defect_cells_inside_window_by_t"] == [0] * 21
    behind = adv["static_behind"]
    assert behind["certificate"]["window_words"][:4] == ["01", "11", "00", "10"]
    assert behind["minimal_word_period"] == 4
    assert behind["defect_cells_inside_window_by_t"] == [0] * 21

    on_path = adv["static_on_path"]
    assert on_path["certificate"]["window_words"][:8] == [
        "11", "00", "10", "11", "00", "01", "10", "11"
    ]
    assert on_path["minimal_word_period"] is None
    assert on_path["defect_cells_inside_window_by_t"][:4] == [2, 1, 0, 0]

    v2 = adv["wrong_speed_v2"]
    assert v2["certificate"]["window_words"][:4] == ["11", "01", "10", "01"]
    assert v2["minimal_word_period"] is None
    assert v2["defect_cells_inside_window_by_t"][:3] == [2, 1, 0]
    vm1 = adv["wrong_speed_vm1"]
    assert vm1["certificate"]["window_words"][:4] == ["11", "10", "00", "10"]
    assert vm1["minimal_word_period"] is None
    assert vm1["defect_cells_inside_window_by_t"][:3] == [2, 0, 0]

    a0 = adv["anchor_shift_w2_v1_at0"]
    assert a0["certificate"]["window_words"][:2] == ["01", "00"]
    assert a0["defect_cells_inside_window_by_t"] == [1] * 9
    a3 = adv["anchor_shift_w2_v1_at3"]
    assert a3["certificate"]["window_words"][:2] == ["10", "10"]
    assert a3["defect_cells_inside_window_by_t"] == [0] * 9

    w3 = adv["wide3_w3_v1_anchor0"]
    assert w3["defect_contained_all_times"] is True
    assert w3["minimal_word_period"] == 2
    w4 = adv["wide4_w4_v1_anchor0"]
    assert w4["defect_contained_all_times"] is True
    assert w4["minimal_word_period"] == 2
    w1 = adv["narrow1_w1_v1_anchor1"]
    assert w1["defect_cells_inside_window_by_t"] == [1] * 9
    assert w1["defect_contained_all_times"] is False

    cost_by_name = {row["name"]: row["cost"] for row in adv["cost_table"]}
    assert cost_by_name["canonical_w2_v1_11"]["q_minimal_states"] == 4
    assert cost_by_name["narrow_w1_v1_1"]["q_minimal_states"] == 2
    assert cost_by_name["wide_w3_v1_011"]["q_minimal_states"] == 8
    assert cost_by_name["wide_w4_v1_0111"]["q_minimal_states"] == 16
    assert cost_by_name["wrong_speed_w2_v2_11"]["transition_entries"] == 32
    assert cost_by_name["static_w2_v0_11"]["transition_entries"] == 16

    refutations = results["certificate"]["velocity_refutation_table"]
    matches = [r["v"] for r in refutations if r["matches"]]
    assert matches == [1]
    assert all(r["matches_expected_true_speed"] for r in refutations)

    # Candidate backgrounds: unique accepted phase; next best defect >= 30.
    cands = results["discovery"]["candidate_backgrounds"]
    accepted = [c for c in cands if c["bounded"] and not c["background_only"]]
    assert len(accepted) == 1
    assert accepted[0]["cycle_id"] == "s4_p4_0001" and accepted[0]["phase"] == 0
    assert min(c["max_defect_cells"] for c in cands if c is not accepted[0]) >= 30

    alt = adv["alternative_objects"]
    left_alt = alt["left_moving_glider"]
    assert left_alt["discovery_moving_count"] == 1
    assert left_alt["object"]["motion"]["velocity"] == "-1"
    assert left_alt["proposed_window"]["boundary_input_stream_set"] == ["01"]
    static_alt = alt["static_bound_defect"]
    assert static_alt["discovery_static_count"] == 1
    assert static_alt["object"]["motion"]["velocity"] == "0"
    assert static_alt["object"]["motion"]["period"] == 4
    assert static_alt["object"]["proposed_window"]["w"] == 5


def test_committed_results_and_manifest():
    results_path = ROOT / LANE / "data/results.json"
    results = json.loads(results_path.read_text(encoding="utf-8"))
    assert results == core.run_all()
    assert results["lane"] == "round9_object_rule54"
    assert results["rule"] == 54
    assert all(row["match"] for row in results["model"]["formula_checks"])
    assert results["scope"]["caps"] == {
        "ring_size": 64,
        "steps": 20,
        "horizon": 20,
        "max_spatial_period": 4,
        "max_temporal_period": 4,
        "max_defect_cells": 4,
        "max_defect_period": 4,
        "max_abs_displacement": 6,
        "max_window_period": 4,
        "widths": [1, 2, 3, 4],
        "velocities": [-2, -1, 0, 1, 2],
        "candidate_velocities": [-2, -1, 0, 1, 2],
        "negative_control_random_seeds": [101, 102, 103],
    }
    assert results["background_cycles"]["count"] == 5
    disc = results["discovery"]
    assert disc["cycle_count"] == 5
    assert disc["candidate_background_count"] == 13
    assert disc["accepted_bounded_defect_count"] == 1
    assert disc["background_only_count"] == 0
    assert len(disc["objects"]) == 1
    assert len(disc["moving_objects"]) == 1
    assert disc["static_objects"] == []

    cert = results["certificate"]
    assert cert["object"]["window"] == {"w": 2, "v": 1, "anchor": 1}
    assert cert["object"]["window_word_period"] == 2
    assert cert["object"]["defect"]["velocity"] == "1"
    assert cert["object"]["defect"]["period"] == 1
    assert cert["object"]["defect"]["shape_offsets_by_phase"] == [[0, 1]]
    assert cert["long_horizon_word_alternates"] is True
    assert cert["long_horizon_input_constant"] is True
    region = cert["region"]
    assert region["spacetime_sha256"] == (
        "2350cbce7a2668190982e01772c705c90fac00594b0ea2934a136a37a5568eb1"
    )
    assert region["window_word_sha256"] == (
        "61afe0d8025864013457d2c4fdefe832cada65fa882e417bd34d581efcc811bb"
    )
    assert region["boundary_input_sha256"] == (
        "7fbf5e11d80445bba73d504518a3b810b2ea1759a29e6f72bf9e9fe952e8467a"
    )
    assert region["boundary_output_sha256"] == (
        "ac7233b4402ccb637d00bb8a8a6c385420800b5713c2814e580e5ea377ea784a"
    )
    assert region["ring_spacetime_sha256"] == (
        "86abc7ec659f80c1652eaaf3b4ad34f003782e46ec8da834ff58811471477ec1"
    )

    assert len(results["transducers"]) == 11
    canon = results["transducers"]["canonical_w2_v1_11"]
    assert canon["reachable_states"] == ["00", "01", "10", "11"]
    assert canon["minimal_states"] == 4
    assert canon["cost"]["state_bits"] == 2
    assert canon["cost"]["interface_bits_per_step"] == 4
    assert canon["cost"]["transition_entries"] == 16
    assert canon["cost"]["program_bits_table_encoding"] == 64
    assert results["transducers"]["canonical_w2_v1_11_leading"]["minimal_states"] == 2
    assert results["transducers"]["canonical_w2_v1_11_trailing"]["minimal_states"] == 4
    assert results["transducers"]["narrow_w1_v1_1"]["minimal_states"] == 2
    assert results["transducers"]["wide_w3_v1_011"]["minimal_states"] == 8
    assert results["transducers"]["wide_w4_v1_0111"]["minimal_states"] == 16

    summary = results["summary"]
    assert summary["transducer_count"] == 11
    assert summary["control_count"] == 13
    assert summary["random_control_count"] == 9
    assert summary["all_random_controls_rejected"] is True
    assert summary["all_controls_rejected_as_objects"] is True
    assert summary["canonical_moving_object_count"] == 1
    assert summary["canonical_static_object_count"] == 0

    manifest = json.loads((ROOT / LANE / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["lane"] == "round9_object_rule54"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == hashlib.sha256(results_path.read_bytes()).hexdigest()
    assert manifest["parameters"] == results["scope"]["caps"]
    expected_sources = [
        "experiments/round9_object_rule54/core.py",
        "experiments/round9_object_rule54/run_all.py",
        "experiments/round9_object_rule54/notes.md",
        "experiments/round9_object_rule54/claims.tsv",
        "tests/test_round9_object_rule54.py",
    ]
    assert sorted(manifest["source_sha256"]) == sorted(expected_sources)
    for rel, want in manifest["source_sha256"].items():
        got = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
        assert got == want, rel


def test_claims_ledger_format():
    path = ROOT / LANE / "claims.tsv"
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        assert reader.fieldnames == CLAIMS_HEADER
        rows = list(reader)
    assert len(rows) == 12
    ids = [r["id"].strip() for r in rows]
    assert len(set(ids)) == len(ids)
    assert ids == [f"{i:02d}" for i in range(1, 13)]
    allowed = {
        "proved", "independently reproduced", "numerically supported",
        "conjectural", "refuted",
    }
    for row in rows:
        assert row["status"].strip() in allowed
        assert row["owner"].strip() == "round9-object-rule54"
        assert row["round"].strip() == "9"
        assert row["claim"].strip() and row["evidence"].strip() and row["source"].strip()
        assert row["assumptions"].strip() and row["strongest_objection"].strip()
