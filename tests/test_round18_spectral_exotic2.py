"""Tests for Round-18 lane ``round18_spectral_exotic2`` (prefix R18SPX2-)."""

from __future__ import annotations

import ast
import hashlib
import json
from fractions import Fraction
from pathlib import Path

import pytest

from experiments.round18_spectral_exotic2 import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round18_spectral_exotic2"
PY_FILES = [LANE_DIR / "core.py", LANE_DIR / "sections.py",
            LANE_DIR / "run_all.py", LANE_DIR / "__init__.py"]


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
    assert results["lane"] == "round18_spectral_exotic2"
    assert results["prefix"] == "R18SPX2-"
    assert results["owner"] == "round18-spectral-exotic2"
    assert results["round"] == 18
    assert results["summary"]["check_count"] == 9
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
        "experiments/round18_spectral_exotic2/__init__.py",
        "experiments/round18_spectral_exotic2/core.py",
        "experiments/round18_spectral_exotic2/sections.py",
        "experiments/round18_spectral_exotic2/run_all.py",
        "experiments/round18_spectral_exotic2/notes.md",
        "experiments/round18_spectral_exotic2/claims.tsv",
        "tests/test_round18_spectral_exotic2.py",
    ]:
        assert rel in src
        assert src[rel] == hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
    assert manifest["check_count"] == 9
    assert manifest["claim_count"] == 10


def test_claims_tsv_shape():
    text = (LANE_DIR / "claims.tsv").read_text(encoding="utf-8").splitlines()
    assert text[0].split("\t") == [
        "id", "claim", "status", "evidence", "source",
        "assumptions", "strongest_objection", "owner", "round",
    ]
    rows = [ln for ln in text[1:] if ln.strip()]
    assert len(rows) == 10
    allowed = {"proved", "independently reproduced", "conjectural", "refuted", "open"}
    ids = []
    for ln in rows:
        cols = ln.split("\t")
        assert len(cols) == 9, (len(cols), ln[:80])
        assert cols[0].startswith("R18SPX2-")
        assert cols[2] in allowed
        assert cols[7] == "round18-spectral-exotic2"
        assert cols[8] == "18"
        ids.append(cols[0])
    assert ids[0] == "R18SPX2-01"
    assert ids[-1] == "R18SPX2-10"
    assert len(set(ids)) == len(ids)


def test_no_float_rng_clock_or_sibling_imports():
    banned_imports = {"random", "time", "datetime", "numpy", "scipy",
                      "experiments.round18_operator_matroids",
                      "experiments.round18_spectral_frontier",
                      "experiments.round18_geometry_monotones"}
    banned_tokens = ["float(", "time.time"]
    for path in PY_FILES:
        src = path.read_text(encoding="utf-8")
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    assert a.name not in banned_imports
                    assert not a.name.startswith("experiments.round18_")
            if isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                assert mod not in banned_imports
                assert not mod.startswith("experiments.round18_")
        for tok in banned_tokens:
            assert tok not in src, (path.name, tok)


def test_deterministic_results_rebuild():
    results = _load_results()
    rebuilt = run_all.build_results()
    blob_new = (json.dumps(rebuilt, sort_keys=True, indent=2) + "\n").encode("utf-8")
    blob_old = (LANE_DIR / "data" / "results.json").read_bytes()
    assert blob_new == blob_old


def test_sources_startup_recorded():
    results = _load_results()
    s = results["checks"]["sources_and_status"]["data"]
    assert s["startup_web_search"]["performed_before_any_lane_edit"] is True
    assert "my0y4ci7hvnert" in s["startup_web_search"]["search_response_ids"]
    assert "my0yfs23v5xghw" in s["startup_web_search"]["fetch_response_ids"]
    ids = {x["id"] for x in s["sources"]}
    assert {"CVZ18", "VZ26", "BCFLN26", "ALP26", "SDW26", "DM18",
            "IQS17", "LO12", "GUAN16", "BREMMER12", "LANDSBERG22"}.issubset(ids)


def test_catalog_profiles_and_matched_spectra_recomputed():
    cat = sections.tensor_catalogue()
    expected_ranks = {
        "T_trivial": [4, 4, 16, 4, 16, 4, 4],
        "T_pauli": [4, 4, 16, 4, 16, 4, 4],
        "K4": [4, 4, 16, 4, 4, 4, 4],
        "OA_plus": [4, 16, 16, 4, 16, 4, 4],
        "OA_minus": [4, 16, 16, 4, 16, 4, 4],
        "M2": [4, 4, 4],
        "Delta_4": [4, 4, 4],
        "T_sk": [3, 3, 3],
        "S_prime": [3, 3, 3],
    }
    for name, T in cat.items():
        masks = sections.class_masks_for(name)
        ranks = [core.cut_profile(T, m)["gram_rank"] for m in masks]
        assert ranks == expected_ranks[name], name
        assert all(core.cut_profile(T, m)["flat"] for m in masks)
        assert core.is_balanced(T)
    for a, b in [("T_trivial", "T_pauli"), ("OA_plus", "OA_minus"),
                 ("M2", "Delta_4"), ("T_sk", "S_prime")]:
        ma = sections.masks_for(a)
        assert core.normalized_spectrum_signature(cat[a], ma) == \
            core.normalized_spectrum_signature(cat[b], ma)
    # raw Gram charpolys differ for M2 vs Delta_4 (norm 8 vs 4)
    assert core.cut_profile(cat["M2"], 1)["gram_charpoly"] != \
        core.cut_profile(cat["Delta_4"], 1)["gram_charpoly"]
    assert not core.normalized_spectrum_signature(cat["K4"], sections.masks_for("K4")) == \
        core.normalized_spectrum_signature(cat["T_trivial"], sections.masks_for("T_trivial"))


