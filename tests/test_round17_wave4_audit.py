"""Tests for the Round-17 Wave-4 independent audit lane `round17_wave4_audit`.

These tests touch only this lane's owned files and read sibling lanes as
committed JSON/TSV/notes data (never as Python imports).
"""

from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round17_wave4_audit import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round17_wave4_audit"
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
    assert manifest["lane"] == "round17_wave4_audit"
    assert manifest["prefix"] == "R17W4AUD-"
    assert manifest["audited_head"].startswith("0a5948d")
    assert manifest["results_sha256"] == _sha(RESULTS)
    assert manifest["results_bytes"] == RESULTS.stat().st_size
    assert manifest["check_failures"] == 0
    assert manifest["check_count"] == manifest["check_count"] > 30
    assert manifest["audited_lanes"] == ["round17_fourparty_nonflat", "round17_spectral_exotic"]
    assert manifest["audited_extra_lanes"] == ["round17_isospectral"]
    assert manifest["claim_counts_audited"] == {"round17_fourparty_nonflat": 18, "round17_spectral_exotic": 12}
    for rel, want in manifest["owned_source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert _sha(p) == want, rel
    assert manifest["claims_sha256"] == _sha(LANE_DIR / "claims.tsv")
    assert manifest["notes_sha256"] == _sha(LANE_DIR / "notes.md")
    assert manifest["test_sha256"] == _sha(ROOT / "tests" / "test_round17_wave4_audit.py")


def test_own_claims_tsv_schema():
    text = (LANE_DIR / "claims.tsv").read_text(encoding="utf-8")
    lines = [ln for ln in text.splitlines() if ln.strip()]
    header = lines[0].split("\t")
    assert header == ["id", "claim", "status", "evidence", "source", "assumptions",
                      "strongest_objection", "owner", "round"]
    rows = [ln.split("\t") for ln in lines[1:]]
    assert len(rows) == 12
    ids = [r[0] for r in rows]
    assert ids == ["R17W4AUD-%02d" % i for i in range(1, 13)]
    assert all(len(r) == 9 for r in rows)
    assert all(r[2] in core.ALLOWED_STATUSES for r in rows)
    assert all(r[7] == "round17-wave4-audit" and r[8] == "17" for r in rows)


def test_summary_and_checks(results):
    assert results["summary"]["check_failures"] == 0
    assert results["summary"]["all_ok"] is True
    assert results["check_count"] == len(results["checks"]) == results["summary"]["check_count"]
    assert all(c["passed"] for c in results["checks"])
    names = {c["name"] for c in results["checks"]}
    for expected in ("startup_web_search_recorded", "fourparty_coboundary_and_diagonal_LU",
                     "nonflat_pair_invariant_33", "exotic_ALP_Tpq_certificates",
                     "exotic_d4_q8_LU", "isospectral_correction_verified",
                     "no_substitution_audit"):
        assert expected in names


def test_sources_and_startup(results):
    assert results["startup_web_search"]["performed"] == "yes"
    assert results["startup_web_search"]["response_id"] == "my0cvkd1zo5umg"
    assert len(results["sources"]) >= 12
    keys = {s["key"] for s in results["sources"]}
    for k in ("CVZ23", "BCFLN26", "ALP26", "VZ26", "SDW26", "Verstraete02", "Rather23", "GZ14"):
        assert k in keys
    assert len(results["additional_searches"]) >= 4
    alp = next(s for s in results["sources"] if s["key"] == "ALP26")
    assert alp["arxiv"] == "2604.01386v2"
    assert "Theorem 3.22" in alp["verified_items"] and "Lemma 3.19" in alp["verified_items"]


def test_target_manifest_schema_static(results):
    lanes = results["audited_targets"]["lanes"]
    fp = lanes["round17_fourparty_nonflat"]
    ex = lanes["round17_spectral_exotic"]
    assert fp["results_match_manifest"] and fp["all_source_hashes_match"]
    assert ex["results_match_manifest"] and ex["all_source_hashes_match"]
    assert fp["source_hash_count"] == 6 and ex["source_hash_count"] == 7
    assert fp["claim_schema"]["row_count"] == 18
    assert ex["claim_schema"]["row_count"] == 12
    for v in (fp, ex):
        cs = v["claim_schema"]
        assert cs["header_columns"] == 9
        assert cs["unique_ids"] is True
        assert cs["malformed_rows"] == 0
        assert cs["statuses_allowed"] is True
        assert cs["manifest_claim_count_matches"] is True
        assert v["static"]["ok"] is True
        assert v["static"]["float_literals"] == []
        assert v["static"]["complex_literals"] == []
        assert v["static"]["forbidden_imports"] == []
        assert v["static"]["sibling_imports"] == []
    assert fp["static"]["imports"] == ["", "__future__", "fractions", "hashlib", "itertools",
                                       "json", "pathlib", "typing"]
    assert ex["static"]["imports"] == ["", "__future__", "fractions", "hashlib", "itertools",
                                       "json", "math", "pathlib", "typing"]
    assert fp["claim_schema"]["id_prefix_pattern"] == "prefixed"
    assert ex["claim_schema"]["id_prefix_pattern"] == "bare"
    assert ex["claim_schema"]["manifest_prefix"] == "R17SPEC3-"


def test_fourparty_twisted(results):
    tw = results["recomputed"]["fourparty"]["twisted_order4"]
    assert tw["support_size"] == 16 and tw["entries_pm1"] is True
    assert tw["coboundary_identity_all_16_pairs"] is True
    assert tw["diagonal_is_unitary"] is True
    assert tw["diagonal_map_equals_T_alternating"] is True
    assert tw["algebra_alternating"]["algebra_type"] == "C^4"
    assert tw["algebra_alternating"]["centre_dimension"] == 4
    assert tw["algebra_alternating"]["characters_C4_verified"] is True
    assert tw["algebra_pauli"]["algebra_type"] == "M_2(C)"
    assert tw["algebra_pauli"]["centre_dimension"] == 1
    assert tw["algebra_pauli"]["pauli_representation_verified"] is True
    assert tw["algebra_pauli"]["pauli_basis_rank"] == 4
    assert tw["labelled_profiles_equal_triv_alt"] is True
    assert tw["labelled_profiles_equal_triv_pauli"] is True
    assert tw["charpolys_equal_triv_pauli"] is True
    assert tw["all_cuts_flat_pauli"] and tw["balanced_pauli"] and tw["concise_pauli"] and tw["connected_pauli"]
    assert tw["maximal_rank_flat_all_cuts"] is False
    assert tw["aligned_2_2_rank"] == 4 and tw["crossing_2_2_ranks"] == [16, 16]
    pt = tw["partial_transpose"]
    assert (pt["triv_rank"], pt["alt_rank"], pt["pauli_rank"]) == (4, 4, 16)
    assert pt["charpolys_differ"] is True
    assert tw["all_16_cocycles_same_labelled_B"] is True
    assert tw["all_16_cocycles_max_cut_rank"] == 16
    ce = tw["cocycle_enumeration"]
    assert ce["cocycle_count"] == 16 and ce["f2_gauge_rank"] == 8
    assert ce["class_count"] == 8 and ce["class_sizes"] == [2] * 8
    assert ce["pt_rank_distribution"] == {"4": 8, "16": 8}
    assert ce["coboundary_count"] == 2 and ce["alternating_is_coboundary"] is True
    assert ce["trivial_and_alternating_same_class"] is True
    assert ce["trivial_and_pauli_same_class"] is False
    assert tw["rank_sums"] == {"uniform_all_7": "18/7", "uniform_three_2_2": "10/3",
                               "uniform_singletons": "2"}


def test_nonflat_pair(results):
    nf = results["recomputed"]["fourparty"]["nonflat_pair"]
    assert all(nf["disjoint_other_supports"].values())
    assert nf["balance_lemma_equivalent_on_cap"] is True
    assert nf["matched_complete_labelled_profile"] is True
    assert nf["balanced"] and nf["concise"] and nf["connected"]
    assert nf["all_cuts_flat"] is False
    caps = nf["nonflat_two_two_cuts"]
    assert [caps[k]["rank"] for k in ("0,1", "0,2", "0,3")] == [2, 4, 4]
    assert all(caps[k]["flat"] is False for k in ("0,1", "0,2", "0,3"))
    assert caps["0,1"]["charpoly_unnormalised"] == ["1", "-6", "5", "0", "0"]
    assert caps["0,2"]["charpoly_unnormalised"] == ["1", "-6", "13", "-12", "4"]
    assert caps["0,2"]["normalised_charpoly"] == ["1", "-1", "13/36", "-1/18", "1/324"]
    inv = nf["invariant_33"]
    assert inv["T"] == "42+4i" and inv["conjT"] == "42-4i"
    assert inv["conj_relation"] and inv["imag_nonzero"]
    assert inv["scaling_equals_8x"] and inv["orthogonal_covariance"] and inv["diag_i_covariance"]
    assert inv["orthogonal_is_unitary"] is True
    assert nf["exact_rank_upper_from_support"] == 4 and nf["flattening_rank_02"] == 4


def test_scans(results):
    rs = results["recomputed"]["fourparty"]["rectangle_scan"]
    assert rs["combinations_scanned"] == 4096
    assert rs["balanced_states"] == 1024
    assert rs["matched_B_classes"] == 6
    assert rs["classes_with_nonflat_two_two_cuts"] == 4
    assert rs["classes_separated"] == 4
    assert rs["separated_nonflat"] == 2
    assert sorted(s["size"] for s in rs["class_summaries"]) == [128, 128, 128, 128, 256, 256]
    details = rs["separated_details"]
    assert any(d["size"] == 256 and d["profile_sizes"] == [128, 128]
               and "(4, '42+4i')" in d["invariant_keys"] and "(4, '42-4i')" in d["invariant_keys"]
               for d in details)
    assert any(d["nonflat_two_two"] and d["invariant_keys"] == ["(4, '12')", "(4, '96')"] for d in details)
    ss = results["recomputed"]["fourparty"]["symmetric_scan"]
    assert ss["combinations_scanned"] == 242 and ss["balanced_states"] == 38
    assert ss["matched_B_classes"] == 6 and ss["classes_with_nonflat_two_two_cuts"] == 5
    assert ss["separated_nonflat"] == 0 and ss["separated_allflat"] == 1
    assert any(c["size"] == 20 and c["distinct_invariant_profiles"] == 4 for c in ss["class_summaries"])


def test_exotic_recomputations(results):
    ex = results["recomputed"]["exotic"]
    g = ex["gauge_points"]
    assert g["all_ok"] is True
    assert g["k3"] == {"normalization_checks": 9, "normalization_ok": True,
                       "multiplicativity_checks": 300, "multiplicativity_ok": True,
                       "additivity_checks": 300, "additivity_ok": True,
                       "restriction_pairs": 126, "restriction_checks": 378,
                       "monotonicity_ok": True}
    ro = ex["rank_only"]
    assert ro["all_ok"] is True
    assert ro["k3"]["constraint_rank"] == 3 and ro["k3"]["polynomial_identity_verified"]
    assert sorted(ro["k3"]["profiles"]) == [[1, 2, 2], [2, 1, 2], [2, 2, 1]]
    assert ro["k4"]["constraint_rank"] == 21
    assert ro["k4"]["distinct_profiles"] == 14
    assert ro["k4"]["constraint_matrix_shape"] == [66, 21]
    op = ex["operations"]
    assert op["geometric_mean"]["additivity_fails"] is True
    assert op["geometric_mean"]["phi_cubed"] == [4, 8, 48]
    assert op["geometric_mean"]["bound_numerator"] == 462486
    assert op["geometric_mean"]["bound_denominator"] == 10000
    assert op["geometric_mean"]["upper_bound_lt_48"] is True
    assert op["pointwise_max"]["values"] == [3, 3, 6, 5]
    assert op["pointwise_max"]["multiplicativity_fails"] and op["pointwise_max"]["additivity_fails"]
    assert op["pointwise_min"]["values"] == [2, 2, 6]
    assert op["sum_product_convex"]["convex"]["multiplicativity_fails"]
    assert op["sum_product_convex"]["convex"]["h_product"] == "2"
    assert op["sum_product_convex"]["convex"]["product_of_values"] == "9/4"
    assert op["sum_product_convex"]["product_functional"]["additivity_fails"]
    assert op["inverse"]["restriction_verified"] and op["inverse"]["monotonicity_fails"]
    assert (op["inverse"]["inverse_S"], op["inverse"]["inverse_T"]) == ("1/2", "1/4")
    alg = ex["algebra_functionals"]
    assert alg["all_ok"] and alg["t_blocks"]["monotonicity_fails"]
    assert alg["t_blocks"]["tensor_identity_C2xC3_is_C6"] and alg["t_blocks"]["tensor_identity_M2xM2_is_M4"]
    assert alg["alder_strassen"]["AS_M4_vs_7_squared"] == [31, 49]
    assert alg["alder_strassen"]["multiplicativity_fails"] is True
    assert alg["sum_of_block_degrees"]["S_M2"] == 2
    fin = ex["finite_values"]
    assert fin["all_ok"] is True
    assert fin["unit_U2_4"]["all_rank2_flat"] is True
    assert fin["W"]["profile_ranks"] == [2, 2, 2] and fin["W"]["antichain"]
    assert fin["W"]["eps0_zero"] and fin["W"]["eps1_equals_W"]
    assert fin["W"]["cube_lower"] and fin["W"]["cube_upper"]
    assert fin["W"]["nineteen_tenths_gt_27_4"] and fin["W"]["nineteen_tenths_lt_8"]
    assert fin["M_2"]["all_rank4_flat"] is True
    alp = fin["ALP_Tpq"]
    assert alp["dims"] == [63, 63, 63, 63] and alp["support_size"] == 122
    assert alp["profile_ranks"] == [63, 122, 52, 63, 74, 63, 63]
    assert alp["profile_flat_masks"] == [3] and alp["balanced"] is False
    assert alp["condition_min_gt_2_sqrt_sum"] is True
    assert alp["root1_interval"] == [True, True] and alp["root2_interval"] == [True, True]
    assert alp["acr_upper_lt_22"] is True and alp["quantum_class_min"] == 22
    assert alp["prior_witness"]["value_at_rho_one_third"] == 674
    assert alp["prior_witness"]["quantum_min"] == 1586
    assert alp["prior_witness"]["p"] == 3 ** 12 and alp["prior_witness"]["q"] == 2 ** 12
    pe = ex["pair_evaluations"]
    rows = {p["pair"]: p for p in pe["pairs"]}
    assert pe["all_profiles_equal"] and pe["all_balanced"]
    assert rows["OA_plus_vs_OA_minus"]["ranks"] == [4, 16, 16, 4, 16, 4, 4]
    assert rows["D4_vs_Q8"]["ranks"] == [8, 8, 20, 8, 8, 8, 8]
    assert rows["T1_m1_vs_T2_m1"]["ranks"] == [8, 8, 8, 2, 4, 4, 4]
    assert rows["T1_m2_vs_T2_m2"]["ranks"] == [16, 16, 16, 4, 8, 8, 8, 2, 8, 8, 8, 2, 4, 4, 4]
    assert rows["Twisted_Z2xZ2"]["ranks"] == [4, 4, 16, 4, 16, 4, 4]
    assert rows["OA_plus_vs_OA_minus"]["exponents"]["uniform_all"] == "20/7"
    assert rows["T1_m1_vs_T2_m1"]["exponents"]["uniform_all"] == "16/7"
    assert rows["T1_m2_vs_T2_m2"]["exponents"]["uniform_all"] == "8/3"
    assert rows["Twisted_Z2xZ2"]["exponents"]["uniform_all"] == "18/7"
    assert rows["T1_m1_vs_T2_m1"]["exponents"]["singleton_uniform"] == "2"
    assert rows["Twisted_Z2xZ2"]["max_cut_rank"] == 16 and rows["Twisted_Z2xZ2"]["support_A"] == 16
    dq = ex["d4_q8"]
    assert dq["group_axioms_D4"]["ok"] and dq["group_axioms_Q8"]["ok"]
    assert dq["D4_ranks"] == [8, 8, 20, 8, 8, 8, 8] and dq["Q8_ranks"] == [8, 8, 20, 8, 8, 8, 8]
    assert dq["profiles_equal"] and dq["U_D4_unitary"] and dq["U_Q8_unitary"] and dq["U_unitary"]
    assert dq["mapped_equals_T_Q8"] and dq["mapped_entry_count"] == 512 and dq["mapped_mismatch_count"] == 0
    col = ex["collapse"]
    assert col["cut_rank_multiplicativity_ok"] and col["cut_rank_multiplicativity_checks"] == 48
    assert col["twisted_square_ranks_equal_256"] and col["twisted_square_support"] == [256, 256]


def test_isospectral_correction(results):
    iso = results["recomputed"]["isospectral_correction"]
    assert iso["all_ok"] is True
    assert iso["claim_row_12_present"]
    assert iso["claim_states_coboundary_and_C4"]
    assert iso["claim_states_corrects_prior_M2_label"]
    assert iso["claim_states_pauli_separate_class"]
    assert iso["results_states_C4_and_coboundary"]
    assert iso["results_honest_note_correction"]
    assert iso["notes_mention_correction"]
    assert iso["committed_profiles_equal"] is True
    assert iso["committed_eq21"] == [256, 256] and iso["committed_eq21_separates"] is False
    assert iso["committed_ranks_match_recomputed"] is True
    assert iso["recomputed_coboundary"] and iso["recomputed_diagonal_LU_map"]
    assert iso["recomputed_alternating_algebra"] == "C^4"
    assert iso["recomputed_pauli_algebra"] == "M_2(C)"
    assert iso["recomputed_pt_ranks_trivial_pauli"] == [4, 16]


def test_verdict_ledger(results):
    ledger = results["verdict_ledger"]
    assert len(ledger) == 31
    fp = [r for r in ledger if r["lane"] == "round17_fourparty_nonflat"]
    ex = [r for r in ledger if r["lane"] == "round17_spectral_exotic"]
    iso = [r for r in ledger if r["lane"] == "round17_isospectral"]
    assert len(fp) == 18 and len(ex) == 12 and len(iso) == 1
    assert [r["claim_id"] for r in fp] == ["R17FOUR2-%02d" % i for i in range(1, 19)]
    assert [r["claim_id"] for r in ex] == ["R17SPEC3-%02d" % i for i in range(1, 13)]
    allowed = {"replicated", "replicated_with_qualification", "refuted",
               "underdetermined", "verified_corrected_post_remediation"}
    assert all(r["verdict"] in allowed and r["basis"] for r in ledger)
    counts = results["verdict_counts"]
    assert counts["replicated"] == 20
    assert counts["replicated_with_qualification"] == 10
    assert counts["refuted"] == 0 and counts["underdetermined"] == 0
    assert counts["verified_corrected_post_remediation"] == 1
    assert sum(1 for r in ledger if r["verdict"] == "replicated") == 20


def test_registers_and_ledger(results):
    d = results["discrepancy_register"]
    q = results["qualification_register"]
    r = results["open_risk_register"]
    u = results["underdetermined_findings"]
    assert len(d) == 6 and [row["id"] for row in d] == ["D1", "D2", "D3", "D4", "D5", "D6"]
    assert len(q) == 9 and all(x.startswith("Q") for x in q)
    assert len(r) == 7 and all(x.startswith("R") for x in r)
    assert len(u) >= 1
    d1 = next(row for row in d if row["id"] == "D1")
    assert "R17SPEC3-03" in d1["affected"]
    d2 = next(row for row in d if row["id"] == "D2")
    assert "R17FOUR2-02" in d2["affected"]
    assert any("k = 3, 4" in x or "k=3,4" in x or "general k" in x for x in q)


def test_static_and_no_substitution(results):
    ns = results["no_substitution_audit"]
    assert ns["own_float_literals"] == 0
    assert ns["own_complex_literals"] == 0
    assert ns["own_forbidden_imports"] == []
    assert ns["own_sibling_imports"] == []
    assert ns["sibling_lanes_read_as_data_only"] is True
    assert ns["all_targets_match_manifests"] is True
    for mod in ns["own_imports"]:
        assert mod in ("", "__future__", "ast", "fractions", "hashlib", "itertools",
                       "json", "math", "pathlib", "typing")
    det = results["determinism_audit"]
    assert det["sibling_runners_not_reexecuted"] is True
    assert set(det["sibling_test_files_assert_rebuild_equals_committed"]) == {
        "round17_fourparty_nonflat", "round17_spectral_exotic", "round17_isospectral"}


def test_own_sources_have_no_floats_or_sibling_imports():
    for p in sorted(LANE_DIR.glob("*.py")):
        src = p.read_text(encoding="utf-8")
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant):
                assert not isinstance(node.value, float), "%s:%d" % (p.name, node.lineno)
                assert not isinstance(node.value, complex), "%s:%d" % (p.name, node.lineno)
            if isinstance(node, ast.Import):
                for al in node.names:
                    assert al.name.split(".")[0] not in core.FORBIDDEN_MODULES
                    assert not al.name.startswith("experiments.round17_")
            if isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                assert mod.split(".")[0] not in core.FORBIDDEN_MODULES
                assert not (mod.startswith("experiments.round17_")
                            and not mod.startswith("experiments.round17_wave4_audit"))


