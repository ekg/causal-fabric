"""Tests for the Round-12 `spec-adv` audit lane.

Run from the repository root:
    python3 -m pytest -q tests/test_round12_spec_adv.py

The full ~13 s ``run_all`` driver is not re-run here.  Tests verify committed
results/manifest/claims, exercise the audit functions live, and independently
re-check selected exact primitives and one catalog/collision certificate.
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round12_spec_adv import core

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "experiments" / "round12_spec_adv"
RESULTS_PATH = BASE / "data" / "results.json"
MANIFEST_PATH = BASE / "manifest.json"


@pytest.fixture(scope="module")
def results():
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_manifest_and_owned_files_integrity():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == core.THIS_LANE
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == core.COMMAND
    assert manifest["deterministic"] is True
    assert manifest["results_sha256"] == _sha256(RESULTS_PATH)
    expected = {
        "experiments/round12_spec_adv/__init__.py",
        "experiments/round12_spec_adv/core.py",
        "experiments/round12_spec_adv/run_all.py",
        "experiments/round12_spec_adv/notes.md",
        "experiments/round12_spec_adv/claims.tsv",
        "tests/test_round12_spec_adv.py",
    }
    assert set(manifest["source_sha256"]) == expected
    for rel, digest in manifest["source_sha256"].items():
        assert _sha256(ROOT / rel) == digest, rel


def test_claims_file_schema():
    rows = list(csv.reader((BASE / "claims.tsv").open(encoding="utf-8"), delimiter="\t"))
    assert rows[0] == core.CLAIMS_HEADER
    body = rows[1:]
    assert len(body) == 17
    assert all(len(r) == 9 for r in body)
    assert all(all(field.strip() for field in r) for r in body)
    ids = [r[0] for r in body]
    assert len(ids) == len(set(ids))
    assert all(i.startswith("SPECADV-") for i in ids)
    assert {r[2] for r in body} <= core.ALLOWED_STATUSES
    assert {r[7] for r in body} == {core.THIS_LANE}
    assert {r[8] for r in body} == {"12"}


def test_schema_audit_live_matches_stored(results):
    live = core.audit_schema()
    assert live["contract_checks"] == 664
    assert live["contract_violations"] == [
        {
            "kind": "claims_status_label",
            "detail": "round12_cybernetic:CYB-05=refuted (naive claim); proved (one-generator exactness)",
        }
    ]
    assert live["additional_violations"] == []
    assert live["additional_checks"] == 561
    assert live["claims_rows_total"] == 93
    assert live["integrated_r12_rows"] == 132
    assert live["lean_public_theorems"] == 33
    kinds = {h["kind"] for h in live["hygiene_deviations"]}
    assert kinds == {
        "manifest_lane_vs_owner",
        "owner_not_board_lane",
        "cross_lane_duplicate_claim_ids",
        "stale_stage_a_absence_note",
    }
    assert len(live["hygiene_deviations"]) == 6
    stored = results["sections"]["schema_compliance"]
    assert stored["contract_checks"] == live["contract_checks"]
    assert stored["contract_violations"] == live["contract_violations"]
    assert stored["hygiene_deviations"] == live["hygiene_deviations"]
    assert stored["integrated_r12_prefix_counts"] == live["integrated_r12_prefix_counts"]


def test_conventions_live_witnesses_and_gaps(results):
    live = core.audit_conventions()
    assert len(live["witnesses"]) == 12
    assert live["witness_counts"] == {
        "consistent": 4,
        "consistent_with_declared_scope": 2,
        "needs_qualification": 6,
    }
    w = {item["id"]: item for item in live["witnesses"]}
    assert w["W01"]["verdict"] == "consistent"
    assert w["W03"]["verdict"] == "needs_qualification"
    assert w["W03"]["witness"]["raw_only_or_not_reported"] == [
        "round12_closure_model",
        "round12_conserved_bridge",
        "round12_cybernetic",
        "round12_hierarchy",
    ]
    assert w["W05"]["verdict"] == "consistent"
    assert w["W07"]["verdict"] == "needs_qualification"
    assert w["W08"]["witness"]["R54_N01"]["absent_from_A1_mapping"] is True
    assert w["W08"]["witness"]["R54_N01"]["hierarchy_reported_canonical_id"] == "R54-2bc507f9e5c7"
    assert w["W08"]["witness"]["R54_N01"]["panel_present"] is True
    assert w["W09"]["witness"]["panel_empty_domain_strong_rules"] == [45, 22, 170, 204]
    assert w["W10"]["witness"]["rule110_secondary_strict_width_increase"] is False
    assert w["W12"]["witness"]["float_numpy_scipy_random_hits"] == []
    assert len(live["declaration_gaps"]) == 9
    assert live["table"]["round12_bench"]["canonical_id_namespace"].startswith("bench extended")
    assert live["table"]["round12_sustained"]["causal_interface"].startswith("Rule-110 seven-domain")
    stored = results["sections"]["conventions"]
    assert stored["declaration_gaps"] == live["declaration_gaps"]
    assert stored["witness_counts"] == live["witness_counts"]


def test_axioms_overclaim_and_novelty_scan(results):
    live = core.audit_axioms()
    scan = live["bounded_claim_scan"]
    assert scan["scanned"] == 13
    assert scan["qualified"] == 10
    assert len(scan["candidates"]) == 3
    assert scan["adjudicated_overclaims"] == 0
    assert all(a["adjudication"] == "not_an_overclaim" for a in scan["adjudications"])
    assert live["round10_contamination_scan"]["positive_hits"] == []
    assert live["novelty_audit"]["positive_novelty_hits"] == []
    assert all(a["adjudication"] == "negated_non_claim" for a in live["novelty_audit"]["adjudications"])
    assert live["microscopic_conservation_claims"]
    assert all(c["has_scope_qualifier"] for c in live["microscopic_conservation_claims"])
    assert len(live["intrinsic_claims"]) >= 3
    assert live["modality_checks"]["panel_empty_domain_rules"] == [45, 22, 170, 204]
    assert "conjectural" in live["modality_checks"]["hierarchy_unbounded_status"]
    stored = results["sections"]["axioms"]
    assert stored["bounded_claim_scan"]["adjudicated_overclaims"] == 0
    assert stored["novelty_audit"]["positive_novelty_hits"] == []


def test_rederivation_stored_values(results):
    rd = results["sections"]["rederivation"]
    assert rd["failures"] == []
    assert rd["checks"] == 127
    assert all(x["ok"] for x in rd["catalog_species_verification"])
    assert len(rd["catalog_species_verification"]) == 12
    assert all(x["ok"] for x in rd["collision_species_verification"])
    assert len(rd["collision_species_verification"]) == 14
    assert len(rd["collision_table"]["replay_sample"]) == 7
    assert all(x["ok"] for x in rd["collision_table"]["replay_sample"])
    assert rd["collision_table"]["rule110_entries"] == 544
    assert rd["collision_table"]["rule110_outcome_counts"] == {
        "annihilation": 96,
        "emergent_resolved": 238,
        "unresolved": 210,
    }
    assert rd["collision_table"]["rule110_resolved_multi_outgoing"] == 0
    census = rd["backgrounds"]["pure_shift_census_p14"]
    assert census["110"] == {"words_tested": 32476, "pure_shift_hits": 36, "orbits": 5}
    assert census["54"]["orbits"] == 6
    assert census["184"]["orbits"] == 353
    ns = rd["rational_nullspaces"]
    assert (ns["rule110"]["equations"], ns["rule110"]["rank"], ns["rule110"]["nullity"]) == (353, 7, 3)
    assert (ns["rule110"]["moment_rank"], ns["rule110"]["moment_nullity"]) == (10, 0)
    assert (ns["rule54"]["rank"], ns["rule54"]["nullity"]) == (3, 1)
    assert (ns["rule184_alternating"]["rank"], ns["rule184_alternating"]["nullity"]) == (1, 1)
    assert (ns["rule184_zero"]["rank"], ns["rule184_zero"]["nullity"]) == (0, 1)
    assert ns["rule110"]["committed_basis_failures"] == 0
    ld = rd["local_additive_densities"]
    assert all(x["certified_exact"] for values in ld.values() for x in values)
    assert [x["nontrivial_dim"] for x in ld["184"]] == [1] * 8
    assert [x["nontrivial_dim"] for x in ld["54"]] == [0] * 8
    assert [x["nontrivial_dim"] for x in ld["110"]] == [0] * 8
    assert [x["nontrivial_dim"] for x in ld["170"]] == [1, 2, 4, 8, 16, 32]
    ids = rd["local_identities"]
    assert ids["rule184_local_identity_8_triples"] is True
    assert ids["rule170_continuity_8_triples"] is True
    assert ids["rule184_ring_states_checked"] == 8190
    assert ids["rule184_ring_all_states_P_conserved"] is True
    assert ids["rule184_open_P_equals_P_minus_last_bit"] is True
    assert ids["rule170_open_P_equals_P_minus_first_bit"] is True
    raw = rd["raw_spin_linear_invariants"]
    assert raw["mismatches_vs_claim03"] == []
    assert raw["state_enumerations"] == 65472


def test_reconciliation_stored_values(results):
    rc = results["sections"]["reconciliation"]
    assert rc["failures"] == []
    assert rc["checks"] == 32
    ids = rc["id_reconciliation"]
    assert ids["a1_mapping_rows"] == 23
    assert ids["hierarchy_mapping_rows"] == 23
    assert ids["id_sets_equal_a1_hierarchy"] is True
    assert ids["payload_mismatches"] == []
    assert ids["prefix_sha12_failures"] == []
    assert ids["a1_omitted_retained_r54_n01"] is True
    assert ids["r54_n01_canonical_id"] == "R54-2bc507f9e5c7"
    assert all(x["match"] is False for x in ids["sustained_alias_namespace"])
    rec2 = rc["rule110_closure_accounting"]["reconciled_round2"]
    assert rec2["hierarchy_found_key_counts_sum"] == 758
    assert rec2["hierarchy_foreign_key_count"] == 116
    assert rec2["hierarchy_combined"]["unresolved"] == 2098
    assert rc["panel_table"]["45"]["interaction_domain_empty"] is True
    assert rc["panel_table"]["54"]["primary"] == "weak_closure"
    assert rc["bench_table"]["54"]["status"] == "strong_closure"
    assert rc["bench_table"]["54"]["species_widths"] != {}
    assert rc["cybernetic_table"]["204"]["verdict"] == "strong_closure"
    assert rc["sausedo_conflict"]["conflict_detected"] is True
    assert rc["source_audit_novelty_verdict_count"] >= 7
    comps = rc["bench_composite_witnesses"]
    assert comps["54"]["composite_witnesses"]
    assert comps["184"]["composite_witnesses"]


def test_sustained_live_and_stored(results):
    live = core.audit_sustained()
    assert live["failures"] == []
    assert live["checks"] == 44
    assert live["rule54"]["ring_n"] == 48000
    assert live["rule54"]["event_count"] == 1
    assert live["rule54"]["collision_recurrent"] is False
    assert live["rule54"]["prelude_outgoing"] == ["L", "R", "R"]
    assert live["rule54"]["final_anchors_kinematic"] == {"L": [14032], "R": [33941, 33949]}
    assert live["rule54"]["spot_times"] == [1000, 5000, 10000]
    assert live["rule110"]["source_sha256_matches"] is True
    assert live["rule110"]["recurrence"] == {
        "period": 4,
        "displacement": -2,
        "checks": 5,
        "failures": 0,
    }
    assert live["rule110"]["events"] == 0
    assert live["rule110"]["collisions_per_period"] == 0
    assert live["rule110"]["sustained"] is True
    assert live["rule110"]["spot_times"] == [3000, 10000, 50000, 100000]
    assert "not achieved" in live["obstruction_summary"]["periodic_collision_schedule"]
    stored = results["sections"]["sustained"]
    assert stored["rule54"] == live["rule54"]
    assert stored["rule110"] == live["rule110"]


def test_ledger_counts_and_key_entries(results):
    ledger = results["sections"]["ledger"]
    assert ledger["total"] == 36
    assert ledger["counts"] == {
        "consistent": 20,
        "needs_qualification": 11,
        "consistent_with_hygiene": 1,
        "consistent_with_declared_scope": 2,
        "consistent_with_qualification": 1,
        "conflict": 1,
    }
    by_id = {e["id"]: e for e in ledger["entries"]}
    assert by_id["S02"]["verdict"] == "needs_qualification"
    assert by_id["RC05"]["verdict"] == "conflict"
    assert by_id["RC02"]["verdict"] == "needs_qualification"
    assert by_id["CV_W07"]["verdict"] == "needs_qualification"
    assert by_id["CV_W05"]["verdict"] == "consistent"
    assert by_id["AX05"]["verdict"] == "needs_qualification"


def test_independent_primitives_and_sample_certificates_live():
    # ECA / shift / reflection
    assert core.eca_bit(110, 0, 0, 1) == 1
    w = "00010011011111"
    assert core.int_to_word(core.step_ring(110, core.word_to_int(w), 14), 14) == core.shift_word(w, 10)
    assert core.shift_word(w, 10) == core.shift_word(w, -4)
    assert core.reflected_rule(110) == 124
    assert core.reflected_rule(54) == 54
    # one catalog species seed verification
    cat = core.load_json_path(core.ROUND11_CATALOG)
    s01 = [r for r in cat["catalogue"] if r["id"] == "S01"][0]
    assert core._verify_catalog_species(110, w, s01)["ok"] is True
    # local additive certificate spot checks k=1,2 for Rule 54 and Rule 184
    for rule, expected_nontriv in ((54, 0), (184, 1)):
        for k in (1, 2):
            rows = core._local_density_constraint_rows(rule, k)
            rk = core.rank_mod(rows, 2**k, 1000000007)
            triv = core._trivial_basis(k)
            triv_rank = core.rank_mod(triv, 2**k, 1000000007)
            extra = [core._particle_density_vec(k)] if rule == 184 else []
            extra_rank = core.rank_mod(triv + extra, 2**k, 1000000007) if extra else triv_rank
            lower = 2**k if rk == 0 else extra_rank
            assert rk == (2**k - lower)
            assert (2**k - rk - triv_rank) == expected_nontriv
    # raw-spin linear invariant spot checks
    for rule, n, p, expected_nullity in ((90, 3, 2, 2), (90, 4, 2, 0), (54, 4, 2, 2), (110, 4, 2, 0)):
        rows = [core._step_row(rule, x, n) for x in range(1 << n)]
        assert n - core.rank_mod(rows, n, p) == expected_nullity
    # one collision replay (R110-00001 emergent N01)
    rc = core.load_json_path(core.ROUND11_COLLISIONS)
    e = [x for x in rc["rule110"]["collision_table"]["entries"] if x["tag"] == "R110-00001"][0]
    sp = core._species_shapes_map(rc)
    res = core._check_replay(e, sp, 110)
    assert res["ok"] is True
    assert res["outgoing_emergent"] == "R110-N01"
    assert res["emergent_phase_matches"] == [1]
