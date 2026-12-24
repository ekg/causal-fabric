"""Tests for Round-18 Wave-14 lane ``round18_orbit_separator`` (R18OSEP-).

Run with::

    python3 -m pytest -q tests/test_round18_orbit_separator.py

The module runs the deterministic lane runner once (module scope) and then
checks the exact outputs, the exact-arithmetic hygiene of the owned modules and
a set of small independent unit tests of the core primitives.
"""

from __future__ import annotations

import ast
import json
import os
from fractions import Fraction

import pytest

from experiments.round18_orbit_separator import core, run_all, sections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LANE_DIR = os.path.join(ROOT, "experiments", "round18_orbit_separator")

F = Fraction


@pytest.fixture(scope="module")
def results():
    return run_all.run()


# ---------------------------------------------------------------------------
# Runner-level assertions
# ---------------------------------------------------------------------------


def test_runner_has_no_failures(results):
    assert results["check_count"] == 13
    assert results["failed_checks"] == []
    for cid, entry in results["checks"].items():
        assert entry["status"] == "passed", cid


def test_lane_metadata_and_claim_prefix(results):
    assert results["lane"] == "round18_orbit_separator"
    assert results["claim_prefix"] == "R18OSEP-"
    assert results["base_commit"] == "645964e"
    assert results["no_omega_claim"] is True
    assert len(results["theorems"]) == 7
    assert len(results["open_problems"]) == 7
    assert results["primary_sources"]


def test_no_floats_in_results(results):
    def walk(x, path="root"):
        if isinstance(x, float):
            raise AssertionError(f"float at {path}")
        if isinstance(x, dict):
            for k, v in x.items():
                walk(v, f"{path}.{k}")
        elif isinstance(x, (list, tuple)):
            for i, v in enumerate(x):
                walk(v, f"{path}[{i}]")

    walk(results)


def test_profiles_reproduce_sibling_values(results):
    led = results["checks"]["C01"]["result"]["ledger"]
    assert led["T_trivial"]["cut_ranks"] == [4, 4, 16, 4, 16, 4, 4]
    assert all(led["T_trivial"]["flat"])
    assert led["OA_plus"]["cut_ranks"] == [4, 16, 16, 4, 16, 4, 4]
    assert led["m0"]["cut_ranks"] == [4, 12, 12, 4, 12, 4, 4]
    assert led["m1"]["cut_ranks"] == [4, 12, 12, 4, 12, 4, 4]
    assert led["m0"]["flat"] == [True, False, False, True, False, True, True]
    assert led["T_sk"]["cut_ranks"] == [3, 3, 3]
    assert led["S_prime"]["cut_ranks"] == [3, 3, 3]
    # exact non-flat 2|2 spectrum of m0: (1/8)^4 (1/16)^8 on rank 12
    assert results["checks"]["C01"]["result"]["m0_m1_pair_cut_spectrum"] == \
        results["checks"]["C01"]["result"]["m0_m1_pair_cut_spectrum_expected"]


def test_cited_data_integrity(results):
    c03 = results["checks"]["C03"]["result"]
    assert c03["problems"] == []
    assert c03["published_counts_match"] is True
    assert c03["published_counts"] == {"Kronecker_3x3x3": 33,
                                       "kronecker_4x4x4": 328,
                                       "polytope_MM2": 181}
    assert c03["kronecker_equals_family4_other"] is True
    assert c03["distinct_3x3x3_polytopes"] == 29
    assert c03["empty_polytope_names"] == ["family5:T25"]
    assert c03["data_anomaly_2x2x2_trailing_zero_coordinate"] is True


def test_inclusion_chain_and_uniform_membership(results):
    c04 = results["checks"]["C04"]["result"]
    assert c04["status"] == "passed"
    for row in c04["chain"]:
        assert row["all_small_vertices_in_big"] is True
        assert row["strict_witness_in_big_not_in_small"] is not None
    c05 = results["checks"]["C05"]["result"]
    assert c05["polytopes_containing_uniform"] == [
        "Kronecker_3x3x3", "family4:D", "family4:D + 111",
        "family4:D + W", "family4:other"]
    assert c05["n_not_containing"] == 25
    assert len(c05["distinct_classes_containing_uniform"]) == 4


