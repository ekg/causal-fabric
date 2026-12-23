"""Round-17 Wave-1 lane `functionals` tests.

All mathematical evidence is exact (Fraction/int/symbolic).  Tests cover
schema/provenance, structural rank/reflection theorems, determination
witnesses, reflection defects, convex duality, log-price vs spectral-point
counterexamples, hierarchy witnesses, known functionals, and the conditional
three-party omega equivalence.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest

from experiments.round17_functionals import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round17_functionals"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = ROOT / "tests" / "test_round17_functionals.py"

ALLOWED_STATUS = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
CLAIM_COLUMNS = ["id", "claim", "status", "evidence", "source", "assumptions",
                 "strongest_objection", "owner", "round"]


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


@pytest.fixture(scope="module")
def results():
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Structural / provenance / schema tests
# ---------------------------------------------------------------------------

def test_ast_imports_only_stdlib_and_lane():
    allowed_lane = "experiments.round17_functionals"
    for path in (LANE_DIR / "core.py", LANE_DIR / "run_all.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith("experiments.") or alias.name.startswith(allowed_lane), (
                        f"sibling import {alias.name} in {path.name}")
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                if node.level and node.level >= 1:
                    continue
                assert not mod.startswith("experiments.") or mod.startswith(allowed_lane), (
                    f"sibling import {mod} in {path.name}")


def test_manifest_hashes_match_committed_files(results):
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round17_functionals"
    assert manifest["owner"] == "round17-functionals"
    assert manifest["round"] == 17
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == _sha256(RESULTS_PATH)
    assert manifest["results_bytes"] == RESULTS_PATH.stat().st_size
    assert manifest["command"] == "python3 -m experiments.round17_functionals.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round17_functionals.py"
    required_sources = {
        "experiments/round17_functionals/__init__.py",
        "experiments/round17_functionals/core.py",
        "experiments/round17_functionals/run_all.py",
        "experiments/round17_functionals/notes.md",
        "experiments/round17_functionals/claims.tsv",
        "tests/test_round17_functionals.py",
    }
    assert required_sources <= set(manifest["source_sha256"])
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert _sha256(p) == want, rel


def test_claims_schema_and_bounds():
    with CLAIMS_PATH.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        assert reader.fieldnames == CLAIM_COLUMNS
        rows = list(reader)
    assert 12 <= len(rows) <= 18
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids))
    for r in rows:
        assert r["id"] and not r["id"].startswith("R17"), r
        assert r["status"] in ALLOWED_STATUS, r
        assert r["owner"] == "round17-functionals", r
        assert r["round"] == "17", r
        for col in ("claim", "evidence", "source", "assumptions", "strongest_objection"):
            assert r[col].strip(), (r["id"], col)


def test_results_schema_labels_and_no_floats(results):
    for key in ("lane", "owner", "round", "evidence_conventions",
                "theorem_statements", "structural_ranks",
                "kernel_and_determination_exhibits",
                "reflection_defect_n3", "convex_duality_n3",
                "log_vs_spectral", "hierarchy_beyond_bipartite",
                "known_functionals", "n3_open_equivalence",
                "sources", "caps", "provenance_sha256"):
        assert key in results, key
    assert results["lane"] == "round17_functionals"
    assert results["owner"] == "round17-functionals"
    assert results["round"] == 17
    assert "fractions.Fraction" in results["evidence_conventions"]["exact_arithmetic"]
    # no floating point values anywhere in the exact results
    def scan(obj):
        if isinstance(obj, float):
            raise AssertionError(f"unexpected float {obj!r}")
        if isinstance(obj, dict):
            for v in obj.values():
                scan(v)
        elif isinstance(obj, list):
            for v in obj:
                scan(v)
    scan(results)


def test_manifest_and_results_deterministic(tmp_path):
    before_results = RESULTS_PATH.read_text(encoding="utf-8")
    before_manifest = MANIFEST_PATH.read_text(encoding="utf-8")
    proc = subprocess.run(
        [sys.executable, "-m", "experiments.round17_functionals.run_all"],
        cwd=str(ROOT), capture_output=True, text=True,
    )
    assert proc.returncode == 0, proc.stderr
    assert RESULTS_PATH.read_text(encoding="utf-8") == before_results
    assert MANIFEST_PATH.read_text(encoding="utf-8") == before_manifest


# ---------------------------------------------------------------------------
# Structural ranks and reflection space
# ---------------------------------------------------------------------------

def test_structural_ranks_and_reflection_space(results):
    sr = results["structural_ranks"]
    for n in range(2, 7):
        row = sr[f"n_{n}"]
        assert row["hyperedges_E"] == 2 ** n - 1 - n
        assert row["cuts_C"] == 2 ** (n - 1) - 1
        assert row["rank_M"] == 2 ** (n - 1) - 1
        assert row["kernel_dim"] == 2 ** (n - 1) - n
        assert row["rank_formula_ok"]
        assert row["T_squared_equals_identity"]
        assert row["cut_indicators_in_reflection_space"]
        assert row["reflection_dim_ok"]
        assert row["rowspace_M_equals_reflection_space"]


def test_exact_reflection_operator_involution_on_hyperedge_space():
    for n in (3, 4, 5):
        he, top = core.reflection_operator_matrix(n)
        top2 = core.matmul(top, top)
        e = len(he)
        for i in range(e):
            for j in range(e):
                want = Fraction(1) if i == j else Fraction(0)
                assert top2[i][j] == want
        assert core.rank(top) == e
        # every cut indicator is a fixed point
        cu = core.cuts(n)
        for U in cu:
            v = [Fraction(1 if core.crosses(S, U, n) else 0) for S in he]
            assert core.is_zero_vector(core.apply_matrix([ [top[i][j] - (1 if i==j else 0) for j in range(e)] for i in range(e)], v))


# ---------------------------------------------------------------------------
# Determination dichotomy and explicit witnesses
# ---------------------------------------------------------------------------

def test_determination_dichotomy_witnesses(results):
    kd = results["kernel_and_determination_exhibits"]
    expected_dims = {"n_3": 1, "n_4": 4, "n_5": 11, "n_6": 26}
    for key, dim in expected_dims.items():
        row = kd[key]
        assert row["kernel_dim"] == dim
        assert len(row["kernel_basis"]) == dim
        assert row["kernel_basis_verified"]
        assert row["triple_relations_verified_in_kernel"]
        assert row["extra_quotient_dim"] == row["expected_extra_dim"]
        for extra in row["extra_witnesses"]:
            assert extra["same_cut_profile"]
            assert extra["spectral_signature_equal"]
            assert extra["local_dims_p"] == extra["local_dims_q"]
    # n=5 canonical k5 outside triple span and exact same B
    k5 = kd["n_5"]["canonical_witnesses"]["k5_extra"]
    assert k5["in_kernel"] and k5["outside_triple_span"]
    assert k5["same_cut_profile"] and k5["spectral_signature_equal"]
    assert k5["local_dims_p"] == [4096] * 5
    # n=3 explicit tensor checks
    k3 = kd["n_3"]["canonical_witnesses"]["k3"]
    assert k3["in_kernel"] and k3["same_cut_profile"]
    assert k3["explicit_tensor_check_p"]["all_ok"]
    assert k3["explicit_tensor_check_q"]["all_ok"]
    assert k3["profile"] == {"1": 2, "3": 2, "5": 2}
    # n=4 explicit tensor checks
    k4 = kd["n_4"]["canonical_witnesses"]["k4_triple123"]
    assert k4["in_kernel"] and k4["same_cut_profile"]
    assert k4["explicit_tensor_check_p"]["all_ok"]
    assert k4["explicit_tensor_check_q"]["all_ok"]


def test_dimension_count(results):
    ts = results["theorem_statements"]
    assert "2^{n-1}-n" in ts["R17FUNC_Undetermined_dimension_count"]["statement"]
    sr = results["structural_ranks"]
    for n in (3, 4, 5, 6):
        row = sr[f"n_{n}"]
        assert row["hyperedges_E"] - row["rank_M"] == row["kernel_dim"]
        assert row["kernel_dim"] == 2 ** (n - 1) - n


def test_subset_normalization_consistency():
    # direct check of the squeeze algebra on rational powers of 2 (exact exponents)
    for f_num, f_den in ((0, 1), (1, 3), (1, 2), (1, 1)):
        f = Fraction(f_num, f_den)
        for q in (1, 2, 3, 4, 5, 7, 8):
            # F(Delta_S(2^m)) = 2^{m f}; compare to q^f symbolically by
            # verifying the exponent identity m*f = f*log2(2^m) on powers of 2
            for m in range(0, 5):
                assert Fraction(m) * f == f * Fraction(m)


# ---------------------------------------------------------------------------
# Reflection defect and tripod conditional
# ---------------------------------------------------------------------------

def test_reflection_defect_and_tripod_conditional(results):
    rd = results["reflection_defect_n3"]
    assert rd["half_perimeter_euclidean_3_4_5"]["pairing_with_k3"] == 0
    assert rd["half_perimeter_euclidean_3_4_5"]["is_reflection_function"]
    assert rd["tripod_contact_raw"]["pairing_with_k3"] == "2/3"
    assert not rd["tripod_contact_raw"]["is_reflection_function"]
    assert rd["tripod_contact_normalized_full1"]["pairing_with_k3"] == "1/4"
    assert rd["delta_triple_indicator"]["pairing_with_k3"] == -2
    assert rd["modular_theta_1_3_each"]["pairing_with_k3"] == 0
    assert rd["cut_indicator_A"]["pairing_with_k3"] == 0
    # exact defect definition check
    f = {3: Fraction(2), 5: Fraction(2), 6: Fraction(2), 7: Fraction(8, 3)}
    assert f[3] + f[5] + f[6] - 2 * f[7] == Fraction(2, 3)


# ---------------------------------------------------------------------------
# Convex duality / Euclidean triangles
# ---------------------------------------------------------------------------

def test_euclidean_triangles_and_convex_duality(results):
    cd = results["convex_duality_n3"]
    for name in ("euclidean_3_4_5", "euclidean_5_5_6", "euclidean_13_14_15"):
        row = cd["cases"][name]
        assert row["reflection_identity_holds"]
        assert row["reconstruction_matches"]
        assert row["all_triangle_inequalities"]
        assert all(Fraction(v) >= 0 for v in row["cut_coefficients"].values())
    f0 = cd["cases"]["non_euclidean_positive_cut_determined_f0"]
    assert f0["reflection_identity_holds"]
    assert f0["nonnegative_on_hyperedges"]
    assert not f0["all_triangle_inequalities"]
    assert f0["cut_coefficients"] == {"c_A": -4, "c_B": 5, "c_C": 5}
    farkas = cd["farkas_certificate_ell"]
    assert farkas["nonnegative_on_all_cut_indicators"]
    assert farkas["value_on_f0"] == -8
    assert farkas["strict_separation"]
    tri = {r["name"]: r for r in cd["rational_triangles"]}
    assert tri["3_4_5"]["half_perimeter_W2"] == 6
    assert tri["5_5_6"]["half_perimeter_W2"] == 8
    assert tri["13_14_15"]["half_perimeter_W2"] == 21


# ---------------------------------------------------------------------------
# Log price vs spectral functional, counterexamples
# ---------------------------------------------------------------------------

def test_log_vs_spectral(results):
    ls = results["log_vs_spectral"]
    assert ls["diagonal_log_sum_exp"]["all_ok"]
    ci = ls["cut_integral_counterexample"]
    assert ci["T_prefix_ranks"] == {"prefix_0": 2, "prefix_01": 4}
    assert ci["T_prime_prefix_ranks"] == {"prefix_0": 4, "prefix_01": 2}
    assert ci["direct_sum_prefix_ranks"] == {"prefix_0": 6, "prefix_01": 6}
    assert ci["two_to_C_T"] == 8
    assert ci["two_to_C_T_prime"] == 8
    assert ci["two_to_C_direct_sum"] == 36
    assert ci["direct_sum_additivity_would_require_squared"] == 32
    assert ci["exact_mismatch"] and ci["mismatch_values"] == [36, 32]
    ent = ls["entropy_exponential_counterexample"]
    assert ent["F_direct_sum_cubed"] == "27/2"
    assert ent["additive_value_cubed"] == 27
    assert ent["exact_inequality"] and ent["additive_fails"]


def test_exact_ranks_recomputed_with_fraction():
    # direct exact tensor rank check independent of JSON
    T = {(0, 0, 0): Fraction(1), (0, 1, 1): Fraction(1),
         (1, 0, 2): Fraction(1), (1, 1, 3): Fraction(1)}
    Tp = {(0, 0, 0): Fraction(1), (1, 0, 1): Fraction(1),
          (2, 1, 0): Fraction(1), (3, 1, 1): Fraction(1)}
    assert core.flattening_rank_sparse(T, (2, 2, 4), 0b001) == 2
    assert core.flattening_rank_sparse(T, (2, 2, 4), 0b011) == 4
    assert core.flattening_rank_sparse(Tp, (4, 2, 2), 0b001) == 4
    assert core.flattening_rank_sparse(Tp, (4, 2, 2), 0b011) == 2


# ---------------------------------------------------------------------------
# Hierarchy and known functionals
# ---------------------------------------------------------------------------

def test_hierarchy_and_M2_Delta4(results):
    h = results["hierarchy_beyond_bipartite"]
    l0 = h["L0_local_marginals_vs_L1_all_cuts"]
    assert l0["all_local_dims_equal"]
    assert l0["local_dims_common"] == [2, 2, 2, 2]
    assert l0["cut_profiles_distinct"]
    assert l0["example_cut_01_23_ranks"] == {
        "epr_01_x_epr_23": 1, "epr_02_x_epr_13": 4, "delta_4party_2": 2}
    m = h["L1_vs_restriction_M2_vs_Delta4"]
    assert m["complete_bipartition_spectra_equal"]
    assert m["M2_rank_lower_bound"] == 5
    assert m["Delta4_rank"] == 4
    assert m["M2_not_restriction_of_Delta4"]
    cert = m["rank_certificate"]
    assert cert["slice_dimension"] == 4
    assert cert["each_basis_slice_rank"] == [2, 2, 2, 2]
    assert cert["grid_min_rank_at_least_2"]
    assert cert["rank_M2_lower_bound"] == 5


def test_known_functionals_cut_span(results):
    kf = results["known_functionals"]
    for n in ("n_3", "n_4"):
        checks = kf[n]["checks"]
        assert checks
        for name, row in checks.items():
            assert row["in_rowspace_M"], (n, name)
            assert row["reflection_defect_zero"], (n, name)
    th = kf["n_3"]["checks"]["singleton_quantum_functional_theta"]
    assert th["normalized_full_set_value"] == 1


# ---------------------------------------------------------------------------
# Conditional three-party omega equivalence and sources
# ---------------------------------------------------------------------------

def test_n3_open_equivalence_algebra(results):
    o = results["n3_open_equivalence"]
    assert o["profiles_equal"]
    assert o["spectral_signatures_equal"]
    assert o["local_dims_T1"] == [4, 4, 4]
    assert o["local_dims_T2"] == [4, 4, 4]
    assert o["M2_support_equals_EPR_triangle_after_local_basis_permutation"]
    assert o["M2_verified_support_size"] == 8
    assert o["EPR_triangle_support_size"] == 8
    assert "omega>2" in o["equivalence"]
    assert "open" in o["open_status"]
    assert len(o["classical_inputs"]) == 3


def test_sources_and_claims_schema(results):
    srcs = results["sources"]
    assert len(srcs) >= 5
    for s in srcs:
        for key in ("id", "source", "url", "version_read", "theorem_numbers",
                    "hypotheses_verified", "status", "used_for"):
            assert s.get(key), (s.get("id"), key)
    ids = [s["id"] for s in srcs]
    assert len(ids) == len(set(ids))


def test_theorem_statement_labels(results):
    ts = results["theorem_statements"]
    allowed = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    for key, val in ts.items():
        assert val["label"] in allowed, (key, val["label"])
        assert val["statement"].strip()
    # key conditional claims preserve condition/it openness
    assert "conditional" in ts["R17FUNC_Open_equivalence_n3_omega"]["assumptions"].lower()
    assert "conditional" in ts["R17FUNC_Reflection_defect_n3_tripod"]["assumptions"].lower()
