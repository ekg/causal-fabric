"""Contract tests for Necessary Fabric Stage 1 (exact finite operational layer).

The tests import the existing stage modules without modifying any data files.
They exercise exact profiles, retention witnesses, blinded-lab commitment and
label hygiene, ring/star geometry numbers, observer bisimulation, scope flags,
and the independent verifier/tamper contract.  All paths are resolved from this
file so pytest works from the repository root or another cwd.
"""
from __future__ import annotations

import ast
import copy
import inspect
import itertools
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / ".git").exists())
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import core  # noqa: E402
import lane_a  # noqa: E402
import lane_b  # noqa: E402
import lane_c  # noqa: E402
import lane_d  # noqa: E402
import lane_e  # noqa: E402
import lane_f  # noqa: E402
import verifier  # noqa: E402

DATA = HERE / "data"
NOTES = ROOT / "notes" / "necessary_fabric" / "stage1"


def _raw():
    return json.loads((DATA / "raw.json").read_text())


def _results():
    return json.loads((DATA / "results.json").read_text())


def test_core_local_event_semantics_and_costs():
    world = core.World(
        n=2,
        initial=(1, 0),
        events={
            "set1_from0": core.Event(
                "set1_from0", (0,), 1, lambda reads, old: 1 if reads[0] == 1 else None
            ),
            "clear0": core.Event("clear0", (), 0, lambda reads, old: 0),
        },
        protocols={"macro": ("set1_from0", "clear0")},
    )
    # A local event updates only its write site and is disabled exactly on None.
    assert core.apply_event(world, (1, 0), "set1_from0") == (1, 1)
    assert core.apply_event(world, (0, 0), "set1_from0") is None
    # Protocol expansion and exact event-count realization cost.
    assert core.expand_action(world, "macro") == ("set1_from0", "clear0")
    assert core.apply_action(world, (1, 0), "macro") == (0, 1)
    assert core.run_actions(world, (1, 0), ("macro",)) == (0, 1)
    assert core.realization_cost(world, ("macro",)) == Fraction(2)
    assert core.realization_cost(world, ("clear0",)) == Fraction(1)
    # Observation projection/trace and disabled marker are behavior, not state.
    assert core.observation_projection((1, 0, 1), (0, 2)) == (1, 1)
    assert core.observation_trace(world, (0, 0), ("set1_from0",), (0, 1)) == (
        ("obs", (0, 0)),
        ("disabled", "set1_from0"),
    )
    # Shortest event/action paths use exact rational cost.
    paths = core.shortest_event_paths(world, (1, 0))
    assert paths[(0, 1)][0] == ("macro",)
    assert paths[(0, 1)][1] == Fraction(2)


def test_lane_a_exact_profiles():
    raw = _raw()
    out = lane_a.build_lane()
    assert out["summary"] == raw["lane_a"]["summary"]
    expected = {
        "dying": {
            "closed_internal": True,
            "recoverable_from_each_single_damage": False,
            "max_repair_cost": "0",
            "new_structure_reachable": False,
            "generative": False,
            "reachable_state_count": 1,
        },
        "static": {
            "closed_internal": True,
            "recoverable_from_each_single_damage": True,
            "max_repair_cost": "0",
            "new_structure_reachable": False,
            "generative": False,
            "reachable_state_count": 1,
        },
        "noisy_non_generative": {
            "closed_internal": True,
            "recoverable_from_each_single_damage": True,
            "max_repair_cost": "0",
            "new_structure_reachable": False,
            "generative": False,
            "reachable_state_count": 2,
        },
        "repair": {
            "closed_internal": True,
            "recoverable_from_each_single_damage": True,
            "max_repair_cost": "1",
            "new_structure_reachable": False,
            "generative": False,
            "reachable_state_count": 1,
        },
        "reproductive_repair": {
            "closed_internal": True,
            "recoverable_from_each_single_damage": True,
            "max_repair_cost": "0",
            "new_structure_reachable": True,
            "generative": True,
            "reachable_state_count": 3,
        },
    }
    assert out["summary"] == expected
    profiles = out["profiles"]
    # dying: every declared single damage is unrecoverable under noop repair.
    assert profiles["dying"]["reachable_states"] == ["(1, 1)"]
    assert [r["damage"] for r in profiles["dying"]["damage_records"]] == [
        "die0",
        "die1",
    ]
    assert all(r["recoverable"] is False for r in profiles["dying"]["damage_records"])
    # static: no declared damage events; vacuously recoverable, not generative.
    assert profiles["static"]["damage_records"] == []
    assert profiles["static"]["expanded_witness"] is None
    # noisy: two reachable states but no new organizational role.
    assert profiles["noisy_non_generative"]["reachable_states"] == [
        "(1, 0)",
        "(1, 1)",
    ]
    assert profiles["noisy_non_generative"]["initial_roles"] == [0]
    assert profiles["noisy_non_generative"]["new_structure_reachable"] is False
    # repair: exact single-site repair words and cost 1.
    repair_records = {
        r["damage"]: r for r in profiles["repair"]["damage_records"]
    }
    assert repair_records["damage0"]["repair_word"] == ["repair0"]
    assert repair_records["damage0"]["repair_cost"] == "1"
    assert repair_records["damage0"]["repaired_state"] == [1, 1]
    assert repair_records["damage1"]["repair_word"] == ["repair1"]
    assert repair_records["damage1"]["repair_cost"] == "1"
    # reproductive_repair: expanded role witness and expanded-role repair.
    witness = profiles["reproductive_repair"]["expanded_witness"]
    assert witness is not None
    assert witness["expanded_state"] == [1, 1, 0]
    assert witness["path"] == ["repair1"]
    assert witness["initial_roles"] == [0]
    assert witness["expanded_roles"] == [0, 1]
    assert witness["new_roles"] == [1]
    assert witness["expanded_recoverable"] is True
    assert all(
        r["recoverable_to_expanded_roles"] is True
        for r in witness["damage_repairs"]
    )
    assert profiles["reproductive_repair"]["reachable_states"] == [
        "(1, 0, 0)",
        "(1, 1, 0)",
        "(1, 1, 1)",
    ]


