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
    assert ws["response_id"] == "my09eg04utlw42"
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
    assert len(rows) - 1 == 8
    allowed = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    assert [r[0] for r in rows[1:]] == [f"{i:02d}" for i in range(1, 9)]
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[7] == "round17-fourparty-audit"
        assert r[8] == "17"
        assert r[2] in allowed
        assert all(field.strip() for field in r), r[0]


def test_all_finite_checks_pass():
    assert RESULTS["summary"]["check_count"] == 12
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
    assert nov["rating"] == "incremental_explicit_instance"
    assert "NOT BROADLY NOVEL" in nov["verdict"]
    ids = [s["id"] for s in nov["closest_prior"]]
    assert ids == ["botero_2026", "cvz_graph_tensors", "houlberg_2026", "winograd_1971_context"]
    houl = [s for s in nov["closest_prior"] if s["id"] == "houlberg_2026"][0]
    assert "Zenodo DOI 10.5281/zenodo.25205987" in houl["citation"]
    assert "unrelated PINN" in houl["version"]
    assert any(e["response_id"] == "my09eg04utlw42" for e in nov["search_log"])
    assert "bounded" in nov["bounded_search_caveat"].lower()


def test_target_crosscheck_ledger_discrepancies_no_refutations():
    tc = RESULTS["target_lane_crosscheck"]
    assert tc["target_parsed_only"] is True
    assert tc["target_claims_count"] == 5
    assert tc["target_claim_ids"] == ["01", "02", "03", "04", "05"]
    assert tc["target_profile_values_match_audit"] is True
    assert tc["target_obstruction_flags_match_audit"] is True
    assert tc["refutations"] == []
    assert tc["no_refutation_of_target_claims"] is True
    assert [v["target_claim_id"] for v in tc["verdict_ledger"]] == ["01", "02", "03", "04", "05"]
    assert all(v["status"].startswith("replicated") for v in tc["verdict_ledger"])
    disc = {d["id"]: d for d in tc["discrepancies"]}
    assert set(disc) == {"D1", "D2", "D3", "D4"}
    assert "128" in disc["D1"]["audit_finding"]
    assert "32" in disc["D1"]["target_claim"]
    assert "double-count" in disc["D2"]["audit_finding"]
    assert "zero" in disc["D3"]["audit_finding"].lower()
    assert "[9,14]" in disc["D4"]["audit_finding"]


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
