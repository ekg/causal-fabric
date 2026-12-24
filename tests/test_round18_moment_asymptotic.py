"""Tests for Round-18 wave-4 lane ``round18_moment_asymptotic``."""

from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path

from experiments.round18_moment_asymptotic import core, sections

ROOT = Path(__file__).resolve().parent.parent
LANE_DIR = ROOT / "experiments" / "round18_moment_asymptotic"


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


def test_no_float_literals_in_owned_sources():
    for name in ("__init__.py", "core.py", "sections.py", "run_all.py", "notes.md", "claims.tsv"):
        text = (LANE_DIR / name).read_text()
        assert "float(" not in text


def test_committed_results_manifest_and_check_summary():
    results = _results()
    manifest = _manifest()
    assert results["lane"] == "round18_moment_asymptotic"
    assert results["prefix"] == "R18MAS-"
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
    # canonical deterministic serialization
    text = payload.decode("utf-8")
    assert json.dumps(results, sort_keys=True, indent=2) + "\n" == text
    json.dumps(results, sort_keys=True, allow_nan=False)
    # every owned source hash matches the manifest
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
        assert cols[0].startswith("R18MAS-")
        assert len(cols) == len(header)
        assert cols[2]


def test_results_declared_theorems_and_open_ledger():
    results = _results()
    for name in ("MAS-1", "MAS-2", "MAS-3", "MAS-4", "MAS-5", "MAS-6", "MAS-7"):
        assert name in results["theorems"]
        assert results["theorems"][name]["status"]
    ids = {p["id"] for p in results["open_problems"]}
    assert {
        "OPEN-MAS1", "OPEN-MAS2", "OPEN-MAS3", "OPEN-MAS4",
        "OPEN-MAS5", "OPEN-MAS6", "OPEN-MAS7", "OPEN-MAS8",
    }.issubset(ids)
    assert len(results["residual_risks"]) >= 8
    joined = " ".join(results["residual_risks"])
    assert "No priority or novelty" in joined
    assert len(results["startup_web_search"]) >= 2
    assert len(results["startup_fetch_content"]) >= 4


def test_primary_sources_versions_urls_and_snippet_hashes():
    results = _results()
    src = results["primary_sources"]
    assert {"CVZ17", "VBCLNWZ25", "WDGC13", "FADDEEV"}.issubset(set(src))
    for name, data in src.items():
        for key in (
            "authors", "title", "version", "url", "fetched",
            "response_ids", "used_labels", "caveats",
            "verified_ascii_snippet_sha256",
        ):
            assert key in data, name
        assert data["used_labels"] and data["caveats"]
        for entry in data["verified_ascii_snippet_sha256"]:
            assert len(entry["sha256"]) == 64
            assert hashlib.sha256(entry["snippet"].encode()).hexdigest() == entry["sha256"]


def test_exact_log_lattice_and_arithmetic():
    from fractions import Fraction as F
    h = core.entropy_bits([F(1, 3), F(2, 3)])
    assert core.log_display(h) == "log2(3) - 2/3"
    assert core.log_cmp(h, core.log2_int(2)) < 0  # 27 < 32
    assert core.log_display(core.log2_int(8)) == "3"
    assert core.log_cmp(core.log2_int(4), core.log2_int(4)) == 0
    for r in (2, 3, 4):
        flat = [F(1, r)] * r
        assert core.log_cmp(core.entropy_bits(flat), core.log2_int(r)) == 0
    assert core.rref_rank([[1, 1, 0], [0, 1, 1], [1, 2, 1]]) == 2
    assert core.det_exact([[2, 0], [0, 3]]) == 6
    assert core.gram_is_flat([[F(2), F(0)], [F(0), F(2)]], 2)
    assert not core.gram_is_flat([[F(3), F(0)], [F(0), F(1)]], 2)