def test_lane_b_retention_witnesses_and_enumeration():
    raw = _raw()
    out = lane_b.build_lane()
    assert out == raw["lane_b"]
    assert out["theorem_id"] == "B_RETENTION_INJECTION"
    pos = out["positive_witness"]
    assert pos["states"] == [[0, 0], [1, 0]]
    assert pos["damage_event"] == "scramble1"
    assert pos["damaged_states"] == {"(0, 0)": [0, 0], "(1, 0)": [1, 1]}
    assert pos["common_repair_word"] == ["clear1"]
    assert pos["repaired_states"] == {"(0, 0)": [0, 0], "(1, 0)": [1, 0]}
    assert pos["distinct_damaged_states"] is True
    boundary = out["boundary_counterexample"]
    assert boundary["damage_event"] == "erase0"
    assert boundary["damaged_states"] == {"(0, 0)": [0, 0], "(1, 0)": [0, 0]}
    assert boundary["collapsed"] is True
    assert boundary["universal_repair_word_up_to_length_3"] is None
    enum = out["finite_enumeration"]
    assert enum["scope"].startswith("all unary-bit damage maps")
    assert enum["checked"] == 64
    assert enum["universal_restore_pairs"] == 4
    assert enum["universal_restore_with_collapsed_damage"] == 0
    assert enum["implication_holds"] is True

    # Independent recomputation through core.py on the witness worlds.
    states = [(0, 0), (1, 0)]
    pos_world = lane_b.retention_positive_world()
    damaged = [core.apply_action(pos_world, s, "scramble1") for s in states]
    assert damaged == [(0, 0), (1, 1)]
    assert [core.run_actions(pos_world, d, ("clear1",)) for d in damaged] == states
    col_world = lane_b.collapse_boundary_world()
    collapsed = [core.apply_action(col_world, s, "erase0") for s in states]
    assert collapsed == [(0, 0), (0, 0)]
    assert lane_b._find_universal_repair(col_world, states, "erase0", max_len=3) is None
    assert lane_b._find_universal_repair(pos_world, states, "scramble1", max_len=3) == (
        "clear1",
    )

    # Independent exhaustive unary-bit map enumeration (64 combinations).
    bit_maps = list(itertools.product((0, 1), repeat=2))
    checked = universal = collapsed_universal = 0
    for dm in bit_maps:
        for rm1 in bit_maps:
            for rm2 in bit_maps:
                checked += 1
                restore = lambda s: rm2[rm1[dm[s]]] == s
                if restore(0) and restore(1):
                    universal += 1
                    if dm[0] == dm[1]:
                        collapsed_universal += 1
    assert (checked, universal, collapsed_universal) == (64, 4, 0)


