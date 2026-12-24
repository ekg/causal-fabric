"""Tests for Round-18 Wave-12 lane `round18_mm_border3`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round18_mm_border3 import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_mm_border3"
RESULTS = json.loads((LANE / "data" / "results.json").read_text())
MANIFEST = json.loads((LANE / "manifest.json").read_text())


def _has_float(obj) -> bool:
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def _matmul(A, B):
    n, k, m = len(A), len(B), len(B[0])
    return [[sum(A[i][t] * B[t][j] for t in range(k)) for j in range(m)]
            for i in range(n)]


def _trace(A):
    return sum((A[i][i] for i in range(len(A))), Fraction(0))


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round18_mm_border3"
    assert RESULTS["owner"] == "round18-mm-border3"
    assert RESULTS["round"] == 18
    assert RESULTS["prefix"] == "R18MB3-"
    assert RESULTS["command"] == (
        "python3 -m experiments.round18_mm_border3.run_all"
    )
    assert RESULTS["test_command"] == (
        "python3 -m pytest -q tests/test_round18_mm_border3.py"
    )
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["claim_count"] == 12
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"]
    rebuilt = (
        json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n"
    ).encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 12
    seen = set()
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0] not in seen
        seen.add(r[0])
        assert r[0] == "%02d" % int(r[0])
        assert r[7] == "round18-mm-border3"
        assert r[8] == "18"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "conjectural", "refuted"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    for rel in ["experiments/round18_mm_border3/core.py",
                "experiments/round18_mm_border3/sections.py",
                "experiments/round18_mm_border3/run_all.py"]:
        text = (ROOT / rel).read_text()
        for bad in ["numpy", "scipy", "import random", "import time",
                    "datetime", "math.log", "float(", "math.sqrt"]:
            assert bad not in text, (rel, bad)
    for rel in ["experiments/round18_mm_border3/core.py",
                "experiments/round18_mm_border3/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "experiments.round17_" not in text
        assert "experiments.round18_" not in text
        assert "from experiments" not in text
    assert "Fraction(" not in json.dumps(RESULTS)


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 9
    assert len({c["name"] for c in checks}) == len(checks)
    assert all(x["ok"] for x in checks), [
        x["name"] for x in checks if not x["ok"]
    ]
    assert RESULTS["summary"]["all_checks_passed"] is True


def test_family_witness_and_permutations_recomputed():
    # independent recomputation of the exact delta identities
    for m in [3, 4, 5, 6]:
        w = core.family_witness(m)
        assert w["ok"] is True
        assert w["delta_verified"] is True
        assert w["Z_rank_one"] is True
        assert w["span_ranks"] == [2 * m] * 3
        assert w["U_dims"] == [m] * 3
        assert w["U_pair_sum_dims"] == [2 * m] * 3
        assert w["three_subspace_complementary"] is True
        raw = w["_raw"]
        n = 2 * m
        for l in range(n):
            for i in range(n):
                for j in range(n):
                    val = _trace(_matmul(_matmul(raw["Z"][l], raw["X"][i]),
                                         raw["Y"][j]))
                    want = Fraction(1) if (i == j == l) else Fraction(0)
                    assert val == want, (m, l, i, j, val)
    # m=4 closed-form eigenvalue parameters
    par = core.family_parameters(4)
    assert [str(x) for x in par["s1"]] == ["-2", "1", "1/6", "6"]
    assert [str(x) for x in par["s2"]] == ["1", "-1", "-1/3", "-7"]
    assert [str(x) for x in par["mu"]] == ["1/2", "1", "2", "7/6"]
    # all three leg permutations for m=4 contract canonically
    cert = core.family_restriction_certificate(4)
    assert cert["ok"] is True
    assert [(o["b"], o["a"], o["c"]) for o in cert["orientations"]] == [
        (4, 3, 4), (3, 4, 4), (4, 4, 3)
    ]


def test_m4_integer_certificate_recomputed_independently():
    cert = RESULTS["m4_certificate"]
    assert cert["canonical_contraction_ok"] is True
    assert cert["diag_constants"] == [8, 1, 2, 2, 4, 20, 35, 56]
    assert cert["diag_constants_nonzero"] is True
    assert cert["max_abs_entry"] == 42
    assert cert["size"] == 8
    assert cert["leg_dims"] == [12, 16, 12]
    X = cert["maps"]["X_maps_3x4"]
    Y = cert["maps"]["Y_maps_4x4"]
    Z = cert["maps"]["Z_maps_4x3"]
    diag = cert["diag_constants"]
    assert len(X) == len(Y) == len(Z) == 8
    # independent contraction over the canonical M_{3,4,4} support
    out = [[[0] * 8 for _ in range(8)] for _ in range(8)]
    for i in range(3):
        for j in range(4):
            for k in range(4):
                for l in range(8):
                    x = X[l][i][j]
                    if x == 0:
                        continue
                    for mm in range(8):
                        y = Y[mm][j][k]
                        if y == 0:
                            continue
                        for n in range(8):
                            z = Z[n][k][i]
                            if z != 0:
                                out[l][mm][n] += x * y * z
    for l in range(8):
        for mm in range(8):
            for n in range(8):
                want = diag[l] if (l == mm == n) else 0
                assert out[l][mm][n] == want, (l, mm, n, out[l][mm][n])


def test_exact_bounds_and_targets():
    assert core.quadratic_upper(4, 3, 4) == Fraction(8)
    assert core.quadratic_upper(3, 4, 4) == Fraction(8)
    assert core.integer_refinement_upper(4, 3, 4)["bound"] == 8
    assert core.integer_refinement_upper(3, 4, 4)["bound"] == 8
    for m in [3, 4, 5, 6, 7, 8]:
        assert core.quadratic_upper(m, 3, m) == Fraction(2 * m)
        assert core.integer_refinement_upper(m, 3, m)["bound"] == 2 * m
        assert core.kmz_border_value(m, 3, m) == 3 * m - 2
        assert core.min_cut(m, 3, m) == 3 * m
    assert core.kmz_border_value(3, 4, 4) == 10
    # m=2 exception
    m2 = core.m2_exception_data()
    assert m2["quadratic_min"] == "18/5"
    assert m2["integer_refinement_bound"] == 3
    assert m2["exact_Q"] == 3 and m2["two_m"] == 4
    assert m2["coordinate_matching_size"] == 3
    w = m2["coordinate_witness"]
    assert w is not None
    assert core._clean_coordinate([tuple(t) for t in w], 2, 2, 3)
    # targets ledger
    tgt = RESULTS["targets"]["status"]
    assert tgt["Q(M_{3,4,4})"]["after"] == "8 exact"
    assert tgt["Q(M_{3,4,4})"]["changed"] is True
    assert tgt["Q(M_5)"]["after"] == "[12,14]"
    assert tgt["Q(M_5)"]["changed"] is False
    assert tgt["R(M_3)"]["after"] == "[17,23]"
    assert tgt["R(M_4)"]["after"] == "[31,48]"
    assert tgt["omega_gt_2"]["proved"] is False
    assert tgt["Qtilde(M_{3,4,4})"]["after"] == "[8,12]"


def test_koszul_caps_and_asymptotic_obstruction_recomputed():
    # independent direct cap computation (no helper reuse)
    from math import comb

    def cap(D0, D1, D2):
        best = Fraction(0)
        for d in range(1, D0 + 1):
            for p in range(d):
                num = min(comb(d, p) * D1, comb(d, p + 1) * D2)
                val = Fraction(num, comb(d - 1, p))
                if val > best:
                    best = val
        return best

    assert cap(4, 4, 4) == Fraction(6)
    assert cap(9, 9, 9) == Fraction(81, 5)
    assert cap(16, 16, 16) == Fraction(30)
    assert cap(25, 25, 25) == Fraction(625, 13)
    assert cap(12, 16, 12) == Fraction(176, 7)
    assert cap(9, 12, 12) == Fraction(108, 5)
    assert cap(16, 16, 16) < 31  # M_4 cap strictly below 2n^2-1
    # reported catalogue matches
    rows = {tuple(r["format"]): r for r in RESULTS["koszul"]["cap_catalogue"]}
    assert rows[(4, 4, 4)]["best_cap"] == "30"
    assert rows[(4, 4, 4)]["cap_strictly_below_truth"] is True
    assert rows[(3, 3, 3)]["best_cap"] == "81/5"
    assert rows[(5, 5, 5)]["best_cap"] == "625/13"
    assert rows[(3, 4, 4)]["best_cap"] == "176/7"
    assert rows[(3, 4, 4)]["best_cap_ceil"] == 26
    # asymptotic inequality: min(bk/x, ck/y) <= (bk+ck)/(x+y)
    for (b, c) in [(2, 3), (4, 6), (9, 16)]:
        for k in [1, 2, 3]:
            bk, ck = b ** k, c ** k
            for x in range(1, 15):
                for y in range(1, 15):
                    if bk * y <= ck * x:
                        assert bk * (x + y) <= (bk + ck) * x
                    else:
                        assert ck * (x + y) <= (bk + ck) * y
    # square closed-form cap <= 2 n^{2k}
    for n in [2, 3, 4]:
        for k in [1, 2, 3, 4]:
            side = n ** k
            leg = n ** (2 * k)
            if side % 2 == 0:
                capv = 2 * leg - 2
            else:
                capv = Fraction(2 * leg * leg, leg + 1)
            assert capv <= 2 * leg
    assert RESULTS["koszul"]["asymptotic"]["square_asymptotic_cap"] == "n^2"
    assert RESULTS["koszul"]["asymptotic"]["consequence"].find("omega > 2") >= 0


def test_provenance_and_open_ledger():
    prov = RESULTS["provenance"]
    ids = prov["startup"]["fetch_content_response_ids"]
    for want in ["my10z0nbpm8mqi", "my10z19fddesqa", "my10ypen49vy52",
                 "my10yzf1ur0tnb", "my10yzydcpz6k6"]:
        assert want in ids
    for want in ["my10qdcngpu23d", "my10y3jnstl2mw", "my10zcp0teeeuo"]:
        assert want in prov["startup"]["web_search_response_ids"]
    src_ids = {s["id"] for s in prov["sources"]}
    assert {"KMZ20", "WZ25", "CHL19", "LANDSBERG06", "HEXAGON26"} <= src_ids
    assert prov["lane_prefix"] == "R18MB3-"
    neg = RESULTS["honest_negatives"]
    assert len(neg["items"]) >= 8
    assert len(neg["open_ledger"]["open_items"]) >= 6
    assert any("omega > 2" in x for x in neg["items"])
