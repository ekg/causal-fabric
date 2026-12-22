"""Exact deterministic tests for Round 5, lane 4 (temporally correlated CA environments)."""

from __future__ import annotations

import hashlib
import json
import sys
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.contextual_ca import core
from experiments.context4_ca_partial import replacement as lane3_rp
from experiments.round5_boundary_ca import (
    accounting,
    analysis,
    finite_state,
    processes as proc,
    tasks,
)

LANE_DIR = ROOT / "experiments" / "round5_boundary_ca"
DATA_DIR = LANE_DIR / "data"
HELDOUT_RULES = [20, 38, 57, 58, 75, 77, 78, 87, 92, 102, 118, 147, 178, 184, 187, 235]


def _load_results() -> dict:
    return json.loads((DATA_DIR / "results.json").read_text())


def _load_manifest() -> dict:
    return json.loads((DATA_DIR / "manifest.json").read_text())


def _parse_replacement(raw: dict) -> dict:
    repl = {
        "class_counts": tuple(int(x) for x in raw["class_counts"]),
        "initial_map": {int(k): int(v) for k, v in raw["initial_map"].items()},
        "transition_table": [
            {
                (int(k.split(",")[0]), int(k.split(",")[1])): int(v)
                for k, v in tab.items()
            }
            for tab in raw["transition_table"]
        ],
        "trace_class_labels": [
            {int(k): int(v) for k, v in row.items()}
            for row in raw["trace_class_labels"]
        ],
        "final_class_labels": {
            int(k): int(v) for k, v in raw["final_class_labels"].items()
        },
    }
    if "interface_outputs" in raw:
        repl["interface_outputs"] = [
            {int(k): int(v) for k, v in row.items()}
            for row in raw["interface_outputs"]
        ]
    if "reachable_states" in raw:
        repl["reachable_states"] = raw["reachable_states"]
    return repl


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _independent_open_loop_check(
    step_fn, trace_fn, final_fn, initial_states, words, repl, h
) -> dict:
    """Independent straightforward product rollout over words and initial states."""
    errors = []
    rollouts = 0
    for word in words:
        for x0 in initial_states:
            states = [x0]
            x = x0
            for b in word:
                x = step_fn(x, b)
                states.append(x)
            target = [trace_fn(states[t], t) for t in range(h)]
            target.append(final_fn(states[h]))
            u = repl["initial_map"][x0]
            got = []
            for t in range(h):
                got.append(repl["trace_class_labels"][t][u])
                u = repl["transition_table"][t][(u, word[t])]
            got.append(repl["final_class_labels"][u])
            rollouts += 1
            if got != target:
                errors.append((word, x0, got, target))
    return {"ok": not errors, "errors": errors[:5], "rollouts": rollouts}


def _independent_feedback_rollout(
    rule: int,
    w: int,
    h: int,
    N: int,
    pos: int,
    initial_mode: str,
    repl: dict,
    trace_modes,
    final_mode: str,
) -> dict:
    """Independent coupled ring rollout over all initial global configurations."""
    block_positions = [((pos + i) % N) for i in range(w)]
    block_set = set(block_positions)
    ext_positions = [c for c in range(N) if c not in block_set]
    ext_mask = 0
    for c in ext_positions:
        ext_mask |= 1 << c
    globals0 = core.ring_initial_globals(N, block_positions, initial_mode)
    errors = []
    for g0 in globals0:
        g = g0
        block_states = []
        target_inputs = []
        for t in range(h + 1):
            block_states.append(core.extract_positions(g, block_positions))
            if t < h:
                L = core.bit(g, (pos - 1) % N)
                R = core.bit(g, (pos + w) % N)
                target_inputs.append((L << 1) | R)
                g = core.ring_step_global(g, N, [rule] * N, block_set)
        target_obs = [
            core.trace_label(block_states[t], w, trace_modes[t]) for t in range(h)
        ] + [core.final_label(block_states[h], w, final_mode)]
        x0 = core.extract_positions(g0, block_positions)
        u = repl["initial_map"][x0]
        ext = g0 & ext_mask
        got_obs = []
        for t in range(h):
            ep = repl["interface_outputs"][t][u]
            left = (ep >> 1) & 1
            right = ep & 1
            trace_ep = analysis.trace_label_from_endpoint_pair(ep, trace_modes[t])
            got_obs.append(trace_ep)
            if trace_ep != repl["trace_class_labels"][t][u]:
                errors.append(("trace-label-mismatch", g0, t, ep))
            L = core.bit(ext, (pos - 1) % N)
            R = core.bit(ext, (pos + w) % N)
            a = (L << 1) | R
            u = repl["transition_table"][t][(u, a)]
            # Assemble the ring with block endpoints from the replacement output.
            g2 = ext
            for p in block_positions:
                g2 &= ~(1 << p)
            if left:
                g2 |= 1 << block_positions[0]
            if right:
                g2 |= 1 << block_positions[-1]
            next_ext = 0
            for c in ext_positions:
                l = core.bit(g2, (c - 1) % N)
                cc = core.bit(g2, c)
                r = core.bit(g2, (c + 1) % N)
                next_ext |= core.rule_bit(rule, l, cc, r) << c
            ext = next_ext
        got_obs.append(repl["final_class_labels"][u])
        if got_obs != target_obs:
            errors.append((g0, got_obs, target_obs))
    return {
        "ok": not errors,
        "errors": errors[:5],
        "initial_global_count": len(globals0),
    }


# ---------------------------------------------------------------------------
# Manifest and witnesses
# ---------------------------------------------------------------------------


