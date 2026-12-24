"""Tests for Round-18 Wave-7 lane ``round18_spectral_moment3``."""

from __future__ import annotations

import ast
import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

from experiments.round18_spectral_moment3 import core, sections

ROOT = Path(__file__).resolve().parent.parent
LANE_DIR = ROOT / "experiments" / "round18_spectral_moment3"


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
    assert results["lane"] == "round18_spectral_moment3"
    assert results["prefix"] == "R18SM3-"
    assert results["check_summary"]["failed"] == 0
    assert results["check_summary"]["total"] == 13
    assert results["check_summary"]["passed"] == 13
    assert manifest["failed_checks"] == []
    assert manifest["check_count"] == 13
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
        assert cols[0].startswith("R18SM3-")
        assert len(cols) == len(header)
        assert cols[2]


def test_results_declared_theorems_open_ledger_and_sections():
    results = _results()
    for name in ("SM3-%d" % i for i in range(1, 10)):
        assert name in results["theorems"]
        assert results["theorems"][name]["status"]
    assert set(results["theorems"]) == set(sections.THEOREMS)
    ids = {p["id"] for p in results["open_problems"]}
    assert {"OPEN-SM3-%d" % i for i in range(1, 9)}.issubset(ids)
    assert len(results["residual_risks"]) >= 8
    joined = " ".join(results["residual_risks"])
    assert "No priority or novelty" in joined
    assert results["parameters"] == sections.DEFINITIONS["caps"]
    assert results["definitions"] == sections.DEFINITIONS


def test_primary_sources_versions_urls_and_snippet_hashes():
    results = _results()
    src = results["primary_sources"]
    assert {"CVZ17", "VBCLNWZ25", "WDGC13"}.issubset(set(src))
    for name, data in src.items():
        assert data["url"].startswith("https://arxiv.org/")
        assert "arXiv:" in data["version"]
        assert data["doi"]
        assert data["used_labels"]
        assert data["caveats"]
        entries = data["verified_ascii_snippet_sha256"]
        assert entries
        for e in entries:
            assert hashlib.sha256(e["snippet"].encode("utf-8")).hexdigest() == e["sha256"]
    assert "1709.07851v3" in src["CVZ17"]["version"]
    assert "2503.22633v1" in src["VBCLNWZ25"]["version"]
    assert "1208.0365v4" in src["WDGC13"]["version"]


def test_exact_log_lattice_and_primitives():
    h = core.entropy_bits([F(1, 3), F(2, 3)])
    assert core.log_display(h) == "log2(3) - 2/3"
    assert core.log_cmp(h, core.log2_int(2)) < 0
    assert core.log_cmp(core.log2_int(27), core.log2_int(32)) < 0
    assert core.log_cmp(core.log2_int(8), core.log_scale(h, F(3))) > 0
    assert core.rref_rank([[1, 1, 0], [0, 1, 1], [1, 2, 1]]) == 2
    assert core.det_exact([[2, 0], [0, 3]]) == F(6)
    assert core.charpoly_fraction([[2, 0], [0, 3]]) == [F(1), F(-5), F(6)]
    assert core.renyi_bits([F(1, 2), F(1, 2)], 1) == core.log2_int(2)
    assert core.purity_sum([F(2, 3), F(1, 3)]) == F(5, 9)


def test_declared_profiles_and_flat_cvz_independent_recomputation():
    declared = core.build_declared_tensors()
    expect = {
        "T_trivial": ([4, 4, 16, 4, 16, 4, 4], True, True),
        "T_pauli": ([4, 4, 16, 4, 16, 4, 4], True, True),
        "T_alternating": ([4, 4, 16, 4, 16, 4, 4], True, True),
        "OA_plus": ([4, 16, 16, 4, 16, 4, 4], True, True),
        "OA_minus": ([4, 16, 16, 4, 16, 4, 4], True, True),
        "Delta_4": ([4, 4, 4], True, True),
        "M_2": ([4, 4, 4], True, True),
        "Y_3": ([3, 3, 3], True, True),
        "U_3_cw2": ([3, 3, 3], True, True),
        "A_trivial": ([4, 4, 4], True, True),
        "A_pauli": ([4, 4, 4], True, True),
        "W_3": ([2, 2, 2], False, False),
        "GHZ_3": ([2, 2, 2], True, True),
        "unit_2": ([2, 2, 2], True, True),
    }
    for name, (ranks, flat, bal) in expect.items():
        d = declared[name]
        assert d["ranks"] == ranks, name
        assert d["all_flat"] is flat, name
        assert d["balanced"] is bal, name
    assert declared["T_trivial"]["cvz_flat"]["uniform_all_canonical"]["display"] == "18/7"
    assert declared["T_trivial"]["cvz_flat"]["uniform_two_two"]["display"] == "10/3"
    assert declared["OA_plus"]["cvz_flat"]["uniform_all_canonical"]["display"] == "20/7"
    assert declared["OA_plus"]["cvz_flat"]["uniform_two_two"]["display"] == "4"
    assert declared["Delta_4"]["cvz_flat"]["uniform_all_canonical"]["display"] == "2"
    assert declared["Y_3"]["cvz_flat"]["uniform_all_canonical"]["display"] == "log2(3)"
    # GF(4) table check
    assert core.gf4_mul(2, 2) == 3 and core.gf4_mul(2, 3) == 1 and core.gf4_mul(3, 3) == 2


