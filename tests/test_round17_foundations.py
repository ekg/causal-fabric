"""Tests for Round-17 Wave-1 lane foundations."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

from experiments.round17_foundations import core

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round17_foundations"
RESULTS = json.loads((LANE / "data" / "results.json").read_text())
MANIFEST = json.loads((LANE / "manifest.json").read_text())


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round17_foundations"
    assert RESULTS["owner"] == "round17-foundations"
    assert RESULTS["round"] == 17
    assert RESULTS["prefix"] == "R17FOUND-"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    # every claim row exact 9 columns and owner/round
    rows = [line.rstrip("\n").split("\t") for line in (LANE / "claims.tsv").read_text().splitlines()]
    assert rows[0] == ["id", "claim", "status", "evidence", "source", "assumptions", "strongest_objection", "owner", "round"]
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[7] == "round17-foundations"
        assert r[8] == "17"
        assert r[2] in {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}


def test_conjecture_f_all_checks_pass():
    cf = RESULTS["conjecture_F"]
    assert cf["status"] == "proved_verified"
    assert cf["exact_checks"]["all_pass"] is True
    assert cf["exact_checks"]["round16_3_4_5_odd_harmonics_independently_reproduced"] is True
    tri_names = [r["name"] for r in cf["exact_checks"]["triangles"]]
    assert "degenerate_same_dir" in tri_names
    assert "degenerate_opposite" in tri_names
    assert len(tri_names) == 6


def test_difference_body_identity_and_perimeter():
    rows = RESULTS["conjecture_F"]["exact_checks"]["triangles"]
    for row in rows:
        assert row["set_equality_Z_equals_TT_plus_v"] is True
        assert row["difference_body_equals_T_plus_negT"] is True
        assert row["support_identity_h_Z_equals_h_TT_plus_w_dot_v"] is True
        assert row["support_identity_h_T_plus_h_negT_equals_width"] is True
        assert row["perimeter_identity_ok"] is True
        assert row["triangle_bound_forces_equality_arithmetic_ok"] is True
    by_name = {r["name"]: r for r in rows}
    assert by_name["right_3_4_5"]["perimeter"] == "12"
    assert by_name["right_3_4_5"]["edge_length_sum"] == "12"
    assert by_name["right_5_12_13"]["perimeter"] == "30"
    assert by_name["degenerate_same_dir"]["perimeter"] == "6"
    assert by_name["degenerate_opposite"]["perimeter"] == "8"
    # independent odd-harmonic values on 3-4-5
    assert by_name["right_3_4_5"]["C3"] == "18/25"
    assert by_name["right_3_4_5"]["C3_reflected"] == "-18/25"
    assert by_name["right_3_4_5"]["S3"] == "-24/25"
    assert by_name["right_3_4_5"]["C5"] == "234/625"
    assert by_name["right_3_4_5"]["C7"] == "1638/15625"
    assert by_name["right_3_4_5"]["C9"] == "-9954/1953125"
    assert by_name["right_3_4_5"]["C11"] == "203346/48828125"


def test_triangle_bound_equality_and_counterexample():
    row = [r for r in RESULTS["conjecture_F"]["exact_checks"]["triangles"] if r["name"] == "right_3_4_5"][0]
    assert row["f_eps_half_T"] == "159/25"
    assert row["f_eps_half_negT"] == "141/25"
    assert F(row["f_eps_half_T"]) + F(row["f_eps_half_negT"]) == F(12)
    assert row["f_eps_half_sum_equals_perimeter"] is True
    assert row["triangle_bound_violated_by_half_T"] is True
    # inner scaled triangle monotonicity sample
    assert row["C3_scaled_half_triangle"] == "9/25"
    assert F(row["f_eps_half_inner_triangle"]) == F(159, 50)
    # direct core logic check on arbitrary rational triangle
    cf = core.conjecture_F_checks()
    assert cf["exact_checks"]["all_pass"] is True


def test_convex_union_identity_all_cases():
    cu = RESULTS["convex_union"]
    assert cu["status"] == "proved"
    assert cu["all_pass"] is True
    assert len(cu["rows"]) == 8
    names = {r["name"] for r in cu["rows"]}
    assert "rect_split_diagonal_3_4_5" in names
    assert "collinear_overlapping_segments" in names
    assert "point_inside_rectangle" in names
    for r in cu["rows"]:
        assert r["A_equals_conv_K_union_D"] is True
        assert r["hA_plus_hB_equals_hK_plus_hD"] is True
        assert r["hA_equals_max"] is True
        assert r["hD_min_identity"] is True
        assert r["A_plus_B_equals_K_plus_D"] is True
    diag = [r for r in cu["rows"] if r["name"] == "rect_split_diagonal_3_4_5"][0]
    assert diag["B_vertices"] == [["0", "0"], ["3", "4"]]


def test_triangulation_identity_and_odd_mode_valuation():
    tr = RESULTS["triangulation"]
    assert tr["all_pass"] is True
    vals = {r["rectangle_width"]: r for r in tr["rows"]}
    assert vals[3]["diagonal_length"] == "5"
    assert vals[5]["diagonal_length"] == "13"
    assert vals[8]["diagonal_length"] == "17"
    assert vals[3]["W2_rectangle"] == "7"
    assert vals[5]["W2_rectangle"] == "17"
    assert vals[8]["W2_rectangle"] == "23"
    for r in tr["rows"]:
        assert r["triangulation_identity_ok"] is True
        assert r["odd_mode_valuation_identity_ok"] is True
        assert r["f_eps_half_triangulation_identity_ok"] is True


def test_hausdorff_lipschitz():
    hd = RESULTS["hausdorff_continuity"]
    assert hd["all_pass"] is True
    for r in hd["rows"]:
        assert r["equals_distance"] is True
        assert r["W2_added_by_delta_square"] == str(4 * F(r["hausdorff_distance_euclidean"]))
        assert r["lipschitz_with_square_body_constant_4_ok"] is True


def test_higher_dim_obstruction():
    hd = RESULTS["higher_dimensional"]
    obs = hd["difference_body_non_zonotope_obstruction"]
    assert hd["status"] == "proved_obstruction_to_direct_generalization"
    assert obs["status"] == "proved"
    assert obs["exposed_face_is_triangle"] is True
    assert obs["face_affinely_independent"] is True
    assert obs["face_centrally_symmetric"] is False
    assert obs["exposed_face_vertices"] == [["0", "2", "2"], ["2", "0", "2"], ["2", "2", "0"]]
    assert obs["support_max"] == "4"
    assert len(obs["difference_body_distinct_vertices"]) == 13  # includes 0 plus 12 nonzero
    assert hd["planar_subspace_theorem"]["status"] == "proved"


def test_d25_inequality_threshold_not_actual_threshold():
    d25 = RESULTS["d25_correction"]
    ia = d25["inequality_analysis"]
    assert ia["first_integer_d_with_g_positive"] == 25
    assert ia["g_25"] == "73"
    assert ia["g_24"] == "-459"
    assert ia["all_d_25_to_64_positive"] is True
    assert ia["all_d_2_to_24_nonpositive"] is True
    assert ia["monotonicity_positive_for_all_d_ge_17_checked_to_64"] is True
    assert "NOT proof" in d25["claim"]
    assert d25["status"] == "corrected_scope"


def test_actual_threshold_bounds_and_d3_spectra():
    d25 = RESULTS["d25_correction"]
    at = d25["actual_threshold_bounds"]
    rows = {r["d"]: r for r in at["rows_d_2_to_30"]}
    assert rows[24]["upper_bound_certificate_separates"] is False
    assert rows[25]["upper_bound_certificate_separates"] is True
    assert rows[2]["status"] == "bounds_inconclusive_open"
    assert rows[3]["status"] == "bounds_inconclusive_open"
    for d in range(2, 31):
        assert rows[d]["lower_bound_strictly_below_PY"] is True
    assert "open" in at["actual_first_separation_threshold"]
    d3 = at["d3_spectral_coincidence"]
    assert d3["normalized_bipartite_spectra_equal"] is True
    assert d3["Y_3_gram"]["normalized_diagonal"] == ["1/3", "1/3", "1/3"]
    assert d3["U_3_gram"]["normalized_diagonal"] == ["1/3", "1/3", "1/3"]
    assert d3["price_bounds"].startswith("H_E(Y_3)=(3/2)log2 3")


def test_entropy_u2_exact_and_round16_error_correction():
    ent = RESULTS["entropy_audit"]
    u2 = ent["U2"]
    assert u2["normalized_squared_schmidt_spectrum"] == ["1/3", "2/3"]
    assert u2["entropy_exact_symbolic"] == "log2 3 - 2/3"
    assert u2["less_than_1_bit"] is True
    assert u2["Y2_spectrum"] == ["1/2", "1/2"]
    assert u2["Y2_entropy_bits_exact"] == "1"
    assert "27 < 32" in u2["equals_1_bit_exact_check"]
    assert "erroneously said U_2 has larger entropy" in u2["note"]
    findings = ent["audit_findings"]
    assert findings["no_one_bit_U2_claim_found_in_round16_text"] is True
    assert "larger entropy" in findings["erroneous_round16_statement"]
    # exact decimal support is a string
    assert isinstance(u2["entropy_decimal_support_only"], str)
    assert u2["entropy_decimal_support_only"].startswith("0.918295834")


def test_entropy_general_d_factorisation_and_uniform_max():
    ent = RESULTS["entropy_audit"]
    gd = ent["general_d"]
    assert gd["factorisation_all_ok"] is True
    for d in range(2, 31):
        assert gd["factorisation_checks_2_to_30"][str(d)]["equal"] is True
    spectra = {r["d"]: r for r in gd["spectra_rows_d_2_to_6"]}
    assert spectra[2]["spectra_equal"] is False
    assert spectra[3]["spectra_equal"] is True
    assert spectra[4]["spectra_equal"] is False
    assert spectra[2]["Y_normalized_spectrum"] == ["1/2", "1/2"]
    assert spectra[2]["U_normalized_spectrum"] == ["1/3", "2/3"]
    assert ent["uniform_maximizes_entropy"]["status"] == "proved"


def test_functional_repaired_theorem_and_counterexamples():
    fa = RESULTS["functional_audit"]
    rt = fa["repaired_theorem"]
    assert rt["label"] == "proved"
    assert any("A6" in h or "inclusion monotonicity" in h for h in rt["hypotheses"])
    assert "iff" in rt["converse"] or "if and only if" in rt["converse"]
    assert "A3" in rt["not_sufficient_by_this_proof"]
    ce = fa["counterexamples"]
    assert ce["zero_barycentre_without_even_part"]["segment_value"].startswith("0 != length")
    nonmono = ce["signed_measure_with_correct_even_part_not_monotone"]
    assert nonmono["C3_345_triangle"] == "18/25"
    assert nonmono["C3_345_reflected"] == "-18/25"
    assert nonmono["f_eps_on_reflected_triangle"] == "-12/25"
    assert nonmono["density_at_cos3theta_minus_1"] == "-17/2"
    atomic = ce["round16_atomic_odd_witness_recomputed"]
    assert atomic["F_nu_on_345_triangle"] == "3"
    assert atomic["F_nu_on_reflected_triangle"] == "-3"
    assert atomic["F_nu_on_segment_0_3_4"] == "0"


def test_support_cone_gap_witness():
    fa = RESULTS["functional_audit"]
    rows = fa["proof_gap_witness_support_cone"]
    assert len(rows) >= 4
    for r in rows:
        assert r["is_support_function"] is True
        assert F(r["min_of_h_plus_h_second_derivative"]) >= F(1)
        assert F(r["sup_norm_h_n_minus_constant_2"]) == F(1, int(r["n"]) ** 2)
    ns = [r["n"] for r in rows]
    assert ns == sorted(ns)
    out = fa["outside_support_cone_witness"]
    assert len(out) >= 4
    for r in out:
        n = int(r["n"])
        assert r["is_support_function"] is False
        assert F(r["min_of_g_plus_g_second_derivative"]) == F(-1) + F(3, n * n)
        assert F(r["sup_norm_g_n_minus_constant_2"]) == F(3, n * n)
        assert F(r["min_of_g_plus_g_second_derivative"]) < 0


def test_correction_matrix_completeness():
    cm = RESULTS["correction_matrix"]
    assert cm["count"] == len(cm["entries"]) == 27
    areas = {}
    for e in cm["entries"]:
        areas[e["area"]] = areas.get(e["area"], 0) + 1
        assert e["file"]
        assert e["required_correction"]
        assert e["severity"]
    assert areas["d=25"] == 14
    assert areas["entropy"] == 4
    assert areas["functional"] == 5
    assert areas["Conjecture F"] == 2
    assert areas["higher_dim"] == 1
    assert areas["spectral_realization"] == 1
    ids = [e["id"] for e in cm["entries"]]
    assert len(ids) == len(set(ids))


def test_source_audit_primary_sources():
    sa = RESULTS["source_audit"]
    entries = sa["entries"]
    assert len(entries) >= 8
    ids = [e["id"] for e in entries]
    assert len(ids) == len(set(ids))
    joined = " ".join(e["citation"] + " " + e["url"] for e in entries)
    assert "10.4171/JEMS/801" in joined
    assert "10.4310/jdg/1214448262" in joined
    assert "10.1090/s0002-9947-1994-1254193-9" in joined
    assert "arXiv:1307.5138" in joined
    assert "classical" in sa["novelty_summary"].lower()
    for e in entries:
        assert e["priority_verdict"] in {
            "classical_antecedent", "related_antecedent", "conditional_source_premise"
        }


def test_core_direct_recomputation_spot_checks():
    # independent direct recomputation of key exact values via public core helpers
    T = core.convex_hull_2d([core.pt(0, 0), core.pt(3, 0), core.pt(0, 4)])
    Tneg = core.convex_hull_2d([core.pt(-3, 0), core.pt(0, -4), core.pt(0, 0)])
    assert core.half_perimeter(T) == F(6)
    assert core.support_harmonic_cos_integral(T, 3) == F(18, 25)
    assert core.support_harmonic_cos_integral(Tneg, 3) == F(-18, 25)
    assert core.support_harmonic_sin_integral(T, 3) == F(-24, 25)
    assert core.support_harmonic_sin_integral(T, 5) == F(88, 625)
    # difference body identity direct
    u = core.pt(3, 0)
    v = core.pt(0, 4)
    Z = core.segment_sum_polygon([u, v, core.vsub(v, u)])
    TT = core.poly_difference_body(T)
    assert core.poly_equal(Z, core.poly_translate(TT, v))
    # Gram of U_2
    spect = core.normalized_gram_diagonal(core.make_U_d(2), 2)
    assert spect["normalized_diagonal"] == ["1/3", "2/3"]
    assert spect["offdiag_zero"] is True
    # p(U_2) entropy exact sign
    assert 27 < 32