def test_manifest_and_source_hashes_are_exact():
    manifest = _load_manifest()
    data = (DATA_DIR / "results.json").read_bytes()
    assert manifest["lane"] == "round5-lane4-boundary-ca"
    assert manifest["results_file"] == "results.json"
    assert manifest["results_bytes"] == len(data)
    assert manifest["results_sha256"] == _sha256_bytes(data)
    assert manifest["parameters"]["heldout_rules"] == HELDOUT_RULES
    for name, digest in manifest["source_sha256"].items():
        assert _sha256_bytes((LANE_DIR / name).read_bytes()) == digest, name
    results = _load_results()
    assert results["lane"] == "round5-lane4-boundary-ca"
    assert results["verification_summary"]["scan_monotonicity_violations"] == 0
    assert results["verification_summary"]["scan_persistent_bit_increase_count"] == 0
    assert results["verification_summary"]["scan_max_class_increase_count"] == 0
    assert results["verification_summary"]["scan_objective_increase_count"] == 0


def test_finite_state_witnesses_and_exhaustive_counts():
    results = _load_results()
    fs = results["finite_state_witnesses"]

    # Smallest region: 2 states, h=2, periodic-phase streams {01,10}.
    rec = fs["n2_h2_periodic_phase"]
    delta = tuple(tuple(row) for row in rec["delta"])
    final = tuple(rec["final_labels"])
    aut = proc.periodic_phase_streams("fsm_periodic", (0, 1), 2)
    robust_words = tuple(product((0, 1), repeat=2))
    assert rec["actual_words"] == [[0, 1], [1, 0]]
    assert rec["per_time_alphabets"] == [[0, 1], [0, 1]]
    qa = finite_state.fsm_quotient(delta, final, 2, aut.allowed_words())
    qr = finite_state.fsm_quotient(delta, final, 2, robust_words)
    assert qa["class_counts"] == [1, 1, 1] and qa["persistent_bits"] == 0
    assert qr["class_counts"] == [2, 2, 2] and qr["persistent_bits"] == 1
    assert rec["actual_quotient"]["class_counts"] == [1, 1, 1]
    assert rec["robust_quotient"]["class_counts"] == [2, 2, 2]
    arb_a = _parse_replacement(rec["actual_arbitrary_replacement"])
    arb_r = _parse_replacement(rec["robust_arbitrary_replacement"])
    assert arb_a["class_counts"] == (1, 1, 1)
    assert arb_r["class_counts"] == (2, 2, 2)
    v_a = finite_state.verify_fsm_replacement(aut, delta, final, 2, arb_a)
    robust_aut = proc.cartesian_alphabet_automaton("robust", aut.per_time_alphabets(), 2)
    v_r = finite_state.verify_fsm_replacement(robust_aut, delta, final, 2, arb_r)
    assert v_a["ok"] and v_a["rollout_count"] == 4
    assert v_r["ok"] and v_r["rollout_count"] == 8
    assert rec["persistent_bit_drop_quotient"] == 1
    assert rec["persistent_bit_drop_arbitrary"] == 1
    ms = rec["memory_substitution"]
    assert ms["region_bits_saved"] == 1
    assert ms["combined_actual_region_plus_process"] == ms["combined_robust_region_plus_zero_process"] == 1
    assert ms["combined_robust_region_plus_same_process"] == 2
    # Quotient replacement product verification matches independent rollout.
    qrep = analysis.quotient_to_replacement(qa, 2)
    ind = _independent_open_loop_check(
        lambda x, b: delta[x][b],
        lambda x, t: 0,
        lambda x: final[x],
        range(2),
        aut.allowed_words(),
        qrep,
        2,
    )
    assert ind["ok"] and ind["rollouts"] == 4

    # 2 states, h=3, parity-even streams on {0,1}.
    rec3 = fs["n2_h3_parity_even"]
    aut3 = proc.parity_streams("fsm_parity", (0, 1), 3, parity=0)
    robust3 = tuple(product((0, 1), repeat=3))
    qa3 = finite_state.fsm_quotient(delta, final, 3, aut3.allowed_words())
    qr3 = finite_state.fsm_quotient(delta, final, 3, robust3)
    assert qa3["class_counts"] == [1, 1, 1, 1] and qa3["persistent_bits"] == 0
    assert qr3["class_counts"] == [2, 2, 2, 2] and qr3["persistent_bits"] == 1
    assert rec3["per_time_alphabets"] == [[0, 1]] * 3
    v3 = finite_state.verify_fsm_replacement(
        aut3, delta, final, 3, analysis.quotient_to_replacement(qa3, 3)
    )
    assert v3["ok"] and v3["rollout_count"] == 8

    # 3 states, h=2, constant/all-0/all-1 streams.
    rec_c = fs["n3_h2_constant_streams"]
    delta_c = tuple(tuple(row) for row in rec_c["delta"])
    final_c = tuple(rec_c["final_labels"])
    aut_c = proc.constant_streams("fsm_constant", (0, 1), 2)
    robust_c = tuple(product((0, 1), repeat=2))
    qa_c = finite_state.fsm_quotient(delta_c, final_c, 2, aut_c.allowed_words())
    qr_c = finite_state.fsm_quotient(delta_c, final_c, 2, robust_c)
    assert qa_c["class_counts"] == [1, 1, 1] and qa_c["persistent_bits"] == 0
    assert qr_c["class_counts"] == [2, 2, 2] and qr_c["persistent_bits"] == 1
    assert rec_c["per_time_alphabets"] == [[0, 1], [0, 1]]
    arb_ac = _parse_replacement(rec_c["actual_arbitrary_replacement"])
    arb_rc = _parse_replacement(rec_c["robust_arbitrary_replacement"])
    assert arb_ac["class_counts"] == (1, 1, 1)
    assert arb_rc["class_counts"] == (2, 2, 2)
    v_ac = finite_state.verify_fsm_replacement(aut_c, delta_c, final_c, 2, arb_ac)
    robust_aut_c = proc.cartesian_alphabet_automaton("robustc", aut_c.per_time_alphabets(), 2)
    v_rc = finite_state.verify_fsm_replacement(robust_aut_c, delta_c, final_c, 2, arb_rc)
    assert v_ac["ok"] and v_ac["rollout_count"] == 6
    assert v_rc["ok"] and v_rc["rollout_count"] == 12
    assert rec_c["persistent_bit_drop_quotient"] == 1
    assert rec_c["persistent_bit_drop_arbitrary"] == 1

    # 3 states occurrence-splitting witness: quotient tie, arbitrary 2 -> 1 bits.
    rec_o = fs["n3_h2_occurrence_splitting"]
    delta_o = tuple(tuple(row) for row in rec_o["delta"])
    qa_o = finite_state.fsm_quotient(delta_o, final_c, 2, aut_c.allowed_words())
    qr_o = finite_state.fsm_quotient(delta_o, final_c, 2, robust_c)
    assert qa_o["class_counts"] == [3, 2, 2] and qa_o["persistent_bits"] == 2
    assert qr_o["class_counts"] == [3, 2, 2] and qr_o["persistent_bits"] == 2
    arb_ao = _parse_replacement(rec_o["actual_arbitrary_replacement"])
    arb_ro = _parse_replacement(rec_o["robust_arbitrary_replacement"])
    assert arb_ao["class_counts"] == (2, 2, 2)
    assert arb_ro["class_counts"] == (3, 2, 2)
    assert finite_state.verify_fsm_replacement(aut_c, delta_o, final_c, 2, arb_ao)["ok"]
    assert finite_state.verify_fsm_replacement(robust_aut_c, delta_o, final_c, 2, arb_ro)["ok"]
    assert rec_o["quotient_tie"] is True
    assert rec_o["persistent_bit_drop_arbitrary"] == 1

    # Exact exhaustive small search counts independently reproduced.
    search_n2 = finite_state.exhaustive_small_search(
        2, 2, ["constant", "periodic_phase", "parity_even"]
    )
    stored_n2 = fs["exhaustive_searches"]["n2_h2_all_processes"]
    for fam in ["constant", "periodic_phase", "parity_even"]:
        assert (
            search_n2["by_family"][fam]["strict_persistent_bit_reduction_count"]
            == stored_n2["by_family"][fam]["strict_persistent_bit_reduction_count"]
        )
        assert (
            search_n2["by_family"][fam]["machines_with_both_final_labels"]
            == stored_n2["by_family"][fam]["machines_with_both_final_labels"]
        )
    assert stored_n2["by_family"]["constant"]["strict_persistent_bit_reduction_count"] == 0
    assert stored_n2["by_family"]["periodic_phase"]["strict_persistent_bit_reduction_count"] == 8
    search_n3 = finite_state.exhaustive_small_search(3, 2, ["constant"])
    stored_n3 = fs["exhaustive_searches"]["n3_h2_constant_only"]
    assert (
        search_n3["by_family"]["constant"]["strict_persistent_bit_reduction_count"]
        == stored_n3["by_family"]["constant"]["strict_persistent_bit_reduction_count"]
        == 600
    )
    assert stored_n3["by_family"]["constant"]["machines_with_both_final_labels"] == 4374


