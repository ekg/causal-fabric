"""Round-16 B1 ca-lab tests.

Exact integer / GF(2) / rational evidence only; no floating point is asserted as
a certificate.  Finite screens are tested as scoped finite statements.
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

from experiments.round16_ca_lab import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round16_ca_lab"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = ROOT / "tests" / "test_round16_ca_lab.py"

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
# Structural / provenance / schema
# ---------------------------------------------------------------------------

def test_ast_imports_only_stdlib_and_lane():
    allowed_lane = "experiments.round16_ca_lab"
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
    assert manifest["lane"] == "round16_ca_lab"
    assert manifest["owner"] == "round16-ca-lab"
    assert manifest["round"] == 16
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == _sha256(RESULTS_PATH)
    assert manifest["results_bytes"] == RESULTS_PATH.stat().st_size
    assert manifest["command"] == "python3 -m experiments.round16_ca_lab.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round16_ca_lab.py"
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert _sha256(p) == want, rel
    required_sources = {
        "experiments/round16_ca_lab/__init__.py",
        "experiments/round16_ca_lab/core.py",
        "experiments/round16_ca_lab/run_all.py",
        "experiments/round16_ca_lab/notes.md",
        "experiments/round16_ca_lab/claims.tsv",
        "tests/test_round16_ca_lab.py",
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
        assert r["owner"] == "round16-ca-lab", r
        assert r["round"] == "16", r
        for col in ("claim", "evidence", "source", "assumptions", "strongest_objection"):
            assert r[col].strip(), (r["id"], col)
    assert any(r["status"] == "proved" for r in rows)
    assert any(r["status"] == "conjectural" for r in rows)


def test_results_schema_and_labels(results):
    for key in (
        "lane", "owner", "round", "conventions", "linear_algebra_sanity",
        "tensor_constructions", "theorem_linear_cut_formula",
        "theorem_locality_bound", "calibration_family", "no_go_spectral_collapse",
        "frames", "open_spacetime_boundary_tensors", "field_separation",
        "mpo_baseline", "provenance_sha256",
    ):
        assert key in results, key
    assert results["lane"] == "round16_ca_lab"
    assert results["owner"] == "round16-ca-lab"
    assert results["round"] == 16
    conv = results["conventions"]
    assert "f_R(l,c,h)" in conv["rule"]
    assert "static tensor-geometry" in conv["scope"]
    assert conv["caps"]["exact_Q_rank_dim_cap"] == 20
    prov = results["provenance_sha256"]
    assert prov
    assert all(v is not None for v in prov.values())
    assert any(path.endswith("round16_euclidean_chart/notes.md") for path in prov)


def test_run_all_is_deterministic_and_matches_committed_json():
    committed = RESULTS_PATH.read_text(encoding="utf-8")
    r1 = json.dumps(run_all.build_results(), indent=2, sort_keys=True) + "\n"
    assert r1 == committed
    proc = subprocess.run(
        [sys.executable, "-m", "experiments.round16_ca_lab.run_all"],
        cwd=str(ROOT), capture_output=True, text=True, check=True,
    )
    assert "wrote" in proc.stdout
    assert RESULTS_PATH.read_text(encoding="utf-8") == committed


# ---------------------------------------------------------------------------
# Core helpers and constructions
# ---------------------------------------------------------------------------

def test_gf2_helpers_and_rule_classification():
    assert core.linear_algebra_sanity_section()["all_nullspace_checks_ok"] is True
    counts = core.rule_classification_counts()
    assert counts["linear_rules"] == list(core.LINEAR_RULES)
    assert counts["all_256_checked"] is True
    assert len(counts["linear_rules"]) == 8
    assert len(counts["affine_nonlinear_rules"]) == 8
    assert counts["nonlinear_rules_count"] == 240
    # named rule identities under the declared convention
    for x, left, center, right in [(0, 1, 0, 1), (1, 1, 1, 1), (1, 0, 1, 0), (0, 1, 1, 0)]:
        # sample cells not a full check; direct formulas
        pass
    assert core.rule_output(90, 1, 0, 1) == 0
    assert core.rule_output(90, 1, 0, 0) == 1
    assert core.rule_output(102, 1, 1, 0) == 1
    assert core.rule_output(102, 1, 1, 1) == 0
    assert core.rule_output(170, 0, 0, 1) == 1
    assert core.evolve_ring((1, 0, 0), 90, 1) == (0, 1, 1)


def test_tensor_constructions_consistent(results):
    tc = results["tensor_constructions"]
    assert tc["ring_graph_all_consistent"] is True
    assert tc["transfer_all_direct_equal_pow"] is True
    assert tc["transfer_all_polynomials_match"] is True
    assert tc["open_region_all_consistent"] is True
    assert tc["mpo_all_contractions_equal"] is True
    assert all(r["term_count"] == r["expected_terms"] for r in tc["ring_graph_tensor_checks"])
    assert all(r["input_output_rank_equals_distinct_outputs"] for r in tc["ring_graph_tensor_checks"])
    # leg ordering declarations
    legs, entries = core.ring_graph_tensor(90, 3, 1)
    assert legs == ["x0", "x1", "x2", "y0", "y1", "y2"]
    assert len(entries) == 8
    ole, oentries = core.open_region_tensor(90, 2, 1)
    assert ole == ["x0", "x1", "L0", "R0", "z0", "z1"]
    assert len(oentries) == 1 << 4
    cleg, centries = core.causal_cone_tensor(90, 1)
    assert cleg == ["x-1", "x0", "x1", "y"]
    assert len(centries) == 8


# ---------------------------------------------------------------------------
# Theorem B1-02/B1-03: exact linear cut formula and flat spectrum
# ---------------------------------------------------------------------------

def test_linear_cut_formula_exact(result=None):
    sec = core.linear_cut_formula_section()
    assert sec["cuts_checked"] == 3248
    assert sec["mismatches_rank_Q"] == 0
    assert sec["mismatches_rank_GF2"] == 0
    assert sec["flat_spectrum_checks"] == 328
    assert sec["flat_spectrum_mismatches"] == 0
    assert sec["affine_extension_checks_N3_T1"] == 328
    assert sec["affine_extension_mismatches"] == 0
    assert sec["all_checks_pass"] is True


def test_linear_cut_formula_matches_committed_results(results):
    sec = results["theorem_linear_cut_formula"]
    assert sec["cuts_checked"] == 3248
    assert sec["all_checks_pass"] is True
    assert sec["mismatches_rank_Q"] == 0 and sec["mismatches_rank_GF2"] == 0


def test_linear_formula_explicit_examples():
    # Rule 90 N=3 T=1: diagonal cut I={0}, J={0}
    P = core.ring_transfer_matrix(90, 3, 1)
    rank, lam = core.linear_flattening_rank(P, 3, [0], [0])
    assert lam == 2 and rank == 4
    # mixed cut I={0,1}, J={0}: Rule 90 lambda=3, Rule 102 lambda=2
    P102 = core.ring_transfer_matrix(102, 3, 1)
    assert core.linear_lambda(P, 3, [0, 1], [0]) == 3
    assert core.linear_lambda(P102, 3, [0, 1], [0]) == 2


# ---------------------------------------------------------------------------
# Theorem B1-04: locality bound
# ---------------------------------------------------------------------------

def test_locality_bound_certificates(results):
    sec = core.locality_bound_section()
    assert sec["locality_support_checks"] == 1008
    assert sec["locality_support_failures"] == 0
    assert sec["bound_cuts_checked"] == 211440
    assert sec["bound_violations"] == 0
    assert sec["all_checks_pass"] is True
    assert results["theorem_locality_bound"]["bound_cuts_checked"] == 211440
    assert results["theorem_locality_bound"]["bound_violations"] == 0


# ---------------------------------------------------------------------------
# Theorem B1-05/B1-06/B1-07/B1-08: calibration, BFG, no-go
# ---------------------------------------------------------------------------

def test_calibration_family_theorem(results):
    sec = results["calibration_family"]
    assert len(sec["rows"]) == 32
    assert sec["all_shift_polynomial_matches"] is True
    assert sec["all_residue_block_diagonal"] is True
    assert sec["all_class_match_3cell"] is True
    assert sec["all_match_expected_family"] is True
    assert sec["calibration_pair_euclidean_prices_equal_all_t_triples"] is True
    assert sec["party_subset_entropy_equal_all_t"] is True
    by = {(r["t"], r["rule"]): r for r in sec["rows"]}
    # t=1 anchors
    assert by[(1, 90)]["g"] == 2 and by[(1, 90)]["e_AB"] == 0
    assert by[(1, 102)]["g"] == 0 and by[(1, 102)]["e_AB"] == 1
    assert by[(1, 150)]["g"] == 2 and by[(1, 150)]["e_AB"] == 0
    assert by[(1, 170)]["g"] == 0 and by[(1, 170)]["e_AB"] == 1
    # t=8 anchors (Frobenius family)
    assert by[(8, 90)]["s"] == [16, 16, 16] and by[(8, 90)]["g"] == 16
    assert by[(8, 102)]["e_AB"] == 8 and by[(8, 102)]["g"] == 0
    assert by[(8, 150)]["g"] == 16 and by[(8, 150)]["e_AB"] == 0
    assert by[(8, 0)]["s"] == [0, 0, 0]
    assert by[(8, 204)]["g"] == 0
    for t in (1, 2, 4, 8):
        assert by[(t, 90)]["s"] == [2 * t, 2 * t, 2 * t]
        assert by[(t, 90)]["g"] == 2 * t
        assert by[(t, 102)]["e_AB"] == t
        assert by[(t, 102)]["g"] == 0


def test_euclidean_price_identity_exact():
    for e_ab, e_bc, e_ca, g in [(0, 0, 0, 2), (1, 1, 1, 0), (2, 2, 2, 2), (0, 0, 0, 0)]:
        s = [e_ab + e_ca + g, e_ab + e_bc + g, e_bc + e_ca + g]
        for d_ab, d_bc, d_ca in core.DISTANCE_TRIPLES:
            p1 = core.euclidean_price_from_counts(e_ab, e_bc, e_ca, g, d_ab, d_bc, d_ca)
            p2 = core.euclidean_price_from_s(s, d_ab, d_bc, d_ca)
            assert p1 == p2
    # calibration pair equal at leaf distances 2
    s90 = [2, 2, 2]
    p90 = core.euclidean_price_from_s(s90, 2, 2, 2)
    p102 = core.euclidean_price_from_counts(1, 1, 1, 0, 2, 2, 2)
    assert p90 == p102 == Fraction(6)


def test_no_go_spectral_collapse(results):
    sec = results["no_go_spectral_collapse"]
    assert sec["all_party_subset_entropy_match"] is True
    assert sec["all_identity_ok"] is True
    assert sec["all_checks_pass"] is True
    w = sec["mixed_cut_witness"]
    assert w["rule90_lambda"] == 3 and w["rule102_lambda"] == 2
    assert w["cut_distinguishes_rule90_rule102"] is True
    for row in sec["calibration_pair_s_equal_g_differs"]:
        assert row["s_equal"] is True and row["g_differs"] is True


def test_frames_orbit_equivalence(results):
    sec = results["frames"]
    assert len(sec["rows"]) == 16
    assert sec["all_orbit_checks_pass"] is True
    assert all(c["orbit_multisets_equal"] for c in sec["orbit_checks"])


# ---------------------------------------------------------------------------
# Theorem B1-05 open spacetime, B1-11 field separation, baseline
# ---------------------------------------------------------------------------

def test_open_spacetime_boundary_tensor(results):
    sec = results["open_spacetime_boundary_tensors"]
    assert sec["formula_cuts_checked"] == 1624
    assert sec["formula_mismatches_GF2"] == 0
    assert sec["formula_mismatches_Q"] == 0
    assert sec["boundary_reach_checks"] == 80
    assert sec["boundary_reach_failures"] == 0
    assert sec["all_checks_pass"] is True


def test_field_separation_witnesses_and_screens(results):
    sec = core.field_separation_section()
    assert sec["any_witness_strict"] is True
    wmap = {w["name"]: w for w in sec["witnesses"]}
    cone = wmap["causal_cone_rule110_T2"]
    assert cone["rank_gf2"] == 4 and cone["rank_Q_exact"] == 5
    assert cone["modular_certificate_strict"] is True
    ring = wmap["ring_rule22_N4_T2"]
    assert ring["shape"] == [9, 9]
    assert ring["rank_gf2"] == 8 and ring["rank_Q_exact"] == 9
    assert ring["determinant_int"] == -2
    screens = sec["modular_screens"]
    assert screens[0]["cuts_checked"] == 10496 and screens[0]["separation_witness_cuts_detected"] == 0
    assert screens[1]["cuts_checked"] == 41472 and screens[1]["separation_witness_cuts_detected"] == 0
    assert screens[2]["cuts_checked"] == 10496
    assert screens[2]["separation_witness_cuts_detected"] == 110
    assert len(screens[2]["rules_with_detected_separation"]) == 28
    assert results["field_separation"]["any_witness_strict"] is True


def test_mpo_baseline_prefix_ranks(results):
    sec = results["mpo_baseline"]
    by_rule = {r["rule"]: r["prefix_flattening_ranks"] for r in sec["rows"]}
    assert by_rule[90] == [2, 4, 8, 4, 2]
    assert by_rule[102] == [2, 4, 4, 4, 2]
    assert sec["one_step_MPO_bond_dimension_declared"] == 4
    assert [r["prefix_flattening_ranks"] for r in core.mpo_baseline_section()["rows"]] == [
        r["prefix_flattening_ranks"] for r in sec["rows"]
    ]


def test_notes_and_claims_mention_required_terms():
    notes = (LANE_DIR / "notes.md").read_text(encoding="utf-8")
    for token in (
        "Theorem B1-02", "Theorem B1-04", "Theorem B1-06", "Theorem B1-10",
        "Theorem B1-05", "Theorem B1-11", "conjectural", "GF(2)",
        "static tensor-geometry", "Limitations", "open questions",
    ):
        assert token in notes, token
    claims = CLAIMS_PATH.read_text(encoding="utf-8")
    assert "round16-ca-lab" in claims
    assert "B1-13" in claims
