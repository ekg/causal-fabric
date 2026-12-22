"""Tests for lane 4: contextual observation and control.

All assertions are exact finite enumeration, GF(2) linear algebra, integer
table counts, or deterministic minimax DP.  No floating point is used except
entropy diagnostics inside greedy sensor scoring (not used as a certificate).
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.contextual_control.baselines import (
    baseline_summary_for_region,
    linear_observability_rank,
    linear_reachability_rank,
    static_tripartite_cut_and_g,
)
from experiments.contextual_control.control import (
    ControlModel,
    actuator_location_table,
    exact_actuator_location_sets,
    feedback_minimax,
    greedy_feedback_policy,
    open_loop_min,
    policy_resource_metrics,
    verify_policy,
)
from experiments.contextual_control.linear_context import (
    construct_minimal_replacement,
    contextual_rank,
    contextual_rank_monotonicity_examples,
    minimal_replacement_rank_bruteforce,
    subspace_from_cells,
)
from experiments.contextual_control.quotient import (
    coupled_quotient_metrics,
    coupled_trace_quotient,
    open_quotient_comparison,
    open_quotient_metrics,
    open_stream_quotient,
)
from experiments.contextual_control.sensing import (
    exact_min_sensors,
    min_individual_observations,
    sensor_greedy_baseline,
    sensor_resource_metrics,
    sensor_trace_table,
)
from experiments.contextual_control.systems import (
    apply_block,
    coupled_trajectories,
    endpoint_pair,
    make_named_environment,
    ring_trajectory,
    trajectories_match_ring,
)


def _endpoint_emit(w: int):
    return lambda y: endpoint_pair(y, w)


def _verify_quotient_suffixes(result: dict, rule: int, w: int, final_fn) -> None:
    """Independently simulate every stored distinguishing suffix."""
    T = result["horizon"]
    allowed = result["allowed_layers"]
    emit = _endpoint_emit(w)
    for t in range(T + 1):
        for item in result["distinguishing_suffixes"][t]:
            if item["witness"].get("initial_observation_differs"):
                continue
            suffix = item["witness"]["suffix"]
            x = item["rep_a"]
            y = item["rep_b"]
            restricted = False
            for k, b in enumerate(suffix):
                nx = apply_block(rule, w, x, b)
                ny = apply_block(rule, w, y, b)
                if emit(nx) != emit(ny):
                    restricted = True
                x, y = nx, ny
            if len(suffix) == T - t and final_fn is not None:
                if final_fn(x) != final_fn(y):
                    restricted = True
            assert restricted, (
                "stored suffix did not distinguish representatives",
                t,
                item,
            )


def _simulate_open_loop(model: ControlModel, act_mask: int, seq: list[int]) -> bool:
    """Independent forward simulation of an open-loop sequence."""
    current = set(model.initials)
    for u in seq:
        nxt = set()
        for sid in current:
            for ns in model.next_after(sid, u):
                nxt.add(ns)
        current = nxt
    return all(model.target_ok[sid] for sid in current)


def test_block_step_and_ring_embedding_exact():
    # Direct check of one update against the local rule convention.
    for rule in (0, 30, 90, 102, 170, 204):
        for w in (1, 2, 3):
            for x in range(1 << w):
                for b in range(4):
                    y = apply_block(rule, w, x, b)
                    # bit 0 uses left boundary, bit w-1 uses right boundary
                    from experiments.observability.linear import rule_bit

                    left_b = (b >> 1) & 1
                    right_b = b & 1
                    for i in range(w):
                        left = left_b if i == 0 else ((x >> (i - 1)) & 1)
                        center = (x >> i) & 1
                        right = right_b if i == w - 1 else ((x >> (i + 1)) & 1)
                        assert ((y >> i) & 1) == rule_bit(rule, left, center, right)
    checks = [
        trajectories_match_ring(90, 3, 1, 2),
        trajectories_match_ring(30, 2, 2, 2),
        trajectories_match_ring(90, 2, 1, 2, ext_rules=(30,)),
        trajectories_match_ring(110, 2, 2, 2),
    ]
    assert all(c["mismatches"] == 0 and c["checked"] > 0 for c in checks)
    # Explicit ring trajectory equality.
    env = make_named_environment(90, 2, "ring1")
    tr = coupled_trajectories(env, 2, initial_states=[1, 2])[0]
    rx, rq, rb = ring_trajectory(90, 2, 1, tr["x0"], tr["q0"], 2)
    assert list(tr["states"]) == rx
    assert list(tr["qs"]) == rq
    assert list(tr["boundaries"]) == rb


def test_open_quotient_matches_lane6_benchmark_and_suffixes():
    cases = [
        (110, 2, 2, "zero", False, [1, 2, 1]),
        (110, 2, 2, "zero", True, [1, 2, 3]),
        (90, 3, 2, "zero", False, [1, 1, 1]),
        (90, 3, 2, "zero", True, [1, 2, 8]),
        (102, 3, 2, "zero", False, [1, 2, 1]),
    ]
    for rule, w, T, init, final_state, expected in cases:
        init_states = (0,) if init == "zero" else tuple(range(1 << w))
        res = open_stream_quotient(
            rule,
            w,
            T,
            (0, 1, 2, 3),
            initial_states=init_states,
            emit_fn=_endpoint_emit(w),
            final_output_fn=(lambda x: x) if final_state else None,
        )
        assert res["class_counts"] == expected
        assert res["well_formed"]
        _verify_quotient_suffixes(
            res, rule, w, (lambda x: x) if final_state else None
        )
        metrics = open_quotient_metrics(res, output_bits=2)
        assert metrics["layer_class_counts"] == expected
        assert metrics["persistent_bits"] == max(expected).bit_length() - 1 if (
            max(expected) & (max(expected) - 1) == 0
        ) else True


def test_quotient_environment_dependence_sanity_and_tables():
    # Rule 90 w=3 zero initial, full terminal state: free 3 bits, restricted 1, fixed 0.
    q_free = open_quotient_comparison(
        90, 3, 2, (0, 1, 2, 3), initial_states=(0,),
        emit_fn=_endpoint_emit(3), final_output_fn=lambda x: x, output_bits=2,
    )
    q_alpha = open_quotient_comparison(
        90, 3, 2, (0, 3), initial_states=(0,),
        emit_fn=_endpoint_emit(3), final_output_fn=lambda x: x, output_bits=2,
    )
    q_fixed = open_quotient_comparison(
        90, 3, 2, (0,), initial_states=(0,),
        emit_fn=_endpoint_emit(3), final_output_fn=lambda x: x, output_bits=2,
    )
    assert q_free["contextual"]["class_counts"] == [1, 2, 8]
    assert q_alpha["contextual"]["class_counts"] == [1, 1, 2]
    assert q_fixed["contextual"]["class_counts"] == [1, 1, 1]
    assert q_free["contextual"]["metrics"]["persistent_bits"] == 3
    assert q_alpha["contextual"]["metrics"]["persistent_bits"] == 1
    assert q_fixed["contextual"]["metrics"]["persistent_bits"] == 0
    assert q_free["monotonicity_check"]["contextual_le_uncontextual"]
    assert q_alpha["monotonicity_check"]["contextual_le_uncontextual"]
    assert q_fixed["monotonicity_check"]["contextual_le_uncontextual"]
    for comp in (q_free, q_alpha, q_fixed):
        assert comp["contextual"]["verification"]["well_formed"]
        assert comp["contextual"]["verification"][
            "all_distinct_class_pairs_have_suffix"
        ]
        m = comp["contextual"]["metrics"]
        # Interface/preprocessing and runtime are separate from state bits.
        assert m["interface_and_preprocessing"]["interface_table_bits"] > 0
        assert m["full_state_baseline"]["persistent_bits"] == 3
        assert m["runtime"]["quotient_table_lookups_per_step"] == 1
        assert m["quotient_transition_bits"] >= 0

    # rule 110 w=2 zero initial endpoints-only: free 1 bit vs fixed 0 bits.
    q110_free = open_stream_quotient(
        110, 2, 2, (0, 1, 2, 3), initial_states=(0,),
        emit_fn=_endpoint_emit(2), final_output_fn=None,
    )
    q110_fixed = open_stream_quotient(
        110, 2, 2, (0,), initial_states=(0,),
        emit_fn=_endpoint_emit(2), final_output_fn=None,
    )
    assert q110_free["class_counts"] == [1, 2, 1]
    assert q110_fixed["class_counts"] == [1, 1, 1]
    assert open_quotient_metrics(q110_free, output_bits=2)["persistent_bits"] == 1
    assert open_quotient_metrics(q110_fixed, output_bits=2)["persistent_bits"] == 0

    # Sanity limits: empty observation -> 0 bits; full initial observation -> w bits.
    empty = open_stream_quotient(
        90, 3, 2, (0, 1, 2, 3), initial_states=tuple(range(8)),
        emit_fn=lambda y: (), final_output_fn=None,
    )
    full_obs = open_stream_quotient(
        90, 3, 2, (0, 1, 2, 3), initial_states=tuple(range(8)),
        emit_fn=_endpoint_emit(3), final_output_fn=None,
        initial_observe_fn=lambda x: x,
    )
    assert max(empty["class_counts"]) == 1
    assert open_quotient_metrics(empty, output_bits=0)["persistent_bits"] == 0
    assert max(full_obs["class_counts"]) == 8
    assert open_quotient_metrics(full_obs, output_bits=2)["persistent_bits"] == 3


def test_quotient_time_pattern_and_same_bits_smaller_table():
    comp_free = open_quotient_comparison(
        30, 2, 2, (0, 1, 2, 3), initial_states=tuple(range(4)),
        emit_fn=_endpoint_emit(2), final_output_fn=lambda x: x, output_bits=2,
    )
    comp_pat = open_quotient_comparison(
        30, 2, 2, [(0,), (3,)], initial_states=tuple(range(4)),
        emit_fn=_endpoint_emit(2), final_output_fn=lambda x: x, output_bits=2,
    )
    assert comp_free["contextual"]["class_counts"] == [4, 4, 4]
    assert comp_pat["contextual"]["class_counts"] == [3, 2, 2]
    # Same persistent bits, but the quotient table is smaller under the pattern.
    assert comp_free["contextual"]["metrics"]["persistent_bits"] == 2
    assert comp_pat["contextual"]["metrics"]["persistent_bits"] == 2
    assert (
        comp_pat["contextual"]["metrics"]["quotient_transition_entries"]
        < comp_free["contextual"]["metrics"]["quotient_transition_entries"]
    )


def test_coupled_trace_quotient_and_interface_accounting():
    expected = {
        "free": [4, 4, 4],
        "fixed0": [4, 3, 3],
        "swap": [4, 2, 1],
        "copy": [4, 3, 2],
        "ring1": [4, 4, 2],
    }
    results = {}
    for name, counts in expected.items():
        env = make_named_environment(110, 2, name)
        res = coupled_trace_quotient(
            env, 2, initial_states=tuple(range(4)),
            obs_fn=lambda x, q: endpoint_pair(x, 2),
            terminal_fn=lambda x, q: x,
            include_boundary=False,
        )
        assert res["class_counts"] == counts
        assert res["well_formed"]
        m = coupled_quotient_metrics(res, env, output_bits=2)
        assert m["layer_class_counts"] == counts
        assert m["interface_and_preprocessing"]["env_interface_table_bits"] > 0
        assert m["runtime"]["quotient_lookup_per_step"] == 1
        results[name] = res
    # ring1_all has two possible exterior initial states, so coupled reachable
    # counts and class counts include environment state q.
    env_all = make_named_environment(110, 2, "ring1_all")
    res_all = coupled_trace_quotient(
        env_all, 2, initial_states=tuple(range(4)),
        obs_fn=lambda x, q: endpoint_pair(x, 2),
        terminal_fn=lambda x, q: x,
    )
    assert max(res_all["class_counts"]) > max(results["ring1"]["class_counts"])
    assert res_all["reachable_coupled_counts"][0] == 8  # 4 x 2 exterior configs


def test_sensor_environment_dependent_optimal_locations():
    # Minimal discovery witness: rule 5, w=2, fixed boundary 1 vs 2.
    e1 = make_named_environment(5, 2, "fixed1")
    e2 = make_named_environment(5, 2, "fixed2")
    r1 = exact_min_sensors(e1, 2)
    r2 = exact_min_sensors(e2, 2)
    assert r1["min_sensor_count"] == 1 and r1["optimal_sets"] == [[0]]
    assert r2["min_sensor_count"] == 1 and r2["optimal_sets"] == [[1]]
    # Larger witness with feedback environment and same optimal cost:
    # rule 6, w=3, fixed0 unique {0,2} vs parity feedback unique {1,2}.
    e3 = make_named_environment(6, 3, "fixed0")
    e4 = make_named_environment(6, 3, "parity")
    r3 = exact_min_sensors(e3, 2)
    r4 = exact_min_sensors(e4, 2)
    assert r3["min_sensor_count"] == 2 and r3["optimal_sets"] == [[0, 2]]
    assert r4["min_sensor_count"] == 2 and r4["optimal_sets"] == [[1, 2]]
    # Grouped sensors beat individual observations for this task.
    i3 = min_individual_observations(e3, 2)
    i4 = min_individual_observations(e4, 2)
    assert i3["min_individual_observations"] == 3
    assert i4["min_individual_observations"] == 3
    # Trace tables explicitly distinguish all eight x0 under optimal masks.
    for env, mask in ((e3, r3["optimal_masks"][0]), (e4, r4["optimal_masks"][0])):
        table = sensor_trace_table(env, 2, mask)
        assert len(table) == 8
        assert all(len(rec["x0s"]) == 1 for rec in table)
        assert sorted(rec["x0s"][0] for rec in table) == list(range(8))
        trajs = coupled_trajectories(env, 2)
        metrics = sensor_resource_metrics(
            env, 2, mask, "identify", trajs,
            {**r3, "optimal_sets": r3["optimal_sets"],
             "subsets_checked": r3["subsets_checked"]},
            individual_result=i3,
        )
        assert metrics["grouped_sensor_count"] == 2
        assert metrics["individual_observation_baseline"][
            "min_individual_observations"
        ] == 3
        assert metrics["interface_and_preprocessing"][
            "trace_decision_table_entries"
        ] == 8
        assert metrics["runtime"]["sensor_bits_read_per_step"] == 2
    # Greedy baselines on this witness happen to find the exact optimum.
    for env in (e3, e4):
        exact = exact_min_sensors(env, 2)
        for score in ("traces", "pairs", "entropy"):
            assert sensor_greedy_baseline(env, 2, score=score)["cost"] == exact[
                "min_sensor_count"
            ]


def test_sensor_greedy_failure_rule60_free_and_grouped_gain():
    env = make_named_environment(60, 2, "free")
    exact = exact_min_sensors(env, 2)
    assert exact["min_sensor_count"] == 1
    assert exact["optimal_sets"] == [[1]]
    traces = sensor_greedy_baseline(env, 2, score="traces")
    pairs = sensor_greedy_baseline(env, 2, score="pairs")
    entropy = sensor_greedy_baseline(env, 2, score="entropy")
    assert traces["cost"] == 1 and traces["selected_cells"] == [1]
    assert pairs["cost"] == 1 and pairs["selected_cells"] == [1]
    assert entropy["cost"] == 2 and entropy["selected_cells"] == [0, 1]
    assert entropy["valid"]
    assert entropy["cost"] > exact["min_sensor_count"]
    ind = min_individual_observations(env, 2)
    assert ind["min_individual_observations"] == 2
    # Trace table for mask {1}: 8 distinct traces, each consistent with one x0.
    table = sensor_trace_table(env, 2, exact["optimal_masks"][0])
    assert len(table) == 8
    assert all(len(rec["x0s"]) == 1 for rec in table)
    trajs = coupled_trajectories(env, 2)
    metrics = sensor_resource_metrics(
        env, 2, exact["optimal_masks"][0], "identify", trajs,
        {**exact, "subsets_checked": exact["subsets_checked"]},
        individual_result=ind,
    )
    assert metrics["grouped_sensor_count"] == 1
    assert metrics["individual_observation_baseline"][
        "min_individual_observations"
    ] == 2
    assert metrics["interface_and_preprocessing"][
        "trace_decision_table_bits"
    ] > 0
    assert metrics["runtime"]["sensor_bits_read_per_step"] == 1


def test_control_feedback_cost_changes_with_environment_rule2():
    fixed_env = make_named_environment(2, 2, "fixed0")
    free_env = make_named_environment(2, 2, "free")
    m_fixed = ControlModel(fixed_env, 2, target_cell=0, desired=1)
    m_free = ControlModel(free_env, 2, target_cell=0, desired=1)
    fb_fixed = feedback_minimax(m_fixed, 3, 3, build_policy=True)
    fb_free = feedback_minimax(m_free, 3, 3, build_policy=True)
    assert fb_fixed["min_interventions"] == 1
    assert fb_free["min_interventions"] == 2
    ol_fixed = open_loop_min(m_fixed, 3)
    ol_free = open_loop_min(m_free, 3)
    assert ol_fixed["min_interventions"] == 1
    assert ol_free["min_interventions"] == 2
    assert _simulate_open_loop(m_fixed, 3, ol_fixed["example_sequence"])
    assert _simulate_open_loop(m_free, 3, ol_free["example_sequence"])
    for env, model, fb in (
        (fixed_env, m_fixed, fb_fixed),
        (free_env, m_free, fb_free),
    ):
        ver = verify_policy(model, 3, 3, fb["policy"], fb["min_interventions"])
        assert ver["verified"]
        assert ver["failures"] == []
        assert ver["leaf_paths_checked"] >= 1
        metrics = policy_resource_metrics(model, 3, 3, fb["policy"], fb, ver)
        assert metrics["min_interventions"] == fb["min_interventions"]
        assert metrics["policy_table_bits"] > 0
        assert metrics["interface_and_preprocessing"][
            "env_interface_table_bits"
        ] > 0
        assert metrics["runtime"]["policy_table_lookups_per_step"] == 1
        assert metrics["runtime"]["sensor_bits_read_per_step"] == 2
        # Full-state baseline is separate from policy table bits.
        assert metrics["full_state_baseline"]["persistent_state_bits"] == 2
    # Greedy myopic feedback policy is strictly suboptimal on fixed0.
    greedy = greedy_feedback_policy(m_fixed, 3, 3)
    assert greedy["possible"]
    assert greedy["min_interventions"] == 2 > fb_fixed["min_interventions"]
    gver = verify_policy(m_fixed, 3, 3, greedy["policy"], 2)
    assert gver["verified"]
    # Tampered policy must fail verification: zero every action mask.
    def zero_actions(node: dict) -> dict:
        if node.get("terminal"):
            return dict(node)
        return {
            **node,
            "u_mask": 0,
            "action_cost": 0,
            "children": {
                k: zero_actions(child)
                for k, child in node["children"].items()
            },
        }

    tampered_all = {
        "observation_branches": {
            k: zero_actions(node)
            for k, node in fb_fixed["policy"]["observation_branches"].items()
        }
    }
    assert not verify_policy(m_fixed, 3, 3, tampered_all, 1)["verified"]


def test_control_feedback_value_changes_with_environment_rule14():
    expected = {
        "fixed0": (1, 1),
        "swap": (1, 2),
        "ring1": (1, None),
        "free": (None, None),
    }
    models = {}
    for name, (fb_cost, ol_cost) in expected.items():
        env = make_named_environment(14, 2, name)
        model = ControlModel(env, 2, target_cell=0, desired=1)
        fb = feedback_minimax(model, 3, 3, build_policy=True)
        ol = open_loop_min(model, 3)
        assert fb["min_interventions"] == fb_cost
        assert ol["min_interventions"] == ol_cost
        if fb["possible"]:
            ver = verify_policy(
                model, 3, 3, fb["policy"], fb["min_interventions"]
            )
            assert ver["verified"]
        if ol["possible"]:
            assert _simulate_open_loop(model, 3, ol["example_sequence"])
        models[name] = (model, fb, ol)
    # Feedbacks are strictly useful on swap/ring1, not on fixed0; both impossible on free.
    assert expected["fixed0"][1] - expected["fixed0"][0] == 0
    assert expected["swap"][1] - expected["swap"][0] == 1
    assert expected["ring1"][1] is None and expected["ring1"][0] == 1
    assert expected["free"][0] is None and expected["free"][1] is None
    # Linear-style greedy is exact on fixed0 here.
    model_fixed, fb_fixed, _ = models["fixed0"]
    greedy = greedy_feedback_policy(model_fixed, 3, 3)
    assert greedy["min_interventions"] == fb_fixed["min_interventions"]


def test_control_linear_rule60_and_linear_baselines():
    expected = {
        "fixed0": (1, None),
        "swap": (1, 1),
        "free": (None, None),
    }
    for name, (fb_cost, ol_cost) in expected.items():
        env = make_named_environment(60, 2, name)
        model = ControlModel(env, 2, target_cell=0, desired=1)
        fb = feedback_minimax(model, 3, 3, build_policy=True)
        ol = open_loop_min(model, 3)
        assert fb["min_interventions"] == fb_cost
        assert ol["min_interventions"] == ol_cost
        if fb["possible"]:
            assert verify_policy(model, 3, 3, fb["policy"], fb_cost)["verified"]
        if ol["possible"]:
            assert _simulate_open_loop(model, 3, ol["example_sequence"])
    obs = linear_observability_rank(60, 2, 2, output_cells=(0, 1), boundary=0)
    reach = linear_reachability_rank(60, 2, 2, actuator_cells=(0, 1), boundary=0)
    assert obs["applicable"] and obs["observability_rank"] >= 0
    assert reach["applicable"] and reach["reachability_rank"] >= 0
    # Static cut/g baseline does not know the environment.
    static_baseline = baseline_summary_for_region(60, 2, 2)
    assert static_baseline["static_tripartite_n3_cut_and_g"]["g_defined"]
    assert static_baseline["static_tripartite_n3_cut_and_g"]["g"] == 0


def test_actuator_location_environment_dependence():
    # Open-loop: rule 14, w=2, fixed0 unique actuator {1}; fixed3 unique {0}.
    for name, expected_locs in (("fixed0", [1]), ("fixed3", [0])):
        env = make_named_environment(14, 2, name)
        model = ControlModel(env, 2, target_cell=0, desired=1)
        table = actuator_location_table(model, "open")
        assert table["best_cost"] == 1
        assert table["optimal_locations"] == expected_locs
        exact_sets = exact_actuator_location_sets(model, "open")
        assert exact_sets["minimum_cost"] == 1
        assert exact_sets["minimum_cost_location_count"] == 1
        loc = expected_locs[0]
        res = open_loop_min(model, 1 << loc)
        assert res["possible"] and res["min_interventions"] == 1
        assert _simulate_open_loop(model, 1 << loc, res["example_sequence"])

    # Feedback with sensor cell 0: rule 94, fixed2 unique actuator {0};
    # ring1 unique actuator {1}, both cost 1.
    for name, expected_locs in (("fixed2", [0]), ("ring1", [1])):
        env = make_named_environment(94, 2, name)
        model = ControlModel(env, 2, target_cell=0, desired=1)
        table = actuator_location_table(model, "feedback", sensor_mask=1)
        assert table["best_cost"] == 1
        assert table["optimal_locations"] == expected_locs
        loc = expected_locs[0]
        res = feedback_minimax(model, 1, 1 << loc, build_policy=True)
        assert res["possible"] and res["min_interventions"] == 1
        ver = verify_policy(model, 1, 1 << loc, res["policy"], 1)
        assert ver["verified"]


def test_linear_contextual_rank_replacement_and_reversal():
    from experiments.observability.linear import ca_matrix

    n = 3
    T170 = ca_matrix(170, n)
    T240 = ca_matrix(240, n)
    # Identical exact cut profiles and g.
    cut170 = static_tripartite_cut_and_g(170, n)
    cut240 = static_tripartite_cut_and_g(240, n)
    assert [
        (p["flattening_rank"], p["flat_certified"], p["multiplicity"])
        for p in cut170["party_profiles"]
    ] == [
        (p["flattening_rank"], p["flat_certified"], p["multiplicity"])
        for p in cut240["party_profiles"]
    ]
    assert cut170["g"] == cut240["g"] == 0
    U = subspace_from_cells([0, 1], n)
    W0 = subspace_from_cells([0, 2], n)
    W1 = subspace_from_cells([1, 2], n)
    r170_0 = contextual_rank(T170, U, W0)
    r240_0 = contextual_rank(T240, U, W0)
    r170_1 = contextual_rank(T170, U, W1)
    r240_1 = contextual_rank(T240, U, W1)
    assert (r170_0, r240_0) == (2, 1)
    assert (r170_1, r240_1) == (1, 2)
    assert (r170_0 - r240_0) * (r170_1 - r240_1) < 0
    for T in (T170, T240):
        for U_basis, W_basis in ((U, W0), (U, W1)):
            r = contextual_rank(T, U_basis, W_basis)
            rep = construct_minimal_replacement(T, U_basis, W_basis)
            assert rep["verified_interface"]
            assert rep["rank"] == r
            bf = minimal_replacement_rank_bruteforce(T, U_basis, W_basis)
            assert bf == r
    mono = contextual_rank_monotonicity_examples()
    assert mono["all_monotone"]
    assert len(mono["checks"]) > 0


def test_linear_minimal_replacement_exhaustive_n2():
    n = 2
    subspaces = [
        [],
        subspace_from_cells([0], n),
        subspace_from_cells([1], n),
        subspace_from_cells([0, 1], n),
    ]
    for code in range(16):
        T = [(code >> (2 * i)) & 3 for i in range(n)]
        for U in subspaces:
            for W in subspaces:
                r = contextual_rank(T, U, W)
                bf = minimal_replacement_rank_bruteforce(T, U, W)
                assert bf == r, (T, U, W, r, bf)
                rep = construct_minimal_replacement(T, U, W)
                assert rep["rank"] == r
                assert rep["verified_interface"]


def test_ca_reversal_rule1_vs_rule127_identical_cut_profiles():
    c1 = static_tripartite_cut_and_g(1, 3)
    c127 = static_tripartite_cut_and_g(127, 3)
    assert not c1["g_defined"] and not c127["g_defined"]
    sig1 = [
        (p["flattening_rank"], p["flat_certified"],
         p["normalized_squared_singular_value"], p["multiplicity"])
        for p in c1["party_profiles"]
    ]
    sig127 = [
        (p["flattening_rank"], p["flat_certified"],
         p["normalized_squared_singular_value"], p["multiplicity"])
        for p in c127["party_profiles"]
    ]
    assert sig1 == sig127
    assert sig1 == [(3, False, None, 3)] * 3
    # Both nonlinear, non-bijective, equal ring one-step image size 2.
    from experiments.observability.linear import linear_coefficients, rule_bit

    for r in (1, 127):
        assert linear_coefficients(r) is None
        img = set()
        for x in range(8):
            y = 0
            for i in range(3):
                y |= rule_bit(
                    r,
                    (x >> ((i - 1) % 3)) & 1,
                    (x >> i) & 1,
                    (x >> ((i + 1) % 3)) & 1,
                ) << i
            img.add(y)
        assert len(img) == 2
    # Contextual quotient persistent bits reverse under fixed boundary.
    for name, expected in (
        ("fixed0", {"1": (2, [4, 4, 1]), "127": (0, [1, 1, 1])}),
        ("fixed3", {"1": (0, [1, 1, 1]), "127": (2, [4, 4, 1])}),
    ):
        allowed = (0,) if name == "fixed0" else (3,)
        for r_str, (bits, counts) in expected.items():
            r = int(r_str)
            q = open_stream_quotient(
                r, 3, 2, allowed, initial_states=tuple(range(8)),
                emit_fn=_endpoint_emit(3), final_output_fn=None,
            )
            assert q["class_counts"] == counts
            assert open_quotient_metrics(q, output_bits=2)["persistent_bits"] == bits
            assert q["well_formed"]
    # Free/uncontextual quotient is identical (2 bits) for both rules.
    free_bits = []
    for r in (1, 127):
        q = open_stream_quotient(
            r, 3, 2, (0, 1, 2, 3), initial_states=tuple(range(8)),
            emit_fn=_endpoint_emit(3), final_output_fn=None,
        )
        free_bits.append(open_quotient_metrics(q, output_bits=2)["persistent_bits"])
    assert free_bits == [2, 2]


def test_resource_accounting_separates_cost_tables_and_runtime():
    # Quotient: state bits/full state/interface/preprocessing/runtime fields.
    comp = open_quotient_comparison(
        90, 3, 2, (0, 3), initial_states=(0,),
        emit_fn=_endpoint_emit(3), final_output_fn=lambda x: x, output_bits=2,
    )
    m = comp["contextual"]["metrics"]
    assert set(
        [
            "persistent_bits",
            "quotient_transition_entries",
            "quotient_transition_bits",
            "full_state_baseline",
            "interface_and_preprocessing",
            "runtime",
        ]
    ).issubset(m.keys())
    assert m["persistent_bits"] == 1
    assert m["full_state_baseline"]["persistent_bits"] == 3
    assert m["interface_and_preprocessing"]["preprocessing_states_evaluated"] > 0
    assert m["runtime"]["quotient_table_lookups_per_step"] == 1
    # Sensor: grouped cost is not augmented by trace table or interface bits.
    env = make_named_environment(6, 3, "parity")
    trajs = coupled_trajectories(env, 2)
    exact = exact_min_sensors(env, 2, trajectories=trajs)
    ind = min_individual_observations(env, 2, trajectories=trajs)
    sm = sensor_resource_metrics(
        env, 2, exact["optimal_masks"][0], "identify", trajs,
        {**exact, "subsets_checked": exact["subsets_checked"]},
        individual_result=ind,
    )
    assert sm["grouped_sensor_count"] == 2
    assert sm["individual_observation_baseline"]["min_individual_observations"] == 3
    assert sm["interface_and_preprocessing"]["trace_decision_table_bits"] > 0
    assert sm["runtime"]["sensor_bits_read_per_step"] == 2
    # Control: intervention cost is not augmented by policy/interface tables.
    env2 = make_named_environment(2, 2, "fixed0")
    model = ControlModel(env2, 2, target_cell=0, desired=1)
    fb = feedback_minimax(model, 3, 3, build_policy=True)
    ver = verify_policy(model, 3, 3, fb["policy"], fb["min_interventions"])
    pm = policy_resource_metrics(model, 3, 3, fb["policy"], fb, ver)
    assert pm["min_interventions"] == 1
    assert pm["policy_table_bits"] > 0
    assert pm["interface_and_preprocessing"]["env_interface_table_bits"] > 0
    assert pm["runtime"]["policy_table_lookups_per_step"] == 1


def test_heldout_odd_rules_and_w3_size_small_scan():
    # Small deterministic held-out check (odd rules at the larger size w=3).
    sensor_changed = 0
    for rule in (1, 5, 7, 9):
        per = {}
        for name in ("fixed0", "fixed3", "swap", "parity"):
            env = make_named_environment(rule, 3, name)
            r = exact_min_sensors(env, 2)
            per[name] = (r["min_sensor_count"], r["optimal_sets"])
        if len(set(tuple(map(tuple, v[1])) for v in per.values())) > 1:
            sensor_changed += 1
    assert sensor_changed >= 1
    control_changed = 0
    for rule in (1, 5, 7, 9):
        per = {}
        for name in ("fixed0", "swap", "free"):
            env = make_named_environment(rule, 3, name)
            model = ControlModel(env, 2, target_cell=0, desired=1)
            fb = feedback_minimax(model, 7, 7)
            ol = open_loop_min(model, 7)
            per[name] = (fb["min_interventions"], ol["min_interventions"])
        if len(set(per.values())) > 1:
            control_changed += 1
    assert control_changed >= 1
    # Held-out size w=3,T=3 delay-feedback sensor witness (rule 2) also exact.
    dc = make_named_environment(2, 3, "delay_copy")
    ds = make_named_environment(2, 3, "delay_swap")
    rc = exact_min_sensors(dc, 3)
    rs = exact_min_sensors(ds, 3)
    assert rc["min_sensor_count"] == 2 and rc["optimal_sets"] == [[0, 1]]
    assert rs["min_sensor_count"] == 2 and rs["optimal_sets"] == [[1, 2]]
