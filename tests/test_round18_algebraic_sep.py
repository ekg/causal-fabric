"""Tests for Round-18 lane `round18_algebraic_sep`."""

from __future__ import annotations

import ast
import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round18_algebraic_sep import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_algebraic_sep"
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


def _ast_float_or_forbidden(path: Path):
    tree = ast.parse(path.read_text())
    floats = []
    bad_imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, (float, complex)):
            floats.append(node.value)
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name.split(".")[0] in {"numpy", "scipy", "random", "time", "datetime", "math"}:
                    bad_imports.append(a.name)
        if isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            if mod.split(".")[0] in {"numpy", "scipy", "random", "time", "datetime", "math"}:
                bad_imports.append(mod)
    return floats, bad_imports


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round18_algebraic_sep"
    assert RESULTS["owner"] == "round18-algebraic-separation"
    assert RESULTS["round"] == 18
    assert RESULTS["prefix"] == "R18ALSEP-"
    assert RESULTS["command"] == "python3 -m experiments.round18_algebraic_sep.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round18_algebraic_sep.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round18_algebraic_sep.py"
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"]
    assert MANIFEST["claim_count"] == 16
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]
    assert len(rebuilt) == MANIFEST["results_bytes"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 16
    seen = set()
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0] not in seen
        seen.add(r[0])
        assert r[0].startswith("R18ALSEP-")
        assert r[7] == "round18-algebraic-separation"
        assert r[8] == "18"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "conjectural", "refuted"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    assert "Fraction(" not in json.dumps(RESULTS)
    for rel in ["experiments/round18_algebraic_sep/core.py",
                "experiments/round18_algebraic_sep/sections.py",
                "experiments/round18_algebraic_sep/run_all.py",
                "tests/test_round18_algebraic_sep.py"]:
        floats, bad_imports = _ast_float_or_forbidden(ROOT / rel)
        assert not floats, rel
        assert not bad_imports, (rel, bad_imports)
    for rel in ["experiments/round18_algebraic_sep/core.py",
                "experiments/round18_algebraic_sep/sections.py",
                "experiments/round18_algebraic_sep/run_all.py"]:
        text = (ROOT / rel).read_text()
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
    for rel in ["experiments/round18_algebraic_sep/core.py",
                "experiments/round18_algebraic_sep/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "experiments.round17_" not in text
        assert "from experiments" not in text
    notes = (LANE / "notes.md").read_text()
    assert "my0rqjnshezg4e" in notes
    assert "https://arxiv.org/abs/1605.08416" in notes
    assert "https://arxiv.org/abs/1709.07851" in notes
    assert "Alder" in notes and "Theorem 1" in notes


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 11
    assert all(x["ok"] for x in checks), [x["name"] for x in checks if not x["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True


def test_universal_flat_profiles_independent_recompute():
    for r in (2, 3):
        d = 1 << r
        for k in (0, 1):
            T = core.tensor_T_f2(r, k)
            rep = core.full_labelled_cut_report(T, [d] * 4, "Q")
            flags = core.balanced_concise_connected_report(rep, [d] * 4)
            assert flags["balanced"] and flags["concise"] and flags["connected"]
            assert core.profile_rank_signature(rep) == [d, d, d * d, d, d * d, d, d]
            assert rep["complement_pair_consistent"]
            expected_can = [d, d, d * d, d, d * d, d, d]
            key = "T_F2_%d_%s" % (r, "trivial" if k == 0 else ("pauli" if r == 2 else "k1"))
            assert RESULTS["group_tensor_profiles"]["T_4party"][key]["canonical_ranks"] == expected_can
    # Z_3^2 over Q(zeta_3)
    for nondeg in (False, True):
        T = core.tensor_T_z3(nondeg)
        rep = core.full_labelled_cut_report(T, [9] * 4, "QZ3")
        flags = core.balanced_concise_connected_report(rep, [9] * 4)
        assert flags["balanced"] and flags["concise"] and flags["connected"]
        assert core.profile_rank_signature(rep) == [9, 9, 81, 9, 81, 9, 9]
        assert all(c["flat"] for c in rep["cuts"].values())
    # nonabelian D4/Q8
    for mul in (core.mul_d4, core.mul_q8):
        inv = [core.group_inverse(mul, 8, i) for i in range(8)]
        T = core.tensor_T_nonabelian(mul, inv, 8)
        rep = core.full_labelled_cut_report(T, [8] * 4, "Q")
        assert core.profile_rank_signature(rep) == [8, 8, 64, 8, 64, 8, 8]
        assert core.balanced_concise_connected_report(rep, [8] * 4)["balanced"]
    # 3-party A tensors
    for k in (0, 1):
        A = core.tensor_A_f2(2, k)
        rep = core.full_labelled_cut_report(A, [4] * 3, "Q")
        assert core.profile_rank_signature(rep) == [4, 4, 4]
    for nondeg in (False, True):
        A = core.tensor_A_z3(nondeg)
        rep = core.full_labelled_cut_report(A, [9] * 3, "QZ3")
        assert core.profile_rank_signature(rep) == [9, 9, 9]


def test_rank_asymptotic_rank_and_power_checks():
    for spec in sections.T_SPECS():
        d = spec["order"]
        T = spec["build"]()
        assert len(T) == d * d
        # crossing cut flattening is a weighted permutation: unique right per left
        byleft = {}
        for key in T:
            lk = (key[0], key[2])
            rk = (key[1], key[3])
            byleft.setdefault(lk, set()).add(rk)
        assert len(byleft) == d * d and all(len(v) == 1 for v in byleft.values())
        rec = RESULTS["exact_rank_ledger"]["T_4party"][spec["key"]]
        assert rec["tensor_rank_exact"] == d * d
        assert rec["border_rank_exact"] == d * d
        assert rec["asymptotic_rank_exact"] == d * d
    for name, T, d in (("C4", core.tensor_T_cyclic4(), 4),
                       ("triv", core.tensor_T_f2(2, 0), 4),
                       ("pauli", core.tensor_T_f2(2, 1), 4)):
        chk = core.tensor_power_support_check_T(T, d)
        assert chk["support_count"] == d ** 4 and chk["distinct_keys"]
        assert chk["crossing_unique_right_per_left"]


def test_cocycle_classification_and_q_i_lu():
    cocs2 = core.enumerate_f2_cocycles(2)
    assert len(cocs2) == 16
    dist2 = {}
    for Q in cocs2:
        rk = core.beta_rank_from_matrix(core.f2_beta_matrix_from_q(Q, 2))
        dist2[str(rk)] = dist2.get(str(rk), 0) + 1
    assert dist2 == {"0": 8, "2": 8}
    lu = core.lu_q_i_cocycle_classes_r2(cocs2)
    assert lu["total"] == 16 and lu["solved"] == 16
    assert lu["by_beta_rank"] == {"0": 8, "2": 8}
    cocs3 = core.enumerate_f2_cocycles(3)
    assert len(cocs3) == 1024
    dist3 = {}
    for Q in cocs3:
        rk = core.beta_rank_from_matrix(core.f2_beta_matrix_from_q(Q, 3))
        dist3[str(rk)] = dist3.get(str(rk), 0) + 1
    assert dist3 == {"0": 128, "2": 896}
    info4 = core.beta_map_linear_rank(4)
    assert info4["cocycle_count"] == 2 ** 21 and info4["surjective"]
    assert info4["kernel_size"] == 32768
    alt4 = core.alternating_rank_counts(4)
    assert alt4 == {"0": 1, "2": 35, "4": 28}
    assert RESULTS["cocycle_classification"]["F_2^4"]["cocycle_counts_by_beta_rank"] == {
        "0": 32768, "2": 1146880, "4": 917504}


def test_algebra_decompositions_and_rank_windows():
    # F_2^2 Pauli representation
    rep = core.verify_f2_pauli_rep(2, 1)
    assert rep["violations"] == 0
    # center dimensions
    assert core.algebra_center_dimension(core.algebra_alpha_table_f2(2, 1),
                                         lambda a, b: a ^ b, 4, "Q")["center_dim"] == 1
    assert core.algebra_center_dimension(core.algebra_alpha_table_f2(2, 0),
                                         lambda a, b: a ^ b, 4, "Q")["center_dim"] == 4
    assert core.algebra_center_dimension(core.algebra_alpha_table_f2(3, 1),
                                         lambda a, b: a ^ b, 8, "Q")["center_dim"] == 2
    assert core.algebra_center_dimension(core.algebra_alpha_table_f2(4, 2),
                                         lambda a, b: a ^ b, 16, "Q")["center_dim"] == 1
    assert core.algebra_center_dimension(core.algebra_alpha_table_z3(True),
                                         core.z3_add_encoded, 9, "QZ3")["center_dim"] == 1
    for r, k, kind in ((3, 1, "M_2^{oplus 2}"), (4, 1, "M_2^{oplus 4}"), (4, 2, "M_4(C)")):
        rep = core.verify_f2_pauli_rep(r, k)
        assert rep["violations"] == 0
        if k == 2:
            assert rep["basis_matrix_rank"] == 16
        assert rep["kind"] == kind
    z3rep = core.verify_z3_nondeg_rep()
    assert z3rep["violations"] == 0 and z3rep["basis_matrix_rank"] == 9
    assert core.verify_cyclic4_characters()["violations"] == 0
    assert core.verify_abelian_trivial_characters(
        9, core.z3_add_encoded, "QZ3", core.z3_character_table())["violations"] == 0
    # Alder-Strassen windows
    w = RESULTS["algebra_decompositions"]
    assert w["alg_F2_2_k1"]["alder_strassen_rank_window"]["alder_strassen_lower"] == 7
    assert w["alg_F2_2_k1"]["alder_strassen_rank_window"]["exact"] is True
    assert w["alg_F2_3_k1"]["alder_strassen_rank_window"]["alder_strassen_lower"] == 14
    assert w["alg_F2_4_k1"]["alder_strassen_rank_window"]["alder_strassen_lower"] == 28
    assert w["alg_F2_4_k2"]["alder_strassen_rank_window"]["alder_strassen_lower"] == 31
    assert w["alg_F2_4_k2"]["alder_strassen_rank_window"]["upper"] == 49
    assert w["alg_Z3_2_nondeg"]["alder_strassen_rank_window"]["alder_strassen_lower"] == 17
    assert w["alg_Z3_2_nondeg"]["alder_strassen_rank_window"]["upper"] == 27
    assert w["alg_D4_trivial"]["alder_strassen_rank_window"]["alder_strassen_lower"] == 11
    assert w["alg_D4_trivial"]["alder_strassen_rank_window"]["exact"] is True


def test_partial_transpose_formula_and_charpolys():
    T0 = core.tensor_T_f2(2, 0)
    T1 = core.tensor_T_f2(2, 1)
    assert core.pt_rank_direct_rational(T0, 4) == 4
    assert core.pt_rank_direct_rational(T1, 4) == 16
    assert core.pt_rank_block_abelian(T0, 4, lambda a, b: a ^ b, "Q")["pt_rank"] == 4
    assert core.pt_rank_block_abelian(T1, 4, lambda a, b: a ^ b, "Q")["pt_rank"] == 16
    cp0 = [core.frac_str(x) for x in core.charpoly_faddeev_leverrier(core.pt_matrix_direct_rational(T0, 4))]
    cp1 = [core.frac_str(x) for x in core.charpoly_faddeev_leverrier(core.pt_matrix_direct_rational(T1, 4))]
    assert cp0 != cp1
    assert cp0[:5] == ["1", "-16", "96", "-256", "256"]
    assert RESULTS["pt_invariants"]["per_tensor"]["T_F2_2_trivial"]["pt_charpoly_descending_coeffs"] == cp0
    assert RESULTS["pt_invariants"]["per_tensor"]["T_F2_2_pauli"]["pt_charpoly_descending_coeffs"] == cp1
    # block formula for all abelian records in results
    for spec in sections.T_SPECS():
        if spec["abelian"]:
            d = spec["order"]
            rec = RESULTS["pt_invariants"]["per_tensor"][spec["key"]]
            assert rec["matches_abelian_formula"] is True
            assert rec["pt_rank"] == (d * d) // rec["abelian_theory_radical_size_R"]
    # nonabelian direct PT rank 20
    for mul in (core.mul_d4, core.mul_q8):
        inv = [core.group_inverse(mul, 8, i) for i in range(8)]
        T = core.tensor_T_nonabelian(mul, inv, 8)
        assert core.pt_rank_direct_rational(T, 8) == 20
    sep = RESULTS["pt_invariants"]["separated_pairs_by_pt_rank"]
    assert len(sep) == 11
    assert all(not p["same_pt_rank"] for p in sep)


def test_fourier_and_gauge_dependence():
    f2t = RESULTS["fourier_invariants"]["canonical_representatives"]["T_F2_2_trivial"]
    f2p = RESULTS["fourier_invariants"]["canonical_representatives"]["T_F2_2_pauli"]
    assert f2t["support"] == 16 and f2p["support"] == 64
    z3t = RESULTS["fourier_invariants"]["canonical_representatives"]["T_Z3_2_trivial"]
    z3n = RESULTS["fourier_invariants"]["canonical_representatives"]["T_Z3_2_nondeg"]
    assert z3t["support"] == 81 and z3n["support"] == 729
    gd = RESULTS["fourier_invariants"]["gauge_dependence_all_16_F2_2_cocycles"]
    assert gd == {"16": 1, "64": 9, "256": 6}
    # same beta=0 LU class exhibits multiple supports
    byb = RESULTS["fourier_invariants"]["gauge_dependence_by_beta_rank"]["beta_rank_0"]
    assert len(byb) >= 2 and "16" in byb


def test_monomial_constants_class_k_and_spectral_ledger():
    cst = core.monomial_constants_report()
    assert cst["3"]["exact_rational"] == "27/4"
    for r in ("1", "2", "3", "4"):
        br = cst[r]["cube_bracket"]
        a = br["a"]
        b = br["b"]
        num = cst[r]["c_cubed_num"]
        den = cst[r]["c_cubed_den"]
        scale = 10 ** 6
        assert den * (a ** 3) <= num * (scale ** 3)
        assert den * (b ** 3) > num * (scale ** 3)
        assert cst[r]["c_less_than_upper"] is True
    assert core.class_k_log2_rank_sums(2)["uniform_all_7"] == "18/7"
    assert core.class_k_log2_rank_sums(2)["uniform_three_2_2"] == "10/3"
    assert core.class_k_log2_rank_sums(3)["uniform_all_7"] == "27/7"
    assert RESULTS["monomial_subrank"]["finite_n1_box_max"]["F_2^2_trivial"]["max_size"] == 2
    spec = RESULTS["spectral_and_asymptotic"]
    assert len(spec["three_party_algebra_pair_ledger"]) >= 5
    assert len(spec["four_party_pairs_ledger"]) >= 2
    assert spec["noncommutativity_cost_ledger"]["four_party_exact_asymptotic_rank_cost"] == 0
    assert "none constructed" in spec["class_k_blindness"]["spectral_point_separator"]
    assert "omega>=2 open" in spec["omega_connection"]
    assert len(spec["open_ledger"]) >= 5
    assert len(spec["residual_risks"]) >= 4
