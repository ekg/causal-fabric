"""Tests for Round-17 audit lane `fourparty_audit`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round17_fourparty_audit import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round17_fourparty_audit"
RESULTS = json.loads((LANE / "data" / "results.json").read_text())
MANIFEST = json.loads((LANE / "manifest.json").read_text())


def _no_floats(obj):
    if isinstance(obj, float):
        return False
    if isinstance(obj, dict):
        return all(_no_floats(v) for v in obj.values())
    if isinstance(obj, list):
        return all(_no_floats(v) for v in obj)
    return True


def test_results_schema_manifest_hashes_and_determinism():
    assert RESULTS["lane"] == "round17_fourparty_audit"
    assert RESULTS["owner"] == "round17-fourparty-audit"
    assert RESULTS["round"] == 17
    assert RESULTS["prefix"] == "R17FOURAUD-"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]
    assert _no_floats(RESULTS)


def test_startup_web_search_and_exact_arithmetic_recorded():
    ws = RESULTS["startup_web_search"]
    assert ws["verified"] is True
    assert ws["response_id"] == "my09rwdijf0reh"
    assert ws["prior_audit_response_id"] == "my09eg04utlw42"
    assert any(e["response_id"] == "my09rwdijf0reh" for e in RESULTS["novelty_audit"]["search_log"])
    params = RESULTS["parameters"]
    assert params["exact_arithmetic"] == "int/Fraction"
    assert params["no_floating_point"] is True
    assert params["no_randomness"] is True
    assert params["no_wall_clock"] is True
    assert params["no_sibling_imports"] is True


def test_claims_schema_count_prefix_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == [
        "id", "claim", "status", "evidence", "source",
        "assumptions", "strongest_objection", "owner", "round",
    ]
    assert len(rows) - 1 == 10
    allowed = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    assert [r[0] for r in rows[1:]] == [f"{i:02d}" for i in range(1, 11)]
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[7] == "round17-fourparty-audit"
        assert r[8] == "17"
        assert r[2] in allowed
        assert all(field.strip() for field in r), r[0]


def test_all_finite_checks_pass():
    assert RESULTS["summary"]["check_count"] == 16
    assert RESULTS["summary"]["check_failures"] == 0
    assert RESULTS["summary"]["all_ok"] is True
    assert all(c["ok"] for c in RESULTS["exact_checks"])


def test_all_14_ordered_cut_spectra_matched_dims_zeros_flatness():
    p1 = RESULTS["independent_reconstruction"]["ordered_cut_profiles"]["T1"]
    p2 = RESULTS["independent_reconstruction"]["ordered_cut_profiles"]["T2"]
    assert sorted(map(int, p1)) == list(range(1, 15))
    for m in range(1, 15):
        a, b = p1[str(m)], p2[str(m)]
        for key in ("dim_S", "dim_comp", "rank", "flat",
                    "normalized_nonzero_eigenvalue",
                    "zero_multiplicity_S", "zero_multiplicity_comp"):
            assert a[key] == b[key], (m, key)
        assert a["flat"] is True
        assert a["gram_flatness_identity"] is True
        assert a["rank"] == a["rank_M"] == a["rank_G"]
        assert a["normalized_nonzero_eigenvalue"] == f"1/{a['rank']}"
        assert a["zero_multiplicity_S"] == a["dim_S"] - a["rank"]
        assert a["zero_multiplicity_comp"] == a["dim_comp"] - a["rank"]
    # canonical table values
    assert [p1[str(m)]["rank"] for m in (1, 2, 4, 8)] == [8, 4, 4, 2]
    assert [p1[str(m)]["rank"] for m in (3, 5, 6)] == [8, 8, 4]
    assert p1["3"]["dim_S"] == 32 and p1["3"]["zero_multiplicity_S"] == 24
    assert p1["3"]["dim_comp"] == 8 and p1["3"]["zero_multiplicity_comp"] == 0
    assert p1["7"]["dim_S"] == 128 and p1["7"]["zero_multiplicity_S"] == 126
    assert p1["7"]["zero_multiplicity_comp"] == 0 and p1["7"]["rank"] == 2
    assert p1["8"]["dim_S"] == 2 and p1["8"]["zero_multiplicity_S"] == 0
    assert p1["8"]["dim_comp"] == 128 and p1["8"]["zero_multiplicity_comp"] == 126
    assert p1["6"]["zero_multiplicity_S"] == p1["6"]["zero_multiplicity_comp"] == 12


def test_balanced_connected_concise():
    rec = RESULTS["independent_reconstruction"]
    for name in ("T1", "T2"):
        assert rec["concise"][name] is True
        for row in rec["balanced_singletons"][name]:
            assert row["rho_equals_identity_over_dim"] is True
            assert row["rank"] == row["dim"]
    assert all(r > 1 for r in rec["connected_party_level"]["ranks_T1_masks1to7"])
    assert all(r > 1 for r in rec["connected_party_level"]["ranks_T2_masks1to7"])
    assert rec["connected_party_level"]["ok"] is True


def test_rank_audit_T2_and_T1_row_space_and_intervals():
    ra = RESULTS["rank_audit"]
    t2 = ra["T2"]
    assert t2["support"] == 8
    assert t2["A_flattening_rank"] == 8
    assert t2["exact_tensor_rank"] == 8
    t1 = ra["T1"]
    assert t1["A_row_rank"] == 8
    assert t1["block_structure_ok"] is True
    assert t1["no_nonzero_rank_one_in_row_space"] is True
    cert = t1["symbolic_slice_certificate"]
    assert cert["square_minors_equal_variable_squares"] is True
    assert cert["det_C_ok"] is True
    assert cert["basis_evaluation_matches_actual_slices"] is True
    assert cert["direct_sum_over_D_slices"] is True
    assert cert["minor_expressions"]["minor_rows01_cols02"] == "1*x_00^2"
    assert cert["minor_expressions"]["minor_rows01_cols13"] == "1*x_10^2"
    assert cert["minor_expressions"]["minor_rows23_cols02"] == "1*x_01^2"
    assert cert["minor_expressions"]["minor_rows23_cols13"] == "1*x_11^2"
    sound = t1["rank8_decomposition_soundness"]
    assert sound["flattening_rank_equals_8"] is True
    assert "R(T1) >= 9" in sound["conclusion"]
    assert t1["upper_bounds"]["support_16_verified"] is True
    assert t1["upper_bounds"]["strassen7_times_bell2_14_verified"] is True
    assert t1["upper_bounds"]["m2_seed_decomposition_verified"] is True
    assert t1["upper_bounds"]["lifted_terms"] == 14
    assert t1["rank_interval_T1"] == [9, 14]
    assert t1["target_claim_rank_upper_16_verified"] is True


def test_restriction_incomparability_and_GL_LU():
    restr = RESULTS["restriction_and_equivalence"]
    assert restr["concise"] is True
    assert restr["restriction_incomparable"] is True
    assert restr["restriction_T1_le_T2"] is False
    assert restr["restriction_T2_le_T1"] is False
    assert restr["GL_equivalent"] is False
    assert restr["LU_equivalent"] is False
    assert restr["rank_gap"] == {"R_T2": 8, "R_T1_lower": 9, "R_T1_upper": 14}


def test_construction_caveat_split_reveals_seed_and_bell():
    c = RESULTS["construction_caveat"]
    assert c["seed_M2_equals_T1_5_prod"] is True
    assert c["seed_Delta4_equals_T2_5_prod"] is True
    assert c["grouping_5to4_T1_matches"] is True
    assert c["grouping_5to4_T2_matches"] is True
    assert c["subsystem_flattening_rank_T1"] == 1
    assert c["subsystem_flattening_rank_T2"] == 1
    assert c["seed_support_sizes"] == {"M2": 8, "Delta4": 4, "Bell": 2}


def test_graph_tensor_and_Tlq_laminar_blind():
    gt = RESULTS["graph_tensor_and_Tlq"]
    g = gt["graph"]
    assert g["graph_tensor_equals_T1_exact"] is True
    assert g["graph_cut_rank_formula_matches_all_14_ordered_cuts"] is True
    assert g["edge_weights"] == {"AB": 2, "AC": 2, "AD": 2, "BC": 2, "BD": 1, "CD": 1}
    assert g["reconstructed_edge_weights_from_labeled_cut_ranks"] == {
        "AB": "2", "AC": "2", "AD": "2", "BC": "2", "BD": "1", "CD": "1"
    }
    assert g["reconstructed_weights_match"] is True
    t2g = gt["T2_graph_status"]
    assert t2g["support_code_excludes_graph_edge_code"] is True
    assert t2g["support_is_binary_linear_subspace"] is True
    assert t2g["weight_two_nonzero_codeword_count"] == 1
    assert t2g["nonzero_codeword_hamming_weights"] == [2, 3, 3, 5, 5, 6, 8]
    assert t2g["GL_equivalent_to_graph_tensor"] is False
    tlq = gt["T_lq_and_flat_lemma"]
    assert tlq["T1_in_T_lq"] is True
    assert tlq["T2_in_T_lq"] is True
    assert tlq["laminar_functionals_blind"] is True
    assert tlq["laminar_bipartition_count"] == 7
    assert tlq["crossing_pair_count"] == 3
    assert tlq["crossing_pairs"] == [[3, 5], [3, 6], [5, 6]]
    assert tlq["laminar_subsets"] == 64
    assert tlq["nonlaminar_subsets"] == 64
    assert tlq["flat_all_14_ordered_T1"] is True
    assert tlq["flat_all_14_ordered_T2"] is True


def test_novelty_audit_verdict_and_sources():
    nov = RESULTS["novelty_audit"]
    assert nov["rating"] == "incremental_controlled_lift"
    assert "NOT BROADLY NOVEL" in nov["verdict"]
    assert "CONTROLLED LIFT" in nov["verdict"]
    ids = [s["id"] for s in nov["closest_prior"]]
    assert ids == [
        "botero_2026", "cvz_universal_points", "cvz_graph_tensors",
        "houlberg_2026", "winograd_1971_context",
    ]
    bot = [s for s in nov["closest_prior"] if s["id"] == "botero_2026"][0]
    assert "Def. 4.1" in bot["used"]
    assert "Prop. 4.2" in bot["used"]
    assert "Thm. 4.6" in bot["used"]
    assert "Prop. 4.12" in bot["used"]
    assert "Sec. 1.2" in bot["used"]
    cvz = [s for s in nov["closest_prior"] if s["id"] == "cvz_universal_points"][0]
    assert "1709.07851v3" in cvz["citation"]
    assert cvz["doi"] == "10.1090/jams/996"
    houl = [s for s in nov["closest_prior"] if s["id"] == "houlberg_2026"][0]
    assert "Zenodo DOI 10.5281/zenodo.25205987" in houl["citation"]
    assert "unrelated PINN" in houl["version"]
    assert "rank at most q^6" in houl["used"]
    assert "does not assert exact rank 3q^6" in houl["used"]
    assert any(e["response_id"] == "my09rwdijf0reh" for e in nov["search_log"])
    assert any(e["response_id"] == "my09eg04utlw42" for e in nov["search_log"])
    assert any(e["response_id"] == "my09s5jb442g9h" for e in nov["search_log"])
    assert any(e["response_id"] == "my09squ1dcy65g" for e in nov["search_log"])
    assert "bounded" in nov["bounded_search_caveat"].lower()


def test_target_crosscheck_ledger_discrepancies_no_refutations():
    tc = RESULTS["target_lane_crosscheck"]
    assert tc["target_parsed_only"] is True
    assert tc["target_claims_count"] == 7
    assert tc["target_claim_ids"] == ["01", "02", "03", "04", "05", "06", "07"]
    assert tc["target_profile_values_match_audit"] is True
    assert tc["target_obstruction_flags_match_audit"] is True
    assert tc["refutations"] == []
    assert tc["no_refutation_of_target_claims"] is True
    assert [v["target_claim_id"] for v in tc["verdict_ledger"]] == [
        "01", "02", "03", "04", "05", "06", "07"
    ]
    assert all(v["status"].startswith("replicated") for v in tc["verdict_ledger"])
    assert tc["discrepancies"] == []
    rec = tc["post_audit_reconciliation"]
    assert rec["D1_matrix_max_dim_128"] is True
    assert rec["D2_ordered_cuts_no_double_count"] is True
    assert rec["D3_both_side_zero_multiplicities"] is True
    assert rec["D4_interval_9_14_and_strassen_check"] is True
    assert rec["D1_D4_all_resolved"] is True
    assert rec["target_matrix_max_dim_recorded"] == 128
    assert rec["actual_max_gram_dim"] == 128
    assert rec["target_has_both_side_zero_keys_in_profiles_and_singletons"] is True
    assert rec["target_has_strassen_14_term_check"] is True
    c6 = tc["target_claim_06_general_family_crosscheck"]
    assert c6["target_rows_present"] is True
    assert c6["target_general_rows_match_audit"] is True
    assert c6["mismatches"] == []
    assert c6["target_claim_06_symbolic_formula_tokens_present"] is True
    assert c6["independent_all_m_finite_consistency"] is True
    c7 = tc["target_claim_07_laminar_crosscheck"]
    assert c7["target_laminar_check_ok"] is True
    assert c7["target_claim_07_core_tokens_present"] is True
    assert c7["independent_laminar_blind_all_m"] is True
    assert c7["target_claim_07_core_matches_audit"] is True
    assert [q["id"] for q in tc["scope_qualifications"]] == ["D5"]
    assert "scope_wording_qualification" == tc["scope_qualifications"][0]["kind"]
    assert any("D5" in g for g in tc["gaps"])
    assert any("4*2^m+1,7*2^m" in g for g in tc["gaps"])


def test_direct_independent_cut_profile_matches_serialized():
    T1 = core.tensor_T1()
    T2 = core.tensor_T2()
    # independent spot checks
    sp1 = core.cut_profile(T1, 3)   # AB|CD
    assert (sp1["dim_S"], sp1["dim_comp"], sp1["rank"]) == (32, 8, 8)
    assert sp1["zero_multiplicity_S"] == 24 and sp1["zero_multiplicity_comp"] == 0
    assert sp1["flat"] is True and sp1["normalized_nonzero_eigenvalue"] == "1/8"
    sp2 = core.cut_profile(T2, 7)   # ABC|D
    assert (sp2["dim_S"], sp2["dim_comp"], sp2["rank"]) == (128, 2, 2)
    assert sp2["zero_multiplicity_S"] == 126 and sp2["zero_multiplicity_comp"] == 0
    assert sp2["flat"] is True and sp2["normalized_nonzero_eigenvalue"] == "1/2"
    # balanced singleton A direct Gram identity
    bal = core.singleton_marginal_is_identity(T1, 0)
    assert bal["rho_equals_identity_over_dim"] is True
    assert bal["gram_scalar_on_identity"] == "2"
    # row-space obstruction independently callable
    obs = core.row_space_obstruction()
    assert obs["no_nonzero_rank_one_in_row_space"] is True
    assert obs["symbolic_slice_certificate"]["square_minors_equal_variable_squares"] is True
    assert obs["rank_interval_T1"] == [9, 14]


def test_general_family_m1_m2_m3_tensors_dims_supports_cut_rank_formula_properties():
    gen = RESULTS["general_n_party_family"]
    rows = gen["finite_rows_m1_m2_m3"]
    assert [r["m"] for r in rows] == [1, 2, 3]
    assert [r["n"] for r in rows] == [4, 5, 6]
    expected_dims = {
        1: [8, 4, 4, 2],
        2: [16, 4, 4, 2, 2],
        3: [32, 4, 4, 2, 2, 2],
    }
    for r in rows:
        m = r["m"]
        assert r["dims"] == expected_dims[m]
        assert r["support_T1"] == 8 * (2 ** m)
        assert r["support_T2"] == 4 * (2 ** m)
        assert r["norm_sq_T1"] == 8 * (2 ** m)
        assert r["norm_sq_T2"] == 4 * (2 ** m)
        assert r["m1_matches_existing_definitions"] is True
        assert r["masks_checked"] == (2 ** (m + 3)) - 2
        assert r["cut_rank_formula_matches_all_cuts"] is True
        assert r["cut_rank_mismatches"] == []
        assert r["all_cuts_flat_T1"] is True
        assert r["all_cuts_flat_T2"] is True
        assert r["all_cuts_profiles_matched"] is True
        assert r["all_cuts_flat_ranks_match"] is True
        assert r["balanced_singletons"] is True
        assert r["concise"] is True
        assert r["connected_all_cut_ranks_gt1"] is True
        assert r["min_cut_rank"] >= 2
        assert r["A_flattening_rank_T1"] == r["A_flattening_rank_T2"] == 4 * (2 ** m)
        assert r["A_flattening_rank_equals_dim_A"] is True
        for s in r["singleton_rows"]:
            assert s["rank_T1"] == s["rank_T2"] == s["dim"]
            assert s["flat_T1"] is True and s["flat_T2"] is True
            assert s["rho_equals_identity_over_dim_T1"] is True
            assert s["rho_equals_identity_over_dim_T2"] is True
    assert gen["all_m_formula_finite_consistency"] is True
    assert gen["max_side_dim_by_m"] == {"1": 128, "2": 512, "3": 2048}
    assert gen["max_active_rows_by_m"] == {"1": 16, "2": 32, "3": 64}
    sym = gen["symbolic_all_m"]
    assert "r_m(S)=r0(S)*2^{b(S)}" in sym["cut_rank_formula"]
    assert "4*2^m" in sym["T2_exact_rank"]
    assert "4*2^m+1" in sym["T1_lower_bound"]
    assert "7*2^m" in sym["T1_upper_bound"]


def test_general_exact_ranks_row_space_certificates_and_strassen_terms():
    rows = RESULTS["general_n_party_family"]["finite_rows_m1_m2_m3"]
    for r in rows:
        m = r["m"]
        assert r["T2_exact_rank_verified"] is True
        assert r["T2_exact_rank"] == 4 * (2 ** m)
        assert r["T1_rank_lower_verified"] is True
        assert r["T1_rank_lower"] == 4 * (2 ** m) + 1
        assert r["T1_support_upper"] == 8 * (2 ** m)
        assert r["T1_strassen_upper_verified"] is True
        assert r["T1_strassen_upper"] == 7 * (2 ** m)
        assert r["T1_rank_interval_certified"] == [4 * (2 ** m) + 1, 7 * (2 ** m)]
        assert r["exact_rank_T1_open_above_lower"] is True
        assert r["support_decomposition_verified"] is True
        cert = r["row_space_certificate"]
        assert cert["expected_A_rank"] == 4 * (2 ** m)
        assert cert["A_row_rank"] == 4 * (2 ** m)
        assert cert["flattening_rank_equals_A_dim"] is True
        assert cert["basis_rows"] == 4 * (2 ** m)
        assert cert["basis_rows_match"] is True
        assert cert["all_q_block_structure_ok"] is True
        assert cert["all_q_block_ranks_even_0_2_4"] is True
        assert cert["direct_sum_over_D_slices"] is True
        assert cert["square_minor_certificate_all_q"] is True
        assert cert["det_C_all_q"] is True
        assert cert["basis_evaluation_matches_generic_blocks"] is True
        assert cert["sample_combinations_checked_per_q"] == 81
        assert cert["sample_combinations_never_rank_one"] is True
        assert cert["no_nonzero_rank_one_in_row_space"] is True
        assert len(cert["per_q_minor_expressions"]) == 2 ** m
        for q, block in cert["per_q_minor_expressions"].items():
            assert block["square_minors_equal_variable_squares"] is True
            assert block["det_C_ok"] is True
            assert block["basis_evaluation_matches_actual_slice"] is True
            assert block["minor_expressions"]["minor_rows01_cols02"] == "1*x_00^2"
            assert block["minor_expressions"]["minor_rows01_cols13"] == "1*x_10^2"
            assert block["minor_expressions"]["minor_rows23_cols02"] == "1*x_01^2"
            assert block["minor_expressions"]["minor_rows23_cols13"] == "1*x_11^2"
        lift = r["strassen_lift"]
        assert lift["m2_seed_decomposition_verified"] is True
        assert lift["terms"] == 7 * (2 ** m)
        assert lift["sum_matches_T1"] is True
        assert lift["all_terms_nonzero"] is True
        if m == 1:
            tb = lift["m1_term_by_term"]
            assert tb["term_count"] == 14
            assert tb["all_terms_nonzero_rank_one"] is True
            assert len(tb["terms"]) == 14
            assert all(e["all_cut_flattening_ranks_one"] for e in tb["terms"])
        else:
            assert lift["m1_term_by_term"] is None
        assert "zero_or_empty_term_loophole" in cert["rank_soundness"]
        assert "field_loophole" in cert["rank_soundness"]
        assert "4*2^m" in cert["rank_soundness"]["conclusion"]


def test_general_controlled_lift_graph_embedded_product_subsystem_caveat():
    rows = RESULTS["general_n_party_family"]["finite_rows_m1_m2_m3"]
    for r in rows:
        assert r["graph_tensor_equals_T1"] is True
        assert r["embedded_unit_product_equals_T2"] is True
        assert r["subsystem_split_flattening_rank_T1"] == 1
        assert r["subsystem_split_flattening_rank_T2"] == 1
        assert "splitting" in r["controlled_lift_caveat"]
    # direct constructors match m=1 audit definitions
    assert core.tensor_family_T1(1) == core.tensor_T1()
    assert core.tensor_family_T2(1) == core.tensor_T2()
    assert core.graph_tensor_family_T1(2) == core.tensor_family_T1(2)
    assert core.embedded_T2_product(2) == core.tensor_family_T2(2)
    assert core.general_row_space_certificate(2, 16)["no_nonzero_rank_one_in_row_space"] is True


def test_laminar_blindness_all_m_flat_cut_lemma_enumeration_scope():
    lam = RESULTS["laminar_blindness_all_m"]
    gen = RESULTS["general_n_party_family"]
    assert lam["all_m_degrees_flat_and_matched"] is True
    assert lam["n4_bipartition_count"] == 7
    assert lam["n4_crossing_pairs"] == [[3, 5], [3, 6], [5, 6]]
    assert lam["n4_crossing_pair_count"] == 3
    assert lam["n4_laminar_subsets"] == 64
    assert lam["n4_nonlaminar_subsets"] == 64
    assert lam["n4_total_subsets"] == 128
    assert lam["n4_all_laminar_subsets_equal_under_deterministic_weights"] is True
    assert all(s["equal"] for s in lam["n4_sample_laminar_values"])
    lemma = lam["flat_cut_lemma"]
    assert "E_theta(psi)=E^theta(psi)=sum_b theta_b log_2 r_b" in lemma["statement"]
    assert "F_theta(psi)=F^theta(psi)=prod_b r_b^{theta_b}" in lemma["statement"]
    assert "Botero" in lemma["proof_lower"]
    assert "Botero" in lemma["proof_upper"]
    assert any("Def. 4.1" in ref for ref in lemma["references"])
    assert any("CVZ" in ref for ref in lemma["references"])
    mem = lam["T_lq_membership_all_m"]
    assert mem["graph_tensor_equals_T1_verified_m1_m2_m3"] is True
    assert mem["embedded_unit_product_equals_T2_verified_m1_m2_m3"] is True
    assert mem["T1_m_in_T_lq_all_m"] is True
    assert mem["T2_m_in_T_lq_all_m"] is True
    assert "Sec. 1.2" in mem["T1_m_route"]
    assert "Prop. 4.12" in mem["T1_m_route"]
    assert "Thm. 4.6" in mem["T2_m_route"]
    assert lam["laminar_quantum_functionals_blind_all_m"] is True
    scope = lam["scope"]
    assert "laminar" in scope["verified"]
    assert "exotic" in scope["no_exotic_spectral_points"]
    assert "No geometric-price separation" in scope["no_geometric_price_separation"]
    assert "D5" in scope["target_claim_07_scope_note"]
    assert gen["all_m_formula_finite_consistency"] is True
