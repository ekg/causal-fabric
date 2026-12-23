"""Checker for the Round-17 Wave-2 lane ``spec_adv`` audit.

Run from the repository root:
    python3 -m pytest -q tests/test_round17_spec_adv.py

The tests import this lane's own ``core`` only; sibling lanes are parsed as
committed data (no sibling-lane imports).  They verify the committed audit
results/manifest integrity, schema/caps/convention/reconciliation/overclaim
findings, discrepancy ledger and deterministic reproduction of
``data/results.json``.
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round17_spec_adv import core

REPO_ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = REPO_ROOT / "experiments" / "round17_spec_adv"
CLAIMS_HEADER = [
    "id", "claim", "status", "evidence", "source", "assumptions",
    "strongest_objection", "owner", "round",
]
CANONICAL = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}


@pytest.fixture(scope="module")
def results():
    return core.build_results()


def test_manifest_matches_committed_results_and_sources():
    manifest = json.loads((LANE_DIR / "manifest.json").read_text(encoding="ascii"))
    results_path = LANE_DIR / "data" / "results.json"
    raw = results_path.read_bytes()
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == hashlib.sha256(raw).hexdigest()
    assert manifest["results_bytes"] == len(raw)
    assert manifest["lane"] == core.LANE
    assert manifest["owner"] == core.OWNER
    assert manifest["round"] == core.ROUND
    assert manifest["wave"] == 2
    assert manifest["missing_source_files"] == []
    required = {
        "experiments/round17_spec_adv/__init__.py",
        "experiments/round17_spec_adv/core.py",
        "experiments/round17_spec_adv/run_all.py",
        "experiments/round17_spec_adv/notes.md",
        "experiments/round17_spec_adv/claims.tsv",
        "tests/test_round17_spec_adv.py",
    }
    assert set(manifest["source_sha256"].keys()) == required
    for rel, digest in manifest["source_sha256"].items():
        assert hashlib.sha256((REPO_ROOT / rel).read_bytes()).hexdigest() == digest, rel
    assert manifest["check_count"] == len(json.loads(raw)["checks"]["items"])
    assert manifest["check_failures"] == 0


def test_claims_schema_exact9_and_owner_round():
    rows = list(csv.DictReader((LANE_DIR / "claims.tsv").open(encoding="utf-8"), delimiter="\t"))
    assert list(rows[0].keys()) == CLAIMS_HEADER
    assert len(rows) == 20
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids))
    assert all(r["owner"] == core.OWNER for r in rows)
    assert all(r["round"] == "17" for r in rows)
    assert all(r["status"] in CANONICAL for r in rows)
    assert all(all(str(r[c]).strip() for c in CLAIMS_HEADER) for r in rows)
    assert all(r["id"].isdigit() for r in rows)


def test_results_are_deterministic_and_match_committed_bytes(results):
    payload = json.dumps(results, sort_keys=True, indent=1, ensure_ascii=True) + "\n"
    committed = (LANE_DIR / "data" / "results.json").read_text(encoding="ascii")
    assert payload == committed
    assert results["checks"]["failed"] == 0
    assert results["checks"]["total"] >= 200


def test_schema_contract_hygiene_and_paths(results):
    schema = results["schema_integrity_audit"]
    assert schema["contract_violation_count"] == 0
    assert schema["contract_violations"] == []
    assert schema["missing_paths"] == []
    assert schema["sibling_import_violations"] == []
    assert schema["all_manifest_hashes_match"] is True
    assert schema["all_claims_headers_and_owners_ok"] is True
    assert len(schema["manifests"]) == 9
    assert len(schema["claims_files"]) == 10
    assert len(schema["hygiene_deviations"]) == 2
    assert schema["hygiene_deviation_items"] == 15
    types = {h["type"] for h in schema["hygiene_deviations"]}
    assert "manifest_lane_name_differs_from_directory" in types
    assert "missing_optional_manifest_metadata" in types
    assert schema["source_audit"]["files_exist"] is True
    assert schema["source_audit"]["claims_rows"] == 49
    assert schema["source_audit"]["source_entry_count"] == 46
    assert schema["source_audit"]["claim_reference_missing_in_sources_md"] == []
    assert schema["lean_inventory"]["round17_lean_present"] is True
    assert schema["lean_inventory"]["lakefile_mentions_Round17"] is True
    assert schema["lean_inventory"]["round17_lean_theorem_keyword_count"] == 43
    assert schema["lean_inventory"]["round17_lean_sorry_or_admit_count"] == 0
    assert schema["lean_inventory"]["round16_lean_present"] is True
    assert schema["lean_inventory"]["round16_lean_sorry_or_admit_count"] == 0
    assert schema["integrated_claims"]["r16_rows"] == 210
    assert schema["integrated_claims"]["r16_status_counts"] == {
        "proved": 161, "conjectural": 26, "independently reproduced": 14, "refuted": 9}
    assert results["summary"]["round17_verify_manifests_hash_total"] == 66


def test_provenance_stale_and_test_risk_recorded(results):
    schema = results["schema_integrity_audit"]
    stale = schema["provenance_stale"]
    assert len(stale) == 0
    lanes = sorted({x["lane"] for x in stale})
    assert lanes == []
    assert results["summary"]["provenance_stale_lane_count"] == 0
    assert results["summary"]["provenance_stale_entry_count"] == 0
    int01 = schema["integrity_findings"][0]
    assert int01["id"] == "INT-01" and int01["verdict"] == "consistent_with_declared_scope"
    assert "Post-repair stale entries: 0" in int01["note"]


def test_caps_audit_inverse_defect(results):
    caps = results["caps_audit"]
    assert caps["violation_count"] == 0
    assert len(caps["violations"]) == 0
    inv = caps["inverse_caps"]
    assert inv["manifest_caps"]["lp_max_constraints"] == 128
    assert inv["results_caps"]["lp_max_constraints"] == 128
    assert inv["manifest_caps"]["lp_max_variables"] == 8
    assert inv["manifest_caps"]["network_cut_bound_networks"] == 64
    assert inv["manifest_caps"]["network_vertices_max"] == 8
    assert inv["observed"]["lp_max_constraints"] == 127
    assert inv["observed"]["lp_max_edges"] == 7
    assert inv["observed"]["network_cut_bound_networks"] == 64
    assert inv["observed"]["max_vertices"] == 6
    assert len(caps["manifest_results_caps_mismatches"]) == 0


def test_convention_table_and_verdicts(results):
    table = results["convention_table"]
    assert len(table) == 14
    assert all(len(row["lane_assessments"]) == len(core.ALL_AUDIT_SUBJECTS) for row in table)
    assert results["convention_table_verdict_counts"] == {
        "consistent": 2, "consistent_with_declared_scope": 12,
        "needs_qualification": 0, "conflict": 0,
    }
    needs = [row["concept_id"] for row in table if row["verdict"] == "needs_qualification"]
    assert needs == []
    assert not [row for row in table if row["verdict"] == "conflict"]
    extras = results["convention_extras"]
    assert extras["symbol_collision"]["balanced_U_4_equals_Delta_4"] is False
    assert extras["symbol_collision"]["diagonal_U_d_little_CW"] is True
    assert extras["symbol_collision"]["cw_U_d_little_CW"] is True
    assert all(r["verdict"] == "consistent" for r in extras["modality_rows"])
    assert all(v == 0 for v in extras["float_literal_counts"].values())
    assert extras["adelic_proved_claims"] == []
    assert extras["bounded_promotion_candidates"] == []
    assert extras["ca_convention_checks"] == {"rule_ok": True, "leg_ok": True, "ring_ok": True}


def test_reconciliation_all_consistent_and_r01_r02(results):
    rec = results["independent_reconciliation"]
    assert rec["item_count"] == 11
    assert rec["status_counts"] == {"consistent": 11}
    items = {it["id"]: it for it in rec["items"]}
    assert all(it["mismatches"] == [] for it in rec["items"])
    r01 = items["R01"]["recomputed"]
    assert r01["2"]["U_normalized_spectrum"] == ["1/3", "2/3"]
    assert r01["3"]["U_normalized_spectrum"] == ["1/3", "1/3", "1/3"]
    assert all(r01[str(d)]["U_gram_diag"] == [str(d - 1)] + ["2"] * (d - 1) for d in range(2, 7))
    assert all(r01[str(d)]["B_U_equals_B_D"] is True for d in range(2, 7))
    r02 = items["R02"]["recomputed"]
    assert r02["threshold_first_positive"] == 25
    assert r02["g24"] == -459 and r02["g25"] == 73
    assert r02["entropy_factorisation"] == "4d^3-27(d-1)^2=(d-3)^2(4d-3)"
    assert r02["monotonicity_positive_ge_17"] is True
    assert r02["d2_exact"]["4d3"] == 32 and r02["d2_exact"]["27q2"] == 27


def test_reconciliation_r03_r04_conjecture_f_formulas(results):
    items = {it["id"]: it for it in results["independent_reconciliation"]["items"]}
    r03 = items["R03"]["recomputed"]
    assert r03["F1_support_points_checked"] == 49
    assert len(r03["triangles"]) == 6
    assert [t["half_perimeter"] for t in r03["triangles"]] == ["6", "15", "20", "16", "3", "4"]
    assert all(t["Z_equals_TT_plus_v"] and t["support_identity"] for t in r03["triangles"])
    assert len(r03["convex_union_cases"]) == 5 and all(c["ok"] for c in r03["convex_union_cases"])
    assert [r["W2_rectangle"] for r in r03["triangulation_rectangles"]] == ["7", "17", "23"]
    tet = r03["tetrahedron"]
    assert tet["distinct_difference_vectors"] == 13
    assert tet["exposed_face"] == [[0, 2, 2], [2, 0, 2], [2, 2, 0]]
    assert tet["centrally_symmetric"] is False
    assert tet["affinely_independent"] is True
    r04 = items["R04"]["recomputed"]
    assert r04["triangle_3_4_5_harmonics"] == {
        "C3": "18/25", "S3": "-24/25", "C5": "234/625", "S5": "88/625"}
    assert r04["f_eps_half_T"] == "159/25"
    assert r04["f_mu9_negT"] == "-12/25"
    assert r04["mu9_density_min"] == "-17/2"
    assert r04["atomic_nu_F_T"] == "3"
    assert all(r["is_support_function"] for r in r04["support_cone_hn"])
    assert all(not r["is_support_function"] for r in r04["support_cone_corrected_outside_witness"])
    assert "INSIDE the support-function cone" in r04["support_cone_witness_finding"]


def test_reconciliation_r05_balanced_symmetric(results):
    items = {it["id"]: it for it in results["independent_reconciliation"]["items"]}
    r05 = items["R05"]["recomputed"]
    assert r05["GHZ_3qubit_one_party_spectrum"] == ["1/2", "1/2"]
    assert r05["W_3qubit_one_party_spectrum"] == ["1/3", "2/3"]
    assert r05["weighted_GHZ_2_3_1_3_spectrum"] == ["1/3", "2/3"]
    assert r05["GHZ_W_spectra_differ"] is True
    assert r05["Delta4_M2_zero_layout"] == {
        "0": 0, "1": 0, "2": 0, "0,1": 12, "0,2": 12, "1,2": 12}
    assert r05["M2_slice_space_dim"] == 4
    assert r05["M2_slice_no_rank_one_samples"] is True
    assert r05["filtered_Delta3_charpoly"] == ["1", "-1", "47449/630436", "-5832/62570773"]
    assert all(v["flat"] and v["rank"] == 3 for v in r05["3qutrit_family_profiles_flat_rank3"]["Delta_3"].values())


def test_reconciliation_r06_r07_ca_and_prices(results):
    items = {it["id"]: it for it in results["independent_reconciliation"]["items"]}
    r06 = items["R06"]["recomputed"]
    assert r06["direct_CA_cut_checks"] == 484
    assert r06["spectral_cuts_total"] == 3248
    assert r06["spectral_cuts_gt_N"] == 1136
    assert r06["round16_half_cut_count"] == 3248
    assert [(r["N"], r["order_d"]) for r in r06["rule150_orders"]] == [(5, 3), (7, 7), (8, 4)]
    assert r06["reversible_rules"] == [15, 51, 85, 170, 204, 240]
    assert r06["port_regrouping"]["90"]["party"] == [2, 2, 2, 2, 2, 2]
    assert r06["port_regrouping"]["90"]["mixed"] == 3
    assert r06["port_regrouping"]["102"]["mixed"] == 2
    assert r06["port_regrouping"]["204"]["party"] == [0, 0, 0, 0, 0, 0]
    r07 = items["R07"]["recomputed"]
    assert r07["reversible_rows_checked"] == 54
    prices = {x["key"]: x["price"] for x in r07["price_table_N5"]}
    assert prices["rule204_N5_T1"] == 5 and prices["rule170_N5_T1"] == 13
    assert prices["rule240_N5_T1"] == 19 and prices["rule170_N5_T2"] == 23
    assert prices["rule240_N5_T2"] == 25


def test_reconciliation_r08_r09_r10_r11(results):
    items = {it["id"]: it for it in results["independent_reconciliation"]["items"]}
    r08 = items["R08"]["recomputed"]
    assert r08["u3_rank4_decomposition_ok"] is True
    assert r08["u3_isomorphism_Mtensor_D111_equals_2U3"] is True
    assert r08["u2_three_term_decomposition_ok"] is True
    assert r08["U2_border_rank_upper_polynomial_ok"] is True
    assert r08["u3_slice_space"]["slice_space_dim"] == 3
    r09 = items["R09"]["recomputed"]
    assert [x["rank_M"] for x in r09["structural_ranks"] if x["n"] in (3, 4, 5, 6)] == [3, 7, 15, 31]
    assert [x["kernel_dim"] for x in r09["structural_ranks"] if x["n"] in (3, 4, 5, 6)] == [1, 4, 11, 26]
    assert r09["n3_kernel_vector"] == [1, 1, 1, -2]
    assert r09["Farkas_ell_f0"] == "-8"
    rd = {x["name"]: x["defect"] for x in r09["reflection_defects"]}
    assert rd["tripod_contact_raw"] == "2/3"
    assert rd["tripod_contact_normalized_full1"] == "1/4"
    assert rd["delta_triple_indicator"] == "-2"
    r10 = items["R10"]["recomputed"]
    assert r10["code_profile_counts"]["4"] == {"codes": 67, "distinct_profiles": 18}
    assert r10["code_profile_counts"]["5"] == {"codes": 374, "distinct_profiles": 92}
    assert r10["graph_profile_counts"]["5"] == {"graphs": 1024, "distinct_profiles": 93}
    assert r10["code_flatten_rank_checks_n2_to_4"] == 1044
    assert r10["symplectic_cuts_identity"] == 31664
    r11 = items["R11"]["recomputed"]
    assert len(r11["threshold_rows_d2_to_30"]) == 29
    assert all(r["lower_below_PY"] for r in r11["threshold_rows_d2_to_30"])
    assert r11["d3_spectral_coincidence"] is True


def test_no_substitution_overclaim_priority_scans(results):
    ns = results["no_substitution_overclaim_priority_audit"]
    assert ns["prohibited_phrase_scan"]["unresolved_count"] == 0
    assert ns["unconditional_modality_scan"]["unresolved_count"] == 0
    assert ns["targeted_overclaim_scan"]["unresolved_count"] == 0
    assert ns["broad_novelty_scan"]["unresolved_count"] == 0
    assert ns["prohibited_phrase_scan"]["total_hits"] == 26
    assert ns["unconditional_modality_scan"]["total_hits"] >= 70
    assert ns["targeted_overclaim_scan"]["total_hits"] == 15
    assert ns["broad_novelty_scan"]["total_hits"] == 2
    assert len(ns["stale_conjecture_f_source_hits"]) == 0
    assert all(bool(v) for v in ns["priority_checks"].values())
    assert all(r["verdict"] == "consistent" for r in ns["tripod_omega_caveat_rows"])
    assert all(not row["bounded_as_asymptotic"] for row in ns["lane_assessment"])


def test_round16_correction_audit_and_source_priority(results):
    r16 = results["round16_correction_audit"]
    assert r16["status"] == "consistent"
    assert r16["correction_matrix_count"] == 27
    assert r16["correction_matrix_areas"] == {
        "d=25": 14, "functional": 5, "entropy": 4, "Conjecture F": 2,
        "higher_dim": 1, "spectral_realization": 1}
    assert all(r16["checks"].values())
    assert r16["r16_claim_count"] == 210
    assert r16["r16_status_counts"] == {
        "proved": 161, "conjectural": 26, "independently reproduced": 14, "refuted": 9}
    assert r16["r16_manifest_hash_count"] == 70
    assert r16["r16_manifest_hash_errors"] == []
    assert r16["stale_phrase_unresolved"] == []
    src = results["source_priority_audit"]
    assert src["verdict"] == "consistent_with_declared_scope"
    assert len(src["stale_conjecture_f_hits"]) == 0
    assert src["source_ref_ids_resolve"] is True
    assert src["cw_source_missing"] == []
    assert src["stabilizer_source_missing"] == []
    assert src["source_claims_rows"] == 49


def test_discrepancy_register_and_summary(results):
    disc = results["discrepancy_register"]
    assert len(disc) == 16
    by_id = {d["id"]: d for d in disc}
    assert by_id["D04"]["verdict"] == "consistent"
    assert by_id["D01"]["verdict"] == "consistent_with_declared_scope"
    assert by_id["D03"]["verdict"] == "consistent_with_declared_scope"
    assert by_id["D11"]["verdict"] == "consistent_with_declared_scope"
    ledger = results["verdict_ledger"]
    assert len(ledger) == 52
    assert set(e["domain"] for e in ledger) == {
        "convention_definition_field", "no_substitution_overclaim_priority",
        "independent_reconciliation", "schema_path_integrity",
    }
    counts = {v: sum(1 for e in ledger if e["verdict"] == v) for v in core.VERDICTS}
    assert counts == results["verdict_ledger_verdict_counts"]
    assert results["summary"]["ledger_count"] == 52
    assert results["summary"]["discrepancy_count"] == 16
    assert results["summary"]["contract_violation_count"] == 0
    assert results["summary"]["prohibited_phrase_unresolved_count"] == 0
    assert results["summary"]["unconditional_unresolved_count"] == 0
    assert results["summary"]["open_risks_count"] == 10
    assert len(results["open_risks"]) == 10
    assert results["checks"]["failed"] == 0
