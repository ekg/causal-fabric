"""Tests for lane ``round18_algebraic_asymptotic_sep`` (R18AAS-).

Fast, deterministic and exact: no floats, no randomness, no third-party
library, no sibling-lane import.
"""

import hashlib
import json
import os
import re
from fractions import Fraction

import pytest

from experiments.round18_algebraic_asymptotic_sep import core as C
from experiments.round18_algebraic_asymptotic_sep import run_all
from experiments.round18_algebraic_asymptotic_sep import sections as S

LANE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "experiments", "round18_algebraic_asymptotic_sep")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(LANE_DIR, "data", "results.json")
MANIFEST = os.path.join(LANE_DIR, "manifest.json")
CLAIMS = os.path.join(LANE_DIR, "claims.tsv")


def _read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


# ---------------------------------------------------------------------------
# hygiene / contract
# ---------------------------------------------------------------------------

def test_no_float_rng_clock_third_party_or_sibling_imports():
    banned_import = re.compile(
        r"^\s*(?:import|from)\s+(numpy|scipy|sympy|random|time|datetime|"
        r"experiments\.round1[78]_)", re.MULTILINE)
    for name in ("__init__.py", "core.py", "sections.py", "run_all.py"):
        src = _read(os.path.join(LANE_DIR, name))
        assert banned_import.search(src) is None, name
        for token in ("import numpy", "import scipy", "import sympy",
                      "import random", "import time", "time.time(",
                      "datetime.", "float(", "random."):
            assert token not in src, (name, token)


def test_results_json_is_exact_and_matches_manifest():
    text = _read(RESULTS)
    assert "Fraction(" not in text
    assert "NaN" not in text and "Infinity" not in text
    data = json.loads(text)
    man = json.loads(_read(MANIFEST))
    assert data["lane"] == "round18_algebraic_asymptotic_sep"
    assert data["claim_prefix"] == "R18AAS-"
    assert data["base_commit"] == "a597269"
    assert data["check_count"] == 12
    assert data["assertion_count"] == 22
    assert data["failures"] == []
    assert data["all_assertions_passed"] is True
    h = hashlib.sha256(open(RESULTS, "rb").read()).hexdigest()
    assert man["results_sha256"] == h
    assert man["results_bytes"] == len(text.encode("utf-8"))
    assert man["check_count"] == 12
    assert man["assertion_count"] == 22
    assert man["failures"] == []
    assert man["lane"] == "round18_algebraic_asymptotic_sep"
    assert man["claim_prefix"] == "R18AAS-"


def test_claims_tsv_schema_and_prefix():
    lines = [l for l in _read(CLAIMS).splitlines() if l.strip()]
    header = lines[0].split("\t")
    assert header == ["id", "claim", "status", "evidence", "source",
                      "assumptions", "strongest_objection", "owner", "round"]
    rows = [l.split("\t") for l in lines[1:]]
    assert rows, "claims.tsv must not be empty"
    allowed = {"proved", "independently reproduced", "refuted",
               "conjectural/open", "conditional", "open", "negative"}
    for row in rows:
        assert len(row) == 9, row
        assert row[0].startswith("R18AAS-")
        assert row[2] in allowed, row[2]
    ids = [r[0] for r in rows]
    assert len(ids) == len(set(ids))
    man = json.loads(_read(MANIFEST))
    assert man["claim_count"] == len(rows)


def test_deterministic_rebuild_matches_committed_results():
    before = _read(RESULTS)
    out = run_all.run()
    after = _read(RESULTS)
    assert before == after
    assert out["manifest"]["results_sha256"] == \
        json.loads(_read(MANIFEST))["results_sha256"]


# ---------------------------------------------------------------------------
# exact field arithmetic
# ---------------------------------------------------------------------------

def test_exact_fields():
    F = C.F
    i = (F(0), F(1))
    assert C.f_mul(i, i, "QI") == (F(-1), F(0))
    assert C.f_norm(i, "QI") == 1
    z = (F(0), F(1))
    z2 = C.f_mul(z, z, "QZ3")
    assert z2 == (F(-1), F(-1))
    assert C.f_mul(z2, z, "QZ3") == (F(1), F(0))
    assert C.f_add(C.f_add((F(1), F(0)), z, "QZ3"), z2, "QZ3") == (F(0), F(0))
    assert C.f_norm(z, "QZ3") == 1


