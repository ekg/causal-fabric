#!/usr/bin/env python3
"""Pytest checks for the Round-2 G4 causal realization complexity core."""
from __future__ import annotations

import sys
from fractions import Fraction
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
_REPO = HERE.parents[3]
if str(_REPO) not in sys.path:
    sys.path.insert(0, str(_REPO))

from experiments.spontaneous_organization.round2.g_information_tensor import g4_core as g4  # noqa: E402
from experiments.necessary_fabric.stage1 import core as stage1  # noqa: E402


def test_relay_family_same_behavior_different_pulse_cost():
    costs = []
    for k in range(0, 5):
        rec = g4.relay_family_record(k)
        assert rec["equivalent_all_words"] is True
        assert rec["direct_pulse_cost"] == 1
        assert rec["relay_pulse_cost"] == k + 1
        assert rec["direct_residual_index"] == rec["relay_residual_index"] == 4
        assert rec["direct_n_reachable"] == 4
        assert rec["relay_n_reachable"] == (4 if k == 0 else 6)
        assert rec["min_enabled_one_step_cost_direct"] == 1
        assert rec["min_enabled_one_step_cost_relay"] == 1
        costs.append(rec["relay_pulse_cost"])
    assert costs == [1, 2, 3, 4, 5]


def test_mapped_bisimulation_agrees_with_stage1_and_table_serialization():
    d = g4.direct_world(2)
    r = g4.relay_world(2)
    stage_bis = stage1.interface_bisimulation(
        d, d.initial, r, r.initial, read_sites=g4.RELAY_READ_SITES, actions=g4.RELAY_ACTIONS
    )
    mapped = g4.mapped_interface_bisimulation(
        d, d.initial, g4.RELAY_READ_SITES, r, r.initial, g4.RELAY_READ_SITES, g4.RELAY_ACTIONS
    )
    assert stage_bis.equivalent and mapped["equivalent"]
    assert stage_bis.relation_size == mapped["relation_size"]
    td = g4.export_transition_system(d, g4.RELAY_READ_SITES, g4.RELAY_ACTIONS)
    tr = g4.export_transition_system(r, g4.RELAY_READ_SITES, g4.RELAY_ACTIONS)
    assert g4.residual_index_from_table(td) == 4
    assert g4.residual_index_from_table(tr) == 4
    tb = g4.table_bisimulation(td, tr)
    assert tb["equivalent"] and tb["relation_size"] == mapped["relation_size"]


def test_hidden_padding_and_relabel_invariance():
    pad = g4.padding_record()
    assert pad["equivalent_all_words"]
    assert pad["inert_reachable_states"] == 4
    assert pad["toggled_reachable_states"] == 8
    assert pad["inert_residual_index"] == pad["toggled_residual_index"] == 4
    assert pad["pulse_cost_inert"] == pad["pulse_cost_toggled"] == 1

    rel = g4.relabel_record()
    assert rel["equivalent_all_words"]
    assert rel["original_residual_index"] == rel["relabeled_residual_index"] == 4
    assert rel["original_pulse_cost"] == rel["relabeled_pulse_cost"] == 1


def test_one_site_write_activation_lower_bound():
    for rec in g4.activation_records((2, 3, 4)):
        assert rec["constructed_events"] == rec["lower_bound"] == rec["k"]
        assert rec["tight"] is True
        assert rec["initial_observation"] == [0] * rec["k"]
        assert rec["final_observation"] == [1] * rec["k"]


def test_dependency_fan_in_lower_bound_and_parity_tightness():
    assert g4.dependency_lower_bound(2, 2) == 1
    assert g4.dependency_lower_bound(3, 2) == 2
    assert g4.dependency_lower_bound(6, 2) == 5
    assert g4.dependency_lower_bound(3, 3) == 1
    assert g4.dependency_lower_bound(6, 3) == 3
    for rec in g4.xor_records():
        assert rec["constructed_events"] == rec["lower_bound"] == g4.dependency_lower_bound(rec["d"], rec["r"])
        assert rec["tight"] and rec["all_inputs_verified"]
        assert rec["n_inputs_checked"] == 2 ** rec["d"]


