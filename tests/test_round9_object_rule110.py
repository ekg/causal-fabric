"""Tests for Round-9 lane object-rule110 (constructive Rule-110 object discovery)."""

from __future__ import annotations

import csv
import hashlib
import json
from functools import lru_cache
from pathlib import Path

from experiments.round9_object_rule110 import discovery as disc
from experiments.round9_object_rule110 import rules
from experiments.round9_object_rule110 import run_all
from experiments.round9_object_rule110 import transducer as tr

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round9_object_rule110"


@lru_cache(maxsize=None)
def _joint():
    return disc.joint_analysis()


@lru_cache(maxsize=None)
def _analyses():
    return tr.object_transducer_analyses(_joint()["certificate"])


def test_rule_convention_and_window_dynamics():
    table = [
        rules.rule_output(110, l, c, h)
        for l in (0, 1)
        for c in (0, 1)
        for h in (0, 1)
    ]
    # 000,001,010,011,100,101,110,111 -> 0,1,1,1,0,1,1,0
    assert table == [0, 1, 1, 1, 0, 1, 1, 0]
    # bit-int ring step matches the tuple/local-rule ring step
    for n in (1, 2, 5, 11):
        for x in range(1 << n):
            row = [(x >> i) & 1 for i in range(n)]
            nxt = [
                rules.rule_output(
                    110, row[(i - 1) % n], row[i], row[(i + 1) % n]
                )
                for i in range(n)
            ]
            expected = sum(b << i for i, b in enumerate(nxt))
            assert rules.ring_step_int(x, 110, n, 1) == expected
    # shrink_row is the exact open-cone iteration (no wrapping, no outside cells)
    for row in ([1, 0, 1, 1, 0, 0, 1], [1, 1, 0, 1, 0, 1, 0, 0, 1]):
        for steps in (1, 2, 3):
            shrunk = rules.shrink_row(row, 110, steps)
            assert len(shrunk) == len(row) - 2 * steps
            vals = list(row)
            for _ in range(steps):
                vals = [
                    rules.rule_output(110, vals[j - 1], vals[j], vals[j + 1])
                    for j in range(1, len(vals) - 1)
                ]
            assert list(shrunk) == vals


def test_background_discovery_selects_ether():
    bg = disc.discover_background()
    assert bg["census_failures"] == 0
    assert bg["basin_failures"] == 0
    words = sorted(c["word"] for c in bg["census_candidates"])
    assert words == ["00010011011111", "00101111", "001111011", "0111"]
    fit = bg["observation_fit"]
    scores = {s["word"]: s for s in fit["scores"]}
    assert fit["selected_word"] == "00010011011111"
    assert fit["selected_p"] == 14
    assert fit["selected_s"] == 10
    assert scores["00010011011111"]["agreement_fraction"] == "83/100"
    assert scores["0111"]["agreement_fraction"] == "6599/11200"
    assert scores["00101111"]["agreement_fraction"] == "29233/56000"
    assert bg["background"]["temporal_period"] == 7
    ver = bg["verification"]
    assert ver["minimal_spatial_period"] == 14
    assert ver["F_word_equals_shift_s_word"] is True
    assert ver["F_temporal_period_equals_word"] is True
    assert ver["phase_formula_failures"] == 0
    assert ver["phase_formula_checks"] == 98
    # direct local-simulation consequences
    w = rules.word_to_int("00010011011111")
    assert rules.ring_step_int(w, 110, 14, 1) == rules.shift_int(w, 10, 14)
    assert rules.ring_step_int(w, 110, 14, 7) == w


def test_glider_discovery_species():
    bg = disc.discover_background()["background"]
    gl = disc.discover_gliders(110, bg)
    assert gl["seeds_tested"] == 1680
    assert gl["seeds_accepted"] == 37
    assert gl["seeds_rejected"] == 1643
    assert gl["seeds_with_empty_defect_at_horizon"] == 313
    assert gl["full_shift_failures"] == 0
    assert gl["rigidity_checks"] > 0
    assert gl["species_count"] == 6
    for sp in gl["species"]:
        assert sp["phase_locked"] is True
        assert sp["first_hit"]["full_shift_ok"] is True
        assert (sp["d"] - bg["s"] * sp["q"]) % bg["p"] == 0
    minimal = gl["species"][0]
    assert minimal["q"] == 3
    assert minimal["d"] == 2
    assert minimal["defect_sizes_by_phase"] == [3, 3, 5]
    assert minimal["first_hit"]["seed_len"] == 4
    assert minimal["first_hit"]["seed_offset"] == 12
    assert minimal["first_hit"]["seed_word"] == "0111"
    assert minimal["first_hit"]["t0"] == 0


