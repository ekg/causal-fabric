from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round9_object_theory import boundaries as bd
from experiments.round9_object_theory import cybernetics as cy
from experiments.round9_object_theory import objects as ob
from experiments.round9_object_theory import run_all as ra
from experiments.round9_object_theory import transducers as tr

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "experiments/round9_object_theory"


def test_rule184_width2_closed_form_exact():
    check = ob.rule184_width2_closed_form_check()
    assert check["pairs_checked"] == 16
    assert check["mismatches"] == []
    T = ob.moving_region_transducer(184, 2, 1)
    assert T.input_ports == ("ext_2", "ext_3")
    assert T.output_ports == ("edge_L", "edge_R")
    for q in range(4):
        s0, s1 = q & 1, (q >> 1) & 1
        for u in range(4):
            u1, u2 = u & 1, (u >> 1) & 1
            n0 = u1 if s1 else s0
            n1 = u2 if u1 else s1
            assert T.delta[q][u] == (n0 | (n1 << 1))
            assert T.lam[q][u] == q


def test_moving_frame_profiles_and_persistence():
    expected = {
        (1, 1): (2, 1, 2, 1, 8, 10, True),
        (1, 0): (2, 1, 2, 1, 8, 10, False),
        (2, 1): (4, 2, 2, 2, 16, 40, True),
        (3, 1): (7, 3, 2, 2, 28, 98, True),
        (3, 0): (8, 3, 2, 2, 32, 112, False),
        (4, 1): (12, 4, 2, 2, 48, 216, True),
    }
    for (width, speed), want in expected.items():
        T = ob.moving_region_transducer(184, width, speed)
        p = tr.cost_profile(T)
        got = (
            p["q"],
            p["state_bits"],
            p["input_bits_per_step"],
            p["output_bits_per_step"],
            p["transition_entries"],
            p["program_bits"],
        )
        assert got == want[:6], (width, speed, got, want[:6])
        assert (
            tr.persistent_report(T)["nontrivial_persistent_mode"] == want[6]
        ), (width, speed)
    assert ob.external_relative_positions(2, 1) == (2, 3)
    assert ob.external_relative_positions(3, 0) == (-1, 3)


def test_behavioral_minimization_and_distinguishing():
    T = cy.delay2_memory_machine()
    part, _ = tr.eventual_partition(T)
    assert tr.num_classes(part) == 4
    p1, _ = tr.partition_at_depth(T, 1)
    assert tr.num_classes(p1) == 2
    d = tr.distinguishing_word(T, 0, 2)
    assert d["distinguishable"]
    assert d["outputs_a"] != d["outputs_b"]
    Tq = tr.quotient_machine(T, part)
    assert Tq.n_states == 4
    shift = cy.geometric_delay_machine(3)
    assert tr.cost_profile(shift)["q"] == 8
    assert tr.cost_profile(shift)["state_bits"] == 3


def test_sensors_actuators_memory_definitions():
    feed = cy.feedthrough_machine()
    assert tr.sensor_channels(feed)["a"]["is_sensor"]
    assert tr.actuator_channels(feed)["y"]["classification"] == "feedthrough"
    assert not tr.memory_report(feed)["memory_beyond_io"]

    latch = cy.latch_accumulator_machine()
    assert tr.actuator_channels(latch)["y"]["classification"] == "state_controlled"
    sensor = tr.sensor_channels(latch)["a"]
    assert sensor["is_sensor"]
    assert sensor["witness"]["differ_step"] == 1

    mem = cy.delay2_memory_machine()
    mr = tr.memory_report(mem)
    assert mr["memory_beyond_io"]
    assert mr["witness"] is not None
    assert mr["q_io_signature_classes"] == 2
    assert mr["q_eventual"] == 4
    assert mr["excess_memory_bits"] == 1


def test_rule184_extractions_and_environment_dependency():
    w2 = cy.ca_object_report(184, 2, 1, accepting_state=1)
    assert set(w2["sensors"]) == {"ext_2", "ext_3"}
    assert all(v["is_sensor"] for v in w2["sensors"].values())
    assert {k: v["classification"] for k, v in w2["actuators"].items()} == {
        "edge_L": "state_controlled",
        "edge_R": "state_controlled",
    }
    assert not w2["memory"]["memory_beyond_io"]
    env = w2["environment"]
    assert env["background_preserves_mode"] is True
    assert env["single_port_essential_ports"] == []
    assert env["min_disrupting_hamming_distance"] == 2
    assert env["min_disrupting_witness"]["changed_ports"] == ["ext_2", "ext_3"]

    w1 = cy.ca_object_report(184, 1, 1, accepting_state=1)
    assert w1["environment"]["min_disrupting_hamming_distance"] == 1
    assert w1["environment"]["single_port_essential_ports"] == ["ext_1"]

    w3 = cy.ca_object_report(184, 3, 1, accepting_state=1)
    assert w3["memory"]["memory_beyond_io"]
    assert w3["memory"]["excess_memory_bits"] == 1
    assert w3["environment"]["min_disrupting_hamming_distance"] == 2

    r204 = cy.ca_object_report(204, 1, 0, accepting_state=1)
    assert not r204["sensors"]["ext_-1"]["is_sensor"]
    assert not r204["sensors"]["ext_1"]["is_sensor"]
    assert r204["environment"]["min_disrupting_hamming_distance"] is None
    assert r204["environment"]["single_port_essential_ports"] == []


def test_width3_edge_memory_witness_explicit():
    T = ob.moving_region_transducer(184, 3, 1)
    assert T.lam[1][0] == T.lam[3][0] == 1
    d = tr.distinguishing_word(T, 1, 3)
    assert d["distinguishable"]
    assert d["outputs_a"] != d["outputs_b"]


