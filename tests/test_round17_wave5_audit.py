"""Tests for the Round-17 Wave-5 independent audit lane `round17_wave5_audit`.

These tests touch only this lane's owned files and read sibling lanes as
committed JSON/TSV data (never as Python imports).
"""

from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round17_wave5_audit import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round17_wave5_audit"
RESULTS = LANE_DIR / "results.json"
MANIFEST = LANE_DIR / "manifest.json"


@pytest.fixture(scope="module")
def results():
    return json.loads(RESULTS.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def manifest():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_manifest_hashes_and_schema(manifest):
    assert manifest["lane"] == "round17_wave5_audit"
    assert manifest["prefix"] == "R17W5AUD-"
    assert manifest["audited_head"] == "00a13bd"
    assert manifest["results_sha256"] == _sha(RESULTS)
    assert manifest["results_bytes"] == RESULTS.stat().st_size
    assert manifest["check_failures"] == 0
    assert manifest["check_count"] == len(json.loads(RESULTS.read_text())["checks"]) >= 20
    assert manifest["audited_lanes"] == ["round17_exotic_regularized", "round17_interval_subrank"]
    assert manifest["claim_counts_audited"] == {
        "round17_exotic_regularized": 12, "round17_interval_subrank": 15}
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert _sha(p) == want, rel
    assert manifest["claims_sha256"] == _sha(LANE_DIR / "claims.tsv")
    assert manifest["notes_sha256"] == _sha(LANE_DIR / "notes.md")
    assert manifest["test_sha256"] == _sha(ROOT / "tests" / "test_round17_wave5_audit.py")


def test_own_claims_tsv_schema():
    text = (LANE_DIR / "claims.tsv").read_text(encoding="utf-8")
    lines = [ln for ln in text.splitlines() if ln.strip()]
    header = lines[0].split("\t")
    assert header == ["id", "claim", "status", "evidence", "source", "assumptions",
                      "strongest_objection", "owner", "round"]
    rows = [ln.split("\t") for ln in lines[1:]]
    assert len(rows) == 12
    assert [r[0] for r in rows] == ["R17W5AUD-%02d" % i for i in range(1, 13)]
    assert all(len(r) == 9 for r in rows)
    assert all(r[2] in core.ALLOWED_CLAIM_STATUSES for r in rows)
    assert all(r[7] == "round17-wave5-audit" and r[8] == "17" for r in rows)


def test_summary_and_checks(results):
    assert results["summary"]["check_failures"] == 0
    assert results["summary"]["ok"] is True
    assert results["summary"]["check_count"] == len(results["checks"]) >= 20
    assert all(c["passed"] for c in results["checks"])
    names = {c["name"] for c in results["checks"]}
    for expected in ("startup_web_search_recorded", "target_manifests_and_schema",
                     "exotic_S15_bracket", "exotic_pointwise_certificates",
                     "interval_box_restrictions", "interval_d4_q8_lu",
                     "critical_check_embedded_Q_tilde", "committed_cross_check",
                     "verdict_ledger_complete", "no_substitution_and_static"):
        assert expected in names


def test_sources_and_startup(results):
    assert results["startup_web_search"]["performed"] == "yes"
    assert results["startup_web_search"]["response_id"] == "my0f3vuv5iwmai"
    assert len(results["additional_searches"]) >= 1
    assert len(results["fetches"]) >= 3
    keys = {s["key"] for s in results["sources"]}
    for k in ("CVZ23", "BCFLN26", "VZ26", "SDW26", "ALP26", "AL26", "STR88",
              "STR69_WIN71_SH19", "CHNVZ25"):
        assert k in keys
    vz = next(s for s in results["sources"] if s["key"] == "VZ26")
    assert vz["arxiv"] == "2611.34664v1"
    assert "6.8" in vz["verified_items"] and "2.4" in vz["verified_items"]
    bc = next(s for s in results["sources"] if s["key"] == "BCFLN26")
    assert bc["arxiv"] == "2604.18283v2"
    assert "Lemma 2.17" in bc["verified_items"] and "3.6" in bc["verified_items"]


def test_target_manifest_schema_static(results):
    lanes = results["audited_targets"]["lanes"]
    ex = lanes["round17_exotic_regularized"]
    iv = lanes["round17_interval_subrank"]
    assert ex["results_match_manifest"] and ex["all_source_hashes_match"]
    assert iv["results_match_manifest"] and iv["all_source_hashes_match"]
    assert ex["source_hash_count"] == 7 and iv["source_hash_count"] == 7
    assert ex["claims_schema"]["row_count"] == 12
    assert iv["claims_schema"]["row_count"] == 15
    for v in (ex, iv):
        cs = v["claims_schema"]
        assert cs["header_columns"] == 9
        assert cs["unique_ids"] is True
        assert cs["malformed_rows"] == 0
        assert cs["statuses_allowed"] is True
        assert cs["manifest_claim_count_matches"] is True
        assert v["static"]["ok"] is True
        assert v["static"]["float_literals"] == 0
        assert v["static"]["complex_literals"] == 0
        assert v["static"]["forbidden_imports"] == []
        assert v["static"]["sibling_imports"] == []
        assert v["results_json_has_float"] is False
    assert ex["static"]["files"]["experiments/round17_exotic_regularized/core.py"]["imports"] == [
        "__future__", "fractions", "itertools", "math", "typing"]
    assert iv["static"]["files"]["experiments/round17_interval_subrank/core.py"]["imports"] == [
        "__future__", "fractions", "itertools", "typing"]


def test_exotic_recomputations(results):
    ex = results["recomputed"]["exotic"]
    prof = ex["catalogue_profiles"]
    assert prof["tx"]["ranks"] == [1, 2, 2]
    assert prof["tz"]["party_ranks"] == [2, 2, 1]
    assert prof["M2"]["ranks"] == [4, 4, 4] and prof["M2"]["all_cuts_flat"]
    assert prof["p322"]["party_ranks"] == [3, 2, 2]
    assert prof["p223"]["party_ranks"] == [2, 2, 3]
    assert prof["p233flat"]["all_cuts_flat"] and prof["p332flat"]["all_cuts_flat"]
    assert prof["a1"]["party_ranks"] == [1, 4, 4]
    assert prof["a2"]["party_ranks"] == [4, 4, 1]
    assert prof["a1_direct_sum_a2"]["party_ranks"] == [5, 8, 5]
    assert prof["D4"]["ranks"] == [8, 8, 20, 8, 8, 8, 8]
    assert all(ex["identities"].values())
    s = ex["S15"]
    assert s["rho_AB_spectrum"] == ["2/5", "2/5", "1/10", "1/10"]
    assert s["two_to_H_pow10"] == "9765625/64"
    assert s["H_gt_17_10"] and s["H_lt_9_5"] and s["H_lt_2"]
    assert s["rank_AB_equals_4"] and s["rank_factorisation_RAB_RA_RB_RC_RD"]
    assert s["det_AB_flattening"] == 4
    w = ex["a1_a2_weight_witness"]
    assert (w["w_squared_a1"], w["w_squared_a2"], w["w_squared_a1_direct_sum_a2"]) == (4, 4, 25)
    assert w["w_a1_direct_sum_gt_sum"] and w["M_theta_direct_sum_gt_log2_4"]
    pw = ex["pointwise"]
    assert pw["max_multiplicativity_fails"] and pw["min_multiplicativity_fails"]
    assert pw["sum_normalisation_fails"] and pw["product_normalisation_fails"]
    assert pw["product_additivity_defect"] == 6
    assert pw["inverse_restriction_verified"] and pw["inverse_monotonicity_fails"]
    assert pw["convex_h"]["defect_exact"] == "-1/4"
    assert pw["geometric_g"]["certificate_36_gt_32"]
    assert pw["rms"]["L2_sq_T_x"] == "5/2" and pw["rms"]["L2_sq_T_x_x_T_x"] == "17/2"
    assert pw["rms"]["compare_34_gt_25"]
    rp = ex["rank_pair_rigidity"]
    assert rp["cross_difference"] == -1 and rp["det"] == -3
    assert all(v["match"] for v in rp["defects"].values())
    assert ex["support_size"]["restriction_verified"] and ex["support_size"]["support_image"] == 8
    assert ex["entropy_filtration"]["min_entropy"]["fails_multiplicativity"]
    assert ex["entropy_filtration"]["max_entropy"]["fails_multiplicativity"]
    dp = ex["declared_pairs"]
    assert dp["Delta_4_vs_M_2"]["ranks"] == [4, 4, 4]
    assert dp["T1_m2_vs_T2_m2"]["rank_product"] == 2 ** 40
    assert dp["D4_vs_Q8"]["rank_product"] == 5242880
    assert dp["D4_vs_Q8"]["all_cuts_flat"] is False
    assert all(v["profiles_equal"] for v in dp.values())


def test_interval_recomputations(results):
    iv = results["recomputed"]["interval"]
    cp = iv["catalog_profiles"]
    assert len(cp) == 16
    assert cp["Delta_3"]["ranks"] == [3, 3, 3]
    assert cp["OA_plus"]["ranks"] == [4, 16, 16, 4, 16, 4, 4]
    assert cp["T_trivial"]["ranks"] == [4, 4, 16, 4, 16, 4, 4]
    assert cp["T_rect"]["ranks"] == [2, 2, 4, 2, 4, 2, 2]
    assert cp["T_rect"]["flat"][1] is False
    assert cp["T1_m2"]["ranks"] == [16, 16, 16, 4, 8, 8, 8, 2, 8, 8, 8, 2, 4, 4, 4]
    assert cp["D4"]["ranks"] == [8, 8, 20, 8, 8, 8, 8]
    assert all(v["profile_equal"] and v["balanced"] for v in iv["pair_matching"].values())
    br = iv["box_restrictions"]
    assert br["all_ok"] and br["count"] == 11
    assert br["certificates"]["OA_minus"]["coefficients"] == ["-1", "1"]
    assert br["T_rect_box_search"]["searched"] == 16 and br["T_rect_box_search"]["found"] == 0
    alg = iv["algebra_multiplication"]
    assert alg["all_ok"]
    assert alg["fourier_identity_verified"] and alg["pauli_identity_verified"]
    assert alg["strassen7_verified"] and all(alg["invertible_matrices"].values())
    assert alg["contraction_T_to_alg"]["trivial"]["equals_iota_A"]
    assert alg["contraction_T_to_alg"]["pauli"]["equals_iota_A"]
    tp = iv["tensor_powers"]
    assert tp["T_rect_power2"]["ranks"] == [4, 4, 16, 4, 16, 4, 4]
    assert tp["T_rect_power2"]["R_equals_16"]
    assert tp["T1_m1_power2_symbolic"]["expected_squared_ranks"] == [64, 64, 64, 4, 16, 16, 16]
    assert tp["T1_m1_power2_symbolic"]["support_square"] == 256
    assert tp["T2_m1_power2_symbolic"]["support_square"] == 64
    assert tp["T1_m1_power2_symbolic"]["Q_square_exact"] == 4
    assert tp["T2_m1_power2_symbolic"]["R_square_exact"] == 64
    assert tp["large_tensor_square_gaussian_elimination_performed"] is False
    dq = iv["d4_q8_lu"]
    assert dq["maps_D4_to_Q8_on_all_512_entries"] and dq["mismatch_count"] == 0
    assert dq["mapped_entry_count"] == 512
    assert all(dq["unitarity"].values())
    assert all(iv["interval_consistency"].values())
    assert iv["any_pair_endpoint_difference_proved"] is False
    assert iv["pair_interval_table"]["D4_vs_Q8"]["endpoint_difference"].startswith("impossible")


def test_critical_adversarial_check(results):
    c = results["critical_adversarial_check"]
    assert c["contraction_maps_T_to_embedded_A"]["T_trivial"] is True
    assert c["contraction_maps_T_to_embedded_A"]["T_pauli"] is True
    emb = c["embedded_tensor_4party_Q_tilde"]
    assert emb["value"] == 1
    assert emb["iota_A_trivial_leg4_cut_rank"] == 1
    assert emb["iota_A_pauli_leg4_cut_rank"] == 1
    assert emb["iota_A_trivial_min_cut_rank"] == 1
    assert c["proposed_refinement_to_Q_tilde_equals_4_is_valid"] is False
    assert c["pullback_spectral_point"]["valid"] is True
    assert c["lane_interval_[2,4]_preserved"] is True
    for nm in ("OA_plus", "OA_minus", "T_trivial", "T_pauli"):
        b = c["OA_plus_minus_bounds"][nm]
        assert b["Q_tilde_interval"] == [2, 4]
        assert b["R_tilde"] == [16, 16]
        assert b["single_copy_Q_upper_by_invertibility"] == 3


def test_cross_check_all_match(results):
    cc = results["recomputed"]["committed_cross_check"]
    assert cc["all_match"] is True
    assert cc["mismatches"] == []
    assert cc["comparisons"] == cc["matches"] >= 150


def test_verdict_ledger(results):
    ledger = results["verdict_ledger"]
    assert len(ledger) == 27
    ex = [r for r in ledger if r["lane"] == "round17_exotic_regularized"]
    iv = [r for r in ledger if r["lane"] == "round17_interval_subrank"]
    assert len(ex) == 12 and len(iv) == 15
    assert [r["claim_id"] for r in ex] == ["R17EXOT-%02d" % i for i in range(1, 13)]
    assert [r["claim_id"] for r in iv] == ["R17INTV-%02d" % i for i in range(1, 16)]
    allowed = {"replicated", "replicated_with_qualification", "partially_refuted",
               "refuted", "underdetermined"}
    assert all(r["verdict"] in allowed and r["basis"] for r in ledger)
    counts = results["verdict_counts"]
    assert counts["replicated"] == 11
    assert counts["replicated_with_qualification"] == 15
    assert counts["partially_refuted"] == 1
    assert counts["refuted"] == 0 and counts["underdetermined"] == 0
    target = next(r for r in ledger if r["claim_id"] == "R17INTV-11")
    assert target["verdict"] == "partially_refuted"


def test_registers_and_ledger(results):
    d = results["discrepancy_register"]
    q = results["qualification_register"]
    r = results["open_risk_register"]
    u = results["underdetermined_findings"]
    assert len(d) == 8 and [row["id"] for row in d] == ["D%d" % i for i in range(1, 9)]
    assert len(q) == 10 and len(r) == 7 and len(u) == 4
    d5 = next(row for row in d if row["id"] == "D5")
    assert "R17INTV-11" in d5["affected"]
    d6 = next(row for row in d if row["id"] == "D6")
    assert "R17INTV-10" in d6["affected"]
    d7 = next(row for row in d if row["id"] == "D7")
    assert "Q~" in d7["detail"] and "invalid" in d7["severity"]
    d8 = next(row for row in d if row["id"] == "D8")
    assert "27" in d8["detail"]
    assert results["audited_targets"]["total_committed_target_claims"] == 27


def test_static_and_no_substitution(results):
    ns = results["no_substitution_audit"]
    assert ns["own_float_literals"] == 0
    assert ns["own_complex_literals"] == 0
    assert ns["own_forbidden_imports"] == []
    assert ns["own_sibling_imports"] == []
    assert ns["sibling_lanes_read_as_data_only"] is True
    assert ns["all_targets_match_manifests"] is True
    for mod in ns["own_static"]:
        for top in ns["own_static"][mod]["imports"]:
            assert top in ("__future__", "ast", "experiments", "fractions", "hashlib",
                           "itertools", "json", "pathlib", "pytest", "typing")
    det = results["determinism_audit"]
    assert det["sibling_runners_not_reexecuted"] is True
    assert det["own_build_is_deterministic"] is True


def test_own_sources_have_no_floats_or_sibling_imports():
    for p in sorted(LANE_DIR.glob("*.py")) + [ROOT / "tests" / "test_round17_wave5_audit.py"]:
        src = p.read_text(encoding="utf-8")
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant):
                assert not isinstance(node.value, float), "%s:%d" % (p.name, node.lineno)
                assert not isinstance(node.value, complex), "%s:%d" % (p.name, node.lineno)
            if isinstance(node, ast.Import):
                for al in node.names:
                    assert al.name.split(".")[0] not in core.FORBIDDEN_MODULES
                    assert not (al.name.startswith("experiments.")
                                and not al.name.startswith("experiments.round17_wave5_audit"))
            if isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                assert mod.split(".")[0] not in core.FORBIDDEN_MODULES
                assert not (mod.startswith("experiments.")
                            and not mod.startswith("experiments.round17_wave5_audit"))