def test_lane_b_observer_bisimulation_and_hidden_access():
    out = lane_b.build_lane()
    op = out["observer_equivalence_pair"]
    assert op["read_sites"] == [0, 2]
    assert op["actions"] == ["pulse", "reset1", "toggle"]
    bisim = op["bisimulation"]
    assert bisim["equivalent"] is True
    assert bisim["relation_size"] == 6
    assert bisim["pulse_cost_direct"] == "1"
    assert bisim["pulse_cost_relay"] == "2"
    assert op["hidden_state_after_pulse"] == {"direct_h": 0, "relay_h": 1}
    assert op["reading_h_distinguishes"] is True

    relay = lane_b.relay_realization()
    direct3 = core.World(
        n=3,
        initial=(1, 0, 0),
        events={
            "copy_direct": core.Event("copy_direct", (0,), 2, lambda reads, old: reads[0]),
            "clear1": core.Event("clear1", (), 2, lambda reads, old: 0),
            "toggle0": core.Event(
                "toggle0", (0,), 0, lambda reads, old: 1 - reads[0]
            ),
            "noop_h": core.Event("noop_h", (), 1, lambda reads, old: old),
        },
        protocols={
            "pulse": ("copy_direct",),
            "reset1": ("clear1",),
            "toggle": ("toggle0",),
        },
    )
    res = core.interface_bisimulation(
        direct3,
        direct3.initial,
        relay,
        relay.initial,
        read_sites=(0, 2),
        actions=("pulse", "reset1", "toggle"),
    )
    assert res.equivalent is True
    assert res.relation_size == 6
    assert core.realization_cost(direct3, ("pulse",)) == Fraction(1)
    assert core.realization_cost(relay, ("pulse",)) == Fraction(2)
    assert core.apply_action(direct3, direct3.initial, "pulse") == (1, 0, 1)
    assert core.apply_action(relay, relay.initial, "pulse") == (1, 1, 1)
    # Under the observable interface {0,2} the post-pulse projections agree;
    # reading the hidden site h separates the realizations exactly at pulse.
    assert core.observation_projection(
        core.apply_action(direct3, direct3.initial, "pulse"), (0, 2)
    ) == core.observation_projection(
        core.apply_action(relay, relay.initial, "pulse"), (0, 2)
    )
    richer = core.interface_bisimulation(
        direct3,
        direct3.initial,
        relay,
        relay.initial,
        read_sites=(0, 1, 2),
        actions=("pulse", "reset1", "toggle"),
    )
    assert richer.equivalent is False
    assert richer.witness_word == ("pulse",)


def test_lane_c_lab_commitment_before_reveal_and_no_label_leak(tmp_path):
    lab = DATA / "lab"
    train = json.loads((lab / "public" / "train.json").read_text())
    queries = json.loads((lab / "public" / "queries.json").read_text())
    hidden = json.loads((lab / "private" / "hidden.json").read_text())["rows"]
    commitment = json.loads((lab / "observer" / "commitment.json").read_text())
    predictions = json.loads(
        (lab / "observer" / "predictions.json").read_text()
    )["predictions"]
    labels = {
        "geometric_low_dim",
        "low_diameter_non_geometric",
        "negative_control",
    }
    hidden_map = {r["id"]: r["label"] for r in hidden}
    query_rows = {r["id"]: r for r in queries["rows"]}

    # Public queries carry operational features only: no labels or label words.
    for row in queries["rows"]:
        assert not ({"label", "truth", "target", "class"} & set(row))
        assert set(row) == {"id", "description", "features"}
        assert row["description"].startswith("query world ")
    query_text = (lab / "public" / "queries.json").read_text()
    for label in labels:
        assert label not in query_text
    # Training labels are public (the observer fits only on train.json).
    assert "label" in train["rows"][0]

    assert len(hidden_map) == 7
    assert set(query_rows) == set(hidden_map)
    assert set(r["id"] for r in predictions) == set(hidden_map)
    assert len(predictions) == 7

    # Every stored prediction is exactly the committed tree's prediction and
    # equals the held-out truth; no confident wrong query.
    pred_map = {p["id"]: p["predicted_label"] for p in predictions}
    for qid, row in query_rows.items():
        assert pred_map[qid] == lane_c._predict_tree(
            commitment["tree"], row["features"]
        )
        assert pred_map[qid] == hidden_map[qid]
    evaluator = lane_c.evaluate_lab(lab / "private", lab / "observer")
    assert evaluator["query_count"] == 7
    assert evaluator["correct"] == 7
    assert evaluator["accuracy"] == "1"
    assert evaluator["confident_wrong"] == []
    assert evaluator["reveal_after_commitment"] is True
    assert evaluator["records"] == _raw()["lane_c"]["lab_evaluator"]["records"]

    # Commitment-before-reveal is enforced: reveal refuses without commitment.
    empty_observer = tmp_path / "observer_missing"
    empty_observer.mkdir()
    with pytest.raises(RuntimeError):
        lane_c.evaluate_lab(lab / "private", empty_observer)

    # Static role separation: observer_commit reads only public paths and
    # evaluate_lab checks the committed files before opening hidden labels.
    obs_src = inspect.getsource(lane_c.observer_commit)
    assert "hidden" not in obs_src and "private" not in obs_src
    eval_src = inspect.getsource(lane_c.evaluate_lab)
    assert eval_src.find("commitment.json") < eval_src.find("hidden.json")
    role_flags = _raw()["lane_c"]["role_separation"]
    for flag in (
        "generator_writes_private_labels_separately",
        "observer_imports_no_generator",
        "observer_reads_only_public",
        "commitment_written_before_evaluator_reveal",
    ):
        assert role_flags[flag] is True
    assert role_flags["observer_module"] == "lab_observer.py"
    assert set(role_flags["observer_module_imports"]).issubset(
        {"__future__", "fractions", "json", "pathlib", "typing"}
    )

    # Regenerate the lab in a temporary directory and confirm deterministic
    # features, no label leak, and committed-before-reveal 7/7 result.
    pub = tmp_path / "lab" / "public"
    priv = tmp_path / "lab" / "private"
    obs = tmp_path / "lab" / "observer"
    generated = lane_c.generate_lab(pub, priv)
    assert generated["train_count"] == 7 and generated["query_count"] == 7
    regen_queries = json.loads((pub / "queries.json").read_text())
    assert [r["features"] for r in regen_queries["rows"]] == [
        r["features"] for r in queries["rows"]
    ]
    for row in regen_queries["rows"]:
        assert "label" not in row
    regen_obs = lane_c.observer_commit(pub, obs)
    assert regen_obs["prediction_count"] == 7
    regen_eval = lane_c.evaluate_lab(priv, obs)
    assert regen_eval["correct"] == 7
    assert regen_eval["accuracy"] == "1"
    assert regen_eval["confident_wrong"] == []

    # Learned tree structure committed by lane C.
    tree = _raw()["lane_c"]["lab_observer"]["learned_tree"]
    assert tree["feature"] == "source_max_distance"
    assert tree["threshold"] == "3/2"
    assert tree["left"]["feature"] == "role_fraction"
    assert tree["left"]["threshold"] == "2/3"
    assert tree["left"]["left"] == {"leaf": "negative_control"}
    assert tree["left"]["right"] == {"leaf": "low_diameter_non_geometric"}
    assert tree["right"] == {"leaf": "geometric_low_dim"}


