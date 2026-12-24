"""Tests for Round-18 lane ``round18_gauge_reformulation``."""

from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path

from experiments.round18_gauge_reformulation import core

ROOT = Path(__file__).resolve().parent.parent
LANE_DIR = ROOT / "experiments" / "round18_gauge_reformulation"


def _load_results():
    return json.loads((LANE_DIR / "data" / "results.json").read_text())


def _load_manifest():
    return json.loads((LANE_DIR / "manifest.json").read_text())


def _find_floats(obj, path="$"):
    found = []
    if type(obj) is float:
        found.append(path)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            found.extend(_find_floats(v, f"{path}.{k}"))
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            found.extend(_find_floats(v, f"{path}[{i}]"))
    return found


def test_static_hygiene_no_floats_no_sibling_imports():
    files = [LANE_DIR / "__init__.py", LANE_DIR / "core.py",
             LANE_DIR / "sections.py", LANE_DIR / "run_all.py"]
    forbidden = {"random", "time", "datetime", "numpy", "scipy", "math",
                 "decimal", "os", "sys", "subprocess", "socket", "secrets"}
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


def test_committed_results_manifest_and_check_summary():
    results = _load_results()
    manifest = _load_manifest()
    assert results["lane"] == "round18_gauge_reformulation"
    assert results["owner"] == "round18-gauge-reformulation"
    assert results["prefix"] == "R18GAUGE-"
    assert results["round"] == 18
    assert results["check_summary"]["failed"] == 0
    assert results["check_summary"]["passed"] == results["check_summary"]["total"] == 20
    assert all(c["passed"] for c in results["checks"])
    assert not _find_floats(results)
    raw = (LANE_DIR / "data" / "results.json").read_bytes()
    assert manifest["results_sha256"] == hashlib.sha256(raw).hexdigest()
    assert manifest["results_bytes"] == len(raw)
    assert manifest["failed_checks"] == []
    assert manifest["check_count"] == 20
    assert manifest["claim_count"] == 16
    for rel, digest in manifest["owned_source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == digest, rel


def test_exact_profiles_recomputed_against_stored():
    results = _load_results()
    ex = results["exact_results"]
    checks = [
        ("Delta4", core.unit_tensor(4, 3), ex["Delta4_M2"]["Delta4_profile"], [4, 4, 4]),
        ("M2", core.mm2_tensor(), ex["Delta4_M2"]["M2_profile"], [4, 4, 4]),
        ("T_trivial", core.twisted_tensor_4party("trivial"), ex["T_trivial_T_pauli"]["profiles"]["T_trivial"], [4, 4, 16, 4, 16, 4, 4]),
        ("T_pauli", core.twisted_tensor_4party("pauli"), ex["T_trivial_T_pauli"]["profiles"]["T_pauli"], [4, 4, 16, 4, 16, 4, 4]),
        ("OA_plus", core.oa_tensor(False), ex["OA"]["OA_plus_profile"], [4, 16, 16, 4, 16, 4, 4]),
        ("Y3", core.unit_tensor(3, 3), ex["Y3_U3"]["Y3_profile"], [3, 3, 3]),
        ("U3", core.u3_tensor(), ex["Y3_U3"]["U3_profile"], [3, 3, 3]),
        ("K4", core.k4_tensor(), ex["K4_D4_Q8"]["K4_profile"], [4, 4, 16, 4, 4, 4, 4]),
    ]
    for name, (T, dims), stored, expected_ranks in checks:
        prof = core.profile_report(T, dims, name)
        assert prof["ranks"] == expected_ranks
        assert prof["all_flat"] == stored["all_flat"]
        assert prof["ranks"] == stored["ranks"]
        assert [c["flat"] for c in prof["cuts"]] == [c["flat"] for c in stored["cuts"]]

    # D4 and Q8 support-512 group tensors, profile and non-flat mask 5
    mul_d4, inv_d4 = core._d4_table()
    mul_q8, inv_q8 = core._q8_table()
    Td4, dd = core.group_tensor(mul_d4, inv_d4)
    Tq8, dq = core.group_tensor(mul_q8, inv_q8)
    pd4 = core.profile_report(Td4, dd, "D4")
    pq8 = core.profile_report(Tq8, dq, "Q8")
    assert pd4["ranks"] == [8, 8, 20, 8, 8, 8, 8]
    assert pq8["ranks"] == pd4["ranks"]
    assert [c["flat"] for c in pd4["cuts"]] == [True, True, False, True, True, True, True]
    assert [c["flat"] for c in pq8["cuts"]] == [c["flat"] for c in pd4["cuts"]]


def test_p4_and_cvz_blindness_recomputed():
    results = _load_results()
    ex = results["exact_results"]
    p4 = core.p4_certificate()
    assert p4["all_singleton_marginals_match"]
    assert p4["normalization_sum_weights"] == "1"
    assert p4 == ex["p4_certificate"]
    d4m2 = core.p4_and_Delta4_M2_certificate()
    assert d4m2["B_matched"]
    assert d4m2["all_CVZ_values_2_bits_F4"]
    assert d4m2["CVZ_values_equal"]
    assert d4m2["Delta4_profile"]["ranks"] == [4, 4, 4]
    for weighting in d4m2["CVZ_Delta4"]["weightings"].values():
        assert weighting["bits_display"] == "2"
    assert d4m2["CVZ_M2"]["weightings"] == d4m2["CVZ_Delta4"]["weightings"]


def test_d2_w3_and_gauge_recomputed():
    results = _load_results()
    ex = results["exact_results"]
    d2w = core.d2_w_certificate()
    assert d2w["B_matched"]
    assert not d2w["D2_profile"]["all_flat"]
    assert d2w["D2_profile"]["ranks"] == [2, 2, 2]
    assert d2w["W3_profile"]["ranks"] == [2, 2, 2]
    assert d2w["lambda_sum"] == "3/2"
    assert d2w["lambda_sum_lt_2"]
    assert d2w["CVZ_uniform_theta_D2_bits"] == "1"
    assert d2w["CVZ_uniform_theta_W3_bits_dict"] == {"2": "-2/3", "3": "1"}
    assert d2w == ex["D2_W3"]
    # B is not GL-invariant: GHZ filtered by diag(1,sqrt2)^x3 gives D2 profile
    ghz_prof = core.profile_report(*core.ghz_tensor(3), "GHZ_3")
    assert ghz_prof["all_flat"]
    assert ghz_prof["ranks"] == [2, 2, 2]
    assert [c["flat"] for c in d2w["D2_profile"]["cuts"]] != [c["flat"] for c in ghz_prof["cuts"]]


def test_gl_equivalences_and_cocycle_family_recomputed():
    gl = core.gl_equivalence_certificates()
    assert gl["F_det"] != "0" and gl["Phi_det"] != "0" and gl["Transpose_permutation_P_det"] != "0"
    assert gl["F_squared_is_4I"]
    assert gl["Fourier_maps_A_trivial_to_16_Delta4"]
    assert gl["Wedderburn_maps_A_pauli_to_4_M2_mult"]
    assert gl["composed_maps_A_pauli_to_4_M2"]
    assert gl["Gauge_maps_A_alternating_to_A_trivial"]
    coc = core.cocycle_family_certificate()
    assert coc["all_B_flat_rank_4"]
    for kind in ("trivial", "pauli", "alternating"):
        assert coc["profiles"][kind]["ranks"] == [4, 4, 4]
        assert coc["profiles"][kind]["all_flat"]


def test_pt_rank_rigidity_and_spectator_filter_recomputed():
    dims = (4, 4, 4, 4)
    Ttr, _ = core.twisted_tensor_4party("trivial")
    Tpa, _ = core.twisted_tensor_4party("pauli")
    assert core.singleton_gram_balanced(Ttr, dims)["all_balanced"]
    assert core.singleton_gram_balanced(Tpa, dims)["all_balanced"]
    assert core.partial_transpose_rank(Ttr, dims, (0, 1), 1) == 4
    assert core.partial_transpose_rank(Tpa, dims, (0, 1), 1) == 16
    filt = core.diagonal_filter(4, [1, 2, 1, 1])
    Tf = core.apply_local_matrix(Ttr, dims, 2, filt)
    assert core.partial_transpose_rank(Tf, dims, (0, 1), 1) == 16


def test_coherent_constant_and_primary_sources():
    results = _load_results()
    coh = core.coherent_constant_certificate()
    assert coh["lower_ok"] and coh["upper_ok"] and coh["c_squared_gt_6"]
    assert coh["exact_integer_cube_bracket_lower"] == 3571652
    assert coh["exact_integer_cube_bracket_upper"] == 3571653
    assert coh == results["exact_results"]["coherent_constant"]
    for name, data in results["primary_sources"].items():
        for key in ("authors", "title", "version", "url", "used_labels", "caveats"):
            assert data[key]
        for rec in data["verified_ascii_snippet_sha256"]:
            assert hashlib.sha256(rec["snippet"].encode("utf-8")).hexdigest() == rec["sha256"]


def test_claims_prefix_and_open_ledger():
    results = _load_results()
    lines = [ln for ln in (LANE_DIR / "claims.tsv").read_text().splitlines() if ln.strip()]
    assert len(lines) - 1 == 16
    for ln in lines[1:]:
        assert ln.split("\t")[0].startswith("R18GAUGE-")
    ids = [o["id"] for o in results["open_problems"]]
    for i in range(1, 9):
        assert f"OPEN-G{i}" in ids
    assert any("No priority or novelty" in r for r in results["residual_risks"])
    assert results["theorems"]["G1_gauge_and_orbit_supremum"]["status"] == "proved"
