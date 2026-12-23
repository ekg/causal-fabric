"""Tests for Round-16 Stage-A lane A1 (``tensor_foundations``).

Covers manifest/schema/claims, deterministic recomputation, exact planar
mean-width identities, normal-form/tripod/calibration algebra, exact tensors and
spectral-point sanity, GF(2) matroid connectivity, arithmetic tensor geometry
and adelic examples, and the invariant/open-problem deliverable structure.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from functools import lru_cache
from pathlib import Path

from experiments.round16_tensor_foundations import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round16_tensor_foundations"
CLAIMS_HEADER = [
    "id",
    "claim",
    "status",
    "evidence",
    "source",
    "assumptions",
    "strongest_objection",
    "owner",
    "round",
]
ALLOWED_STATUSES = {
    "proved",
    "independently reproduced",
    "numerically supported",
    "conjectural",
    "refuted",
}
OWNED_FILES = {
    "experiments/round16_tensor_foundations/__init__.py",
    "experiments/round16_tensor_foundations/core.py",
    "experiments/round16_tensor_foundations/run_all.py",
    "experiments/round16_tensor_foundations/notes.md",
    "experiments/round16_tensor_foundations/claims.tsv",
    "tests/test_round16_tensor_foundations.py",
}


@lru_cache(maxsize=None)
def _results() -> dict:
    return json.loads((LANE / "data/results.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _manifest() -> dict:
    return json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _claims() -> list:
    with (LANE / "claims.tsv").open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        assert reader.fieldnames == CLAIMS_HEADER
        rows = list(reader)
    for row in rows:
        assert len(row) == 9
    return rows


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _has_float(obj) -> bool:
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


# ---------------------------------------------------------------------------
# Manifest, schema, claims, determinism, import hygiene
# ---------------------------------------------------------------------------


def test_manifest_schema_and_hashes():
    manifest = _manifest()
    assert manifest["lane"] == "round16_tensor_foundations"
    assert manifest["owner"] == "round16-tensor-foundations"
    assert manifest["round"] == 16
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round16_tensor_foundations.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round16_tensor_foundations.py"
    results_path = LANE / "data/results.json"
    assert manifest["results_sha256"] == _sha256(results_path)
    assert manifest["results_bytes"] == results_path.stat().st_size
    assert manifest["missing_source_files"] == []
    assert OWNED_FILES <= set(manifest["source_sha256"])
    for rel, digest in manifest["source_sha256"].items():
        assert digest is not None, rel
        path = ROOT / rel
        assert path.exists(), rel
        assert _sha256(path) == digest, rel
    assert manifest["check_failures"] == 0
    assert manifest["check_count"] == 31
    assert manifest["claim_count"] == 17
    assert manifest["invariant_count"] == 12
    assert manifest["proof_gap_count"] == 12
    assert manifest["open_problem_count"] == 18
    assert manifest["parameters"]["open_problems"] == 18


def test_results_schema_and_no_float():
    results = _results()
    assert results["lane"] == "round16_tensor_foundations"
    assert results["owner"] == "round16-tensor-foundations"
    assert results["round"] == 16
    assert results["evidence_type"]
    assert results["checks"]["total"] == len(results["checks"]["items"]) == 31
    assert results["checks"]["failed"] == 0
    assert results["checks"]["failed_names"] == []
    assert all(item["passed"] for item in results["checks"]["items"])
    assert not _has_float(results)
    assert run_all.canonical_json(results) == json.dumps(
        results, sort_keys=True, separators=(",", ":")
    )
    # Required exact values should be present as strings/ints, not floats.
    assert results["sections"]["pricing_and_normal_forms"]["tripod"]["D_star_111"] == "8/3"
    assert results["sections"]["arithmetic_and_adelic_checks"]["first_separating_d_strict_price"] == 25


def test_claims_schema_and_content():
    rows = _claims()
    assert 12 <= len(rows) <= 18
    assert len(rows) == 17
    ids = [r["id"] for r in rows]
    assert len(set(ids)) == len(ids)
    assert ids == [f"FOUND-{i:02d}" for i in range(1, 18)]
    for r in rows:
        assert r["owner"] == "round16-tensor-foundations"
        assert r["round"] == "16"
        assert r["status"] in ALLOWED_STATUSES, r["id"]
        for key in ("claim", "evidence", "source", "assumptions", "strongest_objection"):
            assert r[key].strip(), (r["id"], key)
    by_id = {r["id"]: r for r in rows}
    assert by_id["FOUND-03"]["status"] == "proved"
    assert by_id["FOUND-07"]["status"] == "conjectural"
    assert by_id["FOUND-12"]["status"] == "refuted"
    lowered = (LANE / "claims.tsv").read_text(encoding="utf-8").lower()
    assert "no new positive" in lowered or "not proved" in lowered or "not a new" in lowered


def test_deterministic_recomputation_matches_committed_results():
    assert run_all.build_results() == _results()


def test_no_sibling_lane_imports():
    allowed = {
        "__future__",
        "ast",
        "csv",
        "dataclasses",
        "fractions",
        "functools",
        "hashlib",
        "itertools",
        "json",
        "math",
        "pathlib",
        "typing",
    }
    for rel in (
        "experiments/round16_tensor_foundations/core.py",
        "experiments/round16_tensor_foundations/run_all.py",
        "tests/test_round16_tensor_foundations.py",
    ):
        tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".")[0]
                    assert root in allowed or alias.name.startswith("experiments.round16_tensor_foundations"), (rel, alias.name)
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                if node.level == 0:
                    root = mod.split(".")[0]
                    assert root in allowed or mod.startswith("experiments.round16_tensor_foundations"), (rel, mod)


def test_source_provenance_records_hashes():
    prov = _results()["source_provenance"]["primary_fetched_documents"]
    assert len(prov) >= 15
    for label, meta in prov.items():
        assert meta["url"].startswith("https://raw.githubusercontent.com/openai/math/"), label
        assert len(meta["sha256"]) == 64
        int(meta["sha256"], 16)


# ---------------------------------------------------------------------------
# Exact core checks
# ---------------------------------------------------------------------------


def test_planar_mean_width_exact_checks():
    r = core.planar_mean_width_checks()
    assert r["all_polygon_mean_width_identities"]
    assert r["breakpoint_antiderivative_identity"]
    assert r["translation_invariance"]
    assert r["dilation_equivariance"]
    assert r["monotonicity_under_inclusion"]
    assert r["submodularity_intersecting"]
    assert r["unit_equilateral_triangle_mean_width_exact"] == "3/2"
    assert r["values"]["3_4_5_half_perimeter"] == "6"
    # exact segment value and a negative-edge vector are the same radical sum
    assert core.planar_half_perimeter([(0, 0), (3, 0)])[0] == core.SurdSum.rational(3)
    a = core.projection_abs_integral(3, 4)
    b = core.projection_abs_integral(-3, 4)
    assert a == b == core.SurdSum.rational(10)


def test_pricing_normal_form_and_tripod_checks():
    r = core.pricing_checks()
    assert r["euclidean_identity_all"]
    assert r["general_price_s_form_all"]
    assert r["calibration_all_expected"]
    assert r["null_direction"]["matches"]
    assert r["null_direction"]["tripod_price_change"] == "2/3"
    assert r["tripod"]["D_star_111"] == "8/3"
    assert r["tripod"]["defect_111"] == "1/3"
    assert r["tripod"]["all_identities"]
    assert r["tripod"]["D_star_homogeneous"]
    assert r["tripod"]["contact_ratio_6_over_8_3"] == "9/4"
    assert r["calibration"]["1"]["rule90_tripod"] == "16/3"
    assert r["calibration"]["1"]["rule102_tripod"] == "6"
    assert r["calibration"]["1"]["rule90_euclidean_side2"] == "6"
    assert r["calibration"]["1"]["rule102_euclidean_side2"] == "6"
    assert r["calibration"]["2"]["rule102_normalized_by_8_3"] == "9/2"
    assert r["rounding"]["1"]["min_diagonal_values"] == 5
    assert r["rounding"]["1"]["min_pow2_bits"] == 3


def test_tensor_normal_forms_and_spectral_axioms():
    r = core.tensor_checks()
    assert r["strassen"]["rank7_decomposition_matches_matmul2"]
    assert r["strassen"]["diag4_decomposition_matches"]
    assert r["strassen"]["matmul2_flattening_ranks"] == [4, 4, 4]
    assert r["strassen"]["diag4_flattening_ranks"] == [4, 4, 4]
    assert r["rule_normal_forms"]["rule102_maps_to_matmul2"]
    assert r["rule_normal_forms"]["rule90_maps_to_4_diag4"]
    assert r["rule_normal_forms"]["rule90_all_flat_quarter"]
    assert r["rule_normal_forms"]["rule102_all_flat_quarter"]
    assert r["restriction_and_prices"]["pair_tensor_to_ghz_exact"]
    assert r["restriction_and_prices"]["ghz_to_epr_exact"]
    assert r["restriction_and_prices"]["flattening_rank_monotone"]
    assert r["restriction_and_prices"]["price_monotonicity_explicit_restrictions"]
    assert r["all_spectral_point_axioms"]


def test_matroid_connectivity_identity():
    r = core.matroid_flattening_checks()
    assert r["all_identity_checks"]
    assert r["cuts_tested"] == 60
    assert set(r["cases"]) == {
        "n4_k2_code",
        "n5_k2_code",
        "n6_k3_code",
        "graph_code_n4_F_2x2",
    }
    assert all(c["all_ok"] for c in r["cases"].values())


def test_arithmetic_tensor_geometry_and_adelic_examples():
    r = core.arithmetic_checks()
    assert r["unit_equilateral_half_perimeter"] == "3/2"
    assert r["all_cut_ranks_equal_d"]
    assert r["little_cw_decomposition_terms_match"]
    assert r["first_separating_d_strict_price"] == 25
    results = _results()
    note = results["proof_gap_register"]
    g10 = next(g for g in note if g["id"] == "G10")
    assert "wire-upper-bound comparison inequality threshold d=25" in g10["label"]
    assert "actual tensor-price threshold open" in g10["label"]
    assert "2<=d<=24" in g10["consequence"] and "d=3" in g10["consequence"]
    assert r["price_comparison"]["24"]["P_U_strictly_below_w_Y"] is False
    assert r["price_comparison"]["25"]["P_U_strictly_below_w_Y"] is True
    assert r["price_comparison"]["25"]["27_times_(d-1)^2"] == 15552
    assert r["price_comparison"]["25"]["d^3"] == 15625
    assert r["product_formula_all_zero"]
    assert r["local_diag_loss_all_match"]
    # Product formula formal coefficients are exact opposites.
    for name, val in r["product_formula_examples"].items():
        for p, c in val["finite_log_coefficients"].items():
            assert val["archimedean_log_coefficients"][p] == str(-core.Fraction(c))
    assert r["local_diag_loss_examples"]["p=2,m=1,lam=1"]["H_over_P_loss_inside_log"] == "4/3"


def test_invariant_gap_and_open_problem_deliverable():
    results = _results()
    inv = results["invariant_inventory"]
    gaps = results["proof_gap_register"]
    probs = results["open_problems"]
    assert len(inv) == 12
    assert len(gaps) == 12
    assert 10 <= len(probs) <= 20
    assert len(probs) == 18
    assert [p["id"] for p in probs] == [f"P{i}" for i in range(1, 19)]
    assert [p["priority"] for p in probs] == list(range(1, 19))
    for inv_row in inv:
        for key in ("name", "object", "properties", "depends_on", "limitations"):
            assert inv_row[key].strip()
    for gap in gaps:
        for key in ("id", "gap", "consequence", "label"):
            assert gap[key].strip()
    for prob in probs:
        for key in ("title", "question", "why_difficult", "progress", "first_experiment"):
            assert prob[key].strip()
    assert "constructive" in probs[0]["title"].lower() or "computable" in probs[0]["title"].lower()


def test_bounded_scope_and_no_overclaim():
    results = _results()
    scope = results["bounded_scope"].lower()
    assert "stage-a" in scope
    assert "no new positive discovery" in scope
    assert "conditional" in scope
    # Check notes/claims do not promote 9/4 to an unconditional theorem.
    notes = (LANE / "notes.md").read_text(encoding="utf-8").lower()
    assert "unverified" in notes
    assert "conditional" in notes
    assert "not prove" in notes or "does not" in notes or "unformalized" in notes
    # Corrected d=25 qualification and higher-dimensional difference-body obstruction.
    assert "actual tensor-price separation threshold" in notes
    assert "cuboctahedron" in notes
    assert "not a zonotope" in notes
    assert "planar proof is not claimed to extend" in notes
    claims = (LANE / "claims.tsv").read_text(encoding="utf-8")
    assert "actual tensor-price separation threshold" in claims