def test_lane_c_family_geometry_exact():
    families = _raw()["lane_c"]["world_families"]
    grid = families["grid_3x3"]
    ring = families["ring_8"]
    star = families["star_8"]
    complete = families["complete_8"]

    assert grid["diameter"] == 4
    assert grid["source_max_distance"] == 4
    assert grid["distinct_positive_distances"] == [1, 2, 3, 4]
    assert grid["finite_pair_fraction"] == "1"
    assert grid["matrix"][0] == [0, 1, 2, 1, 2, 3, 2, 3, 4]
    assert grid["matrix"][4] == [2, 1, 2, 1, 0, 1, 2, 1, 2]

    assert ring["diameter"] == 4
    assert ring["source_max_distance"] == 4
    assert ring["distinct_positive_distances"] == [1, 2, 3, 4]
    assert ring["matrix"][0] == [0, 1, 2, 3, 4, 3, 2, 1]
    assert ring["matrix"][4] == [4, 3, 2, 1, 0, 1, 2, 3]

    assert star["diameter"] == 2
    assert star["source_max_distance"] == 1
    assert star["distinct_positive_distances"] == [1, 2]
    assert star["matrix"][0] == [0, 1, 1, 1, 1, 1, 1, 1]
    assert star["matrix"][1] == [1, 0, 2, 2, 2, 2, 2, 2]

    assert complete["diameter"] == 1
    assert complete["source_max_distance"] == 1
    assert complete["distinct_positive_distances"] == [1]
    assert complete["matrix"][0] == [0, 1, 1, 1, 1, 1, 1, 1]

    # Recompute every family exactly through lane_c/core shortest paths.
    worlds = {
        "grid_3x3": lane_c.grid_signal_world(3),
        "ring_8": lane_c.ring_signal_world(8),
        "star_8": lane_c.star_signal_world(8),
        "complete_8": lane_c.complete_signal_world(8),
    }
    for name, world in worlds.items():
        dist = lane_c._operational_distances(world)
        assert dist["matrix"] == families[name]["matrix"]
        assert dist["diameter"] == families[name]["diameter"]
        assert dist["source_max_distance"] == families[name]["source_max_distance"]
        assert (
            dist["distinct_positive_distances"]
            == families[name]["distinct_positive_distances"]
        )
        assert dist["finite_pair_fraction"] == families[name]["finite_pair_fraction"]


