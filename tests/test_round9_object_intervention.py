"""Tests for the Round-9 controlled boundary-intervention lane."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

from experiments.round9_object_intervention import core
from experiments.round9_object_theory import cybernetics as cy
from experiments.round9_object_theory import objects as ob
from experiments.round9_object_theory import transducers as tr

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "experiments/round9_object_intervention"
CLAIMS_HEADER = [
    "id", "claim", "status", "evidence", "source", "assumptions",
    "strongest_objection", "owner", "round",
]


def _results() -> dict:
    return json.loads((BASE / "data/results.json").read_text(encoding="utf-8"))


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_intervention_semantics_forms_and_identity_reductions():
    T = ob.moving_region_transducer(184, 2, 1)
    H = 3
    word = [0, 0, 0]
    p = 0
    # cut(p,0) and clamp(p,0) over [0,H) have identical mask/value arrays.
    p_cut = core.cut_policy(T, H, p, 0)
    p_clamp = core.clamp_policy(T, H, p, 0, 0, H)
    assert core.policies_equal(p_cut, p_clamp)
    # do at tau equals singleton clamp; constant drive equals whole clamp.
    p_do = core.single_step_do_policy(T, H, p, 1, step=1)
    p_do_cl = core.clamp_policy(T, H, p, 1, 1, 2)
    assert core.policies_equal(p_do, p_do_cl)
    p_drive = core.drive_policy(T, H, p, [1, 1, 1])
    p_clamp1 = core.clamp_policy(T, H, p, 1, 0, H)
    assert core.policies_equal(p_drive, p_clamp1)
    # freeze at nominal start bit on a constant nominal word equals identity.
    p_freeze = core.freeze_policy(T, H, p, word, 0, H)
    p_id = core.identity_policy(T, H)
    for q in range(T.n_states):
        assert core.run_policy(T, q, word, p_freeze) == core.run_policy(T, q, word, p_id)
    # No-op control always equals baseline, even for a nontrivial joint flip.
    joint = core.multi_step_do_policy(T, H, {0: 1, 1: 1}, step=0)
    exp = core.policy_effect_experiment(T, 1, word, joint)
    assert exp["control_matches_baseline"] is True
    assert exp["effect"]["first_output_difference_step"] == 1
    # Committed totals.
    r = _results()
    totals = r["semantics_identity_totals"]
    assert totals == {
        "cut_vs_clamp_runs_checked": 6144,
        "cut_vs_clamp_mismatches": 0,
        "do_vs_singleton_clamp_policy_checks": 84,
        "do_vs_singleton_clamp_mismatches": 0,
        "constant_drive_vs_clamp_policy_checks": 28,
        "constant_drive_vs_clamp_mismatches": 0,
        "freeze_on_constant_nominal_vs_identity_checks": 48,
        "freeze_on_constant_nominal_vs_identity_mismatches": 0,
    }
    for reg in r["regions"].values():
        sem = reg["semantics_identity_checks"]
        assert sem["cut_vs_clamp_mismatches"] == 0
        assert sem["do_vs_singleton_clamp_mismatches"] == 0
        assert sem["constant_drive_vs_clamp_mismatches"] == 0
        assert sem["freeze_on_constant_nominal_vs_identity_mismatches"] == 0


def test_rule184_object_sensors_and_horizon_ladder():
    r = _results()
    w2 = r["regions"]["rule184_w2_v1_particle"]
    assert set(w2["sensors_exact_eventual"]) == {"ext_2", "ext_3"}
    for info in w2["sensors_exact_eventual"].values():
        assert info["is_sensor"] is True
        w = info["witness"]
        assert w["immediate"] is False and w["delayed"] is True
        assert w["differing_step"] == 1
        assert w["outputs_do0"] != w["outputs_do1"]
        assert w["outputs_do0"][0] == w["outputs_do1"][0]
    assert [x["horizon"] for x in w2["sensor_horizon_ladder"]["records"]] == [1, 2, 3]
    ladder = {x["horizon"]: x for x in w2["sensor_horizon_ladder"]["records"]}
    assert ladder[1]["total_experiments"] == 16
    assert ladder[1]["effect_experiments_by_port"] == {"ext_2": 0, "ext_3": 0}
    assert ladder[1]["all_ports_sensors"] is False
    assert ladder[2]["total_experiments"] == 64
    assert ladder[2]["effect_experiments_by_port"] == {"ext_2": 24, "ext_3": 16}
    assert ladder[2]["all_ports_sensors"] is True
    assert ladder[3]["total_experiments"] == 256
    assert ladder[3]["effect_experiments_by_port"] == {"ext_2": 96, "ext_3": 64}
    # Finite scan counts match the declared formula.
    scan = w2["sensors_finite_horizon"]
    assert scan["expected_experiments_per_port"] == 4 * 2 * 4 ** 2
    assert scan["total_experiments"] == 256
    for info in scan["ports"].values():
        assert info["experiments"] == 128
    # w1 and w3 exact sensors and ladder effect counts.
    w1 = r["regions"]["rule184_w1_v1_particle"]
    assert set(w1["sensors_exact_eventual"]) == {"ext_1", "ext_2"}
    assert all(
        v["is_sensor"] and v["witness"]["differing_step"] == 1
        for v in w1["sensors_exact_eventual"].values()
    )
    w1_lad = {x["horizon"]: x for x in w1["sensor_horizon_ladder"]["records"]}
    assert w1_lad[1]["effect_experiments_by_port"] == {"ext_1": 0, "ext_2": 0}
    assert w1_lad[2]["effect_experiments_by_port"] == {"ext_1": 8, "ext_2": 8}
    assert w1_lad[3]["effect_experiments_by_port"] == {"ext_1": 32, "ext_2": 32}
    w3 = r["regions"]["rule184_w3_v1_particle"]
    assert set(w3["sensors_exact_eventual"]) == {"ext_3", "ext_4"}
    w3_lad = {x["horizon"]: x for x in w3["sensor_horizon_ladder"]["records"]}
    assert w3_lad[1]["total_experiments"] == 32
    assert w3_lad[2]["effect_experiments_by_port"] == {"ext_3": 32, "ext_4": 32}
    assert w3_lad[3]["effect_experiments_by_port"] == {"ext_3": 144, "ext_4": 128}


def test_rule184_object_actuators_memory_and_environment():
    r = _results()
    w2 = r["regions"]["rule184_w2_v1_particle"]
    prof = w2["profile"]
    assert (prof["q"], prof["state_bits"], prof["input_bits_per_step"],
            prof["output_bits_per_step"], prof["transition_entries"],
            prof["program_bits"]) == (4, 2, 2, 2, 16, 40)
    for name in ("edge_L", "edge_R"):
        act = w2["actuators"]["ports"][name]
        assert act["classification"] == "state_controlled"
        assert act["is_state_controlled_immediate"] is True
        assert act["forcing_words_with_state_control"] == 64
        assert act["holdable_values_under_background"] == [0, 1]
        assert act["forcing_witness"] is not None
    mem = w2["memory"]
    assert mem["q_io_signature_classes"] == 4
    assert [x["q"] for x in mem["q_by_horizon"]] == [4, 4, 4]
    assert mem["q_eventual"] == 4
    assert mem["memory_beyond_io_eventually"] is False
    assert mem["memory_beyond_io_within_horizon"] is False
    assert mem["candidate_collision_pairs"] == 0
    env = w2["environment"]
    assert env["mode_states"] == [1, 2]
    assert env["mode_persistent_under_background"] is True
    assert env["background_invariant_one_step"] is True
    assert env["single_port_essential_one_step"] == []
    assert env["min_disrupting_hamming_distance_one_step"] == 2
    assert env["min_disrupting_witness_one_step"]["changed_ports"] == ["ext_2", "ext_3"]
    assert env["min_disrupting_witness_one_step"]["q"] == 1
    assert env["min_disrupting_witness_one_step"]["u"] == 3
    assert env["min_disrupting_witness_one_step"]["next_state"] == 3
    assert env["environmental_dependence_found"] is True
    # Single-class environment for w2 matches the object-theory witness.
    single = r["single_class_mode_environment"]
    assert single["rule184_w2_v1"]["min_disrupting_hamming_distance_one_step"] == 2
    assert single["rule184_w2_v1"]["min_disrupting_witness_one_step"]["changed_ports"] == [
        "ext_2", "ext_3"
    ]
    assert single["rule184_w1_v1"]["min_disrupting_hamming_distance_one_step"] == 1
    assert single["rule184_w1_v1"]["single_port_essential_one_step"] == ["ext_1"]
    assert single["rule184_w3_v1"]["min_disrupting_hamming_distance_one_step"] == 2
    assert single["rule184_w3_v1"]["min_disrupting_witness_one_step"]["changed_ports"] == [
        "ext_3", "ext_4"
    ]
    # w3 union mode set has distance 1 via ext_3 from q=4.
    w3env = r["regions"]["rule184_w3_v1_particle"]["environment"]
    assert w3env["mode_states"] == [1, 4, 5, 7]
    assert w3env["min_disrupting_hamming_distance_one_step"] == 1
    assert w3env["min_disrupting_witness_one_step"]["q"] == 4
    assert w3env["min_disrupting_witness_one_step"]["changed_ports"] == ["ext_3"]
    # w1 environment.
    w1env = r["regions"]["rule184_w1_v1_particle"]["environment"]
    assert w1env["single_port_essential_one_step"] == ["ext_1"]
    assert w1env["min_disrupting_hamming_distance_one_step"] == 1


def test_width3_residual_memory_witness():
    r = _results()
    mem = r["regions"]["rule184_w3_v1_particle"]["memory"]
    assert mem["q_io_signature_classes"] == 4
    assert [x["q"] for x in mem["q_by_horizon"]] == [4, 6, 7]
    assert mem["q_eventual"] == 7
    assert mem["memory_beyond_io_eventually"] is True
    assert mem["memory_beyond_io_within_horizon"] is True
    assert mem["excess_memory_bits_eventual"] == 1
    assert mem["excess_memory_bits_within_horizon"] == 1
    assert mem["candidate_collision_pairs"] == 3
    assert mem["pairs_distinguished_within_horizon"] == 3
    assert mem["min_required_horizon"] == 2
    within = mem["witness_within_horizon"]
    assert within["q"] == 1 and within["q_prime"] == 3
    assert within["forcing_word"] == [0, 0]
    assert within["outputs_a"] == [1, 1]
    assert within["outputs_b"] == [1, 0]
    assert within["first_output_difference_step"] == 1
    eventual = mem["witness_eventual"]
    assert eventual["q"] == 0 and eventual["q_prime"] == 2
    assert eventual["forcing_word"] == [3, 0, 0]
    assert eventual["outputs_a"] == [0, 2, 2]
    assert eventual["outputs_b"] == [0, 2, 3]
    # w1/w2 report no residual memory.
    for name in ("rule184_w1_v1_particle", "rule184_w2_v1_particle"):
        assert r["regions"][name]["memory"]["memory_beyond_io_eventually"] is False


def test_canonical_protocol_and_hysteresis():
    r = _results()
    proto = r["regions"]["rule184_w2_v1_particle"]["protocol_table"]
    assert proto["protocol_count"] == 10
    assert proto["all_controls_match_baseline"] is True
    by_name = {rec["policy"]["name"]: rec for rec in proto["protocols"]}
    assert by_name["identity"]["states"] == [1, 1, 1, 1]
    assert by_name["identity"]["outputs"] == [1, 1, 1]
    for name in ("do(ext_2=1)@t=0", "do(ext_3=1)@t=0",
                 "clamp(ext_2=1)[0,3)", "clamp(ext_3=1)[0,3)",
                 "freeze_all[0,3)", "cut_all(0)"):
        rec = by_name[name]
        assert rec["states"] == [1, 1, 1, 1]
        assert rec["outputs"] == [1, 1, 1]
        assert rec["effect_vs_baseline"]["same_outputs"] is True
    joint = by_name["do(all_flip)@t=0"]
    assert joint["states"] == [1, 3, 2, 2]
    assert joint["outputs"] == [1, 3, 2]
    assert joint["effect_vs_baseline"]["first_output_difference_step"] == 1
    assert joint["mode_trace"]["first_class_change_step"] == 1
    assert joint["mode_trace"]["returns_to_initial_class"] is False
    assert joint["mode_trace"]["final_class"] == 2
    clamp_all = by_name["clamp(all_flip)"]
    assert clamp_all["states"] == [1, 3, 3, 3]
    assert clamp_all["mode_trace"]["final_in_mode"] is False
    assert by_name["drive(pulse_then_background)"]["states"] == [1, 3, 2, 2]
    # Time-resolved joint interventions.
    tr_all = r["regions"]["rule184_w2_v1_particle"]["time_resolved_joint_flip"]
    recs = {x["tau"]: x for x in tr_all["records"]}
    assert recs[0]["states"] == [1, 3, 2, 2]
    assert recs[1]["states"] == [1, 1, 3, 2]
    assert recs[2]["states"] == [1, 1, 1, 3]
    assert recs[0]["effect_vs_baseline"]["first_output_difference_step"] == 1
    assert recs[1]["effect_vs_baseline"]["first_output_difference_step"] == 2
    assert recs[2]["effect_vs_baseline"]["output_differs"] is False
    assert recs[2]["effect_vs_baseline"]["first_state_difference_step"] == 3
    # w1 single-port flip kills, joint all-flip does not.
    w1_proto = {
        rec["policy"]["name"]: rec
        for rec in r["regions"]["rule184_w1_v1_particle"]["protocol_table"]["protocols"]
    }
    assert w1_proto["do(ext_1=1)@t=0"]["states"] == [1, 0, 0, 0]
    assert w1_proto["do(ext_1=1)@t=0"]["outputs"] == [1, 0, 0]
    assert w1_proto["do(all_flip)@t=0"]["states"] == [1, 1, 1, 1]


def test_controls_and_cost_identical_collisions():
    r = _results()
    regions = r["regions"]
    ctrl2 = regions["rule0_w2_v1_inert_control"]
    ctrl1 = regions["rule0_w1_v1_inert_control"]
    static = regions["rule204_w1_v0_static_bit"]
    transient = regions["rule184_w1_v0_transient"]
    for ctrl in (ctrl2, ctrl1, static):
        for info in ctrl["sensors_exact_eventual"].values():
            assert info["is_sensor"] is False
        for rec in ctrl["sensor_horizon_ladder"]["records"]:
            assert rec["all_ports_sensors"] is False
            assert sum(rec["effect_experiments_by_port"].values()) == 0
        assert ctrl["memory"]["memory_beyond_io_eventually"] is False
    assert ctrl2["actuators"]["ports"]["edge_L"]["holdable_values_under_background"] == [0]
    assert ctrl1["actuators"]["ports"]["edge"]["holdable_values_under_background"] == [0]
    assert static["actuators"]["ports"]["edge"]["holdable_values_under_background"] == [0, 1]
    assert static["persistent"]["nontrivial_persistent_mode"] is True
    assert static["environment"]["min_disrupting_hamming_distance_one_step"] is None
    assert static["environment"]["environmental_dependence_found"] is False
    assert ctrl2["persistent"]["nontrivial_persistent_mode"] is False
    assert ctrl1["persistent"]["nontrivial_persistent_mode"] is False
    assert ctrl2["environment"]["mode_persistent_under_background"] is False
    assert ctrl2["environment"]["environmental_dependence_found"] is False
    # All rules-0 control protocols show the same dying trajectory.
    for ctrl in (ctrl2, ctrl1):
        for rec in ctrl["protocol_table"]["protocols"]:
            assert rec["states"] == [1, 0, 0, 0]
            assert rec["outputs"] == [1, 0, 0]
            assert rec["effect_vs_baseline"]["same_outputs"] is True
    # Transient Rule 184 w1 v0 has sensors but no persistent mode.
    assert all(
        v["is_sensor"] for v in transient["sensors_exact_eventual"].values()
    )
    assert transient["persistent"]["nontrivial_persistent_mode"] is False
    # Exact cost collisions.
    def key(profile):
        return (
            profile["q"], profile["state_bits"], profile["clock_bits"],
            profile["input_bits_per_step"], profile["output_bits_per_step"],
            profile["transition_entries"], profile["program_bits"],
        )

    assert key(regions["rule184_w2_v1_particle"]["profile"]) == key(
        regions["rule0_w2_v1_inert_control"]["profile"]
    )
    assert key(regions["rule184_w1_v1_particle"]["profile"]) == key(
        regions["rule0_w1_v1_inert_control"]["profile"]
    )
    assert key(regions["rule184_w1_v1_particle"]["profile"]) == key(
        regions["rule184_w1_v0_transient"]["profile"]
    )
    assert key(regions["rule184_w1_v1_particle"]["profile"]) == key(
        regions["rule204_w1_v0_static_bit"]["profile"]
    )
    for pair in r["cost_identical_controls"]:
        assert pair["profiles_equal"] is True


def test_toy_identifiability_and_agency_limit():
    r = _results()
    toy = r["toy_identifiability"]
    assert toy["policy_count"] == 27
    ft = toy["feedthrough_vs_hidden_tracker"]
    assert ft["policies_checked"] == 27
    assert ft["policy_trace_set_matches"] == 27
    assert ft["all_match"] is True
    assert ft["behavioral_equivalent_set_mode"] is True
    assert ft["feedthrough_raw_states"] == 1
    assert ft["hidden_tracker_raw_states"] == 2
    assert ft["feedthrough_tracks_input_state"] is False
    assert ft["hidden_tracker_tracks_input_state"] is True
    assert ft["feedthrough_profile_q"] == ft["hidden_tracker_profile_q"] == 1
    gg = toy["latch_vs_gauge_expansion"]
    assert gg["policies_checked"] == 27 and gg["policy_trace_set_matches"] == 27
    assert gg["latch_raw_states"] == 2 and gg["gauge_raw_states"] == 4
    assert gg["latch_profile_q"] == gg["gauge_profile_q"] == 2
    rr = toy["latch_vs_state_relabel"]
    assert rr["policies_checked"] == 27 and rr["policy_trace_set_matches"] == 27
    assert rr["behavioral_equivalent_indexed_mode"] is True
    verdicts = toy["toy_machine_verdicts"]
    assert verdicts["feedthrough"]["sensor_ports"] == ["a"]
    assert verdicts["feedthrough"]["actuator_classification"] == {"y": "feedthrough"}
    assert verdicts["feedthrough"]["memory_beyond_io_eventually"] is False
    assert verdicts["hidden_tracker"]["sensor_ports"] == ["a"]
    assert verdicts["hidden_tracker"]["actuator_classification"] == {"y": "feedthrough"}
    assert verdicts["hidden_tracker"]["memory_beyond_io_eventually"] is False
    assert verdicts["delay2_memory"]["memory_beyond_io_eventually"] is True
    assert verdicts["delay2_memory"]["q_io"] == 2
    assert verdicts["delay2_memory"]["q_eventual"] == 4
    assert verdicts["latch_gauge_x2"]["raw_states"] == 4
    assert verdicts["latch_gauge_x2"]["profile_q"] == 2
    # Independent local recomputation of the toy agency predicate.
    feed = cy.feedthrough_machine()
    tracker = cy.hidden_tracker_machine()
    assert tr.behavioral_equivalent(feed, tracker, mode="set") is True
    assert feed.n_states == 1 and tracker.n_states == 2
    assert all(
        tracker.delta[q][u] == u for q in range(tracker.n_states) for u in (0, 1)
    )
    assert not all(
        feed.delta[q][u] == u for q in range(feed.n_states) for u in (0, 1)
    )


def test_identifiability_limits():
    r = _results()
    # Horizon-relative sensor status for the canonical object.
    w2 = r["regions"]["rule184_w2_v1_particle"]
    ladder = {x["horizon"]: x for x in w2["sensor_horizon_ladder"]["records"]}
    assert ladder[1]["all_ports_sensors"] is False
    assert ladder[2]["all_ports_sensors"] is True
    # Readout-relative residual memory.
    w3 = r["regions"]["rule184_w3_v1_particle"]
    assert w2["memory"]["memory_beyond_io_eventually"] is False
    assert w3["memory"]["memory_beyond_io_eventually"] is True
    # Mode-set-relative environmental distance (w3 union vs single class).
    assert w3["environment"]["min_disrupting_hamming_distance_one_step"] == 1
    assert r["single_class_mode_environment"]["rule184_w3_v1"][
        "min_disrupting_hamming_distance_one_step"
    ] == 2
    # Cut vs clamp identity at the policy-array level.
    T = ob.moving_region_transducer(184, 2, 1)
    assert core.policies_equal(
        core.cut_policy(T, 3, 0, 0), core.clamp_policy(T, 3, 0, 0, 0, 3)
    )
    assert core.policies_equal(
        core.cut_policy(T, 3, 1, 1), core.clamp_policy(T, 3, 1, 1, 0, 3)
    )


def test_claims_and_scope_counts():
    path = BASE / "claims.tsv"
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.reader(f, delimiter="\t")
        rows = list(reader)
    assert rows[0] == CLAIMS_HEADER
    data_rows = rows[1:]
    assert len(data_rows) == 12
    allowed = {
        "proved", "independently reproduced", "numerically supported",
        "conjectural", "refuted",
    }
    for row in data_rows:
        assert len(row) == len(CLAIMS_HEADER)
        assert row[2] in allowed
        assert row[7] == "round9-object-intervention"
        assert row[8] == "9"
        assert all(cell.strip() != "" for cell in row)
    r = _results()
    assert r["lane"] == "round9_object_intervention"
    assert len(r["regions"]) == 7
    assert r["scope"]["horizon"] == 3
    assert r["scope"]["background_symbol"] == 0
    for reg in r["regions"].values():
        assert reg["protocol_table"]["protocol_count"] == 10
        assert reg["protocol_table"]["all_controls_match_baseline"] is True
        assert len(reg["time_resolved_joint_flip"]["records"]) == 3
        assert len(reg["time_resolved_single_port_flip"]) == 2
    # Total finite-horizon sensor scans in the ladder.
    total_ladder = 0
    total_h3 = 0
    for reg in r["regions"].values():
        for rec in reg["sensor_horizon_ladder"]["records"]:
            total_ladder += rec["total_experiments"]
        total_h3 += reg["sensors_finite_horizon"]["total_experiments"]
    assert total_ladder == 2016
    assert total_h3 == 1536


def test_committed_results_and_manifest():
    manifest = json.loads((BASE / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["lane"] == "round9_object_intervention"
    assert manifest["owner"] == "round9-object-intervention"
    assert manifest["round"] == 9
    assert manifest["results_file"] == "data/results.json"
    results_path = BASE / "data/results.json"
    assert manifest["results_sha256"] == _sha256(results_path)
    assert manifest["results_bytes"] == len(results_path.read_bytes())
    required = [
        "experiments/round9_object_intervention/__init__.py",
        "experiments/round9_object_intervention/core.py",
        "experiments/round9_object_intervention/run_all.py",
        "experiments/round9_object_intervention/notes.md",
        "experiments/round9_object_intervention/claims.tsv",
        "tests/test_round9_object_intervention.py",
    ]
    assert sorted(manifest["source_sha256"]) == sorted(required)
    for rel, want in manifest["source_sha256"].items():
        assert _sha256(ROOT / rel) == want, rel
    for rel, want in manifest["dependency_sha256"].items():
        assert _sha256(ROOT / rel) == want, rel
    # Committed results equal a fresh deterministic recomputation.
    committed = json.loads(results_path.read_text(encoding="utf-8"))
    assert committed == core.run_all()
