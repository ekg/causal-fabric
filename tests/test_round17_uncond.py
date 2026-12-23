"""Round-17 remediation lane `uncond` tests.

All evidence is exact integer / Fraction / Q(sqrt2) arithmetic.  Tests cover
the exact B-matched pair D_2/U_2, rank and hyperdeterminant certificates, the
CVZ quantum functional separation (two independent proofs), entanglement
polytope/Jensen bounds, compactness strict bound, Level-II asymptotic
separation, the finite spectral-space realization and geometric-price
counterexample, bipartite and 3-qubit determination theorems, elementary
spectral points on balanced/group/OA families, and open blockers.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

from experiments.round17_uncond import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round17_uncond"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = ROOT / "tests" / "test_round17_uncond.py"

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
    allowed_lane = "experiments.round17_uncond"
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


def test_no_float_or_complex_literals_and_no_random_time():
    forbidden_imports = {"random", "time", "datetime", "numpy", "sympy"}
    for path in (LANE_DIR / "core.py", LANE_DIR / "run_all.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, (float, complex)):
                raise AssertionError(f"float/complex literal {node.value!r} in {path.name}")
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert alias.name.split(".")[0] not in forbidden_imports, f"forbidden import {alias.name}"
            if isinstance(node, ast.ImportFrom) and node.module:
                assert node.module.split(".")[0] not in forbidden_imports, f"forbidden import {node.module}"


def test_manifest_hashes_match_committed_files(results):
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round17_uncond"
    assert manifest["owner"] == "round17-uncond"
    assert manifest["round"] == 17
    assert manifest["wave"] == "remediation"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == _sha256(RESULTS_PATH)
    assert manifest["results_bytes"] == RESULTS_PATH.stat().st_size
    assert manifest["command"] == "python3 -m experiments.round17_uncond.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round17_uncond.py"
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert _sha256(p) == want, rel
    required_sources = {
        "experiments/round17_uncond/__init__.py",
        "experiments/round17_uncond/core.py",
        "experiments/round17_uncond/run_all.py",
        "experiments/round17_uncond/notes.md",
        "experiments/round17_uncond/claims.tsv",
        "tests/test_round17_uncond.py",
    }
    assert required_sources <= set(manifest["source_sha256"])
    assert manifest["claim_count"] == 22


def test_manifest_parameters_declared():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    params = manifest["parameters"]
    assert params["lane"] == "round17_uncond"
    assert params["owner"] == "round17-uncond"
    assert params["round"] == 17
    assert "Fraction" in params["exact_arithmetic"] and "no floating point" in params["exact_arithmetic"]
    assert params["caps"]["du_table_d_max"] == 12
    assert params["caps"]["group_tensor_order"] == 8
    assert "bounded" in params["note"]


def test_claims_schema_and_bounds():
    with CLAIMS_PATH.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        assert reader.fieldnames == CLAIM_COLUMNS
        rows = list(reader)
    assert 15 <= len(rows) <= 25
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids))
    for r in rows:
        assert r["id"] and not r["id"].startswith("R17"), r
        assert r["status"] in ALLOWED_STATUS, r
        assert r["owner"] == "round17-uncond", r
        assert r["round"] == "17", r
        for col in ("claim", "evidence", "source", "assumptions", "strongest_objection"):
            assert r[col].strip(), (r["id"], col)


def test_results_schema_and_evidence_labels(results):
    for key in ("lane", "owner", "round", "wave", "evidence_conventions", "definitions",
                "pair_core", "quantum_functionals", "spectral_space",
                "geometric_price_counterexample", "determination",
                "elementary_other_pairs", "obstructions_open", "parameters",
                "provenance_sha256", "checks", "check_count", "check_failures"):
        assert key in results
    assert results["lane"] == "round17_uncond"
    assert results["owner"] == "round17-uncond"
    assert results["round"] == 17
    assert results["wave"] == "remediation"
    assert "fractions.Fraction" in results["evidence_conventions"]["exact_arithmetic"]
    assert results["check_failures"] == 0
    assert results["check_count"] == len(results["checks"]) >= 35
    for c in results["checks"]:
        assert c["passed"], c


# ---------------------------------------------------------------------------
# Mathematics tests
# ---------------------------------------------------------------------------

def test_pair_profile_and_ranks(results):
    pc = results["pair_core"]
    assert pc["B_equal"] and pc["one_body_grams_identical"]
    for party in ("0", "1", "2"):
        assert pc["T"]["b_profile"][party]["gram"] == [["1", "0"], ["0", "2"]]
        assert pc["S"]["b_profile"][party]["gram"] == [["1", "0"], ["0", "2"]]
        assert pc["T"]["b_profile"][party]["normalized_charpoly"] == ["1", "-1", "2/9"]
        assert pc["S"]["b_profile"][party]["normalized_charpoly"] == ["1", "-1", "2/9"]
    rc = pc["rank_certificates"]
    assert rc["T_decomposition_rebuilds_T"] and rc["T_rank_exact"] == 2
    assert rc["S_decomposition_rebuilds_S"] and rc["S_rank_exact"] == 3
    sa = rc["slice_space_analysis"]
    assert sa["slices_party0"] == [[["0", "0"], ["0", "1"]], [["0", "1"], ["1", "0"]]]
    assert sa["rank_M0"] == 1 and sa["rank_M1"] == 2
    assert sa["quadratic_coefficients"] == ["0", "0", "-1"]
    assert sa["unique_rank_one_line"]
    assert sa["two_independent_rank_one_matrices_impossible"]


def test_hyperdet_and_gl_equivalence(results):
    pc = results["pair_core"]
    hd = pc["hyperdet"]
    assert hd["Det_T"] == "2"
    assert hd["Det_S"] == "0"
    assert hd["Det_T_nonzero"] and hd["Det_S_zero"] and hd["gl_inequivalent_by_Det"]
    assert hd["scaling_law_all_hold"]
    assert len(hd["scaling_law_checks"]) == 6
    gl = pc["gl_equivalence_T_to_diag2"]
    assert gl["identity_holds"]
    assert gl["output_coefficient_exponents_base2"] == {"(0, 0, 0)": "1/2", "(1, 1, 1)": "1/2"}
    assert gl["det_exponent_nonzero"]
    assert pc["restriction_incomparability"]["incomparable_both_directions"]


def test_quantum_functional_separation(results):
    qf = results["quantum_functionals"]
    pv = qf["pair_values"]
    assert pv["T"]["F_theta_all_theta_in_P_s"] == "2"
    assert pv["S"]["F_uniform"] == "3*2^(-2/3)"
    assert pv["S"]["E_uniform_lt_1"] is True
    assert pv["S"]["E_uniform_exact_cmp_to_1"] == -1
    sep = pv["separation"]
    assert sep["strict_separation"] is True
    assert sep["ratio_cubed"] == "32/27"
    assert sep["ratio_cubed_gt_1_by"] == "32 > 27"
    assert sep["exact_comparison_log2F_T_vs_log2F_S"] == 1
    assert qf["entropy_identities"]["identity_holds"] is True
    # independent exact arithmetic re-checks
    assert core.cmp_log2_2_3(core.F(1), core.F(-2, 3), core.F(0), core.F(1)) == -1
    assert 32 > 27
    assert 4 * 2 ** 3 > 27 * 1 ** 2
    # Level II
    lvl = qf["level_II_asymptotic_spectrum"]
    assert "NOT restrictable from" in lvl["contrapositive"]


def test_entanglement_polytope_proof(results):
    pp = results["quantum_functionals"]["entanglement_polytope_proof"]
    assert pp["barycentric_to_inequalities_verified_on_grid"]
    assert pp["inequalities_to_barycentric_verified_on_grid"]
    bs = pp["boundary_sample"]
    assert bs["strictly_below_h_of_third"] is True
    assert bs["x"] == ["1/2", "1/4", "1/4"]
    assert 3 ** 9 == 19683 > 16384 == 2 ** 14
    # exact recomputation of the boundary sample average entropy comparison
    # h(1/3) - [5/3 - (1/2)log2 3] = (3/2)log2 3 - 7/3 > 0
    assert core.cmp_pow23(core.F(-7, 3), core.F(3, 2), 0, 0) == 1  # 2^(-7/3) 3^(3/2) > 1


def test_compactness_certificate(results):
    cc = results["quantum_functionals"]["compactness_certificate"]
    assert cc["rank_invariance_of_one_body_flattenings"]["sample_holds"]
    assert cc["consistent_with_exact_CVZ_value"] is True
    assert cc["balanced_implies_hyperdet_nonzero"]["Det_GHZ_3_exact"] == "1/4"
    assert cc["conclusion"] == "E_uniform(S)<1"


def test_bipartite_normalization_rank(results):
    bn = results["quantum_functionals"]["bipartite_normalization_lemma"]
    for name, v in bn["samples"].items():
        assert v["normalized_pair_spectral_point_value"] == v["rank"], name
    # independent rank computations
    A = [[core.F(1), core.F(2)], [core.F(3), core.F(4)]]
    assert core.matrix_rank(A) == 2
    B = [[core.F(1), core.F(2)], [core.F(2), core.F(4)]]
    assert core.matrix_rank(B) == 1


def test_Dd_Ud_quantum_functional(results):
    du = results["quantum_functionals"]["D_d_U_d"]
    assert du["polynomial_identity_verified"] is True
    assert du["lhs_poly_coeffs_0_to_3"] == ["-27", "54", "-27", "4"]
    assert du["rhs_poly_coeffs_0_to_3"] == ["-27", "54", "-27", "4"]
    table = {r["d"]: r for r in du["table_d_2_to_12"]}
    assert table[2]["compare_F_D_vs_F_U"] == 1
    assert table[3]["compare_F_D_vs_F_U"] == 0
    assert all(table[d]["compare_F_D_vs_F_U"] == 1 for d in table if d != 3)
    assert du["first_strict_d"] == 2
    # independent symbolic identity check
    for d in range(2, 13):
        assert 4 * d ** 3 - 27 * (d - 1) ** 2 == (d - 3) ** 2 * (4 * d - 3)


def test_spectral_space_axioms(results):
    ss = results["spectral_space"]
    assert ss["all_axioms_hold"] is True
    assert len(ss["instances"]) == 2
    for inst in ss["instances"]:
        assert inst["theta_sum_is_one"]
        assert inst["positive_distances"] and inst["triangle_inequalities"]
        assert inst["all_pair_distances_strict_triangle"]
        assert inst["delta_equals_half_perimeter"]
        assert inst["diam_le_delta"] and inst["delta_le_tree_sum"]
        assert inst["pair_normalized_spectral_point_is_rank"]
        assert inst["pair_compatibility_K_vs_subset"]
        assert inst["transport_inequality_sample"]["holds"]
        assert inst["singleton_price_zero"]
        assert inst["positive_scaling_equivariance"]
        assert all(w["matches_distance_times_logq"] for w in inst["wire_checks"])
    uniform = ss["instances"][0]
    assert uniform["theta"] == ["1/3", "1/3", "1/3"]
    assert uniform["e"] == "1"
    assert uniform["distances"] == {"01": "2/3", "02": "2/3", "12": "2/3"}
    assert uniform["delta_K"] == "1" and uniform["half_perimeter"] == "1"
    assert "Euclidean triangle" in ss["geometric_interpretation"]
    assert "tripod" in ss["geometric_interpretation"]
    assert "not a geodesic" in ss["scope_caveat"]


def test_geometric_price_counterexample(results):
    gp = results["geometric_price_counterexample"]
    assert gp["B_equal"] is True and gp["unconditional"] is True
    assert gp["prices"]["positive"] is True
    assert gp["prices"]["H_T"] == "log2(2) = 1"
    assert gp["prices"]["difference"] == "(5/3) - log2(3)"
    assert "32 > 27" in gp["prices"]["exact_positive_witness"]
    assert "CVZ" in gp["dependencies"]


def test_bipartite_determination(results):
    bt = results["determination"]["bipartite_theorem"]
    s = bt["sample"]
    assert s["B_equal"] and s["U_orthogonal"] and s["V_orthogonal"]
    assert s["rank_M"] == s["rank_M2"] == 2
    assert s["normalized_charpoly_M"] == s["normalized_charpoly_M2"]
    assert "proved (unconditional)" in bt["status"]


def test_three_qubit_dichotomy(results):
    d3 = results["determination"]["three_qubit_dichotomy"]
    assert "SWK Thm 2" in d3["statement"]
    swk = d3["swk_kirwan_coordinates"]
    assert swk["in_interior_of_full_Kirwan_polytope"]
    assert swk["p_equals_reconstruction"]
    assert swk["barycentric_sum_is_one"]
    assert swk["barycentric_coordinates_on_Psi_X_W"] == {"v_B1": "1/3", "v_B2": "1/3", "v_B3": "1/3", "v_SEP": "0"}
    assert swk["p_is_on_boundary_face_sum_eq_one_of_Psi_X_W"]
    deg = d3["degenerate_marginal_sample"]
    assert deg["B_equal"] and deg["local_X_on_party_A_maps_T1_to_T2"]
    assert deg["marginal_flattening_ranks_T1"] == [1, 2, 2]
    ghz = d3["ghz_orbit_sample"]
    assert ghz["equals_8_000_plus_111"]
    assert ghz["hyperdet_source"] == "1" and ghz["hyperdet_image"] == "64"


def test_three_qutrit_balanced_family(results):
    f3 = results["elementary_other_pairs"]["three_qutrit_balanced_family"]
    assert f3["all_balanced"] and f3["identical_complete_B"]
    assert f3["all_CVZ_quantum_functionals_equal_3"]
    assert f3["flattening_rank_spectral_points_equal_3"]
    for name in ("Delta_3", "U_3", "A_3"):
        e = f3["entries"][name]
        assert e["balanced"]["balanced"]
        assert e["flattening_ranks_singleton_cuts"] == {"0": 3, "1": 3, "2": 3}
        assert e["quantum_functional_value_all_theta_in_P_s"] == "3"
    assert f3["exact_ranks"] == {"Delta_3": 3, "U_3": "4 (rank_C; balanced/cw lanes)", "A_3": 5}
    assert "no known universal spectral point" in f3["negative"]


def test_balanced_444_and_omega(results):
    f4 = results["elementary_other_pairs"]["balanced_444_Delta4_M2"]
    assert f4["all_balanced"] and f4["identical_complete_B"]
    assert f4["all_CVZ_quantum_functionals_equal_4"]
    for name in ("Delta_4", "M_2"):
        e = f4["entries"][name]
        assert e["balanced"]["balanced"]
        assert e["flattening_ranks_singleton_cuts"] == {"0": 4, "1": 4, "2": 4}
    om = f4["omega_equivalence"]
    assert "omega > 2" in om["statement"]
    assert om["unverified_9_4_not_used"] is True
    assert om["status"].startswith("open")


def test_D4_Q8_and_OA(results):
    eo = results["elementary_other_pairs"]
    g48 = eo["four_party_D4_Q8"]
    for g in ("D4_group_axioms", "Q8_group_axioms"):
        assert g48[g]["elem_count"] == 8
        assert g48[g]["associative"] and g48[g]["identity_ok"] and g48[g]["inverse_ok"]
    assert g48["D4_support_size"] == 512 and g48["Q8_support_size"] == 512
    assert g48["both_one_body_flat_1_over_8"]
    assert g48["D4_balanced"]["balanced"] and g48["Q8_balanced"]["balanced"]
    oa = eo["four_party_OA_AME44"]
    assert oa["oa_strength_2_verified"] and oa["B_equal"]
    assert oa["all_14_labeled_cuts_flat_T_plus"] and oa["all_14_labeled_cuts_flat_T_minus"]
    assert oa["ranks_match_expected_4_16_4"]
    assert oa["both_balanced"]
    ranks = oa["cut_ranks"]
    assert len(ranks) == 14
    assert all((ranks[k] == 16) == (len(eval(k)) == 2) for k in ranks)


def test_obstructions_and_blockers(results):
    obs = results["obstructions_open"]
    assert len(obs["open_questions"]) >= 5
    for k in ("finite_vs_continuum", "no_tripod_contradiction",
              "euclidean_price_separation", "unverified_preprints"):
        assert k in obs["blocker_statements"]
    assert obs["tripod_uniform_Dstar"] == "8/9"
    assert obs["tripod_uniform_safe"] and obs["tripod_uniform_Dstar_lt_e"]
    for s in obs["tripod_samples"]:
        assert s["D_star_le_delta"] and s["cauchy_ge_9"]


def test_deterministic_rerun(results):
    raw_before = RESULTS_PATH.read_bytes()
    proc = subprocess.run(
        [sys.executable, "-m", "experiments.round17_uncond.run_all"],
        cwd=str(ROOT), capture_output=True, text=True, check=True,
    )
    assert proc.returncode == 0
    assert RESULTS_PATH.read_bytes() == raw_before
    out = json.loads(proc.stdout.strip().splitlines()[-1])
    assert out["check_failures"] == 0
    assert out["claim_count"] == 22