def test_lane_d_ring_star_geometry_exact_and_layers():
    raw = _raw()
    out = lane_d.build_lane()
    assert out == raw["lane_d"]
    ring = out["geometric_ring"]
    star = out["low_diameter_star"]
    finding = out["geometry_response_finding"]

    # Directed geometric ring n=8 with persistent shortcut 0->4.
    assert ring["source0_base"] == [0, 1, 2, 3, 4, 5, 6, 7]
    assert ring["source0_shortcut"] == [0, 1, 2, 3, 1, 2, 3, 4]
    assert ring["source_sum_base"] == 28
    assert ring["source_sum_shortcut"] == 16
    assert ring["source_sum_delta"] == 12
    assert ring["pair_0_4_delta"] == 3
    assert ring["base_metrics"] == {
        "diameter": 7,
        "sum_ordered_distances": 224,
        "finite_pair_fraction": "1",
        "distinct_positive_distances": [1, 2, 3, 4, 5, 6, 7],
    }
    assert ring["shortcut_metrics"] == {
        "diameter": 7,
        "sum_ordered_distances": 194,
        "finite_pair_fraction": "1",
        "distinct_positive_distances": [1, 2, 3, 4, 5, 6, 7],
    }
    assert ring["base_matrix"] == [
        [(j - i) % 8 for j in range(8)] for i in range(8)
    ]
    assert ring["shortcut_matrix"][0] == [0, 1, 2, 3, 1, 2, 3, 4]
    assert ring["shortcut_matrix"][1] == [7, 0, 1, 2, 3, 4, 5, 6]
    assert ring["shortcut_matrix"][4] == [4, 5, 6, 7, 0, 1, 2, 3]
    assert ring["shortcut_matrix"][5] == [3, 4, 5, 6, 4, 0, 1, 2]
    assert ring["shortcut_matrix"][7] == [1, 2, 3, 4, 2, 3, 4, 0]
    assert ring["persistent_install_preserves_signals"] is True
    assert ring["remove_restores_base_source0"] is True
    assert ring["propagation_actions"] == [
        "prop_0",
        "prop_1",
        "prop_2",
        "prop_3",
        "prop_4",
        "prop_5",
        "prop_6",
        "prop_7",
        "short_forward",
    ]

    # Low-diameter star n=8 with persistent link 1->2.
    assert star["hub_source_base"] == [0, 1, 1, 1, 1, 1, 1, 1]
    assert star["hub_source_shortcut"] == [0, 1, 1, 1, 1, 1, 1, 1]
    assert star["leaf1_source_base"] == [1, 0, 2, 2, 2, 2, 2, 2]
    assert star["leaf1_source_shortcut"] == [1, 0, 1, 2, 2, 2, 2, 2]
    assert star["hub_source_sum_delta"] == 0
    assert star["leaf1_source_sum_delta"] == 1
    assert star["pair_leaf1_leaf2_delta"] == 1
    assert star["diameter_base"] == 2
    assert star["diameter_shortcut"] == 2
    assert star["base_metrics"] == {
        "diameter": 2,
        "sum_ordered_distances": 98,
        "finite_pair_fraction": "1",
        "distinct_positive_distances": [1, 2],
    }
    assert star["shortcut_metrics"] == {
        "diameter": 2,
        "sum_ordered_distances": 97,
        "finite_pair_fraction": "1",
        "distinct_positive_distances": [1, 2],
    }
    assert star["base_matrix"][0] == [0, 1, 1, 1, 1, 1, 1, 1]
    assert star["shortcut_matrix"][1] == [1, 0, 1, 2, 2, 2, 2, 2]

    # Geometry-response summary and external/internal layer separation.
    assert finding == raw["lane_d"]["geometry_response_finding"]
    assert finding["ring_source_sum_delta"] == 12
    assert finding["ring_all_pairs_sum_delta"] == 30
    assert finding["star_hub_source_sum_delta"] == 0
    assert finding["star_leaf_source_sum_delta"] == 1
    assert finding["external_fixed_0_4"] == 4
    assert finding["internal_shortcut_0_4"] == 1
    assert finding["external_fixed_1_2"] == 2
    assert finding["internal_shortcut_1_2"] == 1
    assert finding["restricted_external_observer_bisimulation_equivalent"] is True
    assert finding["restricted_external_observer_relation_size"] == 24
    assert finding["full_interface_observer_bisimulation_equivalent"] is False
    assert finding["full_interface_observer_relation_size"] == 4
    assert finding["full_interface_observer_witness_word"] == ["short_forward"]
    assert finding["flag_reading_observer_bisimulation_equivalent"] is False
    ad = out["adaptive_network"]
    assert ad["initial_profile"]["active_edges"] == [[0, 1], [1, 2], [2, 3]]
    assert ad["installed_profile"]["active_edges"] == [[0, 1], [0, 2], [1, 2], [2, 3]]
    assert ad["initial_geometry"]["distances_from_site0"] == [0, 1, 2, 3]
    assert ad["installed_geometry"]["distances_from_site0"] == [0, 1, 1, 2]
    assert ad["removed_geometry"]["distances_from_site0"] == [0, 1, 2, 3]
    assert ad["installed_equals_initial_after_remove"] is True
    layers = out["layer_distinction"]
    assert layers["same_supplied_graph_two_internal_values"] == {
        "ring_flag0": [0, 1, 2, 3, 4, 5, 6, 7],
        "ring_flag1": [0, 1, 2, 3, 1, 2, 3, 4],
    }
    assert "not claim physical curvature" in out["scope_note"]

    # Independent persistent install/remove witness and external bisimulation.
    ring0 = lane_d.ring_fabric(8, shortcut_to=4, shortcut_initial=False)
    ring1 = lane_d.ring_fabric(8, shortcut_to=4, shortcut_initial=True)
    assert "install_shortcut" not in ring["propagation_actions"]
    assert "remove_shortcut" not in ring["propagation_actions"]
    installed = core.apply_action(ring0, ring0.initial, "install_shortcut")
    assert installed is not None
    assert installed[8] == 1
    assert installed[:8] == ring0.initial[:8]
    assert core.apply_action(ring0, installed, "remove_shortcut") == ring0.initial
    external_actions = tuple(
        a for a in ring0.actions() if a not in ("short_forward",)
    )
    assert "short_forward" not in external_actions
    ext = core.interface_bisimulation(
        ring0,
        ring0.initial,
        ring1,
        ring1.initial,
        read_sites=tuple(range(8)),
        actions=external_actions,
    )
    assert ext.equivalent is True
    assert ext.relation_size == 24



