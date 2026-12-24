"""Tests for lane ``round18_operator_dual4`` (R18OD4-).

Fast, deterministic and exact: no floats, no randomness, no third-party
library, no sibling-lane import.  Independent recomputations use the lane core
only.
"""

import hashlib
import json
import os
import re

from experiments.round18_operator_dual4 import core as C
from experiments.round18_operator_dual4 import run_all as R

LANE_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "experiments", "round18_operator_dual4")
RESULTS = os.path.join(LANE_DIR, "data", "results.json")
MANIFEST = os.path.join(LANE_DIR, "manifest.json")
CLAIMS = os.path.join(LANE_DIR, "claims.tsv")
TEST_FILE = os.path.abspath(__file__)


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
                      "datetime.", "float(", "random.", "import math\n"):
            assert token not in src, (name, token)


def test_results_json_is_exact_and_matches_manifest():
    text = _read(RESULTS)
    assert "Fraction(" not in text
    assert "NaN" not in text and "Infinity" not in text
    data = json.loads(text)

    def no_floats(o):
        if isinstance(o, dict):
            return all(no_floats(v) for v in o.values())
        if isinstance(o, list):
            return all(no_floats(v) for v in o)
        return not isinstance(o, float)

    assert no_floats(data)
    man = json.loads(_read(MANIFEST))
    assert data["lane"] == "round18_operator_dual4"
    assert data["claim_prefix"] == "R18OD4-"
    assert data["base_commit"] == "a597269"
    assert data["check_count"] == 10
    assert data["assertion_count"] == 27
    assert data["failures"] == []
    assert data["all_assertions_passed"] is True
    h = hashlib.sha256(open(RESULTS, "rb").read()).hexdigest()
    assert man["results_sha256"] == h
    assert man["results_bytes"] == len(text.encode("utf-8"))
    assert man["check_count"] == 10
    assert man["assertion_count"] == 27
    assert man["claim_count"] == 12
    assert man["failures"] == []
    assert man["test_sha256"] == hashlib.sha256(
        open(TEST_FILE, "rb").read()).hexdigest()


def test_manifest_owned_hashes_match_files():
    man = json.loads(_read(MANIFEST))
    for name in ("__init__.py", "core.py", "sections.py", "run_all.py",
                 "notes.md", "claims.tsv"):
        path = os.path.join(LANE_DIR, name)
        h = hashlib.sha256(open(path, "rb").read()).hexdigest()
        assert man["owned_sha256"][name] == h, name


def test_claims_tsv_schema_and_prefix():
    lines = [l for l in _read(CLAIMS).splitlines() if l.strip()]
    header = lines[0].split("\t")
    assert header == ["id", "claim", "status", "evidence", "source",
                      "assumptions", "strongest_objection", "owner", "round"]
    rows = [l.split("\t") for l in lines[1:]]
    assert len(rows) == 12
    allowed = {"proved", "independently reproduced", "refuted",
               "conjectural/open", "conditional", "open", "negative"}
    for row in rows:
        assert len(row) == 9
        assert row[0].startswith("R18OD4-")
        assert row[2] in allowed, row[2]
        assert row[7] == "round18-operator-dual4"
        assert row[8] == "18"
    ids = [r[0] for r in rows]
    assert len(ids) == len(set(ids))


def test_runner_is_deterministic_and_zero_failure():
    out = R.run()
    assert out["results"]["failures"] == []
    assert out["results"]["all_assertions_passed"] is True
    man = json.loads(_read(MANIFEST))
    assert out["manifest"]["results_sha256"] == man["results_sha256"]
    assert out["manifest"]["results_bytes"] == man["results_bytes"]


# ---------------------------------------------------------------------------
# independent exact recomputation of core facts
# ---------------------------------------------------------------------------

def test_group_cocycle_certificates_and_profiles():
    recs = C.all_tensors()
    for name in ("C4_triv", "F2_2_triv", "F2_2_pauli", "T_alt",
                 "F2_3_triv", "F2_3_k1", "D4_triv", "Q8_triv",
                 "F2_4_triv", "F2_4_k1", "F2_4_k2", "Z3_2_triv"):
        t = recs[name]
        cert = C.verify_group_cocycle(t)
        assert cert["violations"] == 0 and cert["cocycle_ok"]
        p = C.full_profile(t)
        d = t["dims"][0]
        assert p["canonical_ranks"] == [d, d, d * d, d, d * d, d, d]
        assert p["all_flat"] and p["balanced"] and p["concise"] and \
            p["connected"]


