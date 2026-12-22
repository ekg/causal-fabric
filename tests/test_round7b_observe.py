"""Exact tests for Round 7B lane 2: clock-free observation/control interfaces."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from experiments.round7b_observe.core import (
    HIDDEN_END_RESTRICTION,
    ObservationRestriction,
    ProtocolError,
    assign_wallclock_durations,
    endpoints_code,
    free_trajectories,
    pin_step,
    ring_event_step,
    ring_step,
    ring_trajectories,
    simulate_event_protocol,
    verify_ring_event_protocol,
)
from experiments.round7b_observe.observation import (
    evaluate_signatures,
    min_fixed_sensors,
    min_individual_observations,
    solve_min_queries_adaptive,
    timed_sensor_schedule_search,
    trajectory_signature,
)
from experiments.round7b_observe.control import (
    ControlEnvironment,
    LayeredPolicy,
    TransducerPolicy,
    clairvoyant_mask_evaluation,
    find_plan_noncausality_witness,
    min_actuator_mask_clairvoyant,
    min_actuator_mask_layered,
    min_actuator_mask_transducer_k1,
    observation_endpoints,
    observation_sensor_cells,
    policy_cost,
    replay_policy_event_record,
    synthesize_layered_policy,
    synthesize_transducer_policy,
    verify_layered_policy,
    verify_transducer_policy,
)
from experiments.round7b_observe.quotients import (
    explicit_clock_recovery,
    layered_quotient,
    time_invariant_quotient,
)

ROOT = Path(__file__).resolve().parents[1]
OBS_DIR = ROOT / "experiments" / "round7b_observe"


def _load_results() -> dict:
    return json.loads((OBS_DIR / "results.json").read_text(encoding="utf-8"))


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_manifest_hashes_match_results_and_sources() -> None:
    manifest = json.loads((OBS_DIR / "manifest.json").read_text(encoding="utf-8"))
    results_path = OBS_DIR / "results.json"
    assert manifest["results_sha256"] == _sha256(results_path)
    assert manifest["results_bytes"] == results_path.stat().st_size
    for name, digest in manifest["source_sha256"].items():
        assert _sha256(OBS_DIR / name) == digest
    results = _load_results()
    assert results["lane"] == "round7b-lane2-observe"
    assert results["model"]["wallclock_modeled"] is False


def test_event_interface_restriction_phase_and_wallclock_separation() -> None:
    # READ/WRITE/READY/TICK/END protocol semantics and restriction enforcement.
    actions = [
        [("READ", 0), ("WRITE", 0, 1)],
        [("READ", 0), ("WRITE", 0, 0)],
    ]
    rec = simulate_event_protocol(
        1, 2, 0, 2, actions, (0, 0), actuator_mask=1,
        restriction=HIDDEN_END_RESTRICTION,
    )
    assert rec.horizon_ticks == 2
    assert rec.reads == 2 and rec.writes == 2 and rec.ready_events == 2
    assert rec.clock_events == 0
    assert rec.physical_event_count == 13
    assert rec.observed_event_count == 2
    assert rec.sensor_channels == (0,)
    assert rec.actuator_channels == (0,)
    assert rec.states[-1] == 0
    # Direct pin-step rollout under the same controls reaches the same state.
    x = 0
    for t, u in enumerate([1, 0]):
        x = pin_step((1, 1), 2, x, 0, 1, u)
    assert x == 0

    # Disallowed READ and WRITE and quota violations raise ProtocolError.
    with pytest.raises(ProtocolError):
        simulate_event_protocol(1, 2, 0, 1, [[("READ", 1)]], (0,),
                                restriction=ObservationRestriction(allowed_channels=(0,)))
    with pytest.raises(ProtocolError):
        simulate_event_protocol(1, 2, 0, 1, [[("WRITE", 1, 0)]], (0,),
                                actuator_mask=1)
    with pytest.raises(ProtocolError):
        simulate_event_protocol(
            1, 2, 0, 1, [[("READ", 0), ("READ", 0)]], (0,),
            restriction=ObservationRestriction(visible_end=False, read_quota_per_epoch=1),
        )

    # PHASE event is an explicit clock-port input event, counted separately.
    rec_phase = simulate_event_protocol(
        1, 2, 0, 2,
        [[("PHASE", 0), ("WRITE", 0, 1)], [("PHASE", 1), ("WRITE", 0, 0)]],
        (0, 0), actuator_mask=1, restriction=HIDDEN_END_RESTRICTION,
    )
    assert rec_phase.clock_events == 2 and rec_phase.horizon_ticks == 2

    # Wall-clock durations change totals but not the observed behavior/horizon.
    n = rec.physical_event_count
    wc_a = assign_wallclock_durations(rec, [1] * n)
    wc_b = assign_wallclock_durations(rec, [i + 1 for i in range(n)])
    assert wc_a["total_wallclock"] != wc_b["total_wallclock"]
    assert wc_a["horizon_ticks"] == wc_b["horizon_ticks"] == 2
    assert wc_a["observed_output_events"] == wc_b["observed_output_events"]
    assert wc_a["behavior_depends_on_durations"] is False

    # END event coarsening as time-invariant observation restriction.
    rec_coarse = simulate_event_protocol(
        30, 2, 3, 1, [[]], (0,),
        restriction=ObservationRestriction(visible_end=True, end_map=(0, 0, 1, 1)),
    )
    assert rec_coarse.observed_output_events[0] == ("END", 1)
    assert endpoints_code(3, 2) == 3


def test_ring_event_feedback_equals_global_ring_protocol() -> None:
    res = verify_ring_event_protocol([18, 18, 18], 2, 2)
    assert res["mismatches"] == 0 and res["checks"] == 16
    for case in ([30, 110, 90], [51, 204, 15, 102]):
        w = 2 if len(case) == 3 else 3
        res = verify_ring_event_protocol(case, w, 2)
        assert res["mismatches"] == 0 and res["checks"] > 0
    # m=1 boundary pairs are exactly {0, 3}.
    pairs = {((q >> 0) & 1) << 1 | (q & 1) for q in (0, 1)}
    assert pairs == {0, 3}

    # Event feedback round matches one global ring step and exposes event fields.
    x, q = 2, 0
    x_next, q_next, b_emitted, e_emitted = ring_event_step([18] * 3, 2, x, q)
    g_next = ring_step([18] * 3, x | (q << 2))
    assert x_next == (g_next & 3)
    assert q_next == (g_next >> 2)
    assert b_emitted == 0 and e_emitted == endpoints_code(x, 2)
    assert (x_next, q_next) == (1, 1)


def test_sensor_channels_clockfree_vs_timed_schedules_and_witnesses() -> None:
    w, h = 2, 2
    trajs = free_trajectories(51, w, h)
    fixed = min_fixed_sensors(trajs, w, h, HIDDEN_END_RESTRICTION)
    assert fixed["min_sensor_count"] == 2 and fixed["optimal_masks"] == [3]

    timed = timed_sensor_schedule_search(trajs, w, h, HIDDEN_END_RESTRICTION)
    assert timed["min_max_ports"] == 1
    assert timed["min_max_ports_schedule"] == [0, 1, 2]
    assert timed["min_max_ports_schedule_union"] == 2
    assert timed["min_union_channels"] == 2
    sigs = [
        trajectory_signature(tr, h, tuple(timed["min_max_ports_schedule"]), HIDDEN_END_RESTRICTION)
        for tr in trajs
    ]
    ev = evaluate_signatures(trajs, sigs, [tr.x0 for tr in trajs])
    assert ev["valid"] and ev["ambiguous_label_pairs"] == 0
    assert ev["num_signatures"] == 4

    # Cross-check fixed hidden-END sensor minima against Round-4 context4_use.
    from experiments.context4_use import core as c4
    for r in (20, 51, 204, 235):
        base = c4.sensor_search(c4.free_trajectories(r, w, h), w, h)["exact_min_sensor_count"]
        ours = min_fixed_sensors(free_trajectories(r, w, h), w, h, HIDDEN_END_RESTRICTION)[
            "min_sensor_count"
        ]
        assert ours == base

    # Ring feedback sensor win (rule 27): one channel under ring, two under free.
    ring_trajs = ring_trajectories([27] * 3, w, h)
    ring_fixed = min_fixed_sensors(ring_trajs, w, h, HIDDEN_END_RESTRICTION)
    assert ring_fixed["min_sensor_count"] == 1 and ring_fixed["optimal_masks"] == [2]
    assert min_fixed_sensors(free_trajectories(27, w, h), w, h, HIDDEN_END_RESTRICTION)[
        "min_sensor_count"
    ] == 2

    # Observation restriction via visible/coarsened END events (held-out w=3,h=2).
    trajs3 = free_trajectories(20, 3, 2)
    hidden3 = min_fixed_sensors(trajs3, 3, 2, HIDDEN_END_RESTRICTION)
    visible3 = min_fixed_sensors(trajs3, 3, 2, ObservationRestriction())
    assert hidden3["min_sensor_count"] == 3 and hidden3["optimal_masks"] == [7]
    assert visible3["min_sensor_count"] == 1 and visible3["optimal_masks"] == [2]

    # Committed results agree with re-derived witness values.
    results = _load_results()
    witness = results["sensors"]["witnesses"]["W_TIMED_SENSOR_PORTS"]
    assert witness["fixed_min_channels"] == 2
    assert witness["timed_free_clock_min_max_ports"] == 1
    assert witness["timed_schedule_masks"] == [0, 1, 2]
    assert witness["explicit_clock_accounting"]["internal_phase_state_bits"] == 2
    assert witness["explicit_clock_accounting"]["phase_bits_per_event"] == 2


def test_adaptive_query_witness_and_read_quota_restriction() -> None:
    w, h, r = 3, 2, 20
    X0 = (0, 1, 3, 4)
    trajs = free_trajectories(r, w, h, init_states=X0)

    hidden = solve_min_queries_adaptive(trajs, w, h, HIDDEN_END_RESTRICTION, want_policy=True)
    hidden_ind = min_individual_observations(trajs, w, h, HIDDEN_END_RESTRICTION)
    hidden_grp = min_fixed_sensors(trajs, w, h, HIDDEN_END_RESTRICTION)
    assert hidden.possible and hidden.min_queries == 2
    assert hidden_ind["min_individual_observations"] == 3
    assert hidden_grp["min_sensor_count"] == 2 and hidden_grp["optimal_masks"] == [6]
    assert hidden.verified_trajectories == len(trajs) == 64
    assert hidden.verification_mismatches == 0
    assert hidden.max_queries_verified == 2
    assert hidden.policy_node_count == 8 and hidden.policy_leaf_count == 4

    left_rest = ObservationRestriction(end_map=(0, 0, 1, 1))
    left = solve_min_queries_adaptive(trajs, w, h, left_rest, want_policy=True)
    left_ind = min_individual_observations(trajs, w, h, left_rest)
    assert left.possible and left.min_queries == 1
    assert left_ind["min_individual_observations"] == 2
    assert left.verified_trajectories == 64 and left.verification_mismatches == 0
    assert left.max_queries_verified == 1

    # Per-epoch READ quota is an event-count restriction, not a wall-clock rate.
    for quota, expected_possible, expected_queries in [(1, False, None), (2, True, 2)]:
        rest = ObservationRestriction(visible_end=False, read_quota_per_epoch=quota)
        res = solve_min_queries_adaptive(trajs, w, h, rest)
        assert res.possible is expected_possible
        assert res.min_queries == expected_queries
    rest_left_q1 = ObservationRestriction(
        visible_end=True, end_map=(0, 0, 1, 1), read_quota_per_epoch=1
    )
    assert solve_min_queries_adaptive(trajs, w, h, rest_left_q1).min_queries == 1

    # Committed witness agrees and includes the verified policy tree.
    results = _load_results()
    committed = results["queries"]["witnesses"]["W_ADAPTIVE_QUERY"]["variants"]
    assert committed["hidden"]["adaptive_min_queries"] == 2
    assert committed["hidden"]["individual_min"] == 3
    assert committed["hidden"]["policy_verified_trajectories"] == 64
    assert committed["hidden"]["policy_verification_mismatches"] == 0
    assert committed["hidden"]["read_quota_per_epoch"]["1"]["possible"] is False
    assert committed["end_left"]["adaptive_min_queries"] == 1
    assert committed["end_left"]["individual_min"] == 2
    assert committed["hidden"]["policy"] == hidden.policy


def test_control_clockfree_vs_layered_vs_clairvoyant_witnesses() -> None:
    w, h = 2, 2
    X0 = tuple(range(4))
    env1 = ControlEnvironment("free", (1,) * w, w, h, X0)
    for obs in (observation_sensor_cells(w, [0]),
                observation_endpoints(w, (0, 0, 1, 1), "end_left")):
        lay = min_actuator_mask_layered(env1, obs)
        k1 = min_actuator_mask_transducer_k1(env1, obs)
        assert lay["min_actuator_count"] == 1 and lay["optimal_masks"] == [1, 2]
        assert k1["min_actuator_count"] == 2 and k1["optimal_masks"] == [3]
        k2 = synthesize_transducer_policy(env1, obs, 0b01, max_states=2)
        assert k2["possible"] and k2["search"]["min_states_found"] == 2
        assert k2["search"]["tables_checked"] == 245
        v2 = verify_transducer_policy(k2["policy"], env1)
        assert v2["runs_verified"] == 64 and v2["mismatches"] == 0
        lay_v = verify_layered_policy(lay["witness_policy"], env1)
        assert lay_v["runs_verified"] == 64 and lay_v["mismatches"] == 0
        cost_lay = policy_cost(lay["witness_policy"], env1)
        cost_k2 = policy_cost(k2["policy"], env1)
        assert cost_lay["persistent_state_bits"] == 0
        assert cost_lay["action_layers"] == 2
        assert cost_lay["internal_phase_counter_bits_for_actions"] == 1
        assert cost_lay["phase_events_if_explicit_port"] == 2
        assert cost_lay["table_bits"] == 4
        assert cost_k2["persistent_state_bits"] == 1
        assert cost_k2["table_bits"] == 8

    # Event interface accounting: same observation bit via END vs READ events.
    obs_el = observation_endpoints(w, (0, 0, 1, 1), "end_left")
    obs_s0 = observation_sensor_cells(w, [0])
    lay_el = synthesize_layered_policy(env1, obs_el, 0b01)["policy"]
    lay_s0 = synthesize_layered_policy(env1, obs_s0, 0b01)["policy"]
    rec_el = replay_policy_event_record(lay_el, env1, 0, (0, 0))
    rec_s0 = replay_policy_event_record(lay_s0, env1, 0, (0, 0))
    assert rec_el.horizon_ticks == rec_s0.horizon_ticks == 2
    assert rec_el.states[-1] == rec_s0.states[-1] == 0
    assert (rec_el.reads, rec_el.observed_event_count, rec_el.physical_event_count) == (0, 3, 9)
    assert (rec_s0.reads, rec_s0.observed_event_count, rec_s0.physical_event_count) == (2, 2, 13)

    # Ring feedback: rule 6 needs zero actuators under coupled ring vs 2 free.
    env_r6 = ControlEnvironment("ring", (6,) * w, w, h, X0, cell_rules=(6,) * 3)
    env_f6 = ControlEnvironment("free", (6,) * w, w, h, X0)
    obs_ep = observation_endpoints(w)
    ring6 = min_actuator_mask_transducer_k1(env_r6, obs_ep)
    assert ring6["min_actuator_count"] == 0 and ring6["optimal_masks"] == [0]
    assert verify_transducer_policy(ring6["witness_policy"], env_r6)["mismatches"] == 0
    assert min_actuator_mask_transducer_k1(env_f6, obs_ep)["min_actuator_count"] == 2
    # Ring clock witness: rule 1 sensor 0, 1 actuator layered/K2 vs K1 needing 2.
    env_r1 = ControlEnvironment("ring", (1,) * w, w, h, X0, cell_rules=(1,) * 3)
    r1_lay = min_actuator_mask_layered(env_r1, obs_s0)
    r1_k1 = min_actuator_mask_transducer_k1(env_r1, obs_s0)
    r1_k2 = synthesize_transducer_policy(env_r1, obs_s0, 0b01, max_states=2)
    assert r1_lay["min_actuator_count"] == 1
    assert r1_k1["min_actuator_count"] == 2
    assert r1_k2["possible"]
    assert verify_transducer_policy(r1_k2["policy"], env_r1)["runs_verified"] == 8

    # Clairvoyant plan baseline is non-causal: rule 18 mask 1 is feasible for a
    # plan but impossible for an online layered/K1 policy with that mask.
    env18 = ControlEnvironment("free", (18,) * w, w, h, X0)
    cl = clairvoyant_mask_evaluation(env18, 0b01, want_plan=True)
    assert cl["feasible"] and cl["covered_pairs"] == 64 and cl["plan_table_bits"] == 128
    conflict = find_plan_noncausality_witness(env18, obs_ep, 0b01, cl["plans"])
    assert conflict["conflict_groups"] > 0
    first = conflict["first_conflict"]
    assert first["epoch"] == 0 and first["observation_history"] == [0]
    assert set(first["actions"]) == {0, 1}
    assert synthesize_layered_policy(env18, obs_ep, 0b01)["possible"] is False
    lay18 = min_actuator_mask_layered(env18, obs_ep)
    assert lay18["min_actuator_count"] == 2 and lay18["optimal_masks"] == [3]
    assert verify_layered_policy(lay18["witness_policy"], env18)["mismatches"] == 0
    # The two conflicting plan entries both reach the target under their full plans.
    for entry in first["entries"]:
        key = (entry["x0"], tuple(entry["boundary_word"]))
        acts = cl["plans"][key]
        assert acts[0] == entry["action"]
        x = entry["x0"]
        for t, u in enumerate(acts):
            x = pin_step(env18.rules, w, x, entry["boundary_word"][t], 0b01, u)
        assert x == 0
    # Full plan verification.
    plan_verified = 0
    for (x0, word), acts in cl["plans"].items():
        x = x0
        for t, u in enumerate(acts):
            x = pin_step(env18.rules, w, x, word[t], 0b01, u)
        plan_verified += 1
        assert x == 0
    assert plan_verified == 64


def test_quotient_clock_gap_witness_and_explicit_clock_recovery() -> None:
    r, w, h = 15, 4, 1
    lq = layered_quotient(r, w, h)
    ti = time_invariant_quotient(r, w, verification_horizon=h)
    rec = explicit_clock_recovery(lq, r, w, h)
    assert lq["class_counts"] == [8, 4]
    assert lq["persistent_bits_free_clock"] == 3
    assert lq["transition_errors"] == 0 and lq["output_errors"] == 0
    assert lq["replay_mismatches"] == 0
    assert ti["class_count"] == 16 and ti["persistent_bits"] == 4
    assert ti["transition_errors"] == 0 and ti["output_errors"] == 0
    assert ti["replay_checks"] == 128 and ti["replay_mismatches"] == 0
    assert ti["pair_count"] == 120 and ti["distinguish_failures"] == 0
    assert ti["max_distinguishing_word_length"] == 2
    assert rec["recovery_verified"] is True
    ext = rec["external_phase_port"]
    internal = rec["internal_phase_state"]
    assert ext["persistent_state_bits"] == 3
    assert ext["clock_events_after_reset"] == 1
    assert ext["clock_events_including_initial"] == 2
    assert ext["phase_bits_per_event"] == 1
    assert ext["clock_payload_bits_after_reset"] == 1
    assert ext["replay_mismatches"] == 0
    assert internal["persistent_state_bits"] == 4
    assert internal["exact_reachable_states"] == 12
    assert internal["clock_events"] == 0 and internal["replay_mismatches"] == 0

    # Observation restriction coarsening changes layered classes (rule 30).
    lq_id = layered_quotient(30, 2, 2)
    lq_left = layered_quotient(30, 2, 2, end_map=(0, 0, 1, 1))
    lq_const = layered_quotient(30, 2, 2, end_map=(0, 0, 0, 0))
    assert lq_id["class_counts"] == [4, 4, 4]
    assert lq_left["class_counts"] == [4, 3, 2]
    assert lq_const["class_counts"] == [1, 1, 1]
    ti_left = time_invariant_quotient(30, 2, end_map=(0, 0, 1, 1), verification_horizon=2)
    assert ti_left["class_count"] == 4
    assert ti_left["distinguish_failures"] == 0 and ti_left["replay_mismatches"] == 0

    # Committed results agree on the clock-gap witness and gap counts.
    results = _load_results()
    witness = results["quotients"]["witnesses"]["W_CLOCK_QUOTIENT_GAP"]
    assert witness["layered_class_counts"] == [8, 4]
    assert witness["free_clock_persistent_bits"] == 3
    assert witness["time_invariant_classes"] == 16
    assert witness["time_invariant_persistent_bits"] == 4
    assert witness["explicit_clock_recovery"]["recovery_verified"] is True
    assert results["quotients"]["sweeps"]["free_w4_h1_all_256"]["bit_gap_count"] == 16
    assert results["quotients"]["sweeps"]["free_w3_h1_all_256"]["strict_state_count_gap_count"] == 22
    assert results["quotients"]["sweeps"]["free_w3_h1_all_256"]["bit_gap_count"] == 0
    assert results["quotients"]["sweeps"]["free_w2_h2_all_256"]["p_inf_vs_max_layered_classes"] == {
        "lt": 0, "eq": 256, "gt": 0
    }


def test_all_configuration_verification_counts_zero_errors() -> None:
    results = _load_results()
    vg = results["verification_global"]
    for key, value in vg.items():
        if any(token in key for token in ("mismatch", "error", "failure")):
            assert value == 0, (key, value)
    assert vg["ring_event_protocol_checks"] >= 4096
    assert vg["control_free_policy_runs_verified"] > 0
    assert vg["control_ring_policy_runs_verified"] > 0
    assert vg["sensor_optimal_mask_signature_checks"] > 0
    assert vg["quotient_replay_checks"] > 0
    assert vg["quotient_recovery_replay_checks"] > 0
    assert vg["sensor_context4_use_free_crosscheck_checks"] == 256
    assert vg["sensor_context4_use_ring_crosscheck_checks"] == 256
    assert vg["control_context4_use_free_clairvoyant_checks"] == 256


def test_baseline_comparison_counts_match_exact_recomputations() -> None:
    results = _load_results()
    bs = results["baseline_comparison_summary"]
    assert bs["sensor_fixed_channels_vs_timed_schedule_ports_hidden_free_w2h2"][
        "timed_ports_lt_fixed_count"
    ] == 2
    assert bs["sensor_ring_feedback_vs_free_fixed_channels"] == {"lt": 18, "eq": 238, "gt": 0}
    assert bs["query_adaptive_vs_nonadaptive_timed_individual_w2h2"]["hidden"] == {
        "lt": 0, "eq": 256, "gt": 0
    }
    control = bs["control_clairvoyant_vs_online_layered_vs_clockfree_k1_free_w2h2"]
    assert control["endpoints"]["clairvoyant_vs_layered"] == {"lt": 60, "eq": 196, "gt": 0}
    assert control["endpoints"]["layered_vs_k1"] == {"lt": 20, "eq": 236, "gt": 0}
    assert control["sensor0"]["clairvoyant_vs_layered"] == {"lt": 64, "eq": 192, "gt": 0}
    assert control["sensor0"]["layered_vs_k1"] == {"lt": 21, "eq": 235, "gt": 0}
    assert control["end_left"]["clairvoyant_vs_layered"] == {"lt": 64, "eq": 192, "gt": 0}
    assert control["end_left"]["layered_vs_k1"] == {"lt": 21, "eq": 235, "gt": 0}
    ring = bs["control_ring_feedback_effects"]
    assert ring["ring_k1_vs_free_k1"] == {"lt": 18, "eq": 238, "gt": 0}
    assert ring["ring_layered_vs_free_layered"] == {"lt": 39, "eq": 217, "gt": 0}
    assert ring["ring_layered_vs_ring_k1"] == {"lt": 39, "eq": 217, "gt": 0}
    assert ring["ring_k1_vs_robust_clairvoyant"] == {"lt": 9, "eq": 181, "gt": 66}
    # Recompute the rule-18 clairvoyant/layered inversion directly.
    env18 = ControlEnvironment("free", (18, 18), 2, 2, (0, 1, 2, 3))
    obs = observation_endpoints(2)
    assert min_actuator_mask_clairvoyant(env18)["min_actuator_count"] == 1
    assert min_actuator_mask_layered(env18, obs)["min_actuator_count"] == 2


def test_wall_clock_demo_record_and_interface_event_accounting() -> None:
    results = _load_results()
    demo = results["event_interface_demo"]
    assert demo["same_horizon_ticks"] is True
    assert demo["different_physical_event_counts"] is True
    assert demo["different_read_counts"] is True
    assert demo["identical_observed_behavior_under_different_durations"] is True
    assert demo["wallclock_modeled"] is False
    a = demo["wallclock_assignment_a"]
    b = demo["wallclock_assignment_b"]
    assert a["horizon_ticks"] == b["horizon_ticks"] == 2
    assert a["total_wallclock"] != b["total_wallclock"]
    el = demo["end_left_event_record"]
    s0 = demo["sensor0_event_record"]
    assert (el["horizon_ticks"], el["physical_event_count"], el["observed_event_count"], el["reads"]) == (2, 9, 3, 0)
    assert (s0["horizon_ticks"], s0["physical_event_count"], s0["observed_event_count"], s0["reads"]) == (2, 13, 2, 2)
    assert el["wallclock_modeled"] is False and s0["wallclock_modeled"] is False
