"""Acceptance tests for Round-15 Stage-C lane C2 `spec-adv`.

Run from the repository root:
    python3 -m pytest -q tests/test_round15_spec_adv.py
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round15_spec_adv import core

REPO_ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = REPO_ROOT / "experiments" / "round15_spec_adv"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = REPO_ROOT / "tests" / "test_round15_spec_adv.py"
CANONICAL_STATUSES = {
    "proved",
    "independently reproduced",
    "numerically supported",
    "conjectural",
    "refuted",
}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture(scope="module")
def committed_results():
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def manifest():
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def recomputed():
    return core.build_results()


def test_claims_schema():
    with CLAIMS_PATH.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.reader(fh, delimiter="\t"))
    assert rows[0] == core.CLAIMS_HEADER
    body = rows[1:]
    assert 12 <= len(body) <= 18
    ids = [r[0] for r in body]
    assert len(ids) == len(set(ids))
    for row in body:
        assert len(row) == 9
        assert row[2] in CANONICAL_STATUSES
        assert row[7] == "round15-spec-adv"
        assert row[8] == "15"


def test_manifest_and_hashes(manifest):
    assert manifest["lane"] == "round15_spec_adv"
    assert manifest["owner"] == "round15-spec-adv"
    assert manifest["round"] == 15
    assert manifest["command"] == "python3 -m experiments.round15_spec_adv.run_all"
    assert manifest["test_command"] == (
        "python3 -m pytest -q tests/test_round15_spec_adv.py"
    )
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == _sha256(RESULTS_PATH)
    assert manifest["results_bytes"] == RESULTS_PATH.stat().st_size
    assert manifest["missing_source_files"] == []
    required = {
        "experiments/round15_spec_adv/__init__.py",
        "experiments/round15_spec_adv/core.py",
        "experiments/round15_spec_adv/run_all.py",
        "experiments/round15_spec_adv/notes.md",
        "experiments/round15_spec_adv/claims.tsv",
        "tests/test_round15_spec_adv.py",
    }
    assert set(manifest["source_sha256"]) == required
    for rel, expected in manifest["source_sha256"].items():
        assert _sha256(REPO_ROOT / rel) == expected, rel
    assert manifest["check_count"] == 30
    assert manifest["check_failures"] == 0
    assert manifest["claim_count"] == 17


def test_results_deterministic_and_checks(committed_results, recomputed):
    assert core.canonical_dumps(recomputed) == core.canonical_dumps(committed_results)
    checks = committed_results["checks"]
    assert checks["total"] == 30
    assert checks["failed"] == 0
    assert checks["failed_names"] == []
    summary = committed_results["summary"]
    assert summary["hard_conflict_count"] == 0
    assert summary["contract_violation_count"] == 1
    assert summary["prohibited_phrase_unresolved_count"] == 1
    assert summary["provenance_mismatch_count"] == 0


def test_truth_tables_and_requisite_variety(committed_results):
    tt = committed_results["independent_rederivation"]["truth_tables"]
    assert tt["A1"]["matches"] is True
    assert tt["A1"]["recomputed"] == {
        "models_total": 256,
        "admissible_models": 142,
        "inadmissible_models": 114,
        "all_predicates": 13,
        "base_atoms": 8,
        "derived_predicates": 5,
        "axioms": 3,
        "implication_count": 21,
        "non_implication_count": 135,
        "ordered_pairs": 156,
    }
    assert tt["B3"]["matches"] is True
    assert tt["B3"]["recomputed"] == {
        "assignments_total": 4096,
        "admissible_models": 1020,
        "inadmissible_models": 3076,
        "all_predicates": 18,
        "base_atoms": 12,
        "derived_predicates": 6,
        "axioms": 7,
        "valid_implication_count": 36,
        "non_implication_count": 270,
        "ordered_pairs": 306,
    }
    rv = committed_results["independent_rederivation"]["requisite_variety"]
    assert rv["verdict"] == "consistent"
    assert rv["A4_matches"] is True
    assert rv["B3_matches"] is True
    assert rv["recomputed_tau_histogram"] == {"1": 994, "2": 1792, "3": 138}
    totals = rv["recomputed_totals"]
    assert totals["tables"] == 5050
    assert totals["empty_admissible"] == 2126
    assert totals["regulator_tables"] == 2924
    assert totals["valid_policies_scanned"] == 22964
    assert totals["good_partitions_total"] == 25185
    assert totals["faithful_partitions_total"] == 5773
    assert totals["good_but_not_faithful_partitions"] == 19412
    assert totals["constant_regulator_good_tables"] == 994
    assert totals["pairwise_compatible_but_joint_empty"] == 66


def test_rule54_catalog_and_counts(committed_results):
    r54 = committed_results["independent_rederivation"]["rule54"]
    assert r54["verdict"] == "consistent"
    assert r54["background_checks"]["F_B_t_equals_B_t1"] is True
    assert r54["background_checks"]["B_t4_equals_B_t"] is True
    assert r54["background_checks"]["F_1000_is_rotation_of_1000"] is False
    assert len(r54["catalog_compare"]) == 11
    assert all(
        c["match_A2_baseline"]
        and c["match_A6_catalog"]
        and c["raw_key_matches_domain_seed_rep"]
        for c in r54["catalog_compare"]
    )
    a4 = next(c for c in r54["catalog_compare"] if c["order"] == 4)
    assert a4["rows_sha256_round14_rep"] == core.A4_ROWS_SHA
    assert a4["key_sha256"] == core.A4_KEY_SHA
    assert r54["odd_order_representative_difference_orders"] == [3, 5, 7, 9, 11]
    gc = r54["growth_configs"]
    assert gc["extended_catalog_orders_2_11_all_phases"]["trials"] == 1040
    assert gc["round14_catalog_orders_2_12_all_phases"]["trials"] == 1122
    assert gc["round14_catalog_orders_2_8_all_phases"]["trials"] == 770
    assert gc["round14_catalog_orders_2_6_phases_0_2"]["trials"] == 286
    assert gc["extended_catalog_orders_2_6_phases_0_2"]["trials"] == 290
    assert gc["round14_catalog_A4_all_phases"]["trials"] == 114
    assert gc["round14_catalog_orders_2_11_phase_0"]["trials"] == 255
    assert all(g["match"] for g in r54["growth_reported_comparisons"])
    rep = r54["repair"]
    assert rep["verdict"] == "consistent"
    assert rep["recomputed"]["success"] == 352
    assert rep["recomputed"]["trials"] == 466
    assert [(p["phase"], p["success"], p["trials"]) for p in rep["recomputed"]["phases"]] == [
        (0, 118, 118),
        (1, 58, 115),
        (2, 118, 118),
        (3, 58, 115),
    ]
    ds = r54["deletion_subset"]
    assert ds["round14_rep"]["interior_total"] == 6
    assert ds["round14_rep"]["interior_restored"] == 5
    assert ds["domain_seed_rep"]["interior_total"] == 6
    assert ds["domain_seed_rep"]["interior_restored"] == 6
    assert ds["B3_matches_round14_rep"] is True
    w = ds["witness_order5_phase2_component2"]
    assert w["round14_rep"]["component_cells"] == [4]
    assert w["round14_rep"]["restored"] is False
    assert w["domain_seed_rep"]["restored"] is True
    sc = r54["single_cell_map_A4_phase0"]
    assert sc["outcome_counts"] == {
        "A3": 4,
        "A4": 33,
        "A5": 4,
        "A6": 30,
        "A7": 1,
        "OTHER": 8,
    }
    assert sc["target_cells_in_defect_components"] == 0
    op = r54["overgrowth_prefix"]
    assert op["prefix_trials"] == 29
    assert op["prefix_all_match"] is True
    assert op["same_species_excess_k1_4_all_match"] is True


def test_construct_and_sustained(committed_results):
    con = committed_results["independent_rederivation"]["construct"]
    assert con["verdict"] == "consistent"
    assert con["rule_table"]["rule_table_sha256"] == core.CONSTRUCT_RULE_TABLE_SHA
    assert con["rule_table"]["output_counts"] == {
        "0": 8015,
        "1": 4785,
        "2": 1792,
        "3": 1792,
    }
    assert con["ablations_recomputed"] == {
        "full": 5,
        "no_refusal": 3,
        "no_repair": 4,
        "no_hole_fill": 4,
        "no_shedding": 4,
        "radius2": 2,
    }
    assert con["ablations_match_A6"] is True
    assert con["ablations_match_B1"] is True
    sus = con["sustained_T100000"]
    assert sus["verdict"] == "consistent"
    assert sus["base_block_sha256"] == core.CONSTRUCT_BASE_BLOCK_SHA
    assert sus["full_horizon_sha256"] == core.CONSTRUCT_FULL_HORIZON_SHA
    assert sus["X50_equals_X0"] is True
    assert sus["prefix_rows"] == 2501
    assert sus["prefix_mismatches"] == 0
    assert sus["full_horizon_rows"] == 100001
    assert sus["full_direct_vs_prediction_mismatches"] == 0
    assert sus["recurrence_checks"] == 99951
    assert sus["recurrence_failures"] == 0
    assert sus["spot_checks"] == 14
    assert sus["spot_matches"] == 14
    assert sus["target_rows_per_block"] == 17
    assert sus["active_transient_rows_per_block"] == 33
    assert sus["pre_event_target_checks"] == 9
    assert sus["event_recovery_checks"] == 9
    assert sus["target_rows_full"] == 34000
    assert sus["organization_intact_rows_full"] == 86000
    assert sus["max_s_run_full"] == 4
    assert sus["negative_control_no_resources_target_rows"] == 2
    assert sus["negative_control_no_resources_final_s_count"] == 1


def test_panel_and_provenance_reconciliation(committed_results):
    panel = committed_results["independent_rederivation"]["panel"]
    assert panel["A3_recomputed_rule_category_counts"] == {
        "non_regulating": 9,
        "persistent_only": 5,
        "unresolved/non_closure": 1,
    }
    assert panel["A3_counts_match"] is True
    assert panel["B3_stage_a_matches_A3_per_rule"] is True
    assert panel["A5_kind_counts"] == {
        "localized_cycle": 4,
        "spreading": 2,
        "unresolved_cap": 3,
        "vacuous_collapse": 3,
    }
    diff = panel["background_policy_differences_170_184"]
    assert diff["170"]["A3"]["p"] == 1 and diff["170"]["A5"]["p"] == 8
    assert diff["184"]["A3"]["p"] == 2 and diff["184"]["A5"]["p"] == 8
    prov = committed_results["independent_rederivation"]["provenance_hashes"]
    assert prov["verdict"] == "consistent"
    assert prov["mismatch_count"] == 0
    assert prov["A2_B2_repeated_supply_hashes_match"] is True
    shared = prov["shared_hash_occurrences"]
    assert shared["A4_cycle_rows_sha256"]["round15_rule54_thermostat"] >= 1
    assert shared["A4_cycle_rows_sha256"]["round15_cybernetic"] >= 1
    assert shared["construct_rule_table_sha256"]["round15_competitive_thermostat"] >= 1


def test_schema_manifest_provenance_and_lean(committed_results, recomputed):
    schema = committed_results["schema_integrity_audit"]
    assert all(m["verdict"] == "consistent" for m in schema["manifest_checks"])
    assert all(m["issues"] == [] for m in schema["manifest_checks"])
    for c in schema["claims_checks"]:
        assert c["header_ok"] is True
        assert c["bad_column_rows"] == []
        assert c["owner_bad_rows"] == []
        assert c["round_bad_rows"] == []
        assert c["ids_unique"] is True
    assert schema["total_claim_rows"] == 179
    assert len(schema["contract_violations"]) == 1
    cv = schema["contract_violations"][0]
    assert cv["file"] == "experiments/round15_regulatory_mechanisms/claims.tsv"
    assert len(cv["witness"]) == 8
    assert len(schema["hygiene_deviations"]) == 8
    lean = schema["lean_check"]
    assert lean["verdict"] == "consistent"
    assert lean["public_theorem_count"] == 44
    assert lean["private_theorem_count"] == 12
    assert lean["private_def_count"] == 2
    assert lean["sorry_token_count"] == 0
    assert lean["admit_token_count"] == 0
    assert lean["imports_mathlib"] is False
    assert lean["imports_std"] is False
    assert lean["imports_contextual"] is True
    assert lean["expected_theorem_count"] == 44
    assert lean["main_theorems_list_length"] == 44
    assert lean["qualified_public_names_match_test_list"] is True
    src = schema["source_ledger_check"]
    assert src["verdict"] == "consistent"
    assert src["unique_R15_ids"] == 66
    assert src["ledger_entries_sections"] == 66
    assert src["read_status_counts"] == {
        "Abstract": 14,
        "Direct": 26,
        "Metadata": 26,
    }
    assert src["claim_C01_mentions_66"] is True
    assert core.canonical_dumps(recomputed) == core.canonical_dumps(committed_results)


def test_overclaim_and_endogenous_audit(committed_results):
    oc = committed_results["overclaim_modality_audit"]
    assert oc["prohibited_phrase_occurrences_total"] == 126
    assert oc["prohibited_phrase_occurrences_in_disclaimer_context"] == 125
    assert len(oc["prohibited_phrase_unresolved"]) == 1
    flag = oc["prohibited_phrase_unresolved"][0]
    assert flag["file"] == "experiments/round15_minimal_conditions/claims.tsv"
    assert flag["claim_id"] == "17"
    assert flag["pattern"] == "first_thermostat"
    assert oc["prohibited_phrase_verdict"] == "needs_qualification"
    assert oc["proved_claim_count"] == 137
    assert oc["unqualified_universal_or_asymptotic_claims"] == []
    assert all(
        v["mentions_bounded_or_caps"] and v["mentions_limitations"]
        for v in oc["bounded_scope_notes"].values()
    )
    labels = oc["endogenous_exogenous_labels"]
    assert all(
        r["verdict"] in {"consistent", "consistent_with_declared_scope"}
        and r["hidden_lattice_stepping"] is False
        for r in labels
    )
    r54 = oc["rule54_overclaim_cross_check"]
    assert r54["verdict"] == "consistent"
    assert r54["positive_rule54_thermostat_claim_found"] is False
    assert len(r54["rule54_related_claims"]) == 27
    assert r54["results_witnesses"]["A3_declared_general_cycle_category"] == (
        "externally_controlled_only"
    )
    assert r54["results_witnesses"]["A5_overgrowth_resistant"] is False
    assert r54["results_witnesses"]["A6_safe_uptake_refusals"] == 0
    assert r54["results_witnesses"]["B3_rule54_category"] == "persistence_only"
    nov = oc["novelty_verdict_alignment"]
    assert nov["findings_contains_literal_priority_refuted"] is True
    assert nov["findings_contains_every_named_ingredient_prior"] is True
    assert nov["source_C05_status"] == "refuted"
    assert nov["no_lane_claims_literal_first_thermostat_priority"] is True


def test_convention_table_and_conflicts(committed_results):
    table = committed_results["conventions_declaration_table"]
    assert len(table) == 17
    verdicts: dict[str, int] = {}
    for entry in table:
        verdicts[entry["verdict"]] = verdicts.get(entry["verdict"], 0) + 1
    assert verdicts == {
        "consistent": 7,
        "consistent_with_declared_scope": 9,
        "needs_qualification": 1,
    }
    conflicts = committed_results["conflict_witnesses"]
    assert len(conflicts) == 20
    cverdicts: dict[str, int] = {}
    for c in conflicts:
        cverdicts[c["verdict"]] = cverdicts.get(c["verdict"], 0) + 1
    assert cverdicts == {
        "consistent": 4,
        "consistent_with_declared_scope": 9,
        "needs_qualification": 7,
    }
    by_id = {c["id"]: c for c in conflicts}
    assert by_id["CW-18"]["contract_violation"] is True
    assert "8 of 15 rows" in by_id["CW-18"]["witness"]
    assert by_id["CW-19"]["verdict"] == "needs_qualification"
    ledger = committed_results["verdict_ledger"]
    assert len(ledger) == 38
    assert all(e["verdict"] != "conflict" for e in ledger)
