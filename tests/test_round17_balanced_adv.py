"""Tests for Round-17 Wave-3 lane `round17_balanced_adv`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round17_balanced_adv import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round17_balanced_adv"
RESULTS = json.loads((LANE / "data" / "results.json").read_text())
MANIFEST = json.loads((LANE / "manifest.json").read_text())


def _check(name):
    rows = [c for c in RESULTS["finite_checks"] if c["name"] == name]
    assert len(rows) == 1, name
    return rows[0]


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round17_balanced_adv"
    assert RESULTS["owner"] == "round17-balanced-adv"
    assert RESULTS["round"] == 17
    assert RESULTS["prefix"] == "R17BALADV-"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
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
    assert len(rows) - 1 == 12
    seen = set()
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0].startswith("R17BALADV-")
        assert r[0] not in seen
        seen.add(r[0])
        assert r[7] == "round17-balanced-adv"
        assert r[8] == "17"
        assert r[2] in {
            "proved",
            "independently reproduced",
            "numerically supported",
            "conjectural",
            "refuted",
        }
        assert all(len(x.strip()) > 0 for x in r[:7])


def test_all_finite_checks_pass():
    assert RESULTS["summary"]["check_count"] == 17
    assert RESULTS["summary"]["check_failures"] == 0
    assert RESULTS["summary"]["all_ok"] is True
    assert len(RESULTS["finite_checks"]) == 17
    assert all(c["ok"] for c in RESULTS["finite_checks"])


def _walk_exact(obj, path="root"):
    if isinstance(obj, dict):
        for k, v in obj.items():
            _walk_exact(v, path + "." + str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            _walk_exact(v, "%s[%d]" % (path, i))
    else:
        assert not isinstance(obj, float), "float found at %s" % path
        assert isinstance(obj, (str, int, bool)) or obj is None, (
            "unexpected type at %s: %r" % (path, type(obj))
        )


def test_no_float_no_random_no_clock():
    for name in ("core.py", "run_all.py"):
        src = (LANE / name).read_text()
        for forbidden in (
            "float(",
            "import random",
            "random.",
            "import time",
            "time.time",
            "datetime",
            "import numpy",
            "import math",
            "math.",
            "numpy",
        ):
            assert forbidden not in src, (name, forbidden)
    # parse_float hook: results.json must contain no floating point literal
    def _reject(s):
        raise AssertionError("float literal in results.json: %s" % s)

    json.loads((LANE / "data" / "results.json").read_text(), parse_float=_reject)
    _walk_exact(RESULTS)
    _walk_exact(json.loads((LANE / "manifest.json").read_text()))


def test_no_sibling_imports():
    import ast

    for name in ("core.py", "run_all.py"):
        src = (LANE / name).read_text()
        tree = ast.parse(src)
        imported = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.extend(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                imported.append(mod)
                imported.extend((mod + "." + a.name).strip(".") for a in node.names)
        for mod in imported:
            if mod in ("", "core") or mod.startswith("."):
                continue  # lane-local relative import of core
            assert not mod.startswith("experiments"), (name, mod)
            assert not mod.startswith("round17_"), (name, mod)
            assert not mod.startswith("round16_"), (name, mod)
            assert "round17_" not in mod, (name, mod)
            root = mod.split(".")[0]
            assert root in {
                "__future__",
                "fractions",
                "itertools",
                "collections",
                "hashlib",
                "json",
                "pathlib",
                "ast",
            }, (name, mod)


def test_flat_blindness_pairs_and_scans():
    for name in (
        "Y3_U3_B_matched_balanced_flat",
        "Delta4_M2_B_matched_balanced_flat",
        "OA_AME44_pair_B_matched_flat_balanced",
    ):
        row = _check(name)
        assert row["ok"] is True
        det = row["detail"]
        assert det.get("flat", det.get("all_cuts_flat")) is True
    for m in (1, 2, 3):
        row = _check("T1_T2_m%d_structural_certificates" % m)
        assert row["ok"] is True
        det = row["detail"]
        assert det["B_matched"] and det["all_cuts_flat"]
        assert det["balanced"] and det["concise"] and det["connected"]
        assert det["cut_ranks_T1"] == det["cut_ranks_T2"]
        assert min(det["cut_ranks_T1"]) > 1
    scans = _check("all_theta_quantum_blindness_scans")["detail"]
    assert all("rank-sum" in v.get("certificate_kind", "") for v in scans.values())
    for label in ("Y3_U3", "Delta4_M2", "OA_AME44", "T1_T2_m1", "T1_T2_m2", "T1_T2_m3"):
        assert scans[label]["all_equal"] is True, label
        assert scans[label]["mismatch_count"] == 0
    # exact counts of declared weightings
    assert scans["Y3_U3"]["bipartition_count"] == 3
    assert scans["Y3_U3"]["weightings_checked"] == 14
    assert scans["Delta4_M2"]["weightings_checked"] == 14
    assert scans["OA_AME44"]["bipartition_count"] == 7
    assert scans["OA_AME44"]["weightings_checked"] == 254
    assert scans["T1_T2_m1"]["weightings_checked"] == 254
    assert scans["T1_T2_m2"]["bipartition_count"] == 15
    assert scans["T1_T2_m2"]["weightings_checked"] == 240
    assert scans["T1_T2_m3"]["bipartition_count"] == 31
    assert scans["T1_T2_m3"]["weightings_checked"] == 992
    # n=4 laminar/non-laminar split
    lam = _check("noncrossing_laminar_enumeration")["detail"]["n4"]
    assert lam["laminar_subset_count"] == 64
    assert lam["nonlaminar_subset_count"] == 64
    assert lam["total_subsets"] == 128
    assert len(lam["crossing_pairs"]) == 3


def test_rank_certificates():
    y = _check("Y3_U3_rank_separation_exact")["detail"]
    assert y["R_Y3"] == 3
    assert y["R_U3_lower"] == 4 and y["R_U3_upper"] == 6
    assert y["slice_certificate"]["no_rank_one_in_slice_space"] is True
    assert y["slice_certificate"]["slice_dim"] == 3
    d = _check("Delta4_M2_rank_separation_exact")["detail"]
    assert d["R_Delta4"] == 4
    assert d["R_M2_lower"] == 5 and d["R_M2_upper"] == 7
    assert d["strassen7_decomposition_verified"] is True
    assert d["slice_certificate"]["no_rank_one_in_slice_space"] is True
    assert d["slice_certificate"]["slice_dim"] == 4
    assert d["slice_certificate"]["blocks_equal_for_k0_k1"] is True
    for m in (1, 2, 3):
        det = _check("T1_T2_m%d_structural_certificates" % m)["detail"]
        assert det["R_T2_exact"] == 4 * (1 << m)
        assert det["A_flattening_rank_T2"] == 4 * (1 << m)
        assert det["R_T1_lower"] == 4 * (1 << m) + 1
        assert det["R_T1_upper"] == 7 * (1 << m)
        assert det["row_space_obstruction"]["no_rank_one_in_row_space"] is True
    # specific cut ranks for m=1 (canonical masks 1,3,5,7,9,11,13)
    det1 = _check("T1_T2_m1_structural_certificates")["detail"]
    assert det1["cut_ranks_T1"] == [8, 8, 8, 2, 4, 4, 4]
    oa = _check("OA_AME44_pair_B_matched_flat_balanced")["detail"]
    assert oa["support"] == 16
    assert oa["cut_ranks_Tplus"] == [4, 16, 16, 4, 16, 4, 4]
    assert sorted(oa["cut_ranks_Tplus"]) == [4, 4, 4, 4, 16, 16, 16]
    assert oa["cut_ranks_Tplus"] == oa["cut_ranks_Tminus"]


def test_reduction_identities():
    red = RESULTS["reduction"]
    for m in (1, 2, 3):
        assert red["m%d" % m]["all_ok"] is True
    rows1 = {r["mask"]: r for r in red["m1"]["cuts"]}
    # cut {A}: a=1, eta(M_2)=4, one Bell factor rank 2, rank 8
    r = rows1[1]
    assert r["a_cut"] == 1 and r["rank_iota_M2"] == 4 and r["rank_iota_Delta4"] == 4
    assert r["bell_ranks"] == [2] and r["rank_T1"] == r["rank_T2"] == 8
    assert r["factorisation_ok"] is True
    # cut {A,B,C}|D (mask 7): a=0, eta=1, rank 2
    r = rows1[7]
    assert r["a_cut"] == 0 and r["rank_iota_M2"] == 1 and r["rank_iota_Delta4"] == 1
    assert r["bell_ranks"] == [2] and r["rank_T1"] == r["rank_T2"] == 2
    for m in (1, 2, 3):
        for r in red["m%d" % m]["cuts"]:
            assert r["eta_M2_equals_4_to_a"] is True
            assert r["rank_T1"] == r["rank_T2"]
            assert r["rank_iota_M2"] == 4 ** r["a_cut"]
    ids = _check("reduction_algebraic_identities")["detail"]
    assert all(ids.values())
    # ratio identity parameters: a in {0,1} recovered as 4^a = eta(M_2)
    assert ids["iota_Delta4_equals_iota_Delta2_squared"] is True
    assert ids["iota_ABC_Delta2_differs_from_full_diagonal"] is True


def test_boundary_gl_and_balance():
    bd = _check("sharp_flatness_boundary_D2_U2")["detail"]
    assert bd["B_matched"] is True
    assert bd["flat"] is False
    assert bd["separated_by_uniform_CVZ"] is True
    assert bd["sign_of_difference"] == 1
    assert bd["spectrum_D2"] == ["1/3", "2/3"]
    assert bd["spectrum_U2"] == ["2/3", "1/3"]
    gl = _check("GL_unitary_filter_balance_checks")["detail"]
    assert gl["unitary_preserves_B"] is True
    assert gl["nonunitary_filter_changes_B_breaks_matching"] is True
    assert gl["diagonal_balance_iff_squares_equal"] is True
    assert gl["nondiagonal_filter_breaks_balance"] is True


def test_moment_polytope_certificates():
    mp = _check("moment_polytope_finite_certificates")["detail"]
    assert mp["lagrange_restriction_Delta4_to_P4_exact"] is True
    assert mp["P4_prime_equals_diagonal_scaled_P4_exact"] is True
    assert mp["P4_prime_balanced"] is True
    assert mp["minrank_P4_equals_3"] is True
    assert mp["P4_slice_structure_ok"] is True
    assert mp["P4_prime_grams_scalar"]["0"]["scalar"] == "6"
    assert mp["P4_prime_grams_scalar"]["1"]["scalar"] == "4"
    assert mp["P4_prime_grams_scalar"]["2"]["scalar"] == "3"


def test_diagonal_scan_and_grouping():
    scan = _check("diagonal_4qubit_family_bounded_scan")["detail"]
    assert scan["balanced_tensors_scanned"] == 80
    assert scan["profile_classes"] == 5
    assert scan["matched_classes"] == 5
    assert scan["matched_classes_with_nonflat_cuts"] == 2
    assert scan["all_matched_classes_single_gl_orbit_or_flat"] is True
    for c in scan["class_summary"]:
        assert c["class_size"] == 16
        assert c["local_equivalence_all_verified"] is True
    grp = _check("grouping_points_blind_on_lifted_family")["detail"]
    assert grp["m1"]["grouped_dims"] == [32, 4, 2]
    assert grp["m2"]["grouped_dims"] == [64, 4, 2, 2]
    assert grp["m3"]["grouped_dims"] == [128, 4, 2, 2, 2]
    for m in ("m1", "m2", "m3"):
        assert grp[m]["grouped_B_matched"] is True
        assert grp[m]["grouped_all_flat"] is True


def test_mathematical_statement_ledger():
    st = {s["id"]: s for s in RESULTS["mathematical_statements"]}
    assert len(st) == 8
    assert st["Theorem-1-flat-blindness"]["status"] == "proved"
    assert "REFUTED" in st["Theorem-1-flat-blindness"]["statement"]
    assert st["Theorem-2-class-K"]["status"] == "proved"
    assert st["Theorem-6-honest-open"]["status"] == "conjectural"
    assert "omega" in st["Theorem-3c-reduction-lifted-family"]["statement"]
    assert "R~(U_3)" in st["Theorem-3b-reduction-Y3-U3"]["statement"]


def test_core_exact_small_identities():
    # exact rational log comparisons used by the boundary certificate
    assert core.logval_cmp_zero({2: core.Fr(5, 3), 3: -1}) == 1  # 2^(5/3) > 3 (32 > 27)
    assert core.logval_cmp_zero({3: 1, 2: core.Fr(-2, 1)}) == -1  # log2(3/4) < 0
    assert core.logval_cmp_zero({2: 0}) == 0
    # flatness certificate on Delta_3
    G, side_is_S, ds, do, dS, dO = core.flatten_gram(core.tensor_delta(3), [3, 3, 3], 1)
    assert ds == 3 and dS == 3 and dO == 9 and side_is_S
    assert core.mat_rank(G) == 3
    assert core.is_flat_gram(G, 3, 3) is True
    # U_3 (3-qutrit) is balanced: marginal flat I/3 (Gram 2 I_3, trace 6)
    Gw, *_ = core.flatten_gram(core.tensor_U3(), [3, 3, 3], 1)
    assert core.mat_rank(Gw) == 3
    assert core.is_flat_gram(Gw, 3, 6) is True
    # the 3-qubit W state is not flat: marginal diag(2,1)/3 (Gram diag(2,1))
    W = {(0, 0, 1): core.Fr(1), (0, 1, 0): core.Fr(1), (1, 0, 0): core.Fr(1)}
    G2, sidemask, ds2, do2, dS2, dO2 = core.flatten_gram(W, [2, 2, 2], 1)
    assert ds2 == 2 and core.mat_rank(G2) == 2
    assert core.is_flat_gram(G2, 2, 3) is False
    # carries Q(sqrt2,sqrt3) exactness (Quad) used for P'_4
    s2 = core.Quad(0, 1, 0, 0)
    s3 = core.Quad(0, 0, 1, 0)
    s6 = core.Quad(0, 0, 0, 1)
    assert s2 * s2 == 2 and s3 * s3 == 3 and s6 * s6 == 6
    assert s2 * s3 == s6
    assert (s3 * (core.Quad(1) / s3)) == 1
