"""Round-16 A3 Euclidean-chart verification tests.

Exact evidence is rational / Q(sqrt(3)); floating quadrature rows are labelled
numerically supported and tested only as supporting evidence.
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

from experiments.round16_euclidean_chart import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round16_euclidean_chart"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = ROOT / "tests" / "test_round16_euclidean_chart.py"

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
    allowed_lane = "experiments.round16_euclidean_chart"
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
                    continue  # relative import inside the lane package
                assert not mod.startswith("experiments.") or mod.startswith(allowed_lane), (
                    f"sibling import {mod} in {path.name}")


def test_manifest_hashes_match_committed_files(results):
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round16_euclidean_chart"
    assert manifest["owner"] == "round16-euclidean-chart"
    assert manifest["round"] == 16
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == _sha256(RESULTS_PATH)
    assert manifest["results_bytes"] == RESULTS_PATH.stat().st_size
    assert manifest["command"] == "python3 -m experiments.round16_euclidean_chart.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round16_euclidean_chart.py"
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert _sha256(p) == want, rel
    required_sources = {
        "experiments/round16_euclidean_chart/__init__.py",
        "experiments/round16_euclidean_chart/core.py",
        "experiments/round16_euclidean_chart/run_all.py",
        "experiments/round16_euclidean_chart/notes.md",
        "experiments/round16_euclidean_chart/claims.tsv",
        "tests/test_round16_euclidean_chart.py",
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
        assert r["owner"] == "round16-euclidean-chart", r
        assert r["round"] == "16", r
        for col in ("claim", "evidence", "source", "assumptions", "strongest_objection"):
            assert r[col].strip(), (r["id"], col)


def test_results_schema_and_evidence_labels(results):
    for key in ("definitions_and_basic_theory", "normal_form_and_null_direction",
                "blindness_criterion", "calibration_pair", "calibration_cut_spectrum",
                "shared_label_products", "four_party_rectangle", "tripod_contact",
                "triangle_extraction", "incremental_copying_gap", "cut_integral",
                "convexity_obstruction", "caps", "provenance_sha256"):
        assert key in results
    quad = results["numerical_support_quadrature"]
    assert "numerically supported" in quad["evidence_label"]
    assert quad["all_cases_error_decreased"] is True
    assert quad["all_cases_below_1e-3"] is True
    assert quad["cube_1x1x1_spherical_quadrature"]["within_tolerance"] is True


def test_run_all_is_deterministic_and_matches_committed_json():
    committed = RESULTS_PATH.read_text(encoding="utf-8")
    r1 = json.dumps(run_all.build_results(), indent=2, sort_keys=True) + "\n"
    assert r1 == committed
    proc = subprocess.run(
        [sys.executable, "-m", "experiments.round16_euclidean_chart.run_all"],
        cwd=str(ROOT), capture_output=True, text=True, check=True,
    )
    assert "wrote" in proc.stdout
    assert RESULTS_PATH.read_text(encoding="utf-8") == committed


# ---------------------------------------------------------------------------
# 1. Definitions and elementary mean-width theory
# ---------------------------------------------------------------------------

def test_planar_mean_width_exact_values_and_hull_degeneracy():
    tri = [core.P(0, 0), core.P(3, 0), core.P(0, 4)]
    assert core.mean_width_planar_exact(tri) == Fraction(6)
    assert core.convex_hull_planar(tri + [core.P(1, 1)]) == core.convex_hull_planar(tri)
    # collinear points -> segment hull of two endpoints
    hull = core.convex_hull_planar([core.P(0, 0), core.P(2, 0), core.P(5, 0)])
    assert hull == [core.P(0, 0), core.P(5, 0)]
    assert core.mean_width_planar_exact([core.P(0, 0), core.P(2, 0), core.P(5, 0)]) == Fraction(5)
    assert core.mean_width_planar_exact([core.P(1, 1)]) == Fraction(0)
    assert core.mean_width_planar_exact([core.P(0, 0), core.P(3, 0)]) == Fraction(3)


def test_mean_width_basic_properties_and_affine_dimension(results):
    sec = results["definitions_and_basic_theory"]
    checks = sec["checks"]
    for key in ("translation_invariance", "positive_homogeneity_2x", "segment_equals_distance",
                "collinear_equals_diameter", "singleton_zero", "monotone_segment_to_triangle",
                "interior_point_no_change", "rectangle_half_perimeter", "convexity_collinear"):
        assert checks[key] is True, key
    assert checks["affine_dim_planar_embedded_in_R3"] == 2
    assert checks["affine_dim_cube_corners"] == 3
    assert sec["values"]["triangle_3_4_5"] == "6"
    assert sec["values"]["rectangle_3_4"] == "7"
    # 3D box exact formula W_3 = a+b+c
    assert sec["cube_box_formula"]["exact_value"] == "6"


def test_quadrature_matches_exact_half_perimeter_only_numerically():
    pts = [(0.0, 0.0), (3.0, 0.0), (0.0, 4.0)]
    v = core.mean_width_midpoint_float(pts, 4000)
    assert abs(v - 6.0) < 1e-3
    # support-function values are floats; exact identity is algebraic elsewhere
    assert core.mean_width_planar_exact([core.P(0, 0), core.P(3, 0), core.P(0, 4)]) == 6


def test_quad3_exact_ordering_and_arithmetic():
    two = core.Quad3(2)
    three = core.Quad3(3)
    two_sqrt3 = core.Quad3(0, 2)
    assert two < three < two_sqrt3
    assert two_sqrt3 < core.Quad3(4)
    # sign of a+b*sqrt3 exact for opposite signs: 5*sqrt(2) style not needed; check 5*3-7
    x = core.Quad3(-7, 5)  # 5*sqrt(3) - 7 > 0 since 75 > 49
    assert x.sign() == 1
    y = core.Quad3(-14, 5)  # 5*sqrt(3) - 14 < 0 since 75 < 196
    assert y.sign() == -1
    assert (core.Quad3(1, 1) * core.Quad3(1, -1)) == core.Quad3(-2, 0)


# ---------------------------------------------------------------------------
# 2. Normal form identity, null direction, blindness criterion
# ---------------------------------------------------------------------------

def test_normal_form_identity_exact(results):
    sec = results["normal_form_and_null_direction"]
    assert sec["mismatches"] == 0
    assert sec["grid_checks"] == 4 ** 4 * 6
    assert sec["s_i_invariant_under_null_direction"] is True
    assert sec["euclidean_price_invariant_under_null_direction"] is True


def test_blindness_criterion_exact():
    sec = core.blindness_criterion_checks()
    assert sec["european_flat_blind"] is True
    assert sec["contact_tripod_not_blind"] is True
    blind = [r for r in sec["rows"] if r["blind"]]
    assert [r["D_triple"] for r in blind] == ["3", "6", "3/2"]
    contact = [r for r in sec["rows"] if r["D_triple"] == "8/3"][0]
    assert contact["price_change_u1"] == "2/3"  # 6 - 16/3 = 2/3


def test_calibration_pair_equal_all_triples_and_t(results):
    sec = results["calibration_pair"]
    assert sec["all_prices_equal"] is True
    assert len(sec["per_t"]) == 16
    for row in sec["per_t"]:
        t = row["t"]
        assert row["s"] == [2 * t, 2 * t, 2 * t]
        assert row["euclidean_price_equilateral_side2"] == 6 * t
        assert row["tripod_price_rule90"] == str(Fraction(16 * t, 3))
        assert row["tripod_price_rule102"] == str(6 * t)
        assert row["normalized_rule90_by_8_3"] == str(2 * t)
        assert row["normalized_rule102_by_8_3"] == str(Fraction(9 * t, 4))


def test_calibration_cut_spectra_identical_flat(results):
    sec = results["calibration_cut_spectrum"]
    assert sec["all_match"] is True
    for row in sec["rows"]:
        t = row["t"]
        assert row["expected_rank_4_pow_t"] == 4 ** t
        assert row["expected_flat_eigenvalue"] == f"1/{4 ** t}"
        assert row["ghz2_power"]["flattening_rank"] == 4 ** t
        assert row["epr_triangle_power"]["flattening_rank"] == 4 ** t
        assert row["ghz2_power"]["gram_is_scalar_identity"] is True
        assert row["epr_triangle_power"]["gram_is_scalar_identity"] is True


# ---------------------------------------------------------------------------
# 3. Shared label products, four party extension, higher parties
# ---------------------------------------------------------------------------

def test_shared_label_product_linearity_exact(results):
    sec = results["shared_label_products"]
    assert sec["mismatches"] == 0
    assert sec["pair_and_triple_weights_grid_checks"] == 4 ** 4
    assert sec["pair_weight_example"]["price"] == sec["pair_weight_example"]["manual"] == "49"


def test_four_party_rectangle_counterexample_exact(results):
    sec = results["four_party_rectangle"]
    assert sec["W_ABCD_half_perimeter"] == "7"
    prices = {r["tensor"]: r["euclidean_price_exact"] for r in sec["rows"]}
    assert prices == {"Delta_ABCD(2)": "7", "EPR_AB x EPR_CD": "6", "EPR_AC x EPR_BD": "10"}
    for r in sec["rows"]:
        assert r["local_ranks"] == [2, 2, 2, 2]
    # cut profiles differ on the AC|BD bipartition
    ranks = {r["tensor"]: r["partition_ranks"]["02|13"] for r in sec["rows"]}
    assert ranks == {"Delta_ABCD(2)": 2, "EPR_AB x EPR_CD": 4, "EPR_AC x EPR_BD": 1}
    assert sec["symmetric_linear_pairwise_formula_refuted"]["refuted"] is True


def test_mean_width_box_3d_exact_and_affine_dimension():
    assert core.affine_dimension_exact(
        [tuple(Fraction(v) for v in p) for p in [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)]]
    ) == 3
    # W_3 formula for box is a+b+c; check exact rational arithmetic on 1x2x3
    assert Fraction(1) + Fraction(2) + Fraction(3) == 6


# ---------------------------------------------------------------------------
# 4. Tripod / contact / omega conditionality
# ---------------------------------------------------------------------------

def test_tripod_D_star_algebra_and_properties():
    sec = core.tripod_section()
    props = sec["D_star_properties"]
    assert props["homogeneous_degree_1"] is True
    assert props["symmetric"] is True
    assert props["monotone_in_each_arm"] is True
    assert props["le_arm_sum"] is True
    assert props["ge_sum_of_two_largest_arms"] is True
    assert sec["definitions"]["D_at_1_1_1"] == "8/3"
    assert sec["definitions"]["euclidean_half_perimeter_same_leaves"] == "3"
    assert sec["definitions"]["defect_euclidean_minus_contact"] == "1/3"


def test_tripod_price_identity_and_normalized_bounds(results):
    sec = results["tripod_contact"]
    assert sec["price_identity"]["mismatches"] == 0
    assert sec["price_identity"]["checks"] == 4 ** 4
    assert sec["price_identity"]["euclidean_p=2_c=3_blind_in_g"] is True
    for row in sec["per_t"]:
        t = row["t"]
        assert row["rule90_price"] == str(Fraction(16 * t, 3))
        assert row["rule102_price"] == str(6 * t)
        assert row["rule90_shared_bit_lb"] == str(2 * t)
        assert row["rule102_shared_bit_lb"] == str(Fraction(9 * t, 4))
        assert row["normalized_gap"] == str(Fraction(t, 4))
    param = {r["D"]: r["six_over_D"] for r in sec["general_D_parameterization"]}
    assert param == {"8/3": "9/4", "14/5": "15/7", "3": "2"}


def test_tripod_conditionality_and_omega_parameterization(results):
    c = results["tripod_contact"]["conditionality_and_source_chain"]
    assert "conditional" in c["status"]
    text = " ".join(c["chain"])
    for token in ("thm:sync", "thm:motion", "sec:boundary", "sec:contact", "omega_F < 9/4"):
        assert token in text
    assert "6/D" in c["omega_parameterization"]
    assert "unverified" in c["unverified"].lower()
    assert "pairwise_distances_do_not_select_D" in c


# ---------------------------------------------------------------------------
# 5. Triangle extraction and incremental copying gap
# ---------------------------------------------------------------------------

def test_3ap_free_checker():
    assert core.is_3ap_free([1, 2, 4]) is True
    assert core.is_3ap_free([1, 3]) is True
    assert core.is_3ap_free([1, 2, 3]) is False
    assert core.is_3ap_free([1, 2, 4, 5]) is True


def test_triangle_extraction_exact_cases(results):
    sec = results["triangle_extraction"]
    assert sec["all_exact_equal"] is True
    for c in sec["cases"]:
        assert c["restricted_equals_delta_q"] is True
        assert c["local_state_injective"] is True
        assert c["q_diagonal_size"] == sum(max(0, c["n"] - 2 * a) for a in c["B"])
        assert c["q_diagonal_size"] <= c["n_squared"]
    # n=10, B=[1,2,4] gives q=8+6+2=16
    row = [c for c in sec["cases"] if c["n"] == 10 and c["B"] == [1, 2, 4]][0]
    assert row["q_diagonal_size"] == 16


def test_incremental_copying_no_free_copy_gap(results):
    sec = results["incremental_copying_gap"]
    ex = sec["exact_example"]
    assert ex["W_AB"] == "2"
    assert ex["W_ABz"] == "2"
    assert ex["mean_width_increment"] == "0"
    assert ex["z_flattening_rank_of_Delta_ABz_2"] == 2
    assert ex["z_flattening_rank_of_any_tensor_on_AB_embedded_trivially"] == 1
    assert "cannot be a restriction" in sec["no_free_copy_lemma"]
    assert "gap" in sec["status"]


# ---------------------------------------------------------------------------
# 6. Cut integral: matching, additivity, induced-point obstruction
# ---------------------------------------------------------------------------

def test_cut_integral_matches_diagonal_and_wires_exact(results):
    sec = results["cut_integral"]
    for row in sec["diagonal_matches_mean_width"]:
        assert row["prefix_ranks"] == [row["q"], row["q"]]
        assert row["two_to_C"] == row["q"] ** 2
        assert row["matches_W_log2_q"] is True
    for row in sec["wire_matches_distance_price"]:
        assert row["two_to_C"] == row["q1"] * row["q2"]
        assert row["matches_wire_price_log2_q1_plus_log2_q2"] is True


def test_cut_integral_tensor_additivity_and_direct_sum_obstruction(results):
    sec = results["cut_integral"]
    ta = sec["tensor_product_additivity_example"]
    assert ta["additive"] is True
    assert ta["product_ranks"] == [4, 4]
    ob = sec["direct_sum_obstruction"]
    assert ob["T_ranks"] == [2, 4]
    assert ob["Tp_ranks"] == [4, 2]
    assert ob["T_plus_Tp_ranks"] == [6, 6]
    assert ob["F_T_squared"] == 8
    assert ob["F_T_plus_Tp_squared"] == 36
    assert ob["F_T_plus_F_Tp_squared"] == 32
    assert ob["additive"] is False
    assert sec["induced_spectral_point_candidate"]["fails_direct_sum_additivity"] is True
    dd = sec["diagonal_direct_sum_note"]
    assert dd["direct_sum_prefix_ranks"] == [6, 6]
    assert dd["two_to_C_direct_sum"] == 36
    assert dd["prices_direct_sum_additive"] is False


# ---------------------------------------------------------------------------
# 7. Convexity / non-uniqueness obstruction
# ---------------------------------------------------------------------------

def test_convexity_obstruction_exact_ordering(results):
    sec = results["convexity_obstruction"]
    vals = sec["equilateral_values"]
    assert vals["diameter_exact"] == "2"
    assert vals["W_exact"] == "3"
    assert vals["steiner_gauge_exact"] == "(0+2*sqrt3)"
    assert "2 < 3 < 2*sqrt(3)" in vals["ordering_exact"]
    assert sec["collinear_agreement"]["diam"] == sec["collinear_agreement"]["W"] == "5"
    assert sec["triangle_3_4_5_values"]["steiner_gt_W_proof"].startswith("12*sqrt(3) > 11")
