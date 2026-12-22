"""Tests for Round-11 lane C1 (`rule110-adv`)."""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path

from experiments.round11_adv import (
    collisions_adv,
    conservation_adv,
    core,
    ether_catalog,
    interfaces_adv,
    long_horizon_adv,
)

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round11_adv"
CLAIMS_HEADER = [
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
ALLOWED_STATUS = {
    "proved",
    "independently reproduced",
    "numerically supported",
    "conjectural",
    "refuted",
}


@lru_cache(maxsize=None)
def _results() -> dict:
    return json.loads((LANE / "data/results.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _artifacts() -> dict:
    return core.load_target_artifacts()


def test_manifest_hashes_and_schema():
    manifest = json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["lane"] == "round11-rule110-adv"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round11_adv.run_all"
    assert manifest["results_sha256"] == core.sha256_file(LANE / "data/results.json")
    assert manifest.get("missing_source_files") == []
    source = manifest["source_sha256"]
    assert "tests/test_round11_adv.py" in source
    for rel, want in source.items():
        path = ROOT / rel
        assert path.exists(), rel
        assert core.sha256_file(path) == want, rel


def test_claims_tsv_schema_and_owner():
    lines = (LANE / "claims.tsv").read_text(encoding="utf-8").splitlines()
    assert lines[0].split("\t") == CLAIMS_HEADER
    assert len(lines) >= 10
    ids = []
    for line in lines[1:]:
        cols = line.split("\t")
        assert len(cols) == 9, cols
        assert cols[2] in ALLOWED_STATUS, cols[2]
        assert cols[7] == "round11-rule110-adv"
        assert cols[8] == "11"
        ids.append(cols[0])
    assert len(ids) == len(set(ids))


def test_results_summary_has_no_mismatches_or_refutations():
    r = _results()
    assert r["lane"] == "round11-rule110-adv"
    assert r["summary"]["total_mismatches"] == 0
    assert r["summary"]["refutations"] == 0
    assert r["summary"]["target_artifacts_present"] == 9
    assert r["summary"]["all_target_manifests_match"] is True
    counts = r["file_field_crosscheck_counts"]
    for key, value in counts.items():
        if key.endswith("_mismatches") or key.endswith("_failures"):
            assert value == 0, key
    assert counts["collision_field_checks"] == 8479
    assert counts["species_catalog_field_checks"] == 730
    assert counts["interface_field_checks"] == 445
    assert counts["conservation_field_checks"] == 400
    assert r["summary"]["total_field_checks"] == 11250


def test_provenance_target_hashes_match_actual_bytes():
    r = _results()
    prov = r["provenance"]
    assert len(prov) == 9
    for lane, meta in prov.items():
        assert meta["present"] is True, lane
        assert meta["manifest_matches_actual"] is True, lane
        assert core.sha256_file(ROOT / meta["path"]) == meta["sha256"], lane


def test_ether_background_census_and_species_directly():
    cat = _artifacts()["data"]["rule110_catalog"]
    bg = ether_catalog.verify_ether_background(cat, _artifacts()["data"])
    assert bg["status"] == "replicated"
    assert bg["word"] == "00010011011111"
    assert bg["p"] == 14 and bg["s_raw"] == 10 and bg["temporal_period"] == 7
    assert bg["phase_formula_checks"] == 98 and bg["phase_formula_failures"] == 0
    assert bg["word_sha256"] == "3f5e5a5f98ac0abdd6cce0f53f338c24003e6126a49b3abc3cf07adfd9025479"

    census = ether_catalog.verify_ether_census(cat)
    assert census["status"] == "replicated"
    assert census["own_candidates"] == 4 and census["candidate_word_sets_equal"]

    species = ether_catalog.verify_species_catalog(cat)
    assert species["status"] == "replicated"
    assert species["species_checked"] == 12
    assert species["field_checks"] == 730
    assert species["field_mismatches"] == []

    scan = ether_catalog.discover_species_scan(cat)
    assert scan["status"] == "replicated"
    assert scan["own_scalars"]["seeds_tested"] == 7028
    assert scan["own_scalars"]["seeds_accepted"] == 194
    assert scan["own_scalars"]["species_count"] == 12
    assert scan["mismatches"] == []


def test_observation_selection_and_alternatives_from_results():
    r = _results()
    sel = r["ether_catalog"]["observation_selection"]
    assert sel["status"] == "replicated"
    assert sel["selected_word_match"] is True
    assert sel["own_selected_word"] == "00010011011111"
    assert sel["score_exact_match"] is True
    alt = r["ether_catalog"]["alternative_conventions"]
    assert alt["status"] == "replicated"
    assert alt["ether_phase_rotation"]["witness_rotation_failures"] == 0
    assert alt["reversed_bit_order"]["rule110_pure_shift_shifts"] == []
    assert alt["reversed_bit_order"]["rule124_pure_shift_shifts"] == [4]
    assert alt["shift_sign_convention"]["alt_shift_sign_raw_s"] == 4
    assert alt["shift_sign_convention"]["all_alt_congruences_hold"] is True


def test_interfaces_directly():
    cat = _artifacts()["data"]["rule110_catalog"]
    res = interfaces_adv.verify_interfaces(cat)
    assert res["status"] == "replicated"
    assert res["field_checks"] == 445
    assert res["field_mismatches"] == []
    assert res["natural_transition_checks"] == 44
    assert res["natural_transition_failures"] == 0
    by_id = {x["id"]: x for x in res["per_species"]}
    assert by_id["S01"]["reachable"] == 336
    assert by_id["S01"]["quotient_window"] == 336
    assert by_id["S01"]["quotient_edge"] == 295
    assert by_id["S08"]["reachable"] == 123851
    assert by_id["S08"]["quotient_window"] == 17693
    assert by_id["S08"]["quotient_edge"] == 13284
    assert by_id["S10"]["quotient_window"] == 99917


def test_collision_replay_and_free_flow_directly():
    coll = _artifacts()["data"]["collisions"]
    rep = collisions_adv.replay_all_collisions(coll)
    assert rep["status"] == "replicated"
    assert rep["total_entries_replayed"] == 585
    assert rep["total_mismatches"] == 0
    assert rep["summary_mismatches"] == []
    assert rep["datasets"]["rule110"]["outcome_counts"] == {
        "annihilation": 96,
        "emergent_resolved": 238,
        "non_colliding": 19,
        "unresolved": 210,
    }
    assert rep["datasets"]["rule110"]["scale_consistency"]["groups"] == 272
    assert rep["datasets"]["rule110"]["scale_consistency"]["onset_failures"] == 0
    ff = collisions_adv.free_flow_validation(
        coll, background_word=coll["rule110"]["collision_table"]["entries"][0]["background"]["words"][0]
    )
    assert ff["status"] == "replicated"
    assert ff["rule110_checks"] == 101
    assert ff["rule110_failures"] == 0
    assert ff["rule110_closure_failures"] == 0


def test_conservation_directly():
    art = _artifacts()["data"]
    res = conservation_adv.verify_conservation(art["collisions"], art["conserved"])
    assert res["status"] == "replicated"
    assert res["total_mismatches"] == 0
    r110 = res["datasets"]["rule110"]["linear_algebra"]
    assert r110["testable_entries"] == 353
    assert r110["count_system"]["own_rank"] == 7 and r110["count_system"]["own_nullity"] == 3
    assert r110["count_velocity_system"]["own_nullity"] == 0
    assert r110["count_system"]["own_basis"] == [
        [1, 0, 0, 0, 1, 0, 0, 0, 0, 0],
        [0, 1, 1, 0, 0, 1, 0, 0, 0, 0],
        [1, 1, -1, 1, 0, 0, -1, -1, -1, -1],
    ]
    assert res["microscopic_gf2"]["status"] == "replicated"
    assert res["microscopic_gf2"]["checks"] == 60
    assert res["microscopic_gf2"]["mismatches"] == []
    assert res["rule184_particle_number"]["ring_failures"] == 0
    assert res["rule184_particle_number"]["open_loss_formula_failures"] == 0
    assert res["rule184_particle_number"]["ring_states_checked"] == 8190
    assert res["local_additive_q_small_support"] == {
        "110": {"1": 0, "2": 0, "3": 0},
        "54": {"1": 0, "2": 0, "3": 0},
        "184": {"1": 1, "2": 1, "3": 1},
    }


def test_long_horizon_directly():
    art = _artifacts()["data"]
    res = long_horizon_adv.verify_long_horizon(art["rule110_long"], art["collisions"], art["rule110_catalog"])
    assert res["verdict"] == "replicated"
    assert res["total_mismatches"] == 0
    pred = res["prediction"]
    assert pred["rows_compared"] == 501
    assert pred["mismatch_count"] == 0
    assert pred["sequence_hashes_equal"] is True
    assert pred["direct_rows_sha256"] == "5331fad9d5e3aa5511cd7d154ac6341b55b805fa784752eeac8b92e878c0e737"
    assert [e["t_event"] for e in pred["events"]] == [72, 181, 288]
    assert [e["t_completion"] for e in pred["events"]] == [129, 238, 345]
    assert [e["entry_tag"] for e in pred["events"]] == ["R110-00235"] * 3
    assert pred["tail_min_anchor_distance"] == 1022
    assert pred["tail_support_disjoint"] is True
    assert pred["tail_base_state_matches"] is True
    assert pred["direct_recurrence_checks"] == 153 and pred["direct_recurrence_failures"] == 0
    assert pred["predicted_recurrence_checks"] == 153 and pred["predicted_recurrence_failures"] == 0
    assert pred["query_mismatches"] == []
    query_100k = [q for q in pred["query_records"] if q["t"] == 100000][0]
    assert query_100k["predicted_row_sha256"] == "711005a87fe418dfbf40e938caaafa6c1bb4674df843ab3936a00ceebe2cae22"
    assert res["scattering_table"]["status"] == "replicated"
    assert res["scattering_table"]["entries_checked"] == 24
    assert res["first_contact_uniqueness"]["checks"] == 96
    assert res["first_contact_uniqueness"]["unique_key"] is True
    attacks = res["attack_witnesses"]
    assert attacks["invalid_alignment_residue"]["first_mismatch_t"] == 1
    assert attacks["invalid_alignment_residue"]["invalid_t1_mismatch_cells"] == 5
    assert attacks["overlapping_initial_supports"]["first_mismatch_t"] == 1
    assert attacks["ring_boundary_not_multiple_of_p"]["background_step_vs_shift_diff_cells"] > 0
    assert attacks["catalogue_table_coverage_gap"]["outcomes"] == {"emergent_resolved": 56}


def test_simulator_crosscheck_and_verdict_ledger():
    r = _results()
    sx = r["simulator_crosscheck"]
    assert sx["status"] == "replicated"
    assert sx["reaction_table_crosscheck"]["own_entries"] == 556
    assert sx["reaction_table_crosscheck"]["own_sum_onsets"] == 23215
    assert sx["reaction_table_crosscheck"]["own_unresolved"] == 210
    assert sx["reaction_table_crosscheck"]["own_resolved"] == 346
    assert sx["reaction_table_crosscheck"]["own_max_required_lag"] == {
        "rule110": 80,
        "rule54": 1,
        "rule184_alternating": 0,
        "rule184_zero": 0,
    }
    assert sx["free_flow_rule110"]["mismatches"] == []
    ledger = r["verdict_ledger"]
    assert len(ledger) == 12
    assert all(x["verdict"].startswith("replicated") for x in ledger)
    assert not any("refut" in x["verdict"] for x in ledger)
    discrepancies = r["discrepancies_and_qualifications"]
    assert {d["id"] for d in discrepancies} == {"D1", "D2", "D3", "D4", "D5", "D6"}
