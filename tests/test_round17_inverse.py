"""Round-17 Wave-1 lane ``inverse`` tests (prefix ``R17INV-``).

All evidence is exact (``fractions.Fraction``, packed ``GF(2)``, exact rational
simplex).  Floating point is not used.  Bounded enumerations are finite
certificates only; the general statements are proved in
``experiments/round17_inverse/notes.md``.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
import random
import subprocess
import sys
from fractions import Fraction
from itertools import product
from pathlib import Path

import pytest

from experiments.round17_inverse import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round17_inverse"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = ROOT / "tests" / "test_round17_inverse.py"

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
# Structural / provenance / schema tests
# ---------------------------------------------------------------------------

def test_ast_imports_only_stdlib_and_lane():
    allowed_lane = "experiments.round17_inverse"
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


def test_no_floating_point_in_lane_core():
    text = (LANE_DIR / "core.py").read_text(encoding="utf-8")
    for banned in ("float(", "import math", "math.", "/ 1.0", "1e-", "numpy"):
        assert banned not in text, banned
    # results.json must contain no non-integer JSON floats
    raw = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))

    def walk(node):
        if isinstance(node, float):
            raise AssertionError("floating point value in results.json")
        if isinstance(node, dict):
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(raw)


def test_manifest_hashes_match_committed_files():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round17_inverse"
    assert manifest["owner"] == "round17-inverse"
    assert manifest["round"] == 17
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == _sha256(RESULTS_PATH)
    assert manifest["results_bytes"] == RESULTS_PATH.stat().st_size
    assert manifest["command"] == "python3 -m experiments.round17_inverse.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round17_inverse.py"
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert _sha256(p) == want, rel
    required = {
        "experiments/round17_inverse/__init__.py",
        "experiments/round17_inverse/core.py",
        "experiments/round17_inverse/run_all.py",
        "experiments/round17_inverse/notes.md",
        "experiments/round17_inverse/claims.tsv",
        "tests/test_round17_inverse.py",
    }
    assert required <= set(manifest["source_sha256"])
    assert "caps" in manifest["parameters"]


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
        assert r["owner"] == "round17-inverse", r
        assert r["round"] == "17", r
        for col in ("claim", "evidence", "source", "assumptions", "strongest_objection"):
            assert r[col].strip(), (r["id"], col)
    statuses = {r["status"] for r in rows}
    assert "proved" in statuses and "refuted" in statuses and "conjectural" in statuses


def test_results_schema_and_evidence_labels(results):
    for key in (
        "lane", "owner", "round", "evidence_conventions", "definitions",
        "network_cut_bound", "exact_geometries", "cut_lp_bounds",
        "bus_non_tightness", "communication_costs",
        "isospectral_resource_separation", "submodularity_and_profiles",
        "matroid_catalogue", "circuit_range_depth", "geometry_gap",
        "identification_table", "obstructions_and_gaps", "caps",
        "provenance_sha256",
    ):
        assert key in results
    assert results["lane"] == "round17_inverse"
    assert results["owner"] == "round17-inverse"
    assert results["round"] == 17
    assert "exact" in results["evidence_conventions"]["exact_arithmetic"]
    assert results["provenance_sha256"]


def test_run_all_is_deterministic_and_matches_committed_json():
    committed = RESULTS_PATH.read_text(encoding="utf-8")
    r1 = json.dumps(run_all.build_results(), indent=2, sort_keys=True) + "\n"
    assert r1 == committed
    proc = subprocess.run(
        [sys.executable, "-m", "experiments.round17_inverse.run_all"],
        cwd=str(ROOT), capture_output=True, text=True, check=True,
    )
    assert "wrote" in proc.stdout
    assert RESULTS_PATH.read_text(encoding="utf-8") == committed


# ---------------------------------------------------------------------------
# Core mathematical tests (names referenced from claims.tsv)
# ---------------------------------------------------------------------------

def test_network_cut_bound_certificates(results):
    sec = results["network_cut_bound"]
    assert sec["total_violations"] == 0
    assert sec["total_cut_checks"] >= 1000
    assert sec["networks_tested"] == 8 * 8
    # direct recomputation on a fresh rational network (cycle_4 with bond 2)
    rng = random.Random(12345)
    shape = {"n_vertices": 4, "edges": [(0, 1, 2), (1, 2, 2), (2, 3, 2), (3, 0, 2)],
             "party_at": [0, 1, 2, 3], "party_dims": [2, 2, 2, 2]}
    for _ in range(4):
        vt = core._random_vertex_tensors(shape, rng)
        T = core.contract(shape["n_vertices"], shape["edges"], vt, shape["party_dims"])
        for S, cut in core.graph_cut_table(shape["n_vertices"], shape["edges"]).items():
            A = sorted(p for p, v in enumerate(shape["party_at"]) if (S >> v) & 1)
            if not T:
                continue
            r = 1 if (not A or len(A) == 4) else core.rank_A(T, [2, 2, 2, 2], A)
            cap = 1
            for ei in cut:
                cap *= shape["edges"][ei][2]
            assert r <= cap


def test_cut_lp_exactness(results):
    sec = results["cut_lp_bounds"]
    for inst in sec["instances"]:
        for lname, row in inst["layouts"].items():
            assert row["min_total_primal_feasible"] is True, (inst["tensor"], lname)
            assert row["min_total_dual_feasible"] is True, (inst["tensor"], lname)
            assert row["min_total_primal_value_matches"] is True
            assert row["min_total_dual_value_matches"] is True
            assert row["min_max_bond_primal_feasible"] is True
            assert row["min_max_bond_dual_feasible"] is True
            if row["cross_check"] is not None:
                assert row["cross_check"]["agrees_with_simplex"] is True
    # direct recomputation: LP for the 4-party path with all-ones cut bits
    lay = core.declared_layouts()["n4"]["path_4"]
    cb = {str(m): 1 for m in range(1, 15)}
    cb["15"] = 0
    res = core.layout_lp(lay[0], lay[1], lay[2], cb)
    assert res["min_total_bond_bits"]["optimum"] == "3"
    assert res["min_max_bond_exponent"]["optimum"] == "1"
    # simplex and vertex enumeration agree on a tiny independent LP
    c = [1, 1, 1]
    A = [[1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 1]]
    b = [1, 1, 1, 4]
    assert core.lp_cover_min(c, A, b)["optimum"] == core.lp_min(c, A, b)["optimum"] == "4"


def test_path_exactness(results):
    sec = results["exact_geometries"]
    assert sec["path_certificates_ok"] == 2 * sec["tensors"]
    for row in sec["rows"]:
        for chk in row["path_checks"]:
            assert chk["exact_contraction"] is True
            assert chk["bond_dims_equal_prefix_ranks"] is True
    # direct recomputation on a fresh tensor, order (2,0,3,1)
    rng = random.Random(777)
    T = core.random_tensor([2, 2, 2, 2], rng)
    dims = [2, 2, 2, 2]
    order = [2, 0, 3, 1]
    m = core.build_mps(T, dims, order)
    rec = core.contract_mps(m["sites"], dims, order)
    back = {}
    for k, v in rec.items():
        nat = [None] * 4
        for pos, p in enumerate(order):
            nat[p] = k[pos]
        back[tuple(nat)] = v
    assert back == T
    prefix = [core.rank_A(T, dims, sorted(order[:k])) for k in range(1, 4)]
    assert m["bonds"] == prefix


def test_star_and_double_star_exactness(results):
    sec = results["exact_geometries"]
    assert sec["star_certificates_ok"] == sec["tensors"]
    assert sec["double_star_certificates_ok"] == 4
    rng = random.Random(4242)
    T = core.random_tensor([2, 2, 2, 2], rng)
    dims = [2, 2, 2, 2]
    s = core.build_star(T, dims)
    assert s["bond_dims"] == [core.rank_A(T, dims, [i]) for i in range(4)]
    assert core.contract_star(s["leaf_maps"], s["center"], dims) == T
    ds = core.build_double_star(T, dims)
    assert ds["bond_dims"]["internal"] == core.rank_A(T, dims, [0, 1])
    assert ds["bond_dims"]["leaves"] == [core.rank_A(T, dims, [i]) for i in range(4)]
    assert core.contract_double_star(ds, dims) == T


def test_bus_and_two_party_costs(results):
    sec = results["bus_non_tightness"]
    w3 = sec["w3"]
    assert w3["max_cut_rank"] == 2
    assert w3["tensor_rank"] == 3
    assert w3["slice_ranks_at_party_0"] == [2, 1]
    assert w3["rank2_obstruction_determinant"] == "-1"
    assert all(c["w3_realisable_with_rank_2"] is False
               for c in w3["exhaustive_finite_field_checks"])
    assert sec["ghz3"]["cut_bound_tight"] is True
    assert sec["delta4"]["cut_bound_tight"] is True
    comm = results["communication_costs"]
    table = {row["schmidt_rank"]: row["exact_one_way_cost_bits"] for row in comm["two_party_costs"]}
    assert table == {1: 0, 2: 1, 3: 2, 4: 2, 5: 3, 6: 3, 7: 3, 8: 3}
    bus = {row["tensor"]: row["bus_cost_bits_lower"] for row in comm["bus_costs"]}
    assert bus == {"ghz3": 1, "w3": 2, "delta4": 2, "m2_grouped": 3}
    # direct recomputation: W_3 slices over Q
    T = {(1, 0, 0): Fraction(1), (0, 1, 0): Fraction(1), (0, 0, 1): Fraction(1)}
    sl = core.slices_at(T, [2, 2, 2], 0)
    assert [core.q_rank(M) for M in sl] == [2, 1]


def test_isospectral_separation(results):
    sec = results["isospectral_resource_separation"]
    assert sec["identical_complete_labelled_spectra"] is True
    assert sec["identical_cut_ranks"] is True
    for mask in ("1", "2", "3", "4", "5", "6"):
        spec = sec["spectra_m2"][mask]
        assert spec["nonzero_eigenvalues_sorted"] == ["1/4", "1/4", "1/4", "1/4"]
        assert spec["rank"] == 4
        # single-party cuts live on a 4-dimensional side (no zero eigenvalues);
        # two-party cuts live on a 16-dimensional side (12 zero eigenvalues)
        if mask in ("1", "2", "4"):
            assert spec["zero_eigenvalues"] == 0
            assert spec["full_multiplicity"] == 4
        else:
            assert spec["zero_eigenvalues"] == 12
            assert spec["full_multiplicity"] == 16
        assert spec["flat"] is True
        assert spec["sum"] == "1"
        assert sec["spectra_delta4"][mask] == spec
    assert sec["slice_space_m2_party0"]["slice_ranks"] == [2, 2, 2, 2]
    assert sec["slice_space_m2_party0"]["dim_slice_space"] == 4
    assert sec["slice_space_m2_party0"]["block_structure_verified"] is True
    assert sec["slice_space_m2_party0"]["no_rank_one_element"] is True
    assert sec["bus_cost_bits"] == {"delta4": 2, "m2": 3}
    assert sec["cut_bound_bits"] == {"delta4": 2, "m2": 2}
    # direct recomputation of the slices of M_2 and of R(Delta_4) = 4
    m2 = core.m2_tensor()
    sl = core.slices_at(m2, [4, 4, 4], 0)
    assert [core.q_rank(M) for M in sl] == [2, 2, 2, 2]
    d4 = core.delta_tensor(4)
    assert core.rank_A(d4, [4, 4, 4], [0]) == 4


def test_geometry_ranking(results):
    cases = {c["tensor"]: c for c in results["geometry_gap"]["cases"]}
    assert cases["code6_a"]["exact_path_memory_cost_bits"] == 8
    assert cases["code6_a"]["exact_star_cost_bits"] == 6
    assert cases["code6_a"]["cheaper_geometry"] == "star"
    assert cases["rep6"]["exact_path_memory_cost_bits"] == 5
    assert cases["rep6"]["exact_star_cost_bits"] == 6
    assert cases["rep6"]["cheaper_geometry"] == "path"
    assert cases["delta4"]["exact_path_memory_cost_bits"] == 4
    assert cases["delta4"]["exact_star_cost_bits"] == 6
    assert cases["m2_grouped"]["exact_path_memory_cost_bits"] == 4
    # direct recomputation of the chain memory DP
    gens = [0b111000, 0b100110, 0b010101]
    lam = core.code_lambda(gens, 6)
    mem = core.chain_memory_min(lam, 6)
    assert mem["value"] == 8 and mem["verified_by_construction"] is True
    assert sum(lam[str(1 << i)] for i in range(6)) == 6


def test_layout_optimisation_refutation(results):
    rows = {r["code"]: r for r in results["matroid_catalogue"]["rows"]}
    row = rows["code6_a"]
    assert row["lambda_max"] == 3
    assert row["min_over_orderings_of_max_prefix_lambda"] == 2
    assert row["layout_optimisation_strictly_beats_max_cut_bound"] is True
    # independent exhaustive recomputation over all 720 orderings
    from itertools import permutations
    lam = core.code_lambda([0b111000, 0b100110, 0b010101], 6)
    assert max(lam.values()) == 3
    best = None
    for p in permutations(range(6)):
        m = 0
        for k in range(5):
            mask = sum(1 << p[i] for i in range(k + 1))
            m = max(m, lam[str(mask)])
        if best is None or m < best:
            best = m
    assert best == 2
    # the naive identity is therefore refuted: record present in results
    assert any("refuted" in r["claim"].lower() for r in
               [{"claim": results["obstructions_and_gaps"]["refutations_and_counterexamples"][3]}])
    # and the catalogue row for a tensor where no improvement occurs
    assert rows["rep6"]["min_over_orderings_of_max_prefix_lambda"] == 1


def test_submodularity_normalisation(results):
    sec = results["submodularity_and_profiles"]
    g = sec["field_gf2_exhaustive"]
    assert g["tensors_scanned"] == 65535
    assert g["distinct_labelled_gf2_profiles"] == 25
    assert g["profiles_failing_submodularity"] == 9
    assert g["rank_normalisation_violations_only_at_trivial_pairs"] is True
    assert g["power_of_two_profiles_violating_submodularity_in_log_normalisation"] == 0
    first = g["first_counterexample"]
    assert first["profile_over_canonical_cuts_1_2_3_4_5_6_7"] == [2, 2, 1, 2, 4, 4, 2]
    # recompute the violation from the recorded profile
    f = core.full_function_from_profile(tuple(first["profile_over_canonical_cuts_1_2_3_4_5_6_7"]))
    v = core.submodularity_violations(f)
    assert v and all((a & b) == 0 or (a | b) == 15 for (a, b, _, _) in v)
    # matroid connectivity inventory at n=4 is submodular in the lambda normalisation
    inv = sec["matroid_connectivity_inventory_n4"]
    assert inv["distinct_labelled_lambda_functions"] == 18
    assert inv["all_submodular_in_lambda_normalisation"] is True
    # Q-side sample consistency
    q = sec["field_Q_bounded_sample"]
    assert q["power_of_two_tensors_violating_submodularity_in_log_normalisation"] == 0
    # recompute the recorded Q counterexample support ranks exactly
    support = tuple(tuple(w) for w in q["first_counterexample"]["support"])
    T = {w: Fraction(1) for w in support}
    ranks = core.all_cut_ranks(T, [2, 2, 2, 2])
    prof = tuple(ranks[str(m)] for m in (1, 2, 3, 4, 5, 6, 7))
    assert list(prof) == [q["first_counterexample"]["cut_ranks"][str(m)]
                          for m in (1, 2, 3, 4, 5, 6, 7)]


def test_matroid_catalogue_identity(results):
    sec = results["matroid_catalogue"]
    assert sec["identity_violations"] == 0
    assert sec["identity_checks"] == 432
    rows = {r["code"]: r for r in sec["rows"]}
    assert rows["hamming74_parity_check_code"]["dimension_GF2"] == 4
    assert rows["hamming74_parity_check_code"]["minimum_distance_if_computed"] == 3
    assert rows["simplex73_parity_check_rows"]["dimension_GF2"] == 3
    assert rows["simplex73_parity_check_rows"]["minimum_distance_if_computed"] == 4
    for r in sec["rows"]:
        assert r["code_tensor_rank_Q_equals_2_lambda"] is True
        assert r["chain_memory_dp_verified"] is True
    # independent recomputation on a fresh code (n=5, even-weight)
    gens = [0b11110, 0b11101, 0b11011, 0b10111]
    lam = core.code_lambda(gens, 5)
    T = core.code_tensor(gens, 5)
    for mask in (1, 3, 5, 7, 11, 15):
        A = [i for i in range(5) if (mask >> i) & 1]
        assert core.rank_A(T, [2] * 5, A) == (1 << lam[str(mask)])


def test_circuit_range_depth(results):
    sec = results["circuit_range_depth"]
    assert sec["all_R_bounds_satisfied"] is True
    assert len(sec["enumeration_checks"]) == 6 * 3
    for chk in sec["enumeration_checks"]:
        assert chk["max_crossing_gates_per_layer"] <= chk["range_R"]
    # direct recomputation of the matching enumeration for a small case
    tab = core.max_crossing_table(6, 2)
    assert tab["max_over_cuts"] == 2
    assert tab["num_matchings"] == len(core.enumerate_matchings(6, 2))
    depths = {d["tensor"]: d for d in sec["depth_lower_bounds"] if d["range_R"] == 1}
    assert depths["code6_a"]["depth_lower_bound_tau"] == 2
    assert depths["code6_a"]["spacetime_volume_lower_bound"] == 12
    assert "not a restriction-preorder obstruction" in sec["causal_model_caveat"]


def test_identification_table_and_scope(results):
    tab = results["identification_table"]
    assert len(tab["rows"]) >= 12
    determined = {r["resource"]: r["determined_by_B"] for r in tab["rows"]}
    assert any("tensor rank" in k and v is False for k, v in determined.items())
    assert any("bus" in k and v is False for k, v in determined.items())
    assert any("restriction order" in k and v is False for k, v in determined.items())
    assert any("star" in k and v is True for k, v in determined.items())
    gaps = results["obstructions_and_gaps"]
    assert len(gaps["proved_positive"]) >= 8
    assert len(gaps["refutations_and_counterexamples"]) >= 3
    assert len(gaps["open_gaps"]) >= 5
    assert len(gaps["scope_limitations"]) >= 3
    joined = " ".join(gaps["scope_limitations"]).lower()
    assert "never identified with causal complexity" in joined
    assert "no asymptotic" in joined


def test_definitions_declare_fields_and_models(results):
    d = results["definitions"]
    assert "Q" in d["field"] and "GF(2)" in d["field"]
    assert "rank_A(T)" in d["flattening_rank"]
    assert "hyperedge" in d["bus_model"].lower() and "product sums" in d["bus_model"].lower()
    assert "depth" in d["circuit_model"].lower() and "range" in d["circuit_model"].lower()
    assert "model only" in d["circuit_model"].lower()
    conv = results["evidence_conventions"]
    assert "causal" in conv["causal_bridge"].lower()
    assert "bounded" in conv["bounded_claims"].lower()