def test_direct_recomputation_spot_checks():
    # direct calls independent of the committed results.json
    s = core.ex_s15()
    probs = core.diagonal_rho_probs(s[0], s[1], 3)
    assert [str(x) for x in probs] == ["2/5", "2/5", "1/10", "1/10"]
    p = core.tensor_profile(*s)
    assert p["party_ranks"] == [2, 2, 2, 2] and p["balanced"]
    assert core.box_certificate(core.int_mm2(), [[0, 1], [0, 3], [0, 2]], "int")["ok"]
    assert core.box_certificate(core.oa_tensor(True),
                                [[0, 1], [0, 2], [0, 3], [0, 2]], "int")["ok"]
    # algebra identities
    M2 = core.int_mm2()
    F = core.fourier_hadamard_4()
    P = core.pauli_change_matrix()
    S = core.leg3_swap_matrix()
    assert core.rank_int(F) == core.rank_int(P) == core.rank_int(S) == 4
    Atriv = core.algebra_tensor("trivial")
    imgF = core.apply_local_maps(Atriv[0], Atriv[1], [F, F, F], "int")
    assert core.tensor_equal(imgF, ((4, 4, 4), {(i, i, i): 16 for i in range(4)}))
    Apauli = core.algebra_tensor("pauli")
    PS = core.matmul_int(P, S)
    imgP = core.apply_local_maps(M2[0], M2[1], [P, P, PS], "int")
    assert core.tensor_equal(imgP, ((4, 4, 4), {k: 2 * v for k, v in Apauli[1].items()}))
    # D4/Q8 unitaries and map (no profile Gaussian)
    UD = core.fourier_unitary_d4()
    UQ = core.fourier_unitary_q8()
    W = core.qsi_matmul(core.qsi_dag(UQ), UD)
    assert core.qsi_is_unitary(UD) and core.qsi_is_unitary(UQ) and core.qsi_is_unitary(W)
    TD = core.group_tensor(core.d4_mul)
    TQ = core.group_tensor(core.q8_mul)
    TDq = {k: core.QSI1 for k in TD[1]}
    TQq = {k: core.QSI1 for k in TQ[1]}
    img = core.apply_local_maps(TD[0], TDq, [W, W, W, W], "qsi")
    assert img[1] == TQq and len(img[1]) == 512


def test_rebuild_is_deterministic_and_matches_manifest(manifest):
    committed = RESULTS.read_text(encoding="utf-8")
    rebuilt = json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n"
    assert rebuilt == committed
    assert core.sha256_bytes(rebuilt.encode("utf-8")) == manifest["results_sha256"]
    assert RESULTS.read_text(encoding="utf-8") == committed
