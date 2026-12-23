"""Round-16 Stage-B lane B2 (`invariants`) tests.

All evidence is exact rational (Fraction) arithmetic.  Tests cover the
classification/refutation theorems, exact Fourier identities, and the tensor
restriction obstructions.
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

from experiments.round16_invariants import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round16_invariants"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = ROOT / "tests" / "test_round16_invariants.py"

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
    allowed_lane = "experiments.round16_invariants"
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
    assert manifest["lane"] == "round16_invariants"
    assert manifest["owner"] == "round16-invariants"
    assert manifest["round"] == 16
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == _sha256(RESULTS_PATH)
    assert manifest["results_bytes"] == RESULTS_PATH.stat().st_size
    assert manifest["command"] == "python3 -m experiments.round16_invariants.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round16_invariants.py"
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert _sha256(p) == want, rel
    required_sources = {
        "experiments/round16_invariants/__init__.py",
        "experiments/round16_invariants/core.py",
        "experiments/round16_invariants/run_all.py",
        "experiments/round16_invariants/notes.md",
        "experiments/round16_invariants/claims.tsv",
        "tests/test_round16_invariants.py",
    }
    assert required_sources <= set(manifest["source_sha256"])


def test_claims_schema_and_bounds():
    with CLAIMS_PATH.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        assert reader.fieldnames == CLAIM_COLUMNS
        rows = list(reader)
    assert 12 <= len(rows) <= 18
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids))
    for r in rows:
        assert r["id"] and not r["id"].startswith("R16"), r
        assert r["status"] in ALLOWED_STATUS, r
        assert r["owner"] == "round16-invariants", r
        assert r["round"] == "16", r
        for col in ("claim", "evidence", "source", "assumptions", "strongest_objection"):
            assert r[col].strip(), (r["id"], col)


def test_results_schema_and_evidence_labels(results):
    for key in ("lane", "owner", "round", "evidence_conventions",
                "theorem_statements", "classification_hypotheses_audit", "fourier_abs_cos",
                "geometry_classification", "restriction_obstructions",
                "caps", "provenance_sha256"):
        assert key in results
    assert results["lane"] == "round16_invariants"
    assert results["owner"] == "round16-invariants"
    assert results["round"] == 16
    assert "fractions.Fraction" in results["evidence_conventions"]["exact_arithmetic"]
    ts = results["theorem_statements"]
    for key in ("Theorem_A_classification", "Corollary_reflection_uniqueness",
                "Theorem_B_refutation_of_A3_conjecture", "Theorem_C_fourier_classification",
                "Theorem_D_restriction_profile_obstruction", "Lemma_E_slice_rank_lower_bounds",
                "Conjecture_F_triple_bound_excludes_odd_modes"):
        assert key in ts
        assert ts[key]["label"] in ALLOWED_STATUS
    assert ts["Theorem_A_classification"]["label"] == "proved"
    assert ts["Theorem_B_refutation_of_A3_conjecture"]["label"] == "refuted"
    assert ts["Conjecture_F_triple_bound_excludes_odd_modes"]["label"] == "proved"
    assert "A6" in ts["Theorem_A_classification"]["hypotheses"]
    assert "HL" in ts["Theorem_A_classification"]["hypotheses"]
    assert "proof gap" in ts["Theorem_A_classification"]["hypotheses"]
    conv = ts["Theorem_A_classification"]["converse_scope"]
    assert "if and only if" in conv and "A6" in conv and "need not be monotone" in conv
    f = ts["Conjecture_F_triple_bound_excludes_odd_modes"]
    assert f["proof_steps"] == [
        "F1_difference_body_segment_sum", "F2_perimeter_value", "F3_triangle_bound_equality",
        "F4_convex_union_valuation", "F5_triangulation_induction", "F6_hausdorff_extension",
    ]
    assert "not a zonotope" in f["scope_note"] or "not a zonotope" in f["statement"].lower()


def test_run_all_is_deterministic_and_matches_committed_json():
    committed = RESULTS_PATH.read_text(encoding="utf-8")
    r1 = json.dumps(run_all.build_results(), indent=2, sort_keys=True) + "\n"
    assert r1 == committed
    proc = subprocess.run(
        [sys.executable, "-m", "experiments.round16_invariants.run_all"],
        cwd=str(ROOT), capture_output=True, text=True, check=True,
    )
    assert "wrote" in proc.stdout
    assert RESULTS_PATH.read_text(encoding="utf-8") == committed


# ---------------------------------------------------------------------------
# 1. Fourier certificate and geometric classification
# ---------------------------------------------------------------------------

def test_fourier_abs_cos_table(results):
    tbl = results["fourier_abs_cos"]
    assert tbl["n_max"] == 16
    assert tbl["all_positive_even_nonzero"] is True
    assert tbl["all_odd_zero"] is False
    assert tbl["odd_ge_3_zero"] is True
    rows = {r["n"]: r for r in tbl["rows"]}
    assert rows[0]["I_n"] == "2"
    # I_2 = 2/3, I_4 = -2/15, I_6 = 2/35
    assert rows[2]["I_n"] == "2/3"
    assert rows[4]["I_n"] == "-2/15"
    assert rows[6]["I_n"] == "2/35"
    assert rows[1]["I_n"] == "pi/2"
    assert rows[1]["nonzero"] is True
    for n in (3, 5, 7):
        assert rows[n]["I_n"] == "0"
    # closed-form cross-check against direct Fraction formula
    for k in range(1, 8):
        n = 2 * k
        val = Fraction(2 if k % 2 == 1 else -2, 4 * k * k - 1)
        assert rows[n]["I_n"] == str(val)


def test_support_integral_and_W_values(results):
    sec = results["geometry_classification"]
    assert sec["py_thagorean_check"] == {"triangle": True, "rectangle": True}
    mv = sec["mean_width_values"]
    assert mv["triangle_3_4_5_W"] == "6"
    assert mv["rectangle_3_4_W"] == "7"
    assert mv["triangle_support_integral"] == "12"
    assert mv["rectangle_support_integral"] == "14"
    assert mv["support_integral_equals_2W"] is True
    # direct core calls
    tri = core.PYTHAGOREAN_TRIANGLE
    assert core.polygon_half_perimeter(tri) == Fraction(6)
    assert core.support_integral_zero(tri) == 12
    assert core.support_fourier(tri, 3, "cos") == Fraction(18, 25)
    assert core.support_fourier(tri, 3, "sin") == Fraction(-24, 25)


def test_odd_fourier_identities_and_symmetries(results):
    sec = results["geometry_classification"]
    of = sec["odd_fourier"]
    assert of["triangle_C3"] == "18/25"
    assert of["triangle_S3"] == "-24/25"
    assert of["triangle_C5"] == "234/625"
    assert of["triangle_S5"] == "88/625"
    assert of["triangle_C3_nonzero"] is True
    assert sec["translation_invariance"]["triangle_C3_preserved"] is True
    assert sec["translation_invariance"]["rectangle_C3_preserved"] is True
    assert sec["homogeneity"]["homogeneous"] is True
    assert sec["homogeneity"]["triangle_C3_scaled_ratio"] == "3/2"
    ra = sec["rotation_action"]
    assert ra["cos_3alpha"] == "-117/125"
    assert ra["sin_3alpha"] == "44/125"
    assert ra["C3_rotated"] == "-42/125"
    assert ra["S3_rotated"] == "144/125"
    assert ra["action_verified"] is True
    ref = sec["reflection"]
    assert ref["C3_reflected"] == "-18/25"
    assert ref["flips_odd_mode"] is True
    assert ref["W_reflection_invariant"] is True
    ms = sec["mean_width_symmetries"]
    assert all(ms.values())


def test_minkowski_additivity_and_segment_law(results):
    sec = results["geometry_classification"]
    ma = sec["minkowski_additivity"]
    assert ma["W_additive"] is True
    assert ma["C3_additive"] is True
    assert ma["S3_additive"] is True
    assert ma["C5_additive"] is True
    pair = ma["triangle_plus_rotated_triangle"]
    assert pair["C3_sum"] == "48/125"
    assert pair["S3_sum"] == "24/125"
    assert pair["both_components_nonzero"] is True
    assert pair["additive"] is True
    sl = sec["segment_law"]
    assert sl["segment_length_W"] == "5"
    assert sl["all_odd_fourier_zero"] is True
    assert sl["W_equals_length"] is True
    # direct check via core
    A = core.PYTHAGOREAN_TRIANGLE
    B = core.PYTHAGOREAN_RECTANGLE
    AB = core.minkowski_sum_points(A, B)
    assert core.polygon_half_perimeter(AB) == 13
    assert core.support_fourier(AB, 3, "cos") == core.support_fourier(A, 3, "cos") + core.support_fourier(B, 3, "cos")


def test_f_epsilon_family_refutes_A3_conjecture(results):
    fam = results["geometry_classification"]["f_epsilon_family"]
    assert fam["eps"] == "1/2"
    assert fam["density_nonnegative_for_abs_eps_le_half"] is True
    assert fam["W_triangle"] == "6"
    assert fam["f_eps_triangle"] == "159/25"
    assert fam["differs_from_W"] is True
    assert fam["monotone_on_nested_triangle"] is True
    assert fam["monotone_on_nested_rectangle"] is True
    assert fam["joint_convex_sample"] is True
    assert fam["W_joint_convex_sample"] is True
    scan = {r["orientation"]: r for r in fam["orientation_scan"]}
    assert scan["identity"]["C3"] == "18/25"
    assert scan["identity"]["exceeds_W"] is True
    assert scan["central_reflection"]["C3"] == "-18/25"
    assert scan["central_reflection"]["exceeds_W"] is False
    assert fam["some_orientation_exceeds_W"] is True
    assert fam["some_orientation_exceeds_W_at_minus_half"] is True
    assert fam["every_nonzero_eps_in_range_exceeds_W_somewhere"] is True
    neg = {r["orientation"]: r for r in fam["negative_eps_orientation_scan"]}
    assert neg["central_reflection"]["exceeds_W"] is True
    # direct check of f_eps = W + eps*C3 at eps=1/2
    tri = core.PYTHAGOREAN_TRIANGLE
    assert core.f_epsilon(tri, Fraction(1, 2)) == Fraction(159, 25)
    # exact statement that f_eps != W
    assert core.f_epsilon(tri, Fraction(1, 2)) != core.polygon_half_perimeter(tri)


def test_atomic_signed_measure_example_nonmonotone(results):
    sec = results["geometry_classification"]["atomic_odd_measure_example"]
    assert sec["zero_vector_sum"] is True
    assert sec["segment_value"] == "0"
    assert sec["triangle_value"] == "3"
    assert sec["reflected_triangle_value"] == "-3"
    assert sec["minkowski_additive"] is True
    assert sec["translation_invariant"] is True
    assert sec["reflection_antisymmetric"] is True
    wit = sec["monotonicity_failure_witness"]
    assert wit["segment_value"] == "0"
    assert wit["body_value"] == "-3"
    assert wit["inclusion_verified"] is True


def test_rotation_reflection_classification(results):
    ra = results["geometry_classification"]["rotation_action"]
    ref = results["geometry_classification"]["reflection"]
    ms = results["geometry_classification"]["mean_width_symmetries"]
    # W is invariant, odd mode flips under central reflection, rotates with 3alpha
    assert ms["reflection_invariant"] is True
    assert ms["rotation_invariant"] is True
    assert ref["flips_odd_mode"] is True
    assert ra["action_verified"] is True
    ts = results["theorem_statements"]
    assert "reflection" in ts["Corollary_reflection_uniqueness"]["statement"].lower()
    assert "rotation" in ts["Corollary_reflection_uniqueness"]["statement"].lower()


# ---------------------------------------------------------------------------
# 2. Tensor restriction obstructions and slice rank bounds
# ---------------------------------------------------------------------------

def test_party_cut_profiles_and_spectra_exact(results):
    tensors = results["restriction_obstructions"]["tensors"]
    assert tensors["Delta_4"]["party_cut_ranks"] == [4, 4, 4]
    assert tensors["M_2_triangle"]["party_cut_ranks"] == [4, 4, 4]
    assert tensors["GHZ_Delta_2"]["party_cut_ranks"] == [2, 2, 2]
    assert tensors["W_state"]["party_cut_ranks"] == [2, 2, 2]
    # Gram scalar identities and diagonals
    assert tensors["Delta_4"]["party_cut_gram_diagonals"] == [["1", "1", "1", "1"]] * 3
    assert tensors["M_2_triangle"]["party_cut_gram_diagonals"] == [["2", "2", "2", "2"]] * 3
    assert tensors["GHZ_Delta_2"]["party_cut_gram_diagonals"] == [["1", "1"]] * 3
    assert tensors["W_state"]["party_cut_gram_diagonals"] == [["2", "1"]] * 3
    assert all(tensors["Delta_4"]["party_cut_gram_scalar_identities"])
    assert all(tensors["M_2_triangle"]["party_cut_gram_scalar_identities"])
    assert all(tensors["GHZ_Delta_2"]["party_cut_gram_scalar_identities"])
    assert not any(tensors["W_state"]["party_cut_gram_scalar_identities"])
    # Direct core recomputation
    d4, dims4 = core.build_delta(4)
    assert [c["flattening_rank"] for c in core.party_cut_profile(d4, dims4)["cuts"]] == [4, 4, 4]
    m2, dims2 = core.build_m2_triangle()
    assert [c["flattening_rank"] for c in core.party_cut_profile(m2, dims2)["cuts"]] == [4, 4, 4]


def test_w_state_rank_and_slice_obstruction(results):
    ws = results["restriction_obstructions"]["w_slice_space"]
    assert ws["slice_space_dimension"] == 2
    assert ws["party_A_flattening_rank"] == 2
    dq = ws["determinant_quadratic_form"]
    assert dq["c_l0_sq"] == "-1"
    assert dq["c_l0_l1"] == "0"
    assert dq["c_l1_sq"] == "0"
    assert dq["discriminant"] == "0"
    assert dq["is_square_of_linear_form"] is True
    assert ws["rank_one_locus_dimension"] == 1
    assert ws["rank_one_locus_spans_space_dim2"] is False
    rf = results["restriction_obstructions"]["rank_facts"]["W_rank"]
    assert rf["value"] == 3
    # direct slice-space computation
    T, dims = core.build_w_state()
    info = core.slice_space_analysis(T, dims)
    assert info["rank_one_locus_spans_space_dim2"] is False


def test_m2_slice_block_and_rank_lower_bound(results):
    bs = results["restriction_obstructions"]["m2_block_structure"]
    assert bs["all_slices_block_diagonal_two_equal_blocks"] is True
    assert all(c["outside_block_zero"] and c["blocks_equal"] for c in bs["checks"])
    assert all(r["even"] for r in bs["sample_slice_ranks"])
    assert bs["all_sample_ranks_even"] is True
    assert bs["no_rank_one_slice"] is True
    lf = results["restriction_obstructions"]["rank_facts"]["M_2_rank_lower_bound"]
    assert lf["at_least"] == 5
    assert lf["exact_rank_cited"] == 7
    # verify exact zero rank for lambda=(0,0,0,0) sample
    ranks = {tuple(r["lambda"]): r["rank"] for r in bs["sample_slice_ranks"]}
    assert ranks[(0, 0, 0, 0)] == 0
    assert ranks[(1, 0, 0, 0)] == 2


def test_restriction_obstructions_exact(results):
    obs = results["restriction_obstructions"]["obstructions"]
    w_not = obs["W_not_restriction_of_GHZ"]
    assert w_not["party_cut_profiles_equal"] is True
    assert w_not["party_cut_ranks"] == [2, 2, 2]
    assert w_not["spectra_differ"] is True
    m2_not = obs["M2_not_restriction_of_Delta_4"]
    assert m2_not["party_cut_profiles_equal"] is True
    assert m2_not["party_cut_ranks"] == [4, 4, 4]
    assert m2_not["party_cut_grams_flat"] is True
    assert m2_not["local_entropies_bits"] == [2, 2, 2]
    prof = obs["profile_invariant_incompleteness"]
    assert prof["witness_spectra_equal"] is True
    assert "improper" not in prof["statement"] and "not" in prof["statement"]
    # direct check: rank(W) > 2 by slice obstruction => no local map to GHZ
    w, wdims = core.build_w_state()
    assert core.slice_space_analysis(w, wdims)["rank_one_locus_spans_space_dim2"] is False
    ghz, gdims = core.build_ghz()
    assert [c["flattening_rank"] for c in core.party_cut_profile(ghz, gdims)["cuts"]] == [2, 2, 2]


def test_concise_rank_rigidity_example(results):
    rig = results["restriction_obstructions"]["concise_rank2_rigidity"]
    assert rig["flattening_ranks"] == [2, 2, 2]
    assert rig["image_equals_delta2"] is True
    # Direct re-check in core
    r2 = core.concise_rank2_equivalence_check()
    assert r2["image_equals_delta2"] is True
    assert r2["flattening_ranks"] == [2, 2, 2]


def test_theorem_statements_and_conjecture_evidence(results):
    ts = results["theorem_statements"]
    assert "Minkowski" in ts["Theorem_A_classification"]["statement"]
    assert "refuted" == ts["Theorem_B_refutation_of_A3_conjecture"]["label"]
    assert "159/25" in ts["Theorem_B_refutation_of_A3_conjecture"]["statement"]
    assert "M_2" in ts["Theorem_D_restriction_profile_obstruction"]["statement"]
    assert "W-state" in ts["Theorem_D_restriction_profile_obstruction"]["statement"]
    assert ts["Conjecture_F_triple_bound_excludes_odd_modes"]["label"] == "proved"
    assert "F1" in ts["Conjecture_F_triple_bound_excludes_odd_modes"]["statement"]
    assert "supporting evidence only" in ts["Conjecture_F_triple_bound_excludes_odd_modes"]["statement"]
    assert "abstract convex-geometry" in ts["Conjecture_F_triple_bound_excludes_odd_modes"]["statement"]
    sec = results["geometry_classification"]
    assert sec["triangle_odd_harmonics"][0]["C_m"] == "18/25"
    assert sec["triangle_odd_harmonics"][0]["S_m"] == "-24/25"
    assert sec["all_odd_harmonics_nonzero_up_to_11"] is True
    assert all(r["nonzero_pair"] for r in sec["triangle_odd_harmonics"])


def test_classification_hypotheses_and_converse_witness(results):
    audit = results["classification_hypotheses_audit"]
    assert audit["all_exact_witnesses_ok"] is True
    mu9 = audit["mu_9_counterexample"]
    assert mu9["density_at_cos3theta_minus_1"] == "-17/2"
    assert mu9["f_9_345"] == "312/25"
    assert mu9["f_9_reflected"] == "-12/25"
    assert mu9["segment_value_0_3_4"] == "5"
    assert mu9["satisfies_A1_A2_A3_A4_A5_HL_but_not_A6"] is True
    cone = audit["A3_only_proof_gap_support_cone"]
    assert [w["min_of_h_plus_h_second_derivative"] for w in cone] == [
        "5/4", "10/9", "26/25", "101/100", "10001/10000"]
    assert all(w["is_support_function"] for w in cone)
    # Independent recomputation from core exact geometry.
    from fractions import Fraction
    tri = core.PYTHAGOREAN_TRIANGLE
    neg = [(-x, -y) for x, y in tri]
    assert core.polygon_half_perimeter(tri) == 6
    assert core.support_fourier(tri, 3, "cos") == Fraction(18, 25)
    assert core.support_fourier(neg, 3, "cos") == Fraction(-18, 25)
    assert 6 + 9 * Fraction(18, 25) == Fraction(312, 25)
    assert 6 + 9 * Fraction(-18, 25) == Fraction(-12, 25)


def test_rational_sqrt_guard_and_convex_hull_degeneracy():
    assert core.rational_sqrt(Fraction(9, 16)) == Fraction(3, 4)
    with pytest.raises(ValueError):
        core.rational_sqrt(Fraction(2))
    # collinear points reduce to segment hull
    hull = core.convex_hull_planar([core.P(0, 0), core.P(2, 0), core.P(5, 0)])
    assert hull == [core.P(0, 0), core.P(5, 0)]
    assert core.polygon_half_perimeter([core.P(0, 0), core.P(2, 0), core.P(5, 0)]) == 5
    assert core.support_fourier([core.P(0, 0), core.P(2, 0), core.P(5, 0)], 3, "cos") == 0
    assert core.support_integral_zero([core.P(0, 0), core.P(2, 0), core.P(5, 0)]) == 10
    # singleton
    assert core.polygon_half_perimeter([core.P(1, 1)]) == 0