def test_non_group_profiles_and_m0_m1_spectra():
    recs = C.all_tensors()
    p = C.full_profile(recs["OA_plus"])
    assert p["canonical_ranks"] == [4, 16, 16, 4, 16, 4, 4] and p["all_flat"]
    p = C.full_profile(recs["OA_minus"])
    assert p["canonical_ranks"] == [4, 16, 16, 4, 16, 4, 4] and p["all_flat"]
    m0 = C.full_profile(recs["m0"])
    m1 = C.full_profile(recs["m1"])
    assert m0["canonical_ranks"] == [4, 12, 12, 4, 12, 4, 4]
    assert m1["canonical_ranks"] == m0["canonical_ranks"]
    assert not m0["all_flat"] and not m1["all_flat"]
    for mask in ("3", "5", "9"):
        assert m0["cuts"][mask]["eigenvalue_distribution"] == \
            {"1": 8, "2": 4}
        assert m0["cuts"][mask]["charpoly_signature"] == \
            m1["cuts"][mask]["charpoly_signature"]
    for name in ("T_sk", "S_prime"):
        q = C.full_profile(recs[name])
        assert q["canonical_ranks"] == [3, 3, 3] and q["all_flat"] and \
            q["balanced"] and q["concise"]


def test_epsilon_contraction_values_covariance_and_d5():
    recs = C.all_tensors()
    vals = {n: C.contraction_I(recs[n]) for n in
            ("C4_triv", "F2_2_triv", "F2_2_pauli", "T_alt", "K4",
             "OA_plus", "OA_minus", "m0", "m1", "<1>_4", "<2>_4",
             "<3>_4", "<4>_4")}
    assert vals["C4_triv"] == 0
    assert vals["F2_2_triv"] == 192
    assert vals["T_alt"] == -192
    assert vals["F2_2_pauli"] == 0
    assert vals["K4"] == 288
    assert vals["OA_plus"] == 96
    assert vals["OA_minus"] == 48
    assert vals["m0"] == 0 and vals["m1"] == 0
    assert [vals["<%d>_4" % r] for r in (1, 2, 3, 4)] == [0, 0, 0, 24]
    # covariance chi = 4
    A_diag2 = [[2, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    A_shear = [[1, 1, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    maps = {0: A_diag2, 1: A_shear, 2: A_diag2, 3: A_shear}
    for n in ("F2_2_triv", "OA_minus", "K4"):
        i1 = C.contraction_I(C.apply_local_maps(recs[n], maps))
        assert i1 == 4 * C.contraction_I(recs[n])
    # d = 5 naive 4-form non-invariance
    T5 = {"dims": (5, 5, 5, 5),
          "supp": {(i, i, i, i): C.ONE for i in range(4)}, "kind": "aux"}
    E5 = C.eps4_general(5)
    i0 = C.contraction_I(T5, eps=E5)
    assert i0 == 24
    A0x = [[1, 0, 0, 0, 0], [0, 1, 0, 0, 0], [0, 0, 1, 0, 0],
           [0, 0, 0, 1, 0], [1, 0, 0, 0, 1]]
    A1x = [[1, 0, 0, 0, 0], [0, 1, 0, 0, 0], [0, 0, 1, 0, 0],
           [0, 0, 0, 1, 0], [0, 1, 0, 0, 1]]
    assert C.det_q(A0x) == 1 and C.det_q(A1x) == 1
    assert C.contraction_I(C.apply_local_maps(T5, {0: A0x, 1: A1x}),
                           eps=E5) == 0


def test_m0_m1_dual_det_factor_pattern_and_minrank_2():
    recs = C.all_tensors()
    polys = {}
    for name in ("m0", "m1"):
        W, nr, nc = C.slice_space(recs[name], 0, 1, (2, 3))
        assert len(W) == 12
        D = C.dual_basis(W, nr, nc)
        assert len(D) == 4
        md = C.maxrank_exact(D, nr, nc)
        assert md["rank"] == 4 and md["exact"]
        polys[name] = C.det_poly_maybe_zero(D, nr, nc)
    c0 = C.m0_dual_det_certificate(polys["m0"], 4)
    c1 = C.m1_dual_det_certificate(polys["m1"], 4)
    assert c0["square_over_C"] and c0["square_identity_ok"]
    assert not c0["squarefree_over_C"]
    assert c0["factor_degree_multiset_over_C"] == [1, 1]
    assert c0["multiplicities_over_C"] == [2, 2]
    assert c1["product_identity_ok"] and c1["squarefree_over_C"]
    assert not c1["square_over_C"]
    assert c1["q1_quadratic_rank"] == 4 and c1["q2_quadratic_rank"] == 4
    assert c1["factor_degree_multiset_over_C"] == [2, 2]
    # minrank = 2 on cut 01|23 (explicit witness, no rank 1)
    W0, nr, nc = C.slice_space(recs["m0"], 0, 1, (2, 3))
    D0 = C.dual_basis(W0, nr, nc)
    ms = C.minrank_small_witness(D0, nr, nc)
    assert ms["witness_rank"] == 2
    # dual maxrank separation on cut 03|12
    for name, expected in (("m0", 3), ("m1", 2)):
        W, nr, nc = C.slice_space(recs[name], 0, 3, (1, 2))
        D = C.dual_basis(W, nr, nc)
        md = C.maxrank_exact(D, nr, nc, use_det_zero=True)
        assert md["rank"] == expected and md["exact"]


def test_tsk_sprime_dual_cubics_and_slice_det():
    recs = C.all_tensors()
    for name, expW, expD in (("T_sk", 2, 3), ("S_prime", 3, 3)):
        t = recs[name]
        for sc in ((1, 2, (0,)), (0, 2, (1,)), (0, 1, (2,))):
            W, nr, nc = C.slice_space(t, *sc)
            D = C.dual_basis(W, nr, nc)
            mw = C.maxrank_exact(W, nr, nc)
            md = C.maxrank_exact(D, nr, nc)
            assert mw["rank"] == expW and mw["exact"]
            assert md["rank"] == expD and md["exact"]
        W, nr, nc = C.slice_space(t, 1, 2, (0,))
        D = C.dual_basis(W, nr, nc)
        pD = C.det_poly_maybe_zero(D, nr, nc)
        cert = C.cubic_irreducibility_certificate(pD, len(D))
        assert cert["irreducible_over_C"] is True
        pW = C.det_poly_maybe_zero(W, nr, nc)
        if name == "T_sk":
            assert pW == {}
        else:
            pat = C.factor_linear_times_two_squares(pW, len(W))
            assert pat and pat["factors_over_C"] == [1, 1, 1]


def test_c4_v4_qi_equivalence_and_group_order4_det_patterns():
    cert = C.c4_v4_q_equivalence_certificate()
    assert cert["span_equality"] is True
    assert cert["rank_v4_slices_Qi"] == 4
    assert cert["P_det_Qi_nonzero"] and cert["Q_det_Qi_nonzero"]
    recs = C.all_tensors()
    for name in ("C4_triv", "F2_2_triv"):
        fc = C.frobenius_slice_det_check(recs[name])
        assert fc["frobenius_product_matches"]
        assert fc["factor_degree_multiset_over_C"] == [1, 1, 1, 1]
    W, nr, nc = C.slice_space(recs["F2_2_pauli"], 0, 1, (2, 3))
    pW = C.det_poly_maybe_zero(W, nr, nc)
    sq = C.square_identity_certificate(pW, 4)
    assert sq["square_over_C"] and sq["identity_ok"]
    q = {tuple(e): C.F(c) for e, c in sq["root_monomials"]}
    assert C.poly_quadratic_rank(q, 4) == 4


def test_dual_maxrank_exact_extensions_and_axiom_witnesses():
    recs = C.all_tensors()
    # F2_4 dual dimension 240 and exact maxrank 16
    for name in ("F2_4_triv", "F2_4_k1", "F2_4_k2"):
        W, nr, nc = C.slice_space(recs[name], 0, 1, (2, 3))
        assert len(W) == 16
        D = C.dual_basis(W, nr, nc)
        assert len(D) == 240
        md = C.maxrank_exact(D, nr, nc)
        assert md["rank"] == 16 and md["exact"]
    # d = 8, 9 exact dual maxrank
    for name, d in (("D4_triv", 8), ("Q8_triv", 8), ("Z3_2_triv", 9)):
        W, nr, nc = C.slice_space(recs[name], 0, 1, (2, 3))
        D = C.dual_basis(W, nr, nc)
        md = C.maxrank_exact(D, nr, nc)
        assert len(D) == d * d - d and md["rank"] == d and md["exact"]
    # OA+ dual zero, S_abs dual maxrank 4 (monotonicity witness)
    aux = C.aux_tensors()
    Wo, nro, nco = C.slice_space(recs["OA_plus"], 0, 1, (2, 3))
    assert len(Wo) == 16
    Ws, nrs, ncs = C.slice_space(aux["S_abs"], 0, 1, (2, 3))
    Ds = C.dual_basis(Ws, nrs, ncs)
    md = C.maxrank_exact(Ds, nrs, ncs)
    assert len(Ws) == 1 and len(Ds) == 15
    assert md["rank"] == 4 and md["exact"]
    # minrank multiplicativity witness
    ta = aux["T_aniso"]
    Wt, nrt, nct = C.slice_space(ta, 0, 1, (2,))
    Dt = C.dual_basis(Wt, nrt, nct)
    assert C.minrank_small_witness(Dt, nrt, nct)["witness_rank"] == 2
    # every element aI + bJ has det a^2+b^2, exact minrank 2
    for a, b in ((1, 0), (0, 1), (1, 1), (2, -1)):
        M = [[C.F(a), C.F(-b)], [C.F(b), C.F(a)]]
        assert C.det_q(M) == C.F(a * a + b * b)
    # unit tensors normalization of maxrank(W^perp)
    for r in (1, 2, 3, 4):
        W, nr, nc = C.slice_space(recs["<%d>_4" % r], 0, 1, (2, 3))
        D = C.dual_basis(W, nr, nc)
        md = C.maxrank_exact(D, nr, nc)
        assert len(D) == 16 - r and md["rank"] == 4 and md["exact"]