def test_ca_open_loop_witnesses_are_product_verified():
    results = _load_results()
    ca = results["ca_witnesses"]

    # Smallest CA witness: w=1,h=2 rule 4 periodic phases {03,30}.
    rec = ca["smallest_w1_h2_rule4_periodic03"]
    aut = proc.periodic_phase_streams("periodic03", (0, 3), 2)
    an = analysis.open_loop_ca_analysis(
        4, 1, 2, aut, ("none", "none"), "parity", include_classes=True
    )
    assert an["actual_quotient"]["class_counts"] == [1, 1, 1]
    assert an["actual_quotient"]["persistent_bits"] == 0
    assert an["robust_td_quotient"]["class_counts"] == [2, 2, 2]
    assert an["robust_td_quotient"]["persistent_bits"] == 1
    assert rec["per_time_alphabets"] == [[0, 3], [0, 3]]
    assert rec["memory_substitution"]["region_bits_saved_by_temporal_correlation"] == 1
    assert rec["memory_substitution"]["combined_persistent_bits_actual_quotient_plus_process"] == 1
    assert rec["memory_substitution"]["combined_persistent_bits_robust_plus_zero_process"] == 1
    # Product verification of quotient and both h=2 arbitrary replacements.
    qrep = analysis.quotient_to_replacement(an["_q_actual"], 2)
    step = lambda x, b: core.block_step(4, 1, x, b)
    trace_fn = lambda x, t: core.trace_label(x, 1, "none")
    final_fn = lambda x: core.final_label(x, 1, "parity")
    ver = analysis.verify_open_loop_replacement(
        aut, step, trace_fn, final_fn, 2, [0, 1], qrep
    )
    assert ver["ok"] and ver["rollout_count"] == 4
    arb = _parse_replacement(rec["exact_h2_arbitrary_replacement"]["actual"])
    robust_aut = proc.cartesian_alphabet_automaton(
        "robust", aut.per_time_alphabets(), 2
    )
    arb_r = _parse_replacement(rec["exact_h2_arbitrary_replacement"]["robust_td"])
    assert analysis.verify_open_loop_replacement(
        aut, step, trace_fn, final_fn, 2, [0, 1], arb
    )["ok"]
    assert analysis.verify_open_loop_replacement(
        robust_aut, step, trace_fn, final_fn, 2, [0, 1], arb_r
    )["ok"]
    assert rec["exact_h2_arbitrary_replacement"]["persistent_bit_drop"] == 1

    # w=2,h=2 rule 10 constant streams {00,33}; quotient and arbitrary 1 vs 2 bits.
    rec10 = ca["w2_h2_rule10_constant03"]
    aut10 = proc.constant_streams("constant03", (0, 3), 2)
    an10 = analysis.open_loop_ca_analysis(
        10, 2, 2, aut10, ("none", "none"), "parity", include_classes=True
    )
    assert an10["actual_quotient"]["class_counts"] == [1, 1, 2]
    assert an10["actual_quotient"]["persistent_bits"] == 1
    assert an10["robust_td_quotient"]["class_counts"] == [4, 3, 2]
    assert an10["robust_td_quotient"]["persistent_bits"] == 2
    step10 = lambda x, b: core.block_step(10, 2, x, b)
    trace10 = lambda x, t: core.trace_label(x, 2, "none")
    final10 = lambda x: core.final_label(x, 2, "parity")
    arb10 = _parse_replacement(rec10["exact_h2_arbitrary_replacement"]["actual"])
    ver10 = analysis.verify_open_loop_replacement(
        aut10, step10, trace10, final10, 2, list(range(4)), arb10
    )
    assert ver10["ok"] and ver10["rollout_count"] == 8
    assert rec10["exact_h2_arbitrary_replacement"]["persistent_bit_drop"] == 1

    # w=2,h=2 rule 4 periodic phases: memory 0 vs 1 bits and actuator 0 vs 1.
    rec_p = ca["w2_h2_rule4_periodic03_actuator"]
    aut_p = proc.periodic_phase_streams("periodic03", (0, 3), 2)
    an_p = analysis.open_loop_ca_analysis(
        4, 2, 2, aut_p, ("none", "none"), "parity", include_classes=True
    )
    assert an_p["actual_quotient"]["class_counts"] == [1, 1, 1]
    assert an_p["actual_quotient"]["persistent_bits"] == 0
    assert an_p["robust_td_quotient"]["persistent_bits"] == 1
    assert rec_p["sensor_task"]["actual"]["min_sensor_count"] == 2
    assert rec_p["sensor_task"]["robust_alphabet"]["min_sensor_count"] == 2
    assert rec_p["actuator_task"]["actual"]["min_actuator_count"] == 0
    assert rec_p["actuator_task"]["actual"]["optimal_masks"] == [0]
    assert rec_p["actuator_task"]["robust_alphabet"]["min_actuator_count"] == 1
    assert rec_p["actuator_task"]["robust_alphabet"]["optimal_masks"] == [1, 2]
    assert rec_p["actuator_task"]["clairvoyant_plan_table_bits_actual"] == 0
    assert rec_p["actuator_task"]["clairvoyant_plan_table_bits_robust"] == 32
    for item in rec_p["actuator_mask_verification"]["actual_optimal_masks_bruteforce"]:
        assert item["ok"] is True
    for item in rec_p["actuator_mask_verification"]["robust_optimal_masks_bruteforce"]:
        assert item["ok"] is True
    # Independent brute-force recomputation of optimal masks.
    assert tasks.min_actuator_masks(4, 2, 2, aut_p.allowed_words())["min_actuator_count"] == 0
    robust_words_p = list(product((0, 3), repeat=2))
    assert tasks.min_actuator_masks(4, 2, 2, robust_words_p)["min_actuator_count"] == 1

    # Held-out rule 75, w=2,h=3 constant streams: quotient 1 vs 2 bits.
    rec75 = ca["heldout_w2_h3_rule75_constant03"]
    aut3 = proc.constant_streams("constant03", (0, 3), 3)
    an75 = analysis.open_loop_ca_analysis(
        75, 2, 3, aut3, ("none",) * 3, "parity", include_classes=True
    )
    assert an75["actual_quotient"]["class_counts"] == [1, 1, 1, 2]
    assert an75["actual_quotient"]["persistent_bits"] == 1
    assert an75["robust_td_quotient"]["class_counts"] == [4, 4, 3, 2]
    assert an75["robust_td_quotient"]["persistent_bits"] == 2
    assert rec75["per_time_alphabets"] == [[0, 3]] * 3
    step75 = lambda x, b: core.block_step(75, 2, x, b)
    trace3 = lambda x, t: core.trace_label(x, 2, "none")
    final3 = lambda x: core.final_label(x, 2, "parity")
    ver75 = analysis.verify_open_loop_replacement(
        aut3, step75, trace3, final3, 3, list(range(4)),
        analysis.quotient_to_replacement(an75["_q_actual"], 3),
    )
    assert ver75["ok"] and ver75["rollout_count"] == 8
    assert rec75["exact_h2_arbitrary_replacement"] is None

    # Held-out sensor witness rule 178 const03 w=2,h=3.
    rec178 = ca["heldout_sensor_w2_h3_rule178_constant03"]
    an178 = analysis.open_loop_ca_analysis(
        178, 2, 3, aut3, ("none",) * 3, "parity", include_classes=True
    )
    sensor178 = tasks.sensor_task_summary(an178["_actual_trajs"], an178["_robust_trajs"], 2, 3)
    assert sensor178["actual"]["min_sensor_count"] == 1
    assert sensor178["actual"]["optimal_masks"] == [1, 2]
    assert sensor178["robust_alphabet"]["min_sensor_count"] == 2
    assert sensor178["robust_alphabet"]["optimal_masks"] == [3]
    assert rec178["sensor_task"]["actual"]["optimal_masks"] == [1, 2]
    assert all(rec178["sensor_mask_verification"]["actual_optimal_masks_feasible"].values())
    assert all(rec178["sensor_mask_verification"]["robust_optimal_masks_feasible"].values())
    act178 = tasks.actuator_task_summary(
        178, 2, 3, aut3.allowed_words(), list(product((0, 3), repeat=3))
    )
    assert act178["actual"]["min_actuator_count"] == 1
    assert act178["robust_alphabet"]["min_actuator_count"] == 2
    assert act178["actual"]["optimal_masks"] == [1, 2]
    assert act178["robust_alphabet"]["optimal_masks"] == [3]
    assert rec178["actuator_task"]["actuator_count_gain_actual_minus_robust"] == 1

    # Held-out actuator witness rule 58 const03 w=2,h=3.
    rec58 = ca["heldout_actuator_w2_h3_rule58_constant03"]
    act58 = tasks.actuator_task_summary(
        58, 2, 3, aut3.allowed_words(), list(product((0, 3), repeat=3))
    )
    assert act58["actual"]["min_actuator_count"] == 1
    assert act58["actual"]["optimal_masks"] == [1]
    assert act58["robust_alphabet"]["min_actuator_count"] == 2
    assert act58["robust_alphabet"]["optimal_masks"] == [3]
    assert act58["actuator_count_gain_actual_minus_robust"] == 1
    for item in rec58["actuator_mask_verification"]["actual_optimal_masks_bruteforce"]:
        assert item["ok"] is True
    for item in rec58["actuator_mask_verification"]["robust_optimal_masks_bruteforce"]:
        assert item["ok"] is True
    # Independent brute-force check of rule 58 optimal masks.
    assert tasks.verify_actuator_mask_bruteforce(
        58, 2, 3, aut3.allowed_words(), 1
    )["ok"] is True
    assert tasks.verify_actuator_mask_bruteforce(
        58, 2, 3, list(product((0, 3), repeat=3)), 3
    )["ok"] is True

    # Autonomous exterior CA / hidden exterior initial state: rule 5 m=2 periodic cycle.
    rec_ext = ca["autonomous_periodic_ext_m2_rule5_h2"]
    ext_proc = proc.autonomous_exterior_ca(
        "periodic_ext_m2_rule5", 5, 2, 2, mode="periodic_cycle"
    )
    assert ext_proc.path_count() == 4
    assert ext_proc.word_count() == 4
    assert ext_proc.accounting()["process_online_state_bits"] == 2
    assert ext_proc.accounting()["process_hidden_initial_bits"] == 2
    assert ext_proc.allowed_words() == ((0, 3), (1, 1), (2, 2), (3, 0))
    an_ext = analysis.open_loop_ca_analysis(
        5, 2, 2, ext_proc, ("none", "none"), "parity", include_classes=True
    )
    assert an_ext["per_time_alphabets"] == [[0, 1, 2, 3], [0, 1, 2, 3]]
    assert an_ext["actual_quotient"]["class_counts"] == [1, 1, 2]
    assert an_ext["actual_quotient"]["persistent_bits"] == 1
    assert an_ext["robust_td_quotient"]["class_counts"] == [4, 4, 2]
    assert an_ext["robust_td_quotient"]["persistent_bits"] == 2
    step_ext = lambda x, b: core.block_step(5, 2, x, b)
    trace_ext = lambda x, t: core.trace_label(x, 2, "none")
    final_ext = lambda x: core.final_label(x, 2, "parity")
    ver_ext = analysis.verify_open_loop_replacement(
        ext_proc, step_ext, trace_ext, final_ext, 2, list(range(4)),
        analysis.quotient_to_replacement(an_ext["_q_actual"], 2),
    )
    assert ver_ext["ok"] and ver_ext["rollout_count"] == 16
    arb_ext = _parse_replacement(rec_ext["exact_h2_arbitrary_replacement"]["actual"])
    ver_arb_ext = analysis.verify_open_loop_replacement(
        ext_proc, step_ext, trace_ext, final_ext, 2, list(range(4)), arb_ext
    )
    assert ver_arb_ext["ok"] and ver_arb_ext["rollout_count"] == 16
    assert rec_ext["memory_substitution"]["combined_persistent_bits_actual_quotient_plus_process"] == 3
    assert rec_ext["memory_substitution"]["combined_persistent_bits_robust_plus_zero_process"] == 2
    assert rec_ext["memory_substitution"]["combined_persistent_bits_robust_plus_same_process_state"] == 4