def test_det_cubic_certificates(results):
    c06 = results["checks"]["C06"]["result"]
    rows = c06["rows"]
    assert rows["T_sk"]["zero"] is True
    assert rows["D+e111"]["cubic"] == {"3,0,0": "1"}
    assert rows["D+W"]["cubic"] == {"2,1,0": "3"}
    assert rows["S_prime"]["cubic"] == {"0,1,2": "1", "2,1,0": "1"}
    assert rows["U_3_cw2"]["cubic"] == {"1,0,2": "-1", "1,2,0": "-1"}
    assert rows["Y_3"]["cubic"] == {"1,1,1": "1"}
    for name in ("S_prime", "U_3_cw2", "Y_3"):
        assert rows[name]["squarefree_over_C"] is True
        assert rows[name]["n_distinct_linear_factors_over_C"] == 3
    for name in ("D+e111", "D+W"):
        assert rows[name]["squarefree_over_C"] is False
    assert all(r["factorization_verified"] for r in rows.values())
    assert c06["equivariance_law_verified"] is True
    assert c06["equivariance_example"]["F_Tprime_minus_expected"] == {}


def test_3x3x3_determination_conclusions(results):
    c07 = results["checks"]["C07"]["result"]
    rows = c07["rows"]
    for name in ("Y_3", "Delta_3", "T_sk", "S_prime", "U_3_cw2"):
        assert rows[name]["identity_point_is_uniform"] is True
    assert "Kronecker_3x3x3" in rows["S_prime"]["candidate_polytopes_after_limit_points"]
    assert rows["T_sk"]["n_limit_points"] >= 12
    # the two separators
    c08 = results["checks"]["C08"]["result"]
    assert c08["support_Lambda_w_T_sk_Delta_D"] == "-1"
    assert c08["support_Lambda_w_S_prime_Kronecker"] == "1/3"
    assert c08["gap"] == "4/3"
    assert c08["Delta_S_prime_point_outside_Delta_D_witness"] is not None
    assert c08["witness_exclusion_kind"] in ("lp_infeasible", "bound")


def test_4x4x4_separator(results):
    c09 = results["checks"]["C09"]["result"]
    assert c09["h_min_on_M_2"] == "0"
    assert c09["h_min_on_Kronecker"] == "-1/6"
    assert c09["Lambda_w_Delta_4"] == "1/6"
    assert c09["Lambda_w_M_2"] == "0"
    assert c09["gap"] == "1/6"
    for nm in ("p_4", "p_paper"):
        entry = c09["points"][nm]
        assert entry["in_Kronecker"] is True
        assert entry["in_M_2"] is False
        assert entry["in_polynomial_multiplication"] is True


def test_invariant_audit(results):
    c11 = results["checks"]["C11"]["result"]
    mr = c11["slice_maxrank"]
    assert mr["T_sk"]["maxrank_slice_box"] == 2
    for name in ("S_prime", "U_3_cw2", "Y_3", "D+e111", "D+W"):
        assert mr[name]["maxrank_slice_box"] == 3
    w = c11["multiplicativity_witness"]
    assert w["maxrank_T"] == 1 and w["maxrank_S"] == 1
    assert w["maxrank_T_tensor_S"] == 2
    assert w["multiplicativity_holds"] is False
    assert w["rank_upper_bound_from_support"] == 2
    assert c11["additivity_example"]["additivity_holds"] is True
    assert c11["axiom_summary"]["S1_normalised"] is True
    assert c11["axiom_summary"]["S3_multiplicative"] is False
    assert c11["axiom_summary"]["S4_direct_sum_additive"] is True
    assert c11["status"] == "passed"


def test_orbit_supremum_blindness(results):
    c12 = results["checks"]["C12"]["result"]
    assert c12["all_grid_support_functionals_agree_on_equal_Delta_tensors"] is True
    assert c12["grid_functionals_separating_D_from_Kronecker"] > 0
    cvz = c12["flat_cvz_values"]
    assert cvz["T_trivial"]["uniform_over_7_cuts"]["rational"] == "18/7"
    assert cvz["OA_plus"]["uniform_over_7_cuts"]["rational"] == "20/7"
    assert cvz["Y_3"]["uniform_over_3_cuts"]["log2_3"] == "1"
    assert cvz["Delta_4"]["uniform_over_3_cuts"]["rational"] == "2"


