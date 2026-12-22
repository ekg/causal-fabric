"""Tests for lane 10 Round 4 operational benchmark (h>=2 tasks).

Tests cover the independent response-function/minimal-task-machine baseline,
extended cost accounting (persistent/transition/encoder/interface tables),
held-out streaming and retained-state examples, exact sensor and actuator
placement, observability/controllability rank baselines, static/MPO
cross-check, and the committed results manifest.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from experiments.context4_use import core
from experiments.contextual_use import core as base
from experiments.context4_use import run_benchmark

ROOT = Path(__file__).resolve().parents[1]
RESULTS_PATH = ROOT / "experiments/context4_use/results.json"
MANIFEST_PATH = ROOT / "experiments/context4_use/manifest.json"
CLAIMS_PATH = ROOT / "experiments/context4_use/claims.tsv"
NOTES_PATH = ROOT / "experiments/context4_use/notes.md"


@pytest.fixture(scope="module")
def results():
    return json.loads(RESULTS_PATH.read_text())


def _env_for(rule: int, w: int, h: int, N: int, kind: str) -> dict:
    if kind == "free":
        return base.free_environment(h)
    if kind == "fixed0":
        return base.fixed_boundary_environment(0, h)
    if kind == "ring":
        return base.ring_environment([rule] * N, list(range(w)), h, init_q_states=None)
    if kind == "ring_ext0":
        return base.ring_environment(
            [rule] * w + [0] * (N - w), list(range(w)), h, init_q_states=None
        )
    raise ValueError(kind)


def _analysis(rule: int, w: int, h: int, alphabet, init_states, final: bool):
    q = base.build_quotient(rule, w, h, alphabet, init_states, final)
    r = core.response_function_analysis(rule, w, h, alphabet, init_states, final)
    cmp = core.compare_response_to_quotient(r, q)
    return q, r, cmp


def test_response_function_baseline_equals_contextual_quotient():
    cases = [
        (20, 4, 3, 6, "fixed0", [0], True),
        (77, 3, 3, 4, "ring", [0], True),
        (2, 3, 3, 5, "ring_ext0", [0], True),
        (30, 2, 3, 4, "free", [0, 1, 2, 3], True),
        (1, 2, 2, 3, "ring", [0], False),
    ]
    for rule, w, h, N, kind, init_states, final in cases:
        env = _env_for(rule, w, h, N, kind)
        q, r, cmp = _analysis(rule, w, h, env["B"], init_states, final)
        assert cmp["matches"], (rule, kind, cmp)
        assert r["class_counts"] == q["class_counts"]
        assert r["partitions"] == core.canonical_quotient_partitions(q)
        assert r["persistent_bits"] == q["persistent_bits"]
        assert r["transition_bits"] == base.cost_quotient(q)["transition_bits"]
        assert r["transition_well_defined"]
        # Minimal task machine accounting equals contextual quotient accounting.
        q_cost = core.extended_quotient_cost(q, env, charge_interface=True)
        r_cost = core.response_machine_cost(r, env, charge_interface=True)
        for key in (
            "persistent_bits", "persistent_memory_bits", "transition_bits",
            "terminal_output_table_bits", "transition_output_bits",
            "initialization_encoder_bits", "encoder_table_bits",
            "interface_table_bits", "runtime_stored_bits",
            "full_description_bits", "preprocessing_cell_evals",
        ):
            assert r_cost[key] == q_cost[key], (rule, key)
        # GF(2) response span rank is an upper bound, exact for affine rules.
        assert r["gf2_response_observability_bits"] >= r["persistent_bits"]
        lin = core.affine_observability_baseline(
            rule, w, h, env["B"], init_states, final
        )
        if lin is not None:
            assert r["layer_gf2_response_ranks"] == lin["layer_ranks"]
            assert r["gf2_response_observability_bits"] == lin["persistent_bits"]
            assert q["persistent_bits"] == lin["persistent_bits"]
        elif rule == 30 and kind == "free":
            # Exact strict gap: response GF(2) span rank is only an upper bound.
            assert r["gf2_response_observability_bits"] == 3
            assert r["persistent_bits"] == 2
            assert not r["gf2_rank_matches_log_class_counts"]

    # Raw (non-causal) response table size for held-out rule 20 fixed0 final1.
    env = base.fixed_boundary_environment(0, 3)
    q, r, _ = _analysis(20, 4, 3, env["B"], [0], True)
    raw = core.response_table_cost(r, env, charge_interface=True)
    assert r["raw_response_table_entries"] == 1
    assert r["raw_response_table_bits"] == 10  # 2*3 output bits + 4 final bits
    assert raw["persistent_memory_bits"] == 4
    assert raw["transition_output_bits"] == 10
    assert raw["interface_table_bits"] == 2
    assert raw["full_description_bits"] == 16


def test_cost_components_and_full_state_accounting():
    # Fixed0 held-out rule 20 at (4,3,6): 0 persistent bits, 10 transition+out.
    env = base.fixed_boundary_environment(0, 3)
    q, r, _ = _analysis(20, 4, 3, env["B"], [0], True)
    cost = core.extended_quotient_cost(q, env, charge_interface=True)
    assert q["class_counts"] == [1, 1, 1, 1]
    assert cost["persistent_bits"] == 0
    assert cost["transition_bits"] == 6
    assert cost["terminal_output_table_bits"] == 4
    assert cost["transition_output_bits"] == 10
    assert cost["initialization_encoder_bits"] == 0
    assert cost["all_layer_encoder_bits"] == 0
    assert cost["interface_table_bits"] == 2
    assert cost["full_description_bits"] == 12
    assert cost["runtime_stored_bits"] == 12
    assert cost["full_description_bits"] == (
        cost["persistent_memory_bits"]
        + cost["transition_output_bits"]
        + cost["all_layer_encoder_bits"]
        + cost["interface_table_bits"]
    )

    # Ring rule 77 (3,3,4) final1: separate encoder/interface/terminal fields.
    env = _env_for(77, 3, 3, 4, "ring")
    free_env = base.free_environment(3)
    q, r, _ = _analysis(77, 3, 3, env["B"], [0], True)
    qf, rf, _ = _analysis(77, 3, 3, free_env["B"], [0], True)
    c = core.extended_quotient_cost(q, env, charge_interface=True)
    cf = core.add_environment_state_to_mode(
        core.extended_quotient_cost(qf, free_env, charge_interface=False),
        env["env_state_bits"],
    )
    assert q["class_counts"] == [1, 2, 3, 3]
    assert c["persistent_memory_bits"] == 3
    assert c["transition_output_bits"] == 43
    assert c["terminal_output_table_bits"] == 9  # 3 terminal classes * w=3
    assert c["encoder_table_bits"] == 14
    assert c["interface_table_bits"] == 24
    assert c["runtime_stored_bits"] == 70
    assert c["full_description_bits"] == 84
    assert cf["persistent_memory_bits"] == 4
    assert cf["full_description_bits"] == 239

    # Full-state modes and all-mode retained-state accounting.
    full_modes = core.full_state_mode_costs(
        3, 3, env["B"], q["states"], env
    )
    assert full_modes["full_on_the_fly"]["full_description_bits"] == 4  # m=1 + w=3
    assert full_modes["full_on_the_fly"]["runtime_block_cell_evals_per_step"] == 3
    modes = core.retained_state_mode_costs(q, env, qf, free_env, r, rf)
    assert modes["minimal_task_machine"]["full_description_bits"] == 84
    assert modes["response_function_table"]["full_description_bits"] == 100
    assert modes["uncontextual_quotient"]["persistent_memory_bits"] == 4
    assert modes["uncontextual_quotient"]["full_description_bits"] == 239
    assert modes["full_on_the_fly"]["full_description_bits"] == 4
    assert modes["minimal_task_machine"]["persistent_bits"] == modes["contextual_quotient"]["persistent_bits"]
    assert modes["minimal_task_machine"]["transition_output_bits"] == modes["contextual_quotient"]["transition_output_bits"]
    # For rule 6 raw response table is cheaper than C in this panel (non-causal).
    q6, r6, _ = _analysis(6, 3, 3, env["B"], [0], True)
    qf6, rf6, _ = _analysis(6, 3, 3, free_env["B"], [0], True)
    m6 = core.retained_state_mode_costs(q6, env, qf6, free_env, r6, rf6)
    assert m6["contextual_quotient"]["full_description_bits"] == 122
    assert m6["response_function_table"]["full_description_bits"] == 100


def test_streaming_h3_examples_and_total_accounting():
    # Held-out rule 20 at (4,3,6) fixed0 final1.
    env = _env_for(20, 4, 3, 6, "fixed0")
    free_env = base.free_environment(3)
    q, r, cmp = _analysis(20, 4, 3, env["B"], [0], True)
    qf, rf, cmpf = _analysis(20, 4, 3, free_env["B"], [0], True)
    assert cmp["matches"] and cmpf["matches"]
    c = core.extended_quotient_cost(q, env, charge_interface=True)
    cf = core.extended_quotient_cost(qf, free_env, charge_interface=False)
    assert q["class_counts"] == [1, 1, 1, 1]
    assert qf["class_counts"] == [1, 2, 4, 6]
    assert c["persistent_bits"] == 0 and cf["persistent_bits"] == 3
    assert c["transition_output_bits"] == 10
    assert cf["transition_output_bits"] == 106
    assert c["full_description_bits"] == 12
    assert cf["full_description_bits"] == 137
    full_modes = core.full_state_mode_costs(4, 3, env["B"], q["states"], env)
    assert full_modes["full_on_the_fly"]["full_description_bits"] == 4
    assert full_modes["full_on_the_fly"]["full_description_bits"] < c["full_description_bits"]

    # Rule 1 at (4,2,5) ring final1: persistent saving erased by interface.
    env = _env_for(1, 4, 2, 5, "ring")
    free_env = base.free_environment(2)
    q, r, cmp = _analysis(1, 4, 2, env["B"], [0], True)
    qf, rf, cmpf = _analysis(1, 4, 2, free_env["B"], [0], True)
    assert cmp["matches"] and cmpf["matches"]
    c = core.extended_quotient_cost(q, env, charge_interface=True)
    cf = core.add_environment_state_to_mode(
        core.extended_quotient_cost(qf, free_env, charge_interface=False),
        env["env_state_bits"],
    )
    assert c["persistent_bits"] == 1 and cf["persistent_bits"] == 2
    assert c["transition_output_bits"] == 12 and cf["transition_output_bits"] == 22
    assert c["encoder_table_bits"] == 2 and cf["encoder_table_bits"] == 8
    assert c["interface_table_bits"] == 20
    assert c["full_description_bits"] == 36
    assert cf["full_description_bits"] == 33
    assert c["full_description_bits"] > cf["full_description_bits"]
    full_modes = core.full_state_mode_costs(4, 2, env["B"], q["states"], env)
    assert full_modes["full_on_the_fly"]["full_description_bits"] == 5


def test_observability_and_linear_sensor_actuator_baselines():
    affine_rules = [0, 15, 51, 60, 90, 102, 150, 170, 204, 240, 255]
    for rule in affine_rules:
        for kind, init_states in (("ring", [0]), ("free", list(range(4)))):
            env = _env_for(rule, 2, 3, 4, kind)
            q, r, cmp = _analysis(rule, 2, 3, env["B"], init_states, True)
            lin = core.affine_observability_baseline(
                rule, 2, 3, env["B"], init_states, True
            )
            assert cmp["matches"]
            assert lin is not None
            assert lin["expected_class_counts"] == q["class_counts"]
            assert r["layer_gf2_response_ranks"] == lin["layer_ranks"]
            assert r["gf2_response_observability_bits"] == lin["persistent_bits"]
            assert q["persistent_bits"] == lin["persistent_bits"]

    # Exact affine linear observability of sensors matches exact minimum masks.
    w, h, N = 3, 3, 5
    ring = base.ring_trajectories([15] * N, list(range(w)), h)
    free = base.free_trajectories(15, w, h)
    ctx_search = base.sensor_search(ring, w, h)
    free_search = base.sensor_search(free, w, h)
    assert ctx_search["exact_min_sensor_count"] == 1
    assert ctx_search["optimal_masks"] == [4]
    assert free_search["exact_min_sensor_count"] == 1
    assert free_search["optimal_masks"] == [4]
    lin_ctx = core.linear_sensor_min_count(15, w, h, N, "contextual")
    lin_free = core.linear_sensor_min_count(15, w, h, N, "free")
    assert lin_ctx["min_sensors"] == 1 and lin_ctx["optimal_masks"] == [4]
    assert lin_free["min_sensors"] == 1 and lin_free["optimal_masks"] == [4]
    assert core.sensor_linear_contextual_feasible(15, w, h, N, 4) is True

    # Exact affine linear controllability criterion matches the actuator DP.
    env = _env_for(90, 3, 2, 4, "ring")
    search = core.actuator_search(90, 3, 2, env["B"], [0], target=0)
    lin = core.linear_actuator_criterion_min(90, 3, 2, env["B"], [0], target=0)
    assert env["B"] == [[0, 3], [0, 3]]
    assert search["exact_min_actuator_count"] == 1
    assert search["optimal_masks"] == [2]
    assert lin["exact_for_affine_alphabet_subspaces"] is True
    assert lin["min_actuators"] == 1
    assert lin["optimal_masks"] == [2]


def test_sensor_placement_h3_exact_gain_greedy_and_accounting():
    w, h, N = 3, 3, 5
    # Rule 41: 2 contextual sensors (masks 3,6) vs 3 free (mask 7).
    ring41 = base.ring_trajectories([41] * N, list(range(w)), h)
    free41 = base.free_trajectories(41, w, h)
    cs = base.sensor_search(ring41, w, h)
    fs = base.sensor_search(free41, w, h)
    assert cs["exact_min_sensor_count"] == 2
    assert cs["optimal_masks"] == [3, 6]
    assert fs["exact_min_sensor_count"] == 3
    assert fs["optimal_masks"] == [7]
    assert cs["greedy_overlap_pairs"]["cost"] == 2
    assert fs["greedy_overlap_pairs"]["cost"] == 3
    assert core.verify_sensor_mask(ring41, 3, w, h)["ok"]
    assert core.verify_sensor_mask(free41, 7, w, h)["ok"]
    acct = core.sensor_accounting(cs, w, h, 3)
    assert acct["sensor_count"] == 2
    assert acct["distinct_signatures"] == 32
    assert acct["mask_configuration_bits"] == 3
    assert acct["decoder_table_bits"] == 96
    assert acct["observation_stream_bits_per_window"] == 8
    assert acct["total_interface_bits"] == 99
    assert acct["total_stored_plus_stream_bits"] == 107
    free_acct = core.sensor_accounting(fs, w, h, 7)
    assert free_acct["sensor_count"] == 3
    assert free_acct["decoder_table_bits"] == 720
    full_acct = core.sensor_accounting(cs, w, h, 7)
    assert full_acct["sensor_count"] == 3
    assert full_acct["observation_stream_bits_per_window"] == 12
    assert full_acct["identifies"]
    assert cs["exact_min_sensor_count"] < w  # full observation baseline

    # Rule 54: exact 2 (mask 5) but both greedy variants return 3.
    ring54 = base.ring_trajectories([54] * N, list(range(w)), h)
    s54 = base.sensor_search(ring54, w, h)
    assert s54["exact_min_sensor_count"] == 2
    assert s54["optimal_masks"] == [5]
    assert s54["greedy_overlap_pairs"]["cost"] == 3
    assert s54["greedy_signatures"]["cost"] == 3
    assert core.verify_sensor_mask(ring54, 5, w, h)["ok"]
    acct54 = core.sensor_accounting(s54, w, h, 5)
    assert acct54["decoder_table_bits"] == 90
    assert acct54["total_interface_bits"] == 93
    assert acct54["observation_stream_bits_per_window"] == 8


def test_actuator_placement_exact_dp_bruteforce_and_greedy():
    # Rule 18 at (3,2,4) ring: 1 contextual actuator vs 2 free.
    w, h, N = 3, 2, 4
    env = _env_for(18, w, h, N, "ring")
    free_env = base.free_environment(h)
    cs = core.actuator_search(18, w, h, env["B"], [0], target=0)
    fs = core.actuator_search(18, w, h, free_env["B"], [0], target=0)
    assert env["B"] == [[0, 3], [0, 3]]
    assert cs["exact_min_actuator_count"] == 1
    assert cs["optimal_masks"] == [2]
    assert fs["exact_min_actuator_count"] == 2
    assert fs["optimal_masks"] == [3, 5, 6]
    assert cs["greedy_coverage"]["cost"] == 1
    assert fs["greedy_coverage"]["cost"] == 2
    assert cs["zero_mask_evaluation"]["feasible"] is False
    # Every mask feasibility agrees with independent brute-force control words.
    for mask in range(1 << w):
        ev = cs["mask_evaluations"][mask]
        bf = core.verify_actuator_mask_bruteforce(
            18, w, h, env["B"], [0], mask, target=0
        )
        assert ev["feasible"] == bf["ok"], mask
    plan_ctx = core.actuator_plan_accounting(
        cs, w, h, 2, env["B"], [0], env, True
    )
    plan_free = core.actuator_plan_accounting(
        fs, w, h, 3, free_env["B"], [0], free_env, False
    )
    plan_full = core.actuator_plan_accounting(
        cs, w, h, 7, env["B"], [0], env, True
    )
    assert plan_ctx["actuator_count"] == 1
    assert plan_ctx["plan_table_bits"] == 8  # 1 init * 4 words * 2 steps * 1
    assert plan_ctx["interface_table_bits"] == 20
    assert plan_ctx["total_description_bits"] == 31
    assert plan_free["total_description_bits"] == 67
    assert plan_full["total_description_bits"] == 47

    # Rule 2 at (2,3,4) ring_ext0: 0 contextual actuators vs 1 free.
    env2 = _env_for(2, 2, 3, 4, "ring_ext0")
    s2 = core.actuator_search(2, 2, 3, env2["B"], [0], target=0)
    f2 = core.actuator_search(2, 2, 3, base.free_environment(3)["B"], [0], target=0)
    assert env2["B"] == [[0, 1, 2, 3], [0], [0]]
    assert s2["exact_min_actuator_count"] == 0
    assert s2["optimal_masks"] == [0]
    assert s2["zero_mask_evaluation"]["feasible"] is True
    assert f2["exact_min_actuator_count"] == 1
    assert core.verify_actuator_mask_bruteforce(
        2, 2, 3, env2["B"], [0], 0, target=0
    )["ok"]

    # Rule 50 at (3,2,4) ring: exact 2 (mask 5) but greedy returns 3.
    env50 = _env_for(50, 3, 2, 4, "ring")
    s50 = core.actuator_search(50, 3, 2, env50["B"], [0], target=0)
    assert s50["exact_min_actuator_count"] == 2
    assert s50["optimal_masks"] == [5]
    assert s50["greedy_coverage"]["cost"] == 3
    assert s50["greedy_coverage"]["suboptimal"] is True
    assert s50["greedy_failing_words"]["cost"] == 3
    assert core.verify_actuator_mask_bruteforce(
        50, 3, 2, env50["B"], [0], 5, target=0
    )["ok"]


def test_retained_state_h3_mode_examples():
    # Fixed0 held-out rule 20 at (3,3,5): contextual persistent memory 0,
    # full-on-the-fly 3, raw response table 14, full description 11 vs 131.
    env = _env_for(20, 3, 3, 5, "fixed0")
    free_env = base.free_environment(3)
    q, r, _ = _analysis(20, 3, 3, env["B"], [0], True)
    qf, rf, _ = _analysis(20, 3, 3, free_env["B"], [0], True)
    modes = core.retained_state_mode_costs(q, env, qf, free_env, r, rf)
    assert modes["contextual_quotient"]["persistent_memory_bits"] == 0
    assert modes["uncontextual_quotient"]["persistent_memory_bits"] == 3
    assert modes["full_on_the_fly"]["persistent_memory_bits"] == 3
    assert modes["contextual_quotient"]["full_description_bits"] == 11
    assert modes["uncontextual_quotient"]["full_description_bits"] == 131
    assert modes["minimal_task_machine"]["full_description_bits"] == 11
    assert modes["response_function_table"]["full_description_bits"] == 14
    assert modes["full_on_the_fly"]["full_description_bits"] == 3
    assert modes["contextual_quotient"]["full_description_bits"] > modes["full_on_the_fly"]["full_description_bits"]


def test_placement_and_partition_accounting_examples():
    # Constant-mixed seed ring example: context finds a persistent minimum at
    # pos 1 (3 bits vs free min 4), but interface table erases total gain.
    ring = [125, 255, 107, 255, 188]
    N, w, h = 5, 2, 3
    free_env = base.free_environment(h)
    candidates = []
    for pos in range(N):
        block_positions = [(pos + i) % N for i in range(w)]
        block_rules = [ring[p] for p in block_positions]
        env = base.ring_environment(ring, block_positions, h, init_q_states=None)
        q, r, cmp = _analysis(block_rules, w, h, env["B"], [0], True)
        qf, rf, cmpf = _analysis(block_rules, w, h, free_env["B"], [0], True)
        assert cmp["matches"] and cmpf["matches"]
        assert base.verify_coupled_ring(q, env)["ok"]
        modes = core.retained_state_mode_costs(q, env, qf, free_env, r, rf)
        candidates.append(modes)
    ctx_persist = [m["contextual_quotient"]["persistent_memory_bits"] for m in candidates]
    free_persist = [m["uncontextual_quotient"]["persistent_memory_bits"] for m in candidates]
    ctx_full = [m["contextual_quotient"]["full_description_bits"] for m in candidates]
    free_full = [m["uncontextual_quotient"]["full_description_bits"] for m in candidates]
    assert ctx_persist == [4, 3, 4, 4, 5]
    assert free_persist == [4, 4, 4, 4, 5]
    assert ctx_full == [156, 135, 160, 144, 193]
    assert free_full == [32, 32, 44, 20, 127]
    assert ctx_persist[1] < min(free_persist)
    assert min(ctx_full) > min(free_full)
    assert candidates[0]["full_on_the_fly"]["full_description_bits"] == N

    # Homogeneous partition (4,1) for held-out rule 20 at N=5,h=3 final False:
    # block region 50 vs 56, but interface 196 makes total 246 >> full ring 5.
    env4 = base.ring_environment([20] * N, list(range(4)), h, init_q_states=None)
    env1 = base.ring_environment([20] * N, list(range(1)), h, init_q_states=None)
    totals = {"ctx_reg": 0, "free_reg": 0, "interface": 0}
    for width, env in ((4, env4), (1, env1)):
        q, r, _ = _analysis(20, width, h, env["B"], [0], False)
        qf, rf, _ = _analysis(20, width, h, free_env["B"], [0], False)
        modes = core.retained_state_mode_costs(q, env, qf, free_env, r, rf)
        cm = modes["contextual_quotient"]
        fm = modes["uncontextual_quotient"]
        totals["ctx_reg"] += (
            cm["persistent_bits"] + cm["transition_output_bits"] + cm["encoder_table_bits"]
        )
        totals["free_reg"] += (
            fm["persistent_bits"] + fm["transition_output_bits"] + fm["encoder_table_bits"]
        )
        totals["interface"] += cm["interface_table_bits"]
    assert totals == {"ctx_reg": 50, "free_reg": 56, "interface": 196}
    assert totals["ctx_reg"] + totals["interface"] == 246 > N


def test_static_cut_g_mpo_baseline_and_lane6_crosscheck():
    s90 = base.static_invariant_signature(90)
    s102 = base.static_invariant_signature(102)
    s170 = base.static_invariant_signature(170)
    for s in (s90, s102, s170):
        assert s["cut_flattening_ranks"] == [4, 4, 4]
        assert s["cut_log2_ranks"] == [2, 2, 2]
        assert s["cut_flat_flags"] == [True, True, True]
    assert s90["g"] == 2 and s102["g"] == 0 and s170["g"] == 0

    mpo = base.mpo_bond_profile(30, 2, 3)
    assert mpo["cut_ranks_with_final"] == [4, 4, 4, 4]

    from experiments.transducer.benchmark import time_cut_ports
    from experiments.transducer.linalg import rational_rank
    from experiments.transducer.rectangle import build_block, entry_port_bits, indicator_matrix

    block = build_block(30, 2, 3)
    entries = [entry_port_bits(inp, out, 2, 3) for inp, out in block.relation.items()]
    lane6_ranks = []
    for cut in range(4):
        past, future = time_cut_ports(2, 3, cut)
        lane6_ranks.append(rational_rank(indicator_matrix(entries, past, future)))
    assert lane6_ranks == mpo["cut_ranks_with_final"]


def test_committed_results_manifest_aggregates_and_claims(results):
    manifest = json.loads(MANIFEST_PATH.read_text())
    data = RESULTS_PATH.read_bytes()
    assert hashlib.sha256(data).hexdigest() == manifest["files"]["results.json"]["sha256"]
    assert len(data) == manifest["files"]["results.json"]["bytes"]
    assert manifest["seed"] == 20250410
    assert manifest["source_files"]["core.py"] == hashlib.sha256(
        (ROOT / "experiments/context4_use/core.py").read_bytes()
    ).hexdigest()
    assert manifest["source_files"]["run_benchmark.py"] == hashlib.sha256(
        (ROOT / "experiments/context4_use/run_benchmark.py").read_bytes()
    ).hexdigest()
    assert results["meta"]["round"] == 4
    assert results["meta"]["seed"] == 20250410
    assert results["meta"]["no_asymptotic_claims"] is True
    assert len(results["meta"]["held_out_rule_sample"]) == 16
    assert results["meta"]["held_out_rule_sample"] == run_benchmark.HELD_OUT_RULE_SAMPLE

    vg = results["verification_global"]
    assert vg["errors"] == 0
    assert vg["structure_checks"] == vg["quotients_built"]
    assert vg["minimality_pairs_checked"] == vg["minimality_pairs_distinguished"]
    assert vg["response_mismatches"] == 0
    assert vg["response_baselines_built"] == vg["quotients_built"]
    assert vg["coupled_checks"] > 0 and vg["robust_checks"] > 0

    summary = results["baseline_comparison_summary"]
    stream = summary["streaming_memory_all_sweeps"]
    assert stream["records"] == 8288
    assert stream["response_baseline_all_match"] == 8288
    assert stream["response_baseline_mismatches"] == 0
    assert stream["minimal_task_machine_cost_equals_ctx"] == 8288
    assert stream["ctx_persistent_bits_vs_free"]["gt"] == 0
    assert stream["ctx_persistent_bits_vs_free"]["lt"] == 2335
    assert stream["ctx_full_description_vs_full_on_the_fly_total"] == {
        "lt": 0, "eq": 0, "gt": 8288
    }
    assert stream["raw_response_table_total_vs_ctx_full_description"] == {
        "lt": 792, "eq": 2, "gt": 7494
    }
    retained = summary["retained_state_panels"]
    assert retained["panel_records"] == 1536
    assert retained["minimal_task_machine_ties_ctx"] == 1536
    assert retained["full_description_bits_winners_all_panels"] == {
        "full_on_the_fly": 1118,
        "full_on_the_fly+full_with_env_table": 418,
    }
    sensor = summary["sensor_all_sweeps"]
    assert sensor["records"] == 1040
    assert sensor["ctx_min_sensors_vs_free_min"] == {"lt": 21, "eq": 1019, "gt": 0}
    assert sensor["affine_linear_obs_checked"] == 65
    assert sensor["affine_ctx_linear_matches_exact_min"] == 65
    assert sensor["affine_free_linear_matches_exact_min"] == 65
    assert sensor["ctx_best_total_interface_bits_vs_free"] == {"lt": 971, "eq": 69, "gt": 0}
    actuator = summary["actuator_all_sweeps"]
    assert actuator["records"] == 1552
    assert actuator["ctx_min_actuators_vs_free_min"] == {"lt": 179, "eq": 1373, "gt": 0}
    assert actuator["affine_linear_controllability_checked"] == 97
    assert actuator["affine_ctx_linear_matches_exact"] == 97
    assert actuator["affine_free_linear_matches_exact"] == 97
    assert actuator["ctx_plan_total_vs_free_plan_total"] == {"lt": 919, "eq": 0, "gt": 633}

    t1 = results["task1_streaming_memory"]
    assert len(t1["sweeps"]) == 38
    for sweep in t1["sweeps"]:
        agg = sweep["summary"]
        assert agg["persistent_bits_ctx_vs_free"]["gt"] == 0
        assert agg["transition_output_bits_ctx_vs_free"]["gt"] == 0
        assert agg["encoder_table_bits_ctx_vs_free"]["gt"] == 0
        assert agg["response_baseline"]["mismatches"] == 0
        assert agg["response_baseline"]["machine_cost_equals_ctx"] == agg["n_rules"]
        assert agg["observability_rank"]["gf2_response_rank_lt_ctx_bits"] == 0
        if sweep["rule_sample"] == "all256":
            assert agg["observability_rank"]["affine_n"] == 16
        else:
            assert agg["observability_rank"]["affine_n"] >= 1
        assert agg["static_mpo_baseline_groups"]["distinct_signatures"] > 0
    fam = t1["environment_family_examples_w3_h3_N5_zero_final1"]
    assert len(fam) == 16
    for item in fam:
        for env_data in item["environments"].values():
            assert env_data["response_baseline_matches"] is True

    t2 = results["task2_sensor_actuator_placement"]
    assert len(t2["sensor"]["sweeps"]) == 5
    for sweep in t2["sensor"]["sweeps"]:
        assert sweep["verification"]["errors"] == 0
        assert sweep["summary"]["ctx_min_vs_free_min"]["gt"] == 0
        assert sweep["summary"]["linear_observability_rank"]["ctx_linear_matches_exact_min"] == sweep["summary"]["linear_observability_rank"]["affine_n"]
        assert sweep["summary"]["linear_observability_rank"]["free_linear_matches_exact_min"] == sweep["summary"]["linear_observability_rank"]["affine_n"]
    assert len(t2["actuator"]["sweeps"]) == 7
    for sweep in t2["actuator"]["sweeps"]:
        assert sweep["summary"]["ctx_min_vs_free_min"]["gt"] == 0
        assert sweep["summary"]["verification"]["brute_force_errors"] == 0
        assert sweep["summary"]["linear_controllability_rank"]["ctx_linear_matches_exact"] == sweep["summary"]["linear_controllability_rank"]["affine_n"]
        assert sweep["summary"]["linear_controllability_rank"]["free_linear_matches_exact"] == sweep["summary"]["linear_controllability_rank"]["affine_n"]

    t3 = results["task3_retained_state"]
    mode_sweeps = t3["retained_state_mode_choice"]["sweeps"]
    assert len(mode_sweeps) == 6
    for sweep in mode_sweeps:
        assert sweep["summary"]["minimal_task_machine_ties_ctx"] == 256
        for crit in ("persistent_memory_bits", "full_description_bits", "runtime_stored_bits"):
            assert crit in sweep["summary"]["criteria"]
        winners = sweep["summary"]["criteria"]["full_description_bits"]["winner_counts"]
        assert all("contextual" not in k and "minimal_task" not in k for k in winners)
    for name in ("uniform_seed", "constant_mixed_seed"):
        panel = t3["heterogeneous_placement_choice"][name]
        assert panel["summary"]["verification_errors"] == 0
        assert panel["summary"]["cases_ctx_full_description_min_lt_full_on_the_fly"] == 0
        assert panel["summary"]["full_description_with_interface"]["ctx_min_lt_free_min"] == 0
    part = t3["homogeneous_partition_choice"]["summary"]
    assert part["n_cases"] == 32
    assert part["total_stored_with_interface"]["ctx_min_lt_free_min"] == 0
    assert part["cases_ctx_min_total_lt_full_ring_state_bits"] == 0

    # Claims ledger schema and notes presence.
    columns = [
        "id", "claim", "status", "evidence", "source", "assumptions",
        "strongest_objection", "owner", "round",
    ]
    rows = CLAIMS_PATH.read_text().strip().splitlines()
    assert rows[0].split("\t") == columns
    allowed = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    ids = set()
    for line in rows[1:]:
        cells = line.split("\t")
        assert len(cells) == len(columns)
        row = dict(zip(columns, cells))
        assert row["id"].startswith("L10R4-")
        assert row["id"] not in ids
        ids.add(row["id"])
        assert row["status"] in allowed
        assert row["round"] == "4"
        assert "lane-10" in row["owner"]
        for key in ("claim", "evidence", "source", "assumptions", "strongest_objection"):
            assert row[key]
    assert len(ids) >= 9
    text = NOTES_PATH.read_text()
    for needle in (
        "C(R|E)", "persistent", "transition", "encoder", "interface",
        "preprocessing", "runtime", "MPO", "linear observability",
        "response-function", "sensor", "actuator", "open risks",
    ):
        assert needle.lower() in text.lower()
