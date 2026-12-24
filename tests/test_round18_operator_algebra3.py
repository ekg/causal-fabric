"""Tests for lane ``round18_operator_algebra3`` (R18OA3-).

Fast, deterministic and exact: no floats, no randomness, no third-party
library, no sibling-lane import.
"""

import hashlib
import json
import os
import re

import pytest

from experiments.round18_operator_algebra3 import core as C
from experiments.round18_operator_algebra3 import sections as S

LANE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANE_DIR = os.path.join(LANE_DIR, "experiments", "round18_operator_algebra3")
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
    assert data["lane"] == "round18_operator_algebra3"
    assert data["claim_prefix"] == "R18OA3-"
    assert data["check_count"] == 11
    assert data["assertion_count"] == 20
    assert data["failures"] == []
    assert data["all_assertions_passed"] is True
    h = hashlib.sha256(open(RESULTS, "rb").read()).hexdigest()
    assert man["results_sha256"] == h
    assert man["results_bytes"] == len(text.encode("utf-8"))
    assert man["check_count"] == 11
    assert man["failures"] == []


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
        assert row[0].startswith("R18OA3-")
        assert row[2] in allowed, row[2]
        assert len(row) == 9
    ids = [r[0] for r in rows]
    assert len(ids) == len(set(ids))
    man = json.loads(_read(MANIFEST))
    assert man["claim_count"] == len(rows)


# ---------------------------------------------------------------------------
# exact field arithmetic
# ---------------------------------------------------------------------------

def test_exact_fields():
    F = C.F
    # Q(i)
    i = (F(0), F(1))
    assert C.f_mul(i, i, "QI") == (F(-1), F(0))
    assert C.f_norm(i, "QI") == 1
    # Q(zeta_3): zeta^3 = 1, 1 + zeta + zeta^2 = 0
    z = (F(0), F(1))
    z2 = C.f_mul(z, z, "QZ3")
    assert z2 == (F(-1), F(-1))
    z3 = C.f_mul(z2, z, "QZ3")
    assert z3 == (F(1), F(0))
    assert C.f_add(C.f_add((F(1), F(0)), z, "QZ3"), z2, "QZ3") == (F(0), F(0))
    assert C.f_norm(z, "QZ3") == 1


# ---------------------------------------------------------------------------
# records / cocycles
# ---------------------------------------------------------------------------

def test_group_and_cocycle_certificates():
    for key in ("T_C4_trivial", "T_F2_2_pauli", "T_F2_3_k1", "T_D4_trivial",
                "T_Q8_trivial", "T_F2_4_k2", "T_Z3_2_nondeg"):
        rep = C.verify_group_and_cocycle(key)
        assert rep["total_violations"] == 0, key


def test_matched_profiles():
    for key in ("T_C4_trivial", "T_F2_2_trivial", "T_F2_2_pauli"):
        rep = C.profile_report(C.group_basis_tensor(key))
        assert rep["canonical_ranks"] == [4, 4, 16, 4, 16, 4, 4]
        assert rep["all_flat"] and rep["balanced"] and rep["concise"]
        assert rep["connected"]
    for key in ("T_D4_trivial", "T_Q8_trivial"):
        rep = C.profile_report(C.group_basis_tensor(key))
        assert rep["canonical_ranks"] == [8, 8, 64, 8, 64, 8, 8]
    p = C.profile_report(C.oa_tensor(False))
    m = C.profile_report(C.oa_tensor(True))
    assert p["canonical_ranks"] == m["canonical_ranks"] == [4, 16, 16, 4, 16, 4, 4]
    m0 = C.profile_report(C.function_lift_tensor(C.PHI_M0, C.SIGNS_M0, "m0"))
    m1 = C.profile_report(C.function_lift_tensor(C.PHI_M1, C.SIGNS_M1, "m1"))
    assert m0["canonical_ranks"] == m1["canonical_ranks"] == [4, 12, 12, 4, 12, 4, 4]
    assert m0["cuts"]["3"]["eigenvalue_distribution"] == \
        m1["cuts"]["3"]["eigenvalue_distribution"] == {"1": 8, "2": 4}
    assert not m0["all_flat"] and not m1["all_flat"]


# ---------------------------------------------------------------------------
# separation certificates
# ---------------------------------------------------------------------------

