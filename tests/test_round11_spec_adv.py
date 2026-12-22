"""Tests for the Round-11 `spec-adv` audit lane.

Run from the repo root:
    python3 -m pytest -q tests/test_round11_spec_adv.py

These tests do not re-run the full ~29 s ``run_all`` driver.  They verify the
committed results/manifest/claims, exercise the audit functions live, and
re-derive selected exact components (the heavy all-544 collision hash sweep
lives in ``run_all``).
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round11_spec_adv import core

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "experiments" / "round11_spec_adv"
RESULTS_PATH = BASE / "data" / "results.json"
MANIFEST_PATH = BASE / "manifest.json"


@pytest.fixture(scope="module")
def results():
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def lanes():
    return {
        spec["dir"]: json.loads(
            (ROOT / "experiments" / spec["dir"] / "data" / "results.json").read_text(
                encoding="utf-8"
            )
        )
        for spec in core.LANES
    }


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_manifest_and_owned_files_integrity():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == core.THIS_LANE
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == core.COMMAND
    assert manifest["results_sha256"] == _sha256(RESULTS_PATH)
    expected = {
        "experiments/round11_spec_adv/__init__.py",
        "experiments/round11_spec_adv/core.py",
        "experiments/round11_spec_adv/run_all.py",
        "experiments/round11_spec_adv/notes.md",
        "experiments/round11_spec_adv/claims.tsv",
        "tests/test_round11_spec_adv.py",
    }
    assert set(manifest["source_sha256"]) == expected
    for rel, digest in manifest["source_sha256"].items():
        assert _sha256(ROOT / rel) == digest, rel


def test_claims_file_schema():
    rows = list(csv.reader((BASE / "claims.tsv").open(encoding="utf-8"), delimiter="\t"))
    assert rows[0] == core.CLAIMS_HEADER
    body = rows[1:]
    assert len(body) >= 12
    assert all(len(r) == 9 for r in body)
    assert all(all(field.strip() for field in r) for r in body)
    ids = [r[0] for r in body]
    assert len(ids) == len(set(ids))
    assert all(i.startswith("SPECADV-") for i in ids)
    assert {r[2] for r in body} <= core.ALLOWED_STATUSES
    assert {r[7] for r in body} == {core.THIS_LANE}
    assert {r[8] for r in body} == {"11"}


def test_schema_audit_contract_clean_and_live_match(results):
    live = core.audit_schema()
    assert live["contract_violations"] == []
    assert live["additional_violations"] == []
    assert live["contract_checks"] == 252
    assert len(live["hygiene_deviations"]) == 11
    stored = results["sections"]["schema_compliance"]
    assert stored["contract_checks"] == live["contract_checks"]
    assert stored["contract_violations"] == []
    kinds = {d["kind"] for d in stored["hygiene_deviations"]}
    assert "manifest_lane_spelling" in kinds
    assert "owner_not_board_lane" in kinds
    assert "cross_lane_duplicate_claim_ids" in kinds
    assert "collision_accounting_field_type" in kinds
    assert "stale_stage_b_absence_note" in kinds
    assert results["totals"]["claims_rows_total"] == 118


def test_conventions_witnesses_and_gap(results):
    live = core.audit_conventions()
    assert len(live["witnesses"]) == 16
    assert live["witness_counts"] == {"consistent": 9, "needs_qualification": 7}
    assert live["missing_or_undeclared_fields"] == [
        "round11_collisions:ether_signed_shift",
        "round11_intrinsic_boundaries:ether_signed_shift",
        "round11_simulator:ether_signed_shift",
    ]
    assert len(live["convention_gaps"]) == 1
    gap = live["convention_gaps"][0]
    assert gap["field"] == "ether_signed_shift"
    assert gap["lanes"] == [
        "round11_collisions",
        "round11_intrinsic_boundaries",
        "round11_simulator",
    ]
    w = {item["id"]: item for item in live["witnesses"]}
    assert w["W05"]["verdict"] == "needs_qualification"
    assert w["W05"]["witness"]["object_discovery_Rule110_certificate"]["ether_velocity_raw"] == "-28/3"
    assert w["W05"]["witness"]["object_discovery_Rule110_certificate"]["ether_velocity_signed"] == "14/3"
    assert w["W05"]["witness"]["object_discovery_Rule110_certificate"]["residue_mod_p"] == 0
    assert w["W06"]["verdict"] == "needs_qualification"
    assert w["W06"]["witness"]["R110-S01_collisions"]["defect_width"] == 27
    assert w["W06"]["witness"]["catalog_S01"]["min_window_width_balanced"] == 7
    assert w["W08"]["witness"]["S01_catalog_balanced_increments"] == [1, 0, 1]
    assert w["W08"]["witness"]["S01_object_floor_schedule_increments"] == [0, 1, 1]
    assert w["W09"]["witness"]["rule110_all_discovered_species_phase_locked"] is True
    stored = results["sections"]["conventions"]
    assert stored["missing_or_undeclared_fields"] == live["missing_or_undeclared_fields"]
    assert stored["witness_counts"] == live["witness_counts"]


def test_axioms_overclaim_and_novelty_scan(results):
    live = core.audit_axioms()
    scan = live["overclaim_scan"]
    assert scan["candidate_overclaims"] == 2
    assert scan["adjudicated_overclaims"] == 0
    assert len(scan["adjudications"]) == 2
    assert live["round10_contamination_scan"]["physical_claim_hits"] == 0
    assert live["novelty_audit"]["positive_novelty_claims"] == []
    assert live["dangling_source_refs"] == []
    assert len(live["universal_proved_candidates"]) == 4
    assert all(
        a["adjudication"] == "not_an_overclaim"
        for a in live["universal_proved_adjudications"]
    )
    stored = results["sections"]["axioms"]
    assert stored["overclaim_scan"]["candidate_overclaims"] == scan["candidate_overclaims"]
    assert stored["novelty_audit"]["positive_novelty_claims"] == []


def test_rederivation_totals_and_key_values(results):
    rd = results["sections"]["rederivation"]
    assert rd["totals"]["failures"] == 0
    assert rd["totals"]["checks"] >= 3400
    for key, section in rd.items():
        if isinstance(section, dict):
            assert section.get("failures", 0) == 0, key
    assert rd["rule110_ether"]["checks"] == 7
    assert rd["rule110_ether"]["cycle_words_equal_across_lanes"] is True
    assert rd["rule110_ether"]["witness"]["s_signed"] == -4
    summary = rd["background_census"]["summary"]
    assert summary["p_max_16"]["110"] == {
        "classes": 26,
        "fixed": 1,
        "shift": 4,
        "general": 21,
    }
    assert summary["p_max_16"]["184"]["classes"] == 803
    assert summary["p_max_16"]["170"]["classes"] == 8800
    assert summary["p_max_16"]["204"]["classes"] == 8800
    assert summary["primitive_necklaces_p16"] == 8800
    assert summary["p_max_14_pure"]["110"] == 5
    assert rd["rule110_basin_ring14"]["basin"] == {
        "basin_size": 8442,
        "ring_states": 16384,
    }
    assert rd["catalog_species"]["species_verified"] == 12
    assert rd["catalog_species"]["checks"] == 180
    assert rd["collision_tables"]["checks"] == 2925
    assert rd["collision_tables"]["total_entries"] == 556
    assert rd["collision_tables"]["total_controls"] == 29
    rule110_coll = rd["collision_tables"]["per_dataset"]["rule110"]
    assert rule110_coll["entries"] == 544
    assert rule110_coll["controls"] == 19
    assert rule110_coll["hash_failures"] == 0
    assert rule110_coll["onset_failures"] == 0
    assert rule110_coll["outcome_counts"]["annihilation"] == 96
    assert rule110_coll["outcome_counts"]["emergent_resolved"] == 238
    assert rule110_coll["outcome_counts"]["unresolved"] == 210
    conserved = rd["conserved"]["linear_systems"]
    assert conserved["rule110"]["count_rank"] == 7
    assert conserved["rule110"]["count_nullity"] == 3
    assert conserved["rule110"]["count_velocity_nullity"] == 0
    assert conserved["rule184_alternating"]["count_nullity"] == 1
    assert conserved["rule184_alternating"]["count_velocity_nullity"] == 0
    assert conserved["rule54"]["count_velocity_nullity"] == 1
    sim = rd["simulator"]
    assert sim["reaction_totals"] == {
        "entries": 556,
        "resolved": 346,
        "unresolved": 210,
    }
    assert sim["config_hashes"] == {"checked": 10, "failures": 0}
    assert sim["event_outcomes"] == {"checked": 5, "failures": 0}
    assert sim["free_flow"] == {"checked": 2, "failures": 0}
    long_rd = rd["long_horizon"]
    assert long_rd["direct_verification_rows"] == 501
    assert long_rd["query_rows_checked"] == 5
    assert long_rd["query_mask_matches"] == 5
    assert long_rd["tail_recurrence_checks"] == 153
    assert long_rd["tail_recurrence_failures"] == 0
    assert long_rd["event_completions_checked"] == 3
    assert long_rd["scattering_table_entries_checked"] == 24
    assert long_rd["hypothetical_direct_cell_steps_full_T"] == 224000000
    assert rd["object_discovery"]["per_rule"]["110"]["spans"] == [4, 5, 7]
    assert rd["intrinsic_boundaries"]["c1_hull_widths"] == [4, 5, 7]
    assert rd["intrinsic_boundaries"]["c3_objective"] == {
        "checked": 36,
        "failures": 0,
    }
    assert rd["bench"]["rule90_spans"] == list(range(1, 32, 2))
    assert rd["bench"]["ring_vs_line"]["causal_interior_checks"] == 56
    assert rd["bench"]["ring_vs_line"]["first_difference"] == {
        "distance_to_seam": 0,
        "ring_cell": 0,
        "t": 8,
    }


def test_reconciliation_and_ledger_consistency(results):
    recon = results["sections"]["cross_lane"]
    assert len(recon["items"]) == 14
    assert recon["counts"] == {"consistent": 13, "needs_qualification": 1}
    item_map = {item["id"]: item for item in recon["items"]}
    assert item_map["R04"]["verdict"] == "needs_qualification"
    assert item_map["R04"]["independent"]["shape_cycle_mapping"]["R110-S06"] == ["S05"]
    assert item_map["R04"]["independent"]["unmatched_collision_species"] == [
        "R110-S01",
        "R110-S02",
    ]
    assert item_map["R09"]["verdict"] == "consistent"
    assert item_map["R11"]["verdict"] == "consistent"
    ledger = results["verdict_ledger"]
    assert len(ledger) == 36
    assert all(
        entry["verdict"] in {"consistent", "needs_qualification", "counterexample_found"}
        for entry in ledger
    )
    assert results["totals"]["ledger_verdicts"] == {
        "consistent": 12,
        "needs_qualification": 24,
    }
    assert results["totals"]["schema_contract_violations"] == 0
    assert results["totals"]["rederivation_failures"] == 0


def test_exact_primitives_and_small_algebra():
    assert core.rule_bit(110, 1, 1, 1) == 0
    assert core.rule_bit(110, 0, 0, 1) == 1
    assert core.rule_bit(184, 1, 0, 1) == 1
    for rule in (54, 110, 184):
        for n in (3, 4, 5):
            for x in range(1 << n):
                assert core.step_ring(x, n, rule) == core.step_ring_slow(x, n, rule)
    assert core.signed_representative(10, 14) == -4
    assert core.signed_representative(7, 14) == 7  # (-p/2, p/2]
    x = core.word_to_int("00010011011111", 14)
    assert core.step_ring(x, 14, 110) == core.shift_int(x, 10, 14)
    assert core.minimal_spatial_period_int(x, 14) == 14
    assert core.primitive_necklaces(16) == 8800
    assert core.circular_hull_width([96, 98, 99], 168) == 4
    basis, rank = core.fraction_nullspace([[1, 1, 0], [0, 1, 1]], 3)
    assert rank == 2 and len(basis) == 1
    assert core.in_fraction_span([1, -1, 1], basis)
    assert not core.in_fraction_span([1, 0, -1], basis)
    assert core.modular_rank([[2, 0], [0, 2]], 2, 2) == 0
    assert core.modular_rank([[2, 0], [0, 2]], 2, 3) == 2


def test_live_small_component_rederivations(lanes):
    obj = core._verify_object_discovery(lanes["round11_object_discovery"])
    assert obj["failures"] == 0
    cat = core._verify_catalog_species(lanes["round11_rule110_catalog"])
    assert cat["failures"] == 0 and cat["species_verified"] == 12
    cons = core._verify_conserved(
        lanes["round11_collisions"], lanes["round11_conserved"]
    )
    assert cons["failures"] == 0
    long_rd = core._verify_long_horizon(
        lanes["round11_rule110_long"], lanes["round11_collisions"]
    )
    assert long_rd["failures"] == 0
    intr = core._verify_intrinsic_boundaries(
        lanes["round11_intrinsic_boundaries"], lanes["round11_object_discovery"]
    )
    assert intr["failures"] == 0
    sim = core._verify_simulator(
        lanes["round11_simulator"], lanes["round11_collisions"]
    )
    assert sim["failures"] == 0


def test_rule110_census_small_cap_matches_vacuum_subset():
    classes = core.census_classes(110, 10)
    fixed = sum(1 for r in classes.values() if r["kind"] == "fixed_point")
    shift = sum(1 for r in classes.values() if r["kind"] == "shift_ether")
    general = sum(1 for r in classes.values() if r["kind"] == "general_temporal_cycle")
    assert fixed == 1
    assert shift >= 3
    assert any(r["word"] == "0111" and r["p"] == 4 for r in classes.values())
    assert any(r["word"] == "00101111" and r["p"] == 8 for r in classes.values())
    assert all(r["p"] <= 10 for r in classes.values())
    assert fixed + shift + general == len(classes)
