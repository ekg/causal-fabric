"""Tests for lane ``round18_tensor_subrank5`` (R18TS5-).

Fast, deterministic and exact: no floats, no randomness, no third-party
library, no sibling-lane import.
"""

import hashlib
import json
import os
import re

import pytest

from experiments.round18_tensor_subrank5 import core as C
from experiments.round18_tensor_subrank5 import sections as S
from experiments.round18_tensor_subrank5 import run_all as R

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANE_DIR = os.path.join(ROOT, "experiments", "round18_tensor_subrank5")
RESULTS = os.path.join(LANE_DIR, "data", "results.json")
MANIFEST = os.path.join(LANE_DIR, "manifest.json")
CLAIMS = os.path.join(LANE_DIR, "claims.tsv")


def _read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def test_hygiene_no_float_rng_clock_third_party_or_sibling_imports():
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


def test_results_json_exact_and_manifest_hashes():
    text = _read(RESULTS)
    assert "Fraction(" not in text
    assert "NaN" not in text and "Infinity" not in text
    data = json.loads(text)
    man = json.loads(_read(MANIFEST))
    assert data["lane"] == "round18_tensor_subrank5"
    assert data["claim_prefix"] == "R18TS5-"
    assert data["summary"]["check_count"] == 10
    assert data["summary"]["assertion_count"] == 15
    assert data["summary"]["failed_assertions"] == []
    assert data["summary"]["all_assertions_passed"] is True
    # manifest hashes
    h = hashlib.sha256(open(RESULTS, "rb").read()).hexdigest()
    assert man["results_sha256"] == h
    assert man["results_bytes"] == len(text.encode("utf-8"))
    assert man["check_count"] == 10
    assert man["assertion_count"] == 15
    assert man["failures"] == []
    for name in ("__init__.py", "core.py", "sections.py", "run_all.py",
                 "notes.md", "claims.tsv"):
        got = hashlib.sha256(
            open(os.path.join(LANE_DIR, name), "rb").read()).hexdigest()
        assert man["owned_sha256"][name] == got, name
    th = hashlib.sha256(
        open(os.path.join(ROOT, "tests",
                          "test_round18_tensor_subrank5.py"), "rb").read()
    ).hexdigest()
    assert man["test_sha256"] == th


def test_claims_tsv_schema_prefix_and_statuses():
    lines = [ln for ln in _read(CLAIMS).splitlines() if ln.strip()]
    header = lines[0].split("\t")
    assert header == ["id", "claim", "status", "evidence", "source",
                      "assumptions", "strongest_objection", "owner", "round"]
    rows = [ln.split("\t") for ln in lines[1:]]
    allowed = {"proved", "independently reproduced", "refuted",
               "conjectural", "open", "conditional", "negative"}
    for row in rows:
        assert len(row) == 9
        assert row[0].startswith("R18TS5-")
        assert row[2] in allowed, row[2]
        assert row[7] == "round18-tensor-subrank5"
        assert row[8] == "18"
    ids = [r[0] for r in rows]
    assert len(ids) == len(set(ids))
    man = json.loads(_read(MANIFEST))
    assert man["claim_count"] == len(rows)


def test_deterministic_checks_and_assertions():
    for cid, name, fn in S.CHECKS:
        res = fn()
        assert isinstance(res, dict), (cid, name)
    res = R.run()
    assert res["summary"]["all_assertions_passed"] is True
    assert res["summary"]["failed_assertions"] == []


def test_exact_profiles_and_matched_pairs():
    tensors = S.all_tensors()
    ranks = {}
    for key in tensors:
        pr = C.profile_report(tensors[key]["supp"], tensors[key]["dims"],
                              gram=tensors[key]["dims"][0] <= 8)
        ranks[key] = pr["ranks"]
    assert ranks["OA_plus"] == ranks["OA_minus"] == [4, 16, 16, 4, 16, 4, 4]
    assert ranks["m0"] == ranks["m1"] == [4, 12, 12, 4, 12, 4, 4]
    for k in ("T_sk", "S_prime", "Y3", "U3", "Alt3"):
        assert ranks[k] == [3, 3, 3]
    assert ranks["D4"] == ranks["Q8"] == [8, 8, 20, 8, 8, 8, 8]
    assert ranks["K4"] == [4, 4, 16, 4, 4, 4, 4]


def test_new_exact_subrank_values_and_boxes():
    r = S.check_C03_subrank_values()
    c = r["conclusions"]
    assert c["OA_plus"]["Q"] == c["OA_minus"]["Q"] == 3
    assert c["m0"]["Q"] == c["m1"]["Q"] == 3
    assert c["T_sk"]["Q"] == c["Alt3"]["Q"] == 2
    assert c["S_prime"]["Q"] == c["U3"]["Q"] == 2
    assert c["Y3"]["Q"] == 3
    # explicit witness checks
    tensors = S.all_tensors()
    for key in ("OA_plus", "OA_minus", "m0", "m1", "T_sk", "S_prime",
                "U3", "Alt3"):
        w = r["tensor_subranks"][key]["box_witness"]
        assert w["ok"]
        cert = C.box_certificate(tensors[key]["supp"], tensors[key]["dims"],
                                 w["subsets"])
        assert cert["ok"]
    # D4/Q8 no size-7 box
    for key in ("D4", "Q8"):
        b7 = r["D4_Q8"][key]["size7_monomial_box_search"]
        assert b7["exhaustive"] and b7["nodes"] == 4096
        assert b7["found_size7"] is False