def test_feedback_ring_witnesses_and_rule6_reproduction():
    results = _load_results()
    fb = results["feedback_witnesses"]

    # Independent coupled product verification for rule 22.
    rec22 = fb["rule22_nontrivial_one_bit"]
    p22 = proc.feedback_ring_process(
        "r22", 22, 2, 2, 4, pos=0, initial_mode="all"
    )
    an22 = analysis.feedback_ring_analysis(
        p22, ("none", "none"), "parity", include_classes=True
    )
    assert an22["actual_quotient"]["class_counts"] == [2, 2, 2]
    assert an22["actual_quotient"]["persistent_bits"] == 1
    assert an22["robust_td_quotient"]["class_counts"] == [3, 2, 2]
    assert an22["robust_td_quotient"]["persistent_bits"] == 2
    assert an22["interface_faithful_actual_quotient"]["class_counts"] == [4, 4, 2]
    assert an22["interface_faithful_actual_quotient"]["persistent_bits"] == 2
    assert rec22["per_time_alphabets"] == [[0, 1, 2, 3], [0, 1, 2, 3]]
    repl22 = _parse_replacement(rec22["coupled_replacement"])
    ver22 = analysis.verify_coupled_feedback_ring(
        p22, repl22, ("none", "none"), "parity"
    )
    assert ver22["ok"] and ver22["initial_global_count"] == 16
    ind22 = _independent_feedback_rollout(
        22, 2, 2, 4, 0, "all", repl22, ("none", "none"), "parity"
    )
    assert ind22["ok"] and ind22["initial_global_count"] == 16
    assert rec22["coupled_replacement"]["persistent_bits"] == 1
    assert rec22["coupled_replacement"]["terminal_lower_bound_bits"] == 1
    assert rec22["coupled_replacement"]["exact_coupled_persistent_bits"] == 1
    assert rec22["coupled_replacement"]["interface_outputs"] == [
        {"0": 0, "1": 0}, {"0": 0, "1": 0}
    ]
    acct22 = rec22["coupled_replacement"]["accounting"]
    assert acct22["persistent_bits"] == 1
    assert acct22["transition_table_bits_exercised_total"] == 16
    assert acct22["interface_output_table_bits_generic"] == 8
    assert acct22["standalone_replacement_description_bits_full_alphabet_no_iface"] == 22
    assert acct22["standalone_replacement_description_bits_full_alphabet_with_generic_iface"] == 30
    assert acct22["standalone_description_bits_constant_interface_compressed"] == 22
    assert acct22["lifting_relation_pairs_noninitial"] == 10
    assert acct22["lifting_relation_bits_noninitial"] == 10
    assert acct22["conservative_description_with_lifting_bits"] == 40
    assert acct22["full_state_transition_table_bits_free_alphabet"] == 32
    assert rec22["trajectory_arbitrary_h2_open_loop_relaxation"]["actual_profile"] == [1, 2, 2]
    assert rec22["trajectory_arbitrary_h2_open_loop_relaxation"]["robust_profile"] == [3, 2, 2]
    # Interface-faithful replacement is coupled-valid too.
    iface_repl22 = analysis.interface_faithful_replacement(an22["_q_iface"], 2)
    ver_if22 = analysis.verify_coupled_feedback_ring(
        p22, iface_repl22, ("none", "none"), "parity"
    )
    assert ver_if22["ok"] and ver_if22["initial_global_count"] == 16

    # Rule 6 Round-4 reproduction and independent cross-checks.
    rec6_wrap = fb["rule6_round4_reproduction"]
    rec6 = rec6_wrap["witness"]
    p6 = proc.feedback_ring_process("r6", 6, 2, 2, 4, pos=0, initial_mode="all")
    an6 = analysis.feedback_ring_analysis(
        p6, ("none", "none"), "parity", include_classes=True
    )
    assert an6["actual_quotient"]["class_counts"] == [4, 3, 2]
    assert an6["robust_td_quotient"]["class_counts"] == [4, 4, 2]
    assert an6["interface_faithful_actual_quotient"]["class_counts"] == [4, 4, 2]
    assert rec6["per_time_alphabets"] == [[0, 1, 2, 3], [0, 1, 2, 3]]
    repl6 = _parse_replacement(rec6["coupled_replacement"])
    ver6 = analysis.verify_coupled_feedback_ring(
        p6, repl6, ("none", "none"), "parity"
    )
    assert ver6["ok"] and ver6["initial_global_count"] == 16
    ind6 = _independent_feedback_rollout(
        6, 2, 2, 4, 0, "all", repl6, ("none", "none"), "parity"
    )
    assert ind6["ok"] and ind6["initial_global_count"] == 16
    lane3_ver6 = lane3_rp.verify_coupled_ring_replacement(
        6, 2, 2, 4, 0, "all", repl6, ["none", "none"], "parity"
    )
    assert lane3_ver6["ok"] and lane3_ver6["initial_global_count"] == 16
    # Lane-3 witness replacement independently verified by our coupled verifier.
    lw = lane3_rp.rule6_witness()
    l3_repl = {
        "class_counts": tuple(lw["coupled_replacement"]["class_counts"]),
        "initial_map": {
            int(k): int(v) for k, v in lw["coupled_replacement"]["initial_map"].items()
        },
        "transition_table": [
            {
                (int(k.split(",")[0]), int(k.split(",")[1])): int(v)
                for k, v in tab.items()
            }
            for tab in lw["coupled_replacement"]["transition_table"]
        ],
        "trace_class_labels": [
            {int(k): int(v) for k, v in row.items()}
            for row in lw["coupled_replacement"]["trace_class_labels"]
        ],
        "final_class_labels": {
            int(k): int(v)
            for k, v in lw["coupled_replacement"]["final_class_labels"].items()
        },
        "interface_outputs": [
            {int(k): int(v) for k, v in row.items()}
            for row in lw["coupled_replacement"]["interface_outputs"]
        ],
    }
    ver_on_l3 = analysis.verify_coupled_feedback_ring(
        p6, l3_repl, ("none", "none"), "parity"
    )
    assert ver_on_l3["ok"] and ver_on_l3["initial_global_count"] == 16
    assert rec6_wrap["lane3_crosscheck"]["same_initial_map"] is True
    assert rec6_wrap["lane3_crosscheck"]["lane3_lifting_relation_pairs_noninitial"] == 11
    assert rec6_wrap["lane3_crosscheck"]["lane3_conservative_description_with_lifting_bits"] == 41
    assert rec6["coupled_replacement"]["persistent_bits"] == 1
    assert rec6["coupled_replacement"]["exact_coupled_persistent_bits"] == 1
    acct6 = rec6["coupled_replacement"]["accounting"]
    assert acct6["standalone_description_bits_constant_interface_compressed"] == 22
    assert acct6["standalone_replacement_description_bits_full_alphabet_with_generic_iface"] == 30
    assert acct6["lifting_relation_pairs_noninitial"] == 9
    assert acct6["conservative_description_with_lifting_bits"] == 39
    assert acct6["full_state_transition_table_bits_free_alphabet"] == 32
    mem6 = rec6["coupled_replacement"]["memory_with_exterior_state"]
    assert mem6["actual_coupled_replacement"]["region_plus_exterior_persistent_bits"] == 3
    assert mem6["robust_td_quotient"]["region_plus_exterior_persistent_bits"] == 4
    assert mem6["full_ring_state_bits"] == 4

    # Rule 8 nilpotent energy collapse: 0-bit coupled replacement.
    rec8 = fb["rule8_nilpotent_zero_bit"]
    p8 = proc.feedback_ring_process("r8", 8, 2, 2, 4, pos=0, initial_mode="all")
    an8 = analysis.feedback_ring_analysis(
        p8, ("none", "none"), "parity", include_classes=True
    )
    assert an8["actual_quotient"]["class_counts"] == [1, 1, 1]
    assert an8["actual_quotient"]["persistent_bits"] == 0
    assert an8["robust_td_quotient"]["class_counts"] == [2, 2, 2]
    assert an8["robust_td_quotient"]["persistent_bits"] == 1
    repl8 = _parse_replacement(rec8["coupled_replacement"])
    assert repl8["class_counts"] == (1, 1, 1)
    assert rec8["coupled_replacement"]["exact_coupled_persistent_bits"] == 0
    assert rec8["coupled_replacement"]["terminal_lower_bound_bits"] == 0
    assert analysis.verify_coupled_feedback_ring(
        p8, repl8, ("none", "none"), "parity"
    )["ok"]
    assert _independent_feedback_rollout(
        8, 2, 2, 4, 0, "all", repl8, ("none", "none"), "parity"
    )["ok"]

    # Rule 2: quotient reduction but no coupled replacement claimed in bounded search.
    rec2 = fb["rule2_quotient_reduction_without_coupled_certificate"]
    assert rec2["coupled_replacement"] is None
    assert rec2["actual_quotient"]["class_counts"] == [2, 2, 2]
    assert rec2["robust_td_quotient"]["class_counts"] == [3, 3, 2]
    assert rec2["interface_faithful_replacement_verification"]["ok"] is True
    assert "search_note" in rec2


