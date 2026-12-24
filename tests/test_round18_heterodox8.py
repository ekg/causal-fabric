"""Tests for lane ``round18_heterodox8`` (independent adversarial audit lane).

Run: python3 -m pytest -q tests/test_round18_heterodox8.py
"""

import json
import os

from experiments.round18_heterodox8 import core, sections

LANE_DIR = os.path.join(core.REPO_ROOT, "experiments", "round18_heterodox8")
TEST_PATH = os.path.abspath(__file__)


def _load_results():
    return core.load_json(os.path.join(LANE_DIR, "data", "results.json"))


def test_static_hygiene_and_no_floats():
    files = [os.path.join(LANE_DIR, n) for n in
             ("__init__.py", "core.py", "sections.py", "run_all.py")]
    findings = core.static_hygiene(files)
    assert findings == []


def test_claim_schema_prefix_owner():
    header, rows = core.load_tsv(os.path.join(LANE_DIR, "claims.tsv"))
    assert header == core.CLAIMS_HEADER
    assert rows
    for r in rows:
        assert r["id"].startswith(core.PREFIX)
        assert r["owner"] == core.OWNER
        assert r["round"] == "18"


def test_manifest_hashes_and_results_float_free():
    manifest = core.load_json(os.path.join(LANE_DIR, "manifest.json"))
    res_path = os.path.join(LANE_DIR, "data", "results.json")
    assert core.sha256_file(res_path) == manifest["results_sha256"]
    assert os.path.getsize(res_path) == manifest["results_bytes"]
    for rel, want in manifest["source_sha256"].items():
        path = core.root_path(rel)
        if os.path.exists(path):
            assert core.sha256_file(path) == want
    text = open(res_path, "r", encoding="utf-8").read()

    def _reject(s):
        raise ValueError("float literal " + s)

    json.loads(text, parse_float=_reject)


def test_audited_lane_manifests_verify():
    out = core.audit_schema_and_manifests()
    assert out["ok"] is True
    assert set(out["lanes"].keys()) == set(core.TARGET_LANES)
    assert all(v["results_sha_ok"] and v["results_bytes_ok"] and not v["source_hash_bad"]
               for v in out["lanes"].values())
    assert out["finding_bare_numeric_ids"] == []


def test_mm_windows6_recomputation():
    out = core.audit_mm_windows6()
    assert out["ok"] is True
    assert out["catalogue_field_mismatches"] == []
    assert out["min_dim_one_formats_own"] == 91
    assert out["exact_count_own"] == 105
    assert out["ansatz_recompute"]["subsets"] == 6435
    assert out["ansatz_recompute"]["no_complete_directed_K4"] == 1710
    assert out["ansatz_recompute"]["equality_profile"] == 930
    assert out["ansatz_recompute"]["profile_with_k4"] == 210
    assert out["ansatz_recompute"]["profile_without_k4"] == 720
    assert out["strassen_m2_exact"] is True
    assert out["witness_all_clean"] is True
    assert out["rank47_caveat_present"] is True
    assert out["rank47_overclaim_present"] is False


def test_coherent_bounds5_recomputation():
    out = core.audit_coherent_bounds5()
    assert out["ok"] is True
    assert out["targets_own_n1_to_n12"][:4] == [4, 13, 46, 163]
    assert out["crossing_own"] == [3, 11, 45, 181, 724, 2896, 11585, 46341]
    assert out["dp_trivial_own"][0] == 2 and out["dp_pauli_own"][2] == 12
    assert out["slice_identity_own_m3_r4"] is True
    assert out["pair_class_recompute"]["m3_r4_N8"]["dim_ker_own"] == 4
    assert out["pair_class_recompute"]["m4_r5_N16"]["dim_ker_own"] == 11
    assert out["lemma_B0_grid_facts"]["matches"] is True
    assert out["orthogonality_cap_label_conflict"] is False
    assert out["historical_cap_label_conflict"] is True
    assert out["orthogonality_cap_remediated"] is True


def test_ca_nonlinear4_engine():
    # spot checks with the independent engine (full sweep lives in the runner)
    and_tt = core.rule_tt(1, lambda z0, z1: z0 & z1)
    assert core.profile_q(-2, -1, and_tt) == 3
    assert core.mealy_q(-2, -1, and_tt) == 3
    copy_tt = core.rule_tt(1, lambda z0, z1: z0)
    assert core.profile_q(-1, 0, copy_tt) == 2
    for W in range(1, 5):
        tt = core.rule_tt(W, lambda *z, W=W: z[W] ^ (1 if all(v == 1 for v in z[:W]) else 0))
        assert core.profile_q(0, W, tt) == W + 1
        assert core.profile_q(0, W, tt) == core.mealy_q(0, W, tt)
    # threshold majority of 3
    maj = core.symmetric_tt(2, [0, 0, 1, 1])
    assert core.profile_q(0, 2, maj) == 4
    out = core.audit_ca_nonlinear4()
    assert out["ok"] is True
    assert out["profile_vs_mealy_rules_checked"] == 65812
    assert out["profile_vs_mealy_mismatches"] == 0
    assert out["submultiplicativity_witness"] == {"q_f": 3, "q_g": 4, "q_fog": 8, "product": 12}
    assert [r["attain"] for r in out["symmetric_rows"]] == [6, 10, 16, 26, 42, 68]


