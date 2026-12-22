"""Tests for Round-12 lane `round12-cycle` (certified periodic collision schedule)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round12_cycle import core

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "experiments/round12_cycle"
RESULTS = BASE / "data/results.json"


def _res():
    return json.loads(RESULTS.read_text(encoding="utf-8"))


def test_manifest_and_hashes():
    man = json.loads((BASE / "manifest.json").read_text(encoding="utf-8"))
    assert man["lane"] == "round12-cycle"
    assert man["results_file"] == "data/results.json"
    assert man["results_sha256"] == hashlib.sha256(RESULTS.read_bytes()).hexdigest()
    for rel, want in man["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, rel


def test_core_primitives_and_background():
    assert core.RULE == 54
    assert core.WORD == "00010111"
    assert core.P == 8 and core.S_RAW == 5 and core.S_SIGNED == -3 and core.L_TEMPORAL == 8
    # rule convention
    assert core.rule_bit(54, 0, 0, 1) == 1
    assert core.rule_bit(54, 1, 1, 1) == 0
    # background pure shift: F(w) = shift_5(w) = shift_-3(w)
    fx = core.ring_step(core.WORD_INT, core.RULE, core.P)
    assert fx == core.rotate_int(core.WORD_INT, core.S_RAW, core.P)
    assert fx == core.rotate_int(core.WORD_INT, core.S_SIGNED, core.P)
    # phase advance: F(phase_0) = phase_5
    assert core.ring_step(core.line_phase_row(0, core.P), core.RULE, core.P) == core.line_phase_row(5, core.P)
    # initial configuration total charge closes mod p
    assert sum(e["charge"] for e in core.INITIAL_INTERFACES) % core.P == 0
    assert core.direct_initial_row() == core.row_from_pairs(core.INITIAL_PAIRS)


def test_free_kinematics_live():
    kin = core.derive_free_kinematics(core.KIN_CAP)
    assert kin["failures"] == 0
    assert kin["I1"]["failures"] == 0 and kin["I4"]["failures"] == 0
    assert kin["I1"]["valid_residues"] == [0, 1, 2, 3, 5, 6, 7]
    assert kin["I4"]["valid_residues"] == [0, 1, 3, 4, 5, 7]
    assert kin["I1"]["V_upper_table"]["0"] == [0, 0, -1]
    assert kin["I1"]["V_upper_table"]["7"] == [8, 8, 7]
    assert kin["checks"] == 2353


def test_pair_lookup_and_windows_live():
    kin = core.derive_free_kinematics(core.KIN_CAP)
    core.set_i1_table(kin["I1"]["V_upper_table"])
    pair = core.build_pair_lookup()
    assert pair["outgoing_free_interface_failures"] == 0
    assert pair["outgoing_free_interface_checks"] == 3
    assert pair["rstar"] == 4 and pair["window_steps"] == 5
    traces4 = {d: [int(c) for c in pair["trace_relative_bits"][d]] for d in range(5)}
    traces5 = core.pair_trace_for_rstar(5)
    assert traces4[0] != traces5[0]
    events = core.solve_events(core.BASE_PERIOD)
    assert events == core.EVENTS_BASE
    rows = core.direct_rows(250)
    x0 = rows[0]
    # recurrence at t=250
    assert rows[250] == core.shift_row(x0, core.BASE_SHIFT)
    # base block predicted rows match direct rows exactly
    for t in range(250):
        assert core.predict_base_row(t, events, traces4) == rows[t], t
    # wrong trace r*=5 fails in first window
    assert core.predict_base_row(42, events, {**traces4, 0: traces5[0]}) != rows[42]


def test_prefix_and_spot_live():
    kin = core.derive_free_kinematics(core.KIN_CAP)
    core.set_i1_table(kin["I1"]["V_upper_table"])
    events = core.solve_events(core.BASE_PERIOD)
    traces = {d: [int(c) for c in core.pair_trace_for_rstar(4)[d]] for d in range(5)}
    # prefix through T_verify=2500
    rows = core.direct_rows(2500)
    for t, row in enumerate(rows):
        assert core.predict_row(t, events, traces) == row, t
    # spot at horizon T=100000 (direct evolution only for verification)
    rows100 = core.direct_rows(100000)
    assert core.predict_row(100000, events, traces) == rows100[100000]
    assert core.predict_row(50000, events, traces) == rows100[50000]


def test_committed_results_summary_and_costs():
    r = _res()
    s = r["summary"]
    assert s["rule"] == 54 and s["background_word"] == "00010111"
    assert s["ring_n"] == 320 and s["base_period"] == 250 and s["base_shift"] == 238
    assert s["collisions_per_recurrence_block"] == 4
    assert s["meets_ge2_collisions_per_block"] is True
    assert s["collision_recurrent"] is True
    assert s["periodic_collision_schedule"] is True
    assert s["base_events"] == [42, 87, 132, 163]
    assert s["horizon"] == 100000 and s["t_verify"] == 2500
    assert s["events_up_to_horizon"] == 1600
    assert s["base_block_exact"] is True
    assert s["prefix_exact"] is True
    assert s["spots_exact"] is True
    assert s["recurrence_failures"] == 0
    assert s["negative_controls_refuted"] is True
    assert s["next_block_first_event"]["t_onset"] == 292
    assert s["next_block_first_event"]["x_star"] == 0
    bb = r["base_block_trajectory"]
    assert bb["rows_checked"] == 250 and bb["mismatches"] == 0 and bb["exact"] is True
    pr = r["direct_verification"]["prefix"]
    assert pr["rows_checked"] == 2501 and pr["mismatches"] == 0 and pr["exact"] is True
    sp = r["direct_verification"]["spots"]
    assert sp["spot_times"] == [25000, 50000, 75000, 100000]
    assert sp["mismatches"] == 0 and sp["exact"] is True
    rc = r["recurrence_certificate"]
    assert rc["period"] == 250 and rc["shift"] == 238 and rc["checks"] == 2251
    assert rc["failures"] == 0 and rc["x0_equals_shift_check"] is True
    k = r["free_kinematics"]
    assert k["failures"] == 0 and k["checks"] == 2353
    pl = r["pair_collision_lookup"]
    assert pl["outgoing_free_interface_failures"] == 0
    cost = r["cost"]
    assert cost["hypothetical_direct_full_horizon_cell_steps"] == 320 * 100000
    assert cost["predictor_lattice_steps"] == 0
    assert cost["event_driven_collision_lookups"] == 1600
    assert cost["event_driven_interface_block_advances"] == 2000
    assert cost["event_driven_recurrence_shifts"] == 400
    nc = r["negative_controls"]
    assert nc["all_negative_controls_refuted"] is True
    assert nc["single_cell_flip_100"]["t"] == 1
    assert nc["pre_collision_counters_at_t47"]["refuted"] is True
    assert nc["wrong_pair_trace_rstar5_at_t42"]["refuted"] is True
    assert nc["wrong_i1_counter_at_t60"]["refuted"] is True
    assert nc["shift_237_recurrence_tamper_rejected"] is True
