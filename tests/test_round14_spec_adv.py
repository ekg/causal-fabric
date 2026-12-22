"""Tests for Round-14 lane C2 (`spec-adv`) — specification, axiom and reconciliation audit."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

from experiments.round14_spec_adv import core

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round14_spec_adv"
RESULTS = json.loads((LANE / "data/results.json").read_text(encoding="utf-8"))
MANIFEST = json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))


def test_manifest_and_claims_schema():
    for key in (
        "lane",
        "results_file",
        "results_sha256",
        "results_bytes",
        "source_sha256",
        "command",
        "test_command",
        "parameters",
        "owner",
        "round",
    ):
        assert key in MANIFEST, key
    assert MANIFEST["lane"] == "round14_spec_adv"
    assert MANIFEST["owner"] == "round14-spec-adv"
    assert MANIFEST["round"] == 14
    assert MANIFEST["results_file"] == "data/results.json"
    assert MANIFEST["command"] == "python3 -m experiments.round14_spec_adv.run_all"
    results_path = LANE / "data/results.json"
    assert hashlib.sha256(results_path.read_bytes()).hexdigest() == MANIFEST["results_sha256"]
    assert results_path.stat().st_size == MANIFEST["results_bytes"]
    for rel, digest in MANIFEST["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, rel
    for required in (
        "experiments/round14_spec_adv/core.py",
        "experiments/round14_spec_adv/run_all.py",
        "experiments/round14_spec_adv/__init__.py",
        "experiments/round14_spec_adv/notes.md",
        "experiments/round14_spec_adv/claims.tsv",
        "tests/test_round14_spec_adv.py",
    ):
        assert required in MANIFEST["source_sha256"]
    rows = list(csv.reader((LANE / "claims.tsv").open(encoding="utf-8", newline=""), delimiter="\t"))
    assert rows[0] == core.CLAIMS_HEADER
    assert 12 <= len(rows) - 1 <= 18
    ids = []
    for row in rows[1:]:
        assert len(row) == 9
        assert all(field.strip() for field in row)
        assert row[2] in core.ALLOWED_STATUSES
        assert row[7] == "round14-spec-adv"
        assert row[8] == "14"
        assert not row[0].startswith("round14")
        ids.append(row[0])
    assert len(ids) == len(set(ids))


def test_schema_audit_and_hygiene():
    schema = RESULTS["schema"]
    assert schema["lanes_audited"] == core.LANE_DIRS
    assert schema["checks_total"] == 373
    assert schema["checks_failed"] == 0
    assert schema["contract_violations"] == []
    assert len(schema["hygiene_deviations"]) == 16
    kinds = schema["deviations_by_kind"]
    assert kinds["manifest_lane_underscore_vs_claims_owner_hyphen"] == 10
    assert kinds["manifest_missing_owner_key"] == 1
    assert kinds["manifest_missing_round_key"] == 2
    assert kinds["manifest_missing_test_command_key"] == 1
    assert kinds["claims_ids_carry_alpha_lane_prefix"] == 1
    assert kinds["cross_lane_duplicate_bare_claim_ids"] == 1
    assert schema["duplicate_bare_claim_ids_count"] == 15
    assert schema["source_audit"]["claims_rows"] == 30
    assert schema["source_audit"]["entries_count"] == 54
    assert schema["source_audit"]["findings_verdict_rows"] == 8
    lean = schema["lean"]
    assert lean["lean_file_exists"] is True
    assert lean["public_theorems"] == 40
    assert lean["private_theorems"] == 27
    assert all(v == 0 for v in lean["sorry_admit_axiom_tokens"].values())
    assert lean["claims_rows"] == 15
    assert lean["test_expected_count"] == 40
    assert lean["test_required_names_count"] == 40
    assert lean["test_names_match_source"] is True
    assert schema == core.audit_schema()


def test_convention_table_and_ledger():
    conv = RESULTS["conventions"]
    assert conv["checks_total"] == 142
    assert conv["checks_failed"] == 0
    assert conv["missing_anchors"] == []
    assert len(conv["table"]) == 10
    for lane_rows in conv["table"].values():
        assert set(lane_rows.keys()) == set(core.CONVENTION_FIELDS)
        for row in lane_rows.values():
            assert row["declared"] or row["not_applicable"], row
    witness_ids = [w["id"] for w in conv["witnesses"]]
    assert witness_ids == [f"W{i:02d}" for i in range(1, 13)]
    verdicts = {w["id"]: w["verdict"] for w in conv["witnesses"]}
    assert verdicts["W01"] == "consistent"
    assert verdicts["W03"] == "needs_qualification"
    assert verdicts["W05"] == "needs_qualification"
    assert verdicts["W06"] == "needs_qualification"
    assert verdicts["W07"] == "needs_qualification"
    assert verdicts["W08"] == "consistent_with_declared_scope"
    assert verdicts["W10"] == "needs_qualification"
    assert verdicts["W11"] == "needs_qualification"
    assert verdicts["W12"] == "consistent"
    ledger = RESULTS["verdict_ledger"]
    totals = RESULTS["totals"]
    assert len(ledger) == totals["ledger_entries"] == 30
    assert all(e["verdict"] in core.LEDGER_VERDICTS for e in ledger)
    counts = {v: sum(1 for e in ledger if e["verdict"] == v) for v in core.LEDGER_VERDICTS}
    assert counts == {
        "consistent": 17,
        "consistent_with_declared_scope": 5,
        "needs_qualification": 8,
        "conflict": 0,
    }
    assert counts["consistent"] == totals["ledger_consistent"]
    assert counts["consistent_with_declared_scope"] == totals["ledger_consistent_with_declared_scope"]
    assert counts["needs_qualification"] == totals["ledger_needs_qualification"]
    assert counts["conflict"] == totals["ledger_conflict"] == 0
    assert [e["id"] for e in ledger] == (
        [f"W{i:02d}" for i in range(1, 13)]
        + [f"AX{i:02d}" for i in range(1, 9)]
        + [f"RC{i:02d}" for i in range(1, 11)]
    )


def test_shift_and_background_census():
    c110 = core.pure_shift_classes(110, 14)
    c54_8 = core.pure_shift_classes(54, 8)
    c54_14 = core.pure_shift_classes(54, 14)
    c184_8 = core.pure_shift_classes(184, 8)
    c184_14 = core.pure_shift_classes(184, 14)
    assert len(c110) == 5
    assert any(
        c["word"] == "00010011011111"
        and c["p"] == 14
        and c["s"] == 10
        and c["signed_s"] == -4
        and c["L"] == 7
        for c in c110
    )
    assert len(c54_8) == 4 and len(c54_14) == 6
    assert any(
        c["word"] == "00010111" and c["p"] == 8 and c["s"] == 5 and c["signed_s"] == -3
        for c in c54_8
    )
    assert len(c184_8) == 33 and len(c184_14) == 353
    assert RESULTS["rederivation"]["RC01"]["own_census"]["rule110_p_le_14"] == 5
    assert RESULTS["rederivation"]["RC01"]["bench_census_arithmetic"] == {
        "words_tested_total": 389712,
        "phase_checks_total": 69513,
        "candidates_total": 5474,
        "rules": 12,
    }
    assert RESULTS["rederivation"]["RC01"]["panel_org_census_arithmetic"]["orbits_total"] == 5481
    assert RESULTS["rederivation"]["RC01"]["panel_org_census_arithmetic"]["states_enumerated_total"] == 425958


def test_rule54_reconstruction_and_phase():
    w = RESULTS["conventions"]["witnesses"]
    witness = {x["id"]: x["witness"] for x in w}
    assert witness["W04"]["phase_coordinate_equivalence_checks"] == 3256
    assert witness["W04"]["phase_coordinate_equivalence_failures"] == 0
    assert witness["W04"]["reconstructed_rule54_initial_row_sha256"] == (
        "8a09d02c6a12964593132c17f09ad3a3e363159f908a50ad8e4eb066d09358c6"
    )
    assert witness["W04"]["row_hash_matches_competitive_org_sustained_org_perturbation"] is True
    assert witness["W04"]["row_hash_matches_round12_cycle"] is True
    assert witness["W04"]["charges_from_reconstructed_row_right_minus_left_mod8"] == [4, 1, 1, 1, 1]
    assert witness["W04"]["charge_sum_mod8"] == 0
    assert witness["W04"]["bench_sustained_I1_I4_kinematics_match"] is True
    row = core._build_rule54_initial_row()
    assert core._ring_state_hash(row) == witness["W04"]["reconstructed_rule54_initial_row_sha256"]
    x = row
    for _ in range(250):
        x = core.step_ring_word(x, 54)
    assert core._ring_state_hash(x) == "9b6e6ef4268eb62be505992e1b605e4c8104391a93406d776eb733306c84751b"


def test_species_and_organization_reconciliation():
    w = {x["id"]: x["witness"] for x in RESULTS["conventions"]["witnesses"]}
    assert w["W05"]["a2_matches_round13_19_exactly"] is True
    assert w["W05"]["id_intersections"] == {"a2_a3": 0, "a2_bench": 0, "a3_bench": 0}
    assert w["W05"]["kinematic_tuple_class_q_d_width"]["all_equal"] is True
    assert w["W06"]["a2_rule54_pass_through_pair"]["outcome_class"] == "pass_through"
    assert w["W06"]["a2_rule54_resolved_reactive_reactions"] == 0
    assert w["W06"]["a2_rule54_organization_count"] == 0
    assert w["W06"]["a5_rule54_organizational_maintenance"] is True
    assert w["W06"]["a3_rule54_category"] == "dynamically_closed_no_maintenance"
    assert w["W06"]["b4_rule54_classification"] == "algebraic_only"
    assert w["W07"]["a3_b4_category_agreement_count"] == 11
    assert w["W07"]["a3_organizationally_self_maintaining_candidate_rules"] == []
    assert w["W10"]["b1_rule54_single_cell_outcome_counts_from_details"] == {
        "cap_no_cycle": 301,
        "other_cycle": 16,
        "restored_class": 1,
        "restored_exact": 2,
    }
    assert w["W10"]["b3_region"]["restored_count"] == 3
    assert w["W10"]["b3_region"]["initial_gauge"] == 1
    assert w["W11"]["a2_committed_organization_sizes"] == [9, 17, 18, 21]
    assert w["W11"]["a2_committed_minimal_core_sizes"] == [9, 17]
    assert w["W11"]["round13_rule110_species_total"] == 44
    assert w["W11"]["round13_elementary_seed"] == 19
    assert w["W11"]["round13_composite"] == 25
    assert w["W11"]["bench_species_total"] == 107
    assert RESULTS["rederivation"]["RC05"]["checks"] and all(c["ok"] for c in RESULTS["rederivation"]["RC05"]["checks"])


def test_truth_tables():
    a1 = core._recompute_a1_truth_table()
    b4 = core._recompute_b4_truth_table()
    assert a1["models_total"] == 128
    assert a1["ordered_pairs"] == 72
    assert a1["valid_count"] == 8
    assert a1["invalid_count"] == 64
    assert a1["matches_stored"] is True
    assert b4["models_total_unconstrained"] == 4096
    assert b4["models_after_axioms"] == 1728
    assert len(b4["atoms"]) == 21
    assert b4["ordered_pairs"] == 420
    assert b4["valid_count"] == 54
    assert b4["invalid_count"] == 366
    assert b4["matches_stored"] is True
    assert RESULTS["rederivation"]["RC02"]["checks"] and all(
        c["ok"] for c in RESULTS["rederivation"]["RC02"]["checks"]
    )


def test_axiom_scans_and_coverage():
    ax = RESULTS["axioms"]
    assert ax["checks_total"] == 15
    assert ax["checks_failed"] == 0
    assert ax["checks_failures"] == []
    bs = ax["bounded_scope_and_status"]
    assert bs["claims_total"] == 144
    assert bs["status_counts"] == {
        "conjectural": 3,
        "independently reproduced": 13,
        "proved": 117,
        "refuted": 11,
    }
    assert bs["disallowed_status_count"] == 0
    assert bs["asymptotic_term_hits"] > 0
    assert bs["asymptotic_unqualified_count"] == 0
    over = ax["prohibited_overclaim_scan"]
    assert over["claims_hit_count"] > 0 and over["claims_unqualified_count"] == 0
    assert over["notes_hit_count"] > 0 and over["notes_unqualified_count"] == 0
    nov = ax["novelty_audit"]
    assert nov["findings_table_verdict_rows"] == 8
    assert nov["all_findings_verdicts_partially_novel_at_most"] is True
    assert nov["safe_claim_present"] is True
    assert nov["lane_claims_strong_novelty_unqualified"] == []
    assert nov["lane_notes_strong_novelty_unqualified"] == []
    assert nov["source_audit_partially_novel_rows_ok"] is True
    assert nov["source_audit_broad_novelty_rows_refuted_ok"] is True
    cov = ax["b4_classification_coverage"]
    assert cov["model_count"] == 1728
    assert cov["unclassified_count"] == 144
    assert cov["category_counts"]["organizational_self_maintaining"] == 36
    assert cov["panel_records_all_classified"] is True
    assert ax["panel_and_witness_audit"]["panel_self_maintaining_contradiction_found"] is False
    assert ax["panel_and_witness_audit"]["rule232_in_any_declared_panel"] is False
    assert ax["discover_self_maintaining_audit"]["unqualified_automatic_discovery_claim_count"] == 0
    fam = ax["discover_self_maintaining_audit"]["organizational_claim_family_audit"]
    assert fam["claim_count"] == 105
    assert fam["missing_scope_marker"] == []


def test_hidden_lattice_and_sustained_org():
    info = core._audit_prediction_path()
    assert info["forbidden_lattice_calls_in_prediction_closure"] == []
    assert info["monkeypatch_forbids_ring_step_and_line_step_in_test"] is True
    assert info["cost_predictor_lattice_steps"] == 0
    rc07 = RESULTS["rederivation"]["RC07"]
    assert rc07["x0_sha256"] == "8a09d02c6a12964593132c17f09ad3a3e363159f908a50ad8e4eb066d09358c6"
    assert rc07["x250_sha256"] == "9b6e6ef4268eb62be505992e1b605e4c8104391a93406d776eb733306c84751b"
    assert rc07["own_recurrence_checks"] == 751
    assert rc07["own_recurrence_failures"] == 0
    assert rc07["cycle_class_distinct_rows"] == 80000
    assert rc07["y0_sha256"] == "c6380dcfca546a54b5d62c64ec54ffe10bc20e1f20d0ecb30ecddcaa6d3f0665"
    assert rc07["y250_sha256"] == "706bdba0a86c10e3d8efe4ff7fca8a311af55873d80958ccc22b0d05d0759d54"
    assert rc07["y250_equals_shift238_y0"] is True
    assert RESULTS["rederivation"]["RC07"]["checks"] and all(
        c["ok"] for c in RESULTS["rederivation"]["RC07"]["checks"]
    )


def test_reproduction_and_perturbation_rederivation():
    rc03 = RESULTS["rederivation"]["RC03"]
    assert rc03["own_scan"]["rules_scanned"] == 256
    assert rc03["own_scan"]["one_step_duplicating_rules"] == [
        18, 26, 50, 58, 82, 90, 114, 122, 146, 154, 178, 186, 210, 218, 242, 250
    ]
    assert rc03["own_scan"]["ever_exact_duplication_count"] == 56
    assert rc03["own_scan"]["multi_wave_count"] == 46
    assert rc03["own_scan"]["per_rule_events_equal_stored"] is True
    assert rc03["conservation"] == {
        "states_checked": 2046,
        "violations": {"170": 0, "184": 0, "204": 0},
    }
    assert rc03["counts"]["copy_competent_total"] == 29
    assert rc03["counts"]["heritable_edges_total"] == 50
    rc06 = RESULTS["rederivation"]["RC06"]
    assert rc06["panel_control_probes"] == 40
    assert rc06["damage_repair_ops_total"] == 112
    assert rc06["recruitment_cases_total"] == 42
    assert rc06["outcome_counts"]["r110_line_full"] == {
        "annihilated_to_background": 5,
        "restored_exact": 204,
        "spreading": 391,
    }
    assert rc06["outcome_counts"]["r54_single_cell"] == {
        "cap_no_cycle": 301,
        "other_cycle": 16,
        "restored_class": 1,
        "restored_exact": 2,
    }
    assert rc06["checks"] and all(c["ok"] for c in rc06["checks"])


def test_hash_provenance_and_lean():
    rc09 = RESULTS["rederivation"]["RC09"]
    assert rc09["missing_files"] == []
    assert rc09["hash_mismatches"] == []
    assert rc09["manifest_results_hashes_matching"] == 10
    assert rc09["prior_sources_match"] is True
    assert rc09["shared_constants_present_in_lanes"]["rule54_initial_row_sha256"] == [
        "round14_competitive_hunt",
        "round14_competitive_org",
        "round14_cybernetic",
        "round14_perturbation",
        "round14_reproduction",
        "round14_sustained_org",
    ]
    rc08 = RESULTS["rederivation"]["RC08"]
    assert rc08["public_theorems"] == 40
    assert rc08["private_theorems"] == 27
    assert rc08["test_names_match_source"] is True
    assert all(v == 0 for v in rc08["forbidden"].values())
    assert rc08["checks"] and all(c["ok"] for c in rc08["checks"])
    rc10 = RESULTS["rederivation"]["RC10"]
    assert rc10["ring_checks"] == 3060
    assert rc10["ring_failures"] == 0


def test_deterministic_rerun_matches_committed_results():
    recomputed = core.run_all()
    committed = json.loads(
        (LANE / "data/results.json").read_text(encoding="utf-8")
    )
    assert json.dumps(recomputed, sort_keys=True) == json.dumps(committed, sort_keys=True)
    totals = committed["totals"]
    assert totals["lanes_audited"] == 10
    assert totals["schema_checks_total"] == 373
    assert totals["schema_checks_failed"] == 0
    assert totals["convention_anchors_total"] == 142
    assert totals["convention_anchors_failed"] == 0
    assert totals["rederivation_checks_total"] == 79
    assert totals["rederivation_checks_failed"] == 0