# ---------------------------------------------------------------------------
# records, profiles, cocycles
# ---------------------------------------------------------------------------

def test_group_and_cocycle_certificates():
    for key in C.RECORD_KEYS:
        rep = C.verify_group_and_cocycle(key)
        assert rep["total_violations"] == 0, key


def test_matched_profiles_and_pairs():
    T = C.all_tensors()
    exp = {}
    for key in C.RECORD_KEYS:
        d = C.record_structure_d(key)
        exp[key] = [d, d, d * d, d, d * d, d, d]
    for key, ranks in exp.items():
        p = C.full_profile(T[key])
        assert p["canonical_ranks"] == ranks, key
        assert p["all_flat"] and p["balanced"] and p["concise"] and \
            p["connected"], key
    p = C.full_profile(T["OA_plus"])
    m = C.full_profile(T["OA_minus"])
    assert p["canonical_ranks"] == m["canonical_ranks"] == [4, 16, 16, 4, 16, 4, 4]
    assert p["all_flat"] and m["all_flat"] and p["balanced"] and m["balanced"]
    m0 = C.full_profile(T["m0"])
    m1 = C.full_profile(T["m1"])
    assert m0["canonical_ranks"] == m1["canonical_ranks"] == [4, 12, 12, 4, 12, 4, 4]
    assert not m0["all_flat"] and not m1["all_flat"]
    assert m0["balanced"] and m1["balanced"]
    assert m0["cuts"]["3"]["eigenvalue_distribution"] == \
        m1["cuts"]["3"]["eigenvalue_distribution"] == {"1": 8, "2": 4}
    assert len(C.matched_pairs()) == 15


# ---------------------------------------------------------------------------
# slice determinant and factor ledger
# ---------------------------------------------------------------------------

def test_block_structure_and_probe_identity():
    for key in C.RECORD_KEYS:
        bs = C.block_structure_report(key)
        assert bs["multiplication_violations"] == 0, key
        assert bs["all_spans_full"], key
        assert bs["sum_size_sq"] == bs["d"], key
    assert C.block_det_probe_report("T_F2_2_pauli")["constant_ratio_value"] == "-1"
    assert C.block_det_probe_report("T_D4_trivial")["constant_ratio_value"] == "-1+0*i"
    assert C.block_det_probe_report("T_F2_4_k2")["constant_ratio_value"] == "1"
    for key in C.RECORD_KEYS:
        assert C.block_det_probe_report(key)["constant_ratio"], key


def test_quadratic_blocks_irreducible():
    for key in C.RECORD_KEYS:
        blocks = C.block_decomposition(key)
        for idx, b in enumerate(blocks):
            if b["size"] == 2:
                q = C.quadratic_form_symmetric_rank(key, idx)
                assert q["symmetric_matrix_rank"] == 4, (key, idx)
                assert q["irreducible_over_C"] is True


def test_factor_ledger_and_all_n_separation():
    exp_e = {
        "T_C4_trivial": 1, "T_F2_2_trivial": 1, "T_F2_2_pauli": 2,
        "T_F2_3_trivial": 1, "T_F2_3_k1": 2,
        "T_D4_trivial": 1, "T_Q8_trivial": 1,
        "T_F2_4_trivial": 1, "T_F2_4_k1": 2, "T_F2_4_k2": 4,
        "T_Z3_2_trivial": 1, "T_Z3_2_nondeg": 3,
    }
    exp_m = {
        "T_C4_trivial": 1, "T_F2_2_trivial": 1, "T_F2_2_pauli": 2,
        "T_F2_3_trivial": 1, "T_F2_3_k1": 2,
        "T_D4_trivial": 2, "T_Q8_trivial": 2,
        "T_F2_4_trivial": 1, "T_F2_4_k1": 2, "T_F2_4_k2": 4,
        "T_Z3_2_trivial": 1, "T_Z3_2_nondeg": 3,
    }
    for key in C.RECORD_KEYS:
        led = C.determinant_factor_ledger(key)
        assert led["perfect_power_exponent_e"] == exp_e[key], key
        assert led["max_multiplicity_m"] == exp_m[key], key
        assert led["total_degree"] == C.record_structure_d(key), key
        assert led["reducible"] is True, key
    l1 = C.power_factor_ledger("T_F2_4_k1", 2)
    l2 = C.power_factor_ledger("T_F2_4_k2", 2)
    assert l1["factor_degree_multiset"] == {"4": 64}
    assert l2["factor_degree_multiset"] == {"16": 16}
    assert C.power_factor_ledger("T_D4_trivial", 2)["degree_set"] == [1, 2, 4]
    table = C.all_n_separation_table()
    assert table["n_pairs"] == 13
    assert table["n_separated_all_n"] == 11
    assert sorted(table["unseparated"]) == sorted(
        [["T_C4_trivial", "T_F2_2_trivial"],
         ["T_D4_trivial", "T_Q8_trivial"]])
    # power identities
    T = C.all_tensors()
    assert C.tensor_equal(C.tensor_power(T["T_F2_2_trivial"], 2),
                          T["T_F2_4_trivial"])
    assert C.tensor_equal(C.tensor_power(T["T_F2_2_pauli"], 2),
                          T["T_F2_4_k2"])


