"""Tests for Round-16 lane A4 (``arithmetic-geom``).

Covers manifest/schema/claims, deterministic recomputation, exact
product formulas, Smith-normal-form adelic matrix case, planar mean width and
Coppersmith-Winograd cut-rank example, group-averaging identity, Theorem 6.1
denominator example, divisibility bound, place-dependent tensor rank of
quadratic multiplication tensors, the exhaustive ECA flattening SNF atlas,
additive-CA Laurent formalism, and the mixed-model no-application result.
"""

from __future__ import annotations

import ast
import hashlib
import json
from functools import lru_cache
from pathlib import Path

from experiments.round16_arithmetic_geom import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round16_arithmetic_geom"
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
EXPECTED_SOURCE_KEYS = {
    "experiments/round16_arithmetic_geom/__init__.py",
    "experiments/round16_arithmetic_geom/core.py",
    "experiments/round16_arithmetic_geom/run_all.py",
    "experiments/round16_arithmetic_geom/notes.md",
    "experiments/round16_arithmetic_geom/claims.tsv",
    "tests/test_round16_arithmetic_geom.py",
}


@lru_cache(maxsize=None)
def _results() -> dict:
    return json.loads((LANE / "data/results.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _manifest() -> dict:
    return json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _claims() -> list:
    lines = (LANE / "claims.tsv").read_text(encoding="utf-8").strip().split("\n")
    assert lines[0].split("\t") == CLAIMS_HEADER
    rows = []
    for line in lines[1:]:
        cells = line.split("\t")
        assert len(cells) == 9, line
        rows.append(dict(zip(CLAIMS_HEADER, cells)))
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
# Manifest, schema, claims, determinism
# ---------------------------------------------------------------------------


def test_manifest_schema_and_source_hashes():
    manifest = _manifest()
    assert manifest["lane"] == "round16_arithmetic_geom"
    assert manifest["owner"] == "round16-arithmetic-geom"
    assert manifest["round"] == 16
    assert manifest["stage"] == "A"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round16_arithmetic_geom.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round16_arithmetic_geom.py"
    raw = (LANE / "data/results.json").read_bytes()
    assert manifest["results_sha256"] == hashlib.sha256(raw).hexdigest()
    assert manifest["results_bytes"] == len(raw)
    assert manifest["missing_source_files"] == []
    assert set(manifest["source_sha256"]) == EXPECTED_SOURCE_KEYS
    for rel, digest in manifest["source_sha256"].items():
        assert digest == _sha256(ROOT / rel), rel
    assert manifest["check_failures"] == 0
    assert manifest["check_count"] == _results()["check_count"]
    assert 10 <= manifest["claim_count"] <= 15
    assert manifest["theorem_count"] >= 20


def test_results_schema_and_no_floats():
    results = _results()
    assert results["lane"] == "round16_arithmetic_geom"
    assert results["owner"] == "round16-arithmetic-geom"
    assert results["round"] == 16
    assert results["check_failures"] == 0
    assert results["check_count"] == len(results["checks"])
    assert not _has_float(results)
    required = {
        "primary_sources",
        "theorem_numbers",
        "product_formula_Q",
        "product_formula_Zi",
        "geometry",
        "coppersmith_winograd",
        "group_average_projection",
        "theorem61_rank_one_example",
        "divisibility_bound_example",
        "smith_adelic_matrices",
        "place_dependent_rank",
        "eca_snf_atlas",
        "eca_laurent",
        "function_field_product_formula",
        "negative_and_gap_summary",
    }
    assert required.issubset(results)


def test_claims_schema():
    rows = _claims()
    assert 10 <= len(rows) <= 15
    ids = [row["id"] for row in rows]
    assert len(ids) == len(set(ids))
    for row in rows:
        assert row["status"] in ALLOWED_STATUSES, row["status"]
        assert row["owner"] == "round16-arithmetic-geom"
        assert row["round"] == "16"
        assert not row["id"].startswith("R16-")
        assert row["claim"].strip()
        assert row["evidence"].strip()
        assert row["assumptions"].strip()
        assert row["strongest_objection"].strip()
    c07 = next(row for row in rows if row["id"] == "C07")
    assert "actual tensor-price separation threshold" in c07["claim"]
    assert "open" in c07["strongest_objection"]


def test_deterministic_recomputation_matches_committed_results():
    recomputed = core.build_results()
    assert run_all.serialize_results(recomputed) == (LANE / "data/results.json").read_text(
        encoding="utf-8"
    )
    assert recomputed["check_failures"] == 0


def test_source_hashes_and_lean_gaps_recorded():
    results = _results()
    ps = results["primary_sources"]
    assert ps["arithmetic_tensor_geometry"]["sha256"] == (
        "e2535996d9b9d318fd527f56fff8e0480a20027220c37a196bc02f98a44dee23"
    )
    assert ps["simultaneous_adelic_comparison"]["sha256"] == (
        "78ff160248ae96732f1a6a4c3867ff9fd77dc1ef1d1c607d367c2d4595332d98"
    )
    assert ps["adelic_comparison_hodge_antecedent"]["sha256"] == (
        "d64a5cd89ef50873c2619a3e85d5bc05fe3cc1f5b1ad7ab1a95e39b751949f9c"
    )
    assert "do not cover" in ps["lean_scope_382"]["note"]
    assert "does not cover the main results" in ps["lean_scope_385"]["note"]
    numbers = results["theorem_numbers"]
    assert "Theorem 1.1" in numbers["arithmetic_tensor_geometry"]
    assert "Theorem 16.7" in numbers["arithmetic_tensor_geometry"]
    assert "Theorem A.1" in numbers["arithmetic_tensor_geometry"]
    assert "Theorem 1.3" in numbers["simultaneous_adelic_comparison"]
    assert "Theorem 13.7" in numbers["simultaneous_adelic_comparison"]


def test_core_imports_are_stdlib_or_relative_only():
    tree = ast.parse((LANE / "core.py").read_text(encoding="utf-8"))
    allowed_top = {"__future__", "fractions", "functools", "itertools", "math", "typing"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                assert alias.name.split(".")[0] in allowed_top, alias.name
        elif isinstance(node, ast.ImportFrom):
            if node.level == 0:
                assert (node.module or "").split(".")[0] in allowed_top, node.module


# ---------------------------------------------------------------------------
# Exact conventions and foundational arithmetic
# ---------------------------------------------------------------------------


def test_eca_rule_convention_and_shifts():
    # f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1
    assert core.eca_rule(90, 0, 0, 0) == 0
    assert core.eca_rule(90, 1, 0, 0) == 1  # bit 4
    assert core.eca_rule(90, 0, 1, 0) == 0  # bit 2
    assert core.eca_rule(90, 0, 0, 1) == 1  # bit 1
    assert core.eca_rule(90, 1, 0, 1) == 0  # left XOR right = 0
    # Rule 90 is left XOR right on all 8 triples.
    for left in (0, 1):
        for center in (0, 1):
            for right in (0, 1):
                assert core.eca_rule(90, left, center, right) == (left ^ right)
    # Rule 102 is center XOR right; Rule 170 is right.
    for left in (0, 1):
        for center in (0, 1):
            for right in (0, 1):
                assert core.eca_rule(102, left, center, right) == (center ^ right)
                assert core.eca_rule(170, left, center, right) == right


def test_product_formulas_exact():
    results = _results()
    assert len(results["product_formula_Q"]) == 5
    assert all(row["identity"] for row in results["product_formula_Q"])
    assert len(results["product_formula_Zi"]) == 7
    assert all(row["squared_identity"] for row in results["product_formula_Zi"])
    # Inert place example: 3 in Z[i] has norm 9, f=2, v_v=1, p=3.
    inert = next(row for row in results["product_formula_Zi"] if row["x"] == [3, 0])
    assert len(inert["places"]) == 1 and inert["places"][0]["kind"] == "inert"
    assert inert["places"][0]["p"] == 3 and inert["places"][0]["f"] == 2
    assert inert["places"][0]["v_v"] == 1
    # Check the explicit split decomposition of 2+i in Z[i].
    z = next(row for row in results["product_formula_Zi"] if row["x"] == [2, 1])
    split = next(pl for pl in z["places"] if pl["kind"] == "split")
    assert split["p"] == 5
    assert sorted(split["v_P"]) == [0, 1]
    assert z["arch_sq"] == "5" and z["finite_sq_product"] == "1/5"
    assert z["total_sq"] == "1"
    assert all(row["identity"] for row in results["function_field_product_formula"]["examples"])


def test_snf_and_rank_drop_witness():
    witness = [[1, 1, 0], [1, 0, 1], [0, 1, 1]]
    assert core.snf_invariant_factors(witness) == [1, 1, 2]
    assert core.rank_rational(witness) == 3
    assert core.rank_mod_p(witness, 2) == 2
    for p in (3, 5, 7):
        assert core.rank_mod_p(witness, p) == 3
    # SNF factors divide in order and product equals |det| for square matrices.
    for matrix in ([[2, 4], [6, 8]], [[3, 1], [1, 3]], [[2, 0], [0, 4]]):
        factors = core.snf_invariant_factors(matrix)
        assert all(factors[i + 1] % factors[i] == 0 for i in range(len(factors) - 1))
        det = abs(core.determinant_rational(matrix))
        prod = 1
        for f in factors:
            prod *= f
        assert prod == det
        for p in (2, 3, 5, 7):
            assert core.rank_mod_p(matrix, p) == core.matrix_rank_from_snf(factors, p)


def test_smith_adelic_matrix_case():
    results = _results()
    smith = results["smith_adelic_matrices"]
    assert len(smith["rows"]) == 10
    for row in smith["rows"]:
        for item in row["lam_checks"]:
            assert item["inequality"] is True
            assert item["lam"] in (1, 2, 3, 4)
    # diag(1,p^m): losses increase with m and rank mod p stays 1.
    growth = smith["diag_1_pm_growth"]
    assert [g["rank_mod_p"] for g in growth] == [1, 1, 1, 1, 1]
    ratios = [core.Fraction(g["ratio_q_over_S_p"]) for g in growth]
    assert all(ratios[i] < ratios[i + 1] for i in range(len(ratios) - 1))
    # Scalar cases are the product formula equality case (no loss).
    assert all(item["equality"] for item in smith["scalar_equalities"])


def test_mean_width_and_cut_rank_example():
    results = _results()
    geometry = results["geometry"]
    assert geometry["segment_unit"]["delta"] == "1"
    assert geometry["collinear_0_1_2"]["delta"] == "2"
    assert geometry["right_triangle_3_4_5"]["delta"] == "6"
    assert geometry["equilateral_unit_distances"]["delta"] == "3/2"
    cw = results["coppersmith_winograd"]
    assert cw["smallest_gap_positive_d"] == 25
    assert cw["upper_bound_certificate_inequality_first_d"] == 25
    assert cw["actual_price_threshold_status"] == "open"
    assert cw["certified_d_range"] == "d>=25"
    assert cw["separation_certificate"].startswith("wire_sum_upper_bound")
    assert "2<=d<=24" in cw["qualification"] and "d=3" in cw["qualification"]
    for row in cw["rows"]:
        d = row["d"]
        assert row["Y_cut_ranks"] == {c: d for c in "ABC"}
        assert row["U_cut_ranks"] == {c: d for c in "ABC"}
        assert row["U_sum_of_three_wires_dim"] == d - 1
        assert row["gap_positive_exact"] == (d >= 25)


def test_group_average_projection():
    avg = _results()["group_average_projection"]
    assert avg["d"] == 2
    assert avg["identity"] is True
    assert avg["group_size_per_support"] == 32
    assert avg["group_elements_total"] == 32


def test_theorem61_example():
    rows = _results()["theorem61_rank_one_example"]["rows"]
    assert [r["m"] for r in rows] == [1, 2, 3, 4]
    for row in rows:
        assert row["rank_A"] == 1
        assert row["diagonal_equals_identity"] is True
        assert row["below_diagonal_divisible_by_L"] is True
        assert row["above_diagonal_abs_at_most_1_over_L"] is True
        assert row["h_m"] == row["h_m_formula"]
        assert row["log2_2_plus_h_m_at_least_w_m"] is True


def test_divisibility_bound_example():
    item = _results()["divisibility_bound_example"]
    assert item["R"] == 1 and item["s"] == 2
    assert item["det_B"] == "2"
    assert item["lower_bound"] == "2"
    assert item["R0_det"] == "208"


# ---------------------------------------------------------------------------
# Place-dependent tensor rank
# ---------------------------------------------------------------------------


def test_place_dependent_tensor_rank():
    place = _results()["place_dependent_rank"]
    expected = {
        -1: {2: 3, 3: 3, 5: 2, 7: 3, 11: 3},
        2: {2: 3, 3: 3, 5: 3, 7: 2, 11: 3},
        3: {2: 3, 3: 3, 5: 3, 7: 3, 11: 2},
    }
    for row in place["rows"]:
        d = row["d"]
        # All three flattening ranks are 2 over every checked field.
        assert row["flattening_ranks"]["Q"] == [2, 2, 2]
        for p in (2, 3, 5, 7, 11):
            assert row["flattening_ranks"][f"F{p}"] == [2, 2, 2]
        assert row["karatsuba_rank3_ok"] is True
        assert row["Q_rank_upper_via_karatsuba"] == 3
        assert row["C_rank"] == 2
        for item in row["per_prime"]:
            assert item["exact_rank"] == expected[d][item["p"]]
            if item["exact_rank"] == 2:
                assert item["rank_at_most_two"] is True
                assert item["rank2_witness_ok"] is True
            else:
                assert item["rank_at_most_two"] is False
                assert item["rank2_witness_ok"] is None
            assert item["rank1_set_size"] == (item["p"] - 1) * (item["p"] + 1) ** 3


def test_quadratic_tensor_and_witness_helpers():
    for d in (-1, 2):
        t = core.quadratic_mult_tensor(d)
        assert core.tensor_equal(core.reconstruct_rank_terms(core.quadratic_karatsuba_terms(d)), t)
    assert core.verify_complex_rank2_witness(core.CheckLog()) is True


# ---------------------------------------------------------------------------
# ECA exact SNF atlas and Laurent formalism
# ---------------------------------------------------------------------------


def test_eca_snf_atlas():
    atlas = _results()["eca_snf_atlas"]
    batches = atlas["atlas"]
    assert [(b["ring_N"], b["steps"]) for b in batches] == [(3, 1), (3, 2), (3, 3), (4, 1)]
    for batch in batches:
        assert batch["rules"] == 256
        assert batch["non_unit_snf_count"] == 0
        assert batch["matrices_scanned"] == 256 * batch["cuts_per_rule"]
        assert sum(batch["rank_histogram"].values()) == batch["matrices_scanned"]
    assert batches[0]["matrices_scanned"] == 7936
    assert batches[3]["matrices_scanned"] == 32512
    party = atlas["party_cuts_N6_t2"]
    assert len(party) == 15
    for item in party:
        assert item["snf_all_one"] is True
        if item["rule"] == 110:
            assert item["rank_rank_Q"] == 14
        else:
            assert item["rank_rank_Q"] == 16


def test_eca_laurent_and_frobenius():
    laurent = _results()["eca_laurent"]
    assert all(item["matches"] for item in laurent["checks"])
    assert all(item["matches"] for item in laurent["frobenius"])
    assert laurent["z3_factorization"]["product"] == [1, 0, 0, 1]
    assert laurent["z3_factorization"]["gcd"] == [1]


def test_mixed_model_negative_result():
    results = _results()
    summary = results["negative_and_gap_summary"]
    assert "None found" in summary["place_dependent_flattening_rank_in_ECA"]
    assert "not instantiated" in summary["adelic_two_error_model_for_Boolean_CA"].lower()
    # Independent concrete check of the negative claim on one scan case.
    tensor = core.graph_tensor_ring(90, 3, 1)
    mat = core.flatten_graph_tensor(tensor, 6, 0b000011)
    diag = core.snf_invariant_factors(mat)
    assert diag == [1, 1, 1, 1]
    assert core.rank_rational(mat) == core.rank_mod_p(mat, 2) == 4
    # The witness shows a 0/1 matrix can drop rank mod 2, so the negative
    # scan result is not vacuous.
    witness = [[1, 1, 0], [1, 0, 1], [0, 1, 1]]
    assert core.rank_rational(witness) == 3
    assert core.rank_mod_p(witness, 2) == 2