def test_resource_lower_bound_and_richer_operational_profiles():
    raw = _raw()
    a = lane_a.build_lane()
    richer = a["richer_profiles"]
    assert richer["periodic"]["cycle_length"] == 2
    assert richer["periodic"]["nontrivial_periodic"] is True
    assert richer["functional_replacement"]["functional_persistence_under_replacement"] is True
    assert richer["functional_replacement"]["changed_encoding"] is True
    assert richer["functional_replacement"]["witness_replacement_word"] == ["set1"]
    assert richer["accumulation"]["max_growth_events"] == 2
    assert richer["accumulation"]["new_role_count"] == 2
    assert richer["accumulation"]["chain_actions"] == ["reproduce1", "reproduce2"]
    assert richer["accumulation"]["chain_roles"] == [[0], [0, 1], [0, 1, 2]]
    b = lane_b.build_lane()
    rs = b["resource_lower_bound_study"]
    assert rs["theorem_id"] == "B_GENERATIVE_RESOURCE_LOWER_BOUND"
    assert rs["uniform_cost_model"]["event_count_lower_bound"] == 2
    assert rs["uniform_cost_model"]["actual_min_event_count"] == 2
    assert rs["uniform_cost_model"]["actual_min_weighted_cost"] == "2"
    assert rs["weighted_cost_model_site1_2_site2_3"]["weighted_cost_lower_bound"] == "5"
    assert rs["weighted_cost_model_site1_2_site2_3"]["actual_min_weighted_cost"] == "5"
    assert rs["weighted_cost_model_site1_2_site2_3"]["weighted_bound_tight"] is True
    assert rs["redundant_storage_tradeoff"]["actual_min_event_count"] == 1
    assert rs["redundant_storage_tradeoff"]["actual_min_weighted_cost"] == "3"
    cmp = rs["cost_model_comparison"]
    assert cmp["chain_no_shortcut"]["min_event_count"] == 3
    assert cmp["chain_no_shortcut"]["min_cost"] == "3"
    assert cmp["chain_shortcut_cost_2"]["min_event_count"] == 1
    assert cmp["chain_shortcut_cost_2"]["min_cost"] == "2"
    assert cmp["chain_shortcut_cost_4"]["min_event_count"] == 1
    assert cmp["chain_shortcut_cost_4"]["min_cost"] == "3"
    assert rs["nonlocal_boundary_counterexample"]["violates_lower_bound_by"] == 1
    assert rs["lean_theorems"] == ["generative_event_lower_bound", "generative_cost_lower_bound"]