# ---------------------------------------------------------------------------
# new exact Q~ theorem
# ---------------------------------------------------------------------------

def test_subrank_bounds_and_padded_contraction_no_lower_bound():
    for key in C.RECORD_KEYS:
        cc = C.contraction_to_algebra_check(key)
        assert cc["contraction_equals_algebra_padded"], key
        g = C.gauge_upper_check(key)
        assert g["all_equal_d"] and g["gauge_value"] == g["d"], key
        w = C.wedderburn_qsubrank_ingredients(key)
        assert w["ingredient_holds"], key
        r = C.rank_support_check(key)
        assert r["support_eq_d2"] and r["crossing_eq_d2"], key
        qb = C.subrank_bound_report(key)
        assert qb["Q_tilde_upper_bound_gauge"] == qb["d"]
        assert qb["padded_contraction_order4_subrank"] == 1
        assert qb["padded_contraction_gives_Q_lower_bound"] is False
        assert qb["Q_tilde_exact_status"] == "open in [1, d]"
        assert qb["R_tilde_exact"] == qb["d"] * qb["d"]
        assert qb["not_asympt_le_diag"] is True
    oa = C.oa_contraction_report()
    assert oa["OA_plus_contracts_to_A_F2_2_trivial"] is True
    assert oa["OA_plus_padded_contraction_order4_subrank"] == 1
    assert oa["OA_minus_contraction_associative"] is False


# ---------------------------------------------------------------------------
# GL invariants for OA and m0/m1; PT ledger
# ---------------------------------------------------------------------------

def test_pt_ranks_and_formula():
    T = C.all_tensors()
    assert C.pt_rank_direct(T["T_C4_trivial"]) == 4
    assert C.pt_rank_direct(T["T_F2_2_pauli"]) == 16
    assert C.pt_rank_direct(T["T_D4_trivial"]) == 20
    assert C.pt_rank_direct(T["T_Q8_trivial"]) == 20
    assert C.pt_rank_direct(T["OA_plus"]) == 16
    assert C.pt_rank_direct(T["OA_minus"]) == 16
    assert C.pt_rank_direct(T["m0"]) == 14
    assert C.pt_rank_direct(T["m1"]) == 12
    pt = C.pt_ledger()
    assert pt["all_formula_checks_agree"] is True


def test_oa_R_invariant_separates():
    tp = C.oa_tensor(False)
    tm = C.oa_tensor(True)
    assert C.epsilon4_invariant(tp) == 96
    assert C.epsilon4_invariant(tm) == 48
    assert C.epsilon4_invariant(C.group_basis_tensor("T_F2_2_trivial")) == 192
    assert C.epsilon4_invariant(C.group_basis_tensor("T_F2_2_pauli")) == 0
    assert C.flattening_det(tp, (0, 1)) == 1
    assert C.flattening_det(tm, (0, 1)) == -1
    rp = Fraction(C.flattening_det(tp, (0, 1))) / \
        (Fraction(C.epsilon4_invariant(tp)) ** 4)
    rm = Fraction(C.flattening_det(tm, (0, 1))) / \
        (Fraction(C.epsilon4_invariant(tm)) ** 4)
    assert str(rp) == "1/84934656"
    assert str(rm) == "-1/5308416"
    assert rp != rm
    cov = C.r_invariant_covariance_report()
    assert cov["all_covariance_ok"] is True
    assert cov["phi_chi"] == 4


