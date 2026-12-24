"""Tests for the Round-18 lane ``round18_algebraic_asymptotic``."""

from __future__ import annotations

import ast
import hashlib
import json
from fractions import Fraction
from pathlib import Path

import pytest

from experiments.round18_algebraic_asymptotic import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round18_algebraic_asymptotic"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"


def _load():
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


def _manifest():
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def test_schema_manifest_and_claim_ledger():
    res = _load()
    man = _manifest()
    assert res["lane"] == "round18_algebraic_asymptotic"
    assert res["owner"] == "round18-algebraic-asymptotic"
    assert res["round"] == 18
    assert res["prefix"] == "R18ALAS-"
    assert res["summary"]["all_checks_passed"] is True
    assert res["summary"]["failed_checks"] == []
    assert res["summary"]["check_count"] == len(res["checks"]) == 11
    assert res["summary"]["claim_count"] == 16
    assert len(man["claim_ids"]) == 16
    assert man["claim_count"] == 16
    assert man["check_count"] == 11
    assert man["prefix"] == "R18ALAS-"
    assert man["owner"] == "round18-algebraic-asymptotic"
    # manifest hashes against committed owned files
    for rel, digest in man["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == digest, rel
    res_bytes = RESULTS_PATH.read_bytes()
    assert man["results_sha256"] == hashlib.sha256(res_bytes).hexdigest()
    assert man["results_bytes"] == len(res_bytes)
    # claim ledger schema
    lines = [ln for ln in CLAIMS_PATH.read_text(encoding="utf-8").splitlines() if ln.strip()]
    header = lines[0].split("\t")
    assert header == ["id", "claim", "status", "evidence", "source", "assumptions",
                      "strongest_objection", "owner", "round"]
    allowed_status = {"proved", "independently reproduced", "conditional", "open", "refuted"}
    ids = []
    for ln in lines[1:]:
        cols = ln.split("\t")
        assert len(cols) == 9, ln[:80]
        assert cols[0].startswith("R18ALAS-")
        assert cols[2] in allowed_status, cols[2]
        assert cols[7] == "round18-algebraic-asymptotic"
        assert cols[8] == "18"
        ids.append(cols[0])
    assert ids == man["claim_ids"]
    assert len(set(ids)) == 16


def test_deterministic_rebuild_matches_committed_results():
    committed = RESULTS_PATH.read_text(encoding="utf-8")
    rebuilt = json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n"
    assert rebuilt == committed


def test_no_floats_forbidden_imports_or_sibling_imports():
    lane_modules = [LANE_DIR / "__init__.py", LANE_DIR / "core.py",
                    LANE_DIR / "sections.py", LANE_DIR / "run_all.py"]
    forbidden_roots = {"numpy", "scipy", "torch", "random", "time", "datetime",
                       "secrets", "decimal", "sympy", "pandas", "jax"}
    for path in lane_modules:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant):
                assert not isinstance(node.value, float), (path, "float literal")
                assert not isinstance(node.value, complex), (path, "complex literal")
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".")[0]
                    assert root not in forbidden_roots, (path, alias.name)
                    assert not alias.name.startswith("experiments.round18_"), (path, alias.name)
                    assert not alias.name.startswith("experiments.round17_"), (path, alias.name)
            if isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                root = mod.split(".")[0]
                assert root not in forbidden_roots, (path, mod)
                if mod.startswith("experiments."):
                    assert mod.startswith("experiments.round18_algebraic_asymptotic") or mod == "experiments", (path, mod)
                if node.level > 0:
                    assert path.name != "core.py"
    # no floats in results JSON, no Fraction( text
    text = RESULTS_PATH.read_text(encoding="utf-8")
    assert "Fraction(" not in text

    def walk(x):
        if isinstance(x, float):
            raise AssertionError("float in results")
        if isinstance(x, dict):
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(json.loads(text))