def test_ca_higherdim_recomputation():
    assert core.layered_dp_min((1, 1)) == 6
    assert core.layered_dp_min((2, 1, 1)) == 11
    assert core.box_volume((1, 1, 1)) > core.axis_cost((1, 1, 1))
    out = core.audit_ca_higherdim()
    assert out["ok"] is True
    assert out["aut_counts_own"] == {"[2, 2, 2]": 168, "[2, 2, 4]": 192, "[2, 3, 3]": 48}
    assert out["units_at_222_involutions"] == 128
    assert out["subspace_duality_units_ok_at_N8"] == 128
    assert out["first_symmetric_non_involution_torus"]["sides"] == [2, 2, 5]
    assert out["torus_225"]["inverse_of_13"] == 19
    assert out["cuts_820_lambda_mismatches"] == 0
    assert out["volume_rows_checked"] == 399
    assert out["volume_tight_rows_own"] == 3
    assert out["nondecomposable_rows_own"] == 228


def test_group_restriction3_recomputation():
    assert core.is_probable_prime(41845579776097) is True
    assert core.is_probable_prime(41845579776099) is False
    out = core.audit_group_restriction3()
    assert out["ok"] is True
    assert out["mod_mod_24"] == 1
    assert out["bound_2_16fact_lt_mod"] is True
    assert out["same_order_pairs_own"] == 67
    assert out["ledger_separator_counts"] == {
        "I_d": 61, "LP_histogram": 55, "A_2_cut_ranks": 64,
        "determinant_factor_pattern": 54, "LP_cycle_products": 33}
    assert out["pairs_with_equal_block_multisets"] == 13
    assert out["n2_lp_count_mismatches"] == []
    assert out["ratio_pow8"] == 6561
    assert out["pt_rank_before_own"] == 4 and out["pt_rank_after_filter_own"] == 16


def test_spectral_no_go3_recomputation_and_count_error():
    out = core.audit_spectral_no_go3()
    assert out["ok"] is True
    assert out["cocycle_violations_total"] == 0
    assert out["matched_pairs_own"] == {
        "T_F2_2_triv/T_F2_2_pauli": True, "T_F2_2_triv/T_F2_2_alt": True,
        "T_F2_3_triv/T_F2_3_k1": True, "T_C4_triv/T_F2_2_triv": True}
    assert out["purity_own"] == {"T_F2_2_triv": "-11/8", "T_F2_3_triv": "-21/32"}
    assert out["three_party_gap"] == "1/2"
    assert out["I4_unit_values_own"] == [0, 0, 0, 24]
    assert out["I4_scaled_own"] == 48
    counts = out["weight_sandwich_counts"]
    assert counts["f23_blind"] + counts["f23_undecided"] == 4096
    assert counts["f23_undecided"] == 3120
    assert out["undecided_count_conflict"] is False
    assert out["historical_undecided_count_conflict"] is True
    assert out["claim04_fixed_3120"] is True


def test_root_integration_and_claims_text():
    out = sections.audit_claims_and_integration()
    assert out["ok"] is True
    assert out["root_claim_rows"] >= 5000
    for lane, rep in out["lanes"].items():
        assert rep["root_rows_found"] == rep["claim_rows"]
        assert rep["root_text_diff"] == []
        assert rep["overclaim_hits"] == []
    assert out["undecided_count_conflict"]["conflict"] is False
    assert out["undecided_count_conflict"]["remediated"] is True
    assert out["orthogonality_cap_conflict"]["conflict"] is False
    assert out["orthogonality_cap_conflict"]["remediated"] is True
    assert out["ca_nonlinear_rule_count_conflict"]["conflict"] is False
    assert out["ca_nonlinear_rule_count_conflict"]["remediated"] is True
    assert out["diagonal_grid_cap_conflict"]["conflict"] is False
    assert out["diagonal_grid_cap_conflict"]["remediated"] is True
    assert out["bare_numeric_ids"]["remediated_in_root"] is True
    assert out["bare_numeric_ids"]["remediated"] is True
    assert any(i[2] == "scope_qualifier_lost_in_root_status"
               for i in out["integration_issues"])
    assert out["remediation_verification"]["all_remediated_or_accepted"] is True


def test_verdict_ledger_and_discrepancy_register():
    verdicts = sections.verdict_ledger()
    discrepancies = sections.discrepancy_register()
    assert len(verdicts) == 18
    assert len(discrepancies) == 10
    tally = {}
    for v in verdicts:
        tally[v["verdict"]] = tally.get(v["verdict"], 0) + 1
    assert tally == {"confirmed": 11, "qualified": 5, "refuted": 1, "open": 1}
    refuted = [v for v in verdicts if v["verdict"] == "refuted"]
    assert len(refuted) == 1 and refuted[0]["target"] == "round18_spectral_no_go3"
    assert any(d["id"] == "D01" and d["severity"] == "medium" for d in discrepancies)
    assert len(sections.open_ledger()) >= 8
    assert len(sections.residual_risks()) >= 3


def test_committed_results_agree_with_runner():
    res = _load_results()
    assert res["all_checks_passed"] is True
    assert res["check_count"] == 11
    assert res["checks_passed"] == 11
    assert res["failed_checks"] == []
    assert res["checks"]["C09_spectral_no_go3_recomputation"]["ok"] is True
    assert res["lane"] == core.LANE
    assert res["owner"] == core.OWNER
    assert res["prefix"] == core.PREFIX