def test_certificate_structure_and_periodicity():
    joint = _joint()
    cert = joint["certificate"]
    mf = cert["moving_frame"]
    assert mf["window_width_w"] == 7
    assert mf["a0_absolute"] == 569
    assert mf["schedule_increments"] == [0, 1, 1]
    assert mf["velocity_lab"] == "2/3"
    assert mf["exterior_defect_cells_over_cycle"] == 0
    per = cert["periodicity"]
    assert per["temporal_period_q"] == 3
    assert per["spacetime_translation"] == {"displacement_d": 2, "time_q": 3}
    assert per["spacetime_translation_failures"] == 0
    assert per["spacetime_translation_checks"] == 58
    assert per["comoving_window_period_failures"] == 0
    assert per["comoving_window_cycle"] == ["1110111", "1011101", "1101110"]
    assert per["block_frame_fixed_point"] is True
    assert cert["object_state"]["xstar_bits"] == [1, 1, 1, 0, 1, 1, 1]
    assert cert["object_state"]["xstar_int_LSB_first"] == 119
    assert cert["object_state"]["block_fixed_point_check"] is True
    streams = cert["boundary_streams"]
    assert streams["block_step"]["u_word_int_LSB_first"] == 36
    assert streams["block_step"]["y_word_int_LSB_first"] == 55
    assert streams["block_step"]["constant_over_blocks"] is True
    assert streams["block_step"]["constant_stream_failures"] == 0
    assert streams["per_lab_step"]["incoming_cells"] == [[0, 0], [1, 1], [1, 1]]
    assert streams["per_lab_step"]["outgoing_edge_pair"] == [[1, 1], [1, 1], [1, 0]]
    assert streams["per_lab_step"]["incoming_minimal_period"] == 3
    assert streams["per_lab_step"]["outgoing_edge_minimal_period"] == 3
    # hashes are exact hashes of the declared serializations
    hashes = cert["hashes"]
    assert hashes["comoving_window_cycle_sha256"] == rules.sha256_text(
        "\n".join(per["comoving_window_cycle"])
    )
    assert cert["initial_state"]["initial_window_bits"] == "1110111"
    assert cert["initial_state"]["initial_window_sha256"] == rules.sha256_text(
        "1110111"
    )
    for value in hashes.values():
        assert len(value) == 64
    assert cert["velocity_in_ether_frame"]["displacement_per_period"] == -28
    assert cert["velocity_in_ether_frame"]["phase_lock_congruence"] is True


def test_minimal_window_width():
    joint = _joint()
    narrow = tr.narrow_window_table(joint["certificate"])
    by_w = {row["window_width_w"]: row for row in narrow["table"]}
    assert by_w[7]["contains_defect_all_phases"] is True
    assert by_w[7]["min_total_exterior_defect_cells_over_cycle"] == 0
    expected_exterior = {1: 8, 2: 7, 3: 6, 4: 4, 5: 2, 6: 1}
    for w, val in expected_exterior.items():
        assert by_w[w]["min_total_exterior_defect_cells_over_cycle"] == val
        assert by_w[w]["contains_defect_all_phases"] is False
    assert narrow["block_time_defect_span_width"] == 4
    scan = joint["frame_width_table"]["selected_exact_scan"]
    assert scan["min_width"] == 7
    assert scan["method"] == "exhaustive_offset_scan"


def test_frame_alternatives():
    table = _joint()["frame_width_table"]
    widths = table["width_by_velocity_and_horizon"]
    assert widths["2/3"] == {"3": 7, "6": 7, "9": 7, "12": 7}
    assert widths["0"] == {"3": 8, "6": 10, "9": 12, "12": 14}
    assert widths["1/3"]["12"] == 10
    assert widths["1"]["12"] == 11
    assert widths["-1"]["12"] == 24
    inadmissible = {row["velocity"] for row in table["inadmissible_frames"]}
    assert inadmissible == {"10", "-4"}