def test_declared_profiles_and_matched_ledger():
    res = _results()
    dt = res["exact_results"]["declared_tensors"]
    assert dt["Delta_4"]["profile"]["ranks"] == [4, 4, 4]
    assert dt["M_2"]["profile"]["ranks"] == [4, 4, 4]
    assert dt["Y_3"]["profile"]["ranks"] == [3, 3, 3]
    assert dt["U_3_cw2"]["profile"]["ranks"] == [3, 3, 3]
    assert dt["OA_plus"]["profile"]["ranks"] == [4, 16, 16, 4, 16, 4, 4]
    assert dt["OA_minus"]["profile"]["ranks"] == [4, 16, 16, 4, 16, 4, 4]
    assert dt["T_trivial"]["profile"]["ranks"] == [4, 4, 16, 4, 16, 4, 4]
    assert dt["T_pauli"]["profile"]["ranks"] == [4, 4, 16, 4, 16, 4, 4]
    assert dt["D_2"]["profile"]["all_flat"] is False
    assert dt["W_3"]["profile"]["all_flat"] is False
    d2_spec = dt["D_2"]["profile"]["cut_spectra"]["1"]["spectrum_sorted"]
    assert d2_spec == ["2/3", "1/3"]
    assert dt["T_trivial"]["profile"]["balanced"] is True
    assert dt["OA_plus"]["profile"]["balanced"] is True
    ledger = {row["pair"]: row for row in res["matched_pair_ledger"]}
    for pair in ("Delta_4 / M_2", "Y_3 / U_3_cw2", "OA_plus / OA_minus", "T_trivial / T_pauli", "D_2 / W_3"):
        assert pair in ledger
        assert ledger[pair]["B_matched"] is True
    assert ledger["D_2 / W_3"]["separated"] is True


def test_exact_cvz_flat_values_and_flat_maximality():
    res = _results()
    dt = res["exact_results"]["declared_tensors"]
    assert dt["T_trivial"]["cvz_flat"]["uniform_all_canonical"]["bits"] == "18/7"
    assert dt["T_trivial"]["cvz_flat"]["uniform_singletons"]["bits"] == "2"
    assert dt["T_trivial"]["cvz_flat"]["uniform_two_two"]["bits"] == "10/3"
    assert dt["OA_plus"]["cvz_flat"]["uniform_all_canonical"]["bits"] == "20/7"
    assert dt["OA_plus"]["cvz_flat"]["uniform_singletons"]["bits"] == "2"
    assert dt["OA_plus"]["cvz_flat"]["uniform_two_two"]["bits"] == "4"
    assert dt["Delta_4"]["cvz_flat"]["uniform_all_canonical"]["bits"] == "2"
    assert dt["Y_3"]["cvz_flat"]["uniform_all_canonical"]["bits"] == "log2(3)"
    fm = res["exact_results"]["flat_maximality"]
    assert fm["entropy_leq_log_rank_on_grid"]
    assert fm["all_probe_ranks_GL_invariant"]
    assert fm["flat_identity_profiles_all_flat"]


def test_nonadditivity_obstruction_exact():
    na = core.nonadditivity_certificate(_results()["exact_results"]["declared_tensors"])
    assert na["W3_single_cut_bits"] == "1"
    assert na["W3_joint_sum_bits"] == "3*log2(3) - 2"
    assert na["W3_joint_sum_F"] == "27/4"
    assert na["strict_27_over_4_lt_8"] is True
    assert na["D2_joint_sum_F"] == 8
    assert na["cube_bracket"]["lower_ok"] and na["cube_bracket"]["upper_ok"]
    from fractions import Fraction as F
    assert F(9, 5) ** 3 < F(27, 4) < F(19, 10) ** 3


