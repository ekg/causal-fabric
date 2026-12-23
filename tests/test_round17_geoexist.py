"""Tests for Round-17 remediation lane `geoexist`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

from experiments.round17_geoexist import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round17_geoexist"
RESULTS = json.loads((LANE / "data" / "results.json").read_text())
MANIFEST = json.loads((LANE / "manifest.json").read_text())


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round17_geoexist"
    assert RESULTS["owner"] == "round17-geoexist"
    assert RESULTS["round"] == 17
    assert RESULTS["prefix"] == "R17GEO-"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    assert MANIFEST["results_file"] == "data/results.json"
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert "experiments/round17_geoexist/core.py" in MANIFEST["source_sha256"]
    assert "experiments/round17_geoexist/notes.md" in MANIFEST["source_sha256"]
    assert "experiments/round17_geoexist/claims.tsv" in MANIFEST["source_sha256"]
    assert "tests/test_round17_geoexist.py" in MANIFEST["source_sha256"]
    # deterministic rerun reproduces the committed canonical JSON bytes
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_count():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == [
        "id",
        "claim",
        "status",
        "evidence",
        "source",
        "assumptions",
        "strongest_objection",
        "owner",
        "round",
    ]
    assert 15 <= len(rows) - 1 <= 25
    ids = []
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[7] in {"round17-geoexist", "round17-uncond"}
        assert r[8] == "17"
        assert r[2] in {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
        assert r[1].strip() and r[3].strip() and r[4].strip()
        ids.append(r[0])
    assert len(set(ids)) == len(ids)
    assert ids[0] == "01"


def test_definitions_and_scope():
    d = RESULTS["definitions_reconstructed"]
    assert len(d["spectral_point_axioms"]["axioms"]) == 5
    gp = d["spectral_space_and_geometric_price_declared_axioms_GP1_GP8"]
    for key in ["GP1_binary_wire", "GP2_trivial_slots_compatibility", "GP3_site_factorization",
                "GP4_spectral_point_axioms", "GP5_tensor_power_homothety", "GP6_ordinary_sum",
                "GP7_transport", "GP8_euclidean_mean_width_optional"]:
        assert key in gp
    assert "NOT" in d["spectral_point_axioms"]["sources"] or "not relied" in d["spectral_point_axioms"]["sources"]


def test_padding_normalization_and_entropy():
    p = RESULTS["padding_normalization_audit"]
    ent = p["entropy_h13"]
    assert ent["H_1_3_2_3_lt_1"] is True
    assert ent["H_positive"] is True
    assert ent["H_equals_log2_3_minus_2_3"] is True
    assert ent["exact_integer_witness_27_lt_32"] == [True, 27, 32]
    assert 0.918 < ent["h13_decimal_support_only"] < 0.919
    # pair delta sums for every theta
    for row in p["pair_delta_sum_rows"]:
        assert row["sum"] == "2" and row["equals_2"] is True
    # all padding symbolic checks pass for positive e; zero-e rows are degenerate
    for row in p["cvz_padding_identity_checks"]:
        assert row["theta"] and len(row["subsets"]) == 7
        for s in row["subsets"]:
            degen = F(s["e"]) == 0
            assert s["degenerate_zero_e"] is degen
            for deg in s["degrees"]:
                assert deg["G_S_Delta_S_q_equals_q_to_e"] is True
                if degen:
                    if deg["q"] == 2:
                        assert deg["normalized_F_S_Delta_S_2_equals_2"] is None
                    assert deg["normalized_exp_equals_log2_q"] is None
                else:
                    assert deg["normalized_exp_equals_log2_q"] is True
                    if deg["q"] == 2:
                        assert deg["normalized_F_S_Delta_S_2_equals_2"] is True


def test_normalization_theorem_and_free_model():
    fm = RESULTS["padding_normalization_audit"]["free_semiring_normalization_failure"]
    assert fm["all_base_inequalities_ok"] is True
    assert fm["derived_failures"] == 0
    assert fm["violation_holds"] is True
    assert fm["bounds_ok"] is True
    assert fm["e"] == "1/2"
    assert fm["a_F_u"] == "2" and fm["b_F_v"] == "2" and fm["c_F_z"] == "3"
    # exact independent check 3^2 > 8 = (2*sqrt2)^2
    assert 3 ** 2 > 8
    assert core.QSqrt2(3, 0) > core.QSqrt2(0, 2)


def test_two_party_uniqueness():
    tp = RESULTS["two_party_uniqueness"]
    assert tp["all_checks_ok"] is True
    assert tp["matrix_ranks"]["rank1_a"] == 1
    assert tp["matrix_ranks"]["rank2_b"] == 2
    assert tp["matrix_ranks"]["rank2_c"] == 2
    assert tp["matrix_ranks"]["rank3_a"] == 3
    for row in tp["diagonal_normalization"]:
        assert row["ok"] is True
    kinds = {c["kind"] for c in tp["checks"]}
    assert kinds == {"direct_sum_additivity", "tensor_multiplicativity", "restriction_monotonicity"}
    assert "unique factorization" in tp["theorem"]


def test_cvz_padding_identity_and_values():
    cvz = RESULTS["cvz_values"]
    assert cvz["theta"] == ["1/3", "1/3", "1/3"]
    rows = {r["tensor"]: r for r in cvz["rows"]}
    assert rows["GHZ_3"]["E_equals_1"] is True
    assert rows["D_2"]["E_equals_1"] is True
    assert rows["W=U_2"]["E_lt_1"] is True
    assert rows["W=U_2"]["balanced"] is False
    assert rows["W=U_2"]["support_basis"].startswith("standard support")
    assert cvz["comparison"]["E_GHZ_gt_E_W"] is True
    assert cvz["comparison"]["exact_integer_witness"] == "h(1/3)<1 iff log2 3 - 2/3 < 1 iff 27 < 32"
    # balanced rows: all balanced and E=log2 d
    for row in cvz["balanced_rows"]:
        assert row["balanced"] is True
        assert row["E_equals_log2_d"] is True
        assert row["flat"] is True
        d = row["local_dims"][0]
        assert row["rank"] == d
        assert row["uniform_value"] == str(F(1, d))


def test_matched_pair_B_equality_and_rank():
    sep = RESULTS["matched_pair_separation"]
    assert sep["B_equal_D2_U2"] is True
    assert sep["B_equal_D2_GHZ"] is False  # B is LU- not GL-invariant
    assert "B_equality_note" in sep
    assert sep["local_GL_equiv_D2_GHZ"] is True
    assert sep["D2_from_GHZ_matches_exactly"] is True
    for prof in (sep["B_D2"], sep["B_U2"]):
        assert prof["dims"] == [2, 2, 2]
        assert len(prof["parties"]) == 3
        for party in prof["parties"]:
            assert party["normalized_desc"] == ["2/3", "1/3"]
    tr = sep["tensor_rank"]
    assert tr["D_2_rank"] == 2 and tr["W_rank"] == 3
    assert tr["W_det_is_minus_alpha_squared"] is True
    assert tr["W_det_polynomial_alpha_beta"] == {"alpha^2beta^0": "-1"}
    assert "rank(D_2)=2 != 3=rank(W)" in sep["GL_inequivalence"]
    assert sep["CVZ_values"]["E_D2_equals_1"] is True
    assert sep["CVZ_values"]["E_U2_equals_log2_3_minus_2_3"] is True
    assert sep["CVZ_values"]["E_D2_gt_E_U2"] is True


def test_unconditional_separation_and_price_scope():
    sep = RESULTS["matched_pair_separation"]
    up = sep["unit_equilateral_price"]
    assert up["P_D2"] == [[2, "3/2"]]
    assert up["P_U2"] == [[2, "-1/1"], [3, "3/2"]]
    assert up["P_D2_gt_P_U2"] is True
    assert up["exact_comparison"].startswith("P_D2-P_U2 = (1/2) log2(32/27) > 0")
    # exact independent comparison via Log2Expr
    L = F(3, 2)
    h13 = core.entropy_expr([F(2, 3), F(1, 3)])
    gap = core.Log2Expr.from_rational(F(2)).scale(L) - h13.scale(L)
    assert gap.compare_to_rational(0) > 0
    assert 32 > 27
    assert up["decimal_support_only"]["gap"] > 0.12
    # small triangle side 2/3 with L=1
    assert up["P_D2_small_side_2_3_scale1"] == [[2, "1/1"]]
    assert up["P_U2_small_side_2_3_scale1"] == [[2, "-2/3"], [3, "1/1"]]
    concl = sep["conclusion"]
    assert concl["status"].startswith("unconditional counterexample within the declared finite-metric axiom class GP1-GP8")
    assert "persists" in concl["local_filtering_loophole"]
    assert "does not eliminate" in concl["local_filtering_loophole"]
    assert "not the particular Euclidean spectral-flat assignment P_E" in concl["scope_limitation"]
    assert "no balanced separation" in concl["balanced_status"]


def test_balanced_blindness_negative():
    b = RESULTS["balanced_blindness"]
    assert all(b["equalities"].values())
    assert b["all_balanced_pairs_equal_price"] is True
    rows = b["rows"]
    assert rows["Y_3=Delta_3"]["spectra_party0"] == ["1/3", "1/3", "1/3"]
    assert rows["U_3=cw_2"]["spectra_party0"] == ["1/3", "1/3", "1/3"]
    for name in ["Delta_4", "M_2", "2GHZ", "3EPR"]:
        assert rows[name]["spectra_party0"] == ["1/4", "1/4", "1/4", "1/4"]
        assert rows[name]["balanced_maximally_mixed"] is True
    assert "no balanced separation" in b["honest_negative"]


def test_cvz_geometric_price_construction():
    con = RESULTS["cvz_geometric_price_construction"]
    assert "every 3-point metric space" in con["theorem"]
    assert len(con["theta_rows"]) == 4
    for row in con["theta_rows"]:
        assert row["delta_J_equals_1"] is True
        assert row["sum_pair_deltas_equals_2"] is True
        assert all(row["metric_triangle_inequalities"].values())
    for row in con["star_decomposition_valid_rows"]:
        assert row["p_nonnegative"] is True
        assert row["reconstruction_ok"] is True
        assert row["half_perimeter_equals_sum_p"] is True
        assert all(F(x) >= 0 for x in row["p"])
        assert sum(F(x) for x in row["normalized_theta"]) == F(1)
    for row in con["star_decomposition_invalid_rows"]:
        assert row["some_p_negative"] is True
    scan = con["bounded_integer_scan_1_to_6"]
    assert scan["failures"] == 0
    assert scan["decompositions_ok"] == scan["triangle_triples_checked"] == 156
    # unit equilateral star decomposition
    eq = [r for r in con["star_decomposition_valid_rows"] if r["name"] == "equilateral_unit"][0]
    assert eq["p"] == ["1/2", "1/2", "1/2"]
    assert eq["normalized_theta"] == ["1/3", "1/3", "1/3"]
    audit = {row["axiom"]: row for row in con["axiom_audit_GP1_GP8"]}
    assert len(audit) == 8
    assert all(row["satisfied"] is True for row in audit.values())


def test_realizability_perimeter_and_star_metrics():
    r = RESULTS["realizability_and_obstruction"]
    assert "perimeter identity" in r["theorem_perimeter_identity"] or "Perimeter" in r["theorem_perimeter_identity"]
    mp = r["free_model_perimeter_failure"]
    assert mp["all_base_inequalities_ok"] is True
    assert mp["derived_failures"] == 0
    assert mp["fails_perimeter_identity"] is True
    assert mp["sum_delta_pairs"] == "3"
    assert mp["euclidean_mean_width_required_sum"] == "2"
    ml = r["free_model_lower_endpoint"]
    assert ml["all_base_inequalities_ok"] is True
    assert ml["sum_delta_pairs"] == "3/2"
    poly = r["pair_delta_feasible_polytope"]
    assert poly["possible_sums_of_pair_deltas"] == ["3/2", "2", "3"]
    assert poly["min_sum"] == "3/2" and poly["max_sum"] == "3"
    assert len(poly["vertices"]) == 5
    crit = r["realizability_criterion"]
    rows = {x["family"]: x for x in crit["known_family_table"]}
    for fam in ["flattening_rank_cut_0|12", "gauge_point_zeta_0", "CVZ_uniform",
                "CVZ_nonuniform_1/2_1/3_1/6", "CVZ_boundary_1_0_0"]:
        assert rows[fam]["sum"] == "2"
        assert rows[fam]["H1_holds"] is True
        assert rows[fam]["H2_perimeter_identity"] is True
        assert rows[fam]["Euclidean_3pt_realizable"] is True
    assert rows["free_semiring_model_B"]["H2_perimeter_identity"] is False
    assert rows["free_semiring_model_B"]["Euclidean_3pt_realizable"] is False
    assert rows["free_semiring_model_A"]["H1_holds"] is False
    assert "(H1)" in crit["minimal_extra_hypotheses_for_euclidean_3pt"]


def test_transport_and_ordinary_sum():
    tr = RESULTS["transport_and_ordinary_sum"]
    assert tr["all_transport_ok"] is True
    assert len(tr["transport_rows"]) == 7
    cases = {row["case"] for row in tr["transport_rows"]}
    assert "GHZ_3_move_party0_to_party1" in cases
    assert "W=U_2_move_party0_to_party1" in cases
    assert "Y_3=Delta_3_move_party0_to_party1" in cases
    assert "D_2_move_party0_to_party1" in cases
    for row in tr["transport_rows"]:
        assert row["ok"] is True
    osu = tr["ordinary_sum"]
    assert all(row["ok"] for row in osu["rank_rows"])
    assert osu["diagonal_example"]["ok"] is True


def test_four_point_star_and_degenerate_spaces():
    deg = RESULTS["degenerate_and_star_geometry"]
    fs = deg["four_point_star"]
    assert fs["triangle_inequalities_hold"] is True
    assert fs["cayley_menger_determinant"] == "-32"
    assert fs["cayley_menger_nonzero"] is True
    assert fs["planar_euclidean_embeddable"] is False
    c4 = fs["cvz_4party_construction"]
    assert c4["distances_match_delta_pairs"] is True
    assert c4["pseudometric_triangle_inequalities"] is True
    assert c4["weights_center_zero"]["o"] == "0"
    assert deg["two_point_degenerate"]["positive_distance"].startswith("unique rank price")
    td = deg["three_point_degenerate_pseudometric"]
    assert td["delta_pairs"] == {"01": "1", "02": "1", "12": "0"}


def test_scope_and_source_status():
    st = RESULTS["source_and_round17_status"]
    ids = {s["id"] for s in st["primary_sources"]}
    assert {"CVZ", "Strassen", "OpenAI-Euclidean-preprint", "Round16-Round17-repo"} <= ids
    openai = [s for s in st["primary_sources"] if s["id"] == "OpenAI-Euclidean-preprint"][0]
    assert "UNVERIFIED PREPRINT" in openai["status"]
    assert "1709.07851v3" in st["primary_sources"][0]["citation"]
    assert "10.1090/jams/996" in st["primary_sources"][0]["citation"]
    cons = st["round17_consistency"]
    assert len(cons["prior_results_preserved"]) >= 4
    assert len(cons["honest_gaps_open"]) >= 5
    assert "P_E" in cons["new_scope"]
    assert "P1" in st["until_round17_open_map"]
    assert "P2" in st["until_round17_open_map"]
    summ = RESULTS["summary"]
    assert summ["separation_values"]["gap_positive"] is True
    assert summ["counts"]["bounded_integer_scan"] == 156
    assert summ["counts"]["padding_subset_degree_checks"] == 84