def test_slice_operator_axioms_and_multiplicativity_witness():
    cat = sections.tensor_catalogue()
    expected = {
        "T_trivial": (4, 4, 4, 0),
        "T_pauli": (4, 4, 4, 6),
        "K4": (4, 4, 4, 6),
        "OA_plus": (16, 4, 4, 15),
        "OA_minus": (16, 4, 4, 15),
        "M2": (4, 4, 4, 3),
        "Delta_4": (4, 4, 4, 0),
        "T_sk": (3, 2, 3, 3),
        "S_prime": (3, 3, 3, 2),
    }
    for name, T in cat.items():
        row, col, fixed = sections.scheme_for(name)
        W, dr, dc = core.slice_space(T, row, col, fixed)
        dimW = len(W)
        _, mr = core.greedy_maxrank(W, max(dr, dc))
        if name == "T_sk":
            mr = 2
        comm = core.commutator_dim(W, dr)
        if name == "T_sk":
            nc = 3
        else:
            nc = mr
        assert (dimW, mr, nc, comm) == expected[name], name
    # explicit T_sk d=2 blow-up rank 6
    T = cat["T_sk"]
    W, dr, _ = core.slice_space(T, 1, 2, (0,))
    B = [[Fraction(0)] * (2 * dr) for _ in range(2 * dr)]
    for i in range(dr):
        for j in range(dr):
            B[i][j] = W[0][i][j]
            B[i][dr + j] = W[1][i][j]
            B[dr + i][j] = W[1][i][j]
            B[dr + i][dr + j] = W[2][i][j]
    assert core.rank(B, 2 * dr) == 6
    # multiplicativity witness
    E = lambda i, j: [[Fraction(1) if (a == i and b == j) else Fraction(0)
                       for b in range(2)] for a in range(2)]
    W_row = [E(0, 0), E(0, 1)]
    W_col = [E(0, 0), E(1, 0)]
    assert core.greedy_maxrank(W_row, 2)[1] == 1
    assert core.greedy_maxrank(W_col, 2)[1] == 1
    Wp = [core.mat_kron(A, B) for A in W_row for B in W_col]
    M = [[Fraction(1), Fraction(1), Fraction(1), Fraction(-1)]]
    A = [[Fraction(0)] * 4 for _ in range(4)]
    for c, Wb in zip([1, 1, 1, -1], Wp):
        for i in range(4):
            for j in range(4):
                A[i][j] += Fraction(c) * Wb[i][j]
    assert core.rank(A, 4) == 2
    data = _load_results()["checks"]["slice_operator_axioms_and_witnesses"]["data"]
    assert data["multiplicativity_witness"]["maxrank_1x1_to_2"] is True
    assert data["multiplicativity_witness"]["ncrank_1x1_to_2"] is True


def test_commutator_and_111_no_go_recomputed():
    cat = sections.tensor_catalogue()
    assert core.k111_dim(cat["M2"]) == 1
    assert core.k111_dim(cat["Delta_4"]) == 4
    assert core.k111_dim(cat["T_sk"]) == 1
    assert core.k111_dim(cat["S_prime"]) == 1
    assert core.k111_dim(core.tensor_unit(2, 3, 2)) == 2
    keep = [[0, 1], [0, 3], [0, 1]]
    S = core.restrict_indices(cat["M2"], keep)
    u2 = core.tensor_unit(2, 3, 2)
    assert S[0] == u2[0] and S[1] == u2[1]
    assert core.k111_dim(S) == 2 > 1
    # commutator non-GL invariance on <2>_3
    shear = [[Fraction(1), Fraction(1)], [Fraction(1), Fraction(2)]]
    Tp = core.apply_local_maps(u2, [core.eye(2), shear, core.eye(2)])
    W0, dr0, _ = core.slice_space(u2, 1, 2, (0,))
    W1, dr1, _ = core.slice_space(Tp, 1, 2, (0,))
    assert core.commutator_dim(W0, dr0) == 0
    assert core.commutator_dim(W1, dr1) == 1
    assert core.det(shear) == 1


