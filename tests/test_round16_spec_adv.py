"""Checker for the Round-16 Stage-C lane C2 ``spec-adv`` audit.

Run from the repository root:
    python3 -m pytest -q tests/test_round16_spec_adv.py

The tests import this lane's own ``core`` only; sibling lanes are parsed as
committed data (no sibling-lane imports).  They verify the committed audit
results/manifest integrity, the convention/no-substitution/reconciliation/
schema verdicts, the exact Fourier n=1 counterexample, and the deterministic
reproduction of ``data/results.json``.
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round16_spec_adv import core

REPO_ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = REPO_ROOT / "experiments" / "round16_spec_adv"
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
    assert manifest["missing_source_files"] == []
    required = {
        "experiments/round16_spec_adv/__init__.py",
        "experiments/round16_spec_adv/core.py",
        "experiments/round16_spec_adv/run_all.py",
        "experiments/round16_spec_adv/notes.md",
        "experiments/round16_spec_adv/claims.tsv",
        "tests/test_round16_spec_adv.py",
    }
    assert set(manifest["source_sha256"].keys()) == required
    for rel, digest in manifest["source_sha256"].items():
        assert hashlib.sha256((REPO_ROOT / rel).read_bytes()).hexdigest() == digest, rel
    assert manifest["check_failures"] == 0


def test_claims_schema():
    rows = list(csv.DictReader((LANE_DIR / "claims.tsv").open(encoding="utf-8"), delimiter="\t"))
    assert list(rows[0].keys()) == CLAIMS_HEADER
    assert 12 <= len(rows) <= 20
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids))
    assert all(r["owner"] == core.OWNER for r in rows)
    assert all(r["round"] == "16" for r in rows)
    assert all(r["status"] in CANONICAL for r in rows)
    assert all(all(str(r[c]).strip() for c in CLAIMS_HEADER) for r in rows)
    assert all(r["id"].isdigit() for r in rows)


def test_results_are_deterministic_and_match_committed_bytes(results):
    payload = json.dumps(results, sort_keys=True, indent=1, ensure_ascii=True) + "\n"
    committed = (LANE_DIR / "data" / "results.json").read_text(encoding="ascii")
    assert payload == committed
    assert results["checks"]["failed"] == 0
    assert results["checks"]["total"] >= 30


def test_convention_table_and_verdicts(results):
    table = results["convention_table"]
    assert len(table) == 14
    assert all(len(row["lane_assessments"]) == len(core.ALL_AUDIT_LANES) for row in table)
    for row in table:
        assert row["verdict"] in core.VERDICTS
        for a in row["lane_assessments"]:
            assert a["verdict"] in core.VERDICTS
    assert results["convention_table_verdict_counts"] == {
        "consistent_with_declared_scope": 14,
    }
    nq = [row["concept_id"] for row in table if row["verdict"] == "needs_qualification"]
    assert nq == []
    assert not [row for row in table if row["verdict"] == "conflict"]


def test_no_substitution_and_overclaim_audit(results):
    ns = results["no_substitution_overclaim_priority_audit"]
    assert ns["prohibited_phrase_scan"]["unresolved_count"] == 0
    assert ns["prohibited_phrase_scan"]["total_hits"] == 14
    assert ns["unconditional_modality_scan"]["unresolved_count"] == 0
    assert all(r["verdict"] == "consistent" for r in ns["tripod_omega_caveat_rows"])
    assert all(bool(v) for v in ns["priority_checks"].values())
    assert all(not row["bounded_as_asymptotic"] for row in ns["lane_assessment"])
    verdicts = {row["lane"]: row["verdict"] for row in ns["lane_assessment"]}
    assert verdicts[core.LEAN_SPEC["lane"]] == "consistent"
    assert verdicts["round16_separations"] == "consistent"
    assert verdicts["round16_inverse"] == "consistent_with_declared_scope"


def test_invariants_fourier_n1_repaired(results):
    items = {it["id"]: it for it in results["independent_reconciliation"]["items"]}
    r09 = items["R09"]
    assert r09["status"] == "consistent"
    assert r09["recomputed"]["counterexample_count"] == 0
    assert r09["recomputed"]["mismatches"] == []
    assert r09["recomputed"]["reported_repaired_n1"] is True
    assert r09["recomputed"]["reported_all_odd_zero"] is False
    assert r09["recomputed"]["recomputed_all_odd_zero"] is False
    assert r09["recomputed"]["consistent_on_even_and_odd_ge_3"] is True
    # even n=2 row remains 2/3; n=3 remains 0; original I_1=pi/2 is preserved
    rows = {r["n"]: r for r in r09["recomputed"]["computed_rows"]}
    assert rows[2]["value"] == "2/3"
    assert rows[3]["value"] == "0"
    assert rows[1]["symbolic"] == "pi/2"
    # R10 harmonics remain consistent and f_epsilon = 159/25
    r10 = items["R10"]
    assert r10["status"] == "consistent"
    assert r10["recomputed"]["f_epsilon_triangle"] == "159/25"
    assert r10["recomputed"]["triangle_harmonics"]["3"] == ["18/25", "-24/25"]


def test_reconciliation_core_values(results):
    rec = results["independent_reconciliation"]
    assert rec["item_count"] == 19
    assert rec["status_counts"] == {"consistent": 19}
    items = {it["id"]: it for it in rec["items"]}
    assert items["R01"]["status"] == "consistent"
    assert items["R01"]["recomputed"]["triangle_3_4_5"] == "6"
    assert items["R01"]["recomputed"]["rectangle_3x4"] == "7"
    assert items["R02"]["recomputed"]["D_star_111"] == "8/3"
    assert items["R03"]["recomputed"]["t1_tripod_gap_abs"] == "2/3"
    assert items["R03"]["recomputed"]["t1_tripod_gap_rule90_minus_rule102"] == "-2/3"
    r04 = {r["n"]: r for r in items["R04"]["recomputed"]}
    assert [r04[n]["rank_cut_map"] for n in (3, 4, 5, 6)] == [3, 7, 15, 31]
    assert [r04[n]["kernel_dim"] for n in (3, 4, 5, 6)] == [1, 4, 11, 26]
    assert [r04[n]["triple_relation_span_dim"] for n in (3, 4, 5, 6)] == [1, 4, 10, 20]
    r05 = items["R05"]["recomputed"]
    assert all(c["mismatches"] == 0 for c in r05["config_checks"])
    assert r05["triangle_coefficients"] == ["1", "3", "2"]
    assert r05["rectangle_coefficients"] == ["1", "2", "0", "1", "1", "1", "1"]
    assert items["R06"]["recomputed"]["max_mobius"]["vectors_checked"] == 343
    assert items["R07"]["recomputed"]["prices"] == {
        "Delta_ABCD(2)": "7", "EPR_AB_x_EPR_CD": "6", "EPR_AC_x_EPR_BD": "10"}
    assert items["R08"]["recomputed"]["prefix_ranks_direct_sum"] == [6, 6]
    assert items["R08"]["recomputed"]["two_to_C_direct_sum"] == 36
    assert items["R08"]["recomputed"]["mismatch"] is True
    assert items["R11"]["status"] == "consistent"
    assert items["R11"]["recomputed"]["flat_spectrum"]["all_ok"] is True
    assert items["R12"]["status"] == "consistent"
    assert items["R12"]["recomputed"]["Zi"]["inert_example_count"] == 1
    assert items["R12"]["recomputed"]["Zi"]["place_kinds_present"] == ["inert", "ramified", "split"]
    assert items["R13"]["status"] == "consistent"
    assert items["R14"]["status"] == "consistent"
    r15 = items["R15"]["recomputed"]
    assert r15["matrices"] == 7936
    assert r15["non_unit_snf_count"] == 0
    assert r15["matches_reported_histogram"] is True
    r16 = items["R16"]["recomputed"]
    assert r16["cuts_checked"] == 3248 and r16["mismatches_rank_Q"] == 0
    assert r16["flat_spectrum_checks"] == 328 and r16["flat_spectrum_mismatches"] == 0
    r17 = items["R17"]["recomputed"]
    assert r17["bfg"]["all_pass"] is True
    assert r17["locality"]["all_pass"] is True
    assert r17["field_separation"]["all_pass"] is True
    assert items["R18"]["recomputed"]["public_theorems"] == 45
    assert items["R18"]["recomputed"]["private_theorems"] == 11
    assert items["R19"]["status"] == "consistent"
    assert items["R19"]["recomputed"]["first_true_d"] == 25
    assert items["R19"]["recomputed"]["reported_upper_bound_certificate_first_d"] == 25
    assert items["R19"]["recomputed"]["separation_certificate"] == "ordinary_sum_upper_bound"
    assert items["R19"]["recomputed"]["certified_d_range"] == "d>=25"
    assert items["R19"]["recomputed"]["actual_price_threshold_status"] == "open"
    assert "d=3" in items["R19"]["recomputed"]["reported_open_range"]


def test_entropy_audit_round17_corrections(results):
    ent = results["entropy_audit"]
    assert ent["all_pass"] is True
    assert ent["no_one_bit_U2_claim_found_in_round16_text"] is True
    assert "U_2=(1/3,2/3)" in ent["corrected_d2_direction"]
    assert "0.918295834" in ent["corrected_d2_direction"]
    assert "27<32" in ent["corrected_d2_direction"]
    assert ent["H_Y_d_symbolic"] == "log2 d"
    assert ent["difference_sign_polynomial"] == "4 d^3 - 27 (d-1)^2 = (d-3)^2 (4d-3)"
    assert ent["preserved_Delta4_M2_entropies_bits"] == [2, 2, 2]
    assert ent["preserved_Y2_entropy_bits"] == 1


def test_schema_and_manifest_integrity(results):
    schema = results["schema_path_integrity_audit"]
    assert schema["missing_paths"] == []
    assert schema["sibling_import_violations"] == []
    assert schema["all_manifest_hashes_match"] is True
    assert schema["all_claims_headers_and_owners_ok"] is True
    assert len(schema["manifests"]) == 8
    assert all(m["all_ok"] for m in schema["manifests"])
    assert len(schema["claims_files"]) == 10
    # post-repair contract violations: none (source ledger statuses normalized)
    assert schema["contract_violations"] == []
    # hygiene deviations: 4 mnemonic prefix files
    assert len(schema["hygiene_deviations"]) == 4
    assert all(h["type"] == "mnemonic_lane_local_id_prefix" for h in schema["hygiene_deviations"])
    assert sum(h["count"] for h in schema["hygiene_deviations"]) == 81
    lean = schema["lean_inventory"]
    assert lean["public_theorems"] == 45
    assert lean["private_theorems"] == 11
    assert lean["sorry_count"] == 0 and lean["admit_count"] == 0
    assert lean["imports"] == ["Contextual"]
    assert lean["expected_theorem_count_in_test"] == 45


def test_ledger_and_summary(results):
    ledger = results["verdict_ledger"]
    assert len(ledger) == 50
    assert set(e["domain"] for e in ledger) == {
        "convention_definition_field", "no_substitution_overclaim_priority",
        "independent_reconciliation", "schema_path_integrity",
    }
    counts = {}
    for e in ledger:
        counts[e["verdict"]] = counts.get(e["verdict"], 0) + 1
    assert counts == {
        "consistent": 27, "consistent_with_declared_scope": 19,
        "needs_qualification": 4,
    }
    assert counts == results["verdict_ledger_verdict_counts"]
    summary = results["summary"]
    assert summary["reconciliation_counterexample_count"] == 0
    assert summary["counterexample_ids"] == []
    assert summary["contract_violation_count"] == 0
    assert summary["hygiene_deviation_count"] == 4
    assert summary["prohibited_phrase_unresolved_count"] == 0
    assert summary["unconditional_unresolved_count"] == 0
    assert summary["ledger_count"] == 50