def test_gl_relations_and_cocycle_classification():
    coc = core.cocycle_certificate()
    assert coc["normalized_cocycle_count"] == 16
    assert coc["normalized_cocycle_dim_F2"] == 4
    assert coc["normalized_coboundary_count"] == 2
    assert coc["H2_dim_F2"] == 3
    assert sorted(coc["alternating_bicharacter_distribution"].values()) == [8, 8]
    assert coc["gauge_orbit_count"] == 2
    assert coc["gauge_orbit_sizes"] == [8, 8]
    assert coc["mu4_gauges_total"] == 64
    assert coc["mu4_gauges_normalized_preserving"] == 32
    assert coc["all_16_A_cocycles_gauge_to_trivial_or_pauli"]
    assert coc["all_16_T_cocycles_gauge_to_trivial_or_pauli"]
    gl = core.gl_relations_certificate()
    assert gl["F_walsh_hadamard_squared_is_4I"]
    assert gl["F_det"] == "16"
    assert gl["Fourier_maps_A_trivial_to_16_Delta4"]
    assert gl["Phi_det"] == "4" and gl["P_det"] == "-1"
    assert gl["Wedderburn_transpose_maps_A_pauli_to_4_M2"]
    assert gl["diagonal_gauge_maps_A_alternating_to_A_trivial"]
    assert gl["diagonal_gauge_maps_T_alternating_to_T_trivial"]


def test_n2_region_p4_pt_and_rank_certificates():
    res = _results()["exact_results"]
    n2 = res["n2_completeness"]
    assert n2["identity_profile"]["ranks"] == [2]
    assert n2["squared_Schmidt_spectrum"] == ["4/5", "1/5", "0"]
    assert n2["flat_point_attained_exactly"] and n2["flat_point_value"] == "1/2"
    assert n2["additive_multiplicative_consistency"]
    reg = res["region_certificate"]
    assert reg["all_vertices_in_box"]
    assert reg["P1_vs_P2_separated_by_e1"]
    assert reg["P2_vs_P3_separated_by_e3"]
    assert reg["theta_grid_size"] == 28
    assert reg["theta_grid_sup_leq_1_bit"] and reg["theta_p0_value_equals_1_bit"]
    p4 = res["p4_certificate"]
    assert p4["normalization_ok"] and p4["all_cuts_diagonal"]
    assert p4["p4_in_full_moment_polytope"]
    assert p4["diagonal_marginals"] == [
        ["1/2", "1/2", "0", "0"],
        ["1/3", "1/3", "1/3", "0"],
        ["1/4", "1/4", "1/4", "1/4"],
    ]
    pt = res["pt_and_rank"]
    assert pt["pt_rows"]["T_trivial"]["PT_rank_rho01"] == 4
    assert pt["pt_rows"]["T_pauli"]["PT_rank_rho01"] == 16
    assert pt["pt_rows"]["T_alternating"]["PT_rank_rho01"] == 4
    assert pt["T_trivial_PT_rank_after_spectator_filter"] == 16
    assert pt["PT_rank_not_GL_invariant"]
    assert pt["GF4_table_is_field"]
    yu = res["y3_u3_rank"]
    assert yu["rank_Y3_exact"] == 3
    assert yu["U3_slice_det_polynomial_ok"]
    assert yu["U3_slice_2x2_minors_polynomials_ok"]
    assert yu["U3_slice_box"]["rank_one_count"] == 0
    assert yu["rank_U3_lower_bound"] == 4
    assert yu["not_GL_equivalent"]
    om = res["omega"]
    assert om["xi_of_Delta4_all_spectral_points"] == 4
    assert om["cmp_2pow_omega_vs_4"]["5/2"] > 0
    assert om["cmp_2pow_omega_vs_4"]["2"] == 0


def test_sections_module_declarations_consistent():
    assert sections.DEFINITIONS["caps"]["no_floats"] is True
    assert sections.DEFINITIONS["caps"]["no_sibling_imports"] is True
    assert len(sections.OPEN_PROBLEMS) >= 8
    assert len(sections.RESIDUAL_RISKS) >= 8
    for name in ("MAS-1", "MAS-2", "MAS-3", "MAS-4", "MAS-5", "MAS-6", "MAS-7"):
        assert name in sections.THEOREMS
        assert sections.THEOREMS[name]["evidence"]