def test_lane_c_discovery_diverse_rule_families_and_heldout():
    raw = _raw()
    out = raw["lane_c_discovery"]
    assert out["rule_families"]["heldout"] == ["xor", "majority"]
    assert "xor" not in out["rule_families"]["train"] and "majority" not in out["rule_families"]["train"]
    assert out["fabric_families"]["geometric_low_dim"] == ["cycle5", "path5", "grid2x3"]
    assert out["fabric_families"]["low_diameter_non_geometric"] == ["star5", "complete5"]
    ds = out["discovery_summary"]
    assert ds["query_count"] == 10
    assert ds["persistent_correct"] == 10
    assert ds["generative_correct"] == 10
    assert ds["core_size_correct"] == 10
    assert ds["max_active_correct"] == 10
    assert ds["exact_all_metrics"] is True
    assert ds["mismatch_count"] == 0
    assert ds["by_rule"]["xor"]["count"] == 5 and ds["by_rule"]["majority"]["count"] == 5
    assert ds["by_fabric_class"]["geometric_low_dim"]["count"] == 6
    assert ds["by_fabric_class"]["low_diameter_non_geometric"]["count"] == 4
    rs = out["role_separation"]
    for flag in ("generator_writes_evaluation_labels_separately",
                 "observer_imports_no_generator", "observer_reads_only_public",
                 "commitment_written_before_evaluator_reveal"):
        assert rs[flag] is True
    assert rs["observer_module"] == "lab_observer_discovery.py"
    assert set(rs["observer_module_imports"]).issubset({"__future__", "json", "pathlib", "typing"})
    # Public files contain transition tables only, no rule/fabric labels.
    pub = DATA / "lab_discovery" / "public"
    for name in ("train.json", "queries.json"):
        txt = (pub / name).read_text().lower()
        for leak in ("geometric_low_dim", "low_diameter_non_geometric", "xor", "majority", "star5", "complete5", "const0", "copy"):
            assert leak not in txt
        worlds = json.loads((pub / name).read_text())["worlds"]
        for w in worlds:
            assert set(w) == {"id", "n", "action_count", "initial_index", "states", "transitions"}
    # Predictions are committed before reveal.
    obs = DATA / "lab_discovery" / "observer"
    assert (obs / "commitment.json").exists() and (obs / "predictions.json").exists()
    preds = json.loads((obs / "predictions.json").read_text())["predictions"]
    hidden = json.loads((DATA / "lab_discovery" / "private" / "hidden.json").read_text())["rows"]
    assert {p["id"] for p in preds} == {h["id"] for h in hidden}
    for p in preds:
        h = next(x for x in hidden if x["id"] == p["id"])
        assert p["persistent_org"] == h["truth"]["persistent_org"]
        assert p["generative"] == h["truth"]["generative"]
        assert p["max_terminal_active"] == h["truth"]["max_terminal_active"]

def test_lane_e_scope_flags_and_source_review():
    raw = _raw()
    out = lane_e.build_lane()
    assert out == raw["lane_e"]
    assert out["all_physical_claims_unclaimed"] is True
    assert len(out["lifts"]) == 5
    expected_lifts = [
        "Lorentzian temporal order / relativity",
        "Shared geometry / common fabric",
        "Quantum information / operational reconstruction",
        "Gravity / reciprocal fabric response",
        "Biological / engineered sustained organization",
    ]
    assert [lift["lift"] for lift in out["lifts"]] == expected_lifts
    axiom_prefixes = ["A1", "B1", "C1", "D1", "E1"]
    for lift, prefix in zip(out["lifts"], axiom_prefixes):
        assert lift["claimed_this_stage"] is False
        assert lift["operational_premises"]
        assert lift["explicit_extra_axioms"]
        assert any(a.startswith(prefix) for a in lift["explicit_extra_axioms"])
        assert lift["claim_status"].strip()
        assert lift["why_not_claimed"].strip()
    assert "claimed_this_stage is false" in out["scope_rule"]
    assert out["source_review_artifact"] == "notes/necessary_fabric/stage1/prior_art/source_review.md"

    source_review = (ROOT / out["source_review_artifact"]).read_text()
    for url in (
        "https://arxiv.org/abs/1011.6451",
        "https://arxiv.org/abs/1206.0630",
        "https://arxiv.org/abs/gr-qc/0608043",
        "https://arxiv.org/abs/1903.11544",
    ):
        assert url in source_review
    lowered_review = source_review.lower()
    assert "no theorem number" in lowered_review
    assert "abstract/metadata" in lowered_review
    assert "full-text theorem" in lowered_review
    results = _results()
    assert results["summary"]["lift_scope"] == {
        "all_physical_claims_unclaimed": True,
        "lift_count": 5,
    }


