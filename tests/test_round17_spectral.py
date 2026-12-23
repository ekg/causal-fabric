"""Tests for Round-17 lane `spectral`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round17_spectral import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round17_spectral"
RESULTS = json.loads((LANE / "data" / "results.json").read_text())
MANIFEST = json.loads((LANE / "manifest.json").read_text())


def _has_float(obj) -> bool:
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round17_spectral"
    assert RESULTS["owner"] == "round17-spectral"
    assert RESULTS["round"] == 17
    assert RESULTS["prefix"] == "R17SPECTRAL-"
    assert RESULTS["command"] == "python3 -m experiments.round17_spectral.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round17_spectral.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round17_spectral.py"
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"] == 11
    assert MANIFEST["claim_count"] == 10
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 10
    seen = set()
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0] not in seen
        seen.add(r[0])
        assert r[0] in {f"{i:02d}" for i in range(1, 11)}
        assert r[7] == "round17-spectral"
        assert r[8] == "17"
        assert r[2] in {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    for rel in ["experiments/round17_spectral/core.py", "experiments/round17_spectral/run_all.py"]:
        text = (ROOT / rel).read_text()
        assert "numpy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
    core_text = (LANE / "core.py").read_text()
    assert "experiments.round17_" not in core_text
    assert "from experiments" not in core_text


def test_finite_checks_and_summary():
    assert RESULTS["summary"]["check_count"] == 11
    assert RESULTS["summary"]["check_failures"] == 0
    assert RESULTS["summary"]["failed_checks"] == []
    assert RESULTS["summary"]["ok"] is True
    assert len(RESULTS["checks"]) == 11
    names = {c["name"] for c in RESULTS["checks"]}
    assert names == {
        "tensor_catalog",
        "profile_equalities",
        "balanced_quantum_constancy",
        "mm_balanced_gamma",
        "gamma_edge",
        "diagonal_pair_separation",
        "interpolation_stability",
        "boundary_rigidity",
        "graph_tensor_reconstruction",
        "noncrossing_counts",
        "sources_and_status",
    }
    for c in RESULTS["checks"]:
        assert c["ok"] is True, c["name"]


def test_catalog_balanced_and_characteristic_polynomials():
    cat = RESULTS["definitions"]["tensor_catalog"]["tensors"]
    for name in ["Delta_2", "Delta_3", "Delta_4", "U_3", "A_3", "M_2",
                 "MM_2_1_1", "MM_2_1_2", "MM_1_2_2"]:
        assert cat[name]["balanced_certificate"]["balanced"] is True, name
    assert cat["Delta_3"]["norm_sq"] == "3"
    assert cat["U_3"]["norm_sq"] == "6"
    assert cat["A_3"]["norm_sq"] == "6"
    assert cat["Delta_4"]["norm_sq"] == "4"
    assert cat["M_2"]["norm_sq"] == "8"
    assert cat["M_2"]["flattening_ranks"] == {
        "(0,)": 4, "(1,)": 4, "(2,)": 4,
        "(0, 1)": 4, "(0, 2)": 4, "(1, 2)": 4,
    }
    assert cat["U_3"]["flattening_ranks"]["(0,)"] == 3
    # normalized flat charpolys
    p3 = RESULTS["definitions"]["profile_equalities"]["pairs"][0]["singleton_normalized_charpolys"]
    assert p3["0"] == ["1", "-1", "1/3", "-1/27"]
    p4 = RESULTS["definitions"]["profile_equalities"]["pairs"][3]["singleton_normalized_charpolys"]
    assert p4["0"] == ["1", "-1", "3/8", "-1/16", "1/256"]


def test_profile_equalities_and_balanced_values():
    pairs = RESULTS["definitions"]["profile_equalities"]["pairs"]
    for row in pairs:
        assert row["profile_equal"] is True
        assert row["all_cut_charpolys_equal"] is True
        assert row["ok"] is True
    bq = RESULTS["definitions"]["balanced_quantum_constancy"]
    assert bq["ok"] is True
    for row in bq["tensors"]:
        assert row["balanced"] is True
        assert row["dominant_chamber_condition"] is True
        for v in row["values"]:
            assert v["exponent_sum"] == "1"
    groups = {g["dims"]: g["tensors"] for g in bq["dims_groups"]}
    assert "[3, 3, 3]" in groups and "[4, 4, 4]" in groups


def test_mm_balanced_and_gamma_formula():
    mm = RESULTS["definitions"]["mm_balanced_gamma"]
    assert mm["ok"] is True
    for row in mm["rectangular_mm_tensors"]:
        n, m, p = row["nmp"]
        assert row["dims"] == [n * m, m * p, p * n]
        assert row["balanced"] is True
        assert row["gram_coefficients_match"] == [True, True, True]
        assert row["expected_gram_coefficients"] == [str(p), str(n), str(m)]
        for vr in row["value_rows"]:
            assert vr["matches_gamma"] is True
            assert vr["balanced_symbolic_exponents_nmp"] == vr["gamma"]


def test_gamma_edge_rigidity_exact_arithmetic():
    ge = RESULTS["definitions"]["gamma_edge"]
    assert ge["ok"] is True
    grid = ge["grid"]
    assert grid["total_points"] == 28
    assert grid["boundary_point_count"] == 18
    assert grid["interior_point_count"] == 10
    assert grid["violations"] == []
    for row in grid["interior_samples"]:
        assert all(Fraction(x) < 1 for x in row["gamma"])
    for row in ge["quantum_mm_rows"]:
        assert row["gamma_sum"] == "2"
        assert row["square_mm_exponents_equal_2"] is True
    assert ge["strict_interior_and_edge_checks"]["all_hold"] is True


def test_diagonal_pair_criteria_and_no_overclaim():
    dp = RESULTS["definitions"]["diagonal_pair_separation"]
    assert dp["ok"] is True
    assert dp["Delta_4_M_2"]["separator_exists_iff"] == "2^omega > 4 iff omega > 2"
    assert "open" in dp["Delta_4_M_2"]["status"]
    u3 = dp["Delta_3_U_3"]
    assert u3["Q_tilde_U3"] == "3"
    assert u3["R_tilde_U3_interval"] == ["3", "3931/1000"]
    assert u3["separator_exists_iff"] == "R_tilde(U_3) > 3"
    assert "not established" in u3["converse_R_tilde_gt_3_to_omega_gt_2"]
    assert all(c["holds"] for c in dp["integer_checks"])
    # exact flattening rank values used in the criterion
    assert dp["flattening_ranks"]["M_2"]["(0,)"] == 4
    assert dp["flattening_ranks"]["U_3"]["(0,)"] == 3


def test_interpolation_stability_and_boundary_rigidity():
    interp = RESULTS["definitions"]["interpolation_stability"]
    assert interp["ok"] is True
    for row in interp["rows"]:
        assert row["endpoint_4_geometric_exponent"] == "2"
        assert row["endpoint_3_geometric_log2_coefficient"] == "1"
        assert row["ok"] is True
    br = RESULTS["definitions"]["boundary_rigidity"]
    assert br["ok"] is True
    for row in br["boundary_family"]:
        assert row["balanced"] is True
        assert row["boundary_equality_d3_eq_d1d2"] is True
    hc = br["hadamard_balance_certificate"]
    assert hc["ok"] is True
    assert hc["det_H"] == "-16"
    assert hc["H_Ht_eq_4I"] is True
    assert hc["H_squared_eq_4I"] is True
    assert hc["inverse_filter_returns_T0"] is True
    assert hc["Hadamard_filter_balance"]["balanced"] is True


def test_graph_tensor_reconstruction_and_noncrossing_counts():
    gr = RESULTS["definitions"]["graph_tensor_reconstruction"]
    assert gr["ok"] is True
    for case in gr["reconstruction_cases"]:
        assert case["ok"] is True
        assert case["violations"] == []
        assert case["cut_function_recomputed_matches"] is True
    c4 = gr["cycle4_tensor"]
    assert c4["dims"] == [4, 4, 4, 4]
    assert c4["norm_sq"] == "16"
    assert c4["balanced"] is True
    assert all(r["ok"] for r in c4["cut_ranks"])
    assert len(c4["cut_ranks"]) == 14
    ranks = {tuple(r["subset"]): r["rank"] for r in c4["cut_ranks"]}
    assert ranks[(0, 2)] == 16
    assert ranks[(1, 3)] == 16
    assert ranks[(0,)] == 4
    assert all(x["flat"] for x in c4["cut_flatness"])
    nc = RESULTS["definitions"]["noncrossing_counts"]["counts"]
    assert nc["k=3"] == {
        "bipartition_count": 3,
        "pair_count": 3,
        "crossing_pair_count": 0,
        "laminar_subset_count": 8,
        "nonlaminar_subset_count": 0,
    }
    assert nc["k=4"]["bipartition_count"] == 7
    assert nc["k=4"]["crossing_pair_count"] == 3
    assert nc["k=4"]["laminar_subset_count"] == 64
    assert nc["k=4"]["nonlaminar_subset_count"] == 64


def test_startup_search_recorded_and_sources_present():
    src = RESULTS["definitions"]["sources_and_status"]
    search = src["search_verification"]
    assert search["web_search_response_id_at_startup"] == "my08xr0nkbmq4s"
    keys = {s["key"] for s in src["sources"]}
    assert {"CVZ23", "SDW26", "ALP26", "ZUI26", "BCFLN26", "AL26",
            "STR87_88_91"}.issubset(keys)
    text = json.dumps(src)
    assert "Theorem I.1" in text
    assert "Corollary 8.10" in text
    assert "Theorem 3.22" in text
    assert "https://arxiv.org/abs/1709.07851" in text
    assert "https://arxiv.org/abs/2604.01386" in text
    assert "https://arxiv.org/abs/2601.21553" in text
    assert "https://arxiv.org/abs/2611.34664" in text
    assert "https://arxiv.org/abs/2604.18283" in text


def test_notes_contain_required_scope_and_honest_open_problems():
    text = (LANE / "notes.md").read_text()
    assert "my08xr0nkbmq4s" in text
    assert "Theorem 1" in text and "Theorem 8" in text
    assert "edge-rigidity" in text.lower() or "Edge-rigidity" in text
    assert "quantum-simplex" in text
    assert "omega>2" in text and "open" in text.lower()
    assert "R_tilde(U_3)" in text
    assert "not established" in text
    assert "no B-matched pair of distinct graph tensors" in text
    assert "no new universal spectral point" in text.lower()


def test_core_direct_recomputations():
    # Independent spot checks against core functions (not just the JSON).
    T, dims = core.matrix_mult_tensor(2, 1, 2)
    assert dims == (2, 2, 4)
    assert core.balanced_certificate(T, dims)["balanced"] is True
    # <2,1,2> is boundary d3 = d1*d2; check canonical boundary tensor equality
    Tb, dimsb = core.boundary_tensor(2, 2)
    assert dimsb == (2, 2, 4)
    # Boundary tensors are balanced; generic invertible non-unitary filter may
    # not be balanced, which is why the proof uses a scaled unitary.
    H = [[core.F(1), core.F(1)], [core.F(1), core.F(-1)]]
    assert core.scalar_identity_coefficient(core.mat_mul(H, core.mat_transpose(H))) == core.F(2)
    # Gamma arithmetic exact
    theta = (core.F(1, 3), core.F(1, 3), core.F(1, 3))
    assert core.gamma_quantum(theta) == (core.F(2, 3), core.F(2, 3), core.F(2, 3))
    assert sum(core.gamma_quantum(theta)) == 2
    # Graph reconstruction direct
    exps = {(0, 1): 1, (1, 2): 2, (2, 3): 1, (0, 3): 2}
    rec = core.reconstruct_edge_exponents(4, exps)
    assert rec["ok"] is True
    assert all(core.graph_cut_exponent(4, exps, int(m)) == int(rec["cut_exponents"][m])
               for m in rec["cut_exponents"])
