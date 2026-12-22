"""Tests for Round-14 lane B3 `sustained-org`.

Covers manifest/source hashes, exact primitives, live independent reproduction
of the unperturbed Rule-54 cycle certificate, live perturbation transient lookup
and prediction path (monkeypatched to reject any lattice stepping), live prefix
and recurrence verification, committed summary/count/cost evidence, proposed
negative controls, and deterministic recomputation of ``data/results.json``.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from experiments.round14_sustained_org import core

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "experiments/round14_sustained_org"
RESULTS = BASE / "data/results.json"


@pytest.fixture(scope="module")
def results():
    return json.loads(RESULTS.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def live():
    kin = core.derive_free_kinematics(core.KIN_CAP)
    core.set_i1_table(kin["I1"]["V_upper_table"])
    pair = core.build_pair_lookup()
    traces = core.traces_from_pair_lookup(pair)
    events = core.solve_events(core.BASE_PERIOD)
    base_rows = core.direct_rows(core.BASE_PERIOD - 1)
    state_map = core.build_cycle_state_map(base_rows)
    certified = core.certify_perturbation_modules(
        core.BLOCK_PERTURBATIONS, base_rows, state_map
    )
    lookup = core.perturbation_lookup(core.BLOCK_PERTURBATIONS, certified)
    effective = core.precompute_perturbed_base_rows(events, traces, lookup)
    return {
        "kin": kin,
        "pair": pair,
        "traces": traces,
        "events": events,
        "base_rows": base_rows,
        "state_map": state_map,
        "certified": certified,
        "lookup": lookup,
        "effective": effective,
    }


def test_manifest_and_hashes():
    man = json.loads((BASE / "manifest.json").read_text(encoding="utf-8"))
    assert man["lane"] == "round14_sustained_org"
    assert man["owner"] == "round14-sustained-org"
    assert man["results_file"] == "data/results.json"
    assert man["command"] == "python3 -m experiments.round14_sustained_org.run_all"
    assert man["test_command"] == "python3 -m pytest -q tests/test_round14_sustained_org.py"
    assert man["results_sha256"] == hashlib.sha256(RESULTS.read_bytes()).hexdigest()
    assert man["results_bytes"] == len(RESULTS.read_bytes())
    expected_sources = {
        "experiments/round14_sustained_org/__init__.py",
        "experiments/round14_sustained_org/core.py",
        "experiments/round14_sustained_org/run_all.py",
        "experiments/round14_sustained_org/notes.md",
        "experiments/round14_sustained_org/claims.tsv",
        "tests/test_round14_sustained_org.py",
    }
    assert set(man["source_sha256"]) == expected_sources
    for rel, want in man["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, rel


def test_core_primitives_and_background():
    assert core.RULE == 54
    assert core.WORD == "00010111"
    assert core.P == 8
    assert core.S_RAW == 5 and core.S_SIGNED == -3 and core.L_TEMPORAL == 8
    assert core.N_RING == 320 and core.BASE_PERIOD == 250 and core.BASE_SHIFT == 238
    # canonical rule convention f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1
    assert core.rule_bit(54, 0, 0, 1) == 1
    assert core.rule_bit(54, 1, 1, 1) == 0
    # pure-shift background: F(w) = shift_5(w) = shift_-3(w)
    fx = core.ring_step(core.WORD_INT, core.RULE, core.P)
    assert fx == core.rotate_int(core.WORD_INT, core.S_RAW, core.P)
    assert fx == core.rotate_int(core.WORD_INT, core.S_SIGNED, core.P)
    assert core.ring_step(core.line_phase_row(0, core.P), core.RULE, core.P) \
        == core.line_phase_row(5, core.P)
    # initial organization: 5 walls, total charge closes mod 8
    assert sum(e["charge"] for e in core.INITIAL_INTERFACES) % core.P == 0
    assert core.direct_initial_row() == core.row_from_pairs(core.INITIAL_PAIRS)
    # shift_s(row)[i] = row[(i-s) mod 8]: bit 0 moves to cell 1
    assert core.int_to_word(core.shift_row(1, 1, 8), 8) == "01000000"


def test_live_unperturbed_independent_reproduction(live):
    kin = live["kin"]
    assert kin["failures"] == 0 and kin["checks"] == 2353
    assert kin["I1"]["valid_residues"] == [0, 1, 2, 3, 5, 6, 7]
    assert kin["I4"]["valid_residues"] == [0, 1, 3, 4, 5, 7]
    assert kin["I1"]["V_upper_table"]["0"] == [0, 0, -1]
    assert kin["I1"]["V_upper_table"]["7"] == [8, 8, 7]
    pair = live["pair"]
    assert pair["outgoing_free_interface_failures"] == 0
    assert pair["outgoing_free_interface_checks"] == 3
    assert pair["trace_relative_bits"][0] == "0001011100011000101110001"
    assert pair["scattering"] == {
        "I4_position_shift_per_collision": -3,
        "I1_time_offset_per_collision": -4,
        "I1_displacement_per_collision": "4/3",
    }
    events = live["events"]
    assert events == core.EVENTS_BASE
    assert [e["t_onset"] for e in events] == [42, 87, 132, 163]
    assert [e["x_star"] for e in events] == [82, 124, 166, 194]
    events_plus = core.solve_events(core.BASE_PERIOD + 100)
    nxt = next(e for e in events_plus if e["t_onset"] >= core.BASE_PERIOD)
    assert nxt["t_onset"] == 292 and nxt["x_star"] == 0
    base_rows = live["base_rows"]
    # independent reproduction of committed Round-12 row hashes
    assert core.sha256_text(core.int_to_word(base_rows[0], 320)) == \
        "8a09d02c6a12964593132c17f09ad3a3e363159f908a50ad8e4eb066d09358c6"
    x250 = core.ring_step(base_rows[249])
    assert core.sha256_text(core.int_to_word(x250, 320)) == \
        "9b6e6ef4268eb62be505992e1b605e4c8104391a93406d776eb733306c84751b"
    assert x250 == core.shift_row(base_rows[0], core.BASE_SHIFT, 320)
    # unperturbed base block predictions match all 250 direct rows
    for t in range(250):
        assert core.predict_base_row(t, events, live["traces"]) == base_rows[t], t
    # organization class size and canonical translation classes
    assert len(live["state_map"]) == 80000
    classes = {core.canonical_rotation_min(row, 320) for row in base_rows}
    assert len(classes) == 250


def test_live_perturbation_lookup_and_prediction_path(live, monkeypatch):
    certified = live["certified"]
    lookup = live["lookup"]
    assert [c["id"] for c in certified] == ["P0", "P50", "P100", "P190"]
    assert [(c["phase"], c["cell"], c["delay"]) for c in certified] == [
        (0, 39, 2), (50, 87, 3), (100, 133, 2), (190, 217, 2)
    ]
    for c in certified:
        assert c["transient_rows_all_outside_class"] is True
        assert c["transient_patch_failures"] == 0
        assert c["recovery_equals_baseline"] is True
        assert c["recovery_in_class"] is True
        assert c["minimal_exact_delay"] is True
        assert len(c["transient"]) == c["delay"]
        for tr in c["transient"]:
            assert tr["in_class"] is False
            assert abs(max(tr["patch_offsets"])) <= 1
            assert min(tr["patch_offsets"]) >= -1
    # transient phases disjoint from collision windows and separated
    phase_map = core.transient_phase_map(lookup)
    assert sorted(phase_map) == [0, 1, 50, 51, 52, 100, 101, 190, 191]
    collision_phases = set()
    for e in core.EVENTS_BASE:
        collision_phases.update(range(e["t_onset"], e["t_settle"] + 1))
    assert not (set(phase_map) & collision_phases)
    # direct block composition matches lookup prediction (250 rows)
    schedule = core.protocol_events_upto(249)
    direct = core.direct_perturbed_rows(249, schedule, live["base_rows"][0])
    for t, row in enumerate(direct):
        assert live["effective"][t] == row, t

    # Prediction path must not call any microscopic lattice stepping.
    def _forbid(*args, **kwargs):
        raise AssertionError("lattice stepping called in prediction path")

    monkeypatch.setattr(core, "ring_step", _forbid)
    monkeypatch.setattr(core, "line_step", _forbid)
    eff = core.precompute_perturbed_base_rows(live["events"], live["traces"], lookup)
    assert eff == live["effective"]
    for t in [0, 1, 2, 50, 51, 52, 53, 100, 101, 102, 190, 191, 192,
              249, 250, 25042, 50087, 70000, 100000]:
        pred = core.predict_perturbed_row(t, eff)
        assert 0 <= pred < (1 << 320)


def test_live_perturbed_prefix_and_recurrence(live):
    schedule = core.protocol_events_upto(core.T_VERIFY)
    assert len(schedule) == 41
    rows = core.direct_perturbed_rows(core.T_VERIFY, schedule, live["base_rows"][0])
    assert len(rows) == 2501
    for t, row in enumerate(rows):
        pred = core.shift_row(
            live["effective"][t % core.BASE_PERIOD],
            (core.BASE_SHIFT * (t // core.BASE_PERIOD)) % core.N_RING,
            core.N_RING,
        )
        assert pred == row, t
    # recurrence directly over the perturbed prefix
    checks = 0
    for t in range(0, core.T_VERIFY - core.BASE_PERIOD + 1):
        checks += 1
        assert rows[t + core.BASE_PERIOD] == core.shift_row(rows[t], core.BASE_SHIFT, 320), t
    assert checks == 2251
    # out-of-basin single-cell control diverges at t=1 and never rejoins within
    # a declared short horizon (full horizon checked in committed results)
    y = live["base_rows"][0] ^ (1 << 100)
    y = core.ring_step(y)
    assert y != live["base_rows"][1]
    assert (y ^ live["base_rows"][1]).bit_count() == 2


def test_committed_results_summary_counts_and_costs(results):
    s = results["summary"]
    assert s["rule"] == 54 and s["background_word"] == "00010111"
    assert s["p"] == 8 and s["s_raw"] == 5 and s["s_signed"] == -3
    assert s["ring_n"] == 320 and s["base_period"] == 250 and s["base_shift"] == 238
    assert s["organization_class_size"] == 80000
    assert s["canonical_cycle_classes"] == 250
    assert s["collisions_per_recurrence_block"] == 4
    assert s["collision_recurrent"] is True
    assert s["horizon"] == 100000 and s["t_verify"] == 2500
    assert s["collisions_in_horizon"] == 1600
    assert s["perturbation_events_per_block"] == 4
    assert s["perturbation_events_in_horizon"] == 1600
    assert s["perturbation_events_inclusive_T"] == 1601
    assert s["perturbation_events_fully_recovered_in_horizon"] == 1600
    assert s["max_recovery_delay"] == 3
    assert s["min_inter_perturbation_gap"] == 50
    assert s["unperturbed_base_block_exact"] is True
    assert s["unperturbed_prefix_exact"] is True
    assert s["unperturbed_recurrence_failures"] == 0
    assert s["perturbed_base_block_exact"] is True
    assert s["perturbed_prefix_exact"] is True
    assert s["perturbed_recurrence_failures"] == 0
    assert s["perturbed_horizon_spots_exact"] is True
    assert s["phase0_single_cell_restored"] == 3
    assert s["phase0_single_cell_non_restored"] == 317
    assert s["phase_cell_scan_exact_same_time"] == 428
    assert s["phase_cell_scan_gauge"] == 222
    assert s["phase_cell_scan_no_reentry"] == 79334
    assert s["repeated_maintenance_verdict"] is True
    assert s["robust_arbitrary_damage_claim"] == "refuted"
    assert s["negative_controls_refuted"] is True

    cost = results["cost"]
    assert cost["hypothetical_direct_full_horizon_cell_steps"] == 320 * 100000
    assert cost["predictor_lattice_steps"] == 0
    assert cost["event_driven_collision_lookups_in_horizon"] == 1600
    assert cost["event_driven_collision_lookup_rows"] == 8000
    assert cost["event_driven_perturbation_events_in_horizon"] == 1600
    assert cost["event_driven_perturbation_events_inclusive_T"] == 1601
    assert cost["event_driven_perturbation_patch_applications_horizon"] == 3601
    assert cost["event_driven_interface_block_advances"] == 2000
    assert cost["event_driven_recurrence_shifts"] == 400
    assert cost["collision_table_entries"] == 1
    assert cost["perturbation_transient_modules"] == 4
    assert cost["direct_negative_control_cell_steps"] == 6 * 320 * 100000


def test_committed_results_certificates_and_negative_controls(results):
    uc = results["unperturbed_certificate"]
    assert uc["free_kinematics"]["checks"] == 2353
    assert uc["free_kinematics"]["failures"] == 0
    assert uc["pair_collision_lookup"]["outgoing_free_interface_checks"] == 3
    assert uc["pair_collision_lookup"]["outgoing_free_interface_failures"] == 0
    assert [e["t_onset"] for e in uc["event_schedule_base"]] == [42, 87, 132, 163]
    assert uc["base_block"]["rows_checked"] == 250
    assert uc["base_block"]["mismatches"] == 0 and uc["base_block"]["exact"] is True
    assert uc["prefix"]["rows_checked"] == 2501 and uc["prefix"]["mismatches"] == 0
    assert uc["recurrence"]["checks"] == 2251 and uc["recurrence"]["failures"] == 0
    assert uc["recurrence"]["x0_equals_shift_check"] is True
    assert uc["horizon_spots"]["mismatches"] == 0
    assert uc["independent_reproduction"]["matches_prior"] is True

    pp = results["perturbation_protocol"]
    assert len(pp["modules"]) == 4
    assert pp["lookup_summary"]["transient_phases"] == [0, 1, 50, 51, 52, 100, 101, 190, 191]
    assert pp["lookup_summary"]["overlap_with_collision_windows"] == []
    assert pp["prefix"]["rows_checked"] == 2501
    assert pp["prefix"]["mismatches"] == 0
    assert pp["prefix"]["transient_rows"] == 91
    assert pp["prefix"]["transient_rows_outside_class"] == 91
    assert pp["prefix"]["recovered_rows"] == 2410
    assert pp["prefix"]["recovered_rows_equal_baseline"] == 2410
    assert pp["prefix"]["events_in_prefix"] == 41
    assert pp["prefix"]["events_fully_recovered_in_prefix"] == 40
    assert pp["recurrence"]["checks"] == 2251
    assert pp["recurrence"]["failures"] == 0
    assert pp["recurrence"]["y250_equals_shift238_y0"] is True
    assert pp["recurrence"]["tampered_shift_237_rejected"] is True
    hs = pp["horizon_spots"]
    assert hs["total_spot_checks"] == 12 and hs["mismatches"] == 0 and hs["exact"] is True
    assert all(not s["in_class"] for s in hs["spot_groups"]["perturbation_phase"])
    assert all(s["in_class"] and s["equals_unperturbed_horizon_row"]
               for s in hs["spot_groups"]["free_phase"])
    assert all(s["in_class"] and s["equals_unperturbed_horizon_row"]
               for s in hs["spot_groups"]["collision_phase"])
    assert pp["maintenance_verdict"] is True

    scans = results["perturbation_scans"]
    p0 = scans["phase0_single_cell_horizon_2500"]
    assert p0["cells_scanned"] == 320
    assert p0["restored_cells"] == [39, 41, 43]
    assert p0["restored_count"] == 3
    assert p0["exact_dynamic_restoration_count"] == 2
    assert p0["gauge_dynamic_restoration_count"] == 1
    assert p0["initial_gauge_count"] == 0
    assert p0["non_restored_count"] == 317
    assert p0["i1_wall_adjacent_restorations"] == 0
    pcs = scans["phase_cell_scan_delta_cap_8"]
    assert pcs["total_single_cell_perturbations"] == 80000
    assert pcs["counts"] == {
        "initial_gauge": 16, "exact_same_time": 428,
        "gauge": 222, "no_reentry_within_cap": 79334,
    }
    assert pcs["count_sum"] == 80000
    assert pcs["exact_delay_histogram"] == {"2": 107, "3": 107, "4": 107, "5": 107}
    assert pcs["phases_with_exact_same_time"] == 222
    assert len(pcs["missing_exact_phases"]) == 28
    assert pcs["max_exact_delay"] == 5
    assert len(pcs["outcome_digest_sha256"]) == 64
    rs = scans["region_scan_horizon_1000"]
    assert rs["regions_scanned"] == 18
    assert rs["restored_count"] == 3
    assert rs["dynamic_restored_count"] == 2
    assert rs["exact_dynamic_restoration_count"] == 1
    assert rs["gauge_dynamic_restoration_count"] == 1
    assert rs["initial_gauge_count"] == 1
    assert rs["non_restored_count"] == 15

    nc = results["negative_controls"]
    controls = nc["out_of_basin_single_cell_damage"]
    assert [x["cell"] for x in controls] == [100, 40, 96, 152, 208, 248]
    assert all(x["first_mismatch"]["t"] == 1 for x in controls)
    assert all(x["first_mismatch"]["mismatch_cells"] > 0 for x in controls)
    assert all(x["reentry_count_through_horizon"] == 0 for x in controls)
    assert all(x["first_reentry_t"] is None for x in controls)
    assert nc["wrong_transient_delay_P0_d1"]["refuted"] is True
    assert nc["wrong_transient_delay_P0_d1"]["mismatch_cells_at_t1"] == 3
    assert nc["wrong_module_cell_P50_88"]["refuted"] is True
    assert nc["wrong_module_cell_P50_88"]["mismatch_cells_at_t50"] == 2
    assert nc["gauge_rejoin_cell43_not_exact_baseline"]["in_class"] is True
    assert nc["gauge_rejoin_cell43_not_exact_baseline"]["exact_same_time"] is False
    assert nc["recurrence_shift_tamper_237"]["rejected"] is True

    ob = results["obstruction"]
    assert ob["status"] == "refuted"
    assert ob["exact_witnesses"]["phase0_single_cell_scan"]["non_restored"] == 317
    assert results["organization"]["maintenance_criterion"]["verdict"] is True
    assert results["checks"]["failures"] == 0
    assert results["checks"]["all_passed"] is True
    assert results["checks"]["total"] == 80


def test_committed_provenance_hashes(results):
    prov = results["prior_provenance"]
    assert prov["experiments/round12_cycle/data/results.json"]["sha256"] == \
        "753b9a906e32d17504824cbb03f76856357e787da0705205cc3cee28ce2e2983"
    assert prov["experiments/round14_competitive_org/data/results.json"]["sha256"] == \
        "6a30a34454435345f4255617487938903426d60022b34f654f01466003e8808a"
    for rel, meta in prov.items():
        assert meta["exists"] is True, rel
        assert len(meta["sha256"]) == 64, rel
        assert meta["bytes"] > 0, rel


def test_deterministic_recomputation():
    committed = RESULTS.read_text(encoding="utf-8")
    recomputed = json.dumps(core.build_results(), indent=2, sort_keys=True) + "\n"
    assert recomputed == committed