def test_phase_blind_torus_theorem_independent():
    tt, d4 = core.twisted_4party("trivial")
    tp, _ = core.twisted_4party("pauli")
    op, _ = core.oa_tensor(False)
    om, _ = core.oa_tensor(True)
    assert core.tensors_phase_equivalent(tt, tp)
    assert core.tensors_phase_equivalent(op, om)
    for t in (tt, tp, op, om):
        assert core.block_phase_isolation_check(t, d4)["ok"]
    grid = core.diagonal_filter_grid(d4)
    assert len(grid) == 256
    for vecs in grid[:24]:
        a = core.profile_cut_spectra(core.apply_diagonal_filter(tt, d4, vecs), d4)
        b = core.profile_cut_spectra(core.apply_diagonal_filter(tp, d4, vecs), d4)
        assert a == b
        c = core.profile_cut_spectra(core.apply_diagonal_filter(op, d4, vecs), d4)
        e = core.profile_cut_spectra(core.apply_diagonal_filter(om, d4, vecs), d4)
        assert c == e


def test_two_corner_no_go_independent():
    tc = core.two_corner_certificate(
        {k: v["profile"] for k, v in core.build_declared_tensors().items()},
        {
            "T_trivial": core.twisted_4party("trivial"),
            "T_pauli": core.twisted_4party("pauli"),
            "OA_plus": core.oa_tensor(False),
            "OA_minus": core.oa_tensor(True),
            "W_3": core.w3_tensor(),
            "Delta_4": core.delta_tensor(4),
            "M_2": core.mm2_tensor(),
            "Y_3": core.delta_tensor(3),
            "U_3_cw2": core.u3_cw2_tensor(),
            "T_alternating": core.twisted_4party("alternating"),
            "GHZ_3": core.ghz_tensor(3),
            "unit_2": core.unit_tensor(2),
            "A_trivial": core.cocycle_3party("trivial"),
            "A_pauli": core.cocycle_3party("pauli"),
            "A_alternating": core.cocycle_3party("alternating"),
        },
    )
    assert tc["all_spectra_majorize_flat"]
    assert tc["all_pure_majorizes_spectra"]
    assert tc["all_corner_bounds_hold"]
    assert all(r["bound_holds"] for r in tc["pure_corner_approach"])


def test_purity_sum_separator_exact():
    po = core.purity_orbit_infimum_certificate()
    assert po["B_matched_D2_W3"]
    assert po["GHZ_sum_p2"] == "3/2"
    assert po["W3_inf_sum_p2"] == "5/3"
    assert F(5, 3) > F(3, 2)
    assert "10 > 9" in po["orbit_supremum_values"]["integer_witness"]
    assert po["orbit_supremum_values"]["strict_separation"]
    # direct p2 reasoning: W3 identity sum vs GHZ flat sum
    assert 3 * core.purity_sum([F(2, 3), F(1, 3)]) == F(5, 3)
    assert 3 * core.purity_sum([F(1, 2), F(1, 2)]) == F(3, 2)


