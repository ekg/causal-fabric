"""Tests for Round-18 lane ``round18_operatorsystems`` (prefix R18OS-)."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round18_operatorsystems import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round18_operatorsystems"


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
    assert results["lane"] == "round18_operatorsystems"
    assert results["prefix"] == "R18OS-"
    assert results["summary"]["check_count"] == 11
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
        "experiments/round18_operatorsystems/__init__.py",
        "experiments/round18_operatorsystems/core.py",
        "experiments/round18_operatorsystems/sections.py",
        "experiments/round18_operatorsystems/run_all.py",
        "experiments/round18_operatorsystems/notes.md",
        "experiments/round18_operatorsystems/claims.tsv",
        "tests/test_round18_operatorsystems.py",
    ]:
        assert rel in src
        assert src[rel] == hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
    assert manifest["check_count"] == 11
    assert manifest["claim_count"] == 13


def test_claims_tsv_shape():
    text = (LANE_DIR / "claims.tsv").read_text(encoding="utf-8").splitlines()
    assert text[0].split("\t") == [
        "id", "claim", "status", "evidence", "source",
        "assumptions", "strongest_objection", "owner", "round",
    ]
    rows = [ln for ln in text[1:] if ln.strip()]
    assert len(rows) == 13
    allowed = {"proved", "independently reproduced", "conjectural", "refuted", "open"}
    ids = []
    for ln in rows:
        cols = ln.split("\t")
        assert len(cols) == 9, (len(cols), ln[:80])
        assert cols[0].startswith("R18OS-")
        assert cols[2] in allowed, (cols[0], cols[2])
        assert cols[7] == "round18-operator-systems"
        assert cols[8] == "18"
        ids.append(cols[0])
    assert ids[0] == "R18OS-01"
    assert len(set(ids)) == len(ids)


def test_deterministic_results_rebuild():
    rebuilt = run_all.build_results()
    blob_new = (json.dumps(rebuilt, sort_keys=True, indent=2) + "\n").encode("utf-8")
    blob_old = (LANE_DIR / "data" / "results.json").read_bytes()
    assert blob_new == blob_old


def test_no_forbidden_imports_in_lane_modules():
    import ast
    forbidden_roots = {"numpy", "scipy", "random", "time", "datetime", "math",
                       "sympy", "torch"}
    sibling_names = {
        "round18_operator_matroids", "round18_operator_dual4",
        "round18_operator_algebra3", "round18_algebraic_asymptotic",
        "round18_geometry_monotones", "round18_spectral_monotones2",
        "round18_monotone_frontier4", "round18_group_cocycle2",
    }
    for name in ["__init__.py", "core.py", "sections.py", "run_all.py"]:
        src = (LANE_DIR / name).read_text(encoding="utf-8")
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".")[0]
                    assert root not in forbidden_roots, (name, alias.name)
                    if root == "experiments":
                        assert "experiments.round18_operatorsystems" in alias.name, alias.name
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                root = mod.split(".")[0]
                assert root not in forbidden_roots, (name, mod)
                if root == "experiments":
                    assert mod.startswith("experiments.round18_operatorsystems"), mod
                for sub in sibling_names:
                    assert sub not in mod, (name, mod)


def test_sources_startup_recorded():
    results = _load_results()
    s = results["checks"]["sources_and_status"]
    assert s["startup_web_search"]["performed_before_any_lane_edit"] is True
    for rid in ["my11uksy4t5sr0", "my11udmjskxe1i", "my11uf718uqx48",
                "my11ufr58096ju", "my11v84hp5zsbh", "my11v81sxpk9tg"]:
        assert rid in s["startup_web_search"]["search_response_ids"]
    for rid in ["my11uy458pjzi5", "my11uvqvlo2n0z", "my11vb2dj2g0tr"]:
        assert rid in s["startup_web_search"]["fetch_response_ids"]
    ids = {x["id"] for x in s["sources"]}
    assert {"DM18", "CVZ18", "AL50", "ATKINSON_LLOYD81"}.issubset(ids)


def test_matched_profiles_independent():
    cat = sections.tensor_catalogue()
    p1 = sections._profile(cat["T_sk"], sections.PAIR_MASKS_3)
    p2 = sections._profile(cat["S_prime"], sections.PAIR_MASKS_3)
    assert [x["charpoly_coeffs"] for x in p1] == [x["charpoly_coeffs"] for x in p2]
    assert [x["rank"] for x in p1] == [3, 3, 3, 3, 3, 3, 1]
    assert all(x["flat"] for x in p1)
    q1 = sections._profile(cat["T_trivial"], sections.PAIR_MASKS_4)
    q2 = sections._profile(cat["T_pauli"], sections.PAIR_MASKS_4)
    assert [x["charpoly_coeffs"] for x in q1] == [x["charpoly_coeffs"] for x in q2]
    assert [x["rank"] for x in q1] == [4, 4, 16, 4, 16, 4, 4]
    assert all(x["flat"] for x in q1)
    r1 = sections._profile(cat["m0"], sections.PAIR_MASKS_4)
    r2 = sections._profile(cat["m1"], sections.PAIR_MASKS_4)
    assert [x["charpoly_coeffs"] for x in r1] == [x["charpoly_coeffs"] for x in r2]
    assert [x["rank"] for x in r1] == [4, 12, 12, 4, 12, 4, 4]
    # Y3/U3 have different raw norms (3 vs6) but normalized spectra match flat 1/3
    y3_norm = sum(v * v for v in cat["Y3"][1].values())
    u3_norm = sum(v * v for v in cat["U3"][1].values())
    assert y3_norm == 3 and u3_norm == 6 and y3_norm != u3_norm
    z1 = sections._profile(cat["Y3"], sections.PAIR_MASKS_3)
    z2 = sections._profile(cat["U3"], sections.PAIR_MASKS_3)
    assert [x["rank"] for x in z1] == [x["rank"] for x in z2] == [3]*6 + [1]
    assert all(x["flat"] for x in z1 + z2)


def test_stabilizer_separations_independent():
    cat = sections.tensor_catalogue()
    Wsk, _ = core.slice_space(cat["T_sk"], 1, 2, (0,))
    Wsp, _ = core.slice_space(cat["S_prime"], 1, 2, (0,))
    bsk, _ = core.basis_of_space(Wsk, 3, 3)
    bsp, _ = core.basis_of_space(Wsp, 3, 3)
    assert core.stab_dim(bsk, 3, 3) == 10
    assert core.stab_dim(bsp, 3, 3) == 4
    Wm0, _ = core.slice_space(cat["m0"], 0, 1, (2, 3))
    Wm1, _ = core.slice_space(cat["m1"], 0, 1, (2, 3))
    bm0, _ = core.basis_of_space(Wm0, 4, 4)
    bm1, _ = core.basis_of_space(Wm1, 4, 4)
    assert core.stab_dim(bm0, 4, 4) == 6
    assert core.stab_dim(bm1, 4, 4) == 5
    Wtr, _ = core.slice_space(cat["T_trivial"], 0, 1, (2, 3))
    Wpa, _ = core.slice_space(cat["T_pauli"], 0, 1, (2, 3))
    btr, _ = core.basis_of_space(Wtr, 4, 4)
    bpa, _ = core.basis_of_space(Wpa, 4, 4)
    assert core.stab_dim(btr, 4, 4) == 8
    assert core.stab_dim(bpa, 4, 4) == 11
    # dual stabiliser identity
    db = core.dual_basis(bm0, 4, 4)
    bd, _ = core.basis_of_space(db, 4, 4)
    assert core.stab_dim(bd, 4, 4) == 6


def test_slice_table_and_ncrank():
    results = _load_results()
    rows = {r["tensor"]: r for r in
            results["checks"]["slice_space_and_dual_invariants"]["rows"]}
    assert rows["T_sk"]["maxrank"] == 2 and rows["T_sk"]["ncrank"] == 3
    assert rows["m0"]["dim_W"] == 12 and rows["m0"]["dim_W_perp"] == 4
    assert rows["OA_plus"]["dim_W"] == 16 and rows["OA_plus"]["dim_W_perp"] == 0
    assert rows["Ty"]["maxrank_W_perp"] == 1
    assert all(r["dim_W_matches_flattening_rank"] for r in rows.values())
    Tsk = core.tensor_T_sk()
    Wsk, _ = core.slice_space(Tsk, 1, 2, (0,))
    bsk, _ = core.basis_of_space(Wsk, 3, 3)
    terms = [(0, 0, 0, 1), (1, 0, 1, 1), (1, 1, 0, 1), (2, 1, 1, 1)]
    assert core.blowup_rank_witness(bsk, 3, 3, 2, terms) == 6


def test_dual_axioms_and_stab_axioms():
    results = _load_results()
    d = results["checks"]["dual_axiom_audit"]
    assert [x["dim_W_perp"] for x in d["normalization_on_unit_tensors"]] == [15, 14, 13, 12]
    assert [x["maxrank_W_perp"] for x in d["normalization_on_unit_tensors"]] == [4, 4, 4, 4]
    assert d["monotonicity_witness"]["restriction_recomputed_exactly"] is True
    assert d["monotonicity_witness"]["OA_plus_dim_W_perp"] == 0
    assert d["monotonicity_witness"]["S_abs_dim_W_perp"] == 15
    assert d["multiplicativity_witness"]["W_product"]["dim_W_perp"] == 12
    assert d["additivity_witness"]["dim_W_perp_additive"] is False
    s = results["checks"]["spectral_candidate_audit"]["stab_dim_witnesses"]
    assert s["unit_values_r_1_4"] == [26, 20, 14, 8]
    assert s["Td"] == 4 and s["Tx"] == 5
    assert s["multiplicativity_holds"] is False
    assert s["additivity_holds"] is False
    assert s["W_product"] == 24 and s["W_row_plus_W_col_block"] == 18


def test_determinant_and_amitsur_levitzki_independent():
    cat = sections.tensor_catalogue()
    Wtr, _ = core.slice_space(cat["T_trivial"], 0, 1, (2, 3))
    btr, _ = core.basis_of_space(Wtr, 4, 4)
    Dtr = core.determinant_polynomial(btr)
    forms = [[(-1 if (bin(s & c).count("1") % 2) else 1) for c in range(4)]
             for s in range(4)]
    assert Dtr == core.det_factor_product_linear(btr, forms)
    Wpa, _ = core.slice_space(cat["T_pauli"], 0, 1, (2, 3))
    bpa, _ = core.basis_of_space(Wpa, 4, 4)
    Dpa = core.determinant_polynomial(bpa)
    # q = l3^2 - l2^2 - l1^2 + l0^2
    q = {}
    for c, coef in [(0, 1), (1, -1), (2, -1), (3, 1)]:
        e = [0] * 4
        e[c] = 2
        q[tuple(e)] = core.F(coef)
    assert Dpa == core.poly_scale(core.poly_mul(q, q), core.F(-1))
    # AL
    Wm2, _ = core.slice_space(cat["M2_slices"], 1, 2, (0,))
    bm2, _ = core.basis_of_space(Wm2, 2, 2)
    assert len(bm2) == 4
    from itertools import product
    for coeffs in product([-1, 0, 1], repeat=4):
        S = core.standard_poly([core.mat_scale(bm2[t], core.F(coeffs[t]))
                                for t in range(4)])
        assert all(x == 0 for row in S for x in row)
    S2 = core.standard_poly([core.mat_scale(bm2[0], core.F(-1)),
                             core.mat_scale(bm2[1], core.F(-1))])
    assert any(x != 0 for row in S2 for x in row)
    # alternating invariant non-invariance
    A = [[core.F(1), core.F(1), core.F(0), core.F(0)],
         [core.F(0), core.F(1), core.F(1), core.F(0)],
         [core.F(0), core.F(0), core.F(1), core.F(1)],
         [core.F(0), core.F(0), core.F(0), core.F(1)]]
    alt0 = core.alternating_invariant(btr, 4, 4)
    altA = core.alternating_invariant([core.mat_mul(A, M) for M in btr], 4, 4)
    assert alt0["zero"] is True and altA["zero"] is False and altA["rank"] == 2


def test_matroid_and_rank_locus():
    results = _load_results()
    m = results["checks"]["matroid_rank_locus_no_go"]["coordinate_matroid"]
    assert m["basis_independent"] is True
    assert m["left_right_invariance_refuted"] is True
    r = results["checks"]["matroid_rank_locus_no_go"]["rank_locus_no_go"]
    assert r["W_sk_all_skew_symmetric"] is True
    assert r["rank1_in_Ssk"] is True and r["rank1_in_declared_pattern_cap_Wsk"] is False
    assert r["GF3_W_sk_counts"] == {"0": 1, "2": 26}
    assert r["GF3_S_sk_counts"] == {"0": 1, "1": 8}


def test_order8_records_and_no_go_ledger():
    results = _load_results()
    g = results["checks"]["group_order8_records"]
    assert all(v["associativity_violations"] == 0
               and v["inverse_violations"] == 0
               and v["cocycle_identity_violations"] == 0
               for v in g["cocycle_group_report"].values())
    by = {r["record"]: r for r in g["records"]}
    assert by["T_Z2Z4_nontriv"]["stab_dim"] == 22
    assert by["T_D4_nontriv"]["stab_dim"] == 22
    assert by["T_D4_triv"]["stab_dim"] == 19
    assert by["T_Q8_triv"]["stab_dim"] == 19
    led = results["checks"]["no_go_and_open_ledger"]
    assert len(led["no_go_ledger"]) >= 6
    assert len(led["open_ledger"]) >= 4
    assert led["caps"]["blowup_d_max"] == 2
