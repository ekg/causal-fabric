"""Tests for the Round-18 lane `round18_ca_nonlinear`.

Exact arithmetic assertions only; no float certificates.  Checks schema,
manifest hashes, determinism, no-sibling/no-random/no-clock imports, declared
models, the all-n theorems, exact bounded certificates, obstruction register
and primary-source provenance.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round18_ca_nonlinear import core, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round18_ca_nonlinear"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = ROOT / "tests" / "test_round18_ca_nonlinear.py"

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
    allowed_lane = "experiments.round18_ca_nonlinear"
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
    assert manifest["lane"] == "round18_ca_nonlinear"
    assert manifest["owner"] == "round18-ca-nonlinear"
    assert manifest["round"] == 18
    assert manifest["prefix"] == "R18CAN-"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round18_ca_nonlinear.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round18_ca_nonlinear.py"
    assert manifest["all_checks_passed"] is True
    assert manifest["claim_count"] == 13
    rp = LANE_DIR / manifest["results_file"]
    assert _sha256(rp) == manifest["results_sha256"]
    assert rp.stat().st_size == manifest["results_bytes"]
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), f"missing source {rel}"
        assert _sha256(p) == want, f"hash mismatch {rel}"
    for required in (
        "tests/test_round18_ca_nonlinear.py",
        "experiments/round18_ca_nonlinear/core.py",
        "experiments/round18_ca_nonlinear/sections.py",
        "experiments/round18_ca_nonlinear/run_all.py",
        "experiments/round18_ca_nonlinear/notes.md",
        "experiments/round18_ca_nonlinear/claims.tsv",
        "experiments/round18_ca_nonlinear/__init__.py",
    ):
        assert required in manifest["source_sha256"]


def test_claims_ledger_schema():
    with CLAIMS_PATH.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        assert reader.fieldnames == CLAIM_COLUMNS
        rows = list(reader)
    assert len(rows) == 13
    assert [r["id"] for r in rows] == [f"R18CAN-{k:02d}" for k in range(1, 14)]
    for r in rows:
        assert r["status"] in ALLOWED_STATUS
        assert r["owner"] == "round18-ca-nonlinear"
        assert r["round"] == "18"
        assert r["claim"].strip() and r["evidence"].strip()
        assert r["strongest_objection"].strip()


def test_determinism_committed_results_equal_rebuild(results):
    rebuilt = sections.build_all()
    blob = json.dumps(rebuilt, indent=2, sort_keys=True) + "\n"
    assert blob == RESULTS_PATH.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# Core exact arithmetic sanity
# ---------------------------------------------------------------------------


def test_core_gf2_polynomials_and_radii():
    p5 = core.rule150_polynomial(5)
    q5 = core.inverse_rule150_closed_form(5)
    assert p5 == 0b10011
    assert q5 == 0b01101
    assert core.poly_mul_gf2(p5, q5, 5) == 1
    assert core.signed_radius(p5, 5) == 1
    assert core.signed_radius(q5, 5) == 2
    p7 = core.rule150_polynomial(7)
    q7 = core.inverse_rule150_closed_form(7)
    assert core.support_list(q7, 7) == [0, 1, 3, 4, 6]
    assert core.poly_mul_gf2(p7, q7, 7) == 1
    assert core.signed_radius(q7, 7) == 3
    assert core.linear_transducer_stats(p5, 5)["min_states_q"] == 4
    assert core.linear_transducer_stats(q5, 5)["min_states_q"] == 16
    assert core.linear_transducer_stats(p7, 7)["min_states_q"] == 4
    assert core.linear_transducer_stats(q7, 7)["min_states_q"] == 64
    # n=4 is self-inverse
    assert core.rule150_polynomial(4) == core.inverse_rule150_closed_form(4)


def test_core_rule_maps_and_affine_2bit():
    # ECA rule 150 == linear Rule-150 map
    for n in (5, 7):
        assert core.eca_rule_map(150, n) == core.linear_global_map(core.rule150_polynomial(n), n)
    # ECA rule 1 AND is nonlinear; all 24 two-bit permutations are affine
    assert core.global_anf_degree(core.eca_rule_map(1, 5), 5) > 1
    perms = core.two_bit_permutations()
    assert len(perms) == 24
    assert all(core.affine_2bit_representation(p) is not None for p in perms)
    # Klein orbit identities
    assert set(core.klein_orbit(1)) == {1, 127, 128, 254}
    assert set(core.klein_orbit(24)) == {24, 231}
    assert set(core.klein_orbit(66)) == {66, 189}


def test_core_window_classes_for_nor_rule():
    table, k = core.local_rule_power_table(1, 1)
    assert table[(0, 0, 0)] == 1   # ECA rule 1 is NOR
    assert table[(1, 1, 1)] == 0
    stats = core.window_equivalence_stats(table, k, d=1)
    assert stats["num_states"] == 3
    assert stats["automaton_valid"] is True
    assert stats["all_reps_distinguished"] is True


def test_core_partitioned_layer_affinity():
    n = 4
    for perm in core.two_bit_permutations():
        for offset in (0, 1):
            assert core.is_global_affine(core.block_layer_global_map(perm, n, offset), n)
    info4 = core.partitioned_linear_closure(4)
    assert info4["group_size"] == 48
    assert info4["diameter"] == 3
    assert info4["P_in_group"] is True
    assert info4["P_min_depth"] == 3
    info8 = core.partitioned_linear_closure(8)
    assert info8["group_size"] == 3072
    assert info8["P_in_group"] is False
    assert info8["Q_in_group"] is False


# ---------------------------------------------------------------------------
# Results assertions
# ---------------------------------------------------------------------------


def test_conventions_and_theorems(results):
    conv = results["conventions"]
    for prefix in ("model_N_axioms", "model_T_axioms", "model_P_axioms"):
        assert prefix in conv and conv[prefix]
    assert conv["fields"]["no_floating_point"] is True
    assert conv["fields"]["no_randomness"] is True
    assert conv["fields"]["no_wall_clock"] is True
    assert conv["fields"]["no_sibling_lane_import"] is True
    assert conv["web_search_startup_response_ids"] == ["my0sjwf1u20wdt"]
    th = results["theorems"]
    for k in range(1, 14):
        tid = f"R18CAN-{k:02d}"
        assert tid in th and th[tid]["title"] and th[tid]["status"]
    for tid in ("R18CAN-02", "R18CAN-03", "R18CAN-04", "R18CAN-06", "R18CAN-07"):
        assert th[tid]["status"] == "proved"
    assert th["R18CAN-04"]["all_n"] is True
    assert th["R18CAN-06"]["all_n"] is True


def test_inverse_identity_and_transducer_certificates(results):
    inv = results["inverse_identity_certificates"]
    assert inv["n_checked"] == 38 and inv["failures"] == 0 and inv["all_checks_pass"]
    rows = {r["n"]: r for r in inv["rows"]}
    for n in (4, 5, 7, 8, 10, 11, 16, 32, 59):
        assert rows[n]["P_times_Q_is_one"] is True
        assert rows[n]["Q_signed_interval"] == [-((n - 1) // 2), (n - 1) // 2]
        assert rows[n]["ok"] is True
    tr = results["transducer_certificates"]
    assert tr["all_checks_pass"] is True
    trows = {r["n"]: r for r in tr["rows"]}
    assert trows[5]["P_min_states"] == 4 and trows[5]["Q_min_states"] == 16
    assert trows[7]["Q_min_states"] == 64
    assert trows[8]["Q_min_states"] == 64
    assert trows[10]["Q_min_states"] == 256
    assert trows[11]["Q_min_states"] == 1024
    assert trows[13]["Q_min_states"] == 4096
    assert trows[16]["Q_min_states"] == 16384
    assert trows[64]["Q_min_states"] == (1 << 62)
    for n in (5, 7, 8, 10, 11):
        assert trows[n]["sliding_window_machine_P"]["all_ok"] is True
        assert trows[n]["sliding_window_machine_Q"]["all_ok"] is True
        assert trows[n]["window_distinguish_P"]["all_2_to_L_distinguishable"] is True
        assert trows[n]["window_distinguish_Q"]["all_2_to_L_distinguishable"] is True


def test_nonlinear_state_example(results):
    cert = results["nonlinear_state_example_certificate"]
    assert cert["all_checks_pass"] is True
    rows = {r["rule"]: r for r in cert["rows"]}
    for r in (1, 127, 128, 254):
        assert rows[r]["min_states_window_classes"] == 3
        assert rows[r]["span_bits"] == 2
        assert rows[r]["automaton_valid"] is True
        assert rows[r]["all_reps_distinguished"] is True
    comps = {c["rule"]: c for c in cert["linear_comparisons"]}
    assert comps[45]["min_states_window_classes"] == 4
    assert comps[150]["min_states_window_classes"] == 4


def test_partitioned_certificates(results):
    part = results["partitioned_certificates"]
    assert part["all_checks_pass"] is True
    assert part["two_bit_permutation_count"] == 24
    assert part["affine_2bit_permutation_count"] == 24
    for row in part["layer_rows"]:
        assert row["ok"] is True
        assert row["nonaffine_layers_checked"] == 0
        assert row["depth2_nonaffine"] == 0
    grow = {r["n"]: r for r in part["linear_group_closure_rows"]}
    assert grow[4]["group_size"] == 48 and grow[4]["diameter"] == 3
    assert grow[4]["P_in_group"] is True and grow[4]["P_min_depth"] == 3
    assert grow[6]["group_size"] == 360
    assert grow[8]["group_size"] == 3072 and grow[8]["P_in_group"] is False
    assert grow[8]["Q_in_group"] is False
    assert grow[10]["group_size"] == 24480
    assert grow[10]["P_in_group"] is False and grow[10]["Q_in_group"] is False


def test_nonlinear_depth_certificates(results):
    cert = results["nonlinear_depth_certificates"]
    assert cert["all_checks_pass"] is True
    rows = {r["n"]: r for r in cert["rows"]}
    assert rows[5]["found_nonlinear_radius1_depth"] == 2
    assert rows[7]["found_nonlinear_radius1_depth"] == 6
    assert rows[8]["found_nonlinear_radius1_depth"] == 3
    assert rows[10]["found_nonlinear_radius1_depth"] == 5
    for n in (5, 7, 8, 10):
        assert rows[n]["witness_verified"] is True
        assert rows[n]["found_nonlinear_radius1_depth"] == rows[n]["additive_radius1_depth"]
        assert rows[n]["exact_all_deterministic_pinned"] is True
    assert rows[7]["additive_radius1_depth"] == 6
    assert rows[10]["additive_radius1_depth"] == 5
    r11 = cert["row_n11"]
    assert r11["found_nonlinear_radius1_depth"] is None
    assert r11["lower_bound"] == 10
    assert r11["additive_radius1_depth"] == 30
    assert r11["num_D2_ball"] == 2338
    assert r11["ok"] is True


def test_nonlinear_structure_certificates(results):
    cert = results["nonlinear_structure_certificates"]
    assert cert["all_checks_pass"] is True
    rows = {r["n"]: r for r in cert["rows"]}
    nonlin = {45, 75, 89, 101, 154, 166, 180, 210}
    assert set(rows[7]["nonlinear_rules"]) == nonlin
    assert set(rows[11]["nonlinear_rules"]) == nonlin
    assert rows[8]["nonlinear_rules"] == []
    assert rows[10]["nonlinear_rules"] == []
    assert set(rows[7]["affine_rules"]) == {15, 51, 85, 105, 150, 170, 204, 240}
    for r in cert["triple_rows"]:
        assert r["ok"] is True
        counts = r["affine_results_by_number_of_nonlinear_factors"]
        assert counts["1"] == 0 and counts["2"] == 0 and counts["3"] == 0
        assert counts["0"] > 0


def test_complete_spectrum_certificates(results):
    cert = results["complete_spectrum_certificates"]
    assert cert["all_checks_pass"] is True
    s3 = cert["n3"]
    assert s3["num_complete_B_classes"] == 72
    assert s3["num_klein_orbits"] == 72
    assert s3["non_local_unitary_merges"] == []
    assert s3["klein_orbit_size_histogram"] == {"2": 16, "4": 56}
    assert s3["each_orbit_inside_one_class"] is True
    s4 = cert["n4"]
    assert s4["complete_B_classes"] == 68
    assert s4["p3_classes"] == 68
    assert s4["p3_single_orbit_classes"] == 64
    assert s4["p3_candidate_classes"] == 4
    assert s4["refined_candidate_classes"] == 4
    assert s4["cuts_side_le_3"] == 92 and s4["cuts_side_4"] == 35
    merges = s4["non_local_unitary_merges"]
    assert len(merges) == 4
    assert [23, 232] in merges[0] and [77, 178] in merges[0]
    assert [24, 231] in merges[1] and [66, 189] in merges[1]


def test_power_pair_certificates(results):
    cert = results["power_pair_certificates"]
    assert cert["all_checks_pass"] is True
    rows = {(r["rule_a"], r["rule_b"]): r for r in cert["pair_rows"]}
    assert rows[(23, 77)]["iterates"][0]["B_equal"] is True
    assert rows[(24, 66)]["iterates"][0]["B_equal"] is True
    assert rows[(36, 126)]["iterates"][0]["B_equal"] is False
    assert rows[(43, 113)]["iterates"][0]["B_equal"] is True
    for row in rows.values():
        assert row["iterates"][0]["k"] == 2
        assert row["iterates"][0]["cuts_checked"] == 127
    mem = cert["memory_pair"]
    assert mem["24"]["min_states_delay2"] == 10
    assert mem["66"]["min_states_delay2"] == 8
    assert [s["num_states"] for s in mem["24"]["delay_sweep"]] == [10, 14, 20]
    assert [s["num_states"] for s in mem["66"]["delay_sweep"]] == [8, 10, 14]
    for r in ("24", "66"):
        assert mem[r]["ring_iterate_degree"] > 1
        for st in mem[r]["delay_sweep"]:
            assert st["automaton_valid"] is True
            assert st["all_reps_distinguished"] is True
    assert len(cert["merged_pair_delay1_states"]) == 8
    for row in cert["merged_pair_delay1_states"]:
        assert row["num_states"] == 4
        assert row["automaton_valid"] is True
        assert row["ok"] is True


def test_bridge_spot_and_summary(results):
    br = results["bridge_spot_certificates"]
    assert br["all_checks_pass"] is True
    rows = {(r["rule"], r["n"]): r for r in br["rows"]}
    assert rows[(150, 5)]["dependency_radius"] == 1
    for r in br["rows"]:
        assert r["communication_volume_min_formula"] == r["n"] * (2 * r["causal_area_min_formula"] + 1)
    s = results["summary"]
    assert s["check_count"] == len(s["checks"])
    assert s["checks_passed"] == s["check_count"]
    assert s["all_checks_passed"] is True
    assert all(c["ok"] for c in s["checks"])


def test_obstruction_register_and_sources(results):
    reg = results["obstruction_register"]
    assert [o["id"] for o in reg["register"]] == [f"O{k}" for k in range(1, 9)]
    assert len(reg["open_questions"]) >= 4
    srcs = {s["key"]: s for s in results["sources"]}
    assert srcs["HSMR2019"]["doi"] == "10.1016/j.amc.2019.03.060"
    assert "Theorem 4" in srcs["HSMR2019"]["used"]
    assert srcs["HSMR2019"]["response_id"] == "my0szki6ueg5os"
    assert "Proposition 51" in srcs["KARI2024"]["used"]
    assert "0604104" in srcs["MANADA_KASHYAP2006"]["url"]
    for s in results["sources"]:
        assert s.get("url") and s.get("response_id") and s.get("caveat")
    prov = results["provenance_sha256"]
    for rel in ("ROUND18_BRIEF.md",
                "experiments/round18_ca_spacetime/notes.md",
                "experiments/round17_ca/notes.md",
                "experiments/round17_ca_level5/notes.md",
                "experiments/round17_inverse/notes.md"):
        assert rel in prov
        assert _sha256(ROOT / rel) == prov[rel]