def test_same_alphabet_process_comparison_rule136():
    results = _load_results()
    cmp = results["same_alphabet_process_comparison"]
    assert cmp["rule"] == 136 and cmp["w"] == 2 and cmp["h"] == 3
    rows = cmp["rows"]
    assert set(rows) == {
        "robust_alphabet_cartesian",
        "constant_streams",
        "parity_even_streams",
        "periodic_phase_streams",
    }
    expected_words = {
        "robust_alphabet_cartesian": 8,
        "constant_streams": 2,
        "parity_even_streams": 4,
        "periodic_phase_streams": 2,
    }
    expected_bits = {
        "robust_alphabet_cartesian": 2,
        "constant_streams": 1,
        "parity_even_streams": 1,
        "periodic_phase_streams": 0,
    }
    expected_act = {
        "robust_alphabet_cartesian": 1,
        "constant_streams": 1,
        "parity_even_streams": 1,
        "periodic_phase_streams": 0,
    }
    for label, row in rows.items():
        assert row["per_time_alphabets"] == [[0, 3], [0, 3], [0, 3]]
        assert len(row["actual_words"]) == expected_words[label]
        assert row["quotient"]["persistent_bits"] == expected_bits[label]
        assert row["actuator_task"]["actual"]["min_actuator_count"] == expected_act[label]
        assert row["quotient_replacement_verification"]["ok"] is True
        assert row["sensor_task"]["all_actual_optimal_masks_feasible"] is True
        assert row["sensor_task"]["all_robust_optimal_masks_feasible"] is True
        for item in row["actuator_task"]["actual_optimal_masks_bruteforce"]:
            assert item["ok"] is True
        for item in row["actuator_task"]["robust_optimal_masks_bruteforce"]:
            assert item["ok"] is True
    assert rows["constant_streams"]["quotient"]["class_counts"] == [2, 2, 2, 2]
    assert rows["parity_even_streams"]["quotient"]["class_counts"] == [2, 2, 2, 2]
    assert rows["periodic_phase_streams"]["quotient"]["class_counts"] == [1, 1, 1, 1]
    assert rows["robust_alphabet_cartesian"]["quotient"]["class_counts"] == [3, 3, 3, 2]
    assert rows["periodic_phase_streams"]["actuator_task"]["actual"]["optimal_masks"] == [0]
    assert rows["periodic_phase_streams"]["actuator_task"]["clairvoyant_plan_table_bits_actual"] == 0
    assert rows["robust_alphabet_cartesian"]["actuator_task"]["actual"]["optimal_masks"] == [2]
    # Recompute rule 136 quotients independently.
    aut_r = proc.periodic_phase_streams("p", (0, 3), 3)
    an = analysis.open_loop_ca_analysis(
        136, 2, 3, aut_r, ("none",) * 3, "parity", include_classes=True
    )
    assert an["actual_quotient"]["class_counts"] == [1, 1, 1, 1]
    assert an["actual_quotient"]["persistent_bits"] == 0