def test_locality_radius_copy_worlds():
    recs, eq = g4.locality_records()
    by_name = {r["name"]: r for r in recs}
    assert by_name["path4"]["constructed_send_cost"] == 3
    assert by_name["star_leaf_leaf"]["constructed_send_cost"] == 2
    assert by_name["star_hub_leaf"]["constructed_send_cost"] == 1
    assert by_name["complete4"]["constructed_send_cost"] == 1
    assert by_name["path4_q2"]["constructed_send_cost"] == 2
    assert by_name["star_leaf_leaf_q2"]["constructed_send_cost"] == 1
    for r in recs:
        assert r["tight"] and r["constructed_send_cost"] == r["lower_bound"]
    assert by_name["star_leaf_leaf"]["topology"] == by_name["star_hub_leaf"]["topology"]
    assert all(v["equivalent"] for v in eq.values())


def test_code_tensor_blindness_pair_R4_P4():
    r4 = g4.code_record("R4_repetition", g4.CODE_WITNESSES["R4_repetition"])
    p4 = g4.code_record("P4_even_parity", g4.CODE_WITNESSES["P4_even_parity"])
    assert r4["all_cut_ranks"] == p4["all_cut_ranks"]
    assert all(v == 2 for v in r4["all_cut_ranks"].values())
    assert r4["mps_bond_profile"] == p4["mps_bond_profile"] == [2, 2, 2]
    assert r4["repair_events_general_r2"] == [1, 1, 1, 1]
    assert p4["repair_events_general_r2"] == [2, 2, 2, 2]
    assert r4["erasure_tolerance"] == 3 and p4["erasure_tolerance"] == 1
    assert r4["survival_p_half"] == {"numerator": 15, "denominator": 16}
    assert p4["survival_p_half"] == {"numerator": 5, "denominator": 16}
    assert r4["known_single_site_capacity"] == 2
    assert p4["known_single_site_capacity"] == 8
    assert r4["unknown_single_site_overwrite_capacity"] == 2
    assert p4["unknown_single_site_overwrite_capacity"] == 1


def test_same_repair_profile_different_capability():
    recs = {n: g4.code_record(n, g4.CODE_WITNESSES[n]) for n in
            ("R4_repetition", "A2", "B4")}
    assert all(r["repair_events_general_r2"] == [1, 1, 1, 1] for r in recs.values())
    caps = {(r["erasure_tolerance"], r["survival_p_half"]["numerator"],
             r["survival_p_half"]["denominator"], r["known_single_site_capacity"],
             r["unknown_single_site_overwrite_capacity"]) for r in recs.values()}
    assert len(caps) == 3
    assert recs["R4_repetition"]["size"] == recs["A2"]["size"] == 2
    assert recs["R4_repetition"]["erasure_tolerance"] == 3
    assert recs["A2"]["erasure_tolerance"] == 1


def test_rule_vocabulary_changes_repair_cost():
    c3 = g4.code_record("C3", g4.CODE_WITNESSES["C3"])
    b4 = g4.code_record("B4", g4.CODE_WITNESSES["B4"])
    assert c3["repair_events_general_r2"] == [1, 1, 1, 1]
    assert c3["repair_events_linear_r2"] == [2, 2, 2, 2]
    # B4's constant-zero coordinate is repairable in 1 event in both classes
    # because the linear pair-read class allows a site to be read twice (a^a=0).
    assert b4["repair_events_general_r2"] == [1, 1, 1, 1]
    assert b4["repair_events_linear_r2"] == [1, 1, 1, 1]


def test_repair_bfs_direct_witnesses():
    p4 = g4.CODE_WITNESSES["P4_even_parity"]
    c3 = g4.CODE_WITNESSES["C3"]
    assert g4.repair_events_general_r2(p4, 4, 0) == 2
    assert g4.repair_events_linear_r2(p4, 4, 0) == 2
    assert g4.repair_events_general_r2(c3, 4, 3) == 1
    assert g4.repair_events_linear_r2(c3, 4, 3) == 2
    assert g4.survival_probability(p4, 4, Fraction(1, 2)) == Fraction(5, 16)
    assert g4.survival_probability(g4.CODE_WITNESSES["R4_repetition"], 4, Fraction(1, 2)) == Fraction(15, 16)
