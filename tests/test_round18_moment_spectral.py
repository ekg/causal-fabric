"""Tests for Round-18 lane ``round18_moment_spectral``."""

from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path

from experiments.round18_moment_spectral import core, sections

ROOT = Path(__file__).resolve().parent.parent
LANE_DIR = ROOT / "experiments" / "round18_moment_spectral"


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
    results = _results()
    manifest = _manifest()
    assert results["lane"] == "round18_moment_spectral"
    assert results["check_summary"]["failed"] == 0
    assert results["check_summary"]["total"] == 22
    assert results["check_summary"]["passed"] == 22
    assert manifest["failed_checks"] == []
    assert manifest["check_count"] == 22
    assert manifest["claim_count"] >= 14
    payload = (LANE_DIR / "data" / "results.json").read_bytes()
    assert manifest["results_sha256"] == hashlib.sha256(payload).hexdigest()
    assert manifest["results_bytes"] == len(payload)
    assert not _find_floats(results)
    # allow_nan=False raises on NaN/Infinity: proves every JSON number is finite
    json.dumps(results, sort_keys=True, allow_nan=False)


def test_no_float_literals_in_owned_sources():
    for name in ("__init__.py", "core.py", "sections.py", "run_all.py",
                 "notes.md", "claims.tsv"):
        text = (LANE_DIR / name).read_text()
        assert "float(" not in text


def test_claims_prefix_and_required_columns():
    lines = [ln for ln in (LANE_DIR / "claims.tsv").read_text().splitlines() if ln.strip()]
    header = lines[0].split("\t")
    assert header[:3] == ["id", "claim", "status"]
    assert len(lines) - 1 >= 14
    for ln in lines[1:]:
        cols = ln.split("\t")
        assert cols[0].startswith("R18MOM-")
        assert len(cols) == len(header)
        assert cols[2]  # status declared


def test_results_contain_declared_theorems_and_open_ledger():
    results = _results()
    for name in ("MS-1", "MS-2", "MS-3", "MS-4", "MS-5", "MS-6", "MS-7", "MS-8"):
        assert name in results["theorems"]
        assert results["theorems"][name]["status"]
    ids = {p["id"] for p in results["open_problems"]}
    assert {"OPEN-M1", "OPEN-M2", "OPEN-M3", "OPEN-M4", "OPEN-M5",
            "OPEN-M6", "OPEN-M7", "OPEN-M8"}.issubset(ids)
    assert len(results["residual_risks"]) >= 8
    joined = " ".join(results["residual_risks"])
    assert "No priority or novelty" in joined


def test_primary_sources_carry_versions_urls_and_snippet_hashes():
    results = _results()
    src = results["primary_sources"]
    assert {"CVZ17", "VBCLNWZ25", "WDGC13", "MOMENT", "RENYI61"}.issubset(set(src))
    for name, data in src.items():
        for key in ("authors", "title", "version", "url", "fetched",
                    "response_ids", "used_labels", "caveats",
                    "verified_ascii_snippet_sha256"):
            assert key in data, name
        assert data["fetched"] is True
        assert data["used_labels"] and data["caveats"]
        for snip in data["verified_ascii_snippet_sha256"]:
            assert len(snip["sha256"]) == 64
            assert hashlib.sha256(snip["snippet"].encode()).hexdigest() == snip["sha256"]


def test_exact_log_lattice_comparisons():
    from fractions import Fraction as F
    h = core.entropy_bits([F(1, 3), F(2, 3)])
    # H = log2(3) - 2/3, strictly below 1 bit since 32 > 27
    assert core.log_cmp(h, core.log2_int(2)) < 0
    assert core.log_display(h) == "-2/3 + log2(3)"
    assert core.log_cmp(core.log2_int(3), core.log2_int(2)) > 0
    assert core.log_cmp(core.log2_int(4), core.log2_int(4)) == 0
    # H(flat r) == log2 r
    for r in (2, 3, 4, 5):
        flat = [F(1, r)] * r
        assert core.log_cmp(core.entropy_bits(flat), core.log2_int(r)) == 0
    # exact display folding of log2(2)
    assert core.log_display(core.log2_int(8)) == "3"


def test_exact_gram_rank_flatness_and_charpoly():
    from fractions import Fraction as F
    M = [[F(0), F(0), F(0), F(0)],
         [F(0), F(1), F(1), F(0)],
         [F(0), F(1), F(1), F(0)],
         [F(0), F(0), F(0), F(1)]]
    assert core.rref_rank(M) == 2
    assert not core.is_diagonal(M)
    eigs, exact = core.eigenvalues_exact(M)
    assert exact and eigs == [F(2), F(1), F(0), F(0)]
    assert not core.gram_is_flat(M, 2)
    ident = [[F(2) if i == j else F(0) for j in range(3)] for i in range(3)]
    assert core.gram_is_flat(ident, 3)


