"""Contract and exact-boundary tests for Lane C team-1 self-maintenance world."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / ".git").exists())
for _p in (
    str(HERE),
    str(ROOT / "experiments" / "autonomous_organization"),
    str(ROOT / "experiments" / "autonomous_organization" / "dialectic" / "stage1"),
):
    if _p not in sys.path:
        sys.path.append(_p)

import c_world as cw  # noqa: E402
import adaptive_topology_organization as ada  # noqa: E402
from autonomy_core import apply_event  # noqa: E402


def load_results():
    return json.loads((HERE / "data" / "results.json").read_text())


def load_raw():
    return json.loads((HERE / "data" / "raw.json").read_text())


def test_world_rules_symmetric_no_privileged_node():
    w = cw.build_world(n=4, kind="complete", L=2)
    # Both conduct directions exist for every pair with mirrored source/target semantics.
    for a, b in cw.pairs_for(4, "complete"):
        assert f"conduct_{a}_to_{b}" in w.events
        assert f"conduct_{b}_to_{a}" in w.events
    # Grow is symmetric XOR: exactly one active endpoint.
    st_10 = cw.make_state(4, cw.pairs_for(4, "complete"), [0], {})
    st_01 = cw.make_state(4, cw.pairs_for(4, "complete"), [1], {})
    assert apply_event(w, st_10, "grow_01") is not None
    assert apply_event(w, st_01, "grow_01") is not None
    st_11 = cw.make_state(4, cw.pairs_for(4, "complete"), [0, 1], {})
    st_00 = cw.make_state(4, cw.pairs_for(4, "complete"), [], {})
    assert apply_event(w, st_11, "grow_01") is None
    assert apply_event(w, st_00, "grow_01") is None
    # Full S4 equivariance for complete potential, checked exhaustively.
    sym = cw.check_equivariance(w, cw.all_permutations(4))
    assert sym["all_permutations_equivariant"] is True
    assert sym["mismatches"] == 0
    assert len(cw.all_permutations(4)) == 24
    # Ring has D4; path has reflection only (supplied potential symmetry, labelled).
    assert len(cw.graph_automorphisms(4, cw.pairs_for(4, "ring"))) == 8
    assert len(cw.graph_automorphisms(4, cw.pairs_for(4, "path"))) == 2
    assert cw.node_orbits(4, cw.graph_automorphisms(4, cw.pairs_for(4, "ring"))) == [[0, 1, 2, 3]]
    assert cw.node_orbits(4, cw.graph_automorphisms(4, cw.pairs_for(4, "path"))) == [[0, 3], [1, 2]]


def test_single_seed_isomorphism_and_all_inactive_dead():
    ss = cw.seed_symmetry_study(n=4, kind="complete", L=2)
    assert ss["all_seed_profiles_identical"] is True
    assert all(r["min_events_to_goal"] == 2 for r in ss["rows"])
    assert all(r["reachable_goal_states"] == 716 for r in ss["rows"])
    assert all(i["relabeled_seed0_initial_equals_seed_initial"] for i in ss["relabeling_isomorphism"])
    dead = ss["all_inactive_dead"]
    assert dead["enabled_actions"] == []
    assert dead["reachable_goal_min"] is None


def test_supplied_potential_vs_generated_connectivity_repair_separation():
    pot = cw.potential_connectivity_study(n=4, L=2)
    k = pot["kinds"]
    # Generated connectivity starts empty; supplied potential differs.
    assert k["complete"]["supplied_potential_pair_count"] == 6
    assert k["ring"]["supplied_potential_pair_count"] == 4
    assert k["path"]["supplied_potential_pair_count"] == 3
    assert k["two_pairs"]["supplied_potential_pair_count"] == 2
    assert k["complete"]["max_active_nodes_in_any_closed_collective"] == 4
    assert k["two_pairs"]["max_active_nodes_in_any_closed_collective"] == 2
    # Identical damaged state (active {0,1}, no edges) has different constructive repair.
    d = {name: v["identical_damaged_state_active_01_no_edges"] for name, v in k.items()}
    assert d["complete"]["constructive_min"] == 3
    assert d["complete"]["constructive_witness"] == ["grow_02", "grow_12", "conduct_0_to_2"]
    assert d["ring"]["constructive_min"] == 5
    assert d["path"]["constructive_min"] is None
    assert d["two_pairs"]["constructive_min"] is None
    # Sensitivity: allowing decay events as repair makes all four equal at 3.
    assert all(v["all_actions_min"] == 3 for v in d.values())
    # Generated active-edge count is strictly below supplied potential count at first goal.
    from autonomy_core import run_word

    w = cw.build_world(n=4, kind="complete", L=2)
    n, pairs = cw.state_layout(w)
    goal = lambda s: cw.closed_collective(s, n, pairs)
    res = cw.constructive_shortest(w, w.initial, goal)
    final = run_word(w, w.initial, res["witness"])
    assert final is not None and goal(final)
    assert len(cw.active_edges(final, n, pairs)) == 1 < len(pairs) == 6


def test_closed_regenerative_case_exact_one_step_restoration():
    w = cw.build_world(n=4, kind="ring", L=2)
    n, pairs = cw.state_layout(w)
    goal = lambda s: cw.closed_collective(s, n, pairs)
    S = cw.make_state(n, pairs, [0, 1, 2, 3], {(0, 1): 2, (1, 2): 2, (2, 3): 2, (0, 3): 2})
    assert cw.closed_collective(S, n, pairs)
    assert cw.cycle_core(S, n, pairs)
    rest = cw.exact_restoration_analysis(w, S, goal)
    assert rest["total_cases"] == 8
    assert rest["exact_restore_cases"] == 8
    assert rest["goal_reachable_cases"] == 8
    assert all(c["exact_restore_min"] == 1 for c in rest["cases"])
    # Node decays restored by conduct; edge decays restored by renew.
    for c in rest["cases"]:
        if c["damage_event"].startswith("decay_node_"):
            assert c["exact_restore_witness"][0].startswith("conduct_")
        else:
            assert c["exact_restore_witness"][0].startswith("renew_")
    burst = cw.burst_analysis(w, S, goal, max_k=8)
    rows = {r["k"]: r for r in burst["rows"]}
    assert rows[1]["unrecoverable"] == 0
    assert rows[2]["unrecoverable"] == 0
    assert rows[3]["unrecoverable"] == 0
    assert rows[4]["unrecoverable"] == 1
    assert rows[8]["unrecoverable"] == 1
    assert rows[8]["cases"] == 1


def test_failed_closure_tree_bridge_and_predicate_sensitivity():
    w = cw.build_world(n=4, kind="path", L=2)
    n, pairs = cw.state_layout(w)
    goal = lambda s: cw.closed_collective(s, n, pairs)
    S_tree = cw.make_state(n, pairs, [0, 1, 2, 3], {(0, 1): 2, (1, 2): 2, (2, 3): 2})
    assert cw.closed_collective(S_tree, n, pairs)
    assert not cw.cycle_core(S_tree, n, pairs)
    rest = cw.exact_restoration_analysis(w, S_tree, goal)
    assert rest["total_cases"] == 7
    assert rest["exact_restore_cases"] == 7
    cur = S_tree
    cur = apply_event(w, cur, "decay_edge_01")
    assert cur is not None
    cur = apply_event(w, cur, "decay_edge_01")
    assert cur is not None
    assert not cw.closed_collective(cur, n, pairs)
    rep = cw.constructive_shortest(w, cur, goal)
    assert rep["min_events"] is None
    # Ring edge exhaustion preserves closed collective but not cycle core.
    wr = cw.build_world(n=4, kind="ring", L=2)
    nr, pr = cw.state_layout(wr)
    Sr = cw.make_state(nr, pr, [0, 1, 2, 3], {(0, 1): 2, (1, 2): 2, (2, 3): 2, (0, 3): 2})
    cur = Sr
    for _ in range(2):
        cur = apply_event(wr, cur, "decay_edge_01")
        assert cur is not None
    assert cw.closed_collective(cur, nr, pr) is True  # path remains connected
    assert cw.constructive_shortest(wr, cur, lambda s: cw.closed_collective(s, nr, pr))["min_events"] == 0
    assert cw.constructive_shortest(wr, cur, lambda s: cw.cycle_core(s, nr, pr))["min_events"] is None
    pred = cw.damage_analysis(w, [w.initial], lambda s: cw.cycle_core(s, n, pairs), constructive_only=True)
    assert pred["total_cases"] == 0  # no cycle core exists on P4


def test_matched_controls_and_negative_examples():
    w = cw.build_world(n=4, kind="complete", L=2)
    n, pairs = cw.state_layout(w)
    goal = lambda s: cw.closed_collective(s, n, pairs)
    # Equal-cost retain vs remove: retained succeeds at matched budget 2, removed fails.
    ec1 = cw.equal_cost_prefix_control(
        w, w.initial, goal, ["grow_01", "conduct_0_to_1"], ["grow_01", "decay_edge_01"], 2
    )
    assert ec1["equal_prefix_cost"] is True
    assert ec1["retained"]["success_at_matched_budget"] is True
    assert ec1["altered"]["success_at_matched_budget"] is False
    assert ec1["retained"]["total_min_from_start"] == 2
    assert ec1["altered"]["total_min_from_start"] == 4
    # Equal-cost maintain vs decay: renewed pair succeeds at 3, decayed pair fails (total min 6).
    ec2 = cw.equal_cost_prefix_control(
        w,
        w.initial,
        goal,
        ["grow_01", "conduct_0_to_1", "renew_01"],
        ["grow_01", "conduct_0_to_1", "decay_edge_01"],
        3,
    )
    assert ec2["equal_prefix_cost"] is True
    assert ec2["retained"]["success_at_matched_budget"] is True
    assert ec2["altered"]["success_at_matched_budget"] is False
    assert ec2["retained"]["total_min_from_start"] == 3
    assert ec2["altered"]["total_min_from_start"] == 6
    # Rule ablations.
    ab = cw.rule_ablation_study(n=4, kind="complete", L=2)["variants"]
    assert ab["base"]["reachable_goal_states"] == 716
    assert ab["no_grow"]["reachable_goal_states"] == 0
    assert ab["no_conduct"]["reachable_goal_states"] == 0
    assert ab["grow_both_active"]["reachable_goal_states"] == 0
    assert ab["no_decay"]["single_damage_cases"] == 0  # static persistence negative
    assert ab["no_edge_decay"]["single_damage_cases"] == 2688
    # no_renew L=2 matched to base L=1 exactly.
    w1 = cw.build_world(n=4, kind="complete", L=1)
    r1 = cw.reachable_goal_summary(w1, w1.initial, goal)
    d1 = cw.damage_analysis(w1, [w1.initial], goal, constructive_only=True)
    assert r1["reachable_states"] == ab["no_renew"]["reachable_states"] == 1024
    assert r1["reachable_goal_states"] == ab["no_renew"]["reachable_goal_states"] == 60
    assert d1["cost_histogram"] == ab["no_renew"]["damage_cost_histogram"]
    assert ab["no_renew"]["damage_unrecoverable"] == 60
    # Constructive-only vs all-actions sensitivity: all unrecoverable become cost 1 by shrinking.
    dc = cw.damage_analysis(w, [w.initial], goal, constructive_only=True)
    da = cw.damage_analysis(w, [w.initial], goal, constructive_only=False)
    assert dc["unrecoverable_cases"] == 288
    assert da["unrecoverable_cases"] == 0
    assert da["cost_histogram"]["1"] == dc["cost_histogram"]["1"] + 288


def test_finite_horizon_uniform_control_exact_fractions():
    w = cw.build_world(n=3, kind="complete", L=2)
    n, pairs = cw.state_layout(w)
    goal = lambda s: cw.closed_collective(s, n, pairs)
    prob = cw.uniform_enabled_horizon_probability(w, w.initial, goal, [1, 2, 3, 4])
    rows = {r["horizon"]: r for r in prob["rows"]}
    assert rows[1]["hit_goal_at_or_before_h"] == {"numerator": 0, "denominator": 1, "decimal": 0.0}
    assert rows[2]["hit_goal_at_or_before_h"]["numerator"] == 1
    assert rows[2]["hit_goal_at_or_before_h"]["denominator"] == 6
    assert rows[1]["at_all_inactive_state_at_h"]["numerator"] == 1
    assert rows[1]["at_all_inactive_state_at_h"]["denominator"] == 3
    assert rows[4]["hit_goal_at_or_before_h"]["numerator"] == 29
    assert rows[4]["hit_goal_at_or_before_h"]["denominator"] == 126


def test_adaptive_model_read_only_contrast():
    w = ada.build_world(4)
    assert [a for a in w.actions() if "renew" in a or "decay" in a] == []
    assert ada.active_nodes(w.initial, 4) == [0]
    high = ada.build_world(4, initial_active_node=3)
    res = ada.shortest_to_goal(high, high.initial, lambda s: ada.goal(s, 4))
    assert res["reachable"] is False
    # Oriented bond: lower active -> higher inactive enabled; reverse disabled.
    st_low = list(w.initial)
    st_low[0], st_low[1] = 1, 0
    st_high = list(w.initial)
    st_high[0], st_high[1] = 0, 1
    assert apply_event(w, tuple(st_low), "bond_01") is not None
    assert apply_event(w, tuple(st_high), "bond_01") is None
    # Recorded adaptive boundary numbers untouched.
    s = load_results()
    ac = s["adaptive_contrast_read_only"]
    assert ac["node0_irrecoverable_cases_from_results"] == 38
    assert ac["total_damage_cases_from_results"] == 296
    assert ac["reachable_goal_states_from_results"] == 38
    assert ac["potential_interaction_structure_from_results"] == "all_pairs_complete_supplied"


def test_results_raw_and_visualization_metadata_contract():
    s = load_results()
    raw = load_raw()
    assert s["study"] == "lane_c_self_maintenance_team1"
    assert s["law_symmetry"]["n4_complete_all_24_permutations"]["all_permutations_equivariant"] is True
    assert s["seed_analysis"]["all_seed_profiles_identical"] is True
    assert s["closed_regenerative_case"]["exact_single_damage_restoration"]["exact_restore_cases"] == 8
    assert s["failed_closure_cases"]["failed_bridge_after_two_decays"]["unrecoverable_constructively"] is True
    # Raw trajectory hashes and accessibility check via visualize --check.
    raw_sha = hashlib.sha256((HERE / "data" / "raw.json").read_bytes()).hexdigest()
    assert s["data_files"]["raw.json"] == raw_sha
    assert len(raw["trajectories"]) == 7
    proc = subprocess.run(
        [sys.executable, str(HERE / "visualize.py"), "--check"],
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "metadata check PASS" in proc.stdout