def test_m0_m1_dual_slice_maxrank_separates():
    m0 = C.function_lift_tensor(C.PHI_M0, C.SIGNS_M0, "m0")
    m1 = C.function_lift_tensor(C.PHI_M1, C.SIGNS_M1, "m1")
    r0 = C.slice_space_report(m0, 9, with_dual=True)
    r1 = C.slice_space_report(m1, 9, with_dual=True)
    assert r0["dim_W"] == r1["dim_W"] == 12
    assert r0["dim_Wperp"] == r1["dim_Wperp"] == 4
    assert r0["maxrank_W"]["maxrank"] == 4
    assert r1["maxrank_W"]["maxrank"] == 4
    assert r0["maxrank_Wperp"]["maxrank"] == 3
    assert r1["maxrank_Wperp"]["maxrank"] == 2
    assert r0["common_kernel_dim_Wperp"] == 1
    assert r1["common_kernel_dim_Wperp"] == 2
    # cut 5 both 3; cut 3 both 4
    assert C.slice_space_report(m0, 5)["maxrank_Wperp"]["maxrank"] == 3
    assert C.slice_space_report(m1, 5)["maxrank_Wperp"]["maxrank"] == 3
    assert C.slice_space_report(m0, 3)["maxrank_Wperp"]["maxrank"] == 4
    assert C.slice_space_report(m1, 3)["maxrank_Wperp"]["maxrank"] == 4


# ---------------------------------------------------------------------------
# rigidity, refutations, degeneration, class-K, contraction witness
# ---------------------------------------------------------------------------

def test_singleton_rigidity_and_refutations():
    ghz = C.balanced_rigidity_counterexample()
    assert ghz["GHZ_3_balanced"] is True
    assert ghz["fixed_by_nonunitary_local_maps"] is True
    assert ghz["balanced_rigidity_lemma_refuted"] is True
    ptf = C.pt_filter_non_gl_invariance()
    assert ptf["pt_rank_changed"] is True
    assert ptf["base_pt_rank"] == 4 and ptf["filtered_pt_rank"] == 16


def test_degeneration_obstruction_table():
    table = C.degeneration_obstruction_table()
    assert table["n_obstructed"] == 17
    group_only = [r for r in table["obstructed"]
                  if r["source"] in C.RECORD_KEYS and
                  r["target"] in C.RECORD_KEYS]
    assert len(group_only) == 11
    # OA targets: no source other than the three d=4 group records is
    # obstructed into OA
    into_oa = [r for r in table["obstructed"]
               if r["target"] in ("OA_plus", "OA_minus")]
    assert len(into_oa) == 6
    sources_into_oa = sorted({r["source"] for r in into_oa})
    assert sources_into_oa == ["T_C4_trivial", "T_F2_2_pauli",
                               "T_F2_2_trivial"]


def test_class_k_blindness():
    b = C.class_k_blindness_table()
    assert b["all_equal"] is True
    for key in ("T_F2_2_trivial", "T_F2_4_k1", "T_Z3_2_nondeg"):
        row = b["rows"][key]
        assert row["min_class_k_value"] == row["gauge_value"]
    assert b["rows"]["OA_plus"]["min_class_k_value"] == 4


def test_contraction_nonmonotonicity_witness():
    w = C.contraction_nonmonotonicity_witness()
    assert w["S_is_restriction_of_T"] is True
    assert w["rank_CS"] == 1 and w["rank_CT"] == 0
    assert w["contraction_monotone_fails"] is True


def test_sources_and_startup_recorded():
    assert len(S.SOURCES) >= 5
    assert S.STARTUP["web_search_response_ids"]
    assert S.STARTUP["fetch_content_response_ids"]
    ids = [s["id"] for s in S.SOURCES]
    assert "CVZ18" in ids and "YAMAGUCHI14" in ids and "WZ25" in ids


def test_pytest_does_not_require_optional_dependencies():
    import experiments.round18_algebraic_asymptotic_sep.core as m
    assert hasattr(m, "determinant_factor_ledger")
    assert pytest is not None