def test_lane_f_adversarial_scope_and_disagreements():
    raw = _raw()
    out = lane_f.build_lane(
        raw["lane_a"], raw["lane_b"], raw["lane_c"], raw["lane_d"]
    )
    assert out == raw["lane_f"]
    attacks = {a["id"]: a for a in out["attacks"]}
    expected_ids = [
        "F1_static_noise_not_generativity",
        "F2_low_diameter_is_not_geometry_or_generativity",
        "F3_lane_B_policy_scope_attack",
        "F4_observable_behavior_does_not_identify_distance",
        "F5_resemblance_and_label_leakage_attack",
        "F6_external_internal_geometry_disagreement",
    ]
    assert list(attacks) == expected_ids
    assert out["anti_resemblance_note"].strip()
    assert len(out["preserved_disagreements"]) == 3
    assert len(out["refuted_or_scoped_claims"]) == 4

    f1 = attacks["F1_static_noise_not_generativity"]["evidence"]
    assert attacks["F1_static_noise_not_generativity"]["verdict"] == "refuted"
    assert f1["static"]["generative"] is False
    assert f1["noisy_non_generative"]["reachable_state_count"] == 2
    assert f1["noisy_non_generative"]["generative"] is False
    assert f1["reproductive_repair"]["generative"] is True

    f2 = attacks["F2_low_diameter_is_not_geometry_or_generativity"]["evidence"]
    assert f2["ring_diameter"] == 7 and f2["star_diameter"] == 2
    assert f2["ring_persistent_source_response"] == 12
    assert f2["star_persistent_source_response"] == 1
    assert f2["complete_family"]["diameter"] == 1
    assert f2["star_hub_source_base"] == [0, 1, 1, 1, 1, 1, 1, 1]

    f3 = attacks["F3_lane_B_policy_scope_attack"]["evidence"]
    assert f3["collapsed_damaged_equal"] is True
    assert f3["common_open_loop_repair_word_exists"] is False
    assert f3["labeled_repair"]["s0"]["repair_word"] == []
    assert f3["labeled_repair"]["s1"]["repair_word"] == ["set0"]

    f4 = attacks["F4_observable_behavior_does_not_identify_distance"]["evidence"]
    assert f4["bisimulation"]["equivalent"] is True
    assert f4["bisimulation"]["relation_size"] == 6
    assert f4["bisimulation"]["pulse_cost_direct"] == "1"
    assert f4["bisimulation"]["pulse_cost_relay"] == "2"
    assert f4["hidden_state_after_pulse"] == {"direct_h": 0, "relay_h": 1}

    f5 = attacks["F5_resemblance_and_label_leakage_attack"]["evidence"]
    assert f5["lab_accuracy"] == "1"
    assert f5["lab_query_count"] == 7
    assert f5["lab_confident_wrong"] == []
    assert f5["observer_reads_only_public"] is True
    assert f5["commitment_before_reveal"] is True

    f6 = attacks["F6_external_internal_geometry_disagreement"]["evidence"]
    assert f6["external_model_0_4"] == 4 and f6["internal_0_4"] == 1
    assert f6["restricted_external_observer_equivalent"] is True
    assert f6["full_interface_observer_equivalent"] is False
    assert f6["full_interface_witness_word"] == ["short_forward"]
    assert f6["ring_flag0"] == [0, 1, 2, 3, 4, 5, 6, 7]
    assert f6["ring_flag1"] == [0, 1, 2, 3, 1, 2, 3, 4]

    # Results summary carries the same scope flags and verdicts.
    results = _results()
    summary = results["summary"]
    assert summary["adversarial_attack_count"] == 6
    assert summary["adversarial_verdicts"] == {
        a["id"]: a["verdict"] for a in out["attacks"]
    }
    assert summary["lift_scope"]["all_physical_claims_unclaimed"] is True


def test_verifier_independent_and_tamper_contract():
    raw = _raw()
    results = _results()
    assert verifier.validate(raw, results, DATA) == []
    probes, categories = verifier.tamper_test(raw, results, DATA)
    assert probes >= 30
    assert len(categories) >= 8
    assert set(categories) == {
        "lane_a_persistence",
        "lane_b_observer",
        "lane_b_resource",
        "lane_b_theorem",
        "lane_c_discovery",
        "lane_c_lab",
        "lane_d_geometry",
        "lane_e_scope",
        "lane_f_adversarial",
        "results_consistency",
    }
    mutations = list(verifier._mutations())
    assert len(mutations) >= 30
    for cat, desc, fn in mutations:
        mutated_raw = copy.deepcopy(raw)
        mutated_results = copy.deepcopy(results)
        mutated_raw["__tamper__"] = True
        fn(mutated_raw, mutated_results)
        errors = verifier.validate(mutated_raw, mutated_results, DATA)
        assert errors, f"uncaught tamper {cat}: {desc}"

    # The verifier must stay independent of the operational/lane modules.
    tree = ast.parse((HERE / "verifier.py").read_text())
    imported = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            imported.append(node.module or "")
    forbidden = [
        name
        for name in imported
        if any(
            part in name
            for part in (
                "lane_",
                "core",
                "generator",
                "observer",
                "evaluator",
                "lab",
                "run_all",
                "visualize",
            )
        )
    ]
    assert forbidden == []


def test_lean_source_contract_static():
    lean = (HERE / "NecessaryFabricStage1.lean").read_text()
    clean = re.sub(r"/-.*?-/", "", lean, flags=re.S)
    clean = re.sub(r"--[^\n]*", "", clean)
    for token in ("sorry", "admit", "native_decide", "unsafe", "axiom"):
        assert not re.search(r"\b" + token + r"\b", clean), token
    declarations = [
        "LocalEvent",
        "LocalState",
        "applyEvent",
        "runLocal",
        "output",
        "BehEq",
        "Distinguishable",
        "Restores",
        "recovery_preserves_distinct_damaged_states",
        "repair_restores_empty_continuation",
    ]
    for name in declarations:
        assert re.search(
            r"\b(?:def|structure|abbrev|theorem)\s+" + re.escape(name) + r"\b",
            clean,
        ), name
    theorem_map = (NOTES / "theorem_map.tsv").read_text()
    for name in (
        "recovery_preserves_distinct_damaged_states",
        "repair_restores_empty_continuation",
    ):
        assert name in theorem_map
