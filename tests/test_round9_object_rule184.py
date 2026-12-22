"""Tests for the Round-9 Rule-184 particle discovery lane."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

from experiments.round9_object_rule184 import core

ROOT = Path(__file__).resolve().parents[1]
LANE = "experiments/round9_object_rule184"
CLAIMS_HEADER = [
    "id", "claim", "status", "evidence", "source", "assumptions",
    "strongest_objection", "owner", "round",
]


def test_rule184_truth_table_is_traffic_rule():
    expected = {
        (0, 0, 0): 0, (0, 0, 1): 0, (0, 1, 0): 0, (0, 1, 1): 1,
        (1, 0, 0): 1, (1, 0, 1): 1, (1, 1, 0): 0, (1, 1, 1): 1,
    }
    for (l, c, h), val in expected.items():
        assert core.rule_bit(184, l, c, h) == val
        formula = (l & (1 - c)) | (c & h) | (l & h)
        assert formula == val
    # Repo rule conventions from context.md.
    assert core.rule_bit(90, 1, 0, 0) == 1 and core.rule_bit(90, 0, 0, 1) == 1
    assert core.rule_bit(90, 1, 1, 0) == 1 and core.rule_bit(90, 1, 1, 1) == 0
    assert core.rule_bit(102, 0, 1, 0) == 1 and core.rule_bit(102, 0, 0, 1) == 1
    assert core.rule_bit(170, 0, 0, 1) == 1 and core.rule_bit(170, 0, 0, 0) == 0


def test_single_car_exact_trajectory_and_certificate():
    sim = core.simulate_line(184, [0], 16)
    for t in range(17):
        nonzero = [
            i for i in range(sim["lo"], sim["hi"] + 1)
            if core.bit_at(sim, t, i)
        ]
        assert nonzero == [t]
        assert core.window_word(sim, t, t, 2) == (1, 0)
        assert core.bit_at(sim, t, t + 2) == 0
        assert core.bit_at(sim, t, t + 3) == 0

    cert = core.moving_region_certificate(184, [0], 16, 2, 1, 0, 16)
    assert cert["window"] == {"w": 2, "v": 1, "anchor": 0}
    assert cert["window_words"] == ["10"] * 17
    assert cert["boundary_input_stream"] == ["00"] * 16
    assert cert["boundary_output_stream"] == ["10"] * 16
    assert cert["input_offsets"] == [2, 3]
    assert cert["spacetime_cell_count"] == 34
    # Independent serialization of the exact spacetime cells.
    lines = ["rule=184;w=2;v=1;anchor=0;T=16"]
    for t in range(17):
        for j in range(2):
            i = t + j
            bit = 1 if i == t else 0
            lines.append(f"{i},{t},{bit}")
    text = "\n".join(lines) + "\n"
    assert cert["spacetime_sha256"] == hashlib.sha256(text.encode()).hexdigest()
    word_text = "\n".join(f"{t},10" for t in range(17)) + "\n"
    assert cert["window_word_sha256"] == hashlib.sha256(word_text.encode()).hexdigest()

    table = {row["v"]: row for row in core.velocity_refutation_table(
        sim, 0, 2, 1, [-2, -1, 0, 1, 2], 1
    )}
    assert table[1]["matches"] is True
    for v in (-2, -1, 0, 2):
        assert table[v]["matches"] is False
        assert table[v]["matches_expected_true_speed"] is True
    assert table[0]["word_t1_at_anchor_plus_v"] == "01"
    assert table[2]["word_t1_at_anchor_plus_v"] == "00"


def test_discovery_single_car_rigid_windows():
    sim = core.simulate_line(184, [0], 16)
    disc = core.discover_rigid_windows(
        sim,
        widths=[1, 2, 3, 4],
        velocities=[-2, -1, 0, 1, 2],
        max_period=3,
        horizon=16,
        onsets=[0],
    )
    assert disc["scanned_candidates"] == 710
    expected = set()
    for w in range(1, 5):
        for j in range(w):
            pattern = "0" * j + "1" + "0" * (w - 1 - j)
            expected.add((0, w, 1, 1, pattern, (-j,)))
    got = {
        (r["onset"], r["w"], r["v"], r["p"], r["pattern"], tuple(r["anchors"]))
        for r in disc["records"]
    }
    assert got == expected
    assert all(r["moving"] and r["anchor_count"] == 1 for r in disc["records"])
    assert [r for r in disc["records"] if not r["moving"]] == []
    assert sorted({r["v"] for r in disc["records"]}) == [1]
    assert sorted({r["p"] for r in disc["records"]}) == [1]

    zero_disc = core.discover_rigid_windows(
        core.simulate_line(184, [], 16),
        widths=[1, 2, 3, 4], velocities=[-2, -1, 0, 1, 2],
        max_period=3, horizon=16, onsets=[0],
    )
    assert zero_disc["records"] == []

    loc = core.trajectory_localization(sim, 0, 16, 0, 1, 2)
    assert loc["localized"] is True and loc["max_outside"] == 0


def test_window_interface_and_transducer_minimization():
    assert core.window_interface(2, 1)["input_offsets"] == [2, 3]
    assert core.window_interface(2, 0)["input_offsets"] == [-1, 2]
    assert core.window_interface(2, 2)["input_offsets"] == [2, 3, 4]
    assert core.window_interface(2, -1)["input_offsets"] == [-2, -1]
    assert core.window_interface(1, 1)["input_offsets"] == [1, 2]

    t = core.build_window_transducer(184, 2, 1, (1, 0), output_mode="window_word")
    assert t["reachable_states"] == ["01", "10", "11"]
    assert t["minimal_states"] == 3
    assert t["cost"] == {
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
    tbl = t["reachable_transition_table"]
    assert tbl["10"] == {"00": "10", "01": "10", "10": "10", "11": "11"}
    assert tbl["01"] == {"00": "01", "01": "01", "10": "10", "11": "11"}
    assert tbl["11"] == tbl["01"]

    lead = core.build_window_transducer(184, 2, 1, (1, 0), output_mode="leading_bit")
    assert lead["minimal_states"] == 2
    assert lead["cost"]["state_bits"] == 1
    assert lead["cost"]["output_bits_per_step"] == 1
    assert lead["cost"]["interface_bits_per_step"] == 3
    assert lead["cost"]["transition_entries"] == 8
    assert any(members == ["01", "11"] for members in lead["minimal_class_members"].values())
    trail = core.build_window_transducer(184, 2, 1, (1, 0), output_mode="trailing_bit")
    assert trail["minimal_states"] == 3
    assert trail["cost"]["output_bits_per_step"] == 1
    assert trail["cost"]["transition_entries"] == 12

    sensors = core.sensor_analysis(t)
    assert sensors["max_distinct_next_states"] == 3
    assert sensors["min_input_symbols_needed"] == 3
    assert sensors["min_input_bits_needed"] == 2
    assert sensors["interface_is_minimal"] is True
    assert sensors["per_state"]["10"]["min_input_bits_for_state"] == 1
    assert sensors["per_state"]["01"]["min_input_bits_for_state"] == 2
    assert sensors["per_state"]["11"]["min_input_bits_for_state"] == 2
    assert all(all(v["bit_sensitive"]) for v in sensors["per_state"].values())

    am = core.actuator_and_memory_analysis(t)
    assert am["residual_memory_bits"] == 2
    assert am["reachable_readout_values"] == 3
    assert set(am["minimal_outputs"].values()) == {"01", "10", "11"}
    assert am["output_change_inputs_from_state"]["10"] == ["11"]
    assert am["output_change_inputs_from_state"]["01"] == ["10", "11"]
    assert am["output_change_inputs_from_state"]["11"] == ["00", "01", "10"]


def test_static_and_wrong_speed_and_wide_transducers():
    assert core.static_boundary_decay(184, 2, (1, 0), 4)["zero_input_sequence"] == [
        "10", "01", "00", "00", "00",
    ]

    static_t = core.build_window_transducer(184, 2, 0, (1, 0))
    assert static_t["input_offsets"] == [-1, 2]
    assert static_t["reachable_state_count"] == 4
    assert static_t["cost"]["transition_entries"] == 16

    v2_t = core.build_window_transducer(184, 2, 2, (1, 0))
    assert v2_t["input_offsets"] == [2, 3, 4]
    assert v2_t["reachable_state_count"] == 4
    assert v2_t["cost"]["transition_entries"] == 32
    vm1_t = core.build_window_transducer(184, 2, -1, (1, 0))
    assert vm1_t["input_offsets"] == [-2, -1]
    assert vm1_t["reachable_states"] == ["00", "01", "10"]

    w1 = core.build_window_transducer(184, 1, 1, (1,))
    assert w1["input_offsets"] == [1, 2]
    assert w1["reachable_states"] == ["0", "1"]
    assert w1["cost"]["q_minimal_states"] == 2
    assert w1["cost"]["state_bits"] == 1
    assert w1["cost"]["transition_entries"] == 8
    w3 = core.build_window_transducer(184, 3, 1, (1, 0, 0))
    assert w3["input_offsets"] == [3, 4]
    assert w3["reachable_state_count"] == 6
    assert w3["cost"]["state_bits"] == 3
    assert w3["cost"]["transition_entries"] == 24
    w4 = core.build_window_transducer(184, 4, 1, (1, 0, 0, 0))
    assert w4["input_offsets"] == [4, 5]
    assert w4["reachable_state_count"] == 10
    assert w4["cost"]["state_bits"] == 4
    assert w4["cost"]["transition_entries"] == 40

    canon = core.build_window_transducer(184, 2, 1, (1, 0))
    lead01 = core.build_window_transducer(184, 2, 1, (0, 1))
    assert lead01["reachable_states"] == canon["reachable_states"]
    assert lead01["cost"] == canon["cost"]

    on_path = core.moving_region_certificate(184, [0], 16, 2, 0, 0, 6)
    assert on_path["window_words"] == ["10", "01", "00", "00", "00", "00", "00"]
    assert len(set(on_path["window_words"])) > 1
    far = core.moving_region_certificate(184, [0], 16, 2, 0, 12, 4)
    behind = core.moving_region_certificate(184, [0], 16, 2, 0, -6, 4)
    assert far["window_words"] == ["00"] * 5
    assert behind["window_words"] == ["00"] * 5
    v2_cert = core.moving_region_certificate(184, [0], 16, 2, 2, 0, 6)
    vm1_cert = core.moving_region_certificate(184, [0], 16, 2, -1, 0, 6)
    assert v2_cert["window_words"] == ["10"] + ["00"] * 6
    assert vm1_cert["window_words"] == ["10"] + ["00"] * 6


def test_adjacent_interaction_cases():
    sim_adj = core.simulate_line(184, [0, 1], 16)
    positions = [
        [i for i in range(sim_adj["lo"], sim_adj["hi"] + 1) if core.bit_at(sim_adj, t, i)]
        for t in range(4)
    ]
    assert positions == [[0, 1], [0, 2], [1, 3], [2, 4]]

    disc_adj = core.discover_rigid_windows(
        sim_adj, widths=[1, 2, 3, 4], velocities=[-2, -1, 0, 1, 2],
        max_period=3, horizon=16, onsets=[0, 1, 2, 3],
    )
    assert len(disc_adj["records"]) == 43
    assert all(r["moving"] for r in disc_adj["records"])
    onset0 = {
        (r["w"], r["v"], r["pattern"], tuple(r["anchors"]))
        for r in disc_adj["records"] if r["onset"] == 0
    }
    assert onset0 == {
        (1, 1, "1", (1,)),
        (2, 1, "10", (1,)),
        (3, 1, "100", (1,)),
        (4, 1, "1000", (1,)),
    }
    collapsed = core.collapse_minimal_onset(disc_adj["records"])
    assert len(collapsed) == 15
    w2_onset1 = [
        r for r in collapsed
        if r["onset"] == 1 and r["w"] == 2 and r["pattern"] == "10"
    ]
    assert len(w2_onset1) == 1 and w2_onset1[0]["anchors"] == [-1, 1]

    sim_gap = core.simulate_line(184, [0, 2], 16)
    disc_gap = core.discover_rigid_windows(
        sim_gap, widths=[1, 2, 3, 4], velocities=[-2, -1, 0, 1, 2],
        max_period=3, horizon=16, onsets=[0, 1, 2, 3],
    )
    assert len(disc_gap["records"]) == 52
    w2_gap = [
        r for r in disc_gap["records"]
        if r["onset"] == 0 and r["w"] == 2 and r["pattern"] == "10"
    ]
    assert len(w2_gap) == 1 and w2_gap[0]["anchors"] == [0, 2]
    assert len(core.collapse_minimal_onset(disc_gap["records"])) == 13
    assert all(r["moving"] for r in disc_gap["records"])

    sim_trig = core.simulate_line(184, [0, 2, 3], 4)
    assert core.word_str(core.window_word(sim_trig, 0, 0, 2)) == "10"
    assert core.word_str(tuple(core.bit_at(sim_trig, 0, 2 + k) for k in range(2))) == "11"
    assert core.word_str(core.window_word(sim_trig, 1, 1, 2)) == "11"


def test_controls_negative_and_sign_controls():
    # Rule 0 and empty seed: no objects.
    empty = core.discover_rigid_windows(
        core.simulate_line(184, [], 16),
        widths=[1, 2, 3, 4], velocities=[-2, -1, 0, 1, 2],
        max_period=3, horizon=16, onsets=[0, 1],
    )
    assert empty["records"] == []
    rule0 = core.discover_rigid_windows(
        core.simulate_line(0, [0], 16),
        widths=[1, 2, 3, 4], velocities=[-2, -1, 0, 1, 2],
        max_period=3, horizon=16, onsets=[0, 1],
    )
    assert rule0["records"] == []

    # Rule 204: static only.
    rule204 = core.discover_rigid_windows(
        core.simulate_line(204, [0], 16),
        widths=[1, 2, 3, 4], velocities=[-2, -1, 0, 1, 2],
        max_period=3, horizon=16, onsets=[0, 1],
    )
    assert len(rule204["records"]) == 20
    assert all(not r["moving"] and r["v"] == 0 for r in rule204["records"])
    assert len(core.collapse_minimal_onset(rule204["records"])) == 10

    # Rule 170: left-shift sign control.
    rule170 = core.discover_rigid_windows(
        core.simulate_line(170, [0], 16),
        widths=[1, 2, 3, 4], velocities=[-2, -1, 0, 1, 2],
        max_period=3, horizon=16, onsets=[0, 1],
    )
    assert all(r["moving"] and r["v"] == -1 for r in rule170["records"])
    assert len(rule170["records"]) == 20
    assert len(core.collapse_minimal_onset(rule170["records"])) == 10

    # Rule 90: rigidity false positives (edge rays), removed by localization.
    sim90 = core.simulate_line(90, [0], 16)
    for t in range(17):
        assert core.bit_at(sim90, t, t) == 1
        assert core.bit_at(sim90, t, -t) == 1
    rule90 = core.discover_rigid_windows(
        sim90, widths=[1, 2, 3, 4], velocities=[-2, -1, 0, 1, 2],
        max_period=3, horizon=16, onsets=[0, 1],
    )
    assert len(rule90["records"]) == 48
    assert len(core.collapse_minimal_onset(rule90["records"])) == 34
    assert sorted({r["v"] for r in rule90["records"]}) == [-1, 1]
    loc90 = core.trajectory_localization(sim90, 0, 16, 0, 1, 1)
    assert loc90["localized"] is False and loc90["max_outside"] > 0
    for rec in core.collapse_minimal_onset(rule90["records"]):
        loc = core.trajectory_localization(
            sim90, rec["onset"], 16, rec["anchors"][0], rec["v"], rec["w"]
        )
        assert loc["localized"] is False

    # All-ones background with a single hole: complement particle moves left.
    sim_hole = core.simulate_line(184, [0], 8, background=1)
    for t in range(9):
        holes = [i for i in range(sim_hole["lo"], sim_hole["hi"] + 1)
                 if core.bit_at(sim_hole, t, i) != 1]
        assert holes == [-t]
    disc_hole = core.discover_rigid_windows(
        sim_hole, widths=[1, 2], velocities=[-2, -1, 0, 1, 2],
        max_period=2, horizon=8, onsets=[0],
    )
    assert len(disc_hole["records"]) == 3
    assert all(r["moving"] and r["v"] == -1 for r in disc_hole["records"])
    assert [r for r in disc_hole["records"] if not r["moving"]] == []


def test_committed_results_and_manifest():
    results_path = ROOT / LANE / "data/results.json"
    results = json.loads(results_path.read_text(encoding="utf-8"))
    assert results["lane"] == "round9_object_rule184"
    assert results["rule"] == 184
    assert all(row["match"] for row in results["model"]["traffic_semantics_checks"])
    assert results["scope"]["caps"] == {
        "steps": 16,
        "horizon": 16,
        "certificate_horizon": 16,
        "widths": [1, 2, 3, 4],
        "velocities": [-2, -1, 0, 1, 2],
        "max_period": 3,
        "single_car_onsets": [0],
        "interaction_onsets": [0, 1, 2, 3],
        "control_onsets": [0, 1],
        "anchor_scan": (
            "all anchors with the t=0 window inside the finite simulated range; "
            "windows may leave the range later because bit_at is exact background there"
        ),
        "localization_filter": (
            "support_outside_window(sim,t,anchor,v,w)==0 for all t in [onset,horizon]"
        ),
    }
    sc = results["single_car"]
    assert sc["discovery_scanned_candidates"] == 710
    assert sc["discovery_record_count"] == 10
    assert sc["moving_record_count"] == 10
    assert sc["static_record_count"] == 0
    assert sc["distinct_moving_velocities"] == [1]
    assert sc["distinct_moving_periods"] == [1]
    assert sc["distinct_moving_widths"] == [1, 2, 3, 4]
    assert sc["exact_single_one_at_t"] is True
    assert sc["canonical_w2_v1_localization"]["localized"] is True

    cert = results["certificate"]["region"]
    assert cert["spacetime_sha256"] == (
        "6160a7d70b9e5d90655a1b75f3aca00742258941e209b094d84adac89a070fcb"
    )
    assert cert["window_word_sha256"] == (
        "bc9c687782e01710176f842327db2e1d42e1a90fd535e302cae22757cdbe11aa"
    )
    assert results["certificate"]["long_horizon_word_constant"] is True
    assert results["certificate"]["long_horizon_input_constant"] is True

    assert len(results["transducers"]) == 10
    canon = results["transducers"]["canonical_w2_v1_10"]
    assert canon["reachable_states"] == ["01", "10", "11"]
    assert canon["minimal_states"] == 3
    assert canon["cost"]["state_bits"] == 2
    assert results["transducers"]["canonical_w2_v1_10_leading"]["minimal_states"] == 2
    assert results["transducers"]["narrow_w1_v1_1"]["cost"]["state_bits"] == 1
    assert results["transducers"]["wide_w3_v1_100"]["reachable_state_count"] == 6
    assert results["transducers"]["wide_w4_v1_1000"]["reachable_state_count"] == 10

    adv = results["adversarial"]
    assert adv["static_far_ahead_zero_signal"]["all_window_words_zero"] is True
    assert adv["static_behind_zero_signal"]["all_window_words_zero"] is True
    assert adv["static_on_path_transient"]["periodic_from_t0"] is False
    assert adv["wrong_speed_v2"]["periodic_from_t0"] is False
    assert adv["wrong_speed_vm1"]["periodic_from_t0"] is False
    assert adv["sensor_trigger_witness"]["matches_transition"] is True
    inter = adv["interaction_cases"]
    assert inter["adjacent_pair_11"]["onset0_moving_count"] == 4
    assert inter["two_cars_gap_101"]["onset0_moving_count"] == 13
    assert inter["sensor_trigger_1011"]["onset0_moving_count"] == 4
    assert all(v["static_record_count"] == 0 for v in inter.values())

    controls = results["controls"]
    assert controls["rule184_empty_seed"]["record_count"] == 0
    assert controls["rule0_single_car_seed"]["raw_record_count"] == 0
    assert controls["rule204_single_car_seed"]["raw_record_count"] == 20
    assert controls["rule204_single_car_seed"]["collapsed_record_count"] == 10
    assert controls["rule204_single_car_seed"]["localized_moving_count"] == 0
    assert controls["rule204_single_car_seed"]["localized_static_count"] == 10
    assert controls["rule170_single_car_seed"]["collapsed_moving_velocities"] == [-1]
    assert controls["rule170_single_car_seed"]["localized_moving_count"] == 10
    r90 = controls["rule90_single_car_seed"]
    assert r90["raw_record_count"] == 48
    assert r90["collapsed_record_count"] == 34
    assert r90["localized_record_count"] == 0
    assert r90["nonlocalized_record_count"] == 34
    hole = controls["rule184_all_ones_bg_single_hole"]
    assert hole["hole_velocity"] == -1
    assert hole["moving_velocities"] == [-1]
    assert hole["static_records"] == []

    manifest = json.loads((ROOT / LANE / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["lane"] == "round9_object_rule184"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == hashlib.sha256(results_path.read_bytes()).hexdigest()
    assert manifest["parameters"] == results["scope"]["caps"]
    expected_sources = [
        "experiments/round9_object_rule184/core.py",
        "experiments/round9_object_rule184/run_all.py",
        "experiments/round9_object_rule184/notes.md",
        "experiments/round9_object_rule184/claims.tsv",
        "tests/test_round9_object_rule184.py",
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
    assert all(cid and not cid.startswith("R9OBJ184-") for cid in ids)
    allowed = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    for row in rows:
        assert row["status"].strip() in allowed
        assert row["owner"].strip() == "round9-object-rule184"
        assert row["round"].strip() == "9"
        assert row["claim"].strip() and row["evidence"].strip() and row["source"].strip()
        assert row["strongest_objection"].strip()
