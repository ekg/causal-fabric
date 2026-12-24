"""Tests for lane ``round18_heterodox9`` (final adversarial completion audit).

Run: python3 -m pytest -q tests/test_round18_heterodox9.py
"""

import json
import os

from experiments.round18_heterodox9 import core

LANE_DIR = os.path.join(core.REPO_ROOT, "experiments", "round18_heterodox9")


def _load_results():
    return core.load_json(os.path.join(LANE_DIR, "data", "results.json"))


def test_static_hygiene_no_floats_no_sibling_imports():
    files = [os.path.join(LANE_DIR, n) for n in
             ("__init__.py", "core.py", "sections.py", "run_all.py")]
    assert core.static_hygiene(files) == []


def test_claim_schema_prefix_owner_round():
    header, rows = core.load_tsv(os.path.join(LANE_DIR, "claims.tsv"))
    assert header == core.CLAIMS_HEADER
    assert len(rows) == 12
    for r in rows:
        assert r["id"].startswith(core.PREFIX)
        assert r["owner"] == core.OWNER
        assert r["round"] == "18"
        assert r["status"] in ("proved", "independently reproduced", "conjectural", "refuted")


def test_manifest_hashes_and_results_float_free():
    manifest = core.load_json(os.path.join(LANE_DIR, "manifest.json"))
    res_path = os.path.join(LANE_DIR, "data", "results.json")
    assert core.sha256_file(res_path) == manifest["results_sha256"]
    assert os.path.getsize(res_path) == manifest["results_bytes"]
    assert manifest["claim_count"] == 12
    for rel, want in manifest["source_sha256"].items():
        path = core.root_path(rel)
        assert os.path.exists(path), rel
        assert core.sha256_file(path) == want
    text = open(res_path, "r", encoding="utf-8").read()

    def _reject(s):
        raise ValueError("float literal " + s)

    json.loads(text, parse_float=_reject)
    assert _load_results()["all_checks_passed"] is True


def test_snapshot_and_stale_scan():
    r = core.audit_snapshot_and_stale()
    assert r["ok"] is True
    assert r["claims_total"] == 5106
    assert r["root_claims_total"] == 5509  # historical snapshots preserved in docs
    assert r["r18_claims"] == 1096
    assert r["root_r18_claims"] == 1140
    assert r["r18_status_tally"] == {"proved": 791, "independently reproduced": 198,
                                     "conjectural": 75, "refuted": 32}
    assert r["r18_manifests"] == 82
    assert r["stale_hits"] == []
    assert r["repro_log"]["external_log_used"] is False


def test_manifests_hashes_schema_root():
    r = core.audit_manifests_hashes_schema()
    assert r["ok"] is True
    assert r["manifest_count"] == 82
    assert r["hashes_checked"] == 529
    assert r["hash_bad"] == []
    assert r["lane_claims_total"] == 1096
    assert r["root_missing"] == []
    assert r["root_text_mismatch"] == []
    assert r["bad_root_ids"] == [] and r["bad_root_owners"] == []


def test_heterodox8_remediation_and_history():
    r = core.audit_d01_d08_remediation()
    assert r["ok"] is True
    assert r["historical_ledger_preserved"] is True
    assert r["historical_discrepancy_count"] == 10
    assert r["historical_verdict_count"] == 18
    assert all(r["remediation_checks"].values())
    assert r["heterodox8_root_claim_parity"] is True


def test_refutation_consistency():
    r = core.audit_refutation_consistency()
    assert r["ok"] is True
    assert r["refuted_r18_count"] == 32
    assert r["heterodox8_refuted_verdict_count"] == 1
    assert r["heterodox8_refuted_verdicts_are_reporting_counts"] is True
    assert r["promoted_with_refuted_wording"] == []
    assert r["headline_status_bad"] == []


def test_independent_headline_certificates():
    r = core.audit_pauli_m2_344_coherent()
    assert r["ok"] is True
    assert r["pauli_lemma2_good"] == 3 and r["pauli_lemma2_cross_exceptions"] == 0
    assert r["wedderburn_det_P"] == -4
    assert r["m2_slice_rank_pattern"] == [0, 2, 4]
    assert r["m2_strassen7_coefficients_exact"] is True
    assert r["m344_contraction_nonzero_entries"] == 8
    assert r["m344_diag_constants"] == [1, 2, 2, 4, 8, 20, 35, 56]
    assert r["m344_max_abs_entry"] == 42
    assert r["coherent_targets_n1_to_n12"][:8] == [4, 13, 46, 163, 582, 2076, 7415, 26483]


def test_group_I8_ratio_and_modulus():
    r = core.audit_group_restriction_I8()
    assert r["ok"] is True
    assert r["I8_D4"] == 5160960
    assert r["I8_Q8"] == -15482880
    assert r["ctop_D4"] == -128 and r["ctop_Q8"] == 384
    assert r["ratio_I8_D4_over_I8_Q8"] == "-1/3"
    assert r["R8_ratio_equals_6561"] is True
    assert r["MOD_prime"] is True and r["MOD_mod_24"] == 1


def test_ca_memory_and_code_duality():
    r = core.audit_ca_and_code_duality()
    assert r["ok"] is True
    assert r["streaming_qmin_ECA"]["150"] == 4
    assert r["streaming_qmin_ECA"]["45"] == 4
    assert r["streaming_qmin_ECA"]["0"] == 1
    assert r["rule150_word_metric_ok"] is True
    assert r["ball_family_h1_k1_n5_inverse_ok"] is True
    assert r["code_duality_rows"][0]["cuts_checked"] == 256
    assert r["code_duality_rows"][1]["cuts_checked"] == 137
    assert all(row["lambda_mismatches"] == 0 for row in r["code_duality_rows"])


def test_manuscript_structure_and_verdict_discrepancy_ledgers():
    m = core.audit_manuscript_structure()
    assert m["ok"] is True
    assert m["proof_blocks"] >= 20
    assert m["proof_blocks_without_QED"] == 0
    assert m["bibliography_entries"] >= 30
    assert m["unqualified_overclaim_hits"] == []
    res = _load_results()
    assert res["verdict_tally"]["refuted"] == 0
    assert res["verdict_tally"]["open"] >= 1
    assert res["verdict_tally"]["confirmed"] >= 10
    assert res["discrepancy_tally"]["medium"] == 0
    assert len(res["discrepancy_register"]) == 6
    assert len(res["open_ledger"]) >= 5
    assert len(res["residual_risks"]) >= 3
