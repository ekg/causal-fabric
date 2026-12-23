"""Tests for the Round-18 lane `round18_ca_spacetime`.

Exact arithmetic assertions only; no float certificates.  Checks schema,
manifest, determinism, no-sibling/no-random/no-clock imports, declared model,
the all-n theorem values, exact bounded certificates, no-go and provenance.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round18_ca_spacetime import core, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round18_ca_spacetime"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = ROOT / "tests" / "test_round18_ca_spacetime.py"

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
# Structural / provenance / schema
# ---------------------------------------------------------------------------


def test_ast_imports_only_stdlib_and_lane():
    allowed_lane = "experiments.round18_ca_spacetime"
    forbidden = {"random", "time", "datetime", "numpy", "scipy", "secrets"}
    for path in (LANE_DIR / "core.py", LANE_DIR / "sections.py", LANE_DIR / "run_all.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert alias.name not in forbidden, f"forbidden import {alias.name} in {path.name}"
                    assert not alias.name.startswith("experiments.") or alias.name.startswith(allowed_lane), (
                        f"sibling import {alias.name} in {path.name}")
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                assert mod not in forbidden, f"forbidden import {mod} in {path.name}"
                assert not mod.startswith("experiments.") or mod.startswith(allowed_lane), (
                    f"sibling from-import {mod} in {path.name}")
                for alias in node.names:
                    assert alias.name not in forbidden


def test_results_json_has_no_float_literals():
    def walk(node, path=""):
        assert not isinstance(node, float), f"float value at {path}"
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, f"{path}.{k}")
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]")
    walk(json.loads(RESULTS_PATH.read_text(encoding="utf-8")))


def test_manifest_hashes_match_committed_files():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round18_ca_spacetime"
    assert manifest["owner"] == "round18-ca-spacetime"
    assert manifest["round"] == 18
    assert manifest["prefix"] == "R18CA-"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round18_ca_spacetime.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round18_ca_spacetime.py"
    assert manifest["all_checks_passed"] is True
    assert manifest["claim_count"] == 11
    rp = LANE_DIR / manifest["results_file"]
    assert _sha256(rp) == manifest["results_sha256"]
    assert rp.stat().st_size == manifest["results_bytes"]
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), f"missing source {rel}"
        assert _sha256(p) == want, f"hash mismatch {rel}"
    for required in (
        "tests/test_round18_ca_spacetime.py",
        "experiments/round18_ca_spacetime/core.py",
        "experiments/round18_ca_spacetime/sections.py",
        "experiments/round18_ca_spacetime/run_all.py",
        "experiments/round18_ca_spacetime/notes.md",
        "experiments/round18_ca_spacetime/claims.tsv",
        "experiments/round18_ca_spacetime/__init__.py",
    ):
        assert required in manifest["source_sha256"]


def test_claims_ledger_schema():
    with CLAIMS_PATH.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        assert reader.fieldnames == CLAIM_COLUMNS
        rows = list(reader)
    assert len(rows) == 11
    assert [r["id"] for r in rows] == [f"{k:02d}" for k in range(1, 12)]
    for r in rows:
        assert r["status"] in ALLOWED_STATUS
        assert r["owner"] == "round18-ca-spacetime"
        assert r["round"] == "18"
        assert r["claim"].strip() and r["evidence"].strip()
        assert r["strongest_objection"].strip()


def test_determinism_committed_results_equal_rebuild(results):
    rebuilt = json.dumps(sections.build_all(), indent=2, sort_keys=True) + "\n"
    assert rebuilt == RESULTS_PATH.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# Core exact arithmetic sanity
# ---------------------------------------------------------------------------


def test_core_gf2_polynomial_and_radii():
    # Rule 150 n=5: P = 1+S+S^4; explicit check closed form Q = 1+S^2+S^3.
    p5 = core.rule150_polynomial(5)
    q5 = core.inverse_rule150_closed_form(5)
    assert p5 == 0b10011
    assert q5 == 0b01101
    assert core.poly_mul_gf2(p5, q5, 5) == 1
    assert core.signed_radius(p5, 5) == 1
    assert core.signed_radius(q5, 5) == 2
    # n=7: Q support {0,1,3,4,6}, radius 3.
    p7 = core.rule150_polynomial(7)
    q7 = core.inverse_rule150_closed_form(7)
    assert core.support_list(q7, 7) == [0, 1, 3, 4, 6]
    assert core.poly_mul_gf2(p7, q7, 7) == 1
    assert core.signed_radius(q7, 7) == 3
    # Predicted support mask equals the closed form for declared n.
    for n in (5, 7, 8, 10, 11, 13, 16, 25, 32):
        assert core.inverse_rule150_closed_form(n) == core.predicted_inverse_support_mask(n)
        assert core.signed_radius(core.inverse_rule150_closed_form(n), n) == (n - 1) // 2
    # n=4 is the self-inverse exception.
    assert core.rule150_polynomial(4) == core.inverse_rule150_closed_form(4)


def test_lambda_transfer_formula_matches_flattening_rank():
    # Independent cross-check: rank_Q of the flattening equals 2^{lambda} on
    # declared cuts of n=5 for both members of the matched pair.
    n = 5
    for P in (core.rule150_polynomial(n), core.inverse_rule150_closed_form(n)):
        rows = core.circulant_rows(P, n)
        for cut in (1, 2, 3, 7, 9, 11, 15, 21, 31):
            I, J = core.cut_to_IJ(n, cut)
            lam = core.lambda_transfer_rows(rows, n, I, J)
            M = core.flattening_matrix(P, n, cut)
            assert core.rank_rational(M) == (1 << lam)


# ---------------------------------------------------------------------------
# Model, all-n theorems and exact bounded certificates
# ---------------------------------------------------------------------------


def test_conventions_and_theorems(results):
    conv = results["conventions"]
    for key in ("G1_lattice", "G2_layers", "G3_boundary", "G4_graph_tensors",
                "G5_cost_coordinates", "G6_minima", "G7_symmetry_and_labeling"):
        assert key in conv["model_G_axioms"] and conv["model_G_axioms"][key].strip()
    assert conv["fields"]["no_floating_point"] is True
    assert conv["fields"]["no_randomness"] is True
    assert conv["fields"]["no_wall_clock"] is True
    assert conv["fields"]["no_sibling_lane_import"] is True
    assert conv["web_search_startup_response_ids"] == ["my0rrwuu8istqy", "my0rs0n5scrtxh"]
    th = results["theorems"]
    for tid in ("R18CA-01", "R18CA-02", "R18CA-03", "R18CA-04",
                "R18CA-05", "R18CA-06", "R18CA-07", "R18CA-08",
                "R18CA-09", "R18CA-10", "R18CA-11"):
        assert tid in th and th[tid]["title"] and th[tid]["status"]
    assert th["R18CA-02"]["status"] == "proved"
    assert th["R18CA-04"]["status"] == "proved"
    assert th["R18CA-05"]["status"] == "proved"
    assert th["R18CA-06"]["status"] == "proved"


def test_rho_formula_certificates(results):
    rc = results["rho_formula_certificates"]
    assert rc["n_checked"] == 38
    assert rc["failures"] == 0
    assert rc["all_checks_pass"] is True
    rows = {r["n"]: r for r in rc["rows"]}
    for n, rho_q in ((5, 2), (7, 3), (8, 3), (10, 4), (11, 5),
                     (13, 6), (32, 15), (59, 29)):
        assert n in rows
        assert rows[n]["rho_P"] == 1
        assert rows[n]["rho_Q"] == rho_q
        assert rows[n]["rho_formula_value"] == (n - 1) // 2
        assert rows[n]["support_count_Q"] == 2 * rows[n]["k"] + 1
        assert rows[n]["inverse_identity_checked"] is True
        assert rows[n]["support_matches_predicted"] is True
        assert rows[n]["ok"] is True
    assert rows[4]["distinct_P_Q"] is False
    assert rows[5]["distinct_P_Q"] is True


def test_spectrum_and_gram_certificates(results):
    spec = results["spectrum_certificates"]
    assert spec["all_checks_pass"] is True
    assert spec["total_lambda_mismatches"] == 0
    ex = {r["n"]: r for r in spec["exhaustive"]}
    assert ex[5]["cuts_checked"] == 1022
    assert ex[7]["cuts_checked"] == 16382
    assert ex[5]["all_equal"] and ex[7]["all_equal"]
    assert ex[5]["max_lambda"] == 5 and ex[7]["max_lambda"] == 7
    samp = {r["n"]: r for r in spec["sampled"]}
    for n in (8, 10, 11, 13, 14, 16):
        assert n in samp and samp[n]["all_equal"] is True
        assert samp[n]["lambda_mismatches"] == 0
    gram = results["gram_spot_checks"]
    assert gram["cuts_checked"] == 172
    assert gram["lambda_mismatches"] == 0
    assert gram["flat_failures"] == 0
    assert gram["rank_failures"] == 0
    assert gram["all_checks_pass"] is True
    assert len(gram["examples"]) == 8
    for exrow in gram["examples"]:
        assert exrow["rank_Q"] == (1 << exrow["lambda"])
        assert exrow["flat_identity_G2_eq_2_to_n_minus_lambda_times_G"] is True
        assert exrow["charpoly_P"] == exrow["charpoly_Q"]
        assert exrow["charpoly_P"] == exrow["predicted_charpoly"]
        assert exrow["charpoly_P"][0] == 1


def test_depth_certificates(results):
    dc = results["depth_certificates"]
    assert dc["all_checks_pass"] is True
    assert dc["failures"] == 0
    rows = {r["n"]: r for r in dc["rows"]}
    expected = {
        5: 2, 7: 6, 8: 3, 10: 5, 11: 30, 13: 20, 14: 13,
        16: 7, 17: 14, 20: 11, 31: 30, 32: 15, 64: 31,
    }
    for n, val in expected.items():
        assert rows[n]["min_depth_P_additive_radius1"] == 1
        assert rows[n]["min_depth_Q_additive_radius1"] == val
        assert rows[n]["min_depth_Q_additive_radius1"] >= rows[n]["rho_Q"] == (n - 1) // 2
        assert rows[n]["ok"] is True
    assert dc["pinned_all_deterministic_n"] == [5, 8, 16, 32, 64]


def test_resource_separation_and_honest_ties(results):
    rt = results["resource_separation_table"]
    rows = {r["n"]: r for r in rt["rows"]}
    # Exact values for n=5
    r5 = rows[5]
    assert r5["rho_P"] == 1 and r5["rho_Q"] == 2
    assert r5["causal_area_min_P"] == 1 and r5["causal_area_min_Q"] == 2
    assert r5["one_layer_min_radius_P"] == 1 and r5["one_layer_min_radius_Q"] == 2
    assert r5["communication_volume_min_P"] == 15
    assert r5["communication_volume_min_Q"] == 25
    assert r5["depth_lower_bound_Q_by_range_cap"] == {"1": 2, "2": 1, "3": 1}
    assert r5["communication_volume_lower_bound_at_R0_1_P"] == 15
    assert r5["communication_volume_lower_bound_at_R0_1_Q"] == 30
    assert r5["spacetime_volume_lower_bound_at_R0_1_P"] == 5
    assert r5["spacetime_volume_lower_bound_at_R0_1_Q"] == 10
    assert r5["cumulative_interlayer_memory_lower_bound_at_R0_1_P"] == 0
    assert r5["cumulative_interlayer_memory_lower_bound_at_R0_1_Q"] == 5
    # Honest ties without range cap
    assert r5["spacetime_volume_unbounded_range_tie"] is True
    assert r5["spacetime_volume_unbounded_range_P"] == r5["spacetime_volume_unbounded_range_Q"] == 5
    assert r5["peak_interlayer_memory_unbounded_range_tie"] is True
    assert r5["peak_interlayer_memory_unbounded_range_P"] == 0
    assert r5["peak_interlayer_memory_unbounded_range_Q"] == 0
    # n=64 exact formulas
    r64 = rows[64]
    assert r64["rho_Q"] == 31
    assert r64["causal_area_min_Q"] == 31
    assert r64["communication_volume_min_P"] == 192
    assert r64["communication_volume_min_Q"] == 4032
    assert r64["depth_lower_bound_Q_by_range_cap"] == {"1": 31, "2": 16, "3": 11}
    assert rt["tie_coordinates"] == [
        "spacetime_volume_without_range_cap",
        "peak_interlayer_memory_without_range_cap",
    ]
    # All rows satisfy exact formulas
    for n, r in rows.items():
        assert r["rho_Q"] == (n - 1) // 2
        assert r["communication_volume_min_P"] == 3 * n
        assert r["communication_volume_min_Q"] == n * (2 * ((n - 1) // 2) + 1)
        for R0 in (1, 2, 3):
            assert r["depth_lower_bound_Q_by_range_cap"][str(R0)] == (
                ((n - 1) // 2 + R0 - 1) // R0
            )


def test_power_execution_certificates(results):
    pe = results["power_execution_certificates"]
    assert pe["all_checks_pass"] is True
    rows = {r["n"]: r for r in pe["rows"]}
    assert rows[7]["rho_P_power_k_equals_k_mismatches"] == 0
    assert rows[7]["listed_first_powers"][0] == {
        "k": 1, "rho_P_power_k": 1, "rho_Q_power_k": 3, "rho_P_equals_k": True,
    }
    assert rows[7]["listed_first_powers"][1]["rho_P_power_k"] == 2
    assert rows[7]["listed_first_powers"][1]["rho_Q_power_k"] == 2
    assert rows[64]["powers_checked_to_k"] == 31


def test_no_go_and_obstruction_register(results):
    ng = results["no_go"]
    assert ng["id"] == "R18CA-06"
    assert ng["status"] == "proved"
    q = ng["quantitative_bounds_on_shared_B"]
    assert "<= 1" in q["any_spectral_lower_bound_on_causal_area"]
    assert "floor((n-1)/2)" in q["any_spectral_upper_bound_on_causal_area"]
    assert "open" in ng["cut_determined_price_note"].lower()
    assert len(ng["matched_spectral_resources"]) >= 4
    reg = results["obstruction_register"]["register"]
    assert [r["id"] for r in reg] == [f"O{k}" for k in range(1, 9)]
    kinds = {r["id"]: r["kind"] for r in reg}
    assert "no-go" in kinds["O1"]
    assert "bridge" in kinds["O2"]
    assert "tie" in kinds["O3"]
    assert "gap" in kinds["O4"]
    assert "caps" in kinds["O5"]
    assert len(results["obstruction_register"]["open_questions"]) >= 4


def test_sources_and_provenance(results):
    srcs = {s["key"]: s for s in results["sources"]}
    assert srcs["HSMR2019"]["doi"] == "10.1016/j.amc.2019.03.060"
    assert "Theorem 4" in srcs["HSMR2019"]["used"]
    assert srcs["HSMR2019"]["response_id"] == "my0rslyprs3506"
    assert srcs["MOW1984"]["doi"] == "10.1007/BF01223745"
    assert srcs["PIROLI2020"]["doi"] == "10.1103/PhysRevLett.125.190402"
    assert "2007.15371" in srcs["PIROLI2020"]["url"]
    assert srcs["SHIDUANVIDAL2006"]["doi"] == "10.1103/PhysRevA.74.022320"
    assert srcs["HEDLUND1969"]["doi"] == "10.1007/BF01691062"
    assert srcs["WOLFRAM1984"]["doi"] == "10.1016/0167-2789(84)90245-8"
    for s in results["sources"]:
        assert s.get("url") and s.get("response_id")
        assert "caveat" in s
    prov = results["provenance_sha256"]
    for rel in ("ROUND18_BRIEF.md",
                "experiments/round17_ca/notes.md",
                "experiments/round17_inverse/notes.md",
                "experiments/round17_ca_level5/notes.md"):
        assert rel in prov
        assert _sha256(ROOT / rel) == prov[rel]


def test_summary_all_checks_pass(results):
    s = results["summary"]
    assert s["check_count"] == len(s["checks"])
    assert s["checks_passed"] == s["check_count"]
    assert s["all_checks_passed"] is True
    assert all(c["ok"] for c in s["checks"])