def test_four_party_catalogues(results):
    c10 = results["checks"]["C10"]["result"]
    cmp = {tuple(r["pair"]): r for r in c10["pair_comparisons"]}
    assert cmp[("T_trivial", "T_pauli")]["diagonal_sets_equal"] is True
    assert cmp[("OA_plus", "OA_minus")]["diagonal_sets_equal"] is True
    assert cmp[("m0", "m1")]["diagonal_sets_equal"] is False
    assert cmp[("m0", "m1")]["diagonal_sets_symmetric_difference_size"] > 0


# ---------------------------------------------------------------------------
# Independent unit tests of core primitives
# ---------------------------------------------------------------------------


def test_rank_and_rref():
    M = [[F(1), F(2), F(3)], [F(2), F(4), F(6)], [F(0), F(1), F(1)]]
    assert core.rank(M) == 2
    R, piv, rk = core.rref(M)
    assert rk == 2 and piv == [0, 1]


def test_charpoly_and_rational_roots():
    # 2x2 matrix with eigenvalues 1 and 2
    M = [[F(3), F(0)], [F(0), F(4)]]
    assert core.charpoly_faddeev(M) == [F(1), F(-7), F(12)]
    # companion-like matrix with eigenvalues 1/2 and 1/3
    M2 = [[F(1, 2), F(0)], [F(0), F(1, 3)]]
    coeffs = core.charpoly_faddeev(M2)
    roots = sorted(core.rational_roots(coeffs))
    assert roots == [F(1, 3), F(1, 2)]
    # irreducible quadratic x^2 - 2 has no rational roots
    assert core.rational_roots([F(1), F(0), F(-2)]) is None


def test_exact_spectrum_cases():
    # diagonal
    spec, method = core.exact_spectrum([[F(1, 4), F(0)], [F(0), F(3, 4)]])
    assert method == "diagonal" and spec == (F(3, 4), F(1, 4))
    # flat (rank-2 projection scaled to trace 1) in 3x3
    M = [[F(1, 4), F(1, 4), F(0)],
         [F(1, 4), F(1, 4), F(0)],
         [F(0), F(0), F(1, 2)]]
    spec, method = core.exact_spectrum(M)
    assert method == "flat" and spec == (F(1, 2), F(1, 2), F(0))
    # rank one
    M1 = [[F(1, 2), F(1, 2)], [F(1, 2), F(1, 2)]]
    spec, method = core.exact_spectrum(M1)
    assert method == "rank_one" and spec == (F(1), F(0))


def test_top_weight_tensor_and_limit():
    t = core.build_catalogue()["GHZ_3"]
    top = core.top_weight_tensor(t, ((2, 0), (0, 0), (0, 0)))
    assert list(top[1].keys()) == [(0, 0, 0)]
    prof = core.limit_profile(t, ((2, 0), (0, 0), (0, 0)))
    for spec, _m, r, _tr in prof["parties"]:
        assert spec == (F(1), F(0)) and r == 1


def test_lp_feasible_basic():
    # 1/2 (1,0) + 1/2 (0,1) = (1/2,1/2)
    M = [[F(1), F(0)], [F(0), F(1)]]
    x = core.lp_feasible(M, [F(1, 2), F(1, 2)])
    assert x is not None and sum(x) == 1
    # inconsistent duplicate rows are infeasible
    M2 = [[F(1), F(1)], [F(1), F(1)]]
    assert core.lp_feasible(M2, [F(1), F(2)]) is None
    assert core.lp_feasible(M2, [F(1), F(1)]) is not None


def test_hull_membership_triangle():
    verts = ((F(1), F(0), F(0)), (F(0), F(1), F(0)), (F(0), F(0), F(1)))
    ok, cert = core.hull_membership((F(1, 3),) * 3, verts)
    assert ok is True
    ok2, cert2 = core.hull_membership((F(1), F(1), F(0)), verts)
    assert ok2 is False and cert2[0] in ("bound", "inconsistent",
                                         "lp_infeasible")
    # outside the coordinate box is rejected before any LP call
    ok3, cert3 = core.hull_membership((F(2), F(0), F(0)), verts)
    assert ok3 is False and cert3[0] == "bound"


def test_parse_polytope_and_support_value():
    verts = core.parse_polytope(("1 0 0 1 0 0", "0 1 0 0 1 0"))
    assert verts[0] == (F(1), F(0), F(0), F(1), F(0), F(0))
    w = (F(1), F(0), F(0), F(1), F(0), F(0))
    assert core.support_value(w, verts) == F(2)