def test_economy_comparison_pareto_and_task_equality():
    frames = ob.frame_family(N=6, max_width=4, speeds=(-1, 0, 1))
    res = ob.economy_comparison(184, 6, 3, [[0], [1], [2]], frames)
    assert res["all_observable_streams_match"] is True
    assert res["obs_stream_count"] == 8
    assert res["pareto_labels"] == ["microscopic_row", "a=0,w=1,v=1"]
    micro = res["microscopic_row"]["profile"]
    w1 = next(
        c["profile"]
        for c in res["candidates"]
        if c["frame"] == {"a": 0, "width": 1, "speed": 1}
    )
    assert tr.compare_profiles(micro, w1) == "incomparable"
    assert micro["q"] == 8 and micro["state_bits"] == 3
    assert micro["input_bits_per_step"] == 0
    assert w1["q"] == 2 and w1["state_bits"] == 1
    assert w1["input_bits_per_step"] == 2
    assert tr.compare_profiles(micro, w1) != "equal"
    for c in res["candidates"]:
        if c["frame"] == {"a": 0, "width": 1, "speed": 1}:
            continue
        assert tr.compare_profiles(w1, c["profile"]) == "p1_dominates", c["frame"]


def test_translation_gauge_and_relabel_gauge():
    tg = ra.translation_gauge_check()
    assert tg["all_shifted_profiles_equal"] is True
    latch = cy.latch_accumulator_machine()
    expanded = cy.gauge_expansion(latch, 2)
    relabeled = cy.relabel_machine(latch, [1, 0])
    assert tr.behavioral_equivalent(latch, expanded, mode="set")
    assert tr.behavioral_equivalent(latch, relabeled, mode="indexed")
    assert tr.cost_profile(latch)["q"] == 2
    assert tr.cost_profile(expanded)["q"] == 2
    assert latch.n_states == 2 and expanded.n_states == 4


def test_agency_limit_and_negative_controls():
    feed = cy.feedthrough_machine()
    tracker = cy.hidden_tracker_machine()
    assert tr.behavioral_equivalent(feed, tracker, mode="set")
    assert feed.n_states == 1 and tracker.n_states == 2
    assert tr.cost_profile(feed)["q"] == 1
    assert tr.cost_profile(tracker)["q"] == 1
    assert (
        tr.sensor_channels(feed)["a"]["is_sensor"]
        == tr.sensor_channels(tracker)["a"]["is_sensor"]
    )
    assert (
        tr.actuator_channels(feed)["y"]["classification"]
        == tr.actuator_channels(tracker)["y"]["classification"]
        == "feedthrough"
    )
    pair = cy.trivial_vs_object_pair()
    assert pair["profiles_equal"] is True
    assert pair["persistence_status_differs"] is True
    assert pair["object"]["persistent"]["nontrivial_persistent_mode"] is True
    assert pair["trivial"]["persistent"]["nontrivial_persistent_mode"] is False


def test_natural_boundary_small_and_collapse():
    rep184 = bd.rule_boundary_report(184, 5, 3)
    assert rep184["single_block_is_optimal"] is True
    assert rep184["nontrivial_strict_improvement"] is False
    assert rep184["boundary_search"]["no_boundary_baseline_combined"] == 5
    assert rep184["boundary_search"]["best_single_cut_combined"] == 7
    assert rep184["boundary_search"]["nontrivial_beats_no_boundary"] is False
    assert (
        rep184["boundary_search"]["nontrivial_sum_state_bits_ge_no_boundary"]
        is True
    )
    rep204 = bd.rule_boundary_report(204, 5, 3)
    assert rep204["global_min_combined"] == 2
    assert rep204["single_block_combined"] == 2


def test_committed_results_and_manifest_hashes():
    results_path = BASE / "data/results.json"
    manifest_path = BASE / "manifest.json"
    assert results_path.exists()
    assert manifest_path.exists()
    manifest = json.loads(manifest_path.read_text())
    assert manifest["lane"] == "round9_object_theory"
    assert manifest["results_file"] == "data/results.json"
    assert (
        manifest["results_sha256"]
        == hashlib.sha256(results_path.read_bytes()).hexdigest()
    )
    assert "tests/test_round9_object_theory.py" in manifest["source_sha256"]
    for rel, want in manifest["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert hashlib.sha256(path.read_bytes()).hexdigest() == want, rel

    res = json.loads(results_path.read_text())
    assert res["moving_frame"]["rule184_width2_closed_form"]["mismatches"] == []
    econ = res["economy_comparison"]["rule184_ring6_h3_worldline"]
    assert econ["pareto_labels"] == ["microscopic_row", "a=0,w=1,v=1"]
    assert econ["all_observable_streams_match"] is True
    nat = res["natural_boundaries"]
    assert nat["rules_scanned"] == 256
    assert nat["rules_single_block_optimal"] == 256
    assert nat["rules_nontrivial_strict_improvement"] == 0
    assert nat["rules_nontrivial_beats_no_boundary"] == 0
    assert nat["rules_nontrivial_sum_state_bits_below_no_boundary"] == 0
    coll = res["identifiability_and_controls"]["profile_collision_scan"]
    assert coll["transducers_scanned"] == 2304
    assert coll["distinct_profiles"] == 6
    assert coll["equal_profile_pairs_differing_persistence"] == 254000
    assert (
        res["identifiability_and_controls"]["trivial_vs_object_identical_cost"][
            "profiles_equal"
        ]
        is True
    )
    header = (BASE / "claims.tsv").read_text().splitlines()[0].split("\t")
    assert header == [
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
