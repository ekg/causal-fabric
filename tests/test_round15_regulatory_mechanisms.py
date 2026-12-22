"""Tests for Round-15 lane B1 ``regulatory-mechanisms``.

Deterministic and exact: load the committed lane results/manifest, verify
hashes, spot-recompute primitive exact tables, and assert the declared
mechanism/intervention/aliasing certificates.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round15_regulatory_mechanisms import core
from experiments.round15_regulatory_mechanisms import experiments as ex

REPO = Path(__file__).resolve().parent.parent
BASE = REPO / "experiments" / "round15_regulatory_mechanisms"
RESULTS_PATH = BASE / "data" / "results.json"
MANIFEST_PATH = BASE / "manifest.json"
CLAIMS_PATH = BASE / "claims.tsv"


def _load():
    return json.loads(RESULTS_PATH.read_text())


def test_manifest_hashes_and_results_file():
    manifest = json.loads(MANIFEST_PATH.read_text())
    data = RESULTS_PATH.read_bytes()
    assert manifest["lane"] == "round15_regulatory_mechanisms"
    assert manifest["owner"] == "round15-regulatory-mechanisms"
    assert manifest["round"] == 15
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == hashlib.sha256(data).hexdigest()
    assert manifest["results_bytes"] == len(data)
    assert manifest["command"] == "python3 -m experiments.round15_regulatory_mechanisms.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round15_regulatory_mechanisms.py"
    assert manifest["missing_source_files"] == []
    for rel, sha in manifest["source_sha256"].items():
        p = REPO / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == sha, rel
    owned = {
        "experiments/round15_regulatory_mechanisms/__init__.py",
        "experiments/round15_regulatory_mechanisms/core.py",
        "experiments/round15_regulatory_mechanisms/experiments.py",
        "experiments/round15_regulatory_mechanisms/run_all.py",
        "experiments/round15_regulatory_mechanisms/notes.md",
        "experiments/round15_regulatory_mechanisms/claims.tsv",
        "tests/test_round15_regulatory_mechanisms.py",
    }
    assert set(manifest["source_sha256"]) == owned


def test_checks_summary_all_passed():
    data = _load()
    summary = data["checks_summary"]
    assert summary["failed"] == 0
    assert summary["total"] >= 50
    assert summary["failures"] == []
    assert all(c["passed"] for c in data["checks"])
    assert data["determinism"]["rerun_equal"] is True


def test_determinism_payload_hash():
    data = _load()
    recorded = data["determinism"]["payload_sha256_excluding_determinism"]
    copy = dict(data)
    copy.pop("determinism")
    assert core.sha256_ascii(core.canonical_json(copy)) == recorded


def test_rule54_background_and_stepper_exact():
    bg = core.background_verification(core.PRIMARY_N)
    assert bg["background_checks"] == 4
    assert bg["period_checks"] == 4
    assert bg["failures"] == []
    assert bg["pure_shift_applicable"] is False
    assert bg["pure_shift_s"] is None
    assert bg["F_of_1000"] == "1101"
    assert bg["spatial_period_p"] == 4 and bg["temporal_period_L"] == 4
    for rule in (54, 232, 184, 170, 204):
        res = core.ring_state_exhaustive_check(rule, [1, 2, 3])
        assert res["failures"] == []
        assert res["checks"] == 14


def test_rule54_catalog_and_hashes():
    cat = core.build_catalog()
    assert len(cat["records"]) == 11
    a4 = next(r for r in cat["records"] if r["order"] == 4)
    assert a4["cycle_rows_sha256"] == (
        "ae0636d7eb8879e6cbf55abfab4be14b9f49962f8cc72ad8b32387c3e8389d47"
    )
    assert a4["cycle_key_sha256"] == (
        "c9f37e71ba67815d8829bdd7922a50524232c738525a571ab0e2d27f738ac6b9"
    )
    assert a4["component_counts"] == [4, 4, 4, 4]
    assert a4["defect_counts"] == [4, 5, 4, 5]
    assert cat["refs"]["M"]["defect_cells_t0"] == [1, 2]
    assert cat["refs"]["P"]["defect_cells_t0"] == [2, 3]


def test_rule54_control_tables_and_readout():
    data = _load()
    ct = data["witness_mechanisms"]["r54_An_general_cycle_family"]["control_table"]
    safe = ct["safe_uptake"]
    assert safe["trials"] == 770
    assert safe["grew_to_next_order"] == 770
    assert safe["same_order_refusal"] == 0
    assert ct["all_anchor_uptake"]["trials"] == 160
    assert ct["all_anchor_uptake"]["phase_dependent_anchor_count"] == 4
    rep = ct["component_deletion_autonomous"]
    assert rep["deletions"] == 88
    assert rep["autonomously_restored"] == 18
    assert rep["interior_restored"] == 18
    assert rep["boundary_restored"] == 0
    a4 = ct["a4_component_resource_repair"]
    assert a4["total_trials"] == 466
    assert a4["total_framed_restored"] == 352
    assert a4["per_phase"]["0"] == {"trials": 118, "framed_restored": 118}
    assert a4["per_phase"]["1"] == {"trials": 115, "framed_restored": 58}
    assert a4["per_phase"]["3"] == {"trials": 115, "framed_restored": 58}
    chain = ct["growth_chain"]["class_sequence"]
    assert chain == ["A4", "A5", "A6", "A7", "A8", "A9", "A10", "A11", "A12"]
    suff = data["witness_mechanisms"]["r54_An_general_cycle_family"]["sensor"][
        "sufficiency"
    ]["cross_order_candidates"]
    assert suff["order_phase_component_index"]["alias_pairs"] == 0
    assert suff["phase_and_component_index"]["alias_pairs"] == 3
    assert suff["defect_count"]["alias_pairs"] == 104
    assert suff["component_count"]["alias_pairs"] == 159


def test_construct_rule_table_and_schedules():
    table = core.construct_rule_table()
    assert table["rule_table_sha256"] == (
        "3b78b8f706299b793c7418f68414be870fbb57574b14bacc7f7641432036d55c"
    )
    assert table["output_counts"] == {"0": 8015, "1": 4785, "2": 1792, "3": 1792}
    reduced = core.construct_reduced_control_table()
    assert reduced["category_alphabet_size"] == 18
    assert sum(reduced["category_counts"].values()) == 16384
    data = _load()
    con = data["witness_mechanisms"]["construct4_r3_thermostat"]
    assert con["control_table"]["local"]["raw_local_table"]["rule_table_sha256"] == table[
        "rule_table_sha256"
    ]
    outcomes = con["control_table"]["outcome_counts"]
    assert outcomes == {
        "REFUSAL_OR_STABLE_AT_SETPOINT": 3,
        "RESTORED_TO_SETPOINT": 7,
        "SHED_TO_SETPOINT": 6,
        "NOT_RESTORED": 5,
    }
    assert len(con["control_table"]["state_action_table"]) == 21
    sch = con["schedules"]
    assert sch["alternating_supply_T200"]["trajectory_sha256"] == (
        "3ae11a94befe17c5bc3fcac0d800ee407fc01445d402003e8598a2b25f5dc0ed"
    )
    assert sch["combined_supply_damage_T240"]["trajectory_sha256"] == (
        "e27174981f87f1a1e77c457e54567913fdf0d9020e8799e674f7f1fe564a5a18"
    )
    assert sch["combined_supply_damage_T240"]["transient_run4_witness"]["step"] == 116
    assert sch["periodic_damage_repair"]["trajectory_sha256"] == (
        "56ff978d7a908b3dc98b38cee620c37f80137e93ee01b1b80484a54ca8deed9f"
    )
    assert sch["periodic_damage_repair"]["ok_rounds"] == 12


def test_construct_mechanism_ablations_and_radius():
    data = _load()
    con = data["witness_mechanisms"]["construct4_r3_thermostat"]
    abl = {r["variant"]: r["passed"] for r in con["ablations"]}
    assert abl == {
        "full": 5,
        "no_refusal": 3,
        "no_repair": 4,
        "no_hole_fill": 4,
        "no_shedding": 4,
        "radius2": 2,
    }
    rd = con["radius_diagnostic"]
    assert rd["radius2_identical_window"] is True
    assert rd["radius3_window_differs"] is True
    assert rd["intact_window_radius2"] == [0, 0, 0, 3, 1, 1, 0]
    assert con["obstructions"]["double_delete_adjacent_leaves_single_S"]["none"][
        "final_target_class"
    ] is False


def test_causal_interventions_and_matched_aliases():
    data = _load()
    ci = data["causal_intervention_certificates"]
    for row in ci["rule54"]["rows"]:
        if row["intervention_class"] in (
            "internal_do",
            "external_resource_supply",
            "readout_gauge",
            "background_gauge",
        ):
            assert row["external_writes_after_initial"] == 0
            assert row["endogenous_dynamics"] is True
    for row in ci["construct"]["rows"]:
        if row["intervention_class"] in ("external_forcing", "external_actuator"):
            assert row["external_writes_after_initial"] >= 1
            assert row["endogenous_dynamics"] is False
        else:
            assert row["external_writes_after_initial"] == 0
            assert row["endogenous_dynamics"] is True
    rows54 = {r["name"]: r for r in ci["rule54"]["rows"]}
    assert rows54["do_internal_component_delete_interior_A5"]["autonomous_hit_steps"] == 4
    assert rows54["do_internal_component_delete_boundary_A5_no_supply"][
        "framed_aligned"
    ] is False
    assert rows54["do_readout_fixed_B0_A4_cycle"]["fixed_B0_defect_counts"] == [
        4,
        43,
        36,
        75,
    ]
    assert rows54["do_background_phase_shift_2_A4_cycle"][
        "background_shift2_component_counts"
    ] == [36, 36, 36, 36]
    assert rows54["do_readout_window_restriction_A4"]["readout_changes"] is True
    assert rows54["do_readout_window_restriction_A4"]["window_cells"] == [0, 8]
    assert rows54["do_temporal_origin_delay_0_7_A4"][
        "raw_key_and_aligned_readout_preserved"
    ] is True
    rows_c = {r["name"]: r for r in ci["construct"]["rows"]}
    assert rows_c["do_readout_window_restriction_construct"]["readout_changes"] is True
    al = data["external_controller_aliases"]
    a4 = al["rule54"]["a4_cycle_rule0_replay_alias"]
    assert a4["replayed_rows_identical"] is True
    assert a4["replayed_rows_sha256"] == a4["endogenous_rows_sha256"]
    assert a4["external_cell_writes"] > 0
    rep = al["rule54"]["a5_interior_repair_identity_replay_alias"]
    assert rep["replayed_rows_identical"] is True
    assert rep["external_cell_writes"] > 0
    con_aliases = al["construct"]["clocked_replay_aliases"]
    for name in (
        "intact_P_refusal",
        "boundary_P_repair",
        "interior_hole_fill",
        "overgrown_shedding",
        "isolated_fragment_death",
    ):
        rec = con_aliases[name]
        assert rec["replayed_rows_identical"] is True
        assert rec["external_cell_writes"] == 1
        assert rec["replayed_rows_sha256"] == rec["endogenous_rows_sha256"]
    alt = con_aliases["alternating_schedule_T200"]
    assert alt["replayed_rows_identical"] is True
    assert alt["replayed_rows_sha256"] == alt["endogenous_rows_sha256"]
    assert alt["external_cell_writes"] == 232


def test_event_driven_prediction_exact():
    data = _load()
    pred = data["event_driven_prediction"]
    assert pred["rule54_resource_closed_form"]["checks"] == 1280
    assert pred["rule54_resource_closed_form"]["failures"] == []
    assert pred["rule54_control_table_chain"]["matches_direct"] is True
    assert pred["construct_ballistic_closed_form"]["checks"] == 1008
    assert pred["construct_ballistic_closed_form"]["failures"] == []
    for name, rec in pred["construct_witness_event_prediction"].items():
        assert rec["predicted_rows_identical_to_direct"] is True, name
        assert rec["predicted_sha256"] == rec["direct_sha256"], name
        assert rec["sparse_window_evaluations"] < rec["direct_cell_evaluations"]
    alt = pred["construct_alternating_event_prediction"]
    assert alt["event_sparse"]["rows_identical_to_direct"] is True
    assert alt["event_sparse"]["checkpoints"] == 20
    assert alt["event_sparse"]["intact_checkpoints"] == 20
    assert alt["event_sparse"]["injections"] == 234
    assert alt["event_sparse_long"]["rows_identical_to_direct"] is True
    assert alt["event_sparse_long"]["checkpoints"] == 100
    assert alt["event_sparse_long"]["intact_checkpoints"] == 100
    assert alt["event_sparse_long"]["sparse_window_evaluations"] == 31001
    assert alt["event_sparse_long"]["direct_cell_evaluations"] == 48000
    assert alt["event_sparse_long"]["final_organization_intact"] is True


def test_panel_witnesses_exact():
    data = _load()
    p = data["witness_mechanisms"]["panel_witnesses"]
    assert p["rule232"]["local_identity"]["failures"] == []
    assert p["rule232"]["single_cell_healing_background_0"]["failures"] == []
    assert p["rule232"]["single_cell_healing_background_1"]["failures"] == []
    b0 = {
        r["initial_block_length"]: r["final_block_length"]
        for r in p["rule232"]["blocks_background_0"]
    }
    assert b0[1] == 0 and b0[2] == 2 and b0[3] == 3 and b0[4] == 4 and b0[8] == 8
    gaps = {
        r["gap_from_block_right_end"]: r["final_exactly_target_length_3"]
        for r in p["rule232"]["single_cell_injection_gap_table"]
    }
    assert gaps[0] is False and gaps[1] is False and gaps[2] is True
    r184 = p["rule184"]
    assert r184["local_identity"]["failures"] == []
    assert r184["ring_popcount_conservation"]["checks"] == 510
    assert r184["ring_popcount_conservation"]["failures"] == []
    assert r184["pure_shift_background_01"][
        "all_single_cell_flips_change_popcount"
    ] is True
    for rule in ("170", "204"):
        rec = p["rigid_rules"][rule]
        assert rec["local_identity"]["failures"] == []
        assert rec["stepper_exhaustive"]["checks"] == 510
        assert rec["stepper_exhaustive"]["failures"] == []


def test_cost_coordinates_and_classification_ledger():
    data = _load()
    costs = data["cost_coordinates"]
    assert costs["no_combined_score"] is True
    assert costs["construct4_r3"]["sensor"]["raw_local_window_bits"] == 14
    assert costs["construct4_r3"]["sensor"]["reduced_category_alphabet_size"] == 18
    assert costs["construct4_r3"]["memory"]["total_internal_state_bits"] == 3
    assert costs["r54_An"]["memory"]["total_internal_state_bits"] == 6
    assert costs["r54_An"]["clock"]["endogenous_clock_bits"] == 0
    assert costs["construct4_r3"]["external_alias_cost"]["external_cell_writes"] == 232
    ledger = {
        w["id"]: w["classification"]
        for w in data["classification_ledger"]["witnesses"]
    }
    assert ledger["r54_An_general_cycle_family"] == (
        "partial_dynamics_implemented_repair_plus_positive_recruitment_no_setpoint"
    )
    assert ledger["construct4_r3_thermostat"] == (
        "endogenous_thermostat_within_declared_non_eca_construct"
    )
    assert ledger["rule232_majority"] == (
        "partial_dynamics_implemented_single_cell_repair_no_setpoint"
    )
    assert ledger["rule184_conservation"] == "obstruction_conservation_no_mechanism"
    assert ledger["rule170_204_rigid"] == "persistent_only_rigid_no_mechanism"
    assert len(data["obstructions"]) == 9


def test_claims_tsv_schema_and_owner():
    lines = CLAIMS_PATH.read_text().splitlines()
    header = lines[0].split("\t")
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
    rows = lines[1:]
    assert 10 <= len(rows) <= 15
    ids = []
    for row in rows:
        cols = row.split("\t")
        assert len(cols) == 9, row[:60]
        assert cols[7] == "round15-regulatory-mechanisms"
        assert cols[8] == "15"
        assert not cols[0].startswith("r15")
        ids.append(cols[0])
    assert len(ids) == len(set(ids))


def test_prior_provenance_hashes():
    data = _load()
    files = data["prior_provenance"]["files"]
    assert len(files) == 7
    for rec in files:
        p = REPO / rec["path"]
        raw = p.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == rec["sha256"]
        assert len(raw) == rec["bytes"]


def test_local_rule_derivation_records_defect_windows():
    data = _load()
    mot = data["local_rule_derivations"]["rule54"]["resource_defect_motion"]
    assert mot["checks"] == 160
    assert mot["failures"] == []
    counts = {
        r["pattern"]: r["count"] for r in mot["defect_cell_local_window_counts"]
    }
    assert len(counts) == 6
    assert sum(counts.values()) == 320