def test_cubic_identities():
    cat = core.build_catalogue()
    assert core.det_cubic(cat["T_sk"]) == {}
    # product of linear forms over Q(i)
    forms = [[(F(0), F(0)), (F(1), F(0)), (F(0), F(0))],
             [(F(1), F(0)), (F(0), F(0)), (F(0), F(1))],
             [(F(1), F(0)), (F(0), F(0)), (F(0), F(-1))]]
    ok, expanded = core.verify_cubic_factorization(core.det_cubic(cat["S_prime"]),
                                                   forms)
    assert ok is True
    assert expanded[(0, 1, 2)] == (F(1), F(0))
    assert expanded[(2, 1, 0)] == (F(1), F(0))


def test_tensor_identity_T_sk_equals_D():
    """T_sk is exactly the alternating tensor e_0 ^ e_1 ^ e_2 = D."""
    t = core.build_catalogue()["T_sk"]
    expected = {}
    perm = [(0, 1, 2), (1, 2, 0), (2, 0, 1)]
    neg = [(0, 2, 1), (2, 1, 0), (1, 0, 2)]
    for k in perm:
        expected[k] = F(1)
    for k in neg:
        expected[k] = F(-1)
    assert t[1] == expected


# ---------------------------------------------------------------------------
# Hygiene: exact arithmetic, no sibling imports, declared files
# ---------------------------------------------------------------------------


def test_module_hygiene_no_floats_no_third_party():
    owned = ["__init__.py", "core.py", "sections.py", "run_all.py",
             "cited_data.py", "extract_cited_data.py"]
    forbidden_imports = {"numpy", "scipy", "sympy", "random", "time", "math",
                         "pandas", "torch", "cvxpy"}
    allowed_std = {"__future__", "fractions", "itertools", "hashlib", "json",
                   "os", "ast", "sys", "pathlib", "re"}
    for name in owned:
        path = os.path.join(LANE_DIR, name)
        src = open(path).read()
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".")[0]
                    assert root not in forbidden_imports, (name, alias.name)
                    assert not alias.name.startswith("experiments."), \
                        (name, alias.name)
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                root = mod.split(".")[0]
                assert root not in forbidden_imports, (name, mod)
                # only intra-lane relative imports are allowed
                assert mod in allowed_std or mod in ("", "cited_data"), \
                    (name, mod)
            elif isinstance(node, ast.Constant) and isinstance(node.value, float):
                raise AssertionError(f"float literal in {name}")


def test_results_json_matches_runner_and_is_stable(results):
    path = os.path.join(LANE_DIR, "data", "results.json")
    assert os.path.exists(path)
    on_disk = json.load(open(path))
    # the on-disk file is produced by the runner's own writer
    blob = json.dumps(results, sort_keys=True, indent=2, ensure_ascii=True)
    assert open(path).read() == blob + "\n"
    assert on_disk["check_count"] == results["check_count"]
    manifest = json.load(open(os.path.join(LANE_DIR, "manifest.json")))
    assert manifest["check_count"] == 13
    assert manifest["failed_checks"] == []
    assert manifest["results_bytes"] == len(blob) + 1


def test_claimed_files_exist_and_claims_use_prefix():
    for name in ("__init__.py", "core.py", "sections.py", "run_all.py",
                 "cited_data.py", "extract_cited_data.py", "notes.md",
                 "claims.tsv", "manifest.json", "data/results.json"):
        assert os.path.exists(os.path.join(LANE_DIR, name)), name
    lines = open(os.path.join(LANE_DIR, "claims.tsv")).read().strip().split("\n")
    assert lines[0].split("\t")[:3] == ["id", "claim", "status"]
    for line in lines[1:]:
        fields = line.split("\t")
        assert fields[0].startswith(sections.PREFIX), fields[0]
        assert len(fields) == 9, fields[0]
        assert fields[2].strip() != "", fields[0]


def test_text_only_sibling_reading():
    """Owned modules must not import committed sibling lanes."""
    for name in ("core.py", "run_all.py", "sections.py"):
        src = open(os.path.join(LANE_DIR, name)).read()
        for bad in ("round18_moment_asymptotic", "round18_spectral_moment3",
                    "round18_spectral_support2", "round18_moment_spectral",
                    "round18_gauge_reformulation", "round18_operator_algebra3",
                    "round18_algebraic_asymptotic"):
            assert f"import {bad}" not in src
            assert f"from experiments.{bad}" not in src