def test_group_tables_are_groups_and_orders_distinguish_d4_q8():
    tables = core.group_tables()
    for name, (table, inv) in tables.items():
        for x in range(8):
            for y in range(8):
                for z in range(8):
                    assert table[table[x][y]][z] == table[x][table[y][z]]
                assert table[x][inv[x]] == 0 and table[inv[x]][x] == 0
    def orders(table):
        out = []
        for x in range(8):
            cur, k = x, 1
            while cur != 0:
                cur = table[cur][x]
                k += 1
            out.append(k)
        return sorted(out)
    assert orders(tables["D4"][0]) == [1, 2, 2, 2, 2, 2, 4, 4]
    assert orders(tables["Q8"][0]) == [1, 2, 4, 4, 4, 4, 4, 4]


def test_key_exact_certificates_hold_when_recomputed():
    # restriction strictness witness
    r = core.restriction_witness()
    assert r["S_is_canonical_tensor"]
    assert r["S_profile"]["ranks"] == [1, 2, 2]
    assert r["GHZ3_profile"]["ranks"] == [2, 2, 2]
    assert all(r["S_party0_ranks_preserved_under_probe_filters"])
    # n = 2 completeness
    n2 = core.n2_completeness_certificate()
    assert n2["squared_Schmidt_spectrum"] == ["4/5", "1/5", "0"]
    assert n2["flat_point_attained_exactly"]
    assert n2["additive_multiplicative_forces_linear"]
    # cocycle cohomology and algebras
    coc = core.cocycle_family_certificate()
    assert coc["cocycle_count"] == 16
    assert coc["cocycle_space_dim"] == 4 and coc["cocycle_space_dim_agrees"]
    assert coc["gauge_orbit_count"] == 2 and coc["gauge_orbit_sizes"] == [8, 8]
    assert coc["twisted_group_algebra_centre_dims"] == {
        "trivial": 4, "pauli": 1, "alternating": 4}
    # GL equivalences
    gl = core.gl_equivalence_certificates()
    assert gl["F_det"] == "16" and gl["Phi_det"] == "4" and gl["P_det"] == "-1"
    assert gl["Fourier_maps_A_trivial_to_16_Delta4"]
    assert gl["Wedderburn_maps_A_pauli_to_4_M2"]
    assert gl["Gauge_maps_A_alternating_to_A_trivial"]
    # Y3 / U3
    yu = core.y3_u3_certificate()
    assert yu["B_matched"] and yu["CVZ_equal"]
    assert yu["rank_Y3_exact"] == 3 and yu["rank_U3_lower_bound"] == 4
    assert yu["U3_slice_det_identity_ok_on_box"]
    assert yu["U3_slice_space_has_no_rank_one_element_on_box"]
    assert yu["not_GL_equivalent"]


def test_matched_pairs_are_blind_at_CVZ_and_conditional_flags_present():
    res = _results()["exact_results"]
    assert res["OA"]["B_matched"] and res["OA"]["M_Delta_equality_status"] == "open"
    assert res["Y3_U3"]["M_Delta_equality_status"] == "open"
    bpt = res["balanced_and_pt"]
    assert bpt["B_matched_all_three"] and bpt["CVZ_equal"]
    assert bpt["T_trivial_pt_rank_rho01"] == 4
    assert bpt["T_pauli_pt_rank_rho01"] == 16
    assert bpt["T_trivial_pt_rank_after_spectator_filter"] == 16
    dm = res["Delta4_M2"]
    assert dm["B_matched"] and dm["CVZ_values_equal"] and dm["all_CVZ_values_2_bits"]
    assert "Theorem 1.4" in dm["Delta_difference_conditional_on"]
    p4 = res["p4_certificate"]
    assert p4["normalization_ok"] and p4["all_cuts_diagonal"]
    region = res["region_strictness"]
    assert region["every_pair_separated_by_some_linear_functional"]
    assert region["grid_all_theta_equal_values"]
    assert "region-level" in region["label"]
    asym = res["asymptotic_ledger"]
    assert asym["xi_of_U4_all_spectral_points"] == 4
    assert asym["monomial_constant_cube_bracket"]["lower_ok"]
    assert asym["monomial_constant_cube_bracket"]["upper_ok"]


def test_sections_module_declarations_are_consistent():
    assert sections.DEFINITIONS["caps"]["no_floats"] is True
    assert sections.DEFINITIONS["caps"]["no_sibling_imports"] is True
    assert len(sections.OPEN_PROBLEMS) >= 8
    assert len(sections.RESIDUAL_RISKS) >= 8
    for name in ("MS-1", "MS-2", "MS-3", "MS-4", "MS-5", "MS-6", "MS-7", "MS-8"):
        assert name in sections.THEOREMS
        assert sections.THEOREMS[name]["evidence"]