def test_slice_rank_one_free_and_decompositions():
    r = S.check_C04_slice_and_decomposition()
    assert r["T_sk_equals_Alt3"] is True
    assert r["alt3_five_term"]["equals_Alt3"] is True
    assert r["u3_four_term"]["matches_U3_over_Qi"] is True
    sl = r["slice_certificates"]
    assert sl["T_sk"]["maxrank_witness"]["rank"] == 2
    assert sl["S_prime"]["maxrank_witness"]["rank"] == 3
    assert sl["S_prime"]["maxrank_witness"]["matrix"] == \
        [[-1, -1, 0], [0, -1, -1], [-1, 0, -1]]


def test_koszul_single_and_square_bounds():
    r = S.check_C05_koszul_border()
    assert r["border_rank_conclusions"]["Alt3"]["Rbar"] == 5
    assert r["border_rank_conclusions"]["T_sk"]["Rbar"] == 5
    assert r["border_rank_conclusions"]["S_prime"]["Rbar_interval"] == [4, 6]
    assert r["border_rank_conclusions"]["U3"]["Rbar_C"] == 4
    for k in ("Alt3", "S_prime", "U3"):
        sq = r["square_border_lower_bounds"][k]
        assert sq["max_ceil_bound"] == 14
    # exact single-copy Koszul ranks
    assert r["single_copy_koszul"]["Alt3"][1]["rank"] == 9
    assert r["single_copy_koszul"]["S_prime"][1]["rank"] == 8
    assert r["single_copy_koszul"]["U3"][1]["rank"] == 8


def test_oa_invariants_and_partial_transpose():
    r = S.check_C06_oa_and_pt()
    assert r["oa_invariants"]["OA_plus"]["I"] == 96
    assert r["oa_invariants"]["OA_minus"]["I"] == 48
    assert r["oa_invariants"]["OA_plus"]["det_flattening_01"] == 1
    assert r["oa_invariants"]["OA_minus"]["det_flattening_01"] == -1
    assert r["oa_invariants"]["OA_plus"]["R_absolute"] == "1/84934656"
    assert r["oa_invariants"]["OA_minus"]["R_absolute"] == "-1/5308416"
    assert r["pt_ranks_01"] == {"OA_plus": 16, "OA_minus": 16,
                                "m0": 14, "m1": 12}


def test_d4_q8_wedderburn_exact_rank_20():
    r = S.check_C07_d4_q8()
    for key in ("D4", "Q8"):
        w = r["wedderburn"][key]
        assert w["phi_rank"] == 8
        assert w["irrep_homomorphism"] and w["character_homomorphisms"]
        assert w["irrep_span_rank"] == 4
        assert w["transformed_support"] == 20
        assert w["char_block_nonzero"] == 4
        assert w["matrix_block_nonzero"] == 16
        assert w["mixed_nonzero"] == 0
        assert w["char_block_is_512_unit4"] is True
        assert w["matrix_block_is_64_K4"] is True
        assert w["six_box_diagonal_only"] is True
        assert w["six_box_coefficients"] == ["512", "512", "512", "512",
                                             "64", "64"]
        assert r["groups"][key]["profile_ranks"] == [8, 8, 20, 8, 8, 8, 8]
        assert r["groups"][key]["flatten_rank_mask5"] == 20
    assert r["rank_conclusion"]["R"] == 20
    assert r["rank_conclusion"]["Rbar"] == 20


def test_interval_ledger_and_no_go_labels():
    r8 = S.check_C08_asymptotic_intervals()
    iv = r8["intervals"]
    assert iv["OA_plus"]["Q_tilde"] == "[3, 4]"
    assert iv["OA_plus"]["R_tilde"] == "[16, 16]"
    assert iv["m0"]["R_tilde"] == "[12, 16]"
    assert iv["Y3"]["R_tilde"] == "[3, 3]"
    assert iv["D4"]["Q_tilde"].startswith("[8, 8]")
    assert iv["U3"]["R_tilde"].startswith("[3, 3931/1000)")
    r9 = S.check_C09_restriction_separation_ledger()
    assert r9["full_rank_singleton_rigidity_applies"] is True
    r10 = S.check_C10_no_go_and_open_ledger()
    assert any("D4/Q8" in x for x in r10["no_gos"])
    assert any("omega>2" in x for x in r10["no_gos"])


def test_exact_arithmetic_helpers():
    F = C.F
    # Q(i) arithmetic exact
    assert C.q_mul((F(0), F(1)), (F(0), F(1))) == (F(-1), F(0))
    assert C.q_inv((F(0), F(1))) == (F(0), F(-1))
    assert C.rank_qi([[C.Q1, C.Q0], [C.Q0, C.Q1]]) == 2
    # flatten rank agrees between sparse integer and dense Fraction paths
    pr = C.profile_report(C.alt3_tensor()[1], (3, 3, 3), gram=False)
    rows, nr, nc = C.flatten_rows(C.alt3_tensor()[1], (3, 3, 3), 5)
    dense = [[0] * nc for _ in range(nr)]
    for i, row in enumerate(rows):
        for j, v in row.items():
            dense[i][j] = v
    assert C.rank_int_rows(rows) == C.rank_dense_frac(dense) == pr["ranks"][2]
