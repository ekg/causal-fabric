"""Tests for Round-18 lane ``round18_operator_matroids`` (prefix R18OPMAT-)."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

import pytest

from experiments.round18_operator_matroids import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round18_operator_matroids"


def _load_results():
    return json.loads((LANE_DIR / "data" / "results.json").read_text(encoding="utf-8"))


def _load_manifest():
    return json.loads((LANE_DIR / "manifest.json").read_text(encoding="utf-8"))


def _assert_json_exact(obj, path="root"):
    if isinstance(obj, float):
        raise AssertionError(f"float found at {path}")
    if isinstance(obj, Fraction):
        raise AssertionError(f"Fraction found at {path}")
    if isinstance(obj, dict):
        for k, v in obj.items():
            _assert_json_exact(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            _assert_json_exact(v, f"{path}[{i}]")


def test_results_schema_and_no_floats():
    results = _load_results()
    assert results["lane"] == "round18_operator_matroids"
    assert results["prefix"] == "R18OPMAT-"
    assert results["summary"]["check_count"] == 8
    assert results["summary"]["check_failures"] == 0
    assert results["summary"]["failed_checks"] == []
    _assert_json_exact(results)
    for name in results["summary"]["check_names"]:
        assert results["checks"][name]["check_ok"] is True


def test_manifest_hashes_and_source_coverage():
    manifest = _load_manifest()
    results_path = LANE_DIR / "data" / "results.json"
    blob = results_path.read_bytes()
    assert manifest["results_sha256"] == hashlib.sha256(blob).hexdigest()
    assert manifest["results_bytes"] == len(blob)
    src = manifest["source_sha256"]
    for rel in [
        "experiments/round18_operator_matroids/__init__.py",
        "experiments/round18_operator_matroids/core.py",
        "experiments/round18_operator_matroids/sections.py",
        "experiments/round18_operator_matroids/run_all.py",
        "experiments/round18_operator_matroids/notes.md",
        "experiments/round18_operator_matroids/claims.tsv",
        "tests/test_round18_operator_matroids.py",
    ]:
        assert rel in src
        assert src[rel] == hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
    assert manifest["check_count"] == 8
    assert manifest["claim_count"] == 11


def test_claims_tsv_shape():
    text = (LANE_DIR / "claims.tsv").read_text(encoding="utf-8").splitlines()
    assert text[0].split("\t") == [
        "id", "claim", "status", "evidence", "source",
        "assumptions", "strongest_objection", "owner", "round",
    ]
    rows = [ln for ln in text[1:] if ln.strip()]
    assert len(rows) == 11
    allowed = {"proved", "independently reproduced", "conjectural", "refuted", "open"}
    ids = []
    for ln in rows:
        cols = ln.split("\t")
        assert len(cols) == 9, (len(cols), ln[:80])
        assert cols[0].startswith("R18OPMAT-")
        assert cols[2] in allowed
        assert cols[7] == "round18-operator-matroids"
        assert cols[8] == "18"
        ids.append(cols[0])
    assert ids[0] == "R18OPMAT-01"
    assert len(set(ids)) == len(ids)


def test_deterministic_results_rebuild():
    results = _load_results()
    rebuilt = run_all.build_results()
    blob_new = (json.dumps(rebuilt, sort_keys=True, indent=2) + "\n").encode("utf-8")
    blob_old = (LANE_DIR / "data" / "results.json").read_bytes()
    assert blob_new == blob_old


def test_sources_startup_recorded():
    results = _load_results()
    s = results["checks"]["sources_and_status"]
    assert s["startup_web_search"]["performed_before_any_lane_edit"] is True
    assert "my0tupus92r2r9" in s["startup_web_search"]["search_response_ids"]
    assert "my0tur0lv33x9u" in s["startup_web_search"]["search_response_ids"]
    fetched = s["startup_web_search"]["fetch_response_ids"]
    for rid in ["my0tvds1q3mfzg", "my0tveuiscvdek", "my0tvm3xmjdp91", "my0tvlkgowhotv"]:
        assert rid in fetched
    ids = {x["id"] for x in s["sources"]}
    assert {"DM18", "IQS17", "FR04", "GGOW16", "CVZ18"}.issubset(ids)


def test_operator_invariant_axioms_recomputed():
    results = _load_results()
    ax = results["checks"]["operator_invariant_axioms"]
    norm = ax["normalization_on_D_r"]
    assert [(x["r"], x["maxrank"], x["ncrank"]) for x in norm] == [
        (1, 1, 1), (2, 2, 2), (3, 3, 3), (4, 4, 4)
    ]
    mf = ax["multiplicativity_failure"]
    assert mf["W_row_maxrank"] == 1 and mf["W_col_maxrank"] == 1
    assert mf["W_product_maxrank"] == 2
    assert mf["maxrank_multiplicativity_holds"] is False
    assert mf["W_row_ncrank"] == 1 and mf["W_col_ncrank"] == 1
    assert mf["W_product_ncrank_upper"] == 2
    assert mf["ncrank_multiplicativity_holds"] is False
    mm = ax["minrank_monotonicity_failure"]
    assert mm["restriction_recomputed_exactly"] is True
    assert mm["minrank_T"] == 1 and mm["minrank_S"] == 2
    assert mm["monotone"] is False

    # independent recomputation of the multiplicativity witness via core
    T1, T2 = core.tensor_mult_pair()
    W1, _, _ = core.slice_matrices(T1, 1, 2, (0,))
    W2, _, _ = core.slice_matrices(T2, 1, 2, (0,))
    W12 = core.tensor_product_space(W1, W2)
    assert core.space_dim(W1) == 2 and core.space_dim(W2) == 2
    assert core.rank_of_combination(W12, [core.F(1), core.F(1), core.F(1), core.F(-1)]) == 2
    assert core.shrink_defect(W12, core.eye(4))["defect"] == 2


def test_catalogue_values_and_derksen_makam_inequalities():
    results = _load_results()
    cat = results["checks"]["catalogue_values"]
    assert cat["all_hold"] is True
    by = {r["tensor"]: r for r in cat["catalogue"]}
    expected = {
        "T_trivial": (4, 4, 4), "T_pauli": (4, 4, 4), "T_alt": (4, 4, 4),
        "K4": (4, 4, 4), "OA_plus": (16, 4, 4), "OA_minus": (16, 4, 4),
        "<4>_4": (4, 4, 4), "MM2": (4, 4, 4), "<4>_3": (4, 4, 4),
        "<2>_3": (2, 2, 2), "W3": (2, 2, 2), "Tx": (1, 2, 2),
        "T_sk": (3, 2, 3), "S_prime": (3, 3, 3),
    }
    for name, (dw, mr, nr) in expected.items():
        row = by[name]
        assert row["dim_W"] == dw, name
        assert row["maxrank"] == mr, name
        assert row["ncrank"] == nr, name
        assert mr <= nr < 2 * mr, name


def test_ncrank_skew_blowup_independent():
    Tsk = core.tensor_skew()
    W, dr, dc = core.slice_matrices(Tsk, 1, 2, (0,))
    assert dr == dc == 3
    assert core.space_dim(W) == 3
    # every basis matrix is skew-symmetric; explicit rank-2 witness
    for M in W:
        assert core.transpose(M) == core.mat_scale(M, core.F(-1))
    assert core.rank_of_combination(W, [core.F(1), core.F(0), core.F(0)]) == 2
    s1 = [[core.F(1), core.F(0)], [core.F(0), core.F(0)]]
    s2 = [[core.F(0), core.F(1)], [core.F(1), core.F(0)]]
    s3 = [[core.F(0), core.F(0)], [core.F(0), core.F(1)]]
    bu = core.blowup_element(W, [s1, s2, s3])
    assert bu["d"] == 2 and bu["rank"] == 6
    results = _load_results()
    assert results["checks"]["nc_rank_and_shrinkability"]["skew_blowup_certificate"]["blowup_element"]["rank"] == 6


def test_matched_spectrum_separation_independent():
    Tsk = core.tensor_skew()
    Sp = core.tensor_s_prime()
    masks = core.MASKS_3
    p1 = core.cut_profiles(Tsk, masks)
    p2 = core.cut_profiles(Sp, masks)
    assert [x["gram_charpoly"] for x in p1] == [x["gram_charpoly"] for x in p2]
    assert [x["gram_rank"] for x in p1] == [x["gram_rank"] for x in p2] == [3, 3, 3, 3, 3, 3, 1]
    assert all(x["flat"] for x in p1) and all(x["flat"] for x in p2)
    assert any(x["gram"] != y["gram"] for x, y in zip(p1, p2))
    Wsk, _, _ = core.slice_matrices(Tsk, 1, 2, (0,))
    Wsp, _, _ = core.slice_matrices(Sp, 1, 2, (0,))
    assert core.rank_of_combination(Wsk, [core.F(-1)] * 3) == 2
    assert core.rank_of_combination(Wsp, [core.F(-1)] * 3) == 3
    # explicit determinant certificate for S_prime
    M = core.zeros(3, 3)
    for c, A in zip([core.F(-1)] * 3, Wsp):
        for i in range(3):
            for j in range(3):
                M[i][j] += c * A[i][j]
    assert core.det(M) == -2
    results = _load_results()
    m = results["checks"]["matched_spectrum_separation"]
    assert m["profiles"]["charpolys_equal_all_masks"] is True
    assert m["monotone_values"]["maxrank_separates"] is True
    assert m["monotone_values"]["ncrank_separates"] is False
    assert m["monotone_values"]["class_K_gauge_value_both"] == 3


def test_incidence_rank_loci_and_nonmonotonicity():
    results = _load_results()
    d = results["checks"]["incidence_rank_loci"]
    gf = d["gf3_rank_distributions"]
    assert gf["W_sk"]["rank_counts"] == {"0": 1, "2": 26}
    assert gf["W_S_prime"]["rank_counts"] == {"0": 1, "2": 10, "3": 16}
    nw = d["rank_locus_nonmonotonicity"]
    assert nw["W_sk_rank1_count_gf3"] == 0
    assert nw["W_Ssk_dim"] == 2
    assert nw["W_Ssk_rank1_count_gf3"] == 8
    assert nw["rank1_locus_count_increases_under_restriction"] is True


def test_sheaf_incidence_and_duality_independent():
    Td, Sd, maps = core.tensor_diag_restriction_pair()
    assert core.apply_local_maps(Td, maps)[1] == Sd[1]
    iTd = core.kernel_incidence(Td, [0], [0, 1])["intersection_dim"]
    iTx = core.kernel_incidence(core.tensor_Tx(), [0], [0, 1])["intersection_dim"]
    assert iTd == 0 and iTx == 2
    A0 = [[core.F(2), core.F(0)], [core.F(0), core.F(1)]]
    A1 = [[core.F(1), core.F(1)], [core.F(0), core.F(1)]]
    Tx_m = core.apply_local_maps(core.tensor_Tx(), [A0, A1, core.eye(2)])
    assert core.kernel_incidence(Tx_m, [0], [0, 1])["intersection_dim"] == 2

    Tdual, Sdual = core.tensor_dual_pair()
    Wd, _, _ = core.slice_matrices(Tdual, 1, 2, (0,))
    Wsd, _, _ = core.slice_matrices(Sdual, 1, 2, (0,))
    Wdp = core.orthogonal_complement_basis(Wd, 2)
    Wsp = core.orthogonal_complement_basis(Wsd, 2)
    assert core.space_dim(Wdp) == 2 and core.space_dim(Wsp) == 3
    assert core.rank_of_combination(Wdp, [core.F(1), core.F(0)]) == 1
    # W(S)^perp contains I2
    found = False
    for c1 in (-1, 0, 1):
        for c2 in (-1, 0, 1):
            for c3 in (-1, 0, 1):
                M = core.zeros(2, 2)
                for c, A in zip((c1, c2, c3), Wsp):
                    for i in range(2):
                        for j in range(2):
                            M[i][j] += core.F(c) * A[i][j]
                if M == core.eye(2):
                    found = True
    assert found


def test_classification_ledger_and_open_ledger():
    results = _load_results()
    led = results["checks"]["classification_no_go_ledger"]
    table = led["axiom_verdict_table"]
    names = {row["invariant"] for row in table}
    assert any("maxrank" in n for n in names)
    assert any("ncrank" in n for n in names)
    assert any("sheaf" in n for n in names)
    assert any("dual" in n for n in names)
    assert len(led["no_go_ledger"]) >= 4
    assert len(led["open_ledger"]) >= 4
    assert led["caps"]["blowup_d_max"] == 2