def test_function_lift_dual_slice_maxrank_separates():
    m0 = C.function_lift_tensor(C.PHI_M0, C.SIGNS_M0, "m0")
    m1 = C.function_lift_tensor(C.PHI_M1, C.SIGNS_M1, "m1")
    r0 = C.slice_invariant_report(m0)
    r1 = C.slice_invariant_report(m1)
    assert r0["03|12"]["maxrank_Wperp_exact"] == 3
    assert r1["03|12"]["maxrank_Wperp_exact"] == 2
    assert r0["02|13"]["maxrank_Wperp_exact"] == 3
    assert r1["02|13"]["maxrank_Wperp_exact"] == 3
    assert r0["01|23"]["maxrank_Wperp_lower"] == 4
    assert r1["01|23"]["maxrank_Wperp_lower"] == 4
    # m1 certificate: 2-dimensional common kernel of every element of W^perp
    assert r1["03|12"]["common_kernel_dim_Wperp"] == 2
    assert r1["03|12"]["ncrank_Wperp_upper"] == 2


def test_epsilon_invariant_and_absolute_R_separate_OA():
    tp = C.oa_tensor(False)
    tm = C.oa_tensor(True)
    rp = C.absolute_gl_invariant_R(tp)
    rm = C.absolute_gl_invariant_R(tm)
    assert rp["I"] == "96" and rp["det_01"] == "1"
    assert rm["I"] == "48" and rm["det_01"] == "-1"
    assert rp["R_01"] == "1/84934656"
    assert rm["R_01"] == "-1/5308416"
    assert rp["R_01"] != rm["R_01"]
    assert C.epsilon4_invariant(C.group_basis_tensor("T_F2_2_pauli")) == 0
    assert C.epsilon4_invariant(C.group_basis_tensor("T_F2_2_trivial")) == 192


def test_R_covariance_under_deterministic_gl_map():
    maps = S._fixed_gl_maps()
    t = C.oa_tensor(True)
    I0 = C.epsilon4_invariant(t)
    d0 = C.flattening_det(t, (0, 1))
    spec = [maps["D2"], maps["D2"], maps["shear"], maps["shear"]]
    chi = 1
    for M in spec:
        chi *= int(C.mat_det([[C.F(x) for x in r] for r in M], "Q"))
    assert chi == 4
    S2 = C.apply_local_maps(t, spec)
    I1 = C.epsilon4_invariant(S2)
    d1 = C.flattening_det(S2, (0, 1))
    assert I1 == chi * I0
    assert d1 == (chi ** 4) * d0
    assert d1 / I1 ** 4 == d0 / I0 ** 4


def test_oa_diagonal_sign_gauge_exclusion():
    tm = C.oa_tensor(True)
    rows, rhs = C.diagonal_sign_system(tm)
    sol = C.gf2_solve(rows, rhs, 16)
    assert sol["consistent"] is False
    assert C.sign_space_rank(tm) == 13


def test_partial_transpose_ranks():
    assert C.pt_rank(C.group_basis_tensor("T_C4_trivial")) == 4
    assert C.pt_rank(C.group_basis_tensor("T_F2_2_pauli")) == 16
    assert C.pt_rank(C.oa_tensor(False)) == 16
    assert C.pt_rank(C.oa_tensor(True)) == 16
    m0 = C.function_lift_tensor(C.PHI_M0, C.SIGNS_M0, "m0")
    m1 = C.function_lift_tensor(C.PHI_M1, C.SIGNS_M1, "m1")
    assert C.pt_rank(m0, (0, 1), 1) == 14
    assert C.pt_rank(m1, (0, 1), 1) == 12


# ---------------------------------------------------------------------------
# Wedderburn blocks, determinant identity, tensor powers
# ---------------------------------------------------------------------------

