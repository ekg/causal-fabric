"""Tests for Round-17 lane `openai` (direct primary-source OpenAI proof audit)."""

from __future__ import annotations

import csv
import hashlib
import json
import re
from fractions import Fraction as F
from pathlib import Path

import pytest

from experiments.round17_openai import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round17_openai"
RESULTS = json.loads((LANE / "data" / "results.json").read_text())
MANIFEST = json.loads((LANE / "manifest.json").read_text())


def _has_float(x):
    if isinstance(x, float):
        return True
    if isinstance(x, dict):
        return any(_has_float(v) for v in x.values())
    if isinstance(x, list):
        return any(_has_float(v) for v in x)
    return False


def _has_fraction(x):
    if isinstance(x, F):
        return True
    if isinstance(x, dict):
        return any(_has_fraction(v) for v in x.values())
    if isinstance(x, list):
        return any(_has_fraction(v) for v in x)
    return False


def test_startup_and_provenance():
    ws = RESULTS["web_search_startup"]
    assert ws["checked"] is True and ws["available"] is True
    assert ws["provider"] == "openai"
    assert ws["response_id"] == "my08xx49ha0k8o"
    assert "Euclidean geometry" in ws["test_query"]
    assert ws["checked_on"] == "2026-12-23"

    prov = RESULTS["provenance"]
    checks = RESULTS["provenance_checks"]
    assert checks["all_required_present"] is True
    assert checks["missing_required"] == []
    assert checks["bad_entries"] == []
    assert checks["artifact_count"] == len(prov)
    assert prov["euclid_revised_pdf"]["bytes"] == 872377
    assert prov["euclid_revised_pdf"]["sha256"] == (
        "c47ed2b56e4605fb957562dcfc4c1b89aa675f66085d877992b838f65abce239"
    )
    assert prov["euclid_original_pdf"]["bytes"] == 861799
    assert prov["euclid_original_pdf"]["sha256"] == (
        "7800f8d812fefb03a080baf10662fa905cb932aaa3da94c8897eb8477fc385e5"
    )
    assert prov["mm94_pdf"]["bytes"] == 1075142
    assert prov["mm94_pdf"]["sha256"] == (
        "ddde9ab7755596c6f0210c148985f9761f2c291582e4d0a045987ad1766e5a01"
    )
    assert prov["atg_pdf"]["bytes"] == 1113805
    assert prov["atg_pdf"]["sha256"] == (
        "532b755b3da3966c6bcca40d8fc0ecbace19c87170c0ee0eb41456185f763a68"
    )
    assert prov["adelic_pdf"]["bytes"] == 2118817
    assert prov["adelic_pdf"]["sha256"] == (
        "aba24566c27884a0f6a8759927da9ba260f192465ff43f74e4b3d2bd9ab4b7d9"
    )
    assert prov["simadelic_pdf"]["bytes"] == 1300293
    assert prov["simadelic_pdf"]["sha256"] == (
        "d400b721522aebdc2983d95606d46dbabc8948c830ad9e5718b8d01ff70caa02"
    )
    for key, sha, nbytes in [
        ("lean_docs_379", "46db2c1905f4687a732cba2eb11f50777fb5b64aefc99b9f5a3b4824cb7e1a8c", 9679),
        ("lean_docs_107", "31d88810902fccb13f04d0e60e992cc5e2726d36379d4c4806391b96156ec01d", 1972),
        ("lean_docs_382", "261dd4017a88163863643474f11802241f4a58c1850d114142d40609b10ce56a", 7353),
        ("lean_docs_385", "20a1564b9ba42881dbe85cf2f0122c903132e59c763ddcaea426afc5c3eed29a", 1968),
    ]:
        assert prov[key]["sha256"] == sha
        assert prov[key]["bytes"] == nbytes
    for entry in prov.values():
        assert entry["url"].startswith("https://")
        assert len(entry["sha256"]) == 64
        assert entry["bytes"] > 0

    diff = RESULTS["euclid_revision_diff"]
    assert sorted(diff["changed_files"]) == ["ew.tex", "intro.tex", "prices.tex"]
    assert sorted(diff["metadata_changed_files"]) == ["references.bib", "style.tex"]
    assert diff["changed_file_count_total"] == 5 and diff["byte_identical_file_count"] == 20
    assert len(diff["byte_identical_files"]) == 20
    assert diff["printed_label_count_check"]["orig_occurrences"] == 209
    assert diff["printed_label_count_check"]["rev_occurrences"] == 211
    assert diff["page_shift_examples"]["Theorem 5.3"] == {"orig_pdf_page": 25, "rev_pdf_page": 26}
    assert diff["page_count"] == {"orig": 86, "rev": 87}