def test_direct_recomputation_spot_checks():
    # direct calls independent of the committed results.json
    tw = core.fourparty_recompute()
    assert tw["coboundary_identity_all_16_pairs"] and tw["diagonal_map_equals_T_alternating"]
    assert tw["algebra_alternating"]["algebra_type"] == "C^4"
    assert tw["algebra_pauli"]["algebra_type"] == "M_2(C)"
    assert tw["partial_transpose"]["pauli_rank"] == 16
    assert tw["rank_sums"]["uniform_all_7"] == "18/7"
    nf = core.nonflat_pair_recompute()
    assert nf["invariant_33"]["T"] == "42+4i" and nf["invariant_33"]["conjT"] == "42-4i"
    assert [nf["nonflat_two_two_cuts"][k]["rank"] for k in ("0,1", "0,2", "0,3")] == [2, 4, 4]
    fin = core.finite_value_audit()
    assert fin["ALP_Tpq"]["profile_ranks"] == [63, 122, 52, 63, 74, 63, 63]
    assert fin["ALP_Tpq"]["acr_upper_lt_22"] is True
    dq = core.d4_q8_audit()
    assert dq["D4_ranks"] == [8, 8, 20, 8, 8, 8, 8]
    assert dq["mapped_equals_T_Q8"] and dq["mapped_entry_count"] == 512
    iso = core.isospectral_correction_audit()
    assert iso["all_ok"] is True


def test_rebuild_is_deterministic_and_matches_manifest(manifest):
    committed = RESULTS.read_text(encoding="utf-8")
    rebuilt = json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n"
    assert rebuilt == committed
    assert core.sha256_bytes(rebuilt.encode("utf-8")) == manifest["results_sha256"]
    assert RESULTS.read_text(encoding="utf-8") == committed