def test_startup_provenance_and_quote_hashes():
    res = _load()
    prov = res["checks"]["sources_and_provenance"]["startup_provenance"]
    assert len(prov["web_search"]) >= 4
    assert len(prov["fetch_content"]) >= 8
    ids = {x["response_id"] for x in prov["web_search"] + prov["fetch_content"]}
    for rid in ("my0y5wjgue2tuw", "my0y5qoy5ao0lr", "my0y64woyyz9j6",
                "my0ym3s4xw81yg", "my0y61ylsoy7sg", "my0y64ll6xehnf",
                "my0y7pm4xyvch4", "my0yqox7tiffeh", "my0ysxhqw3c502"):
        assert rid in ids
    sources = res["checks"]["sources_and_provenance"]["primary_sources"]
    bykey = {s["key"]: s for s in sources}
    for key in ("CVZ17", "WZ25", "VBCLNWZ25", "SDW26", "ALP26", "GORDIENKO_SCHNABEL_2018"):
        assert key in bykey
        assert bykey[key]["url"] or bykey[key]["doi"]
    # verify declared quote hashes match texts
    for s in sources:
        for qk, h in s.get("theorem_quote_hashes", {}).items():
            txt = s["theorem_quote_texts"][qk]
            assert hashlib.sha256(txt.encode("ascii")).hexdigest() == h
    assert bykey["WZ25"]["theorem_quote_hashes"]["WZ_THM_4_22"]
    assert bykey["VBCLNWZ25"]["theorem_quote_hashes"]["VBCLNWZ_THM_1_4"]


def test_profiles_balance_and_power_closure():
    # independent recomputation, not only reading results.json
    for k, expected in ((0, [4, 4, 4]), (1, [4, 4, 4])):
        dims, supp, field = core.tensor_A_f2(2, k)
        prof = core.complete_profile(dims, supp, field)
        ranks = [prof[m]["rank"] for m in sorted(prof, key=lambda x: int(x))]
        assert ranks == expected
        assert all(prof[m]["flat"] for m in prof)
        bcc = core.balanced_concise_connected_report(dims, supp, field)
        assert bcc["concise"] and bcc["balanced"] and bcc["connected"]
    # D4 order 8 A
    dims, supp, field = core.tensor_A_d4()
    prof = core.complete_profile(dims, supp, field)
    assert [prof[m]["rank"] for m in sorted(prof, key=lambda x: int(x))] == [8, 8, 8]
    assert all(prof[m]["flat"] for m in prof)
    # Z3^2 over Q(zeta_3)
    dims, supp, field = core.tensor_A_z3sq(True)
    assert field == "QZ3"
    prof = core.complete_profile(dims, supp, field)
    assert [prof[m]["rank"] for m in sorted(prof, key=lambda x: int(x))] == [9, 9, 9]
    assert all(prof[m]["flat"] for m in prof)
    # 4-party T on F_2^2
    for k in (0, 1):
        dims, supp, field = core.tensor_T_f2(2, k)
        prof = core.complete_profile(dims, supp, field)
        assert [prof[m]["rank"] for m in sorted(prof, key=lambda x: int(x))] == [4, 4, 16, 4, 16, 4, 4]
        assert all(prof[m]["flat"] for m in prof)
        bcc = core.balanced_concise_connected_report(dims, supp, field)
        assert bcc["concise"] and bcc["balanced"] and bcc["connected"]
    # tensor powers n=2
    for k in (0, 1):
        pa = core.tensor_A_f2_power_check(2, k, 2)
        pt = core.tensor_T_f2_power_check(2, k, 2)
        assert pa["equal"] and pa["support_power"] == 256 and pa["all_unit_modulus"]
        assert pt["equal"] and pt["support_power"] == 256 and pt["all_unit_modulus"]
    recs = _load()["checks"]["profiles_and_tensor_power_closure"]["profile_records"]
    assert len(recs) == 12 and all(r["bcc_matches"] and r["profile_matches_theorem"] for r in recs)


def test_wedderburn_certificates_independent():
    recs = core.verify_all_representations()
    assert len(recs) == 10
    for r in recs:
        assert r["associativity_violations"] == 0
        assert r["rep_violations"] == 0
        assert r["centre_matches"] is True
        assert r["rep_basis_rank_matches"] is True
        assert r["centre_dim"] == r["centre_expected"]
    bykey = {r["key"]: r for r in recs}
    assert bykey["alg_F2_2_pauli"]["blocks"] == [2]
    assert bykey["alg_F2_2_pauli"]["centre_dim"] == 1
    assert bykey["alg_D4_trivial"]["blocks"] == [1, 1, 1, 1, 2]
    assert bykey["alg_D4_trivial"]["centre_dim"] == 5
    assert bykey["alg_Z3_2_nondeg"]["blocks"] == [3]
    assert bykey["alg_Z3_2_nondeg"]["centre_dim"] == 1
    assert bykey["alg_F2_4_k2"]["blocks"] == [4]
    assert bykey["alg_F2_4_k2"]["rep_basis_matrix_rank"] == 16
    results_recs = _load()["checks"]["wedderburn_algebra_certificates"]["records"]
    assert all(r["matches_expected"] for r in results_recs)