def test_torus_entropy_and_asymptotic_cone_exact():
    profiles = {k: v["profile"] for k, v in core.build_declared_tensors().items()}
    tensors = {
        "T_trivial": core.twisted_4party("trivial"),
        "T_pauli": core.twisted_4party("pauli"),
        "T_alternating": core.twisted_4party("alternating"),
        "OA_plus": core.oa_tensor(False),
        "OA_minus": core.oa_tensor(True),
        "A_trivial": core.cocycle_3party("trivial"),
        "A_pauli": core.cocycle_3party("pauli"),
        "A_alternating": core.cocycle_3party("alternating"),
        "Delta_4": core.delta_tensor(4),
        "M_2": core.mm2_tensor(),
        "Y_3": core.delta_tensor(3),
        "U_3_cw2": core.u3_cw2_tensor(),
        "W_3": core.w3_tensor(),
        "GHZ_3": core.ghz_tensor(3),
        "unit_2": core.unit_tensor(2),
    }
    te = core.torus_entropy_certificate(profiles)
    assert te["W3_diagonal_sum_entropy_sup"]["display"] == "3*log2(3) - 2"
    assert te["D2_diagonal_sum_entropy_sup"]["display"] == "3"
    assert te["W3_sup_cmp_3"] < 0
    assert te["D2_sup_gt_W3_sup_cmp"] > 0
    # 3 log_2 3 - 2 < 3 iff 27 < 32
    h = core.entropy_bits([F(2, 3), F(1, 3)])
    assert core.log_cmp(core.log_scale(h, F(3)), core.log2_int(8)) < 0
    ac = core.asymptotic_cone_certificate(profiles, tensors)
    assert ac["all_product_checks_ok"]
    assert ac["restriction_example"]["box_inclusion"]
    assert ac["W3_single_copy_sup_lt_box_sum"] < 0
    assert ac["h_star_in_C_W3"] == "open"


def test_cocycle_gauge_orbits_and_gl_relations_independent():
    cf = core.cocycle_family_audit()
    en = cf["enumeration"]
    assert en["count"] == 16
    assert en["assignments_scanned"] == 512
    assert en["xor_closed"]
    assert en["coboundary_count"] == 2
    assert en["H2_dim_F2"] == 3
    assert en["alternating_sizes"] == [8, 8]
    assert cf["mu4_gauges"]["normalized_preserving_count"] == 32
    assert cf["orbits"]["orbit_sizes"] == [8, 8]
    assert cf["orbits"]["map_counts"] == {"trivial": 8, "pauli": 8}
    assert cf["all_A_profiles_equal"] and cf["all_T_profiles_equal"]
    gl = core.gl_relations_certificate()
    assert gl["F_walsh_hadamard_squared_is_4I"]
    assert gl["Fourier_maps_A_trivial_to_16_Delta4"]
    assert gl["Wedderburn_transpose_maps_A_pauli_to_4_M2"]
    assert gl["diagonal_gauge_maps_A_alternating_to_A_trivial"]
    assert gl["Phi_det"] == "4" and gl["P_det"] == "-1" and gl["F_det"] == "16"


def test_p4_and_shear_charpoly_witness_independent():
    p4 = core.p4_certificate()
    assert p4["normalization_ok"]
    assert p4["all_rest_fibres_unique"]
    assert p4["marginals_match"]
    assert p4["p4_in_full_moment_polytope"]
    tensors = {
        "T_trivial": core.twisted_4party("trivial"),
        "T_pauli": core.twisted_4party("pauli"),
        "OA_plus": core.oa_tensor(False),
        "OA_minus": core.oa_tensor(True),
    }
    nd = core.non_diagonal_witness(tensors)
    assert nd["all_shear_charpolys_differ"]
    assert nd["hadamard_gram_diff_spectrum_equal"]
    cp_triv = nd["shear_charpoly_rows"][0]["party0_gram_charpoly_left"]
    cp_pauli = nd["shear_charpoly_rows"][0]["party0_gram_charpoly_right"]
    assert cp_triv == ["1", "-65", "898", "-3408", "3168"]
    assert cp_pauli == ["1", "-65", "914", "-4192", "4224"]


def test_matched_pair_ledger_open_status():
    results = _results()
    statuses = {tuple(r["pair"]): r["M_equality_status"] for r in results["matched_pair_ledger"]}
    assert statuses[("T_trivial", "T_pauli")] == "open"
    assert statuses[("OA_plus", "OA_minus")] == "open"
    assert statuses[("A_trivial", "A_pauli")].startswith("conditional")
    assert statuses[("D_2", "W_3")].startswith("separated")
    ledger = results["matched_pair_ledger"]
    assert len(ledger) == 5
    for row in ledger:
        assert row["M_equality_status"]