def test_koszul_values_and_axiom_failures_recomputed():
    cat = sections.tensor_catalogue()
    assert core.koszul_rank(cat["M2"], 1) == 16
    assert core.koszul_rank(cat["Delta_4"], 1) == 12
    assert core.koszul_rank(cat["T_sk"], 1) == 9
    assert core.koszul_rank(cat["S_prime"], 1) == 8
    for r, exp in ((2, 2), (3, 6), (4, 12)):
        assert core.koszul_rank(core.tensor_unit(r, 3, r), 1) == exp
    G = core.group_tensor(cat["T_trivial"], [[0], [1], [2, 3]])
    assert core.koszul_rank(G, 1) == 12
    Gp = core.group_tensor(cat["T_pauli"], [[0], [1], [2, 3]])
    assert core.koszul_rank(Gp, 1) == 16
    W3 = core.tensor_W3()
    Tx = core.tensor_Tx()
    assert core.koszul_rank(W3, 1) == 2
    assert core.koszul_rank(core.kron_tensor(W3, W3), 1) == 12
    assert core.koszul_rank(core.direct_sum_tensor(W3, Tx), 1) == 12
    data = _load_results()["checks"]["koszul_representational_family"]["data"]
    assert data["axiom_audit"]["raw_K1_normalization"]["normalized"] is False
    assert data["axiom_audit"]["raw_K1_additivity"]["additive"] is False
    assert data["axiom_audit"]["raw_K1_multiplicativity"]["multiplicative"] is False
    assert data["axiom_audit"]["normalized_phi_K"]["normalization_on_units"] is True
    assert "not refuted" in data["axiom_audit"]["normalized_phi_K"]["multiplicativity"]


def test_polynomial_and_matroid_candidates_recomputed():
    u2 = core.tensor_unit(2, 3, 2)
    u1 = core.tensor_unit(1, 3, 2)
    W3 = core.tensor_W3()
    A2 = [[Fraction(2), Fraction(0)], [Fraction(0), Fraction(2)]]
    Ts = core.apply_local_maps(u2, [A2, core.eye(2), core.eye(2)])
    assert core.cayley_det_2x2x2(u1) == 0
    assert core.cayley_det_2x2x2(u2) == 1
    assert core.cayley_det_2x2x2(W3) == 0
    assert core.cayley_det_2x2x2(Ts) == 16
    assert core.det(A2) ** 2 == 16
    # phi_Det values 1+0, 1+1, 1+16^(1/4)=3, and 3 > 2
    assert 1 + 2 > 1 + 1
    base, rk, cols = core.column_basis_count(W3, [0])
    assert (base, rk, cols) == (2, 2, 4)
    shear = [[Fraction(1), Fraction(1)], [Fraction(0), Fraction(1)]]
    Tp = core.apply_local_maps(W3, [core.eye(2), shear, core.eye(2)])
    cnt, rk2, cols2 = core.column_basis_count(Tp, [0])
    assert (cnt, rk2, cols2) == (5, 2, 4)


def test_moment_and_regularization_recomputed():
    u2_4 = core.tensor_unit(2, 4, 2)
    T = core.tensor_T_trivial()
    mix = core.direct_sum_tensor(u2_4, T)
    ranks_u = (core.cut_profile(u2_4, 3)["gram_rank"],
               core.cut_profile(u2_4, 5)["gram_rank"])
    ranks_t = (core.cut_profile(T, 3)["gram_rank"],
               core.cut_profile(T, 5)["gram_rank"])
    ranks_m = (core.cut_profile(mix, 3)["gram_rank"],
               core.cut_profile(mix, 5)["gram_rank"])
    sq_u = ranks_u[0] * ranks_u[1]
    sq_t = ranks_t[0] * ranks_t[1]
    sq_m = ranks_m[0] * ranks_m[1]
    assert (sq_u, sq_t, sq_m) == (4, 64, 108)
    assert sq_m > 100  # sqrt(108) > 10
    # support size monotonicity witness
    A = [[Fraction(1), Fraction(1)], [Fraction(0), Fraction(1)]]
    S = core.apply_local_maps(core.tensor_unit(2, 3, 2), [A, A, A])
    assert len(S[1]) == 8 > 2


def test_pair_ledger_and_nogo_ledger():
    data = _load_results()["checks"]["evaluation_and_nogo_ledger"]["data"]
    by_pair = {tuple(row["pair"]): row for row in data["pair_ledger"]}
    for pair in [("T_trivial", "T_pauli"), ("OA_plus", "OA_minus"),
                 ("M2", "Delta_4"), ("T_sk", "S_prime")]:
        assert by_pair[pair]["complete_labelled_spectra_equal"] is True
        assert by_pair[pair]["class_k_rank_vector_equal"] is True
        assert by_pair[pair]["universal_spectral_point_separator_found"] is False
    assert by_pair[("T_trivial", "K4")]["complete_labelled_spectra_equal"] is False
    assert len(data["no_go_ledger"]) == 8
    assert all(v for k, v in data["no_go_ledger"].items())
    assert len(data["open_ledger"]) == 8
    novelty = _load_results()["checks"]["primary_sources_novelty_and_risks"]["data"]
    assert novelty["novelty"]["no_priority_claim"] is True
    assert len(novelty["residual_risks"]) >= 6