def test_single_copy_ranks_and_windows():
    st = core.strassen_7_term_check()
    assert st["term_count"] == 7 and st["reconstruction_equal"] is True
    assert st["reconstructed_support"] == 8
    assert core.alder_strassen_window(4, [1, 1, 1, 1])["exact"] is True
    w = core.alder_strassen_window(4, [2])
    assert w["alder_strassen_lower"] == 7 and w["upper"] == 7 and w["exact"]
    w = core.alder_strassen_window(8, [2, 2])
    assert w["alder_strassen_lower"] == 14 and w["exact"] is True
    w = core.alder_strassen_window(8, [1, 1, 1, 1, 2])
    assert w["alder_strassen_lower"] == 11 and w["upper"] == 11 and w["exact"]
    w = core.alder_strassen_window(9, [3])
    assert w["alder_strassen_lower"] == 17 and w["upper"] == 27 and w["exact"] is False
    w = core.alder_strassen_window(16, [4])
    assert w["alder_strassen_lower"] == 31 and w["upper"] == 49 and w["exact"] is False
    # family formula a+7b and unconditional rank gap
    for blocks, dim, rank in (([2], 4, 7), ([1, 1, 1, 1, 2], 8, 11), ([2, 2], 8, 14)):
        a = sum(1 for b in blocks if b == 1)
        b = sum(1 for b in blocks if b == 2)
        assert a + 7 * b == rank
        assert rank > dim
    res = _load()["checks"]["exact_single_copy_ranks"]
    assert res["passed"] is True
    assert res["alder_strassen_windows"]["alg_F2_2_pauli"]["matches_expected"] is True


def test_Q_tilde_and_R_tilde_theorems():
    recs = core.verify_all_representations()
    for r in recs:
        assert sum(b * b for b in r["blocks"]) == r["dim"]
    res = _load()["checks"]["exact_asymptotic_subrank"]
    assert res["passed"] is True
    for row in res["rows"]:
        assert row["Q_tilde"] == row["dim"] == row["sum_block_squares"]
        assert row["Q_tilde_matches_dim"] is True
    rres = _load()["checks"]["exact_asymptotic_rank_and_omega"]
    assert rres["passed"] is True
    forms = {row["key"]: row["expression"] for row in rres["rows"]}
    assert forms["alg_F2_2_pauli"] == "2^omega"
    assert forms["alg_D4_trivial"] == "4+2^omega"
    assert forms["alg_F2_3_k1"] == "2*2^omega"
    assert forms["alg_Z3_2_nondeg"] == "3^omega"
    assert forms["alg_F2_4_k2"] == "4^omega"
    # exact omega comparisons
    assert core.compare_omega_forms([1] * 8, [1, 1, 1, 1, 2]) == {
        "omega_eq_2_comparison": 0, "omega_gt_2_comparison": -1}
    assert core.compare_omega_forms([2], [1, 1, 1, 1]) == {
        "omega_eq_2_comparison": 0, "omega_gt_2_comparison": 1}
    assert core.compare_omega_forms([1] * 9, [3]) == {
        "omega_eq_2_comparison": 0, "omega_gt_2_comparison": -1}
    # invariant: order8 chain at omega=2 all equal 8, under omega>2 strict
    chain = _load()["checks"]["asymptotic_equivalence_criterion"]["order8_chain"]
    assert chain["Q_tilde_values"] == [8, 8, 8]
    assert chain["single_copy_ranks"] == [8, 11, 14]
    assert chain["distinct_classes_if_omega_gt_2"] is True
    assert "omega" in _load()["checks"]["asymptotic_equivalence_criterion"]["key_equivalence"]


def test_asymptotic_equivalence_scopes():
    res = _load()["checks"]["asymptotic_equivalence_criterion"]
    assert res["passed"] is True
    assert res["omega_eq_2_collapse"]["status"] == "proved_conditional_on_omega_eq_2"
    for row in res["per_algebra_rows"]:
        assert row["one_way_trivial_asymptotically_restricted_by_A"] is True
        if row["noncommutative_block"]:
            assert row["reverse_direction_holds_iff_omega_eq_2_if_noncommutative"] is True
            assert row["strict_separation_from_trivial_if_omega_gt_2"] is True
        else:
            assert row["reverse_direction_holds_always_if_all_blocks_size1"] is True
    # no unconditional omega claim in results text
    txt = RESULTS_PATH.read_text(encoding="utf-8")
    assert "omega > 2 is proved" not in txt.lower()
    assert "omega = 2 is proved" not in txt.lower()
    open_sec = _load()["checks"]["open_ledger_and_residuals"]
    assert open_sec["omega_status_quote"]["open_question"]