def test_valid_block_pairs_and_alternatives():
    joint = _joint()
    grid = joint["valid_block_pairs"]
    assert grid["valid_pairs"] == [
        {"q": 3, "d": 2},
        {"q": 6, "d": 4},
        {"q": 9, "d": 6},
    ]
    assert grid["minimal_pair"] == {"q": 3, "d": 2}
    costs = tr.block_pair_alternative_costs(
        joint["certificate"], grid["valid_pairs"]
    )
    assert [row["q"] for row in costs] == [3, 6, 9]
    assert costs[0]["quotient_computed"] is True
    assert costs[0]["quotient_states_full"] == 128
    assert costs[0]["input_bits_per_block"] == 6
    assert costs[0]["clock_bits"] == 2
    assert costs[1]["quotient_computed"] is False
    assert costs[1]["input_alphabet_size"] == 4096
    assert costs[2]["input_bits_per_block"] == 18


def test_behavioral_quotients():
    an = _analyses()
    sets = an["declared_initial_state_sets"]
    assert sets["Omega_all"]["states"] == 128
    assert sets["Omega_all"]["quotient_states"] == 128
    assert sets["Omega_all"]["state_bits"] == 7
    assert sets["Omega_reach_from_xstar"]["states"] == 112
    assert sets["Omega_reach_from_xstar"]["quotient_states"] == 112
    assert sets["Omega_all_natural_input_only"]["quotient_states"] == 128
    assert sets["Omega_object_orbit"]["quotient_states"] == 1
    assert sets["Omega_object_orbit"]["state_bits"] == 0
    widths = {
        row["window_width_w"]: row for row in an["width_scan_full_quotients"]
    }
    assert {w: widths[w]["quotient_states_full"] for w in (7, 8, 9, 10)} == {
        7: 128,
        8: 256,
        9: 504,
        10: 973,
    }
    assert [widths[w]["residual_memory_bits_beyond_output"] for w in (7, 8, 9, 10)] == [
        1, 2, 3, 4
    ]
    # recompute the w=7 full quotient independently from the built transducer
    m = tr.build_block_transducer(110, 3, 2, 7, "layers")
    q = tr.moore_quotient(
        m["transitions"],
        m["outputs"],
        list(range(m["state_count"])),
        list(range(m["input_alphabet_size"])),
    )
    assert q["quotient_states"] == 128
    assert q["iterations"] == 2
    gen = an["minimal_stream_generators"]
    assert gen["per_lab_step_stream"]["minimal_stream_period_states"] == 3
    assert gen["per_lab_step_stream"]["state_bits"] == 2
    assert gen["block_step_stream"]["minimal_stream_period_states"] == 1
    assert gen["object_orbit_block_frame"]["state_bits"] == 0


def test_functional_input_and_output_ports():
    an = _analyses()
    inp = an["functional_input_ports"]
    assert inp["declared_input_bits"] == 6
    assert inp["functional_influence_exists_by_input_bit"] == [
        False,
        True,
        True,
        True,
        True,
        True,
    ]
    assert inp["functional_input_bits"] == [1, 2, 3, 4, 5]
    assert inp["functional_input_bit_count"] == 5
    assert inp["reduced_quotient_states"] == 128
    out = an["output_ports"]
    assert out["full_quotient_states"] == 128
    assert [row["quotient_states"] for row in out["drop_one_bit"]] == [
        64,
        111,
        127,
        128,
        128,
        128,
    ]
    assert out["minimal_output_bit_count_preserving_quotient"] == 4
    assert out["minimal_output_subsets"] == [[0, 1, 2, 3], [0, 1, 2, 4]]
    sens = {row["window_width_w"]: row for row in an["output_convention_sensitivity"]}
    assert sens[7]["layers_quotient_states"] == 128
    assert sens[7]["edges_quotient_states"] == 88