def test_scans_monotonicity_and_recomputed_subsets():
    results = _load_results()
    scans = results["scans"]
    for name, scan in scans.items():
        assert scan["monotonicity_violations"] == 0, name
        if "persistent_bit_increase_count" in scan:
            assert scan["persistent_bit_increase_count"] == 0, name
            assert scan["max_class_increase_count"] == 0, name
            assert scan["objective_increase_count"] == 0, name
        else:
            assert scan["loss_count"] == 0, name
            assert scan["monotonicity_violations"] == 0, name
    assert results["verification_summary"]["scan_monotonicity_violations"] == 0

    # Recompute one full small open-loop quotient scan.
    from experiments.round5_boundary_ca import run_all as ra

    recomputed = ra.scan_open_loop(
        "recompute_w1_h2_periodic", 1, 2, ra.ALL_RULES,
        lambda r: proc.periodic_phase_streams("periodic03", (0, 3), 2),
    )
    stored = scans["open_w1_h2_all256_periodic03"]
    for key in (
        "checks",
        "profile_diff_count",
        "persistent_bit_drop_count",
        "persistent_bit_increase_count",
        "max_class_increase_count",
        "objective_increase_count",
    ):
        assert recomputed[key] == stored[key], key
    assert stored["persistent_bit_drop_count"] == 128

    # Recompute one sensor and one actuator small scan.
    sensor_re = ra.scan_sensors(
        "recompute_sensor", 2, 2, ra.ALL_RULES,
        lambda r: proc.periodic_phase_streams("periodic03", (0, 3), 2),
    )
    stored_s = scans["sensor_w2_h2_all256_periodic03"]
    assert sensor_re["strict_gain_count"] == stored_s["strict_gain_count"] == 27
    assert sensor_re["argmin_changed_count"] == stored_s["argmin_changed_count"] == 27
    actuator_re = ra.scan_actuators(
        "recompute_actuator", 2, 2, ra.ALL_RULES,
        lambda r: proc.periodic_phase_streams("periodic03", (0, 3), 2),
    )
    stored_a = scans["actuator_w2_h2_all256_periodic03"]
    assert actuator_re["strict_gain_count"] == stored_a["strict_gain_count"] == 8
    assert actuator_re["argmin_changed_count"] == stored_a["argmin_changed_count"] == 20

    # Held-out scan counts and rule coverage.
    for name in [
        "open_heldout_w2_h3_constant03",
        "sensor_heldout_w2_h3_constant03",
        "actuator_heldout_w2_h3_constant03",
    ]:
        assert scans[name]["rule_count"] == len(HELDOUT_RULES)
    assert scans["open_heldout_w2_h3_constant03"]["persistent_bit_drop_count"] == 7
    # Held-out feedback scan keeps interface-faithful bit drops at zero.
    assert scans["feedback_ring_w2_h2_N4_all256"]["interface_faithful_persistent_bit_drop_count"] == 0
    assert scans["feedback_ring_w2_h3_N4_heldout"]["interface_faithful_persistent_bit_drop_count"] == 0
    assert scans["feedback_ring_w2_h2_N4_all256"]["persistent_bit_drop_count"] == 66
    assert scans["feedback_ring_w2_h3_N4_heldout"]["persistent_bit_drop_count"] == 8