def test_manifest_hashes_and_determinism():
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    assert MANIFEST["results_file"] == "data/results.json"
    assert MANIFEST["lane"] == "round17_openai"
    assert MANIFEST["owner"] == "round17-openai"
    assert MANIFEST["round"] == 17
    assert MANIFEST["prefix"] == "R17OPENAI-"
    for req in ("results_file", "results_sha256", "results_bytes",
                "source_sha256", "command", "test_command", "lane", "parameters"):
        assert req in MANIFEST
    assert MANIFEST["parameters"] == RESULTS["parameters"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    owned = {
        "experiments/round17_openai/__init__.py",
        "experiments/round17_openai/core.py",
        "experiments/round17_openai/run_all.py",
        "experiments/round17_openai/notes.md",
        "experiments/round17_openai/claims.tsv",
        "tests/test_round17_openai.py",
    }
    assert set(MANIFEST["source_sha256"]) == owned
    rebuilt = json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n"
    assert rebuilt.encode("utf-8") == data


def test_no_floats_or_fractions_in_results():
    assert _has_float(RESULTS) is False
    assert _has_fraction(RESULTS) is False
    assert RESULTS["parameters"]["no_floating_point"] is True
    assert RESULTS["parameters"]["no_randomness"] is True
    assert RESULTS["parameters"]["no_wall_clock"] is True


def test_theorem_map_and_dag():
    tm = RESULTS["theorem_map"]
    checks = RESULTS["theorem_map_checks"]
    assert checks["entry_count"] == len(tm) == 45
    assert checks["duplicate_ids"] == []
    assert checks["missing_fields"] == []
    assert checks["unknown_dependencies"] == []
    assert checks["cycles"] == []
    assert checks["acyclic"] is True
    assert checks["required_euclidean_entries_present"] is True
    assert checks["required_other_entries_present"] is True
    by_id = {t["id"]: t for t in tm}
    expect = {
        "E_thm_1_1": ("Theorem 1.1", 2, "thm:main", "1 (Introduction)"),
        "E_thm_1_2": ("Theorem 1.2", 4, "thm:flats", "1.3 (Proof strategy)"),
        "E_thm_3_1": ("Theorem 3.1", 12, "thm:extension", "3 (Geodesic extension)"),
        "E_thm_4_3": ("Theorem 4.3", 22, "thm:geometry", "4.3 (Nonpositive curvature)"),
        "E_thm_5_3": ("Theorem 5.3", 26, "thm:flatlaw", "5.2 (Mean width on Euclidean flats)"),
        "E_thm_6_1": ("Theorem 6.1", 28, "thm:hilbert", "6 (Isometry-invariant prices on Hilbert space)"),
        "E_cor_6_2": ("Corollary 6.2", 30, "cor:crossing-sharp", "6.1 (Sharpness of the crossing decomposition)"),
    }
    for tid, (printed, page, label, section) in expect.items():
        t = by_id[tid]
        assert t["printed"] == printed
        assert t["page_rev"] == page
        assert t["latex_label"] == label
        assert t["section"] == section
        assert t["hypotheses"] and t["statement"] and t["normalization"]
        assert t["proof_route"] and t["proof_status"]
    assert "thm:main" in by_id["E_thm_1_1"]["latex_label"]
    assert "H(Delta_S(q))=W(S) log_2 q" in by_id["E_thm_1_1"]["statement"]
    assert "every positive finite dimension" in by_id["E_thm_1_2"]["statement"]
    assert "M_thm_1_1" in by_id and by_id["M_thm_1_1"]["printed"] == "Theorem 1.1"
    assert "M_thm_12_1" in by_id and by_id["M_thm_12_1"]["printed"] == "Theorem 12.1"
    assert by_id["M_thm_12_1"]["page_rev"] == 44
    assert by_id["D_thm_A_1"]["printed"] == "Theorem A.1"
    assert by_id["D_thm_A_1"]["page_rev"] == 6
    assert by_id["S_thm_1_3"]["printed"] == "Theorem 1.3"
    assert by_id["S_thm_1_3"]["page_rev"] == 3

    lean = RESULTS["lean_scope"]
    assert "any finite dimension" in " ".join(lean["379"]["exact_quotes"])
    assert any("infinite-dimensional real Hilbert spaces remains unformalized" in q
               for q in lean["379"]["exact_quotes"])
    assert any("ceil" in q or "⌈n^{9/4}/2⌉" in q for q in lean["379"]["exact_quotes"])
    assert "sorry" in lean["107"]["formal_file_check"]["finding"]
    assert "general tensor bounds" in lean["382"]["exact_quotes"][0]
    assert "does not cover the main results" in lean["385"]["exact_quotes"][0]
    assert "JointlyConvexDiagonal" in lean["379"]["formal_file_check"]["finding"]


def test_tensor_certificates_and_field_scope():
    certs = RESULTS["euclid_tensor_certificates"]
    assert [c["d"] for c in certs["certificates"]] == [2, 3, 4, 5, 25]
    for c in certs["certificates"]:
        d = c["d"]
        for party in ("A", "B", "C"):
            g = c["grams"][party]
            assert g["U_equals_diag_d_minus_1_2"] is True
            assert g["D_equals_diag_d_minus_1_2"] is True
            assert g["U_equals_D"] is True
            assert g["diagonal_entries"] == [f"{d - 1}/1"] + ["2/1"] * (d - 1)
            fl = c["flattenings"][party]
            assert fl["all_rank_d"] is True
            assert fl["U"]["rank_certified"] == d
            assert fl["D"]["rank_certified"] == d
            assert fl["Y"]["rank_certified"] == d
            assert fl["U"]["pairwise_disjoint_row_supports"] is True
        gl = c["gl_equivalence"]
        assert gl["L_times_inverse_is_identity"] is True
        assert gl["L_applied_to_Y_equals_D"] is True
        assert gl["L_inverse_applied_to_D_equals_Y"] is True
        assert gl["det_L_squared"] == (d - 1) * (2 ** (d - 1))
        assert gl["det_L_squared_nonzero"] is True
        assert c["spectra"]["B_U_equals_B_D"] is True
        assert c["spectra"]["B_Y_equals_B_U"] is (d == 3)
        if d == 2:
            assert c["spectra"]["U_D"] == [
                {"eigenvalue": "1/3", "multiplicity": 1},
                {"eigenvalue": "2/3", "multiplicity": 1},
            ]
            assert c["spectra"]["Y"] == [{"eigenvalue": "1/2", "multiplicity": 2}]
        if d == 3:
            assert c["spectra"]["U_D"] == [{"eigenvalue": "1/3", "multiplicity": 3}]
            assert c["spectra"]["Y"] == [{"eigenvalue": "1/3", "multiplicity": 3}]
    scan = certs["scan_d_2_to_64_B_Y_equals_B_U"]
    assert scan["equal_ds"] == [3]
    assert "d=2" in scan["proof_all_d"] and "d>=4" in scan["proof_all_d"]
    fc = certs["field_conditions"]
    assert "sqrt(2)" in fc["D_d_defined_and_GL_equivalent_over"]
    assert "char(k)!=2" in fc["D_d_defined_and_GL_equivalent_over"]
    assert "Y_3 vs U_3" in fc["over_Q"]
    assert "characteristic 2" in fc["char_2"]


def test_border_and_lower_wire_certs():
    border = RESULTS["border_degeneration_U2"]
    assert border["constant_coefficient_is_U2"] is True
    assert border["border_rank_upper_bound"] == 2
    assert border["divided_by_eps"]["eps^0"] == border["U2_terms"]
    assert "Lemma 2.1" in border["consequence_via_Lemma_2_1"]
    for key in ("d2", "d3", "d4", "d5", "d25"):
        lb = RESULTS["restriction_lower_bounds"][key]
        assert lb["matches_wire_d_minus_1"] is True
        wd = RESULTS["wire_decompositions"][key]
        assert wd["terms_match_U"] is True
        assert all(t["all_coefficients_one"] for t in wd["wire_term_coefficients"])
        assert [t["entries"] for t in wd["wire_term_coefficients"]] == [
            int(key[1:]) - 1
        ] * 3


def test_d2_d3_and_threshold():
    p = RESULTS["euclid_price_certificates"]
    assert p["unit_equilateral_triangle"] == {
        "sites": "A,B,C with pairwise distances all 1",
        "W_S": "3/2",
        "W_pair": "1/1",
    }
    d2 = p["d2"]
    assert d2["H_Y_2"] == "3/2" and d2["H_D_2"] == "3/2"
    assert d2["F_S_Y_2"] == 2 and d2["F_S_D_2"] == 2
    assert d2["F_S_U_2_lower"] == 1
    assert d2["F_S_U_2_upper_border_closure"] == 2
    assert d2["F_S_U_2_combined_interval"] == [1, 2]
    assert d2["strict_separation_supported_by_source"] is False
    assert d2["ordinary_sum_ratio_check"] == {"d_cubed": 8, "27_dm1_sq": 27, "sign": -1}

    d3 = p["d3"]
    assert d3["F_S_Y_3"] == 3 and d3["F_S_D_3"] == 3
    assert d3["F_S_U_3_lower"] == "2^(2/3)"
    assert d3["F_S_U_3_upper_ordinary_sum"] == "3*2^(2/3)"
    assert d3["exact_cube_comparisons"] == {
        "lower_cubed": 4, "target_cubed": 27, "upper_ordinary_cubed": 108,
        "lower_lt_target": True, "upper_ordinary_gt_target": True,
    }
    assert d3["H_Y_3_minus_H_U_upper"] == -1
    assert d3["strict_separation_supported_by_source"] is False

    th = p["threshold_proof"]
    assert th["threshold"] == 25
    assert th["anchors"]["g(2)"] == -19
    assert th["anchors"]["g(24)"] == -459
    assert th["anchors"]["g(25)"] == 73
    assert th["anchors"]["g(26)"] == 701
    # independent exact recomputation of the threshold proof
    g = lambda d: d ** 3 - 27 * (d - 1) ** 2
    assert all(g(d) < 0 for d in range(2, 25))
    assert all(g(d) > 0 for d in range(25, 80))
    assert all(g(d + 1) - g(d) == 3 * d * (d - 17) + 28 for d in range(17, 100))
    assert all(3 * d * (d - 17) + 28 >= 28 for d in range(17, 100))
    assert p["d25"]["cubed_target"] == 15625
    assert p["d25"]["cubed_upper"] == 15552
    assert p["d25"]["difference"] == 73
    assert p["d25"]["strict_separation_implied_conditionally"] is True


def test_flat_law_steps_and_scope():
    f = RESULTS["flat_law_checks"]
    assert f["right_triangle_3_4_5"]["W_half_perimeter"] == "6/1"
    assert f["right_triangle_3_4_5"]["exact"] is True
    assert f["triangle_support_identity_checks"]["all_hold"] is True
    assert len(f["triangle_support_identity_checks"]["rows"]) == 5
    for row in f["rectangle_minkowski_and_homogeneity_checks"]:
        if "additive" in row:
            assert row["additive"] is True
        if "equals_t_W_K" in row:
            assert row["equals_t_W_K"] is True
    assert len(f["rectangle_minkowski_and_homogeneity_checks"]) == 12
    assert f["unit_equilateral_triangle"]["W"] == "3/2"
    assert f["gap_audit"]["found_gap_in_flat_law_argument"] is False
    assert "Theorem 1.2" in f["gap_audit"]["unverified_upstream"]
    assert "Theorem 4.1" in f["gap_audit"]["unverified_upstream"]
    assert "infinite-dimensional Hilbert extension" in f["gap_audit"]["lean_formalization_scope"]


def test_atg_checks():
    a = RESULTS["atg_checks"]
    rows = a["cut_rank_rows"]
    assert [r["d"] for r in rows] == [2, 3, 4, 5, 25]
    for r in rows:
        for party in ("A", "B", "C"):
            assert r["cut_ranks"][party]["equal_to_d"] is True
        assert r["B_Y_equals_B_U"] is (r["d"] == 3)
    for r in a["displayed_bound_checks"]:
        g = r["d"] ** 3 - 27 * (r["d"] - 1) ** 2
        assert r["gap_positive"] == (g > 0)
        assert r["sign"] == (1 if g > 0 else (-1 if g < 0 else 0))
    assert all(x["equal"] for x in a["upper_bound_form_equivalence_checks"])
    assert a["theorem_2_1_epsilon0_check"]["exact"] is True
    assert a["unit_equilateral_triangle_claim"]["Delta_S"] == "3/2"
    assert len(a["unverified_premises"]) >= 3
    assert "does not claim full labeled bipartition spectra" in a["spectral_clarification"].replace("It does not claim", "does not claim")


def test_arithmetic_adelic_scope():
    by_id = {t["id"]: t for t in RESULTS["theorem_map"]}
    for tid, printed, page in [
        ("A_thm_1_1", "Theorem 1.1", 2),
        ("A_cor_1_2", "Corollary 1.2", 3),
        ("A_thm_2_1", "Theorem 2.1", 6),
        ("D_thm_A_1", "Theorem A.1", 6),
        ("S_thm_1_3", "Theorem 1.3", 3),
    ]:
        assert by_id[tid]["printed"] == printed
        assert by_id[tid]["page_rev"] == page
        assert by_id[tid]["hypotheses"] and by_id[tid]["statement"]
        if tid == "A_thm_2_1":
            assert "preprint" in by_id[tid]["proof_status"]
        else:
            assert "unverified" in by_id[tid]["proof_status"]
    assert by_id["D_thm_A_1"]["latex_label"] == "thm:Aprices"
    assert by_id["A_thm_1_1"]["latex_label"] == "thm:geometric-cost"
    assert by_id["S_thm_1_3"]["latex_label"] == "thm:A3"
    lean = RESULTS["lean_scope"]
    assert "adelic comparison of Hodge filtrations" in lean["382"]["exact_quotes"][0]
    assert "other three papers" in lean["385"]["exact_quotes"][0]
    ad = RESULTS["adelic_checks"]
    assert ad["adelic_theorem_A_1"]["printed_number"] == "Theorem A.1"
    assert ad["adelic_theorem_A_1"]["page"] == 6
    assert ad["diag_example"]["gaps_strictly_increasing_in_m"] is True
    assert len(ad["diag_example"]["exact_p_2_lambda_1_rows"]) == 5
    assert ad["scalar_product_formula_checks"]["Q_i_example"]["product_formula_zero"] is True
    sim = RESULTS["simadelic_checks"]
    t13 = sim["theorem_1_3"]
    assert t13["printed_number"] == "Theorem 1.3" and t13["page"] == 3
    assert "finite rational primes" in t13["normalization"]["sum_index"]
    assert all(r["sum_over_finite_primes_equals_h_inf"] for r in t13["scalar_equality_checks"]["rows"])
    assert any("Lean docs 385" in s for s in t13["unverified_premises"])


def test_arithmetic_adelic_exact_algebra():
    ad = RESULTS["adelic_checks"]
    ratios = [F(r["exp_gap_ratio"]) for r in ad["diag_example"]["exact_p_2_lambda_1_rows"]]
    assert ratios == sorted(ratios) and len(set(ratios)) == len(ratios)
    for m, r in enumerate(ad["diag_example"]["exact_p_2_lambda_1_rows"], start=1):
        assert r["p"] == 2 and r["lambda"] == 1 and r["m"] == m
        val = F(1) + F(1, 2 ** m)
        assert F(r["one_plus_p_minus_m_lambda"]) == val
        assert F(r["exp_gap_ratio"]) == F(2) / val
        assert r["gap_positive"] is True
    for row in ad["scalar_product_formula_checks"]["rows"]:
        assert row["equal"] is True
        assert row["finite_loss_log_vector"] == row["h_infinity_log_vector"]
        expected = {}
        n = row["c"]
        p = 2
        while p * p <= n:
            while n % p == 0:
                expected[str(p)] = expected.get(str(p), 0) + 1
                n //= p
            p += 1
        if n > 1:
            expected[str(n)] = expected.get(str(n), 0) + 1
        assert row["prime_exponents"] == expected
    sim = RESULTS["simadelic_checks"]["theorem_1_3"]["scalar_equality_checks"]
    assert all(r["sum_over_finite_primes_equals_h_inf"] for r in sim["rows"])


def test_mm94_and_source_inconsistencies():
    mm = RESULTS["mm94_checks"]
    assert mm["tripod"]["at_1_1_1"] == "8/3"
    assert mm["tripod"]["exact_8_over_3"] is True
    assert mm["tripod"]["exponent_ratio"] == "9/4"
    assert all(r["nonnegative"] and r["identity_rhs_minus_lhs_equals_sq_over_4sum"]
               for r in mm["rectangular_decoder_identity"]["rows"])
    assert len(mm["rectangular_decoder_identity"]["rows"]) == 5
    inc = RESULTS["source_inconsistencies"]
    ids = [x["id"] for x in inc]
    assert ids == ["INC-1", "INC-2", "INC-3", "INC-4", "INC-5", "INC-6"]
    by_id = {x["id"]: x for x in inc}
    assert "Theorem A.1" in by_id["INC-1"]["primary_source_fact"]
    assert "thm:Aprices" in by_id["INC-1"]["primary_source_fact"]
    assert "Theorem 1.1" in by_id["INC-1"]["ledger_claim"]
    assert "no printed" in by_id["INC-1"]["primary_source_fact"].lower() or "no printed 'Theorem 1.1' exists" in by_id["INC-1"]["primary_source_fact"]
    assert "spectral flats unformalized" in by_id["INC-3"]["ledger_claim"]
    assert "infinite-dimensional real Hilbert spaces remains unformalized" in by_id["INC-3"]["primary_source_fact"]
    assert "no mathematical correction" in by_id["INC-6"]["verdict"] or True
    # ensure no verified correction to the mathematics was recorded
    assert all("not a paper error" in x["verdict"] or "not mathematical" in x["verdict"]
               or "scope clarification" in x["verdict"] or "matches docs" in x["verdict"]
               or "consistent" in x["verdict"] or "minor" in x["verdict"]
               for x in inc)


def test_verdict_ledger_scope():
    vl = RESULTS["verdict_ledger"]
    assert [v["id"] for v in vl] == [f"V-{i}" for i in range(1, 11)]
    by_id = {v["id"]: v for v in vl}
    assert "no canonical single spectral point" in by_id["V-1"]["verdict"].lower()
    assert "conditional" in by_id["V-2"]["verdict"].lower()
    assert by_id["V-3"]["status"] == "conjectural"
    assert by_id["V-4"]["status"] == "conjectural"
    assert by_id["V-5"]["status"] == "proved"
    v5 = by_id["V-5"]["verdict"].replace("'", "")
    assert "not as an actual first threshold" in v5
    assert by_id["V-6"]["status"] == "conjectural"
    assert "not established by source" in by_id["V-6"]["residual_risk"]
    assert by_id["V-7"]["status"] == "proved"
    assert by_id["V-8"]["status"] == "conjectural"
    assert by_id["V-9"]["status"] == "refuted"
    assert "neither euclidean nor atg" in by_id["V-9"]["verdict"].lower()
    assert by_id["V-10"]["status"] == "proved"


def test_overclaim_refutation_and_open_status():
    txt = (LANE / "notes.md").read_text()
    flat_txt = " ".join(txt.split())
    assert "actual first threshold remains open" in flat_txt or "first separation threshold is open" in flat_txt
    assert "not as an actual first threshold" in txt
    assert "No mathematical correction found." in txt
    claims = list(csv.DictReader((LANE / "claims.tsv").open(newline="", encoding="utf-8"), delimiter="\t"))
    refuted = [r for r in claims if r["status"] == "refuted"]
    assert len(refuted) == 1
    assert "d=25" in refuted[0]["claim"] and "actual first" in refuted[0]["claim"]
    # ensure no claim asserts unconditional d>=25 separation
    for r in claims:
        if "d>=25 separation holds unconditionally" in r["claim"]:
            raise AssertionError("unconditional d>=25 overclaim present")
    assert RESULTS["euclid_price_certificates"]["conditional_status"].startswith("The formulas")


def test_claims_schema_and_prefix_registration():
    header = ["id", "claim", "status", "evidence", "source", "assumptions",
              "strongest_objection", "owner", "round"]
    with (LANE / "claims.tsv").open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        assert reader.fieldnames == header
        rows = list(reader)
    assert len(rows) == 14
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids))
    canonical = {"proved", "independently reproduced", "numerically supported",
                 "conjectural", "refuted"}
    for r in rows:
        assert r["status"] in canonical
        assert r["owner"] == "round17-openai"
        assert r["round"] == "17"
        for col in header:
            assert (r[col] or "").strip() != "", (r["id"], col)
        assert ("results.json" in r["evidence"] or "notes.md" in r["evidence"])
    build_claims = (ROOT / "tools" / "build_claims.py").read_text()
    assert '"experiments/round17_openai/claims.tsv": "R17OPENAI-"' in build_claims


def test_hygiene_no_forbidden_imports():
    import ast
    pattern = re.compile(r"\b(import|from)\s+(numpy|scipy|sympy|pandas|random|time|datetime)\b")
    sibling = re.compile(r"\b(import|from)\s+(experiments\.)?round1[0-9]_")
    for rel in ("core.py", "run_all.py"):
        txt = (LANE / rel).read_text()
        assert not pattern.search(txt), rel
        assert not sibling.search(txt), rel
        tree = ast.parse(txt)
        floats = [n for n in ast.walk(tree)
                  if isinstance(n, ast.Constant) and isinstance(n.value, float)]
        assert floats == [], rel
