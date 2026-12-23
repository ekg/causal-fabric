"""Tests for Round-17 Wave-3 lane `round17_ca_level5`.

Exact integer/Fraction/GF(2) assertions only; no float certificates.  Checks
schema, manifest, determinism, no-sibling/no-random imports, model axioms and
the main exact certificates.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from fractions import Fraction
from pathlib import Path

import pytest

from experiments.round17_ca_level5 import core

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round17_ca_level5"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = ROOT / "tests" / "test_round17_ca_level5.py"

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
    allowed_lane = "experiments.round17_ca_level5"
    for path in (LANE_DIR / "core.py", LANE_DIR / "run_all.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith("experiments.") or alias.name.startswith(allowed_lane), (
                        f"sibling import {alias.name} in {path.name}")
                    assert alias.name != "random"
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                assert not mod.startswith("experiments.") or mod.startswith(allowed_lane), (
                    f"sibling from-import {mod} in {path.name}")
                for alias in node.names:
                    assert alias.name != "random"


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
    assert manifest["lane"] == "round17_ca_level5"
    assert manifest["owner"] == "round17-ca-level5"
    assert manifest["round"] == 17
    assert manifest["prefix"] == "R17CA5-"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round17_ca_level5.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round17_ca_level5.py"
    rp = LANE_DIR / manifest["results_file"]
    assert _sha256(rp) == manifest["results_sha256"]
    assert rp.stat().st_size == manifest["results_bytes"]
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), f"missing source {rel}"
        assert _sha256(p) == want, f"hash mismatch {rel}"
    for required in (
        "tests/test_round17_ca_level5.py",
        "experiments/round17_ca_level5/core.py",
        "experiments/round17_ca_level5/notes.md",
        "experiments/round17_ca_level5/claims.tsv",
        "experiments/round17_ca_level5/run_all.py",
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
        assert r["owner"] == "round17-ca-level5"
        assert r["round"] == "17"
        assert r["claim"].strip() and r["evidence"].strip()
        assert r["strongest_objection"].strip()


def test_determinism_committed_results_equal_rebuild(results):
    rebuilt = json.dumps(core.build_all(), indent=2, sort_keys=True) + "\n"
    assert rebuilt == RESULTS_PATH.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# Model L5 and cost functions
# ---------------------------------------------------------------------------


def test_model_axioms_and_conventions(results):
    conv = results["conventions"]
    assert conv["web_search_startup_response_id"] == "my0aesmydu2ots"
    axioms = conv["model_L5_axioms"]
    for key in ("A1_lattice", "A2_layers", "A3_boundary", "A4_additive",
                "A5_costs", "A6_realization", "A7_symmetry"):
        assert key in axioms and axioms[key].strip()
    assert conv["fields"]["no_floating_point"] is True
    assert conv["fields"]["no_randomness"] is True
    assert conv["fields"]["no_wall_clock"] is True
    assert conv["fields"]["no_sibling_lane_import"] is True
    assert "f_R(l,c,h)" in conv["eca_rule_convention"]


def test_cost_coordinate_formulas_exact():
    assert core.wire_cost(5, 1, 1) == 20
    assert core.wire_cost(5, 2, 1) == 30
    assert core.wire_cost(7, 1, 6) == 168
    assert core.cone_gate_read_count(1, 1) == 1
    assert core.cone_gate_read_count(1, 2) == 4
    assert core.cone_gate_read_count(1, 6) == 36
    assert core.cone_gate_read_count(2, 3) == 3 + 2 * 3 * 2
    # wire inequality on a direct small exhaustive set of N=5 presentations
    n = 5
    for R in (1, 2):
        positions = sorted(set(d % n for d in range(-R, R + 1)))
        for sub in range(1, 1 << len(positions)):
            p = 0
            for k, pos in enumerate(positions):
                if (sub >> k) & 1:
                    p |= 1 << pos
            for tau in range(1, 5):
                target = core.ppow_gf2(p, tau, n)
                rho = core.poly_signed_radius(target, n)
                assert tau * R >= rho
                assert core.wire_cost(n, R, tau) >= 2 * n * (rho + tau)


# ---------------------------------------------------------------------------
# R17CA5-01 spread/wire theorem
# ---------------------------------------------------------------------------


def test_spread_wire_theorem_and_checks(results):
    th = results["theorem_spread_wire"]
    assert th["status"] == "proved"
    assert "2N" in th["statement"] and "rho" in th["statement"]
    rt = results["rule150_resource_table"]
    assert rt["bridge_inequality_checks"] == 80
    assert rt["bridge_inequality_failures"] == 0
    assert rt["all_checks_pass"] is True


# ---------------------------------------------------------------------------
# Rule-150 resource table, spectra certificates and bridge functional
# ---------------------------------------------------------------------------


def test_rule150_spectrum_certificates(results):
    certs = results["rule150_resource_table"]["spectrum_certificates"]
    assert certs["5"]["d"] == 3 and certs["5"]["cuts_checked_per_pair"] == 1022
    assert certs["7"]["d"] == 7 and certs["7"]["cuts_checked_per_pair"] == 16382
    assert certs["11"]["d"] == 31 and certs["13"]["d"] == 21
    for n, cert in certs.items():
        assert cert["all_pairs_spectra_identical"] is True
        for pair in cert["pairs"]:
            assert pair["lambda_mismatches"] == 0
            assert pair["transfer_identity_P_T_times_P_d_minus_T_is_identity"] is True
    gs = results["gram_spot_checks"]
    assert gs["cuts_checked"] == 12
    assert gs["mismatches"] == 0
    assert gs["all_checks_pass"] is True
    # one explicit exact charpoly certificate
    c0 = gs["checks"][0]
    lam = c0["lambda"]
    for label in ("T1", "T2"):
        rec = c0[label]
        assert rec["rank_Q"] == 1 << lam
        assert rec["flat_identity_G2_eq_2N_minus_lam_G"] is True
        assert rec["charpoly"] == rec["predicted_charpoly"]
        assert rec["charpoly"][0] == 1


def test_rule150_resource_values_and_ties(results):
    rows = results["rule150_resource_table"]["rows"]
    by = {(r["N"], r["T"]): r for r in rows}
    r51 = by[(5, 1)]
    assert r51["member_A"]["cost_vector"]["D1"] == 1
    assert r51["member_A"]["cost_vector"]["V1"] == 5
    assert r51["member_A"]["cost_vector"]["K1"] == 1
    assert r51["member_A"]["cost_vector"]["W_min"] == 20
    assert r51["member_B"]["cost_vector"]["D1"] == 2
    assert r51["member_B"]["cost_vector"]["V1"] == 10
    assert r51["member_B"]["cost_vector"]["K1"] == 4
    assert r51["member_B"]["cost_vector"]["W_min"] == 30
    r71 = by[(7, 1)]
    assert r71["member_A"]["cost_vector"]["W_min"] == 28
    assert r71["member_B"]["cost_vector"]["D1"] == 6
    assert r71["member_B"]["cost_vector"]["W_min"] == 56
    assert r71["member_B"]["cost_vector"]["rho"] == 3
    # honest tie at N=7, T=2 vs 5
    r72 = by[(7, 2)]
    assert r72["member_A"]["cost_vector"]["W_min"] == 42
    assert r72["member_B"]["cost_vector"]["W_min"] == 42
    assert r72["member_A"]["cost_vector"]["D1"] == 2
    assert r72["member_B"]["cost_vector"]["D1"] == 5
    assert r72["member_B"]["cost_vector"]["argmin_R_tau"] == [2, 1]
    # N=11,13 partner radius-one depth not found within cap, W still exact
    assert by[(11, 1)]["member_B"]["cost_vector"]["D1"] is None
    assert by[(11, 1)]["member_B"]["cost_vector"]["W_min"] == 132
    assert by[(13, 1)]["member_B"]["cost_vector"]["W_min"] == 182


def test_causal_bridge_functional_axioms_and_gaps(results):
    cb = results["causal_bridge_functional"]
    assert cb["id"] == "R17CA5-02"
    for key in ("B1_presentation_min_and_symmetry", "B2_nonnegativity_and_identity",
                "B3_composition_subadditivity", "B4_static_blindness_separation",
                "B5_bridge_inequality"):
        assert key in cb["axioms"] and cb["axioms"][key].strip()
    ex = cb["exact_gap_examples"]
    assert ex["N5_T1_vs_T2"]["C_member_T1"] == {"D1": 1, "V1": 5, "K1": 1, "W": 20}
    assert ex["N5_T1_vs_T2"]["C_member_T2"] == {"D1": 2, "V1": 10, "K1": 4, "W": 30}
    assert ex["N5_T1_vs_T2"]["exact_separations"]["W_gap"] == 10
    assert ex["N7_T1_vs_T6"]["C_member_T6"] == {"D1": 6, "V1": 42, "K1": 36, "W": 56}
    assert ex["N7_T2_vs_T5_wire_tie"]["C_member_T5"]["W"] == 42


# ---------------------------------------------------------------------------
# No-go, censuses, obstruction register
# ---------------------------------------------------------------------------


def test_no_go_scoped_statement(results):
    ng = results["no_go"]
    assert ng["id"] == "R17CA5-03"
    assert ng["status"] == "proved"
    assert "B-factorizable" in ng["statement"] or "B(T)" in ng["statement"]
    assert "open" in ng["cut_determined_price_note"].lower()


def test_circulant_census(results):
    cc = results["circulant_census"]
    assert cc["all_size_le_2_and_dual"] is True
    expected = {2: (4, {"1": 4}), 3: (8, {"1": 8}), 4: (16, {"1": 16}),
                5: (27, {"1": 22, "2": 5}), 6: (58, {"1": 52, "2": 6}),
                7: (107, {"1": 86, "2": 21})}
    rows = {r["N"]: r for r in cc["rows"]}
    for n, (classes, hist) in expected.items():
        assert rows[n]["classes"] == classes
        assert rows[n]["class_size_histogram"] == hist
        assert rows[n]["max_class_size"] <= 2
        assert rows[n]["all_size2_pairs_are_duality_pairs"] is True
        assert rows[n]["non_duality_pairs"] == []
    dd5 = rows[5]["depth_difference_pairs"]
    assert len(dd5) == 1 and dd5[0]["members"] == [13, 19]
    assert dd5[0]["min_radius1_depth"] == [2, 1]
    dd7 = {tuple(x["members"]): x["min_radius1_depth"]
           for x in rows[7]["depth_difference_pairs"]}
    assert dd7[(67, 91)] == [1, 6]
    assert dd7[(25, 61)] == [4, 3]
    assert dd7[(37, 103)] == [2, 5]


def test_nonlinear_census(results):
    nl = results["nonlinear_census"]
    n3 = nl["N3"]
    assert n3["unique_tensors_across_T"] == 256
    assert n3["all_tensors_already_depth_1"] is True
    assert n3["min_depth_histogram"] == {"1": 256}
    assert n3["T1_complete_profile_classes"] == 72
    assert n3["T1_class_size_histogram"] == {"2": 16, "4": 56}
    assert n3["T1_classes_match_round17_ca_R17CA11_histogram"] is True
    n4 = nl["N4"]
    assert n4["unique_tensors_across_T"] == 457
    assert n4["min_depth_histogram"] == {"1": 256, "2": 201}
    assert n4["filter_signature_classes"] == 162
    assert n4["filter_mixed_depth_classes"] == 1
    assert n4["no_cross_depth_matched_complete_spectrum"] is True
    res = n4["mixed_classes_resolution"]
    assert len(res) == 1
    assert res[0]["cross_depth_full_profile_match_exists"] is False
    assert res[0]["full_profile_classes_among_members"] == 2
    dc = res[0]["distinguishing_cut"]
    assert dc is not None
    assert dc["rank_charpoly_depth1"][0] == 4
    assert dc["rank_charpoly_depth2"][0] == 2


def test_obstruction_register_and_provenance(results):
    reg = results["obstruction_register"]["register"]
    assert [r["id"] for r in reg] == [f"O{k}" for k in range(1, 9)]
    kinds = {r["id"]: r["kind"] for r in reg}
    assert "no-go" in kinds["O1"]
    assert kinds["O3"] == "honest gap"
    assert kinds["O7"] == "scope warning"
    open_q = results["obstruction_register"]["open_questions"]
    assert len(open_q) >= 3
    prov = results["provenance_sha256"]
    assert prov["ROUND17_BRIEF.md"]
    assert prov["experiments/round17_ca/notes.md"]
    assert prov["experiments/round17_regular/notes.md"]
