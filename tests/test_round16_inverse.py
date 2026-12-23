"""Round-16 B3 ``inverse`` lane tests.

All evidence is exact (GF(2), Fraction, integer Gram/hyperdeterminant).
Floating point is not used.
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

from experiments.round16_inverse import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round16_inverse"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = ROOT / "tests" / "test_round16_inverse.py"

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
    allowed_lane = "experiments.round16_inverse"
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
    assert manifest["lane"] == "round16_inverse"
    assert manifest["owner"] == "round16-inverse"
    assert manifest["round"] == 16
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == _sha256(RESULTS_PATH)
    assert manifest["results_bytes"] == RESULTS_PATH.stat().st_size
    assert manifest["command"] == "python3 -m experiments.round16_inverse.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round16_inverse.py"
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert _sha256(p) == want, rel
    required = {
        "experiments/round16_inverse/__init__.py",
        "experiments/round16_inverse/core.py",
        "experiments/round16_inverse/run_all.py",
        "experiments/round16_inverse/notes.md",
        "experiments/round16_inverse/claims.tsv",
        "tests/test_round16_inverse.py",
    }
    assert required <= set(manifest["source_sha256"])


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
        assert r["owner"] == "round16-inverse", r
        assert r["round"] == "16", r
        for col in ("claim", "evidence", "source", "assumptions", "strongest_objection"):
            assert r[col].strip(), (r["id"], col)


def test_results_schema_and_evidence_labels(results):
    for key in (
        "lane", "owner", "round", "evidence_conventions", "definitions",
        "flat_spectrum_and_connectivity", "gauge_invariance",
        "cut_rank_insufficiency", "boolean_matroid_reconstruction",
        "graph_reconstruction", "ca_boundary_geometry", "price_reconstruction",
        "identification_table", "obstructions_and_gaps", "caps",
        "provenance_sha256",
    ):
        assert key in results
    assert results["lane"] == "round16_inverse"
    assert results["owner"] == "round16-inverse"
    assert results["round"] == 16
    assert "exact" in results["evidence_conventions"]["exact_arithmetic"]
    assert results["provenance_sha256"]


def test_run_all_is_deterministic_and_matches_committed_json():
    committed = RESULTS_PATH.read_text(encoding="utf-8")
    r1 = json.dumps(run_all.build_results(), indent=2, sort_keys=True) + "\n"
    assert r1 == committed
    proc = subprocess.run(
        [sys.executable, "-m", "experiments.round16_inverse.run_all"],
        cwd=str(ROOT), capture_output=True, text=True, check=True,
    )
    assert "wrote" in proc.stdout
    assert RESULTS_PATH.read_text(encoding="utf-8") == committed


# ---------------------------------------------------------------------------
# Core mathematical tests (names referenced from claims.tsv)
# ---------------------------------------------------------------------------

def test_flat_spectrum_connectivity_identity(results):
    sec = results["flat_spectrum_and_connectivity"]
    assert sec["all_certificates_flat"] is True
    assert sec["num_certificates"] == len(sec["certificates"])
    # direct recomputation on the Rule 90 ring code (n=6)
    basis, N = core.ca_ring_code(3, 1, 90)
    n = 2 * N
    for U in core.canonical_bipartition_masks(n):
        lam = core.connectivity_lambda(basis, n, U)
        cert = core.support_code_cut_certificate(basis, n, U)
        assert cert["rank_over_Q"] == 1 << lam
        assert cert["expected_rank_2_lambda"] == 1 << lam
        assert cert["flat_certificate"] is True
        assert cert["flat_normalized_squared_singular_value"] == f"2^-{lam}"
        assert cert["flat_multiplicity"] == (1 << lam)
    # field separation: GF(2) generator rank k vs Q flattening rank 2^lambda
    assert len(basis) == 3  # k = 3 for N=3 ring
    U = 0b000001
    assert core.connectivity_lambda(basis, n, U) == 1
    assert core.support_code_cut_certificate(basis, n, U)["rank_over_Q"] == 2


def test_gauge_invariance_and_filter_spectrum(results):
    sec = results["gauge_invariance"]
    assert sec["ranks_preserved_by_invertible_filter"] is True
    assert sec["spectra_differ"] is True
    assert sec["spectra_unchanged_under_local_unitary"] is True
    assert sec["reduced_on_A_unnormalized_before"] == ["1/2", "1/2"]
    assert sec["reduced_on_A_unnormalized_after_filter"] == ["1/5", "4/5"]
    # direct recomputation
    ghz = {(0, 0, 0): 1, (1, 1, 1): 1}
    dims = [2, 2, 2]
    filt = core.apply_local_matrix(ghz, dims, 0, [[1, 0], [0, 2]])
    assert core.all_bipartition_flattening_ranks(ghz, dims) == core.all_bipartition_flattening_ranks(filt, dims)
    red = core.reduced_density_diagonal(filt, dims, [0])
    assert [str(x) for x in red["normalized_diagonal_values"]] == ["1/5", "4/5"]


def test_w_vs_ghz_all_cut_ranks_insufficient(results):
    sec = results["cut_rank_insufficiency"]
    assert sec["all_cut_ranks_equal"] is True
    assert sec["reduced_spectra_differ"] is True
    assert sec["hyperdet_ghz"] == "1"
    assert sec["hyperdet_w"] == "0"
    assert sec["hyperdet_distinguishes_GL_orbit"] is True
    assert sec["hyperdet_local_scaling_weight_check"]["det1_shear_preserves_hyperdet"] is True
    assert sec["hyperdet_local_scaling_weight_check"]["det2_scaling_multiplies_by_det_squared"] is True
    assert sec["ghz_rank2_decomposition_matches"] is True
    assert sec["ghz_tensor_rank"] == 2
    assert sec["w_tensor_rank"] == 3
    assert all(v == 2 for v in sec["ghz_all_cut_ranks"].values())
    assert all(v == 2 for v in sec["w_all_cut_ranks"].values())
    assert sec["ghz_reduced_diagonal_on_A"] == ["1/2", "1/2"]
    assert sec["w_reduced_diagonal_on_A"] == ["2/3", "1/3"]


def test_w_rank_three_certificate(results):
    ob = results["cut_rank_insufficiency"]["w_rank2_obstruction"]
    assert ob["rank"] == 2
    assert ob["det_quadratic_coefficients"] == ["-1", "0", "0"]
    assert ob["product_lines_count_over_Q"] == 1
    ghz = results["cut_rank_insufficiency"]["ghz_rank2_product_lines"]
    assert ghz["det_quadratic_coefficients"] == ["0", "1", "0"]
    assert ghz["product_lines_count_over_Q"] == 2
    # direct recomputation
    w = {(1, 0, 0): 1, (0, 1, 0): 1, (0, 0, 1): 1}
    assert core.product_lines_in_flattening_span(w, [2, 2, 2], [0])["product_lines_count_over_Q"] == 1


def test_boolean_matroid_reconstructs_code(results):
    sec = results["boolean_matroid_reconstruction"]
    rc = sec["reconstruction_algorithm_checks"]
    for n in ("4", "5", "6"):
        assert rc[n]["all_codes_reconstructed_exactly"] is True
        assert rc[n]["max_rank_queries"] == rc[n]["query_bound_1_plus_n_plus_floor_n2_over_4"]
    assert rc["4"]["num_codes_tested"] == 67
    assert rc["5"]["num_codes_tested"] == 374
    assert rc["6"]["num_codes_tested"] == 2825


def test_boolean_matroid_vs_cut_rank_enumeration(results):
    ec = results["boolean_matroid_reconstruction"]["enumeration_counts"]
    assert ec["4"]["distinct_labeled_rank_functions"] == 67
    assert ec["5"]["distinct_labeled_rank_functions"] == 374
    assert ec["6"]["distinct_labeled_rank_functions"] == 2825
    assert ec["4"]["distinct_labeled_lambda_functions"] == 18
    assert ec["5"]["distinct_labeled_lambda_functions"] == 92
    assert ec["6"]["distinct_labeled_lambda_functions"] == 693
    for n in ("4", "5", "6"):
        assert ec[n]["rank_function_injective_on_codes"] is True
        assert ec[n]["lambda_strictly_coarser_than_matroid"] is True
        assert ec[n]["largest_group_is_lambda_zero_product_codes"] is True


def test_lambda_zero_product_codes_and_coarsening(results):
    ec = results["boolean_matroid_reconstruction"]["enumeration_counts"]
    for n in ("4", "5", "6"):
        assert ec[n]["product_codes_lambda_zero_all"] is True
        assert ec[n]["largest_lambda_group"] == 2 ** int(n)
        assert ec[n]["product_codes_count"] == 2 ** int(n)
    # product code example: C = span{e_1, e_3} in GF(2)^4 has lambda 0 everywhere
    b = core.gf2_rref([0b0001, 0b0100])
    for U in range(1, 15):
        assert core.connectivity_lambda(b, 4, U) == 0
    # coarsening: 2-party cut of the 3-party ring is a union of party masks
    basis, N = core.ca_ring_code(3, 1, 90)
    n = 2 * N
    pm = core.ca_ring_party_masks(N, [[0], [1], [2]])
    lam12 = core.connectivity_lambda(basis, n, pm[0] | pm[1])
    lam_party = core.ca_ring_party_lambda(basis, N, [[0], [1], [2]])
    assert lam12 == lam_party[0b011]


def test_graph_tensor_reconstruction_under_promise(results):
    sec = results["graph_reconstruction"]
    for m in ("4", "5"):
        assert sec["simple_graph_checks"][m]["all_reconstructed_exactly"] is True
        assert sec["simple_graph_checks"][m]["predicted_lambda_matches_all_subsets"] is True
    assert sec["simple_graph_checks"]["4"]["num_graphs_tested"] == 64
    assert sec["simple_graph_checks"]["5"]["num_graphs_tested"] == 1024
    wc = sec["weighted_graph_check"]
    assert wc["all_reconstructed_exactly"] is True
    assert wc["num_weighted_graphs_tested"] == 729
    # direct formula check on a weighted triangle
    ew = {(0, 1): 2, (1, 2): 1, (0, 2): 0}
    basis, ncoords, pmasks = core.graph_tensor_code(3, ew)
    lam = core.graph_party_cut_lambda(basis, ncoords, pmasks)
    rec = core.reconstruct_graph_from_party_lambda(3, lam)
    assert rec["pair_weights"] == {"0-1": "2", "0-2": "0", "1-2": "1"}


def test_ca_calibration_party_ambiguity(results):
    t1 = results["ca_boundary_geometry"]["t1_ring_N3"]
    assert t1["90"]["party_lambda"] == {"1": 2, "2": 2, "3": 2, "4": 2, "5": 2, "6": 2}
    assert t1["102"]["party_lambda"] == t1["90"]["party_lambda"]
    assert t1["170"]["party_lambda"] == t1["90"]["party_lambda"]
    assert t1["90"]["party_ranks"] == {"1": 4, "2": 4, "3": 4, "4": 4, "5": 4, "6": 4}
    assert t1["90"]["bfg"]["g"] == 2
    assert t1["102"]["bfg"]["g"] == 0
    assert t1["102"]["bfg"]["e"] == {"AB": "1", "BC": "1", "CA": "1"}
    assert t1["90"]["bfg"]["e"] == {"AB": "0", "BC": "0", "CA": "0"}
    assert all(t1[r]["party_cut_spectra_flat"] for r in ("90", "102", "170"))
    cal = results["ca_boundary_geometry"]["calibration_party_ambiguity"]
    assert "triangle" in cal["graph_promise_triangle_matches"]


def test_ca_ring_leg_cuts_and_t2_scaling(results):
    ca = results["ca_boundary_geometry"]
    t1 = ca["t1_ring_N3"]
    assert t1["90"]["leg_lambda_multiset"] == {"1": 6, "2": 19, "3": 6}
    assert t1["102"]["leg_lambda_multiset"] == {"1": 6, "2": 19, "3": 6}
    assert t1["170"]["leg_lambda_multiset"] == {"0": 3, "1": 12, "2": 12, "3": 4}
    diff = ca["rule90_vs_102_leg_cut_differences"]
    assert diff["num_unordered_bipartitions_differing"] == 6
    assert diff["num_ordered_labeled_cuts_differing"] == 12
    assert diff["smallest_witness"] == {
        "labels": ["x0", "x1", "y0"], "lambda_90": 3, "lambda_102": 2,
        "rank_90": 8, "rank_102": 4,
    }
    t2 = ca["t2_ring_N6_party_scaling"]
    assert all(v == 16 for v in t2["90"]["party_ranks"].values())
    assert t2["90"]["bfg"]["g"] == 4
    assert t2["102"]["bfg"]["g"] == 0
    assert t2["102"]["bfg"]["e"] == {"AB": "2", "BC": "2", "CA": "2"}


def test_open_ca_rule_identifiability(results):
    sec = results["ca_boundary_geometry"]["open_spacetime_rule_identifiability"]
    assert sec["decoder_checks"] == {"w=1,h=1": True, "w=2,h=1": True, "w=3,h=1": True}
    for key, val in sec["collision_scan_h_ge_2"].items():
        assert val["all_256_rules_distinguished"] is True, key
        assert val["num_distinct_boundary_relations"] == 256
    # direct decode check
    rel = core.open_eca_boundary_relation(90, 2, 1)
    assert core.decode_eca_rule_from_open_relation(rel, 2, 1) == 90


def test_ca_depth_non_identifiability(results):
    sec = results["ca_boundary_geometry"]["depth_non_identifiability"]
    assert sec["codes_identical"] is True
    assert sec["all_leg_cut_ranks_identical"] is True
    b170, _ = core.ca_ring_code(3, 3, 170)
    b204, _ = core.ca_ring_code(3, 1, 204)
    assert b170 == b204


def test_boolean_support_not_gl_invariant_duality():
    # local Hadamard on all coordinates maps T_C to a scalar multiple of T_{C^perp}
    n = 4
    basis = core.gf2_rref([0b1111])  # repetition code C
    cperp = core.gf2_nullspace(basis, n)
    # support of H^{tensor n} T_C is C^perp
    vec = [0] * (1 << n)
    for x in core.gf2_span(basis):
        vec[x] = 1
    for i in range(n):
        step = 1 << i
        new = [0] * (1 << n)
        for x, a in enumerate(vec):
            if a == 0:
                continue
            bit = (x >> i) & 1
            x0 = x & ~step
            x1 = x | step
            new[x0] += a
            new[x1] += a if bit == 0 else -a
        vec = new
    support = frozenset(x for x, a in enumerate(vec) if a != 0)
    assert support == frozenset(core.gf2_span(cperp))
    assert {abs(a) for a in vec if a != 0} == {1 << len(basis)}
    # the two codes are distinct matroids (rep code vs even-weight code)
    assert core.rank_function(basis, n) != core.rank_function(cperp, n)


def test_price_identifiability_euclid_blind_tripod_separates(results):
    sec = results["price_reconstruction"]
    assert sec["all_euclid_equal"] is True
    assert sec["all_tripod_separate"] is True
    for r in sec["checks"]:
        if r["t"] == 1:
            assert r["tripod_rule90"] == "16/3"
            assert r["tripod_rule102"] == "6"
            assert r["tripod_difference"] == "-2/3"
            assert r["euclid_rule90"] == r["euclid_rule102"]
            assert r["euclid_identity_rule90"] is True
            assert r["euclid_identity_rule102"] is True
            assert r["linear_form_s_minus_g_over_3_90"] == r["tripod_rule90"]
            assert r["linear_form_s_minus_g_over_3_102"] == r["tripod_rule102"]
        if r["t"] == 2 and r["distances"] == [1, 1, 1]:
            assert r["tripod_rule90"] == "32/3"
            assert r["tripod_rule102"] == "12"


def test_local_h_orbit_bounded_evidence(results):
    sec = results["boolean_matroid_reconstruction"]["local_h_orbit_bounded"]
    assert sec["4"]["groups_with_multiple_local_H_orbits"] == 0
    assert sec["5"]["groups_with_multiple_local_H_orbits"] == 0
    # the general statement is labelled conjectural in claims.tsv
    with CLAIMS_PATH.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    local_h = [r for r in rows if "local-H" in r["claim"] or "local Hadamard" in r["claim"]]
    assert any(r["status"] == "conjectural" for r in local_h)


def test_identification_table_and_scope_labels(results):
    tab = results["identification_table"]
    assert len(tab["rows"]) >= 8
    features = " ".join(r["feature"] for r in tab["rows"])
    for token in ("g", "tensor rank", "graph topology", "depth", "Euclidean price"):
        assert token in features
    obs = results["obstructions_and_gaps"]
    assert len(obs["proved_positive"]) >= 6
    assert len(obs["rigorous_no_go"]) >= 4
    assert len(obs["open_gaps"]) >= 4
    assert "no operational advantage" in " ".join(text.lower() for text in obs["limitations"])
    # Results evidence conventions explicitly separate gauges
    conv = results["evidence_conventions"]
    assert "G_GL" in conv["gauge"] and "G_U" in conv["gauge"]