def test_sensors_actuators_environment():
    an = _analyses()
    sensors = an["sensors"]
    assert sensors["lag0_input_independent"] is True
    per_bit = {row["input_bit"]: row for row in sensors["per_input_channel"]}
    assert per_bit[0]["influenced_channel_count"] == 0
    assert per_bit[0]["earliest_output_block_lag"] is None
    for bit in (1, 2, 3, 4, 5):
        assert per_bit[bit]["earliest_output_block_lag"] == 1
        assert per_bit[bit]["influenced_channel_count"] > 0
    act = an["actuators"]
    assert act["distinct_lag0_output_words_across_states"] == 64
    assert act["orbit_periods_under_natural_input"] == {"1": 128}
    assert len(act["fixed_points_under_natural_input"]) == 9
    assert [e["changed_channel_count"] for e in act["state_bit_flip_effects_from_xstar"]] == [
        5,
        5,
        10,
        10,
        13,
        10,
        13,
    ]
    env = an["environment"]
    assert env["natural_input_word"] == 36
    assert env["single_block_preserving_count"] == 18
    assert env["single_block_perturbation_recovery"]["recovered_within_horizon"] == 18
    assert env["examples"]["all_zero"]["state_after_horizon"] == 0
    assert env["examples"]["all_one"]["state_after_horizon"] == 50
    land = an["fixed_point_landscape"]
    assert land["fixed_point_count"] == 9
    assert land["xstar_is_fixed_point"] is True
    assert land["xstar_basin_size"] == 1
    assert land["basin_sizes"]["31"] == 58
    assert land["all_orbits_cycle_period_1"] is True


def test_species_and_window_alternatives():
    joint = _joint()
    widths = [
        (row["q"], row["d"], row["window_width"])
        for row in joint["species_widths"]
    ]
    assert widths == [
        (3, 2, 7),
        (3, 2, 12),
        (3, 2, 12),
        (7, 0, 15),
        (7, 0, 15),
        (3, 2, 16),
    ]
    selected = joint["selected_species"]
    assert selected["window_width"] == 7
    assert selected["first_hit"]["t0"] == 0


def test_negative_controls():
    joint = _joint()
    bg = joint["background_report"]["background"]
    gl = joint["glider_report"]
    cert = joint["certificate"]
    neg = tr.negative_controls(110, bg, gl, cert)
    rej = neg["rule110_seed_rejection"]
    assert rej["single_cell_tests"]["tested"] == 14
    assert rej["single_cell_tests"]["accepted"] == 0
    assert rej["seeds_rejected"] == 1643
    r30 = neg["rule30_growth_control"]
    assert r30["seeds_tested"] == 120
    assert r30["seeds_accepted"] == 0
    assert r30["species_count"] == 0
    rnd = neg["random_ring_translation_control"]
    assert rnd["rows_with_any_valid_block_pair"] == 0
    assert rnd["rows_with_bounded_defect_span_at_t0"] == 0
    win = neg["random_window_fixed_point_control"]
    assert win["object_xstar_is_fixed"] is True
    assert 0 <= win["random_windows_fixed_under_natural_input"] <= win["trials"]


def test_committed_results_claims_and_manifest():
    results_path = LANE / "data/results.json"
    manifest_path = LANE / "manifest.json"
    committed = json.loads(results_path.read_text())
    manifest = json.loads(manifest_path.read_text())
    assert manifest["lane"] == "round9_object_rule110"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == hashlib.sha256(
        results_path.read_bytes()
    ).hexdigest()
    for rel, want in manifest["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert hashlib.sha256(path.read_bytes()).hexdigest() == want, rel
    assert "tests/test_round9_object_rule110.py" in manifest["source_sha256"]
    # Committed results are exactly reproducible by the committed code.
    recomputed = run_all.collect()
    text = json.dumps(recomputed, indent=2, sort_keys=True) + "\n"
    assert hashlib.sha256(text.encode("ascii")).hexdigest() == manifest["results_sha256"]
    # Key committed values are present and consistent with the ledger.
    assert committed["background_discovery"]["background"]["word"] == "00010011011111"
    assert committed["certificate"]["moving_frame"]["window_width_w"] == 7
    assert committed["checks_summary"]["glider_seeds_accepted"] == 37
    with (LANE / "claims.tsv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f, delimiter="\t"))
    assert rows[0] == [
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
    assert len(rows) == 16
    for row in rows[1:]:
        assert len(row) == 9
        assert row[7] == "round9-object-rule110"
        assert row[8] == "9"
        assert row[2] in {
            "proved",
            "independently reproduced",
            "numerically supported",
            "conjectural",
            "refuted",
        }