def test_wedderburn_block_structures_and_probe_identity():
    expected = {
        "T_C4_trivial": [1, 1, 1, 1],
        "T_F2_2_trivial": [1, 1, 1, 1],
        "T_F2_2_pauli": [2],
        "T_F2_3_trivial": [1] * 8,
        "T_F2_3_k1": [2, 2],
        "T_D4_trivial": [1, 1, 1, 1, 2],
        "T_Q8_trivial": [1, 1, 1, 1, 2],
        "T_F2_4_trivial": [1] * 16,
        "T_F2_4_k1": [2, 2, 2, 2],
        "T_F2_4_k2": [4],
        "T_Z3_2_trivial": [1] * 9,
        "T_Z3_2_nondeg": [3],
    }
    for key, sizes in expected.items():
        rep = C.block_det_report(key)
        assert rep["block_sizes"] == sizes, key
        assert rep["sum_size_sq"] == rep["d"]
        assert rep["block_multiplication_ok"], key
        assert all(s == e for s, e in zip(rep["block_image_spans"],
                                          rep["expected_spans"])), key
        idr = C.block_det_identity_report(key)
        assert idr["constant_ratio"], key
    assert C.block_det_identity_report("T_F2_2_pauli")["constant_ratio_value"] == "-1"
    assert C.block_det_identity_report("T_D4_trivial")["constant_ratio_value"] == "-1"
    assert C.block_det_identity_report("T_F2_4_k2")["constant_ratio_value"] == "1"
    for key, bi in (("T_F2_2_pauli", 0), ("T_F2_3_k1", 0), ("T_F2_4_k1", 3),
                    ("T_D4_trivial", 4), ("T_Q8_trivial", 4)):
        q = C.quadratic_form_rank(key, bi)
        assert q["symmetric_matrix_rank"] == 4
        assert q["irreducible_over_C"] is True


def test_all_n_factor_degree_separation():
    l1 = C.power_factor_degree_ledger("T_F2_4_k1", 2)
    l2 = C.power_factor_degree_ledger("T_F2_4_k2", 2)
    assert l1["factor_degree_multiset"] == {4: 64}
    assert l2["factor_degree_multiset"] == {16: 16}
    assert l1["degree_set"] != l2["degree_set"]
    assert l1["degree_matches_d_power_n"] and l2["degree_matches_d_power_n"]
    # d=8 records at power 2
    assert C.power_factor_degree_ledger("T_F2_3_k1", 2)["degree_set"] == [4]
    assert C.power_factor_degree_ledger("T_D4_trivial", 2)["degree_set"] == [1, 2, 4]
    # tensor power structure
    P = C.tensor_power(C.group_basis_tensor("T_F2_2_pauli"), 2)
    B = C.group_basis_tensor("T_F2_4_k2")
    assert P["dims"] == B["dims"] and P["supp"] == B["supp"]
    assert len(P["supp"]) == 256
    data = json.loads(_read(RESULTS))
    c06 = data["checks"]["C06"]["result"]
    assert c06["n_pairs"] == 13
    assert c06["n_separated_all_n"] == 11
    assert c06["n_separated_n1"] == 11


# ---------------------------------------------------------------------------
# no-gos
# ---------------------------------------------------------------------------

def test_dual_maxrank_not_restriction_monotone():
    rep = S.c10_no_gos()
    mon = rep["maxrank_Wperp_non_monotone"]
    assert mon["monotone"] is False
    assert mon["T"]["maxrank_Wperp"] == 0
    assert mon["S"]["maxrank_Wperp"] >= 2
    assert rep["normalization_failures"]["maxrank_Wperp"]["refuted"] is True
    assert rep["normalization_failures"]["slice_det_max_factor_degree"][
        "refuted"] is True


def test_derksen_makam_bracket_on_computed_spaces():
    m0 = C.function_lift_tensor(C.PHI_M0, C.SIGNS_M0, "m0")
    rep = C.slice_invariant_report(m0)
    for cut, rec in rep.items():
        if rec.get("maxrank_Wperp_exact") is None:
            continue
        mr = rec["maxrank_Wperp_exact"]
        up = rec["ncrank_Wperp_upper"]
        assert mr <= up < 2 * mr, (cut, mr, up)


def test_small_rank_routine():
    F = C.F
    A = [[F(1), F(2)], [F(2), F(4)]]
    assert C.mat_rank(A, "Q") == 1
    assert C.mat_det(A, "Q") == 0
    B = [[F(1), F(2)], [F(3), F(4)]]
    assert C.mat_det(B, "Q") == -2
    assert C.mat_rank(B, "Q") == 2


def test_pytest_does_not_require_optional_dependencies():
    # sanity: the lane modules import only the standard library
    import experiments.round18_operator_algebra3.core as m
    assert hasattr(m, "block_decomposition")
    assert pytest is not None
