"""Tests for Round-18 Wave-12 lane ``round18_spectral_support2``."""

from __future__ import annotations

import ast
import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

from experiments.round18_spectral_support2 import core, run_all, sections

ROOT = Path(__file__).resolve().parent.parent
LANE_DIR = ROOT / "experiments" / "round18_spectral_support2"


def _results():
    return json.loads((LANE_DIR / "data" / "results.json").read_text())


def _manifest():
    return json.loads((LANE_DIR / "manifest.json").read_text())


def _find_floats(obj, path="$"):
    found = []
    if type(obj) is float:
        found.append(path)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            found.extend(_find_floats(v, "%s.%s" % (path, k)))
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            found.extend(_find_floats(v, "%s[%d]" % (path, i)))
    return found


def test_static_hygiene_no_floats_no_sibling_imports():
    files = [
        LANE_DIR / "__init__.py",
        LANE_DIR / "core.py",
        LANE_DIR / "sections.py",
        LANE_DIR / "run_all.py",
    ]
    forbidden = {
        "random", "time", "datetime", "numpy", "scipy", "math",
        "decimal", "os", "sys", "subprocess", "socket", "secrets",
    }
    for path in files:
        tree = ast.parse(path.read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert alias.name.split(".")[0] not in forbidden
                    assert not alias.name.startswith("experiments.round17")
                    assert not alias.name.startswith("experiments.round18")
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    assert node.module.split(".")[0] not in forbidden
                    assert not node.module.startswith("experiments.round17")
                    assert not node.module.startswith("experiments.round18")
            elif isinstance(node, ast.Constant):
                assert not isinstance(node.value, float)


def test_no_float_text_in_owned_sources():
    for name in ("__init__.py", "core.py", "sections.py", "run_all.py", "notes.md", "claims.tsv"):
        text = (LANE_DIR / name).read_text()
        assert "float(" not in text


def test_committed_results_manifest_and_check_summary():
    results = _results()
    manifest = _manifest()
    assert results["lane"] == "round18_spectral_support2"
    assert results["prefix"] == "R18SSP2-"
    assert results["check_summary"]["failed"] == 0
    assert results["check_summary"]["total"] == 14
    assert results["check_summary"]["passed"] == 14
    assert manifest["failed_checks"] == []
    assert manifest["check_count"] == 14
    assert manifest["claim_count"] >= 12
    payload = (LANE_DIR / "data" / "results.json").read_bytes()
    assert manifest["results_sha256"] == hashlib.sha256(payload).hexdigest()
    assert manifest["results_bytes"] == len(payload)
    assert not _find_floats(results)
    text = payload.decode("utf-8")
    assert json.dumps(results, sort_keys=True, indent=2) + "\n" == text
    json.dumps(results, sort_keys=True, allow_nan=False)
    for rel, digest in manifest["owned_source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == digest, rel


def test_claims_prefix_and_columns():
    lines = [ln for ln in (LANE_DIR / "claims.tsv").read_text().splitlines() if ln.strip()]
    header = lines[0].split("\t")
    assert header[:3] == ["id", "claim", "status"]
    assert len(lines) - 1 >= 12
    for ln in lines[1:]:
        cols = ln.split("\t")
        assert cols[0].startswith("R18SSP2-")
        assert len(cols) == len(header)
        assert cols[2]


def test_results_declared_theorems_open_ledger_and_sections():
    results = _results()
    for name in ("SSP2-%d" % i for i in range(1, 10)):
        assert name in results["theorems"]
        assert results["theorems"][name]["status"]
    assert set(results["theorems"]) == set(sections.THEOREMS)
    ids = {p["id"] for p in results["open_problems"]}
    assert {"OPEN-SSP2-%d" % i for i in range(1, 11)}.issubset(ids)
    assert len(results["residual_risks"]) >= 10
    assert any("No priority or novelty" in x for x in results["residual_risks"])
    assert results["parameters"] == sections.DEFINITIONS["caps"]
    assert results["definitions"] == sections.DEFINITIONS
    assert "no unproved omega>2" in results["definitions"]["no_omega_claim"]
    assert results["theorems"]["SSP2-8"]["status"] == "proved_and_conditional"
    assert "open" in results["theorems"]["SSP2-9"]["status"]


def test_runner_build_and_checks_zero_failures():
    raw = run_all.build_raw()
    checks = run_all.run_checks(raw)
    failed = [c["id"] for c in checks if not c["passed"]]
    assert failed == []
    assert len(checks) == 14


def test_key_exact_values():
    r = _results()
    ex = r["exact_results"]
    prof = ex["catalogue_profiles"]
    assert len(prof) == 33
    assert prof["T_trivial"]["ranks"] == [4, 4, 16, 4, 16, 4, 4]
    assert prof["OA_plus"]["ranks"] == [4, 16, 16, 4, 16, 4, 4]
    assert prof["m0"]["ranks"] == [4, 12, 12, 4, 12, 4, 4]
    assert prof["m1"]["ranks"] == [4, 12, 12, 4, 12, 4, 4]
    assert prof["T_sk"]["ranks"] == [3, 3, 3]
    assert prof["S_prime"]["ranks"] == [3, 3, 3]
    assert prof["A_Z3^2_triv"]["ranks"] == [9, 9, 9]
    assert prof["T_D4_triv"]["ranks"] == [8, 8, 64, 8, 64, 8, 8]
    flat_rows = {x["tensor"]: x for x in ex["flat_evaluation"]["rows"]}
    assert flat_rows["T_trivial"]["uniform_all_M_theta"]["display"] == "18/7"
    assert flat_rows["T_trivial"]["uniform_pairs_M_theta"]["display"] == "10/3"
    assert flat_rows["OA_plus"]["uniform_all_M_theta"]["display"] == "20/7"
    assert flat_rows["Delta_4"]["uniform_all_M_theta"]["display"] == "2"
    assert flat_rows["Y_3"]["uniform_all_M_theta"]["display"] == "log2(3)"
    assert flat_rows["T_F2^3_triv"]["uniform_all_M_theta"]["display"] == "27/7"
    assert flat_rows["m0"]["theta_table"]["delta_3"]["M_theta"]["display"] == "log2(3) + 2"
    assert flat_rows["m0"]["theta_table"]["delta_3"]["identity_H_theta"]["display"] == "7/2"
    sup = ex["support_orbit_d2_w3"]
    assert sup["support_rows"]["neg_sum_lambda"]["D2_value"] == "-3/2"
    assert sup["support_rows"]["neg_sum_lambda"]["W3_value"] == "-2"
    assert sup["uniform_E_theta_D2"]["display"] == "1"
    assert sup["uniform_E_theta_W3"]["display"] == "log2(3) - 2/3"
    assert sup["purity_orbit_supremum"]["G_D2"] == "-3/2"
    assert sup["purity_orbit_supremum"]["G_W3"] == "-5/3"
    tr = ex["torus_region"]
    w = tr["m0_m1_explicit_witness"]
    assert w["party0_mask1_spec_m0"] == ["29/68", "97/340", "73/340", "5/68"]
    assert w["party0_mask1_spec_m1"] == ["133/340", "133/340", "37/340", "37/340"]
    cand = ex["candidate_invariant_audit"]
    assert cand["basis_determinant"] == "-5"
    cby = {x["candidate"]: x for x in cand["candidate_rows"]}
    assert cby["arithmetic_mean"]["witness"]["mean_uv"] == "8/3"
    assert cby["geometric_mean"]["witness"]["G_uv_cubed"] == 36
    assert cby["max_cut_rank"]["witness"]["max_x_times_max_y"] == 9
    assert cby["min_cut_rank"]["witness"]["min_u_plus_w"] == 3
    ss = ex["slice_separation"]
    assert ss["T_sk_S_prime"]["maxrank_T_sk"]["lower_bound"] == 2
    assert ss["T_sk_S_prime"]["maxrank_S_prime"]["lower_bound"] == 3
    assert ss["m0_m1"]["maxrank_Wperp_m0"]["lower_bound"] == 3
    assert ss["m0_m1"]["maxrank_Wperp_m1"]["lower_bound"] == 2
    ga = ex["group_algebra"]
    assert ga["walsh_hadamard"]["det_F"] == "16"
    assert ga["walsh_hadamard"]["Fourier_maps_A_trivial_to_16_Delta4"] is True
    assert ga["wedderburn"]["det_Phi"] == "4"
    assert ga["wedderburn"]["det_P"] == "-1"
    assert ga["wedderburn"]["Wedderburn_transpose_maps_A_pauli_to_4_M2"] is True
    assert ga["cyclotomic_z3sq"]["profile_ranks"] == [9, 9, 9]
    p4 = ex["p4_certificate"]
    assert p4["p4_in_full_moment_polytope"] is True
    assert p4["marginals_match"] is True


def test_core_log_lattice_and_cyc3_primitives():
    assert core.log_display(core.entropy_bits([F(1, 3), F(2, 3)])) == "log2(3) - 2/3"
    assert core.log_cmp(core.log2_int(27), core.log2_int(32)) < 0
    z = core.Cyc3(0, 1)
    assert z * z == core.Cyc3(-1, -1)
    assert core.cyc3_pow(z, 3) == core.Cyc3(1, 0)
    assert z.norm() == 1
    assert core.det_q([[2, 0], [0, 3]]) == F(6)
    assert core.rank_q([[1, 1, 0], [0, 1, 1], [1, 2, 1]]) == 2
