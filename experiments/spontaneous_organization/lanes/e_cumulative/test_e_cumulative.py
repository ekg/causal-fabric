"""Contract and invariant tests for the Lane-E cumulative-organization study."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / ".git").exists())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.spontaneous_organization.lanes.e_cumulative import (  # noqa: E402
    controls,
    model,
    observers,
)


def load_results():
    return json.loads((HERE / "data" / "results.json").read_text())


def test_constructor_events_are_local_and_fill_monotonically():
    n, K = 6, 5
    s0 = (model.RAW,) * n
    for mode in ("cumulative", "cumulative_copy", "replication", "differentiation"):
        dist = model.bfs(s0, n, K, mode)
        for s in dist:
            filled = sum(v != model.RAW for v in s)
            for ev in model.enabled_events(s, n, K, mode):
                assert ev.written != model.RAW
                assert sum(v != model.RAW for v in ev.state) == filled + 1
                assert ev.target in range(n)
                if ev.neighbor is not None:
                    assert ev.neighbor in model.neighbors(ev.target, n)
                # only the target (or burn neighbour) can change
                changed = {i for i, (a, b) in enumerate(zip(s, ev.state)) if a != b}
                assert changed == {ev.target} or (
                    mode == "retention_ablation" and changed == {ev.target, ev.neighbor}
                )
    # burn_lift conserves filled count and strictly increases label sum
    for ev in model.enabled_events((1, 0, 0, 0, 0, 0), n, K, "retention_ablation"):
        if ev.kind == "burn_lift":
            assert sum(v != model.RAW for v in ev.state) == 2 - 1
            assert sum(ev.state) > sum((1, 0, 0, 0, 0, 0))


def test_small_exact_reachability_counts():
    assert model.full_states_reachable(5, 4, "cumulative") == {
        "reachable_states": 160,
        "reachable_full_states": 39,
        "terminal_constructive_states": 39,
        "terminal_equals_full": True,
        "max_filled": 5,
        "max_distinct_types": 4,
        "max_effect_size": 3,
    }
    assert model.full_states_reachable(5, 5, "cumulative")["reachable_states"] == 162
    assert model.full_states_reachable(6, 5, "replication")["reachable_states"] == 64
    assert model.full_states_reachable(6, 5, "differentiation")["reachable_states"] == 46656
    # Every constructive-only terminal cumulative state is site-full.
    for n, K in ((4, 4), (5, 4), (6, 5)):
        row = model.full_states_reachable(n, K, "cumulative")
        assert row["terminal_equals_full"] is True


def test_chain_effect_cost_and_matched_count_controls():
    n, K = 6, 5
    s0 = (model.RAW,) * n
    d0 = model.bfs(s0, n, K, "cumulative")
    for k in (1, 2, 3):
        ch = model.chain_state(k, n)
        cp = model.copies_state(k, n)
        assert d0[ch] == k and d0[cp] == k
        assert model.novel_outcomes(ch, n, K, "cumulative") == {k + 1}
        assert model.novel_outcomes(cp, n, K, "cumulative") == ({2} if k >= 1 else set())
    assert model.effect_values(model.chain_state(3, n), n, K, "cumulative") == {1, 4}
    # Target 4: chain 3 costs 1, copies 3 costs 3, raw costs 4
    target = 4
    assert model.shortest_to_type(model.chain_state(3, n), target, n, K, "cumulative")[0] == 1
    assert model.shortest_to_type(model.copies_state(3, n), target, n, K, "cumulative")[0] == 3
    assert model.shortest_to_type(s0, target, n, K, "cumulative")[0] == 4
    # frontier capacity b=1: chain 4 vs copies 2 vs raw 1
    assert observers.max_level_within(model.chain_state(3, n), 1, n, K, "cumulative") == 4
    assert observers.max_level_within(model.copies_state(3, n), 1, n, K, "cumulative") == 2
    assert observers.max_level_within(s0, 1, n, K, "cumulative") == 1


def test_behavior_expansion_profiles_and_observer_sensitivity():
    n, K = 5, 4
    ch = model.chain_state(3, n)
    cp = model.copies_state(3, n)
    b = observers.behavior_expansion(ch, cp, 1, n, K, "cumulative")
    obs = b["observers"]
    assert obs["bundle"]["n_organized"] == 4
    assert obs["bundle"]["n_control"] == 2
    assert obs["bundle"]["n_organized_not_control"] == 4
    # Type repertoire alone is tied, so a single observer is insufficient.
    assert obs["types"]["n_organized"] == 2
    assert obs["types"]["n_control"] == 2
    assert b["organized_max_level"] == 4 and b["control_max_level"] == 2


def test_retention_ablation_breaks_breadth_and_repair_but_not_next_step_gain():
    ret = controls.retention_ablation_study(6, 5)
    assert [r["cumulative_breadth_cost"] for r in ret["breadth_and_repair"]] == [1, 2, 3, 4, 5]
    assert [r["retention_breadth_cost"] for r in ret["breadth_and_repair"]] == [1, 3, 6, 10, 15]
    assert ret["findings"]["cumulative_repair_all_one"] is True
    assert all(r["cumulative_max_repair_cost"] == 1 for r in ret["breadth_and_repair"])
    assert [r["retention_max_repair_cost"] for r in ret["breadth_and_repair"]] == [1, 2, 3, 4, 5]
    for row in ret["single_product_vs_chain"]:
        k = row["k"]
        assert row["retention_next_step_gain"] == k
        assert row["retention_next_type_cost"] == 1
        assert row["retention_sustained_novel_b1"] == []
        assert row["cumulative_sustained_novel_b1"] == [k + 1]
    cap = ret["capacity_by_construction_budget"]
    by_budget = {r["budget"]: r for r in cap}
    assert by_budget[5]["cumulative_max_distinct"] == 5
    assert by_budget[5]["retention_max_distinct"] == 2
    assert by_budget[15]["retention_max_distinct"] == 5


def test_placement_variation_same_multiset_different_effect_sets():
    p = controls.same_multiset_effect_variation(5, 4, "cumulative")
    assert p["multisets_with_effect_variation"] == 8
    assert p["witnesses"]
    for w in p["witnesses"]:
        assert w["cost_low_effect"] == w["cost_high_effect"]
        assert w["multiset"] == sorted(
            [v for v in w["state_low_effect"] if v != 0]
        )
        assert w["multiset"] == sorted(
            [v for v in w["state_high_effect"] if v != 0]
        )
        assert w["effect_low"] != w["effect_high"]


def test_reflection_automorphism_invariance():
    r = controls.reflection_invariance_check(5, 4, "cumulative")
    assert all(
        r[k]
        for k in (
            "reachable_counts_equal",
            "effect_values_equal",
            "novel_outcomes_equal",
            "profiles_bundle_counts_equal",
            "recovery_cost_multiset_equal",
        )
    )


def test_dependency_shuffle_full_coverage_is_rare_and_formula_exact():
    for K, expected_full in ((3, 1), (4, 2), (5, 6), (6, 24)):
        s = controls.dependency_orbit_stats(K)
        assert s["total_maps"] == K ** (K - 1)
        assert s["full_coverage_count"] == expected_full
        assert s["full_coverage_count"] == s["analytic_full_count"]
        assert sum(s["orbit_length_histogram"].values()) == s["total_maps"]
        frac = Fraction(s["full_coverage_fraction"])
        assert frac == Fraction(expected_full, K ** (K - 1))


def test_computation_control_bounded_residual_capacity_vs_unbounded_traces():
    m = controls.mealy_control(10)
    assert m["distinct_residual_functions"] == 4
    assert m["residual_capacity_by_start_state"] == {"0": 4, "1": 4, "2": 4, "3": 4}
    assert m["distinct_io_traces_by_input_length"] == {
        "0": 1, "1": 2, "2": 3, "3": 5, "4": 9, "5": 16,
        "6": 29, "7": 52, "8": 93, "9": 166, "10": 296,
    }
    assert m["output_alphabet"] == [0, 1]
    assert m["capacity_bounded"] is True
    assert m["trace_counts_unbounded_in_input_length"] is True
    assert m["signature"]["novel_transformation_outcomes"] == 0
    assert m["signature"]["capacity_gain"] == 0


def test_replication_and_differentiation_controls_do_not_pass_cumulative_signature():
    rep = controls.replication_signature(6, 5, 3)
    assert rep["max_distinct_types"] == 1
    assert rep["effect"]["novel_outcomes"] == []
    assert rep["frontier_capacity_b1"]["gain_vs_raw"] == 0
    assert all(r["from_state"] is None for r in rep["cost_to_type_2_or_higher"])
    diff = controls.differentiation_signature(6, 5, 3)
    assert diff["max_distinct_types_reachable"] == 5
    assert diff["effect"]["primitive_outcomes"] == [1, 2, 3, 4, 5]
    assert diff["effect"]["novel_outcomes"] == []
    assert diff["frontier_capacity_b1"]["gain_vs_raw"] == 0
    for row in diff["cost_profile_from_state"]:
        if not row["present_in_start"]:
            assert row["new_target_cost_gain"] == 0


def test_open_ended_family_growth_and_fixed_saturation_boundary():
    fam = controls.open_ended_family(6)
    assert len(fam["rows"]) == 6
    for d, row in enumerate(fam["rows"], start=1):
        assert row["chain_cost_from_raw"] == d
        assert row["next_type_cost_from_chain"] == 1
        assert row["next_type_cost_from_raw"] == d + 1
        assert row["construction_cost_gain"] == d
        assert row["chain_novel_outcomes"] == [d + 1]
        assert row["new_targets_within_b1"] == [d + 1]
        assert row["new_targets_within_b2"] == [d + 1, d + 2]
        assert row["frontier_capacity_gain_b1"] == d
        assert row["simultaneous_breadth_cost_types_1_to_d_plus_1"] == d + 1
    sat = controls.fixed_saturation(6, 5)
    assert sat["saturates"] is True
    assert sat["rows"][-1]["novel_outcomes"] == []
    assert sat["rows"][-1]["new_targets_within_b1"] == []


def test_exact_random_schedule_typicality_and_workspace_dead_end():
    sched = model.random_constructive_schedule(5, 4, "cumulative", "event_instances")
    assert sched["prob_contains_K"] == "299/9000"
    assert sched["prob_all_type_1"] == "6431/81000"
    assert sched["terminal_all_full"] is True
    assert sched["num_terminal_states"] == 39
    assert abs(sched["expected_max_level"] - 2.196271604938272) < 1e-12
    # Total terminal probability is 1 exactly.
    total = sum(Fraction(v) for v in sched["prob_max_level"].values())
    assert total == 1
    sched55 = model.random_constructive_schedule(5, 5, "cumulative", "event_instances")
    assert sched55["prob_contains_K"] == "1/300"
    # Uniform successor-state weighting agrees on top-type probability here.
    sched_states = model.random_constructive_schedule(5, 4, "cumulative", "successor_states")
    assert sched_states["prob_contains_K"] == "299/9000"


def test_results_signature_table_and_counterexamples():
    r = load_results()
    assert r["schema"] == "spontaneous_organization_lane_e_cumulative_v1"
    rows = {x["phenomenon"].split(" (")[0]: x for x in r["signature_summary"]}
    assert set(rows) == {
        "accumulation", "replication", "computation", "differentiation",
        "open-ended generativity", "bounded accumulation", "retention ablation",
    }
    ids = {c["id"] for c in r["counterexamples"]}
    assert {
        "replication_counts_are_not_cumulation",
        "differentiation_diversity_is_not_accumulation",
        "raw_reachability_is_tautological_at_matched_total_work",
        "computation_trace_growth_is_not_capacity",
        "consumed_catalyst_mimics_one_step_gain_but_not_breadth_or_repair",
        "dependency_shuffle_full_chain_is_rare",
        "same_multiset_different_placement_changes_effect_repertoire",
        "schedule_workspace_dead_ends_and_typicality",
        "fixed_finite_world_saturates",
    } <= ids
    assert len(r["claims"]) >= 6
    assert len(r["literature_anchors"]) >= 8
    assert r["signatures"]["accumulation_cumulative"]["target_next_cost_gain"]["cost_gain"] == 3
    assert r["signatures"]["replication"]["signature"]["novel_transformation_outcomes"] == 0
    assert r["signatures"]["differentiation"]["signature"]["organization_enabled_capacity_gain"] == 0
    assert r["signatures"]["computation"]["distinct_residual_functions"] == 4
    assert r["signatures"]["open_ended_generativity"]["signature"]["construction_cost_gain"] == 4


def test_trajectories_are_valid_paths():
    t = json.loads((HERE / "data" / "trajectories.json").read_text())
    assert t["trajectories"]
    for tr in t["trajectories"]:
        states = tr["states"]
        evs = tr["events"]
        assert len(states) == len(evs) + 1 or tr["name"].endswith("repair_chain_3")
        if "disruption" in tr:
            assert states[0] == tr["disruption"]["after"]
        else:
            assert states[0] == tr["start"]
        # each event's recorded next state equals the following state
        for ev, nxt in zip(evs, states[1:]):
            assert ev["next_state"] == nxt
        if tr["goal"] is not None:
            assert states[-1] == tr["goal"]


def test_visualizations_check_passes():
    proc = subprocess.run(
        [sys.executable, str(HERE / "visualize.py"), "--check"],
        capture_output=True, text=True, check=False,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert '"check": "PASS"' in proc.stdout


def test_manifest_hashes_and_independent_verifier():
    man = json.loads((HERE / "manifest.json").read_text())
    results = HERE / "data" / "results.json"
    assert hashlib.sha256(results.read_bytes()).hexdigest() == man["results_sha256"]
    traj = HERE / "data" / "trajectories.json"
    assert hashlib.sha256(traj.read_bytes()).hexdigest() == man["trajectories_sha256"]
    for rel, h in man["source_sha256"].items():
        assert hashlib.sha256((HERE / rel).read_bytes()).hexdigest() == h
    proc = subprocess.run(
        [sys.executable, str(HERE / "verify_e_cumulative.py")],
        capture_output=True, text=True, check=False,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert '"verifier": "PASS"' in proc.stdout
