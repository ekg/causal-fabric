"""Round-17 Wave-1 lane `balanced` tests.

All evidence is exact rational / algebraic / polynomial arithmetic.  Tests
cover the balanced-representative formalisation, filtering covariance, GL
orbit price invariance, bipartite and 3-qubit no-go theorems, the 3-qutrit
matched-spectrum family and exact ranks, quantum-functional blindness, the
locally filtered spectral region M(T) and its boundary, the moment-polytope
separation of Delta_4 and M_2, the omega equivalence, simultaneous balancing and
the bounded 4-qubit graph-state negative check.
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

from experiments.round17_balanced import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round17_balanced"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = ROOT / "tests" / "test_round17_balanced.py"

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
    allowed_lane = "experiments.round17_balanced"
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
    assert manifest["lane"] == "round17_balanced"
    assert manifest["owner"] == "round17-balanced"
    assert manifest["round"] == 17
    assert manifest["wave"] == 1
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == _sha256(RESULTS_PATH)
    assert manifest["results_bytes"] == RESULTS_PATH.stat().st_size
    assert manifest["command"] == "python3 -m experiments.round17_balanced.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round17_balanced.py"
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert _sha256(p) == want, rel
    required_sources = {
        "experiments/round17_balanced/__init__.py",
        "experiments/round17_balanced/core.py",
        "experiments/round17_balanced/run_all.py",
        "experiments/round17_balanced/notes.md",
        "experiments/round17_balanced/claims.tsv",
        "tests/test_round17_balanced.py",
    }
    assert required_sources <= set(manifest["source_sha256"])


def test_manifest_parameters_declared():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    params = manifest["parameters"]
    assert params["lane"] == "round17_balanced"
    assert params["owner"] == "round17-balanced"
    assert params["round"] == 17
    caps = params["caps"]
    assert caps["tensor_local_dim_max"] == 4
    assert caps["tensor_party_count_max"] == 4
    assert caps["graph_state_n_max"] == 4
    assert "Fraction" in params["exact_arithmetic"] and "no floating point" in params["exact_arithmetic"]
    assert "bounded" in params["note"]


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
        assert r["owner"] == "round17-balanced", r
        assert r["round"] == "17", r
        for col in ("claim", "evidence", "source", "assumptions", "strongest_objection"):
            assert r[col].strip(), (r["id"], col)


def test_results_schema_and_evidence_labels(results):
    for key in ("lane", "owner", "round", "wave", "evidence_conventions",
                "definitions", "profiles_and_balance", "filtering_identity",
                "gl_orbit_prices", "bipartite_nogo", "three_qubit",
                "three_qutrit_family", "quantum_functional_blindness",
                "m_region", "moment_polytope_separation", "omega_equivalence",
                "simultaneous_balancing", "graph_states_4q",
                "parameters", "provenance_sha256", "checks",
                "check_count", "check_failures"):
        assert key in results
    assert results["lane"] == "round17_balanced"
    assert results["owner"] == "round17-balanced"
    assert results["round"] == 17
    assert results["wave"] == 1
    assert "fractions.Fraction" in results["evidence_conventions"]["exact_arithmetic"]
    assert results["check_failures"] == 0
    assert results["check_count"] == len(results["checks"]) >= 30
    for c in results["checks"]:
        assert c["passed"], c


# ---------------------------------------------------------------------------
# Mathematics tests
# ---------------------------------------------------------------------------

def test_definitions_and_profiles(results):
    pb = results["profiles_and_balance"]
    classes = [sorted(c) for c in pb["equality_classes"]]
    assert ["antisym_3", "delta_3", "w_tripartite_3"] in classes
    assert ["delta_4", "m2_triangle"] in classes
    for name in ("delta_3", "antisym_3", "w_tripartite_3", "delta_4", "m2_triangle"):
        assert pb["entries"][name]["balance"]["balanced"]
    assert not pb["entries"]["w_3qubit"]["balance"]["balanced"]
    assert pb["entries"]["ghz_2_3party"]["balance"]["balanced"]
    # Delta_3 charpoly (x-1/3)^3 -> coefficients [1,-1,1/3,-1/27]
    cp = pb["entries"]["delta_3"]["single_cut_charpolys"]["0"]
    assert cp == ["1", "-1", "1/3", "-1/27"]
    # Delta_4 charpoly (x-1/4)^4
    cp4 = pb["entries"]["delta_4"]["single_cut_charpolys"]["0"]
    assert cp4 == [str(core.F(1)), str(-1), str(core.F(6, 16)), str(-core.F(4, 64)), str(core.F(1, 256))]


def test_filtering_covariance_and_unitary_invariance(results):
    fi = results["filtering_identity"]
    assert fi["all_covariance_identities_hold"]
    assert len(fi["covariance_identity_checks"]) == 10
    assert all(c["equal_profiles"] for c in fi["unitary_invariance_checks"])
    gl = fi["non_unitary_filter_changes_profile"]
    assert not gl["profiles_equal"]
    assert gl["original_single_charpoly"] == ["1", "-1", "1/3", "-1/27"]
    assert gl["filtered_balanced"] is False


def test_gl_orbit_price_invariance(results):
    gl = results["gl_orbit_prices"]
    assert gl["GL_filter_and_inverse_recover"]
    assert gl["profiles_not_equal_but_price_equal"]
    assert gl["rank_bounds"]["Delta_3_exact_rank"] == 3
    assert gl["rank_bounds"]["A_3_exact_rank"] == 5
    assert gl["rank_bounds"]["U_3_rank_bounds"] == [4, 6]
    assert gl["rank_bounds"]["M_2_rank_lower_bound"] == 5


def test_bipartite_nogo(results):
    bn = results["bipartite_nogo"]
    assert bn["d2_d3_checks"]["delta_bipartite_d2"]["balanced"]
    assert bn["d2_d3_checks"]["delta_bipartite_d3"]["balanced"]
    assert bn["generic_2x2_not_balanced"]
    assert bn["scaled_orthogonal_2x2_balanced"]


def test_three_qubit_balanced_nogo(results):
    tq = results["three_qubit"]
    assert tq["ghz_balanced"] and not tq["w_balanced"]
    assert tq["ghz_hyperdet"] == "1"
    assert tq["w_hyperdet"] == "0"
    assert tq["scaling_law"]["all_hold"]
    assert len(tq["scaling_law"]["checks"]) == 12
    assert tq["all_lu_samples_balanced"]
    assert tq["all_lu_samples_same_hyperdet"]
    ap = tq["acin_proof"]
    assert ap["all_formulas_ok"]
    assert ap["all_identities_ok"]
    assert ap["ghz_balanced"]
    # exact derived identities as polynomial equalities
    assert ap["balance_equation_identities"]["E2_minus_E1_equals_l1sq_plus_l2sq"]
    assert ap["balance_equation_identities"]["E4_minus_E1_equals_l1sq_plus_l3sq"]
    assert ap["balance_equation_identities"]["E5_minus_E1_equals_l2sq_plus_l4sq_minus_l0sq"]


def test_three_qutrit_family_and_ranks(results):
    tqf = results["three_qutrit_family"]
    assert tqf["all_profiles_identical"]
    assert tqf["delta3_rank"] == 3
    a3 = tqf["antisym3_rank_certificates"]
    assert a3["decomposition_rebuilds_A3"]
    assert len(a3["five_term_decomposition"]) == 5
    assert a3["slice_space_certificate"]["no_nonzero_rank_one_matrix"]
    assert a3["lower_bound_ge5"]["lagrange_identity_verified"]
    assert a3["lower_bound_ge5"]["skew_cross_identity_verified"]
    assert a3["lower_bound_ge5"]["unique_skew_kernel_line_verified"]
    assert a3["rank_equals_5"]
    u3 = tqf["u3_rank_certificates"]
    assert u3["slice_space_certificate"]["no_nonzero_rank_one_matrix"]
    assert u3["rank_lower_bound"] == 4
    assert u3["rank_upper_bound"] == 6
    assert tqf["m2_slice_block_certificate"]["block_structure_verified"]


def test_quantum_functional_blindness(results):
    qf = results["quantum_functional_blindness"]
    assert qf["all_balanced_formats_pinned"]
    by_name = {f["name"]: f for f in qf["formats"]}
    assert by_name["Delta_3"]["quantum_functional_value_all_theta"] == 3
    assert by_name["A_3"]["quantum_functional_value_all_theta"] == 3
    assert by_name["U_3"]["quantum_functional_value_all_theta"] == 3
    assert by_name["Delta_4"]["quantum_functional_value_all_theta"] == 4
    assert by_name["M_2"]["quantum_functional_value_all_theta"] == 4
    assert by_name["ghz_3qubit_Delta_2"]["quantum_functional_value_all_theta"] == 2
    assert qf["A3_support_is_antichain"]
    assert qf["A3_uniform_marginals_flat_1_3"]
    assert qf["A3_support_functional_value"] == 3


def test_m_region_properties(results):
    mr = results["m_region"]
    props = mr["properties"]
    assert props["compact"] is True
    assert "closure" in props["definition"]
    assert "M(S) subset M(T)" in props["degeneration_monotone"]
    assert "E_theta" in props["determination"]


def test_m_region_boundary_and_restriction(results):
    mr = results["m_region"]
    assert mr["ghz_boundary_all_rank2"]
    assert mr["ghz_boundary_formula_ok"]
    assert mr["delta3_boundary_ok"]
    assert mr["restriction_delta2_le_delta3"]
    assert mr["product_profile_rank"] == 1
    assert mr["A3_filtered_profile_differs"]
    assert mr["A3_filtered_balanced"] is False
    assert mr["A3_filtered_rank"] == 3


def test_moment_polytope_separation(results):
    mp = results["moment_polytope_separation"]
    ing = mp["independently_verified_ingredients"]
    assert ing["P4_le_U4_explicit_rational_maps"]
    assert ing["P4_balanced_diagonal_scaling"]
    assert ing["minrank_P4_equals_3"]
    assert ing["pencil_det_quadratic_has_root_over_C"]
    pb = results["profiles_and_balance"]
    assert pb["entries"]["delta_4"]["profile"] == pb["entries"]["m2_triangle"]["profile"]
    assert "p_4" in mp["separating_point"]
    assert "M(Delta_4) != M(M_2)" in mp["conclusion"]


def test_omega_equivalence_and_subrank_bound(results):
    om = results["omega_equivalence"]
    assert all(r == 4 for r in om["M2_party_flattening_ranks"].values())
    assert om["M2_rank_lower_bound_5"]
    assert om["Delta_4_rank"] == 4
    assert om["subrank_upper_bound_Q_M2"] == 3
    assert "Q_tilde(M_2) = Q_tilde(MM_2) = 4" in om["spectral_point_sandwich"]["min_over_SP"]
    assert "2^omega" in om["spectral_point_sandwich"]["max_over_SP"]
    assert "omega > 2" in om["equivalence"]
    assert "NOT used" in om["conditional_status"]


def test_asymptotic_restriction_not_moment_monotone(results):
    om = results["omega_equivalence"]
    assert "Theorem 1.4/1.9" in om["asymptotic_restriction_consequence"]
    assert "Theorem 1.4" in om["asymptotic_restriction_consequence"]


def test_simultaneous_balancing(results):
    sb = results["simultaneous_balancing"]
    cf = sb["common_filter_D_diag_1_2_3"]
    assert cf["A3_filtered_is_scalar_multiple_of_A3"]
    assert cf["A3_stays_balanced"]
    assert not cf["Delta3_becomes_balanced"]
    assert not cf["profiles_still_equal"]
    assert cf["A3_filtered_single_charpoly"] == ["1", "-1", "1/3", "-1/27"]
    cu = sb["common_unitary_filter"]
    assert cu["profiles_equal_after_common_rotation"]
    assert cu["balanced_after_common_rotation"]


def test_graph_states_4q(results):
    gs = results["graph_states_4q"]
    assert gs["graph_count"] == 64
    assert gs["profile_group_count"] == 18
    assert gs["lc_orbit_count"] == 18
    assert gs["profile_groups_equal_lc_orbits"]
    assert gs["balanced_graph_count"] == 41
    assert gs["balanced_iff_no_isolated_vertex_check"]
    assert gs["star_balanced"] and gs["path_balanced"]
    assert gs["star_path_profiles_differ"]


def test_deterministic_rerun(results):
    raw_before = RESULTS_PATH.read_bytes()
    proc = subprocess.run(
        [sys.executable, "-m", "experiments.round17_balanced.run_all"],
        cwd=str(ROOT), capture_output=True, text=True, check=True,
    )
    assert proc.returncode == 0
    assert RESULTS_PATH.read_bytes() == raw_before
    out = json.loads(proc.stdout.strip().splitlines()[-1])
    assert out["check_failures"] == 0
    assert out["claim_count"] == 15
