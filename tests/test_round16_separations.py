"""Round-16 B4 separations tests: exact rational certificates and schema.

All evidence is exact int/Fraction/rational planar geometry; no floating point
is used or expected.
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

from experiments.round16_separations import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round16_separations"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = ROOT / "tests" / "test_round16_separations.py"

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
    allowed_lane = "experiments.round16_separations"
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


def test_exact_code_contains_no_float_literals():
    for path in (LANE_DIR / "core.py", LANE_DIR / "run_all.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant):
                assert not isinstance(node.value, (float, complex)), (
                    f"floating/complex literal {node.value!r} in {path.name}")


def test_manifest_hashes_match_committed_files(results):
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round16_separations"
    assert manifest["owner"] == "round16-separations"
    assert manifest["round"] == 16
    assert manifest["stage"] == "B"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == _sha256(RESULTS_PATH)
    assert manifest["results_bytes"] == RESULTS_PATH.stat().st_size
    assert manifest["command"] == "python3 -m experiments.round16_separations.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round16_separations.py"
    assert manifest["check_count"] == results["check_count"]
    assert manifest["check_failures"] == 0
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert want, rel
        assert _sha256(p) == want, rel
    required_sources = {
        "experiments/round16_separations/__init__.py",
        "experiments/round16_separations/core.py",
        "experiments/round16_separations/run_all.py",
        "experiments/round16_separations/notes.md",
        "experiments/round16_separations/claims.tsv",
        "tests/test_round16_separations.py",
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
        assert r["owner"] == "round16-separations", r
        assert r["round"] == "16", r
        for col in ("claim", "evidence", "source", "assumptions", "strongest_objection"):
            assert r[col].strip(), (r["id"], col)


def test_results_schema_and_evidence_labels(results):
    for key in ("baseline_definitions", "cut_kernel", "cut_span_collapse",
                "w_family_separation", "normal_form_tripod", "null_pair_tensors",
                "tripod_family_table", "cut_determined_price", "algorithm",
                "parameters", "provenance_sha256", "checks",
                "check_count", "check_failures"):
        assert key in results
    assert results["check_failures"] == 0
    assert results["check_count"] == len(results["checks"]) >= 20
    conv = results["evidence_conventions"]
    assert conv["no_floating_point"] is True
    assert "exact" in conv["exact_arithmetic"]
    assert "conditional" in conv["source_conditionality"].lower()
    bd = results["baseline_definitions"]
    assert "fields" in bd and "hypotheses" in bd and "caps" in bd
    assert "conditional" in bd["fields"]["tripod_price"].lower()


def test_run_all_is_deterministic_and_matches_committed_json():
    committed = RESULTS_PATH.read_text(encoding="utf-8")
    r1 = run_all.serialize_results(run_all.build_results())
    assert r1 == committed
    proc = subprocess.run(
        [sys.executable, "-m", "experiments.round16_separations.run_all"],
        cwd=str(ROOT), capture_output=True, text=True, check=True,
    )
    assert "results_sha256" in proc.stdout
    assert RESULTS_PATH.read_text(encoding="utf-8") == committed


# ---------------------------------------------------------------------------
# Exact cut-incidence kernel and collapse certificates
# ---------------------------------------------------------------------------

def test_cut_kernel_exact_structure(results):
    rows = results["cut_kernel"]["rows"]
    expected = [
        (3, 4, 3, 3, 1, 1, 0),
        (4, 11, 7, 7, 4, 4, 0),
        (5, 26, 15, 15, 11, 10, 1),
        (6, 57, 31, 31, 26, 20, 6),
    ]
    for row, exp in zip(rows, expected):
        assert (row["n"], row["edges"], row["cuts"], row["cut_matrix_rank"],
                row["kernel_dim"], row["triple_relation_span_dim"],
                row["extra_kernel_dim"]) == exp


def test_extra_kernel_witnesses_and_non_identifiability(results):
    ew = results["cut_kernel"]["extra_witnesses"]
    w5 = ew["n5"]
    assert w5["extra_kernel_dim"] == 1
    assert w5["all_cut_counts_equal"] is True
    assert w5["cut_profile_mismatches"] == 0
    assert w5["W_dot_v"] == "0"
    assert w5["W_orthogonal"] is True
    assert w5["nonzero_entries"] == 16
    w = ew["n6"]
    assert w["extra_kernel_dim"] == 6
    assert w["all_cut_counts_equal"] is True
    assert w["cut_profile_mismatches"] == 0
    assert w["W_dot_v"] == "0"
    assert w["W_orthogonal"] is True
    assert w["not_in_triple_span"] is True
    assert w["nonzero_entries"] == 21
    assert w["vector_sum"] == 1


def test_cut_span_exact_solutions_and_price_equality(results):
    cs = results["cut_span_collapse"]
    assert cs["all_consistent"] is True
    assert cs["all_residual_zero"] is True
    assert cs["all_profile_prices_match"] is True
    assert cs["total_profile_price_mismatches"] == 0
    assert cs["total_profile_price_checks"] >= 2048 + 16 + 57 + 88
    by_name = {c["name"]: c for c in cs["configs"]}
    for name in ("triangle_3_4_5", "rectangle_3x4", "rectangle_3x4_center", "collinear_6"):
        c = by_name[name]
        assert c["consistent"] is True
        assert c["residual_zero"] is True
        assert c["particular_solution_nonnegative"] is True
        assert c["profile_price_mismatches"] == 0
    sep = by_name["rectangle_3x4"]["separable_support_solution"]
    assert sep["matches_mean_width"] is True
    assert sep["nonnegative"] is True
    assert sep["coefficients"] == ["1", "2", "0", "1", "1", "1", "1"]
    assert sep["zero_cuts"] == [[0, 2]]
    ug = by_name["collinear_6"]["unit_gap_prefix_solution"]
    assert ug["matches_mean_width"] is True
    assert ug["nonnegative"] is True
    assert sum(x != "0" for x in ug["coefficients"]) == 5


def test_cut_span_direct_exact_recheck():
    # Independent re-check of the collapse identity on the 3x4 rectangle.
    pts = core.config_rectangle_3x4()
    edges, cuts, M, w, sol = core.geometry_cut_coefficients(pts)
    assert sol is not None and all(x >= 0 for x in sol)
    a_sep = [Fraction(1), Fraction(2), Fraction(0), Fraction(1),
             Fraction(1), Fraction(1), Fraction(1)]
    assert all(
        sum(a_sep[u] * M[u][e] for u in range(len(cuts))) == w[e]
        for e in range(len(edges))
    )
    # W of the rectangle itself is 7, of all four sides/edges etc.
    assert core.mean_width_exact(pts, {0, 1, 2, 3}) == Fraction(7)


# ---------------------------------------------------------------------------
# W_d / diag_d family separation
# ---------------------------------------------------------------------------

def test_w_family_flattening_ranks_and_spectra(results):
    wf = results["w_family_separation"]
    assert wf["all_rank_profiles_equal_d"] is True
    for row in wf["rank_rows"]:
        assert row["diag_ranks"] == [row["d"]] * 3
        assert row["w_ranks"] == [row["d"]] * 3
    # Gram formula and spectra equality only at d=3.
    by_d = {r["d"]: r for r in wf["gram_rows"]}
    assert by_d[3]["spectra_equal"] is True
    for d in (2, 4, 5, 6):
        assert by_d[d]["spectra_equal"] is False
        assert by_d[d]["w_gram_matches_d_minus_1_then_twos"] is True
    assert by_d[4]["w_gram_diagonal"] == ["3", "2", "2", "2"]


def test_w_family_price_threshold_all_d_ge_25(results):
    wf = results["w_family_separation"]
    assert wf["strict_inequality_first_d"] == 25
    assert wf["upper_bound_certificate_inequality_first_d"] == 25
    assert wf["separation_certificate"] == "ordinary_sum_upper_bound"
    assert wf["certified_d_range"] == "d>=25"
    assert wf["actual_price_threshold_status"] == "open"
    assert "d=3" in wf["actual_price_threshold_open_range"]
    assert "NOT the actual tensor-price separation threshold" in wf["strict_inequality_meaning"]
    assert wf["strict_inequality_none_below_25"] is True
    assert wf["strict_inequality_all_25_to_max"] is True
    pm = wf["proof_monotonicity"]
    assert pm["g25"] == 73
    assert pm["g_diff_at_25"] == 628
    # Independent exact polynomial monotonicity proof check for d >= 25.
    assert 25 ** 3 > 27 * 24 ** 2
    for d in range(25, 80):
        assert d ** 3 > 27 * (d - 1) ** 2
        assert 3 * d * d - 51 * d + 28 > 0
    for d in range(2, 25):
        assert not (d ** 3 > 27 * (d - 1) ** 2)


def test_entropy_spectra_correction_exact(results):
    corr = results["w_family_separation"]["entropy_spectra_correction"]
    assert corr["factorization_checked_d_2_to_max"] is True
    assert corr["H_Y_strictly_gt_H_U_for_d_ge_2_except_d3"] is True
    assert corr["Y_d_spectrum"] == "(1/d repeated d times)"
    assert "1/3" in corr["U_d_spectrum"] and "2/(3(d-1))" in corr["U_d_spectrum"]
    assert corr["H_Y_d"] == "log2 d"
    assert corr["difference_sign_polynomial"] == "4 d^3 - 27 (d-1)^2 = (d-3)^2 (4d-3)"
    w2 = corr["d2_witness"]
    assert w2["U_2_spectrum"] == ["1/3", "2/3"]
    assert w2["Y_2_spectrum"] == ["1/2", "1/2"]
    assert w2["H_U_2_symbolic"] == "log2 3 - 2/3"
    assert w2["H_Y_2_symbolic"] == "1"
    assert "27 < 32" in w2["exact_inequality"]
    assert "SMALLER" in w2["direction"]
    # Independent exact check of the sign identity on 2..64.
    for d in range(2, 65):
        assert 4 * d ** 3 - 27 * (d - 1) ** 2 == (d - 3) ** 2 * (4 * d - 3)
        assert (4 * d ** 3 > 27 * (d - 1) ** 2) == (d != 3)
    # Check d=2 spectra recorded from Gram computations, and H(Y_2)>H(U_2) by 32>27.
    by_d = {r["d"]: r for r in results["w_family_separation"]["gram_rows"]}
    assert by_d[2]["diag_normalized_spectrum"] == ["1/2", "1/2"]
    assert by_d[2]["w_normalized_spectrum"] == ["1/3", "2/3"]
    assert 4 * 2 ** 3 > 27 * 1 ** 2


def test_w_family_tensor_powers_and_exact_inequalities(results):
    wf = results["w_family_separation"]
    for row in wf["power_rows"]:
        assert row["equal_d_power_t"] is True
        assert row["diag_ranks"] == [row["expected_rank"]] * 3
        assert row["w_ranks"] == [row["expected_rank"]] * 3
    for row in wf["d25_power_inequalities"]:
        t = row["t"]
        assert row["integer_ratio_gt_1"] is True
        assert (25 ** 3) ** t > (27 * 24 ** 2) ** t
        assert row["lhs"] == str((25 ** 3) ** t)


def test_w_family_exact_rank_bounds_and_gap_labels(results):
    wf = results["w_family_separation"]
    note = wf["exact_rank_bounds_note"]
    assert note["exact_rank_not_claimed_equal"] is True
    for row in wf["sample_exact_ratios"]:
        d = row["d"]
        assert Fraction(row["ratio_d3_over_27_dminus1_sq"]) == Fraction(d ** 3, 27 * (d - 1) ** 2)
        assert row["ratio_gt_1"] is True
    assert wf["sample_exact_ratios"][0]["d"] == 25


# ---------------------------------------------------------------------------
# Normal-form / tripod family
# ---------------------------------------------------------------------------

def test_normal_form_gram_and_null_direction_family(results):
    nf = results["normal_form_tripod"]
    assert nf["all_gram_formulas_ok"] is True
    assert nf["null_s_mismatches"] == 0
    assert nf["null_euclidean_mismatches"] == 0
    assert nf["null_tripod_delta_mismatches"] == 0
    assert nf["null_direction_cases"] == 384
    assert "2/3" in nf["tripod_delta_values"]
    # Independent spot check of counts (1,2,2,1), party A scalar = 2^{e_BC}.
    T = core.normal_form_tensor(1, 2, 2, 1)
    rkeys, G = core.party_gram(T, 0)
    assert len(rkeys) == 2 ** (1 + 2 + 1)
    assert all(G[i][j] == (Fraction(4) if i == j else Fraction(0))
               for i in range(len(G)) for j in range(len(G)))


def test_null_pair_tensor_spectra(results):
    npair = results["null_pair_tensors"]
    assert npair["all_spectra_equal_flat"] is True
    for smp in npair["samples"]:
        assert smp["ranks_equal"] is True
        assert smp["ranks_a"] == [4 ** smp["t"]] * 3
        assert smp["all_flat_and_equal"] is True


def test_tripod_family_table_and_conditionality(results):
    tf = results["tripod_family_table"]
    assert tf["t_max"] == 16
    assert tf["all_rank_profiles_equal"] is True
    assert tf["all_euclidean_prices_equal"] is True
    assert tf["all_tripod_gaps_2t_over_3"] is True
    assert "conditional" in tf["conditional"].lower()
    for row in tf["rows"]:
        t = row["t"]
        assert row["euclidean_price_rule90"] == str(6 * t)
        assert row["euclidean_price_rule102"] == str(6 * t)
        assert row["tripod_price_rule90"] == str(Fraction(16 * t, 3))
        assert row["tripod_price_rule102"] == str(6 * t)
        assert row["tripod_raw_gap"] == str(Fraction(2 * t, 3))
        assert row["tripod_normalized_rule90"] == str(2 * t)
        assert row["tripod_normalized_rule102"] == str(Fraction(9 * t, 4))
        assert row["tripod_normalized_gap"] == str(Fraction(t, 4))


def test_cut_determined_linear_price_characterization(results):
    cdet = results["cut_determined_price"]
    assert cdet["mismatches"] == 0
    for row in cdet["rows"]:
        p = Fraction(row["p"])
        c = Fraction(row["c"])
        assert row["cut_determined_iff_c_eq_3p_over_2"] == (c == Fraction(3 * p, 2))


# ---------------------------------------------------------------------------
# Constructive algorithms and baseline definitions
# ---------------------------------------------------------------------------

def test_algorithm_price_from_profile_and_separator_decision(results):
    al = results["algorithm"]
    assert al["binary_grid_all_match"] is True
    assert al["binary_grid_products_checked"] == 2048
    assert al["identical_product_difference"]["equal"] is True
    assert al["pair_vs_triple_decision"]["agree"] is True
    assert al["pair_vs_triple_decision"]["sign"] == -1
    assert al["pair_vs_triple_decision"]["direct_difference"] == "-3"
    coef = al["rectangle_coefficients"]["coefficients"]
    assert all(Fraction(x) >= 0 for x in coef)
    assert "O(E * n log n)" in al["complexity"]["direct_hypergraph_price"]
    assert "O(C)" in al["complexity"]["profile_price_evaluation"]


def test_algorithm_exact_separator_sign_independent():
    pts = core.config_rectangle_3x4()
    edges, cuts, M, w, sol = core.geometry_cut_coefficients(pts)
    assert sol is not None
    idx = {e: i for i, e in enumerate(edges)}
    m1 = [0] * len(edges)
    m2 = [0] * len(edges)
    m1[idx[frozenset({0, 1})]] = 2
    m2[idx[frozenset({0, 1, 2})]] = 1
    dec = core.separator_decision(pts, m1, m2)
    # 2*W(pair 01) - W(triple 012) = 2*3 - 6 = 0; use m1=3 for nonzero.
    assert dec["equal"] is True
    m1[idx[frozenset({0, 1})]] = 3
    dec2 = core.separator_decision(pts, m1, m2)
    assert dec2["agree"] is True
    assert dec2["direct_difference"] == "3"
    assert dec2["sign"] == 1


def test_baseline_definitions_and_limits(results):
    bd = results["baseline_definitions"]
    assert "GF(2)" in bd["fields"]["support_matroid"]
    assert "never conflated" in bd["fields"]["support_matroid"]
    assert "conditional" in bd["fields"]["tripod_price"].lower()
    assert "exact rank" in bd["fields"]["exact_border_asymptotic_rank"]
    assert "contraction" in bd["fields"]["treewidth_branchwidth_cutwidth"]
    caps = bd["caps"]
    assert caps["exact_cut_matrix_n_max"] == 6
    params = results["parameters"]["caps"]
    assert params["w_family_threshold_d_max"] == 64
    assert params["tripod_family_t_max"] == 16