def test_all_claimed_witnesses_have_product_verification_and_accounting_consistency():
    results = _load_results()
    ca = results["ca_witnesses"]
    for name, rec in ca.items():
        assert rec["quotient_replacement_verification"]["ok"] is True, name
        assert rec["quotient_replacement_verification"]["rollout_count"] >= 4, name
        if rec["exact_h2_arbitrary_replacement"] is not None:
            assert rec["exact_h2_arbitrary_replacement"]["actual"]["verification"]["ok"] is True, name
            assert rec["exact_h2_arbitrary_replacement"]["robust_td"]["verification"]["ok"] is True, name
    for name, rec in results["finite_state_witnesses"].items():
        if name == "exhaustive_searches":
            continue
        assert rec["quotient_replacement_verification"]["ok"] is True, name
        if "actual_arbitrary_replacement" in rec:
            assert rec["actual_arbitrary_replacement"]["verification"]["ok"] is True, name
            assert rec["robust_arbitrary_replacement"]["verification"]["ok"] is True, name
    for name, rec in results["feedback_witnesses"].items():
        w = rec["witness"] if "witness" in rec else rec
        assert w["interface_faithful_replacement_verification"]["ok"] is True, name
        if w.get("coupled_replacement") is not None:
            assert w["coupled_replacement"]["verification"]["ok"] is True, name
            assert w["coupled_replacement"]["verification"]["initial_global_count"] == 16, name
            assert w["coupled_replacement"]["verification"]["rollout_count"] == 16, name
        else:
            assert name == "rule2_quotient_reduction_without_coupled_certificate"

    # Accounting identities on a concrete witness (rule 22).
    rec22 = results["feedback_witnesses"]["rule22_nontrivial_one_bit"]["coupled_replacement"]
    acct = rec22["accounting"]
    assert acct["persistent_bits"] == accounting.ceil_log2(max(rec22["class_counts"]))
    assert acct["transition_table_bits_full_alphabet_total"] == 2 * 4 * 1 * 2
    assert (
        acct["standalone_replacement_description_bits_full_alphabet_no_iface"]
        == acct["initial_encoder_bits"]
        + acct["transition_table_bits_full_alphabet_total"]
        + acct["trace_output_storage_bits"]
        + acct["final_output_storage_bits"]
    )
    assert (
        acct["standalone_replacement_description_bits_full_alphabet_with_generic_iface"]
        == acct["standalone_replacement_description_bits_full_alphabet_no_iface"]
        + acct["interface_output_table_bits_generic"]
    )
    assert (
        acct["conservative_description_with_lifting_bits"]
        == acct["standalone_replacement_description_bits_full_alphabet_with_generic_iface"]
        + acct["lifting_relation_bits_noninitial"]
    )
    assert acct["runtime_lookup_ops_per_step"] == 1
    assert acct["replacement_runtime_cell_evals_per_step"] == 0
    assert acct["full_state_runtime_cell_evals_per_step"] == 2

    # Process accounting units for the three process kinds.
    proc_const = proc.constant_streams("c", (0, 3), 2).accounting()
    assert proc_const["process_online_state_bits"] == 1
    assert proc_const["process_hidden_initial_bits"] == 1
    assert proc_const["process_transition_edges"] == 4
    proc_par = proc.parity_streams("p", (0, 3), 3, 0).accounting()
    assert proc_par["process_online_state_bits"] == 1
    assert proc_par["process_hidden_initial_bits"] == 0
    proc_ext = proc.autonomous_exterior_ca("e", 5, 2, 2, mode="periodic_cycle").accounting()
    assert proc_ext["process_online_state_bits"] == 2
    assert proc_ext["process_hidden_initial_bits"] == 2
    assert proc_ext["process_unique_word_count"] == 4
    p22 = proc.feedback_ring_process("r22", 22, 2, 2, 4)
    proc_fb = proc.feedback_ring_accounting(p22)
    assert proc_fb["process_online_state_bits"] == 2
    assert proc_fb["process_hidden_initial_bits"] == 2
    assert proc_fb["full_system_state_bits_block_plus_exterior"] == 4

    # Deliverable ledger files exist and claim IDs are present.
    notes = (LANE_DIR / "notes.md").read_text()
    claims = (LANE_DIR / "claims.tsv").read_text()
    assert "Rule 22" in notes or "rule 22" in notes
    assert "R5L4-001" in claims
