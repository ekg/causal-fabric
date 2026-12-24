"""Tests for Round-18 lane ``round18_spectral_monotones2`` (prefix R18SM2-)."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round18_spectral_monotones2 import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round18_spectral_monotones2"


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
    assert results["lane"] == "round18_spectral_monotones2"
    assert results["prefix"] == "R18SM2-"
    assert results["summary"]["check_count"] == 10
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
        "experiments/round18_spectral_monotones2/__init__.py",
        "experiments/round18_spectral_monotones2/core.py",
        "experiments/round18_spectral_monotones2/sections.py",
        "experiments/round18_spectral_monotones2/run_all.py",
        "experiments/round18_spectral_monotones2/notes.md",
        "experiments/round18_spectral_monotones2/claims.tsv",
        "tests/test_round18_spectral_monotones2.py",
    ]:
        assert rel in src
        assert src[rel] == hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
    assert manifest["check_count"] == 10
    assert manifest["claim_count"] == 11


def test_claims_tsv_shape():
    text = (LANE_DIR / "claims.tsv").read_text(encoding="utf-8").splitlines()
    assert text[0].split("\t") == [
        "id", "claim", "status", "evidence", "source",
        "assumptions", "strongest_objection", "owner", "round",
    ]
    rows = [ln for ln in text[1:] if ln.strip()]
    assert len(rows) == 11
    allowed = {"proved", "independently reproduced", "conditional", "refuted", "open"}
    ids = []
    for ln in rows:
        cols = ln.split("\t")
        assert len(cols) == 9, (len(cols), ln[:80])
        assert cols[0].startswith("R18SM2-")
        assert cols[2] in allowed
        assert cols[7] == "round18-spectral-monotones2"
        assert cols[8] == "18"
        ids.append(cols[0])
    assert ids[0] == "R18SM2-01"
    assert ids[-1] == "R18SM2-11"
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
    assert "my0yiof0y2hktw" in s["startup_web_search"]["search_response_ids"]
    fetched = s["startup_web_search"]["fetch_response_ids"]
    for rid in ["my0yioeljvyp7x", "my0yioarsn5qv6", "my0yips4bsmsme", "my0yit3wm9sjuw"]:
        assert rid in fetched
    ids = {x["id"] for x in s["sources"]}
    assert {"CVZ18", "DM18", "IQS17"}.issubset(ids)
    assert len(s["declared_ascii_snippet_sha256"]) >= 5


def test_rank_vector_classification_independent():
    r = _load_results()
    data = r["checks"]["rank_vector_classification_no_go"]
    assert data["rank_vector_witnesses"]["rank_vectors"] == {
        "u": [2, 2, 1], "v": [2, 1, 2], "w": [1, 2, 2]
    }
    assert data["coefficient_solution_set_binary"] == [[0, 0, 1], [0, 1, 0], [1, 0, 0]]
    assert data["monotonicity_used"] is False
    # independent recomputation
    a2 = core.tensor_rankvec_221()
    b2 = core.tensor_rankvec_212()
    c2 = core.tensor_rankvec_122()
    assert core.rank_vector(a2) == [2, 2, 1]
    assert core.rank_vector(b2) == [2, 1, 2]
    assert core.rank_vector(c2) == [1, 2, 2]
    assert core.rank_vector(core.direct_sum(a2, b2)) == [4, 3, 3]
    assert core.rank_vector(core.kron(a2, b2)) == [4, 2, 2]
    M = [[Fraction(x) for x in row] for row in
         [core.rank_vector(a2), core.rank_vector(b2), core.rank_vector(c2)]]
    assert core.det_matrix(M) == -5


def test_rank_candidate_axiom_audit_independent():
    r = _load_results()
    table = r["checks"]["rank_candidate_axiom_audit"]["candidate_table"]
    by = {row["candidate"].split(" =")[0]: row for row in table}
    # exact witness values recomputed
    a2 = core.tensor_rankvec_221()
    b2 = core.tensor_rankvec_212()
    c2 = core.tensor_rankvec_122()
    x = core.tensor_x321()
    y = core.tensor_y232()
    assert core.rank_vector(x) == [3, 2, 2]
    assert core.rank_vector(y) == [2, 3, 2]
    assert core.rank_vector(core.kron(x, y)) == [6, 6, 4]
    assert core.rank_vector(core.direct_sum(x, y)) == [5, 5, 4]
    assert core.rank_vector(core.kron(a2, c2)) == [2, 4, 2]
    assert core.rank_vector(core.direct_sum(a2, c2)) == [3, 4, 3]
    assert all(row["monotone"] is True for row in table)
    # only single-cut gauge passes all four
    full = [row for row in table if row["normalized"] and row["monotone"]
            and row["multiplicative"] and row["additive"]]
    assert len(full) == 1 and "single-cut" in full[0]["candidate"]
    # G additive violation exact cubes
    G = [row for row in table if row["candidate"].startswith("G =")][0]
    assert G["additive_evidence"]["strict_violation"] is True


def test_slicing_scan_independent():
    r = _load_results()
    scan = r["checks"]["slicing_maxrank_ncrank_scan"]
    assert scan["canonical_partitions"]["k3_count"] == 6
    assert scan["canonical_partitions"]["k4_count"] == 25
    assert scan["all_maxrank_and_ncrank_certified"] is True
    assert scan["dimW_equals_cut_rank_all_schemes"] is True
    pairs = {tuple(row["pair"]): row for row in scan["pair_table"]}
    for key in [("T_trivial", "T_pauli"), ("OA_plus", "OA_minus"),
                ("Y3", "U3"), ("Delta4", "M2")]:
        assert pairs[key]["profiles_equal_rank_flat"] is True
        assert pairs[key]["maxrank_vectors_equal"] is True
        assert pairs[key]["ncrank_vectors_equal"] is True
        assert pairs[key]["separated_by_slicing_maxrank"] is False
    assert pairs[("T_sk", "S_prime")]["separated_by_slicing_maxrank"] is True
    assert pairs[("T_sk", "S_prime")]["maxrank_vectors_equal"] is False
    assert pairs[("T_sk", "S_prime")]["ncrank_vectors_equal"] is True
    # independent primary scheme checks
    Tsk = core.tensor_skew()
    Sp = core.tensor_s_prime()
    W_sk, dr, dc, dw = core.slice_space(Tsk, (1,), (2,), (0,))
    mr_sk = core.maxrank_analysis(W_sk, dr, dc)
    nr_sk = core.ncrank_analysis(W_sk, dr, dc, mr_sk)
    assert dw == 3 and mr_sk["maxrank"] == 2 and nr_sk["ncrank"] == 3
    W_sp, dr2, dc2, dw2 = core.slice_space(Sp, (1,), (2,), (0,))
    mr_sp = core.maxrank_analysis(W_sp, dr2, dc2)
    assert dw2 == 3 and mr_sp["maxrank"] == 3
    # balanced matched pair profiles exact
    assert core.rank_vector(core.tensor_T_trivial()) == core.rank_vector(core.tensor_T_pauli())
    assert core.rank_vector(core.tensor_OA(False)) == core.rank_vector(core.tensor_OA(True))
    assert core.is_balanced(core.tensor_T_trivial())
    assert core.is_balanced(core.tensor_T_pauli())


def test_multiplicativity_independent():
    r = _load_results()
    d = r["checks"]["multiplicativity_and_dim_invariant_audit"]
    assert d["multiplicativity_failure"]["maxrank"] == {
        "row": 1, "col": 1, "product": 2, "holds": False}
    assert d["multiplicativity_failure"]["ncrank"] == {
        "row": 1, "col": 1, "product": 2, "holds": False}
    assert d["dimW_is_cut_rank_gauge"] is True
    # independent reconstruction
    T_row = core.tensor_Tx()
    T_col = core.make_tensor((2, 2, 2), {(0, 0, 0): 1, (1, 0, 1): 1})
    W_row, _, _, dw1 = core.slice_space(T_row, (0,), (1,), (2,))
    W_col, _, _, dw2 = core.slice_space(T_col, (0,), (1,), (2,))
    assert dw1 == dw2 == 2
    assert core.maxrank_analysis(W_row, 2, 2)["maxrank"] == 1
    assert core.maxrank_analysis(W_col, 2, 2)["maxrank"] == 1
    W_prod = sections._kron_space(W_row, W_col)
    mr = core.maxrank_analysis(W_prod, 4, 4)
    nr = core.ncrank_analysis(W_prod, 4, 4, mr)
    assert mr["maxrank"] == 2 and nr["ncrank"] == 2
    assert core.rank_of_combination(W_prod, [1, 1, 1, -1], 4, 4) == 2


def test_minrank_sheaf_and_rank_locus_independent():
    r = _load_results()
    d = r["checks"]["minrank_sheaf_and_rank_locus_audit"]
    assert d["minrank_axioms"]["normalized"] is False
    assert d["minrank_axioms"]["monotone"] is False
    assert d["rank_locus_nonmonotonicity"]["rank1_locus_increases_under_restriction"] is True
    assert d["sheaf_kernel_incidence_iota"]["nonmonotone_witness"]["increases_0_to_2"] is True
    assert d["sheaf_kernel_incidence_iota"]["gl_invariance_check"]["unchanged"] is True
    # independent Td -> Tx restriction and minrank witness
    Td = core.tensor_Td()
    Tx = core.tensor_Tx()
    A0 = [[Fraction(1), Fraction(1)], [Fraction(0), Fraction(0)]]
    I2 = core.eye(2)
    Tx2 = core.apply_local(Td, [A0, I2, I2])
    assert Tx2[1] == Tx[1] and Tx2[0] == Tx[0]
    W_td, dr, dc, dw = core.slice_space(Td, (1,), (2,), (0,))
    W_tx, dr2, dc2, dw2 = core.slice_space(Tx, (1,), (2,), (0,))
    assert dw == 2 and core.minrank_report(Td, (1,), (2,), (0,))["grid_minrank"] == 1
    assert dw2 == 1 and core.minrank_report(Tx, (1,), (2,), (0,))["grid_minrank"] == 2
    # U3 no rank-one structural check and rank >= 4 baseline
    Wu, dru, dcu, dwu = core.slice_space(core.tensor_U3(), (1,), (2,), (0,))
    assert dwu == 3 and core.u3_structure_check(Wu, 3, 3)
    assert d["tensor_rank_baseline"]["Y3_rank"] == 3
    assert d["tensor_rank_baseline"]["U3_rank_lower_bound"] == 4


def test_slice_algebra_and_filter_independent():
    r = _load_results()
    d = r["checks"]["slice_algebra_and_filter_audit"]
    base = d["invertible_filter_witnesses"]["unit2_filter"]
    assert base["base_values"]["dimA_unital"] == 2
    assert base["filtered_values"]["dimA_unital"] == 4
    assert base["invertible"] is True
    triv = d["invertible_filter_witnesses"]["T_trivial_shear"]
    assert triv["base_values"]["dimA_unital"] == 4
    assert triv["filtered_values"]["dimA_unital"] == 16
    assert triv["invertible"] is True
    # independent recomputation of the <2>_3 filter
    I2 = core.eye(2)
    B = [[Fraction(1), Fraction(1)], [Fraction(1), Fraction(2)]]
    base2 = core.tensor_unit(2, 3, 2)
    f2 = core.apply_local(base2, [I2, B, I2])
    rep_b = core.slice_algebra_report(base2, (1,), (2,), (0,))
    rep_f = core.slice_algebra_report(f2, (1,), (2,), (0,))
    assert rep_b["dimA_unital"] == 2 and rep_f["dimA_unital"] == 4
    assert rep_b["centre_dim"] == 2 and rep_f["centre_dim"] == 1
    assert rep_b["commutator_span_dim"] == 0 and rep_f["commutator_span_dim"] == 1


def test_support_only_no_go_independent():
    r = _load_results()
    d = r["checks"]["support_only_no_go_and_support_audit"]
    ax = d["support_size_axioms"]
    assert ax["normalized"] is True and ax["additive"] is True and ax["multiplicative"] is True
    assert ax["monotone"] is False and ax["gl_invariant"] is False
    # independent support-only contradiction witnesses
    w = core.support_no_go_witnesses()
    T_image = w["T_image"]
    R = w["R_full_support"]
    R_unit = w["R_from_unit"]
    assert core.support_is_full_box(T_image)
    assert core.support_is_full_box(R)
    assert core.support_is_full_box(R_unit)
    assert set(T_image[1].keys()) == set(R[1].keys()) == set(R_unit[1].keys())
    assert core.support_size(T_image) == 8 and core.support_size(R) == 8
    assert core.rank_vector(R_unit) == [1, 1, 1]
    assert core.rank_vector(T_image) == [2, 2, 2]
    assert core.det_matrix(w["H"]) != 0 and core.det_matrix(w["D"]) != 0
    # support monotonicity / GL witnesses independent
    Tm, Sm, Am = core.support_monotonicity_witness()
    assert core.support_size(Tm) == 1 and core.support_size(Sm) == 2
    Tg, Sg, Hg = core.support_gl_witness()
    assert core.support_size(Tg) == 1 and core.support_size(Sg) == 8


def test_no_go_ledger_and_open_problems():
    r = _load_results()
    d = r["checks"]["no_go_ledger_and_open_problems"]
    assert len(d["no_go_ledger"]) >= 8
    assert len(d["open_ledger"]) >= 6
    ids = {x["id"] for x in d["no_go_ledger"]}
    assert {"SM2-N1", "SM2-N8", "SM2-N10"}.issubset(ids)
    assert d["caps"]["canonical_partitions_k4"] == 25
