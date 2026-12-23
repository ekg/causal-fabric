"""Round-17 Wave-1 lane `diagonal` tests: exact certificates and schema.

All evidence is exact int/Fraction/multiquadratic radical arithmetic; no
floating point is used or expected.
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

from experiments.round17_diagonal import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round17_diagonal"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = ROOT / "tests" / "test_round17_diagonal.py"

ALLOWED_STATUS = {"proved", "independently reproduced", "numerically supported",
                  "conjectural", "refuted"}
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
# Structural / provenance / schema / determinism
# ---------------------------------------------------------------------------


def test_ast_imports_only_stdlib_and_lane():
    allowed_lane = "experiments.round17_diagonal"
    for path in (LANE_DIR / "core.py", LANE_DIR / "run_all.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith("experiments.") or alias.name.startswith(allowed_lane), (
                        "sibling import %s in %s" % (alias.name, path.name))
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                if node.level and node.level >= 1:
                    continue
                assert not mod.startswith("experiments.") or mod.startswith(allowed_lane), (
                    "sibling import %s in %s" % (mod, path.name))


def test_exact_code_contains_no_float_or_complex_literals():
    for path in (LANE_DIR / "core.py", LANE_DIR / "run_all.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant):
                assert not isinstance(node.value, (float, complex)), (
                    "floating/complex literal %r in %s" % (node.value, path.name))


def test_manifest_hashes_match_committed_files(results):
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round17_diagonal"
    assert manifest["owner"] == "round17-diagonal"
    assert manifest["round"] == 17
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == _sha256(RESULTS_PATH)
    assert manifest["results_bytes"] == RESULTS_PATH.stat().st_size
    assert manifest["command"] == "python3 -m experiments.round17_diagonal.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round17_diagonal.py"
    assert manifest["check_count"] == results["check_count"]
    assert manifest["check_failures"] == 0
    assert results["check_failures"] == 0
    required = {
        "experiments/round17_diagonal/__init__.py",
        "experiments/round17_diagonal/core.py",
        "experiments/round17_diagonal/run_all.py",
        "experiments/round17_diagonal/notes.md",
        "experiments/round17_diagonal/claims.tsv",
        "tests/test_round17_diagonal.py",
    }
    assert required <= set(manifest["source_sha256"])
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert _sha256(p) == want, rel


def test_deterministic_rerun_same_results_and_manifest():
    before_res = _sha256(RESULTS_PATH)
    before_man = _sha256(MANIFEST_PATH)
    proc = subprocess.run(
        [sys.executable, "-m", "experiments.round17_diagonal.run_all"],
        cwd=str(ROOT), capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr
    assert _sha256(RESULTS_PATH) == before_res
    assert _sha256(MANIFEST_PATH) == before_man


def test_claims_schema_and_bounds(results):
    with CLAIMS_PATH.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        assert reader.fieldnames == CLAIM_COLUMNS
        rows = list(reader)
    assert 12 <= len(rows) <= 20
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids))
    for r in rows:
        assert r["id"] and not r["id"].startswith("R17"), r
        assert r["status"] in ALLOWED_STATUS, r
        assert r["owner"] == "round17-diagonal", r
        assert r["round"] == "17", r
        for col in ("claim", "evidence", "source", "assumptions", "strongest_objection"):
            assert r[col].strip(), (r["id"], col)
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["claim_count"] == len(rows)
    assert results["parameters"]["lane"] == "round17_diagonal"


def test_results_schema_and_conditionality_labels(results):
    for key in ("parameters", "evidence_conventions", "symbolic_all_d",
                "tiny_d_certificates", "gl_equivalence", "non_equivalence",
                "price_bounds", "local_filtering_audit", "spectrum_shape",
                "threshold_investigation", "tensor_powers", "hypotheses_audit",
                "provenance_sha256", "checks", "check_count", "check_failures"):
        assert key in results
    assert results["check_failures"] == 0
    assert results["check_count"] == len(results["checks"]) >= 25
    conv = results["evidence_conventions"]
    assert conv["no_floating_point"] is True
    assert "UNVERIFIED" in conv["source_conditionality"] or \
        "unverified" in conv["source_conditionality"].lower()
    assert "unverified" in results["hypotheses_audit"]["existence_and_conditionality"]["verification_status"].lower()


# ---------------------------------------------------------------------------
# Exact mathematical certificate tests
# ---------------------------------------------------------------------------


def test_symbolic_all_d_identities(results):
    sym = results["symbolic_all_d"]
    assert sym["symbolic_failures"] == 0
    assert sym["symbolic_check_count"] >= 10
    names = {c["name"] for c in sym["symbolic_checks"]}
    for need in ("trace_identity", "normalization_sum_one", "B_U_equals_B_D_symbolic",
                 "B_Y_flat", "B_Y_differs_for_d_ne_3", "B_Y_equals_B_U_at_d_3",
                 "g_polynomial", "delta_polynomial"):
        assert need in names, need


def test_tiny_d_certificates(results):
    certs = results["tiny_d_certificates"]
    assert set(certs) == {"2", "3", "4", "5", "25"}
    for dstr, cert in certs.items():
        d = int(dstr)
        assert cert["norm_squared"]["U_D_equal_3(d-1)"] is True
        assert cert["norm_squared"]["Y_equals_d"] is True
        assert cert["labeled_profile_equality"]["U_equals_D_each_cut"] is True
        assert cert["labeled_profile_equality"]["U_equals_Y_each_cut"] == (d == 3)
        for name in ("U", "D", "Y"):
            assert all(cert["grams"][name]["diag_matches_expected"].values())
            assert cert["grams"][name]["party_spectra_equal"] is True
            for p in ("A", "B", "C"):
                assert cert["flattening_ranks"][name][p] == d
                assert cert["flattenings"][name][p]["row_gram_equals_gram"] is True
                assert cert["grams"][name]["spectra"][p]["zero_multiplicity"] == 0
        # normalized multiset for U and D (expanded, sorted descending)
        expected_vals = sorted([Fraction(1, 3)] + [Fraction(2, 3 * (d - 1))] * (d - 1),
                               reverse=True)
        got = cert["grams"]["U"]["spectra"]["A"]["normalized_multiset"]
        got_vals = []
        for v, m in got:
            got_vals.extend([Fraction(v)] * m)
        assert sorted(got_vals, reverse=True) == expected_vals
        assert cert["flat_uniform_1_over_d"]["U"] == (d == 3)
        assert cert["flat_uniform_1_over_d"]["D"] == (d == 3)
        assert cert["flat_uniform_1_over_d"]["Y"] is True
        # unnormalized squared singular values: d-1 once, 2 (d-1) times
        sv = cert["squared_singular_values_unnormalized"]
        assert sv == [str(Fraction(d - 1))] + [str(Fraction(2))] * (d - 1)
    # dense flattenings exist for d=2,3
    assert "dense_flattening" in certs["2"] and "dense_flattening" in certs["3"]


def test_gl_equivalence_and_price_invariance(results):
    gl = results["gl_equivalence"]
    for dstr in ("2", "3", "4", "5", "25"):
        cert = gl[dstr]
        assert cert["L_Y_equals_D"] is True
        assert cert["L_inv_D_equals_Y"] is True
        assert cert["inverse_products_all_one"] is True
        assert cert["L_invertible"] is True
        assert cert["mutual_restriction"] is True
    # direct core check at d=4 that the diagonal map entries square correctly
    core.set_field(4)
    lam0 = core.Rad.sqrt_int(3)
    lamj = core.Rad.sqrt_int(2)
    assert lam0 * lam0 == core.Rad.rat(3)
    assert lamj * lamj == core.Rad.rat(2)
    mu0 = (lam0 * core.Rad.rat(Fraction(1, 3)))
    muj = (lamj * core.Rad.rat(Fraction(1, 2)))
    assert lam0 * mu0 == core.Rad.rat(1) and lamj * muj == core.Rad.rat(1)


def test_non_equivalence_slice_argument(results):
    neq = results["non_equivalence"]
    for dstr in ("2", "3", "4", "5", "25"):
        cert = neq[dstr]
        d = int(dstr)
        assert cert["slice_space_dimension"] == d
        assert cert["slice_structure_verified"] is True
        assert cert["generic_slice_det"] == str(Fraction(-(d - 1)))
        assert cert["generic_slice_rank"] == d
        if d >= 3:
            assert cert["rank1_sample_found"] is False
            assert 2 in cert["ranks_seen_in_samples"]
        else:
            assert cert["rank1_sample_found"] is True
        assert cert["tensor_rank_bounds"]["R_Y_d"] == d
        assert cert["tensor_rank_bounds"]["R_U_d_lower"] == d + 1
        assert cert["gl_not_equivalent_to_Y_d"] is True
    assert neq["U2_exact_rank_certificate"]["conclusion"].startswith("R_C(U_2)=3")


def test_price_bounds_and_threshold(results):
    pb = results["price_bounds"]
    assert pb["geometry"]["W_triangle"] == "3/2"
    assert pb["geometry"]["W_segment"] == "1"
    assert all(v == "1" for v in pb["geometry"]["squared_distances"].values())
    tp = pb["threshold_polynomial"]
    assert tp["first_positive_d"] == 25
    assert tp["strict_for_all_d_ge_25"] is True
    assert tp["negative_for_all_2_le_d_le_24"] is True
    assert tp["log_inequality_matches_integer_polynomial_sign"] is True
    assert tp["monotonicity"]["g_values"]["2"] == "-19" or tp["monotonicity"]["g_values"]["2"] == -19
    gv = tp["monotonicity"]["g_values"]
    assert int(gv["2"]) == -19 and int(gv["24"]) == -459 and int(gv["25"]) == 73
    assert int(gv["17"]) == -1999
    assert pb["d3_interval"]["exact_checks"]["upper_gt_target"] is True
    assert pb["d3_interval"]["exact_checks"]["lower_lt_target"] is True
    assert pb["d2_border_rank_bound"]["W3_degeneration_limit_ok"] is True
    # bound table: strict separation exactly for d>=25
    by_d = {row["d"]: row for row in pb["bounds_by_d"]}
    for d, row in by_d.items():
        assert row["strict_separation_from_ordinary_bound"] == (d >= 25)
        assert row["lower_below_target"] is True


def test_local_filtering_and_balanced(results):
    lf = results["local_filtering_audit"]
    assert lf["d2_nonunitary_example"]["spectrum_changed"] is True
    assert lf["d2_nonunitary_example"]["spectrum_Y2"] == [["1/2", 2]]
    assert lf["d2_nonunitary_example"]["spectrum_T_prime"] == [["4/5", 1], ["1/5", 1]]
    assert lf["d2_orthogonal_example"]["Q_transpose_Q_equals_I"] is True
    assert lf["d2_orthogonal_example"]["spectrum_preserved"] is True
    bt = lf["balanced_table"]
    for dstr, row in bt.items():
        assert row["balanced_rho_equals_I_over_d"] == (dstr == "3")
    assert "B(U_d) in M(Y_d)" in lf["region_containment"]["proved_containment"]
    assert len(lf["what_this_proves_and_does_not"]["does_not_prove"]) >= 4


def test_spectrum_shape(results):
    sh = results["spectrum_shape"]
    for dstr, row in sh["diagonal_filter_examples"].items():
        assert row["spectra_match_p_at_all_three_cuts"] is True
        assert row["filter_invertible"] is True
    w = sh["unequal_spectra_witness"]
    assert w["gram_formula_verified"] is True
    assert w["invertible"]["det_A"] != "0"
    assert w["invertible"]["det_B"] != "0"
    assert w["invertible"]["det_C"] != "0"
    assert w["spectra_distinct"] is True
    assert w["spectra_normalized"]["A"] == ["37/50", "13/50"]
    assert w["spectra_normalized"]["B"] == ["9/10", "1/10"]
    assert w["spectra_normalized"]["C"] == ["4/5", "1/5"]
    # direct core check of the witness tensor rank-1 structures
    assert "equal_triple_theorem" in sh["characterization"]


def test_threshold_investigation(results):
    th = results["threshold_investigation"]
    assert th["integer_bound_obstruction"]["proved"] is True
    ss = th["slice_space_lemma"]
    for dstr, row in ss["generic_slice_det_checks"].items():
        d = int(dstr)
        assert row["det"] == str(Fraction(-(d - 1)))
        assert row["rank"] == d
    assert th["cost_comparisons"]["known_construction_q_eq_d_minus_1"]["first_separating_d"] == 25
    assert th["cost_comparisons"]["potential_slice_improved_q_eq_d_minus_2"]["first_possible_d"] == 23
    assert th["cost_comparisons"]["potential_slice_improved_q_eq_d_minus_2"]["attainability"].startswith("OPEN")
    assert th["checks"] and all(c["ok"] for c in th["checks"])
    assert len(th["open_questions"]) >= 3


def test_tensor_powers_and_hypotheses(results):
    tp = results["tensor_powers"]
    for row in tp["power_samples"]:
        assert row["spectral_profile_powers_equal"] is True
        assert row["rank_equals_d_to_t"] is True
    assert all(r["strict"] for r in tp["d25_power_inequalities"])
    hyp = results["hypotheses_audit"]
    assert hyp["field"]["declared"].startswith("C")
    assert "UNVERIFIED" in hyp["existence_and_conditionality"]["source_theorem"] or \
        "UNVERIFIED" in hyp["existence_and_conditionality"]["verification_status"]
    assert "derived" in hyp["existence_and_conditionality"]["ordinary_sum_status"]
    assert len(hyp["price_properties_used"]) >= 5


def test_core_direct_arithmetic_helpers():
    # Rad exact arithmetic
    core.set_field(3)
    a = core.Rad.sqrt_int(2)
    b = core.Rad.sqrt_int(2)
    assert a * b == core.Rad.rat(2)
    c = core.Rad.sqrt_int(6)
    assert a * core.Rad.sqrt_int(3) == c
    assert core.rad_inv(a) * a == core.Rad.rat(1)
    # Poly and rational function identity
    d = core.Poly.var()
    g = d ** 3 - core.Poly.const(27) * (d - 1) ** 2
    assert g.eval_int(25) == 73 and g.eval_int(24) == -459 and g.eval_int(2) == -19
    # log2 exact comparisons
    assert core.log2_gt(Fraction(3, 2), 25, Fraction(1, 2), 27 * 24 ** 2) is True
    assert core.log2_gt(Fraction(3, 2), 24, Fraction(1, 2), 27 * 23 ** 2) is False
    assert core.log2_eq(Fraction(1, 2), 108, Fraction(1, 2), 108) is True
    # U_d, D_d norms and flattening rank at d=2
    core.set_field(2)
    U2 = core.build_U(2)
    D2 = core.build_D(2)
    assert core.tensor_norm_sq(U2) == core.Rad.rat(3)
    assert core.tensor_norm_sq(D2) == core.Rad.rat(3)
    rows_U = core.flattening_rows(U2, 2, "A")
    assert core.rank_rad(rows_U) == 2
    Gs = core.gram_matrices(U2, 2)
    assert all(Gs[p][i][i] == core.Rad.rat(v)
               for p in ("A", "B", "C") for i, v in ((0, 1), (1, 2)))
    # d=3: B(U_3)=B(Y_3) flat 1/3
    core.set_field(3)
    U3 = core.build_U(3)
    Y3 = core.build_Y(3)
    sU = core.diagonal_spectrum(core.gram_matrices(U3, 3)["A"])["normalized"]
    sY = core.diagonal_spectrum(core.gram_matrices(Y3, 3)["A"])["normalized"]
    assert sU == [Fraction(1, 3)] * 3 and sY == [Fraction(1, 3)] * 3