def test_moment_polytope_conditional_ledger():
    p4 = core.p4_weighted_certificate()
    assert p4["weights_sum_is_one"] is True
    assert p4["marginals_match_target"] is True
    assert p4["marginal_diagonals"] == p4["target_marginals"]
    assert len(p4["entries"]) == 6
    for c, n in ((4, 2), (9, 3), (16, 4)):
        pt = core.uniform_point_ranks(c)
        assert pt["first_rank"] == 2 and pt["second_rank"] == c - 1 and pt["third_rank"] == c
        assert len(pt["rational_coordinates"]["third"]) == c
        assert pt["rational_coordinates"]["third"][0] == core.frac_str(Fraction(1, c))
        assert n * n - n + 1 < c <= n * n
    sec = _load()["checks"]["moment_polytope_conditional"]
    assert sec["passed"] is True
    assert len(sec["pairs"]) == 3
    for pair in sec["pairs"]:
        assert pair["c_equals_top_allowed"] is True
        assert pair["rank_gap_M_n_not_restricted_by_U_c"] is True
        assert pair["status"] == "conditional_on_VBCLNWZ_Thm_1_4"
        assert "Theorem 1.9" in pair["asymptotic_conclusion"]
    assert "2503.22633v1" in str(sec["notes"])


def test_spectral_point_obstruction_and_class_k_values():
    sec = _load()["checks"]["spectral_point_obstruction"]
    assert sec["passed"] is True
    assert len(sec["four_party_records"]) == 2
    for r in sec["four_party_records"]:
        assert r["profile_ranks"] == [4, 4, 16, 4, 16, 4, 4]
        assert r["all_cuts_flat"] is True
        assert r["cvz_quantum_functional_all_theta_value"] == 4
    assert len(sec["grouped_quantum_functional_rank_table"]) == 6
    ck = sec["class_k_blindness"]
    assert ck["uniform_7_bipartition_values_r2_r3"] == ["18/7", "27/7"]
    assert ck["uniform_three_2x2_values_r2_r3"] == ["10/3", "5"]
    assert ck["uniform_singletons_values_r2_r3"] == ["2", "3"]
    assert sec["known_spectral_points_ledger"]["spectral_point_separator_constructed"] is False


def test_nonflat_matched_pair_exact():
    sec = _load()["checks"]["family_enlargement_nonflat_pair"]
    assert sec["passed"] is True
    assert sec["flags"]["complete_labelled_profiles_identical"] is True
    assert sec["flags"]["both_balanced_concise_connected"] is True
    assert sec["flags"]["has_nonflat_2x2_cuts"] is True
    assert sec["flags"]["partial_transpose_ranks_differ"] is True
    assert sec["flags"]["partial_transpose_ranks_exact"] is True
    ranks = [row["partial_transpose_rank_rho01_T1"] for row in sec["rows"]]
    assert ranks == [14, 12]
    # recompute independently
    supps = []
    sigs = []
    for phi, signs in ((core.PHI_M0, core.SIGNS_M0), (core.PHI_M1, core.SIGNS_M1)):
        dims, supp, field = core.tensor_function_lift(phi, signs)
        assert len(supp) == 16
        supps.append(supp)
        assert core.partial_transpose_rank_4party(supp) in (14, 12)
        sig, _ = core.profile_signature_exact(dims, supp)
        sigs.append({m: (v[0], v[1], v[2], v[3]) for m, v in sig.items()})
        bcc = core.balanced_concise_connected_report(dims, supp, field)
        assert bcc["concise"] and bcc["balanced"] and bcc["connected"]
    assert sigs[0] == sigs[1]
    exact_ranks = [core.partial_transpose_rank_4party(s) for s in supps]
    assert exact_ranks == [14, 12]
    # nonflat canonical masks are exactly the three 2|2 cuts
    assert set(sec["nonflat_canonical_cut_masks"]) == {3, 5, 9}
    assert sec["verdict"]["asymptotic_restriction_separation"].startswith("open")
    assert "not evaluated exactly" in sec["verdict"]["grouped_quantum_functional_status"]
